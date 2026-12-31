"""La medición del coste de enrutar, comprobada en las dos direcciones, y las compuertas leídas de verdad.

Una clasificación de coste sin sus dos extremos no mide nada: si todo sale caro, no dice por dónde empezar, y si
todo sale barato, miente. Aquí están los dos extremos, cada criterio con su control positivo y negativo, y una
prueba por cada compuerta que cualquier integración tendría que respetar.
"""
from __future__ import annotations

import ast
import json
import pathlib

import pytest

import test_integration_cost_analysis as cost

ROOT = pathlib.Path(__file__).resolve().parent
ARNES = ROOT / "test_integration_cost_analysis.py"


@pytest.fixture(scope="module")
def state():
    return cost.world()


@pytest.fixture(scope="module")
def rows(state):
    return cost.classification(state)


@pytest.fixture(scope="module")
def found():
    return cost.measured()


# == A · el censo por AST, contra el censo textual que mejora ===================================================
def test_a1_el_censo_por_ast_encuentra_lectores_y_sitios(state):
    assert len({site.split("::", 1)[0] for site in state["sites"]}) >= 50
    assert len(state["sites"]) > len({site.split("::", 1)[0] for site in state["sites"]}), \
        "medir por función tiene que dar MÁS sitios que módulos, o no mejora el censo"


def test_a2_un_literal_dentro_de_una_prueba_no_es_una_lectura(tmp_path):
    """El control que separa AST de texto. `regression_v06019_neuro_hypotension.py` contiene
    `'current_map < 45 or o["sbp"] < 70'` como LITERAL y el censo textual lo contaba como lectura."""
    fuente = 'src = open("x").read()\nassert \'o["sbp"] < 70\' in src\n'
    assert cost.reader_sites({"falso.py": fuente}) == {}
    assert cost.reader_sites({"real.py": 'def f(o):\n    return o["sbp"]\n'}) == {"real.py::f": 1}


def test_a3_las_dos_formas_de_leer_cuentan_y_la_funcion_interna_gana():
    fuente = ('def fuera(state):\n'
              '    def dentro(o):\n'
              '        return o.get("map")\n'
              '    return state["observable"]["sbp"] + dentro(state)\n')
    sitios = cost.reader_sites({"m.py": fuente})
    assert sitios == {"m.py::fuera": 1, "m.py::fuera.dentro": 1}


# El conteo pasó de 351 a 353 el 2026-12-23: `case_workshop.py` (TD-473) lo movió a 352 sin repinchar --el
# ciclo anterior de esta rama dejó cinco guardas en rojo-- y `case_workshop_screen.py` (TD-482), la pantalla
# del taller, lo mueve a 353. Lo que cada guarda protege --que SU paquete no añada un módulo raíz-- se
# comprueba igual: el número es compartido y lo mueve cualquier línea que añada uno.
#
# `TD-498`, 2026-12-27: la consolidación de las dos líneas lo mueve a **364**. El número es compartido a
# propósito, y la consolidación es justamente el caso que tenía que moverlo: trajo los módulos raíz de la otra
# línea --entre ellos la ruta de demostración y su pantalla-- al mismo árbol. Se repincha con el motivo escrito
# porque el pinchazo anterior se midió sobre un árbol que ya no existe, no porque estorbara.
def test_a4_el_censo_textual_de_td290_sigue_dando_370_modulos_raiz():
    """La guarda del encargo: esta capa no añade ningún módulo raíz sin prefijo `test_`."""
    import test_physiology_provenance as provenance
    # `TD-501`, 2026-12-27: y de 364 a **365** con `case_workshop_anchoring.py`, el lector del registro
    # sellado que le devuelve al taller el veredicto de anclaje sin que la aplicacion alcance el nucleo.
    # `TD-502`, 2026-12-27: y de 365 a **366** con `curricular_framework_screen.py`, la lectura del marco
    # curricular en el portal docente. Lee la declaracion de un programa, nunca un encuentro, y no alcanza
    # el nucleo: medido en un interprete limpio por `test_curricular_framework_screen.py::test_c1`.
    # `TD-505`, 2026-12-27: y de 366 a **369** con la inversión de dependencia que devolvió la página de
    # candidatos curriculares: `case_opportunity_blueprint.py`, `synthetic_case_generator.py` y
    # `curricular_source_verification.py`, los tres módulos de PRODUCCIÓN a los que se mudó lo que la cadena
    # curricular le pedía a módulos de análisis de prueba. Tras la mudanza la aplicación no alcanza NINGÚN
    # módulo `test_*` ni ninguno del núcleo, medido con los dos cruces declarados cortados.
    # `TD-605`, 2026-12-29: y de 369 a **370** con `runtime_respiratory_view.py`, la capa que PUBLICA la PaCO2 y
    # el pH que el núcleo ya calculaba en `clinical_core.derived.respiration` y que ninguna vista llevaba. Es un
    # módulo de la capa de la Fase 3, **fuera** de `clinical_core/`: no edita el núcleo, no abre ninguna enmienda
    # del linaje y no altera el candidato en certificación. Lo que esta guarda protege sigue protegido: la capa no
    # añade ningún módulo raíz **sin declararlo aquí**, y el aislamiento se mide aparte en
    # `test_shadow_core_isolation.py`.
    assert provenance.reader_census()["application_root_modules"] == 370


