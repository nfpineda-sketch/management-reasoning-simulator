"""P10-TP · La página del paquete: UNA ruta por la que una persona docente revisa de una sentada las trayectorias que hoy no tienen ninguna.

CÓMO SE LLEGA. `app.py` hace **una** consulta del entorno. Sin la bandera no se importa nada de aquí y el texto visible del
encuentro es el del árbol base. Nombrada, esta página **sustituye** el tablero de la cuenta docente —como ya hacen el entorno
docente de revisión, el piloto, la revisión de candidatos curriculares y el laboratorio del candidato— y **falla cerrado**.

QUÉ SE VE, EN ESTE ORDEN:

  1. la cabecera: qué es y qué **no** es, con el candidato y su estado de certificación en la primera línea;
  2. el recorrido por grupos de decisión, con la decisión que cada grupo informa;
  3. una pantalla por trayectoria: el paciente —el cuadro clínico completo sobre un solo reloj—, lo que se hizo, lo que la
     sala mostraba al lado y las dos lecturas de la consciencia;
  4. las seis preguntas, **a ciegas**, y el bloqueo irreversible de la primera impresión;
  5. el juicio global y un solo envío;
  6. al final, el resumen técnico, **las limitaciones** y, por trayectoria, **lo que esta revisión NO podría concluir**.

QUÉ NO HACE. No corre ninguna fisiología, no abre ninguna autoridad, no crea intento, no toca la puntuación, no llama a
ninguna IA, no toca la red y **no muestra ningún comparador ni ninguna categoría propuesta antes del bloqueo**.
"""
from __future__ import annotations

import logging
from typing import Any, Mapping

import faculty_gi_review_ui as giu
import faculty_trajectory_review as ftr
import faculty_trajectory_review_ui as tui

from . import (BANNER, FACULTY_ROLES, FLAG, GENERIC_REFUSAL, NOT_AN_AUTHORITY, _in_secrets, _on_cloud, decide)
from . import review

LOG = logging.getLogger(__name__)
DECISION_KEY = "_trajectory_package_decision"
NOTICE_KEY = "_trajectory_package_notice"
RESYNC_KEY = "_trajectory_package_resync"
JUDGING_LABEL = "What this trajectory is for"
PREFIX = "tp"


def gate(st: Any, account_context: Any, accounts: bool, environ: Mapping[str, str] | None = None) -> dict:
    """Evalúa el modo y detiene la página salvo configuración completa **y** cuenta docente. Nunca abre nada."""
    user = ((account_context or {}).get("user") or {})
    role = user.get("role")
    decision = decide(environ, accounts=bool(accounts), role=role, on_cloud=_on_cloud(),
                      in_secrets=_in_secrets(st, FLAG))
    #: La referencia opaca de la cuenta, con la MISMA función que el entorno docente publicado: ni el nombre ni el
    #: identificador de la cuenta llegan a un registro de revisión. Va en la decisión para que la página no vuelva a
    #: mirar el contexto de la cuenta por su cuenta.
    decision["reviewer_ref"] = ftr.reviewer_ref(user.get("id")) if user.get("id") else None
    st.session_state[DECISION_KEY] = dict(decision)
    if not decision["requested"] or decision["enabled"]:
        return decision
    st.title("Trajectory review package")
    st.error("TRAJECTORY REVIEW PACKAGE UNAVAILABLE")
    if str(role or "") in FACULTY_ROLES:
        st.write("No trajectory can be reviewed in this process: the configuration is incomplete or not allowed.")
        for problem in decision["problems"]:
            st.write("• " + str(problem))
    else:
        st.write(GENERIC_REFUSAL)
    st.stop()
    return decision


def _header(st: Any, loaded: Mapping) -> None:
    st.warning(BANNER)
    status = str(loaded.get("candidate_certification_at_lineage") or "UNKNOWN")
    st.write(f"**Candidate:** `{loaded.get('candidate')}` · **certification status at the lineage: {status}** · "
             f"package digest `{str(loaded.get('digest'))[:16]}…` · {len(loaded['order'])} trajectories")
    st.caption(NOT_AN_AUTHORITY)


def _group_of(loaded: Mapping, identifier: str) -> dict:
    for group in loaded["groups"]:
        if identifier in (group.get("trajectories") or ()):
            return group
    return {}


def _navigation(st: Any, loaded: Mapping, prog: Mapping) -> None:
    st.caption(f"{len(prog['submitted'])} / {len(loaded['order'])} reviewed · "
               f"about {prog['estimated_minutes_left']} minutes left")
    for group in loaded["groups"]:
        members = [identifier for identifier in loaded["order"] if identifier in (group.get("trajectories") or ())]
        if not members:
            st.caption(f"· **{group['decision']}** — no trajectory of this package carries what this decision asks "
                       f"for ({', '.join(group.get('asks_for') or ()) or 'nothing'}), so reviewing this package does not inform it.")
            continue
        done = sum(1 for identifier in members if prog["statuses"].get(identifier) == "SUBMITTED")
        st.caption(f"· **{group['decision']}** ({done} / {len(members)}): {group.get('what_a_review_decides') or ''}")


