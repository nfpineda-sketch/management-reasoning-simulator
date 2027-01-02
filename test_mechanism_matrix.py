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
#: La medición vigente de esta matriz es la **sucesora** (`TD-803`, mandato docente del 2026-12-30). `mm.MEASURED` y
#: `fca.MEASURED` quedan donde están, byte por byte, con los valores originales.
MS = mm.MEASURED_SUCCESSOR_1

# ====================================================================================================================
# LA SUCESIÓN DE ESTA MEDICIÓN (`TD-803`)
#
# `1e74fed4` reparó un defecto real y declarado (`TD-597`): el adaptador de ACS ignoraba el `case_id` y devolvía una
# **referencia fija de la Fase 2** cuya `sbp` 104 coincide con la de `acs_70f_left_main`, lo que tapaba el defecto.
# Tras la reparación el adaptador lee el caso que se está atendiendo y declara los seis pacientes de ACS del banco.
#
# Eso movió **diez** aserciones de dos archivos, y las diez se clasifican así (ninguna es fisiología):
#   · **CENSO** — 10 → 15 casos (`test_h1`), y con él el paciente que `cases[0]` nombra (`test_g3`).
#   · **REPRESENTACIÓN DEL ARRIBO** — el paciente de ACS llega sin la severidad que la referencia fija llevaba
#     (reserva de bomba 0,5, deuda de oxígeno 20, exceso de lactato 2,1, razón de entrega 0,34) y con eso cambian los
#     veredictos de ACS: la pulsión simpática pasa de llegada a causal, el agua pulmonar pasa a demostrar contribución,
#     la compuerta específica del lactato se queda sin nada que compuertar en ese paciente, y el oxígeno de ACS pasa a
#     mover lo observable sin ninguna vía común.
#   · **INFRAESTRUCTURA** — 0. · **FISIOLOGÍA** — 0, y está medido: con el arribo histórico el núcleo de hoy reproduce
#     el `BEFORE` de `cc3dede` byte a byte (`test_phase2_amendment_4_invariance.py`).
#
# Lo que esto NO toca: ninguna magnitud se aprueba, ninguna autoridad se amplía, `clinical_core/` no se edita y la
# Enmienda 7 sigue `CANDIDATE`. El registro sellado de la sucesión es `docs/revision/` + `SUCCESSOR_RECORD`.

#: El veredicto que el agua pulmonar del ACS tenía antes de `1e74fed4`, y el que tiene ahora. No se reescribe: se
#: registra, con su motivo medido.
SUPERSEDED_ACS_VERDICT = {
    "cell": "L <- lung_water_clearance @ acs",
    "was": "ACTIVATED_WITH_NO_DEMONSTRATED_CONTRIBUTION",
    "is_now": "CONTRIBUTION_DEMONSTRATED_BY_REMOVING_ITS_OWN_WRITER",
    "reason": "sin la deuda de oxígeno ni el exceso de lactato de la referencia fija de la Fase 2, retirar el "
              "escritor propio del agua pulmonar sí mueve la trayectoria observable de ese paciente",
    "class": "ARRIVAL_REPRESENTATION",
}

#: La compuerta específica de la cinética del lactato: en qué casos sigue demostrando lo que `test_d6` afirma. Tras
#: `1e74fed4` ninguno de los seis de ACS la ejercita, porque su arribo ya no declara deuda; la quedan tres casos de dos
#: familias distintas, así que el control es **más amplio** que antes y no se perdió.
SPECIFIC_GATE_CASES = (("gi_bleed", "gi_bleed_57m"), ("gi_bleed", "gi_bleed_72f"),
                       ("pulmonary_embolism", "pulmonary_embolism_61m"))
SPECIFIC_GATE_LOST_IN_ACS = "el arribo certificado de ACS no declara deuda de oxígeno (TD-804)"

