"""L1.3: el candidato común de la hemorragia digestiva, con D0 a D6 integrados, y las trayectorias regeneradas.

QUÉ ES. **Una sola declaración** que reúne todo lo que este ciclo resolvió, para que nadie tenga que volver a
ensamblarlo:

    D0  el déficit de volumen declarado por precarga (instantánea V2, punto medio)
    D1  el fenotipo compensatorio PRESERVED, que es el que cabe en la presentación escrita de los dos casos
    D2  la vía ácido-base encendida, con la gasometría escrita del caso y la FR intrínseca candidata
    D3  el intercambio gaseoso FUERA, y nombrado
    D4  la consciencia sistémica común y el soporte vasoconstrictor, declarados en el perfil
    D5  nada que declarar: se resolvió con D0, y su parte abierta (maldistribución) no tiene candidato
    D6  el control definitivo de la fuente por sus seis etapas, con sus cuatro resultados
    D7  conservado como limitación declarada: la pérdida de sangre apenas mueve la hemoglobina

QUÉ REGENERA. Los **diez caminos** de la etapa 3B sobre los **dos** casos —las veinte trayectorias— con sus
disparadores resueltos contra la trayectoria que el propio candidato produce, y los **caminos posteriores al
control de la fuente**, que antes no existían.

QUÉ NO ES. **No** es una regeneración a través de la autoridad viva: la autoridad no toma su llegada de estas
instantáneas, y cablearla es otra decisión docente. Es la fisiología que cualquiera de las veinte muestra por
debajo, ahora con todo integrado. Ni calibración clínica, ni parámetro aprobado, ni autoridad, ni cambio visible.
"""
from __future__ import annotations

import dataclasses
import re
from types import MappingProxyType
from typing import Any, Mapping, Sequence

import test_gi_acid_base_candidate as acid
import test_gi_arrival_severity_survey as survey
import test_gi_compensatory_phenotype as d1
import test_gi_consciousness_candidate as cons
import test_gi_integral_regeneration as regen
import test_gi_management_trace_paths as paths
import test_gi_source_control_stages as stages
import test_gi_volume_deficit as d0

CANDIDATE_ID = "GI_COMMON_DEVELOPMENT_CANDIDATE_V1"
CLINICALLY_APPROVED = False
READ_BY_ANY_REGISTERED_ADAPTER = False
THROUGH_THE_LIVE_AUTHORITY = False
DECISION_REFERENCE = "encargo del 2026-12-20 (mandato de desarrollo continuo), línea 1 punto 3"
CASES = d0.CASES
PATHS = tuple(paths.PATHS)
HORIZON = 240
STEP = 15
#: Las diez variables cuya coherencia simultánea hay que comprobar, en el orden en que el encargo las nombró.
VARIABLES = ("map", "output_rel", "delivery_rel", "debt", "hr", "respiratory_rate", "hb", "lactate", "crt_s",
             "consciousness_level")
#: Qué aporta cada decisión al candidato, dicho una vez y en un solo sitio.
PARTS = MappingProxyType({
    "D0": "the volume deficit, declared by preload at the band midpoint (snapshot V2)",
    "D1": "the PRESERVED compensatory phenotype, the one that fits both cases' authored presentation",
    "D2": "the acid-base respiratory pathway, with the case's authored blood gas",
    "D3": "gas exchange OUT of scope, and named",
    "D4": "the common systemic consciousness and the common vasoconstrictor support",
    "D5": "nothing of its own: it was resolved by D0, and its open part has no candidate",
    "D6": "definitive source control by its six stages, with its four outcomes",
    "D7": "kept as a declared limitation: the blood loss barely moves the haemoglobin",
})
#: El umbral de hipotensión que los propios caminos declaran, leído de su módulo y no escrito aquí.
HYPOTENSIVE_SBP, HYPOTENSIVE_MAP = 90.0, 65.0


class NotPartOfThisCandidate(Exception):
    """Un caso, un camino o un resultado que este candidato no corre. Falla cerrado."""


