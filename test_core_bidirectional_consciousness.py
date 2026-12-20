"""W1: la consciencia BIDIRECCIONAL, un solo mecanismo para todas las familias.

EL DEFECTO, localizado exactamente. `clinical_core.systemic_consciousness.primary_neurologic` devuelve

    max(primary_neurologic_impairment(state.N), ARRIVAL_FLOOR[anchors.consciousness_level])

y su propio comentario lo dice: «Static in the encounter». El nivel con el que el paciente LLEGA entra como un
**piso permanente**. La carga reversible F ya sube y baja —`encephalopathy.burden_after` relaja con tau_rise hacia
arriba y tau_clear hacia abajo—, así que la dinámica nunca fue el problema: el problema es que el piso impide que
el compuesto baje por debajo de la categoría de llegada, pase lo que pase. Por eso un opioide revertido del todo
—FR 6 → 15,2 y SpO₂ 80 → 97,5— se queda en nivel 2.

LA CORRECCIÓN, y es de ATRIBUCIÓN, no de dinámica. Un nivel de llegada tiene una **causa**, y la causa decide si es
un piso:

    PRIMARY_NEUROLOGIC    una lesión estructural (ictus, traumatismo): sí es un piso, estático, como hoy. Reanimar
                          no revierte un infarto cerebral, y el modelo no debe fingir que sí.
    REVERSIBLE_SYSTEMIC   hipoperfusión o hipoxemia: **no** es un piso. Es una carga inicial sobre la coordenada
                          reversible, que luego sube o baja con la misma dinámica que todo lo demás.
    PHARMACOLOGIC         un depresor central: tampoco es un piso. Entra por el canal del fármaco y se revierte con
                          él.

UN SOLO MECANISMO. La familia no recibe un mecanismo propio: sólo **declara qué causó el nivel de llegada**, que es
un hecho del caso y no una física. El compuesto, las constantes de tiempo y las categorías son las mismas para la
hemorragia digestiva y para la intoxicación por opioides, y serían las mismas para cualquier familia.

A QUÉ RESPONDE, como el encargo pidió:
  * **perfusión**: por la señal de fallo de perfusión del propio compuesto (el canal de colapso);
  * **oxigenación**: por la entrega relativa, en la que la saturación entra;
  * **ventilación**: por la PaCO₂ → saturación → entrega, cuando el enlace de intercambio gaseoso está declarado;
  * **efecto farmacológico**: por `aux.central_availability`, el canal COMÚN que la Enmienda 2 dejó declarado y sin
    conectar a la consciencia («the opioid-specific mechanisms ... are deferred and not added»);
  * **evolución temporal**: por `burden_after`, con tau_rise y tau_clear.

QUÉ ES Y QUÉ NO. Es una **lectura candidata**: calcula su propio compuesto a partir del mismo estado, el mismo
perfil y las mismas constantes, y **no escribe** el `consciousness_level` del núcleo. Promoverla al núcleo es la
Enmienda 5, que espera a que la Enmienda 4 esté certificada. `clinical_core/` no se edita aquí.
"""
from __future__ import annotations

import dataclasses
from types import MappingProxyType
from typing import Any, Mapping

CANDIDATE_ID = "BIDIRECTIONAL_CONSCIOUSNESS_CANDIDATE_V1"
CLINICALLY_APPROVED = False
WRITES_THE_CORE_LEVEL = False
EDITS_THE_CORE = False
DECISION_REFERENCE = "encargo del 2026-12-20 (desarrollo del núcleo común), punto 1"

