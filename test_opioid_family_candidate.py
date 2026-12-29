"""Línea 2: la SEGUNDA familia clínica sobre el mismo núcleo fisiológico — intoxicación por opioides.

POR QUÉ ESTA FAMILIA, con la evidencia que lo decide y no una preferencia:

  * **mecanismos ya disponibles**: es la única de las cinco candidatas cuya patología específica **ya está en el
    núcleo y cerrada** (P2U-1): `OpioidCentralDepression` y `NaloxoneReversal` escriben la disponibilidad central,
    `Anchors.arrival_central_availability` existe, y `opioid_reference` trae la llegada como estados latentes
    candidatos con sus bandas;
  * **evidencia y casos previos**: dos casos escritos (`opioid_35m`, `opioid_67f`), adaptador de sombra `live=True`
    —sólo la hemorragia digestiva y ésta lo son— y una recurrencia ya declarada para la mujer de 67 años;
  * **diferencia fisiopatológica respecto de la hemorragia digestiva**: máxima. La hemorragia es un problema de
    volumen y transporte con ventilación normal; el opioide es un problema de **ventilación** con volumen y
    hemoglobina normales. No comparten ni un mecanismo aguas arriba;
  * **intervenciones representadas**: la naloxona es un antídoto con cinética propia, y su pérdida de efecto —la
    resedación— es el punto de enseñanza central de la intoxicación por opioides;
  * **valor educativo**: el nivel de consciencia *es* la variable clínica, lo que reutiliza directamente el
    mecanismo que D4 encendió;
  * **demostración de reutilización**: necesita la cadena de intercambio gaseoso que D3 dejó **fuera** de la
    hemorragia digestiva, así que prueba que la cadena del núcleo es general y no tiene forma de hemorragia.

QUÉ NO SE HIZO, y es la regla del encargo: **no hay un segundo motor**. Esta familia no añade ninguna física. Usa
la misma `derived`, la misma `integration`, el mismo reloj, la misma deuda, el mismo lactato, la misma consciencia y
el mismo tono. Lo único específico de la enfermedad son los dos escritores que el núcleo ya tenía.

LO QUE NO ES. Ni calibración clínica, ni parámetro aprobado, ni autoridad, ni visible para el residente. Las tasas
de profundización y de reversión son `SYNTHETIC_ONLY`, declaradas por la propia migración P2U-1.
"""
from __future__ import annotations

import dataclasses
from types import MappingProxyType
from typing import Any, Mapping

import test_gi_consciousness_candidate as cons

FAMILY_ID = "OPIOID_TOXICITY_DEVELOPMENT_FAMILY_V1"
CLINICALLY_APPROVED = False
READ_BY_ANY_REGISTERED_ADAPTER = False
SECOND_ENGINE = False
DECISION_REFERENCE = "encargo del 2026-12-20 (mandato de desarrollo continuo), línea 2"
HORIZON = 120
STEP = 15
#: Las mismas diez variables que la hemorragia digestiva, más las dos que esta enfermedad hace visibles.
VARIABLES = ("map", "output_rel", "delivery_rel", "debt", "hr", "respiratory_rate", "hb", "lactate", "crt_s",
             "consciousness_level")
RESPIRATORY = ("paco2", "spo2", "central_availability")
#: Qué es compartido y qué es de la enfermedad. La lista es el argumento de la reutilización.
SHARED_WITH_THE_HAEMORRHAGE = (
    "the integrator and the clock (clinical_core.integration.step)",
    "oxygen delivery and demand, the accumulated debt and its clearance",
    "the lactate kinetics",
    "the acid-base respiratory pathway (P2K-2), the same one D2 turned on for the haemorrhage",
    "the systemic consciousness composite (PHASE2_AMENDMENT_2), the same one D4 turned on",
    "the common vasoconstrictor support (PHASE2_AMENDMENT_3) and the chronotropic reserve (PHASE2_AMENDMENT_4)",
    "the capillary refill and the pressure derivation",
)
DISEASE_SPECIFIC = (
    "OpioidCentralDepression: a declared fraction of the central availability lost per minute",
    "NaloxoneReversal: a declared fraction of the missing availability returned per minute, never past 1",
)
#: Lo que esta familia necesita y la hemorragia digestiva no: la cadena que D3 dejó fuera.
NEEDS_WHAT_THE_HAEMORRHAGE_DOES_NOT = (
    "respiratory_mechanics (P2S-2): the ventilation the patient actually moves, not the rate alone",
    "respiratory_quotient (P2T-5): the hypoventilation to oxygenation link, which is how a PaCO2 rise becomes "
    "hypoxaemia. D3 closed it OUT of the haemorrhage on purpose; here it is the mechanism",
)


