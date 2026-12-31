"""`COORD-D1` y `MECH-D1`: las dos reglas de reemplazo fijadas con su control, y las tres distinciones medidas.

LA REGLA DE ESTE ARCHIVO. Una regla de reemplazo se verifica por **identidad** -- `derive` devuelve exactamente una de
las dos cuentas y no una composición --, y una identidad sólo demuestra algo si las dos cuentas **difieren**. Por eso
cada identidad va con la medición del gap que la hace no vacua, y donde el gap se cierra la prueba **lo dice** en vez
de pasar: el máximo coincide con el reemplazo en 48 de los 366 minutos, y eso queda medido y declarado, no escondido.

Y nada se enciende. La fisiología ácido-base de GI **no** se cambia: sus consecuencias se miden sobre una copia local
de prueba, y una prueba comprueba después que los seis perfiles publicados siguen idénticos campo a campo.
"""
import ast
import dataclasses
import pathlib

import pytest

import runtime_shadow as rs
import runtime_shadow_families as rsf
import test_mechanism_matrix_analysis as mm
import test_single_source_rules_analysis as ss
# El portón en sus DOS alcances: las fixtures de esta página son de módulo y una de módulo se prepara antes que una
# autouse de función, así que sin el de módulo la página se saltaría después de pagar la medición entera (`TD-217`).
from test_lineage_gate import lineage_gate, lineage_gate_module  # noqa: F401

M = ss.MEASURED


@pytest.fixture(scope="module")
def rate():
    return ss.respiratory_rate_rule()


@pytest.fixture(scope="module")
def mind():
    return ss.consciousness_rule()


@pytest.fixture(scope="module")
def consequences():
    return ss.gi_acid_base_consequences()


@pytest.fixture(scope="module")
def bands():
    return ss.compensation_bands()


# -- 0 · Lo que este ciclo NO cambia y NO enciende -----------------------------------------------------------------

def test_a1_nothing_is_widened_chosen_or_turned_on():
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert ss.GI_ACID_BASE_TURNED_ON is False
    assert ss.CHOSEN_COORDINATE_OWNER is None
    assert ss.APPROVED_MAGNITUDE is None
    assert ss.CLINICALLY_APPROVED is False
    assert ss.EDITS_THE_CORE is False
    assert ss.FACULTY_REVIEWED is False
    assert ss.mech_d1_recommendation()["chosen"] is None
    assert ss.mech_d1_recommendation()["state"] == "OPEN_FOR_FACULTY_DECISION"


def test_a2_the_module_only_reads():
    tree = ast.parse(pathlib.Path(ss.__file__).read_text(encoding="utf-8"))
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


def test_a3_the_published_profiles_are_untouched_after_the_control_copies(consequences, mind):
    """Las copias de control son locales: los seis perfiles publicados siguen idénticos campo a campo después."""
    from clinical_core import derived as dv

    for family, adapter in sorted(rsf.ADAPTERS.items()):
        published = adapter.profile(rsf.COMMITTED)
        for field in dataclasses.fields(published):
            assert getattr(published, field.name) == getattr(adapter.profile(rsf.COMMITTED), field.name)
        if family == ss.GI_FAMILY:
            for name in ss.ACID_BASE_TRIPLE:
                assert getattr(published, name) is None, f"{name} quedó encendido en GI"
            assert published == dv.DEFAULT_PROFILE
        assert published.amendment_2 is None, f"{family}: la Enmienda 2 quedó declarada"


# -- 1 · Las dos reglas, localizadas en el núcleo ------------------------------------------------------------------

def test_b1_both_replacement_rules_are_found_inside_derive():
    """El sitio no se escribe a mano: se busca. Y se comprueba que cada una es una **reasignación**, no una suma."""
    sites = ss.rule_sites()
    assert len(ss.REPLACEMENT_RULES) == M["replacement_rules_in_the_core"] == 2
    for field in ("respiratory_rate", "consciousness_level"):
        assert sites[field], f"no se encontró la regla de {field} dentro de derive"
        for site in sites[field]:
            assert site["is_a_plain_reassignment"], (field, site)
            assert not site["names_the_replaced_variable"], (
                f"{field}: la asignación nombra la variable que reemplaza, así que compone en vez de reemplazar")
    assert sites["respiratory_rate"][0]["condition"] == "acid_base_active(profile)"


# -- 2 · LA REGLA DE LA FRECUENCIA RESPIRATORIA ---------------------------------------------------------------------

