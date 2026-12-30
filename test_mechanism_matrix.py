"""La matriz de mecanismos comunes: cada cifra se recalcula, cada hallazgo se fija, cada afirmación lleva su control.

LA REGLA DE ESTE ARCHIVO. Una prueba que sólo comprueba «la vía disparó» no demuestra nada: puede haber disparado
porque la llegada del caso traía una carga que decae, y puede estar escribiendo en una coordenada que nadie lee. Por
eso cada afirmación de contribución va con **dos** restas, y las dos se ejercitan aquí:

1. el **control negativo por familia** que la consolidación ya publicó (la misma llegada y el mismo perfil **sin** los
   escritores de la familia), que separa «lo mueve el mecanismo» de «lo trae la llegada»;
2. la **ablación de la vía** -- por compuerta del perfil o retirándole su propio escritor --, que separa «escribe» de
   «llega a la trayectoria observable».

Y la compuerta de la coordenada compartida se prueba en las dos direcciones: pasa hoy, **falla** con un segundo lector
que lleve la misma razón demanda / entrega, y **sigue pasando** con un segundo lector genuinamente independiente. Una
compuerta que sólo se prueba en verde no es una compuerta.

Coste: la medición completa es una ablación campo a campo sobre los diez casos certificados -- unas 350 corridas de
60 minutos del núcleo, bajo 30 segundos en total. Ninguna prueba de este archivo pertenece a las baterías caras de
migración.
"""
import pathlib
import dataclasses

import pytest

import test_mechanism_matrix_analysis as mm
import test_family_consolidation_analysis as fca
import runtime_shadow as rs
import runtime_shadow_families as rsf
from test_lineage_gate import lineage_gate  # noqa: F401  (PHASE2_AMENDMENT_5: el portón, evaluado en la corrida)

M = mm.MEASURED


@pytest.fixture(scope="module")
def declared():
    return mm.declared_mechanisms()


@pytest.fixture(scope="module")
def avail():
    return mm.availability_versus_activation()


@pytest.fixture(scope="module")
def acts():
    return mm.activation()


@pytest.fixture(scope="module")
def contrib():
    return mm.contribution()


@pytest.fixture(scope="module")
def reach():
    return mm.intervention_reach()


@pytest.fixture(scope="module")
def gate():
    return mm.no_executable_double_counting()


# -- 0 · Lo que esta medición NO cambia --------------------------------------------------------------------------

def test_a1_no_authority_is_widened():
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert mm.CLINICALLY_APPROVED is False
    assert mm.EDITS_THE_CORE is False


def test_a2_nothing_is_chosen():
    """Ni dueño de la coordenada, ni regla reversible, ni magnitud. La matriz mide; no elige."""
    assert mm.CHOSEN_SHARED_COORDINATE_OWNER is None
    assert mm.CHOSEN_REVERSIBLE_RULE is None
    assert mm.APPROVED_MAGNITUDE is None
    assert mm.OWNER_DECISION["chosen"] is None


def test_a3_the_module_only_reads():
    """Ninguna función del arnés abre un archivo, persiste ni llama a una IA. Comprobado por AST, no por subcadenas.

    La distinción importa y ya mordió una vez en el ciclo de consolidación: ``ShadowPhysiologyRunner.open(...)``
    contiene ``open(`` y **no** es E/S. Por eso se separa la llamada a la función incorporada (``ast.Name``) de la
    llamada a un método con ese nombre (``ast.Attribute``), y sólo la primera está prohibida.
    """
    import ast
    import pathlib
    tree = ast.parse(pathlib.Path(mm.__file__).read_text(encoding="utf-8"))
    builtin_forbidden = {"open", "eval", "exec", "compile"}
    method_forbidden = {"write_text", "write_bytes", "dump", "dumps", "post", "request", "savefig", "mkdir",
                        "unlink", "write"}
    builtins_called, methods_called = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                builtins_called.add(node.func.id)
            elif isinstance(node.func, ast.Attribute):
                methods_called.add(node.func.attr)
    assert not (builtins_called & builtin_forbidden), sorted(builtins_called & builtin_forbidden)
    assert not (methods_called & method_forbidden), sorted(methods_called & method_forbidden)
    # y el control de que la prueba mide algo: el arnés SÍ llama a ``ShadowPhysiologyRunner.open``
    assert "open" in methods_called
    assert "json" not in {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import)
                          for alias in node.names}


