"""La arquitectura cronotrópica de la Fase 8, fijada: ocho cantidades, invariancia, sensibilidad e itinerario.

Punto 3 del mandato del 2026-12-29. Este archivo **fija** lo que
`test_phase8_chronotropic_architecture_analysis.py` mide y lo que `phase8_chronotropic/` implementa. No mide nada por
su cuenta y no repite ninguna medición anterior: los siete pacientes vienen del arnés del punto 5 y el canal
simpático, del de la discrepancia de llegada.

LA PREMISA CORREGIDA. El canal simpático **sí existe** (FD-RATE3-02, `docs/PHASE7_ARRIVAL_RATE_DISCREPANCY.md` §2):
seis de las ocho cantidades ya tienen sitio en el núcleo, y esta etapa **cierra lo que falta y conecta las
entradas**. Lo medido de ese canal se reutiliza y no se remide.

LO QUE ESTA ETAPA NO ES. No es una Enmienda 8: `clinical_core/` **no se tocó**, ninguna concesión se re-ligó y el
candidato que se está certificando sigue intacto, lo cual se comprueba (bloque D). No es una validación clínica, no
elige ningún basal, ningún testigo, ninguna ruta y **ninguna ganancia del distress**, y no amplía ninguna autoridad.
"""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

import phase8_chronotropic as p8
import test_phase8_chronotropic_architecture_analysis as an
from phase8_chronotropic import architecture as arq
from phase8_chronotropic import insertion as ins
from phase8_chronotropic import itinerary as itin
from phase8_chronotropic import variants as var
from phase8_chronotropic import witnesses as wit

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT / "phase8_chronotropic"


# -- A. la arquitectura: ocho cantidades, inerte por omisión y sin ninguna magnitud ----------------------------
def test_a1_las_ocho_cantidades_estan_separadas_y_cada_una_tiene_su_sitio():
    """Las ocho del punto 3, cada una con su sitio declarado y ninguna cubierta dos veces."""
    assert len(p8.QUANTITIES) == 8 and len(set(p8.QUANTITIES)) == 8
    assert sorted(arq.WHERE_EACH_QUANTITY_LIVES) == sorted(p8.QUANTITIES)
    cubiertas = [q for row in itin.ITINERARY.values() for q in row["covers"]]
    assert sorted(cubiertas) == sorted(p8.QUANTITIES), cubiertas
    assert len(cubiertas) == len(set(cubiertas)), "una cantidad cubierta por dos mecanismos"


def test_a2_sin_regla_declarada_la_capa_no_afirma_nada_y_una_regla_desconocida_falla_cerrado():
    """La omisión es `None`, igual que `conduction_block_rule`: sin regla no hay lector."""
    from clinical_core.state import CoreInvariantError
    adaptador = an._migrated_adapter()
    anclas, perfil = adaptador.anchors("gi_bleed_57m", an.POINT), adaptador.profile(an.POINT)
    assert arq.BASELINE_RULE_UNSET is None and wit.CHOSEN is None and arq.CHOSEN_ROUTE is None
    apagada = arq.baseline_rate(anclas, perfil)
    assert apagada["consulted"] is False and apagada["rate_bpm"] is None and apagada["state"] is None
    assert arq.sympathetic_compensation(anclas, perfil)["bpm"] is None
    with pytest.raises(CoreInvariantError, match="no es una regla de basal"):
        arq.baseline_rate(anclas, perfil, rule="LO_QUE_SEA")
    with pytest.raises(CoreInvariantError, match="no es un testigo"):
        wit.witness_bpm("LO_QUE_SEA")
    with pytest.raises(CoreInvariantError, match="no es una ruta de compensación"):
        var.variant(adaptador, "gi_bleed_57m", an.POINT, witness="LOW", route="LO_QUE_SEA")


