"""P3-489: the explicit development grant of the LIVE manual NOREPINEPHRINE control (``GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V1``).

Faculty decisions FD-AUTHNE-01 to FD-AUTHNE-12 (2026-11-21) promote the ratified manual norepinephrine rate control (FD-NR-01) to a LIVE DEVELOPMENT authority for the GI haemorrhage family, and nothing else. This
module is DATA ONLY, like ``runtime_pressure_grant`` (it imports nothing of the repository on purpose, so that nothing can reach the registry through it): one immutable, fingerprinted record that binds the whole
scope in one place -- the ratified GI pressure snapshot, the ratified common tone snapshot, the core lineage that carries the support, the order-safety successor of the reader, the writer version, the cases, the
domain, the operations and units, and what an artifact must say to be replayed.

A grant is never edited. ``GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V3`` is neither modified nor superseded by this one: it stays the grant of every run that does not name a tone snapshot (FD-AUTHNE-08), with
norepinephrine still NOT granted. This grant opens a run ONLY when the environment names the tone snapshot AND the ratified pressure snapshot (the selector is ``MRS_PHASE3_AUTHORITY_TONE_SNAPSHOT``): neither
selector alone, nor the grant alone, suffices, and nothing falls back to the other grant.

What it grants: the pressure domain (``sbp``, ``dbp``, ``map``), the same domain as version 3, with the norepinephrine order classes the order contract below reads, and nothing else. The tone support is an INTERNAL
state of the common run: it is not a domain, it is never visible to the resident and it is not used for scoring. What it never grants is listed in ``not_granted``.
"""
from __future__ import annotations

import hashlib
import json
from types import MappingProxyType
from typing import Any, Mapping, Sequence

MODULE_VERSION = "P3-489"
GRANT_KIND = "FACULTY_GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT"
GRANT_ID = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V1"
GRANT_VERSION = 1
AUTHORITY_MODE = "PRESSURE_ONLY"
STATUS_ACTIVE = "ACTIVE_FOR_DEVELOPMENT_EXPERIMENT"
PURPOSE = "DEVELOPMENT_AUTHORITY_EXPERIMENT_ONLY"
ARTIFACT_LABEL = "REAL_DEVELOPMENT_PRESSURE_AUTHORITY"       # the authority is still the PRESSURE authority; the grant id and the norepinephrine_authority block tell the two runs apart
OVERLAY_LABEL = "FACULTY_ACCEPTED_FOR_DEVELOPMENT_COMPARISON"
DOMAIN = ("sbp", "dbp", "map")
EXCLUDED_DOMAINS = ("consciousness", "mental_status", "collapse", "terminal", "pulse", "oxygenation", "lactate", "hb")
FAMILY = "gi_bleed"
CASES = ("gi_bleed_57m", "gi_bleed_72f")
ENVIRONMENTS = ("development",)
WINDOW_MINUTES = 240
OVERLAY_SNAPSHOT_ID = "GI_DEVELOPMENT_SNAPSHOT_V1"

# -- what the grant binds, written as literals ON PURPOSE (a value read from another module at import would be a comparison of a thing with itself) ---------------------------------------------------
PRESSURE_SNAPSHOT_ID = "GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1"
PRESSURE_VALUE_DIGEST = "7270cf8599de0095088601acfe1df4d88b2aa9e38483fbdaf6844a1c2cce65c5"
PRESSURE_CONFIGURATION_DIGEST = "70e6826cb2844bace6e3249058638340d00d80f84f8fdd2a5a2e752028db0641"
TONE_SNAPSHOT_ID = "COMMON_TONE_DEVELOPMENT_SNAPSHOT_V1"
TONE_CONFIGURATION_DIGEST = "bdc90a1719472be39d5d5f8a95d08799189dd1e1507a39b238441fdabe93e5d4"
TONE_VALUES_DIGEST = "6d5a4654c9f0167e450ec7abeb02291ac7d4cde4e4ffed27ab85b1163fc5bd8c"
TONE_RECORD_DIGEST = "ee1740ca77173ce0797268f8327f21fc29304c5c54ff2c642c1f2bdfb3270356"
TONE_RECORD_FILE_SHA256 = "1f2ebb46190e72ec150897037a397f788164fb7f29b46337dbb94328d0be8e2c"
TONE_RATIFICATION_DIGEST = "a5a8f4370e240a07406111e0fedf40884e7e382dbd08643949bc82201452bab2"
TONE_HUMAN_RECORD_DIGEST = "50807dfc418226aed48826864abf6ac14c8d5d785f9e1f2ed68207091afe0804"
TONE_SNAPSHOT_FLAG = "MRS_PHASE3_AUTHORITY_TONE_SNAPSHOT"
PROFILE_FIELD = "vasoconstrictor_support_to_tone_gain"
CORE_VERSION = "PHASE2_AMENDMENT_3"
CORE_DIGEST = "867bac09e09bb5c04629e73fbbdec0f7e1f100da17ef8966f580ba91067a7c9c"
WRITER_VERSION = "norepinephrine_rate_history/P3-431"
WRITER_TYPES = ("norepinephrine", "norepinephrine_rate_history")
#: The order-safety successor of the reader (the SECOND successor, FD-ORDER-01): the live reader must be exactly this one, or the grant opens nothing (a changed reader is a new succession and a new decision).
READER_GIT_BLOB = "a71a3888bc687a17a9eea24a6b06096ad58ae448"
READER_SHA256 = "39308bfd456f3b8443d9050bf9917ed3d7c47cd2a0086484dae113417b50d1c5"
READER_SUCCESSION_RECORD_DIGEST = "286053a6ac8063a46ccc83db78357f861f87193f92892a561a91ede4b2b00b5a"
ORDER_SAFETY_CHECKPOINT_DIGEST = "e5ccba3ca2c1dd5051ce0287cf4c1f1c963b2a2aa3e72cff6da8c2bc1b5bd908"
EARLIER_GRANT_ID = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V3"
EARLIER_GRANT_FINGERPRINT = "see runtime_pressure_grant.GRANT_FINGERPRINT_V3 (the earlier grant is neither read nor modified here)"

# -- version 2: a PURE LINEAGE REBIND to PHASE2_AMENDMENT_4 (FD-A4-03) -----------------------------------------------------------------------------------------------------------
# The common core gained one successor, PHASE2_AMENDMENT_4, whose only physiology is an OPTIONAL patient anchor that no case declares, and which is proven to leave every case
# byte for byte as it was. Nothing this grant authorizes changes: same snapshots, same cases, same domain, same window, same order contract, same reader, same writer, same
# policies. Only the certified lineage member the grant names moves, and with it the pressure grant it extends, which was rebound the same way. A grant is never edited, so
# this is a new version with its own fingerprint; version 1 stays registered, reproducible and unable to open a new session.
GRANT_ID_V2 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V2"
GRANT_VERSION_V2 = 2
CORE_VERSION_V2 = "PHASE2_AMENDMENT_4"
CORE_DIGEST_V2 = "830a71863db649b3c91377d0a6ec87c5860bdca1fe8053e8dd4e8a65d3146060"
EARLIER_GRANT_ID_V2 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V4"

#: What a grant of this kind may never claim, anywhere in its record.
FORBIDDEN_CLAIMS = ("CLINICALLY_VALIDATED", "CLINICALLY_CALIBRATED", "PRODUCTION_APPROVED", "RESIDENT_APPROVED", "CLINICALLY_APPROVED", "CONSCIOUSNESS_AUTHORITY_GRANTED", "MENTAL_STATUS_AUTHORITY_GRANTED",
                    "TERMINAL_AUTHORITY_GRANTED", "VASOPRESSOR_DOSE_RESPONSE_VALIDATED")

#: The operations the order contract reads and the units it requires. An operation the engine names ``adjust`` or ``continue`` is read by what it SAYS (an explicit absolute rate in mcg/min): the faculty's INCREASE,
#: DECREASE and RESTART are an explicit rate that is higher than, lower than, or follows a stop of, the rate before it.
SUPPORTED_SEMANTICS = ("START", "INCREASE", "DECREASE", "STOP", "RESTART")
ENGINE_OPERATIONS = ("start", "adjust", "continue", "stop")
UNITS = "mcg/min"
UNSUPPORTED_SEMANTICS = ("mcg/kg/min", "target-based titration", "MAP or SBP target orders", "relative dose arithmetic", "a rate without a unit", "a restart without an explicit rate",
                         "automatic control", "another vasopressor", "an order that names no drug while the norepinephrine runs", "a bare continuation without a rate")

