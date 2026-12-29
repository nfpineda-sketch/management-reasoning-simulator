"""El circuito de diseño, medido: del documento al diseño del caso, y la compuerta que impide inventar fisiología.

*[2026-12-29: «Desarrolla el circuito completo documento → competencia → comportamiento observable → oportunidad
educativa → capacidades fisiológicas necesarias → diseño del caso. Donde una competencia necesite un mecanismo
fisiológico que **no existe**, regístralo como necesidad del roadmap fisiológico; **no generes casos que simulen
capacidades inexistentes**.»]*

QUÉ SE MIDE AQUÍ, y no en otro sitio. `curricular_chain.design_circuit` no calcula nada propio: los tres primeros
pasos son los enlaces de `curricular_chain`, el cuarto es `curricular_chain.opportunity`, el quinto es
`curricular_chain.physiology_capability` y el sexto es `curricular_chain.candidates.from_competency`. Lo que esta
capa añade es **una compuerta**, y una compuerta sólo vale si se mide que muerde y que no muerde de más:

* muerde — con un mecanismo que la familia no tiene, el paso del caso **se niega** y la ruta de propuesta **ni
  siquiera se llama**: se comprueba rompiendo `curricular_program.propose` y viendo que el circuito igual termina;
* no muerde de más — las siete competencias que la hemorragia digestiva sí puede ejercitar llegan al diseño, y son
  **exactamente** las mismas siete que la ruta publicada llama `READY`.

Y lo que NO bloquea se mide igual: una oportunidad educativa sin declarar es un hueco **curricular** y no detiene el
diseño; una declarada con una sola alternativa de manejo sí se rechaza, porque es un guion.

LO QUE NO HACE. No escribe ningún caso, no registra nada, no declara ninguna oportunidad para ningún caso del banco,
no aprueba ningún marco, no concede ninguna etapa, no elige ningún parámetro, no llama a ningún modelo y no toca
`clinical_core/`, el lector, los baselines ni ningún registro sellado. La medición de qué mueve cada familia se
**inyecta** desde el arnés que ya la publica.
"""
from __future__ import annotations

import ast
import contextlib
import copy
import json
import os
import pathlib
import re
import tempfile

import pytest

import curricular_chain as cc
import curricular_intake as ci
import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
from curricular_chain import candidates as cand
from curricular_chain import design_circuit as dc
from curricular_chain import opportunity as co
from curricular_chain import physiology_capability as pc

ROOT = pathlib.Path(__file__).resolve().parent
NOT_APPROVED = cs.NOT_APPROVED


def _published() -> dict:
    """La tabla que este repositorio publicó, leída de donde está. No se copia ni se reescribe."""
    import test_curricular_physiology_matrix_analysis as matrix
    return {code: dict(row) for code, row in matrix.NEEDS.items()}


def _moves() -> dict:
    """Qué mueve cada familia, medido por el arnés que ya lo mide. Esta capa no lo recalcula."""
    import test_curricular_physiology_matrix_analysis as matrix
    return {family: frozenset(row["moves"]) for family, row in matrix.by_family().items()}


def _an_opportunity(code: str, **changes) -> dict:
    """Una oportunidad declarada con los seis campos, como una persona docente la entregaría."""
    fields = {
        "competency": code,
        "situation": "el paciente llega con una hemorragia digestiva no controlada y la presión cae",
        "management_alternatives": ("transfundir", "cristaloide", "vasopresor", "pedir control de la fuente"),
        "observable_evidence": ("la presión que el residente obtiene", "lo que dice que espera de la acción"),
        "physiological_capabilities": ("sbp", "la respuesta de la presión a la transfusión"),
        "observation_limitations": ("el control definitivo de la fuente no está modelado más allá de la frontera",),
    }
    fields.update(changes)
    return fields


@pytest.fixture(scope="module")
def measured() -> dict:
    program = cr.emergency_medicine()
    published, moves = _published(), _moves()
    rows = {}
    for family in ("gi_bleed", "asthma"):
        rows[family] = {item["code"]: dc.walk(program, item["code"], family=family, training_level=3,
                                              moves=moves[family], published=published,
                                              alternatives_demonstrated=(family == "gi_bleed"))
                        for item in program["competencies"]}
    return {"program": program, "published": published, "moves": moves, "rows": rows}


