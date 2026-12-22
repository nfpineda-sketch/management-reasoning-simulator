"""FD-REASON-01: la RELACIÓN TEMPORAL de las siete dimensiones del Management Reasoning, leída del registro.

QUÉ FALTABA. `clinical_trace` conserva, paso por paso, lo que el residente expresó, lo que ordenó y lo que el
encuentro produjo. `curricular_view` y `curricular_behaviors` leen ese registro **campo por campo y paso por
paso**. Ninguna de las dos capas tiene la noción que el encargo pide: el **ciclo**, que empieza en una decisión,
pasa por la respuesta que el encuentro produjo y se cierra —o no— en un paso POSTERIOR donde el residente ya podía
ver esa respuesta. Mientras la unidad de lectura sea el campo, «dijo lo que esperaba» y «dijo algo después de ver
lo que pasó» viven en el mismo renglón; y son dos actos distintos, en dos momentos distintos.

    hipótesis -> decisión -> expectativa -> respuesta -> reevaluación -> interpretación -> nueva decisión
    |____________ el paso ancla, al minuto de la decisión _____________|  |__ el reloj __|  |__ pasos posteriores __|

QUÉ HACE ESTE MÓDULO. Agrupa la evidencia **por ciclo y por lado**, y el lado lo decide el RELOJ, no el nombre del
campo. Devuelve evidencia y el porqué de cada ausencia. No devuelve ningún juicio, ningún puntaje, ningún nivel y
ninguna comparación con nadie, y una ausencia aquí nunca es una falta.

LAS DOS REGLAS DURAS DEL ENCARGO, y dónde las hace cumplir el código, no la redacción:

1. «No utilices una declaración prospectiva como evidencia de que ocurrió una comparación retrospectiva.»
   Cada pieza de evidencia de un ciclo viaja con su paso y su minuto. El lado **retrospectivo** sólo admite
   piezas de un paso POSTERIOR al ancla cuyo minuto de decisión sea >= el minuto de respuesta del ancla: es decir,
   escritas cuando la respuesta ya estaba delante. `temporal_problems` lo comprueba sobre la lectura ya construida
   y `conflate` fabrica a propósito la confusión para que la guarda la cace.

2. «No confundas la ausencia de información registrada con la ausencia de razonamiento clínico.»
   Los cuatro estados son los del propio repositorio (`curricular_behaviors.STATES`) y se mantienen separados:
   que el runtime no registrara nada (`INSUFFICIENT_INFORMATION`) nunca se escribe como que el residente no dijo
   ni pensó nada. Y toda ausencia lleva **clase de limitación** medida, nunca por impresión.

LO QUE NO HACE, a propósito.

* **No infiere la dirección que el residente esperaba.** «Espero que la saturación suba y la frecuencia baje» es
  una cláusula con dos variables y dos direcciones, y atribuir cada dirección a su variable es exactamente la
  heurística que el endurecimiento de las órdenes vasoactivas rechazó (FD-ORDER-01: «sin heurística del número más
  cercano»). El registro cita sus palabras; la dirección la lee una persona.
* **No añade ninguna casilla, ningún formulario y ninguna pregunta.** Lee lo que el encuentro ya registra.
* **No dice que una comparación ocurrió.** Dice que el registro conserva palabras suyas escritas después de que la
  respuesta estuviera delante, con su minuto y su origen. Qué son esas palabras lo decide quien las lee.
* **No llega a ninguna pantalla** y no aprueba ningún marco: ofrecer la lectura falla cerrado.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`. Por lo mismo que `test_competency_e2e_chain.py`: las dos guardas que cuentan
los módulos raíz de la aplicación —el conteo sellado de `test_phase3_tone_review_records.py::test_c2` y el
aislamiento de `test_shadow_core_isolation.py`— excluyen ese prefijo. No importa nada de `clinical_core`.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Mapping, Sequence

import clinical_trace as ct
import curricular_view as cv
import reasoning_provenance as rp

SCHEMA = "management_reasoning_evidence_v1"
VERSION = "MRE-1"

#: Hasta que una decisión docente diga otra cosa. Viaja con todo lo que este módulo construye.
PROPOSED = "PROPOSED_NOT_APPROVED"


class ReasoningEvidenceError(ValueError):
    """Una lectura que este módulo no puede construir como exige."""


# -- las siete dimensiones, y de dónde sale cada una ---------------------------------------------------------------
#: Las palabras del encargo, en su orden, con el campo del registro donde vive cada una y el MOMENTO al que
#: pertenece. El momento es lo que esta capa añade: dos dimensiones pueden compartir campo y no compartir momento.
DIMENSIONS: tuple = (
    {"id": "HYPOTHESIS", "es": "hipótesis fisiopatológica",
     "reads": ("reasoning.problem_representation", "reasoning.rationale"),
     "moment": "AT_THE_DECISION"},
    {"id": "DECISION", "es": "decisión",
     "reads": ("action.orders", "action.execution_status"),
     "moment": "AT_THE_DECISION"},
    {"id": "EXPECTATION", "es": "expectativa",
     "reads": ("expected_by_resident",),
     "moment": "AT_THE_DECISION"},
    {"id": "RESPONSE", "es": "respuesta fisiológica",
     "reads": ("observed.changes", "observed.events", "observed.not_comparable"),
     "moment": "AFTER_THE_CLOCK_ADVANCED"},
    {"id": "REASSESSMENT", "es": "reevaluación",
     "reads": ("reassessment.resident", "reassessment.timing", "action.orders"),
     "moment": "AT_THE_DECISION"},
    {"id": "INTERPRETATION", "es": "interpretación",
     "reads": ("priority", "reasoning", "expected_by_resident", "reassessment.resident"),
     "moment": "AT_A_LATER_DECISION"},
    {"id": "NEW_DECISION", "es": "nueva decisión",
     "reads": ("action.orders", "priority"),
     "moment": "AT_A_LATER_DECISION"},
)

#: Los tres momentos, dichos una vez. `AT_A_LATER_DECISION` es el que ninguna capa anterior distinguía.
MOMENTS: dict = {
    "AT_THE_DECISION": ("Lo que el residente expresó en la misma entrada con la que decidió, antes de que el reloj "
                        "avanzara."),
    "AFTER_THE_CLOCK_ADVANCED": "Lo que el encuentro produjo entre el minuto de la decisión y el de la respuesta.",
    "AT_A_LATER_DECISION": ("Lo que el residente expresó en una entrada POSTERIOR, cuyo minuto de decisión es "
                            "igual o mayor que el minuto de respuesta del ancla: es decir, con la respuesta ya "
                            "delante. Es un acto distinto, en otro momento, y necesita su propia evidencia."),
}

#: La casilla de razonamiento -> la ruta CANÓNICA del registro. El registro lleva dos rutas para la expectativa y
#: para la reevaluación (`reasoning.expected_effect` y `expected_by_resident` son la misma casilla); se elige una y
#: sólo una, para que la misma palabra del residente no se cuente dos veces como dos evidencias.
SLOT_PATH: dict = {
    "problem_representation": "reasoning.problem_representation",
    "rationale": "reasoning.rationale",
    "management_priority": "priority",
    "expected_effect": "expected_by_resident",
    "reassessment_target": "reassessment.resident",
    "preservation_goal": "reasoning.preservation_goal",
}

#: Las dos casillas donde puede estar la hipótesis fisiopatológica, en las palabras del propio encuentro.
HYPOTHESIS_SLOTS: tuple = ("problem_representation", "rationale")

#: Orígenes con los que una expectativa SÍ precede al resultado. `retrospective` queda fuera por la definición que
#: le da el propio repositorio: «written after an urgent decision had already run» (decisión docente 12 del
#: 2026-09-25). `carried` no aparece porque la expectativa no es una casilla que se arrastre (`rp.CARRYABLE`).
BEFORE_THE_RESULT: tuple = (rp.STATED, rp.COMPLETED, rp.SHARED, rp.COMPOSED)


# -- las cuatro clases de limitación -------------------------------------------------------------------------------
OPPORTUNITY = "THE_OPPORTUNITY_OFFERED"
CASE_DESIGN = "THE_DESIGN_OF_THE_CASE"
CAPTURE = "THE_CAPTURE_MECHANISM"
LANGUAGE = "THE_INTERPRETATION_OF_THE_LANGUAGE"
LIMITATION_CLASSES: tuple = (OPPORTUNITY, CASE_DESIGN, CAPTURE, LANGUAGE)

#: El ORDEN es declarado, no descubierto, y se dice: de lo más aguas arriba a lo más aguas abajo. Si el encuentro
#: nunca puso al residente en la situación, no tiene sentido decir que el mecanismo no supo capturarla; y para que
#: el lenguaje sea el límite hacen falta palabras, que es lo más abajo que se puede estar.
LIMITATION_PRECEDENCE: tuple = (OPPORTUNITY, CASE_DESIGN, CAPTURE, LANGUAGE)

LIMITATION_MEANING: dict = {
    OPPORTUNITY: ("El encuentro no ofreció la ocasión: no avanzó el reloj después de esa decisión, o no hubo un "
                  "paso posterior donde el residente pudiera decir nada, o la compuerta del repositorio dice que "
                  "este encuentro no ofrece esa observación. No es un límite del registro ni del residente."),
    CASE_DESIGN: ("El caso decidió lo que pasó ahí: un valor autorado y estático, un evento guionado, algo que el "
                  "motor registra y no modela, o una variable que este caso no muestra en absoluto. La evidencia "
                  "no podía existir, hiciera lo que hiciera el residente."),
    CAPTURE: ("El registro no tiene dónde ponerlo: o el runtime no guardó nada donde estaría, o esta versión del "
              "registro no lleva ningún campo para esa dimensión. Es un límite del mecanismo, no una conducta."),
    LANGUAGE: ("El residente sí escribió algo y la lectura determinista no pudo ligarlo: el lector congelado no "
               "reconoció la orden, o ninguna frase del léxico declarado coincide con sus palabras. El límite "
               "está en lo que esta capa sabe leer, no en lo que la persona dijo."),
}

#: NO es una quinta clase: es decir, explícitamente, que **ninguna de las cuatro** explica esta ausencia. Se
#: declara porque un hueco sin respuesta es lo que el encargo pide no dejar, y porque la respuesta honesta aquí es
#: que el simulador no tiene nada que añadir: el encuentro ofreció la ocasión, el registro tenía dónde ponerlo y
#: nada del lenguaje se interpuso. Tampoco entonces es un hallazgo sobre el residente.
NONE_OF_THE_FOUR = "NO_LIMITATION_OF_THE_SIMULATOR_EXPLAINS_IT"

NONE_OF_THE_FOUR_ANSWER: dict = {
    "class": NONE_OF_THE_FOUR,
    "is_one_of_the_four_classes": False,
    "why": ("El encuentro ofreció la ocasión, esta versión del registro tiene un campo para esto, el runtime lo "
            "guardó y ninguna palabra quedó sin ligar: ninguna de las cuatro limitaciones explica que no haya "
            "evidencia aquí."),
    "source": "test_reasoning_evidence.limitation: ninguno de los cuatro criterios medibles se cumple",
    "meaning": ("El registro no dice por qué no está, y no decirlo es lo correcto: inventar una razón sería "
                "atribuirla a alguien. Tampoco es un hallazgo sobre el residente. Es justamente el caso en que "
                "una persona tiene que mirar la evidencia, porque el simulador no tiene nada que añadir."),
    "what_would_close_it": ("Nada del simulador. Lo que falta aquí, si falta algo, es la lectura de una persona "
                           "con la evidencia del encuentro delante."),
    "also_holds": [],
    "approval": PROPOSED,
}

LIMITATION_WOULD_CLOSE_IT: dict = {
    OPPORTUNITY: ("Un encuentro que avance el reloj después de esa decisión y ofrezca un paso posterior, o la "
                  "declaración docente de la oportunidad para este caso. Las dos son decisiones docentes."),
    CASE_DESIGN: ("Una decisión docente sobre el diseño del caso: que la variable se muestre, o que el tramo deje "
                  "de ser autorado. Esta capa no toca ningún caso y no propone ninguna fisiología."),
    CAPTURE: ("Un campo del registro donde quepa, lo que es una VERSIÓN nueva del registro "
              "(`clinical_trace.VERSION`) y una sucesora de la representación publicada: decisión docente y "
              "arquitectónica, y ninguna se toma aquí."),
    LANGUAGE: ("Una frase más en el léxico declarado, que debe coincidir con exactamente una variable y medirse "
               "frase por frase; o una decisión docente sobre el lector, que está congelado."),
}


# -- el léxico de las variables: declarado, inspeccionable y abierto a revisión -------------------------------------
#: Las palabras con que un residente nombra una variable -> el campo que el encuentro muestra. Mismo patrón que
#: `curricular_behaviors.BEHAVIOR_LEXICON`: declarado en un solo sitio, aplicado igual a todo, reportado con las
#: frases que coincidieron, y una frase que no coincide con nada se devuelve **sin ligar**, nunca adivinada.
#: Regla que una prueba mide: cada frase coincide con exactamente UN campo. Queda `PROPOSED_NOT_APPROVED`.
VARIABLE_LEXICON: tuple = (
    (("systolic", "sistólica", "sistolica"), "sbp"),
    (("diastolic", "diastólica", "diastolica"), "dbp"),
    (("mean arterial", "presión arterial media", "presion arterial media", "pam", "map"), "map"),
    (("heart rate", "frecuencia cardíaca", "frecuencia cardiaca", "pulse rate"), "hr"),
    (("saturation", "saturación", "saturacion", "spo2", "oxygenation", "oxigenación", "oxigenacion"), "spo2"),
    (("respiratory rate", "frecuencia respiratoria", "breathing rate"), "respiratory_rate"),
    (("rhythm", "ritmo"), "rhythm"),
    (("pulse present", "pulso presente", "pulso palpable"), "pulse_present"),
    (("mental status", "estado mental", "consciousness", "consciencia", "conciencia", "level of alertness"),
     "mental_status"),
    (("work of breathing", "trabajo respiratorio", "respiratory effort", "esfuerzo respiratorio"),
     "work_of_breathing"),
    (("capillary refill", "relleno capilar", "refill"), "crt"),
    (("temperature", "temperatura"), "temperature_c"),
    (("glucose", "glucosa", "glucemia"), "glucose_mg_dl"),
    (("respiratory support", "soporte respiratorio", "ventilatory support"), "respiratory_support"),
)

#: Las palabras genéricas con que un residente nombra «la presión» sin decir cuál. Se declaran APARTE porque no
#: nombran un campo: ligarlas a la sistólica sería elegir por él. Se reportan como nombradas-sin-precisar, y
#: **sólo** cuando el mismo texto no nombró además una presión concreta: «mean arterial pressure» lleva dentro la
#: palabra genérica y no es un caso de imprecisión, así que marcarlo lo sería de esta capa, no del residente.
UNSPECIFIC_PRESSURE: tuple = ("pressure", "presión", "presion", "tensión", "tension")

#: Las presiones concretas. Si alguna de las tres queda ligada, la palabra genérica ya está precisada.
SPECIFIC_PRESSURE_FIELDS: tuple = ("sbp", "dbp", "map")


def variables_named(text: str) -> dict:
    """Las variables que ese texto nombra, con las frases que coincidieron y lo que quedó sin ligar.

    Pública: cualquier capa que traiga su propio texto liga por el MISMO léxico. Determinista y sin IA.
    """
    said = str(text or "").lower()
    fields, phrases = [], []
    for words, field in VARIABLE_LEXICON:
        found = [word for word in words if word in said]
        if found:
            phrases += found
            if field not in fields:
                fields.append(field)
    unspecific = ([word for word in UNSPECIFIC_PRESSURE if word in said]
                  if not any(field in SPECIFIC_PRESSURE_FIELDS for field in fields) else [])
    return {"fields": sorted(fields), "matched_phrases": sorted(set(phrases)),
            "named_without_saying_which": sorted(set(unspecific)),
            "nothing_bound": not fields,
            "approval": PROPOSED}


# -- lectura de un paso --------------------------------------------------------------------------------------------
def _at(step: Mapping, path: str) -> Any:
    value: Any = step
    for part in str(path).split("."):
        if not isinstance(value, Mapping) or part not in value:
            return None
        value = value[part]
    return value


def _slot(step: Mapping, name: str) -> dict:
    """La casilla del residente, por su ruta canónica. Un nombre que no es casilla es un error, no un vacío."""
    path = SLOT_PATH.get(str(name))
    if path is None:
        raise ReasoningEvidenceError(f"{name!r} no es una casilla de razonamiento de este encuentro")
    found = _at(step, path)
    if not isinstance(found, Mapping) or not set(found) >= {"value", "provenance"}:
        raise ReasoningEvidenceError(f"{path!r} no es un campo de un paso de esta versión del registro")
    return dict(found)


def _runtime_recorded_reasoning(step: Mapping) -> bool:
    """Si el encuentro registró razonamiento en este paso. Que NO lo registrara no es que no hubiera ninguno."""
    return _slot(step, "management_priority").get("value") != ct.NOT_RECORDED


def _said(step: Mapping, name: str) -> dict | None:
    """La evidencia de una casilla, o None cuando no lleva palabras. Cita; no reescribe."""
    found = _slot(step, name)
    value = found.get("value")
    if value in (None, "", ct.NOT_EXPRESSED, ct.NOT_RECORDED):
        return None
    item = {"path": SLOT_PATH[name], "slot": name, "provenance": found.get("provenance"), "quoted": deepcopy(value)}
    for key in ("how", "how_label", "own_words"):
        if found.get(key) is not None:
            item[key] = found[key]
    return item


def _minute(step: Mapping, which: str) -> Any:
    return (step.get(which) or {}).get("value")


def _placed(step: Mapping, item: Mapping | None, side: str) -> dict | None:
    """La misma pieza, SITUADA: su paso, su minuto y su lado viajan con ella o no viaja.

    Sin esto, una pieza citada por una lectura no se puede confrontar con la ventana de tiempo de su ciclo, y la
    guarda temporal no tendría contra qué comprobarla.
    """
    if item is None:
        return None
    return {"step": step["n"], "minute": _minute(step, "decision_minute"), "side": side, **dict(item)}


def _orders(step: Mapping) -> list:
    return list((((step.get("action") or {}).get("orders") or {}).get("value")) or ())


def _executed_classes(step: Mapping) -> list:
    return sorted({str(order.get("class")) for order in _orders(step)
                   if isinstance(order, Mapping) and order.get("fate") == "EXECUTED" and order.get("class")})


def _limitation_kinds(step: Mapping) -> list:
    return sorted(set(cv._limited(step)))


def _shown_fields(trace: Mapping) -> list:
    """Los campos que este encuentro llegó a mostrar, leídos de las propias lecturas del registro."""
    found: set = set()
    for step in trace.get("steps") or ():
        for which in ("state_before", "state_after"):
            value = (step.get(which) or {}).get("value")
            if isinstance(value, Mapping):
                found |= set(value)
    return sorted(found)


def _moved(step: Mapping) -> list:
    return [dict(item) for item in (((step.get("observed") or {}).get("changes") or {}).get("value") or ())]


# -- la clase de la limitación --------------------------------------------------------------------------------------
def limitation(*, offered: bool, simulator_decided: Sequence[str] = (), fields_not_shown: Sequence[str] = (),
               record_has_no_field: str | None = None, runtime_recorded_nothing: bool = False,
               words_present_but_unbound: Mapping | None = None, why_no_opportunity: str | None = None) -> dict:
    """Cuál de las CUATRO es esta limitación, por criterio medible y no por impresión.

    Cada argumento es un hecho ya medido sobre el registro, no una apreciación. Se devuelven **todas** las clases
    que se cumplen, con una declarada primaria por `LIMITATION_PRECEDENCE`, que es un orden DECLARADO y se dice.
    """
    holds: dict = {}
    if not offered:
        holds[OPPORTUNITY] = {"why": why_no_opportunity or "El encuentro no ofreció la ocasión de mostrarlo.",
                              "source": "clinical_trace: decision_minute, response_minute, advance_minutes"}
    if simulator_decided:
        holds[CASE_DESIGN] = {"why": ("El simulador decidió qué pasó en este paso: "
                                      f"{', '.join(sorted(set(simulator_decided)))}."),
                              "source": "trace_phase0.limitations, a través de curricular_view._limited"}
    if fields_not_shown:
        holds.setdefault(CASE_DESIGN, {"why": "", "source": ""})
        holds[CASE_DESIGN] = {
            "why": ((holds[CASE_DESIGN]["why"] + " ") if holds[CASE_DESIGN]["why"] else "")
                   + (f"Este caso no muestra {', '.join(sorted(set(fields_not_shown)))}, así que no había nada "
                      f"que reevaluar ahí."),
            "source": (holds[CASE_DESIGN]["source"] or "clinical_trace: state_before / state_after del encuentro")}
    if record_has_no_field:
        holds[CAPTURE] = {"why": str(record_has_no_field),
                          "source": f"clinical_trace.VERSION = {ct.VERSION}; curricular_view.STEP_PATHS"}
    if runtime_recorded_nothing:
        holds[CAPTURE] = {"why": ("El runtime no guardó nada donde estaría esta evidencia (un encuentro anterior, "
                                  "o un campo que todavía no existía)."),
                          "source": "clinical_trace: provenance UNKNOWN / NOT_RECORDED"}
    if words_present_but_unbound:
        detail = dict(words_present_but_unbound)
        holds[LANGUAGE] = {"why": str(detail.get("why") or "Hay palabras del residente que la lectura no ligó."),
                           "source": str(detail.get("source") or "test_reasoning_evidence.VARIABLE_LEXICON")}
    if not holds:
        return {}
    primary = next(name for name in LIMITATION_PRECEDENCE if name in holds)
    return {
        "class": primary,
        "why": holds[primary]["why"],
        "source": holds[primary]["source"],
        "meaning": LIMITATION_MEANING[primary],
        "what_would_close_it": LIMITATION_WOULD_CLOSE_IT[primary],
        "also_holds": [{"class": name, **holds[name]} for name in LIMITATION_PRECEDENCE
                       if name in holds and name != primary],
        "precedence_is_declared": ("El orden " + " > ".join(LIMITATION_PRECEDENCE) + " está declarado en este "
                                   "módulo, no descubierto en los datos: de lo más aguas arriba a lo más aguas "
                                   "abajo. Las demás clases que se cumplen van al lado, no se descartan."),
        "what_it_is_not": "Ninguna de las cuatro es un hallazgo sobre el residente.",
        "approval": PROPOSED,
    }


# -- los cuatro estados, reutilizados del propio repositorio ---------------------------------------------------------
def _states():
    import curricular_behaviors as cb
    return cb


def _answer(state: str, why: str, *, evidence: Sequence[Mapping] = (), limitation_of: Mapping | None = None,
            **extra) -> dict:
    cb = _states()
    if state not in cb.STATES:
        raise ReasoningEvidenceError(f"{state!r} no es uno de los cuatro estados del repositorio")
    found = {"state": state, "why": why, "meaning": cb.STATE_MEANING[state],
             "evidence": [dict(item) for item in evidence], "approval": PROPOSED}
    if limitation_of:
        found["limitation"] = limitation_of
    elif state != cb.OBSERVED:
        # Una ausencia sin clasificar es lo que el encargo pide no dejar. Cuando ninguno de los cuatro criterios
        # medibles se cumple, la respuesta es decirlo, y decir que tampoco eso es un hallazgo sobre la persona.
        found["limitation"] = dict(NONE_OF_THE_FOUR_ANSWER)
    found.update(extra)
    return found


# -- el ciclo ---------------------------------------------------------------------------------------------------
def cycles(trace: Mapping) -> list:
    """Los ciclos de este encuentro: uno por paso, con los pasos POSTERIORES que el reloj permite ligarle.

    Un paso posterior es el que decidió en un minuto >= al minuto de respuesta del ancla y > al de su decisión: el
    residente ya tenía la respuesta delante cuando escribió. Un paso que no se puede situar en el tiempo **no** se
    liga: sin minuto no hay lado, y adivinarlo sería inventar el orden de dos actos.
    """
    steps = list(trace.get("steps") or ())
    found = []
    for index, step in enumerate(steps):
        decision, response = _minute(step, "decision_minute"), _minute(step, "response_minute")
        advance = _minute(step, "advance_minutes")
        later, unplaceable = [], []
        for other in steps[index + 1:]:
            other_decision = _minute(other, "decision_minute")
            if other_decision is None or response is None or decision is None:
                unplaceable.append({"step": other["n"], "why": "sin minuto no se puede situar en el tiempo"})
            elif other_decision >= response and other_decision > decision:
                later.append({"step": other["n"], "decision_minute": other_decision})
        found.append({"anchor_step": step["n"], "decision_minute": decision, "response_minute": response,
                      "advance_minutes": advance,
                      "a_result_followed": advance is not None and advance > 0,
                      "later_steps": later, "steps_that_cannot_be_placed_in_time": unplaceable})
    return found


def _prospective(step: Mapping) -> list:
    """Todo lo que el residente expresó EN la entrada con la que decidió. Un solo paso, un solo minuto."""
    found = []
    for name in SLOT_PATH:
        item = _placed(step, _said(step, name), "PROSPECTIVE")
        if item:
            found.append(item)
    return found


def _retrospective(trace: Mapping, cycle: Mapping) -> list:
    """Todo lo que el residente expresó en un paso POSTERIOR del ciclo. Otro acto, otro momento.

    La condición no es el nombre del campo: es el reloj. La misma casilla `expected_by_resident` es prospectiva en
    su propio paso y, en un paso posterior, una entrada escrita con la respuesta del ancla ya delante.
    """
    by_number = {step["n"]: step for step in trace.get("steps") or ()}
    anchor = by_number.get(cycle["anchor_step"]) or {}
    seen_after = (anchor.get("state_after") or {}).get("value")
    found = []
    for later in cycle["later_steps"]:
        step = by_number.get(later["step"])
        if step is None:
            continue
        visible = ((step.get("available_information") or {}).get("visible_at_the_decision") or {}).get("value")
        for name in SLOT_PATH:
            item = _said(step, name)
            if not item:
                continue
            # Una casilla con origen `carried` son las palabras que el residente dijo ANTES en este encuentro y que
            # la aplicación vuelve a adjuntar aquí: no se escribieron con la respuesta delante. Se conservan en el
            # lado —ocultarlas sería esconder lo que el registro lleva— y se marcan, porque citarlas como palabras
            # escritas después sería la misma confusión de momentos que esta capa existe para impedir. Cuando el
            # encuentro no guardó el origen, la marca es `None`: el registro no dice cuándo se escribieron.
            how = item.get("how")
            new_here = None if how in (None, ct.NOT_RECORDED) else how != rp.CARRIED
            found.append({
                "step": step["n"], "minute": _minute(step, "decision_minute"), "side": "RETROSPECTIVE",
                # la prueba de que la respuesta del ancla estaba delante cuando escribió esto
                "the_anchor_response_was_on_screen": bool(seen_after) and visible == seen_after,
                "words_are_new_at_this_minute": new_here,
                "minutes_after_the_anchor_response": (
                    None if None in (later["decision_minute"], cycle["response_minute"])
                    else later["decision_minute"] - cycle["response_minute"]),
                **item})
    return found


# -- 1 + 2 · una orden aislada, y una decisión acompañada de una hipótesis -------------------------------------------
ORDER_WITHOUT_REASONING = "AN_ORDER_WITH_NO_EXPRESSED_REASONING"
ORDER_WITH_HYPOTHESIS = "A_DECISION_WITH_AN_EXPRESSED_HYPOTHESIS"
ORDER_WITH_OTHER_WORDS = "AN_ORDER_WITH_OTHER_WORDS_AND_NO_HYPOTHESIS"
NO_ORDER = "NO_ORDER_RECORDED_IN_THIS_STEP"
SHAPE_UNKNOWN = "THE_RUNTIME_DID_NOT_RECORD_THE_REASONING"
SHAPES: tuple = (ORDER_WITHOUT_REASONING, ORDER_WITH_HYPOTHESIS, ORDER_WITH_OTHER_WORDS, NO_ORDER, SHAPE_UNKNOWN)

SHAPE_MEANING: dict = {
    ORDER_WITHOUT_REASONING: ("El registro lleva una orden de este paso y ninguna palabra del residente al lado. "
                              "Es la FORMA del registro, no un hallazgo sobre la persona: una orden también es "
                              "conducta, y lo que pensó al escribirla no está registrado aquí."),
    ORDER_WITH_HYPOTHESIS: ("El registro lleva una orden y, en la misma entrada, lo que el residente dijo que "
                            "estaba pasando. El origen de esas palabras va al lado."),
    ORDER_WITH_OTHER_WORDS: ("El registro lleva una orden y palabras del residente, y ninguna de ellas está en "
                             "las dos casillas donde este encuentro guarda lo que cree que está pasando."),
    NO_ORDER: "El registro no lleva ninguna orden de este paso.",
    SHAPE_UNKNOWN: ("El encuentro no registró razonamiento en este paso, así que la forma no se puede leer. No es "
                    "que el residente no dijera nada: es que no hay dónde verlo."),
}


def decision_shape(step: Mapping) -> dict:
    """Las dos primeras distinciones del encargo, que son dos valores de una misma lectura de la FORMA del registro.

    Nunca un estado de desempeño: por eso no usa los cuatro estados. Una orden aislada no es peor que una decisión
    con hipótesis; son dos cosas distintas que el registro distingue, y distinguirlas es todo lo que se hace aquí.
    """
    orders = _orders(step)
    recorded = _runtime_recorded_reasoning(step)
    hypothesis = [item for item in (_placed(step, _said(step, name), "PROSPECTIVE")
                                   for name in HYPOTHESIS_SLOTS) if item] if recorded else []
    others = [item for item in (_said(step, name) for name in SLOT_PATH if name not in HYPOTHESIS_SLOTS)
              if item] if recorded else []
    if not recorded:
        shape = SHAPE_UNKNOWN
    elif not orders:
        shape = NO_ORDER
    elif hypothesis:
        shape = ORDER_WITH_HYPOTHESIS
    else:
        shape = ORDER_WITH_OTHER_WORDS if others else ORDER_WITHOUT_REASONING
    return {
        "shape": shape, "meaning": SHAPE_MEANING[shape],
        "orders": [{"order": order.get("order"), "class": order.get("class"), "fate": order.get("fate")}
                   for order in orders if isinstance(order, Mapping)],
        "execution_status": ((step.get("action") or {}).get("execution_status") or {}).get("value"),
        "hypothesis": hypothesis,
        # `carried` es «enunciado antes en este encuentro»: la hipótesis acompaña la decisión y NO se volvió a
        # enunciar aquí. Son dos cosas distintas y el registro las distingue, así que esta lectura también.
        "restated_in_this_entry": [item["slot"] for item in hypothesis if item.get("how") != rp.CARRIED] or None,
        "carried_from_an_earlier_entry": [item["slot"] for item in hypothesis if item.get("how") == rp.CARRIED]
                                         or None,
        "the_simulator_decided": _limitation_kinds(step) or None,
        "approval": PROPOSED,
        "what_it_is_not": ("Una forma del registro, no un desempeño. Ninguna de las cinco está por encima de otra, "
                           "ninguna se suma con nada y ninguna se compara con la de otro encuentro."),
    }


# -- 3 · una expectativa formulada ANTES de conocer el resultado -------------------------------------------------
def expectation_before_the_result(step: Mapping, cycle: Mapping) -> dict:
    """Si el registro conserva una expectativa del residente escrita antes de que hubiera resultado que conocer.

    Dos condiciones, las dos medidas y no supuestas:

    (a) la casilla lleva palabras suyas y su ORIGEN es uno de los que este encuentro usa para algo escrito al
        decidir (`BEFORE_THE_RESULT`). Queda fuera `retrospective`, que el propio repositorio define como escrito
        después de que la orden ya hubiera corrido; queda fuera cualquier otro; y un origen que el encuentro **no
        registró** deja la lectura en `INSUFFICIENT_INFORMATION`, porque decir que precedió al resultado sería una
        afirmación sobre la persona que el registro no sostiene — la misma negativa que el registro ya aplica a
        leer un origen ausente como `stated`;
    (b) después de esa decisión el reloj avanzó, de modo que hubo un resultado del que no podía saber nada.

    El origen `retrospective` tiene su propia rama aunque la condición (a) ya lo excluiría: no es código muerto,
    es la razón concreta en vez de la genérica, y es la que nombra la decisión docente que lo permite.
    """
    said = _placed(step, _said(step, "expected_effect"), "PROSPECTIVE")
    offered = bool(cycle["a_result_followed"])
    kinds = _limitation_kinds(step)
    if not _runtime_recorded_reasoning(step):
        return _answer(_states().INSUFFICIENT,
                       "El encuentro no registró razonamiento en este paso.",
                       limitation_of=limitation(offered=offered, runtime_recorded_nothing=True),
                       written_before_the_result=None)
    if said is not None and said.get("how") == ct.NOT_RECORDED:
        # El encuentro guardó las palabras y NO guardó de dónde salieron. Decir que precedieron al resultado sería
        # una afirmación sobre la persona que el registro no sostiene, y el propio registro ya se niega a leer ese
        # origen como `stated`. Es un límite del mecanismo, y las palabras siguen citadas.
        return _answer(_states().INSUFFICIENT,
                       ("El registro conserva estas palabras y no conserva de dónde salieron, así que no dice si "
                        "se escribieron antes del resultado."),
                       evidence=[said], written_before_the_result=None,
                       limitation_of=limitation(offered=offered, runtime_recorded_nothing=True))
    if said is not None and said.get("how") == rp.RETROSPECTIVE:
        return _answer(
            _states().NOT_ASSESSABLE,
            ("El registro dice que estas palabras se escribieron después de que la orden ya hubiera corrido "
             f"(origen {rp.RETROSPECTIVE!r}), así que no son una expectativa enunciada antes del resultado."),
            evidence=[said], written_before_the_result=False,
            limitation_of=limitation(
                offered=offered, simulator_decided=kinds,
                record_has_no_field=("Este encuentro permite explicar una intervención urgente después de que "
                                     "corriera (decisión docente 12 del 2026-09-25), y el registro guarda esa "
                                     "explicación en la misma casilla que una expectativa previa. La casilla no "
                                     "distingue los dos momentos; sólo lo hace su origen.")))
    if said is not None and said.get("how") not in BEFORE_THE_RESULT:
        return _answer(
            _states().NOT_ASSESSABLE,
            (f"El registro dice que estas palabras llegaron a la casilla con el origen {said.get('how')!r}, que no "
             f"es ninguno de los que este encuentro usa para algo escrito al decidir."),
            evidence=[said], written_before_the_result=False,
            limitation_of=limitation(offered=offered, simulator_decided=kinds,
                                     record_has_no_field=("La casilla de la expectativa admite varios orígenes y "
                                                          "sólo el origen los distingue.")))
    if said is not None and not offered:
        return _answer(
            _states().NOT_ASSESSABLE,
            ("El registro conserva lo que el residente dijo que esperaba, y después de esa decisión el reloj no "
             "avanzó: no hubo resultado del que la expectativa pudiera ir por delante."),
            evidence=[said], written_before_the_result=None,
            limitation_of=limitation(offered=False, simulator_decided=kinds,
                                     why_no_opportunity=("El reloj no avanzó después de esta decisión "
                                                         f"(advance_minutes = {cycle['advance_minutes']!r}).")))
    if said is not None:
        return _answer(
            _states().OBSERVED,
            ("El registro conserva lo que el residente dijo que esperaba, escrito en la misma entrada de la "
             "decisión y antes de que el reloj avanzara."),
            evidence=[said], written_before_the_result=True,
            the_result_it_preceded={"from_minute": cycle["decision_minute"], "to_minute": cycle["response_minute"],
                                    "fields_that_moved": [item["field"] for item in _moved(step)]},
            in_their_own_words=said.get("own_words"))
    if not offered:
        return _answer(_states().NOT_ASSESSABLE,
                       "Después de esta decisión el reloj no avanzó: no hubo resultado que anticipar.",
                       limitation_of=limitation(offered=False, simulator_decided=kinds,
                                                why_no_opportunity=("El reloj no avanzó después de esta decisión "
                                                                    f"(advance_minutes = {cycle['advance_minutes']!r}).")),
                       written_before_the_result=None)
    return _answer(_states().NOT_OBSERVED_WITH_OPPORTUNITY,
                   ("El reloj avanzó después de esta decisión y el registro no lleva palabras del residente en la "
                    "casilla de la expectativa."),
                   limitation_of=limitation(offered=True, simulator_decided=kinds),
                   written_before_the_result=None)


# -- 4 · un plan de reevaluación explícito: qué variables y en qué momento --------------------------------------
def _moment_of(step: Mapping, cycle: Mapping) -> dict:
    """El MOMENTO de la reevaluación, con la fuente que lo lleva. Tres fuentes posibles y nunca mezcladas.

    Hallazgo que esta función mide: el momento que el residente nombró llega al registro como una **orden suya**
    de clase `reassessment`, con su propio `timing`. `reassessment.timing` —la lectura que hace la capa de
    semántica del tiempo— es otra cosa y se queda vacía cuando el lector SÍ entendió la cláusula (`TD-204`). Y el
    reloj por sí solo no es el plan de nadie: cuando no hay ninguna de las dos, se dice así.
    """
    for order in _orders(step):
        if not isinstance(order, Mapping) or order.get("class") != "reassessment":
            continue
        timing = dict(order.get("timing") or {})
        if timing:
            delay = timing.get("delay_min")
            return {"stated": True, "source": "action.orders[class=reassessment].timing",
                    "source_is_the_resident": True,
                    "delay_min": delay, "observed_at_min": timing.get("observed_at_min"),
                    "order": order.get("order"), "fate": order.get("fate"),
                    "the_clock_advanced": cycle["advance_minutes"],
                    "the_clock_matched_what_was_asked": (
                        None if delay is None or cycle["advance_minutes"] is None
                        else abs(float(delay) - float(cycle["advance_minutes"])) < 1e-9)}
    annotated = ((step.get("reassessment") or {}).get("timing") or {}).get("value")
    if annotated:
        return {"stated": True, "source": "reassessment.timing", "source_is_the_resident": True,
                "annotated": deepcopy(annotated), "the_clock_advanced": cycle["advance_minutes"],
                "note": ("Este campo es la lectura que la capa de semántica del tiempo hace del texto, y `TD-204` "
                         "registra que sólo se llena cuando el lector congelado NO reconoce la cláusula.")}
    return {"stated": False, "source": None, "source_is_the_resident": False,
            "the_clock_advanced": cycle["advance_minutes"],
            "note": ("El reloj avanzó lo que avanzó, y eso no es el plan de nadie: el registro no lleva un momento "
                     "nombrado por el residente en este paso.")}


def reassessment_plan(step: Mapping, trace: Mapping, cycle: Mapping) -> dict:
    """Qué variables dijo que iba a reevaluar, y en qué momento. Las dos mitades, cada una con su fuente."""
    said = _placed(step, _said(step, "reassessment_target"), "PROSPECTIVE")
    kinds = _limitation_kinds(step)
    offered = bool(cycle["a_result_followed"])
    moment = _moment_of(step, cycle)
    if not _runtime_recorded_reasoning(step):
        return _answer(_states().INSUFFICIENT, "El encuentro no registró razonamiento en este paso.",
                       limitation_of=limitation(offered=offered, runtime_recorded_nothing=True),
                       variables=None, moment=moment)
    if said is None:
        state = _states().NOT_OBSERVED_WITH_OPPORTUNITY if offered else _states().NOT_ASSESSABLE
        return _answer(
            state,
            ("El registro no lleva palabras del residente en la casilla de la reevaluación."
             if offered else
             "Después de esta decisión el reloj no avanzó, así que no hubo momento posterior que planear."),
            limitation_of=limitation(offered=offered, simulator_decided=kinds,
                                     why_no_opportunity=("El reloj no avanzó después de esta decisión "
                                                         f"(advance_minutes = {cycle['advance_minutes']!r}).")),
            variables=None, moment=moment)
    bound = variables_named(said["quoted"])
    shown = _shown_fields(trace)
    not_shown = [field for field in bound["fields"] if field not in shown]
    unbound = None
    if bound["nothing_bound"]:
        unbound = {"why": ("El residente nombró lo que iba a reevaluar y ninguna frase del léxico declarado "
                           "coincide con sus palabras, así que esta capa no las ligó a ninguna variable."),
                   "source": "test_reasoning_evidence.VARIABLE_LEXICON"}
    elif bound["named_without_saying_which"]:
        unbound = {"why": ("El residente nombró la presión sin decir cuál, y elegir la sistólica por él sería "
                           "elegir por él: queda nombrada sin precisar."),
                   "source": "test_reasoning_evidence.UNSPECIFIC_PRESSURE"}
    return _answer(
        _states().OBSERVED,
        "El registro conserva lo que el residente dijo que iba a reevaluar, con sus propias palabras.",
        evidence=[said],
        variables=bound,
        variables_this_case_does_not_show=not_shown or None,
        moment=moment,
        limitation_of=limitation(offered=offered, simulator_decided=kinds, fields_not_shown=not_shown,
                                 words_present_but_unbound=unbound) or None,
        both_halves=("Qué variables y en qué momento son dos mitades distintas: la primera son sus palabras, la "
                     "segunda está en la orden de reevaluación que escribió. Puede haber una sin la otra."))


# -- 5 · la interpretación POSTERIOR de los hallazgos --------------------------------------------------------------
#: La frase que acompaña SIEMPRE a esta lectura, se encuentre evidencia o no. Es la regla dura del encargo escrita
#: donde no se pueda saltar: el registro sitúa las palabras en el tiempo y no dice qué son.
INTERPRETATION_CAVEAT = (
    "Esto es lo que el residente escribió en una entrada POSTERIOR, cuando la respuesta del ancla ya estaba "
    "delante. El registro no tiene ninguna casilla para la interpretación de lo que pasó: lo que diga de ella cae "
    "en las casillas prospectivas de su decisión siguiente. Que estas palabras SEAN una comparación con lo que "
    "esperaba lo decide quien las lee; este registro sólo las sitúa en el tiempo y cita lo que dicen. Lo que dijo "
    "antes de ver el resultado no se usa nunca como evidencia de que después lo comparó.")


def interpretation_after_the_findings(trace: Mapping, cycle: Mapping) -> dict:
    """Si el registro conserva palabras del residente escritas DESPUÉS de que la respuesta estuviera delante.

    Es otro acto y otro momento que la expectativa, y por eso se mide con su propia evidencia. La evidencia sólo
    puede venir de un paso posterior del ciclo: `temporal_problems` lo comprueba sobre la lectura ya construida.
    """
    by_number = {step["n"]: step for step in trace.get("steps") or ()}
    anchor = by_number.get(cycle["anchor_step"]) or {}
    kinds = _limitation_kinds(anchor)
    carried_over = _retrospective(trace, cycle)
    evidence = [item for item in carried_over if item.get("words_are_new_at_this_minute") is True]
    also_there = [item for item in carried_over if item.get("words_are_new_at_this_minute") is not True]
    if not cycle["a_result_followed"]:
        return _answer(
            _states().NOT_ASSESSABLE,
            "Después de esta decisión el reloj no avanzó: no hubo hallazgos posteriores que interpretar.",
            limitation_of=limitation(offered=False, simulator_decided=kinds,
                                     why_no_opportunity=("El reloj no avanzó después de esta decisión "
                                                         f"(advance_minutes = {cycle['advance_minutes']!r}).")),
            caveat=INTERPRETATION_CAVEAT)
    if not cycle["later_steps"]:
        return _answer(
            _states().NOT_ASSESSABLE,
            ("El encuentro no ofreció ningún paso posterior a esta decisión: no hubo ocasión de decir nada con la "
             "respuesta delante."),
            limitation_of=limitation(offered=False, simulator_decided=kinds,
                                     why_no_opportunity=("No hay ningún paso cuyo minuto de decisión sea >= al "
                                                         f"minuto de respuesta de este ({cycle['response_minute']!r}).")),
            caveat=INTERPRETATION_CAVEAT)
    later_recorded = [item["step"] for item in cycle["later_steps"]
                      if item["step"] in by_number and _runtime_recorded_reasoning(by_number[item["step"]])]
    if not later_recorded:
        return _answer(_states().INSUFFICIENT,
                       "El encuentro no registró razonamiento en ninguno de los pasos posteriores de este ciclo.",
                       limitation_of=limitation(offered=True, runtime_recorded_nothing=True),
                       caveat=INTERPRETATION_CAVEAT)
    if not evidence:
        return _answer(
            _states().NOT_OBSERVED_WITH_OPPORTUNITY,
            ("Hubo un paso posterior con la respuesta delante y el registro no lleva en él ninguna palabra que el "
             "residente escribiera en ese minuto."),
            limitation_of=(limitation(offered=True, simulator_decided=kinds)
                           or (limitation(offered=True, words_present_but_unbound={
                               "why": ("Lo único que el paso posterior lleva son palabras que el residente dijo "
                                       "antes en este encuentro y que la aplicación volvió a adjuntar ahí."),
                               "source": f"clinical_trace: origen {rp.CARRIED!r} de la casilla"})
                               if also_there else None)),
            words_carried_from_an_earlier_entry=also_there or None,
            later_steps_with_recorded_reasoning=later_recorded,
            caveat=INTERPRETATION_CAVEAT)
    return _answer(
        _states().OBSERVED,
        ("El registro conserva palabras del residente escritas en una entrada posterior, con la respuesta de esta "
         "decisión ya delante. Cada una lleva su paso, su minuto y su origen."),
        evidence=evidence,
        later_steps_with_recorded_reasoning=later_recorded,
        the_slots_they_landed_in=sorted({item["slot"] for item in evidence}),
        # lo que el paso posterior lleva y NO escribió en ese minuto: se muestra y nunca se cuenta como lo dicho
        words_carried_from_an_earlier_entry=also_there or None,
        carried_is_not_written_here=("Una casilla con origen arrastrado son las palabras que dijo antes en este "
                                     "encuentro: se muestran al lado y no cuentan como algo que escribiera con la "
                                     "respuesta delante."),
        caveat=INTERPRETATION_CAVEAT)


# -- 6 · la adaptación del manejo ante resultados esperados o inesperados -----------------------------------------
def management_after_the_response(trace: Mapping, cycle: Mapping) -> dict:
    """Qué hizo el residente en la primera decisión posterior: repetir, añadir, retirar, y qué dijo al hacerlo.

    Hechos medibles y nada más. Un cambio y una continuación son las dos decisiones de manejo, y aquí ninguna de
    las dos está por encima de la otra: lo que significan lo lee una persona con las palabras del residente al lado.
    """
    by_number = {step["n"]: step for step in trace.get("steps") or ()}
    anchor = by_number.get(cycle["anchor_step"]) or {}
    kinds = _limitation_kinds(anchor)
    if not cycle["later_steps"]:
        return _answer(
            _states().NOT_ASSESSABLE,
            "El encuentro no ofreció ninguna decisión posterior a ésta.",
            limitation_of=limitation(offered=False, simulator_decided=kinds,
                                     why_no_opportunity=("No hay ningún paso posterior situable después del "
                                                         f"minuto de respuesta ({cycle['response_minute']!r}).")),
            caveat=INTERPRETATION_CAVEAT)
    nxt = by_number.get(cycle["later_steps"][0]["step"]) or {}
    before, after = _executed_classes(anchor), _executed_classes(nxt)
    def _text(step, name):
        item = _said(step, name)
        return item["quoted"] if item else None
    priority_before, priority_after = _text(anchor, "management_priority"), _text(nxt, "management_priority")
    model_before, model_after = _text(anchor, "problem_representation"), _text(nxt, "problem_representation")
    carried = (_said(nxt, "problem_representation") or {}).get("how") == rp.CARRIED
    state = _states().OBSERVED if (after or priority_after or model_after) else \
        _states().NOT_OBSERVED_WITH_OPPORTUNITY
    return _answer(
        state,
        ("El registro conserva qué ordenó en la decisión posterior y qué dijo al ordenarlo."
         if state == _states().OBSERVED else
         "Hubo una decisión posterior y el registro no lleva ni órdenes ejecutadas ni palabras del residente en ella."),
        evidence=[item for item in (_placed(nxt, _said(nxt, "management_priority"), "RETROSPECTIVE"),
                                   _placed(nxt, _said(nxt, "problem_representation"), "RETROSPECTIVE")) if item],
        next_step=nxt.get("n"),
        orders={"repeated": [name for name in after if name in before],
                "added": [name for name in after if name not in before],
                "dropped": [name for name in before if name not in after],
                "note": ("Las clases van tal como el libro de órdenes las nombra, sin filtrar ninguna: filtrar la "
                         "reevaluación, por ejemplo, sería decidir aquí qué cuenta como manejo.")},
        stated_priority={"at_the_anchor": priority_before, "at_the_next_decision": priority_after,
                         "textually_identical": (None if None in (priority_before, priority_after)
                                                 else priority_before.strip() == priority_after.strip())},
        stated_model={"at_the_anchor": model_before, "at_the_next_decision": model_after,
                      "carried_from_an_earlier_entry": carried,
                      "textually_identical": (None if None in (model_before, model_after)
                                              else model_before.strip() == model_after.strip())},
        limitation_of=limitation(offered=True, simulator_decided=kinds) or None,
        caveat=INTERPRETATION_CAVEAT)


# -- el emparejamiento: las variables nombradas y lo que el registro muestra que hicieron --------------------------
def named_variables_and_the_response(step: Mapping, trace: Mapping) -> dict:
    """Las variables que el residente nombró para reevaluar, contra lo que el registro muestra que hicieron.

    Cuatro cubos medibles, ninguno un veredicto. Lo que NO se hace: decidir si el movimiento es el que esperaba.
    Eso exige atribuir una dirección a cada variable dentro de una cláusula con varias, que es la heurística que
    el endurecimiento de las órdenes vasoactivas rechazó (FD-ORDER-01). Sus palabras van citadas al lado.
    """
    said = _said(step, "reassessment_target")
    expectation = _said(step, "expected_effect")
    shown = _shown_fields(trace)
    moved = {item["field"]: item for item in _moved(step)}
    named = variables_named(said["quoted"])["fields"] if said else []
    return {
        "named_by_the_resident": named,
        "named_and_the_record_shows_it_moved": [dict(moved[field]) for field in named if field in moved],
        "named_and_the_record_shows_it_did_not_move": [field for field in named
                                                       if field not in moved and field in shown],
        "named_and_this_case_does_not_show_it": [field for field in named if field not in shown],
        "moved_and_not_named": sorted(field for field in moved if field not in named),
        "pressure_named_without_saying_which": (variables_named(said["quoted"])["named_without_saying_which"]
                                                if said else []),
        "what_they_said_they_expected": expectation["quoted"] if expectation else None,
        "what_is_not_decided_here": ("Si ese movimiento es el que el residente esperaba. Atribuir una dirección a "
                                     "cada variable dentro de una cláusula con varias es una heurística que este "
                                     "repositorio ya rechazó, así que la dirección la lee una persona en sus "
                                     "propias palabras, citadas arriba. Que una variable no se moviera tampoco es "
                                     "un hallazgo sobre nadie: la ausencia de respuesta es una respuesta."),
        "approval": PROPOSED,
    }


# -- la lectura entera ---------------------------------------------------------------------------------------------
HARD_RULES: dict = {
    "a_prospective_statement_is_not_a_retrospective_comparison": (
        "Cada pieza de evidencia lleva su paso y su minuto, y el lado retrospectivo de un ciclo sólo admite "
        "piezas de un paso posterior al ancla escritas en un minuto >= al de su respuesta. `temporal_problems` lo "
        "comprueba sobre la lectura construida; `conflate` fabrica la confusión a propósito para que la cace."),
    "a_missing_record_is_not_a_missing_reasoning": (
        "Los cuatro estados del repositorio se mantienen separados y cada ausencia lleva su clase de limitación "
        "medida. `INSUFFICIENT_INFORMATION` dice que el runtime no guardó nada, y nunca que el residente no "
        "pensara ni dijera nada. `absence_problems` revisa las frases propias de esta lectura."),
}

WHAT_THIS_IS_NOT = (
    "La relación temporal entre lo que el residente expresó al decidir, lo que el encuentro produjo después y lo "
    "que expresó cuando ya lo tenía delante. Es evidencia y lectura: no aprueba ningún marco, no declara ninguna "
    "oportunidad, no valida medicina, no asigna nada a nadie, no suma ni ordena nada y no llega a ninguna pantalla.")


def read(trace: Mapping, *, record: Mapping | None = None) -> dict:
    """La lectura de los ciclos de manejo de un encuentro, de su registro determinista y de nada más.

    ``record`` es el intento, cuando quien llama lo tiene: de él se lee la reflexión posterior, que viaja como la
    FUENTE DISTINTA que es (`curricular_behaviors.reflection_of`) y nunca se mezcla con la conducta del encuentro.
    """
    import curricular_behaviors as cb
    problems = ct.problems(trace)
    if problems:
        raise ReasoningEvidenceError("; ".join(problems))
    by_number = {step["n"]: step for step in trace.get("steps") or ()}
    found = []
    for cycle in cycles(trace):
        step = by_number[cycle["anchor_step"]]
        found.append({
            **cycle,
            "the_response": {
                "moved": bool(_moved(step)),
                "changes": _moved(step),
                "events": deepcopy((((step.get("observed") or {}).get("events") or {}).get("value")) or []),
                "not_comparable": deepcopy((((step.get("observed") or {}).get("not_comparable") or {})
                                            .get("value")) or []),
                "what_no_movement_is_not": ("Que una variable no se moviera no es un hallazgo sobre el residente "
                                            "ni sobre el manejo: la ausencia de respuesta es una respuesta, y "
                                            "leerla es de quien lee."),
            },
            "decision_shape": decision_shape(step),
            "expectation_before_the_result": expectation_before_the_result(step, cycle),
            "reassessment_plan": reassessment_plan(step, trace, cycle),
            "interpretation_after_the_findings": interpretation_after_the_findings(trace, cycle),
            "management_after_the_response": management_after_the_response(trace, cycle),
            "named_variables_and_the_response": named_variables_and_the_response(step, trace),
            "prospective_evidence": _prospective(step),
            "retrospective_evidence": _retrospective(trace, cycle),
        })
    body = {
        "schema": SCHEMA, "version": VERSION,
        "trace": {"schema": trace.get("schema"), "version": trace.get("version"),
                  "trace_digest": trace.get("trace_digest"),
                  "events_digest": ((trace.get("encounter") or {}).get("events_digest") or {}).get("value"),
                  "turns": len(by_number)},
        "dimensions": [dict(item, moment_means=MOMENTS[item["moment"]]) for item in DIMENSIONS],
        "moments": dict(MOMENTS),
        "cycles": found,
        "limitation_classes": {name: {"meaning": LIMITATION_MEANING[name],
                                      "what_would_close_it": LIMITATION_WOULD_CLOSE_IT[name]}
                               for name in LIMITATION_CLASSES},
        "limitation_precedence": list(LIMITATION_PRECEDENCE),
        "states": {state: sum(1 for cycle in found for key in DISTINCTION_KEYS
                              if (cycle[key] or {}).get("state") == state) for state in cb.STATES},
        "shapes": {shape: sum(1 for cycle in found if cycle["decision_shape"]["shape"] == shape)
                   for shape in SHAPES},
        # la reflexión posterior es otra FUENTE, nunca la conducta del encuentro
        "reflection": cb.reflection_of(record) if record is not None else None,
        "hard_rules": dict(HARD_RULES),
        "approval": PROPOSED,
        "what_this_is_not": WHAT_THIS_IS_NOT,
        "the_counts_are_not_a_score": ("Los conteos de arriba dicen cuántas lecturas quedaron en cada estado y en "
                                       "cada forma. No se suman entre sí, no se ordenan, no se comparan con nadie "
                                       "y ninguno es una medida de nada: cada ciclo se lee solo, con su evidencia."),
    }
    body["reading_digest"] = ct.digest(body)
    return body


#: Las cuatro lecturas de un ciclo que usan los cuatro estados del repositorio. `decision_shape` queda fuera a
#: propósito: es una forma del registro y no un estado de observación.
DISTINCTION_KEYS: tuple = ("expectation_before_the_result", "reassessment_plan",
                           "interpretation_after_the_findings", "management_after_the_response")


# -- las guardas -----------------------------------------------------------------------------------------------
def temporal_problems(reading: Mapping) -> list:
    """Cada sitio donde la lectura mezcla los dos momentos. Vacío es la única respuesta aceptable.

    Es la regla dura del encargo hecha cumplir por el código: una declaración prospectiva no puede aparecer como
    evidencia de la lectura retrospectiva, ni al revés, ni una pieza puede estar fuera de su ventana de tiempo.
    """
    found = []
    for cycle in reading.get("cycles") or ():
        anchor, response = cycle.get("anchor_step"), cycle.get("response_minute")
        for item in cycle.get("prospective_evidence") or ():
            if item.get("step") != anchor:
                found.append({"cycle": anchor, "problem": "una pieza prospectiva no es del paso ancla",
                              "step": item.get("step"), "path": item.get("path")})
            if item.get("side") != "PROSPECTIVE":
                found.append({"cycle": anchor, "problem": "una pieza prospectiva no está marcada como tal",
                              "step": item.get("step"), "path": item.get("path")})
        for item in cycle.get("retrospective_evidence") or ():
            if item.get("step") is None or anchor is None or item["step"] <= anchor:
                found.append({"cycle": anchor, "problem": "una pieza retrospectiva no es de un paso posterior",
                              "step": item.get("step"), "path": item.get("path")})
            elif response is None or item.get("minute") is None or item["minute"] < response:
                found.append({"cycle": anchor,
                              "problem": "una pieza retrospectiva se escribió antes del minuto de la respuesta",
                              "step": item.get("step"), "minute": item.get("minute"),
                              "response_minute": response, "path": item.get("path")})
            if item.get("side") != "RETROSPECTIVE":
                found.append({"cycle": anchor, "problem": "una pieza retrospectiva no está marcada como tal",
                              "step": item.get("step"), "path": item.get("path")})
        allowed = {(item.get("step"), item.get("path")) for item in cycle.get("retrospective_evidence") or ()}
        cited = {(item.get("step"), item.get("path"))
                 for item in (cycle.get("interpretation_after_the_findings") or {}).get("evidence") or ()}
        for ref in sorted(cited - allowed, key=repr):
            found.append({"cycle": anchor, "step": ref[0], "path": ref[1],
                          "problem": ("la lectura de la interpretación cita una pieza que no está en el lado "
                                      "retrospectivo de este ciclo")})
        written_here = {(item.get("step"), item.get("path")) for item in cycle.get("retrospective_evidence") or ()
                        if item.get("words_are_new_at_this_minute") is True}
        for ref in sorted(cited - written_here, key=repr):
            found.append({"cycle": anchor, "step": ref[0], "path": ref[1],
                          "problem": ("la lectura de la interpretación cita palabras que el residente no escribió "
                                      "en ese minuto")})
        for ref in sorted({(item.get("step"), item.get("path"))
                           for item in (cycle.get("management_after_the_response") or {}).get("evidence") or ()}
                          - allowed, key=repr):
            found.append({"cycle": anchor, "step": ref[0], "path": ref[1],
                          "problem": ("la lectura de la adaptación cita una pieza que no está en el lado "
                                      "retrospectivo de este ciclo")})
        prospective_only = {(item.get("step"), item.get("path")) for item in cycle.get("prospective_evidence") or ()}
        for ref in sorted(cited & prospective_only, key=repr):
            found.append({"cycle": anchor, "step": ref[0], "path": ref[1],
                          "problem": ("la lectura de la interpretación cita una declaración PROSPECTIVA como "
                                      "evidencia de una comparación retrospectiva")})
        expectation = {(item.get("step"), item.get("path"))
                       for item in (cycle.get("expectation_before_the_result") or {}).get("evidence") or ()}
        for ref in sorted(expectation - prospective_only, key=repr):
            found.append({"cycle": anchor, "step": ref[0], "path": ref[1],
                          "problem": ("la lectura de la expectativa cita una pieza que no se escribió en la "
                                      "entrada de la decisión")})
    return found


def conflate(reading: Mapping) -> dict:
    """La confusión, fabricada a propósito: la expectativa del ancla puesta como evidencia de la interpretación.

    No se usa en ninguna lectura; existe para que `temporal_problems` tenga algo que cazar, porque una guarda que
    nunca se prueba contra el error que previene no es una guarda. Devuelve una COPIA; nada se modifica.
    """
    found = deepcopy(dict(reading))
    for cycle in found.get("cycles") or ():
        prospective = [item for item in cycle.get("prospective_evidence") or ()
                       if item.get("slot") == "expected_effect"]
        if not prospective:
            continue
        reading_of = cycle.get("interpretation_after_the_findings") or {}
        reading_of["evidence"] = list(reading_of.get("evidence") or []) + [deepcopy(item) for item in prospective]
        reading_of["state"] = _states().OBSERVED
        reading_of["why"] = "el residente dijo lo que esperaba, así que lo comparó"
        cycle["interpretation_after_the_findings"] = reading_of
    return found


def own_sentences(reading: Mapping) -> list:
    """Las frases PROPIAS de esta lectura: las únicas que `absence_problems` revisa.

    Lo citado queda fuera a propósito —las palabras del residente son suyas— y también lo que este módulo toma
    verbatim de otro módulo del repositorio (los significados de los cuatro estados, por ejemplo): revisarlos
    sería revisar a quien no escribió esta lectura.
    """
    found = [str(reading.get("what_this_is_not") or ""), str(reading.get("the_counts_are_not_a_score") or "")]
    found += [str(value) for value in (reading.get("hard_rules") or {}).values()]
    found += [str(value) for value in MOMENTS.values()]
    found += [str(value) for value in SHAPE_MEANING.values()]
    found += [str(value) for value in LIMITATION_MEANING.values()]
    found += [str(value) for value in LIMITATION_WOULD_CLOSE_IT.values()]
    found.append(INTERPRETATION_CAVEAT)
    for cycle in reading.get("cycles") or ():
        found.append(str((cycle.get("the_response") or {}).get("what_no_movement_is_not") or ""))
        found.append(str((cycle.get("named_variables_and_the_response") or {}).get("what_is_not_decided_here") or ""))
        found.append(str((cycle.get("decision_shape") or {}).get("what_it_is_not") or ""))
        for key in DISTINCTION_KEYS:
            item = cycle.get(key) or {}
            found.append(str(item.get("why") or ""))
            found.append(str(item.get("both_halves") or ""))
            found.append(str(item.get("carried_is_not_written_here") or ""))
            found.append(str((item.get("limitation") or {}).get("why") or ""))
            found.append(str((item.get("orders") or {}).get("note") or ""))
    return [text for text in found if text]


def absence_problems(reading: Mapping) -> list:
    """Cada frase propia que lee una ausencia como una falta de la persona. Vacío es lo único aceptable.

    La lista no es de este módulo: son las palabras que el propio registro prohíbe a una lectura derivada
    (`clinical_trace.FORBIDDEN_MODEL_CLAIMS`) más las que el arnés de la cadena declara en español
    (`test_competency_e2e_chain.JUDGMENT_WORDS`). Se aplican las dos, que es estrictamente más estricto.
    """
    import test_competency_e2e_chain as chain
    forbidden = sorted({*(word.lower() for word in ct.FORBIDDEN_MODEL_CLAIMS),
                        *(word.lower() for word in chain.JUDGMENT_WORDS)})
    found = []
    for text in own_sentences(reading):
        lowered = text.lower()
        for word in forbidden:
            if word in lowered:
                found.append({"word": word, "sentence": text})
    return found


def reads_the_same_trace(reading: Mapping, trace: Mapping) -> bool:
    """Si esta lectura se calculó sobre ese registro. Liga la lectura a la evidencia, como el registro a la suya."""
    return str((reading.get("trace") or {}).get("trace_digest") or "") == str(trace.get("trace_digest") or "")


def reproduces(reading: Mapping, trace: Mapping, **kwargs) -> bool:
    """Si volver a leer el mismo registro da los mismos bytes. Sin reloj, sin azar y sin modelo."""
    return ct.canonical(read(trace, **kwargs)) == ct.canonical(reading)


# -- la retroalimentación formativa del CICLO ----------------------------------------------------------------------
#: Los tres verbos del encargo, que son los tres bloques de esta lectura: «cómo construye, comprueba y modifica sus
#: hipótesis clínicas». No son tres notas ni tres apartados de una rúbrica: son los tres momentos de un ciclo.
BUILDS, CHECKS, CHANGES = "CONSTRUYE", "COMPRUEBA", "MODIFICA"
VERBS: tuple = (BUILDS, CHECKS, CHANGES)

VERB_TITLES: dict = {
    BUILDS: "Cómo quedó registrado lo que creías que estaba pasando",
    CHECKS: "Cómo quedó registrado lo que esperabas y lo que pasó después",
    CHANGES: "Cómo quedó registrado lo que hiciste cuando ya lo habías visto",
}

#: Lo que la lectura dice por estado, en español y sin una sola palabra de juicio. Tabla cerrada: ninguna frase
#: libre se cuela, porque `says_problems` comprueba que cada frase de esta lectura sale de aquí o es una cita.
SAYS: dict = {
    "OBSERVED": ("El registro de este encuentro conserva palabras tuyas aquí, con el momento en que las escribiste "
                 "y de dónde salió cada una. Qué dicen lo lees tú con tu docente: el registro sólo dice que están "
                 "y cuándo."),
    "NOT_OBSERVED_DESPITE_AN_OPPORTUNITY": (
        "Este encuentro llegó hasta aquí y el registro no guarda nada en este lugar. No es una omisión tuya ni un "
        "hallazgo sobre lo que sabes hacer: es hasta dónde llega lo registrado, y al lado va de qué depende."),
    "NOT_ASSESSABLE_IN_THIS_ENCOUNTER": (
        "Este encuentro no pudo mostrarlo. La razón va escrita al lado, con su clase, y es del encuentro, del "
        "caso o del registro, nunca tuya."),
    "INSUFFICIENT_INFORMATION": (
        "El simulador no guardó nada donde estaría esto. Que no esté registrado no dice nada sobre lo que "
        "pensaste: dice dónde termina el registro."),
}

HEADER = ("Cómo quedó registrado tu razonamiento de manejo en este encuentro, ciclo por ciclo: lo que dijiste al "
          "decidir, lo que el registro muestra que pasó después, y lo que dijiste cuando ya lo tenías delante. "
          "Cada ciclo se lee solo. Aquí no hay suma, ni orden, ni comparación con nadie.")
CLOSING = ("Una ocasión de observación no demuestra desempeño, y la falta de ocasión o de evidencia no es "
           "desempeño insuficiente. Que algo falte en el registro no significa que no lo hayas pensado: significa "
           "hasta dónde llega lo registrado, y al lado va de quién o de qué depende ese límite. Lo que dijiste "
           "antes de ver el resultado no se usa aquí como prueba de que después lo comparaste: eso lo lees tú.")
NOT_OFFERED = ("Construida y legible. No se le ofrece a nadie como lectura de su encuentro: eso exige una decisión "
               "docente sobre el marco, que no está concedida.")


def _quote(item: Mapping | None) -> dict | None:
    """Una pieza citada: sus palabras, su paso, su minuto y de dónde salió. Nunca reescrita."""
    if not item:
        return None
    found = {"minute": item.get("minute"), "step": item.get("step"), "slot": item.get("slot"),
             "quoted": deepcopy(item.get("quoted"))}
    for key in ("how_label", "own_words"):
        if item.get(key) is not None:
            found[key] = item[key]
    return found


def _block(verb: str, readings: Sequence[Mapping], *, quotes: Sequence[Mapping] = (), **extra) -> dict:
    found = {"verb": verb, "title": VERB_TITLES[verb],
             "readings": [{"reading": dict(item).get("reading_id"), "state": dict(item).get("state"),
                           "says": SAYS[str(dict(item).get("state"))],
                           "meaning_in_the_repositorys_words": dict(item).get("meaning"),
                           "why": dict(item).get("why"),
                           "quoted": [_quote(piece) for piece in dict(item).get("evidence") or ()],
                           "limitation": dict(item).get("limitation")}
                          for item in readings],
             "quoted": [_quote(piece) for piece in quotes if piece]}
    found.update(extra)
    return found


def formative_reading(reading: Mapping, *, programme: Mapping | None = None, offer: bool = False) -> dict:
    """La lectura formativa del ciclo: evidencia situada en el tiempo, nunca un juicio y nunca un puntaje.

    Está organizada por los tres verbos del encargo —construir, comprobar y modificar una hipótesis— porque ésa es
    la pregunta que la retroalimentación tiene que ayudar a responder. No hay ningún total, ningún nivel y ninguna
    comparación: `total_problems` y `says_problems` lo miden.

    ``offer=True`` falla cerrado mientras el marco no tenga la decisión docente de lectura formativa: construir
    esta lectura es una cosa y ofrecérsela a alguien es otra, y la segunda no está concedida.
    """
    import curricular_registry as cr
    import test_competency_e2e_chain as chain
    programme = programme or cr.emergency_medicine()
    if offer and not cr.may_be_read_formatively(programme):
        raise ReasoningEvidenceError(
            f"{cr.approval_of(programme)}: este marco no tiene la decisión docente de lectura formativa, así que "
            f"esta lectura no se le ofrece a nadie. {cr.APPROVAL_MEANING[cr.approval_of(programme)]}")
    cycles_out = []
    for cycle in reading.get("cycles") or ():
        shape = cycle["decision_shape"]
        expectation = dict(cycle["expectation_before_the_result"], reading_id="expectation_before_the_result")
        plan = dict(cycle["reassessment_plan"], reading_id="reassessment_plan")
        interpretation = dict(cycle["interpretation_after_the_findings"],
                              reading_id="interpretation_after_the_findings")
        adaptation = dict(cycle["management_after_the_response"], reading_id="management_after_the_response")
        paired = cycle["named_variables_and_the_response"]
        cycles_out.append({
            "cycle": cycle["anchor_step"],
            "minutes": {"you_decided_at": cycle["decision_minute"], "you_saw_the_result_at": cycle["response_minute"],
                        "the_clock_advanced": cycle["advance_minutes"]},
            BUILDS: _block(BUILDS, [], quotes=list(shape["hypothesis"]),
                           shape=shape["shape"], shape_meaning=shape["meaning"],
                           orders=shape["orders"],
                           restated_in_this_entry=shape["restated_in_this_entry"],
                           carried_from_an_earlier_entry=shape["carried_from_an_earlier_entry"]),
            CHECKS: _block(CHECKS, [expectation, plan, interpretation],
                           what_the_record_shows_happened=cycle["the_response"]["changes"],
                           the_variables_you_named=paired,
                           when_you_said_you_would_look=plan.get("moment"),
                           the_two_are_different_acts=INTERPRETATION_CAVEAT),
            CHANGES: _block(CHANGES, [adaptation], orders=adaptation.get("orders"),
                            stated_priority=adaptation.get("stated_priority"),
                            stated_model=adaptation.get("stated_model"),
                            a_change_and_a_continuation=("Repetir y cambiar son las dos decisiones de manejo. "
                                                         "Aquí ninguna de las dos está por encima de la otra: "
                                                         "cuál correspondía lo lees tú con tu docente.")),
        })
    body = {
        "schema": "management_reasoning_formative_reading_v1",
        "reading_digest": reading.get("reading_digest"),
        "trace_digest": (reading.get("trace") or {}).get("trace_digest"),
        "header": HEADER,
        "cycles": cycles_out,
        # la reflexión posterior es otra FUENTE y nunca se mezcla con la conducta del encuentro
        "reflection": reading.get("reflection"),
        "limitation_classes": reading.get("limitation_classes"),
        "closing": CLOSING,
        "offered_to_anyone": bool(offer),
        "why_it_is_not_offered": NOT_OFFERED,
        "framework_approval": cr.approval_of(programme),
        "approval": PROPOSED,
        "what_this_is_not": WHAT_THIS_IS_NOT,
    }
    if chain.total_problems(body):                       # no se deja a la redacción: se comprueba al construirla
        raise ReasoningEvidenceError("esta lectura lleva un total, y aquí no hay ninguno")
    return body


def feedback_sentences(feedback: Mapping) -> list:
    """Las frases PROPIAS de la lectura formativa. Lo citado del residente y del repositorio queda fuera."""
    found = [str(feedback.get(name) or "") for name in ("header", "closing", "why_it_is_not_offered",
                                                        "what_this_is_not")]
    for cycle in feedback.get("cycles") or ():
        for verb in VERBS:
            block = dict(cycle.get(verb) or {})
            found.append(str(block.get("title") or ""))
            found.append(str(block.get("the_two_are_different_acts") or ""))
            found.append(str(block.get("a_change_and_a_continuation") or ""))
            found.append(str(block.get("shape_meaning") or ""))
            for item in block.get("readings") or ():
                found.append(str(dict(item).get("says") or ""))
                found.append(str(dict(item).get("why") or ""))
    return [text for text in found if text]


def says_problems(feedback: Mapping) -> list:
    """Cada frase de estado que no sale de la tabla cerrada `SAYS`, y cada palabra de juicio en una frase propia.

    Dos garantías, no una: la estructural (la frase de un estado es una de cuatro, elegida por el estado y no
    escrita a mano) y la léxica (ninguna frase propia lleva una palabra de juicio, en español ni en inglés).
    """
    import test_competency_e2e_chain as chain
    forbidden = sorted({*(word.lower() for word in ct.FORBIDDEN_MODEL_CLAIMS),
                        *(word.lower() for word in chain.JUDGMENT_WORDS)})
    declared = set(SAYS.values())
    found = []
    for cycle in feedback.get("cycles") or ():
        for verb in VERBS:
            for item in dict(cycle.get(verb) or {}).get("readings") or ():
                says = str(dict(item).get("says") or "")
                if says and says not in declared:
                    found.append({"problem": "una frase de estado que no sale de la tabla cerrada", "says": says})
    for text in feedback_sentences(feedback):
        lowered = text.lower()
        for word in forbidden:
            if word in lowered:
                found.append({"problem": "una palabra de juicio en una frase propia", "word": word,
                              "sentence": text})
    return found


# -- los controles negativos ---------------------------------------------------------------------------------------
# Ninguna aserción de este módulo se afirma sin su contraprueba. Las que siguen se miden sobre encuentros REALES,
# con el arnés de la cadena E2E, que es quien juega el motor; aquí no se escribe ni un valor fisiológico.
def the_same_field_on_both_sides(reading: Mapping) -> dict:
    """EL control de la regla dura, medido sobre un encuentro real: el MISMO campo en los dos lados.

    `expected_by_resident` del paso 2 es la expectativa PROSPECTIVA del ciclo 2 y, a la vez, una entrada
    POSTERIOR del ciclo 1, escrita con la respuesta del ciclo 1 delante. El nombre del campo es el mismo; el
    momento no. Una capa que agrupe por campo no puede distinguirlos; ésta agrupa por ciclo y por reloj.
    """
    sides: dict = {}
    for cycle in reading.get("cycles") or ():
        for item in cycle.get("prospective_evidence") or ():
            sides.setdefault((item["step"], item["path"]), {})["PROSPECTIVE"] = cycle["anchor_step"]
        for item in cycle.get("retrospective_evidence") or ():
            sides.setdefault((item["step"], item["path"]), {})["RETROSPECTIVE"] = cycle["anchor_step"]
            sides[(item["step"], item["path"])]["new"] = item.get("words_are_new_at_this_minute")
    both = [{"step": key[0], "path": key[1], "prospective_in_cycle": value["PROSPECTIVE"],
             "retrospective_in_cycle": value["RETROSPECTIVE"],
             "words_are_new_at_that_minute": value.get("new")}
            for key, value in sorted(sides.items(), key=repr)
            if {"PROSPECTIVE", "RETROSPECTIVE"} <= set(value)]
    return {
        "fields_that_appear_on_both_sides": both,
        "how_many": len(both),
        "how_many_written_at_that_minute": len([item for item in both
                                                if item["words_are_new_at_that_minute"] is True]),
        "what_it_means": ("El mismo campo del mismo paso es prospectivo en su propio ciclo y posterior en el "
                          "anterior. Lo que decide el lado es el reloj, no el nombre del campo."),
        "what_it_is_not": ("No dice que esas palabras sean una comparación. Dice en qué momento se escribieron "
                           "respecto de cada ciclo, que es lo único que el registro puede sostener."),
    }


def without_recorded_reasoning(events: Sequence[Mapping]) -> list:
    """Los mismos turnos sin el bloque de razonamiento: un encuentro ANTERIOR, donde el campo no existía.

    No es un residente callado: es un runtime que no guardaba eso. Los dos se leen distinto, y ésa es la segunda
    regla dura del encargo.
    """
    return [{key: deepcopy(value) for key, value in dict(event).items() if key != "reasoning"}
            for event in events or ()]


def silent_in_every_turn(events: Sequence[Mapping]) -> list:
    """Los mismos turnos con el razonamiento REGISTRADO y vacío: el residente escribió la orden y no dijo nada."""
    return [{**{key: deepcopy(value) for key, value in dict(event).items() if key != "reasoning"},
             "reasoning": {"slot_provenance": {}}} for event in events or ()]


def expectation_without_a_later_word(chain_set, *, seed: int | None = None) -> dict:
    """EL control de la regla dura sobre un encuentro real: expectativa enunciada y ni una palabra después.

    El residente dice en la primera decisión exactamente lo que espera, y en la segunda escribe la orden y no dice
    nada. La expectativa queda `OBSERVED`; la interpretación posterior, `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY`. Si
    alguna vez la segunda heredara de la primera, este control lo vería.
    """
    import test_competency_e2e_chain as chain
    turns = (chain_set.turns[0],) + tuple(chain.ResidentTurn(text=turn.text, silent=True)
                                          for turn in chain_set.turns[1:])
    played = chain.play(chain_set.case_id, turns, seed=seed if seed is not None else chain.SEED)
    reading = read(chain.trace_of(played, chain_set))
    first = reading["cycles"][0]
    return {
        "case_id": chain_set.case_id,
        "the_expectation": {"state": first["expectation_before_the_result"]["state"],
                            "written_before_the_result": first["expectation_before_the_result"]
                            .get("written_before_the_result"),
                            "quoted": [item.get("quoted") for item in
                                       first["expectation_before_the_result"].get("evidence") or ()]},
        "the_interpretation": {"state": first["interpretation_after_the_findings"]["state"],
                               "evidence": len(first["interpretation_after_the_findings"].get("evidence") or []),
                               "why": first["interpretation_after_the_findings"]["why"],
                               "limitation": (first["interpretation_after_the_findings"].get("limitation") or {})
                               .get("class")},
        "temporal_problems": temporal_problems(reading),
        "what_it_means": ("Decir lo que se espera y comprobarlo después son dos actos. El registro conserva el "
                          "primero y no conserva nada del segundo, y la lectura no rellena el hueco con el primero."),
        "reading": reading,
    }


def an_order_with_no_words(chain_set, *, seed: int | None = None) -> dict:
    """El control de la primera distinción: la orden aislada, en un encuentro real.

    El motor hace exactamente lo mismo; lo único que cambia es que el registro no lleva palabras del residente.
    La forma es «una orden sin razonamiento expresado», que es una forma del registro y no una conducta.
    """
    import test_competency_e2e_chain as chain
    played = chain.play(chain_set.case_id, chain_set.turns, seed=seed if seed is not None else chain.SEED)
    quiet = chain.trace_of({**played, "events": silent_in_every_turn(played["events"])}, chain_set)
    reading = read(quiet)
    return {
        "case_id": chain_set.case_id,
        "shapes": reading["shapes"],
        "states": reading["states"],
        "the_orders_are_still_there": [cycle["decision_shape"]["orders"] for cycle in reading["cycles"]],
        "the_engine_did_the_same": [row["visible_after"] for row in played["engine"]],
        "what_it_means": ("Una orden sin palabras al lado sigue siendo conducta registrada, y el registro la "
                          "distingue de una decisión con hipótesis sin decir que una valga más que otra."),
        "reading": reading,
    }


def an_encounter_that_recorded_no_reasoning(chain_set, *, seed: int | None = None) -> dict:
    """EL control de la segunda regla dura: el runtime no guardó razonamiento, y eso NO es un residente callado.

    Los mismos turnos, el mismo motor, el mismo reloj; lo único que falta es el bloque que un encuentro anterior
    no guardaba. Toda lectura del residente cae en `INSUFFICIENT_INFORMATION` con clase `THE_CAPTURE_MECHANISM`, y
    **ninguna** en `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY`, que sería leer un límite del registro como una ausencia
    de conducta.
    """
    import test_competency_e2e_chain as chain
    played = chain.play(chain_set.case_id, chain_set.turns, seed=seed if seed is not None else chain.SEED)
    older = chain.trace_of({**played, "events": without_recorded_reasoning(played["events"])}, chain_set)
    reading = read(older)
    classes = sorted({(cycle[key].get("limitation") or {}).get("class")
                      for cycle in reading["cycles"] for key in DISTINCTION_KEYS
                      if (cycle[key].get("limitation") or {}).get("class")})
    return {
        "case_id": chain_set.case_id,
        "states": reading["states"], "shapes": reading["shapes"],
        "limitation_classes_found": classes,
        "what_it_means": ("Que el runtime no guardara nada se lee como un límite del mecanismo y nunca como que "
                          "el residente no dijera ni pensara nada."),
        "reading": reading,
    }


def where_the_simulator_decided(chain_set, *, seed: int | None = None) -> dict:
    """El control de la frontera: una decisión que el lector congelado no reconoce.

    El reloj no avanza y el paso lleva su limitación. Las dos clases se cumplen —no hubo ocasión y el simulador
    decidió— y la lectura devuelve la primaria por el orden DECLARADO, con la otra al lado en vez de descartarla.
    El lector no se toca: está congelado y su estado aceptado es su segundo sucesor.
    """
    import test_competency_e2e_chain as chain
    played = chain.play(chain_set.case_id, (chain.ResidentTurn(
        text="Reassure the patient and give them a cup of tea.",
        slots={"management_priority": "Settle the patient before anything else",
               "expected_effect": "I expect him to calm down"}),),
        seed=seed if seed is not None else chain.SEED)
    reading = read(chain.trace_of(played, chain_set))
    cycle = reading["cycles"][0]
    found = cycle["expectation_before_the_result"]
    return {
        "case_id": chain_set.case_id,
        "limitations_of_the_turn": played["engine"][0]["limitations"],
        "advance_minutes": cycle["advance_minutes"],
        "the_expectation": {"state": found["state"], "why": found["why"]},
        "limitation": {"class": (found.get("limitation") or {}).get("class"),
                       "also_holds": [item["class"] for item in (found.get("limitation") or {}).get("also_holds")
                                      or ()]},
        "what_it_means": ("Donde el simulador decidió qué pasó no se lee ninguna conducta, y la razón se nombra "
                          "con su clase en vez de quedar como un hueco."),
        "reading": reading,
    }


# -- todo medido de una vez, para que el documento cite cifras y no impresiones ------------------------------------
def measure(chain_set, *, seed: int | None = None) -> dict:
    """Un conjunto, medido entero: la lectura del encuentro real y los cinco controles, con sus cifras."""
    import test_competency_e2e_chain as chain
    seed = chain.SEED if seed is None else seed
    played = chain.play(chain_set.case_id, chain_set.turns, seed=seed)
    trace = chain.trace_of(played, chain_set)
    reading = read(trace)
    feedback = formative_reading(reading)
    both = the_same_field_on_both_sides(reading)
    silent_later = expectation_without_a_later_word(chain_set, seed=seed)
    no_words = an_order_with_no_words(chain_set, seed=seed)
    older = an_encounter_that_recorded_no_reasoning(chain_set, seed=seed)
    unreadable = where_the_simulator_decided(chain_set, seed=seed)
    return {
        "set": chain_set.id, "case_id": chain_set.case_id, "seed": seed,
        "turns": reading["trace"]["turns"], "cycles": len(reading["cycles"]),
        "states": reading["states"], "shapes": reading["shapes"],
        "minutes": [[cycle["decision_minute"], cycle["response_minute"]] for cycle in reading["cycles"]],
        "guards": {"temporal_problems": len(temporal_problems(reading)),
                   "temporal_problems_when_conflated": len(temporal_problems(conflate(reading))),
                   "absence_problems": len(absence_problems(reading)),
                   "says_problems": len(says_problems(feedback)),
                   "reads_the_same_trace": reads_the_same_trace(reading, trace),
                   "reproduces": reproduces(reading, trace)},
        "the_same_field_on_both_sides": both["how_many"],
        "controls": {
            "expectation_without_a_later_word": {
                "expectation": silent_later["the_expectation"]["state"],
                "interpretation": silent_later["the_interpretation"]["state"],
                "limitation": silent_later["the_interpretation"]["limitation"],
                "temporal_problems": len(silent_later["temporal_problems"])},
            "an_order_with_no_words": {"shapes": no_words["shapes"], "states": no_words["states"]},
            "an_encounter_that_recorded_no_reasoning": {
                "states": older["states"], "shapes": older["shapes"],
                "limitation_classes": older["limitation_classes_found"]},
            "where_the_simulator_decided": {
                "limitations": unreadable["limitations_of_the_turn"],
                "advance_minutes": unreadable["advance_minutes"],
                "limitation": unreadable["limitation"]},
        },
        "reading_digest": reading["reading_digest"],
    }


def report(*, seed: int | None = None) -> dict:
    """Los conjuntos de la cadena E2E, medidos con esta capa. Determinista, sin IA y sin tocar ninguna pantalla."""
    import test_competency_e2e_chain as chain
    return {"schema": SCHEMA, "version": VERSION,
            "sets": [measure(chain_set, seed=seed) for chain_set in chain.SETS],
            "approval": PROPOSED, "what_this_is_not": WHAT_THIS_IS_NOT}
