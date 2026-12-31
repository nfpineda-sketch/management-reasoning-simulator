"""Las cinco decisiones de fisiología, recalculadas: cada cifra de `MEASURED`, con el control de cada compuerta nueva.

LA REGLA DE ESTE ARCHIVO. Tres compuertas nuevas, y ninguna pasa sola: cada una trae **un control que debe disparar**
-- para que se pueda saber que la compuerta es capaz de fallar -- y **un control de discriminación que no debe
disparar** -- para que se pueda saber que no dispara con cualquier cosa --. Y donde la medición **corrige** lo que una
deuda daba por hecho, la prueba lo dice con su cifra en vez de pasar en silencio.

Y nada se enciende, nada se aplica y nada se elige. El candidato de perfil de GI se aplica **sólo** a copias locales de
control, y una prueba comprueba después que los seis perfiles publicados siguen idénticos campo a campo.
"""
import ast
import dataclasses
import math
import pathlib

import pytest

import runtime_shadow as rs
import runtime_shadow_families as rsf
import test_physiology_decisions_analysis as pd
import test_shared_coordinates_analysis as shared
import test_single_source_rules_analysis as ss
# El portón en sus DOS alcances, por la misma razón que `test_coord_d1.py` (`TD-217`): una fixture de módulo se
# prepara antes que una autouse de función, así que sin el de módulo la página se saltaría tras pagar la medición.
from test_lineage_gate import lineage_gate, lineage_gate_module  # noqa: F401

M = pd.MEASURED


@pytest.fixture(scope="module")
def bands():
    return pd.channel_bands()


@pytest.fixture(scope="module")
def separable():
    return pd.channel_distinguishability()


@pytest.fixture(scope="module")
def comparison():
    return pd.k1_versus_k3()


@pytest.fixture(scope="module")
def radius():
    return pd.k2_blast_radius()


@pytest.fixture(scope="module")
def candidate():
    return pd.gi_specific_profile_candidate()


@pytest.fixture(scope="module")
def scope():
    return pd.respiratory_rate_authority_scope()


@pytest.fixture(scope="module")
def counterproof():
    return pd.replacement_versus_maximum()


@pytest.fixture(scope="module")
def lactate_side():
    return pd.replacement_versus_maximum_from_the_lactate_side()


@pytest.fixture(scope="module")
def impossible():
    return pd.the_historical_route_is_impossible_by_construction()


# -- 0 · Lo que este ciclo NO cambia, NO enciende, NO aplica y NO elige ---------------------------------------------

def test_a1_nothing_is_chosen_applied_widened_or_turned_on():
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert pd.CHOSEN_COORDINATE_OWNER is None
    assert pd.CHOSEN_GI_PROFILE is None
    assert pd.APPROVED_MAGNITUDE is None
    assert pd.GI_ACID_BASE_TURNED_ON is False
    assert pd.GI_SPECIFIC_PROFILE_APPLIED is False
    assert pd.CLINICALLY_APPROVED is False
    assert pd.EDITS_THE_CORE is False
    assert pd.FACULTY_REVIEWED is False
    assert pd.AMENDMENT_6_OPENED is False
    assert pd.GRANT_EDITED is False
    for row in (pd.mech_d1_extended(), pd.k2_evaluated_separately(), pd.fam_d1_recommendation()):
        assert row["chosen"] is None, row["id"]
        assert row["state"] == pd.OPEN_FOR_FACULTY_DECISION, row["id"]


def test_a2_the_module_only_reads():
    """Ni `open`, ni escritura, ni persistencia, ni proveedor de IA: por AST y no por declaración."""
    tree = ast.parse(pathlib.Path(pd.__file__).read_text(encoding="utf-8"))
    builtin_open, writers, providers = [], [], []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id == "open":
                builtin_open.append(node.lineno)
            if getattr(node.func, "attr", None) in {"write", "write_text", "write_bytes", "writelines", "dump",
                                                    "mkdir", "unlink", "savefig", "commit", "post", "put"}:
                writers.append(node.lineno)
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [alias.name for alias in node.names] + ([node.module] if isinstance(node, ast.ImportFrom) else [])
            providers += [name for name in names if name and any(
                mark in name for mark in ("anthropic", "openai", "requests", "httpx", "urllib"))]
    assert (builtin_open, writers, providers) == ([], [], [])


def test_a3_the_two_new_sources_live_outside_the_core_and_write_nothing():
    """Las dos fuentes nuevas están en la raíz, fuera de `clinical_core/`, y ninguna escribe un archivo."""
    root = pathlib.Path(pd.__file__).resolve().parent
    for name in ("test_physiology_decisions_analysis.py", "test_physiology_decisions.py"):
        path = root / name
        assert path.exists() and path.parent == root, name
        assert not (root / "clinical_core" / name).exists(), name
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                assert not (isinstance(node.func, ast.Name) and node.func.id == "open"), (name, node.lineno)
                assert getattr(node.func, "attr", None) not in {
                    "write", "write_text", "write_bytes", "writelines", "mkdir", "unlink"}, (name, node.lineno)
    # Y el paquete del núcleo sigue teniendo exactamente las fuentes que su digesto cubre: ninguna de este ciclo.
    assert not list((root / "clinical_core").glob("*physiology_decisions*"))


def test_a4_the_published_profiles_are_untouched_after_every_control_copy(candidate, radius):
    """Las copias de control son locales: los seis perfiles publicados siguen idénticos campo a campo después."""
    from clinical_core import derived as dv

    for family, adapter in sorted(rsf.ADAPTERS.items()):
        published = adapter.profile(rsf.COMMITTED)
        for field in dataclasses.fields(published):
            assert getattr(published, field.name) == getattr(adapter.profile(rsf.COMMITTED), field.name)
        if family == pd.GI_FAMILY:
            assert published == dv.DEFAULT_PROFILE, "el perfil de GI dejó de ser el por omisión del núcleo"
            for name in ss.ACID_BASE_TRIPLE:
                assert getattr(published, name) is None, f"{name} quedó encendido en GI"
        assert published.amendment_2 is None, f"{family}: la Enmienda 2 quedó declarada"


# -- 1 · LOS DOS CANALES QUE FALTABAN, con las mismas tres definiciones ----------------------------------------------

def test_b1_the_four_channels_are_defined_over_quantities_the_core_already_computes():
    """Ninguna magnitud nueva y ninguna constante nueva: los dos canales nuevos salen de primitivas del núcleo."""
    assert pd.CHANNELS == ("extraction", "chronotropic", "tone", "preload")
    assert len(pd.CHANNELS) == M["channels_measured"] == 4
    assert set(pd.TWO_MORE_DEFINITIONS) == {pd.TONE_CHANNEL, pd.PRELOAD_CHANNEL}
    source = pathlib.Path(pd.__file__).read_text(encoding="utf-8")
    tone = source[source.index("def tone_quantities("):source.index("def preload_quantities(")]
    for primitive in ("arrival_tone_signal", "acute_deficit_signal", "afterload_sensitivity",
                      "deficit_to_tone_gain"):
        assert primitive in tone, f"{primitive} no se lee del núcleo"
    preload = source[source.index("def preload_quantities("):source.index("def four_quantities(")]
    assert "preload_position" in preload and "volume=0.0" in preload


def test_b2_the_tone_ceiling_is_derived_from_the_core_and_not_chosen():
    """La cota del canal del tono sale de que el déficit efectivo nunca pase de la demanda: se comprueba, no se cree."""
    from clinical_core import derived as dv

    for demand in (0.5, 1.0, 2.0, 7.0):
        for delivery in (0.0, 0.25, 1.0, 3.0):
            for reserve in (1.0, 2.5):
                signal = dv.effective_oxygen_deficit(demand, delivery, reserve) / demand
                assert 0.0 <= signal <= 1.0, (demand, delivery, reserve, signal)


