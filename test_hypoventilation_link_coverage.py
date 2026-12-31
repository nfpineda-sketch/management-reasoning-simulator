"""La cobertura del enlace hipoventilación → oxigenación, medida sobre todas las corridas certificadas.

Por qué este arnés existe. `docs/PHASE4_PHYSIOLOGY_MECHANISM_CHOICES.md` §5 declara dos hallazgos materiales y deja la
regla de composición de la carga cerebral **sin elegir**, con el veredicto
`THE_DIRECTION_IS_DECIDABLE_BY_PHYSIOLOGY_AND_THE_RAMP_MAGNITUDE_IS_NOT`. El primero de esos hallazgos es que «la
extremidad convectiva está muda en las diez corridas», y ahí el documento se detiene: dice **que** está muda, no **por
qué**. Este arnés mide la causa, y resulta ser una sola, aguas arriba y ya implementada.

Lo que mide, todo sobre las corridas publicadas y **sin tocar `clinical_core/`**:

1. El enlace P2T-5 (`hypoventilation_link_active`, `ventilated_oxygenation`) está **implementado y apagado en todas**:
   `respiratory_quotient is None` en todos los perfiles. No es un mecanismo que falte: es uno que ninguna familia declara.
2. La consecuencia de que esté apagado, en las dos familias que **sí** llevan la mecánica común (`respiratory_mechanics`):
   el opioide baja su frecuencia respiratoria de 6 a 4,6 /min en una hora y su SpO2 **no se mueve**; el asma empeora su
   eficiencia mecánica de 0,418 a 0,378 y su SpO2 **tampoco**. La hipoventilación no llega a la oxigenación.
3. Lo que el enlace produce con el único valor que el registro congelado autoriza para sondas —`R = 0.8`,
   `SYNTHETIC_PHYSIOLOGIC_REFERENCE`, ningún valor clínico aprobado—: la dirección es correcta y monótona, y es exacta
   en el arribo.
4. **La causa de la mudez convectiva**: con el enlace declarado, la disponibilidad cerebral de `opioid_35m` baja de
   1,366 a 0,517, cruza el límite normal de la Enmienda 2 (0,75) y la extremidad convectiva llega a 0,932 en 13 minutos.
   Estaba muda por falta de **entrada**, no por falta de mecanismo.
5. Que con esa entrada la **regla de composición se separa**: `WORST_OF_BOTH` y `BOTH_REQUIRED` dan niveles observables
   distintos en los mismos minutos, que es justo la evidencia que §5 no tenía.

Lo que este arnés **no** hace, y queda a decisión docente: no elige `R`, no elige la fracción de transmisión, no declara
el enlace en ningún adaptador registrado, no toca el núcleo, los testigos, las concesiones ni ninguna autoridad, y no
resuelve las tres incoherencias que la sonda deja a la vista en el opioide (SpO2 de 25 % con pulso y consciencia 2, el
lactato que **baja** mientras la entrega cae a 0,305, y el relleno capilar casi quieto).
"""
from __future__ import annotations

import dataclasses

import pytest

import test_mechanism_matrix_analysis as mm
import test_physiology_decisions_analysis as pd
import test_core_cerebral_oxygen as cerebral
import test_core_cerebral_resolution as cr
from clinical_core import derived as dv, integration, systemic_consciousness as sc

#: El único valor de `R` que `clinical_core/oxygenation_link.py` autoriza, y sólo en sondas: «R = 0.8 only as a
#: SYNTHETIC_PHYSIOLOGIC_REFERENCE in probes; no clinical value is approved». No se elige nada aquí.
SONDA_R = 0.8
SONDA_R_ETIQUETA = "SYNTHETIC_PHYSIOLOGIC_REFERENCE"

#: Las dos familias migradas que declaran la mecánica respiratoria común, que es el prerrequisito del enlace.
CON_MECANICA = (("asthma", "asthma_49m"), ("asthma", "asthma_24f"),
                ("opioid", "opioid_35m"), ("opioid", "opioid_67f"))

HORIZONTE = 60


def _perfil_con_enlace(profile):
    """El mismo perfil con el enlace declarado. Una copia: el perfil publicado no se muta y el núcleo no se toca."""
    return dataclasses.replace(profile, respiratory_quotient=SONDA_R)


def _curso(family: str, case_id: str, *, enlace: bool):
    runner = mm._open(family, case_id)
    if runner is None:
        return None
    profile = _perfil_con_enlace(runner.profile) if enlace else runner.profile
    trajectory = integration.run(runner.anchors, runner.contributors(), HORIZONTE, profile)
    return runner, profile, trajectory


