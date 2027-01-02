"""La página del laboratorio del candidato: **el entorno interactivo de revisión** del primer entregable del hito.

CÓMO SE LLEGA. `app.py` hace **una** consulta del entorno. Sin la bandera no importa nada de aquí y el texto
visible del encuentro es el del árbol base. Nombrada, esta página **sustituye** el tablero de la cuenta docente
—como ya hacen el entorno docente de revisión, el piloto y la revisión de candidatos curriculares— y falla cerrado.

QUÉ SE VE, EN ESTE ORDEN:

  1. la cabecera que dice qué es esto y qué **no** es, con el estado de certificación del candidato en la primera
     línea, no en una nota al pie;
  2. el paciente: los 17 campos que un residente vería, con la **procedencia dentro de cada celda**;
  3. la casilla de órdenes, que es la del encuentro real: el mismo lector y las mismas dos barreras;
  4. lo que el turno hizo, incluido lo que el núcleo **no representa**;
  5. el reloj, y sus problemas si los hay;
  6. la identidad del candidato y sus 78 parámetros, completos;
  7. la revisión posterior: la trayectoria entera, sus invariantes y qué invariante **no pudo correr**;
  8. guardar la evidencia de esta trayectoria, una sola vez.

QUÉ NO HACE. No crea intento, no toca la puntuación, no abre ninguna autoridad, no escribe en el estado vivo del
paciente, no llama a ninguna IA, no toca la red y no registra nada de ninguna persona.
"""
from __future__ import annotations

from typing import Any, Mapping

from . import (BANNER, CASES, FACULTY_ROLES, FLAG, GENERIC_REFUSAL, MODE_GI_CORE, MODE_ON, NOT_AN_AUTHORITY, LabRefused, _in_secrets,
               _on_cloud, decide)

SESSION_KEY = "_candidate_lab_session"
DECISION_KEY = "_candidate_lab_decision"
SAVED_KEY = "_candidate_lab_saved"
TURNS_KEY = "_candidate_lab_turns"
HALT_KEY = "_candidate_lab_gi_halt"
GI_BANNER = ("GI CORE ROUTE · controlled faculty development · certified core required; "
             "not clinically validated, not approved for residents and not a production authority.")


def gate(st: Any, account_context: Any, accounts: bool, environ: Mapping[str, str] | None = None) -> dict:
    """Evalúa el modo y detiene la página salvo configuración completa **y** cuenta docente. Nunca abre nada."""
    role = ((account_context or {}).get("user") or {}).get("role")
    decision = decide(environ, accounts=bool(accounts), role=role, on_cloud=_on_cloud(),
                      in_secrets=_in_secrets(st, FLAG))
    st.session_state[DECISION_KEY] = dict(decision)
    if not decision["requested"] or decision["enabled"]:
        return decision
    st.title("Candidate physiology lab")
    st.error("CANDIDATE PHYSIOLOGY LAB UNAVAILABLE")
    if str(role or "") in FACULTY_ROLES:
        st.write("No candidate encounter can run in this process: the configuration is incomplete or not allowed.")
        for problem in decision["problems"]:
            st.write("• " + str(problem))
    else:
        st.write(GENERIC_REFUSAL)
    st.stop()
    return decision


def _cell(value: Any) -> str:
    """Toda celda de toda tabla es TEXTO: Streamlit dibuja por pyarrow, que rechaza una columna mezclada."""
    if value is None:
        return "—"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (list, tuple)):
        return "; ".join(_cell(item) for item in value) or "—"
    if isinstance(value, dict):
        return "; ".join(f"{key}={_cell(item)}" for key, item in sorted(value.items())) or "—"
    return str(value)


def _round3(value: Any) -> Any:
    """Tres decimales para las lecturas de los testigos. No es el redondeo de la sala: no son valores del paciente."""
    return round(float(value), 3) if isinstance(value, (int, float)) and not isinstance(value, bool) else value