def test_a4_the_published_profiles_are_not_touched_by_the_ablation():
    """La ablación trabaja sobre copias locales de prueba. Tras la barrida, el perfil publicado es el mismo."""
    before = {family: dataclasses.asdict(adapter.profile(rsf.COMMITTED))
              for family, adapter in sorted(rsf.ADAPTERS.items())}
    sweep = mm.ablation_sweep("acs", "acs_70f_left_main")
    assert sweep["profile_untouched"] is True
    after = {family: dataclasses.asdict(adapter.profile(rsf.COMMITTED))
             for family, adapter in sorted(rsf.ADAPTERS.items())}
    assert before == after


# -- 1 · COLUMNA 1: lo que el núcleo DECLARA, leído del propio paquete ---------------------------------------------

def test_b1_the_declared_set_is_read_from_the_core_and_not_from_a_list(declared):
    """Diecisiete acoplamientos con ``Source`` propio y dos coordenadas reversibles sin él."""
    assert len(declared["coupling"]) == M["declared_couplings"] == 17
    assert len(declared["reversible_coordinate"]) == M["declared_reversible_coordinates"] == 2
    assert declared["reversible_coordinate"] == ("systemic_encephalopathy_burden", "vasoconstrictor_support")
    # cada uno nombra DÓNDE lo declara el núcleo: la columna no es una afirmación, es una referencia
    for key, where in declared["coupling"].items():
        assert where, key
        assert all(item.startswith("clinical_core.") for item in where), (key, where)


def test_b2_the_two_reversible_coordinates_are_exactly_the_aux_fields_with_no_source(declared):
    """Control: un campo auxiliar con ``Source`` no entra en la segunda clase, y los diez que lo tienen están aparte."""
    assert set(declared["reversible_coordinate"]).isdisjoint(declared["auxiliary_with_a_source"])
    assert len(declared["auxiliary_with_a_source"]) == 10


# -- 2 · COLUMNA 1 CONTRA COLUMNA 2: el denominador que nadie había contado -----------------------------------------

def test_c1_six_declared_couplings_never_fire_in_any_certified_family(avail):
    """Once de los diecisiete disparan. Los seis que no, nombrados: es columna 1 menos columna 2."""
    assert len(avail["fire_in_at_least_one_family"]) == M["couplings_that_fire_in_at_least_one_family"] == 11
    assert avail["never_fire_in_any_family"] == M["couplings_that_never_fire_in_any_family"]
    assert len(avail["never_fire_in_any_family"]) == 6
    # nada dispara que el núcleo no declare: si esto cayera, la columna 1 estaría incompleta
    assert avail["fire_but_are_not_declared_couplings"] == ()


def test_c2_the_activation_column_is_the_published_measurement_and_not_a_second_one(acts):
    """Columna 2 **es** ``coupling_matrix``. Si se hubiera rehecho, esta prueba lo vería."""
    assert acts == fca.coupling_matrix()
    assert len(acts) == fca.MEASURED["pathways"] == 11
    assert max(len(row["exercised_by"]) for row in acts.values()) == fca.MEASURED["exercise_ceiling"] == 2


# -- 3 · COLUMNA 3: activación NO es demostración -------------------------------------------------------------------

def test_d1_every_cell_carries_one_of_the_declared_classes(contrib):
    for name, row in contrib.items():
        for family, cell in row["per_family"].items():
            assert cell["verdict"] in mm.CONTRIBUTION_CLASSES, (name, family, cell)


def test_d2_a_pathway_that_fires_and_reaches_nothing(contrib):
    """El agua pulmonar del ACS: la familia la EJERCE y su ablación no mueve ni un bit de la trayectoria observable.

    Es el caso que da nombre a la distinción del encargo. La consolidación ya había medido que ``G`` vale 0 y que la
    SpO2 no se mueve; aquí se mide lo contrario de lo que parecería: **la vía está activada y causalmente atribuida a
    la familia**, y aun así no hay contribución fisiológica demostrada.
    """
    row = contrib["L <- lung_water_clearance"]
    assert row["per_family"]["acs"]["verdict"] == mm.ACTIVATED_NOT_DEMONSTRATED
    # y el control: en la familia que sí la lee, la misma vía sí demuestra contribución
    assert row["per_family"]["pulmonary_edema"]["verdict"] in mm.DEMONSTRATED
    assert "acs" in mm.activation()["L <- lung_water_clearance"]["exercised_by"]


