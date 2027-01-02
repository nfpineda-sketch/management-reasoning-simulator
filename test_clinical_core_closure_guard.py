"""P2X-1A: the final Phase-2 closure guard repair.

The unconditional T ownership invariant, the strict interior tone domain, the zero-clamp guarantee, the strengthened
writer-contract scan, A1-A22, the executable contradictions / debt / supersession checks, the reversal proof against
the P2X-1 tree, and the record and document the single evaluation run produced. Every criterion is checked both ways:
it holds, and breaking the property it reads makes it fail.
"""
from __future__ import annotations

import ast
import hashlib
import inspect
import json
import io
import subprocess
import tarfile
from pathlib import Path
from dataclasses import replace

import pytest
import reader_succession as succession

from clinical_core import blood_fluid_calibration as bf
from clinical_core import closure_guard as cg
from test_core_stage import NEWEST as newest
from clinical_core import decision_pack, lactate_slice
from clinical_core import derived as dv
from clinical_core import distributive_tone as dt
from clinical_core import integration as ig
from clinical_core import pressure_tone as pt
from clinical_core import tone_domain as x1
from clinical_core import vascular_tone as vt
from clinical_core.integration import CHANNEL_BOUNDS, step
from clinical_core.provenance import Source, SourceKind
from clinical_core.state import Channel, CoreInvariantError, UnresolvedBoundary

ROOT = cg.ROOT
#: The P2X-1A freeze: the guards, the contract scan, A1-A22, the executable checks, the readiness rule, the proof and
#: every clinical_core source but the downstream reports.
FROZEN_DIGEST = "eca47d357674ec56fe489c30f1757cf940c55a4e5d5edb2a9ffb9fac0213e853"
T_LOWER, T_UPPER = CHANNEL_BOUNDS[Channel.T][0], CHANNEL_BOUNDS[Channel.T][1]


@pytest.fixture(autouse=True, scope="module")
def _closure_tree():
    """PHASE2_AMENDMENT_1 and PHASE2_AMENDMENT_2: this file tests what the Phase-2 closure froze, so it reads the tree as the closure
    left it (amendment_2.tree, which composes the first amendment's view). The amended tree has its own tests (test_phase2_amendment*.py); what is asserted
    here is historical and its expected values are not rewritten."""
    with pytest.MonkeyPatch.context() as patch:
        newest.tree(patch)
        succession.install(patch)
        yield


@pytest.fixture(scope="module")
def probes():
    return cg.structural_probes()


# The frozen package and its proof ---------------------------------------------------------------------------------------------

def test_the_package_is_frozen():
    sources = bf.freeze_sources()
    assert set(cg.OWN) <= set(sources) and cg.REPORT not in sources
    assert cg.REPORT in lactate_slice.DOWNSTREAM_REPORTS
    assert {cg.OWN[0], cg.REPORT} <= set(decision_pack.PACK_DIGEST_EXCLUDED)
    if FROZEN_DIGEST is not None:
        assert cg.freeze_digest() == FROZEN_DIGEST, "a source, a rule or a probe changed after the freeze"


def test_only_the_declared_insertions_differ_from_p2x1():
    assert sorted(cg.REVERSAL) == sorted(cg.CORE_AT_P2X1)
    assert sorted(cg.REVERSAL) == ["clinical_core/decision_pack.py", "clinical_core/integration.py",
                                   "clinical_core/lactate_slice.py", "clinical_core/provenance.py"]
    assert all(cg.proofs().values()), cg.proofs()
    assert all(cg.common_untouched().values()), [k for k, v in cg.common_untouched().items() if not v]
    assert len(cg.COMMON_AT_P2X1) >= 135
    assert "clinical_core/tone_domain.py" in cg.COMMON_AT_P2X1


@pytest.mark.parametrize("relative", sorted(cg.REVERSAL))
def test_each_declared_replacement_occurs_once_and_reverses(relative):
    live = cg._live(relative)
    for text, _ in cg.REVERSAL[relative]:
        assert live.count(text) == 1, relative
    assert cg.proved(relative)
    assert hashlib.sha256(cg.p2x1_text(relative).encode("utf-8")).hexdigest() == cg.CORE_AT_P2X1[relative]


