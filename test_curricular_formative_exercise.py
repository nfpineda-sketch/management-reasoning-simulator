"""Las guardas de la lectura formativa **en ejercicio**, y de las dos prohibiciones que la gobiernan.

Cada afirmación con su control, y los controles van sobre material real, no sobre un ejemplo escrito a mano.

* **A** · la concesión en ejercicio: la lectura se **ofrece** por primera vez sobre un encuentro que el motor
  real juega, y las dos mitades de la compuerta niegan por su cuenta;
* **B** · no se desborda: con la lectura concedida, «¿puede evaluar competencia?» sigue dando no por las dos rutas,
  y la sexta etapa de la escalera sigue cerrada;
* **C** · la prohibición del guion sobre la **lectura ofrecida** y sobre el **caso sintético**, las dos cosas que el
  apartado 27 autoriza, cada una con su control positivo;
* **D** · las dos prohibiciones del apartado 28: nada del modelo se le atribuye al residente, y la reflexión está
  protegida antes de la comparación;
* **E** · el costo de promover Medicina Interna y Hospital Medicine, con la guarda de la fecha de verificación
  **más estricta** que antes y su control en las dos direcciones;
* **F** · lo que esta capa no hace: no aprueba, no persiste, no puntúa y no usa IA.
"""
from __future__ import annotations

import pytest

import curricular_behaviors as cb
import curricular_program as cp
import curricular_registry as cr
import test_curricular_formative_exercise_analysis as fe
from curricular_chain import contextual_opportunities as co
from curricular_chain import formative_grant as fg
from curricular_chain import moment as mo


@pytest.fixture(scope="module")
def gi():
    return fe.offered_reading("E2E-R2-01-GI-BLEED")


# -- A. la concesión, en ejercicio ------------------------------------------------------------------------------
def test_a1_la_lectura_se_ofrece_por_primera_vez_sobre_un_encuentro_real(gi):
    """Lo que faltaba: `offer=True` no levanta. Hasta esta medición no se ejecutaba en ninguna parte del árbol."""
    assert gi["offered_to_anyone"] is True
    assert gi["was_only_built_before"] is False, "la cadena la construye sin ofrecerla, y eso no cambió"
    assert gi["the_gate"]["approval"] == cr.APPROVED_FOR_FORMATIVE_READING
    assert gi["the_gate"]["may_be_read_formatively"] is True
    assert gi["the_gate"]["may_show_now"] is True and gi["the_gate"]["refusals"] == []


@pytest.mark.parametrize("set_id", list(fe.EXERCISED_SETS))
def test_a2_los_dos_encuentros_reales_devuelven_los_cuatro_estados_y_ningun_puntaje(set_id):
    """Qué devuelve el marco leído formativamente, sobre los dos encuentros que el motor juega."""
    found = fe.offered_reading(set_id)
    assert set(found["states"]) == {"observed", "not_observed_despite_an_opportunity",
                                    "not_assessable_in_this_encounter", "insufficient_information"}
    assert sum(found["states"].values()) == found["entries"] == len(found["behaviors"])
    assert found["entries"] > 0
    # cada comportamiento con su estado del vocabulario del repositorio, y nada más
    assert {row["state"] for row in found["behaviors"]} <= set(cb.STATES)
    assert found["judgment_problems"] == [] and found["total_problems"] == []
    assert fe.score_problems(found) == []


def test_a3_la_reflexion_posterior_es_una_fuente_distinta_y_nunca_la_conducta(gi):
    assert gi["reflection_source"] == "REFLECTION_AFTER_THE_ENCOUNTER"
    # y lo que el encuentro le puso delante viaja aparte de su conducta, con su propia cuenta
    assert all(isinstance(row["context_evidence"], int) for row in gi["behaviors"])


def test_a4_control_sin_la_concesion_ofrecer_la_misma_lectura_falla_cerrado():
    """El control de `test_a1`: la diferencia tiene que venir de la concesión, no de que la llamada nunca levante."""
    found = fe.refused_without_the_grant()
    assert found["approval_without_the_grant"] == cr.NOT_APPROVED
    assert found["may_be_read_formatively"] is False
    assert found["offering_raises"] is True
    assert "no tiene la decisión docente de lectura formativa" in found["refusal"]
    # y la lectura se CONSTRUYE igual: lo que la aprobación gobierna es ofrecerla
    assert found["the_reading_is_still_built"] is True and found["built_but_not_offered"] is False


