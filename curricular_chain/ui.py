"""FD-CURR5: the FACULTY-ONLY candidate review surface (draws; decides nothing, persists nothing, scores nothing).

WHAT ``TD-365`` SAID. The generated candidate reaches no screen: it is not in ``clinical_cases.FAMILIES``, not a
review candidate, not in the assessment bank, and ``variant_by_id`` raises for it -- which is what the commission
asked for and also means NO FACULTY MEMBER CAN SEE IT IN THE SIMULATOR. This is the surface that closes that,
without the thing ``TD-365`` warned about: nothing is registered anywhere, ``clinical_cases.py`` is not touched,
and a candidate never appears in a list a resident or a case-direction screen can reach.

HOW IT IS OFF. One environment lookup. With ``MRS_CURRICULUM_CANDIDATE_REVIEW`` absent -- every ordinary
deployment, the first pilot, every test that does not name it -- this module is not imported at all and the
application's visible text is byte for byte what it was. Named, it is decided before anything else is drawn and
FAILS CLOSED: a shared password, a resident account, a flag that came from Secrets, Streamlit Community Cloud, or
another faculty environment named in the same process all stop the page.

WHAT IT SHOWS. Stored and derived material only: the candidates of ``curricular_chain.candidates``, their
provenance element by element, their arrival with its envelope, their coherence gates, the opportunity they
PROPOSE and do not declare, what each one needs reviewed, the six links of the curricular chain for its
competency, and the human documentary verification worksheet. It runs no encounter, opens no authority, writes
nothing and calls no model.

WHAT IT NEVER DOES. Register a candidate; create an attempt; touch scoring; show a reading of a resident's
encounter; name a level; or keep a reviewer's words anywhere. The review notes live in this session only, and the
page says so where they are typed: what a reviewer takes away is a minute they copy out themselves.
"""
from __future__ import annotations

import os
from typing import Any, Mapping

FLAG = "MRS_CURRICULUM_CANDIDATE_REVIEW"
MODE_ON = "on"
FACULTY_ROLES = ("faculty", "admin")

#: Other faculty or pilot environments. One process runs one of them: this page replaces the dashboard, and so do
#: they, so a process that names two would have two pages claiming the same screen.
OTHER_ENVIRONMENTS = ("MRS_FACULTY_DEVELOPMENT_REVIEW", "MRS_PHASE3_GI_PILOT")

#: Every condition, in the order the refusal lists them. ``faculty_role`` is the only one about the ACCOUNT; the
#: rest are about the process, and the distinction matters because a reviewer gets the reasons and nobody else does.
CONDITIONS = ("process_flag", "not_in_secrets", "no_other_environment", "accounts", "faculty_role",
              "not_streamlit_cloud")
CONFIGURATION_CONDITIONS = tuple(name for name in CONDITIONS if name != "faculty_role")

BANNER = ("CURRICULAR CANDIDATE REVIEW · faculty-only development environment · synthetic candidate cases that are "
          "registered nowhere and validated by nobody. Not a resident pilot, not production, not a clinical "
          "validation, not an assessment.")
READING_RECORDS_NOTHING = ("Reading this page records nothing: no attempt, no score, no reading of anybody's "
                           "encounter. The notes below live in this browser session only and are never stored.")
GENERIC_REFUSAL = "This is a faculty development review environment. It is not available to this account."
NOTES_KEY = "curricular_candidate_review_notes"
CANDIDATE_KEY = "curricular_candidate_review_choice"


def _in_secrets(st: Any, name: str) -> bool:
    """Whether a flag was named in Streamlit Secrets instead of the process environment. Unreadable -> refuse.

    The same discipline as ``runtime_shadow._named_in_secrets``, written out here so this module imports nothing
    of the Phase-3 layer (the review pages of that layer are handed theirs by the page; this one needs none).
    """
    try:
        return name in st.secrets
    except Exception:
        return False


def _on_cloud() -> bool:
    try:
        from account_portal import _on_streamlit_cloud
        return bool(_on_streamlit_cloud())
    except Exception:
        return True            # cannot tell: Streamlit Community Cloud is refused, so an unreadable answer is a no


