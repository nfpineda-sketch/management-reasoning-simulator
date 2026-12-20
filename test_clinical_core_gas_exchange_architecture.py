"""P2O-1: the common lung-water / gas-exchange architecture (L -> G -> oxygenation -> delivery), shadow only.

The core gains two inert insertions (derived.py, integration.py), off by default; these tests pin that the live core is
the P2N-2 core plus exactly those insertions, that the default profile changes nothing, the structure's analytic
properties, the boundaries, and that the frozen record is reproduced live.
"""
import hashlib
import json
import math
from dataclasses import replace

import pytest
import reader_succession as succession

from clinical_core import blood_fluid_calibration as bf
from clinical_core import decision_pack, lactate_slice
from clinical_core import acs_migration as an
from clinical_core import acs_reference as ar
from clinical_core import derived as dv
from clinical_core import gas_exchange_architecture as go
from clinical_core import lung_water_reference as lw
from clinical_core import edema_migration as pe
from clinical_core import respiratory_drive as rd
from clinical_core import embolism_migration as em
from clinical_core import respiratory_mechanics as mc
from clinical_core import asthma_migration as sm
from clinical_core import respiratory_distress as dm
from clinical_core import distress_closure as xm
from clinical_core import asthma_distress_migration as tm
from clinical_core import oxygenation_link as om
from clinical_core import opioid_migration as un
from clinical_core import systemic_stress as ss
from clinical_core import distributive_tone as dt
from clinical_core import closure_guard as cg
from clinical_core import amendment_4 as newest
from clinical_core import tone_domain as x1
from clinical_core.state import CoreInvariantError

#: The P2O-1 freeze: the semantics, the L -> G and G -> oxygenation structures, the SYNTHETIC_ONLY region, the probes,
#: the cross-family criteria, the GI / ACS designs, the verdict and recommendation rules, the proof and every
#: clinical_core source but the downstream reports, committed before the evaluation run.
FROZEN_DIGEST = "22bb29b95714b28044c418cd8e4b5f0058d1f5065eafffc509e656ff8c6db733"

#: P2O-3 replaced declared lines of derived.py, integration.py, state.py, modules/acs_ischaemia.py and two tuple files,
#: proven byte for byte against the P2O-1 files (lung_water_reference.proved): this package's guards read the P2O-1
#: files (lw.chain, lw.p2o1_sources, lw.p2o1_bytes), never the live ones; the record is unchanged.
#: P2P-1 added files (the edema family, its mapping and analysis) and two tuple entries, proven against the P2O-3
#: files (edema_migration.proved): this package's guards read the tree as P2O-3 left it (pe.chain, pe.p2o3_sources).
#: P2P-2 changed the core (the respiratory-drive composition, inert by default) and two tuple files, proven against
#: the P2P-1 files (respiratory_drive.proved): this package's guards read the tree as P2P-1 left it (rd.chain,
#: rd.p2p1_sources).
#: P2Q-2 added files (the PE family, its mapping and analysis) and two tuple entries, proven against the P2P-2
#: files (embolism_migration.proved): this package's guards read the tree as P2P-2 left it (em.chain,
#: em.p2p2_sources).
#: P2S-2 changed the core (the common respiratory mechanics candidate, off by default) and two tuple files,
#: proven against the P2Q-2 files (respiratory_mechanics.proved): this package's guards read the tree as
#: P2Q-2 left it (mc.chain, mc.p2q2_sources).
#: P2S-3 added files (the asthma family, its mapping and analysis) and two tuple entries, proven against the
#: P2S-2 files (asthma_migration.proved): this package's guards read the tree as P2S-2 left it (sm.chain,
#: sm.p2s2_sources).
#: P2T-1 changed four common files (the respiratory distress input and its two UNSET readers), proven against
#: the P2S-3 files (respiratory_distress.proved): this package's guards read the tree as P2S-3 left it
#: (dm.chain, dm.p2s3_sources).
#: P2T-1A changed two common files (the M1 guard and the L1 sum) and two tuple files, proven against the
#: P2T-1 files (distress_closure.proved): this package's guards read the tree as P2T-1 left it
#: (xm.chain, xm.p2t1_sources).
#: P2T-3 added files (the asthma distress migration) and two tuple entries, proven against the P2T-1A files
#: (asthma_distress_migration.proved): this package's guards read the tree as P2T-1A left it (tm.chain,
#: tm.p2t1a_sources).
#: P2T-5 changed the core (the hypoventilation -> oxygenation link, off by default: one UNSET profile field) and
#: two tuple files, proven against the P2T-3 files (oxygenation_link.proved): this package's guards read the
#: tree as P2T-3 left it (om.chain, om.p2t3_sources).
#: P2W-1 changed the core (the common vasodilatory burden: one auxiliary field, one arrival anchor, one
#: provenance record and one UNSET profile reader of the tone target, the burden 0 by default) and two tuple
#: files, proven against the P2V-1 files (distributive_tone.proved): this package's guards read the tree as
#: P2V-1 left it (dt.chain, dt.p2v1_sources).
#: P2V-1 changed the core (the common systemic stress: one auxiliary field, one arrival anchor, one provenance
#: record and one UNSET profile reader, the stress 0 by default) and two tuple files, proven against the P2U-1
#: files (systemic_stress.proved): this package's guards read the tree as P2U-1 left it (ss.chain,
#: ss.p2u1_sources).
#: P2U-1 changed the core (the common central respiratory drive availability: one auxiliary field, one arrival
#: anchor and one provenance record, all at their reference 1 by default) and two tuple files, proven against the
#: P2T-5 files (opioid_migration.proved): this package's guards read the tree as P2T-5 left it (un.chain,
#: un.p2t5_sources).
_LIVE_SOURCES_P2X1A = bf.freeze_sources


