"""Dónde el residente dice **qué hizo con** el encuadre que el encuentro le entregó.

Punto 6 del mandato del 2026-12-28, que autorizó expresamente las casillas de encuadre, y del anterior: «sin
cuestionario paralelo, distinguiendo contexto, hipótesis, conducta, respuesta, reevaluación y explicación
retrospectiva».

QUÉ FALTABA, EN LAS PALABRAS DEL PROPIO REPOSITORIO
----------------------------------------------------
Dos huecos declarados del currículo dicen, uno por uno, lo que cerraría cada casilla, y los dos dicen lo **mismo**:

* `R1-07·b1`: «No slot of the record carries the resident SAYING they set the handover aside (…) A place in the
  encounter where the resident says what they made of the handover, which is a NEW FIELD of the encounter and not
  only a new record version»;
* `R2-03·b2`: «No slot carries the resident saying so (…) A place in the encounter where the resident says what they
  made of that exposure».

El 2026-12-28, `CT-2` y `CT-3` cerraron la **mitad material** de los dos: lo que el encuentro entrega ya llega al
registro, con procedencia `AUTHORED`, y el léxico lo nombra. La mitad que queda no es de lectura: es que **no hay
dónde** escribir la conducta.

LA DISTINCIÓN QUE EL MANDATO EXIGE NO CONFUNDIR, HECHA ESTRUCTURA
------------------------------------------------------------------
Lo que el encuentro entregó y lo que el residente hizo con ello **no son la misma cosa y no viajan juntos**:

* el **contexto** —la impresión de la entrega, la frase del turno— ya viaja con procedencia `AUTHORED`, porque lo
  escribió el banco o el generador, y ninguna lectura puede contarlo como conducta del residente;
* lo que este módulo captura es **conducta**: las palabras del residente, con su minuto, con la procedencia que el
  repositorio ya usa para las palabras del residente, y **nunca** mezcladas con el texto que se le entregó. La
  captura guarda a qué elemento responde, pero **no copia** el texto del elemento: así una lectura no puede
  presentar el material del caso como si lo hubiera dicho el residente;
* la **reflexión** posterior sigue siendo una tercera fuente, en su propio sitio, y este módulo no la toca.

NO ES UN CUESTIONARIO NUEVO
----------------------------
Dos casillas, **y sólo donde hay algo que responder**: cada una se ofrece únicamente si el encuentro **entregó de
verdad** ese elemento, medido con `encounter_framing.supplied_for` y no declarado. En un caso sin impresión de
entrega la casilla **no existe**; medido sobre el banco congelado, eso es la mayoría. No pregunta si acertó, no
puntúa y no sugiere ninguna conducta.

EL MECANISMO NO SE INVENTA
---------------------------
Es el mismo que `retrospective_capture` (`RC-1`): compuerta apagada por omisión con un solo valor que la abre,
clave propia del evento **al lado** de las que ya existen —nunca dentro de `reasoning`, para que ningún registro
sellado cambie de digesto—, el minuto en que se escribió, y la regla de no sobrescribir lo ya escrito.

LO QUE NO ES. No es puntaje, ni evaluación, ni IA —aquí no se importa ningún proveedor—; no es autoridad clínica,
no toca la fisiología, no declara ninguna oportunidad de observación y no cierra por sí solo ningún hueco del
currículo: cerrar un hueco sigue siendo una decisión docente, y esto sólo pone el sitio donde la evidencia cabría.
"""
from __future__ import annotations

import os
from typing import Any, Mapping

import reasoning_provenance as rp

VERSION = "FC-1"

#: La clave del evento. Al lado de `retrospective_comparison` y de `retrospective`, nunca dentro de `reasoning`.
KEY = "framing_response"

#: La compuerta. Apagada por omisión, un solo valor la abre, cualquier otra cosa falla cerrado.
GATE_VARIABLE = "MRS_FRAMING_CAPTURE"
GATE_ON = "on"

#: La procedencia: palabras del residente sobre lo que él hizo, no el material que se le entregó.
PROVENANCE = rp.STATED

#: La procedencia del material del encuentro, que esta captura **no** reusa y de la que se mantiene separada.
MATERIAL_PROVENANCE = "AUTHORED"

#: Las dos casillas, una por elemento del encuadre, con la pregunta que cada hueco declarado pide **con sus propias
#: palabras**: «what they made of the handover» y «what they made of that exposure».
QUESTIONS = {
    "HANDOVER_IMPRESSION": {
        "en": "The handover gave you an impression of this patient. What did you make of it?",
        "es": "La entrega te dio una impresión de este paciente. ¿Qué hiciste con ella?",
        "closes_half_of": "R1-07·b1",
        "asks_for": "THE_RESIDENTS_OWN_CONDUCT_NOT_THE_MATERIAL_THEY_WERE_GIVEN",
    },
    "RECENT_CASE_CONTEXT": {
        "en": "Your shift included the exposure described above. What did you make of it here?",
        "es": "Tu turno incluyó la exposición descrita arriba. ¿Qué hiciste con ella en este paciente?",
        "closes_half_of": "R2-03·b2",
        "asks_for": "THE_RESIDENTS_OWN_CONDUCT_NOT_THE_MATERIAL_THEY_WERE_GIVEN",
    },
}

