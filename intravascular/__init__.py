"""Capa de desarrollo del BALANCE INTRAVASCULAR EFECTIVO (mandato del 2026-12-29, puntos 4 y 5).

Apagada por omisión, de sólo lectura y sin ninguna autoridad. **No importa nada del repositorio**: ni
`clinical_core`, ni la capa de la Fase 3, ni la aplicación. Lo único que importa es `os` (para leer el
interruptor), `math`, `dataclasses` y `typing`. Por eso no es un cruce nuevo hacia el núcleo y no pertenece a la
capa declarada (`runtime_shadow.LAYER_SOURCES`).

Es un **paquete y no un módulo de la raíz** por lo mismo que `perfusion_view/` y `physiology_view/`: un registro
sellado fija el número de módulos de la raíz sin prefijo `test_`.

  * `quantities` — las ocho cantidades del punto 4, declaradas y leídas de lo que el núcleo ya calcula.
  * `balance`    — lo administrado contra lo retenido, el punto de equilibrio como relación y el deterioro por ramas.
  * `gate`       — la compuerta de escritura, que falla cerrado y cuyos motivos muerden uno a uno.
  * `divergence` — la revisión versionada de la garantía de divergencia, conservando la histórica.

Y la Fase 10, que lleva las tres decisiones a donde el mandato del 2026-12-29 las mandó:

  * `kinetics`   — `C-D12`: la cinética de distribución, retención y eliminación, con candidatos y bandas.
  * `scenarios`  — `C-D13`: los tres ejes, el desenlace que emerge de la serie y la escala que un reloj no arregla.
  * `deliberate` — `C-D14`: las entradas preparadas de `V_ml_eq` y `spo2`, y las dos mordidas que protegen la clase.
"""
from __future__ import annotations

from . import balance, deliberate, divergence, gate, kinetics, quantities, scenarios      # noqa: F401

LAYER_VERSION = quantities.LAYER_VERSION
__all__ = ["balance", "deliberate", "divergence", "gate", "kinetics", "quantities", "scenarios",
           "LAYER_VERSION"]
