"""`TD-691` · La guarda que faltaba: un `SyntaxError` en el árbol, detectado **antes** de que apague la corrida.

POR QUÉ EXISTE. El commit `f7cc211a` dejó cuatro paréntesis mal cerrados en tres archivos. pytest reescribe las
aserciones de cada archivo que importa, así que un `SyntaxError` en **cualquiera** de ellos aborta la colección
completa con «Interrupted: 1 error during collection» y la corrida **no ejecuta ninguna prueba**: una verificación
puede informar «0 fallas» sin haber medido nada. `TD-691` lo dejó escrito y no reparado: «ninguna guarda del
repositorio detecta esto; un barrido de AST sobre los módulos del repositorio cuesta menos de un segundo y habría
puesto rojo el commit que lo introdujo».

QUÉ HACE, Y QUÉ **NO**. Compila a AST —sin ejecutar nada y sin importar nada— cada `.py` de la raíz y de
`clinical_core/`, y nombra el archivo, la línea y el mensaje de cada uno que no compile. No juzga estilo, no mira
tipos, no ejecuta código, no excluye ningún archivo y no tiene lista de excepciones: un archivo que no compila es un
archivo que no compila.

EL CONTROL POSITIVO. Una guarda que no ve lo que dice ver no protege nada, que es justo el defecto que esta cierra.
Por eso la prueba **rompe un archivo a propósito** —uno temporal, en la raíz de verdad, dentro del alcance real del
barrido—, comprueba que el barrido lo señala, lo retira y comprueba que el barrido vuelve a estar limpio.
"""
from __future__ import annotations

import ast
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
#: El alcance, dicho una vez: la raíz y el núcleo común. Es el alcance que `TD-691` nombra.
SCOPE = ("", "clinical_core")


def python_files(root: Path = ROOT) -> tuple:
    """Cada `.py` del alcance, como rutas relativas ordenadas. No se excluye ninguno."""
    found: set = set()
    for name in sorted(os.listdir(root)):
        if name.endswith(".py") and (root / name).is_file():
            found.add(name)
    package = root / "clinical_core"
    if package.is_dir():
        for path in package.rglob("*.py"):
            found.add(str(path.relative_to(root)))
    return tuple(sorted(found))


def syntax_problems(root: Path = ROOT) -> list:
    """Cada archivo del alcance que no compila a AST, con su línea y su mensaje. Vacío: todos compilan."""
    problems: list = []
    for relative in python_files(root):
        path = root / relative
        try:
            source = path.read_bytes()
        except OSError as error:                                  # pragma: no cover - un archivo que desaparece
            problems.append({"file": relative, "line": None, "message": f"{type(error).__name__}: {error}"})
            continue
        try:
            ast.parse(source, filename=str(path))
        except SyntaxError as error:
            problems.append({"file": relative, "line": error.lineno, "message": str(error.msg)})
        except ValueError as error:                               # pragma: no cover - NUL en la fuente
            problems.append({"file": relative, "line": None, "message": f"ValueError: {error}"})
    return problems


def sweep() -> dict:
    """Lo medido: cuántos archivos se barrieron, cuánto costó y qué no compila."""
    started = time.perf_counter()
    problems = syntax_problems()
    return {"files": len(python_files()), "problems": problems, "seconds": round(time.perf_counter() - started, 3)}


#: Medido UNA vez: las pruebas de la sección A leen esta medición en vez de repetir el barrido.
MEASURED = sweep()


# -- A. el árbol de hoy ---------------------------------------------------------------------------------------

def test_a1_ningun_archivo_del_arbol_tiene_un_syntax_error():
    assert MEASURED["problems"] == [], (
        "hay archivos que no compilan; pytest abortaría la colección ENTERA y la corrida informaría "
        f"«0 fallas» sin ejecutar nada: {MEASURED['problems']}")


def test_a2_el_barrido_no_esta_midiendo_una_lista_vacia():
    """Si el recorrido dejara de encontrar archivos, `test_a1` pasaría sin medir nada."""
    files = python_files()
    assert MEASURED["files"] == len(files)
    assert len(files) > 300, len(files)
    assert "app.py" in files
    assert "clinical_core/derived.py" in files
    assert any(name.startswith("runtime_") for name in files)


def test_a3_el_barrido_es_barato():
    """`TD-691` lo estimó en «menos de un segundo»; **medido** el 2026-12-29 son **3,0 s sobre 1 442 archivos**, y
    la estimación se corrige en vez de repetirse. El techo de 10 s es holgado a propósito: esta línea comprueba que
    el barrido es barato, no la carga de la máquina."""
    assert MEASURED["seconds"] < 10.0, MEASURED["seconds"]


# -- B. el control positivo: la guarda SÍ ve un archivo roto ----------------------------------------------------

def test_b1_control_positivo_un_archivo_roto_en_la_raiz_de_verdad_es_detectado():
    """Se rompe a propósito un archivo temporal **en el alcance real**, se comprueba que el barrido lo señala, y se
    retira. No lleva el prefijo `test_` para que ninguna colección intente recogerlo mientras existe."""
    relative = f"_syntax_sweep_positive_control_{os.getpid()}.py"
    probe = ROOT / relative
    assert not probe.exists()
    assert syntax_problems() == []
    try:
        probe.write_text("import json\nvalue = json.dumps({'a': 1}\n", encoding="utf-8")
        assert relative in python_files(), "el control positivo tiene que estar DENTRO del alcance del barrido"
        found = syntax_problems()
        assert [row["file"] for row in found] == [relative], found
        assert found[0]["line"] is not None and found[0]["message"]
    finally:
        probe.unlink(missing_ok=True)
    assert not probe.exists()
    assert relative not in python_files()
    assert syntax_problems() == [], "el barrido tiene que volver a estar limpio al retirar el control positivo"


def test_b2_control_positivo_el_mismo_defecto_real_de_td691(tmp_path):
    """El defecto literal de `f7cc211a`: el `)` de la llamada absorbido por un comentario insertado dentro de los
    paréntesis. Se reproduce en un árbol aparte para que el control no dependa de escribir en el repositorio."""
    (tmp_path / "clinical_core").mkdir()
    (tmp_path / "bien.py").write_text("import dataclasses\n", encoding="utf-8")
    (tmp_path / "clinical_core" / "roto.py").write_text(
        "import dataclasses\n\n\ndef leer(perfil):\n    return dataclasses.asdict(perfil\n"
        "    # el parentesis que cerraba la llamada quedo absorbido por este comentario\n", encoding="utf-8")
    found = syntax_problems(tmp_path)
    assert [row["file"] for row in found] == [os.path.join("clinical_core", "roto.py")], found
    # y el control del control: sin el archivo roto, el mismo árbol está limpio
    (tmp_path / "clinical_core" / "roto.py").unlink()
    assert syntax_problems(tmp_path) == []