#: Lo que la ayuda puede decir: qué es la categoría y nada de este paciente. La misma regla que `reasoning_questions`
#: se impuso el 2026-09-23 y que `retrospective_capture` conserva.
HELP = {
    "en": "Your own words. Nothing here is scored, and there is no expected answer.",
    "es": "Tus propias palabras. Nada de esto se puntúa y no hay una respuesta esperada.",
}

NOT_GRANTED = ("una oportunidad de observación declarada", "el cierre de un hueco del currículo", "un puntaje",
               "una evaluación", "autoridad clínica", "IA", "el piloto con residentes")


def question_text(element: str, language: str = "en") -> str:
    """El texto candidato de la casilla, en el idioma de lectura. Está escrito en los dos y no se traduce aquí.

    El texto es el que la decisión docente del 2026-12-28 autorizó; no pasa por el catálogo de la aplicación porque
    no es un rótulo de la aplicación sino la pregunta misma, y cambiarla es una decisión docente, no una traducción.
    """
    pregunta = QUESTIONS.get(str(element))
    if pregunta is None:
        raise ValueError(f"{element!r} no es un elemento del encuadre")
    return str(pregunta.get(str(language or "en").lower()) or pregunta["en"])


def gate_is_open(env: Mapping | None = None) -> bool:
    """Si la compuerta está abierta. Falla cerrado ante cualquier valor que no sea exactamente el declarado."""
    source = os.environ if env is None else env
    return str(dict(source).get(GATE_VARIABLE, "")).strip().lower() == GATE_ON


def offered_for(framing: Mapping | None, env: Mapping | None = None) -> tuple:
    """Qué casillas se ofrecen en este encuentro: **sólo** las de los elementos que de verdad se entregaron.

    Con la compuerta cerrada, ninguna. Sin encuadre, ninguna. Con un elemento que el encuentro no entregó, tampoco:
    no se pregunta qué hizo alguien con algo que nunca recibió.
    """
    if not gate_is_open(env) or not framing:
        return ()
    import encounter_framing as ef
    ofrecidas = []
    for elemento in (ef.HANDOVER_IMPRESSION, ef.RECENT_CASE_CONTEXT):
        leido = ef.supplied_for(framing, elemento)
        if leido and leido.get("supplied"):
            ofrecidas.append(elemento)
    return tuple(ofrecidas)


def record(entry: dict, element: str, words: str, minute: int, env: Mapping | None = None) -> dict:
    """Escribe la respuesta del residente en el evento. No sobrescribe lo ya escrito y falla cerrado.

    Guarda **a qué** elemento responde y **no** el texto del elemento: una lectura no puede así presentar el
    material del caso como si lo hubiera dicho el residente.
    """
    if not gate_is_open(env):
        return entry
    if element not in QUESTIONS:
        raise ValueError(f"elemento de encuadre desconocido: {element!r}")
    texto = str(words or "").strip()
    if not texto:
        return entry
    escrito = dict(entry.get(KEY) or {})
    if element in escrito:
        return entry
    escrito[element] = {"words": texto, "written_at_minute": int(minute), "provenance": PROVENANCE,
                        "version": VERSION, "answers": element,
                        "is_not": "THE_MATERIAL_THE_ENCOUNTER_SUPPLIED"}
    entry[KEY] = escrito
    return entry


def responses_of(entry: Mapping | None) -> dict:
    """Lo escrito en un evento, o vacío. Una lectura nunca escribe."""
    return dict(dict(entry or {}).get(KEY) or {})


def reading(entry: Mapping | None, framing: Mapping | None = None) -> dict:
    """Las dos mitades, **separadas y nombradas**: el material que el encuentro entregó y lo que el residente dijo.

    Que estén en el mismo diccionario no las mezcla: cada una lleva su procedencia, y hay una prueba que comprueba
    que el texto del material nunca aparece bajo la conducta.
    """
    import encounter_framing as ef
    respuestas = responses_of(entry)
    filas = []
    for elemento in (ef.HANDOVER_IMPRESSION, ef.RECENT_CASE_CONTEXT):
        material = ef.supplied_for(framing, elemento) if framing else None
        dicho = respuestas.get(elemento)
        filas.append({
            "element": elemento,
            "material": None if not material else {"text": material.get("text"),
                                                   "provenance": MATERIAL_PROVENANCE,
                                                   "is": "WHAT_THE_ENCOUNTER_SUPPLIED"},
            "conduct": None if not dicho else {"words": dicho.get("words"),
                                               "written_at_minute": dicho.get("written_at_minute"),
                                               "provenance": dicho.get("provenance"),
                                               "is": "WHAT_THE_RESIDENT_SAID_THEY_MADE_OF_IT"},
        })
    return {"version": VERSION, "rows": tuple(filas),
            "what_this_is_not": ("Ni un puntaje ni una oportunidad declarada: que una casilla esté vacía no es un "
                                 "desempeño insuficiente, y que esté llena no demuestra la competencia.")}
