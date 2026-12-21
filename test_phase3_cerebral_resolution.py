"""Enmienda 5 · FD-A5-04: lo que miden las seis direcciones resueltas, sobre las SEIS familias y los OCHO casos.

Lo que protege: que las tres referencias estén separadas y que un basal no declarado se diga en vez de inventarse; que
las dos cargas cerebrales sean comparables y que la composición no cuente dos veces; que la lectura difusiva use UNA
sola referencia; que la PaO2 del arribo salga de la gasometría escrita y no de la FiO2; que el sesgo de medición no
escriba fisiología; y que las tres reglas de reserva se comparen por varios criterios y no por la monotonía sola.

Lo que NO protege: nada está elegido ni calibrado, ningún corte del núcleo se movió, `clinical_core/` no se tocó y
nada de esto escribe el `consciousness_level` de nadie ni aparece en ninguna pantalla.

LA COMPUERTA. La Enmienda 5 está abierta y el linaje rechaza el núcleo activo (`CANDIDATE`), que es su estado
declarado. El portón de abajo es una FIXTURE y no un `pytestmark`, a propósito: las marcas de salto se evalúan ANTES
de que la vista previa de certificación instale su parche, así que un `skipif` de módulo se salta incluso con la vista
previa puesta. Con fixture, estas pruebas CORREN con

    MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5 python3 -m pytest -q -p test_core_certification_preview \
        test_phase3_cerebral_resolution.py

y se SALTAN sin ella.
"""
from __future__ import annotations

import dataclasses

import pytest

import runtime_shadow_evidence as _lineage
import test_core_bidirectional_consciousness as bidirectional
import test_core_cerebral_oxygen as cerebral
import test_core_cerebral_resolution as res

_CASES: dict = {}
_RESCUE: dict = {}


@pytest.fixture(autouse=True)
def _lineage_gate():
    """El portón del linaje, evaluado cuando la vista previa ya está instalada (ver el encabezado)."""
    if not _lineage.core_lineage_ok():
        pytest.skip("the lineage gate refuses the active core, which is the declared state of an amendment under "
                    "certification and not a defect: run with MRS_CORE_CERTIFICATION_PREVIEW and the preview plugin")


def case(name: str):
    """Un caso comprometido, montado una sola vez por sesión (cada montaje corre un curso entero del motor)."""
    if name not in _CASES:
        _CASES[name] = res.committed_case(name)
    return _CASES[name]


def rescue(case_id: str):
    """El rescate tardío de una de las dos hemorragias, con las anclas del candidato integrado de GI."""
    if case_id not in _RESCUE:
        _RESCUE[case_id] = bidirectional.late_rescue_states(case_id)
    return _RESCUE[case_id]


def neutral(*, fio2: float = 1.0):
    states, anchors, profile = res.neutral_case(fio2=fio2)
    return states[0], anchors, profile


def room_air():
    """El paciente de FD-A5-04 con el oxígeno retirado: SpO2 97 -> 73,3."""
    state, anchors, profile = neutral()
    return dataclasses.replace(state, fio2=0.21), anchors, profile


# -- A. qué es, y qué sigue sin elegirse ------------------------------------------------------------------------------
def test_a1_declara_las_seis_direcciones_resueltas_y_nada_elegido():
    said = res.statement()
    assert set(said["faculty_directions"]) == {"1_REFERENCE", "2_COMPOSITION", "3_DIFFUSIVE", "4_DISSOLVED_OXYGEN",
                                               "5_MEASUREMENT", "7_RESERVE"}
    # Lo que el docente adoptó como punto de partida, que NO es lo mismo que elegido.
    assert said["initial_candidates"] == {"magnitude_reference": "PHYSIOLOGICAL_BASELINE",
                                          "evolution_reference": "ENCOUNTER_ARRIVAL",
                                          "composition_rule": "WORST_OF_BOTH",
                                          "diffusive_variant": "END_CAPILLARY_PO2",
                                          "reserve_rule": "GRADED_SHARED_RESERVE"}
    assert all(value is None for value in said["chosen"].values())
    assert said["clinically_approved"] is False and said["edits_the_core"] is False
    assert said["writes_the_core_level"] is False and said["moves_any_core_threshold"] is False
    # Y el predecesor no se tocó: este módulo lo LEE.
    assert said["predecessor"] == "CEREBRAL_OXYGEN_CANDIDATE_V1" == cerebral.CANDIDATE_ID


def test_a2_todo_lo_que_no_se_representa_falla_cerrado():
    state, anchors, profile = room_air()
    for call in (lambda: res.end_capillary(state, anchors, profile, reference="SOMETHING"),
                 lambda: res.end_capillary(state, anchors, profile, av_witness="SOME"),
                 lambda: res.end_capillary(state, anchors, profile, critical_witness="SOME"),
                 lambda: res.extraction_ceiling(profile, av_witness="SOME"),
                 lambda: res.baseline_saturation(anchors, witness="SOME"),
                 lambda: res.observed_from_physiological(90.0, witness="SOME"),
                 lambda: res.physiological_from_observed(90.0, witness="SOME"),
                 lambda: res.insult_state(state, anchors, "SEPSIS", 1.0),
                 lambda: res.composed_burden(state, anchors, profile, rule="AVERAGE"),
                 lambda: res.committed_case("pneumonia"),
                 lambda: res.authored_arrival_gas("not_a_case")):
        with pytest.raises(res.NotPartOfThisCandidate):
            call()