def estado_del_enlace() -> dict:
    """El enlace y sus dos prerrequisitos, corrida por corrida. Sólo lectura."""
    filas = {}
    for family, case_id in pd._runs():
        runner = mm._open(family, case_id)
        if runner is None:
            continue
        p = runner.profile
        filas[f"{family}/{case_id}"] = {
            "respiratory_mechanics": bool(p.respiratory_mechanics),
            "hypoventilation_link_active": bool(dv.hypoventilation_link_active(p)),
            "respiratory_quotient": p.respiratory_quotient,
            # El enlace declarado REHÚSA el drive hipoxémico (HYPOXEMIC_FEEDBACK_LOOP_DEFERRED): se mide que esa
            # incompatibilidad no bloquea nada hoy, porque el drive está apagado en todas.
            "hypoxaemic_drive": p.hypoxaemic_drive_mapping is not None}
    return filas


def curso_observable(family: str, case_id: str, *, enlace: bool, minutos=(0, 15, 30, 45, 60)) -> list:
    """El observable que el residente vería, en los minutos pedidos."""
    abierto = _curso(family, case_id, enlace=enlace)
    if abierto is None:
        return []
    runner, profile, trajectory = abierto
    filas = []
    for i in minutos:
        s = trajectory.states[i]
        r = dv.derive(s, runner.anchors, profile)
        filas.append({"minute": i, "spo2": round(float(r.spo2), 3),
                      "respiratory_rate": round(float(r.respiratory_rate), 2),
                      "mechanics_efficiency": round(float(s.aux.mechanics_efficiency), 6),
                      "lactate": round(float(r.lactate), 3), "map": round(float(r.map), 2),
                      "crt_s": round(float(r.crt_s), 2), "delivery_rel": round(float(r.delivery_rel), 4),
                      "consciousness_level": int(r.consciousness_level), "pulse_present": bool(r.pulse_present)})
    return filas


def extremidades(family: str, case_id: str, *, enlace: bool) -> dict:
    """Las dos extremidades de la carga cerebral y lo que cada regla publicada haría con ellas."""
    abierto = _curso(family, case_id, enlace=enlace)
    if abierto is None:
        return {}
    runner, profile, trajectory = abierto
    testigo = sc.WITNESSES["CENTER_REFERENCE"]
    disponibilidad, convectiva, ambas, separan = [], [], 0, []
    for s in trajectory.states:
        a = float(cerebral.cerebral_availability(s, runner.anchors, profile)["cerebral_availability"])
        disponibilidad.append(a)
        convectiva.append(float(sc.delivery_failure(a, testigo)))
        peor = cr.composed_burden(s, runner.anchors, profile, rule=cerebral.WORST_OF_BOTH)
        ambos = cr.composed_burden(s, runner.anchors, profile, rule=cerebral.BOTH_REQUIRED)
        if peor["parts"][cerebral.CONVECTIVE] > 0.0 and peor["parts"][cerebral.DIFFUSIVE] > 0.0:
            ambas += 1
        if peor["level"] != ambos["level"]:
            separan.append({"minute": int(s.minute), "worst_of_both": peor["level"],
                            "both_required": ambos["level"]})
    return {"availability_min": round(min(disponibilidad), 6),
            "availability_max": round(max(disponibilidad), 6),
            "delivery_normal": float(testigo.delivery_normal),
            "convective_max": round(max(convectiva), 6),
            "minutes_with_convective_above_zero": sum(1 for c in convectiva if c > 0.0),
            "minutes_with_both_limbs_nonzero": ambas,
            "minutes_where_the_two_rules_differ": tuple(separan)}


# == 1 · el enlace está implementado y apagado en todas ===============================================================

def test_el_enlace_esta_apagado_en_todas_las_corridas_certificadas():
    """`TD-1650`: el pin eran **diez** corridas y hoy el censo da **quince**. No cambió el enlace: el adaptador de ACS
    pasó de un caso a seis en `1e74fed4` (2026-12-29) y `_runs()` creció con él, así que el número envejeció un día
    después de que este arnés naciera (`2fc75cf4`, 2026-12-28).

    Lo que la guarda protege **no** es el número: es que la medición cubra el censo ENTERO y no un subconjunto, porque
    «el enlace está apagado en todas» no dice nada si sólo se miraron unas cuantas. Por eso se compara el CONJUNTO
    contra `_runs()` —una corrida que no abriera se caería de `filas` y aquí se vería— y además se publica el conteo de
    hoy, con la misma convención que ya usa `test_physiology_common_mechanisms` (`== len(list(pd._runs())) == 15`
    `# antes 10`): el número se mueve cuando el censo se mueve, nunca solo.
    """
    filas = estado_del_enlace()
    esperadas = {f"{family}/{case_id}" for family, case_id in pd._runs()}
    assert set(filas) == esperadas, f"la medición no cubre el censo: faltan {sorted(esperadas - set(filas))}"
    assert len(filas) == len(list(pd._runs())) == 15, \
        f"se esperaban las corridas publicadas, llegaron {len(filas)}"      # antes 10
    encendidas = [k for k, v in filas.items() if v["hypoventilation_link_active"]]
    assert encendidas == [], f"alguna corrida declara el enlace: {encendidas}"
    assert all(v["respiratory_quotient"] is None for v in filas.values())