def test_a5_un_archivo_que_no_se_puede_parsear_no_rompe_la_medida():
    assert cost.reader_sites({"roto.py": "def (((\n"}) == {}
    assert cost.call_graph({"roto.py": "def (((\n"}) == {}


# == B · el grafo de llamadas, con lo que resuelve y lo que no ==================================================
def test_b1_resuelve_la_llamada_del_propio_modulo_y_la_importada():
    fuentes = {"a.py": 'import b\n\n\ndef f(state):\n    return b.g(state) + h(state)\n\n\ndef h(state):\n    return state["observable"]["sbp"]\n',
               "b.py": 'def g(state):\n    return state["observable"]["dbp"]\n'}
    grafo = cost.call_graph(fuentes)
    assert "b.py::g" in grafo["a.py::f"] and "a.py::h" in grafo["a.py::f"]


def test_b2_resuelve_la_importacion_por_nombre_y_el_alias():
    fuentes = {"a.py": 'from b import g\nimport b as bb\n\n\ndef f(state):\n    return g(state) + bb.g2(state)\n',
               "b.py": 'def g(state):\n    return 1\n\n\ndef g2(state):\n    return 2\n'}
    grafo = cost.call_graph(fuentes)
    assert grafo["a.py::f"] == {"b.py::g", "b.py::g2"}


def test_b3_no_resuelve_un_metodo_de_un_objeto_y_por_eso_el_numero_es_cota_inferior():
    """Control negativo declarado: lo que el grafo no ve está escrito en `GRAPH_LIMITS` y no se finge."""
    fuentes = {"a.py": 'def f(store, state):\n    return store.save(state["observable"]["sbp"])\n'}
    assert cost.call_graph(fuentes).get("a.py::f") is None
    assert any("método de un objeto" in limite for limite in cost.GRAPH_LIMITS)


def test_b4_los_dependientes_son_transitivos(state):
    fuentes = {"a.py": 'def f():\n    return g()\n\n\ndef g():\n    return h()\n\n\ndef h():\n    return {}["sbp"]\n'}
    mundo = cost.synthetic_world(fuentes)
    fila = cost.cost_of("a.py::h", mundo)
    assert fila["dependientes"] == 2, fila


