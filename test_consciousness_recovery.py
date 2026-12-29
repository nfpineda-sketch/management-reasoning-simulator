"""Recuperación y recaída de la consciencia: que las cuatro distinciones se sostengan y que nada descargue.

Punto 2 del mandato del 2026-12-29. Estas pruebas comprueban tres cosas: que los cuatro momentos están separados y no
colapsados, que lo publicado y lo no publicado no se confunden, y que esta capa **no toca la fisiología**.
"""

from __future__ import annotations

import pytest

import phase6_mechanisms.consciousness_recovery as cr
import test_phase6_transition_analysis as tr


# -- A. Los cuatro momentos, separados --------------------------------------------------------------------------

def test_a1_the_four_moments_are_four_and_in_order():
    """Los cuatro que el punto 2 pide distinguir, en el orden en que ocurren."""
    assert cr.moments() == ("CAUSE_CORRECTED", "PHYSIOLOGY_RECOVERED",
                            "OBSERVABLE_FUNCTION_RECOVERED", "STRUCTURAL_INJURY_PERSISTS")
    assert len({name for name, _ in cr.MOMENTS}) == 4, "cuatro distintos, no uno repetido"
    for _, meaning in cr.MOMENTS:
        assert meaning.strip(), "cada momento dice qué es"


def test_a2_the_observable_function_is_not_the_physiology():
    """El tercer momento llega DESPUÉS del segundo, que es lo que impide la lectura automática.

    Si estos dos fueran el mismo, corregir la cantidad equivaldría a que la persona despierte, que es exactamente lo
    que el mandato anterior prohíbe: «No reduzcas la consciencia a una lectura automática de presión arterial,
    saturación o glucemia».
    """
    order = cr.moments()
    assert order.index("OBSERVABLE_FUNCTION_RECOVERED") > order.index("PHYSIOLOGY_RECOVERED")


def test_a3_the_structural_injury_never_discharges():
    """El cuarto momento no es una excepción al descargue: es el que dice que no todo se recupera."""
    assert cr.NEVER_DISCHARGES == "STRUCTURAL"
    assert cr.NEVER_DISCHARGES in cr.the_recommendation()["and_never"]
    assert any("estructural" in item for item in cr.what_this_candidate_does_not_do())


# -- B. La bibliografía: lo publicado y lo que no lo está ----------------------------------------------------------

def test_b1_every_published_statement_names_its_source_and_the_unpublished_one_names_none():
    assert cr.recovery_problems() == []
    for name, row in cr.published_statements().items():
        assert str(row["source"]).startswith("https://"), f"{name} no nombra una fuente verificable"


def test_b2_the_recovery_of_consciousness_itself_is_the_one_nobody_measured():
    """**El hallazgo central.** La constante de la pérdida está publicada; la de la recuperación no, para ninguna causa."""
    assert cr.what_is_not_published() == ("recovery_of_consciousness_itself",)
    assert cr.LITERATURE["loss_after_circulatory_arrest"]["kind"] == cr.PUBLISHED, \
        "la de la PÉRDIDA sí: unos 8 s tras el último latido"
    assert cr.LITERATURE["recovery_of_consciousness_itself"]["source"] is None


def test_b3_each_candidate_says_what_inference_it_would_require():
    """Un candidato que no dijera qué hay que aceptar para usarlo escondería la decisión dentro del número."""
    for name, row in cr.CANDIDATES.items():
        assert row["inference"].strip(), f"{name} no declara su inferencia"
        assert all(key in cr.LITERATURE for key in row["grounded_in"]), name


# -- C. Dimensional y sensibilidad (el método del punto 4) ---------------------------------------------------------

def test_c1_the_dimensional_check_closes_and_says_it_chooses_nothing():
    check = cr.dimensional_check()
    assert check["dimensionally_sound"] is True
    assert check["constant_unit"] == "minutos"
    assert "NO elige" in check["and_therefore"], "cerrar la unidad no elige el valor, y la capa lo dice"


def test_c2_the_three_candidates_differ_by_orders_of_magnitude():
    """La sensibilidad: la elección no es un detalle de calibración, y eso cambia qué decisión es.

    Entre los 8 s del candidato simétrico y los 30-90 min del específico por causa hay casi dos órdenes de magnitud.
    Una diferencia así no se zanja con una tolerancia.
    """
    spread = cr.sensitivity()
    assert set(spread) >= set(cr.CANDIDATES), "cada candidato tiene su sensibilidad"
    assert "órdenes de magnitud" in spread["spread"]


