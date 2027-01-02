"""P15-02 (`TD-2750`): que la lista derivada de guardas dependientes del linaje diga la verdad, y que muerda.

La medición vive en `test_lineage_dependent_guards_analysis.py`; aquí se comprueba. Cada prueba exige una afirmación
que se pueda **romper**.

LO QUE ESTA CAPA NO HACE. No promueve ninguna enmienda, no escribe ningún registro, no regenera ningún documento, no
toca `clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`, `validation/`, los baselines, las
concesiones, las instantáneas, `runtime_authority.py` ni `substitution_site/`. No enciende ninguna bandera. No
introduce ni un `skip`, ni un `xfail`, ni una deselección, ni una excepción, ni una tolerancia.
"""
from __future__ import annotations

import ast
import pathlib

import runtime_shadow as rs
import runtime_shadow_evidence as ev
import test_lineage_dependent_guards_analysis as g

ROOT = pathlib.Path(__file__).resolve().parent


# == a · la lista es DERIVADA del árbol, y es una lista y no el árbol =============================================

def test_a1_el_censo_lee_la_raiz_y_los_candidatos_son_una_minoria():
    """El método descartado, con su cifra: el cierre transitivo de importaciones señalaba al 93 % del árbol."""
    assert g.problems() == [], g.problems()
    census = g.candidate_census()
    assert census["test_modules_in_the_root"] > 900, census["test_modules_in_the_root"]
    assert census["name_a_seam_directly"] + census["do_not_name_any_seam"] == census["test_modules_in_the_root"]
    # Una lista útil es una minoría del árbol; si algún día no lo fuera, el vocabulario de costuras estaría roto.
    assert census["name_a_seam_directly"] < census["test_modules_in_the_root"] * 0.5, census["name_a_seam_directly"]
    assert census["name_a_seam_directly"] > 100, "el vocabulario no puede quedarse corto sin decirlo"


def test_a2_la_derivacion_encuentra_TODO_lo_que_se_encontro_a_mano():
    """El control que da sentido a la lista: si perdiera uno solo de los trece, no sustituiría a la búsqueda manual."""
    got = g.covers_the_hand_found_controls()
    assert got["missing"] == (), got["missing"]
    assert len(got["covered"]) == len(got["found_by_hand_modules"]) == 8, got
    # y encuentra bastante más, que es exactamente el punto de `TD-2550`
    assert got["how_many_more_than_the_hand_search"] > 200, got["how_many_more_than_the_hand_search"]


