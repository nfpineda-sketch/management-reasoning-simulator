"""Dónde se lee el marco curricular: una sección del portal docente, apagada por omisión (`TD-502`).

QUÉ MUESTRA. Lo que un programa **declara**: sus competencias, los comportamientos observables de cada una, en qué
campo del registro determinista iría la evidencia de cada comportamiento, y los que hoy **ningún campo alcanza**,
con su hueco declarado. Y, al lado, las otras especialidades, con el estado de su documento oficial a la vista.

POR QUÉ IMPORTA. La adaptación curricular no se entiende leyendo que «el simulador se adapta»: se entiende viendo
que agregar una especialidad costó **una declaración**, y viendo exactamente qué queda ligado y qué no.

QUÉ NO HACE, dicho como el repositorio lo exige:

- **no lee la evidencia de ningún encuentro**, ni la de un residente ni la de nadie: esta pantalla lee la
  declaración del programa, nunca a una persona;
- **no juzga, no puntúa y no evalúa competencia.** Ningún marco está aprobado como instrumento de evaluación, y la
  pantalla lo dice con las palabras del propio registro;
- **no aprueba nada, no concede ninguna etapa y no habilita el uso con residentes**;
- no llama a ningún modelo, no guarda nada y no alcanza el núcleo común: los diez módulos curriculares que lee son
  de producción, y una prueba lo mide en un intérprete limpio.

POR QUÉ UN INTERRUPTOR. Porque una sección nueva del portal docente es un cambio de lo que ve una persona docente,
y eso se enciende a propósito. Apagada por omisión, `render()` devuelve `None` y no dibuja nada.
"""
from __future__ import annotations

import os

import streamlit as st

from screen_language import rows as _rows, t as _t

#: El interruptor del operador. Apagado por omisión: sin él, esta sección no existe en la pantalla.
FLAG = "MRS_CURRICULAR_FRAMEWORK"
#: Lo que esta pantalla escribe, dicho como dato y comprobado por una prueba: nada.
WRITES_NOTHING = "THE_FRAMEWORK_READING_WRITES_NOTHING_AND_READS_NO_ENCOUNTER"

HEADING = "Curricular framework (faculty reading)"
ON = ("1", "on", "true", "yes", "si", "sí")


def switch_is_on(environ=None) -> bool:
    """Si el operador encendió la sección. Cualquier otro valor, y la ausencia, la dejan apagada."""
    found = (environ if environ is not None else os.environ).get(FLAG, "")
    return str(found).strip().lower() in ON


def programs() -> dict:
    """Los programas declarados, por su identificador. Enumera; no elige ninguno y no recomienda."""
    import curricular_registry as cr
    return dict(cr.programs())


def documents_of(program) -> list:
    """Los documentos que el programa nombra, cada uno con su organización, su versión y su verificación.

    `TD-503`: un programa los guarda de **dos** formas --`documents`, un diccionario de entradas con nombre, y
    `document`, una entrada suelta-- y la pantalla las lee las dos. Escribir el diccionario crudo era un defecto
    que **sólo se vio en una captura**: la línea salía como `{'organization': 'ACGME', ...}`.
    """
    found = dict(program)
    entries = list((found.get("documents") or {}).values())
    if not entries and isinstance(found.get("document"), dict):
        entries = [found["document"]]
    out = []
    for entry in entries:
        entry = dict(entry or {})
        out.append({"organization": str(entry.get("organization") or "?"),
                    "document": str(entry.get("document") or "?"),
                    "version": str(entry.get("version") or ""),
                    "verified_on": str(entry.get("verified_on") or "")})
    return out


def summary_of(program) -> dict:
    """Las cifras de un programa, contadas de su propia declaración. Ninguna es un puntaje de nadie."""
    import curricular_registry as cr
    competencies = list(dict(program).get("competencies") or ())
    bindings = [item for entry in competencies for item in entry.get("bindings") or ()]
    bound = [item for item in bindings if item.get("bound")]
    documents = documents_of(program)
    return {
        "program_id": str(dict(program).get("program_id") or "?"),
        "specialty": str(dict(program).get("specialty")
                          or str(dict(program).get("program_id") or "?").replace("_", " ").title()),
        "organization": documents[0]["organization"] if documents else "?",
        "documents": documents,
        "document_state": str(dict(program).get("document_state") or "?"),
        "competencies": len(competencies),
        "behaviors": len(bindings),
        "behaviors_bound": len(bound),
        "declared_gaps": len(bindings) - len(bound),
        "approval": cr.approval_of(program),
        "why_not_approved": cr.why_not_approved(program),
        "use_scope": cr.use_scope_of(program),
        "may_read_real_encounter_evidence": str(dict(program).get("document_state") or "").startswith("VERIFIED"),
    }