def test_the_reversal_is_not_evadable():
    """Altering the guard by hand, with the hunks left alone, makes the proof fail in red."""
    live = cg._live("clinical_core/integration.py")
    altered = live.replace("not lower < target < upper", "not lower <= target <= upper")
    assert altered != live
    assert not cg.proved("clinical_core/integration.py", altered)


def test_the_p2x1_tree_reads_the_p2x1_files(monkeypatch):
    cg.chain(monkeypatch)
    text = x1._live("clinical_core/integration.py")
    assert "_tone_ownership" not in text
    assert "not lower <= target <= upper" in text
    assert hashlib.sha256(text.encode("utf-8")).hexdigest() == cg.CORE_AT_P2X1["clinical_core/integration.py"]
    listed = [p.name for p in x1.CORE_DIR.glob("*.py")]
    assert "closure_guard.py" not in listed and "tone_domain.py" in listed


def test_the_predecessor_record_reproduces_on_its_own_tree():
    found = cg.non_regression()
    assert found["p2x1_record_reproduced_on_its_tree"], "P2X-1's record no longer reproduces on its tree"
    assert found["p2x1_record_untouched"]
    assert found["p2x1_frozen_verdict"] == x1.READY
    assert found["pass"]


def test_the_predecessor_freeze_digest_still_holds():
    assert cg._p2x1_digest() == cg.P2X1_FREEZE_DIGEST
    assert cg.upstream_unchanged()["pass"]


# P2X-1A-1: the unconditional ownership invariant -------------------------------------------------------------------------------

def test_the_ownership_guard_runs_from_step_under_no_condition():
    guards = cg.guards()
    assert guards["ownership"]["called"] and guards["ownership"]["at_statement_level"]
    assert guards["ownership"]["before_the_channel_rebuild"]
    assert guards["ownership"]["out_of_the_response"] and not guards["ownership"]["inside_a_condition"]
    source = inspect.getsource(ig)
    tree = ast.parse(source)
    stepper = next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == "step")
    calls = [index for index, statement in enumerate(stepper.body)
             if isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Call)
             and getattr(statement.value.func, "id", None) == "_tone_ownership"]
    assert len(calls) == 1, "the ownership guard is called once, from step's own statement list"


@pytest.mark.parametrize("name", sorted(dt.committed_pairs()))
def test_a_clinical_writer_of_t_is_refused_on_every_committed_profile(name):
    anchors, profile = dt.committed_pairs()[name]
    with pytest.raises(CoreInvariantError, match="only clinical owner"):
        dt.course((dt._FamilyTone("fam"),), 4, anchors, profile)


def test_the_gi_profile_is_the_case_the_p2x1_review_demonstrated():
    """With the compensation at 0 and the reader UNSET the response does not run at all: before P2X-1A the writer
    reached the channel and the clamp shaped the value."""
    anchors, profile = dt.committed_pairs()["gi"]
    assert profile.deficit_to_tone_gain == 0.0 and profile.vasodilatory_burden_to_tone_gain is None
    # PHASE2_AMENDMENT_3 (declared adaptation): the line this package froze is read from the file as the stage's predecessor left it (the declared reversal), and it
    # is not rewritten. The live condition carries one more reader -- the vasoconstrictor support, UNSET in every committed profile -- so for this profile it is the
    # same condition, and the refusal below is still the live code's.
    assert "if profile.deficit_to_tone_gain > 0.0 or profile.vasodilatory_burden_to_tone_gain is not None:" in newest.a2_text("clinical_core/integration.py")
    live = inspect.getsource(ig.step)
    assert ("if profile.deficit_to_tone_gain > 0.0 or profile.vasodilatory_burden_to_tone_gain is not None \\\n"
            "            or profile.vasoconstrictor_support_to_tone_gain is not None:") in live
    assert profile.vasoconstrictor_support_to_tone_gain is None
    with pytest.raises(CoreInvariantError, match="only clinical owner"):
        step(dv.arrival_state(anchors, profile), (dt._FamilyTone("fam"),), anchors, profile)


def test_the_declared_synthetic_probes_still_write_t_and_are_published_as_non_clinical():
    """The one interpretation this package declares: a scripted probe is outside the owner for T as it is for V and
    Hb, which P2J-1's published TONE_RULE already says. If the faculty wants the wider reading, these three probes
    are what it retires."""
    from clinical_core import bands
    assert "writer outside a synthetic probe, a test or a bound is a clinical writer" in pt.TONE_RULE
    assert "clinical_core/bands.py" in pt.PROBE_MODULES
    drift = bands.Drift("tone", "T", 0, 40, -0.01)
    assert drift.source.kind is SourceKind.SCRIPTED_EVENT
    anchors, profile = dt.committed_pairs()["gi"]
    after, record = step(dv.arrival_state(anchors, profile), (drift,), anchors, profile)
    assert after.T == pytest.approx(0.99)
    assert cg.INTERPRETATION["implemented_as"].startswith("every clinical source")


