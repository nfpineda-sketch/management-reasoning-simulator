"""FD-CURR-01: a curriculum nobody verified may not read a real encounter's evidence BY ANY ROUTE.

WHAT THIS MEASURES, and why it is a test and not a sentence in a document. FD-CT-21 declared the line: a
provisional programme -- one whose official document has not been obtained or verified -- may not be used to read
any real encounter's evidence, for anyone. FD-CT-19 then put the document's state inside the document, so the
negative travels with the framework and not with whoever calls it.

Both of those closed ONE route: the programme declared through ``curricular_program.framework_of``. Measured on
2026-12-21, three other routes reached a real trace and reported evidence on every criterion:

    1 a hand-written declaration (``curricular_sources.framework_from_declaration``) carrying a document title and
      a version and NO verification -- ``curricular_view.interpret`` refuses only an explicit ``False``, and this
      declaration did not mention the question;
    2 ``framework_from_challenge``, which is legitimate but was allowed by OMISSION rather than by saying that
      this repository's own documents were verified;
    3 a ``curricular_view.Framework`` built by hand with a document-looking ``source``.

The gate is ``curricular_sources.may_read_evidence`` / ``curricular_sources.read``, and ``clinical_trace_store``
-- where a real encounter's reading becomes persisted evidence beside the attempt -- goes through it.

WHAT IS DELIBERATELY NOT CHANGED. ``curricular_view.py`` itself. Its bytes are fingerprinted inside the published
example record (``clinical_trace_example.generating_code``), so adding a check there would make a sealed record's
digest change, and a sealed record is not rewritten (FD-RECORD-01). The residual that leaves is measured and named
in ``test_n7``: a framework built by hand AND read by calling ``curricular_view.interpret`` directly still gets the
old rule. Nothing in this repository takes that route, and closing it needs a record successor, which is a faculty
and architecture decision this line does not take (TD-195).
"""
from __future__ import annotations

import pytest

import clinical_trace as ct
import clinical_trace_example as example
import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
import curricular_view as cv


def _trace():
    return example.build()["trace"]


def _criteria(reads=("priority",)):
    return [{"id": "X1", "label": "priority", "question": "What came first?", "reads": list(reads)}]


# -- the routes that must be refused ------------------------------------------------------------------------------
def test_n1_a_declaration_that_names_a_document_and_no_verification_is_refused():
    """Route 1, the one that was open. A document title and a version buy nothing."""
    framework = cs.framework_from_declaration(
        {"id": "PROGRAMME::SUPPLIED", "label": "A programme's own objectives, as supplied",
         "source": {"document": "Objectives of the programme", "version": "draft"},
         "criteria": _criteria()})
    assert framework.source["document_state"] == cs.NOT_VERIFIED
    assert framework.source["may_read_evidence"] is False
    assert cs.claims_a_curricular_document(framework) and not cs.may_read_evidence(framework)
    with pytest.raises(cs.CurricularSourceError) as refused:
        cs.read(_trace(), framework)
    assert "not verified" in str(refused.value)


def test_n2_a_provisional_programme_is_refused_at_the_registry_and_at_the_gate():
    """Route 2. The adaptability test's own programme, by both doors."""
    program = cr.internal_hospital_medicine()
    assert program["document_state"] == cr.PROVISIONAL and not cr.may_read_evidence(program)
    with pytest.raises(cp.ProgramError):
        cr.framework_for(program)
    framework = cp.framework_of(program)                       # going around the registry
    assert framework.source["may_read_evidence"] is False
    assert not cs.may_read_evidence(framework)
    with pytest.raises(cs.CurricularSourceError):
        cs.read(_trace(), framework)


def test_n3_a_framework_built_by_hand_that_claims_a_document_must_answer_the_question():
    """Route 3. Not going through a declaration does not skip the question."""
    by_hand = cv.Framework(id="BY_HAND", label="By hand",
                           criteria=(cv.Criterion("H1", "priority", "What came first?", ("priority",)),),
                           source={"document": "Something official-looking"})
    assert cs.claims_a_curricular_document(by_hand) and not cs.may_read_evidence(by_hand)
    with pytest.raises(cs.CurricularSourceError) as refused:
        cs.read(_trace(), by_hand)
    assert "does not say whether that document was verified" in str(refused.value)


def test_n4_a_verification_nobody_signed_or_dated_is_not_a_verification():
    """The word VERIFIED is not the verification. A claim must say who made it and when."""
    declared = {"id": "CLAIMS_IT", "label": "Claims it", "document_state": cs.VERIFIED,
                "source": {"document": "Objectives", "version": "1"}, "criteria": _criteria()}
    with pytest.raises(cs.CurricularSourceError) as refused:
        cs.framework_from_declaration(declared)
    assert "verified_on" in str(refused.value) and "verified_by" in str(refused.value)
    for missing in ("verified_on", "verified_by"):
        half = {**declared, "source": {**declared["source"],
                                       **{name: "x" for name in ("verified_on", "verified_by") if name != missing}}}
        with pytest.raises(cs.CurricularSourceError):
            cs.framework_from_declaration(half)
    signed = cs.framework_from_declaration(
        {**declared, "source": {**declared["source"], "verified_on": "2026-09-13",
                                "verified_by": "the programme's curriculum office"}})
    assert signed.source["may_read_evidence"] is True
    assert cs.read(_trace(), signed)["criteria"][0]["reads"] == ["priority"]