def test_a3_el_paquete_no_declara_NINGUNA_constante_numerica_propia():
    """«Ninguna magnitud» se comprueba sobre la fuente, no se promete en la prosa (como `test_e3` de la sexta).

    El único nombre numérico de todo el paquete es `MINUTES`, que es **cuánto dura la medición** y no una magnitud
    fisiológica: los 60 minutos con los que la Enmienda 6 midió su invariancia.
    """
    numeros = []
    for ruta in sorted(PACKAGE.glob("*.py")):
        arbol = ast.parse(ruta.read_text(encoding="utf-8"))
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Assign) and isinstance(nodo.value, ast.Constant) \
                    and isinstance(nodo.value.value, (int, float)) and not isinstance(nodo.value.value, bool):
                numeros += [f"{ruta.name}:{t.id}" for t in nodo.targets if isinstance(t, ast.Name)]
    assert numeros == ["variants.py:MINUTES"], numeros
    assert var.MINUTES == 60
    # Y los tres testigos se LEEN de la familia, no se copian: el mismo objeto, no una tupla igual.
    from clinical_core import gi_reference
    assert wit.RESTING_HR is gi_reference.RESTING_HR
    assert tuple(wit.WITNESSES.values()) == tuple(float(v) for v in gi_reference.RESTING_HR)


def test_a4_un_caso_que_solo_declara_la_observada_SIGUE_corriendo_y_su_basal_queda_DESCONOCIDO():
    """El requisito central del punto 3: ni se inventa un basal, ni el caso deja de funcionar."""
    adaptador = an._migrated_adapter()
    for caso in an.MIGRATED:
        anclas, perfil = adaptador.anchors(caso, an.POINT), adaptador.profile(an.POINT)
        basal = arq.baseline_rate(anclas, perfil, rule=arq.DECLARED_BASELINE_ONLY)
        assert basal["rate_bpm"] is None and basal["state"] == arq.NOT_DECLARED
        ejecutable = arq.executable_baseline_rate(anclas, perfil, rule=arq.DECLARED_BASELINE_ONLY)
        # Corre con la observada, y la lectura dice que ese número NO es una afirmación de basal.
        assert ejecutable["rate_bpm"] == float(anclas.hr)
        assert ejecutable["is_a_baseline_claim"] is False
        assert ejecutable["fallback"] == arq.OBSERVED_READ_AS_BASELINE
        assert ejecutable["is_a_case_declaration"] is False


def test_a5_la_parte_informada_queda_DESCONOCIDA_donde_el_nucleo_afirma_CERO():
    """El defecto, con sus cifras: cuatro de siete, y uno llega a 124 /min.

    Es el cero de la **resta**, no el del impulso: el canal existe y varía entre pacientes, y los dos ceros se
    parecen sin ser el mismo. Lo fija `test_a7`.
    """
    dicho = an.the_false_zero()
    assert dicho["patients_measured"] == 7
    assert dicho["how_many"] == 4
    assert dicho["the_core_reports_zero_compensation"] == ("acs_54m_inferior", "bradycardia_avb3_78f",
                                                           "gi_bleed_57m", "opioid_35m")
    assert dicho["and_of_those_arrive_above_the_resting_upper_bound"] == ("gi_bleed_57m",)
    # Ningún caso del banco declara su basal, y los cinco valores que aparecen son sondas sintéticas.
    assert dicho["no_case_declares_its_baseline"] is True
    assert dicho["how_many_carry_a_synthetic_probe"] == 5
    assert dicho["and_of_those_the_probe_equals_the_observed"] == ["acs_54m_inferior", "opioid_35m"]
    filas = an.quantities_over_the_patients()
    assert filas["gi_bleed_57m"]["the_core_reports_compensation_bpm"] == 0.0
    assert filas["gi_bleed_57m"]["compensation_bpm"] is None
    assert filas["gi_bleed_57m"]["observed_bpm"] == 124.0
    # Y en el bloqueo completo la diferencia NO se llama compensación: es un error de categoría.
    avb = filas["bradycardia_avb3_78f"]
    assert avb["rhythm_code"] == "complete_av_block" and avb["escape_bpm"] == 30.0
    assert avb["observed_bpm"] == 32.0 and avb["baseline_state"] == arq.NOT_DECLARED
    assert avb["compensation_bpm"] is None and avb["conduction_rule_consulted"] is True
    assert "no son el mismo" in dicho["and_it_is_not_the_channel"]