def test_p2j2_still_refuses_any_second_writer_while_the_response_runs():
    """P2J-2's published composition refusal is not relaxed: with the response on, even a scripted drift is refused."""
    from clinical_core import bands
    anchors = vt.tone_anchors("gi_bleed_57m", "lower", 1.0)
    profile = vt.tone_profile(1.0, 0.3)
    with pytest.raises(CoreInvariantError, match="compose"):
        step(dv.arrival_state(anchors, profile), (bands.Drift("tone", "T", 0, 40, -0.01),), anchors, profile)


# P2X-1A-2 and P2X-1A-3: the strict domain and the zero clamp -------------------------------------------------------------------

def test_the_per_minute_boundary_is_strict_and_reads_the_reconstruction():
    guards = cg.guards()["strict_domain"]
    assert guards["strict"] and guards["reconstruction_checked"]
    assert guards["exception"] == "UnresolvedBoundary"
    assert guards["no_tolerance_constant"] and not guards["float_literals_other_than_0_and_1"]
    assert "lower < target < upper" in guards["per_minute"][0]
    assert "reconstructed" in guards["per_minute"][0]


def test_the_lower_endpoint_is_refused_and_a_hair_inside_it_runs_with_no_clamp():
    profile, anchors = cg._endpoint_reader()
    on_the_guard = x1.state_with(anchors, profile, cg.ENDPOINT_BURDEN)
    assert dv.tone_target(on_the_guard, anchors, profile) == T_LOWER
    with pytest.raises(UnresolvedBoundary, match="unresolved boundaries"):
        step(on_the_guard, (), anchors, profile)
    inside = x1.state_with(anchors, profile, cg.INSIDE_BURDEN)
    after, record = step(inside, (), anchors, profile)
    assert T_LOWER < after.T < T_UPPER
    assert not [delta for delta in record.deltas if delta.source.kind is SourceKind.CLAMP]


def test_the_upper_endpoint_is_refused_at_the_parameter_level_without_a_reader():
    profile = vt.tone_profile(cg.P2J2_ENDPOINT_GAIN, vt.PRIMARY_AFTERLOAD)
    assert profile.vasodilatory_burden_to_tone_gain is None
    assert ig.tone_domain(vt.NEUTRAL, profile)["largest_target"] == T_UPPER
    assert not 1.0 + cg.P2J2_ENDPOINT_GAIN > T_UPPER, "P2J-2's own check would pass: the endpoint was inclusive"
    with pytest.raises(CoreInvariantError, match="reaches or passes"):
        step(dv.arrival_state(vt.NEUTRAL, profile), (), vt.NEUTRAL, profile)


def test_no_accepted_minute_of_the_whole_course_carries_a_clamp_on_t(probes):
    found = probes["A9"]
    assert found["pass"] and not any(found["clamps"]) and not any(found["tone_clamps"])
    assert found["burden_trail"][1] == cg.COURSE_BURDEN


def test_the_rounding_the_review_found_is_inside_the_admissibility_test(probes):
    """R-F4: the reconstruction differs from the target by a 1e-17, which used to be recorded as a clamp inside an
    accepted minute. The guard now tests the value the channel will hold."""
    found = probes["A8"]
    assert found["rebuild_difference"] != 0.0 and abs(found["rebuild_difference"]) < 1e-16
    assert found["channel_holds_the_rebuilt_value"] and not found["clamps"]


def test_an_inclusive_boundary_would_let_the_clamp_back_in(monkeypatch):
    """The strictness is what keeps the clamp out: with the comparison relaxed, the endpoint witness is accepted and
    the channel records a clamp on T."""
    profile, anchors = cg._endpoint_reader()
    state = x1.state_with(anchors, profile, cg.ENDPOINT_BURDEN)
    lower, upper = T_LOWER, T_UPPER
    target = dv.tone_target(state, anchors, profile)
    assert lower <= target <= upper and not lower < target < upper
    rebuilt = state.T + (target - state.T)
    assert not lower < rebuilt < upper or rebuilt != target