def _LIVE_SOURCES_P2X1() -> dict:
    return cg.p2x1_sources(_LIVE_SOURCES_P2X1A())


def _LIVE_SOURCES_P2W1() -> dict:
    return x1.p2w1_sources(_LIVE_SOURCES_P2X1())


def _LIVE_SOURCES_P2V1() -> dict:
    return dt.p2v1_sources(_LIVE_SOURCES_P2W1())


def _LIVE_SOURCES_P2U1() -> dict:
    return ss.p2u1_sources(_LIVE_SOURCES_P2V1())


def _LIVE_SOURCES_P2T5() -> dict:
    return un.p2t5_sources(_LIVE_SOURCES_P2U1())


def _LIVE_SOURCES_P2T3() -> dict:
    return om.p2t3_sources(_LIVE_SOURCES_P2T5())


def _LIVE_SOURCES_P2T1A() -> dict:
    return tm.p2t1a_sources(_LIVE_SOURCES_P2T3())


def _LIVE_SOURCES_P2T1() -> dict:
    return xm.p2t1_sources(_LIVE_SOURCES_P2T1A())


def _LIVE_SOURCES_P2S3() -> dict:
    return dm.p2s3_sources(_LIVE_SOURCES_P2T1())


def _LIVE_SOURCES_P2S2() -> dict:
    return sm.p2s2_sources(_LIVE_SOURCES_P2S3())


def _LIVE_SOURCES_P2Q2() -> dict:
    return mc.p2q2_sources(_LIVE_SOURCES_P2S2())


def _LIVE_SOURCES_P2P2() -> dict:
    return em.p2p2_sources(_LIVE_SOURCES_P2Q2())


def _LIVE_SOURCES_P2P1() -> dict:
    return rd.p2p1_sources(_LIVE_SOURCES_P2P2())


def _LIVE_SOURCES_P2O3() -> dict:
    return pe.p2o3_sources(_LIVE_SOURCES_P2P1())


