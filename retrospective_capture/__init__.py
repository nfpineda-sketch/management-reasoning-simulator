"""Dónde el residente dice QUÉ VIO después de intervenir y cómo lo compara con lo que había dicho que pasaría.

Los pasos 6 y 7 de la secuencia del encargo docente del 2026-12-22 son los únicos que hoy no tienen dónde vivir.
La medición está en `test_retrospective_capture_analysis.py` y es la que manda este módulo; lo que aquí se declara
es la consecuencia de esa medición, y nada más:

* de las **cuatro** preguntas que el encuentro pone en pantalla mientras corre, **ninguna** pregunta por lo que ya
  pasó (`reasoning_questions.QUESTIONS`, clasificadas por el propio clasificador del repositorio: tres piden lo que
  se haría después y una no la clasifica el léxico);
* de las **cuatro** de la revisión posterior, **una** mira atrás, pero se escribe con el encuentro ya cerrado, que
  es otra fuente y otro momento;
* así que lo que el residente observó sólo queda registrado cuando lo escribe **dentro de una casilla que pedía
  otra cosa** (`TD-332`).

ESTE MÓDULO NO AÑADE UNA SEGUNDA PREGUNTA A NINGUNA QUE YA EXISTA. Añade **una**, y a cambio la lectura de los
pasos 6 y 7 deja de ser una lectura de la casilla de la expectativa de la decisión nueva: donde hay captura, la
lectura parásita queda **sustituida** y viaja declarada como sustituida, no sumada.

EL MECANISMO YA EXISTÍA Y NO SE INVENTA OTRO. `urgent_interventions.record_retrospective` (decisión docente 12 del
2026-09-25) ya escribe dentro del encuentro unas palabras posteriores sobre una decisión anterior, con el minuto en
que se escribieron y con el origen `retrospective`, y nunca como razonamiento mostrado cuando se tomó la decisión.
Lo que a ese mecanismo le falta no es la forma: es una casilla donde quepa la observación, y la ocasión de
ofrecerla después de cualquier decisión cuya respuesta ya llegó, no sólo después de una maniobra urgente. Este
módulo reusa su idioma entero —el origen, el minuto escrito, la regla de no sobrescribir lo ya escrito— y no toca
`reasoning_provenance.SLOTS`: la captura vive en su propia clave del evento, al lado de `entry["retrospective"]`,
así que **ningún registro ya sellado cambia de digesto** y `clinical_trace` lee exactamente lo que leía.

COMPUERTA REVERSIBLE Y APAGADA POR OMISIÓN. `MRS_RETROSPECTIVE_COMPARISON=on` es lo único que la abre; cualquier
otro valor, y la ausencia de la variable, la dejan cerrada. Con la compuerta cerrada no se dibuja nada, no se
escribe nada y ninguna lectura cambia.

LO QUE NO ES. No es un puntaje, no es una evaluación y no es una pregunta sobre si acertó: el registro conserva lo
que escribió y cuándo, y qué dicen esas palabras lo lee una persona. No decide si la observación coincidió con la
expectativa —eso no está en el registro—. No es IA: aquí no se importa ningún proveedor ni se llama a ningún
modelo. No es autoridad clínica, no cambia la fisiología y no toca la puntuación.

Hoja, a propósito: lo leen la aplicación, la capa de análisis y las pruebas, y un módulo sin dependencias evita que
esos tres tengan que atravesar Streamlit para ponerse de acuerdo en una palabra. La única dependencia es
`reasoning_provenance`, que es la otra hoja del mismo asunto.
"""
from __future__ import annotations

import os
from typing import Any, Mapping, Sequence

import reasoning_provenance as rp

VERSION = "RC-1"

#: La clave del evento donde vive la captura. Al lado de `entry["retrospective"]`, nunca dentro de `reasoning`:
#: añadirla a `reasoning_provenance.SLOTS` haría crecer `clinical_trace.RESIDENT_SLOTS` y movería el digesto de
#: todos los registros ya sellados.
KEY = "retrospective_comparison"

#: La compuerta. Apagada por omisión y con un solo valor que la abre: cualquier otra cosa falla cerrado.
GATE_VARIABLE = "MRS_RETROSPECTIVE_COMPARISON"
GATE_ON = "on"

