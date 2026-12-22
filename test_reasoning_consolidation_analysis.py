"""FD-REAS2-01: la SECUENCIA del razonamiento de manejo, consolidada en una sola lectura del registro.

    hipótesis -> decisión -> expectativa -> respuesta -> reevaluación -> interpretación -> nueva decisión

QUÉ YA ESTABA MEDIDO, y no se rehace aquí. `test_reasoning_evidence` (FD-REASON-01) lee los siete eslabones por
CICLO, con los cuatro estados del repositorio y las cuatro clases de limitación.
`test_reasoning_adaptation_analysis` (FD-ADAPT-01) estrecha la unidad al PAR CONSECUTIVO, cruza los dos lados por
indicador y cruza el cambio de decisión con la cita de una respuesta observada, todo detrás de la compuerta
`as_retrospective` y sus siete razones. Las dos capas se importan y se usan enteras; ninguna se copia y ninguna se
relaja: esta capa **vuelve a pasar** por la misma compuerta y, donde cuenta algo más, lo dice y dice por qué.

QUÉ AÑADE ESTE MÓDULO, que es lo que el encargo pide y ninguna capa anterior tiene:

1. **La secuencia como una sola lectura.** Las dos capas anteriores leen la misma pareja de pasos desde dos sitios:
   el ciclo trae la hipótesis, la expectativa y el plan; el par trae la interpretación y la adaptación. Aquí se
   JUNTAN por el paso ancla, de modo que los siete eslabones de un mismo tramo se leen en su orden, cada uno con su
   estado, su cita y su clase de limitación. Juntarlos no añade evidencia: añade que se puedan leer seguidos.
2. **La reflexión posterior, LIGADA a la decisión de la que habla** (`TD-280`), por el identificador que el propio
   intento guarda (`decision-{n}`, `decisions-{a}-{b}`), resuelto contra los pasos EJECUTADOS del registro —que es
   lo que ese identificador cuenta—, con el minuto de esa decisión y bajo su propia fuente. Nunca entra en el par:
   `as_retrospective_conduct` la rechaza por ser de otro momento, y una guarda comprueba que no esté en ninguno de
   los dos lados.
3. **La dirección de cada PREGUNTA de la revisión, hecha cumplir por el código** (`TD-281`). El intento marca el
   bloque entero `retrospective: True` y tres de sus cuatro preguntas no preguntan por lo que ya pasó. Aquí una
   respuesta sólo se admite como lectura de lo que pasó si la PREGUNTA que contesta mira hacia atrás; las otras tres
   se conservan citadas, con la razón por la que no se admiten, y nunca se cuentan juntas.
4. **La comparación expectativa↔resultado, capturada por el TEXTO y medida frase por frase** (`TD-282`). La regla
   estructural de la capa anterior no cuenta una comparación escrita dentro de una casilla que mira adelante. Esta
   capa la cuenta APARTE, con un léxico declarado de dos lados —lo que el residente ya había dicho y lo que el
   encuentro le mostró—, exigiendo los dos lados en la MISMA frase, y sin tocar una sola de las cinco condiciones
   temporales: la pieza pasa antes por la compuerta y sólo se admite la que ésta rechazó **únicamente** por la
   dirección de la casilla. Lo que esta lectura deja fuera está declarado, frase por frase, en `WHAT_IT_LEAVES_OUT`.
5. **La adaptación ante un resultado que el residente dice que no esperaba**, distinguida de la que no lo dice: el
   cambio de decisión se cruza con lo que sus palabras posteriores DICEN de la diferencia, clasificando la FRASE y
   nunca la fisiología. Que un resultado fuera inesperado no está en el registro; lo que está es lo que él escribió.
6. **La retroalimentación formativa de la secuencia**: los siete eslabones en su orden, con sus palabras citadas y
   la frase de su estado tomada de la tabla cerrada de la capa anterior. Sin un solo número que no sea un minuto o
   un número de paso: `counting_problems` lo comprueba sobre la salida entera.

LAS DOS REGLAS DURAS SIGUEN SIENDO LAS MISMAS, y aquí se vuelven a hacer cumplir:

* una declaración prospectiva no es evidencia de una comparación retrospectiva. `conflate_the_comparison` pone la
  frase de comparación REAL del material dentro de la casilla del paso que decidió y la compuerta la rechaza igual,
  porque lo que la distingue no es lo que dice: es el momento en que se escribió;
* la ausencia de información registrada no es ausencia de razonamiento. Cada eslabón que falta lleva una de las
  cuatro clases de limitación del encargo, por `mre.limitation`, y ninguna salida dice «desempeño insuficiente».

NINGÚN PUNTAJE. No hay grado, porcentaje, promedio, nivel ni orden. La retroalimentación no lleva ningún conteo, y
los conteos de la lectura se mueven con el material: el mismo texto da un número distinto según lo que el encuentro
ofreció, así que no ordenan a dos personas.

NINGÚN CUESTIONARIO NUEVO. No se añade una casilla, una pregunta ni un formulario: las preguntas se leen del propio
módulo de la aplicación con `ast`, y la única exteriorización que se usa es la que el encuentro ya registra.

SIN IA, sin reloj, sin azar y sin escritura: no se importa ningún proveedor, no se llama a ningún modelo, no se
persiste nada, no se toca `clinical_core/`, el lector, las instantáneas ni las concesiones, y ninguna pantalla
importa este módulo. El prefijo `test_` es el que exigen las guardas de conteo de módulos raíz del repositorio.
"""
from __future__ import annotations

import re
from copy import deepcopy
from typing import Any, Mapping, Sequence

import clinical_trace as ct
import curricular_behaviors as cb
import reasoning_provenance as rp
import test_reasoning_adaptation_analysis as mra
import test_reasoning_evidence as mre

SCHEMA = "management_reasoning_consolidation_v1"
VERSION = "MRC-1"

#: Hasta que una decisión docente diga otra cosa. Viaja con todo lo que este módulo construye.
PROPOSED = mre.PROPOSED

WHAT_THIS_IS_NOT: tuple = (
    "No es un juicio: que la secuencia tenga sus siete eslabones no es mejor manejo, y que le falten no es peor.",
    "No mide a nadie: ninguna cifra resume un encuentro, nada se divide entre nada y nada se ordena.",
    "No dice que una comparación ocurrió: dice que el registro conserva, o no, una frase suya que nombra a la vez "
    "lo que había dicho y lo que el encuentro le mostró, y que una persona la lee.",
    "No dice que un resultado fuera inesperado: eso no está en el registro. Dice qué dicen sus palabras.",
    "No añade ninguna casilla, ninguna pregunta y ningún cuestionario: lee lo que el encuentro ya registra.",
    "No ofrece nada a nadie: la lectura formativa falla cerrado mientras el marco no tenga la decisión docente.",
)


class ConsolidationError(ValueError):
    """Una lectura que este módulo no puede construir como exige, o una confusión de momentos que la guarda caza."""


# == 1 · la secuencia ==============================================================================================
#: Los siete eslabones del encargo, en su orden, y QUÉ LECTURA responde por cada uno. Las dimensiones, sus campos y
#: su momento no se declaran aquí: son las de `mre.DIMENSIONS`, que esta capa lee tal cual. Lo que se declara es el
#: puente, que es lo que faltaba: de qué capa sale cada eslabón cuando los siete se leen seguidos.
ANSWERED_BY: dict = {
    "HYPOTHESIS": ("the_cycle.decision_shape",
                   "La forma del registro en la entrada que decidió: si lleva, al lado de la orden, lo que el "
                   "residente dijo que estaba pasando, y si lo reenunció aquí o se arrastró de antes."),
    "DECISION": ("the_cycle.decision_shape.orders",
                 "El libro de órdenes de esa entrada, con la clase y el destino de cada orden tal como el libro "
                 "las nombra."),
    "EXPECTATION": ("the_cycle.expectation_before_the_result",
                    "Si el registro conserva lo que dijo que esperaba, escrito antes de que hubiera resultado."),
    "RESPONSE": ("the_cycle.the_response",
                 "Lo que el encuentro produjo entre el minuto de la decisión y el de la respuesta. No es conducta "
                 "de nadie: es lo que el simulador hizo."),
    "REASSESSMENT": ("the_cycle.reassessment_plan",
                     "Qué variables dijo que iba a reevaluar y en qué momento, cada mitad con su fuente."),
    "INTERPRETATION": ("the_pair.interpretation_of_the_response",
                       "Si el paso CONSECUTIVO lleva palabras suyas escritas en ese minuto, con la respuesta ya "
                       "delante, en una casilla que mira hacia atrás; y, aparte, si alguna frase suya nombra a la "
                       "vez lo que había dicho y lo que vio."),
    "NEW_DECISION": ("the_pair.adaptation",
                     "Si las clases de órdenes ejecutadas cambiaron en el paso consecutivo, y si el registro lleva "
                     "en ese minuto una cita de la respuesta observada."),
}


