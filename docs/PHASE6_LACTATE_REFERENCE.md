# ¿Cuál es la referencia fisiológica del lactato?

Mandato del 2026-12-27, punto 1, y continuidad del 2026-12-28, punto 7:

> «Utiliza los hallazgos de `TD-548` para construir una integración candidata de la concentración completa y su
> evolución temporal desde el núcleo común. Explora los estados de llegada medidos sin declarar una magnitud
> definitiva. **La fórmula heredada no debe constituir la referencia fisiológica.**»

## La fórmula heredada, verbatim

`family_engine.py` la tiene en dos sitios, y es la misma:

```python
lactate = float(f.get("lactate", 1.5)) + (circulation - 1) * 2        # línea 928
value = round(max(.8, f["lactate"] + (f["circulation"] - 1) * 2), 1)  # línea 2815, lo que el residente ve
```

Es **una recta sobre un índice adimensional**. No hay producción, no hay aclaramiento, no hay deuda y no hay
tiempo. El lactato de un paciente cuyo índice vale lo mismo es el mismo, haya llegado así hace un minuto o hace una
hora. **No se cambió**: es lo que el residente ve, y cambiarlo es decisión docente.

## La diferencia, medida y no declarada

| | fórmula heredada | integración del núcleo |
|---|---|---|
| de qué depende | del índice del minuto | de la deuda acumulada, estado auxiliar |
| memoria | **ninguna** | sí: dos historias con el mismo índice dan valores distintos |
| reversibilidad | sigue al índice | la deuda sube y baja, y la concentración la sigue |
| valores distintos en un encuentro de 240 min | uno por índice | **más de tres** sobre la misma enfermedad |

Medido: para un índice dado, la heredada da **un** valor; el núcleo, a lo largo del mismo encuentro y con la misma
enfermedad, da una serie. Eso es lo que distingue una recta de una integración, y es la razón por la que la
heredada no puede ser la referencia.

## Los tres estados de llegada, con la concentración completa y su evolución

Integrado por el núcleo certificado, 240 minutos, sin tratamiento:

### `gi_bleed_57m` · lactato del anclaje 4,40 · exceso declarado 0,00

| testigo | basal | exceso de llegada | llegada | min 60 | min 240 | máx |
|---|---|---|---|---|---|---|
| `CONVENTION` | 1,00 | 3,40 | 4,40 | **2,29** | 2,80 | 4,40 |
| `GI_REGION_LOW` | 2,80 | 1,60 | 4,40 | 3,43 | 4,56 | 4,56 |
| `GI_REGION_HIGH` | 4,00 | 0,40 | 4,40 | 4,19 | 5,74 | 5,74 |
| apagado (hoy) | — | 0,00 | 4,40 | 4,45 | 6,14 | 6,14 |

### `gi_bleed_72f` · lactato del anclaje 3,40 · exceso declarado 0,00

| testigo | basal | exceso de llegada | llegada | min 60 | min 240 | máx |
|---|---|---|---|---|---|---|
| `CONVENTION` | 1,00 | 2,40 | 3,40 | **1,92** | 2,78 | 3,40 |
| `GI_REGION_LOW` | 2,80 | 0,60 | 3,40 | 3,06 | 4,55 | 4,55 |
| `GI_REGION_HIGH` | 4,00 | **0,00** | 3,40 | 3,45 | 5,14 | 5,14 |
| apagado (hoy) | — | 0,00 | 3,40 | 3,45 | 5,14 | 5,14 |

## Hallazgo material: la convención produce una trayectoria al revés

Con `CONVENTION` (basal 1,00), el exceso de llegada de estos casos sale enorme —3,40 y 2,40 mmol/L— y el núcleo lo
trata como **exceso reversible**: su aclaramiento le gana a la producción, y la concentración **cae** aunque el
paciente siga sangrando sin tratamiento. A los 60 minutos, 4,40 → **2,29** y 3,40 → **1,92**.

Eso no es un detalle de calibración: es un testigo que produce una trayectoria clínicamente al revés, y es la
medición que dice cuál **no** puede elegirse. Las dos de la región que `TD-548` midió no invierten la trayectoria.
La elección sigue siendo docente; esta medición la informa y no la toma.

## Un testigo que coincide exactamente con hoy, dicho en vez de confundido

`GI_REGION_HIGH` deja a `gi_bleed_72f` **idéntico** a lo de hoy, porque su lactato (3,40) no llega a esa basal
(4,00) y el exceso se topa en cero. No es que el candidato no haga nada: es que para ese par no hay nada que
corregir. Para el varón de 57 el mismo testigo **sí** corrige. Medirlo es lo que impide confundir las dos cosas.

## La tensión de `TD-554`, que sigue abierta

Los dos casos de GI declaran `arrival_lactate_excess = 0,00` y su lactato está **por encima** de la basal de la
convención. Es una inconsistencia entre lo que el caso dice de su llegada y lo que la basal común implica, y el
candidato la corrige **apagado**: `resolve(..., enabled=False)` devuelve los mismos anclajes, sin copia.

## Lo que esto no hace

No cambia la fórmula heredada, no enciende el candidato, no elige testigo, no toca `clinical_core/` ni el lector,
no alcanza ninguna pantalla y no amplía ninguna autoridad. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

## Decisión docente que esto deja lista

**Cuál es la basal común del lactato.** Las tres están medidas sobre los dos casos, con su concentración completa
y su evolución a 240 minutos. La convención queda descartada por medición —invierte la trayectoria—, y la región de
`TD-548` queda acotada entre 2,80 y 4,00 sin punto elegido.

Arnés: `test_lactate_reference_comparison.py` (28 pruebas).
