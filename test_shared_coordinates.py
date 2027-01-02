"""La compuerta general de fuente única, la participación causal y las decisiones: cada cifra se recalcula y cada
afirmación lleva su control.

LA REGLA DE ESTE ARCHIVO. Una compuerta que sólo se prueba en verde no es una compuerta, y una vía que dispara no ha
demostrado nada. Por eso aquí:

* la compuerta general se prueba en las **tres** direcciones -- pasa sobre los perfiles publicados, **falla** con un
  segundo escritor que lee la misma cantidad, y **sigue pasando** con un segundo escritor que lee una cantidad
  distinta --, y los tres pasan por el **mismo** ``gate_from``, que es lo que los hace controles de ella;
* la participación causal se prueba emparejada: una intervención que la mueve **y** una ablación que cambia el
  efecto de esa intervención. Donde la ablación no es aislable se comprueba que el veredicto lo **dice**, y donde una
  vía dispara sin que ninguna orden la mueva se comprueba que la contraprueba ni siquiera se plantea;
* las dos lecturas de alcance se prueban contra el caso que las obliga: ``D`` no mueve **ningún** campo observable
  dentro de su minuto y sin embargo llega al residente, de modo que una sola lectura declararía inerte media
  fisiología.

Coste: la medición completa son unas 400 corridas del núcleo y unos 14.000 pasos de minuto, bajo 40 segundos con las
lecturas memorizadas. Ninguna prueba de este archivo pertenece a las baterías caras de migración.
"""
import ast
import dataclasses
import pathlib

import pytest

import runtime_shadow as rs
import runtime_shadow_families as rsf
import test_mechanism_matrix_analysis as mm
import test_shared_coordinates_analysis as sc
# El portón se importa en sus DOS alcances a propósito. Las fixtures de esta página son de módulo, y una fixture de
# módulo se prepara ANTES que una autouse de función: con sólo el portón de función, la página se saltaba igual pero
# **después** de pagar la medición entera. Medido: 38,0 s con sólo el de función, frente a los segundos que cuesta
# saltarla con el de módulo. Es la misma clase de defecto que `test_lineage_gate` documenta para
# `test_phase3_site_isolation.py`.
from test_lineage_gate import lineage_gate, lineage_gate_module  # noqa: F401

M = sc.MEASURED


@pytest.fixture(scope="module")
def gate():
    return sc.single_source_gate()


@pytest.fixture(scope="module")
def controls():
    return sc.gate_controls()


@pytest.fixture(scope="module")
def causal():
    return sc.causal_participation()


@pytest.fixture(scope="module")
def accounts():
    return sc.metabolic_account_of_the_respiratory_rate()


# -- 0 · Lo que esta medición NO cambia ---------------------------------------------------------------------------

def test_a1_no_authority_is_widened():
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert sc.CLINICALLY_APPROVED is False
    assert sc.EDITS_THE_CORE is False
    assert sc.FACULTY_REVIEWED is False


def test_a2_nothing_is_chosen():
    """Ni dueño de coordenada, ni magnitud, ni testigo. La compuerta mide; no elige."""
    assert sc.CHOSEN_SHARED_COORDINATE_OWNER is None
    assert sc.CHOSEN_COORDINATE_OWNER is None
    assert sc.APPROVED_MAGNITUDE is None
    assert all(row["chosen"] is None for row in sc.decisions().values() if isinstance(row, dict)
               and "chosen" in row)


