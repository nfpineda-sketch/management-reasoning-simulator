"""FD-ROUTE2-01: pruebas del CRITERIO DE PRIORIZACIÓN que cruza las cinco columnas del mandato.

Lo que se comprueba aquí es que la tabla **mide** y no opina: que cada columna sale de donde dice salir, que el
orden es el de la regla escrita, que la regla distingue —con dos controles sintéticos construidos a propósito—, y
que el documento que publica es el que su propia función genera.
"""
from __future__ import annotations

import ast
import json
import pathlib

import pytest

import physiology_view as pv
import test_integration_cost_analysis as cost
import test_routing_priority as priority

ROOT = pathlib.Path(__file__).resolve().parent


@pytest.fixture(scope="module")
def table():
    return priority.measured()


# == A · las cinco columnas, cada una de donde dice ==============================================================
def test_a1_son_las_cinco_columnas_que_el_mandato_nombra():
    assert [name for name, _ in priority.COLUMNS] == [
        "coste_de_integracion", "relevancia_clinica", "dependencias_arquitectonicas",
        "frecuencia_de_ejecucion", "impacto_en_la_experiencia"]
    assert all(what for _, what in priority.COLUMNS)


def test_a2_el_coste_se_reutiliza_y_no_se_vuelve_a_inventar(table):
    """El nivel de cada sitio es el de la capa que ya lo midió, letra por letra."""
    state = priority.base_world()
    expected = {row["site"]: row["nivel"] for row in cost.classification(state)}
    assert {row["site"]: row["coste_de_integracion"] for row in table["rows"]} == expected
    assert set(expected.values()) <= set(cost.TIER_NAMES)


def test_a3_la_frecuencia_se_lee_del_registro_y_el_registro_dice_como_se_midio(table):
    record = priority.execution_record()
    assert record["record_type"] == "phase5_routing_execution_frequency"
    assert record["view"] == "off" and record["census_sites"] == 118
    assert "setprofile" in record["how"] and "COTA SUPERIOR" in record["limit"]
    assert sorted(record["encounters"]) == ["acs_61m_posterior", "gi_bleed_57m"]
    assert record["encounters"]["gi_bleed_57m"]["pasos"] == 13
    assert record["encounters"]["acs_61m_posterior"]["pasos"] == 16
    calls = priority.execution_calls(record)
    assert {row["site"]: row["frecuencia_de_ejecucion"]["llamadas"] for row in table["rows"]
            if row["frecuencia_de_ejecucion"]["llamadas"]} == {site: value for site, value in calls.items() if value}
    # El sitio más ejecutado del censo, con sus dos encuentros por separado.
    top = max(table["rows"], key=lambda row: row["frecuencia_de_ejecucion"]["llamadas"])
    assert top["site"] == "app.py::_vitals_cells"
    assert top["frecuencia_de_ejecucion"]["por_encuentro"] == {"gi_bleed_57m": 37, "acs_61m_posterior": 70}


RELEVANCE_CASES = {
    "decide y presenta": ('def f(o):\n    return f"{o[\'sbp\']}" if o["sbp"] > 90 else "—"\n', "PRESENTA_Y_DECIDE"),
    "sólo presenta": ('def f(o):\n    return f"BP {o[\'sbp\']}"\n', "SOLO_PRESENTA"),
    "sólo decide": ('def f(o):\n    return o["sbp"] < 90\n', "SOLO_DECIDE"),
    "sólo copia el valor": ('def f(o):\n    return {"sbp": o["sbp"]}\n', "SOLO_COPIA_EL_VALOR"),
}


@pytest.mark.parametrize("case", sorted(RELEVANCE_CASES))
def test_a4_la_relevancia_clinica_distingue_decidir_de_presentar_de_copiar(case):
    """Dos controles de cada lado, con el MISMO código que clasifica el árbol: sin ellos la columna no mide nada."""
    source, expected = RELEVANCE_CASES[case]
    assert priority.clinical_relevance("x.py", "f", source)["que_hace"] == expected, case


