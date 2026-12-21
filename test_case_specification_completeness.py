"""Cuándo una especificación de caso está COMPLETA, y qué falta de verdad para escribir un caso ejecutable.

El hueco que cierran estas pruebas (2026-12-21). `curricular_program.propose` armaba la especificación y
`case_pipeline` guardaba los estados posteriores, pero **nadie respondía si la especificación estaba terminada**:
el oleoducto sólo exigía el esquema y un comportamiento, así que un diccionario con esas dos claves —sin
competencia, sin documento y sin oportunidad— entraba y viajaba hasta el último estado. Una revisión curricular
habría tenido que confirmar comportamientos sin ver qué competencia, de qué documento, a qué nivel.

Qué protegen:

* `c1` · la completitud: qué campos exige, **qué paso posterior consume cada uno**, las dos validaciones leídas de
  donde están definidas, y que el estado que alcanza no pasa de `SPECIFIED`.
* `c2` · una especificación incompleta **no inicia un oleoducto**, y la negativa nombra los campos que faltan;
  **ningún estado habilita el uso con residentes**, medido en todos.
* `c3` · el puente determinista con digesto: dos corridas, los mismos bytes y el mismo digesto; cambiar el nivel
  cambia el digesto; y la corrida no carga IA, red ni interfaz (medido en un proceso aparte, no afirmado).
* `c4` · el hueco hasta un caso ejecutable, medido contra la **firma real** del constructor, y cada campo que
  nombra existe de verdad en un caso del banco: no se inventa ningún nombre.
* `c5` · qué del catálogo existente puede satisfacer la especificación, caso por caso y con el motivo; entregar el
  encuadre **no es** declarar la oportunidad.
* `c6` · nada de esto puntúa, nada escribe un caso, y para una familia que el motor no modela lo dice así.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

import case_pipeline as pipe
import case_specification as csp
import curricular_program as cp
import curricular_registry as cr

ROOT = Path(__file__).resolve().parent

#: Una competencia con un hueco declarado y un contexto clínico que el motor sí modela.
COMPETENCY = "R1-07"
FAMILY = "acs"


def _program():
    return cr.emergency_medicine()


def _spec(competency=COMPETENCY, level=1, family=FAMILY):
    return cp.propose(_program(), competency, training_level=level, family=family)


def test_c1_a_complete_specification_names_every_field_and_who_consumes_it():
    found = csp.completeness(_spec())
    assert found["state"] == csp.COMPLETE and found["meaning"] == csp.STATE_MEANING[csp.COMPLETE]
    assert found["missing"] == []
    # cada campo exigido dice QUÉ paso posterior lo consume: es la justificación de exigirlo
    assert {item["field"] for item in found["required"]} == {name for name, _, _ in csp.REQUIRED_FIELDS}
    assert all(item["consumed_by"] and item["what_it_is"] for item in found["required"])
    assert len(found["present"]) == len(csp.REQUIRED_FIELDS)
    # las dos validaciones se LEEN de donde están definidas, no se reescriben aquí
    curricular, clinical = found["curricular_validation"], found["clinical_validation"]
    assert curricular["step"] == pipe.CURRICULAR_REVIEWED
    assert curricular["needs_recorded"] == list(pipe.requirements_for(pipe.CURRICULAR_REVIEWED))
    assert curricular["answers"] == pipe.STATE_MEANING[pipe.CURRICULAR_REVIEWED]
    assert clinical["step"] == pipe.CLINICALLY_VALIDATED
    assert clinical["needs_recorded"] == list(pipe.requirements_for(pipe.CLINICALLY_VALIDATED))
    import observation_opportunities
    assert curricular["opportunity_fields"] == list(observation_opportunities._NEEDS["yes"])
    # y el estado que alcanza no pasa del primero del oleoducto
    assert found["reaches_state"] == pipe.SPECIFIED
    assert pipe.STATES.index(found["reaches_state"]) == 0
    assert found["usable_with_residents"] is False


def test_c2_an_incomplete_specification_does_not_start_a_pipeline_and_no_state_reaches_a_resident():
    # el diccionario que ANTES pasaba: esquema y un comportamiento, nada más
    bare = {"schema": "case_proposal_specification_v1",
            "behaviors_to_observe": [{"behavior_id": "X·b1", "behavior": "something", "records_in": ["priority"]}]}
    report = csp.completeness(bare)
    assert report["state"] == csp.INCOMPLETE
    absent = {item["field"] for item in report["missing"]}
    assert {"competency", "document", "training_level", "clinical_context", "observation_opportunity",
            "the_case_must_declare"} <= absent
    assert all(item["why_missing"] and item["consumed_by"] for item in report["missing"])
    assert report["reaches_state"] is None
    with pytest.raises(pipe.PipelineError) as refused:
        pipe.start(bare)
    assert "incomplete specification" in str(refused.value)
    for field in sorted(absent):
        assert field in str(refused.value), field
    # un campo presente pero VACÍO tampoco completa: se distingue de no llevarlo
    emptied = {**_spec(), "clinical_context": {}}
    hollow = csp.completeness(emptied)
    assert hollow["state"] == csp.INCOMPLETE
    assert [item["why_missing"] for item in hollow["missing"] if item["field"] == "clinical_context"] == [
        "the specification carries it and it is empty"]
    # y la completa sí arranca -- sin que ningún estado habilite el uso con residentes
    started = pipe.start(_spec())
    assert started["state"] == pipe.SPECIFIED and started["usable_with_residents"] is False
    assert started["specification_digest"] == csp.digest(_spec())["digest"]
    for state in pipe.STATES:
        assert pipe.usable_with_residents({**started, "state": state}) is False, state
    assert csp.completeness(_spec())["usable_with_residents"] is False


def test_c3_the_bridge_is_deterministic_has_a_digest_and_loads_no_model():
    program = _program()
    first = csp.bridge(program, COMPETENCY, training_level=1, family=FAMILY)
    second = csp.bridge(program, COMPETENCY, training_level=1, family=FAMILY)
    assert json.dumps(first, sort_keys=True, default=str) == json.dumps(second, sort_keys=True, default=str)
    assert first["digest"]["digest"] == second["digest"]["digest"]
    assert first["digest"]["algorithm"] == "sha256" and first["digest"]["bytes"] > 0
    # una entrada distinta es un digesto distinto: el digesto cubre la especificación entera
    other = csp.bridge(program, COMPETENCY, training_level=3, family=FAMILY)
    assert other["digest"]["digest"] != first["digest"]["digest"]
    assert first["deterministic"] == {"model_calls": 0, "random": False, "clock": False,
                                      "note": first["deterministic"]["note"]}
    assert "separate generation step" in first["deterministic"]["note"]
    assert first["usable_with_residents"] is False
    # y lo de "sin IA" se MIDE: qué carga de verdad una corrida del puente, en un proceso aparte
    program_text = """
