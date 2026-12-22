"""C-D6: los cinco desenlaces del control definitivo salen de UNA forma, y el resangrado deja de ser terminal.

Lo que protege:
  * que los cinco desenlaces —exitoso, parcial, fallido, resangrado y **repetición**— salgan de un solo mecanismo,
    un calendario por minuto de la fracción residual, y no de dos formas distintas;
  * que unificar la forma **no haya cambiado la física** de los cuatro que ya estaban publicados: las series de
    sangre derramada son idénticas al mililitro;
  * que los cinco se ordenen como la clínica exige en el canal que el procedimiento cambia, sin ajustar nada;
  * que el resangrado y la repetición estén **declarados en el registro interno**, de modo que una fracción que
    vuelve a subir se pueda leer como un mecanismo y no deducir;
  * que la logística se resuelva **sin tocar un umbral** y que la regla heredada siga exactamente como estaba;
  * que la compuerta esté apagada por omisión y la frontera del piloto intacta, que es la protección que la
    advertencia material pide.

Lo que no protege: ninguna constante está calibrada. Las tasas de resangrado son publicadas; el intervalo hasta la
repetición y el acoplamiento fracción → pérdida por minuto son decisiones de modelado declaradas.
"""
from __future__ import annotations

from test_lineage_gate import lineage_gate  # noqa: F401  (el portón del linaje, evaluado en la corrida)

import pytest

import test_gi_source_control_closure as cl
import test_gi_source_control_stages as stages

CASES = cl.CASES


# -- A. una sola forma para los cinco -----------------------------------------------------------------------------
def test_a1_los_cinco_desenlaces_salen_de_un_calendario():
    assert cl.OUTCOME_NAMES == tuple(stages.OUTCOME_NAMES) + (cl.REPEAT,)
    for name in cl.OUTCOME_NAMES:
        plan = cl.schedule_of(name)
        assert plan and plan[0][0] == 0
        assert [item[0] for item in plan] == sorted(item[0] for item in plan)
        for _, fraction in plan:
            assert 0.0 <= fraction <= 1.0


def test_a2_el_quinto_tiene_los_tres_tramos_que_la_guia_describe():
    """Hemostasia, resangrado y repetición: tres tramos, y el tercero vuelve a la fracción residual."""
    plan = cl.schedule_of(cl.REPEAT)
    assert len(plan) == 3
    assert plan[0][1] < 1.0 and plan[1][1] == 1.0 and plan[2][1] < 1.0
    assert plan[2][0] == plan[1][0] + cl.REPEAT_AFTER_REBLEEDING_MIN


def test_a3_un_desenlace_que_no_existe_falla_cerrado():
    with pytest.raises(stages.NotPartOfThisDesign):
        cl.schedule_of("SOMETHING_ELSE")
    with pytest.raises(stages.NotPartOfThisDesign):
        cl.series("gi_bleed_57m", "SOMETHING_ELSE")


def test_a4_la_evidencia_distingue_lo_publicado_de_lo_modelado():
    classes = {name: row["class"] for name, row in cl.EVIDENCE.items()}
    assert classes["repeat_endoscopy_is_the_answer_to_rebleeding"] == stages.PUBLISHED
    assert classes["the_delay_to_the_repeat"] == stages.MODELLED
    assert classes["the_coupling_of_a_fraction_to_a_rate"] == stages.MODELLED


# -- B. unificar la forma no cambió la física -----------------------------------------------------------------------
@pytest.mark.parametrize("case_id", CASES)
def test_b1_los_cuatro_heredados_dan_la_misma_perdida_al_mililitro(case_id):
    said = cl.equivalent_to_the_published_four(case_id)
    assert said["all_identical"] is True, said["per_outcome"]
    for name, row in said["per_outcome"].items():
        assert row["worst_difference_ml"] == 0.0, (name, row)


# -- C. el orden clínico de los cinco ----------------------------------------------------------------------------
@pytest.mark.parametrize("case_id", CASES)
def test_c1_los_cinco_se_ordenan_como_la_clinica_exige(case_id):
    said = cl.the_five_are_ordered(case_id)
    assert said["ordered_as_expected"] is True, said["blood_not_shed_ml"]
    assert said["the_repeat_recovers_what_the_rebleed_lost"] is True
    assert said["the_repeat_does_not_beat_an_uninterrupted_haemostasis"] is True


@pytest.mark.parametrize("case_id", CASES)
def test_c2_el_fallido_no_conserva_nada_y_el_exitoso_conserva_mas(case_id):
    rows = cl.the_five_are_ordered(case_id)["blood_not_shed_ml"]
    assert rows[cl.FAILED] == 0.0
    assert rows[cl.SUCCESSFUL] > rows[cl.PARTIAL] > 0.0


# -- D. el resangrado deja de ser un callejón sin salida -------------------------------------------------------------
@pytest.mark.parametrize("case_id", CASES)
def test_d1_el_resangrado_no_se_recupera_solo_y_la_repeticion_si(case_id):
    said = cl.rebleeding_is_not_a_dead_end(case_id)
    assert said["rebleeding"]["recovers"] is False
    assert said["rebleeding"]["fraction_at_the_horizon"] == 1.0
    assert said["repeat"]["recovers"] is True
    assert said["repeat"]["declared_at_minute"] is not None


