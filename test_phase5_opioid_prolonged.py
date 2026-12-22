"""El control prolongado sin tratamiento y la resedación del opioide: cada cifra publicada se vuelve a calcular aquí.

QUÉ COMPRUEBAN estas pruebas, y en qué orden:

1. que el límite del minuto 20 es **de la sala** y por una razón concreta —el encuentro llega a un estado terminal—,
   medido con la misma función que ya publica el alcance de una familia y no con una afirmación;
2. que el **control prolongado existe en el núcleo**: los tres brazos llegan al minuto 120 y ninguno se detiene solo;
3. que la **resedación** se compone con escritores certificados y **sin una sola magnitud nueva**;
4. que el desvanecimiento de la reversión **se mide contra dos controles** y no contra una impresión;
5. que **ninguna orden** alcanza la resedación hoy, y que eso es un hueco de mapeo y no de fisiología;
6. que este ciclo no tocó nada: ni el adaptador registrado, ni la lista de familias vivas, ni el perfil comprometido.

POR QUÉ PIDEN LA VISTA PREVIA. El portón de linaje retiene la capa de sombra mientras la Enmienda 5 esté `CANDIDATE`.
Se importa de `test_lineage_gate`, que lo evalúa **en la corrida**.
"""
from __future__ import annotations

import pytest

import phase5_families as p5
import runtime_shadow as rs
import runtime_shadow_families as fam
from clinical_core import opioid_migration as om
from phase5_families import opioid_prolonged as op
from test_lineage_gate import lineage_gate  # noqa: F401

CASES = ("opioid_35m", "opioid_67f")


# -- 1 · el límite del minuto 20 es de la SALA, y por una razón concreta --------------------------------------------

@pytest.mark.parametrize("case_id", CASES)
def test_p5_01_la_sala_se_detiene_en_el_minuto_20_porque_el_encuentro_llega_a_un_estado_terminal(case_id):
    import test_next_family_analysis as nfa
    measured = nfa.waiting_ends_because(case_id)
    assert measured["scope_asked_minute"] == 60
    assert measured["scope_reached_minute"] == op.ROOM_SCOPE_EXPECTED == 20
    assert measured["the_scope_is_shorter_than_asked"] is True
    # La causa, no una preferencia: el encuentro deja de ejecutar porque el paciente llega a un estado terminal.
    assert measured["fates_of_those_turns"] == ["TERMINAL_NOT_EXECUTABLE"]
    assert "resuscitation_not_modelled" in measured["limitations_the_encounter_named"]
    assert measured["turns_the_encounter_did_not_execute"] == 8


# -- 2 · el control prolongado existe en el NÚCLEO ------------------------------------------------------------------

@pytest.mark.parametrize("case_id", CASES)
def test_p5_02_los_tres_brazos_llegan_al_minuto_120_y_ninguno_se_detiene_solo(case_id):
    found = op.fade(case_id)
    assert found["minutes"] == op.PROLONGED_MINUTES == om.LONG_COURSE_MINUTES == 120
    assert found["every_arm_reached_the_asked_minute"] is True
    assert found["the_control_exists_in_the_core"] is True


@pytest.mark.parametrize("case_id", CASES)
def test_p5_03_el_control_sin_tratar_sigue_cayendo_todo_el_curso_y_nunca_mejora_solo(case_id):
    rows = op.course(case_id, "untreated")["rows"]
    values = [row["availability"] for row in rows]
    assert all(later <= earlier + 1e-12 for earlier, later in zip(values, values[1:]))
    assert values[-1] < values[op.ROOM_SCOPE_EXPECTED]


def test_p5_04_cada_lectura_declara_que_pasar_del_minuto_de_la_sala_no_significa_sobrevivir():
    found = op.course("opioid_35m", "untreated")
    assert found["beyond_the_room"] is op.BEYOND_THE_ROOM
    assert "NEVER means the patient survived" in op.BEYOND_THE_ROOM
    assert op.fade("opioid_35m")["beyond_the_room"] is op.BEYOND_THE_ROOM


# -- 3 · la resedación, sin una sola magnitud nueva -------------------------------------------------------------------

def test_p5_05_la_resedacion_se_compone_con_escritores_certificados_del_nucleo():
    from clinical_core.modules.opioid import NaloxoneReversal, OpioidCentralDepression
    writers = op.writers("resedation")
    assert [type(item).__name__ for item in writers] == ["OpioidCentralDepression", "NaloxoneReversal",
                                                         "OpioidCentralDepression"]
    assert all(isinstance(item, (OpioidCentralDepression, NaloxoneReversal)) for item in writers)
    # Dos escritores de la MISMA clase: el núcleo exige fuentes distintas y por eso la resedación se nombra.
    assert len({item.source.key for item in writers}) == 3


