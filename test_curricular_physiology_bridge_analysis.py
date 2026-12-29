"""Qué casos pueden construirse con los mecanismos que existen, y cuáles necesitan capacidades nuevas.

*[2026-12-29, punto 7 del mandato: «Continúa desarrollando la generación de casos a partir de competencias. Vincula
ese proceso con la **matriz de capacidades fisiológicas** para identificar qué casos pueden construirse con los
mecanismos existentes y cuáles necesitan capacidades nuevas.»]*

LAS DOS MITADES QUE YA EXISTÍAN, Y LO QUE LES FALTABA. Este repositorio ya medía las dos cosas, por separado:

* `test_curricular_physiology_matrix_analysis` cruza las once competencias de Urgencia con lo que los escritores
  **certificados del núcleo común** mueven, familia por familia: 11 de 11 ejercitables si se agregan todas las
  familias, y **cero** familias con las once si se mira familia por familia;
* `test_case_opportunity_blueprint_analysis` construye el **plano** de un caso para cada competencia y cada familia,
  midiendo lo que el **motor heredado** --la única autoridad en tiempo de ejecución-- de verdad soporta: 132 planos,
  11 completos, 121 incompletos por una sola razón.

Ninguna de las dos contesta la pregunta del punto 7, porque cada una mira **un** lado. «¿Puede construirse este
caso?» necesita las dos a la vez: una competencia cuya fisiología el núcleo no mueve no deja razonar, y un plano
cuyo motor no soporta la intervención no deja actuar. Este arnés **cruza** las dos mediciones, celda por celda, sin
rehacer ninguna.

LAS DOS MEDICIONES SON DE DOS MOTORES DISTINTOS, y eso no se difumina. La fisiología se mide sobre el **núcleo
común, que corre en sombra y sin autoridad** (`COMMON_CORE_RUNTIME_AUTHORITY = False`); el soporte de intervenciones
se mide sobre el **motor heredado**, que es el que corre. Una celda «construible» dice que la competencia tendría de
qué agarrarse en el núcleo y que el motor soporta más de una intervención definitiva: **no** dice que el caso esté
escrito, revisado, ni que lo que se mueve sea clínicamente correcto. Una prueba mide esa separación en vez de
confiar en este párrafo.

Y LA PARTE DE MULTIESPECIALIDAD. El puente de la matriz está escrito con los códigos de Urgencia, así que la
competencia de otra especialidad no tenía puente. `curricular_chain.physiology_capability` lo generaliza: el
requisito **se declara** --por la competencia, o por una tabla que este repositorio publicó-- y, si nadie lo
declaró, la respuesta es `NOT_DECLARED`, que es un hueco **curricular** y no un hueco de fisiología. Aquí se
comprueba sobre los tres programas declarados.

LO QUE NO HACE. No declara el requisito de ninguna competencia, no elige ningún parámetro, no propone ninguna
ecuación, no escribe ningún caso, no declara ninguna oportunidad, no aprueba ningún marco, no concede ninguna etapa,
no toca `clinical_core/`, el lector, los baselines ni ningún registro sellado, y no llama a ningún modelo.
"""

from __future__ import annotations

import functools
from typing import Mapping

import pytest

import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
from curricular_chain import physiology_capability as pc

MODULE_VERSION = "CURR7-PHYSIOLOGY-BRIDGE-1"
NOT_APPROVED = cs.NOT_APPROVED

#: Los dos motores, nombrados, porque cada mitad del cruce mide uno.
COMMON_CORE_IN_SHADOW = "THE_COMMON_CORE_RUNNING_IN_SHADOW_WITHOUT_RUNTIME_AUTHORITY"
LEGACY_ENGINE = "THE_LEGACY_FAMILY_ENGINE_WHICH_IS_THE_ONLY_RUNTIME_AUTHORITY"

