"""Enmienda 5 · FD-A5-04: la disponibilidad cerebral de oxígeno, separada en capas y medida.

EL HALLAZGO QUE ESTO INVESTIGA, Y LO QUE **NO** SE HACE CON ÉL. Retirarle el oxígeno a quien llegó con FiO2 1,0 baja
la saturación de 97 a 73 % y la entrega relativa a 0,755670, y la carga de consciencia del núcleo se queda en cero
porque la rampa de fallo de entrega empieza en 0,75 (testigo central). El margen es de **0,005670**. Mover ese corte
haría que el número saliera distinto sin que nadie hubiera entendido nada, así que aquí **no se mueve ningún corte**:
se separa lo que la rampa estaba mezclando y se mide cada capa por su lado.

LA RAÍZ, MEDIDA Y NO SUPUESTA. El mismo núcleo, sobre el **mismo** estado, tiene dos lecturas del oxígeno que no
coinciden:

    systemic_consciousness.delivery_failure(relative_delivery)  ->  0,000000   (no hay déficit)
    derived.acute_deficit_signal                                ->  0,244330   (falta el 24,4 % de la demanda)

La primera es la que llega a la consciencia. La segunda es la que el núcleo usa para la deuda y el tono. No es que la
rampa esté mal puesta: es que lee una **razón sin demanda** —entrega de ahora contra entrega de llegada— mientras la
otra lee **oferta contra demanda**. `clinical_core/encephalopathy.py` (P2L-2) ya había separado las dos, y tenía además
una señal propia de hipoxemia con esta nota escrita: «el déficit sistémico con su reserva de extracción **se pierde la
hipoxemia cerebral**». La Enmienda 2 redujo esas seis señales a una sola. FD-A5-04 es esa reducción, no un umbral.

LAS SIETE CAPAS QUE EL MANDATO PIDE DISTINGUIR, cada una con su lectura del núcleo y ninguna derivada de otra:

    L1 ENTREGA SISTÉMICA        cuánto oxígeno sale del corazón por minuto. DOS lecturas que hoy se confunden en una:
                                relativa al arribo (lo que la consciencia lee) y relativa al normal del paciente.
    L2 DISTRIBUCIÓN REGIONAL    qué parte de ese gasto llega a lechos que de verdad intercambian (W4).
    L3 DISPONIBILIDAD CEREBRAL  qué le llega al cerebro: flujo cerebral (autorregulación sobre la PAM) por contenido
                                arterial. No es la entrega sistémica escalada: la autorregulación y la vasodilatación
                                hipóxica la **desacoplan** de ella, en los dos sentidos.
    L4 CAPACIDAD COMPENSATORIA  la reserva de extracción y la entrega crítica (demanda / reserva).
    L5 DEMANDA METABÓLICA       el consumo que hay que cubrir. Una entrega es suficiente o insuficiente **contra una
                                demanda**, nunca por sí sola.
    L6 DURACIÓN DE LA AGRESIÓN  la integral en el tiempo: la memoria F y la deuda D. Un instante profundo y una hora
                                superficial no son lo mismo.
    L7 MANIFESTACIÓN OBSERVABLE la categoría, derivada **una sola vez** y al final, desde la carga. Nunca desde SpO2.

LAS TRES REFERENCIAS TEMPORALES, QUE HOY SON UNA. El mandato las pide explícitas y el núcleo las declara, pero la
consciencia sólo lee la segunda:

    BASAL FISIOLÓGICO   `arrival_delivery_ratio`, `metabolic_demand_baseline`, `reference_preload_fraction`,
                        `arrival_oxygen_debt`: lo que el paciente era antes de enfermar.
    ARRIBO              el estado al empezar el encuentro. `relative_delivery` lo normaliza a 1 **por definición**.
    CURSO               la evolución durante la simulación.

NO HAY MAPA DE SpO2 A CATEGORÍA, y se falla cerrado si alguien lo pide (`category_from_spo2`). La atribución
logarítmica se conserva como **herramienta explicativa** y se marca como tal: reparte un déficit entre factores
matemáticos, y un factor no es un mecanismo. `flow_attribution` mide exactamente eso.

QUÉ ES Y QUÉ NO ES. Un candidato de desarrollo **fuera** de `clinical_core/`, que lee lo que el núcleo ya calcula y
no escribe el `consciousness_level` de nadie. Toda magnitud nueva va como región con testigos LOW / CENTER_REFERENCE /
HIGH y **ninguna está elegida**: `CHOSEN_WITNESS is None`. Ninguna validación clínica, ninguna autoridad.
"""
from __future__ import annotations

import math
from types import MappingProxyType

CANDIDATE_ID = "CEREBRAL_OXYGEN_CANDIDATE_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
WRITES_THE_CORE_LEVEL = False
MOVES_ANY_CORE_THRESHOLD = False
#: Ninguna magnitud de este candidato está elegida. Lo comprueba una prueba.
CHOSEN_WITNESS = None
APPROVED_MAGNITUDE = None
DECISION_REFERENCE = "mandato del 2026-12-21, punto 2: resolución experimental de FD-A5-04"
FINDING = "FD-A5-04"

# -- las siete capas -----------------------------------------------------------------------------------------------

SYSTEMIC_DELIVERY = "L1_SYSTEMIC_OXYGEN_DELIVERY"
REGIONAL_DISTRIBUTION = "L2_REGIONAL_DISTRIBUTION"
CEREBRAL_AVAILABILITY = "L3_CEREBRAL_OXYGEN_AVAILABILITY"
COMPENSATORY_RESERVE = "L4_COMPENSATORY_CAPACITY"
METABOLIC_DEMAND = "L5_METABOLIC_DEMAND"
INSULT_DURATION = "L6_INSULT_DURATION"
OBSERVABLE_MANIFESTATION = "L7_OBSERVABLE_NEUROLOGIC_MANIFESTATION"
LAYERS = (SYSTEMIC_DELIVERY, REGIONAL_DISTRIBUTION, CEREBRAL_AVAILABILITY, COMPENSATORY_RESERVE,
          METABOLIC_DEMAND, INSULT_DURATION, OBSERVABLE_MANIFESTATION)

#: De dónde sale cada capa, y qué le falta. `source` nombra el núcleo cuando existe; `candidate` cuando no.
LAYER_SOURCE = MappingProxyType({
    SYSTEMIC_DELIVERY: ("clinical_core.derived._perfusion -> delivery_rel; effective_delivery para la lectura "
                        "basal", "CORE_CERTIFIED"),
    REGIONAL_DISTRIBUTION: ("test_core_regional_perfusion.fraction (W4), candidato ya medido y no promovido",
                            "DEVELOPMENT_CANDIDATE"),
    CEREBRAL_AVAILABILITY: ("este módulo: flujo cerebral (autorregulación sobre derive().map) x contenido arterial; "
                            "la PaO2 latente sale de la ODC del propio núcleo", "DEVELOPMENT_CANDIDATE"),
    COMPENSATORY_RESERVE: ("clinical_core.derived.oxygen_extraction_reserve y effective_oxygen_deficit; la entrega "
                           "crítica es demanda / reserva", "CORE_CERTIFIED_BUT_NEUTRAL"),
    METABOLIC_DEMAND: ("clinical_core.derived.oxygen_demand sobre anchors.metabolic_demand_baseline",
                       "CORE_CERTIFIED_BUT_NEUTRAL"),
    INSULT_DURATION: ("clinical_core.encephalopathy.burden_after (tau_rise / tau_clear) y la deuda state.D",
                      "CORE_CERTIFIED"),
    OBSERVABLE_MANIFESTATION: ("clinical_core.systemic_consciousness.category_index, una sola vez y al final",
                               "CORE_CERTIFIED"),
})

