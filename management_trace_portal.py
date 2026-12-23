"""Learner-facing synthesis of frozen evidence after independent reflection."""
from __future__ import annotations

import hashlib
import json

import streamlit as st

from account_store import AccountError
from management_trace_analysis import (
    ManagementTraceAnalysisError, build_analysis_source,
    generate_management_trace_analysis, source_fingerprint,
    accept_management_trace_analysis, usable_analysis, validate_management_trace_analysis,
)
from management_trace_store import ManagementTraceStore
from screen_language import t as _t


def _time(value):
    return f"{float(value):g} min"


def _reference_labels(source):
    labels = {}
    for row in source["timeline"]:
        name = _t("Decision {number}", number=row['decision_number']) if row["decision_number"] else _t("Recorded order")
        labels[row["source_ref"]] = name + " · " + _time(row["decision_time_min"])
    for row in source["reflections"]:
        labels[row["source_ref"]] = _t("Later reflection on {decision}",
                                       decision=labels.get(row["decision_ref"], _t("a recorded decision")))
    for row in source.get("encounter_events", []):
        labels[row["source_ref"]] = _t(str(row.get("kind", "Encounter information")).replace("_", " ").capitalize()) + " · " + _time(row.get("time_min", 0))
    return labels


#: The model's sentences already translated for this reader, from the stored
#: translations only (prose_translation): the screen never pays for a call.
_PROSE = {}


def _claim(claim, labels, correct=None):
    # The screen and the PDF show the same corrected text (2026-09-23). A
    # withheld passage is absent, not shown with a warning (decision B3).
    if not claim:
        return
    text = correct(claim["text"]) if correct else claim["text"]
    st.write(_PROSE.get(text, text))
    st.caption(_t("Evidence:") + " " + "; ".join(labels.get(ref, ref) for ref in claim["evidence_refs"]))


def _trends(source):
    import pandas as pd
    points = []
    for row in source["timeline"]:
        for field, time_field in (("state_before", "decision_time_min"), ("state_after", "response_time_min")):
            values = row[field].get("observable", {})
            point = {"Minute": row[time_field]}
            for key, label in (("hr", "HR"), ("sbp", "SBP"), ("dbp", "DBP"), ("spo2", "SpO₂")):
                value = values.get(key)
                if type(value) in (int, float):
                    point[label] = value
            points.append(point)
    if len(points) < 2:
        return
    frame = pd.DataFrame(points)
    if frame["Minute"].nunique() < 2:
        return
    for column, title, values in zip(st.columns(3), (_t("Heart rate · /min"), _t("Blood pressure · mmHg"), _t("Oxygen saturation · %")),
                                     (("HR",), ("SBP", "DBP"), ("SpO₂",))):
        selected = [key for key in values if key in frame]
        with column:
            st.caption(title)
            if selected:
                st.line_chart(frame, x="Minute", y=selected, height=175)
    st.caption(_t("Values recorded at decision and response times. Lines connect observations; they do not represent continuous measurements."))


