"""Enmienda 5 · decisión 6: la reserva de extracción y la demanda metabólica, VARIABLES y dependientes del estado.

EL PUNTO DE PARTIDA, QUE EL NÚCLEO YA DECLARA. `oxygen_extraction_reserve` es `E_max / E_normal`, y su omisión es
1,0 con esta nota escrita en el propio núcleo: «1 es el modelo previo a P2I-2P conservado como omisión neutra (sin
reserva: cualquier entrega por debajo de la demanda es un déficit), **no un valor fisiológico**». `oxygen_demand` es
el producto de la basal del caso por los factores declarados del minuto, y **ningún contribuyente registrado declara
un factor**: sólo la sonda `bands.Demand`. Las dos capas existen y están quietas.

LA MEDICIÓN QUE CAMBIA EL ENCUADRE, y que hay que decir antes que nada: la reserva **ya no es 1,0 en todas partes**.
El perfil de ácido-base con el que corren las ocho familias comprometidas la tiene en **2,5**, con la entrega de
llegada re-anclada a 0,34 para que el producto siga valiendo 0,85. Es decir, el núcleo ya tiene una reserva no neutra
viva, y la tiene **re-anclada**, porque (y esto se mide, no se supone) sólo el producto `reserva x
arrival_delivery_ratio` alcanza la deuda: `test_core_prior_state_reach.product_invariance` da 0 exacto.

De ahí sale la regla de este módulo: **una reserva variable sólo aporta algo donde el producto NO lo explica**. Un
número distinto de reserva con la entrega de llegada compensada es el mismo paciente. Lo que no es el mismo paciente
es una reserva que **cambia dentro del encuentro**, o que depende de un estado que la entrega de llegada no conoce.

LOS TRES CANDIDATOS DE RESERVA, cada uno sobre una coordenada que el núcleo YA tiene, y con su evidencia separada de
su forma funcional:

  R0 CONSTANT_NEUTRAL      lo de hoy. Devuelve `profile.oxygen_extraction_reserve` sin mirar nada. Es la omisión y
                           la compatibilidad histórica: con ella, bit a bit, no cambia nada.
  R1 DISTRIBUTIVE_LOSS     la reserva CAE con la carga vasodilatadora (`aux.vasodilatory_burden`, P2W-1). En el shock
                           distributivo la capacidad de extracción baja —cortocircuito microcirculatorio, pérdida de
                           la autorregulación hipóxica, saturación venosa central ALTA con hipoxia tisular—. Dirección
                           sostenida por la literatura de microcirculación; magnitud NO identificada.
  R2 DIFFUSION_FLOOR       la reserva está acotada por la PO2 capilar que todavía difunde. Extraer más baja la
                           saturación de extremo capilar, y por debajo de la PO2 crítica no hay gradiente que extraer:
                           el mismo paciente desaturado tiene MENOS reserva aunque su cociente de extracción máximo
                           sea el mismo. Usa la ODC del propio núcleo y la región de PO2 capilar crítica que el
                           candidato cerebral ya declaró: no se inventa ninguna constante.
  R3 DEBT_EXHAUSTION       una reserva de la que ya se tiró no está intacta: decae con la deuda D acumulada. La
                           dirección tiene soporte (el deterioro microcirculatorio progresivo del shock prolongado);
                           la FORMA es una decisión de modelado y está marcada como tal.

LOS DOS CANDIDATOS DE DEMANDA, también sobre coordenadas existentes:

  M0 BASELINE_ONLY         lo de hoy: la basal del caso, sin factores.
  M1 WORK_OF_BREATHING     el costo de oxígeno de respirar crece con la frecuencia respiratoria. En el fallo
                           respiratorio llega a una fracción grande del VO2 total; la dirección está bien sostenida y
                           el coeficiente no.
  M2 SYMPATHETIC_WORK      el efecto calorígeno de las catecolaminas y el trabajo cardíaco de la taquicardia suben el
                           consumo. Lee `aux.sympathetic_drive`.

Y LO QUE FALTA Y SE DICE QUE FALTA: la fiebre (≈ 10–13 % de VO2 por °C) no se puede representar porque **el núcleo no
tiene temperatura**. Pedirla falla cerrado; no se sustituye por otro campo.

LA PARTE QUE EL MANDATO PIDE EXPRESAMENTE —oferta, extracción, demanda, compensación y AGOTAMIENTO— es la
realimentación: M1 y M2 leen cantidades que el déficit produce, así que cierran un lazo (demanda ↑ → déficit ↑ →
acidosis y simpático ↑ → demanda ↑). Este módulo lo mide (`demand_loop_gain`) en vez de suponer que converge.

COMPATIBILIDAD HISTÓRICA. `UNSET` es la omisión de todo: con el perfil candidato sin declarar, `reserve_of` devuelve
exactamente `profile.oxygen_extraction_reserve` y `demand_factor` exactamente 1,0, y una prueba comprueba que las
ocho familias dan trayectorias idénticas bit a bit. Nada de esto está elegido: `CHOSEN_RESERVE_MODEL`,
`CHOSEN_DEMAND_MODEL` y `CHOSEN_COMPOSITION` son `None`.
"""
from __future__ import annotations

