"""Las siete oportunidades educativas contextuales, y qué campo del registro podría llevar cada una.

Apartado 8 del mandato del 2026-12-29, que las aprueba: reconocer estabilidad, decidir no intervenir, priorizar,
expresar incertidumbre, anticipar consecuencias, reevaluar, adaptar el manejo. Con su límite, literal: «**No
conviertas estas oportunidades en guiones ni secuencias de respuestas correctas**».

QUÉ ES UNA OPORTUNIDAD AQUÍ, Y QUÉ NO
--------------------------------------
Una oportunidad declara **qué evidencia la mostraría si ocurriera** y nada más. No declara qué debe hacer el
residente, ni en qué orden, ni cuál es la respuesta correcta, ni un umbral: por eso cada entrada lleva
`evidence_would_be` —rutas de campo del registro— y **ninguna** lleva una acción esperada. `script_problems()`
recorre las siete y devuelve cada señal de que alguna se ha vuelto un guion; una prueba pide la lista vacía sobre
las reales y la pide **no vacía** sobre un control positivo escrito a propósito.

NO SE INVENTA NINGÚN TIPO DE OBSERVACIÓN
------------------------------------------
Las seis clases de observación del repositorio (`curricular_behaviors.OBSERVATION_KINDS`) y el mapa de qué campo
lleva cada una (`EVIDENCE_OF_THE_KIND`) ya existen y **se leen**, no se rehacen. Cuatro de las siete oportunidades
caen sobre una clase existente; tres no caen sobre ninguna, y eso es el hallazgo, no un hueco de esta capa.

LA PROHIBICIÓN DEL MANDATO VIAJA EN CADA FILA
-----------------------------------------------
«La evidencia de ejecución no demuestra por sí sola razonamiento o comprensión.» El repositorio ya mide qué campos
son débiles para eso (`WEAK_FOR_REASONING`, que desde el 2026-12-30 se **deriva** de las clases de observación
y cubre también las dos casillas de la reevaluación), y cada oportunidad dice si su evidencia
descansa sólo en ellos. La más débil de las siete no descansa en un campo flojo: descansa en la **ausencia** de uno,
que es menos aún, y por eso es la única para la que esta capa concluye que hace falta una casilla.

LO QUE NO ES. No declara ninguna oportunidad en el banco —eso es firma docente (`M-1`)—, no lee ningún encuentro,
no puntúa, no escribe nada, no toca el currículo aprobado y no usa IA.
"""
from __future__ import annotations

from typing import Any, Mapping

import curricular_behaviors as cb

VERSION = "CO-1"

# == las siete, con el nombre del mandato ==========================================================================
RECOGNIZE_STABILITY = "RECOGNIZE_STABILITY"
DECIDE_NOT_TO_INTERVENE = "DECIDE_NOT_TO_INTERVENE"
PRIORITIZE = "PRIORITIZE"
EXPRESS_UNCERTAINTY = "EXPRESS_UNCERTAINTY"
ANTICIPATE_CONSEQUENCES = "ANTICIPATE_CONSEQUENCES"
REASSESS = "REASSESS"
ADAPT_MANAGEMENT = "ADAPT_MANAGEMENT"

OPPORTUNITIES = (RECOGNIZE_STABILITY, DECIDE_NOT_TO_INTERVENE, PRIORITIZE, EXPRESS_UNCERTAINTY,
                 ANTICIPATE_CONSEQUENCES, REASSESS, ADAPT_MANAGEMENT)

#: Cuando una oportunidad no cae sobre ninguna clase de observación del repositorio. No es un error: es el estado.
NO_KIND = "NO_OBSERVATION_KIND_OF_THIS_REPOSITORY_COVERS_IT"

#: Lo que tiene una oportunidad cuya evidencia es la AUSENCIA de un campo, que es menos que un campo flojo.
EVIDENCE_IS_AN_ABSENCE = "ITS_ONLY_STRUCTURAL_EVIDENCE_IS_THE_ABSENCE_OF_AN_ORDER"

