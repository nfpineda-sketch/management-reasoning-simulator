"""Stage 3B · E4: the GI WHOLE-PICTURE REVIEW page (draws and records; decides nothing).

The same page every faculty trajectory review has -- it REUSES their action table, answer widgets and autosave
callbacks -- for the stage's own set: one trajectory at a time, in this order: what you are judging, the clinical
context, what was done (every turn), THE WHOLE PICTURE (one small panel per finding on a shared clock, with each
intervention marked across all of them), the two readings of consciousness, what the room showed beside the model
at each decision point; then the five questions, Q6 (management meaning) and Q7 (whether the findings read as one
patient), an optional comment, ONE button that LOCKS the first impression, the overall judgment with an optional
comment, ONE submit that moves on, and a completion screen after the last.

WHY A PANEL PER FINDING. The earlier pages draw one chart of three pressure series. This review exists to be
judged as a whole, so every finding is drawn on the same clock, one small panel each, and the interventions are
marked on all of them at once: a reader sees what a treatment did to the patient, not to a variable.

REACHABLE ONLY from the faculty review launcher, for a faculty or administrator account. It imports nothing of the
Phase-3 layer, the engine or the common core; the audit stays out of the page, and nothing is cached in the session.
"""
from __future__ import annotations

import logging
import os
from typing import Any

import faculty_gi_review as fgr
import faculty_trajectory_review as ftr
import faculty_trajectory_review_ui as tui

LOG = logging.getLogger("faculty_gi_review")
VIEW_KEY = "s3b_view"
RESYNC_KEY, NOTICE_KEY = "s3b_resync", "s3b_notice"
SUMMARY_VIEW = "summary"
#: The operator's own switch (a process environment variable; never the Secrets file).
OPERATOR_FLAG, OPERATOR_OPEN = "MRS_FACULTY_STAGE3B_GATE", "off"
GENERIC_REFUSAL = tui.GENERIC_REFUSAL
LOCK_LABEL, NEXT_LABEL, FINISH_LABEL = "LOCK FIRST IMPRESSION", "SUBMIT & NEXT", "SUBMIT & FINISH"
JUDGING_LABEL = "What you are judging"
PANEL_HEIGHT = 120
#: How a row of the figure's one table says what it is: a value of a panel, or an intervention to mark across them.
VALUE_ROW, MARKER_ROW = "value", "marker"
CHART_NOTE = ("Every finding is on the same clock. The dashed vertical lines mark each intervention and cross all of the panels, so a treatment is read against the whole patient. "
              "A flat line is a finding that did not move.")
ROOM_NOTE = ("What the room showed is what a resident would have seen at that minute; what the model says is the development model's own value for the same minute. They are not the same "
             "today, and neither is a reference standard for the other.")
CONSCIOUSNESS_NOTE = ("Two readings of the same minute: the one the room showed, and the one a shared physiological mechanism would give. Neither reaches a resident today. Which of them "
                      "should, is a faculty decision this review feeds.")
EXPECTED_NOTE = ("What the model expects of each action is the development model's own statement, written with the encounter and not after it. The response it actually produced is the figure below: "
                 "the whole patient, every finding on one clock, not one variable at a time.")
LIMITATIONS_HEADING = "CURRENT LIMITATIONS"


def _on_overall_comment(st: Any, log: fgr.Stage3BReviewLog, key: str) -> None:
    text = st.session_state.get(key) or ""
    try:
        outcome = log.overall_comment(text)
    except Exception:
        outcome = {"ok": False, "why": ftr.SAVE_FAILED}
    st.session_state[key + "__refusal"] = None if outcome["ok"] else outcome["why"]


def _header(st: Any, prog: dict, order: list, sid: str) -> None:
    position = [entry["scenario_id"] for entry in order].index(sid) + 1
    done = len(prog["submitted"])
    st.progress(min(1.0, done / max(1, len(order))))
    st.caption(f"Trajectory {position} of {len(order)} · {done} of {len(order)} reviewed · estimated time remaining ≈ {prog['estimated_minutes_left']} min (an estimate, not a measurement)")


def _navigation(st: Any, items: dict, order: list, prog: dict, view: str) -> None:
    for start in range(0, len(order), 5):                                  # four rows of five: twenty trajectories stay readable
        row = order[start:start + 5]
        for number, (column, entry) in enumerate(zip(st.columns(len(row)), row), start + 1):
            identifier, status = entry["scenario_id"], prog["statuses"][entry["scenario_id"]]
            allowed = status == "SUBMITTED" or identifier in prog["enterable"]
            label = ("✓ " if status == "SUBMITTED" else "") + f"{number} · {identifier}"
            if column.button(label, key=f"s3b_nav_{identifier}", disabled=not allowed, type="primary" if identifier == view else "secondary", width="stretch"):
                st.session_state[VIEW_KEY] = identifier
                st.rerun()
    if prog["required_done"]:
        columns = st.columns([1, 4])
        if columns[0].button("Summary", key="s3b_nav_summary", type="primary" if view == SUMMARY_VIEW else "secondary", width="stretch"):
            st.session_state[VIEW_KEY] = SUMMARY_VIEW
            st.rerun()


