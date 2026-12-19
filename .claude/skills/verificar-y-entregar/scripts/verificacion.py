#!/usr/bin/env python3
"""verificar-y-entregar · verificación ESCALONADA del simulador, con manifiesto, reanudación y tiempos reales.

    verificacion.py nivel1 [archivos...]           # iteración: sólo lo tocado
    verificacion.py nivel2 [--base COMMIT]         # fisiología, invariantes, regresiones, linaje y autoridad
    verificacion.py nivel3 --salida DIR [--repo R] # certificación integral sobre un candidato inmutable

POR QUÉ EXISTE. El ejecutor anterior (``suite_particionada.py``) reparte los archivos por TAMAÑO, entrega resultados
sólo al terminar, no se puede reanudar y mata el envoltorio ``timeout`` en vez del grupo de procesos. Medido sobre
este repositorio: el tamaño correlaciona 0,375 con el número de pruebas, y el número de pruebas tampoco predice el
costo —hay archivos de 16 ms por prueba y archivos de 3 452 ms por prueba, 200 veces más—, así que las particiones
quedan desequilibradas; y como los resultados sólo se materializan al final, tres corridas consecutivas de una hora
dieron CERO pruebas contadas pese a haber ejecutado miles. Este ejecutor corrige esas cuatro cosas y añade el
manifiesto que impide declarar verde una certificación a la que le faltan pruebas.

QUÉ NO CAMBIA. Ninguna prueba se elimina, ninguna tolerancia se afloja, y la certificación integral sigue siendo
obligatoria antes de promover una enmienda. Un nivel inferior NUNCA es evidencia de certificación.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TIEMPOS = AQUI / "tiempos.json"
NIVELES = ("nivel1", "nivel2", "nivel3", "consolidar")
#: Lo que un nivel 2 ejecuta siempre, por lo que protege. Se amplía con las pruebas de lo tocado y de lo afectado.
NIVEL2_FIJO = (
    "test_clinical_core_*.py",            # fisiología del núcleo común
    "test_phase2_amendment_*.py",         # linaje de las enmiendas y su invariancia
    "test_phase3_*lineage*.py",
    "test_shadow_core_isolation.py",      # el núcleo se alcanza sólo por los cruces declarados
    "test_phase3_pressure_grant.py",      # concesiones y compuertas de autoridad
    "test_phase3_ne_authority.py",
    "test_phase3_historical_record_versioning.py",   # registros sellados e índice
    "test_gi_reader_guards.py",
)


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()


def huella(repo: Path) -> str:
    """La huella del candidato: HEAD más el árbol de trabajo (diff y archivos nuevos no ignorados)."""
    h = hashlib.sha256()
    h.update(git(repo, "rev-parse", "HEAD").encode())
    h.update(git(repo, "diff", "HEAD").encode())
    for linea in git(repo, "status", "--short").splitlines():
        if linea.startswith("??"):
            ruta = repo / linea[3:].strip()
            if ruta.is_file():
                h.update(ruta.read_bytes())
    return h.hexdigest()


def entorno() -> dict:
    """Lo que puede cambiar un resultado sin que cambie el candidato."""
    return {"python": sys.version.split()[0], "plataforma": sys.platform, "nucleos": os.cpu_count(),
            "variables": sorted(k for k in os.environ if k.startswith("MRS_"))}  # NOMBRES, nunca valores


# -- el manifiesto: qué pruebas se esperan -----------------------------------------------------------------------
def manifiesto(repo: Path, patron: str, archivos: list | None = None) -> dict:
    """Toda prueba que el candidato declara, recolectada por pytest. Es la lista contra la que se cuenta al final.

    Con `archivos` recolecta sólo esos; sin ellos, todo lo que casa con el patrón. Los tres niveles se cuentan
    contra su propio manifiesto: un nivel 1 al que le faltan pruebas tampoco pasa.
    """
    objetivo = [Path(a).name for a in archivos] if archivos else sorted(p.name for p in repo.glob(patron))
    if not objetivo:
        return {"pruebas": 0, "archivos": 0, "por_archivo": {}, "ids": [], "digesto": "", "salida_de_recoleccion": 4}
    proceso = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--collect-only", *objetivo],
                             cwd=repo, capture_output=True, text=True)
    ids = sorted({linea.rstrip() for linea in proceso.stdout.splitlines()
                  if linea.startswith("test_") and ".py::" in linea})
    por_archivo: dict = {}
    for item in ids:
        por_archivo.setdefault(item.split("::")[0], []).append(item)
    return {"pruebas": len(ids), "archivos": len(por_archivo), "por_archivo": {k: len(v) for k, v in por_archivo.items()},
            "ids": ids, "digesto": hashlib.sha256("\n".join(ids).encode()).hexdigest(),
            "salida_de_recoleccion": proceso.returncode}


# -- el reparto: por TIEMPO medido, no por tamaño ------------------------------------------------------------------
def tiempos_conocidos() -> dict:
    try:
        return json.loads(TIEMPOS.read_text(encoding="utf-8")).get("segundos", {})
    except (OSError, ValueError):
        return {}


def repartir(archivos: list, particiones: int, segundos: dict) -> list:
    """Reparto por el tiempo más largo primero (LPT): el archivo más caro entra en la partición menos cargada.

    Es la heurística estándar de minimización del tiempo total con máquinas paralelas, y con tiempos medidos deja el
    desequilibrio en una fracción del archivo más caro en vez de en horas. Un archivo sin tiempo conocido entra con la
    mediana de los conocidos, nunca con 0: un desconocido no se cuela gratis en todas las particiones.
    """
    conocidos = sorted(segundos.values())
    mediana = conocidos[len(conocidos) // 2] if conocidos else 1.0
    coste = {ruta: float(segundos.get(ruta.name, mediana)) for ruta in archivos}
    grupos: list = [[] for _ in range(particiones)]
    carga = [0.0] * particiones
    for ruta in sorted(archivos, key=lambda r: coste[r], reverse=True):
        i = carga.index(min(carga))
        grupos[i].append(ruta)
        carga[i] += coste[ruta]
    return [(grupo, round(carga[i], 1)) for i, grupo in enumerate(grupos)]


# -- la ejecución: un archivo a la vez, resultado al terminar cada uno ----------------------------------------------
def _contar(xml: Path, archivo: str = "") -> dict:
    """Las cifras y los IDENTIFICADORES de un XML de JUnit, en la misma forma que los da `--collect-only`.

    `xunit2` no escribe el atributo `file`, así que el identificador se reconstruye: el archivo que se ejecutó,
    más lo que `classname` lleve por encima del módulo (una clase, si la hubiera), más el nombre con sus
    parámetros. Es lo que permite contar contra el manifiesto en vez de confiar en un total.
    """
    try:
        raiz = ET.parse(xml).getroot()
    except (OSError, ET.ParseError):
        return {"pruebas": 0, "fallas": 0, "errores": 0, "omitidas": 0, "ids": []}
    suites = [raiz] if raiz.tag == "testsuite" else list(raiz)
    modulo = Path(archivo).stem if archivo else ""
    ids, cifras = [], {"pruebas": 0, "fallas": 0, "errores": 0, "omitidas": 0}
    for suite in suites:
        cifras["pruebas"] += int(suite.get("tests", 0))
        cifras["fallas"] += int(suite.get("failures", 0))
        cifras["errores"] += int(suite.get("errors", 0))
        cifras["omitidas"] += int(suite.get("skipped", 0))
        for caso in suite.iter("testcase"):
            nombre = caso.get("name")
            if not nombre:
                continue
            fichero = (caso.get("file") or archivo or "").strip()
            clase = (caso.get("classname") or "").strip()
            resto = clase[len(modulo):].lstrip(".") if modulo and clase.startswith(modulo) else ""
            partes = [p for p in ([fichero] + resto.split(".") + [nombre]) if p]
            ids.append("::".join(partes))
    return {**cifras, "ids": ids}


def ejecutar_archivo(repo: Path, salida: Path, archivo: Path, timeout: int) -> dict:
    """Un archivo, su XML, su log y su tiempo. Mata el GRUPO de procesos al expirar: nunca deja huérfanos."""
    xml = salida / "xml" / f"{archivo.stem}.xml"
    log = salida / "logs" / f"{archivo.stem}.log"
    xml.parent.mkdir(parents=True, exist_ok=True)
    log.parent.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}", archivo.name]
    t0 = time.monotonic()
    with open(log, "w") as destino:
        proceso = subprocess.Popen(cmd, cwd=repo, stdout=destino, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            codigo = proceso.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proceso.pid, signal.SIGTERM)
            try:
                codigo = proceso.wait(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(proceso.pid, signal.SIGKILL)
                codigo = proceso.wait()
            codigo = 124 if codigo == 0 else codigo
    return {"archivo": archivo.name, "segundos": round(time.monotonic() - t0, 2), "salida": codigo, **_contar(xml, archivo.name)}


# -- la orquestación: cola compartida, reanudación atada y manifiesto obligatorio -----------------------------------
def _cabecera(repo: Path, manifest: dict, particiones: int, patron: str, timeout: int,
              fragmento: tuple | None = None) -> dict:
    """La identidad de la corrida. Reanudar exige que las cinco coincidan: candidato, manifiesto, entorno y configuración."""
    return {"candidato": {"rama": git(repo, "rev-parse", "--abbrev-ref", "HEAD"), "head": git(repo, "rev-parse", "HEAD"),
                          "huella": huella(repo), "cambios": git(repo, "status", "--short").splitlines()},
            "manifiesto_digesto": manifest["digesto"], "manifiesto_pruebas": manifest["pruebas"],
            "entorno": entorno(), "configuracion": {"particiones": particiones, "patron": patron,
                                                    "timeout": timeout, "fragmento": list(fragmento) if fragmento else None},
            "ejecutor": "verificacion.py", "version_ejecutor": 1}


def _hechos(salida: Path) -> dict:
    """Lo ya ejecutado en esta salida, por archivo. Vacío si no hay progreso que reanudar."""
    hechos = {}
    progreso = salida / "progreso.jsonl"
    if progreso.exists():
        for linea in progreso.read_text(encoding="utf-8").splitlines():
            try:
                fila = json.loads(linea)
            except ValueError:
                continue
            if fila.get("archivo"):
                hechos[fila["archivo"]] = fila
    return hechos


def correr(repo: Path, salida: Path, *, patron: str, particiones: int, timeout: int, nivel: str,
           archivos: list | None = None, reiniciar: bool = False, fragmento: tuple | None = None,
           guardar_tiempos: bool = False) -> dict:
    """Una corrida: manifiesto, reparto por tiempo, cola compartida, progreso incremental y veredicto."""
    import threading
    salida.mkdir(parents=True, exist_ok=True)
    completo = manifiesto(repo, patron) if fragmento else None
    todos_los_archivos = sorted(repo.glob(patron)) if archivos is None else [
        Path(a) if Path(a).is_absolute() else repo / a for a in archivos]
    if fragmento:
        indice, cuantos = fragmento
        plan_global = repartir(todos_los_archivos, cuantos, tiempos_conocidos())
        archivos = [f.name for f in plan_global[indice][0]]
    manifest = manifiesto(repo, patron, archivos)
    cabecera = _cabecera(repo, manifest, particiones, patron, timeout, fragmento)
    if completo:
        cabecera["manifiesto_completo"] = {"digesto": completo["digesto"], "pruebas": completo["pruebas"]}
        (salida / "manifiesto_completo.json").write_text(
            json.dumps({"digesto": completo["digesto"], "ids": completo["ids"]}, indent=0), encoding="utf-8")
    ruta_cabecera = salida / "cabecera.json"
    hechos = {} if reiniciar else _hechos(salida)
    if ruta_cabecera.exists() and hechos:
        previa = json.loads(ruta_cabecera.read_text(encoding="utf-8"))
        iguales = all(previa.get(k) == cabecera.get(k) for k in ("candidato", "manifiesto_digesto", "entorno", "configuracion"))
        if not iguales:
            return {"ok": False, "problema": "LA_SALIDA_PERTENECE_A_OTRO_CANDIDATO_MANIFIESTO_ENTORNO_O_CONFIGURACION",
                    "detalle": {k: (previa.get(k), cabecera.get(k)) for k in ("candidato", "manifiesto_digesto", "entorno", "configuracion")
                                if previa.get(k) != cabecera.get(k)}}
    else:
        hechos = {} if reiniciar else hechos
    ruta_cabecera.write_text(json.dumps(cabecera, indent=1, ensure_ascii=False), encoding="utf-8")

    todos = todos_los_archivos if archivos is None else [Path(a) if Path(a).is_absolute() else repo / a for a in archivos]
    segundos = tiempos_conocidos()
    plan = repartir(todos, max(1, particiones), segundos)
    (salida / "plan.json").write_text(json.dumps(
        {"particiones": [{"i": i, "archivos": [f.name for f in g], "segundos_previstos": s} for i, (g, s) in enumerate(plan)],
         "desequilibrio_previsto_s": round(max(s for _g, s in plan) - min(s for _g, s in plan), 1)}, indent=1), encoding="utf-8")

    pendientes = [f for f in sorted(todos, key=lambda r: -float(segundos.get(r.name, 1.0))) if f.name not in hechos]
    progreso = open(salida / "progreso.jsonl", "a", encoding="utf-8")
    candado, resultados = threading.Lock(), list(hechos.values())
    cola = list(pendientes)

    def obrero():
        while True:
            with candado:
                if not cola:
                    return
                archivo = cola.pop(0)
            fila = ejecutar_archivo(repo, salida, archivo, timeout)
            with candado:
                resultados.append(fila)
                progreso.write(json.dumps({k: v for k, v in fila.items() if k != "ids"}, ensure_ascii=False) + "\n")
                progreso.flush()
                os.fsync(progreso.fileno())

    t0 = time.monotonic()
    hilos = [threading.Thread(target=obrero, daemon=False) for _ in range(max(1, particiones))]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join()
    progreso.close()
    transcurrido = round(time.monotonic() - t0, 1)

    vistos: dict = {}
    for fila in resultados:
        for item in fila.get("ids", []) or _contar(salida / "xml" / f"{Path(fila['archivo']).stem}.xml", fila["archivo"])["ids"]:
            vistos[item] = vistos.get(item, 0) + 1
    esperados = set(manifest["ids"])
    faltan = sorted(esperados - set(vistos)) if esperados else []
    duplicadas = sorted(k for k, n in vistos.items() if n > 1)
    inesperadas = sorted(set(vistos) - esperados) if esperados else []
    cifras = {k: sum(int(f.get(k, 0)) for f in resultados) for k in ("pruebas", "fallas", "errores", "omitidas")}
    sin_terminar = [f["archivo"] for f in resultados if int(f.get("salida", 0)) not in (0, 5)]
    huella_fin = huella(repo)
    informe = {
        "nivel": nivel, "ok": False, "cabecera": cabecera, "huella_fin": huella_fin,
        "candidato_inmutable": huella_fin == cabecera["candidato"]["huella"],
        "segundos": transcurrido, "archivos": len(todos), "reanudados": len(hechos),
        "cifras": cifras, "archivos_sin_terminar": sin_terminar,
        "manifiesto": {"esperadas": manifest["pruebas"], "vistas": len(vistos), "faltan": len(faltan),
                       "duplicadas": len(duplicadas), "inesperadas": len(inesperadas),
                       "faltan_ejemplo": faltan[:10], "duplicadas_ejemplo": duplicadas[:10],
                       "inesperadas_ejemplo": inesperadas[:10]},
        "por_archivo": sorted(({k: v for k, v in f.items() if k != "ids"} for f in resultados),
                              key=lambda f: -float(f.get("segundos", 0))),
    }
    (salida / "vistas.json").write_text(json.dumps(sorted(vistos), indent=0), encoding="utf-8")
    informe["ok"] = bool(informe["candidato_inmutable"] and not sin_terminar and cifras["fallas"] == 0
                         and cifras["errores"] == 0 and not faltan and not duplicadas and not inesperadas)
    (salida / "informe.json").write_text(json.dumps(informe, indent=1, ensure_ascii=False), encoding="utf-8")
    _guardar_tiempos(resultados, salida / "tiempos_medidos.json")
    if guardar_tiempos:
        _guardar_tiempos(resultados, TIEMPOS)
    return informe


def _guardar_tiempos(resultados: list, destino: Path) -> None:
    """Los tiempos medidos, para que el próximo reparto no adivine. Guarda el MÁXIMO visto: un reparto conservador.

    Se escribe SIEMPRE en la salida de la corrida y **sólo con `--guardar-tiempos`** en la base del repositorio:
    una corrida no debe ensuciar el árbol que está verificando.
    """
    try:
        actual = json.loads(destino.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        actual = {"nota": "tiempo por archivo de prueba, en segundos: el máximo medido. Lo usa el reparto.",
                  "segundos": {}}
    segundos = dict(actual.get("segundos", {}))
    for fila in resultados:
        nombre, visto = fila.get("archivo"), float(fila.get("segundos", 0) or 0)
        if nombre and visto > 0:
            segundos[nombre] = max(visto, float(segundos.get(nombre, 0)))
    actual["segundos"] = dict(sorted(segundos.items()))
    actual["actualizado"] = time.strftime("%Y-%m-%d")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(actual, indent=1, ensure_ascii=False), encoding="utf-8")


def consolidar(salidas: list) -> dict:
    """Varios fragmentos de UN candidato, conciliados contra el manifiesto completo.

    Cada fragmento trae su cabecera, su manifiesto completo y las pruebas que vio. Aquí se comprueba que todos
    pertenecen al mismo candidato, manifiesto, entorno y patrón, y que la **unión** de lo visto es exactamente
    el manifiesto completo. Un fragmento que no llegó no se puede disimular: sus pruebas aparecen como faltantes.
    """
    piezas = []
    for ruta in salidas:
        ruta = Path(ruta)
        try:
            piezas.append({"ruta": str(ruta), "informe": json.loads((ruta / "informe.json").read_text(encoding="utf-8")),
                           "vistas": json.loads((ruta / "vistas.json").read_text(encoding="utf-8")),
                           "completo": json.loads((ruta / "manifiesto_completo.json").read_text(encoding="utf-8"))})
        except (OSError, ValueError) as error:
            return {"ok": False, "problema": "UN_FRAGMENTO_NO_DEJO_RESULTADO", "detalle": f"{ruta}: {error}"}
    if not piezas:
        return {"ok": False, "problema": "NO_HAY_FRAGMENTOS_QUE_CONSOLIDAR"}
    primero = piezas[0]["informe"]["cabecera"]
    for pieza in piezas[1:]:
        otra = pieza["informe"]["cabecera"]
        for clave in ("candidato", "entorno"):
            if otra[clave] != primero[clave]:
                return {"ok": False, "problema": "LOS_FRAGMENTOS_NO_SON_DEL_MISMO_CANDIDATO_O_ENTORNO",
                        "detalle": {"clave": clave, "fragmentos": [piezas[0]["ruta"], pieza["ruta"]]}}
        if otra["configuracion"]["patron"] != primero["configuracion"]["patron"]:
            return {"ok": False, "problema": "LOS_FRAGMENTOS_NO_CUBREN_EL_MISMO_PATRON"}
    digestos = {pieza["completo"]["digesto"] for pieza in piezas}
    if len(digestos) != 1:
        return {"ok": False, "problema": "LOS_FRAGMENTOS_VIERON_MANIFIESTOS_DISTINTOS", "detalle": sorted(digestos)}
    esperadas = set(piezas[0]["completo"]["ids"])
    vistas: dict = {}
    for pieza in piezas:
        for item in pieza["vistas"]:
            vistas[item] = vistas.get(item, 0) + 1
    faltan, duplicadas = sorted(esperadas - set(vistas)), sorted(k for k, n in vistas.items() if n > 1)
    inesperadas = sorted(set(vistas) - esperadas)
    cifras = {k: sum(int(pieza["informe"]["cifras"][k]) for pieza in piezas)
              for k in ("pruebas", "fallas", "errores", "omitidas")}
    fragmentos = [{"ruta": pieza["ruta"], "fragmento": pieza["informe"]["cabecera"]["configuracion"]["fragmento"],
                   "segundos": pieza["informe"]["segundos"], "ok": pieza["informe"]["ok"],
                   "inmutable": pieza["informe"]["candidato_inmutable"]} for pieza in piezas]
    informe = {"nivel": "consolidar", "candidato": primero["candidato"], "entorno": primero["entorno"],
               "manifiesto_completo": piezas[0]["completo"]["digesto"], "fragmentos": fragmentos,
               "segundos_del_mas_lento": max(p["informe"]["segundos"] for p in piezas), "cifras": cifras,
               "manifiesto": {"esperadas": len(esperadas), "vistas": len(vistas), "faltan": len(faltan),
                              "duplicadas": len(duplicadas), "inesperadas": len(inesperadas),
                              "faltan_ejemplo": faltan[:10], "duplicadas_ejemplo": duplicadas[:10],
                              "inesperadas_ejemplo": inesperadas[:10]}}
    informe["ok"] = bool(all(f["ok"] for f in fragmentos) and not faltan and not duplicadas and not inesperadas
                         and cifras["fallas"] == 0 and cifras["errores"] == 0)
    return informe


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nivel", choices=NIVELES)
    ap.add_argument("archivos", nargs="*")
    ap.add_argument("--repo", type=Path, default=Path(git(AQUI, "rev-parse", "--show-toplevel")))
    ap.add_argument("--salida", type=Path)
    ap.add_argument("--particiones", type=int, default=max(1, min(os.cpu_count() or 1, 4)))
    ap.add_argument("--patron", default="test_*.py")
    ap.add_argument("--timeout", type=int, default=1800, help="por ARCHIVO, no por partición")
    ap.add_argument("--reiniciar", action="store_true", help="ignorar el progreso de esta salida y empezar de cero")
    ap.add_argument("--fragmento", help="i/N: ejecutar sólo la partición i de N del reparto por tiempo (para CI)")
    ap.add_argument("--guardar-tiempos", action="store_true",
                    help="además de la salida, actualizar la base de tiempos del repositorio (lo ensucia)")
    a = ap.parse_args(argv)
    if a.nivel == "consolidar":
        informe = consolidar(a.archivos)
        print(json.dumps(informe, indent=1, ensure_ascii=False))
        if a.salida:
            a.salida.mkdir(parents=True, exist_ok=True)
            (a.salida / "consolidado.json").write_text(json.dumps(informe, indent=1, ensure_ascii=False), encoding="utf-8")
        return 0 if informe.get("ok") else 1
    repo = a.repo.resolve()
    salida = (a.salida or (repo.parent / f"verificacion-{a.nivel}-{time.strftime('%Y%m%d-%H%M%S')}")).resolve()
    archivos = a.archivos or None
    if a.nivel == "nivel1" and not archivos:
        return int(bool(print("nivel1 necesita los archivos de prueba de lo que tocaste")))
    if a.nivel == "nivel2" and not archivos:
        archivos = sorted({p.name for patron in NIVEL2_FIJO for p in repo.glob(patron)})
    fragmento = None
    if a.fragmento:
        indice, cuantos = (int(x) for x in a.fragmento.split("/"))
        if not 0 <= indice < cuantos:
            return int(bool(print(f"--fragmento {a.fragmento}: el índice va de 0 a {cuantos - 1}")))
        fragmento = (indice, cuantos)
    informe = correr(repo, salida, patron=a.patron, particiones=a.particiones, timeout=a.timeout, nivel=a.nivel,
                     archivos=archivos, reiniciar=a.reiniciar, fragmento=fragmento,
                     guardar_tiempos=a.guardar_tiempos)
    print(json.dumps({k: v for k, v in informe.items() if k != "por_archivo"}, indent=1, ensure_ascii=False))
    print(f"\nsalida: {salida}")
    return 0 if informe.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
