"""C-D3: la saturación arterial, el contenido de oxígeno y la entrega tisular, mantenidos DISTINTOS y medidos.

Herramienta, no archivo de pruebas: alcanza el núcleo común. Sus aserciones viven en
``test_phase5_gi_oxygen_cascade.py``. Lleva prefijo ``test_`` por la razón que lo llevan
``test_gi_arrival_severity_survey.py`` y ``test_gi_integral_regeneration.py``: un módulo que alcanza el núcleo queda
fuera de todo grafo de alcanzabilidad de tiempo de ejecución por ser código de prueba, no por una exención.

LO QUE LA DECISIÓN DOCENTE AUTORIZÓ, literal: «mantener diferenciadas la saturación arterial, el contenido de
oxígeno y la entrega tisular. **No modificar artificialmente la SpO₂** para representar anemia o hipoperfusión
aisladas».

LAS TRES CANTIDADES SON TRES, y el núcleo ya las tiene separadas. No hay que construir ninguna física: hay que
**leerlas por separado**, que es justo lo que ninguna pantalla ni ningún registro hacía.

    saturación arterial   SaO₂, del intercambio gaseoso (agua pulmonar y fracción inspirada)
    contenido arterial    (Hb / Hb_llegada) x (SaO₂ / SaO₂_llegada): la capacidad de transporte, relativa
    entrega tisular       flujo x contenido, por la razón de entrega de llegada (``effective_delivery``)

Medido sobre el curso sin tratar del varón de 57 años, a los 120 minutos de hemorragia **no controlada**: la
saturación no se mueve (97,0 % en los 121 minutos), el contenido cae **1,4 %** y la entrega cae **33,9 %**. Las tres
dicen cosas distintas sobre el mismo minuto, y la que el residente ve en el monitor es la única que no se mueve.

LA CADENA DEL AGOTAMIENTO, que el mandato pide distinguir en cinco cantidades y el núcleo también tiene separadas:
demanda metabólica (``oxygen_demand``), entrega (``effective_delivery``), extracción que el minuto **requiere**
(``OxygenBalance.required_extraction``), reserva de extracción **disponible** (``oxygen_extraction_reserve``) y
**agotamiento** (``effective_oxygen_deficit``, lo que queda sin cubrir una vez agotada la extracción). Este módulo
las lee; no elige ninguna. La reserva de la familia de hemorragia digestiva **hereda el neutro 1,0**, de modo que el
estado `COMPENSATED` no existe en ella y el paciente está `CRITICAL` desde el minuto 0: declararla es `F-2`, que es
otra línea de trabajo y aquí sólo se mide y se nombra.

EL HALLAZGO QUE NO SE BUSCABA, y está en el mismo canal. El lactato y la carga ácida metabólica son dos
representaciones del mismo agotamiento y **se mueven en direcciones opuestas en el paciente reanimado**: la carga
ácida se produce desde el déficit del minuto (un **flujo**) y el lactato desde la deuda acumulada D (un **stock**).
Con la reanimación el déficit llega a cero en el minuto 15 y la carga ácida se aclara −62 % a las dos horas,
mientras el lactato sube **+69,6 %** porque D sigue valiendo 51. Caminar la banda declarada de la constante de
aclaramiento del lactato (45 / 120 / 240 min, ``clinical_core.calibration``) **no lo resuelve**: ninguna posición
cumple a la vez el descenso publicado del tratado y el ascenso publicado del no tratado. Lo que lo resolvería es el
**término de producción**, y eso es una enmienda del núcleo: aquí se mide la alternativa y no se adopta.

LO QUE NO ES. Ni calibración clínica, ni parámetro aprobado, ni autoridad. No escribe ninguna observable —no declara
ningún contribuidor— y **nunca toca la SpO₂**. Nada registrado lo lee y el residente no ve ningún cambio.
"""
from __future__ import annotations

import dataclasses
from types import MappingProxyType
from typing import Any, Mapping

import test_gi_arrival_severity_survey as survey
import test_gi_consciousness_response as joint
import test_gi_integral_regeneration as regen

