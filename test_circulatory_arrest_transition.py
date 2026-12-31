"""La transicion hacia el paro circulatorio: que existe, que es alcanzable, y donde el nucleo rehusa.

El mandato del 2026-12-28 pide profundizar en «la transicion hacia el paro circulatorio». Este arnes **solo lee**:
declara la Enmienda 2 sobre **copias** del perfil, con los testigos que ya existen y estan ratificados solo para
desarrollo, y mide. No elige ninguna magnitud, no toca `clinical_core/` y no escribe ningun registro.

Lo que se encontro, y que corrige una lectura anterior:

1. **La ruta blanda SI es alcanzable.** `TD-468` registra que la regla del colapso esta apagada con 0 de 10 casos que
   la declaren, y en el horizonte de 60 minutos que usan las diez corridas la senal es **0 en las diez**. Pero la
   razon es el **tiempo**, no un mecanismo que falte: la hemorragia digestiva sin tratar abre su canal de entrega en
   el minuto **85**, el de perfusion en el **160**, entra en `IMPENDING` en el **190** y en `ESTABLISHED` en el
   **209**.

2. **La conjuncion es lo que lo retrasa, y es la regla que las personas docentes eligieron.** El colapso blando lee
   `min(fallo de perfusion, fallo de entrega)` (A2-FD-018): hace falta que los **dos** canales fallen a la vez, y el
   maximo --que dejaria que uno solo bastara-- es exactamente lo que se rechazo. Medido: los dos opioides llevan su
   canal de **entrega** al fallo total (1,0000) y su perfusion **nunca** falla, asi que no pueden colapsar por mucho
   que caiga su saturacion. La hemorragia es el unico caso que mueve las dos coordenadas.

3. **`ESTABLISHED` se alcanza y no tiene consecuencia.** El estado dura **140 minutos** con pulso presente y la
   presion cayendo de 29 a 0 mmHg, y no pasa nada: no hay transicion terminal, no hay paro.

4. **El nucleo rehusa, y lo rehusa bien.** En el minuto **349** la salida efectiva llega a cero con pulso presente y
   el nucleo **detiene la corrida** con `UnresolvedBoundary`, diciendo que el umbral y la permanencia estan por
   decidir, en vez de mostrar un pulso y una presion sin gasto. Es una frontera declarada, no un resultado callado.

5. **La ruta dura no tiene escritor.** En todo `clinical_core/` la unica linea que asigna `pulse_present=False` es el
   **lector** de `derived.py`: ningun contribuidor puede apagar el pulso.

Las dos corridas son identicas en cada coordenada relativa y difieren solo en la presion absoluta (88 contra 98 mmHg
al llegar): la presion es una sola fuente escalada por el arribo de cada paciente.
"""

import dataclasses

import pytest

import test_mechanism_matrix_analysis as mm
import test_physiology_decisions_analysis as pd
from clinical_core import derived as dv, integration, state as st, systemic_consciousness as sc

#: El valor de la sonda de hipoventilacion ya autorizado (P2T-5). No es una magnitud nueva.
SONDA_R = 0.8
#: El horizonte que usan las diez corridas publicadas.
HORIZONTE_DEL_ENCUENTRO = 60
#: El ultimo minuto que el nucleo acepta en la hemorragia sin tratar, medido por biseccion.
ULTIMO_MINUTO_ACEPTADO = 348
TESTIGOS = ("LOW", "CENTER_REFERENCE", "HIGH")
W = sc.WITNESSES["CENTER_REFERENCE"]


def _perfil(runner, witness="CENTER_REFERENCE"):
    p = dataclasses.replace(runner.profile, amendment_2=sc.WITNESSES[witness])
    if runner.profile.respiratory_mechanics:
        p = dataclasses.replace(p, respiratory_quotient=SONDA_R)
    return p


def _canales(state, anchors, profile):
    entrega, perfusion = sc._coordinates(state, anchors, profile)
    return (sc.perfusion_failure(perfusion, W), sc.delivery_failure(entrega, W), perfusion, entrega)


# == 1 · en el encuentro la senal es cero, y esa parte de TD-468 se confirma ===========================================

def test_en_los_60_minutos_del_encuentro_la_senal_del_colapso_es_cero_en_las_diez():
    for family, case_id in pd._runs():
        runner = mm._open(family, case_id)
        if runner is None:
            continue
        p = _perfil(runner)
        t = integration.run(runner.anchors, runner.contributors(), HORIZONTE_DEL_ENCUENTRO, p)
        senales = [sc.collapse_signal(*_canales(s, runner.anchors, p)[:2]) for s in t.states]
        assert max(senales) == 0.0, f"{family}/{case_id}: {max(senales)}"


