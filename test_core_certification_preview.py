"""PHASE2_AMENDMENT_1: la vista previa de certificacion, como plugin de pytest EXPLICITO.

Un sucesor del cierre de la Fase 2 es aceptado por el runtime solo cuando su propio registro dice CERTIFIED, y ese
registro se promueve solo DESPUES de una certificacion en verde. Por eso la corrida de certificacion tiene que
ejercitar el runtime tal como quedara una vez promovido, mientras el linaje real, sin promover, lo sigue rechazando.
Las dos cosas son ciertas a la vez asi:

  * la vista previa existe SOLO en este archivo de pruebas. Ningun modulo del runtime lee la bandera, ni conftest.py
    carga este plugin: nada fuera de una corrida de pruebas que lo nombre puede ser "previsualizado" a aceptacion;
  * hay que pedirla dos veces y de forma explicita: cargando el plugin en la linea de comandos y nombrando la version

        MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_1 python3 -m pytest -p test_core_certification_preview ...

  * hace una sola cosa: para la UNICA version que la bandera nombra, un estado CANDIDATE se lee como CERTIFIED. No
    puede inventar una entrada del linaje, ni ligar un registro a un digesto que no declara, ni reparar un cierre
    historico roto: las otras tres condiciones de la compuerta se evaluan igual;
  * una prueba marcada ``real_core_lineage`` ve siempre el estado real: los controles negativos y la prueba de la
    compuerta real nunca se previsualizan.

Tras la promocion el registro mismo dice CERTIFIED y este plugin no cambia nada.

El nombre empieza por ``test_`` a proposito: es codigo de pruebas, y las guardas de aislamiento de la Fase 3 (R13,
H20) solo admiten que lean la capa sombra los dos puntos de cableado y el codigo de pruebas.
"""
import contextlib
import functools
import os

import pytest

CORE_CERTIFICATION_PREVIEW_FLAG = "MRS_CORE_CERTIFICATION_PREVIEW"


def _banner() -> str:
    wanted = os.environ.get(CORE_CERTIFICATION_PREVIEW_FLAG, "").strip()
    if not wanted:
        return f"core certification preview: plugin loaded, INACTIVE ({CORE_CERTIFICATION_PREVIEW_FLAG} is not set)"
    return (f"core certification preview: ACTIVE for {wanted} -- a CANDIDATE status of that version reads as "
            "CERTIFIED in unmarked tests; this run is NOT evidence that the real lineage accepts it")


def pytest_report_header(config):
    """Una corrida previsualizada lo dice: el plugin tambien puede cargarse por PYTEST_ADDOPTS o PYTEST_PLUGINS,
    asi que no basta con mirar la linea de comandos para saber si estuvo activo."""
    return _banner()


def pytest_terminal_summary(terminalreporter):
    """Y lo repite al final, que es lo unico que queda en el log de una corrida con ``-q``."""
    terminalreporter.write_line(_banner())


@pytest.fixture(autouse=True, scope="session")
def _core_certification_preview():
    wanted = os.environ.get(CORE_CERTIFICATION_PREVIEW_FLAG, "").strip()
    if not wanted:
        yield
        return
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    real = ev.successor_status

    def previewed(entry):
        status = real(entry)
        return rs.CERTIFIED if entry.version_id == wanted and status == rs.CANDIDATE else status

    previewed.real = real
    ev.successor_status = previewed
    yield
    ev.successor_status = real


@pytest.fixture(autouse=True)
def _real_core_lineage(request, monkeypatch):
    if request.node.get_closest_marker("real_core_lineage") is not None:
        import runtime_shadow_evidence as ev
        real = getattr(ev.successor_status, "real", None)
        if real is not None:
            monkeypatch.setattr(ev, "successor_status", real)
    yield


# == La adaptacion declarada, y lo que hace falta ADEMAS de la marca ================================================
# P14-09 (`TD-1902`, mandato del 2026-12-31): la marca sola arregla nueve de trece controles negativos. Los cuatro
# que quedan no fallan por el linaje: tres leen un valor que una prueba ANTERIOR del mismo archivo, sin marcar, ya
# calculo bajo la vista previa y dejo en una cache de proceso, y uno construye su arnes antes de que la marca,
# de ambito de funcion, pueda aplicarse. Las dos cosas se arreglan aqui, y ninguna afloja nada:
#
#   * `lineage_sensitive_cache` memoiza IGUAL que `functools.lru_cache`, pero con la lectura del linaje DENTRO de la
#     clave. Una cache cuyo resultado depende de un estado ambiental que puede cambiar dentro del proceso, y cuya
#     clave no incluye ese estado, es una cache incorrecta: esto la corrige, no la quita;
#   * `real_core_lineage_reading()` es la misma adaptacion de la marca para un arnes de ambito de modulo o de sesion,
#     que pytest construye antes que cualquier fixture de funcion. Instala la lectura REAL mientras dura el bloque.
#
# Las dos piden la lectura real, que es la mas ESTRICTA de las dos: bajo ella el nucleo activo sigue sin estar
# certificado, que es lo que los controles negativos afirman.

#: Mantiene vivo cada objeto-lectura mientras alguna entrada de cache lo nombre, para que `id()` no se reuse.
_READINGS_ALIVE: dict = {}


def installed_reading():
    """El objeto que hoy contesta a `runtime_shadow_evidence.successor_status`: el real o el de la vista previa."""
    import runtime_shadow_evidence as ev
    return ev.successor_status


def preview_is_installed() -> bool:
    """Si la lectura instalada es la de la vista previa (la que envuelve a la real), y no la real."""
    return getattr(installed_reading(), "real", None) is not None


def lineage_reading_token() -> int:
    """La identidad de la lectura instalada, para usarla como clave de cache. No lee ningun archivo."""
    reading = installed_reading()
    key = id(reading)
    _READINGS_ALIVE.setdefault(key, reading)
    return key


def lineage_sensitive_cache(maxsize: int = 1):
    """`functools.lru_cache` con la lectura del linaje dentro de la clave.

    Mismo contrato que `lru_cache`: `cache_clear`, `cache_info` y el valor memoizado por argumentos. La diferencia es
    que dos lecturas distintas del linaje --la real y la de la vista previa-- ocupan entradas distintas, de modo que
    una prueba marcada `real_core_lineage` nunca recibe el valor que calculo una prueba sin marcar. El tamano se
    multiplica por cuatro para que las lecturas convivan en vez de desalojarse.
    """
    def decorate(function):
        @functools.lru_cache(maxsize=None if maxsize is None else maxsize * 4)
        def keyed(_reading, *args):
            return function(*args)

        @functools.wraps(function)
        def wrapper(*args):
            return keyed(lineage_reading_token(), *args)

        wrapper.cache_clear = keyed.cache_clear
        wrapper.cache_info = keyed.cache_info
        wrapper.__wrapped__ = function
        wrapper.lineage_sensitive = True
        return wrapper
    return decorate


@contextlib.contextmanager
def real_core_lineage_reading():
    """La misma adaptacion que la marca, para un arnes que pytest construye antes que un fixture de funcion.

    Cede `True` cuando habia una vista previa instalada y se cambio por la real, y `False` cuando ya era la real (sin
    vista previa no hay nada que adaptar). Devuelve siempre la lectura anterior al salir.
    """
    import runtime_shadow_evidence as ev
    previewed = ev.successor_status
    real = getattr(previewed, "real", None)
    if real is None:
        yield False
        return
    ev.successor_status = real
    try:
        yield True
    finally:
        ev.successor_status = previewed
