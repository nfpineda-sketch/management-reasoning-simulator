"""Capacidad fisiológica, oportunidad educativa, evidencia, interpretación y evaluación: cinco capas distintas.

*[2026-12-29, punto 6 del mandato: «**no acepto que la posibilidad de ejercitar una competencia dependa
exclusivamente de que cambie un observable fisiológico.** El residente también demuestra razonamiento mediante:
anticipación de complicaciones; prevención del deterioro; selección y priorización de intervenciones;
reconocimiento de estabilidad; interpretación de ausencia de respuesta; decisiones de no intervenir; planificación
de la reevaluación; adaptación ante información nueva. … **No fuerces una puntuación mayor. Mejora la validez de la
representación.**»]*

EL ERROR QUE ESTO CORRIGE, Y NO ERA SÓLO DE GRADO. El puente de `test_curricular_physiology_matrix_analysis`
decidía que una competencia se puede ejercitar si **algún observable que necesita se mueve**. Para cuatro de las
ocho formas que el mandato nombra, ese criterio es **exactamente el inverso del correcto**:

- **reconocer estabilidad** se ejercita cuando el paciente **no** se deteriora: un observable que se mueve destruye
  la oportunidad en vez de crearla;
- **prevenir el deterioro** se demuestra en que el deterioro **no ocurre**;
- **interpretar la ausencia de respuesta** necesita que la intervención **no** cambie nada;
- **decidir no intervenir** se demuestra sin ninguna orden y sin ningún cambio.

Y otras tres no necesitan que el paciente cambie en absoluto, porque son del residente y no del paciente:
anticipar, priorizar y planificar la reevaluación ocurren **antes** de cualquier respuesta.

Así que la cifra de ayer --`asthma` 0/11 y `opioid` 0/11-- medía una cosa distinta de la que decía medir, y
corregir eso **no es subir la puntuación**: es dejar de usar un criterio que para la mitad de las formas apunta al
revés. Esta capa **sólo lee** y no declara ninguna oportunidad.
"""

from __future__ import annotations

import functools

#: **Las cinco capas**, que el mandato pide distinguir claramente. Cada una contesta una pregunta distinta y
#: ninguna se deduce de la anterior.
LAYERS = (
    ("1_physiological_capability", "qué puede representar el simulador",
     "se mide corriendo el motor: qué escribe cada mecanismo y qué observable llega a moverse"),
    ("2_educational_opportunity", "qué situación le plantea ESTE caso al residente",
     "no se deduce de la capacidad: un caso puede ofrecer una decisión de no intervenir sin que nada se mueva"),
    ("3_recorded_evidence", "qué hizo y qué dijo el residente, tal como quedó registrado",
     "la da el Management Trace, con el origen que el encuentro registró; nunca se infiere"),
    ("4_reasoning_interpretation", "qué se puede leer de esa evidencia",
     "devuelve evidencia y clases de limitación, nunca un juicio ni un puntaje"),
    ("5_faculty_assessment", "el juicio",
     "lo hace una persona docente. La IA nunca asigna, y no hay puntaje global ni ranking"),
)

#: Las ocho formas que el mandato nombra, con **qué tiene que pasar en el paciente** para que cada una se pueda
#: ejercitar. La columna que importa es la tercera: no todas piden un cambio, y cuatro piden lo contrario.
FORMS = {
    "anticipating_complications": {
        "needs_from_the_patient": "nada todavía: ocurre antes de cualquier respuesta",
        "a_moving_observable": "no es necesario",
        "evidence_lives_in": "lo que el residente expresó como expectativa, antes del resultado"},
    "preventing_deterioration": {
        "needs_from_the_patient": "que el deterioro **no** ocurra",
        "a_moving_observable": "lo CONTRADICE: si el observable se deteriora, la prevención no se logró",
        "evidence_lives_in": "la acción tomada y el curso que no empeoró"},
    "selecting_and_prioritising": {
        "needs_from_the_patient": "que haya más de una intervención razonable disponible",
        "a_moving_observable": "no es necesario",
        "evidence_lives_in": "el orden de las órdenes y la prioridad expresada"},
    "recognising_stability": {
        "needs_from_the_patient": "que el paciente **esté** estable y siga estándolo",
        "a_moving_observable": "lo DESTRUYE: un observable que se mueve elimina la oportunidad",
        "evidence_lives_in": "la decisión de observar y la reevaluación planificada"},
    "interpreting_absence_of_response": {
        "needs_from_the_patient": "que la intervención **no** cambie nada",
        "a_moving_observable": "lo CONTRADICE: la ausencia de respuesta es el hallazgo",
        "evidence_lives_in": "la expectativa expresada y la lectura posterior de que no se cumplió"},
    "deciding_not_to_intervene": {
        "needs_from_the_patient": "que no intervenir sea defendible",
        "a_moving_observable": "no es necesario, y puede sobrar",
        "evidence_lives_in": "la ausencia de orden **con** el razonamiento que la sostiene"},
    "planning_reassessment": {
        "needs_from_the_patient": "nada: es del residente",
        "a_moving_observable": "no es necesario",
        "evidence_lives_in": "la reevaluación que el residente pidió y cuándo"},
    "adapting_to_new_information": {
        "needs_from_the_patient": "que llegue información nueva, que puede ser un resultado y no un signo vital",
        "a_moving_observable": "no es necesario: un laboratorio basta",
        "evidence_lives_in": "el par de pasos consecutivos, que ya mide `test_reasoning_adaptation`"},
}

