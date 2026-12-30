"""`TD-840` · Un solo enumerador del árbol, que no confunde un directorio de trabajo con código del proyecto.

POR QUÉ EXISTE. Dieciséis arneses barren el árbol entero —`ROOT.rglob("*.py")`— para preguntar quién escribe,
quién lee o quién importa algo. Cuando un agente trabaja, su copia del repositorio vive dentro del propio árbol,
en `.claude/worktrees/<nombre>/`, y el barrido la cuenta: **la misma guarda pasa en un árbol limpio y falla en el
árbol principal**, nombrando rutas como `.claude/worktrees/agent-XXXX/clinical_core/closure_guard.py`. La roja es
espuria y, mientras un agente trabaje, nadie puede verificar localmente sin aprender a distinguirlas a mano.

QUÉ SE EXCLUYE, Y POR QUÉ. Un **directorio**, no una lista de archivos: `.claude/` es el directorio de trabajo de
la herramienta, lo ignora el propio `.gitignore` del repositorio —entero, salvo las dos skills versionadas— y lo
que un agente pone dentro es *otra copia del repositorio*, no código de este proyecto. Excluirlo no silencia
ninguna guarda: un archivo real del proyecto sigue cayendo en el barrido, y eso lo comprueban los controles de
abajo en las dos direcciones.

QUÉ **NO** ES. No es una lista de excepciones por archivo, no es un `skip`, no relaja ninguna condición y no
cambia el alcance de ninguna guarda dentro del proyecto: lo único que cambia es que un árbol de trabajo ajeno deja
de contarse como si fuera código de aquí.
"""
from __future__ import annotations

import ast
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent

#: El directorio de trabajo de la herramienta. No es código de este proyecto: `.gitignore` lo ignora entero salvo
#: `.claude/skills/`, y los worktrees de los agentes viven dentro, cada uno con su propia copia del repositorio.
#: Se nombra UNA vez, aquí, con su razón; ninguna guarda vuelve a escribirlo.
NOT_PROJECT_CODE = (".claude",)


def is_project_path(path: pathlib.Path, root: pathlib.Path) -> bool:
    """Si `path` es código de este proyecto y no de un árbol de trabajo que vive dentro del árbol."""
    base = pathlib.Path(root)
    try:                                                          # lo que `rglob` entrega ya cuelga de la raíz
        parts = pathlib.Path(path).relative_to(base).parts
    except ValueError:
        try:                                                      # y si viene de otro sitio, se resuelve una vez
            parts = pathlib.Path(path).resolve().relative_to(base.resolve()).parts
        except ValueError:                                        # fuera de la raíz: no es de este árbol
            return False
    return not any(part in NOT_PROJECT_CODE for part in parts)


def tree_files(root: pathlib.Path | None = None, pattern: str = "*.py") -> tuple:
    """Cada archivo del árbol que casa `pattern`, ordenado, sin los directorios que no son código del proyecto.

    Sustituye a `ROOT.rglob(pattern)` en las guardas que barren el árbol entero. Devuelve rutas absolutas, igual
    que `rglob`, para que una guarda siga pudiendo pedir `path.relative_to(ROOT)` o `path.name`.
    """
    base = pathlib.Path(root or ROOT)
    return tuple(path for path in sorted(base.rglob(pattern)) if is_project_path(path, base))


def python_files(root: pathlib.Path | None = None) -> tuple:
    """El caso de siempre: cada `.py` del árbol que es código de este proyecto."""
    return tree_files(root, "*.py")


def _is_tree_root(node) -> bool:
    """Si una expresión es exactamente `Path(__file__).resolve().parent`: la raíz del árbol y no un paquete suyo."""
    if not (isinstance(node, ast.Attribute) and node.attr == "parent"):
        return False
    call = node.value
    if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr == "resolve"):
        return False
    inner = call.func.value
    return (isinstance(inner, ast.Call) and inner.args
            and isinstance(inner.args[0], ast.Name) and inner.args[0].id == "__file__")


# == los controles ==============================================================================================
#: Lo que un barrido tiene que seguir cazando: un archivo real del proyecto, en la raíz y dentro de un paquete.
_REAL = ("un_archivo_real_del_proyecto.py", "clinical_core/un_archivo_real_del_nucleo.py")
#: Lo que ya no debe moverlo: la copia del repositorio que un agente tiene abierta, con la forma exacta que las
#: rojas espurias nombraban.
_WORKTREE = (".claude/worktrees/agent-a70a983ce3f531edf/clinical_core/closure_guard.py",
             ".claude/worktrees/agent-a70a983ce3f531edf/test_clinical_core_distributive_tone.py",
             ".claude/worktrees/probe/app.py")


def _plant(base: pathlib.Path, relatives, body: str = "x = 1\n") -> None:
    for relative in relatives:
        path = base / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")