def test_b3_the_two_new_channels_are_measured_over_the_certified_runs(bands):
    # ADAPTADO el 2026-12-31 (TD-870): 10 -> 15 corridas y 610 -> 915 minutos, por el censo de ACS de TD-597. El
    # total de minutos deja de ser un literal y se DERIVA del censo (61 por corrida, que es lo que no cambió), que es
    # la raíz del defecto: una cifra fijada contra un conjunto que puede crecer. Lo que esta prueba protege es lo
    # mismo y sigue mordiendo igual: que los cuatro canales cubran TODOS los minutos medidos, sin un solo minuto
    # fuera de banda.
    assert len(bands["per_case"]) == M["runs_measured"] == 15
    minutos = sum(row["minutes"] for row in bands["per_case"].values())
    assert minutos == M["minutes_measured_across_the_certified_runs"] == 915
    assert {row["minutes"] for row in bands["per_case"].values()} == {61}, bands["per_case"]
    assert minutos == 61 * len(bands["per_case"]), "el total es el censo por los minutos de cada corrida"
    for channel in pd.CHANNELS:
        # Los cuatro canales cubren los 915 minutos: un minuto sin pulso quedaría fuera del cronotrópico, y ninguna
        # de las quince lo tiene. Si alguna lo tuviera, esta cifra lo diría en vez de pasar.
        assert sum(bands["minutes_by_band"][channel].values()) == minutos, channel


def test_b4_the_tone_channel_is_inert_in_fourteen_of_the_fifteen_runs_and_neutral_in_the_live_family(bands):
    """La medición que importa para MECH-D1 y para FAM-D1 a la vez, y llega **medida**: el canal del tono sólo mueve
    el tono en una corrida, y en la familia con autoridad viva su ganancia vale 0, así que allí el canal **no modela
    compensación ninguna** -- exactamente como la reserva de extracción en 1,0."""
    # ADAPTADO el 2026-12-31 (TD-870): de «2 de 10» a «1 de 15», y 118 -> 59 minutos. La corrida que SALE no la quita
    # el censo: es `acs/acs_70f_left_main`, que tenía esfuerzo de tono cuando el adaptador devolvía una referencia
    # fija de la Fase 2 con `arrival_delivery_ratio` 0,34 y `pump_reserve` 0,5, y no lo tiene desde que ancla el
    # arribo del paciente (1,0 y 1,0). Los 118 minutos eran 59 reales + 59 de esa sonda. La afirmación que esta
    # prueba existe para proteger -- que el canal del tono está inerte en casi todas y NEUTRO en la familia con
    # autoridad viva -- sale reforzada, no debilitada, y las dos corridas de GI siguen siendo las mismas.
    assert bands["minutes_by_band"][pd.TONE_CHANNEL][pd.COMPENSATED_WITH_LOAD] == M["minutes_of_tone_effort"] == 59
    assert len(bands["runs_with_tone_effort"]) == M["runs_with_tone_effort"] == 1
    assert bands["runs_with_tone_effort"] == ("pulmonary_embolism/pulmonary_embolism_61m",)
    assert len(bands["per_case"]) - len(bands["runs_with_tone_effort"]) == 14, "inerte en catorce de las quince"
    assert len(bands["runs_where_the_tone_channel_models_no_compensation"]) == M[
        "runs_where_the_tone_channel_models_no_compensation"] == 2
    assert bands["runs_where_the_tone_channel_models_no_compensation"] == ("gi_bleed/gi_bleed_57m",
                                                                           "gi_bleed/gi_bleed_72f")


def test_b5_the_preload_channel_carries_no_effort_anywhere_and_a_deficit_only_in_one_family(bands):
    """El canal de la precarga es el único de los cuatro con déficit propio fuera de la extracción, y no tiene esfuerzo
    en ningún minuto certificado: V nunca sube por encima del arribo en ninguna de las diez corridas."""
    assert bands["channels_with_no_effort_in_any_certified_minute"] == (pd.PRELOAD_CHANNEL,)
    assert len(bands["channels_with_no_effort_in_any_certified_minute"]) == M[
        "channels_with_no_effort_in_any_certified_minute"] == 1
    assert bands["minutes_by_band"][pd.PRELOAD_CHANNEL][pd.LOADED_WITHOUT_EFFORT] == M[
        "minutes_of_a_preload_deficit"] == 120
    assert len(bands["runs_with_a_preload_deficit"]) == M["runs_with_a_preload_deficit"] == 2
    assert bands["runs_with_a_preload_deficit"] == ("gi_bleed/gi_bleed_57m", "gi_bleed/gi_bleed_72f")
    for channel in (pd.EXTRACTION_CHANNEL, pd.CHRONOTROPIC_CHANNEL, pd.TONE_CHANNEL):
        assert pd.LOADED_WITHOUT_EFFORT not in bands["minutes_by_band"][channel], channel


def test_b6_the_tone_channel_is_downstream_of_the_extraction_compensation_not_parallel_to_it(bands):
    """EL HALLAZGO CENTRAL de la ampliación, y la razón de que añadir el tono **no** duplique un mecanismo: en las dos
    corridas de carga compensada el canal del tono **tiene** capacidad (0,5) y gasta **cero**, porque lee el déficit
    EFECTIVO -- el que la reserva de extracción no cubrió -- y no la razón demanda/entrega. El tono no es una segunda
    compensación en paralelo a la extracción: está **aguas abajo** de ella, y es un llamador de la misma definición
    única de déficit, no una segunda fuente."""
    # ADAPTADO el 2026-12-31 (TD-870): 2 -> 8 corridas de carga compensada; las seis que entran son las de ACS, que
    # el censo de TD-597 añadió y que compensan con margen (esfuerzo de extracción 0,111111111 y déficit 0,0 en las
    # seis). El HALLAZGO que esta prueba protege se comprueba ahora en ocho corridas en vez de dos y es el mismo en
    # todas: el canal del tono TIENE capacidad (0,5) y gasta CERO mientras la extracción cubre.
    runs = bands["runs_with_compensated_extraction_load"]
    assert len(runs) == M["runs_with_compensated_extraction_load"] == 8
    assert runs == ("acs/acs_48m_wellens", "acs/acs_52m_de_winter", "acs/acs_54m_inferior",
                    "acs/acs_61m_posterior", "acs/acs_66f_nonst", "acs/acs_70f_left_main",
                    "pulmonary_edema/pulmonary_edema_58m", "pulmonary_embolism/pulmonary_embolism_33f")
    for key, row in bands["the_tone_spends_nothing_while_the_extraction_covers"].items():
        assert row["extraction_effort_max"] > 0.0, key
        assert row["extraction_deficit_max"] == 0.0, key
        assert row["tone_capacity"] == M["tone_capacity_in_those_runs"] == 0.5, key
        assert row["tone_effort_max"] == M["tone_effort_in_those_runs"] == 0.0, key


# -- 2 · LAS MISMAS COMPROBACIONES DE DISTINGUIBILIDAD ----------------------------------------------------------------