def test_a3_el_censo_no_es_una_lista_escrita_a_mano():
    """No hay ninguna tupla de nombres de módulo que haga de fuente: el censo sale de recorrer la raíz."""
    source = (ROOT / "test_lineage_dependent_guards_analysis.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    literals = []
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and isinstance(node.value, (ast.Tuple, ast.List)):
                    items = [e.value for e in node.value.elts if isinstance(e, ast.Constant)]
                    if any(isinstance(item, str) and item.endswith(".py") for item in items):
                        literals.append(target.id)
    assert literals == [], f"el censo tiene una lista de módulos escrita a mano: {literals}"
    assert ".py" in source and 'glob("test_*.py")' in source, "el censo tiene que recorrer la raíz"


# == b · las costuras se MIDEN, no se declaran ====================================================================

def test_b1_las_siete_costuras_se_mueven_al_falsear_la_lectura():
    got = g.seams_that_move()
    assert got["of"] == len(g.SEAM_PROBES) == 7, got["of"]
    assert got["how_many_move"] == 7, got["did_not_move"]
    for name in got["moved"]:
        assert got["real"][name] != got["falsified"][name], name
    # ninguna sonda se cae: una que lanzara dejaría de medir y se vería aquí
    assert all(kind == "value" for kind, _ in got["real"].values()), got["real"]
    assert all(kind == "value" for kind, _ in got["falsified"].values()), got["falsified"]


def test_b1_control_una_costura_que_no_dependiera_del_linaje_se_clasificaria_como_inmovil():
    """Control positivo: el método distingue. Una sonda que no mira el linaje no puede aparecer como que se mueve."""
    original = dict(g.SEAM_PROBES)
    try:
        g.SEAM_PROBES["control: una constante"] = lambda: 42
        got = g.seams_that_move()
        assert "control: una constante" in got["did_not_move"], got["moved"]
        assert got["how_many_move"] == 7 and got["of"] == 8, got
    finally:
        g.SEAM_PROBES.clear()
        g.SEAM_PROBES.update(original)


def test_b2_la_lectura_falseada_se_devuelve_siempre():
    before = ev.successor_status
    before_status = ev.core_lineage_verdict()["status"]
    from test_core_stage import declared_active_status
    declared, opposite = g.real_and_opposite_status()
    assert declared == declared_active_status()
    assert {declared, opposite} == {rs.CERTIFIED, rs.CANDIDATE}
    for status in (declared, opposite):
        with g.status_reading(status):
            assert ev.successor_status is not before
            assert ev.successor_status(rs.CORE_LINEAGE[-1]) == status
            assert ev.core_lineage_verdict()["status"] == status
        assert ev.successor_status is before
        assert ev.core_lineage_verdict()["status"] == before_status
    # Incluso bajo una lectura falsa instalada, el punto de partida sigue siendo el registro.
    with g.status_reading(opposite):
        assert g.real_and_opposite_status() == (declared, opposite)


def test_b3_la_lectura_falseada_esta_acotada_al_miembro_activo():
    """Acotarla es lo que hace que la medición diga «depende del estado del núcleo ACTIVO» y no otra cosa.

    Sin acotar, una guarda que afirme el estado de un antecesor se pondría roja por una razón distinta de la que se
    mide, y la lista contaría como dependiente algo que no lo es. Los antecesores siguen leyéndose como son: la sexta
    y la séptima `CANDIDATE`, porque sus certificaciones no ocurrieron, y las cinco primeras `CERTIFIED`.
    """
    def estados():
        return {version.version_id: (rs.CERTIFIED if ev._is_the_historical_root(version)
                                     else ev.successor_status(version))
                for version in rs.CORE_LINEAGE}

    declarado, opuesto = g.real_and_opposite_status()
    activo = rs.CORE_LINEAGE[-1].version_id
    with g.status_reading(declarado):
        antes = estados()
    with g.status_reading(opuesto):
        dentro = estados()
    assert dentro[activo] == opuesto and antes[activo] == declarado
    assert dentro[activo] != antes[activo]
    assert {k: v for k, v in dentro.items() if k != activo} == {k: v for k, v in antes.items() if k != activo}
    assert [k for k, v in antes.items() if k != activo and v == rs.CANDIDATE] == ["PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7"], antes


# == c · la dependencia se mide invocando, que es la definición ===================================================

def test_c1_una_guarda_del_linaje_cambia_de_resultado_y_se_mide_invocandola():
    """Sobre una guarda real de este árbol, y no sobre una sonda: la que esta línea acaba de invertir."""
    got = g.confirm_function("test_phase14_norepinephrine_mechanism",
                             "test_g1_la_compuerta_de_la_autoridad_ya_no_falla_por_el_linaje_y_sigue_nombrando_su_condicion")
    assert got["measured"] is True, got
    assert got["real"] == "green" and got["falsified"].startswith("red:"), got
    assert got["moved"] is True, got


def test_c2_control_una_guarda_que_no_mira_el_linaje_no_cambia():
    """El control que impide que «depende» signifique «cualquier cosa»: una guarda vecina del mismo archivo."""
    got = g.confirm_function("test_phase14_norepinephrine_mechanism",
                             "test_g3_consultar_la_compuerta_no_enciende_ninguna_bandera")
    assert got["measured"] is True, got
    assert got["real"] == "green" and got["falsified"] == "green", got
    assert got["moved"] is False, got


def test_c3_una_funcion_que_no_se_puede_invocar_se_declara_en_vez_de_contarse():
    got = g.confirm_function("test_candidate_lab", "test_f4_the_shadow_findings_are_shown_and_never_hidden")
    assert got["measured"] is False, got
    assert "fixture" in got["why"], got
    assert "never counted as measured" in got["why"], got


# == d · esta capa sólo lee =======================================================================================

def test_d1_el_analizador_no_escribe_nada():
    source = (ROOT / "test_lineage_dependent_guards_analysis.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            assert node.func.attr not in ("write_text", "write_bytes", "unlink", "rmtree", "mkdir"), \
                ast.unparse(node)[:90]
    for forbidden in ("COMMON_CORE_RUNTIME_AUTHORITY =", "COMMON_VIEW_READERS =", "os.environ["):
        assert forbidden not in source, forbidden
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_d2_ni_un_skip_ni_un_xfail_ni_una_deseleccion_en_esta_capa():
    for name in ("test_lineage_dependent_guards.py", "test_lineage_dependent_guards_analysis.py"):
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"), filename=name)
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for decorator in node.decorator_list:
                target = decorator.func if isinstance(decorator, ast.Call) else decorator
                text = ast.unparse(target)
                assert not text.endswith(("skip", "skipif", "xfail")), f"{name}::{node.name}: @{text}"


# == e · la barrida entera, comprobada sobre una muestra declarada ================================================

def test_e1_la_barrida_separa_lo_que_rompera_la_proxima_promocion_de_lo_que_rompio_la_ultima():
    """Sobre dos módulos declarados, baratos y de este mismo cambio de estado. La barrida completa es un comando.

    Medido sobre los 236 candidatos del árbol (3 261 s, un subproceso por módulo): **67** guardas dependientes en
    **33** módulos, de las que **47** pasarán a rojo en la próxima promoción, **19** están rojas hoy por la última y
    **1** se mueve en rojo por las dos. La entrada `TD-2750` lleva el comando y las cifras.
    """
    got = g.sweep(("test_gi_source_control_reach", "test_phase3_case_trajectories"))
    assert got["modules"] == 2 and got["could_not_be_measured"] == {}, got["could_not_be_measured"]
    assert got["functions_measured"] > 0
    # La guarda sigue verde con el estado declarado y roja si se falsea, en cualquiera de las dos direcciones.
    assert "test_gi_source_control_reach::test_b2_contado_por_los_dos_caminos_son_cinco_de_seis_y_la_sexta_ya_no_espera_la_certificacion" \
        in got["will_go_red_at_the_next_promotion"], got["will_go_red_at_the_next_promotion"]
    assert got["red_now_because_of_the_last_one"] == (), got["red_now_because_of_the_last_one"]
    assert got["how_many_depend"] == len(got["will_go_red_at_the_next_promotion"])


def test_e2_un_modulo_que_ni_se_deja_recorrer_se_declara_y_no_se_cuenta():
    """Los nueve módulos que la barrida del árbol no pudo completar son la clase que ningún `grep` alcanza.

    No fallan: **desaparecen**, porque su propio arnés llama a `skip` según el estado del linaje. Una barrida que los
    contara como medidos se atribuiría una cobertura que no tiene.
    """
    got = g.sweep(("test_lineage_dependent_guards_no_existe_a_proposito",))
    assert got["could_not_be_measured"], got
    assert got["how_many_depend"] == 0 and got["functions_measured"] == 0, got
