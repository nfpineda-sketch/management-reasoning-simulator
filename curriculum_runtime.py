"""Streamlit orchestration; private encounter records never go to learner widgets."""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import os
import secrets

import streamlit as st

from account_store import AccountError
from curriculum import CHALLENGES, assign_challenge, evidence_summary
from encounter_generator import generate_encounter
from generation_progress import encounter_preparation
from scene_preparation import ScenePreparation
from image_bank_portal import render_image_bank
from case_text_portal import render_case_text_review
from rubric_text_portal import render_rubric_text_review
from progress_portal import render_progress_dashboard, render_attempt_assessment
from faculty_portal import render_faculty_analysis
from faculty_cohort import render_cohort, render_resident_evidence
from screen_language import rows as _rows, t as _t

RUNTIME_VERSION = "0.24.13"
PAYLOAD_VERSION = "mrs_attempt_v1"
SESSION_FIELDS = (
    "started", "selected_case", "state", "events", "history", "management_trace",
    "encounter_ended", "encounter_closed_trace", "encounter_closed_state", "encounter_closed_events",
    "encounter_closed_time_min", "review_prompts", "decision_review", "adaptation_plan",
    "adaptation_plan_user_edited", "review_completed", "review_stage", "active_review_index",
    "active_comparison_index", "review_autosave_revision", "expert_comparison_unlocked",
    "precomparison_decision_review", "expert_comparison_responses", "attempt_number",
    "carry_forward_plan", "prior_attempt_summary", "prior_attempt_record", "last_parse",
    "rng_counter", "pending_action", "pending_bundle", "pending_reasoning",
    "reasoning_gate_counter", "last_executed_action", "encounter_assignment",
    # The encounter's AI budget travels with it: resuming an encounter is not a
    # new encounter, and until 2026-09-24 it quietly granted a fresh budget.
    "ai_calls_spent", "ai_call_ledger",
    # How the encounter ended, as the resident said it ended (decision 9).
    "encounter_close", "close_pending",
    # The language it was played in, fixed when it starts: its documents are
    # written in it unless their reader chooses the other (document_language).
    "encounter_language",
    # Every order with its fate (Phase 0, 0A, 2026-10-06), and every submission received
    # (Phase 0, 0D): they travel with the encounter, so a resumed one keeps them.
    "order_ledger", "submission_log",
    # Phase 3 (P3-251): the authority-SESSION record travels with the encounter (it exists only when a development authority experiment ran), so a reopened encounter whose experiment
    # became invalid stays stopped instead of silently continuing on the legacy engine.
    "phase3_authority_session",
)


def _secret(name, default=""):
    import os
    try:
        value = st.secrets.get(name, "")
    except Exception:
        value = ""
    from offline_cases import withhold
    return withhold(name, str(value or os.environ.get(name, default) or "").strip())


def _payload():
    result = {"schema_version": PAYLOAD_VERSION,
              "session": {key: deepcopy(st.session_state[key]) for key in SESSION_FIELDS if key in st.session_state}}
    result["evidence"] = evidence_summary(result)
    return result


def save_session(context, status=None):
    if not context or not st.session_state.get("_attempt_id"):
        return
    if st.session_state.get("_attempt_status") == "completed":
        return  # Finalized reviews are displayed read-only; the frozen evidence stays intact.
    # The write and the record of the revision it made go together (Phase 0, 0D): a click
    # arriving meanwhile cannot stop the run between them and leave this session one
    # revision behind its own save, which the next save would take for another session's.
    from submission_guard import atomic
    exc = atomic(write_session, context, status)
    if exc is not None:
        st.error(_t(str(exc)))
        st.info(_t("Your current work remains in this browser session. Resolve the save problem before continuing. If another tab changed this attempt, reopen it from your dashboard."))
        if st.button(_t("Retry save"), key="retry_attempt_save"):
            st.rerun()
        if st.button(_t("Discard this tab's unsaved changes and reopen dashboard"), key="discard_unsaved_attempt"):
            st.session_state.clear()
            st.session_state["_account_token"] = context["token"]
            st.session_state["_account_user_id"] = context["user"]["id"]
            st.rerun()
        st.stop()


#: What ``write_session`` returns when there is no open encounter to write. No screen shows it:
#: the callers that can reach it (the write-ahead, Phase 0 0D) only learn that nothing was written.
NO_OPEN_ENCOUNTER = AccountError("no_open_encounter")


def write_session(context, status=None):
    """Write the encounter and record the revision; the store's refusal is returned."""
    if not context or not st.session_state.get("_attempt_id") or \
            st.session_state.get("_attempt_status") == "completed":
        return NO_OPEN_ENCOUNTER
    payload = _payload()
    status = status or ("completed" if st.session_state.get("review_completed") else "active")
    digest = hashlib.sha256(json.dumps([payload, status], sort_keys=True).encode()).hexdigest()
    if digest == st.session_state.get("_saved_digest"):
        return None
    try:
        revision = context["store"].save_attempt(
            context["token"], st.session_state["_attempt_id"], payload, status,
            expected_revision=st.session_state.get("_attempt_revision", 0),
        )
    except AccountError as exc:
        return exc
    st.session_state["_attempt_revision"] = revision
    st.session_state["_attempt_status"] = status
    st.session_state["_saved_digest"] = digest
    if status == "completed":
        _keep_representation(context)
    return None


def _keep_representation(context):
    """Keep the deterministic reading of this encounter the moment its evidence becomes final (FD-CT-17).

    Best effort ON PURPOSE: a representation is a reading of the evidence and never the evidence itself, so a
    store that cannot write it must not stop an encounter from closing. If it is not kept, the encounter is read
    with the code of the day, exactly as before this contract existed.
    """
    try:
        from clinical_trace_store import ClinicalTraceStore
        ClinicalTraceStore(context["store"]).record(context["token"], st.session_state["_attempt_id"])
    except Exception:                                   # noqa: BLE001 -- see the docstring: never the evidence
        return