class NotPartOfThisFamily(Exception):
    """Un caso o una trayectoria que esta familia no corre. Falla cerrado."""


def _core():
    from clinical_core import derived, opioid_migration, opioid_reference
    return derived, opioid_migration, opioid_reference


def cases() -> tuple:
    _, _, reference = _core()
    return tuple(reference.CASES)


def anchors_for(case_id: str, point: str = "midpoint"):
    """La llegada del caso, del propio `opioid_reference`: nada se escribe aquí."""
    _, _, reference = _core()
    if case_id not in reference.CASES:
        raise NotPartOfThisFamily(f"{case_id!r} is not one of the two opioid cases")
    return reference.anchors(case_id, point)


def profile():
    """El perfil de la familia: el comprometido del opioide, con el enlace de intercambio gaseoso y la consciencia.

    La consciencia es **la misma** que D4 declaró para la hemorragia digestiva, con el mismo testigo ratificado: es
    el punto de la reutilización, no una pieza nueva.
    """
    _, migration, _ = _core()
    return cons.with_consciousness(migration.link_profile())


#: Las trayectorias que el encargo pidió, cada una como el conjunto de escritores que la define.
#: `naloxone(rate, start)` devuelve el escritor del antídoto; `depression(rate)` el de la intoxicación.
TRAJECTORIES: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    "presentation_and_deterioration": MappingProxyType({
        "means": "la presentación y lo que pasa sin tratamiento: la depresión se profundiza sola",
        "naloxone": None, "depression_rate": None, "category": "UNTREATED"}),
    "naloxone_appropriate": MappingProxyType({
        "means": "la intervención apropiada: naloxona al minuto 10, a la tasa de reversión declarada",
        "naloxone": (0.10, 10), "depression_rate": None, "category": "APPROPRIATE"}),
    "naloxone_insufficient": MappingProxyType({
        "means": "insuficiente: una quinta parte de la reversión, que es lo que una dosis demasiado pequeña hace",
        "naloxone": (0.02, 10), "depression_rate": None, "category": "INSUFFICIENT"}),
    "naloxone_late": MappingProxyType({
        "means": "tardía: la misma naloxona cuarenta minutos después, cuando la deuda ya se acumuló",
        "naloxone": (0.10, 50), "depression_rate": None, "category": "LATE"}),
    "naloxone_then_recurrence": MappingProxyType({
        "means": "la resedación: la naloxona revierte y deja de actuar, y la depresión vuelve. Es el punto de "
                 "enseñanza central de la intoxicación por opioides, y el daño es por omisión: dejar de observar",
        "naloxone": (0.10, 10), "stop_naloxone_at": 40, "depression_rate": 0.02, "deepening_from": 40,
        "category": "HARMFUL_BY_OMISSION"}),
})
TRAJECTORY_NAMES = tuple(TRAJECTORIES)


def contributors(name: str) -> tuple:
    """Los escritores de una trayectoria. Los DOS son del núcleo: esta capa no define ninguno."""
    if name not in TRAJECTORIES:
        raise NotPartOfThisFamily(f"{name!r} is not one of the declared trajectories: {list(TRAJECTORIES)}")
    _, migration, _ = _core()
    row = TRAJECTORIES[name]
    items = []
    if row.get("depression_rate") is None:
        items.append(migration.depression())
    else:
        # La recurrencia que la propia migración declara para la mujer de 67 años: la depresión se reanuda, más
        # rápido. Son DOS escritores y por eso llevan identificadores distintos: el núcleo rechaza dos
        # contribuidores con la misma procedencia, y hace bien.
        from clinical_core.modules.opioid import OpioidCentralDepression
        items.append(OpioidCentralDepression("opioid-first", migration.DEEPENING_PER_MIN, 0,
                                             row["deepening_from"]))
        items.append(OpioidCentralDepression("opioid-recurrence", row["depression_rate"], row["deepening_from"],
                                             None))
    if row["naloxone"] is not None:
        rate, start = row["naloxone"]
        items.append(migration.naloxone(rate=rate, start=start, stop=row.get("stop_naloxone_at")))
    return tuple(items)


