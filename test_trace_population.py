"""FD-TPOP: la ocupación real del registro determinista, control por control.

Cada afirmación de `test_trace_population_analysis.py` se mide aquí sobre MATERIAL REAL y ninguna se da por buena sin
su contraprueba. El material es el mismo que midieron las capas del razonamiento, y es escaso, así que se dice con su
número: el encuentro de desarrollo publicado con el texto que una persona escribió en la página (2 pasos) y los dos
encuentros del banco que el motor real juega con decisiones autoradas (2 pasos cada uno). **Tres** encuentros, **seis**
pasos. Las sondas construidas a propósito se nombran sondas en el nombre de su prueba y nunca se presentan como
evidencia de que alguien razonara o dejara de hacerlo: miden la capa de lectura.

Los tres ceros que esta capa afirma llevan cada uno su control positivo, porque un cero sin control no dice nada:

* **0 celdas derivadas de un modelo** — y el campo del modelo SÍ se llena cuando se lee con un perfil
  (`the_model_expectation_probe`), así que el cero es una separación y no un campo muerto;
* **la reflexión posterior no aterriza en ningún campo de ningún paso** — y la medición SÍ encuentra la frase cuando
  se la pone dentro de una casilla a propósito (`the_reflection_probe`);
* **0 problemas de puntaje** — y `score_problems` SÍ caza un puntaje cuando se le mete uno (`the_score_probe`).

Sin IA, sin reloj y sin azar: la tabla es una función pura del registro y se repite.
"""
from __future__ import annotations

import ast
import json
import pathlib
from copy import deepcopy

import pytest

import clinical_trace as ct
import clinical_trace_view as ctv
import curricular_behaviors as cb
import curricular_view as cv
import test_competency_e2e_chain as e2e
import test_management_trace_eight_pieces_analysis as ep
import test_reasoning_adaptation_analysis as mra
import test_reasoning_evidence as mre
import test_trace_population_analysis as tp

ROOT = pathlib.Path(__file__).resolve().parent
MODULES = ("test_trace_population_analysis", "test_trace_population")

from test_core_certification_preview import lineage_reading_token  # `TD-2952`: la clave nombra la lectura

TRACES: dict = {}

#: `TD-2952`: la memoización de verdad, con la lectura del linaje **en la clave**. `TRACES` queda como la vista plana
#: que leen las pruebas --sus veinticuatro usos no cambian-- y se rellena desde aquí, de modo que dos lecturas del
#: linaje ocupan entradas distintas en vez de que la segunda reciba lo que midió la primera.
_BY_READING: dict = {}

#: Una revisión posterior de un intento. Es una sonda de INTENTO: las preguntas son las de la aplicación y el texto
#: no es de ningún residente.
REVIEW_PROBE: dict = {"payload": {"session": {"precomparison_decision_review": {
    "decision-2": {"working_model_update": "the refill stayed long after the pressure rose",
                   "alternative_action": "I would call gastroenterology sooner"}}}}}


@pytest.fixture(scope="module", autouse=True)
def material():
    # `TD-2952`: la clave **nombra la lectura del linaje**. Las cadenas se juegan contra el motor, cuyo núcleo activo
    # depende del linaje: con una clave que no lo nombrara, una segunda lectura bajo la vista previa reusaría las
    # trayectorias medidas sin ella. Es la forma que `TD-2410` cerró en otros trece sitios.
    if lineage_reading_token() not in _BY_READING:
        page = json.loads(mra.PAGE_ENCOUNTER.read_text(encoding="utf-8"))["events"]
        built = {"PAGE": ct.read(page)}
        for chain_set in e2e.SETS:
            built[chain_set.id] = e2e.trace_of(e2e.play(chain_set.case_id, chain_set.turns), chain_set)
        _BY_READING[lineage_reading_token()] = built
    TRACES.clear()
    TRACES.update(_BY_READING[lineage_reading_token()])
    return TRACES


def _summary() -> dict:
    return tp.over(TRACES)


