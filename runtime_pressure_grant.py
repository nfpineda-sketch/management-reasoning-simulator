"""P3-239/240: the explicit GI development PRESSURE authority grant (``GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V1``).

The faculty decision of 2026-11-12 authorizes the FIRST real development authority experiment for the GI PRESSURE domain only
(``sbp``, ``dbp`` and the ``map`` the display derives from them), on the two GI cases, with the already-approved pressure snapshot
``gi_pressure_committed`` and the certified common-core lineage. This module is that authorization, written as DATA that is bound, immutable
and fingerprinted, and as the ONE function the authority gate asks (``permits``). It is not a switch: the environment flags still have to
select an experiment, the nine older gate conditions still hold, and ``COMMON_CORE_RUNTIME_AUTHORITY`` stays ``False`` (a global flag alone,
or this grant alone, never starts anything).

What it binds: the authority mode (``PRESSURE_ONLY``), the exact allowed cases, the pressure snapshot by id and by the pinned digest of its
values, the certified core lineage by version and digest, the development-only status and environment, the experiment window, the collapse
boundary policy, the failure policy, the consciousness OVERLAY (``GI_DEVELOPMENT_SNAPSHOT_V1``, comparison only) and a version and fingerprint.

What it excludes, explicitly and not by omission: consciousness, ``mental_status``, collapse, terminal state, pulse, oxygenation, lactate and
haemoglobin. A grant that lists any of them in its domain, or fails to list one of them as excluded, is refused. Adding a domain is a NEW grant
version, never an edit of this one: the body is frozen, its fingerprint is pinned in this file, and the module does not import if they differ.

P3-379 (the faculty decision of 2026-11-16, FD-PROMOTE-05): ``GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V2`` is that NEW version. It binds the ratified
``GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1`` (by id, by the pinned digest of the approved values and by the pinned digest of the whole configuration), the certified lineage
(``PHASE2_AMENDMENT_2``: the promotion is configuration only, no core successor was needed) and the same scope, window, boundary, failure policy and overlay as version 1. Version 1 is
neither edited nor removed: it stays registered, readable, and the artifacts it authorized still verify and replay under it. Which grant a run needs is decided by the snapshot it names.

P3-387/395 (the faculty decisions of 2026-11-17, FD-TONE-09 to FD-TONE-11): ``GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V3`` is a LINEAGE RE-LIGATION and nothing else. The common core
gained a certified successor, ``PHASE2_AMENDMENT_3`` (the common vasoconstrictor support, OFF BY DEFAULT and never declared by this authority), and a grant names the exact core it stands
on. Version 3 binds the SAME ratified snapshot, by the same pinned digests, the same cases, the same pressure-only domain, window, boundary, failure policy and overlay as version 2, on
the successor's lineage. It grants nothing new: norepinephrine and every vascular-tone intervention stay NOT granted.

From the same decisions, a registered grant is not thereby a grant that may OPEN something. ``SUPERSEDED`` names the versions a later one replaced (1 by 2, 2 by 3): they stay
registered and readable, the artifacts they authorized still verify and replay under them, and they can no longer authorize a NEW session by ordinary configuration. One explicit path
remains for them, a HISTORICAL RECONSTRUCTION: the run must name the superseded grant itself (``MRS_PHASE3_HISTORICAL_RECONSTRUCTION``), and the live certified core must rebuild, byte
for byte, the lineage member that grant names. A reconstruction says so in its own eligibility record; it is never what an unqualified development session gets.
"""
from __future__ import annotations

import hashlib
import json
from types import MappingProxyType
from typing import Any, Mapping, Sequence

MODULE_VERSION = "P3-239/379/387"

GRANT_KIND = "FACULTY_GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT"
GRANT_ID = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V1"
GRANT_VERSION = 1
TEST_ONLY_FIXTURE_KIND = "TEST_ONLY_PRESSURE_GRANT_FIXTURE"
AUTHORITY_MODE = "PRESSURE_ONLY"
STATUS_ACTIVE = "ACTIVE_FOR_DEVELOPMENT_EXPERIMENT"
PURPOSE = "DEVELOPMENT_AUTHORITY_EXPERIMENT_ONLY"
#: The label every artifact of an experiment run under this grant carries, so it cannot be mistaken for a dormant evaluation or a historical run.
ARTIFACT_LABEL = "REAL_DEVELOPMENT_PRESSURE_AUTHORITY"
OVERLAY_LABEL = "FACULTY_ACCEPTED_FOR_DEVELOPMENT_COMPARISON"

DOMAIN = ("sbp", "dbp", "map")
EXCLUDED_DOMAINS = ("consciousness", "mental_status", "collapse", "terminal", "pulse", "oxygenation", "lactate", "hb")
FAMILY = "gi_bleed"
CASES = ("gi_bleed_57m", "gi_bleed_72f")
ENVIRONMENTS = ("development",)
WINDOW_MINUTES = 240
PRESSURE_SNAPSHOT_ID = "gi_pressure_committed"
#: Written as literals ON PURPOSE (a value read from the registry at import would be a comparison of a thing with itself): the pins below must agree with
#: ``runtime_authority.APPROVED_POINT_DIGESTS`` and with the lineage the layer declares, and a test and the check both compare them.
PRESSURE_VALUE_DIGEST = "c4fb416f30ad7afbcdc8b0c16d9464d98e87ba64054bebfb257f27848f4c1961"
CORE_VERSION = "PHASE2_AMENDMENT_2"
CORE_DIGEST = "a0af7d08fec3aaf93606b5635cad9f26980428a5ab8d8f66afb1317bb4586ce2"
OVERLAY_SNAPSHOT_ID = "GI_DEVELOPMENT_SNAPSHOT_V1"

# -- version 2 (P3-379): the ratified joint pressure snapshot ------------------------------------------------------------------------------------------------
GRANT_ID_V2 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V2"
GRANT_VERSION_V2 = 2
PRESSURE_SNAPSHOT_ID_V2 = "GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1"
#: The digest of the values ``runtime_authority`` approved for version 2 (the seven profile magnitudes and the four scenario magnitudes), written as a literal on purpose.
PRESSURE_VALUE_DIGEST_V2 = "7270cf8599de0095088601acfe1df4d88b2aa9e38483fbdaf6844a1c2cce65c5"
#: The digest of the whole configuration identity (the six executable values and the records they come from): ``runtime_pressure_snapshot.CONFIGURATION_DIGEST``, as a literal.
CONFIGURATION_DIGEST_V2 = "70e6826cb2844bace6e3249058638340d00d80f84f8fdd2a5a2e752028db0641"
#: The snapshot ids that name a REAL registered pressure point: a run that names one of them never opens without the grant it is bound to.
REAL_SNAPSHOT_IDS = (PRESSURE_SNAPSHOT_ID, PRESSURE_SNAPSHOT_ID_V2)

# -- version 3 (P3-387/395): the lineage re-ligation of version 2 ------------------------------------------------------------------------------------------------
GRANT_ID_V3 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V3"
GRANT_VERSION_V3 = 3
#: The certified successor the live core is (``runtime_shadow.CORE_LINEAGE``), as literals on purpose: the gate compares them with the lineage it reads.
CORE_VERSION_V3 = "PHASE2_AMENDMENT_3"
CORE_DIGEST_V3 = "867bac09e09bb5c04629e73fbbdec0f7e1f100da17ef8966f580ba91067a7c9c"
#: The process-environment variable by which a run DECLARES that it is the historical reconstruction of one superseded grant (its value is that grant's id, exactly). It is the only way a
#: superseded grant authorizes a session, it is never read from a Secret, and it changes nothing for a grant that is not superseded.
HISTORICAL_RECONSTRUCTION_FLAG = "MRS_PHASE3_HISTORICAL_RECONSTRUCTION"

#: What a grant of this kind may never claim, anywhere in its record.
FORBIDDEN_CLAIMS = ("CLINICALLY_VALIDATED", "CLINICALLY_CALIBRATED", "PRODUCTION_APPROVED", "RESIDENT_APPROVED", "CLINICALLY_APPROVED",
                    "CONSCIOUSNESS_AUTHORITY_GRANTED", "MENTAL_STATUS_AUTHORITY_GRANTED")

