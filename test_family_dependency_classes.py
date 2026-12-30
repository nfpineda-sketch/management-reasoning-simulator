"""Arnés de la clasificación de dependencias del motor heredado (sólo lectura).

Fija la regla, sus controles sintéticos, las dos señales que se midieron y **no** entran en ella, la frontera de
`NO_EJECUTADO` y la corrección medida de `TD-830`.

Ninguna prueba de aquí asigna una clase a mano: cada aserción es sobre una cifra que la capa **mide**, o sobre una
fila sintética construida a propósito para comprobar que la regla tiene mordida.
"""

from __future__ import annotations

import pytest

import test_family_dependency_classes_analysis as dc


# -- la gobernanza -----------------------------------------------------------------------------------------------
def test_la_capa_declara_lo_que_no_hace():
    assert len(dc.THIS_LAYER_DOES_NOT) >= 6
    assert any("no retira" in text for text in dc.THIS_LAYER_DOES_NOT)
    assert dc.classification_problems() == []


def test_cada_senal_declara_que_no_mide():
    for signal, means in dc.SIGNAL_MEANS.items():
        assert "NO " in means, signal


def test_la_poblacion_se_reutiliza_y_no_se_vuelve_a_derivar():
    import test_phase12_families_analysis as queue
    assert dc.population() == tuple(queue.engine_root_imports())
    assert len(dc.population()) == 33


def test_los_observables_visibles_se_leen_de_un_encuentro_real():
    visible = dc.visible_observables()
    assert len(visible) == 14
    assert "sbp" in visible and "mental_status" in visible


# -- la regla y sus controles ---------------------------------------------------------------------------------
def test_la_regla_esta_escrita_y_cubre_las_siete_salidas():
    """Las dos tuplas tienen los mismos nombres y **no** el mismo orden: `RULE` va en orden de aplicación."""
    assert {name for name, _ in dc.RULE} == set(dc.CLASSES)
    assert len(dc.RULE) == len(dc.CLASSES)
    assert all(because for _, because in dc.RULE)
    # El orden de aplicación sí importa, y se fija por sus dos extremos.
    assert dc.RULE[0][0] == "NO_EJECUTADO"
    assert dc.RULE[-1][0] == "SIN_CLASIFICAR"


def test_cada_clase_es_alcanzable_por_la_regla():
    controls = dc.rule_controls()
    assert controls["every_class_is_reachable"] is True
    assert controls["all_seven_classes_appear"] is True


def test_una_sola_senal_mueve_la_clase():
    controls = dc.rule_controls()
    assert controls["one_signal_moves_the_class"] is True
    assert controls["from_to"] == ("FISIOLOGIA_COMUN", "FISIOLOGIA_ESPECIFICA")


def test_el_minuto_gana_a_una_fase_de_orden():
    """El orden declarado de la regla se aplica: un módulo que corre en el minuto Y en una orden es fisiología."""
    assert dc.rule_controls()["the_minute_beats_an_order_phase"] is True


def test_el_alcance_de_pantalla_no_mueve_ninguna_clase():
    assert dc.rule_controls()["a_screen_reach_changes_nothing"] is True


# -- las dos señales que no discriminan -------------------------------------------------------------------------
def test_el_alcance_de_pantalla_vale_true_en_los_treinta_y_tres():
    found = dc.signals_that_do_not_discriminate()["alcanzado_por_pantalla"]
    assert found["true_in"] == found["of"] == len(dc.population())
    assert found["discriminates"] is False


def test_escribir_un_observable_esta_anticorrelacionado_con_ejecutarse():
    found = dc.signals_that_do_not_discriminate()["escribe_un_observable"]
    assert found["anticorrelated"] is True
    assert found["share_of_writers_never_executed"] > 0.5


def test_el_absurdo_de_la_primera_version_esta_declarado():
    assert "language" in dc.signals_that_do_not_discriminate()["what_a_first_version_gave"]


# -- la clasificación -------------------------------------------------------------------------------------------
def test_la_clasificacion_cubre_la_poblacion_entera():
    found = dc.classification()
    assert found["population"] == len(dc.population())
    assert found["every_module_has_a_class"] is True
    assert sum(found["counts"].values()) == len(dc.population())


def test_ningun_modulo_queda_sin_clasificar():
    """Con la fase medida, la salida `SIN_CLASIFICAR` queda vacía. Existe igual: forzarla sería inventar la medición."""
    assert dc.classification()["counts"]["SIN_CLASIFICAR"] == 0
    assert "SIN_CLASIFICAR" in dc.CLASSES


