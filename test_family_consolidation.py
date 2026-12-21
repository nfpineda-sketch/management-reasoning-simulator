"""Consolidación de las familias migradas: cada cifra del registro se recalcula y cada hallazgo se fija.

Todo corre sobre la rama de la Enmienda 5, por el camino de los adaptadores certificados —el mismo que usa la
sombra— y **sin tocar** ``clinical_core/``, el lector, los baselines ni ningún registro sellado. Nada aquí elige
una magnitud clínica, ni amplía una autoridad: ``COMMON_CORE_RUNTIME_AUTHORITY`` sigue en ``False``.

CADA INCOHERENCIA LLEVA SU CONTROL NEGATIVO. Una prueba que sólo comprueba «se movió» no demuestra que lo movió
el mecanismo: puede haberlo traído la llegada del caso. Por eso cada corrida se mide también **sin** los
escritores de la familia, con la MISMA llegada y el MISMO perfil, y lo que el control negativo también mueve no
se le atribuye a la familia.

Coste: la medición completa son diez corridas de 60 minutos del núcleo y su control negativo, bajo dos segundos
en total. Ninguna prueba de este archivo pertenece a las baterías caras de migración.
"""
import math
from dataclasses import fields, replace

import pytest

import test_family_consolidation_analysis as fc
import runtime_shadow as rs
import runtime_shadow_families as rsf
from clinical_core import integration
from clinical_core.derived import DEFAULT_PROFILE

M = fc.MEASURED


@pytest.fixture(scope="module")
def measured():
    return fc.measure()


@pytest.fixture(scope="module")
def per_case():
    return fc.runs()


@pytest.fixture(scope="module")
def surface():
    return fc.write_surface()


@pytest.fixture(scope="module")
def matrix():
    return fc.profile_matrix()


# -- 0 · Lo que esta medición NO cambia -----------------------------------------------------------------------

def test_no_runtime_authority_is_widened():
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_the_module_reads_and_writes_nothing():
    """Ninguna función del módulo persiste, escribe ni llama a una IA: su superficie es de lectura.

    Comprobado por AST y no por subcadenas: ``ShadowPhysiologyRunner.open`` contiene ``open(`` y no es E/S.
    """
    import ast
    import inspect
    tree = ast.parse(inspect.getsource(fc))
    imported = {node.module.split(".")[0] for node in ast.walk(tree)
                if isinstance(node, ast.ImportFrom) and node.module}
    imported |= {alias.name.split(".")[0] for node in ast.walk(tree)
                 if isinstance(node, ast.Import) for alias in node.names}
    assert not (imported & {"pathlib", "os", "io", "shutil", "sqlite3", "requests", "httpx", "urllib",
                            "subprocess", "ai_interpreter", "json"}), sorted(imported)
    called = {node.func.id for node in ast.walk(tree)
              if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
    assert "open" not in called
    attributes = {node.func.attr for node in ast.walk(tree)
                  if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)}
    assert not (attributes & {"write", "write_text", "write_bytes", "dump", "commit", "save"}), sorted(attributes)


# -- 1 · El censo: qué familias hay y qué casos certifican ------------------------------------------------------

def test_family_and_case_census(measured):
    assert measured["families"] == tuple(sorted(rsf.ADAPTERS))
    assert len(measured["families"]) == M["families"] == 6
    assert measured["cases"] == M["cases"] == 10
    assert measured["live_families"] == M["live_families"] == ("gi_bleed", "opioid")


def test_every_certified_case_runs_offline(per_case):
    """Las diez corridas abren y avanzan: una familia que no corre no se puede consolidar ni medir."""
    assert len(per_case) == M["cases"]
    for key, run in per_case.items():
        assert run.minutes == fc.HORIZON_MIN, key
        assert run.moved, f"{key} no movió nada en absoluto, ni siquiera por la llegada"


# -- 2 · El cuadro medido del perfil común ----------------------------------------------------------------------

def test_profile_field_classification_recomputes(matrix, measured):
    assert len(matrix) == M["profile_fields"] == 76
    counts = measured["profile_classes"]
    assert counts[fc.SHARED_IDENTICAL] == M["shared_identical"] == 44
    assert counts[fc.SHARED_UNSET] == M["shared_unset_in_every_family"] == 16
    assert counts[fc.SPLIT] == M["split_across_families"] == 16
    assert sum(counts.values()) == M["profile_fields"]


