"""Enmienda 5 · decisión 8, segunda mitad: el paciente que llega en una ETAPA de su enfermedad, no en un punto.

LO QUE EL MANDATO PIDE, textual: «pacientes que puedan comenzar el encuentro en distintas etapas de su enfermedad, con
reservas fisiológicas diferentes y consecuencias acumuladas antes de la llegada del residente».

LO QUE ESTE MÓDULO HACE, y lo que deliberadamente NO hace. Hace una cosa: declarar ETAPAS como conjuntos COHERENTES de
los campos previos que el núcleo ya tiene, con la regla de no doble contabilidad atada por construcción. No inventa
ningún campo, no cambia ninguna física y no elige ninguna etapa: las cuatro son testigos de una región y
`CHOSEN_STAGE is None`.

LA REGLA QUE LO GOBIERNA, y de dónde sale. `test_core_prior_state_reach` mide, antes que nada, qué coordenada lleva ya
cada déficit. De esa medición salen tres prohibiciones duras, y las tres están atadas aquí:

  1. LA RESERVA Y LA ENTREGA DE LLEGADA SON UNA SOLA COORDENADA PARA LA DEUDA. Sólo su producto alcanza D (medido:
     diferencia 0,0 exacta en las ocho familias). Una etapa declara **el producto**, nunca los dos factores como dos
     agravantes: `supply_product` es el campo, y de él salen la reserva y la entrega de llegada por una repartición
     declarada, no por dos juicios separados.
  2. LA DEUDA DE LLEGADA YA ES LA CONDICIÓN INICIAL DE D, y además mueve el impulso simpático y la frecuencia
     (`derived.arrival_debt_drive`). Una etapa NO añade una «carga acumulada» aparte: declarar `arrival_oxygen_debt` es
     declarar la consecuencia acumulada, entera.
  3. EL EXCESO DE LACTATO DE LLEGADA NO ES DAÑO, ES UNA DESCOMPOSICIÓN. Medido: moverlo mueve `lactate` y nada más —
     ni D, ni el simpático, ni la presión—. Subirlo no enferma a nadie. Una etapa lo usa para decir qué parte del
     lactato escrito aclarará, nunca para decir «lleva más tiempo enfermo».

Y UNA CONSTATACIÓN QUE LA ETAPA NO PUEDE ARREGLAR: `reference_preload_fraction` no mueve **nada** en ninguna de las
ocho familias. La etapa lo declara porque es la referencia euvolémica que da sentido a `preload_fraction`, y se dice
que hoy no llega a ningún mecanismo. No se compensa bajando otra cosa.

LAS CUATRO ETAPAS, como testigos y no como una escala clínica:

  E0 AS_AUTHORED        exactamente lo que los casos declaran hoy. La compatibilidad histórica: una prueba comprueba
                        que la trayectoria es idéntica bit a bit a la del caso sin etapa.
  E1 EARLY_COMPENSATED  temprano: la oferta todavía alcanza, no hay deuda acumulada, el volumen ya falta.
  E2 COMPENSATING       en plena compensación: la oferta ya no alcanza, hay deuda, la reserva sigue entera.
  E3 RESERVE_SPENT      llevan horas: deuda alta y **la reserva gastada**, que es lo único que distingue esta etapa de
                        la anterior una vez fijado el producto de oferta.

E3 es la etapa que el punto 6 hace posible: sin una reserva variable, «reserva gastada» no se puede decir sin bajar
otra vez la oferta, que es la doble contabilidad que la regla 1 prohíbe.

LO QUE NO HACE. No edita `clinical_core/`. No escribe ningún estado vivo. Ninguna etapa elegida, ninguna aprobada
clínicamente, ninguna autoridad ampliada, ninguna pantalla la lee.
"""
from __future__ import annotations

import dataclasses
from types import MappingProxyType

import test_core_extraction_reserve as reserve_candidate
import test_core_prior_state_reach as audit

CANDIDATE_ID = "DISEASE_STAGE_CANDIDATE_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
WRITES_ANY_LIVE_STATE = False
CHOSEN_STAGE = None
DECISION_REFERENCE = "mandato del 2026-12-21, punto 8: el estado previo al encuentro por etapas de la enfermedad"

