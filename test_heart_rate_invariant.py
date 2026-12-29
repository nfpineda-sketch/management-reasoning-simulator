"""FD-P10-04: el invariante de coherencia de la frecuencia cardíaca (`TD-673`), medido sobre pacientes reales.

QUÉ DEFIENDE ESTA PÁGINA

1. **El invariante existe y muerde.** Cada clase de incoherencia se ejercita **de una en una** con su control
   positivo: una frecuencia que se mueve sin que su impulso se mueva, una que se mueve en sentido contrario, y un
   incremento que supera la reserva. Un invariante que no se puede hacer fallar no protege nada.
2. **Es dimensionalmente coherente**, que es lo que `C-D8` enseñó al revés: cada comparación declara sus dos lados
   con su unidad, y los dos lados comparten unidad. `C-D8` existe porque `delivery_rel` se comparaba con una demanda
   en otra referencia.
3. **No impone una presentación clínica.** Ninguna de las dos lee un umbral de presión, de frecuencia ni de
   saturación, comprobado por AST sobre la fuente.
4. **Sobre las trayectorias reales no hay violaciones**: los dos casos de la hemorragia digestiva por los nueve
   caminos, con la reserva y la frecuencia intrínseca **leídas del propio núcleo**, nunca inventadas.
5. **Y no concede nada**: la frecuencia cardíaca sigue sin concesión, sin adaptador y sin autoridad.
"""
import ast
from pathlib import Path

import pytest

import development_trajectory as dt
import domain_coherence as dc

ROOT = Path(__file__).resolve().parent
CASES = ("gi_bleed_57m", "gi_bleed_72f")


def _declared_decomposition(played):
    """La frecuencia intrínseca y la reserva, **leídas del núcleo**: `heart_rate_decomposition` y `reserve_bpm`."""
    import clinical_core.chronotropic_reserve as chrono
    import clinical_core.derived as derived
    import test_next_family_analysis as nfa
    captured = played["run"].enc.shadow.runner.replay_input()
    _trajectory, anchors, profile = nfa._replay()(captured.to_dict()["scenario"])
    split = derived.heart_rate_decomposition(anchors, profile)
    return {**split, "chronotropic_reserve_bpm": chrono.reserve_bpm(
        split["intrinsic_sinus_rate"], profile.sinus_rate_ceiling_bpm,
        getattr(anchors, "chronotropic_reserve_bpm", None))}


@pytest.fixture(scope="module")
def pictures():
    import test_next_family_analysis as nfa
    out = {}
    for case in CASES:
        for path_id in sorted(nfa.PATHS):
            picture = nfa.whole_picture(case, path_id)
            out[(case, path_id)] = dict(picture,
                                        heart_rate_decomposition=_declared_decomposition(
                                            nfa.run_path(case, path_id)))
    return out


def _synthetic(rows):
    return {"minutes": [{"minute": index, "observables": dict(observables),
                         "state": {"aux": {"sympathetic_drive": drive}}}
                        for index, (observables, drive) in enumerate(rows)]}


# == A · las comparaciones declaradas, con su unidad ===============================================================
def test_a1_every_comparison_has_both_sides_in_the_same_declared_unit():
    assert dc.comparison_problems() == []
    assert len(dc.COMPARISONS) == 3
    for item in dc.COMPARISONS:
        row = dict(item)
        assert row["left_unit"] == row["right_unit"] and row["left_unit"] in dc.UNITS
        assert row["why"] and row["left"] and row["right"]


def test_a2_the_declared_comparison_check_would_have_caught_the_defect_that_c_d8_names():
    """El control positivo del propio comprobador: una comparación con dos unidades **se detecta**."""
    from types import MappingProxyType
    broken = dc.COMPARISONS + (MappingProxyType({
        "id": "the_c_d8_defect", "left": "delivery_rel", "left_unit": "bpm",
        "right": "oxygen_demand", "right_unit": "sympathetic_drive", "why": "control positivo"}),)
    original = dc.COMPARISONS
    try:
        dc.COMPARISONS = broken
        assert any("the_c_d8_defect" in problem for problem in dc.comparison_problems())
    finally:
        dc.COMPARISONS = original
    assert dc.comparison_problems() == []


def test_a3_the_two_checks_reuse_the_stage_3b_classes_and_do_not_redefine_them():
    assert (dc.VIOLATION, dc.LIMITATION, dc.COMMON) == (dt.VIOLATION, dt.LIMITATION, dt.COMMON)
    assert len(dc.ADDED_CHECKS) == 2 and all(check.mechanism == dt.COMMON for check in dc.ADDED_CHECKS)
    assert len(dt.CHECKS) == 11, "los once publicados no se tocan"
    assert not set(dc.ADDED_CHECK_NAMES) & set(dt.CHECK_NAMES)


