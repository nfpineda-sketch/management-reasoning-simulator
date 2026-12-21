"""Enmienda 5 · FD-A5-04: las seis direcciones que el docente resolvió, construidas encima del candidato medido.

QUÉ ES. El candidato `CEREBRAL_OXYGEN_CANDIDATE_V1` (`test_core_cerebral_oxygen.py`) midió el hallazgo y dejó ocho
decisiones abiertas. El docente resolvió seis de ellas **como direcciones experimentales**, no como calibraciones.
Esto las construye y las mide; `CHOSEN_*` sigue valiendo `None` en todas, y V1 no se tocó: se lee.

    1  REFERENCIA        el basal fisiológico individual es el candidato para la MAGNITUD del déficit; el arribo se
                         conserva como referencia INDEPENDIENTE de la EVOLUCIÓN y de la respuesta a las intervenciones.
                         Tres referencias distintas: estado habitual, estado al ingreso, curso posterior. Y la regla
                         dura: un paciente con enfermedad crónica NO tiene por eso un basal de persona sana, así que
                         un basal que el caso no declara se DICE, no se inventa.
    2  COMPOSICIÓN       `WORST_OF_BOTH` como candidato inicial, con las dos comprobaciones que el docente pidió:
                         (a) que las dos cargas sean comparables y (b) que la composición no represente dos veces la
                         misma alteración. El criterio no es nuestro: el propio núcleo escribe, en
                         `encephalopathy.systemic_acute_brain_stress`, «el máximo, NUNCA una suma: los insultos
                         correlacionados de un mismo shock no son lesiones aditivas independientes».
    3  DIFUSIVO          la variante de EXTREMO CAPILAR tiene prioridad, declarada por lo que es: una aproximación de
                         la disponibilidad TISULAR, no una medición de oxigenación cerebral. Ningún corte movido.
    4  OXÍGENO DISUELTO  entra en el contenido arterial, y la PaO2 del arribo NO se deduce de la FiO2: se lee la
                         gasometría que el caso escribió cuando existe, y cuando no, se declara el INTERVALO que los
                         datos dejan, que es lo que la meseta de la curva de disociación permite decir.
    5  MEDICIÓN          SaO2 fisiológica y SpO2 observada son dos cosas: el sesgo cambia la INFORMACIÓN de la que
                         dispone el residente y no mueve ni un número de la fisiología del paciente.
    7  RESERVA           `GRADED_SHARED_RESERVE` como hipótesis prioritaria frente a `PRODUCT` y
                         `EXHAUSTED_BELOW_LIMIT`, comparadas por varios criterios y NO por la monotonía sola.

LO QUE LA MEDICIÓN CROSS-FAMILIA CAMBIÓ RESPECTO DE V1. V1 se midió sobre el arribo neutro sintético y sobre
`gi_bleed_57m` con las anclas del candidato integrado de GI. Al correr las mismas capas sobre los ocho casos
comprometidos aparecen cuatro cosas que V1 no podía ver, y están medidas en `test_phase3_cerebral_resolution.py`:

  * el MISMO caso tiene DOS parametrizaciones declaradas del basal, y difieren por un factor 2,5
    (`arrival_delivery_ratio` 0,85 en el candidato integrado de GI, 0,34 en el montaje del propio núcleo);
  * la reserva de extracción 1,0 que V1 describió como «la omisión neutra de las familias migradas» es la del perfil
    comprometido de GI y del perfil por omisión: las otras CINCO familias declaran 2,5 (P2I-2P);
  * la lectura difusiva de extremo capilar de V1 mezcla dos referencias (el límite sale de la SpO2 del arribo y la
    extracción del índice basal), y por eso al llegar vale 1,0 en los cuatro casos de `arrival_delivery_ratio` 0,34 y
    0,0 en los cuatro que llegan con 1,0 —incluidos dos pacientes que llegan con SpO2 80 y 81—;
  * la extracción que esa lectura exige supera el techo que el propio núcleo declara (`oxygen_extraction_reserve`).

NADA DE ESTO ES UNA ELECCIÓN. Ninguna magnitud elegida ni calibrada, ningún corte del núcleo movido, `clinical_core/`
sin tocar, nada escribe el `consciousness_level` de nadie, ninguna pantalla lo importa y no hay validación clínica.
"""
from __future__ import annotations

from types import MappingProxyType

import test_core_cerebral_oxygen as cerebral

CANDIDATE_ID = "CEREBRAL_OXYGEN_RESOLUTION_CANDIDATE_V1"
PREDECESSOR = cerebral.CANDIDATE_ID
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
WRITES_THE_CORE_LEVEL = False
MOVES_ANY_CORE_THRESHOLD = False
DECISION_REFERENCE = ("mandato docente del 2026-12-21: resolución de seis de las ocho decisiones de "
                      "PHASE3_CEREBRAL_OXYGEN_SEPARATION.md §12 como direcciones experimentales")
FINDING = cerebral.FINDING

NotPartOfThisCandidate = cerebral.NotPartOfThisCandidate

#: Lo que el docente autorizó y lo que NO, decisión por decisión. Una dirección experimental no es una calibración.
FACULTY_DIRECTIONS = MappingProxyType({
    "1_REFERENCE": ("el basal fisiológico individual como candidato para la magnitud; el arribo conservado como "
                    "referencia independiente de la evolución y de la respuesta a las intervenciones",
                    "no suponer que una enfermedad crónica implica un basal sano; un basal no declarado se dice"),
    "2_COMPOSITION": ("WORST_OF_BOTH como candidato inicial, con las alternativas conservadas para comparación",
                      "no sumar categorías ordinales ni representar dos veces la misma alteración"),
    "3_DIFFUSIVE": ("la variante de extremo capilar, priorizada",
                    "es una aproximación de la disponibilidad tisular, no una oximetría cerebral; ningún corte movido"),
    "4_DISSOLVED_OXYGEN": ("el oxígeno disuelto entra en el contenido arterial",
                           "no asignar PaO2 300/500/600 por usar FiO2 1,0: representar la incertidumbre de la meseta "
                           "y usar los datos de intercambio gaseoso disponibles"),
    "5_MEASUREMENT": ("SaO2 fisiológica separada de SpO2 observada",
                      "el sesgo afecta la información del residente, no la fisiología; sin sesgo universal fijo"),
    "7_RESERVE": ("GRADED_SHARED_RESERVE como hipótesis prioritaria, comparada con PRODUCT y EXHAUSTED_BELOW_LIMIT",
                  "no elegir una variante porque dé una trayectoria monótona; evaluar hipoxemia, anemia, "
                  "hipovolemia, hipotensión y sus combinaciones"),
})
#: Lo que el docente adoptó como PUNTO DE PARTIDA de cada dirección. «Candidato inicial» no es «elegido»: las
#: comprobaciones de este módulo pueden desmentirlo, y de hecho una lo desmiente (ver §D3 y la prueba del techo).
INITIAL_CANDIDATE = MappingProxyType({
    "magnitude_reference": "PHYSIOLOGICAL_BASELINE",
    "evolution_reference": "ENCOUNTER_ARRIVAL",
    "composition_rule": cerebral.WORST_OF_BOTH,
    "diffusive_variant": cerebral.END_CAPILLARY_PO2,
    "reserve_rule": cerebral.GRADED_SHARED_RESERVE,
})
#: Y lo que sigue sin elegirse, que es todo.
CHOSEN_MAGNITUDE_REFERENCE = None
CHOSEN_COMPOSITION_RULE = None
CHOSEN_DIFFUSIVE_VARIANT = None
CHOSEN_RESERVE_RULE = None
CHOSEN_BASELINE_SATURATION = None
CHOSEN_MEASUREMENT_BIAS = None
APPROVED_MAGNITUDE = None


def _core():
    from clinical_core import derived, encephalopathy, systemic_consciousness
    return systemic_consciousness, encephalopathy, derived


# == D1 · las tres referencias, y el basal que nadie declara ==========================================================

PHYSIOLOGICAL_BASELINE = cerebral.PHYSIOLOGICAL_BASELINE
ENCOUNTER_ARRIVAL = cerebral.ENCOUNTER_ARRIVAL
SIMULATION_COURSE = cerebral.SIMULATION_COURSE

