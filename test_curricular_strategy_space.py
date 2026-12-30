"""Las pruebas de ``test_curricular_strategy_space_analysis``: cada afirmación con su control negativo.

Las dos direcciones del encargo, que no valen la una sin la otra:

* un manejo distinto y defendible da evidencia de la MISMA competencia (y los manejos son de verdad distintos);
* el MISMO manejo con el razonamiento no expresado lee distinto, así que la igualdad de arriba no es un sello.
"""
from __future__ import annotations

import json

import pytest

import clinical_trace as ct
import curricular_behaviors as cb
import test_curricular_strategy_space_analysis as space


# -- los manejos vienen de donde el repositorio ya los declara ---------------------------------------------------
def test_the_strategies_are_read_from_the_repository_and_none_is_written_here():
    import test_gi_management_trace_paths as paths
    found = space.strategies()
    assert sorted(found) == sorted(paths.PATHS)
    for key, item in found.items():
        assert item["title"] == paths.PATHS[key]["title"]
        assert item["category_proposed"] == paths.PATHS[key]["category"]
        assert [step["text"] for step in item["steps"]] == [text for _, text, _ in paths.PATHS[key]["steps"]]
    # control negativo: este módulo no declara ningún texto clínico de manejo propio
    source = (space.ROOT / "test_curricular_strategy_space_analysis.py").read_text(encoding="utf-8")
    for _, text, _ in paths.PATHS["B"]["steps"]:
        assert text not in source, "un texto de manejo está copiado aquí en vez de leído"


def test_at_least_two_managements_are_faculty_proposed_as_reasonable():
    assert len(space.defensible()) >= 2
    # control negativo: las categorías no son grados y las no razonables no entran en la comparación
    assert set(space.defensible()).isdisjoint(set(space.by_category("CLEARLY_NONBENEFICIAL")))


def test_the_probe_family_is_anchored_in_a_real_development_encounter():
    found = space.anchor_strategy()
    assert found["verdict"] == "ONE_DECLARED_STRATEGY_MATCHES_EVERY_TURN_OF_THE_REAL_ENCOUNTER"
    assert found["anchor_strategy_id"] == "B" and found["covers_every_turn"]
    # control negativo: un camino más corto es un PREFIJO y se nombra como tal, no como un segundo ancla
    assert found["prefixes"] == ["A"]


# -- la sonda es lo que dice ser ---------------------------------------------------------------------------------
def test_a_probe_carries_no_physiology_and_its_orders_come_from_the_real_reader():
    import family_parser as fp
    events = space.probe("B")
    for event in events:
        assert "observation_snapshot" not in event and "state_before" not in event
        classes = [order["class"] for order in event["orders"]]
        read = [action.get("type") for action in fp.parse_family_actions(event["learner_input"])["actions"]]
        assert classes == read, "una clase de orden se puso a mano en vez de leerla el lector"
        assert all(order["fate"] is None for order in event["orders"]), "una sonda no ejecuta nada"
    trace = space.trace_of("B")
    assert ct.problems(trace) == []
    for step in trace["steps"]:
        assert step["state_before"]["provenance"] == ct.UNKNOWN
        assert step["state_after"]["provenance"] == ct.UNKNOWN


def test_a_probe_of_an_undeclared_strategy_or_slot_is_refused():
    with pytest.raises(space.StrategySpaceError):
        space.probe("ZZ")
    with pytest.raises(space.StrategySpaceError):
        space.probe("B", express=["invented_slot"])
    # control negativo: el camino sin pasos no se convierte en «no ordenó nada», se rechaza
    with pytest.raises(space.StrategySpaceError):
        space.probe("H")


