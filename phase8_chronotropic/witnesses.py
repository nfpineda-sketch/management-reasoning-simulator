"""Los tres testigos del análisis de sensibilidad: **leídos**, no elegidos, no calibrados.

DE DÓNDE SALEN. De ``clinical_core.gi_reference.RESTING_HR``, el rango de frecuencia sinusal de reposo que la propia
familia ya declaraba para construir la banda candidata de la intrínseca
(``gi_reference.intrinsic_hr_band``: ``Band(..., low, min(high, hr), min(mid, hr), ...)``, estado ``CANDIDATE``). No
se declara ningún número aquí: una prueba de AST lo comprueba sobre la fuente.

QUÉ SON Y QUÉ NO SON. Son sondas para medir **cuánto importa** lo que el caso no declara. No son valores basales del
paciente, no están elegidos, no están calibrados y ninguno es el recomendado. Las anclas que construyen declaran su
procedencia como ``synthetic_probe``, de modo que la lectura de la arquitectura las devuelve como sonda y **nunca**
como declaración del caso.

LA REGLA DEL TOPE ES DE LA FAMILIA, NO DE AQUÍ. La banda de la familia topa el valor en la observada
(``min(valor, hr)``), porque un basal de reposo por encima de la frecuencia observada no es un basal. Ese tope se
aplica igual aquí, y la lectura dice cuándo mordió: en una llegada bradicárdica muerde siempre, y entonces el testigo
**colapsa sobre la observada**, que es justamente el defecto que el punto 3 nombra, apareciendo por otra puerta.
"""
from __future__ import annotations

import dataclasses

from clinical_core import gi_reference as _gi
from clinical_core.state import CoreInvariantError

#: El rango de reposo, leído de la familia: (bajo, medio, alto). No se copia su valor: se importa.
RESTING_HR = _gi.RESTING_HR
#: Los nombres de los tres testigos, en el orden del rango.
WITNESS_NAMES = ("LOW", "CENTER_REFERENCE", "HIGH")
#: Los tres testigos. `CENTER_REFERENCE` es el punto medio del rango, y ser el del medio no lo elige.
WITNESSES = dict(zip(WITNESS_NAMES, (float(value) for value in RESTING_HR)))
#: **Ninguno elegido.** Elegir es una decisión docente, y este análisis es lo que la informaría.
CHOSEN = None
#: La procedencia con la que se declara el valor en las anclas: la del núcleo para una sonda, nunca la de un caso.
PROBE_SOURCE = "synthetic_probe"


def witness_bpm(name: str) -> float:
    """El valor del testigo, o falla cerrado. Un testigo que esta capa no define no es un testigo."""
    if name not in WITNESSES:
        raise CoreInvariantError(f"{name!r} no es un testigo de esta capa: {WITNESS_NAMES}")
    return WITNESSES[name]


def probe_baseline_bpm(anchors, name: str) -> dict:
    """El valor del testigo tal como la banda de la familia lo admitiría para ESTE paciente, y si el tope mordió."""
    value = witness_bpm(name)
    capped = min(value, float(anchors.hr))
    return {"witness": name, "witness_bpm": value, "probe_bpm": capped, "the_band_cap_bit": capped != value,
            "collapses_onto_the_observed_rate": capped == float(anchors.hr),
            "cap_rule_from": "gi_reference.intrinsic_hr_band: min(valor, hr)"}


def probe_anchors(anchors, name: str):
    """Las anclas con el testigo puesto como **sonda sintética** en el campo del basal.

    No toca ningún otro campo y no cambia el caso: construye una copia para medir. La procedencia que escribe es
    ``synthetic_probe``, que es la que el núcleo reconoce para esto y la que hace que la arquitectura la devuelva
    como sonda.
    """
    probe = probe_baseline_bpm(anchors, name)
    return dataclasses.replace(anchors, intrinsic_sinus_rate=probe["probe_bpm"],
                               declared={**dict(anchors.declared), "intrinsic_sinus_rate": PROBE_SOURCE})
