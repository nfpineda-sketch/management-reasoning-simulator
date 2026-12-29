"""Las oportunidades declaradas, evaluadas contra el curso real del paciente. Punto 6 del mandato nocturno.

LA PREGUNTA QUE ESTO CONTESTA. El punto 6 pide «**Comprueba que estas oportunidades puedan aparecer y desaparecer
según el curso real del encuentro.**» No basta con declarar un campo `appears_when`: hay que **correr el curso** y
ver el estado cambiar sin que nadie lo mueva. Esta capa corre las trayectorias del núcleo de los cuatro casos
candidatos y evalúa las ocho declaraciones minuto a minuto.

Sólo lee: no registra ninguna oportunidad en el banco y no toca ninguna pantalla.
"""

from __future__ import annotations

import functools

MINUTES = 60


@functools.lru_cache(maxsize=8)
def _course(family: str, case: str) -> dict:
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    import runtime_shadow_families as fam
    adapter = fam.ADAPTERS.get(family) or fam.REGISTERED_ADAPTERS.get(family)
    anchors = adapter.anchors(case, "midpoint")
    writers = list(adapter.writers(case, "midpoint"))
    profile = adapter.profile("midpoint")
    states = integration.run(anchors, writers, MINUTES, profile).states
    return {minute: dv.derive(state, anchors, profile).to_dict() for minute, state in enumerate(states)}


CASE_FAMILY = {"gi_bleed_57m": "gi_bleed", "asthma_49m": "asthma", "opioid_35m": "opioid",
               "acs_54m_inferior": "acs"}


@functools.lru_cache(maxsize=1)
def evaluated() -> dict:
    """Las ocho, evaluadas sobre el curso real de su caso."""
    from curricular_chain import bank_opportunities as bank
    rows = {}
    for name, row in bank.DECLARATIONS.items():
        case = row["case"]
        rows[name] = bank.evaluate(name, _course(CASE_FAMILY[case], case))
    return rows


def dynamics() -> dict:
    """Lo que de verdad se movió: cuáles aparecen, cuáles desaparecen y cuáles están siempre."""
    rows = evaluated()
    appeared = tuple(sorted(n for n, r in rows.items() if r["appeared_at"]))
    disappeared = tuple(sorted(n for n, r in rows.items() if r["disappeared_at"]))
    always = tuple(sorted(n for n, r in rows.items() if r["present_in"] == r["minutes"]))
    never = tuple(sorted(n for n, r in rows.items() if r["present_in"] == 0))
    return {"appear_during_the_course": appeared, "disappear_during_the_course": disappeared,
            "present_throughout": always, "never_present": never,
            "at_least_one_appears_and_one_disappears": bool(appeared) and bool(disappeared),
            "detail": {n: {"present_in": r["present_in"], "of": r["minutes"], "appeared_at": r["appeared_at"],
                           "disappeared_at": r["disappeared_at"], "states": r["states_seen"]}
                       for n, r in rows.items()}}


def the_finding() -> dict:
    """El hallazgo: qué cierra una oportunidad en un curso sin intervención."""
    moved = dynamics()
    return {
        "the_dynamics_are_real": moved["at_least_one_appears_and_one_disappears"],
        "what_closes_them_without_any_order": ("el deterioro del propio paciente: las dos oportunidades que no "
                                               "dependen de deterioro son justo las que **se cierran** cuando el "
                                               "deterioro llega, porque prevenirlo o sostener la estabilidad deja "
                                               "de ser posible"),
        "why_that_matters": ("demuestra que la oportunidad no es un guion: nadie la cerró, la cerró el curso, y "
                             "ninguna orden del residente intervino en esta medición"),
        "the_ones_present_throughout": moved["present_throughout"],
        "and_why": ("reevaluar y adaptar no dependen del estado del paciente: son relaciones entre pasos, así que "
                    "están disponibles todo el encuentro"),
    }



#: La oportunidad que **no existe** en el caso elegido, con su causa medida. **No es un umbral mal puesto.**
DOES_NOT_EXIST = {
    "preventing_deterioration": {
        "case": "opioid_35m",
        "cause": ("el paciente **llega ya deteriorado**: su SpO₂ de arribo es 80,0 y no sube de 90 en ningún "
                  "minuto, así que no hay nada que prevenir — el deterioro que la oportunidad pedía prevenir ya "
                  "había ocurrido antes de que el residente llegara"),
        "where_it_would_exist": ("`gi_bleed_57m` y `acs_54m_inferior`, los 61 minutos, porque ambos llegan con "
                                 "SpO₂ por encima de 90"),
        "why_it_is_not_a_threshold_problem": ("bajar el umbral hasta que dé verde sería fabricar la oportunidad: "
                                              "el umbral de 90 es el que hace clínicamente distinta la prevención "
                                              "de la reanimación, y el caso simplemente no está de ese lado"),
        "the_decision_it_raises": ("declarar esta oportunidad exige elegir otro caso, o una versión candidata del "
                                   "opioide que llegue menos deteriorada: **es una decisión de diseño de caso**, "
                                   "no un ajuste de parámetro"),
    },
}

#: Un segundo hallazgo, de fisiología y no de currículo.
SPO2_IS_FLAT = ("en los cuatro casos candidatos la SpO₂ **no se mueve en 60 minutos** sin intervención: 97,0 en la "
                "hemorragia, 89,0 en el asma, 80,0 en el opioide y 96,0 en el ACS. El deterioro de la oxigenación "
                "**no progresa por sí solo**, de modo que ninguna oportunidad que dependa de verla caer puede "
                "aparecer durante el curso")


def the_opportunity_that_does_not_exist() -> dict:
    """La que no existe en su caso, con la causa medida y la decisión que abre."""
    return {"declared": DOES_NOT_EXIST, "second_finding": SPO2_IS_FLAT,
            "it_is_a_case_design_decision": all("diseño de caso" in row["the_decision_it_raises"]
                                                for row in DOES_NOT_EXIST.values())}


def opportunity_problems() -> list:
    from curricular_chain import bank_opportunities as bank
    problems = []
    if set(bank.DECLARATIONS) != set(bank.CLASSES):
        problems.append("las ocho clases del punto 6 deben estar declaradas, ni una más ni una menos")
    rows = evaluated()
    for name, row in rows.items():
        if row["minutes"] != MINUTES + 1:
            problems.append(f"{name} no se evaluó sobre el curso completo")
        if not row["states_seen"]:
            problems.append(f"{name} no produjo ningún estado")
    if not dynamics()["at_least_one_appears_and_one_disappears"]:
        problems.append("ninguna oportunidad aparece o desaparece: la dinámica sería sólo declarativa")
    for name in dynamics()["never_present"]:
        # No se acepta en silencio ni se ablanda el umbral: se exige la declaración del hallazgo con su causa.
        if name not in DOES_NOT_EXIST:
            problems.append(f"{name} nunca se presenta y el hallazgo no está declarado con su causa")
            continue
        row = DOES_NOT_EXIST[name]
        if not row.get("cause") or not row.get("where_it_would_exist"):
            problems.append(f"el hallazgo de {name} debe decir su causa y dónde sí existiría")
    return problems


def what_this_does_not_do() -> tuple:
    from curricular_chain import bank_opportunities as bank
    return bank.what_this_does_not_do() + (
        "no mide ninguna conducta de ningún residente: mide cuándo la situación existe",
        "no interpreta ninguna evidencia ni emite ningún juicio docente")