# == 1 · la forma del circuito ====================================================================================
def test_the_six_steps_are_the_commissions_order_and_reuse_the_reading_chains_vocabulary():
    assert dc.STEPS == (cc.DOCUMENT, cc.COMPETENCY, cc.BEHAVIOR, cc.OPPORTUNITY,
                        "PHYSIOLOGICAL_CAPABILITY", "CASE_DESIGN")
    # Los cuatro primeros nombres y los tres estados son **los mismos objetos** que la cadena de lectura: dos
    # vocabularios para lo mismo serían dos verdades.
    assert (dc.PRESENT, dc.MISSING, dc.REFUSED) == (cc.PRESENT, cc.MISSING, cc.REFUSED)
    assert dc.STEP_STATES == cc.LINK_STATES
    assert sorted(dc.RESOLVED_BY) == sorted(dc.STEPS)
    for step, who in dc.RESOLVED_BY.items():
        assert who.startswith("curricular_chain"), (step, who)


def test_every_step_is_walked_and_the_result_says_where_it_stops(measured):
    said = measured["rows"]["gi_bleed"]["R2-01"]
    assert [row["step"] for row in said["steps"]] == list(dc.STEPS)
    assert said["states"][dc.CASE_DESIGN] == dc.PRESENT
    assert said["reached_the_design"] is True
    assert said["first_step_not_resolved"] == cc.OPPORTUNITY, "nadie declaró una oportunidad, y eso se dice"


# == 2 · la compuerta muerde ======================================================================================
def test_the_gate_bites_exactly_where_the_family_moves_nothing_the_competency_needs(measured):
    reached = sorted(code for code, row in measured["rows"]["gi_bleed"].items() if row["reached_the_design"])
    refused = sorted(code for code, row in measured["rows"]["gi_bleed"].items()
                     if row["refused_for_a_missing_mechanism"])
    assert len(reached) == 7 and len(refused) == 4, (reached, refused)
    assert not set(reached) & set(refused)
    asthma = measured["rows"]["asthma"]
    assert [code for code, row in asthma.items() if row["reached_the_design"]] == []
    assert len([code for code, row in asthma.items() if row["refused_for_a_missing_mechanism"]]) == 11


def test_the_two_routes_agree_cell_by_cell(measured):
    """Si no coincidieran, una de las dos rutas estaría midiendo otra cosa."""
    program, published, moves = measured["program"], measured["published"], measured["moves"]
    for family in ("gi_bleed", "asthma"):
        for code, row in measured["rows"][family].items():
            said = cand.from_competency(program, code, family=family, training_level=3,
                                        moves=moves[family], published=published,
                                        alternatives_demonstrated=(family == "gi_bleed"))
            assert (said["state"] == cand.READY) == row["reached_the_design"], (family, code)


def test_a_refused_cell_produces_no_specification_and_names_the_route_it_did_not_call(measured):
    row = next(item for item in measured["rows"]["asthma"].values() if item["refused_for_a_missing_mechanism"])
    design = next(step for step in row["steps"] if step["step"] == dc.CASE_DESIGN)
    assert design["state"] == dc.REFUSED
    assert design["specification"] is None and design["designed"] is False
    assert design["why"] == dc.NO_CASE_ON_A_MISSING_MECHANISM
    assert design["the_route_was_not_called"] == "curricular_chain.candidates.from_competency"
    assert design["roadmap_entry"]["kind"] == "PHYSIOLOGY_ROADMAP_ENTRY"


def test_the_proposal_route_is_not_merely_marked_it_is_never_called(monkeypatch):
    """La prueba estructural: con `cp.propose` roto, un caso sin mecanismo **igual** termina el circuito.

    Marcar `NOT_READY` y producir la propuesta de todos modos es lo que el encargo prohíbe. Se rompe la función que
    la produciría: si el circuito la llamara, esta prueba reventaría.
    """
    def nunca(*args, **kwargs):
        raise AssertionError("cp.propose no debe llamarse cuando el mecanismo no existe")

    monkeypatch.setattr(cp, "propose", nunca)
    said = dc.walk(cr.emergency_medicine(), "R1-04", family="asthma", training_level=3,
                  moves=_moves()["asthma"], published=_published(), alternatives_demonstrated=True)
    assert said["refused_for_a_missing_mechanism"] is True
    assert said["states"][dc.CASE_DESIGN] == dc.REFUSED
    # Y la ruta publicada se niega en el MISMO sitio, con `cp.propose` igual de roto.
    row = cand.from_competency(cr.emergency_medicine(), "R1-04", family="asthma", training_level=3,
                               moves=_moves()["asthma"], published=_published(),
                               alternatives_demonstrated=True)
    assert row["state"] == cand.NOT_READY and cand.MISSING_A_MECHANISM in row["missing"]
    assert row["specification"] is None
    assert row["specification_withheld_because"] == cand.SPECIFICATION_WITHHELD