import math
from types import MappingProxyType

CANDIDATE_ID = "EXTRACTION_RESERVE_AND_DEMAND_CANDIDATE_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
WRITES_ANY_CORE_STATE = False
DECISION_REFERENCE = "mandato del 2026-12-21, punto 6: reserva de extracción y demanda metabólica variables"

#: Ninguno elegido. Lo comprueba una prueba.
CHOSEN_RESERVE_MODEL = None
CHOSEN_DEMAND_MODEL = None
CHOSEN_COMPOSITION = None
CHOSEN_WITNESS = None

UNSET = "UNSET"


class NotPartOfThisCandidate(Exception):
    """Un modelo, un testigo o una magnitud que este candidato no representa. Falla cerrado."""


# -- lo que la reserva es, anclado a cocientes de extracción y no a un número suelto -------------------------------

#: El cociente de extracción NORMAL en reposo: (SaO2 - SvO2) / SaO2, con SaO2 ~0,97 y SvO2 ~0,72-0,75. Región con
#: testigos; ninguno elegido. Es el denominador de `E_max / E_normal`, de modo que la reserva NO es un parámetro
#: suelto: es el cociente de dos cocientes de extracción, y cada uno tiene su propia referencia.
NORMAL_EXTRACTION_RATIO_WITNESSES = MappingProxyType({"LOW": 0.22, "CENTER_REFERENCE": 0.25, "HIGH": 0.28})
#: El cociente de extracción CRÍTICO: el que se alcanza en el punto de entrega crítica, donde el consumo pasa a
#: depender de la oferta. Región con testigos; ninguno elegido.
CRITICAL_EXTRACTION_RATIO_WITNESSES = MappingProxyType({"LOW": 0.50, "CENTER_REFERENCE": 0.60, "HIGH": 0.70})

#: De dónde sale cada región, y qué clase de afirmación es. `EVIDENCE` es literatura publicada; `INFERENCE` es un
#: razonamiento fisiológico que la literatura sostiene en DIRECCIÓN pero no en magnitud; `MODELLING_DECISION` es una
#: elección de forma funcional que no es ninguna de las dos. La distinción es del mandato y se conserva por campo.
EVIDENCE, INFERENCE, MODELLING_DECISION, NOT_REPRESENTABLE = ("PUBLISHED_EVIDENCE", "PHYSIOLOGICAL_INFERENCE",
                                                              "MODELLING_DECISION", "NOT_REPRESENTABLE_BY_THE_CORE")
EVIDENCE_BASIS = MappingProxyType({
    "normal_extraction_ratio": (EVIDENCE, "el cociente de extracción en reposo de un adulto sano, de la diferencia "
                                          "arterio-venosa de saturación de libro (SaO2 ~97 %, SvO2 ~72-75 %)"),
    "critical_extraction_ratio": (EVIDENCE, "el cociente de extracción en el punto de entrega crítica, descrito en "
                                            "humanos tanto en hemodilución normovolémica controlada como en la "
                                            "retirada de soporte vital; el rango publicado es ancho y por eso es una "
                                            "región y no un número"),
    "distributive_loss": (INFERENCE, "en el shock distributivo la EXTRACCIÓN está alterada, no sólo la entrega: "
                                     "cortocircuito microcirculatorio y saturación venosa central alta con hipoxia "
                                     "tisular. La dirección está sostenida; el coeficiente no está identificado"),
    "diffusion_floor": (INFERENCE, "la extracción termina donde el gradiente difusivo termina: por debajo de la PO2 "
                                   "capilar crítica no hay presión parcial que difunda, por mucho cociente de "
                                   "extracción que quede. La PO2 crítica es la región que el candidato cerebral ya "
                                   "declaró, y no se redeclara aquí"),
    "debt_exhaustion": (MODELLING_DECISION, "que una reserva usada se gaste tiene soporte en el deterioro "
                                            "microcirculatorio del shock prolongado, pero la constante de tiempo y la "
                                            "forma exponencial son una decisión de modelado, no una medición"),
    "work_of_breathing": (EVIDENCE, "el costo de oxígeno de respirar es pequeño en reposo y crece mucho en el fallo "
                                    "respiratorio, hasta una fracción grande del VO2 total; la dirección y el orden "
                                    "de magnitud están descritos, el coeficiente de este modelo no"),
    "sympathetic_work": (INFERENCE, "el efecto calorígeno de las catecolaminas y el trabajo de la taquicardia suben "
                                    "el consumo; la dirección está sostenida y la magnitud por unidad de impulso "
                                    "simpático del núcleo no tiene equivalente publicado"),
    "fever": (NOT_REPRESENTABLE, "≈ 10-13 % de VO2 por grado, pero el núcleo NO tiene temperatura: pedirla falla "
                                 "cerrado y no se sustituye por otro campo"),
})


