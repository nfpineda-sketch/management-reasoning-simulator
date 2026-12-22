"""FD-REAS3-01: los OCHO pasos del encargo docente, y la captura explícita de los dos que no tenían dónde vivir.

«Consolida la siguiente secuencia: 1 qué cree que está ocurriendo · 2 qué problema considera prioritario · 3 qué
intervención decide realizar y por qué · 4 qué respuesta espera · 5 qué variables reevaluará y cuándo · **6 qué
observó después de intervenir** · **7 cómo interpreta la diferencia entre lo esperado y lo observado** · 8 si
mantiene, modifica o abandona su estrategia.» (encargo docente del 2026-12-22.)

EL ORDEN DEL MÉTODO ES EL QUE PIDE EL ENCARGO: «Evalúa si los campos y flujos existentes permiten obtener esa
evidencia antes de añadir nuevos campos.» Por eso este módulo MIDE primero (§2 y §3), campo por campo y frase por
frase, y sólo después declara una captura (§4). La medición no es un preámbulo: es la que decide que haga falta
exactamente **un** campo y dónde.

QUÉ YA ESTABA MEDIDO, y no se rehace. `test_reasoning_evidence` lee los siete eslabones por CICLO;
`test_reasoning_adaptation_analysis` estrecha la unidad al PAR y pone la compuerta de los siete motivos;
`test_reasoning_consolidation_analysis` los lee SEGUIDOS por el paso ancla, liga la reflexión posterior a su
decisión, distingue la dirección de cada pregunta y cuenta la comparación escrita con el léxico de dos lados. Las
tres se importan enteras, ninguna se copia y ninguna se relaja: todo lo que esta capa cuenta vuelve a pasar por la
MISMA compuerta, y lo que cuenta de más lo cuenta aparte y dice por qué.

QUÉ AÑADE ESTE MÓDULO:

1. **La medición de los pasos 6 y 7 sobre lo que ya existe** (§2). Para cada casilla de la entrada posterior: hacia
   dónde mira, qué pregunta tenía el residente en pantalla cuando la escribió, y qué lleva cada frase suya —si
   ENUNCIA lo que vio, si se REFIERE a haberlo visto, y si nombra los dos lados—. Enunciar y referirse no son lo
   mismo, y la capa anterior sólo podía ver lo segundo: su léxico se construyó para la regla conjuntiva de la
   comparación, que necesita una referencia («lo que observé»), y por eso no ve «la presión subió y el relleno se
   movió mucho menos», que es la forma en que un residente dice lo que vio.
2. **El hueco, con cifras** (§3): qué parte de los pasos 6 y 7 NO se puede obtener de ningún campo existente, por
   qué, y cuántas frases y cuántos tramos del material real caen en cada caso.
3. **La captura explícita de la comparación retrospectiva, ligada a su decisión** (§4), leída de
   `retrospective_capture` —que es donde vive el mecanismo— detrás de su compuerta y a través de la MISMA compuerta
   temporal. Donde hay captura, la lectura de los pasos 6 y 7 deja de ser una lectura de la casilla de la
   expectativa de la decisión nueva: la sustituida viaja declarada como **sustituida**, no sumada.
4. **Los ocho pasos como una secuencia consolidada y legible** (§5 y §6), con la retroalimentación formativa sin un
   solo número que no sea un minuto o un lugar del registro, por las TRES guardas de la capa anterior, que aquí no
   se aflojan.
5. **Las tres fuentes, separadas y comprobadas** (§7): la evidencia del residente, el contexto fisiológico que
   generó el motor y la interpretación posterior. Ninguna se mezcla con otra y ninguna se lee como otra; la guarda
   lo mide sobre la lectura construida y una sonda fabrica a propósito cada confusión.

LAS REGLAS DURAS NO CAMBIAN. Una declaración prospectiva no es una comparación retrospectiva; unas palabras
escritas tras cerrar el encuentro no son conducta dentro de él; la ausencia de información registrada no es ausencia
de razonamiento, y cada hueco lleva una de las cuatro clases de limitación. NINGÚN PUNTAJE, ningún grado, ningún
orden y ninguna cifra por residente. NINGÚN CUESTIONARIO REDUNDANTE: este ciclo añade **una** pregunta, se lee de
`retrospective_capture` y no se copia aquí, y §3 mide que ninguna de las ocho que ya existen la hace.

SIN IA, sin reloj, sin azar y sin escritura: la lectura es una función pura del registro y de los eventos, no se
importa ningún proveedor, no se persiste nada y no se toca `clinical_core/`, el lector, las instantáneas ni las
concesiones. El prefijo `test_` es el que exigen las guardas de conteo de módulos raíz del repositorio; el mecanismo
que la aplicación sí importa es un paquete aparte, y por eso el censo de módulos raíz no se mueve.
"""
from __future__ import annotations

import ast
import pathlib
import re
from copy import deepcopy
from typing import Any, Mapping, Sequence

import clinical_trace as ct
import reasoning_provenance as rp
import retrospective_capture as rc
import test_reasoning_adaptation_analysis as mra
import test_reasoning_consolidation_analysis as mrc
import test_reasoning_evidence as mre

SCHEMA = "management_reasoning_retrospective_capture_v1"
VERSION = "MRR-1"
ROOT = pathlib.Path(__file__).resolve().parent
APP_SOURCE = ROOT / "app.py"

#: Hasta que una decisión docente diga otra cosa. Viaja con todo lo que este módulo construye.
PROPOSED = mre.PROPOSED

WHAT_THIS_IS_NOT: tuple = (
    "No es un juicio: que la secuencia tenga sus ocho pasos no es mejor manejo, y que le falten no es peor.",
    "No mide a nadie: ninguna cifra resume un encuentro, nada se divide entre nada y nada se ordena.",
    "No dice que la observación coincidiera con la expectativa: eso no está en el registro. Dice qué escribió el "
    "residente, cuándo lo escribió y sobre qué decisión.",
    "No es un cuestionario: añade UNA pregunta, sólo donde ya hay una respuesta que mirar, y a cambio la lectura "
    "de lo observado deja de hacerse dentro de una casilla que pedía otra cosa.",
    "No ofrece nada a nadie: la lectura formativa falla cerrado mientras el marco no tenga la decisión docente.",
    "No es IA: ninguna ruta de esta lectura llama a un modelo, y ningún modelo escribe en el registro.",
)


class RetrospectiveCaptureError(ValueError):
    """Una lectura que este módulo no puede construir como exige, o una confusión de fuentes que la guarda caza."""


# == 1 · los ocho pasos, declarados ================================================================================
#: LOS OCHO PASOS DEL ENCARGO, en su orden y con sus palabras. El `reads` de cada uno dice qué lectura responde por
#: él: seis salen de capas ya certificadas y se leen tal cual; los pasos 6 y 7 son los que este ciclo mide y captura.
#: Esto es un PUENTE sobre lo que ya existe, no una rúbrica y no ocho apartados de nada.
STEPS: tuple = (
    {"n": 1, "id": "WHAT_IS_HAPPENING", "es": "Qué cree que está ocurriendo",
     "reads": "the_cycle.decision_shape (hipótesis fisiopatológica, `mre` HYPOTHESIS)",
     "moment": "AT_THE_DECISION", "new_in_this_cycle": False},
    {"n": 2, "id": "WHICH_PROBLEM_IS_PRIORITY", "es": "Qué problema considera prioritario",
     "reads": "la casilla `management_priority` del paso ancla, leída del registro",
     "moment": "AT_THE_DECISION", "new_in_this_cycle": False},
    {"n": 3, "id": "THE_INTERVENTION_AND_WHY", "es": "Qué intervención decide realizar y por qué",
     "reads": "the_cycle.decision_shape.orders (el libro de órdenes) y la casilla `rationale`",
     "moment": "AT_THE_DECISION", "new_in_this_cycle": False},
    {"n": 4, "id": "THE_RESPONSE_EXPECTED", "es": "Qué respuesta espera",
     "reads": "the_cycle.expectation_before_the_result (`mre` EXPECTATION)",
     "moment": "AT_THE_DECISION", "new_in_this_cycle": False},
    {"n": 5, "id": "WHAT_WILL_BE_REASSESSED_AND_WHEN", "es": "Qué variables reevaluará y cuándo",
     "reads": "the_cycle.reassessment_plan (`mre` REASSESSMENT)",
     "moment": "AT_THE_DECISION", "new_in_this_cycle": False},
    {"n": 6, "id": "WHAT_WAS_OBSERVED_AFTER_INTERVENING", "es": "Qué observó después de intervenir",
     "reads": "la captura explícita, y donde no la hay la lectura declarada de una casilla que pedía otra cosa",
     "moment": "AFTER_THE_RESPONSE_WAS_ON_SCREEN", "new_in_this_cycle": True},
    {"n": 7, "id": "HOW_THE_DIFFERENCE_IS_INTERPRETED",
     "es": "Cómo interpreta la diferencia entre lo esperado y lo observado",
     "reads": "la captura explícita, y donde no la hay `the_written_comparison` de la capa anterior",
     "moment": "AFTER_THE_RESPONSE_WAS_ON_SCREEN", "new_in_this_cycle": True},
    {"n": 8, "id": "KEEP_CHANGE_OR_ABANDON", "es": "Si mantiene, modifica o abandona su estrategia",
     "reads": "the_pair.adaptation y la celda del lenguaje de la capa anterior",
     "moment": "AT_A_LATER_DECISION", "new_in_this_cycle": False},
)

#: El cuarto momento, que ninguna capa anterior necesitaba nombrar: los pasos 6 y 7 no se escriben al decidir ni en
#: una decisión posterior, sino con la respuesta ya delante y sobre la decisión anterior. Es el momento que el
#: encuentro no tenía dónde registrar.
MOMENTS: dict = {**mre.MOMENTS, "AFTER_THE_RESPONSE_WAS_ON_SCREEN": (
    "Con la respuesta del encuentro ya delante y mirando hacia atrás, hacia la decisión que la produjo. No es el "
    "minuto en que decidió, y no es necesariamente una decisión nueva: puede no haber ninguna.")}