def test_a5_control_el_momento_niega_por_su_cuenta_y_cada_mitad_por_su_razon():
    """La otra mitad de la compuerta, sobre el MISMO intento real: concedida la aprobación, el momento manda."""
    found = fe.refused_at_the_wrong_moment()
    assert found["approved"] is True
    assert found["during_the_encounter"]["may_show"] is False
    assert found["during_the_encounter"]["refusals"] == [mo.WOULD_CONTAMINATE_THE_REASONING]
    assert found["closed_reflection_pending"]["may_show"] is False
    assert found["closed_reflection_pending"]["refusals"] == [mo.WOULD_CONTAMINATE_THE_REFLECTION]
    assert found["after_the_reflection"]["may_show"] is True
    assert found["each_half_has_its_own_refusal"] is True


def test_a6_el_mandato_de_hoy_reafirma_el_mismo_nivel_y_no_concede_uno_nuevo():
    """`experimental` no es un cuarto nivel: los niveles del registro son tres y la palabra no es ninguno."""
    found = fe.reaffirmation()
    assert found["the_level_today"] == found["the_mandate_concedes"] == cr.APPROVED_FOR_FORMATIVE_READING
    assert found["they_are_the_same_level"] is True
    assert found["experimental_is_not_a_level"] is True
    assert len(found["approval_levels"]) == 3
    assert found["the_grant_in_the_tree"]["decision_id"] == "FD-CURR10-01"


# -- B. no se desborda ------------------------------------------------------------------------------------------
def test_b1_la_lectura_concedida_no_arrastra_la_evaluacion_de_competencia():
    found = fe.does_not_overflow()
    assert found["route_registry"]["may_be_read_formatively"] is True
    assert found["route_registry"]["may_assess_competence"] is False
    assert found["route_registry"]["may_be_used_with_residents"] is False
    assert found["route_ladder"]["may_assess_competence"] is False
    assert found["both_routes_say_no"] is True


def test_b2_la_sexta_etapa_de_la_escalera_sigue_cerrada():
    import test_curriculum_stage_ladder_analysis as sl
    found = fe.does_not_overflow()
    assert found["route_ladder"]["sixth_stage"] == sl.NOT_GRANTED
    assert found["the_ladder_of_the_granted_programme"]["sixth_stage"] == sl.NOT_GRANTED
    assert found["the_sixth_stage_stays_closed"] is True
    # ninguna etapa concedida para ningún programa, que es como estaba
    assert found["route_ladder"]["granted"] == []


def test_b3_la_concesion_alcanza_a_un_solo_programa():
    found = fe.does_not_overflow()
    assert set(found["reaches_one_programme_only"]) == set(cr.programs()) - {cr.EMERGENCY_MEDICINE}
    assert set(found["reaches_one_programme_only"].values()) == {cr.NOT_APPROVED}


def test_b4_control_una_decision_del_otro_nivel_si_cambiaria_la_respuesta():
    """Control de `test_b1`: si el registro nunca dijera que sí, decir que no aquí no significaría nada."""
    program = fg.granted_program()
    decision = {**dict(program["approval_decision"]), "grants": cr.APPROVED_AS_ASSESSMENT_INSTRUMENT,
                "evidence": {"program_id": cr.EMERGENCY_MEDICINE, "instrument_properties": "x",
                             "appeal_process": "y"}}
    other = {**program, "approval_decision": decision, "approval": cr.APPROVED_AS_ASSESSMENT_INSTRUMENT}
    assert cr.may_assess_competence(other) is True, "el control no mueve lo que dice mover"


def test_b5_td_361_queda_estrechada_y_no_cerrada():
    found = fe.where_the_decision_lives()
    assert found["so_td_361_is"] == "NARROWED_NOT_CLOSED"
    assert found["the_decision_is_a_dict_the_caller_brings"] is True
    assert found["there_is_still_no_store"]["count"] == 0
    assert found["there_is_a_signature_now"]["granted_over_digest_length"] == 64
    assert found["there_is_a_signature_now"]["no_successor_is_needed_today"] is True


# -- C. la prohibición del guion ----------------------------------------------------------------------------------
def test_c1_la_lectura_ofrecida_no_declara_ninguna_accion_esperada():
    found = fe.the_offered_reading_is_not_a_script()
    assert found["script_signals"] == 0 and found["signals"] == []
    assert found["no_entry_names_an_expected_action"] is True
    assert found["every_state_carries_its_meaning"] is True
    assert found["own_sentences_checked"] > 0, "un detector que no mira ninguna frase no mide nada"


def test_c2_control_una_lectura_con_guion_dispara_las_cuatro_senales():
    found = fe.scripted_reading_control()
    assert found["all_four_fire"] is True
    assert found["the_real_one_fires_none"] is True
    assert set(found["kinds"]) == {co.A_SCRIPT, co.A_SEQUENCE, co.A_SCORE, co.A_CORRECT_ANSWER}


