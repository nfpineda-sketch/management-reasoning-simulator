"""`TD-691`, segunda mitad · El control preventivo de **colección completa**, antes de certificar.

POR QUÉ EXISTE, medido y no supuesto. Un `SyntaxError` en un módulo raíz hace que pytest **aborte la colección**: la
corrida informa «0 fallas» **sin haber ejecutado nada**, y una certificación así es peor que ninguna, porque parece
evidencia. El barrido de AST (`test_tree_syntax_sweep.py`) atrapa la **causa** más común de eso. Esta guarda atrapa la
**consecuencia**, venga de donde venga: un import que revienta, un `conftest` roto, un módulo que falta, un decorador
que falla al recolectar. El AST no puede ver nada de eso, porque no ejecuta nada.

QUÉ MIDE. Que la colección **entera** del repositorio se complete con **cero** errores de colección, y que no esté
midiendo un árbol vacío. Medido el 2026-12-29 sobre la cabeza de esta rama: **20 033 pruebas en 145 s, 0 errores**.
Es un control **previo a la certificación**, no una prueba de cada edición: 145 s es cerca del 1 % de la suite, y las
pruebas caras del repositorio ya rondan esa cifra.

QUÉ **NO** HACE. No ejecuta ninguna prueba, no juzga nada clínico y no sustituye a la suite. Falla **cerrado**: si el
subproceso no puede correr, si no se puede leer cuántas se recolectaron, o si pytest devuelve cualquier cosa que no
sea «todo recolectado», esto es un problema, no un silencio.
"""
from __future__ import annotations

import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent

#: Lo que pytest imprime al final de una colección que se completó. Si cambia de forma, el control falla cerrado.
_COLLECTED = re.compile(r"^(\d+) tests? collected", re.M)
_ERRORS = re.compile(r"(\d+) errors?", re.M)


def collect(*paths: str, cwd: Path | None = None, timeout: float = 1800.0) -> dict:
    """Una colección de pytest, sin ejecutar nada. ``paths`` vacío = el árbol entero desde ``cwd``."""
    started = time.perf_counter()
    command = [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", *paths]
    try:
        done = subprocess.run(command, cwd=str(cwd or ROOT), capture_output=True, text=True, timeout=timeout)
        output, returncode = (done.stdout or "") + (done.stderr or ""), done.returncode
    except Exception as error:                       # no poder correr el control NO es un control verde
        output, returncode = f"the collection could not run: {error!r}", -1
    match = _COLLECTED.search(output)
    errors = _ERRORS.search(output)
    return {"returncode": returncode, "collected": int(match.group(1)) if match else None,
            "errors": int(errors.group(1)) if errors else (0 if match and returncode == 0 else None),
            "seconds": round(time.perf_counter() - started, 2), "output": output[-4000:]}


def collection_problems(result: dict) -> list:
    """Todo lo que impide decir «la colección se completó entera». Lista vacía = se completó."""
    problems = []
    if result["collected"] is None:
        problems.append("pytest did not report how many tests it collected: the collection did not complete")
    if result["returncode"] != 0:
        problems.append(f"pytest exited with {result['returncode']}")
    if result["errors"]:
        problems.append(f"{result['errors']} collection error(s)")
    for marker in ("ERROR collecting", "INTERNALERROR", "SyntaxError", "ImportError while loading conftest"):
        if marker in result["output"]:
            problems.append(f"the output names {marker!r}")
    return problems


_FULL: dict | None = None


def full_collection() -> dict:
    """La colección del árbol entero, medida UNA vez por proceso: es la pieza cara."""
    global _FULL
    if _FULL is None:
        _FULL = collect()
    return _FULL


# -- lo que el árbol tiene que cumplir ------------------------------------------------------------------------------

def test_a1_la_coleccion_entera_del_repositorio_se_completa_sin_un_solo_error():
    result = full_collection()
    assert collection_problems(result) == [], result["output"][-2000:]


def test_a2_la_coleccion_no_esta_midiendo_un_arbol_vacio():
    """Un control que recolecta cuatro pruebas no es un control: la cifra tiene que ser la del repositorio."""
    result = full_collection()
    assert result["collected"] is not None and result["collected"] > 15000, result["collected"]


# -- controles positivos: baratos, sobre un árbol de juguete, porque el mecanismo es el mismo -------------------------

def _toy(tmp_path: Path, body: str) -> Path:
    """Un árbol mínimo con una prueba sana, para que el control tenga algo que recolectar además del defecto."""
    (tmp_path / "test_sana.py").write_text("def test_sana():\n    assert True\n", encoding="utf-8")
    broken = tmp_path / "test_rota.py"
    broken.write_text(body, encoding="utf-8")
    return broken


def test_b1_control_positivo_un_syntax_error_aborta_la_coleccion_y_el_control_lo_ve(tmp_path):
    _toy(tmp_path, "def test_rota():\n    assert (1 == 1\n")          # el paréntesis que no cierra
    result = collect(cwd=tmp_path, timeout=300.0)
    assert collection_problems(result) != []
    assert "test_rota" in result["output"]


def test_b2_control_positivo_un_import_que_revienta_es_INVISIBLE_al_AST_y_visible_aqui(tmp_path):
    """La razón de que esta guarda exista además del barrido de AST, demostrada y no argumentada."""
    import ast
    body = "import un_modulo_que_no_existe_en_ninguna_parte\n\n\ndef test_rota():\n    assert True\n"
    broken = _toy(tmp_path, body)
    ast.parse(body)                                                   # el AST no ve NADA: la sintaxis es válida
    import test_tree_syntax_sweep as ast_sweep
    assert ast_sweep.syntax_problems(tmp_path) == []                  # y el barrido de sintaxis tampoco
    result = collect(cwd=tmp_path, timeout=300.0)                     # la colección sí
    assert collection_problems(result) != []
    assert broken.name.removesuffix(".py") in result["output"]


def test_b3_el_control_falla_cerrado_cuando_no_puede_correr():
    """No poder medir no es medir cero. Tres formas de no poder, y las tres son un problema."""
    assert collection_problems({"returncode": -1, "collected": None, "errors": None, "output": "boom"}) != []
    assert collection_problems({"returncode": 0, "collected": None, "errors": 0, "output": ""}) != []
    assert collection_problems({"returncode": 2, "collected": 10, "errors": 0, "output": ""}) != []
    # y el camino de «no se pudo lanzar el subproceso» devuelve returncode -1, que el verificador rechaza
    assert collection_problems(collect("--not-a-real-flag", timeout=120.0)) != []


def test_b4_un_arbol_sano_de_juguete_no_da_falsos_positivos(tmp_path):
    """El control de los controles: sin defecto, la misma maquinaria dice que no hay problema."""
    (tmp_path / "test_sana.py").write_text("def test_sana():\n    assert True\n", encoding="utf-8")
    result = collect(cwd=tmp_path, timeout=300.0)
    assert collection_problems(result) == [], result["output"][-1500:]
    assert result["collected"] == 1