NOT_GRANTED = ("production", "resident deployment", "the first pilot", "consciousness authority", "mental_status writes", "terminal semantics", "collapse authority", "clinical validation", "a new calibration",
               "a recalibration of the tone, the pump coupling or the afterload coupling", "a weight-based dose", "target-based or automatic titration", "any other vasopressor", "pump-limited families",
               "pulmonary edema authority", "source control", "any non-pressure domain", "a resident-visible tone variable", "scoring")

# -- problem codes (every refusal has a name) ------------------------------------------------------------------------------------------------------------------------------------------------
NOT_A_GRANT = "NOT_A_NOREPINEPHRINE_GRANT"
UNKNOWN_GRANT = "NOREPINEPHRINE_GRANT_IS_NOT_IN_THE_REGISTRY"
WRONG_KIND = "WRONG_NOREPINEPHRINE_GRANT_KIND"
NOT_ACTIVE = "NOREPINEPHRINE_GRANT_IS_NOT_ACTIVE_FOR_DEVELOPMENT"
WRONG_MODE = "NOREPINEPHRINE_GRANT_MODE_IS_NOT_PRESSURE_ONLY"
DOMAIN_NOT_PRESSURE = "NOREPINEPHRINE_GRANT_DOMAIN_IS_NOT_EXACTLY_SBP_DBP_MAP"
EXCLUSION_WRONG = "NOREPINEPHRINE_GRANT_DOES_NOT_EXCLUDE_EVERY_NON_PRESSURE_DOMAIN"
PRESSURE_SNAPSHOT_MISMATCH = "NOREPINEPHRINE_GRANT_NAMES_ANOTHER_PRESSURE_SNAPSHOT"
TONE_SNAPSHOT_MISMATCH = "NOREPINEPHRINE_GRANT_NAMES_ANOTHER_TONE_SNAPSHOT"
CORE_MISMATCH = "NOREPINEPHRINE_GRANT_NAMES_ANOTHER_CORE_LINEAGE"
CASE_NOT_NAMED = "NOREPINEPHRINE_GRANT_DOES_NOT_NAME_THIS_CASE"
FAMILY_MISMATCH = "NOREPINEPHRINE_GRANT_IS_FOR_ANOTHER_FAMILY"
ENVIRONMENT_NOT_NAMED = "NOREPINEPHRINE_GRANT_DOES_NOT_NAME_THIS_ENVIRONMENT"
WINDOW_WRONG = "NOREPINEPHRINE_GRANT_WINDOW_IS_NOT_THE_PREDEFINED_LIMIT"
BOUNDARY_POLICY_WRONG = "NOREPINEPHRINE_GRANT_COLLAPSE_BOUNDARY_POLICY_IS_NOT_ESTABLISHED_PRECOMMIT_FAIL_CLOSED"
FAILURE_POLICY_WRONG = "NOREPINEPHRINE_GRANT_FAILURE_POLICY_IS_NOT_PERMANENT_FAIL_CLOSED"
OVERLAY_WRONG = "NOREPINEPHRINE_GRANT_OVERLAY_IS_NOT_COMPARISON_ONLY_UNDER_TONE"
ORDER_CONTRACT_WRONG = "NOREPINEPHRINE_GRANT_ORDER_CONTRACT_IS_NOT_THE_EXPLICIT_ABSOLUTE_RATE_CONTRACT"
WRITER_WRONG = "NOREPINEPHRINE_GRANT_WRITER_IS_NOT_THE_PINNED_ONE"
READER_WRONG = "NOREPINEPHRINE_GRANT_NAMES_ANOTHER_READER_SUCCESSOR"
NOT_GRANTED_INCOMPLETE = "NOREPINEPHRINE_GRANT_DOES_NOT_LIST_EVERY_THING_IT_DOES_NOT_GRANT"
GRANT_VERSION_WRONG = "NOREPINEPHRINE_GRANT_VERSION_IS_NOT_THE_ONE_THIS_ID_DECLARES"
REBIND_NOT_PURE = "NOREPINEPHRINE_GRANT_REBIND_IS_NOT_A_PURE_LINEAGE_REBIND"
SUPERSEDED_FOR_NEW_SESSIONS = "NOREPINEPHRINE_GRANT_IS_SUPERSEDED_AND_CANNOT_OPEN_A_NEW_SESSION"
FINGERPRINT_MISMATCH = "NOREPINEPHRINE_GRANT_FINGERPRINT_DOES_NOT_MATCH_ITS_BODY"
FINGERPRINT_NOT_PINNED = "NOREPINEPHRINE_GRANT_FINGERPRINT_IS_NOT_THE_PINNED_ONE"
FORBIDDEN_CLAIM = "NOREPINEPHRINE_GRANT_CARRIES_A_CLAIM_NO_FACULTY_DECISION_GRANTED"
EARLIER_GRANT_MUTATED = "NOREPINEPHRINE_GRANT_CLAIMS_TO_REPLACE_AN_EARLIER_GRANT"
RUN_DIMENSION_NOT_NAMED = "THE_RUN_DOES_NOT_NAME_EVERY_DIMENSION_THE_NOREPINEPHRINE_GRANT_BINDS"
NO_DECISION = "NOREPINEPHRINE_GRANT_HAS_NO_DECISION_REFERENCE"


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=list)


def _plain(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_plain(item) for item in value]
    return value


def _freeze(value: Any) -> Any:
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    return value


def fingerprint_of(body: Mapping) -> str:
    """The digest of the grant's whole content except its own fingerprint."""
    return hashlib.sha256(_canonical(_plain({key: value for key, value in dict(body).items() if key != "fingerprint"})).encode("ascii")).hexdigest()


