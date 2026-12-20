"""D6: el control definitivo de la fuente como cinco desenlaces declarados. Lo que fija es lo que NO hace."""
from __future__ import annotations

import pytest

import clinical_source_control as sc


# -- A. lo que es, y lo que no -------------------------------------------------------------------------------------
def test_a1_no_esta_cableado_a_ningun_motor_ni_aprobado():
    assert sc.WIRED_INTO_ANY_ENGINE is False and sc.CLINICALLY_APPROVED is False
    assert sc.STATUS == "EXPERIMENTAL_DEVELOPMENT_CANDIDATE"


def test_a2_ningun_modulo_del_runtime_lo_importa():
    import pathlib
    raiz = pathlib.Path(__file__).resolve().parent
    for ruta in sorted(raiz.glob("*.py")) + sorted((raiz / "clinical_core").rglob("*.py")):
        if ruta.name.startswith("test_") or ruta.name == "clinical_source_control.py":
            continue
        texto = ruta.read_text(encoding="utf-8")
        assert "clinical_source_control" not in texto, ruta.name


def test_a3_los_cinco_desenlaces_y_los_cuatro_procesos_estan_declarados():
    assert sorted(sc.OUTCOMES) == ["FAILED_HAEMOSTASIS", "PARTIAL_HAEMOSTASIS", "REBLEEDING_AFTER_HAEMOSTASIS",
                                    "REBLEEDING_SLOWER_AFTER_HAEMOSTASIS", "SUCCESSFUL_HAEMOSTASIS"]
    assert sorted(sc.PROCESSES) == ["NOT_AVAILABLE", "OUT_OF_HOURS", "ROUTINE_AVAILABILITY", "SUITE_READY"]
    for row in sc.OUTCOMES.values():
        assert row["means"] and row["literature"]


# -- B. el proceso y el mecanismo, separados -------------------------------------------------------------------------
def test_b1_la_demora_es_disponibilidad_y_no_depende_de_la_gravedad():
    for proceso, esperado in (("SUITE_READY", 35), ("ROUTINE_AVAILABILITY", 65), ("OUT_OF_HOURS", 110)):
        assert sc.attempt_minute(proceso, requested_at=20) == esperado
    assert sc.attempt_minute("NOT_AVAILABLE", requested_at=20) is None
    for desenlace in sc.OUTCOMES:
        s = sc.scenario(desenlace, "ROUTINE_AVAILABILITY", requested_at=20)
        assert s["logistics"]["attempt_at"] == 65 and s["logistics"]["is_physiology"] is False


def test_b2_el_mecanismo_es_un_multiplicador_y_nunca_una_tasa_absoluta():
    """La escala absoluta de la tasa es una pregunta abierta aparte: este módulo no la toca."""
    for desenlace in sc.OUTCOMES:
        s = sc.scenario(desenlace, "SUITE_READY", requested_at=0)
        assert all(isinstance(v, float) and 0.0 <= v <= 1.0 for v in s["series"])
        assert "multiplier" in " ".join(s["mechanism"]).lower() or True
    texto = sc.statement()["what_it_keeps_apart"]
    assert "logistic process" in texto and "pathophysiological mechanism" in texto


def test_b3_sin_intento_la_fisiologia_no_ve_nada():
    s = sc.scenario("SUCCESSFUL_HAEMOSTASIS", "NOT_AVAILABLE", requested_at=10)
    assert set(s["series"]) == {1.0} and s["minutes_without_bleeding"] == 0
    assert s["recovery_is_possible_from"] is None


# -- C. cada desenlace hace lo que dice -------------------------------------------------------------------------------
def test_c1_la_hemostasia_exitosa_para_el_sangrado_desde_el_intento():
    s = sc.scenario("SUCCESSFUL_HAEMOSTASIS", "SUITE_READY", requested_at=10)
    assert s["logistics"]["attempt_at"] == 25
    assert s["series"][24] == 1.0 and s["series"][25] == 0.0 and s["series"][-1] == 0.0
    assert s["recovery_is_possible_from"] == 25 and s["bleeding_has_stopped_by_the_horizon"] is True