#: El veredicto del cruce. Son cuatro y ninguno es una aprobación.
BUILDABLE = "BUILDABLE_WITH_THE_MECHANISMS_AND_THE_INTERVENTIONS_THAT_EXIST"
NEEDS_PHYSIOLOGY = "NEEDS_A_PHYSIOLOGICAL_CAPABILITY_THAT_DOES_NOT_EXIST"
NEEDS_TRAJECTORIES = "THE_PHYSIOLOGY_IS_THERE_AND_NO_ALTERNATIVE_TRAJECTORY_HAS_BEEN_RUN"
NEEDS_A_DECLARATION = "NOBODY_HAS_DECLARED_WHAT_THIS_COMPETENCY_NEEDS_TO_MOVE"
CROSS_VERDICTS = (BUILDABLE, NEEDS_PHYSIOLOGY, NEEDS_TRAJECTORIES, NEEDS_A_DECLARATION)

CROSS_MEANING = {
    BUILDABLE: ("El núcleo común mueve cada observable que la competencia necesita en esta familia, y el motor "
                "heredado soporta más de una intervención definitiva con trayectorias alternativas ya corridas y "
                "revisadas. El caso **podría** escribirse con lo que hay. No está escrito ni revisado."),
    NEEDS_PHYSIOLOGY: ("Al menos un observable que la competencia necesita no lo mueve nadie en esta familia. Es "
                       "una entrada del roadmap fisiológico: nombra la necesidad y no elige cómo se cubre."),
    NEEDS_TRAJECTORIES: ("La fisiología está y el material de manejo también, pero en esta familia no se ha corrido "
                         "ni revisado ninguna trayectoria alternativa, así que la pluralidad de manejos no está "
                         "demostrada. Lo que falta es trabajo de desarrollo, no un mecanismo."),
    NEEDS_A_DECLARATION: ("Nadie ha declarado qué tendría que moverse para esta competencia. Lo que falta es una "
                          "declaración curricular, y la pone una persona con el documento oficial delante."),
}

NOT_AN_APPROVAL = ("ningún veredicto de este cruce escribe un caso, aprueba un marco, concede una etapa ni valida "
                   "fisiología: dice qué podría construirse con lo que ya existe, y nombra lo que falta")


# == las dos mediciones, reutilizadas y no rehechas ===============================================================
@functools.lru_cache(maxsize=1)
def _moves_by_family() -> dict:
    """Qué observables mueve cada familia, medido por el arnés de la matriz ya publicado. No se vuelve a medir."""
    import test_curricular_physiology_matrix_analysis as matrix
    return {family: frozenset(row["moves"]) for family, row in matrix.by_family().items()}


@functools.lru_cache(maxsize=1)
def _published_table() -> dict:
    """La tabla publicada de Urgencia: competencia -> observables y su razón. Se **reutiliza** verbatim."""
    import test_curricular_physiology_matrix_analysis as matrix
    return {code: dict(row) for code, row in matrix.NEEDS.items()}


@functools.lru_cache(maxsize=1)
def _blueprint_cells() -> dict:
    """El estado del plano de cada celda (competencia, familia), medido por el arnés del plano ya publicado."""
    import test_case_opportunity_blueprint_analysis as blueprint
    found = blueprint.coverage(cr.emergency_medicine())
    return {(cell["competency"], cell["family"]): dict(cell) for cell in found["cells"]}


def which_engine_each_side_measures() -> dict:
    """Cada mitad del cruce, con el motor que mide y la autoridad que ese motor tiene."""
    import test_case_opportunity_blueprint_analysis as blueprint
    return {
        "physiology_side": {"engine": COMMON_CORE_IN_SHADOW,
                            "measured_by": "test_curricular_physiology_matrix_analysis.by_family",
                            "runtime_authority": False,
                            "families_it_reaches": sorted(_moves_by_family())},
        "intervention_side": {"engine": LEGACY_ENGINE,
                              "measured_by": "test_case_opportunity_blueprint_analysis.coverage",
                              "runtime_authority": True,
                              "order_kinds_it_names": len(blueprint.engine_action_kinds()["kinds"])
                              if isinstance(blueprint.engine_action_kinds().get("kinds"), (list, tuple))
                              else None},
        "why_it_matters": ("son dos motores. Que el núcleo mueva un observable no dice que el residente pueda "
                           "actuar sobre él, y que el motor soporte una intervención no dice que el núcleo la "
                           "traduzca en algo observable. El cruce exige las dos cosas y dice cuál falta."),
    }


