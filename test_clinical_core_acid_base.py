"""Phase 2 shadow core, P2K-2: the metabolic acid burden and the effective-ventilation core.

These tests pin the acid-base physiology in the core (off by default, all three gains or none, the burden a dynamic state
produced by the effective deficit and cleared first-order, never negative, no repayment rule), the retirement of every
lactate, D and W-channel path into the candidate RR, the separation of drive, RR and W, PaCO2 anchored and pH from HCO3
and PaCO2, the structural probes A-H, the predeclared candidates and their construction, the analytic arrival, the
factorized reconstruction against the core, the default-profile non-regression, the AST proof of P2K-2's insertions and
the dependency maps the closed packages rest on, and the policy: nothing approved.
"""
import ast
import hashlib
import inspect
import json
import math
from dataclasses import fields, replace

import pytest
import reader_succession as succession

from clinical_core import acid_base as ab
from clinical_core import blood_fluid_calibration as bf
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
from clinical_core import decision_pack, lactate_slice
from clinical_core import derived as dv
from clinical_core import integration
from clinical_core import vascular_tone as vt
from clinical_core.derived import DEFAULT_PROFILE, PARAMETERS, CoreProfile, arrival_state, derive, respiration
from clinical_core.integration import step
from clinical_core.state import (ARRIVAL_LAYERS, AUXILIARY_FIELDS, CASE_PARAMETERS, AuxiliaryState, CoreInvariantError,
                                 UnresolvedBoundary)

ROOT = ab.ROOT
SOURCE = ROOT / "clinical_core" / "acid_base.py"
#: The P2K-2 freeze: the faculty decisions, the semantics, the predeclared candidates and their rules, the probes, the
#: reconstruction, identifiability and verdict rules, the AST proof and every clinical_core source but the downstream
#: reports, committed before any clinical respiratory trajectory was read.
FROZEN_DIGEST = "7540ee76a681d272e8ac290781771d83d19c1562ea152209c88809aa4e8b710c"
C57, C72 = ab.C57, ab.C72
GAINS = ("deficit_to_acid_gain", "acid_clearance_tau_min", "acid_to_drive_gain")


#: P2O-1 inserted its declared, inert names into derived.py and integration.py, proven byte for byte against the P2N-2
#: files (gas_exchange_architecture.proved): this package's guards read the P2N-2 core (go.p2n2_text, go.p2n2_sources,
#: go.p2n2_unchanged), never the live one; the record is unchanged.
#: P2O-3 replaced declared lines of derived.py, integration.py, state.py, modules/acs_ischaemia.py and two tuple
#: files, proven byte for byte against the P2O-1 files (lung_water_reference.proved): this package's guards read
#: the P2O-1 files through P2O-1's view of the P2N-2 core (lw.chain, lw.p2o1_sources); the record is unchanged.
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


def _LIVE_SOURCES_P2O1() -> dict:
    return lw.p2o1_sources(_LIVE_SOURCES_P2O3())


@pytest.fixture(autouse=True, scope="module")
def _p2n2_core():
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
        patch.setattr(vt, "_live", go.p2n2_text)
        patch.setattr(bf, "freeze_sources", lambda: go.p2n2_sources(_LIVE_SOURCES_P2O1()))
        yield


@pytest.fixture(scope="module")
def probes():
    return ab.probes()


def _active(**changes):
    return ab.candidate_profile(2.0, 19.4, 120.0, base=replace(DEFAULT_PROFILE, oxygen_extraction_reserve=ab.RESERVE),
                                **changes)


# The frozen package ------------------------------------------------------------------------------------------------------