def decide(environ: Mapping[str, str] | None = None, *, accounts: bool = False, role: str | None = None,
           on_cloud: bool = False, in_secrets: bool = False) -> dict:
    """The decision for ONE session of this process. Never raises. Not asked -> one lookup and nothing else."""
    live = os.environ if environ is None else environ
    record = {"record_type": "CURRICULAR_CANDIDATE_REVIEW_MODE", "flag": FLAG, "requested": False,
              "enabled": False, "conditions": {}, "problems": [], "role": role, "access": "NOT_REQUESTED"}
    raw = str(live.get(FLAG, "") or "").strip()
    if not raw:
        return record
    record["requested"] = True
    named = sorted(name for name in OTHER_ENVIRONMENTS if str(live.get(name, "") or "").strip())
    conditions = {
        "process_flag": raw == MODE_ON,
        "not_in_secrets": not bool(in_secrets),
        "no_other_environment": not named,
        "accounts": bool(accounts),
        "faculty_role": str(role or "") in FACULTY_ROLES,
        "not_streamlit_cloud": not bool(on_cloud),
    }
    problems = {
        "process_flag": f"{FLAG} must be exactly {MODE_ON!r} in the process environment; it is {raw!r}",
        "not_in_secrets": f"{FLAG} was named in Streamlit Secrets; this environment is named by the operator's "
                          f"process environment and nowhere else",
        "no_other_environment": (f"another faculty or pilot environment is named in this process "
                                 f"({', '.join(named)}): one process runs one of them"),
        "accounts": "individual accounts are not enabled: faculty-only access cannot be enforced behind a shared "
                    "password",
        "faculty_role": "the signed-in account is not a faculty or administrator account",
        "not_streamlit_cloud": "Streamlit Community Cloud is refused: its instances are not under this operator's "
                               "control",
    }
    record["conditions"] = conditions
    record["problems"] = [f"{name}: {problems[name]}" for name in CONDITIONS if not conditions[name]]
    record["configuration_complete"] = all(conditions[name] for name in CONFIGURATION_CONDITIONS)
    record["enabled"] = all(conditions.values())
    record["access"] = "GRANTED" if record["enabled"] else "REFUSED"
    return record


def gate(st: Any, account_context: Any, accounts: bool, environ: Mapping[str, str] | None = None) -> dict:
    """Evaluate the mode and stop the page unless this is a complete configuration AND a faculty account.

    ``environ`` is for a measurement that has to ask what this gate draws without the operator's flag being set in
    the process it runs in; the application never passes it and the live answer is the process environment.
    """
    role = ((account_context or {}).get("user") or {}).get("role")
    decision = decide(environ, accounts=bool(accounts), role=role, on_cloud=_on_cloud(),
                      in_secrets=_in_secrets(st, FLAG))
    st.session_state["_curricular_candidate_review"] = dict(decision)
    if not decision["requested"] or decision["enabled"]:
        return decision
    st.title("Curricular candidate review")
    st.error("CURRICULAR CANDIDATE REVIEW UNAVAILABLE")
    if str(role or "") in FACULTY_ROLES:
        st.write("No candidate can be reviewed in this process: the configuration is incomplete or not allowed.")
        for problem in decision["problems"]:
            st.write("• " + str(problem))
    else:
        st.write(GENERIC_REFUSAL)
    st.stop()
    return decision


# == the page ======================================================================================================
#: Every cell of every table this page draws is a STRING. Streamlit renders a table through pyarrow, which refuses
#: a column that mixes a number with a word ("Could not convert 'Cool' with type str: tried to convert to double")
#: or that carries a list: this page shows an arrival whose values are both, and a worksheet row whose missing
#: fields are a list, so each cell is rendered here and never handed over raw. Measured by rendering the page in a
#: real Streamlit (``test_curricular_chain.py``): a fake Streamlit cannot find this.
#: `TD-509`: dónde viven las tres corridas mientras dura la sesión del navegador. Como las notas, no se persisten.
COURSES_KEY = "_curricular_candidate_courses"


