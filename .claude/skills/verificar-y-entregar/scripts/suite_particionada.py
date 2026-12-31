#!/usr/bin/env python3
"""verificar-y-entregar · suite completa en particiones, sobre un candidato fijo.

Uso:
  suite_particionada.py --salida DIR [--particiones N] [--patron 'test_*.py'] [--repo R]
                        [--timeout SEGUNDOS] [--pytest-extra '...']

Qué hace:
  1. Registra el candidato: rama, HEAD y una huella del árbol de trabajo (diff contra HEAD, cambios
     staged incluidos, más el contenido de los archivos nuevos no ignorados).
  2. Reparte los archivos de prueba en N particiones equilibradas por tamaño (N por defecto: núcleos
     disponibles, hasta 4).
  3. Corre las N en paralelo con `pytest -q -p no:cacheprovider --junitxml=…`; deja log, XML y código de
     salida por partición.
  4. Vuelve a calcular la huella. Si cambió, la corrida queda INVÁLIDA: el candidato cambió mientras se
     verificaba.
  5. Resume desde los JUnit XML: pruebas, fallas, errores, omitidas y xfail, con el identificador de cada
     falla o error. Nunca cuenta caracteres del progreso.

No depende del directorio actual: por defecto verifica el repositorio que contiene esta skill.
Crea sólo DIR, que no debe existir o debe estar vacío. No borra ni modifica nada fuera de DIR.
Dependencias: Python 3, git y pytest, ya instalados en el proyecto.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path


AQUI = Path(__file__).resolve().parent


def git(repo, *args, binario=False):
    salida = subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True).stdout
    return salida if binario else salida.decode().strip()


def huella(repo):
    """Commit más los cambios staged y unstaged y el contenido de los archivos nuevos no ignorados."""
    h = hashlib.sha256()
    h.update(git(repo, "rev-parse", "HEAD").encode())
    h.update(git(repo, "diff", "HEAD", "--binary", binario=True))
    for nombre in sorted(git(repo, "ls-files", "--others", "--exclude-standard").splitlines()):
        ruta = Path(repo, nombre)
        h.update(nombre.encode())
        if ruta.is_file():
            h.update(ruta.read_bytes())
    return h.hexdigest()


def particionar(archivos, n):
    """Mayor primero, cada archivo a la partición más liviana: tamaño en bytes como estimación."""
    grupos = [[] for _ in range(n)]
    pesos = [0] * n
    for archivo in sorted(archivos, key=lambda a: a.stat().st_size, reverse=True):
        i = pesos.index(min(pesos))
        grupos[i].append(archivo)
        pesos[i] += archivo.stat().st_size
    return [sorted(g) for g in grupos if g]


def resumen_junit(xml_path):
    cifras = {"pruebas": 0, "fallas": 0, "errores": 0, "omitidas": 0, "xfail": 0}
    problemas = []
    if not xml_path.exists():
        return cifras, ["(sin JUnit XML: la partición no terminó; ver su log)"]
    raiz = ET.parse(xml_path).getroot()
    for caso in raiz.iter("testcase"):
        cifras["pruebas"] += 1
        ident = f'{caso.get("classname", "")}::{caso.get("name", "")}'
        if caso.find("failure") is not None:
            cifras["fallas"] += 1
            problemas.append("FALLA " + ident)
        elif caso.find("error") is not None:
            cifras["errores"] += 1
            problemas.append("ERROR " + ident)
        else:
            omitida = caso.find("skipped")
            if omitida is not None:
                if "xfail" in (omitida.get("type", "") + omitida.get("message", "")).lower():
                    cifras["xfail"] += 1
                else:
                    cifras["omitidas"] += 1
    return cifras, problemas



# -- bloques obligatorios: el PROCESO los exige, no un párrafo de la skill (`TD-557`) ------------------------------
#: Antes, los tres bloques de `TD-553` sólo estaban escritos en la §5bis de la skill: una instrucción que se puede
#: leer o no leer. Aquí el propio verificador calcula cuáles exige el candidato y comprueba si la corrida los cubrió.
#: Falla cerrado por partida doble: el selector los exige TODOS ante una ruta que no sabe clasificar, y si el selector
#: no se puede importar, esta función los exige todos igual en vez de dejar pasar la corrida.
#: FD-A7-02 (punto 5 del mandato del 2026-12-29) añadió el CUARTO: las guardas de aislamiento, que el selector pide
#: cuando el diff toca el núcleo común, un paquete de sólo desarrollo o un módulo raíz de la aplicación. Cierra
#: `TD-575`, abierto porque una de esas guardas estuvo roja un día entero sin que nada obligatorio la pidiera.
BLOQUE_CENSO = "censo_y_grafo"
BLOQUE_CURRICULAR = "curricular_y_trace"
BLOQUE_AISLAMIENTO = "aislamiento"
BLOQUE_REGRESIONES = "regresiones"
#: Quinto bloque (mandato de cierre del 2026-12-31, `TD-866`): las guardas byte a byte de los documentos generados
#: que no viven en ningún otro bloque. El selector lo pide cuando el diff toca un documento generado, su generador,
#: un adaptador, un registro que un generador lee o una matriz de integración.
BLOQUE_DOCUMENTOS = "documentos_generados"
#: Sexto bloque (`TD-850` y `TD-864`, mandato del 2026-12-31): las siete comprobaciones de un lector o escritor del
#: laboratorio **dentro de una sesión real** y el censo de lectores. El selector lo pide cuando el diff toca una
#: ruta donde vive un lector o un escritor, o cuando no puede clasificar la ruta.
BLOQUE_LECTORES = "lectores_en_sesion_real"
TODOS_LOS_BLOQUES = (BLOQUE_CENSO, BLOQUE_CURRICULAR, BLOQUE_AISLAMIENTO, BLOQUE_DOCUMENTOS,
                     BLOQUE_LECTORES, BLOQUE_REGRESIONES)


def rutas_del_candidato(lineas_de_status) -> tuple:
    """Las rutas que `git status --short` nombra, incluido el destino de un renombrado."""
    rutas = []
    for linea in lineas_de_status:
        resto = linea[3:] if len(linea) > 3 else ""
        if " -> " in resto:                                   # renombrado: cuenta el destino Y el origen
            origen, destino = resto.split(" -> ", 1)
            rutas.extend([origen.strip().strip('"'), destino.strip().strip('"')])
        elif resto.strip():
            rutas.append(resto.strip().strip('"'))
    return tuple(dict.fromkeys(rutas))


def bloques_exigidos(repo, rutas) -> dict:
    """Pregunta al selector del repositorio. Si no se puede importar, exige los tres: nunca menos."""
    try:
        sys.path.insert(0, str(repo))
        import test_verification_blocks_analysis as selector
        nuevas = tuple(r for r in rutas if not (repo / r).exists() or r not in set(
            git(repo, "ls-tree", "-r", "--name-only", "HEAD").splitlines()))
        pedido = selector.bloques_para(rutas, nuevas)
        return {"bloques": tuple(b for b in TODOS_LOS_BLOQUES if pedido.get(b, {}).get("obligatorio", bool(pedido.get(b)))),
                "selector": "test_verification_blocks_analysis", "razones": pedido}
    except Exception as motivo:                                # noqa: BLE001 -- falla cerrado a propósito
        return {"bloques": TODOS_LOS_BLOQUES, "selector": f"NO IMPORTABLE ({motivo}): se exigen todos",
                "razones": {}}
    finally:
        if sys.path and sys.path[0] == str(repo):
            sys.path.pop(0)


def _guardas_de_documentos() -> tuple:
    """Las guardas del bloque de documentos, leídas del selector. Vacío si no se puede: entonces falla cerrado."""
    try:
        import test_verification_blocks_analysis as selector
        return tuple(selector.CONTENIDO[selector.BLOQUE_DOCUMENTOS])
    except Exception:                                          # noqa: BLE001 -- falla cerrado a propósito
        return ()


def bloques_cubiertos(exigidos, archivos_corridos, regresiones) -> dict:
    """Qué bloque exigido cubrió esta corrida. `regresiones` es None si no se corrieron."""
    corridos = {pathlib_name(f) for f in archivos_corridos}
    cubierto = {}
    cubierto[BLOQUE_CENSO] = "test_integration_cost.py" in corridos
    cubierto[BLOQUE_CURRICULAR] = {"test_clinical_trace.py", "test_curricular_behaviors.py",
                                   "test_curricular_registry.py"}.issubset(corridos)
    cubierto[BLOQUE_AISLAMIENTO] = {"test_shadow_core_isolation.py", "test_phase3_site_isolation.py"}.issubset(corridos)
    # El bloque de documentos se cubre cuando corrieron las guardas que el selector pide por él. No se enumeran aquí
    # a mano: se leen del selector del repositorio, que las deriva del censo de documentos derivados. Si no se puede
    # leer, el bloque queda SIN cubrir —falla cerrado—, nunca cubierto por omisión.
    cubierto[BLOQUE_DOCUMENTOS] = set(_guardas_de_documentos()).issubset(corridos) if _guardas_de_documentos() else False
    cubierto[BLOQUE_REGRESIONES] = bool(regresiones) and regresiones.get("codigo_salida") == 0
    faltan = tuple(b for b in exigidos if not cubierto.get(b))
    return {"exigidos": tuple(exigidos), "cubiertos": {b: cubierto.get(b, False) for b in TODOS_LOS_BLOQUES},
            "faltan": faltan, "completo": not faltan}


def pathlib_name(ruta) -> str:
    return Path(str(ruta)).name


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--salida", required=True, type=Path)
    ap.add_argument("--repo", type=Path, default=Path(git(AQUI, "rev-parse", "--show-toplevel")))
    ap.add_argument("--particiones", type=int, default=max(1, min(os.cpu_count() or 1, 4)))
    ap.add_argument("--patron", default="test_*.py")
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--pytest-extra", default="")
    ap.add_argument("--omitir-regresiones", action="store_true",
                    help="no correr run_regressions.py; la corrida queda marcada INCOMPLETA y sale distinta de cero")
    a = ap.parse_args()

    repo = a.repo.resolve()
    salida = a.salida.resolve()
    if salida.exists() and any(salida.iterdir()):
        sys.exit(f"{salida} ya existe y no está vacío: elige un directorio nuevo.")
    salida.mkdir(parents=True, exist_ok=True)

    candidato = {"rama": git(repo, "rev-parse", "--abbrev-ref", "HEAD"), "head": git(repo, "rev-parse", "HEAD"),
                 "cambios": git(repo, "status", "--short").splitlines(), "huella_inicio": huella(repo),
                 "inicio": time.strftime("%Y-%m-%dT%H:%M:%S")}
    archivos = sorted(repo.glob(a.patron))
    grupos = particionar(archivos, max(1, a.particiones))
    procesos = []
    timeout_bin = shutil.which("timeout") or shutil.which("gtimeout")
    started = time.monotonic()
    for i, grupo in enumerate(grupos):
        xml = salida / f"particion-{i}.xml"
        log = open(salida / f"particion-{i}.log", "w")
        pytest_cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                      f"--junitxml={xml}", *a.pytest_extra.split(),
                      *[str(f.relative_to(repo)) for f in grupo]]
        cmd = ([timeout_bin, str(a.timeout)] + pytest_cmd) if timeout_bin else pytest_cmd
        procesos.append((i, grupo, xml, log, subprocess.Popen(cmd, cwd=repo, stdout=log, stderr=subprocess.STDOUT)))

    total = {"pruebas": 0, "fallas": 0, "errores": 0, "omitidas": 0, "xfail": 0}
    detalle = []
    for i, grupo, xml, log, proceso in procesos:
        try:
            if timeout_bin:
                codigo = proceso.wait()
            else:
                remaining = max(1, a.timeout - int(time.monotonic() - started))
                codigo = proceso.wait(timeout=remaining)
        except subprocess.TimeoutExpired:
            proceso.kill()
            proceso.wait()
            codigo = 124
        log.close()
        cifras, problemas = resumen_junit(xml)
        for clave in total:
            total[clave] += cifras[clave]
        detalle.append({"particion": i, "archivos": len(grupo), "codigo_salida": codigo, **cifras,
                        "problemas": problemas})

    # -- bloque de regresiones: lo corre EL VERIFICADOR, no la persona que lee la skill -----------------------
    regresiones = None
    if not a.omitir_regresiones:
        log_reg = salida / "regresiones.log"
        with open(log_reg, "w") as destino:
            proceso = subprocess.Popen([sys.executable, "run_regressions.py"], cwd=repo,
                                       stdout=destino, stderr=subprocess.STDOUT)
            regresiones = {"codigo_salida": proceso.wait(), "log": str(log_reg)}
        texto = log_reg.read_text(encoding="utf-8", errors="replace").splitlines()
        regresiones["ultima_linea"] = texto[-1].strip() if texto else ""

    candidato["huella_fin"] = huella(repo)
    valida = candidato["huella_inicio"] == candidato["huella_fin"]
    rutas = rutas_del_candidato(candidato["cambios"])
    exigidos = bloques_exigidos(repo, rutas)
    bloques = bloques_cubiertos(exigidos["bloques"], archivos, regresiones)
    bloques["selector"] = exigidos["selector"]
    bloques["rutas_del_candidato"] = list(rutas)
    informe = {"candidato": candidato, "valida": valida, "total": total, "particiones": detalle,
               "bloques_obligatorios": bloques, "regresiones": regresiones}
    (salida / "resumen.json").write_text(json.dumps(informe, indent=1, ensure_ascii=False))

    print(f'Candidato {candidato["rama"]} @ {candidato["head"][:10]} · huella {candidato["huella_inicio"][:12]}'
          + ("" if not candidato["cambios"] else f' · {len(candidato["cambios"])} archivos con cambios sin commit'))
    for d in detalle:
        print(f'  partición {d["particion"]}: {d["pruebas"]} pruebas, {d["fallas"]} fallas, {d["errores"]} errores,'
              f' {d["omitidas"]} omitidas, {d["xfail"]} xfail · salida {d["codigo_salida"]}')
        for p in d["problemas"]:
            print("    " + p)
    print(f'TOTAL: {total["pruebas"]} pruebas · {total["fallas"]} fallas · {total["errores"]} errores · '
          f'{total["omitidas"]} omitidas · {total["xfail"]} xfail')
    if regresiones is not None:
        print(f'REGRESIONES: salida {regresiones["codigo_salida"]} · {regresiones["ultima_linea"]}')
    print("BLOQUES OBLIGATORIOS exigidos por este candidato: "
          + (", ".join(bloques["exigidos"]) or "ninguno") + f' · selector: {bloques["selector"]}')
    if bloques["faltan"]:
        print("  INCOMPLETO: esta corrida NO cubrió " + ", ".join(bloques["faltan"]))
    if not valida:
        print("INVÁLIDA: el candidato cambió durante la corrida; repita la verificación sobre un candidato estable.")
    ok = (valida and total["fallas"] == 0 and total["errores"] == 0
          and all(d["codigo_salida"] == 0 for d in detalle) and bloques["completo"])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