# == el cruce =====================================================================================================
def cross(program: Mapping | None = None) -> dict:
    """El cruce celda por celda para un programa: fisiología del núcleo × plano del motor heredado."""
    program = dict(program or cr.emergency_medicine())
    moves = _moves_by_family()
    published = _published_table()
    blueprints = _blueprint_cells()
    families = sorted(cp.clinical_contexts(), key=lambda row: row["family"])
    cells = []
    for entry in program.get("competencies") or ():
        code = str(entry["code"])
        requirement = pc.required_observables(program, code, published=published)
        for row in families:
            family = row["family"]
            said = pc.verdict(requirement, moves=moves.get(family), family=family)
            plan = blueprints.get((code, family)) or {}
            alternatives = plan.get("alternative_trajectories")
            if said["verdict"] == pc.NOT_DECLARED:
                decided = NEEDS_A_DECLARATION
            elif said["verdict"] in (pc.NEEDS_CAPABILITY, pc.NOT_MEASURED):
                decided = NEEDS_PHYSIOLOGY
            elif plan.get("state") == "COMPLETE_BLUEPRINT_NOT_A_CASE":
                decided = BUILDABLE
            else:
                decided = NEEDS_TRAJECTORIES
            cells.append({
                "competency": code, "family": family,
                "verdict": decided, "meaning": CROSS_MEANING[decided],
                "physiology": said["verdict"], "declared_by": said["declared_by"],
                "needs": said["needs"], "no_writer_moves": said["no_writer_moves"],
                "the_core_reaches_this_family": family in moves,
                "blueprint_state": plan.get("state"),
                "alternative_trajectories": alternatives,
                "supported_interventions": plan.get("supported_interventions"),
            })
    totals = {name: len([cell for cell in cells if cell["verdict"] == name]) for name in CROSS_VERDICTS}
    return {
        "schema": "curricular_physiology_case_cross_v1", "version": MODULE_VERSION,
        "program_id": program.get("program_id"), "document_state": program.get("document_state"),
        "competencies": len(program.get("competencies") or ()), "families": len(families),
        "cells": cells, "totals": totals,
        "families_the_core_does_not_reach": sorted(row["family"] for row in families
                                                   if row["family"] not in moves),
        "engines": which_engine_each_side_measures(),
        "approval": NOT_APPROVED, "not_an_approval": NOT_AN_APPROVAL,
    }


def roadmap(program: Mapping | None = None) -> tuple:
    """Las entradas del roadmap fisiológico del cruce: por familia, con las competencias que esperan.

    Una entrada por familia y observable que ninguna fisiología certificada mueve. No propone un parámetro ni una
    ecuación: nombra la necesidad, que es lo que el punto 7 pide.
    """
    found = cross(program)
    waiting: dict = {}
    for cell in found["cells"]:
        if cell["verdict"] != NEEDS_PHYSIOLOGY:
            continue
        for observable in cell["no_writer_moves"] or ("(the core does not reach this family at all)",):
            waiting.setdefault((cell["family"], observable), set()).add(cell["competency"])
    return tuple({"kind": "PHYSIOLOGY_ROADMAP_ENTRY", "family": family, "observable": observable,
                  "competencies_waiting": tuple(sorted(codes)),
                  "need": (f"en {family} ningún escritor certificado mueve {observable}, así que lo que "
                           f"{', '.join(sorted(codes))} pide observar no puede ocurrir"),
                  "not_a_parameter": "nombra la necesidad; cómo se mueve es una decisión clínica"}
                 for (family, observable), codes in sorted(waiting.items()))