#: *[2026-12-31, `TD-902`, PHASE2_AMENDMENT_8]* La V2 escribió el digesto del núcleo de la SÉPTIMA enmienda en la
#: huella de su código generador. Al abrir la OCTAVA ese digesto se movió, así que el contrato pide un registro
#: SUCESOR y nunca una reescritura. La V2 sigue indexada con sus bytes y no se tocó; esta V3 la NOMBRA en
#: `supersedes`, que ahora sí puede, porque su antecesor ya es un registro indexado. **Las diez cifras superadas son
#: IDÉNTICAS**: eso es la invariancia de la octava etapa sobre esta matriz.
SUCCESSOR_RECORD_V2 = "PHASE12_MECHANISM_MATRIX_SUCCESSOR.json"
SUCCESSOR_RECORD = "PHASE12_MECHANISM_MATRIX_SUCCESSOR_2.json"
SUCCESSOR_RECORD_ID = "MECHANISM_MATRIX_MEASURED_V3"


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
    assert len(acts) == fca.MEASURED["pathways"] == fca.MEASURED_SUCCESSOR_1["pathways"] == 11
    ceiling = max(len(row["exercised_by"]) for row in acts.values())
    # `TD-803`: el techo sube de 2 a 3 porque ACS pasó de TRAER la pulsión simpática en su llegada a EJERCERLA, al
    # dejar de recibir la referencia fija de la Fase 2 (`1e74fed4`). La cifra anterior sigue en `fca.MEASURED`.
    assert ceiling == fca.MEASURED_SUCCESSOR_1["exercise_ceiling"] == 3
    assert fca.MEASURED["exercise_ceiling"] == 2, "la cifra original no se reescribe"
    at_the_ceiling = sorted(name for name, row in acts.items() if len(row["exercised_by"]) == ceiling)
    assert at_the_ceiling == [fca.MEASURED_SUCCESSOR_1["pathway_at_the_ceiling"]]
    assert acts[at_the_ceiling[0]]["exercised_by"] == ("acs", "gi_bleed", "pulmonary_edema")


# -- 3 · COLUMNA 3: activación NO es demostración -------------------------------------------------------------------

def test_d1_every_cell_carries_one_of_the_declared_classes(contrib):
    for name, row in contrib.items():
        for family, cell in row["per_family"].items():
            assert cell["verdict"] in mm.CONTRIBUTION_CLASSES, (name, family, cell)