# == a · lo declarado: nada se elige aquí ===========================================================================
def test_a1_the_twelve_of_the_mandate_are_not_in_the_tree_and_this_layer_says_so():
    """La premisa del encargo que no se pudo verificar: la lista de doce no está en el repositorio."""
    found = tp.fields_of_the_pieces()
    assert "DOCE" in found["the_twelve"] and "no está en el repositorio" in found["the_twelve"]
    # lo que sí está declarado, y es sobre lo que se mide
    assert found["count"] == len(ep.EIGHT_PIECES) == 8
    assert len(mre.DIMENSIONS) == 7
    assert found["approval"] == cb.PROPOSED


def test_a2_every_field_comes_from_the_declaration_and_none_is_chosen_in_this_module():
    """Ningún campo de la tabla está elegido aquí: todos salen de `ep.pieces()`, que los lee de las dimensiones."""
    found = tp.fields_of_the_pieces()
    from_ep = {row["piece"]: tuple(row["fields"]) for row in ep.pieces()["pieces"]}
    assert {row["piece"]: row["fields"] for row in found["pieces"]} == from_ep
    assert found["every_field_is_a_path_of_a_step"] is True
    for path in found["fields"]:
        assert path in cv.STEP_PATHS
    # y se comprueba por el TEXTO del módulo que no declara ninguna tabla de campos propia
    source = (ROOT / "test_trace_population_analysis.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    assigned = {target.id for node in ast.walk(tree) if isinstance(node, ast.Assign)
                for target in node.targets if isinstance(target, ast.Name)}
    assert not {name for name in assigned if name.endswith("_PATHS") or name.endswith("_FIELDS")
                } - {"FORBIDDEN_WORDS"}


def test_a3_the_population_states_are_four_each_with_its_meaning_and_none_is_a_grade():
    assert len(tp.POPULATION_STATES) == 4
    assert set(tp.POPULATION_MEANING) == set(tp.POPULATION_STATES)
    for text in list(tp.POPULATION_MEANING.values()) + list(tp.WHO_MEANING.values()):
        assert tp.score_problems(text) == []
    # el silencio del residente dice, con todas las letras, que no es un fallo
    assert "no es una omisión" in tp.POPULATION_MEANING[tp.NOT_EXPRESSED]
    assert "no es un hallazgo sobre el residente" in tp.POPULATION_MEANING[tp.NOT_EXPRESSED].lower()
    # y dice que `NOT_EXPRESSED` sólo es SU silencio si alguna casilla se lo preguntó
    assert "si ninguna lo hace" in tp.POPULATION_MEANING[tp.NOT_EXPRESSED]


# == b · la ocupación, medida sobre el material real =================================================================
def test_b1_the_table_covers_every_piece_in_every_step_of_every_real_encounter():
    found = _summary()
    assert found["encounters"] == ("E2E-R1-04-PULMONARY-EDEMA", "E2E-R2-01-GI-BLEED", "PAGE")
    assert sum(len(trace["steps"]) for trace in TRACES.values()) == 6
    # 18 campos declarados por los ocho renglones de las piezas, sobre 6 pasos
    per_step = sum(len(row["fields"]) for row in tp.fields_of_the_pieces()["pieces"])
    assert found["cell_count"] == per_step * 6 == 108
    assert sum(found["by_state"].values()) == found["cell_count"]


def test_b2_every_cell_state_is_derived_from_the_record_and_not_declared():
    """El estado de cada celda se vuelve a derivar aquí, leyendo el registro, y tiene que coincidir."""
    for name, trace in TRACES.items():
        table = tp.population(trace, encounter=name)
        for cell in table["cells"]:
            step = next(s for s in trace["steps"] if s["n"] == cell["step"])
            item = mre._at(step, cell["field"])
            if isinstance(item, dict) and "value" in item:
                value = item["value"]
                if value in (None, "", (), [], {}, ct.NOT_RECORDED):
                    assert cell["state"] == tp.NOTHING_RECORDED, cell
                elif value == ct.NOT_EXPRESSED:
                    assert cell["state"] == tp.NOT_EXPRESSED, cell
                else:
                    assert cell["state"] == tp.CARRIES, cell
                    assert cell["provenance"] == item["provenance"]