_BODY = {
    "kind": GRANT_KIND, "grant_id": GRANT_ID, "grant_version": GRANT_VERSION, "authority_mode": AUTHORITY_MODE, "status": STATUS_ACTIVE, "purpose": PURPOSE,
    "domain": DOMAIN, "excluded_domains": EXCLUDED_DOMAINS, "family": FAMILY, "cases": CASES, "environments": ENVIRONMENTS,
    "window": {"max_minute": WINDOW_MINUTES, "basis": "the predefined time limit of the experiment (FD-AUTH-07)"},
    "pressure_snapshot": {"id": PRESSURE_SNAPSHOT_ID, "value_digest": PRESSURE_VALUE_DIGEST, "configuration_digest": PRESSURE_CONFIGURATION_DIGEST,
                          "faculty_status": "RATIFIED_FOR_DEVELOPMENT_EXPERIMENTS", "unchanged_from_the_earlier_grant": True,
                          "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-RATIFY-03 and FD-PROMOTE-01"},
    "tone_snapshot": {"id": TONE_SNAPSHOT_ID, "configuration_digest": TONE_CONFIGURATION_DIGEST, "values_digest": TONE_VALUES_DIGEST, "record_digest": TONE_RECORD_DIGEST,
                      "record_file_sha256": TONE_RECORD_FILE_SHA256, "ratification_digest": TONE_RATIFICATION_DIGEST, "human_record_digest": TONE_HUMAN_RECORD_DIGEST,
                      "faculty_status": "RATIFIED_FOR_DEVELOPMENT_EXPERIMENTS", "profile_field": PROFILE_FIELD, "selector_flag": TONE_SNAPSHOT_FLAG,
                      "witness": "CENTER_REFERENCE", "copied_not_recomputed": True, "low_and_high_are_test_witnesses_and_are_never_read": True,
                      "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-TONE-RATIFY-01 to FD-TONE-RATIFY-09 and FD-NR-01"},
    "collapse_boundary": {"boundary": "ESTABLISHED", "impending_is_a_boundary": False, "source": "CONSCIOUSNESS_OVERLAY_V1_RUN", "checked": "PRECOMMIT_EVERY_MINUTE_OF_THE_INTERVAL",
                          "fails_closed": True, "is_a_terminal_state": False, "is_patient_death": False, "resident_text": "none"},
    "failure_policy": {"before_the_first_commit": "EXPERIMENT_HALTED_AND_THE_LEGACY_ENCOUNTER_IS_UNCHANGED", "after_the_first_commit": "INVALID_FOR_CONTINUATION",
                       "silent_fallback_to_the_legacy_engine": False, "is_patient_death": False,
                       "a_norepinephrine_order_the_contract_does_not_read": "PERMANENT_FAIL_CLOSED", "recovery_of_a_malformed_order": False,
                       "silent_fallback_to_the_earlier_grant_the_shadow_mapping_or_a_witness_name": False},
    "consciousness_overlay": {"snapshot_id": OVERLAY_SNAPSHOT_ID, "snapshot_status": "RATIFIED_FOR_DEVELOPMENT_EXPERIMENTS", "label": OVERLAY_LABEL, "role": "CANDIDATE_OVERLAY_NONAUTHORITATIVE",
                              "authority": False, "resident_visible": False, "writes_mental_status": False, "used_as_pressure_calibration": False,
                              "carries_the_same_tone_configuration_as_the_pressure": True, "under_tone": "CONSCIOUSNESS_UNDER_TONE_UNRESOLVED",
                              "boundary_is_a_guard_only_under_tone": True},
    "core_lineage": {"version_id": CORE_VERSION, "digest": CORE_DIGEST},
    "order_contract": {"drug": "norepinephrine", "engine_operations": ENGINE_OPERATIONS, "supported_semantics": SUPPORTED_SEMANTICS, "units": UNITS, "rates": "explicit absolute and finite",
                       "a_stop_needs_no_rate": True, "the_authority_verifies_the_contract_independently_of_the_shadow_mapping": True, "raw_order_remains_the_correct_boundary": True,
                       "unsupported_and_failed_closed": UNSUPPORTED_SEMANTICS, "reader_successor": {"git_blob": READER_GIT_BLOB, "sha256": READER_SHA256,
                                                                                                    "succession_record_digest": READER_SUCCESSION_RECORD_DIGEST,
                                                                                                    "checkpoint_digest": ORDER_SAFETY_CHECKPOINT_DIGEST}},
    "writer": {"types": WRITER_TYPES, "version": WRITER_VERSION, "one_infusion_one_ordered_rate": True, "no_drug_to_mmhg_equation": True,
               "path": "order -> rate history -> vasoconstrictor support -> common T -> pressure", "constants_changed": False},
    "replay_identity": {"artifact_label": ARTIFACT_LABEL, "distinguished_by": "the grant id and fingerprint and the norepinephrine_authority block", "an_artifact_names_this_grant_by_id_and_fingerprint": True, "tone_values_are_held_to_the_snapshot_in_every_captured_scenario": True,
                        "a_historical_artifact_replays_under_its_own_grant": True},
    "extends": {"grant_id": EARLIER_GRANT_ID, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
    "not_granted": NOT_GRANTED,
    "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-AUTHNE-01 to FD-AUTHNE-12",
    "issued_on": "2026-11-21",
}

#: Pinned in this file, like the other grants' fingerprints: the body above may not drift without a new version and a new pin.
GRANT_FINGERPRINT = "d79637c47343b82f0fbb4cb54cc89f5c3027d596d1e4fe086642e50580a45fb7"

#: The second version: the SAME body with the lineage it names moved, and a block that says so in the grant itself.
_BODY_V2 = {**_BODY, "grant_id": GRANT_ID_V2, "grant_version": GRANT_VERSION_V2,
            "core_lineage": {"version_id": CORE_VERSION_V2, "digest": CORE_DIGEST_V2},
            "extends": {"grant_id": EARLIER_GRANT_ID_V2, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
            "lineage_rebind": {"of": GRANT_ID, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION, "digest": CORE_DIGEST},
                               "to_core": {"version_id": CORE_VERSION_V2, "digest": CORE_DIGEST_V2},
                               "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                               "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                               "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                               "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A4-03"},
            "issued_on": "2026-12-19"}
GRANT_FINGERPRINT_V2 = "5225a5851893aef5b9c39cc6f23b720920ff3b473df22a79806191f3d97b2de5"

# -- version 3: the SAME pure lineage rebind, on the REPAIRED candidate (FD-A4-05) ---------------------------------------------------------------------------------------------
# Version 2 was issued on ``PHASE2_AMENDMENT_4`` while that candidate's stage module still had the reconstruction hole
# (a reader that asked an ancestor for one file read the live bytes). Repairing it, inside the stage's own file, changed
# the candidate's digest; a grant is never edited, so the repair arrives as version 3. Nothing this grant authorizes
# moves: same snapshots, same cases, same domain, same window, same order contract, same reader, same writer, same
# policies, and the pressure grant it extends was rebound the same way. Version 2 stays registered and reproducible as
# the record of what it authorized, and -- as for the pressure grant -- the core it names can no longer be built from
# the live tree, because the candidate it named was repaired before being certified. That is said here, not hidden.
GRANT_ID_V3 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V3"
GRANT_VERSION_V3 = 3
CORE_VERSION_V3 = "PHASE2_AMENDMENT_4"
CORE_DIGEST_V3 = "16ce73a3fcdbf7a32ad4f0ab8aa9ecb2174f0c496f9b241df8459199091c3b70"
EARLIER_GRANT_ID_V3 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V5"
_BODY_V3 = {**_BODY, "grant_id": GRANT_ID_V3, "grant_version": GRANT_VERSION_V3,
            "core_lineage": {"version_id": CORE_VERSION_V3, "digest": CORE_DIGEST_V3},
            "extends": {"grant_id": EARLIER_GRANT_ID_V3, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
            "lineage_rebind": {"of": GRANT_ID_V2, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION_V2, "digest": CORE_DIGEST_V2},
                               "to_core": {"version_id": CORE_VERSION_V3, "digest": CORE_DIGEST_V3},
                               "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                               "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                               "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                               "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V2,
                               "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A4-05"},
            "issued_on": "2026-12-20"}
GRANT_FINGERPRINT_V3 = "f1dea6b55b12a4b96a50d729105200e73793dfedab4f7fe5786111ae974ae3e1"

# -- version 4: the SAME pure lineage rebind, on the candidate repaired a SECOND time (FD-A4-12) ------------------
# The certification found a second hiding hole in the same stage module -- the anchors' generated ``__repr__`` still
# named the stage's field, and a closed probe hashes the courses with ``default=str`` -- so nine reference course
# digests moved under an inert stage. Repairing it inside the stage's own file moved the candidate's digest again; a
# grant is never edited, so the repair arrives as version 4. Nothing this grant authorizes moves.
GRANT_ID_V4 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V4"
GRANT_VERSION_V4 = 4
CORE_VERSION_V4 = "PHASE2_AMENDMENT_4"
CORE_DIGEST_V4 = "a7bdd4ada7c2056a737ef7f1c39ae51b890c637ecd43b260c65aa37035b69cf0"
EARLIER_GRANT_ID_V4 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V6"
_BODY_V4 = {**_BODY, "grant_id": GRANT_ID_V4, "grant_version": GRANT_VERSION_V4,
            "core_lineage": {"version_id": CORE_VERSION_V4, "digest": CORE_DIGEST_V4},
            "extends": {"grant_id": EARLIER_GRANT_ID_V4, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
            "lineage_rebind": {"of": GRANT_ID_V3, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION_V3, "digest": CORE_DIGEST_V3},
                               "to_core": {"version_id": CORE_VERSION_V4, "digest": CORE_DIGEST_V4},
                               "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                               "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                               "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                               "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V3,
                               "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A4-12"},
            "issued_on": "2026-12-20"}
GRANT_FINGERPRINT_V4 = "b8b6ddabcbcfd89af4fe82cd3c9a34e54ce97b089806ef1dfd4b0097cec09c32"

# -- version 5: the SAME pure lineage rebind, onto PHASE2_AMENDMENT_5 (FD-A5-12) ---------------------------------
# The common core gained a further successor: three profile fields UNSET by default and a physics module that no
# module of the package imports. Its invariance against the certified PHASE2_AMENDMENT_4 is MEASURED, not asserted --
# that tree is rebuilt byte for byte from the live one and the same values run through both implementations, family by
# family and case by case. A grant is never edited, so the rebind arrives as version 5. Nothing this grant authorizes
# moves: no mcg/kg/min, no MAP target, no relative arithmetic, no other vasopressor, and the gate's own ``certified``
# condition is untouched, so an ordinary development run still opens nothing while the record says CANDIDATE.
GRANT_ID_V5 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V5"
GRANT_VERSION_V5 = 5
CORE_VERSION_V5 = "PHASE2_AMENDMENT_5"
CORE_DIGEST_V5 = "224d621d8a42adb11390b3bf0fecd8fd36dc1ad94f41d0142582dfd965f288e7"
EARLIER_GRANT_ID_V5 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V7"
_BODY_V5 = {**_BODY, "grant_id": GRANT_ID_V5, "grant_version": GRANT_VERSION_V5,
            "core_lineage": {"version_id": CORE_VERSION_V5, "digest": CORE_DIGEST_V5},
            "extends": {"grant_id": EARLIER_GRANT_ID_V5, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
            "lineage_rebind": {"of": GRANT_ID_V4, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION_V4, "digest": CORE_DIGEST_V4},
                               "to_core": {"version_id": CORE_VERSION_V5, "digest": CORE_DIGEST_V5},
                               "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                               "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                               "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                               "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V4,
                               "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A5-12"},
            "issued_on": "2026-12-21"}
GRANT_FINGERPRINT_V5 = "e9a2dde27acf738613fe62b14360472b6699cc462312971efa255fa52a8689e3"

# -- version 6: the SAME pure lineage rebind, onto the REPAIRED fifth-amendment candidate (FD-A5-14) -------------
# Version 5 bound the fifth amendment while that candidate's own sources were still settling. Repairing the stage --
# it hid its three profile FIELDS but not the three ENTRIES those fields have in the parameter registry, so every
# earlier tree's reconstruction leaked them -- changed the digest of the same 150 sources. A grant is never edited, so
# the repaired candidate takes version 6. Versions 2 and 3 of this same grant were issued for exactly this during the
# fourth amendment, each because a hiding hole of the candidate was repaired: the pattern is the rule, not an
# exception. Nothing this grant authorizes moves: no mcg/kg/min, no MAP target, no relative arithmetic, no other
# vasopressor, and the gate's own ``certified`` condition is untouched.
GRANT_ID_V6 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V6"
GRANT_VERSION_V6 = 6
CORE_VERSION_V6 = "PHASE2_AMENDMENT_5"
CORE_DIGEST_V6 = "af804c5ed0557a0a56102af272b9375a725a507c6ef388b20e3da63100465af5"
EARLIER_GRANT_ID_V6 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V8"
_BODY_V6 = {**_BODY, "grant_id": GRANT_ID_V6, "grant_version": GRANT_VERSION_V6,
            "core_lineage": {"version_id": CORE_VERSION_V6, "digest": CORE_DIGEST_V6},
            "extends": {"grant_id": EARLIER_GRANT_ID_V6, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
            "lineage_rebind": {"of": GRANT_ID_V5, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION_V5, "digest": CORE_DIGEST_V5},
                               "to_core": {"version_id": CORE_VERSION_V6, "digest": CORE_DIGEST_V6},
                               "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                               "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                               "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                               "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V5,
                               "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A5-14"},
            "issued_on": "2026-12-21"}
GRANT_FINGERPRINT_V6 = "01b912de452493e8ab2e8163d39e9dad484304cc68cadefe4b50998c8673de6c"

# -- version 7: the SAME pure lineage rebind, onto the candidate whose registry hiding reaches every holder (FD-A5-15) --
# Version 6 bound the candidate whose stage rebound the parameter registry module by module. Measured on 2026-12-21,
# that reaches the aliases INSIDE ``clinical_core`` and nobody else, while the profile's shape is hidden on the class
# and every holder sees it: the same view said two things, and an earlier tree that compares the two failed on it. The
# repair trims every standing registry view in place, which moved the digest of the same 150 sources again. A grant is
# never edited, so the repaired candidate takes version 7. Nothing this grant authorizes moves: no mcg/kg/min, no MAP
# target, no relative arithmetic, no other vasopressor, and the gate's own ``certified`` condition is untouched.
GRANT_ID_V7 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V7"
GRANT_VERSION_V7 = 7
CORE_VERSION_V7 = "PHASE2_AMENDMENT_5"
CORE_DIGEST_V7 = "4cf26c7d41c02f26a1b24296476421028210f1e9104da689a5d82466c19bc6a4"
EARLIER_GRANT_ID_V7 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V9"
_BODY_V7 = {**_BODY, "grant_id": GRANT_ID_V7, "grant_version": GRANT_VERSION_V7,
            "core_lineage": {"version_id": CORE_VERSION_V7, "digest": CORE_DIGEST_V7},
            "extends": {"grant_id": EARLIER_GRANT_ID_V7, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
            "lineage_rebind": {"of": GRANT_ID_V6, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION_V6, "digest": CORE_DIGEST_V6},
                               "to_core": {"version_id": CORE_VERSION_V7, "digest": CORE_DIGEST_V7},
                               "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                               "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                               "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                               "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V6,
                               "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A5-15"},
            "issued_on": "2026-12-21"}
GRANT_FINGERPRINT_V7 = "8b676e2c0a57211f2c4f5a129201480716709e52faff6f761174e2529e7aca51"

# -- version 8: the SAME pure lineage rebind, onto PHASE2_AMENDMENT_6 (FD-A6-01) ---------------------------------
# The common core gained a sixth successor: the structural AV block as a COMMON mechanism, with one profile field
# UNSET by default (``conduction_block_rule``) and a physics module that no module of the package imports. Its
# invariance against the certified PHASE2_AMENDMENT_5 is MEASURED, not asserted -- that tree is rebuilt byte for byte
# from the live one and the two patients of this very family run sixty minutes through both, with the 61 derived rows
# and the 61 states identical on each. A grant is never edited, so the rebind arrives as version 8. Nothing this grant
# authorizes moves: no mcg/kg/min, no MAP target, no relative arithmetic, no other vasopressor, no conduction and no
# rhythm, and the gate's own ``certified`` condition is untouched, so an ordinary development run still opens nothing
# while the record says CANDIDATE.
GRANT_ID_V8 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V8"
GRANT_VERSION_V8 = 8
CORE_VERSION_V8 = "PHASE2_AMENDMENT_6"
CORE_DIGEST_V8 = "ca1481c80956d0c977effa8e225109770692803f80b4d7fd852b74c8eb2f91bd"
EARLIER_GRANT_ID_V8 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V10"
_BODY_V8 = {**_BODY, "grant_id": GRANT_ID_V8, "grant_version": GRANT_VERSION_V8,
            "core_lineage": {"version_id": CORE_VERSION_V8, "digest": CORE_DIGEST_V8},
            "extends": {"grant_id": EARLIER_GRANT_ID_V8, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
            "lineage_rebind": {"of": GRANT_ID_V7, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION_V7, "digest": CORE_DIGEST_V7},
                               "to_core": {"version_id": CORE_VERSION_V8, "digest": CORE_DIGEST_V8},
                               "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                               "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                               "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                               "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V7,
                               "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A6-01"},
            "issued_on": "2026-12-28"}
GRANT_FINGERPRINT_V8 = "b76710cb79b2f687de662cf1ba0ca79a7d565b1f52c082a45b5fcb75608ce9a6"

# PHASE2_AMENDMENT_7 (2026-12-29, faculty mandate of that date, points 2 and 6): the PROVENANCE of an arrival
# consciousness impairment, one profile field UNSET by default. Measured identical on this family's two patients:
# 61 derived rows and 61 states each. This version is a PURE LINEAGE REBIND of version 8 -- the same snapshots, the
# same two cases, the same order contract, the same reader and writer -- and it widens NOTHING. Opening the seventh
# amendment stopped the live pressure authority because the gate requires the ACTIVE core to be a lineage member, so
# the pressure grant, this one and the pair were rebound together. Nothing about consciousness is granted here: the
# stage writes no channel, the field is None, and the gate's own ``certified`` condition is untouched, so an ordinary
# development run still opens nothing while the record says CANDIDATE.
GRANT_ID_V9 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V9"
GRANT_VERSION_V9 = 9
CORE_VERSION_V9 = "PHASE2_AMENDMENT_7"
CORE_DIGEST_V9 = "091a6445728dffd1e24a814acaf56d12a71dddb85e344195284a032d2600c8d7"
EARLIER_GRANT_ID_V9 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V11"
_BODY_V9 = {**_BODY, "grant_id": GRANT_ID_V9, "grant_version": GRANT_VERSION_V9,
            "core_lineage": {"version_id": CORE_VERSION_V9, "digest": CORE_DIGEST_V9},
            "extends": {"grant_id": EARLIER_GRANT_ID_V9, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
            "lineage_rebind": {"of": GRANT_ID_V8, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION_V8, "digest": CORE_DIGEST_V8},
                               "to_core": {"version_id": CORE_VERSION_V9, "digest": CORE_DIGEST_V9},
                               "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                               "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                               "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                               "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V8,
                               "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A7-01"},
            "issued_on": "2026-12-29"}
GRANT_FINGERPRINT_V9 = "41487a38ff002f643e692a0da2f3decc6ab5c0adf717458e494b98e6696f3e6b"

# -- version 10: the SAME pure lineage rebind, onto the REPAIRED PHASE2_AMENDMENT_7 candidate (TD-692) -----------
# Version 9 bound the seventh amendment while that candidate's own sources were still settling. Declaring the cascade
# repair -- the stage now DECLARES the 21 files of the mechanism on top of the 2 of the physics, so every earlier tree
# reconstructs THROUGH it and ``touched`` went from 15 files to none -- moved the digest of the SAME 154 sources, from
# 091a6445… to a6c97f4b…, and this grant kept naming a tree the live one no longer builds. A grant is never edited, so
# the repaired candidate arrives as version 10. This is not a new rule: versions 3, 4, 6 and 7 of this very grant were
# issued for exactly this during the fourth and the fifth amendments. Nothing it authorizes moves: no mcg/kg/min, no
# MAP target, no relative arithmetic, no other vasopressor, no conduction, no rhythm and nothing about consciousness,
# and the gate's own ``certified`` condition is untouched, so an ordinary development run still opens nothing while
# the record says CANDIDATE.
GRANT_ID_V10 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V10"
GRANT_VERSION_V10 = 10
CORE_VERSION_V10 = "PHASE2_AMENDMENT_7"
CORE_DIGEST_V10 = "a6c97f4b63732fe7100645c4cfcca06f345da0853bff51823dc2db912984d07b"
EARLIER_GRANT_ID_V10 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V12"
_BODY_V10 = {**_BODY, "grant_id": GRANT_ID_V10, "grant_version": GRANT_VERSION_V10,
             "core_lineage": {"version_id": CORE_VERSION_V10, "digest": CORE_DIGEST_V10},
             "extends": {"grant_id": EARLIER_GRANT_ID_V10, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
             "lineage_rebind": {"of": GRANT_ID_V9, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION_V9, "digest": CORE_DIGEST_V9},
                                "to_core": {"version_id": CORE_VERSION_V10, "digest": CORE_DIGEST_V10},
                                "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                                "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                                "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                                "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V9,
                                "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A7-12"},
             "issued_on": "2026-12-29"}
GRANT_FINGERPRINT_V10 = "202abe4e30bf7d390c08de9b29f24ecd809a9ec98c93bda732005c0bdf37041b"

# -- version 11: the SAME pure lineage rebind, onto the candidate whose historical LISTING gate was repaired (TD-762)
# Version 10 bound the seventh amendment's candidate as it stood before the repair of the composed historical view's
# LISTING gate: that gate built its source map with ``rglob`` and handed back plain paths, and each stage's
# ``aN_bytes`` read from DISK the module its own table does not declare, so the 21 modules of the mechanism repair
# were read with their LIVE bytes. Repairing it -- both doors answer now by the same decision and through the text the
# view already composes, with every edit DECLARED in the stage's own reversal table -- moved the digest of the SAME
# 154 sources, from a6c97f4b… to a17518ca…, and this grant kept naming a tree the live one no longer builds. A grant
# is never edited, so the repaired candidate arrives as version 11. This is not a new rule: versions 3, 4, 6, 7 and 10
# of this very grant were issued for exactly this. Nothing it authorizes moves: no mcg/kg/min, no MAP target, no
# relative arithmetic, no other vasopressor, no conduction, no rhythm and nothing about consciousness, and the gate's
# own ``certified`` condition is untouched, so an ordinary development run still opens nothing while the record says
# CANDIDATE.
GRANT_ID_V11 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V11"
GRANT_VERSION_V11 = 11
CORE_VERSION_V11 = "PHASE2_AMENDMENT_7"
CORE_DIGEST_V11 = "b941a298bba50b817a307f6ec4eebb98c2778dee30a3523c45aa30a29e882e08"
EARLIER_GRANT_ID_V11 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V13"
_BODY_V11 = {**_BODY, "grant_id": GRANT_ID_V11, "grant_version": GRANT_VERSION_V11,
             "core_lineage": {"version_id": CORE_VERSION_V11, "digest": CORE_DIGEST_V11},
             "extends": {"grant_id": EARLIER_GRANT_ID_V11, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
             "lineage_rebind": {"of": GRANT_ID_V10, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION_V10, "digest": CORE_DIGEST_V10},
                                "to_core": {"version_id": CORE_VERSION_V11, "digest": CORE_DIGEST_V11},
                                "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                                "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                                "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                                "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V10,
                                "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-VIEW-01"},
             "issued_on": "2026-12-30"}
GRANT_FINGERPRINT_V11 = "78b4c05e8772d7c31f9ba8700018194ab8a5c568a54400c1cc39088b8ed2035f"


# -- version 12: the SAME pure lineage rebind, onto PHASE2_AMENDMENT_8 (the faculty mandate of 2026-12-31) ---------
# VERSION 12. WHY. The common core gained an eighth successor -- the oxygen-delivery cascade to lactate, read as
# SEPARATE quantities, with one profile field UNSET by default and NO new state field -- and its digest moved, so
# this grant kept naming a tree the live one no longer builds. A grant is never edited, so the eighth amendment
# arrives as version 12. This is not a new rule: versions 3, 4, 6, 7, 10 and 11 of this very grant were issued for
# exactly this. Nothing it authorizes moves: no mcg/kg/min, no MAP target, no relative arithmetic, no other
# vasopressor, no clearance gating, no arrival severity and nothing about consciousness, and the gate's own
# ``certified`` condition is untouched, so an ordinary development run still opens nothing while the record says
# CANDIDATE.
GRANT_ID_V12 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12"
GRANT_VERSION_V12 = 12
CORE_VERSION_V12 = "PHASE2_AMENDMENT_8"
CORE_DIGEST_V12 = "ddb546186e49dccb7dc151c05d7e74e8cfae4b372fb32d94e7e82ca24ddfaf5b"
EARLIER_GRANT_ID_V12 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V14"
_BODY_V12 = {**_BODY, "grant_id": GRANT_ID_V12, "grant_version": GRANT_VERSION_V12,
             "core_lineage": {"version_id": CORE_VERSION_V12, "digest": CORE_DIGEST_V12},
             "extends": {"grant_id": EARLIER_GRANT_ID_V12, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
             "lineage_rebind": {"of": GRANT_ID_V11, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION_V11, "digest": CORE_DIGEST_V11},
                                "to_core": {"version_id": CORE_VERSION_V12, "digest": CORE_DIGEST_V12},
                                "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                                "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                                "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                                "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V11,
                                "decision_reference": "docs/COLA_DECISIONES_AI_ADVISOR.md FD-A8-01"},
             "issued_on": "2026-12-31"}
GRANT_FINGERPRINT_V12 = "d397ac6ed140ab1c517df4750381f1c310c35c969a5eb947a3c6a3957462988d"

# Pure rebind to the A9 candidate; grants do not certify it.
GRANT_ID_V13 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V13"
GRANT_VERSION_V13 = 13
CORE_VERSION_V13 = "PHASE2_AMENDMENT_9"
CORE_DIGEST_V13 = "49142180abd1d90bf5165261e6ff7c73b43fd55c5a85e2b87349aba8b1e52507"
EARLIER_GRANT_ID_V13 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V15"
_BODY_V13 = {**_BODY, "grant_id": GRANT_ID_V13, "grant_version": GRANT_VERSION_V13,
             "core_lineage": {"version_id": CORE_VERSION_V13, "digest": CORE_DIGEST_V13},
             "extends": {"grant_id": EARLIER_GRANT_ID_V13, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
             "lineage_rebind": {"of": GRANT_ID_V12, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION_V12, "digest": CORE_DIGEST_V12},
                                "to_core": {"version_id": CORE_VERSION_V13, "digest": CORE_DIGEST_V13},
                                "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                                "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                                "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                                "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V12,
                                "decision_reference": "docs/PHASE19_ASSISTED_VENTILATION_CANDIDATE.md; user mandate 2027-01-02"},
             "issued_on": "2027-01-02"}
GRANT_FINGERPRINT_V13 = "089d7b18625a6007061ee43d8afe5bf62436d99ce0470cde94c4e516c94187dd"

GRANT_ID_V14 = "GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V14"
GRANT_VERSION_V14 = 14
CORE_VERSION_V14 = "PHASE2_AMENDMENT_9"
CORE_DIGEST_V14 = "6bf12b26c3ef88536d9191005c70fc6cd07be8c1d2be5d0b0753bd982fc971c7"
EARLIER_GRANT_ID_V14 = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V16"
_BODY_V14 = {**_BODY, "grant_id": GRANT_ID_V14, "grant_version": GRANT_VERSION_V14,
             "core_lineage": {"version_id": CORE_VERSION_V14, "digest": CORE_DIGEST_V14},
             "extends": {"grant_id": EARLIER_GRANT_ID_V14, "pressure_scope_unchanged": True, "mutates_the_earlier_grant": False, "supersedes_the_earlier_grant": False},
             "lineage_rebind": {"of": GRANT_ID_V13, "kind": "PURE_LINEAGE_REBIND", "from_core": {"version_id": CORE_VERSION_V13, "digest": CORE_DIGEST_V13},
                                "to_core": {"version_id": CORE_VERSION_V14, "digest": CORE_DIGEST_V14},
                                "snapshots_unchanged": True, "cases_unchanged": True, "domain_unchanged": True, "window_unchanged": True,
                                "order_contract_unchanged": True, "reader_unchanged": True, "writer_unchanged": True, "policies_unchanged": True,
                                "mutates_the_earlier_version": False, "widens_what_is_granted": False,
                                "the_superseded_version_names_a_core_the_live_tree_no_longer_builds": GRANT_ID_V13,
                                "decision_reference": "docs/PHASE19_ASSISTED_VENTILATION_CANDIDATE.md; user mandate 2027-01-02"},
             "issued_on": "2027-01-02"}
GRANT_FINGERPRINT_V14 = "6ba585c4e7a4ba9dcac071992e85de1cd5e4ae2416581a0ac48fbc4af05a1f62"


GRANT = _freeze({**_BODY, "fingerprint": fingerprint_of(_BODY)})
GRANT_V2 = _freeze({**_BODY_V2, "fingerprint": fingerprint_of(_BODY_V2)})
GRANT_V3 = _freeze({**_BODY_V3, "fingerprint": fingerprint_of(_BODY_V3)})
GRANT_V4 = _freeze({**_BODY_V4, "fingerprint": fingerprint_of(_BODY_V4)})
GRANT_V5 = _freeze({**_BODY_V5, "fingerprint": fingerprint_of(_BODY_V5)})
GRANT_V6 = _freeze({**_BODY_V6, "fingerprint": fingerprint_of(_BODY_V6)})
GRANT_V7 = _freeze({**_BODY_V7, "fingerprint": fingerprint_of(_BODY_V7)})
GRANT_V8 = _freeze({**_BODY_V8, "fingerprint": fingerprint_of(_BODY_V8)})
GRANT_V9 = _freeze({**_BODY_V9, "fingerprint": fingerprint_of(_BODY_V9)})
GRANT_V10 = _freeze({**_BODY_V10, "fingerprint": fingerprint_of(_BODY_V10)})
GRANT_V11 = _freeze({**_BODY_V11, "fingerprint": fingerprint_of(_BODY_V11)})
GRANT_V12 = _freeze({**_BODY_V12, "fingerprint": fingerprint_of(_BODY_V12)})
GRANT_V13 = _freeze({**_BODY_V13, "fingerprint": fingerprint_of(_BODY_V13)})
GRANT_V14 = _freeze({**_BODY_V14, "fingerprint": fingerprint_of(_BODY_V14)})
REGISTERED_NE_GRANTS: tuple = (GRANT, GRANT_V2, GRANT_V3, GRANT_V4, GRANT_V5, GRANT_V6, GRANT_V7, GRANT_V8, GRANT_V9, GRANT_V10, GRANT_V11, GRANT_V12, GRANT_V13, GRANT_V14)

#: What each registered version pins, so a version is judged against ITS OWN declarations and not against the newest ones.
_SPECS: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    GRANT_ID: MappingProxyType({"grant_version": GRANT_VERSION, "core": (CORE_VERSION, CORE_DIGEST), "earlier": EARLIER_GRANT_ID,
                                "fingerprint": GRANT_FINGERPRINT, "rebinds": None}),
    GRANT_ID_V2: MappingProxyType({"grant_version": GRANT_VERSION_V2, "core": (CORE_VERSION_V2, CORE_DIGEST_V2), "earlier": EARLIER_GRANT_ID_V2,
                                   "fingerprint": GRANT_FINGERPRINT_V2, "rebinds": (GRANT_ID, (CORE_VERSION, CORE_DIGEST))}),
    GRANT_ID_V3: MappingProxyType({"grant_version": GRANT_VERSION_V3, "core": (CORE_VERSION_V3, CORE_DIGEST_V3), "earlier": EARLIER_GRANT_ID_V3,
                                   "fingerprint": GRANT_FINGERPRINT_V3, "rebinds": (GRANT_ID_V2, (CORE_VERSION_V2, CORE_DIGEST_V2))}),
    GRANT_ID_V4: MappingProxyType({"grant_version": GRANT_VERSION_V4, "core": (CORE_VERSION_V4, CORE_DIGEST_V4), "earlier": EARLIER_GRANT_ID_V4,
                                   "fingerprint": GRANT_FINGERPRINT_V4, "rebinds": (GRANT_ID_V3, (CORE_VERSION_V3, CORE_DIGEST_V3))}),
    GRANT_ID_V5: MappingProxyType({"grant_version": GRANT_VERSION_V5, "core": (CORE_VERSION_V5, CORE_DIGEST_V5), "earlier": EARLIER_GRANT_ID_V5,
                                   "fingerprint": GRANT_FINGERPRINT_V5, "rebinds": (GRANT_ID_V4, (CORE_VERSION_V4, CORE_DIGEST_V4))}),
    GRANT_ID_V6: MappingProxyType({"grant_version": GRANT_VERSION_V6, "core": (CORE_VERSION_V6, CORE_DIGEST_V6), "earlier": EARLIER_GRANT_ID_V6,
                                   "fingerprint": GRANT_FINGERPRINT_V6, "rebinds": (GRANT_ID_V5, (CORE_VERSION_V5, CORE_DIGEST_V5))}),
    GRANT_ID_V7: MappingProxyType({"grant_version": GRANT_VERSION_V7, "core": (CORE_VERSION_V7, CORE_DIGEST_V7), "earlier": EARLIER_GRANT_ID_V7,
                                   "fingerprint": GRANT_FINGERPRINT_V7, "rebinds": (GRANT_ID_V6, (CORE_VERSION_V6, CORE_DIGEST_V6))}),
    GRANT_ID_V8: MappingProxyType({"grant_version": GRANT_VERSION_V8, "core": (CORE_VERSION_V8, CORE_DIGEST_V8), "earlier": EARLIER_GRANT_ID_V8,
                                   "fingerprint": GRANT_FINGERPRINT_V8, "rebinds": (GRANT_ID_V7, (CORE_VERSION_V7, CORE_DIGEST_V7))}),
    GRANT_ID_V9: MappingProxyType({"grant_version": GRANT_VERSION_V9, "core": (CORE_VERSION_V9, CORE_DIGEST_V9), "earlier": EARLIER_GRANT_ID_V9,
                                   "fingerprint": GRANT_FINGERPRINT_V9, "rebinds": (GRANT_ID_V8, (CORE_VERSION_V8, CORE_DIGEST_V8))}),
    GRANT_ID_V10: MappingProxyType({"grant_version": GRANT_VERSION_V10, "core": (CORE_VERSION_V10, CORE_DIGEST_V10), "earlier": EARLIER_GRANT_ID_V10,
                                    "fingerprint": GRANT_FINGERPRINT_V10, "rebinds": (GRANT_ID_V9, (CORE_VERSION_V9, CORE_DIGEST_V9))}),
    GRANT_ID_V11: MappingProxyType({"grant_version": GRANT_VERSION_V11, "core": (CORE_VERSION_V11, CORE_DIGEST_V11), "earlier": EARLIER_GRANT_ID_V11,
                                    "fingerprint": GRANT_FINGERPRINT_V11, "rebinds": (GRANT_ID_V10, (CORE_VERSION_V10, CORE_DIGEST_V10))}),
    GRANT_ID_V12: MappingProxyType({"grant_version": GRANT_VERSION_V12, "core": (CORE_VERSION_V12, CORE_DIGEST_V12), "earlier": EARLIER_GRANT_ID_V12,
                                    "fingerprint": GRANT_FINGERPRINT_V12, "rebinds": (GRANT_ID_V11, (CORE_VERSION_V11, CORE_DIGEST_V11))}),
    GRANT_ID_V13: MappingProxyType({"grant_version": GRANT_VERSION_V13, "core": (CORE_VERSION_V13, CORE_DIGEST_V13), "earlier": EARLIER_GRANT_ID_V13,
                                    "fingerprint": GRANT_FINGERPRINT_V13, "rebinds": (GRANT_ID_V12, (CORE_VERSION_V12, CORE_DIGEST_V12))}),
    GRANT_ID_V14: MappingProxyType({"grant_version": GRANT_VERSION_V14, "core": (CORE_VERSION_V14, CORE_DIGEST_V14), "earlier": EARLIER_GRANT_ID_V14,
                                    "fingerprint": GRANT_FINGERPRINT_V14, "rebinds": (GRANT_ID_V13, (CORE_VERSION_V13, CORE_DIGEST_V13))}),
})