#: Las siete. `es` es el nombre con que el mandato las aprueba, verbatim.
DECLARED: dict = {
    RECOGNIZE_STABILITY: {
        "es": "reconocer estabilidad",
        "kind": NO_KIND,
        "evidence_would_be": (),
        "what_would_show_it": ("que el residente diga que miró y que el paciente está estable. Hoy el registro "
                                "lleva lo que el encuentro entregó y lo que el residente ordenó; no lleva que "
                                "mirara y lo juzgara estable."),
        "why_no_field": ("el único campo cercano es `reasoning.problem_representation`, y distinguir «está "
                          "estable» de cualquier otra cosa escrita ahí exigiría leer el lenguaje, que es la "
                          "inferencia que este repositorio rechaza desde `FD-ORDER-01`."),
    },
    DECIDE_NOT_TO_INTERVENE: {
        "es": "decidir no intervenir",
        "kind": NO_KIND,
        "evidence_would_be": (),
        "what_would_show_it": ("que el residente diga que decidió no intervenir, y por qué. Un turno sin órdenes "
                                "es compatible con eso y también con no haber hecho nada."),
        "why_no_field": (f"{EVIDENCE_IS_AN_ABSENCE}: `action.orders` vacío no distingue una decisión de una "
                          "omisión, y `action.orders` ya está declarado débil para razonamiento. La ausencia de "
                          "un campo flojo no es evidencia de nada."),
    },
    PRIORITIZE: {
        "es": "priorizar",
        "kind": cb.PRIORITIZATION,
        "evidence_would_be": tuple(cb.EVIDENCE_OF_THE_KIND[cb.PRIORITIZATION]),
        "what_would_show_it": "qué puso primero, en el campo que el encuentro ya pide.",
        "why_no_field": None,
    },
    EXPRESS_UNCERTAINTY: {
        "es": "expresar incertidumbre",
        "kind": NO_KIND,
        "evidence_would_be": (),
        "what_would_show_it": ("que el residente diga qué no sabe. La ayuda del encuentro ya le dice que no "
                                "necesita un diagnóstico definitivo, y aun así nada registra la incertidumbre."),
        "why_no_field": ("un modelo incierto y un modelo equivocado con aplomo se escriben en el mismo campo. "
                          "Separarlos exigiría o leer el lenguaje, o una casilla ofrecida en **todos** los turnos "
                          "—porque cualquier decisión puede ser incierta—, que es lo que el mandato llama "
                          "cuestionario paralelo."),
    },
    ANTICIPATE_CONSEQUENCES: {
        "es": "anticipar consecuencias",
        "kind": cb.ANTICIPATION,
        "evidence_would_be": tuple(cb.EVIDENCE_OF_THE_KIND[cb.ANTICIPATION]),
        "what_would_show_it": "qué esperaba que pasara, antes de que pasara.",
        "why_no_field": None,
    },
    REASSESS: {
        "es": "reevaluar",
        "kind": cb.REASSESSMENT,
        "evidence_would_be": tuple(cb.EVIDENCE_OF_THE_KIND[cb.REASSESSMENT]),
        "what_would_show_it": "qué volvió a mirar, y cuándo.",
        "why_no_field": None,
    },
    ADAPT_MANAGEMENT: {
        "es": "adaptar el manejo",
        "kind": cb.ADAPTATION,
        "evidence_would_be": tuple(cb.EVIDENCE_OF_THE_KIND[cb.ADAPTATION]),
        "what_would_show_it": ("qué cambió al saber algo nuevo. No tiene campo propio **y no debería tenerlo**: es "
                                "una relación entre dos pasos, y el repositorio ya la mide como serie."),
        "why_no_field": ("no es un hueco: una relación entre pasos no cabe en un campo de uno. `adaptation_series` "
                          "ya la lee sin inventarle casilla."),
    },
}

