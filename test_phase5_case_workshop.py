"""El taller de casos: que los cuatro verbos hagan algo, que los huecos se declaren y que ningún estado autorice.

Cada verbo con su control: generar deja huecos **sin rellenar**; revisar distingue un hueco de un valor heredado;
modificar **falla cerrado** ante una ruta que el caso no tiene; y probar dice que no se ancla cuando una modificación
vacía un valor que la regla lee. Ninguna prueba escribe narrativa, ninguna llama a un modelo y ninguna aprueba nada.
"""
from __future__ import annotations

import pytest

import case_workshop as cw
import curricular_program as cp
import curricular_registry as cr

FAMILIA = "gi_bleed"
COMPETENCIA = "R1-05"


@pytest.fixture(scope="module")
def propuesta():
    programa = cr.programs()["EMERGENCY_MEDICINE_REFERENCE"]
    return cp.propose(programa, COMPETENCIA, training_level=2, family=FAMILIA)


@pytest.fixture(scope="module")
def generado(propuesta):
    return cw.generate(propuesta, case_id="gi_bleed_workshop_01", family=FAMILIA)


# -- generar ---------------------------------------------------------------------------------------------------

def test_a1_el_esqueleto_sale_de_la_propuesta_y_de_una_plantilla_declarada(generado, propuesta):
    assert generado["state"] == "GENERATED"
    assert generado["case"]["id"] == "gi_bleed_workshop_01"
    assert generado["template"]["case_id"].startswith(FAMILIA)
    assert "declarado y no elegido" in generado["template"]["why"]
    assert generado["from_the_proposal"]["competency"] == propuesta.get("competency")


def test_a2_la_narrativa_queda_como_hueco_y_no_se_rellena(generado):
    """Lo que un modelo escribiría no se escribe: se declara, campo por campo."""
    assert sorted(generado["narrative_gaps"]) == sorted(cw.NARRATIVE_FIELDS)
    for campo in cw.NARRATIVE_FIELDS:
        assert campo not in generado["case"], campo
        assert "no lo escribe" in generado["narrative_gaps"][campo]


def test_a3_lo_heredado_va_marcado_como_heredado(generado):
    assert set(generado["inherited_from_the_template"]) == set(cw.DECLARATIVE_FIELDS) - {"id"}
    # Y de verdad viene de la plantilla: el bloque del motor nombra la misma familia.
    assert generado["case"]["engine"]["family"] == FAMILIA


# -- revisar ---------------------------------------------------------------------------------------------------

def test_b1_la_revision_distingue_un_hueco_de_un_valor_heredado(generado):
    found = cw.review(generado)
    assert found["narrative_gaps_to_write"] == sorted(cw.NARRATIVE_FIELDS)
    assert found["inherited_values_to_confirm"] == generado["inherited_from_the_template"]
    assert found["narrative_gaps_to_write"] != found["inherited_values_to_confirm"]
    assert found["observable_values"], "la revisión tiene que poder mirar los observables"


def test_b2_revisar_no_aprueba_nada(generado):
    found = cw.review(generado)
    assert found["ready_to_probe"] is True
    assert found["ready_for_a_resident"] is False
    assert "no aprueba" in found["what_review_does_not_do"]


# -- modificar -------------------------------------------------------------------------------------------------

def test_c1_modificar_registra_el_valor_anterior(generado):
    antes = generado["case"]["observable"]["hr"]
    found = cw.modify(generado, {"observable.hr": 118})
    assert found["state"] == "MODIFIED"
    assert found["applied_changes"] == {"observable.hr": {"was": antes, "now": 118}}
    # Y no muta el borrador de entrada: el original conserva su valor.
    assert generado["case"]["observable"]["hr"] == antes


def test_c2_una_ruta_que_el_caso_no_tiene_falla_cerrado(generado):
    """Inventar un campo nuevo no es modificar un caso: es escribir otro, y eso no pasa por aquí."""
    for ruta in ("observable.no_existe", "inventado.algo", "engine.tampoco"):
        with pytest.raises(KeyError):
            cw.modify(generado, {ruta: 1})


# -- probar ----------------------------------------------------------------------------------------------------

def test_d1_el_esqueleto_heredado_de_una_plantilla_que_se_ancla_se_ancla(generado):
    found = cw.probe(cw.modify(generado, {"observable.hr": 118}))
    assert found["the_template_anchors"] is True, found["why_the_template_would_not_anchor"]
    assert found["the_skeleton_is_anchorable"] is True
    assert found["declarative_fields_missing"] == []
    assert found["changes_that_touched_a_value_the_rule_reads"] == ["observable.hr"]
    assert found["narrative_still_missing"] == sorted(cw.NARRATIVE_FIELDS)


