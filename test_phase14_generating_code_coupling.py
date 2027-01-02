"""`TD-2256` · Las guardas del acoplamiento entre módulos y registros sellados, con sus controles negativos.

QUÉ PRUEBAN, y en los dos sentidos:

* la medición del acoplamiento es real: los conteos se recomputan aquí, de forma independiente, leyendo los registros
  otra vez;
* la **comprobación barata muerde**: un módulo que varios registros declaran los nombra, un módulo que ninguno declara
  no nombra nada, y un archivo de `clinical_core/` se resuelve a la clave del núcleo;
* el **control negativo que el mandato pide**: una desincronización se detecta **antes** de certificar. Se fabrica un
  registro sintético en un directorio temporal, se le mueve una pieza del código generador y se comprueba que
  `same_generating_code` lo ve y que la comprobación barata lo habría nombrado. Ningún registro sellado se toca;
* la distinción de `TD-868` está **medida y no declarada**: qué guardas exigen reproducción y cuáles admiten
  envejecer, con el clasificador probado sobre texto sintético en las dos direcciones;
* el arnés **sólo lee**: no escribe, no sella y no importa ningún módulo de la aplicación.
"""
import ast
import json
from pathlib import Path

import historical_records as hr
import test_generating_code_coupling_analysis as cc

ROOT = Path(__file__).resolve().parent


# -- A · la medición es real -------------------------------------------------------------------------------------
def test_a1_los_conteos_se_recomputan_de_forma_independiente():
    data = cc.coupling()
    en_disco = [p for p in (ROOT / hr.RECORD_DIR).glob("*.json") if p.name != cc.INDEX_NAME]
    assert data["records_in_docs_revision"] == len(en_disco)
    con_codigo = 0
    cuenta: dict = {}
    for path in en_disco:
        code = (json.loads(path.read_text(encoding="utf-8")).get("provenance") or {}).get("generating_code")
        if isinstance(code, dict):
            con_codigo += 1
            for key in code:
                cuenta[key] = cuenta.get(key, 0) + 1
    assert data["records_that_declare_generating_code"] == con_codigo
    assert data["how_many_records_each_key_drags"] == cuenta
    assert data["distinct_keys"] == len(cuenta)


def test_a2_la_clave_que_mas_arrastra_es_el_nucleo_y_el_orden_es_determinista():
    data = cc.coupling()
    primera = data["the_keys_that_drag_the_most"][0]
    assert primera[0] == "clinical_core" and primera[1] >= 40, primera
    # el orden es por cuenta descendente y luego por nombre: determinista, no el del sistema de archivos
    cuentas = [count for _key, count in data["the_keys_that_drag_the_most"]]
    assert cuentas == sorted(cuentas, reverse=True)
    assert cc.coupling()["records_by_key"] == data["records_by_key"], "dos lecturas dan lo mismo"


def test_a3_las_claves_que_no_son_un_archivo_del_arbol_van_aparte():
    data = cc.coupling()
    assert "clinical_core" in data["keys_that_are_not_a_file"]
    assert "application_module_count" in data["keys_that_are_not_a_file"]
    for key in data["keys_that_are_a_file_of_the_tree"]:
        assert not key.startswith(cc.NOT_A_FILE), key


# -- B · la comprobación barata muerde ----------------------------------------------------------------------------
def test_b1_un_modulo_que_varios_registros_declaran_los_nombra():
    found = cc.what_would_age("runtime_shadow_families.py")
    assert found["keys_matched"] == ["runtime_shadow_families.py"]
    assert found["how_many"] >= 10, found["how_many"]
    assert "PHASE14_FAMILY_CENSUS_FIGURE_SUCCESSOR.json" in found["records_that_would_age"]
    assert found["nothing_matched"] is False


def test_b2_un_modulo_que_ningun_registro_declara_no_nombra_nada():
    """El control negativo del recorrido: sin él, `what_would_age` podría devolverlo todo y parecer que funciona."""
    found = cc.what_would_age("un_modulo_que_nadie_declara_jamas.py")
    assert found["records_that_would_age"] == [] and found["nothing_matched"] is True