def test_a1_un_archivo_real_del_proyecto_sigue_cayendo_en_el_barrido(tmp_path):
    """Dirección que importa primero: la guarda no deja de ver lo que debe ver."""
    _plant(tmp_path, _REAL)
    found = {path.relative_to(tmp_path).as_posix() for path in python_files(tmp_path)}
    assert found == set(_REAL), found


def test_a2_una_copia_del_repositorio_dentro_del_arbol_ya_no_lo_mueve(tmp_path):
    """La otra dirección: con los dos worktrees plantados el barrido devuelve exactamente lo mismo que sin ellos."""
    _plant(tmp_path, _REAL)
    limpio = python_files(tmp_path)
    # El cuerpo importa del núcleo a propósito --un worktree anidado contiene OTRA copia del repositorio--, pero
    # NO nombra el símbolo del contrato de escritores: `clinical_core.closure_guard` censa todo `.py` de la raíz
    # cuyo TEXTO lo mencione, de modo que ponerlo aquí metía este arnés en un censo sellado y rompía su guarda por
    # una cadena de un fixture. La aserción compara RUTAS, así que el símbolo que se importe da igual.
    _plant(tmp_path, _WORKTREE, body="from clinical_core.tone_domain import CHANNEL_BOUNDS\n")
    assert python_files(tmp_path) == limpio
    # y el control del control: `rglob` crudo SÍ los cuenta, que es exactamente el defecto que esto cierra
    crudo = {path.relative_to(tmp_path).as_posix() for path in sorted(tmp_path.rglob("*.py"))}
    assert crudo == set(_REAL) | set(_WORKTREE), crudo


def test_a3_lo_que_queda_fuera_es_un_directorio_y_no_una_lista_de_archivos():
    """Que no se convierta en una lista de excepciones: un solo nombre, y es el que `.gitignore` ya ignora."""
    assert NOT_PROJECT_CODE == (".claude",)
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".claude/*" in ignored, ignored
    # un archivo del proyecto que se LLAME parecido no queda fuera: se excluye el directorio, no el nombre
    assert is_project_path(ROOT / "claude_notes.py", ROOT)
    assert is_project_path(ROOT / "docs" / ".claude.md", ROOT)
    assert not is_project_path(ROOT / ".claude" / "skills" / "x.py", ROOT)


def test_a4_ninguna_guarda_vuelve_a_barrer_el_arbol_con_rglob_crudo():
    """El defecto no vuelve por la puerta de al lado: quien barra el ÁRBOL ENTERO pasa por este enumerador.

    Se lee el árbol de sintaxis y no el texto, porque la pregunta no es si aparece la palabra `rglob` sino **desde
    qué raíz** se barre: `clinical_core.rglob("*.py")` recorre un paquete que no contiene worktrees y no es lo que
    esta guarda persigue. Se considera raíz del repositorio un nombre ligado exactamente a
    `Path(__file__).resolve().parent` —sin `/ "subdirectorio"` detrás— y cualquier `<módulo>.ROOT`, que en este
    repositorio es siempre la raíz. `clinical_core/` queda fuera a propósito: este encargo no edita ese paquete.
    """
    culpables = []
    for path in sorted(ROOT.glob("test_*.py")):
        if path.name == pathlib.Path(__file__).name:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        roots = {node.targets[0].id for node in ast.walk(tree)
                 if isinstance(node, ast.Assign) and len(node.targets) == 1
                 and isinstance(node.targets[0], ast.Name) and _is_tree_root(node.value)}
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "rglob"):
                continue
            receiver = node.func.value
            named_root = (isinstance(receiver, ast.Name) and receiver.id in roots) or (
                isinstance(receiver, ast.Attribute) and receiver.attr == "ROOT")
            if named_root:
                culpables.append(f"{path.name}:{node.lineno}")
    assert culpables == [], (f"barren el árbol entero con `rglob` crudo y volverán a contar los worktrees de los "
                            f"agentes: {culpables}. Usa `test_tree_sources.python_files(<raíz>)`")


def test_a4b_la_regla_distingue_la_raiz_del_arbol_de_un_paquete():
    """Control de la regla misma: reconoce la raíz y no confunde un subdirectorio con ella."""
    assert _is_tree_root(ast.parse("Path(__file__).resolve().parent", mode="eval").body)
    assert _is_tree_root(ast.parse("pathlib.Path(__file__).resolve().parent", mode="eval").body)
    for otro in ('Path(__file__).resolve().parent / "clinical_core"', 'Path("/tmp")', "path.parent",
                 "Path(__file__).parent.parent"):
        assert not _is_tree_root(ast.parse(otro, mode="eval").body), otro


def test_a5_el_enumerador_no_importa_nada_del_nucleo_ni_de_la_aplicacion():
    """Es una primitiva de enumeración: lee el árbol y no alcanza fisiología, autoridad ni pantalla."""
    tree = ast.parse(pathlib.Path(__file__).read_text(encoding="utf-8"))
    names = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    names |= {node.module for node in ast.walk(tree)
              if isinstance(node, ast.ImportFrom) and node.module}
    assert names == {"__future__", "ast", "pathlib"}, sorted(names)