def test_c1_exactly_one_metabolic_account_reaches_the_respiratory_rate(rate):
    """La afirmación formal: en cada minuto de cada familia, `derive` devuelve exactamente una cuenta nombrada."""
    assert rate["families_on_neither"] == ()
    assert len(rate["families_on_the_acid_account"]) == M["families_on_the_acid_account"] == 5
    assert len(rate["families_on_the_lactate_account"]) == M["families_on_the_lactate_account"] == 1
    assert rate["families_on_the_lactate_account"] == ("gi_bleed",)
    assert rate["minutes_measured"] == M["minutes_the_respiratory_rate_rule_was_measured_over"] == 366
    for family, row in rate["per_family"].items():
        if row["acid_base_physiology_declared"]:
            assert row["minutes_derive_equals_the_acid_account"] == row["minutes"], family
        else:
            assert row["minutes_derive_equals_the_lactate_account"] == row["minutes"], family


def test_c2_the_identity_is_not_vacuous_because_the_two_accounts_differ(rate):
    """Si las dos cuentas coincidieran, la identidad no demostraría nada. Medido: difieren, y cuánto."""
    for family, row in rate["per_family"].items():
        if not row["acid_base_physiology_declared"]:
            continue
        gap = row["the_two_accounts_differ_by"]
        assert gap["max"] > 0.0, family
        assert row["minutes_the_two_accounts_coincide"] < row["minutes"], family


def test_c3_negative_control_every_composition_would_give_another_number(rate):
    """El control de la regla. Una suma de las dos cuentas se aparta al menos **6,0 /min** de lo que `derive` devuelve,
    en toda familia y todo minuto, así que la identidad falla ante ella. Y el límite de lo que la identidad demuestra
    se **declara** en vez de esconderse: un **máximo** coincide con el reemplazo en 48 de los 366 minutos --allí donde
    la cuenta del ácido resulta ser la mayor de las dos-- y en esos minutos la identidad **no** distingue reemplazo de
    máximo. En los otros 318 sí.

    *[`TD-1001`, 2026-12-31: el **máximo** coincide ahora en **62** de los 366 minutos y la identidad distingue en los
    otros **304** (antes 48 y 318). No cambió nada de lo que esta prueba protege --la SUMA sigue excluida en los 366
    minutos y su distancia mínima sigue siendo 6,0 /min--: lo que cambió es la corrida de ACS con la que se mide.
    `TD-597` (`1e74fed4`, 2026-12-29) reparó el adaptador de ACS, que declaraba **un** caso y devolvía una referencia
    fija de la Fase 2 cuya sbp = 104 era por coincidencia la de `acs_70f_left_main`; desde esa reparación
    `acs_54m_inferior` ancla con **su propio arribo**, y con él la cuenta del ácido es la mayor en los 61 minutos de la
    corrida en vez de en 47. Los otros cinco aportes no se movieron: opioide 1, y 0 en asma, edema, embolia y
    hemorragia digestiva. Medido, no supuesto: en `1e74fed4^` esta prueba pasa y con `1e74fed4` falla.]*
    """
    assert rate["compositions_the_identity_excludes_in_every_minute"] == ("SUM",)
    assert len(rate["compositions_the_identity_excludes_in_every_minute"]) == M[
        "compositions_the_identity_excludes_in_every_minute"]
    assert rate["smallest_distance_per_composition"]["SUM"] == M[
        "smallest_distance_of_the_sum_composition_breaths_per_min"] == 6.0
    coincide = rate["minutes_each_composition_coincides_with_derive"]
    assert coincide["SUM"] == M["minutes_the_sum_composition_coincides_with_derive"] == 0
    assert coincide["MAXIMUM"] == M["minutes_the_maximum_composition_coincides_with_derive"] == 62
    assert coincide["MEAN"] == M["minutes_the_mean_composition_coincides_with_derive"] == 1
    assert coincide["MAXIMUM"] < rate["minutes_measured"], "si coincidiera siempre, la identidad sería vacua"


# -- 3 · LA REGLA DE LA CONSCIENCIA, la segunda ---------------------------------------------------------------------