#: Lo que cada capa aporta que ninguna otra aporta: por qué son siete y no una.
LAYER_MEANING = MappingProxyType({
    SYSTEMIC_DELIVERY: "cuánto oxígeno sale del corazón; dice nada sobre a dónde va ni sobre cuánto hace falta",
    REGIONAL_DISTRIBUTION: "a qué lechos llega; el gasto y la presión pueden verse bien con el tejido sin flujo",
    CEREBRAL_AVAILABILITY: ("qué le llega al cerebro; la autorregulación lo sostiene mientras la PAM aguante y la "
                            "vasodilatación hipóxica compensa parte de la caída de contenido: NO es la entrega "
                            "sistémica escalada"),
    COMPENSATORY_RESERVE: "cuánto puede bajar la entrega antes de que el consumo deje de estar cubierto",
    METABOLIC_DEMAND: "contra qué se mide la suficiencia; una entrega sola no es ni suficiente ni insuficiente",
    INSULT_DURATION: "la integral: un instante profundo y una hora superficial no dejan la misma huella",
    OBSERVABLE_MANIFESTATION: "lo que un residente puede ver; lo único que es una categoría, y lo último que se deriva",
})

# -- las tres referencias temporales --------------------------------------------------------------------------------

PHYSIOLOGICAL_BASELINE = "PHYSIOLOGICAL_BASELINE"
ENCOUNTER_ARRIVAL = "ENCOUNTER_ARRIVAL"
SIMULATION_COURSE = "SIMULATION_COURSE"
REFERENCES = (PHYSIOLOGICAL_BASELINE, ENCOUNTER_ARRIVAL, SIMULATION_COURSE)
REFERENCE_FIELDS = MappingProxyType({
    PHYSIOLOGICAL_BASELINE: ("arrival_delivery_ratio", "metabolic_demand_baseline", "reference_preload_fraction",
                             "arrival_oxygen_debt", "arrival_lactate_excess"),
    ENCOUNTER_ARRIVAL: ("spo2", "hb", "fio2", "preload_fraction", "consciousness_level"),
    SIMULATION_COURSE: ("state.V", "state.hb", "state.fio2", "state.P", "state.T", "state.D", "state.aux"),
})
#: Cuál de las tres lee hoy la consciencia del núcleo. Es UNA, y es la del medio.
READ_BY_CORE_CONSCIOUSNESS = (ENCOUNTER_ARRIVAL,)


class NotPartOfThisCandidate(Exception):
    """Una capa, un testigo o una lectura que este candidato no representa. Falla cerrado."""


def _core():
    from clinical_core import derived, encephalopathy, systemic_consciousness
    return systemic_consciousness, encephalopathy, derived


# -- L1 · la entrega sistémica, en sus DOS referencias ----------------------------------------------------------------

def systemic_delivery(state, anchors, profile) -> dict:
    """La entrega de oxígeno leída en las dos referencias que hoy se confunden en una.

    `arrival_referenced` es lo que `systemic_consciousness.relative_delivery` entrega a la rampa de consciencia: por
    construcción vale 1 en el arribo, **sea cual sea** el estado del paciente al llegar (el cociente cancela
    `arrival_delivery_ratio`: `(arrival x delivery_rel) / arrival`). `baseline_referenced` es `effective_delivery`,
    la misma entrega contra el normal en reposo del propio paciente, que es lo que el núcleo ya usa para la deuda.
    La diferencia entre las dos **es** el déficit que el paciente traía puesto.
    """
    sc, _, dv = _core()
    _, _, spo2, delivery_rel = dv._perfusion(state, anchors, profile)
    arrival_referenced = sc.relative_delivery(delivery_rel, anchors)
    baseline_referenced = dv.effective_delivery(delivery_rel, anchors)
    return {"arrival_referenced": round(float(arrival_referenced), 6),
            "baseline_referenced": round(float(baseline_referenced), 6),
            "arrival_delivery_ratio": float(anchors.arrival_delivery_ratio),
            "pre_existing_deficit": round(1.0 - float(anchors.arrival_delivery_ratio), 6),
            "spo2": round(float(spo2), 4),
            "hides_a_pre_existing_deficit": float(anchors.arrival_delivery_ratio) < 1.0,
            "read_by_core_consciousness": "arrival_referenced"}


def ramp_in_both_references(state, anchors, profile, *, witness: str = "CENTER_REFERENCE") -> dict:
    """La MISMA rampa de la Enmienda 2, con sus MISMOS cortes, sobre las dos referencias.

    No se mueve ningún corte: se cambia la coordenada. La lectura basal no es una corrección de la de arribo —los
    límites de la región se declararon sobre la coordenada relativa al arribo— sino la comparación que dice cuánto
    depende el resultado de haber elegido esa coordenada.
    """
    sc, _, _ = _core()
    if witness not in sc.WITNESSES:
        raise NotPartOfThisCandidate(f"{witness!r} is not one of the Amendment-2 witnesses: {list(sc.WITNESSES)}")
    amendment = sc.WITNESSES[witness]
    reading = systemic_delivery(state, anchors, profile)
    return {"witness": witness, "normal_bound": amendment.delivery_normal, "severe_bound": amendment.delivery_severe,
            "arrival_referenced": reading["arrival_referenced"],
            "baseline_referenced": reading["baseline_referenced"],
            "failure_arrival_referenced": round(sc.delivery_failure(reading["arrival_referenced"], amendment), 6),
            "failure_baseline_referenced": round(sc.delivery_failure(reading["baseline_referenced"], amendment), 6),
            "moves_any_threshold": MOVES_ANY_CORE_THRESHOLD}


def onset_minute(states, anchors, profile, *, witness: str = "CENTER_REFERENCE") -> dict:
    """El primer minuto en que la rampa deja de valer cero, en cada referencia. La diferencia es el retraso que la
    normalización al arribo introduce, medido en minutos de simulación y no argumentado."""
    out = {"witness": witness, "arrival_referenced": None, "baseline_referenced": None, "minutes": len(states)}
    for minute, state in enumerate(states):
        row = ramp_in_both_references(state, anchors, profile, witness=witness)
        for key in ("arrival_referenced", "baseline_referenced"):
            if out[key] is None and row[f"failure_{key}"] > 0.0:
                out[key] = minute
    if out["arrival_referenced"] is not None and out["baseline_referenced"] is not None:
        out["delay_minutes"] = out["arrival_referenced"] - out["baseline_referenced"]
    return out


# -- L1b · las aproximaciones del cálculo de entrega -------------------------------------------------------------------

#: El contenido arterial de oxígeno, con las dos constantes de libro. Ninguna es un parámetro de este candidato: la
#: capacidad de Hüfner y la solubilidad del oxígeno en plasma son constantes físicas, no magnitudes a calibrar.
HUFNER_ML_O2_PER_G_HB = 1.34
PLASMA_SOLUBILITY_ML_O2_PER_DL_PER_MMHG = 0.0031

#: Las aproximaciones que el cálculo de entrega del núcleo hace, con lo que cada una omite y si es material. La
#: columna `material` la decide la MEDICIÓN de este módulo, no una opinión.
DELIVERY_APPROXIMATIONS = MappingProxyType({
    "dissolved_oxygen_ignored": (
        "relative_delivery usa SpO2/SpO2_a, el término ligado a la hemoglobina, y omite 0,0031 x PaO2. Su peso "
        "crece con la FiO2, que es exactamente el escenario de FD-A5-04", "MATERIAL"),
    "spo2_read_as_sao2": (
        "el mismo número es a la vez la medición del pulsioxímetro y la saturación arterial que alimenta la "
        "entrega; el sesgo de la medición crece al bajar la saturación", "MATERIAL"),
    "product_of_three_ratios": (
        "la forma (Q/Q_a)x(Hb/Hb_a)x(SpO2/SpO2_a) es EXACTA para el término ligado: el contenido es proporcional "
        "a Hb x SaO2. No es una aproximación del contenido ligado", "NOT_AN_APPROXIMATION"),
    "arrival_as_the_denominator": (
        "el cociente cancela arrival_delivery_ratio y hace que el arribo valga 1 por definición: un déficit "
        "previo deja de verse", "MATERIAL"),
    "odc_plateau_identifiability": (
        "la PaO2 latente de una SpO2 alta no está identificada (el núcleo lo declara como "
        "ODC_PLATEAU_IDENTIFIABILITY_DEBT): con SpO2 97 la ODC devuelve PaO2 90,6, que no es la de un paciente "
        "real con FiO2 1,0", "LIMITS_THIS_MEASUREMENT"),
    "no_cerebral_coordinate": (
        "la entrega sistémica entra en la consciencia sin pasar por el flujo cerebral: ni autorregulación ni "
        "vasodilatación hipóxica", "MATERIAL"),
})