def test_the_proposal_route_is_still_called_when_the_mechanism_is_there(monkeypatch):
    """Y la compuerta no muerde de más: donde la fisiología está, la propuesta sí se produce."""
    llamadas = []
    original = cp.propose

    def contando(*args, **kwargs):
        llamadas.append(args[1] if len(args) > 1 else kwargs.get("competency_code"))
        return original(*args, **kwargs)

    monkeypatch.setattr(cp, "propose", contando)
    said = dc.walk(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                  moves=_moves()["gi_bleed"], published=_published(), alternatives_demonstrated=True)
    assert said["reached_the_design"] is True
    assert llamadas == ["R2-01"]
    design = next(step for step in said["steps"] if step["step"] == dc.CASE_DESIGN)
    assert design["specification"] == original(cr.emergency_medicine(), "R2-01", training_level=3,
                                               family="gi_bleed")


# == 3 · la oportunidad educativa =================================================================================
def test_an_undeclared_opportunity_is_a_curricular_gap_and_does_not_block_the_design(measured):
    row = measured["rows"]["gi_bleed"]["R2-01"]
    step = next(item for item in row["steps"] if item["step"] == cc.OPPORTUNITY)
    assert step["state"] == dc.MISSING and step["declared"] is False
    assert step["blocks_the_design"] is False
    assert step["why"] == dc.OPPORTUNITY_IS_A_CURRICULAR_GAP
    assert row["reached_the_design"] is True, "un hueco curricular no es un hueco de fisiología"
    assert co.declared_for_the_bank()["count"] == 0, "y sigue sin declararse ninguna para el banco"


def test_a_declared_opportunity_resolves_its_step_with_its_six_fields():
    said = dc.walk(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                  moves=_moves()["gi_bleed"], published=_published(),
                  opportunity=_an_opportunity("R2-01"), alternatives_demonstrated=True)
    step = next(item for item in said["steps"] if item["step"] == cc.OPPORTUNITY)
    assert step["state"] == dc.PRESENT and step["declared"] is True
    assert tuple(step["fields"]) == co.FIELDS
    assert step["management_alternatives"] == 4
    assert said["resolved"] == len(dc.STEPS) and said["first_step_not_resolved"] is None


def test_a_single_alternative_opportunity_is_refused_because_it_is_a_script():
    said = dc.walk(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                  moves=_moves()["gi_bleed"], published=_published(),
                  opportunity=_an_opportunity("R2-01", management_alternatives=("transfundir",)),
                  alternatives_demonstrated=True)
    step = next(item for item in said["steps"] if item["step"] == cc.OPPORTUNITY)
    assert step["state"] == dc.REFUSED and "guion" in step["why"]
    assert said["reached_the_design"] is True, "la guarda es del paso 4 y no castiga al paso 6"


def test_an_opportunity_declared_for_another_competency_speaks_for_nobody():
    said = dc.walk(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                  moves=_moves()["gi_bleed"], published=_published(),
                  opportunity=_an_opportunity("R1-04"), alternatives_demonstrated=True)
    step = next(item for item in said["steps"] if item["step"] == cc.OPPORTUNITY)
    assert step["state"] == dc.REFUSED and "R1-04" in step["why"]


def test_what_the_opportunity_names_in_words_never_becomes_the_physiological_verdict():
    """Las capacidades que la oportunidad nombra en prosa y los observables medidos son dos cosas, y se separan."""
    inventada = _an_opportunity("R2-01", physiological_capabilities=("un mecanismo que no existe en ninguna parte",))
    said = dc.walk(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                  moves=_moves()["gi_bleed"], published=_published(), opportunity=inventada,
                  alternatives_demonstrated=True)
    step = next(item for item in said["steps"] if item["step"] == cc.OPPORTUNITY)
    assert step["named_in_words_but_not_as_an_observable"] == ("un mecanismo que no existe en ninguna parte",)
    assert said["states"]["PHYSIOLOGICAL_CAPABILITY"] == dc.PRESENT, "el veredicto no cambia por una prosa"
    assert said["reached_the_design"] is True


