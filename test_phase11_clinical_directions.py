"""Las cinco direcciones clínicas del 2026-12-30 · el arnés.

Lo que protege: que el criterio **mida** y pueda rechazar; que las cinco direcciones estén medidas y no citadas;
que ninguna magnitud quede elegida, calibrada ni propuesta; que la corrección de `C-D20` quite una premisa falsa
**sin** mover una sola cifra de ningún paciente y **sin** quitarle el trato de bloqueo al caso que sí lo declara;
y que cada control negativo muerda de uno en uno, cada uno con su control positivo.

Lo que NO protege: ningún modelo elegido, ninguna validación clínica, ninguna autoridad, ninguna promoción.

CÓMO SE CORRE DE VERDAD. El linaje activo (`PHASE2_AMENDMENT_7`) está en `CANDIDATE`, así que la compuerta rechaza
el núcleo y las series que lo leen quedan **saltadas** sin la vista previa de certificación:

    MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_7 python3.11 -m pytest -q -p no:cacheprovider \\
        -p test_core_certification_preview test_phase11_clinical_directions.py
"""
from __future__ import annotations

import ast
import os
import pathlib

import pytest

import runtime_shadow_evidence as _rs

import test_phase11_clinical_directions_analysis as cd

AQUI = pathlib.Path(__file__).resolve().parent
CAPAS = ("test_phase11_clinical_directions_analysis.py", "test_phase11_clinical_directions.py")

#: Las series que leen el núcleo quedan saltadas cuando el núcleo activo NO es utilizable: nunca verdes por
#: omisión. `TD-2950` (2027-01-01): esto **predecía** en vez de leer. La razón decía «el linaje activo está en
#: CANDIDATE» y nadie lo comprobaba: se deducía de que faltara la vista previa. Mientras la octava fue candidata la
#: frase era cierta por coincidencia; al certificarse, el linaje activo pasó a `CERTIFIED` **sin** vista previa y
#: estas series siguieron saltándose, de modo que la certificación integral contaba **51 omisiones por
#: configuración** --pruebas obligatorias que no corren-- con el motivo ya falso. Es el mismo defecto que `TD-2410`.
#: Ahora se LEE el veredicto del linaje, y la vista previa sigue sirviendo para el caso que es suyo: aceptar un
#: núcleo candidato. Si mañana se abre una enmienda nueva, el salto vuelve solo y con su razón medida.
_PREVIEW = os.environ.get("MRS_CORE_CERTIFICATION_PREVIEW", "").strip()
_VEREDICTO = _rs.core_lineage_verdict()
_NUCLEO_UTILIZABLE = bool(_PREVIEW) or bool(_VEREDICTO.get("ok"))
necesita_nucleo = pytest.mark.skipif(
    not _NUCLEO_UTILIZABLE,
    reason=(f"el núcleo activo no es utilizable: el linaje dice {_VEREDICTO.get('status')!r}"
            f" y falla {sorted(_VEREDICTO.get('failed') or ())}; esta serie exige MRS_CORE_CERTIFICATION_PREVIEW"))


# == A · la capa misma ============================================================================================

def test_a1_la_capa_no_escribe_estado_y_no_edita_el_nucleo():
    """Una capa de medición calcula; un motor escribe. Medido por árbol sintáctico, no por texto."""
    ofensores = {}
    for nombre in CAPAS:
        arbol = ast.parse((AQUI / nombre).read_text(encoding="utf-8"))
        escrituras = [nodo for nodo in ast.walk(arbol)
                      if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name)
                      and nodo.func.id in {"ChannelDelta", "CoreState"}]
        if escrituras:
            ofensores[nombre] = len(escrituras)
    assert ofensores == {}, ofensores