STUDY_ID = "GI_OXYGEN_CASCADE_SEPARATION_V1"
LAYER_VERSION = "C-D3-OXYGEN-CASCADE-1"
CLINICALLY_APPROVED = False
READ_BY_ANY_REGISTERED_ADAPTER = False
#: La garantía central de C-D3, en una constante que una prueba lee: este módulo no escribe la saturación.
WRITES_SPO2 = False
DECISION_REFERENCE = "mandato del 2026-12-22, C-D3"

CASES = ("gi_bleed_57m", "gi_bleed_72f")
#: Los cursos que bastan para separar las tres cantidades: uno que no toca nada, uno que da volumen sin transporte,
#: uno que da transporte, uno que da tono y uno que da los tres. Son las clases que la regeneración ya declara.
COURSES = ("untreated", "crystalloid", "transfusion", "vasopressor", "combined")
MINUTES = (0, 15, 30, 60, 90, 120)
HORIZON_MIN = survey.HORIZON_MIN

#: Las posiciones que `clinical_core.calibration` declara para la constante de aclaramiento del lactato, con su
#: propia justificación publicada («half-lives of roughly 0.5-3 h under resuscitation»). El perfil comprometido de
#: la familia corre en el extremo ALTO.
LACTATE_TAU_BAND = (45.0, 120.0, 240.0)
#: Los dos anclajes publicados contra los que se lee la dirección del lactato. No se calibra contra ellos: se dice
#: cuál cumple cada posición de la banda.
PUBLISHED_LACTATE_ANCHORS = MappingProxyType({
    "treated_falls_in_one_hour": MappingProxyType({
        "says": "los umbrales clínicos de reanimación son caídas de ~10 % en 1 h o 10-20 % en 2 h",
        "requires": "lactato a los 60 min por debajo del de llegada en el curso reanimado"}),
    "untreated_keeps_rising": MappingProxyType({
        "says": "en shock hemorrágico clase III-IV sostenido el lactato llega a 4-10 mmol/L y sigue subiendo",
        "requires": "lactato a los 60 min por encima del de llegada en el curso sin tratar"}),
})
#: La alternativa que C-D3 **rechaza** por mandato, cuantificada en vez de sólo nombrada.
REJECTED = MappingProxyType({
    "spo2_tracks_the_content": (
        "hacer que la SpO₂ siga al contenido arterial: introduciría una hipoxemia que el paciente no tiene y "
        "borraría la enseñanza de que una saturación normal no excluye hipoxia tisular en anemia grave"),
    "spo2_tracks_the_delivery": (
        "hacer que la SpO₂ siga a la entrega: la saturación describe la hemoglobina ocupada, no el flujo; sería un "
        "error clínico y además taparía el único canal que en esta familia dice la verdad"),
})


class NotPartOfThisStudy(Exception):
    """Un caso o un curso que este estudio no corre. Falla cerrado; nunca sustituye uno por otro."""


def _check(case_id: str, course_name: str) -> None:
    if case_id not in CASES:
        raise NotPartOfThisStudy(f"{case_id!r} is not one of the two haemorrhage cases of this study")
    if course_name not in COURSES:
        raise NotPartOfThisStudy(f"{course_name!r} is not one of the courses this study runs")


def anchors_for(case_id: str):
    """La llegada conjunta ya resuelta: severidad, déficit de volumen, reserva cronotrópica e insumos respiratorios.

    Se toma de ``test_gi_consciousness_response``, que es donde esa llegada se arma hoy: este módulo no vuelve a
    declarar ninguna coordenada fisiológica, porque declararla dos veces sería tener dos llegadas.
    """
    if case_id not in CASES:
        raise NotPartOfThisStudy(f"{case_id!r} is not one of the two haemorrhage cases of this study")
    return joint.anchors_for(case_id)


def profile(**changes: Any):
    """El perfil conjunto (vía ácido-base, consciencia y lector de tono), con lo que se le cambie encima."""
    made = joint.profile()
    return dataclasses.replace(made, **changes) if changes else made