def restore_attempt(context, record, reset_session):
    # Re-fetch through the authorization boundary, never trust a UI record.
    record = context["store"].get_attempt(context["token"], record["id"])
    if not record:
        raise AccountError("This encounter is unavailable.")
    if record["user_id"] != context["user"]["id"]:
        raise AccountError("You can resume only your own encounters.")
    payload = record.get("payload") or {}
    if payload and payload.get("schema_version") != PAYLOAD_VERSION:
        raise AccountError("This encounter was saved by an incompatible version.")
    reset_session()
    for key in list(st.session_state):
        if str(key).startswith(("decision_review__", "adaptation_plan__", "expert_comparison__")):
            del st.session_state[key]
    for key, value in (payload.get("session") or {}).items():
        if key in SESSION_FIELDS:
            st.session_state[key] = deepcopy(value)
    if not payload.get("session"):
        encounter = record["encounter"]
        st.session_state.state = deepcopy(encounter["state"])
        st.session_state.started = True
        # A new encounter's language is the one on screen as it starts, fixed until
        # it closes (faculty, 2026-09-27; document_language).
        import language
        st.session_state.encounter_language = language.current()
        st.session_state.events = [{"kind": "presentation", "text": encounter["presentation"], "time": 0}]
        st.session_state.encounter_assignment = encounter.get("assignment", {})
        # reset_session() leaves the picker's default challenge here; the
        # encounter's own challenge is what its record, its Management Trace
        # and the faculty brief's source must name.
        st.session_state.selected_case = record.get("challenge_id") or st.session_state.get("selected_case")
    st.session_state["_attempt_id"] = record["id"]
    st.session_state["_attempt_revision"] = record["revision"]
    st.session_state["_attempt_status"] = record["status"]
    if payload.get("session"):
        st.session_state["_saved_digest"] = hashlib.sha256(
            json.dumps([_payload(), record["status"]], sort_keys=True).encode()
        ).hexdigest()
    else:
        st.session_state.pop("_saved_digest", None)


#: `TD-440`: el interruptor del operador que hace a la PÁGINA pasar por la misma barrera que la tienda. Apagado por
#: omisión, y apagado la página se comporta **exactamente** como antes: ésa es la condición del apartado 5 del
#: mandato —interfaces reversibles que preservan el comportamiento vigente cuando están desactivadas—.
SINGLE_ACTIVE_ATTEMPT_BARRIER = "MRS_SINGLE_ACTIVE_ATTEMPT_BARRIER"
#: El mismo texto que `AccountStore.create_attempt` levanta cuando el invariante está roto. Está **copiado a
#: propósito y no importado**: la tienda lo levanta dentro de una transacción y aquí no hay transacción ninguna, así
#: que importarlo ataría esta capa a la firma de aquélla. Una prueba comprueba que los dos textos coinciden.
MORE_THAN_ONE_OPEN = ("Your account has more than one open encounter, which should not be possible. "
                      "Ask a faculty member to close the extra one before continuing.")


def active_attempt_of(own):
    """El intento activo de esta cuenta, elegido **en un solo sitio** y no en dos.

    `TD-440` midió que la página elegía el activo en dos lugares con `next(...)` sobre `list_attempts` —que ordena
    por `updated_at DESC, id`—, mientras la tienda, llamada en el mismo momento, **rehúsa** elegir cuando hay más de
    uno y ordena por `created_at, id`. Con el invariante roto, la página reanudaba el más recientemente actualizado
    **en silencio**, que es justo lo que el mandato de aquella reparación prohibía hacer en la tienda.

    Aquí la elección es una sola, y con el interruptor del operador encendido la página **no elige**: dice lo mismo
    que la tienda. Apagado —lo que hay por omisión— devuelve el primero de `own`, que es bit a bit lo que devolvía
    `next((a for a in own if a["status"] == "active"), None)`.
    """
    activos = [item for item in own if item["status"] == "active"]
    if len(activos) > 1 and str(os.environ.get(SINGLE_ACTIVE_ATTEMPT_BARRIER, "") or "").strip():
        raise AccountError(MORE_THAN_ONE_OPEN)
    return activos[0] if activos else None