# -- problem codes (every refusal has a name) ------------------------------------------------------------------------------------------------
NOT_A_GRANT = "NOT_A_GRANT"
TEST_ONLY_GRANT_NOT_LOADABLE = "TEST_ONLY_GRANT_IS_NOT_LOADABLE"
WRONG_KIND = "WRONG_GRANT_KIND"
WRONG_MODE = "GRANT_MODE_IS_NOT_PRESSURE_ONLY"
NOT_ACTIVE = "GRANT_IS_NOT_ACTIVE_FOR_DEVELOPMENT"
WRONG_PURPOSE = "GRANT_PURPOSE_IS_NOT_DEVELOPMENT_ONLY"
DOMAIN_NOT_PRESSURE = "GRANT_DOMAIN_IS_NOT_EXACTLY_SBP_DBP_MAP"
EXCLUSION_MISSING = "GRANT_DOES_NOT_EXCLUDE_EVERY_NON_PRESSURE_DOMAIN"
EXCLUSION_OVERLAPS = "GRANT_EXCLUDES_A_DOMAIN_IT_ALSO_GRANTS"
SNAPSHOT_MISMATCH = "GRANT_NAMES_ANOTHER_PRESSURE_SNAPSHOT"
SNAPSHOT_DIGEST_MISMATCH = "GRANT_PINS_ANOTHER_SET_OF_PRESSURE_VALUES"
CORE_MISMATCH = "GRANT_NAMES_ANOTHER_CORE_LINEAGE"
CASE_NOT_NAMED = "GRANT_DOES_NOT_NAME_THIS_CASE"
FAMILY_MISMATCH = "GRANT_IS_FOR_ANOTHER_FAMILY"
ENVIRONMENT_NOT_NAMED = "GRANT_DOES_NOT_NAME_THIS_ENVIRONMENT"
WINDOW_WRONG = "GRANT_WINDOW_IS_NOT_THE_PREDEFINED_LIMIT"
BOUNDARY_POLICY_WRONG = "GRANT_COLLAPSE_BOUNDARY_POLICY_IS_NOT_ESTABLISHED_PRECOMMIT_FAIL_CLOSED"
FAILURE_POLICY_WRONG = "GRANT_FAILURE_POLICY_ALLOWS_A_SILENT_FALLBACK"
OVERLAY_WRONG = "GRANT_OVERLAY_IS_NOT_V1_COMPARISON_ONLY"
OVERLAY_AUTHORITATIVE = "GRANT_OVERLAY_CLAIMS_AUTHORITY_OR_RESIDENT_VISIBILITY"
FINGERPRINT_MISMATCH = "GRANT_FINGERPRINT_DOES_NOT_MATCH_ITS_BODY"
FINGERPRINT_NOT_PINNED = "GRANT_FINGERPRINT_IS_NOT_THE_PINNED_ONE"
FORBIDDEN_CLAIM = "GRANT_CARRIES_A_CLAIM_NO_FACULTY_DECISION_GRANTED"
CONFIGURATION_MISMATCH = "GRANT_PINS_ANOTHER_PRESSURE_CONFIGURATION"
PROMOTION_POLICY_WRONG = "GRANT_PROMOTION_POLICY_IS_NOT_CONFIG_ONLY_ON_THE_CERTIFIED_LINEAGE"
RUN_DIMENSION_NOT_NAMED = "THE_RUN_DOES_NOT_NAME_EVERY_DIMENSION_THE_GRANT_BINDS"
UNKNOWN_GRANT = "GRANT_IS_NOT_IN_THE_REGISTRY"
NO_DECISION = "GRANT_HAS_NO_DECISION_REFERENCE"
NOT_IN_REGISTRY_ID = "GRANT_ID_OR_VERSION_IS_NOT_THE_REGISTERED_ONE"
REBIND_POLICY_WRONG = "GRANT_LINEAGE_REBIND_IS_NOT_A_PURE_REBIND_OF_THE_SAME_SCOPE"
SUPERSEDED_FOR_NEW_SESSIONS = "GRANT_IS_SUPERSEDED_AND_CANNOT_OPEN_A_NEW_SESSION"
RECONSTRUCTION_NOT_POSSIBLE = "THE_LIVE_CORE_DOES_NOT_REBUILD_THE_LINEAGE_THE_SUPERSEDED_GRANT_NAMES"