def _bedside_rows(panel: Mapping) -> list:
    rows = []
    for cell in panel.get("cells") or ():
        rows.append({
            "Field": _cell(cell.get("label")),
            "Value": _cell(cell.get("value")),
            "Units": _cell(cell.get("units")),
            "Comes from": _cell(cell.get("provenance")),
            "Core publishes": _cell(cell.get("core_key")),
            "Why": _cell(cell.get("unavailable_because") or cell.get("why")),
            # P14-01: un campo que el núcleo no produce dice QUÉ MECANISMO le falta, en la misma fila. Sin esto la
            # celda dice «no producido» y quien revisa no sabe si falta un escritor, una regla o la física entera.
            "What is missing": _cell(cell.get("missing_mechanism")),
        })
    return rows


def _source_control_rows(record: Mapping) -> list:
    """El control de la fuente, módulo por módulo. Ningún observable del panel lo publica: por eso va aparte."""
    rows = []
    for name, module in sorted((record.get("modules") or {}).items()):
        rows.append({
            "Disease module": _cell(name),
            "Controlled at": _cell(module.get("controlled_at")),
            "Share of the source left": _cell(module.get("remaining_share_of_the_source")),
            "Blood lost per minute, before": _cell(module.get("rate_ml_per_min_before")),
            "…and after": _cell(module.get("rate_ml_per_min_after")),
            "Total shed (mL)": _cell(module.get("shed_ml_at_the_last_minute")),
        })
    return rows


def _source_effect_rows(record: Mapping) -> list:
    """Los efectos, campo por campo. `Seen by a reader` es lo que decide si la diferencia sirve de algo."""
    rows = []
    for row in record.get("rows") or ():
        rows.append({
            "Field": _cell(row.get("label")),
            "With the control": _cell(row.get("the_reader_sees_with_the_control")),
            "Without it": _cell(row.get("the_reader_sees_without_the_control")),
            "Seen by a reader": _cell("yes" if row.get("the_reader_sees_a_difference") else "no"),
            "Core separates": _cell("yes" if row.get("separates_in_the_core") else "no"),
            "Comes from": _cell(row.get("provenance")),
            "Why": _cell(row.get("nothing_to_compare_because") or row.get("why")),
        })
    return rows


def _header(st: Any, identity: Mapping, *, banner=BANNER) -> None:
    status = str(identity.get("core_certification_status") or "UNKNOWN")
    st.warning(banner)
    st.write(f"**Candidate:** `{identity.get('core_version')}` · **certification status: {status}** · "
             f"core digest `{str(identity.get('core_digest'))[:16]}…` · "
             f"parameter point `{identity.get('parameter_snapshot_id')}`")
    st.caption(NOT_AN_AUTHORITY)