def _run(case_id: str, course_name: str, **profile_changes: Any):
    _check(case_id, course_name)
    core, _, _, _ = survey._core()
    return core.run(anchors_for(case_id), regen.course(case_id, course_name), HORIZON_MIN, profile(**profile_changes))


def cascade(case_id: str, course_name: str) -> list:
    """Las tres cantidades y la cadena del agotamiento, minuto a minuto, leídas del propio núcleo.

    Ninguna se calcula aquí salvo el **contenido relativo**, que es el producto que `relative_delivery` ya forma y
    que nadie había leído por separado: (Hb / Hb_llegada) x (SaO₂ / SaO₂_llegada). Separarlo del flujo es
    exactamente lo que C-D3 pide.
    """
    from clinical_core.derived import effective_delivery, oxygen_balance
    trajectory = _run(case_id, course_name)
    anchors, body = anchors_for(case_id), profile()
    rows = {int(row.minute): row for row in trajectory.derived()}
    out = []
    for minute in MINUTES:
        row, state = rows.get(minute), trajectory.states[minute]
        if row is None:
            continue
        delivery = effective_delivery(float(row.delivery_rel), anchors)
        demand = float(state.aux.oxygen_demand)
        balance = oxygen_balance(delivery, demand, body.oxygen_extraction_reserve)
        out.append({
            "minute": minute,
            # -- las tres cantidades de C-D3, separadas
            "sao2_pct": round(float(row.spo2), 2),
            "content_rel": round((float(state.hb) / anchors.hb) * (float(row.spo2) / anchors.spo2), 4),
            "flow_rel": round(float(row.output_rel), 4),
            "delivery_index": round(delivery, 4),
            # -- la cadena del agotamiento, en las cinco cantidades que el mandato nombra
            "demand_index": round(demand, 4),
            "supply_ratio": round(float(balance.supply_ratio), 4),
            "required_extraction": round(float(balance.required_extraction), 4),
            "extraction_reserve_available": round(float(body.oxygen_extraction_reserve), 4),
            "critical_delivery": round(float(balance.critical_delivery), 4),
            "exhaustion": round(float(balance.effective_deficit), 4),
            "availability_state": balance.state,
            # -- los dos canales del mismo agotamiento, para poder contrastarlos
            "debt": round(float(state.D), 2),
            "acid_burden": round(float(state.aux.metabolic_acid_burden), 3),
            "lactate": round(float(row.lactate), 3),
            "lung_water": round(float(state.W), 6),
            "hb": round(float(state.hb), 3),
        })
    return out


def _pct(first: float, last: float) -> float:
    return round(100.0 * (last - first) / first, 2) if first else 0.0


def separation(case_id: str, course_name: str) -> dict:
    """Cuánto se separan las tres cantidades sobre el mismo paciente y el mismo reloj.

    La pregunta que C-D3 contesta no es «¿se mueven?» sino «¿dicen lo mismo?». Por eso se reporta el cambio de cada
    una y **de qué parte del cambio de la entrega responde cada factor**: con la pérdida de sangre casi invisible en
    la hemoglobina (C-D7), el contenido explica una fracción pequeña y el flujo casi todo.
    """
    rows = cascade(case_id, course_name)
    first, last = rows[0], rows[-1]
    content, flow = _pct(first["content_rel"], last["content_rel"]), _pct(first["flow_rel"], last["flow_rel"])
    delivery = _pct(first["delivery_index"], last["delivery_index"])
    total = abs(content) + abs(flow)
    return {
        "case_id": case_id, "course": course_name, "horizon_min": last["minute"],
        "saturation_change_pct": _pct(first["sao2_pct"], last["sao2_pct"]),
        "content_change_pct": content, "flow_change_pct": flow, "delivery_change_pct": delivery,
        "share_of_the_delivery_change": {
            "from_the_content": round(abs(content) / total, 4) if total else None,
            "from_the_flow": round(abs(flow) / total, 4) if total else None},
        "the_three_disagree": len({round(_pct(first["sao2_pct"], last["sao2_pct"]), 1),
                                   round(content, 1), round(delivery, 1)}) == 3,
        "availability_state_at_arrival": first["availability_state"],
        "availability_state_at_the_horizon": last["availability_state"],
    }