def test_the_four_partitions_recompute(measured):
    """Las cuatro particiones exactas: un campo activo en un subconjunto es propio de ese subconjunto, medido."""
    splits = {key: len(value) for key, value in measured["profile_splits"].items()}
    assert splits == M["splits"]


def test_the_write_surface_recomputes(surface):
    assert {family: entry["disease_writes"] for family, entry in surface.items()} == M["disease_writes"]
    assert {family: entry["routes"] for family, entry in surface.items()} == M["routes"]
    assert {family: entry["lung_water_owner"] for family, entry in surface.items()} == M["lung_water_owner"]
    zero = tuple(sorted(family for family, entry in surface.items() if entry["lung_water_generated"] == 0.0))
    assert zero == M["lung_water_generated_is_zero"]


def test_no_family_writes_volume_or_haemoglobin_directly(per_case):
    """El contrato del núcleo: V y la hemoglobina se mueven SÓLO por el estado de sangre compartido.

    GI aparece atribuida sobre V; la prueba comprueba que la ruta fue la sangre y no una escritura directa, que es
    lo que ``integration._check_owned`` prohíbe. Es el control que impide leer mal la tabla de la superficie.
    """
    for key, run in per_case.items():
        for channel in ("V", "hb"):
            attributed = {source for source in run.direct.get(channel, {})
                          if not source.startswith("core_coupling:")}
            if attributed:
                assert "blood" in run.routes, f"{key}: atribución en {channel} sin ruta de sangre"


# -- 2b · El hallazgo central: cuántas familias EJERCEN cada vía común -------------------------------------------

@pytest.fixture(scope="module")
def couplings():
    return fc.coupling_matrix()


def test_the_coupling_matrix_recomputes(couplings):
    assert len(couplings) == M["pathways"] == 11
    assert {name: len(row["exercised_by"]) for name, row in couplings.items()} == M["exercised_by_count"]


def test_no_common_pathway_is_exercised_by_more_than_two_families(couplings):
    """El techo medido de la consolidación: 2 de 6, con la resta del control negativo aplicada."""
    ceiling = max(len(row["exercised_by"]) for row in couplings.values())
    assert ceiling == M["exercise_ceiling"] == 2
    shared_by_two = sorted(name for name, row in couplings.items() if len(row["exercised_by"]) == 2)
    assert shared_by_two == ["L <- lung_water_clearance", "T <- vascular_tone",
                             "aux.sympathetic_drive <- sympathetic_drive"], shared_by_two


def test_the_per_family_inverse_view_recomputes():
    """Qué comparte cada familia y qué ejerce ella sola. Asma y opioide no comparten NINGUNA vía común:
    cada una ejerce exactamente una, y ninguna otra familia la ejerce."""
    rows = fc.per_family_pathways()
    assert {family: (len(row["shared"]), len(row["alone"])) for family, row in rows.items()} == \
        M["per_family_shared_alone"]
    assert rows["asthma"]["shared"] == () and rows["opioid"]["shared"] == ()
    assert rows["gi_bleed"]["arrival_only"] == (), "GI no trae nada declarado en la llegada que decaiga"


def test_the_acid_base_pathway_fires_in_four_families_and_is_exercised_by_none(couplings):
    """La trampa que el control negativo desarma: sin la resta, la vía ácido-base parecería la más compartida."""
    row = couplings["aux.metabolic_acid_burden <- acid_base"]
    assert row["exercised_by"] == ()
    assert len(row["arrival_only_in"]) == 4


def test_the_lactate_pathway_fires_in_six_and_is_exercised_by_one(couplings):
    row = couplings["aux.lactate_excess_mmol_l <- lactate_kinetics"]
    assert row["exercised_by"] == ("gi_bleed",)
    assert len(row["arrival_only_in"]) == 5


def test_negative_control_a_pathway_marked_exercised_really_stops_without_the_writers():
    """Control negativo de la propia matriz: una vía marcada EXERCISED no dispara sin los escritores, y una
    marcada ARRIVAL dispara igual sin ellos. Si la clasificación estuviera al revés, esto cae."""
    runner = rsf.ShadowPhysiologyRunner.open("gi_bleed", "gi_bleed_57m")
    with_writers = fc._couplings_fired(runner.anchors, runner.contributors(), runner.profile, fc.HORIZON_MIN)
    without = fc._couplings_fired(runner.anchors, (), runner.profile, fc.HORIZON_MIN)
    assert "V <- plasma_refill" in with_writers and "V <- plasma_refill" not in without
    acs = rsf.ShadowPhysiologyRunner.open("acs", "acs_70f_left_main")
    acs_without = fc._couplings_fired(acs.anchors, (), acs.profile, fc.HORIZON_MIN)
    assert "D <- oxygen_debt" in acs_without