def test_c3_cuatro_manejos_razonables_distintos_dan_la_misma_lectura_y_ninguno_un_guion():
    """La otra mitad de la prohibición, sobre la salida: llegar por otro camino no se lee como llegar mal."""
    found = fe.plurality_of_the_offered_reading()
    assert found["strategies"] == 4
    assert found["distinct_order_sequences"] == 4, "si los cuatro manejos fueran uno, la medición sería vacua"
    assert found["distinct_state_readings"] == 1
    assert found["every_offered_reading_is_free_of_script_signals"] is True
    assert found["verdict_already_measured"] == "SAME_COMPETENCY_EVIDENCE_FROM_DIFFERENT_MANAGEMENTS"
    assert all(row["offered_to_anyone"] is True for row in found["rows"])


def test_c4_el_caso_sintetico_propone_y_no_dicta():
    found = fe.the_synthetic_case_is_not_a_script()
    assert found["script_signals"] == 0 and found["signals"] == []
    assert found["the_declaration_is_only_proposed"] is True
    assert found["state"] == "SYNTHETIC_CANDIDATE_CASE_NOT_AUTHORIZED_FOR_RESIDENTS"
    assert found["usable_with_residents"] is False
    # `expected_evidence` nombra campos del registro, nunca acciones, y se comprueba en vez de suponerse
    assert found["expected_evidence_is_not_a_script_key"] is True
    assert found["expected_evidence_names_record_fields_only"] is True
    assert found["expected_evidence"], "una propuesta sin evidencia exigible no probaría nada"


def test_c5_control_un_caso_sintetico_con_guion_dispara_las_cuatro_senales():
    found = fe.scripted_candidate_control()
    assert found["all_four_fire"] is True and found["the_real_one_fires_none"] is True


def test_c6_el_detector_es_el_que_ya_estaba_y_no_uno_nuevo():
    """Ninguna señal nueva: las claves y las frases son las del detector publicado, leídas de él."""
    assert fe.SCRIPT_SIGNALS is co.SCRIPT_KEYS
    assert fe.SCRIPT_PHRASES is co.SCRIPT_PHRASES
    # y las siete oportunidades contextuales siguen limpias con el mismo detector, que no se tocó
    assert co.script_problems() == []


# -- D. las dos prohibiciones del apartado 28 ---------------------------------------------------------------------
def test_d1_nada_del_modelo_se_le_atribuye_al_residente():
    found = fe.nothing_of_the_model_is_attributed_to_the_resident()
    import clinical_trace as ct
    assert found["model_derived_rows"] == 0
    assert ct.MODEL_DERIVED not in found["provenances"]
    assert found["resident_expressed_rows_without_own_words"] == []
    assert found["the_context_travels_under_its_own_key"] is True
    assert found["the_record_claims_nothing_of_a_model"] == []
    assert found["by_key"], "una medición sin ninguna fila de evidencia no mide nada"


def test_d2_control_la_procedencia_del_modelo_existe_y_el_registro_la_sabe_nombrar():
    """Control de `test_d1`: que no aparezca tiene que significar algo. La procedencia existe, el registro la
    declara y la lectura se construyó con el perfil que no la produce."""
    import clinical_trace as ct
    assert ct.MODEL_DERIVED in ct.PROVENANCE, "la procedencia del modelo tiene que existir para que su ausencia diga algo"
    found = fe.nothing_of_the_model_is_attributed_to_the_resident()
    assert found["profile_the_reading_was_built_with"] == ct.NO_PROFILE.id
    assert found["forbidden_claims"], "la lista de afirmaciones prohibidas no puede estar vacía"


def test_d3_la_reflexion_esta_protegida_antes_de_la_comparacion():
    found = fe.the_reflection_is_protected_before_the_comparison()
    assert found["the_moment"]["the_two_refusals_are_different"] is True
    assert found["the_order"]["problems"] == []
    assert found["the_order"]["the_curricular_reading_comes_last"] is True
    assert found["the_order"]["an_inverted_order_is_detected"] is True
    assert found["the_reflection_is_a_separate_source"] is True


# -- E. el costo de promover las dos declaraciones provisionales ----------------------------------------------------
def test_e1_las_dos_siguen_provisionales_y_fuera_de_todo_encuentro_real():
    found = fe.promotion_cost()
    assert found["declarations"] == 2
    assert found["none_was_promoted"] is True
    assert found["none_reads_a_real_encounter"] is True
    assert found["no_network_was_touched"] is True
    assert {row["specialty"] for row in found["rows"]} == {"internal_medicine", "hospital_medicine"}
    for row in found["rows"]:
        assert row["today"]["reading_a_real_encounter_raises"] is True
        assert "provisional" in str(row["today"]["refusal"]).lower()


