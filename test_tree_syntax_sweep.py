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
Por eso la prueba **rompe un archivo a propósito**, comprueba que el barrido lo señala y comprueba que el barrido
vuelve a estar limpio al retirarlo.

*[2026-12-31, `TD-1904` · `TD-2250`: los bytes rotos ya **no** se escriben en el checkout compartido.* Hasta hoy el
control positivo escribía `_syntax_sweep_positive_control_<pid>.py` --que a propósito no compila-- en `ROOT`, la raíz
de verdad, y lo retiraba en un `finally`. La ventana no era corta: el barrido con el archivo puesto recorre los ~1 500
archivos del alcance, de modo que el `.py` roto vive en la raíz unos **4 segundos**. El verificador reparte una sola
cola entre `particiones` hilos **sobre el mismo checkout** y el nivel 3 pide `--particiones 4`, así que cualquiera de
los otros **56** censos que recorren el árbol en ese instante ve un archivo que no compila. *Demostrado, no supuesto*:
una corrida del propio verificador con `--particiones 4` sobre cuatro archivos puso roja
`test_shadow_core_isolation::test_the_development_only_packages_are_reachable_only_from_test_code` con
`SyntaxError: '(' was never closed` sobre `value = json.dumps({'a': 1}`, texto que no está en ningún archivo del árbol.
*La reparación no afloja el control: lo parte en dos y cada mitad pide **más** que antes.* `test_b1` sigue escribiendo
en la raíz de verdad, pero un archivo que **sí compila**, y exige lo que el control anterior nunca exigía --que la
lista de la raíz crezca en exactamente uno y que un módulo recién nacido **no** produzca un falso positivo--;
`test_b1b` prueba la detección sobre un **espejo de enlaces simbólicos del alcance real**, cuya lista se comprueba
**idéntica** a la de la raíz de verdad antes de romper nada, así que el archivo roto se mide contra los mismos ~1 500
archivos de siempre y ni un byte roto toca el checkout compartido.]*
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


def mirror_of_the_scope(destination: Path, root: Path = ROOT) -> tuple:
    """Un espejo del alcance real en `destination`: un enlace simbólico por archivo, con la misma ruta relativa.

    `TD-1904`: existe para que el control positivo de la detección no necesite escribir bytes rotos en el checkout
    que los demás censos comparten. Enlaces y no copias por dos razones medidas: cuesta 0,03 s construirlo sobre los
    ~1 500 archivos del alcance, y el barrido lee **el mismo contenido** que leería en la raíz, porque
    `Path.read_bytes` sigue el enlace. Son enlaces y no vínculos duros porque el directorio temporal suele estar en
    otro sistema de archivos, donde un vínculo duro falla.

    Devuelve la lista de archivos del espejo, que quien lo use tiene que comprobar **igual** a la de la raíz: un
    espejo que no reprodujera el alcance convertiría el control en una prueba de otra cosa.
    """
    for relative in python_files(root):
        link = Path(destination) / relative
        link.parent.mkdir(parents=True, exist_ok=True)
        os.symlink(root / relative, link)
    return python_files(Path(destination))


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


#: Una de cada cuántas se vuelve a compilar para calibrar. Determinista --no es un muestreo al azar-- y repartida
#: entre la raíz y el núcleo porque `python_files()` viene ordenada.
CALIBRATION_STRIDE = 8
#: Cuántas veces el coste de UNA compilación de AST puede costar el barrido por archivo. No es una tolerancia de
#: tiempo: es la razón entre dos medidas tomadas en el mismo proceso y en el mismo momento, así que una máquina k
#: veces más lenta la deja igual. Lo que caza es que el barrido haga por archivo algo que cueste mucho más que
#: compilarlo una vez --importarlo, leerlo varias veces, recorrer el árbol otra vez--, que es lo que dejaría de ser
#: barato. Lo que NO caza es una lentitud que afecte por igual a las dos medidas: de eso se ocupa el techo absoluto.
COST_PER_FILE_CEILING = 8.0
#: El techo absoluto que queda, como red y no como medida: 12 veces lo que un ejecutor de CI tardó cuando esta línea
#: se puso roja por 2 milisegundos. Sólo se pone roja si el barrido deja de ser barato en términos absolutos, no si
#: la máquina va lenta.
ABSOLUTE_SECONDS_CEILING = 120.0


def parse_sample(sample, times: int = 1) -> float:
    """Lo que cuesta compilar la muestra `times` veces. El `times` existe para el control positivo de `test_a3`."""
    started = time.perf_counter()
    for _ in range(times):
        for relative in sample:
            try:
                ast.parse((ROOT / relative).read_bytes(), filename=relative)
            except (SyntaxError, ValueError):                     # pragma: no cover - lo cuenta `test_a1`, no esto
                pass
    return time.perf_counter() - started


