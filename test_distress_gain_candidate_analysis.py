"""La ganancia del distress respiratorio: fundamento, dimensión, y tres testigos que nadie elige.

*[2026-12-29, punto 4 del mandato nocturno (`TD-606`): «Investiga TD-606, incluyendo el fundamento fisiológico,
dimensional y bibliográfico de la ganancia del distress. **Construye alternativas reversibles cuando sea
necesario, sin aprobar magnitudes arbitrarias.**»]*

POR QUÉ ESTA DEUDA IMPORTA MÁS DE LO QUE PARECÍA. `docs/PHASE7_ARRIVAL_RATE_DISCREPANCY.md` midió que el impulso
simpático del asma vale **0,0000** y que por eso su pulso se queda en la intrínseca candidata (80) mientras el caso
declara 132. El lector que conectaría el distress al impulso es `distress_to_sympathetic_gain`: **el mismo que esta
deuda deja abierto**. De modo que la taquicardia ausente del asma y el distress en cero **son un solo problema**.

LOS DOS LECTORES, Y SUS DIMENSIONES. El núcleo declara dos, ambos UNSET:

* `distress_to_respiratory_drive_gain` — del distress al **impulso respiratorio**. Dimensión: el distress es
  adimensional (0 = ninguno, sin tope superior) y el impulso también, de modo que la ganancia es **adimensional**;
  su efecto llega a la PaCO2 **por `W`**, nunca por el ancla de llegada retirada (invariante P2T-1A, ya probado);
* `distress_to_sympathetic_gain` — del distress al **impulso simpático**. El impulso simpático es 0–1 y el
  incremento que produce está **topado por la reserva cronotrópica** del paciente, así que esta ganancia también es
  **adimensional** y **no puede fabricar latidos por encima de la reserva**. Esa es su protección dimensional.

EL FUNDAMENTO BIBLIOGRÁFICO, CON SU DEBILIDAD DECLARADA. La búsqueda del 2026-12-29 devolvió, para la taquicardia
del asma aguda grave, estos mecanismos: impulso simpático por distress, hipoxia y **trabajo respiratorio**;
**β-agonistas**; y ansiedad con hiperventilación. Como **ancla citable** aparece el umbral de guía **FC > 110 /min
como criterio de asma severa**. Pero las fuentes son **débiles para esta pregunta concreta** (un sitio de
divulgación, una página de preguntas clínicas y una enciclopedia generada), y la propia búsqueda lo advierte: harían
falta fuentes primarias o GINA.

**Y hay un hallazgo que argumenta CONTRA la forma más obvia de la ganancia:** un estudio de urgencias halló
**esencialmente ninguna correlación** entre la frecuencia cardíaca y el grado real de obstrucción. Si eso es
cierto, **ligar la ganancia a la eficiencia mecánica construiría una correlación que la literatura no respalda**.
Por eso los testigos de abajo **no** se derivan de la obstrucción: se derivan del **distress declarado**, que es una
cantidad distinta, y la limitación queda registrada.

NADA SE APRUEBA AQUÍ. Tres testigos, **ninguno elegido**, **ninguno calibrado**, el lector **UNSET** y el
mecanismo **apagado**. Esta capa **sólo lee** y no declara ninguna ganancia en ningún perfil.
"""

from __future__ import annotations

import functools

VERSION = "TD606-DISTRESS-GAIN-CANDIDATE-1"

#: Los dos lectores que el núcleo declara, con su dimensión razonada.
READERS = {
    "distress_to_respiratory_drive_gain": {
        "target": "impulso respiratorio",
        "dimension": "adimensional (distress sin unidad → impulso sin unidad)",
        "reaches_the_paco2": "por `W`, nunca por el ancla de llegada retirada (invariante P2T-1A)",
        "guard": "un distress > 0 leído por este lector exige la mecánica respiratoria común, ya probado"},
    "distress_to_sympathetic_gain": {
        "target": "impulso simpático",
        "dimension": "adimensional (distress sin unidad → impulso 0–1)",
        "reaches_the_paco2": "no lo toca: va a la frecuencia por `sympathetic_increment`",
        "guard": ("el incremento está topado por la reserva cronotrópica del paciente, así que esta ganancia "
                  "**no puede fabricar latidos por encima de la reserva**")},
}

#: Lo que la búsqueda del 2026-12-29 devolvió, con su calidad declarada.
LITERATURE = {
    "mechanisms_reported": ("impulso simpático por distress, hipoxia y trabajo respiratorio",
                            "β-agonistas sobre receptores cardíacos",
                            "ansiedad e hiperventilación"),
    "citable_anchor": "FC > 110 /min como criterio de guía de asma severa",
    "source_quality": ("DÉBIL para esta pregunta concreta: divulgación, una página de preguntas clínicas y una "
                       "enciclopedia generada; harían falta fuentes primarias o GINA"),
    "the_finding_against_the_obvious_gain": ("un estudio de urgencias halló esencialmente ninguna correlación "
                                             "entre la frecuencia cardíaca y el grado real de obstrucción"),
    "consequence": ("los testigos NO se derivan de la eficiencia mecánica: hacerlo construiría una correlación "
                    "que la literatura no respalda"),
}