def test_d2_el_control_negativo_vaciar_un_valor_lo_deja_sin_anclar(generado):
    found = cw.probe(cw.modify(generado, {"observable.hr": None}))
    assert found["changes_that_emptied_a_value"] == ["observable.hr"]
    assert found["the_skeleton_is_anchorable"] is False


def test_d3_probar_no_valida_ni_aprueba(generado):
    found = cw.probe(generado)
    assert "no valida clínicamente" in found["what_probing_does_not_do"]


# -- el circuito entero, y lo que ninguno de sus estados concede --------------------------------------------------

def test_e1_los_cuatro_verbos_seguidos_dejan_sus_cuatro_estados(propuesta):
    found = cw.circuit(propuesta, case_id="gi_bleed_workshop_02", family=FAMILIA,
                       changes={"observable.sbp": 92})
    assert [found[k]["state"] for k in ("generated", "reviewed", "modified", "probed")] == list(cw.STATES)
    assert found["probed"]["the_skeleton_is_anchorable"] is True
    assert found["modified"]["applied_changes"]["observable.sbp"]["now"] == 92


def test_e2_ningun_estado_habilita_el_uso_con_residentes(propuesta):
    found = cw.circuit(propuesta, case_id="gi_bleed_workshop_03", family=FAMILIA)
    for clave in ("generated", "reviewed", "modified", "probed"):
        assert found[clave]["no_state_authorizes"] == cw.NO_STATE_AUTHORIZES
    assert "pasos independientes" in found["and_none_of_them_authorizes"]
    assert found["reviewed"]["ready_for_a_resident"] is False


def test_e3_el_taller_no_llama_a_ningun_modelo_ni_escribe_nada():
    """La frontera: ni modelo ni persistencia, leídas del árbol sintáctico y no del texto."""
    import ast
    import pathlib
    arbol = ast.parse(pathlib.Path(cw.__file__).read_text(encoding="utf-8"))
    nombres = {(n.module or "").split(".")[0] for n in ast.walk(arbol) if isinstance(n, ast.ImportFrom)}
    nombres |= {a.name.split(".")[0] for n in ast.walk(arbol) if isinstance(n, ast.Import) for a in n.names}
    assert "openai" not in nombres and "clinical_core" not in nombres, nombres
    assert not [n for n in ast.walk(arbol) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                and n.func.attr in ("write_text", "write_bytes", "dump")]


# -- F. las doce familias, no una ----------------------------------------------------------------------------------
#
# Hasta el 2026-12-23 este archivo probaba el circuito con UNA familia, `gi_bleed`, y de ahí no se podía saber si el
# taller servía para el banco o sólo para ella. Estas pruebas lo miden sobre las doce.
def _todas_las_familias():
    import clinical_cases
    return sorted(clinical_cases.FAMILIES)


@pytest.fixture(scope="module")
def programa_de_urgencia():
    return cr.programs()["EMERGENCY_MEDICINE_REFERENCE"]


def test_f1_el_circuito_entero_corre_en_las_doce_familias(programa_de_urgencia):
    """Correr no es anclar: lo que se mide aquí es que ninguna familia rompe el circuito, y que las cuatro salidas
    aparecen con su estado. Si una familia no se anclara, se dice en `test_e2` y con el motivo de la regla."""
    for familia in _todas_las_familias():
        propuesta = cp.propose(programa_de_urgencia, COMPETENCIA, training_level=2, family=familia)
        salida = cw.circuit(propuesta, case_id=f"{familia}_ws_e1", family=familia)
        assert [salida[clave]["state"] for clave in ("generated", "reviewed", "modified", "probed")] == list(cw.STATES)
        assert salida["probed"]["declarative_fields_missing"] == [], familia
        assert salida["probed"]["narrative_still_missing"] == sorted(cw.NARRATIVE_FIELDS), familia
        assert salida["reviewed"]["ready_for_a_resident"] is False, familia
        assert salida["probed"]["no_state_authorizes"] == cw.NO_STATE_AUTHORIZES, familia