def _canonical(value: Any) -> str:
    return json.dumps(_plain(value), sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def _plain(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    return value


def _freeze(value: Any) -> Any:
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    return value


def fingerprint_of(body: Mapping) -> str:
    """The SHA-256 of the grant's canonical body (every field except ``fingerprint`` itself)."""
    return hashlib.sha256(_canonical({key: value for key, value in dict(body).items() if key != "fingerprint"}).encode("utf-8")).hexdigest()


_BODY = {
    "kind": GRANT_KIND, "grant_id": GRANT_ID, "grant_version": GRANT_VERSION, "status": STATUS_ACTIVE, "purpose": PURPOSE,
    "authority_mode": AUTHORITY_MODE, "family": FAMILY, "cases": CASES, "environments": ENVIRONMENTS,
    "domain": DOMAIN, "excluded_domains": EXCLUDED_DOMAINS,
    "pressure_snapshot": {"id": PRESSURE_SNAPSHOT_ID, "value_digest": PRESSURE_VALUE_DIGEST, "faculty_status": "APPROVED_FOR_DEVELOPMENT_EXPERIMENT",
                          "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-P3-42"},
    "core_lineage": {"version_id": CORE_VERSION, "digest": CORE_DIGEST},
    "window": {"max_minute": WINDOW_MINUTES, "basis": "the predefined time limit of the experiment (FD-AUTH-07)"},
    "collapse_boundary": {"boundary": "ESTABLISHED", "impending_is_a_boundary": False, "source": "CONSCIOUSNESS_OVERLAY_V1_RUN",
                          "checked": "PRECOMMIT_EVERY_MINUTE_OF_THE_INTERVAL", "fails_closed": True, "is_a_terminal_state": False,
                          "is_patient_death": False, "resident_text": "none"},
    "failure_policy": {"before_the_first_commit": "EXPERIMENT_HALTED_AND_THE_LEGACY_ENCOUNTER_IS_UNCHANGED",
                       "after_the_first_commit": "INVALID_FOR_CONTINUATION", "silent_fallback_to_the_legacy_engine": False,
                       "is_patient_death": False},
    "consciousness_overlay": {"snapshot_id": OVERLAY_SNAPSHOT_ID, "snapshot_status": "RATIFIED_FOR_DEVELOPMENT_EXPERIMENTS", "label": OVERLAY_LABEL,
                              "role": "CANDIDATE_OVERLAY_NONAUTHORITATIVE", "authority": False, "resident_visible": False, "writes_mental_status": False,
                              "used_as_pressure_calibration": False},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-P3-203 (FD-AUTH-23 a FD-AUTH-31)",
    "issued_by_role": "faculty", "issued_on": "2026-11-12",
    "not_granted": ("production", "resident deployment", "the first pilot", "consciousness authority", "mental_status writes",
                    "terminal semantics", "clinical validation", "any non-pressure domain"),
}
#: The pinned fingerprint of the body above. Changing any byte of the grant changes this value, and the module then does not import: a grant is
#: never edited, a NEW version is issued (and pinned) instead.
GRANT_FINGERPRINT = "3c29c2b9eb070ea1728bea2b17fd4484ff42c5105070c9402b17e73b29c3c136"

GRANT: Mapping[str, Any] = _freeze({**_BODY, "fingerprint": fingerprint_of(_BODY)})

# -- version 2 (P3-379) ------------------------------------------------------------------------------------------------------------------------------------------
_BODY_V2 = {
    **{key: value for key, value in _BODY.items() if key not in ("grant_id", "grant_version", "pressure_snapshot", "decision_reference", "issued_on", "not_granted")},
    "grant_id": GRANT_ID_V2, "grant_version": GRANT_VERSION_V2,
    "pressure_snapshot": {"id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "configuration_digest": CONFIGURATION_DIGEST_V2,
                          "faculty_status": "RATIFIED_FOR_DEVELOPMENT_EXPERIMENTS",
                          "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-RATIFY-03 and FD-PROMOTE-01",
                          "record": "docs/revision/GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1.json"},
    "promotion": {"lineage_decision": "CONFIG_ONLY_PROMOTION_SUFFICIENT", "successor_core_required": False, "core_sources_changed": False,
                  "supersedes_grant_id": GRANT_ID, "supersedes_pressure_snapshot_id": PRESSURE_SNAPSHOT_ID,
                  "older_grant_remains_readable_and_its_artifacts_replayable": True, "new_calibration": False, "new_physiology": False, "amendment_3": "CLOSED",
                  "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-PROMOTE-01 to FD-PROMOTE-07 (on FD-RATIFY-01 to FD-RATIFY-07)",
    "issued_by_role": "faculty", "issued_on": "2026-11-16",
    "not_granted": ("production", "resident deployment", "the first pilot", "consciousness authority", "mental_status writes",
                    "terminal semantics", "clinical validation", "any non-pressure domain", "a new calibration", "Amendment 3 physiology", "norepinephrine", "source control"),
}
#: The pinned fingerprint of the body above (version 2). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V2 = "8a91145dbfe899dffdc5de1ed28b116c61f4fa5b462a49979727ce8b05b3642f"
GRANT_V2: Mapping[str, Any] = _freeze({**_BODY_V2, "fingerprint": fingerprint_of(_BODY_V2)})

# -- version 3 (P3-387/395) ------------------------------------------------------------------------------------------------------------------------------------------
_BODY_V3 = {
    **{key: value for key, value in _BODY_V2.items() if key not in ("grant_id", "grant_version", "core_lineage", "promotion", "decision_reference", "issued_on", "not_granted")},
    "grant_id": GRANT_ID_V3, "grant_version": GRANT_VERSION_V3,
    "core_lineage": {"version_id": CORE_VERSION_V3, "digest": CORE_DIGEST_V3},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V2,
                       "from_core": {"version_id": CORE_VERSION, "digest": CORE_DIGEST}, "to_core": {"version_id": CORE_VERSION_V3, "digest": CORE_DIGEST_V3},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "PHASE2_AMENDMENT_3, the common vasoconstrictor support: OFF BY DEFAULT and never declared by this authority",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-TONE-10 and FD-TONE-11 (on FD-PROMOTE-01 to FD-PROMOTE-07)",
    "issued_by_role": "faculty", "issued_on": "2026-11-17",
    "not_granted": ("production", "resident deployment", "the first pilot", "consciousness authority", "mental_status writes",
                    "terminal semantics", "clinical validation", "any non-pressure domain", "a new calibration", "norepinephrine",
                    "any vasopressor or other vascular-tone intervention", "the Amendment 3 vasoconstrictor reader", "source control"),
}
#: The pinned fingerprint of the body above (version 3). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V3 = "cf90210a5a7929f653bd5b0da6f2a68f5831209dad1e7d56b0986c4244920d90"
GRANT_V3: Mapping[str, Any] = _freeze({**_BODY_V3, "fingerprint": fingerprint_of(_BODY_V3)})

# -- version 4 (PHASE2_AMENDMENT_4): the lineage re-ligation of version 3 --------------------------------------------------------------------------------------------
# The common core gained a successor again: the chronotropic reserve as an individual patient characteristic, OFF BY
# DEFAULT and declared by no case, so nothing this grant binds moved. As with version 3, this is a LINEAGE REBIND and
# nothing else: the same ratified pressure snapshot, the same two cases, the same pressure-only domain, the same
# window and policies. It grants nothing new -- the reserve is not a domain this authority writes, and norepinephrine
# keeps the scope its own grant gives it.
GRANT_ID_V4 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V4"
GRANT_VERSION_V4 = 4
CORE_VERSION_V4 = "PHASE2_AMENDMENT_4"
CORE_DIGEST_V4 = "830a71863db649b3c91377d0a6ec87c5860bdca1fe8053e8dd4e8a65d3146060"
_BODY_V4 = {
    **{key: value for key, value in _BODY_V3.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V4, "grant_version": GRANT_VERSION_V4,
    "core_lineage": {"version_id": CORE_VERSION_V4, "digest": CORE_DIGEST_V4},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V3,
                       "from_core": {"version_id": CORE_VERSION_V3, "digest": CORE_DIGEST_V3}, "to_core": {"version_id": CORE_VERSION_V4, "digest": CORE_DIGEST_V4},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "PHASE2_AMENDMENT_4, the chronotropic reserve as an individual patient characteristic: OFF BY DEFAULT, declared by no case, and never a domain this authority writes",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-E4-24 (the controlled, versioned amendment of the chronotropic mechanism) on FD-TONE-11",
    "issued_on": "2026-12-19",
}
#: The pinned fingerprint of the body above (version 4). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V4 = "6a1ff6db21b6ec557f1b07aca55340886ef1200b270c8f5e1bb0d43289b8d5ff"
GRANT_V4: Mapping[str, Any] = _freeze({**_BODY_V4, "fingerprint": fingerprint_of(_BODY_V4)})

# -- version 5 (PHASE2_AMENDMENT_4, repaired candidate): the lineage re-ligation of version 4 ------------------------------------------------------------------------------
# WHY THERE IS A FIFTH. Version 4 was issued on the candidate ``PHASE2_AMENDMENT_4`` while its stage module still had a
# HOLE: a reader that asked an ancestor for ONE FILE read the live bytes instead of that ancestor's, so 281 guard checks
# of the certification could not rebuild the second amendment's files. Repairing it (the composed downward accessors
# ``a2_text``/``a2_bytes``/``a1_text``, in the stage's OWN file) changed the candidate's digest, and a grant is NEVER
# edited: the repair therefore arrives as a new version, not as a correction of version 4's body. Version 4 stays
# registered and readable exactly as it was issued.
# WHAT IT GRANTS. Nothing new. Same ratified pressure snapshot, same two cases, same pressure-only domain, same window
# and policies, same everything version 4 bound: this is a LINEAGE REBIND and nothing else. No physiology moved -- the
# repair is a reconstruction accessor and changes no value of any case.
# THE LIMITATION IT CARRIES, SAID PLAINLY. The core digest version 4 names can no longer be produced from the live tree,
# because the candidate it named was repaired before being certified. Version 4 therefore reads and replays as the
# record of what it authorized, and its lineage check against the LIVE tree now fails by construction. That is the
# honest consequence of repairing a candidate, and it is written here rather than hidden: no artifact of any store names
# version 4 (the only file that does is the amendment's own record, which is open until the amendment is certified).
GRANT_ID_V5 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V5"
GRANT_VERSION_V5 = 5
CORE_VERSION_V5 = "PHASE2_AMENDMENT_4"
CORE_DIGEST_V5 = "16ce73a3fcdbf7a32ad4f0ab8aa9ecb2174f0c496f9b241df8459199091c3b70"
_BODY_V5 = {
    **{key: value for key, value in _BODY_V4.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V5, "grant_version": GRANT_VERSION_V5,
    "core_lineage": {"version_id": CORE_VERSION_V5, "digest": CORE_DIGEST_V5},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V4,
                       "from_core": {"version_id": CORE_VERSION_V4, "digest": CORE_DIGEST_V4}, "to_core": {"version_id": CORE_VERSION_V5, "digest": CORE_DIGEST_V5},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "none: the same PHASE2_AMENDMENT_4 physiology, with the stage module's lineage-reconstruction hole repaired in its own file",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V4,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A4-05 (the repair of the lineage reconstruction, re-ligated) on FD-A4-03",
    "issued_on": "2026-12-20",
}
#: The pinned fingerprint of the body above (version 5). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V5 = "4155981ea35636cf1f1df388c1c0ff4cbebd2045ae14a30b2bbd1ce2682eb5f0"
GRANT_V5: Mapping[str, Any] = _freeze({**_BODY_V5, "fingerprint": fingerprint_of(_BODY_V5)})

# -- version 6 (PHASE2_AMENDMENT_4, candidate repaired a second time): the lineage re-ligation of version 5 ------
# WHY THERE IS A SIXTH. The certification found a SECOND hole in the same stage module, of the same family as the
# first: the stage hid its new anchor from ``fields()`` but not from the dataclass's generated ``__repr__`` -- which is
# built at class creation and never consults ``__dataclass_fields__`` again -- and a closed probe (P2X-1's X12) hashes
# the reference courses with ``default=str``. So nine course digests moved under a stage whose physiology is inert, and
# the Phase-2 closure's own record stopped reproducing on its tree. PHASE2_AMENDMENT_1 had said exactly this when it
# installed the same thing for ``CoreProfile``; this stage had to do it for ``Anchors``. Repairing it, again inside the
# stage's own file, moved the candidate's digest again, and a grant is NEVER edited.
# AND WHAT WAS TRIED AND REVERTED, because it belongs in the record. Sweeping for the first hole's siblings found
# about twenty more direct callers of an ancestor's accessors, in files the two partial certification runs never
# reached. Installing the composition PERMANENTLY in this stage -- making the third amendment read through it from
# import -- would have closed the whole class in one line. Measured, it did the opposite: one failure became about
# thirty-five, because a stage that always reads through its successor is not the stage that several guards and
# mutation audits are written against. It was reverted, and the class is closed the way the repository's convention
# already says: each reader asks THE NEWEST STAGE, one call site at a time, and the certification is what finds the
# ones that were not told. What this stage keeps from the attempt are the composed accessors, which are additive.
# WHAT IT GRANTS. Nothing new. Same snapshot, same two cases, same pressure-only domain, same window and policies: a
# LINEAGE REBIND and nothing else. With it, the nine course digests reproduce exactly and every ancestor's verdict,
# digest and source map recomputes for a direct caller.
GRANT_ID_V6 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V6"
GRANT_VERSION_V6 = 6
CORE_VERSION_V6 = "PHASE2_AMENDMENT_4"
CORE_DIGEST_V6 = "a7bdd4ada7c2056a737ef7f1c39ae51b890c637ecd43b260c65aa37035b69cf0"
_BODY_V6 = {
    **{key: value for key, value in _BODY_V5.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V6, "grant_version": GRANT_VERSION_V6,
    "core_lineage": {"version_id": CORE_VERSION_V6, "digest": CORE_DIGEST_V6},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V5,
                       "from_core": {"version_id": CORE_VERSION_V5, "digest": CORE_DIGEST_V5}, "to_core": {"version_id": CORE_VERSION_V6, "digest": CORE_DIGEST_V6},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "none: the same PHASE2_AMENDMENT_4 physiology, with the stage module's second hiding hole repaired in its own file (the anchors' repr) and the downward accessors completed",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V5,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A4-12 (the second repair of the stage's hiding, re-ligated) on FD-A4-05",
    "issued_on": "2026-12-20",
}
#: The pinned fingerprint of the body above (version 6). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V6 = "ce11683474635874fbd55453a7c9630164f6b10db83d6c938e711f88e92dfe32"
GRANT_V6: Mapping[str, Any] = _freeze({**_BODY_V6, "fingerprint": fingerprint_of(_BODY_V6)})

# -- version 7 (PHASE2_AMENDMENT_5): the lineage re-ligation of version 6 --------------------------------------------------------------------------------------
# WHY. The common core gained a further successor, ``PHASE2_AMENDMENT_5``: three profile fields that are UNSET by
# default and a physics module that no module of the package imports. Its invariance against the certified
# ``PHASE2_AMENDMENT_4`` is not asserted, it is MEASURED -- that tree is rebuilt byte for byte from the live one and the
# same values run through both implementations, family by family and case by case, with the arrival state, every
# derived value and the thirty-one state digests of a thirty-minute trajectory identical
# (``test_phase2_amendment_5_unset_invariance.py``). Without the rebind this authority stops at minute 0 with
# CORE_MISMATCH, which is the gate working and not a defect -- and the way the repository answers it is a new VERSION,
# never an edit: a grant body that was published is immutable.
# WHAT IT GRANTS. Nothing new. Same snapshot, same two cases, same pressure-only domain, same window and policies: a
# LINEAGE REBIND and nothing else. The gate's own ``certified`` condition is untouched, so while the fifth amendment's
# record says CANDIDATE an ordinary development run still opens nothing: the rebind is exercised by the certification
# preview, which is where the fifth amendment is measured, and nowhere else.
GRANT_ID_V7 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V7"
GRANT_VERSION_V7 = 7
CORE_VERSION_V7 = "PHASE2_AMENDMENT_5"
CORE_DIGEST_V7 = "224d621d8a42adb11390b3bf0fecd8fd36dc1ad94f41d0142582dfd965f288e7"
_BODY_V7 = {
    **{key: value for key, value in _BODY_V6.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V7, "grant_version": GRANT_VERSION_V7,
    "core_lineage": {"version_id": CORE_VERSION_V7, "digest": CORE_DIGEST_V7},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V6,
                       "from_core": {"version_id": CORE_VERSION_V6, "digest": CORE_DIGEST_V6}, "to_core": {"version_id": CORE_VERSION_V7, "digest": CORE_DIGEST_V7},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "three profile fields UNSET by default and a physics module no module of the package imports: measured identical to PHASE2_AMENDMENT_4, family by family and case by case, against that tree rebuilt byte for byte from the live one",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V6,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A5-12 (the lineage re-ligation of the pressure authority onto PHASE2_AMENDMENT_5) on FD-A4-05",
    "issued_on": "2026-12-21",
}
#: The pinned fingerprint of the body above (version 7). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V7 = "ec199e39994221bda7ee7373b9c5d59ffa4166c20cb5d554052a07646ef0df73"
GRANT_V7: Mapping[str, Any] = _freeze({**_BODY_V7, "fingerprint": fingerprint_of(_BODY_V7)})

# VERSION 8 (FD-A5-14, 2026-12-21). WHY. Version 7 bound the fifth amendment while that candidate's own sources were
# still settling. Repairing the stage -- it hid its three profile FIELDS but not the three ENTRIES those fields have in
# the parameter registry, so every earlier tree's reconstruction leaked them -- changed the digest of the same 150
# sources. A grant is never edited, so the repaired candidate takes a new VERSION. This is not a new rule: versions 5
# and 6 were issued for exactly this during the fourth amendment (FD-A4-05 and FD-A4-12), each because a hiding hole of
# the candidate was repaired.
# WHAT IT GRANTS. Nothing new. Same snapshot, same two cases, same pressure-only domain, same window and policies: a
# LINEAGE REBIND onto the repaired candidate and nothing else. While the fifth amendment's record says CANDIDATE an
# ordinary development run still opens nothing.
GRANT_ID_V8 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V8"
GRANT_VERSION_V8 = 8
CORE_VERSION_V8 = "PHASE2_AMENDMENT_5"
CORE_DIGEST_V8 = "af804c5ed0557a0a56102af272b9375a725a507c6ef388b20e3da63100465af5"
_BODY_V8 = {
    **{key: value for key, value in _BODY_V7.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V8, "grant_version": GRANT_VERSION_V8,
    "core_lineage": {"version_id": CORE_VERSION_V8, "digest": CORE_DIGEST_V8},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V7,
                       "from_core": {"version_id": CORE_VERSION_V7, "digest": CORE_DIGEST_V7}, "to_core": {"version_id": CORE_VERSION_V8, "digest": CORE_DIGEST_V8},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "none: the same PHASE2_AMENDMENT_5 physiology, with the stage module's parameter-registry hiding hole repaired in its own file (the three fields' entries, hidden from an earlier tree as the third amendment already does)",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V7,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A5-14 (the stage's parameter-registry hiding hole was repaired, so version 8 binds the same scope on the repaired candidate) on FD-A5-12",
    "issued_on": "2026-12-21",
}
#: The pinned fingerprint of the body above (version 8). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V8 = "38eb55c7dae86ffcb50134d7a9c76f3d4b6c0cc1314833a32d45589f4fcf7c14"
GRANT_V8: Mapping[str, Any] = _freeze({**_BODY_V8, "fingerprint": fingerprint_of(_BODY_V8)})

# VERSION 9 (FD-A5-15, 2026-12-21). WHY. Version 8 repaired the stage's parameter-registry hiding hole by REBINDING the
# registry in each module of the package. Measured on 2026-12-21, that reaches the aliases INSIDE ``clinical_core`` and
# nobody else: ``clinical_core.oxygenation_link.chain`` rebinds ``derived.PARAMETERS`` to a new dict, so from that link
# on the module's registry and the one a reader captured with ``from clinical_core.derived import PARAMETERS`` are no
# longer the same object -- and the profile's SHAPE is hidden on the class itself, which every holder sees. The same
# view said two things: the profile three fields shorter and the registry with the three still in it. An earlier tree
# that compares the two failed on it. The repair trims every standing registry view IN PLACE, so the digest of the same
# 150 sources moved again. A grant is never edited, so the repaired candidate takes a new VERSION.
# WHAT IT GRANTS. Nothing new. Same snapshot, same two cases, same pressure-only domain, same window and policies: a
# LINEAGE REBIND onto the repaired candidate and nothing else. While the fifth amendment's record says CANDIDATE an
# ordinary development run still opens nothing.
GRANT_ID_V9 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V9"
GRANT_VERSION_V9 = 9
CORE_VERSION_V9 = "PHASE2_AMENDMENT_5"
CORE_DIGEST_V9 = "4cf26c7d41c02f26a1b24296476421028210f1e9104da689a5d82466c19bc6a4"
_BODY_V9 = {
    **{key: value for key, value in _BODY_V8.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V9, "grant_version": GRANT_VERSION_V9,
    "core_lineage": {"version_id": CORE_VERSION_V9, "digest": CORE_DIGEST_V9},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V8,
                       "from_core": {"version_id": CORE_VERSION_V8, "digest": CORE_DIGEST_V8}, "to_core": {"version_id": CORE_VERSION_V9, "digest": CORE_DIGEST_V9},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "none: the same PHASE2_AMENDMENT_5 physiology, with the stage module's registry hiding now done IN PLACE on every standing view instead of by rebinding the package's own aliases, so a reader that captured the registry at import time sees the same shape as the profile class",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V8,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A5-15 (the stage's registry hiding was made to reach every holder, so version 9 binds the same scope on the repaired candidate) on FD-A5-14",
    "issued_on": "2026-12-21",
}
#: The pinned fingerprint of the body above (version 9). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V9 = "d18dc8a8e544b8785f94cbfcd5cb9567a25e91e1d421a74c4b00dc22455ea520"
GRANT_V9: Mapping[str, Any] = _freeze({**_BODY_V9, "fingerprint": fingerprint_of(_BODY_V9)})

# -- version 10: the SAME lineage rebind, onto PHASE2_AMENDMENT_6 (FD-A6-01) -------------------------------------
# VERSION 10 (FD-A6-01, 2026-12-28). WHY. The common core gained a sixth successor: the structural AV block as a
# COMMON mechanism, with one profile field UNSET by default (``conduction_block_rule``) and a physics module that no
# module of the package imports. Its invariance against the certified PHASE2_AMENDMENT_5 is MEASURED, not asserted:
# the fifth's tree is rebuilt byte for byte from the live one and the two patients of this very family run sixty
# minutes through both, with the 61 derived rows and the 61 states identical on each. A grant is never edited, so the
# sixth amendment takes a new VERSION.
# WHAT IT GRANTS. Nothing new. Same snapshot, same two cases, same pressure-only domain, same window and policies: a
# LINEAGE REBIND onto the sixth amendment and nothing else. No conduction, no rhythm, no escape rate: the field this
# amendment adds is UNSET and the authority does not read it. While the sixth amendment's record says CANDIDATE an
# ordinary development run still opens nothing -- the gate's own ``certified`` condition is untouched.
GRANT_ID_V10 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V10"
GRANT_VERSION_V10 = 10
CORE_VERSION_V10 = "PHASE2_AMENDMENT_6"
CORE_DIGEST_V10 = "ca1481c80956d0c977effa8e225109770692803f80b4d7fd852b74c8eb2f91bd"
_BODY_V10 = {
    **{key: value for key, value in _BODY_V9.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V10, "grant_version": GRANT_VERSION_V10,
    "core_lineage": {"version_id": CORE_VERSION_V10, "digest": CORE_DIGEST_V10},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V9,
                       "from_core": {"version_id": CORE_VERSION_V9, "digest": CORE_DIGEST_V9}, "to_core": {"version_id": CORE_VERSION_V10, "digest": CORE_DIGEST_V10},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "the structural AV block as a common mechanism, with its one profile field UNSET by default: measured identical on this family's two patients, 61 derived rows and 61 states each, against the tree rebuilt from the certified fifth amendment",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V9,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A6-01 (the common core gained PHASE2_AMENDMENT_6, measured identical with its field UNSET, so version 10 binds the same scope on it) on FD-A5-15",
    "issued_on": "2026-12-28",
}
#: The pinned fingerprint of the body above (version 10). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V10 = "26ede6bb1a4156f4299fffe2dca909c251b52b190d4fbad57a5611c4da3b1968"
GRANT_V10: Mapping[str, Any] = _freeze({**_BODY_V10, "fingerprint": fingerprint_of(_BODY_V10)})


GRANT_ID_V11 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V11"
GRANT_VERSION_V11 = 11
CORE_VERSION_V11 = "PHASE2_AMENDMENT_7"
CORE_DIGEST_V11 = "091a6445728dffd1e24a814acaf56d12a71dddb85e344195284a032d2600c8d7"
_BODY_V11 = {
    **{key: value for key, value in _BODY_V10.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V11, "grant_version": GRANT_VERSION_V11,
    "core_lineage": {"version_id": CORE_VERSION_V11, "digest": CORE_DIGEST_V11},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V10,
                       "from_core": {"version_id": CORE_VERSION_V10, "digest": CORE_DIGEST_V10}, "to_core": {"version_id": CORE_VERSION_V11, "digest": CORE_DIGEST_V11},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "the PROVENANCE of an arrival consciousness impairment, with its one profile field UNSET by default, plus the declaration of the five causes the core must keep separate: measured identical on this family's two patients, 61 derived rows and 61 states each, against the tree rebuilt from the sixth amendment",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V10,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A7-01 (the common core gained PHASE2_AMENDMENT_7, measured identical with its field UNSET, so version 11 binds the same scope on it) on FD-A6-01",
    "issued_on": "2026-12-29",
}
#: The pinned fingerprint of the body above (version 11). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V11 = "03a8d7180f08321bbdbb1487e6f9aa1eb14520a4f259083a85726ef6f22cfb6d"
GRANT_V11: Mapping[str, Any] = _freeze({**_BODY_V11, "fingerprint": fingerprint_of(_BODY_V11)})

# -- version 12: the SAME lineage rebind, onto the REPAIRED PHASE2_AMENDMENT_7 candidate (TD-692) ----------------
# VERSION 12 (FD-A7-12, point 10 of the faculty mandate of 2026-12-29). WHY. Version 11 bound the seventh amendment
# while that candidate's own sources were still settling. Declaring the cascade repair -- the stage now DECLARES the
# 21 files of the mechanism on top of the 2 of the physics, so every earlier tree reconstructs THROUGH it and
# ``touched`` went from 15 files to none -- moved the digest of the SAME 154 sources, from 091a6445… to a6c97f4b…,
# and the grants kept naming a tree the live one no longer builds. A grant is never edited, so the repaired
# candidate takes a new VERSION. This is not a new rule: versions 5, 6, 8 and 9 were issued for exactly this during
# the fourth and the fifth amendments (FD-A4-05, FD-A4-12, FD-A5-14 and FD-A5-15), each because the candidate was
# repaired in its own file.
# WHAT IT GRANTS. Nothing new. Same snapshot, same two cases, same pressure-only domain, same window and policies: a
# LINEAGE REBIND onto the repaired candidate and nothing else. No physiology moved -- the amendment's own profile
# field is still UNSET and this authority does not read it. While the seventh amendment's record says CANDIDATE an
# ordinary development run still opens nothing: the gate's own ``certified`` condition is untouched.
GRANT_ID_V12 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V12"
GRANT_VERSION_V12 = 12
CORE_VERSION_V12 = "PHASE2_AMENDMENT_7"
CORE_DIGEST_V12 = "a6c97f4b63732fe7100645c4cfcca06f345da0853bff51823dc2db912984d07b"
_BODY_V12 = {
    **{key: value for key, value in _BODY_V11.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V12, "grant_version": GRANT_VERSION_V12,
    "core_lineage": {"version_id": CORE_VERSION_V12, "digest": CORE_DIGEST_V12},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V11,
                       "from_core": {"version_id": CORE_VERSION_V11, "digest": CORE_DIGEST_V11}, "to_core": {"version_id": CORE_VERSION_V12, "digest": CORE_DIGEST_V12},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "none: the same PHASE2_AMENDMENT_7 physiology, with the stage's cascade repair DECLARED in its own file (the 21 files of the mechanism on top of the 2 of the physics, so every earlier tree reconstructs through it and `touched` went from 15 files to none), which moved the digest of the same 154 sources",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V11,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A7-12 (the seventh amendment's candidate was repaired by declaring the cascade, so version 12 binds the same scope on the repaired candidate) on FD-A7-01",
    "issued_on": "2026-12-29",
}
#: The pinned fingerprint of the body above (version 12). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V12 = "17a604eb466dc310624bc472b462584e2ecdc2838694041f4c93dbb10703e870"
GRANT_V12: Mapping[str, Any] = _freeze({**_BODY_V12, "fingerprint": fingerprint_of(_BODY_V12)})


# -- version 13: the SAME lineage rebind, onto the candidate whose historical LISTING gate was repaired (TD-762) --
# VERSION 13. WHY. Version 12 bound the seventh amendment's candidate as it stood before the repair of the composed
# historical view's LISTING gate. That gate built its source map with ``rglob`` and handed back plain paths, and each
# stage's ``aN_bytes`` read from DISK the module its own table does not declare, so the 21 modules of the mechanism
# repair were read with their LIVE bytes: the closing stage's freeze digest came out 21605c1b… where the sealed value
# is 3afa71b2…, and the closure's standing guard reported 15 of its own sources as touched. Repairing it -- both doors
# now answer by the same decision and through the text the view already composes, with every declared edit added to
# this stage's OWN reversal table -- moved the digest of the SAME 154 sources, from a6c97f4b… to a17518ca…, and the
# grants kept naming a tree the live one no longer builds. A grant is never edited, so the repaired candidate takes a
# new VERSION. This is not a new rule: versions 5, 6, 8, 9 and 12 were issued for exactly this.
# WHAT IT GRANTS. Nothing new. Same snapshot, same two cases, same pressure-only domain, same window and policies: a
# LINEAGE REBIND onto the repaired candidate and nothing else. No physiology moved -- the amendment's own profile
# field is still UNSET, this authority does not read it, and the six earlier trees recompute to their sealed digests.
# While the seventh amendment's record says CANDIDATE an ordinary development run still opens nothing: the gate's own
# ``certified`` condition is untouched.
GRANT_ID_V13 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V13"
GRANT_VERSION_V13 = 13
CORE_VERSION_V13 = "PHASE2_AMENDMENT_7"
CORE_DIGEST_V13 = "b941a298bba50b817a307f6ec4eebb98c2778dee30a3523c45aa30a29e882e08"
_BODY_V13 = {
    **{key: value for key, value in _BODY_V12.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V13, "grant_version": GRANT_VERSION_V13,
    "core_lineage": {"version_id": CORE_VERSION_V13, "digest": CORE_DIGEST_V13},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V12,
                       "from_core": {"version_id": CORE_VERSION_V12, "digest": CORE_DIGEST_V12}, "to_core": {"version_id": CORE_VERSION_V13, "digest": CORE_DIGEST_V13},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "none: the same PHASE2_AMENDMENT_7 physiology, with the composed historical view's LISTING gate repaired in the stage files and every edit DECLARED in this stage's own reversal table (the closing stage's freeze digest returns to its sealed 3afa71b2… and the closure's standing guard reports no touched source), which moved the digest of the same 154 sources",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V12,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-VIEW-01 (the seventh amendment's candidate was repaired by composing the historical listing gate along the chain, so version 13 binds the same scope on the repaired candidate) on FD-A7-12",
    "issued_on": "2026-12-30",
}
#: The pinned fingerprint of the body above (version 13). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V13 = "a85aa54452d78b6b7f821832dabfdb99b502c358a60c2bf7b64817b10d5396be"
GRANT_V13: Mapping[str, Any] = _freeze({**_BODY_V13, "fingerprint": fingerprint_of(_BODY_V13)})


# -- version 14: the SAME lineage rebind, onto PHASE2_AMENDMENT_8 (the faculty mandate of 2026-12-31) -------------
# VERSION 14. WHY. The common core gained an eighth successor: the oxygen-delivery cascade to lactate, read as
# SEPARATE quantities, with one profile field UNSET by default (``lactate_clearance_adequacy_rule``) and a physics
# module that no module of the package imports. Its invariance against its predecessor is MEASURED, not asserted: the
# seventh's tree is rebuilt byte for byte from the live one and the two patients of this very family run sixty
# minutes through both, with the 61 derived rows and the 61 states identical on each. A grant is never edited, so the
# eighth amendment takes a new VERSION.
# WHAT IT GRANTS. Nothing new. Same snapshot, same two cases, same pressure-only domain, same window and policies: a
# LINEAGE REBIND onto the eighth amendment and nothing else. No lactate rule, no clearance gating, no arrival
# severity: the field this amendment adds is UNSET and the authority does not read it. While the eighth amendment's
# record says CANDIDATE an ordinary development run still opens nothing -- the gate's own ``certified`` condition is
# untouched.
GRANT_ID_V14 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V14"
GRANT_VERSION_V14 = 14
CORE_VERSION_V14 = "PHASE2_AMENDMENT_8"
CORE_DIGEST_V14 = "ddb546186e49dccb7dc151c05d7e74e8cfae4b372fb32d94e7e82ca24ddfaf5b"
_BODY_V14 = {
    **{key: value for key, value in _BODY_V13.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V14, "grant_version": GRANT_VERSION_V14,
    "core_lineage": {"version_id": CORE_VERSION_V14, "digest": CORE_DIGEST_V14},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V13,
                       "from_core": {"version_id": CORE_VERSION_V13, "digest": CORE_DIGEST_V13}, "to_core": {"version_id": CORE_VERSION_V14, "digest": CORE_DIGEST_V14},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "the oxygen-delivery cascade to lactate read as separate quantities (arterial content factored out of relative_delivery, lactate production and clearance factored out of lactate_after_minute, each proven against the core's own value bit for bit) plus the clearance-adequacy rule, with its one profile field UNSET by default and NO new state field: measured identical on this family's two patients, 61 derived rows and 61 states each, against the tree rebuilt from the seventh amendment",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V13,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A8-01 (the common core gained PHASE2_AMENDMENT_8, measured identical with its field UNSET, so version 14 binds the same scope on it) on FD-VIEW-01",
    "issued_on": "2026-12-31",
}
#: The pinned fingerprint of the body above (version 14). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V14 = "5039306dac5659bd7754bd02076227f856c621e5655dc9a0d29356b3da2e9d6a"
GRANT_V14: Mapping[str, Any] = _freeze({**_BODY_V14, "fingerprint": fingerprint_of(_BODY_V14)})

# Pure rebind to the A9 candidate; grants do not certify it.
GRANT_ID_V15 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V15"
GRANT_VERSION_V15 = 15
CORE_VERSION_V15 = "PHASE2_AMENDMENT_9"
CORE_DIGEST_V15 = "49142180abd1d90bf5165261e6ff7c73b43fd55c5a85e2b87349aba8b1e52507"
_BODY_V15 = {
    **{key: value for key, value in _BODY_V14.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V15, "grant_version": GRANT_VERSION_V15,
    "core_lineage": {"version_id": CORE_VERSION_V15, "digest": CORE_DIGEST_V15},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V14,
                       "from_core": {"version_id": CORE_VERSION_V14, "digest": CORE_DIGEST_V14}, "to_core": {"version_id": CORE_VERSION_V15, "digest": CORE_DIGEST_V15},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "explicit delivered assisted ventilation; support is UNSET in both existing GI courses, unchanged against A8 (21 states and derived rows per case); no new authority",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V14,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/PHASE19_ASSISTED_VENTILATION_CANDIDATE.md; user mandate 2027-01-02; pure rebind only",
    "issued_on": "2027-01-02",
}
#: The pinned fingerprint of the body above (version 14). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V15 = "1fc8415124ea7ed76f07be96dca791d72d960b470b8133fec93e22ee0c070985"
GRANT_V15: Mapping[str, Any] = _freeze({**_BODY_V15, "fingerprint": fingerprint_of(_BODY_V15)})


# Pure rebind to the historical-view repair of the same A9 candidate.
GRANT_ID_V16 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V16"
GRANT_VERSION_V16 = 16
CORE_VERSION_V16 = "PHASE2_AMENDMENT_9"
CORE_DIGEST_V16 = "6bf12b26c3ef88536d9191005c70fc6cd07be8c1d2be5d0b0753bd982fc971c7"
_BODY_V16 = {
    **{key: value for key, value in _BODY_V15.items() if key not in ("grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference", "issued_on")},
    "grant_id": GRANT_ID_V16, "grant_version": GRANT_VERSION_V16,
    "core_lineage": {"version_id": CORE_VERSION_V16, "digest": CORE_DIGEST_V16},
    "lineage_rebind": {"kind": "LINEAGE_REBIND_ONLY", "supersedes_grant_id": GRANT_ID_V15,
                       "from_core": {"version_id": CORE_VERSION_V15, "digest": CORE_DIGEST_V15}, "to_core": {"version_id": CORE_VERSION_V16, "digest": CORE_DIGEST_V16},
                       "pressure_snapshot_unchanged": True, "scope_unchanged": True, "new_calibration": False, "new_authority": False,
                       "successor_physiology": "none: A9 historical state shape and representation reconstructed without changing physiology",
                       "successor_reader_declared_by_this_authority": False,
                       "the_live_core_rebuilds_the_earlier_lineage_exactly": True,
                       "older_grants_remain_readable_and_their_artifacts_replayable": True,
                       "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V15,
                       "monitored_limitation": "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE (kept, not fixed)"},
    "decision_reference": "docs/PHASE19_ASSISTED_VENTILATION_CANDIDATE.md; user mandate 2027-01-02; pure rebind only",
    "issued_on": "2027-01-02",
}
#: The pinned fingerprint of the body above (version 16). A grant is never edited: another body is another version.
GRANT_FINGERPRINT_V16 = "763a19619c839490b5af81e9df1746ef0789ad4c20a31c3541dfbc2755a47ec6"
GRANT_V16: Mapping[str, Any] = _freeze({**_BODY_V16, "fingerprint": fingerprint_of(_BODY_V16)})

#: What each registered version pins, by id. Read by ``grant_problems``: a grant is judged against ITS OWN version's pins and by no other version's.
_SPECS: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    GRANT_ID: MappingProxyType({"version": GRANT_VERSION, "snapshot_id": PRESSURE_SNAPSHOT_ID, "value_digest": PRESSURE_VALUE_DIGEST, "fingerprint": GRANT_FINGERPRINT,
                                "configuration_digest": None, "core": (CORE_VERSION, CORE_DIGEST), "basis": None, "rebinds": None}),
    GRANT_ID_V2: MappingProxyType({"version": GRANT_VERSION_V2, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V2,
                                   "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION, CORE_DIGEST), "basis": "promotion", "rebinds": None}),
    GRANT_ID_V3: MappingProxyType({"version": GRANT_VERSION_V3, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V3,
                                   "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V3, CORE_DIGEST_V3), "basis": "lineage_rebind",
                                   # The version this one re-ligates and the core it comes FROM: read from the spec, never from a literal, so a
                                   # later re-ligation is judged as strictly as this one and cannot loosen the rule.
                                   "rebinds": (GRANT_ID_V2, (CORE_VERSION, CORE_DIGEST))}),
    GRANT_ID_V4: MappingProxyType({"version": GRANT_VERSION_V4, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V4,
                                   "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V4, CORE_DIGEST_V4), "basis": "lineage_rebind",
                                   "rebinds": (GRANT_ID_V3, (CORE_VERSION_V3, CORE_DIGEST_V3))}),
    GRANT_ID_V5: MappingProxyType({"version": GRANT_VERSION_V5, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V5,
                                   "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V5, CORE_DIGEST_V5), "basis": "lineage_rebind",
                                   "rebinds": (GRANT_ID_V4, (CORE_VERSION_V4, CORE_DIGEST_V4))}),
    GRANT_ID_V6: MappingProxyType({"version": GRANT_VERSION_V6, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V6,
                                   "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V6, CORE_DIGEST_V6), "basis": "lineage_rebind",
                                   "rebinds": (GRANT_ID_V5, (CORE_VERSION_V5, CORE_DIGEST_V5))}),
    GRANT_ID_V7: MappingProxyType({"version": GRANT_VERSION_V7, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V7,
                                   "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V7, CORE_DIGEST_V7), "basis": "lineage_rebind",
                                   "rebinds": (GRANT_ID_V6, (CORE_VERSION_V6, CORE_DIGEST_V6))}),
    GRANT_ID_V8: MappingProxyType({"version": GRANT_VERSION_V8, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V8,
                                   "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V8, CORE_DIGEST_V8), "basis": "lineage_rebind",
                                   "rebinds": (GRANT_ID_V7, (CORE_VERSION_V7, CORE_DIGEST_V7))}),
    GRANT_ID_V9: MappingProxyType({"version": GRANT_VERSION_V9, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V9,
                                   "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V9, CORE_DIGEST_V9), "basis": "lineage_rebind",
                                   "rebinds": (GRANT_ID_V8, (CORE_VERSION_V8, CORE_DIGEST_V8))}),
    GRANT_ID_V10: MappingProxyType({"version": GRANT_VERSION_V10, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V10,
                                    "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V10, CORE_DIGEST_V10), "basis": "lineage_rebind",
                                    "rebinds": (GRANT_ID_V9, (CORE_VERSION_V9, CORE_DIGEST_V9))}),
    GRANT_ID_V11: MappingProxyType({"version": GRANT_VERSION_V11, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V11,
                                    "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V11, CORE_DIGEST_V11), "basis": "lineage_rebind",
                                    "rebinds": (GRANT_ID_V10, (CORE_VERSION_V10, CORE_DIGEST_V10))}),
    GRANT_ID_V12: MappingProxyType({"version": GRANT_VERSION_V12, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V12,
                                    "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V12, CORE_DIGEST_V12), "basis": "lineage_rebind",
                                    "rebinds": (GRANT_ID_V11, (CORE_VERSION_V11, CORE_DIGEST_V11))}),
    GRANT_ID_V13: MappingProxyType({"version": GRANT_VERSION_V13, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V13,
                                    "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V13, CORE_DIGEST_V13), "basis": "lineage_rebind",
                                    "rebinds": (GRANT_ID_V12, (CORE_VERSION_V12, CORE_DIGEST_V12))}),
    GRANT_ID_V14: MappingProxyType({"version": GRANT_VERSION_V14, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V14,
                                    "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V14, CORE_DIGEST_V14), "basis": "lineage_rebind",
                                    "rebinds": (GRANT_ID_V13, (CORE_VERSION_V13, CORE_DIGEST_V13))}),
    GRANT_ID_V15: MappingProxyType({"version": GRANT_VERSION_V15, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V15,
                                    "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V15, CORE_DIGEST_V15), "basis": "lineage_rebind",
                                    "rebinds": (GRANT_ID_V14, (CORE_VERSION_V14, CORE_DIGEST_V14))}),
    GRANT_ID_V16: MappingProxyType({"version": GRANT_VERSION_V16, "snapshot_id": PRESSURE_SNAPSHOT_ID_V2, "value_digest": PRESSURE_VALUE_DIGEST_V2, "fingerprint": GRANT_FINGERPRINT_V16,
                                    "configuration_digest": CONFIGURATION_DIGEST_V2, "core": (CORE_VERSION_V16, CORE_DIGEST_V16), "basis": "lineage_rebind",
                                    "rebinds": (GRANT_ID_V15, (CORE_VERSION_V15, CORE_DIGEST_V15))}),
})
#: The registry: the registered grants, by faculty decision (version 1 of 2026-11-12, version 2 of 2026-11-16, version 3 of 2026-11-17). Read-only (a tuple of frozen mappings).
REGISTERED_GRANTS: tuple = (GRANT, GRANT_V2, GRANT_V3, GRANT_V4, GRANT_V5, GRANT_V6, GRANT_V7, GRANT_V8, GRANT_V9, GRANT_V10, GRANT_V11, GRANT_V12, GRANT_V13, GRANT_V14, GRANT_V15, GRANT_V16)
#: FD-A5-27: every registered grant BY ITS ID, as a read-only mapping of frozen mappings. It exists because the faculty-review modules need to resolve the grant an artifact names without
#: enumerating the versions by hand: that census was written out in ``runtime_faculty_bundle`` and stopped at version 6 while three later versions were already registered, so an artifact
#: naming one of the three resolved to NOTHING and the faculty panel showed the lineage as empty. The map is computed HERE, inside the one module that may read the registry, so the rule
#: that only the gate decides is untouched: the review modules keep reading a read-only constant and never the registry, ``permits`` or ``grant_problems``. An id that is no registered
#: version resolves to nothing, as before -- that is what the map is for.
GRANTS_BY_ID: Mapping[str, Mapping[str, Any]] = MappingProxyType({grant["grant_id"]: grant for grant in REGISTERED_GRANTS})
#: FD-TONE-09 / FD-TONE-11: the versions a later one replaced, and by which. A superseded grant is never deleted and never edited: it stays registered and readable, and what it
#: authorized still verifies and replays under it. It no longer OPENS anything by ordinary configuration; only an explicit historical reconstruction names it.
SUPERSEDED: Mapping[str, Mapping[str, str]] = MappingProxyType({
    GRANT_ID: MappingProxyType({"by": GRANT_ID_V2, "since": "2026-11-17",
                                "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-PROMOTE-01 (superseded by version 2) and FD-TONE-09 (not selectable for new sessions)"}),
    GRANT_ID_V2: MappingProxyType({"by": GRANT_ID_V3, "since": "2026-11-17",
                                   "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-TONE-11 (the lineage re-ligation: version 3 binds the same scope on the successor core)"}),
    GRANT_ID_V3: MappingProxyType({"by": GRANT_ID_V4, "since": "2026-12-19",
                                   "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A4-03 and FD-E4-24 (the lineage re-ligation: version 4 binds the same scope on PHASE2_AMENDMENT_4)"}),
    GRANT_ID_V4: MappingProxyType({"by": GRANT_ID_V5, "since": "2026-12-20",
                                   "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A4-05 (the lineage reconstruction of the candidate was repaired, so version 5 binds the same scope on the repaired candidate)"}),
    GRANT_ID_V5: MappingProxyType({"by": GRANT_ID_V6, "since": "2026-12-20",
                                   "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A4-12 (the stage's second hiding hole was repaired, so version 6 binds the same scope on the repaired candidate)"}),
    GRANT_ID_V6: MappingProxyType({"by": GRANT_ID_V7, "since": "2026-12-21",
                                   "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A5-12 (the common core gained PHASE2_AMENDMENT_5, measured identical with its three fields UNSET, so version 7 binds the same scope on it)"}),
    GRANT_ID_V7: MappingProxyType({"by": GRANT_ID_V8, "since": "2026-12-21",
                                   "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A5-14 (the stage's parameter-registry hiding hole was repaired, so version 8 binds the same scope on the repaired candidate)"}),
    GRANT_ID_V8: MappingProxyType({"by": GRANT_ID_V9, "since": "2026-12-21",
                                   "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A5-15 (version 8's registry hiding reached only the aliases inside the package; version 9 binds the same scope on the candidate whose hiding reaches every holder)"}),
    GRANT_ID_V9: MappingProxyType({"by": GRANT_ID_V10, "since": "2026-12-28",
                                   "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A6-01 (the common core gained PHASE2_AMENDMENT_6 -- the structural AV block, its field UNSET -- measured identical on this family's two patients, so version 10 binds the same scope on it)"}),
    GRANT_ID_V10: MappingProxyType({"by": GRANT_ID_V11, "since": "2026-12-29",
                                    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A7-01 (the common core gained PHASE2_AMENDMENT_7 -- the arrival-impairment provenance, its field UNSET -- measured identical on this family's two patients, so version 11 binds the same scope on it)"}),
    GRANT_ID_V11: MappingProxyType({"by": GRANT_ID_V12, "since": "2026-12-29",
                                    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A7-12 (declaring the cascade repair moved the digest of the seventh amendment's same 154 sources, so version 12 binds the same scope on the repaired candidate)"}),
    GRANT_ID_V12: MappingProxyType({"by": GRANT_ID_V13, "since": "2026-12-30",
                                    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-VIEW-01 (composing the historical listing gate along the chain moved the digest of the seventh amendment's same 154 sources, so version 13 binds the same scope on the repaired candidate)"}),
    GRANT_ID_V13: MappingProxyType({"by": GRANT_ID_V14, "since": "2026-12-31",
                                    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A8-01 (the common core gained PHASE2_AMENDMENT_8 -- the oxygen-delivery cascade to lactate, its field UNSET and no new state field -- measured identical on this family's two patients, so version 14 binds the same scope on it)"}),
    GRANT_ID_V14: MappingProxyType({"by": GRANT_ID_V15, "since": "2027-01-02", "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A9-01"}),
    GRANT_ID_V15: MappingProxyType({"by": GRANT_ID_V16, "since": "2027-01-02", "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A9-01; A9 historical reconstruction repair"}),
})
#: The ONE version an unqualified development session runs under.
LIVE_GRANT_ID = GRANT_ID_V16
LIVE_GRANT: Mapping[str, Any] = GRANT_V16
#: The pinned fingerprint of the live version, as a constant: a reader outside this module checks the live grant
#: against it WITHOUT naming a version and without reaching the registry or any decision function of this module.
LIVE_GRANT_FINGERPRINT = GRANT_FINGERPRINT_V16
#: The superseded versions that name the SAME pressure point as the live one -- the pure lineage rebinds. A process
#: declaring the historical reconstruction of one of these is indistinguishable from a live session by its snapshot
#: alone, so a configuration gate must refuse it BY NAME. It is computed here, once, from this module's own registry,
#: and published as a READ-ONLY constant: the gate reads the constant, never the registry, and a future re-ligation
#: adds its predecessor by itself instead of a version being written into another module and forgotten there.
SUPERSEDED_ON_THE_LIVE_POINT: frozenset = frozenset(
    str(dict(item).get("grant_id")) for item in REGISTERED_GRANTS
    if str(dict(item).get("grant_id")) in SUPERSEDED
    and dict(dict(item).get("pressure_snapshot") or {}).get("id")
    == dict(dict(LIVE_GRANT).get("pressure_snapshot") or {}).get("id"))


def registered_grant(grant_id: Any, fingerprint: Any = None) -> Mapping[str, Any] | None:
    """The registered grant of that id (and, when asked, that fingerprint), or None: how an artifact's grant block is resolved to the version it ran under."""
    for item in REGISTERED_GRANTS:
        if item.get("grant_id") == grant_id and (fingerprint is None or item.get("fingerprint") == fingerprint):
            return item
    return None


def is_superseded(grant_id: Any) -> bool:
    return grant_id in SUPERSEDED


def reconstruction_named(environ: Any) -> str | None:
    """The superseded grant a process environment DECLARES it reconstructs, or None. Only an exact id of a superseded registered grant counts: anything else declares nothing."""
    try:
        named = str(environ.get(HISTORICAL_RECONSTRUCTION_FLAG, "") or "").strip()
    except Exception:
        return None
    return named if named in SUPERSEDED and registered_grant(named) is not None else None


def grant_for_snapshot(snapshot_id: Any, historical_reconstruction: Any = None) -> Mapping[str, Any] | None:
    """The registered grant a run that names this pressure snapshot stands under, or None.

    An unqualified run gets the ONE version that is not superseded and binds the snapshot (a snapshot only superseded versions bind gets none: it opens nothing). A run that DECLARES
    the historical reconstruction of a superseded grant gets that grant, when it binds this snapshot; a declaration that names another snapshot's grant changes nothing."""
    binding = [item for item in REGISTERED_GRANTS if dict(item.get("pressure_snapshot") or {}).get("id") == snapshot_id]
    if historical_reconstruction is not None and historical_reconstruction in SUPERSEDED:
        named = [item for item in binding if item.get("grant_id") == historical_reconstruction]
        if len(named) == 1:
            return named[0]
    live = [item for item in binding if item.get("grant_id") not in SUPERSEDED]
    return live[0] if len(live) == 1 else None


def lineage_of(grant: Any) -> dict:
    """The core lineage member a grant names, as plain data ({} for anything that is not a grant)."""
    try:
        return dict(dict(grant).get("core_lineage") or {})
    except Exception:
        return {}


def grant_problems(grant: Any, *, case_id: str | None = None, environment: str | None = None, snapshot_id: str | None = None, family: str | None = None,
                   lineage: Mapping | None = None) -> list:
    """Every reason ``grant`` does not authorize this run, by name. Empty means it does. Never raises."""
    problems: list = []
    try:
        if not isinstance(grant, Mapping):
            return [NOT_A_GRANT]
        if grant.get("kind") == TEST_ONLY_FIXTURE_KIND:
            return [TEST_ONLY_GRANT_NOT_LOADABLE]
        text = _canonical(grant)
        for claim in FORBIDDEN_CLAIMS:
            if claim in text:
                problems.append(f"{FORBIDDEN_CLAIM}: {claim}")
        if grant.get("kind") != GRANT_KIND:
            problems.append(WRONG_KIND)
        if grant.get("authority_mode") != AUTHORITY_MODE:
            problems.append(WRONG_MODE)
        if grant.get("status") != STATUS_ACTIVE:
            problems.append(NOT_ACTIVE)
        if grant.get("purpose") != PURPOSE:
            problems.append(WRONG_PURPOSE)
        if not str(grant.get("decision_reference") or "").strip():
            problems.append(NO_DECISION)
        spec = _SPECS.get(grant.get("grant_id"))
        if spec is None or grant.get("grant_version") != spec["version"] or isinstance(grant.get("grant_version"), bool):
            problems.append(NOT_IN_REGISTRY_ID)
            spec = _SPECS[GRANT_ID]                       # the rest is judged against version 1's pins, so an unknown id still gets every other refusal by name
        domain, excluded = tuple(grant.get("domain") or ()), tuple(grant.get("excluded_domains") or ())
        if domain != DOMAIN:
            problems.append(DOMAIN_NOT_PRESSURE)
        if not set(EXCLUDED_DOMAINS) <= set(excluded):
            problems.append(EXCLUSION_MISSING)
        if set(domain) & set(excluded):
            problems.append(EXCLUSION_OVERLAPS)
        snapshot = dict(grant.get("pressure_snapshot") or {})
        if snapshot.get("id") != spec["snapshot_id"] or (snapshot_id is not None and snapshot.get("id") != snapshot_id):
            problems.append(SNAPSHOT_MISMATCH)
        if snapshot.get("value_digest") != spec["value_digest"]:
            problems.append(SNAPSHOT_DIGEST_MISMATCH)
        if spec["configuration_digest"] is not None:
            if snapshot.get("configuration_digest") != spec["configuration_digest"]:
                problems.append(CONFIGURATION_MISMATCH)
            promotion = dict(grant.get("promotion") or {})
            if spec["basis"] == "promotion" and (
                    promotion.get("lineage_decision") != "CONFIG_ONLY_PROMOTION_SUFFICIENT" or promotion.get("successor_core_required") is not False or promotion.get("core_sources_changed") is not False
                    or promotion.get("supersedes_grant_id") != GRANT_ID or promotion.get("new_calibration") is not False or promotion.get("new_physiology") is not False
                    or promotion.get("amendment_3") != "CLOSED"):
                problems.append(PROMOTION_POLICY_WRONG)
            rebind = dict(grant.get("lineage_rebind") or {})
            supersedes, from_core = spec["rebinds"] if spec["rebinds"] else (None, (None, None))
            if spec["basis"] == "lineage_rebind" and (
                    promotion or rebind.get("kind") != "LINEAGE_REBIND_ONLY" or rebind.get("supersedes_grant_id") != supersedes
                    or dict(rebind.get("from_core") or {}) != {"version_id": from_core[0], "digest": from_core[1]}
                    or dict(rebind.get("to_core") or {}) != {"version_id": spec["core"][0], "digest": spec["core"][1]}
                    or rebind.get("pressure_snapshot_unchanged") is not True or rebind.get("scope_unchanged") is not True or rebind.get("new_calibration") is not False
                    or rebind.get("new_authority") is not False or rebind.get("successor_reader_declared_by_this_authority") is not False
                    or rebind.get("the_live_core_rebuilds_the_earlier_lineage_exactly") is not True):
                problems.append(REBIND_POLICY_WRONG)
            if spec["basis"] != "lineage_rebind" and rebind:
                problems.append(REBIND_POLICY_WRONG)
        core = dict(grant.get("core_lineage") or {})
        if (core.get("version_id"), core.get("digest")) != tuple(spec["core"]):
            problems.append(CORE_MISMATCH)
        if lineage is not None and (str(lineage.get("version_id")) != core.get("version_id") or str(lineage.get("digest")) != core.get("digest")):
            problems.append(CORE_MISMATCH)
        if tuple(grant.get("cases") or ()) != CASES:
            problems.append(CASE_NOT_NAMED)
        if case_id is not None and case_id not in tuple(grant.get("cases") or ()):
            problems.append(CASE_NOT_NAMED)
        if family is not None and (family != FAMILY or grant.get("family") != FAMILY):
            problems.append(FAMILY_MISMATCH)
        if tuple(grant.get("environments") or ()) != ENVIRONMENTS or (environment is not None and environment not in tuple(grant.get("environments") or ())):
            problems.append(ENVIRONMENT_NOT_NAMED)
        window = dict(grant.get("window") or {})
        if window.get("max_minute") != WINDOW_MINUTES or isinstance(window.get("max_minute"), bool):
            problems.append(WINDOW_WRONG)
        boundary = dict(grant.get("collapse_boundary") or {})
        if (boundary.get("boundary") != "ESTABLISHED" or boundary.get("impending_is_a_boundary") is not False or boundary.get("fails_closed") is not True
                or boundary.get("is_a_terminal_state") is not False or boundary.get("checked") != "PRECOMMIT_EVERY_MINUTE_OF_THE_INTERVAL"):
            problems.append(BOUNDARY_POLICY_WRONG)
        policy = dict(grant.get("failure_policy") or {})
        if (policy.get("silent_fallback_to_the_legacy_engine") is not False or policy.get("after_the_first_commit") != "INVALID_FOR_CONTINUATION"
                or policy.get("is_patient_death") is not False):
            problems.append(FAILURE_POLICY_WRONG)
        overlay = dict(grant.get("consciousness_overlay") or {})
        if overlay.get("snapshot_id") != OVERLAY_SNAPSHOT_ID or overlay.get("label") != OVERLAY_LABEL or overlay.get("used_as_pressure_calibration") is not False:
            problems.append(OVERLAY_WRONG)
        if overlay.get("authority") is not False or overlay.get("resident_visible") is not False or overlay.get("writes_mental_status") is not False:
            problems.append(OVERLAY_AUTHORITATIVE)
        if grant.get("fingerprint") != fingerprint_of(grant):
            problems.append(FINGERPRINT_MISMATCH)
        if grant.get("fingerprint") != spec["fingerprint"]:
            problems.append(FINGERPRINT_NOT_PINNED)
    except Exception as error:
        problems.append(f"{NOT_A_GRANT}: {type(error).__name__}")
    return problems


def permits(*, case_id: str | None, environment: str | None, snapshot_id: str | None, family: str | None, domain: Sequence[str],
            lineage: Mapping | None = None, historical_reconstruction: str | None = None, rebuilt_lineages: Sequence[Mapping] = ()) -> tuple:
    """``(ok, reasons)``: does a REGISTERED grant authorize exactly this run? The ONE question the authority gate asks.

    The grant is read from the registry in this module, never from an environment variable, a file, a query parameter or the caller.

    FD-TONE-09 / FD-TONE-11: a SUPERSEDED version authorizes nothing by ordinary configuration. It answers yes only to a run that DECLARES the historical reconstruction of that very
    grant (``historical_reconstruction`` is its id) while the live certified core rebuilds, exactly, the lineage member the grant names (``rebuilt_lineages``, which the gate reads from
    the lineage's own stage modules and never from the caller's word about the grant). Every other version is asked as before, against the live lineage."""
    reasons: list = []
    if tuple(domain) != DOMAIN:
        return False, [DOMAIN_NOT_PRESSURE]
    # P3-248 (review L4): the ONE question names EVERY dimension of the run. ``grant_problems`` checks only the dimensions it is given (it is also used to judge a
    # grant by itself), so an omitted dimension here would have been a fail-open answer.
    for name, value in (("case_id", case_id), ("environment", environment), ("snapshot_id", snapshot_id), ("family", family), ("lineage", lineage)):
        if value is None or (isinstance(value, str) and not value.strip()):
            return False, [f"{RUN_DIMENSION_NOT_NAMED}: {name}"]
    rebuilt = [(str(dict(item).get("version_id")), str(dict(item).get("digest"))) for item in (rebuilt_lineages or ()) if isinstance(item, Mapping)]
    named = registered_grant(historical_reconstruction) if isinstance(historical_reconstruction, str) and historical_reconstruction in SUPERSEDED else None
    if named is not None and dict(named.get("pressure_snapshot") or {}).get("id") == snapshot_id:
        # A declared reconstruction of the grant that binds THIS snapshot is decided by that grant ALONE: it never falls through to the live version (the site resolves the
        # same grant, so the gate and the site cannot disagree). It runs on the live core -- the one the live grant names -- and only while that core rebuilds the grant's own.
        identity, own, live_core = named.get("grant_id"), lineage_of(named), lineage_of(LIVE_GRANT)
        try:
            running_on = (str(lineage.get("version_id")), str(lineage.get("digest")))
        except Exception:
            running_on = (None, None)
        if running_on != (live_core.get("version_id"), live_core.get("digest")):
            return False, [f"{CORE_MISMATCH}: a historical reconstruction runs on the live core the live grant names"]
        if (str(own.get("version_id")), str(own.get("digest"))) not in rebuilt:
            return False, [f"{RECONSTRUCTION_NOT_POSSIBLE}: {identity} names {own.get('version_id')!r}"]
        found = grant_problems(named, case_id=case_id, environment=environment, snapshot_id=snapshot_id, family=family, lineage=own)
        return (not found), found
    for grant in REGISTERED_GRANTS:
        identity = grant.get("grant_id")
        if identity in SUPERSEDED:
            reasons.append(f"{SUPERSEDED_FOR_NEW_SESSIONS}: {identity} was superseded by {SUPERSEDED[identity]['by']}; it replays and verifies what it authorized, and opens nothing")
            continue
        found = grant_problems(grant, case_id=case_id, environment=environment, snapshot_id=snapshot_id, family=family, lineage=lineage)
        if not found:
            return True, []
        reasons.extend(found)
    if not REGISTERED_GRANTS:
        reasons.append(UNKNOWN_GRANT)
    return False, reasons


def summary(grant: Mapping | None = None) -> dict:
    """What an artifact says about the grant it ran under: identity and bindings, never the whole body."""
    grant = GRANT if grant is None else grant
    extra = {} if "promotion" not in grant else {"pressure_configuration_digest": dict(grant.get("pressure_snapshot") or {}).get("configuration_digest"),
                                                 "lineage_decision": dict(grant.get("promotion") or {}).get("lineage_decision")}
    if "lineage_rebind" in grant:
        extra = {"pressure_configuration_digest": dict(grant.get("pressure_snapshot") or {}).get("configuration_digest"),
                 "lineage_decision": dict(grant.get("lineage_rebind") or {}).get("kind"), "supersedes_grant_id": dict(grant.get("lineage_rebind") or {}).get("supersedes_grant_id")}
    return {**extra, "grant_id": grant.get("grant_id"), "grant_version": grant.get("grant_version"), "kind": grant.get("kind"), "authority_mode": grant.get("authority_mode"),
            "fingerprint": grant.get("fingerprint"), "domain": list(grant.get("domain") or ()), "excluded_domains": list(grant.get("excluded_domains") or ()),
            "cases": list(grant.get("cases") or ()), "pressure_snapshot_id": dict(grant.get("pressure_snapshot") or {}).get("id"),
            "core_version": dict(grant.get("core_lineage") or {}).get("version_id"), "window_max_minute": dict(grant.get("window") or {}).get("max_minute"),
            "decision_reference": grant.get("decision_reference")}


def _guard_the_grant() -> None:
    """Refuse to import a grant that has drifted: its body must match the fingerprint pinned in this file, and be a grant ``grant_problems`` accepts."""
    if fingerprint_of(_BODY) != GRANT_FINGERPRINT:
        raise RuntimeError(f"the pressure grant body changed (fingerprint {fingerprint_of(_BODY)}): a grant is never edited; issue a new version and pin it")
    if fingerprint_of(_BODY_V2) != GRANT_FINGERPRINT_V2:
        raise RuntimeError(f"the pressure grant version 2 body changed (fingerprint {fingerprint_of(_BODY_V2)}): a grant is never edited; issue a new version and pin it")
    if fingerprint_of(_BODY_V3) != GRANT_FINGERPRINT_V3:
        raise RuntimeError(f"the pressure grant version 3 body changed (fingerprint {fingerprint_of(_BODY_V3)}): a grant is never edited; issue a new version and pin it")
    if fingerprint_of(_BODY_V4) != GRANT_FINGERPRINT_V4:
        raise RuntimeError(f"the pressure grant version 4 body changed (fingerprint {fingerprint_of(_BODY_V4)}): a grant is never edited; issue a new version and pin it")
    # Every registered version but the live one is superseded, each by a registered one: the rule does not count to a
    # fixed number of versions, so a later lineage re-ligation cannot loosen it.
    if (set(SUPERSEDED) != {item["grant_id"] for item in REGISTERED_GRANTS} - {LIVE_GRANT_ID}
            or LIVE_GRANT_ID in SUPERSEDED or any(item["by"] not in _SPECS for item in SUPERSEDED.values())):
        raise RuntimeError("the supersession registry does not name every earlier version, each replaced by a registered one")
    for registered in REGISTERED_GRANTS:
        found = grant_problems(registered)
        if found:
            raise RuntimeError(f"the registered pressure grant {registered.get('grant_id')} is not a valid grant: {found}")


_guard_the_grant()