# -- dirección 1: manejos distintos, misma evidencia de competencia ----------------------------------------------
@pytest.mark.parametrize("challenge", space.MEASURED_ON)
def test_different_defensible_managements_give_evidence_of_the_same_competency(challenge):
    """2026-12-30: `R3-01` deja de demostrarse ENTERA, y se dice por qué en vez de aflojar el veredicto.

    La tercera afirmación del mandato --«registrar una decisión o una reevaluación no demuestra que el residente
    comprende sus consecuencias»-- quitó a `R3-01·b2` su única evidencia exigible, que eran las dos casillas de la
    reevaluación. En los cuatro manejos defendibles queda `NOT_ASSESSABLE_IN_THIS_ENCOUNTER`, **el mismo estado en
    todos**, que es distinto de no haberlo hecho. Así que sobre lo que este encuentro puede evaluar la igualdad
    sigue entera (2 de 2 en `R3-01`, 3 de 3 en los otros dos desafíos), y la competencia **como un todo** ya no la
    demuestra este material. Bajar el umbral para que volviera a salir verde sería inflar la cobertura.
    """
    found = space.equifinality(challenge)
    if challenge == "R3-01":
        assert found["verdict"] == "NOT_DEMONSTRATED"
        assert (found["behaviors_observed_in_every_strategy"], found["behaviors_total"]) == (2, 3)
        falta = found["behaviors_that_are_not_observed"]
        assert [item["behavior_id"] for item in falta] == ["R3-01·b2"]
        assert falta[0]["state"] == cb.NOT_ASSESSABLE and falta[0]["the_same_in_every_strategy"] is True
    else:
        assert found["verdict"] == "SAME_COMPETENCY_EVIDENCE_FROM_DIFFERENT_MANAGEMENTS"
        assert found["behaviors_observed_in_every_strategy"] == found["behaviors_total"] >= 1
        assert found["behaviors_that_are_not_observed"] == []
    # y los manejos son de verdad distintos: si no lo fueran, la igualdad no diría nada
    assert found["the_managements_differ"]["differ_in_the_sequence"]
    assert found["the_managements_differ"]["distinct_order_sequences"] >= 2
    # y leer IGUAL no es leer LO MISMO: la evidencia concreta de cada manejo es suya
    assert any(item["the_evidence_itself_differs"] for item in found["behaviors"])


def test_what_varies_between_the_probes_is_said_and_not_assumed():
    found = space.what_varies_and_what_does_not()
    # lo que varía de verdad son las ÓRDENES (4 secuencias) y la prioridad que el propio camino declara (4)
    assert found["varies"] == ["management_priority", "orders"]
    assert found["distinct_across_the_strategies"]["orders"] == 4
    assert found["distinct_across_the_strategies"]["management_priority"] == 4
    # y el modelo del problema y la expectativa son los MISMOS a propósito, para que la igualdad no venga de las
    # palabras: sin esto, la equifinalidad diría algo más amplio de lo que mide
    assert found["fixed_by_construction"] == ["expected_effect", "problem_representation"]
    assert found["distinct_across_the_strategies"]["problem_representation"] == 1
    assert "No dice que un residente que exprese un modelo del problema distinto" in found["what_the_claim_is_not"]


def test_the_equifinality_carries_that_variation_beside_its_verdict():
    found = space.equifinality("R1-04")
    assert found["what_varies"]["varies"] == ["management_priority", "orders"]
    assert found["what_varies"]["fixed_by_construction"]


def test_an_equifinality_of_one_management_is_refused():
    with pytest.raises(space.StrategySpaceError):
        space.equifinality("R1-04", ["B"])


def test_the_order_of_the_actions_does_not_decide_the_evidence():
    # `B` da volumen y luego vasopresor; `C` da vasopresor primero y volumen después. Mismo material, otro orden.
    found = space.equifinality("R1-04", ["B", "C"])
    assert found["the_managements_differ"]["differ_in_the_sequence"]
    assert all(item["one_state_across_the_strategies"] for item in found["behaviors"])
    # control negativo: con el mismo manejo y nada expresado, el estado sí cambia
    silent = space.vacuity_control("R1-04", "B")
    assert silent["behaviors_that_change_when_nothing_is_expressed"]


# -- dirección 2: la lectura no es un sello ----------------------------------------------------------------------
@pytest.mark.parametrize("challenge", space.MEASURED_ON)
def test_the_reading_changes_when_the_expressed_reasoning_changes(challenge):
    found = space.vacuity_control(challenge, space.defensible()[0])
    assert found["reading_is_not_vacuous"], "la lectura da lo mismo diga lo que diga el residente"
    # y ninguna de las explicaciones de ese estado distinto habla de fallo, falta ni obligación
    assert found["judgment_words_in_the_explanations"] == []


def test_one_slot_alone_moves_the_behavior_that_reads_it():
    found = space.vacuity_control("R1-04", "B")
    assert found["behaviors_that_change_without_one_slot"] == ["R1-04·b2"]