def test_e2_una_maquina_no_puede_dar_ninguno_de_los_campos():
    found = fe.promotion_cost()
    assert found["a_machine_can_supply_none_of_the_fields"] is True
    for row in found["rows"]:
        assert row["steps_a_machine_can_do"] == 0
        assert row["steps_a_person_must_do"] + row["steps_a_faculty_decision_must_do"] == 6
        assert row["candidate_documents"] >= 1


def test_e3_la_guarda_de_la_fecha_de_verificacion_es_mas_estricta_que_antes():
    """La estrechez del 2026-12-31: una declaración no compra `VERIFIED` con una frase en lugar de una fecha.

    Es la MISMA forma que este repositorio ya exige en otros dos sitios, y por eso no es un criterio nuevo.
    """
    found = fe.promotion_cost()
    assert found["the_gate_refuses_both_as_declared"] is True
    for row in found["rows"]:
        assert row["as_declared_today_a_verified_claim_is_refused"] is True
        assert "AAAA-MM-DD" in str(row["the_refusal"])
        assert "verified_on" in row["fields_that_deny_their_own_verification"]


@pytest.mark.parametrize("value", ["not verified", "never", "nobody", "noviembre de 2020", "2026/12/31", "", "   "])
def test_e4_control_una_fecha_que_no_es_una_fecha_se_rechaza_en_las_dos_puertas(value):
    """Las dos puertas que deciden `may_read_evidence`, y cada una protege sola."""
    import curricular_sources as cs
    fields = {"organization": "Somebody", "document": "A document", "version": "1",
              "url": "https://example.invalid", "verified_on": value, "verified_by": "a person",
              "specialty": "internal_medicine", "page_convention": "printed"}
    with pytest.raises(cp.ProgramError):
        cp.declare_document(document_state=cp.VERIFIED, **fields)
    with pytest.raises(cs.CurricularSourceError):
        cs._document_state({**fields, "document_state": cp.VERIFIED})


def test_e5_control_una_fecha_con_forma_si_pasa_y_el_estado_que_no_la_reclama_no_se_toca():
    """La dirección contraria: la guarda sólo muerde donde la declaración RECLAMA la verificación."""
    import curricular_sources as cs
    fields = {"organization": "Somebody", "document": "A document", "version": "1",
              "url": "https://example.invalid", "verified_on": "2026-09-13", "verified_by": "a person",
              "specialty": "internal_medicine", "page_convention": "printed"}
    assert cp.declare_document(document_state=cp.VERIFIED, **fields)["may_read_evidence"] is True
    assert cs._document_state({**fields, "document_state": cp.VERIFIED}) == (cp.VERIFIED, True)
    # y una declaración que no reclama la verificación sigue aceptando lo que decía antes
    honest = {**fields, "verified_on": "not verified", "verified_by": "nobody"}
    assert cp.declare_document(**honest)["document_state"] == cp.NOT_VERIFIED
    assert cp.declare_document(document_state=cp.PROVISIONAL, **honest)["may_read_evidence"] is False


def test_e6_ninguna_declaracion_publicada_cambio_de_estado_por_la_estrechez():
    """El radio de la estrechez, medido: las tres declaraciones del registro dan lo que daban."""
    import competency_mapping as cm
    programs = cr.programs()
    assert programs[cr.EMERGENCY_MEDICINE]["document_state"] == cp.VERIFIED
    assert cr.may_read_evidence(programs[cr.EMERGENCY_MEDICINE]) is True
    assert all(dict(source).get("verified_on") for source in cm.SOURCES.values())
    assert cp.verification_date_problem(programs[cr.EMERGENCY_MEDICINE]["document"]["verified_on"]) is None
    for key, program in programs.items():
        if key == cr.EMERGENCY_MEDICINE:
            continue
        assert program["document_state"] == cp.PROVISIONAL


def test_e7_verificar_el_documento_no_aprobaria_el_marco():
    found = fe.promotion_cost()
    for row in found["rows"]:
        supplied = row["with_the_person_fields_supplied"]
        assert supplied is not None and supplied["may_read_evidence"] is True
        assert supplied["and_still_not_approved"] is True and supplied["registered"] is False
    assert "dos decisiones docentes más" in found["and_verifying_it_would_still_not_approve_it"]