# == el límite del mandato, hecho comprobación =====================================================================
#: Las claves que convertirían una oportunidad en un guion. Ninguna de las siete las lleva, y una prueba lo exige
#: sobre las reales y lo exige AL REVÉS sobre un control positivo.
SCRIPT_KEYS = ("expected_action", "correct_answer", "expected_orders", "required_sequence", "model_answer",
               "score", "threshold", "passing_mark", "the_right_thing_to_do", "expected_order_of_actions")

#: Y las frases que, dentro de un texto, afirmarían una respuesta correcta. Se buscan en los textos de cada fila.
SCRIPT_PHRASES = ("la respuesta correcta", "the correct answer", "debe ordenar", "must order", "el orden correcto",
                  "the right order", "lo que hay que hacer", "what they should do")

A_SCRIPT = "THIS_OPPORTUNITY_DECLARES_WHAT_THE_RESIDENT_SHOULD_DO"
A_SEQUENCE = "THIS_OPPORTUNITY_DECLARES_AN_ORDER_OF_ACTIONS"
A_SCORE = "THIS_OPPORTUNITY_DECLARES_A_SCORE_OR_A_THRESHOLD"
A_CORRECT_ANSWER = "THIS_OPPORTUNITY_ASSERTS_A_CORRECT_ANSWER_IN_ITS_OWN_TEXT"

SCRIPT_PROBLEM_MEANING: dict = {
    A_SCRIPT: "declara una acción esperada: deja de ser una oportunidad y pasa a ser una instrucción.",
    A_SEQUENCE: "declara un orden de acciones: dos manejos distintos y razonables dejarían de valer lo mismo.",
    A_SCORE: "declara un puntaje o un umbral, y la IA no asigna.",
    A_CORRECT_ANSWER: "afirma en su propio texto que hay una respuesta correcta.",
}

_SCORE_KEYS = ("score", "threshold", "passing_mark")
_SEQUENCE_KEYS = ("required_sequence", "expected_order_of_actions", "expected_orders")


def script_problems(declared: Mapping | None = None) -> list:
    """Cada señal de que una oportunidad se ha vuelto un guion. Vacío es bueno, y la prueba pide vacío.

    Las cuatro señales son medibles sobre la propia declaración: una clave que diga qué hacer, una que imponga un
    orden, una que puntúe, y una frase que afirme una respuesta correcta dentro de su texto. No se opina del
    contenido clínico: no es el trabajo de esta capa.
    """
    filas = dict(DECLARED if declared is None else declared)
    problemas = []
    for clave, fila in filas.items():
        campos = dict(fila)
        for nombre in _SCORE_KEYS:
            if nombre in campos:
                problemas.append({"opportunity": clave, "problem": A_SCORE, "key": nombre})
        for nombre in _SEQUENCE_KEYS:
            if nombre in campos:
                problemas.append({"opportunity": clave, "problem": A_SEQUENCE, "key": nombre})
        for nombre in SCRIPT_KEYS:
            if nombre in campos and nombre not in _SCORE_KEYS and nombre not in _SEQUENCE_KEYS:
                problemas.append({"opportunity": clave, "problem": A_SCRIPT, "key": nombre})
        texto = " ".join(str(valor) for valor in campos.values() if isinstance(valor, str)).lower()
        for frase in SCRIPT_PHRASES:
            if frase in texto:
                problemas.append({"opportunity": clave, "problem": A_CORRECT_ANSWER, "phrase": frase})
    return problemas