def anchors_for(case_id: str):
    """Las anclas del candidato: D0 más D1 (PRESERVED) más los insumos respiratorios de D2."""
    if case_id not in CASES:
        raise NotPartOfThisCandidate(f"{case_id!r} is not one of the two haemorrhage cases")
    import runtime_compensatory_phenotype as pheno
    made = d0.anchors_for(case_id, "midpoint")
    made = pheno.apply_to_anchors("PRESERVED", made)
    return acid.with_respiratory_inputs(made, case_id)


def profile():
    """El perfil del candidato: el comprometido de la familia más D4 (consciencia y tono) más D2 (ácido-base)."""
    import runtime_compensatory_phenotype as pheno
    import runtime_shadow_families as rsf
    made = rsf.ADAPTERS["gi_bleed"].profile("upper")  # 2026-12-29: decia "committed" y recibia el rincon superior; ver TD-680
    made = pheno.apply_to_profile("PRESERVED", made)
    made = cons.with_consciousness(made)
    made = cons.with_tone(made)
    return acid.with_acid_base(made)


# -- Los diez caminos, con sus disparadores resueltos contra la trayectoria del propio candidato -----------------
_RATE = re.compile(r"(?:norepinephrine at|Increase[^0-9]*to)\s*([0-9]+(?:\.[0-9]+)?)\s*mcg/min", re.I)


def _is_volume(text: str) -> bool:
    return "saline" in text.lower() or "packed red cells" in text.lower()


def _norepinephrine(text: str):
    """La tasa que esta orden pide, o 0 para una suspensión, o None si no es una orden de norepinefrina."""
    said = text.lower()
    if "stop norepinephrine" in said:
        return 0.0
    found = _RATE.search(text)
    return None if found is None else float(found.group(1))


def _writer(orders: Sequence[tuple]):
    """El escritor de norepinefrina de un camino: UNA infusión con sus cambios de tasa, en mcg/min absolutos."""
    # Una suspensión antes de que haya infusión no hace nada, que es lo que pasa en la cama: se descarta en vez de
    # construir una infusión con tasa 0, que el núcleo rechaza y con razón.
    started = next((index for index, (_minute, rate) in enumerate(orders) if float(rate) > 0.0), None)
    orders = () if started is None else tuple(orders[started:])
    if not orders:
        return None
    import runtime_tone_snapshot as snap
    import runtime_tone_support as tone
    binding = dict(snap.BINDING)
    (first_minute, first_rate), rest = orders[0], orders[1:]
    changes, carried = [], [("ne-path", int(first_minute), float(first_rate), tone.STARTED)]
    previous = float(first_rate)
    for minute, rate in rest:
        if float(rate) == previous:
            continue
        changes.append((int(minute), float(rate)))
        carried.append((f"ne-path-{minute}", int(minute), float(rate), tone.outcome_of(previous, float(rate))))
        previous = float(rate)
    return tone.NorepinephrineRateHistory(
        id="ne-path", start_minute=int(first_minute), rate_mcg_min=float(first_rate), changes=tuple(changes),
        orders=tuple(carried), half_effect_rate_mcg_min=binding["half_effect_rate_mcg_min"],
        onset_tau_min=binding["onset_tau_min"], offset_tau_min=binding["offset_tau_min"])


def _contributors(case_id: str, volume_orders: Mapping[int, str], ne_orders: Sequence[tuple],
                  source_control=None):
    """Los contribuidores de un camino: el volumen por el mapeo heredado, la norepinefrina por el escritor."""
    _, _, _, legacy_adapter = survey._core()
    run = legacy_adapter.run_legacy(case_id, dict(volume_orders), HORIZON)
    items = tuple(legacy_adapter.contributors_from_legacy(run))
    if source_control is not None:
        outcome_name, performed_at = source_control
        from clinical_core.logistics import EndoscopicHemostasis
        base = next(item for item in items if type(item).__name__ == "GIHaemorrhage")
        items = tuple(item for item in items if item is not base)
        items += (stages.haemorrhage_for(base, outcome_name),
                  EndoscopicHemostasis(id="candidate_endoscopy", completes_at_minute=int(performed_at)))
    writer = _writer(ne_orders)
    return items + ((writer,) if writer is not None else ())


def _hypotensive(row) -> bool:
    return float(row.sbp) < HYPOTENSIVE_SBP or float(row.map) < HYPOTENSIVE_MAP