def sequence() -> list:
    """Los siete eslabones declarados: el campo y el momento de `mre`, y la lectura de esta capa que responde."""
    found = []
    for item in mre.DIMENSIONS:
        reading, says = ANSWERED_BY[item["id"]]
        found.append({**deepcopy(dict(item)), "moment_means": mre.MOMENTS[item["moment"]],
                      "answered_by": reading, "what_that_reading_says": says, "approval": PROPOSED})
    return found


# == 2 · la reflexión posterior, ligada a su decisión ==============================================================
#: El identificador que el intento guarda cuenta DECISIONES EJECUTADAS, no pasos del registro. En un encuentro donde
#: todo turno se ejecutó los dos números coinciden; en uno donde un turno no se ejecutó, no. Suponer que coinciden
#: sería ligar una reflexión a la decisión equivocada, así que se resuelve contra los pasos ejecutados y se dice si
#: en ESTE registro coinciden.
EXECUTED_STATUSES: tuple = (ct.EXECUTED, "terminal_locked")
EXECUTED_SOURCE = ("app._reflect_compare_items / app._review_prompt_records: la revisión enumera los eventos con "
                   "execution_status en {'executed', 'terminal_locked'}")

LINKED = "LINKED_TO_THE_DECISION_BY_THE_IDENTIFIER_THE_ATTEMPT_STORED"
LINKED_RANGE = "LINKED_TO_A_RANGE_OF_DECISIONS_BY_THE_IDENTIFIER_THE_ATTEMPT_STORED"
NO_SUCH_DECISION = "THE_IDENTIFIER_NAMES_A_DECISION_THIS_RECORD_DOES_NOT_HAVE"
SHAPE_NOT_DECLARED = "THE_SHAPE_OF_THIS_IDENTIFIER_IS_NOT_DECLARED_SO_IT_IS_NOT_GUESSED"
LINK_STATES: tuple = (LINKED, LINKED_RANGE, NO_SUCH_DECISION, SHAPE_NOT_DECLARED)

#: Por qué una respuesta de la revisión no puede leerse como la lectura de lo que pasó. Son las razones que la
#: segunda compuerta devuelve, una por una, para que el control positivo compruebe cuál se aplicó.
AFTER_THE_ENCOUNTER = "WORDS_WRITTEN_AFTER_THE_ENCOUNTER_ARE_NOT_CONDUCT_INSIDE_IT"
FORWARD_QUESTION = "THE_QUESTION_THIS_ANSWERS_ASKS_WHAT_WOULD_BE_DONE_NEXT"
BOTH_AT_ONCE = "THE_QUESTION_THIS_ANSWERS_ASKS_FOR_A_PAST_FINDING_AND_A_NEXT_STEP_AT_ONCE"
QUESTION_NOT_DECLARED = "THE_APPLICATION_DECLARES_NO_REVIEW_QUESTION_FOR_THIS_FIELD"
REFLECTION_GATE_REASONS: tuple = (AFTER_THE_ENCOUNTER, FORWARD_QUESTION, BOTH_AT_ONCE, QUESTION_NOT_DECLARED,
                                  mra.NOT_THE_RESIDENT)

#: Lo que acompaña SIEMPRE a la reflexión ligada, se admita o no la respuesta. Es la frontera del encargo escrita
#: donde no se pueda saltar.
REFLECTION_CAVEAT = (
    "Esto se escribió DESPUÉS de que el encuentro cerrara, con todo él delante. Es una fuente distinta de la "
    "conducta del encuentro y nunca se mezcla con ella: no cierra ningún eslabón de un paso, no vuelve observada "
    "ninguna comparación dentro del encuentro y no sustituye a la casilla que el encuentro no tiene. El minuto que "
    "lleva es el de la DECISIÓN de la que habla, no el minuto en que escribió estas palabras: el intento no guarda "
    "cuándo las escribió.")


def _executed_steps(trace: Mapping) -> list:
    return [step for step in trace.get("steps") or ()
            if str((((step.get("action") or {}).get("execution_status") or {}).get("value")) or "")
            in EXECUTED_STATUSES]


def _decision_index(trace: Mapping, number: Any) -> dict | None:
    """El paso del registro que es la n-ésima decisión EJECUTADA, con sus dos minutos. `None` si no existe."""
    executed = _executed_steps(trace)
    if not isinstance(number, int) or number < 1 or number > len(executed):
        return None
    step = executed[number - 1]
    return {"step": step["n"], "decided_at_minute": mre._minute(step, "decision_minute"),
            "saw_the_result_at_minute": mre._minute(step, "response_minute"),
            "this_identifier_counts_executed_decisions": True,
            "in_this_record_the_executed_number_and_the_step_number_coincide":
                len(executed) == len(list(trace.get("steps") or ()))}


def as_a_reading_of_what_happened(answer: Mapping) -> dict:
    """La misma respuesta, admitida como lectura de lo que pasó, o `ConsolidationError` con la razón exacta.

    Es `TD-281` hecho cumplir por el código. El intento marca el bloque ENTERO `retrospective: True`, y de las
    cuatro preguntas que la aplicación declara sólo una pregunta por lo que ya pasó. Aquí se admite la respuesta
    **por la pregunta que contesta**, nunca por la marca del bloque y nunca por lo que la respuesta diga: una
    pregunta que mira adelante recoge una declaración prospectiva, y contarla sería la confusión que el mandato
    prohíbe. La que pide un hallazgo pasado y un paso siguiente en la MISMA pregunta tampoco se admite, porque
    partir su respuesta en dos exigiría decidir por el residente qué mitad es cuál.
    """
    item = dict(answer or {})
    try:
        mra.as_the_residents_words(item)
    except mra.AdaptationError as caught:                 # la misma negativa, con el error de esta capa
        raise ConsolidationError(str(caught)) from caught
    if item.get("source") != cb.AFTER_THE_ENCOUNTER:
        raise ConsolidationError(f"{mra.NOT_THE_RESIDENT}: source={item.get('source')!r}")
    tense = item.get("the_question_asks_about")
    if tense == mra.ASKS_ABOUT_WHAT_COMES_NEXT:
        raise ConsolidationError(f"{FORWARD_QUESTION}: {item.get('the_question_it_answers')!r}")
    if tense == mra.ASKS_BOTH:
        raise ConsolidationError(f"{BOTH_AT_ONCE}: {item.get('the_question_it_answers')!r}")
    if tense != mra.ASKS_ABOUT_WHAT_HAPPENED:
        raise ConsolidationError(f"{QUESTION_NOT_DECLARED}: field={item.get('field')!r}, tense={tense!r}")
    return {**item, "the_question_it_answers_looks": "BACKWARD"}


def as_retrospective_conduct(piece: Mapping, *, anchor_step: int, response_minute: Any) -> dict:
    """La compuerta del par, con una negativa ANTES: lo escrito tras el encuentro no es conducta dentro de él.

    No relaja nada: las siete razones de `mra.as_retrospective` se evalúan igual y en el mismo orden. Lo único que
    añade es que una pieza de la revisión posterior se rechace por lo que ES —otra fuente y otro momento— y no por
    casualidad, que es lo que pasaría si se dejara caer en la razón genérica del lado equivocado.
    """
    item = dict(piece or {})
    if item.get("source") == cb.AFTER_THE_ENCOUNTER:
        raise ConsolidationError(f"{AFTER_THE_ENCOUNTER}: source={item.get('source')!r}, "
                                 f"review_id={item.get('review_id')!r}")
    try:
        return mra.as_retrospective(item, anchor_step=anchor_step, response_minute=response_minute)
    except mra.AdaptationError as caught:
        raise ConsolidationError(str(caught)) from caught


