"""L1.1 y L1.2: las seis etapas del control definitivo de la fuente y los cinco resultados.

Lo que protege: que las seis etapas estén separadas y cada una responda su propia pregunta; que la condición
fisiológica sea un compuesto con histéresis y con **salida**, de modo que la vía no pueda trabarse como la regla
heredada; que los cuatro resultados del procedimiento ordenen el control del sangrado y la recuperación del
paciente como la clínica exige; y que **nada se normalice a mano**.

Lo que no protege: ninguna constante está calibrada. La evidencia publicada sostiene la ESTRUCTURA de las reglas,
no sus números, y `family_engine` no se modificó.
"""
from __future__ import annotations

# Esta familia de pruebas sólo tiene sentido con el núcleo activo aceptado por la compuerta de linaje: mientras
# un sucesor está en certificación el núcleo activo es un CANDIDATE, la compuerta lo rechaza —y hace bien— y
# nada de esto puede correr. Se SALTAN en vez de fallar, para no ensuciar una certificación de nivel 3 con un
# fallo que no es un defecto sino el estado declarado de la enmienda.
#
# La condición es el ESTADO REAL del linaje, no una variable de entorno. Mientras lo fue, estas pruebas se
# saltaban en toda corrida que no declarara la vista previa, también con la enmienda ya certificada: 219
# pruebas que no corrían sin que nada lo dijera. Certificada la Enmienda 4 (2026-12-20) corren en cualquier
# corrida, con o sin el complemento de vista previa, y vuelven a saltarse solas en la certificación siguiente.
import pytest


# PHASE2_AMENDMENT_5: el porton va por MARCA y no por `skipif`, porque un `skipif` se evalua al importar el modulo y
# la vista previa de certificacion instala su parche despues: asi estas mediciones se saltaban tambien con la vista
# previa puesta. La garantia no cambia; la comprobacion vive en `conftest._lineage_gated_marker`.
pytestmark = pytest.mark.lineage_gated

import pytest

import test_gi_source_control_stages as st


# -- A. las seis etapas están separadas ------------------------------------------------------------------------
def test_a1_cada_etapa_responde_su_propia_pregunta():
    said = st.pathway("gi_bleed_57m")
    etapas = [row["stage"] for row in said["stages"]]
    assert set(etapas) == {1, 2, 3, 4, 5, 6}
    nombres = {row["stage"]: row["name"] for row in said["stages"]}
    assert nombres == {1: "clinical indication", 2: "request and coordination", 3: "resource availability",
                       4: "physiological condition", 5: "preparation and timing", 6: "outcome"}


def test_a2_la_indicacion_no_depende_de_la_condicion_del_paciente():
    """Lo que la regla heredada mezclaba: un paciente puede estar indicado y no ser seguro de sedar todavía."""
    assert st.indication("gi_bleed_57m").verdict == st.INDICATED
    mal = st.physiological_condition(minute=60, map_mmhg=50.0, consciousness_level=0, haemoglobin=6.0,
                                      blood_running_until=None, retries=0)
    assert mal.verdict == st.NOT_SAFE_YET            # no seguro, y sin embargo indicado
    assert st.indication("gi_bleed_57m").verdict == st.INDICATED


def test_a3_esperar_por_la_sala_no_es_esperar_por_el_paciente():
    sin_sala = st.pathway("gi_bleed_57m", suite_available=False)
    assert sin_sala["performed"] is False
    etapa3 = [row for row in sin_sala["stages"] if row["stage"] == 3]
    assert etapa3 and etapa3[0]["verdict"] == "NO_SUITE"
    assert not [row for row in sin_sala["stages"] if row["stage"] == 4], "ni se llegó a mirar al paciente"


def test_a4_sin_solicitud_no_hay_procedimiento_y_se_dice_asi():
    said = st.pathway("gi_bleed_57m", requested_at=None)
    assert said["performed"] is False
    assert [row for row in said["stages"] if row["stage"] == 2][0]["verdict"] == "NOT_REQUESTED"