def start_encounter(context, initial_state, reset_session, faculty_choice=None, adaptation_plan=None, prior_record=None,
                    review_case=None, pinned_variant=None, review_scenario=None):
    store, token, user = context["store"], context["token"], context["user"]
    attempts = store.list_attempts(token)
    own = [a for a in attempts if a["user_id"] == user["id"]]
    active = active_attempt_of(own)
    if str(os.environ.get("MRS_FACULTY_DEVELOPMENT_REVIEW", "") or "").strip():
        # The controlled faculty development review names ONE way to start an encounter: the review launcher, with a pinned authored case. Every other path (the repeat-attempt button, a direct call)
        # and every resumption of an unfinished attempt is refused here, at the single place that starts encounters (P3-288 review, B2; FD-FAC-08: the review environment never resumes).
        if not pinned_variant:
            raise AccountError("The faculty development review starts only its scripted encounters, from the review launcher.")
        if active:
            raise AccountError("The faculty development review does not resume an unfinished encounter: abandon it first.")
    if active:
        restore_attempt(context, active, reset_session)
        return
    seed = secrets.randbelow(2**31)
    directive = None
    if user["role"] in {"faculty", "admin"}:
        if faculty_choice not in CHALLENGES:
            raise AccountError("Choose an implemented faculty challenge.")
        assignment = {"challenge_id": faculty_choice, "reason": "faculty_sandbox", "assignment_seed": seed}
        if review_case:
            # A catalogue configuration opened for clinical review (2026-09-25).
            # Only staff reach this branch; a resident's launch never does.
            review = review_options(faculty_choice)
            if review_case not in review:
                raise AccountError("That case cannot be opened for review under this challenge.")
            assignment["review_case"] = review_case
        if pinned_variant:
            # The controlled faculty development review (Phase 3): an authored bank case pinned by id, no generation, no paid picture. Only staff reach this branch.
            assignment["pinned_variant"] = pinned_variant
            if review_scenario:
                assignment["faculty_review_scenario"] = review_scenario
    elif (directive := _waiting_directive(context)) is not None:
        # A faculty member chose this resident's next case, and said why
        # (encounter_directives). The curriculum's rule is not consulted. The
        # reason stays in the staff-only directive history, which this
        # assignment points to: it may name the diagnosis or what the case
        # teaches, and this record is the resident's (decision 14, 2026-09-25).
        assignment = {"challenge_id": directive["challenge_id"], "reason": "faculty_directed",
                      "variant_id": directive["variant_id"], "directed_by": directive["directed_by"],
                      "directive_id": directive["id"],
                      "assignment_seed": seed, "competence_decision": "Not assessed automatically"}
    else:
        # What this resident has never been placed in, computed here and passed
        # in, so that curriculum.py keeps knowing nothing about the rubric. It
        # breaks a tie between candidates the curriculum already chose.
        import challenge_targeting
        assignment = assign_challenge(user["training_year"], own, seed,
                                      challenge_targeting.unmet(own, CHALLENGES))
    from offline_cases import launch_options
    # Who is starting it decides whether it may pay a provider (MRS_PAID_GENERATION,
    # faculty decision B1) and whether the AI may write the case freely, which
    # stays in the administrator's sandbox for now (MRS_FREE_GENERATION,
    # 2026-09-25). Without the role an administrator was refused too.
    generation, scene_key = launch_options(_secret("OPENAI_API_KEY"), user.get("role"))
    if directive is not None:
        # The chosen authored case, as the bank has it: no generation and no
        # selection request. The patient's picture is prepared as for any case.
        generation = {"generation_mode": "authored", "variant_id": directive["variant_id"], "api_key": ""}
    elif assignment.get("pinned_variant"):
        generation = {"generation_mode": "authored", "variant_id": assignment["pinned_variant"], "api_key": ""}
        scene_key = ""
    elif assignment.get("review_case"):
        # Opened for review: the configuration as the catalogue builds it, with
        # no generation and no paid picture.
        generation = {"generation_mode": "authored", "variant_id": assignment["review_case"], "api_key": "",
                      "allow_review_candidates": True}
        scene_key = ""
    import image_scene
    if image_scene.enabled(context):
        # The room asks the image bank for the arrival photograph itself; a session-only
        # picture prepared here would be paid for and then thrown away (2026-09-26).
        scene_key = ""
    with ScenePreparation(scene_key,
                          _secret("MRS_IMAGE_MODEL", "gpt-image-1.5"),
                          _secret("MRS_IMAGE_REVIEW_MODEL", "gpt-5-mini")) as scene:
        with encounter_preparation(st) as progress:
            encounter = generate_encounter(
                assignment["challenge_id"], initial_state,
                model=_secret("MRS_GENERATOR_MODEL", _secret("OPENAI_MODEL", "gpt-5-mini")), seed=seed,
                review_model=_secret("MRS_GENERATOR_REVIEW_MODEL") or None,
                progress=progress, on_case_compiled=scene.on_case_compiled, **generation,
            )
        st.session_state.pop("_case_generation_failure", None)
        encounter["assignment"] = {**assignment, "code_version": code_version(),
                                   "runtime_version": RUNTIME_VERSION}
        # What this encounter will be judged against, frozen now with the
        # versions that produced it (faculty, 2026-09-25). Written once with
        # the encounter; nothing updates it afterwards (evaluation_basis).
        import evaluation_basis
        spec = encounter.get("spec") or (encounter.get("state") or {}).get("encounter_spec") or {}
        encounter["evaluation_basis"] = evaluation_basis.freeze(
            (spec.get("clinical_case") or {}).get("id") or "", spec=spec, code_version=code_version())
        # Prepared for the later stages (repetition and comparison), not used
        # to choose anything yet: why this encounter exists and what this
        # person had already met (faculty instruction of 2026-09-25, point 10).
        encounter["assignment"]["purpose"] = "practice"
        encounter["assignment"]["exposure"] = prior_exposure(own, encounter["evaluation_basis"])
        consume = {}
        if directive is not None:
            # Written and consumed in one transaction (I-F09, cycle 10): no encounter
            # without its directive used, no directive used without its encounter.
            from encounter_directives import DirectiveStore
            consume = {"then": DirectiveStore(store).consumer(directive["id"])}
        attempt_id = store.create_attempt(token, assignment["challenge_id"], encounter, user["role"] != "resident",
                                          **consume)
        record = store.get_attempt(token, attempt_id)
        restore_attempt(context, record, reset_session)
        st.session_state.attempt_number = 1 + sum(a["status"] == "completed" for a in own)
        st.session_state.carry_forward_plan = deepcopy(adaptation_plan or {})
        st.session_state.prior_attempt_record = deepcopy(prior_record)
        save_session(context)
        scene.adopt(st.session_state, st.session_state.state, attempt_id)