def _freeze_digest_at_p2k2() -> str:
    """acid_base.freeze_digest's formula on the sources P2K-2 froze: P2K-3's, P2K-4's and P2K-5's modules, added later,
    left out, and the two tuple-only files at their P2K-2 hashes while only their tuples changed
    (encephalopathy_architecture.p2l1_sources, consciousness_audit.p2k5_sources, respiratory_monotonicity.p2k4_sources,
    ventilation_filter.p2k3_sources, then ventilation_surface.p2k2_sources; the
    tuple content is pinned in test_clinical_core_rr_audit)."""
    from clinical_core import consciousness_audit as ca
    from clinical_core import collapse_audit as cm
    from clinical_core import collapse_architecture as cy
    from clinical_core import acs_migration as an
    from clinical_core import encephalopathy_architecture as ea
    from clinical_core import respiratory_monotonicity as rm
    from clinical_core import ventilation_filter as vf
    from clinical_core import ventilation_surface as vs
    sources = vs.p2k2_sources(vf.p2k3_sources(rm.p2k4_sources(ca.p2k5_sources(ea.p2l1_sources(cm.p2l2_sources(cy.p2m1_sources(an.p2m2_sources(bf.freeze_sources()))))))))
    text = json.dumps({"revision": ab.REVISION, "p2k1": hashlib.sha256(ab.P2K1_RECORD.read_bytes()).hexdigest(),
                       "design": ab.design(), "sources": sources}, sort_keys=True,
                      default=str)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def test_the_package_is_frozen():
    sources = bf.freeze_sources()
    assert "clinical_core/acid_base.py" in sources and "clinical_core/derived.py" in sources
    assert "clinical_core/acid_base_report.py" in lactate_slice.DOWNSTREAM_REPORTS
    assert {"clinical_core/acid_base.py", "clinical_core/acid_base_report.py"} <= set(decision_pack.PACK_DIGEST_EXCLUDED)
    assert ab.p2k1_record()["freeze_digest"] == ab.P2K1_DIGEST
    # The recomputation is acid_base.freeze_digest's own formula (its source unchanged since P2K-2).
    assert "bf.freeze_sources()}, sort_keys=True, default=str)" in inspect.getsource(ab.freeze_digest)
    if FROZEN_DIGEST is not None:
        assert _freeze_digest_at_p2k2() == FROZEN_DIGEST, "a source, a rule or a candidate changed after the freeze"


def test_the_faculty_decisions_and_the_carried_uncertainty_are_recorded():
    assert {"acid_state", "acid_dynamics", "lactate", "d", "drive_rr_w", "w", "paco2", "ph", "w_leak", "hypoxaemia",
            "lgn", "support", "upstream", "early_stop", "scope"} <= set(ab.FACULTY)
    assert ab.CARRIED["baroreflex_gain"] == {"1": [0.25, 0.5], "1.1": [0.25, 0.5, 1.0, 1.5]}
    assert ab.CARRIED["map_set"] == [80.0, 90.0, 100.0] and ab.CARRIED["approved"] == []
    assert "not FACULTY_APPROVED" in ab.FACULTY["acid_state"] and "not collapsed" in ab.FACULTY["carried"]
    assert ab.STATUS["bicarbonate_reference"] == "COMMON_REFERENCE_PROVISIONAL"
    assert ab.STATUS["hypoxaemic_drive"] == "HYPOXEMIC_DRIVE_DEFERRED" and ab.STATUS["lgn"] == "GENERALIZATION_PATH_RESERVED"
    assert ab.STATUS["support"] == "FUTURE_GENERALIZATION_REQUIREMENT" and ab.STATUS["approved"] == "none FACULTY_APPROVED"


# The core: off by default, all or nothing --------------------------------------------------------------------------------

def test_the_acid_base_physiology_is_off_by_default_and_declared_whole():
    assert not dv.acid_base_active(DEFAULT_PROFILE)
    assert all(getattr(DEFAULT_PROFILE, name) is None for name in GAINS)
    assert DEFAULT_PROFILE.bicarbonate_reference_meq_l == 24.0 and DEFAULT_PROFILE.ventilation_efficiency == 1.0
    for name in GAINS:
        with pytest.raises(CoreInvariantError):
            replace(DEFAULT_PROFILE, **{name: 1.0})
    with pytest.raises(CoreInvariantError):
        _active(acid_clearance_tau_min=0.5)
    for bad in (0.0, 1.5):
        with pytest.raises(CoreInvariantError):
            _active(ventilation_efficiency=bad)
    for name in ("bicarbonate_reference_meq_l", "paco2_reference_mmhg", "rr_drive_saturation"):
        assert "PROVISIONAL" in PARAMETERS[name][0].upper() or PARAMETERS[name][0] == dv.PROVISIONAL
    assert "COMMON_REFERENCE_PROVISIONAL" in PARAMETERS["bicarbonate_reference_meq_l"][1]
    assert "not FACULTY_APPROVED" in PARAMETERS["bicarbonate_reference_meq_l"][1]
    assert set(PARAMETERS) == {f.name for f in fields(CoreProfile)}
    with pytest.raises(CoreInvariantError):
        respiration(arrival_state(ab.PROBE_ANCHORS, DEFAULT_PROFILE), ab.PROBE_ANCHORS, DEFAULT_PROFILE)