def test_d1_the_direct_ladders_reach_consciousness_and_the_amendment_replaces_them(mind):
    """Las dos mitades, y las dos medidas: con el perfil publicado la escalera mueve el nivel, y con la copia de
    control la **misma** perturbación lo deja quieto. Las dos escaleras, no una."""
    assert len(mind["ladders_replaced"]) == M["ladders_replaced_by_the_amendment"] == 2
    assert set(mind["ladders_replaced"]) == {"pressure_ladder", "oxygen_ladder"}
    for name, row in mind["per_ladder"].items():
        assert row["published"]["the_ladder_moves_consciousness"] is True, name
        assert row["control"]["the_ladder_moves_consciousness"] is False, name
        assert row["minute_was_searched_not_fixed"] is True, name


def test_d2_negative_control_the_level_is_the_amendment_and_not_the_composition(mind):
    """La identidad de la segunda regla, en su propio minuto buscado: el nivel **es** el de la enmienda y **no** el
    máximo compuesto con las escaleras, que es lo que una composición daría. Y el minuto se busca justamente donde los
    dos difieren, porque donde coinciden la identidad no demostraría nada."""
    for name, row in mind["per_ladder"].items():
        identity = row["identity"]
        assert identity["derive_is_the_amendment"] is True, name
        assert identity["derive_is_not_the_composition"] is True, name
        assert identity["the_composed_maximum"] != identity["the_amendment_alone"], name
        assert identity["minute_was_searched_not_fixed"] is True, name


# -- 4 · LAS CONSECUENCIAS DE ENCENDER EL ÁCIDO-BASE EN GI, sin encenderlo --------------------------------------------

def test_e1_there_is_exactly_one_acid_base_physiology_in_the_repository():
    """Cambia la pregunta abierta: no es qué magnitudes usaría GI, es si GI corre la que ya existe."""
    triple = ss.acid_base_triple_across_families()
    assert triple["distinct_physiologies_declared"] == M["distinct_acid_base_physiologies_declared"] == 1
    assert len(triple["families_without_it"]) == M["families_without_the_acid_base_physiology"] == 1
    assert triple["families_without_it"] == ("gi_bleed",)


def test_e2_the_gi_profile_is_the_cores_default_so_turning_it_on_is_not_a_family_change():
    """Y esto decide **dónde** habría que tocar: GI no tiene perfil propio, corre el del núcleo bit a bit."""
    provenance = ss.gi_profile_provenance()
    assert provenance["per_family"]["gi_bleed"]["fields_that_differ_from_the_core_default"] == M[
        "gi_fields_that_differ_from_the_core_default"] == 0
    assert provenance["families_that_are_the_core_default"] == ("gi_bleed",)
    for family, row in provenance["per_family"].items():
        if family != "gi_bleed":
            assert row["fields_that_differ_from_the_core_default"] > 0, family


def test_e3_the_transplant_changes_only_the_respiratory_rate_and_by_how_much(consequences):
    assert consequences["turned_on"] is False
    assert consequences["verdict"] == ss.ONLY_THE_RESPIRATORY_RATE
    for case_id, row in consequences["per_case"].items():
        assert row["derived_fields_that_change"] == ("respiratory_rate",), case_id
        assert len(row["derived_fields_that_change"]) == M["gi_derived_fields_that_the_transplant_changes"]
        assert row["the_digest_changes"] is True, case_id
        assert row["minutes_the_respiratory_rate_changes"] == 59, case_id
    assert consequences["per_case"]["gi_bleed_57m"]["largest_respiratory_rate_change"] == M[
        "largest_respiratory_rate_change_57m"]
    assert consequences["per_case"]["gi_bleed_72f"]["largest_respiratory_rate_change"] == M[
        "largest_respiratory_rate_change_72f"]