# == 4 · lo que falta se nombra por separado ======================================================================
def test_without_a_measurement_there_is_no_verdict_and_no_guess():
    said = dc.walk(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                  published=_published(), alternatives_demonstrated=True)
    assert said["measurement_supplied"] is False
    assert said["states"]["PHYSIOLOGICAL_CAPABILITY"] == dc.MISSING
    design = next(step for step in said["steps"] if step["step"] == dc.CASE_DESIGN)
    assert design["state"] == dc.MISSING and design["missing"] == (cand.MISSING_A_MEASUREMENT,)
    assert design["specification"] is None and design["roadmap_entry"] is None


def test_without_a_declaration_nothing_enters_the_physiological_roadmap():
    said = dc.walk(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                  moves=_moves()["gi_bleed"], alternatives_demonstrated=True)
    assert said["states"]["PHYSIOLOGICAL_CAPABILITY"] == dc.MISSING
    assert said["roadmap_entry"] is None, "una declaración que falta no es un mecanismo que falte"
    design = next(step for step in said["steps"] if step["step"] == dc.CASE_DESIGN)
    assert design["missing"] == (cand.MISSING_A_DECLARATION,)


def test_a_programme_whose_document_nobody_verified_never_reaches_the_design():
    for builder in (cr.internal_medicine, cr.hospital_medicine):
        program = builder()
        code = program["competencies"][0]["code"]
        said = dc.walk(program, code, family="gi_bleed", training_level=3, moves=_moves()["gi_bleed"],
                       published=_published(), alternatives_demonstrated=True)
        # El eslabón del documento no «falta»: una guarda lo **rechaza**, que es más fuerte y es lo correcto.
        assert said["states"][cc.DOCUMENT] == dc.REFUSED, program["program_id"]
        assert said["reached_the_design"] is False
        design = next(step for step in said["steps"] if step["step"] == dc.CASE_DESIGN)
        assert design["state"] == dc.REFUSED and design["specification"] is None
        assert program["document_state"] in design["why"] and "decisión docente" in design["why"]
        assert design["the_route_was_not_called"] == "curricular_chain.candidates.from_competency"
        # Y la negativa que se da es la categórica, no la de la declaración que también falta.
        assert said["states"]["PHYSIOLOGICAL_CAPABILITY"] == dc.MISSING
        assert design["roadmap_entry"] is None


# == 5 · el registro de necesidades del roadmap ===================================================================
@pytest.fixture(scope="module")
def registered() -> dict:
    return dc.roadmap(cr.emergency_medicine(), moves_by_family=_moves(), published=_published())


def test_the_roadmap_registers_every_need_grouped_by_family_and_observable(registered):
    assert registered["cells"] == 66, registered["cells"]
    assert registered["entries_before_grouping"] == 51
    assert registered["need_count"] == 27
    for need in registered["needs"]:
        assert need["family"] in registered["families"]
        assert need["observable"] and need["competencies"] >= 1
        assert len(need["competencies_waiting"]) == need["competencies"]


def test_no_registered_need_carries_a_magnitude(registered):
    """Lo único con dígitos que una necesidad puede nombrar es un código de competencia o un observable."""
    codes = [item["code"] for item in cr.emergency_medicine()["competencies"]]
    for need in registered["needs"]:
        texto = need["need"] + " " + need["not_a_parameter"]
        for code in codes:
            texto = texto.replace(code, " ")
        texto = texto.replace(need["observable"], " ").replace(str(need["competencies"]), " ")
        assert not re.search(r"\d", texto), need


def test_the_roadmap_says_nothing_when_nobody_measured():
    said = dc.roadmap(cr.emergency_medicine(), moves_by_family={}, published=_published())
    assert said["need_count"] == 0 and said["needs"] == ()
    assert said["totals"][pc.NOT_MEASURED] == 11


def test_a_provisional_programme_registers_no_need(registered):
    for builder in (cr.internal_medicine, cr.hospital_medicine):
        said = dc.roadmap(builder(), moves_by_family=_moves(), published=_published())
        assert said["need_count"] == 0, said["program_id"]
        assert said["totals"][pc.NOT_DECLARED] == said["cells"]