# == C · persistencia: los dos caminos, y el que un grafo no ve =================================================
def test_c1_los_dos_lectores_que_el_encargo_nombra_caen_en_persistencia(rows):
    """El control externo más fuerte que hay: el encargo nombra dos lectores como LA persistencia, y la
    clasificación —que no los conoce— los pone en el nivel de persistencia por sí sola."""
    nombrados = {fila["site"]: fila for fila in rows
                 if fila["site"] in ("app.py::learner_vitals_snapshot", "app.py::management_state_snapshot")}
    assert len(nombrados) == 2, sorted(fila["site"] for fila in rows if "snapshot" in fila["site"])
    for fila in nombrados.values():
        assert fila["persistencia"] is True, fila
        assert fila["nivel"] == "N3_PERSISTENCIA", fila


def test_c2_el_paso_por_argumento_cuenta():
    """Sin esta regla, `record(..., instantanea(state))` dejaría barato al lector que alimenta la traza."""
    fuentes = {"a.py": ('def instantanea(state):\n    return state["observable"]["sbp"]\n\n\n'
                        'def registrar(state, events):\n'
                        '    events.append({"trace_schema": "x", "estado": instantanea(state)})\n')}
    mundo = cost.synthetic_world(fuentes)
    assert "a.py::instantanea" in mundo["feeds_persistence"]


def test_c3_sin_punto_de_entrada_no_hay_persistencia():
    fuentes = {"a.py": 'def instantanea(state):\n    return state["observable"]["sbp"]\n'}
    mundo = cost.synthetic_world(fuentes)
    assert mundo["persistence_entry_points"] == set() and mundo["feeds_persistence"] == set()


def test_c4_las_tres_formas_de_punto_de_entrada_se_reconocen():
    assert cost.persistence_entry_points({"x_store.py": "def guardar(v):\n    return v\n"}) == {"x_store.py::guardar"}
    assert cost.persistence_entry_points(
        {"a.py": 'def f(s, v):\n    s.events.append(v)\n'}) == {"a.py::f"}
    assert cost.persistence_entry_points(
        {"a.py": 'def f():\n    return {"trace_schema": "v1"}\n'}) == {"a.py::f"}


# == D · sello: lo que bloquea, y lo que NO ======================================================================
def test_d1_el_sello_se_lee_de_donde_vive(found):
    sellados = cost.sealed_modules()
    assert "family_engine.py" in sellados["input_path_sources"]
    assert sellados["order_reader"] == ["family_parser.py"]
    assert found["seal"]["reader_modules_sealed"], "el dominio de presión tiene módulos sellados y hay que decirlo"


def test_d2_un_registro_sellado_que_nombra_el_arbol_no_cuenta_como_sello(found):
    """La distinción que la medida existe para no borrar: un registro generado es inmutable y no se regenera, así
    que el digesto que guarda describe el código de su día. Si contara, TODO el árbol sería caro."""
    records = found["records_that_name_the_tree"]
    assert records["records"], "hay registros que guardan el digesto del árbol y hay que nombrarlos"
    hoy = records["modules_in_the_tree_today"]
    # *[2026-12-31, `TD-2256`]* Antes esta línea decía «ningún número guardado es el de hoy», como atajo para «ningún
    # registro se regeneró en el sitio». El atajo caduca el día en que alguien **sella** un registro: uno sellado hoy
    # guarda, legítimamente, el número de hoy. Lo que la línea protege —que un número igual al de hoy no se deba a una
    # regeneración silenciosa— se exige ahora **directamente**, y es más estrecho que el atajo: de cada registro cuyo
    # número coincide con el de hoy se exige que el índice fije sus bytes actuales (una regeneración en el sitio
    # saldría en `index_problems`) y que sea un **sucesor** declarado, es decir que nombre al registro al que sucede.
    import historical_records as hr
    coinciden = sorted(nombre for nombre, cuentas in records["records"].items() if hoy in cuentas)
    assert hr.index_problems(ROOT) == [], "un registro regenerado en el sitio sale aquí, por su nombre"
    for nombre in coinciden:
        cuerpo = json.loads((ROOT / hr.RECORD_DIR / nombre).read_text(encoding="utf-8"))
        assert cuerpo["provenance"].get("supersedes"), (
            nombre, "guarda el número de hoy sin ser un sucesor declarado: habría que mirar si se regeneró")
    # y el control del control: si NINGÚN número coincidiera, la comprobación de arriba pasaría por vacía, así que se
    # declara cuántos coinciden en vez de suponerlo
    assert len(coinciden) == len([n for n, c in records["records"].items() if hoy in c])
    for modulo in found["seal"]["modules"]:
        assert (ROOT / modulo).exists(), modulo


