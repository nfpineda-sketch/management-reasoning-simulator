"""La taxonomía de los registros congelados, comprobada en las dos direcciones.

Lo que esta taxonomía decide —qué exige igualdad exacta y qué no— es exactamente donde un error se convertiría en
una tolerancia encubierta. Por eso cada regla lleva su control negativo, y hay una prueba cuyo único trabajo es
comprobar que **nada** de aquí concede un límite.
"""
from __future__ import annotations

import ast
import importlib.util
import json
import math
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "test_numeric_equivalence_analysis.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("equivalencia_bajo_prueba", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


E = _cargar()


@pytest.fixture(scope="module")
def registros():
    from clinical_core import asthma_distress_migration as tm, oxygenation_link as om
    return (tm.RECORD, om.RECORD)


# -- A. las cinco clases que el encargo nombra exigen exactitud, y eso no lo afloja nada ----------------------------
def test_a1_las_cinco_clases_y_la_ausencia_exigen_exactitud_y_solo_la_magnitud_queda_abierta():
    assert E.EXIGEN_EXACTITUD == frozenset(E.CLASES) - {"magnitud_continua"}
    for clase in ("estado_categorico", "decision", "evento", "transicion", "invariante", "ausencia"):
        assert clase in E.EXIGEN_EXACTITUD, clase
    assert "magnitud_continua" not in E.EXIGEN_EXACTITUD


@pytest.mark.parametrize("clave, valor, esperada", [
    ("verdict", "READY", "estado_categorico"),
    ("p2t3_verdict", 3.14159, "estado_categorico"),        # un veredicto que llegara como número sigue siéndolo
    ("events", "arrival", "evento"),
    ("transitions", 2, "transicion"),
    ("orders", "norepinephrine", "decision"),
    ("decision", 1.5, "decision"),
    ("p2t3_record_reproduced_on_its_tree", False, "invariante"),
    ("pass", True, "invariante"),
    ("freeze_digest", "abc123", "estado_categorico"),
    ("spo2", 97.4, "magnitud_continua"),
    ("minutes", 20, "estado_categorico"),                   # un entero es un conteo, no una magnitud continua
    ("lactate", None, "ausencia"),
])
def test_a2_cada_clase_se_asigna_por_el_nombre_antes_que_por_el_tipo(clave, valor, esperada):
    assert E.clase_de(clave, valor) == esperada


def test_a3_un_nombre_que_contiene_una_palabra_clave_como_subcadena_no_cuenta():
    """Control negativo del mecanismo: la pertenencia es por PALABRA o por SUFIJO, nunca por subcadena suelta.
    Prohibir o clasificar por subcadena ya marcó cosas legítimas dos veces en este ciclo."""
    assert E.clase_de("identity_ratio", 0.5) == "magnitud_continua", "«id» dentro de «identity» no es un id"
    assert E.clase_de("passive_filling", 0.5) == "magnitud_continua", "«pass» dentro de «passive» no es un pass"
    assert E.clase_de("id", "x") == "estado_categorico" and E.clase_de("case_id", "x") == "estado_categorico"


# -- B. sobre los registros reales -----------------------------------------------------------------------------
def test_b1_los_dos_registros_se_clasifican_enteros_y_sin_hojas_sueltas(registros):
    for ruta in registros:
        t = E.taxonomia(ruta)
        assert t["hojas"] == sum(t["por_clase"].values()), "toda hoja cae en exactamente una clase"
        assert t["hojas"] > 500 and t["exigen_exactitud"] > 0 and t["magnitudes_continuas"] > 0


def test_b2_un_contenedor_no_es_una_hoja():
    dato = {"a": {"b": [1, 2]}, "c": []}
    rutas = [h["ruta"] for h in E.hojas(dato)]
    assert rutas == ["a.b[0]", "a.b[1]"], rutas          # la lista vacía no aporta hoja, y el dict tampoco