def test_a3_the_module_only_reads():
    """Ninguna función del arnés escribe un archivo, persiste ni llama a una IA. Comprobado por AST.

    La llamada a la función incorporada ``open`` se separa de la llamada a un método con ese nombre: la primera es
    E/S y la segunda es ``ShadowPhysiologyRunner.open(...)``, que no lo es. Es el mismo defecto de la propia medida
    que la matriz ya había encontrado y reparado, y se hereda reparado.
    """
    tree = ast.parse(pathlib.Path(sc.__file__).read_text(encoding="utf-8"))
    builtin_open, writers, providers = [], [], []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id == "open":
                builtin_open.append(node.lineno)
            name = getattr(node.func, "attr", None)
            if name in {"write", "write_text", "write_bytes", "writelines", "dump", "mkdir", "unlink", "savefig",
                        "commit", "execute", "post", "put", "delete"}:
                writers.append((name, node.lineno))
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [alias.name for alias in node.names] + ([node.module] if isinstance(node, ast.ImportFrom) else [])
            providers += [name for name in names if name and any(
                mark in name for mark in ("anthropic", "openai", "requests", "httpx", "urllib", "sqlite", "psycopg"))]
    assert builtin_open == [], f"el arnés llama a open(): {builtin_open}"
    assert writers == [], f"el arnés escribe: {writers}"
    assert providers == [], f"el arnés importa un proveedor: {providers}"


def test_a4_the_committed_profiles_are_untouched_after_the_sweep(gate):
    """Las copias de perfil y de estado son controles locales: los seis perfiles publicados quedan idénticos."""
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        published = adapter.profile(rsf.COMMITTED)
        runner = mm._open(family, adapter.cases[0])
        assert runner is not None
        for field in dataclasses.fields(published):
            assert getattr(runner.profile, field.name) == getattr(published, field.name), (family, field.name)


# -- 1 · Las cantidades perturbables, por introspección ------------------------------------------------------------

def test_b1_the_probeable_quantities_are_read_from_the_package():
    quantities = sc.probeable_quantities()
    assert len(quantities["channels"]) == M["probeable_channels"]
    assert len(quantities["auxiliary"]) == M["probeable_auxiliary_coordinates"]
    assert len(quantities["all"]) == M["probeable_quantities"]
    assert "R" not in quantities["channels"] and "minute" not in quantities["channels"]
    from clinical_core.state import CoreState
    assert "assisted_support" in CoreState.__dataclass_fields__
    assert "assisted_support" not in quantities["all"]


def test_b2_v_and_hb_are_joined_to_the_blood_ledger_and_the_core_publishes_the_probe_channel():
    """V y Hb no son cantidades independientes: el núcleo las liga a su libro de sangre y rechaza moverlas solas.

    Moverlas por el canal de sonda que el propio núcleo publica (``outside_v`` / ``outside_hb``) conserva la
    identidad; que haga falta es parte del hallazgo y no un rodeo del arnés.
    """
    from clinical_core import integration

    runner = mm._open("gi_bleed", "gi_bleed_57m")
    state = integration.run(runner.anchors, runner.contributors(), 10, runner.profile).states[5]
    naive = dataclasses.replace(state, V=float(state.V) * 1.5)
    with pytest.raises(Exception):
        integration.check_blood_identity(naive, runner.anchors, runner.profile)
    through_the_ledger = sc._with(state, "V", float(state.V) * 1.5)
    integration.check_blood_identity(through_the_ledger, runner.anchors, runner.profile)
    assert tuple(sc.BLOOD_IDENTITY_FIELDS) == ("V", "hb")


def test_b3_a_quantity_no_profile_declares_is_recorded_as_undeclared_and_never_as_unmoved():
    """Un ``None`` es «este perfil no lo declara», nunca «se probó y no se movió». La distinción no es teórica."""
    read = sc.readership("gi_bleed", "gi_bleed_57m")
    assert set(read["never_probed"]) == {"systemic_encephalopathy_burden", "vasoconstrictor_support"}
    for name in read["never_probed"]:
        assert read["status"][name] == (sc.NOT_DECLARED,)
    reach = sc.observable_reach("gi_bleed", "gi_bleed_57m")
    assert reach["coordinates"]["aux.systemic_encephalopathy_burden"]["status"] == sc.NOT_DECLARED


# -- 2 · La gráfica de lectura: lo que mide, y las dos estructuras que descubre --------------------------------------