def test_the_new_case_parameters_and_the_auxiliary_burden_are_declared():
    # Candidate inputs, outside the case-parameter / migration registry until the faculty adopts the physiology.
    for name in ab.CANDIDATE_INPUTS:
        assert name not in CASE_PARAMETERS and getattr(vt.NEUTRAL, name) is None
    assert "intrinsic_respiratory_rate" in ARRIVAL_LAYERS["physiological_reference"]
    assert {"arrival_bicarbonate", "arrival_paco2"} <= set(ARRIVAL_LAYERS["arrival_dynamic_state"])
    assert "metabolic_acid_burden" in AUXILIARY_FIELDS and "metabolic_acid_burden" in dv.AUXILIARY_SOURCES
    with pytest.raises(CoreInvariantError):
        AuxiliaryState(metabolic_acid_burden=-0.1)
    with pytest.raises(CoreInvariantError):
        replace(ab.PROBE_ANCHORS, arrival_paco2=0.0)
    for bad in (-1.0, 0.0, math.inf, math.nan):
        with pytest.raises(CoreInvariantError):
            replace(vt.NEUTRAL, intrinsic_respiratory_rate=bad)
        with pytest.raises(CoreInvariantError):
            replace(vt.NEUTRAL, arrival_paco2=bad)


def test_the_arrival_burden_comes_from_the_bicarbonate_never_the_lactate():
    for case, hco3 in ((C57, 17.3), (C72, 19.8)):
        assert ab.authored_gas(case)["hco3"] == hco3
        assert math.isclose(ab.arrival_burden(case), 24.0 - hco3)
    import clinical_cases
    for case in (C57, C72):
        result = clinical_cases.variant_by_id(case)["investigations"]["abg"]["result"]
        gas = ab.authored_gas(case)
        assert (result["ph"], result["paco2_mm_hg"], result["bicarbonate_mmol_l"]) == (gas["ph"], gas["paco2"], gas["hco3"])
    high = replace(ab.PROBE_ANCHORS, lactate=6.0)
    assert dv.arrival_acid_burden(high, _active()) == dv.arrival_acid_burden(ab.PROBE_ANCHORS, _active()) == 4.0
    assert "lactate" not in inspect.getsource(dv.arrival_acid_burden).split('"""')[-1]


def test_the_burden_dynamics_produce_from_the_deficit_and_clear_first_order():
    p = _active()
    k, tau = p.deficit_to_acid_gain, p.acid_clearance_tau_min
    assert dv.acid_burden_after_minute(0.0, 0.0, p) == 0.0, "no deficit, no burden, no production"
    assert dv.acid_burden_after_minute(4.0, 0.3, p) == 4.0 + k * 0.3 - 4.0 / tau
    assert dv.acid_burden_after_minute(4.0, 0.5, p) > dv.acid_burden_after_minute(4.0, 0.3, p), "more deficit, more acid"
    # The burden may fall while a deficit lasts (clearance above production): no no-repayment rule.
    assert dv.acid_burden_after_minute(10.0, 0.1, p) < 10.0
    for a in (0.0, 0.1, 5.0, 30.0):
        assert dv.acid_burden_after_minute(a, 0.0, replace(p, acid_clearance_tau_min=1.0)) >= 0.0
    source = inspect.getsource(dv.acid_burden_after_minute) + inspect.getsource(integration._acid_burden)
    for forbidden in ("state.D", "lactate", "no_repayment", "withdrawn"):
        assert forbidden not in source.split('"""')[-1]