def reflection_linked_to_its_decision(trace: Mapping, record: Mapping | None) -> dict:
    """La reflexión posterior del intento, ligada por su identificador a la decisión de la que habla.

    `TD-280`: el encuentro no tiene casilla donde el residente diga qué vio, y el único mecanismo que se lo
    pregunta es esta revisión, POSTERIOR. Lo que faltaba no era la pregunta —ya existe— sino que su respuesta
    quedara ligada al paso del que habla, con su minuto y declarando que es otra fuente. Eso es lo que hace esta
    función, y no hace nada más: no cierra ningún eslabón y no entra en ningún par.
    """
    read = mra.answers_of(record)
    rows = []
    for item in read["answers"]:
        about = item.get("about_decision")
        where: dict | None = None
        if isinstance(about, int):
            where = _decision_index(trace, about)
            link = LINKED if where else NO_SUCH_DECISION
        elif isinstance(about, list) and len(about) == 2 and all(isinstance(part, int) for part in about):
            found = [_decision_index(trace, part) for part in about]
            where = {"range": [part for part in found if part]} if any(found) else None
            link = LINKED_RANGE if where else NO_SUCH_DECISION
        else:
            link = SHAPE_NOT_DECLARED
        row = {**deepcopy(dict(item)), "link": link, "where_in_the_record": where,
               "how_the_identifier_was_resolved": EXECUTED_SOURCE,
               "counts_as_conduct_in_the_encounter": False,
               "counts_as_retrospective_evidence_of_a_pair": False}
        try:
            row["reads_what_happened"] = bool(as_a_reading_of_what_happened(item))
            row["the_gate_refused"] = None
        except ConsolidationError as caught:
            row["reads_what_happened"] = False
            row["the_gate_refused"] = str(caught).split(":")[0]
            row["detail"] = str(caught)
        if row.get("the_attempt_did_not_name_the_question"):
            row["limitation"] = mre.limitation(
                offered=True, record_has_no_field=(
                    "El intento guardó esta respuesta sin decir a qué pregunta contesta, así que esta lectura no "
                    "sabe hacia dónde mira. Elegir una de las cuatro por ella sería adivinarlo."))
        elif link in (NO_SUCH_DECISION, SHAPE_NOT_DECLARED):
            row["limitation"] = mre.limitation(
                offered=True, record_has_no_field=(
                    "El intento guarda esta respuesta bajo un identificador que este registro no resuelve a "
                    "ninguna decisión ejecutada, así que la respuesta no se liga a ningún paso. Ligarla al paso "
                    "más parecido sería adivinar de qué decisión habla."))
        rows.append(row)
    answered = [row for row in rows if row["reads_what_happened"]]
    return {
        "source": cb.AFTER_THE_ENCOUNTER,
        "present": read["present"],
        "answers": rows,
        "answers_the_gate_admits_as_a_reading_of_what_happened": len(answered),
        "answers_by_question": {item["field"]: sum(1 for row in rows if row["field"] == item["field"])
                                for item in mra.review_fields()["fields"]},
        "answers_by_tense": dict(read["answers_by_tense"]),
        "refused_by_reason": {reason: sum(1 for row in rows if row.get("the_gate_refused") == reason)
                              for reason in REFLECTION_GATE_REASONS},
        "linked_by_state": {state: sum(1 for row in rows if row["link"] == state) for state in LINK_STATES},
        "the_executed_decisions_of_this_record": [step["n"] for step in _executed_steps(trace)],
        "the_repositorys_own_reading": cb.reflection_of(record) if record is not None else None,
        "caveat": REFLECTION_CAVEAT,
        "the_prompt_is_not_the_resident": read["the_prompt_is_not_the_resident"],
        "what_this_is_not": read["what_this_is_not"],
        "approval": PROPOSED,
    }


def the_reflection_is_never_in_a_pair(reading: Mapping) -> list:
    """Cada sitio donde una palabra de la reflexión posterior aparece en un lado de un par. Vacío es lo aceptable."""
    reflection = reading.get("the_reflection_after_the_encounter") or {}
    said = {str(row.get("quoted")) for row in reflection.get("answers") or ()}
    problems = []
    for pair in reading.get("sequence_by_pair") or ():
        link = (pair.get("links") or {}).get("INTERPRETATION") or {}
        for side in ("prospective_evidence", "retrospective_evidence"):
            for item in link.get(side) or ():
                if str(item.get("quoted")) in said:
                    problems.append({"pair": [pair.get("from_step"), pair.get("to_step")], "side": side,
                                     "quoted": item.get("quoted"),
                                     "problem": "una respuesta escrita tras el encuentro está en un lado del par"})
            for item in link.get(side) or ():
                if dict(item).get("source") == cb.AFTER_THE_ENCOUNTER:
                    problems.append({"pair": [pair.get("from_step"), pair.get("to_step")], "side": side,
                                     "problem": "una pieza de otra fuente está en un lado del par"})
    return problems


def conflate_the_reflection(trace: Mapping, record: Mapping | None, *, anchor_step: int = 1) -> dict:
    """Fabrica la confusión de `TD-280` y devuelve lo que dijo la guarda.

    Toma la respuesta posterior y la ofrece como si fuera la interpretación que el residente escribió DENTRO del
    encuentro. No se usa en ninguna lectura: existe para que el control positivo compruebe que lo impide el código.
    """
    rows = reflection_linked_to_its_decision(trace, record)["answers"]
    if not rows:
        raise ConsolidationError("este intento no lleva ninguna respuesta posterior que confundir")
    offered = {**deepcopy(rows[0]), "side": mra.RETROSPECTIVE, "step": 99, "minute": 999,
               "slot": "problem_representation", "words_are_new_at_this_minute": True}
    try:
        as_retrospective_conduct(offered, anchor_step=anchor_step, response_minute=0)
    except ConsolidationError as caught:
        return {"the_guard_refused": True, "reason": str(caught).split(":")[0], "detail": str(caught),
                "what_was_offered": offered, "approval": PROPOSED,
                "why_the_words_do_not_matter": ("La respuesta puede decir exactamente lo que el encuentro no "
                                                "registró. La guarda no mira lo que dice: mira de qué fuente es.")}
    raise ConsolidationError("la guarda admitió una respuesta posterior como conducta del encuentro")


# == 3 · la comparación escrita (TD-282) ===========================================================================
#: EL LÉXICO DE LOS DOS LADOS, declarado, inspeccionable y abierto a revisión, con el mismo patrón que
#: `mre.VARIABLE_LEXICON` y `cb.BEHAVIOR_LEXICON`: declarado en un solo sitio, aplicado igual a toda frase y
#: reportado con las frases que coincidieron; una frase que no coincide con nada queda **sin ligar**, nunca
#: adivinada. Dos reglas que las pruebas miden, frase por frase:
#:
#: 1. cada frase pertenece a UNO solo de los dos LADOS, nunca a los dos: un lado dice que se refiere a algo que él
#:    ya había dicho y el otro que se refiere a algo que el encuentro le mostró, y una frase ambigua entre los dos
#:    haría que una sola mitad pareciera las dos. Una frase SÍ puede estar además en una tabla de diferencia —«as I
#:    expected» nombra su propia declaración y dice que coincidió—, y cuando lo está se declara, porque las tablas
#:    de diferencia sólo corren sobre una frase que YA nombra los dos lados y nunca deciden el lado;
#: 2. ninguna frase coincide con una sola frase del material REAL escrita en la entrada que decidió — es decir,
#:    ninguna se dispara sobre una declaración prospectiva. Por eso los dos lados están en PASADO: al decidir, el
#:    residente ENUNCIA su expectativa («I expect…»); sólo en una entrada posterior se refiere a ella («I
#:    expected…»). La diferencia de tiempo verbal no es una impresión: es lo que separa los dos momentos.
#:
#: El lado de lo que el encuentro mostró exige un verbo en pasado o un hecho ya consumado. «La respuesta», a secas,
#: queda FUERA a propósito: es neutra en el tiempo y cabe en una frase que mira adelante.
THEIR_OWN_EARLIER_STATEMENT: tuple = (
    "what i expected", "i expected", "i had expected", "than i expected", "as i expected", "i anticipated",
    "i predicted", "i said i would", "i said i was going to",
    "lo que esperaba", "lo que yo esperaba", "esperaba que", "había esperado", "de lo que esperaba", "como esperaba",
    "anticipaba", "dije que iba a", "dije que esperaba",
)

WHAT_THE_ENCOUNTER_SHOWED: tuple = (
    "what i observed", "i observed", "i saw", "what happened", "what followed", "told me", "turned out",
    "lo que observé", "observé que", "vi que", "lo que pasó", "lo que ocurrió", "lo que siguió", "me dijo",
    "resultó",
)

#: Las dos tablas de la DIFERENCIA. Se aplican **sólo** a una frase que ya nombra los dos lados, y clasifican la
#: FRASE, nunca la fisiología: que un resultado fuera o no el esperado no está en el registro.
SAYS_IT_MATCHED_PHRASES: tuple = (
    "is what i observed", "as i expected", "matched", "the same as i expected",
    "como esperaba", "es lo que observé", "coincide con lo que",
)
SAYS_IT_DIFFERED_PHRASES: tuple = (
    "instead", "did not", "didn't", "less than i expected", "more than i expected", "not what i expected",
    "en vez de", "no ocurrió", "no pasó", "menos de lo que", "más de lo que", "no es lo que esperaba",
)

NAMES_BOTH = "A_COMPARISON_WRITTEN_IN_THESE_WORDS"
NAMES_WHAT_WAS_SEEN = "WORDS_THAT_NAME_WHAT_THE_ENCOUNTER_SHOWED_AND_NOT_THE_EXPECTATION"
NAMES_THE_STATEMENT = "WORDS_THAT_NAME_THEIR_OWN_EARLIER_STATEMENT_AND_NOT_WHAT_WAS_SHOWN"
NAMES_NEITHER = "NEITHER_SIDE_IS_NAMED_IN_THESE_WORDS"
COMPARISON_STATES: tuple = (NAMES_BOTH, NAMES_WHAT_WAS_SEEN, NAMES_THE_STATEMENT, NAMES_NEITHER)

