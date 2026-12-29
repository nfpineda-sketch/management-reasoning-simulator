"""El paciente respiratorio completo: todos los observables, no sólo la frecuencia y la saturación.

El encargo lo dice entero: «El objetivo es representar pacientes respiratorios completos, no simplemente modificar
su frecuencia respiratoria o saturación.» Por eso cada candidato se mide aquí sobre las **seis** cantidades que un
paciente respiratorio tiene que mostrar a la vez —frecuencia respiratoria, PaCO2, pH, saturación, frecuencia
cardíaca y consciencia— y sobre la mecánica que las produce, durante sesenta y un minutos.

Sin los escritores del adaptador no hay dinámica de la enfermedad: eso ya lo midió y lo corrigió el expediente del
agotamiento, y aquí se respeta pasándolos siempre.
"""
from __future__ import annotations

import clinical_core.derived as dv
import clinical_core.integration as integration
import runtime_shadow_families as fam

from . import distress as ds

MINUTES = 61
CASES = ("asthma_49m", "asthma_24f")
POINT = "committed_default"
#: Los minutos que se publican. El recorrido se integra entero; esto es sólo lo que se enseña.
SHOWN = (0, 1, 5, 10, 20, 30, 45, 60)


def adapter():
    return fam.ADAPTERS["asthma"]


def base(case: str) -> tuple:
    """Los anclajes, el perfil y los escritores del adaptador, tal como están publicados."""
    ad = adapter()
    return ad.anchors(case, POINT), ad.profile(POINT), list(ad.writers(case, POINT))


def arrival_acid_drive(case: str) -> float:
    """El impulso que la carga ácida de llegada aporta por sí sola, medido en el estado real de minuto 0."""
    anchors, profile, writers = base(case)
    state = integration.run(anchors, writers, 2, profile).states[0]
    return profile.acid_to_drive_gain * state.aux.metabolic_acid_burden


def course(case: str, candidate=None, extra_writers=(), minutes: int = MINUTES) -> tuple:
    """El recorrido completo del paciente, con el candidato aplicado sobre COPIAS.

    Devuelve una tupla de filas, una por minuto integrado, con los seis observables y la mecánica.
    """
    anchors, profile, writers = base(case)
    if candidate is not None and candidate.name != ds.C0.name:
        anchors, profile = ds.apply(candidate, anchors, profile, arrival_acid_drive(case))
    result = integration.run(anchors, list(writers) + list(extra_writers), minutes, profile)
    rows = []
    for state in result.states:
        derived = dv.derive(state, anchors, profile)
        breath = dv.respiration(state, anchors, profile)
        rows.append({
            "minute": state.minute,
            "respiratory_rate": round(derived.respiratory_rate, 2),
            "paco2": None if breath.paco2 is None else round(breath.paco2, 2),
            "ph": None if breath.ph is None else round(breath.ph, 3),
            "spo2": None if derived.spo2 is None else round(derived.spo2, 1),
            "heart_rate": None if derived.pulse_rate_bpm is None else round(derived.pulse_rate_bpm, 1),
            "consciousness": derived.consciousness_level,
            "efficiency": round(breath.efficiency, 4),
            "ventilation": round(breath.ventilation, 4),
            "drive": round(breath.drive, 4),
            "distress": round(state.aux.respiratory_distress, 4),
            "sympathetic": round(state.aux.sympathetic_drive, 4),
            "lactate": round(derived.lactate, 3),
        })
    return tuple(rows)


def authored(case: str) -> dict:
    """Lo que el banco de casos declara de este paciente al llegar. Es el paciente que se quiere representar."""
    anchors, _profile, _writers = base(case)
    return {"respiratory_rate": anchors.respiratory_rate, "paco2": anchors.arrival_paco2, "spo2": anchors.spo2,
            "heart_rate": anchors.hr, "consciousness": anchors.consciousness_level,
            "intrinsic_respiratory_rate": anchors.intrinsic_respiratory_rate,
            "arrival_mechanics_efficiency": round(anchors.arrival_mechanics_efficiency, 6)}