def test_the_core_integrates_the_burden_from_the_deficit_d_integrates():
    p = _active()
    state = arrival_state(ab.PROBE_ANCHORS, p).evolve(P=0.3)
    for _ in range(5):
        before = state
        delivery = dv.effective_delivery(derive(before, ab.PROBE_ANCHORS, p).delivery_rel, ab.PROBE_ANCHORS)
        deficit = dv.effective_oxygen_deficit(before.aux.oxygen_demand, delivery, p.oxygen_extraction_reserve)
        state, record = step(state, (), ab.PROBE_ANCHORS, p)
        assert deficit > 0.0
        assert state.aux.metabolic_acid_burden == dv.acid_burden_after_minute(before.aux.metabolic_acid_burden, deficit, p)
        assert "metabolic_acid_burden" in {c.quantity for c in record.auxiliary}
    off = arrival_state(ab.PROBE_ANCHORS, DEFAULT_PROFILE).evolve(P=0.3)
    for _ in range(5):
        off, _ = step(off, (), ab.PROBE_ANCHORS, DEFAULT_PROFILE)
    assert off.aux.metabolic_acid_burden == 4.0, "held while the physiology is off"


# No lactate, D or W channel in the candidate RR; drive, RR and W distinct -----------------------------------------------

def test_the_candidate_rr_reads_the_burden_only(probes):
    for name in ("respiratory_drive", "rate_from_drive", "respiration"):
        body = inspect.getsource(getattr(dv, name)).split('"""')[-1]
        for forbidden in ("lactate", "state.D", "state.W", "sympathetic", "pressure", ".hr"):
            assert forbidden not in body, (name, forbidden)
    assert probes["B"]["rr_unchanged"] and probes["B"]["lactate_raised"]
    assert probes["C"]["rr_unchanged"] and probes["W_channel"]["rr_unchanged"]
    assert probes["A"]["drive_rises"] and probes["A"]["rr_rises"] and probes["A"]["deficit"] == 0.0
    assert probes["D"]["burden_falls"] and probes["D"]["rr_falls"] and probes["D"]["lactate_stays_high"]


def test_drive_rr_and_w_are_three_quantities(probes):
    r = respiration(ab._probe_state(8.0), ab.PROBE_ANCHORS, ab.PROBE_PROFILE)
    assert r.drive != r.respiratory_rate != r.ventilation
    assert probes["E1"]["w_at_most_1"] and probes["E1"]["rr_above_intrinsic"] and probes["E1"]["paco2_above_arrival"]
    # Review: the efficiency acts in the core (the arrival anchor is read at the reference efficiency, so a constant
    # efficiency does not cancel): at the same burden, a lower efficiency is a lower W, a higher PaCO2, a lower pH.
    state = ab._probe_state(8.0)
    full, half = (respiration(state, ab.PROBE_ANCHORS, replace(ab.PROBE_PROFILE, ventilation_efficiency=e))
                  for e in (1.0, 0.5))
    assert full.respiratory_rate == half.respiratory_rate and math.isclose(half.ventilation, full.ventilation / 2)
    assert math.isclose(half.paco2, 2 * full.paco2) and half.ph < full.ph and half.resting_paco2 == full.resting_paco2
    assert probes["E2"]["paco2_rises"] and probes["E2"]["rr_rises"] and probes["E2"]["w_falls_below_1"]
    assert probes["F"]["w_rises"] and probes["F"]["rr_unchanged"] and probes["F"]["paco2_falls"]
    assert probes["G"]["w_falls"] and probes["G"]["paco2_rises"]
    # RR rises smoothly and monotonically with the drive, slope 1 at no drive, toward intrinsic + S; rr_max only guards.
    rates = [dv.rate_from_drive(d, 16.0, DEFAULT_PROFILE) for d in (0.0, 1.0, 5.0, 20.0, 100.0, 1e4)]
    assert rates[0] == 16.0 and all(b > a for a, b in zip(rates, rates[1:-1])) and rates[-1] <= 16.0 + 25.0
    assert math.isclose(dv.rate_from_drive(1e-6, 16.0, DEFAULT_PROFILE) - 16.0, 1e-6, rel_tol=1e-5)


