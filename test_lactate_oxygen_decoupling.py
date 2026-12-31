"""El desacople entre el lactato y la entrega de oxígeno, y la frontera de hipoxemia extrema. Medido.

`TD-513` dejó dos residuos declarados y no corregidos: que en las cuatro corridas respiratorias el lactato **baja**
mientras el paciente empeora, y que con el enlace de hipoventilación declarado el opioide llega a SpO2 25 % **con pulso,
consciencia 2 y relleno capilar casi quieto**. Este arnés los estudia como pide el encargo —candidatos comparables,
sensibilidad, trayectorias y evidencia— y **no elige ninguna magnitud**.

Lo que resulta, y son tres cosas distintas que la palabra «desacople» confundía en una:

1. **No falta ningún enlace.** El lactato SÍ lee la entrega, por la deuda: producción = `debt_to_lactate_gain × D`, y `D`
   acumula mientras hay déficit. La cadena existe entera.
2. **La reserva de extracción absorbe la caída, y eso es correcto.** `deficit = max(0, demanda − reserva × entrega)` con
   reserva 2,5 y demanda 1,0, así que **no hay déficit hasta que la entrega baja de 0,4000**. El opioide pasa de 1,00 a
   0,57 sin un gramo de deuda. Es exactamente lo que `F-1`/`F-2` decidieron: usar una reserva compensatoria no es
   deterioro.
3. **Lo que de verdad hace bajar el lactato es una convención de autoría, no la fisiología.** Ocho de las diez corridas
   declaran su lactato de llegada como **exceso que aclara** (`arrival_lactate_excess > 0`, con basal 1,00) y las dos de
   hemorragia digestiva lo declaran como **basal** (exceso 0). En las ocho, el exceso declarado cae con τ = 120 min, es
   decir ~0,0133 mmol/L por minuto, mientras la producción máxima que la deuda puede generar es ~0,0029: **la caída es
   unas 4,5 veces más rápida que la subida**, así que el lactato baja la primera hora pase lo que pase.

Y la **frontera de hipoxemia extrema**: no existe. A los 90 minutos el opioide está en SpO2 21,1 % con ritmo sinusal,
**pulso presente** y consciencia 2. Nada lo detiene.

**Nada de esto se arregla aquí.** La convención del lactato de llegada es una contradicción entre dos familias migradas y
se **señala**, no se resuelve en silencio; la ganancia se mide por sensibilidad y **no se elige**; y una frontera de paro
es fisiología nueva. Sin tocar `clinical_core/`, sin parámetro elegido y sin autoridad.
"""
from __future__ import annotations

import dataclasses

import pytest

import test_mechanism_matrix_analysis as mm
import test_physiology_decisions_analysis as pd
from clinical_core import derived as dv, integration

SONDA_R = 0.8                       # el valor de sonda que el registro congelado autoriza (ver TD-513)
HORIZONTE = 60
HORIZONTE_LARGO = 90

CONVENCION_EXCESO = "ARRIVAL_LACTATE_DECLARED_AS_CLEARING_EXCESS"
CONVENCION_BASAL = "ARRIVAL_LACTATE_DECLARED_AS_THE_CLEARANCE_BASELINE"


def _perfil(runner):
    """El perfil publicado, con el enlace de sonda sólo donde la mecánica lo permite."""
    return (dataclasses.replace(runner.profile, respiratory_quotient=SONDA_R)
            if runner.profile.respiratory_mechanics else runner.profile)


def convencion_del_lactato() -> dict:
    """Cómo declara cada corrida su lactato de llegada. Sólo lectura de las anclas publicadas."""
    filas = {}
    for family, case_id in pd._runs():
        runner = mm._open(family, case_id)
        if runner is None:
            continue
        a = runner.anchors
        exceso = float(a.arrival_lactate_excess)
        filas[f"{family}/{case_id}"] = {
            "arrival_lactate": float(a.lactate),
            "declared_excess": exceso,
            "clearance_baseline": float(dv.lactate_baseline(a)),
            "convention": CONVENCION_EXCESO if exceso > 0.0 else CONVENCION_BASAL}
    return filas


