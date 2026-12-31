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
Por eso la prueba **rompe un archivo a propósito**, comprueba que el barrido lo señala, lo retira y comprueba que el
barrido vuelve a estar limpio. Desde `TD-1904` (P14-09) ese archivo se escribe en un árbol temporal con la **misma
forma** que el alcance real, y que el alcance por omisión sea la raíz de verdad se comprueba aparte y por identidad:
la certificación corre cuatro archivos a la vez sobre el mismo checkout, y un `.py` que no compila en la raíz
compartida ponía rojos a otros censos por una razón que no era un defecto de nadie.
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

def test_b1_control_positivo_un_archivo_roto_en_la_raiz_del_alcance_es_detectado(tmp_path):
    """El control positivo del barrido, en **dos** afirmaciones que juntas dicen lo mismo que antes y **sin escribir
    nada en el repositorio** (`TD-1904`, P14-09).

    ANTES esto escribía el archivo roto en `ROOT`, la raíz de verdad, «para que el control estuviera dentro del
    alcance real». Medido: la certificación corre **cuatro archivos a la vez sobre el MISMO checkout** y **56**
    archivos de prueba recorren ese árbol, así que mientras la sonda existía cualquiera de los otros censos veía un
    `.py` que no compila y un módulo raíz de más. Eso puso roja a `test_shadow_core_isolation` con un `SyntaxError`
    sobre un texto que no está en ningún archivo del árbol. Es un rojo intermitente que no es un defecto de nada de
    lo que se certifica, y en una certificación cuesta una ronda entera averiguarlo.

    AHORA, sin ventana y sin perder nada:

      1. **el alcance por omisión es la raíz de verdad**, comprobado por identidad --`python_files()` es exactamente
         `python_files(ROOT)`--, y cubre las dos partes del alcance: este mismo archivo y un módulo de
         `clinical_core/`. Esto no necesita escribir ningún archivo;
      2. **un `.py` roto en la RAÍZ de un alcance con la misma forma se detecta**, con su línea y su mensaje,
         mientras un archivo válido a su lado no se nombra; y al retirarlo el barrido vuelve a estar limpio.

    De las dos se sigue la afirmación original. `test_b2` hace lo propio con un archivo roto **dentro** de
    `clinical_core/`, de modo que las dos partes del alcance tienen su control positivo.
    """
    # 1 · el alcance por omisión ES la raíz del repositorio, y cubre sus dos partes
    assert python_files() == python_files(ROOT)
    scope = python_files()
    assert Path(__file__).name in scope, scope[:5]
    assert any(name.startswith("clinical_core" + os.sep) for name in scope), scope[:5]
    assert syntax_problems() == [], "el árbol de verdad tiene que estar limpio"

    # 2 · un archivo roto en la RAÍZ de un alcance con la misma forma se detecta, y uno válido al lado no
    (tmp_path / "clinical_core").mkdir()
    (tmp_path / "clinical_core" / "bien.py").write_text("import dataclasses\n", encoding="utf-8")
    (tmp_path / "tambien_bien.py").write_text("import json\nvalue = json.dumps({'a': 1})\n", encoding="utf-8")
    assert syntax_problems(tmp_path) == [], "el árbol de la sonda tiene que empezar limpio"
    relative = f"_syntax_sweep_positive_control_{os.getpid()}.py"
    probe = tmp_path / relative
    probe.write_text("import json\nvalue = json.dumps({'a': 1}\n", encoding="utf-8")
    assert relative in python_files(tmp_path), "el control positivo tiene que estar DENTRO del alcance del barrido"
    found = syntax_problems(tmp_path)
    assert [row["file"] for row in found] == [relative], found
    assert found[0]["line"] is not None and found[0]["message"]

    # 3 · y al retirarlo, el barrido del mismo árbol vuelve a estar limpio
    probe.unlink()
    assert relative not in python_files(tmp_path)
    assert syntax_problems(tmp_path) == [], "el barrido tiene que volver a estar limpio al retirar el control positivo"

    # 4 · y el repositorio no se tocó: ni el archivo existe, ni el censo de la raíz se movió
    assert not (ROOT / relative).exists()
    assert python_files() == scope and syntax_problems() == []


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