def test_d2_a_pathway_that_fires_and_reaches_nothing(contrib):
    """Una vía que la familia EJERCE y cuya ablación no mueve ni un bit de la trayectoria observable.

    Es la distinción que da nombre al encargo, y hoy la sostiene la **mecánica respiratoria del asma**.

    *[`TD-803`, 2026-12-30: el ejemplo de este hallazgo era el agua pulmonar del ACS, y la reparación de `TD-597`
    (`1e74fed4`) lo cambió de clase: al dejar de recibir la referencia fija de la Fase 2, el paciente de ACS llega sin
    deuda de oxígeno ni exceso de lactato, y retirarle su propio escritor del agua pulmonar **sí** mueve ahora la
    trayectoria. La clase no se quedó sin ejemplo —tiene exactamente uno, medido aquí—, y el veredicto que el ACS tenía
    antes queda registrado en `SUPERSEDED_ACS_VERDICT`, abajo, con su motivo. Es una diferencia de representación del
    arribo: el núcleo no cambió.]*
    """
    row = contrib["aux.mechanics_efficiency <- respiratory_mechanics"]
    assert row["per_family"]["asthma"]["verdict"] == mm.ACTIVATED_NOT_DEMONSTRATED
    assert "asthma" in mm.activation()["aux.mechanics_efficiency <- respiratory_mechanics"]["exercised_by"]
    # y la clase tiene exactamente este ejemplo: una vía que dispara y no alcanza nada, en una sola familia
    cells = sorted(f"{name} @ {family}" for name, entry in contrib.items()
                   for family, cell in entry["per_family"].items() if cell["verdict"] == mm.ACTIVATED_NOT_DEMONSTRATED)
    assert cells == ["aux.mechanics_efficiency <- respiratory_mechanics @ asthma"]
    # y el control de la otra dirección: en la familia que sí lee el agua pulmonar, esa vía demuestra contribución
    water = contrib["L <- lung_water_clearance"]
    assert water["per_family"]["pulmonary_edema"]["verdict"] in mm.DEMONSTRATED
    assert "acs" in mm.activation()["L <- lung_water_clearance"]["exercised_by"]
    assert water["per_family"]["acs"]["verdict"] == SUPERSEDED_ACS_VERDICT["is_now"]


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

    *[`TD-803`, 2026-12-30: el caso de esta demostración era `acs_70f_left_main`, y dejó de servir porque su arribo
    certificado no declara deuda de oxígeno — una compuerta que no compuerta nada no demuestra nada, y la medición lo
    dice con un `writes_changed` vacío en vez de fingir. La demostración se re-ancla en los **tres** casos que sí la
    ejercitan, de **dos** familias distintas, así que el control queda más amplio que antes y no se perdió. Que ACS la
    haya perdido es `TD-804`, un hallazgo clínico, no una cifra que reajustar.]*
    """
    contrasted = 0
    for family, case in SPECIFIC_GATE_CASES:
        sweep = mm.ablation_sweep(family, case)
        specific = sweep["fields"]["debt_to_lactate_gain"]
        assert specific["writes_changed"] == ("aux.lactate_excess_mmol_l <- lactate_kinetics",), (family, case)
        assert specific["observable_moved"] is True, (family, case)
        # el contraste sólo se puede medir donde el perfil de esa familia declara la ganancia compartida: la
        # hemorragia digestiva no la declara, así que ahí la compuerta específica se comprueba sola.
        shared = sweep["fields"].get("deficit_to_tone_gain")
        if shared is not None:
            assert len(shared["writes_changed"]) > 1, (family, case)
            assert shared["observable_moved"] is True, (family, case)
            contrasted += 1
    assert contrasted >= 1, "el contraste de la compuerta inespecífica no se midió en ninguna familia"
    # y lo que la reparación del arribo le quitó a ACS, medido y no supuesto: la compuerta ya no escribe nada allí
    acs = mm.ablation_sweep("acs", "acs_70f_left_main")["fields"]["debt_to_lactate_gain"]
    assert acs["writes_changed"] == () and acs["observable_moved"] is False, SPECIFIC_GATE_LOST_IN_ACS


def test_d7_the_two_subtractions_do_not_agree_and_that_is_the_point(contrib, acts):
    """Activación y contribución discrepan en las dos direcciones, y la matriz lo cuenta.

    Si las dos restas coincidieran, la columna 3 sería redundante y el encargo no tendría objeto.

    *[`TD-803`, 2026-12-30: el conjunto tenía **dos** vías y hoy tiene **una**. La que salió es el agua pulmonar del
    ACS, por la reparación del arribo de `TD-597` (ver `SUPERSEDED_ACS_VERDICT`). El hallazgo que esta prueba protege
    —que las dos restas discrepan en las dos direcciones— no depende del tamaño del conjunto, sino de que no esté
    vacío, y eso se afirma antes y por separado.]*
    """
    cross = mm.activation_versus_contribution()
    assert cross["written_and_not_read"], "ninguna vía escribe sin ser leída: la columna 3 no aportaría nada"
    assert cross["reaches_the_observable_but_the_arrival_activates_it"]
    assert set(cross["written_and_not_read"]) == {"aux.mechanics_efficiency <- respiratory_mechanics"}
    assert SUPERSEDED_ACS_VERDICT["cell"] == "L <- lung_water_clearance @ acs"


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

    *[`TD-803`, 2026-12-30: el hallazgo del asma no se movió — se mide igual, orden por orden —, pero el conjunto
    **ganó** una segunda entrada: desde la reparación del arribo de `TD-597`, el oxígeno del ACS tampoco cambia ni una
    escritura de acoplamiento común, porque ese paciente ya no llega con deuda de oxígeno. Es la misma causa aguas
    arriba que mueve las otras cifras de ACS, y es representación del arribo, no fisiología.]*
    """
    row = reach["asthma"]["orders"]["oxygen"]
    assert row["moves"] == ()
    assert row["observable_moved"] is True
    assert row["status"] == mm.MOVES_NO_PATHWAY
    cross = mm.intervention_versus_exercise()
    assert cross["orders_that_move_the_observable_through_no_common_pathway"] == {"acs": ("oxygen",),
                                                                                  "asthma": ("oxygen",)}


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

    En la embolia la rampa está pegada a su techo en todos los minutos; en ACS, asma, opioide y edema el déficit de L4
    vale 0 en todos. La hemorragia digestiva es la única donde las dos capas llevan la coordenada a la vez, y es
    exactamente la familia de la que cuelgan la autoridad viva de desarrollo de presión y sus concesiones.

    *[`TD-803`, 2026-12-30: **el hallazgo material no se movió** — la hemorragia digestiva sigue siendo la única con
    las dos capas vivas a la vez, y cada familia sigue teniendo un solo camino —, pero ACS cambió de grupo: con el
    arribo del propio caso su rampa ya **no** está pegada al techo y, en cambio, su déficit de L4 vale 0 en todos los
    minutos. Es decir, sigue llevando la coordenada por **una** capa, que es lo que la prueba comprueba; la que la
    lleva es otra. Medido en los **seis** pacientes de ACS, no sólo en el primero, porque `cases[0]` también cambió de
    paciente con el censo.]*
    """
    assert gate["families_where_both_layers_carry_it_at_once"] == ("gi_bleed",)
    rows = gate["per_family"]
    for case in rsf.ADAPTERS["pulmonary_embolism"].cases[:1]:
        sensitivity = mm.demand_sensitivity("pulmonary_embolism", case)
        assert sensitivity["l3b_is_at_its_ceiling_in_every_minute"] is True, case
    for family in ("acs", "asthma", "opioid", "pulmonary_edema"):
        for case in rsf.ADAPTERS[family].cases:
            sensitivity = mm.demand_sensitivity(family, case)
            assert sensitivity["l4_deficit_is_zero_in_every_minute"] is True, (family, case)
            if family == "acs":
                assert sensitivity["l3b_is_at_its_ceiling_in_every_minute"] is False, case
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
    # `TD-803`: el censo vigente es el del sucesor; el original queda intacto en `mm.MEASURED` y se comprueba.
    assert MS["cases"] == sum(len(adapter.cases) for adapter in rsf.ADAPTERS.values()) == 15
    assert M["cases"] == 10 and MS["superseded_figures"] == ("cases",) and MS["supersedes"] == "MEASURED"
    assert {k: v for k, v in MS.items() if k in M} == {**M, "cases": 15}, "sólo el censo se movió"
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
    # *[`TD-803`: el veredicto de esa celda cambió con la reparación del arribo (`SUPERSEDED_ACS_VERDICT`). Lo que esta
    #   prueba afirma —que hay UNA sola orden que mueve una vía de agua pulmonar, y que es la reperfusión del ACS— no
    #   cambió; lo que cambió es la consecuencia, y por eso se vuelve a medir aquí en vez de darse por sabida.]*
    assert contribution_of("L <- lung_water_clearance", "acs") == SUPERSEDED_ACS_VERDICT["is_now"]
    assert SUPERSEDED_ACS_VERDICT["was"] == mm.ACTIVATED_NOT_DEMONSTRATED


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


# -- 9 · La sucesión de la medición: su registro sellado y su control adversarial (`TD-803`) -------------------------

def _clear_matrix_caches() -> None:
    """Las lecturas de la matriz están memoizadas: un control que cambia el adaptador tiene que vaciarlas, o mediría
    la respuesta anterior. Se vacían al entrar y al salir del control, para no dejar nada sucio a las demás pruebas."""
    for module in (mm, fca):
        for name in dir(module):
            clear = getattr(getattr(module, name), "cache_clear", None)
            if clear is not None:
                clear()


def superseded_figures() -> dict:
    """Las diez aserciones que `1e74fed4` movió, cada una con su valor de antes, el de ahora, su clase y su motivo.

    Se mide ahora: los valores «de ahora» no son una tabla a mano, se vuelven a leer de la matriz en cada corrida. Los
    de antes son los valores originales, que **no se reescriben** y se conservan aquí tal como estaban.
    """
    acts, contrib = mm.activation(), mm.contribution()
    ceiling = max(len(row["exercised_by"]) for row in acts.values())
    cross, inter = mm.activation_versus_contribution(), mm.intervention_versus_exercise()
    acs_gate = mm.ablation_sweep("acs", "acs_70f_left_main")["fields"]["debt_to_lactate_gain"]
    census = sum(len(adapter.cases) for adapter in rsf.ADAPTERS.values())
    return {
        "test_h1::cases": {"was": M["cases"], "is_now": census, "class": "CENSUS",
                           "reason": "1e74fed4 declaró los seis pacientes de ACS del banco en vez de uno"},
        "test_c2::exercise_ceiling": {
            "was": fca.MEASURED["exercise_ceiling"], "is_now": ceiling, "class": "ARRIVAL_REPRESENTATION",
            "reason": "ACS pasó de TRAER la pulsión simpática en su llegada a EJERCERLA; la vía sube de 2 a 3 familias",
            "pathway": sorted(n for n, r in acts.items() if len(r["exercised_by"]) == ceiling)},
        "test_d2::lung_water_acs": {
            "was": SUPERSEDED_ACS_VERDICT["was"],
            "is_now": contrib["L <- lung_water_clearance"]["per_family"]["acs"]["verdict"],
            "class": SUPERSEDED_ACS_VERDICT["class"], "reason": SUPERSEDED_ACS_VERDICT["reason"],
            "the_class_still_has_an_example": sorted(
                f"{name} @ {family}" for name, entry in contrib.items()
                for family, cell in entry["per_family"].items() if cell["verdict"] == mm.ACTIVATED_NOT_DEMONSTRATED)},
        "test_d6::specific_gate_in_acs": {
            "was": ["aux.lactate_excess_mmol_l <- lactate_kinetics"], "is_now": list(acs_gate["writes_changed"]),
            "class": "ARRIVAL_REPRESENTATION", "reason": SPECIFIC_GATE_LOST_IN_ACS,
            "re_anchored_on": [f"{family}/{case}" for family, case in SPECIFIC_GATE_CASES]},
        "test_d7::written_and_not_read": {
            "was": ["L <- lung_water_clearance", "aux.mechanics_efficiency <- respiratory_mechanics"],
            "is_now": sorted(cross["written_and_not_read"]), "class": "ARRIVAL_REPRESENTATION",
            "reason": "la celda del agua pulmonar del ACS dejó esta clase; el conjunto sigue sin estar vacío"},
        "test_e3::orders_without_a_common_pathway": {
            "was": {"asthma": ["oxygen"]},
            "is_now": {k: list(v) for k, v in sorted(
                inter["orders_that_move_the_observable_through_no_common_pathway"].items())},
            "class": "ARRIVAL_REPRESENTATION",
            "reason": "el oxígeno del ACS ya no cambia ninguna escritura común: ese paciente llega sin deuda"},
        "test_e6::lung_water_acs": {"was": SUPERSEDED_ACS_VERDICT["was"],
                                    "is_now": SUPERSEDED_ACS_VERDICT["is_now"], "class": "ARRIVAL_REPRESENTATION",
                                    "reason": "la misma celda que test_d2; la orden que la mueve no cambió"},
        "test_g3::l3b_ceiling_in_acs": {
            "was": True, "is_now": mm.demand_sensitivity("acs", "acs_70f_left_main")[
                "l3b_is_at_its_ceiling_in_every_minute"],
            "class": "ARRIVAL_REPRESENTATION",
            "reason": "ACS cambió de capa: su déficit de L4 vale ahora 0 en todos los minutos, y sigue llevando la "
                      "coordenada por una sola capa",
            "also_census": "cases[0] de ACS pasó de acs_70f_left_main a acs_54m_inferior"},
        "invariance::census": {"was": 10, "is_now": census, "class": "CENSUS",
                               "reason": "el mismo censo, visto desde la otra medición"},
        "invariance::acs_70f_left_main": {
            "was": "59be7ffcbe2c9e2c", "is_now": "77c7cae87b6f2c55", "class": "ARRIVAL_REPRESENTATION",
            "reason": "cinco campos del arribo cambiaron y ninguna línea del núcleo; con el arribo histórico el "
                      "núcleo de hoy reproduce el valor original byte a byte"},
    }


def successor_record() -> dict:
    """El registro sellado de esta sucesión, bajo el contrato `P3-388`. Determinista: no lee el reloj."""
    import pathlib
    import historical_records as hr
    from test_core_stage import NEWEST as newest
    root = pathlib.Path(__file__).resolve().parent
    figures = superseded_figures()
    generating_code = {"clinical_core": newest.amended_core_digest_now(),
                       "runtime_shadow_families.py": hr.file_sha256(root / "runtime_shadow_families.py"),
                       "test_mechanism_matrix_analysis.py": hr.file_sha256(root / "test_mechanism_matrix_analysis.py"),
                       "test_family_consolidation_analysis.py": hr.file_sha256(
                           root / "test_family_consolidation_analysis.py")}
    body = {
        "record_type": "MEASUREMENT_SUCCESSION",
        "statement": "La matriz de mecanismos comunes, medida de nuevo tras la reparación de TD-597. No certifica "
                     "nada, no elige dueño de la coordenada, no aprueba ninguna magnitud y no amplía ninguna "
                     "autoridad.",
        "decision_reference": "mandato docente del 2026-12-30, punto 2 (TD-803 y TD-623)",
        "date": "2026-12-30",
        "succeeds_a_code_pin": {
            "why_supersedes_is_null": "El antecesor no es un archivo de docs/revision/ sino dos pines en código, y el "
                                      "contrato exige que `supersedes` nombre un registro ya indexado. Los antecesores "
                                      "van aquí, con sus valores literales, y no se tocan.",
            "pins": {"test_mechanism_matrix_analysis.py": {"MEASURED": {"cases": M["cases"]}},
                     "test_family_consolidation_analysis.py": {
                         "MEASURED": dict(fca.MEASURED)},
                     "test_mechanism_matrix.py": "los veredictos de ACS fijados en línea en las ocho pruebas"},
            "still_in_the_modules_byte_for_byte": True,
        },
        "measured_on": {"candidate": "the Amendment 7 candidate core", "core_digest": newest.amended_core_digest_now(),
                        "environment": "python3.11, pytest con la vista previa de certificación "
                                       "(MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_7 y "
                                       "-p test_core_certification_preview), sin red",
                        "why_the_preview": "sin ella el portón de linaje salta este archivo entero: las ocho fallas "
                                           "sólo son visibles con la vista previa, que no las causa",
                        "lineage_status": "PHASE2_AMENDMENT_7 sigue CANDIDATE: este registro no la certifica"},
        "cause": {"commit": "1e74fed4", "debt": "TD-597",
                  "what": "el adaptador de ACS dejó de devolver una referencia fija de la Fase 2 y pasó a leer el "
                          "caso que se está atendiendo",
                  "why_it_hid": "la sbp 104 de la referencia fija es exactamente la de acs_70f_left_main"},
        "superseded_figures": figures,
        "classes_found": {"INFRASTRUCTURE": 0,
                          "CENSUS": sum(1 for row in figures.values() if row["class"] == "CENSUS"),
                          "ARRIVAL_REPRESENTATION": sum(1 for row in figures.values()
                                                        if row["class"] == "ARRIVAL_REPRESENTATION"),
                          "PHYSIOLOGY": 0},
        "physiology_is_unchanged": {
            "how_it_was_measured": "con el arribo histórico, el núcleo del candidato de la Enmienda 7 reproduce el "
                                   "BEFORE de cc3dede byte a byte, los diez casos y el digesto del conjunto",
            "where": "test_phase2_amendment_4_invariance.py::"
                     "test_every_family_derives_exactly_what_it_derived_before_the_amendment",
            "second_measurement": "revertir SÓLO el adaptador de ACS en memoria deja los dos archivos en verde, sin "
                                  "tocar clinical_core/"},
        "open_finding": "TD-804: el arribo certificado de ACS no lee la severidad de llegada que la referencia fija "
                        "llevaba; es una decisión clínica, no una cifra que reajustar",
        "provenance": None,
    }
    body["provenance"] = hr.provenance(
        record_id=SUCCESSOR_RECORD_ID, generating_code=generating_code,
        source_data={k: v for k, v in body.items() if k != "provenance"}, generated_on="2026-12-31",
        supersedes={"record": SUCCESSOR_RECORD_V2,
                    "file_sha256": hr.file_sha256(root / "docs" / "revision" / SUCCESSOR_RECORD_V2)})
    return hr.seal(body)


def test_i1_the_successor_record_is_sealed_and_says_what_it_succeeds():
    """El registro de la sucesión existe, está sellado, dice lo que el árbol mide y nombra los pines sin tocarlos.

    La igualdad byte a byte está condicionada al **mismo código generador**, que es la regla 3 del contrato `P3-388`;
    lo que se exige siempre es que **el contenido** siga siendo lo que el árbol mide — aquí, las diez cifras
    superadas, recalculadas en cada corrida. Ver la nota de
    `test_phase2_amendment_4_invariance._assert_the_record_still_says_what_the_tree_measures`, que es la misma regla
    escrita una sola vez.
    """
    import json
    import pathlib
    import historical_records as hr
    import test_phase2_amendment_4_invariance as inv
    stored = json.loads((pathlib.Path(__file__).resolve().parent / "docs" / "revision"
                         / SUCCESSOR_RECORD).read_text(encoding="utf-8"))
    assert hr.record_problems(stored) == []
    inv._assert_historical_and_live_measurement(stored, successor_record(), SUCCESSOR_RECORD,
                                               "test_mechanism_matrix.py::test_i1_the_successor_record_is_sealed_and_says_what_it_succeeds")
    # *[2026-12-31, `TD-902`]* Nombra a la representación anterior, que sigue indexada con sus bytes.
    root = pathlib.Path(__file__).resolve().parent
    assert stored["provenance"]["supersedes"] == {
        "record": SUCCESSOR_RECORD_V2,
        "file_sha256": hr.file_sha256(root / "docs" / "revision" / SUCCESSOR_RECORD_V2)}
    previous = json.loads((root / "docs" / "revision" / SUCCESSOR_RECORD_V2).read_text(encoding="utf-8"))
    assert hr.record_problems(previous) == [] and previous["superseded_figures"] == stored["superseded_figures"], \
        "las diez cifras no se movieron: la sucesión es sólo de procedencia"
    assert stored["classes_found"] == {"INFRASTRUCTURE": 0, "CENSUS": 2, "ARRIVAL_REPRESENTATION": 8, "PHYSIOLOGY": 0}
    assert len(stored["superseded_figures"]) == 10
    assert stored["succeeds_a_code_pin"]["pins"][
        "test_mechanism_matrix_analysis.py"]["MEASURED"]["cases"] == M["cases"] == 10
    assert hr.index_problems() == []


def test_i2_the_successor_measurement_still_bites_when_the_arrival_moves():
    """Mordida: devolver a ACS el arribo de la referencia fija hace caer **todas** las cifras nuevas.

    Es el experimento de atribución convertido en control. Se hace en memoria, sobre el propio objeto del adaptador, y
    la prueba lo deshace al salir: `clinical_core/` no se toca, y una prueba aparte lo comprueba con git.
    """
    from clinical_core import acs_reference
    adapter = rsf.ADAPTERS["acs"]
    kept_cases, kept_anchors = rsf.AcsIschaemiaAdapter.cases, rsf.AcsIschaemiaAdapter.anchors
    try:
        rsf.AcsIschaemiaAdapter.cases = ("acs_70f_left_main",)
        rsf.AcsIschaemiaAdapter.anchors = lambda self, case_id, point, state=None: acs_reference.anchors(
            point if point in rsf.POINTS else "midpoint")
        _clear_matrix_caches()
        assert adapter.anchors("acs_70f_left_main", rsf.COMMITTED).pump_reserve == 0.5
        acts = mm.activation()
        assert max(len(row["exercised_by"]) for row in acts.values()) == fca.MEASURED["exercise_ceiling"] == 2
        assert sum(len(a.cases) for a in rsf.ADAPTERS.values()) == M["cases"] == 10
        verdict = mm.contribution()["L <- lung_water_clearance"]["per_family"]["acs"]["verdict"]
        assert verdict == SUPERSEDED_ACS_VERDICT["was"] != SUPERSEDED_ACS_VERDICT["is_now"]
        gate = mm.ablation_sweep("acs", "acs_70f_left_main")["fields"]["debt_to_lactate_gain"]
        assert gate["writes_changed"] == ("aux.lactate_excess_mmol_l <- lactate_kinetics",)
        assert set(mm.activation_versus_contribution()["written_and_not_read"]) == {
            "L <- lung_water_clearance", "aux.mechanics_efficiency <- respiratory_mechanics"}
        assert mm.intervention_versus_exercise()["orders_that_move_the_observable_through_no_common_pathway"] == {
            "asthma": ("oxygen",)}
        assert mm.demand_sensitivity("acs", "acs_70f_left_main")["l3b_is_at_its_ceiling_in_every_minute"] is True
    finally:
        rsf.AcsIschaemiaAdapter.cases, rsf.AcsIschaemiaAdapter.anchors = kept_cases, kept_anchors
        _clear_matrix_caches()
    # y al salir, la matriz vuelve a dar la medición sucesora, caso por caso y cifra por cifra
    assert sum(len(a.cases) for a in rsf.ADAPTERS.values()) == MS["cases"] == 15
    assert max(len(row["exercised_by"]) for row in mm.activation().values()) == 3
    assert mm.contribution()["L <- lung_water_clearance"]["per_family"]["acs"]["verdict"] == \
        SUPERSEDED_ACS_VERDICT["is_now"]


def test_i3_the_core_is_not_edited_by_any_of_this():
    """Ni una línea de `clinical_core/` cambió: se comprueba contra git, no de palabra."""
    import pathlib
    import subprocess
    root = pathlib.Path(__file__).resolve().parent
    done = subprocess.run(["git", "diff", "--numstat", "--", "clinical_core/"], capture_output=True, text=True,
                          cwd=root)
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip() == "", done.stdout
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