def test_e4_what_would_stop_reproducing_is_counted_and_only_read():
    risk = ss.sealed_records_at_risk()
    # TD-481 (2026-12-23): 95 -> 97. Los DOS que lo mueven son los sucesores de los registros de enrutado
    # (`PHASE5_ROUTING_EXECUTION_FREQUENCY_SUCCESSOR.json` y `PHASE5_ROUTED_READER_REACH_SUCCESSOR.json`), que la
    # promoción de la Enmienda 5 obligó a sellar al cambiar una de las tres partes de su código generador. Ninguno
    # lleva frecuencia respiratoria, así que las otras TRES cifras siguen donde estaban, 23, 3 y 480.
    # TD-459 (2026-12-22): 92 -> 95 y 22 -> 23. Los TRES registros que lo mueven son los que la jornada selló y
    # están nombrados: `PHASE5_GI_CLOSURE.json` (que es además el que lleva una frecuencia respiratoria, de ahí el
    # +1 de la segunda cifra), `PHASE5_ROUTED_READER_REACH.json` y `PHASE5_ROUTING_EXECUTION_FREQUENCY.json`.
    # LAS DOS CIFRAS QUE IMPORTAN NO SE MOVIERON: los registros que de verdad GUARDAN la frecuencia del núcleo
    # siguen siendo 3 -- los mismos tres `PHASE3_GI_STAGE_3B_REVIEW_SET*` que la última aserción de esta prueba
    # comprueba por nombre-- y los valores en riesgo siguen siendo 480. Lo que crece es cuántos registros sellados
    # MENCIONAN la familia, que crece con cada registro nuevo sobre la hemorragia digestiva y no pone nada en riesgo.
    # `TD-550` (2026-12-28): 97 -> 103 y 23 -> 28. Deriva **previa a este encargo**: la prueba fallaba igual en
    # `bbf10ca`, comprobado. Son SEIS registros sellados más que mencionan la familia, de ciclos anteriores
    # que no repuntaron el censo. LAS DOS CIFRAS QUE IMPORTAN SIGUEN IGUAL, verificado: los registros que de
    # verdad GUARDAN la frecuencia del núcleo siguen siendo **3** —los tres `PHASE3_GI_STAGE_3B_REVIEW_SET*`,
    # por nombre— y los valores en riesgo siguen siendo **480**. Lo que crece es cuántos registros MENCIONAN
    # la familia, que crece con cada registro nuevo sobre la hemorragia digestiva y no pone nada en riesgo.
    # `TD-1000` (2026-12-31): 103 -> 113 y 28 -> 34, otra vez por lo mismo, y por quinta vez. LA FORMA ERA EL
    # DEFECTO: estas dos cifras cuentan registros sellados que MENCIONAN la familia, y `docs/revision/` **sólo
    # crece** --ningún registro sellado se borra ni se reescribe, que es una regla del repositorio, no una
    # casualidad--, así que una IGUALDAD contra ellas envejece con cada ciclo que sella un registro de hemorragia
    # digestiva, sin que nada de lo que esta prueba protege haya cambiado. Pasan a ser un PISO: lo que se exige es
    # que no BAJEN, porque bajar sí significaría que un registro sellado desapareció. Las dos cifras que de verdad
    # protegen la reproducibilidad siguen siendo igualdades exactas, abajo: **3** registros que guardan la
    # frecuencia del núcleo --los mismos tres `PHASE3_GI_STAGE_3B_REVIEW_SET*`, comprobados por nombre-- y **480**
    # valores en riesgo. Verificado hoy: 113, 34, 3 y 480.
    assert risk["records_that_name_the_family"] >= M["sealed_records_that_name_gi_bleed"] == 113
    assert risk["records_that_also_carry_a_respiratory_rate"] >= M[
        "sealed_records_that_also_carry_a_respiratory_rate"] == 34
    assert len(risk["records_that_store_the_cores_respiratory_rate"]) == M[
        "sealed_records_that_store_the_cores_respiratory_rate"] == 3
    assert risk["stored_core_rate_values"] == M["stored_core_rate_values_at_risk"] == 480
    assert all(name.startswith("PHASE3_GI_STAGE_3B_REVIEW_SET") for name in risk["which"]), risk["which"]


def test_e5_the_live_grant_names_neither_the_respiratory_rate_nor_excludes_it():
    """Un hallazgo del propio expediente: el dominio de la concesión es una lista de permiso de tres campos de presión
    y la FR no está ni en ella ni en las exclusiones. Bajo la autoridad viva la FR la pone el motor heredado."""
    coverage = ss.live_grant_coverage()
    assert coverage["authority_mode"] == "PRESSURE_ONLY"
    assert coverage["domain"] == ("sbp", "dbp", "map")
    assert coverage["respiratory_rate_is_in_the_domain"] is False
    assert coverage["respiratory_rate_is_excluded"] is False
    # `TD-1000` (2026-12-31): antes esto era `== "PHASE2_AMENDMENT_5"`, un pin al ÚLTIMO miembro del linaje, y por
    # eso envejeció dos veces solo --con la Enmienda 6, la 7 y la 8, ninguna de ellas abierta por esta línea de
    # trabajo-- sin que la concesión ni su dominio cambiaran. Lo que hay que proteger no es CUÁL es el miembro más
    # nuevo, sino que el núcleo que la concesión nombra **esté en** el linaje y con el digesto que ese miembro
    # declara: eso es lo que la décima condición de la compuerta exige y no envejece con la etapa que otra línea
    # abra. La condición `certified` se evalúa aparte, en la compuerta, y esta prueba no la toca.
    miembros = {version.version_id: version.digest for version in rs.CORE_LINEAGE}
    assert coverage["core_lineage"]["version_id"] in miembros, coverage["core_lineage"]
    assert coverage["core_lineage"]["digest"] == miembros[coverage["core_lineage"]["version_id"]]