def calibration(stride: int = CALIBRATION_STRIDE) -> dict:
    """Lo que cuesta UNA compilación de AST ahora mismo, medido con el mismo trabajo sobre una muestra determinista.

    Es la referencia que hace que `test_a3` mida el coste del barrido y no la carga de la máquina: las dos medidas se
    toman en el mismo proceso, así que un ejecutor lento las infla a las dos.
    """
    sample = python_files()[::stride]
    elapsed = parse_sample(sample)
    return {"sampled": len(sample), "seconds": round(elapsed, 3),
            "seconds_per_file": elapsed / len(sample) if sample else 0.0}


#: Medido UNA vez, y **en este orden**: la referencia va ANTES del barrido a propósito. Si se tomara después, sus
#: archivos estarían ya leídos y la referencia saldría de una caché caliente mientras el barrido se midió en frío
#: --que es exactamente la asimetría que infló los 10,002 s del ejecutor de CI--, de modo que la razón mediría el
#: estado de la caché en vez del coste. Tomándola antes, las dos medidas ven el árbol en el mismo estado.
CALIBRATION = calibration()
#: Las pruebas de la sección A leen esta medición en vez de repetir el barrido.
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
    """Barato **en coste**, no en reloj: la medida va normalizada contra una compilación de AST del mismo proceso.

    `TD-691` lo estimó en «menos de un segundo»; medido el 2026-12-29 eran 3,0 s sobre 1 442 archivos y el 2026-12-31
    son ~2,6 s sobre **1 501**. El techo era `< 10.0` y decía de sí mismo que comprobaba «que el barrido es barato, no
    la carga de la máquina»; medido, hacía lo contrario: en la corrida `52916939960` esta línea se puso roja con
    **10,002 s contra 10,0**, dos milisegundos, en las dos corridas anteriores estaba verde y el árbol gana archivos
    (1 442 → 1 501 en dos días), así que el margen se estrecha solo. Un pin que decide al azar impide que una
    certificación llegue a **0 fallas de forma reproducible**, que es justo lo que se necesita de ella.

    QUÉ SE MIDE AHORA. La razón entre lo que costó el barrido por archivo y lo que cuesta **una** compilación de AST
    medida en el mismo proceso, sobre una muestra determinista del mismo árbol y **antes** del barrido, para que las
    dos medidas vean la misma caché. Un ejecutor k veces más lento infla las dos por igual y la razón no se mueve; en
    cambio se pone roja si el barrido pasa a hacer por archivo algo que cuesta mucho más que compilarlo una vez
    --importarlo en vez de compilarlo, leerlo varias veces, recorrer el árbol de nuevo--, que es exactamente lo que
    dejaría de ser barato. Medida aquí el 2026-12-31 la razón es **0,8** sobre 1 501 archivos, con el techo en 8: el
    margen es holgado porque la razón **en frío** no se puede medir en una máquina cuya caché ya está caliente, y
    apretar un techo sobre terreno no medido sería cambiar un pin azaroso por otro.

    Y EL TECHO ABSOLUTO SE QUEDA, como red: si una lentitud afecta por igual a las dos medidas la razón no la ve, así
    que `ABSOLUTE_SECONDS_CEILING` sigue poniendo roja la línea cuando el barrido deja de ser barato en absoluto. Es
    holgado --12 veces el reloj del ejecutor que la puso roja-- porque su trabajo es cazar una catástrofe, no arbitrar
    milisegundos: de la proporción se ocupa la razón, que no depende de la máquina.
    """
    referencia = CALIBRATION
    assert referencia["sampled"] >= 100, referencia
    assert referencia["seconds_per_file"] > 0.0, "sin referencia no hay nada que normalizar: falla cerrado"
    techo = COST_PER_FILE_CEILING * referencia["seconds_per_file"] * MEASURED["files"]
    assert MEASURED["seconds"] <= techo, (MEASURED["seconds"], techo, referencia, MEASURED["files"])
    assert MEASURED["seconds"] < ABSOLUTE_SECONDS_CEILING, MEASURED["seconds"]
    # EL CONTROL POSITIVO DE LA MEDIDA, que es la exigencia de este archivo aplicada a sí mismo: una razón que no
    # respondiera al trabajo no mediría nada. Sobre la MISMA muestra, hacer el trabajo dos veces tiene que medirse
    # como más caro; el umbral es 1,2 y no 2,0 porque lo que se comprueba es que la medida responde, no cuánto. Las
    # dos medidas salen del mismo proceso, así que esto tampoco depende de la máquina.
    muestra = python_files()[::CALIBRATION_STRIDE]
    dos_veces = parse_sample(muestra, times=2)
    una_vez = parse_sample(muestra, times=1)
    assert dos_veces > 1.2 * una_vez, (dos_veces, una_vez)


# -- B. el control positivo: la guarda SÍ ve un archivo roto ----------------------------------------------------