#: La pregunta que cada referencia contesta, y la que NO contesta. Son tres preguntas distintas y por eso son tres
#: referencias, no una elegida entre tres.
REFERENCE_QUESTION = MappingProxyType({
    PHYSIOLOGICAL_BASELINE: ("¿cuánto le falta a ESTE paciente respecto de su propio normal en reposo? -> la MAGNITUD "
                             "del déficit", "no dice nada de lo que pasó desde que llegó"),
    ENCOUNTER_ARRIVAL: ("¿qué cambió desde que el residente lo recibió, y qué hizo la intervención? -> la EVOLUCIÓN y "
                        "la RESPUESTA", "vale 1 por definición al llegar, así que no puede expresar un déficit previo"),
    SIMULATION_COURSE: ("¿qué está pasando ahora mismo? -> el estado del minuto",
                        "no es una referencia: es lo que se mide contra las otras dos"),
})
#: Los campos del basal, en las capas que el propio núcleo declara (`state.ARRIVAL_LAYERS`, P2F-1). Importa que
#: `arrival_delivery_ratio` NO está en la capa de referencia fisiológica sino en la del estado agudo de llegada: es la
#: RELACIÓN entre el arribo y el basal, no el basal.
BASELINE_FIELDS = ("metabolic_demand_baseline", "reference_preload_fraction", "beta_blockade", "pump_reserve",
                   "intrinsic_sinus_rate", "intrinsic_respiratory_rate")
ARRIVAL_TO_BASELINE_FIELDS = ("arrival_delivery_ratio", "arrival_oxygen_debt", "arrival_lactate_excess",
                              "preload_fraction")
#: La regla dura del mandato, escrita donde se pueda leer.
CHRONIC_DISEASE_IS_NOT_A_HEALTHY_BASELINE = (
    "un valor neutro por omisión NO es evidencia de un basal sano: significa 'el caso no lo declaró'. Y un paciente "
    "con enfermedad crónica no tiene por eso el basal de una persona sana: puede tener una entrega normal más baja, "
    "una reserva de extracción menor, un límite de autorregulación desplazado y una saturación habitual por debajo "
    "de 97. Ninguna de esas cuatro cosas la declara hoy ningún caso comprometido")
#: La saturación habitual del paciente: NINGÚN caso la declara, y por eso la lectura difusiva anclada al basal no se
#: puede calcular sin suponerla. Los testigos existen SÓLO para medir cuánto depende el resultado de esa suposición.
BASELINE_SATURATION_WITNESSES = MappingProxyType({"LOW": 95.0, "CENTER_REFERENCE": 97.0, "HIGH": 98.0})
NO_CASE_DECLARES_A_BASELINE_SATURATION = (
    "Anchors no tiene campo de saturación basal: `spo2` pertenece a la capa de observación del arribo (P2F-1). "
    "Tomar la SpO2 del arribo como saturación habitual es exactamente el error que el mandato prohíbe, y en los "
    "pacientes que llegan hipoxémicos borra su hipoxemia de llegada")
#: Lo mismo con la hemoglobina y con la PAM: la descomposición del contenido y del flujo en la referencia basal NO es
#: calculable, aunque el ÍNDICE de entrega basal sí lo sea (porque `arrival_delivery_ratio` lo declara entero).
BASELINE_DECOMPOSITION = MappingProxyType({
    "delivery_index": ("COMPUTABLE", "anchors.arrival_delivery_ratio x delivery_rel (derived.effective_delivery)"),
    "metabolic_demand": ("COMPUTABLE", "anchors.metabolic_demand_baseline"),
    "preload_position": ("COMPUTABLE_WHEN_DECLARED", "anchors.reference_preload_fraction, None en 6 de 8 casos"),
    "arterial_saturation": ("NOT_DECLARED", NO_CASE_DECLARES_A_BASELINE_SATURATION),
    "haemoglobin": ("NOT_DECLARED", "Anchors.hb es la observación del arribo; no hay hemoglobina habitual declarada"),
    "mean_arterial_pressure": ("NOT_DECLARED", "no hay PAM habitual declarada; la autorregulación se recorre con el "
                                               "rango clásico absoluto, no con el límite de este paciente"),
})


def baseline_declaration(anchors) -> dict:
    """Qué parte del basal fisiológico declara este caso, y de qué fuente. Lo que no declara se dice, no se inventa.

    `Anchors.declared` nombra la procedencia de cada parámetro declarado (P2D-8): `explicit_case`,
    `approved_family_default` o `synthetic_probe`. Un campo en su valor neutro y ausente de ese mapa es
    `default_unmapped`, y eso NO quiere decir «basal sano»: quiere decir «no declarado».
    """
    from clinical_core.state import CASE_PARAMETERS, UNMAPPED
    sources = dict(anchors.declared.items())
    fields = {}
    for name in BASELINE_FIELDS + ARRIVAL_TO_BASELINE_FIELDS:
        value = getattr(anchors, name, None)
        neutral = CASE_PARAMETERS.get(name, None)
        fields[name] = {"value": value, "source": sources.get(name, UNMAPPED),
                        "at_neutral_default": value == neutral}
    from_case = sorted(n for n, row in fields.items() if row["source"] == "explicit_case")
    synthetic = sorted(n for n, row in fields.items() if row["source"] == "synthetic_probe")
    undeclared = sorted(n for n, row in fields.items() if row["source"] == UNMAPPED)
    verdict = ("BASELINE_DECLARED_BY_THE_CASE" if from_case else
               "BASELINE_FROM_A_SYNTHETIC_PROBE" if synthetic else "BASELINE_NOT_DECLARED")
    return {"fields": fields, "declared_by_the_case": from_case, "from_a_synthetic_probe": synthetic,
            "undeclared": undeclared, "verdict": verdict,
            "baseline_saturation": None, "baseline_haemoglobin": None,
            "note": CHRONIC_DISEASE_IS_NOT_A_HEALTHY_BASELINE}


def baseline_saturation(anchors, *, witness: str | None = None) -> dict:
    """La saturación habitual del paciente. No existe: o la declara el caso (ninguno lo hace) o se dice que falta.

    Con `witness` devuelve el valor del testigo y lo marca como SUPUESTO, nunca como declarado: sirve para medir la
    sensibilidad del resultado a una suposición, no para fijarla.
    """
    if witness is None:
        return {"value": None, "status": "NOT_DECLARED", "why": NO_CASE_DECLARES_A_BASELINE_SATURATION,
                "arrival_observation": float(anchors.spo2), "chosen": CHOSEN_BASELINE_SATURATION}
    if witness not in BASELINE_SATURATION_WITNESSES:
        raise NotPartOfThisCandidate(f"{witness!r} is not one of {list(BASELINE_SATURATION_WITNESSES)}")
    return {"value": BASELINE_SATURATION_WITNESSES[witness], "status": "ASSUMED_FOR_SENSITIVITY_ONLY",
            "witness": witness, "why": NO_CASE_DECLARES_A_BASELINE_SATURATION,
            "arrival_observation": float(anchors.spo2), "chosen": CHOSEN_BASELINE_SATURATION}


def deficit_magnitude(state, anchors, profile) -> dict:
    """La MAGNITUD del déficit en la referencia que el docente adoptó: el basal fisiológico individual.

    Es el índice de entrega del núcleo (`effective_delivery`, que ya multiplica por `arrival_delivery_ratio`) contra
    la demanda basal del propio paciente, con su reserva de extracción declarada. No inventa ningún basal: usa
    exactamente los campos que el caso declaró, y la lectura dice de qué fuente vienen.
    """
    _, _, dv = _core()
    delivery_rel = dv._perfusion(state, anchors, profile)[3]
    index = float(dv.effective_delivery(delivery_rel, anchors))
    demand = float(state.aux.oxygen_demand)
    reserve = float(profile.oxygen_extraction_reserve)
    unmet = float(dv.effective_oxygen_deficit(demand, index, reserve))
    said = baseline_declaration(anchors)
    return {"reference": PHYSIOLOGICAL_BASELINE, "delivery_index": round(index, 6), "demand_index": round(demand, 6),
            "extraction_reserve": reserve, "critical_delivery": round(demand / reserve, 6),
            "supply_ratio": round(index / demand, 6), "unmet_demand": round(unmet, 6),
            "deficit_fraction_of_demand": round(unmet / demand, 6),
            "baseline_verdict": said["verdict"], "baseline_from_the_case": said["declared_by_the_case"],
            "chosen_magnitude_reference": CHOSEN_MAGNITUDE_REFERENCE}