def _arrival_line(arrival: dict) -> str:
    parts = [f"BP {arrival['sbp']}/{arrival['dbp']} mmHg (MAP {arrival['map']})"]
    for key, label, units in (("hr", "HR", "/min"), ("rr", "RR", "/min"), ("spo2", "SpO₂", "%"), ("hb", "Hb", " g/dL"), ("lactate", "lactate", " mmol/L")):
        if arrival.get(key) is not None:
            parts.append(f"{label} {arrival[key]}{units}")
    if arrival.get("consciousness"):
        parts.append(str(arrival["consciousness"]))
    return "On arrival: " + " · ".join(parts) + "."


def picture_chart(panel: dict, markers: list, horizon: int, *, x_axis: bool = True, x_title: str = "Minutes since arrival"):
    """ONE small panel of the figure: a finding's own trace on the SHARED clock, with every intervention marked on it.

    One chart per finding, drawn one under the other, instead of one faceted figure: every other chart of these reviews
    carries its rows inline in its own spec, which is what the page tests read and what keeps a panel's own vertical
    scale its own. The clock is pinned to the same domain in every panel, so the minutes line up down the column and a
    dashed intervention line falls at the same place in each.
    """
    import altair as alt
    points = [{"minute": point["minute"], "value": point["value"]} for point in panel["points"] if point.get("value") is not None]
    clock = alt.Scale(domain=[0, int(horizon)], nice=False)
    axis = alt.X("minute:Q", title=x_title if x_axis else None, scale=clock, axis=alt.Axis(labels=x_axis, ticks=x_axis))
    line = alt.Chart(alt.Data(values=points)).mark_line(point=False, strokeWidth=2, color="#0072B2").encode(
        x=axis,
        y=alt.Y("value:Q", title=f"{panel['label']} ({panel['units']})", scale=alt.Scale(zero=False)),
        tooltip=[alt.Tooltip("minute:Q", title="Minute"), alt.Tooltip("value:Q", title=panel["label"])])
    layers = [line]
    if markers:
        rules = alt.Chart(alt.Data(values=[{"minute": marker["minute"]} for marker in markers])).mark_rule(
            strokeDash=[2, 3], color="#8a8a8a").encode(x=axis)
        layers.append(rules)
    return alt.layer(*layers).properties(height=PANEL_HEIGHT, width="container")


def picture(st: Any, item: dict, markers: list) -> None:
    """The whole picture: every finding of this scenario, one panel under another on one clock."""
    drawn = [panel for panel in fgr.panels(item) if any(point.get("value") is not None for point in panel["points"])]
    horizon = int(item["boundary"]["minute"])
    for number, panel in enumerate(drawn, 1):
        st.altair_chart(picture_chart(panel, markers, horizon, x_axis=number == len(drawn)), width="stretch")


def _marker_legend(st: Any, view: dict) -> None:
    if not view["markers"]:
        st.caption("No treatment was given in this trajectory.")
        return
    st.caption("Interventions: " + " · ".join(f"minute {marker['minute']}: {marker['label']}" for marker in view["markers"]))


def _timeline_table(st: Any, view: dict) -> None:
    """Every turn with what the model expects of it. The EXPECTED is the trace's own line, already certified; the
    OBSERVED response is the figure below, which is the whole patient and not one variable."""
    rows = [{"#": row["n"], "Minute": row["minute"], "What was done": row["action"],
             "What the encounter did": row["result"], "What the model expects of it": row.get("expected") or "—"}
            for row in view["timeline"]]
    st.dataframe(rows, hide_index=True, width="stretch")


def _plan_block(st: Any, view: dict) -> None:
    """What the plan called for and the encounter never did, and whose course this one repeats.

    Shown WITH the actions and BEFORE the first impression is locked: a reviewer must never judge a trajectory whose
    title promises an order the patient never received. It is not a technical difference between the engines; it is
    part of what was done.
    """
    rows = view.get("not_reached") or ()
    if rows:
        st.markdown("**What the plan called for and never happened**")
        st.markdown("\n".join(f"- *{row['order']}* \u2014 {row['why']}" for row in rows))
    other = view.get("same_course_as")
    if other:
        st.info(f"What is recorded here is the same encounter as {other}: the same actions and the same findings, minute by minute. "
                "It is shown again because the plan that led to it was a different one.")