def umbral_del_deficit(runner) -> dict:
    """Debajo de qué entrega aparece un déficit, y por tanto deuda y lactato."""
    p = _perfil(runner)
    demanda = float(runner.anchors.metabolic_demand_baseline)
    reserva = float(p.oxygen_extraction_reserve)
    umbral = demanda / reserva
    sondeos = {}
    for entrega in (1.0, 0.60, 0.45, 0.40, 0.39, 0.30, 0.20):
        sondeos[entrega] = round(float(dv.effective_oxygen_deficit(demanda, entrega, reserva)), 6)
    return {"demand": demanda, "reserve": reserva, "threshold_delivery": round(umbral, 6), "probes": sondeos}


def curso_del_lactato(family: str, case_id: str, *, excess: float | None = None, gain_factor: float = 1.0,
                      minutes: int = HORIZONTE) -> list:
    """La trayectoria del lactato y de la deuda bajo un candidato comparable. Copias: nada publicado se muta."""
    runner = mm._open(family, case_id)
    p = _perfil(runner)
    if gain_factor != 1.0:
        p = dataclasses.replace(p, debt_to_lactate_gain=p.debt_to_lactate_gain * gain_factor)
    a = runner.anchors if excess is None else dataclasses.replace(runner.anchors, arrival_lactate_excess=excess)
    t = integration.run(a, runner.contributors(), minutes, p)
    filas = []
    for s in t.states:
        r = dv.derive(s, a, p)
        filas.append({"minute": int(s.minute), "lactate": round(float(r.lactate), 4),
                      "debt": round(float(s.D), 6), "delivery_rel": round(float(r.delivery_rel), 4),
                      "spo2": round(float(r.spo2), 3), "pulse_present": bool(r.pulse_present),
                      "consciousness_level": int(r.consciousness_level), "rhythm": str(r.rhythm)})
    return filas


# == 1 · la cadena existe entera: el lactato SÍ lee la entrega ==========================================================

def test_el_lactato_lee_la_entrega_por_la_deuda_y_la_cadena_no_tiene_hueco():
    filas = curso_del_lactato("gi_bleed", "gi_bleed_57m")
    # La hemorragia digestiva es el control positivo: declara exceso 0, así que no hay caída que tape la producción.
    assert filas[0]["debt"] == 0.0
    assert filas[-1]["debt"] > 1.0, f"la deuda no acumuló: {filas[-1]['debt']}"
    assert filas[-1]["lactate"] > filas[0]["lactate"], (
        f"con deuda acumulada el lactato no subió: {filas[0]['lactate']} -> {filas[-1]['lactate']}")


def test_sin_deficit_no_hay_deuda_y_por_eso_no_hay_lactato():
    """El opioide pasa de entrega 1,00 a 0,57 con la deuda en CERO: la reserva lo absorbe."""
    filas = curso_del_lactato("opioid", "opioid_35m", excess=0.0)
    hasta_40 = [f for f in filas if f["minute"] <= 40]
    assert all(f["debt"] == 0.0 for f in hasta_40), "ya había deuda antes del umbral"
    assert hasta_40[-1]["delivery_rel"] < 0.60, f"la sonda no bajó la entrega: {hasta_40[-1]['delivery_rel']}"
    assert all(f["lactate"] == hasta_40[0]["lactate"] for f in hasta_40), "el lactato se movió sin deuda"


# == 2 · la reserva de extracción, y dónde muerde exactamente ===========================================================

def test_el_deficit_aparece_solo_bajo_demanda_dividida_por_la_reserva():
    medido = umbral_del_deficit(mm._open("opioid", "opioid_35m"))
    assert medido["reserve"] == 2.5 and medido["demand"] == 1.0
    assert medido["threshold_delivery"] == 0.4
    assert medido["probes"][0.40] == 0.0, "el umbral es estricto: justo en 0,40 no hay déficit"
    assert medido["probes"][0.39] > 0.0
    assert medido["probes"][0.20] == pytest.approx(0.5, abs=1e-9)