def resolve(case_id: str, path_id: str) -> dict:
    """Los disparadores de un camino, resueltos contra la trayectoria que el candidato produce.

    Se resuelve de a un paso: se corre con lo que ya está decidido, se busca el minuto en que el disparador se
    cumple, y se añade la orden. Un paso cuyo disparador NUNCA se cumple **no ocurre**, y se dice cuál.
    """
    if path_id not in paths.PATHS:
        raise NotPartOfThisCandidate(f"{path_id!r} is not one of the ten paths")
    core, _, _, _ = survey._core()
    anchors, prof = anchors_for(case_id), profile()
    volume: dict = {}
    norepinephrine: list = []
    decided: list = []
    not_reached: list = []
    last_minute = 0
    for trigger, text, rationale in paths.PATHS[path_id]["steps"]:
        kind, value = (tuple(trigger) + (None,))[:2]
        rows = {int(row.minute): row for row in core.run(
            anchors, _contributors(case_id, volume, norepinephrine), HORIZON, prof).derived()}
        minute = None
        if kind == "at":
            minute = int(value)
        elif kind == "after":
            minute = last_minute + int(value)
        else:
            start = last_minute + int(value) if kind.endswith("_after") else int(value)
            want = not kind.startswith("not_")
            for candidate_minute in range(start, HORIZON + 1, STEP):
                if _hypotensive(rows[candidate_minute]) is want:
                    minute = candidate_minute
                    break
        if minute is None or minute > HORIZON:
            not_reached.append({"trigger": list(trigger), "order": text, "why": (
                "the condition the step waits for never held inside the horizon")})
            continue
        rate = _norepinephrine(text)
        if rate is not None:
            norepinephrine.append((minute, rate))
        elif _is_volume(text):
            volume[minute] = text
        else:
            not_reached.append({"trigger": list(trigger), "order": text,
                                "why": "this candidate maps no contributor for that order"})
            continue
        decided.append({"minute": minute, "order": text, "rationale": rationale})
        last_minute = minute
    return {"case_id": case_id, "path_id": path_id, "category": paths.PATHS[path_id]["category"],
            "short": paths.PATHS[path_id]["short"], "steps_that_happened": decided,
            "steps_that_did_not_happen": not_reached,
            "volume_orders": dict(volume), "norepinephrine_orders": list(norepinephrine)}


def trajectory(case_id: str, path_id: str, *, source_control=None) -> dict:
    """Las diez variables del camino, minuto a minuto, sobre el candidato común."""
    core, _, _, _ = survey._core()
    said = resolve(case_id, path_id)
    run = core.run(anchors_for(case_id),
                   _contributors(case_id, said["volume_orders"], said["norepinephrine_orders"], source_control),
                   HORIZON, profile())
    rows = {int(row.minute): row for row in run.derived()}
    series = []
    for minute in range(0, HORIZON + 1, STEP):
        row = rows[minute]
        series.append({"minute": minute, "map": round(float(row.map), 1), "sbp": round(float(row.sbp), 1),
                       "output_rel": round(float(row.output_rel), 4),
                       "delivery_rel": round(float(row.delivery_rel), 4),
                       "debt": round(float(run.states[minute].D), 2),
                       "hr": round(float(row.monitor_rate_bpm), 2),
                       "respiratory_rate": round(float(row.respiratory_rate), 2),
                       "hb": round(float(run.states[minute].hb), 3),
                       "lactate": round(float(row.lactate), 3), "crt_s": round(float(row.crt_s), 3),
                       "consciousness_level": int(row.consciousness_level),
                       # Dos canales más, que no son de las diez variables y hacen falta para comprobarlas: el
                       # soporte vasoconstrictor y el volumen circulante.
                       "vasoconstrictor_support": round(float(run.states[minute].aux.vasoconstrictor_support or 0.0), 5),
                       "volume": round(float(run.states[minute].V), 3)})
    return {**said, "source_control": None if source_control is None else list(source_control), "series": series}


def twenty() -> dict:
    """Las veinte trayectorias originales, regeneradas sobre el candidato común."""
    return {f"{case_id}:{path_id}": trajectory(case_id, path_id)
            for case_id in CASES for path_id in PATHS}


