"""Enmienda 5 · transversal: los mecanismos cerebrales de FD-A5-04, llevados a las OCHO familias y a los DOS casos GI.

POR QUÉ EXISTE ESTE MÓDULO. FD-A5-04 se midió sobre dos pacientes: el arribo neutro sintético y `gi_bleed_57m`, y su
propio registro lo dice en la §13 («Ninguna de las otras cinco familias … `gi_bleed_72f` **no** se recorrió»). El
mandato pide expresamente ampliar la evaluación a las demás familias y al segundo caso de hemorragia, y **no**
generalizar sin verificar. Esto es esa verificación, y no otra cosa: no cambia ninguna regla, no elige ninguna
variante y no mueve ningún corte.

EL RESULTADO, por delante y sin suavizar: **la variante difusiva de extremo capilar NO generaliza**. Medida sobre el
perfil con el que las ocho familias corren de verdad —ácido-base, con `oxygen_extraction_reserve` 2,5 y
`arrival_delivery_ratio` 0,34—, satura en 1,0 y lleva la categoría observable a **3** en cuatro familias
(`acs`, los dos GI y `pulmonary_embolism`) con la regla `WORST_OF_BOTH`, en pacientes que están alerta. Sobre
`gi_bleed_57m` con el perfil GI-común —reserva 1,0 y entrega de llegada 0,85— la misma variante se comportaba bien.

LA CAUSA, MEDIDA Y NO SUPUESTA, está en el audit: el re-anclaje que divide `arrival_delivery_ratio` por la reserva
deja D idéntica y vuelve **imposible** la extracción que ese índice de entrega implica (hasta 109,3 puntos de
saturación, con un techo aritmético de 100). La variante de extremo capilar lee precisamente esa extracción, así que
hereda la imposibilidad entera. **El problema no es la variante: es que el índice de entrega significa dos cosas
distintas en dos perfiles certificados del mismo caso.**

Lo que de aquí sale, y que es una decisión clínica y no de implementación: la variante de extremo capilar no se puede
evaluar hasta que el índice de entrega tenga UN significado. Eso es la decisión 6 y la decisión 8 a la vez.

LO QUE NO HACE. No edita `clinical_core/`, no toca `test_core_cerebral_oxygen.py` (lo importa), no elige ninguna
variante ni regla, y no mueve ningún corte de la Enmienda 2.
"""
from __future__ import annotations

SWEEP_ID = "CEREBRAL_FAMILY_SWEEP_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
CHOSEN_VARIANT = None
CHOSEN_RULE = None
DECISION_REFERENCE = ("mandato del 2026-12-21, transversal: verificar en varias familias y en los dos casos de "
                      "hemorragia digestiva")

#: El minuto sobre el que se barre. No es un umbral: es un punto del curso en el que las ocho familias ya tienen
#: trayectoria y ninguna ha terminado.
SWEEP_MINUTE = 60


class NotPartOfThisSweep(Exception):
    """Una familia, una variante o una regla que este barrido no representa. Falla cerrado."""


def _with_consciousness(profile):
    """La Enmienda 2 declarada en su testigo central, que es lo que la carga cerebral necesita para leer su rampa."""
    import test_gi_consciousness_candidate as consciousness
    return profile if profile.amendment_2 is not None else consciousness.with_consciousness(profile)


