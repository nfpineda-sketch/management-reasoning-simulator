# Potasio y calcio: las dos formulaciones, resueltas por fundamento

**Fecha:** 2026-12-29 · **Rama:** `clinical-encounter-v0.13` · **Mandato:** punto 4 del 2026-12-29
**Estado:** veredicto de mecanismo. **Ninguna magnitud elegida**, ningún testigo seleccionado,
`conduction_block_rule` sigue `UNSET`. Nada validado clínica ni educativamente.

---

## 1. Qué pedía el punto 4

> «**4. Potasio y calcio.** Continúa resolviendo las dos formulaciones candidatas mediante fundamento fisiológico,
> dimensional y bibliográfico. Conserva explícitamente la incertidumbre cuando un caso no declara potasio. **No
> adoptes magnitudes arbitrarias.**»

**Resolver no es elegir una pendiente.** Es contestar cuál de las dos describe el mecanismo, con los tres
fundamentos por separado, y dejar nombrado lo que sigue sin resolverse.

## 2. Las dos formulaciones

| | la rampa | la membrana |
|---|---|---|
| módulo | `phase6_mechanisms.bradycardia.potassium_signals` | `phase6_mechanisms.membrane_excitability` |
| cadena | concentración → deterioro, directo | concentración → reposo (mV) → distancia reposo↔umbral (mV) → excitabilidad |
| cantidades | mmol/L, fracción | mmol/L, **mV**, **mV**, **mV**, fracción |
| sabe del calcio | **no** (medido sobre su fuente) | **sí** |

Coinciden en el umbral (las dos valen cero hasta 5,5 mmol/L) y discrepan por encima, sobre todo en el extremo alto.

## 3. Veredicto: **la membrana**, por mecanismo

### Fundamento fisiológico → la membrana