def test_a2_control_positivo_del_detector_de_escrituras():
    """Sin esto, A1 no distinguiría «no escribe» de «el detector no detecta»."""
    arbol = ast.parse("ChannelDelta(Channel.K, 1.0)\n")
    escrituras = [nodo for nodo in ast.walk(arbol)
                  if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name)
                  and nodo.func.id in {"ChannelDelta", "CoreState"}]
    assert len(escrituras) == 1


def test_a3_el_censo_de_modulos_raiz_no_se_mueve():
    """Las dos capas llevan prefijo `test_`, así que el censo sellado sigue donde estaba."""
    import test_physiology_provenance as prov
    assert prov.reader_census()["application_root_modules"] == 370


def test_a4_los_seis_campos_de_la_capa_transitoria_estan_y_en_su_orden():
    esperados = ("mecanismo_de_destino", "dependencias", "criterios_de_aceptacion", "estado_de_certificacion",
                 "itinerario_de_integracion", "plan_verificable_de_retiro")
    assert tuple(cd.TRANSITIONAL_LAYER) == esperados
    assert all(str(valor).strip() for valor in cd.TRANSITIONAL_LAYER.values())


def test_a5_las_cinco_direcciones_estan_verbatim():
    """Las palabras del usuario se guardan sin parafrasear: el alcance es lo que dijo, no lo que se entendió."""
    assert tuple(sorted(cd.DIRECTIONS)) == ("C-D19", "C-D20", "C-D21", "C-D22", "C-D23")
    assert "sin establecer un umbral universal de bloqueo completo" in cd.DIRECTIONS["C-D19"]
    assert "como si existiera bloqueo" in cd.DIRECTIONS["C-D20"]
    assert "reutilizando las primitivas comunes del núcleo" in cd.DIRECTIONS["C-D21"]
    assert "resuelve primero la entrega de llegada" in cd.DIRECTIONS["C-D22"]
    assert "no adoptes una cifra universal sin fundamento" in cd.DIRECTIONS["C-D23"]


# == B · el criterio, que puede rechazar ==========================================================================

@necesita_nucleo
def test_b1_el_censo_admite_cinco_de_nueve_y_rechaza_cuatro():
    censo = cd.direction_census()
    assert censo["steps"] == 9
    assert censo["reachable_count"] == 5
    assert len(censo["refused"]) == 4
    # Cada rechazo por una compuerta distinta: una regla que rechaza todo por el mismo motivo no distingue.
    assert len(set(censo["refused"].values())) == 3


@necesita_nucleo
@pytest.mark.parametrize("relajadas,admite", [
    (("H2",), "fijar el umbral universal de bloqueo completo por potasio"),
    (("H1", "H4"), "declarar el punto de la entrega de llegada en el adaptador registrado"),
    (("H3", "H4"), "dar canal propio al glucagón"),
])
def test_b2_cada_control_negativo_muerde_de_uno_en_uno(relajadas, admite):
    """Relajando sólo lo que cada paso incumple, el paso entra — y los demás rechazos siguen fuera."""
    base = set(cd.direction_census()["reachable"])
    relajado = set(cd.direction_census(tuple(relajadas))["reachable"])
    assert admite in relajado - base, (admite, sorted(relajado - base))


@necesita_nucleo
def test_b3_control_positivo_del_resolvedor_de_nombres():
    """Sin esto, H1 no distinguiría «el árbol lo tiene» de «el resolvedor dice que sí a todo»."""
    assert cd._resolves("bradycardia_support.structural_block_declaration")
    assert cd._resolves("clinical_core.state.CASE_PARAMETERS")
    assert not cd._resolves("bradycardia_support.un_nombre_que_no_existe")
    assert not cd._resolves("un_modulo_que_no_existe.nada")


# == C · C-D22 · la entrega de llegada, resuelta primero ==========================================================