# -- B. la condición fisiológica: compuesto, histéresis y salida ---------------------------------------------------
def test_b1_la_condicion_es_un_compuesto_y_no_un_umbral_de_hemoglobina():
    """Tres condiciones leídas juntas. Una hemoglobina de 6,0 con sangre corriendo es segura; una presión de 50 no
    lo es aunque la hemoglobina sobre."""
    con_sangre = st.physiological_condition(minute=30, map_mmhg=80.0, consciousness_level=0, haemoglobin=6.0,
                                            blood_running_until=60, retries=0)
    assert con_sangre.verdict == st.SAFE_TO_SEDATE
    mala_presion = st.physiological_condition(minute=30, map_mmhg=50.0, consciousness_level=0, haemoglobin=12.0,
                                              blood_running_until=None, retries=0)
    assert mala_presion.verdict == st.NOT_SAFE_YET and "perfusion" in mala_presion.measured["failing"]
    via_aerea = st.physiological_condition(minute=30, map_mmhg=80.0, consciousness_level=2, haemoglobin=12.0,
                                           blood_running_until=None, retries=0)
    assert via_aerea.verdict == st.NOT_SAFE_YET and "airway" in via_aerea.measured["failing"]


def test_b2_hay_histeresis_una_vez_que_el_paciente_fue_seguro():
    """Sin histéresis, cinco milímetros de mercurio devolvían al paciente a la cola. Con ella, no."""
    limite = st.CONDITION["map_release_mmhg"] + 0.5
    nuevo = st.physiological_condition(minute=60, map_mmhg=limite, consciousness_level=0, haemoglobin=8.0,
                                       blood_running_until=None, retries=0, already_safe=False)
    ya_seguro = st.physiological_condition(minute=60, map_mmhg=limite, consciousness_level=0, haemoglobin=8.0,
                                           blood_running_until=None, retries=0, already_safe=True)
    assert nuevo.verdict == st.NOT_SAFE_YET and ya_seguro.verdict == st.SAFE_TO_SEDATE


def test_b3_la_via_no_puede_trabarse_a_si_misma():
    """El defecto en una prueba: un paciente que no se reanima nunca. Con la regla heredada eso es un bucle sin
    salida; aquí la etapa 4 escala a protección de vía aérea y el procedimiento ocurre."""
    said = st.the_rule_cannot_lock_itself()
    assert said["escalated"] is True
    assert said["escalated_at_retry"] == st.CONDITION["retries_before_escalating"]
    assert said["rows"][0]["verdict"] == st.NOT_SAFE_YET       # al principio espera, como debe
    assert "airway protection" in said["says"]


def test_b4_no_se_modifico_la_regla_heredada():
    said = st.the_legacy_rule_is_untouched()
    assert said["modified"] is False
    assert said["endoscopy_min_hemoglobin"] == 7.0 and said["endoscopy_min_sbp"] == 90


# -- C. los cuatro resultados del procedimiento -------------------------------------------------------------------
def test_c1_los_cuatro_resultados_existen_y_tres_no_necesitan_codigo_nuevo():
    """Lo que el núcleo ya expresaba: la hemostasia exitosa, la parcial y la fallida son TRES INSTANCIAS del mismo
    contribuidor con distinta fracción. Sólo el resangrado necesita una subclase de desarrollo."""
    import test_gi_integral_regeneration as regen
    base = next(c for c in regen.course("gi_bleed_57m", "untreated") if type(c).__name__ == "GIHaemorrhage")
    clases = {name: type(st.haemorrhage_for(base, name)).__name__ for name in st.OUTCOME_NAMES}
    assert clases[st.SUCCESSFUL] == clases[st.PARTIAL] == clases[st.FAILED] == "GIHaemorrhage"
    assert clases[st.REBLEEDING] == "StagedRebleeding"
    assert st.haemorrhage_for(base, st.PARTIAL).fraction_after_hemostasis == 0.40


def test_c2_un_resultado_que_no_existe_falla_cerrado():
    with pytest.raises(st.NotPartOfThisDesign):
        st.outcome("ALMOST_HAEMOSTASIS", 60)


def test_c3_el_control_del_sangrado_ordena_los_cuatro_resultados():
    """Volumen conservado contra la hemostasia fallida: 463,5 mL con la exitosa, 309,0 con la parcial, 101,25 con
    el resangrado y 0 con la fallida."""
    for case in ("gi_bleed_57m", "gi_bleed_72f"):
        preservado = {name: st.recovery_reading(case, name)["bleeding_control"]
                      ["volume_preserved_against_failed_control_ml"] for name in st.OUTCOME_NAMES}
        assert preservado[st.SUCCESSFUL] > preservado[st.PARTIAL] > preservado[st.REBLEEDING] > preservado[st.FAILED]
        assert preservado[st.FAILED] == 0.0
        assert preservado[st.SUCCESSFUL] == pytest.approx(463.5, abs=1.0)