def reserve_from_extraction_ratios(*, normal: str = "CENTER_REFERENCE", critical: str = "CENTER_REFERENCE") -> float:
    """`E_max / E_normal` a partir de los dos cocientes de extracción. Nunca por debajo de 1 (el núcleo lo exige)."""
    for name, table in (("normal", NORMAL_EXTRACTION_RATIO_WITNESSES),
                        ("critical", CRITICAL_EXTRACTION_RATIO_WITNESSES)):
        witness = normal if name == "normal" else critical
        if witness not in table:
            raise NotPartOfThisCandidate(f"{witness!r} is not one of the {name} extraction witnesses: {list(table)}")
    ratio = CRITICAL_EXTRACTION_RATIO_WITNESSES[critical] / NORMAL_EXTRACTION_RATIO_WITNESSES[normal]
    if ratio < 1.0:
        raise NotPartOfThisCandidate("a critical extraction ratio below the normal one is not a reserve")
    return ratio


# -- los modelos de reserva -------------------------------------------------------------------------------------------

CONSTANT_NEUTRAL = "R0_CONSTANT_NEUTRAL"
DISTRIBUTIVE_LOSS = "R1_DISTRIBUTIVE_LOSS"
DIFFUSION_FLOOR = "R2_DIFFUSION_FLOOR"
DEBT_EXHAUSTION = "R3_DEBT_EXHAUSTION"
RESERVE_MODELS = (CONSTANT_NEUTRAL, DISTRIBUTIVE_LOSS, DIFFUSION_FLOOR, DEBT_EXHAUSTION)

RESERVE_MODEL_MEANING = MappingProxyType({
    CONSTANT_NEUTRAL: "lo de hoy: la reserva del perfil, sin mirar el estado. La omisión y la compatibilidad",
    DISTRIBUTIVE_LOSS: "la capacidad de extracción cae con la carga vasodilatadora: extracción alterada, no entrega",
    DIFFUSION_FLOOR: "la extracción se acaba donde se acaba el gradiente: el desaturado tiene menos reserva real",
    DEBT_EXHAUSTION: "la reserva se gasta: la de un paciente con dos horas de deuda no es la de uno que acaba de caer",
})

#: Cuánta de la reserva por encima de 1 se pierde con carga vasodilatadora plena. Región; ninguno elegido.
DISTRIBUTIVE_LOSS_WITNESSES = MappingProxyType({"LOW": 0.20, "CENTER_REFERENCE": 0.45, "HIGH": 0.70})
#: Los índice-minutos de deuda que gastan una fracción 1 - 1/e de la reserva por encima de 1. Región; ninguno elegido.
EXHAUSTION_TAU_WITNESSES = MappingProxyType({"LOW": 240.0, "CENTER_REFERENCE": 120.0, "HIGH": 60.0})


def _witness(table: MappingProxyType, witness: str, what: str) -> float:
    if witness not in table:
        raise NotPartOfThisCandidate(f"{witness!r} is not one of the {what} witnesses: {list(table)}")
    return float(table[witness])