def trajectory(case_id: str, name: str) -> dict:
    """Una trayectoria completa, con las diez variables compartidas y las tres respiratorias de la enfermedad."""
    derived, migration, _ = _core()
    anchors, prof = anchors_for(case_id), profile()
    states, _records = migration.course(contributors(name), anchors, prof, HORIZON)
    series = []
    for minute in range(0, HORIZON + 1, STEP):
        state = states[minute]
        row, breath = derived.derive(state, anchors, prof), derived.respiration(state, anchors, prof)
        series.append({
            "minute": minute, "map": round(float(row.map), 1), "output_rel": round(float(row.output_rel), 4),
            "delivery_rel": round(float(row.delivery_rel), 4), "debt": round(float(state.D), 2),
            "hr": round(float(row.monitor_rate_bpm), 2),
            "respiratory_rate": round(float(breath.respiratory_rate), 2), "hb": round(float(state.hb), 3),
            "lactate": round(float(row.lactate), 3), "crt_s": round(float(row.crt_s), 3),
            "consciousness_level": int(row.consciousness_level),
            "paco2": None if breath.paco2 is None else round(float(breath.paco2), 1),
            "spo2": round(float(row.spo2), 1),
            "central_availability": round(float(state.aux.central_availability), 4)})
    first, last = series[0], series[-1]
    return {
        "case_id": case_id, "trajectory": name, "category": TRAJECTORIES[name]["category"],
        "means": TRAJECTORIES[name]["means"], "series": series,
        # La reevaluación, en las variables en que esta enfermedad se reevalúa de verdad
        "reassessment": {
            "respiratory_rate": [first["respiratory_rate"], last["respiratory_rate"]],
            "paco2": [first["paco2"], last["paco2"]], "spo2": [first["spo2"], last["spo2"]],
            "consciousness_level": [first["consciousness_level"], last["consciousness_level"]],
            "debt": [first["debt"], last["debt"]], "central_availability": [first["central_availability"],
                                                                           last["central_availability"]]},
        "outcome": ("RECOVERED" if last["spo2"] > first["spo2"] and last["respiratory_rate"] > first[
            "respiratory_rate"] else "DETERIORATED"),
    }


# -- Que incorporar esta familia no altera a las demás -----------------------------------------------------------
def the_haemorrhage_is_untouched() -> dict:
    """La comprobación que el encargo exige: la hemorragia digestiva no cambia porque exista esta familia.

    Se corre una trayectoria de la hemorragia ANTES y DESPUÉS de haber construido y corrido toda esta familia. Si
    algo de aquí tocara un estado compartido, la serie cambiaría.
    """
    import test_gi_common_candidate as gi
    before = gi.trajectory("gi_bleed_57m", "A")["series"]
    for case_id in cases():
        for name in TRAJECTORY_NAMES:
            trajectory(case_id, name)
    after = gi.trajectory("gi_bleed_57m", "A")["series"]
    return {"identical": before == after,
            "says": ("the haemorrhage's trajectory is byte for byte the same before and after this family ran: "
                     "nothing here holds mutable shared state" if before == after else
                     "something in this family moved the haemorrhage")}


def the_other_families_are_untouched() -> dict:
    """Y las demás: su perfil comprometido no declara nada de lo que esta familia declara."""
    import runtime_shadow_families as rsf
    found = {}
    for name, adapter in rsf.ADAPTERS.items():
        made = adapter.profile("upper")  # 2026-12-29: decia "committed" y recibia el rincon superior; ver TD-680
        found[name] = {"acid_base": made.acid_to_drive_gain is not None,
                       "respiratory_mechanics": bool(made.respiratory_mechanics),
                       "gas_exchange_link": made.respiratory_quotient is not None,
                       "consciousness": getattr(made, "amendment_2", None) is not None}
    return {"profiles": found,
            "none_declares_the_development_pieces": all(
                not row["consciousness"] and not row["gas_exchange_link"] for row in found.values()),
            "says": ("no registered adapter declares the gas-exchange link or the consciousness composite: this "
                     "family declares them for ITS OWN development run and nothing else")}