def test_b3_no_field_of_the_eight_pieces_is_missing_from_this_version_of_the_record():
    """Lo que esta medición encontró: de los cuatro estados, el de «no hay campo» sale CERO veces."""
    found = _summary()
    assert found["by_state"][tp.NO_FIELD] == 0
    # y el estado existe y se puede alcanzar: una ruta inventada cae en él
    probe = tp._carried(TRACES["PAGE"]["steps"][0], "reasoning.what_nobody_declares")
    assert probe["state"] == tp.NO_FIELD


def test_b4_what_is_empty_and_why_over_the_real_material():
    """El hallazgo de esta capa, con sus números: 82 celdas llevan algo, 11 son silencio y 15 no se registraron."""
    found = _summary()
    assert found["by_state"][tp.CARRIES] == 82
    assert found["by_state"][tp.NOT_EXPRESSED] == 11
    assert found["by_state"][tp.NOTHING_RECORDED] == 15
    # y cada celda vacía lleva una razón, nunca ninguna
    for table in found["tables"].values():
        for cell in table["cells"]:
            if cell["state"] != tp.CARRIES:
                assert cell["why_it_is_empty"], cell


def test_b5_the_three_fields_that_never_carry_in_any_real_step_are_named_with_their_reason():
    found = _summary()
    never = {row["field"]: row for row in found["fields_that_never_carry_in_any_real_step"]}
    assert set(never) == {"observed.events", "reasoning.rationale", "reassessment.timing"}
    # dos son del mecanismo: el campo existe y el encuentro no guardó nada donde estaría
    for path in ("observed.events", "reassessment.timing"):
        assert never[path]["in_every_step_it_is"] == tp.NOTHING_RECORDED
        assert never[path]["class"] == mre.CAPTURE
    # la tercera lleva `NOT_EXPRESSED` y AUN ASÍ es del mecanismo, porque ninguna casilla la pregunta
    assert never["reasoning.rationale"]["in_every_step_it_is"] == tp.NOT_EXPRESSED
    assert never["reasoning.rationale"]["class"] == mre.CAPTURE
    # ninguna de las tres la pregunta una casilla de pantalla
    assert all(row["a_box_asks_for_it"] is False for row in never.values())


def test_b6_a_silence_of_the_resident_never_receives_a_limitation_of_the_simulator():
    """La regla dura: el silencio en una casilla que SÍ se pregunta no es ninguna de las cuatro clases."""
    found = _summary()
    silences = [c for table in found["tables"].values() for c in table["cells"]
                if c["state"] == tp.NOT_EXPRESSED
                and c["why_it_is_empty"].get("a_box_on_screen_asked_for_it")]
    assert silences
    for cell in silences:
        why = cell["why_it_is_empty"]
        assert why["limitation"] is None and why["is_one_of_the_four_classes"] is False
        assert "no es un fallo" in why["what_it_is_not"] or "omisión" in why["what_it_is_not"]
    # y al revés: una celda no registrada SÍ recibe una de las cuatro
    recorded_nothing = [c for table in found["tables"].values() for c in table["cells"]
                        if c["state"] == tp.NOTHING_RECORDED]
    assert recorded_nothing
    for cell in recorded_nothing:
        assert cell["why_it_is_empty"]["class"] in mre.LIMITATION_CLASSES


def test_b6b_not_expressed_means_two_different_things_and_only_one_is_the_persons_silence():
    """El hallazgo material: de las 11 celdas `NOT_EXPRESSED`, **9** están en campos que ninguna casilla pregunta.

    Leer esas nueve como «el residente no lo expresó» atribuye a una persona un silencio que nadie le pidió romper,
    que es exactamente lo que el apartado 28 prohíbe. Van separadas, y las nueve son del mecanismo.
    """
    found = _summary()
    assert found["silence_of_the_resident_in_a_field_a_box_asks_for"] == 2
    assert found["empty_composition_in_a_field_no_box_asks_for"] == 9
    assert (found["silence_of_the_resident_in_a_field_a_box_asks_for"]
            + found["empty_composition_in_a_field_no_box_asks_for"]) == found["by_state"][tp.NOT_EXPRESSED] == 11
    composed = [c for table in found["tables"].values() for c in table["cells"]
                if c["state"] == tp.NOT_EXPRESSED
                and not c["why_it_is_empty"].get("a_box_on_screen_asked_for_it")]
    for cell in composed:
        why = cell["why_it_is_empty"]
        assert why["class"] == mre.CAPTURE
        assert "no que la persona callara" in why["it_must_not_be_read_as_the_residents_silence"]
    # las nueve están en las dos ranuras que la aplicación COMPONE del texto libre
    assert {cell["field"] for cell in composed} == {"reasoning.rationale", "priority"}