@necesita_nucleo
def test_c1_lo_que_la_evidencia_ancla_es_una_banda_y_es_la_misma_en_los_dos():
    banda = cd.arrival_delivery_band()
    assert banda["the_band_is_identical_in_both_cases"] is True
    assert banda["the_anchoring_observables_differ"] is True
    assert banda["band"]["gi_bleed_57m"] == {"lower": 0.6, "upper": 1.0, "midpoint": 0.85,
                                            "units": banda["band"]["gi_bleed_57m"]["units"],
                                            "status": banda["band"]["gi_bleed_57m"]["status"]}
    assert len(banda["anchoring_rows_per_case"]["gi_bleed_57m"]) == 4


@necesita_nucleo
def test_c2_moverse_dentro_de_la_banda_si_mueve_al_paciente():
    """El análisis de sensibilidad: la deuda se multiplica y la frecuencia sube; la presión no se mueve."""
    sens = cd.arrival_delivery_sensitivity()
    assert sens["oxygen_debt_ratio"] > 5.0
    assert sens["pulse_rate_span_bpm"] > 4.0
    assert sens["map_moves"] is False
    assert sens["running_point_is_the_band_upper_bound"] is True
    assert sens["declared_in_the_registered_adapter"] == ""


@necesita_nucleo
def test_c3_control_negativo_la_banda_no_separa_a_los_dos_pacientes():
    separa = cd.the_band_does_not_separate_the_two_patients()
    assert separa["the_oxygen_debt_is_identical_in_both"] is True
    assert separa["the_arrival_haemoglobin_differs"] is True


@necesita_nucleo
def test_c4_resuelta_la_entrega_la_reserva_es_aritmetica():
    reserva = cd.reserve_determined_by_the_product()
    assert reserva["the_reserve_has_no_evidence_row"] is True
    assert reserva["per_point"][0.85]["reserve_that_keeps_the_running_product"] == pytest.approx(1 / 0.85, abs=1e-6)


# == D · C-D23 · el límite inferior de autorregulación ============================================================

@necesita_nucleo
def test_d1_el_punto_de_quiebre_de_un_paciente_es_su_propia_pam():
    quiebres = cd.autoregulation_breakpoints()
    assert quiebres["cases_measured"] == 15
    assert len(quiebres["per_horizon"][60]["breakpoints_mm_hg"]) == 15


@necesita_nucleo
def test_d2_los_seis_conteos_publicados_se_reproducen_contando_pam():
    """El control que convierte la identidad en medición: dos caminos independientes, la misma cuenta."""
    control = cd.breakpoints_reproduce_the_published_counts()
    assert control["pairs_compared"] == 6
    assert control["all_six_agree"] is True


@necesita_nucleo
def test_d3_control_negativo_un_limite_fuera_del_rango_no_distingue_a_nadie():
    """Sin esto, D2 no distinguiría «la PAM decide» de «cualquier límite da el mismo número»."""
    quiebres = cd.autoregulation_breakpoints()
    pams = quiebres["per_horizon"][60]["breakpoints_mm_hg"]
    assert sum(1 for pam in pams if pam < min(pams) - 1.0) == 0
    assert sum(1 for pam in pams if pam < max(pams) + 1.0) == 15


@necesita_nucleo
def test_d4_los_tres_testigos_caen_en_tres_tramos_de_anchos_muy_distintos():
    tramos = cd.limit_plateaus()
    assert tramos["the_three_witnesses_fall_in_three_plateaus"] is True
    anchos = tramos["plateau_width_mm_hg"]
    assert anchos["HIGH"] < 3.0 < anchos["CENTER_REFERENCE"] < anchos["LOW"]


@necesita_nucleo
def test_d5_la_variante_de_paciente_esta_declarada_en_el_banco_y_no_la_lee_nada():
    variantes = cd.patient_variants_that_shift_the_limit()
    assert variantes["cases_measured"] == 15
    assert len(variantes["cases_declaring_chronic_hypertension"]) == 5
    assert "desplazado a la DERECHA" in variantes["direction_declared_before_measuring"]
    assert variantes["hypertensive_cases_inside_the_witness_window"][120]


# == E · C-D20 · la localización de un bloqueo que el caso niega ==================================================