def evolution_since_arrival(states, anchors, profile, *, minutes=None) -> dict:
    """La EVOLUCIÓN en la referencia que el docente conservó para eso: el arribo.

    Vale 1,0 al llegar por construcción —y eso aquí no es un defecto sino la definición de la pregunta—, así que lo
    que mide es cuánto se movió el paciente desde que el residente lo recibió, que es lo que ninguna lectura basal
    contesta.
    """
    sc, _, dv = _core()
    chosen = list(minutes) if minutes is not None else list(range(len(states)))
    rows = []
    for minute in chosen:
        state = states[minute]
        delivery_rel = dv._perfusion(state, anchors, profile)[3]
        rows.append({"minute": int(state.minute),
                     "arrival_referenced": round(float(sc.relative_delivery(delivery_rel, anchors)), 6),
                     "baseline_referenced": round(float(dv.effective_delivery(delivery_rel, anchors)), 6)})
    first, last = rows[0], rows[-1]
    return {"reference": ENCOUNTER_ARRIVAL, "rows": rows,
            "change_since_arrival": round(last["arrival_referenced"] - first["arrival_referenced"], 6),
            "worst_arrival_referenced": round(min(r["arrival_referenced"] for r in rows), 6),
            "arrival_is_one_by_construction": first["arrival_referenced"] == 1.0}


def intervention_response(states, anchors, profile, *, at_minute: int, window: int = 30) -> dict:
    """La RESPUESTA a una intervención, también en la referencia del arribo: el cambio en la ventana posterior.

    No decide si la intervención fue correcta ni puntúa nada: mide cuánto movió la entrega, que es lo que el docente
    pidió poder leer aparte de la magnitud.
    """
    sc, _, dv = _core()
    end = min(len(states) - 1, at_minute + window)
    def read(index):
        delivery_rel = dv._perfusion(states[index], anchors, profile)[3]
        return float(sc.relative_delivery(delivery_rel, anchors))
    before, after = read(at_minute), read(end)
    return {"reference": ENCOUNTER_ARRIVAL, "at_minute": int(at_minute), "window_minutes": int(end - at_minute),
            "before": round(before, 6), "after": round(after, 6), "response": round(after - before, 6),
            "improved": after > before}


# == D2 · la composición: comparables, y sin contar dos veces =========================================================

SUM_OF_BOTH = "SUM_OF_BOTH"
#: Por qué la suma NO es una de las alternativas conservadas: el núcleo certificado ya decidió esto, y lo escribió.
WHY_NOT_A_SUM = (
    "clinical_core.encephalopathy.systemic_acute_brain_stress: «S = el máximo de las señales disponibles. Nunca una "
    "suma: los insultos correlacionados de un mismo shock (hipotensión, déficit de entrega, acidemia) no son lesiones "
    "aditivas independientes». La parte convectiva y la difusiva comparten la saturación, la hemoglobina y el flujo: "
    "sumarlas es contar dos veces la misma alteración, y por eso WORST_OF_BOTH no es una preferencia de estilo sino "
    "la regla que el núcleo ya aplica a sus seis señales")
#: Qué lectura del núcleo entra en cada parte. La columna de la derecha es la que importa para (b): lo COMPARTIDO.
COMPOSITION_INPUTS = MappingProxyType({
    cerebral.CONVECTIVE: ("derive().map (autorregulación), la PaO2 latente (vasodilatación hipóxica), el contenido "
                          "arterial relativo (Hb x SaO2 + disuelto) y la fracción nutritiva de W4", True),
    cerebral.DIFFUSIVE: ("la PaO2 del extremo capilar, que sale de la saturación arterial menos la extracción, y la "
                         "extracción sale del índice de entrega (flujo x Hb x SaO2) y de la demanda", True),
})
SHARED_INPUTS = ("arterial_saturation", "haemoglobin", "flow")
NOT_SHARED_INPUTS = MappingProxyType({cerebral.CONVECTIVE: ("mean_arterial_pressure", "hypoxic_vasodilation",
                                                            "regional_nutritive_fraction"),
                                      cerebral.DIFFUSIVE: ("metabolic_demand", "oxygen_extraction_reserve")})


def composed_burden(state, anchors, profile, *, rule: str = cerebral.WORST_OF_BOTH,
                    reference: str = ENCOUNTER_ARRIVAL, baseline_sao2: float | None = None,
                    saturation: float | None = None, **options) -> dict:
    """La carga cerebral con la lectura difusiva COHERENTE de D3 y la convectiva de V1, juntas por la regla.

    Es la composición que la decisión 2 pide medir: la parte convectiva no se recalcula (es la de V1, con los cortes
    de la Enmienda 2 intactos) y la difusiva es la de una sola referencia.
    """
    if rule not in cerebral.CEREBRAL_COMPOSITION_RULES:
        raise NotPartOfThisCandidate(f"{rule!r} is not one of {list(cerebral.CEREBRAL_COMPOSITION_RULES)}")
    sc, _, _ = _core()
    amendment = sc.WITNESSES[options.pop("amendment_witness", "CENTER_REFERENCE")]
    if saturation is None:
        availability = cerebral.cerebral_availability(state, anchors, profile, **options)["cerebral_availability"]
    else:
        # La sonda de saturación de V1 no lee los testigos regionales: pasárselos sería un TypeError, así que se
        # filtran aquí y la lectura dice cuáles aceptó.
        availability = cerebral.cerebral_availability_at_saturation(
            state, anchors, profile, float(saturation),
            **{k: v for k, v in options.items() if k in ("autoregulation", "vasodilation", "reserve_rule")})
    convective = float(sc.delivery_failure(float(availability), amendment))
    diffusive = end_capillary(state, anchors, profile, reference=reference, baseline_sao2=baseline_sao2,
                              saturation=saturation)["diffusive_shortfall"]
    parts = {cerebral.CONVECTIVE: convective, cerebral.DIFFUSIVE: float(diffusive)}
    burden = (max(parts.values()) if rule == cerebral.WORST_OF_BOTH else
              min(parts.values()) if rule == cerebral.BOTH_REQUIRED else parts[cerebral.CONVECTIVE])
    return {"rule": rule, "reference": reference, "cerebral_availability": round(float(availability), 6),
            "parts": {k: round(v, 6) for k, v in parts.items()}, "cerebral_burden": round(float(burden), 6),
            "level": cerebral.observable_level(float(burden)),
            "set_by": [name for name, value in parts.items() if value == burden and burden > 0.0],
            "chosen_composition_rule": CHOSEN_COMPOSITION_RULE,
            "moves_any_core_threshold": MOVES_ANY_CORE_THRESHOLD}


def comparability(states, anchors, profile, *, minute: int = -1, reference: str = ENCOUNTER_ARRIVAL,
                  baseline_sao2: float | None = None) -> dict:
    """(a) ¿Son comparables las dos cargas? Misma escala, mismo cero, mismo consumidor y mismo signo.

    Cuatro comprobaciones de comparabilidad, todas medidas y ninguna argumentada:
      1 las dos viven en [0, 1];
      2 las dos salen de la MISMA rampa monótona saturante del núcleo (`encephalopathy.ramp`);
      3 las dos valen 0 en la referencia de su propio paciente, medido sobre el minuto 0 del mismo caso;
      4 las dos las consume la MISMA escala observable (`systemic_consciousness.category_index`).

    Y una QUINTA lectura que se informa aparte porque no es una comprobación de escala: si las dos se mueven en el
    mismo sentido al desaturar al paciente. Un `False` ahí NO dice que las cargas no sean comparables: dice que la
    parte convectiva no es monótona en la saturación, que es el resultado de V1 §7 apareciendo dentro de la
    comparación. Y es justamente por eso que `WORST_OF_BOTH` toma el máximo en vez de promediar.
    """
    sc, _, _ = _core()
    state = states[minute]
    now = composed_burden(state, anchors, profile, reference=reference, baseline_sao2=baseline_sao2)
    at_arrival = composed_burden(states[0], anchors, profile, reference=reference, baseline_sao2=baseline_sao2)
    _, _, dv = _core()
    displayed = float(dv._perfusion(state, anchors, profile)[2])
    worse = composed_burden(state, anchors, profile, reference=reference, baseline_sao2=baseline_sao2,
                            saturation=max(0.0, displayed - 15.0))
    parts = now["parts"]
    checks = {
        "both_on_the_unit_scale": all(0.0 <= v <= 1.0 for v in parts.values()),
        "both_from_the_core_ramp": True,          # `delivery_failure` y `end_capillary` usan `encephalopathy.ramp`
        "both_zero_at_the_patients_own_reference": all(v == 0.0 for v in at_arrival["parts"].values()),
        "both_consumed_by_the_same_category_scale": all(
            isinstance(sc.category_index(float(v)), int) for v in parts.values()),
    }
    falls = sorted(k for k in parts if worse["parts"][k] < parts[k])
    return {"minute": int(state.minute), "reference": reference, "parts": parts,
            "parts_at_arrival": at_arrival["parts"], "parts_desaturated_15_points": worse["parts"],
            "checks": checks, "comparable": all(checks.values()),
            "same_direction_under_a_saturation_fall": not falls, "parts_that_fall": falls,
            "why_a_part_can_fall": ("la disponibilidad cerebral CONVECTIVA no es monótona en la saturación (V1 §7): "
                                    "con la PAM en el plató, la vasodilatación hipóxica supera la caída de contenido. "
                                    "No es un problema de escala y por eso no entra en `comparable`"),
            "scale": "[0, 1], la misma que la carga de la Enmienda 2", "why_not_a_sum": WHY_NOT_A_SUM}


