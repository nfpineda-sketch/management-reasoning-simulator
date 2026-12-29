"""Dónde el residente dice que **decidió no intervenir**, y por qué.

Apartado 8 del mandato del 2026-12-29, que autoriza «campos nuevos de captura cuando aporten evidencia que no exista
en otros campos y **no conviertan el encuentro en un cuestionario paralelo**», y que aprueba «decidir no intervenir»
entre las siete oportunidades educativas contextuales.

POR QUÉ ÉSTA Y NO LAS OTRAS DOS SIN CAMPO
-------------------------------------------
De las siete oportunidades, tres no tienen campo en el registro y una cuarta —adaptar el manejo— no debe tenerlo
porque es una relación entre pasos. De las tres, **sólo ésta** pasa los dos filtros del mandato, y la medición está
en `curricular_chain.contextual_opportunities.CAPTURE_VERDICT`:

* **su evidencia no está en ningún otro campo**, y es más débil que un campo flojo: es la **ausencia** de uno. Un
  turno sin órdenes es compatible con haber decidido no intervenir y con no haber hecho nada, y `action.orders` ya
  está declarado débil para razonamiento (`curricular_behaviors.WEAK_FOR_REASONING`). La ausencia de un campo flojo
  no es evidencia de nada;
* **su ocasión se mide sin un gramo de juicio clínico**: un turno que movió el reloj y no ordenó nada. No hace
  falta declarar qué es «estable» ni suponer nada del paciente;
* y por eso **no es un cuestionario**: en un turno con órdenes la casilla no existe.

Reconocer estabilidad y expresar incertidumbre quedan **declaradas como huecos con su razón**, cada una con lo que
haría falta para decidirlas: la primera necesita un criterio clínico de estabilidad que nadie ha declarado; la
segunda se ofrecería en todos los turnos, porque cualquier decisión puede ser incierta, y eso es exactamente el
cuestionario paralelo que el mandato prohíbe.

LA OTRA PROHIBICIÓN DEL MANDATO, QUE ESTE MÓDULO NO PUEDE ROMPER
------------------------------------------------------------------
«No uses la reflexión posterior para atribuir retrospectivamente una comprensión no registrada durante el
encuentro.» Esta casilla se ofrece **dentro** del encuentro, en el turno mismo, y guarda el minuto en que se
escribió; no es la revisión posterior y no se mezcla con ella. Su procedencia es la que el repositorio ya usa para
las palabras que el residente escribe al decidir, no la de la reflexión.

Y «la evidencia de ejecución no demuestra por sí sola razonamiento o comprensión»: por eso lo que esta casilla
registra **no** se cuenta como una orden ni como su ausencia. Lo que queda registrado es que el residente lo dijo,
con sus palabras; qué dicen esas palabras lo lee una persona.

EL MECANISMO NO SE INVENTA
---------------------------
Es el mismo de `retrospective_capture` (`RC-1`) y `framing_capture` (`FC-1`): compuerta apagada por omisión con un
solo valor que la abre, clave propia del evento **al lado** de las que ya existen —nunca dentro de `reasoning`, para
que ningún registro sellado cambie de digesto—, el minuto en que se escribió, la regla de no sobrescribir lo ya
escrito, y una negativa con su razón medible en vez de un «todavía no» genérico.

LO QUE NO ES. No es un puntaje, no es una evaluación, no pregunta si acertó y no sugiere ninguna conducta: no hay
respuesta esperada. No declara ninguna oportunidad de observación —eso sigue siendo firma docente— y no cierra por
sí solo ningún hueco del currículo. No es IA: aquí no se importa ningún proveedor. No toca la fisiología, ninguna
autoridad ni la puntuación. Con la compuerta cerrada no se ofrece nada, no se escribe nada y ninguna lectura cambia.
"""
from __future__ import annotations

import os
from typing import Any, Mapping, Sequence

import reasoning_provenance as rp

VERSION = "NI-1"

#: La clave del evento. Al lado de `retrospective_comparison` y `framing_response`, nunca dentro de `reasoning`:
#: añadirla a `reasoning_provenance.SLOTS` haría crecer `clinical_trace.RESIDENT_SLOTS` y movería el digesto de
#: todos los registros ya sellados.
KEY = "non_intervention"

#: La compuerta. Apagada por omisión y con un solo valor que la abre: cualquier otro valor falla cerrado.
GATE_VARIABLE = "MRS_NON_INTERVENTION_CAPTURE"
GATE_ON = "on"

#: La procedencia: palabras que el residente escribe **al decidir**, dentro del encuentro. No es la reflexión
#: posterior y no se inventa una procedencia nueva.
PROVENANCE = rp.STATED

#: La oportunidad que esta casilla puede dejar registrada, con su identificador en la declaración de las siete.
OPPORTUNITY = "DECIDE_NOT_TO_INTERVENE"

