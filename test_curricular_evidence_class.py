"""Las guardas de `TD-842`: toda ruta de vinculación curricular respeta la clase de evidencia del comportamiento.

La medición vive en `test_curricular_evidence_class_analysis.py`; aquí se exige. Cada cifra que esta prueba fija
está medida allí y ninguna se escribe a mano dos veces.

QUÉ NO SE TOCA, y se comprueba: ninguna casilla ni pregunta nueva en el encuentro, ningún marco aprobado, ninguna
etapa concedida, ninguna lectura curricular en pantalla, ningún puntaje y ninguna ausencia leída como fracaso.
"""
from __future__ import annotations

import pytest

import curricular_behaviors as cb
import curricular_capabilities as caps
import curricular_linkage as cl
import curricular_registry as cr
import test_curricular_evidence_class_analysis as ev


# == A · una sola definición de la evidencia que liga, para TODAS las rutas =========================================
def test_a1_las_tres_capas_dan_el_mismo_numero_sobre_el_mismo_comportamiento():
    """El corazón de `TD-842`: dos capas respondían distinto a «¿este comportamiento tiene evidencia en el registro?»."""
    said = ev.the_two_causes()["the_three_layers_now_agree"]
    assert said["curricular_registry.bound"] == 29
    assert said["curricular_behaviors.bound"] == 29
    assert said["curricular_linkage.linked"] == 29
    assert said["curricular_linkage.through_the_record"] == 29
    assert said["curricular_linkage.reaching_the_record"] == 29
    # y no es que coincidan por casualidad: las cinco cifras salen de la MISMA definición
    assert len(set(said.values())) == 1


def test_a2_la_ruta_por_capacidad_pasa_por_la_misma_regla():
    """Una capacidad declarada ya no liga nada por sí sola, y no sustituye la evidencia exigida."""
    said = cl.link(ev.program())
    assert said["every_route_respects_the_evidence_class"] is True
    for row in said["rows"]:
        # para toda fila, con capacidad o sin ella, ligar es tener evidencia de la clase que la frase pretende
        assert row["linked"] is bool(row["record_fields"]), row["behavior_id"]
        assert row["reaches_the_record"] is bool(row["record_fields"]), row["behavior_id"]
    # y las dos que SÍ necesitan una capacidad siguen necesitándola, y además tienen su propio campo
    assert said["by_capability"] == {caps.HANDOVER: ["R1-07\u00b7b1"], caps.RECENT_CASES: ["R2-03\u00b7b2"]}
    for bid in ("R1-07\u00b7b1", "R2-03\u00b7b2"):
        row = next(item for item in said["rows"] if item["behavior_id"] == bid)
        assert row["record_fields"] and row["linked"] is True
        assert row["capability_is_substrate_not_evidence"]


def test_a3_una_capacidad_sin_evidencia_exigible_no_liga_nada():
    """El control del mecanismo, construido: la capacidad está declarada y cableada, y no basta."""
    binding = {"behavior_id": "SYNTHETIC\u00b7b1",
               "behavior": "Compares the current presentation with the simulated recent-case context.",
               "reads": ["reassessment.resident"], "context": [],
               "observation_kinds": [cb.CAUSAL_REASONING, cb.REASSESSMENT],
               "reads_required": [], "reads_corroborating": ["reassessment.resident"],
               "missing_evidence_for": [cb.CAUSAL_REASONING], "uncovered_kinds": [cb.CAUSAL_REASONING],
               "locator": None, "bound": False}
    capability = cl._capability_for(binding["behavior"])
    assert capability == caps.RECENT_CASES                       # la frase SÍ nombra el material
    assert cl.CAPABILITY_TRACE_PATHS[capability]                 # y la capacidad SÍ está cableada
    # y aun así no liga: la evidencia exigida por la clase no está
    assert cl._required_evidence(binding) == []
    # el criterio anterior sí ligaba, y por eso el control no es vacuo
    assert cl.superseded_lax_linkage(binding, capability) == {
        "rule": "SUPERSEDED_BY_" + cl.DECISION, "adopted": False,
        "linked": True, "reaches_the_record": True}