def test_c1_the_readership_graph_is_measured_in_the_minute_and_not_declared():
    """Ninguna vía está nombrada en el código de la gráfica: se mide moviendo cada cantidad y volviendo a integrar."""
    read = sc.readership("gi_bleed", "gi_bleed_57m")
    assert read["minutes_probed"] == mm.HORIZON_MIN
    assert read["routes"]["P"]["D"] == ("oxygen_debt",)
    assert read["routes"]["L"]["L"] == ("lung_water_clearance",)
    source = pathlib.Path(sc.__file__).read_text(encoding="utf-8")
    body = source[source.index("def readership("):source.index("# -- 4 ·")]
    for pathway in ("oxygen_debt", "lung_water_clearance", "acid_base", "lactate_kinetics"):
        assert pathway not in body, f"{pathway} está escrito a mano en la gráfica de lectura"


def test_c2_the_acid_burden_does_not_hang_off_the_debt(accounts):
    """HALLAZGO MATERIAL. La §6.4 publicada describe la carga ácida dentro de «la cadena de la deuda
    (L4 -> D -> lactato / carga ácida / FR / FC)». Medido: mover **sólo** D no mueve la carga ácida en **ninguna**
    de las seis familias, y sí mueve el lactato en las seis. La carga ácida es un **segundo lector directo** del
    mismo déficit del mismo minuto, no una consecuencia de D.
    """
    assert accounts["families_where_the_acid_account_hangs_off_the_debt"] == ()
    assert len(accounts["per_family"]) == 6
    for family, row in accounts["per_family"].items():
        assert row["moving_the_debt_moves_the_acid_account"] is False, family
        assert row["moving_the_debt_moves_the_lactate_account"] is True, family


def test_c3_every_coordinate_has_at_most_one_writer_per_quantity(gate):
    """La lectura cruda de la compuerta: ningún par (cantidad, coordenada) tiene dos fuentes, en ninguna corrida.

    ADAPTADO el 2026-12-31 (TD-875): 10 -> 15 corridas por el censo de ACS de TD-597, y 182 -> 225 rutas por las dos
    mitades a la vez -- la corrida de ACS pasó de 31 rutas con la referencia fija de la Fase 2 a 13 con el arribo del
    paciente, y hay seis en vez de una (151 + 74 = 225, contra 151 + 31 = 182). El total de rutas deja de leerse como
    un literal suelto y se **deriva** de la suma por corrida, que es la raíz del defecto. Lo que esta prueba protege
    -- que ninguna corrida tenga dos fuentes para la misma coordenada -- es idéntico y se comprueba en las quince.
    """
    assert gate["runs_measured"] == M["gate_runs_measured"] == 15      # antes 10
    assert gate["runs_measured"] == len(gate["per_case"]), "el censo y las corridas medidas no son el mismo número"
    assert gate["routes_counted"] == M["gate_routes_counted"] == 225   # antes 182
    assert gate["routes_counted"] == sum(row["routes_counted"] for row in gate["per_case"].values())
    for key, row in gate["per_case"].items():
        assert row["widest_route_count"] <= sc.MAX_ROUTES_PER_MECHANISM, (key, row["duplicate_routes_to_a_coordinate"])


# -- 3 · LA COMPUERTA GENERAL y sus tres controles --------------------------------------------------------------

def test_d1_the_gate_passes_on_the_published_profiles(gate):
    assert gate["verdict"] == sc.ONE_SOURCE == M["gate_verdict"]
    assert len(gate["mechanisms_with_more_than_one_source_of_truth"]) == M[
        "mechanisms_with_more_than_one_source_of_truth"] == 0
    assert gate["limit"] == 1, "el límite es uno, no cero: un camino ES la fuente de verdad"


def test_d2_negative_control_the_gate_fails_with_a_second_reader_of_the_same_quantity(controls):
    """Y falla **por la cuenta**, no por una lista: el escritor de control no está nombrado en ninguna parte de la
    compuerta, que sólo ve que dos fuentes escriben la misma coordenada al mover la misma cantidad."""
    negative = controls["negative_control"]
    assert negative["fails_as_it_must"] is True
    assert negative["gate"]["verdict"] == sc.MORE_THAN_ONE_SOURCE
    assert set(negative["writers_of_the_control_channel"]) == {"oxygen_debt", "control-negative-second-reader"}
    assert negative["gate"]["duplicate_routes_that_reach_the_observable"]