def _case_block(st: Any, view: Mapping, group: Mapping) -> None:
    st.caption(f"{view['banner']} · {view['note']}")
    st.subheader(view["title"])
    st.info(f"**{JUDGING_LABEL}.** {view['purpose']}")
    arrival = ", ".join(f"{key} {value}" for key, value in sorted(view["arrival"].items()))
    st.markdown("**On arrival.** " + arrival)
    if group:
        st.caption(f"This screen belongs to the decision group **{group['decision']}**: "
                   f"{group.get('what_a_review_decides') or ''}")


def _tables(st: Any, view: Mapping) -> None:
    rows = [{"Minute": row.get("minute"), "What was done": row.get("action"),
             "Carried out": "yes" if row.get("executed") else "no", "What the model expects": row.get("expected")}
            for row in view["timeline"]]
    st.markdown("**What was done, turn by turn**")
    st.dataframe(rows, hide_index=True, width="stretch")
    if view["not_reached"]:
        st.warning("A step of this plan never happened: "
                   + "; ".join(str(row.get("step") or row) for row in view["not_reached"]))
    if view["same_course_as"]:
        st.warning(f"This screen records the same course as {view['same_course_as']}.")


def picture(st: Any, view: Mapping, variables) -> None:
    """El cuadro clínico entero: cada hallazgo, un panel bajo otro, sobre un solo reloj. Reutiliza el gráfico ya publicado."""
    drawn = [panel for panel in review.panels({"series": view["series"]}, variables)
             if any(point.get("value") is not None for point in panel["points"])]
    horizon = int(view["boundary"]["minute"])
    for number, panel in enumerate(drawn, 1):
        st.altair_chart(giu.picture_chart(panel, view["markers"], horizon, x_axis=number == len(drawn)),
                        width="stretch")


def _room(st: Any, view: Mapping) -> None:
    rows = []
    for point in view["room"]:
        core, room = dict(point.get("core") or {}), dict(point.get("room") or {})
        line = {"Minute": point.get("minute")}
        for key in sorted(set(core) | set(room)):
            line[f"{key} · room"] = room.get(key, "—")
            line[f"{key} · model"] = core.get(key, "—")
        rows.append(line)
    if rows:
        st.markdown("**What the room showed beside it at each decision point**")
        st.dataframe(rows, hide_index=True, width="stretch")
        st.caption(ftr.COMPARATOR_NOTE)
    if view["consciousness"]:
        st.markdown("**Consciousness, read twice**")
        st.dataframe([{"Minute": point.get("minute"), "Room": point.get("room"),
                       "Shared mechanism": point.get("shared_mechanism")} for point in view["consciousness"]],
                     hide_index=True, width="stretch")


def _questions(st: Any, log: Any, view: Mapping, state: Mapping) -> None:
    sid = view["trajectory_id"]
    for question in view["questions"]:
        key = f"{PREFIX}_{sid}_{question['id']}"
        saved = state["blind"].get(question["id"])
        choices = list(question["choices"])
        st.radio(f"**{question['topic']}** — {question['text']}", choices, key=key,
                 index=choices.index(saved) if saved in choices else None, disabled=state["locked"],
                 on_change=_on_answer, args=(st, log, question["id"], key))
    comment_key = f"{PREFIX}_{sid}_comment"
    st.text_area("Anything you want on the record about this trajectory (optional)", key=comment_key,
                 value=state["blind_comment"] or "", disabled=state["locked"], max_chars=ftr.MAX_COMMENT,
                 on_change=_on_comment, args=(st, log, comment_key))


def _on_answer(st: Any, log: Any, question_id: str, key: str) -> None:
    outcome = log.answer(question_id, st.session_state.get(key))
    if not outcome["ok"]:
        st.session_state[tui.FLASH_KEY] = outcome["why"]


def _on_comment(st: Any, log: Any, key: str) -> None:
    outcome = log.comment(st.session_state.get(key) or "")
    if not outcome["ok"]:
        st.session_state[tui.FLASH_KEY] = outcome["why"]