def test_a4_el_emparejador_de_capacidades_sale_del_elemento_del_encuadre():
    """No del verbo con que empieza la frase de la capacidad. «Compares» no es una capacidad."""
    import encounter_framing
    assert cl._capability_for("Compares that action with monitored reassessment.") is None
    assert cl._capability_for("Separates the handover interpretation from the underlying observations.") \
        == caps.HANDOVER
    assert cl._capability_for("Compares the current presentation with the simulated recent-case context.") \
        == caps.RECENT_CASES
    # y el emparejador anterior respondía al verbo: por eso se conserva, medido
    assert cl.superseded_capability_for("Compares that action with monitored reassessment.") == caps.RECENT_CASES
    # la tabla no inventa elementos: cada clave es un elemento que `encounter_framing` declara
    assert set(cl.CAPABILITY_OF_THE_FRAMING_ELEMENT) <= set(encounter_framing.ELEMENTS)
    assert set(cl.CAPABILITY_OF_THE_FRAMING_ELEMENT.values()) <= set(caps.CAPABILITIES)


# == B · el ANTES y el DESPUÉS, con el motivo de cada cambio ========================================================
def test_b1_tres_comportamientos_cambian_y_cada_uno_dice_por_que():
    table = ev.before_and_after()
    assert table["behaviors"] == 33
    assert table["changed_ids"] == ["R3-01\u00b7b2", "R1-03\u00b7b3", "R1-04\u00b7b3"]
    assert table["unchanged"] == 30
    for row in table["rows"]:
        # el motivo nunca queda vacío, ni para los que no cambian
        assert row["why"].strip(), row["behavior_id"]
        assert bool(row["causes"]) is row["changed"], row["behavior_id"]


def test_b2_las_dos_causas_mueven_cifras_distintas():
    said = ev.the_two_causes()
    matcher, rule = said[ev.CAUSE_MATCHER], said[ev.CAUSE_RULE]
    # el emparejador atribuía tres capacidades que ninguna frase nombra
    assert matcher["behaviors_it_invented"] == ["R3-01\u00b7b2", "R1-03\u00b7b3", "R1-04\u00b7b3"]
    assert (matcher["through_a_capability_before"], matcher["through_a_capability_after"]) == (5, 2)
    # y la regla desliga exactamente uno
    assert rule["behaviors_it_unlinks"] == ["R3-01\u00b7b2"]
    assert (rule["linked_before"], rule["linked_after"]) == (30, 29)
    assert (rule["reaching_before"], rule["reaching_after"]) == (30, 29)


def test_b3_solo_r3_01_b2_pierde_la_vinculacion_y_los_otros_dos_la_conservan():
    """Quitar una capacidad inventada no puede costar cobertura: los otros dos tienen su propio campo."""
    table = {row["behavior_id"]: row for row in ev.before_and_after()["rows"]}
    for bid in ("R1-03\u00b7b3", "R1-04\u00b7b3"):
        assert table[bid]["before"]["linked"] is table[bid]["after"]["linked"] is True, bid
        assert table[bid]["required_evidence"], bid
    assert table["R3-01\u00b7b2"]["after"]["linked"] is False
    assert table["R3-01\u00b7b2"]["required_evidence"] == []


# == C · un control positivo por cada inferencia prohibida ==========================================================
def test_c1_las_tres_inferencias_tienen_su_control_y_los_tres_disparan():
    said = ev.positive_controls()
    assert said["all_three_covered"] is True
    assert sorted(said["inferences_covered"]) == sorted(cl.FORBIDDEN_INFERENCES) == [
        "A_RECORDED_REASSESSMENT_DEMONSTRATES_ADAPTATION",
        "A_RECORDED_REASSESSMENT_DEMONSTRATES_COMPREHENSION",
        "A_RECORDED_REASSESSMENT_DEMONSTRATES_EQUIFINALITY"]
    assert said["every_control_fires"] is True, "un control que no dispara no demuestra nada"


def test_c2_ningun_control_termina_en_un_fracaso():
    """El estado de la derecha nunca es «fallido»: los cuatro estados no son un juicio, y se exige cuál es."""
    said = ev.positive_controls()
    assert said["no_outcome_is_a_failure"] is True
    por_inferencia = {item["inference"]: item for item in said["controls"]}
    for name in (cl.INFERENCE_COMPREHENSION, cl.INFERENCE_ADAPTATION):
        item = por_inferencia[name]
        assert item["under_the_superseded_rule"]["state"] == cb.OBSERVED
        # exactamente el estado que el mandato nombra: el registro no lleva nada donde estaría
        assert item["under_this_decision"]["state"] == cb.NOT_OBSERVED_WITH_OPPORTUNITY
    # y sin oportunidad establecida, el estado habla del runtime y tampoco de la persona
    assert por_inferencia[cl.INFERENCE_COMPREHENSION]["without_an_established_opportunity"] == cb.INSUFFICIENT