def test_d3_el_sello_no_alcanza_a_todos_los_modulos_lectores(rows):
    """Control: si el sello cubriera a todos, no distinguiría nada."""
    sellados = {fila["module"] for fila in rows if fila["sello"]}
    todos = {fila["module"] for fila in rows}
    assert 0 < len(sellados) < len(todos), {"sellados": len(sellados), "todos": len(todos)}


# == E · bytes fijados: la prueba tiene que ABRIR el módulo =====================================================
def test_e1_una_prueba_que_abre_el_modulo_y_fija_su_texto_cuenta(tmp_path):
    (tmp_path / "lector.py").write_text('def f(o):\n    return o["sbp"] + 1\n', encoding="utf-8")
    (tmp_path / "test_fija.py").write_text(
        'from pathlib import Path\n'
        'src = Path(__file__).with_name("lector.py").read_text()\n'
        'assert \'return o["sbp"] + 1\' in src\n', encoding="utf-8")
    fuentes = cost.application_modules(tmp_path)
    pins = cost.text_pins(fuentes, tmp_path)
    assert pins == {"lector.py::f": ["test_fija.py"]}


def test_e2_una_prueba_que_no_abre_el_modulo_no_fija_su_texto(tmp_path):
    """Control negativo imprescindible: sin la condición de abrir el archivo, un literal común se atribuiría a
    cualquier módulo que lo contenga, y 338 de 351 módulos parecerían fijados."""
    (tmp_path / "lector.py").write_text('def f(o):\n    return o["sbp"] + 1\n', encoding="utf-8")
    (tmp_path / "test_no_abre.py").write_text('assert \'return o["sbp"] + 1\' in "otro texto cualquiera"\n',
                                              encoding="utf-8")
    assert cost.text_pins(cost.application_modules(tmp_path), tmp_path) == {}


def test_e3_la_fijacion_es_de_la_funcion_y_no_del_archivo(tmp_path):
    (tmp_path / "lector.py").write_text(
        'def primera(o):\n    return o["sbp"]\n\n\ndef segunda(o):\n    return o["dbp"] + 7\n', encoding="utf-8")
    (tmp_path / "test_fija.py").write_text(
        'from pathlib import Path\n'
        'src = Path(__file__).with_name("lector.py").read_text()\n'
        'assert \'return o["dbp"] + 7\' in src\n', encoding="utf-8")
    pins = cost.text_pins(cost.application_modules(tmp_path), tmp_path)
    assert list(pins) == ["lector.py::segunda"], pins


# == F · pantalla: el cierre de imports, reutilizado ============================================================
def test_f1_la_pantalla_se_mide_con_el_recorrido_ya_publicado(state):
    import test_integration_distance_analysis as distance
    assert "app.py" in distance.pantallas()
    assert "app.py" in state["screens"] and len(state["screens"]) > 100


def test_f2_la_pantalla_es_una_cota_superior_y_se_dice(found):
    assert "cota SUPERIOR" in found["screen"]["means"]


def test_f3_un_modulo_que_ninguna_pantalla_importa_no_esta_en_el_cierre(state):
    assert pathlib.Path(__file__).name not in state["screens"]
    assert ARNES.name not in state["screens"]


# == G · el nivel y el orden, derivados ==========================================================================
def test_g1_el_nivel_es_el_bloqueo_mas_caro_presente(rows):
    for fila in rows:
        esperado = next((nombre for nombre, clave, _ in cost.TIERS if clave and fila[clave]),
                        cost.TIER_NAMES[-1])
        assert fila["nivel"] == esperado, fila