def test_la_reserva_es_la_misma_decision_de_F1_y_F2_y_no_un_defecto():
    """Usar reserva compensatoria no es deterioro: el déficit es sólo lo que queda SIN cubrir."""
    for entrega in (1.0, 0.8, 0.5, 0.4):
        assert dv.effective_oxygen_deficit(1.0, entrega, 2.5) == 0.0
    assert dv.effective_oxygen_deficit(1.0, 0.0, 2.5) == pytest.approx(1.0, abs=1e-9)


# == 3 · la convención de autoría, que es lo que de verdad hace bajar el lactato ========================================

def test_siete_de_quince_declaran_el_lactato_de_llegada_como_exceso_que_aclara():
    """*[`TD-1050`, 2026-12-31: antes se llamaba «ocho de diez» y fijaba 10 corridas, 8 con exceso y 2 con basal, y
    afirmaba que las dos de la convención basal eran **exactamente** las de hemorragia digestiva. Lo movió una
    reparación declarada y ajena, `TD-597` (`1e74fed4`, 2026-12-29): el adaptador de ACS declaraba **un** caso y le
    devolvía una referencia fija de la Fase 2 --cuya `sbp = 104` coincidía por azar con la de ese paciente--, y desde
    la reparación declara los **seis**, cada uno anclando con su propio arribo. Medido hoy: 15 corridas, **7** con
    exceso y **8** con basal, y las ocho de la convención basal son las dos de hemorragia digestiva **más las seis de
    ACS**, que con su propio arribo no declaran ningún exceso de lactato de llegada --la referencia fija sí lo
    traía--. Lo que esta prueba protege se comprueba igual y en el mismo sitio: la convención se LEE de las anclas
    publicadas (`arrival_lactate_excess`), no se inventa, y las dos de hemorragia digestiva siguen en la basal.
    **Decisión clínica pendiente, nombrada y no tomada aquí**: si los seis casos de ACS deben declarar un exceso de
    lactato de llegada. Declararlo exige elegir una magnitud por paciente, que esta línea no inventa.]*"""
    filas = convencion_del_lactato()
    assert len(filas) == 15
    exceso = sorted(k for k, v in filas.items() if v["convention"] == CONVENCION_EXCESO)
    basal = sorted(k for k, v in filas.items() if v["convention"] == CONVENCION_BASAL)
    assert len(exceso) == 7 and len(basal) == 8, (len(exceso), len(basal))
    # Las dos de hemorragia digestiva siguen en la convención basal, que es lo que la sección mide; las otras seis
    # son las de ACS, nombradas una por una para que un cambio futuro en ellas no pase inadvertido.
    assert [k for k in basal if k.startswith("gi_bleed/")] == ["gi_bleed/gi_bleed_57m", "gi_bleed/gi_bleed_72f"]
    assert [k for k in basal if not k.startswith("gi_bleed/")] == [
        "acs/acs_48m_wellens", "acs/acs_52m_de_winter", "acs/acs_54m_inferior",
        "acs/acs_61m_posterior", "acs/acs_66f_nonst", "acs/acs_70f_left_main"], basal
    # En las ocho el basal es el mismo 1,00: lo autorizado por encima de 1 se declara exceso. Se compara con
    # tolerancia porque el basal es una RESTA de dos flotantes autorizados y no un valor declarado.
    for k in exceso:
        assert filas[k]["clearance_baseline"] == pytest.approx(1.0, abs=1e-9), (k, filas[k])