#: Qué PaO2 se le supone al arribo para contar el oxígeno disuelto. NINGUNA está elegida: la primera es la que el
#: propio núcleo implica por su ODC, y las otras dos son las de un paciente realmente con FiO2 1,0, que el núcleo no
#: puede expresar porque su SpO2 satura antes.
ARRIVAL_PAO2_WITNESSES = MappingProxyType({
    "CORE_LATENT": None,          # la que pao2_from_oxygen_saturation(SpO2 de llegada) devuelve
    "CLINICAL_LOW": 300.0,
    "CLINICAL_CENTER_REFERENCE": 500.0,
    "CLINICAL_HIGH": 600.0,
})


def arterial_content(hb: float, saturation: float, pao2: float, *, dissolved: bool = True) -> float:
    """CaO2 en mL O2/dL: el término ligado más, si se cuenta, el disuelto. Sin `dissolved` es lo que el núcleo hace."""
    bound = HUFNER_ML_O2_PER_G_HB * float(hb) * (float(saturation) / 100.0)
    return bound + (PLASMA_SOLUBILITY_ML_O2_PER_DL_PER_MMHG * float(pao2) if dissolved else 0.0)


def dissolved_oxygen_effect(state, anchors, profile, *, arrival_pao2: str = "CORE_LATENT") -> dict:
    """Cuánto cambia la entrega relativa si se cuenta el oxígeno disuelto, con la ODC del propio núcleo.

    La PaO2 del estado sale siempre de `derived.pao2_from_oxygen_saturation` sobre su SpO2. La del ARRIBO es el
    testigo: con `CORE_LATENT` sale de la misma ODC —internamente consistente, y lo que el núcleo implica— y con los
    tres clínicos se le supone la PaO2 que un paciente con FiO2 1,0 tendría, que la ODC no puede devolver porque la
    saturación ya está en la meseta. Ninguno está elegido.
    """
    if arrival_pao2 not in ARRIVAL_PAO2_WITNESSES:
        raise NotPartOfThisCandidate(f"{arrival_pao2!r} is not one of {list(ARRIVAL_PAO2_WITNESSES)}")
    _, _, dv = _core()
    _, _, spo2, _ = dv._perfusion(state, anchors, profile)
    declared = ARRIVAL_PAO2_WITNESSES[arrival_pao2]
    pao2_arrival = dv.pao2_from_oxygen_saturation(float(anchors.spo2)) if declared is None else float(declared)
    pao2_now = dv.pao2_from_oxygen_saturation(float(spo2))
    content_now = arterial_content(state.hb, spo2, pao2_now)
    content_arrival = arterial_content(anchors.hb, anchors.spo2, pao2_arrival)
    bound_ratio = (arterial_content(state.hb, spo2, 0.0, dissolved=False)
                   / arterial_content(anchors.hb, anchors.spo2, 0.0, dissolved=False))
    full_ratio = content_now / content_arrival
    return {"arrival_pao2_witness": arrival_pao2, "arrival_pao2": round(pao2_arrival, 4),
            "pao2_now": round(pao2_now, 4), "spo2_now": round(float(spo2), 4),
            "content_arrival_ml_dl": round(content_arrival, 6), "content_now_ml_dl": round(content_now, 6),
            "bound_only_ratio": round(bound_ratio, 6), "with_dissolved_ratio": round(full_ratio, 6),
            "core_overstates_content_by": round(bound_ratio - full_ratio, 6),
            "dissolved_share_at_arrival": round(
                PLASMA_SOLUBILITY_ML_O2_PER_DL_PER_MMHG * pao2_arrival / content_arrival, 6)}


#: El sesgo de la medición frente a la saturación arterial real. SpO2 no es SaO2: el pulsioxímetro tiene su propio
#: error, que crece al bajar la saturación y que la piel oscura, la carboxihemoglobina y la hipoperfusión empeoran.
#: Testigos en puntos de saturación, NINGUNO elegido; se usan para decir cuánto puede moverse la entrega, no cuánto se
#: mueve.
MEASUREMENT_BIAS_WITNESSES = MappingProxyType({"LOW": 0.0, "CENTER_REFERENCE": 3.0, "HIGH": 6.0})
MEASUREMENT_BIAS_MEANING = ("puntos de SpO2 por encima de la SaO2 real: 0 es el pulsioxímetro perfecto que el núcleo "
                            "supone hoy; el centro y el alto son la magnitud del sesgo descrito en saturaciones bajas "
                            "y en piel oscura. Ninguno está elegido y ninguno es una calibración")


def measurement_bias_effect(state, anchors, profile, *, witness: str = "CENTER_REFERENCE") -> dict:
    """Qué pasa con la entrega si la SpO2 medida está por encima de la SaO2 real en los puntos del testigo.

    El sesgo se aplica al estado y **no** al arribo: lo que se mide es cuánto puede estar sobreestimando la entrega
    ahora mismo una lectura que el núcleo trata como verdad fisiológica.
    """
    if witness not in MEASUREMENT_BIAS_WITNESSES:
        raise NotPartOfThisCandidate(f"{witness!r} is not one of {list(MEASUREMENT_BIAS_WITNESSES)}")
    sc, _, dv = _core()
    bias = MEASUREMENT_BIAS_WITNESSES[witness]
    _, _, spo2, delivery_rel = dv._perfusion(state, anchors, profile)
    true_sao2 = max(0.0, float(spo2) - bias)
    measured = sc.relative_delivery(delivery_rel, anchors)
    corrected = measured * (true_sao2 / float(spo2)) if spo2 > 0.0 else 0.0
    return {"witness": witness, "bias_points": bias, "spo2_measured": round(float(spo2), 4),
            "sao2_if_biased": round(true_sao2, 4), "delivery_as_measured": round(float(measured), 6),
            "delivery_if_biased": round(float(corrected), 6),
            "delivery_overstated_by": round(float(measured - corrected), 6)}


# -- L2 · la distribución regional ---------------------------------------------------------------------------------

def regional_fraction(state, *, gain_witness: str = "CENTER_REFERENCE", shunt_witness: str = "NONE") -> dict:
    """La fracción nutritiva de W4, leída y no reimplementada: el candidato regional ya medido y no promovido."""
    import test_core_regional_perfusion as regional
    gains, shunts = regional.REDISTRIBUTION_WITNESSES, regional.SHUNT_WITNESSES
    if gain_witness not in gains or shunt_witness not in shunts:
        raise NotPartOfThisCandidate("the regional witnesses are W4's own: "
                                     f"{list(gains)} and {list(shunts)}")
    value = regional.fraction(float(state.T), gain=gains[gain_witness], shunt=shunts[shunt_witness])
    return {"candidate": regional.CANDIDATE_ID, "gain_witness": gain_witness, "shunt_witness": shunt_witness,
            "tone": round(float(state.T), 6), "nutritive_fraction": round(float(value), 6)}


# -- L3 · la disponibilidad cerebral de oxígeno ------------------------------------------------------------------------

#: El límite inferior de la autorregulación cerebral, en mmHg de PAM (la aproximación de PPC que el núcleo ya usa:
#: `derive().map`, sin PIC). Por encima de él el flujo cerebral se sostiene; por debajo pasa a ser pasivo a la presión.
#: Testigos del rango clásico; en el hipertenso crónico está desplazado a la derecha, y ESO es un dato basal del
#: paciente que ninguna de las dos familias declara. Ninguno elegido.
AUTOREGULATION_LOWER_LIMIT_WITNESSES = MappingProxyType({"LOW": 50.0, "CENTER_REFERENCE": 60.0, "HIGH": 70.0})
#: Cuánto sube el flujo cerebral cuando la PaO2 cae: el factor multiplicativo al que tiende la vasodilatación
#: hipóxica, alcanzado en `HYPOXIC_VASODILATION_PAO2_FLOOR` y nulo en su techo. Testigos, ninguno elegido.
HYPOXIC_VASODILATION_WITNESSES = MappingProxyType({"LOW": 1.3, "CENTER_REFERENCE": 1.7, "HIGH": 2.1})
HYPOXIC_VASODILATION_PAO2_CEILING = 60.0
HYPOXIC_VASODILATION_PAO2_FLOOR = 30.0