COMPARISON_STATE_MEANING: dict = {
    NAMES_BOTH: ("Una frase suya, escrita en el minuto posterior, nombra a la vez algo que él ya había dicho y "
                 "algo que el encuentro le mostró. Que esa frase SEA una comparación de su expectativa lo lee una "
                 "persona; el registro dice que la frase nombra los dos lados y cuándo se escribió."),
    NAMES_WHAT_WAS_SEEN: ("Sus palabras nombran lo que el encuentro le mostró y no nombran nada que él hubiera "
                          "dicho antes. Es una referencia a la respuesta, no una comparación con la expectativa."),
    NAMES_THE_STATEMENT: ("Sus palabras se refieren a algo que él ya había dicho y no nombran nada que el "
                          "encuentro le mostrara."),
    NAMES_NEITHER: ("Ninguna frase del léxico declarado coincide con estas palabras. No dice que no comparara: "
                    "dice que esta lectura no liga nada aquí."),
}

SAYS_IT_MATCHED = "THE_SENTENCE_SAYS_IT_WAS_WHAT_THEY_HAD_SAID"
SAYS_IT_DIFFERED = "THE_SENTENCE_SAYS_IT_WAS_NOT_WHAT_THEY_HAD_SAID"
SAYS_NEITHER = "THE_SENTENCE_NAMES_THE_TWO_SIDES_WITHOUT_SAYING_WHICH"
DIFFERENCE_STATES: tuple = (SAYS_IT_MATCHED, SAYS_IT_DIFFERED, SAYS_NEITHER)

DIFFERENCE_IS_OF_THE_SENTENCE = (
    "Esto clasifica la FRASE y nunca el hecho: si el resultado fue o no el que el residente esperaba no está en el "
    "registro, porque atribuir una dirección a cada variable dentro de una cláusula con varias es la heurística que "
    "`FD-ORDER-01` rechazó. Lo único que se afirma es qué dicen sus palabras, que van citadas.")

#: QUÉ DEJA FUERA esta lectura, dicho entero y no descubierto por quien la use. Es la mitad del encargo que pide
#: declarar los límites de la captura elegida.
WHAT_IT_LEAVES_OUT: tuple = (
    "Una comparación escrita sin ninguna de las frases declaradas. El léxico es cerrado y se aplica igual a toda "
    "frase: ampliarlo es una decisión que se toma midiendo frase por frase, no escribiendo una frase más.",
    "Si la observación coincidió o no con la expectativa. La clase de diferencia es de la frase, no del hecho.",
    "De qué variable habla la comparación: el léxico de variables se aplica aparte y no se cruza con ésta, porque "
    "atribuir una dirección a cada variable dentro de una cláusula con varias es la heurística rechazada.",
    "Una frase que nombra «la respuesta» sin un verbo en pasado: esa palabra es neutra en el tiempo y cabe en una "
    "frase que mira adelante, así que se dejó fuera del léxico a propósito.",
    "Lo que el residente comparó y no escribió. Esta lectura no lo sabe y no lo supone.",
    "Palabras que la aplicación volvió a adjuntar de una entrada anterior (origen `carried`), aunque lleven las "
    "frases: la compuerta las rechaza antes de que el léxico corra, porque no se escribieron en ese minuto.",
    "Cualquier frase escrita en la MISMA entrada que decidió, diga lo que diga: la compuerta la rechaza antes, y "
    "ése es exactamente el caso que el mandato prohíbe contar.",
    "La respuesta de la revisión posterior: es otra fuente y otro momento, y se lee aparte.",
    "Una frase del léxico que aparezca en una frase que no es una comparación. Por eso cada frase se cita entera: "
    "el conteo dice dónde están esas palabras y una persona lee qué dicen.",
)

_SENTENCE_END = re.compile(r"(?<=[.!?])\s+|\n+")


def sentences(text: Any) -> list:
    """Las frases de ese texto, para medir frase por frase y no por el campo entero.

    El corte es por terminador de frase y por salto de línea, y nunca por dos puntos ni por punto y coma: «Lo que
    esperaba es lo que observé: la saturación subió» es UNA frase que nombra los dos lados, y partirla por los dos
    puntos dejaría cada lado en una frase distinta y perdería justo lo que se mide.
    """
    found = [part.strip() for part in _SENTENCE_END.split(str(text or "")) if part and part.strip()]
    return found


def _phrases_in(said: str, table: Sequence[str]) -> list:
    return sorted({phrase for phrase in table if phrase in said})


def comparison_in_a_sentence(text: str) -> dict:
    """Qué nombra esa frase, por el léxico declarado. Determinista, sin IA y sin mirar ninguna otra frase."""
    said = str(text or "").lower()
    before = _phrases_in(said, THEIR_OWN_EARLIER_STATEMENT)
    after = _phrases_in(said, WHAT_THE_ENCOUNTER_SHOWED)
    state = (NAMES_BOTH if before and after else NAMES_WHAT_WAS_SEEN if after
             else NAMES_THE_STATEMENT if before else NAMES_NEITHER)
    found = {"sentence": str(text or "").strip(), "state": state, "state_means": COMPARISON_STATE_MEANING[state],
             "names_their_own_earlier_statement": before, "names_what_the_encounter_showed": after,
             "approval": PROPOSED}
    if state == NAMES_BOTH:
        matched = _phrases_in(said, SAYS_IT_MATCHED_PHRASES)
        differed = _phrases_in(said, SAYS_IT_DIFFERED_PHRASES)
        difference = (SAYS_IT_DIFFERED if differed and not matched else
                      SAYS_IT_MATCHED if matched and not differed else SAYS_NEITHER)
        found["the_difference_the_sentence_states"] = {
            "state": difference, "matched_phrases": matched, "differed_phrases": differed,
            "what_it_classifies": DIFFERENCE_IS_OF_THE_SENTENCE}
    return found


def as_a_written_comparison(piece: Mapping, *, anchor_step: int, response_minute: Any) -> dict:
    """La misma pieza, admitida como comparación ESCRITA, o `ConsolidationError` con la razón exacta.

    Pasa **entera** por la compuerta del par antes de que el léxico corra, y sólo se admite la pieza que la
    compuerta rechazó **únicamente** por la dirección de la casilla: las cinco condiciones temporales y la del
    origen se evalúan igual y ninguna se relaja. Después, y sólo después, se exige que alguna FRASE suya nombre los
    dos lados. Una pieza del paso que decidió no llega nunca al léxico; una arrastrada, tampoco.
    """
    item = dict(piece or {})
    direction = None
    try:
        admitted = as_retrospective_conduct(item, anchor_step=anchor_step, response_minute=response_minute)
        direction = admitted.get("slot_direction")
    except ConsolidationError as caught:
        if not str(caught).startswith(mra.FORWARD_SLOT):
            raise
        direction = mra.slot_direction(item.get("slot"))
    read = [comparison_in_a_sentence(text) for text in sentences(item.get("quoted"))]
    both = [found for found in read if found["state"] == NAMES_BOTH]
    seen = [found for found in read if found["state"] == NAMES_WHAT_WAS_SEEN]
    if not both:
        raise ConsolidationError(
            f"{NAMES_WHAT_WAS_SEEN if seen else NAMES_NEITHER}: ninguna frase de esta casilla nombra los dos lados "
            f"(slot={item.get('slot')!r})")
    return {**deepcopy(item), "slot_direction": direction, "sentences": read,
            "the_sentences_that_name_both_sides": both,
            "the_difference_they_state": sorted({found["the_difference_the_sentence_states"]["state"]
                                                 for found in both}),
            "approval": PROPOSED}