def test_d3_discrimination_control_a_genuinely_independent_second_source_is_admitted(controls):
    """El control que la hace compuerta y no prohibición: la coordenada pasa a tener DOS escritores y pasa igual,
    porque cada uno responde a una cantidad distinta. No cuenta escritores: cuenta cantidades contadas dos veces."""
    row = controls["synthetic_discrimination_control"]
    assert row["passes_as_it_must"] is True
    assert row["gate"]["verdict"] == sc.ONE_SOURCE
    assert row["writers_of_the_control_channel_by_the_shared_quantity"] == ("oxygen_debt",)
    assert row["writers_of_the_control_channel_by_the_independent_quantity"] == (
        "control-independent-second-source",)


def test_d4_the_two_controls_differ_only_in_the_quantity_the_control_writer_reads():
    """Si los dos controles no corrieran por el mismo camino de código, no serían controles de esta compuerta."""
    source = pathlib.Path(sc.__file__).read_text(encoding="utf-8")
    body = source[source.index("def gate_controls("):source.index("# -- 7 ·")]
    assert body.count("gate_from(") == 2
    assert sc.CONTROL_SHARED_QUANTITY != sc.CONTROL_INDEPENDENT_QUANTITY


def test_d5_published_discrimination_three_coordinates_already_have_two_writers(controls):
    """Y la compuerta **no** las condena, con la razón medida en cada caso. Es el control más fuerte de los tres:
    corre sobre los datos publicados y no sobre un escritor inventado."""
    published = controls["published_discrimination_control"]
    assert len(published) == M["coordinates_with_more_than_one_writer_in_one_run"] == 3
    assert set(published) == {"acs/L", "gi_bleed/V", "pulmonary_edema/L"}
    assert all(row["condemned_by_the_gate"] is False for row in published.values())
    discriminated = tuple(key for key, row in published.items() if row["discriminated_by_a_measured_difference"])
    assert discriminated == ("acs/L",), discriminated
    assert published["acs/L"]["quantities_each_writer_responds_to"] == {"acs-congestion": ("P",),
                                                                        "lung_water_clearance": ("L",)}
    unseparated = tuple(key for key, row in published.items() if row["writers_no_probeable_quantity_moves"])
    assert len(unseparated) == M["published_pairs_the_probe_cannot_separate"] == 2
    assert set(unseparated) == {"gi_bleed/V", "pulmonary_edema/L"}


def test_d6_the_general_gate_agrees_with_the_published_shared_coordinate_gate(gate):
    """Las dos miden cosas distintas --ésta cada mecanismo, aquélla una coordenada-- y no pueden contradecirse."""
    published = mm.no_executable_double_counting()
    assert published["verdict"] == mm.NO_EXECUTABLE_DOUBLE_COUNTING
    assert gate["verdict"] == sc.ONE_SOURCE
    assert published["families_where_both_layers_carry_it_at_once"] == ("gi_bleed",)
    assert mm.SHARED_COORDINATE["re_measured_here"] is False, "la identidad se cita, no se vuelve a derivar"


# -- 4 · Las dos lecturas de alcance -----------------------------------------------------------------------------

def test_e1_the_debt_reaches_the_observable_only_across_the_horizon():
    """El caso que obliga a tener dos lecturas: ``D`` no mueve ni un campo observable dentro de su minuto."""
    reach = sc.observable_reach("gi_bleed", "gi_bleed_57m")
    assert reach["coordinates"]["D"]["within_the_minute"] == ()
    assert reach["coordinates"]["D"]["verdict"] == sc.ACROSS_THE_HORIZON
    summary = sc.reach_summary()
    assert "D" in summary["reach_only_across_the_horizon"]
    assert len(summary["reach_only_across_the_horizon"]) == M[
        "coordinates_that_reach_the_observable_only_across_the_horizon"]
    assert len(summary["declared_and_reach_no_observable_field"]) == M[
        "coordinates_declared_that_reach_no_observable_field"]
    assert len(summary["not_declared_by_any_committed_profile"]) == M["coordinates_no_committed_profile_declares"]