AS_AUTHORED = "E0_AS_AUTHORED"
EARLY_COMPENSATED = "E1_EARLY_COMPENSATED"
COMPENSATING = "E2_COMPENSATING"
RESERVE_SPENT = "E3_RESERVE_SPENT"
STAGES = (AS_AUTHORED, EARLY_COMPENSATED, COMPENSATING, RESERVE_SPENT)


class NotPartOfThisCandidate(Exception):
    """Una etapa, un caso o una declaración que este candidato no representa. Falla cerrado."""


@dataclasses.dataclass(frozen=True)
class Stage:
    """Una etapa: el estado previo al encuentro, con cada déficit en UNA coordenada.

    `supply_product` es `reserva x arrival_delivery_ratio`, que es lo único que la deuda ve. `reserve_spent_share` es
    qué parte de la reserva por encima de 1 ya se gastó: reparte el producto entre sus dos factores SIN cambiarlo, de
    modo que una reserva gastada no es un paciente con peor oferta, es el mismo paciente con menos margen.
    """

    stage_id: str
    means: str
    supply_product: float | None            # reserva x entrega de llegada; None = lo que el caso ya declara
    reserve_spent_share: float              # 0 = reserva intacta, 1 = reserva agotada hasta 1
    arrival_oxygen_debt: float | None       # índice-minutos acumulados ANTES del encuentro; None = el del caso
    preload_fraction: float | None          # posición de llenado del arribo; None = la del caso
    clearable_lactate_share: float | None   # qué parte del lactato escrito aclarará; None = la del caso

    def deficits(self) -> dict:
        """Qué déficit declara esta etapa y en qué coordenada. Es la entrada de `no_double_counting`."""
        declared = {}
        if self.supply_product is not None:
            declared["oxygen_supply_deficit"] = (
                "arrival_delivery_ratio x oxygen_extraction_reserve (EL PRODUCTO, no cada uno)")
        if self.arrival_oxygen_debt is not None:
            declared["accumulated_consequence"] = "arrival_oxygen_debt"
        if self.preload_fraction is not None:
            declared["volume_deficit"] = ("preload_fraction (contra reference_preload_fraction, que es sólo "
                                          "diagnóstica)")
        if self.clearable_lactate_share is not None:
            declared["lactate_already_present"] = "arrival_lactate_excess"
        return declared


#: Las cuatro etapas. NINGUNA elegida. Los números son testigos de una región de desarrollo: el producto de oferta se
#: mueve dentro de lo que el núcleo admite (entrega de llegada en (0, 1] y reserva >= 1) y la deuda en índice-minutos,
#: que es la unidad que el propio campo tiene.
STAGE_WITNESSES = MappingProxyType({
    AS_AUTHORED: Stage(AS_AUTHORED, "exactamente lo que el caso declara hoy: la compatibilidad histórica",
                       None, 0.0, None, None, None),
    EARLY_COMPENSATED: Stage(EARLY_COMPENSATED,
                             "temprano: la oferta todavía cubre la demanda, nada se ha acumulado, el volumen ya falta",
                             1.00, 0.0, 0.0, 0.55, 0.25),
    COMPENSATING: Stage(COMPENSATING,
                        "en plena compensación: la oferta ya no cubre la demanda y la deuda empezó a correr",
                        0.85, 0.0, 120.0, 0.35, 0.60),
    RESERVE_SPENT: Stage(RESERVE_SPENT,
                         "llevan horas: la misma oferta que E2, deuda alta y la RESERVA GASTADA, que es lo único "
                         "que las separa",
                         0.85, 0.75, 300.0, 0.30, 0.75),
})

#: La reserva intacta de la que parten las etapas: la que los dos cocientes de extracción dan en su testigo central.
#: No es un número de este módulo; viene del candidato de la decisión 6 y de sus regiones.
INTACT_RESERVE_WITNESS = MappingProxyType({"normal": "CENTER_REFERENCE", "critical": "CENTER_REFERENCE"})