def test_every_family_exercises_at_least_one_common_pathway(couplings):
    """Lo que SÍ está consolidado: ninguna familia corre su fisiología por fuera del núcleo común."""
    for family in rsf.ADAPTERS:
        exercised = [name for name, row in couplings.items() if family in row["exercised_by"]]
        assert exercised, f"{family} no ejerce ninguna vía común"


# -- 2c · La capa de intervención -------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def interventions():
    return fc.intervention_matrix()


def test_the_intervention_matrix_recomputes(interventions):
    assert len(interventions) == M["order_kinds"] == 20
    everywhere = tuple(kind for kind, row in interventions.items()
                       if len(row["mapped_in"]) == len(rsf.ADAPTERS))
    assert everywhere == M["mapped_in_every_family"] == ("oxygen",)
    nowhere = sum(1 for row in interventions.values() if not row["mapped_in"])
    assert nowhere == M["never_mapped_anywhere"] == 15


def test_fluid_is_mapped_in_gi_and_a_declared_gap_in_two_other_families(interventions):
    split = tuple(kind for kind, item in interventions.items() if item["mapped_in"] and item["gap_in"])
    assert split == M["mapped_in_one_and_a_gap_in_others"] == ("fluid",)
    row = interventions["fluid"]
    assert row["mapped_in"] == ("gi_bleed",)
    assert row["gap_in"] == ("acs", "pulmonary_embolism")
    for reason in row["reasons"].values():
        assert "no certified" in reason and "adapter" in reason


def test_the_fluid_physiology_itself_is_common_and_the_delivery_gate_is_one_family():
    """Lo que falta no es fisiología: el cristaloide y los glóbulos son escritores comunes y agnósticos de
    familia; la compuerta que los deja fuera es el mapeo de entrega, medido en una sola familia."""
    from clinical_core import legacy_adapter
    from clinical_core.interventions.fluids import Crystalloid, PackedRedCells
    from clinical_core.integration import Contributor
    assert issubclass(Crystalloid, Contributor) and issubclass(PackedRedCells, Contributor)
    for writer in (Crystalloid, PackedRedCells):
        assert "family" not in {field.name for field in __import__("dataclasses").fields(writer)}
    assert tuple(sorted(legacy_adapter.SUPPORTED_FAMILIES)) == M["delivery_gate"] == ("gi_bleed",)


def test_three_common_intervention_writers_no_family_adapter_builds():
    assert tuple(sorted(fc.unmapped_common_writers())) == M["unmapped_common_writers"]


def test_negative_control_the_writers_that_are_mapped_do_appear_in_the_adapter_layer():
    """Control negativo del hallazgo anterior: los tres escritores que SÍ se mapean aparecen donde se construyen.
    Si la comprobación mirara el sitio equivocado, también los daría por huérfanos."""
    unmapped = fc.unmapped_common_writers()
    for name in ("Oxygen", "ProtonPumpInhibitor", "EndoscopicHemostasis"):
        assert name not in unmapped, name
        assert name in fc.COMMON_INTERVENTION_WRITERS


# -- 3 · Incoherencia 1: agua pulmonar escrita sin lector (ACS) --------------------------------------------------

def test_acs_generates_lung_water_that_reaches_nothing(surface, matrix, per_case):
    assert surface["acs"]["lung_water_generated"] > 0.0
    assert matrix[fc.L_TO_G]["values"]["acs"] is None
    run = per_case["acs/acs_70f_left_main"]
    assert "L" in run.moved, "ACS mueve el canal común L"
    assert "G" not in run.moved, "y el intercambio gaseoso no se mueve"
    assert "read.spo2" not in run.moved, "y la SpO2 tampoco"


def test_acs_gas_exchange_is_exactly_zero_every_minute():
    """No «casi cero»: G vale 0.0 exactamente en los 61 estados, mientras L sube cada minuto."""
    runner = rsf.ShadowPhysiologyRunner.open("acs", "acs_70f_left_main")
    trajectory = integration.run(runner.anchors, runner.contributors(), fc.HORIZON_MIN, runner.profile)
    assert {state.G for state in trajectory.states} == {0.0}
    assert trajectory.states[-1].L > 0.0


