"""La medida de la distancia a la aplicación, comprobada en las dos direcciones.

Una medida de alcance que diga «llega» de más haría creer que una pieza experimental ya está en la aplicación, y
«llega» de menos escondería que lo está. Las dos direcciones tienen aquí su control.
"""
from __future__ import annotations

import ast
import importlib.util
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "test_integration_distance_analysis.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("distancia_bajo_prueba", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


D = _cargar()


@pytest.fixture(scope="module")
def medida():
    return D.distancia()


# -- A. las pantallas -----------------------------------------------------------------------------------------
def test_a1_el_conjunto_de_pantallas_no_esta_vacio_y_lleva_la_entrada(medida):
    pantallas = medida["pantallas_consideradas"]
    assert "app.py" in pantallas and len(pantallas) > 10
    assert all(not p.startswith("test_") for p in pantallas)
    assert all(p.endswith(".py") for p in pantallas)


def test_a2_un_arnes_de_pruebas_no_es_una_pantalla():
    """Control: los módulos con prefijo `test_` quedan fuera a propósito, y son justo los que llevan las mediciones
    de desarrollo. Si entraran, cualquier arnés contaría como que la pieza «llega a la aplicación»."""
    assert not [p for p in D.pantallas() if p.startswith("test_")]


# -- B. el recorrido de imports, en las dos direcciones ----------------------------------------------------------
def test_b1_el_cierre_incluye_lo_que_la_pantalla_importa_directamente():
    cierre = D._cierre("app.py")
    directos = D._importa(RAIZ / "app.py")
    assert directos and directos <= cierre


def test_b2_el_cierre_es_transitivo_y_termina():
    """Transitivo: lo que importa lo que importa la pantalla también cuenta. Y termina: la primera versión de esta
    medida recorría por camino en vez de por módulo, era exponencial y no terminaba en 115 s."""
    cierre = D._cierre("app.py")
    alguno = next((n for n in D._importa(RAIZ / "app.py") if (RAIZ / f"{n}.py").exists()), None)
    assert alguno, "la entrada debe importar al menos un módulo raíz"
    assert D._importa(RAIZ / f"{alguno}.py") <= cierre | {alguno}


def test_b3_una_pieza_que_nadie_importa_no_llega(tmp_path, monkeypatch):
    """Control negativo del mecanismo: una pieza inventada no puede alcanzarse desde ninguna pantalla."""
    alcance = D._alcance(("un_modulo_que_no_existe_en_este_arbol.py",))
    assert not any(alcance.values()), alcance


def test_b4_el_import_dinamico_con_literal_cuenta(tmp_path):
    """Un `import_module("x")` es una lectura igual que un `import x`: si no contara, una pieza alcanzada así
    aparecería como no integrada."""
    archivo = tmp_path / "con_dinamico.py"
    archivo.write_text("import importlib\n\n\ndef f():\n    return importlib.import_module('clinical_trace')\n",
                       encoding="utf-8")
    assert "clinical_trace" in D._importa(archivo)


def test_b5_un_archivo_ilegible_no_rompe_la_medida(tmp_path):
    roto = tmp_path / "roto.py"
    roto.write_text("def (((\n", encoding="utf-8")
    assert D._importa(roto) == set()


# -- C. lo medido hoy, que es una afirmación sobre este árbol -------------------------------------------------
def test_c1_las_ocho_piezas_estan_declaradas_con_sus_modulos(medida):
    assert set(medida["piezas"]) == set(D.PIEZAS) and len(D.PIEZAS) == 8
    for nombre, dato in medida["piezas"].items():
        assert dato["modulos"], nombre
        for modulo in dato["modulos"]:
            ruta = RAIZ / modulo
            assert ruta.exists(), f"{nombre} declara un módulo que no está: {modulo}"


def test_c2_la_fisiologia_certificada_es_la_pieza_mas_lejana_de_la_aplicacion(medida):
    """El hallazgo que esta medida existe para dar: el núcleo experimental alcanza MENOS pantallas que cualquier
    otra pieza, y por eso es donde está la distancia. Si dejara de ser cierto, hay que mirar por qué."""
    piezas = medida["piezas"]
    nucleo = piezas["fisiologia_certificada"]["desde_cuantas_pantallas"]
    otras = [d["desde_cuantas_pantallas"] for n, d in piezas.items()
             if n not in ("fisiologia_certificada", "generacion_de_casos")]
    assert nucleo < min(otras), {"nucleo": nucleo, "otras": otras}


def test_c3_la_generacion_de_casos_no_llega_a_ninguna_pantalla(medida):
    """La otra mitad de la distancia, y es correcta hoy: ningún estado del proceso de generación habilita el uso
    con residentes, así que que no llegue a una pantalla es coherente, no un defecto."""
    assert medida["piezas"]["generacion_de_casos"]["desde_cuantas_pantallas"] == 0


def test_c4_cada_compuerta_declarada_dice_que_exige(medida):
    for compuerta, exige in medida["compuertas"].items():
        assert isinstance(exige, str) and len(exige) > 20, compuerta
    nombradas = {c for d in medida["piezas"].values() for c in d["compuertas_que_nombra"]}
    assert nombradas <= set(medida["compuertas"])
    assert "COMMON_CORE_RUNTIME_AUTHORITY" in medida["piezas"]["fisiologia_certificada"]["compuertas_que_nombra"]


# -- D. lo que la medida NO dice -------------------------------------------------------------------------------
def test_d1_llegar_a_una_pantalla_no_es_estar_validado(medida):
    assert "NO es estar validado" in medida["significa"]


def test_d2_la_medida_solo_lee():
    arbol = ast.parse(RUTA.read_text(encoding="utf-8"))
    atributos = {n.func.attr for n in ast.walk(arbol) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    for prohibida in ("write_text", "write_bytes", "unlink", "run", "Popen", "setattr"):
        assert prohibida not in atributos, prohibida
    llamadas = {n.func.id for n in ast.walk(arbol) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert "exec" not in llamadas and "eval" not in llamadas


def test_d3_el_modulo_no_cuenta_como_modulo_de_aplicacion():
    spec = importlib.util.spec_from_file_location("tp", RAIZ / "test_tone_pathway_analysis.py")
    tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
    assert RUTA.name not in tp.application_modules() and Path(__file__).name not in tp.application_modules()