def test_paco2_is_exact_at_arrival_and_ph_follows_hco3_and_paco2(probes):
    assert probes["H"]["arrival_exact"] and probes["H"]["ph_formula"]
    assert probes["H"]["more_acid_lower_ph"] and probes["H"]["lower_paco2_higher_ph"]
    for case in (C57, C72):
        rec = ab.ph_reconstruction(case)
        assert abs(rec["error"]) < 0.0015, "within the bank's 0.1 mEq/L rounding of HCO3"
    assert math.isclose(ab.ph_reconstruction(C57)["derived_ph"], 6.1 + math.log10(17.3 / (0.03 * 31)))


def test_without_a_pulse_there_is_no_breathing_and_no_paco2():
    p = _active()
    state = arrival_state(ab.PROBE_ANCHORS, p)
    from clinical_core.state import RhythmState
    pulseless = state.evolve(R=RhythmState.asystole(), terminal_since=0)
    r = respiration(pulseless, ab.PROBE_ANCHORS, p)
    assert r.respiratory_rate == 0.0 and r.ventilation == 0.0 and r.paco2 is None and r.ph is None
    assert derive(pulseless, ab.PROBE_ANCHORS, p).respiratory_rate == 0.0


def test_no_bicarbonate_left_stops_the_run():
    p = _active()
    state = arrival_state(ab.PROBE_ANCHORS, p)
    with pytest.raises(UnresolvedBoundary):
        respiration(state.evolve(aux=replace(state.aux, metabolic_acid_burden=24.0)), ab.PROBE_ANCHORS, p)


def test_the_arrival_rr_is_reported_not_forced():
    p = _active()
    anchors = replace(ab.PROBE_ANCHORS, respiratory_rate=24.0)
    split = dv.respiratory_rate_decomposition(anchors, p)
    assert split["model_rr"] != split["authored_rr"] and math.isclose(split["mismatch"], split["model_rr"] - 24.0)
    view = dv.check_arrival_reconstruction(anchors, p)
    assert view.respiratory_rate == split["model_rr"]
    # Off, the P2K-1 RR still reproduces the authored arrival RR exactly; the requirement is dropped only under exactly
    # acid_base_active(profile), which the AST proof pins (test_the_proof_rejects_the_reviews_mutations).
    off = replace(DEFAULT_PROFILE, oxygen_extraction_reserve=ab.RESERVE)
    assert dv.check_arrival_reconstruction(anchors, off).respiratory_rate == 24.0
    assert "expected.pop(\"respiratory_rate\")" in inspect.getsource(dv.check_arrival_reconstruction)


# Predeclared candidates and their construction ---------------------------------------------------------------------------

def test_the_candidates_are_the_predeclared_ones_and_their_rules_reproduce_them():
    assert ab.INTRINSIC_RR == (12.0, 16.0, 20.0) and ab.ACID_TAUS == (60.0, 120.0, 240.0)
    assert all(math.isclose(a, b) for a, b in zip(ab.drive_gain_support(), ab.DRIVE_GAINS))
    assert ab.steady_burden_support() == ab.STEADY_BURDENS == (13.4, 19.4, 28.0)
    gains = ab.exact_arrival_gains()
    assert min(gains.values()) >= ab.DRIVE_GAINS[0] and max(gains.values()) <= ab.DRIVE_GAINS[-1]
    deficits = ab.arrival_deficits()
    assert {k: round(v, 9) for k, v in deficits.items()} == {f"{C57} x1": 0.4, f"{C72} x1": 0.15, f"{C57} x1.1": 0.5,
                                                             f"{C72} x1.1": 0.25}
    assert len(ab.acid_pairs()) == 9 and ab.EFFICIENCY == 1.0 and ab.ARRIVAL_TOLERANCE == 3.0
    p = ab.candidate_profile(2.0, 19.4, 120.0)
    assert math.isclose(p.deficit_to_acid_gain * p.acid_clearance_tau_min, 19.4)
    for name in ("debt_clearance_tau_min", "debt_per_delivery_deficit", "debt_to_lactate_gain", "lactate_clearance_tau_min"):
        assert getattr(p, name) == getattr(DEFAULT_PROFILE, name), "independent of the debt and lactate parameters"