#: CÓMO SE COMBINAN LA AUTORREGULACIÓN Y LA RESPUESTA HIPÓXICA, que es una decisión clínica y no de implementación.
#: Las dos actúan sobre la MISMA reserva vasodilatadora: el plató de la autorregulación se SOSTIENE dilatando, de modo
#: que un paciente cuya PAM ya cayó por debajo del límite tiene los vasos cerca del máximo y le queda poco o nada que
#: dar ante una hipoxemia nueva. Tres reglas, ninguna elegida, y la medición las separa:
#:   PRODUCT                 las dos ganancias se multiplican, como si fueran reservas independientes.
#:   GRADED_SHARED_RESERVE   la ganancia hipóxica disponible se escala por la reserva que la presión no ha gastado.
#:   EXHAUSTED_BELOW_LIMIT   por debajo del límite de autorregulación no queda ganancia hipóxica ninguna.
PRODUCT = "PRODUCT"
GRADED_SHARED_RESERVE = "GRADED_SHARED_RESERVE"
EXHAUSTED_BELOW_LIMIT = "EXHAUSTED_BELOW_LIMIT"
VASODILATORY_RESERVE_RULES = (PRODUCT, GRADED_SHARED_RESERVE, EXHAUSTED_BELOW_LIMIT)
CHOSEN_RESERVE_RULE = None
#: Lo que la MEDICIÓN dice de cada regla, sobre los dos pacientes y no sobre uno. Ninguna de las tres conserva el
#: sentido en el paciente con la autorregulación intacta, y eso **no** es un defecto de las reglas: es una propiedad
#: verdadera de la entrega convectiva, y la razón de ser de la lectura difusiva de más abajo.
RESERVE_RULE_VERDICT = MappingProxyType({
    PRODUCT: "NON_MONOTONE_IN_BOTH: con la PAM por debajo del límite la ganancia hipóxica multiplica un flujo ya "
             "pasivo a la presión, que es la reserva contada dos veces; desaturar al paciente en shock SUBE su "
             "disponibilidad cerebral (+0,0517 en el minuto 120 de la hemorragia)",
    GRADED_SHARED_RESERVE: "NON_MONOTONE_IN_BOTH_BUT_LESS: la subida del paciente en shock baja de +0,0517 a "
                           "+0,0296; cuánta reserva queda sin gastar no está identificado en este simulador",
    EXHAUSTED_BELOW_LIMIT: "MONOTONE_IN_SHOCK_ONLY: el paciente en shock queda monótono (desaturarlo lo lleva de "
                           "0,7197 a 0,5364); el autorregulado sigue subiendo, porque ahí la ganancia hipóxica es "
                           "real y la entrega convectiva de verdad se sostiene",
})
#: El resultado que ninguna regla arregla, y que es el fondo de FD-A5-04.
CONVECTIVE_LIMIT = ("la entrega cerebral convectiva (flujo x contenido) NO es monótona en la saturación: en el "
                    "paciente con flujo, hemoglobina y PAM normales, bajar la SpO2 de 97 a 73 la SUBE a 1,1214, "
                    "porque la vasodilatación hipóxica (1,4946) supera la caída de contenido (0,7503). Eso es "
                    "fisiológicamente cierto y es exactamente por lo que una hipoxemia aislada NO se puede leer en "
                    "una coordenada de entrega: el daño de la hipoxemia viaja por el gradiente DIFUSIVO de presión "
                    "parcial, no por el flujo de contenido. Ningún umbral de la rampa de entrega arregla esto")
CEREBRAL_STATUS = "DEVELOPMENT_CANDIDATE_REGION_NO_WITNESS_CHOSEN"
CEREBRAL_IDENTIFIABILITY = MappingProxyType({
    "autoregulation_lower_limit": "WEAKLY_IDENTIFIED: rango clásico; desplazado en el hipertenso crónico, que "
                                  "ninguna familia declara",
    "hypoxic_vasodilation": "WEAKLY_IDENTIFIED: el sentido y la saturación están descritos; la magnitud no está "
                            "identificada en este simulador",
    "pao2_bounds": "STRUCTURAL: los dos extremos encierran el tramo donde la respuesta hipóxica aparece; la forma "
                   "entre ellos es la rampa que el núcleo ya usa, no una curva nueva",
})


def cerebral_flow_fraction(map_mm_hg: float, *, witness: str = "CENTER_REFERENCE") -> float:
    """El flujo cerebral como fracción del basal por la vía de la presión: 1 mientras la PAM esté en el plató de la
    autorregulación, y proporcional a la PAM por debajo del límite inferior (flujo pasivo a la presión)."""
    if witness not in AUTOREGULATION_LOWER_LIMIT_WITNESSES:
        raise NotPartOfThisCandidate(f"{witness!r} is not one of {list(AUTOREGULATION_LOWER_LIMIT_WITNESSES)}")
    limit = AUTOREGULATION_LOWER_LIMIT_WITNESSES[witness]
    return min(1.0, max(0.0, float(map_mm_hg)) / limit)


def hypoxic_vasodilation(pao2: float, *, witness: str = "CENTER_REFERENCE") -> float:
    """Cuánto sube el flujo cerebral por la hipoxemia: 1 (nada) en el techo de PaO2 y el factor del testigo en el
    suelo, con la MISMA rampa monótona saturante que el núcleo usa para todas sus señales (`encephalopathy.ramp`)."""
    if witness not in HYPOXIC_VASODILATION_WITNESSES:
        raise NotPartOfThisCandidate(f"{witness!r} is not one of {list(HYPOXIC_VASODILATION_WITNESSES)}")
    _, en, _ = _core()
    share = en.ramp(float(pao2), en.SignalMapping(HYPOXIC_VASODILATION_PAO2_CEILING,
                                                  HYPOXIC_VASODILATION_PAO2_FLOOR), en.LOW)
    return 1.0 + share * (HYPOXIC_VASODILATION_WITNESSES[witness] - 1.0)


def available_hypoxic_gain(pressure_flow: float, raw_gain: float, *, rule: str) -> float:
    """La ganancia hipóxica que de verdad queda, según cómo se reparta la reserva vasodilatadora con la presión."""
    if rule not in VASODILATORY_RESERVE_RULES:
        raise NotPartOfThisCandidate(f"{rule!r} is not one of {list(VASODILATORY_RESERVE_RULES)}")
    if rule == PRODUCT:
        return float(raw_gain)
    if rule == GRADED_SHARED_RESERVE:
        return 1.0 + (float(raw_gain) - 1.0) * min(1.0, max(0.0, float(pressure_flow)))
    return float(raw_gain) if float(pressure_flow) >= 1.0 else 1.0