# == 6 · el eslabón del documento de Interna y Hospital Medicine, que es donde la cadena se corta ==================
def _a_verified_declaration(program_id: str, specialty: str) -> dict:
    """La declaración que entregaría una persona que **sí** abrió el documento oficial. Nada de esto se verificó."""
    return {
        "program_id": program_id,
        "document_state": ci.VERIFIED,
        "document": {"organization": "(la organización cuyo documento se abriera)",
                     "document": "(el título del documento)", "version": "(la versión de la portada)",
                     "url": "(el enlace del documento)", "verified_on": "2026-12-28",
                     "verified_by": "una persona con el documento delante", "specialty": specialty,
                     "page_convention": "la numeración impresa del PDF"},
        "competencies": [{"code": "SIN-VERIFICAR-1", "label": "una competencia que nadie ha transcrito",
                          "locator": "(página / sección)", "training_year": 1,
                          "behaviors": [{"behavior": "States the working model", "locator": "(página)"}],
                          "observables": ["sbp"], "observables_why": "lo declararía quien abrió el documento"}],
    }


@contextlib.contextmanager
def _intake(declaration: dict):
    before = os.environ.get(ci.INTAKE_DIR_ENV)
    with tempfile.TemporaryDirectory() as carpeta:
        pathlib.Path(carpeta, "declaration.json").write_text(json.dumps(declaration), encoding="utf-8")
        os.environ[ci.INTAKE_DIR_ENV] = carpeta
        try:
            yield
        finally:
            if before is None:
                os.environ.pop(ci.INTAKE_DIR_ENV, None)
            else:
                os.environ[ci.INTAKE_DIR_ENV] = before


def test_a_verified_intake_for_internal_or_hospital_medicine_is_read_and_then_ignored():
    """**Hallazgo material.** Para estas dos especialidades la verificación del documento no basta: su entrada se
    ignora.

    `curricular_registry.IN_CODE` declara en código a Urgencia, a Interna, a Hospital Medicine y a la combinada
    superada, y la regla —deliberada— es que una entrada **no reemplaza** un programa declarado en código. La
    consecuencia, medida aquí y no supuesta: el día que alguien abra los *Milestones* de la ACGME y llene la entrada
    con los tres campos de la verificación, el registro la **leerá**, la pasará por la puerta y la **ignorará**;
    seguirá sirviendo la muestra provisional y `may_read_evidence` seguirá en `False`. Es decir que hoy verificar el
    documento de estas dos exigiría **editar `curricular_registry.py`**, que es justo el costo que la línea de
    adaptabilidad mide en cero para una especialidad nueva.

    No se repara aquí: que una entrada verificada mande sobre una declaración en código es una **decisión**, porque
    la precedencia actual es una guarda puesta a propósito.
    """
    for program_id, specialty in ((cr.INTERNAL_MEDICINE, "internal_medicine"),
                                  (cr.HOSPITAL_MEDICINE, "hospital_medicine")):
        with _intake(_a_verified_declaration(program_id, specialty)):
            found = cr.intake()
            assert found["programs"] == {}, program_id
            assert found["ignored"] == {program_id: "declared in code by this module: an intake does not replace it"}
            served = cr.programs()[program_id]
            assert served["document_state"] == ci.PROVISIONAL, program_id
            assert cr.may_read_evidence(served) is False
            assert [item["code"] for item in served["competencies"]] != ["SIN-VERIFICAR-1"]


def test_the_same_declaration_under_a_new_specialtys_identifier_is_served():
    """El control en la otra dirección: la entrada no está rota, y por eso el hallazgo anterior es de precedencia.

    La **misma** declaración, con un identificador que el módulo no declara en código, se carga, se sirve y lee la
    evidencia de un encuentro real. Lo que corta la cadena de Interna y de Hospital Medicine es exactamente estar en
    `IN_CODE`, y nada más.
    """
    probe = "A_SPECIALTY_THIS_MODULE_DOES_NOT_DECLARE_IN_CODE"
    assert probe not in cr.IN_CODE
    with _intake(_a_verified_declaration(probe, "a_probe")):
        found = cr.intake()
        assert sorted(found["programs"]) == [probe], found
        served = cr.programs()[probe]
        assert served["document_state"] == ci.VERIFIED
        assert cr.may_read_evidence(served) is True
        assert [item["code"] for item in served["competencies"]] == ["SIN-VERIFICAR-1"]


