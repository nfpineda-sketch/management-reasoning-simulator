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