def page(st: Any, decision: Mapping, *, session_factory=None, extra_reader=None) -> None:
    """Dibuja el laboratorio. `decision` es lo que devolvió `gate`, ya concedido."""
    from . import bedside, evidence
    st.title("Candidate physiology lab")
    if not decision.get("enabled"):
        st.error("CANDIDATE PHYSIOLOGY LAB UNAVAILABLE")
        return
    selected_mode = decision.get("mode", MODE_ON)
    gi_mode = selected_mode == MODE_GI_CORE
    banner = GI_BANNER if gi_mode else BANNER
    if gi_mode:
        # The application's existing account/process gate is before this
        # import. No resident, pilot, cloud or ordinary comparison path uses it.
        from laboratory_route.faculty import FacultySession, render
        session_factory, extra_reader = FacultySession, render
        st.warning("GI CORE ROUTE · controlled faculty development. Common-core "
                   "specimens and source eligibility govern this experimental encounter. "
                   "Not the resident pilot, not clinical approval, not global authority.")
    store = decision.get("store_path")

    session = st.session_state.get(SESSION_KEY)
    if session is not None and getattr(session, "mode", MODE_ON) != selected_mode:
        st.error("CANDIDATE LAB MODE CHANGED: begin a new encounter; the previous course is not migrated.")
        if st.button("Leave the previous encounter", key="_candidate_lab_leave_previous"):
            for key in (SESSION_KEY, TURNS_KEY, SAVED_KEY, HALT_KEY):
                st.session_state.pop(key, None)
            st.rerun()
        return
    if session is None:
        st.warning(banner)
        st.caption(NOT_AN_AUTHORITY)
        st.subheader("Open an encounter sustained by the candidate core")
        coverage = bedside.coverage()
        st.write(f"Of the **{coverage['fields']} fields a resident sees**, this lab shows "
                 f"**{coverage['fraction']}** computed by the candidate common core. The rest say so, cell by "
                 f"cell, and are never filled in with the legacy engine's value.")
        st.caption(coverage["not_the_same_count"])
        chosen = st.radio("Case", list(CASES), key="_candidate_lab_case")
        if st.button("Open the encounter", key="_candidate_lab_open"):
            from . import session as session_module
            try:
                factory = session_module.LabSession if session_factory is None else session_factory
                st.session_state[SESSION_KEY] = factory(str(chosen))
                st.session_state[TURNS_KEY] = []
                st.session_state.pop(SAVED_KEY, None)
                st.session_state.pop(HALT_KEY, None)
            except LabRefused as refusal:
                st.error(f"CANDIDATE PHYSIOLOGY LAB REFUSED: {refusal}")
            else:
                st.rerun()
        return

    identity = session.identity()
    _header(st, identity, banner=banner)

    # -- 2 · el paciente -----------------------------------------------------------------------------------
    st.subheader(f"The patient · {session.case_id} · minute {session.minute}")
    panel = session.panel()
    if not session.core_minutes:
        st.info("THE CORE HAS NOT RUN A MINUTE YET. The candidate computes a minute when the clock advances, so "
                "every value below is blank until the first turn. The table already says, cell by cell, which "
                "ones the core will fill and which ones it does not produce at all. Nothing here is filled in "
                "with the legacy engine's arrival values.")
    problems = bedside.presentation_problems(panel.get("cells"))
    if problems:
        st.error("PRESENTATION REFUSED: a value cannot be shown without saying which engine produced it.")
        for problem in problems:
            st.write("• " + str(problem))
    else:
        if gi_mode:
            # The teacher's physiological truth and a collected result are
            # different things. Never expose a continuously updated lab value
            # as an available clinical result in the experimental encounter.
            displayed = {**panel, "cells": [cell for cell in panel["cells"]
                                             if cell.get("group") != bedside.LAB]}
            st.table(_bedside_rows(displayed))
            st.caption("Laboratory results are shown by actual specimen and release time, not as continuously available vital signs.")
        else:
            st.table(_bedside_rows(panel))
    st.caption(f"Rounding: {panel.get('rounding_provenance')}")

    # -- 2b · el control de la fuente, que ninguna celda del panel publica ---------------------------------
    source = session.source_control()
    if source.get("modules"):
        st.subheader("The source, and what controlling it did")
        st.caption(source.get("no_derived_observable_publishes_it") or "")
        st.table(_source_control_rows(source))
        for module in source["modules"].values():
            st.warning(module.get("what_control_does_not_mean") or "")
            break
    elif session.core_minutes:
        st.info("THE CORE'S STATE CHANNELS DID NOT TRAVEL FOR THIS RUN: the source's own record is missing, which "
                "is not the same as a source that was never controlled. " + str(source.get("why") or ""))

    # -- 2b-bis · P11-06: QUÉ CAMBIÓ EN EL PACIENTE cuando el control ocurrió ------------------------------
    from . import source_effect
    effect = session.source_control_effect()
    if session.core_minutes:
        st.subheader("What controlling the source changed in the patient")
        st.caption(effect.get("counterfactual") or "")
        if effect.get("refused"):
            st.info(f"NO EFFECT TO READ FOR THIS RUN: {effect['refused']}. " + str(effect.get("why") or ""))
        else:
            trouble = source_effect.presentation_problems(effect)
            if trouble:
                st.error("PRESENTATION REFUSED: an effect cannot be shown without saying where it comes from.")
                for problem in trouble:
                    st.write("• " + str(problem))
            else:
                st.write(f"Control at minute **{effect.get('controlled_at')}** · the two courses are identical "
                         f"before it: **{'yes' if effect.get('identical_before_the_control') else 'no'}** · they "
                         f"first differ at minute **{effect.get('first_minute_they_differ')}** · blood NOT shed: "
                         f"**{effect.get('blood_not_shed_ml')} mL**")
                st.table(_source_effect_rows(effect))
                quiet = effect.get("the_core_separates_but_the_reader_does_not_see_it_in") or []
                if quiet:
                    st.caption(f"The core separates these, and the rounding a resident reads hides it: {quiet}. "
                               f"{effect.get('rounding_provenance')}")
                identity_check = dict(effect.get("the_volume_identity") or {})
                st.caption(f"Blood that is not shed stays in the circulating volume: the identity holds — "
                           f"**{'yes' if identity_check.get('holds') else 'no'}** "
                           f"({identity_check.get('difference_in_the_volume_channel_ml')} mL vs "
                           f"{identity_check.get('blood_not_shed_ml')} mL).")
        five = dict(effect.get("the_five_outcomes") or {})
        st.write(f"The procedure has **{len(five.get('the_five') or ())} declared outcomes** and this lab can show "
                 f"**one**: `{five.get('the_one_this_lab_can_show')}`. The other four have **no observable this "
                 f"lab can show**, and each says why:")
        for name, reason in sorted((five.get("the_four_with_no_observable_here") or {}).items()):
            st.caption(f"• `{name}` — {reason}")
        st.caption(f"Showing one outcome is NOT {five.get('showing_one_is_not')}")
        st.warning(effect.get("what_control_does_not_mean") or "")

    # -- 2c · la consciencia: el nivel, su mecanismo y el canal que no la mueve ----------------------------
    mind = session.consciousness()
    if mind.get("minutes"):
        st.subheader("Consciousness · the level, and what moves it")
        st.caption(mind.get("what_moves_it_today") or "")
        st.write(f"Levels seen in this run: **{mind.get('levels_seen')}** · "
                 f"it moves: **{'yes' if mind.get('it_moves') else 'no'}** · "
                 f"the shared neurologic channel moved: "
                 f"**{'yes' if mind.get('the_neurologic_channel_moved') else 'no'}** "
                 f"(range {mind.get('neurologic_channel_range')})")
        st.caption(mind.get("the_word_is_not_invented") or "")

    # -- 2d · el testigo ácido-base, que NO es el gas de este paciente -------------------------------------
    gas = session.acid_base_witness()
    st.subheader("Acid-base · the candidate the core already validated, which is NOT this patient's gas")
    st.error(gas.get("is_not") or "")
    if gas.get("refused"):
        st.info(f"NO WITNESS FOR THIS RUN: {gas['refused']}")
    else:
        readings = dict(gas.get("readings") or {})
        chosen = sorted(readings)[-1] if readings else None
        st.write(f"Decision **{gas.get('decision')}** · debt `{gas.get('debt')}` · "
                 f"arrival gas the case already has written: "
                 f"{_cell(gas.get('arrival_gas_the_case_already_has_written'))}")
        if chosen is not None:
            st.table([{"Reading": name, "At minute 0": _cell(_round3(readings.get(0, {}).get(name))),
                       f"At minute {chosen}": _cell(_round3(readings[chosen].get(name)))}
                      for name in ("ph", "paco2", "bicarbonate", "acid_burden", "respiratory_rate", "ventilation")])
        st.caption(f"The five figures are read from the core: {gas.get('candidate', {}).get('read_from')}")

    # -- 2e · el lactato y la constante que decide su signo ------------------------------------------------
    lactate = session.lactate_sensitivity()
    if not lactate.get("refused"):
        st.subheader("Lactate · the field is here, and this is why it does not move")
        st.error(lactate.get("is_not") or "")
        st.write(f"The committed profile runs at **{lactate.get('the_profile_runs_at')} min**; "
                 f"band {_cell(lactate.get('band'))} (`{lactate.get('band_status')}`). "
                 f"Moves at one decimal in ANY position: "
                 f"**{'yes' if lactate.get('moves_at_one_decimal_in_any_position') else 'no'}**.")
        st.table([{"Position": name, "tau (min)": _cell(row.get("tau_min")),
                   "Arrival": _cell(_round3(row.get("arrival"))), "Last": _cell(_round3(row.get("last"))),
                   "Change": _cell(_round3(row.get("change"))), "Direction": _cell(row.get("direction")),
                   "Distinct values at 1 dp": _cell(row.get("distinct_values_at_one_decimal"))}
                  for name, row in lactate.get("positions", {}).items()])
        axis = dict(lactate.get("second_axis") or {})
        st.write(f"**The second axis, and the one that decides it.** The case declares "
                 f"`{axis.get('field')}` = **{axis.get('declared_by_the_case')}**. The smallest share that would "
                 f"move the number a resident reads, measured on this run: "
                 f"**{axis.get('smallest_that_moves_the_number')}**"
                 + (f" — {axis.get('refused')}" if axis.get("refused") else "") + ".")
        st.caption(str(axis.get("why_it_matters") or "") + " " + str(axis.get("is_not") or ""))

    # -- 2f · P14-02: la SEXTA intervención, con sus tres capas separadas ----------------------------------
    norepinephrine = session.norepinephrine()
    st.subheader("Norepinephrine · the order, its execution and its effect, which are three different things")
    st.error(norepinephrine.get("is_not") or "")
    st.caption(norepinephrine.get("three_layers") or "")
    lineage = norepinephrine.get("core_lineage")
    if lineage:
        st.warning(f"THE CORE LINEAGE GATE SAYS: {lineage}. "
                   + str(norepinephrine.get("the_lineage_gate_is_not_disabled") or ""))
    if norepinephrine.get("refused"):
        st.info(f"NO NOREPINEPHRINE READING FOR THIS RUN: {norepinephrine['refused']}")
    else:
        st.write("**1 · The order as requested** — what the frozen reader understood, before any engine completed it.")
        st.table([{"Minute": _cell(row.get("minute")), "As written": _cell(row.get("as_written")),
                   "Operation": _cell(row.get("operation")), "Rate": _cell(row.get("rate")),
                   "Units": _cell(row.get("units")), "Read as": _cell(row.get("type_the_reader_gave_it"))}
                  for row in norepinephrine.get("ordered") or ()])
        st.write("**2 · Its logistic execution** — what it did to the encounter's ONE infusion. This is the engine's "
                 "execution, mirrored; it is not an effect.")
        st.table([{"Minute": _cell(row.get("minute")), "Outcome": _cell(row.get("outcome")),
                   "Carried": _cell("yes" if row.get("carried") else "no"),
                   "Rate ordered (mcg/min)": _cell(row.get("ordered_rate_mcg_min")),
                   "First acts over": _cell(row.get("first_acts_over")), "Why not": _cell(row.get("why"))}
                  for row in norepinephrine.get("executed") or ()])
        for gap in norepinephrine.get("declared_gaps") or ():
            st.caption(f"• DECLARED GAP `{gap.get('order_id')}` — {gap.get('why')}")
        effect = dict(norepinephrine.get("effect") or {})
        st.write("**3 · Its physiological effect** — what the core's pressure made of it, as the difference between "
                 "two courses of the same captured input.")
        st.caption(norepinephrine.get("counterfactual") or "")
        if effect.get("refused") or not effect:
            st.info(f"NO EFFECT TO READ: {effect.get('refused') or 'the courses could not be compared'}")
        else:
            st.write(f"First carried order at minute **{effect.get('first_carried_order_at_minute')}** · the two "
                     f"courses are identical until it: "
                     f"**{'yes' if effect.get('identical_before_the_first_carried_order') else 'no'}** · they first "
                     f"differ at minute **{effect.get('first_minute_they_differ')}** · declaring the reader WITHOUT "
                     f"the writer changes nothing: "
                     f"**{'yes' if effect.get('declaring_the_reader_alone_changes_nothing') else 'no'}**")
            st.table([{"Quantity": _cell(name), "With the writer": _cell(_round3(row.get("with_the_writer"))),
                       "Without it": _cell(_round3(row.get("without_it"))),
                       "Largest difference": _cell(_round3(row.get("largest_difference"))),
                       "At minute": _cell(row.get("at_minute"))}
                      for name, row in sorted(effect.get("rows", {}).items())
                      if row.get("ever_separates")])
            st.caption(f"The witness of the development region is `{norepinephrine.get('witness')}` with "
                       f"{_cell(norepinephrine.get('witness_values'))}: read from the core, chosen here by nobody.")

    # The routed specimen reader is the clinical information surface in the
    # GI mode. Its source-check table is explicitly faculty evidence.
    if gi_mode and extra_reader is not None:
        extra_reader(st, session)
    # -- 3 · las intervenciones ----------------------------------------------------------------------------
    st.subheader("Orders")
    st.caption("The same reader and the same order path as the real encounter. Nothing here is scored.")
    text = st.text_area("Write an order, or ask to reassess", key="_candidate_lab_order")
    paused = st.session_state.get(HALT_KEY) if gi_mode else None
    if paused:
        st.error(f"GI DEVELOPMENT ENCOUNTER PAUSED · technical refusal, not a patient outcome: {paused}")
    elif st.button("Send", key="_candidate_lab_send"):
        if str(text or "").strip():
            try:
                turn = session.order(str(text))
            except LabRefused as refusal:
                st.error(f"CANDIDATE PHYSIOLOGY LAB STOPPED: {refusal}")
                if gi_mode:
                    # Keep the last valid encounter available for evidence.
                    # No fresh legacy session, no frozen value called stable.
                    st.session_state[HALT_KEY] = str(refusal)
                else:
                    st.session_state.pop(SESSION_KEY, None)
                    return
            else:
                st.session_state.setdefault(TURNS_KEY, []).append(turn)
                st.rerun()

    if gi_mode and not st.session_state.get(HALT_KEY):
        # This is elapsed clinical activity, not an invented reassessment or
        # order. It does not record answers, clinical findings or reasoning
        # that the faculty member did not actually supply.
        with st.expander("Time spent gathering clinical information"):
            activity = st.text_input("Describe the information activity", key="_candidate_lab_activity")
            duration = st.number_input("Minutes spent", min_value=1, max_value=120,
                                       value=1, step=1, key="_candidate_lab_activity_minutes")
            if st.button("Advance activity time", key="_candidate_lab_activity_send"):
                if not str(activity or "").strip():
                    st.error("Describe the activity before advancing time.")
                else:
                    try:
                        turn = session.activity(str(activity), int(duration))
                    except LabRefused as refusal:
                        st.session_state[HALT_KEY] = str(refusal)
                        st.error(f"CANDIDATE PHYSIOLOGY LAB STOPPED: {refusal}")
                    else:
                        st.session_state.setdefault(TURNS_KEY, []).append(turn)
                        st.rerun()

    # -- 4 · lo que el turno hizo --------------------------------------------------------------------------
    turns = list(st.session_state.get(TURNS_KEY) or ())
    if turns:
        st.subheader("What each turn did")
        st.table([{"Minute": _cell(turn.get("decision_time_min", turn.get("activity_started_at_min"))),
                   "To": _cell(turn.get("response_time_min", turn.get("activity_ended_at_min"))),
                   ("Activity / order" if gi_mode else "Order"): _cell(turn.get("text")), "Ran": _cell(turn.get("executed")),
                   "Core minute": _cell(turn.get("core_minute")),
                   "Orders read": _cell([f"{o.get('class')}:{o.get('fate')}" for o in turn.get("orders") or ()])}
                  for turn in turns])
    if extra_reader is not None and not gi_mode:
        extra_reader(st, session)
    unrepresented = session.unrepresented_orders()
    if unrepresented:
        st.error("ORDERS THE CANDIDATE CORE DOES NOT REPRESENT · the two engines are not treating the same "
                 "patient with the same thing, and the trajectory below is read with that in mind.")
        st.table([{"Order": _cell(gap.get("order_id")), "Kind": _cell(gap.get("kind")),
                   "Why": _cell(gap.get("why"))} for gap in unrepresented])

    # -- 5 · el reloj ---------------------------------------------------------------------------------------
    clock = session.clock_problems()
    st.subheader("The physiological clock")
    if clock:
        st.error("THE CLOCK IS NOT COHERENT")
        for problem in clock:
            st.write("• " + str(problem))
    else:
        st.success(f"The core and the encounter are both at minute {session.minute}, "
                   f"with {len(session.core_minutes)} contiguous core minutes.")
    failures = [item for item in session.mapping_failures()]
    if failures:
        st.caption("Shadow findings recorded for this run (a finding is shown, never hidden):")
        st.table([{"Minute": _cell(item.get("minute")), "Where": _cell(item.get("where")),
                   "Finding": _cell(item.get("exception")), "Detail": _cell(item.get("message")),
                   "Class": _cell(item.get("classification"))} for item in failures])

    # -- 6 · el candidato y sus parámetros ------------------------------------------------------------------
    with st.expander("The candidate and its parameters, in full"):
        st.table([{"What": key, "Value": _cell(identity.get(key))} for key in
                  ("core_version", "core_digest", "core_certification_status", "phase2_closure_head",
                   "phase2_closure_digest", "closure_guard_digest", "phase3_layer_digest", "phase3_module",
                   "adapter", "parameter_snapshot", "parameter_snapshot_id", "parameter_point",
                   "profile_type", "profile_field_count", "runtime_authority",
                   "common_core_runtime_authority")])
        st.write("**Where the parameters come from**")
        for line in identity.get("parameter_provenance") or ():
            st.write("• " + str(line))
        st.write("**What this lab does not read**")
        for line in identity.get("not_read_here") or ():
            st.write("• " + str(line))
        st.write("**The profile, field by field**")
        st.table([{"Parameter": key, "Value": _cell(value)}
                  for key, value in sorted((identity.get("profile") or {}).items())])
        st.write("**The arrival anchors the core started from**")
        st.table([{"Anchor": key, "Value": _cell(value)}
                  for key, value in sorted((identity.get("arrival_anchors") or {}).items())])

    # -- 7 · la revisión posterior ---------------------------------------------------------------------------
    st.subheader("Later review of this trajectory")
    coherence = session.coherence_in_the_lab()
    published = dict(coherence.get("as_published") or {})
    st.write(f"**{coherence.get('violations')} mechanism violations** · "
             f"{coherence.get('divergences')} cross-engine divergences · "
             f"{len(coherence.get('checks_that_could_not_run') or ())} invariants could not run")
    st.caption(f"As the published Stage-3B layer returns it, untouched: "
               f"{published.get('violations')} violations, {published.get('divergences')} divergences.")
    if coherence.get("premise_does_not_hold"):
        st.info("ONE INVARIANT'S PREMISE DOES NOT HOLD HERE · " + str(coherence.get("premise_reason")))
    st.warning("SIX OF THE ELEVEN INVARIANTS PROTECT NOTHING HERE · " +
               str(coherence.get("why_the_channels_do_not_travel")))
    st.table([{"Invariant": name, "What it would need": why}
              for name, why in sorted((coherence.get("invariants_that_protect_nothing_here") or {}).items())])
    st.caption("The five that do protect: " + ", ".join(coherence.get("invariants_that_do_protect") or ()))
    if coherence.get("checks_that_could_not_run"):
        st.caption("An invariant that did not run protected nothing, and is named: " +
                   ", ".join(coherence["checks_that_could_not_run"]))
    findings = list(coherence.get("findings") or ())
    if findings:
        st.table([{"Invariant": _cell(item.get("check")), "Kind": _cell(item.get("kind")),
                   "Minute": _cell(item.get("minute")), "Detail": _cell(item.get("detail"))}
                  for item in findings])

    # -- 8 · la evidencia --------------------------------------------------------------------------------------
    st.subheader("Keep the evidence of this trajectory")
    saved = st.session_state.get(SAVED_KEY)
    if saved:
        st.success(f"Stored: {saved.get('path')}")
        if saved.get("evidence_problems"):
            st.warning("Stored and NOT judgeable: " + "; ".join(str(x) for x in saved["evidence_problems"]))
    elif st.button("Store this trajectory", key="_candidate_lab_store"):
        try:
            result = evidence.write(session.dossier(), store=store)
        except evidence.EvidenceRefused as refusal:
            st.error(f"EVIDENCE REFUSED: {refusal}")
        else:
            st.session_state[SAVED_KEY] = dict(result)
            st.rerun()

    if st.button("Leave this encounter", key="_candidate_lab_leave"):
        st.session_state.pop(SESSION_KEY, None)
        st.session_state.pop(TURNS_KEY, None)
        st.session_state.pop(SAVED_KEY, None)
        st.session_state.pop(HALT_KEY, None)
        st.rerun()