# -- B. D1: tres referencias, y el basal que nadie declara -------------------------------------------------------------
def test_b1_ningun_caso_comprometido_declara_su_basal_desde_el_caso():
    """La regla dura del mandato, medida: no hay un solo campo de basal con procedencia `explicit_case`."""
    rows = {}
    for name in res.COMMITTED_CASES:
        states, anchors, profile = case(name)
        rows[name] = res.baseline_declaration(anchors)
    for name, row in rows.items():
        assert row["declared_by_the_case"] == [], name          # ni uno
        assert row["verdict"] == "BASELINE_FROM_A_SYNTHETIC_PROBE", name
        assert row["baseline_saturation"] is None and row["baseline_haemoglobin"] is None, name
    # Y el arribo neutro sintético no declara NADA en absoluto: sus diez campos están en su valor neutro.
    _, anchors, _ = neutral()
    bare = res.baseline_declaration(anchors)
    assert bare["verdict"] == "BASELINE_NOT_DECLARED"
    assert len(bare["undeclared"]) == 10 and bare["from_a_synthetic_probe"] == []
    # Un valor neutro NO es un basal sano, y está escrito donde se lee.
    assert "NO es evidencia de un basal sano" in res.CHRONIC_DISEASE_IS_NOT_A_HEALTHY_BASELINE


def test_b2_la_saturacion_habitual_no_existe_y_la_lectura_basal_falla_cerrado():
    for name in ("gi_bleed_57m", "opioid_35m", "pulmonary_edema"):
        states, anchors, profile = case(name)
        said = res.baseline_saturation(anchors)
        assert said["value"] is None and said["status"] == "NOT_DECLARED", name
        assert said["arrival_observation"] == float(anchors.spo2), name
        # La lectura anclada al basal no se calcula sin ese dato: se dice que falta.
        with pytest.raises(res.NotPartOfThisCandidate):
            res.end_capillary(states[0], anchors, profile, reference=res.PHYSIOLOGICAL_BASELINE)
        # Y con un testigo, la lectura queda marcada como suposición de sensibilidad, nunca como declarada.
        with_witness = res.end_capillary(states[0], anchors, profile, reference=res.PHYSIOLOGICAL_BASELINE,
                                         baseline_sao2=res.BASELINE_SATURATION_WITNESSES["CENTER_REFERENCE"])
        assert with_witness["baseline_saturation_assumed"] is True
    # La descomposición dice qué parte del basal es calculable y cuál no: el índice sí, el contenido no.
    said = res.statement()["baseline_decomposition"]
    assert said["delivery_index"]["status"] == "COMPUTABLE"
    assert said["arterial_saturation"]["status"] == "NOT_DECLARED"
    assert said["haemoglobin"]["status"] == "NOT_DECLARED"
    assert said["mean_arterial_pressure"]["status"] == "NOT_DECLARED"


def test_b3_la_magnitud_contra_el_basal_y_la_evolucion_contra_el_arribo_son_dos_lecturas():
    """Las dos referencias del mandato, sobre la hemorragia con rescate tardío: una da magnitud, otra respuesta."""
    states, anchors, profile = rescue("gi_bleed_57m")
    arrival = res.deficit_magnitude(states[0], anchors, profile)
    worst = res.deficit_magnitude(states[120], anchors, profile)
    # La MAGNITUD: al llegar ya le falta el 15 % de su demanda, y al minuto 120 el 43,8 %.
    assert arrival["delivery_index"] == 0.85 and arrival["deficit_fraction_of_demand"] == 0.15
    assert worst["delivery_index"] == 0.561565 and worst["deficit_fraction_of_demand"] == 0.438435
    assert arrival["reference"] == res.PHYSIOLOGICAL_BASELINE
    # La EVOLUCIÓN: vale 1 al llegar por definición, así que no puede expresar ese 15 % — y no pretende hacerlo.
    evolution = res.evolution_since_arrival(states, anchors, profile, minutes=(0, 60, 120, 150, 300))
    assert evolution["arrival_is_one_by_construction"] is True
    assert evolution["worst_arrival_referenced"] == 0.660665
    assert evolution["change_since_arrival"] == 0.233228
    # Y la RESPUESTA a la intervención, que es la tercera pregunta: la transfusión del minuto 120 sube la entrega
    # relativa al arribo 0,5527 en treinta minutos.
    response = res.intervention_response(states, anchors, profile, at_minute=120)
    assert response["before"] == 0.660665 and response["after"] == 1.21341
    assert response["response"] == 0.552744 and response["improved"] is True


