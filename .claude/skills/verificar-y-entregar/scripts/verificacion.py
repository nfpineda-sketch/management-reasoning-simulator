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
import re
import shutil
import signal
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TIEMPOS = AQUI / "tiempos.json"
NIVELES = ("nivel1", "nivel2", "nivel3", "censos", "consolidar")
#: Lo que hace de un archivo de prueba un CENSO DEL ÁRBOL: recorre los módulos del repositorio y fija un inventario
#: (cuántos, cuáles, quién nombra qué). Esos inventarios se mueven con cada módulo nuevo, y son la clase de falla que
#: la certificación integral descubre tarde y cara: cinco rondas de la Enmienda 5 se gastaron en ellos, una ronda por
#: capa. La lista NO se escribe a mano -- se deriva del propio código, de modo que un censo nuevo entra solo.
#: `TD-1050` (2026-12-31): faltaba el quinto patrón y por eso la lista derivada había DEJADO DE VER a los censos más
#: caros. `TD-822` (`95ee47d4`, 2026-12-30) centralizó la enumeración del árbol en `test_tree_sources.python_files`
#: --para que el barrido no contara la copia del repositorio que vive dentro de `.claude/worktrees/` mientras un
#: agente trabaja--, y desde entonces los 16 arneses que recorren el árbol ya NO escriben `rglob("*.py")` en su
#: texto: lo llaman. El selector, que se deriva del texto, se quedó sin reconocerlos. Medido hoy: con el patrón
#: nuevo la lista pasa de 41 a 52 archivos, y los 11 que vuelven son exactamente los que enumeran el árbol por el
#: enumerador compartido, entre ellos los dos que las rondas 3 y 4 de la Enmienda 5 encontraron rojos
#: (`test_clinical_core_systemic_stress.py` y `test_clinical_core_distributive_tone.py`), que es lo que
#: `test_verificacion_executor::test_o4` exige. Sigue sin escribirse a mano y sigue sin ser el repositorio entero
#: (52 de 970).
PATRONES_DE_CENSO = ('rglob("*.py")', "rglob('*.py')", 'glob("**/*.py")', "glob('**/*.py')",
                     "test_tree_sources")
#: `TD-463`: lo que los tres censos más caros necesitan para terminar, medido, no estimado.
TIMEOUT_DE_CENSO = 5400
#: El piso histórico del tiempo de espera por archivo. `TD-486`: es un piso, no un techo -- quedarse en él mató a
#: `test_spanish_sentinel.py` en un nivel 1 del 2026-12-23, que SOLO y sin competencia tarda 1 987 s. El techo real
#: se deriva de la base de tiempos con `techo_de_espera`, de modo que un archivo nuevo y lento no vuelva a necesitar
#: que alguien se acuerde de subir una constante.
TIMEOUT_POR_OMISION = 1800
#: Cuánto margen sobre el archivo más lento MEDIDO. Tres veces: el más lento conocido tarda 1 515 s en el entorno de
#: referencia y en CI, con cuatro obreros compitiendo, los mismos archivos han tardado más del doble.
MARGEN_DE_ESPERA = 3


def archivos_de_censo(repo: Path) -> list:
    """Los archivos de prueba que recorren el árbol de módulos, derivados de su propio texto."""
    out = []
    for ruta in sorted(repo.glob("test_*.py")):
        try:
            texto = ruta.read_text(encoding="utf-8")
        except OSError:
            continue
        if any(patron in texto for patron in PATRONES_DE_CENSO):
            out.append(ruta.name)
    return out