#: Lo que la revisión posterior enumera para componer `decision-{n}`, en las palabras de la propia aplicación
#: (`app._reflect_compare_items`: `execution_status` en `{"executed", "terminal_locked"}`). La regla vive aquí para
#: que la lectura no tenga que importar `app`, que arrastra Streamlit (`TD-330`).
EXECUTED_STATUSES: tuple = ("executed", "terminal_locked")

#: El origen de estas palabras, en la palabra que el repositorio ya usa para unas palabras escritas después de que
#: la decisión corriera. No se inventa una séptima.
PROVENANCE = rp.RETROSPECTIVE

#: LA ÚNICA PREGUNTA QUE ESTE MÓDULO AÑADE. Una, sobre un solo momento —el de después de la orden—, y por eso no es
#: la pregunta que pide dos cosas a la vez: las dos mitades (qué viste, cómo se compara) son del mismo momento y la
#: segunda no se puede responder sin la primera, mientras que `priority_trigger` pide un hallazgo pasado y un paso
#: siguiente, que son dos momentos. El propio clasificador del repositorio (`question_tense`) la lee como
#: `ASKS_ABOUT_WHAT_ALREADY_HAPPENED`.
QUESTION = ("What did you observe after your last order, and how does it compare with what you had said would "
            "happen?")
QUESTION_ES = ("¿Qué observaste después de tu última orden, y cómo se compara con lo que habías dicho que "
               "pasaría?")

#: La ayuda dice qué es la categoría y nada de este paciente: no nombra ningún hallazgo que el residente no haya
#: mencionado, no insinúa ningún diagnóstico y no dice qué conducta sería la correcta. Es la misma regla que
#: `reasoning_questions` se impuso el 2026-09-23.
HELP = ("What you saw after that order, in your own words, and how it sits against what you had said would "
        "happen. There is no right answer here and nothing here goes into any count: the record keeps what you "
        "wrote and when.")
HELP_ES = ("Lo que viste después de esa orden, con tus palabras, y cómo queda frente a lo que habías dicho que "
           "pasaría. Aquí no hay respuesta correcta y nada de esto entra en ningún conteo: el registro conserva "
           "lo que escribiste y cuándo.")

#: Lo que acompaña SIEMPRE a una captura, se lea donde se lea.
CAVEAT = ("Estas palabras se escribieron DESPUÉS de que la respuesta estuviera delante, sobre la decisión que "
          "nombran, y el registro guarda ese minuto. No son el razonamiento que mostró al decidir y no se mezclan "
          "con él. Que la observación coincidiera o no con la expectativa no está aquí: aquí está lo que escribió.")

#: Por qué una captura no se escribe. Cada una es una condición medible sobre el propio evento, y la primera que se
#: cumple es la que se devuelve: ninguna es genérica.
NOTHING_WRITTEN = "THE_RESIDENT_WROTE_NOTHING_SO_NOTHING_IS_RECORDED"
ALREADY_WRITTEN = "THIS_DECISION_ALREADY_CARRIES_A_CAPTURE_AND_THE_FIRST_HAND_STANDS"
NOT_EXECUTED = "THE_ENGINE_DID_NOT_RUN_THIS_TURN_SO_NO_DECISION_WAS_TAKEN_TO_LOOK_BACK_AT"
NO_RESPONSE_YET = "THIS_DECISION_HAS_NO_RESPONSE_MINUTE_SO_THERE_IS_NOTHING_TO_COMPARE_WITH"
NOT_PLACEABLE = "THE_RECORD_WOULD_NOT_SAY_WHEN_THESE_WORDS_WERE_WRITTEN"
TOO_EARLY = "WRITTEN_BEFORE_THE_RESPONSE_WAS_ON_SCREEN"
NO_DECISION_NUMBER = "THIS_TURN_IS_NOT_ONE_OF_THE_DECISIONS_THE_REVIEW_ENUMERATES"
REFUSALS: tuple = (NOTHING_WRITTEN, ALREADY_WRITTEN, NOT_EXECUTED, NO_RESPONSE_YET, NOT_PLACEABLE, TOO_EARLY,
                   NO_DECISION_NUMBER)


class CaptureRefused(ValueError):
    """Una captura que este módulo no escribe, con la razón exacta por la que no la escribe."""