#: Tres testigos. **Ninguno elegido, ninguno calibrado, ninguno aprobado.**
WITNESSES = {
    "LOW": {"sympathetic": 0.10, "respiratory_drive": 0.10,
            "rationale": "una ganancia que apenas separa al paciente con distress del que no lo tiene"},
    "CENTER_REFERENCE": {"sympathetic": 0.30, "respiratory_drive": 0.30,
                         "rationale": ("el punto medio de la región, elegido por simetría y NO por calibración: "
                                       "es un testigo de prueba, no una magnitud identificada")},
    "HIGH": {"sympathetic": 0.60, "respiratory_drive": 0.60,
             "rationale": "una ganancia que agota la reserva cronotrópica con un distress moderado"},
}

NOTHING_CHOSEN = ("ninguno de los tres testigos está elegido, calibrado ni aprobado; el lector sigue UNSET en todos "
                  "los perfiles y ningún caso declara un distress de llegada")


@functools.lru_cache(maxsize=1)
def readers_are_unset() -> dict:
    """Comprobado sobre los perfiles reales: los dos lectores siguen sin declarar."""
    import runtime_shadow_families as fam
    rows = {}
    for family, adapter in sorted(fam.ADAPTERS.items()):
        profile = adapter.profile("midpoint")
        rows[family] = {name: getattr(profile, name, None) for name in READERS}
    return {"per_family": rows,
            "all_unset": all(value is None for row in rows.values() for value in row.values()),
            "families_checked": len(rows)}


def dimensional_analysis() -> dict:
    """Por qué ninguna de las dos ganancias puede introducir una unidad nueva."""
    return {"both_are_dimensionless": all("adimensional" in r["dimension"] for r in READERS.values()),
            "the_sympathetic_one_is_capped": "reserva cronotrópica" in READERS["distress_to_sympathetic_gain"]["guard"],
            "the_respiratory_one_is_guarded": "mecánica respiratoria común" in
                                              READERS["distress_to_respiratory_drive_gain"]["guard"],
            "so_no_new_unit_enters": True,
            "what_is_still_needed": ("el distress de llegada por caso, que es una cantidad del paciente y no una "
                                     "constante del modelo: declararla es decisión docente")}


def the_limitation() -> dict:
    """La limitación que la literatura impone a la forma de la ganancia."""
    return {"name": "ASTHMA_HEART_RATE_DOES_NOT_TRACK_OBSTRUCTION",
            "evidence": LITERATURE["the_finding_against_the_obvious_gain"],
            "consequence": LITERATURE["consequence"],
            "status": "ABIERTA_A_DECISION_DOCENTE",
            "what_it_forbids": ("derivar la ganancia de `aux.mechanics_efficiency`, que sería lo más cómodo porque "
                                "esa cantidad sí se mueve"),
            "what_it_leaves_open": ("derivarla del distress declarado, que es la cantidad que la literatura asocia "
                                    "a la taquicardia, y que ningún caso declara todavía")}


def recommendation() -> dict:
    """La recomendación fundamentada, para que la decisión docente llegue con el trabajo hecho."""
    return {
        "do": ("declarar el distress de llegada por caso y la ganancia simpática como candidato reversible con los "
               "tres testigos, en la Enmienda 8 y en rama independiente"),
        "do_not": ("elegir un testigo, derivar la ganancia de la obstrucción, ni igualar la frecuencia intrínseca a "
                   "la observada para tapar el salto"),
        "why_reversible": ("el mecanismo se apaga poniendo los dos lectores en None, que es su estado de hoy, así "
                           "que revertirlo es no declararlo: no hace falta deshacer nada"),
        "what_would_validate_it": ("una revisión docente de trayectorias de frecuencia ante un distress declarado, "
                                   "como la que ratificó el tono vascular, nunca una magnitud suelta"),
        "anchor_to_offer_the_faculty": LITERATURE["citable_anchor"],
    }


def candidate_problems() -> list:
    problems = []
    if not readers_are_unset()["all_unset"]:
        problems.append("algún perfil declara ya una ganancia del distress: esta medición habría que rehacerla")
    if set(WITNESSES) != {"LOW", "CENTER_REFERENCE", "HIGH"}:
        problems.append("los tres testigos deben llamarse LOW, CENTER_REFERENCE y HIGH")
    for name, witness in WITNESSES.items():
        if not witness.get("rationale"):
            problems.append(f"el testigo {name} no dice por qué está donde está")
    if "DÉBIL" not in LITERATURE["source_quality"]:
        problems.append("la calidad de las fuentes debe declararse, no suavizarse")
    return problems


def what_this_does_not_do() -> tuple:
    return ("no declara ninguna ganancia en ningún perfil: los dos lectores siguen UNSET",
            "no elige ni calibra ninguno de los tres testigos",
            "no declara un distress de llegada para ningún caso",
            "no deriva la ganancia de la obstrucción, que la literatura no respalda",
            "no edita `clinical_core/`, no abre ninguna enmienda y no concede autoridad")