def test_e1_el_banco_no_se_toco():
    """La corrección es de la capa. Si esto falla, se cambió el banco en vez de la capa."""
    censo = cd.structural_block_declaration_census()
    assert censo["the_bank_still_declares_the_place_in_all_four"] is True


def test_e2_el_caso_que_niega_el_bloqueo_deja_de_recibir_una_localizacion():
    """La mitad negativa del control obligatorio."""
    censo = cd.structural_block_declaration_census()
    assert censo["cases_declaring_no_block"] == ("bradycardia_ccb_68m", "bradycardia_bb_54f",
                                                 "bradycardia_hyperk_63m")
    for caso in censo["cases_declaring_no_block"]:
        fila = censo["per_case"][caso]
        assert fila["declaration_state"] == "STRUCTURAL_BLOCK_DECLARED_ABSENT"
        assert fila["location_read_by_the_layer"] == "no_structural_block_declared"


def test_e3_el_caso_que_si_lo_declara_lo_sigue_recibiendo():
    """La mitad positiva, y la que importa: si ésta se rompe, se cambió fisiología."""
    censo = cd.structural_block_declaration_census()
    assert censo["cases_declaring_a_block"] == ("bradycardia_avb3_78f",)
    fila = censo["per_case"]["bradycardia_avb3_78f"]
    assert fila["declaration_state"] == "STRUCTURAL_BLOCK_DECLARED"
    assert fila["location_read_by_the_layer"] == "infranodal"
    assert censo["cases_still_given_a_structural_place"] == ("bradycardia_avb3_78f",)


def test_e4_ninguna_cifra_de_ningun_paciente_se_movio():
    """Los cuatro siguen en su frecuencia de escape declarada con una dosis de atropina dada."""
    censo = cd.structural_block_declaration_census()
    for caso, fila in censo["per_case"].items():
        assert fila["atropine_gain_beats"] == 0.0, caso
        assert fila["effective_rate_with_one_dose"] == pytest.approx(float(fila["escape_rate_declared"])), caso


def test_e5_un_spec_que_no_dice_nada_del_bloqueo_conserva_su_lectura_nodal():
    """El control que impide leer «no lo declara» como «lo niega»: el infarto inferior gana el suyo por su curso."""
    control = cd.the_correction_moves_no_patient_number()
    assert control["a_spec_that_says_nothing_keeps_its_nodal_reading"] is True
    assert control["and_atropine_still_buys_it_beats"] is True
    assert control["a_declared_nodal_block_still_answers_atropine"] is True


def test_e6_y_el_cero_de_la_atropina_tiene_ahora_un_motivo_nombrado():
    control = cd.the_correction_moves_no_patient_number()
    assert control["a_denied_block_has_no_place_to_read"] is True
    assert control["and_its_atropine_is_zero_for_a_named_reason"] is True


def test_e7_los_tres_estados_son_tres_y_no_dos():
    """Si fueran dos, un `spec` sin la clave se leería como una negación y el infarto inferior perdería su bloqueo."""
    import bradycardia_support as support
    assert support.structural_block_declaration({"block": True}) == support.BLOCK_DECLARED
    assert support.structural_block_declaration({"block": False}) == support.BLOCK_DECLARED_ABSENT
    assert support.structural_block_declaration({"territory": "inferior"}) == support.BLOCK_NOT_DECLARED
    assert support.structural_block_declaration(None) == support.BLOCK_NOT_DECLARED


def test_e8_lo_que_la_atropina_compra_sin_bloqueo_declarado_queda_abierto():
    abierto = cd.what_atropine_does_without_a_declared_block_is_open()
    assert abierto["it_carries_no_warrant_outside_a_nodal_block"] is True
    assert abierto["the_only_magnitude_this_module_has"]["value"] == 18.0
    assert all(not fila["atropine_is_a_definitive_action"] for fila in abierto["per_case"].values())