def test_a5_las_dependencias_arquitectonicas_se_nombran_y_no_se_suman(table):
    import runtime_shadow
    layer = set(runtime_shadow.LAYER_SOURCES)
    for row in table["rows"]:
        deps = row["dependencias_arquitectonicas"]
        assert deps["en_la_capa_de_la_fase_3"] == (row["module"] in layer)
        assert ("capa_declarada_de_la_fase_3" in deps["bloqueos"]) == deps["en_la_capa_de_la_fase_3"]
        assert ("bytes_sellados" in deps["bloqueos"]) == deps["bytes_sellados"]
        assert ("no_recibe_el_estado" in deps["bloqueos"]) != deps["recibe_el_estado"]
    assert any(row["dependencias_arquitectonicas"]["en_la_capa_de_la_fase_3"] for row in table["rows"])
    assert any(row["dependencias_arquitectonicas"]["recibe_el_estado"] for row in table["rows"])


def test_a6_recibe_el_estado_se_lee_de_la_firma_en_los_dos_sentidos():
    assert priority.receives_the_state("x.py", "f", "def f(state):\n    pass\n")["recibe_el_estado"] is True
    assert priority.receives_the_state("x.py", "f", "def f(o):\n    pass\n")["solo_el_observable"] is True
    assert priority.receives_the_state("x.py", "f", "def f(o, *, state=None):\n    pass\n")["por"] == "state"
    assert priority.receives_the_state("x.py", cost.MODULE_LEVEL, "x = 1\n")["recibe_el_estado"] is False


def test_a7_el_impacto_en_la_experiencia_es_la_conjuncion_de_tres_medidas(table):
    for row in table["rows"]:
        impact = row["impacto_en_la_experiencia"]
        assert impact["impacta"] == (impact["ejecutado"] and impact["se_vuelve_texto"]
                                     and impact["alcanzado_por_una_pantalla"])
        assert impact["ejecutado"] == (row["frecuencia_de_ejecucion"]["llamadas"] > 0)
        assert impact["se_vuelve_texto"] == row["relevancia_clinica"]["presenta"]
        assert "COTA SUPERIOR" in impact["limite"]
    # Y es mucho más estrecha que `pantalla` sola, que es lo que la capa de coste ya declaraba cota superior.
    screen = [row for row in table["rows"] if row["impacto_en_la_experiencia"]["alcanzado_por_una_pantalla"]]
    impacting = [row for row in table["rows"] if row["impacto_en_la_experiencia"]["impacta"]]
    assert 0 < len(impacting) < len(screen)


# == B · el orden, que es la regla escrita ======================================================================
def test_b1_la_frecuencia_parte_la_tabla_en_dos_y_lo_ejecutado_va_primero(table):
    rows = table["rows"]
    executed = [row for row in rows if row["frecuencia_de_ejecucion"]["llamadas"] > 0]
    assert [row["site"] for row in rows[: len(executed)]] == [row["site"] for row in executed]


def test_b2_dentro_de_lo_ejecutado_el_orden_es_el_de_la_regla(table):
    executed = priority.executed(table["rows"])
    assert executed == sorted(executed, key=priority._order)
    tiers = [row["coste_de_integracion"] for row in executed]
    rank = {name: index for index, name in enumerate(cost.TIER_NAMES[::-1])}
    assert [rank[name] for name in tiers] == sorted(rank[name] for name in tiers)


def test_b3_el_orden_es_total_y_reproducible(table):
    keys = [priority._order(row) for row in table["rows"]]
    assert len(set(keys)) == len(keys), "dos sitios con la misma clave harían el orden no determinista"
    assert keys == sorted(keys)


def test_b4_el_mandato_esta_escrito_donde_se_aplica():
    assert "ningún encuentro utiliza" in priority.NOT_A_PRIORITY
    assert sorted(priority.OUT_OF_SCOPE) == ["N3_PERSISTENCIA", "N4_SELLADO"]
    assert priority.ELIGIBLE_TIERS == ("N2_BYTES_FIJADOS", "N1_PANTALLA", "N0_SIN_BLOQUEO_MEDIDO")