def test_f2_de_las_treinta_y_una_variantes_dos_no_anclan_y_la_causa_es_la_misma(programa_de_urgencia):
    """Medido, no supuesto, y leído de la regla certificada del arribo: `bradycardia_avb3_78f` declara bloqueo AV
    completo y `anaphylaxis_63m_betablocked` declara fibrilación auricular, y la regla sólo ancla un arribo sinusal.
    No es un defecto del taller: es el alcance de la regla, y el taller lo nombra con sus palabras."""
    anclan, no_anclan = [], []
    for familia in _todas_las_familias():
        for plantilla in cw.templates_of(familia):
            (anclan if plantilla["anchors"] else no_anclan).append(plantilla)
    assert len(anclan) + len(no_anclan) == 31, len(anclan) + len(no_anclan)
    assert [p["case_id"] for p in no_anclan] == ["anaphylaxis_63m_betablocked", "bradycardia_avb3_78f"]
    for plantilla in no_anclan:
        assert any("only a sinus arrival is anchored" in motivo for motivo in plantilla["why_it_would_not_anchor"])


def test_f3_la_plantilla_por_omision_de_una_familia_puede_no_anclar_y_el_taller_lo_dice(programa_de_urgencia):
    """El defecto que esto encontró: la plantilla por omisión es la primera por id, y en `bradycardia` ésa es
    justamente la que no ancla, así que la familia entera parecía inservible. En `anaphylaxis` no se veía porque la
    primera sí ancla."""
    propuesta = cp.propose(programa_de_urgencia, COMPETENCIA, training_level=2, family="bradycardia")
    salida = cw.circuit(propuesta, case_id="bradycardia_ws_e3", family="bradycardia")
    assert salida["generated"]["template"]["case_id"] == "bradycardia_avb3_78f"
    assert salida["probed"]["the_template_anchors"] is False
    assert salida["probed"]["the_skeleton_is_anchorable"] is False
    assert any("Complete AV block" in motivo
               for motivo in salida["probed"]["why_the_template_would_not_anchor"])
    # y la revisión ofrece las alternativas, sin elegir ninguna
    assert salida["reviewed"]["templates_that_anchor"] == ["bradycardia_bb_54f", "bradycardia_ccb_68m",
                                                           "bradycardia_hyperk_63m"]
    assert [p["case_id"] for p in salida["reviewed"]["templates_that_do_not_anchor"]] == ["bradycardia_avb3_78f"]


def test_f4_con_una_plantilla_anclable_pedida_la_misma_familia_si_se_ancla(programa_de_urgencia):
    propuesta = cp.propose(programa_de_urgencia, COMPETENCIA, training_level=2, family="bradycardia")
    salida = cw.circuit(propuesta, case_id="bradycardia_ws_e4", family="bradycardia",
                        template_id="bradycardia_bb_54f")
    assert salida["generated"]["template"]["case_id"] == "bradycardia_bb_54f"
    assert salida["generated"]["template"]["it_was_asked_for"] is True
    assert salida["probed"]["the_template_anchors"] is True
    assert salida["probed"]["the_skeleton_is_anchorable"] is True


def test_f5_la_plantilla_por_omision_no_cambio(programa_de_urgencia):
    """La elección por omisión es declarada y sigue siendo la misma: pedir una plantilla es una capacidad nueva, no
    un cambio de la anterior. Si esto cambiara, los esqueletos de antes dejarían de ser reproducibles."""
    for familia in _todas_las_familias():
        propuesta = cp.propose(programa_de_urgencia, COMPETENCIA, training_level=2, family=familia)
        generado = cw.generate(propuesta, case_id=f"{familia}_ws_e5", family=familia)
        assert generado["template"]["case_id"] == cw.templates_of(familia)[0]["case_id"], familia
        assert generado["template"]["it_was_asked_for"] is False


def test_f6_una_plantilla_que_la_familia_no_tiene_falla_cerrado(programa_de_urgencia):
    propuesta = cp.propose(programa_de_urgencia, COMPETENCIA, training_level=2, family="gi_bleed")
    with pytest.raises(KeyError) as fallo:
        cw.generate(propuesta, case_id="x", family="gi_bleed", template_id="acs_48m_wellens")
    assert "gi_bleed_57m" in str(fallo.value), "y dice cuáles tiene, en vez de caer en otra"


def test_f7_el_inventario_enumera_y_no_recomienda():
    """La IA propone; la persona docente confirma. El inventario no puede traer una elección hecha."""
    for plantilla in cw.templates_of("bradycardia"):
        assert set(plantilla) == {"case_id", "anchors", "why_it_would_not_anchor"}, sorted(plantilla)