def test_b8_the_cell_count_counts_piece_by_field_pairs_and_says_so():
    found = _summary()
    assert found["cell_count"] == 108
    assert found["distinct_field_and_step_pairs"] == 72
    assert "no campos distintos" in found["a_field_can_belong_to_two_pieces"]


def test_b7_a_piece_is_never_reported_as_present_or_absent_when_only_some_of_its_fields_carry():
    """La unidad es el campo: una pieza con dos campos y uno lleno no se declara ni presente ni ausente."""
    found = _summary()
    partial = [row for table in found["tables"].values() for row in table["pieces_by_step"]
               if row["fields_that_carry"] and not row["every_field_carries"]]
    assert partial, "el material real tiene piezas parcialmente ocupadas y esa es la razón de medir por campo"
    for row in partial:
        assert row["every_field_carries"] is False and row["no_field_carries"] is False
        assert "no es" in row["what_that_is_not"]
    # «qué cree que está pasando» es la pieza de dos campos de la que sólo uno se llena, en los SEIS pasos
    hypothesis = [row for table in found["tables"].values() for row in table["pieces_by_step"]
                  if row["dimension"] == "HYPOTHESIS"]
    assert len(hypothesis) == 6
    assert all(row["how_many_of_its_fields_carry"] == "1 de 2" for row in hypothesis)


# == c · el motor y la persona, que nunca se confunden ===============================================================
def test_c1_who_put_each_value_adds_up_exactly_and_the_person_is_never_the_engine():
    found = _summary()
    assert found["the_four_who_add_up_to_the_carried_cells"] is True
    assert found["by_who"][tp.THE_PERSON] == 43
    assert found["by_who"][tp.THE_SIMULATOR] == 33
    assert found["no_carried_cell_is_attributed_to_the_resident_without_its_provenance"] is True
    # lo no atribuido son rutas de GRUPO (`reasoning`), que no son un campo con valor
    assert found["every_unattributed_carried_cell_is_a_group_path"] is True
    assert found["the_unattributed_carried_cells_are_group_paths"] == ("reasoning",)


def test_c2_the_model_expectation_is_a_field_of_another_piece_and_the_application_reads_with_no_profile():
    found = tp.the_model_expectation_is_a_field_of_its_own(TRACES)
    assert found["the_field_exists"] is True
    assert found["it_is_a_field_of_one_of_the_eight_pieces"] is False
    assert found["the_resident_expectation_is_a_different_field"] is True
    assert found["the_application_reads_with_no_profile"] is True
    assert ctv.PROFILE is ct.NO_PROFILE
    assert found["steps_of_the_real_material_that_carry_it"] == ()
    assert _summary()["model_derived_cells"] == 0


def test_c3_the_model_expectation_probe_fills_the_field_so_the_zero_above_means_something():
    """Control positivo: con un perfil declarado, el campo del modelo SÍ se llena. El cero es una separación."""
    page = json.loads(mra.PAGE_ENCOUNTER.read_text(encoding="utf-8"))["events"]
    classes = sorted({str(order.get("class")) for step in TRACES["PAGE"]["steps"]
                      for order in mre._orders(step) if order.get("class")})
    assert classes, "el material real tiene órdenes ejecutadas con clase"
    profile = ct.Profile(id="PROBE", expected_effects={name: "una frase que el modelo sostiene" for name in classes})
    with_profile = ct.read(page, profile=profile)
    carried = [step for step in with_profile["steps"]
               if (step["expected_by_model"] or {}).get("value")]
    assert carried, "el campo del modelo se llena con un perfil"
    assert carried[0]["expected_by_model"]["provenance"] == ct.MODEL_DERIVED
    # y aun lleno, la tabla de las ocho piezas sigue sin llevarlo: la separación es estructural
    table = tp.population(with_profile, encounter="PROBE")
    assert all(cell["field"] != "expected_by_model" for cell in table["cells"])
    assert all(cell["who"] != tp.THE_MODEL for cell in table["cells"])