def written_comparison(trace: Mapping, pair: Mapping) -> dict:
    """La comparación que el registro lleva ESCRITA en el paso consecutivo, contada aparte de la estructural.

    `TD-282`: la regla de dirección de casilla no cuenta una comparación escrita dentro de la casilla de la
    expectativa de la decisión nueva. Esta lectura la cuenta, en su propio renglón, y la estructural **no cambia**:
    las dos viajan juntas y ninguna corrige a la otra.
    """
    anchor, response = pair["from_step"], pair["response_minute"]
    offered = list(pair.get("retrospective_evidence") or ()) + list(pair.get("pieces_the_gate_refused") or ())
    admitted, refused, before_the_lexicon, read = [], [], [], []
    for item in offered:
        piece = {key: value for key, value in dict(item).items()
                 if key not in ("the_guard_refused", "detail", "slot_direction")}
        try:
            admitted.append(as_a_written_comparison(piece, anchor_step=anchor, response_minute=response))
        except ConsolidationError as caught:
            reason = str(caught).split(":")[0]
            if reason not in COMPARISON_STATES:
                # la compuerta del par la rechazó antes de que el léxico corriera: sus palabras no se leen
                # siquiera, porque no se escribieron en ese minuto o no son de ese paso
                before_the_lexicon.append({"step": piece.get("step"), "slot": piece.get("slot"),
                                           "quoted": piece.get("quoted"), "the_pair_gate_refused": reason,
                                           "detail": str(caught)})
                continue
            refused.append({"step": piece.get("step"), "slot": piece.get("slot"), "quoted": piece.get("quoted"),
                            "the_reading_did_not_count_it": reason, "detail": str(caught)})
        read += [comparison_in_a_sentence(text) for text in sentences(piece.get("quoted"))]
    seen_only = [found for found in read if found["state"] == NAMES_WHAT_WAS_SEEN]
    state = (NAMES_BOTH if admitted else NAMES_WHAT_WAS_SEEN if seen_only else
             NAMES_THE_STATEMENT if [found for found in read if found["state"] == NAMES_THE_STATEMENT]
             else NAMES_NEITHER)
    in_a_forward_slot = [item for item in admitted if item.get("slot_direction") != "BACKWARD"]
    found = {
        "state": state, "state_means": COMPARISON_STATE_MEANING[state],
        "the_comparisons_this_reading_counts": admitted,
        "counted_in_a_slot_the_structural_rule_does_not_count": [
            {"step": item.get("step"), "slot": item.get("slot"), "slot_direction": item.get("slot_direction"),
             "quoted": item.get("quoted"), "the_difference_it_states": item.get("the_difference_they_state")}
            for item in in_a_forward_slot],
        "words_that_only_name_what_the_encounter_showed": seen_only,
        "pieces_this_reading_did_not_count": refused or None,
        "pieces_the_pair_gate_refused_before_the_lexicon_ran": before_the_lexicon or None,
        "the_structural_reading_is_unchanged": {
            "its_cell": pair["cell"],
            "its_admitted_pieces": len(list(pair.get("retrospective_evidence") or ())),
            "why": ("La regla estructural cuenta por DÓNDE pone el registro las palabras y no cambia aquí. Esta "
                    "lectura cuenta por lo que dice la frase, en su propio renglón. Las dos son ciertas y ninguna "
                    "corrige a la otra: el conteo estructural sigue siendo el que decide la celda del par."),
        },
        "what_it_leaves_out": list(WHAT_IT_LEAVES_OUT),
        "approval": PROPOSED,
    }
    if not admitted:
        found["limitation"] = _comparison_limitation(trace, pair, seen_only)
    return found


def _comparison_limitation(trace: Mapping, pair: Mapping, seen_only: Sequence[Mapping]) -> dict:
    """Por qué no hay comparación escrita, en una de las cuatro clases y con su porqué medido."""
    previous = next((step for step in trace.get("steps") or () if step.get("n") == pair["from_step"]), {})
    nxt = next((step for step in trace.get("steps") or () if step.get("n") == pair["to_step"]), {})
    kinds = mre._limitation_kinds(previous)
    if pair["advance_minutes"] in (None, 0):
        return mre.limitation(offered=False, simulator_decided=kinds,
                              why_no_opportunity=("El reloj no avanzó después de esta decisión "
                                                  f"(advance_minutes = {pair['advance_minutes']!r}): no hubo "
                                                  "resultado con el que comparar nada."))
    if not mre._runtime_recorded_reasoning(nxt):
        return mre.limitation(offered=True, runtime_recorded_nothing=True)
    if seen_only:
        return mre.limitation(offered=True, simulator_decided=kinds, words_present_but_unbound={
            "why": ("El paso siguiente lleva palabras suyas que nombran lo que el encuentro mostró y ninguna que "
                    "nombre lo que él había dicho, así que esta lectura no liga una comparación."),
            "source": "test_reasoning_consolidation_analysis.THEIR_OWN_EARLIER_STATEMENT"})
    return mre.limitation(
        offered=True, simulator_decided=kinds,
        record_has_no_field=("El encuentro no tiene ninguna casilla donde el residente diga qué vio, así que una "
                             "comparación sólo puede aparecer dentro de una casilla que pide otra cosa. Esta "
                             "lectura busca ahí y no liga ninguna frase; la casilla que faltaría es la misma que "
                             "`TD-280` registra."))


def conflate_the_comparison(trace: Mapping, pair: Mapping, *, sentence: str) -> dict:
    """Fabrica la confusión de `TD-282` con la frase REAL del material y devuelve lo que dijo la guarda.

    Pone la frase de comparación dentro de la casilla de la entrada que DECIDIÓ y la ofrece como comparación
    escrita. La guarda tiene que negarse igual: lo que la distingue no es lo que dice, es el momento.
    """
    offered = {"step": pair["from_step"], "minute": pair["decision_minute"], "side": mra.PROSPECTIVE,
               "slot": "expected_effect", "provenance": ct.RESIDENT_EXPRESSED,
               "words_are_new_at_this_minute": True, "quoted": str(sentence), "how": rp.STATED}
    try:
        as_a_written_comparison(offered, anchor_step=pair["from_step"], response_minute=pair["response_minute"])
    except ConsolidationError as caught:
        return {"the_guard_refused": True, "reason": str(caught).split(":")[0], "detail": str(caught),
                "what_was_offered": offered, "approval": PROPOSED,
                "the_sentence_does_name_both_sides": comparison_in_a_sentence(sentence)["state"] == NAMES_BOTH,
                "why_the_words_do_not_matter": ("La frase nombra los dos lados y aun así no se cuenta: el léxico "
                                                "corre DESPUÉS de la compuerta, y la compuerta mira el paso, el "
                                                "minuto y el origen.")}
    raise ConsolidationError("la guarda admitió como comparación escrita algo de la entrada que decidió")


# == 4 · la adaptación ante un resultado que sus palabras dicen que no esperaba =====================================
CHANGED_SAYING_IT_DIFFERED = "THE_DECISION_CHANGED_AND_HIS_WORDS_SAY_IT_WAS_NOT_WHAT_HE_HAD_SAID"
CHANGED_SAYING_IT_MATCHED = "THE_DECISION_CHANGED_AND_HIS_WORDS_SAY_IT_WAS_WHAT_HE_HAD_SAID"
CHANGED_NAMING_THE_RESPONSE = "THE_DECISION_CHANGED_AND_HIS_WORDS_NAME_THE_RESPONSE_WITHOUT_COMPARING_IT"
CHANGED_SAYING_NOTHING = "THE_DECISION_CHANGED_AND_THE_RECORD_CARRIES_NO_WORDS_OF_HIS_ABOUT_THE_RESPONSE"
CONTINUED_WITH_WORDS = "THE_DECISION_CONTINUED_AND_HIS_WORDS_NAME_THE_RESPONSE"
CONTINUED_WITHOUT_WORDS = "THE_DECISION_CONTINUED_AND_THE_RECORD_CARRIES_NO_WORDS_OF_HIS_ABOUT_THE_RESPONSE"
NO_LATER_DECISION = mra.NO_LATER_DECISION
ADAPTATION_CELLS: tuple = (CHANGED_SAYING_IT_DIFFERED, CHANGED_SAYING_IT_MATCHED, CHANGED_NAMING_THE_RESPONSE,
                           CHANGED_SAYING_NOTHING, CONTINUED_WITH_WORDS, CONTINUED_WITHOUT_WORDS, NO_LATER_DECISION)

ADAPTATION_CELL_MEANING: dict = {
    CHANGED_SAYING_IT_DIFFERED: ("Las clases de órdenes ejecutadas cambiaron y, en ese mismo minuto, una frase suya "
                                 "nombra los dos lados y dice que lo que vio no es lo que había dicho."),
    CHANGED_SAYING_IT_MATCHED: ("Las clases de órdenes cambiaron y una frase suya nombra los dos lados y dice que "
                                "lo que vio es lo que había dicho. Cambiar tras un resultado que se esperaba es "
                                "también una decisión de manejo."),
    CHANGED_NAMING_THE_RESPONSE: ("Las clases de órdenes cambiaron y sus palabras nombran lo que el encuentro "
                                  "mostró sin referirse a lo que él había dicho."),
    CHANGED_SAYING_NOTHING: ("Las clases de órdenes cambiaron y el registro no lleva, en ese minuto, ninguna "
                             "palabra suya que nombre la respuesta. El cambio está; su motivo no está registrado."),
    CONTINUED_WITH_WORDS: ("Las clases de órdenes son las mismas y sus palabras nombran la respuesta. Continuar "
                           "con la respuesta delante es también una decisión de manejo."),
    CONTINUED_WITHOUT_WORDS: ("Las clases de órdenes son las mismas y el registro no lleva palabras suyas sobre la "
                              "respuesta en ese minuto. No es ni inercia ni decisión: es lo que el registro "
                              "conserva."),
    NO_LATER_DECISION: mra.ADAPTATION_CELL_MEANING[mra.NO_LATER_DECISION],
}

ADAPTATION_IS_NOT_A_LADDER = ("Las siete celdas son siete formas del registro, no siete grados. Cambiar no es mejor "
                              "que continuar, decir que algo no era lo esperado no es mejor que decir que lo era, y "
                              "nada aquí se ordena ni se suma.")