def test_b4_en_el_segundo_caso_de_gi_la_coordenada_del_arribo_no_se_dispara_nunca():
    """Lo que la medición sobre `gi_bleed_72f` contradice: el retraso de 47 minutos no es un retraso, es un silencio.

    V1 midió 47 minutos de retraso sobre `gi_bleed_57m`. Sobre el SEGUNDO caso, que nunca se había recorrido, la
    rampa referida al arribo NO deja de valer cero en los 301 minutos, mientras la referida al basal se dispara al
    minuto 60: la normalización no retrasa el inicio, lo suprime.
    """
    states, anchors, profile = rescue("gi_bleed_72f")
    onset = cerebral.onset_minute(states, anchors, profile)
    assert onset["baseline_referenced"] == 60
    assert onset["arrival_referenced"] is None
    assert "delay_minutes" not in onset
    # Y es porque su peor minuto queda por encima del corte central, a 0,0218 de él.
    evolution = res.evolution_since_arrival(states, anchors, profile, minutes=range(0, 301, 10))
    assert evolution["worst_arrival_referenced"] == 0.771825
    assert round(evolution["worst_arrival_referenced"] - 0.75, 6) == 0.021825
    # La magnitud, en cambio, sí la ve: al minuto 120 le falta el 34,4 % de su demanda.
    assert res.deficit_magnitude(states[120], anchors, profile)["deficit_fraction_of_demand"] == 0.343949


def test_b5_el_producto_esta_identificado_y_el_reparto_no_que_es_otra_cosa():
    """Las dos parametrizaciones del mismo caso, y qué de ellas es físico y qué es sólo un reparto.

    Parecían dos basales distintos (0,34 contra 0,85). No lo son: `blood_anchors.setup` divide la razón de llegada
    por la reserva y el núcleo escribe el motivo —«sólo reserva x arrival_delivery_ratio llega a D y al déficit»—,
    así que el producto es 0,85 en las dos y el déficit al llegar es 0,15 en las dos. Lo que NO coincide es el
    múltiplo de extracción que el tejido necesita (2,94 contra 1,18 veces la normal), y la PO2 del extremo capilar
    depende de ese múltiplo. Una lectura de gradiente capilar lee, por tanto, algo que el núcleo no identifica.
    """
    _, family_anchors, family_profile = case("gi_bleed_57m")
    _, candidate_anchors, candidate_profile = rescue("gi_bleed_57m")
    assert round(float(family_anchors.arrival_delivery_ratio), 2) == 0.34
    assert float(candidate_anchors.arrival_delivery_ratio) == 0.85
    assert float(family_anchors.arrival_oxygen_debt) == 20.0 and float(candidate_anchors.arrival_oxygen_debt) == 120.0
    assert family_anchors.reference_preload_fraction is None
    assert float(candidate_anchors.reference_preload_fraction) == 0.7
    # Y los perfiles tampoco coinciden en la reserva de extracción, que es el techo de extracción de D3.
    assert float(family_profile.oxygen_extraction_reserve) == 2.5
    assert float(candidate_profile.oxygen_extraction_reserve) == 1.0
    # Pero el PRODUCTO sí coincide, y con él el déficit: es el mismo paciente con otro reparto.
    family_states, _, _ = case("gi_bleed_57m")
    candidate_states, _, _ = rescue("gi_bleed_57m")
    family = res.extraction_multiple(family_states[0], family_anchors, family_profile)
    candidate = res.extraction_multiple(candidate_states[0], candidate_anchors, candidate_profile)
    assert family["product_reserve_times_index"] == candidate["product_reserve_times_index"] == 0.85
    assert family["unmet_demand"] == candidate["unmet_demand"] == 0.15
    # Lo que NO coincide es el múltiplo de extracción, del que depende la PO2 del extremo capilar.
    assert family["multiple_needed"] == 2.941176 and candidate["multiple_needed"] == 1.176471
    assert family["fits_in_the_declared_reserve"] is False and candidate["fits_in_the_declared_reserve"] is False
    assert "NO identifica" in res.PRODUCT_IS_IDENTIFIED_THE_SPLIT_IS_NOT
    # Las dos se declaran como lo que son, y ninguna como dato del caso.
    for anchors in (family_anchors, candidate_anchors):
        assert res.baseline_declaration(anchors)["declared_by_the_case"] == []
    assert set(res.GI_PARAMETERISATIONS) == {"CORE_FAMILY_SETUP", "GI_DEVELOPMENT_CANDIDATE"}