@pytest.mark.parametrize("module,expected", (
    ("trauma_hemorrhage", "FISIOLOGIA_ESPECIFICA"),
    ("anaphylaxis_reaction", "FISIOLOGIA_ESPECIFICA"),
    ("pe_obstruction", "FISIOLOGIA_ESPECIFICA"),
    ("work_of_breathing", "FISIOLOGIA_COMUN"),
    ("active_order_context", "INTERVENCIONES"),
    ("language", "PRESENTACION"),
    ("unexecuted_items", "ORQUESTACION"),
    ("generated_engine", "NO_EJECUTADO"),
))
def test_la_clase_sale_de_la_fase_y_no_del_nombre(module, expected):
    """Cada caso de aquí es una clase que la **fase** sostiene; se comprueba la fase, no la intuición del nombre."""
    row = dc.classification()["per_module"][module]
    assert row["class"] == expected, (module, row["signals"]["fases"])
    if expected.startswith("FISIOLOGIA"):
        assert dc.PHYSIOLOGY_PHASE in row["signals"]["fases"]
    if expected == "NO_EJECUTADO":
        assert row["signals"]["fases"] == (dc.NEVER,)


def test_las_clases_que_se_apoyan_en_una_sola_fase_van_nombradas():
    found = dc.classification()
    thin = found["classes_resting_on_one_phase"]
    assert thin, "una clasificación sin evidencia fina declarada estaría escondiendo algo"
    for module in thin:
        assert found["per_module"][module]["phases_in_all"] <= 1, module


def test_la_frontera_de_no_ejecutado_esta_declarada_y_no_es_codigo_muerto():
    found = dc.plan_repertoire()
    assert found["this_is_not_dead_code"] is True
    assert len(found["what_the_repertoire_never_asks"]) >= 4
    assert set(found["so_these_modules_fall_there_by_construction"]) == \
        set(dc.classification()["per_class"]["NO_EJECUTADO"])


# -- la corrección de TD-830 --------------------------------------------------------------------------------------
def test_c6_sobreestima_en_una_familia_y_no_en_dos():
    """`TD-830` dijo «dos familias»; medido con las clases, es **una**, y se nombra con su módulo."""
    found = dc.what_it_changes_for_c6()
    assert found["families_whose_c6_is_not_all_physiology"] == ("hypoglycemia",)
    row = found["per_family"]["hypoglycemia"]
    assert row["of_those_not_physiology"] == ("language",)
    assert row["of_those_physiology"] == ()


def test_las_demas_familias_retiran_fisiologia_de_verdad():
    found = dc.what_it_changes_for_c6()
    for family, row in found["per_family"].items():
        if family == "hypoglycemia" or row["c6_value"] == 0:
            continue
        assert row["of_those_physiology"], family
        assert row["of_those_not_physiology"] == (), family


# -- la huella ------------------------------------------------------------------------------------------------
def test_la_huella_es_estable_y_cubre_lo_medido():
    first, second = dc.fingerprint(), dc.fingerprint()
    assert first == second and len(first) == 64
    body = dc.measured()
    assert set(body) >= {"classification", "rule_controls", "signals_that_do_not_discriminate",
                         "plan_repertoire", "what_it_changes_for_c6", "execution_census"}


# -- los planes de retiro -------------------------------------------------------------------------------------
def test_ningun_modulo_de_fisiologia_del_motor_es_retirable_hoy():
    found = dc.retirement_plans()
    assert found["blocked_by"]["so_no_engine_module_can_be_retired"] is True
    assert found["blocked_by"]["common_core_runtime_authority"] is False
    assert found["blocked_by"]["common_view_readers"] == 0
    plan = found["plans"]["los módulos de fisiología del motor heredado"]
    assert plan["retirable_today"] is False
    assert "decisión docente" in plan["condition_to_retire"]


def test_retirar_la_capa_de_medicion_no_cambia_ninguna_cifra():
    plan = dc.retirement_plans()["plans"]["la capa de medición de esta fase"]
    assert plan["retirable_today"] is True
    assert plan["figure_that_would_change"].startswith("ninguna")


def test_la_unica_cifra_que_cambiaria_es_c6_de_hypoglycemia():
    plan = dc.retirement_plans()["plans"]["la atribución de C6 de `hypoglycemia`"]
    figure = plan["figure_that_would_change"]
    assert figure == {"criterion": "C6", "family": "hypoglycemia", "before": 1, "after": 0}
    assert plan["what_is_not_retired"].startswith("el módulo `language`")