def adaptation(trace: Mapping, pair: Mapping, structural: Mapping, comparison: Mapping) -> dict:
    """El cruce del encargo, con la mitad del lenguaje al lado de la estructural: cambio × lo que dicen sus palabras.

    El cambio de decisión no se vuelve a medir: es el de `mra.adaptations`, tal cual. Lo que se añade es la segunda
    columna —qué dicen sus palabras posteriores de la diferencia— y el cruce de las dos, que es lo que el encargo
    llama identificar la adaptación ante un resultado inesperado. Inesperado, aquí, es lo que ÉL escribió.
    """
    changed = bool(structural["orders"]["the_decision_changed"])
    differences = {state for item in comparison["the_comparisons_this_reading_counts"]
                   for state in item["the_difference_they_state"]}
    names_response = bool(comparison["state"] in (NAMES_BOTH, NAMES_WHAT_WAS_SEEN)
                          or structural["citation"]["cites_an_observed_response"])
    if pair["advance_minutes"] in (None, 0):
        cell = NO_LATER_DECISION
    elif changed and SAYS_IT_DIFFERED in differences:
        cell = CHANGED_SAYING_IT_DIFFERED
    elif changed and SAYS_IT_MATCHED in differences:
        cell = CHANGED_SAYING_IT_MATCHED
    elif changed and names_response:
        cell = CHANGED_NAMING_THE_RESPONSE
    elif changed:
        cell = CHANGED_SAYING_NOTHING
    elif names_response:
        cell = CONTINUED_WITH_WORDS
    else:
        cell = CONTINUED_WITHOUT_WORDS
    found = {
        "from_step": pair["from_step"], "to_step": pair["to_step"],
        "cell": cell, "cell_means": ADAPTATION_CELL_MEANING[cell],
        "the_structural_reading": {"cell": structural["cell"], "cell_means": structural["cell_means"],
                                   "orders": structural["orders"], "citation": structural["citation"],
                                   "limitation": structural.get("limitation")},
        "what_his_later_words_say": {
            "state": comparison["state"],
            "the_difference_they_state": sorted(differences),
            "quoted": [item["sentence"] for found_item in comparison["the_comparisons_this_reading_counts"]
                       for item in found_item["the_sentences_that_name_both_sides"]],
            "what_it_classifies": DIFFERENCE_IS_OF_THE_SENTENCE,
        },
        "the_two_readings_are_independent": ("El cambio de decisión se mide sobre el libro de órdenes y lo que "
                                             "dicen sus palabras sobre el texto. Se cruzan y no se suman: ninguna "
                                             "de las dos mitades vale por la otra."),
        "is_not_a_ladder": ADAPTATION_IS_NOT_A_LADDER,
        "approval": PROPOSED,
    }
    if cell in (CHANGED_SAYING_NOTHING, CONTINUED_WITHOUT_WORDS):
        found["limitation"] = comparison.get("limitation") or structural.get("limitation") or {}
    elif cell == NO_LATER_DECISION:
        found["limitation"] = structural.get("limitation") or {}
    return found


# == 5 · la lectura entera =========================================================================================
def read(trace: Mapping, *, record: Mapping | None = None) -> dict:
    """La secuencia consolidada de este encuentro. Función pura del registro: sin reloj, sin azar y sin modelo."""
    problems = ct.problems(trace)
    if problems:
        raise ConsolidationError("; ".join(problems))
    cycles = {cycle["anchor_step"]: cycle for cycle in mre.read(trace)["cycles"]}
    pairs = mra.read(trace)
    structural = {item["from_step"]: item for item in pairs["adaptation"]}
    rows = []
    for pair in pairs["pairs"]:
        cycle = cycles[pair["from_step"]]
        comparison = written_comparison(trace, pair)
        adapted = adaptation(trace, pair, structural[pair["from_step"]], comparison)
        rows.append({
            "from_step": pair["from_step"], "to_step": pair["to_step"],
            "minutes": {"decided_at": pair["decision_minute"], "saw_the_result_at": pair["response_minute"],
                        "the_clock_advanced": pair["advance_minutes"],
                        "decided_again_at": pair["next_decision_minute"]},
            "links": {
                "HYPOTHESIS": _link(cycle["decision_shape"], quoted=cycle["decision_shape"]["hypothesis"]),
                "DECISION": {"orders": cycle["decision_shape"]["orders"],
                             "execution_status": cycle["decision_shape"]["execution_status"],
                             "what_it_is_not": cycle["decision_shape"]["what_it_is_not"]},
                "EXPECTATION": _link(cycle["expectation_before_the_result"]),
                "RESPONSE": cycle["the_response"],
                "REASSESSMENT": _link(cycle["reassessment_plan"]),
                "INTERPRETATION": {**_link(pair["interpretation_of_the_response"]),
                                   "cell": pair["cell"], "cell_means": pair["cell_means"],
                                   "about_the_same_indicator": pair["about_the_same_indicator"],
                                   "prospective_evidence": pair["prospective_evidence"],
                                   "retrospective_evidence": pair["retrospective_evidence"],
                                   "the_written_comparison": comparison,
                                   "words_the_later_entry_carries_that_are_not_counted":
                                       pair["words_the_later_entry_carries_that_are_not_counted"]},
                "NEW_DECISION": adapted,
            },
            "caveat": mra.PAIR_CAVEAT, "approval": PROPOSED,
        })
    body = {
        "schema": SCHEMA, "version": VERSION,
        "trace": dict(pairs["trace"]),
        "the_sequence": sequence(),
        "sequence_by_pair": rows,
        "consecutive_pairs": len(rows),
        "pairs_by_cell": dict(pairs["pairs_by_cell"]),
        "comparisons_by_state": {state: sum(1 for row in rows
                                            if row["links"]["INTERPRETATION"]["the_written_comparison"]["state"]
                                            == state) for state in COMPARISON_STATES},
        "comparisons_counted_in_a_slot_the_structural_rule_does_not_count": sum(
            len(row["links"]["INTERPRETATION"]["the_written_comparison"]
                ["counted_in_a_slot_the_structural_rule_does_not_count"]) for row in rows),
        "adaptation_by_cell": {cell: sum(1 for row in rows if row["links"]["NEW_DECISION"]["cell"] == cell)
                               for cell in ADAPTATION_CELLS},
        "the_structural_adaptation_by_cell": dict(pairs["adaptation_by_cell"]),
        "the_reflection_after_the_encounter": (reflection_linked_to_its_decision(trace, record)
                                               if record is not None else None),
        "review_fields": pairs["review_fields"],
        "limitation_classes": dict(pairs["limitation_classes"]),
        "limitation_precedence": list(mre.LIMITATION_PRECEDENCE),
        "limitations_by_class": _limitations_by_class(rows),
        "cells_are_not_grades": ADAPTATION_IS_NOT_A_LADDER,
        "the_counts_are_of_the_record": (
            "Cada conteo dice cuántos tramos del REGISTRO de este encuentro quedaron en cada celda. No se suman "
            "entre sí, no se dividen por nada, no se comparan con los de otro encuentro y ninguno mide a nadie."),
        "what_this_is_not": list(WHAT_THIS_IS_NOT),
        "approval": PROPOSED,
    }
    body["reading_digest"] = ct.digest(body)
    return body


def _link(reading: Mapping, *, quoted: Sequence[Mapping] = ()) -> dict:
    """Un eslabón: su estado, su porqué, sus palabras citadas y su clase de limitación. Nunca un juicio."""
    found = {key: deepcopy(reading.get(key)) for key in ("state", "why", "meaning", "evidence", "limitation")
             if reading.get(key) is not None}
    if quoted:
        found["quoted"] = [deepcopy(dict(item)) for item in quoted]
    for key in ("shape", "meaning", "variables", "moment", "both_halves", "written_before_the_result",
                "the_result_it_preceded", "the_slots_they_landed_in"):
        if reading.get(key) is not None and key not in found:
            found[key] = deepcopy(reading[key])
    return found


def _limitations_by_class(rows: Sequence[Mapping]) -> dict:
    """Cuántas ausencias quedaron explicadas por cada una de las cuatro clases, y cuántas por ninguna."""
    found = {name: 0 for name in mre.LIMITATION_CLASSES}
    found[mre.NONE_OF_THE_FOUR] = 0
    for row in rows:
        places = [row["links"][name].get("limitation") for name in ("HYPOTHESIS", "EXPECTATION", "REASSESSMENT",
                                                                    "INTERPRETATION", "NEW_DECISION")]
        places.append(row["links"]["INTERPRETATION"]["the_written_comparison"].get("limitation"))
        places.append((row["links"]["INTERPRETATION"]["about_the_same_indicator"] or {}).get("limitation"))
        for place in places:
            name = (place or {}).get("class")
            if name in found:
                found[name] += 1
    return found