def test_c1_within_a_channel_three_of_the_four_are_one_degree_of_freedom_and_one_is_not(separable):
    """Y la que no lo es, lo es por una razón fisiológica y no por redondeo: la precarga puede caer POR DEBAJO de su
    arribo, que es una dirección que los otros tres canales no tienen. La identidad se mide sin redondear a propósito:
    con los valores de presentación el residuo del tono llega a 1e-09 y habría cambiado su veredicto."""
    within = separable["within_a_channel"]
    for channel in (pd.EXTRACTION_CHANNEL, pd.CHRONOTROPIC_CHANNEL, pd.TONE_CHANNEL):
        held, checked = within[channel]["identity_effort_plus_remaining_equals_the_capacity"].split("/")
        assert held == checked and int(checked) > 0, (channel, within[channel])
        assert within[channel]["verdict"] == pd.ONE_DEGREE_OF_FREEDOM, channel
    # ADAPTADO el 2026-12-31 (TD-870): el denominador pasa de 610 a 915 por el censo, y se DERIVA en vez de
    # escribirse, que es la raíz del defecto. Los dos veredictos no se tocan y el hueco de la precarga sigue siendo
    # exactamente el de las dos corridas de GI: 915 - 795 = 120, los mismos 120 minutos de antes.
    minutos = M["minutes_measured_across_the_certified_runs"]
    assert within[pd.TONE_CHANNEL]["identity_effort_plus_remaining_equals_the_capacity"] == (
        f"{M['tone_identity_minutes_held']}/{minutos}")
    assert within[pd.PRELOAD_CHANNEL]["identity_effort_plus_remaining_equals_the_capacity"] == (
        f"{M['preload_identity_minutes_held']}/{minutos}")
    assert minutos - M["preload_identity_minutes_held"] == M["minutes_of_a_preload_deficit"] == 120
    assert within[pd.PRELOAD_CHANNEL]["largest_gap"] == M["largest_preload_identity_gap"] == 0.087412966
    assert within[pd.PRELOAD_CHANNEL]["verdict"] == pd.BELOW_ITS_ARRIVAL


def test_c2_across_channels_three_of_the_six_pairs_dissociate_and_the_others_cannot(separable):
    """Y la diferencia se **declara** en vez de leerse como «son lo mismo»: tres pares no pueden disociarse porque
    ninguno de los tres canales llega nunca a su techo con esfuerzo, así que la prueba no puede dispararse allí."""
    pairs = separable["across_channels"]
    assert len(pairs) == M["channel_pairs_measured"] == 6
    dissociate = tuple(sorted(key for key, row in pairs.items() if row["verdict"] == pd.INDEPENDENT))
    assert len(dissociate) == M["channel_pairs_that_dissociate"] == 3
    assert dissociate == ("chronotropic+extraction", "extraction+preload", "extraction+tone")
    for key, row in pairs.items():
        if row["verdict"] != pd.INDEPENDENT:
            assert row["verdict"] == pd.NO_DISSOCIATION_OBSERVED, key
            assert row["minutes_one_is_exhausted_while_the_other_has_reserve"] == 0, key
    exhausted = separable["minutes_each_channel_is_exhausted_with_effort"]
    # ADAPTADO el 2026-12-31 (TD-870): 122 -> 61. No lo mueve el censo: los 122 eran 61 de
    # `pulmonary_embolism_61m` + 61 de la referencia fija de la Fase 2 que el adaptador de ACS devolvía antes de
    # TD-597. Lo que la cifra sostiene -- que sólo el canal de extracción llega a su techo con esfuerzo y los otros
    # tres nunca -- es idéntico, y los tres ceros de la línea siguiente no se movieron.
    assert exhausted[pd.EXTRACTION_CHANNEL] == M["minutes_the_extraction_channel_is_exhausted_with_effort"] == 61
    for channel in (pd.CHRONOTROPIC_CHANNEL, pd.TONE_CHANNEL, pd.PRELOAD_CHANNEL):
        assert exhausted[channel] == M["minutes_the_other_three_channels_are_exhausted_with_effort"] == 0, channel
    assert separable["why_some_pairs_show_no_dissociation"]


def test_c3_the_deficit_is_not_a_function_of_the_effort_on_the_preload_channel_either(separable):
    row = separable["deficit_against_effort"]
    assert row["verdict"] == pd.INDEPENDENT
    assert row["runs_with_the_same_effort_and_different_deficits"] == ("gi_bleed/gi_bleed_57m",
                                                                       "gi_bleed/gi_bleed_72f")


# -- 3 · MECH-D1: K1 CONTRA K3, en el edema y la embolia --------------------------------------------------------------

def test_d1_the_two_named_families_are_the_ones_the_previous_cycle_measured():
    """Las familias no se eligen por su resultado: son las dos que el ciclo anterior nombró, y se comprueba."""
    assert pd.MECH_D1_FAMILIES == ("pulmonary_edema", "pulmonary_embolism")
    nominated = ss.mech_d1_recommendation()["recommendation"]["what_would_measure_the_difference"]
    for family in pd.MECH_D1_FAMILIES:
        assert family in nominated, family


def test_d2_the_three_readings_reuse_the_published_function_and_add_no_constant():
    """Los dos testigos y los dos límites son los de la firma publicada: se leen de ella, no se escriben aquí."""
    import test_core_cerebral_oxygen as cer

    assert pd.RAMP_WITNESS == "CENTER_REFERENCE"
    assert pd.RAMP_WITNESS in cer.NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES
    assert pd.RAMP_WITNESS in cer.CRITICAL_CAPILLARY_PO2_WITNESSES
    signature = cer.diffusive_shortfall_end_capillary.__defaults__ or ()
    assert pd.RAMP_WITNESS in signature or all(
        value == pd.RAMP_WITNESS for value in signature if isinstance(value, str)), signature
    assert len(pd.RAMP_READINGS) == 3


def test_d2b_the_prose_of_k1_admits_two_readings_and_the_published_cost_selects_one():
    """La prosa de `K1` dice dos cosas que **no** son el mismo número: «la rampa sólo ve la extracción que la
    compensación no cubrió» y «el techo de extracción de la rampa ES la desigualdad CRITICAL del núcleo». Cuál de las
    dos es `K1` **no se elige aquí**: lo elige la cifra que la investigación previa ya publicó —0,000000 en los 301
    minutos de las dos hemorragias, con la reserva en 1,0—, y sólo la lectura del techo la reproduce. La otra deja la
    rampa exactamente en la lectura publicada entera, que allí no es 0."""
    row = pd.k1_reading_selected_by_the_published_cost()
    assert len(row["readings_that_reproduce_it"]) == M["k1_readings_the_published_cost_reproduces"] == 1
    assert row["selected"] == pd.K1_READING
    for case_id, case in row["per_case"].items():
        assert case["is_zero_in_every_minute"][pd.K1_READING] is True, case_id
        assert case["is_zero_in_every_minute"][pd.K1_READING_B] is False, case_id
        assert case["largest"][pd.K1_READING] == 0.0, case_id
        # Y la lectura B no es una tercera opción: coincide exactamente con la publicada donde la reserva vale 1.
        assert case["largest"][pd.K1_READING_B] == case["largest"][pd.AS_PUBLISHED], case_id
    assert row["per_case"]["gi_bleed_72f"]["largest"][pd.K1_READING_B] == M[
        "largest_k1_reading_b_in_the_gi_runs"] == 0.185662628


def test_d3_in_the_pulmonary_edema_the_two_options_give_the_same_number_in_every_minute(comparison):
    """La corrección material del ciclo: la corrida que el ciclo anterior nombró como discriminante **no discrimina**.
    La carga compensada del edema viene de la desaturación, y la rampa ya lee la saturación arterial por su propio eje:
    el multiplicador de extracción -- lo único que K1 y K3 arbitran -- no cambia nada allí."""
    row = comparison["per_case"]["pulmonary_edema/pulmonary_edema_58m"]
    assert row["minutes_k1_differs_from_k3"] == M["minutes_k1_differs_from_k3_in_the_edema"] == 0
    assert row["largest_gap"] == M["largest_k1_k3_gap_in_the_edema"] == 0.0
    assert row["verdict"] == pd.THE_TWO_AGREE
    assert row["largest_reading"][pd.K1_READING] == row["largest_reading"][pd.K3_READING] == M[
        "largest_reading_in_the_edema"] == 0.061813268
    assert row["largest_required_extraction"] == 1.0, "si la extracción requerida pasara de 1, K1 y K3 se separarían"


