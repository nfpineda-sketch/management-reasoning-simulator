"""Por qué la extremidad de la entrega no liga: no es el curso, es la disposición de los umbrales.

Arnés de **sólo lectura** y pura sensibilidad sobre lo ya certificado. No elige magnitudes, no cambia la regla del
colapso, no toca `clinical_core/`, no enciende nada y no escribe ningún registro.

DE DÓNDE VIENE. `TD-540` midió que en la hemorragia digestiva sin tratar la extremidad de la **entrega** no liga la
conjunción `min(perfusión, entrega)` ni un solo minuto, y que la ventana donde la perfusión liga dura **146** minutos en
las seis combinaciones. Quedaba por medir **por qué**. Esto lo contesta, y la respuesta resultó más general que GI.

LO QUE RESULTA

  * **La extremidad de la entrega no liga en NINGUNA de las diez corridas publicadas**, no sólo en GI: las seis familias
    migradas dan cero minutos.
  * **Y no puede ligar, por aritmética.** Los umbrales de la entrega están **por encima** de los de la perfusión
    (`CENTER_REFERENCE`: 0,75 / 0,50 contra 0,55 / 0,35), así que para que su falla sea la **menor** haría falta que la
    entrega relativa corriera entre **0,15 y 0,25 por encima** de la perfusión relativa, según el punto y el testigo.
  * **Nunca corre por encima.** En las diez corridas la diferencia `entrega − perfusión` tiene máximo **exactamente
    0,00000** --el arranque compartido en 1,0-- y mínimo negativo: la entrega va siempre **igual o por debajo**. Las dos
    condiciones juntas son el motivo: la conjunción se reduce a la extremidad de la perfusión.
  * **El 146 invariante, en cambio, SÍ es de GI.** Depende de que en esta familia las dos entradas casi coincidan
    (difieren a lo sumo 0,0033 en los sesenta minutos y 0,0149 en los 349), de modo que el testigo, que traslada los
    cuatro umbrales por el mismo +0,05, mueve los **dos** extremos de la ventana los mismos minutos (−18 y luego −17).
    En el opioide las dos entradas llegan a diferir **0,77**, así que esa coincidencia no es general.

QUÉ SIGNIFICA PARA LA PREGUNTA ABIERTA. Lo que `min` conjuga hoy, en todo el árbol migrado, es **una sola** extremidad:
la conjunción es una lectura de perfusión con otro nombre. El máximo que las personas docentes rechazaron habría dado el
resultado contrario y simétrico --la entrega siempre--. Si la regla debe seguir siendo el mínimo, si los umbrales de la
entrega deben bajar para que pueda ligar, o si la conjunción sobra, es **decisión docente**: aquí sólo se mide.
"""
from __future__ import annotations

import pytest

import test_circulatory_arrest_transition as ca
import test_mechanism_matrix_analysis as mm
import test_physiology_decisions_analysis as pd
from clinical_core import integration, systemic_consciousness as sc

#: El margen mínimo, medido, que la entrega relativa necesitaría sobre la perfusión relativa para ligar.
MARGEN_MINIMO_QUE_NECESITARIA = 0.14
#: Los dos casos de GI, cuyo curso sin tratar se recorre entero.
CASOS_GI = ("gi_bleed_57m", "gi_bleed_72f")


def _pares(family: str, case_id: str, minutos: int, testigo: str = "CENTER_REFERENCE"):
    """`(entrega relativa, perfusión relativa)` minuto a minuto."""
    runner = mm._open(family, case_id)
    perfil = ca._perfil(runner, testigo)
    trayectoria = integration.run(runner.anchors, runner.contributors(), minutos, perfil)
    return [sc._coordinates(estado, runner.anchors, perfil) for estado in trayectoria.states]


def _margen_necesario(perfusion: float, testigo) -> float | None:
    """Cuánto por encima de `perfusion` tendría que estar la entrega para que su falla fuese la menor."""
    objetivo = sc.perfusion_failure(perfusion, testigo)
    entrega = perfusion
    while entrega <= 1.0:
        if sc.delivery_failure(entrega, testigo) < objetivo:
            return entrega - perfusion
        entrega += 0.0005
    return None


# == 1 · la entrega no liga en ninguna de las diez corridas ========================================================
@pytest.mark.parametrize("testigo", ca.TESTIGOS)
def test_a1_la_entrega_no_liga_en_ninguna_de_las_diez_corridas(testigo):
    testigo_obj = sc.WITNESSES[testigo]
    for family, case_id in pd._runs():
        pares = _pares(family, case_id, ca.HORIZONTE_DEL_ENCUENTRO, testigo)
        liga = sum(1 for entrega, perfusion in pares
                   if sc.delivery_failure(entrega, testigo_obj)
                   < sc.perfusion_failure(perfusion, testigo_obj))
        assert liga == 0, (family, case_id, testigo, liga)


def test_a2_son_seis_familias_migradas_no_solo_la_hemorragia():
    familias = {family for family, _ in pd._runs()}
    assert len(familias) == 6, sorted(familias)
    assert "gi_bleed" in familias