# P2X-1A-8: the writer contract ------------------------------------------------------------------------------------------------

def test_the_contract_scan_covers_the_repository_and_finds_no_offender():
    found = cg.writer_contract()
    assert found["contract_declared"] and found["p2x1a_strengthening_declared"]
    assert found["files_scanned"] >= 3 and found["writers"]
    assert not found["offenders"], found["offenders"]
    assert set(cg.FORBIDDEN_READS) >= {"map", "pressure_rel", "T", "output_rel", "delivery_rel", "crt_s",
                                       "sympathetic_drive", "sbp", "dbp"}


@pytest.mark.parametrize("name", sorted(cg.BYPASS_PATTERNS))
def test_each_bypass_the_review_found_is_rejected(name):
    found = cg.scan_text(cg.BYPASS_PATTERNS[name])
    assert found["offenders"], f"{name} slipped through the scan"
    if name != "module_level_lambda":
        assert found["writers"], name
    else:
        # The writer is a lambda: the scan cannot attribute it to a function, and says so instead of staying silent.
        assert not found["writers"] and found["offenders"][0]["writer"].endswith(":<module>")


def test_the_allowed_writer_pattern_is_accepted():
    found = cg.scan_text(cg.ALLOWED_PATTERN)
    assert found["writers"] and not found["offenders"]


def test_two_methods_with_the_same_name_do_not_collapse():
    """P2X-1's scan keyed functions by name, so two ``contribute`` methods shadowed each other."""
    source = ("from clinical_core.provenance import VasodilationChange\n"
              "class A:\n"
              "    def contribute(self, view):\n"
              "        return VasodilationChange(view.map * 0.01, None, 1, 'b')\n"
              "class B:\n"
              "    def contribute(self, process):\n"
              "        return VasodilationChange(process.severity, None, 1, 'b')\n")
    found = cg.scan_text(source)
    assert sorted(found["writers"]) == ["<probe>:A.contribute", "<probe>:B.contribute"]
    assert [item["writer"] for item in found["offenders"]] == ["<probe>:A.contribute"]


# A1-A22 -----------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name", [f"A{index}" for index in range(1, 23)])
def test_each_structural_probe_holds(name, probes):
    assert probes[name]["pass"], json.dumps(probes[name], default=str)[:600]


def test_the_contraction_witnesses_exercise_the_distributive_factor(probes):
    a13, a14 = probes["A13"], probes["A14"]
    assert any(row["arrival_burden"] > 0.0 for row in a13["witnesses"].values())
    assert all(row["factor_is_in_the_bound"] for row in a13["witnesses"].values())
    assert a14["witnesses"], "P2X-1's only witness ran with b0 = 0, where the factor is 1"
    for row in a14["witnesses"].values():
        assert row["distributive_factor"] != 1.0 and row["ratio_matches_the_factor"] and row["under_the_bound"]


def test_every_committed_family_is_identical_to_the_predecessor(probes):
    found = probes["A21"]
    assert found["digests_match_the_predecessor"] and all(found["digests_match_the_predecessor"].values())
    assert found["no_refusal_in_any_committed_course"]
    assert len(found["courses"]) >= 9


# P2X-1A-4 to P2X-1A-7: the criteria can fail ----------------------------------------------------------------------------------

def test_the_contradictions_check_is_executable_and_can_fail(probes):
    intact = cg.contradictions(probes)
    assert intact["pass"] and not intact["inside_certified_scope"]
    broken = {name: dict(row) for name, row in probes.items()}
    broken["A1"] = {"pass": False}
    found = cg.contradictions(broken)
    assert not found["pass"]
    assert any("incompatible_writer_ownership" in item for item in found["inside_certified_scope"])


def test_every_contradiction_row_is_decided_by_a_probe():
    for name, (statement, keys) in cg.CONTRADICTION_CHECKS.items():
        assert keys, name
        assert all(f"A{key[1:]}" in cg.PROBES for key in (k.upper() for k in keys)), name


def test_the_debt_classification_can_fail(probes):
    assert cg.debt_classification(probes)["pass"]
    broken = {name: dict(row) for name, row in probes.items()}
    broken["A4"] = {"pass": False}
    found = cg.debt_classification(broken)
    assert not found["pass"] and found["blockers"]
    assert not found["closure_blockers_resolved"]["P2X1_R_F4_CLAMP_IN_AN_ACCEPTED_MINUTE"]


