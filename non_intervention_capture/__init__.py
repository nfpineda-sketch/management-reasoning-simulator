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

`NI-2` (2027-01-01, `TD-2700`): LA OCASIÓN, CORREGIDA CONTRA EL ENCUENTRO REAL
-------------------------------------------------------------------------------
`NI-1` definía la ocasión como «un turno que movió el reloj y no ordenó nada», y esa regla se probó contra tres
eventos escritos a mano. Medida sobre la página real (`test_non_intervention_occasion_analysis.py`, con `AppTest`),
selecciona **lo contrario de lo que su nombre dice**:

* los turnos que la cumplen son **sólo** los de información —una pregunta de historia, una exploración—, que son las
  dos únicas rutas por las que el reloj avanza sin libro de órdenes (`app.spend_clinical_time`, un escritor, dos
  etiquetas), y son turnos en los que el residente **sí** hizo algo;
* **ninguna** de las cuatro maneras en que un residente dice que no va a intervenir la cumple: el lector congelado
  las convierte en **una** orden de clase `reassessment` con `timing.wait` cierto y ninguna terapéutica.

Cableada tal cual, la casilla habría preguntado «You ordered nothing this turn. Was that a decision, and what is
it?» justo después de que el residente pasara dos minutos tomando la historia: una atribución que el apartado 28
prohíbe, producida por la regla y no por la pantalla.

LA CORRECCIÓN NO INVENTA NINGÚN CRITERIO CLÍNICO. Las dos condiciones nuevas son hechos del propio registro: la
etiqueta `execution_status == "information"` que escribe el único escritor de turnos sin libro de órdenes, y la
bandera `timing.wait` que escribe el lector congelado. No hace falta declarar qué es «estable» ni suponer nada del
paciente, que era justo el filtro que `RECOGNIZE_STABILITY` no pasa.