def the_saturation_is_never_written(case_id: str) -> dict:
    """El control negativo de C-D3: la saturación no se toca, y se comprueba por tres vías distintas.

    (1) este módulo no declara ningún contribuidor, así que no tiene por dónde escribirla;
    (2) la SpO₂ es exactamente la de llegada en **todos** los minutos de **todos** los cursos;
    (3) el único canal que podría moverla —el agua pulmonar W— vale cero en esta familia, y se lee, no se supone.

    Y se cuantifica el error que se evitó: qué habría mostrado el monitor si la saturación hubiera seguido al
    contenido, que es la modificación artificial que el mandato prohíbe.
    """
    anchors = anchors_for(case_id)
    per_course, bent = {}, {}
    for course_name in COURSES:
        rows = cascade(case_id, course_name)
        values = sorted({row["sao2_pct"] for row in rows})
        water = sorted({row["lung_water"] for row in rows})
        per_course[course_name] = {
            "distinct_saturation_values": values,
            "equals_the_arrival_saturation": values == [round(float(anchors.spo2), 2)],
            "distinct_lung_water_values": water,
            "lung_water_is_zero_everywhere": water == [0.0]}
        worst = min(rows, key=lambda row: row["content_rel"])
        bent[course_name] = {
            "minute": worst["minute"], "content_rel": worst["content_rel"],
            "saturation_the_monitor_shows": worst["sao2_pct"],
            "saturation_a_bent_channel_would_show": round(float(anchors.spo2) * worst["content_rel"], 2)}
    return {"case_id": case_id, "writes_spo2": WRITES_SPO2,
            "declares_no_contributor": not any(isinstance(value, type) for value in globals().values()),
            "per_course": per_course,
            "what_bending_it_would_have_shown": bent,
            "rejected": dict(REJECTED)}


def extraction_chain(case_id: str) -> dict:
    """Las cinco cantidades del agotamiento, dichas por separado, y qué queda inerte por no declarar la reserva.

    No elige la reserva: `F-2` es otra línea. Lo que hace es medir la consecuencia de que la familia herede el
    neutro 1,0 — que el estado intermedio `COMPENSATED` **no existe** y el paciente entra `CRITICAL` en el minuto 0
    con una razón de suministro de 0,85 — para que esa consecuencia no se descubra dentro de otra decisión.
    """
    body = profile()
    states, ratios = {}, {}
    for course_name in COURSES:
        rows = cascade(case_id, course_name)
        states[course_name] = sorted({row["availability_state"] for row in rows})
        ratios[course_name] = {"arrival": rows[0]["supply_ratio"], "at_the_horizon": rows[-1]["supply_ratio"],
                               "lowest": min(row["supply_ratio"] for row in rows)}
    return {
        "case_id": case_id,
        "the_five_quantities": ("demand_index", "delivery_index", "required_extraction",
                                "extraction_reserve_available", "exhaustion"),
        "extraction_reserve_available": float(body.oxygen_extraction_reserve),
        "reserve_is_the_neutral_value": float(body.oxygen_extraction_reserve) == 1.0,
        "compensated_state_is_reachable": any("COMPENSATED" in value for value in states.values()),
        "availability_states_seen": states, "supply_ratio": ratios,
        "whose_decision_the_reserve_is": ("F-2 in docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md: declaring the GI "
                                          "profile's extraction reserve is a family-profile decision of another "
                                          "line of work, measured here and never chosen here"),
    }


# -- El hallazgo del canal: flujo contra stock -------------------------------------------------------------------