# -- C. D2: comparables, y sin contar dos veces -------------------------------------------------------------------------
@pytest.mark.parametrize("name", res.COMMITTED_CASES)
def test_c1_las_dos_cargas_son_comparables_en_las_seis_familias(name):
    states, anchors, profile = case(name)
    said = res.comparability(states, anchors, profile)
    assert said["comparable"] is True, (name, said["checks"])
    assert all(said["checks"].values()), (name, said["checks"])
    # La comprobación que importa: las dos valen CERO en la referencia del propio paciente al llegar.
    assert said["parts_at_arrival"] == {cerebral.CONVECTIVE: 0.0, cerebral.DIFFUSIVE: 0.0}, name
    # Y el sentido, que se informa aparte: la parte convectiva puede BAJAR al desaturar, y en una de las ocho lo hace.
    falls = said["parts_that_fall"]
    assert falls == ([cerebral.CONVECTIVE] if name == "gi_bleed_72f" else []), (name, falls)
    if falls:
        assert said["parts"][cerebral.CONVECTIVE] == 0.169096
        assert said["parts_desaturated_15_points"][cerebral.CONVECTIVE] == 0.054618
        assert said["parts_desaturated_15_points"][cerebral.DIFFUSIVE] == 0.882606


def test_c2_la_suma_cuenta_dos_veces_y_el_maximo_no_la_cuenta_ninguna():
    """La inflación medida sobre el caso donde las dos partes son distintas de cero a la vez."""
    states, anchors, profile = case("gi_bleed_72f")
    said = res.double_counting(states[-1], anchors, profile)
    assert said["both_parts_nonzero"] is True
    assert said["parts"] == {cerebral.CONVECTIVE: 0.169096, cerebral.DIFFUSIVE: 0.545114}
    assert said["worst_of_both"] == 0.545114 and said["sum_bounded_at_one"] == 0.71421
    assert said["inflation_of_the_sum"] == 0.169096
    # Y el criterio no es nuestro: es el que el núcleo certificado ya aplica a sus seis señales.
    assert "systemic_acute_brain_stress" in said["why_not_a_sum"]
    assert said["sum_is_declared_rejected"] is True
    from clinical_core import encephalopathy as en
    assert en.systemic_acute_brain_stress({"a": 0.4, "b": 0.3}) == 0.4        # el máximo, no 0,7
    # En este caso la doble cuenta no cruza una categoría; eso no la hace inocua, y la lectura lo dice con el número.
    assert said["level_worst_of_both"] == said["level_of_the_sum"] == 2


def test_c3_lo_compartido_y_lo_no_compartido_de_las_dos_lecturas_esta_declarado():
    said = res.double_counting(*room_air())
    assert said["shared_inputs"] == ["arterial_saturation", "haemoglobin", "flow"]
    assert "mean_arterial_pressure" in said["not_shared"][cerebral.CONVECTIVE]
    assert "metabolic_demand" in said["not_shared"][cerebral.DIFFUSIVE]
    # Las tres reglas de V1 siguen ahí y la suma NO es una de ellas.
    assert set(cerebral.CEREBRAL_COMPOSITION_RULES) == {"WORST_OF_BOTH", "BOTH_REQUIRED", "CONVECTIVE_ONLY"}
    assert res.SUM_OF_BOTH not in cerebral.CEREBRAL_COMPOSITION_RULES


# -- D. D3: una sola referencia, y el techo de extracción del propio núcleo ---------------------------------------------
def test_d1_la_lectura_de_v1_mezcla_dos_referencias_y_eso_se_ve_al_llegar():
    """El defecto que la medición cross-familia encontró, reproducido con sus ocho números.

    V1 toma el límite normal de la SpO2 del ARRIBO y la extracción del índice BASAL. Con
    `arrival_delivery_ratio` 0,34 eso da 1,0 ya al minuto 0, en los cuatro pacientes que llegan en el nivel 0; y con
    1,0 da 0,0 incluso en los que llegan con SpO2 80 y 81, dos de ellos ya en el nivel 2 de consciencia.
    """
    saturated, silent = [], []
    for name in res.COMMITTED_CASES:
        states, anchors, profile = case(name)
        v1 = cerebral.diffusive_shortfall_end_capillary(states[0], anchors, profile)["diffusive_shortfall"]
        (saturated if v1 == 1.0 else silent).append((name, v1, float(anchors.spo2),
                                                     round(float(anchors.arrival_delivery_ratio), 2),
                                                     int(anchors.consciousness_level)))
    assert sorted(n for n, *_ in saturated) == ["acs", "gi_bleed_57m", "gi_bleed_72f", "pulmonary_embolism"]
    assert all(adr == 0.34 for *_, adr, _ in saturated)
    assert sorted(n for n, *_ in silent) == ["asthma", "opioid_35m", "opioid_67f", "pulmonary_edema"]
    assert all(value == 0.0 and adr == 1.0 for _, value, _, adr, _lvl in silent)
    # Y la inversión completa: los cuatro que V1 lee al MÁXIMO llegan con el nivel 0, y entre los cuatro que lee en
    # CERO hay dos que llegan en el nivel 2 y uno con SpO2 80.
    assert sorted(level for *_, level in saturated) == [0, 0, 0, 0]
    assert sorted(level for *_, level in silent) == [0, 1, 2, 2]
    assert min(spo2 for _, _, spo2, *_ in silent) == 80.0
    assert "0,34" in res.MIXED_REFERENCE_DEFECT