PRIMARY_NEUROLOGIC = "PRIMARY_NEUROLOGIC"
REVERSIBLE_SYSTEMIC = "REVERSIBLE_SYSTEMIC"
PHARMACOLOGIC = "PHARMACOLOGIC"
CAUSES = (PRIMARY_NEUROLOGIC, REVERSIBLE_SYSTEMIC, PHARMACOLOGIC)
#: Qué significa cada causa y si pone piso. Es lo único que una familia declara.
CAUSE_MEANING = MappingProxyType({
    PRIMARY_NEUROLOGIC: ("a structural neurological lesion: the arrival level is a FLOOR and resuscitation does not "
                         "lift it, because resuscitating a patient does not reverse an infarct"),
    REVERSIBLE_SYSTEMIC: ("hypoperfusion or hypoxaemia: the arrival level is an initial burden on the REVERSIBLE "
                          "coordinate, not a floor, and it clears when the cause clears"),
    PHARMACOLOGIC: ("a central depressant: the arrival level enters through the drug channel and reverses with the "
                    "drug, not with the circulation"),
})
#: El canal farmacológico: cuánta depresión central produce una disponibilidad dada. Región de desarrollo con sus
#: tres testigos, igual que las de la Enmienda 2: nada calibrado y ningún punto elegido como verdad clínica.
PHARMACOLOGIC_REGION = MappingProxyType({
    "availability_normal": (0.90, 1.00, "availability at or above which the drug contributes nothing"),
    "availability_severe": (0.20, 0.40, "availability at or below which the drug's contribution is complete"),
})
PHARMACOLOGIC_WITNESSES = MappingProxyType({
    "LOW": MappingProxyType({"availability_normal": 0.90, "availability_severe": 0.20}),
    "CENTER_REFERENCE": MappingProxyType({"availability_normal": 0.95, "availability_severe": 0.30}),
    "HIGH": MappingProxyType({"availability_normal": 1.00, "availability_severe": 0.40}),
})
STATUS = "FACULTY_DEFINED_DEVELOPMENT_BEHAVIORAL_REGION"


class NotPartOfThisCandidate(Exception):
    """Algo que esta lectura candidata no representa. Falla cerrado; nunca completa una causa."""


def _core():
    from clinical_core import encephalopathy, systemic_consciousness
    return systemic_consciousness, encephalopathy


def pharmacologic_impairment(availability: float | None, witness: str = "CENTER_REFERENCE") -> float:
    """La contribución del depresor central, del canal COMÚN `aux.central_availability`.

    Es una rampa acotada, construida exactamente como las de la Enmienda 2 (`_ramp`): 0 por encima de lo normal, 1
    por debajo de lo grave, lineal en medio. No es una curva nueva: es la misma forma, sobre otro canal.
    """
    if witness not in PHARMACOLOGIC_WITNESSES:
        raise NotPartOfThisCandidate(f"{witness!r} is not one of the three witnesses")
    if availability is None:
        return 0.0
    values = PHARMACOLOGIC_WITNESSES[witness]
    sc, _ = _core()
    # La rampa de la Enmienda 2 va de «normal» a «grave» con el valor BAJANDO, así que se invierte el sentido.
    return sc._ramp(float(availability), values["availability_normal"], values["availability_severe"])


def arrival_contribution(anchors, cause: str) -> dict:
    """Cómo entra el nivel de llegada, según su causa. Es la única diferencia con el compuesto de hoy."""
    if cause not in CAUSES:
        raise NotPartOfThisCandidate(f"{cause!r} is not one of the three declared causes: {list(CAUSES)}")
    sc, _ = _core()
    level = int(anchors.consciousness_level)
    value = sc.ARRIVAL_FLOOR[level]
    if cause == PRIMARY_NEUROLOGIC:
        return {"cause": cause, "floor": value, "initial_burden": 0.0, "initial_pharmacologic": 0.0,
                "means": CAUSE_MEANING[cause]}
    if cause == REVERSIBLE_SYSTEMIC:
        return {"cause": cause, "floor": 0.0, "initial_burden": value, "initial_pharmacologic": 0.0,
                "means": CAUSE_MEANING[cause]}
    return {"cause": cause, "floor": 0.0, "initial_burden": 0.0, "initial_pharmacologic": value,
            "means": CAUSE_MEANING[cause]}


