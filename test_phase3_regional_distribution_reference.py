"""W4: si el resultado de Y1 depende de la referencia euvolémica, y la regla de la suma vista sobre las familias.

Lo que protege: que no se confundan dos cosas que la encuesta de alcance deja juntas. Que el **alcance** del término
sobre las familias migradas dependa de dónde se ponga «lleno» —la embolia entra o no entra— **no** implica que el
resultado de Y1 dependa de ello. Aquí se mide sobre el mismo caso, el mismo gradiente y los mismos dos cursos que Y1
usó, variando sólo la referencia: el orden se sostiene con las dos, comprimido con la relativa.

Lo que NO protege: ninguna magnitud está elegida ni aprobada, ninguna referencia está elegida, y nada de esto corre
en ninguna pantalla ni en ningún runtime.

POR QUÉ ESTE ARCHIVO VA APARTE. El resto de la encuesta lee `clinical_core` directamente y corre en cualquier
corrida. Esto corre los cursos de GI, que pasan por la capa de soporte de tono de la Fase 3 y exigen el linaje activo
certificado: lleva la compuerta del linaje y, mientras la enmienda esté abierta, se salta sola fuera de la corrida de
certificación. Separarlo es lo que mantiene barata la parte que no lo necesita.
"""
from __future__ import annotations

import pytest

from test_lineage_gate import lineage_gate  # noqa: F401  (PHASE2_AMENDMENT_5: el porton del linaje, evaluado en la corrida)

import test_core_filling_dependent_shunt as y1          # noqa: E402
import test_core_regional_distribution_reach as reach   # noqa: E402

GAIN = 0.35


def test_f1_el_resultado_de_y1_se_sostiene_con_las_dos_referencias_euvolemicas():
    """Con la referencia absoluta salen los números publicados de Y1 (26,84 · 22,88 · 18,92). Con la referencia
    relativa a la llegada del caso el orden se mantiene, comprimido (22,32 · 19,89 · 18,92): el vasopresor sigue
    costando más donde menos había. Lo que la referencia decide es el ALCANCE sobre las familias, no esto."""
    said = reach.y1_under_both_references(gain=GAIN)
    absoluta = said["by_reference"][reach.CORE_ARRIVAL]["relative_loss"]
    relativa = said["by_reference"][reach.CASE_ARRIVAL]["relative_loss"]
    assert absoluta["lower"] == pytest.approx(26.84, abs=0.01)
    assert absoluta["midpoint"] == pytest.approx(22.88, abs=0.01)
    assert absoluta["upper"] == pytest.approx(18.92, abs=0.01)
    assert relativa["lower"] == pytest.approx(22.32, abs=0.01)
    assert relativa["midpoint"] == pytest.approx(19.89, abs=0.01)
    assert relativa["upper"] == pytest.approx(18.92, abs=0.01)
    assert said["the_order_holds_under_both"] is True
    assert said["chosen"] is None


def test_f2_las_dos_referencias_coinciden_exactamente_en_la_posicion_llena():
    """Control interno de la medición: el 0,5 de Y1 es la llegada de la posición ALTA del gradiente de GI, así que en
    esa posición las dos lecturas son la misma y el número tiene que ser idéntico, no parecido. Si difiriera, la
    diferencia que esta prueba atribuye a la referencia vendría de otra parte."""
    said = reach.y1_under_both_references(gain=GAIN)
    absoluta = said["by_reference"][reach.CORE_ARRIVAL]
    relativa = said["by_reference"][reach.CASE_ARRIVAL]
    assert absoluta["arrival_preload"]["upper"] == y1.FULL_ENOUGH == 0.5
    assert absoluta["relative_loss"]["upper"] == relativa["relative_loss"]["upper"]
    assert absoluta["absolute_loss"]["upper"] == relativa["absolute_loss"]["upper"]
    # y donde NO coinciden, la relativa carga menos, porque el déficit arranca en 0
    assert relativa["relative_loss"]["lower"] < absoluta["relative_loss"]["lower"]
    assert absoluta["arrival_preload"]["lower"] == 0.2 and absoluta["arrival_preload"]["midpoint"] == 0.35


def test_f3_la_regla_de_la_suma_alcanza_los_dos_cursos_que_llegan_vacios_y_por_eso_no_sirve():
    """La refutación de Y1, vista ahora sobre las familias y con su número: la suma no exige vasoconstricción, así que
    alcanza los dos cursos cuyo lecho está bajo la referencia —GI y la embolia— y carga igual a quien vasoconstriñe y
    a quien no. Va aquí, con la compuerta, porque el número de GI es el que la emparenta con el experimento."""
    said = reach.survey(rule=y1.SUM, reference=reach.CORE_ARRIVAL, gain=GAIN)
    assert sorted(said["reached"]) == ["gi_57m", "pulmonary_embolism"]
    gi = reach.reach("gi_57m", rule=y1.SUM, reference=reach.CORE_ARRIVAL, gain=GAIN)
    pe = reach.reach("pulmonary_embolism", rule=y1.SUM, reference=reach.CORE_ARRIVAL, gain=GAIN)
    assert gi["relative_difference_pct"] == pytest.approx(30.15, abs=0.05)
    assert pe["relative_difference_pct"] == pytest.approx(24.13, abs=0.05)
    # y con la referencia relativa la suma deja de alcanzar la embolia: sólo GI, que sí se vacía
    relativa = reach.survey(rule=y1.SUM, reference=reach.CASE_ARRIVAL, gain=GAIN)
    assert relativa["reached"] == ("gi_57m",)