# == B · el invariante muerde: cada incoherencia de una en una, con su control positivo ============================
def test_b1_the_positive_control_a_rate_that_follows_its_drive_passes():
    found = dc.check_heart_rate_moves_only_with_its_own_drive(_synthetic([
        ({"hr": 110.0, "rhythm": "sinus"}, 0.10),
        ({"hr": 118.0, "rhythm": "sinus"}, 0.18),
        ({"hr": 118.0, "rhythm": "sinus"}, 0.18),
        ({"hr": 112.0, "rhythm": "sinus"}, 0.12)]))
    assert found == []


def test_b2_a_rate_that_moves_while_its_drive_does_not_is_a_violation():
    found = dc.check_heart_rate_moves_only_with_its_own_drive(_synthetic([
        ({"hr": 110.0, "rhythm": "sinus"}, 0.10),
        ({"hr": 121.0, "rhythm": "sinus"}, 0.10)]))
    assert len(found) == 1 and found[0].kind == dc.VIOLATION
    assert "while the sympathetic drive did not" in found[0].detail and found[0].minute == 1


def test_b3_a_rate_and_a_drive_that_move_in_opposite_directions_is_a_violation():
    found = dc.check_heart_rate_moves_only_with_its_own_drive(_synthetic([
        ({"hr": 110.0, "rhythm": "sinus"}, 0.10),
        ({"hr": 104.0, "rhythm": "sinus"}, 0.20)]))
    assert len(found) == 1 and found[0].kind == dc.VIOLATION
    assert "opposite directions" in found[0].detail


def test_b4_a_drive_that_moves_while_the_rate_saturates_is_legitimate_and_is_not_a_violation():
    """La reserva cronotrópica saturando el incremento **no** es una incoherencia: lo mide el otro invariante."""
    found = dc.check_heart_rate_moves_only_with_its_own_drive(_synthetic([
        ({"hr": 175.0, "rhythm": "sinus"}, 0.40),
        ({"hr": 175.0, "rhythm": "sinus"}, 0.90)]))
    assert found == []


def test_b5_a_non_sinus_rhythm_is_declared_and_never_counted_as_a_violation():
    found = dc.check_heart_rate_moves_only_with_its_own_drive(_synthetic([
        ({"hr": 40.0, "rhythm": "complete heart block"}, 0.10),
        ({"hr": 52.0, "rhythm": "complete heart block"}, 0.10)]))
    assert len(found) == 1 and found[0].kind == dc.LIMITATION
    assert dc.RHYTHM_NOT_SINUS in found[0].detail


def test_b6_an_increment_above_the_declared_reserve_is_a_violation_and_below_it_is_not():
    rows = _synthetic([({"hr": 170.0, "rhythm": "sinus"}, 0.4)])
    inside = dict(rows, heart_rate_decomposition={"intrinsic_sinus_rate": 124.0,
                                                  "chronotropic_reserve_bpm": 51.0})
    assert dc.check_heart_rate_increment_stays_within_the_chronotropic_reserve(inside) == []
    outside = dict(rows, heart_rate_decomposition={"intrinsic_sinus_rate": 124.0,
                                                   "chronotropic_reserve_bpm": 40.0})
    found = dc.check_heart_rate_increment_stays_within_the_chronotropic_reserve(outside)
    assert len(found) == 1 and found[0].kind == dc.VIOLATION and "40.000 bpm" in found[0].detail


@pytest.mark.parametrize("declared,missing", [
    ({"chronotropic_reserve_bpm": 51.0}, dc.INTRINSIC_NOT_DECLARED),
    ({"intrinsic_sinus_rate": 124.0}, dc.RESERVE_NOT_DECLARED),
    ({}, dc.INTRINSIC_NOT_DECLARED),
])
def test_b7_an_input_the_check_could_not_read_is_declared_and_never_passes_in_silence(declared, missing):
    rows = _synthetic([({"hr": 170.0, "rhythm": "sinus"}, 0.4)])
    found = dc.check_heart_rate_increment_stays_within_the_chronotropic_reserve(
        dict(rows, heart_rate_decomposition=declared))
    assert found and any(missing in item.detail for item in found)
    assert all(item.kind == dc.LIMITATION for item in found)
    # El control positivo: con las dos declaradas, el invariante sí se pronuncia.
    assert dc.check_heart_rate_increment_stays_within_the_chronotropic_reserve(
        dict(rows, heart_rate_decomposition={"intrinsic_sinus_rate": 124.0,
                                             "chronotropic_reserve_bpm": 51.0})) == []