`ordered_nothing` Y `clock_moved` NO SE TOCAN. `clinical_trace._non_intervention` (`CT-5`) las llama y lee
exactamente lo que leía, así que ningún registro cambia de digesto por esta corrección. Lo que cambia es
`offered_for`, al que la aplicación no llamaba todavía. El residuo queda declarado en `TD-2700`: en un turno que
declara una espera, `non_intervention.the_turn_carried_no_order_and_the_clock_moved` vale `False` con la captura
presente, porque ese campo dice la verdad estructural y reconciliarlo sería un lector nuevo, es decir `CT-6`.
"""
from __future__ import annotations

import os
from typing import Any, Mapping, Sequence

import reasoning_provenance as rp

VERSION = "NI-2"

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
#: `NI-2`: la razón que `NI-1` no tenía, y por la que la casilla habría preguntado lo que no debía.
THE_TURN_OBTAINED_INFORMATION = "THIS_TURN_OBTAINED_INFORMATION_SO_THE_RESIDENT_DID_ACT_AND_IT_IS_NOT_A_NON_INTERVENTION"

REFUSALS: tuple = (GATE_CLOSED, NOTHING_WRITTEN, ALREADY_WRITTEN, THE_TURN_OBTAINED_INFORMATION, THERE_WERE_ORDERS,
                   THE_CLOCK_DID_NOT_MOVE, NOT_PLACEABLE)

REFUSAL_MEANING: dict = {
    GATE_CLOSED: "la compuerta está apagada: con ella cerrada el encuentro es el del árbol base, carácter a carácter.",
    NOTHING_WRITTEN: "no escribió nada, y una casilla vacía no se guarda como si fuera una respuesta.",
    ALREADY_WRITTEN: "ya hay una captura en este turno, y la primera mano queda.",
    THERE_WERE_ORDERS: ("el turno llevó órdenes que no son una espera: no hay una no-intervención de la que "
                        "hablar."),
    THE_TURN_OBTAINED_INFORMATION: ("el turno obtuvo información --una pregunta, una exploración--, así que el "
                                    "residente sí actuó: preguntarle si fue una decisión de no intervenir sería "
                                    "atribuirle una conducta que no tuvo."),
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


def obtained_information(entry: Mapping | None) -> bool:
    """Si este turno obtuvo información, leído de la etiqueta que el propio registro lleva y de nada más.

    `app.record_information_activity` --el único escritor de turnos sin libro de órdenes, llamado desde
    `spend_clinical_time` con `history_question` y `examination`-- marca `execution_status: "information"`. Un turno
    así es un turno en el que el residente **sí** hizo algo, de modo que no es una no-intervención: es la condición
    que `NI-1` no tenía y por la que su ocasión seleccionaba exactamente estos turnos (`TD-2700`).
    """
    return str(dict(entry or {}).get("execution_status") or "") == "information"


def the_only_order_was_a_wait(entry: Mapping | None) -> bool:
    """Si todas las órdenes de este turno son esperas, leído de `timing.wait`, que lo escribe el lector congelado.

    Es la forma estructural de una no-intervención **declarada**: el residente dijo que iba a esperar, el lector lo
    leyó como una orden de clase `reassessment` con `timing.wait` cierto, y no hay ninguna orden terapéutica. No se
    clasifica la frase ni se adivina la intención: se lee la bandera que el libro de órdenes ya lleva.
    """
    orders = [dict(item) for item in (dict(entry or {}).get("orders") or ())]
    return bool(orders) and all(bool(dict(item.get("timing") or {}).get("wait")) for item in orders)


#: Las dos clases de ocasión, nombradas para que la captura diga de cuál viene y una lectura no tenga que deducirlo.
OCCASION_NO_ORDER_AT_ALL = "THE_TURN_CARRIED_NO_ORDER_AND_OBTAINED_NO_INFORMATION"
OCCASION_THE_ONLY_ORDER_WAS_A_WAIT = "THE_ONLY_ORDER_OF_THE_TURN_WAS_A_WAIT"


def occasion_class(entry: Mapping | None) -> str | None:
    """De cuál de las dos clases de ocasión es este turno, o `None` si no es de ninguna. Nunca un juicio."""
    if the_only_order_was_a_wait(entry):
        return OCCASION_THE_ONLY_ORDER_WAS_A_WAIT
    if ordered_nothing(entry) and not obtained_information(entry):
        return OCCASION_NO_ORDER_AT_ALL
    return None


def captured(entry: Mapping | None) -> dict | None:
    """La captura de este evento, o `None`. Nunca se adivina a partir de otra casilla."""
    found = dict(entry or {}).get(KEY)
    return dict(found) if isinstance(found, Mapping) and found else None


def offered_for(entry: Mapping | None, environ: Mapping | None = None) -> bool:
    """Si la casilla se ofrece en este turno. Con la compuerta cerrada, nunca.

    `NI-2`: la ocasión es una de las dos clases de `occasion_class` --ningún pedido y ninguna información, o una
    única orden que es una espera--, con el reloj movido y sin captura previa. `NI-1` pedía sólo la primera mitad
    de la primera, y por eso seleccionaba los turnos de información (`TD-2700`).
    """
    if not enabled(environ):
        return False
    return occasion_class(entry) is not None and clock_moved(entry) and captured(entry) is None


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
    if obtained_information(entry):
        return THE_TURN_OBTAINED_INFORMATION
    if occasion_class(entry) is None:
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
        # `NI-2`: de cuál de las dos clases de ocasión viene, para que una lectura no tenga que deducirlo del turno
        "occasion_class": occasion_class(entry),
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
    # `NI-2`: la ocasión corregida, al lado de la de `NI-1` y sin sustituirla. La primera cifra sigue diciendo lo
    # que decía --turnos sin libro de órdenes que movieron el reloj, que en un encuentro real son los de
    # información--; la segunda dice dónde se ofrecería hoy la casilla.
    ocasion = [indice for indice, entry in enumerate(filas)
               if occasion_class(entry) is not None and clock_moved(entry)]
    return {
        "schema": "non_intervention_capture_v1", "version": VERSION,
        "gate_open": enabled(environ),
        "captures": escritas,
        "turns_without_an_order_that_advanced_the_clock": tuple(sin_orden),
        "of_those_without_a_capture": tuple(indice for indice in sin_orden
                                            if captured(filas[indice]) is None),
        "turns_that_meet_the_corrected_occasion": tuple(ocasion),
        "of_those_without_a_capture_under_the_corrected_occasion": tuple(
            indice for indice in ocasion if captured(filas[indice]) is None),
        "the_two_occasion_classes": (OCCASION_NO_ORDER_AT_ALL, OCCASION_THE_ONLY_ORDER_WAS_A_WAIT),
        "caveat": CAVEAT, "absence_caveat": ABSENCE_CAVEAT,
        "opportunity": OPPORTUNITY,
        "what_this_is_not": ("Ni un puntaje, ni una evaluación, ni una oportunidad declarada. Que la casilla esté "
                             "llena no demuestra la competencia, y que esté vacía no demuestra su falta."),
    }