def test_e1b_a_refusal_of_the_core_is_recorded_as_a_refusal_and_never_as_inert():
    """La disciplina que esta medición no puede saltarse. ``aux.mechanics_efficiency`` está acotada y el núcleo
    **rechaza** moverla en los tres perfiles que no declaran el candidato de mecánica: ni 1,5x ni 1/1,5x sobreviven a
    la lectura. Si eso se registrara como «no alcanza ningún campo observable», la medición estaría declarando inerte
    una coordenada que nunca llegó a probarse. Queda como ``NO_PERTURBATION_THE_CORE_ACCEPTS_FOR_THIS_COORDINATE``,
    con los valores que falló y por qué, y una prueba lo fija porque la primera versión de esta página lo hacía mal.
    """
    refused = sc.observable_reach("acs", "acs_70f_left_main")["coordinates"]["aux.mechanics_efficiency"]
    assert refused["verdict"] == sc.REFUSED_REACH
    assert refused["status"] == sc.NO_PERTURBATION
    assert len(refused["refusals"]) == len(sc.RELATIVE_PROBES)
    probed = sc.observable_reach("asthma", "asthma_49m")["coordinates"]["aux.mechanics_efficiency"]
    assert probed["status"] == "PROBED", "en el asma sí se prueba: ahí «no alcanza nada» es una medición"
    assert probed["verdict"] == sc.REACHES_NOTHING
    summary = sc.reach_summary()
    assert summary["the_core_accepts_no_perturbation_of_them_in_some_family"] == ("aux.mechanics_efficiency",)
    assert len(summary["the_core_accepts_no_perturbation_of_them_in_some_family"]) == M[
        "coordinates_the_core_accepts_no_perturbation_of_in_some_family"]


def test_e2_the_reach_verdict_does_not_depend_on_the_minute_it_is_measured_from():
    """El minuto de la sonda se declara; que el veredicto no cambie midiéndolo desde otro es lo que lo hace legítimo."""
    first = sc.observable_reach("gi_bleed", "gi_bleed_57m", mm.HORIZON_MIN, sc.REACH_MINUTE)
    second = sc.observable_reach("gi_bleed", "gi_bleed_57m", mm.HORIZON_MIN, sc.REACH_CONTROL_MINUTE)
    assert first["reach_the_observable"] == second["reach_the_observable"]


# -- 5 · La cuenta metabólica de la FR: la compuerta leída desde el observable --------------------------------------

def test_f1_the_respiratory_rate_has_exactly_one_metabolic_source_of_truth(accounts):
    """El núcleo ya tiene una regla de fuente única y aquí se **mide** en vez de leerla: ``derive`` reemplaza la FR
    del lactato por la del ácido donde la fisiología ácido-base está declarada, así que de las dos cuentas
    metabólicas del mismo déficit exactamente **una** llega a la frecuencia respiratoria, nunca dos y nunca cero.
    """
    assert accounts["verdict"] == sc.ONE_METABOLIC_ACCOUNT
    for family, row in accounts["per_family"].items():
        assert row["accounts_that_reach_the_respiratory_rate"] == 1, (family, row)
        assert row["the_acid_account_moves_the_respiratory_rate"] is row["acid_base_physiology_declared"], family


def test_f2_the_family_with_live_authority_is_the_only_one_on_the_lactate_account(accounts):
    """Y eso es un coste que el expediente de FAM-D3 no traía: encender la fisiología ácido-base en la hemorragia
    digestiva **cambia de cuenta** la frecuencia respiratoria de la única familia con autoridad viva de desarrollo.
    """
    assert accounts["families_on_the_lactate_account"] == ("gi_bleed",)
    assert len(accounts["families_on_the_acid_account"]) == M["families_on_the_acid_account_of_the_respiratory_rate"]
    assert len(accounts["families_on_the_lactate_account"]) == M[
        "families_on_the_lactate_account_of_the_respiratory_rate"]
    assert "gi_bleed" not in accounts["families_on_the_acid_account"]