def start_pilot_encounter(context, initial_state, reset_session, case_id):
    """P3-524 (FD-PILOT-08): the controlled development pilot's ONE way to start an encounter (``gi_pilot``).

    The pinned authored case, no generation, no picture, no AI -- and NO attempt in the participant's account: the encounter reaches no progress, portfolio, rubric or
    evaluation surface, and ``save_session`` (which needs an attempt) writes nothing. Its only durable record is the pilot's own (``gi_pilot.PilotStore``). A refresh or a
    restart therefore never resumes it (fails closed; the pilot record shows it interrupted)."""
    import gi_pilot
    if case_id not in gi_pilot.PILOT_CASES:
        raise AccountError("Only the development pilot's case can be started here.")
    if not context or not context.get("user"):
        raise AccountError("The development pilot needs an individual account.")
    seed = secrets.randbelow(2**31)
    with encounter_preparation(st) as progress:
        encounter = generate_encounter(gi_pilot.CHALLENGE_ID, initial_state, api_key="", model="", seed=seed, variant_id=case_id, generation_mode="authored",
                                       review_model=None, progress=progress)
    reset_session()
    for key in ("_attempt_id", "_attempt_revision", "_attempt_status", "_saved_digest"):
        st.session_state.pop(key, None)
    st.session_state.state = deepcopy(encounter["state"])
    st.session_state.started = True
    import language
    st.session_state.encounter_language = "en"        # the development pilot is presented in English only (TD-165; P3-531 F1)
    st.session_state.events = [{"kind": "presentation", "text": encounter["presentation"], "time": 0}]
    st.session_state.encounter_assignment = {"challenge_id": gi_pilot.CHALLENGE_ID, "reason": gi_pilot.ASSIGNMENT_REASON, "pinned_variant": case_id, "assignment_seed": seed,
                                             "purpose": "development_pilot", "code_version": code_version(), "runtime_version": RUNTIME_VERSION}
    st.session_state.selected_case = gi_pilot.CHALLENGE_ID
    return encounter


_CODE_VERSION = None


def code_version():
    """The commit this deployment runs, recorded with every encounter it launches.

    ``MRS_CODE_VERSION`` when the deployment sets it, otherwise the checkout's
    own HEAD, otherwise "unknown". The synthetic batch of 2026-09-24 has to say
    which code produced each encounter, and a version number in a page title
    does not survive into the record.
    """
    global _CODE_VERSION
    if _CODE_VERSION is None:
        import os
        import subprocess
        value = os.environ.get("MRS_CODE_VERSION", "").strip()
        if not value:
            try:
                value = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"],
                                       capture_output=True, text=True, timeout=5,
                                       cwd=os.path.dirname(os.path.abspath(__file__))).stdout.strip()
            except (OSError, subprocess.SubprocessError):
                value = ""
        _CODE_VERSION = value or "unknown"
    return _CODE_VERSION


def prior_exposure(attempts, basis):
    """What this account had already been placed in, when this encounter starts.

    Completed encounters of the same case, and of the same clinical situation
    (the catalogue signature: the decision-relevant conditions, not the
    surface), whether or not they were sandbox runs, each counted apart. A
    record saved before signatures existed counts only by its case. A count,
    never a judgement: whether a repeat was deliberate, and whether two
    encounters can be compared, are later decisions that also weigh the help
    declared and how the encounter was run.
    """
    case_id = basis.get("case_id")
    signature = ((basis.get("versions") or {}).get("catalog") or {}).get("signature")
    same_case, same_signature = [], []
    for attempt in attempts or ():
        if attempt.get("status") != "completed":
            continue
        encounter = attempt.get("encounter") or {}
        earlier = encounter.get("evaluation_basis") or {}
        earlier_case = earlier.get("case_id") or (((encounter.get("state") or {}).get("encounter_spec") or {})
                                                  .get("clinical_case") or {}).get("id")
        earlier_signature = ((earlier.get("versions") or {}).get("catalog") or {}).get("signature")
        row = {"attempt_id": attempt.get("id"), "sandbox": bool(attempt.get("is_sandbox"))}
        if case_id and earlier_case == case_id:
            same_case.append(row)
        if signature and earlier_signature == signature:
            same_signature.append(row)
    return {"same_case": same_case, "same_signature": same_signature, "signature": signature}


def review_options(challenge_id):
    """The catalogue configurations a faculty member can open for review under a challenge.

    {configuration_id: label}. The bank cases the catalogue expresses and the
    compositions awaiting review, for the challenges whose families the
    catalogue covers. Never shown to a resident, never in a resident's selection.
    """
    import hypoglycemia_catalog
    challenge = CHALLENGES.get(challenge_id) or {}
    if hypoglycemia_catalog.FAMILY not in (challenge.get("families") or ()):
        return {}
    options = {}
    for configuration in hypoglycemia_catalog.configurations():
        axes = configuration["axes"]
        label = " · ".join(hypoglycemia_catalog.AXES[axis]["values"][axes[axis]]["es"]
                           for axis in ("mechanism", "iv_access", "severity"))
        origin = "banco" if configuration["origin"] == "bank" else "en revisión"
        options[configuration["id"]] = f"{label} ({origin})"
    return options


_REVIEW_STATES = {"not_reviewed": "Not reviewed", "reviewed": "Reviewed (approved)",
                  "review_outdated": "Review outdated", "reviewed_changes_requested": "Changes requested",
                  "reviewed_rejected": "Rejected"}