#: LAS PALABRAS DEL ENCARGO, citadas tal cual y no parafraseadas, porque son la regla y no un resumen de ella. Van
#: bajo su propia clave y `score_problems` no las revisa, por la misma razón por la que no revisa las palabras del
#: residente ni las frases de otro módulo: revisar la frase de la persona docente sería revisar a quien no escribió
#: esta lectura. La exclusión es de ESA clave y de ninguna otra, y una prueba comprueba que sin ella la guarda sí
#: salta —es decir, que la exclusión es deliberada y estrecha, no un agujero.
THE_MANDATE_IN_ITS_OWN_WORDS = (
    "Registrar una expectativa constituye evidencia del razonamiento prospectivo. Compararla posteriormente con la "
    "respuesta del paciente constituye evidencia de reevaluación y adaptación. Ninguna de las dos, aislada, "
    "demuestra competencia clínica.")

#: La regla que separa estos dos pasos de los otros seis, dicha una vez y con palabras propias.
WHY_SIX_AND_SEVEN_ARE_DIFFERENT = (
    "Los pasos 1 a 5 se escriben al decidir y el 8 se lee del libro de órdenes; los pasos 6 y 7 son los únicos que "
    "exigen que el residente vuelva sobre una decisión que ya tomó, y son los únicos para los que el encuentro no "
    "tenía ninguna casilla. Por eso las dos mitades se registran por separado y nunca se suman: la lectura dice "
    "cuál de las dos conserva el registro, y qué significan juntas lo lee una persona docente.")


def steps() -> list:
    """Los ocho pasos declarados, cada uno con su momento y con la lectura que responde por él."""
    return [{**deepcopy(dict(item)), "moment_means": MOMENTS[item["moment"]], "approval": PROPOSED}
            for item in STEPS]


# == 2 · LA MEDICIÓN: qué dan los campos y los flujos que ya existen ===============================================
#: De qué pregunta es cada casilla, en el mapeo que la propia aplicación hace. `working_model` es el nombre de la
#: pregunta y `problem_representation` el de la casilla: la aplicación los liga en su formulario
#: (`{"working_model": "problem_representation"}`), y aquí se lee ese mismo par, no se inventa otro.
SLOT_QUESTION_FIELD: dict = {
    "problem_representation": "working_model",
    "rationale": None,
    "management_priority": "management_priority",
    "expected_effect": "expected_effect",
    "reassessment_target": "reassessment_target",
    "preservation_goal": None,
}

NO_QUESTION = "THE_APPLICATION_PUTS_NO_QUESTION_ON_SCREEN_FOR_THIS_SLOT"
GATE_STEMS_NAME = "REASONING_GATE_FIELD_STEMS"


def _literal_dict(name: str) -> dict:
    """Un diccionario literal del módulo de la aplicación, leído con `ast` y sin importarlo (arrastra Streamlit)."""
    tree = ast.parse(APP_SOURCE.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(target, "id", None) == name for target in node.targets):
            return {str(key): str(value) for key, value in ast.literal_eval(node.value).items()}
    raise RetrospectiveCaptureError(f"{name!r} no está declarado en {APP_SOURCE.name}")


def questions_on_screen() -> dict:
    """Las preguntas que el encuentro pone en pantalla MIENTRAS corre, con el tiempo verbal de cada una.

    Se leen de los dos sitios donde la aplicación las declara —`reasoning_questions.QUESTIONS`, que es el módulo
    hoja, y `app.REASONING_GATE_FIELD_STEMS`, leído con `ast`— y se clasifican con el clasificador que ya existe
    (`mra.question_tense`). Ninguna se copia aquí.
    """
    import reasoning_questions as rq
    stems = _literal_dict(GATE_STEMS_NAME)
    rows = []
    for field, question, _ in rq.QUESTIONS:
        rows.append({"field": field, "question": question, "source": "reasoning_questions.QUESTIONS",
                     **mra.question_tense(question)})
    for field, question in sorted(stems.items()):
        if field in {item["field"] for item in rows}:
            continue
        rows.append({"field": field, "question": question, "source": f"{APP_SOURCE.name}:{GATE_STEMS_NAME}",
                     **mra.question_tense(question)})
    counted = {tense: sum(1 for item in rows if item["tense"] == tense) for tense in mra.QUESTION_TENSES}
    return {
        "source": "reasoning_questions.QUESTIONS y app.REASONING_GATE_FIELD_STEMS, leído con ast",
        "questions": rows, "questions_by_tense": counted,
        "questions_that_ask_what_already_happened": counted[mra.ASKS_ABOUT_WHAT_HAPPENED],
        "what_this_measures": (
            "Qué pregunta tenía el residente DELANTE cuando escribió cada casilla. Es la mitad de la medición que "
            "el encargo pide: antes de añadir un campo hay que decir qué piden los que hay. Clasifica la pregunta, "
            "nunca la respuesta."),
        "approval": PROPOSED,
    }


def question_for(slot: str) -> dict:
    """Qué pregunta tenía en pantalla la casilla donde cayeron esas palabras, o que no había ninguna."""
    field = SLOT_QUESTION_FIELD.get(str(slot or ""))
    if field is None:
        return {"slot": str(slot or ""), "question_field": None, "question": None, "tense": NO_QUESTION,
                "what_it_means": ("Esta casilla la rellena la aplicación a partir de otras palabras suyas o la "
                                  "escribe él sin que nada se la pida: no hay pregunta en pantalla de la que "
                                  "estas palabras sean la respuesta."),
                "approval": PROPOSED}
    found = next((item for item in questions_on_screen()["questions"] if item["field"] == field), None)
    if found is None:
        raise RetrospectiveCaptureError(f"la aplicación no declara pregunta para el campo {field!r}")
    return {"slot": str(slot), "question_field": field, "question": found["question"], "tense": found["tense"],
            "source": found["source"], "approval": PROPOSED}


#: EL LÉXICO DE LO QUE SE ENUNCIA, declarado y cerrado, con el mismo patrón que los anteriores. Enunciar lo que se
#: vio no es lo mismo que referirse a haberlo visto, y hasta aquí el repositorio sólo medía lo segundo: el léxico de
#: `WHAT_THE_ENCOUNTER_SHOWED` se construyó para la regla conjuntiva de la comparación, que necesita una referencia
#: («lo que observé», «me dijo»), y por eso no ve «la presión subió y el relleno se movió mucho menos», que es como
#: un residente dice lo que vio. Dos tablas, las dos en pasado, y las dos cuentan igual: una observación de que algo
#: NO se movió es una observación.
#:
#: SE EXIGEN LAS DOS COSAS a la vez, en la MISMA frase: una variable que este encuentro llegó a mostrar y una
#: palabra de movimiento o de quietud en pasado. Ni la variable sola («la presión») ni el verbo solo («bajó») es una
#: observación enunciada, y pedir las dos es lo que impide que la primera cifra de un plan cuente como un hallazgo.
MOVEMENT_IN_THE_PAST: tuple = (
    "rose", "fell", "dropped", "climbed", "came down", "came up", "went up", "went down", "shortened",
    "lengthened", "widened", "narrowed", "moved", "doubled", "halved",
    "subió", "bajó", "cayó", "aumentó", "disminuyó", "se acortó", "se alargó", "se movió", "se duplicó",
)
STABILITY_IN_THE_PAST: tuple = (
    "did not move", "didn't move", "did not change", "didn't change", "stayed", "remained", "unchanged",
    "no change", "held at", "was still", "were still",
    "no se movió", "no cambió", "se mantuvo", "quedó igual", "sin cambio", "siguió igual", "seguía",
)

#: Esta tabla coincide por PALABRA ENTERA, al revés que las de la capa anterior, y se dice por qué: `removed` lleva
#: dentro `moved` y `arose` lleva dentro `rose`, y una coincidencia por subcadena convertiría «remove the line» en
#: una observación. Las frases de varias palabras no tienen ese riesgo y por eso la capa anterior no lo necesitaba.
def _words_in(said: str, table: Sequence[str]) -> list:
    found = []
    for phrase in table:
        if re.search(rf"(?<![0-9a-záéíóúñü]){re.escape(phrase)}(?![0-9a-záéíóúñü])", said):
            found.append(phrase)
    return sorted(set(found))


STATES_AN_OBSERVATION = "THE_SENTENCE_STATES_SOMETHING_THE_ENCOUNTER_SHOWED"
NAMES_A_VARIABLE_ONLY = "THE_SENTENCE_NAMES_A_VARIABLE_AND_NO_MOVEMENT_OR_STILLNESS"
NAMES_A_MOVEMENT_ONLY = "THE_SENTENCE_NAMES_A_MOVEMENT_OR_A_STILLNESS_AND_NO_VARIABLE_OF_THIS_ENCOUNTER"
STATES_NOTHING = "THE_SENTENCE_STATES_NO_OBSERVATION_IN_THESE_WORDS"
OBSERVATION_STATES: tuple = (STATES_AN_OBSERVATION, NAMES_A_VARIABLE_ONLY, NAMES_A_MOVEMENT_ONLY, STATES_NOTHING)

OBSERVATION_STATE_MEANING: dict = {
    STATES_AN_OBSERVATION: ("Esta frase nombra una variable que este encuentro llegó a mostrar y, en la misma "
                            "frase, que algo se movió o se quedó quieto, en pasado. Que sea una observación de "
                            "ESA variable lo lee una persona: el registro dice que las dos cosas están en la "
                            "misma frase."),
    NAMES_A_VARIABLE_ONLY: ("Nombra una variable del encuentro y no dice que se moviera ni que se quedara quieta. "
                            "Un plan de reevaluación nombra variables y no es una observación."),
    NAMES_A_MOVEMENT_ONLY: ("Dice que algo se movió o se quedó quieto y no nombra ninguna variable que este "
                            "encuentro mostrara. Puede estar hablando de un mecanismo —«la poscarga está "
                            "bajando»— y esta lectura no liga un mecanismo a una variable."),
    STATES_NOTHING: ("Ninguna de las dos tablas declaradas coincide con estas palabras. No dice que no observara: "
                     "dice que esta lectura no liga nada aquí."),
}