# == d · la reflexión posterior, que es otra fuente ==================================================================
def test_d1_the_reflection_after_the_encounter_never_lands_in_a_field_of_a_step():
    found = tp.the_reflection_is_not_in_the_record_of_the_steps(REVIEW_PROBE, TRACES)
    assert found["answers_written_in_the_review"] == 2
    assert found["texts_the_steps_carry"] >= 6
    assert found["it_never_lands"] is True
    assert found["answers_that_landed_in_a_field_of_a_step"] == ()
    assert found["its_own_source"] == cb.AFTER_THE_ENCOUNTER
    assert "no es conducta" in found["what_this_is"] or "no ocupa ningún campo" in found["what_this_is"]


def test_d2_the_reflection_probe_is_found_when_it_is_put_inside_a_box_on_purpose():
    """Control positivo: si una frase de la revisión estuviera en una casilla del paso, la medición la encontraría."""
    phrase = "the refill stayed long after the pressure rose"
    probe = deepcopy(TRACES["PAGE"])
    probe["steps"][0]["reasoning"]["problem_representation"]["value"] = phrase
    found = tp.the_reflection_is_not_in_the_record_of_the_steps(REVIEW_PROBE, {"PROBE": probe})
    assert found["it_never_lands"] is False
    assert len(found["answers_that_landed_in_a_field_of_a_step"]) == 1
    assert found["answers_that_landed_in_a_field_of_a_step"][0]["path"] == "reasoning.problem_representation"


def test_d3_the_block_mark_is_of_the_block_and_the_reading_says_which_question_each_answer_answers():
    """Lo que `TD-281` dejó reparado en la capa de lectura, comprobado desde aquí y sin tocar ningún intento."""
    found = tp.the_reflection_is_not_in_the_record_of_the_steps(REVIEW_PROBE, TRACES)
    assert set(found["answers_by_question"]) == {"working_model_update", "alternative_action"}
    assert "of the BLOCK" in found["the_block_flag_is_not_the_evidence"]


# == e · lo que exigiría una casilla nueva, declarado y NO añadido ===================================================
def test_e1_what_would_need_a_new_box_is_declared_and_nothing_is_added():
    found = tp.what_would_need_a_new_box(_summary())
    assert found["count"] == 3
    for row in found["rows"]:
        assert row["a_box_asks_for_it"] is False
        assert "no se añade" in row["what_it_would_take"]
        assert "decisión docente" in row["what_it_would_take"]
    assert "Ninguna casilla" in found["nothing_here_is_added"]


def test_e2_this_layer_adds_no_box_no_question_and_no_field():
    """Medido por el TEXTO de los dos módulos: ninguno escribe en la aplicación ni en el registro."""
    for name in MODULES:
        tree = ast.parse((ROOT / f"{name}.py").read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Attribute):
                        owner = target.value
                        assert not (isinstance(owner, ast.Name) and owner.id in
                                    {"app", "ct", "rq", "ctv", "cv", "cb"}), ast.dump(node)
    # y las cuatro casillas de pantalla siguen siendo cuatro
    import reasoning_questions as rq
    assert len(rq.QUESTIONS) == 4


def test_e3_neither_module_is_reachable_from_the_application():
    """La guarda de aislamiento, llamada en vez de recorrer el árbol otra vez (`TD-1651`, `TD-2353`)."""
    import test_the_application_reaches_no_analysis_harness as guard
    graph = guard._modules()
    reachable = guard._reachable(graph)
    for name in MODULES:
        assert name not in reachable, name


# == f · no es un puntaje, y la guarda lo caza cuando lo hay =========================================================
def test_f1_nothing_in_the_whole_report_reads_as_a_score():
    found = tp.report(TRACES, record=REVIEW_PROBE)
    assert tp.score_problems(found) == []
    assert found["approval"] == cb.PROPOSED