def test_a6_el_ritmo_la_conduccion_y_el_escape_se_LEEN_de_la_sexta_y_no_se_reimplementan():
    """La reutilización, comprobada: el factor de gasto y el escape de referencia salen del núcleo, no de aquí."""
    from clinical_core import collapse_architecture, conduction
    adaptador = an._adapter(an.CONDUCTION_FAMILY)
    anclas, perfil = adaptador.anchors("bradycardia_avb3_78f", "midpoint"), adaptador.profile("midpoint")
    leido = arq.conduction_and_escape(anclas, perfil)
    assert leido["conduction"]["impairment"] == conduction.STRUCTURAL_BLOCK_DECLARED == 1.0
    assert leido["escape_rate"]["reference_when_undeclared"] == float(collapse_architecture.AVB.rate_bpm)
    assert leido["rhythm"]["output_factor"] == float(collapse_architecture.AVB.output_factor) == 0.5
    assert leido["governs_the_baseline"] is True
    # Y la reserva se lee de la Enmienda 4, que ningún caso del banco declara.
    reserva = arq.chronotropic_reserve(anclas, perfil, anclas.hr)
    assert reserva["state"] == arq.NOT_DECLARED and reserva["is_the_patient_own"] is False


def test_a7_el_canal_simpatico_SI_existe_y_esta_etapa_no_construye_otro():
    """La premisa corregida, **reutilizada** de la medición de la discrepancia y no vuelta a medir."""
    canal = an.the_channel_exists()
    assert canal["measured_by"] == "test_arrival_rate_discrepancy_analysis.sympathetic_channel"
    assert canal["the_drive_varies_between_patients"] is True
    assert canal["asthma_drive_is_zero"] is True
    assert canal["no_case_declares_a_chronotropic_reserve"] is True
    assert canal["no_case_declares_a_respiratory_distress"] is True
    # Y la lectura de esta capa nombra el canal del núcleo, no uno propio.
    assert arq.PROVENANCE["sympathetic_compensation"].startswith("THE_CHANNEL_IS_THE_CORE_OWN")
    assert "aux.sympathetic_drive" in arq.WHERE_EACH_QUANTITY_LIVES["sympathetic_compensation"]


def test_a8_las_TRES_cantidades_que_hoy_se_presentan_como_una_estan_separadas_y_discrepan():
    """La separación que esta etapa añade, con las cifras: 52,0 /min en el asma y 36,4 /min en la embolia."""
    tres = an.the_three_compensations()
    filas = tres["per_case"]
    assert tres["largest_disagreement_bpm"] == 52.0
    asma = filas["asthma_49m"]
    assert asma["reported_share_bpm"] == 52.0
    assert asma["physiological_drive"] == 0.0
    assert asma["increment_that_reaches_the_rate_bpm"] == 0.0
    assert asma["mismatch_bpm"] == -52.0 and asma["they_agree"] is False
    embolia = filas["pulmonary_embolism_61m"]
    assert abs(embolia["physiological_drive"] - 0.6315) < 1e-3
    assert abs(embolia["increment_that_reaches_the_rate_bpm"] - 15.643) < 1e-3
    assert abs(embolia["mismatch_bpm"] + 36.357) < 1e-3
    # El único que «coincide» lo hace porque su basal es la observada: las tres valen cero a la vez.
    gi = filas["gi_bleed_57m"]
    assert (gi["reported_share_bpm"], gi["physiological_drive"], gi["mismatch_bpm"]) == (0.0, 0.0, 0.0)
    assert len(tres["they_disagree_in"]) == 6


def test_a9_lo_que_falta_es_la_ENTRADA_y_no_el_canal():
    """Las dos entradas que la taquicardia del asma necesitaría están UNSET en los siete perfiles medidos."""
    inventario = an.drive_input_inventory()
    assert inventario["how_many_patients"] == 7
    assert inventario["unset_in_every_patient"] == ("respiratory_distress", "systemic_stress")
    assert "no una constante del modelo" in inventario["what_it_means"]
    assert "ASTHMA_HEART_RATE_DOES_NOT_TRACK_OBSTRUCTION" in inventario["and_the_literature_forbids"]
    # Y el asma tiene la ganancia del déficit agudo VIVA y el impulso en cero: el canal no es el problema.
    asma = inventario["per_case"]["asthma_49m"]
    assert "acute_deficit" in asma["gains_live"]
    assert asma["arrival_stimuli_all_zero"] is True