@pytest.mark.parametrize("name", res.COMMITTED_CASES)
def test_d2_la_lectura_coherente_con_el_arribo_vale_cero_al_llegar_en_las_seis_familias(name):
    states, anchors, profile = case(name)
    at_arrival = res.end_capillary(states[0], anchors, profile, reference=res.ENCOUNTER_ARRIVAL)
    assert at_arrival["diffusive_shortfall"] == 0.0, name
    assert at_arrival["one_reference_only"] is True
    assert at_arrival["extraction_points"] == 25.0, name             # la diferencia AV normal, exacta, al llegar
    assert at_arrival["baseline_saturation_assumed"] is False
    # Y gradúa después: la misma lectura al final del curso, con el número de cada familia.
    end = res.end_capillary(states[-1], anchors, profile, reference=res.ENCOUNTER_ARRIVAL)
    expected = {"acs": 0.240392, "asthma": 0.0, "gi_bleed_57m": 1.0, "gi_bleed_72f": 0.545114,
                "opioid_35m": 0.0, "opioid_67f": 0.0, "pulmonary_edema": 0.10905,
                "pulmonary_embolism": 0.517351}
    assert end["diffusive_shortfall"] == expected[name], name


def test_d3_la_variante_priorizada_se_declara_como_aproximacion_tisular_y_no_como_oximetria():
    said = res.statement()
    assert res.PRIORITISED_DIFFUSIVE_VARIANT == cerebral.END_CAPILLARY_PO2
    assert "NO es una medición de oxigenación cerebral" in said["tissue_availability_approximation"]
    assert "NIRS" in said["tissue_availability_approximation"]
    state, anchors, profile = room_air()
    assert res.end_capillary(state, anchors, profile)["is_not_cerebral_oximetry"] == "NO_CEREBRAL_OXIMETRY_IS_MODELLED"
    # Priorizar una variante no mueve ningún corte: las ocho regiones de V1, con sus valores escritos aquí para que
    # un cambio en V1 rompa ESTA prueba y no pase por una comparación consigo misma.
    cuts = res.cuts_unmoved()
    assert cuts["any_moved"] is False and cuts["moved"] == {}
    assert res.V1_REGION_VALUES == {
        "AUTOREGULATION_LOWER_LIMIT_WITNESSES": {"LOW": 50.0, "CENTER_REFERENCE": 60.0, "HIGH": 70.0},
        "HYPOXIC_VASODILATION_WITNESSES": {"LOW": 1.3, "CENTER_REFERENCE": 1.7, "HIGH": 2.1},
        "DIFFUSIVE_PAO2_NORMAL_WITNESSES": {"LOW": 50.0, "CENTER_REFERENCE": 60.0, "HIGH": 70.0},
        "DIFFUSIVE_PAO2_SEVERE_WITNESSES": {"LOW": 20.0, "CENTER_REFERENCE": 25.0, "HIGH": 30.0},
        "NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES": {"LOW": 20.0, "CENTER_REFERENCE": 25.0, "HIGH": 30.0},
        "CRITICAL_CAPILLARY_PO2_WITNESSES": {"LOW": 15.0, "CENTER_REFERENCE": 20.0, "HIGH": 25.0},
        "MEASUREMENT_BIAS_WITNESSES": {"LOW": 0.0, "CENTER_REFERENCE": 3.0, "HIGH": 6.0},
        "ARRIVAL_PAO2_WITNESSES": {"CORE_LATENT": None, "CLINICAL_LOW": 300.0,
                                   "CLINICAL_CENTER_REFERENCE": 500.0, "CLINICAL_HIGH": 600.0},
    }
    assert cuts["amendment_2_delivery_bounds"] == {"LOW": (0.7, 0.45), "CENTER_REFERENCE": (0.75, 0.5),
                                                   "HIGH": (0.8, 0.55)}


def test_d4_la_extraccion_que_la_lectura_exige_supera_el_techo_que_el_nucleo_declara():
    """La incoherencia de capas que la medición encontró, con su número y sin repararla por cuenta propia.

    `oxygen_extraction_reserve` es E_max / E_normal, así que el techo de extracción del paciente es la diferencia AV
    normal por la reserva. En la hemorragia con rescate tardío la lectura difusiva pide 37,84 puntos al minuto 120
    cuando el perfil declara un techo de 25,0: el gradiente representa una extracción que el paciente no tiene, y lo
    que el núcleo ya representa como demanda no cubierta (0,438).
    """
    states, anchors, profile = rescue("gi_bleed_57m")
    ceiling = res.extraction_ceiling(profile)
    assert ceiling["extraction_reserve"] == 1.0 and ceiling["ceiling_points"] == 25.0
    uncapped = res.end_capillary(states[120], anchors, profile)
    capped = res.end_capillary(states[120], anchors, profile, cap_at_the_declared_reserve=True)
    assert uncapped["extraction_demanded_points"] == 37.8406 and uncapped["ceiling_binds"] is True
    assert uncapped["diffusive_shortfall"] == 0.395924
    # Con el techo puesto la lectura difusiva se apaga del todo, y el déficit queda íntegro en la capa de la demanda.
    assert capped["extraction_points"] == 25.0 and capped["diffusive_shortfall"] == 0.0
    assert capped["unmet_demand_in_the_baseline_reference"] == 0.438435
    # Y las cinco familias que declaran reserva 2,5 tienen techo 62,5: la tensión depende del perfil, no del caso.
    reserves = {name: res.extraction_ceiling(case(name)[2])["ceiling_points"] for name in res.COMMITTED_CASES}
    assert set(reserves.values()) == {62.5}