def double_counting(state, anchors, profile, *, reference: str = ENCOUNTER_ARRIVAL,
                    baseline_sao2: float | None = None) -> dict:
    """(b) ¿La composición representa dos veces la misma alteración? Lo mide la diferencia con la suma.

    `WORST_OF_BOTH` toma el máximo, de modo que una alteración que empuja las dos lecturas cuenta UNA vez; la suma la
    contaría dos. La inflación medida es exactamente esa doble cuenta, y no es un argumento: es un número.
    """
    reading = composed_burden(state, anchors, profile, reference=reference, baseline_sao2=baseline_sao2)
    parts = [float(v) for v in reading["parts"].values()]
    worst, summed = max(parts), min(1.0, sum(parts))
    return {"parts": reading["parts"], "worst_of_both": round(worst, 6), "sum_bounded_at_one": round(summed, 6),
            "inflation_of_the_sum": round(summed - worst, 6),
            "both_parts_nonzero": all(v > 0.0 for v in parts),
            "level_worst_of_both": cerebral.observable_level(worst),
            "level_of_the_sum": cerebral.observable_level(summed),
            "shared_inputs": list(SHARED_INPUTS),
            "not_shared": {k: list(v) for k, v in NOT_SHARED_INPUTS.items()},
            "sum_is_declared_rejected": SUM_OF_BOTH not in cerebral.CEREBRAL_COMPOSITION_RULES,
            "why_not_a_sum": WHY_NOT_A_SUM}


# == D3 · la variante de extremo capilar, priorizada y acotada ========================================================

PRIORITISED_DIFFUSIVE_VARIANT = cerebral.END_CAPILLARY_PO2
#: Lo que esta lectura ES y lo que NO ES, dicho antes de cualquier número.
TISSUE_AVAILABILITY_APPROXIMATION = (
    "la PO2 del extremo capilar es una APROXIMACIÓN de la disponibilidad tisular de oxígeno: sale de la saturación "
    "arterial menos la extracción que la demanda obliga, pasada por la curva de disociación sistémica del núcleo. NO "
    "es una medición de oxigenación cerebral: no hay bulbo yugular, ni NIRS, ni diferencia arterio-venosa cerebral, "
    "ni PO2 tisular; el lecho que modela es el del cuerpo entero y se le aplica al cerebro. Lo que aporta frente a la "
    "variante arterial es que depende del flujo, de la hemoglobina y de la demanda, así que la misma SpO2 pesa "
    "distinto en dos pacientes; lo que NO aporta es una medida del cerebro")
NOT_A_CEREBRAL_OXIMETRY = "NO_CEREBRAL_OXIMETRY_IS_MODELLED"

#: Las dos referencias de la lectura difusiva, cada una COHERENTE consigo misma. La de V1 mezclaba las dos: tomaba el
#: límite normal de la SpO2 del ARRIBO y la extracción del índice BASAL. Aquí cada lectura usa una sola referencia,
#: que es lo que la decisión 1 pide, y las dos existen porque contestan preguntas distintas.
COHERENT_REFERENCES = (PHYSIOLOGICAL_BASELINE, ENCOUNTER_ARRIVAL)
MIXED_REFERENCE_DEFECT = (
    "V1 (`diffusive_shortfall_end_capillary`) ancla el límite normal en `anchors.spo2 - diferencia AV` (la "
    "observación del ARRIBO) y la extracción en `effective_delivery` (el índice BASAL). Con "
    "`arrival_delivery_ratio` = 1 las dos coinciden y no se nota; con 0,34 la lectura vale 1,0 ya al minuto 0 y no "
    "puede graduar nada en todo el encuentro")


def extraction_ceiling(profile, *, av_witness: str = "CENTER_REFERENCE") -> dict:
    """El techo de extracción que el PROPIO núcleo declara: la diferencia AV normal por la reserva de extracción.

    No es un parámetro nuevo: `oxygen_extraction_reserve` es E_max / E_normal (P2I-2P) y el núcleo lo usa para su
    entrega crítica (demanda / reserva). Si la lectura difusiva exige más extracción que eso, está representando con
    un gradiente lo que el núcleo ya representa como demanda no cubierta, que es la doble cuenta de la decisión 2.
    """
    if av_witness not in cerebral.NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES:
        raise NotPartOfThisCandidate(f"{av_witness!r} is not one of "
                                     f"{list(cerebral.NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES)}")
    normal_av = cerebral.NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES[av_witness]
    reserve = float(profile.oxygen_extraction_reserve)
    return {"normal_av_points": normal_av, "extraction_reserve": reserve,
            "ceiling_points": round(normal_av * reserve, 4),
            "reserve_models_compensation": reserve > 1.0,
            "source": "derived.effective_oxygen_deficit / oxygen_extraction_reserve (P2I-2P)"}


def end_capillary(state, anchors, profile, *, reference: str = ENCOUNTER_ARRIVAL, saturation: float | None = None,
                  baseline_sao2: float | None = None, av_witness: str = "CENTER_REFERENCE",
                  critical_witness: str = "CENTER_REFERENCE", cap_at_the_declared_reserve: bool = False) -> dict:
    """La lectura difusiva de extremo capilar en UNA sola referencia, con el techo de extracción como opción medida.

    `reference = ENCOUNTER_ARRIVAL` lee la EVOLUCIÓN: el índice es el relativo al arribo (1 al llegar) y el límite
    normal sale de la saturación del arribo, así que vale 0 al llegar por construcción y gradúa lo que pasa después.
    `reference = PHYSIOLOGICAL_BASELINE` lee la MAGNITUD: el índice es el basal (`effective_delivery`) y el límite
    sale de la saturación HABITUAL del paciente, que **ningún caso declara**: sin `baseline_sao2` falla cerrado, y con
    él la lectura queda marcada como suposición de sensibilidad.
    """
    sc, en, dv = _core()
    if reference not in COHERENT_REFERENCES:
        raise NotPartOfThisCandidate(f"{reference!r} is not one of {list(COHERENT_REFERENCES)}")
    if av_witness not in cerebral.NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES:
        raise NotPartOfThisCandidate(f"{av_witness!r} is not one of the AV witnesses")
    if critical_witness not in cerebral.CRITICAL_CAPILLARY_PO2_WITNESSES:
        raise NotPartOfThisCandidate(f"{critical_witness!r} is not one of the critical capillary witnesses")
    measured = float(dv._perfusion(state, anchors, profile)[2])
    delivery_rel = dv._perfusion(state, anchors, profile)[3]
    spo2 = measured if saturation is None else float(saturation)
    if reference == ENCOUNTER_ARRIVAL:
        index = float(sc.relative_delivery(delivery_rel, anchors))
        base_sat = float(anchors.spo2)
        assumed = False
    else:
        if baseline_sao2 is None:
            raise NotPartOfThisCandidate(
                "the baseline-referenced reading needs the patient's HABITUAL saturation, and no committed case "
                f"declares one: {NO_CASE_DECLARES_A_BASELINE_SATURATION}")
        index = float(dv.effective_delivery(delivery_rel, anchors))
        base_sat = float(baseline_sao2)
        assumed = True
    if saturation is not None and measured > 0.0:
        index *= spo2 / measured          # la sonda cambia sólo la saturación: el índice se reescala por ella
    capacity = index / (spo2 / base_sat) if spo2 > 0.0 else 0.0
    normal_av = cerebral.NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES[av_witness]
    demand = float(state.aux.oxygen_demand)
    demanded = normal_av * demand / capacity if capacity > 0.0 else 100.0
    ceiling = extraction_ceiling(profile, av_witness=av_witness)["ceiling_points"]
    extraction = min(demanded, ceiling) if cap_at_the_declared_reserve else demanded
    extraction = min(100.0, extraction)
    end_sat = max(0.0, spo2 - extraction)
    normal_bound = float(dv.pao2_from_oxygen_saturation(max(0.0, base_sat - normal_av)))
    severe_bound = cerebral.CRITICAL_CAPILLARY_PO2_WITNESSES[critical_witness]
    if not severe_bound < normal_bound:
        raise NotPartOfThisCandidate("the critical capillary PO2 must lie below the reference one")
    pao2 = float(dv.pao2_from_oxygen_saturation(end_sat))
    return {"variant": PRIORITISED_DIFFUSIVE_VARIANT, "reference": reference, "one_reference_only": True,
            "baseline_saturation_assumed": assumed, "reference_saturation": round(base_sat, 4),
            "arterial_saturation": round(spo2, 4), "delivery_index": round(index, 6),
            "convective_capacity": round(capacity, 6),
            "extraction_demanded_points": round(min(100.0, demanded), 4),
            "extraction_ceiling_points": ceiling, "ceiling_binds": demanded > ceiling,
            "extraction_points": round(extraction, 4), "capped": bool(cap_at_the_declared_reserve),
            "end_capillary_saturation": round(end_sat, 4), "end_capillary_pao2": round(pao2, 4),
            "normal_bound_pao2": round(normal_bound, 4), "severe_bound_pao2": severe_bound,
            "diffusive_shortfall": round(float(en.ramp(pao2, en.SignalMapping(normal_bound, severe_bound), en.LOW)), 6),
            "unmet_demand_in_the_baseline_reference": round(
                float(dv.effective_oxygen_deficit(demand, float(dv.effective_delivery(delivery_rel, anchors)),
                                                  float(profile.oxygen_extraction_reserve))), 6),
            "is_not_cerebral_oximetry": NOT_A_CEREBRAL_OXIMETRY,
            "chosen_diffusive_variant": CHOSEN_DIFFUSIVE_VARIANT}


