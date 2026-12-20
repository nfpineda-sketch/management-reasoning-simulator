"""Enmienda 5, implementación CANDIDATA de su primera pieza: el lector cerebral de glucosa.

QUÉ IMPLEMENTA. La preparación de la Enmienda 5 pone primero la pieza de W6 —un mapeo de glucosa a carga sistémica
reversible, con su ganancia, `UNSET` por omisión— y deja escrito su contrato de inserción. Esto la implementa
**fuera del núcleo**, para que la decisión se tome sobre números: el compuesto se calcula con las piezas reales del
núcleo (`systemic_consciousness.delivery_failure`, `encephalopathy.burden_after`,
`systemic_consciousness.category_index`) y lo único que se añade es de dónde sale la señal.

LO QUE LA INSERCIÓN OBLIGA A DECIDIR, Y AQUÍ SE MIDE. Dos señales caen sobre la **misma** coordenada reversible
cuando un paciente tiene hipoglucemia *e* hipoperfusión. Tres reglas posibles, clínicamente distintas:

    MAXIMUM          manda la peor de las dos. Es el «un solo dueño» que el canal T resolvió en la Enmienda 3: la
                     coordenada tiene un valor y lo fija quien más la empuja. No suma insultos.
    BOUNDED_SUM      los dos insultos se acumulan y el total se acota en 1. Es la lectura de que una hipoglucemia
                     sobre un cerebro mal perfundido es peor que cualquiera de las dos por separado.
    OXYGEN_PRIORITY  la entrega manda mientras haya déficit, y la glucosa sólo cuenta cuando no lo hay. Es la
                     lectura de que la perfusión es la emergencia y el sustrato es un añadido.

**Ninguna está elegida.** Lo que este módulo hace es medir en qué se diferencian sobre el mismo paciente.

QUÉ ES Y QUÉ NO ES. No edita `clinical_core/`: ni un campo de perfil, ni una línea del compuesto. No escribe el
`consciousness_level` del núcleo, no lo lee ningún adaptador registrado y no cambia ninguna pantalla. Ninguna
magnitud está aprobada ni validada clínicamente. Promoverla es abrir la Enmienda 5, que es una decisión de etapa y
no se toma aquí.
"""
from __future__ import annotations

from types import MappingProxyType

import test_core_hypoglycemia_family as hypoglycemia

CANDIDATE_ID = "AMENDMENT_5_CEREBRAL_GLUCOSE_READER_CANDIDATE_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
WRITES_THE_CORE_LEVEL = False
READ_BY_ANY_REGISTERED_ADAPTER = False
DECISION_REFERENCE = "encargo del 2026-12-20 (consolidación), punto 1 de las líneas paralelas"

MAXIMUM = "MAXIMUM"
BOUNDED_SUM = "BOUNDED_SUM"
OXYGEN_PRIORITY = "OXYGEN_PRIORITY"
RULES = (MAXIMUM, BOUNDED_SUM, OXYGEN_PRIORITY)
RULE_MEANING = MappingProxyType({
    MAXIMUM: "la coordenada tiene un valor y lo fija quien más la empuja: no se suman insultos",
    BOUNDED_SUM: "los dos insultos se acumulan, acotados en 1: una hipoglucemia sobre un cerebro mal perfundido es "
                 "peor que cualquiera de las dos por separado",
    OXYGEN_PRIORITY: "la entrega manda mientras haya déficit y la glucosa sólo cuenta cuando no lo hay",
})
CHOSEN_RULE = None
APPROVED_GAIN = None


class NotPartOfThisCandidate(Exception):
    """Una regla, un testigo o una entrada que este candidato no representa. Falla cerrado."""


def _core():
    from clinical_core import encephalopathy, systemic_consciousness
    return systemic_consciousness, encephalopathy


def combine(oxygen_signal: float, glucose_signal: float, rule: str) -> float:
    """Las dos señales sobre la coordenada reversible, por la regla que se le pida. Acotada en [0, 1] siempre."""
    if rule not in RULES:
        raise NotPartOfThisCandidate(f"{rule!r} is not one of the three declared rules: {list(RULES)}")
    for name, value in (("oxygen", oxygen_signal), ("glucose", glucose_signal)):
        number = float(value)
        if number != number or number < 0.0 or number > 1.0:
            raise NotPartOfThisCandidate(f"the {name} signal is a number in [0, 1], not {value!r}")
    oxygen, glucose = float(oxygen_signal), float(glucose_signal)
    if rule == MAXIMUM:
        return max(oxygen, glucose)
    if rule == BOUNDED_SUM:
        return min(1.0, oxygen + glucose)
    return oxygen if oxygen > 0.0 else glucose