def _render_catalog_review(context):
    """Faculty only: where each configuration stands, and the one action that reviews it."""
    from catalog_reviews import CatalogReviewStore
    store, token = context["store"], context["token"]
    with st.expander(_t("Clinical review of the hypoglycemia catalogue (faculty)")):
        st.caption(_t("Compatible and tested are computed by the code (docs/CATALOGO_HIPOGLICEMIA.md). "
                   "A clinical review is yours alone: it is recorded with your account and refers to this "
                   "version of the configuration; a clinically relevant change later asks for a new one."))
        try:
            reviews = CatalogReviewStore(store)
            rows = reviews.statuses(token)
        except AccountError as error:
            st.caption(str(error))
            return
        st.dataframe(_rows([{
            "Configuration": row["configuration_id"], "Origin": row["origin"],
            "Mechanism · access · severity": " · ".join(row["axes"][axis] for axis in
                                                         ("mechanism", "iv_access", "severity")),
            "Compatible": _t("yes" if row["compatible"] else "no"),
            "Clinical review": _REVIEW_STATES.get(row["state"], row["state"])
                               + (_t(" ({fields} changed)", fields=', '.join(row['changed'])) if row["changed"] else ""),
            "Last reviewer": ((row.get("review") or {}).get("reviewer") or {}).get("username", ""),
        } for row in rows]), hide_index=True)
        with st.form("_catalog_review_form", clear_on_submit=True):
            chosen = st.selectbox(_t("Configuration"), [row["configuration_id"] for row in rows])
            decision = st.radio(_t("Decision"), ["approved", "changes_requested", "rejected"], horizontal=True)
            note = st.text_area(_t("What you reviewed and why"), max_chars=1200)
            if st.form_submit_button(_t("Record clinical review")):
                try:
                    reviews.record(token, chosen, decision, note)
                    st.success(_t("Review recorded."))
                except AccountError as error:
                    st.error(_t(str(error)))


def _waiting_directive(context):
    from encounter_directives import DirectiveStore
    try:
        return DirectiveStore(context["store"]).waiting(context["token"])
    except AccountError:
        return None