# == 6 · la retroalimentación formativa ============================================================================
#: Los siete eslabones, en segunda persona y en español, con el título de cada uno. No son siete apartados de una
#: rúbrica ni siete notas: son los siete momentos de un mismo tramo de manejo.
LINK_TITLES: dict = {
    "HYPOTHESIS": "Lo que dijiste que estaba pasando",
    "DECISION": "Lo que ordenaste",
    "EXPECTATION": "Lo que dijiste que esperabas, antes de verlo",
    "RESPONSE": "Lo que el encuentro mostró después",
    "REASSESSMENT": "Lo que dijiste que ibas a reevaluar, y cuándo",
    "INTERPRETATION": "Lo que escribiste cuando ya lo tenías delante",
    "NEW_DECISION": "Lo que hiciste entonces",
}

HEADER = ("Cómo quedó registrada la secuencia de tu razonamiento de manejo en este encuentro, tramo por tramo: lo "
          "que dijiste al decidir, lo que el registro muestra que pasó después, lo que escribiste cuando ya lo "
          "tenías delante y lo que hiciste entonces. Cada tramo se lee solo. Aquí no hay suma, ni orden, ni "
          "comparación con nadie.")
CLOSING = ("Una ocasión de observación no demuestra desempeño, y la falta de ocasión o de evidencia tampoco dice "
           "nada sobre lo que sabes hacer. Que un eslabón falte en el registro no significa que no lo hayas "
           "pensado: significa hasta dónde llega lo registrado, y al lado va de quién o de qué depende ese "
           "límite. Lo que dijiste antes de ver el resultado no se usa aquí como prueba de que después lo "
           "comparaste, y lo que escribiste tras cerrar el encuentro va aparte, porque es de otro momento.")
NOT_OFFERED = mre.NOT_OFFERED

#: Las claves cuyo valor entero es un MINUTO o un LUGAR del registro. Ninguna otra clave de la lectura formativa
#: puede llevar un número: `counting_problems` lo comprueba sobre la salida entera, y es la garantía estructural de
#: que esta retroalimentación no lleva ningún conteo que permita ordenar a dos personas.
TIME_AND_PLACE_KEYS: tuple = (
    "decided_at", "saw_the_result_at", "the_clock_advanced", "decided_again_at", "minute", "step", "from_step",
    "to_step", "n", "decision", "about_decision", "written_at_min", "executed_at_min", "delay_min",
    "observed_at_min", "from", "to", "from_minute", "to_minute", "decided_at_minute",
    "saw_the_result_at_minute", "cycle", "range",
)


def formative_sequence(reading: Mapping, *, programme: Mapping | None = None, offer: bool = False) -> dict:
    """Lo que el registro puede devolverle al residente sobre su propia secuencia de razonamiento.

    Siete eslabones en su orden, con sus palabras citadas, la frase de su estado tomada de la tabla CERRADA de la
    capa anterior (`mre.SAYS`) y, donde falta algo, su clase de limitación. Sin un solo número que no sea un minuto
    o un número de paso, sin total, sin nivel y sin comparación: tres guardas lo miden.

    ``offer=True`` falla cerrado mientras el marco no tenga la decisión docente de lectura formativa: construir
    esta lectura es una cosa y ofrecérsela a alguien es otra, y la segunda no está concedida.
    """
    import curricular_registry as cr
    import test_competency_e2e_chain as chain
    programme = programme or cr.emergency_medicine()
    if offer and not cr.may_be_read_formatively(programme):
        raise ConsolidationError(
            f"{cr.approval_of(programme)}: este marco no tiene la decisión docente de lectura formativa, así que "
            f"esta lectura no se le ofrece a nadie. {cr.APPROVAL_MEANING[cr.approval_of(programme)]}")
    stretches = []
    for row in reading.get("sequence_by_pair") or ():
        links = []
        for item in sequence():
            name = item["id"]
            found = dict(row["links"][name])
            block = {"link": name, "title": LINK_TITLES[name], "what_this_link_is": item["es"],
                     "quoted": _quotes(found)}
            state = found.get("state")
            if state:
                block["state"] = state
                block["says"] = mre.SAYS[str(state)]
                block["meaning_in_the_repositorys_words"] = found.get("meaning")
                block["why"] = found.get("why")
            if found.get("limitation"):
                block["limitation"] = found["limitation"]
            if name == "RESPONSE":
                block["what_the_record_shows_moved"] = found.get("changes")
                block["what_no_movement_is_not"] = found.get("what_no_movement_is_not")
            if name == "DECISION":
                block["orders"] = found.get("orders")
            if name == "HYPOTHESIS":
                block["shape"] = found.get("shape")
                block["shape_means"] = found.get("meaning")
            if name == "REASSESSMENT":
                moment = dict(found.get("moment") or {})
                annotated = moment.pop("annotated", None)
                if annotated is not None:
                    # el campo que la capa de semántica del tiempo anota puede llevar cualquier estructura; se
                    # conserva entero y como TEXTO, para no dejar caer evidencia y no colar un número sin clave
                    moment["annotated_as_text"] = ct.canonical(annotated)
                block["when_you_said_you_would_look"] = moment
                block["both_halves"] = found.get("both_halves")
            if name == "INTERPRETATION":
                comparison = found["the_written_comparison"]
                block["the_comparison_the_record_carries"] = {
                    "state": comparison["state"], "state_means": comparison["state_means"],
                    "quoted": [sentence["sentence"] for piece in comparison["the_comparisons_this_reading_counts"]
                               for sentence in piece["the_sentences_that_name_both_sides"]],
                    "what_it_leaves_out": comparison["what_it_leaves_out"]}
                block["the_two_are_different_acts"] = mre.INTERPRETATION_CAVEAT
            if name == "NEW_DECISION":
                block["cell_means"] = found["cell_means"]
                block["a_change_and_a_continuation"] = ("Repetir y cambiar son las dos decisiones de manejo. Aquí "
                                                        "ninguna de las dos está por encima de la otra: cuál "
                                                        "correspondía lo lees tú con tu docente.")
            links.append(block)
        stretches.append({"from_step": row["from_step"], "to_step": row["to_step"], "minutes": row["minutes"],
                          "links": links})
    reflection = reading.get("the_reflection_after_the_encounter")
    body = {
        "schema": "management_reasoning_consolidation_feedback_v1",
        "reading_digest": reading.get("reading_digest"),
        "trace_digest": (reading.get("trace") or {}).get("trace_digest"),
        "header": HEADER,
        "stretches": stretches,
        "what_you_wrote_after_the_encounter": (None if not reflection else {
            "title": "Lo que escribiste después de cerrar el encuentro",
            "source": reflection["source"],
            "answers": [{"about_decision": row.get("about_decision"), "where_in_the_record": row.get(
                "where_in_the_record"), "the_question_it_answers": row.get("the_question_it_answers"),
                "the_question_asks_about": row.get("the_question_asks_about"), "quoted": row.get("quoted")}
                for row in reflection["answers"]],
            "caveat": reflection["caveat"]}),
        "limitation_classes": reading.get("limitation_classes"),
        "closing": CLOSING,
        "offered_to_anyone": bool(offer),
        "why_it_is_not_offered": NOT_OFFERED,
        "framework_approval": cr.approval_of(programme),
        "approval": PROPOSED,
        "what_this_is_not": list(WHAT_THIS_IS_NOT),
    }
    if chain.total_problems(body):                     # no se deja a la redacción: se comprueba al construirla
        raise ConsolidationError("esta lectura lleva un total, y aquí no hay ninguno")
    if counting_problems(body):
        raise ConsolidationError("esta lectura lleva un conteo, y aquí no hay ninguno")
    return body


def _quotes(found: Mapping) -> list:
    """Las palabras citadas de un eslabón: suyas, con su paso, su minuto y de dónde salieron. Nunca reescritas."""
    pieces = list(found.get("quoted") or ()) + list(found.get("evidence") or ())
    out, seen = [], set()
    for item in pieces:
        piece = dict(item)
        key = (piece.get("step"), piece.get("slot"), str(piece.get("quoted")))
        if key in seen:
            continue
        seen.add(key)
        row = {"minute": piece.get("minute"), "step": piece.get("step"), "slot": piece.get("slot"),
               "quoted": deepcopy(piece.get("quoted"))}
        for key_name in ("how_label", "own_words"):
            if piece.get(key_name) is not None:
                row[key_name] = piece[key_name]
        out.append(row)
    return out


def feedback_sentences(feedback: Mapping) -> list:
    """Las frases PROPIAS de la lectura formativa. Lo citado del residente y del repositorio queda fuera."""
    found = [str(feedback.get(name) or "") for name in ("header", "closing", "why_it_is_not_offered")]
    found += [str(text) for text in feedback.get("what_this_is_not") or ()]
    for stretch in feedback.get("stretches") or ():
        for block in stretch.get("links") or ():
            found.append(str(block.get("title") or ""))
            found.append(str(block.get("a_change_and_a_continuation") or ""))
            found.append(str((block.get("the_comparison_the_record_carries") or {}).get("state_means") or ""))
    return [text for text in found if text]