def test_el_drive_hipoxemico_no_bloquea_el_enlace_hoy():
    # El registro congelado dice que un `respiratory_quotient` declarado REHÚSA el drive hipoxémico. Se mide que esa
    # incompatibilidad no es hoy un obstáculo: el drive está apagado en todas, así que el enlace se puede declarar.
    filas = estado_del_enlace()
    con_drive = [k for k, v in filas.items() if v["hypoxaemic_drive"]]
    assert con_drive == [], f"estas corridas tendrían el conflicto HYPOXEMIC_FEEDBACK_LOOP_DEFERRED: {con_drive}"


def test_solo_dos_familias_llevan_el_prerrequisito_de_la_mecanica():
    filas = estado_del_enlace()
    con_mecanica = sorted(k for k, v in filas.items() if v["respiratory_mechanics"])
    assert con_mecanica == sorted(f"{f}/{c}" for f, c in CON_MECANICA), con_mecanica


# == 2 · la consecuencia de que esté apagado ===========================================================================

def test_con_el_enlace_apagado_la_hipoventilacion_no_mueve_la_saturacion():
    """La medición que nombra el defecto: el motor empeora y el observable no se entera."""
    for family, case_id in CON_MECANICA:
        filas = curso_observable(family, case_id, enlace=False)
        saturaciones = {f["spo2"] for f in filas}
        assert len(saturaciones) == 1, f"{family}/{case_id}: la SpO2 se movió sin el enlace: {saturaciones}"
    # Y el motor SÍ se mueve, cada familia por su canal, así que la quietud no es que no pase nada.
    opioide = curso_observable("opioid", "opioid_35m", enlace=False)
    assert opioide[0]["respiratory_rate"] > opioide[-1]["respiratory_rate"] + 1.0, \
        "la sonda no mide nada: la depresión central del opioide no bajó la frecuencia respiratoria"
    asma = curso_observable("asthma", "asthma_49m", enlace=False)
    assert asma[0]["mechanics_efficiency"] > asma[-1]["mechanics_efficiency"], \
        "la sonda no mide nada: la obstrucción del asma no empeoró la eficiencia mecánica"


def test_el_lactato_baja_en_las_dos_familias_aunque_el_paciente_empeore():
    """Segundo residuo, declarado y no corregido: el único laboratorio que se mueve dice que el paciente mejora."""
    for family, case_id in CON_MECANICA:
        filas = curso_observable(family, case_id, enlace=False)
        assert filas[-1]["lactate"] < filas[0]["lactate"], f"{family}/{case_id}: el lactato no bajó"


# == 3 · lo que el enlace produce, con el valor de sonda autorizado ====================================================

def test_el_enlace_es_exacto_en_el_arribo():
    """dPaCO2 = 0 en el minuto 0, así que declararlo no cambia la llegada de nadie."""
    for family, case_id in CON_MECANICA:
        sin = curso_observable(family, case_id, enlace=False, minutos=(0,))
        con = curso_observable(family, case_id, enlace=True, minutos=(0,))
        assert sin[0]["spo2"] == con[0]["spo2"], f"{family}/{case_id}: el enlace movió el arribo"


def test_con_el_enlace_la_hipoventilacion_baja_la_saturacion_y_nunca_la_sube():
    for family, case_id in CON_MECANICA:
        filas = curso_observable(family, case_id, enlace=True, minutos=tuple(range(0, 61)))
        saturaciones = [f["spo2"] for f in filas]
        assert saturaciones[-1] < saturaciones[0], f"{family}/{case_id}: la SpO2 no bajó con el enlace"
        subidas = [i for i in range(1, len(saturaciones)) if saturaciones[i] > saturaciones[i - 1]]
        assert subidas == [], f"{family}/{case_id}: la SpO2 subió sin oxígeno, en los minutos {subidas}"