def test_c4_la_presion_y_el_relleno_capilar_tambien_los_ordenan():
    said = {name: st.recovery_reading("gi_bleed_57m", name)["patient_recovery"] for name in st.OUTCOME_NAMES}
    pam = {name: row["map_at_the_procedure_and_horizon"][1] for name, row in said.items()}
    relleno = {name: row["crt_at_the_procedure_and_horizon"][1] for name, row in said.items()}
    assert pam[st.SUCCESSFUL] > pam[st.PARTIAL] > pam[st.REBLEEDING] > pam[st.FAILED]
    assert relleno[st.SUCCESSFUL] < relleno[st.PARTIAL] < relleno[st.REBLEEDING] < relleno[st.FAILED]


def test_c5_la_deuda_y_el_lactato_NO_los_distinguen_y_se_dice_por_que():
    """Hallazgo material, y es una limitación declarada, no un fallo: en un paciente ya reanimado la entrega queda
    por encima de la demanda en los cuatro desenlaces (1,6 a 1,9), así que la deuda se aclara a su propia constante
    y no distingue un control logrado de uno fallido. La presión y el relleno capilar sí."""
    said = {name: st.recovery_reading("gi_bleed_57m", name) for name in st.OUTCOME_NAMES}
    deudas = {row["patient_recovery"]["debt_60_min_after"] for row in said.values()}
    lactatos = {row["patient_recovery"]["lactate_60_min_after"] for row in said.values()}
    assert len(deudas) == 1 and len(lactatos) == 1, (deudas, lactatos)
    for row in said.values():
        assert row["bleeding_control"]["delivery_rel_60_min_after"] > 1.0


def test_c6_el_control_del_sangrado_y_la_recuperacion_se_leen_por_separado():
    """La distinción que el encargo pidió: el resultado del procedimiento cambia el sangrado; que el paciente se
    recupere es lo que la fisiología hace después, y vive en otro bloque de la lectura."""
    said = st.recovery_reading("gi_bleed_57m", st.SUCCESSFUL)
    assert set(said["bleeding_control"]) & set(said["patient_recovery"]) == set()
    assert "this is not recovery" in st.outcome(st.SUCCESSFUL, 60).measured["this_is_not_recovery"].lower() \
        or "whether the patient recovers" in st.outcome(st.SUCCESSFUL, 60).measured["this_is_not_recovery"]


def test_c7_nada_se_normaliza_a_mano():
    said = st.recovery_reading("gi_bleed_57m", st.SUCCESSFUL)
    assert "no vital sign is set by hand" in said["nothing_was_normalised"]
    # Y la recuperación se ve en los valores: la deuda baja desde su pico y el relleno mejora, sin fijar nada.
    recuperacion = said["patient_recovery"]
    assert recuperacion["debt_fell_below_the_peak"] is True
    assert recuperacion["crt_at_the_procedure_and_horizon"][1] < recuperacion["crt_at_the_procedure_and_horizon"][0]


# -- D. la evidencia --------------------------------------------------------------------------------------------
def test_d1_cada_regla_dice_su_evidencia_y_su_clase():
    publicadas = [name for name, row in st.EVIDENCE.items() if row["class"] == st.PUBLISHED]
    assert len(publicadas) >= 6
    for name, row in st.EVIDENCE.items():
        assert row["class"] in (st.PUBLISHED, st.MODELLED) and row["says"].strip() and row["source"].strip()
    # Y los números se declaran como decisión de modelado, no como evidencia.
    assert st.EVIDENCE["the_time_constants"]["class"] == st.MODELLED
    assert "not these numbers" in st.EVIDENCE["the_time_constants"]["says"]


def test_d2_la_ventana_de_12_horas_se_declara_y_no_se_finge():
    """La recomendación publicada es «no antes de 12 h»; un encuentro de desarrollo de 2 a 4 horas no puede
    cumplirla, y eso se dice en vez de fingirlo."""
    assert st.COORDINATION["earliest_minute"] == 12 * 60
    assert st.COORDINATION["earliest_minute_in_development"] == 0
    assert st.COORDINATION["latest_minute"] == 24 * 60


# -- W5: quién hizo qué ------------------------------------------------------------------------------------------
def test_w1_las_seis_etapas_declaran_su_actor_y_falla_cerrado_ante_otra():
    assert set(st.STAGE_ACTOR) == {1, 2, 3, 4, 5, 6}
    assert all(actor in st.ACTORS for actor, _why in st.STAGE_ACTOR.values())
    assert all(why.strip() for _actor, why in st.STAGE_ACTOR.values())
    assert st.actor_of(st.indication("gi_bleed_57m")) == st.THE_SIMULATOR
    assert st.actor_of(st.coordination(10, 10)) == st.THE_RESIDENT
    with pytest.raises(st.NotPartOfThisDesign):
        st.actor_of({"stage": 9})


