"""Standalone development launcher, not a new resident route or public deploy.

Use the same process flags as candidate_lab/launch.py.
The thirteen-condition faculty lab gate still controls entry.
"""
import streamlit as st

import candidate_lab
import candidate_lab.ui as ui

decision = candidate_lab.decide(accounts=True, role="faculty",
                                on_cloud=candidate_lab._on_cloud(),
                                in_secrets=candidate_lab._in_secrets(st, candidate_lab.FLAG))
if not decision.get("enabled"):
    st.title("GI development route")
    st.error("CANDIDATE PHYSIOLOGY LAB UNAVAILABLE")
    for problem in decision.get("problems", ()):
        st.write("• " + str(problem))
else:
    from laboratory_route.faculty import FacultySession, render

    ui.page(st, decision, session_factory=FacultySession, extra_reader=render)