def intact_reserve() -> float:
    return reserve_candidate.reserve_from_extraction_ratios(**INTACT_RESERVE_WITNESS)


def split_supply(stage: Stage, *, intact: float | None = None) -> dict:
    """Reparte el producto de oferta entre la reserva (gastada o no) y la entrega de llegada. El producto NO cambia.

    Ésta es la pieza que impide la doble contabilidad por construcción: la etapa declara UN número de oferta, y la
    parte gastada de la reserva mueve el reparto, nunca el total. Dos etapas con el mismo producto y distinta reserva
    gastada tienen, por tanto, **la misma deuda** y distinta frontera de compensación: eso es lo que se mide.
    """
    whole = intact_reserve() if intact is None else float(intact)
    if whole < 1.0:
        raise NotPartOfThisCandidate("an intact reserve below 1 is not a reserve")
    spent = float(stage.reserve_spent_share)
    if not 0.0 <= spent <= 1.0:
        raise NotPartOfThisCandidate(f"the spent share of the reserve is in [0, 1], not {spent!r}")
    effective = 1.0 + (whole - 1.0) * (1.0 - spent)
    if stage.supply_product is None:
        return {"stage_id": stage.stage_id, "supply_product": None, "intact_reserve": whole,
                "spent_share": spent, "effective_reserve": effective, "arrival_delivery_ratio": None,
                "why": "the stage keeps what the case already declares; nothing is split"}
    product = float(stage.supply_product)
    ratio = product / effective
    if not 0.0 < ratio <= 1.0:
        raise NotPartOfThisCandidate(f"the split leaves the core's domain: arrival delivery ratio {ratio!r} for a "
                                     f"supply product {product!r} and an effective reserve {effective!r}")
    return {"stage_id": stage.stage_id, "supply_product": product, "intact_reserve": whole,
            "spent_share": spent, "effective_reserve": effective, "arrival_delivery_ratio": ratio,
            "the_product_is_unchanged_by_the_split": True}


def check(stage_id: str) -> dict:
    """La etapa pasa la regla de no doble contabilidad del audit, o esto falla cerrado."""
    if stage_id not in STAGE_WITNESSES:
        raise NotPartOfThisCandidate(f"{stage_id!r} is not one of the stage witnesses: {list(STAGES)}")
    stage = STAGE_WITNESSES[stage_id]
    checked = audit.no_double_counting(stage.deficits())
    return {"stage_id": stage_id, "means": stage.means, **checked, "split": split_supply(stage),
            "chosen": CHOSEN_STAGE, "clinically_approved": CLINICALLY_APPROVED}


# -- la etapa aplicada a un caso real, sin tocar nada más ---------------------------------------------------------------

#: La etiqueta con la que una etapa declara sus campos. El núcleo sólo admite tres fuentes y ninguna dice «etapa»:
#: una etapa de desarrollo es exactamente una sonda sintética, y decirlo así es la forma honesta de declararla.
STAGE_DECLARATION_SOURCE = "synthetic_probe"

GI_CASES = ("gi_bleed_57m", "gi_bleed_72f")


def _gi(case_id: str):
    """Las anclas, el perfil y los contribuyentes del caso tal como la familia ya los construye."""
    if case_id not in GI_CASES:
        raise NotPartOfThisCandidate(f"{case_id!r} is not one of the two GI cases: {list(GI_CASES)}")
    from clinical_core import gas_exchange_architecture as go
    from clinical_core import respiratory_mechanics as mc
    anchors, base, values = go.ba.setup(case_id)
    profile = go._acid(base)
    scenario, volume = go.GI_SCENARIOS[0]
    items = go.ba.contributors(case_id, scenario, values, volume)
    return anchors, profile, (lambda a, p, minutes=120: mc.course(items, minutes, a, p)[0])


