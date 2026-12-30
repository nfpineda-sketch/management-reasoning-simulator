"""The deterministic Management Trace, on the screen (FD-CT-12, FD-MANDATE-06).

WHAT IT IS. One presentation of ``clinical_trace``: the record of a finalized encounter, read from that
encounter's OWN stored events, shown to the resident in "My encounters" and to a faculty member on the attempt
they are reviewing. No language model takes part -- no call, no key, no provider -- so it is there in the
configuration where the interpretive synthesis is not.

WHAT IT IS NOT. It is not the AI analysis and never stands in for it: the two are labelled apart on the screen,
the synthesis keeps its own section, and this one says in its own caption that it adds nothing to what was
recorded. It assesses nothing, scores nothing, and names no competency.

WHAT IT SHOWS. The decisions of the encounter, in order: the minute, what was ordered and what became of it, what
the resident said they expected, what the encounter then showed, what they said they would reassess, and where the
SIMULATOR -- not the resident -- decided what happened. An absence is shown as the absence it is and never as a
conduct. The technical part of the record (versions, digest, provenance classes) is for the faculty reader and
lives behind one expander: a screen is not a dump of a record.

LANGUAGE. Every word this module writes goes through the reviewed catalog (``screen_language``), so a Spanish
reader reads Spanish. What is STORED is shown as stored: the resident's own words are never translated.
"""
from __future__ import annotations

from typing import Any, Mapping

import streamlit as st

import clinical_trace as ct
from screen_language import rows as _rows, t as _t

#: What the application shows is read with NO profile: a profile's expected effects belong to the development
#: environment that declares them, not to a resident's screen, and without one the record carries no
#: MODEL_DERIVED value at all.
PROFILE = ct.NO_PROFILE

#: Said once, where it cannot be missed: this is the record, not an interpretation of it.
NOTICE = ("The record of this encounter, taken from what the simulator stored. It is not an AI analysis: nothing "
          "here is interpreted, scored or assessed, and an absence is not a shortcoming.")
#: And what the absences mean, in the reader's own terms.
ABSENCE_NOTE = ("\"Not stated\" means the encounter has no words of yours there. It does not mean you did not "
                "think it, and it is not a finding.")
FACULTY_NOTE = ("The same record the resident sees. It adds nothing to the encounter and says of no decision that "
                "it was right or wrong: a reading of it against a curriculum is a separate, declared layer.")
SIMULATOR_NOTE = ("Where the simulator, not the resident, decided what happened. No conduct is read from these "
                  "lines.")
EMPTY = "This encounter has no recorded decisions, so it has no deterministic record."
UNREADABLE = "The stored record of this encounter cannot be read as a Management Trace."


def events_of(record: Mapping | None) -> list:
    """The encounter's own Management Trace turns, as the attempt stored them."""
    session = dict((dict(record or {}).get("payload") or {}).get("session") or {})
    found = session.get("management_trace")
    return [dict(item) for item in found if isinstance(item, Mapping)] if isinstance(found, list) else []


def identifiers_of(record: Mapping | None) -> dict:
    """What the attempt already says about itself. Recorded as given; nothing is inferred."""
    record = dict(record or {})
    payload = dict(record.get("payload") or {})
    session = dict(payload.get("session") or {})
    assignment = dict(session.get("encounter_assignment") or {})
    found = {"attempt_id": record.get("id"), "case_id": session.get("selected_case") or payload.get("case_id"),
             "challenge_id": assignment.get("challenge_id"), "language": session.get("encounter_language")}
    return {key: value for key, value in found.items() if value}