# -- E. D4: la gasometría escrita, no la FiO2 ----------------------------------------------------------------------------
def test_e1_los_ocho_casos_escriben_su_pao2_y_el_nucleo_la_reproduce_dentro_de_2_11_mmhg():
    worst = 0.0
    for name in res.COMMITTED_CASES:
        states, anchors, profile = case(name)
        gas = res.authored_arrival_gas(res.BANK_CASE[name])
        assert gas["source"] == res.AUTHORED_ABG and gas["pao2"] is not None, name
        span = res.arrival_pao2_interval(anchors, profile, authored=float(gas["pao2"]))
        assert span["authored_inside_the_interval"] is True, name
        worst = max(worst, abs(span["authored_minus_latent"]))
    assert round(worst, 4) == 2.1019                 # gi_bleed_72f, el peor de los ocho
    # Es decir: donde el caso escribe la gasometría, la PaO2 del arribo NO hay que suponerla.
    assert "la gasometría que el caso escribió" in res.FIO2_DOES_NOT_IMPLY_A_PAO2


def test_e2_con_fio2_1_0_la_pao2_no_se_deduce_y_el_candidato_declara_el_intervalo():
    _, anchors, profile = neutral(fio2=1.0)
    span = res.arrival_pao2_interval(anchors, profile)
    assert span["lower_mmhg"] == 90.5731 and span["lower_source"] == res.ODC_LATENT
    assert span["upper_mmhg"] == 663.0 and span["upper_source"] == res.IDEAL_ALVEOLAR_CEILING
    assert span["width_mmhg"] == 572.4269 and span["identified"] is False
    assert span["constants"] == {"barometric_mmhg": 760.0, "water_vapour_mmhg": 47.0, "respiratory_quotient": 0.8}
    assert span["core_debt"] == "ODC_PLATEAU_IDENTIFIABILITY_DEBT"
    # Ninguna de las tres PaO2 clínicas de V1 se asigna por usar FiO2 1,0: están dentro del intervalo y nada más.
    for value in (300.0, 500.0, 600.0):
        assert span["lower_mmhg"] < value < span["upper_mmhg"]
    # Y la entrega relativa queda acotada por el intervalo, en vez de elegida: [0,6801; 0,7503].
    state, anchors, profile = room_air()
    reading = res.dissolved_delivery_interval(state, anchors, profile)
    assert reading["ratio_lower"] == 0.680069 and reading["ratio_upper"] == 0.750321
    assert reading["ratio_width"] == 0.070252 and reading["bound_only_ratio"] == 0.75567
    # Todo el intervalo cae por debajo del corte central salvo su extremo, que lo pasa por 0,000321.
    assert reading["ratio_lower"] < reading["ratio_upper"]
    assert round(reading["ratio_upper"] - 0.75, 6) == 0.000321


def test_e3_en_las_seis_familias_el_oxigeno_disuelto_no_es_material_porque_llegan_en_aire_ambiente():
    """Lo que la medición cross-familia corrige de V1: «MATERIAL» lo es donde la FiO2 es alta, y en ningún otro sitio."""
    worst = 0.0
    for name in res.COMMITTED_CASES:
        states, anchors, profile = case(name)
        assert float(anchors.fio2) == 0.21, name
        gas = res.authored_arrival_gas(res.BANK_CASE[name])
        reading = res.dissolved_delivery(states[-1], anchors, profile, arrival_pao2=float(gas["pao2"]))
        worst = max(worst, abs(reading["core_overstates_content_by"]))
    assert round(worst, 6) == 0.001235               # la embolia pulmonar, el mayor de los ocho
    # Contra 0,07 en el paciente con FiO2 1,0: dos órdenes de magnitud.
    state, anchors, profile = room_air()
    assert res.dissolved_delivery_interval(state, anchors, profile)["ratio_width"] > 50 * worst