def test_el_opioide_lleva_la_entrega_al_fallo_total_y_su_perfusion_nunca_falla():
    """Por que la saturacion sola no colapsa: la conjuncion exige las dos, y la presion del opioide no cae."""
    for case_id in ("opioid_35m", "opioid_67f"):
        runner = mm._open("opioid", case_id)
        p = _perfil(runner)
        t = integration.run(runner.anchors, runner.contributors(), HORIZONTE_DEL_ENCUENTRO, p)
        canales = [_canales(s, runner.anchors, p) for s in t.states]
        assert max(c[1] for c in canales) == pytest.approx(1.0), f"{case_id}: la entrega debe saturar"
        assert max(c[0] for c in canales) == 0.0, f"{case_id}: la perfusion no debe fallar"


def test_la_conjuncion_es_el_minimo_y_no_el_maximo():
    """A2-FD-018, la regla que las personas docentes eligieron: el maximo dejaria que un canal solo bastara."""
    assert sc.collapse_signal(0.0, 1.0) == 0.0
    assert sc.collapse_signal(1.0, 0.0) == 0.0
    assert sc.collapse_signal(0.6, 0.9) == pytest.approx(0.6)


# == 2 · pero SI es alcanzable: el tiempo, no el mecanismo =============================================================

def test_la_hemorragia_sin_tratar_si_llega_al_colapso_establecido():
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        runner = mm._open("gi_bleed", case_id)
        p = _perfil(runner)
        t = integration.run(runner.anchors, runner.contributors(), ULTIMO_MINUTO_ACEPTADO, p)
        estados = [sc.collapse_state(float(s.aux.collapse_burden), s.R.pulse_present, W)["state"]
                   for s in t.states]
        assert sc.ESTABLISHED in estados, case_id
        assert sc.IMPENDING in estados, f"{case_id}: debe pasar por IMPENDING, no saltar"
        assert estados.index(sc.IMPENDING) < estados.index(sc.ESTABLISHED), case_id


def test_los_cruces_exactos_y_el_orden_de_los_dos_canales():
    """El canal de entrega abre 75 minutos antes que el de perfusion, y la conjuncion espera al segundo."""
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        runner = mm._open("gi_bleed", case_id)
        p = _perfil(runner)
        t = integration.run(runner.anchors, runner.contributors(), ULTIMO_MINUTO_ACEPTADO, p)
        canales = [_canales(s, runner.anchors, p) for s in t.states]
        abre_entrega = next(i for i, c in enumerate(canales) if c[1] > 0)
        abre_perfusion = next(i for i, c in enumerate(canales) if c[0] > 0)
        primer_senal = next(i for i, c in enumerate(canales) if sc.collapse_signal(c[0], c[1]) > 0)
        assert abre_entrega == 85, (case_id, abre_entrega)
        assert abre_perfusion == 160, (case_id, abre_perfusion)
        assert primer_senal == abre_perfusion, "la conjuncion abre con el SEGUNDO canal, no con el primero"


def test_el_estado_establecido_dura_140_minutos_y_no_tiene_consecuencia():
    """Se alcanza, se queda, y no pasa nada: no hay transicion terminal ni paro."""
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        runner = mm._open("gi_bleed", case_id)
        p = _perfil(runner)
        t = integration.run(runner.anchors, runner.contributors(), ULTIMO_MINUTO_ACEPTADO, p)
        estados = [sc.collapse_state(float(s.aux.collapse_burden), s.R.pulse_present, W)["state"]
                   for s in t.states]
        assert estados.index(sc.IMPENDING) == 190, (case_id, estados.index(sc.IMPENDING))
        assert estados.index(sc.ESTABLISHED) == 209, (case_id, estados.index(sc.ESTABLISHED))
        assert estados.count(sc.ESTABLISHED) == 140, (case_id, estados.count(sc.ESTABLISHED))
        # y durante todo ese tiempo el pulso sigue presente
        assert all(s.R.pulse_present for s in t.states), case_id


def test_el_veredicto_no_depende_del_testigo():
    """Los tres testigos llegan a ESTABLISHED: difieren en cuando, no en si."""
    cruces = {}
    runner = mm._open("gi_bleed", "gi_bleed_57m")
    for witness in TESTIGOS:
        p = _perfil(runner, witness)
        t = integration.run(runner.anchors, runner.contributors(), ULTIMO_MINUTO_ACEPTADO, p)
        w = sc.WITNESSES[witness]
        estados = [sc.collapse_state(float(s.aux.collapse_burden), s.R.pulse_present, w)["state"]
                   for s in t.states]
        assert sc.ESTABLISHED in estados, witness
        cruces[witness] = estados.index(sc.ESTABLISHED)
    assert len(set(cruces.values())) > 1, f"los testigos deben separar el cuando: {cruces}"


