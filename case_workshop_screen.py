"""Dónde ocurre el taller docente de casos: una sección del portal docente, apagada por omisión.

QUÉ AÑADE. `case_workshop.py` tenía los cuatro verbos --generar, revisar, modificar y probar-- y ninguna pantalla:
un circuito que sólo existe en las pruebas no es un circuito docente, es una biblioteca. Esta pantalla es el sitio
donde una persona docente los recorre: elige el programa, la competencia, el nivel y la familia, genera el
esqueleto, ve los huecos declarados, cambia un valor observable y prueba si el esqueleto se ancla.

QUÉ NO HACE. No escribe narrativa, no llama a ningún modelo, **no guarda nada** y no crea ningún caso en el banco:
el borrador vive en la sesión del navegador y desaparece con ella. Ningún estado del taller --`GENERATED`,
`REVIEWED`, `MODIFIED`, `PROBED`-- habilita el uso con residentes; la validación clínica y la aprobación educativa
son pasos independientes y ninguno ocurre aquí. El piloto sigue pospuesto.

POR QUÉ UN INTERRUPTOR. Porque una pantalla nueva en el portal docente es un cambio de lo que ve una persona
docente, y eso se enciende a propósito. Apagada por omisión, `render()` devuelve `None` y no dibuja nada.
"""
from __future__ import annotations

import os

import streamlit as st

from screen_language import rows as _rows, t as _t

#: El interruptor del operador. Apagado por omisión: sin él, esta sección no existe en la pantalla.
FLAG = "MRS_CASE_WORKSHOP"
#: Lo que se escribe al correr el circuito, dicho como dato y comprobado por una prueba: nada.
WRITES_NOTHING = "THE_WORKSHOP_WRITES_NOTHING_THE_DRAFT_LIVES_IN_THE_BROWSER_SESSION"

#: La clave de sesión que recuerda que se pidió un borrador. No guarda el borrador: sólo la pregunta.
ASKED = "_workshop_asked"

HEADING = "Faculty case workshop · development drafts"
ON = ("1", "on", "true", "yes", "si", "sí")


def switch_is_on(environ=None) -> bool:
    """Si el operador encendió la sección. Cualquier otro valor, y la ausencia, la dejan apagada."""
    found = (environ if environ is not None else os.environ).get(FLAG, "")
    return str(found).strip().lower() in ON


def programs() -> dict:
    """Los programas declarados, con el estado de su documento al lado. No se filtra ninguno.

    El taller no lee la evidencia de ningún encuentro: construye una especificación y un esqueleto. Por eso un marco
    provisional puede proponer un caso, y por eso la pantalla **dice** que lo es en vez de esconderlo.
    """
    import curricular_registry as registry
    return dict(registry.programs())


def competencies(program) -> list:
    """Los códigos de competencia del programa, en el orden en que el programa los declara."""
    return [str(item["code"]) for item in (program.get("competencies") or ())]


def families() -> list:
    """Las familias del banco que tienen al menos una variante: una familia vacía no da plantilla."""
    import clinical_cases
    return sorted(name for name, found in clinical_cases.FAMILIES.items() if (found or {}).get("variants"))


def observable_paths(draft) -> list:
    """Las rutas que `modify()` acepta sobre este esqueleto, que son las que el caso ya tiene."""
    observable = dict((draft.get("case") or {}).get("observable") or {})
    return [f"observable.{name}" for name in sorted(observable)]


def _etiqueta(plantilla) -> str:
    """El nombre de una plantilla en el desplegable, con lo que la regla dice de ella y sin juzgarla."""
    return plantilla["case_id"] if plantilla["anchors"] else f"{plantilla['case_id']} · {_t('does not anchor')}"


def _gap_rows(reviewed) -> list:
    return [{"What is missing": name, "Who writes it": _t("A person, never a model")}
            for name in reviewed.get("narrative_gaps_to_write") or ()]


def _inherited_rows(reviewed, draft) -> list:
    """Lo heredado, por SECCIÓN y con cuántos valores trajo.

    Medido mirando la pantalla: la primera versión cruzaba `inherited_values_to_confirm` --que son secciones del
    caso: `engine`, `observable`, `patient`-- contra `observable_values` --que está indexado por observable:
    `sbp`, `hr`...--, así que la segunda columna salía VACÍA en todas las filas y su encabezado prometía un valor
    que nunca estaba. El detalle de cada sección ya está arriba, en el esqueleto del paso 1; lo que esta tabla
    tiene que decir es qué secciones vienen del molde y cuánto trae cada una, para que se confirmen.
    """
    case = dict((draft or {}).get("case") or {})
    rows = []
    for name in reviewed.get("inherited_values_to_confirm") or ():
        section = case.get(name)
        rows.append({"Inherited section": name,
                     "Values it brought": len(section) if isinstance(section, dict) else (0 if section is None else 1)})
    return rows


def _change_rows(modified) -> list:
    return [{"What changed": path, "Before": str(found.get("was")), "Now": str(found.get("now"))}
            for path, found in sorted((modified.get("applied_changes") or {}).items())]


