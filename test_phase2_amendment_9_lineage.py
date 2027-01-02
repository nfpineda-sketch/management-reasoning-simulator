"""Real A9 lineage, independently of the historical A8 report or preview."""
import json
from pathlib import Path

import pytest
import runtime_shadow as rs
import runtime_shadow_evidence as ev
import runtime_authority_pair as pair
from test_core_stage import NEWEST as newest, declared_active_status


@pytest.mark.real_core_lineage
def test_a9_actual_gate_and_record():
    active = rs.CORE_LINEAGE[-1]
    assert active.version_id == "PHASE2_AMENDMENT_9"
    record = json.loads((Path(__file__).resolve().parent / active.record).read_text())
    assert record["amended"]["core_digest"] == active.digest == newest.amended_core_digest_now()
    verdict = ev.core_lineage_verdict()
    certified = declared_active_status() == rs.CERTIFIED
    assert verdict["active_core"] == active.version_id
    assert verdict["status"] == declared_active_status()
    assert verdict["historical_closure_verifies"] and verdict["active_core_in_lineage"]
    assert verdict["active_core_recomputes"] is True
    assert verdict["active_core_certified"] is certified
    assert verdict["failed"] == ([] if certified else ["active_core_certified"])
    assert verdict["ok"] is certified


def test_rebound_candidate_excludes_superseded_a9_bytes():
    active = rs.CORE_LINEAGE[-1]
    assert active.version_id == "PHASE2_AMENDMENT_9"
    assert [digest for version, digest in pair.REBOUND_CORES
            if version == active.version_id] == [active.digest]
    stale = "49142180"  # the earlier A9 pin, not a second accepted member
    assert not any(digest.startswith(stale) for digest in pair.accepted_lineage_digests())
    assert len({version for version, _ in pair.REBOUND_CORES}) == len(pair.REBOUND_CORES)