def course(states, anchors, profile, glucose_mg_dl, *, rule: str = MAXIMUM,
           witness: str = "CENTER_REFERENCE") -> dict:
    """El compuesto del núcleo con la pieza puesta, minuto a minuto y con cada señal por separado.

    Todo lo que decide el nivel es del núcleo: la señal de fallo de entrega, la integración con tau_rise y tau_clear,
    y los cortes de categoría. Lo único de este candidato es que la carga de la glucemia entra por el mismo sitio.
    """
    sc, en = _core()
    amendment = profile.amendment_2
    if amendment is None:
        raise NotPartOfThisCandidate("this candidate reads the Amendment-2 region: the profile must declare it")
    if len(glucose_mg_dl) != len(states):
        raise NotPartOfThisCandidate(
            f"the glucose series has {len(glucose_mg_dl)} minutes and the trajectory {len(states)}")
    from clinical_core import derived as dv
    memory = en.EncephalopathyProfile(burden_rise_tau=amendment.burden_rise_tau,
                                      burden_clear_tau=amendment.burden_clear_tau)
    burden, rows = 0.0, []
    for minute, state in enumerate(states):
        row = dv.derive(state, anchors, profile)
        delivery = sc.relative_delivery(float(row.delivery_rel), anchors)
        oxygen = sc.delivery_failure(delivery, amendment) if state.R.pulse_present else 1.0
        glucose = hypoglycemia.systemic_burden(float(glucose_mg_dl[minute]), witness=witness)
        signal = combine(oxygen, glucose, rule)
        rows.append({"minute": minute, "glucose_mg_dl": round(float(glucose_mg_dl[minute]), 1),
                     "oxygen_signal": round(float(oxygen), 4), "glucose_signal": round(float(glucose), 4),
                     "signal": round(float(signal), 4), "systemic_burden": round(burden, 4),
                     "consciousness_level": sc.category_index(burden),
                     "core_level": int(row.consciousness_level)})
        burden = en.burden_after(burden, signal, 1.0, memory)
    levels = [item["consciousness_level"] for item in rows]
    return {"candidate": CANDIDATE_ID, "rule": rule, "rule_means": RULE_MEANING[rule], "witness": witness,
            "rows": rows, "worst_level": max(levels), "final_level": levels[-1],
            "core_worst_level": max(item["core_level"] for item in rows),
            "says": "the cerebral reader in place: the same composite, with one more source for the same coordinate"}


def the_double_insult(*, rescue_at: int = 120, horizon: int = 300, nadir: float = 38.0) -> dict:
    """El paciente que obliga a decidir la regla: una hemorragia digestiva con rescate TARDÍO **y** una hipoglucemia
    concurrente —un diabético en tratamiento que sangra, que no es una rareza—. Las tres reglas sobre el mismo
    paciente, para que la diferencia se vea en números y no en prosa."""
    import test_core_bidirectional_consciousness as bidirectional
    states, anchors, profile = bidirectional.late_rescue_states(rescue_at=rescue_at, horizon=horizon)
    # La glucemia cae hasta el nadir mientras nadie la trata y se corrige con el rescate, en línea recta entre los
    # puntos: es una DECLARACIÓN del caso, como la de W6, y no una física nueva.
    glucose = []
    for minute in range(len(states)):
        if minute <= rescue_at:
            glucose.append(118.0 + (nadir - 118.0) * minute / rescue_at)
        else:
            share = min(1.0, (minute - rescue_at) / 60.0)
            glucose.append(nadir + (112.0 - nadir) * share)
    readings = {rule: course(states, anchors, profile, glucose, rule=rule) for rule in RULES}
    return {"states": len(states), "rescue_at": rescue_at, "nadir_mg_dl": nadir,
            "by_rule": {rule: {"worst_level": item["worst_level"], "final_level": item["final_level"],
                               "burden_at_rescue": item["rows"][rescue_at]["systemic_burden"],
                               "peak_burden": max(row["systemic_burden"] for row in item["rows"])}
                        for rule, item in readings.items()},
            "core_worst_level": readings[MAXIMUM]["core_worst_level"],
            "chosen_rule": CHOSEN_RULE, "clinically_approved": CLINICALLY_APPROVED}


def the_hypoglycaemia_alone(*, trajectory: str = "untreated", rule: str = MAXIMUM) -> dict:
    """Lo que la pieza cambia en la familia sola: hoy el motor lleva una glucemia de 118 a 26 mg/dL con el paciente
    DESPIERTO, porque el lector cerebral no existe. Con la pieza puesta, el mismo paciente se deteriora."""
    engine = hypoglycemia.engine_course(trajectory)
    common = hypoglycemia.course(trajectory)
    return {"trajectory": trajectory, "rule": rule,
            "engine_levels_today": sorted({row["consciousness_level"] for row in engine["rows"]}),
            "with_the_piece_worst_level": common["worst_level"],
            "with_the_piece_levels": common["levels_at_declared_minutes"],
            "heart_rate": engine["heart_rate"],
            "says": ("the adrenergic half already runs: what the piece adds is that the patient stops being awake "
                     "at 26 mg/dL, which is the whole point of the family")}


def statement() -> dict:
    return {"candidate": CANDIDATE_ID, "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "writes_the_core_level": WRITES_THE_CORE_LEVEL,
            "read_by_any_registered_adapter": READ_BY_ANY_REGISTERED_ADAPTER,
            "decision_reference": DECISION_REFERENCE, "rules": dict(RULE_MEANING),
            "chosen_rule": CHOSEN_RULE, "approved_gain": APPROVED_GAIN,
            "reuses": ("systemic_consciousness.delivery_failure", "encephalopathy.burden_after",
                       "systemic_consciousness.category_index", "the Amendment-2 time constants"),
            "adds": "one source for the reversible coordinate: the glucose mapping of the third family"}