def cerebral_availability(state, anchors, profile, *, autoregulation: str = "CENTER_REFERENCE",
                          vasodilation: str = "CENTER_REFERENCE", regional_gain: str = "CENTER_REFERENCE",
                          shunt: str = "NONE", reserve_rule: str = GRADED_SHARED_RESERVE) -> dict:
    """La disponibilidad cerebral de oxígeno: flujo cerebral relativo por contenido arterial relativo.

    Por qué no es la entrega sistémica escalada, y el número lo enseña en los dos sentidos:
      - la autorregulación la **sostiene** mientras la PAM aguante, aunque el gasto caiga;
      - la vasodilatación hipóxica **compensa** parte de la caída de contenido, de modo que una hipoxemia aislada
        pesa menos en el cerebro que en la entrega sistémica —y cuánta compensa depende de `reserve_rule`, porque la
        presión y la hipoxemia gastan la MISMA reserva vasodilatadora—;
      - y cuando la PAM cae por debajo del límite, el flujo cerebral pasa a ser pasivo y la disponibilidad cae **más
        rápido** que la entrega sistémica.
    El contenido se lee con el oxígeno disuelto contado, que es la aproximación que L1b encontró material.
    """
    _, _, dv = _core()
    reading = dv.derive(state, anchors, profile)
    _, _, spo2, _ = dv._perfusion(state, anchors, profile)
    pao2 = dv.pao2_from_oxygen_saturation(float(spo2))
    pressure_part = cerebral_flow_fraction(reading.map, witness=autoregulation)
    raw_gain = hypoxic_vasodilation(pao2, witness=vasodilation)
    hypoxic_part = available_hypoxic_gain(pressure_part, raw_gain, rule=reserve_rule)
    nutritive = regional_fraction(state, gain_witness=regional_gain, shunt_witness=shunt)["nutritive_fraction"]
    content = (arterial_content(state.hb, spo2, pao2)
               / arterial_content(anchors.hb, anchors.spo2, dv.pao2_from_oxygen_saturation(float(anchors.spo2))))
    flow = pressure_part * hypoxic_part * nutritive
    systemic = systemic_delivery(state, anchors, profile)
    return {"map": round(float(reading.map), 4), "pao2": round(float(pao2), 4),
            "autoregulation_witness": autoregulation, "vasodilation_witness": vasodilation,
            "reserve_rule": reserve_rule, "chosen_reserve_rule": CHOSEN_RESERVE_RULE,
            "pressure_dependent_flow": round(float(pressure_part), 6),
            "hypoxic_vasodilation_unshared": round(float(raw_gain), 6),
            "hypoxic_vasodilation": round(float(hypoxic_part), 6),
            "nutritive_fraction": round(float(nutritive), 6),
            "cerebral_flow_relative": round(float(flow), 6),
            "arterial_content_relative": round(float(content), 6),
            "cerebral_availability": round(float(flow * content), 6),
            "systemic_delivery_arrival_referenced": systemic["arrival_referenced"],
            "decoupled_from_systemic": round(float(flow * content) - systemic["arrival_referenced"], 6),
            "status": CEREBRAL_STATUS}


def cerebral_availability_at_saturation(state, anchors, profile, saturation: float, *,
                                        autoregulation: str = "CENTER_REFERENCE",
                                        vasodilation: str = "CENTER_REFERENCE",
                                        reserve_rule: str = GRADED_SHARED_RESERVE) -> float:
    """La disponibilidad cerebral del MISMO estado con otra saturación arterial impuesta.

    Una sonda, no un estado del núcleo: el flujo, la hemoglobina y la PAM son los que el estado tiene, y lo único que
    cambia es la saturación. Hace falta porque en los dos casos de hemorragia la FiO2 de llegada ya es aire ambiente,
    así que bajando la FiO2 no se les puede desaturar, y la pregunta «¿qué le hace a ESTE paciente una hipoxemia?» no
    se puede responder sobre otro paciente.
    """
    _, _, dv = _core()
    reading = dv.derive(state, anchors, profile)
    pao2 = dv.pao2_from_oxygen_saturation(float(saturation))
    pressure_part = cerebral_flow_fraction(reading.map, witness=autoregulation)
    gain = available_hypoxic_gain(pressure_part, hypoxic_vasodilation(pao2, witness=vasodilation), rule=reserve_rule)
    content = (arterial_content(state.hb, float(saturation), pao2)
               / arterial_content(anchors.hb, anchors.spo2, dv.pao2_from_oxygen_saturation(float(anchors.spo2))))
    return float(pressure_part * gain * content)


# -- L3b · la lectura DIFUSIVA, que es la que la hipoxemia necesita --------------------------------------------------

CONVECTIVE = "CONVECTIVE_BULK_DELIVERY"
DIFFUSIVE = "DIFFUSIVE_DRIVING_PRESSURE"
CEREBRAL_READINGS = (CONVECTIVE, DIFFUSIVE)
CEREBRAL_READING_MEANING = MappingProxyType({
    CONVECTIVE: "flujo cerebral x contenido arterial: cuántos mL de O2 por minuto llegan. Es lo que el núcleo lee "
                "hoy (escalado) y lo que la autorregulación y la vasodilatación hipóxica sostienen",
    DIFFUSIVE: "la presión parcial que empuja el oxígeno del capilar a la mitocondria. Cae con la saturación "
               "SIEMPRE, porque sale de la misma curva de disociación, y no la compensa ningún aumento de flujo",
})
#: Dónde empieza y dónde se completa la caída del gradiente difusivo, en mmHg de PaO2. Es una región con testigos y
#: NINGUNO está elegido. El techo es el mismo que la respuesta vasodilatadora usa, a propósito: es el tramo donde la
#: curva de disociación deja de proteger el contenido y la presión parcial se desploma.
DIFFUSIVE_PAO2_NORMAL_WITNESSES = MappingProxyType({"LOW": 50.0, "CENTER_REFERENCE": 60.0, "HIGH": 70.0})
DIFFUSIVE_PAO2_SEVERE_WITNESSES = MappingProxyType({"LOW": 20.0, "CENTER_REFERENCE": 25.0, "HIGH": 30.0})


def diffusive_shortfall(state, anchors, profile, *, witness: str = "CENTER_REFERENCE",
                        saturation: float | None = None) -> dict:
    """La parte difusiva: cuánto ha caído la presión parcial que empuja el oxígeno al tejido, en [0, 1].

    Con la MISMA rampa monótona saturante del núcleo (`encephalopathy.ramp`) sobre la PaO2 que la ODC del núcleo
    devuelve. Monótona en la saturación por construcción: ningún aumento de flujo la compensa, que es justo la
    diferencia con la lectura convectiva.
    """
    if witness not in DIFFUSIVE_PAO2_NORMAL_WITNESSES:
        raise NotPartOfThisCandidate(f"{witness!r} is not one of {list(DIFFUSIVE_PAO2_NORMAL_WITNESSES)}")
    _, en, dv = _core()
    spo2 = float(dv._perfusion(state, anchors, profile)[2] if saturation is None else saturation)
    pao2 = dv.pao2_from_oxygen_saturation(spo2)
    mapping = en.SignalMapping(DIFFUSIVE_PAO2_NORMAL_WITNESSES[witness], DIFFUSIVE_PAO2_SEVERE_WITNESSES[witness])
    return {"witness": witness, "spo2": round(spo2, 4), "pao2": round(float(pao2), 4),
            "normal_bound": mapping.normal, "severe_bound": mapping.severe,
            "diffusive_shortfall": round(float(en.ramp(pao2, mapping, en.LOW)), 6),
            "reading": DIFFUSIVE, "compensated_by_flow": False}


# -- L3c · la variante de extremo capilar: la difusiva que SÍ lee el flujo y la hemoglobina --------------------------

ARTERIAL_PO2 = "ARTERIAL_PO2"
END_CAPILLARY_PO2 = "END_CAPILLARY_PO2"
DIFFUSIVE_VARIANTS = (ARTERIAL_PO2, END_CAPILLARY_PO2)
CHOSEN_DIFFUSIVE_VARIANT = None
#: POR QUÉ HAY DOS. La variante arterial depende SÓLO de la saturación, de modo que la misma SpO2 da la misma carga en
#: dos pacientes distintos: eso es precisamente la relación automática SpO2 -> categoría que el mandato prohíbe. La de
#: extremo capilar descuenta de la saturación arterial lo que el tejido tiene que extraer, y esa extracción depende
#: del flujo, de la hemoglobina y de la demanda: dos pacientes con la misma SpO2 ya NO leen lo mismo.
DIFFUSIVE_VARIANT_MEANING = MappingProxyType({
    ARTERIAL_PO2: "la PaO2 sola: monótona en la saturación, ciega al flujo y a la hemoglobina, y por eso un mapa "
                  "automático de SpO2 a categoría",
    END_CAPILLARY_PO2: "la PO2 al final del capilar, tras descontar la extracción que la demanda obliga: lee el "
                       "flujo, la hemoglobina y la demanda, así que la misma SpO2 pesa distinto en cada paciente",
})
#: La diferencia arterio-venosa de saturación en el estado BASAL del paciente, en puntos. Región con testigos,
#: ninguno elegido. 25 puntos es la diferencia de libro (SaO2 97 / SvO2 72) y está aquí como centro de la región.
NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES = MappingProxyType({"LOW": 20.0, "CENTER_REFERENCE": 25.0, "HIGH": 30.0})
#: La PO2 capilar a la que el gradiente difusivo se considera agotado, en mmHg. Región con testigos, ninguno elegido.
CRITICAL_CAPILLARY_PO2_WITNESSES = MappingProxyType({"LOW": 15.0, "CENTER_REFERENCE": 20.0, "HIGH": 25.0})