# == C · no impone una presentación clínica ========================================================================
def test_c1_no_check_of_this_layer_reads_a_clinical_threshold():
    source = (ROOT / "domain_coherence" / "__init__.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    for name in dc.ADDED_CHECK_NAMES:
        function = next(node for node in ast.walk(tree)
                        if isinstance(node, ast.FunctionDef) and node.name == f"check_{name}")
        body = ast.dump(function)
        for forbidden in ("sbp", "spo2", "map", "lactate", '"crt"'):
            assert forbidden not in body, (name, forbidden)
        # Los únicos números que aparecen son 0 (el signo) y la tolerancia de coma flotante.
        constants = {node.value for node in ast.walk(function)
                     if isinstance(node, ast.Constant) and isinstance(node.value, (int, float))
                     and not isinstance(node.value, bool)}
        assert constants <= {0, 1, 3, 6}, (name, constants)


def test_c2_a_compensated_patient_and_a_hypotensive_one_both_pass():
    """Los dos extremos que la etapa 3B declara: una frecuencia normal con mala perfusión y al revés."""
    for rate, drive in ((78.0, 0.0), (148.0, 0.9)):
        assert dc.check_heart_rate_moves_only_with_its_own_drive(_synthetic([
            ({"hr": rate, "rhythm": "sinus", "sbp": 88}, drive),
            ({"hr": rate, "rhythm": "sinus", "sbp": 150}, drive)])) == []


# == D · sobre los pacientes reales ================================================================================
def test_d1_the_two_gi_patients_through_the_nine_paths_have_no_violation(pictures):
    assert len(pictures) == 18
    violations, limitations, inherited = [], [], []
    for key, picture in pictures.items():
        found = dc.coherence(picture)
        violations.extend((key, row) for row in found["added_findings"] if row["kind"] == dc.VIOLATION)
        limitations.extend((key, row) for row in found["added_findings"] if row["kind"] == dc.LIMITATION)
        inherited.extend((key, row) for row in found["inherited"]["findings"]
                         if row["kind"] == dc.VIOLATION)
        assert found["added_checks_that_could_not_run"] == [], key
    assert violations == [], violations
    assert limitations == [], [row for _key, row in limitations][:3]
    # Lo HEREDADO de este conjunto de caminos **no** es de esta etapa y se declara en vez de asumirse en cero: la
    # afirmación publicada de 0 violaciones es del conjunto sellado de la etapa 3B, con sus diez caminos, no de los
    # nueve que este arnés reutiliza. Lo único que esta prueba defiende es que la capa nueva no añade ninguna.
    assert sorted({row["check"] for _key, row in inherited}) == ["one_source_for_each_variable"], \
        sorted({row["check"] for _key, row in inherited})
    assert len(inherited) == 18 and all(row["detail"].startswith("sbp:") for _key, row in inherited), \
        inherited[:1]


def test_d2_the_reserve_and_the_intrinsic_rate_are_read_from_the_core_and_not_invented(pictures):
    source = (ROOT / "domain_coherence" / "__init__.py").read_text(encoding="utf-8")
    assert "sinus_rate_ceiling_bpm" not in source and "reserve_bpm(" not in source
    for key, picture in pictures.items():
        split = dict(picture["heart_rate_decomposition"])
        assert split["chronotropic_reserve_bpm"] > 0.0, key
        assert split["intrinsic_sinus_rate"] > 0.0, key
        observed = max(float(row["observables"]["hr"]) for row in picture["minutes"]
                       if row["observables"].get("hr") is not None)
        assert observed - split["intrinsic_sinus_rate"] <= split["chronotropic_reserve_bpm"], key


def test_d3_the_layer_adds_the_two_checks_without_touching_the_eleven(pictures):
    picture = pictures[(CASES[0], "A")]
    found = dc.coherence(picture)
    assert [row["name"] for row in found["added_checks"]] == list(dc.ADDED_CHECK_NAMES)
    assert dict(found["inherited"]) == dict(dt.coherence(picture))
    assert found["layer_version"] == "P10-04"
    assert found["added_violations"] == 0 and found["added_limitations"] == 0


# == E · el sobre ==================================================================================================
def test_e1_the_heart_rate_domain_has_no_grant_no_adapter_and_no_authority():
    import runtime_authority as ra
    import runtime_shadow as shadow
    assert shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert not ra.admissible_domain(("hr",))[0]
    assert ra.registered_domain(("hr",)) is None
    assert "hr" not in set(ra.AUTHORITY_DOMAINS["pressure"].fields) | set(
        ra.AUTHORITY_DOMAINS["perfusion"].fields)
    assert len(dc.what_this_layer_does_not_do()) == 6


def test_e2_the_coverage_says_what_it_closes_and_what_it_does_not():
    row = dict(dc.COVERAGE)
    assert row["closed_here"] == ("frecuencia cardíaca",)
    assert row["still_without_any_invariant"] == ("respiración y equilibrio ácido-base",)
    assert "TD-671" in row["why_the_second_is_not_closed_here"]


def test_e3_the_census_of_application_root_modules_does_not_move():
    import test_physiology_provenance as provenance
    assert provenance.reader_census()["application_root_modules"] == 370
    assert (ROOT / "domain_coherence" / "__init__.py").is_file()
    assert not (ROOT / "domain_coherence.py").exists()