def two_channels_of_one_exhaustion(case_id: str) -> dict:
    """La carga ácida y el lactato, los dos leídos del mismo agotamiento, contrastados minuto a minuto.

    La carga ácida se produce desde el **déficit del minuto** y se aclara de primer orden; el lactato se produce
    desde la **deuda acumulada** D. En un paciente reanimado el déficit llega a cero y la deuda no, así que los dos
    canales del mismo fenómeno se separan. Esto lo mide; no lo arregla.
    """
    out = {}
    for course_name in ("untreated", "combined"):
        rows = cascade(case_id, course_name)
        first, last = rows[0], rows[-1]
        zero_at = next((row["minute"] for row in rows if row["exhaustion"] == 0.0), None)
        out[course_name] = {
            "exhaustion_reaches_zero_at_minute": zero_at,
            "acid_burden": {"arrival": first["acid_burden"], "at_the_horizon": last["acid_burden"],
                            "change_pct": _pct(first["acid_burden"], last["acid_burden"])},
            "lactate": {"arrival": first["lactate"], "at_the_horizon": last["lactate"],
                        "change_pct": _pct(first["lactate"], last["lactate"])},
            "they_move_in_opposite_directions": (
                (last["acid_burden"] - first["acid_burden"]) * (last["lactate"] - first["lactate"]) < 0.0),
            "debt_at_the_horizon": last["debt"]}
    body = profile()
    return {"case_id": case_id, "courses": out,
            "why": {"acid_burden_reads": "the effective oxygen deficit OF THE MINUTE (a flow)",
                    "lactate_reads": "the accumulated oxygen debt D (a stock)",
                    "acid_gain": float(body.deficit_to_acid_gain), "acid_tau_min": float(body.acid_clearance_tau_min),
                    "lactate_gain": float(body.debt_to_lactate_gain),
                    "lactate_tau_min": float(body.lactate_clearance_tau_min)}}


def lactate_band_walk(case_id: str) -> dict:
    """Las tres posiciones declaradas de la constante de aclaramiento del lactato, contra los dos anclajes publicados.

    Caminar una banda declarada no es calibrar: es decir qué consigue cada extremo. El resultado es que **ninguna
    posición cumple los dos anclajes**, que es lo que convierte esto en un problema de mecanismo y no de constante.
    """
    rows = []
    for tau in LACTATE_TAU_BAND:
        entry: dict = {"lactate_clearance_tau_min": tau, "courses": {}}
        for course_name in ("untreated", "combined"):
            trajectory = _run(case_id, course_name, lactate_clearance_tau_min=tau)
            series = {int(row.minute): float(row.lactate) for row in trajectory.derived()}
            entry["courses"][course_name] = {
                "arrival": round(series[0], 3), "at_60": round(series[60], 3), "at_120": round(series[120], 3),
                "change_at_60_pct": _pct(series[0], series[60]), "change_at_120_pct": _pct(series[0], series[120])}
        treated, untreated = entry["courses"]["combined"], entry["courses"]["untreated"]
        entry["meets"] = {
            "treated_falls_in_one_hour": treated["change_at_60_pct"] < 0.0,
            "untreated_keeps_rising": untreated["change_at_60_pct"] > 0.0}
        entry["meets_both"] = all(entry["meets"].values())
        rows.append(entry)
    return {"case_id": case_id, "band": list(LACTATE_TAU_BAND),
            "committed_position": float(profile().lactate_clearance_tau_min),
            "published_anchors": {name: dict(row) for name, row in PUBLISHED_LACTATE_ANCHORS.items()},
            "positions": rows,
            "any_position_meets_both": any(row["meets_both"] for row in rows),
            "says": ("the direction of the treated lactate is not a clearance-constant question: no declared "
                     "position of the band satisfies both published anchors at once")}