def test_analytic_rejections_mark_only_impossible_values():
    assert ab.analytic_rejections(2.0, 16.0, 19.4, 120.0, 0.8, C57) == []
    assert "non-positive HCO3" in ab.analytic_rejections(2.0, 16.0, 40.0, 120.0, 0.8, C57)
    assert "negative respiratory drive" in ab.analytic_rejections(-1.0, 16.0, 19.4, 120.0, 0.8, C57)
    assert "RR saturation above the safety guard" in ab.analytic_rejections(2.0, 40.0, 19.4, 120.0, 0.8, C57)
    assert "legacy" not in inspect.getsource(ab.analytic_rejections).lower().split('"""')[-1]


def test_the_burden_series_is_the_cores_integration():
    deficits = [0.4, 0.4, 0.3, 0.0, 0.0]
    series = ab.burden_series(deficits, 6.7, 19.4, 120.0)
    p = ab.candidate_profile(1.0, 19.4, 120.0)
    assert series[0] == 6.7 and series[1] == dv.acid_burden_after_minute(6.7, 0.4, p) and len(series) == len(deficits)


# The AST proof of P2K-2's insertions and the closed packages' maps --------------------------------------------------------

def test_p2k2_changed_the_core_only_by_its_declared_inert_insertions():
    assert all(ab.proofs().values())
    assert all(ab.inert(relative) for relative in ab.CORE_FILES)
    for relative in ab.CORE_FILES:
        assert hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != ab.CORE_AT_P2K1[relative]
        live = vt._live(relative)
        assert ast.dump(ast.parse(ab.stripped_text(relative))) == ast.dump(ast.parse(ab.p2k1_text(relative)))
    derived = vt._live(ab.DERIVED)
    mutated = derived.replace("OUTPUT_EPSILON = 1e-9", "OUTPUT_EPSILON = 1e-8")
    assert ab.body_digest(ab.stripped_body(ab.DERIVED, mutated)) != ab.WHOLE_AT_P2K1[ab.DERIVED], "a change outside"
    mutated = derived.replace("rr = respiration(state, anchors, profile).respiratory_rate",
                              "rr = respiration(state, anchors, profile).respiratory_rate\n        output_rel = 1.0")
    assert ab._strip(ab.DERIVED, mutated)[1], "logic hidden in an inserted check must be noticed"
    mutated = derived + "\nOUTPUT_EPSILON = bicarbonate\n"
    assert ab.body_digest(ab.stripped_body(ab.DERIVED, mutated)) != ab.WHOLE_AT_P2K1[ab.DERIVED], \
        "a new statement that only mentions a P2K-2 name is not dropped"
    state = vt._live(ab.STATE)
    mutated = state.replace('"arrival_delivery_ratio": 1.0, "reference_preload_fraction": None}',
                            '"arrival_delivery_ratio": 0.9, "reference_preload_fraction": None}')
    assert mutated != state and ab.body_digest(ab.stripped_body(ab.STATE, mutated)) != ab.WHOLE_AT_P2K1[ab.STATE]


def _proved_text(relative, text):
    body, uninert, inserted = ab._strip(relative, text)
    return not uninert and ab.body_digest(body) == ab.WHOLE_AT_P2K1[relative] and inserted == \
        ab.INSERTIONS_AT_P2K2[relative]


#: The adversarial review's mutations (each changed the default RR or a guarantee and passed the first proof), and one
#: more: every one must fail the proof now.
MUTATIONS = (
    ("    deficit_to_acid_gain: float | None = None", "    deficit_to_acid_gain: float | None = 0.16"),
    ("    if acid_base_active(profile):\n        # P2K-2: the candidate physiology replaces",
     "    if acid_base_active(profile) or lactate > 2.0:\n        # P2K-2: the candidate physiology replaces"),
    ("    if acid_base_active(profile):\n        # P2K-2: the arrival RR is",
     "    if acid_base_active(profile) or True:\n        # P2K-2: the arrival RR is"),
    ("    return profile.acid_to_drive_gain is not None", "    return True"),
    ("CARBONIC_PK = 6.1", "CARBONIC_PK = (globals().update(x=1), 6.1)[1]"),
    ("        rr = respiration(state, anchors, profile).respiratory_rate", "        rr = 30.0"),
    ("REFERENCE_VENTILATION_EFFICIENCY = 1.0", "REFERENCE_VENTILATION_EFFICIENCY = 0.5"),
)