def reserve_of(state, anchors, profile, *, model: str = UNSET, witness: str = "CENTER_REFERENCE",
               normal: str = "CENTER_REFERENCE", critical: str = "CENTER_REFERENCE",
               base: float | None = None) -> float:
    """La reserva de extracción de ESTE minuto.

    Con `model = UNSET` devuelve exactamente `profile.oxygen_extraction_reserve`: la omisión neutra, sin tocar nada.
    Con un modelo declarado, parte de `base` —o de la reserva que los cocientes de extracción dan— y la modula por el
    estado. Nunca baja de 1, que es el dominio que el núcleo exige (`CoreProfile.__post_init__`).
    """
    if model == UNSET:
        return float(profile.oxygen_extraction_reserve)
    if model not in RESERVE_MODELS:
        raise NotPartOfThisCandidate(f"{model!r} is not one of the reserve models: {list(RESERVE_MODELS)}")
    start = (reserve_from_extraction_ratios(normal=normal, critical=critical) if base is None else float(base))
    if start < 1.0:
        raise NotPartOfThisCandidate("a reserve below 1 is not a reserve: maximal extraction is never below normal")
    headroom = start - 1.0
    if model == CONSTANT_NEUTRAL:
        return start
    if model == DISTRIBUTIVE_LOSS:
        burden = float(getattr(state.aux, "vasodilatory_burden", 0.0) or 0.0)
        if not 0.0 <= burden <= 1.0:
            raise NotPartOfThisCandidate(f"a vasodilatory burden is a share in [0, 1], not {burden!r}")
        return 1.0 + headroom * max(0.0, 1.0 - _witness(DISTRIBUTIVE_LOSS_WITNESSES, witness,
                                                        "distributive-loss") * burden)
    if model == DEBT_EXHAUSTION:
        tau = _witness(EXHAUSTION_TAU_WITNESSES, witness, "exhaustion")
        return 1.0 + headroom * math.exp(-max(0.0, float(state.D)) / tau)
    return _diffusion_floor_reserve(state, anchors, profile, start=start, normal=normal, witness=witness)


def _diffusion_floor_reserve(state, anchors, profile, *, start: float, normal: str, witness: str) -> float:
    """R2: la reserva que el gradiente difusivo deja, con la ODC del núcleo y la PO2 crítica ya declarada.

    La extracción máxima alcanzable es la que lleva la saturación de extremo capilar justo hasta la PO2 capilar
    crítica; por debajo de ella no hay gradiente. En saturación arterial `S` y con cociente normal `E_n`, el cociente
    alcanzable es `(S - S_crit) / S`, y la reserva `min(start, ese cociente / E_n)`. Con la saturación de un paciente
    sano el tope está muy por encima de `start` y el modelo no muerde: muerde al desaturar, que es su razón de ser.
    """
    import test_core_cerebral_oxygen as cerebral
    from clinical_core import derived as dv
    critical_po2 = _witness(cerebral.CRITICAL_CAPILLARY_PO2_WITNESSES, witness, "critical capillary PO2")
    saturation = float(dv._perfusion(state, anchors, profile)[2]) / 100.0
    floor = float(dv.oxygen_saturation_from_pao2(critical_po2)) / 100.0
    if saturation <= floor:
        return 1.0
    reachable = (saturation - floor) / saturation
    return max(1.0, min(start, reachable / NORMAL_EXTRACTION_RATIO_WITNESSES[normal]))


#: Cómo se componen varios modelos de reserva a la vez. No se multiplican a ciegas: una reserva es una CAPACIDAD, y
#: dos limitaciones de la misma capacidad no se acumulan multiplicando. Tres reglas, ninguna elegida.
WORST_OF_ALL = "WORST_OF_ALL"
PRODUCT_OF_LOSSES = "PRODUCT_OF_LOSSES"
SINGLE_MODEL = "SINGLE_MODEL"
RESERVE_COMPOSITIONS = (WORST_OF_ALL, PRODUCT_OF_LOSSES, SINGLE_MODEL)
COMPOSITION_MEANING = MappingProxyType({
    WORST_OF_ALL: "la limitación que más aprieta manda (el mínimo): no suma dos lecturas de la misma capacidad",
    PRODUCT_OF_LOSSES: "cada modelo se lleva su fracción de la reserva por encima de 1, una tras otra",
    SINGLE_MODEL: "un solo modelo a la vez; lo que hay que usar mientras no haya una decisión de composición",
})