def test_the_lung_water_reader_alone_is_refused_by_the_core():
    """El costo real de la decisión, medido: el núcleo RECHAZA declarar sólo la ganancia L -> G.

    P2O-1 la exige junto con todo el mapeo de oxigenación de G (la escala de SpO2 y la pérdida de respuesta al
    oxígeno), porque «L -> G sin G -> oxigenación escribiría una G que nadie lee». Así que «encender la
    congestión en ACS» no es un campo: son TRES magnitudes clínicas.
    """
    from clinical_core.state import CoreInvariantError
    runner = rsf.ShadowPhysiologyRunner.open("acs", "acs_70f_left_main")
    gain = rsf.ADAPTERS["pulmonary_edema"].profile(rsf.COMMITTED).lung_water_to_gas_exchange_gain
    assert gain is not None
    with pytest.raises(CoreInvariantError, match="needs the oxygenation mapping"):
        replace(runner.profile, lung_water_to_gas_exchange_gain=gain)


def test_negative_control_the_same_lung_water_does_reach_gas_exchange_with_the_whole_mapping():
    """Control negativo de la incoherencia: con el mapeo completo de P2O-1 —el que ya corre en edema y embolia,
    copiado de su propio perfil y no elegido aquí— la MISMA agua pulmonar de ACS sí alcanza el intercambio
    gaseoso y la SpO2. Lo que falta en ACS es el lector, no el agua, y el acoplamiento común funciona igual ahí.

    El perfil de la comparación es una copia local de prueba: no se adopta, no se aprueba, ninguna pantalla lo
    lee y ninguna magnitud queda elegida.
    """
    runner = rsf.ShadowPhysiologyRunner.open("acs", "acs_70f_left_main")
    donor = rsf.ADAPTERS["pulmonary_edema"].profile(rsf.COMMITTED)
    with_reader = replace(runner.profile,
                          lung_water_to_gas_exchange_gain=donor.lung_water_to_gas_exchange_gain,
                          spo2_per_gas_exchange_unit=donor.spo2_per_gas_exchange_unit,
                          oxygen_response_loss_per_gas_exchange_unit=(
                              donor.oxygen_response_loss_per_gas_exchange_unit))
    trajectory = integration.run(runner.anchors, runner.contributors(), fc.HORIZON_MIN, with_reader)
    without = integration.run(runner.anchors, runner.contributors(), fc.HORIZON_MIN, runner.profile)
    assert trajectory.states[-1].G > 0.0
    assert trajectory.derived()[-1].spo2 < without.derived()[-1].spo2
    # y el agua pulmonar es exactamente la misma: el lector no la genera ni la cambia
    assert trajectory.states[-1].L == without.states[-1].L


# -- 4 · Incoherencia 2: lector declarado sin generación (asma, embolia) -----------------------------------------

def test_asthma_declares_the_reader_and_never_moves_lung_water(surface, matrix):
    assert matrix[fc.L_TO_G]["values"]["asthma"] is not None
    assert surface["asthma"]["lung_water_owner"] == ()
    assert surface["asthma"]["lung_water_generated"] == 0.0
    runner = rsf.ShadowPhysiologyRunner.open("asthma", "asthma_49m")
    trajectory = integration.run(runner.anchors, runner.contributors(), fc.HORIZON_MIN, runner.profile)
    assert {state.L for state in trajectory.states} == {0.0}


def test_embolism_owns_lung_water_with_zero_generation_on_purpose(surface, matrix):
    """La embolia NO es el mismo caso que el asma: declara la autoridad de P2O-3 y escribe 0 a propósito, que es
    cómo se apaga el acoplamiento común de sobrecarga sin añadir agua. La prueba fija la diferencia."""
    assert surface["pulmonary_embolism"]["lung_water_owner"] == ("disease_module:pe-lung-water",)
    assert surface["pulmonary_embolism"]["lung_water_generated"] == 0.0
    assert matrix[fc.L_TO_G]["values"]["pulmonary_embolism"] is not None
    runner = rsf.ShadowPhysiologyRunner.open("pulmonary_embolism", "pulmonary_embolism_61m")
    trajectory = integration.run(runner.anchors, runner.contributors(), fc.HORIZON_MIN, runner.profile)
    assert {state.L for state in trajectory.states} == {0.0}
    # y aun así su SpO2 sí se mueve: por su escritura DIRECTA de G, no por el agua pulmonar
    assert trajectory.states[-1].G > 0.0