def test_the_proof_rejects_the_reviews_mutations():
    live = vt._live(ab.DERIVED)
    assert _proved_text(ab.DERIVED, live)
    for old, new in MUTATIONS:
        mutated = live.replace(old, new)
        assert mutated != live, old
        assert not _proved_text(ab.DERIVED, mutated), old
    state = vt._live(ab.STATE)
    mutated = state.replace("    metabolic_acid_burden: float = 0.0", "    metabolic_acid_burden: float = 1.0")
    assert mutated != state and not _proved_text(ab.STATE, mutated)
    integration_text = vt._live(ab.INTEGRATION)
    mutated = integration_text.replace("    if not acid_base_active(profile):\n        return state.aux.metabolic_acid_burden",
                                       "    if not acid_base_active(profile):\n        return 1.0")
    assert mutated != integration_text and not _proved_text(ab.INTEGRATION, mutated)


def test_the_closed_packages_see_the_core_at_their_own_hashes_only_while_proven():
    from clinical_core import baroreflex as br
    sources = {relative: "live" for relative in ab.CORE_FILES}
    core = {k: ab.CORE_AT_P2K1[k] for k in ab.CORE_FILES}
    assert ab.p2j4_sources(sources) == core == ab.p2k1_sources(sources)
    item = br.P2J4_CHANGES[ab.DERIVED]
    assert ab.p2j3_sources(sources)[ab.DERIVED] == item["sha_at_p2j3"]
    assert ab.p2j1_sources(sources)[ab.DERIVED] == item["sha_at_p2j1"]
    assert ab.p2i2ak_sources(sources)[ab.DERIVED] == item["sha_at_p2i2ak"]
    integration_item = vt.P2J2_CHANGES[ab.INTEGRATION]
    assert ab.p2j1_sources(sources)[ab.INTEGRATION] == integration_item["sha_at_p2j1"]
    assert ab.p2i2ak_sources(sources)[ab.INTEGRATION] == integration_item["sha_at_p2i2ak"]
    assert ab.p2j3_sources(sources)[ab.STATE] == ab.p2i2ak_sources(sources)[ab.STATE] == ab.CORE_AT_P2K1[ab.STATE]


def test_the_default_core_is_unchanged_where_it_runs():
    """With the physiology off, the arrival and a minute of every probe are the P2K-1 core's: the RR is the P2K-1 RR."""
    from clinical_core import rr_audit as ra
    state = arrival_state(ra.PROBE_ANCHORS, DEFAULT_PROFILE)
    assert state.aux.metabolic_acid_burden == 0.0
    assert derive(state, ra.PROBE_ANCHORS, DEFAULT_PROFILE).respiratory_rate == \
        dv.respiratory_rate(state, ra.PROBE_ANCHORS, DEFAULT_PROFILE, derive(state, ra.PROBE_ANCHORS).lactate)


# Policy -------------------------------------------------------------------------------------------------------------------

def test_the_policy_approves_nothing_and_reads_no_legacy_rr():
    assert "nothing selected or approved" in ab.POLICY and "legacy RR never read" in ab.POLICY
    assert ab.verdict({name: True for name in ab.CRITERIA})["verdict"] == ab.READY
    checks = {name: True for name in ab.CRITERIA}
    checks["patient_like"] = False
    assert ab.verdict(checks)["verdict"] == f"{ab.NOT_READY} - PATIENT_LIKE"
    source = SOURCE.read_text(encoding="utf-8")
    for forbidden in ("family_engine", "legacy_adapter", "snapshot("):
        assert forbidden not in source


# The record and the report ---------------------------------------------------------------------------------------------------

RECORD = ROOT / "docs" / "revision" / "P2K2_acid_base.json"
DOCUMENT = ROOT / "docs" / "revision" / "P2K2_CARGA_ACIDA_Y_VENTILACION.md"


@pytest.fixture(scope="module")
def record():
    return json.loads(RECORD.read_text(encoding="utf-8"))


def _json(value):
    return json.loads(json.dumps(value, sort_keys=True, default=str))