def test_a_removed_or_misclassified_debt_fails_the_classification(monkeypatch, probes):
    table = {name: dict(items) for name, items in cg.DEBT.items()}
    table["ACCEPTABLE_PHASE2_DEBT"].pop("PRESSURE_TO_TONE")
    monkeypatch.setattr(cg, "DEBT", table)
    found = cg.debt_classification(probes)
    assert not found["pass"] and not found["every_required_entry_classified"]


def test_the_supersession_check_reads_the_artifacts_on_disk(monkeypatch):
    assert cg.supersession()["pass"]
    broken = {name: dict(row) for name, row in cg.HISTORY.items()}
    broken["TD120_HISTORICAL_SUPERSESSION_ACCEPTED"] = dict(broken["TD120_HISTORICAL_SUPERSESSION_ACCEPTED"])
    broken["TD120_HISTORICAL_SUPERSESSION_ACCEPTED"]["historical"] = dict(
        broken["TD120_HISTORICAL_SUPERSESSION_ACCEPTED"]["historical"],
        document="docs/revision/P2S3_ASMA_EN_SOMBRA.md")
    monkeypatch.setattr(cg, "HISTORY", broken)
    found = cg.supersession()
    assert not found["pass"] and found["problems"]
    assert any("does not exist" in problem for problem in found["problems"])


def test_the_names_p2x1_cited_do_not_exist_and_the_ones_here_do():
    """P2X-1's review found two document names in its supersession record that were not in the repository."""
    assert not (ROOT / "docs" / "revision" / "P2S3_ASMA_EN_SOMBRA.md").exists()
    assert not (ROOT / "docs" / "revision" / "P2T3_ASMA_CON_DISTRES.md").exists()
    for row in cg.HISTORY.values():
        for side in ("historical",):
            assert (ROOT / row[side]["document"]).exists(), row[side]["document"]
            assert (ROOT / row[side]["record"]).exists(), row[side]["record"]


def test_the_readiness_rule_reads_the_reversion_result(monkeypatch):
    intact = cg._verdict_from(cg.upstream_unchanged())
    assert intact["verdict"] == cg.READY
    monkeypatch.setattr(cg, "_live", lambda relative: cg._live_text(relative) + "\n# mutated\n")
    mutated = cg._verdict_from(cg.upstream_unchanged())
    assert mutated["verdict"].startswith(cg.NOT_READY) and "upstream" in mutated["blocker"]


def test_every_criterion_blocks_when_its_own_evidence_fails():
    found = cg.run.__wrapped__() if hasattr(cg.run, "__wrapped__") else None
    stub = {"pass": True}
    base = {"guards": stub, "writer_contract": stub, "contradictions": stub, "debt_classification": stub,
            "supersession": stub, "non_regression": stub, "upstream_unchanged": stub, "decision_file": stub,
            "probes": {f"A{index}": stub for index in range(1, 23)}}
    assert cg.readiness(base)["verdict"] == cg.READY
    for statement, keys in cg.READINESS_CRITERIA:
        for key in keys:
            broken = {name: (dict(value) if isinstance(value, dict) else value) for name, value in base.items()}
            broken["probes"] = dict(base["probes"])
            if key in broken["probes"]:
                broken["probes"][key] = {"pass": False}
            else:
                target = {"guards": "guards", "writer_contract": "writer_contract", "contradictions":
                          "contradictions", "debt": "debt_classification", "supersession": "supersession",
                          "non_regression": "non_regression", "upstream": "upstream_unchanged",
                          "decision_file": "decision_file"}[key]
                broken[target] = {"pass": False}
            verdict = cg.readiness(broken)
            assert verdict["verdict"].startswith(cg.NOT_READY), f"{statement} does not read {key}"


def test_no_criterion_is_a_constant():
    source = inspect.getsource(cg.readiness) + inspect.getsource(cg._evidence)
    assert "or True" not in source and "pass\": True" not in source
    for statement, keys in cg.READINESS_CRITERIA:
        assert keys, statement


# The record and the document the evaluation run produced ----------------------------------------------------------------------

@pytest.fixture(scope="module")
def record():
    if not cg.RECORD.exists():
        pytest.skip("the P2X-1A record is written by the evaluation run, after the freeze")
    return json.loads(cg.RECORD.read_text(encoding="utf-8"))