def test_d4_in_the_pulmonary_embolism_they_do_differ_and_by_how_much(comparison):
    light = comparison["per_case"]["pulmonary_embolism/pulmonary_embolism_33f"]
    assert light["minutes_k1_differs_from_k3"] == M["minutes_k1_differs_from_k3_in_the_embolism_33f"] == 60
    assert light["largest_gap"] == M["largest_k1_k3_gap_in_the_embolism_33f"] == 0.095998053
    assert light["verdict"] == pd.THE_TWO_DIFFER
    heavy = comparison["per_case"]["pulmonary_embolism/pulmonary_embolism_61m"]
    assert heavy["minutes_k1_differs_from_k3"] == M["minutes_k1_differs_from_k3_in_the_embolism_61m"] == 61
    assert heavy["largest_gap"] == M["largest_k1_k3_gap_in_the_embolism_61m"] == 1.0
    assert heavy["k1_is_at_its_ceiling_in_every_minute"] is True
    assert len(comparison["runs_where_the_two_agree_in_every_minute"]) == M[
        "runs_where_k1_and_k3_agree_in_every_minute"] == 7
    # ADAPTADO el 2026-12-31 (TD-870): las que difieren pasan de 3 a 8 -- entran las cinco corridas de ACS que el
    # censo de TD-597 añadió, y la sexta ya estaba -- y las saturadas de 2 a 1, porque la que estaba saturada era la
    # referencia fija de la Fase 2 y no `acs_70f_left_main`. Las que COINCIDEN en todos los minutos siguen siendo 7 y
    # las mismas 7, que es la afirmación que esta prueba comparte con `test_d3`; las dos corridas de embolia, que son
    # de lo que la prueba habla, no movieron ni un minuto ni una brecha.
    assert len(comparison["runs_where_the_two_differ"]) == M["runs_where_k1_and_k3_differ"] == 8
    assert len(comparison["runs_where_k1_is_saturated"]) == M["runs_where_k1_is_saturated"] == 1
    assert comparison["runs_where_k1_is_saturated"] == ("pulmonary_embolism/pulmonary_embolism_61m",)


def test_d5_the_sensitivity_gate_with_its_two_controls(comparison):
    """LA COMPUERTA NUEVA, con los dos controles que la hacen una medición y no una afirmación:

    * **el control que debe disparar**: la demanda, el numerador de la coordenada compartida. Si K1 no se moviera con
      ella, la sonda no estaría detectando nada y el 0 de K3 no significaría nada;
    * **el control de discriminación**: la glucosa, una cantidad común que ninguna de las tres lecturas lee. Si se
      moviera, la sonda estaría disparando con cualquier perturbación.

    Y entre los dos, el resultado: **K3 no se mueve con nada**, en ninguno de los 915 minutos; K1 se mueve con el tono
    y con la precarga donde la rampa no está saturada.
    """
    # ADAPTADO el 2026-12-31 (TD-870): los cuatro totales de minutos se duplican largo (366 -> 732, 120 -> 480,
    # 488 -> 854, 240 -> 600) porque el censo pasó de 10 a 15 corridas. Los DOS controles de la compuerta, que es lo
    # que esta prueba protege, dan exactamente lo mismo: el que debe disparar dispara (> 0) y el de discriminación
    # sigue en 0, igual que el 0 de K3 con cualquier cosa y el 0 de perturbaciones rechazadas por el núcleo.
    moved_by_demand = sum(row["minutes_each_reading_moves"]["oxygen_demand"][pd.K1_READING]
                          for row in comparison["per_case"].values())
    assert moved_by_demand > 0, "el control que debe disparar no disparó: la sonda no detecta nada"
    assert comparison["minutes_any_reading_moves_with_the_discrimination_control"] == M[
        "minutes_any_reading_moves_with_the_discrimination_control"] == 0
    assert comparison["minutes_k3_moves_with_anything"] == M["minutes_k3_moves_with_anything"] == 0
    assert comparison["minutes_k1_moves_with_the_tone"] == M["minutes_k1_moves_with_the_tone"] == 732
    assert comparison["minutes_k1_moves_with_the_preload"] == M["minutes_k1_moves_with_the_preload"] == 480
    totals = comparison["minutes_each_reading_moves_in_total"]
    assert totals["oxygen_demand"][pd.K1_READING] == M["minutes_k1_moves_with_the_demand"] == 732
    assert totals["T"][pd.AS_PUBLISHED] == M["minutes_the_published_reading_moves_with_the_tone"] == 854
    assert totals["V"][pd.AS_PUBLISHED] == M["minutes_the_published_reading_moves_with_the_preload"] == 600
    assert all(value == 0 for value in totals[pd.DISCRIMINATION_CONTROL].values()), totals
    for row in comparison["per_case"].values():
        assert row["perturbations_the_core_refused"] == (), row


def test_d5b_the_zero_of_k3_is_structural_and_not_a_matter_of_step_size(comparison):
    """Y el 0 de `K3` **no** es un artefacto del tamaño del paso. `K3` lee un multiplicador **constante**, así que lo
    único que podría moverlo es la saturación arterial, y ni el tono ni la precarga la alcanzan: no la mueven en
    **ninguno** de los 915 minutos. La misma perturbación **sí** mueve la capacidad convectiva, que es lo que `K1`
    lee, así que la sonda no está inerte y la comprobación no es vacua.
    """
    # ADAPTADO el 2026-12-31 (TD-870): 1220 -> 1830 comprobaciones, que son dos cantidades por minuto en 915 minutos
    # en vez de 610, por el censo de TD-597. Se DERIVA del censo en vez de escribirse. Los dos resultados que la
    # prueba protege no se mueven: la saturación arterial sigue sin moverse ni una vez y la capacidad convectiva sí.
    import test_shared_coordinates_analysis as shared

    saturation_moved, capacity_moved, checked = 0, 0, 0
    for family, case_id in pd._runs():
        opened = pd._trajectory(family, case_id)
        if opened is None:
            continue
        runner, trajectory = opened
        for state in trajectory.states:
            base = pd.ramp_readings(state, runner.anchors, runner.profile)
            for quantity in ("T", "V"):
                for value in shared._perturbations(state, quantity):
                    now = pd.ramp_readings(shared._with(state, quantity, value), runner.anchors, runner.profile)
                    checked += 1
                    if now["arterial_saturation"] != base["arterial_saturation"]:
                        saturation_moved += 1
                    if now["convective_capacity"] != base["convective_capacity"]:
                        capacity_moved += 1
                    break
    assert checked == 2 * M["minutes_measured_across_the_certified_runs"] == 1830, checked
    assert saturation_moved == 0, "el tono o la precarga movieron la saturación arterial: K3 podría verlos"
    assert capacity_moved > 0, "la sonda no movió la capacidad convectiva: no está midiendo nada"
    assert comparison["minutes_k3_moves_with_anything"] == 0


def test_d6_the_recommendation_recommends_without_choosing():
    row = pd.mech_d1_extended()
    assert row["recommendation"]["verdict"] == pd.THE_TRAJECTORY_CANNOT_DECIDE
    for key in ("because", "and_the_difference_that_does_not_depend_on_the_trajectory",
                "what_the_tone_and_the_preload_add", "where_it_can_be_answered",
                "and_one_option_should_not_be_bundled"):
        assert row["recommendation"][key], key
    assert "K2" in row["recommendation"]["and_one_option_should_not_be_bundled"]
    assert row["what_this_cycle_adds"]["k3_never_moves_with_anything"] is True
    assert row["cited_from_the_previous_cycle"]["verdict"] == ss.DATA_DO_NOT_FORCE