def _trajectory(st: Any, loaded: Mapping, identifier: str, log: Any) -> None:
    state = log.state()
    if st.session_state.get(RESYNC_KEY) == identifier:
        for key in [key for key in list(st.session_state.keys()) if str(key).startswith(f"{PREFIX}_{identifier}_")]:
            st.session_state.pop(key, None)
        st.session_state.pop(RESYNC_KEY, None)
    flash = st.session_state.pop(tui.FLASH_KEY, None)
    if flash:
        st.error("Not saved: " + str(flash))
    notice = st.session_state.pop(NOTICE_KEY, None)
    if notice:
        st.warning(str(notice))
    if state["status"] == "UNREADABLE":
        st.error("The saved answers for this trajectory cannot be read, so nothing more is recorded for it. "
                 "Tell the person who runs this environment.")
        LOG.warning("unreadable trajectory package review log for %s", identifier)
        return
    view = review.blind_view(loaded["items"][identifier])
    _case_block(st, view, _group_of(loaded, identifier))
    _tables(st, view)
    picture(st, view, loaded["shown_variables"])
    _room(st, view)
    st.divider()
    _questions(st, log, view, state)
    if not state["locked"]:
        st.button("Lock my first impression (this cannot be undone)", key=f"{PREFIX}_{identifier}_lock",
                  on_click=_on_lock, args=(st, log, identifier, [question["id"] for question in view["questions"]], state))
        return
    st.success("Your first impression is locked and cannot be edited.")
    overall = state["overall"]
    choices = list(ftr.OVERALL)
    st.radio("**Overall judgment of this trajectory**", choices, key=f"{PREFIX}_{identifier}_overall",
             index=choices.index(overall) if overall in choices else None, disabled=state["submitted"],
             on_change=_on_overall, args=(st, log, f"{PREFIX}_{identifier}_overall"))
    if not state["submitted"]:
        st.button("Submit this trajectory and move on", key=f"{PREFIX}_{identifier}_submit",
                  on_click=_on_submit, args=(st, log))
    else:
        st.info("Submitted. This trajectory is closed.")


def _on_lock(st: Any, log: Any, identifier: str, required, state: Mapping) -> None:
    stale = [question for question in required
             if st.session_state.get(f"{PREFIX}_{identifier}_{question}") != state["blind"].get(question)]
    if stale:
        st.session_state[RESYNC_KEY] = identifier
        st.session_state[NOTICE_KEY] = ("Nothing was locked: this screen was out of date. It has been reloaded from "
                                        "your saved answers: check them and lock again.")
        return
    outcome = log.lock()
    if not outcome["ok"]:
        st.session_state[tui.FLASH_KEY] = outcome["why"]


def _on_overall(st: Any, log: Any, key: str) -> None:
    outcome = log.set_overall(st.session_state.get(key))
    if not outcome["ok"]:
        st.session_state[tui.FLASH_KEY] = outcome["why"]


def _on_submit(st: Any, log: Any) -> None:
    outcome = log.submit()
    if not outcome["ok"]:
        st.session_state[tui.FLASH_KEY] = outcome["why"]


def _summary(st: Any, store, reviewer: str, loaded: Mapping) -> None:
    summary = review.summarize(store, reviewer, loaded)
    review.write_summary(store, summary)
    st.header("Session summary")
    st.write(f"{summary['reviewed']} of {summary['of']} trajectories reviewed.")
    st.dataframe([{"Trajectory": row["trajectory_id"], "Judgment": row["judgment"]} for row in summary["scenarios"]],
                 hide_index=True, width="stretch")
    st.subheader("Limitations of this package")
    for part in loaded["limitations"]:
        st.markdown(f"- **{part['id']}** — {part['text']}")
    st.subheader("What a review of these trajectories could NOT conclude")
    for identifier in loaded["order"]:
        reasons = loaded["cannot_conclude"].get(identifier) or ()
        if not reasons:
            continue
        st.markdown(f"**{identifier}**")
        for reason in reasons:
            st.markdown(f"- *{reason['id']}* — {reason['text']}")
    if summary["technical_problems"]:
        st.subheader("Technical problems")
        for problem in summary["technical_problems"]:
            st.markdown(f"- {problem}")


def page(st: Any, decision: Mapping) -> None:
    """Dibuja el paquete. `decision` es lo que devolvió `gate`, ya concedido."""
    from pathlib import Path
    st.title("Trajectory review package")
    loaded = review.load()
    if not loaded["ok"]:
        st.error("The sealed package does not verify, so nothing is offered.")
        for problem in loaded["problems"]:
            st.write("• " + str(problem))
        return
    _header(st, loaded)
    reviewer = decision.get("reviewer_ref")
    if not reviewer:
        st.error("This session has no account reference, so no answer could be kept. Sign in again.")
        return
    store = Path(str(decision.get("store_path")))
    logs = {identifier: review.PackageReviewLog(store, reviewer, loaded["items"][identifier],
                                                set_digest=loaded["digest"],
                                                account={"role": decision.get("role")})
            for identifier in loaded["order"]}
    prog = ftr.progress(logs, review.sequence(loaded["order"]))
    _navigation(st, loaded, prog)
    st.divider()
    current = prog["current"]
    if current is None:
        _summary(st, store, reviewer, loaded)
        return
    _trajectory(st, loaded, current, logs[current])
