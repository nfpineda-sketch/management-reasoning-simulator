# Fisiología real contra información disponible: las cinco clases

**Decisión que lo autoriza:** punto 1 del mandato del 2026-12-29 — «Resuelve TD-590 y TD-591 mediante un principio
arquitectónico generalizable a todas las familias clínicas».

**Estado:** resuelto y medido sobre los 31 casos de las 12 familias. `TD-590` y `TD-591` **cerrados**.

## 1. El hallazgo: el banco ya lo codificaba

Las rutas que el núcleo publica en `TRUTH_PATHS` caen en **dos grupos que no son intercambiables**, y nadie los
había nombrado:

| grupo | ejemplo | qué es |
|---|---|---|
| `observable.*` | presión, frecuencias, SpO₂, relleno, estado mental, **glucemia capilar** | lo que el residente ve **sin pedir nada** |
| `investigations.*.result.*` | hemoglobina, **potasio**, lactato, gases | lo que el paciente tiene y el residente obtiene **si lo pide** |

La distinción es clínicamente exacta: una glucemia capilar se mide a la cabecera; un potasio exige un laboratorio.

## 2. `TD-590` resuelto: no eran dos verdades, era una fuente mirando el sitio equivocado

`potassium_state` leía `engine.bradycardia.potassium` —los **parámetros del motor**— y por eso llamaba
`UNKNOWN_NOT_A_NORMAL_VALUE` a tres casos que **sí** traen el valor en `investigations.basic_labs.result` —los
**datos del paciente**—, que es lo que `arrival.truth` ya leía.

| caso | potasio | clase | ¿lo ve el residente? | ¿lo usa el núcleo? |
|---|---:|---|---|---|
| `bradycardia_ccb_68m` | 4,4 | disponible si se pide | no | **sí** |
| `bradycardia_bb_54f` | 4,2 | disponible si se pide | no | **sí** |
| `bradycardia_avb3_78f` | 4,8 | disponible si se pide | no | **sí** |
| `bradycardia_hyperk_63m` | 7,6 | disponible si se pide | no | **sí** |

Hay ahora **una sola** resolución, `knowledge_state.resolve`, con la ruta del dato como procedencia. La prueba que
fijaba la contradicción protege ahora lo contrario: que los dos sitios **coincidan**.

## 3. Las cinco distinciones, en cuatro clases, y la diferencia dicha

El mandato enumera cinco; el modelo tiene cuatro constantes, porque **el estado fisiológico real es transversal**:
es lo que las dos primeras clases afirman y lo que las dos últimas no pueden afirmar. Inventar una quinta constante
para cuadrar el conteo habría creado una categoría sin contenido propio.

| distinción del mandato | dónde vive |
|---|---|
| estado fisiológico real del paciente simulado | **transversal** a las dos primeras clases |
| información conocida por el residente | `PHYSIOLOGICAL_AND_KNOWN_TO_THE_RESIDENT` |
| información disponible mediante exámenes solicitados | `PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED` |
| variables que el modelo desconoce por falta de declaración | `UNDECLARED_BY_THE_CASE…` |
| variables que no pueden determinarse de forma defendible | `NOT_DEFENSIBLY_DETERMINABLE` |

**La quinta no es la cuarta.** La cuarta se arregla declarando la variable; la quinta **no**, porque ahí no falta el
caso sino una manera fundada de fijarla. Hoy son dos: la constante de recuperación de la consciencia (`TD-592`) y la
deuda de oxígeno de llegada (`TD-586`).

## 4. `TD-591` cerrado: variantes de prueba derivadas, sin tocar el banco

Ningún caso del banco deja el potasio sin declarar, así que el estado `UNDECLARED` no se podía comprobar sobre
material real. Las variantes **se derivan en memoria** de un caso del banco y se marcan con `_probe`:

- `WITHHOLD_THE_VARIABLE` — se la quita a un caso que sí la tiene: la manipulación mínima, reversible por
  construcción. Da `UNDECLARED`, y **no** un valor neutro.
- `WRITE_THE_VARIABLE_OUTSIDE_ITS_PUBLISHED_PATH` — **el control negativo**: escribir el potasio en `observable`
  **no** se lo enseña al residente, porque la ruta la publica el núcleo. **La clase es del sistema, no del caso.**

El banco queda intacto, comprobado leyéndolo después de cada sonda.

## 5. La asimetría que importa

`what_the_resident_knows(case) ⊆ what_the_core_may_use(case)`, con desigualdad estricta en casos reales. El núcleo
puede usar más de lo que el residente sabe, **nunca menos**. Si fuera igualdad, el núcleo no podría usar un
laboratorio sin enseñárselo; al revés, el residente vería algo que el núcleo no tiene.

## 6. Lo que esta capa NO hace

- no inventa ningún valor, ni normal ni patológico, para lo que el caso calla;
- no completa, hereda ni infiere lo que una ruta no dice;
- **no revela nada**: decir que un valor es usable por el núcleo no lo muestra en pantalla;
- no escribe en ningún canal, no edita `clinical_core/` y no decide qué ve la pantalla;
- no modifica el banco histórico.