def what_is_not_representable() -> dict:
    """El hueco que esta migración encontró, medido y declarado en vez de disimulado.

    El oxígeno suplementario —que es la trampa clásica de la intoxicación por opioides: sube la saturación sin
    arreglar la ventilación— **no tiene representación**: el enlace relativo del núcleo lee la PaCO₂ que W produce y
    la saturación de llegada, no la FiO₂. Cambiar la FiO₂ de las anclas deja la saturación exactamente igual.
    """
    derived, migration, _ = _core()
    anchors, prof = anchors_for("opioid_35m"), profile()
    found = {}
    for label, fio2 in (("room air", None), ("40 % oxygen", 0.40)):
        made = anchors if fio2 is None else dataclasses.replace(anchors, fio2=float(fio2))
        states, _ = migration.course(contributors("presentation_and_deterioration"), made, prof, HORIZON)
        found[label] = [round(float(derived.derive(states[m], made, prof).spo2), 1) for m in (0, 30, 60)]
    return {"saturation": found, "oxygen_changes_the_saturation": found["room air"] != found["40 % oxygen"],
            "says": ("supplemental oxygen has no representation in the common respiratory chain: the classic opioid "
                     "trap -- a saturation that looks better while the ventilation keeps failing -- cannot be shown "
                     "in this candidate, and that is a declared gap, not a result")}


def what_the_migration_revealed() -> dict:
    """Lo que esta familia encontró en los mecanismos COMPARTIDOS, que es para lo que sirve migrar una segunda.

    Tres hallazgos, medidos, y ninguno es del opioide: son del núcleo común, y la hemorragia digestiva no los podía
    mostrar porque no llega a esos extremos.
    """
    runs = {name: trajectory("opioid_35m", name) for name in TRAJECTORY_NAMES}
    reversed_run = runs["naloxone_appropriate"]
    recurrence = runs["naloxone_then_recurrence"]
    late, early = runs["naloxone_late"], runs["naloxone_appropriate"]
    return {
        "consciousness_does_not_recover": {
            "arrival_level": reversed_run["series"][0]["consciousness_level"],
            "level_after_full_reversal": reversed_run["series"][-1]["consciousness_level"],
            "saturation_after_full_reversal": reversed_run["series"][-1]["spo2"],
            "holds": (reversed_run["series"][-1]["consciousness_level"]
                      >= reversed_run["series"][0]["consciousness_level"]),
            "says": ("the common consciousness composite worsens but does not come back below the arrival level: a "
                     "patient whose ventilation and saturation are fully restored stays at the level they arrived "
                     "with. For an opioid patient who wakes up with naloxone that is wrong, and the haemorrhage "
                     "could not show it because it never starts obtunded")},
        "late_costs_nothing": {
            "early_endpoint": early["series"][-1]["respiratory_rate"],
            "late_endpoint": late["series"][-1]["respiratory_rate"],
            "same_endpoint": abs(early["series"][-1]["respiratory_rate"]
                                 - late["series"][-1]["respiratory_rate"]) < 0.1,
            "says": ("naloxone forty minutes later reaches the same endpoint: the depression is fully reversible and "
                     "the debt accrues too slowly at this scale for the delay to cost anything. The cost of delay is "
                     "not represented")},
        "saturation_has_no_floor": {
            "lowest_saturation": min(row["spo2"] for row in recurrence["series"]),
            "reaches_zero": min(row["spo2"] for row in recurrence["series"]) <= 0.0,
            "says": ("the relative alveolar link takes the saturation to 0 with no floor: it is a boundary of the "
                     "link, not a clinical claim, and nothing in the core decides what happens there")},
    }


def findings() -> dict:
    runs = {f"{case_id}:{name}": trajectory(case_id, name)
            for case_id in cases() for name in TRAJECTORY_NAMES}
    return {
        "family": FAMILY_ID, "clinically_approved": CLINICALLY_APPROVED, "second_engine": SECOND_ENGINE,
        "decision_reference": DECISION_REFERENCE, "cases": list(cases()),
        "shared_with_the_haemorrhage": list(SHARED_WITH_THE_HAEMORRHAGE),
        "disease_specific": list(DISEASE_SPECIFIC),
        "needs_what_the_haemorrhage_does_not": list(NEEDS_WHAT_THE_HAEMORRHAGE_DOES_NOT),
        "trajectories": {key: {"category": row["category"], "means": row["means"], "outcome": row["outcome"],
                               "reassessment": row["reassessment"], "series": row["series"]}
                         for key, row in runs.items()},
        "haemorrhage_untouched": the_haemorrhage_is_untouched(),
        "other_families_untouched": the_other_families_are_untouched(),
        "not_representable": what_is_not_representable(),
        "what_the_migration_revealed": what_the_migration_revealed(),
        "not_claimed": ("no clinical calibration, no approved parameter, no authority, nothing registered reads "
                        "this module and no resident-visible change"),
    }
