"""La consciencia común no se recupera: las mediciones del punto 2 del mandato, fijadas.

Punto 2 del mandato del 2026-12-28. SÓLO LECTURA. Ninguna prueba de aquí escribe fisiología, mueve un corte, elige una
magnitud, declara una familia ni toca `clinical_core/`.
"""
from __future__ import annotations

import pytest

import test_consciousness_recovery_analysis as cr


# == A · la cadena presión → flujo → entrega → carga está INTACTA y se mide dónde se corta ========================
@pytest.fixture(scope="module")
def cursos():
    return {familia: cr.delivery_course(familia) for familia in cr.FAMILIES}


def test_a1_las_seis_familias_tienen_adaptador_y_corren(cursos):
    assert len(cursos) == 6
    for familia, curso in cursos.items():
        assert curso["has_an_adapter"] is True, familia
        assert 0.0 < curso["relative_delivery_at_60"] <= 1.0, (familia, curso)


def test_a2_el_canal_NO_esta_muerto_se_enciende_en_al_menos_una_familia_dentro_del_encuentro(cursos):
    """El hallazgo que corrige la lectura anterior. «El canal vale cero en las veinte trayectorias» se midió sobre la
    hemorragia digestiva, y de las seis familias es la más lenta: la embolia pulmonar SÍ cruza el umbral dentro de los
    60 minutos y su carga sistémica ya no es cero al minuto 60.
    """
    dentro = [f for f, c in cursos.items() if c["inside_the_60_minute_encounter"]]
    assert dentro, {f: c["minute_it_crosses_delivery_normal"] for f, c in cursos.items()}
    assert "pulmonary_embolism" in dentro, dentro
    assert cursos["pulmonary_embolism"]["systemic_burden_at_60"] > 0.0, cursos["pulmonary_embolism"]


def test_a3_la_hemorragia_digestiva_es_la_MAS_LENTA_de_las_seis(cursos):
    """Y es la familia sobre la que se concluyó que el canal estaba muerto: medir una familia no midió las seis."""
    cruces = {f: c["minute_it_crosses_delivery_normal"] for f, c in cursos.items()
              if c["minute_it_crosses_delivery_normal"] is not None}
    assert cruces["gi_bleed"] == max(cruces.values()), cruces
    assert cruces["gi_bleed"] > 300, cruces  # 331 medido: el encuentro dura 60
    assert cursos["gi_bleed"]["delivery_failure_at_60"] == 0.0


def test_a4_tres_familias_no_cruzan_nunca_y_dos_de_ellas_tienen_la_entrega_INTACTA(cursos):
    """Opioide y asma llegan con entrega relativa 1,0: su causa de consciencia no pasa por la entrega, y por eso no
    hay umbral que ajustar. El edema pulmonar tampoco cruza, con la entrega casi intacta.
    """
    nunca = sorted(f for f, c in cursos.items() if c["minute_it_crosses_delivery_normal"] is None)
    assert nunca == ["asthma", "opioid", "pulmonary_edema"], nunca
    for familia in ("opioid", "asthma"):
        assert cursos[familia]["relative_delivery_at_60"] == 1.0, (familia, cursos[familia])


# == B · el defecto REAL: el piso de llegada es un suelo permanente ================================================
def test_b1_el_paciente_opioide_arrastra_el_borde_de_su_categoria_como_piso_constante():
    lectura = cr.where_the_impairment_comes_from("opioid")
    assert lectura["arrival_consciousness_level"] == 2
    assert lectura["arrival_floor"] == 0.50
    assert lectura["N_is_always_zero"] is True, "el deterioro no viene de N: viene del piso"
    assert lectura["impairment_values"] == (0.5,), lectura["impairment_values"]
    assert lectura["categories"] == ("OBTUNDED",), lectura["categories"]
    assert lectura["contributions_that_move"] == (), lectura["contributions_that_move"]
    assert lectura["impairment_equals_the_arrival_floor_throughout"] is True