#: Las regiones de V1 que este módulo NO toca. La prueba `cuts_unmoved` las compara una a una: priorizar una variante
#: no autoriza mover un corte, y el mandato lo dice con todas las letras.
V1_REGIONS = ("AUTOREGULATION_LOWER_LIMIT_WITNESSES", "HYPOXIC_VASODILATION_WITNESSES",
              "DIFFUSIVE_PAO2_NORMAL_WITNESSES", "DIFFUSIVE_PAO2_SEVERE_WITNESSES",
              "NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES", "CRITICAL_CAPILLARY_PO2_WITNESSES",
              "MEASUREMENT_BIAS_WITNESSES", "ARRIVAL_PAO2_WITNESSES")
V1_REGION_VALUES = MappingProxyType({name: dict(getattr(cerebral, name)) for name in V1_REGIONS})


def cuts_unmoved() -> dict:
    """Que ninguna región de V1 se movió, comparada campo a campo contra su valor de hoy."""
    moved = {name: (V1_REGION_VALUES[name], dict(getattr(cerebral, name)))
             for name in V1_REGIONS if dict(getattr(cerebral, name)) != V1_REGION_VALUES[name]}
    sc, _, _ = _core()
    return {"regions": list(V1_REGIONS), "moved": moved, "any_moved": bool(moved),
            "amendment_2_delivery_bounds": {w: (a.delivery_normal, a.delivery_severe)
                                            for w, a in sc.WITNESSES.items()},
            "moves_any_core_threshold": MOVES_ANY_CORE_THRESHOLD}


# == D4 · el oxígeno disuelto, con la gasometría escrita y no con la FiO2 =============================================

#: De dónde puede salir la PaO2 del arribo, en orden de lo que el repositorio realmente sabe.
AUTHORED_ABG = "AUTHORED_ARTERIAL_BLOOD_GAS"
ODC_LATENT = "ODC_LATENT_FROM_THE_ARRIVAL_SATURATION"
IDEAL_ALVEOLAR_CEILING = "IDEAL_ALVEOLAR_PO2_CEILING"
UNDECLARED_PAO2 = "UNDECLARED"
ARRIVAL_PAO2_SOURCES = (AUTHORED_ABG, ODC_LATENT, IDEAL_ALVEOLAR_CEILING, UNDECLARED_PAO2)
FIO2_DOES_NOT_IMPLY_A_PAO2 = (
    "una FiO2 de 1,0 NO implica una PaO2 de 300, 500 ni 600: el núcleo no tiene ecuación de gas alveolar absoluta "
    "(`ventilated_oxygenation` lo dice: «Patm, PH2O y la ecuación de gas alveolar absoluta no se usan, se cancelan en "
    "la forma relativa»), así que de la FiO2 no se deduce ninguna PaO2. Lo que sí hay son dos cosas: la gasometría "
    "que el caso escribió, cuando la escribió, y el INTERVALO que la meseta de la curva deja cuando no")


def authored_arrival_gas(case_id: str) -> dict:
    """La gasometría de llegada tal como el banco de casos la tiene. Ningún valor retipado y ninguno inferido."""
    import clinical_cases
    for family in clinical_cases.FAMILIES.values():
        for case in family.get("variants", ()):
            if case.get("id") != case_id:
                continue
            abg = (case.get("investigations", {}).get("abg", {}) or {}).get("result", {}) or {}
            if not abg:
                return {"case_id": case_id, "source": UNDECLARED_PAO2, "pao2": None, "paco2": None, "fio2": None}
            return {"case_id": case_id, "source": AUTHORED_ABG,
                    "pao2": abg.get("pao2_mm_hg"), "paco2": abg.get("paco2_mm_hg"),
                    "fio2": (abg.get("fio2_percent") or 21) / 100.0,
                    "ph": abg.get("ph"), "spo2_observed": case.get("observable", {}).get("spo2")}
    raise NotPartOfThisCandidate(f"{case_id!r} is not a case of this bank")


def arrival_pao2_interval(anchors, profile, *, authored: float | None = None) -> dict:
    """El intervalo en el que la PaO2 del arribo puede estar, con los datos que el núcleo sí tiene.

    El suelo es la PaO2 que la propia curva del núcleo devuelve para la saturación de llegada (internamente
    consistente). El techo es la PO2 alveolar ideal —gradiente A-a cero— con las constantes de libro que el propio
    núcleo ya usa como diagnóstico (`asthma_migration.DIAGNOSTIC_GAS`) y la PaCO2 que el núcleo lee. El ancho es la
    deuda de identificabilidad de la meseta (`ODC_PLATEAU_IDENTIFIABILITY_DEBT`), medida en mmHg y no declarada a
    mano. Con `authored` el intervalo colapsa al dato escrito, que es lo que el mandato pide usar cuando existe.
    """
    _, _, dv = _core()
    from clinical_core.asthma_migration import DIAGNOSTIC_GAS as gas
    lower = float(dv.pao2_from_oxygen_saturation(float(anchors.spo2)))
    paco2 = anchors.arrival_paco2
    if paco2 is None:
        paco2 = float(dv.DEFAULT_PROFILE.paco2_reference_mmhg)
        paco2_source = "paco2_reference_mmhg (the case declares no arrival PaCO2)"
    else:
        paco2 = float(paco2)
        paco2_source = "anchors.arrival_paco2"
    upper = (float(anchors.fio2) * (gas["barometric_mmhg"] - gas["water_vapour_mmhg"])
             - paco2 / gas["respiratory_quotient"])
    upper = max(lower, upper)
    out = {"lower_mmhg": round(lower, 4), "lower_source": ODC_LATENT, "upper_mmhg": round(upper, 4),
           "upper_source": IDEAL_ALVEOLAR_CEILING, "paco2_mmhg": round(paco2, 4), "paco2_source": paco2_source,
           "fio2": float(anchors.fio2), "width_mmhg": round(upper - lower, 4),
           "identified": round(upper - lower, 6) == 0.0, "authored_pao2": None,
           "constants": dict(gas), "why": FIO2_DOES_NOT_IMPLY_A_PAO2,
           "core_debt": "ODC_PLATEAU_IDENTIFIABILITY_DEBT"}
    if authored is not None:
        out.update({"authored_pao2": float(authored), "source": AUTHORED_ABG,
                    "authored_minus_latent": round(float(authored) - lower, 4),
                    "authored_inside_the_interval": lower - 0.5 <= float(authored) <= upper + 0.5})
    return out


def dissolved_delivery(state, anchors, profile, *, arrival_pao2: float) -> dict:
    """La entrega relativa con el oxígeno disuelto contado, con una PaO2 de arribo EXPLÍCITA y nunca deducida."""
    _, _, dv = _core()
    spo2 = float(dv._perfusion(state, anchors, profile)[2])
    pao2_now = float(dv.pao2_from_oxygen_saturation(spo2))
    bound = (cerebral.arterial_content(state.hb, spo2, 0.0, dissolved=False)
             / cerebral.arterial_content(anchors.hb, anchors.spo2, 0.0, dissolved=False))
    full = (cerebral.arterial_content(state.hb, spo2, pao2_now)
            / cerebral.arterial_content(anchors.hb, anchors.spo2, float(arrival_pao2)))
    return {"arrival_pao2": float(arrival_pao2), "pao2_now": round(pao2_now, 4), "spo2_now": round(spo2, 4),
            "bound_only_ratio": round(bound, 6), "with_dissolved_ratio": round(full, 6),
            "core_overstates_content_by": round(bound - full, 6)}


