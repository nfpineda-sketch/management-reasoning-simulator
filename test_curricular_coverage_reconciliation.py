"""Las guardas de la reconciliación curricular y de las ocho piezas del Management Trace.

Cada aserción con su control: un detector que nunca dispara no demuestra nada, y es exactamente el defecto que
estas dos capas vienen a medir. Nada de lo que hay aquí adopta una regla, aprueba un marco, concede una etapa ni
produce un puntaje.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_view as cv
import reasoning_questions as rq
import retrospective_capture as rc
import test_curricular_coverage_reconciliation_analysis as cr
import test_management_trace_eight_pieces_analysis as ep

ROOT = Path(__file__).resolve().parent


# == A · las cuatro afirmaciones del mandato, medidas una por una ===================================================
def test_a1_los_campos_de_cada_afirmacion_se_leen_del_repositorio_y_no_de_esta_capa():
    """Si alguien cambia `EVIDENCE_OF_THE_KIND`, la respuesta de esta capa cambia sola."""
    for claim, kind in cr.KIND_OF_THE_CLAIM.items():
        assert cr.fields_of_the_claim(claim) == tuple(cb.EVIDENCE_OF_THE_KIND[kind]), claim
    # y ninguna de las tres clases que nombra es inventada
    assert set(cr.KIND_OF_THE_CLAIM.values()) <= set(cb.OBSERVATION_KINDS)


def test_a2_las_tres_afirmaciones_estan_implementadas():
    """2026-12-30: la tercera se aplicó. Antes de hoy la resolución del 2026-12-28 cubría dos de las tres."""
    said = cr.claims()
    assert said["implemented"] == (cr.ORDERS_ARE_NOT_UNDERSTANDING, cr.PRIORITY_IS_NOT_REASONING,
                                   cr.REASSESSMENT_IS_NOT_UNDERSTANDING), said["implemented"]
    assert said["not_implemented"] == (), said["not_implemented"]
    # y la razón es estructural, no de redacción: los dos campos de la reevaluación están ya en el conjunto débil
    tercera = [row for row in said["claims"] if row["claim"] == cr.REASSESSMENT_IS_NOT_UNDERSTANDING][0]
    assert tercera["fields_already_weak"] == ("reassessment.resident", "reassessment.timing"), tercera
    assert tercera["fields_still_strong"] == ()


def test_a3_la_regla_parametrizada_es_la_MISMA_que_la_de_produccion():
    """El guardia que impide una segunda regla: con el conjunto débil publicado tiene que dar lo mismo, 33 de 33."""
    for item in cr.bindings():
        mine = cr._split_under(item["reads"], item["observation_kinds"], cb.WEAK_FOR_REASONING)
        theirs = cb.requirement_of(item["reads"], item["observation_kinds"])
        assert tuple(mine["required"]) == tuple(theirs["required"]), item["behavior_id"]
        assert tuple(mine["corroborating"]) == tuple(theirs["corroborating"]), item["behavior_id"]
        assert tuple(mine["missing_for"]) == tuple(theirs["missing_for"]), item["behavior_id"]


def test_a4_la_cobertura_de_hoy_es_la_publicada():
    """La medición parte de los conteos reales, no de los del documento."""
    hoy = cr.coverage_under(None)
    atados = [item for item in cr.bindings() if item["bound"]]
    assert hoy["behaviors"] == 33, hoy["behaviors"]
    # 2026-12-30: 30/3 -> 29/4 por la tercera afirmación del mandato, aplicada como regla derivada. El ANTES se
    # vuelve a medir --no se cita-- con `WEAK_BEFORE_THE_2026_12_30_DECISION`, abajo.
    assert hoy["bound"] == len(atados) == 29, (hoy["bound"], len(atados))
    assert hoy["gaps"] == 4
    assert hoy["behaviors_that_change"] == []
    assert hoy["is_the_published_set"] is True


def test_a5_la_cobertura_nunca_sube_por_esta_medicion():
    """El mandato prohíbe inflar la cobertura: la única dirección posible aquí es hacia abajo."""
    for extra in ((), ("reassessment.resident",), ("reassessment.resident", "reassessment.timing"),
                  ("expected_by_resident",)):
        bajo = cr.coverage_under(tuple(cb.WEAK_FOR_REASONING) + extra)
        assert bajo["bound"] <= bajo["bound_as_published"], (extra, bajo["bound"], bajo["bound_as_published"])


def test_a6_la_tercera_afirmacion_cambio_exactamente_un_comportamiento_y_subio_los_huecos():
    """El ANTES y el DESPUÉS, los dos medidos con el MISMO código sobre los mismos 33 comportamientos."""
    said = cr.the_third_claim()
    assert (said["bound_before"], said["gaps_before"]) == (30, 3)
    assert (said["bound_today"], said["gaps_today"]) == (29, 4)
    assert said["behaviors_that_changed"] == ["R3-01·b2"], said["behaviors_that_changed"]
    porque = said["why_each_changed"][0]
    assert porque["its_only_required_fields_before"] == ["reassessment.resident", "reassessment.timing"]
    assert porque["missing_evidence_for"] == [cb.CAUSAL_REASONING]
    assert said["the_coverage_moves_down_only"] is True and said["and_the_gaps_rose"] is True
    assert said["adopted"] is True
    # y se aplicó DERIVÁNDOLA, no añadiendo dos nombres a una lista
    assert said["it_is_now_derived_not_listed"] is True


def test_a7_una_lectura_nunca_escribe_el_conjunto_debil_no_se_toca_al_leerlo():
    """Lo que esta prueba protege no cambió: medir no adopta. Lo que cambió es QUÉ hay que medir."""
    antes = tuple(cb.WEAK_FOR_REASONING)
    cr.report()
    ep.report()
    assert tuple(cb.WEAK_FOR_REASONING) == antes == ("action.orders", "priority",
                                                     "reassessment.resident", "reassessment.timing")
    # y es derivado, no escrito a mano: ningún campo está a la vez en los dos conjuntos
    assert not (set(cb.WEAK_FOR_REASONING) & set(cb.STRONG_FOR_REASONING))


def test_a8_la_contradiccion_queda_resuelta_y_la_fila_se_conserva_entera():
    """CLAUDE.md manda señalar la contradicción y pedir decisión; el mandato del 2026-12-30 la decidió.

    Lo que esta prueba exige es que cerrarla **no** borre la fila: una medición que quedó abierta se cierra diciendo
    quién la cerró, cómo y qué costó, no quitando el renglón.
    """
    said = cr.report()["open_contradiction"]
    assert "2026-12-30" in said["what_the_mandate_says"]
    assert "WEAK_FOR_REASONING" in said["what_the_code_said"]
    assert "EVIDENCE_OF_THE_KIND" in said["how_it_was_resolved"]
    assert "30 a 29" in said["what_it_cost"] and "3 a 4" in said["what_it_cost"]
    assert said["approval"] == cb.PROPOSED
    assert cr.REASSESSMENT_IS_NOT_UNDERSTANDING in cr.claims()["implemented"]


# == B · la degeneración de `TD-250`, y su control ==================================================================
def test_b1_hoy_no_hay_ningun_comportamiento_observado_por_un_campo_debil_solo():
    said = cr.degeneration_today()
    assert said["count"] == 0, said["rows"]
    assert said["closed"] is True


def test_b2_el_control_positivo_dispara_sobre_material_real():
    """La regla anterior a `TD-250`, sobre los mismos 33: si el detector no disparara aquí no protegería nada."""
    control = cr.degeneration_positive_control()
    assert control["count"] == 10, control["count"]
    assert control["closed"] is False
    # y los tres que `TD-250` nombró están entre ellos
    ids = {row["behavior_id"] for row in control["rows"]}
    assert {"R1-04·b1", "R3-01·b2", "R2-01·b2"} <= ids, sorted(ids)


# == C · la regla conjuntiva, medida y no adoptada ==================================================================
def test_c1_la_regla_conjuntiva_se_mide_sin_adoptarse():
    said = cr.the_conjunctive_rule()
    assert said["adopted"] is False
    assert said["behaviors"] == 33
    # 2026-12-30: 12 -> 10. El alcance estructural de la regla conjuntiva son los comportamientos que exigen
    # MÁS DE UN campo, y al pasar los dos campos de la reevaluación a corroborantes dos comportamientos dejan
    # de exigir dos. La regla conjuntiva sigue medida y SIN adoptar (`TD-250`, decisión docente abierta).
    assert said["behaviors_with_more_than_one_required_field"] == 10, said["rows"]
    assert all(row["fields_that_would_all_be_needed"] > 1 for row in said["rows"])


def test_c2_no_se_rehace_la_medicion_que_ya_existe():
    """`strict_reading` ya mide el efecto sobre una lectura concreta: esta capa la nombra y no la copia."""
    import test_curricular_strategy_space_analysis as sp
    assert callable(sp.strict_reading)
    fuente = (ROOT / "test_curricular_coverage_reconciliation_analysis.py").read_text(encoding="utf-8")
    assert "strict_reading" in fuente and "def strict_reading" not in fuente


# == D · la ocasión no depende de que un observable cambie ==========================================================
def test_d1_ningun_comportamiento_exige_evidencia_en_un_observable():
    said = cr.occasions_do_not_depend_on_a_change()
    assert said["behaviors"] == 33
    assert said["behaviors_whose_required_evidence_is_an_observable"] == 0, said["rows"]


def test_d2_el_control_positivo_de_la_ocasion_dispara():
    control = cr.occasions_positive_control()
    assert control["the_detector_fires"] is True
    assert control["required_paths_that_are_an_observable"] == ["observed.changes"]


def test_d3_la_ocasion_de_la_captura_no_mira_si_algo_cambio():
    """Medido sobre el código real: el mismo turno con el observable quieto y movido da la MISMA ocasión."""
    quieto = ep._event_with_every_capture()
    quieto["state_after"] = {"observable": dict(quieto["state_before"]["observable"])}
    quieto["observation_snapshot"] = {**quieto["observation_snapshot"],
                                      "visible": dict(quieto["state_before"]["observable"])}
    quieto.pop(rc.KEY)
    movido = ep._event_with_every_capture()
    movido.pop(rc.KEY)
    assert rc.pending_for([quieto], 15) == rc.pending_for([movido], 15) == 0


# == E · las ocho piezas =============================================================================================
def test_e1_las_ocho_piezas_se_apoyan_en_las_siete_dimensiones_ya_declaradas():
    said = ep.pieces()
    assert said["count"] == 8
    import test_reasoning_evidence as mre
    declaradas = {item["id"] for item in mre.DIMENSIONS}
    nombradas = {dimension for _, dimension in ep.EIGHT_PIECES if dimension != ep.NO_DIMENSION}
    assert nombradas == declaradas, (nombradas ^ declaradas)
    assert said["pieces_with_no_declared_dimension"] == ("qué intenta conseguir",)


def test_e2_ningun_campo_de_ninguna_pieza_esta_inventado():
    for row in ep.pieces()["pieces"]:
        assert row["fields"], row["piece"]
        assert row["fields_exist_in_the_record"] is True, row
        for path in row["fields"]:
            assert path in cv.STEP_PATHS, (row["piece"], path)


def test_e3_tres_piezas_no_tienen_campo_propio_del_residente():
    said = ep.pieces()["by_state"]
    assert said[ep.PRESENT_AND_ASKED] == ("qué cree que está pasando", "qué interviene", "qué espera que ocurra",
                                          "cuándo planea reevaluar"), said[ep.PRESENT_AND_ASKED]
    assert said[ep.PRESENT_NOT_ASKED] == ("qué intenta conseguir",)
    assert said[ep.PRESENT_BUT_THE_ENCOUNTER_PRODUCED_IT] == ("qué observa después",)
    assert said[ep.PRESENT_BUT_READ_FROM_ANOTHER_DECISION] == ("cómo lo interpreta",
                                                               "qué mantiene, detiene o modifica")
    assert said[ep.ABSENT] == ()


def test_e4_la_pantalla_pregunta_cuatro_cosas_y_el_registro_lleva_seis_ranuras():
    said = ep.questions_on_screen()
    assert said["count"] == len(rq.QUESTIONS) == 4
    assert all(row["every_path_exists"] for row in said["questions"]), said["questions"]
    assert said["slots_no_box_asks_for"] == ("rationale", "management_priority", "preservation_goal"), said
    # y los caminos que una casilla llena son campos reales del registro
    for path in said["paths_a_box_asks_for"]:
        assert path in cv.STEP_PATHS, path


#: Lo que esta misma medición dio el 2026-12-30 ANTES de que el lector existiera, publicado en
#: `docs/PHASE12_CURRICULAR_RECONCILIATION.md` §5 (`TD-837`). Se deja escrito porque es el ANTES de un cambio
#: deliberado y no se puede volver a medir: con el lector en el árbol, el centinela aparece. No es una expectativa
#: de esta prueba; es la cifra de la que se parte.
ANTES_TD_837 = {"reach_the_record_today": (),
                "do_not_reach_the_record_today": ("retrospective_capture", "framing_capture",
                                                  "non_intervention_capture")}


def test_e5_las_tres_capturas_llegan_al_registro_determinista():
    """`TD-837` reparada: el lector existe (`CT-5`) y las tres capturas llegan al registro determinista.

    El ANTES está en `ANTES_TD_837` y en el documento que lo publicó: ninguna de las tres llegaba, porque dos no
    tenían lector y la del encuadre pedía un puente que ningún módulo de producción entregaba. Lo que cambió es el
    LECTOR, no el encuentro: no se añadió ninguna casilla, ninguna pregunta y ningún campo, y las tres compuertas
    siguen apagadas por omisión, que es lo que esta prueba sigue exigiendo.
    """
    said = ep.captures_that_reach_the_record()
    assert set(said["reach_the_record_today"]) == {"retrospective_capture", "framing_capture",
                                                   "non_intervention_capture"}, said["reach_the_record_today"]
    assert said["do_not_reach_the_record_today"] == (), said["do_not_reach_the_record_today"]
    assert set(ANTES_TD_837["do_not_reach_the_record_today"]) == set(said["reach_the_record_today"])
    por_nombre = {row["capture"]: row for row in said["captures"]}
    # y el puente del encuadre sigue funcionando: la captura que vive en el ESTADO del encuentro, y no en el evento,
    # llega por donde la pantalla real se la entrega
    assert por_nombre["framing_capture"]["reaches_the_record_when_the_bridge_is_given"] is True
    # lo que no cambió, y es lo que impide que esto sea un cuestionario: las tres compuertas siguen cerradas
    assert all(row["gate_is_off_by_default"] for row in said["captures"])


def test_e6_sobre_un_intento_sin_respuestas_la_pantalla_no_anade_la_clave_y_eso_es_correcto():
    """2026-12-30: esta medición ya no dice lo que decía. Con `CT-5` la pantalla **sí** arma el puente cuando el
    estado del encuentro lleva respuestas; sobre un intento que no lleva ninguna no añade la clave, que es lo
    correcto. El control de que el puente se arma --con su control negativo-- está en `CB-1`."""
    said = ep.the_screen_builds_no_bridge()
    assert said["the_case_supplies_authored_framing"] is True, said
    assert said["context_keys_the_screen_builds"] == ("handover",), said
    assert said["framing_responses_is_among_them"] is False


def test_e7_las_cuatro_condiciones_se_cumplen_en_codigo_que_ya_existe():
    said = ep.the_four_conditions()
    assert said["conditions"] == ep.FOUR_CONDITIONS
    assert set(said["all_four_met_by"]) == {"retrospective_capture", "non_intervention_capture"}, said["all_four_met_by"]
    # y lo que le falta a la tercera se DECLARA en vez de taparse
    encuadre = [row for row in said["captures"] if row["capture"] == "framing_capture"][0]
    assert encuadre[ep.ONLY_IN_RELEVANT_OPPORTUNITIES]["refusals_are_measurable"] is False
    assert encuadre[ep.CONTEMPORANEOUS_VS_RECALLED]["met"] is True


def test_e8_no_se_propone_ninguna_casilla_nueva_y_ya_no_falta_ningun_lector():
    """Sigue sin proponerse ninguna casilla; lo que antes faltaba --los dos lectores-- ya no falta (`CT-5`)."""
    said = ep.proposals()
    assert said["boxes_proposed"] == 0
    assert said["readers_that_would_be_needed"] == (), said["readers_that_would_be_needed"]
    # cada pieza que una captura ya preguntaba, llega ahora al registro por esa captura
    for row in said["proposals"]:
        assert tuple(row["and_it_reaches_the_record"]) == tuple(row["a_capture_already_asks_it"]), row


# == F · los dos límites que no se negocian =========================================================================
def test_f1_una_oportunidad_perdida_queda_declarada_y_no_se_reconstruye():
    said = ep.a_missed_opportunity_is_declared()
    assert said["the_state_exists"] is True
    assert said["it_is_not_a_finding_about_the_resident"] is True
    assert said["reflection_never_changes_a_state"] is True
    assert said["the_two_sources_are_named"] == (cb.DURING_THE_ENCOUNTER, cb.AFTER_THE_ENCOUNTER)
    # el control: si alguna vinculación de reflexión dijera que cambia el estado, esto tiene que caerse
    con_defecto = {"X·b1": {**dict(next(iter(cb.REFLECTION_BINDINGS.values()))), "changes_the_state": True}}
    assert not all(not dict(b).get("changes_the_state") for b in con_defecto.values())


def test_f2_el_comparador_experto_no_es_una_clave_de_respuestas():
    said = ep.the_expert_comparator_is_not_an_answer_key()
    assert said["it_is_the_empty_profile"] is True
    assert said["model_derived_values_in_what_the_screen_reads"] == 0
    assert said["the_field_still_exists"] is True
    assert said["and_it_is_empty_without_a_profile"] is True


# == G · esto no es un puntaje ======================================================================================
def test_g1_ninguna_salida_lleva_un_puntaje():
    assert cr.score_problems(cr.report()) == []
    assert ep.score_problems(ep.report()) == []


def test_g2_el_control_positivo_del_detector_de_puntaje_dispara():
    problemas = cr.score_problems(cr.a_scored_reading())
    clases = {item["problem"] for item in problemas}
    assert clases == {"A_NUMBER_THAT_IS_NOT_A_DECLARED_COUNT", "A_VERDICT_THAT_READS_AS_A_SCORE"}, problemas


# == H · lo que estas dos capas no tocan ============================================================================
@pytest.mark.parametrize("name", ["test_curricular_coverage_reconciliation_analysis.py",
                                  "test_management_trace_eight_pieces_analysis.py"])
def test_h1_ninguna_de_las_dos_escribe_nada_ni_llama_a_ningun_modelo(name):
    source = (ROOT / name).read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    assert not (imported & {"anthropic", "openai", "ai_interpreter", "requests", "httpx", "urllib"}), imported
    # y no escribe: ninguna llamada a open(...) en modo de escritura ni a un almacén
    assert "open(" not in source.replace("gate_is_open(", "").replace("_gate_is_off", "")
    assert "_store" not in source and "write_text" not in source


def test_h2_las_dos_lecturas_son_deterministas():
    assert json.dumps(cr.report(), sort_keys=True, default=str) == json.dumps(cr.report(), sort_keys=True, default=str)
    assert json.dumps(ep.report(), sort_keys=True, default=str) == json.dumps(ep.report(), sort_keys=True, default=str)


def test_h3_ni_el_registro_ni_las_preguntas_ni_los_campos_se_mueven():
    antes = (ct.VERSION, tuple(rq.QUESTIONS), tuple(sorted(cv.STEP_PATHS)), tuple(cb.WEAK_FOR_REASONING),
             tuple(cb.OBSERVATION_KINDS))
    cr.report()
    ep.report()
    assert (ct.VERSION, tuple(rq.QUESTIONS), tuple(sorted(cv.STEP_PATHS)), tuple(cb.WEAK_FOR_REASONING),
            tuple(cb.OBSERVATION_KINDS)) == antes


def test_h4_ninguna_etapa_concedida_ni_marco_aprobado_por_estas_capas():
    """Lo que el mandato no concede sigue sin estar concedido después de correr las dos capas."""
    import curricular_registry as reg
    import test_curriculum_stage_ladder_analysis as ladder
    programas = reg.programs()
    assert programas, programas
    for name, program in programas.items():
        assert reg.may_assess_competence(program) is False, name
        assert reg.may_be_used_with_residents(program) is False, name
    # y las seis etapas de la escalera siguen sin conceder, para todo programa declarado
    estados = ladder.stages_of_the_declared_programs()
    for program_id, row in dict(estados.get("programs") or estados).items():
        for stage, state in dict(dict(row).get("stages") or row).items():
            assert state == ladder.NOT_GRANTED, (program_id, stage, state)