def says_problems(feedback: Mapping) -> list:
    """Cada frase de estado que no sale de la tabla cerrada, y cada palabra de juicio en una frase propia."""
    import test_competency_e2e_chain as chain
    forbidden = sorted({*(word.lower() for word in ct.FORBIDDEN_MODEL_CLAIMS),
                        *(word.lower() for word in chain.JUDGMENT_WORDS)})
    declared = set(mre.SAYS.values())
    found = []
    for stretch in feedback.get("stretches") or ():
        for block in stretch.get("links") or ():
            says = str(block.get("says") or "")
            if says and says not in declared:
                found.append({"problem": "una frase de estado que no sale de la tabla cerrada", "says": says})
    for text in feedback_sentences(feedback):
        lowered = text.lower()
        for word in forbidden:
            if word in lowered:
                found.append({"problem": "una palabra de juicio en una frase propia", "word": word,
                              "sentence": text})
    return found


def counting_problems(value: Any) -> list:
    """Cada número de la lectura formativa que no es un minuto ni un lugar del registro. Vacío es lo aceptable.

    Un conteo por residente es el primer paso hacia un orden entre dos, y esta lectura no lleva ninguno: lo que
    lleva son los minutos del reloj, los números de paso y las palabras citadas. La guarda no mira el nombre de la
    clave buscando «puntaje»: mira TODO número y exige que su clave esté declarada arriba.
    """
    problems = []

    def walk(node: Any, path: str, key: str) -> None:
        if isinstance(node, Mapping):
            for name in node:
                walk(node[name], f"{path}.{name}", str(name))
            return
        if isinstance(node, (list, tuple)):
            for index, item in enumerate(node):
                walk(item, f"{path}[{index}]", key)
            return
        if isinstance(node, bool) or not isinstance(node, (int, float)):
            return
        if key not in TIME_AND_PLACE_KEYS:
            problems.append({"path": path, "key": key, "value": node})

    walk(value, "$", "$")
    return problems


# == 7 · las guardas de salida =====================================================================================
#: Subárboles que son la salida VERBATIM de otro módulo del repositorio. `score_problems` responde de lo que ESTE
#: módulo afirma, como ya hacía la capa anterior con las palabras del residente y con las rutas de procedencia:
#: revisar la frase de otro módulo sería revisar a quien no escribió esta lectura. Se conservan enteros en la
#: salida —son parte de la evidencia de que las dos lecturas dicen cosas distintas— y no se revisan aquí.
VERBATIM_FROM_ANOTHER_MODULE: tuple = ("the_repositorys_own_reading",)


def _own_claims(value: Any) -> Any:
    """La misma salida sin los subárboles que son palabras de otro módulo."""
    if isinstance(value, Mapping):
        return {key: _own_claims(value[key]) for key in value if str(key) not in VERBATIM_FROM_ANOTHER_MODULE}
    if isinstance(value, (list, tuple)):
        return [_own_claims(item) for item in value]
    return value


def score_problems(value: Any) -> list:
    """Cada sitio de la salida donde aparece una palabra de puntaje o de juicio. La lista es la de la capa anterior."""
    return mra.score_problems(_own_claims(value))


def reads_the_same_trace(reading: Mapping, trace: Mapping) -> bool:
    """Si esta lectura se calculó sobre ese registro. Liga la lectura a la evidencia, como el registro a la suya."""
    return str((reading.get("trace") or {}).get("trace_digest") or "") == str(trace.get("trace_digest") or "")


def reproduces(reading: Mapping, trace: Mapping, **kwargs) -> bool:
    """Si volver a leer el mismo registro da los mismos bytes. Sin reloj, sin azar y sin modelo."""
    return ct.canonical(read(trace, **kwargs)) == ct.canonical(reading)


def the_count_follows_the_material(first: Mapping, second: Mapping) -> dict:
    """Dos lecturas de LO MISMO dicho en dos encuentros distintos: si el conteo cambia, no mide a la persona."""
    return {
        "the_same_words": True,
        "counts": {"first": dict(first.get("adaptation_by_cell") or {}),
                   "second": dict(second.get("adaptation_by_cell") or {})},
        "pairs": {"first": int(first.get("consecutive_pairs") or 0),
                  "second": int(second.get("consecutive_pairs") or 0)},
        "the_counts_differ": (dict(first.get("adaptation_by_cell") or {}) != dict(second.get("adaptation_by_cell")
                                                                                 or {})
                              or first.get("consecutive_pairs") != second.get("consecutive_pairs")),
        "what_follows": ("El mismo residente, con las mismas palabras, da conteos distintos según lo que el "
                         "encuentro ofreció. Un conteo que se mueve con el material no ordena a dos personas, y "
                         "por eso ni esta lectura ni la formativa dan ninguna cifra por residente."),
        "approval": PROPOSED,
    }


def phrase_by_phrase(corpus: Mapping) -> dict:
    """Cada frase del léxico, medida sola sobre un corpus de frases: dónde coincide y dónde no.

    ``corpus`` es ``{nombre: [frases]}``, y quien llama lo construye del material REAL. Es la medida que `TD-282`
    pedía: frase por frase, y no «el léxico funciona». Una frase que no coincide con nada queda declarada como no
    ejercitada por este material, que es una propiedad del material y no de la frase.
    """
    tables = {"THEIR_OWN_EARLIER_STATEMENT": THEIR_OWN_EARLIER_STATEMENT,
              "WHAT_THE_ENCOUNTER_SHOWED": WHAT_THE_ENCOUNTER_SHOWED,
              "SAYS_IT_MATCHED_PHRASES": SAYS_IT_MATCHED_PHRASES,
              "SAYS_IT_DIFFERED_PHRASES": SAYS_IT_DIFFERED_PHRASES}
    rows = []
    for table, phrases in tables.items():
        for phrase in phrases:
            hits = {name: [text for text in texts if phrase in str(text).lower()]
                    for name, texts in dict(corpus).items()}
            rows.append({"table": table, "phrase": phrase,
                         "matches": {name: len(found) for name, found in hits.items()},
                         "quoted": {name: found for name, found in hits.items() if found},
                         "exercised_by_this_material": any(found for found in hits.values())})
    sides = {"THEIR_OWN_EARLIER_STATEMENT": THEIR_OWN_EARLIER_STATEMENT,
             "WHAT_THE_ENCOUNTER_SHOWED": WHAT_THE_ENCOUNTER_SHOWED}
    difference = {"SAYS_IT_MATCHED_PHRASES": SAYS_IT_MATCHED_PHRASES,
                  "SAYS_IT_DIFFERED_PHRASES": SAYS_IT_DIFFERED_PHRASES}
    exercised = [row for row in rows if row["exercised_by_this_material"]]
    return {
        "phrases": rows,
        "phrases_in_both_sides": [
            {"phrase": phrase, "sides": sorted(name for name, table in sides.items() if phrase in table)}
            for phrase in sorted({phrase for table in sides.values() for phrase in table})
            if len([name for name, table in sides.items() if phrase in table]) > 1],
        "phrases_a_difference_table_shares_with_a_side": [
            {"phrase": phrase,
             "side": next(name for name, table in sides.items() if phrase in table),
             "difference_table": sorted(name for name, table in difference.items() if phrase in table),
             "why_it_is_not_an_ambiguity": ("La tabla de diferencia sólo corre sobre una frase que ya nombra los "
                                            "dos lados: no decide ningún lado, así que compartir una frase con un "
                                            "lado no vuelve ambigua ninguna clasificación.")}
            for phrase in sorted({phrase for table in difference.values() for phrase in table})
            if any(phrase in table for table in sides.values())],
        "phrases_declared": len(rows),
        "phrases_this_material_exercises": len(exercised),
        "phrases_this_material_does_not_exercise": [{"table": row["table"], "phrase": row["phrase"]}
                                                    for row in rows if not row["exercised_by_this_material"]],
        "what_an_unexercised_phrase_means": (
            "Que este material no la ejercite es una propiedad del MATERIAL, no de la frase: el único encuentro "
            "con palabras escritas en la página y los dos que el motor jugó están en inglés, así que ninguna frase "
            "en español puede coincidir con nada. Declararlo es lo correcto; rellenarlo con sondas sería presentar "
            "una frase construida como si fuera material real."),
        "approval": PROPOSED,
    }


def report(trace: Mapping, *, record: Mapping | None = None) -> dict:
    """Todo lo de arriba en una sola llamada, sin modelo, sin azar y sin reloj."""
    reading = read(trace, record=record)
    return {"schema": "management_reasoning_consolidation_report_v1", "version": VERSION,
            "reading": reading, "material": mra.material(),
            "score_problems": score_problems(reading),
            "the_reflection_is_never_in_a_pair": the_reflection_is_never_in_a_pair(reading),
            "approval": PROPOSED}