def _room_table(st: Any, view: dict) -> None:
    rows = []
    for row in view["room"]:
        room, core = dict(row.get("room") or {}), dict(row.get("core") or {})
        line = {"Minute": row["minute"]}
        for key in ("sbp", "hr", "respiratory_rate", "spo2", "crt_s"):
            if key in room or key in core:
                line[f"{fgr.VARIABLE_WORDS.get(key, key)} · room"] = room.get(key, "—")
                line[f"{fgr.VARIABLE_WORDS.get(key, key)} · model"] = core.get(key, "—")
        rows.append(line)
    if not rows:
        return
    st.markdown("**What the room showed, beside the model** · at each decision point")
    st.dataframe(rows, hide_index=True, width="stretch")
    st.caption(ROOM_NOTE)


def _consciousness_line(st: Any, view: dict) -> None:
    """The patient's consciousness, minute by minute, as ONE reading: the same model as every other finding of the
    figure above. The two readings side by side are a technical difference and wait for the lock (FD-E4-01)."""
    rows = [{"Minute": row["minute"], "Consciousness": row.get("shared_mechanism") or row.get("room") or "—"}
            for row in view["consciousness"]]
    if not rows:
        return
    st.markdown("**Consciousness** · minute by minute")
    st.dataframe(rows, hide_index=True, width="stretch")


def _consciousness_table(st: Any, view: dict) -> None:
    rows = [{"Minute": row["minute"], "Room": row.get("room") or "—", "Shared mechanism": row.get("shared_mechanism") or "—"} for row in view["consciousness"]]
    if not rows:
        return
    st.markdown("**Consciousness** · two readings of the same minute")
    st.dataframe(rows, hide_index=True, width="stretch")
    st.caption(CONSCIOUSNESS_NOTE)


def other_modes_held(st: Any, layer: Any, context: Any) -> bool:
    """True while this reviewer has not completed this review, i.e. while the launcher must offer nothing but it. Whatever cannot be decided is HELD. The operator's switch releases it."""
    if os.environ.get(OPERATOR_FLAG, "").strip().lower() == OPERATOR_OPEN:
        return False
    review = layer.review
    user = dict(dict(context or {}).get("user") or {})
    if user.get("role") not in review.FACULTY_ROLES or user.get("id") is None:
        return True
    root = review.review_root()
    loaded = fgr.load_set()
    if root is None or not loaded["ok"]:
        return True
    return not _verified_summary(root, ftr.reviewer_ref(user["id"]), loaded, layer.bundles)["complete"]


def _verified_summary(root: Any, reviewer: str, loaded: dict, bundles: Any) -> dict:
    return fgr.summarize(root, reviewer, loaded["items"], fgr.sequence(loaded["items"]), loaded["digest"], loaded["audit"],
                         loaded["limitations"], loaded["categories"], bundles=bundles)


def _lock(st: Any, log: fgr.Stage3BReviewLog, sid: str, required: list, state: dict) -> None:
    """Lock the first impression ONLY if what this screen shows is what the log holds (the lock is irreversible)."""
    stale = [question for question in required if st.session_state.get(f"s3b_{sid}_{question}") != state["blind"].get(question)]
    comment_key = f"s3b_{sid}_comment"
    differs = (st.session_state.get(comment_key) or "") != state["blind_comment"]
    if stale or differs:
        if not stale and st.session_state.get(comment_key + "__refusal"):
            st.error("The comment in the box is not saved (see the note under it). Rewrite it or clear it, then lock.")
            return
        st.session_state[RESYNC_KEY] = sid
        st.session_state[NOTICE_KEY] = "Nothing was locked: this screen was out of date (an answer was changed in another window). It has been reloaded from your saved answers: check them and lock again."
        st.rerun()
        return
    outcome = log.lock()
    if not outcome["ok"]:
        st.error(outcome["why"])
    else:
        st.rerun()


def _case_block(st: Any, view: dict) -> None:
    st.caption(f"{view['banner']} · {view['note']}")
    st.subheader(view["title"])
    st.info(f"**{JUDGING_LABEL}.** {view['purpose']}")
    st.markdown("**Clinical context.** " + view["context"] + " " + _arrival_line(view["arrival"]))
    st.markdown("**Baseline findings (authored)**")
    st.markdown("\n".join(f"- {fact}" for fact in view["baseline_facts"]))