def test_f3_the_published_gate_does_not_see_the_second_metabolic_reader(accounts):
    """HALLAZGO MATERIAL, segunda mitad. La compuerta publicada de la coordenada compartida cuenta la cadena de la
    deuda como **un** camino mirando una sola cosa -- que el perfil declare la ganancia de deuda -- y da 1 tanto en la
    familia cuya FR mueve el lactato como en las cinco cuya FR mueve la carga ácida: **no distingue las dos cuentas**.
    Lo que impide que la misma cantidad llegue dos veces a la frecuencia respiratoria no es esa compuerta, es la
    regla de reemplazo de ``derive``, que ninguna prueba publicada fijaba. Aquí queda fijada.
    """
    for family in ("gi_bleed", "acs"):
        profile = rsf.ADAPTERS[family].profile(rsf.COMMITTED)
        counted = mm.executable_paths_to_the_observable(profile, reversible_readers=(), carriers=())
        assert counted["paths"] == 1, family
        assert counted["verdict"] == mm.NO_EXECUTABLE_DOUBLE_COUNTING
    assert accounts["per_family"]["gi_bleed"]["the_lactate_account_moves_the_respiratory_rate"] is True
    assert accounts["per_family"]["acs"]["the_lactate_account_moves_the_respiratory_rate"] is False
    assert accounts["per_family"]["acs"]["the_acid_account_moves_the_respiratory_rate"] is True


# -- 6 · PARTICIPACIÓN CAUSAL: intervención Y contraprueba ----------------------------------------------------------

def test_g1_the_pairs_are_measured_and_the_two_columns_are_reused_not_rebuilt(causal):
    source = pathlib.Path(sc.__file__).read_text(encoding="utf-8")
    body = source[source.index("def causal_participation("):source.index("# -- 9 ·")]
    assert "mm.intervention_reach(" in body and "mm.contribution(" in body
    assert "mm.ablation_sweep(" in body, "el valor neutro se toma de la barrida publicada, no se vuelve a buscar"
    assert causal["pairs_measured"] == M["causal_pairs_measured"]


def test_g2_participation_is_demonstrated_by_the_pair_and_not_by_activation(causal):
    assert len(causal["demonstrated_by_intervention_and_counterproof"]) == M["causal_participation_demonstrated"]
    assert len(causal["demonstrated_with_an_isolated_ablation"]) == M[
        "causal_participation_demonstrated_with_an_isolated_ablation"]
    assert len(causal["only_through_a_shared_gate"]) == M["causal_participation_only_through_a_shared_gate"]
    assert (len(causal["demonstrated_with_an_isolated_ablation"]) + len(causal["only_through_a_shared_gate"])
            == len(causal["demonstrated_by_intervention_and_counterproof"]))


def test_g3_one_single_pathway_does_carry_the_whole_observable_effect_of_one_order(causal):
    """**LA AFIRMACIÓN PUBLICADA CAMBIÓ, y no por un conteo.** Decía: ninguna orden de las seis familias llega al
    residente por **una sola** vía común. Hoy **una** sí, y la causa está medida: el representante de la familia de
    ACS dejó de ser `acs_70f_left_main` y pasó a ser `acs_54m_inferior`, porque este análisis toma
    `adapter.cases[0]` y `TD-597` declaró los seis pacientes del banco. En el paciente nuevo, el reloj de reperfusión
    del motor mueve `L <- lung_water_clearance` y **quitarle su propio escritor borra el efecto entero** de esa orden;
    en el anterior, esa misma vía se ejercía y su ablación no movía un bit. No es la sonda sintética y no es el
    tamaño del censo: es **otro paciente** (comprobado revirtiendo sólo el censo: la vía vuelve a su categoría de
    antes).

    Lo que esto NO cambia: el método. La contraprueba sigue comparando la **diferencia** que la orden hace y no la
    trayectoria, y es justo ese método el que detecta el caso nuevo en vez de taparlo. El oxígeno sigue moviendo la
    SpO2 por la capa derivada sin pasar por ninguna vía común y las órdenes de la hemorragia digestiva siguen moviendo
    cinco a la vez: ninguna de las dos lecturas se tocó.
    """
    assert causal["whole_effect_removed_by_the_ablation"] == ("L <- lung_water_clearance@acs",)   # antes ()
    assert len(causal["whole_effect_removed_by_the_ablation"]) == M[
        "orders_whose_whole_observable_effect_one_pathway_carries"] == 1
    cell = causal["per_pathway"]["L <- lung_water_clearance"]["acs"]
    assert cell["case_id"] == "acs_54m_inferior", "antes de TD-597 el representante era acs_70f_left_main"
    assert cell["orders_that_move_the_pathway"] == ("(reperfusion_at)",)
    assert cell["orders_whose_effect_the_ablation_removes_entirely"] == ("(reperfusion_at)",)
    # y las otras familias siguen sin tener ninguna: la afirmación cambió en UNA, no en el conjunto
    assert {key.split("@")[1] for key in causal["whole_effect_removed_by_the_ablation"]} == {"acs"}


