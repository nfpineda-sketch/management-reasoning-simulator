"""P14-08: la SONDA que mide si la adaptación declarada del precedente arregla un control negativo, sin editarlo.

POR QUÉ EXISTE. La certificación de la Enmienda 8 se corre con la vista previa
(``test_core_certification_preview``), y bajo ella trece controles negativos fallan **a propósito**: afirman que el
linaje real rechaza al núcleo activo, y la vista previa hace que lo acepte. De ahí la lectura, natural y falsa, de que
«una corrida con vista previa nunca puede dar 0». El propio repositorio tiene el mecanismo que lo desmiente: una prueba
marcada ``real_core_lineage`` ve SIEMPRE el estado real, y eso es exactamente lo que las Enmiendas 3, 4 y 5 llamaron
«adaptaciones declaradas de esas pruebas, no una compuerta aflojada».

Medir si la marca arregla cada uno de los trece exigiría editarlos, que es lo que este encargo tiene prohibido. Esta
sonda lo mide SIN tocarlos: en la recolección le pone la marca a los identificadores que la variable nombra, y nada
más. Ninguna prueba cambia en el árbol; lo que cambia es una corrida que pide la sonda.

LO QUE NO ES. No es una reparación, no afloja ninguna guarda y no entra en ninguna corrida que no la pida:

  * hay que pedirla DOS veces y de forma explícita, como la vista previa: cargando el plugin en la línea de comandos
    y nombrando los identificadores en ``MRS_EIGHTH_MARKER_PROBE``;
  * FALLA CERRADO: sin la vista previa activa no marca nada, porque fuera de ella la marca no tendría sentido y la
    sonda no debe poder usarse para tapar un rojo cualquiera;
  * ``conftest.py`` no la carga y ningún módulo del runtime la lee;
  * dice en la cabecera y en el resumen qué marcó, de modo que una corrida con la sonda nunca sea silenciosa.

Tras la promoción de la octava la marca deja de tener efecto por sí sola --el estado real pasa a ser ``CERTIFIED``--,
y lo que los trece afirman habrá que volver a escribirlo: esta sonda mide el camino, no lo recorre.
"""
from __future__ import annotations

import os

import pytest

#: La variable que nombra los identificadores a marcar, separados por comas. Sin ella la sonda no marca nada.
PROBE_FLAG = "MRS_EIGHTH_MARKER_PROBE"
#: La vista previa tiene que estar activa: fuera de ella la marca no mide nada y la sonda se niega.
PREVIEW_FLAG = "MRS_CORE_CERTIFICATION_PREVIEW"


def wanted() -> tuple:
    """Los identificadores que la variable nombra, como ``("archivo.py::prueba", ...)``. Vacío si no se pidió."""
    raw = os.environ.get(PROBE_FLAG, "")
    return tuple(sorted({piece.strip() for piece in raw.split(",") if piece.strip()}))


def active() -> bool:
    return bool(wanted()) and bool(os.environ.get(PREVIEW_FLAG, "").strip())


def _banner() -> str:
    if not wanted():
        return f"eighth marker probe: plugin loaded, INACTIVE ({PROBE_FLAG} names nothing)"
    if not active():
        return (f"eighth marker probe: REFUSED -- {PROBE_FLAG} names {len(wanted())} node id(s) but "
                f"{PREVIEW_FLAG} is not set; outside the preview the marker measures nothing")
    return (f"eighth marker probe: ACTIVE -- `real_core_lineage` is applied to {len(wanted())} node id(s) at "
            "collection; this run MEASURES whether the precedent's declared adaptation would make them green, "
            "and it is NOT evidence of anything else")


def pytest_report_header(config):
    return _banner()


def pytest_terminal_summary(terminalreporter):
    terminalreporter.write_line(_banner())


def pytest_collection_modifyitems(config, items):
    """Le pone la marca a los identificadores pedidos. No quita ninguna marca y no toca ninguna otra prueba."""
    if not active():
        return
    asked = set(wanted())
    for item in items:
        if item.nodeid in asked:
            item.add_marker(pytest.mark.real_core_lineage)