def test_f2_the_score_probe_is_caught():
    """Control positivo: la guarda no es decorativa."""
    assert tp.score_problems({"x": "overall score 7"})
    assert tp.score_problems({"x": 0.75})
    assert tp.score_problems({"x": "ranking of the residents"})


def test_f3_the_table_is_a_pure_function_of_the_record_and_repeats():
    first = json.dumps(tp.over(TRACES), sort_keys=True, default=str)
    second = json.dumps(tp.over(deepcopy(TRACES)), sort_keys=True, default=str)
    assert first == second


# == g · la reflexión posterior en producción, medida sobre los dos módulos que la leen ==============================
def test_g1_production_never_merges_the_reflection_with_conduct():
    """Lo que el apartado 28 exige, medido sobre la salida real de los dos lectores de producción."""
    found = tp.the_reflection_in_production()
    assert found["readers"] == ("objectives", "curriculum")
    assert found["it_is_never_merged_with_conduct"] is True
    full = found["rows"][0]
    assert full["objectives_reflection_items"] == 1
    assert full["curriculum_reflection_keys"] == ("decision-2",)
    # y la conducta va por su lado: esa misma llamada no produce ninguna decisión, porque no hubo ninguna
    assert full["objectives_decision_items"] == 0


def test_g2_a_reflection_that_answers_only_the_backward_looking_question_reaches_neither_reader():
    """El hallazgo nuevo de esta línea: la única pregunta que mira atrás no basta, por sí sola, para aparecer."""
    found = tp.the_reflection_in_production()
    only_backward = found["rows"][1]
    assert only_backward["objectives_reflection_items"] == 0
    assert only_backward["curriculum_reflection_keys"] == ()
    assert found["both_readers_require_every_prompt"] is True
    assert "decisión docente y aquí no se toma" in found["what_that_means"]
    assert "una ausencia nunca es un fallo" in found["what_that_means"].lower()


def test_g3_the_four_review_fields_are_read_from_the_application_and_not_copied():
    import objectives
    found = tp.the_reflection_in_production()
    assert found["review_fields"] == tuple(objectives._REVIEW_FIELDS)
    # y coinciden con las cuatro que la aplicación pone en pantalla
    source = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    declared = None
    for node in ast.walk(source):
        if isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == "REVIEW_RESPONSE_FIELDS" for target in node.targets):
            declared = tuple(item.elts[0].value for item in node.value.elts)
    assert declared is not None
    assert set(found["review_fields"]) == set(declared)


def test_g4_the_block_mark_of_the_attempt_was_not_touched():
    """`TD-281`/`TD-745`: la marca sigue donde estaba y esta línea no reescribió ningún intento."""
    source = (ROOT / "app.py").read_text(encoding="utf-8")
    assert '"retrospective": True,' in source


# == h · el mapeo al revés del currículo, contra la ocupación real ===================================================
def test_h1_only_seven_of_the_fifteen_reverse_mapping_rows_have_anything_to_read_today():
    """El hallazgo de la línea curricular: 8 de las 15 filas están vacías en los seis pasos del material real."""
    found = tp.the_reverse_mapping_against_the_real_material(TRACES)
    assert found["count"] == 15
    assert found["rows_with_something_to_read_in_a_real_encounter"] == 7
    assert len(found["rows_empty_in_every_real_step"]) == 8
    assert set(found["rows_empty_in_every_real_step"]) == {
        "context.handover.interpretation", "context.recent_cases",
        "framing_use.handover_impression.words", "framing_use.recent_case_context.words",
        "observed.events", "reasoning.preservation_goal", "reasoning.rationale", "reassessment.timing"}


def test_h2_nothing_of_the_reverse_mapping_is_decided_here():
    """Ni una competencia asignada, ni un documento verificado, ni una fila quitada."""
    import test_curricular_internal_medicine_analysis as im
    found = tp.the_reverse_mapping_against_the_real_material(TRACES)
    assert found["every_competency_column_is_still_empty"] is True
    assert found["every_state_is_still_awaiting"] is True
    assert [row["records_in"] for row in found["rows"]] == [slot["records_in"] for slot in im.record_slots()]
    assert "Una decisión sobre ninguna fila" in found["what_this_is_not"]
    # y las dos especialidades siguen provisionales: ningún documento suyo está verificado
    declarable = im.competencies_declarable_today()
    assert declarable["competencies_declarable_today"] == 0
    assert declarable["verified_documents_of_this_specialty"] == []