def test_g4_the_counterproof_is_not_vacuous():
    """La firma del efecto tiene que detectar un cambio cuando lo hay: si ``effect_signature`` devolviera siempre lo
    mismo, todas las contrapruebas pasarían por estar vacías."""
    one = (( 1.0, None), (2.0, "sinus"))
    other = ((1.5, None), (2.0, "sinus"))
    base = ((1.0, None), (2.0, "sinus"))
    assert sc.effect_signature(one, base) != sc.effect_signature(other, base)
    assert sc._is_null(sc.effect_signature(base, base))
    assert not sc._is_null(sc.effect_signature(other, base))


def test_g5_a_pathway_that_fires_with_no_order_that_moves_it_has_no_pair_to_measure(causal):
    """La contraprueba ni se plantea donde no hay intervención: se **dice**, no se da por demostrada ni por refutada."""
    # ADAPTADO el 2026-12-31 (TD-875): 8 -> 9. La que entra es `aux.metabolic_acid_burden <- acid_base@acs`, y no la
    # trae el censo: la trae el arribo. Con la referencia fija de la Fase 2 (`arrival_oxygen_debt` 20,0 ·
    # `arrival_lactate_excess` 2,1) una orden de la familia movía esa vía; con el arribo del paciente (0,0 y 0,0) no la
    # mueve ninguna, así que no hay par que medir -- que es exactamente lo que esta prueba existe para **decir** en vez
    # de dar por demostrado o por refutado. Las dos vías que nombra por su nombre no se tocaron.
    assert len(causal["fires_with_no_order_that_moves_it"]) == M[
        "pathways_that_fire_with_no_order_that_moves_them"] == 9                       # antes 8
    assert "aux.mechanics_efficiency <- respiratory_mechanics@asthma" in causal["fires_with_no_order_that_moves_it"]
    assert "L <- lung_water_clearance@pulmonary_edema" in causal["fires_with_no_order_that_moves_it"]
    assert "aux.metabolic_acid_burden <- acid_base@acs" in causal["fires_with_no_order_that_moves_it"]


def test_g6_the_two_independent_readings_still_agree_even_though_the_published_asymmetry_is_gone(causal):
    """LO QUE ESTA PRUEBA PROTEGE, y sigue entero: la matriz y esta lectura son **dos** mediciones distintas de
    ``L <- lung_water_clearance`` en ACS y llegan a lo **mismo**.

    ADAPTADO el 2026-12-31 (TD-875). La asimetría publicada -- «la familia la ejerce y su ablación no mueve un bit» --
    **ya no se reproduce, porque ya no es verdad del paciente que se mide**: el representante de la familia pasó de
    `acs_70f_left_main` a `acs_54m_inferior` cuando TD-597 declaró los seis casos del banco, y en el paciente nuevo
    quitarle su propio escritor **sí** mueve el observable. Las dos lecturas se movieron **juntas**, que es la
    propiedad que importa: la matriz dice ahora `CONTRIBUTION_DEMONSTRATED_BY_REMOVING_ITS_OWN_WRITER` y esta lectura
    también. Si una se hubiera movido sin la otra, esto seguiría rojo.
    """
    assert causal["fires_and_the_ablation_changes_nothing"] == ()     # antes ("L <- lung_water_clearance@acs",)
    assert len(causal["fires_and_the_ablation_changes_nothing"]) == M[
        "pathways_that_fire_and_whose_ablation_changes_nothing"] == 0
    published = mm.contribution()["L <- lung_water_clearance"]
    assert published["per_family"]["acs"]["verdict"] == mm.DEMONSTRATED_BY_WRITER
    assert causal["per_pathway"]["L <- lung_water_clearance"]["acs"]["ablation_verdict"] == published[
        "per_family"]["acs"]["verdict"], "las dos lecturas dejaron de coincidir"
    assert "pulmonary_edema" in published["demonstrated_in"]


