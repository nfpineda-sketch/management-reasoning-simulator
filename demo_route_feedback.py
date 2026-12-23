"""El décimo paso de la ruta de demostración: la retroalimentación formativa vinculada al currículo.

QUÉ ES. La lectura curricular de un encuentro de **desarrollo**, en la pantalla real, detrás de un interruptor
apagado por omisión. Cierra el único paso que `demo_route` declaraba `NOT_WIRED`: la infraestructura curricular
existía (`curricular_registry`, `curricular_view`) y no estaba en ninguna pantalla, así que el recorrido de los diez
pasos se quedaba en nueve.

CON QUÉ AUTORIZACIÓN, Y CON CUÁL NO. Corre bajo **FD-CURR4-01** (2026-12-22), que concede al marco de Medicina de
Urgencia el alcance `AUTHORIZED_FOR_DEVELOPMENT_FORMATIVE_USE_SYNTHETIC_CASES_AND_FACULTY_DEMONSTRATIONS`: trabajo de
desarrollo, casos sintéticos y **demostraciones docentes**. Esa misma decisión dice, con sus palabras, lo que no
concede: *«It is not an approval to read a resident's encounter with it»*. Por eso este módulo **no** consulta
`may_be_read_formatively` —que sigue respondiendo que no— y **no** la suple: pregunta por el alcance de uso, que es
otra cosa, y rechaza por su cuenta todo encuentro que no sea de desarrollo. El nivel de aprobación del marco sigue
siendo `NOT_APPROVED`, y este módulo no lo cambia ni lo esconde: lo escribe en la pantalla.

QUÉ NO ES. No es la lectura curricular del residente: ninguna pantalla de residente la llama. No es evaluación: no
asigna, no puntúa, no decide que una competencia quedó demostrada, y una ausencia de evidencia **no** es un
desempeño insuficiente —`curricular_view` ya lo dice en sus tres estados y aquí se repite donde se lee—. No es IA:
no hay llamada, ni clave, ni proveedor. No toca la fisiología, ningún motor, ninguna autoridad ni el puntaje.

CÓMO FALLA. Cerrado y por una razón nombrada. Cinco condiciones, todas necesarias, y la pantalla no dibuja nada
mientras falte una.
"""
from __future__ import annotations

import os
from typing import Any, Mapping

import curricular_registry as registry
import curricular_view as cv

#: El interruptor del operador. Apagado por omisión: sin él no hay lectura curricular en ninguna pantalla.
FLAG = "MRS_DEMO_ROUTE_CURRICULAR_READING"

#: La decisión docente que abre este paso, por su identificador. No se copia su texto aquí: se lee del registro.
USE_DECISION = "FD-CURR4-01"

#: Cada rechazo tiene nombre, y el nombre dice qué falta. Ninguno es un error del encuentro.
OFF = "THE_OPERATOR_SWITCH_IS_OFF"
NOT_A_DEVELOPMENT_ENCOUNTER = "THIS_IS_NOT_A_DEVELOPMENT_ENCOUNTER"
NO_DECLARED_DEMONSTRATION_SCOPE = "THE_FRAMEWORK_HAS_NO_DECLARED_DEMONSTRATION_SCOPE"
DOCUMENT_NOT_VERIFIED = "THE_FRAMEWORKS_DOCUMENT_WAS_NOT_VERIFIED"
NO_TRACE = "THIS_ENCOUNTER_HAS_NO_MANAGEMENT_TRACE"

REFUSALS = (OFF, NOT_A_DEVELOPMENT_ENCOUNTER, NO_DECLARED_DEMONSTRATION_SCOPE, DOCUMENT_NOT_VERIFIED, NO_TRACE)

#: Lo que el lector tiene que leer antes que la lectura, en la pantalla y en este orden.
HEADING = "Curricular reading · faculty demonstration (development)"
WHAT_IT_IS = ("A reading of this encounter's recorded Management Trace against a declared curricular framework. "
              "It is evidence, not a judgement: it says where the record has something for each criterion and "
              "where it has nothing, and nothing more.")
WHAT_IT_IS_NOT = ("It is not an assessment and not a score. No competency is decided here, nothing is ranked, and "
                  "an absence of evidence is not a shortcoming: a criterion the record cannot carry is listed "
                  "apart, because a behaviour nothing can observe was not a behaviour that was absent.")
NOT_APPROVED_NOTE = ("This framework is NOT approved as a formative reading framework and NOT approved as an "
                     "instrument of competence assessment. What a faculty decision did authorize is development "
                     "work and faculty demonstrations, on encounters that are not a resident's.")
NO_AI = "No language model takes part in this reading: no call, no key, no provider."

#: Los tres estados que `curricular_view` ya usa, en las palabras con que se leen en pantalla.
STATUS_WORDS = {
    cv.EVIDENCE_PRESENT: "The record has evidence for this criterion",
    cv.NO_EVIDENCE: "The record has nothing for this criterion",
    cv.UNREADABLE: "The simulator decided this step, so no conduct is read from it",
}


def switch_is_on(environ: Mapping[str, str] | None = None) -> bool:
    """Si el operador encendió la demostración. Cualquier valor no vacío la enciende; su ausencia la apaga."""
    environ = os.environ if environ is None else environ
    return bool(str(environ.get(FLAG, "") or "").strip())


