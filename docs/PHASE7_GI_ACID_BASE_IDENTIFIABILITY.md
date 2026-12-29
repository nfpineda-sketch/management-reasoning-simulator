# Por qué la hemorragia digestiva no respira: no es que nadie eligiera, es que nada lo identifica

*2026-12-29. Punto 9 del mandato nocturno aplicado a la decisión que el punto 5 destapó (`TD-613`, `FD-CONC-07`):
identificar la pregunta exacta, investigar su fundamento, medir las alternativas y formular una recomendación,
**sin elegir nada**.*

## 1. Corrección de `FD-CONC-07`

Ese hallazgo decía que a GI le faltan «tres magnitudes del perfil de la familia que nadie ha elegido». Es verdad
pero **incompleto**, y la parte que falta cambia la decisión: **el núcleo ya analizó este problema para estos dos
casos exactos** (`clinical_core/acid_base.py`; `CASES == ('gi_bleed_57m', 'gi_bleed_72f')`,
`AUTHORED_RR == {26,0; 24,0}`). Su veredicto es que las cantidades **no son identificables** desde lo que el caso
declara. **Nadie las eligió porque no hay con qué.**

## 2. Dos cosas que el análisis ya tenía y no hay que volver a descubrir

**(a) No son tres números independientes.** La parametrización es `(gain, B, tau)` con

```
deficit_to_acid_gain = B / tau
```

donde `B` es la **carga en estado estacionario por unidad de déficit sostenido**. Elegir los tres por separado
sería elegir mal: dos están **acoplados por construcción**.

**(b) Los candidatos tienen fundamento declarado, no son un rango cómodo:**

| cantidad | candidatos | de dónde salen |
|---|---|---|
| `B` | 13,4 · 19,4 · 28,0 | del ancla de llegada `B = A₀ / d₀` de cada caso: mínimo, media geométrica y máximo de los cuatro |
| `tau` | 60 · 120 · 240 min | no más rápido que 60 (nada se normaliza al instante: el orden de las constantes de la deuda y el lactato); hasta 240 (la regeneración de bicarbonato es más lenta que el aclaramiento de lactato) |
| `gain` | 1 · √2 · 2 · 2√2 · 4 | rejilla geométrica construida para abarcar las ganancias que reproducirían las **frecuencias respiratorias escritas** de los dos casos (26 y 24) |

## 3. El veredicto, medido

De las siete cantidades del análisis, **seis son `NON_IDENTIFIABLE` y sólo una está `WELL_CONSTRAINED`**:

| cantidad | clase | por qué |
|---|---|---|
| `acid_burden` | **`WELL_CONSTRAINED`** | en la llegada es **exacta** desde el HCO₃ escrito |
| `deficit_to_acid_gain` | `NON_IDENTIFIABLE` | **no authored observation after arrival** |
| `acid_clearance_tau` | `NON_IDENTIFIABLE` | **no authored observation after arrival** |
| `acid_to_drive_gain` | `NON_IDENTIFIABLE` | las cinco candidatas son compatibles con las FR escritas |
| `intrinsic_rr_57m` · `intrinsic_rr_72f` | `NON_IDENTIFIABLE` | las tres candidatas (12 · 16 · 20) son compatibles |
| `w_efficiency` | `NON_IDENTIFIABLE` | fijada en la referencia estructural 1, y ninguna observación escrita la lee |

La regla del análisis está **congelada** y dice qué cuenta como constricción: *«Arrival compatibility (±3,
provisional) is the only authored respiratory constraint besides the arrival gas»*.

## 4. La recomendación: la decisión no es elegir tres números

> **O el caso declara una observación posterior a la llegada** —un gas de control, un bicarbonato de seguimiento—
> **que identifique `(B, tau)`, o se acepta una región con su sensibilidad declarada.** Elegir tres números sin
> ninguna de las dos cosas sería inventar magnitudes.

Por qué esta es la recomendación y no otra:

- **La carga de llegada ya es exacta.** El problema no está en dónde empieza el paciente, sino en **cómo
  evoluciona**, y eso lo gobiernan `(B, tau)`, que nada observa.
- **Copiar del opioide no sirve como elección**, y esta jornada lo midió: deriva (PaCO₂ 33,00 → 36,35), pero son
  ganancias de otra fisiología de llegada. La sonda enseña qué saldría, **no qué debe salir**.
- **Una observación posterior es barata y decide**: basta con que el caso declare un gas o un bicarbonato a los
  30 o 60 minutos para que `(B, tau)` dejen de ser libres. Es una decisión de **diseño del caso**, no de
  parametrización.
- **La alternativa honesta**, si no se quiere tocar el caso, es declarar la **región** de nueve pares `(B, tau)` y
  publicar la sensibilidad de la trayectoria dentro de ella, como ya se hizo con la región conjunta de presión.

## 5. Lo que esta línea NO hizo

- No eligió ninguna magnitud, no declaró nada en ningún perfil y **no encendió la fisiología ácido-base de GI**:
  las tres siguen en `None`, comprobado por prueba.
- No tocó `clinical_core/`, el lector, `clinical_cases.py`, los baselines ni ningún registro sellado.
- No amplió ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
- **Ninguna persona docente ha revisado esto.** No está validado clínica ni educativamente.