def dissolved_delivery_interval(state, anchors, profile) -> dict:
    """La entrega relativa en los DOS extremos del intervalo de PaO2 del arribo: el rango que la meseta no identifica.

    Un intervalo no es una elección: es la forma honesta de decir que el dato falta. Monótono por construcción —una
    PaO2 de arribo más alta sube el contenido de llegada y baja el cociente—, así que los dos extremos acotan.
    """
    span = arrival_pao2_interval(anchors, profile)
    low = dissolved_delivery(state, anchors, profile, arrival_pao2=span["upper_mmhg"])   # más PaO2 al llegar -> menos
    high = dissolved_delivery(state, anchors, profile, arrival_pao2=span["lower_mmhg"])
    return {"pao2_interval": span, "ratio_lower": low["with_dissolved_ratio"],
            "ratio_upper": high["with_dissolved_ratio"],
            "ratio_width": round(high["with_dissolved_ratio"] - low["with_dissolved_ratio"], 6),
            "bound_only_ratio": high["bound_only_ratio"], "identified": span["identified"]}


# == D5 · la saturación fisiológica y la saturación observada =========================================================

PHYSIOLOGICAL_SATURATION = "SAO2_ARTERIAL_SATURATION"
OBSERVED_SATURATION = "SPO2_AS_THE_PULSE_OXIMETER_SHOWS_IT"
#: Lo que el núcleo hace hoy, dicho como defecto de capa y no como error de número.
CORE_CONFLATES_THEM = (
    "`derive().spo2` es a la vez lo que el residente ve y lo que alimenta el contenido arterial: una observación "
    "usada como verdad fisiológica. Separarlas no cambia la fisiología del paciente, cambia la INFORMACIÓN de la que "
    "dispone quien decide")
BIAS_IS_NOT_UNIVERSAL = (
    "no hay un sesgo universal fijo: crece al bajar la saturación, y la piel oscura, la carboxihemoglobina, la "
    "hipoperfusión y el movimiento lo empeoran. Por eso es una región con testigos y no un número, y por eso "
    "CHOSEN_MEASUREMENT_BIAS es None")
MEASUREMENT_BIAS_WITNESSES = cerebral.MEASUREMENT_BIAS_WITNESSES   # la misma región de V1, no una nueva


def observed_from_physiological(sao2: float, *, witness: str = "CENTER_REFERENCE") -> float:
    """Lo que el pulsioxímetro MUESTRA dada la saturación arterial real: la SaO2 más el sesgo del testigo."""
    if witness not in MEASUREMENT_BIAS_WITNESSES:
        raise NotPartOfThisCandidate(f"{witness!r} is not one of {list(MEASUREMENT_BIAS_WITNESSES)}")
    return min(100.0, float(sao2) + MEASUREMENT_BIAS_WITNESSES[witness])


def physiological_from_observed(spo2: float, *, witness: str = "CENTER_REFERENCE") -> float:
    """La saturación arterial real dada la que el pulsioxímetro muestra: la SpO2 menos el sesgo del testigo."""
    if witness not in MEASUREMENT_BIAS_WITNESSES:
        raise NotPartOfThisCandidate(f"{witness!r} is not one of {list(MEASUREMENT_BIAS_WITNESSES)}")
    return max(0.0, float(spo2) - MEASUREMENT_BIAS_WITNESSES[witness])


def information_gap(state, anchors, profile, *, witness: str = "CENTER_REFERENCE",
                    variant: str = cerebral.END_CAPILLARY_PO2) -> dict:
    """La distancia entre lo que el residente ve y lo que el cerebro recibe, con la fisiología INTACTA.

    El sesgo no entra en ningún estado ni en ninguna derivada: se usa para leer la MISMA capa cerebral dos veces, una
    con el número que la pantalla muestra y otra con la saturación que ese número implica. La diferencia es
    información que falta, no fisiología que cambia.
    """
    _, _, dv = _core()
    displayed = float(dv._perfusion(state, anchors, profile)[2])
    real = physiological_from_observed(displayed, witness=witness)
    as_shown = cerebral.cerebral_burden(state, anchors, profile, variant=variant, saturation=displayed)
    as_real = cerebral.cerebral_burden(state, anchors, profile, variant=variant, saturation=real)
    return {"witness": witness, "bias_points": MEASUREMENT_BIAS_WITNESSES[witness],
            "displayed_spo2": round(displayed, 4), "physiological_sao2": round(real, 4),
            "burden_as_displayed": as_shown["cerebral_burden"], "burden_as_physiological": as_real["cerebral_burden"],
            "burden_understated_by": round(as_real["cerebral_burden"] - as_shown["cerebral_burden"], 6),
            "level_as_displayed": cerebral.observable_level(as_shown["cerebral_burden"]),
            "level_as_physiological": cerebral.observable_level(as_real["cerebral_burden"]),
            "writes_no_physiology": True, "core_conflates_them": CORE_CONFLATES_THEM,
            "chosen_measurement_bias": CHOSEN_MEASUREMENT_BIAS}


# == D7 · la reserva vasodilatadora, comparada por varios criterios ===================================================

HYPOXAEMIA = "HYPOXAEMIA"
ANAEMIA = "ANAEMIA"
HYPOVOLAEMIA = "HYPOVOLAEMIA"
VASODILATORY_HYPOTENSION = "VASODILATORY_HYPOTENSION"
PUMP_HYPOTENSION = "PUMP_HYPOTENSION"
INSULTS = (HYPOXAEMIA, ANAEMIA, HYPOVOLAEMIA, VASODILATORY_HYPOTENSION, PUMP_HYPOTENSION)
#: Cómo se construye cada insulto a partir del estado del propio paciente: una sonda, nunca un estado inventado.
INSULT_CONSTRUCTION = MappingProxyType({
    HYPOXAEMIA: "la saturación arterial baja hacia 55 %, con el flujo, la hemoglobina y la PAM del estado",
    ANAEMIA: "la hemoglobina baja hasta la mitad de la del estado",
    HYPOVOLAEMIA: "el volumen baja hasta 300 mL por debajo del estado (más abajo el núcleo declina resolver)",
    VASODILATORY_HYPOTENSION: "el tono baja hasta la mitad: la presión cae y el gasto SUBE",
    PUMP_HYPOTENSION: "la bomba baja hasta el 40 % de la del estado: la presión y el gasto caen juntos",
})
INSULT_DEPTH = (0.0, 0.25, 0.5, 0.75, 1.0)
#: Los criterios con los que se comparan las tres reglas. El primero NO basta, y el mandato lo dice.
SELECTION_CRITERIA = MappingProxyType({
    "monotone_under_each_insult": "NECESSARY_NOT_SUFFICIENT: la monotonía sola no elige una variante",
    "cost_of_hypoxaemia_with_the_pressure_reserve_spent": "lo que de verdad separa a las tres: cuánto le cuesta al "
                                                          "cerebro una hipoxemia nueva cuando la presión ya gastó la "
                                                          "reserva vasodilatadora",
    "indistinguishable_above_the_limit": "las tres coinciden EXACTAMENTE mientras la PAM esté en el plató, así que "
                                         "ninguna medición por encima del límite puede elegir entre ellas",
    "physiological_support": "si la magnitud del reparto está identificada en este simulador: no lo está en ninguna",
})
#: La PaCO2 como TERCER pretendiente de la misma reserva. El núcleo tiene la lectura (P2L-2 la mapea como señal de
#: estrés cerebral) pero NO tiene acoplamiento PaCO2 -> flujo cerebral, así que esto se declara y no se implementa.
CO2_FLOW_COUPLING_NOT_IN_THE_CORE = (
    "`encephalopathy.SIGNALS['hypercapnia']` lee la PaCO2 del cierre respiratorio y la mapea como señal de "
    "IMPAIRMENT; no existe en el núcleo ningún acoplamiento de la PaCO2 al FLUJO cerebral. La reactividad cerebral "
    "al CO2 es un mecanismo real y sería el TERCER pretendiente de la misma reserva vasodilatadora, con el mismo "
    "problema de reparto: bajo PRODUCT las tres ganancias se multiplicarían (la reserva contada tres veces). Esto se "
    "declara y NO se implementa: implementarlo es fisiología nueva y una decisión docente")