#: A registered version is not thereby a version that may OPEN something: version 1 is superseded and answers only a declared historical reconstruction.
SUPERSEDED: Mapping[str, Mapping[str, str]] = MappingProxyType({
    GRANT_ID: MappingProxyType({"by": GRANT_ID_V2, "why": "PURE_LINEAGE_REBIND_TO_PHASE2_AMENDMENT_4"}),
    GRANT_ID_V2: MappingProxyType({"by": GRANT_ID_V3, "why": "PURE_LINEAGE_REBIND_TO_THE_REPAIRED_PHASE2_AMENDMENT_4_CANDIDATE"}),
    GRANT_ID_V3: MappingProxyType({"by": GRANT_ID_V4, "why": "PURE_LINEAGE_REBIND_TO_THE_SECOND_REPAIR_OF_THE_PHASE2_AMENDMENT_4_CANDIDATE"}),
    GRANT_ID_V4: MappingProxyType({"by": GRANT_ID_V5, "why": "PURE_LINEAGE_REBIND_TO_PHASE2_AMENDMENT_5"}),
    GRANT_ID_V5: MappingProxyType({"by": GRANT_ID_V6, "why": "PURE_LINEAGE_REBIND_TO_THE_REPAIRED_PHASE2_AMENDMENT_5_CANDIDATE"}),
    GRANT_ID_V6: MappingProxyType({"by": GRANT_ID_V7, "why": "PURE_LINEAGE_REBIND_TO_THE_CANDIDATE_WHOSE_REGISTRY_HIDING_REACHES_EVERY_HOLDER"}),
    GRANT_ID_V7: MappingProxyType({"by": GRANT_ID_V8, "why": "PURE_LINEAGE_REBIND_TO_PHASE2_AMENDMENT_6"}),
    GRANT_ID_V8: MappingProxyType({"by": GRANT_ID_V9, "why": "PURE_LINEAGE_REBIND_TO_PHASE2_AMENDMENT_7"}),
    GRANT_ID_V9: MappingProxyType({"by": GRANT_ID_V10, "why": "PURE_LINEAGE_REBIND_TO_THE_REPAIRED_PHASE2_AMENDMENT_7_CANDIDATE"}),
    GRANT_ID_V10: MappingProxyType({"by": GRANT_ID_V11, "why": "PURE_LINEAGE_REBIND_TO_THE_CANDIDATE_WHOSE_HISTORICAL_LISTING_GATE_WAS_REPAIRED"}),
    GRANT_ID_V11: MappingProxyType({"by": GRANT_ID_V12, "why": "PURE_LINEAGE_REBIND_TO_PHASE2_AMENDMENT_8"}),
    GRANT_ID_V12: MappingProxyType({"by": GRANT_ID_V13, "why": "PURE_LINEAGE_REBIND_TO_PHASE2_AMENDMENT_9"}),
    GRANT_ID_V13: MappingProxyType({"by": GRANT_ID_V14, "why": "PURE_LINEAGE_REBIND_TO_A9_HISTORICAL_VIEW_REPAIR"}),
})
#: The one version an ordinary development run may open.
LIVE_GRANT_ID = GRANT_ID_V14