#: LA ÚNICA PREGUNTA. Una, sobre el turno en curso, y sólo donde hay algo que responder. Pide la conducta del
#: residente —qué decidió—, nunca un juicio sobre el paciente ni una justificación que el encuentro vaya a evaluar.
QUESTION = ("You ordered nothing this turn. Was that a decision, and what is it?")
QUESTION_ES = ("Este turno no lleva ninguna orden. ¿Fue una decisión, y cuál?")

#: La ayuda dice qué es la categoría y nada de este paciente: no nombra ningún hallazgo, no insinúa ningún
#: diagnóstico y no dice qué conducta sería la correcta. Es la misma regla que `reasoning_questions` se impuso el
#: 2026-09-23 y que las dos capturas anteriores conservan.
HELP = ("In your own words. Leaving it blank is an answer too, and nothing here is scored: the record keeps what "
        "you wrote and when. There is no expected answer.")
HELP_ES = ("Con tus palabras. Dejarlo en blanco también es una respuesta, y nada de esto se puntúa: el registro "
           "conserva lo que escribiste y cuándo. No hay una respuesta esperada.")

#: Lo que acompaña SIEMPRE a una captura, se lea donde se lea.
CAVEAT = ("Estas palabras las escribió el residente DURANTE el turno que no llevó ninguna orden, y el registro "
          "guarda ese minuto. No son la reflexión posterior y no se mezclan con ella. Que la decisión de no "
          "intervenir fuera correcta no está aquí: aquí está que la dijo.")

#: Y lo que acompaña a su AUSENCIA, que es lo que más fácil se lee mal.
ABSENCE_CAVEAT = ("Una casilla vacía no es un desempeño insuficiente ni una omisión demostrada: es que no hay "
                  "evidencia, que es justo lo que había antes de que la casilla existiera.")

#: Por qué una captura no se escribe. Cada una es una condición medible sobre el propio evento, y la primera que se
#: cumple es la que se devuelve: ninguna es genérica.
GATE_CLOSED = "THE_GATE_IS_CLOSED_SO_NOTHING_IS_OFFERED_AND_NOTHING_IS_WRITTEN"
NOTHING_WRITTEN = "THE_RESIDENT_WROTE_NOTHING_SO_NOTHING_IS_RECORDED"
ALREADY_WRITTEN = "THIS_TURN_ALREADY_CARRIES_A_CAPTURE_AND_THE_FIRST_HAND_STANDS"
THERE_WERE_ORDERS = "THIS_TURN_CARRIED_ORDERS_SO_THERE_IS_NO_NON_INTERVENTION_TO_RECORD"
THE_CLOCK_DID_NOT_MOVE = "THIS_TURN_DID_NOT_ADVANCE_THE_CLOCK_SO_NO_TIME_PASSED_WITHOUT_AN_ORDER"
NOT_PLACEABLE = "THE_RECORD_WOULD_NOT_SAY_WHEN_THESE_WORDS_WERE_WRITTEN"

REFUSALS: tuple = (GATE_CLOSED, NOTHING_WRITTEN, ALREADY_WRITTEN, THERE_WERE_ORDERS, THE_CLOCK_DID_NOT_MOVE,
                   NOT_PLACEABLE)

REFUSAL_MEANING: dict = {
    GATE_CLOSED: "la compuerta está apagada: con ella cerrada el encuentro es el del árbol base, carácter a carácter.",
    NOTHING_WRITTEN: "no escribió nada, y una casilla vacía no se guarda como si fuera una respuesta.",
    ALREADY_WRITTEN: "ya hay una captura en este turno, y la primera mano queda.",
    THERE_WERE_ORDERS: "el turno llevó órdenes: no hay una no-intervención de la que hablar.",
    THE_CLOCK_DID_NOT_MOVE: ("el turno no movió el reloj, así que no pasó tiempo sin orden: un turno de "
                              "aclaración no es una decisión de no intervenir."),
    NOT_PLACEABLE: "sin minuto, el registro no podría decir cuándo se escribieron estas palabras.",
}

NOT_GRANTED = ("una oportunidad de observación declarada", "el cierre de un hueco del currículo", "un puntaje",
               "una evaluación", "autoridad clínica", "IA", "el piloto con residentes")


class CaptureRefused(ValueError):
    """Una captura que este módulo no escribe, con la razón exacta por la que no la escribe."""


def enabled(environ: Mapping | None = None) -> bool:
    """Si la compuerta está abierta. Apagada por omisión; sólo `on` la abre; cualquier otro valor falla cerrado."""
    source = os.environ if environ is None else environ
    return str(dict(source).get(GATE_VARIABLE, "")).strip().lower() == GATE_ON


def question_text(language: str = "en") -> str:
    """El texto de la casilla. Está escrito en los dos idiomas y no se traduce aquí: cambiarlo es docente."""
    return QUESTION_ES if str(language or "en").lower().startswith("es") else QUESTION


def ordered_nothing(entry: Mapping | None) -> bool:
    """Si este turno no llevó ninguna orden, leído del libro de órdenes del propio evento y de nada más."""
    return not list(dict(entry or {}).get("orders") or ())