def test_g2_el_orden_va_de_menor_a_mayor_coste(rows):
    rank = {nombre: indice for indice, nombre in enumerate(reversed(cost.TIER_NAMES))}
    niveles = [rank[fila["nivel"]] for fila in rows]
    assert niveles == sorted(niveles), "el orden tiene que ser el de menor coste, y es derivado"
    for antes, despues in zip(rows, rows[1:]):
        if antes["nivel"] == despues["nivel"]:
            assert (antes["dependientes"], antes["reads"]) <= (despues["dependientes"], despues["reads"]) \
                or antes["site"] < despues["site"]


def test_g3_los_cinco_niveles_tienen_sitios_o_se_dice_cuantos(found):
    por_nivel = {fila["nivel"]: fila["sitios"] for fila in found["tiers"]}
    assert set(por_nivel) == set(cost.TIER_NAMES)
    assert sum(por_nivel.values()) == found["census"]["sites_that_read"]
    assert por_nivel["N4_SELLADO"] > 0 and por_nivel["N1_PANTALLA"] > 0, \
        "si un extremo quedara vacío habría que mirar si el criterio mide algo"


def test_g4_ningun_lector_de_la_aplicacion_queda_sin_bloqueo_y_el_cero_se_explica(found):
    """El resultado que el encargo pide con su número, y la razón por la que ese número es cero."""
    lectura = found["cheapest_reading"]
    assert lectura["lectores_de_la_aplicacion_sin_bloqueo"] == 0
    assert lectura["la_respuesta_que_decide"]["sitios"] > 0
    assert "por construcción" in found["cheapest_reading"]["por_construccion"] \
        or "uno de los cuatro bloqueos" in found["cheapest_reading"]["por_construccion"]


# == H · los dos controles de la clasificación ==================================================================
def test_h1_el_lector_barato_cae_en_el_nivel_mas_barato(found):
    control = found["controls"]["cheap"]
    assert [fila["nivel"] for fila in control["rows"]] == [control["expected"]] == [cost.TIER_NAMES[-1]]
    fila = control["rows"][0]
    assert not any((fila["sello"], fila["persistencia"], fila["bytes_fijados"], fila["pantalla"]))
    assert fila["dependientes"] == 0


def test_h2_el_lector_que_toca_persistencia_y_sello_cae_en_el_mas_caro(found):
    control = found["controls"]["expensive"]
    niveles = {fila["nivel"] for fila in control["rows"]}
    assert niveles == {cost.TIER_NAMES[0]} == {control["expected"]}
    lector = next(fila for fila in control["rows"] if fila["site"].endswith("::instantanea"))
    assert all((lector["sello"], lector["persistencia"], lector["bytes_fijados"], lector["pantalla"])), lector


def test_h3_los_dos_controles_se_clasifican_con_el_mismo_codigo(found):
    """Si cada extremo tuviera su propio camino, no probarían nada del clasificador que mide el árbol."""
    arbol = ast.parse(ARNES.read_text(encoding="utf-8"))
    controles = next(nodo for nodo in ast.walk(arbol)
                     if isinstance(nodo, ast.FunctionDef) and nodo.name == "controls")
    llamadas = {nodo.func.id for nodo in ast.walk(controles)
                if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name)}
    assert {"classification", "synthetic_world"} <= llamadas, llamadas
    assert found["controls"]["cheap"]["rows"][0]["nivel"] != found["controls"]["expensive"]["rows"][0]["nivel"]


# == I · las compuertas, una prueba por cada una =================================================================
def test_i1_todas_las_compuertas_declaradas_se_leen(found):
    leidas = {fila["gate"] for fila in found["gates"]["gates"]}
    assert leidas == {nombre for nombre, _ in cost.GATES} and len(cost.GATES) == 9
    for fila in found["gates"]["gates"]:
        assert isinstance(fila["checks"], str) and len(fila["checks"]) > 20, fila


