"""El lector de fisiología de desarrollo del taller docente de casos (`TD-493`).

POR QUÉ EXISTE. `case_workshop.py` se dibuja en una pantalla que la aplicación importa. Si ese módulo importara
`phase5_families`, la aplicación alcanzaría `clinical_core` por un camino que **no** es uno de sus dos cruces
declarados, y un paquete de **sólo desarrollo** quedaría cableado a producción: exactamente lo que
`test_shadow_core_isolation.py` existe para impedir, y lo que midió en el nivel 2 del candidato consolidado.

QUÉ ES. El objeto que un **arnés de desarrollo** le entrega al taller con `case_workshop.use_physiology(...)`. Vive
dentro del paquete de sólo desarrollo, que sí puede leer el núcleo porque **nada** que no sea una prueba lo importa.

QUÉ NO ES. No es una compuerta ni una autoridad: no decide nada, no concede nada y no cambia lo que ve un residente.
La aplicación corre **sin** él, y el taller declara entonces que la fisiología no es alcanzable desde ahí.
"""
from __future__ import annotations

from . import arrival, draft_course, draft_evolution

__all__ = ["arrival", "draft_course", "draft_evolution", "reader"]


class _Reader:
    """Los módulos que el taller necesita, y nada más.

    `evolution` se añadió el 2026-12-30 con el quinto verbo: correr la enfermedad del borrador y sus alternativas de
    manejo. Como los otros dos, es **sólo** un lector: no decide, no concede y no cambia lo que ve un residente.
    """

    arrival = arrival
    draft_course = draft_course
    evolution = draft_evolution


def reader() -> _Reader:
    """El lector de desarrollo. Sólo un arnés de desarrollo lo pide."""
    return _Reader()