def every_declared_program() -> dict:
    """El puente sobre los tres programas que el registro declara hoy, con la procedencia de cada requisito."""
    out = {}
    for program_id, program in sorted(cr.programs().items()):
        bridged = pc.bridge(program, moves_by_family={name: set(value) for name, value in _moves_by_family().items()},
                            published=_published_table())
        out[program_id] = {"document_state": program["document_state"],
                           "competencies": bridged["competencies"],
                           "declared_by": bridged["declared_by"],
                           "totals": bridged["totals"],
                           "roadmap_entries": len(bridged["roadmap_entries"])}
    return out


def report() -> dict:
    found = cross()
    return {
        "schema": "curricular_physiology_bridge_report_v1", "version": MODULE_VERSION,
        "cross": {key: value for key, value in found.items() if key != "cells"},
        "cells": len(found["cells"]),
        "roadmap_entries": len(roadmap()),
        "every_declared_program": every_declared_program(),
        "approval": NOT_APPROVED,
        "what_this_is_not": ("Un cruce de lectura. Ningún caso se escribió, ninguna oportunidad se declaró, ningún "
                             "marco se aprobó y ninguna fisiología se validó."),
    }


# == las pruebas ==================================================================================================
@pytest.fixture(scope="module")
def crossed() -> dict:
    return cross()


def test_the_cross_covers_every_competency_and_every_bank_family(crossed):
    assert crossed["competencies"] == 11
    assert crossed["families"] == 12
    assert len(crossed["cells"]) == 11 * 12 == 132


def test_every_cell_carries_one_of_the_four_verdicts(crossed):
    assert sum(crossed["totals"].values()) == len(crossed["cells"])
    for cell in crossed["cells"]:
        assert cell["verdict"] in CROSS_VERDICTS
        assert cell["meaning"] == CROSS_MEANING[cell["verdict"]]


def test_only_the_family_with_demonstrated_trajectories_is_buildable(crossed):
    """La medición: lo construible hoy está **en una sola familia**, y es la que tiene trayectorias corridas."""
    buildable = {cell["family"] for cell in crossed["cells"] if cell["verdict"] == BUILDABLE}
    assert buildable == {"gi_bleed"}, sorted(buildable)
    # Y dentro de esa familia, son las competencias cuya fisiología el núcleo cubre entera: 7 de las 11.
    assert crossed["totals"][BUILDABLE] == 7, crossed["totals"]


def test_the_core_does_not_reach_half_of_the_bank(crossed):
    """Seis de las doce familias del banco no tienen ningún escritor certificado del núcleo."""
    assert crossed["families_the_core_does_not_reach"] == [
        "anaphylaxis", "bradycardia", "hypoglycemia", "pneumonia", "renal_colic", "trauma"]
    assert len(crossed["families_the_core_does_not_reach"]) == 6


def test_no_cell_is_blocked_for_want_of_a_declaration_in_emergency_medicine(crossed):
    """Urgencia tiene su tabla publicada, así que ninguna de sus celdas puede quedar sin declaración."""
    assert crossed["totals"][NEEDS_A_DECLARATION] == 0
    for cell in crossed["cells"]:
        assert cell["declared_by"] == pc.REPOSITORY_DECLARATION, cell["competency"]


def test_the_published_table_is_reused_and_not_rewritten():
    import test_curricular_physiology_matrix_analysis as matrix
    assert _published_table() == {code: dict(row) for code, row in matrix.NEEDS.items()}
    assert len(_published_table()) == 11


def test_the_measurement_of_what_moves_is_reused_and_not_rewritten():
    import test_curricular_physiology_matrix_analysis as matrix
    assert sorted(_moves_by_family()) == sorted(matrix.by_family())
    for family, row in matrix.by_family().items():
        assert _moves_by_family()[family] == frozenset(row["moves"])


def test_the_two_sides_measure_two_different_engines(crossed):
    engines = crossed["engines"]
    assert engines["physiology_side"]["engine"] == COMMON_CORE_IN_SHADOW
    assert engines["physiology_side"]["runtime_authority"] is False
    assert engines["intervention_side"]["engine"] == LEGACY_ENGINE
    assert engines["intervention_side"]["runtime_authority"] is True
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_the_roadmap_names_a_need_and_never_a_parameter():
    entries = roadmap()
    assert entries, "there is something the physiology does not reach"
    for entry in entries:
        assert entry["competencies_waiting"]
        assert "decisión clínica" in entry["not_a_parameter"]
        # Ninguna magnitud: lo unico con digitos que una necesidad puede nombrar es el codigo de una competencia.
        resto = entry["need"].replace(str(entry["observable"]), "")
        for code in entry["competencies_waiting"]:
            resto = resto.replace(code, "")
        assert not any(character.isdigit() for character in resto), entry["need"]