def arrival_gap(case: str, candidate=None) -> dict:
    """La distancia entre el paciente declarado y el que el núcleo expresa, al llegar, observable por observable."""
    rows = course(case, candidate, minutes=2)
    first, says = rows[0], authored(case)
    gap = {}
    for name in ("respiratory_rate", "paco2", "heart_rate"):
        gap[name] = {"authored": says[name], "core": first[name],
                     "difference": None if first[name] is None else round(first[name] - says[name], 2)}
    for name in ("spo2", "consciousness"):
        gap[name] = {"authored": says[name], "core": first[name],
                     "difference": None if first[name] is None else round(first[name] - says[name], 2)}
    return gap


def span(rows, name: str) -> tuple:
    """El primer y el último valor de una columna, que es como se lee una progresión sin elegir ningún corte."""
    return rows[0][name], rows[-1][name]


def measurement_problems() -> list:
    """Defectos de esta medición. Vacío si el arnés mide lo que dice medir."""
    problems = []
    ad = adapter()
    if tuple(ad.cases) != CASES:
        problems.append(f"el adaptador declara {ad.cases}, no {CASES}")
    for case in CASES:
        _anchors, _profile, writers = base(case)
        if not writers:
            problems.append(f"{case}: sin escritores no hay dinámica de la enfermedad")
        rows = course(case, minutes=3)
        # `integration.run(..., N, ...)` integra los minutos 0..N, o sea N + 1 estados: el minuto 0 es el de llegada.
        if len(rows) != 4 or [row["minute"] for row in rows] != [0, 1, 2, 3]:
            problems.append(f"{case}: el recorrido no tiene un minuto por estado: {[r['minute'] for r in rows]}")
        if rows[0]["distress"] != 0.0:
            problems.append(f"{case}: el control negativo debería llegar con distress 0")
    return problems


def arrival_load(case: str, candidate=None) -> float:
    """La carga respiratoria con la que este paciente llega: el umbral que el agotamiento lee de él."""
    from . import exhaustion as ex
    anchors, profile, writers = base(case)
    if candidate is not None and candidate.name != ds.C0.name:
        anchors, profile = ds.apply(candidate, anchors, profile, arrival_acid_drive(case))
    state = integration.run(anchors, writers, 2, profile).states[0]
    breath = dv.respiration(state, anchors, profile)
    return ex.load_index(breath.respiratory_rate, breath.intrinsic_rr, breath.efficiency)


def exhausted_course(case: str, candidate=None, witness: str = "CENTER_REFERENCE", form=None,
                     minutes: int = MINUTES) -> tuple:
    """El recorrido con el agotamiento puesto, con el umbral leído de la llegada de ESTE paciente."""
    from . import exhaustion as ex
    extra = ex.writer(witness, arrival_load(case, candidate), form=form or ex.BOUNDED_FRACTION)
    return course(case, candidate, extra_writers=(extra,), minutes=minutes)


def efficiency_at_for_rule(case: str = None, candidate=None):
    """La función que `exhaustion.derive_witnesses` necesita: la eficiencia del caso ancla a los 45 minutos.

    Se construye aquí y no allí porque el módulo del agotamiento no decide qué candidato de distress corre debajo;
    la regla declara el caso y los minutos, y esto los obedece.
    """
    from . import exhaustion as ex
    case = case or ex.WITNESS_RULE["anchor_case"]
    candidate = candidate if candidate is not None else ds.C1
    minutes = ex.WITNESS_RULE["anchor_minutes"]
    threshold = arrival_load(case, candidate)

    def efficiency_at(rate):
        if rate is None:                       # la eficiencia de llegada, sin correr minutos
            return course(case, candidate, minutes=2)[0]["efficiency"]
        extra = () if rate == 0.0 else (ex.RespiratoryExhaustion("p8-rule", rate, threshold,
                                                                 ex.WITNESS_RULE["form"]),)
        return course(case, candidate, extra_writers=extra, minutes=minutes)[-1]["efficiency"]

    return efficiency_at