def end_capillary_saturation(state, anchors, profile, *, saturation: float | None = None,
                             av_witness: str = "CENTER_REFERENCE") -> dict:
    """La saturación al final del capilar: la arterial menos lo que el tejido extrae.

    La extracción crece cuando la capacidad convectiva (hemoglobina x flujo) baja o cuando la demanda sube, con la
    misma aritmética de índices del núcleo: la capacidad es el índice de entrega dividido por la parte de saturación,
    y la diferencia arterio-venosa escala con demanda / capacidad. Se ancla al BASAL del paciente —índice de entrega
    1 y demanda basal—, no al arribo: es la referencia que el mandato pide y la que no borra un déficit previo.
    """
    if av_witness not in NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES:
        raise NotPartOfThisCandidate(f"{av_witness!r} is not one of "
                                     f"{list(NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES)}")
    _, _, dv = _core()
    spo2 = float(dv._perfusion(state, anchors, profile)[2] if saturation is None else saturation)
    delivery_index = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
    if saturation is not None and float(dv._perfusion(state, anchors, profile)[2]) > 0.0:
        # La sonda cambia sólo la saturación: el índice de entrega se reescala por ella y nada más.
        delivery_index *= spo2 / float(dv._perfusion(state, anchors, profile)[2])
    capacity = delivery_index / (spo2 / float(anchors.spo2)) if spo2 > 0.0 else 0.0
    demand = float(state.aux.oxygen_demand)
    normal_av = NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES[av_witness]
    extraction = normal_av * demand / capacity if capacity > 0.0 else 100.0
    return {"av_witness": av_witness, "arterial_saturation": round(spo2, 4),
            "convective_capacity": round(float(capacity), 6), "demand_index": round(demand, 6),
            "extraction_points": round(float(min(100.0, extraction)), 4),
            "end_capillary_saturation": round(max(0.0, spo2 - min(100.0, extraction)), 4),
            "baseline_extraction_points": normal_av,
            "anchored_to": PHYSIOLOGICAL_BASELINE}


def diffusive_shortfall_end_capillary(state, anchors, profile, *, saturation: float | None = None,
                                      av_witness: str = "CENTER_REFERENCE",
                                      critical_witness: str = "CENTER_REFERENCE") -> dict:
    """El déficit difusivo leído al final del capilar, contra la PO2 capilar del propio BASAL del paciente.

    El límite normal **no** es un número elegido: es la PO2 de extremo capilar que ese mismo paciente tendría con su
    entrega basal (índice 1) y su demanda basal, así que la rampa lee 0 en su basal por construcción —la condición de
    admisibilidad que `encephalopathy.admissible_support` ya exige—. Sólo el límite severo es una región con testigos.
    """
    if critical_witness not in CRITICAL_CAPILLARY_PO2_WITNESSES:
        raise NotPartOfThisCandidate(f"{critical_witness!r} is not one of {list(CRITICAL_CAPILLARY_PO2_WITNESSES)}")
    _, en, dv = _core()
    now = end_capillary_saturation(state, anchors, profile, saturation=saturation, av_witness=av_witness)
    baseline_end_capillary = max(0.0, float(anchors.spo2)
                                 - NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES[av_witness])
    normal_bound = dv.pao2_from_oxygen_saturation(baseline_end_capillary)
    severe_bound = CRITICAL_CAPILLARY_PO2_WITNESSES[critical_witness]
    pao2 = dv.pao2_from_oxygen_saturation(float(now["end_capillary_saturation"]))
    if not severe_bound < normal_bound:
        raise NotPartOfThisCandidate("the critical capillary PO2 must lie below the patient's baseline one")
    return {"variant": END_CAPILLARY_PO2, "av_witness": av_witness, "critical_witness": critical_witness,
            "arterial_saturation": now["arterial_saturation"],
            "end_capillary_saturation": now["end_capillary_saturation"],
            "extraction_points": now["extraction_points"],
            "end_capillary_pao2": round(float(pao2), 4),
            "baseline_end_capillary_pao2": round(float(normal_bound), 4), "severe_bound": severe_bound,
            "diffusive_shortfall": round(float(en.ramp(pao2, en.SignalMapping(normal_bound, severe_bound), en.LOW)), 6),
            "reads_flow_and_haemoglobin": True, "anchored_to": PHYSIOLOGICAL_BASELINE}


#: CÓMO SE JUNTAN LA LECTURA CONVECTIVA Y LA DIFUSIVA, que es la decisión clínica que FD-A5-04 deja abierta. Tres
#: respuestas, ninguna elegida, y las tres distintas en la clínica:
#:   WORST_OF_BOTH   el cerebro sufre si FALLA CUALQUIERA de las dos: la que más empuja manda (el `max` que la
#:                   Enmienda 2 ya usa para no sumar insultos correlacionados).
#:   BOTH_REQUIRED   hace falta que fallen las dos (el `min`, la conjunción que el colapso blando usa).
#:   CONVECTIVE_ONLY lo que el núcleo hace hoy: la difusiva no existe.
WORST_OF_BOTH = "WORST_OF_BOTH"
BOTH_REQUIRED = "BOTH_REQUIRED"
CONVECTIVE_ONLY = "CONVECTIVE_ONLY"
CEREBRAL_COMPOSITION_RULES = (WORST_OF_BOTH, BOTH_REQUIRED, CONVECTIVE_ONLY)
CHOSEN_COMPOSITION_RULE = None


def cerebral_burden(state, anchors, profile, *, rule: str = WORST_OF_BOTH, witness: str = "CENTER_REFERENCE",
                    autoregulation: str = "CENTER_REFERENCE", vasodilation: str = "CENTER_REFERENCE",
                    reserve_rule: str = GRADED_SHARED_RESERVE, amendment_witness: str = "CENTER_REFERENCE",
                    saturation: float | None = None, variant: str = ARTERIAL_PO2) -> dict:
    """La carga cerebral en [0, 1], antes de cualquier categoría: la convectiva y la difusiva, juntas por la regla.

    La convectiva se pasa por la MISMA rampa de la Enmienda 2 y con sus MISMOS cortes —no se mueve ningún umbral—,
    sólo que sobre la disponibilidad cerebral en vez de sobre la entrega sistémica relativa al arribo.
    """
    sc, _, _ = _core()
    if rule not in CEREBRAL_COMPOSITION_RULES:
        raise NotPartOfThisCandidate(f"{rule!r} is not one of {list(CEREBRAL_COMPOSITION_RULES)}")
    amendment = sc.WITNESSES[amendment_witness]
    if saturation is None:
        convective = cerebral_availability(state, anchors, profile, autoregulation=autoregulation,
                                           vasodilation=vasodilation, reserve_rule=reserve_rule)
        availability = convective["cerebral_availability"]
    else:
        availability = cerebral_availability_at_saturation(
            state, anchors, profile, saturation, autoregulation=autoregulation, vasodilation=vasodilation,
            reserve_rule=reserve_rule)
    convective_burden = float(sc.delivery_failure(float(availability), amendment))
    if variant == END_CAPILLARY_PO2:
        diffusive = diffusive_shortfall_end_capillary(state, anchors, profile, saturation=saturation)
    elif variant == ARTERIAL_PO2:
        diffusive = diffusive_shortfall(state, anchors, profile, witness=witness, saturation=saturation)
    else:
        raise NotPartOfThisCandidate(f"{variant!r} is not one of {list(DIFFUSIVE_VARIANTS)}")
    parts = {CONVECTIVE: convective_burden, DIFFUSIVE: float(diffusive["diffusive_shortfall"])}
    if rule == WORST_OF_BOTH:
        burden = max(parts.values())
    elif rule == BOTH_REQUIRED:
        burden = min(parts.values())
    else:
        burden = parts[CONVECTIVE]
    return {"rule": rule, "chosen_composition_rule": CHOSEN_COMPOSITION_RULE, "diffusive_variant": variant,
            "chosen_diffusive_variant": CHOSEN_DIFFUSIVE_VARIANT,
            "cerebral_availability": round(float(availability), 6), "parts": {k: round(v, 6) for k, v in parts.items()},
            "cerebral_burden": round(float(burden), 6),
            "set_by": [name for name, value in parts.items() if value == burden and burden > 0.0],
            "amendment_witness": amendment_witness, "diffusive_witness": witness,
            "moves_any_core_threshold": MOVES_ANY_CORE_THRESHOLD}