# -- 4 · K2 POR SEPARADO ----------------------------------------------------------------------------------------------

def test_e1_the_k2_radius_gate_with_its_two_controls(radius):
    """LA SEGUNDA COMPUERTA NUEVA, con sus dos controles:

    * **el que debe disparar**: la reserva de extracción misma, que mueve campos observables en tres de las quince
      corridas. Si no moviera ninguno, la sonda no estaría viendo nada;
    * **el de discriminación**: un campo del perfil que el propio núcleo declara **no leído** desde P2J-1. No mueve un
      solo campo observable en ninguna de las quince corridas.
    """
    # ADAPTADO el 2026-12-31 (TD-870): «4 de 10» -> «3 de 15», y los campos de la corrida de ACS de 8 a 0. Las dos
    # cifras las mueve el MISMO hecho y no el censo: los 8 campos los movía la referencia fija de la Fase 2
    # (`arrival_delivery_ratio` 0,34 · `pump_reserve` 0,5), y el paciente real `acs_70f_left_main` (1,0 · 1,0) no
    # mueve ninguno, de modo que la cuarta corrida que disparaba era esa sonda. Los dos controles de la compuerta
    # siguen dando lo que la hace una medición: el que debe disparar dispara en 3 corridas y el de discriminación
    # sigue en 0, y las dos corridas de GI conservan sus 4 campos exactos con la presión fuera.
    assert len(radius["runs_where_the_reserve_moves_an_observable"]) == M[
        "runs_where_moving_the_reserve_moves_an_observable"] == 3
    assert radius["runs_where_the_reserve_moves_an_observable"] == (
        "gi_bleed/gi_bleed_57m", "gi_bleed/gi_bleed_72f", "pulmonary_embolism/pulmonary_embolism_61m")
    assert radius["runs_where_the_negative_control_moves_an_observable"] == ()
    assert len(radius["runs_where_the_negative_control_moves_an_observable"]) == M[
        "runs_where_the_negative_control_moves_an_observable"] == 0
    moved = radius["observables_the_reserve_moves"]
    assert len(moved["acs/acs_70f_left_main"]) == M["observable_fields_the_reserve_moves_in_the_acs_run"] == 0
    for case_id in ("gi_bleed/gi_bleed_57m", "gi_bleed/gi_bleed_72f"):
        assert len(moved[case_id]) == M["observable_fields_the_reserve_moves_in_each_gi_run"] == 4
        assert "respiratory_rate" in moved[case_id], "la FR es justamente el campo que la concesión no nombra"
        assert not {"sbp", "dbp", "map"} & set(moved[case_id]), "la presión de GI no se movería por la reserva"


def test_e2_the_core_refuses_part_of_the_probe_and_the_refusal_is_recorded_as_one(radius):
    """Un rechazo del núcleo es un dato, nunca un «sin efecto»: en GI la reserva vale 1,0 y bajarla está prohibido."""
    refused = {key: value for key, value in radius["refusals"].items() if value}
    assert len(refused) == M["runs_where_the_core_refuses_to_lower_the_reserve"] == 2
    assert set(refused) == {"gi_bleed/gi_bleed_57m", "gi_bleed/gi_bleed_72f"}
    for key, labels in refused.items():
        for label in labels:
            entry = radius["per_case"][key][label]
            assert entry["verdict"] == pd.REFUSED, (key, label)
            assert "at least 1" in entry["refusal"], entry


def test_e3_k1_and_k3_change_nothing_executable_and_that_is_searched_not_declared():
    """Que la rampa no sea ejecutable se comprueba por búsqueda: ningún módulo del núcleo la nombra."""
    row = pd.the_ramp_is_not_executable()
    assert row["core_modules_that_name_it"] == ()
    assert len(row["core_modules_that_name_it"]) == M["core_modules_that_name_the_diffusive_ramp"] == 0
    assert row["defined_in_test_code"] == ("test_core_cerebral_oxygen.py",)
    assert row["verdict"] == pd.NOT_EXECUTABLE


def test_e4_the_cited_cost_of_k2_is_refined_and_not_repeated():
    """El coste citado decía «en TODA familia migrada»; medido, el radio es real y **no** universal. La prueba fija la
    diferencia en vez de repetir la cita."""
    row = pd.k2_evaluated_separately()
    assert row["recommendation"]["verdict"] == pd.K2_IS_SEPARABLE
    assert row["recommendation"]["and_the_cited_cost_is_refined_not_confirmed"]
    assert len(row["measured_radius"]["runs_where_moving_the_reserve_moves_an_observable"]) < M["runs_measured"]


# -- 5 · FAM-D1 y FAM-D3: el candidato de perfil de GI ------------------------------------------------------------------

def test_f1_the_candidate_is_declared_and_not_applied(candidate):
    assert candidate["candidate_id"] == pd.GI_CANDIDATE_ID
    assert candidate["status"] == pd.GI_CANDIDATE_STATUS == "EXPERIMENTAL_CANDIDATE_DECLARED_AND_NOT_APPLIED"
    assert candidate["applied"] is False
    assert candidate["lives_outside_the_core"] is True
    assert candidate["fields_that_differ_from_the_core_default"] == ()
    assert len(candidate["fields_that_differ_from_the_core_default"]) == M[
        "gi_candidate_fields_that_differ_from_the_core_default"] == 0


def test_f2_the_declared_slots_are_measured_and_not_written_by_hand(candidate):
    """Los huecos salen de una regla medible: los campos que las otras cinco familias sobrescriben TODAS y GI ninguna."""
    slots = candidate["slots"]
    assert slots["rule"] == pd.GI_CANDIDATE_SLOT_RULE
    assert len(slots["slots"]) == M["gi_candidate_declared_slots"] == 12
    assert slots["gi_overrides"] == ()
    assert slots["chosen_values"] == M["gi_candidate_chosen_values"] == 0
    assert len(slots["not_authorized_in_this_cycle"]) == M[
        "gi_candidate_slots_not_authorized_in_this_cycle"] == 3
    assert set(slots["not_authorized_in_this_cycle"]) == set(ss.ACID_BASE_TRIPLE)
    # Los dos neutros que explican la inercia de dos de los cuatro canales en la familia con autoridad viva.
    assert slots["the_neutral_values_gi_inherits"]["oxygen_extraction_reserve"] == 1.0
    assert slots["the_neutral_values_gi_inherits"]["deficit_to_tone_gain"] == 0.0


def test_f3_applying_the_candidate_changes_nothing_observable_and_not_even_the_digest(candidate):
    for case_id, row in candidate["per_case"].items():
        assert row["derived_fields_that_change"] == (), case_id
        assert len(row["derived_fields_that_change"]) == M["gi_candidate_derived_fields_that_change"] == 0
        assert row["the_digest_changes"] is False, case_id
        assert row["trajectory_digest"]["published"] == row["trajectory_digest"]["candidate"], case_id
        assert row["minutes_measured"] == 61, case_id