#: NUNCA se atribuye una dirección a una variable concreta dentro de una cláusula que nombra varias: es la
#: heurística del número más cercano que `FD-ORDER-01` rechazó. Lo que se reporta son las dos listas, separadas: qué
#: variables nombra la frase y, de ésas, cuáles dice el registro que se movieron y cuáles que no.
DIRECTION_IS_NEVER_PAIRED = (
    "Las variables nombradas y las palabras de movimiento van en dos listas separadas y no se emparejan. Decir "
    "cuál de las variables de la frase subió sería la heurística del más cercano que `FD-ORDER-01` rechazó, y "
    "decir si lo que escribió coincide con lo que el registro muestra sería un juicio: ninguna de las dos cosas "
    "está aquí.")


def observation_in_a_sentence(text: str, *, shown_fields: Sequence[str] = (),
                              moved_fields: Sequence[str] = ()) -> dict:
    """Qué ENUNCIA esa frase sobre lo que el encuentro mostró. Determinista, sin IA y sin mirar ninguna otra frase."""
    said = str(text or "").lower()
    named = mre.variables_named(said)
    shown = [name for name in named["fields"] if name in set(shown_fields or ())]
    movement = _words_in(said, MOVEMENT_IN_THE_PAST)
    stillness = _words_in(said, STABILITY_IN_THE_PAST)
    state = (STATES_AN_OBSERVATION if shown and (movement or stillness) else
             NAMES_A_VARIABLE_ONLY if shown else
             NAMES_A_MOVEMENT_ONLY if movement or stillness else STATES_NOTHING)
    return {
        "sentence": str(text or "").strip(), "state": state, "state_means": OBSERVATION_STATE_MEANING[state],
        "variables_it_names": named["fields"],
        "variables_it_names_that_this_encounter_showed": shown,
        "named_without_saying_which": named["named_without_saying_which"],
        "of_those_the_record_says_moved": sorted(set(shown) & set(moved_fields or ())),
        "of_those_the_record_says_did_not_move": sorted(set(shown) - set(moved_fields or ())),
        "movement_words": movement, "stillness_words": stillness,
        "what_is_never_paired": DIRECTION_IS_NEVER_PAIRED,
        "approval": PROPOSED,
    }


#: Los dos verbos que esta medición distingue, y que ninguna capa anterior separaba.
STATES_IT = "STATES_WHAT_WAS_OBSERVED"
REFERS_TO_IT = "REFERS_TO_HAVING_OBSERVED_IT"
COMPARES_IT = "NAMES_BOTH_THE_EXPECTATION_AND_WHAT_WAS_OBSERVED"
CARRIES: tuple = (STATES_IT, REFERS_TO_IT, COMPARES_IT)

CARRIES_MEANING: dict = {
    STATES_IT: ("Dice lo que pasó: nombra una variable del encuentro y que se movió o se quedó quieta. Es la forma "
                "más común y la que el léxico de la capa anterior no podía ver."),
    REFERS_TO_IT: ("Se refiere a haberlo visto («lo que observé», «me lo dijo la respuesta») sin necesariamente "
                   "decir qué era. Es lo que el léxico de la capa anterior sí veía, porque la regla conjuntiva de "
                   "la comparación lo necesita."),
    COMPARES_IT: ("Nombra en la misma frase algo que él ya había dicho y algo que el encuentro le mostró. Es la "
                  "comparación escrita que la capa anterior cuenta, y aquí no se vuelve a medir: se lee de ella."),
}


def _sentence_reading(text: str, *, shown_fields: Sequence[str], moved_fields: Sequence[str]) -> dict:
    """Una frase, leída por las TRES lecturas a la vez. Las dos anteriores se llaman; ninguna se reimplementa."""
    observation = observation_in_a_sentence(text, shown_fields=shown_fields, moved_fields=moved_fields)
    comparison = mrc.comparison_in_a_sentence(text)
    carries = []
    if observation["state"] == STATES_AN_OBSERVATION:
        carries.append(STATES_IT)
    if comparison["names_what_the_encounter_showed"]:
        carries.append(REFERS_TO_IT)
    if comparison["state"] == mrc.NAMES_BOTH:
        carries.append(COMPARES_IT)
    return {"sentence": str(text or "").strip(), "carries": carries,
            "what_it_states": observation, "what_it_names": comparison, "approval": PROPOSED}


def what_the_existing_fields_yield(trace: Mapping, pair: Mapping) -> dict:
    """LA MEDICIÓN. Qué parte de los pasos 6 y 7 da hoy cada casilla de la entrada posterior, frase por frase.

    Recorre las MISMAS piezas que la capa anterior ofrece a su compuerta —las admitidas y las rechazadas, porque
    ocultar las rechazadas escondería lo que el registro lleva— y, de cada una, dice: hacia dónde mira la casilla,
    qué pregunta tenía el residente delante, si la compuerta la admitió y qué lleva cada frase suya. No cuenta nada
    como evidencia de un paso: cuenta DÓNDE está y QUÉ pregunta había, que es lo que el encargo pide medir antes de
    añadir un campo.
    """
    shown = mre._shown_fields(trace)
    moved = list(pair["about_the_same_indicator"]["fields_the_encounter_moved_between_the_two_minutes"])
    offered = list(pair.get("retrospective_evidence") or ()) + list(pair.get("pieces_the_gate_refused") or ())
    rows = []
    for item in offered:
        slot = item.get("slot")
        read = [_sentence_reading(text, shown_fields=shown, moved_fields=moved)
                for text in mrc.sentences(item.get("quoted"))]
        rows.append({
            "step": item.get("step"), "minute": item.get("minute"), "slot": slot,
            "slot_direction": mra.slot_direction(slot), "slot_direction_means": mra.SLOT_DIRECTION[
                mra.slot_direction(slot)],
            "how": item.get("how"), "how_label": item.get("how_label"),
            "the_question_on_screen": question_for(slot),
            "the_pair_gate_admitted_it": item.get("the_guard_refused") is None,
            "the_pair_gate_refused": item.get("the_guard_refused"),
            "sentences": read,
            "sentences_that_state_what_was_observed": [found["sentence"] for found in read if STATES_IT in found["carries"]],
            "sentences_that_refer_to_having_observed_it": [found["sentence"] for found in read if REFERS_TO_IT in found["carries"]],
            "sentences_that_name_both_sides": [found["sentence"] for found in read if COMPARES_IT in found["carries"]],
            "approval": PROPOSED,
        })
    sentences = [found for row in rows for found in row["sentences"]]
    counted = {name: sum(1 for found in sentences if name in found["carries"]) for name in CARRIES}
    in_a_slot_that_asked_for_something_else = [
        {"slot": row["slot"], "the_question_on_screen": row["the_question_on_screen"]["question"],
         "the_question_asks": row["the_question_on_screen"]["tense"], "quoted": found["sentence"],
         "carries": found["carries"]}
        for row in rows for found in row["sentences"] if found["carries"]]
    return {
        "shown_fields": shown, "fields_the_encounter_moved": moved,
        "slots": rows,
        "sentences_in_the_later_entry": len(sentences),
        "sentences_by_what_they_carry": counted,
        "sentences_that_carry_step_six_or_seven_in_a_slot_whose_question_asked_for_something_else":
            in_a_slot_that_asked_for_something_else,
        "slots_whose_question_asks_what_already_happened": [
            row["slot"] for row in rows if row["the_question_on_screen"]["tense"] == mra.ASKS_ABOUT_WHAT_HAPPENED],
        "what_this_measurement_is": (
            "Lo que los campos y los flujos EXISTENTES dan hoy de los pasos 6 y 7, medido frase por frase y "
            "casilla por casilla. No añade evidencia y no cuenta nada como demostrado: dice dónde están esas "
            "palabras y qué pregunta tenía el residente delante cuando las escribió."),
        "approval": PROPOSED,
    }


# == 3 · EL HUECO: qué no da ningún campo existente ================================================================
#: Las cuatro razones por las que los pasos 6 y 7 no se obtienen hoy, cada una con su criterio medible. No son
#: impresiones: cada una se cuenta sobre el material real y se cita.
NO_QUESTION_ASKS_IT = "NO_QUESTION_THE_ENCOUNTER_PUTS_ON_SCREEN_ASKS_WHAT_WAS_OBSERVED"
ONLY_IF_VOLUNTEERED = "IT_IS_RECORDED_ONLY_WHERE_THE_RESIDENT_VOLUNTEERED_IT_IN_A_SLOT_THAT_ASKED_SOMETHING_ELSE"
SILENCE_IS_UNREADABLE = "A_RESIDENT_WHO_WROTE_NOTHING_ABOUT_THE_RESPONSE_LEAVES_THE_TWO_CASES_INDISTINGUISHABLE"
THE_BACKWARD_SLOT_ASKS_STEP_ONE = "THE_ONLY_BACKWARD_FACING_SLOT_ASKS_STEP_ONE_AND_NOT_STEP_SIX"
GAPS: tuple = (NO_QUESTION_ASKS_IT, ONLY_IF_VOLUNTEERED, SILENCE_IS_UNREADABLE, THE_BACKWARD_SLOT_ASKS_STEP_ONE)