def live_grant() -> Mapping[str, Any]:
    """The registered version an ordinary run opens. Read from this module, never from the environment or the caller."""
    found = registered_grant(LIVE_GRANT_ID)
    if found is None:
        raise RuntimeError(f"the live norepinephrine grant {LIVE_GRANT_ID} is not registered")
    return found


def is_superseded(grant_id: Any) -> bool:
    return grant_id in SUPERSEDED


def registered_grant(grant_id: Any, fingerprint: Any = None) -> Mapping[str, Any] | None:
    """The registered grant of this id (and, when given, this fingerprint), else None."""
    for grant in REGISTERED_NE_GRANTS:
        if grant.get("grant_id") == grant_id and (fingerprint is None or grant.get("fingerprint") == fingerprint):
            return grant
    return None


def lineage_of(grant: Any) -> dict:
    core = dict(dict(grant or {}).get("core_lineage") or {})
    return {"version_id": core.get("version_id"), "digest": core.get("digest")}


def _claims(value: Any) -> list:
    found: list = []
    if isinstance(value, Mapping):
        for item in list(value.keys()) + list(value.values()):
            found += _claims(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            found += _claims(item)
    elif isinstance(value, str) and value in FORBIDDEN_CLAIMS:
        found.append(value)
    return found


def grant_problems(grant: Any, *, case_id: str | None = None, environment: str | None = None, snapshot_id: str | None = None, tone_snapshot_id: str | None = None, family: str | None = None,
                   lineage: Mapping | None = None) -> list:
    """Every reason this grant does NOT authorize the run it is asked about (an empty list: it does). A dimension that is not passed is not judged here (``permits`` names every one)."""
    problems: list = []
    try:
        grant = _plain(grant)
        if not isinstance(grant, dict) or not grant.get("grant_id"):
            return [NOT_A_GRANT]
        if registered_grant(grant.get("grant_id"), grant.get("fingerprint")) is None:
            problems.append(UNKNOWN_GRANT)
        if grant.get("kind") != GRANT_KIND:
            problems.append(WRONG_KIND)
        if grant.get("status") != STATUS_ACTIVE or grant.get("purpose") != PURPOSE:
            problems.append(NOT_ACTIVE)
        if grant.get("authority_mode") != AUTHORITY_MODE:
            problems.append(WRONG_MODE)
        if tuple(grant.get("domain") or ()) != DOMAIN:
            problems.append(DOMAIN_NOT_PRESSURE)
        if tuple(grant.get("excluded_domains") or ()) != EXCLUDED_DOMAINS or set(grant.get("domain") or ()) & set(grant.get("excluded_domains") or ()):
            problems.append(EXCLUSION_WRONG)
        pressure = dict(grant.get("pressure_snapshot") or {})
        if (pressure.get("id"), pressure.get("value_digest"), pressure.get("configuration_digest")) != (PRESSURE_SNAPSHOT_ID, PRESSURE_VALUE_DIGEST, PRESSURE_CONFIGURATION_DIGEST) or (
                snapshot_id is not None and snapshot_id != pressure.get("id")):
            problems.append(PRESSURE_SNAPSHOT_MISMATCH)
        tone = dict(grant.get("tone_snapshot") or {})
        if (tone.get("id"), tone.get("configuration_digest"), tone.get("values_digest"), tone.get("record_digest"), tone.get("record_file_sha256"), tone.get("ratification_digest"),
                tone.get("human_record_digest"), tone.get("profile_field"), tone.get("selector_flag")) != (
                TONE_SNAPSHOT_ID, TONE_CONFIGURATION_DIGEST, TONE_VALUES_DIGEST, TONE_RECORD_DIGEST, TONE_RECORD_FILE_SHA256, TONE_RATIFICATION_DIGEST, TONE_HUMAN_RECORD_DIGEST, PROFILE_FIELD,
                TONE_SNAPSHOT_FLAG) or tone.get("witness") != "CENTER_REFERENCE" or tone.get("copied_not_recomputed") is not True or (
                tone_snapshot_id is not None and tone_snapshot_id != tone.get("id")):
            problems.append(TONE_SNAPSHOT_MISMATCH)
        spec = _SPECS.get(grant.get("grant_id")) or _SPECS[GRANT_ID]   # una versión desconocida se juzga contra la primera: sigue recibiendo todos los demás rechazos por su nombre
        core = dict(grant.get("core_lineage") or {})
        if (core.get("version_id"), core.get("digest")) != tuple(spec["core"]) or (
                lineage is not None and (str(lineage.get("version_id")) != core.get("version_id") or str(lineage.get("digest")) != core.get("digest"))):
            problems.append(CORE_MISMATCH)
        if tuple(grant.get("cases") or ()) != CASES or (case_id is not None and case_id not in tuple(grant.get("cases") or ())):
            problems.append(CASE_NOT_NAMED)
        if grant.get("family") != FAMILY or (family is not None and family != FAMILY):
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
        if (policy.get("silent_fallback_to_the_legacy_engine") is not False or policy.get("after_the_first_commit") != "INVALID_FOR_CONTINUATION" or policy.get("is_patient_death") is not False
                or policy.get("a_norepinephrine_order_the_contract_does_not_read") != "PERMANENT_FAIL_CLOSED" or policy.get("recovery_of_a_malformed_order") is not False
                or policy.get("silent_fallback_to_the_earlier_grant_the_shadow_mapping_or_a_witness_name") is not False):
            problems.append(FAILURE_POLICY_WRONG)
        overlay = dict(grant.get("consciousness_overlay") or {})
        if (overlay.get("snapshot_id") != OVERLAY_SNAPSHOT_ID or overlay.get("label") != OVERLAY_LABEL or overlay.get("authority") is not False or overlay.get("resident_visible") is not False
                or overlay.get("writes_mental_status") is not False or overlay.get("used_as_pressure_calibration") is not False
                or overlay.get("carries_the_same_tone_configuration_as_the_pressure") is not True or overlay.get("under_tone") != "CONSCIOUSNESS_UNDER_TONE_UNRESOLVED"):
            problems.append(OVERLAY_WRONG)
        contract = dict(grant.get("order_contract") or {})
        reader = dict(contract.get("reader_successor") or {})
        if (contract.get("drug") != "norepinephrine" or tuple(contract.get("engine_operations") or ()) != ENGINE_OPERATIONS or tuple(contract.get("supported_semantics") or ()) != SUPPORTED_SEMANTICS
                or contract.get("units") != UNITS or contract.get("a_stop_needs_no_rate") is not True or contract.get("raw_order_remains_the_correct_boundary") is not True
                or contract.get("the_authority_verifies_the_contract_independently_of_the_shadow_mapping") is not True
                or tuple(contract.get("unsupported_and_failed_closed") or ()) != UNSUPPORTED_SEMANTICS):
            problems.append(ORDER_CONTRACT_WRONG)
        if (reader.get("git_blob"), reader.get("sha256"), reader.get("succession_record_digest"), reader.get("checkpoint_digest")) != (
                READER_GIT_BLOB, READER_SHA256, READER_SUCCESSION_RECORD_DIGEST, ORDER_SAFETY_CHECKPOINT_DIGEST):
            problems.append(READER_WRONG)
        writer = dict(grant.get("writer") or {})
        if tuple(writer.get("types") or ()) != WRITER_TYPES or writer.get("version") != WRITER_VERSION or writer.get("constants_changed") is not False or writer.get("no_drug_to_mmhg_equation") is not True:
            problems.append(WRITER_WRONG)
        if not set(NOT_GRANTED) <= set(grant.get("not_granted") or ()):
            problems.append(NOT_GRANTED_INCOMPLETE)
        extends = dict(grant.get("extends") or {})
        if extends.get("mutates_the_earlier_grant") is not False or extends.get("supersedes_the_earlier_grant") is not False or extends.get("grant_id") != spec["earlier"]:
            problems.append(EARLIER_GRANT_MUTATED)
        if grant.get("grant_version") != spec["grant_version"] or isinstance(grant.get("grant_version"), bool):
            problems.append(GRANT_VERSION_WRONG)
        if spec["rebinds"] is not None:
            # Un re-ligado puro de linaje: declara de qué versión viene, de qué miembro a qué miembro, y que no amplía nada.
            supersedes, from_core = spec["rebinds"]
            rebind = dict(grant.get("lineage_rebind") or {})
            if (rebind.get("of") != supersedes or rebind.get("kind") != "PURE_LINEAGE_REBIND"
                    or (dict(rebind.get("from_core") or {}).get("version_id"), dict(rebind.get("from_core") or {}).get("digest")) != tuple(from_core)
                    or (dict(rebind.get("to_core") or {}).get("version_id"), dict(rebind.get("to_core") or {}).get("digest")) != tuple(spec["core"])
                    or rebind.get("widens_what_is_granted") is not False or rebind.get("mutates_the_earlier_version") is not False
                    or not all(rebind.get(name) is True for name in ("snapshots_unchanged", "cases_unchanged", "domain_unchanged", "window_unchanged",
                                                                     "order_contract_unchanged", "reader_unchanged", "writer_unchanged", "policies_unchanged"))):
                problems.append(REBIND_NOT_PURE)
        elif grant.get("lineage_rebind") is not None:
            problems.append(REBIND_NOT_PURE)               # la primera versión no re-liga nada: si lo dijera, no sería la primera versión
        if _claims(grant):
            problems.append(FORBIDDEN_CLAIM)
        if not grant.get("decision_reference"):
            problems.append(NO_DECISION)
        if grant.get("fingerprint") != fingerprint_of(grant):
            problems.append(FINGERPRINT_MISMATCH)
        if grant.get("fingerprint") != spec["fingerprint"]:
            problems.append(FINGERPRINT_NOT_PINNED)
    except Exception as error:
        problems.append(f"{NOT_A_GRANT}: {type(error).__name__}")
    return list(dict.fromkeys(problems))


def permits(*, case_id: str | None, environment: str | None, snapshot_id: str | None, tone_snapshot_id: str | None, family: str | None, domain: Sequence[str],
            lineage: Mapping | None = None) -> tuple:
    """``(ok, reasons)``: does the REGISTERED grant authorize exactly this run? The ONE question the authority gate asks when the environment names the tone snapshot.

    The grant is read from the registry in this module, never from an environment variable, a file, a query parameter or the caller. Every dimension of the run must be named: an omitted one is a refusal,
    never a fail-open answer."""
    if tuple(domain) != DOMAIN:
        return False, [DOMAIN_NOT_PRESSURE]
    for name, value in (("case_id", case_id), ("environment", environment), ("snapshot_id", snapshot_id), ("tone_snapshot_id", tone_snapshot_id), ("family", family), ("lineage", lineage)):
        if value is None or (isinstance(value, str) and not value.strip()):
            return False, [f"{RUN_DIMENSION_NOT_NAMED}: {name}"]
    grant = live_grant()
    if is_superseded(grant.get("grant_id")):
        return False, [SUPERSEDED_FOR_NEW_SESSIONS]        # no puede pasar por construcción, y se comprueba igual: una versión viva superada no abre nada
    found = grant_problems(grant, case_id=case_id, environment=environment, snapshot_id=snapshot_id, tone_snapshot_id=tone_snapshot_id, family=family, lineage=lineage)
    return (not found), found


def summary(grant: Mapping | None = None) -> dict:
    """What an artifact says about the grant it ran under: identity and bindings, never the whole body."""
    grant = live_grant() if grant is None else grant
    return {"grant_id": grant.get("grant_id"), "grant_version": grant.get("grant_version"), "kind": grant.get("kind"), "authority_mode": grant.get("authority_mode"),
            "fingerprint": grant.get("fingerprint"), "domain": list(grant.get("domain") or ()), "excluded_domains": list(grant.get("excluded_domains") or ()), "cases": list(grant.get("cases") or ()),
            "pressure_snapshot_id": dict(grant.get("pressure_snapshot") or {}).get("id"), "pressure_configuration_digest": dict(grant.get("pressure_snapshot") or {}).get("configuration_digest"),
            "tone_snapshot_id": dict(grant.get("tone_snapshot") or {}).get("id"), "tone_configuration_digest": dict(grant.get("tone_snapshot") or {}).get("configuration_digest"),
            "writer_version": dict(grant.get("writer") or {}).get("version"), "core_version": dict(grant.get("core_lineage") or {}).get("version_id"),
            "window_max_minute": dict(grant.get("window") or {}).get("max_minute"), "decision_reference": grant.get("decision_reference"), "extends_grant_id": dict(grant.get("extends") or {}).get("grant_id")}


def _guard_the_grant() -> None:
    """Refuse to import a grant that has drifted: EVERY registered version must match the fingerprint pinned in this file and be a grant ``grant_problems`` accepts."""
    for body, pinned in ((_BODY, GRANT_FINGERPRINT), (_BODY_V2, GRANT_FINGERPRINT_V2)):
        if fingerprint_of(body) != pinned:
            raise RuntimeError(f"a norepinephrine grant body changed (fingerprint {fingerprint_of(body)}): a grant is never edited; issue a new version and pin it")
    if set(SUPERSEDED) != {grant["grant_id"] for grant in REGISTERED_NE_GRANTS} - {LIVE_GRANT_ID}:
        raise RuntimeError("every registered norepinephrine version except the live one must be declared superseded")
    for grant in REGISTERED_NE_GRANTS:
        found = grant_problems(grant)
        if found:
            raise RuntimeError(f"the registered norepinephrine grant {grant.get('grant_id')} is not a valid grant: {found}")


_guard_the_grant()