def test_la_convencion_sola_decide_si_el_lactato_baja_o_no():
    """Candidato comparable: el MISMO paciente y la misma fisiología, cambiando sólo cómo se declara su llegada."""
    como_esta = curso_del_lactato("opioid", "opioid_35m")
    como_gi = curso_del_lactato("opioid", "opioid_35m", excess=0.0)
    assert como_esta[0]["lactate"] == como_gi[0]["lactate"], "los dos candidatos deben partir del mismo valor"
    assert como_esta[-1]["lactate"] < como_esta[0]["lactate"] - 0.5, "como está, el lactato debe caer"
    assert como_gi[-1]["lactate"] >= como_gi[0]["lactate"], "declarado basal, no debe caer"
    # Y la deuda es IDÉNTICA en los dos: la fisiología no cambió, sólo la lectura de la llegada.
    assert [f["debt"] for f in como_esta] == [f["debt"] for f in como_gi]


def test_la_caida_del_exceso_es_mas_rapida_que_la_produccion_maxima():
    """La razón numérica de que las ocho bajen pase lo que pase."""
    runner = mm._open("opioid", "opioid_35m")
    p = _perfil(runner)
    caida_por_minuto = float(runner.anchors.arrival_lactate_excess) / float(p.lactate_clearance_tau_min)
    deuda_final = curso_del_lactato("opioid", "opioid_35m")[-1]["debt"]
    produccion_maxima = float(p.debt_to_lactate_gain) * deuda_final
    assert caida_por_minuto > produccion_maxima * 4.0, (caida_por_minuto, produccion_maxima)


# == 4 · la sensibilidad de la ganancia, medida y NO elegida ===========================================================

def test_sensibilidad_de_la_ganancia_sobre_la_misma_trayectoria_de_deuda():
    """Qué subida daría cada múltiplo. Es un mapeo para que alguien decida, no una elección."""
    subidas = {}
    for factor in (1, 10, 100, 300, 1000):
        filas = curso_del_lactato("opioid", "opioid_35m", excess=0.0, gain_factor=factor)
        subidas[factor] = round(filas[-1]["lactate"] - filas[0]["lactate"], 3)
    # Monótona en el factor, y la trayectoria de deuda es la misma en los cinco.
    assert sorted(subidas) == [1, 10, 100, 300, 1000]
    assert all(subidas[a] < subidas[b] for a, b in zip([1, 10, 100, 300], [10, 100, 300, 1000]))
    # La magnitud del hallazgo: con la ganancia publicada la subida es invisible.
    assert subidas[1] < 0.01, subidas[1]
    # Y haría falta alrededor de 300x para que un clínico la viera.
    assert subidas[300] > 0.2 and subidas[1000] > 1.0, subidas


def test_la_ganancia_publicada_no_se_toca():
    for family, case_id in pd._runs():
        runner = mm._open(family, case_id)
        if runner is None:
            continue
        assert runner.profile.debt_to_lactate_gain > 0.0


# == 5 · la frontera de hipoxemia extrema: no existe ===================================================================

def test_nada_detiene_al_paciente_a_noventa_minutos():
    """La medición que nombra el hueco: SpO2 21 %, ritmo sinusal, pulso presente."""
    filas = curso_del_lactato("opioid", "opioid_35m", minutes=HORIZONTE_LARGO)
    final = filas[-1]
    assert final["minute"] == HORIZONTE_LARGO
    assert final["spo2"] < 25.0, f"la sonda ya no llega a hipoxemia extrema: {final['spo2']}"
    assert final["pulse_present"] is True, "algo ya detiene al paciente: la frontera existiría"
    assert "SINUS" in final["rhythm"]
    # Y la consciencia tampoco progresa: se queda donde estaba desde mucho antes.
    assert final["consciousness_level"] == 2


def test_la_saturacion_baja_de_forma_monotona_y_sin_piso():
    filas = curso_del_lactato("opioid", "opioid_35m", minutes=HORIZONTE_LARGO)
    saturaciones = [f["spo2"] for f in filas]
    assert saturaciones == sorted(saturaciones, reverse=True), "la SpO2 no es monótona"
    assert saturaciones[-1] > 0.0, "la saturación llegó a cero: habría una frontera implícita"