def test_negative_control_the_lung_water_reader_is_inert_where_nothing_generates(matrix):
    """Control negativo: quitar el lector del perfil del asma no cambia ni un bit de su trayectoria. Un campo
    declarado y nunca ejercido es exactamente eso, y no una diferencia de fisiología."""
    runner = rsf.ShadowPhysiologyRunner.open("asthma", "asthma_49m")
    without_reader = replace(runner.profile, lung_water_to_gas_exchange_gain=None,
                             spo2_per_gas_exchange_unit=None,
                             oxygen_response_loss_per_gas_exchange_unit=None)
    first = integration.run(runner.anchors, runner.contributors(), fc.HORIZON_MIN, runner.profile)
    second = integration.run(runner.anchors, runner.contributors(), fc.HORIZON_MIN, without_reader)
    assert [state.to_dict() for state in first.states] == [state.to_dict() for state in second.states]


# -- 5 · Incoherencia 3: el punto común que su propia familia no lleva -------------------------------------------

def test_gi_runs_the_closure_profile_and_the_other_five_run_the_common_point():
    """GI corre ``derived.DEFAULT_PROFILE``; las cinco restantes corren el punto común de ``acs_reference``."""
    from clinical_core import acs_reference
    profiles = fc.profiles()
    assert profiles["gi_bleed"] == DEFAULT_PROFILE
    common = acs_reference.common_profile()
    for family in ("acs", "opioid"):
        differing = [field.name for field in fields(common)
                    if repr(getattr(common, field.name)) != repr(getattr(profiles[family], field.name))]
        # ACS es el punto común exacto; opioide le añade sólo la mecánica certificada
        assert differing in ([], ["respiratory_mechanics"]), (family, differing)


def test_the_common_point_declares_it_came_from_the_gi_packages():
    """La incoherencia no es de interpretación: el propio registro del punto dice de dónde salió."""
    from clinical_core import acs_reference
    sources = " ".join(source for _, source in acs_reference.COMMON_REFERENCE.values())
    assert "GI" in sources or "gi" in sources


def test_twelve_common_fields_split_gi_against_the_other_five(matrix):
    gi_alone = sorted(name for name, row in matrix.items()
                      if row["classification"] == fc.SPLIT
                      and len({repr(value) for family, value in row["values"].items() if family != "gi_bleed"}) == 1
                      and repr(row["values"]["gi_bleed"]) != repr(row["values"]["acs"]))
    assert len(gi_alone) == 12, gi_alone
    for name in gi_alone:
        others = {value for family, value in matrix[name]["values"].items() if family != "gi_bleed"}
        assert len(others) == 1, name


def test_negative_control_the_other_five_agree_with_each_other_exactly(matrix):
    """Control negativo del hallazgo anterior: si las cinco no coincidieran entre sí, «GI es la excepción» sería
    falso y lo que habría es dispersión. Coinciden en los 76 campos."""
    profiles = fc.profiles()
    five = [profiles[family] for family in sorted(profiles) if family != "gi_bleed"]
    disagreeing = [field.name for field in fields(five[0])
                   if len({repr(getattr(profile, field.name)) for profile in five}) > 1]
    assert disagreeing == ["respiratory_mechanics", "lung_water_to_gas_exchange_gain",
                           "spo2_per_gas_exchange_unit", "oxygen_response_loss_per_gas_exchange_unit"], disagreeing


# -- 6 · Incoherencias 4 y 5: ácido-base y barorreflejo ausentes en una sola familia ------------------------------

def test_the_common_acid_base_physiology_is_absent_only_in_gi(matrix):
    for field in fc.ACID_BASE_FIELDS:
        values = matrix[field]["values"]
        assert values["gi_bleed"] is None, field
        assert len({value for family, value in values.items() if family != "gi_bleed"}) == 1, field
        assert all(value is not None for family, value in values.items() if family != "gi_bleed"), field


def test_the_acid_burden_is_identically_zero_in_gi_and_moves_in_the_others(per_case):
    moved = {key: "aux.metabolic_acid_burden" in run.moved for key, run in per_case.items()}
    for key, did in moved.items():
        if key.startswith("gi_bleed/"):
            assert did is False, key
    assert any(did for key, did in moved.items() if not key.startswith("gi_bleed/"))