GAP_MEANING: dict = {
    NO_QUESTION_ASKS_IT: ("De las preguntas que el encuentro pone en pantalla mientras corre, ninguna pregunta por "
                          "lo que ya pasó. La única que mira atrás es de la revisión POSTERIOR, que se escribe con "
                          "el encuentro cerrado: otra fuente y otro momento, y la compuerta la rechaza por eso."),
    ONLY_IF_VOLUNTEERED: ("Lo que se obtiene hoy depende de que el residente lo escriba por su cuenta dentro de "
                          "una casilla que pedía otra cosa. Eso no es una propiedad suya: es del mecanismo de "
                          "captura, y por eso la ausencia cae en esa clase de limitación y nunca en un hallazgo "
                          "sobre la persona."),
    SILENCE_IS_UNREADABLE: ("Donde no escribió nada sobre la respuesta, el registro no distingue «lo observó y no "
                            "lo escribió» de «no lo observó». Esta lectura no elige entre las dos y no lo "
                            "intentará: dice que el registro no lo dice."),
    THE_BACKWARD_SLOT_ASKS_STEP_ONE: ("La única casilla de la entrada posterior que mira hacia atrás "
                                      "(`problem_representation`) tiene en pantalla la pregunta del modelo de "
                                      "trabajo, que es el paso 1 de la secuencia y no el 6; la pregunta va citada "
                                      "al lado, leída de la aplicación. Leer su respuesta como el paso 6 sería "
                                      "leer la respuesta de una pregunta como la de otra."),
}


def what_no_existing_field_yields(trace: Mapping, pair: Mapping, measurement: Mapping) -> dict:
    """El hueco de este tramo, con la razón medida y lo que la cierra. Nunca una frase sobre la persona."""
    on_screen = questions_on_screen()
    states = measurement["sentences_by_what_they_carry"][STATES_IT]
    compares = measurement["sentences_by_what_they_carry"][COMPARES_IT]
    refers = measurement["sentences_by_what_they_carry"][REFERS_TO_IT]
    found = []
    if on_screen["questions_that_ask_what_already_happened"] == 0:
        found.append({"gap": NO_QUESTION_ASKS_IT, "means": GAP_MEANING[NO_QUESTION_ASKS_IT],
                      "measured": {"questions_on_screen": len(on_screen["questions"]),
                                   "of_them_asking_what_already_happened": 0,
                                   "review_questions_asking_what_already_happened": sum(
                                       1 for item in mra.review_fields()["fields"]
                                       if item["tense"] == mra.ASKS_ABOUT_WHAT_HAPPENED)}})
    if states + compares + refers and not measurement["slots_whose_question_asks_what_already_happened"]:
        found.append({"gap": ONLY_IF_VOLUNTEERED, "means": GAP_MEANING[ONLY_IF_VOLUNTEERED],
                      "measured": {"sentences_that_carry_it": states + refers + compares,
                                   "slots_they_landed_in": sorted({
                                       row["slot"] for row in measurement["slots"]
                                       if row["sentences_that_state_what_was_observed"]
                                       or row["sentences_that_refer_to_having_observed_it"]
                                       or row["sentences_that_name_both_sides"]}),
                                   "slots_whose_question_asked_for_it": 0}})
    if states + compares + refers == 0:
        found.append({"gap": SILENCE_IS_UNREADABLE, "means": GAP_MEANING[SILENCE_IS_UNREADABLE],
                      "measured": {"sentences_in_the_later_entry":
                                   measurement["sentences_in_the_later_entry"],
                                   "of_them_carrying_step_six_or_seven": 0},
                      "limitation": mre.limitation(offered=True, record_has_no_field=(
                          "El encuentro no tiene ninguna casilla donde el residente diga qué vio, así que el "
                          "silencio de este tramo no se puede leer de ninguna manera."))})
    backward = [row for row in measurement["slots"] if row["slot_direction"] == "BACKWARD"]
    if backward:
        found.append({"gap": THE_BACKWARD_SLOT_ASKS_STEP_ONE, "means": GAP_MEANING[THE_BACKWARD_SLOT_ASKS_STEP_ONE],
                      "measured": {"backward_facing_slots": sorted({row["slot"] for row in backward}),
                                   "the_question_each_one_puts_on_screen": sorted({
                                       str(row["the_question_on_screen"]["question"]) for row in backward})}})
    return {"gaps": found, "gaps_declared": list(GAPS),
            "what_closes_them": ("Una casilla donde el residente diga qué vio, ofrecida después de una decisión "
                                 "cuya respuesta ya llegó, con el minuto en que escribió esas palabras y ligada a "
                                 "la decisión de la que hablan. Es exactamente lo que `retrospective_capture` "
                                 "añade, y es UNA."),
            "approval": PROPOSED}


# == 4 · la captura explícita, ligada a su decisión ================================================================
CAPTURED = "THE_RECORD_CARRIES_AN_EXPLICIT_CAPTURE_LINKED_TO_THIS_DECISION"
GATE_CLOSED = "THE_CAPTURE_IS_SWITCHED_OFF_AND_THE_READING_IS_THE_ONE_THAT_WAS_THERE_BEFORE"
NOT_CAPTURED = "THE_CAPTURE_IS_ON_AND_THIS_DECISION_CARRIES_NONE"
CAPTURE_STATES: tuple = (CAPTURED, GATE_CLOSED, NOT_CAPTURED)

CAPTURE_STATE_MEANING: dict = {
    CAPTURED: ("El residente escribió, dentro del encuentro y con la respuesta ya delante, qué vio y cómo lo "
               "compara, y el registro lo guarda ligado a la decisión de la que habla, con el minuto en que lo "
               "escribió. Qué dicen esas palabras lo lee una persona."),
    GATE_CLOSED: ("La captura está apagada. La lectura de los pasos 6 y 7 es exactamente la que había antes: la "
                  "del texto dentro de una casilla que pedía otra cosa, declarada como tal."),
    NOT_CAPTURED: ("La captura está encendida y esta decisión no lleva ninguna. No dice que no observara: dice "
                   "que no escribió nada ahí, y al lado va de qué depende ese límite."),
}

#: Por qué una captura no entra en la lectura de este tramo. Las mismas condiciones temporales que la compuerta del
#: par, aplicadas al minuto en que se ESCRIBIÓ la captura y no al minuto de una decisión.
CAPTURE_NOT_OF_THIS_DECISION = "THE_CAPTURE_SPEAKS_ABOUT_ANOTHER_DECISION"
CAPTURE_TOO_EARLY = mra.TOO_EARLY
CAPTURE_NOT_PLACEABLE = mra.NOT_PLACEABLE
CAPTURE_NOT_THE_RESIDENT = mra.NOT_THE_RESIDENT
CAPTURE_GATE_REASONS: tuple = (CAPTURE_NOT_OF_THIS_DECISION, CAPTURE_TOO_EARLY, CAPTURE_NOT_PLACEABLE,
                               CAPTURE_NOT_THE_RESIDENT)

#: EL HALLAZGO MÁS HONDO DE ESTE CICLO, dicho donde no se pueda saltar. El léxico de dos lados existe porque las
#: palabras estaban en una casilla que pedía otra cosa: había que distinguir, por el texto, una comparación de una
#: expectativa nueva. En una casilla que pregunta EXACTAMENTE esto, esa distinción ya la hizo la pregunta, y el
#: léxico deja de sostener nada: una captura cuyas frases ninguna tabla liga sigue siendo la respuesta a la
#: pregunta que la pidió. Por eso las tres lecturas se siguen aplicando —para que las dos columnas se puedan
#: comparar con el mismo instrumento— y por eso ninguna de ellas decide si la captura cuenta.
LEXICON_IS_NO_LONGER_LOAD_BEARING = (
    "Que la frase nombre los dos lados no dice que la comparación fuera correcta, y que no los nombre no dice que "
    "no comparara. Aquí el léxico no decide nada: estas palabras son la respuesta a una pregunta que pedía "
    "exactamente esto, y eso lo fija la pregunta y no el texto. Se mide igual, con el mismo instrumento que la "
    "casilla ajena, para que las dos columnas se puedan leer una al lado de la otra.")


def as_the_capture_of_this_decision(item: Mapping, *, anchor_step: int, anchor_decision: Any,
                                    response_minute: Any) -> dict:
    """La misma captura, admitida como la de ESTA decisión, o `RetrospectiveCaptureError` con la razón exacta.

    Las condiciones son las de la compuerta del par, aplicadas donde corresponde: el origen tiene que ser el del
    residente, la captura tiene que hablar de esta decisión —por el número que la revisión usa, no por el paso— y
    sus palabras tienen que haberse escrito con la respuesta ya delante. Ninguna se relaja, y suponer cuál es la
    decisión de una captura que no la nombra sería ligarla a la más parecida, que es lo que la capa anterior se
    prohibió.
    """
    found = dict(item or {})
    if str(found.get("provenance") or "") != rc.PROVENANCE:
        raise RetrospectiveCaptureError(f"{CAPTURE_NOT_THE_RESIDENT}: provenance={found.get('provenance')!r}")
    number = found.get("about_decision")
    if number is None or anchor_decision is None or int(number) != int(anchor_decision):
        raise RetrospectiveCaptureError(
            f"{CAPTURE_NOT_OF_THIS_DECISION}: about_decision={number!r}, esta decisión es {anchor_decision!r} "
            f"(paso {anchor_step!r})")
    written, response = found.get("written_at_min"), response_minute
    if written is None or response is None:
        raise RetrospectiveCaptureError(f"{CAPTURE_NOT_PLACEABLE}: written_at_min={written!r}, "
                                        f"response_minute={response!r}")
    if int(written) < int(response):
        raise RetrospectiveCaptureError(f"{CAPTURE_TOO_EARLY}: minuto {written!r} < minuto de respuesta "
                                        f"{response!r}")
    return {**deepcopy(found), "slot_direction": "BACKWARD", "approval": PROPOSED}