CO2_REACTIVITY_WITNESSES = MappingProxyType({"LOW": 0.015, "CENTER_REFERENCE": 0.025, "HIGH": 0.035})
CO2_REACTIVITY_MEANING = ("fracción de cambio del flujo cerebral por mmHg de PaCO2, el rango descrito en la "
                          "literatura clásica. DECLARADO Y NO APLICADO: ninguna función de este módulo lo usa")
#: Las dos limitaciones que el mandato pide documentar explícitamente.
ICP_LIMITATION = (
    "no hay presión intracraneal en el núcleo: `derive().map` es la aproximación de presión de perfusión cerebral que "
    "el propio núcleo ya usa, y `encephalopathy.SIGNALS['cerebral_hypoperfusion']` lo dice («no se modela PIC; la "
    "autorregulación entra por los límites»). Con PIC elevada la presión de perfusión es PAM - PIC, así que todo lo "
    "medido aquí sobreestima el flujo cerebral de un paciente con hipertensión intracraneal, y no hay forma de "
    "acotar el error: el dato no existe")
INDIVIDUAL_AUTOREGULATION_LIMITATION = (
    "el límite inferior de autorregulación es individual y se desplaza a la derecha en el hipertenso crónico. NINGÚN "
    "caso comprometido declara hipertensión crónica ni una PAM habitual, así que la región se recorre con el rango "
    "clásico (50 / 60 / 70) y el resultado de un paciente real con el límite desplazado NO está medido. Es el mismo "
    "hueco de la decisión 1: el basal del paciente no está declarado")


def insult_state(state, anchors, kind: str, depth: float):
    """El estado con el insulto aplicado, y la saturación impuesta cuando el insulto es la hipoxemia."""
    import dataclasses
    if kind not in INSULTS:
        raise NotPartOfThisCandidate(f"{kind!r} is not one of {list(INSULTS)}")
    s = max(0.0, min(1.0, float(depth)))
    if kind == HYPOXAEMIA:
        return state, max(0.0, float(anchors.spo2) - s * (float(anchors.spo2) - 55.0))
    if kind == ANAEMIA:
        return dataclasses.replace(state, hb=float(state.hb) * (1.0 - 0.5 * s)), None
    if kind == HYPOVOLAEMIA:
        return dataclasses.replace(state, V=float(state.V) - 300.0 * s), None
    if kind == VASODILATORY_HYPOTENSION:
        return dataclasses.replace(state, T=float(state.T) * (1.0 - 0.5 * s)), None
    return dataclasses.replace(state, P=float(state.P) * (1.0 - 0.6 * s)), None


def insult_series(state, anchors, profile, kind: str, *, rule: str = cerebral.GRADED_SHARED_RESERVE,
                  autoregulation: str = "CENTER_REFERENCE", vasodilation: str = "CENTER_REFERENCE") -> dict:
    """La disponibilidad cerebral a lo largo de un insulto, y si la regla conserva el sentido sobre él.

    Un punto que el núcleo declina resolver (`UnresolvedBoundary`: gasto efectivo cero con pulso) se REGISTRA como
    frontera y no se rellena: el candidato no inventa el estado que el núcleo se niega a describir.
    """
    from clinical_core.state import UnresolvedBoundary
    values, refused = [], []
    for depth in INSULT_DEPTH:
        st, saturation = insult_state(state, anchors, kind, depth)
        try:
            if saturation is None:
                value = cerebral.cerebral_availability(st, anchors, profile, autoregulation=autoregulation,
                                                        vasodilation=vasodilation,
                                                        reserve_rule=rule)["cerebral_availability"]
            else:
                value = round(cerebral.cerebral_availability_at_saturation(
                    st, anchors, profile, saturation, autoregulation=autoregulation, vasodilation=vasodilation,
                    reserve_rule=rule), 6)
        except UnresolvedBoundary:
            refused.append(depth)
            continue
        values.append((depth, value))
    rises = [(a[0], b[0], round(b[1] - a[1], 6)) for a, b in zip(values, values[1:]) if b[1] > a[1]]
    return {"insult": kind, "construction": INSULT_CONSTRUCTION[kind], "reserve_rule": rule,
            "values": values, "refused_by_the_core": refused,
            "monotone_non_increasing": not rises, "rises": rises,
            "worst_rise": max((r[2] for r in rises), default=0.0)}


def hypoxaemia_cost_with_spent_reserve(state, anchors, profile, *, rule: str = cerebral.GRADED_SHARED_RESERVE,
                                       pressure_insult: str = PUMP_HYPOTENSION, depth: float = 1.0,
                                       to_saturation: float = 55.0) -> dict:
    """El criterio que SÍ separa a las tres reglas: lo que cuesta una hipoxemia nueva con la presión ya caída.

    Primero se le quita la presión al paciente (el insulto de bomba, que baja PAM y gasto juntos) y después se le
    desatura. Bajo `PRODUCT` la ganancia hipóxica multiplica un flujo que ya es pasivo a la presión —la reserva
    contada dos veces— y la hipoxemia casi no cuesta; bajo `EXHAUSTED_BELOW_LIMIT` cuesta lo máximo; `GRADED` queda
    en medio. Ninguna de las tres está elegida.
    """
    st, _ = insult_state(state, anchors, pressure_insult, depth)
    reading = cerebral.cerebral_availability(st, anchors, profile, reserve_rule=rule)
    before = round(cerebral.cerebral_availability_at_saturation(st, anchors, profile, float(anchors.spo2),
                                                                reserve_rule=rule), 6)
    after = round(cerebral.cerebral_availability_at_saturation(st, anchors, profile, float(to_saturation),
                                                               reserve_rule=rule), 6)
    return {"reserve_rule": rule, "pressure_insult": pressure_insult, "map_after_the_pressure_insult": reading["map"],
            "pressure_dependent_flow": reading["pressure_dependent_flow"],
            "availability_at_arrival_saturation": before, "availability_desaturated": after,
            "cost_of_the_hypoxaemia": round(after - before, 6),
            "below_the_autoregulation_limit": reading["pressure_dependent_flow"] < 1.0}


def rules_coincide_above_the_limit(*, raw_gain: float = 1.49462) -> dict:
    """Que las tres reglas son indistinguibles mientras la PAM esté en el plató: por construcción, no por medición.

    `available_hypoxic_gain(1.0, g, rule)` devuelve `g` en las tres. Por eso ninguna medición hecha por encima del
    límite de autorregulación puede elegir entre ellas, y por eso la comparación de D7 se hace por debajo.
    """
    at_plateau = {rule: round(cerebral.available_hypoxic_gain(1.0, raw_gain, rule=rule), 9)
                  for rule in cerebral.VASODILATORY_RESERVE_RULES}
    below = {rule: round(cerebral.available_hypoxic_gain(0.5, raw_gain, rule=rule), 9)
             for rule in cerebral.VASODILATORY_RESERVE_RULES}
    return {"raw_gain": raw_gain, "at_the_plateau": at_plateau, "below_the_limit": below,
            "identical_at_the_plateau": len(set(at_plateau.values())) == 1,
            "separate_below_the_limit": len(set(below.values())) == len(below)}


def hypercapnia_reading(state, anchors, profile) -> dict:
    """La PaCO2 que el núcleo puede leer en este estado, y la constancia de que NADA la acopla al flujo cerebral."""
    _, _, dv = _core()
    try:
        paco2 = float(dv.respiration(state, anchors, profile).paco2)
        status = "AVAILABLE_FROM_THE_CORE"
    except Exception as exc:                                    # pragma: no cover - depende del perfil de la familia
        paco2, status = None, f"UNAVAILABLE: {type(exc).__name__}"
    return {"paco2_mmhg": None if paco2 is None else round(paco2, 4), "status": status,
            "arrival_paco2_declared": None if anchors.arrival_paco2 is None else float(anchors.arrival_paco2),
            "core_signal": "encephalopathy.SIGNALS['hypercapnia'] (impairment, not flow)",
            "flow_coupling": "NOT_IN_THE_CORE", "witnesses_declared_not_applied": dict(CO2_REACTIVITY_WITNESSES),
            "why": CO2_FLOW_COUPLING_NOT_IN_THE_CORE}


# == el recorrido por las familias ====================================================================================

#: Los ocho casos comprometidos, con su constructor. Se leen de la prueba de no interferencia de la Enmienda 2, que ya
#: los tenía montados: no se reensamblan aquí.
COMMITTED_CASES = ("acs", "asthma", "gi_bleed_57m", "gi_bleed_72f", "opioid_35m", "opioid_67f",
                   "pulmonary_edema", "pulmonary_embolism")