def test_g7_the_ablation_the_brief_names_literally_is_exercised(causal):
    """«Retirarle su propio escritor» es la única ablación posible de una coordenada auxiliar compuesta de sumas, y
    aquí se usa para la disponibilidad central del opioide, que no tiene ninguna compuerta de perfil."""
    # ADAPTADO el 2026-12-31 (TD-875): 1 -> 2. La segunda es `L <- lung_water_clearance@acs`, que admite la misma
    # ablación desde que el representante de la familia es `acs_54m_inferior` (ver `test_g3` y `test_g6`). La celda que
    # esta prueba examina de verdad -- la disponibilidad central del opioide, que no tiene ninguna compuerta de perfil
    # -- no se movió ni un campo.
    assert len(causal["ablated_by_removing_its_own_writer"]) == M[
        "pathways_ablated_by_removing_their_own_writer"] == 2                           # antes 1
    assert "L <- lung_water_clearance@acs" in causal["ablated_by_removing_its_own_writer"]
    cell = causal["per_pathway"]["aux.central_availability <- central_availability"]["opioid"]
    assert cell["ablation_writer_removed"] == "disease_module:p2u1-opioid"
    assert cell["orders_that_move_the_pathway"] == ("naloxone",)
    assert cell["participation"] in sc.PARTICIPATION_DEMONSTRATED


# -- 7 · Las decisiones, abiertas y con su solape señalado ---------------------------------------------------------

def test_h1_every_decision_is_open_and_none_is_taken():
    rows = sc.decisions()
    for key in ("MECH-D1", "MECH-D2", "MECH-D3", "MECH-D4", "COORD-D1"):
        assert rows[key]["state"] == "OPEN_FOR_FACULTY_DECISION"
        assert rows[key]["chosen"] is None


def test_h2_mech_d1_says_what_each_option_claims_about_the_patient():
    """Lo que faltaba para poder decidirla: las tres opciones no difieren en implementación sino en qué se afirma del
    paciente, y cada una lo dice."""
    options = sc.decisions()["MECH-D1"]["options"]
    assert set(options) == {"K1_RESERVE_OWNS_IT", "K2_GRADIENT_OWNS_IT", "K3_DISJOINT"}
    for name, row in options.items():
        assert row["claims_about_the_patient"], name
        assert row["what_a_real_trajectory_would_show"], name
        assert row["cited_cost"], name
    assert sc.REJECTED_OPTION == "K0_BOTH_AS_INDEPENDENT_LOADS"
    assert sc.decisions()["MECH-D1"]["families_where_both_layers_carry_it"] == ("gi_bleed",)


def test_h3_the_overlap_with_the_consolidation_is_named_and_not_resolved():
    rows = sc.decisions()
    assert "FAM-D2" in rows["MECH-D2"]["overlaps"]
    assert "FAM-D4" in rows["MECH-D4"]["overlaps"]
    assert "FAM-D3" in rows["COORD-D1"]["why_it_matters"]


def test_h4_the_sealed_records_census_only_counts_and_only_reads():
    census = sc.sealed_records_that_name("gi_bleed")
    assert census["sealed_records_scanned"] >= 100
    assert census["per_family"]["gi_bleed"]["count"] > 0
    assert census["per_family"]["gi_bleed"]["count"] <= census["sealed_records_scanned"]


def test_h5_the_report_is_returned_and_not_written():
    text = sc.report()
    assert sc.ONE_SOURCE in text
    assert "OPEN_FOR_FACULTY_DECISION" in text