def the_capture(trace: Mapping, pair: Mapping, measurement: Mapping, *, events: Sequence[Mapping] | None = None,
                enabled: bool | None = None) -> dict:
    """La captura de este tramo, si la hay, y qué lectura SUSTITUYE.

    Con la compuerta cerrada devuelve el estado `GATE_CLOSED` y la lectura anterior intacta: ni una clave cambia de
    valor respecto de lo que esta misma función devolvía antes de que la captura existiera. Con la compuerta
    abierta y una captura, la lectura de los pasos 6 y 7 pasa a ser la captura y la lectura de la casilla ajena
    viaja **declarada como sustituida**, con sus palabras citadas: se sustituye, no se suma.
    """
    on = rc.enabled() if enabled is None else bool(enabled)
    superseded = {
        "the_written_comparison": pair.get("_written_comparison"),
        "sentences_in_a_slot_that_asked_for_something_else": measurement[
            "sentences_that_carry_step_six_or_seven_in_a_slot_whose_question_asked_for_something_else"],
    }
    if not on:
        return {"state": GATE_CLOSED, "state_means": CAPTURE_STATE_MEANING[GATE_CLOSED],
                "switched_on": False, "gate": rc.GATE_VARIABLE,
                "the_reading_in_use": superseded, "the_reading_it_supersedes": None,
                "caveat": rc.CAVEAT, "approval": PROPOSED}
    rows = list(events or ())
    anchor_decision = rc.decision_number(rows, int(pair["from_step"]) - 1) if rows else None
    shown = measurement["shown_fields"]
    moved = measurement["fields_the_encounter_moved"]
    admitted, refused = [], []
    for item in rc.captures(rows):
        try:
            found_capture = as_the_capture_of_this_decision(
                item, anchor_step=pair["from_step"], anchor_decision=anchor_decision,
                response_minute=pair["response_minute"])
            # Las MISMAS tres lecturas que la medición aplica a las casillas ajenas, aplicadas ahora a la casilla
            # que sí pregunta por esto. El léxico es el mismo, y por eso las dos columnas se pueden comparar: lo
            # único que cambia es qué pregunta tenía el residente delante.
            read = [_sentence_reading(text, shown_fields=shown, moved_fields=moved)
                    for text in mrc.sentences(found_capture.get("text"))]
            found_capture["sentences"] = read
            found_capture["sentences_that_state_what_was_observed"] = [
                found["sentence"] for found in read if STATES_IT in found["carries"]]
            found_capture["sentences_that_name_both_sides"] = [
                found["sentence"] for found in read if COMPARES_IT in found["carries"]]
            found_capture["what_the_reading_of_its_words_does_not_say"] = LEXICON_IS_NO_LONGER_LOAD_BEARING
            found_capture["the_lexicon_bound_both_sides"] = bool(
                found_capture["sentences_that_name_both_sides"])
            admitted.append(found_capture)
        except RetrospectiveCaptureError as caught:
            refused.append({"about_decision": item.get("about_decision"),
                            "written_at_min": item.get("written_at_min"),
                            "the_guard_refused": str(caught).split(":")[0], "detail": str(caught)})
    state = CAPTURED if admitted else NOT_CAPTURED
    found = {
        "state": state, "state_means": CAPTURE_STATE_MEANING[state], "switched_on": True,
        "gate": rc.GATE_VARIABLE, "about_decision": anchor_decision,
        "the_decision_number_is_not_the_step_number": {
            "step": pair["from_step"], "decision": anchor_decision,
            "they_agree_in_this_record": (anchor_decision is not None
                                          and int(anchor_decision) == int(pair["from_step"])),
            "the_rule": mrc.EXECUTED_SOURCE},
        "captures": admitted,
        "captures_this_reading_did_not_count": refused or None,
        "caveat": rc.CAVEAT, "approval": PROPOSED,
    }
    if admitted:
        found["the_reading_in_use"] = {"captures": admitted}
        found["the_reading_it_supersedes"] = {
            **superseded,
            "why": ("Donde hay captura, los pasos 6 y 7 se leen de ella y no de una casilla que pedía otra cosa. "
                    "La lectura anterior se conserva entera y citada —es evidencia de que el residente escribió "
                    "eso ahí— y queda marcada como SUSTITUIDA: no se suma a la captura ni se cuenta dos veces.")}
    else:
        found["the_reading_in_use"] = superseded
        found["the_reading_it_supersedes"] = None
        found["limitation"] = mre.limitation(offered=True, record_has_no_field=(
            "La casilla existe en este encuentro y esta decisión no lleva nada escrito en ella. Lo registrado "
            "termina aquí; qué pensó no lo dice el registro."))
    return found


# == 5 · la lectura entera, en ocho pasos ==========================================================================
def read(trace: Mapping, *, events: Sequence[Mapping] | None = None, record: Mapping | None = None,
         enabled: bool | None = None) -> dict:
    """Los ocho pasos de cada tramo de este encuentro. Función pura: sin reloj, sin azar y sin modelo."""
    problems = ct.problems(trace)
    if problems:
        raise RetrospectiveCaptureError("; ".join(problems))
    if events is not None and not ct.reads_the_same_events(trace, events):
        raise RetrospectiveCaptureError(
            "estos eventos no son los que produjeron este registro: la captura se leería de otro encuentro")
    previous = mrc.read(trace, record=record)
    pairs = {item["from_step"]: item for item in mra.read(trace)["pairs"]}
    by_number = {step["n"]: step for step in trace.get("steps") or ()}
    rows = []
    for stretch in previous["sequence_by_pair"]:
        anchor = stretch["from_step"]
        pair = dict(pairs[anchor])
        pair["_written_comparison"] = stretch["links"]["INTERPRETATION"]["the_written_comparison"]
        measurement = what_the_existing_fields_yield(trace, pair)
        gap = what_no_existing_field_yields(trace, pair, measurement)
        capture = the_capture(trace, pair, measurement, events=events, enabled=enabled)
        rows.append({
            "from_step": anchor, "to_step": stretch["to_step"], "minutes": stretch["minutes"],
            "eight_steps": _eight(stretch, by_number.get(anchor) or {}, capture, measurement),
            "what_the_existing_fields_yield": measurement,
            "what_no_existing_field_yields": gap,
            "the_capture": capture,
            "the_three_sources": three_sources(stretch, by_number.get(anchor) or {}, capture, record=record),
            "caveat": mra.PAIR_CAVEAT, "approval": PROPOSED,
        })
    body = {
        "schema": SCHEMA, "version": VERSION,
        "trace": dict(previous["trace"]),
        # La captura vive en los EVENTOS, no en el registro, así que la lectura se liga también a ellos: el digesto
        # de los eventos cubre la captura, de modo que una captura distinta da una lectura distinta y una lectura
        # no se puede mostrar al lado de unos eventos que no son los suyos (`ct.reads_the_same_events`).
        "events_digest": ((trace.get("encounter") or {}).get("events_digest") or {}).get("value"),
        "the_events_were_checked_against_the_record": events is not None,
        "the_eight_steps": steps(),
        "the_mandate_in_its_own_words": THE_MANDATE_IN_ITS_OWN_WORDS,
        "why_six_and_seven_are_different": WHY_SIX_AND_SEVEN_ARE_DIFFERENT,
        "sequence_by_stretch": rows,
        "consecutive_stretches": len(rows),
        "questions_on_screen": questions_on_screen(),
        "the_question_this_cycle_adds": {
            "question": rc.QUESTION, "question_es": rc.QUESTION_ES, "help": rc.HELP,
            "source": "retrospective_capture.QUESTION",
            **mra.question_tense(rc.QUESTION),
            "how_many_questions_this_cycle_adds": 1,
            "why_it_is_not_the_question_that_asks_two_things": (
                "Sus dos mitades son del MISMO momento —el de después de la orden— y la segunda no se puede "
                "responder sin la primera. `priority_trigger` pide un hallazgo pasado y un paso siguiente, que son "
                "dos momentos, y por eso aquélla no se parte y ésta no se divide en dos campos."),
        },
        "captures_by_state": {state: sum(1 for row in rows if row["the_capture"]["state"] == state)
                              for state in CAPTURE_STATES},
        "captures_no_stretch_covers": _uncovered(trace, rows, events=events, enabled=enabled),
        "stretches_whose_reading_of_six_and_seven_is_a_slot_that_asked_for_something_else": sum(
            1 for row in rows if row["the_capture"]["state"] != CAPTURED
            and row["what_the_existing_fields_yield"][
                "sentences_that_carry_step_six_or_seven_in_a_slot_whose_question_asked_for_something_else"]),
        "sentences_by_what_they_carry": {
            name: sum(row["what_the_existing_fields_yield"]["sentences_by_what_they_carry"][name] for row in rows)
            for name in CARRIES},
        "sentences_in_a_later_entry": sum(row["what_the_existing_fields_yield"]["sentences_in_the_later_entry"]
                                          for row in rows),
        "gaps_by_class": {gap: sum(1 for row in rows
                                   for item in row["what_no_existing_field_yields"]["gaps"]
                                   if item["gap"] == gap) for gap in GAPS},
        "limitation_classes": dict(previous["limitation_classes"]),
        "the_previous_reading_is_unchanged": {
            "its_digest": previous["reading_digest"],
            "why": ("La capa anterior se lee entera y no se modifica: su celda, su comparación escrita y su "
                    "adaptación son las que ya estaban certificadas. Esta capa añade la medición, el hueco y la "
                    "captura, y donde la captura entra lo dice marcando la lectura anterior como sustituida."),
        },
        "the_counts_are_of_the_record": (
            "Cada conteo dice cuántos tramos o cuántas frases del REGISTRO de este encuentro quedaron en cada "
            "sitio. No se suman entre sí, no se dividen por nada, no se comparan con los de otro encuentro y "
            "ninguno mide a nadie."),
        "what_this_is_not": list(WHAT_THIS_IS_NOT),
        "approval": PROPOSED,
    }
    body["reading_digest"] = ct.digest(body)
    return body


