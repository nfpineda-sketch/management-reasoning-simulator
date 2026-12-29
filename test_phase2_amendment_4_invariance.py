"""PHASE2_AMENDMENT_4: a patient with no declared chronotropic reserve behaves EXACTLY as before the amendment.

WHAT THIS PROTECTS. The amendment's whole claim to be safe is that it is off by default: ``chronotropic_reserve_bpm``
is None for every case the repository has, and undeclared the family's ceiling stands. That claim is not asserted
here, it is MEASURED two ways:

1. against the tree BEFORE the amendment. The per-case digests below were computed on ``cc3dede`` -- the commit this
   amendment branched from -- over everything the core derives for every family and every case: the whole derived
   reading (rate, pressures, saturation, respiratory rate, refill, lactate, consciousness, relative output, pressure
   and delivery) and the whole shared state (V, T, P, D, N, L, W, haemoglobin, lactate excess and sympathetic drive),
   minute by minute. Nothing about them may move.
2. by the fallback identity: declaring a reserve EQUAL to what the family's ceiling gives is indistinguishable from
   declaring none, value for value. That is what makes the default a true fallback and not a second code path.

Neither check uses the legacy engine, and neither needs the amendment's lineage plumbing: if these pass, no patient
of any family moved.
"""
import hashlib
import json

import pytest

import clinical_core as cc
import runtime_shadow_families as rsf
from clinical_core import chronotropic_reserve as x4
from clinical_core import derived as dv

MINUTES = 60
KEYS = ("minute", "pulse_present", "monitor_rate_bpm", "pulse_rate_bpm", "output_rel", "pressure_rel", "delivery_rel",
        "sbp", "dbp", "map", "spo2", "respiratory_rate", "crt_s", "lactate", "consciousness_level")
#: Measured on cc3dede, BEFORE this amendment existed. A change here is a patient whose behaviour moved.
BEFORE = {
    "acs/acs_70f_left_main": "59be7ffcbe2c9e2c",
    "asthma/asthma_24f": "d91ac416d98d2405",
    "asthma/asthma_49m": "a678f2df5c6d6d38",
    "gi_bleed/gi_bleed_57m": "c4e96b6c4bce35e2",
    "gi_bleed/gi_bleed_72f": "e03f29f1d3c78c3f",
    "opioid/opioid_35m": "21627c47018113f0",
    "opioid/opioid_67f": "4d397271c258b0a0",
    "pulmonary_edema/pulmonary_edema_58m": "950cf64fe06fbf59",
    "pulmonary_embolism/pulmonary_embolism_33f": "6f5b2df978f8d65a",
    "pulmonary_embolism/pulmonary_embolism_61m": "3f827addb51bad89",
}
BEFORE_DIGEST = "da37e103384f9a1c906929c05be06d498f871acae4da95068774c0e30d5d136a"


def _run(anchors, profile):
    trajectory = cc.run(anchors, (), MINUTES, profile)
    return {"derived": [{k: getattr(row, k) for k in KEYS} for row in trajectory.derived()],
            "states": [{"D": s.D, "V": s.V, "T": s.T, "P": s.P, "N": s.N, "L": s.L, "W": s.W, "hb": s.hb,
                        "lactate_excess": s.aux.lactate_excess_mmol_l, "drive": s.aux.sympathetic_drive}
                       for s in trajectory.states]}


def _digest(body) -> str:
    return hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()


def _every_case():
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        for case in getattr(adapter, "cases", ()):
            yield f"{family}/{case}", adapter, case


def test_no_case_of_any_family_declares_a_reserve():
    """The amendment adds the lever and attaches it to nobody: that is why nothing can have moved."""
    seen = 0
    for name, adapter, case in _every_case():
        anchors = adapter.anchors(case, rsf.COMMITTED)
        assert anchors.chronotropic_reserve_bpm is None, name
        seen += 1
    assert seen == len(BEFORE) == 10


def test_every_family_derives_exactly_what_it_derived_before_the_amendment():
    whole, now = {}, {}
    for name, adapter, case in _every_case():
        body = _run(adapter.anchors(case, rsf.COMMITTED), adapter.profile(rsf.COMMITTED))
        whole[name], now[name] = body, _digest(body)[:16]
    assert now == BEFORE, {k: (BEFORE.get(k), v) for k, v in now.items() if BEFORE.get(k) != v}
    assert _digest(whole) == BEFORE_DIGEST


@pytest.mark.parametrize("name, case_id", [(name, case) for name, _adapter, case in _every_case()])
def test_declaring_the_reserve_the_ceiling_already_gives_is_indistinguishable_from_declaring_none(name, case_id):
    """The fallback identity: the default is the same code path, not a second one."""
    from dataclasses import replace
    adapter = rsf.ADAPTERS[name.split("/")[0]]
    anchors, profile = adapter.anchors(case_id, rsf.COMMITTED), adapter.profile(rsf.COMMITTED)
    base = anchors.hr if anchors.intrinsic_sinus_rate is None else anchors.intrinsic_sinus_rate
    equivalent = replace(anchors, chronotropic_reserve_bpm=profile.sinus_rate_ceiling_bpm - base)
    assert _run(anchors, profile) == _run(equivalent, profile)


def test_the_reserve_is_a_patient_characteristic_and_not_age_or_a_drug():
    """What the stage declares it is not, checked where it can be: in the code it ships."""
    source = __import__("pathlib").Path(x4.__file__).read_text(encoding="utf-8")
    for forbidden in ("age", "year", "birth", "decade"):
        assert f"{forbidden} =" not in source and f"def {forbidden}" not in source
    assert x4.LAYER == "physiological_reference"
    from clinical_core.state import CASE_PARAMETERS
    assert x4.NEW_ANCHOR not in CASE_PARAMETERS, "a candidate input, not a case parameter"
    # beta blockade and the reserve are different levers: one scales what a drive asks for, the other bounds it
    profile = rsf.ADAPTERS["gi_bleed"].profile(rsf.COMMITTED)
    asked = dv.unconstrained_increment(2.0, 0.0, profile)
    blunted = dv.unconstrained_increment(2.0, 0.5, profile)
    assert blunted == pytest.approx(asked / 2.0), "beta blockade scales the ask"
    wide = dv.sympathetic_increment(2.0, 100.0, 0.0, profile, 100.0)
    narrow = dv.sympathetic_increment(2.0, 100.0, 0.0, profile, 20.0)
    assert narrow < wide, "the reserve bounds how far the ask can go"
    assert dv.sympathetic_increment(2.0, 100.0, 0.0, profile, None) == dv.sympathetic_increment(
        2.0, 100.0, 0.0, profile, profile.sinus_rate_ceiling_bpm - 100.0)


def test_a_declared_reserve_must_be_a_finite_positive_number_of_bpm():
    from dataclasses import replace
    from clinical_core.state import CoreInvariantError
    anchors = rsf.ADAPTERS["gi_bleed"].anchors("gi_bleed_57m", rsf.COMMITTED)
    for bad in (0.0, -5.0, float("inf"), float("nan"), True):
        with pytest.raises(CoreInvariantError):
            replace(anchors, chronotropic_reserve_bpm=bad)
    assert replace(anchors, chronotropic_reserve_bpm=40.0).chronotropic_reserve_bpm == 40.0
    assert x4.valid(None) and x4.valid(40.0) and not x4.valid(0.0) and not x4.valid(True)