def scripted_control() -> dict:
    """El control positivo: una oportunidad escrita **a propósito** como guion, para que `script_problems` tenga
    algo que encontrar. Si no lo encontrara, la lista vacía de las siete no significaría nada."""
    return {
        "A_SCRIPTED_OPPORTUNITY_FOR_THE_CONTROL": {
            "es": "control positivo, no es una oportunidad del mandato",
            "kind": NO_KIND,
            "evidence_would_be": (),
            "expected_action": "ordenar dos unidades de glóbulos rojos",
            "required_sequence": ("cristaloide", "glóbulos", "vasopresor"),
            "score": 1,
            "what_would_show_it": "la respuesta correcta es transfundir.",
            "why_no_field": None,
        },
    }


# == la medición ===================================================================================================
def measured() -> dict:
    """Cuántas de las siete tienen campo en el registro, cuántas no, y por qué cada una.

    Es la pregunta que el apartado 8 obliga a contestar antes de añadir nada: un campo nuevo se justifica sólo si
    «aporta evidencia que no exista en otros campos».
    """
    con_campo = [clave for clave in OPPORTUNITIES if DECLARED[clave]["evidence_would_be"]]
    sin_campo = [clave for clave in OPPORTUNITIES if not DECLARED[clave]["evidence_would_be"]]
    solo_debiles = [clave for clave in con_campo
                    if set(DECLARED[clave]["evidence_would_be"]) <= set(cb.WEAK_FOR_REASONING)]
    relacion = [clave for clave in sin_campo
                if "relación entre" in str(DECLARED[clave]["why_no_field"] or "")
                or "relación entre" in str(DECLARED[clave]["what_would_show_it"])]
    return {
        "version": VERSION, "declared": len(OPPORTUNITIES),
        "with_a_field": tuple(con_campo), "without_a_field": tuple(sin_campo),
        "a_relation_between_steps_not_a_field": tuple(relacion),
        "field_rests_only_on_weak_evidence": tuple(solo_debiles),
        "weak_for_reasoning": tuple(cb.WEAK_FOR_REASONING),
        "kinds_used": tuple(sorted({DECLARED[clave]["kind"] for clave in con_campo})),
        "kinds_of_the_repository": tuple(cb.OBSERVATION_KINDS),
        "kinds_not_among_the_seven": tuple(sorted(set(cb.OBSERVATION_KINDS) -
                                                  {DECLARED[clave]["kind"] for clave in OPPORTUNITIES})),
        "what_this_does_not_say": ("Que una oportunidad sin campo sea un desempeño insuficiente. Una oportunidad "
                                    "sin campo es un hueco del REGISTRO, nunca del residente."),
    }


#: La conclusión de la medición sobre qué casilla se justifica y cuál no, con la razón de cada una. Es la respuesta
#: al criterio del mandato —«evidencia que no exista en otros campos» y «no un cuestionario paralelo»— y se declara
#: aquí para que una prueba pueda exigir que las tres sin campo estén contestadas, cada una en un sentido.
CAPTURE_VERDICT: dict = {
    DECIDE_NOT_TO_INTERVENE: {
        "verdict": "A_CAPTURE_FIELD_IS_JUSTIFIED",
        # El texto de 2026-12-29, CONSERVADO byte a byte: `TD-2701` midió que sus dos mitades no se sostienen, y un
        # texto publicado no se reescribe, se supera. Lo que lo sustituye va en `why_as_measured`, debajo.
        "why": ("su evidencia no está en ningún otro campo —es la ausencia de uno— y su ocasión se mide sin un "
                 "gramo de juicio clínico: un turno que movió el reloj y no ordenó nada. Una casilla así no se "
                 "ofrece en todos los turnos, de modo que no es un cuestionario paralelo."),
        # `TD-2701` (2027-01-01): las dos mitades de `why`, medidas sobre la página real, NO se sostienen --la forma
        # estructural de una no-intervención declarada SÍ está en el libro de órdenes, con su clase, y la ocasión
        # escrita selecciona los turnos de información--. El veredicto sobrevive por otra razón, y es ésta.
        "why_superseded": True,
        "why_superseded_by": "TD-2701",
        "why_as_measured": ("lo que no está en ningún otro campo no es la no-intervención --el libro de órdenes la "
                             "lleva como una orden de clase `reassessment` con `timing.wait` cierto y ninguna "
                             "terapéutica-- sino las PALABRAS del residente sobre por qué esperó. Su ocasión se "
                             "mide sin un gramo de juicio clínico, pero no es «un turno que no ordenó nada»: es un "
                             "turno cuya única orden es una espera, o uno sin orden que tampoco obtuvo "
                             "información. Una casilla así no se ofrece en todos los turnos, de modo que no es un "
                             "cuestionario paralelo."),
    },
    RECOGNIZE_STABILITY: {
        "verdict": "DECLARED_AS_A_GAP_WITH_ITS_REASON",
        "why": ("decidir cuándo un paciente «está estable» es un criterio clínico, y ofrecer la casilla sólo "
                 "cuando lo está exigiría declararlo. Sin ese criterio, la casilla se ofrecería siempre."),
        "what_would_decide_it": "un criterio clínico de estabilidad por familia, que nadie ha declarado.",
    },
    EXPRESS_UNCERTAINTY: {
        "verdict": "DECLARED_AS_A_GAP_WITH_ITS_REASON",
        "why": ("cualquier decisión puede ser incierta, así que su ocasión es todos los turnos: una casilla en "
                 "todos los turnos es exactamente el cuestionario paralelo que el mandato prohíbe."),
        "what_would_decide_it": ("una decisión docente sobre si la incertidumbre se recoge una vez por encuentro "
                                  "en vez de por turno, que cambia lo que la evidencia significa."),
    },
}