def test_b1_control_positivo_la_raiz_de_verdad_recoge_un_modulo_recien_nacido_y_no_da_un_falso_positivo():
    """La mitad del control que **necesita** la raíz de verdad: que el recorrido real recoja un `.py` que no existía.

    `TD-1904`: el archivo que se escribe aquí **compila**, así que ningún otro censo del mismo checkout puede verse
    afectado mientras existe. Lo que se exige es MÁS que antes: que la lista de la raíz crezca en **exactamente uno**
    y nombre al archivo nuevo (una exclusión silenciosa o una lista rancia se ven), y que un módulo recién nacido no
    produzca un **falso positivo** --que el control anterior no comprobaba--. La detección del archivo roto la prueba
    `test_b1b`, sobre un espejo cuya lista se comprueba idéntica a ésta.

    No lleva el prefijo `test_` para que ninguna colección intente recogerlo mientras existe.
    """
    relative = f"_syntax_sweep_live_root_probe_{os.getpid()}.py"
    probe = ROOT / relative
    assert not probe.exists()
    before = python_files()
    assert syntax_problems() == []
    try:
        probe.write_text("value = 1\n", encoding="utf-8")                 # compila: el checkout compartido no se rompe
        during = python_files()
        assert relative in during, "el recorrido de la raíz de verdad tiene que recoger un módulo recién nacido"
        assert len(during) == len(before) + 1 and set(during) - set(before) == {relative}, (len(before), len(during))
        assert syntax_problems() == [], "un módulo nuevo que compila no puede dar un falso positivo"
    finally:
        probe.unlink(missing_ok=True)
    assert not probe.exists()
    assert python_files() == before
    assert syntax_problems() == []


def test_b1b_control_positivo_un_archivo_roto_dentro_del_alcance_real_es_detectado(tmp_path):
    """La otra mitad: un `.py` que **no compila**, medido contra los mismos archivos del alcance real.

    `TD-1904`: el espejo son enlaces simbólicos a los archivos de verdad, y su lista se comprueba **idéntica** a la de
    la raíz ANTES de romper nada, de modo que el control se ejerce sobre los mismos ~1 500 archivos que el barrido de
    producción recorre. Lo que cambia frente al control anterior es dónde viven los bytes rotos: aquí, en un árbol
    que no comparte nadie, y no en el checkout por el que pasan cuatro obreros a la vez.
    """
    mirror = tmp_path / "scope"
    mirror.mkdir()
    mirrored = mirror_of_the_scope(mirror)
    assert mirrored == python_files(), "el espejo tiene que reproducir el alcance real, archivo por archivo"
    assert len(mirrored) > 300 and "app.py" in mirrored and os.path.join("clinical_core", "derived.py") in mirrored
    assert syntax_problems(mirror) == [], "el espejo arranca limpio: lo que se mida después es el archivo roto"
    relative = "_syntax_sweep_positive_control.py"
    (mirror / relative).write_text("import json\nvalue = json.dumps({'a': 1}\n", encoding="utf-8")
    assert relative in python_files(mirror), "el control positivo tiene que estar DENTRO del alcance del barrido"
    found = syntax_problems(mirror)
    assert [row["file"] for row in found] == [relative], found
    assert found[0]["line"] is not None and found[0]["message"]
    (mirror / relative).unlink()
    assert relative not in python_files(mirror)
    assert syntax_problems(mirror) == [], "el barrido tiene que volver a estar limpio al retirar el control positivo"


def test_b1c_ningun_byte_roto_se_escribe_en_el_checkout_compartido(tmp_path):
    """La guarda de la reparación de `TD-1904`, en la dirección que importa: que nadie la deshaga.

    Se lee por AST la fuente de este propio archivo: ninguna función de prueba puede escribir en `ROOT` un contenido
    que no compile. El control del control va al lado -- el mismo análisis sobre el texto que el control anterior
    tenía **sí** lo detecta--, para que la comprobación no pase por vacía.
    """
    text = Path(__file__).read_text(encoding="utf-8")
    assert _writes_broken_bytes_into_the_root(text) == [], _writes_broken_bytes_into_the_root(text)
    previous = ('def test_b1_x():\n'
                '    probe = ROOT / relative\n'
                '    probe.write_text("import json\\nvalue = json.dumps({\'a\': 1}\\n", encoding="utf-8")\n')
    assert _writes_broken_bytes_into_the_root(previous) == ["test_b1_x"], "el control del control no mide nada"


def _writes_broken_bytes_into_the_root(source: str) -> list:
    """Cada función de prueba de `source` que escribe en una ruta derivada de `ROOT` un literal que no compila."""
    guilty = []
    for node in ast.walk(ast.parse(source)):
        if not (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_")):
            continue
        roots = {target.id for assign in ast.walk(node) if isinstance(assign, ast.Assign)
                 for target in assign.targets if isinstance(target, ast.Name)
                 and isinstance(assign.value, ast.BinOp) and isinstance(assign.value.left, ast.Name)
                 and assign.value.left.id == "ROOT"}
        for call in ast.walk(node):
            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr == "write_text"):
                continue
            if not (isinstance(call.func.value, ast.Name) and call.func.value.id in roots):
                continue
            written = call.args[0] if call.args else None
            if isinstance(written, ast.Constant) and isinstance(written.value, str):
                try:
                    ast.parse(written.value)
                except SyntaxError:
                    guilty.append(node.name)
    return sorted(set(guilty))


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