def clock_moved(entry: Mapping | None) -> bool:
    """Si el turno movió el reloj: hay minuto de decisión y minuto de respuesta, y el segundo es posterior.

    Un turno que no mueve el reloj no es una decisión de no intervenir: el propio repositorio ya tiene nombre para
    eso, el no-op de aclaración (`FD-FINALPILOT-01`), y confundirlos registraría como conducta lo que es una
    pregunta.
    """
    datos = dict(entry or {})
    inicio, fin = datos.get("decision_time_min"), datos.get("response_time_min")
    if inicio is None or fin is None:
        return False
    try:
        return int(fin) > int(inicio)
    except (TypeError, ValueError):
        return False


def captured(entry: Mapping | None) -> dict | None:
    """La captura de este evento, o `None`. Nunca se adivina a partir de otra casilla."""
    found = dict(entry or {}).get(KEY)
    return dict(found) if isinstance(found, Mapping) and found else None


def offered_for(entry: Mapping | None, environ: Mapping | None = None) -> bool:
    """Si la casilla se ofrece en este turno. Con la compuerta cerrada, nunca."""
    if not enabled(environ):
        return False
    return ordered_nothing(entry) and clock_moved(entry) and captured(entry) is None


def pending_for(entries: Sequence[Mapping], environ: Mapping | None = None) -> int | None:
    """El índice del único turno que hoy puede recibir la casilla, o `None`.

    Uno solo, el más reciente que la admite, por la misma razón que las dos capturas anteriores: ofrecer varias a la
    vez convertiría el encuentro en un cuestionario.
    """
    if not enabled(environ):
        return None
    filas = list(entries or ())
    for indice in range(len(filas) - 1, -1, -1):
        if offered_for(filas[indice], environ):
            return indice
    return None


def why_not(entry: Mapping | None, text: Any, minute: Any, environ: Mapping | None = None) -> str | None:
    """La razón por la que esta captura no se escribe, o `None` si se puede escribir. Medible, nunca genérica."""
    if not enabled(environ):
        return GATE_CLOSED
    if not str(text or "").strip():
        return NOTHING_WRITTEN
    if captured(entry):
        return ALREADY_WRITTEN
    if not ordered_nothing(entry):
        return THERE_WERE_ORDERS
    if not clock_moved(entry):
        return THE_CLOCK_DID_NOT_MOVE
    if minute is None:
        return NOT_PLACEABLE
    return None


def record(entry: dict, text: Any, *, minute: Any, environ: Mapping | None = None) -> dict:
    """Escribe la captura en el evento y la devuelve, o levanta `CaptureRefused` con la razón exacta.

    Sólo lo que el residente escribió, tal como lo escribió, con el minuto en que lo escribió, los dos minutos del
    turno y la pregunta que tenía delante. Nada más: ni una clasificación, ni un juicio, ni una cifra.
    """
    refused = why_not(entry, text, minute, environ)
    if refused is not None:
        raise CaptureRefused(refused)
    found = {
        "text": str(text).strip(),
        "written_at_min": int(minute),
        "decision_time_min": dict(entry).get("decision_time_min"),
        "response_time_min": dict(entry).get("response_time_min"),
        "question": QUESTION,
        "opportunity": OPPORTUNITY,
        "provenance": PROVENANCE,
        "version": VERSION,
        "is_not": "AN_ORDER_AND_NOT_THE_ABSENCE_OF_ONE",
    }
    entry[KEY] = dict(found)
    return dict(found)


def captures(entries: Sequence[Mapping]) -> list:
    """Cada captura del encuentro, con el índice del evento que la lleva. Una lectura nunca escribe."""
    found = []
    for indice, entry in enumerate(entries or ()):
        item = captured(entry)
        if item is not None:
            found.append({**item, "event_index": indice})
    return found


def reading(entries: Sequence[Mapping], environ: Mapping | None = None) -> dict:
    """Lo que el encuentro lleva de esta casilla, con su advertencia y con la de su ausencia.

    Los turnos sin orden que **no** llevan captura se cuentan y se nombran, porque es la cifra que dice de qué
    tamaño es el hueco; y va con la advertencia de que un hueco no es un desempeño insuficiente.
    """
    filas = list(entries or ())
    escritas = captures(filas)
    sin_orden = [indice for indice, entry in enumerate(filas)
                 if ordered_nothing(entry) and clock_moved(entry)]
    return {
        "schema": "non_intervention_capture_v1", "version": VERSION,
        "gate_open": enabled(environ),
        "captures": escritas,
        "turns_without_an_order_that_advanced_the_clock": tuple(sin_orden),
        "of_those_without_a_capture": tuple(indice for indice in sin_orden
                                            if captured(filas[indice]) is None),
        "caveat": CAVEAT, "absence_caveat": ABSENCE_CAVEAT,
        "opportunity": OPPORTUNITY,
        "what_this_is_not": ("Ni un puntaje, ni una evaluación, ni una oportunidad declarada. Que la casilla esté "
                             "llena no demuestra la competencia, y que esté vacía no demuestra su falta."),
    }