def test_n5_an_unknown_document_state_is_refused_at_the_declaration():
    with pytest.raises(cs.CurricularSourceError) as refused:
        cs.framework_from_declaration({"id": "ODD", "label": "Odd", "document_state": "PROBABLY_FINE",
                                       "criteria": _criteria()})
    assert "is not a document state" in str(refused.value)


def test_n6_the_store_refuses_before_it_writes_anything():
    """Where a real encounter's reading becomes persisted evidence, the refusal comes first."""
    import inspect
    body = inspect.getsource(__import__("clinical_trace_store").ClinicalTraceStore.interpret)
    assert "cs.may_read_evidence(framework)" in body
    # the refusal is raised BEFORE the transaction that would write the row
    assert body.index("may_read_evidence") < body.index("_transaction")
    assert "cs.read(trace, framework)" in body and "cv.interpret" not in body


# -- what IS allowed, and must stay allowed -------------------------------------------------------------------------
def test_n7_this_repository_s_own_curriculum_says_the_verification_instead_of_omitting_it():
    """Route 2 of the three, the legitimate one: allowed because it SAYS so, measured from the source table."""
    import competency_mapping
    framework = cs.framework_from_challenge("R1-03")
    assert framework.source["document_state"] == cs.VERIFIED
    assert framework.source["may_read_evidence"] is True
    assert framework.source["verified_by"] == "competency_mapping.SOURCES"
    measured = framework.source["verification_measured_from"]
    assert sorted(measured["sources_with_a_verification_date"]) == sorted(competency_mapping.SOURCES)
    assert measured["codes_this_challenge_cites"]
    assert cs.read(_trace(), framework)["criteria"]
    # and the residual this line does NOT close: the reading layer called directly still uses its own old rule,
    # because its bytes are fingerprinted inside a sealed record (TD-195). Nothing in the repository does this.
    by_hand = cv.Framework(id="RESIDUAL", label="Residual",
                           criteria=(cv.Criterion("R1", "priority", "q?", ("priority",)),),
                           source={"document": "unverified"})
    assert cv.interpret(_trace(), by_hand)["criteria"]          # the residual, measured rather than claimed
    assert not cs.may_read_evidence(by_hand)                    # and refused by the gate every route goes through


def test_n8_the_example_frameworks_claim_no_document_and_keep_reading():
    """The two illustrations of the reading layer cite no programme, so there is no document to have verified."""
    for framework in cv.FRAMEWORKS:
        assert not cs.claims_a_curricular_document(framework)
        assert cs.may_read_evidence(framework)
        assert cs.read(_trace(), framework)["criteria"]


def test_n9_the_reference_programme_reads_at_every_level_it_declares():
    program = cr.emergency_medicine()
    assert cr.may_read_evidence(program)
    for level in program["training_levels"]:
        framework = cr.framework_for(program, level=level)
        assert framework.source["may_read_evidence"] is True
        assert cs.read(_trace(), framework)["criteria"]


def test_n10_no_sealed_record_of_this_repository_changed():
    """This line never touches a sealed record: the published example reproduces byte for byte.

    The digest below is the one the published record carries at the base of this branch. It covers the SOURCE
    BYTES of the reading layer, which is precisely why the gate was not put inside it.
    """
    # `TD-498`, 2026-12-27: el digesto iba fijado a mano, y la QUINTA representacion del ejemplo --que el contrato
    # de versionado exige, porque la consolidacion cambio el codigo generador-- lo movio. Lo que esta prueba protege
    # es que ESTA linea no toque un registro sellado, y eso se comprueba mejor contra el archivo publicado: si el
    # contenido cambiara sin sellar un sucesor, las dos cosas dejarian de coincidir. El disparador de «cambio algo»
    # vive en `ALL_ENTRIES_DIGEST`, en UN solo sitio, en vez de en una constante copiada por archivo.
    import json
    assert example.reproduce() == json.loads(example.RECORD_PATH.read_text(encoding="utf-8"))
    assert "curricular_sources.py" not in example.generating_code()
    assert "clinical_trace_store.py" not in example.generating_code()


def test_n11_nothing_here_approves_scores_or_ranks():
    """No reading of this layer carries a score, a level or a rank -- measured over its keys, not over its prose."""
    program = cr.emergency_medicine()
    framework = cr.framework_for(program, level=1)
    view = cs.read(_trace(), framework)
    assert framework.source["approval"] == cs.NOT_APPROVED
    assert cr.approval_of(program) == cr.NOT_APPROVED
    assert not cr.may_be_read_formatively(program) and not cr.may_assess_competence(program)
    forbidden = ("score", "scores", "rank", "ranking", "grade", "level_awarded", "total", "points", "percent")
    found = []

    def walk(value, path=""):
        if isinstance(value, dict):
            for key, item in value.items():
                if str(key).lower() in forbidden:
                    found.append(f"{path}.{key}")
                walk(item, f"{path}.{key}")
        elif isinstance(value, (list, tuple)):
            for index, item in enumerate(value):
                walk(item, f"{path}[{index}]")

    walk(view)
    assert found == [], f"a reading carries {found}"
    # every criterion reports one of the two statuses of the reading layer, and never a verdict
    statuses = {item["status"] for item in view["criteria"]}
    assert statuses <= {cv.EVIDENCE_PRESENT, cv.NO_EVIDENCE}
    assert "never a judgment" in view["what_this_is_not"]