def at_stage(case_id: str, stage_id: str):
    """`(anclas, perfil)` del caso puesto en esa etapa. `AS_AUTHORED` devuelve los del caso, sin copiar nada.

    Se mueven EXACTAMENTE los campos que la etapa declara, y la reserva va al perfil porque ahí es donde el núcleo la
    tiene. Cada campo movido se marca `synthetic_probe` en `declared`, que es la única etiqueta que el núcleo admite
    para algo que no es ni un dato del caso ni una omisión aprobada de la familia (`state.DECLARED_SOURCES`): una
    etapa de desarrollo **no puede** disfrazarse de dato del caso, y el núcleo lo impide por sí solo.
    """
    anchors, profile, _ = _gi(case_id)
    if stage_id == AS_AUTHORED:
        return anchors, profile
    stage = STAGE_WITNESSES[stage_id] if stage_id in STAGE_WITNESSES else None
    if stage is None:
        raise NotPartOfThisCandidate(f"{stage_id!r} is not one of the stage witnesses: {list(STAGES)}")
    check(stage_id)
    split = split_supply(stage)
    moved, declared = {}, dict(anchors.declared)
    if split["arrival_delivery_ratio"] is not None:
        moved["arrival_delivery_ratio"] = split["arrival_delivery_ratio"]
    if stage.arrival_oxygen_debt is not None:
        moved["arrival_oxygen_debt"] = float(stage.arrival_oxygen_debt)
    if stage.preload_fraction is not None:
        moved["preload_fraction"] = float(stage.preload_fraction)
    if stage.clearable_lactate_share is not None:
        # El exceso aclarable es una PARTE del lactato que el caso ya escribió, nunca un añadido por encima de él.
        moved["arrival_lactate_excess"] = round(float(anchors.lactate) * float(stage.clearable_lactate_share), 6)
    for name in moved:
        declared[name] = STAGE_DECLARATION_SOURCE
    return (dataclasses.replace(anchors, **moved, declared=declared),
            dataclasses.replace(profile, oxygen_extraction_reserve=split["effective_reserve"]))


def course(case_id: str, stage_id: str, *, minutes: int = 120) -> dict:
    """La trayectoria del caso en esa etapa, con lo que la etapa cambia dicho con números.

    No añade física: corre el MISMO curso de la familia con el estado previo de la etapa, y lee del núcleo lo que el
    núcleo ya calcula. Lo que se reporta es el arribo, el final y la frontera de compensación.
    """
    from clinical_core import derived as dv
    anchors, profile = at_stage(case_id, stage_id)
    _, _, run = _gi(case_id)
    states = run(anchors, profile, minutes)
    rows = [dv.derive(state, anchors, profile) for state in states]
    first_critical = None
    for index, state in enumerate(states):
        delivery = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
        item = dv.oxygen_balance(delivery, float(state.aux.oxygen_demand),
                                 float(profile.oxygen_extraction_reserve))
        if first_critical is None and item.state == dv.OXYGEN_CRITICAL:
            first_critical = index
    return {"case_id": case_id, "stage_id": stage_id, "minutes": len(states) - 1,
            "arrival_delivery_ratio": round(float(anchors.arrival_delivery_ratio), 10),
            "extraction_reserve": round(float(profile.oxygen_extraction_reserve), 6),
            "supply_product": round(float(anchors.arrival_delivery_ratio)
                                    * float(profile.oxygen_extraction_reserve), 10),
            "arrival_oxygen_debt": float(anchors.arrival_oxygen_debt),
            "preload_fraction": (None if anchors.preload_fraction is None else float(anchors.preload_fraction)),
            "arrival_lactate_excess": round(float(anchors.arrival_lactate_excess), 6),
            "first_critical_minute": first_critical,
            "debt_at_arrival": round(float(states[0].D), 6), "debt_at_the_end": round(float(states[-1].D), 6),
            "map_at_the_end": round(float(rows[-1].map), 4),
            "lactate_at_arrival": round(float(rows[0].lactate), 4),
            "lactate_at_the_end": round(float(rows[-1].lactate), 4),
            "crt_at_the_end": round(float(rows[-1].crt_s), 4),
            "consciousness_at_arrival": int(rows[0].consciousness_level),
            "consciousness_at_the_end": int(rows[-1].consciousness_level),
            "chosen": CHOSEN_STAGE, "clinically_approved": CLINICALLY_APPROVED}