def test_f4_the_candidate_gate_with_its_two_controls():
    """LA TERCERA COMPUERTA NUEVA, con sus dos controles, porque «no cambia nada» es justo lo que diría una comparación
    ciega:

    * **el que debe disparar**: el trasplante ácido-base del ciclo anterior -- UN campo distinto --, que mueve la
      frecuencia respiratoria y el digesto. Se **cita** y no se vuelve a correr;
    * **el de discriminación**: un candidato con un campo que nada lee. Y su resultado es un hallazgo propio: no mueve
      ningún campo derivado y **sí** mueve el digesto, porque el digesto cubre el perfil entero y no sólo la salida.
    """
    controls = pd.gi_candidate_controls()
    detection = controls["detection_control"]
    assert detection["re_measured_here"] is False
    for case_id, fields in detection["fields_it_changes"].items():
        assert tuple(fields) == ("respiratory_rate",), case_id
        assert detection["the_digest_changes"][case_id] is True, case_id
    discrimination = controls["discrimination_control"]
    assert discrimination["field"] == pd.K2_NEGATIVE_CONTROL_FIELD
    for case_id, row in discrimination["per_case"].items():
        assert row["derived_fields_that_change"] == (), case_id
        assert row["the_digest_changes"] is True, case_id
    assert discrimination["says"]


def test_f5_the_governance_delta_is_counted_and_not_declared():
    readers = pd.default_profile_readership()
    assert readers["core_modules_that_read_it"] == M["core_modules_that_read_the_default_profile"] == 45
    assert readers["runtime_modules_that_read_it"] == M["runtime_modules_that_read_the_default_profile"] == 4
    row = pd.fam_d1_recommendation()
    assert row["recommendation"]["verdict"] == ss.DATA_DO_NOT_FORCE
    assert row["chosen"] is None
    for key in ("because", "what_the_measurement_shows_about_the_family", "what_it_does_not_recommend",
                "and_the_cost_of_applying_it"):
        assert row["recommendation"][key], key
    assert "ácido-base" in row["recommendation"]["what_it_does_not_recommend"]


# -- 6 · TD-221: el alcance de la concesión sobre la frecuencia respiratoria --------------------------------------------

def test_g1_the_grant_body_is_still_silent_and_is_not_edited(scope):
    assert scope["domain"] == ("sbp", "dbp", "map")
    assert scope["respiratory_rate_is_in_the_domain"] is False
    assert scope["respiratory_rate_is_excluded"] is False
    assert scope["grant_edited"] is False
    assert scope["what_is_still_missing"] == pd.WOULD_BE_A_NEW_GRANT_VERSION


def test_g2_the_scope_is_documented_where_it_actually_lives_the_ownership_contract(scope):
    """Lo que `TD-221` pedía documentar **ya está escrito**, y no en la concesión: en el contrato de dueños de la
    autoridad, que asigna TODAS las variables de la tabla de comparación certificada y deja la FR en el motor
    heredado."""
    import runtime_authority as ra

    contract = scope["ownership_contract"]
    assert contract["variables_assigned"] == M["comparison_variables_the_ownership_contract_assigns"] == 22
    assert contract["variables_with_no_owner"] == ()
    assert len(contract["variables_with_no_owner"]) == M["comparison_variables_with_no_owner"] == 0
    assert contract["respiratory_rate_owner"] == ra.LEGACY == "legacy_authority"
    assert scope["verdict"] == pd.SCOPE_DOCUMENTED_IN_THE_CONTRACT


def test_g3_the_gate_refuses_a_domain_that_names_the_respiratory_rate(scope):
    """El silencio del cuerpo de la concesión no es un hueco de permiso: el dominio es una lista de permiso que el
    código comprueba, y un dominio que nombre la FR se rechaza con el motivo concreto."""
    import runtime_pressure_grant as grant

    gate = scope["the_gate_refuses_a_domain_that_names_it"]
    assert gate["permitted"] is False
    assert gate["reason_is_the_domain"] is True
    assert grant.DOMAIN_NOT_PRESSURE in gate["reasons"]


def test_g4_the_coherence_check_is_not_the_scope_barrier_and_the_difference_is_declared(scope):
    """Un hallazgo del propio expediente, declarado sin exagerarlo: la comprobación de coherencia del dominio acepta un
    dominio que nombra la FR -- sólo exige que las tres presiones vayan juntas y que todo campo pedido tenga fila de
    dueño --. La barrera de alcance es la compuerta de la concesión, no ella, y no dice serlo."""
    row = scope["the_coherence_check_is_not_the_barrier"]
    assert row["accepts_a_domain_that_names_it"] is True
    assert scope["the_gate_refuses_a_domain_that_names_it"]["permitted"] is False


# -- 7 · TD-220: la contraprueba de reemplazo contra máximo -------------------------------------------------------------

def test_h1_the_premise_the_debt_recorded_is_measured_and_it_is_wrong(counterproof):
    """La deuda dice que «ninguna de las corridas certificadas» tiene un estado donde la cuenta del lactato sea la
    mayor. Medido: lo tiene en **425** de los 793 minutos con fisiología ácido-base, y en siete de las trece corridas
    que la declaran. La contraprueba no hay que inventarla."""
    # ADAPTADO el 2026-12-31 (TD-870): 488 -> 793 minutos con fisiología ácido-base (915 menos los 122 de las dos
    # corridas de GI, que no la declaran: el mismo hueco de antes), 439 -> 425 minutos con la cuenta del lactato por
    # delante, 47 -> 305 con la del ácido, y de 1 a 5 las corridas donde la del ácido es alguna vez la mayor. Las
    # cinco son las de ACS y la razón está medida: su exceso de lactato de llegada es 0, mientras que la referencia
    # fija de la Fase 2 que el adaptador devolvía antes de TD-597 declaraba 2,1. LA PREMISA DE LA DEUDA SIGUE SIENDO
    # FALSA, que es lo único que esta prueba afirma, y por más corridas que antes: la cuenta del lactato es la mayor
    # en 425 minutos certificados, y en esos 425 `derive` devuelve la del ácido y el máximo en 0 (medido aparte).
    assert counterproof["minutes_with_the_acid_base_physiology"] == M[
        "minutes_with_the_acid_base_physiology"] == 793
    assert counterproof["certified_minutes_where_the_lactate_account_is_the_greater"] == M[
        "certified_minutes_where_the_lactate_account_is_the_greater"] == 425
    assert counterproof["certified_minutes_where_the_acid_account_is_the_greater"] == M[
        "certified_minutes_where_the_acid_account_is_the_greater"] == 305
    assert counterproof["verdict"] == pd.THE_CORE_ADMITS_IT
    assert len(counterproof["runs_where_the_lactate_account_is_ever_the_greater"]) == 7
    assert len(counterproof["runs_where_the_acid_account_is_ever_the_greater"]) == M[
        "runs_where_the_acid_account_is_ever_the_greater"] == 5
    assert counterproof["runs_where_the_acid_account_is_ever_the_greater"] == (
        "acs/acs_52m_de_winter", "acs/acs_54m_inferior", "acs/acs_61m_posterior", "acs/acs_66f_nonst",
        "acs/acs_70f_left_main")