# == 3 · donde el nucleo rehusa, y por que esta bien ===================================================================

def test_el_nucleo_rehusa_el_minuto_349_con_la_frontera_declarada():
    runner = mm._open("gi_bleed", "gi_bleed_57m")
    p = _perfil(runner)
    integration.run(runner.anchors, runner.contributors(), ULTIMO_MINUTO_ACEPTADO, p)  # 348 se acepta
    with pytest.raises(st.UnresolvedBoundary) as excinfo:
        integration.run(runner.anchors, runner.contributors(), ULTIMO_MINUTO_ACEPTADO + 1, p)
    dicho = str(excinfo.value)
    assert "minute 349" in dicho, dicho
    assert "effective output reached zero while a pulse is present" in dicho, dicho
    assert "threshold and dwell are TBD" in dicho, dicho


def test_la_salida_llega_a_cero_sin_que_el_pulso_se_apague():
    runner = mm._open("gi_bleed", "gi_bleed_57m")
    p = _perfil(runner)
    t = integration.run(runner.anchors, runner.contributors(), ULTIMO_MINUTO_ACEPTADO, p)
    ultimo = dv.derive(t.states[-1], runner.anchors, p)
    assert ultimo.pulse_present is True
    assert ultimo.output_rel < 0.001, ultimo.output_rel
    assert ultimo.sbp is not None and round(ultimo.sbp) == 0, ultimo.sbp


def test_la_ruta_dura_no_tiene_escritor_en_el_nucleo():
    """La unica linea que apaga el pulso es el LECTOR de `derived.py`: ningun contribuidor puede hacerlo."""
    import pathlib
    escritores = []
    for ruta in sorted(pathlib.Path("clinical_core").glob("*.py")):
        for n, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
            if "pulse_present=False" in linea.replace(" ", ""):
                escritores.append(f"{ruta.name}:{n}")
    # ADAPTADO el 2026-12-31 (`TD-906`): antes `["derived.py:1994"]`, un NÚMERO DE LÍNEA absoluto. La línea no se
    # movió: la empujaron hacia abajo las inserciones de las Enmiendas 6 y 7, y hoy es la 2025. Lo que esta prueba
    # afirma --que hay UNA sola línea que apaga el pulso y que está en el LECTOR-- no depende de en qué renglón caiga,
    # así que se deriva: un escritor en cualquier otro archivo del núcleo, o un segundo en `derived.py`, la siguen
    # poniendo roja nombrándolo. Y se añade lo que el número de línea nunca comprobó: que esa única línea está dentro
    # de la rama de pulso ausente del lector, y no en cualquier sitio de `derived.py`.
    assert [sitio.split(":")[0] for sitio in escritores] == ["derived.py"], escritores
    import ast
    arbol = ast.parse(pathlib.Path("clinical_core/derived.py").read_text(encoding="utf-8"))
    linea = int(escritores[0].split(":")[1])
    ramas = [node for node in ast.walk(arbol)
             if isinstance(node, ast.If) and "pulse_present" in ast.unparse(node.test)
             and node.lineno < linea <= (node.end_lineno or node.lineno)]
    assert ramas, f"la línea {linea} no está dentro de una rama que pregunte por el pulso"


# == 4 · la presion es una sola fuente escalada por el arribo ==========================================================

def test_las_dos_hemorragias_son_identicas_en_lo_relativo_y_solo_difieren_en_la_presion_absoluta():
    series = {}
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        runner = mm._open("gi_bleed", case_id)
        p = _perfil(runner)
        t = integration.run(runner.anchors, runner.contributors(), ULTIMO_MINUTO_ACEPTADO, p)
        series[case_id] = {
            "relativo": [tuple(round(x, 9) for x in _canales(s, runner.anchors, p)[2:]) for s in t.states],
            "sbp": [round(float(dv.derive(s, runner.anchors, p).sbp), 6) for s in t.states],
        }
    a, b = series["gi_bleed_57m"], series["gi_bleed_72f"]
    assert a["relativo"] == b["relativo"], "las coordenadas relativas deben coincidir exactamente"
    assert a["sbp"] != b["sbp"], "la presion absoluta debe diferir"
    assert a["sbp"][0] == 88.0 and b["sbp"][0] == 98.0, (a["sbp"][0], b["sbp"][0])