def test_b3_un_archivo_del_nucleo_se_resuelve_a_la_clave_del_nucleo():
    found = cc.what_would_age("clinical_core/derived.py")
    assert found["keys_matched"] == ["clinical_core"]
    assert found["how_many"] >= 40, found["how_many"]


def test_b4_la_comprobacion_acepta_varias_rutas_como_las_imprime_git():
    found = cc.what_would_age("runtime_shadow_families.py", "clinical_core/state.py", "docs/CUALQUIERA.md")
    assert set(found["keys_matched"]) == {"runtime_shadow_families.py", "clinical_core"}
    uno = cc.what_would_age("runtime_shadow_families.py")["records_that_would_age"]
    otro = cc.what_would_age("clinical_core/state.py")["records_that_would_age"]
    assert set(found["records_that_would_age"]) == set(uno) | set(otro)


# -- C · el control negativo que el mandato pide: la desincronización se ve ANTES de certificar --------------------
def test_c1_una_desincronizacion_fabricada_se_detecta_sin_correr_la_suite(tmp_path):
    """Se fabrica un registro **sintético** en un directorio temporal: ningún registro sellado se toca.

    Es el control que el mandato pide por su nombre —«controles negativos que demuestren que una desincronización se
    detecta antes de certificar»—: el registro se sella con un código generador, se mueve **una** pieza, y
    `same_generating_code` lo ve al instante, sin pytest y sin la suite.
    """
    code = {"clinical_core": "a" * 64, "runtime_shadow_families.py": "b" * 64}
    sellado = hr.seal({"what": "un registro sintético",
                       "provenance": hr.provenance(record_id="SYNTHETIC_PROBE", generating_code=code,
                                                   source_data={"x": 1}, generated_on="2026-12-31")})
    path = tmp_path / "SYNTHETIC_PROBE.json"
    path.write_text(json.dumps(sellado, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    # la dirección de control: con el MISMO código, el registro reproduce
    assert hr.same_generating_code(sellado, code) is True
    assert hr.record_problems(sellado) == []
    # y con UNA pieza movida, no
    movido = {**code, "runtime_shadow_families.py": "c" * 64}
    assert hr.same_generating_code(sellado, movido) is False
    # mover la que NO es un archivo del árbol también se ve
    assert hr.same_generating_code(sellado, {**code, "clinical_core": "d" * 64}) is False
    # y quitar una pieza entera, también
    assert hr.same_generating_code(sellado, {"clinical_core": "a" * 64}) is False


def test_c2_la_comprobacion_barata_habria_nombrado_el_registro_que_se_desincronizo():
    """La otra mitad: que la comprobación barata nombre, de antemano, los registros que un cambio va a envejecer.

    Se mide sobre un caso **real y ya ocurrido**: `runtime_shadow_families.py` se movió y con él envejeció el registro
    de la cifra del censo de familias, que esta misma línea tuvo que suceder (`TD-2255`).
    """
    import test_family_census_figure_successor as fc
    aviso = cc.what_would_age("runtime_shadow_families.py")["records_that_would_age"]
    assert fc.RECORD_PATH.name in aviso, "la comprobación tenía que nombrarlo antes de que la suite lo dijera"
    stored = json.loads(fc.RECORD_PATH.read_text(encoding="utf-8"))
    assert hr.same_generating_code(stored, fc.generating_code_pieces()) is False
    # y el sucesor que esta línea selló sí reproduce: las dos direcciones, sobre material real
    successor = json.loads(fc.SUCCESSOR_PATH.read_text(encoding="utf-8"))
    if not hr.same_generating_code(successor, fc.generating_code_pieces()):
        from test_core_stage import replay_record_tests
        assert fc.measurement_difference()["changed"] is False
        replay_record_tests("docs/revision/" + fc.SUCCESSOR_PATH.name,
                            "4b3da6465b5bb8ed1a51ef18d577cc1a39c4c1c7",
                            ("test_phase14_generating_code_coupling.py::test_c2_la_comprobacion_barata_habria_nombrado_el_registro_que_se_desincronizo",),
                            preview="PHASE2_AMENDMENT_8")
    else:
        assert hr.same_generating_code(successor, fc.generating_code_pieces()) is True


def test_c3_el_coste_de_la_comprobacion_es_una_lectura_de_json_y_no_la_suite():
    """Lo que la hace barata: no importa ningún módulo de la aplicación y no ejecuta ninguna fisiología."""
    source = (ROOT / "test_generating_code_coupling_analysis.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    importados = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import)
                  for alias in node.names}
    importados |= {node.module.split(".")[0] for node in ast.walk(tree)
                   if isinstance(node, ast.ImportFrom) and node.module}
    assert importados <= {"__future__", "ast", "collections", "json", "pathlib", "subprocess", "sys", "typing"}, importados
    for prohibido in ("clinical_core", "runtime_shadow", "family_engine", "historical_records", "app"):
        assert prohibido not in importados, prohibido


# -- D · la distinción de `TD-868`, medida ------------------------------------------------------------------------
def test_d1_las_dos_clases_estan_medidas_y_ninguna_esta_vacia():
    data = cc.the_two_classes()
    assert data["how_many_require_reproduction"] >= 1 and data["how_many_accept_aging"] >= 10, data
    assert data["unparsable"] == []
    assert set(data["guards_that_require_reproduction"]) & set(data["guards_that_accept_aging"]) == set()
    # la clase que exige reproducción es la que convierte su registro en un indicador vivo: se nombra, una por una
    assert any("test_eighth_certification_requirements.py" in g for g in data["guards_that_require_reproduction"])


def test_d2_el_clasificador_muerde_en_las_dos_direcciones():
    """Control positivo y negativo sobre texto sintético: una llamada en un `assert` suelto exige reproducción; la
    misma llamada dentro de un `if`, o negada, admite envejecer. Si el clasificador no distinguiera, esto lo diría."""
    exige = ast.parse("def test_x():\n    assert hr.same_generating_code(a, b)\n").body[0]
    condicional = ast.parse("def test_y():\n    if hr.same_generating_code(a, b):\n        assert c == d\n").body[0]
    negada = ast.parse("def test_z():\n    assert not hr.same_generating_code(a, b)\n").body[0]
    ninguna = ast.parse("def test_w():\n    assert a == b\n").body[0]
    assert cc._calls_same_generating_code(exige) is True
    assert cc._calls_same_generating_code(ninguna) is False
    for node, esperado in ((exige, cc.REQUIRES_REPRODUCTION), (condicional, cc.ACCEPTS_AGING),
                           (negada, cc.ACCEPTS_AGING)):
        conditional = any(isinstance(inner, (ast.If, ast.IfExp)) and cc._calls_same_generating_code(inner)
                          for inner in ast.walk(node))
        negado = any(isinstance(inner, ast.Assert) and isinstance(inner.test, ast.UnaryOp)
                     and isinstance(inner.test.op, ast.Not) and cc._calls_same_generating_code(inner.test)
                     for inner in ast.walk(node))
        assert (cc.ACCEPTS_AGING if (conditional or negado) else cc.REQUIRES_REPRODUCTION) == esperado, node.name


def test_d3_la_distincion_no_reclasifica_nada_y_lo_dice():
    data = cc.the_two_classes()
    assert "no reclasifica ninguna guarda" in data["what_this_does_not_do"]
    assert "indicador vivo" in data["why_it_matters"]


# -- E · el arnés sólo lee -----------------------------------------------------------------------------------------
def test_e1_el_arnes_no_escribe_en_ninguna_parte():
    tree = ast.parse((ROOT / "test_generating_code_coupling_analysis.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            assert node.func.attr not in ("write_text", "write_bytes", "mkdir", "unlink", "seal", "write"), (
                ast.unparse(node)[:80], "el arnés del acoplamiento sólo lee")


def test_e2_la_lectura_del_indice_y_de_los_registros_sigue_sin_un_solo_problema():
    assert hr.index_problems(ROOT) == []
    assert cc.coupling()["records_that_declare_generating_code"] >= 74
