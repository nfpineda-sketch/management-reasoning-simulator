"""Cuándo puede verse una lectura curricular, y por qué antes no.

Condición de diseño del apartado 8 del mandato del 2026-12-29, literal: «La lectura curricular destinada al
residente debe aparecer en el momento educativo adecuado, **sin contaminar su razonamiento inicial ni su reflexión
previa a la comparación**».

LA CONDICIÓN TIENE DOS MITADES, Y SON DOS COSAS DISTINTAS
----------------------------------------------------------
* **«su razonamiento inicial»** es lo que el residente escribe mientras el encuentro corre. Una lectura curricular
  delante nombraría los comportamientos que el currículo espera observar, y a partir de ahí lo que el residente
  escriba ya no es lo que pensó: es lo que la lectura le dijo que se mira. Por eso el encuentro abierto es una
  negativa, no una espera.
* **«su reflexión previa a la comparación»** es la revisión posterior: el encuentro ya cerró y el residente escribe
  qué cambió en su modelo. También va antes, y por la misma razón: una lectura curricular ahí convierte la
  reflexión en una respuesta a la lectura.

De modo que la lectura va **después de las dos**, y eso se decide con lo que el intento **ya guarda** —`status` y
`session["review_completed"]`, los dos campos que `clinical_trace_store._finalized` lee—, sin un campo nuevo, sin
una pantalla nueva y sin que el residente tenga que declarar en qué momento está.

Y VA DESPUÉS DE LA COMPARACIÓN, QUE ES UNA CONDICIÓN DE ORDEN, NO DE ESTADO
-----------------------------------------------------------------------------
La comparación entre lo que el residente esperaba y lo que observó es el sexto de los siete eslabones y vive en el
registro determinista, que el residente ya ve en «My encounters» antes de cualquier puntaje. Que la lectura
curricular vaya **después** no es un estado del intento: es el orden en que las piezas se presentan. `reading_order`
lo declara y `order_problems` lo comprueba, porque una condición de orden que sólo viva en una frase no la cumple
nadie.

POR QUÉ ESTO NO ES UNA ESPERA GENÉRICA
----------------------------------------
Cada negativa dice **cuál** de las dos mitades protege, con su propia constante. Una negativa genérica («todavía
no») no distinguiría contaminar el razonamiento de contaminar la reflexión, que es justamente la distinción que el
mandato pide no perder.

LO QUE NO ES. No decide si la lectura puede mostrarse —eso lo decide la aprobación, `curricular_chain.formative_grant`,
y las dos condiciones son necesarias y ninguna basta—, no puntúa, no escribe nada, no toca el encuentro, no añade
ninguna casilla y no usa IA. Una lectura nunca escribe.
"""
from __future__ import annotations

from typing import Any, Mapping

VERSION = "MO-1"

# == los momentos, en el orden en que ocurren ======================================================================
#: Los cuatro momentos que el intento permite distinguir **sin un campo nuevo**. No hay un quinto: lo que el
#: repositorio guarda hoy no distingue más, y declarar uno que no se puede medir sería inventarlo.
DURING_THE_ENCOUNTER = "DURING_THE_ENCOUNTER"
CLOSED_REFLECTION_PENDING = "CLOSED_WITH_THE_REFLECTION_STILL_PENDING"
AFTER_THE_REFLECTION = "AFTER_THE_RESIDENTS_OWN_REFLECTION"
NO_ENCOUNTER = "NO_ENCOUNTER_TO_READ"

MOMENTS = (NO_ENCOUNTER, DURING_THE_ENCOUNTER, CLOSED_REFLECTION_PENDING, AFTER_THE_REFLECTION)

#: Los dos campos que deciden el momento. Son **los mismos** que `clinical_trace_store._finalized` lee, y una
#: prueba lo comprueba llamando a esa función en vez de confiar en este comentario.
STATUS_FIELD = "status"
COMPLETED = "completed"
REVIEW_FIELD = "review_completed"

#: Dónde vive la sesión. El almacén la lee bajo `payload`, porque así la guarda; la aplicación la tiene suelta
#: mientras el encuentro corre. Se miran las dos, en ese orden, para que el mismo intento dé el mismo momento se
#: lea donde se lea. No es una tolerancia: es que el repositorio guarda ese dato en dos formas y las dos son suyas.
SESSION_PATHS = (("payload", "session"), ("session",))

# == por qué se niega, cuando se niega =============================================================================
#: Cada negativa nombra la mitad de la condición que protege. Nunca una negativa genérica.
WOULD_CONTAMINATE_THE_REASONING = "WOULD_CONTAMINATE_THE_RESIDENTS_INITIAL_REASONING"
WOULD_CONTAMINATE_THE_REFLECTION = "WOULD_CONTAMINATE_THE_REFLECTION_THAT_COMES_BEFORE_THE_COMPARISON"
NOTHING_TO_READ = "THERE_IS_NO_CLOSED_ENCOUNTER_TO_READ"
NOT_APPROVED = "NO_FACULTY_DECISION_APPROVES_THIS_FRAMEWORK_FOR_FORMATIVE_READING"

REFUSALS: dict = {
    WOULD_CONTAMINATE_THE_REASONING: (
        "El encuentro sigue abierto. Una lectura curricular delante nombra los comportamientos que se esperan "
        "observar, y lo que el residente escriba después ya no es lo que pensó."),
    WOULD_CONTAMINATE_THE_REFLECTION: (
        "El encuentro cerró y la reflexión del residente no está completa. Una lectura curricular ahí convierte su "
        "reflexión en una respuesta a la lectura."),
    NOTHING_TO_READ: "No hay encuentro cerrado: no hay nada que leer y no hay momento que proteger.",
    NOT_APPROVED: ("Ninguna decisión docente aprueba este marco para lectura formativa. El momento correcto no "
                    "suple una aprobación que no existe."),
}