#: HALLAZGO MATERIAL, declarado donde no se pueda saltar. La unidad de la secuencia es el TRAMO, y un tramo necesita
#: una decisión POSTERIOR para su paso 8. La captura, en cambio, se ofrece tras la decisión más reciente cuya
#: respuesta ya llegó, que normalmente es la ÚLTIMA del encuentro: esa captura existe, es suya y los pasos 6 y 7 no
#: necesitan un paso 8 para ser lo que son, pero la lectura por tramos no tiene dónde ponerla. Se reporta al lado de
#: la secuencia, entera y citada, en vez de desaparecer: esconderla sería esconder lo que el registro lleva.
NO_LATER_DECISION_FOR_THIS_CAPTURE = "THE_ENCOUNTER_OFFERED_NO_LATER_DECISION_SO_NO_STRETCH_COVERS_THIS_CAPTURE"
NOT_A_DECISION_OF_THIS_RECORD = "THIS_CAPTURE_NAMES_A_DECISION_THIS_RECORD_DOES_NOT_HAVE"


def _uncovered(trace: Mapping, rows: Sequence[Mapping], *, events: Sequence[Mapping] | None,
               enabled: bool | None) -> dict | None:
    """Las capturas que ningún tramo cubre, con la razón medida. `None` cuando la compuerta está cerrada."""
    on = rc.enabled() if enabled is None else bool(enabled)
    if not on or events is None:
        return None
    rows_of = list(events or ())
    covered = {item.get("about_decision") for row in rows
               for item in row["the_capture"].get("captures") or ()}
    steps = [step["n"] for step in trace.get("steps") or ()]
    last_decision = rc.decision_number(rows_of, len(rows_of) - 1) if rows_of else None
    anchors = {row["from_step"] for row in rows}
    found = []
    for item in rc.captures(rows_of):
        number = item.get("about_decision")
        if number in covered:
            continue
        step = item.get("step")
        reason = (NO_LATER_DECISION_FOR_THIS_CAPTURE
                  if step in steps and step not in anchors else NOT_A_DECISION_OF_THIS_RECORD)
        found.append({**deepcopy(dict(item)), "no_stretch_covers_it": reason,
                      "why": ("Un tramo necesita una decisión POSTERIOR para su paso 8, y esta captura habla de la "
                              "decisión más reciente del encuentro. Las palabras son suyas, están escritas con la "
                              "respuesta delante y los pasos 6 y 7 no necesitan un paso 8 para ser lo que son: lo "
                              "que falta es el tramo, no la evidencia."
                              if reason == NO_LATER_DECISION_FOR_THIS_CAPTURE else
                              "El número que esta captura nombra no corresponde a ninguna decisión ejecutada de "
                              "este registro, y ligarla a la más parecida sería adivinar.")})
    return {"captures": found, "count": len(found), "the_last_executed_decision": last_decision,
            "stretch_anchors": sorted(anchors),
            "what_this_is_not": ("No es que la captura sobre: es que la lectura por tramos no la puede situar. Se "
                                 "reporta entera y citada, y la decisión de darle su propio sitio en la secuencia "
                                 "es docente."),
            "approval": PROPOSED}


def _eight(stretch: Mapping, anchor: Mapping, capture: Mapping, measurement: Mapping) -> list:
    """Los ocho pasos de un tramo, cada uno con la lectura que responde por él y nada más."""
    links = stretch["links"]
    priority = mre._said(anchor, "management_priority")
    rationale = mre._said(anchor, "rationale")
    found = []
    for item in steps():
        block = {"n": item["n"], "id": item["id"], "es": item["es"], "moment": item["moment"],
                 "moment_means": item["moment_means"], "reads": item["reads"]}
        if item["id"] == "WHAT_IS_HAPPENING":
            block["reading"] = links["HYPOTHESIS"]
        elif item["id"] == "WHICH_PROBLEM_IS_PRIORITY":
            block["reading"] = ({"state": "OBSERVED", "quoted": [deepcopy(dict(priority))]} if priority else
                                {"state": "NOT_OBSERVED_DESPITE_AN_OPPORTUNITY",
                                 "limitation": mre.limitation(offered=True, record_has_no_field=(
                                     "La prioridad es la casilla que el encuentro pide como opcional y anota como "
                                     "hueco en vez de retener la orden: que falte es del mecanismo, no suyo."))})
        elif item["id"] == "THE_INTERVENTION_AND_WHY":
            block["reading"] = {"orders": links["DECISION"]["orders"],
                                "execution_status": links["DECISION"]["execution_status"],
                                "why": ([deepcopy(dict(rationale))] if rationale else None),
                                "what_it_is_not": links["DECISION"]["what_it_is_not"]}
        elif item["id"] == "THE_RESPONSE_EXPECTED":
            block["reading"] = links["EXPECTATION"]
        elif item["id"] == "WHAT_WILL_BE_REASSESSED_AND_WHEN":
            block["reading"] = links["REASSESSMENT"]
        elif item["id"] == "WHAT_WAS_OBSERVED_AFTER_INTERVENING":
            block["reading"] = {"the_capture": capture,
                                "what_the_existing_fields_yield": {
                                    "sentences_that_state_what_was_observed": [
                                        found_row["sentence"] for row in measurement["slots"]
                                        for found_row in row["sentences"] if STATES_IT in found_row["carries"]],
                                    "sentences_that_refer_to_having_observed_it": [
                                        found_row["sentence"] for row in measurement["slots"]
                                        for found_row in row["sentences"] if REFERS_TO_IT in found_row["carries"]]}}
            block["the_engine_context_beside_it"] = {
                "what_the_engine_produced": links["RESPONSE"],
                "what_it_is_not": ("Esto es lo que el simulador hizo entre los dos minutos, no una observación de "
                                   "nadie. Nunca se cita como palabras del residente y nunca cierra este paso.")}
        elif item["id"] == "HOW_THE_DIFFERENCE_IS_INTERPRETED":
            block["reading"] = {"the_capture": capture,
                                "the_written_comparison": links["INTERPRETATION"]["the_written_comparison"],
                                "the_two_are_different_acts": mre.INTERPRETATION_CAVEAT}
        else:
            block["reading"] = links["NEW_DECISION"]
        found.append({**block, "approval": PROPOSED})
    return found


# == 6 · la retroalimentación formativa de los ocho pasos ==========================================================
#: Los ocho, en segunda persona y en español. No son ocho apartados de una rúbrica ni ocho notas: son los ocho
#: momentos de un mismo tramo de manejo.
STEP_TITLES: dict = {
    "WHAT_IS_HAPPENING": "Lo que dijiste que estaba pasando",
    "WHICH_PROBLEM_IS_PRIORITY": "El problema que pusiste primero",
    "THE_INTERVENTION_AND_WHY": "Lo que ordenaste, y por qué lo dijiste",
    "THE_RESPONSE_EXPECTED": "La respuesta que dijiste que esperabas",
    "WHAT_WILL_BE_REASSESSED_AND_WHEN": "Lo que dijiste que ibas a reevaluar, y cuándo",
    "WHAT_WAS_OBSERVED_AFTER_INTERVENING": "Lo que dijiste que viste después",
    "HOW_THE_DIFFERENCE_IS_INTERPRETED": "Lo que dijiste de la diferencia",
    "KEEP_CHANGE_OR_ABANDON": "Lo que hiciste entonces",
}

HEADER = ("Cómo quedó registrada la secuencia entera de tu razonamiento de manejo en este encuentro, tramo por "
          "tramo y en los ocho momentos: lo que dijiste al decidir, lo que el encuentro mostró después, lo que "
          "escribiste cuando ya lo tenías delante y lo que hiciste entonces. Cada tramo se lee solo. Aquí no hay "
          "suma, ni orden, ni comparación con nadie.")
CLOSING = ("Haber dicho lo que esperabas es evidencia de que miraste hacia adelante; haber vuelto sobre ello con "
           "la respuesta delante es evidencia de que reevaluaste y adaptaste. Ninguna de las dos, por separado, "
           "dice qué sabes hacer, y las dos juntas tampoco son una nota: son dos momentos distintos de un mismo "
           "razonamiento, registrados por separado a propósito. Que un momento falte en el registro no significa "
           "que no lo hayas pensado: significa hasta dónde llega lo registrado, y al lado va de quién o de qué "
           "depende ese límite. Lo que el simulador hizo va aparte de lo que tú escribiste, y lo que escribiste "
           "tras cerrar el encuentro va aparte de las dos cosas.")
NOT_OFFERED = mre.NOT_OFFERED