def test_w2_la_proteccion_de_via_aerea_es_del_simulador_y_nunca_del_residente():
    """El punto exacto del encargo: una vía aérea protegida automáticamente no es evidencia de que el residente lo
    reconociera. La atribución es de la etapa 4, que es del simulador, y lleva su nombre de limitación."""
    # la escalada ocurre tras `retries_before_escalating` reintentos: es el paciente que no se reanima
    reading = st.physiological_condition(minute=30, map_mmhg=55.0, consciousness_level=2, haemoglobin=6.5,
                                         blood_running_until=None,
                                         retries=st.CONDITION["retries_before_escalating"], already_safe=False)
    assert reading.verdict == st.PROCEED_WITH_AIRWAY_PROTECTION
    assert st.actor_of(reading) == st.THE_SIMULATOR
    assert st.LIMITATION_NAMES[st.PROCEED_WITH_AIRWAY_PROTECTION] == \
        "AIRWAY_PROTECTED_BY_THE_SIMULATOR_NOT_BY_THE_RESIDENT"
    said = st.what_the_resident_did([reading])
    assert said["the_residents"] == []
    assert said["airway_was_protected_by_the_simulator"] is True
    assert said["and_that_is_not_evidence_the_resident_recognised_it"] is True
    assert "AIRWAY_PROTECTED_BY_THE_SIMULATOR_NOT_BY_THE_RESIDENT" in said["limitations"]
    assert "la hace el simulador" in said["never_read_as_the_residents"][0]["why_not_the_resident"]


def test_w3_de_la_via_completa_solo_la_solicitud_es_conducta_del_residente():
    """Sobre la bitácora real de un curso: lo que el residente hizo y lo que no, separado y con el porqué."""
    walk = st.pathway("gi_bleed_57m", requested_at=10, outcome_name=st.SUCCESSFUL)
    said = st.what_the_resident_did(walk["stages"])
    assert said["the_residents"], "pedir la interconsulta sí es del residente"
    assert {row["stage"] for row in said["the_residents"]} == {2}
    assert {row["actor"] for row in said["never_read_as_the_residents"]} <= {st.THE_SIMULATOR, st.ANOTHER_CLINICIAN}
    assert {row["stage"] for row in said["never_read_as_the_residents"]} >= {1, 3, 4}
    # y la disponibilidad de la sala y el equipo tampoco son suyas
    assert st.LIMITATION_NAMES["SUITE_AVAILABLE"] in st.limitations_of(walk["stages"])


def test_w4_el_vocabulario_de_limitacion_es_el_que_la_capa_curricular_lee():
    """Que el nombre no se quede en esta vía: `curricular_view` marca el paso como decidido por el simulador cuando
    el registro lleva una limitación, y éstos son los nombres que esta vía aporta."""
    import curricular_view as cv
    assert cv.UNREADABLE == "THE_SIMULATOR_DECIDED_THIS_STEP"
    import clinical_trace as ct
    paso = ct.read([{"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
                     "learner_input": "Consulta a gastroenterología",
                     "limitations": st.limitations_of([st.physiological_condition(
                         minute=30, map_mmhg=55.0, consciousness_level=2, haemoglobin=6.5, blood_running_until=None,
                         retries=st.CONDITION["retries_before_escalating"], already_safe=False)])}])["steps"][0]
    assert paso["limitations"]["value"] == ["AIRWAY_PROTECTED_BY_THE_SIMULATOR_NOT_BY_THE_RESIDENT"]
    marco = cv.Framework(id="W5_PROBE", label="sonda", specialty="emergency_medicine", note="n",
                         criteria=(cv.Criterion("X1", "acción", "¿qué se ordenó?", ("action.orders",)),))
    vista = cv.interpret(ct.read([{"trace_schema": "management_trace_v1", "decision_time_min": 0,
                                   "response_time_min": 5, "learner_input": "x",
                                   "limitations": ["AIRWAY_PROTECTED_BY_THE_SIMULATOR_NOT_BY_THE_RESIDENT"]}]), marco)
    assert vista["criteria"][0]["steps_where_the_simulator_decided"] == [1]
