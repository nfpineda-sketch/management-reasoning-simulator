"""D2: la descomposición de la frecuencia respiratoria, con el veredicto que la evidencia sostiene."""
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

import test_gi_respiratory_decomposition as d


def test_a1_la_descomposicion_reconstruye_exactamente_lo_que_el_nucleo_informa():
    """Si esto falla, lo que sigue no describe el mecanismo del núcleo sino otro."""
    for case in d.CASES:
        for course in d.COURSES:
            for row in d.decompose(case, course, declared=True):
                assert abs(row["rr_rebuilt"] - row["rr_reported_by_the_core"]) <= 0.01, (case, course, row["minute"])


def test_a2_los_tres_terminos_estan_separados_y_el_tercero_esta_apagado():
    """Impulso ventilatorio basal, componente metabólico y otros estímulos. En esta familia, W no existe:
    `respiratory_quotient` es None, la mecánica respiratoria está apagada y no hay lector de distrés."""
    p = d.parameters()
    assert p["respiratory_quotient"] is None and p["respiratory_mechanics"] is False
    assert p["distress_to_respiratory_drive_gain"] is None
    for row in d.decompose("gi_bleed_57m", "volume_and_blood", declared=True):
        assert row["other_stimuli_W"] == 0.0


def test_b1_el_termino_ventilatorio_no_responde_a_nada_en_todo_el_encuentro():
    """Queda congelado en el valor de llegada: ni el sangrado, ni el volumen, ni la transfusión lo mueven."""
    for case, esperado in (("gi_bleed_57m", 14.0), ("gi_bleed_72f", 14.93)):
        for course in d.COURSES:
            valores = {row["ventilatory"] for row in d.decompose(case, course, declared=True)}
            assert valores == {esperado}, (case, course, valores)


def test_b2_de_la_frecuencia_de_llegada_el_modelo_ya_atribuye_una_parte_al_lactato():
    """Una afirmación que el caso nunca hizo: de los 26 del varón, 12 son lactato, y el piso los recorta."""
    hombre = d.arrival_attribution("gi_bleed_57m", declared=True)
    assert hombre["attributed_to_lactate"] == 12.0 and hombre["left_as_ventilatory"] == 14.0
    assert hombre["capped_by_the_floor"] is True
    assert hombre["metabolic_drive_the_arrival_lactate_explains"] == pytest.approx(15.97, abs=0.02)
    mujer = d.arrival_attribution("gi_bleed_72f", declared=True)
    assert mujer["attributed_to_lactate"] == pytest.approx(9.07, abs=0.02)
    assert mujer["capped_by_the_floor"] is False


def test_b3_todo_el_ascenso_es_metabolico_y_llega_a_dos_tercios_de_la_frecuencia():
    ultimo = d.decompose("gi_bleed_57m", "volume_and_blood", declared=True)[-1]
    assert ultimo["metabolic"] == pytest.approx(22.47, abs=0.02) and ultimo["rr_rebuilt"] == pytest.approx(36.47, abs=0.02)
    assert 0.60 <= ultimo["metabolic_share_of_rr"] <= 0.64
    sin_tratar = d.decompose("gi_bleed_57m", "untreated", declared=True)[-1]
    assert 0.62 <= sin_tratar["metabolic_share_of_rr"] <= 0.66


def test_c1_el_mecanismo_esta_cerca_de_la_saturacion_y_por_eso_tratar_casi_no_separa():
    """El hallazgo de D2: el término metabólico es cóncavo y casi saturado, así que una diferencia GRANDE de
    lactato se traduce en una diferencia PEQUEÑA de frecuencia respiratoria."""
    tratado = d.decompose("gi_bleed_57m", "volume_and_blood", declared=True)[-1]
    sin_tratar = d.decompose("gi_bleed_57m", "untreated", declared=True)[-1]
    assert tratado["saturation_of_the_metabolic_cap"] >= 0.85
    assert sin_tratar["saturation_of_the_metabolic_cap"] >= 0.95
    diferencia_lactato = sin_tratar["lactate"] - tratado["lactate"]
    diferencia_fr = sin_tratar["rr_rebuilt"] - tratado["rr_rebuilt"]
    assert diferencia_lactato >= 2.7 and diferencia_fr <= 2.4, (diferencia_lactato, diferencia_fr)


def test_c2_la_ganancia_apenas_controla_el_nivel_y_no_es_monotona():
    """Subir la ganancia sube también lo que se atribuye a la llegada, y el anclaje lo resta: el efecto neto casi
    se cancela, y pasado cierto punto va para atrás. Calibrar el nivel moviendo la ganancia no está bien planteado."""
    filas = {f["value"]: f["rr_at_120"] for f in d.sensitivity("gi_bleed_57m")["varied"]["rr_per_lactate"]}
    assert filas[9.0] > filas[12.0] > filas[18.0], filas       # no monótona: el máximo no está en el extremo
    assert abs(filas[18.0] - filas[6.0]) <= 2.0, filas         # y el recorrido entero cabe en 2 /min


def test_c3_el_techo_es_la_palanca_real_del_nivel():
    filas = {f["value"]: f["rr_at_120"] for f in d.sensitivity("gi_bleed_57m")["varied"]["rr_metabolic_max"]}
    assert filas[10.0] == pytest.approx(27.01, abs=0.05) and filas[30.0] == pytest.approx(36.47, abs=0.05)
    assert all(filas[a] < filas[b] for a, b in zip(sorted(filas), sorted(filas)[1:]))   # monótona y casi lineal


def test_c4_el_umbral_se_comporta_al_reves_y_en_direcciones_opuestas_para_los_dos_pacientes():
    """Subir el umbral anula lo atribuido a la llegada —así que el término ventilatorio se queda con TODA la
    frecuencia de llegada— mientras el impulso actual sigue disparando. En el varón la frecuencia SUBE a 45, y en
    la mujer se desploma a su valor de llegada. Un parámetro que hace eso no es un parámetro que se calibre."""
    hombre = {f["value"]: f["rr_at_120"] for f in d.sensitivity("gi_bleed_57m")["varied"]["lactate_drive_threshold_mmol_l"]}
    mujer = {f["value"]: f["rr_at_120"] for f in d.sensitivity("gi_bleed_72f")["varied"]["lactate_drive_threshold_mmol_l"]}
    assert hombre[4.0] > hombre[2.5] and hombre[4.0] >= 45.0
    assert mujer[5.0] == pytest.approx(24.0, abs=0.05) and mujer[5.0] < mujer[2.5]


def test_d1_el_impulso_es_funcion_del_lactato_y_no_de_la_acidemia():
    """La causa raíz, y es justo lo que la decisión docente prohíbe dar por equivalente: entre el lactato y la
    ventilación no hay amortiguación ni PaCO2, porque la vía ácido-base de esta familia está sin declarar."""
    assert d.parameters()["respiratory_quotient"] is None
    assert "LACTATE CONCENTRATION" in d.findings()["what_drives_it"]
    assert "no buffering and no" in d.findings()["what_drives_it"]