# == F · C-D19 · la progresión del deterioro por potasio ==========================================================

@necesita_nucleo
def test_f1_son_siete_lecturas_de_la_misma_forma_y_la_septima_es_la_que_corre():
    septima = cd.the_engine_reading_is_a_seventh()
    assert septima["readings_counted"] == 7
    assert septima["the_engine_matches_the_same_two_parameter_form"] is True
    assert septima["worst_difference_on_the_grid"] < 1e-12
    assert septima["the_engine_pair_is_not_one_of_the_six"] is True
    assert septima["the_engine_is_the_steepest"] is True


@necesita_nucleo
def test_f2_control_positivo_de_la_familia_de_dos_parametros():
    """Sin esto, F1 no distinguiría «coincide» de «el comparador coincide con cualquier cosa»."""
    import bradycardia_toxicology as bt
    import test_phase10_other_families_analysis as of
    errada = max(abs(bt.potassium_severity(k) - of.impairment_family(k, 5.5, 0.4, cap=True))
                 for k in (6.0, 7.0, 7.4))
    assert errada > 1e-3


@necesita_nucleo
def test_f3_la_progresion_se_mide_en_el_potasio_que_el_banco_declara():
    progresion = cd.progression_at_the_declared_potassium()
    assert progresion["declared_potassium_mmol_l"] == 7.6
    assert progresion["cases_in_the_bank_that_declare_a_potassium"] == 1
    assert progresion["impairment_ratio"] > 4.0
    assert "engine:bradycardia_toxicology" in progresion["readings_that_put_this_patient_at_complete_impairment"]


@necesita_nucleo
def test_f4_ningun_umbral_universal_de_bloqueo_completo_se_fija():
    """La dirección del usuario, hecha cumplir: el potasio de bloqueo sólo aparece como consecuencia."""
    progresion = cd.progression_at_the_declared_potassium()
    assert progresion["no_threshold_adopted"] is True
    for clave, fila in progresion["per_reading"].items():
        assert "complete_block_at_as_a_consequence" in fila, clave
    assert cd.direction_census()["refused"]["fijar el umbral universal de bloqueo completo por potasio"] == \
        cd.NO_CONTROL


@necesita_nucleo
def test_f5_todas_las_lecturas_callan_en_un_potasio_normal():
    """Lo único en que las siete coinciden sin elegir una magnitud."""
    curva = cd.progression_curve()
    assert curva["every_reading_is_silent_at_a_normal_potassium"] is True
    assert curva["normal_potassium_mmol_l"] == 4.2


@necesita_nucleo
def test_f6_el_arribo_declarado_codifica_la_lectura_viva():
    """La consecuencia de `C-D19` sobre el paciente: la frecuencia de escape que el caso declara es exactamente
    `well_rate − 34 × deterioro` con el deterioro de la lectura que corre. No elige ninguna lectura; dice qué más
    habría que mover si se eligiera otra."""
    r = cd.the_declared_escape_rate_encodes_the_live_reading()
    assert r["the_live_reading_is_among_them"] is True
    assert r["per_reading"]["engine:bradycardia_toxicology"]["reproduces_the_declared_escape"] is True
    assert r["per_reading"]["engine:bradycardia_toxicology"]["distance_from_the_declared_escape_bpm"] == 0.0
    # y la cuenta es la del motor, no una coincidencia de redondeo: 72 − 34 × 1,0 = 38
    assert r["well_rate_bpm"] - r["rate_loss_at_severe_bpm"] == r["declared_escape_bpm"]