def _courses(candidate: Mapping) -> dict:
    """Los tres manejos declarados, corridos sobre el caso de este candidato.

    Devuelve lo que el encuentro devolvió y nada más: el curso minuto a minuto, el texto de cada turno, las clases
    de orden que el **lector real** leyó de ese texto y el destino de cada orden. No juzga ninguno de los tres.
    """
    import synthetic_case_generator as generator
    case = dict(candidate["case"])
    family = str(dict(case.get("engine") or {}).get("family"))
    declared = dict(generator.TRAJECTORIES.get(family) or {})
    if not declared:
        return {"error": f"no declared management for the family {family!r}", "runs": []}
    runs = []
    for name in sorted(declared):
        try:
            runs.append(generator.run_trajectory(case, name))
        except Exception as problem:                     # una corrida que falla no se esconde ni tumba la página
            runs.append({"trajectory": name, "short": str(declared[name].get("short")),
                         "category_proposed": "COULD_NOT_RUN", "expected_before_it_ran": "",
                         "course": [{"problem": str(problem)}], "turns": []})
    return {"runs": runs, "error": None,
            "what_it_shows": ("Two different managements reach a comparable state and the incomplete one separates: "
                              "that is what shows the case does not depend on one sequence. It shows nothing about "
                              "whether the physiology is right, and nobody has reviewed these courses.")}


def _cell(value: Any) -> str:
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (list, tuple)):
        return ", ".join(str(part) for part in value) or "—"
    return "—" if value is None else str(value)


def _provenance_rows(narrative: Mapping) -> list:
    rows = []
    for item in dict(narrative).get("elements") or ():
        source = dict(item.get("reused_from") or {})
        where = source.get("case") or "—"
        if source.get("key"):
            where = f"{where} · {source.get('section')}.{source.get('key')}[{source.get('index')}]"
        elif source.get("section"):
            where = f"{where} · {source.get('section')}"
        rows.append({"slot": _cell(item.get("slot")), "from": _cell(where),
                     "provenance": "verbatim" if "REUSED_VERBATIM" in str(item.get("provenance"))
                                   else "recomposed (age, sex, pronoun)",
                     "text": _cell(item.get("text"))})
    return rows


def _physiology_rows(physiology: Mapping) -> list:
    """Each declared arrival value with where it came from, read from the generator's own placement."""
    rows = []
    for name, item in sorted(dict(dict(physiology).get("values") or {}).items()):
        placed = dict(item)
        rows.append({"value": _cell(name), "declared": _cell(placed.get("value")),
                     "the family shows": _cell(placed.get("range")),
                     "provenance": ("copied from " + _cell(placed.get("copied_from"))
                                    if placed.get("copied_from")
                                    else "inside the range this family already shows")})
    return rows


def _minute(decision: Mapping, candidate: Mapping, notes: Mapping) -> str:
    """The reviewer's minute, as text they copy out. Composed from what they typed and nothing else."""
    lines = ["CURRICULAR CANDIDATE REVIEW — MINUTE (not stored anywhere)",
             f"candidate: {candidate.get('identifier')}",
             f"kind: {candidate.get('kind')}",
             f"competency: {candidate.get('competency')}   family: {candidate.get('family')}",
             f"case digest: {dict(candidate.get('digest') or {}).get('digest')}",
             f"reviewer role: {decision.get('role')}",
             "state: SYNTHETIC_CANDIDATE_CASE_NOT_AUTHORIZED_FOR_RESIDENTS",
             "", "What this minute is not: an approval, a clinical validation, a score, or authority for any "
             "resident to see this case. It is what one person wrote while reading it.", ""]
    for item in candidate.get("requires_review") or ():
        said = str(dict(notes).get(str(item.get("item")) + str(item.get("why"))[:24]) or "").strip()
        lines.append(f"- {item.get('item')}: {said or '(nothing written)'}")
    return "\n".join(lines)