@pytest.fixture(autouse=True, scope="module")
def _p2o1_core():
    with pytest.MonkeyPatch.context() as patch:
        lw.chain(patch)
        pe.chain(patch)
        rd.chain(patch)
        em.chain(patch)
        mc.chain(patch)
        sm.chain(patch)
        dm.chain(patch)
        xm.chain(patch, historical=False)
        tm.chain(patch)
        om.chain(patch)
        un.chain(patch)
        ss.chain(patch)
        dt.chain(patch)
        x1.chain(patch)
        cg.chain(patch)
        newest.chain(patch)
        succession.install(patch)
        patch.setattr(bf, "freeze_sources", lambda: lw.p2o1_sources(_LIVE_SOURCES_P2O3()))
        yield


# The frozen package and its proof -------------------------------------------------------------------------------------------

def test_the_package_is_frozen():
    sources = bf.freeze_sources()
    assert go.OWN[0] in sources and go.REPORT not in sources
    assert go.REPORT in lactate_slice.DOWNSTREAM_REPORTS
    assert {go.OWN[0], go.REPORT} <= set(decision_pack.PACK_DIGEST_EXCLUDED)
    assert hashlib.sha256(go.P2N2_RECORD.read_bytes()).hexdigest() == go.P2N2_RECORD_SHA
    if FROZEN_DIGEST is not None:
        assert go.freeze_digest() == FROZEN_DIGEST, "a source, a rule or a probe changed after the freeze"


def test_the_core_is_the_p2n2_core_plus_exactly_the_declared_insertions():
    assert go.proofs() == {go.DERIVED: True, go.INTEGRATION: True}
    for relative in go.CORE_FILES:
        assert go.INSERTIONS_AT_P2O1[relative] is not None
        assert go.insertions_digest(relative) == go.INSERTIONS_AT_P2O1[relative]
        assert hashlib.sha256(go.p2n2_text(relative).encode("utf-8")).hexdigest() == go.CORE_AT_P2N2[relative]
    mapped = go.p2n2_sources(bf.freeze_sources())
    assert go.OWN[0] not in mapped
    for relative, sha in {**go.CORE_AT_P2N2, **go.TUPLE_AT_P2N2}.items():
        assert mapped[relative] == sha


@pytest.mark.parametrize("relative, old, new", [
    # a change outside the insertions
    (go.DERIVED, "OUTPUT_EPSILON = 1e-9", "OUTPUT_EPSILON = 1e-8"),
    # an insertion no longer guarded
    (go.DERIVED, "    if gas_exchange_active(profile):\n        spo2 = oxygenation(",
     "    if True:\n        spo2 = oxygenation("),
    (go.INTEGRATION, "if channel is Channel.G and lung_water_gas_exchange_active(profile):", "if channel is Channel.G:"),
    # an inserted field on by default
    (go.DERIVED, "lung_water_to_gas_exchange_gain: float | None = None",
     "lung_water_to_gas_exchange_gain: float | None = 1.0"),
    # an inserted function changed after the freeze
    (go.DERIVED, "1.0 / (1.0 + profile.oxygen_response_loss_per_gas_exchange_unit",
     "2.0 / (1.0 + profile.oxygen_response_loss_per_gas_exchange_unit"),
])
def test_the_proof_notices_any_other_change(relative, old, new):
    live = go._live(relative)
    mutated = live.replace(old, new)
    assert mutated != live
    assert not go.proved(relative, mutated)


def test_the_default_profile_keeps_every_p2o1_path_off():
    p = dv.DEFAULT_PROFILE
    assert all(getattr(p, name) is None for name in go.REFERENCE)
    assert not dv.gas_exchange_active(p) and not dv.lung_water_gas_exchange_active(p)
    for name in go.REFERENCE:
        status, text = dv.PARAMETERS[name]
        assert status == dv.PROVISIONAL and text.startswith("UNSET (P2O-1)") and "not approved" in text