def test_h2_the_historical_route_is_impossible_by_construction_and_the_guarantee_is_rebuilt(counterproof, impossible):
    """La sonda histórica de `TD-220` **no** «dejó de alcanzarse»: su cruce es imposible por construcción.

    REESCRITA el 2026-12-31 (`TD-871`), y la garantía **no se retiró**: se reconstruyó por el otro lado, en
    `test_h2b`. Lo que esta prueba exige ahora es la demostración **formal** de la imposibilidad, que es lo que el
    mandato pide cuando la configuración anterior resulta imposible bajo el modelo actual.

    La identidad del propio núcleo, comprobada en los **305** minutos difíciles:

        cuenta del ácido - cuenta del lactato = S x (1 - exp(-impulso excitatorio / S))

    El lado derecho es cero **sólo** con impulso excitatorio cero y positivo con cualquier impulso positivo. La
    escalera declarada es multiplicativa (x 1/1,5), de modo que la carga ácida **nunca** llega a cero y el orden
    **nunca** se invierte, con cualquier número de pasos: converge a un empate por arriba, y un empate es exactamente
    donde un máximo y un reemplazo coinciden. No es el tamaño del paso ni el número de corridas.
    """
    assert counterproof["constructed_probe"] == {}, "el camino histórico no construye ninguna sonda hoy"
    assert counterproof["why_nothing_was_constructed"], "y la razón se publica, no se calla"
    assert impossible["hard_minutes_checked"] == M[
        "certified_minutes_where_the_acid_account_is_the_greater"] == 305
    assert impossible["largest_identity_residual"] < 1e-12, impossible["largest_identity_residual"]
    assert impossible["hard_minutes_where_the_five_premises_hold"] == M[
        "hard_minutes_where_the_five_premises_of_the_impossibility_hold"] == 305
    assert impossible["the_gap_is_zero_only_with_no_excitatory_drive"] is True
    assert impossible["the_declared_ladder_is_multiplicative_so_the_burden_never_reaches_zero"] is True
    assert impossible["the_limit_is_a_tie_and_a_tie_cannot_discriminate"] is True
    assert impossible["verdict"] == pd.HISTORICAL_ROUTE_IMPOSSIBLE
    # Y la cifra histórica se CONSERVA con su explicación, en vez de borrarse o reinterpretarse.
    assert M["steps_of_the_declared_ladder_the_counterproof_needed"] == 1
    assert M["the_minute_the_counterproof_was_built_on"] == 14


def test_h2a_the_identity_is_the_cores_own_and_not_a_fitted_curve(impossible):
    """La identidad se recalcula aquí, término a término y desde el núcleo, en el minuto histórico: no se cita."""
    from clinical_core import derived as dv

    runner, trajectory = pd._trajectory("acs", "acs_70f_left_main")
    anchors, profile = runner.anchors, runner.profile
    state = trajectory.states[pd.HISTORICAL_PROBE_MINUTE]
    low, acid, from_derive = pd._two_accounts(state, anchors, profile)
    composition = dv.respiratory_drive_composition(state, anchors, profile)
    saturation = float(profile.rr_drive_saturation)
    gap = saturation * (1.0 - math.exp(-float(composition.excitatory_drive) / saturation))
    assert acid > low, (acid, low)
    assert abs((acid - low) - gap) < 1e-12
    assert from_derive == acid, "en el sitio difícil un máximo y un reemplazo coinciden: por eso hace falta la sonda"
    # Las dos piezas del lado derecho, cada una del núcleo y ninguna elegida aquí.
    assert composition.excitatory_drive == profile.acid_to_drive_gain * state.aux.metabolic_acid_burden
    assert composition.hypoxaemic_drive == 0.0 and composition.availability == 1.0
    assert low == dv.intrinsic_respiratory_rate(anchors) == anchors.respiratory_rate
    # Y el paso de la escalera histórica, en el mismo minuto: baja la cuenta del ácido y NO cruza.
    lowering = tuple(value for value in shared._perturbations(state, pd.COUNTERPROOF_QUANTITY)
                     if value < float(getattr(state.aux, pd.COUNTERPROOF_QUANTITY)))
    assert lowering, "la escalera declarada sí ofrece un paso que baje la carga ácida"
    after = pd._two_accounts(shared._with(state, pd.COUNTERPROOF_QUANTITY, lowering[0]), anchors, profile)
    assert after[0] == low, "bajar la carga ácida no mueve la cuenta del lactato"
    assert low < after[1] < acid, "la baja acerca la cuenta del ácido a la del lactato y la deja por encima"


def test_h2b_the_rebuilt_probe_closes_every_hard_minute_from_the_lactate_side(lactate_side):
    """La contraprueba reconstruida, por el lado que el sitio difícil SÍ admite: subir la cantidad que **sólo** la
    cuenta del lactato lee.

    Cierra el cruce en los **305** minutos difíciles de las **5** corridas difíciles --la histórica lo cerraba en una
    corrida y un minuto--, y en las **434** comparaciones la cuenta del ácido queda **idéntica bit a bit**: `derive`
    devuelve el **mismo** número antes y después, mientras el máximo cambia. Eso es la proposición en su forma
    literal: `derive` descarta la cuenta del lactato aunque sea la mayor.
    """
    assert lactate_side["quantity"] == pd.LACTATE_SIDE_QUANTITY == "lactate_excess_mmol_l"
    assert lactate_side["hard_minutes_where_the_acid_account_dominates"] == M[
        "certified_minutes_where_the_acid_account_is_the_greater"] == 305
    assert lactate_side["hard_minutes_the_probe_closes"] == M[
        "hard_minutes_the_lactate_side_probe_closes"] == 305
    assert lactate_side["runs_with_a_hard_minute"] == M["runs_the_lactate_side_probe_closes"] == 5
    assert lactate_side["comparisons_of_the_acid_account"] == M[
        "comparisons_of_the_acid_account_under_the_lactate_side_probe"] == 434
    assert lactate_side["comparisons_where_the_probe_moved_the_acid_account"] == M[
        "comparisons_where_the_lactate_side_probe_moved_the_acid_account"] == 0
    assert lactate_side["ladder_steps"]["most"] == M["ladder_steps_the_lactate_side_probe_needs_at_most"] == 4
    assert set(lactate_side["derive_verdicts"]) == {pd.DISTINGUISHES}
    assert lactate_side["verdict"] == pd.DISTINGUISHES_EVERYWHERE
    for key, row in lactate_side["per_case"].items():
        assert row["refusals"] == (), (key, row["refusals"])
        assert row["hard_minutes_the_probe_closes"] == row["hard_minutes_where_the_acid_account_dominates"], key
        assert row["verdict"] == pd.DISTINGUISHES_EVERYWHERE, key


def test_h2c_the_rebuilt_probe_is_measured_in_the_same_minute_as_the_historical_one(lactate_side):
    """Y en el **mismo** minuto de la sonda histórica, para que la comparación de fuerza no sea en un sitio más cómodo:
    minuto 14 de `acs/acs_70f_left_main`, tres pasos, la cuenta del ácido intacta y `derive` en ella."""
    row = lactate_side["at_the_historical_minute"]
    assert row is not None and "refused" not in row, row
    assert row["minute"] == pd.HISTORICAL_PROBE_MINUTE == M["the_minute_the_counterproof_was_built_on"] == 14
    assert row["steps_of_the_declared_ladder"] == M[
        "ladder_steps_the_lactate_side_probe_needs_at_the_historical_minute"] == 3
    assert row["before"]["acid_account"] > row["before"]["lactate_account"]
    assert row["after"]["lactate_account"] > row["after"]["acid_account"]
    assert row["after"]["acid_account"] == row["before"]["acid_account"], "la cuenta del ácido no se tocó"
    assert row["after"]["derive"] == row["after"]["acid_account"]
    assert row["after"]["the_maximum_would_be"] == row["after"]["lactate_account"]
    assert row["comparisons_where_the_probe_moved_the_acid_account"] == 0
    assert row["derive"]["verdict"] == pd.DISTINGUISHES
    # La escalera, paso a paso: la del lactato sube monótona y la del ácido no se mueve en ninguno.
    rungs = row["the_ladder"]
    assert len(rungs) == 3
    assert [rung["lactate_account"] for rung in rungs] == sorted(rung["lactate_account"] for rung in rungs)
    assert {rung["acid_account"] for rung in rungs} == {row["before"]["acid_account"]}