# == C · los literales fijados, medidos literal por literal =====================================================
def test_c1_un_literal_que_es_una_lectura_se_distingue_de_uno_que_sólo_comparte_linea():
    source = 'def f(o):\n    return f"BP {o[\'sbp\']} mmHg, HR {o[\'hr\']}/min"\n'
    found = priority.pinned_literals_touch_the_domain("x.py::f", ["o['sbp']"], source)
    assert found["el_literal_lee_un_canal"] == ["o['sbp']"] and found["enrutar_mueve_un_literal_fijado"] is True
    other = priority.pinned_literals_touch_the_domain("x.py::f", ["HR {o['hr']}/min"], source)
    assert other["comparte_linea_con_una_lectura"] == ["HR {o['hr']}/min"]
    assert other["enrutar_mueve_un_literal_fijado"] is False and other["hay_que_comprobarlo_despues"] is True
    apart = priority.pinned_literals_touch_the_domain("x.py::f", ["no está en la fuente"], source)
    assert apart["el_literal_lee_un_canal"] == [] and apart["comparte_linea_con_una_lectura"] == []


def test_c2_en_el_censo_del_base_el_unico_que_enrutar_moveria_no_lo_ejecuta_ningun_encuentro(table):
    moves = [row for row in table["rows"] if row["literales_fijados"]["enrutar_mueve_un_literal_fijado"]]
    assert [row["site"] for row in moves] == ["clinical_physiology.py::recompute_coupled_physiology"]
    assert all(row["frecuencia_de_ejecucion"]["llamadas"] == 0 for row in moves)
    assert priority.second_batch(table["rows"], pv.FIRST_BATCH) == pv.SECOND_BATCH
    assert all(site not in pv.SECOND_BATCH for site in [row["site"] for row in moves])


# == D · el documento, generado por su propia función ===========================================================
def test_d1_el_documento_publicado_es_el_que_su_funcion_genera():
    published = (ROOT / priority.DOCUMENT).read_text(encoding="utf-8")
    assert published == priority.render_all(), "regenerar con `test_routing_priority.render_all()`, nunca a mano"


#: Las ÚNICAS funciones del arnés que escriben en el disco. `write_document()` publica el documento y
#: `write_successors()` sella los dos sucesores (TD-481, 2026-12-23). Ninguna de las dos se llama al medir, y eso
#: dejó de estar supuesto en sus nombres: la prueba de abajo lo comprueba por AST.
THE_ONLY_WRITERS = ["write_document", "write_successors"]


def test_d2_el_documento_no_escribe_nada_al_medir(monkeypatch, table):
    """Medir no publica ni sella: los dos escritores están nombrados, y NINGUNA otra función del arnés los llama."""
    source = (ROOT / "test_routing_priority.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    writers = [node.name for node in tree.body if isinstance(node, ast.FunctionDef)
               and any(isinstance(child, ast.Attribute) and child.attr == "write_text"
                       for child in ast.walk(node))]
    assert writers == THE_ONLY_WRITERS
    # Y nadie más los llama: si una función de medición invocara a cualquiera de los dos, medir escribiría.
    callers = sorted(node.name for node in tree.body if isinstance(node, ast.FunctionDef)
                     and node.name not in THE_ONLY_WRITERS
                     and any(isinstance(child, ast.Call) and isinstance(child.func, ast.Name)
                             and child.func.id in THE_ONLY_WRITERS for child in ast.walk(node)))
    assert callers == [], callers


def test_d3_la_huella_cubre_lo_que_la_tabla_ensena_y_no_la_version_del_codigo(table):
    first = priority.fingerprint(table)
    assert first in (ROOT / priority.DOCUMENT).read_text(encoding="utf-8")
    moved = json.loads(json.dumps(table))
    moved["rows"][0]["frecuencia_de_ejecucion"]["llamadas"] += 1
    assert priority.fingerprint(moved) != first


def test_d4_sin_llamadas_de_ia_y_sin_abrir_nada_por_la_puerta_de_atras():
    tree = ast.parse((ROOT / "test_routing_priority.py").read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    assert not {"openai", "OpenAI", "requests", "urllib"} & names
    assert not [node for node in ast.walk(tree) if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name) and node.func.id in ("exec", "eval", "compile")]


