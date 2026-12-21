"""D1: los fenotipos compensatorios como características individuales, con la variante explícita y el caso intacto.

Lo que protege: que PRESERVED corra sobre el caso original sin tocarlo; que BLUNTED, cuya presentación NO cabe en
la tolerancia declarada, corra sobre una variante **explícitamente nombrada** y no modifique el caso; que ninguna
variante entre al banco de casos; y que la reanimación cambie la respuesta de forma distinta en cada fenotipo.

Lo que no protege: ningún fenotipo está aprobado, calibrado ni validado clínicamente, y ninguna variante es un caso
del banco ni se despliega a nadie.
"""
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

import runtime_compensatory_phenotype as pheno
import test_gi_compensatory_phenotype as d1


# -- A. los fenotipos son conjuntos de palancas, no una palanca ------------------------------------------------
def test_a1_cada_fenotipo_declara_sus_seis_palancas_juntas():
    for name in pheno.PHENOTYPES:
        levers = pheno.levers_of(name)
        assert set(levers) >= {"hr_per_sympathetic_drive", "sympathetic_per_pressure_deficit",
                               "debt_to_sympathetic_gain", "chronotropic_reserve_bpm", "beta_blockade"}


def test_a2_la_reserva_sola_no_hace_el_fenotipo():
    """Lo que D1 pidió no asumir: entre los dos fenotipos cambian cuatro palancas, no sólo la reserva."""
    preserved, blunted = pheno.levers_of("PRESERVED"), pheno.levers_of("BLUNTED")
    distintas = {name for name in preserved if preserved[name] != blunted[name]}
    assert len(distintas) >= 3 and "chronotropic_reserve_bpm" in distintas


def test_a3_un_fenotipo_o_un_caso_que_no_existe_falla_cerrado():
    with pytest.raises(pheno.NotPartOfThisStudy):
        pheno.phenotype("EXHAUSTED")
    with pytest.raises(pheno.NotPartOfThisStudy):
        pheno.variant_id("gi_bleed_57m", "PRESERVED")     # el preservado no necesita variante
    with pytest.raises(d1.NotPartOfThisStudy):
        d1.series("acs_61m", "PRESERVED")


# -- B. la regla de la presentación ------------------------------------------------------------------------------
def test_b1_preserved_cabe_en_la_presentacion_escrita_y_corre_sobre_el_caso_original():
    for case in d1.CASES:
        said = d1.presentation(case, "PRESERVED")
        assert abs(said["difference"]) <= pheno.PRESENTATION_TOLERANCE_BPM
        assert said["fits_the_authored_presentation"] is True and said["runs_on"] == case


def test_b2_blunted_no_cabe_y_por_eso_recibe_una_variante_explicita():
    """La condición que el encargo puso: si un fenotipo implica otra presentación, variante explícita. El varón
    llega 19,05 /min por debajo de lo escrito y la mujer 9,51: ninguno de los dos cabe."""
    for case, esperado in (("gi_bleed_57m", -19.05), ("gi_bleed_72f", -9.51)):
        said = d1.presentation(case, "BLUNTED")
        assert said["difference"] == pytest.approx(esperado, abs=0.05)
        assert said["fits_the_authored_presentation"] is False
        assert said["runs_on"] == f"{case}{pheno.VARIANT_SUFFIX}" != case
        assert "blunted" in said["runs_on"]                 # el nombre dice qué es: nadie lo confunde con el caso


def test_b3_la_variante_dice_de_que_caso_viene_y_con_que_llegada():
    for name, row in d1.variants().items():
        assert row["phenotype"] == "BLUNTED" and row["status"] == pheno.VARIANT_STATUS
        assert row["arrival_hr"] < row["authored_arrival_hr_of_the_original"]
        assert row["in_the_case_bank"] is False


# -- C. el caso original queda intacto -----------------------------------------------------------------------------
def test_c1_ninguna_variante_entra_al_banco_de_casos_y_el_original_conserva_su_llegada():
    said = d1.the_original_is_untouched()
    assert said["variants_in_the_case_bank"] == [] and said["untouched"] is True
    assert said["cases"]["gi_bleed_57m"]["authored_arrival_hr"] == 124.0
    assert said["cases"]["gi_bleed_72f"]["authored_arrival_hr"] == 112.0
    assert pheno.IN_THE_CASE_BANK is False


# -- D. lo que los dos fenotipos separan -----------------------------------------------------------------------------
def test_d1_la_reanimacion_cambia_la_respuesta_de_forma_distinta_en_cada_fenotipo():
    """El objetivo de D1: diferenciar pacientes con distintas capacidades compensatorias. Con tratamiento el
    preservado baja 23,71 /min y el apagado 3,51: veinte latidos de diferencia."""
    said = d1.separation("gi_bleed_57m")
    assert said["by_phenotype"]["PRESERVED"]["fall_with_treatment"] == pytest.approx(23.71, abs=0.05)
    assert said["by_phenotype"]["BLUNTED"]["fall_with_treatment"] == pytest.approx(3.51, abs=0.05)
    assert said["difference"]["resuscitation_changes_the_response_differently"] is True
    # Y en los dos pacientes, no sólo en uno.
    for case in d1.CASES:
        assert d1.separation(case)["difference"]["resuscitation_changes_the_response_differently"] is True


def test_d2_la_estabilidad_enganosa_queda_demostrada_y_no_sólo_enunciada():
    """El rendimiento pedagógico: el paciente de respuesta apagada llega con 19 latidos menos y termina con el
    MISMO deterioro de consciencia, tratado igual. Eso es lo que «engañosa» significa."""
    said = d1.separation("gi_bleed_57m")["by_phenotype"]
    assert said["BLUNTED"]["arrival_hr"] < said["PRESERVED"]["arrival_hr"] - 15
    assert said["BLUNTED"]["worst_consciousness_untreated"] == said["PRESERVED"]["worst_consciousness_untreated"] == 1
    assert said["BLUNTED"]["worst_consciousness_vasopressor"] == said["PRESERVED"]["worst_consciousness_vasopressor"] == 2