def test_i2_common_core_runtime_authority_sigue_en_false():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


@pytest.mark.real_core_lineage
def test_i3_el_estado_del_linaje_activo_se_lee_del_registro_sellado_y_no_de_la_vista_previa():
    """Con el estado REAL, nunca el de una vista previa: la marca `real_core_lineage` lo garantiza.

    Adaptación declarada (FD-A5-PROMO-02): esta prueba afirmaba que el núcleo activo NO está certificado, cierto
    mientras la Enmienda 5 era un candidato. Lo que protege —que el estado se lee del registro REAL y no de la vista
    previa de certificación— se comprueba igual, y ahora además que ese estado no está escrito en el código: sale del
    registro sellado, que es lo que fija `test_phase2_amendment_5_lineage.py::test_d1b`.
    """
    import json

    import runtime_shadow
    import runtime_shadow_evidence
    member = runtime_shadow.CORE_LINEAGE[-1]
    real = getattr(runtime_shadow_evidence.successor_status, "real", runtime_shadow_evidence.successor_status)
    # 2026-12-28 (FD-A6-01), segunda adaptación declarada: esta prueba se fijó dos veces al estado de la etapa del día
    # —primero «no certificado» con la quinta abierta, luego «certificado» al promoverla— y las dos veces se rompió en
    # el movimiento siguiente. Lo que de verdad protege no es CUÁL es el estado: es que el estado se lee del REGISTRO
    # SELLADO y no de la vista previa de certificación ni de una constante del código. Eso se comprueba ahora sin
    # nombrar un estado, leyendo el registro del propio miembro activo y exigiendo que las tres lecturas coincidan.
    # Así la prueba sobrevive a una apertura y a una promoción sin volver a tocarse, y sigue cayendo si alguien
    # escribiera el estado en el código o si la vista previa alcanzara la lectura real.
    declarado = json.loads(pathlib.Path(member.record).read_text(encoding="utf-8"))["certification"]["status"]
    assert declarado in (runtime_shadow.CANDIDATE, runtime_shadow.CERTIFIED), declarado
    assert real(member) == declarado, "el estado real, no el que una vista previa haría leer"
    assert runtime_shadow_evidence.core_lineage_ok() is (declarado == runtime_shadow.CERTIFIED), \
        "la compuerta del linaje sigue EXACTAMENTE al estado que el registro sellado declara"


def test_i4_la_compuerta_de_la_autoridad_rechaza_y_evalua_las_diez_condiciones():
    import runtime_authority
    gate = runtime_authority.gate(environ={}, unsupported=())
    assert not gate.granted
    assert set(gate.conditions) == set(runtime_authority.GATE_CONDITIONS) and len(gate.conditions) == 10
    assert not all(gate.conditions.values())


def test_i5_el_piloto_sigue_apagado_por_omision():
    import gi_pilot
    assert not gi_pilot.evaluate(environ={}, accounts=False, on_cloud=False).get("enabled")


def test_i6_ningun_marco_curricular_tiene_sus_dos_aprobaciones():
    import curricular_registry
    programas = curricular_registry.programs()
    assert programas
    assert not any(curricular_registry.may_be_read_formatively(p) for p in programas.values())
    assert not any(curricular_registry.may_assess_competence(p) for p in programas.values())


def test_i7_un_marco_provisional_no_puede_leer_la_evidencia():
    import curricular_registry
    programas = curricular_registry.programs()
    assert not all(curricular_registry.may_read_evidence(p) for p in programas.values())


def test_i8_la_superposicion_no_puede_escribirse_en_el_campo_vivo():
    import observable_view
    assert observable_view.live_field_mapping_blockers()
    assert not observable_view.COMMON_VIEW_READERS


