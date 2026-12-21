"""D1: las seis palancas de la capacidad compensatoria, medidas juntas, y lo que se puede y no se puede expresar."""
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

import test_gi_chronotropic_capacity as c


# -- A. las seis palancas existen y se miden juntas ------------------------------------------------------------------
def test_a1_las_seis_palancas_estan_declaradas_y_son_del_perfil_o_del_paciente():
    assert sorted(c.PROFILE_LEVERS) == ["debt_to_sympathetic_gain", "hr_per_sympathetic_drive",
                                         "sympathetic_per_pressure_deficit"]
    assert sorted(c.ANCHOR_LEVERS) == ["beta_blockade", "chronotropic_reserve_bpm", "intrinsic_sinus_rate"]


def test_a2_la_lectura_viva_es_la_de_la_instantanea_elegida():
    vivo = c.reading("gi_bleed_57m")
    assert vivo["arrival_hr"] == pytest.approx(123.77, abs=0.02)
    assert vivo["untreated_hr_at_120"] == pytest.approx(134.10, abs=0.02)
    assert vivo["treated_hr_at_120"] == pytest.approx(108.46, abs=0.02)


# -- B. qué hace cada palanca, medido -------------------------------------------------------------------------------
def test_b1_la_sensibilidad_barorrefleja_es_la_unica_que_mueve_el_deterioro_sin_mover_la_llegada():
    """El fenómeno clínico que D1 persigue: dos pacientes que se presentan igual y evolucionan distinto. De las
    seis palancas, la sensibilidad barorrefleja es la ÚNICA que hace exactamente eso."""
    filas = c.sweep("gi_bleed_57m")["profile"]["sympathetic_per_pressure_deficit"]
    llegadas = {f["arrival_hr"] for f in filas}
    assert len(llegadas) == 1, llegadas
    deterioros = [f["untreated_hr_at_120"] for f in filas]
    assert max(deterioros) - min(deterioros) == pytest.approx(4.7, abs=0.2)


def test_b2_la_intensidad_simpatica_y_la_deuda_mueven_las_dos_cosas():
    s = c.sweep("gi_bleed_57m")["profile"]
    intensidad = s["hr_per_sympathetic_drive"]
    assert intensidad[0]["arrival_hr"] == pytest.approx(109.9, abs=0.2)
    assert intensidad[-1]["arrival_hr"] == pytest.approx(131.8, abs=0.2)
    deuda = s["debt_to_sympathetic_gain"]
    assert deuda[0]["arrival_hr"] < deuda[-1]["arrival_hr"] - 25


def test_b3_la_frecuencia_intrinseca_es_un_desplazamiento_puro():
    filas = c.sweep("gi_bleed_57m")["anchor"]["intrinsic_sinus_rate"]
    for fila in filas:
        assert fila["arrival_hr"] == pytest.approx(fila["value"] + 23.77, abs=0.05)


def test_b4_la_reserva_si_importa_por_debajo_de_treinta_y_comprime_el_deterioro():
    """Lo que el ciclo anterior midió a 63 y 75 —1 /min— no es todo el recorrido de la palanca."""
    filas = {f["value"]: f for f in c.sweep("gi_bleed_57m")["anchor"]["chronotropic_reserve_bpm"]}
    assert filas[75.0]["untreated_hr_at_120"] - filas[20.0]["untreated_hr_at_120"] == pytest.approx(16.1, abs=0.3)
    assert filas[75.0]["arrival_hr"] - filas[20.0]["arrival_hr"] == pytest.approx(7.1, abs=0.3)


def test_b5_el_bloqueo_farmacologico_aplana_la_respuesta_entera():
    filas = {f["value"]: f for f in c.sweep("gi_bleed_57m")["anchor"]["beta_blockade"]}
    assert filas[0.75]["rise_without_treatment"] <= 4.0 < filas[0.0]["rise_without_treatment"]


# -- C. los dos fenotipos, y lo que esto le dice a la decisión docente -------------------------------------------------
def test_c1_los_dos_fenotipos_se_distinguen_de_verdad():
    r = c.phenotypes("gi_bleed_57m")
    assert r["difference"]["untreated_hr_at_120"] >= 25.0
    assert r["difference"]["separation_bpm"] >= 20.0
    conservado, apagado = r["PRESERVED_COMPENSATION"], r["BLUNTED_COMPENSATION"]
    assert conservado["rise_without_treatment"] >= 10.0 and apagado["rise_without_treatment"] <= 2.5


def test_c2_la_reanimacion_cambia_la_respuesta_de_forma_distinta_en_cada_fenotipo():
    """Lo que D1 pide expresamente: que la reanimación pueda modificar la respuesta compensatoria sin imponer que
    todos los pacientes reaccionen igual."""
    for case in c.CASES:
        r = c.phenotypes(case)
        conservado = r["PRESERVED_COMPENSATION"]["fall_with_treatment"]
        apagado = r["BLUNTED_COMPENSATION"]["fall_with_treatment"]
        assert conservado >= 4 * apagado, (case, conservado, apagado)


def test_c3_un_fenotipo_apagado_no_puede_llegar_a_la_frecuencia_escrita():
    """El hallazgo estructural de D1: la lectura de LLEGADA y la capacidad compensatoria no son independientes en
    este núcleo, porque la frecuencia de llegada la produce el mismo impulso. Un paciente con respuesta apagada
    llega 19 /min por debajo de la escrita. Clínicamente eso ES el fenómeno —el paciente añoso engañosamente
    estable se presenta con una frecuencia casi normal—, así que el caso escrito describe a un paciente con
    compensación CONSERVADA, y uno con respuesta apagada es otro caso, no una variante de la misma llegada."""
    apagado = c.phenotypes("gi_bleed_57m")["BLUNTED_COMPENSATION"]
    assert apagado["arrival_difference_from_the_authored"] <= -15.0
    conservado = c.phenotypes("gi_bleed_57m")["PRESERVED_COMPENSATION"]
    assert abs(conservado["arrival_difference_from_the_authored"]) <= 5.0


def test_c4_nada_se_asigna_por_edad_y_nada_esta_aprobado():
    dicho = c.findings()["what_is_not_claimed"]
    assert "no phenotype is approved" in dicho and "nothing is assigned by" in dicho
    for row in c.PHENOTYPES.values():
        assert "age" not in str(row["profile"]) and "age" not in str(row["anchor"])