def test_b3_una_parte_grande_de_lo_que_parece_magnitud_continua_es_entera(registros):
    """Hallazgo medido: un flotante que vale 98.0 no tiene último bit ambiguo, así que la exposición real a una
    diferencia entre bibliotecas matemáticas es MENOR de lo que el conteo de flotantes sugiere."""
    enteras = sum(E.taxonomia(r)["magnitudes_que_son_enteras"] for r in registros)
    magnitudes = sum(E.taxonomia(r)["magnitudes_continuas"] for r in registros)
    assert 0 < enteras < magnitudes
    assert enteras / magnitudes > 0.3, "si dejara de ser una parte grande, la exposición habría cambiado"


def test_b4_cada_magnitud_continua_tiene_su_tipo_con_su_propio_rango(registros):
    """Es la razón medida de que no pueda haber un límite único: hay decenas de tipos, con rangos de órdenes de
    magnitud distintos en el mismo registro."""
    for ruta in registros:
        g = E.tipos_de_magnitud(ruta)
        assert g["tipos"] > 20, g["tipos"]
        rangos = [d["maximo"] - d["minimo"] for d in g["por_nombre"].values()
                  if d["maximo"] is not None and d["minimo"] is not None
                  and math.isfinite(d["maximo"]) and math.isfinite(d["minimo"])]
        assert max(rangos) > 100 * max(1e-9, min(r for r in rangos if r > 0)), "los rangos no son comparables entre sí"


def test_b5_los_valores_no_finitos_quedan_contados_y_no_escondidos(registros):
    """Medido el 2026-12-22: hay seis `inf` en el registro del asma. No es un defecto que esta medición repare, y
    tampoco algo que deba desaparecer de la clasificación: se declara."""
    no_finitos = []
    for ruta in registros:
        for hoja in E.hojas(json.loads(Path(ruta).read_text(encoding="utf-8"))):
            if isinstance(hoja["valor"], float) and not math.isfinite(hoja["valor"]):
                no_finitos.append((Path(ruta).name, hoja["ruta"]))
    assert no_finitos, "si dejaran de existir, esta prueba lo dice y hay que mirar por qué"
    assert all(clase == "magnitud_continua" for clase in
               (E.clase_de(h.split(".")[-1].split("[")[0], math.inf) for _, h in no_finitos))


# -- C. lo que esta taxonomía NO hace, comprobado ------------------------------------------------------------------
def test_c1_no_concede_ningun_limite_ni_compara_nada():
    """La prueba cuyo único trabajo es que esto no se convierta en una tolerancia por la puerta de atrás."""
    texto = RUTA.read_text(encoding="utf-8")
    arbol = ast.parse(texto)
    llamadas = {n.func.attr for n in ast.walk(arbol) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    assert "isclose" not in llamadas and "approx" not in llamadas
    for prohibido in ("rel_tol", "abs_tol", "TOLERANCIA", "LIMITE_GLOBAL", "epsilon ="):
        assert prohibido not in texto, prohibido
    # Y no compara: ninguna función de este módulo recibe dos registros.
    for funcion in [n for n in ast.walk(arbol) if isinstance(n, ast.FunctionDef)]:
        nombres = [a.arg for a in funcion.args.args]
        assert not ({"otro", "esperado", "referencia"} & set(nombres)), funcion.name


def test_c2_no_escribe_nada_y_solo_lee_el_registro_que_se_le_da(tmp_path, registros):
    antes = {ruta: Path(ruta).read_bytes() for ruta in registros}
    for ruta in registros:
        E.taxonomia(ruta)
        E.tipos_de_magnitud(ruta)
    for ruta, bytes_antes in antes.items():
        assert Path(ruta).read_bytes() == bytes_antes, "un registro sellado no se toca ni por lectura"


def test_c3_el_modulo_no_cuenta_como_modulo_de_aplicacion():
    spec = importlib.util.spec_from_file_location("tp", RAIZ / "test_tone_pathway_analysis.py")
    tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
    assert RUTA.name not in tp.application_modules() and Path(__file__).name not in tp.application_modules()
