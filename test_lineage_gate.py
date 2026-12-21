"""PHASE2_AMENDMENT_5 · el portón del linaje, en UN solo sitio y evaluado EN LA CORRIDA.

POR QUÉ EXISTE ESTE ARCHIVO, medido el 2026-12-21. Veinticuatro archivos de la Fase 3 declaraban el portón así:

    pytestmark = pytest.mark.skipif(not _lineage.core_lineage_ok(), reason="… corre con la vista previa …")

El MOTIVO era correcto -saltar por el estado real del linaje y no por una variable de entorno, que es la trampa que
pagó el ciclo de consolidación-, pero el MECANISMO no: una marca de salto se evalúa al IMPORTAR el módulo de prueba, y
la vista previa de certificación es una fixture de sesión que instala su parche DESPUÉS. Resultado: esas pruebas se
saltaban **también con la vista previa puesta**, es decir justo en la corrida que existe para ejercitarlas, con una
razón que decía literalmente «corre con la vista previa». Medido sobre el mismo candidato y la misma línea de órdenes:
antes 15 pasaban y **279 se saltaban**; con el portón evaluado en la corrida, **294 pasan y 0 se saltan**.

POR QUÉ NO ESTÁ EN `conftest.py`. Se intentó y se revirtió, porque rompe una garantía real: `conftest.py` lo carga
toda prueba del repositorio y el aislamiento de la Fase 3 (R13, H20) sólo admite que lean la capa sombra los dos
puntos de cableado y el CÓDIGO DE PRUEBAS. Una guarda del repositorio lo comprueba por nombre de archivo. Por eso el
portón vive aquí, en un archivo que empieza por ``test_`` a propósito -igual que el plugin de la vista previa-, y cada
archivo que lo necesita lo importa:

    from test_lineage_gate import lineage_gate  # noqa: F401

Qué garantiza: sin un núcleo que la compuerta acepte, la prueba se salta -lo mismo que antes- y la razón nombra el
veredicto concreto; con la vista previa de certificación, CORRE.
"""
from __future__ import annotations

import pytest

import runtime_shadow_evidence as _lineage


@pytest.fixture(autouse=True)
def lineage_gate():
    """Salta si la compuerta de linaje rechaza el núcleo activo. Se evalúa al correr, no al recolectar."""
    if not _lineage.core_lineage_ok():
        verdict = _lineage.core_lineage_verdict()
        pytest.skip(f"the lineage gate refuses the active core ({verdict['active_core']}: {verdict['status']}, "
                    f"failed {verdict['failed']}), which is the declared state of an amendment under certification "
                    "and not a defect: run the certification preview plugin with the version it names")
    yield

@pytest.fixture(autouse=True, scope="module")
def lineage_gate_module():
    """El mismo portón, de alcance de MÓDULO, para una página cuyas fixtures lo son.

    Una fixture de módulo corre ANTES que una autouse de función, así que en una página con una fixture de módulo
    que toca la autoridad —y que por eso revienta con el núcleo CANDIDATE— el portón de función llega tarde y el
    fallo aparece en la preparación. Medido el 2026-12-21 en `test_phase3_site_isolation.py`, cuya fixture `bound`
    es de módulo: el portón de función saltaba tres pruebas y las otras dos erraban igual.
    """
    if not _lineage.core_lineage_ok():
        verdict = _lineage.core_lineage_verdict()
        pytest.skip(f"the lineage gate refuses the active core ({verdict['active_core']}: {verdict['status']}, "
                    f"failed {verdict['failed']}), which is the declared state of an amendment under certification "
                    "and not a defect: run the certification preview plugin with the version it names")
    yield