def _framing_responses(record: Mapping | None) -> dict:
    """Lo que el residente contesto a las casillas del encuadre, leido del estado que el intento ya guarda.

    `framing_capture.record` escribe en el ESTADO del encuentro (`st.session_state.state`), que `curriculum_runtime`
    persiste en `payload.session.state`; un encuentro cerrado conserva ademas su copia en `encounter_closed_state`.
    Se leen los dos, en ese orden, y la primera que lleve algo manda: nunca se mezclan. Nunca levanta: un intento sin
    estado es simplemente un encuentro sin respuestas, que NO es una omision del residente.
    """
    session = dict((dict(record or {}).get("payload") or {}).get("session") or {})
    try:
        import framing_capture as fc
        for key in ("state", "encounter_closed_state"):
            found = fc.responses_of(session.get(key))
            if found:
                return found
    except Exception:
        return {}
    return {}


def clinical_context_of(record: Mapping | None) -> dict | None:
    """The authored framing this encounter gave the resident, recovered from the case bank (CT-2, closes R1-07.b1).

    Only the handover impression, and only because it is RECOVERABLE after the fact: the bank indexes it by case
    and the attempt keeps the case, so nothing has to be retained during the encounter to read it later. It is the
    case's own authored sentence, so it enters the record as AUTHORED, like the arrival.

    The recent-case context is deliberately NOT here: it is indexed by cognitive bias and not by case, and the
    attempt that reaches this layer has already had its teaching context stripped, so reading it later would need
    the encounter to retain something it does not retain today. That is a separate decision and it stays open
    (``R2-03.b2``). Never raises: a bank that cannot be read is simply no context.
    """
    nombres = identifiers_of(record) or {}
    case_id, challenge_id = nombres.get("case_id"), nombres.get("challenge_id")
    if not case_id and not challenge_id:
        return None
    impression = recent = ""
    try:
        import encounter_framing as ef
        if case_id:
            impression = (ef.handover_impression_of(case_id) or "").strip()
        if challenge_id:
            recent = (ef.recent_case_context_of(challenge_id) or "").strip()
    except Exception:
        return None
    contexto: dict = {}
    if impression:
        contexto["handover"] = {"interpretation": impression}
    if recent:
        contexto["recent_cases"] = recent
    # Y lo que el RESIDENTE dijo de ese material, que es la otra mitad y vive en el estado que el intento ya guarda
    # (`payload.session.state`, campo `framing_response`). Es el puente que `TD-837` midio que faltaba: hasta hoy
    # ningun modulo de produccion entregaba esta clave, de modo que `framing_use` salia vacio en TODO encuentro
    # aunque la casilla hubiera escrito. No se anade ninguna casilla ni ningun campo: se lee el que ya se escribe.
    # Las dos mitades siguen separadas --el material bajo `handover`/`recent_cases`, la respuesta aqui-- y es
    # `clinical_trace` quien las mantiene en ranuras distintas con procedencias distintas.
    respuestas = _framing_responses(record)
    if respuestas:
        contexto["framing_responses"] = respuestas
    return contexto or None


def trace_of(record: Mapping | None) -> dict | None:
    """The record of this attempt, or None when it has no recorded decision. Never raises."""
    events = events_of(record)
    if not events:
        return None
    trace = ct.read(events, encounter=identifiers_of(record), profile=PROFILE,
                    context=clinical_context_of(record))
    return trace if not ct.problems(trace) else None


def _said(part: Mapping | None, absent: str) -> str:
    """One field of the record as a reader reads it: the words, or the absence, never a code."""
    part = dict(part or {})
    value = part.get("value")
    if value in (None, ct.NOT_EXPRESSED, ct.NOT_RECORDED, "", [], {}):
        return _t(absent)
    text = str(value)
    if part.get("own_words") is False:
        return text + " " + _t("(phrased by the application from your other words)")
    if part.get("how") == "carried":
        return text + " " + _t("(said earlier in this encounter)")
    return text


def _orders(step: Mapping) -> str:
    orders = (step.get("action") or {}).get("orders") or {}
    found = orders.get("value") or []
    if not found:
        text = str(((step.get("action") or {}).get("text") or {}).get("value") or "").strip()
        return text.split("\n")[0] if text else _t("Nothing was recorded for this decision.")
    return "; ".join(str(order.get("order") or "") + ("" if order.get("fate") == "EXECUTED"
                                                      else " · " + _t("not carried out")) for order in found)