def reading() -> dict:
    """Las siete, su medición y el veredicto de captura, en una lectura. Una lectura nunca escribe."""
    return {
        "schema": "curricular_contextual_opportunities_v1", "version": VERSION,
        "opportunities": {clave: dict(DECLARED[clave]) for clave in OPPORTUNITIES},
        "measured": measured(),
        "capture_verdict": {clave: dict(dato) for clave, dato in CAPTURE_VERDICT.items()},
        "script_problems": script_problems(),
        "the_limit": ("No conviertas estas oportunidades en guiones ni secuencias de respuestas correctas. "
                       "Ninguna declara una acción esperada, un orden ni un puntaje, y `script_problems` lo "
                       "comprueba sobre la declaración, no sobre esta frase."),
        "what_this_is_not": ("Ni una oportunidad declarada en el banco, ni una lectura de ningún encuentro, ni un "
                             "puntaje. Declarar una oportunidad de observación sigue siendo firma docente."),
    }


# == los siete eslabones, que ya existen y no se rehacen ===========================================================
#: Los siete eslabones del tramo, con las claves que el repositorio ya les puso
#: (`test_reasoning_consolidation_analysis.LINK_TITLES`). Se declaran aquí **por nombre** y no se importan: que la
#: aplicación alcanzara un módulo de análisis de prueba es el defecto que `TD-446` cortó, y una prueba comprueba la
#: correspondencia exacta en el único sitio donde importar ese módulo es legítimo.
HYPOTHESIS = "HYPOTHESIS"
DECISION = "DECISION"
EXPECTATION = "EXPECTATION"
REASSESSMENT = "REASSESSMENT"
RESPONSE = "RESPONSE"
INTERPRETATION = "INTERPRETATION"
NEW_DECISION = "NEW_DECISION"

#: En el orden del mandato: hipótesis → decisión → expectativa fisiológica → horizonte de reevaluación → resultado
#: observado → comparación con la expectativa → adaptación del manejo.
LINKS = (HYPOTHESIS, DECISION, EXPECTATION, REASSESSMENT, RESPONSE, INTERPRETATION, NEW_DECISION)