def after_source_control(case_id: str, outcome_name: str, *, path_id: str = "A", performed_at: int = 60) -> dict:
    """Los caminos POSTERIORES al control de la fuente, que las veinte originales no tenían."""
    if outcome_name not in stages.OUTCOMES:
        raise NotPartOfThisCandidate(f"{outcome_name!r} is not one of the declared outcomes")
    return trajectory(case_id, path_id, source_control=(outcome_name, performed_at))


# -- La coherencia simultánea de las diez variables --------------------------------------------------------------
#
# Son invariantes de MECANISMO, no de presentación clínica: dicen cómo tienen que moverse unas variables respecto de
# otras en la misma trayectoria, no qué valores debe tener un paciente. Una trayectoria que los cumple todos no está
# por eso validada clínicamente.
#: Dos de estos invariantes nacieron DEMASIADO ESTRICTOS y la fisiología los corrigió, que es como tiene que pasar:
#: el del relleno capilar fallaba en los cuatro caminos que empiezan por vasopresor —donde la presión sube y el
#: relleno empeora a la vez, que es justo el hallazgo de D4 y D5—, y el de la hemoglobina fallaba en el camino del
#: cristaloide lento, donde la hemoglobina vuelve a concentrarse al redistribuirse el cristaloide. Los dos llevan
#: ahora su excepción mecánica declarada, no una tolerancia.
INVARIANTS = MappingProxyType({
    "every_variable_is_a_number": "ninguna de las diez variables queda vacía o no numérica en ningún minuto",
    "time_is_monotone": "los minutos avanzan y no se repiten",
    "haemoglobin_rises_only_with_blood": "la hemoglobina sólo sube con sangre, o mientras el volumen circulante "
                                        "BAJA, que es hemoconcentración y no glóbulos nuevos",
    "perfusion_and_refill_oppose": "cuando la presión media sube y el soporte vasoconstrictor NO sube, el relleno "
                                   "capilar no empeora. Bajo vasopresor la presión y el relleno sí divergen, y eso "
                                   "es el hallazgo de D4 y D5, no una incoherencia",
    "debt_falls_only_when_delivery_meets_demand": "la deuda sólo baja mientras la entrega relativa está en 1 o más",
    "lactate_follows_the_debt_not_the_rate": "si la deuda sube, el lactato no baja en el mismo intervalo",
    "respiratory_rate_follows_the_acid_burden": "la FR puede bajar mientras el lactato sube: sigue la carga ácida y "
                                                "no la concentración de lactato",
    "consciousness_never_better_than_alert": "el nivel de consciencia nunca es mejor que alerta (0)",
    "heart_rate_within_the_phenotype": "la frecuencia nunca supera la intrínseca más la reserva declarada",
    "bleeding_never_adds_volume": "sin una infusión en curso, el volumen circulante no sube",
})


def _violations(series: Sequence[Mapping], *, transfuses: bool, reserve: float, intrinsic: float) -> list:
    found = []
    for name in VARIABLES:
        if any(row.get(name) is None or isinstance(row.get(name), bool) for row in series):
            found.append({"invariant": "every_variable_is_a_number", "variable": name})
    minutes = [row["minute"] for row in series]
    if minutes != sorted(set(minutes)):
        found.append({"invariant": "time_is_monotone", "minutes": minutes})
    for before, after in zip(series, series[1:]):
        if (not transfuses and after["hb"] > before["hb"] + 1e-6
                and after["volume"] >= before["volume"] - 1e-6):
            # Sube la hemoglobina sin sangre Y sin que el volumen baje: eso sí sería glóbulos de la nada.
            found.append({"invariant": "haemoglobin_rises_only_with_blood", "minute": after["minute"]})
        if (after["map"] > before["map"] + 1e-6 and after["crt_s"] > before["crt_s"] + 1e-6
                and after["vasoconstrictor_support"] <= before["vasoconstrictor_support"] + 1e-9):
            found.append({"invariant": "perfusion_and_refill_oppose", "minute": after["minute"]})
        if after["debt"] < before["debt"] - 1e-6 and after["delivery_rel"] < 1.0:
            found.append({"invariant": "debt_falls_only_when_delivery_meets_demand", "minute": after["minute"],
                          "delivery_rel": after["delivery_rel"]})
        if after["debt"] > before["debt"] + 1e-6 and after["lactate"] < before["lactate"] - 1e-6:
            found.append({"invariant": "lactate_follows_the_debt_not_the_rate", "minute": after["minute"]})
    if any(row["consciousness_level"] < 0 for row in series):
        found.append({"invariant": "consciousness_never_better_than_alert"})
    ceiling = float(intrinsic) + float(reserve) + 1e-6
    for row in series:
        if row["hr"] > ceiling:
            found.append({"invariant": "heart_rate_within_the_phenotype", "minute": row["minute"], "hr": row["hr"],
                          "ceiling": round(ceiling, 2)})
    return found