# -- 5 · LAS TRES DISTINCIONES ----------------------------------------------------------------------------------------

def test_f1_the_three_are_defined_over_quantities_the_core_already_computes():
    """Ninguna magnitud nueva y ninguna constante nueva: los dos canales y sus tres cantidades salen del núcleo."""
    assert set(ss.THREE_DEFINITIONS) == {"compensatory_effort", "remaining_reserve", "functional_deficit"}
    assert ss.CHANNELS == ("extraction", "chronotropic")
    source = pathlib.Path(ss.__file__).read_text(encoding="utf-8")
    body = source[source.index("def three_quantities("):source.index("#: Las cuatro bandas")]
    for primitive in ("effective_delivery", "effective_oxygen_deficit", "sympathetic_increment",
                      "sinus_rate_reserve", "sympathetic_drive"):
        assert primitive in body, f"{primitive} no se lee del núcleo"


def test_f2_all_four_compensation_bands_occur_in_the_certified_runs(bands):
    """Y la primera advertencia de la persona docente queda **medida**: hay 480 minutos certificados con esfuerzo
    compensatorio, reserva remanente y déficit funcional CERO. Un paciente compensado **con** carga existe y no es
    raro.

    *[`TD-1001`, 2026-12-31: 120 -> **480** minutos y de 2 a **8** corridas (antes `pulmonary_edema_58m` y
    `pulmonary_embolism_33f` solas). La advertencia docente se contesta igual, y con más material, no con menos. Las
    dos causas son una sola reparación declarada, `TD-597` (`1e74fed4`, 2026-12-29): el adaptador de ACS declaraba
    **un** caso y devolvía una referencia fija de la Fase 2, así que (a) el censo de corridas certificadas pasó de
    **10** a **15** --los seis pacientes de ACS anclan ahora cada uno con su propio arribo-- y (b) `acs_54m_inferior`,
    que con la referencia fija salía 61 minutos en reposo, sale ahora 1 minuto en reposo y 60 compensando. Seis
    corridas de ACS x 60 minutos = 360, más los 120 de antes = 480. Medido, no supuesto: en `1e74fed4^` esta prueba
    pasa y con `1e74fed4` falla. NADA de lo que la prueba protege cambió: las cuatro bandas siguen ocurriendo, las dos
    hemorragias siguen sin capacidad modelada (`test_f3`) y sus 120 minutos con déficit y sin capacidad siguen siendo
    exactamente 120.]*
    """
    assert bands["all_four_bands_occur"] is True
    assert len(bands["minutes_by_band"]) == M["compensation_bands_that_occur"] == 4
    assert bands["minutes_by_band"][ss.COMPENSATED_WITH_LOAD] == M["minutes_of_compensated_load"] == 480
    assert bands["minutes_by_band"][ss.NO_CAPACITY_AT_ALL] == M[
        "minutes_with_a_deficit_and_no_modelled_capacity"] == 120
    assert bands["runs_with_compensated_load"] == ("acs/acs_48m_wellens", "acs/acs_52m_de_winter",
                                                   "acs/acs_54m_inferior", "acs/acs_61m_posterior",
                                                   "acs/acs_66f_nonst", "acs/acs_70f_left_main",
                                                   "pulmonary_edema/pulmonary_edema_58m",
                                                   "pulmonary_embolism/pulmonary_embolism_33f")


def test_f3_in_the_family_with_live_authority_the_reserve_models_no_compensation(bands):
    """Y la asimetría que decide dónde NO se puede decidir: las dos hemorragias corren con reserva 1,0."""
    for key in ("gi_bleed/gi_bleed_57m", "gi_bleed/gi_bleed_72f"):
        assert bands["per_case"][key]["extraction_reserve"] == 1.0, key
        assert bands["per_case"][key]["the_reserve_models_compensation"] is False, key
        assert bands["per_case"][key]["bands"].get(ss.COMPENSATED_WITH_LOAD) is None, key
    assert bands["runs_with_no_modelled_capacity"] == ("gi_bleed/gi_bleed_57m", "gi_bleed/gi_bleed_72f")