# -- B. la invariancia, medida sobre pacientes ----------------------------------------------------------------
def test_b1_los_dos_pacientes_de_la_familia_migrada_corren_IDENTICO_con_el_lector_de_esta_capa():
    """61 derivadas, 61 estados y el mismo digesto, fila por fila, con el respaldo nombrado puesto.

    A diferencia de las Enmiendas 6 y 7 el digesto **no** se mueve, y aquí eso es lo correcto: el digesto cubre el
    perfil y el perfil no ganó ningún campo, porque esta etapa no edita `clinical_core/`.
    """
    filas = an.invariance()
    assert sorted(filas) == sorted(an.MIGRATED)
    for caso, fila in filas.items():
        assert fila["rows"] == fila["states"] == 61, caso
        assert fila["identical_with_the_rule_unset"] is True, caso
        assert fila["identical_with_the_named_fallback"] is True, caso
        assert fila["the_digest_does_not_move"] is True, caso


def test_b2_y_la_comparacion_mide_algo_un_basal_puesto_SI_mueve_el_curso():
    """Un digesto que no se mueve sólo prueba algo si un cambio real sí lo movería: 124 -> 80 y 112 -> 80."""
    filas = an.invariance()
    assert filas["gi_bleed_57m"]["committed_arrival_hr"] == 124.0
    assert filas["gi_bleed_72f"]["committed_arrival_hr"] == 112.0
    for caso, fila in filas.items():
        assert fila["a_declared_baseline_does_move_the_course"] is True, caso
        assert fila["moved_arrival_hr"] == 80.0, caso


# -- C. la sensibilidad: tres testigos, tres rutas, ninguno elegido -------------------------------------------
def test_c1_la_ruta_que_no_conduce_deja_la_frecuencia_EXACTAMENTE_en_el_basal():
    """Es lo que el núcleo hace hoy con los pacientes cuyas anclas ya traen una intrínseca: la llegada se pierde."""
    filas = an.sensitivity()
    for caso in an.MIGRATED:
        for testigo in wit.WITNESS_NAMES:
            fila = filas[(caso, testigo, arq.REPORTED_NOT_CONDUCTED)]
            assert fila["hr_at_0"] == fila["probe_bpm"], (caso, testigo)
            assert fila["hr_at_60"] == fila["probe_bpm"], (caso, testigo)
            assert fila["residual_at_0"] == fila["probe_bpm"] - fila["observed_arrival_hr"]


def test_c2_conducida_vuelve_a_la_llegada_y_lo_que_falta_es_la_SATURACION_que_ya_existe():
    """Con la respuesta cronotrópica ya ADOPTADA (25 /min por unidad) el residuo es la tanh del propio núcleo.

    Cifras medidas sobre `gi_bleed_57m`, observada 124 /min: 118,120 / 121,102 / 123,213 con los testigos 60 / 80 /
    100, y el residuo se achica al subir el testigo, porque la saturación muerde menos cuanto menor es el incremento.
    """
    filas = an.sensitivity()
    esperado = {("gi_bleed_57m", "LOW"): 118.120, ("gi_bleed_57m", "CENTER_REFERENCE"): 121.102,
                ("gi_bleed_57m", "HIGH"): 123.213, ("gi_bleed_72f", "LOW"): 108.724,
                ("gi_bleed_72f", "CENTER_REFERENCE"): 110.842, ("gi_bleed_72f", "HIGH"): 111.899}
    for (caso, testigo), valor in esperado.items():
        fila = filas[(caso, testigo, arq.CONDUCTED_AND_DECAYING)]
        assert abs(fila["hr_at_0"] - valor) < 1e-3, (caso, testigo, fila["hr_at_0"])
        # el incremento sin saturar es exactamente la compensación: la respuesta es la ya adoptada
        assert abs(fila["unconstrained_bpm"] - fila["compensation_bpm"]) < 1e-9
        assert fila["saturated_bpm"] < fila["unconstrained_bpm"], "la tanh tiene que morder"
        assert fila["hr_at_0"] < fila["observed_arrival_hr"], "y nunca por encima de la observada"
    for caso in an.MIGRATED:
        residuos = [abs(filas[(caso, t, arq.CONDUCTED_AND_DECAYING)]["residual_at_0"]) for t in wit.WITNESS_NAMES]
        assert residuos == sorted(residuos, reverse=True), (caso, residuos)