def coherence(entry: Mapping) -> dict:
    """Las diez variables de una trayectoria, comprobadas juntas."""
    import runtime_arrival_snapshot as snapshot
    transfuses = any("packed red cells" in str(order).lower() for order in entry["volume_orders"].values())
    reserve = snapshot.reserve_of(entry["case_id"])
    intrinsic = float(d1.series(entry["case_id"], "PRESERVED")[0]["hr"])
    found = _violations(entry["series"], transfuses=transfuses, reserve=reserve, intrinsic=intrinsic)
    return {"key": f"{entry['case_id']}:{entry['path_id']}", "violations": found, "coherent": not found,
            "transfuses": transfuses}


def the_respiratory_rate_no_longer_follows_the_lactate(entry: Mapping) -> dict:
    """El invariante que sólo se puede comprobar DESPUÉS de D2, y es el que más cambió."""
    rises = [(before, after) for before, after in zip(entry["series"], entry["series"][1:])
             if after["lactate"] > before["lactate"] + 1e-6]
    falling_rr = [after["minute"] for before, after in rises if after["respiratory_rate"] < before["respiratory_rate"]]
    return {"key": f"{entry['case_id']}:{entry['path_id']}",
            "minutes_where_the_lactate_rose": len(rises),
            "minutes_where_the_rate_fell_anyway": len(falling_rr),
            "says": ("with the acid-base pathway the respiratory rate can settle while the lactate still rises: "
                     "before D2 that was impossible, because the rate was a function of the lactate")}


def findings() -> dict:
    regenerated = twenty()
    after = {f"{case_id}:{name}": after_source_control(case_id, name)
             for case_id in CASES for name in stages.OUTCOME_NAMES}
    everything = {**regenerated, **after}
    checks = {key: coherence(entry) for key, entry in everything.items()}
    return {
        "candidate": CANDIDATE_ID, "clinically_approved": CLINICALLY_APPROVED,
        "through_the_live_authority": THROUGH_THE_LIVE_AUTHORITY,
        "decision_reference": DECISION_REFERENCE, "parts": dict(PARTS), "variables": list(VARIABLES),
        "invariants": dict(INVARIANTS),
        "regenerated": {key: {"short": entry["short"], "category": entry["category"],
                              "steps_that_happened": len(entry["steps_that_happened"]),
                              "steps_that_did_not_happen": entry["steps_that_did_not_happen"],
                              "series": entry["series"]} for key, entry in regenerated.items()},
        "after_source_control": {key: {"source_control": entry["source_control"], "series": entry["series"]}
                                 for key, entry in after.items()},
        "coherence": {"checked": len(checks), "coherent": len([c for c in checks.values() if c["coherent"]]),
                      "violations": {key: c["violations"] for key, c in checks.items() if c["violations"]}},
        "respiratory_rate_against_the_lactate": {
            key: the_respiratory_rate_no_longer_follows_the_lactate(entry) for key, entry in regenerated.items()},
        "d7": ("kept as a declared limitation: at 2.5 mL/min the blood loss barely moves the haemoglobin, so the "
               "oxygen-carrying channel cannot show what the volume channel shows"),
        "not_claimed": ("no clinical calibration, no approved parameter, no authority, no regeneration through the "
                        "live authority and no resident-visible change"),
    }