def test_a_provisional_programme_declares_its_own_requirement_or_says_nobody_did():
    """Los dos programas provisionales no tienen tabla publicada: su requisito queda `NOT_DECLARED`."""
    found = every_declared_program()
    for program_id in (cr.INTERNAL_MEDICINE, cr.HOSPITAL_MEDICINE):
        row = found[program_id]
        assert row["declared_by"][pc.NOT_DECLARED] == row["competencies"] * len(_moves_by_family())
        assert row["declared_by"][pc.COMPETENCY_DECLARATION] == 0
        assert row["totals"][pc.NOT_DECLARED] == row["competencies"] * len(_moves_by_family())
        assert row["roadmap_entries"] == 0, "una declaración que falta no es un mecanismo que falte"


def test_the_reference_programme_is_the_only_one_with_a_published_table():
    found = every_declared_program()
    assert found[cr.EMERGENCY_MEDICINE]["declared_by"][pc.REPOSITORY_DECLARATION] == 11 * len(_moves_by_family())
    assert found[cr.EMERGENCY_MEDICINE]["declared_by"][pc.NOT_DECLARED] == 0


def test_a_competency_that_declares_its_own_observables_overrides_the_published_table():
    """Lo que declaró quien abrió el documento manda sobre lo que este repositorio dedujo."""
    program = cr.emergency_medicine()
    code = program["competencies"][0]["code"]
    published = _published_table()
    said = pc.required_observables(program, code, published=published)
    assert said["source"] == pc.REPOSITORY_DECLARATION
    declared = {**program, "competencies": [{**program["competencies"][0], "observables": ("lactate",),
                                             "observables_why": "declarado por la competencia"}]}
    mine = pc.required_observables(declared, code, published=published)
    assert mine["source"] == pc.COMPETENCY_DECLARATION
    assert mine["observables"] == ("lactate",)


def test_without_a_measurement_the_bridge_says_so_instead_of_guessing():
    program = cr.emergency_medicine()
    bridged = pc.bridge(program, published=_published_table())
    assert bridged["measurement_supplied"] is False
    assert bridged["totals"][pc.NOT_MEASURED] == 11
    assert bridged["totals"][pc.EXERCISABLE] == 0


def test_the_bridge_refuses_a_competency_that_is_not_the_programmes():
    with pytest.raises(pc.CapabilityError, match="is not a competency of"):
        pc.required_observables(cr.emergency_medicine(), "NO-SUCH-CODE")


def test_the_bridge_declares_what_it_does_not_do():
    said = pc.what_this_does_not_do()
    assert len(said) == 6
    assert any("clinical_core" in item for item in said)
    assert any("validación clínica" in item for item in said)


def test_the_cross_is_deterministic():
    assert cross() == cross()


def test_nothing_here_approves_or_grants(crossed):
    assert crossed["approval"] == NOT_APPROVED
    for program_id, program in cr.programs().items():
        assert cr.approval_of(program) == NOT_APPROVED, program_id
        assert cr.may_be_used_with_residents(program) is False


# == la ruta que empieza por la competencia =======================================================================
def generation_from_competencies(family: str = "gi_bleed") -> dict:
    """`curricular_chain.candidates.from_competency` sobre las once competencias, con la medición inyectada."""
    from curricular_chain import candidates as cand
    program = cr.emergency_medicine()
    demonstrated = {cell["family"] for cell in cross()["cells"]
                    if cell["alternative_trajectories"] == "ALTERNATIVE_TRAJECTORIES_ALREADY_RUN_AND_REVIEWED"
                    "_ON_THIS_FAMILY"}
    rows = {}
    for entry in program["competencies"]:
        code = str(entry["code"])
        rows[code] = cand.from_competency(
            program, code, family=family, training_level=3,
            moves=_moves_by_family().get(family), published=_published_table(),
            alternatives_demonstrated=family in demonstrated)
    return {"family": family, "competencies": len(rows),
            "ready": sorted(code for code, row in rows.items() if row["state"] == cand.READY),
            "not_ready": {code: row["missing"] for code, row in rows.items() if row["state"] != cand.READY},
            "rows": rows}