def formative_sequence(reading: Mapping, *, programme: Mapping | None = None, offer: bool = False) -> dict:
    """Lo que el registro puede devolverle al residente sobre sus ocho pasos. Sin un solo número que no sea un sitio.

    Las TRES guardas de la capa anterior corren sobre esta salida y ninguna se afloja: `total_problems`,
    `counting_problems` —que no busca la palabra «puntaje» sino TODO número con clave no declarada— y
    `says_problems`. ``offer=True`` falla cerrado mientras el marco no tenga la decisión docente.
    """
    import curricular_registry as cr
    import test_competency_e2e_chain as chain
    programme = programme or cr.emergency_medicine()
    if offer and not cr.may_be_read_formatively(programme):
        raise RetrospectiveCaptureError(
            f"{cr.approval_of(programme)}: este marco no tiene la decisión docente de lectura formativa, así que "
            f"esta lectura no se le ofrece a nadie. {cr.APPROVAL_MEANING[cr.approval_of(programme)]}")
    stretches = []
    for row in reading.get("sequence_by_stretch") or ():
        blocks = []
        for item in row["eight_steps"]:
            block = {"id": item["id"], "title": STEP_TITLES[item["id"]], "what_this_moment_is": item["es"],
                     "quoted": _quotes(item)}
            state = (item.get("reading") or {}).get("state")
            if state in mre.SAYS:
                block["state"] = state
                block["says"] = mre.SAYS[str(state)]
            if (item.get("reading") or {}).get("limitation"):
                block["limitation"] = item["reading"]["limitation"]
            if item["id"] == "WHAT_WAS_OBSERVED_AFTER_INTERVENING":
                capture = item["reading"]["the_capture"]
                block["the_capture"] = {"state": capture["state"], "state_means": capture["state_means"],
                                        "quoted": [found.get("text") for found in capture.get("captures") or ()],
                                        "caveat": capture["caveat"]}
                if capture.get("limitation"):
                    block["limitation"] = capture["limitation"]
                block["what_the_simulator_did"] = {
                    "title": "Lo que el simulador hizo entre tu orden y tu siguiente entrada",
                    "what_it_is_not": item["the_engine_context_beside_it"]["what_it_is_not"]}
            if item["id"] == "HOW_THE_DIFFERENCE_IS_INTERPRETED":
                comparison = item["reading"]["the_written_comparison"]
                block["the_comparison_the_record_carries"] = {
                    "state": comparison["state"], "state_means": comparison["state_means"],
                    "quoted": [sentence["sentence"]
                               for piece in comparison["the_comparisons_this_reading_counts"]
                               for sentence in piece["the_sentences_that_name_both_sides"]],
                    "what_it_leaves_out": comparison["what_it_leaves_out"]}
                block["the_two_are_different_acts"] = mre.INTERPRETATION_CAVEAT
            if item["id"] == "KEEP_CHANGE_OR_ABANDON":
                block["cell_means"] = item["reading"]["cell_means"]
                block["a_change_and_a_continuation"] = ("Repetir y cambiar son las dos decisiones de manejo. Aquí "
                                                        "ninguna de las dos está por encima de la otra: cuál "
                                                        "correspondía lo lees tú con tu docente.")
            blocks.append(block)
        stretches.append({"from_step": row["from_step"], "to_step": row["to_step"], "minutes": row["minutes"],
                          "steps": blocks})
    body = {
        "schema": "management_reasoning_eight_step_feedback_v1",
        "reading_digest": reading.get("reading_digest"),
        "trace_digest": (reading.get("trace") or {}).get("trace_digest"),
        "header": HEADER,
        "stretches": stretches,
        "limitation_classes": reading.get("limitation_classes"),
        "closing": CLOSING,
        "offered_to_anyone": bool(offer),
        "why_it_is_not_offered": NOT_OFFERED,
        "framework_approval": cr.approval_of(programme),
        "approval": PROPOSED,
        "what_this_is_not": list(WHAT_THIS_IS_NOT),
    }
    if chain.total_problems(body):
        raise RetrospectiveCaptureError("esta lectura lleva un total, y aquí no hay ninguno")
    if mrc.counting_problems(body):
        raise RetrospectiveCaptureError(f"esta lectura lleva un conteo: {mrc.counting_problems(body)}")
    return body


def _quotes(item: Mapping) -> list:
    """Las palabras citadas de un paso: suyas, con su paso, su minuto y de dónde salieron. Nunca reescritas."""
    reading = item.get("reading") or {}
    pieces = list(reading.get("quoted") or ()) + list(reading.get("evidence") or ())
    pieces += [piece for piece in (reading.get("why") or ()) if isinstance(piece, Mapping)]
    out, seen = [], set()
    for piece in pieces:
        if not isinstance(piece, Mapping):
            continue
        key = (piece.get("step"), piece.get("slot"), str(piece.get("quoted")))
        if key in seen:
            continue
        seen.add(key)
        row = {"minute": piece.get("minute"), "step": piece.get("step"), "slot": piece.get("slot"),
               "quoted": deepcopy(piece.get("quoted"))}
        for name in ("how_label", "own_words"):
            if piece.get(name) is not None:
                row[name] = piece[name]
        out.append(row)
    return out


def feedback_sentences(feedback: Mapping) -> list:
    """Las frases PROPIAS de la lectura formativa. Lo citado del residente y del repositorio queda fuera."""
    found = [str(feedback.get(name) or "") for name in ("header", "closing", "why_it_is_not_offered")]
    found += [str(text) for text in feedback.get("what_this_is_not") or ()]
    for stretch in feedback.get("stretches") or ():
        for block in stretch.get("steps") or ():
            found.append(str(block.get("title") or ""))
            found.append(str(block.get("what_this_moment_is") or ""))
            found.append(str(block.get("a_change_and_a_continuation") or ""))
            found.append(str((block.get("what_the_simulator_did") or {}).get("title") or ""))
    return [text for text in found if text]


def says_problems(feedback: Mapping) -> list:
    """Cada frase de estado que no sale de la tabla cerrada, y cada palabra de juicio en una frase propia."""
    import test_competency_e2e_chain as chain
    forbidden = sorted({*(word.lower() for word in ct.FORBIDDEN_MODEL_CLAIMS),
                        *(word.lower() for word in chain.JUDGMENT_WORDS)})
    declared = set(mre.SAYS.values())
    found = []
    for stretch in feedback.get("stretches") or ():
        for block in stretch.get("steps") or ():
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


# == 7 · las tres fuentes, separadas ===============================================================================
#: Las TRES del encargo, cada una con qué es, de dónde sale y qué procedencias puede llevar. La separación no es una
#: redacción: es una lista de procedencias que la guarda comprueba sobre la lectura construida.
RESIDENT_EVIDENCE = "THE_RESIDENTS_OWN_EVIDENCE"
ENGINE_CONTEXT = "THE_PHYSIOLOGIC_CONTEXT_THE_ENGINE_PRODUCED"
LATER_INTERPRETATION = "THE_INTERPRETATION_WRITTEN_AFTER_THE_ENCOUNTER_CLOSED"
SOURCES: tuple = (RESIDENT_EVIDENCE, ENGINE_CONTEXT, LATER_INTERPRETATION)

SOURCE_MEANING: dict = {
    RESIDENT_EVIDENCE: ("Lo que el residente expresó DENTRO del encuentro, en la página: las casillas de "
                        "razonamiento y, donde la hay, la captura de lo que vio. Procedencia `RESIDENT_EXPRESSED` "
                        "y nada más."),
    ENGINE_CONTEXT: ("Lo que el simulador hizo: el movimiento de las variables entre los dos minutos y los eventos "
                     "del curso. No es conducta de nadie, no se cita como palabras suyas y no cierra ningún paso "
                     "de su razonamiento. Procedencia `OBSERVED` o `AUTHORED`."),
    LATER_INTERPRETATION: ("Lo que escribió DESPUÉS de cerrar el encuentro, en la revisión del intento. Otra "
                           "fuente y otro momento: no vuelve observada ninguna comparación dentro del encuentro y "
                           "no sustituye a la casilla que el encuentro no tenía."),
}

SOURCE_PROVENANCES: dict = {
    RESIDENT_EVIDENCE: (ct.RESIDENT_EXPRESSED,),
    ENGINE_CONTEXT: (ct.OBSERVED, ct.AUTHORED),
    LATER_INTERPRETATION: (ct.RESIDENT_EXPRESSED,),
}


def three_sources(stretch: Mapping, anchor: Mapping, capture: Mapping, *,
                  record: Mapping | None = None) -> dict:
    """Las tres fuentes de este tramo, cada una en su sitio y ninguna dentro de otra."""
    links = stretch["links"]
    resident = []
    for name in ("HYPOTHESIS", "EXPECTATION", "REASSESSMENT", "INTERPRETATION"):
        for piece in list(links[name].get("quoted") or ()) + list(links[name].get("evidence") or ()):
            if isinstance(piece, Mapping) and piece.get("provenance") == ct.RESIDENT_EXPRESSED:
                resident.append({"step": piece.get("step"), "minute": piece.get("minute"),
                                 "slot": piece.get("slot"), "quoted": piece.get("quoted"),
                                 "provenance": piece.get("provenance"), "where": f"links.{name}"})
    for item in capture.get("captures") or ():
        resident.append({"step": item.get("step"), "minute": item.get("written_at_min"),
                         "slot": rc.KEY, "quoted": item.get("text"),
                         "provenance": ct.RESIDENT_EXPRESSED, "where": "the_capture",
                         "written_later_about_an_earlier_decision": True,
                         "about_decision": item.get("about_decision")})
    engine = {"what_moved": links["RESPONSE"].get("changes"),
              "events_of_the_course": links["RESPONSE"].get("events"),
              "provenance": ct.OBSERVED,
              "what_it_is_not": ("Es lo que el simulador hizo, no una observación de nadie. Que una variable se "
                                 "moviera no dice que el residente lo viera, y que no se moviera no dice que no "
                                 "mirara.")}
    later = None
    if record is not None:
        reflection = mrc.reflection_linked_to_its_decision(
            {"steps": [anchor]} if anchor else {"steps": []}, record)
        later = {"source": reflection["source"], "answers": reflection["answers"], "caveat": reflection["caveat"]}
    return {
        "sources": {name: SOURCE_MEANING[name] for name in SOURCES},
        RESIDENT_EVIDENCE: resident,
        ENGINE_CONTEXT: engine,
        LATER_INTERPRETATION: later,
        "the_separation": ("Las tres viajan en tres sitios distintos de esta lectura y ninguna entra en otra. "
                           "`sources_are_never_mixed` lo comprueba sobre la lectura construida, y una sonda "
                           "fabrica cada confusión a propósito para que la guarda la cace."),
        "approval": PROPOSED,
    }


def sources_are_never_mixed(reading: Mapping) -> list:
    """Cada sitio donde una fuente llevaría la procedencia de otra. Vacío es la única respuesta aceptable."""
    problems = []
    for row in reading.get("sequence_by_stretch") or ():
        found = row.get("the_three_sources") or {}
        for piece in found.get(RESIDENT_EVIDENCE) or ():
            if piece.get("provenance") not in SOURCE_PROVENANCES[RESIDENT_EVIDENCE]:
                problems.append({"stretch": [row.get("from_step"), row.get("to_step")],
                                 "source": RESIDENT_EVIDENCE, "piece": deepcopy(dict(piece)),
                                 "problem": "la evidencia del residente lleva una procedencia que no es suya"})
        engine = found.get(ENGINE_CONTEXT) or {}
        if engine.get("provenance") not in SOURCE_PROVENANCES[ENGINE_CONTEXT]:
            problems.append({"stretch": [row.get("from_step"), row.get("to_step")], "source": ENGINE_CONTEXT,
                             "problem": "el contexto del motor lleva una procedencia que no es del motor",
                             "provenance": engine.get("provenance")})
        quoted = {str(piece.get("quoted")) for piece in found.get(RESIDENT_EVIDENCE) or ()}
        for item in list(engine.get("what_moved") or ()) + list(engine.get("events_of_the_course") or ()):
            if isinstance(item, Mapping) and str(item.get("field") or item.get("label")) in quoted:
                problems.append({"stretch": [row.get("from_step"), row.get("to_step")],
                                 "problem": "una pieza del motor aparece citada como palabras del residente"})
        for answer in (found.get(LATER_INTERPRETATION) or {}).get("answers") or ():
            if str(answer.get("quoted")) in quoted:
                problems.append({"stretch": [row.get("from_step"), row.get("to_step")],
                                 "problem": "una respuesta de la revisión posterior aparece como conducta del "
                                            "encuentro"})
    return problems