def test_b2_la_naloxona_DEL_NUCLEO_no_mueve_la_consciencia_ni_una_milesima():
    """El control decisivo del punto 2 del mandato: «comprueba … recuperación … y respuesta a intervenciones».

    El contribuyente no es una sonda: `opioid_migration.naloxone` es el que el adaptador construye cuando el residente
    ordena naloxona en la página real. Con él aplicado al minuto 10, la consciencia del núcleo común no cambia.
    """
    control = cr.the_antidote_changes_nothing()
    assert control["reversal_type"] == "NaloxoneReversal"
    assert control["without_naloxone"]["distinct_values"] == (0.5,)
    assert control["with_naloxone"]["distinct_values"] == (0.5,)
    assert control["the_antidote_moves_the_consciousness"] is False


def test_b3_la_hemorragia_digestiva_llega_en_nivel_0_asi_que_el_piso_NO_la_explica():
    """Honestidad de la causa: el piso de llegada explica el opioide y NO explica la hemorragia digestiva, que llega
    en nivel 0 y tiene piso 0,0. Son dos causas distintas del mismo cero observable, y mezclarlas sería inventar una.
    """
    lectura = cr.where_the_impairment_comes_from("gi_bleed")
    assert lectura["arrival_consciousness_level"] == 0
    assert lectura["arrival_floor"] == 0.0
    assert lectura["impairment_values"] == (0.0,), lectura["impairment_values"]
    assert lectura["contributions_that_move"] == (), lectura["contributions_that_move"]


# == C · lo que la medición dice y lo que NO dice ==================================================================
def test_c1_el_hallazgo_declara_lo_que_NO_afirma():
    hallazgo = cr.the_finding()
    no_dice = hallazgo["what_this_does_NOT_say"]
    for pieza in ("no dice que los cortes estén mal", "no elige una tasa de sangrado",
                  "no elige una severidad de llegada", "no propone ninguna magnitud"):
        assert pieza in no_dice, pieza


def test_c2_y_dice_explicitamente_que_corrige_la_recomendacion_de_la_matriz():
    """La matriz recomendaba promover la consciencia PRIMERO. La medición no lo contradice del todo pero lo acota, y
    el documento lo dice en vez de dejar las dos afirmaciones conviviendo sin señalar la diferencia.
    """
    texto = cr.the_finding()["what_it_changes_about_the_matrix"]
    assert "PRIMERO" in texto and "331" in texto
    assert "estructura y no magnitud" in texto


def test_c3_esta_capa_no_escribe_nada_ni_edita_el_nucleo():
    import subprocess

    import test_phase6_transition_analysis as tr
    assert cr.PROVENANCE["writes"] == "NOTHING_READ_ONLY"
    assert cr.PROVENANCE["cuts"] == "CATEGORY_CUTS_AND_ARRIVAL_FLOOR_READ_NEVER_MOVED"
    salida = subprocess.run(["git", "status", "--short", "clinical_core/"],
                            capture_output=True, text=True, check=True).stdout
    tocados = [linea[3:].strip() for linea in salida.splitlines() if linea.strip()]
    assert tr.undeclared_edits(tocados, forbidden=()) == [], tocados


def test_b4_dos_familias_arrastran_un_piso_permanente_no_una():
    """El opioide (nivel 2) y el asma (nivel 1) llegan deteriorados con la entrega INTACTA: su deterioro observable es
    el borde de su categoría de llegada y nada lo mueve. Las otras cuatro llegan en nivel 0, con piso 0,0.
    """
    pisos = {familia: cr.where_the_impairment_comes_from(familia) for familia in cr.FAMILIES}
    con_piso = sorted(f for f, l in pisos.items() if l["arrival_floor"] > 0.0)
    assert con_piso == ["asthma", "opioid"], con_piso
    for familia in con_piso:
        assert pisos[familia]["impairment_equals_the_arrival_floor_throughout"] is True, familia
        assert pisos[familia]["contributions_that_move"] == (), familia
    assert pisos["asthma"]["arrival_floor"] == 0.25
    assert pisos["opioid"]["arrival_floor"] == 0.50