#: Lo que un nivel 2 ejecuta siempre, por lo que protege. Se amplía con las pruebas de lo tocado y de lo afectado.
NIVEL2_FIJO = (
    "test_clinical_core_*.py",            # fisiología del núcleo común
    "test_phase2_amendment_*.py",         # linaje de las enmiendas y su invariancia
    "test_phase3_*lineage*.py",
    "test_shadow_core_isolation.py",      # el núcleo se alcanza sólo por los cruces declarados
    "test_phase3_pressure_grant.py",      # concesiones y compuertas de autoridad
    "test_phase3_ne_authority.py",
    "test_phase3_historical_record_versioning.py",   # registros sellados e índice
    # 2026-12-23: `test_gi_reader_guards.py` se puso aquí como compuerta del lector y NO es una: es un módulo de
    # análisis y recoge CERO pruebas, el único de los 90 de este nivel que lo hace. La compuerta ejecutable del
    # lector y de los mecanismos dormidos es `test_phase3_dormant_guards.py`, con 41 pruebas, y ningún patrón de
    # esta lista la alcanzaba. El nivel 3 sí la corre, así que la garantía no se perdió; el nivel 2 no la llevaba.
    # El archivo de análisis se conserva en la lista --cuesta cero, porque no recoge nada-- para que sus pruebas
    # entren solas si algún día las tiene.
    "test_gi_reader_guards.py",
    "test_phase3_dormant_guards.py",
    # 2026-12-21: las dos compuertas ejecutables que existían y no guardaban nada, porque ningún nivel las corría.
    # Una compuerta que sólo se ejecuta cuando alguien se acuerda de ejecutarla no es una compuerta.
    "test_mechanism_matrix.py",            # la coordenada compartida llega a lo observable por UN camino, no dos
    "test_runtime_shadow_plumbing.py",     # el núcleo se alcanza sólo por los cruces declarados: mención != lectura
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


def techo_de_espera() -> int:
    """El tiempo de espera por archivo que la base de tiempos medidos justifica, redondeado al minuto.

    Se mide contra el archivo más lento de TODA la base, no contra los de la lista que se va a correr: el archivo
    que motivó esto --`test_spanish_sentinel.py`-- no estaba en la base, y un archivo ausente entra con la mediana.
    Mirar el peor conocido da un techo que también cubre a los que todavía nadie midió. Nunca baja del piso.
    """
    segundos = tiempos_conocidos()
    if not segundos:
        return TIMEOUT_POR_OMISION
    peor = max(float(v) for v in segundos.values())
    return max(TIMEOUT_POR_OMISION, -(-int(MARGEN_DE_ESPERA * peor) // 60) * 60)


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
#: Una omisión por CONFIGURACIÓN es un defecto de la verificación, no un estado del código: la prueba existe, es
#: obligatoria y no corrió porque al entorno le faltaba algo. Se cuentan aparte y una corrida con alguna **no** es
#: satisfactoria, por verdes que estén las demás. Las omisiones por condición del caso no están aquí y son correctas.
OMISION_POR_CONFIGURACION = ("MRS_TEST_POSTGRES_URL", "MRS_CORE_CERTIFICATION_PREVIEW",
                             # Una afirmación sobre si ESTA máquina es el entorno de referencia para la
                             # verificación exacta. Fuera de la referencia se omite, y la omisión SIGUE
                             # impidiendo el verde: la garantía es la misma, pero deja de leerse como un
                             # defecto del código. La condición 10 de la compuerta lo dice aparte.
                             "MRS_NUMERIC_REFERENCE_ENVIRONMENT",
                             # `TD-484`: el criterio es coincidencia de TEXTO, y por eso se quedaba corto. Un
                             # barrido AST de los 66 motivos de omisión del árbol (2026-12-23) encontró tres que
                             # dependen del entorno y NO de la condición del caso: la prueba es obligatoria y no
                             # corrió porque a ESTA copia le faltaba algo. No se dispararon en la certificación
                             # integral --los dos archivos que las llevan salieron con 0 omitidas-- así que
                             # añadirlas endurece el criterio sin reescribir ninguna cifra ya informada.
                             "No pack in this checkout",
                             "the commit where Phase 0 started is not in this clone",
                             "the failed encounter's store is not on disk in this environment")


def _pg_bin() -> Path:
    """El directorio de binarios de PostgreSQL, BUSCADO y no fijado a una versión.

    2026-12-21 (defecto del ejecutor, TD-197): estaba escrito `/usr/lib/postgresql/16/bin`. Este contenedor tiene la
    16; el ejecutor de GitHub trae otra versión, así que allí `initdb` no existía, las pruebas que piden PostgreSQL se
    omitían POR CONFIGURACIÓN y la corrida no era satisfactoria — por una ruta, no por el código. Es exactamente la
    clase «defecto del ejecutor» y no una regresión.

    Orden: lo que diga `MRS_PG_BIN`, después la versión MÁS ALTA instalada bajo `/usr/lib/postgresql`, después lo que
    diga `pg_config --bindir`, y por último el `initdb` que haya en el PATH. Si no hay ninguno se devuelve la ruta
    escrita, para que el motivo siga siendo `SIN_BINARIOS` con una ruta que mirar y no un fallo opaco.
    """
    escrito = os.environ.get("MRS_PG_BIN")
    if escrito:
        return Path(escrito)
    candidatos = sorted(Path("/usr/lib/postgresql").glob("*/bin"),
                        key=lambda ruta: int(ruta.parent.name) if ruta.parent.name.isdigit() else -1,
                        reverse=True)
    for ruta in candidatos:
        if (ruta / "initdb").exists():
            return ruta
    try:
        hallado = subprocess.run(["pg_config", "--bindir"], capture_output=True, text=True, timeout=30)
        if hallado.returncode == 0 and (Path(hallado.stdout.strip()) / "initdb").exists():
            return Path(hallado.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    en_ruta = shutil.which("initdb")
    if en_ruta:
        return Path(en_ruta).parent
    return Path("/usr/lib/postgresql/16/bin")


PG_BIN = _pg_bin()
#: Fuera del directorio de salida a propósito: PostgreSQL rehúsa correr como root y el usuario `postgres` no puede
#: entrar en los temporales de la sesión. Se borra entero al terminar.
#:
#: Y, desde `TD-278`, **por corrida y no global**. El directorio y el puerto eran constantes del módulo
#: (`/var/tmp/mrs-pg-nivel3`, `55433`), y `test_verificacion_executor.py` corre el ejecutor DENTRO del ejecutor: la
#: preparación del cluster de dentro empieza por `parar()`, que hace `pg_ctl stop` y `rmtree(PG_HOME)` sobre esa ruta
#: fija y **destruía el cluster del de fuera** mientras los demás archivos de la misma corrida lo estaban usando. El
#: síntoma, reproducido el 2026-12-22: `FATAL: database "mrs_test_phase0_submission_guard_on_postgres" does not
#: exist` a mitad de corrida, y antes de eso un registro que se guardaba y luego no se podía releer (`TD-277`).
#:
#: La ruta se deriva del directorio de SALIDA, que es único por corrida, pero **no vive dentro de él**: el socket de
#: dominio unix tiene un límite de 107 caracteres y los directorios de salida de esta sesión ya pasan de cien. Un
#: resumen corto bajo `/var/tmp` da unicidad sin pasarse de largo, y cada corrida borra sólo lo suyo.
PG_PORT_BASE = 55433


def _pg_marca(salida) -> str:
    """Un resumen corto y estable del directorio de salida: la misma corrida siempre da el mismo, dos corridas no."""
    return hashlib.sha256(str(Path(salida).resolve()).encode()).hexdigest()[:10]


def pg_home(salida) -> Path:
    forzado = os.environ.get("MRS_PG_HOME")
    return Path(forzado) if forzado else Path(f"/var/tmp/mrs-pg-{_pg_marca(salida)}")


def pg_port(salida) -> int:
    """Un puerto propio por corrida, derivado del mismo resumen y comprobado libre."""
    forzado = os.environ.get("MRS_PG_PORT")
    if forzado:
        return int(forzado)
    import socket
    inicio = PG_PORT_BASE + int(_pg_marca(salida), 16) % 2000
    for puerto in range(inicio, inicio + 50):
        with socket.socket() as sonda:
            try:
                sonda.bind(("127.0.0.1", puerto))
            except OSError:
                continue
            return puerto
    raise RuntimeError(f"no hay ningún puerto libre entre {inicio} y {inicio + 50}")


#: PostgreSQL se niega a correr como root, así que en este contenedor —donde la corrida SÍ es root— hay que bajar al
#: usuario `postgres`. En GitHub Actions la corrida NO es root: allí no hay a quién bajar, `su` no está permitido y
#: dar el directorio a `postgres` lanza `PermissionError`. Medido el 2026-12-22 (`TD-270`, `TD-274`): por eso los
#: cinco archivos de PostgreSQL se omitían en CI y la compuerta de la integral nunca podía cumplir su condición.
def _como_root() -> bool:
    """Si la corrida es root. Es una función y no una constante para poder medir las dos ramas con `monkeypatch`."""
    return os.geteuid() == 0


def _pg(*args: str, usuario: str = "postgres") -> subprocess.CompletedProcess:
    """Una orden del cluster: bajando a `postgres` si somos root, y tal cual si no lo somos."""
    orden = " ".join(args)
    if _como_root():
        return subprocess.run(["su", usuario, "-s", "/bin/bash", "-c", orden], capture_output=True, text=True)
    return subprocess.run(["/bin/bash", "-c", orden], capture_output=True, text=True)


def postgres_desechable(archivos: list, salida) -> tuple:
    """Un PostgreSQL desechable para los archivos que lo piden, con una base por archivo.

    Aislamiento: cada archivo recibe su propia base, así que dos que se repartan a particiones distintas no se pisan
    —varios de ellos borran y recrean sus tablas—. Inicialización y borrado automáticos: el cluster se crea aquí y se
    destruye en `finally`, pase lo que pase. Si no se puede levantar, se devuelve el motivo y las pruebas que lo
    piden se omitirán: esa omisión es POR CONFIGURACIÓN y hará que la corrida no sea satisfactoria.
    """
    piden = []
    for archivo in archivos:
        try:
            if "MRS_TEST_POSTGRES_URL" in archivo.read_text(encoding="utf-8"):
                piden.append(archivo.name)
        except OSError:
            continue
    if not piden:
        return (lambda: None), {}, {"pedido_por": [], "estado": "NO_HACE_FALTA"}
    if not (PG_BIN / "initdb").exists():
        return (lambda: None), {}, {"pedido_por": piden, "estado": "SIN_BINARIOS", "ruta": str(PG_BIN)}
    casa, puerto = pg_home(salida), pg_port(salida)

    def parar():
        _pg(str(PG_BIN / "pg_ctl"), "-D", str(casa / "data"), "-w", "stop")
        shutil.rmtree(casa, ignore_errors=True)

    parar()
    # 2026-12-22 (defecto del ejecutor, TD-204bis -> ver TD-270): este bloque levantaba una excepción y MATABA al
    # ejecutor antes de que escribiera su informe. Medido en GitHub Actions: `PermissionError: [Errno 1] Operation
    # not permitted: '/var/tmp/mrs-pg-nivel3'`, porque allí el usuario no es root y `chown` no está permitido, y
    # tres fragmentos de diez murieron sin dejar ni una cifra. Lo introdujo la reparación de TD-201, que hizo que
    # PostgreSQL se levantara en CUALQUIER nivel: antes sólo lo intentaba el nivel 3.
    #
    # Ahora falla CERRADO: cualquier fallo de preparación se devuelve como estado con su motivo, las pruebas que lo
    # piden se omiten POR CONFIGURACIÓN y, por la regla del propio ejecutor, la corrida NO es satisfactoria. La
    # garantía se conserva entera —una omisión sigue impidiendo el verde— y el informe se escribe igual, que es lo
    # único que este cambio añade.
    try:
        (casa / "data").mkdir(parents=True, exist_ok=True)
        (casa / "sock").mkdir(parents=True, exist_ok=True)
        if _como_root():
            # Sólo cuando hace falta: si la corrida no es root, el cluster corre como el usuario actual, que ya es
            # dueño de lo que acaba de crear, y dárselo a `postgres` sería pedir un permiso que no se tiene.
            shutil.chown(casa, "postgres", "postgres")
            for hijo in (casa / "data", casa / "sock"):
                shutil.chown(hijo, "postgres", "postgres")
    except (OSError, LookupError) as error:
        parar()
        return (lambda: None), {}, {"pedido_por": piden, "estado": "NO_SE_PUDO_PREPARAR",
                                    "detalle": f"{type(error).__name__}: {error}",
                                    "significa": ("el entorno no permite preparar el cluster desechable (p. ej. no "
                                                  "se puede dar su directorio al usuario `postgres` porque la "
                                                  "corrida no es root). Las pruebas que lo piden se omiten POR "
                                                  "CONFIGURACIÓN y la corrida NO es satisfactoria: la garantía no "
                                                  "se afloja, sólo se deja de matar al ejecutor")}
    hecho = _pg(str(PG_BIN / "initdb"), "-D", str(casa / "data"), "-U", "mrs", "--auth=trust", "-E", "UTF8")
    if hecho.returncode != 0:
        parar()
        return (lambda: None), {}, {"pedido_por": piden, "estado": "INITDB_FALLO", "detalle": hecho.stderr[-300:]}
    arranque = _pg(str(PG_BIN / "pg_ctl"), "-D", str(casa / "data"), "-o",
                   f"'-p {puerto} -k {casa / 'sock'} -c listen_addresses=127.0.0.1'",
                   "-l", str(casa / "server.log"), "-w", "start")
    if arranque.returncode != 0:
        parar()
        return (lambda: None), {}, {"pedido_por": piden, "estado": "ARRANQUE_FALLO", "detalle": arranque.stderr[-300:]}
    # Qué binario levantó el cluster. El informe decía `LEVANTADO`, el puerto y cuántas bases, pero no con QUÉ
    # versión: medido el 2026-12-22, una prueba de PostgreSQL pasa aquí y falla en GitHub Actions, y sin esta línea
    # no se puede siquiera preguntar si la versión es el eje (`TD-277`).
    version = _pg(str(PG_BIN / "initdb"), "--version")
    urls = {}
    for nombre in piden:
        base = "mrs_" + re.sub(r"[^a-z0-9_]", "_", Path(nombre).stem.lower())[:50]
        creada = subprocess.run(["psql", "-h", "127.0.0.1", "-p", str(puerto), "-U", "mrs", "-d", "postgres",
                                 "-c", f"create database {base};"], capture_output=True, text=True)
        if creada.returncode != 0:
            parar()
            return (lambda: None), {}, {"pedido_por": piden, "estado": "BASE_FALLO", "detalle": creada.stderr[-300:]}
        urls[nombre] = f"postgresql://mrs@127.0.0.1:{puerto}/{base}"
    return parar, urls, {"pedido_por": piden, "estado": "LEVANTADO", "puerto": puerto, "bases": len(urls),
                         "version": (version.stdout or version.stderr).strip()[:120],
                         "binarios": str(PG_BIN), "cluster": str(casa)}


def _contar(xml: Path, archivo: str = "") -> dict:
    """Las cifras y los IDENTIFICADORES de un XML de JUnit, en la misma forma que los da `--collect-only`.

    `xunit2` no escribe el atributo `file`, así que el identificador se reconstruye: el archivo que se ejecutó,
    más lo que `classname` lleve por encima del módulo (una clase, si la hubiera), más el nombre con sus
    parámetros. Es lo que permite contar contra el manifiesto en vez de confiar en un total.
    """
    try:
        raiz = ET.parse(xml).getroot()
    except (OSError, ET.ParseError):
        return {"pruebas": 0, "fallas": 0, "errores": 0, "omitidas": 0, "omitidas_por_configuracion": 0,
                "motivos_de_configuracion": [], "motivos_de_omision": {}, "ids": [], "ids_fallidos": []}
    suites = [raiz] if raiz.tag == "testsuite" else list(raiz)
    modulo = Path(archivo).stem if archivo else ""
    ids, cifras = [], {"pruebas": 0, "fallas": 0, "errores": 0, "omitidas": 0, "omitidas_por_configuracion": 0}
    motivos, fallidos, todos_los_motivos = [], [], {}
    for suite in suites:
        cifras["pruebas"] += int(suite.get("tests", 0))
        cifras["fallas"] += int(suite.get("failures", 0))
        cifras["errores"] += int(suite.get("errors", 0))
        cifras["omitidas"] += int(suite.get("skipped", 0))
        for caso in suite.iter("testcase"):
            for salto in caso.findall("skipped"):
                mensaje = (salto.get("message") or "")
                # `TD-484`: TODO motivo de omisión se cuenta y se nombra, clasificado o no. El criterio de arriba
                # es una lista escrita a mano y puede volver a quedarse corta; lo que no puede volver a pasar es que
                # un motivo nuevo no aparezca en ninguna parte del informe.
                clave = mensaje.strip()[:120] or "(sin motivo)"
                todos_los_motivos[clave] = todos_los_motivos.get(clave, 0) + 1
                if any(marca in mensaje for marca in OMISION_POR_CONFIGURACION):
                    cifras["omitidas_por_configuracion"] += 1
                    motivos.append(clave)
        for caso in suite.iter("testcase"):
            nombre = caso.get("name")
            if not nombre:
                continue
            fichero = (caso.get("file") or archivo or "").strip()
            clase = (caso.get("classname") or "").strip()
            resto = clase[len(modulo):].lstrip(".") if modulo and clase.startswith(modulo) else ""
            partes = [p for p in ([fichero] + resto.split(".") + [nombre]) if p]
            identificador = "::".join(partes)
            ids.append(identificador)
            # `TD-485`: el log de pytest de cada archivo va al artefacto, no a la salida estándar, así que el log de
            # una corrida de GitHub Actions decía CUÁNTAS fallas hubo y en qué archivos, pero nunca CUÁLES pruebas.
            # El 2026-12-23 eso dejó 24 fallas del nivel 2 clasificables sólo por archivo, y el artefacto no se puede
            # descargar desde aquí (vive en un host que la red de la sesión no permite). El identificador ya estaba
            # calculado: lo único que faltaba era separar los que fallaron y subirlos al informe, que sí se imprime.
            if caso.find("failure") is not None or caso.find("error") is not None:
                fallidos.append(identificador)
    return {**cifras, "motivos_de_configuracion": sorted(set(motivos)),
            "motivos_de_omision": todos_los_motivos, "ids": ids, "ids_fallidos": fallidos}


def ejecutar_archivo(repo: Path, salida: Path, archivo: Path, timeout: int, extra: tuple = (),
                     url_postgres: str | None = None) -> dict:
    """Un archivo, su XML, su log y su tiempo. Mata el GRUPO de procesos al expirar: nunca deja huérfanos."""
    xml = salida / "xml" / f"{archivo.stem}.xml"
    log = salida / "logs" / f"{archivo.stem}.log"
    xml.parent.mkdir(parents=True, exist_ok=True)
    log.parent.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *extra, f"--junitxml={xml}", archivo.name]
    t0 = time.monotonic()
    entorno_hijo = None
    if url_postgres:
        entorno_hijo = {**os.environ, "MRS_TEST_POSTGRES_URL": url_postgres}
    expiro, senal = False, None
    with open(log, "w") as destino:
        proceso = subprocess.Popen(cmd, cwd=repo, stdout=destino, stderr=subprocess.STDOUT, start_new_session=True,
                                   env=entorno_hijo)
        try:
            codigo = proceso.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            # 2026-12-21 (defecto del ejecutor, TD-202): esto terminaba en `codigo = 124 if codigo == 0 else codigo`,
            # y un proceso al que se mata con SIGTERM NO sale 0: sale -15. Así que el 124 —la marca de «lo mató el
            # tiempo de espera»— no se ponía casi nunca, y el archivo quedaba con un código negativo, dentro de
            # `archivos_sin_terminar` y sin nada que lo distinguiera de un archivo con fallas reales. Es el defecto
            # que hizo posible leer 35 fallas reales como artefactos del límite. Ahora el 124 se pone SIEMPRE que
            # expira, y la señal real se conserva aparte, para diagnosticar.
            expiro = True
            os.killpg(proceso.pid, signal.SIGTERM)
            try:
                codigo = proceso.wait(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(proceso.pid, signal.SIGKILL)
                codigo = proceso.wait()
            senal, codigo = codigo, 124
    fila = {"archivo": archivo.name, "segundos": round(time.monotonic() - t0, 2), "salida": codigo,
            **_contar(xml, archivo.name)}
    if expiro:
        fila["expiro"] = True
        fila["senal_al_matarlo"] = senal
    return fila


# -- la orquestación: cola compartida, reanudación atada y manifiesto obligatorio -----------------------------------
def _cabecera(repo: Path, manifest: dict, particiones: int, patron: str, timeout: int,
              fragmento: tuple | None = None, extra: tuple = ()) -> dict:
    """La identidad de la corrida. Reanudar exige que las cinco coincidan: candidato, manifiesto, entorno y configuración."""
    return {"candidato": {"rama": git(repo, "rev-parse", "--abbrev-ref", "HEAD"), "head": git(repo, "rev-parse", "HEAD"),
                          "huella": huella(repo), "cambios": git(repo, "status", "--short").splitlines()},
            "manifiesto_digesto": manifest["digesto"], "manifiesto_pruebas": manifest["pruebas"],
            "entorno": entorno(), "configuracion": {"particiones": particiones, "patron": patron,
                                                    "timeout": timeout, "fragmento": list(fragmento) if fragmento else None,
                              "pytest_extra": list(extra)},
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
           guardar_tiempos: bool = False, extra: tuple = ()) -> dict:
    """Una corrida: manifiesto, reparto por tiempo, cola compartida, progreso incremental y veredicto."""
    import threading
    salida.mkdir(parents=True, exist_ok=True)
    extra = tuple(extra)
    # La vista previa de certificacion hay que pedirla DOS veces: la variable y el plugin. Con la variable sola, el
    # porton de linaje rechaza el candidato y decenas de pruebas fallan como si el codigo estuviera roto. Medido el
    # 2026-12-22: 33 de 40 de `test_runtime_authority_surface.py` en una corrida con la variable puesta y sin `-p`.
    # Falla CERRADO en vez de entregar esas cifras: no se anade el plugin por cuenta propia, porque pedirlo dos veces
    # es justamente lo que el plugin documenta.
    pedida = (os.environ.get("MRS_CORE_CERTIFICATION_PREVIEW") or "").strip()
    if pedida and not any("test_core_certification_preview" in str(x) for x in extra):
        return {"ok": False, "problema": "LA_VISTA_PREVIA_ESTA_PEDIDA_POR_VARIABLE_Y_EL_PLUGIN_NO_SE_CARGA",
                "detalle": {"MRS_CORE_CERTIFICATION_PREVIEW": pedida, "pytest_extra": list(extra),
                            "que_hacer": "anade --pytest-extra '-p test_core_certification_preview', o desactiva la "
                                         "variable; con la variable sola la vista previa NO se aplica y el porton de "
                                         "linaje rechaza el candidato"}}
    todos_los_archivos = sorted(repo.glob(patron)) if archivos is None else [
        Path(a) if Path(a).is_absolute() else repo / a for a in archivos]
    # `TD-469`: el manifiesto completo contra el que se concilia es el de LA LISTA QUE SE REPARTE, no el del patrón.
    # Con el patrón son lo mismo mientras la lista venga de él --el caso del nivel 3-- pero el nivel 2 corre una
    # lista fija de 90 archivos, y pedir el manifiesto del patrón diría que su fragmento cubre una fracción de TODO
    # el repositorio. Un «manifiesto completo» que no es el del trabajo no concilia nada: miente sobre la cobertura.
    completo = manifiesto(repo, patron, [f.name for f in todos_los_archivos]) if fragmento else None
    if fragmento:
        indice, cuantos = fragmento
        plan_global = repartir(todos_los_archivos, cuantos, tiempos_conocidos())
        archivos = [f.name for f in plan_global[indice][0]]
    manifest = manifiesto(repo, patron, archivos)
    cabecera = _cabecera(repo, manifest, particiones, patron, timeout, fragmento, extra)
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
    # CUALQUIER nivel levanta su propio PostgreSQL desechable si alguno de los archivos que va a correr lo pide, con
    # una base por archivo: sin él, esas pruebas se omiten POR CONFIGURACIÓN y la corrida no es satisfactoria. Se
    # destruye en `finally`, pase lo que pase.
    #
    # 2026-12-21 (defecto del ejecutor, TD-201): esto decía `if nivel == "nivel3"`, y en cualquier otro nivel el
    # estado salía `NO_APLICA` aunque los archivos pedidos fueran justamente los de PostgreSQL. Medido: un nivel 1
    # sobre `test_store_integrity_on_postgres.py` y `test_phase0_submission_guard_on_postgres.py` informaba
    # `postgres: NO_APLICA` y **15 omisiones por configuración** con los binarios instalados y disponibles en la
    # máquina. El nivel 2 tiene el mismo agujero en cuanto las pruebas de lo tocado arrastran un archivo de
    # PostgreSQL. No hace falta una condición de nivel: `postgres_desechable` ya devuelve `NO_HACE_FALTA` sin
    # levantar nada cuando ningún archivo lo menciona, así que la decisión la toman los archivos y no el nivel.
    parar_postgres, urls_postgres, estado_postgres = postgres_desechable(todos, salida)

    # Un obrero que muere deja archivos sin ejecutar. El manifiesto lo acaba detectando como pruebas que faltan, pero
    # sin decir POR QUÉ: medido el 2026-12-21, un doble de prueba con una firma vieja mató al obrero y la corrida
    # informó "faltan pruebas" sin nombrar la excepción. Se registra aquí y el informe la nombra.
    caidas: list = []

    def obrero():
        while True:
            with candado:
                if not cola:
                    return
                archivo = cola.pop(0)
            try:
                fila = ejecutar_archivo(repo, salida, archivo, timeout, extra,
                                        url_postgres=urls_postgres.get(archivo.name))
            except BaseException as error:                 # noqa: BLE001 - se registra y se sigue con los demás
                with candado:
                    caidas.append({"archivo": archivo.name, "excepcion": type(error).__name__, "detalle": str(error)[:300]})
                continue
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
    parar_postgres()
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
    cifras = {k: sum(int(f.get(k, 0)) for f in resultados)
              for k in ("pruebas", "fallas", "errores", "omitidas", "omitidas_por_configuracion")}
    motivos_de_configuracion = sorted({m for f in resultados for m in (f.get("motivos_de_configuracion") or [])})
    fallidas = sorted({i for f in resultados for i in (f.get("ids_fallidos") or [])})
    motivos_de_omision: dict = {}
    for f in resultados:
        for motivo, cuantas in (f.get("motivos_de_omision") or {}).items():
            motivos_de_omision[motivo] = motivos_de_omision.get(motivo, 0) + int(cuantas)
    # CUIDADO con el nombre: esto NO es «no terminó». Es «pytest salió con un código distinto de 0 y de 5», y el
    # código 1 significa «hubo fallas». Un archivo que termina perfectamente con una falla cae aquí. El 2026-12-21
    # eso me llevó a clasificar 35 fallas reales como artefactos del tiempo de espera: los cinco archivos rojos
    # aparecían en esta lista y lo leí como que los había matado el límite. El campo se conserva —lo leen el
    # consolidado y el flujo— y el informe lo etiqueta por lo que es.
    sin_terminar = [f["archivo"] for f in resultados if int(f.get("salida", 0)) not in (0, 5)]
    # Y lo que de verdad hacía falta, que el encargo del 2026-12-21 pide por su nombre: distinguir las regresiones
    # reales de las pruebas incompletas por tiempo de espera y de los defectos del ejecutor. No se infiere, se lee
    # del código de salida de pytest, que ya lo dice:
    #   0 = verde · 1 = hubo fallas · 2 = interrumpido · 3 = error interno · 4 = mal uso · 5 = no recogió ninguna
    #   124 = lo mató el tiempo de espera DE ESTE ejecutor (lo pone `ejecutar_archivo`, no pytest)
    # Un archivo con fallas y uno que expiró son cosas distintas y hasta hoy caían en la misma lista.
    clases = {0: "verde", 1: "hubo_fallas", 2: "interrumpido", 3: "error_interno_de_pytest",
              4: "mal_uso_de_pytest", 5: "ninguna_prueba_recogida", 124: "expiro_el_tiempo_de_espera"}
    clasificacion: dict = {}
    for f in resultados:
        codigo = int(f.get("salida", 0))
        clasificacion.setdefault(clases.get(codigo, f"salida_{codigo}_el_proceso_murio"), []).append(f["archivo"])
    huella_fin = huella(repo)
    informe = {
        "nivel": nivel, "ok": False, "cabecera": cabecera, "huella_fin": huella_fin,
        "candidato_inmutable": huella_fin == cabecera["candidato"]["huella"],
        "segundos": transcurrido, "archivos": len(todos), "reanudados": len(hechos),
        "cifras": cifras, "archivos_sin_terminar": sin_terminar,
        "pruebas_fallidas": {"cuantas": len(fallidas), "identificadores": fallidas,
                             "significa": ("los identificadores de las pruebas que fallaron o dieron error, leídos "
                                           "del XML. Van en el informe --que se imprime-- y no sólo en el log de "
                                           "cada archivo, que queda dentro del artefacto: sin esto, una corrida "
                                           "remota se puede clasificar por archivo pero no por prueba")},
        "omisiones": {"cuantas": cifras["omitidas"], "por_motivo": dict(sorted(motivos_de_omision.items())),
                      "significa": ("cada motivo de omisión con su conteo, esté clasificado como de configuración "
                                    "o no. El criterio de clasificación es una lista de texto y puede quedarse "
                                    "corta; esta lista no, porque se lee entera del XML")},
        "clasificacion_de_salida": {
            **{k: sorted(v) for k, v in sorted(clasificacion.items())},
            "significa": ("cada archivo bajo el código con que salió pytest, para no confundir una regresión real "
                          "('hubo_fallas') con una prueba incompleta por tiempo de espera "
                          "('expiro_el_tiempo_de_espera') ni con un defecto del ejecutor (el resto). "
                          "`archivos_sin_terminar`, que se conserva, NO distingue entre esas tres cosas"),
        },
        "obreros_caidos": {"cuantos": len(caidas), "casos": caidas[:10],
                           "significa": ("un obrero murió con una excepción y dejó archivos sin ejecutar: la corrida "
                                         "NO es satisfactoria y el motivo se nombra aquí, no sólo como pruebas que faltan")},
        "postgres": estado_postgres,
        "omisiones_por_configuracion": {"cuantas": cifras["omitidas_por_configuracion"],
                                        "motivos": motivos_de_configuracion,
                                        "significa": ("una prueba obligatoria que no corrió porque al entorno le "
                                                      "faltaba algo: mientras haya una, la corrida NO es satisfactoria")},
        "manifiesto": {"esperadas": manifest["pruebas"], "vistas": len(vistos), "faltan": len(faltan),
                       "duplicadas": len(duplicadas), "inesperadas": len(inesperadas),
                       "faltan_ejemplo": faltan[:10], "duplicadas_ejemplo": duplicadas[:10],
                       "inesperadas_ejemplo": inesperadas[:10]},
        "por_archivo": sorted(({k: v for k, v in f.items() if k != "ids"} for f in resultados),
                              key=lambda f: -float(f.get("segundos", 0))),
    }
    (salida / "vistas.json").write_text(json.dumps(sorted(vistos), indent=0), encoding="utf-8")
    informe["ok"] = bool(informe["candidato_inmutable"] and not sin_terminar and cifras["fallas"] == 0
                         and cifras["errores"] == 0 and not faltan and not duplicadas and not inesperadas
                         and cifras["omitidas_por_configuracion"] == 0 and not caidas)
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


def _pieza(ruta: Path) -> dict:
    """Un fragmento, completo o no. Un fragmento que murió no se descarta: se lee lo que alcanzó a dejar."""
    ruta = Path(ruta)
    pieza = {"ruta": str(ruta), "informe": None, "vistas": None, "completo": None, "faltas": []}
    for clave, nombre in (("informe", "informe.json"), ("vistas", "vistas.json"), ("completo", "manifiesto_completo.json")):
        try:
            pieza[clave] = json.loads((ruta / nombre).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pieza["faltas"].append(nombre)
    if pieza["vistas"] is None:
        # El fragmento no llegó a escribir su resumen: se reconstruye de los XML que sí dejó.
        vistas, cifras = [], {"pruebas": 0, "fallas": 0, "errores": 0, "omitidas": 0}
        for xml in sorted((ruta / "xml").glob("*.xml")):
            contado = _contar(xml, xml.stem + ".py")
            vistas += contado["ids"]
            for k in cifras:
                cifras[k] += contado[k]
        pieza["vistas"] = sorted(set(vistas))
        pieza["cifras_reconstruidas"] = cifras
    return pieza


def consolidar(salidas: list, esperados: int | None = None) -> dict:
    """Varios fragmentos de UN candidato, conciliados contra el manifiesto completo.

    Consolida **aunque un fragmento haya fallado o expirado**: de un fragmento sin resumen se leen los XML que
    alcanzó a dejar, y lo que no se ejecutó aparece como **pruebas faltantes**. Nunca declara verde una
    certificación incompleta: basta una prueba que falte, sobre o se repita, o un fragmento sin resultado, para
    que `ok` sea falso.
    """
    piezas = [_pieza(ruta) for ruta in salidas]
    if not piezas:
        return {"ok": False, "problema": "NO_HAY_FRAGMENTOS_QUE_CONSOLIDAR"}
    problemas = []
    completos = [p for p in piezas if p["completo"]]
    if not completos:
        return {"ok": False, "problema": "NINGUN_FRAGMENTO_TRAE_EL_MANIFIESTO_COMPLETO",
                "fragmentos": [{"ruta": p["ruta"], "faltas": p["faltas"]} for p in piezas]}
    digestos = {p["completo"]["digesto"] for p in completos}
    if len(digestos) != 1:
        return {"ok": False, "problema": "LOS_FRAGMENTOS_VIERON_MANIFIESTOS_DISTINTOS", "detalle": sorted(digestos)}

    con_informe = [p for p in piezas if p["informe"]]
    cabeceras = [p["informe"]["cabecera"] for p in con_informe]
    if cabeceras:
        primera = cabeceras[0]
        for otra in cabeceras[1:]:
            for clave in ("candidato", "entorno"):
                if otra[clave] != primera[clave]:
                    return {"ok": False, "problema": "LOS_FRAGMENTOS_NO_SON_DEL_MISMO_CANDIDATO_O_ENTORNO",
                            "detalle": clave}
            if otra["configuracion"]["patron"] != primera["configuracion"]["patron"]:
                return {"ok": False, "problema": "LOS_FRAGMENTOS_NO_CUBREN_EL_MISMO_PATRON"}
    else:
        primera = {"candidato": None, "entorno": None}

    indices = sorted(p["informe"]["cabecera"]["configuracion"]["fragmento"][0] for p in con_informe
                     if (p["informe"]["cabecera"]["configuracion"] or {}).get("fragmento"))
    if esperados is not None:
        declarados = {tuple(p["informe"]["cabecera"]["configuracion"]["fragmento"]) for p in con_informe
                      if (p["informe"]["cabecera"]["configuracion"] or {}).get("fragmento")}
        if any(cuantos != esperados for _i, cuantos in declarados):
            problemas.append("UN_FRAGMENTO_SE_REPARTIO_CONTRA_OTRO_TOTAL")
        if sorted(i for i, _c in declarados) != list(range(esperados)):
            problemas.append("FALTAN_FRAGMENTOS")
    sin_resultado = [p["ruta"] for p in piezas if p["informe"] is None]
    if sin_resultado:
        problemas.append("UN_FRAGMENTO_NO_DEJO_RESUMEN")

    esperadas = set(completos[0]["completo"]["ids"])
    vistas: dict = {}
    for pieza in piezas:
        for item in pieza["vistas"]:
            vistas[item] = vistas.get(item, 0) + 1
    faltan, duplicadas = sorted(esperadas - set(vistas)), sorted(k for k, n in vistas.items() if n > 1)
    inesperadas = sorted(set(vistas) - esperadas)
    cifras = {k: 0 for k in ("pruebas", "fallas", "errores", "omitidas")}
    for pieza in piezas:
        origen = pieza["informe"]["cifras"] if pieza["informe"] else pieza.get("cifras_reconstruidas", {})
        for k in cifras:
            cifras[k] += int(origen.get(k, 0))
    fragmentos = [{"ruta": p["ruta"], "faltas": p["faltas"],
                   "fragmento": (p["informe"]["cabecera"]["configuracion"].get("fragmento") if p["informe"] else None),
                   "segundos": (p["informe"]["segundos"] if p["informe"] else None),
                   "ok": (p["informe"]["ok"] if p["informe"] else False),
                   "inmutable": (p["informe"]["candidato_inmutable"] if p["informe"] else None),
                   "sin_terminar": (p["informe"]["archivos_sin_terminar"] if p["informe"] else None)} for p in piezas]
    informe = {"nivel": "consolidar", "candidato": primera["candidato"], "entorno": primera["entorno"],
               "manifiesto_completo": completos[0]["completo"]["digesto"], "fragmentos_esperados": esperados,
               "fragmentos_con_resumen": len(con_informe), "fragmentos": fragmentos, "problemas": problemas,
               "segundos_del_mas_lento": max([f["segundos"] or 0 for f in fragmentos], default=0), "cifras": cifras,
               "manifiesto": {"esperadas": len(esperadas), "vistas": len(vistas), "faltan": len(faltan),
                              "duplicadas": len(duplicadas), "inesperadas": len(inesperadas),
                              "faltan_ejemplo": faltan[:10], "duplicadas_ejemplo": duplicadas[:10],
                              "inesperadas_ejemplo": inesperadas[:10]}}
    informe["ok"] = bool(not problemas and all(f["ok"] for f in fragmentos) and not faltan and not duplicadas
                         and not inesperadas and cifras["fallas"] == 0 and cifras["errores"] == 0)
    return informe


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nivel", choices=NIVELES)
    ap.add_argument("archivos", nargs="*")
    ap.add_argument("--repo", type=Path, default=Path(git(AQUI, "rev-parse", "--show-toplevel")))
    ap.add_argument("--salida", type=Path)
    ap.add_argument("--particiones", type=int, default=max(1, min(os.cpu_count() or 1, 4)))
    ap.add_argument("--patron", default="test_*.py")
    ap.add_argument("--timeout", type=int, default=TIMEOUT_POR_OMISION, help="por ARCHIVO, no por partición")
    ap.add_argument("--reiniciar", action="store_true", help="ignorar el progreso de esta salida y empezar de cero")
    ap.add_argument("--fragmento", help="i/N: ejecutar sólo la partición i de N del reparto por tiempo (para CI)")
    ap.add_argument("--fragmentos-esperados", type=int,
                    help="al consolidar: cuántos fragmentos debe haber. Si falta uno, la certificación es roja")
    ap.add_argument("--pytest-extra", default="",
                    help="argumentos extra para cada pytest, p. ej. '-p test_core_certification_preview'. "
                         "Forman parte de la configuración: una salida con otros extras no se reanuda")
    ap.add_argument("--guardar-tiempos", action="store_true",
                    help="además de la salida, actualizar la base de tiempos del repositorio (lo ensucia)")
    a = ap.parse_args(argv)
    if a.nivel == "consolidar":
        informe = consolidar(a.archivos, a.fragmentos_esperados)
        print(json.dumps(informe, indent=1, ensure_ascii=False))
        if a.salida:
            a.salida.mkdir(parents=True, exist_ok=True)
            (a.salida / "consolidado.json").write_text(json.dumps(informe, indent=1, ensure_ascii=False), encoding="utf-8")
        return 0 if informe.get("ok") else 1
    repo = a.repo.resolve()
    salida = (a.salida or (repo.parent / f"verificacion-{a.nivel}-{time.strftime('%Y%m%d-%H%M%S')}")).resolve()
    archivos = a.archivos or None
    if a.nivel == "nivel1" and not archivos:
        print("nivel1 necesita los archivos de prueba de lo que tocaste")
        return 1
    if a.nivel == "nivel2" and not archivos:
        archivos = sorted({p.name for patron in NIVEL2_FIJO for p in repo.glob(patron)})
    if a.nivel == "censos":
        # Los censos se corren como un nivel 1 sobre la lista derivada: el nivel sólo elige QUÉ, no cómo.
        archivos = archivos or archivos_de_censo(repo)
        if not archivos:
            print("ningún archivo de prueba recorre el árbol: no hay censos que correr")
            return 1
        # TD-463: medido, no supuesto. Los censos recorren el árbol entero por prueba, así que son de los archivos
        # más lentos del repositorio: con el tiempo de espera por omisión, TRES de los 36 murieron a los 1 800 s
        # exactos y la corrida quedó sin 127 de sus 1 075 pruebas. Solos y con 5 400 s tardaron 2 941, 1 998 y 1 592
        # segundos y dieron 0 fallas. Un tiempo de espera que mata al censo más caro no protege de nada: sólo deja la
        # corrida incompleta con aspecto de verde. Si quien llama pide un valor, manda el suyo.
        if a.timeout == ap.get_default("timeout"):
            a.timeout = TIMEOUT_DE_CENSO
            print(f"censos: tiempo de espera por archivo subido a {TIMEOUT_DE_CENSO} s "
                  f"(por omisión son {ap.get_default('timeout')}, y tres censos no caben en ellos)")
    # `TD-486`: el mismo defecto que TD-463 encontró en los censos lo tiene cualquier nivel, porque el piso es común.
    # El 2026-12-23 un nivel 1 mató a `test_spanish_sentinel.py` en los 1 800 s exactos y dejó la corrida con 125 de
    # sus 173 pruebas: solo y sin competencia, ese archivo tarda 1 987 s. En vez de subir otra constante a mano, el
    # techo se deriva de los tiempos medidos. Quien pide un valor manda el suyo, igual que en los censos.
    if a.timeout == ap.get_default("timeout"):
        holgado = techo_de_espera()
        if holgado > a.timeout:
            print(f"{a.nivel}: tiempo de espera por archivo subido a {holgado} s "
                  f"(por omisión son {a.timeout}, y el archivo más lento medido no cabe en ellos con margen)")
            a.timeout = holgado
    fragmento = None
    if a.fragmento:
        indice, cuantos = (int(x) for x in a.fragmento.split("/"))
        if not 0 <= indice < cuantos:
            print(f"--fragmento {a.fragmento}: el índice va de 0 a {cuantos - 1}")
            return 1
        fragmento = (indice, cuantos)
    informe = correr(repo, salida, patron=a.patron, particiones=a.particiones, timeout=a.timeout,
                     nivel="nivel1" if a.nivel == "censos" else a.nivel,
                     archivos=archivos, reiniciar=a.reiniciar, fragmento=fragmento,
                     guardar_tiempos=a.guardar_tiempos, extra=tuple(a.pytest_extra.split()))
    print(json.dumps({k: v for k, v in informe.items() if k != "por_archivo"}, indent=1, ensure_ascii=False))
    print(f"\nsalida: {salida}")
    return 0 if informe.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