def spending_the_reserve_alone(case_id: str, *, stage_id: str = COMPENSATING, spent: float = 0.75,
                               minutes: int = 120) -> dict:
    """LA MEDICIÓN QUE SOSTIENE LA REGLA 1, aislada: se mueve SÓLO la parte gastada de la reserva.

    `the_spent_reserve_is_not_worse_supply` comparaba E2 con E3, y eso movía tres cosas a la vez (reserva, deuda y
    llenado): no aislaba nada. Aquí se toma UNA etapa y se le cambia únicamente `reserve_spent_share`, de modo que el
    producto de oferta, la deuda de llegada, el llenado y el lactato aclarable son los mismos.

    Si la deuda saliera distinta, el reparto estaría metiendo oferta por la puerta de atrás y «reserva gastada» no
    sería más que «peor oferta» con otro nombre. Lo que SÍ cambia es la frontera de compensación: con la reserva
    gastada la entrega crítica sube y lo que antes cubría la extracción deja de cubrirlo.
    """
    from clinical_core import derived as dv
    if stage_id not in STAGE_WITNESSES or stage_id == AS_AUTHORED:
        raise NotPartOfThisCandidate(f"{stage_id!r} has no supply product to hold: pick E1, E2 or E3")
    base = STAGE_WITNESSES[stage_id]
    rows = {}
    for share in (0.0, float(spent)):
        variant = dataclasses.replace(base, stage_id=f"{stage_id}@spent={share:g}", reserve_spent_share=share)
        split = split_supply(variant)
        anchors, profile, run = _gi(case_id)
        declared = {**dict(anchors.declared), "arrival_delivery_ratio": STAGE_DECLARATION_SOURCE,
                    "arrival_oxygen_debt": STAGE_DECLARATION_SOURCE,
                    "preload_fraction": STAGE_DECLARATION_SOURCE,
                    "arrival_lactate_excess": STAGE_DECLARATION_SOURCE}
        anchors = dataclasses.replace(
            anchors, arrival_delivery_ratio=split["arrival_delivery_ratio"],
            arrival_oxygen_debt=float(base.arrival_oxygen_debt), preload_fraction=float(base.preload_fraction),
            arrival_lactate_excess=round(float(anchors.lactate) * float(base.clearable_lactate_share), 6),
            declared=declared)
        profile = dataclasses.replace(profile, oxygen_extraction_reserve=split["effective_reserve"])
        states = run(anchors, profile, minutes)
        arrival_delivery = float(dv.effective_delivery(dv._perfusion(states[0], anchors, profile)[3], anchors))
        balance = dv.oxygen_balance(arrival_delivery, float(states[0].aux.oxygen_demand),
                                    float(profile.oxygen_extraction_reserve))
        rows[share] = {"spent_share": share, "reserve": round(split["effective_reserve"], 6),
                       "arrival_delivery_ratio": round(split["arrival_delivery_ratio"], 10),
                       "supply_product": round(split["supply_product"], 12),
                       "arrival_delivery_index": round(arrival_delivery, 10),
                       "critical_delivery": round(balance.critical_delivery, 6),
                       "arrival_balance_state": balance.state,
                       "debt": [round(float(state.D), 9) for state in states]}
    intact, worn = rows[0.0], rows[float(spent)]
    gap = max(abs(a - b) for a, b in zip(intact["debt"], worn["debt"]))
    return {"case_id": case_id, "stage_id": stage_id, "spent_share": float(spent),
            "supply_product_held": intact["supply_product"] == worn["supply_product"],
            "supply_product": intact["supply_product"],
            "reserve": {"intact": intact["reserve"], "spent": worn["reserve"]},
            "arrival_delivery_ratio": {"intact": intact["arrival_delivery_ratio"],
                                       "spent": worn["arrival_delivery_ratio"]},
            "arrival_delivery_index": {"intact": intact["arrival_delivery_index"],
                                       "spent": worn["arrival_delivery_index"]},
            "critical_delivery": {"intact": intact["critical_delivery"], "spent": worn["critical_delivery"]},
            "worst_debt_difference": gap, "the_debt_is_identical": gap <= 1e-9,
            "final_debt": {"intact": intact["debt"][-1], "spent": worn["debt"][-1]},
            "says": ("with the supply product held, spending the reserve changes NOTHING that D integrates and only "
                     "moves the critical delivery: the two are the same deficit, and declaring both would count it "
                     "twice")}


