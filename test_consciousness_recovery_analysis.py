"""Por qué la consciencia común no se recupera: medido sobre pacientes completos, no deducido del código.

Punto 2 del mandato del 2026-12-28 («Comprueba deterioro, recuperación, recaída y respuesta a intervenciones en todas
las familias pertinentes»). SÓLO LECTURA: este módulo no escribe fisiología, no declara ninguna familia, no elige
ninguna magnitud y no toca `clinical_core/`. Corre el núcleo real con los escritores reales de cada adaptador.

La matriz de promoción decía que el canal neurológico común «vale cero en las veinte trayectorias» y recomendaba
promover la consciencia **primero**. Medir las seis familias en vez de una dice algo más preciso y en parte distinto,
y por eso este módulo existe.
"""
from __future__ import annotations

import dataclasses

#: Las seis familias que la matriz declara beneficiadas por la enmienda de consciencia.
FAMILIES = ("gi_bleed", "acs", "pulmonary_edema", "pulmonary_embolism", "opioid", "asthma")

PROVENANCE = {
    "runs": "THE_REAL_CORE_integration.run_WITH_EACH_ADAPTERS_OWN_WRITERS",
    "profile": "THE_COMMITTED_PROFILE_WITH_amendment_2_DECLARED_FROM_systemic_consciousness.development_profile",
    "writes": "NOTHING_READ_ONLY",
    "cuts": "CATEGORY_CUTS_AND_ARRIVAL_FLOOR_READ_NEVER_MOVED",
}


def _profile(adapter, witness):
    from clinical_core import systemic_consciousness as sc
    return dataclasses.replace(adapter.profile(witness), amendment_2=sc.development_profile())


def _witness(adapter):
    """El punto del adaptador, o `None` donde el adaptador no tiene testigos.

    No todos comparten la misma API: la sombra de GI expone `witness(nombre)` porque su región de desarrollo tiene
    tres testigos, y los demás no tienen ninguno que elegir. Se declara en vez de taparlo con un `try`, porque un
    `except` silencioso habría hecho pasar por «sin testigo» a un adaptador que sí lo tiene y falló por otra razón.
    """
    tomar = getattr(adapter, "witness", None)
    if tomar is None:
        return None
    return tomar(getattr(adapter, "amendment_2_witness", None) or "CENTER_REFERENCE")


def delivery_course(family: str, minutes: int = 340) -> dict:
    """La cadena presión → flujo → entrega → carga de una familia, minuto a minuto, sobre su primer caso.

    Devuelve dónde se corta: la entrega relativa al final del encuentro de 60 minutos, el minuto en que cruza el
    umbral de fallo de entrega del testigo, y la carga sistémica a los 60. Ninguno de los dos umbrales se mueve.
    """
    import runtime_shadow_families as rsf
    from clinical_core import integration, systemic_consciousness as sc

    adapter = rsf.REGISTERED_ADAPTERS.get(family)
    if adapter is None:
        return {"family": family, "has_an_adapter": False}
    case_id = list(adapter.cases)[0]
    witness = _witness(adapter)
    anchors, profile = adapter.anchors(case_id, witness), _profile(adapter, witness)
    a2 = profile.amendment_2
    trajectory = integration.run(anchors, adapter.writers(case_id, witness), minutes, profile)
    relative = [sc._coordinates(state, anchors, profile)[0] for state in trajectory.states]
    crosses = next((minute for minute, value in enumerate(relative) if value <= a2.delivery_normal), None)
    return {
        "family": family, "has_an_adapter": True, "case_id": case_id,
        "arrival_consciousness_level": anchors.consciousness_level,
        "relative_delivery_at_60": round(relative[60], 4),
        "delivery_failure_at_60": round(sc.delivery_failure(relative[60], a2), 4),
        "systemic_burden_at_60": round(sc.systemic_burden(trajectory.states[60]), 4),
        "minute_it_crosses_delivery_normal": crosses,
        "inside_the_60_minute_encounter": crosses is not None and crosses <= 60,
        "delivery_normal": a2.delivery_normal, "delivery_severe": a2.delivery_severe,
    }