def test_d3_the_asthma_disease_module_changes_nothing_observable_in_either_certified_case():
    """Retirarle a la familia del asma su propio escritor deja la trayectoria IDÉNTICA, en los dos casos.

    Es la forma más fuerte de la columna 3 y no estaba escrita: no es que la SpO2 no se mueva, es que **ninguna**
    lectura observable ni ningún índice interno cambia cuando el módulo de obstrucción no corre. Su única vía común
    (la eficiencia mecánica) se compone y no la lee nadie.
    """
    for case_id in rsf.ADAPTERS["asthma"].cases:
        sweep = mm.ablation_sweep("asthma", case_id)
        writers = sweep["writers"]
        assert writers, case_id
        for key, row in writers.items():
            assert row["writes_changed"] == ("aux.mechanics_efficiency <- respiratory_mechanics",), (case_id, key)
            assert row["observable_moved"] is False, (case_id, key)
            assert row["internal_moved"] is False, (case_id, key)


def test_d4_the_opioid_writer_is_the_control_for_the_asthma_one():
    """La misma ablación, en la otra familia que escribe una sola coordenada auxiliar, SÍ mueve la trayectoria.

    Sin este control, «retirarle el escritor no cambia nada» podría ser un defecto de la medida y no un hallazgo.
    """
    sweep = mm.ablation_sweep("opioid", "opioid_35m")
    rows = [row for row in sweep["writers"].values()
            if row.get("writes_changed") == ("aux.central_availability <- central_availability",)]
    assert rows, sweep["writers"]
    assert any(row["observable_moved"] for row in rows)


def test_d5_the_acid_base_pathway_no_family_exercises_reaches_the_screen_in_four(contrib, acts):
    """La asimetría inversa, que tampoco estaba escrita.

    La consolidación midió que la vía ácido-base dispara en cuatro familias y que **ninguna la ejerce causalmente**.
    Lo que la matriz añade: en esas cuatro su contribución a la trayectoria observable **sí** está demostrada, con una
    compuerta específica. Es decir, llega al residente sin que la enfermedad que se está tratando la haya producido.
    """
    name = "aux.metabolic_acid_burden <- acid_base"
    assert acts[name]["exercised_by"] == ()
    assert len(acts[name]["arrival_only_in"]) == 4
    assert set(contrib[name]["demonstrated_in"]) == set(acts[name]["arrival_only_in"])
    for family in contrib[name]["demonstrated_in"]:
        assert contrib[name]["per_family"][family]["verdict"] == mm.DEMONSTRATED_SPECIFIC


def test_d6_a_specific_gate_changes_what_that_pathway_writes_and_no_other():
    """El control de la compuerta específica: si no fuera específica, la demostración estaría confundida.

    ``debt_to_lactate_gain`` es la compuerta de la cinética del lactato. Neutralizarla cambia lo que escribe esa vía
    y **ninguna otra**, y mueve la trayectoria: eso es lo que ``CONTRIBUTION_DEMONSTRATED_BY_A_SPECIFIC_GATE``
    afirma. El contraste es ``deficit_to_tone_gain``, que mueve casi todas y por eso no demuestra ninguna.
    """
    sweep = mm.ablation_sweep("acs", "acs_70f_left_main")
    specific = sweep["fields"]["debt_to_lactate_gain"]
    assert specific["writes_changed"] == ("aux.lactate_excess_mmol_l <- lactate_kinetics",)
    assert specific["observable_moved"] is True
    shared = sweep["fields"]["deficit_to_tone_gain"]
    assert len(shared["writes_changed"]) > 1
    assert shared["observable_moved"] is True


def test_d7_the_two_subtractions_do_not_agree_and_that_is_the_point(contrib, acts):
    """Activación y contribución discrepan en las dos direcciones, y la matriz lo cuenta.

    Si las dos restas coincidieran, la columna 3 sería redundante y el encargo no tendría objeto.
    """
    cross = mm.activation_versus_contribution()
    assert cross["written_and_not_read"], "ninguna vía escribe sin ser leída: la columna 3 no aportaría nada"
    assert cross["reaches_the_observable_but_the_arrival_activates_it"]
    assert set(cross["written_and_not_read"]) == {"L <- lung_water_clearance",
                                                  "aux.mechanics_efficiency <- respiratory_mechanics"}