# -- F. D5: la medición no es la fisiología ------------------------------------------------------------------------------
def test_f1_el_sesgo_de_medicion_no_escribe_ni_un_numero_de_la_fisiologia():
    from clinical_core import derived as dv
    state, anchors, profile = room_air()
    before = dataclasses.asdict(dv.derive(state, anchors, profile))
    gaps = [res.information_gap(state, anchors, profile, witness=w) for w in res.MEASUREMENT_BIAS_WITNESSES]
    after = dataclasses.asdict(dv.derive(state, anchors, profile))
    assert before == after                                    # la derivada del núcleo, idéntica
    assert state.to_dict() == dataclasses.replace(state).to_dict()
    assert all(row["writes_no_physiology"] is True for row in gaps)
    # Las dos direcciones de la conversión son inversas exactas, y el testigo LOW es el pulsioxímetro perfecto.
    assert res.observed_from_physiological(70.3, witness="CENTER_REFERENCE") == 73.3
    assert res.physiological_from_observed(73.3, witness="CENTER_REFERENCE") == 70.3
    assert res.physiological_from_observed(73.3, witness="LOW") == 73.3
    assert res.CHOSEN_MEASUREMENT_BIAS is None and "no hay un sesgo universal fijo" in res.BIAS_IS_NOT_UNIVERSAL


def test_f2_la_informacion_que_le_falta_al_residente_medida_en_las_seis_familias():
    """Cuánto subestima la carga cerebral leer la SpO2 de la pantalla como si fuera la SaO2 del paciente."""
    rows = {}
    for name in res.COMMITTED_CASES:
        states, anchors, profile = case(name)
        rows[name] = res.information_gap(states[-1], anchors, profile)
    understated = {name: row["burden_understated_by"] for name, row in rows.items()}
    assert understated == {"acs": 0.0, "asthma": 0.114373, "gi_bleed_57m": 0.0, "gi_bleed_72f": 0.0,
                           "opioid_35m": 0.142152, "opioid_67f": 0.126533, "pulmonary_edema": 0.132917,
                           "pulmonary_embolism": 0.0}
    # Los cuatro ceros no son «sin sesgo»: son la lectura ya saturada en 1,0, que no puede subir más.
    for name, row in rows.items():
        if understated[name] == 0.0:
            assert row["burden_as_displayed"] == 1.0, name
    # Y en ninguna de las ocho el sesgo central cruza una categoría observable: la diferencia es continua, no de nivel.
    assert all(row["level_as_displayed"] == row["level_as_physiological"] for row in rows.values())


# -- G. D7: la reserva vasodilatadora, por varios criterios ----------------------------------------------------------------
@pytest.mark.parametrize("name", res.COMMITTED_CASES)
def test_g1_solo_la_hipoxemia_rompe_el_sentido_y_lo_rompe_en_las_tres_reglas(name):
    """Lo que V1 midió en dos pacientes, verificado en los ocho: el resultado NO era del paciente neutro."""
    states, anchors, profile = case(name)
    for rule in cerebral.VASODILATORY_RESERVE_RULES:
        rows = {kind: res.insult_series(states[0], anchors, profile, kind, rule=rule) for kind in res.INSULTS}
        assert rows[res.HYPOXAEMIA]["monotone_non_increasing"] is False, (name, rule)
        assert rows[res.HYPOXAEMIA]["worst_rise"] > 0.004, (name, rule)
        for kind in (res.ANAEMIA, res.HYPOVOLAEMIA, res.VASODILATORY_HYPOTENSION, res.PUMP_HYPOTENSION):
            assert rows[kind]["monotone_non_increasing"] is True, (name, rule, kind)
            assert rows[kind]["refused_by_the_core"] == [], (name, rule, kind)


def test_g2_las_tres_reglas_son_indistinguibles_por_encima_del_limite_por_construccion():
    said = res.rules_coincide_above_the_limit()
    assert said["identical_at_the_plateau"] is True
    assert set(said["at_the_plateau"].values()) == {1.49462}
    assert said["separate_below_the_limit"] is True
    assert said["below_the_limit"] == {"PRODUCT": 1.49462, "GRADED_SHARED_RESERVE": 1.24731,
                                       "EXHAUSTED_BELOW_LIMIT": 1.0}
    # Por eso la monotonía al llegar no puede elegir: en los ocho casos la PAM está en el plató o muy cerca.
    rises = {}
    for name in res.COMMITTED_CASES:
        states, anchors, profile = case(name)
        rises[name] = {rule: res.insult_series(states[0], anchors, profile, res.HYPOXAEMIA,
                                                rule=rule)["worst_rise"]
                       for rule in cerebral.VASODILATORY_RESERVE_RULES}
    for name, row in rises.items():
        assert len(set(row.values())) == 1, (name, row)