def test_h3_five_of_the_eight_empty_rows_are_conduct_slots_and_that_is_the_part_that_matters():
    """Una fila de contexto vacía dice que el caso no lo puso delante; una de conducta, que no hay material."""
    found = tp.the_reverse_mapping_against_the_real_material(TRACES)
    empty = [row for row in found["rows"] if row["it_never_carries_in_the_real_material"]]
    conduct = [row for row in empty if not row["is_context_not_conduct"]]
    assert len(conduct) == 5
    assert {row["records_in"] for row in conduct} == {
        "framing_use.handover_impression.words", "framing_use.recent_case_context.words",
        "reasoning.preservation_goal", "reasoning.rationale", "reassessment.timing"}
    assert "está esperando material" in found["what_this_adds"]


def test_h4_population_of_paths_is_the_same_derivation_applied_to_paths_somebody_else_declares():
    """La generalización no cambia el criterio: sobre los campos de las ocho piezas da lo mismo que la tabla."""
    pieces = tp.fields_of_the_pieces()["fields"]
    found = tp.population_of_paths(TRACES, pieces)
    summary = _summary()
    never_here = set(found["paths_that_never_carry"])
    never_there = {row["field"] for row in summary["fields_that_never_carry_in_any_real_step"]}
    assert never_here == never_there


# == i · el caso candidato sintético, antes de que nadie revise sus trayectorias =====================================
def test_i1_a_record_of_the_three_synthetic_trajectories_would_carry_no_resident_words():
    """Lo que una revisión de esas trayectorias podría ver, medido antes de cablear nada."""
    import reasoning_provenance as rp
    found = tp.the_synthetic_trajectories_carry_no_reasoning(TRACES)
    assert found["declared_managements"] == 3
    assert found["keys_of_a_declared_management"] == ("category", "expected", "orders", "short")
    assert found["keys_that_are_a_reasoning_slot"] == ()
    assert found["a_record_of_them_would_carry_no_resident_words"] is True
    assert set(found["reasoning_slots"]) == set(rp.SLOTS)
    # y el contraste con el material real, que sí lleva palabras de alguien
    assert found["resident_written_cells_in_the_real_material"] == 43
    assert "no hubo residente" in found["what_this_means_for_a_review"]


def test_i2_the_authors_expectation_is_never_mapped_to_the_residents_field():
    """La trampa que el apartado 28 prohíbe: `expected` es de quien escribió la tabla, no del residente."""
    import synthetic_case_generator as scg
    found = tp.the_synthetic_trajectories_carry_no_reasoning(TRACES)["the_authors_expectation_is_not_the_residents"]
    assert found["the_name_it_travels_under"] == "expected_before_it_ran"
    assert found["the_field_of_the_record_it_must_never_be"] == "expected_by_resident"
    # medido sobre el texto del generador: nada mapea `expected` a `expected_by_resident`
    source = (ROOT / "synthetic_case_generator.py").read_text(encoding="utf-8")
    assert "expected_by_resident" not in source
    assert '"expected_before_it_ran": declared["expected"]' in source
    # y las trayectorias siguen corridas y sin revisar: el estado no se tocó
    assert scg.RUN_NOT_REVIEWED == "RUN_ON_THIS_CANDIDATE_AND_NOT_REVIEWED_BY_FACULTY"


def test_i3_nothing_of_the_candidate_was_registered_or_wired():
    """Ni banco, ni candidatos de revisión, ni pantalla: se comprueba con la propia guarda del generador."""
    import clinical_cases as cc
    import synthetic_case_generator as scg
    assert not any("synthetic" in str(name) for name in cc.FAMILIES)
    source = (ROOT / "test_trace_population_analysis.py").read_text(encoding="utf-8")
    for forbidden in ("FAMILIES[", "review_candidates", "register"):
        assert forbidden not in source, forbidden
    assert hasattr(scg, "nothing_was_registered")