def test_d8_the_tau_rule_is_only_applied_to_tau_fields():
    """La escalera de neutros: el valor grande es SÓLO para un campo de constante de tiempo, por nombre."""
    assert mm._neutral_values("lactate_clearance_tau_min", 120.0)[-1] == mm.TAU_NEUTRAL
    assert mm.TAU_NEUTRAL not in mm._neutral_values("deficit_to_tone_gain", 0.5)
    assert mm._neutral_values("respiratory_mechanics", True) == mm.BOOL_NEUTRAL
    sweep = mm.ablation_sweep("gi_bleed", "gi_bleed_57m")
    for name, row in sweep["fields"].items():
        if row["neutral"] == mm.TAU_NEUTRAL:
            assert name.endswith(mm.TAU_SUFFIX), name


def test_d9_a_field_the_core_refuses_is_recorded_as_refused_and_never_as_no_effect():
    """Falla cerrado: un neutro que el núcleo rechaza no se lee como «la ablación no hizo nada»."""
    sweep = mm.ablation_sweep("acs", "acs_70f_left_main")
    ablatable = [field.name for field in dataclasses.fields(rsf.ADAPTERS["acs"].profile(rsf.COMMITTED))
                 if mm._is_ablatable(getattr(rsf.ADAPTERS["acs"].profile(rsf.COMMITTED), field.name))]
    assert len(ablatable) == 52
    assert len(sweep["fields"]) == 35 and len(sweep["refused"]) == 17
    assert len(sweep["fields"]) + len(sweep["refused"]) == len(ablatable)
    assert set(sweep["refused"]).isdisjoint(set(sweep["fields"]))
    for name, errors in sweep["refused"].items():
        assert errors, name


# -- 4 · COLUMNA 4: la intervención que mueve cada vía, medida sobre lo que el adaptador CONSTRUYE -------------------

def test_e1_oxygen_is_the_only_order_every_family_maps_and_it_moves_different_pathways(reach):
    for family, entry in reach.items():
        assert entry["orders"]["oxygen"]["mapped_by_the_adapter"] is True
        assert entry["orders"]["oxygen"]["contributors"] == ("Oxygen",)
    moves = {family: entry["orders"]["oxygen"]["moves"] for family, entry in reach.items()}
    assert len({tuple(value) for value in moves.values()}) > 1, moves


def test_e2_a_declared_gap_builds_nothing_and_therefore_moves_nothing(reach):
    """La otra mitad de la columna 4: quince clases de orden no construyen contribuidor en ninguna familia."""
    nothing = 0
    for family, entry in reach.items():
        for kind, row in entry["orders"].items():
            if row["status"] == mm.BUILDS_NOTHING:
                nothing += 1
                assert row["moves"] == ()
                assert row["observable_moved"] is False
                assert row["mapped_by_the_adapter"] is False, (family, kind)
    assert nothing >= 15


def test_e3_asthma_oxygen_moves_the_observable_through_no_common_pathway_at_all(reach):
    """Hallazgo de la columna 4: hay una orden que mueve lo que el residente ve **sin pasar por ninguna vía común**.

    El oxígeno del asma mueve la SpO2 por la capa derivada y no cambia ni una escritura de acoplamiento común. Es la
    contrapartida exacta del hallazgo de que la oxigenación no se alcanza por la ventilación.
    """
    row = reach["asthma"]["orders"]["oxygen"]
    assert row["moves"] == ()
    assert row["observable_moved"] is True
    assert row["status"] == mm.MOVES_NO_PATHWAY
    cross = mm.intervention_versus_exercise()
    assert cross["orders_that_move_the_observable_through_no_common_pathway"] == {"asthma": ("oxygen",)}


def test_e4_two_families_exercise_a_pathway_no_order_they_map_can_move(reach):
    """El cruce de las columnas 3 y 4: el residente observa un mecanismo sobre el que no puede actuar.

    El asma ejerce la eficiencia mecánica y ninguna de sus siete clases de orden la mueve; el edema ejerce las dos
    vías del agua pulmonar y ninguna de sus siete la mueve. No es fisiología que falte: el broncodilatador, el
    esteroide, el diurético, el nitrato y la VNI son huecos declarados de sus propios adaptadores.
    """
    cross = mm.intervention_versus_exercise()
    assert cross["exercised_with_no_order_that_moves_it"] == {
        "asthma": ("aux.mechanics_efficiency <- respiratory_mechanics",),
        "pulmonary_edema": ("G <- lung_water_gas_exchange", "L <- lung_water_clearance"),
    }
    for kind in ("bronchodilator", "steroid"):
        assert reach["asthma"]["orders"][kind]["status"] == mm.BUILDS_NOTHING
    for kind in ("diuretic", "nitroglycerin", "niv"):
        assert reach["pulmonary_edema"]["orders"][kind]["status"] == mm.BUILDS_NOTHING