#: Las saturaciones sobre las que se comprueba el sentido. No son umbrales: son los puntos de la sonda.
DESATURATION_PROBE = (97.0, 92.0, 88.0, 84.0, 80.0, 76.0, 73.3, 70.0, 65.0, 60.0)


def desaturation_monotonicity(state, anchors, profile, *, reserve_rule: str = GRADED_SHARED_RESERVE,
                              autoregulation: str = "CENTER_REFERENCE",
                              vasodilation: str = "CENTER_REFERENCE") -> dict:
    """La invariante que separa las tres reglas: bajar la saturación NUNCA debe subir la disponibilidad cerebral.

    No es una magnitud ni una calibración; es el sentido del mecanismo. Una regla que la viola está mal construida,
    y decirlo no exige haber elegido ningún número.
    """
    values = [(sat, round(cerebral_availability_at_saturation(
        state, anchors, profile, sat, autoregulation=autoregulation, vasodilation=vasodilation,
        reserve_rule=reserve_rule), 6)) for sat in DESATURATION_PROBE]
    rises = [(a[0], b[0], round(b[1] - a[1], 6)) for a, b in zip(values, values[1:]) if b[1] > a[1]]
    return {"reserve_rule": reserve_rule, "verdict": RESERVE_RULE_VERDICT[reserve_rule],
            "availability_by_saturation": values, "monotone_non_increasing": not rises,
            "rises": rises, "worst_rise": max((r[2] for r in rises), default=0.0)}


# -- L4 y L5 · la capacidad compensatoria y la demanda ------------------------------------------------------------------

def compensatory_and_demand(state, anchors, profile) -> dict:
    """La reserva de extracción, la entrega crítica y la demanda del minuto, todas del núcleo y ninguna inventada.

    La reserva por omisión es 1,0 y el propio núcleo dice de ella que es «el modelo previo a P2I-2P conservado como
    omisión neutra, no un valor fisiológico»: con reserva 1 la entrega normal y la crítica coinciden y **no hay
    capacidad compensatoria modelada**. La demanda basal de las dos familias migradas es 1,0 y ningún modificador la
    mueve, así que la capa de demanda **existe en el núcleo y no está ejercitada** por ninguna de ellas.
    """
    _, _, dv = _core()
    demand = float(state.aux.oxygen_demand)
    reserve = float(profile.oxygen_extraction_reserve)
    delivery = dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors)
    critical = demand / reserve
    deficit = dv.effective_oxygen_deficit(demand, delivery, reserve)
    return {"demand_index": round(demand, 6), "demand_baseline": float(anchors.metabolic_demand_baseline),
            "demand_moved_from_baseline": round(demand - float(anchors.metabolic_demand_baseline), 6),
            "extraction_reserve": reserve, "reserve_models_compensation": reserve > 1.0,
            "delivery_index": round(float(delivery), 6), "critical_delivery": round(critical, 6),
            "supply_ratio": round(float(delivery) / demand, 6),
            "effective_deficit": round(float(deficit), 6),
            "deficit_fraction_of_demand": round(float(deficit) / demand, 6),
            "core_consciousness_reads_this": False}


# -- L6 · la duración de la agresión --------------------------------------------------------------------------------

def insult_duration(signals, *, witness: str = "CENTER_REFERENCE", initial: float = 0.0) -> dict:
    """Lo que la memoria del núcleo hace con una secuencia de señal: la misma integral, sin constante nueva.

    Separa un instante profundo de una agresión sostenida superficial, que es lo que el mandato pide distinguir. Las
    constantes son las de la Enmienda 2, leídas de su testigo y no redeclaradas aquí.
    """
    sc, en, _ = _core()
    if witness not in sc.WITNESSES:
        raise NotPartOfThisCandidate(f"{witness!r} is not one of the Amendment-2 witnesses")
    amendment = sc.WITNESSES[witness]
    memory = en.EncephalopathyProfile(burden_rise_tau=amendment.burden_rise_tau,
                                      burden_clear_tau=amendment.burden_clear_tau)
    course = en.burden_course([float(s) for s in signals], 1.0, memory, initial)
    return {"witness": witness, "tau_rise": amendment.burden_rise_tau, "tau_clear": amendment.burden_clear_tau,
            "signal_peak": round(max([0.0] + [float(s) for s in signals]), 6),
            "burden_peak": round(max(course), 6), "burden_final": round(course[-1], 6),
            "minutes": len(signals), "course": [round(v, 6) for v in course]}


def pre_arrival_insult(anchors) -> dict:
    """Lo que el paciente traía integrado al llegar, que el curso del encuentro no puede explicar: la deuda y el
    exceso de lactato declarados en el arribo. Es la parte de L6 que vive en la referencia BASAL."""
    return {"arrival_oxygen_debt_index_minutes": float(anchors.arrival_oxygen_debt),
            "arrival_lactate_excess_mmol_l": float(anchors.arrival_lactate_excess),
            "accrued_before_the_encounter": float(anchors.arrival_oxygen_debt) > 0.0,
            "read_by_core_consciousness": False}


# -- L7 · la manifestación observable, y la prohibición de atajarla ---------------------------------------------------

def observable_level(load: float) -> int:
    """La categoría, derivada UNA sola vez desde la carga, con la escala del núcleo y ninguna propia."""
    sc, _, _ = _core()
    return sc.category_index(float(load))


NO_SPO2_TO_CATEGORY = ("una SpO2 no determina una categoría de consciencia: el mismo 73 % es una cosa con "
                       "hemoglobina 13, flujo 1,0 y PAM 90, y otra con hemoglobina 6,7, flujo 0,67 y PAM 44. La "
                       "medición de este módulo lo cuantifica; el atajo no existe y pedirlo falla cerrado")


def category_from_spo2(*_args, **_kwargs):
    """No existe. Está aquí para que el atajo falle cerrado y no se escriba por descuido en otro sitio."""
    raise NotPartOfThisCandidate(NO_SPO2_TO_CATEGORY)


# -- la atribución logarítmica: herramienta explicativa, no causa demostrada --------------------------------------------

ATTRIBUTION_IS = "MATHEMATICAL_CONTRIBUTION_NOT_DEMONSTRATED_PHYSIOLOGICAL_CAUSATION"
#: Los cuatro mecanismos que el núcleo mete en el MISMO factor de flujo. Atribuir una caída de flujo a hipovolemia
#: sin mirar los cuatro es una suposición, no una medición.
FLOW_MECHANISMS = ("PUMP", "RHYTHM", "PRELOAD", "AFTERLOAD")
FLOW_MECHANISM_FIELD = MappingProxyType({
    "PUMP": "state.P, que además ESCALA la curva de precarga (pump_preload_coupling): no es un factor independiente",
    "RHYTHM": "state.R.output_factor sobre el del arribo",
    "PRELOAD": "derived.preload_position(state) / preload_position(volume=0), que depende de V y TAMBIÉN de P",
    "AFTERLOAD": "1 / (1 + afterload_sensitivity x (T - 1)): el tono por encima del de llegada baja el gasto",
})