def _date(value):
    return datetime.fromtimestamp(float(value), tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def faculty_encounter_labels(attempts):
    """One distinct label per encounter in the faculty selector (TD-42, cycle 10).

    Resident, challenge, status and minute; two encounters that still read alike get a
    number, as the resident's pages do since cycle 9 (evidence_views.encounter_labels).
    """
    ordered = sorted(attempts, key=lambda a: (a["updated_at"], a["id"]))
    labels = {a["id"]: " · ".join((a["username"], a["challenge_id"], a["status"], _date(a["updated_at"])))
              for a in ordered}
    alike = {}
    for label in labels.values():
        alike[label] = alike.get(label, 0) + 1
    seen = {}
    for attempt in ordered:
        label = labels[attempt["id"]]
        if alike[label] > 1:
            seen[label] = seen.get(label, 0) + 1
            labels[attempt["id"]] = f"{label} · #{seen[label]}"
    return labels


NO_RESIDENT_IN_SCOPE = ("No resident has been assigned to you for choosing cases. An administrator can "
                        "authorize it.")


def _render_direction_grants(context, store):
    """An administrator authorizes a faculty member to choose one resident's cases."""
    from progress_store import ProgressStore
    with st.expander(_t("Who may choose a resident's cases")):
        st.caption(_t("Administrators may choose any resident's next case. A faculty member may choose "
                   "only the cases of the residents authorized here. Each authorization keeps its "
                   "reason, and a revoked one stays in the history."))
        try:
            faculty = store.faculty_members(context["token"])
            residents = ProgressStore(context["store"]).list_residents(context["token"])
            grants = store.grants(context["token"])
        except AccountError as error:
            st.caption(str(error))
            return
        for item in grants:
            columns = st.columns([4, 1])
            columns[0].caption(_t('{v0}: {v1} → {v2} · by {v3} · {v4}', v0=_t('Active' if item['active'] else 'Revoked'), v1=item['faculty'], v2=item['resident'], v3=item['granted_by'], v4=item['reason'])
                               + (_t(" · revoked: {reason}", reason=item['revoke_reason']) if not item["active"] else ""))
            if item["active"] and columns[1].button(_t("Revoke"), key="revoke_grant_" + item["id"]):
                store.revoke(context["token"], item["id"], "Revoked by an administrator from the dashboard.")
                st.rerun()
        if not faculty or not residents:
            st.caption(_t("Authorizing needs at least one faculty account and one resident account."))
            return
        with st.form("direction_grant"):
            member = st.selectbox(_t("Faculty member"), faculty, format_func=lambda row: row["username"])
            resident = st.selectbox(_t("Resident to authorize for"), residents,
                                    format_func=lambda row: row["username"])
            reason = st.text_input(_t("Why this faculty member"), max_chars=500)
            submitted = st.form_submit_button(_t("Authorize"))
        if submitted:
            try:
                store.grant(context["token"], member["id"], resident["id"], reason)
            except AccountError as error:
                st.error(_t(str(error)))
            else:
                st.success(_t("Authorized."))


def _render_directives(context):
    """Choose a resident's next case, with a reason; see what is waiting."""
    from encounter_directives import DirectiveStore, case_options
    store = DirectiveStore(context["store"])
    if context["user"]["role"] == "admin":
        _render_direction_grants(context, store)
    with st.expander(_t("Direct a resident's next encounter")):
        st.caption(_t("The resident's next launch uses this case instead of the curriculum's choice, "
                   "once. Who chose it and why stay in this history, for faculty; the resident is "
                   "not told that the case was chosen, which one it is, or why. Without a directive "
                   "the curriculum decides, exactly as before."))
        try:
            residents = store.residents_in_scope(context["token"])
            waiting = store.waiting(context["token"])
        except AccountError as error:
            st.caption(str(error))
            return
        for item in waiting:
            columns = st.columns([4, 1])
            columns[0].caption(_t('Waiting: {v0} · {v1} · {v2} · by {v3} · {v4}', v0=item['resident'], v1=item['challenge_id'], v2=item['variant_id'], v3=item['directed_by'], v4=item['reason']))
            if columns[1].button(_t("Cancel"), key="cancel_directive_" + item["id"]):
                store.cancel(context["token"], item["id"])
                st.rerun()
        if not residents:
            st.caption(NO_RESIDENT_IN_SCOPE if context["user"]["role"] == "faculty"
                       else _t("No resident account exists yet."))
            return
        if st.checkbox(_t("Show the history of directives"), key="directive_history"):
            history = [row for person in residents for row in store.history(context["token"], person["id"])]
            st.dataframe(_rows([{"Saved": _date(row["created_at"]), "Resident": row["resident"],
                           "Case": row["variant_id"], "State": row["state"], "By": row["directed_by"],
                           "Why": row["reason"], "Encounter": row["attempt_id"] or "—"}
                          for row in history]), hide_index=True)
        # Outside the form, so the cases offered follow the challenge chosen.
        challenge = st.selectbox(_t("Challenge"), list(CHALLENGES), key="directive_challenge",
                                 format_func=lambda key: key + " · " + CHALLENGES[key]["title"])
        with st.form("encounter_directive"):
            resident = st.selectbox(_t("Resident"), residents, format_func=lambda row: row["username"])
            options = case_options(challenge)
            variant = st.selectbox(_t("Case"), [option[0] for option in options] or ["—"])
            reason = st.text_input(_t("Why this case"), max_chars=500)
            submitted = st.form_submit_button(_t("Save directive"))
        if submitted:
            try:
                store.direct(context["token"], resident["id"], challenge, variant, reason)
            except AccountError as error:
                st.error(_t(str(error)))
            else:
                st.success(_t("Saved. The resident's next encounter will use this case."))


def render_dashboard(context, initial_state, reset_session):
    user, store, token = context["user"], context["store"], context["token"]
    if user["role"] == "resident" and _render_setup(context):
        return
    if user["role"] == "resident":
        view = st.sidebar.radio(
            _t("Navigation"), ("Clinical encounters", "My progress", "My encounters", "My portfolio"),
            format_func=_t, key="_resident_dashboard_view",
        )
        if view != "Clinical encounters":
            # Render only the selected page. Hidden tabs/expanders would still
            # send objective labels and feedback with the encounter launch UI.
            _render_resident_page(context, view)
            return
    attempts = store.list_attempts(token)
    own = [a for a in attempts if a["user_id"] == user["id"]]
    completed = [a for a in own if a["status"] == "completed" and not a["is_sandbox"]]
    faculty_choice = review_choice = focused = None
    if user["role"] != "resident":
        # Who are my residents, and who needs my attention, before any tool (cycle 9, §154G).
        focused = render_cohort(context, attempts)
        if focused and user["role"] in {"faculty", "admin"}:
            # The same evidence views and portfolio the resident reads (§154K, §154AL), under the
            # resident's header: at the end of the page they sat below every encounter record (TD-43).
            render_resident_evidence(context, focused, attempts)
    if user["role"] == "resident":
        import resident_pages
        waiting = resident_pages.assigned_encounter(context)
        if waiting:
            # Blind (cycle 9, §154E): that a case waits and since when; never
            # which challenge, which case, why or by whom.
            from evidence_views import day
            st.subheader(_t("Assigned to me"))
            st.write(_t("New clinical encounter · assigned {v0}", v0=day(waiting["assigned_at"])))
        else:
            st.subheader(_t("Your next clinical encounter"))
        st.caption(_t('Training year {v0} · {v1} completed encounter reviews', v0=user['training_year'], v1=len(completed)))
        st.write(_t("Manage the patient, explain your reasoning, and reassess as the encounter evolves. Your learning focus will be discussed after the encounter."))
        st.caption(_t("Your progress, your encounters and your portfolio are in the sidebar."))
    elif not focused:
        st.subheader(_t("Faculty sandbox"))
        st.caption(_t('These encounters are excluded from resident progress. {v0} challenges are available.', v0=len(CHALLENGES)))
        faculty_choice = st.selectbox(_t("Management challenge"), list(CHALLENGES), format_func=lambda key: key + " · " + CHALLENGES[key]["title"])
        review = review_options(faculty_choice)
        if review:
            # Faculty only: the catalogue's configurations, the nine awaiting
            # clinical review among them (docs/CATALOGO_HIPOGLICEMIA.md).
            review_choice = st.selectbox(
                _t("Case to open (faculty review)"), [""] + list(review),
                format_func=lambda key: "As usual: the application chooses" if not key else review[key],
                key="_faculty_review_case")
            if review_choice:
                st.caption(_t("Opened for clinical review in the sandbox: no generation, no picture, and "
                           "never offered to residents."))
            _render_catalog_review(context)
        render_image_bank(context)
        render_case_text_review(context)
        render_rubric_text_review(context)
        with st.expander(_t("Clinical and cognitive catalog")):
            st.dataframe(_rows([
                {"Code": key, "Learning focus": challenge["title"],
                 "Cognitive focus": _t(challenge.get("bias_name", "Management reasoning")),
                 "Scenario": _t("New AI-authored clinical case"),
                 "Competencies": _t(challenge.get("acgme", "Management reasoning"))}
                for key, challenge in CHALLENGES.items()
            ]), hide_index=True)
            st.caption(_t("These are formative teaching opportunities. The catalog does not diagnose a learner's cognitive bias or establish competence."))
    if not focused:
        # About running an encounter: not said over a resident's record opened from the cohort.
        st.caption(_t("You may enter your reasoning and orders in English or Spanish. The patient's information and the feedback are shown in the language set in the sidebar."))
        st.caption(_t("Your encounter and reflection are saved to your account. Faculty in this pilot program can review them."))
    retained = st.session_state.get('_case_generation_failure')
    if retained and retained.get('owner') == user['id'] and not retained.get('report_id'):
        try:
            retained['report_id'] = store.save_generation_failure(token, retained['data'])
            st.caption(_t('Support report: ') + retained['report_id'])
        except AccountError:
            st.warning(_t('The support report could not be saved. The failure remains in this session.'))
    if user['role'] == 'admin':
        with st.expander(_t('Case preparation diagnostics')):
            if st.button(_t('Load saved generation failures')):
                try:
                    reports = store.list_generation_failures(token)
                    if not reports:
                        st.info(_t('No saved generation failures.'))
                    for report in reports:
                        st.download_button(_t('Download report ') + report['id'][:8],
                            json.dumps(report, ensure_ascii=False, indent=2),
                            file_name='case_preparation_' + report['id'] + '.json',
                            mime='application/json', key='failure_' + report['id'])
                except AccountError as error:
                    st.error(_t(str(error)))
    failure = st.session_state.get('_case_generation_failure')
    if user['role'] in {'faculty', 'admin'} and failure and failure.get('owner') == user['id']:
        st.download_button(_t('Download case preparation diagnostic'),
            json.dumps(failure['data'], ensure_ascii=False, indent=2),
            file_name='case_preparation_diagnostic.json', mime='application/json')
    active = active_attempt_of(own)
    # Lo que está pendiente NO siempre es el encuentro. Cuando ya se cerró, lo que falta es la REVISIÓN, y el botón
    # decía «Resume encounter» igual: la interfaz prometía una cosa y llevaba a otra, que es justo lo que una persona
    # que entra por primera vez no puede adivinar. Se lee del propio intento si el encuentro ya se cerró.
    revision_pendiente = bool(((active or {}).get("payload") or {}).get("session", {}).get("encounter_closed_trace"))
    etiqueta = (_t("Continue your review") if revision_pendiente else
                _t("Resume encounter") if active else _t("Begin Encounter"))
    # A resident's record opened from the cohort is not the place to start a sandbox run.
    if not focused and st.button(etiqueta, type="primary"):
        from generated_case import GeneratedCaseError
        try:
            if active:
                restore_attempt(context, active, reset_session)
            else:
                start_encounter(context, initial_state, reset_session, faculty_choice,
                                review_case=review_choice or None)
        except (AccountError, GeneratedCaseError) as exc:
            diagnostic = getattr(exc, 'diagnostic', None)
            if diagnostic is not None:
                # A local copy as well: the database row is administrator-only and
                # an offline replay should not need database access.
                from generation_diagnostics import save_failure
                save_failure(exc, challenge_id=faculty_choice)
                # Private session storage only; never a learner widget or accepted attempt.
                st.session_state['_case_generation_failure'] = {'owner': user['id'], 'data': deepcopy(diagnostic)}
                try:
                    report_id = store.save_generation_failure(token, diagnostic)
                    st.session_state['_case_generation_failure']['report_id'] = report_id
                    st.caption(_t('Support report: ') + report_id)
                except AccountError:
                    st.warning(_t('The support report could not be saved. The failure remains in this session.'))
            st.error(_t(str(exc)))
            st.stop()
        st.rerun()
    if completed:
        with st.expander(_t("Previous completed reviews")):
            for i, attempt in enumerate(reversed(completed), 1):
                st.write(_t('Encounter review · {v0}', v0=_date(attempt['updated_at'])))
                if st.button(_t("Open review"), key="resume_" + attempt["id"]):
                    restore_attempt(context, attempt, reset_session)
                    st.rerun()
    if user["role"] in {"faculty", "admin"}:
        requested = st.query_params.get("faculty_attempt", "")
        with st.expander(_t("Resident activity and recorded evidence"), expanded=bool(requested or focused)):
            # A resident opened from the cohort narrows the list; a document link still finds its encounter.
            resident_attempts = [a for a in attempts if not a["is_sandbox"]
                                 and (not focused or requested or a["user_id"] == focused)]
            st.caption(_t("Single-program pilot. These are activity records and evidence prompts for faculty review, not competency scores."))
            _render_directives(context)
            waiting = _awaiting_review(context)
            st.dataframe(_rows([{"Resident": a["username"], "Challenge": a["challenge_id"], "Status": a["status"],
                           "Updated": _date(a["updated_at"]),
                           "Awaiting your review": waiting.get(a["id"], "")}
                          for a in resident_attempts]), hide_index=True)
            if resident_attempts:
                # A PDF link selects from the already authorized list; it never
                # fetches an arbitrary ID or bypasses the staff review gates.
                attempt_ids = [a["id"] for a in resident_attempts]
                selection_key = "_faculty_encounter_" + user["id"]
                link_key = selection_key + "_opened_link"
                if requested and requested != st.session_state.get(link_key):
                    if requested in attempt_ids:
                        st.session_state[selection_key] = requested
                    else:
                        st.info(_t("The linked encounter is not available to this account. Select an available encounter below."))
                    st.session_state[link_key] = requested
                if st.session_state.get(selection_key) not in attempt_ids:
                    st.session_state[selection_key] = next(
                        (a["id"] for a in resident_attempts if a["status"] == "completed"), attempt_ids[0])
                labels = faculty_encounter_labels(resident_attempts)
                selected = st.selectbox(_t("Encounter record"), attempt_ids, key=selection_key,
                                        format_func=lambda key: labels[key])
                record = store.get_attempt(token, selected)
                render_faculty_analysis(context, record)
                render_attempt_assessment(context, record)
                with st.expander(_t("Complete encounter record and export")):
                    st.json((record.get("payload") or {}).get("evidence", {}), expanded=False)
                    st.download_button(_t("Download faculty record"), json.dumps(record, indent=2), file_name="faculty_encounter_record.json", mime="application/json")
        # El taller docente de casos (`case_workshop`, TD-473): generar, revisar, modificar y probar un esqueleto
        # determinista. Apagado por omisión, no escribe nada y ningún estado suyo habilita el uso con residentes.
        import case_workshop_screen
        case_workshop_screen.render(context)

        # La lectura del marco curricular (`curricular_framework_screen`, `TD-502`): apagada por omisión, lee la
        # DECLARACIÓN de un programa y nunca la evidencia de un encuentro, no juzga, no puntúa y no aprueba nada.
        # Los diez módulos curriculares que usa son de producción y no alcanzan el núcleo: medido, no declarado.
        import curricular_framework_screen
        curricular_framework_screen.render(context)

        # La décima etapa de la ruta de demostración docente (`demo_route`, FD-CURR4-01): apagada por omisión y
        # SÓLO sobre encuentros de desarrollo. Ningún intento de residente llega ahí --la lista de arriba ya los
        # separa-- y la evaluación de objetivos no cambia en nada por esta llamada.
        import demo_route_screen
        demo_route_screen.render(context, attempts)
        _render_rubric_profile(context, render_progress_dashboard(context))


def _awaiting_review(context):
    """For each completed encounter, what is still the faculty's to decide.

    The rubric (no confirmed review yet) and the objectives with no recorded
    observation, with how many already have a draft. Suggestions pending review
    are exactly that: nothing here is an achievement.
    """
    from account_store import AccountError
    from progress_store import ProgressStore
    from rubric_store import RubricStore
    rows = {}
    try:
        pending = ProgressStore(context["store"]).pending_reviews(context["token"])
        rubric = RubricStore(context["store"])
        for item in pending:
            parts = []
            try:
                review = rubric.latest_review(context["token"], item["attempt_id"])
            except AccountError:
                review = None
            if not review or review.get("status") != "confirmed":
                parts.append("rubric" + (" (draft)" if review else ""))
            if item["pending_objectives"]:
                drafted = len(item["drafted_objectives"])
                parts.append(f"{len(item['pending_objectives'])} challenge objective(s)"
                             + (f", {drafted} drafted" if drafted else ""))
            rows[item["attempt_id"]] = " · ".join(parts) if parts else "nothing pending"
    except AccountError:
        return {}
    return rows


def _render_setup(context):
    """The one-time account setup, before anything else. True when it showed.

    Asked at the start rather than buried in a page a resident may never open
    (faculty, 2026-09-23). It is a step and not a toll: declining is recorded,
    costs nothing, and is never asked again.
    """
    import resident_portal
    if resident_portal.needs_setup(context):
        resident_portal.render_setup(context)
        return True
    if resident_portal.needs_photo_step(context):
        resident_portal.render_setup_photo(context)
        return True
    return False


def _training_year(context, user_id=None):
    """The year of the person whose profile is on screen, not of the reader.

    A faculty member has none of their own, and taking theirs left the badge
    with a face and initials and no year -- which is the third of the three
    things a reviewer at a distance was given it for.
    """
    if user_id in (None, context["user"]["id"]):
        return context["user"].get("training_year")
    from progress_store import ProgressStore
    try:
        for person in ProgressStore(context["store"]).list_residents(context["token"]):
            if person["id"] == user_id:
                return person.get("training_year")
    except Exception:
        return None
    return None


def _render_resident_page(context, view):
    """My progress, My encounters or My portfolio: one page at a time (cycle 9, §154S–§154AG).

    The resident's work used to disappear the moment they finished it: the
    Management Trace was downloadable during the encounter and never again
    (2026-09-23). Their record now has three pages of its own.
    """
    import resident_pages
    {"My progress": resident_pages.render_my_progress,
     "My encounters": resident_pages.render_my_encounters,
     "My portfolio": resident_pages.render_my_portfolio}[view](context)


def _render_rubric_profile(context, user_id=None):
    """The rubric profile, beside the objective record and never inside it.

    Two instruments: an objective is observed behaviour a faculty member
    recorded against a curriculum, and the rubric is a score for one encounter.
    The page shows both; neither module imports the other, and neither number
    is computed from the other.
    """
    if not context:
        return
    with st.expander(_t("Management reasoning rubric profile"), expanded=False):
        st.caption(_t("A pilot instrument. These are not ACGME Milestone levels, Canadian stages "
                   "or EPA supervision levels, and they neither feed nor replace the objective "
                   "record above. Only assessments a faculty member has confirmed appear here."))
        from rubric_portal import render_rubric_profile
        import language
        # The year is read here and passed in: the rubric must not import the
        # objective record, and the page is what knows both. The chart speaks the
        # page's language; it was always English (cycle 9 role audit).
        render_rubric_profile(context, user_id, language=language.current(),
                              training_year=_training_year(context, user_id))


def render_learning_focus(context):
    if not st.session_state.get("encounter_ended"):
        return
    assignment = (st.session_state.get("encounter_assignment") or {}) if context else {}
    closed_state = st.session_state.get("encounter_closed_state") or {}
    state = st.session_state.get("state") or {}
    # The public frozen management snapshot deliberately omits the private
    # encounter spec. Shared sessions retain it in their server-side live state.
    spec = closed_state.get("encounter_spec") or state.get("encounter_spec") or {}
    challenge = CHALLENGES.get(assignment.get("challenge_id") or spec.get("challenge_id"))
    if challenge:
        import resident_pages
        if not resident_pages.learning_focus_visible(context, st.session_state.get("_attempt_id")):
            # §154AB (faculty, 2026-09-29): a resident reads the focus once a faculty
            # member has reviewed the encounter, never at the close.
            st.caption(_t("Your learning focus for this encounter is shared after a faculty member reviews it."))
            return
        with st.expander(_t("Learning focus for this encounter"), expanded=True):
            st.write(challenge["title"])
            if challenge.get("bias_name"):
                st.write(_t("Cognitive focus: ") + challenge["bias_name"])
            st.write(challenge["objective"])
            for question in challenge.get("debrief_questions", ()):
                st.write(question)
            st.caption(_t("This local curriculum mapping supports formative faculty review. Completing a case does not establish competence."))


def return_to_dashboard(context, reset_session, abandon=False):
    save_session(context, "abandoned" if abandon and not st.session_state.get("review_completed") else None)
    reset_session()
    for key in ("_attempt_id", "_attempt_revision", "_attempt_status", "_saved_digest"):
        st.session_state.pop(key, None)
    st.rerun()