# -- G. qué llega a la lectura, y quién la ofrece hoy ---------------------------------------------------------------
def test_g1_cuatro_de_las_ocho_piezas_declaradas_llegan_a_la_lectura_ofrecida():
    """Lo que el registro lleva y lo que la lectura cuenta no son lo mismo, y la diferencia tiene su razón."""
    found = fe.pieces_that_reach_the_offered_reading()
    assert found["pieces_declared_by_the_repository"] == 8
    assert len(found["pieces_that_reach_it"]) + len(found["pieces_that_do_not"]) == 8
    assert found["pieces_that_reach_it"] and found["pieces_that_do_not"], (
        "si llegaran todas o ninguna, la medición no diría nada")
    assert found["evidence_paths_in_the_offered_reading"]
    # y las que no llegan incluyen las dos que el repositorio declara débiles para razonamiento
    weak = {name for row in found["rows"] for name in row["weak_for_reasoning"]}
    assert weak <= set(cb.WEAK_FOR_REASONING) and weak


def test_g2_las_doce_del_apartado_28_no_estan_en_el_repositorio_y_se_dice():
    """No se inventan doce nombres: se mide sobre las ocho que el árbol declara y se declara el límite."""
    found = fe.pieces_that_reach_the_offered_reading()
    assert "no lleva esa lista" in found["the_twelve"]
    import test_management_trace_eight_pieces_analysis as ep
    assert len(ep.EIGHT_PIECES) == 8 == found["pieces_declared_by_the_repository"]


def test_g3_hoy_no_la_ofrece_ninguna_pantalla():
    """El límite de todo lo anterior, medido sobre el grafo de importación que la guarda de al lado ya arma."""
    found = fe.nobody_offers_it_yet()
    assert found["no_screen_offers_it"] is True
    assert found["production_modules_that_name_the_grant"] == []
    assert found["production_modules_that_call_it"] == []
    assert found["production_modules_that_offer_it"] == []
    # y el censo no está vacío: alguien la nombra, y son arneses
    assert found["names_the_grant"] and found["calls_the_moment_rule"]
    assert all(name.startswith("test_") for name in found["names_the_grant"])


def test_g3b_el_paquete_de_la_concesion_si_es_alcanzable_y_eso_va_dicho():
    """La afirmación no descansa en el aislamiento: `TD-505` hizo del cargador del paquete producción a propósito,
    así que la aplicación llega al **paquete**. Lo que no llega es a la concesión."""
    found = fe.nobody_offers_it_yet()
    assert found["is_it_reachable_from_the_runtime_roots"] is True
    assert found["which_modules_import_the_package"], "si nadie lo importara, la alcanzabilidad sería otra cosa"
    assert found["harnesses_reachable_from_the_application"] == []
    assert len(found["runtime_roots"]) == 5


def test_g4_la_aplicacion_no_alcanza_esta_capa():
    """La barrera del prefijo `test_`: se ejecuta la guarda que ya existe, en vez de confiar en un comentario."""
    import test_the_application_reaches_no_analysis_harness as guard
    graph = guard._graph()
    assert guard._harnesses_reachable(graph) == []
    # y los dos módulos de esta línea están en el grafo como arneses, no como producción
    modules = guard._modules()
    for name in ("test_curricular_formative_exercise_analysis", "test_curricular_formative_exercise"):
        assert name in modules or name in graph, name


# -- F. lo que esta capa no hace ------------------------------------------------------------------------------------
def test_f1_la_salida_entera_no_lleva_ni_un_puntaje():
    report = fe.report()
    assert fe.score_problems(report) == []
    assert report["adopted"] is False and report["usable_with_residents"] is False
    assert report["clinically_validated"] is False
    assert report["approval"] == cb.PROPOSED


def test_f2_no_usa_ia_ni_red_y_no_persiste_nada():
    """Medido sobre la fuente, no prometido: ningún proveedor, ninguna red y ninguna escritura."""
    import ast
    import inspect
    tree = ast.parse(inspect.getsource(fe))
    imported = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    imported |= {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
    for name in imported:
        head = str(name).split(".")[0]
        assert head not in {"anthropic", "openai", "requests", "urllib", "httpx", "socket"}, name
    source = inspect.getsource(fe)
    for forbidden in ("write_text(", "open(", "json.dump(", "requests.", "urlopen"):
        assert forbidden not in source, forbidden


def test_f3_ningun_marco_quedo_aprobado_en_el_registro_publicado():
    """La afirmación que nueve arneses hacen, comprobada también aquí: la concesión no tocó el registro."""
    programs = cr.programs()
    assert not any(cr.may_be_read_formatively(program) for program in programs.values())
    assert not any(cr.may_assess_competence(program) for program in programs.values())
    assert "approval_decision" not in cr.emergency_medicine()