# == E · las compuertas, leídas y no afirmadas ==================================================================
def test_e1_ninguna_compuerta_se_movio():
    import runtime_authority
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    gate = runtime_authority.gate()
    assert gate.granted is False and len(gate.conditions) == 10
    assert pv.COMMON_VIEW_READERS == frozenset() and pv.UNROUTED_DOMAIN_READERS_REMAIN is True


# == F · los dos registros de medición, bajo el contrato de versionado ==========================================
#: Las PRIMERAS representaciones del 2026-12-22. Siguen donde estaban, byte por byte: el sucesor no las reemplaza.
FIRST_RECORDS = {"PHASE5_ROUTING_EXECUTION_FREQUENCY.json": priority.EXECUTION_RECORD_ID,
                 "PHASE5_ROUTED_READER_REACH.json": priority.REACH_RECORD_ID}
#: Las representaciones VIGENTES, que son las que el código lee desde el 2026-12-23.
CURRENT_RECORDS = {"PHASE5_ROUTING_EXECUTION_FREQUENCY_SUCCESSOR.json": priority.EXECUTION_SUCCESSOR_ID,
                   "PHASE5_ROUTED_READER_REACH_SUCCESSOR.json": priority.REACH_SUCCESSOR_ID}
RECORDS = {**FIRST_RECORDS, **CURRENT_RECORDS}


def _stored(name):
    import historical_records as hr
    return json.loads((ROOT / hr.RECORD_DIR / name).read_text(encoding="utf-8"))


def test_f1_los_cuatro_registros_estan_sellados_indexados_y_con_su_procedencia():
    """FD-ROUTE2-15: todo `*.json` bajo `docs/revision/` lo gobierna el contrato, y éstos no son una excepción."""
    import historical_records as hr
    assert hr.index_problems(ROOT) == []
    index = hr.load_index(ROOT)
    for name, record_id in RECORDS.items():
        path = ROOT / hr.RECORD_DIR / name
        stored = json.loads(path.read_text(encoding="utf-8"))
        assert hr.record_problems(stored) == [], name
        entry = index["records"][name]
        assert entry["class"] == hr.VERSIONED and entry["record_id"] == record_id
        assert entry["record_digest"] == stored["record_digest"]
        assert entry["file_sha256"] == hr.file_sha256(path)
        assert stored["provenance"]["record_id"] == record_id
        assert stored["statement"] and stored["version"] == record_id


def test_f1b_las_primeras_representaciones_no_son_sucesoras_y_las_vigentes_las_nombran():
    """La sucesión, leída: el primero no supera a nadie y el vigente nombra al primero por el digesto que el índice
    le fija. `historical_records.index_problems()` lo exige, y aquí se ve de frente."""
    import historical_records as hr
    index = hr.load_index(ROOT)
    for name in FIRST_RECORDS:
        assert _stored(name)["provenance"]["supersedes"] is None, name
    for name, first in (("PHASE5_ROUTING_EXECUTION_FREQUENCY_SUCCESSOR.json",
                         "PHASE5_ROUTING_EXECUTION_FREQUENCY.json"),
                        ("PHASE5_ROUTED_READER_REACH_SUCCESSOR.json", "PHASE5_ROUTED_READER_REACH.json")):
        succeeded = _stored(name)["provenance"]["supersedes"]
        assert succeeded["record"] == first
        assert succeeded["file_sha256"] == index["records"][first]["file_sha256"]


def test_f2_la_huella_del_codigo_generador_se_puede_recomputar_de_sus_partes():
    """Y nombra los archivos que determinan la medición, no la versión del commit.

    Aquí está el motivo de la sucesión, medido y no declarado: con el código de HOY la huella coincide con la de los
    registros VIGENTES y **no** con la de las primeras representaciones. Eso es exactamente lo que el contrato dice
    que pasa cuando cambia uno de los tres archivos, y por eso la respuesta es un sucesor y no una regeneración."""
    import historical_records as hr
    code = priority.generating_code(ROOT)
    assert sorted(code) == ["physiology_view/__init__.py", "test_integration_cost_analysis.py",
                            "test_routing_priority.py"]
    for name in RECORDS:
        stored = _stored(name)
        assert stored["provenance"]["generating_code_fingerprint"] == hr.code_fingerprint(
            stored["provenance"]["generating_code"])
    for name in CURRENT_RECORDS:
        assert hr.same_generating_code(_stored(name), code), name
    for name in FIRST_RECORDS:
        assert not hr.same_generating_code(_stored(name), code), name