La literatura describe el mecanismo como el efecto de la hiperkalemia **sobre el potencial de reposo Y el potencial
umbral** de las células excitables ([PMC6340902](https://pmc.ncbi.nlm.nih.gov/articles/PMC6340902)). Son exactamente
las dos cantidades que la membrana tiene y la rampa no: medido, la membrana nombra 2 de 2 y la rampa 0 de 2.

### Fundamento dimensional → la membrana

El calcio **no cambia el potasio sérico**; actúa sobre la membrana y «debería normalizar el ECG»
([Merck](https://www.merckmanuals.com/professional/nephrology/electrolyte-disorders/hyperkalemia)). Una formulación
cuyas únicas cantidades son mmol/L y una fracción **no tiene dónde ponerlo**: representar el calcio en la rampa
exigiría una constante nueva, inventada — justo lo que el mandato prohíbe. Medido: la membrana tiene un sitio en mV
para el calcio; la rampa, ninguno.

Y la consecuencia clínica del argumento está medida: con el potasio **igual de alto** y el reposo **idéntico**, dar
calcio recupera la distancia al umbral. El potasio mueve el reposo; el calcio mueve el umbral; son dos cantidades
con dos dueños distintos, y la propia lectura de la capa lo dice en sus campos (`resting_moved_by: potassium`,
`threshold_moved_by: calcium`).

### Fundamento bibliográfico → **ninguna gana limpio**

- **Contra la rampa:** la correlación entre potasio sérico y severidad de los cambios del ECG es **débil**, depende
  de la velocidad de instalación y **no sigue un patrón escalonado dependiente de dosis**
  ([AMBOSS](https://amboss.com/us/knowledge/hyperkalemia)). Una rampa determinista de concentración afirma una
  relación más fuerte que la que la literatura respalda.
- **A favor de la rampa, con un matiz que la descalifica igual:** el extremo alto (bloqueo completo desde 8,0) sí
  tiene respaldo, pero el bloqueo completo que la literatura describe es de la conducción **ventricular** y
  **preterminal**, con asistolia o fibrilación ventricular como desenlace
  ([GPnotebook](https://gpnotebook.com/pages/cardiovascular-medicine/ecg-changes-in-hyperkalemia)) — no un bloqueo
  AV progresivo, que es lo que la rampa representa. *(Esta distinción es inferencia de esta capa, no una cita.)*
- **El umbral compartido de 5,5 sí está respaldado:** «los cambios del ECG son visibles con frecuencia con potasio
  sérico > 5,5 mEq/L». El 6,5 de las guías es el umbral de **tratamiento emergente**, que es otra pregunta.

## 4. Hallazgo material: el testigo central del calcio excede la literatura

La fuente reporta que el beneficio del calcio **dura 20 a 30 minutos**. Los tres testigos de la capa:

| testigo | minutos | ¿dentro de 20–30? |
|---|---:|---|
| `LOW` | 20 | **sí** |
| `CENTER_REFERENCE` | 35 | **no** |
| `HIGH` | 60 | **no** |

**Sólo `LOW` cae dentro.** No se cambió ninguno de los tres: elegir es decisión clínica, y el mandato prohíbe
adoptar magnitudes arbitrarias. Se mide y se nombra.

## 5. La incertidumbre del potasio, conservada

Tres estados y no dos: `K_UNKNOWN`, `K_DECLARED`, `K_CANDIDATE`. **Un dato desconocido no es un dato normal, y un
estado candidato no es un dato.** Medido: los tres son distintos entre sí, y el análisis **no lee el potasio de
ningún caso del banco** (comprobado sobre su propia fuente: no importa `clinical_cases` ni nombra
`potassium_mmol_l`). La incertidumbre se conserva como estado, no se rellena.

## 6. Lo que sigue sin resolverse — decisión clínica

1. **La pendiente del desplazamiento del reposo:** `LOW` 2,0 · `CENTER` 3,0 · `HIGH` 4,5 mV por mmol/L. Ninguno
   elegido.
2. **El desplazamiento del umbral por calcio:** 4,0 · 7,0 · 10,0 mV. Ninguno elegido.
3. **La duración del efecto del calcio:** `CENTER` y `HIGH` fuera de lo reportado (§4).
4. **Qué le pasa a la conducción por encima de 8,0 mmol/L**, donde las dos formulaciones se separan del todo.
5. **Qué adaptador declara la regla:** `conduction_block_rule` sigue `UNSET`, y la bradicardia **no corre** por el
   núcleo común (su adaptador no tiene `anchors`), así que nada de esto se ejercita en un encuentro.

**Recomendación fundamentada:** adoptar la membrana como la formulación del mecanismo y retirar la rampa cuando
alguna de las magnitudes de §6.1 se resuelva; mientras tanto conviven, y el veredicto de mecanismo **no** enciende
ninguna. Para la duración del calcio, `LOW` (20 min) es el único testigo con respaldo bibliográfico.

## 7. Verificación

| verificación | resultado |
|---|---|
| `test_potassium_calcium_resolution.py` | **19 aprobadas**, 0 fallas (`python3.11`) |
| `resolution_problems()` | `[]` |
| el repositorio sigue sin elegir (`chosen is None`) | comprobado |
| el calcio sólo tiene sitio en la membrana | medido sobre las cantidades de cada una |
| la rampa no menciona el calcio; la membrana sí | medido sobre la fuente de cada una |
| potasio ↔ reposo y calcio ↔ umbral, por separado | medido |
| los tres testigos de cada magnitud, intactos | comprobado |
| `CoreProfile().conduction_block_rule` | `None` |
| cada cita tiene fuente `https://` y su clase declarada | comprobado |

## 8. Lo que esto **no** hace

- no elige ninguna magnitud, ningún testigo ni ninguna pendiente;
- no escribe ningún parámetro y no toca `clinical_core/`;
- no declara `conduction_block_rule` ni enciende nada;
- no valida nada clínica ni educativamente: resolver cuál formulación describe el mecanismo no es validarla;
- no toca el lector, `clinical_cases.py`, `validation/`, los baselines, las concesiones, las instantáneas ni ningún
  registro sellado; no amplía ninguna autoridad; no toca `demo-estable`; el piloto sigue **pospuesto**.