def is_a_development_encounter(record: Mapping | None) -> bool:
    """Si el intento es de desarrollo y no el encuentro evaluable de un residente.

    El almacén ya distingue las dos cosas: un intento de banco de pruebas (`is_sandbox`) es el que la pantalla
    docente excluye de la evaluación de objetivos, y es el único que esta demostración lee. No se infiere de otra
    cosa —ni del caso, ni de la cuenta, ni de la fecha—: se lee del intento tal como está guardado.
    """
    return dict(record or {}).get("is_sandbox") is True


def program():
    """El programa de Urgencia, tal como el registro lo ensambla. Ninguna copia local de sus competencias."""
    return registry.emergency_medicine()


def evaluate(record: Mapping | None, environ: Mapping[str, str] | None = None) -> dict:
    """Las cinco condiciones, cada una medida, y lo que el marco declara de sí mismo.

    Devuelve siempre la lista completa de lo que falta: un rechazo no oculta a los demás, para que la demostración
    no se arregle a ciegas de a una condición por vez.
    """
    found = program()
    refusals = []
    if not switch_is_on(environ):
        refusals.append(OFF)
    if not is_a_development_encounter(record):
        refusals.append(NOT_A_DEVELOPMENT_ENCOUNTER)
    if registry.use_scope_of(found) != registry.DEVELOPMENT_FORMATIVE_USE:
        refusals.append(NO_DECLARED_DEMONSTRATION_SCOPE)
    if not registry.may_read_evidence(found):
        refusals.append(DOCUMENT_NOT_VERIFIED)
    if not _events(record):
        refusals.append(NO_TRACE)
    return {
        "may_run": not refusals,
        "refusals": refusals,
        "program_id": found.get("program_id"),
        "use_scope": registry.use_scope_of(found),
        "use_decision": (registry.use_decision_of(found) or {}).get("decision_id"),
        "approval": registry.approval_of(found),
        # Las dos puertas que esto NO abre, dichas en la salida y no sólo en la documentación.
        "may_be_read_formatively": registry.may_be_read_formatively(found),
        "may_assess_competence": registry.may_assess_competence(found),
        "may_be_used_with_residents": registry.may_be_used_with_residents(found),
    }


def _events(record: Mapping | None) -> list:
    import clinical_trace_view as view
    return view.events_of(record)


def trace_of(record: Mapping | None, context: Mapping | None = None) -> dict | None:
    """El MISMO registro que la pantalla muestra, no otro cálculo de él.

    Se toma por la vía de `clinical_trace_view`: el guardado con el encuentro si lo hay, y si no el leído en vivo,
    y siempre con `NO_PROFILE`, así que ningún valor de la lectura es `MODEL_DERIVED`.
    """
    import clinical_trace_view as view
    events = view.events_of(record)
    if not events:
        return None
    found = view._kept(record, context)
    return (found["stored"] or {}).get("record") or found["live"]


def reading(record: Mapping | None, *, level: Any = None, context: Mapping | None = None) -> dict:
    """La lectura curricular de este encuentro. No modifica el registro ni lo copia en el resultado."""
    trace = trace_of(record, context)
    if trace is None:
        raise cv.CurricularViewError(NO_TRACE)
    return cv.interpret(trace, registry.framework_for(program(), level=level))


def rows(found: Mapping) -> list:
    """La lectura como filas de pantalla: criterio, qué pregunta, y en qué estado quedó. Nunca un número."""
    out = []
    for criterion in dict(found or {}).get("criteria") or ():
        status = criterion.get("status")
        out.append({
            # El identificador y la pregunta, no la etiqueta: en el marco de Urgencia la etiqueta ES la pregunta,
            # y repetir la misma frase en dos columnas no informa de nada.
            "Criterion": criterion.get("criterion_id"),
            "What it asks": criterion.get("question") or criterion.get("label"),
            "In this record": STATUS_WORDS.get(status, status),
            "Minutes with evidence": ", ".join(
                str((item or {}).get("minute")) for item in (criterion.get("steps") or ())) or "--",
        })
    return out


def render(record: Mapping | None, *, key: str = "demo_curricular", level: Any = None,
           context: Mapping | None = None, environ: Mapping[str, str] | None = None) -> dict | None:
    """Dibuja la lectura, o no dibuja nada. Leer no escribe: el intento no cambia por abrir esta sección."""
    import streamlit as st
    from screen_language import rows as _rows, t as _t

    verdict = evaluate(record, environ)
    if not verdict["may_run"]:
        return None
    try:
        found = reading(record, level=level, context=context)
    except (cv.CurricularViewError, registry.cp.ProgramError) as problem:
        # Las dos razones por las que una lectura puede no poder hacerse, cada una con su nombre en pantalla: el
        # registro no es legible como Trace, o el programa no puede leer evidencia. Nada más se silencia aquí.
        st.caption(_t("This encounter's record cannot be read against a curricular framework.") + f" ({problem})")
        return None
    st.markdown("**" + _t(HEADING) + "**")
    st.caption(_t(WHAT_IT_IS))
    st.caption(_t(WHAT_IT_IS_NOT))
    st.caption(_t(NOT_APPROVED_NOTE))
    st.caption(_t(NO_AI))
    declared = dict(found.get("framework") or {})
    st.caption(_t("Framework") + f": {declared.get('label') or declared.get('id')} · "
               + _t("use scope declared by") + f" {USE_DECISION}")
    st.dataframe(_rows(rows(found)), hide_index=True)
    not_readable = list(declared.get("not_yet_readable") or ())
    if not_readable:
        st.caption(_t("What this curriculum asks for and this record cannot carry, listed apart:"))
        st.dataframe(_rows([dict(item) for item in not_readable]), hide_index=True)
    return found