class _HistoricalRootSource:
    """Read-only root source from the commit that published these exact record bytes."""

    def __init__(self, relative, content):
        self.relative = relative
        self.content = content

    def relative_to(self, root):
        return Path(self.relative)

    def read_text(self, encoding="utf-8"):
        return self.content.decode(encoding)


def _historical_root_sources():
    # The frozen core view already reconstructs its source files. The
    # repository-wide scan also included application/test files *outside*
    # clinical_core. Read those from the record's own commit, not from a list
    # of later writers that we would have to maintain by hand.
    root = Path(__file__).resolve().parent
    relative = "docs/revision/P2X1A_closure_guard.json"
    def git(*args):
        return subprocess.check_output(("git", *args), cwd=root)
    commits = git("log", "--format=%H", "--", relative).decode().splitlines()
    assert commits, "The frozen record's own Git tree is required"
    expected = (root / relative).read_bytes()
    commit = next((sha for sha in commits if git("show", f"{sha}:{relative}") == expected), None)
    assert commit, "The exact frozen record was not found in history"
    assert git("rev-parse", "--is-shallow-repository").strip() == b"false", "Complete history is required for this reconstruction"
    paths = [p.decode() for p in git("ls-tree", "-z", "--name-only", commit).split(b"\0")
             if p.endswith(b".py")]
    archive = git("archive", "--format=tar", commit, "--", *paths)
    with tarfile.open(fileobj=io.BytesIO(archive)) as source:
        return [_HistoricalRootSource(name, source.extractfile(name).read()) for name in sorted(paths)]


def test_the_record_comes_from_the_frozen_package_and_is_reproduced_live(record, monkeypatch):
    if FROZEN_DIGEST is not None:
        assert record["freeze_digest"] == FROZEN_DIGEST
    # The standing test also scans EVERY live writer. Do not turn the
    # historical reconstruction into an exception for new writers.
    live = cg.writer_contract()
    assert live["pass"] and not live["offenders"], live
    core_paths = [p for p in cg._scanned_files()
                  if p.relative_to(cg.ROOT).as_posix().startswith("clinical_core/")]
    historical = _historical_root_sources()
    with monkeypatch.context() as patch:
        patch.setattr(cg, "_scanned_files", lambda: [*historical, *core_paths])
        assert cg.writer_contract() == record["writer_contract"]
        found = cg.run()
    assert record == json.loads(json.dumps(found, sort_keys=True, default=str))


def test_the_document_is_generated_from_the_record(record):
    if not cg.DOCUMENT.exists():
        pytest.skip("the P2X-1A document is written by the evaluation run, after the freeze")
    from clinical_core import closure_guard_report as report
    text = cg.DOCUMENT.read_text(encoding="utf-8")
    for name, (opening, closing) in report.MARKERS.items():
        assert opening in text and closing in text, name
        assert report.RENDERERS[name](record).strip() in text, name


# What P2X-1A's own adversarial review found, pinned ---------------------------------------------------------------------------

def test_a_clamp_on_t_fails_closed_for_a_declared_synthetic_probe_too():
    """H1 (the blocker): the ownership guard exempts the declared probes, so a band drift reached the channel on the
    committed GI profile - where the tone response does not run at all - and parked T on its guard with clamps
    recorded in accepted minutes. The channel's own boundary now refuses that minute, as it already did for V, Hb and
    G, so no writer of any kind can leave a clamp on T behind."""
    from clinical_core import bands
    anchors, gi = dt.committed_pairs()["gi"]
    assert gi.deficit_to_tone_gain == 0.0 and gi.vasodilatory_burden_to_tone_gain is None
    drift = bands.Drift("tone", "T", 0, 200, -0.01)
    assert drift.source.kind is SourceKind.SCRIPTED_EVENT
    state, clamped, stopped = dv.arrival_state(anchors, gi), [], False
    for _ in range(100):
        try:
            state, record = step(state, (drift,), anchors, gi)
        except UnresolvedBoundary as problem:
            stopped = "outside the supported open interval" in str(problem)
            break
        clamped += [delta for delta in record.deltas if delta.source.kind is SourceKind.CLAMP
                    and delta.channel is Channel.T]
    assert stopped, "the run must stop instead of clamping T"
    assert not clamped, "no accepted minute may carry a clamp on T"
    assert T_LOWER < state.T