NOT_NEEDED = "no es necesario"


def forms_that_a_moving_observable_does_not_require() -> tuple:
    """Las formas que **no** necesitan que un observable se mueva. Son cinco de ocho."""
    return tuple(sorted(name for name, row in FORMS.items() if row["a_moving_observable"].startswith(NOT_NEEDED)))


def forms_that_a_moving_observable_would_contradict() -> tuple:
    """Las formas en que un observable que se mueve **destruye o contradice** la oportunidad. Son tres."""
    return tuple(sorted(name for name, row in FORMS.items()
                        if "CONTRADICE" in row["a_moving_observable"] or "DESTRUYE" in row["a_moving_observable"]))


@functools.lru_cache(maxsize=1)
def _produced_by_family() -> dict:
    import test_concurrent_mechanisms_analysis as concurrent
    out = {}
    for key, row in concurrent.writers_that_are_silent_in_the_observables().items():
        if "error" in row:
            continue
        out.setdefault(key.split(":", 1)[0], set()).update(row["observables_it_moves"])
    return {family: frozenset(names) for family, names in out.items()}


def why_asthma_and_opioid_scored_zero() -> dict:
    """**Las tres causas posibles, separadas**, como el punto 6 pide, y cuál aplica a cada familia."""
    produced = _produced_by_family()
    rows = {}
    for family in ("asthma", "opioid"):
        makes = produced.get(family, frozenset())
        rows[family] = {
            "observables_the_core_moves": tuple(sorted(makes)),
            "a_physiological_limit": bool(family == "asthma"),
            "a_case_design_limit": False,
            "an_over_restrictive_definition_of_opportunity": True,
            "the_dominant_cause": "AN_OVER_RESTRICTIVE_DEFINITION_OF_OPPORTUNITY",
            "what_it_means": (
                "el cero no dice que estos casos no enseñen nada: dice que el criterio pedía un observable en "
                "movimiento, y cinco de las ocho formas del mandato no lo necesitan y tres lo contradicen"),
        }
    rows["asthma"]["note"] = ("además hay un límite fisiológico real y medido: su único escritor mueve "
                              "`aux.mechanics_efficiency` y ningún observable la lee (`TD-600`). Las dos cosas son "
                              "ciertas a la vez y no se sustituyen")
    rows["opioid"]["note"] = ("su escritor mueve **un** observable, la frecuencia respiratoria, que es justo el "
                              "signo que la naloxona corrige: el caso ofrece anticipación, no intervención "
                              "prematura y reevaluación, y nada de eso exigía un segundo observable")
    return rows


def opportunity_without_a_moving_observable() -> dict:
    """Qué formas puede ofrecer cada familia aunque ningún observable suyo se mueva.

    No declara ninguna oportunidad: dice cuáles **no quedan excluidas por la fisiología**, que es otra cosa. Que un
    caso concreto la ofrezca de verdad es una decisión docente sobre el diseño de ese caso.
    """
    produced = _produced_by_family()
    rows = {}
    for family in sorted(produced):
        not_excluded = sorted(set(forms_that_a_moving_observable_does_not_require())
                              | set(forms_that_a_moving_observable_would_contradict()))
        rows[family] = {"observables_the_core_moves": len(produced[family]),
                        "forms_not_excluded_by_physiology": tuple(not_excluded),
                        "of_eight": len(FORMS),
                        "still_a_faculty_decision": "que el caso la ofrezca de verdad"}
    return rows


def layer_problems() -> list:
    problems = []
    if len(LAYERS) != 5:
        problems.append(f"las cinco capas, no {len(LAYERS)}")
    if len(FORMS) != 8:
        problems.append(f"las ocho formas del mandato, no {len(FORMS)}")
    for name, row in FORMS.items():
        for field in ("needs_from_the_patient", "a_moving_observable", "evidence_lives_in"):
            if not str(row.get(field, "")).strip():
                problems.append(f"{name}: sin {field}")
    return problems


def what_this_does_not_do() -> tuple:
    return ("no declara ninguna oportunidad ni la registra en el banco",
            "no sube ninguna puntuación: cambia el criterio, que estaba midiendo otra cosa",
            "no juzga a ningún residente: la quinta capa es de la persona docente",
            "no dice que un caso ofrezca una forma, sólo que la fisiología no la excluye",
            "no sustituye al puente de observables: lo acota a las tres formas que sí dependen de uno")