@pytest.mark.parametrize("changes", [
    {"spo2_per_gas_exchange_unit": 5.0},
    {"oxygen_response_loss_per_gas_exchange_unit": 0.5},
    {"spo2_per_gas_exchange_unit": 0.0, "oxygen_response_loss_per_gas_exchange_unit": 0.5},
    {"lung_water_to_gas_exchange_gain": 1.0},
    {"lung_water_to_gas_exchange_gain": -1.0, "spo2_per_gas_exchange_unit": 5.0,
     "oxygen_response_loss_per_gas_exchange_unit": 0.5},
    {"spo2_per_gas_exchange_unit": 5.0, "oxygen_response_loss_per_gas_exchange_unit": -0.1},
])
def test_the_profile_refuses_a_partial_or_invalid_gas_exchange(changes):
    with pytest.raises(CoreInvariantError):
        replace(dv.DEFAULT_PROFILE, **changes)


# The structure, analytically ------------------------------------------------------------------------------------------------

def _old_spo2(fio2, anchors, profile):
    oxygen = max(0.0, fio2 - profile.room_air_fio2) - max(0.0, anchors.fio2 - profile.room_air_fio2)
    return min(100.0, max(0.0, anchors.spo2 + profile.spo2_per_fio2 * oxygen))


@pytest.mark.parametrize("anchors", [go.NEUTRAL, go.ON_OXYGEN])
def test_oxygenation_is_exact_at_arrival_never_better_with_g_never_worse_with_fio2(anchors):
    for point in go.one_d_points():
        p = go.gas_profile(dv.DEFAULT_PROFILE, **point)
        for fio2 in (0.21, 0.3, 0.4, 0.6, 1.0):
            if fio2 < anchors.fio2:
                continue
            assert dv.oxygenation(0.0, fio2, anchors, p) == _old_spo2(fio2, anchors, p)
            assert dv.oxygenation(-1.0, fio2, anchors, p) == _old_spo2(fio2, anchors, p)
            values = [dv.oxygenation(g, fio2, anchors, p) for g in (0.0, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0)]
            assert all(b <= a for a, b in zip(values, values[1:]))
            assert all(b < a for a, b in zip(values, values[1:]) if 0.0 < a < 100.0)
        for g in (0.0, 0.5, 2.0, 8.0):
            curve = [dv.oxygenation(g, f, anchors, p) for f in (0.21, 0.3, 0.4, 0.6, 1.0) if f >= anchors.fio2]
            assert all(b >= a for a, b in zip(curve, curve[1:]))
            retained = dv.oxygen_response_retained(g, p)
            assert 0.0 < retained <= 1.0 and (retained < 1.0) == (g > 0.0 and p.oxygen_response_loss_per_gas_exchange_unit > 0.0)


def test_the_coupling_sums_to_k_times_lung_water_above_arrival_and_ignores_water_below_it():
    p = go.gas_profile(dv.DEFAULT_PROFILE)
    k = p.lung_water_to_gas_exchange_gain
    path = [0.0, 0.3, 0.9, 1.4, 1.1, 0.4, 0.0, -0.5, -0.2, 0.6]
    total = 0.0
    for before, after in zip(path, path[1:]):
        step_ = dv.lung_water_gas_exchange(before, after, p)
        total += step_
        assert math.isclose(total, k * max(0.0, after), abs_tol=1e-12)
        if after < before:
            assert step_ <= 0.0       # lung water improving never worsens G


def test_the_boundaries_hold():
    b = go.boundaries()
    assert b["pass"], b
    assert b["readers_in_derived"]["G"] == ["_perfusion"] and b["core_G_writers"] == 1
    assert not b["disease_terms_in_core_insertions"] and not b["family_modules_writing_G"]


def test_one_d_region_has_no_cartesian_product():
    points = go.one_d_points()
    assert len(points) == 1 + sum(len(v) - 1 for v in go.ONE_D.values())
    for point in points[1:]:
        assert sum(point[k] != go.REFERENCE[k] for k in go.REFERENCE) == 1


def test_the_l_to_g_forms_were_compared_and_only_the_first_order_term_kept():
    selected = [k for k, v in go.L_TO_G_FORMS.items() if v["status"] == "SELECTED"]
    assert selected == ["linear_first_order"]
    assert all(v["status"] == "ELIMINATED" and v["why"] for k, v in go.L_TO_G_FORMS.items() if k not in selected)