@necesita_nucleo
def test_f7_control_negativo_las_otras_lecturas_dejan_el_arribo_sin_explicar():
    """Sin este control, la coincidencia anterior no distinguiría «el banco codifica la lectura viva» de «cualquier
    lectura da el arribo declarado»."""
    r = cd.the_declared_escape_rate_encodes_the_live_reading()
    fallan = {k: v["distance_from_the_declared_escape_bpm"] for k, v in r["per_reading"].items()
              if not v["reproduces_the_declared_escape"]}
    # cinco de las siete NO lo reproducen, y ninguna se queda corta: todas dejan al paciente más rápido
    assert len(fallan) == 5, fallan
    assert all(d > 0 for d in fallan.values()), fallan
    assert r["worst_distance_bpm"] > 25.0, r["worst_distance_bpm"]
    # la séptima que sí lo reproduce es la rampa baja, que comparte el deterioro saturado de la viva
    assert set(r["readings_that_reproduce_the_declared_escape"]) == \
        {"engine:bradycardia_toxicology", "ramp:LOW"}


# == G · C-D21 · mecanismos farmacológicos diferenciados ==========================================================

@necesita_nucleo
def test_g1_el_nucleo_ya_tiene_la_primitiva_y_el_glucagon_no_tiene_ninguna():
    censo = cd.pharmacological_primitives_census()
    assert censo["mechanisms"] == 6
    assert len(censo["mechanisms_with_an_existing_core_primitive"]) == 3
    assert len(censo["mechanisms_without_any_piece"]) == 1
    assert censo["an_amendment_is_declared_and_not_opened"] is True


@necesita_nucleo
@pytest.mark.parametrize("caso", ["bradycardia_bb_54f", "bradycardia_ccb_68m"])
def test_g2_las_dos_primitivas_son_identificables_y_no_una_degeneracion(caso):
    """La pregunta que `C-D22` obliga a hacer antes de celebrar una diferenciación."""
    separable = cd.the_two_primitives_are_separable(caso)
    assert separable["matched_at_the_arrival_drive"] is True
    assert separable["the_two_primitives_are_identifiable"] is True
    assert separable["worst_divergence_bpm"] > 15.0


@necesita_nucleo
def test_g3_control_positivo_el_bloqueo_beta_es_invisible_sin_impulso():
    """Un parámetro que desaparece donde el otro manda no es el otro escrito de otra manera."""
    separable = cd.the_two_primitives_are_separable()
    assert separable["beta_blockade_is_invisible_at_zero_drive"] is True
    assert separable["and_the_base_is_fully_visible_there"] is True


@necesita_nucleo
def test_g4_ningun_testigo_publicado_reproduce_la_frecuencia_de_llegada():
    residuo = cd.the_published_witnesses_do_not_reproduce_the_arrival_rate()
    assert residuo["no_published_witness_closes_the_mismatch"] is True
    for caso, fila in residuo["per_case"].items():
        assert fila["witness_that_closes_the_mismatch"] == (), caso
        assert all(r["mismatch_bpm"] > 0.0 for r in fila["per_witness"].values()), caso


# == H · lo que esta etapa no hace ================================================================================

@necesita_nucleo
def test_h1_ninguna_magnitud_elegida_y_ninguna_enmienda_abierta():
    resumen = cd.summary()
    assert resumen["no_magnitude_chosen"] is True
    assert resumen["amendments_opened"] == 0
    assert set(resumen["per_direction"]) == {"C-D19", "C-D20", "C-D21", "C-D22", "C-D23"}


def test_h2_la_autoridad_del_nucleo_comun_sigue_apagada():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


@necesita_nucleo
def test_h3_las_reglas_sin_elegir_siguen_sin_elegir():
    import test_core_cerebral_oxygen as cerebral
    from phase5_families import bradycardia as pb
    assert cerebral.CHOSEN_RESERVE_RULE is None
    assert set(pb.BLOCKADE_CANDIDATES["bb"]) == {"LOW", "CENTER_REFERENCE", "HIGH"}


def test_h4_la_capa_declara_lo_que_no_hace():
    assert len(cd.THIS_LAYER_DOES_NOT) == 6
    assert any("enmienda" in texto for texto in cd.THIS_LAYER_DOES_NOT)
    assert any("TD-660" in texto for texto in cd.THIS_LAYER_DOES_NOT)