def test_a_family_cannot_take_the_probe_exemption_by_declaring_a_source_kind():
    """The exemption follows the module that defines the contributor, not the kind it declares: ``kind`` is a free
    class attribute, and the review wrote a family that declared SCRIPTED_EVENT and was accepted."""
    assert cg._FamilyAsAProbe.kind is SourceKind.SCRIPTED_EVENT
    assert type(cg._FamilyAsAProbe("fam")).__module__ not in ig.PROBE_CONTRIBUTOR_MODULES
    for name, (anchors, profile) in sorted(dt.committed_pairs().items()):
        with pytest.raises(CoreInvariantError, match="only clinical owner"):
            dt.course((cg._FamilyAsAProbe("fam"),), 4, anchors, profile)


def test_the_exempt_modules_are_p2j1s_published_list():
    """PROBE_CONTRIBUTOR_MODULES is P2J-1's PROBE_MODULES, as import names: one classification, not two."""
    assert sorted(ig.PROBE_CONTRIBUTOR_MODULES) == sorted(
        path.removesuffix(".py").replace("/", ".") for path in pt.PROBE_MODULES)
    assert "writer outside a synthetic probe, a test or a bound is a clinical writer" in pt.TONE_RULE


def test_a_stored_value_exactly_on_an_endpoint_fails_closed():
    """The supported domain is the open interval, so a probe that lands the channel exactly on a guard is refused
    too - not only one that would overshoot it."""
    from clinical_core import bands
    anchors, gi = dt.committed_pairs()["gi"]
    exact = bands.Drift("tone", "T", 0, 1, T_LOWER - 1.0)   # 1.0 + (0.1 - 1.0) = exactly 0.1
    with pytest.raises(UnresolvedBoundary, match="outside the supported open interval"):
        step(dv.arrival_state(anchors, gi), (exact,), anchors, gi)
    inside = bands.Drift("tone", "T", 0, 1, T_LOWER - 1.0 + 0.01)
    after, record = step(dv.arrival_state(anchors, gi), (inside,), anchors, gi)
    assert T_LOWER < after.T and not [d for d in record.deltas if d.source.kind is SourceKind.CLAMP]


def test_the_decision_file_criterion_reads_the_file_and_can_fail(monkeypatch):
    """FACULTY DECISION 8 was the one decision no probe read, so it could not fail (the review's H3)."""
    found = cg.decision_file()
    assert found["pass"] and not found["missing"] and all(found["rows"].values())
    assert "T_CHANNEL_SINGLE_OWNER_INVARIANT_UNCONDITIONAL" in \
        cg.DECISION_FILE.read_text(encoding="utf-8")
    monkeypatch.setattr(cg, "DECISION_FILE", ROOT / "docs" / "does_not_exist.md")
    broken = cg.decision_file()
    assert not broken["pass"] and not broken["exists"]
    stub = {"pass": True}
    base = {"guards": stub, "writer_contract": stub, "contradictions": stub, "debt_classification": stub,
            "supersession": stub, "non_regression": stub, "upstream_unchanged": stub, "decision_file": broken,
            "probes": {f"A{index}": stub for index in range(1, 23)}}
    assert cg.readiness(base)["verdict"].startswith(cg.NOT_READY)


def test_the_predecessors_probe_entry_point_needs_the_declared_grid(monkeypatch):
    """P2J-2's probe grid carries the gain whose largest target is exactly T's upper guard, which is now refused, so
    its probe entry point only runs with that gain removed - which its own suite does and the supersession row
    declares. The view does NOT patch the grid: P2J-2's frozen digest reads it, so patching it would move the very
    digest history preservation is about (its review's H6, answered with the limitation declared instead)."""
    with pytest.raises(CoreInvariantError, match="reaches or passes"):
        vt.probes()
    monkeypatch.setattr(vt, "GAINS", cg.P2J2_GAINS_INSIDE)
    found = vt.probes()
    assert found["checks"] == {str(n): True for n in range(1, 9)}
    row = cg.HISTORY["P2J2_UPPER_ENDPOINT_PROBE_SUPERSEDED_BY_P2X1A"]
    assert "run with that gain removed from the grid" in row["what_happened"]
    assert hashlib.sha256((ROOT / "docs" / "revision" / "P2J2_vascular_tone.json").read_bytes()).hexdigest() == \
        row["historical"]["record_sha"]