#: Y el orden en que el repositorio ya los presenta. **Son los mismos siete y el orden no es el mismo**: el mandato
#: pone el horizonte de reevaluación antes del resultado observado, y el repositorio pone el resultado antes. No se
#: reordena ninguno de los dos en silencio: se declaran los dos y se declara la diferencia, que es de presentación y
#: no de contenido —ambos agrupan lo que el residente dijo antes de ver y lo que vino después, y discrepan en dónde
#: cae el horizonte, que el residente escribe antes de ver pero que habla de lo que mirará después—. Qué orden
#: muestra una pantalla es decisión docente, no de esta capa.
LINKS_AS_THE_REPOSITORY_ORDERS_THEM = (HYPOTHESIS, DECISION, EXPECTATION, RESPONSE, REASSESSMENT, INTERPRETATION,
                                       NEW_DECISION)
ORDER_DIFFERENCE = ("El mandato enumera el horizonte de reevaluación en cuarto lugar y el repositorio en quinto. "
                    "Los siete eslabones son los mismos y ninguno se añade ni se quita.")

#: Qué eslabón del tramo dejaría ver cada oportunidad. Es un mapa de **dónde mirar**, no de qué debió ocurrir: una
#: oportunidad sin eslabón no es un desempeño insuficiente, y un eslabón sin oportunidad no sobra.
LINK_OF: dict = {
    PRIORITIZE: DECISION,
    ANTICIPATE_CONSEQUENCES: EXPECTATION,
    REASSESS: REASSESSMENT,
    ADAPT_MANAGEMENT: NEW_DECISION,
    DECIDE_NOT_TO_INTERVENE: DECISION,
    RECOGNIZE_STABILITY: HYPOTHESIS,
    EXPRESS_UNCERTAINTY: HYPOTHESIS,
}

#: Los dos eslabones que **ninguna** de las siete oportunidades mira, y por qué no es un hueco: no son conducta del
#: residente, son lo que el encuentro mostró y lo que el residente escribió al verlo. El segundo es la comparación,
#: que el repositorio ya cuenta aparte y por el texto.
LINKS_NO_OPPORTUNITY_LOOKS_AT: dict = {
    RESPONSE: ("es lo que el encuentro mostró, no algo que el residente haga: una oportunidad educativa no se "
                "observa en la respuesta del paciente."),
    INTERPRETATION: ("es la comparación entre lo esperado y lo observado, que el repositorio cuenta aparte y por "
                      "el texto, con su propio léxico y su propia compuerta. Duplicarla aquí la contaría dos veces."),
}


def links_of_the_opportunities() -> dict:
    """Qué eslabón mira cada oportunidad, qué eslabón no mira ninguna, y qué oportunidad comparte eslabón.

    Dos oportunidades pueden mirar el mismo eslabón —priorizar y decidir no intervenir miran la decisión— y eso no
    es un defecto: son dos cosas distintas que se ven en el mismo sitio, y por eso la casilla de no-intervención
    aporta evidencia que `priority` no aporta.
    """
    compartidos: dict = {}
    for clave in OPPORTUNITIES:
        compartidos.setdefault(LINK_OF[clave], []).append(clave)
    return {
        "version": VERSION,
        "links": LINKS,
        "links_as_the_repository_orders_them": LINKS_AS_THE_REPOSITORY_ORDERS_THEM,
        "order_difference": ORDER_DIFFERENCE,
        "link_of": {clave: LINK_OF[clave] for clave in OPPORTUNITIES},
        "opportunities_of_the_link": {eslabon: tuple(compartidos.get(eslabon, ()))
                                      for eslabon in LINKS},
        "links_no_opportunity_looks_at": dict(LINKS_NO_OPPORTUNITY_LOOKS_AT),
        "links_shared_by_more_than_one": {eslabon: tuple(claves)
                                          for eslabon, claves in compartidos.items() if len(claves) > 1},
        "what_this_does_not_say": ("Que un eslabón vacío sea un desempeño insuficiente, ni que una oportunidad sin "
                                    "eslabón sobre. Es un mapa de dónde mirar."),
    }