def composed_reserve(state, anchors, profile, *, models: tuple, rule: str = WORST_OF_ALL,
                     witness: str = "CENTER_REFERENCE", normal: str = "CENTER_REFERENCE",
                     critical: str = "CENTER_REFERENCE") -> dict:
    """Varios modelos de reserva sobre el mismo minuto, compuestos por la regla pedida."""
    if rule not in RESERVE_COMPOSITIONS:
        raise NotPartOfThisCandidate(f"{rule!r} is not one of the compositions: {list(RESERVE_COMPOSITIONS)}")
    if not models:
        raise NotPartOfThisCandidate("a composition needs at least one model")
    if rule == SINGLE_MODEL and len(models) != 1:
        raise NotPartOfThisCandidate("SINGLE_MODEL composes exactly one model; that is the point of it")
    start = reserve_from_extraction_ratios(normal=normal, critical=critical)
    each = {name: reserve_of(state, anchors, profile, model=name, witness=witness, normal=normal, critical=critical)
            for name in models}
    if rule == PRODUCT_OF_LOSSES:
        kept = 1.0
        for value in each.values():
            kept *= (value - 1.0) / (start - 1.0) if start > 1.0 else 1.0
        composed = 1.0 + (start - 1.0) * kept
    else:
        composed = min(each.values())
    return {"rule": rule, "models": list(models), "start": round(start, 6),
            "each": {name: round(value, 6) for name, value in sorted(each.items())},
            "composed": round(composed, 6), "chosen": CHOSEN_COMPOSITION}


# -- los modelos de demanda ---------------------------------------------------------------------------------------------

BASELINE_ONLY = "M0_BASELINE_ONLY"
WORK_OF_BREATHING = "M1_WORK_OF_BREATHING"
SYMPATHETIC_WORK = "M2_SYMPATHETIC_WORK"
DEMAND_MODELS = (BASELINE_ONLY, WORK_OF_BREATHING, SYMPATHETIC_WORK)
DEMAND_MODEL_MEANING = MappingProxyType({
    BASELINE_ONLY: "lo de hoy: la basal del caso y nada más. Ningún contribuyente registrado declara un factor",
    WORK_OF_BREATHING: "el oxígeno que cuesta respirar, creciente con la frecuencia respiratoria sobre la intrínseca",
    SYMPATHETIC_WORK: "el consumo que la respuesta simpática añade, leído del impulso del propio núcleo",
})

#: Cuánto sube la demanda cuando la frecuencia respiratoria DOBLA la intrínseca. Región; ninguno elegido.
WORK_OF_BREATHING_WITNESSES = MappingProxyType({"LOW": 0.10, "CENTER_REFERENCE": 0.20, "HIGH": 0.30})
#: Cuánto sube la demanda por unidad de impulso simpático del núcleo. Región; ninguno elegido.
SYMPATHETIC_WORK_WITNESSES = MappingProxyType({"LOW": 0.05, "CENTER_REFERENCE": 0.12, "HIGH": 0.20})
#: El techo del factor de demanda. No es una calibración: es la cota que impide que el lazo de realimentación se
#: dispare sin que nadie lo vea, y se declara aquí para poder medir si el lazo lo alcanza.
DEMAND_FACTOR_CEILING = 2.0


def demand_factor(state, anchors, profile, *, model: str = UNSET, witness: str = "CENTER_REFERENCE") -> float:
    """El factor sobre la demanda basal que este minuto declara. `UNSET` devuelve exactamente 1,0."""
    if model == UNSET:
        return 1.0
    if model not in DEMAND_MODELS:
        raise NotPartOfThisCandidate(f"{model!r} is not one of the demand models: {list(DEMAND_MODELS)}")
    if model == BASELINE_ONLY:
        return 1.0
    from clinical_core import derived as dv
    if model == WORK_OF_BREATHING:
        intrinsic = float(getattr(anchors, "intrinsic_respiratory_rate", None) or anchors.respiratory_rate)
        if not intrinsic > 0.0:
            raise NotPartOfThisCandidate("a respiratory rate reference is positive")
        now = float(dv.derive(state, anchors, profile).respiratory_rate)
        excess = max(0.0, (now - intrinsic) / intrinsic)
        return min(DEMAND_FACTOR_CEILING, 1.0 + _witness(WORK_OF_BREATHING_WITNESSES, witness,
                                                         "work-of-breathing") * excess)
    drive = max(0.0, float(state.aux.sympathetic_drive))
    return min(DEMAND_FACTOR_CEILING, 1.0 + _witness(SYMPATHETIC_WORK_WITNESSES, witness, "sympathetic-work") * drive)


def fever_factor(*_args, **_kwargs):
    """No existe. La fiebre sube el VO2 y el núcleo no tiene temperatura: pedirla falla cerrado."""
    raise NotPartOfThisCandidate(EVIDENCE_BASIS["fever"][1])


def demand_of(state, anchors, profile, *, model: str = UNSET, witness: str = "CENTER_REFERENCE") -> float:
    """El índice de demanda del minuto: la basal del caso por el factor del modelo. `UNSET` da la basal exacta."""
    return float(anchors.metabolic_demand_baseline) * demand_factor(state, anchors, profile,
                                                                    model=model, witness=witness)


# -- oferta, extracción, demanda, compensación y agotamiento, en una sola lectura ---------------------------------------