def test_p5_06_ninguna_constante_de_los_brazos_es_de_este_modulo():
    r, n = om.RECURRENCE, om.NALOXONE
    deep, nalox, resed = op.writers("resedation")
    assert (deep.stop_minute, nalox.start_minute, nalox.stop_minute) == (r["naloxone_to"], r["naloxone_from"],
                                                                         r["naloxone_to"])
    assert (resed.start_minute, resed.deepening_per_min) == (r["deepening_from"], r["deepening_per_min"])
    assert nalox.recovery_per_min == n["recovery_per_min"]
    assert op.writers("untreated")[0].deepening_per_min == om.DEEPENING_PER_MIN
    assert op.writers("sustained_reversal")[1].start_minute == n["from_minute"]
    for arm in op.ARMS:
        assert any("clinical_core.opioid_migration" in line for line in op.ARM_PROVENANCE[arm])
        assert any("SYNTHETIC_ONLY" in line for line in op.ARM_PROVENANCE[arm])


def test_p5_07_un_brazo_que_no_existe_se_rechaza_por_nombre():
    with pytest.raises(op.ArmRefused):
        op.writers("deep_sedation")
    with pytest.raises(op.ArmRefused):
        op.profile("MIDDLE")


# -- 4 · el desvanecimiento, medido contra DOS controles ---------------------------------------------------------------

@pytest.mark.parametrize("case_id", CASES)
@pytest.mark.parametrize("witness", [None, "LOW", "CENTER_REFERENCE", "HIGH"])
def test_p5_08_la_resedacion_se_separa_de_la_reversion_sostenida_justo_cuando_el_antagonista_se_detiene(case_id,
                                                                                                        witness):
    found = op.fade(case_id, witness=witness)
    assert found["separates_from_the_sustained_reversal_at"] == found["the_antagonist_stops_at"] == 40


@pytest.mark.parametrize("case_id,rejoins,below_from", [("opioid_35m", 109, 112), ("opioid_67f", 92, 94)])
def test_p5_09_la_resedacion_vuelve_al_control_sin_tratar_y_luego_queda_por_debajo(case_id, rejoins, below_from):
    found = op.fade(case_id)
    assert found["rejoins_the_untreated_control_within_tolerance_at"] == rejoins
    assert found["first_minute_below_the_untreated_control"] == below_from
    assert found["minutes_below_the_untreated_control"] > 0
    # Y por qué: la tasa de la recurrencia declarada es CUATRO veces la del ahondamiento inicial.
    assert om.RECURRENCE["deepening_per_min"] == pytest.approx(4 * om.DEEPENING_PER_MIN)
    assert found["final"]["resedation"] < found["final"]["untreated"]
    assert found["final"]["sustained_reversal"] > found["final"]["untreated"]


@pytest.mark.parametrize("case_id", CASES)
def test_p5_10_el_desvanecimiento_no_es_medible_dentro_del_alcance_de_la_sala(case_id):
    """La medición que cierra `TD-302` por un lado y la deja abierta por el otro, con el número."""
    found = op.fade(case_id)
    assert found["separates_from_the_sustained_reversal_at"] > op.ROOM_SCOPE_EXPECTED
    assert found["rejoins_the_untreated_control_within_tolerance_at"] > op.ROOM_SCOPE_EXPECTED


# -- 5 · ninguna orden alcanza la resedación ----------------------------------------------------------------------------

def test_p5_11_ninguna_orden_detiene_la_reversion_y_eso_es_un_hueco_de_MAPEO():
    found = op.reachable_from_an_order()
    assert found["an_order_that_stops_the_reversal"] is None
    assert found["adapter"] == "opioid/P3-141L"
    assert found["not_read_by_the_mapping"]["naloxone"] == ["dose_mg", "route"]
    assert "naloxone_infusion" in found["declared_gaps"]
    assert "MAPPING gap, not a physiology gap" in found["says"]
    assert "naloxone_infusion" not in found["mapped"]


# -- 6 · nada se tocó ------------------------------------------------------------------------------------------------

def test_p5_12_el_adaptador_registrado_y_la_lista_de_familias_vivas_no_cambiaron():
    assert rs.LIVE_FAMILIES == ("gi_bleed", "opioid")
    assert sorted(fam.ADAPTERS) == ["acs", "asthma", "gi_bleed", "opioid", "pulmonary_edema", "pulmonary_embolism"]
    assert fam.ADAPTERS["opioid"].version == "opioid/P3-141L"
    assert p5.REGISTERS_ANY_ADAPTER is False and p5.EDITS_THE_CORE is False


def test_p5_13_el_perfil_comprometido_de_la_familia_no_se_movio():
    committed = om.profile()
    assert op.profile(None) == committed
    assert getattr(committed, fam.TRANSMISSION_FIELD) is None and committed.respiratory_quotient is None
    witnessed = op.profile("CENTER_REFERENCE")
    assert getattr(witnessed, fam.TRANSMISSION_FIELD) == fam.TRANSMISSION_WITNESSES["CENTER_REFERENCE"]
    assert om.profile() == committed          # la copia no tocó el original


def test_p5_14_dos_corridas_del_mismo_brazo_dan_lo_mismo():
    assert op.course("opioid_67f", "resedation") == op.course("opioid_67f", "resedation")
    assert op.fade("opioid_35m") == op.fade("opioid_35m")