def test_the_competency_first_route_is_ready_for_exactly_the_cells_the_cross_calls_buildable(crossed):
    """Las dos rutas tienen que dar la misma respuesta, o una de las dos está midiendo otra cosa."""
    said = generation_from_competencies("gi_bleed")
    buildable = sorted(cell["competency"] for cell in crossed["cells"]
                       if cell["family"] == "gi_bleed" and cell["verdict"] == BUILDABLE)
    assert said["ready"] == buildable
    assert len(said["ready"]) == 7 and len(said["not_ready"]) == 4


def test_the_competency_first_route_names_what_is_missing_and_never_only_says_no():
    from curricular_chain import candidates as cand
    said = generation_from_competencies("asthma")
    assert said["ready"] == []
    for code, missing in said["not_ready"].items():
        assert missing, code
        for item in missing:
            assert item in cand.WHAT_CAN_BE_MISSING
            assert cand.MISSING_MEANING[item].strip()
    # En el asma faltan las dos cosas, y se dicen por separado: mecanismo y pluralidad demostrada.
    assert all(cand.MISSING_A_MECHANISM in missing for missing in said["not_ready"].values())
    assert all(cand.MISSING_PLURALITY in missing for missing in said["not_ready"].values())


def test_without_a_measurement_the_route_is_not_ready_and_says_which_half_is_missing():
    from curricular_chain import candidates as cand
    said = cand.from_competency(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                                published=_published_table(), alternatives_demonstrated=True)
    assert said["state"] == cand.NOT_READY
    assert said["missing"] == (cand.MISSING_A_MEASUREMENT,)
    assert said["physiology"]["verdict"] == pc.NOT_MEASURED


def test_a_competency_with_no_declared_requirement_is_a_curricular_gap_not_a_mechanism_gap():
    from curricular_chain import candidates as cand
    said = cand.from_competency(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                                moves=_moves_by_family()["gi_bleed"], alternatives_demonstrated=True)
    assert said["missing"] == (cand.MISSING_A_DECLARATION,)
    assert said["roadmap_entry"] is None, "una declaración que falta no entra en el roadmap fisiológico"


def test_the_competency_first_route_fails_closed_without_the_faculty_decision():
    from curricular_chain import candidates as cand
    generator = cand._generator()
    for builder in (cr.internal_medicine, cr.hospital_medicine):
        program = builder()
        with pytest.raises(generator.NotAuthorized):
            cand.from_competency(program, program["competencies"][0]["code"], family="gi_bleed")


def test_the_competency_first_route_writes_nothing():
    from curricular_chain import candidates as cand
    said = cand.from_competency(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                                moves=_moves_by_family()["gi_bleed"], published=_published_table(),
                                alternatives_demonstrated=True)
    assert said["state"] == cand.READY
    for claim in ("written", "registered_anywhere", "reviewed_by_anybody", "usable_with_residents"):
        assert said[claim] is False, claim
    assert said["approval"] == NOT_APPROVED
    import clinical_cases
    with pytest.raises(Exception):
        clinical_cases.variant_by_id(f"{said['competency']}_{said['family']}")


def test_the_route_reuses_the_proposal_and_does_not_rebuild_it():
    from curricular_chain import candidates as cand
    said = cand.from_competency(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                                moves=_moves_by_family()["gi_bleed"], published=_published_table(),
                                alternatives_demonstrated=True)
    mine = cp.propose(cr.emergency_medicine(), "R2-01", training_level=3, family="gi_bleed")
    assert said["specification"] == mine