# -- D. La recaída: la parte con mejor respaldo --------------------------------------------------------------------

def test_d1_relapse_needs_no_new_constant_only_two_known_durations():
    """Una recaída se sigue de que la corrección termine antes que la causa: dos duraciones, ninguna nueva."""
    relapse = cr.relapse()
    assert relapse["needs_a_new_constant"] is False
    assert set(relapse["needs_instead"]) == {"la duración de la corrección", "la duración de la causa"}
    assert relapse["latest_documented_recurrence_min"] == 187
    for key in relapse["published_for"]:
        assert cr.LITERATURE[key]["kind"] == cr.PUBLISHED


def test_d2_relapse_is_not_extended_to_the_causes_without_a_published_duration():
    """Lo que no se puede derivar queda declarado fuera, en vez de heredar la cifra de la naloxona."""
    assert "declararlo es preferible" in cr.relapse()["and_the_other_four_causes"]


# -- E. La recomendación, y lo que esta capa no hace ---------------------------------------------------------------

def test_e1_the_recommendation_is_grounded_and_says_what_it_leaves_out():
    """La recomendación del punto 4: fundamentada, y con su límite dicho en el mismo sitio."""
    recommendation = cr.the_recommendation()
    assert recommendation["recommended"] == "CAUSE_SPECIFIC"
    assert cr.CANDIDATES[recommendation["recommended"]]["covers_how_many_of_the_five_causes"] == 1
    assert "1 de las 5" in recommendation["but"], "el límite va con la recomendación, no aparte"
    assert recommendation["decision_is"].startswith("FACULTY")


def test_e2_nothing_discharges_and_the_candidate_touches_no_physiology():
    """**Lo que de verdad importa comprobar:** esta capa no ejecuta nada sobre la fisiología."""
    assert all(value is False for value in cr.nothing_discharges_here().values())
    assert cr.STATUS.startswith("EXPERIMENTAL_CANDIDATE")
    assert "NOTHING_DISCHARGES" in cr.STATUS


def test_e3_the_candidate_does_not_reach_the_core():
    """No importa qué prometa el docstring: el módulo no importa `clinical_core` ni escribe en ningún canal."""
    import pathlib

    source = pathlib.Path("phase6_mechanisms/consciousness_recovery.py").read_text(encoding="utf-8")
    for line in source.splitlines():
        stripped = line.strip()
        if stripped.startswith(("import ", "from ")):
            assert "clinical_core" not in stripped, f"alcanza el núcleo: {stripped}"


# -- F. El itinerario del punto 6 ----------------------------------------------------------------------------------

def test_f1_the_mechanism_is_in_the_itinerary_with_its_blocking_named():
    """Punto 6: un mecanismo nuevo no se acumula apagado sin itinerario."""
    assert tr.itinerary_problems() == []
    row = tr.MECHANISM_ITINERARY["consciousness_recovery_and_relapse"]
    assert row["stage"] == cr.ITINERARY_STAGE
    assert row["amendment"].startswith(cr.DESTINATION)
    assert "no está publicada" in row["blocked_by"], "su bloqueo es el hallazgo bibliográfico, no una vaguedad"
    assert row["retirement_plan"].startswith("`phase6_mechanisms/consciousness_recovery.py` se retira")


def test_f2_the_itinerary_rows_of_the_two_open_amendments_are_up_to_date():
    """Las filas de la sexta y la séptima dejaron de decir «no abierta»: las dos lo están.

    Un itinerario que describe un estado anterior al real es peor que no tenerlo, porque se lee como si fuera el
    estado de hoy.
    """
    for name in ("arrival_impairment_provenance", "consciousness_cause_separation"):
        row = tr.MECHANISM_ITINERARY[name]
        assert "no abierta" not in row["amendment"], f"{name} sigue diciendo que su enmienda no está abierta"
        assert row["stage"] == "INTEGRATED_IN_THE_COMMON_CORE"
    conduction = tr.MECHANISM_ITINERARY["structural_conduction_block"]
    assert conduction["stage"] == "CONTROLLED_ACTIVATION", \
        "la bradicardia ya corre por el núcleo, así que su bloqueo anterior dejó de ser cierto"
    assert "revisado" in conduction["blocked_by"], "y el que falta ahora es la revisión de pacientes completos"