def test_e5_the_two_orders_that_come_from_the_engine_clock_are_measured_too(reach):
    """Endoscopia y reperfusión no se arman del evento sino del reloj del motor heredado, y mueven vías de verdad."""
    assert reach["gi_bleed"]["orders"]["(endoscopy_at)"]["contributors"] == ("EndoscopicHemostasis",)
    assert reach["gi_bleed"]["orders"]["(endoscopy_at)"]["moves"]
    assert reach["acs"]["orders"]["(reperfusion_at)"]["contributors"] == ("CoronaryReperfusion",)
    assert "L <- lung_water_clearance" in reach["acs"]["orders"]["(reperfusion_at)"]["moves"]


# -- 5 · COLUMNA 5: quién todavía no ejerce cada vía -----------------------------------------------------------------

def test_f1_the_fifth_column_is_the_exact_complement_of_the_third():
    rows = mm.matrix()
    families = set(rsf.ADAPTERS)
    for name, row in rows.items():
        assert set(row["exercised_by"]) | set(row["no_family_exercises_it"]) == families, name
        assert set(row["exercised_by"]) & set(row["no_family_exercises_it"]) == set(), name
        assert set(row["demonstrated_in"]) | set(row["no_family_demonstrates_it"]) == families, name


def test_f2_the_matrix_carries_the_six_couplings_no_family_touches(avail):
    rows = mm.matrix()
    for source in avail["never_fire_in_any_family"]:
        key = f"(no escribe) <- {source}"
        assert key in rows, key
        assert rows[key]["available"] is True
        assert rows[key]["exercised_by"] == ()
        assert rows[key]["demonstrated_in"] == ()


# -- 6 · LA COORDENADA COMPARTIDA: una fuente de verdad, y la compuerta en las dos direcciones -----------------------

def test_g1_the_identity_is_cited_and_not_re_measured():
    """El encargo lo pide expreso: la identidad ya está medida y aquí se cita con su error y sus minutos."""
    assert mm.SHARED_COORDINATE["re_measured_here"] is False
    assert mm.SHARED_COORDINATE["minutes_agreeing"] == 729
    assert mm.SHARED_COORDINATE["minutes_measured"] == 848
    assert mm.SHARED_COORDINATE["max_error"] < 1e-4


def test_g2_demand_sensitivity_separates_the_two_layers_from_the_two_independent_readers():
    """La prueba de si un lector lleva la coordenada compartida: se mueve SÓLO la demanda y se mira.

    Es lo que hace que la compuerta sea una medición y no una lista: la consciencia de la entrega lee
    ``relative_delivery`` y no se mueve; el sustrato de glucosa lee la glucosa y no se mueve; la reserva de extracción
    y la rampa difusiva sí.
    """
    row = mm.demand_sensitivity("gi_bleed", "gi_bleed_57m")
    moved = row["minutes_the_reader_moves_with_the_demand"]
    assert moved[mm.L4_DEBT_CHAIN] == row["minutes_measured"]
    assert moved[mm.DIFFUSIVE_READER] == row["minutes_measured"]
    assert moved[mm.DELIVERY_READER] == 0
    assert moved[mm.SUBSTRATE_READER] == 0


def test_g3_only_the_haemorrhage_has_both_layers_live_at_once(gate):
    """Hallazgo material: el riesgo de doble cuenta está concentrado en la única familia con autoridad viva.

    En ACS y en la embolia la rampa está pegada a su techo en todos los minutos; en asma, opioide y edema el déficit
    de L4 vale 0 en todos. La hemorragia digestiva es la única donde las dos capas llevan la coordenada a la vez, y
    es exactamente la familia de la que cuelgan la autoridad viva de desarrollo de presión y sus concesiones.
    """
    assert gate["families_where_both_layers_carry_it_at_once"] == ("gi_bleed",)
    rows = gate["per_family"]
    for family in ("acs", "pulmonary_embolism"):
        sensitivity = mm.demand_sensitivity(family, rsf.ADAPTERS[family].cases[0])
        assert sensitivity["l3b_is_at_its_ceiling_in_every_minute"] is True, family
    for family in ("asthma", "opioid", "pulmonary_edema"):
        sensitivity = mm.demand_sensitivity(family, rsf.ADAPTERS[family].cases[0])
        assert sensitivity["l4_deficit_is_zero_in_every_minute"] is True, family
    assert all(row["paths"] == 1 for row in rows.values())