import json, sys
import curricular_registry as cr, case_specification as csp
found = csp.bridge(cr.emergency_medicine(), "R1-07", training_level=1, family="acs")
assert found["completeness"]["state"] == csp.COMPLETE
print(json.dumps(sorted({name.split('.')[0] for name in sys.modules})))
"""
    done = subprocess.run([sys.executable, "-c", program_text], cwd=ROOT, capture_output=True, text=True,
                          timeout=600)
    assert done.returncode == 0, done.stderr[-2000:]
    loaded = set(json.loads(done.stdout))
    for banned in ("openai", "anthropic", "httpx", "requests", "streamlit", "ai_interpreter",
                   "management_trace_analysis", "faculty_analysis", "app", "encounter_generator",
                   "cognitive_generator"):
        assert banned not in loaded, (banned, sorted(loaded))
    # `random` SÍ queda cargado: `curriculum.py` lo importa al nivel del módulo, y el registro lee de ahí los
    # desafíos. Que el puente no lo USE no se afirma por la ausencia del módulo -- se prueba por la igualdad de
    # bytes de arriba, y aquí por lo que estos dos módulos importan de verdad.
    assert "random" in loaded, "si deja de cargarse, este comentario sobra"
    import ast
    for name in ("case_specification.py", "case_pipeline.py"):
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
        imported = {alias.name.split(".")[0] for node in ast.walk(tree)
                    if isinstance(node, ast.Import) for alias in node.names}
        imported |= {str(node.module).split(".")[0] for node in ast.walk(tree)
                     if isinstance(node, ast.ImportFrom) and node.module}
        for banned in ("random", "secrets", "time", "datetime", "uuid", "os"):
            assert banned not in imported, (name, banned)


def test_c4_the_gap_to_an_executable_case_is_measured_against_the_real_constructor():
    import clinical_cases
    gap = csp.executable_case_gap(_spec())
    contract = csp.executable_case_requirements()
    # los argumentos salen de la FIRMA, no de una copia: si el constructor gana uno, aparece aquí solo
    assert contract["constructor"] == "clinical_cases._case"
    assert gap["required_arguments"] == len(contract["required"]) == 15
    assert [item["argument"] for item in gap["fields"]] == contract["required"]
    assert sum(gap["counts"].values()) == gap["required_arguments"]
    assert set(gap["counts"]) == set(csp.GAP_CLASSES)
    # exactamente uno lo entrega la especificación: la familia, y su valor es el de la especificación
    supplied = [item for item in gap["fields"] if item["class"] == csp.SUPPLIED]
    assert [item["argument"] for item in supplied] == ["family"]
    assert supplied[0]["value_the_specification_carries"] == FAMILY
    # y los acotados nombran el conjunto del que su valor tiene que salir
    actions = next(item for item in gap["fields"] if item["argument"] == "actions")
    assert actions["class"] == csp.CONSTRAINED
    assert actions["the_set_it_must_come_from"] == _spec()["definitive_actions_modelled"]
    assert actions["the_set_it_must_come_from"], "la familia ya modela acciones definitivas"
    # NADA de esto es un nombre inventado: cada ruta que nombra resuelve en un caso real del banco
    variant = clinical_cases.FAMILIES[FAMILY]["variants"][0]
    checked = 0
    for item in gap["fields"]:
        where = item["where_its_value_lives"]
        if "<case>" not in where:
            continue
        here = variant
        for key in re.findall(r"\['([^']+)'\]", where.split("<case>", 1)[1]):
            assert isinstance(here, dict) and key in here, (item["argument"], where, key)
            here = here[key]
        checked += 1
    assert checked >= 10, checked
    # cada clase dice qué significa, al lado del estado, siempre
    assert all(item["meaning"] == csp.GAP_CLASS_MEANING[item["class"]] for item in gap["fields"])
    # y lo opcional de esta familia se mide sobre el banco, no se declara
    optionals = gap["optional_arguments_of_this_family"]
    assert "coronary" in optionals["used_by_this_family"]
    assert set(optionals["used_by_this_family"]) <= set(optionals["declared_by_the_constructor"])


def test_c5_what_the_existing_catalogue_can_satisfy_is_measured_case_by_case():
    import encounter_framing as ef
    found = csp.catalogue_satisfaction(_spec())
    assert found["cases"] and all(item["id"] for item in found["cases"])
    assert len(found["cases"]) == len(clinical_variants())
    # hoy ningún caso del banco declara una oportunidad para un desafío de decisión
    assert found["verdict"] == "NO_EXISTING_CASE_SATISFIES_IT_TODAY"
    assert found["satisfied_by"] == []
    assert all(item["satisfies_the_specification"] is False for item in found["cases"])
    assert all(item["why"] for item in found["cases"])
    # entregar el encuadre NO es declarar la oportunidad, y la diferencia se dice
    assert found["framing_the_opportunity_names"] == ef.HANDOVER_IMPRESSION
    assert found["supplying_the_framing"] == ["acs_54m_inferior"]
    supplier = next(item for item in found["cases"] if item["id"] == "acs_54m_inferior")
    assert supplier["supplies_the_framing_the_opportunity_names"] is True
    assert supplier["satisfies_the_specification"] is False
    assert "not a declaration" in supplier["why"]


def clinical_variants():
    import clinical_cases
    return list(clinical_cases.FAMILIES[FAMILY]["variants"])


def test_c6_nothing_here_scores_writes_a_case_or_invents_physiology():
    program = _program()
    found = csp.bridge(program, COMPETENCY, training_level=1, family=FAMILY)
    said = json.dumps({key: value for key, value in found.items() if key != "what_this_is_not"},
                      ensure_ascii=False, default=str)
    for word in ("score", "grade", "percentile", "rank", "satisfactory", "entrustab", "proficien", "pass_fail"):
        assert not re.search(rf"\b{word}\w*\b", said, re.I), word
    # no escribe un caso: ninguna presentación ni hallazgo del banco aparece en el puente
    import clinical_cases
    for variant in clinical_variants():
        assert variant["presentation"] not in said
        for text in variant["examination"].values():
            assert str(text) not in said
    assert "not a case" in found["what_this_is_not"] or "writes no case" in found["what_this_is_not"]
    # la familia de este contexto SÍ la modela el motor, y se dice así
    assert found["executable_case_gap"]["physiology"]["modelled_by_this_engine"] is True
    assert "exists" in found["executable_case_gap"]["physiology"]["statement"]
    # y una familia que el motor NO modela se declara como lo que es, sin inventarla
    invented = csp.executable_case_gap({**_spec(), "clinical_context": {"family": "sepsis_neutropenica"}})
    physiology = invented["physiology"]
    assert physiology["modelled_by_this_engine"] is False
    assert "DOES NOT EXIST" in physiology["statement"] and "family_engine" in physiology["statement"]
    assert "sepsis_neutropenica" not in set(clinical_cases.FAMILIES)
    # el puente mismo rechaza ese contexto antes de llegar a una especificación
    with pytest.raises(cp.ProgramError):
        csp.bridge(program, COMPETENCY, training_level=1, family="sepsis_neutropenica")