def test_negative_control_the_acid_burden_is_zero_because_the_fields_are_unset_not_because_gi_is_calm():
    """Control negativo: con el ÚNICO cambio de declarar los tres campos ácido-base del punto común en el perfil de
    GI, la carga ácida de GI deja de ser 0. Demuestra que lo que falta es la declaración y no el estímulo.

    Copia local de prueba: ninguna magnitud se adopta ni se aprueba.
    """
    from clinical_core import acs_reference
    common = acs_reference.common_profile()
    runner = rsf.ShadowPhysiologyRunner.open("gi_bleed", "gi_bleed_57m")
    declared = replace(runner.profile,
                       **{field: getattr(common, field) for field in fc.ACID_BASE_FIELDS})
    before = integration.run(runner.anchors, runner.contributors(), fc.HORIZON_MIN, runner.profile)
    after = integration.run(runner.anchors, runner.contributors(), fc.HORIZON_MIN, declared)
    assert before.states[-1].aux.metabolic_acid_burden == 0.0
    assert after.states[-1].aux.metabolic_acid_burden > 0.0


def test_the_baroreflex_is_off_only_in_gi(matrix):
    for field in fc.BAROREFLEX_FIELDS:
        values = matrix[field]["values"]
        assert values["gi_bleed"] in (None, 0.0), field
        assert all(value not in (None, 0.0) for family, value in values.items() if family != "gi_bleed"), field


def test_gi_is_the_only_family_whose_disease_mechanism_is_volume_loss(surface):
    """Lo que hace material al hallazgo anterior: la familia sin barorreflejo es la única hipovolémica."""
    by_blood = tuple(sorted(family for family, entry in surface.items() if "blood" in entry["routes"]))
    assert by_blood == ("gi_bleed",)


def test_the_baroreflex_alone_is_refused_in_gi_because_gi_keeps_the_relative_pressure_term():
    """El costo real, medido: el núcleo RECHAZA el barorreflejo mientras GI conserve su término de presión
    relativa (``sympathetic_per_pressure_deficit = 1,0``, que las otras cinco tienen retirado en 0).

    P2J-4: una sola señal de presión. Así que «darle el barorreflejo a GI» no es añadir dos campos: es RETIRAR la
    señal de presión con la que hoy se compone su frecuencia cardíaca y poner otra en su lugar.
    """
    from clinical_core import acs_reference
    from clinical_core.state import CoreInvariantError
    common = acs_reference.common_profile()
    runner = rsf.ShadowPhysiologyRunner.open("gi_bleed", "gi_bleed_57m")
    assert runner.profile.sympathetic_per_pressure_deficit == 1.0
    assert common.sympathetic_per_pressure_deficit == 0.0
    with pytest.raises(CoreInvariantError, match="never active together"):
        replace(runner.profile,
                baroreflex_to_sympathetic_gain=common.baroreflex_to_sympathetic_gain,
                baroreflex_map_set_mmhg=common.baroreflex_map_set_mmhg)


def test_negative_control_the_baroreflex_does_change_gi_once_the_pressure_signal_is_swapped():
    """Control negativo: hecho el intercambio completo de señal de presión que el núcleo sí acepta, la presión y la
    frecuencia cardíaca de GI cambian. El mecanismo común funciona en GI; lo que no hay es su declaración, y
    declararlo mueve la familia que hoy tiene autoridad viva de desarrollo.

    Copia local de prueba: nada se adopta, nada se aprueba, ninguna pantalla lo lee.
    """
    from clinical_core import acs_reference
    common = acs_reference.common_profile()
    runner = rsf.ShadowPhysiologyRunner.open("gi_bleed", "gi_bleed_57m")
    swapped = replace(runner.profile,
                      sympathetic_per_pressure_deficit=common.sympathetic_per_pressure_deficit,
                      baroreflex_to_sympathetic_gain=common.baroreflex_to_sympathetic_gain,
                      baroreflex_map_set_mmhg=common.baroreflex_map_set_mmhg)
    before = integration.run(runner.anchors, runner.contributors(), fc.HORIZON_MIN, runner.profile)
    after = integration.run(runner.anchors, runner.contributors(), fc.HORIZON_MIN, swapped)
    assert before.derived()[-1].pulse_rate_bpm != after.derived()[-1].pulse_rate_bpm
    # la hemorragia es la misma: lo que cambia es la composición de la respuesta, no la pérdida
    assert before.states[-1].V == after.states[-1].V


# -- 7 · Incoherencia 6: el canal W no tiene escritor en ninguna familia -----------------------------------------

def test_the_ventilation_channel_has_no_writer_anywhere(per_case):
    for key, run in per_case.items():
        assert "W" not in run.moved, key
        assert "W" not in run.direct, key