@pytest.mark.parametrize("case_id", CASES)
def test_d2_el_resangrado_y_la_repeticion_estan_declarados_en_el_registro(case_id):
    """Una fracción que vuelve a subir se lee como un mecanismo declarado, no se deduce de la serie."""
    rows = cl.series(case_id, cl.REPEAT)["minutes"]
    last = rows[-1]
    assert last["scheduled_outcome"] == cl.REPEAT           # el desenlace viaja en el registro de la enfermedad
    assert last["rebleeding_from_minute"] is not None
    assert last["repeat_haemostasis_at_minute"] > last["rebleeding_from_minute"]
    for row in rows:
        if row["controlled_at"] is not None:
            assert row["controlled_at"] <= row["minute"]


@pytest.mark.parametrize("case_id", CASES)
def test_d3_la_fuente_controlada_no_queda_sin_controlar_en_el_registro(case_id):
    """El invariante heredado sigue en pie: `controlled_at` no vuelve a ser nulo, ni siquiera al resangrar."""
    for name in (cl.REBLEEDING, cl.REPEAT):
        rows = cl.series(case_id, name)["minutes"]
        seen = None
        for row in rows:
            if row["controlled_at"] is not None:
                seen = row["controlled_at"]
            elif seen is not None:
                pytest.fail(f"{name}: controlled_at volvió a ser nulo en el minuto {row['minute']}")


# -- E. la recuperación, leída aparte del control ----------------------------------------------------------------
@pytest.mark.parametrize("case_id", CASES)
def test_e1_el_control_y_la_recuperacion_son_dos_lecturas(case_id):
    said = cl.reading(case_id, cl.SUCCESSFUL)
    assert set(said["bleeding_control"]) >= {"shed_ml_at_the_horizon", "blood_not_shed_ml"}
    assert set(said["patient_recovery"]) >= {"debt_at_the_horizon", "lactate_at_the_horizon", "map_at_the_horizon"}
    assert "no vital sign is set by hand" in said["nothing_was_normalised"]


@pytest.mark.parametrize("case_id", CASES)
def test_e2_la_presion_distingue_el_control_conseguido_del_fallido(case_id):
    """La presión y el relleno son los canales que sí separan los desenlaces; la deuda ya no, y eso está declarado."""
    good = cl.reading(case_id, cl.SUCCESSFUL)["patient_recovery"]
    bad = cl.reading(case_id, cl.FAILED)["patient_recovery"]
    assert good["map_at_the_horizon"] > bad["map_at_the_horizon"]
    assert good["crt_at_the_horizon"] <= bad["crt_at_the_horizon"]


# -- F. la logística, sin tocar un umbral --------------------------------------------------------------------------
def test_f1_la_regla_heredada_se_traba_sola_y_no_se_modifica():
    said = cl.logistics_comparison()
    assert said["legacy_rule"]["modified"] is False
    assert said["legacy_attempt"]["gi_bleed_72f"]["happened"] is False
    assert said["legacy_attempt"]["gi_bleed_72f"]["circular_when_it_fails"] is True
    assert said["legacy_attempt"]["gi_bleed_57m"]["happened"] is True


def test_f2_la_via_de_etapas_realiza_el_procedimiento_en_los_dos_pacientes():
    said = cl.logistics_comparison()
    for case_id in CASES:
        assert said["redesign"][case_id]["performed"] is True, (case_id, said["redesign"][case_id])
    assert said["escalation"]["escalated"] is True
    assert said["escalation"]["escalated_at_retry"] is not None
    assert "structure, not a number" in said["not_a_threshold_change"]


def test_f3_lo_que_sigue_abierto_se_dice():
    assert "not wired" in cl.logistics_comparison()["what_is_still_open"]


# -- G. la compuerta y la frontera viva -----------------------------------------------------------------------------
def test_g1_la_compuerta_esta_apagada_por_omision_y_falla_cerrada(monkeypatch):
    assert cl.gate_is_on() is False
    for value in ("", "off", "1", "true", "ON ", "yes"):
        monkeypatch.setenv(cl.GATE, value)
        assert cl.gate_is_on() is (value.strip().lower() == "on"), value


def test_g2_la_frontera_del_piloto_sigue_intacta():
    said = cl.the_live_frontier_is_untouched()
    assert said["gate_is_off_by_default"] is True
    assert said["pilot_still_ends_at_the_frontier"] is True
    assert said["read_by_any_registered_adapter"] is False
    assert said["modifies_the_legacy_rule"] is False


def test_g3_ninguna_pantalla_importa_el_estudio():
    """La misma garantía que el resto de los estudios de este ciclo: nada registrado lo lee."""
    import pathlib
    import re
    pattern = re.compile(r"^\s*import\s+test_gi_source_control_closure|from\s+test_gi_source_control_closure",
                         re.MULTILINE)
    offenders = [path.name for path in pathlib.Path(".").glob("*.py")
                 if not path.name.startswith("test_") and pattern.search(path.read_text(encoding="utf-8"))]
    assert offenders == [], offenders