def test_f2b_del_codigo_generador_solo_cambio_el_archivo_que_la_sucesion_nombra():
    """Y lo que cambió no toca lo medido: el censo de sitios de hoy es el que el registro dice haber medido."""
    first = priority.first_execution_record(ROOT)["provenance"]["generating_code"]
    now = priority.generating_code(ROOT)
    moved = sorted(name for name in now if now[name] != first[name])
    assert moved == ["test_integration_cost_analysis.py", "test_routing_priority.py"], moved
    assert "test_integration_cost_analysis.py" in priority.SUCCESSION["what_changed_in_the_generating_code"]
    assert "COPIAN" in priority.SUCCESSION["the_measurement_was_not_re_run"]


def test_f2c_el_sucesor_copia_la_medicion_y_no_la_recalcula():
    """Campo por campo: lo único que cambia es su propia procedencia, su versión y el bloque que explica por qué."""
    for current, first in (("PHASE5_ROUTING_EXECUTION_FREQUENCY_SUCCESSOR.json",
                            "PHASE5_ROUTING_EXECUTION_FREQUENCY.json"),
                           ("PHASE5_ROUTED_READER_REACH_SUCCESSOR.json", "PHASE5_ROUTED_READER_REACH.json")):
        nuevo, viejo = _stored(current), _stored(first)
        propios = {"version", "succession", "provenance", "record_digest"}
        assert set(nuevo) - set(viejo) == {"succession"}
        assert {name: value for name, value in nuevo.items() if name not in propios} == {
            name: value for name, value in viejo.items() if name not in propios}
        assert nuevo["measured_on"] == viejo["measured_on"] and nuevo["date"] == viejo["date"]


def test_f2d_los_dos_sucesores_se_reconstruyen_desde_el_arbol():
    """No son bytes escritos a mano: este árbol los vuelve a producir idénticos, con su sello."""
    rebuilt = priority.successors(ROOT)
    assert sorted(rebuilt) == [priority.REACH_SUCCESSOR, priority.EXECUTION_SUCCESSOR]
    for relative, record in rebuilt.items():
        assert record == json.loads((ROOT / relative).read_text(encoding="utf-8")), relative


def test_f3_el_registro_de_frecuencia_es_el_que_la_tabla_lee(table):
    """No es documentación al lado: es la fuente de una de las cinco columnas, y se comprueba que es la misma."""
    stored = _stored("PHASE5_ROUTING_EXECUTION_FREQUENCY_SUCCESSOR.json")
    assert priority.execution_record(ROOT)["record_digest"] == stored["record_digest"]
    assert priority.execution_calls(stored) == priority.execution_calls(priority.execution_record(ROOT))
    assert table["record"]["measured_on"] == stored["measured_on"]
    # Y la medición que el sucesor copia es, cifra por cifra, la de la primera representación.
    assert priority.execution_calls(stored) == priority.execution_calls(priority.first_execution_record(ROOT))
    # La re-verificación viva que la sucesión promete: el censo de hoy es el que el registro dice haber medido.
    assert len(table["rows"]) == stored["census_sites"] == 118


def test_f4_el_registro_de_alcance_dice_lo_que_la_columna_de_frecuencia_no_puede_decir():
    found = priority.reach_record(ROOT)
    assert sorted(found["reach"]) == ["alcanzan_la_vista", "ejecutan_la_funcion_pero_no_la_lectura", "no_se_ejecutan"]
    assert len(found["reach"]["alcanzan_la_vista"]) == 4
    assert len(found["reach"]["ejecutan_la_funcion_pero_no_la_lectura"]) == 3
    assert len(found["reach"]["no_se_ejecutan"]) == 4
    assert sum(len(value) for value in found["reach"].values()) == len(pv.ROUTED_READERS) == 11
    total = sum(entry["llamadas_a_la_vista"] for per in found["readers"].values() for entry in per.values())
    assert total == 825, total