def balance(state, anchors, profile, *, reserve_model: str = UNSET, demand_model: str = UNSET,
            witness: str = "CENTER_REFERENCE", normal: str = "CENTER_REFERENCE",
            critical: str = "CENTER_REFERENCE") -> dict:
    """El balance de oxígeno del minuto con la reserva y la demanda de los modelos pedidos, y con los del núcleo al lado.

    Usa `derived.oxygen_balance`, que es la aritmética certificada del núcleo: aquí no se reimplementa ni el déficit
    ni el estado ADEQUATE / COMPENSATED / CRITICAL. Lo único que cambia son las DOS entradas.
    """
    from clinical_core import derived as dv
    delivery = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
    core = dv.oxygen_balance(delivery, float(state.aux.oxygen_demand), float(profile.oxygen_extraction_reserve))
    reserve = reserve_of(state, anchors, profile, model=reserve_model, witness=witness,
                         normal=normal, critical=critical)
    demand = demand_of(state, anchors, profile, model=demand_model, witness=witness)
    ours = dv.oxygen_balance(delivery, demand, reserve)
    return {"reserve_model": reserve_model, "demand_model": demand_model, "witness": witness,
            "delivery_index": round(delivery, 6),
            "core": {"reserve": round(float(profile.oxygen_extraction_reserve), 6),
                     "demand": round(float(state.aux.oxygen_demand), 6),
                     "critical_delivery": round(core.critical_delivery, 6),
                     "effective_deficit": round(core.effective_deficit, 6), "state": core.state},
            "candidate": {"reserve": round(reserve, 6), "demand": round(demand, 6),
                          "critical_delivery": round(ours.critical_delivery, 6),
                          "effective_deficit": round(ours.effective_deficit, 6), "state": ours.state},
            "deficit_difference": round(ours.effective_deficit - core.effective_deficit, 6),
            "reserve_is_exhausted": ours.state == dv.OXYGEN_CRITICAL,
            "compensation_is_carrying_it": ours.state == dv.OXYGEN_COMPENSATED,
            "neutral_by_default": reserve_model == UNSET and demand_model == UNSET}


def exhaustion_course(states, anchors, profile, *, witness: str = "CENTER_REFERENCE",
                      normal: str = "CENTER_REFERENCE", critical: str = "CENTER_REFERENCE",
                      minutes: tuple | None = None) -> dict:
    """El AGOTAMIENTO que el mandato nombra: cuándo la compensación deja de alcanzar, con R3 y con la constante.

    Devuelve el primer minuto en que el balance pasa de COMPENSATED a CRITICAL con cada lectura, que es la medida de
    cuánto adelanta el agotamiento el momento en que el déficit empieza a acumularse.
    """
    from clinical_core import derived as dv
    picked = range(len(states)) if minutes is None else minutes
    rows, first = {}, {}
    for model in (CONSTANT_NEUTRAL, DEBT_EXHAUSTION):
        onset = None
        series = []
        for minute in picked:
            state = states[minute]
            delivery = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
            reserve = reserve_of(state, anchors, profile, model=model, witness=witness,
                                 normal=normal, critical=critical)
            item = dv.oxygen_balance(delivery, float(state.aux.oxygen_demand), reserve)
            if onset is None and item.state == dv.OXYGEN_CRITICAL:
                onset = int(minute)
            series.append({"minute": int(minute), "reserve": round(reserve, 6),
                           "critical_delivery": round(item.critical_delivery, 6),
                           "effective_deficit": round(item.effective_deficit, 6), "state": item.state})
        rows[model], first[model] = series, onset
    advance = (None if first[DEBT_EXHAUSTION] is None or first[CONSTANT_NEUTRAL] is None
               else first[CONSTANT_NEUTRAL] - first[DEBT_EXHAUSTION])
    return {"witness": witness, "first_critical_minute": first,
            "exhaustion_advances_the_onset_by_minutes": advance,
            "reserve_at_the_end": {model: rows[model][-1]["reserve"] for model in rows},
            "course": rows}