def _scenario(st: Any, item: dict, log: fgr.Stage3BReviewLog, last: bool) -> None:
    state = log.state()
    sid = item["scenario_id"]
    if st.session_state.get(RESYNC_KEY) == sid:
        for key in [key for key in list(st.session_state.keys()) if str(key).startswith(f"s3b_{sid}_")]:
            st.session_state.pop(key, None)
        st.session_state.pop(RESYNC_KEY, None)
    flash = st.session_state.pop(tui.FLASH_KEY, None)
    if flash:
        st.error("Not saved: " + str(flash))
    notice = st.session_state.pop(NOTICE_KEY, None)
    if notice:
        st.warning(str(notice))
    if state["status"] == "UNREADABLE":
        st.error("The saved answers for this trajectory cannot be read, so nothing more is recorded for it. Tell the person who runs this environment.")
        LOG.warning("unreadable stage 3B review log for %s", sid)
        return
    view = fgr.blind_view(item)
    _case_block(st, view)
    st.markdown("**What was done, and what the model expects of it** · every turn of the encounter, in order")
    _timeline_table(st, view)
    st.caption(EXPECTED_NOTE)
    _plan_block(st, view)
    st.markdown("**The whole picture** · every finding on the same clock")
    picture(st, item, view["markers"])
    st.caption(CHART_NOTE)
    _marker_legend(st, view)
    _consciousness_line(st, view)
    st.warning(f"**Development model boundary · minute {view['boundary']['minute']}.** {view['boundary']['message']}")

    if not state["locked"]:
        st.markdown("**Your first impression** · saved as you go; once you lock it, it cannot be changed")
        for question in view["questions"]:
            key = f"s3b_{sid}_{question['id']}"
            tui._choice(st, key, f"{question['id']} · {question['topic']}: {question['text']}", question["choices"], state["blind"].get(question["id"]), tui._on_answer, (st, log, question["id"], key))
        key = f"s3b_{sid}_comment"
        comment = st.text_area("Optional comment on this trajectory (a short note helps most when a finding does not fit the others)", value=state["blind_comment"], key=key,
                               max_chars=ftr.MAX_COMMENT, on_change=tui._on_comment, args=(st, log, key, False))
        tui._unsaved_comment(st, key, comment, state["blind_comment"])
        _, required = ftr.required_questions(item)
        ready = all(question in state["blind"] for question in required)
        if not ready:
            st.caption("Answer every question above to enable the lock.")
        if st.button(LOCK_LABEL, type="primary", disabled=not ready, key=f"s3b_{sid}_lock"):
            _lock(st, log, sid, required, state)
        return

    with st.expander("Your first impression (locked)", expanded=True):
        for question in view["questions"]:
            st.write(f"{question['topic'].title()}: **{(state['locked_answers'] or {}).get(question['id'], '—')}**")
        if state["locked_comment"]:
            st.write("Comment: " + state["locked_comment"])
        st.caption(f"Locked at {state['locked_at']}")
    # Only now: the two engines side by side. A blind first impression is of the PATIENT; this is a difference
    # between models, and reading it first would decide the impression instead of informing the judgment.
    st.markdown("**Technical differences** · shown only now, after your first impression")
    _consciousness_table(st, view)
    _room_table(st, view)
    if state["submitted"]:
        st.success("This trajectory is submitted. It is shown read-only.")
        st.write(f"Overall: **{state['overall']}**")
        if state["overall_comment"]:
            st.write("Overall comment: " + state["overall_comment"])
        return
    st.markdown("**Overall judgment of this trajectory**")
    key = f"s3b_{sid}_overall"
    tui._choice(st, key, "Overall judgment", list(ftr.OVERALL), state["overall"], tui._on_overall, (st, log, key))
    key = f"s3b_{sid}_overall_comment"
    note = st.text_area("Optional overall comment", value=state["overall_comment"], key=key, max_chars=ftr.MAX_COMMENT, on_change=_on_overall_comment, args=(st, log, key))
    tui._unsaved_comment(st, key, note, state["overall_comment"])
    if st.button(FINISH_LABEL if last else NEXT_LABEL, type="primary", disabled=not state["overall"], key=f"s3b_{sid}_submit"):
        if (st.session_state.get(key) or "") != state["overall_comment"]:
            st.error("The overall comment in the box is not saved (see the note under it). Rewrite it or clear it, then submit.")
            return
        result = log.submit()
        if result.get("ok") or result.get("record_id"):
            st.session_state[VIEW_KEY] = None
            st.rerun()
        else:
            st.error("Your review could not be saved, so nothing moved on: " + str(result.get("why") or "unknown problem") + ".")