def render(context, *, environ=None):
    """La sección entera. Devuelve `None` cuando el interruptor está apagado, sin dibujar nada."""
    if not switch_is_on(environ):
        return None
    import case_workshop as cw
    import curricular_program as cp

    with st.expander(_t(HEADING), expanded=False):
        st.caption(_t("A deterministic draft, with no model call and nothing saved: the draft lives in this browser "
                      "session only. No state of the workshop authorizes use with residents; clinical validation and "
                      "educational approval are separate steps."))
        found = programs()
        if not found:
            st.info(_t("No curricular programme is declared."))
            return None
        name = st.selectbox(_t("Programme"), sorted(found), key="_workshop_programme")
        program = found[name]
        # `TD-489`: esto leía `program["official_document"]["verified"]`, una clave que **ningún** programa tiene,
        # así que `verified` era siempre falso y la pantalla rotulaba «provisional» a los tres --incluido
        # `EMERGENCY_MEDICINE_REFERENCE`, que es el único con documento verificado-- y le decía a quien lo mirara
        # que no puede leer la evidencia de un encuentro real, que es lo contrario de lo que el registro declara.
        # Se vio mirando una captura, no leyendo el código. La clave es `document_state`, y quien decide si ese
        # estado permite leer evidencia es `curricular_program.may_read_evidence`, que falla cerrado: se usa ésa en
        # vez de volver a escribir la regla aquí.
        verified = cp.may_read_evidence(program.get("document_state"))
        if not verified:
            st.caption(_t("This programme is provisional: its official document has not been verified, so it may "
                          "not read the evidence of any real encounter. Proposing a case does not read evidence."))
        codes = competencies(program)
        if not codes:
            st.info(_t("This programme declares no competency."))
            return None
        code = st.selectbox(_t("Competency"), codes, key="_workshop_competency")
        level = st.selectbox(_t("Training level"), [1, 2, 3], index=1, key="_workshop_level")
        family = st.selectbox(_t("Clinical family"), families(), key="_workshop_family")
        # La plantilla, con lo que la regla del arribo dice de cada una. `TD-488`: la plantilla por omisión es la
        # primera variante por identificador y en `bradycardia` ésa es justamente la que no se ancla, así que la
        # familia entera parecía inservible desde aquí. La pantalla no elige por nadie: ofrece, con el motivo a la
        # vista, y la primera opción sigue siendo la declarada.
        plantillas = cw.templates_of(family)
        etiquetas = {_etiqueta(t): t["case_id"] for t in plantillas}
        elegida = st.selectbox(_t("Template"), list(etiquetas), key="_workshop_template")
        template_id = etiquetas[elegida]
        if not next(t for t in plantillas if t["case_id"] == template_id)["anchors"]:
            st.caption(_t("This template does not anchor, and step 4 says why. Another template of the same family "
                          "may anchor."))
        case_id = st.text_input(_t("Identifier for the draft"), value=f"{family}_workshop_01",
                                key="_workshop_case_id")
        # Que la persona docente PIDIÓ ver un borrador, y nada más. Medido con `AppTest`: colgar el borrador de la
        # pulsación dejaba los pasos 3 y 4 inalcanzables en la página real, porque escribir un valor es un rerun y
        # en un rerun el botón vuelve a valer `False`, así que la sección se truncaba justo antes de modificar. Lo
        # que se recuerda es la PREGUNTA, no el borrador: el borrador se vuelve a derivar, determinista, de lo que
        # los desplegables digan en cada rerun, así que cambiar de programa o de competencia lo rehace.
        if st.button(_t("Build the draft"), key="_workshop_build"):
            st.session_state[ASKED] = True
        if not st.session_state.get(ASKED):
            return None
        try:
            proposal = cp.propose(program, code, training_level=level, family=family)
            draft = cw.generate(proposal, case_id=case_id.strip() or f"{family}_workshop_01", family=family,
                                template_id=template_id)
        except Exception as exc:                              # el taller falla cerrado y dice por qué
            st.error(_t("The draft could not be built: {v0}", v0=str(exc)))
            return None

        st.write(_t("**1 · Generated.** The declarative skeleton, from a declared template."))
        st.caption(_t("Template: {v0}", v0=str((draft.get("template") or {}).get("case_id"))))
        st.json(draft.get("case") or {}, expanded=False)

        reviewed = cw.review(draft)
        st.write(_t("**2 · Reviewed.** What is missing and what was inherited, which are not the same thing."))
        st.dataframe(_rows(_gap_rows(reviewed)), hide_index=True)
        st.dataframe(_rows(_inherited_rows(reviewed, draft)), hide_index=True)

        paths = observable_paths(draft)
        changes = {}
        if paths:
            path = st.selectbox(_t("Value to change"), paths, key="_workshop_path")
            typed = st.text_input(_t("New value"), value="", key="_workshop_value")
            if typed.strip():
                changes[path] = _number_or_text(typed.strip())
        try:
            modified = cw.modify(draft, changes)
        except KeyError as exc:
            st.error(_t("That value is not in the case: {v0}", v0=str(exc)))
            return None
        st.write(_t("**3 · Modified.** Every change, with the value it had before."))
        st.dataframe(_rows(_change_rows(modified)), hide_index=True)

        probed = cw.probe(modified)
        st.write(_t("**4 · Probed.** Whether the shape of the skeleton allows anchoring and running it."))
        if probed["the_skeleton_is_anchorable"]:
            st.success(_t("The skeleton can be anchored. Its narrative is still missing and a person writes it."))
        else:
            st.warning(_t("The skeleton cannot be anchored yet, and this is why."))
            st.dataframe(_rows([{"Why not": text} for text in
                                (list(probed.get("why_the_template_would_not_anchor") or ())
                                 + list(probed.get("changes_that_emptied_a_value") or ())
                                 + list(probed.get("declarative_fields_missing") or ()))]), hide_index=True)
        st.caption(_t("Still to be written by a person: {v0}",
                      v0=", ".join(probed.get("narrative_still_missing") or ()) or _t("nothing")))
        return probed


def _number_or_text(text: str):
    """Un valor escrito a mano se lee como número cuando lo es, y como texto cuando no. No se adivina nada más."""
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        return text