def test_the_record_comes_from_the_frozen_package_and_its_analytic_part_is_reproduced_live(record, probes):
    assert record["freeze_digest"] == FROZEN_DIGEST and record["record"] == ab.P2K1_DIGEST
    assert record["design"] == _json(ab.design()) and record["probes"] == _json(probes)
    assert record["arrival_compatibility"] == _json(ab.arrival_compatibility())
    assert record["authored_gas"] == _json({case: ab.authored_gas(case) for case in ab.CASES})
    assert record["ph_reconstruction"] == _json({case: ab.ph_reconstruction(case) for case in ab.CASES})
    assert record["exact_arrival_gains"] == _json(ab.exact_arrival_gains())
    assert record["arrival_deficits"] == _json(ab.arrival_deficits())
    assert record["identifiability"] == _json(ab.identifiability(ab.arrival_compatibility()))
    assert record["proofs"] == _json(ab.proofs())


def test_the_verdict_validation_and_non_regression_the_report_states(record):
    assert record["verdict"]["verdict"] == ab.READY and not record["verdict"]["failing"]
    assert all(record["verdict"]["checks"].values()) and set(record["verdict"]["checks"]) == set(ab.CRITERIA)
    v = record["validation"]
    assert v["compared"] == 48 and v["equal"] and v["upstream_equal"] and v["max_abs_diff"] == 0.0
    assert record["p2k1_unchanged"] and all(record["pressure_tone_unchanged"].values())
    assert record["rejections"] == {ab.ANALYTIC_REJECTION: 0, ab.SIMULATION_REJECTION: 0}
    assert record["arrival_compatibility"]["count"] == 9 and record["arrival_compatibility"]["of"] == 45
    q = record["key_questions"]
    assert all(q["1_untreated_acid_and_drive"]["by_pair"][f"28/{tau:g}"]["true"] ==
               q["1_untreated_acid_and_drive"]["by_pair"][f"28/{tau:g}"]["n"] > 0 for tau in ab.ACID_TAUS)
    assert q["2_72f_early_dip"]["by_b"]["28"]["true"] == 0
    assert q["2_72f_early_dip"]["by_b"]["13.4"]["true"] == q["2_72f_early_dip"]["by_b"]["13.4"]["n"]
    r4 = q["3_post_resuscitation"]
    assert r4["no_instant_normalization"]["true"] == r4["no_instant_normalization"]["n"] > 0
    assert r4["haemostasis_step_vs_others"]["true"] == r4["haemostasis_step_vs_others"]["n"]
    assert record["dependencies"]["multiplied"] == ["demand", "tone_gain"]
    assert record["efficiency"]["cartesian_sweep"] is False and record["efficiency"]["legacy_read"] is False


def test_the_resting_paco2_is_eucapnic_only_near_an_intrinsic_rr_of_20(record):
    """The finding the report puts first: with W proportional to RR, the authored arrival (RR 26 / 24 at PaCO2 31 / 33)
    implies a resting PaCO2 near 40 only at an intrinsic RR of 20; at 12 or 16 the resting PaCO2 is hypercapnic."""
    gas = record["authored_gas"]
    for row in record["arrival_compatibility"]["rows"]:
        if not row["compatible"]:
            continue
        for case, intrinsic in row["intrinsic"].items():
            rest = gas[case]["paco2"] * row["rr"][case] / intrinsic
            assert math.isclose(rest, ab.resting_paco2(row["gain"], intrinsic, case))
            assert (rest < 44.0) == (intrinsic == 20.0) or (intrinsic == 16.0 and 43.0 < rest < 44.0), (row, case)


def test_the_document_is_generated_from_the_record():
    from clinical_core import acid_base_report as rep
    document = DOCUMENT.read_text(encoding="utf-8")
    data = json.loads(RECORD.read_text(encoding="utf-8"))
    rendered = document
    for name, render in rep.RENDERERS.items():
        rendered = rep.apply(rendered, name, render(data))
    assert rendered == document, "the generated blocks are stale: regenerate the report"
    assert "ACID_BASE_RR_STRUCTURE_READY_FOR_NUMERIC_FACULTY_CALIBRATION" in document
    assert "## 13. Lo que se pide a la docencia" in document and "## 14. Limitaciones" in document