def behavior_rows(program, code: str) -> list:
    """Los comportamientos de una competencia, con el campo que llevaría su evidencia o su hueco declarado."""
    import curricular_behaviors as cb
    entry = next((item for item in dict(program).get("competencies") or ()
                  if str(item.get("code")) == str(code)), None)
    if entry is None:
        return []
    out = []
    for item in entry.get("bindings") or ():
        ligado = bool(item.get("bound"))
        out.append({
            "Behavior": str(item.get("behavior") or ""),
            "Where its evidence would be recorded": (", ".join(str(p) for p in item.get("reads") or ())
                                                     if ligado else _t("no field carries it yet")),
            "Declared gap": "" if ligado else str(cb.declared_gap(str(item.get("behavior_id"))) or ""),
        })
    return out


def render(context, *, environ=None):
    """La sección entera. Devuelve `None` cuando el interruptor está apagado, sin dibujar nada."""
    if not switch_is_on(environ):
        return None

    with st.expander(_t(HEADING), expanded=False):
        st.caption(_t("What a programme declares, read from its own declaration: no encounter is read, nobody is "
                      "judged and nothing is scored. No framework is approved as an assessment instrument, and "
                      "none of this authorizes use with residents."))
        found = programs()
        if not found:
            st.caption(_t("No programme is declared."))
            return None
        # El desplegable lleva el nombre legible, no el identificador: lo primero que se lee no debe ser un código.
        # El identificador sigue a la vista, al lado, porque es con el que se habla del programa en el repositorio.
        etiquetas_programa = {f"{summary_of(item)['specialty']} · {clave}": clave
                              for clave, item in sorted(found.items())}
        elegido = etiquetas_programa[st.selectbox(_t("Programme"), list(etiquetas_programa),
                                                  key="_framework_program")]
        program = found[elegido]
        resumen = summary_of(program)

        st.markdown(f"**{resumen['specialty']}**")
        if resumen["documents"]:
            st.table(_rows([{"Official document": item["document"], "Organization": item["organization"],
                             "Version": item["version"], "Verified on": item["verified_on"] or "—"}
                            for item in resumen["documents"]]))
        st.caption(_t("Document state: {state}.").format(state=resumen["document_state"]))
        if not resumen["may_read_real_encounter_evidence"]:
            # Que un marco provisional no pueda leer la evidencia de un encuentro real no es un detalle: es la
            # garantía que separa una declaración verificada de una muestra, y se dice en la pantalla.
            st.warning(_t("This framework is provisional: its official document has not been obtained and "
                          "verified, so it cannot read the evidence of any real encounter. The registry and the "
                          "reading layer both refuse it."))

        st.table(_rows([
            {"What is counted": _t("Competencies declared"), "How many": resumen["competencies"]},
            {"What is counted": _t("Observable behaviors"), "How many": resumen["behaviors"]},
            {"What is counted": _t("Behaviors a record field carries"), "How many": resumen["behaviors_bound"]},
            {"What is counted": _t("Behaviors no field carries yet"), "How many": resumen["declared_gaps"]},
        ]))
        st.caption(_t("Approval: {approval}. {why}").format(
            approval=resumen["approval"], why=resumen["why_not_approved"]))
        st.caption(_t("Declared use: {scope}.").format(scope=resumen["use_scope"]))

        competencias = [str(item.get("code")) for item in program.get("competencies") or ()]
        if not competencias:
            return resumen
        etiquetas = {f"{item['code']} · {item['label']}": str(item["code"])
                     for item in program.get("competencies") or ()}
        elegida = st.selectbox(_t("Competency"), list(etiquetas), key="_framework_competency")
        filas = behavior_rows(program, etiquetas[elegida])
        if filas:
            st.table(_rows(filas))
        st.caption(_t("A behavior with no field is a declared gap, never a finding about a person: nobody is "
                      "measured here. Adding a specialty costs one declaration in the registry; no module of the "
                      "engine branches by specialty."))
        return resumen