def test_c3_el_hallazgo_clinico_con_la_tau_del_nucleo_la_taquicardia_NO_TRATADA_se_resuelve_sola():
    """La constante de tiempo no hay que inventarla: el núcleo ya declara 15 min, y con ella el curso es falso.

    `gi_bleed_57m` llega a 124 y, sin ninguna intervención, el modelo lo deja en 80,806 /min al minuto 60.
    """
    dicho = an.the_clinical_finding()
    for caso, fila in dicho["with_the_core_own_tau"].items():
        assert fila["tau_min"] == 15.0, caso
        assert fila["hr_at_60"] < fila["hr_at_0"], caso
        assert abs(fila["hr_at_60"] - {"gi_bleed_57m": 80.806, "gi_bleed_72f": 80.586}[caso]) < 1e-3, caso
    # Y la variante que la sostiene no necesita constante, pero afirma permanencia sin mecanismo.
    filas = an.sensitivity()
    sostenida = filas[("gi_bleed_57m", "CENTER_REFERENCE", arq.CONDUCTED_AND_PERSISTENT)]
    assert sostenida["hr_at_0"] == sostenida["hr_at_60"]
    assert arq.CONDUCTED_AND_PERSISTENT.endswith("WITHOUT_A_SUSTAINING_CAUSE")


def test_c4_el_impulso_llega_a_la_frecuencia_y_NO_a_la_presion_y_eso_lo_prohibe_el_nucleo():
    """No es un cero de este perfil: `pressure_tone.FORBIDDEN` nombra el impulso, la frecuencia y la intrínseca."""
    dicho = an.what_the_drive_reaches()
    assert set(dicho["the_pressure_domain_may_not_read"]) == {"sympathetic_drive", "rate_bpm",
                                                              "intrinsic_sinus_rate"}
    assert dicho["measured_pressure_moved_in_any_conducted_run"] is False


def test_c5_ningun_testigo_esta_elegido_y_el_tope_de_la_banda_es_de_la_familia():
    assert wit.CHOSEN is None and arq.CHOSEN_ROUTE is None
    assert wit.WITNESS_NAMES == ("LOW", "CENTER_REFERENCE", "HIGH")
    adaptador = an._migrated_adapter()
    anclas = adaptador.anchors("gi_bleed_57m", an.POINT)
    for nombre in wit.WITNESS_NAMES:
        sonda = wit.probe_baseline_bpm(anclas, nombre)
        assert sonda["the_band_cap_bit"] is False, "a 124 /min ningún testigo del reposo llega al tope"
        assert sonda["probe_bpm"] == wit.WITNESSES[nombre]
    # Y en una llegada bradicárdica el tope SÍ muerde y el basal colapsa sobre la observada.
    bradi = an._adapter(an.CONDUCTION_FAMILY).anchors("bradycardia_ccb_68m", "midpoint")
    alto = wit.probe_baseline_bpm(bradi, "HIGH")
    assert alto["the_band_cap_bit"] is True and alto["collapses_onto_the_observed_rate"] is True
    assert alto["probe_bpm"] == float(bradi.hr) == 38.0


# -- D. la inserción candidata: declarada, probada y NO aplicada ----------------------------------------------
def test_d1_la_insercion_vuelve_byte_a_byte_y_NO_esta_aplicada():
    """La reversión se **prueba** contra el SHA del archivo vivo, como hacen la sexta y la séptima."""
    pruebas = ins.proofs()
    assert sorted(pruebas) == ["clinical_core/derived.py"]
    for nombre, prueba in pruebas.items():
        assert prueba["anchors_unique"] is True, nombre
        assert prueba["round_trips_byte_for_byte"] is True, nombre
        assert prueba["the_insertion_grows_the_file"] is True, nombre
        assert prueba["measured_against_matches"] is True, f"{nombre}: el archivo vivo no es el que se midió"
        assert prueba["is_applied_on_disk"] is False, f"{nombre}: la etapa no abre la enmienda"
    assert ins.STATUS == "DECLARED_NOT_APPLIED"
    assert ins.new_files_exist() == {"clinical_core/chronotropic_architecture.py": False}