def _response(step: Mapping) -> str:
    changes = ((step.get("observed") or {}).get("changes") or {}).get("value") or []
    moved = [f"{item['field']} {item['from']} → {item['to']}" for item in changes if item.get("direction") != "held"]
    if moved:
        return ", ".join(moved)
    if changes:
        return _t("Nothing measured moved.")
    return _t("The encounter recorded no reading to compare.")


def summary_rows(trace: Mapping) -> list:
    """One line per decision: the clinical reading of the record, with no technical field in sight."""
    return [{
        "Minute": step["decision_minute"]["value"],
        "What was ordered": _orders(step),
        "What they said they expected": _said(step.get("expected_by_resident"), "Not stated"),
        "What the encounter showed": _response(step),
        "What they said they would reassess": _said((step.get("reassessment") or {}).get("resident"), "Not stated"),
    } for step in trace.get("steps") or ()]


def _detail(step: Mapping, audience: str) -> None:
    """One decision in full, for a reader who wants to see where every line came from."""
    before = (step.get("state_before") or {}).get("value") or {}
    if before:
        st.caption(_t("At the moment of deciding: ") + ", ".join(f"{key} {value}" for key, value in before.items()))
    # El encuadre que el encuentro dio, cuando el caso lo trae (CT-2). Va ANTES de lo que la persona dijo, porque es
    # lo que recibio, no lo que concluyo, y se rotula como de otra persona para que no se lea como suyo.
    handover = (((step.get("context") or {}).get("handover") or {}).get("interpretation") or {})
    said = str(handover.get("value") or "").strip()
    if said:
        st.caption(_t("Handed over at the door, by another clinician: ") + said)
    reciente = str(((step.get("context") or {}).get("recent_cases") or {}).get("value") or "").strip()
    if reciente:
        st.caption(_t("Earlier in this simulated shift: ") + reciente)
    # Y lo que esta persona dijo que hizo con ese material, separado de el y rotulado como suyo (CT-5).
    for _clave, _etiqueta in (("handover_impression", "You said about the handover: "),
                              ("recent_case_context", "You said about that earlier exposure: ")):
        _dicho = str((((step.get("framing_use") or {}).get(_clave) or {}).get("words") or {}).get("value") or "").strip()
        if _dicho:
            st.caption(_t(_etiqueta) + _dicho)
    st.markdown("**" + _t("Said before acting") + "**")
    st.caption(_t("Working model: ") + _said((step.get("reasoning") or {}).get("problem_representation"),
                                             "Not stated"))
    st.caption(_t("Priority: ") + _said(step.get("priority"), "Not stated"))
    st.caption(_t("Expected effect: ") + _said(step.get("expected_by_resident"), "Not stated"))
    st.caption(_t("Reassessment: ") + _said((step.get("reassessment") or {}).get("resident"), "Not stated"))
    st.markdown("**" + _t("Decided") + "**")
    text = str(((step.get("action") or {}).get("text") or {}).get("value") or "").strip()
    if text:
        st.caption(text.split("\n\n")[0])
    st.caption(_t("Orders: ") + _orders(step))
    st.markdown("**" + _t("What followed") + "**")
    st.caption(_t("Measured: ") + _response(step))
    # Lo que el RESIDENTE dijo que vio, cuando lo dijo. Va DESPUES de lo que el encuentro mostro y rotulado como
    # suyo, porque son dos cosas distintas: que algo cambiara no es que lo viera. Solo se dibuja si hay palabras,
    # asi que con las compuertas de captura apagadas --que es lo normal-- la pantalla no gana ni una linea.
    visto = str(((step.get("observed_by_resident") or {}).get("words") or {}).get("value") or "").strip()
    if visto:
        st.caption(_t("You said you saw, with the response already in front of you: ") + visto)
    sin_orden = str(((step.get("non_intervention") or {}).get("words") or {}).get("value") or "").strip()
    if sin_orden:
        st.caption(_t("You said about ordering nothing this turn: ") + sin_orden)
    events = ((step.get("observed") or {}).get("events") or {}).get("value") or []
    for item in events:
        st.caption("· " + str(item.get("label") or item.get("kind") or ""))
    limits = (step.get("limitations") or {}).get("value") or []
    if limits:
        st.markdown("**" + _t("Recorded by the simulator") + "**")
        st.caption(_t(SIMULATOR_NOTE))
        for item in limits:
            st.caption("· " + str(item.get("detail") or item.get("kind") or ""))
    model = (step.get("expected_by_model") or {}).get("value") or []
    if model and audience == "faculty":
        st.markdown("**" + _t("What the declared model represents for these actions") + "**")
        for item in model:
            st.caption("· " + str(item.get("effect") or ""))