def at_stage_anywhere(family: str, stage_id: str, *, table: dict | None = None):
    """La etapa aplicada a CUALQUIERA de las ocho familias, con sólo las coordenadas que ese caso puede llevar.

    POR QUÉ ES DISTINTA DE `at_stage`. Las etapas se diseñaron sobre la hemorragia, que es la única familia que
    declara `preload_fraction`. Aplicarlas tal cual a la embolia o al opioide sería declararles un déficit de volumen
    que su caso no tiene. Aquí se aplica sólo lo que cada caso puede llevar: el producto de oferta y la deuda de
    llegada siempre —los dos campos existen en todas—, el lactato aclarable como fracción del lactato escrito, y el
    llenado **únicamente** donde el caso ya lo declara. Lo que no se puede declarar, no se declara: no se sustituye
    por otro campo.
    """
    import test_core_prior_state_reach as reach
    table = reach.families() if table is None else table
    if family not in table:
        raise NotPartOfThisCandidate(f"{family!r} is not one of the committed families: {sorted(table)}")
    run, anchors, profile = table[family]
    if stage_id == AS_AUTHORED:
        return run, anchors, profile, ()
    if stage_id not in STAGE_WITNESSES:
        raise NotPartOfThisCandidate(f"{stage_id!r} is not one of the stage witnesses: {list(STAGES)}")
    stage = STAGE_WITNESSES[stage_id]
    check(stage_id)
    split = split_supply(stage)
    moved = {"arrival_delivery_ratio": split["arrival_delivery_ratio"],
             "arrival_oxygen_debt": float(stage.arrival_oxygen_debt),
             "arrival_lactate_excess": round(float(anchors.lactate) * float(stage.clearable_lactate_share), 6)}
    skipped = ()
    if anchors.preload_fraction is None:
        skipped = ("preload_fraction: the case leaves it unset and the stage does not invent it",)
    else:
        moved["preload_fraction"] = float(stage.preload_fraction)
    declared = {**dict(anchors.declared), **{name: STAGE_DECLARATION_SOURCE for name in moved}}
    return (run, dataclasses.replace(anchors, **moved, declared=declared),
            dataclasses.replace(profile, oxygen_extraction_reserve=split["effective_reserve"]), skipped)


def across_families(stage_id: str, *, table: dict | None = None) -> dict:
    """La etapa en las OCHO familias, para no generalizar la hemorragia al simulador entero.

    Lo que se reporta por familia es la deuda al arribo y al final, el lactato y la PAM del final, y qué coordenadas
    de la etapa **no** se pudieron declarar en ese caso.

    UNA LIMITACIÓN QUE HAY QUE LEER CON LA TABLA. El producto de oferta de las cuatro etapas está en la escala de la
    hemorragia, cuyo producto escrito es 0,85. Cuatro familias —asma, edema y los dos opioides— llegan con producto
    **2,5**, así que incluso E1, la etapa «temprana», les BAJA la oferta y les produce un déficit que su caso escrito
    no tiene. Eso no es un paciente temprano: es otro paciente. La tabla sirve para ver que las etapas separan a las
    ocho familias en la coordenada de deuda, no para decir que E1 es «temprano» en todas. Una escala de oferta por
    familia es una decisión clínica y no está tomada.
    """
    from clinical_core import derived as dv
    import test_core_prior_state_reach as reach
    table = reach.families() if table is None else table
    out = {}
    for family in sorted(table):
        run, anchors, profile, skipped = at_stage_anywhere(family, stage_id, table=table)
        states = run(anchors, profile)
        rows = [dv.derive(state, anchors, profile) for state in states]
        out[family] = {"arrival_delivery_ratio": round(float(anchors.arrival_delivery_ratio), 10),
                       "extraction_reserve": round(float(profile.oxygen_extraction_reserve), 6),
                       "supply_product": round(float(anchors.arrival_delivery_ratio)
                                               * float(profile.oxygen_extraction_reserve), 10),
                       "debt_at_arrival": round(float(states[0].D), 6),
                       "debt_at_the_end": round(float(states[-1].D), 6),
                       "lactate_at_the_end": round(float(rows[-1].lactate), 4),
                       "map_at_the_end": round(float(rows[-1].map), 4),
                       "consciousness_at_the_end": int(rows[-1].consciousness_level),
                       "coordinates_this_case_cannot_carry": list(skipped)}
    return {"stage_id": stage_id, "families": out, "chosen": CHOSEN_STAGE,
            "clinically_approved": CLINICALLY_APPROVED}


