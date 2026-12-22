"""Las pruebas de `R2-01` cerrada como dirección de desarrollo, con sus controles.

Cada afirmación del documento se comprueba contra la medición que la produce, y cada compuerta se prueba en las
**dos** direcciones: que rechaza lo que debe rechazar y que deja pasar lo que debe dejar pasar. Una compuerta que
rechazara todo no serviría de nada.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

import faculty_gi_review as fgr
import test_r2_01_opportunity_analysis as r2

ROOT = Path(__file__).resolve().parent

#: La huella de lo medido, fijada. Un cambio de medición la cambia; un cambio de redacción no.
PINNED_FINGERPRINT = "af7a9c47aa1756219a30e72b3414f6021ade133f0cc139131d1431cf5641e15a"


@pytest.fixture(scope="module")
def found():
    return r2.measured()


# -- A · el material y el documento -----------------------------------------------------------------------------
def test_a1_the_measurement_reads_the_sealed_set_through_the_real_faculty_reader(found):
    """El material es el registro sellado, cargado y verificado por el lector docente real."""
    loaded = fgr.load_set()
    assert loaded["ok"] and loaded["digest"] == fgr.PINNED_SET_DIGEST
    assert found["set_id"] == fgr.SET_ID == "GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_2"
    assert found["set_digest"] == loaded["digest"] and found["scenarios"] == len(fgr.SCENARIOS) == 20


def test_a2_a_set_that_does_not_load_stops_the_measurement(monkeypatch):
    """Control: sin material verificado no hay cifra. Falla cerrado, no devuelve una medición degradada."""
    monkeypatch.setattr(fgr, "load_set", lambda *args, **kwargs: {
        "ok": False, "problems": ["the review set cannot be read"], "items": {}, "digest": None})
    with pytest.raises(r2.OpportunityError):
        r2.stored_set()


def test_a3_the_published_document_is_the_one_the_measurement_generates():
    assert (ROOT / r2.DOCUMENT).read_text(encoding="utf-8") == r2.render_all(), \
        "el documento publicado no es el que genera render_all()"


def test_a4_the_document_is_deterministic():
    assert r2.render_all() == r2.render_all(), "el documento no es determinista"


def test_a5_the_fingerprint_is_pinned(found):
    assert r2.measurement_fingerprint(found) == PINNED_FINGERPRINT


def test_a5_control_a_changed_measurement_changes_the_fingerprint(found):
    changed = dict(found)
    changed["by_what_was_acting"] = [dict(row, core_sequence=row["core_sequence"] + 1)
                                     for row in found["by_what_was_acting"]]
    assert r2.measurement_fingerprint(changed) != PINNED_FINGERPRINT


def test_a6_the_document_lives_outside_the_sealed_records():
    assert r2.DOCUMENT.startswith("docs/") and "revision" not in r2.DOCUMENT


# -- B · dónde ocurre la secuencia -------------------------------------------------------------------------------
def test_b1_every_step_of_the_set_is_measured_once_in_both_engines(found):
    rows = found["pairs"]
    assert len(rows) == 140 and len({(row["scenario_id"], row["from_minute"]) for row in rows}) == len(rows)
    assert sum(row["steps"] for row in found["by_what_was_acting"]) == len(rows)


def test_b2_the_sequence_appears_only_where_the_three_treatments_overlap(found):
    """El hallazgo de la sección 1: la secuencia no aparece bajo el vasopresor solo en ninguno de los dos motores."""
    groups = {row["acting"]: row for row in found["by_what_was_acting"]}
    assert groups[(r2.VASOPRESSOR,)]["steps"] == 30
    assert groups[(r2.VASOPRESSOR,)]["core_sequence"] == groups[(r2.VASOPRESSOR,)]["room_sequence"] == 0
    assert groups[()]["core_sequence"] == groups[("fluid",)]["core_sequence"] == 0
    assert groups[("fluid", r2.RED_CELLS)]["core_sequence"] == 0
    overlap = groups[("fluid", r2.RED_CELLS, r2.VASOPRESSOR)]
    assert (overlap["core_sequence"], overlap["room_sequence"]) == (9, 5)


def test_b3_control_a_step_with_nothing_acting_names_no_intervention(found):
    """Control de la columna nueva: un paso sin marcas previas no acredita ninguna intervención."""
    items = r2.stored_set()["items"]
    assert r2.acting_by(items["3B-M-H"], 120) == ()
    assert r2.acting_by(items["3B-M-F"], 120) == (r2.VASOPRESSOR,)
    # Una marca al minuto m ya actuó en el paso que arranca en m, y no antes.
    assert r2.acting_by(items["3B-M-C"], 29) == (r2.VASOPRESSOR,)
    assert r2.acting_by(items["3B-M-C"], 30) == ("fluid", r2.RED_CELLS, r2.VASOPRESSOR)


def test_b4_an_intervention_this_document_cannot_name_in_spanish_fails_closed():
    """Control: una palabra del paquete sin traducción no sale en inglés dentro de una tabla en español."""
    with pytest.raises(r2.OpportunityError):
        r2._words(("endoscopic haemostasis",))
    assert r2._words(()) == "*nada*"
    assert r2._words(("fluid", r2.RED_CELLS)) == "cristaloide + glóbulos"


# -- C · la cota de `TD-291` --------------------------------------------------------------------------------------
def test_c1_the_whole_contradiction_falls_under_transfusion(found):
    scope = found["contradiction"]
    assert scope["contradicting"] == 4
    assert scope["contradicting_with_red_cells_acting"] == 4
    assert scope["contradicting_without_red_cells"] == 0
    assert scope["core_sequence_with_red_cells_acting"] == scope["core_sequence"] == 9
    assert {row["scenario_id"] for row in scope["rows"]} == {"3B-M-C", "3B-F-C"}


def test_c2_control_the_bound_is_falsifiable_by_the_same_measurement(found):
    """Control: si un paso contradictorio no tuviera glóbulos, la cota lo diría. No es una afirmación de prosa."""
    forged = [dict(row, red_cells_acting=False) for row in found["pairs"]]
    scope = r2.contradiction_scope(forged)
    assert scope["contradicting_without_red_cells"] == scope["contradicting"] == 4
    assert scope["contradicting_with_red_cells_acting"] == 0


def test_c3_bounding_is_not_resolving(found):
    """La cota no dice cuál motor acierta, y el documento lo dice con esas palabras."""
    scope = found["contradiction"]
    assert "Acotar no es resolver" in scope["what_it_is_not"]
    condition = next(row for row in found["conditions"] if row["id"] == "TD-291")
    assert condition["status"] == "ACOTADA_POR_MEDICIÓN_NO_RESUELTA"


# -- D · la evidencia limpia ---------------------------------------------------------------------------------------
def test_d1_the_vasopressor_alone_moves_the_pressure_and_nothing_else_in_the_room(found):
    """El hallazgo central: la presión gana y el relleno, la frecuencia cardíaca y la respiratoria no se mueven."""
    for arm in found["arms"]:
        assert len(arm["minutes"]) == 8
        assert arm["room_accompanies_at"] == [], "la sala movió algo más que la presión"
        assert min(arm["pressure_gain_span"]) >= 10.0
        assert all(entry["room"]["pressure_gain"] > 0 for entry in arm["readings"])


def test_d2_the_core_moves_what_the_room_leaves_still(found):
    """Y el otro lado del mismo hallazgo: el núcleo empeora el relleno y baja la frecuencia en los mismos minutos."""
    for arm in found["arms"]:
        assert min(arm["core_perfusion_gain_span"]) > 0, "el núcleo no empeoró el relleno"
        assert max(arm["core_rate_gain_span"]) < 0, "el núcleo no bajó la frecuencia cardíaca"


def test_d3_the_consciousness_separates_late_and_in_one_case_only(found):
    """Lo que la medición a 60 minutos ya publicada no podía ver, dicho sin contradecirla."""
    arms = {arm["case_id"]: arm for arm in found["arms"]}
    assert arms["gi_bleed_57m"]["room_consciousness_differs_at"] == [75, 90, 105, 120]
    assert arms["gi_bleed_72f"]["room_consciousness_differs_at"] == []
    # La medición publicada llega al minuto 60: hasta ahí las dos lecturas coinciden, y no hay contradicción.
    early = [entry for entry in arms["gi_bleed_57m"]["readings"] if entry["minute"] <= 60]
    assert all(entry["room"]["consciousness"][0] == entry["room"]["consciousness"][1] for entry in early)


def test_d4_the_arms_are_the_ones_they_say_they_are(monkeypatch, found):
    """Control: si la trayectoria del vasopresor solo tuviera otra intervención, la medición se detendría."""
    items = dict(r2.stored_set()["items"])
    forged = dict(items["3B-M-F"])
    forged["markers"] = list(forged["markers"]) + [{"minute": 30, "label": "red cells"}]
    items["3B-M-F"] = forged
    with pytest.raises(r2.OpportunityError):
        r2.vasopressor_against_waiting(items)


def test_d5_what_the_resident_reads_without_comparing_with_anything(found):
    for row in found["within"]:
        assert row["pressure_gain"] > 0
        assert row["heart_rate"][1] >= row["heart_rate"][0], "la frecuencia cardíaca mejoró con el vasopresor"
        assert row["respiratory_rate"][1] >= row["respiratory_rate"][0]
        assert row["perfusion_at_arrival_is_stored"] is False


# -- E · la oportunidad declarada ------------------------------------------------------------------------------------
def test_e1_the_behaviours_are_the_catalogues_and_each_one_carries_its_evidence(found):
    from objectives import OBJECTIVES
    assert found["behaviours"] == tuple(OBJECTIVES["R2-01"]["observable_behaviors"])
    assert len(r2.EVIDENCE_OF_EACH_BEHAVIOUR) == len(found["behaviours"]) == 3
    assert all(entry["evidence"] and entry["outside"] for entry in r2.EVIDENCE_OF_EACH_BEHAVIOUR)


def test_e2_the_candidate_declaration_is_missing_exactly_the_faculty_signature(found):
    check = found["declaration_check"]
    assert check["problems_count"] == 1 and check["only_missing_the_faculty_signature"] is True
    assert "who reviewed it" in check["problems"][0]
    assert "reviewed" not in found["declaration"], "el candidato no firma nada"


def test_e3_control_with_the_signature_the_same_block_verifies(found):
    """Control en la otra dirección: lo único que le falta es el campo que una persona docente llena."""
    from objectives import OBJECTIVES
    import observation_opportunities as oo
    signed = {"R2-01": {**found["declaration"],
                        "reviewed": {"by": "<faculty>", "on": "2026-12-22", "source": "faculty_decision"}}}
    assert oo.verify_block("gi_bleed_57m", signed, OBJECTIVES) == []


def test_e4_the_declaration_is_not_written_into_the_bank():
    """No se declara nada en el banco: el candidato no llega a ningún encuentro."""
    from case_assessment_bank import CANDIDATES, CASES
    declared = [case_id for case_id, body in {**CANDIDATES, **CASES}.items()
                if "R2-01" in dict(body.get("objectives") or {})]
    assert declared == [], f"R2-01 quedó declarado en el banco: {declared}"


def test_e5_the_bank_is_still_well_formed():
    import observation_opportunities as oo
    assert oo.verify_bank() == []


# -- F · lo que esta línea no hizo -------------------------------------------------------------------------------------
def test_f1_no_authority_was_opened():
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_f2_the_sealed_records_and_the_frozen_sources_were_not_touched():
    """El digesto del conjunto sellado y el índice de registros históricos siguen en su sitio."""
    import historical_records as hr
    assert hr.index_problems(ROOT) == []
    index = hr.load_index(ROOT)
    entry = index["records"][fgr.SET_PATH.name]
    assert entry["file_sha256"] == hr.file_sha256(fgr.SET_PATH) and entry["record_id"] == fgr.SET_ID


def test_f3_this_line_writes_no_record_and_calls_no_model():
    """Ni almacén de revisión ni modelo: la medición es de lectura."""
    source = Path(r2.__file__).read_text(encoding="utf-8")
    for forbidden in ("write_summary", "openai", "OpenAI", "anthropic", "ai_interpreter"):
        assert forbidden not in source, f"el módulo de la medición nombra {forbidden!r}"
    assert json.dumps(r2.candidate_declaration(), ensure_ascii=False)
