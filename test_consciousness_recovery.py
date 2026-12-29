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
    assert any("duración publicada" in reason for reason in row["blocked_by"]), \
        "su bloqueo nombra la causa concreta, no una vaguedad"
    assert any("ningún caso del banco declara" in reason for reason in row["blocked_by"]), \
        "y el segundo bloqueo: la partición que consume no tiene entrada en ningún paciente real"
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


# -- G. CAUSE_SPECIFIC adoptada: la recuperación emerge, no está preprogramada ------------------------------------

def test_g1_solo_se_trata_la_causa_con_respaldo_y_las_otras_se_niegan():
    """«Implementa y verifica las causas que tengan respaldo suficiente»: una, y las otras tres se niegan por nombre.

    Negarse no es un pendiente: la estructural es intratable por definición y las otras dos no tienen duración
    publicada de su corrección, así que tratarlas exigiría extrapolar, que el mandato prohíbe expresamente.
    """
    assert tuple(cr.CORRECTIONS) == ("naloxone",)
    assert cr.CORRECTIONS["naloxone"]["treats"] == "PHARMACOLOGICAL_CNS_DEPRESSION"
    with pytest.raises(ValueError, match="no tiene duración publicada"):
        cr.correction_active("glucose", given_at_min=0, now_min=5)
    for provenance, why in cr.NOT_TREATED_HERE.items():
        assert why.strip(), provenance
        with pytest.raises(ValueError):
            cr.recovered_floor({provenance: 1.0}, acting=(provenance,))


def test_g2_las_magnitudes_son_duraciones_publicadas_y_no_constantes_nuevas():
    """Las dos únicas cifras son el inicio y la duración de la naloxona, las dos con su fila bibliográfica."""
    naloxone = cr.CORRECTIONS["naloxone"]
    assert naloxone["onset_min"] == {"intravenous": 2.0, "intramuscular": 5.0, "intranasal": 10.0}
    assert naloxone["duration_min"] == (30.0, 90.0)
    for key in naloxone["grounded_in"]:
        assert cr.LITERATURE[key]["kind"] == cr.PUBLISHED, key
    with pytest.raises(ValueError, match="fuera del intervalo publicado"):
        cr.correction_active("naloxone", given_at_min=0, now_min=5, duration_min=200.0)


def test_g3_la_particion_se_conserva_lo_levantado_mas_lo_que_queda_es_el_piso():
    """Nada se pierde ni aparece: la aritmética sobre la partición de la Enmienda 7 conserva la suma."""
    partition = {"PHARMACOLOGICAL_CNS_DEPRESSION": 0.6, "STRUCTURAL_NEUROLOGIC_INJURY": 0.4}
    lifted = cr.recovered_floor(partition, acting=("PHARMACOLOGICAL_CNS_DEPRESSION",))
    assert lifted["sum_is_preserved"] is True
    assert lifted["floor_before"] == pytest.approx(1.0)
    assert lifted["floor_now"] == pytest.approx(0.4), "queda la parte estructural, que nadie levanta"
    assert lifted["lifted"] == pytest.approx(0.6)


def test_g4_la_recuperacion_y_la_recaida_EMERGEN_de_las_dos_duraciones():
    """**Lo que el punto 2 exige:** «no de un resultado preprogramado».

    El curso no contiene ninguna tabla de desenlaces: en cada minuto se pregunta si la corrección actúa. La
    recuperación aparece al minuto 12 —10 de la administración más 2 del inicio intravenoso— y la recaída al 42
    —12 más los 30 de la duración mínima publicada—, y ninguna de las dos cifras está escrita en el código: son la
    suma de las duraciones.
    """
    partition = {"PHARMACOLOGICAL_CNS_DEPRESSION": 1.0}
    emerged = cr.what_emerges(cr.course(partition, correction="naloxone", given_at_min=10,
                                        cause_lasts_min=300, minutes=200))
    assert emerged["recovery_begins_at_min"] == 12, "la administración más el inicio publicado"
    assert emerged["relapse_begins_at_min"] == 42, "más la duración mínima publicada"
    assert emerged["recovered"] and emerged["relapsed"]
    assert emerged["fully_recovered"] is True, "sin otra procedencia, la recuperación es completa"


def test_g5_la_recuperacion_parcial_emerge_de_que_haya_otra_procedencia():
    """Parcial no es una categoría declarada: es lo que pasa cuando el piso tiene un pedazo que nadie trata."""
    with_injury = cr.what_emerges(cr.course({"PHARMACOLOGICAL_CNS_DEPRESSION": 0.6,
                                             "STRUCTURAL_NEUROLOGIC_INJURY": 0.4},
                                            correction="naloxone", given_at_min=10, cause_lasts_min=300,
                                            minutes=200))
    assert with_injury["partial_recovery"] is True
    assert with_injury["fully_recovered"] is False, "la lesión estructural no se levanta"


def test_g6_sin_recaida_cuando_la_causa_termina_antes_que_la_correccion():
    """El control: la recaída no es inevitable, depende de cuál de las dos duraciones es mayor.

    Si el opioide se agota antes de que la naloxona deje de actuar, no hay nada que vuelva. Que el mismo código dé
    recaída o no según las duraciones es la prueba de que no está preprogramada.
    """
    short_cause = cr.what_emerges(cr.course({"PHARMACOLOGICAL_CNS_DEPRESSION": 1.0}, correction="naloxone",
                                            given_at_min=10, cause_lasts_min=20, minutes=200))
    assert short_cause["relapsed"] is False, "la causa se agotó mientras la corrección aún actuaba"
    assert short_cause["floor_at_the_end"] == pytest.approx(0.0)


def test_g7_la_via_cambia_cuando_empieza_la_recuperacion_y_no_cuanto_dura():
    """Las tres vías publicadas difieren en el inicio, que es lo que la bibliografía dice que difiere."""
    begins = {}
    for route in ("intravenous", "intramuscular", "intranasal"):
        emerged = cr.what_emerges(cr.course({"PHARMACOLOGICAL_CNS_DEPRESSION": 1.0}, correction="naloxone",
                                            given_at_min=0, cause_lasts_min=300, route=route, minutes=200))
        begins[route] = emerged["recovery_begins_at_min"]
    assert begins == {"intravenous": 2, "intramuscular": 5, "intranasal": 10}


def test_g8_agotarse_la_causa_no_levanta_la_lesion_estructural():
    """El control de la reparación anterior: al corregir la condición, podría haber empezado a levantar de más.

    Cuando la causa farmacológica se agota, lo que deja de pesar es **su** pedazo. La lesión estructural sigue
    donde estaba, porque ninguna corrección la trata y porque agotarse un opioide no repara un cerebro.
    """
    rows = cr.course({"PHARMACOLOGICAL_CNS_DEPRESSION": 0.6, "STRUCTURAL_NEUROLOGIC_INJURY": 0.4},
                     correction="naloxone", given_at_min=10, cause_lasts_min=20, minutes=200)
    assert rows[-1]["floor_now"] == pytest.approx(0.4), "queda exactamente la parte estructural"
    emerged = cr.what_emerges(rows)
    assert emerged["fully_recovered"] is False
    assert emerged["relapsed"] is False, "sin causa que vuelva, no hay recaída"