def page(st: Any, decision: Mapping) -> None:
    """The faculty-only candidate review. Draws stored and derived material; writes nothing anywhere."""
    from curricular_chain import candidates as cc, verification as vv
    import curricular_chain as chain
    import curricular_registry as cr
    st.title("Curricular candidate review")
    st.warning(BANNER)
    st.caption(READING_RECORDS_NOTHING)

    program = cr.emergency_medicine()
    catalogue = cc.catalogue(program=program)

    with st.expander("The curricular needs these candidates answer (measured)", expanded=False):
        found = cc.needs()
        st.write(f"**{found['competencies']}** competencies of {found['program_id']}. "
                 f"**{len(found['with_no_declared_clinical_context'])}** declare no clinical context: "
                 f"{', '.join(found['with_no_declared_clinical_context'])}.")
        st.write(found["why_that_matters"])
        st.write(f"Families reachable from a single competency: "
                 f"{', '.join(found['families_reachable_from_one_competency_only']) or 'none'}.")
        st.write(f"Competencies a bank case declares an observation opportunity for: "
                 f"{', '.join(found['competencies_a_bank_case_declares_an_opportunity_for']) or 'none'} "
                 f"(of {found['bank_cases']} bank cases).")

    labels = {item["identifier"]: item for item in catalogue["candidates"]}
    chosen = st.radio("Candidate", [item["identifier"] for item in catalogue["candidates"]],
                      key=CANDIDATE_KEY)
    kind = labels[str(chosen)]["kind"]
    candidate = catalogue["built"][kind]
    case = dict(candidate["case"])

    st.subheader(str(candidate["identifier"]))
    st.write(f"**Kind** · {candidate['kind']}")
    st.caption(str(candidate["kind_meaning"]))
    st.write(f"**Competency** {candidate['competency']} · **family** {candidate['family']} · "
             f"**anchor case** {candidate['anchor_case']} · **digest** "
             f"`{dict(candidate['digest']).get('digest')[:16]}`")
    st.error(f"STATE · {candidate['state']} — registered nowhere, reviewed by nobody, validated by nobody.")

    with st.expander("What a resident would read, if this were ever a case", expanded=True):
        st.write("**Presentation** · " + str(case.get("presentation")))
        st.write("**History**")
        for name, said in sorted(dict(case.get("history") or {}).items()):
            if isinstance(said, (list, tuple)):
                for sentence in said:
                    st.write(f"- *{name}* · {sentence}")
        st.write("**Examination**")
        for name, said in sorted(dict(case.get("examination") or {}).items()):
            st.write(f"- *{name}* · {said}")
        st.caption("The diagnosis is not here: it is in the faculty block, as in every case of the bank.")

    with st.expander("Provenance, element by element", expanded=False):
        st.caption("Every clinical sentence is literal from a reviewed case of the same family. The only "
                   "recomposition is the patient: age, sex and pronoun.")
        st.table(_provenance_rows(candidate["narrative"]))

    with st.expander("Arrival physiology and the family's envelope", expanded=False):
        st.table(_physiology_rows(candidate["initial_physiology"]))

    with st.expander("Coherence gates", expanded=False):
        coherent = dict(candidate["coherence"])
        st.write(f"Checked: {len(coherent.get('checks') or ())}. "
                 f"Problems: {len(coherent.get('problems') or ())}.")
        for check in coherent.get("checks") or ():
            st.write(f"- {check}")
        st.caption(str(coherent.get("what_it_cannot_check")))

    with st.expander("The observation opportunity this candidate PROPOSES", expanded=False):
        said = dict(candidate["opportunities"])
        st.write(f"State · {said.get('state')}")
        proposed = dict(said.get("proposed_declaration") or {})
        st.write("**Rationale** · " + str(proposed.get("rationale")))
        st.write("**Observable component** · " + str(proposed.get("observable_component")))
        st.write(f"Minimum turns the encounter must allow · "
                 f"{said.get('minimum_turns_the_encounter_must_allow')}")
        st.caption(str(said.get("what_this_is_not")))

    # `TD-509`: el curso, no sólo la forma. Hasta aquí la página mostraba cómo está ESCRITO el candidato --su
    # narrativa, su procedencia, su fisiología de llegada, sus compuertas--, y eso no basta para revisarlo: lo que
    # una persona docente necesita ver es qué le pasa al paciente cuando alguien lo maneja. Los tres manejos
    # declarados se corren **a pedido** --sobre el motor heredado y el lector congelado, los mismos que corren el
    # encuentro real-- porque correr tres encuentros no puede pasar en cada redibujo de la página.
    st.subheader("What happens when somebody manages it")
    st.caption("Three declared managements, run on the same engine and the same frozen reader the real encounter "
               "uses. The category of each is AUTHORED AND PROPOSED, like the ten GI paths: it is not a faculty "
               "judgement, not a resident's, and not a score. Nothing here is stored.")
    if st.button("Run the three managements"):
        st.session_state[COURSES_KEY] = {str(chosen): _courses(candidate)}
    corridas = dict(st.session_state.get(COURSES_KEY) or {}).get(str(chosen))
    if corridas is None:
        st.caption("Not run yet. Each run takes a few seconds: three encounters, turn by turn.")
    elif corridas.get("error"):
        st.warning(f"The managements could not be run for this candidate: {corridas['error']}")
    else:
        for corrida in corridas["runs"]:
            st.write(f"**{corrida['trajectory']} · {corrida['short']}** — {corrida['category_proposed']}")
            st.caption("Expected before it ran: " + str(corrida["expected_before_it_ran"]))
            st.table(corrida["course"])
            for turn in corrida["turns"]:
                st.caption(f"· {turn['text']} → read as {', '.join(turn['order_classes_the_reader_read']) or 'nothing'}"
                           f" · {', '.join(turn['fates'])}")
        st.caption(corridas["what_it_shows"])

    st.subheader("What this candidate needs reviewed")
    st.caption("None of these is a defect, and none is settled here.")
    notes = dict(st.session_state.get(NOTES_KEY) or {})
    for item in candidate["requires_review"]:
        st.write(f"**{item['item']}**")
        st.caption(str(item["why"]))
        if item.get("for_this_candidate"):
            st.write(str(item["for_this_candidate"]))
        field = str(item["item"]) + str(item["why"])[:24]
        notes[field] = st.text_area("Note (this session only)", value=str(notes.get(field) or ""),
                                    key=f"{NOTES_KEY}_{field}")
    st.session_state[NOTES_KEY] = notes
    st.caption("Nothing here is stored. Copy the minute below if you want to keep it.")
    if st.button("Compose the minute"):
        st.code(_minute(decision, candidate, notes))

    with st.expander("The curricular chain for this competency, link by link", expanded=False):
        found = chain.chain(program, candidate["competency"])
        for link in found["links"]:
            st.write(f"**{link['link']}** · {link['state']}")
            st.caption(str(link["why"]))
        st.caption(f"First link not resolved: {found['first_link_not_resolved'] or 'none'}. "
                   f"No encounter is read here: the two links that read one need a record, and this page runs no "
                   f"encounter.")

    with st.expander("Human documentary verification worksheet", expanded=False):
        sheet = vv.summary()
        st.table([{"candidate": _cell(row["candidate"]), "specialty": _cell(row["specialty"]),
                   "pdf": _cell(row["pdf"]), "version to confirm": _cell(row["version_to_confirm"]),
                   "page to record": _cell(row["page_to_record"]),
                   "competency to locate": _cell(row["competency_to_locate"]),
                   "fields still missing": _cell(row["fields_still_missing"])}
                  for row in sheet["rows"]])
        st.caption(f"Candidates declarable today: {sheet['candidates_declarable_today']}. "
                   f"Fields a machine can supply: {sheet['fields_a_machine_can_supply']}.")

    with st.expander("Where this candidate is not", expanded=False):
        st.table([{"question": _cell(key), "answer": _cell(value)}
                  for key, value in sorted(dict(candidate["registration"]).items())
                  if isinstance(value, bool)])