def test_f4_the_three_are_distinguishable_and_the_measurement_refines_the_distinction():
    """Tres lecturas, y la primera **corrige** la distinción en vez de asentir: dentro de un canal el esfuerzo y el
    remanente son una sola libertad leída por los dos extremos --la identidad se cumple en TODOS los minutos--, y se
    separan **entre** canales, donde hay minutos con la extracción agotada y el cronotropismo casi intacto."""
    rows = ss.distinguishability()
    within = rows["within_a_channel"]
    assert within["verdict"] == ss.ONE_DEGREE_OF_FREEDOM
    held, checked = within["extraction_identity_effort_plus_remaining_equals_the_capacity"].split("/")
    assert held == checked and int(checked) > 0, within
    held, checked = within["chronotropic_identity_effort_plus_remaining_equals_the_capacity"].split("/")
    assert held == checked and int(checked) > 0, within
    assert rows["across_channels"]["verdict"] == ss.INDEPENDENT
    assert rows["across_channels"]["minutes_with_the_extraction_exhausted_and_chronotropic_reserve_left"] > 0
    assert rows["deficit_against_effort"]["verdict"] == ss.INDEPENDENT
    assert rows["deficit_against_effort"]["runs_with_the_same_effort_and_different_deficits"]


def test_f5_compensation_is_observable_on_one_channel_and_invisible_on_the_other():
    """La segunda advertencia, medida en las dos direcciones y **reutilizando** el mapa de alcance del ciclo anterior."""
    reach = ss.which_of_the_three_reaches_the_observable()["per_quantity"]
    assert reach["chronotropic_effort"]["verdict"] == ss.REACHES_THE_RESIDENT
    assert reach["functional_deficit"]["verdict"] == ss.REACHES_THE_RESIDENT
    assert reach["extraction_effort"]["verdict"] == ss.REACHES_NO_ONE
    assert reach["remaining_reserve"]["verdict"] == ss.REACHES_NO_ONE


# -- 6 · MECH-D1: recomendación, no elección ----------------------------------------------------------------------

def test_g1_the_three_options_are_compared_under_the_three_definitions():
    rows = ss.mech_d1_recommendation()["options"]
    assert set(rows) == {"K1_RESERVE_OWNS_IT", "K2_GRADIENT_OWNS_IT", "K3_DISJOINT"}
    for name, row in rows.items():
        for key in ("sees_the_compensatory_effort", "sees_the_remaining_reserve", "sees_the_functional_deficit"):
            assert isinstance(row[key], bool), (name, key)
        assert row["what_it_asserts_about_the_patient"] and row["cited_cost"], name
    assert rows["K1_RESERVE_OWNS_IT"]["sees_the_functional_deficit"] is True
    assert rows["K1_RESERVE_OWNS_IT"]["sees_the_compensatory_effort"] is False
    assert all(rows["K3_DISJOINT"][key] is False for key in
               ("sees_the_compensatory_effort", "sees_the_remaining_reserve", "sees_the_functional_deficit"))
    assert ss.REJECTED_OPTION == "K0_BOTH_AS_INDEPENDENT_LOADS"


def test_g2_the_recommendation_is_grounded_and_recommends_without_choosing():
    row = ss.mech_d1_recommendation()
    assert row["recommendation"]["verdict"] == ss.DATA_DO_NOT_FORCE
    for key in ("because", "what_the_data_do_exclude", "what_would_measure_the_difference",
                "and_one_option_should_not_be_bundled"):
        assert row["recommendation"][key], key
    assert row["chosen"] is None
    assert "pulmonary_edema" in row["recommendation"]["what_would_measure_the_difference"]
    assert "K2" in row["recommendation"]["and_one_option_should_not_be_bundled"]


def test_g3_the_report_is_returned_and_not_written():
    text = ss.report()
    assert "OPEN_FOR_FACULTY_DECISION" in text
    assert ss.ONLY_THE_RESPIRATORY_RATE in text


def test_g4_the_previous_cycles_measurement_is_reused_and_not_rebuilt():
    """La gráfica de alcance y la compuerta general no se rehacen: se citan y se usan."""
    source = pathlib.Path(ss.__file__).read_text(encoding="utf-8")
    assert "sc.reach_summary(" in source
    assert "mm._open(" in source
    import test_shared_coordinates_analysis as previous
    assert previous.single_source_gate()["verdict"] == previous.ONE_SOURCE