def test_h2d_the_negative_control_a_maximum_rule_fails_the_same_judgement(lactate_side):
    """El control negativo, y es el **mismo** juicio: si `derive` fuera un máximo, esta contraprueba fallaría.

    `_maximum_rule` recibe exactamente el juicio que `derive` pasa, en los mismos minutos sondeados, y lo **reprueba**
    en sus dos preguntas decisivas: no devuelve la cuenta del ácido y sí es el máximo. Las tres preguntas sobre la
    sonda las pasa igual, que es justo lo que hace de éste un control y no otra prueba: lo único que separa a las dos
    reglas es lo que devuelven.
    """
    assert set(lactate_side["a_maximum_rule_verdicts"]) == {pd.DOES_NOT_DISTINGUISH}
    assert pd.DISTINGUISHES not in lactate_side["a_maximum_rule_verdicts"]
    for key, row in lactate_side["probes"].items():
        good, bad = row["derive"], row["a_maximum_rule"]
        assert good["verdict"] == pd.DISTINGUISHES, key
        assert bad["verdict"] == pd.DOES_NOT_DISTINGUISH, key
        assert bad["the_rule_returns_the_acid_account"] is False, key
        assert bad["the_rule_is_not_the_maximum"] is False, key
        for question in ("the_acid_account_was_the_greater_before", "the_lactate_account_is_the_greater_after",
                         "the_probe_left_the_acid_account_bit_identical"):
            assert good[question] is bad[question] is True, (key, question)
    # Y la regla alternativa se declara aquí, nunca en el núcleo.
    assert pd._maximum_rule(2.0, 1.0) == 2.0 and pd._maximum_rule(1.0, 2.0) == 2.0
    source = pathlib.Path(pd.__file__).read_text(encoding="utf-8")
    assert "_maximum_rule" in source and pd.EDITS_THE_CORE is False


def test_h2e_the_probe_has_its_independent_controls(lactate_side):
    """Los controles independientes de la sonda, cada uno capaz de invalidarla por su cuenta:

    * **sin la sonda no cruza**: en el minuto de origen la cuenta del ácido es la mayor (lo exige el propio juicio);
    * **el que debe estarse quieto**: la glucosa, que ninguna de las dos cuentas lee, movida **en el estado ya
      sondeado**: no mueve ninguna de las dos ni reordena;
    * **el espejo**: la carga ácida mueve **sólo** la otra cuenta y deja la del lactato idéntica bit a bit, de modo que
      las dos cuentas leen entradas disjuntas y cada sonda mueve exactamente una;
    * **el de dominio**: el núcleo **rechaza** un valor negativo de la cantidad sondeada, así que no es un campo libre.
    """
    assert lactate_side["runs_where_the_discrimination_control_stayed_quiet"] == 5
    assert lactate_side["runs_where_the_mirror_control_moved_only_the_other_account"] == 5
    assert lactate_side["runs_where_the_core_refuses_a_negative_value"] == 5
    assert pd.LACTATE_SIDE_DISCRIMINATION_CONTROL == pd.DISCRIMINATION_CONTROL == "glucose"
    assert pd.LACTATE_SIDE_MIRROR_CONTROL == pd.COUNTERPROOF_QUANTITY == "metabolic_acid_burden"
    for key, row in lactate_side["controls"].items():
        assert row["the_discrimination_control_left_both_accounts_untouched"] is True, key
        assert row["the_discrimination_control_reordered_the_accounts"] is False, key
        assert row["the_mirror_control"] == {"the_lactate_account_is_bit_identical": True,
                                             "the_acid_account_moved": True}, key
        assert row["the_core_refuses_a_negative_value_of_the_probed_quantity"] == "CoreInvariantError", key
    for row in lactate_side["probes"].values():
        assert row["derive"]["the_acid_account_was_the_greater_before"] is True


def test_h2f_the_rebuilt_probe_is_stronger_and_the_guarantee_was_not_removed(lactate_side, counterproof):
    """La comparación de fuerza, con la medición al lado y sin adjetivos sueltos.

    **Más fuerte**, en cuatro cuentas medidas: cobertura 305/305 minutos y 5/5 corridas contra 1 y 1; separación con la
    cuenta devuelta **idéntica bit a bit** en 434 de 434 comparaciones, que es invariancia y no sólo «la otra no se
    movió»; dirección, subiendo la cuenta que `derive` descarta en vez de bajar la que devuelve; y procedencia, sin
    depender del exceso de lactato de llegada 2,1 de la referencia fija que `TD-597` retiró. Lo único que cuesta más es
    la magnitud: hasta 4 pasos contra 1.
    """
    assert lactate_side["strength"] == pd.STRONGER_THAN_THE_HISTORICAL_PROBE
    assert lactate_side["the_guarantee_was_not_removed"] is True
    assert lactate_side["and_the_historical_route"] == pd.HISTORICAL_ROUTE_IMPOSSIBLE
    assert "cobertura" in lactate_side["why_it_is_stronger"]
    assert lactate_side["what_it_costs_more"]
    # La mitad que ya estaba en las corridas certificadas no se tocó: sigue siendo la primera mitad de la contraprueba.
    assert counterproof["certified_minutes_where_the_lactate_account_is_the_greater"] == 425
    assert counterproof["verdict"] == pd.THE_CORE_ADMITS_IT


def test_h3_the_probe_is_specific_to_the_quantity_only_one_account_reads():
    """Los dos controles de esta compuerta, en el mismo minuto que la sonda usó:

    * **el que debe disparar** es la propia carga ácida, y ya disparó en `test_h2`: un paso bastó para invertir el
      orden de las dos cuentas;
    * **el de discriminación** es la glucosa, una cantidad común que la cuenta del ácido no lee. Si moviera alguna de
      las dos cuentas -- o invirtiera su orden --, la sonda no sería específica y el resultado de `test_h2` no diría
      nada sobre la carga ácida.
    """
    import test_shared_coordinates_analysis as shared

    runner, trajectory = pd._trajectory("acs", "acs_70f_left_main")
    anchors, profile = runner.anchors, runner.profile
    moved, reordered, checked = 0, 0, 0
    for state in trajectory.states:
        before = pd._two_accounts(state, anchors, profile)
        for value in shared._perturbations(state, pd.DISCRIMINATION_CONTROL):
            after = pd._two_accounts(shared._with(state, pd.DISCRIMINATION_CONTROL, value), anchors, profile)
            checked += 1
            if after[:2] != before[:2]:
                moved += 1
            if (before[0] - before[1]) * (after[0] - after[1]) < 0:
                reordered += 1
            break
    assert checked == 61, checked
    assert (moved, reordered) == (0, 0), "la glucosa movió o reordenó las dos cuentas: la sonda no es específica"


# -- 8 · El informe, devuelto y no escrito ------------------------------------------------------------------------------

def test_i1_the_report_is_returned_and_not_written():
    text = pd.report()
    assert pd.OPEN_FOR_FACULTY_DECISION in text
    assert pd.THE_TWO_AGREE in text or "difieren" in text
    assert pd.SCOPE_DOCUMENTED_IN_THE_CONTRACT in text


def test_i2_the_previous_cycles_measurements_are_reused_and_not_rebuilt():
    """Ni la gráfica de alcance, ni las dos primeras definiciones, ni el trasplante ácido-base se rehacen: se citan."""
    source = pathlib.Path(pd.__file__).read_text(encoding="utf-8")
    assert "ss.three_quantities(" in source
    assert "ss.gi_acid_base_consequences(" in source
    assert "ss.live_grant_coverage(" in source
    assert "sc._perturbations(" in source and "sc._with(" in source
    assert pd.ONE_DEGREE_OF_FREEDOM is ss.ONE_DEGREE_OF_FREEDOM
    assert pd.CHANNELS[:2] == ss.CHANNELS