def test_c3_la_equifinalidad_se_mide_donde_vive_la_afirmacion():
    """Medido: el veredicto de la competencia es conjuntivo y no se movía; lo que se movía era el comportamiento."""
    item = next(row for row in ev.positive_controls()["controls"]
                if row["inference"] == cl.INFERENCE_EQUIFINALITY)
    assert item["the_competency_verdict_did_not_change"] is True
    assert item["behaviors_claimed_observed_in_every_strategy"] == {
        "under_the_superseded_rule": 2, "under_this_decision": 0, "of": 3}
    assert item["the_control_fires"] is True
    # y los tres de abajo quedan en estados que no juzgan a nadie
    assert set(item["the_states_underneath"].values()) <= {cb.NOT_OBSERVED_WITH_OPPORTUNITY, cb.INSUFFICIENT,
                                                           cb.NOT_ASSESSABLE}


def test_c4_la_afirmacion_de_una_clase_sin_campo_se_nombra_sin_quitar_la_evidencia_que_si_hay():
    """La segunda mitad: un comportamiento observado por su justificación sigue sin sostener su adaptación."""
    said = cl.link(ev.program())
    assert said["forbidden_inferences_each_refused_somewhere"] is True
    fila = next(row for row in said["rows"] if row["behavior_id"] == "R1-07\u00b7b3")
    assert cb.ADAPTATION in fila["observation_kinds"]
    assert cl.INFERENCE_ADAPTATION in fila["unsupported_kind_claims"]
    # y nombrarlo NO le quita lo que sí tiene
    assert fila["linked"] is True and fila["record_fields"] == ["reasoning.rationale"]
    # la equifinalidad no viaja con una clase sin campo: ahí sí puede sostenerse por la clase observada
    assert cl.INFERENCE_EQUIFINALITY not in fila["unsupported_kind_claims"]
    assert fila["refused_inferences"] == []


# == D · la cobertura bajó, y bajó donde debía =====================================================================
def test_d1_la_cobertura_bajo():
    said = ev.coverage_delta()
    assert said["the_coverage_fell"] is True
    assert said["linked"] == {"before": 30, "after": 29, "delta": -1}
    assert said["reaching_the_record"] == {"before": 30, "after": 29, "delta": -1}
    assert said["through_a_capability"] == {"before": 5, "after": 2, "delta": -3}
    assert said["gaps"] == {"before": 3, "after": 4}


def test_d2_cada_caida_nombra_la_inferencia_que_elimina():
    for drop in ev.coverage_delta()["what_each_drop_removes"]:
        assert drop["behavior_id"], drop["drop"]
        assert len(drop["removes"]) > 60, drop["drop"]


def test_d3_el_hueco_nuevo_viaja_con_su_razon_declarada_y_no_como_una_ausencia():
    """`R3-01·b2` pasa a hueco, y un hueco de este repositorio dice de qué clase es y qué lo cerraría."""
    binding = next(item for item in cb.bindings_of("R3-01") if item["behavior_id"] == "R3-01\u00b7b2")
    gap = binding.get("declared_gap") or cb.declared_gap("R3-01\u00b7b2", binding)
    assert gap is not None and gap["class"] == cb.GAP_EVIDENCE_CLASS
    assert gap["what_would_close_it"] if "what_would_close_it" in gap else gap["why"]
    assert len(cr.programs()[ev.PROGRAM]["mechanism_gaps"]) == 4


# == E · nada de esto es un puntaje, y nada se aprobó ==============================================================
def test_e1_ningun_puntaje_en_toda_la_salida():
    said = ev.everything()
    assert ev.score_problems(said) == []
    # y la guarda no es vacua: un numero sin declarar se senala
    assert ev.score_problems({"grade": 7}) == [
        {"path": "grade", "value": 7, "problem": "A_NUMBER_THAT_IS_NOT_A_DECLARED_COUNT"}]
    # y cada conteo declarado es un entero: ninguna proporcion, ninguna media
    import test_curricular_coverage_reconciliation_analysis as cra
    for path, item in cra._walk(said):
        if isinstance(item, float) and not isinstance(item, bool):
            raise AssertionError(f"{path} lleva un numero fraccionario: {item}")


def test_e2_ninguna_ausencia_se_lee_como_fracaso():
    """Medido sobre los VALORES de estado, no sobre la prosa: la prosa dice «fallido» para declarar que no lo es."""
    said = ev.everything()
    assert ev.verdicts_about_a_person(said) == []
    # y la guarda no es vacua
    assert ev.verdicts_about_a_person({"state": "FAILED"}) == [
        {"path": "state", "value": "FAILED", "problem": "A_VERDICT_THAT_IS_NOT_ONE_OF_THE_FOUR_STATES"}]
    # los cuatro estados son los del repositorio, no una lista propia
    assert set(ev.THE_FOUR_STATES) == set(cb.STATES)


