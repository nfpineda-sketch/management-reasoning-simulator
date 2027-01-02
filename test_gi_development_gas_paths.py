"""Repeat the independent GI courses on the actual acid-base-enabled profile."""
import pytest
from test_gi_ordinary_development import gi_ordinary_preview_fixture  # noqa: F401 (explicit preview fixture)

import test_gi_paths_independent_candidate as paths


@pytest.mark.parametrize("case", paths.CASES)
def test_r5_gas_profile(case):
    courses = {path: paths.run_candidate(case, path, strict=True, gas=True)
               for path in paths.historical.PATH_IDS}
    paths.test_ten_independent_physiological_courses(courses)


@pytest.mark.parametrize("case,extra,completed", paths.BOUND_SOURCE_CASES)
def test_r4_gas_profile(case, extra, completed):
    encounter, result = paths.run_bound_source(case, extra, strict=True, gas=True)
    assert result["completed_at"] == completed
    if extra == "blood":
        assert result["refusal"]["reason"] == "GI_CORE_SURFACE_TRANSFUSION_OVERLOAD_UNRESOLVED"
        assert encounter.halted_evidence
    else:
        assert result["refusal"] is None and result["actual_horizon"] == 240