# == el orden de presentación ======================================================================================
#: Las piezas que el residente ve después de su reflexión, en orden. La lectura curricular va **última**, después de
#: la comparación, porque es la condición del mandato y porque leer primero el juicio del currículo sobre uno mismo
#: cambia lo que uno ve en su propio registro.
THE_RECORD = "THE_DETERMINISTIC_RECORD_OF_WHAT_HAPPENED"
THE_COMPARISON = "THE_COMPARISON_BETWEEN_WHAT_WAS_EXPECTED_AND_WHAT_WAS_OBSERVED"
THE_CURRICULAR_READING = "THE_CURRICULAR_READING_AS_EVIDENCE_A_PERSON_INTERPRETS"

READING_ORDER = (THE_RECORD, THE_COMPARISON, THE_CURRICULAR_READING)


def reading_order() -> tuple:
    """El orden declarado. Una condición de orden que sólo viva en una frase no la cumple nadie."""
    return READING_ORDER


def order_problems(order: Any) -> list:
    """Qué está mal en un orden de presentación dado. Vacío es bueno, y una prueba pide vacío para el declarado.

    Dos problemas, cada uno medible: que la lectura curricular no vaya después de la comparación, y que falte
    alguna de las tres piezas. No se opina de nada más.
    """
    piezas = list(order or ())
    problemas = []
    for pieza in READING_ORDER:
        if pieza not in piezas:
            problemas.append({"problem": "MISSING_PIECE", "piece": pieza})
    if THE_CURRICULAR_READING in piezas and THE_COMPARISON in piezas:
        if piezas.index(THE_CURRICULAR_READING) <= piezas.index(THE_COMPARISON):
            problemas.append({"problem": "THE_CURRICULAR_READING_DOES_NOT_COME_AFTER_THE_COMPARISON",
                              "where": piezas.index(THE_CURRICULAR_READING),
                              "comparison_at": piezas.index(THE_COMPARISON)})
    return problemas


# == el momento de un intento ======================================================================================
def _session(attempt: Mapping | None) -> dict:
    """La sesión del intento, mirada donde el repositorio la guarda. Vacía si no está en ninguna de las dos."""
    datos = dict(attempt or {})
    for ruta in SESSION_PATHS:
        encontrado: Any = datos
        for paso in ruta:
            encontrado = dict(encontrado or {}).get(paso) if isinstance(encontrado, Mapping) else None
        if isinstance(encontrado, Mapping) and encontrado:
            return dict(encontrado)
    return {}


def moment_of(attempt: Mapping | None) -> str:
    """En qué momento está este intento, leído de los dos campos que ya guarda. Falla cerrado por omisión.

    Un intento vacío, o uno cuyo estado no es `completed`, no es «quizá cerrado»: es un encuentro que no se puede
    leer. La ausencia de la marca de revisión no se lee como revisión hecha.
    """
    datos = dict(attempt or {})
    if not datos:
        return NO_ENCOUNTER
    if str(datos.get(STATUS_FIELD) or "") != COMPLETED:
        return DURING_THE_ENCOUNTER
    sesion = _session(datos)
    if sesion.get(REVIEW_FIELD) is not True:
        return CLOSED_REFLECTION_PENDING
    return AFTER_THE_REFLECTION


def may_show_now(attempt: Mapping | None, *, approved: bool) -> dict:
    """Si una lectura curricular puede verse **ahora**, y si no, cuál de las dos mitades lo impide.

    `approved` es la respuesta de la aprobación (`curricular_registry.may_be_read_formatively` sobre el programa
    concedido) y se pasa desde fuera a propósito: este módulo decide el momento y no concede nada. Las dos
    condiciones son necesarias y **ninguna basta**, de modo que el momento correcto sobre un marco sin aprobar es
    una negativa igual de dura.
    """
    momento = moment_of(attempt)
    razones = []
    if not approved:
        razones.append(NOT_APPROVED)
    if momento == NO_ENCOUNTER:
        razones.append(NOTHING_TO_READ)
    elif momento == DURING_THE_ENCOUNTER:
        razones.append(WOULD_CONTAMINATE_THE_REASONING)
    elif momento == CLOSED_REFLECTION_PENDING:
        razones.append(WOULD_CONTAMINATE_THE_REFLECTION)
    return {
        "version": VERSION, "moment": momento, "approved": bool(approved),
        "may_show": not razones,
        "refusals": tuple(razones),
        "why": tuple(REFUSALS[razon] for razon in razones),
        "order": READING_ORDER,
        "what_this_does_not_say": ("Que la lectura sea correcta, ni que el residente deba verla: dice que este "
                                    "momento no contamina ni su razonamiento inicial ni su reflexión."),
    }


def reading(attempt: Mapping | None, *, approved: bool) -> dict:
    """La decisión del momento con su orden, para que una pantalla la consuma sin interpretar nada."""
    veredicto = may_show_now(attempt, approved=approved)
    return {
        "schema": "curricular_moment_v1", "version": VERSION,
        **veredicto,
        "moments": MOMENTS,
        "the_two_halves": {
            "initial_reasoning": ("lo que el residente escribe mientras el encuentro corre; protegido por "
                                   f"`{WOULD_CONTAMINATE_THE_REASONING}`"),
            "reflection_before_the_comparison": ("la revisión posterior, antes de la comparación; protegida por "
                                                  f"`{WOULD_CONTAMINATE_THE_REFLECTION}`"),
        },
        "order_problems": order_problems(READING_ORDER),
    }