def flow_attribution(state, anchors, profile) -> dict:
    """El segundo nivel del reparto: el factor de flujo es a su vez un producto EXACTO de cuatro factores.

    `output_rel = P x (ritmo/ritmo_a) x precarga_rel x poscarga`, así que el mismo reparto logarítmico que la
    atribución de entrega hace entre flujo, transportador y saturación se puede hacer **dentro** del flujo. Lo que
    la medición enseña es doble: el reparto es exacto, y aun así **no identifica el mecanismo**, porque P entra en
    dos factores y porque dos estados distintos pueden dar el mismo `output_rel`.
    """
    _, _, dv = _core()
    output_rel = dv._perfusion(state, anchors, profile)[0]
    preload = (dv.preload_position(state, anchors, profile)
               / dv.preload_position(state, anchors, profile, volume=0.0))
    factors = {"PUMP": float(state.P),
               "RHYTHM": float(state.R.output_factor) / float(anchors.rhythm.output_factor),
               "PRELOAD": float(preload),
               "AFTERLOAD": 1.0 / (1.0 + float(profile.afterload_sensitivity) * (float(state.T) - 1.0))}
    product = math.prod(factors.values())
    shortfall = {name: max(0.0, -math.log(max(1e-9, value))) for name, value in factors.items()}
    total = sum(shortfall.values())
    return {"output_rel": round(float(output_rel), 6), "product_of_factors": round(product, 6),
            "product_reproduces_output": round(product - float(output_rel), 9) == 0.0,
            "factors": {k: round(v, 6) for k, v in factors.items()},
            "log_shortfall": {k: round(v, 6) for k, v in shortfall.items()},
            "share": {k: round((v / total if total > 0.0 else 0.0), 6) for k, v in shortfall.items()},
            "attribution_is": ATTRIBUTION_IS,
            "identifies_the_mechanism": False,
            "why_not": "P escala la curva de precarga, así que el factor PRELOAD no es sólo volumen; y estados con "
                       "mecanismos distintos dan el mismo output_rel (ver equifinality_of_flow)"}


def equifinality_of_flow(state, anchors, profile, *, volume_loss_ml: float = 200.0) -> dict:
    """La prueba de que el factor de flujo no nombra una causa: el pump que reproduce EXACTAMENTE el mismo gasto que
    una pérdida de volumen. Mismo `output_rel`, misma entrega, mismo reparto logarítmico, tratamiento opuesto."""
    import dataclasses
    _, _, dv = _core()
    hypovolaemic = dataclasses.replace(state, V=float(state.V) - float(volume_loss_ml))
    target = dv._perfusion(hypovolaemic, anchors, profile)[0]
    low, high = 0.0, 1.0
    for _ in range(80):
        mid = (low + high) / 2.0
        if dv._perfusion(dataclasses.replace(state, P=mid), anchors, profile)[0] < target:
            low = mid
        else:
            high = mid
    pump = dataclasses.replace(state, P=(low + high) / 2.0)
    return {"volume_loss_ml": float(volume_loss_ml),
            "hypovolaemic_output_rel": round(float(target), 6),
            "pump_factor_that_matches": round(float(pump.P), 6),
            "pump_output_rel": round(float(dv._perfusion(pump, anchors, profile)[0]), 6),
            "hypovolaemic_delivery": round(float(dv._perfusion(hypovolaemic, anchors, profile)[3]), 6),
            "pump_delivery": round(float(dv._perfusion(pump, anchors, profile)[3]), 6),
            "indistinguishable_in_the_flow_factor": True,
            "opposite_treatment": "volumen contra inotrópico: la misma lectura, dos manejos contrarios"}


# -- la lectura entera ----------------------------------------------------------------------------------------------

#: Qué claves de `compensatory_and_demand` pertenecen a cada una de sus dos capas. Están juntas en una lectura porque
#: la suficiencia es un cociente de las dos, y separadas aquí porque son dos capas y no una.
RESERVE_KEYS = ("extraction_reserve", "reserve_models_compensation", "critical_delivery", "delivery_index",
                "supply_ratio", "effective_deficit", "deficit_fraction_of_demand", "core_consciousness_reads_this")
DEMAND_KEYS = ("demand_index", "demand_baseline", "demand_moved_from_baseline", "core_consciousness_reads_this")


def layered_reading(state, anchors, profile, **witnesses) -> dict:
    """Las siete capas de un estado, cada una con su número y ninguna derivada de otra."""
    balance = compensatory_and_demand(state, anchors, profile)
    return {
        "candidate": CANDIDATE_ID,
        SYSTEMIC_DELIVERY: systemic_delivery(state, anchors, profile),
        REGIONAL_DISTRIBUTION: regional_fraction(state, **{k: v for k, v in witnesses.items()
                                                           if k in ("gain_witness", "shunt_witness")}),
        CEREBRAL_AVAILABILITY: cerebral_availability(state, anchors, profile,
                                                     **{k: v for k, v in witnesses.items()
                                                        if k in ("autoregulation", "vasodilation")}),
        COMPENSATORY_RESERVE: {k: balance[k] for k in RESERVE_KEYS},
        METABOLIC_DEMAND: {k: balance[k] for k in DEMAND_KEYS},
        INSULT_DURATION: pre_arrival_insult(anchors),
        OBSERVABLE_MANIFESTATION: {"derived_once_at_the_end": True, "from": "the combined burden, never from SpO2",
                                   "spo2_shortcut": NO_SPO2_TO_CATEGORY},
    }


def statement() -> dict:
    return {"candidate": CANDIDATE_ID, "finding": FINDING, "clinically_approved": CLINICALLY_APPROVED,
            "edits_the_core": EDITS_THE_CORE, "writes_the_core_level": WRITES_THE_CORE_LEVEL,
            "moves_any_core_threshold": MOVES_ANY_CORE_THRESHOLD, "chosen_witness": CHOSEN_WITNESS,
            "approved_magnitude": APPROVED_MAGNITUDE, "decision_reference": DECISION_REFERENCE,
            "layers": {name: {"meaning": LAYER_MEANING[name], "source": LAYER_SOURCE[name][0],
                              "status": LAYER_SOURCE[name][1]} for name in LAYERS},
            "references": {name: list(REFERENCE_FIELDS[name]) for name in REFERENCES},
            "read_by_core_consciousness": list(READ_BY_CORE_CONSCIOUSNESS),
            "delivery_approximations": {k: {"what": v[0], "verdict": v[1]}
                                        for k, v in DELIVERY_APPROXIMATIONS.items()},
            "attribution_is": ATTRIBUTION_IS,
            "no_spo2_to_category": NO_SPO2_TO_CATEGORY,
            "convective_limit": CONVECTIVE_LIMIT,
            "cerebral_readings": dict(CEREBRAL_READING_MEANING),
            "cerebral_composition_rules": list(CEREBRAL_COMPOSITION_RULES),
            "chosen_composition_rule": CHOSEN_COMPOSITION_RULE,
            "diffusive_variants": dict(DIFFUSIVE_VARIANT_MEANING),
            "chosen_diffusive_variant": CHOSEN_DIFFUSIVE_VARIANT,
            "vasodilatory_reserve_rules": {name: RESERVE_RULE_VERDICT[name] for name in VASODILATORY_RESERVE_RULES},
            "chosen_reserve_rule": CHOSEN_RESERVE_RULE,
            "witness_regions": {"autoregulation_lower_limit_mm_hg": dict(AUTOREGULATION_LOWER_LIMIT_WITNESSES),
                                "hypoxic_vasodilation_factor": dict(HYPOXIC_VASODILATION_WITNESSES),
                                "arrival_pao2_for_dissolved_oxygen": dict(ARRIVAL_PAO2_WITNESSES),
                                "spo2_measurement_bias_points": dict(MEASUREMENT_BIAS_WITNESSES)},
            "cerebral_identifiability": dict(CEREBRAL_IDENTIFIABILITY)}