def preload_is_the_only_differentiator(*, minutes: int = 120) -> dict:
    """UN HALLAZGO QUE LA ETAPA DESTAPA, y que hay que decir: la entrega relativa BORRA al paciente.

    `delivery_rel` es un cociente contra el arribo, así que la hemoglobina y la saturación se cancelan: los dos casos
    de hemorragia llegan con Hb 6,7 y 6,4 y SpO2 97 y 96, y esas diferencias **no alcanzan** la coordenada de entrega.
    Lo único del estado previo que separa sus trayectorias de entrega es `preload_fraction` (0,35 contra 0,45), porque
    la posición sobre la curva de precarga decide cómo responde el gasto a la misma pérdida de volumen.

    Consecuencia para las etapas: una etapa que fija `preload_fraction` en un número absoluto hace que los dos
    pacientes dejen de distinguirse en la entrega. No es un defecto de la etapa; es la normalización al arribo, y es
    la misma que FD-A5-04 encontró. Aquí se mide sobre el SEGUNDO caso, que FD-A5-04 no recorrió.
    """
    from clinical_core import derived as dv
    out = {}
    for stage_id in (AS_AUTHORED, COMPENSATING):
        series = {}
        for case_id in GI_CASES:
            anchors, profile = at_stage(case_id, stage_id)
            _, _, run = _gi(case_id)
            states = run(anchors, profile, minutes)
            series[case_id] = [round(float(dv.delivery_rel_of(state, anchors, profile)), 9) for state in states]
        gap = max(abs(a - b) for a, b in zip(series[GI_CASES[0]], series[GI_CASES[1]]))
        out[stage_id] = {"worst_delivery_difference": gap, "identical": gap <= 1e-9,
                         "preload_fraction": {case: (None if at_stage(case, stage_id)[0].preload_fraction is None
                                                     else float(at_stage(case, stage_id)[0].preload_fraction))
                                              for case in GI_CASES},
                         "final_delivery": {case: series[case][-1] for case in GI_CASES}}
    return {"stages": out,
            "haemoglobin": {case: float(_gi(case)[0].hb) for case in GI_CASES},
            "arrival_saturation": {case: float(_gi(case)[0].spo2) for case in GI_CASES},
            "says": ("with the authored preloads the two patients differ; with the same preload their delivery "
                     "trajectories are identical to the last digit, haemoglobin and saturation notwithstanding: the "
                     "arrival-relative ratio cancels them")}


def statement() -> dict:
    return {"candidate": CANDIDATE_ID, "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "writes_any_live_state": WRITES_ANY_LIVE_STATE, "decision_reference": DECISION_REFERENCE,
            "stages": list(STAGES), "chosen": CHOSEN_STAGE,
            "means": {name: row.means for name, row in STAGE_WITNESSES.items()},
            "deficits_per_stage": {name: row.deficits() for name, row in STAGE_WITNESSES.items()},
            "intact_reserve_witness": dict(INTACT_RESERVE_WITNESS),
            "rules_it_ties": ("the supply product is ONE coordinate; the arrival debt IS the initial D and the "
                              "sympathetic drive; the clearable lactate is a decomposition and not damage; and "
                              "reference_preload_fraction reaches no mechanism today and is not compensated for"),
            "cases": list(GI_CASES)}