# -- los signos de una lista de cotejo ----------------------------------------------------------------------------
@pytest.mark.parametrize("challenge", space.MEASURED_ON)
def test_the_reading_carries_no_sign_of_a_checklist(challenge):
    found = space.checklist_signs(space.reading(challenge, space.defensible()[0]))
    assert found["signs_present"] == [], found["signs_present"]


def test_the_detector_fires_on_something_that_IS_a_checklist():
    report = space.reading("R1-04", space.defensible()[0])
    found = space.checklist_signs(space.a_checklist_reading(report))
    assert sorted(found["signs_present"]) == sorted(space.CHECKLIST_SIGNS), found["signs_present"]


def test_no_behavior_is_bound_to_an_order_a_drug_or_a_sequence():
    found = space.binding_specificity()
    assert found["verdict"] == "NO_BEHAVIOR_IS_BOUND_TO_AN_ORDER_A_DRUG_OR_A_SEQUENCE"
    assert found["every_field_is_a_field_of_a_step"]
    assert found["bindings_to_a_single_order"] == []
    # control negativo: el detector reconoce un fármaco cuando lo hay
    assert "blood" in found["definitive_actions_the_engine_models"]


# -- la otra degeneración: atribuir de más -------------------------------------------------------------------------
def test_the_disjunctive_attribution_is_closed_and_the_closure_is_measured_in_both_directions():
    """HALLAZGO RETIRADO como su propia prueba indicaba (`FD-GREEN-05`). Reemplaza a
    `test_the_disjunctive_attribution_is_measured_and_named`, cuyo mensaje decía, literalmente, «si no hubiera
    ninguna, este hallazgo estaría cerrado y habría que retirarlo». No hay ninguna, así que se retira **diciendo con
    qué evidencia se cerró** en vez de bajar el umbral.

    El hallazgo era la degeneración contraria al cotejo: un vínculo del léxico que nombra varios campos se satisface
    con cualquiera de ellos, así que donde uno era el libro de órdenes el comportamiento quedaba `OBSERVED` por haber
    ordenado algo, con el residente sin expresar nada. Tres lo hacían: `R1-04·b1`, `R3-01·b2` (vínculo con ranura del
    residente Y libro, satisfecho por el libro) y `R2-01·b2` (vínculo sólo al libro).

    Qué lo cerró: la decisión docente del 2026-12-28 sobre `TD-250` (`23b952e3`), que es exactamente la que la prueba
    anterior declaraba pendiente —«repararlo es una decisión docente»—. `observation_kinds` dice qué pretende observar
    cada frase y `requirement_of` separa los campos EXIGIDOS de los corroborantes, de modo que una orden o una
    prioridad acompañan y no sustituyen a la ranura donde el residente habló.

    Y por qué el cero no es vacío, que es lo que una retirada tiene que demostrar: se mide en las DOS direcciones
    sobre el mismo manejo defendible. Con nada expresado, 0 de 9 quedan observados; con la evidencia expresada, 9 de
    9. Un cero que viniera de una lectura rota daría cero en los dos lados.
    """
    found = space.disjunctive_attribution()
    assert found["count"] == 0, found["behaviors"]
    assert found["by_kind"][space.KIND_DISJUNCTIVE] == []
    assert found["by_kind"][space.KIND_LEDGER_ONLY] == []
    assert found["closed"] is True and "TD-250" in found["what_closed_it"]
    # las dos direcciones, sobre los tres desafíos medidos: callado 0, expresado todos
    for challenge in space.MEASURED_ON:
        callado = space.reading(challenge, space.defensible()[0], express=())
        expresado = space.reading(challenge, space.defensible()[0])
        assert [item for item in callado["behaviors"] if item["state"] == cb.OBSERVED] == [], challenge
        # 2026-12-30: con la evidencia expresada se observan todos los que este encuentro PUEDE evaluar. El único
        # que no es `R3-01·b2`, que quedó sin evidencia exigible por la tercera afirmación del mandato y queda
        # `NOT_ASSESSABLE_IN_THIS_ENCOUNTER` --nunca «no observado»-- (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`).
        no_observados = [item for item in expresado["behaviors"] if item["state"] != cb.OBSERVED]
        assert [item["behavior_id"] for item in no_observados] == ([] if challenge != "R3-01" else ["R3-01·b2"])
        assert all(item["state"] == cb.NOT_ASSESSABLE for item in no_observados), challenge
    # y los tres comportamientos que el hallazgo nombraba siguen existiendo: no se cerró borrándolos
    nombrados = {"R1-04·b1", "R3-01·b2", "R2-01·b2"}
    vistos = {item["behavior_id"] for challenge in space.MEASURED_ON
              for item in space.reading(challenge, space.defensible()[0])["behaviors"]}
    assert nombrados <= vistos, sorted(nombrados - vistos)
    # control negativo: la regla conjuntiva SIGUE siendo otra cosa, y se mide sin adoptarla. Con nada expresado ya no
    # cambia a nadie --no queda nadie a quien cambiar-- pero con la evidencia expresada todavía movería dos.
    strict = space.strict_reading("R1-04", space.defensible()[0], express=())
    assert strict["behaviors_that_would_change"] == []
    assert strict["adopted"] is False
    con_evidencia = space.strict_reading("R1-04", space.defensible()[0])
    assert con_evidencia["behaviors_that_would_change"] == ["R1-04·b1", "R1-04·b2"]
    assert con_evidencia["adopted"] is False