def test_filling_the_published_template_would_create_a_fourth_programme_and_undo_the_separation():
    """**Segundo hallazgo material**, del mismo tramo y más agudo de lo que parecía.

    La única plantilla publicada para estas dos especialidades es
    `curricular_internal_medicine.intake_template()`, y su `program_id` es `INTERNAL_HOSPITAL_MEDICINE`, que **no
    coincide con ninguna constante del registro**: ni con la de Interna, ni con la de Hospital Medicine, ni siquiera
    con la combinada que la separación del 2026-12-22 dejó superada (`..._ADAPTABILITY_TEST`). Como no está en
    `IN_CODE`, una persona que la rellene y la verifique **no actualiza ninguna de las dos**: se carga y se sirve un
    **cuarto** programa, combinado, junto a las dos declaraciones provisionales, deshaciendo en silencio la
    separación que cerró `TD-252`.

    Medido aquí, no supuesto. No se repara en esta línea, y por una razón: apuntar la plantilla al identificador
    separado la dejaría cayendo en el hallazgo anterior —una entrada que el registro ignora—, de modo que el arreglo
    silencioso cambiaría un cuarto programa por un no-op igual de silencioso. Las dos cosas se arreglan juntas y con
    una decisión.
    """
    import curricular_internal_medicine as im
    template = im.intake_template()
    assert template["program_id"] == "INTERNAL_HOSPITAL_MEDICINE"
    assert template["program_id"] not in cr.IN_CODE
    assert template["program_id"] not in cr.programs()
    assert template["program_id"] not in cr.superseded_programs()
    assert cr.INTERNAL_HOSPITAL_MEDICINE.startswith(template["program_id"]) and \
        cr.INTERNAL_HOSPITAL_MEDICINE != template["program_id"]
    rellena = copy.deepcopy(template)
    rellena["document_state"] = ci.VERIFIED
    rellena["document"].update({"organization": "(la organización)", "document": "(el documento)",
                                "version": "(la portada)", "url": "(el enlace)", "verified_on": "2026-12-28",
                                "verified_by": "una persona con el documento delante",
                                "page_convention": "la numeración impresa del PDF"})
    for competency in rellena["competencies"]:
        competency["code"] = "SIN-VERIFICAR-1"
        competency["locator"] = "(página / sección)"
        for behavior in competency["behaviors"]:
            behavior["locator"] = "(página / sección)"
    with _intake(rellena):
        served = cr.programs()
        assert template["program_id"] in served, "la plantilla rellena se sirve como un programa propio"
        assert sorted(served) == sorted([cr.EMERGENCY_MEDICINE, cr.HOSPITAL_MEDICINE, cr.INTERNAL_MEDICINE,
                                         template["program_id"]])
        # Y las dos separadas siguen provisionales: la verificación no llegó a ninguna de ellas.
        for program_id in (cr.INTERNAL_MEDICINE, cr.HOSPITAL_MEDICINE):
            assert cr.may_read_evidence(served[program_id]) is False, program_id


# == 7 · lo que esta capa no hace, comprobado =====================================================================
def test_the_circuit_writes_nothing_and_approves_nothing(measured):
    for family in measured["rows"]:
        for said in measured["rows"][family].values():
            for claim in ("case_written", "registered_anywhere", "reviewed_by_anybody", "usable_with_residents"):
                assert said[claim] is False, (family, claim)
            assert said["approval"] == NOT_APPROVED
    assert len(dc.what_this_does_not_do()) == 7


def test_the_module_branches_on_no_specialty_and_imports_no_test_module():
    tree = ast.parse((ROOT / "curricular_chain" / "design_circuit.py").read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            imported.add(node.module.split(".")[0])
    assert imported == {"__future__", "typing", "curricular_chain", "curricular_registry"}, sorted(imported)
    assert not any(name.startswith("test_") for name in imported)
    assert "clinical_core" not in imported and "clinical_cases" not in imported
    code = "\n".join(line for line in ast.unparse(tree).splitlines() if not line.lstrip().startswith("#"))
    assert not re.search(r"specialty[\"\']?\s*(?:==|!=|\bin\b)|\bif\b[^\n]*\bspecialty\b", code, re.I)


def test_the_walk_is_deterministic():
    first = dc.walk(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                   moves=_moves()["gi_bleed"], published=_published(), alternatives_demonstrated=True)
    second = dc.walk(cr.emergency_medicine(), "R2-01", family="gi_bleed", training_level=3,
                    moves=_moves()["gi_bleed"], published=_published(), alternatives_demonstrated=True)
    assert copy.deepcopy(first) == second


def test_a_step_or_a_state_this_circuit_does_not_have_fails_closed():
    with pytest.raises(dc.DesignCircuitError):
        dc._step("A_STEP_THAT_DOES_NOT_EXIST", dc.PRESENT, why="")
    with pytest.raises(dc.DesignCircuitError):
        dc._step(dc.CASE_DESIGN, "A_STATE_THAT_DOES_NOT_EXIST", why="")