def test_la_magnitud_del_opioide_no_es_usable_tal_cual_y_se_declara():
    """Tercer residuo: la dirección es correcta y la magnitud deja un paciente que ningún clínico aceptaría.

    No se corrige aquí, porque elegir dónde parar es juicio clínico: puede ser `R`, puede ser la fracción de
    transmisión, puede ser el ritmo de profundización del módulo del opioide, y puede ser que falte una frontera de
    paro por hipoxemia. Se mide y se nombra.
    """
    filas = curso_observable("opioid", "opioid_35m", enlace=True, minutos=(60,))
    final = filas[0]
    assert final["spo2"] < 30.0, f"la sonda ya no reproduce la magnitud que se declara: {final['spo2']}"
    # Y las tres incoherencias que conviven con esa saturación, cada una medida:
    assert final["pulse_present"] is True
    assert final["consciousness_level"] == 2
    assert final["crt_s"] < 2.5
    assert final["delivery_rel"] < 0.35


# == 4 · la causa de la mudez convectiva ===============================================================================

def test_la_extremidad_convectiva_esta_muda_por_falta_de_entrada_no_de_mecanismo():
    """El hallazgo que `PHASE4_PHYSIOLOGY_MECHANISM_CHOICES.md` §5 dejó sin causa."""
    apagado = extremidades("opioid", "opioid_35m", enlace=False)
    encendido = extremidades("opioid", "opioid_35m", enlace=True)
    assert apagado["convective_max"] == 0.0
    assert apagado["minutes_with_convective_above_zero"] == 0
    assert apagado["availability_min"] > apagado["delivery_normal"], \
        "sin el enlace la disponibilidad ya cruzaba el límite: la causa sería otra"
    assert encendido["availability_min"] < encendido["delivery_normal"], \
        "con el enlace la disponibilidad no cruzó el límite: la causa sería otra"
    assert encendido["convective_max"] > 0.9
    assert encendido["minutes_with_convective_above_zero"] >= 10


def test_el_asma_compensa_y_su_extremidad_convectiva_sigue_muda_con_el_enlace():
    """Que la causa sea el enlace no vuelve convectivos a todos: en el asma el cerebro todavía compensa."""
    encendido = extremidades("asthma", "asthma_49m", enlace=True)
    assert encendido["convective_max"] == 0.0
    assert encendido["availability_min"] > encendido["delivery_normal"]


def test_el_limite_muerde_en_uno_de_los_dos_opioides():
    """`opioid_67f` se queda justo por encima del corte, y eso es parte del hallazgo, no un ruido."""
    encendido = extremidades("opioid", "opioid_67f", enlace=True)
    assert encendido["availability_min"] > encendido["delivery_normal"]
    assert encendido["availability_min"] < encendido["delivery_normal"] + 0.01
    assert encendido["convective_max"] == 0.0


# == 5 · con esa entrada, la regla de composición se separa ============================================================

def test_con_el_enlace_las_dos_reglas_publicadas_dan_niveles_distintos():
    """La evidencia que §5 no tenía: con las dos extremidades vivas, elegir la regla cambia lo que se observa."""
    apagado = extremidades("opioid", "opioid_35m", enlace=False)
    encendido = extremidades("opioid", "opioid_35m", enlace=True)
    assert apagado["minutes_with_both_limbs_nonzero"] == 0, \
        "sin el enlace alguna corrida ya tenía las dos extremidades: §5 diría otra cosa"
    assert encendido["minutes_with_both_limbs_nonzero"] >= 10
    separan = encendido["minutes_where_the_two_rules_differ"]
    assert separan, "las dos reglas no se separan: la regla seguiría sin ser decidible por evidencia"
    niveles = {(f["worst_of_both"], f["both_required"]) for f in separan}
    assert any(w != b for w, b in niveles), niveles


def test_la_regla_sigue_sin_elegirse():
    """Medir que se puede decidir no es decidir. `CHOSEN_COMPOSITION_RULE` no se toca."""
    assert cr.CHOSEN_COMPOSITION_RULE is None
    assert cr.MOVES_ANY_CORE_THRESHOLD is False


# == 6 · nada de esto declara el enlace en ninguna parte ===============================================================

def test_la_sonda_no_declara_el_enlace_en_ningun_adaptador_registrado():
    """Después de todo lo anterior, el estado publicado es el mismo: ninguna copia se filtró a un perfil registrado."""
    filas = estado_del_enlace()
    assert [k for k, v in filas.items() if v["hypoventilation_link_active"]] == []


def test_el_valor_de_sonda_es_el_unico_que_el_registro_congelado_autoriza():
    from clinical_core import oxygenation_link as ol
    assert SONDA_R == ol.SYNTHETIC_R
    assert SONDA_R_ETIQUETA == ol.SYNTHETIC_R_LABEL
