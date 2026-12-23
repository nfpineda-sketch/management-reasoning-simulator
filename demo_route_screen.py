"""La pantalla de la ruta de demostración docente: el décimo paso, donde ocurre.

POR QUÉ ES UNA PANTALLA APARTE. El décimo paso —la retroalimentación formativa vinculada al currículo— no cabe en la
pantalla con que una persona docente evalúa a un residente, y no por falta de sitio: la decisión que lo autoriza
(**FD-CURR4-01**) concede demostraciones docentes de desarrollo y dice de sí misma que *no* autoriza leer con ese
marco el encuentro de un residente. La pantalla de evaluación, además, ya descarta los encuentros de desarrollo
antes de llegar al registro. Así que la demostración vive en su propia sección, lee **sólo** encuentros de
desarrollo, y la evaluación de residentes queda exactamente como estaba.

QUÉ HACE. Lista los encuentros de desarrollo terminados, muestra el Management Trace determinista del que se elija
—el mismo que ya se le muestra a quien lo hizo— y, debajo, la lectura curricular de ese registro. Nada más: no
guarda, no evalúa, no asigna y no llama a ningún modelo.

CÓMO SE APAGA. Por omisión no existe: sin `MRS_DEMO_ROUTE_CURRICULAR_READING` la sección no se dibuja, ni vacía ni
con un aviso. Encendida, cada encuentro todavía pasa por las cinco condiciones de `demo_route_feedback.evaluate`, y
un rechazo se nombra en pantalla en vez de quedar en silencio.
"""
from __future__ import annotations

from typing import Mapping, Sequence

import demo_route_feedback as feedback

#: Lo que la sección dice de sí misma, antes de cualquier dato.
HEADING = "Faculty demonstration · development encounters"
WHAT_THIS_SECTION_IS = ("The experimental demonstration route, on development encounters only. No resident's "
                        "encounter is read here, nothing is assessed, and nothing is saved.")
#: Y lo que se dice cuando no hay nada que demostrar, que no es lo mismo que estar apagada.
NONE_YET = "There are no finished development encounters to demonstrate."

#: Por qué un encuentro concreto no puede demostrarse, en las palabras del lector y no en las del código.
WHY_NOT = {
    feedback.NOT_A_DEVELOPMENT_ENCOUNTER: "This is not a development encounter, so it is not read here.",
    feedback.NO_DECLARED_DEMONSTRATION_SCOPE: ("No faculty decision has declared a demonstration scope for this "
                                               "framework."),
    feedback.DOCUMENT_NOT_VERIFIED: "This framework's curricular document was not verified.",
    feedback.NO_TRACE: "This encounter recorded no decisions, so it has no Management Trace to read.",
}


#: La lectura de la ruta de los valores de la cabecera. Es la segunda mitad de lo que el encargo pide —distinguir
#: qué motor genera cada observable— y va DENTRO de la demostración, no en ninguna pantalla del residente.
ROUTE_HEADING = "Which engine produces each value on the bedside header"
ROUTE_CAPTION = ("Measured on a real encounter by its test, not declared here. Four values are painted; of those, "
                 "the pressure is the only one that goes through the provenance view, and even that one is shown "
                 "without an engine mark. The distinction is in the route, not in what the header says.")
ROUTE_COLUMNS = {"card": "Value", "through": "Where it comes from", "says": "What the screen shows"}


def route_rows() -> list:
    """Las filas de la lectura de la ruta, en el orden en que la cabecera las pinta."""
    import demo_route as route
    found = route.screen_route()["cards"]
    return [{ROUTE_COLUMNS["card"]: name,
             ROUTE_COLUMNS["through"]: found[name]["through"],
             ROUTE_COLUMNS["says"]: found[name]["what_the_screen_says"]}
            for name in route.SCREEN_ROUTE]


def development_encounters(attempts: Sequence[Mapping] | None) -> list:
    """Los encuentros de desarrollo terminados, en el orden en que el portal ya los tiene."""
    return [dict(item) for item in (attempts or ())
            if dict(item).get("is_sandbox") and dict(item).get("status") == "completed"]


def render(context: Mapping | None, attempts: Sequence[Mapping] | None, *,
           environ: Mapping[str, str] | None = None) -> dict | None:
    """Dibuja la sección, o no dibuja nada en absoluto. Devuelve la lectura mostrada, si hubo una."""
    import streamlit as st
    from screen_language import rows as _rows, t as _t

    if not feedback.switch_is_on(environ):
        return None
    context = dict(context or {})
    with st.expander(_t(HEADING), expanded=False):
        st.caption(_t(WHAT_THIS_SECTION_IS))
        # La ruta de los valores de la cabecera: no depende de que haya un encuentro que demostrar, porque es una
        # propiedad de la aplicación y no de un intento. Por eso va antes del listado y se dibuja igualmente.
        st.markdown(f"**{_t(ROUTE_HEADING)}**")
        st.caption(_t(ROUTE_CAPTION))
        st.dataframe(_rows(route_rows()), hide_index=True)
        found = development_encounters(attempts)
        if not found:
            st.caption(_t(NONE_YET))
            return None
        st.dataframe(_rows([{"Encounter": item.get("challenge_id"), "Updated": item.get("updated_at")}
                            for item in found]), hide_index=True)
        ids = [item["id"] for item in found]
        key = "_demo_route_encounter"
        if st.session_state.get(key) not in ids:
            st.session_state[key] = ids[0]
        selected = st.selectbox(_t("Development encounter"), ids, key=key,
                               format_func=lambda one: str(dict(
                                   next((item for item in found if item["id"] == one), {})).get("challenge_id") or one))
        record = context["store"].get_attempt(context["token"], selected)
        verdict = feedback.evaluate(record, environ)
        if not verdict["may_run"]:
            for refusal in verdict["refusals"]:
                if refusal in WHY_NOT:
                    st.caption(_t(WHY_NOT[refusal]))
            return None
        import clinical_trace_view
        clinical_trace_view.render(record, audience="faculty", key="demo_route", heading=True, context=context)
        return feedback.render(record, key="demo_route_curricular", context=context, environ=environ)