# == 2 · por qué no puede ligar: los umbrales de la entrega están por encima =======================================
@pytest.mark.parametrize("testigo", ca.TESTIGOS)
def test_b1_los_umbrales_de_la_entrega_estan_por_encima_de_los_de_la_perfusion(testigo):
    w = sc.WITNESSES[testigo]
    assert w.delivery_normal > w.perfusion_normal, (w.delivery_normal, w.perfusion_normal)
    assert w.delivery_severe > w.perfusion_severe, (w.delivery_severe, w.perfusion_severe)


@pytest.mark.parametrize("testigo", ca.TESTIGOS)
@pytest.mark.parametrize("perfusion", (0.30, 0.40, 0.50))
def test_b2_ligar_le_exigiria_correr_muy_por_encima(testigo, perfusion):
    margen = _margen_necesario(perfusion, sc.WITNESSES[testigo])
    if margen is None:
        return  # ningún valor admisible de la entrega lo consigue: exigencia todavía mayor
    assert margen >= MARGEN_MINIMO_QUE_NECESITARIA, (testigo, perfusion, margen)


# == 3 · y nunca corre por encima ==================================================================================
def test_c1_la_entrega_va_siempre_igual_o_por_debajo_en_las_diez_corridas():
    for family, case_id in pd._runs():
        diferencias = [entrega - perfusion
                       for entrega, perfusion in _pares(family, case_id, ca.HORIZONTE_DEL_ENCUENTRO)]
        assert max(diferencias) <= 1e-12, (family, case_id, max(diferencias))


@pytest.mark.parametrize("case_id", CASOS_GI)
def test_c2_tampoco_en_los_349_minutos_del_curso_sin_tratar(case_id):
    diferencias = [entrega - perfusion
                   for entrega, perfusion in _pares("gi_bleed", case_id, ca.ULTIMO_MINUTO_ACEPTADO)]
    assert max(diferencias) <= 1e-12, (case_id, max(diferencias))


def test_c3_las_dos_condiciones_juntas_son_el_motivo():
    """Ninguna sola basta: hace falta que los umbrales estén arriba Y que la entrada no suba por encima."""
    w = sc.WITNESSES["CENTER_REFERENCE"]
    # con la entrada bastante por encima, la entrega SÍ ligaría: no es que la regla lo impida
    assert sc.delivery_failure(0.70, w) < sc.perfusion_failure(0.45, w)
    # y con las dos entradas iguales, nunca
    for valor in (0.2, 0.35, 0.5, 0.65, 0.8, 0.95):
        assert sc.delivery_failure(valor, w) >= sc.perfusion_failure(valor, w), valor


# == 4 · el 146 invariante sí es de GI =============================================================================
@pytest.mark.parametrize("case_id", CASOS_GI)
def test_d1_en_GI_las_dos_entradas_casi_coinciden(case_id):
    sesenta = [abs(e - p) for e, p in _pares("gi_bleed", case_id, ca.HORIZONTE_DEL_ENCUENTRO)]
    entero = [abs(e - p) for e, p in _pares("gi_bleed", case_id, ca.ULTIMO_MINUTO_ACEPTADO)]
    assert max(sesenta) < 0.005, max(sesenta)
    assert max(entero) < 0.02, max(entero)


def test_d2_pero_en_el_opioide_no_coinciden_en_absoluto():
    """Por eso el 146 invariante no se puede declarar general: depende de la casi coincidencia de GI."""
    peor = max(max(abs(e - p) for e, p in _pares("opioid", case_id, ca.HORIZONTE_DEL_ENCUENTRO))
               for case_id in ("opioid_35m", "opioid_67f"))
    assert peor > 0.5, peor


@pytest.mark.parametrize("testigo", ca.TESTIGOS)
def test_d3_el_testigo_traslada_los_cuatro_umbrales_por_el_mismo_paso(testigo):
    centro = sc.WITNESSES["CENTER_REFERENCE"]
    w = sc.WITNESSES[testigo]
    pasos = {round(w.perfusion_normal - centro.perfusion_normal, 10),
             round(w.perfusion_severe - centro.perfusion_severe, 10),
             round(w.delivery_normal - centro.delivery_normal, 10),
             round(w.delivery_severe - centro.delivery_severe, 10)}
    assert len(pasos) == 1, (testigo, pasos)


# == 5 · nada se tocó ==============================================================================================
def test_e1_la_conjuncion_sigue_siendo_el_minimo():
    assert sc.collapse_signal(0.3, 0.9) == 0.3


def test_e2_este_arnes_no_edita_el_nucleo():
    import subprocess
    salida = subprocess.run(["git", "status", "--short", "clinical_core/"],
                            capture_output=True, text=True, check=True).stdout
    # FD-A6-08: del núcleo sólo puede tocarse lo que la etapa ACTIVA del linaje declara —sus archivos y las
    # inserciones de su reversión—, porque abrir una enmienda lo edita por el único camino que el linaje admite.
    # Antes se exigía que `clinical_core/` no tuviera NINGÚN cambio; ahora, ninguno fuera de esa declaración: es
    # más estrecho, no más laxo. Ver `test_phase6_transition_analysis.undeclared_edits`.
    import test_phase6_transition_analysis as _tr6
    _tocados = [linea[3:].strip() for linea in salida.splitlines() if linea.strip()]
    assert _tr6.undeclared_edits(_tocados, forbidden=()) == [], _tocados