def sweep(*, minute: int = SWEEP_MINUTE, table: dict | None = None) -> dict:
    """La carga cerebral y la categoría de cada familia, con las dos variantes y las tres reglas de composición.

    Nada de esto escribe el `consciousness_level` de nadie: la categoría se deriva con `observable_level`, que es la
    escala del núcleo, para poder decir **si la regla cambiaría la categoría**, que es la pregunta de FD-A5-04.
    """
    import test_core_cerebral_oxygen as cerebral
    import test_core_prior_state_reach as audit
    table = audit.families() if table is None else table
    out = {}
    for family in sorted(table):
        run, anchors, profile = table[family]
        profile = _with_consciousness(profile)
        states = run(anchors, profile)
        state = states[min(int(minute), len(states) - 1)]
        rows = {}
        for variant in cerebral.DIFFUSIVE_VARIANTS:
            for rule in cerebral.CEREBRAL_COMPOSITION_RULES:
                reading = cerebral.cerebral_burden(state, anchors, profile, rule=rule, variant=variant)
                load = float(reading["cerebral_burden"])
                rows[f"{variant}|{rule}"] = {"load": round(load, 6), "level": cerebral.observable_level(load),
                                             "set_by": list(reading["set_by"]),
                                             "parts": dict(reading["parts"])}
        out[family] = {"minute": min(int(minute), len(states) - 1),
                       "arrival_delivery_ratio": round(float(anchors.arrival_delivery_ratio), 10),
                       "extraction_reserve": round(float(profile.oxygen_extraction_reserve), 6),
                       "readings": rows}
    return {"sweep": SWEEP_ID, "minute": int(minute), "families": out,
            "chosen_variant": CHOSEN_VARIANT, "chosen_rule": CHOSEN_RULE,
            "clinically_approved": CLINICALLY_APPROVED}


def where_the_end_capillary_variant_saturates(*, minute: int = SWEEP_MINUTE, table: dict | None = None) -> dict:
    """Las familias en las que la variante de extremo capilar llega a 1,0, que es la categoría 3, y por qué.

    Se devuelve junto a la extracción requerida que el audit mide, porque la una explica la otra: donde la extracción
    pedida pasa de 100 puntos, la saturación de extremo capilar llega a 0 y el déficit difusivo satura.
    """
    import test_core_cerebral_oxygen as cerebral
    import test_core_prior_state_reach as audit
    table = audit.families() if table is None else table
    data = sweep(minute=minute, table=table)
    saturated, rows = [], {}
    for family, row in data["families"].items():
        key = f"{cerebral.END_CAPILLARY_PO2}|{cerebral.WORST_OF_BOTH}"
        reading = row["readings"][key]
        extraction = audit.required_extraction(family, minutes=(row["minute"],), table=table)
        measured = extraction["minutes"][row["minute"]]
        rows[family] = {"end_capillary_worst_of_both": reading["load"], "level": reading["level"],
                        "convective_only": row["readings"][f"{cerebral.END_CAPILLARY_PO2}|"
                                                           f"{cerebral.CONVECTIVE_ONLY}"]["load"],
                        "required_extraction_points": measured["required_extraction_points"],
                        "implied_venous_saturation": measured["implied_venous_saturation"],
                        "physiologically_possible": measured["physiologically_possible"]}
        if reading["load"] >= 1.0:
            saturated.append(family)
    return {"minute": data["minute"], "saturated_families": sorted(saturated), "per_family": rows,
            "says": ("the end-capillary diffusive reading saturates exactly where the delivery index implies an "
                     "extraction no arterial saturation can give: it inherits the re-anchoring, it does not cause it"),
            "chosen_variant": CHOSEN_VARIANT}


def the_two_gi_cases(*, minute: int = SWEEP_MINUTE) -> dict:
    """Los dos casos de hemorragia, uno al lado del otro, que es lo que la §13 de FD-A5-04 dejó sin recorrer."""
    import test_core_prior_state_reach as audit
    table = audit.families()
    both = {case: table[case] for case in ("gi_bleed_57m", "gi_bleed_72f")}
    data = sweep(minute=minute, table=both)
    return {"minute": data["minute"], "families": data["families"],
            "the_second_case_was_not_walked_before": True}


def statement() -> dict:
    import test_core_cerebral_oxygen as cerebral
    return {"sweep": SWEEP_ID, "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "decision_reference": DECISION_REFERENCE, "minute": SWEEP_MINUTE,
            "variants": list(cerebral.DIFFUSIVE_VARIANTS), "rules": list(cerebral.CEREBRAL_COMPOSITION_RULES),
            "chosen_variant": CHOSEN_VARIANT, "chosen_rule": CHOSEN_RULE,
            "finding": ("the end-capillary diffusive variant does NOT generalize off gi_bleed_57m's GI-common "
                        "profile: on the acid-base profile the eight families actually run on, it saturates to "
                        "level 3 in four of them, because the re-anchored delivery index implies an impossible "
                        "extraction")}