def flow_driven_alternative(case_id: str) -> dict:
    """La alternativa MEDIDA y NO adoptada: el lactato producido desde el déficit del minuto, no desde la deuda.

    Se post-procesa la serie de déficit que el propio núcleo produjo, con la **misma forma de recurrencia** que el
    núcleo usa para la carga ácida (``acid_burden_after_minute``) y para el lactato (``lactate_after_minute``):

        X' = X + k_f x déficit(minuto) - X / tau_L

    y con la única ganancia que no hay que inventar: la que deja el exceso de llegada en equilibrio con el déficit
    de llegada, ``k_f = exceso_llegada / (tau_L x déficit_llegada)``. Así el minuto 0 no cambia por construcción, y
    lo único que se mide es la **dirección** que el cambio de término produce.

    Esto NO se adopta: ``lactate_after_minute`` vive en ``clinical_core/derived.py`` y cambiarlo es una enmienda del
    núcleo con su certificación integral. Aquí se mide para que la decisión se tome sobre una cifra.
    """
    from clinical_core.derived import effective_delivery, lactate_baseline, oxygen_balance
    anchors, body = anchors_for(case_id), profile()
    tau = float(body.lactate_clearance_tau_min)
    baseline = lactate_baseline(anchors)
    out = {}
    for course_name in ("untreated", "combined"):
        trajectory = _run(case_id, course_name)
        deficits = []
        for minute in range(0, HORIZON_MIN + 1):
            state = trajectory.states[minute]
            row = next(item for item in trajectory.derived() if int(item.minute) == minute)
            delivery = effective_delivery(float(row.delivery_rel), anchors)
            deficits.append(float(oxygen_balance(delivery, float(state.aux.oxygen_demand),
                                                 body.oxygen_extraction_reserve).effective_deficit))
        arrival_excess = float(anchors.arrival_lactate_excess)
        gain = arrival_excess / (tau * deficits[0]) if deficits[0] > 0.0 else 0.0
        excess, series = arrival_excess, [arrival_excess]
        for minute in range(0, HORIZON_MIN):
            excess = excess + gain * deficits[minute] - excess / tau
            series.append(excess)
        values = [round(baseline + item, 3) for item in series]
        out[course_name] = {"arrival": values[0], "at_60": values[60], "at_120": values[120],
                            "change_at_60_pct": _pct(values[0], values[60]),
                            "change_at_120_pct": _pct(values[0], values[120]),
                            "production_gain_k_f": round(gain, 6)}
    treated, untreated = out["combined"], out["untreated"]
    return {"case_id": case_id, "alternative": "lactate production from the minute's effective deficit (a flow)",
            "adopted": False, "would_be": "an amendment of clinical_core/derived.py::lactate_after_minute",
            "tau_used_min": tau, "courses": out,
            "meets": {"treated_falls_in_one_hour": treated["change_at_60_pct"] < 0.0,
                      "untreated_keeps_rising": untreated["change_at_60_pct"] > 0.0},
            "meets_both": treated["change_at_60_pct"] < 0.0 and untreated["change_at_60_pct"] > 0.0,
            "how_it_was_computed": ("the core's own per-minute effective deficit, post-processed with the core's own "
                                    "recurrence shape and the only gain that leaves minute 0 unchanged")}


def findings() -> dict:
    """Lo que el estudio midió, en los términos de C-D3 y de la cadena del agotamiento. Sin recomendación de valor."""
    return {
        "study": STUDY_ID, "layer_version": LAYER_VERSION, "clinically_approved": CLINICALLY_APPROVED,
        "read_by_any_registered_adapter": READ_BY_ANY_REGISTERED_ADAPTER, "writes_spo2": WRITES_SPO2,
        "decision_reference": DECISION_REFERENCE,
        "cascade": {case: {course: cascade(case, course) for course in COURSES} for case in CASES},
        "separation": {case: {course: separation(case, course) for course in COURSES} for case in CASES},
        "saturation_is_never_written": {case: the_saturation_is_never_written(case) for case in CASES},
        "extraction_chain": {case: extraction_chain(case) for case in CASES},
        "two_channels_of_one_exhaustion": {case: two_channels_of_one_exhaustion(case) for case in CASES},
        "lactate_band_walk": {case: lactate_band_walk(case) for case in CASES},
        "flow_driven_alternative": {case: flow_driven_alternative(case) for case in CASES},
        "not_claimed": ("no clinical calibration, no approved parameter, no authority, no contributor, no writer of "
                        "the saturation and no resident-visible change"),
    }


def main(argv=None) -> int:                                             # pragma: no cover - the tool's entry point
    import json
    print(json.dumps(findings(), indent=1, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":                                              # pragma: no cover
    raise SystemExit(main())