def test_e3_ni_marco_aprobado_ni_etapa_concedida_ni_pantalla():
    import curricular_program as cp
    programa = cr.programs()[ev.PROGRAM]
    assert cl.link(programa)["approval"] == cb.PROPOSED
    assert ev.everything()["approval"] == ev.NOT_APPROVED
    # las seis etapas siguen sin conceder
    ladder = cp.stage_ladder(programa) if hasattr(cp, "stage_ladder") else None
    if ladder is not None:
        assert all(stage.get("state") == "NOT_GRANTED" for stage in ladder.get("stages") or ())
    # y los dos provisionales siguen fuera de la evidencia de cualquier encuentro real
    for pid in ("INTERNAL_MEDICINE_ADAPTABILITY_TEST", "HOSPITAL_MEDICINE_ADAPTABILITY_TEST"):
        assert cr.may_read_evidence(cr.programs()[pid]) is False


def test_e4_ninguna_casilla_nueva_en_el_encuentro():
    """Las tres capturas siguen exactamente donde estaban, y con su compuerta apagada por omisión."""
    import framing_capture as fc, non_intervention_capture as ni, retrospective_capture as rc
    import test_management_trace_eight_pieces_analysis as ep
    for module in (rc, fc, ni):
        assert ep._gate_is_off(module) is True
    # y el registro sigue llevando las cuatro rutas de las tres capturas que `CT-5` conectó
    import curricular_view as cv
    for path in ("observed_by_resident.words", "non_intervention.words",
                 "framing_use.handover_impression.words", "framing_use.recent_case_context.words"):
        assert path in cv.STEP_PATHS, path
        assert path.split(".")[0] in cv.READABLE, path


def test_e5_el_modulo_de_vinculacion_no_alcanza_el_nucleo_comun():
    """El aislamiento que `TD-446` cerró: por el paquete curricular no se llega a `clinical_core`."""
    import importlib, sys
    for name in [key for key in list(sys.modules) if key.startswith("clinical_core")]:
        del sys.modules[name]
    importlib.reload(cl)
    cl.link(cr.programs()[ev.PROGRAM])
    assert not [key for key in sys.modules if key.startswith("clinical_core")], \
        "la vinculación curricular no puede alcanzar el núcleo común"


# == F · la regla conjuntiva sigue siendo una decisión docente, con su alcance medido ===============================
def test_f1_la_regla_conjuntiva_no_se_adopta_y_se_dice_por_que():
    said = ev.everything()["the_conjunctive_rule_is_still_a_faculty_decision"]
    assert said["adopted"] is False
    assert said["scope"] == 10 and said["of"] == 33
    # y la degeneración que iba a cerrar ya está cerrada: 0 hoy, y el control positivo sí dispara
    assert said["the_degeneration_it_would_close"] == 0
    assert said["the_same_measured_under_the_pre_rule"] > 0


# == G · el documento se regenera desde la medición =================================================================
def test_g1_el_documento_publicado_es_el_que_esta_medicion_escribe():
    """Un documento generado nunca se edita a mano: si el árbol y la medición difieren, esto falla."""
    publicado = (ev.ROOT / ev.DOCUMENT).read_text(encoding="utf-8")
    assert publicado == ev.render_all(), "regenera con write_document(): el documento no se edita a mano"


def test_g2_el_documento_dice_que_la_cobertura_bajo_y_con_que_cifras():
    texto = (ev.ROOT / ev.DOCUMENT).read_text(encoding="utf-8")
    said = ev.coverage_delta()
    assert "La cobertura bajó, y es el resultado esperado" in texto
    assert f"| comportamientos vinculados | {said['linked']['before']} | {said['linked']['after']} | " in texto
    assert f"| huecos declarados | {said['gaps']['before']} | {said['gaps']['after']} |" in texto
    # y las tres inferencias aparecen con su nombre
    for name in cl.FORBIDDEN_INFERENCES:
        assert name in texto, name


def test_g3_el_documento_anterior_dice_que_td_842_quedo_resuelta():
    """El documento de la fase 13 dejaba `TD-842` como abierta: al cerrarla, deja de decirlo."""
    import test_trace_capture_bridge_analysis as bridge
    texto = (bridge.ROOT / bridge.DOCUMENT).read_text(encoding="utf-8")
    assert "`TD-842` · RESUELTA el 2026-12-31" in texto
    assert "docs/PHASE14_CURRICULAR_EVIDENCE_CLASS.md" in texto
    # y sigue siendo el que su propia medición escribe
    assert texto == bridge.render_all()
