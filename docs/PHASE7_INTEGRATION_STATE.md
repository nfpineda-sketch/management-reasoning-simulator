# Estado de la integración, en las ocho categorías del mandato

**Decisión que lo autoriza:** punto 8 del mandato del 2026-12-29. Cada cifra sale de un arnés que ya mide esa cosa
y no se recalcula, de modo que dos informes no puedan dar dos números distintos de lo mismo.

## Las dos cifras que el mandato contrasta

| | |
|---|---:|
| cobertura de **ejecución** | **80,6 %** (25 de 31) |
| sustitución **efectiva** | **6,5 %** (2 de 31) |
| la brecha | **23 casos** |

## 1 · Casos ejecutables sobre el núcleo — **25 de 31**
Corren un curso completo por un adaptador registrado.

## 2 · Dominios efectivamente transferidos — **3**
`sbp`, `dbp` y `map`, sólo en `development`, por `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V11`. Son 3 de las 54
celdas familia × observable.

## 3 · Casos con autoridad parcial — **2**
`gi_bleed_57m` y `gi_bleed_72f`. **Parcial** porque de sus nueve observables la aplicación lee **tres** del núcleo
y **seis** del motor heredado.

## 4 · Casos sostenidos íntegramente por el núcleo — **0**
Ninguno, ni siquiera los dos de GI. **La sustitución completa de una familia no ha ocurrido en ningún caso.**

## 5 · Mecanismos experimentales retirados — **0**
Retirar exige que la aplicación lea el observable del núcleo **en todas** las familias que lo producen, y eso no ha
pasado con ninguno. El procedimiento **existe en forma** y **no está probado**: no se declara verificable.

## 6 · Dependencias restantes del motor heredado
- **31 de 31** casos siguen dependiendo del heredado para algo;
- **51 de las 54** celdas las sigue produciendo él;
- `family_engine.py` sigue siendo la **única** autoridad en tiempo de ejecución;
- `COMMON_CORE_RUNTIME_AUTHORITY = False`.

## 7 · Cobertura curricular y oportunidades educativas

| familia | competencias ejercitables |
|---|---:|
| `gi_bleed` | 7 / 11 |
| `pulmonary_embolism` | 4 / 11 |
| `acs` | 3 / 11 |
| `pulmonary_edema` | 1 / 11 |
| `asthma` | **0 / 11** |
| `opioid` | **0 / 11** |

Ninguna familia permite las once. **Y la cifra lleva su corrección de alcance:** cinco de las ocho formas de
razonamiento no necesitan un observable en movimiento y **tres lo contradicen**, así que estos números valen sólo
para las formas que sí dependen de uno. La **declaración estructurada de oportunidades no existe todavía**
(`TD-602`).

## 8 · Certificaciones
- linaje activo: **`PHASE2_AMENDMENT_7`**, estado **`CANDIDATE`**;
- **pendiente:** su certificación técnica, que es la condición `phase2_digest` de la compuerta y **bloquea las 20
  celdas de la brecha**;
- las dos líneas de verificación están separadas y medidas: una certificación formal no se cancela por un commit de
  desarrollo.

## La siguiente transferencia, medida y no prometida
`pulse_rate_bpm`: **2 casos listos** (los dos de GI, salto de llegada 0,00), **6 bloqueados** por un salto de hasta
52 /min, y **3 de las 6 comprobaciones** del punto 3 cumplidas.