def _kept(record: Mapping | None, context: Mapping | None) -> dict:
    """What is kept with this encounter, and what the code of the day reads. Never raises: a store that cannot
    answer leaves the screen exactly as it was before this contract existed."""
    if not context:
        return {"stored": None, "live": trace_of(record), "successor": False}
    try:
        import clinical_trace_store as store_module
        store = store_module.ClinicalTraceStore(context["store"])
        return store_module.stored_or_live(store, context["token"], record)
    except Exception:                                   # noqa: BLE001 -- a reading, never the evidence
        return {"stored": None, "live": trace_of(record), "successor": False}


def render(record: Mapping | None, *, audience: str = "resident", key: str = "trace",
           heading: bool = True, context: Mapping | None = None) -> dict | None:
    """The deterministic record of one finalized encounter. Returns it, or None when there is none to show.

    With a ``context``, the reading KEPT with this encounter is the one shown, and a newer reading of the same
    evidence is offered beside it, never in its place (FD-CT-16).
    """
    events = events_of(record)
    if not events:
        st.caption(_t(EMPTY))
        return None
    found = _kept(record, context)
    trace = (found["stored"] or {}).get("record") or found["live"]
    if trace is None:
        st.caption(_t(UNREADABLE))
        return None
    if heading:
        st.markdown("**" + _t("Recorded Management Trace") + "**")
    st.caption(_t(NOTICE))
    st.caption(_t(FACULTY_NOTE) if audience == "faculty" else _t(ABSENCE_NOTE))
    if found["stored"] is not None:
        st.caption(_t("This is the record kept with the encounter when it closed."))
    if found["successor"]:
        st.caption(_t("A newer reading of the same evidence exists. It is offered beside this one, never in its "
                      "place."))
    st.dataframe(_rows(summary_rows(trace)), hide_index=True)
    for step in trace.get("steps") or ():
        minute = step["decision_minute"]["value"]
        with st.expander(_t("Decision {v0} · minute {v1}", v0=step["n"], v1="—" if minute is None else minute)):
            _detail(step, audience)
    if audience == "faculty":
        with st.expander(_t("Where each line of this record comes from")):
            st.caption(_t("Record {v0}, version {v1}, {v2} decision(s). Same events, same record: its fingerprint "
                          "is {v3}.", v0=trace["schema"], v1=trace["version"],
                          v2=trace["encounter"]["turns"]["value"], v3=trace["trace_digest"][:12]))
            # The record's own legends are written in the record, in English. They are not echoed here: a
            # Spanish reader reads Spanish, and these say the same thing through the reviewed catalog.
            st.caption("· " + _t("Observed: produced by the runtime of this encounter."))
            st.caption("· " + _t("Said: what the resident typed or answered, and how it reached the record."))
            st.caption("· " + _t("Not recorded: the simulator stored nothing there."))
            st.caption(_t("This record names no competency, milestone or training stage, and says of no decision "
                          "that it was right or wrong."))
    return trace