def _summary(st: Any, root: Any, summary: dict, loaded: dict, order: list) -> None:
    items = loaded["items"]
    written = fgr.write_summary(root, summary)
    total, reviewed = len(order), len(summary["scenarios_reviewed"])
    if summary["complete"]:
        st.success(f"REVIEW COMPLETE · {reviewed} / {total}")
        st.write(fgr.COMPLETION_NOTE)
    else:
        st.warning(f"{reviewed} / {total} trajectories reviewed so far")
    columns = st.columns(4)
    for column, (choice, label) in zip(columns, (("ACCEPT", "Accept"), ("ACCEPT_WITH_LIMITATION", "Accept with limitation"), ("RECALIBRATE", "Recalibrate"), ("REJECT", "Reject"))):
        column.metric(label, summary["judgments"][choice])
    questions = list(ftr.FIRST_PASS) + [ftr.EXTRA_QUESTIONS[identifier] for identifier in fgr.EXTRA_QUESTIONS]
    rows = []
    for row in summary["scenarios"]:
        line = {"Trajectory": items[row["scenario_id"]]["short"], "Overall": row["overall"],
                **{question["id"]: row["first_pass"].get(question["id"], "—") for question in questions}}
        if summary["complete"]:
            line["Written as (proposal)"] = row.get("proposed_category") or "—"
        rows.append(line)
    st.dataframe(rows, hide_index=True, width="stretch")
    if summary["complete"]:
        st.caption("“Written as” is the category each scripted path was written with: a proposal for your review, shown only now, beside your own Q6 answer.")
        st.markdown(f"**{LIMITATIONS_HEADING}**")
        st.markdown("\n".join(f"- {entry['text']}" for entry in summary["limitations"]))
    st.markdown("**Comments to follow up**")
    if summary["comments"]:
        for comment in summary["comments"]:
            st.write(f"{items[comment['scenario_id']]['short']} ({comment['overall']}, {comment['stage']}): {comment['text']}")
    else:
        st.write("No comments were written.")
    if written["written"]:
        st.caption("The technical session summary was created automatically. The counts above are your own judgments, tabulated; they are not a score and not a clinical validation.")
    else:
        st.error("The technical session summary could not be written. Tell the person who runs this environment.")
    if summary["technical_problems"]:
        st.warning("A technical check found something the person who runs this environment should look at. The trajectories it concerns are not counted above.")
        LOG.warning("stage 3B review summary technical problems: %s", "; ".join(summary["technical_problems"]))


def draw(st: Any, layer: Any, context: Any) -> None:
    """The whole review: header, navigation and the trajectory (or the summary). Faculty/administrator accounts only."""
    review, bundles = layer.review, layer.bundles
    user = dict(dict(context or {}).get("user") or {})
    if user.get("role") not in review.FACULTY_ROLES or user.get("id") is None:
        st.error(GENERIC_REFUSAL)
        return
    root = review.review_root()
    if root is None:
        st.error("The review cannot run: no review store is configured.")
        return
    loaded = fgr.load_set()
    if not loaded["ok"]:
        st.error("The stored trajectories cannot be verified, so no review can start. Tell the person who runs this environment.")
        LOG.warning("stage 3B review set refused: %s", "; ".join(loaded["problems"]))
        return
    items, digest, audit = loaded["items"], loaded["digest"], loaded["audit"]
    reviewer = ftr.reviewer_ref(user["id"])
    order = fgr.sequence(items)
    account = {"role": user.get("role")}
    logs = {entry["scenario_id"]: fgr.Stage3BReviewLog(root, reviewer, items[entry["scenario_id"]], set_digest=digest, audit=audit, bundles=bundles, account=account) for entry in order}
    prog = fgr.progress(logs, order)
    summary = _verified_summary(root, reviewer, loaded, bundles) if prog["required_done"] else None
    st.header("Faculty Trajectory Review")
    st.caption("Whole-picture trajectories · ten management paths · both hemorrhage cases · every finding together")
    view = st.session_state.get(VIEW_KEY)
    if not isinstance(view, str):
        view = None
    if view == SUMMARY_VIEW and prog["required_done"]:
        pass
    elif view not in prog["enterable"]:
        view = SUMMARY_VIEW if (prog["required_done"] and (prog["all_done"] or view is None)) else prog["current"]
    if view is None:
        view = SUMMARY_VIEW
    _navigation(st, items, order, prog, view)
    if view == SUMMARY_VIEW:
        _summary(st, root, summary or _verified_summary(root, reviewer, loaded, bundles), loaded, order)
        return
    _header(st, prog, order, view)
    _scenario(st, items[view], logs[view], last=prog["remaining_required"] <= 1)