def test_g3_el_criterio_que_si_separa_a_las_tres_reglas_y_lo_que_mide_en_cada_familia():
    """Con la presión ya caída, cuánto le cuesta al cerebro una hipoxemia nueva. No es la monotonía: es el costo."""
    rows = {}
    for name in res.COMMITTED_CASES:
        states, anchors, profile = case(name)
        rows[name] = {rule: res.hypoxaemia_cost_with_spent_reserve(states[0], anchors, profile, rule=rule)
                      for rule in cerebral.VASODILATORY_RESERVE_RULES}
    costs = {name: {rule: row["cost_of_the_hypoxaemia"] for rule, row in per.items()} for name, per in rows.items()}
    # PRODUCT llega a decir que desaturar de 94 a 55 a un paciente con PAM 31 le cuesta al cerebro 0,005.
    assert costs["acs"][cerebral.PRODUCT] == -0.005009
    assert costs["acs"][cerebral.GRADED_SHARED_RESERVE] == -0.106723
    assert costs["acs"][cerebral.EXHAUSTED_BELOW_LIMIT] == -0.218894
    # Y el orden es el mismo en los ocho casos salvo donde la PAM queda EXACTAMENTE en el límite.
    at_the_limit = [name for name, per in rows.items()
                    if per[cerebral.PRODUCT]["pressure_dependent_flow"] == 1.0]
    assert at_the_limit == ["pulmonary_edema"]
    assert len(set(costs["pulmonary_edema"].values())) == 1 and costs["pulmonary_edema"][cerebral.PRODUCT] == -0.189277
    for name, per in costs.items():
        if name in at_the_limit:
            continue
        assert per[cerebral.PRODUCT] > per[cerebral.GRADED_SHARED_RESERVE] > per[cerebral.EXHAUSTED_BELOW_LIMIT], name
    # Ninguna elegida, y el criterio de selección dice que la monotonía no basta.
    assert res.CHOSEN_RESERVE_RULE is None and cerebral.CHOSEN_RESERVE_RULE is None
    assert res.SELECTION_CRITERIA["monotone_under_each_insult"].startswith("NECESSARY_NOT_SUFFICIENT")


def test_g4_la_hipercapnia_esta_disponible_en_las_ocho_y_no_hay_acoplamiento_al_flujo():
    rows = {}
    for name in res.COMMITTED_CASES:
        states, anchors, profile = case(name)
        rows[name] = res.hypercapnia_reading(states[0], anchors, profile)
    assert all(row["status"] == "AVAILABLE_FROM_THE_CORE" for row in rows.values())
    assert rows["opioid_35m"]["paco2_mmhg"] == 69.0 and rows["pulmonary_embolism"]["paco2_mmhg"] == 28.0
    # Las dos hemorragias no declaran PaCO2 de llegada y el núcleo les da su referencia común, no un dato del caso.
    assert rows["gi_bleed_57m"]["arrival_paco2_declared"] is None
    assert rows["gi_bleed_57m"]["paco2_mmhg"] == 40.0
    # Y el acoplamiento PaCO2 -> flujo cerebral NO está en el núcleo: región declarada y no aplicada.
    assert all(row["flow_coupling"] == "NOT_IN_THE_CORE" for row in rows.values())
    assert set(res.CO2_REACTIVITY_WITNESSES) == {"LOW", "CENTER_REFERENCE", "HIGH"}
    assert "TERCER pretendiente" in res.CO2_FLOW_COUPLING_NOT_IN_THE_CORE
    import test_core_cerebral_resolution as module
    source = open(module.__file__, encoding="utf-8").read()
    assert source.count("CO2_REACTIVITY_WITNESSES") == 2      # la declaración y la lectura que la informa: nunca usada


def test_g5_las_dos_limitaciones_que_el_mandato_pide_documentar_estan_escritas():
    said = res.statement()
    assert "presión intracraneal" in said["icp_limitation"]
    assert "PAM - PIC" in said["icp_limitation"]
    assert "hipertenso crónico" in said["individual_autoregulation_limitation"]
    assert "NINGÚN caso comprometido declara" in said["individual_autoregulation_limitation"]
    # Y la autorregulación sigue entrando por los límites del propio núcleo, sin PIC, como el núcleo ya declara.
    from clinical_core import encephalopathy as en
    assert "no ICP is" in en.SIGNALS["cerebral_hypoperfusion"][2]


# -- H. el alcance: en cuántas familias corre, y en cuáles no --------------------------------------------------------------
def test_h1_corre_en_seis_de_las_doce_familias_del_banco_y_dice_por_que_no_en_las_otras():
    import clinical_cases
    import runtime_shadow_families as rsf
    assert len(clinical_cases.FAMILIES) == 12
    migrated = set(rsf.ADAPTERS)
    assert migrated == {"acs", "asthma", "gi_bleed", "opioid", "pulmonary_edema", "pulmonary_embolism"}
    not_migrated = sorted(set(clinical_cases.FAMILIES) - migrated)
    assert not_migrated == ["anaphylaxis", "bradycardia", "hypoglycemia", "pneumonia", "renal_colic", "trauma"]
    # Las seis migradas dan los ocho casos comprometidos, y los ocho se recorren entero.
    assert len(res.COMMITTED_CASES) == 8
    for name in res.COMMITTED_CASES:
        reading = res.family_reading(name)
        assert reading["minutes_in_the_course"] >= 61, name
        assert reading["baseline_referenced_status"].startswith("NOT_COMPUTABLE"), name
        assert reading["arrival_referenced_diffusive"]["diffusive_shortfall"] == 0.0, name
    # Y las seis no migradas no tienen fisiología común que recorrer: no hay anclas, perfil ni curso que pedirles.
    for family in not_migrated:
        assert family not in migrated
        with pytest.raises(res.NotPartOfThisCandidate):
            res.committed_case(family)