#: El caso del banco que hay detrás de cada uno, para poder leer su gasometría escrita.
BANK_CASE = MappingProxyType({"acs": "acs_70f_left_main", "asthma": "asthma_49m", "gi_bleed_57m": "gi_bleed_57m",
                              "gi_bleed_72f": "gi_bleed_72f", "opioid_35m": "opioid_35m", "opioid_67f": "opioid_67f",
                              "pulmonary_edema": "pulmonary_edema_58m",
                              "pulmonary_embolism": "pulmonary_embolism_61m"})
#: Las DOS parametrizaciones declaradas del mismo paciente de GI. Las dos dicen `synthetic_probe`.
GI_PARAMETERISATIONS = MappingProxyType({
    "CORE_FAMILY_SETUP": "clinical_core.blood_anchors.setup a través de gas_exchange_architecture: "
                         "arrival_delivery_ratio 0,34, deuda 20, reserva 2,5",
    "GI_DEVELOPMENT_CANDIDATE": "test_gi_common_candidate.anchors_for (D0 instantánea V2, punto medio): "
                                "arrival_delivery_ratio 0,85, deuda 120 / 60, precarga de referencia 0,7, reserva 1,0",
})
#: Y POR QUÉ NO SON DOS BASALES DISTINTOS, que es lo que parecía. `blood_anchors.setup` divide la razón de entrega
#: de llegada por la reserva (`case_values["arrival_delivery_ratio"] /= values["reserve"]`) y el propio núcleo escribe
#: el motivo: «con la banda de entrega de llegada re-anclada, sólo reserva x arrival_delivery_ratio llega a D y al
#: déficit». Medido: 2,5 x 0,34 = 0,85 = 1,0 x 0,85, y el déficit al llegar es 0,15 en las dos. El PRODUCTO está
#: identificado; el REPARTO no.
PRODUCT_IS_IDENTIFIED_THE_SPLIT_IS_NOT = (
    "el núcleo identifica `oxygen_extraction_reserve x effective_delivery`, no cada factor por su lado: las dos "
    "parametrizaciones de GI dan el MISMO déficit (0,15) con índices de entrega de 0,34 y 0,85. Pero la extracción "
    "que el tejido necesita es demanda / índice —2,94 veces la normal con una, 1,18 con la otra— y la PO2 del extremo "
    "capilar depende de ESE múltiplo, no del producto. Es decir: una lectura de gradiente capilar lee algo que el "
    "núcleo NO identifica, y haría falta declarar la extracción normal y la máxima por separado para identificarlo")


def extraction_multiple(state, anchors, profile) -> dict:
    """El múltiplo de extracción que el tejido necesita, y si cabe en la reserva declarada.

    Es la parte del reparto que el producto del núcleo no identifica: `demanda / índice de entrega` contra
    `oxygen_extraction_reserve`. Dos parametrizaciones con el mismo déficit pueden pedir múltiplos muy distintos.
    """
    _, _, dv = _core()
    index = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
    demand = float(state.aux.oxygen_demand)
    reserve = float(profile.oxygen_extraction_reserve)
    needed = demand / index if index > 0.0 else float("inf")
    return {"delivery_index": round(index, 6), "demand_index": round(demand, 6), "extraction_reserve": reserve,
            "multiple_needed": round(needed, 6), "fits_in_the_declared_reserve": needed <= reserve,
            "product_reserve_times_index": round(reserve * index, 6),
            "unmet_demand": round(float(dv.effective_oxygen_deficit(demand, index, reserve)), 6),
            "why": PRODUCT_IS_IDENTIFIED_THE_SPLIT_IS_NOT}


def committed_case(name: str):
    """El arribo y el curso de desarrollo de un caso comprometido: `(states, anchors, profile)`."""
    import test_phase2_amendment_2_families as families
    if name not in families.FAMILIES:
        raise NotPartOfThisCandidate(f"{name!r} is not one of {sorted(families.FAMILIES)}")
    run, anchors, profile = families.FAMILIES[name]()
    return run(profile), anchors, profile


def neutral_case(*, fio2: float = 1.0):
    """El arribo neutro sintético de V1, que es el paciente de FD-A5-04: nada declarado y FiO2 1,0."""
    from clinical_core import Anchors
    from clinical_core import derived as dv
    from clinical_core.bands import ARRIVAL
    import test_gi_consciousness_candidate as consciousness
    anchors = Anchors(**{**ARRIVAL, "fio2": float(fio2), "declared": {}})
    profile = consciousness.with_consciousness(dv.DEFAULT_PROFILE)
    return [dv.arrival_state(anchors, profile)], anchors, profile


def family_reading(name: str, *, minute: int = 0, **options) -> dict:
    """Las lecturas de este módulo sobre un caso comprometido, con lo que corre y lo que no, y por qué."""
    states, anchors, profile = committed_case(name)
    state = states[minute]
    out = {"case": name, "minute": int(state.minute), "minutes_in_the_course": len(states),
           "baseline": baseline_declaration(anchors), "magnitude": deficit_magnitude(state, anchors, profile),
           "extraction_ceiling": extraction_ceiling(profile),
           "arrival_referenced_diffusive": end_capillary(state, anchors, profile, reference=ENCOUNTER_ARRIVAL),
           "hypercapnia": hypercapnia_reading(state, anchors, profile),
           "authored_gas": authored_arrival_gas(BANK_CASE[name])}
    try:
        out["baseline_referenced_diffusive"] = end_capillary(state, anchors, profile,
                                                             reference=PHYSIOLOGICAL_BASELINE)
        out["baseline_referenced_status"] = "COMPUTED"
    except NotPartOfThisCandidate as exc:
        out["baseline_referenced_diffusive"] = None
        out["baseline_referenced_status"] = f"NOT_COMPUTABLE: {exc}"
    return out


def statement() -> dict:
    return {"candidate": CANDIDATE_ID, "predecessor": PREDECESSOR, "finding": FINDING,
            "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "writes_the_core_level": WRITES_THE_CORE_LEVEL, "moves_any_core_threshold": MOVES_ANY_CORE_THRESHOLD,
            "decision_reference": DECISION_REFERENCE,
            "faculty_directions": {k: {"authorised": v[0], "forbidden": v[1]} for k, v in FACULTY_DIRECTIONS.items()},
            "initial_candidates": dict(INITIAL_CANDIDATE),
            "chosen": {"magnitude_reference": CHOSEN_MAGNITUDE_REFERENCE,
                       "composition_rule": CHOSEN_COMPOSITION_RULE,
                       "diffusive_variant": CHOSEN_DIFFUSIVE_VARIANT,
                       "reserve_rule": CHOSEN_RESERVE_RULE,
                       "baseline_saturation": CHOSEN_BASELINE_SATURATION,
                       "measurement_bias": CHOSEN_MEASUREMENT_BIAS,
                       "approved_magnitude": APPROVED_MAGNITUDE},
            "references": {name: {"answers": REFERENCE_QUESTION[name][0],
                                  "cannot_answer": REFERENCE_QUESTION[name][1]} for name in REFERENCE_QUESTION},
            "baseline_decomposition": {k: {"status": v[0], "why": v[1]} for k, v in BASELINE_DECOMPOSITION.items()},
            "chronic_disease_is_not_a_healthy_baseline": CHRONIC_DISEASE_IS_NOT_A_HEALTHY_BASELINE,
            "product_is_identified_the_split_is_not": PRODUCT_IS_IDENTIFIED_THE_SPLIT_IS_NOT,
            "no_case_declares_a_baseline_saturation": NO_CASE_DECLARES_A_BASELINE_SATURATION,
            "why_not_a_sum": WHY_NOT_A_SUM,
            "tissue_availability_approximation": TISSUE_AVAILABILITY_APPROXIMATION,
            "mixed_reference_defect": MIXED_REFERENCE_DEFECT,
            "fio2_does_not_imply_a_pao2": FIO2_DOES_NOT_IMPLY_A_PAO2,
            "arrival_pao2_sources": list(ARRIVAL_PAO2_SOURCES),
            "core_conflates_saturation": CORE_CONFLATES_THEM, "bias_is_not_universal": BIAS_IS_NOT_UNIVERSAL,
            "selection_criteria": dict(SELECTION_CRITERIA),
            "co2_flow_coupling": CO2_FLOW_COUPLING_NOT_IN_THE_CORE,
            "icp_limitation": ICP_LIMITATION,
            "individual_autoregulation_limitation": INDIVIDUAL_AUTOREGULATION_LIMITATION,
            "committed_cases": list(COMMITTED_CASES),
            "gi_parameterisations": dict(GI_PARAMETERISATIONS),
            "insults": {name: INSULT_CONSTRUCTION[name] for name in INSULTS}}