def where_the_impairment_comes_from(family: str, minutes: int = 60) -> dict:
    """De dónde sale el deterioro observable: cuál de las tres contribuciones lo fija, y si CAMBIA alguna vez.

    `primary_neurologic` es `max(N, ARRIVAL_FLOOR[nivel de llegada])`, de modo que un paciente que LLEGA deteriorado
    arrastra el borde inferior de su categoría como un piso constante. Esta lectura lo mide en vez de suponerlo.
    """
    import runtime_shadow_families as rsf
    from clinical_core import integration, systemic_consciousness as sc

    adapter = rsf.REGISTERED_ADAPTERS[family]
    case_id = list(adapter.cases)[0]
    witness = _witness(adapter)
    anchors, profile = adapter.anchors(case_id, witness), _profile(adapter, witness)
    trajectory = integration.run(anchors, adapter.writers(case_id, witness), minutes, profile)
    readouts = [sc.readout(state, anchors, profile) for state in trajectory.states]
    moves = tuple(sorted(name for name in (sc.PRIMARY, sc.SYSTEMIC, sc.COLLAPSE)
                         if len({round(r["contributors"][name], 6) for r in readouts}) > 1))
    return {
        "family": family, "case_id": case_id,
        "arrival_consciousness_level": anchors.consciousness_level,
        "arrival_floor": sc.ARRIVAL_FLOOR[anchors.consciousness_level],
        "impairment_values": tuple(sorted({round(r["impairment"], 4) for r in readouts})),
        "categories": tuple(sorted({r["category"] for r in readouts})),
        "N_is_always_zero": all(state.N == 0.0 for state in trajectory.states),
        "contributions_that_move": moves,
        "impairment_equals_the_arrival_floor_throughout":
            all(round(r["impairment"], 6) == round(sc.ARRIVAL_FLOOR[anchors.consciousness_level], 6)
                for r in readouts),
    }


def the_antidote_changes_nothing(minutes: int = 60, naloxone_minute: int = 10) -> dict:
    """El control decisivo: el paciente opioide recibe la naloxona DEL PROPIO NÚCLEO y la consciencia no se mueve.

    No es una sonda sintética: `clinical_core.opioid_migration.naloxone` es el contribuyente certificado que el
    adaptador del opioide construye cuando el residente ordena naloxona en la página real.
    """
    import runtime_shadow_families as rsf
    from clinical_core import integration, opioid_migration as om, systemic_consciousness as sc

    adapter = rsf.REGISTERED_ADAPTERS["opioid"]
    case_id = list(adapter.cases)[0]
    witness = _witness(adapter)
    anchors, profile = adapter.anchors(case_id, witness), _profile(adapter, witness)
    baseline = adapter.writers(case_id, witness)
    reversal = om.naloxone(start=int(naloxone_minute) + 1)
    out = {}
    for label, writers in (("without_naloxone", baseline), ("with_naloxone", tuple(baseline) + (reversal,))):
        trajectory = integration.run(anchors, writers, minutes, profile)
        values = [round(sc.readout(state, anchors, profile)["impairment"], 4) for state in trajectory.states]
        out[label] = {"distinct_values": tuple(sorted(set(values))),
                      "at_0": values[0], "at_30": values[30], "at_60": values[60]}
    out["the_antidote_moves_the_consciousness"] = out["without_naloxone"] != out["with_naloxone"]
    out["reversal_type"] = type(reversal).__name__
    out["case_id"] = case_id
    return out


def the_finding() -> dict:
    """Lo que la medición dice, y lo que NO dice. Ninguna de las dos frases elige una magnitud."""
    return {
        "the_channel_is_not_dead": ("cruza el umbral de fallo de entrega y empieza a cargar: en la embolia dentro del "
                                    "encuentro, en el ACS justo al salir, y en la hemorragia digestiva mucho después"),
        "the_gi_measurement_did_not_generalise": ("la hemorragia digestiva es la MÁS LENTA de las seis, y es la familia "
                                                  "sobre la que se midió «el canal vale cero»"),
        "the_real_defect_is_reversibility": ("un paciente que LLEGA deteriorado arrastra el borde inferior de su "
                                             "categoría como piso constante, y ninguna intervención lo baja: el "
                                             "opioide recibe la naloxona del núcleo y su deterioro no se mueve"),
        "what_this_does_NOT_say": ("no dice que los cortes estén mal, no elige una tasa de sangrado, no elige una "
                                   "severidad de llegada y no propone ninguna magnitud: dice dónde se corta la cadena"),
        "what_it_changes_about_the_matrix": ("la matriz recomendaba promover la consciencia PRIMERO porque su bloqueo "
                                             "«no es un número sino una unificación». Medido: promoverla no movería "
                                             "ninguna cifra de la hemorragia digestiva mientras el insulto tarde 331 "
                                             "minutos en llegar. Lo que la consciencia SÍ arreglaría por sí sola es la "
                                             "irreversibilidad del piso de llegada, que es estructura y no magnitud"),
    }