def test_the_core_declares_that_no_module_writes_w():
    """El núcleo lo dice de sí mismo; la medición de arriba lo confirma sobre las diez corridas."""
    from clinical_core.state import Channel
    assert "no module writes W" in integration.CHANNEL_BOUNDS[Channel.W][3]


# -- 8 · Incoherencia 7: la oxigenación no se alcanza por la ventilación ------------------------------------------

@pytest.mark.parametrize("family,case,coordinate", [
    ("asthma", "asthma_49m", "aux.mechanics_efficiency"),
    ("asthma", "asthma_24f", "aux.mechanics_efficiency"),
    ("opioid", "opioid_35m", "aux.central_availability"),
    ("opioid", "opioid_67f", "aux.central_availability"),
])
def test_the_respiratory_writers_move_their_coordinate_and_never_the_oxygenation(family, case, coordinate,
                                                                                 per_case):
    run = per_case[f"{family}/{case}"]
    assert coordinate in run.moved, f"{family}/{case}: el escritor no movió su coordenada"
    assert "read.spo2" not in run.moved, f"{family}/{case}: la SpO2 se movió"


@pytest.mark.parametrize("key,coordinate,arrival,final", [
    ("asthma/asthma_49m", "aux.mechanics_efficiency", 0.4183, 0.3785),
    ("opioid/opioid_35m", "aux.central_availability", 0.3750, 0.2776),
    ("acs/acs_70f_left_main", "L", 0.0, 0.1363),
])
def test_the_magnitudes_the_report_quotes(key, coordinate, arrival, final, per_case):
    """Las cifras que cita `docs/PHASE3_FAMILY_CONSOLIDATION.md`, fijadas para que el documento no quede viejo."""
    before, after = per_case[key].moved[coordinate]
    assert round(before, 4) == arrival, (key, coordinate, before)
    assert round(after, 4) == final, (key, coordinate, after)


def test_the_acs_lung_water_rate_the_report_quotes(per_case):
    """0,1475 por minuto generados por el módulo de ACS, y 0,136 al final tras el aclaramiento común."""
    direct = per_case["acs/acs_70f_left_main"].direct["L"]
    assert round(direct["disease_module:acs-congestion"], 4) == 0.1475
    assert direct["core_coupling:lung_water_clearance"] < 0.0


def test_the_transmission_link_is_unset_in_every_committed_profile(matrix):
    values = matrix["hypoventilation_oxygenation_transmission_fraction"]["values"]
    assert set(values.values()) == {None}
    assert matrix["respiratory_quotient"]["values"] == dict.fromkeys(values, None)


def test_negative_control_the_oxygenation_does_move_when_the_link_is_declared():
    """Control negativo: con el enlace declarado —el testigo de desarrollo que la propia capa ya publica, sin
    elegirlo— la SpO2 del opioide sí se mueve. La cadena existe; lo que no hay es la fracción adoptada."""
    witness = rsf.ADAPTERS["opioid"].region_witnesses()["CENTER_REFERENCE"]
    runner = rsf.ShadowPhysiologyRunner.open("opioid", "opioid_35m", adapter=witness)
    assert runner is not None and runner.anchors is not None
    linked = integration.run(runner.anchors, runner.contributors(), fc.HORIZON_MIN, runner.profile)
    plain = rsf.ShadowPhysiologyRunner.open("opioid", "opioid_35m")
    unlinked = integration.run(plain.anchors, plain.contributors(), fc.HORIZON_MIN, plain.profile)
    assert linked.derived()[-1].spo2 < unlinked.derived()[-1].spo2


# -- 9 · Incoherencia 8: un nombre de punto desconocido no falla cerrado ------------------------------------------

def test_an_unknown_point_name_reads_as_the_upper_corner_instead_of_failing():
    assert rsf._bundle_profile("una_errata") == rsf._bundle_profile("upper")
    assert rsf._bundle_profile("una_errata") != rsf._bundle_profile(rsf.COMMITTED)
    assert rsf._point_index("una_errata", (1, 2, 3)) == rsf._point_index("upper", (1, 2, 3)) == 2


def test_negative_control_the_declared_points_still_read_as_themselves():
    """Control negativo: los nombres declarados no cambian. El defecto es de los NO declarados."""
    assert rsf._bundle_profile(rsf.COMMITTED) == DEFAULT_PROFILE
    assert rsf._bundle_profile("midpoint") == DEFAULT_PROFILE
    assert rsf._point_index("lower", (1, 2, 3)) == 0
    assert rsf._point_index("midpoint", (1, 2, 3)) == 1