def test_i9_todas_las_compuertas_que_deben_seguir_cerradas_lo_estan(found):
    """Adaptación declarada (FD-A5-PROMO-02): `core_lineage_ok` dejó de ser una compuerta que deba seguir cerrada.

    Era un REQUISITO pendiente, y mientras lo estuvo «cerrada» y «no se cumple» eran la misma cosa. Con la promoción
    de la Enmienda 5 se cumple, y contarlo como compuerta abierta diría que algo que debía seguir cerrado se abrió.
    Lo que la prueba protege —que ninguna de las que deben seguir cerradas se abrió— se comprueba igual, y la fila
    del linaje se comprueba aparte, como requisito cumplido.
    """
    deben = [fila for fila in found["gates"]["gates"] if fila["must_stay_closed"]]
    abiertas = {fila["gate"]: fila["value"] for fila in deben if not fila["closed"]}
    assert found["gates"]["all_closed"] is True, abiertas
    assert abiertas == {}
    # La autoridad en tiempo de ejecución y el piloto siguen entre las que DEBEN seguir cerradas: que la fila del
    # linaje haya salido de ese conjunto no saca a ninguna otra.
    nombres = {fila["gate"] for fila in deben}
    assert {"COMMON_CORE_RUNTIME_AUTHORITY", "runtime_authority.gate", "MRS_PHASE3_GI_PILOT",
            "may_be_read_formatively", "may_assess_competence"} <= nombres
    # 2026-12-28 (FD-A6-01): el requisito del linaje se cumple cuando el registro sellado del miembro activo dice
    # CERTIFIED, y no se cumple mientras una etapa recién abierta dice CANDIDATE. Se deriva en vez de escribirse, por
    # la misma razón que en `test_i3`: escribirlo obliga a tocar la prueba en cada apertura y en cada promoción, y lo
    # que protege —que el requisito figure como tal y no entre las compuertas que deben seguir cerradas— no cambia.
    # *[2026-12-31, `TD-904`]* Se lee del REGISTRO SELLADO del miembro activo, no de `core_lineage_ok()`. Antes esta
    # línea llamaba a `core_lineage_ok()`, que SÍ pasa por `successor_status` y por tanto por la vista previa de
    # certificación, mientras `found` mide con el lector real — así que bajo la invocación que el propio mandato
    # exige (la vista previa nombrando a la etapa activa) los dos lados discrepaban y la prueba caía. Medido: el
    # árbol base falla esta misma prueba con `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_7`, así que el defecto
    # es previo y no de la octava enmienda. Leer el registro es además lo que el propio comentario de arriba y el
    # documento que esta prueba guarda dicen que hay que hacer: «leído del registro REAL y nunca a través de una
    # vista previa».
    import json
    import pathlib
    import runtime_shadow
    declarado = json.loads(pathlib.Path(runtime_shadow.CORE_LINEAGE[-1].record).read_text(encoding="utf-8"))
    esperado = ["core_lineage_ok"] if declarado["certification"]["status"] == runtime_shadow.CERTIFIED else []
    assert found["gates"]["requirements_met"] == esperado
    assert "core_lineage_ok" not in nombres, "el linaje es un REQUISITO, no una compuerta que deba seguir cerrada"


# == J · lo que esta capa NO hace ===============================================================================
def test_j1_la_medicion_no_escribe_ni_ejecuta_nada():
    """Sólo `write_document()` escribe, y ninguna prueba la llama. Todo lo demás lee."""
    arbol = ast.parse(ARNES.read_text(encoding="utf-8"))
    escritor = next(nodo for nodo in ast.walk(arbol)
                    if isinstance(nodo, ast.FunctionDef) and nodo.name == "write_document")
    prohibidas = {"write_bytes", "unlink", "mkdir", "rmdir", "run", "Popen", "setattr", "chmod"}
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute):
            if nodo.func.attr == "write_text":
                assert escritor.lineno <= nodo.lineno <= escritor.end_lineno, \
                    f"escribe fuera de write_document, línea {nodo.lineno}"
            assert nodo.func.attr not in prohibidas, f"{nodo.func.attr} en la línea {nodo.lineno}"
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name):
            assert nodo.func.id not in ("exec", "eval", "compile"), nodo.func.id