def debt_with_variable_reserve(states, anchors, profile, *, reserve_model: str = DEBT_EXHAUSTION,
                               demand_model: str = UNSET, witness: str = "CENTER_REFERENCE",
                               normal: str = "CENTER_REFERENCE", critical: str = "CENTER_REFERENCE") -> dict:
    """La deuda reintegrada con una reserva que CAMBIA dentro del encuentro, contra la del núcleo.

    POR QUÉ HACE FALTA. Con el producto `reserva x entrega de llegada` fijo, gastar la reserva al llegar no cambia
    **nada** de lo que D integra (medido: 0,0 exacto, `test_core_disease_stake.spending_the_reserve_alone`). Lo único
    que una reserva puede aportar a la dinámica es cambiar **durante** el encuentro, porque entonces el producto deja
    de ser constante y D sí lo ve. Esto lo mide.

    CÓMO, Y CON QUÉ LÍMITE. Se reintegra D con la MISMA aritmética del núcleo —`effective_oxygen_deficit`,
    `debt_per_delivery_deficit` y `debt_clearance_tau_min` del propio perfil, sin constante nueva— sobre los estados
    que el núcleo ya produjo. Es **abierto**: los estados se calcularon con la reserva constante, así que el simpático,
    el tono y la presión no responden a la deuda recalculada. Es una cota de primer orden, no una simulación cerrada,
    y se dice.
    """
    from clinical_core import derived as dv
    if not states:
        raise NotPartOfThisCandidate("a debt course needs at least one state")
    per_deficit = float(profile.debt_per_delivery_deficit)
    tau = float(profile.debt_clearance_tau_min)
    def _deficit(state, reserve, demand):
        delivery = float(dv.effective_delivery(dv.delivery_rel_of(state, anchors, profile), anchors))
        return dv.effective_oxygen_deficit(demand, delivery, reserve)

    rows = {}
    for model in (CONSTANT_NEUTRAL, reserve_model):
        debt = float(states[0].D)
        course, reserves = [debt], []
        # El núcleo lee la entrega al PRINCIPIO del minuto y retira el repago si el minuto TERMINA en déficit
        # (`integration._oxygen_debt` y `_no_repayment_across`, P2I-2AD). La reintegración usa esas dos reglas tal
        # cual; una prueba comprueba que con la reserva constante reproduce la D del núcleo.
        for index, start in enumerate(states[:-1]):
            reserve = (float(profile.oxygen_extraction_reserve) if model == CONSTANT_NEUTRAL
                       else reserve_of(dataclasses_replace_debt(start, debt), anchors, profile, model=model,
                                       witness=witness, normal=normal, critical=critical,
                                       base=float(profile.oxygen_extraction_reserve)))
            demand = demand_of(start, anchors, profile, model=demand_model, witness=witness)
            opening = _deficit(start, reserve, demand)
            if opening > 0.0:
                debt = max(0.0, debt + per_deficit * opening)
            elif _deficit(states[index + 1], reserve, demand) > 0.0:
                debt = max(0.0, debt)                      # el minuto cruza: ni repaga ni acumula
            else:
                debt = max(0.0, debt - debt / tau)
            course.append(debt)
            reserves.append(reserve)
        rows[model] = {"debt": course, "reserve_first": (round(reserves[0], 6) if reserves else None),
                       "reserve_last": (round(reserves[-1], 6) if reserves else None)}
    constant, variable = rows[CONSTANT_NEUTRAL]["debt"], rows[reserve_model]["debt"]
    core = [float(state.D) for state in states]
    return {"reserve_model": reserve_model, "demand_model": demand_model, "witness": witness,
            "minutes": len(states) - 1, "open_loop": True,
            "reintegration_reproduces_the_core": max(abs(a - b) for a, b in zip(core, constant)) <= 1e-6,
            "worst_reintegration_gap": max(abs(a - b) for a, b in zip(core, constant)),
            "reserve_first": rows[reserve_model]["reserve_first"], "reserve_last": rows[reserve_model]["reserve_last"],
            "final_debt_constant": round(constant[-1], 6), "final_debt_variable": round(variable[-1], 6),
            "extra_debt_from_the_variable_reserve": round(variable[-1] - constant[-1], 6),
            "worst_minute_difference": round(max(abs(a - b) for a, b in zip(constant, variable)), 6),
            "limit": ("open-loop: the states were produced with the constant reserve, so sympathetic tone, pressure "
                      "and flow do not respond to the recomputed debt. A first-order bound, not a closed simulation")}


def dataclasses_replace_debt(state, debt: float):
    """El mismo estado con la deuda recalculada, que es lo único que R3 lee de él. No toca el núcleo."""
    import dataclasses as _dc
    return _dc.replace(state, D=float(debt))


