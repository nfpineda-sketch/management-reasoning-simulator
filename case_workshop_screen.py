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
    """El nombre de una plantilla en el desplegable, con lo que la regla dice de ella y sin juzgarla.

    `TD-500`: `anchors` tiene TRES valores, no dos. `True` y `False` son lo que la regla certificada dice; `None` es
    que la regla **no se leyó desde aquí** (`TD-493`: esta pantalla ya no alcanza el núcleo común). Tratar `None`
    como «no se ancla» afirmaba de cada plantilla algo que nadie midió, que es justo el error que `TD-493` quiso
    evitar y que se coló por los dos sitios de esta pantalla. Lo encontró una captura real, no una prueba.
    """
    if plantilla["anchors"] is None:
        return f"{plantilla['case_id']} · {_t('anchoring not read')}"
    return plantilla["case_id"] if plantilla["anchors"] else f"{plantilla['case_id']} · {_t('does not anchor')}"


def _pie_del_anclaje(plantilla) -> str:
    """Lo que la pantalla dice del anclaje de la plantilla elegida, **con su procedencia** (`TD-501`).

    Una lectura sellada no se presenta como una lectura viva: lleva su fecha y el nombre de su registro.
    """
    if plantilla["anchors"] is None:
        return _t("Whether this template anchors was not read from here: this screen does not reach the common "
                  "core. The development harness reads it.")
    sellada = plantilla.get("source") == "SEALED_RECORD"
    fecha = plantilla.get("read_on") or "?"
    if plantilla["anchors"]:
        if sellada:
            return _t("The certified arrival rule anchored this template when it was read on {date}. "
                      "It is a dated reading of a sealed record, not a live one.").format(date=fecha)
        return _t("The certified arrival rule anchors this template.")
    porque = "; ".join(str(item) for item in plantilla.get("why_it_would_not_anchor") or ()) or "?"
    if sellada:
        return _t("The certified arrival rule did not anchor this template when it was read on {date}: {why}. "
                  "It is a dated reading of a sealed record, not a live one.").format(date=fecha, why=porque)
    return _t("The certified arrival rule does not anchor this template: {why}.").format(why=porque)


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
        # `TD-500` y `TD-501`: la pantalla dice lo que la regla dijo, **con su procedencia**, y nunca afirma un
        # veredicto que nadie midió. Los tres casos --sellado, vivo y no leído-- los arma `_pie_del_anclaje`.
        st.caption(_pie_del_anclaje(next(t for t in plantillas if t["case_id"] == template_id)))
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
        st.write(_t("**4 · Probed.** The skeleton's own arrival, anchored and run by the certified common core."))
        if not probed.get("the_arrival_rule_was_read", True):
            # `TD-493`: desde esta pantalla no se alcanza el núcleo común, y decir «no se ancla» sería afirmar algo
            # que nadie midió. Se dice lo que pasa: la regla no se leyó.
            st.info(_t("The certified arrival rule was not read from here, so this step cannot say whether the "
                       "skeleton anchors. The three declarative verbs above are complete; anchoring and running the "
                       "draft against the certified physiology belong to the development harness."))
        elif probed["the_skeleton_is_anchorable"]:
            st.success(_t("The skeleton anchors on its own values. Its narrative is still missing and a person "
                          "writes it."))
        else:
            st.warning(_t("The skeleton cannot be anchored yet, and this is why."))
            # Los motivos del BORRADOR, no los de la plantilla: hasta `TD-491` esta tabla mostraba los de la
            # plantilla, que sí ancla, de modo que un esqueleto sin anclar salía con la tabla vacía.
            st.dataframe(_rows([{"Why not": text} for text in
                                (list(probed.get("why_the_skeleton_itself_would_not_anchor") or ())
                                 + list(probed.get("changes_that_emptied_a_value") or ())
                                 + list(probed.get("declarative_fields_missing") or ()))]), hide_index=True)
        _run_section(st, probed)
        st.caption(_t("Still to be written by a person: {v0}",
                      v0=", ".join(probed.get("narrative_still_missing") or ()) or _t("nothing")))
        return probed


def _figure(value) -> str:
    """Un número como lo lee una persona, y una raya cuando no hay valor. Nunca un número y una palabra en la misma
    columna: `st.dataframe` no puede tipar eso y la tabla entera falla."""
    if value is None:
        return "—"
    number = float(value)
    return str(int(number)) if number == int(number) else f"{number:.1f}"


def _run_section(st, probed) -> None:
    """La corrida real del esqueleto, con lo que corrió y lo que NO, y sin presentarla como más de lo que es."""
    run = dict(probed.get("run") or {})
    if not run.get("it_ran"):
        st.caption(_t("Not run: a case the certified rule does not anchor is not run, and that is the result.")
                   if probed.get("the_arrival_rule_was_read", True) else
                   _t("Not run from here: this screen does not reach the common core."))
        return
    derived = dict(run.get("the_arrival_the_core_derives") or {})
    declared = dict(run.get("the_arrival_the_case_declares") or {})
    not_copied = set(run.get("readings_the_core_does_not_copy_from_the_case") or ())
    # Las dos columnas de valores van como TEXTO: la lectura que el caso no declara --la PAM y la consciencia, que el
    # núcleo deriva siempre-- no tiene número, y una columna que mezcla número y palabra no se puede tipar.
    st.dataframe(_rows([{"Reading": name,
                         "The case declares": _figure(declared.get(name)),
                         "The core derives": _figure(value),
                         # Una lectura que el caso NO declara --la PAM, la consciencia-- no puede ser «el mismo
                         # valor»: no hay con qué compararla, y decir «sí» ahí afirmaría una coincidencia que no
                         # existe. Lo vio una captura real, no una prueba.
                         "Same value": ("—" if declared.get(name) is None else
                                        _t("no") if name in not_copied else _t("yes"))}
                        for name, value in derived.items()]), hide_index=True)
    if run.get("nothing_moved_without_writers"):
        st.caption(_t("Over {v0} minutes nothing moved, and that is correct: no disease writer ran. They are keyed "
                      "by the case in the bank and a draft is not in it yet, so giving it writers would be inventing "
                      "physiology for it. The course of the disease comes when the case enters its family's bank.",
                      v0=str(run.get("minutes"))))
    else:
        st.caption(_t("Something moved over {v0} minutes with no disease writer: that is a finding and not an "
                      "expected result.", v0=str(run.get("minutes"))))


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