def test_j2_sin_ia_en_ninguna_ruta(found):
    texto = ARNES.read_text(encoding="utf-8").lower()
    for prohibido in ("openai", "anthropic", "ai_interpreter", "completion(", "chat(", "requests.post"):
        assert prohibido not in texto, prohibido
    assert found["deterministic"] == {"model_calls": 0, "random": False, "clock": False,
                                      "writes_to_any_store": False}


def test_j3_los_lectores_enrutados_son_exactamente_el_primer_lote_declarado(found):
    """FD-ROUTE-01 (adaptación declarada): esta capa era medición y los 0 enrutados de `TD-290` seguían en 0; la
    decisión docente del 2026-12-22 abrió el **primer lote experimental** de enrutado, así que el cero sería hoy
    falso. Lo que la prueba protege es lo mismo de antes dicho sobre el estado de hoy: que no hay ningún lector
    enrutado que no esté **declarado** en la vista explícita, y que la compuerta de `test_physiology_provenance`
    sigue sin recibir ninguna lectura de la aplicación."""
    import physiology_view as view
    assert found["census"]["routed_readers"] == len(view.ROUTED_READERS) == 11
    # FD-ROUTE2-02 (adaptación declarada): el enrutado tiene ya DOS lotes, así que los enrutados son el primero más
    # el segundo. Lo que la prueba protege no cambia: ninguno está enrutado sin estar declarado en un lote.
    assert tuple(sorted(view.ROUTED_READERS)) == tuple(sorted(view.FIRST_BATCH + view.SECOND_BATCH))
    import test_physiology_provenance as provenance
    censo = provenance.reader_census()
    assert censo["pressure_domain_routed_readers"] == 11
    assert censo["what_passes_through_this_gate_today"] == 0


def test_j4_este_arnes_no_cuenta_como_modulo_de_la_aplicacion(state):
    assert ARNES.name not in state["sources"]
    assert pathlib.Path(__file__).name not in state["sources"]


def test_j5_las_ocho_piezas_llevan_los_tres_cubos_separados(found):
    piezas = found["pieces"]["piezas"]
    assert len(piezas) == 8
    for nombre, datos in piezas.items():
        for cubo in ("codigo", "decision_docente", "autorizacion"):
            assert isinstance(datos["falta"][cubo], str) and len(datos["falta"][cubo]) > 20, (nombre, cubo)
    assert piezas["generacion_de_casos"]["desde_cuantas_pantallas"] == 0
    assert piezas["fisiologia_certificada"]["desde_cuantas_pantallas"] == 1


# == K · el documento publicado ==================================================================================
def test_k1_el_documento_es_byte_por_byte_lo_que_la_medida_produce():
    publicado = (ROOT / cost.DOCUMENT).read_text(encoding="utf-8")
    assert publicado == cost.render_all(ROOT), "el documento publicado no coincide con `render_all()`"


def test_k2_el_documento_no_lleva_ningun_nombre_de_modelo():
    import test_model_name_guard as guard_tests
    import test_model_name_guard_analysis as guard
    texto = (ROOT / cost.DOCUMENT).read_text(encoding="utf-8")
    assert guard.encontrados(texto, guard_tests.LISTA_LARGA) == []
    assert guard.encontrados(ARNES.read_text(encoding="utf-8"), guard_tests.LISTA) == []


def test_k3_la_huella_cambia_con_una_medicion_y_no_con_el_commit(found):
    huella = cost.fingerprint(found)
    assert len(huella) == 64
    otra = dict(found)
    otra["census"] = dict(found["census"]) | {"reads": found["census"]["reads"] + 1}
    assert cost.fingerprint(otra) != huella