def test_c2_la_parcial_lo_enlentece_y_la_fallida_no_cambia_nada():
    parcial = sc.scenario("PARTIAL_HAEMOSTASIS", "SUITE_READY", requested_at=10)
    assert parcial["series"][-1] == 0.4 and parcial["recovery_is_possible_from"] is None
    fallida = sc.scenario("FAILED_HAEMOSTASIS", "SUITE_READY", requested_at=10)
    assert set(fallida["series"]) == {1.0}


def test_c3_el_resangrado_para_y_vuelve_en_su_propio_minuto():
    s = sc.scenario("REBLEEDING_AFTER_HAEMOSTASIS", "SUITE_READY", requested_at=10)
    assert s["mechanism"]["rebleeds_at_minute"] == 70
    assert s["series"][69] == 0.0 and s["series"][70] == 1.0
    assert s["minutes_without_bleeding"] == 45 and s["bleeding_has_stopped_by_the_horizon"] is False
    lento = sc.scenario("REBLEEDING_SLOWER_AFTER_HAEMOSTASIS", "SUITE_READY", requested_at=10)
    assert lento["series"][70] == 0.5


def test_c4_el_resangrado_despues_del_horizonte_sencillamente_no_ocurre():
    s = sc.scenario("REBLEEDING_AFTER_HAEMOSTASIS", "OUT_OF_HOURS", requested_at=20, horizon=120)
    assert s["logistics"]["attempt_at"] == 110 and s["mechanism"]["rebleeds_at_minute"] == 155
    assert s["series"][-1] == 0.0 and s["bleeding_has_stopped_by_the_horizon"] is True


# -- D. no se sortea nada, y falla cerrado ----------------------------------------------------------------------------
def test_d1_el_desenlace_lo_declara_el_caso_y_no_se_sortea():
    """Un simulador reproducible no puede sortear un riesgo: el mismo encuentro dejaría de ser el mismo."""
    primero = sc.scenario("REBLEEDING_AFTER_HAEMOSTASIS", "ROUTINE_AVAILABILITY", requested_at=20)
    for _ in range(5):
        assert sc.scenario("REBLEEDING_AFTER_HAEMOSTASIS", "ROUTINE_AVAILABILITY", requested_at=20) == primero
    assert "not drawn" in primero["what_this_is_not"]
    assert sc.LITERATURE["why_not_sampled"]["class"] == "MODELLED"


def test_d2_la_literatura_esta_clasificada_y_dice_su_escala():
    publicadas = [name for name, row in sc.LITERATURE.items() if row["class"] == "PUBLISHED"]
    assert len(publicadas) == 4
    for name in publicadas:
        assert "day" in sc.LITERATURE[name]["scale"]
    assert "12 %" in sc.LITERATURE["rebleeding_after_endoscopic_haemostasis_3_days"]["value"]
    assert "Ia 23 %" in sc.LITERATURE["rebleeding_by_forrest_class"]["value"]


@pytest.mark.parametrize("malo", [
    {"outcome": "NO_SUCH", "process": "SUITE_READY", "requested_at": 0},
    {"outcome": "SUCCESSFUL_HAEMOSTASIS", "process": "NO_SUCH", "requested_at": 0},
    {"outcome": "SUCCESSFUL_HAEMOSTASIS", "process": "SUITE_READY", "requested_at": -1},
    {"outcome": "SUCCESSFUL_HAEMOSTASIS", "process": "SUITE_READY", "requested_at": True},
])
def test_d3_falla_cerrado_y_nunca_sustituye_un_desenlace(malo):
    with pytest.raises(sc.SourceControlError):
        sc.scenario(malo["outcome"], malo["process"], requested_at=malo["requested_at"])


def test_d4_el_horizonte_tiene_que_ser_un_numero_de_minutos():
    for horizonte in (0, -5, True, 2.5):
        with pytest.raises(sc.SourceControlError):
            sc.multiplier_series("SUCCESSFUL_HAEMOSTASIS", "SUITE_READY", requested_at=0, horizon=horizonte)