def render_management_trace_analysis(payload, *, api_key="", model="gpt-5-mini", context=None,
                                     case_label="", review_completed=False, adaptation_plan=None,
                                     encounter_language=None):
    """Reuse a source-bound analysis; automatic first attempt, explicit retries.

    Caller persists the locked reflection before entering this function. The
    private faculty store is never accessed here. Account analyses are stored
    separately so finalized encounter evidence stays immutable.
    """
    if payload.get("encounter_ended") is not True or payload.get("reflection_locked") is not True:
        return None
    st.subheader(_t("Your Management Trace"))
    try:
        source = build_analysis_source(payload)
        fingerprint = source_fingerprint(payload)
    except ManagementTraceAnalysisError as exc:
        st.info(_t(str(exc)))
        return None
    identity = str(context["user"]["id"]) if context else "shared-session"
    cache_key = "_learner_trace_" + identity + "_" + fingerprint
    store = None
    report = None
    try:
        if context and st.session_state.get("_attempt_id"):
            store = ManagementTraceStore(context["store"])
            # Always recheck the current account and record, including cache hits.
            report = store.get_latest(context["token"], st.session_state["_attempt_id"])
            if report is not None:
                report = accept_management_trace_analysis(report, payload)
        if report is None and store is None and cache_key in st.session_state:
            report = accept_management_trace_analysis(st.session_state[cache_key], payload)
    except (AccountError, ManagementTraceAnalysisError) as exc:
        st.error(_t(str(exc)))
        return None
    attempted = cache_key + "_attempted"
    retry = False
    if report is None and st.session_state.get(attempted):
        st.info(_t("Your analysis was not available. The complete encounter record remains available below."))
        retry = st.button(_t("Retry Management Trace analysis"), key=cache_key + "_retry")
    if report is None and not api_key:
        st.info(_t("AI analysis is not configured for this application. You can still review and download your original encounter record."))
        return None
    if report is None and (retry or not st.session_state.get(attempted)):
        st.session_state[attempted] = True
        try:
            with st.spinner(_t("Connecting your decisions, expectations and observed patient responses...")):
                report = generate_management_trace_analysis(payload, api_key=api_key, model=model)
            if store:
                report = store.save(context["token"], st.session_state["_attempt_id"], report)
            st.session_state[cache_key] = report
        except (ManagementTraceAnalysisError, AccountError) as exc:
            st.error(_t(str(exc)))
            return None
    if report is None:
        return None
    st.session_state[cache_key] = report
    # A format fault in one passage is withheld, not fatal (decision B3).
    report, withheld = usable_analysis(report, payload)
    analysis = report["analysis"]
    if withheld:
        st.warning(_t("Partial analysis: {count} passage(s) were withheld because they broke a "
                      "rule of this report (a number in the prose, or a citation outside what that "
                      "decision may cite). They are listed in the PDF's technical record. "
                      "Your complete encounter record is unaffected.", count=len(withheld)))
    import report_corrections
    import report_presentation
    correct = report_presentation.CorrectionLog(
        report_corrections.for_payload(payload),
        references=report_presentation.reference_labels(payload.get("trace") or [],
                                                        payload.get("encounter_events") or []),
        language="en")
    labels = _reference_labels(source)
    _PROSE.clear()
    import language
    if language.current() != "en" and context:
        # Only what was translated and stored before (a Spanish document asks for it): free, and
        # the English stays the record. What is not there yet is shown in English, and said so.
        try:
            import prose_translation
            from management_trace_report import _all_claims
            texts = ([correct(claim["text"]) for claim in _all_claims(analysis)]
                     + [moment["title"] for moment in analysis.get("pivotal_decisions") or []])
            _PROSE.update(prose_translation.ProseTranslations(context["store"]).known(texts, language.current()))
            if len(_PROSE) < len(set(texts)):
                st.caption(_t("The AI reasoning is shown in English; the Spanish PDF of your Management Trace translates it."))
        except Exception:
            _PROSE.clear()
    st.caption(_t("AI interpretation of your recorded encounter · your original decisions and locked reflection are preserved."))
    _claim(analysis["overview"], labels, correct)
    _trends(source)
    _claim(analysis["trajectory"], labels, correct)
    indexed = {row["source_ref"]: row for row in source["timeline"]}
    for moment in analysis["pivotal_decisions"]:
        event = indexed[moment["decision_ref"]]
        with st.container(border=True):
            st.caption(labels[moment["decision_ref"]] + " → " + _time(event["response_time_min"]))
            st.markdown("**" + _PROSE.get(moment["title"], moment["title"]) + "**")
            left, right = st.columns(2)
            with left:
                st.markdown("**" + _t('Your recorded reasoning') + "**")
                reasoning = event["recorded_reasoning"]
                st.write(reasoning.get("problem_representation") or _t("A working model was not explicitly recorded."))
                if reasoning.get("management_priority"):
                    st.write(_t("Priority:") + " " + reasoning["management_priority"])
                st.markdown("**" + _t('What you expected') + "**")
                st.write(reasoning.get("expected_effect") or _t("No explicit expectation was recorded."))
            with right:
                st.markdown("**" + _t('AI interpretation') + "**")
                _claim(moment["interpretation"], labels, correct)
                st.markdown("**" + _t('Expectation and observed response') + "**")
                _claim(moment["expected_vs_observed"], labels, correct)
            st.markdown("**" + _t('How your management evolved') + "**")
            _claim(moment["adaptation"], labels, correct)
            if moment["reflection_insight"]:
                with st.expander(_t("Your later reflection")):
                    _claim(moment["reflection_insight"], labels, correct)
            with st.expander(_t("Recorded order and patient response")):
                st.markdown("**" + _t('Order as entered') + "**")
                st.write(event["learner_input"])
                st.markdown("**" + _t('Executed actions') + "**")
                for action in event["executed_actions"]:
                    title = action.get("label") or action.get("agent") or str(action.get("type", "Intervention")).replace("_", " ")
                    details = []
                    for field, unit in (("dose_mg", "mg"), ("dose_g", "g"), ("volume_ml", "mL"),
                                        ("flow_lpm", "L/min"), ("rate_mcg_min", "mcg/min")):
                        if field in action:
                            details.append(str(action[field]) + " " + unit)
                    if action.get("route"):
                        details.append(str(action["route"]))
                    if "time_min" in action:
                        details.append(_time(action["time_min"]))
                    import language
                    st.write(language.say(str(title)) + (" · " + " · ".join(details) if details else ""))
                rows = []
                before = event["state_before"].get("observable", {})
                after = event["state_after"].get("observable", {})
                import language
                for field, label in (("hr", "Heart rate"), ("sbp", "Systolic BP"), ("spo2", "SpO₂"),
                                     ("respiratory_rate", "Respiratory rate"), ("mental_status", "Mental status"),
                                     ("crt", "Capillary refill")):
                    if field in before or field in after:
                        rows.append({_t("Observation"): _t(label),
                                     _t("Before"): language.observed_value(str(before.get(field, "—"))),
                                     _t("After"): language.observed_value(str(after.get(field, "—")))})
                st.dataframe(rows, hide_index=True, use_container_width=True)
    left, right = st.columns(2)
    with left:
        st.markdown("**" + _t('Patterns to retain') + "**")
        for claim in analysis["strengths"]:
            _claim(claim, labels, correct)
        if not analysis["strengths"]:
            st.write(_t("No additional evidence-supported pattern was identified."))
    with right:
        st.markdown("**" + _t('Questions for your next encounter') + "**")
        for claim in analysis["questions"]:
            _claim(claim, labels, correct)
    from management_trace_report import RENDERER_VERSION, render_management_trace_pdf
    # Written in the language the encounter was played in, unless its reader
    # chooses the other (faculty, 2026-09-26).
    import document_language
    written_in = document_language.choose(
        cache_key + "_language", {document_language.FIELD: encounter_language})
    import prose_translation
    # Opening this review reads stored translations only; its reader asks for the rest
    # (TD-41, 2026-09-29).
    document_key = f"trace:{identity}:{fingerprint}:{written_in}"
    pdf_key = cache_key + "_pdf_" + hashlib.sha256(json.dumps(
        [report, adaptation_plan, bool(review_completed), case_label, RENDERER_VERSION, written_in,
         prose_translation.generation(document_key)],
        sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    if pdf_key not in st.session_state:
        translation = prose_translation.for_page(context, document_key)
        st.session_state[pdf_key] = render_management_trace_pdf(
            report, payload, case_label=case_label,
            review_completed=review_completed, adaptation_plan=adaptation_plan,
            language=written_in, translate=translation,
        )
        st.session_state[cache_key + "_translation_" + pdf_key[-64:]] = translation.status
    st.download_button(_t("Download Management Trace PDF"), st.session_state[pdf_key],
                       file_name="management_trace_v0.17.0.pdf", mime="application/pdf",
                       type="primary", key=cache_key + "_download")
    prose_translation.offer(st.session_state.get(cache_key + "_translation_" + pdf_key[-64:]), document_key,
                            widget_key=cache_key + "_translate")
    return report