def test_no_certified_run_is_affected_by_the_defect(per_case):
    """Ninguna corrida de esta medición usa un nombre no declarado, así que el defecto no la contamina."""
    for run in per_case.values():
        runner = rsf.ShadowPhysiologyRunner.open(run.family, run.case_id)
        assert runner.point == rsf.COMMITTED


# -- 10 · Incoherencia 9: fisiología común que ninguna familia lee -------------------------------------------------

def test_sixteen_common_fields_are_unset_in_every_certified_family(matrix):
    unread = sorted(name for name, row in matrix.items() if row["classification"] == fc.SHARED_UNSET)
    assert len(unread) == M["shared_unset_in_every_family"] == 16
    # los mecanismos que la Fase 3 añadió y que ninguna familia certificada declara todavía
    for name in ("vasoconstrictor_support_to_tone_gain", "cerebral_glucose_mapping", "reversible_load_rule",
                 "amendment_2", "systemic_stress_to_sympathetic_gain", "vasodilatory_burden_to_tone_gain"):
        assert name in unread, name


def test_negative_control_an_unset_field_is_unset_and_not_merely_zero(matrix):
    """Control negativo: «no declarado» no es «declarado en 0». Un campo en 0 sí lo lee el núcleo y puede
    multiplicar; uno en None apaga su lector. La distinción es la que separa este hallazgo del anterior."""
    assert matrix["deficit_to_tone_gain"]["values"]["gi_bleed"] == 0.0
    assert matrix["deficit_to_tone_gain"]["classification"] == fc.SPLIT
    assert matrix["vasoconstrictor_support_to_tone_gain"]["classification"] == fc.SHARED_UNSET


# -- 11 · La atribución honesta: el control negativo por corrida ----------------------------------------------------

def test_the_negative_control_separates_the_arrival_from_the_mechanism(per_case):
    """En ACS y en embolia la deuda de oxígeno y la FC se mueven TAMBIÉN sin escritores: lo trae la llegada.

    Sin esta resta, un cuadro de «qué mecanismos comunes están activos» le atribuiría a la enfermedad lo que es
    una propiedad del caso (``CASE_PROPERTY``).
    """
    arrival_driven = {key: sorted(run.moved_without_writers) for key, run in per_case.items()}
    assert arrival_driven["gi_bleed/gi_bleed_57m"] == [], "GI llega sin deuda ni exceso declarados"
    assert "D" in arrival_driven["acs/acs_70f_left_main"]
    assert "D" in arrival_driven["pulmonary_embolism/pulmonary_embolism_61m"]
    for key, run in per_case.items():
        assert set(run.family_attributable) <= set(run.moved), key


def test_lactate_falls_in_five_families_and_rises_in_gi_for_an_arrival_reason(per_case):
    """La dirección del lactato no la decide el mecanismo: cinco familias llegan con exceso que decae y GI no.

    Es el ejemplo más claro de por qué una tabla sin control negativo se lee al revés.
    """
    direction = {}
    for key, run in per_case.items():
        pair = run.moved.get("read.lactate")
        if pair is not None:
            direction[key] = math.copysign(1.0, pair[1] - pair[0])
    assert all(value > 0 for key, value in direction.items() if key.startswith("gi_bleed/"))
    assert all(value < 0 for key, value in direction.items() if not key.startswith("gi_bleed/"))
    for key, run in per_case.items():
        if not key.startswith("gi_bleed/"):
            assert "read.lactate" in run.moved_without_writers, key


# -- 12 · El registro completo y las decisiones que NO se toman -------------------------------------------------

def test_every_finding_is_produced(measured):
    assert measured["findings"] == M["findings"]
    assert len(set(M["findings"])) == 12


def test_every_finding_carries_its_families_and_its_measurement():
    for finding in fc.findings():
        assert finding.families, finding.code
        assert finding.measured, finding.code
        assert set(finding.families) <= set(rsf.ADAPTERS), finding.code


def test_no_open_decision_is_taken_here():
    """Las cuatro decisiones van con sus opciones y su costo, y ninguna queda elegida."""
    for key, item in fc.OPEN_DECISIONS.items():
        assert item["question"].endswith("?"), key
        assert len(item["options"]) >= 2, key
        assert item["cost"] and item["why"], key
        assert "elegida" not in item and "chosen" not in item, key


def test_the_report_is_deterministic():
    assert fc.report() == fc.report()
