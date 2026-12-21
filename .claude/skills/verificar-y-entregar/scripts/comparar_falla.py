#!/usr/bin/env python3
"""Comparación CONTROLADA de una prueba roja, para decidir qué clase de defecto es.

    comparar_falla.py --repo R --salida DIR [--vista-previa VERSION] IDS...

POR QUÉ EXISTE. El 2026-12-21, `test_clinical_core_oxygenation_link.py` pasó 53/53 corrido solo en el contenedor y
falló 3 en GitHub Actions. Con una sola cifra por archivo no se puede decir si eso es una regresión del núcleo, un
problema de aislamiento entre pruebas, una diferencia ambiental o un defecto del ejecutor — y atribuirlo al entorno
sin demostrarlo sobre candidatos equivalentes es precisamente lo que el encargo prohíbe.

QUÉ HACE. Corre la MISMA prueba bajo condiciones que se diferencian en UNA sola cosa cada vez, sobre el MISMO
commit, con la MISMA configuración de vista previa y las MISMAS versiones de dependencias, y deja la huella de las
tres para que dos corridas se puedan comparar de verdad:

    solo                 la prueba sola, en su propio proceso
    solo_sin_vista       la prueba sola, SIN la vista previa de certificación
    archivo              el archivo entero, un proceso: aísla la interacción ENTRE pruebas del mismo archivo
    grupo                todos los archivos nombrados en un proceso: interacción entre archivos
    ejecutor_1           por el ejecutor, una partición: aísla al ejecutor sin concurrencia
    ejecutor_n           por el ejecutor, N particiones: añade la concurrencia entre procesos

CÓMO SE LEE. La primera condición en la que el veredicto cambia nombra la causa:
    solo rojo                      -> la prueba falla por sí misma: regresión del núcleo o aserción mal escrita
    solo verde y archivo rojo      -> aislamiento entre pruebas DEL MISMO archivo
    archivo verde y grupo rojo     -> aislamiento entre ARCHIVOS en el mismo proceso
    grupo verde y ejecutor_1 rojo  -> defecto del ejecutor, sin concurrencia
    ejecutor_1 verde, ejecutor_n rojo -> concurrencia entre procesos del ejecutor
    todas verdes aquí              -> diferencia ambiental: hay que demostrarlo comparando ESTA huella con la otra,
                                      no suponerlo

NO decide por sí mismo: imprime la tabla y la huella. La atribución la hace quien lee, con las dos huellas delante.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()


def huella_del_entorno(repo: Path, vista_previa: str | None) -> dict:
    """Lo que tiene que coincidir para que dos corridas sean comparables. Nunca valores de variables, sólo nombres."""
    congelado = subprocess.run([sys.executable, "-m", "pip", "freeze", "--disable-pip-version-check"],
                               capture_output=True, text=True).stdout
    return {
        "commit": _git(repo, "rev-parse", "HEAD"),
        "arbol_limpio": _git(repo, "status", "--short") == "",
        "vista_previa": vista_previa or "",
        "python": platform.python_version(),
        "plataforma": f"{platform.system()} {platform.machine()}",
        "nucleos": os.cpu_count(),
        "dependencias_digesto": hashlib.sha256(congelado.encode()).hexdigest(),
        "dependencias_cuantas": len([l for l in congelado.splitlines() if l.strip()]),
    }


def _entorno(vista_previa: str | None) -> dict:
    entorno = {k: v for k, v in os.environ.items() if k != "MRS_CORE_CERTIFICATION_PREVIEW"}
    if vista_previa:
        entorno["MRS_CORE_CERTIFICATION_PREVIEW"] = vista_previa
    return entorno


def _extra(vista_previa: str | None) -> list:
    return ["-p", "test_core_certification_preview"] if vista_previa else []


def _veredicto(xml: Path, ids: list) -> dict:
    """Qué le pasó a CADA id pedido en este XML. Un id que no aparece es `no_recogida`, que no es verde."""
    estado = {i: "no_recogida" for i in ids}
    if not xml.exists():
        return {"estado": estado, "cifras": {"pruebas": 0}}
    arbol = ET.parse(xml)
    total = 0
    for caso in arbol.iter("testcase"):
        total += 1
        fichero = (caso.get("file") or "").split("/")[-1]
        nombre = caso.get("name") or ""
        completo = f"{fichero}::{nombre}"
        corto = nombre.split("[")[0]
        for i in ids:
            if completo == i or i.endswith(f"::{nombre}") or (i.split("::")[-1].split("[")[0] == corto
                                                              and i.split("::")[0] == fichero):
                if caso.findall("failure"):
                    estado[i] = "FALLA"
                elif caso.findall("error"):
                    estado[i] = "ERROR"
                elif caso.findall("skipped"):
                    estado[i] = "omitida"
                else:
                    estado[i] = "verde"
    return {"estado": estado, "cifras": {"pruebas": total}}


def _pytest(repo: Path, salida: Path, etiqueta: str, objetivos: list, ids: list, vista_previa: str | None,
            timeout: int) -> dict:
    xml = salida / f"{etiqueta}.xml"
    log = salida / f"{etiqueta}.log"
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *_extra(vista_previa),
           f"--junitxml={xml}", *objetivos]
    t0 = time.monotonic()
    with open(log, "w") as destino:
        proceso = subprocess.Popen(cmd, cwd=repo, stdout=destino, stderr=subprocess.STDOUT,
                                   start_new_session=True, env=_entorno(vista_previa))
        try:
            codigo = proceso.wait(timeout=timeout)
            expiro = False
        except subprocess.TimeoutExpired:
            os.killpg(proceso.pid, 15)
            try:
                proceso.wait(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(proceso.pid, 9)
                proceso.wait()
            codigo, expiro = 124, True
    return {"condicion": etiqueta, "salida": codigo, "expiro": expiro,
            "segundos": round(time.monotonic() - t0, 1), **_veredicto(xml, ids)}


def _por_el_ejecutor(repo: Path, salida: Path, etiqueta: str, archivos: list, ids: list, vista_previa: str | None,
                     particiones: int, timeout: int) -> dict:
    destino = salida / etiqueta
    cmd = [sys.executable, str(AQUI / "verificacion.py"), "nivel3", *archivos, "--repo", str(repo),
           "--salida", str(destino), "--particiones", str(particiones), "--timeout", str(timeout)]
    if vista_previa:
        cmd += ["--pytest-extra", "-p test_core_certification_preview"]
    t0 = time.monotonic()
    with open(salida / f"{etiqueta}.log", "w") as log:
        codigo = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, env=_entorno(vista_previa)).returncode
    estado = {i: "no_recogida" for i in ids}
    for xml in sorted((destino / "xml").glob("*.xml")):
        for clave, valor in _veredicto(xml, ids)["estado"].items():
            if valor != "no_recogida":
                estado[clave] = valor
    informe = destino / "informe.json"
    clases = json.loads(informe.read_text(encoding="utf-8")).get("clasificacion_de_salida", {}) if informe.exists() \
        else {}
    return {"condicion": etiqueta, "salida": codigo, "expiro": False, "segundos": round(time.monotonic() - t0, 1),
            "estado": estado, "cifras": {"clasificacion_de_salida": {k: v for k, v in clases.items()
                                                                     if k != "significa"}}}


def comparar(repo: Path, salida: Path, ids: list, vista_previa: str | None, timeout: int, particiones: int,
             condiciones: list) -> dict:
    salida.mkdir(parents=True, exist_ok=True)
    archivos = sorted({i.split("::")[0] for i in ids})
    filas = []
    if "solo" in condiciones:
        filas.append(_pytest(repo, salida, "solo", list(ids), ids, vista_previa, timeout))
    if "solo_sin_vista" in condiciones:
        filas.append(_pytest(repo, salida, "solo_sin_vista", list(ids), ids, None, timeout))
    if "archivo" in condiciones:
        for archivo in archivos:
            mios = [i for i in ids if i.startswith(f"{archivo}::")]
            filas.append({**_pytest(repo, salida, f"archivo_{Path(archivo).stem}", [archivo], mios, vista_previa,
                                    timeout), "condicion": f"archivo:{archivo}"})
    if "grupo" in condiciones and len(archivos) > 1:
        filas.append(_pytest(repo, salida, "grupo", archivos, ids, vista_previa, timeout))
    if "ejecutor_1" in condiciones:
        filas.append(_por_el_ejecutor(repo, salida, "ejecutor_1", archivos, ids, vista_previa, 1, timeout))
    if "ejecutor_n" in condiciones:
        filas.append(_por_el_ejecutor(repo, salida, "ejecutor_n", archivos, ids, vista_previa, particiones, timeout))
    informe = {"ids": list(ids), "archivos": archivos, "huella_del_entorno": huella_del_entorno(repo, vista_previa),
               "condiciones": filas,
               "como_se_lee": ("la PRIMERA condición en la que el veredicto de un id cambia nombra la causa; si "
                               "ninguna cambia, la diferencia es ambiental y hay que DEMOSTRARLA comparando esta "
                               "huella con la de la otra corrida, no suponerla")}
    (salida / "comparacion.json").write_text(json.dumps(informe, indent=1, ensure_ascii=False), encoding="utf-8")
    return informe


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="+", help="identificadores de pytest, p. ej. test_x.py::test_y")
    ap.add_argument("--repo", default=".", help="árbol a comparar (un worktree del candidato)")
    ap.add_argument("--salida", required=True, help="directorio nuevo, fuera del repositorio")
    ap.add_argument("--vista-previa", default="", help="versión que la vista previa de certificación acepta")
    ap.add_argument("--timeout", type=int, default=3600, help="segundos por condición")
    ap.add_argument("--particiones", type=int, default=4, help="particiones de la condición ejecutor_n")
    ap.add_argument("--condiciones", default="solo,archivo,grupo,ejecutor_1,ejecutor_n",
                    help="cuáles correr, separadas por comas")
    a = ap.parse_args()
    informe = comparar(Path(a.repo).resolve(), Path(a.salida).resolve(), a.ids, a.vista_previa or None,
                       a.timeout, a.particiones, [c.strip() for c in a.condiciones.split(",") if c.strip()])
    print(json.dumps(informe, indent=1, ensure_ascii=False))
    print(f"\nsalida: {a.salida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