# -- lo que el currículo orienta ------------------------------------------------------------------------------
@pytest.mark.parametrize("challenge", space.MEASURED_ON)
def test_the_orientation_is_an_orientation_and_not_a_requirement(challenge):
    found = space.evidence_expected(challenge)
    assert found["opportunity_as_the_curriculum_states_it"]
    assert found["evidence_we_expect_to_capture"]
    assert "no una exigencia sobre un encuentro" in found["what_this_is_not"]
    assert found["approval"] == cb.PROPOSED


def test_an_undeclared_competency_has_no_orientation():
    with pytest.raises(space.StrategySpaceError):
        space.evidence_expected("ZZ-99")


def test_five_of_the_six_reasoning_dimensions_have_a_field_and_adaptation_has_none():
    found = space.reasoning_dimensions()
    assert found["dimensions_no_step_field_carries"] == ["la adaptación ante nueva información"]
    carried = [item for item in found["dimensions"] if item["carried_by_a_step_field"]]
    assert len(carried) == len(space.REASONING_DIMENSIONS) - 1
    # control negativo: ninguna dimensión nombra un campo que el registro no tenga
    assert all(not item["fields_the_record_has_no_such_path_for"] for item in found["dimensions"])


def test_the_adaptation_series_reads_the_real_encounter_and_judges_nothing():
    found = space.adaptation_series(space.anchor_trace())
    assert found["steps"] == 2 and len(found["transitions"]) == 1
    transition = found["transitions"][0]
    assert transition["expressed"]["hypothesis"]["state"] == "RESTATED_UNCHANGED"
    assert transition["what_the_encounter_showed_in_between"]
    assert space.checklist_signs(found)["signs_present"] == []


def test_the_adaptation_series_refuses_a_record_that_cannot_be_read():
    with pytest.raises(space.StrategySpaceError):
        space.adaptation_series({"schema": "not a trace"})


# -- el informe entero ---------------------------------------------------------------------------------------
def test_the_report_is_deterministic_and_approves_nothing():
    first = json.dumps(space.report(), sort_keys=True, default=str)
    second = json.dumps(space.report(), sort_keys=True, default=str)
    assert first == second
    found = space.report()
    assert found["deterministic"] == {"model_calls": 0, "random": False, "clock": False}
    assert found["usable_with_residents"] is False
    assert found["approval"] == cb.PROPOSED
    # 2026-12-30: dos de los tres siguen demostrados y `R3-01` no, por `R3-01·b2`. Ver la prueba de la
    # equifinalidad, que lo mide comportamiento por comportamiento.
    veredictos = {key: item["equifinality"]["verdict"] for key, item in found["per_competency"].items()}
    assert veredictos == {"R1-04": "SAME_COMPETENCY_EVIDENCE_FROM_DIFFERENT_MANAGEMENTS",
                          "R2-01": "SAME_COMPETENCY_EVIDENCE_FROM_DIFFERENT_MANAGEMENTS",
                          "R3-01": "NOT_DEMONSTRATED"}, veredictos
