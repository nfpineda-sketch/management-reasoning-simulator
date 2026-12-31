"""Las pruebas de la cola de familias, con sus controles.

Lo que más importa aquí es que las **citas** sean citas: una cifra que este documento toma de otro se comprueba
contra la tabla de aquél, en vez de volver a jugar doce familias enteras. Una cita que dejara de cuadrar falla en
voz alta.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

import test_family_priorities_analysis as fp

ROOT = Path(__file__).resolve().parent

#: *[2026-12-31, `TD-1100`]* Se recomputó al registrar el adaptador del trauma: la entrada de esta
#: medición es el registro de adaptadores y el banco, y el registro cambió. La anterior era
#: `4dfbabc018483cabcdfdadc33d054498afc6c3ec73142313817813f184d52d96`.
PINNED_FINGERPRINT = "9fb3dc8a425ede5ddb2249cee0288d224404f66c9e73a7cad33a0a01506832ea"

#: Las familias del banco que NO tienen adaptador de sombra, por su nombre y no por su número.
#:
#: *[2026-12-31, `TD-866`]* Antes aquí se afirmaba `len(without) == 3`, y el literal quedó **desincronizado del
#: árbol**: `bradycardia` se registró el 2026-12-28 por el punto 1 de su mandato —es el primer escritor del canal
#: de potasio del núcleo— y nadie volvió a este arnés, así que la medición daba 2 contra un 3 fijado. Se pinchan
#: los **nombres**, que es estrictamente más fuerte que el conteo: un adaptador nuevo, o una familia nueva del
#: banco, siguen rompiendo la prueba, y además dicen *cuál*.
WITHOUT_AN_ADAPTER = ("renal_colic",)


@pytest.fixture(scope="module")
def found():
    return fp.measured()


# -- A · el documento ---------------------------------------------------------------------------------------------
def test_a1_the_published_document_is_the_one_the_measurement_generates():
    assert (ROOT / fp.DOCUMENT).read_text(encoding="utf-8") == fp.render_all()


def test_a2_the_document_is_deterministic():
    assert fp.render_all() == fp.render_all()


def test_a3_the_fingerprint_is_pinned(found):
    """`TD-549`, 2026-12-28: la huella cambió porque la medición cambió —tres adaptadores registrados y la lectura
    de huecos añadida al documento—, no porque se haya relajado nada. La anterior,
    `4254e4fa…1fbc`, es la de las seis familias con adaptador.

    *[2026-12-31, `TD-866`]* Vuelve a cambiar, y otra vez porque la medición cambió y no porque se afloje nada:
    `bradycardia` quedó registrada el 2026-12-28 y pasa de «sin adaptador» a «con adaptador», con lo que cambian
    su fila, su grupo de exclusión y la huella. La anterior es `41a1879e…04fa`, la de las nueve con adaptador. El
    control de al lado sigue comprobando que una medición distinta da una huella distinta.
    """
    assert fp.measurement_fingerprint(found) == PINNED_FINGERPRINT


def test_a3_control_a_changed_measurement_changes_the_fingerprint(found):
    changed = dict(found, consolidated={**found["consolidated"], "asthma": "no"})
    assert fp.measurement_fingerprint(changed) != PINNED_FINGERPRINT


def test_a4_the_document_lives_outside_the_sealed_records():
    assert fp.DOCUMENT.startswith("docs/") and "revision" not in fp.DOCUMENT


# -- B · las citas son citas -----------------------------------------------------------------------------------------
def test_b1_the_shared_pathways_are_the_published_ones(found):
    import test_next_family_analysis as nf
    for row in found["families"]:
        cited = nf.PUBLISHED_COMMON_PATHWAYS.get(row["family"])
        if cited is None:
            assert row["shared_pathways"] is None and row["shared_pathways_says"] is None
        else:
            assert row["shared_pathways"] == int(cited["pathways"])
            assert row["shared_pathways_says"] == cited["says"]


def test_b2_the_distinguishable_courses_are_the_ones_the_published_table_shows():
    """La cita se comprueba contra la tabla del documento que la publicó, no contra la memoria."""
    published = (ROOT / "docs" / "PHASE3_NEXT_FAMILY_OPPORTUNITY.md").read_text(encoding="utf-8")
    section = published.split("## 3 · La compuerta de la secuencia única")[1].split("## 4")[0]
    rows = dict(re.findall(r"^\| `([a-z_]+)` \| (\d+) \|", section, flags=re.MULTILINE))
    assert rows, "la tabla publicada de cursos distinguibles no se pudo leer"
    assert {family: int(value) for family, value in rows.items()} == fp.PUBLISHED_DISTINGUISHABLE


def test_b3_every_family_of_the_bank_is_in_the_table(found):
    import clinical_cases
    assert {row["family"] for row in found["families"]} == set(clinical_cases.FAMILIES)
    assert len(found["families"]) == 12


def test_b4_control_a_family_this_document_cannot_name_fails_closed(monkeypatch):
    words = dict(fp.FAMILY_WORDS)
    words.pop("asthma")
    monkeypatch.setattr(fp, "FAMILY_WORDS", words)
    with pytest.raises(fp.PriorityError):
        fp.families()


# -- C · la cola y lo que queda fuera ---------------------------------------------------------------------------------
def test_c1_the_three_consolidated_families_are_not_in_the_queue(found):
    queue = {entry["family"] for entry in found["priority"]["queue"]}
    assert queue & set(fp.CONSOLIDATED) == set()
    assert set(fp.CONSOLIDATED) == {"gi_bleed", "opioid", "pulmonary_edema"}


def test_c2_the_queue_is_ordered_by_the_criterion_it_states(found):
    queue = found["priority"]["queue"]
    keys = [(-(entry["shared_pathways"] or 0), -entry["declared_actions"], entry["family"]) for entry in queue]
    assert keys == sorted(keys)


def test_c3_the_tension_between_the_two_measures_is_said_where_it_is_proposed(found):
    tension = found["priority"]["the_tension"]
    assert tension["head_of_the_queue"] == "acs"
    assert tension["the_head_is_refused"] is True
    assert set(tension["refused_by_the_measured_gate"]) == {"acs", "pulmonary_embolism"}


def test_c4_every_family_left_out_has_a_measured_reason(found):
    named = {family for row in found["left"] for family in row["families"]}
    words = {row["words"] for row in found["families"]
             if fp.why_it_is_out(row) not in (None, fp.CONSOLIDATED_HERE)}
    assert named == words
    assert all(row["reason"] and row["why"] and row["families"] for row in found["left"])


def test_c5_the_families_without_an_adapter_are_the_ones_that_have_none(found):
    """`TD-549`, 2026-12-28: tres de las seis que no tenían adaptador ya lo tienen registrado, con la autoridad de
    ejecución apagada. Lo que la prueba garantiza no cambió: el grupo que el documento rotula sin adaptador es
    exactamente el conjunto medido.

    *[2026-12-31, `TD-866`]* El conteo fijado (`3`) se sustituye por los **nombres** de `WITHOUT_AN_ADAPTER`:
    `bradycardia` se registró el 2026-12-28 y el literal se quedó atrás. Pinchar los nombres no afloja la prueba,
    la endurece —una familia que entre o salga del grupo falla, y dice cuál—, y las dos afirmaciones estructurales
    que esta prueba existe para sostener siguen enteras.
    """
    import runtime_shadow_families as rsf
    without = {row["words"] for row in found["families"] if not row["has_an_adapter"]}
    assert {row["family"] for row in found["families"]
            if not row["has_an_adapter"]} == set(WITHOUT_AN_ADAPTER)
    assert {row["family"] for row in found["families"] if row["has_an_adapter"]} == set(rsf.REGISTERED_ADAPTERS)
    group = next(row for row in found["left"] if row["reason"] == fp.NO_ADAPTER)
    assert set(group["families"]) == without


def test_c6_asthma_is_left_out_because_no_shared_pathway_moves(found):
    group = next(row for row in found["left"] if row["reason"] == fp.NO_SHARED_PATHWAY)
    assert group["families"] == ("asma con limitación al flujo aéreo",)
    row = next(item for item in found["families"] if item["family"] == "asthma")
    assert row["shared_pathways"] == 0 and row["has_an_adapter"] is True


# -- D · lo que esta línea no hizo -------------------------------------------------------------------------------------
def test_d1_no_family_was_opened_and_no_authority_was_widened(found):
    import runtime_shadow as rs
    live = {row["family"] for row in found["families"] if row["is_live_in_the_shadow"]}
    assert live == set(rs.LIVE_FAMILIES) == {"gi_bleed", "opioid"}
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_d2_the_measurement_plays_no_encounter_and_calls_no_model():
    source = (ROOT / "test_family_priorities_analysis.py").read_text(encoding="utf-8")
    for forbidden in ("play_trajectory", "pilot_acceptance", "openai", "OpenAI", "anthropic", "ai_interpreter"):
        assert forbidden not in source, f"la medición nombra {forbidden!r}"