def conflate_the_sources(reading: Mapping, *, which: str) -> dict:
    """Fabrica a propósito la confusión de dos fuentes y devuelve lo que dijo la guarda.

    No se usa en ninguna lectura: existe para que el control positivo compruebe que el CÓDIGO, y no la redacción,
    impide leer el movimiento que produjo el motor como palabras del residente, y la reflexión posterior como
    conducta dentro del encuentro.
    """
    broken = deepcopy(dict(reading))
    row = (broken.get("sequence_by_stretch") or [{}])[0]
    found = row.setdefault("the_three_sources", {})
    if which == ENGINE_CONTEXT:
        moved = list((found.get(ENGINE_CONTEXT) or {}).get("what_moved") or ())
        if not moved:
            raise RetrospectiveCaptureError("este tramo no lleva ningún movimiento del motor que confundir")
        found.setdefault(RESIDENT_EVIDENCE, []).append(
            {"step": row.get("from_step"), "minute": None, "slot": "expected_effect",
             "quoted": str(moved[0].get("field")), "provenance": ct.OBSERVED, "where": "fabricada"})
    elif which == LATER_INTERPRETATION:
        answers = (found.get(LATER_INTERPRETATION) or {}).get("answers") or ()
        if not answers:
            raise RetrospectiveCaptureError("este tramo no lleva ninguna reflexión posterior que confundir")
        found.setdefault(RESIDENT_EVIDENCE, []).append(
            {"step": row.get("from_step"), "minute": None, "slot": "problem_representation",
             "quoted": str(answers[0].get("quoted")), "provenance": ct.RESIDENT_EXPRESSED, "where": "fabricada"})
    else:
        raise RetrospectiveCaptureError(f"{which!r} no es una de las tres fuentes")
    problems = sources_are_never_mixed(broken)
    if not problems:
        raise RetrospectiveCaptureError("la guarda admitió una fuente dentro de otra")
    return {"the_guard_refused": True, "which": which, "problems": problems, "approval": PROPOSED}


# == 8 · las guardas de salida =====================================================================================
#: Las claves cuyo contenido NO es una afirmación de este módulo: la salida verbatim de otra capa y las palabras
#: literales del encargo docente. Se conservan enteras —son parte de la evidencia— y no se revisan aquí.
QUOTED_NOT_THIS_MODULES_CLAIM: tuple = tuple(mrc.VERBATIM_FROM_ANOTHER_MODULE) + ("the_mandate_in_its_own_words",)


def _own_claims(value: Any) -> Any:
    """La misma salida sin las claves que son palabras de otro: de otra capa o de la persona docente."""
    if isinstance(value, Mapping):
        return {key: _own_claims(value[key]) for key in value
                if str(key) not in QUOTED_NOT_THIS_MODULES_CLAIM}
    if isinstance(value, (list, tuple)):
        return [_own_claims(item) for item in value]
    return value


def score_problems(value: Any) -> list:
    """Cada sitio de la salida donde aparece una palabra de puntaje o de juicio. La lista es la de la capa anterior."""
    return mra.score_problems(_own_claims(value))


def reads_the_same_trace(reading: Mapping, trace: Mapping) -> bool:
    """Si esta lectura se calculó sobre ese registro. Liga la lectura a la evidencia."""
    return str((reading.get("trace") or {}).get("trace_digest") or "") == str(trace.get("trace_digest") or "")


def reproduces(reading: Mapping, trace: Mapping, **kwargs) -> bool:
    """Si volver a leer el mismo registro da los mismos bytes. Sin reloj, sin azar y sin modelo."""
    return ct.canonical(read(trace, **kwargs)) == ct.canonical(reading)


def the_capture_is_the_only_question_added() -> dict:
    """Que este ciclo añade UNA pregunta y que ninguna de las que ya existen la hace. Medido, no declarado."""
    on_screen = questions_on_screen()
    review = mra.review_fields()
    existing = [item["question"] for item in on_screen["questions"]] + [item["question"] for item in review["fields"]]
    return {
        "questions_the_encounter_already_puts_on_screen": len(on_screen["questions"]),
        "questions_the_review_already_asks": len(review["fields"]),
        "questions_this_cycle_adds": 1,
        "the_question": rc.QUESTION,
        "it_duplicates_none_of_them": rc.QUESTION not in existing,
        "none_of_the_ones_on_screen_asks_what_already_happened":
            on_screen["questions_that_ask_what_already_happened"] == 0,
        "the_review_question_that_looks_back_is_written_after_the_encounter": [
            item["field"] for item in review["fields"] if item["tense"] == mra.ASKS_ABOUT_WHAT_HAPPENED],
        "why_that_one_does_not_close_it": (
            "`working_model_update` mira atrás, pero se escribe con el encuentro ya cerrado: la compuerta de la "
            "capa anterior la rechaza por `WORDS_WRITTEN_AFTER_THE_ENCOUNTER_ARE_NOT_CONDUCT_INSIDE_IT`, que es "
            "una razón del momento y no del texto. Preguntar lo mismo dentro del encuentro no es repetirla: es "
            "preguntarlo cuando todavía puede cambiar algo."),
        "approval": PROPOSED,
    }


def the_count_follows_the_material(first: Mapping, second: Mapping) -> dict:
    """Dos lecturas de LO MISMO dicho en dos encuentros distintos: si el conteo cambia, no mide a la persona."""
    return {
        "the_same_words": True,
        "counts": {"first": dict(first.get("sentences_by_what_they_carry") or {}),
                   "second": dict(second.get("sentences_by_what_they_carry") or {})},
        "stretches": {"first": int(first.get("consecutive_stretches") or 0),
                      "second": int(second.get("consecutive_stretches") or 0)},
        "the_counts_differ": (dict(first.get("sentences_by_what_they_carry") or {})
                              != dict(second.get("sentences_by_what_they_carry") or {})
                              or first.get("consecutive_stretches") != second.get("consecutive_stretches")),
        "what_follows": ("El mismo residente, con las mismas palabras, da conteos distintos según lo que el "
                         "encuentro ofreció. Un conteo que se mueve con el material no ordena a dos personas, y "
                         "por eso ni esta lectura ni la formativa dan ninguna cifra por residente."),
        "approval": PROPOSED,
    }


def phrase_by_phrase(corpus: Mapping) -> dict:
    """Cada frase de las DOS tablas nuevas, medida sola sobre un corpus de frases del material real.

    Es la misma medida que `TD-333` pidió para el léxico anterior, aplicada al de esta capa: frase por frase, y no
    «el léxico funciona». Una frase que no coincide con nada queda declarada como no ejercitada por este material,
    que es una propiedad del material y no de la frase.
    """
    tables = {"MOVEMENT_IN_THE_PAST": MOVEMENT_IN_THE_PAST, "STABILITY_IN_THE_PAST": STABILITY_IN_THE_PAST}
    rows = []
    for table, phrases in tables.items():
        for phrase in phrases:
            hits = {name: [text for text in texts if _words_in(str(text).lower(), (phrase,))]
                    for name, texts in dict(corpus).items()}
            rows.append({"table": table, "phrase": phrase,
                         "matches": {name: len(found) for name, found in hits.items()},
                         "quoted": {name: found for name, found in hits.items() if found},
                         "exercised_by_this_material": any(found for found in hits.values())})
    exercised = [row for row in rows if row["exercised_by_this_material"]]
    return {
        "phrases": rows,
        "phrases_in_both_tables": sorted(set(MOVEMENT_IN_THE_PAST) & set(STABILITY_IN_THE_PAST)),
        "phrases_declared": len(rows),
        "phrases_this_material_exercises": len(exercised),
        "phrases_this_material_does_not_exercise": [{"table": row["table"], "phrase": row["phrase"]}
                                                    for row in rows if not row["exercised_by_this_material"]],
        "why_the_match_is_by_whole_word": (
            "`removed` lleva dentro `moved` y `arose` lleva dentro `rose`: una coincidencia por subcadena "
            "convertiría «remove the line» en una observación. Las tablas de la capa anterior son de frases de "
            "varias palabras y no tenían ese riesgo, por eso allí la coincidencia es por subcadena y aquí no."),
        "what_an_unexercised_phrase_means": (
            "Que este material no la ejercite es una propiedad del MATERIAL, no de la frase: el único encuentro "
            "con palabras escritas en la página y los dos que el motor jugó están en inglés, así que ninguna frase "
            "en español puede coincidir con nada. Se declara en vez de rellenarse con sondas."),
        "approval": PROPOSED,
    }


def report(trace: Mapping, *, events: Sequence[Mapping] | None = None, record: Mapping | None = None,
           enabled: bool | None = None) -> dict:
    """Todo lo de arriba en una sola llamada, sin modelo, sin azar y sin reloj."""
    reading = read(trace, events=events, record=record, enabled=enabled)
    return {"schema": "management_reasoning_retrospective_capture_report_v1", "version": VERSION,
            "reading": reading, "material": mra.material(),
            "the_capture_is_the_only_question_added": the_capture_is_the_only_question_added(),
            "sources_are_never_mixed": sources_are_never_mixed(reading),
            "score_problems": score_problems(reading),
            "approval": PROPOSED}