def test_d2_lo_que_abrir_la_Enmienda_8_exigiria_leido_de_las_concesiones_vivas():
    """No es un recuerdo de un documento: se lee de `runtime_pressure_grant` y `runtime_ne_grant`."""
    dicho = ins.what_opening_it_would_require()
    assert dicho["the_live_lineage_last_member"] == "PHASE2_AMENDMENT_7"
    relig = dicho["the_sixth_relinking"]
    assert relig["pressure_grant"]["today"] == "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V11"
    assert relig["pressure_grant"]["names_core"] == "PHASE2_AMENDMENT_7"
    assert relig["pressure_grant"]["would_need"] == "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V12"
    assert relig["norepinephrine_grant"]["today"] == "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V9"
    assert relig["norepinephrine_grant"]["would_need"] == "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V10"


def test_d3_el_candidato_que_se_esta_certificando_sigue_INTACTO():
    """La prohibición del encargo, comprobada: el árbol vivo sigue siendo el de la séptima, y su registro también."""
    import json

    import runtime_shadow as rs
    from clinical_core import amendment_7 as a7
    assert rs.CORE_LINEAGE[-1].version_id == "PHASE2_AMENDMENT_7"
    assert a7.amended_core_digest_now() == rs.CORE_LINEAGE[-1].digest, \
        "el digesto del árbol vivo se movió: alguien editó `clinical_core/`"
    registro = json.loads((ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_7.json").read_text(encoding="utf-8"))
    assert registro["amendment"] == "PHASE2_AMENDMENT_7"
    assert registro["certification"]["status"] == "CANDIDATE"
    assert registro["certification"]["certified_core_digest"] is None
    # Y la autoridad sigue sin ampliarse.
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


# -- E. el itinerario de integración (punto 8) ----------------------------------------------------------------
def test_e1_cada_mecanismo_tiene_su_itinerario_y_ninguno_llega_al_uso_efectivo():
    assert itin.STAGES == ("IMPLEMENTED_IN_THE_LAYER", "VERIFIED_ON_PATIENTS", "CERTIFIED", "IN_EFFECTIVE_USE",
                           "TRANSITIONAL_LAYER_RETIRED")
    assert itin.problems() == []
    for mecanismo in itin.ITINERARY:
        assert itin.reached(mecanismo, "IMPLEMENTED_IN_THE_LAYER") is True, mecanismo
        assert itin.reached(mecanismo, "IN_EFFECTIVE_USE") is False, mecanismo
        assert itin.reached(mecanismo, "TRANSITIONAL_LAYER_RETIRED") is False, mecanismo
    assert itin.stage_of("CHRONOTROPIC_BASELINE_SEPARATION") == "VERIFIED_ON_PATIENTS"
    assert itin.stage_of("RHYTHM_CONDUCTION_AND_ESCAPE") == "CERTIFIED"
    assert "SYMPATHETIC_COMPENSATION_ARRIVAL_INPUT" in itin.ITINERARY, "la entrada, no el canal"
    entrada = itin.ITINERARY["SYMPATHETIC_COMPENSATION_ARRIVAL_INPUT"]
    assert "distress_to_sympathetic_gain" in entrada["next_condition"]
    assert "PROHÍBE" in entrada["next_condition"]
    texto = " ".join(itin.NEVER_GRANTED_BY_THIS_ITINERARY)
    assert "autoridad" in texto and "piloto" in texto and "residente" in texto


def test_e2_el_analisis_no_encuentra_ningun_problema_y_dice_lo_que_NO_hace():
    assert an.problems() == []
    no_hace = " ".join(an.what_this_does_not_do())
    assert "no edita `clinical_core/`" in no_hace
    assert "no elige un basal" in no_hace
    assert "COMMON_CORE_RUNTIME_AUTHORITY" in no_hace


# -- F. aislamiento: el paquete es de sólo desarrollo ---------------------------------------------------------
def test_f1_el_paquete_esta_declarado_como_de_solo_desarrollo():
    """La exención no se regala: está declarada y la guarda de aislamiento la mide por su cuenta."""
    import test_shadow_core_isolation as aislamiento
    assert "phase8_chronotropic" in aislamiento.DEVELOPMENT_ONLY_PACKAGES
    assert (PACKAGE / "__init__.py").exists()
    lectores = sorted(path.relative_to(ROOT).as_posix() for path in ROOT.rglob("*.py")
                      if path.relative_to(ROOT).parts[0] not in {".venv", ".claude", "phase8_chronotropic"}
                      and not path.name.startswith("test_")
                      and "phase8_chronotropic" in path.read_text(encoding="utf-8"))
    assert lectores == [], lectores