def series(states, anchors, core_profile, *, cause: str, witness: str = "CENTER_REFERENCE",
           minutes=None) -> list:
    """El compuesto candidato minuto a minuto, con cada contribuyente por separado.

    La carga reversible se integra AQUÍ con `encephalopathy.burden_after` —las mismas constantes del perfil— porque
    la del núcleo parte de 0 y esta parte del nivel de llegada cuando la causa lo pide. Todo lo demás se lee del
    estado que el núcleo produjo: nada se recalcula y nada se escribe.
    """
    sc, en = _core()
    profile = core_profile.amendment_2
    if profile is None:
        raise NotPartOfThisCandidate("this candidate reads the Amendment-2 region: the profile must declare it")
    start = arrival_contribution(anchors, cause)
    memory = en.EncephalopathyProfile(burden_rise_tau=profile.burden_rise_tau,
                                      burden_clear_tau=profile.burden_clear_tau)
    burden = float(start["initial_burden"])
    out = []
    wanted = range(len(states)) if minutes is None else minutes
    previous = None
    for minute in range(len(states)):
        state = states[minute]
        from clinical_core import derived as dv
        row = dv.derive(state, anchors, core_profile)
        delivery = sc.relative_delivery(float(row.delivery_rel), anchors)
        signal = sc.delivery_failure(delivery, profile) if state.R.pulse_present else 1.0
        drug = pharmacologic_impairment(state.aux.central_availability, witness)
        # El farmacológico de la llegada sólo cuenta mientras el canal no lo explique por sí mismo: si el caso
        # declara disponibilidad de llegada, el canal YA lo dice y sumar el nivel escrito lo contaría dos veces.
        if start["initial_pharmacologic"] and state.aux.central_availability is None:
            drug = max(drug, float(start["initial_pharmacologic"]))
        collapse = sc.collapse_state(state.aux.collapse_burden, state.R.pulse_present, profile)
        collapse_part = 1.0 if collapse["state"] == sc.ESTABLISHED else 0.0
        primary = max(en.primary_neurologic_impairment(state.N), float(start["floor"]))
        parts = {sc.PRIMARY: primary, sc.SYSTEMIC: burden, sc.COLLAPSE: collapse_part, PHARMACOLOGIC: drug}
        impairment = max(parts.values())
        if minute in wanted:
            out.append({"minute": minute, "impairment": round(impairment, 4),
                        "level": sc.category_index(impairment),
                        "category": sc.CATEGORIES[sc.category_index(impairment)],
                        "parts": {name: round(float(value), 4) for name, value in parts.items()},
                        "set_by": max(parts, key=lambda name: parts[name]),
                        "relative_delivery": round(float(delivery), 4),
                        "central_availability": (None if state.aux.central_availability is None
                                                 else round(float(state.aux.central_availability), 4)),
                        "core_level": int(row.consciousness_level)})
        burden = en.burden_after(burden, signal, 1.0, memory)
        previous = state
    return out


def late_rescue_states(case_id: str = "gi_bleed_57m", *, rescue_at: int = 120, horizon: int = 300):
    """Un rescate TARDÍO de la hemorragia digestiva: nada durante `rescue_at` minutos y luego volumen y sangre.

    Hace falta para comprobar la bidireccionalidad en GI: sus pacientes llegan alerta, así que el piso de llegada
    nunca les mordía y su recuperación ya funcionaba. Sin un deterioro previo no hay nada de lo que recuperarse.
    """
    import test_gi_arrival_severity_survey as survey
    import test_gi_common_candidate as gi
    core, _, _, legacy_adapter = survey._core()
    anchors, profile = gi.anchors_for(case_id), gi.profile()
    orders = {int(rescue_at): "Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells."}
    run = legacy_adapter.run_legacy(case_id, orders, horizon)
    trajectory = core.run(anchors, legacy_adapter.contributors_from_legacy(run), horizon, profile)
    return trajectory.states, anchors, profile


def minutes_to_recover(states, anchors, core_profile, *, cause: str, witness: str = "CENTER_REFERENCE"):
    """El primer minuto en el que el nivel vuelve a 0, o ``None`` si no vuelve. Es la medida del costo del retraso."""
    for row in series(states, anchors, core_profile, cause=cause, witness=witness):
        if row["level"] == 0:
            return row["minute"]
    return None


def reading(states, anchors, core_profile, *, cause: str, witness: str = "CENTER_REFERENCE",
            minutes=None) -> dict:
    """Una lectura entera, con lo que la hace bidireccional dicho con números."""
    rows = series(states, anchors, core_profile, cause=cause, witness=witness, minutes=minutes)
    levels = [row["level"] for row in rows]
    core_levels = [row["core_level"] for row in rows]
    return {
        "candidate": CANDIDATE_ID, "cause": cause, "witness": witness, "rows": rows,
        "arrival_level": levels[0], "worst_level": max(levels), "final_level": levels[-1],
        "recovered": levels[-1] < max(levels),
        "recovered_below_arrival": levels[-1] < levels[0],
        "core_arrival_level": core_levels[0], "core_final_level": core_levels[-1],
        "core_recovered": core_levels[-1] < max(core_levels),
        "writes_the_core_level": WRITES_THE_CORE_LEVEL,
    }