def test_g4_today_there_is_no_executable_double_counting(gate):
    """Un solo camino, en las seis familias, y el límite es uno: la cadena de la deuda es la fuente de verdad de hoy."""
    assert gate["verdict"] == mm.NO_EXECUTABLE_DOUBLE_COUNTING == M["double_counting_verdict"]
    for family, row in gate["per_family"].items():
        assert row["paths"] == M["paths_to_the_observable_today"] == 1, family
        assert row["debt_chain_declared"] is True, family
        assert row["reversible_reader_declared_by_the_profile"] is False, family
        assert row["reversible_readers_offered"] == (), family


def test_g5_the_gate_FAILS_the_day_a_second_reader_carries_the_same_coordinate():
    """El control negativo que hace útil a la compuerta: con la rampa difusiva como segundo lector, dos caminos.

    No se declara que la rampa lleve la coordenada: se le pasa el conjunto **medido** de portadores, y la rampa está
    dentro porque mover sólo la demanda la mueve.
    """
    profile = rsf.ADAPTERS["gi_bleed"].profile(rsf.COMMITTED)
    carriers = mm.demand_sensitivity("gi_bleed", "gi_bleed_57m")["carries_the_shared_coordinate"]
    assert mm.DIFFUSIVE_READER in carriers
    verdict = mm.executable_paths_to_the_observable(
        profile, reversible_readers=(mm.DIFFUSIVE_READER,), carriers=carriers)
    assert verdict["paths"] == 2
    assert verdict["verdict"] == mm.EXECUTABLE_DOUBLE_COUNTING


def test_g6_and_it_still_PASSES_with_a_genuinely_independent_second_reader():
    """La discriminación, que es lo que separa una compuerta de una prohibición: el sustrato de glucosa NO suma.

    Es el par que la Enmienda 5 existe para componer. Si la compuerta lo rechazara también, estaría prohibiendo
    cualquier segunda fuente y no el doble conteo.
    """
    profile = rsf.ADAPTERS["gi_bleed"].profile(rsf.COMMITTED)
    carriers = mm.demand_sensitivity("gi_bleed", "gi_bleed_57m")["carries_the_shared_coordinate"]
    assert mm.SUBSTRATE_READER not in carriers
    verdict = mm.executable_paths_to_the_observable(
        profile, reversible_readers=(mm.SUBSTRATE_READER,), carriers=carriers)
    assert verdict["paths"] == 1
    assert verdict["verdict"] == mm.NO_EXECUTABLE_DOUBLE_COUNTING


def test_g7_the_combination_rule_decides_the_magnitude_but_never_the_event():
    """Medido sobre el propio combinador del núcleo: con qué regla la doble cuenta se nota en la magnitud.

    ``BOUNDED_SUM`` suma las dos cargas y la magnitud **sí** se duplica. ``MAXIMUM`` y ``OXYGEN_PRIORITY`` no la
    suman, así que con ellas la doble cuenta no se ve en el número -- pero **quién fija la coordenada lo sigue
    decidiendo una cantidad contada dos veces**, y por eso la compuerta no mira la regla.
    """
    from clinical_core import cerebral_substrate as cs
    sums = mm.superadditivity(0.3, 0.4, cs.BOUNDED_SUM)
    assert sums["adds_magnitude"] is True
    assert sums["combined"] == pytest.approx(0.7)
    for rule in (cs.MAXIMUM, cs.OXYGEN_PRIORITY):
        row = mm.superadditivity(0.3, 0.4, rule)
        assert row["adds_magnitude"] is False, rule
    assert mm.superadditivity(0.3, 0.4, cs.MAXIMUM)["the_event_is_still_decided_by_both"] is True