# The frozen evaluation ----------------------------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def record():
    if not go.RECORD.exists():
        pytest.skip("the P2O-1 record is written by the evaluation run, after the freeze")
    return json.loads(go.RECORD.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def result():
    return json.loads(json.dumps(go.run(), sort_keys=True))


def test_the_record_comes_from_the_frozen_package_and_is_reproduced_live(record, result):
    assert record["freeze_digest"] == FROZEN_DIGEST
    assert result == record


def test_the_verdict_follows_the_predeclared_rule(record):
    judged = record["verdict"]
    ready = all(judged["criteria"].values()) and all(judged["extra"].values())
    assert judged["verdict"].startswith("COMMON_GAS_EXCHANGE_ARCHITECTURE_READY") == ready
    assert record["recommendation"] == (go.recommendation(ready, record["congestion_generation"]))
    assert all(not s["approved"] for s in record["design"]["parameter_status"].values())


def test_the_document_is_generated_from_the_record(record):
    from clinical_core import gas_exchange_architecture_report as report
    text = go.DOCUMENT.read_text(encoding="utf-8")
    for name, render in report.RENDERERS.items():
        assert report.apply(text, name, render(record)) == text, name
    assert "PENDIENTE" not in text and "FREEZE_" not in text


# The adversarial review (P2O-1), pinned on the frozen package ---------------------------------------------------------------
# P2O1_INTERCAMBIO_GASEOSO_COMUN.md §20. No refreeze: the physiology and the evaluation are unchanged; what the review
# found is pinned here, outside the frozen sources, and declared.

#: The two core files as P2O-1 froze them (5d1db63), byte for byte. go.proved strips whole lines and pins the inserted
#: nodes' AST without their positions (review M1): alone it would accept code sharing a line with an insertion or a moved
#: guard. This pin closes that gap for the whole suite: the closed packages' P2N-2 views are exact while it holds.
CORE_AT_P2O1 = {go.DERIVED: "6bc0d392df3a49c0c4251131a58292d45a12e0d509b0e77a0d51a0d1d8cbddb8",
                go.INTEGRATION: "c5ad9593408a89df6b5f5d69a4a2730364e1238db2644b2239d1cf2187774e6b"}


def test_review_the_live_core_bytes_are_pinned_so_a_shared_line_or_a_moved_guard_cannot_pass():
    for relative, sha in CORE_AT_P2O1.items():
        assert hashlib.sha256(lw.p2o1_bytes(relative)).hexdigest() == sha      # P2O-3: the proven P2O-1 bytes
    live = go._live(go.DERIVED)
    shared_line = live.replace("    oxygen_response_loss_per_gas_exchange_unit: float | None = None\n",
                               "    oxygen_response_loss_per_gas_exchange_unit: float | None = None; spo2_per_fio2 = 99.0\n")
    moved = live.replace("    if gas_exchange_active(profile):\n        spo2 = oxygenation(state.G, state.fio2, anchors, profile)\n"
                         "    delivery_rel = relative_delivery(output_rel, state.hb, spo2, anchors)\n",
                         "    delivery_rel = relative_delivery(output_rel, state.hb, spo2, anchors)\n"
                         "    if gas_exchange_active(profile):\n        spo2 = oxygenation(state.G, state.fio2, anchors, profile)\n")
    for mutated in (shared_line, moved):
        assert mutated != live
        # Known limitation of the line-based strip (declared, TD-113 (9)): go.proved alone accepts these...
        assert go.proved(go.DERIVED, mutated)
        # ...the byte pin does not.
        assert hashlib.sha256(mutated.encode("utf-8")).hexdigest() != CORE_AT_P2O1[go.DERIVED]


def test_review_known_limitation_a_g_guard_clamp_parts_g_from_lung_water(record):
    from clinical_core.bands import Drift
    p = go.probe_profile(lung_water_to_gas_exchange_gain=2.0)
    states, records = go.course((Drift("review-l", "L", 0, 40, 0.2),), 400, go.NEUTRAL, p)
    clamps = sum(1 for r in records for d in r.deltas if d.channel.value == "G" and d.source.kind.value == "clamp")
    last = states[-1]
    assert clamps > 0 and last.L > 0.0 and last.G < 0.0                     # G no longer k x max(0, L)
    assert dv.derive(last, go.NEUTRAL, p).spo2 == go.NEUTRAL.spo2            # lung water above arrival, arrival SpO2
    # Every frozen course stays far from the guard: the evaluation is unaffected.
    g_max = max([r["G"] for run in record["acs"]["runs"].values() for r in run["rows"]]
                + [r["G_max"] for r in record["cross_family"]["rows"].values()])
    assert g_max < 0.25 * 10.0


def test_review_the_p2n2_fluid_probe_itself_generates_no_lung_water():
    """The recommendation rule names P2N-2's fluid probe (a failing pump, P 0.7); the frozen run read the ACS arrival
    (P 1). The probe the rule names gives the same answer: the common coupling produces no L, the gap is open."""
    anchors, profile = ar.anchors(), go.gas_profile(ar.common_profile())
    start = dv.arrival_state(anchors, profile).evolve(P=an.FLUID["pump_failure_P"])
    for volume in (1000.0, 4000.0):
        bag = replace(an._bag(), volume_ml=volume, untimed_rate_ml_per_min=volume / an.FLUID["duration_min"])
        states, _ = an.course((bag,), an.HORIZON, anchors, profile, start)
        assert max(s.L for s in states) == 0.0 and max(s.G for s in states) == 0.0
        assert max(dv.preload_position(s, anchors, profile) for s in states) < profile.congestion_preload_knee


def test_review_acid_burden_and_debt_never_move_g_while_lung_water_does():
    from clinical_core.bands import BloodLoss, Demand, Drift
    items = (Drift("review-l2", "L", 0, 60, 0.01),)
    base, _ = go.course(items, 60, go.NEUTRAL, go.probe_profile())
    loaded, _ = go.course(items + (BloodLoss("review-b", 0, 60, 8.0), Demand("review-d", 0, 60, 1.5)), 60, go.NEUTRAL,
                          go.probe_profile())
    assert loaded[-1].aux.metabolic_acid_burden > base[-1].aux.metabolic_acid_burden and loaded[-1].D > base[-1].D
    assert base[-1].G > 0.0 and [s.G for s in base] == [s.G for s in loaded]


def test_review_the_oxygen_response_is_attenuated_only_by_r(record):
    o56 = record["probes"]["O5_O6"]
    assert o56["attenuated_when_r_positive"]
    # "severe_incomplete" alone also holds at r = 0 (the s offset): the attenuation is r's alone.
    zero_r = [r for r in o56["rows"] if r["point"]["oxygen_response_loss_per_gas_exchange_unit"] == 0.0]
    assert zero_r and all(r["first_step"]["8.0"] == r["first_step"]["0.0"] for r in zero_r
                          if r["curves"]["0.0"][1] < 100.0)


def test_review_severe_g_reaches_the_adopted_consciousness_ladder():
    """derive's ADOPTED absolute oxygen ladder (87 / 80) now reads G through SpO2: declared for the faculty (§18)."""
    p = go.probe_profile()
    arrival = dv.arrival_state(go.NEUTRAL, p)
    levels = [dv.derive(arrival.evolve(G=g), go.NEUTRAL, p).consciousness_level for g in (0.0, 2.0, 2.2, 4.0)]
    assert levels == [0, 0, 1, 2]


def test_review_the_sign_fingerprints_of_three_families_coincide_and_are_declared(record):
    f = record["cross_family"]["fingerprints"]
    assert f["asthma"] == f["anaphylaxis"] == f["pulmonary_embolism"]
    assert len({tuple(v) for v in f.values()}) == 5
