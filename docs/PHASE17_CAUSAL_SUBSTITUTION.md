# Las seis pruebas causales, con una sola definición

**Rama:** `phase-13-integration`. **Tramo de deuda:** `(3400, 3449)`.
**Qué lo abre:** el **punto 31** del mandato de continuidad nocturna.

El punto 31 fija seis pruebas que convierten un dominio en una **sustitución**, y añade: «No cuentes como
sustitución una mera etiqueta de procedencia, una coincidencia numérica o una sobrescritura.»

Tres líneas de esta jornada informaron **4 de 6**, **3 de 6** y **2 de 6** para tres dominios, **cada una con su
propio criterio**: no existía en el árbol ninguna enumeración de las seis, así que las tres cifras no eran
comparables. `test_causal_substitution_analysis.py` es esa enumeración, y `test_causal_substitution.py` la fija
con 11 pruebas.

## Los cuatro dominios, con la misma definición

| dominio | qué es | pasa | ¿el heredado dejó de gobernarlo? | ¿sustitución? |
|---|---|---|---|---|
| `gi_pressure` | la presión de la hemorragia digestiva (`sbp`, `dbp`, `map`) | **6 / 6** | sí | **sí** |
| `gi_laboratory` | la hemoglobina de GI por la ruta del núcleo (`hemoglobin_g_dl`) | **2 / 6** | **no** | no |
| `gi_intravascular_volume` | la cuenta de volumen intravascular y hemoglobina de GI | **4 / 6** | **no** | no |
| `gi_acid_base` | la vía ácido-base y la gasometría de GI | **3 / 6** | **no** | no |

## El hallazgo de unificar: **9 celdas en rojo, 2 problemas**

A los **3** dominios que no son sustitución les faltan siempre **las mismas
dos** pruebas: «que sus lectores usan ese valor» y «que el heredado dejó de gobernarlo». No es una impresión: se
deriva de los veredictos.

Eso cambia qué hay que hacer. Si el cuello de botella estuviera repartido, habría que resolver nueve cosas; medido,
son **dos**, y las dos son la misma vista desde dos lados —que el núcleo tenga lectores reales y que el heredado
deje de escribir ese dominio—, que es exactamente lo que una concesión concede.

Lo que **no** significa: que conceder baste. Una concesión resuelve dos de las seis, no las seis. Y conceder no
valida la fisiología ni la aprueba para residentes.

Las celdas en rojo que quedan son propias de su dominio y ninguna bloquea a las otras: el laboratorio debe además
entregar el minuto correcto y fallar en el encuentro; la vía ácido-base, fallar en el encuentro.

## La sexta prueba es ambigua, y ésa es la razón medida de la discrepancia

«Que el sistema falla explícitamente si el núcleo no puede producirlo» admite dos lecturas: que falle la **capa**
experimental, o que falle el **encuentro** que el residente tiene delante. Las dos líneas de GI la contaron distinto
sobre la misma conducta —la de ácido-base la contó NO porque el encuentro sigue; la de volumen la contó SÍ porque
`UnresolvedBoundary` y `CoreInvariantError` existen—.

Se adopta **«que falle el encuentro que el residente tiene delante»**, porque es la única lectura que distingue un dominio transferido de una capa que se
apaga sola. Con ella `gi_acid_base` queda en 3/6, que es lo que su propia línea informó. La celda de
`gi_intravascular_volume` se conserva **como su línea la midió** y la discrepancia queda declarada, no resuelta en
silencio: su cifra puede estar una unidad alta bajo la lectura adoptada.

## Límites

* Es un **registro de veredictos ya medidos**, no una medición nueva. Repetir aquí el centinela —unos 19 minutos—
  no añadiría ninguna certeza.
* **Ninguna persona docente ha revisado nada de esto.**
* Que `gi_pressure` pase las seis no la valida clínicamente, no amplía su autoridad —sigue siendo sólo desarrollo,
  sólo dos casos— y no cambia lo que el residente ve en ninguna otra familia.