def test_g8_the_owner_decision_is_named_with_its_three_costs_and_not_taken():
    """Las tres opciones, cada una con lo que cuesta, y la cuarta declarada como lo que es: la doble cuenta."""
    assert tuple(mm.OWNER_OPTIONS) == ("K1_RESERVE_OWNS_IT", "K2_GRADIENT_OWNS_IT", "K3_DISJOINT")
    for key, option in mm.OWNER_OPTIONS.items():
        assert option["costs"], key
        assert option["what_it_keeps"], key
    assert mm.OWNER_DECISION["rejected"] == mm.REJECTED_OPTION
    assert mm.OWNER_DECISION["chosen"] is None
    assert "juicio clínico" in mm.OWNER_DECISION["why_it_is_not_taken_here"]


# -- 7 · El registro no puede quedarse viejo --------------------------------------------------------------------------

def test_h1_every_figure_of_measured_is_recomputed(avail, declared):
    assert M["module_version"] == mm.MODULE_VERSION
    assert M["families"] == len(rsf.ADAPTERS) == 6
    assert M["cases"] == sum(len(adapter.cases) for adapter in rsf.ADAPTERS.values()) == 10
    assert M["declared_couplings"] == len(declared["coupling"])
    assert M["couplings_that_fire_in_at_least_one_family"] == len(avail["fire_in_at_least_one_family"])
    assert M["couplings_that_never_fire_in_any_family"] == avail["never_fire_in_any_family"]
    assert M["contribution_classes"] == mm.CONTRIBUTION_CLASSES
    assert M["chosen_owner"] is None


def test_h2_the_whole_measurement_runs_and_reports():
    out = mm.measure()
    assert set(out) >= {"declared", "availability_versus_activation", "activation", "contribution",
                        "activation_versus_contribution", "intervention_reach", "intervention_versus_exercise",
                        "double_counting"}
    text = mm.report()
    assert "MECH-D1" in text
    assert mm.NO_EXECUTABLE_DOUBLE_COUNTING in text


def test_h3_the_four_decisions_are_named_with_their_cost_and_none_is_taken():
    """Donde la matriz exige decidir, nombra la decisión. Las cuatro llevan opciones y coste medido, y ninguna dueño."""
    assert tuple(sorted(mm.OPEN_DECISIONS)) == ("MECH-D1", "MECH-D2", "MECH-D3", "MECH-D4")
    for key, item in mm.OPEN_DECISIONS.items():
        assert item["question"], key
        assert len(item["options"]) >= 2, key
        assert item["chosen"] is None, key
        assert item.get("measured_cost") or item.get("why_it_is_not_taken_here"), key


def test_e6_the_only_order_that_moves_a_lung_water_pathway_is_the_acs_reperfusion(reach):
    """Y la mueve en la familia donde esa agua no alcanza nada (§3.1): el residente modifica una vía sin consecuencia."""
    movers = [(family, kind) for family, entry in reach.items() for kind, row in entry["orders"].items()
              if any("lung_water" in moved for moved in row["moves"])]
    assert movers == [("acs", "(reperfusion_at)")]
    assert contribution_of("L <- lung_water_clearance", "acs") == mm.ACTIVATED_NOT_DEMONSTRATED


def contribution_of(pathway: str, family: str) -> str:
    return mm.contribution()[pathway]["per_family"][family]["verdict"]


def test_g9_the_shared_coordinate_has_exactly_one_definition_in_the_core():
    """La otra mitad de «una única fuente de verdad»: la ENTRADA, censada por AST.

    Una sola definición de ``effective_oxygen_deficit`` y dieciséis módulos que la llaman. Un llamador no es una
    fuente; **dos definiciones sí serían dos fuentes**, y esta lectura lo vería.
    """
    row = mm.single_source_of_truth()
    assert row["definition_count"] == 1
    # El NUMERO de linea no es lo que esta prueba protege, y fijarlo la rompia cada vez que una etapa insertaba
    # lineas por encima (TD-802: la definicion se movio de la 1400 a la 1431 sin cambiar). Lo que se protege es que
    # haya UNA sola definicion y que este donde el censo dice: se deriva del propio archivo, de modo que dos
    # definiciones, o una definicion en otro modulo, siguen rompiendo la prueba.
    fuente = (pathlib.Path(__file__).parent / "clinical_core" / "derived.py").read_text(encoding="utf-8")
    donde = [numero for numero, linea in enumerate(fuente.splitlines(), 1)
             if linea.startswith("def effective_oxygen_deficit(")]
    assert len(donde) == 1, donde
    assert row["definitions"] == (f"clinical_core/derived.py:{donde[0]}",)
    assert len(row["modules_that_call_it"]) == 16
    assert "clinical_core/integration.py" in row["modules_that_call_it"]