def demand_loop_gain(state, anchors, profile, *, demand_model: str = WORK_OF_BREATHING,
                     witness: str = "CENTER_REFERENCE", steps: int = 12) -> dict:
    """EL LAZO: la demanda lee una cantidad que el déficit produce, así que se realimenta. ¿Converge, y a cuánto?

    Se itera el punto fijo sobre el MISMO estado —demanda → déficit → (la cantidad que el modelo lee) → demanda— sin
    tocar el núcleo, y se reporta la razón entre pasos sucesivos. Es una medición de estabilidad, no una física: el
    estado no evoluciona. Si la razón no baja, el lazo no es una contracción y el modelo no se puede declarar.
    """
    from clinical_core import derived as dv
    delivery = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
    reserve = float(profile.oxygen_extraction_reserve)
    baseline = float(anchors.metabolic_demand_baseline)
    factor = demand_factor(state, anchors, profile, model=demand_model, witness=witness)
    demand, trail = baseline * factor, []
    for _ in range(max(1, int(steps))):
        deficit = dv.effective_oxygen_deficit(demand, delivery, reserve)
        # El déficit sube el impulso simpático y la carga ácida; las dos son las entradas que los modelos leen. Aquí
        # se usa la sensibilidad del propio perfil y no una nueva.
        extra = (float(profile.acute_deficit_to_sympathetic_gain) * deficit if demand_model == SYMPATHETIC_WORK
                 else float(profile.rr_per_lactate) * deficit / max(1.0, float(anchors.respiratory_rate)))
        nxt = min(DEMAND_FACTOR_CEILING * baseline,
                  baseline * (factor + (_witness(SYMPATHETIC_WORK_WITNESSES, witness, "sympathetic-work")
                                        if demand_model == SYMPATHETIC_WORK
                                        else _witness(WORK_OF_BREATHING_WITNESSES, witness,
                                                      "work-of-breathing")) * max(0.0, extra)))
        trail.append(nxt)
        if abs(nxt - demand) < 1e-12:
            demand = nxt
            break
        demand = nxt
    # Las razones se calculan sobre los valores SIN redondear y por encima de un piso: dos diferencias ya en el ruido
    # de la coma flotante pueden dar una razón de 1 que no dice nada sobre la contracción.
    gaps = [abs(trail[i + 1] - trail[i]) for i in range(len(trail) - 1)]
    ratios = [gaps[i + 1] / gaps[i] for i in range(len(gaps) - 1) if gaps[i] > 1e-9]
    return {"demand_model": demand_model, "witness": witness, "steps": len(trail),
            "demand_fixed_point": round(demand, 6), "baseline": baseline,
            "amplification_over_baseline": round(demand / baseline, 6),
            "worst_step_ratio": round(max(ratios), 6) if ratios else 0.0,
            "converges": bool(not ratios or max(ratios) < 1.0),
            "hits_the_ceiling": demand >= DEMAND_FACTOR_CEILING * baseline - 1e-12,
            "trail": [round(value, 8) for value in trail]}


def statement() -> dict:
    return {"candidate": CANDIDATE_ID, "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "writes_any_core_state": WRITES_ANY_CORE_STATE, "decision_reference": DECISION_REFERENCE,
            "reserve_models": list(RESERVE_MODELS), "demand_models": list(DEMAND_MODELS),
            "compositions": list(RESERVE_COMPOSITIONS),
            "reserve_model_meaning": dict(RESERVE_MODEL_MEANING), "demand_model_meaning": dict(DEMAND_MODEL_MEANING),
            "evidence_basis": {name: list(row) for name, row in EVIDENCE_BASIS.items()},
            "witnesses": {"normal_extraction_ratio": dict(NORMAL_EXTRACTION_RATIO_WITNESSES),
                          "critical_extraction_ratio": dict(CRITICAL_EXTRACTION_RATIO_WITNESSES),
                          "distributive_loss": dict(DISTRIBUTIVE_LOSS_WITNESSES),
                          "exhaustion_tau_index_minutes": dict(EXHAUSTION_TAU_WITNESSES),
                          "work_of_breathing": dict(WORK_OF_BREATHING_WITNESSES),
                          "sympathetic_work": dict(SYMPATHETIC_WORK_WITNESSES)},
            "chosen_reserve_model": CHOSEN_RESERVE_MODEL, "chosen_demand_model": CHOSEN_DEMAND_MODEL,
            "chosen_composition": CHOSEN_COMPOSITION, "chosen_witness": CHOSEN_WITNESS,
            "default_is_neutral": {"reserve_of": "profile.oxygen_extraction_reserve exactly",
                                   "demand_factor": "1.0 exactly"},
            "what_a_variable_reserve_adds": ("only what the product reserve x arrival_delivery_ratio cannot say: a "
                                             "reserve that CHANGES within the encounter, or one that depends on a "
                                             "state the arrival ratio does not know")}