def enabled(environ: Mapping | None = None) -> bool:
    """Si la compuerta está abierta. Apagada por omisión; sólo `on` la abre; cualquier otro valor falla cerrado."""
    source = os.environ if environ is None else environ
    return str(source.get(GATE_VARIABLE, "")).strip().lower() == GATE_ON


def executed(entry: Mapping | None) -> bool:
    """Si la aplicación cuenta este turno entre las decisiones que la revisión enumera."""
    return str((entry or {}).get("execution_status") or "") in EXECUTED_STATUSES


def decision_number(entries: Sequence[Mapping], index: int) -> int | None:
    """El número con el que la revisión nombra esta decisión, o `None` si no es una de ellas.

    Es la MISMA regla que compone `decision-{n}`: enumerar, desde 1, los eventos que se ejecutaron. No es el número
    del paso del registro, y en un encuentro donde algún turno no corrió los dos números no coinciden (`TD-330`).
    """
    found = 0
    for position, entry in enumerate(entries or ()):
        if not executed(entry):
            continue
        found += 1
        if position == int(index):
            return found
    return None


def captured(entry: Mapping | None) -> dict | None:
    """La captura de este evento, o `None`. Nunca se adivina a partir de otra casilla."""
    found = (entry or {}).get(KEY)
    return dict(found) if isinstance(found, Mapping) and found else None


def pending_for(entries: Sequence[Mapping], now_min: Any) -> int | None:
    """El índice de la decisión que hoy puede recibir una captura, o `None`.

    La última que corrió, cuyo minuto de respuesta ya pasó y que todavía no lleva captura. Es la misma forma que
    `urgent_interventions.awaiting_explanation`: se mira hacia atrás y se devuelve una sola, porque pedir varias a
    la vez convertiría el encuentro en un cuestionario.
    """
    rows = list(entries or ())
    for index in range(len(rows) - 1, -1, -1):
        entry = rows[index]
        response = entry.get("response_time_min")
        if not executed(entry) or response is None or captured(entry) or now_min is None:
            continue
        if int(response) <= int(now_min):
            return index
    return None


def why_not(entries: Sequence[Mapping], index: int, text: Any, minute: Any) -> str | None:
    """La razón por la que esta captura no se escribe, o `None` si se puede escribir. Medible, nunca genérica."""
    rows = list(entries or ())
    entry = rows[int(index)] if 0 <= int(index) < len(rows) else {}
    if not str(text or "").strip():
        return NOTHING_WRITTEN
    if captured(entry):
        return ALREADY_WRITTEN
    if not executed(entry):
        return NOT_EXECUTED
    if minute is None:
        return NOT_PLACEABLE
    response = entry.get("response_time_min")
    if response is None:
        return NO_RESPONSE_YET
    if int(minute) < int(response):
        return TOO_EARLY
    if decision_number(rows, index) is None:
        return NO_DECISION_NUMBER
    return None


def record(entries: Sequence[Mapping], index: int, text: Any, *, minute: Any) -> dict:
    """Escribe la captura en ese evento y la devuelve, o levanta `CaptureRefused` con la razón exacta.

    Sólo lo que el residente escribió, tal como lo escribió, con el minuto en que lo escribió, el minuto de la
    decisión de la que habla, el número con el que la revisión la nombra y la pregunta que tenía delante. Nada
    más: ni una clasificación, ni un juicio, ni una cifra.
    """
    refused = why_not(entries, index, text, minute)
    if refused is not None:
        raise CaptureRefused(refused)
    rows = list(entries or ())
    entry = rows[int(index)]
    found = {
        "about_decision": decision_number(rows, index),
        "step": int(index) + 1,
        "written_at_min": int(minute),
        "decision_time_min": entry.get("decision_time_min"),
        "response_time_min": entry.get("response_time_min"),
        "question": QUESTION,
        "text": str(text).strip(),
        "provenance": PROVENANCE,
        "version": VERSION,
    }
    entry[KEY] = dict(found)
    return dict(found)


def captures(entries: Sequence[Mapping]) -> list:
    """Cada captura del encuentro, con el índice del evento que la lleva. Sin reescribir ninguna."""
    found = []
    for index, entry in enumerate(entries or ()):
        item = captured(entry)
        if item is not None:
            found.append({**item, "event_index": index})
    return found
