# El déficit de llegada como mecanismo común, el trauma en cinco cantidades y la obstrucción infectada

Decisiones docentes del 2026-12-28, puntos **4**, **5** y **6**. Las tres comparten una forma: una cosa que el
motor heredado representa con **un número** se separa en las cantidades que la componen, cada candidato queda
nombrado y **ninguno elegido**, nada se enciende por omisión y nada se valida clínicamente.

---

## 6 · El déficit de volumen de llegada, como mecanismo común

> «Activa experimentalmente el lector del déficit de volumen declarado. Debe ser un mecanismo común, no una regla
> específica de trauma. Investiga su aplicación a GI mediante estados de llegada candidatos explícitos,
> conservando los casos originales y sin adoptar magnitudes definitivas todavía.»

### La casilla que nadie leía

`clinical_core/state.py` dice de sí mismo, verbatim, sobre `reference_preload_fraction`:

> *the arrival volume deficit is explicit; no mechanism reads it yet*

La casilla existe desde `P2F-1`. `phase6_mechanisms/arrival_deficit.py` es el lector.

### Por qué lo de `TD-558` no era común

`TD-558` construyó el lector leyendo `engine.trauma.arrival_deficit`, que es una ruta de **una** familia. Eso es
una regla de trauma con nombre de mecanismo. La forma de hoy separa tres cosas:

| | qué es | sabe de familias |
|---|---|---|
| el mecanismo | la inversa exacta de la curva de precarga del propio núcleo | **no** |
| la declaración | una fracción con su fuente, de las tres que el núcleo acepta | no |
| los adaptadores | una función por familia que dice dónde mira su caso | **sí, y sólo ellos** |

Comprobado por prueba: el código de `deficit_ml` y de `reference_preload_fraction` **no contiene** el nombre de
ninguna familia. Añadir una familia es añadir una función, no tocar el mecanismo.

### Lo que declara cada familia hoy

| caso | fracción | fuente | leído de |
|---|---|---|---|
| `trauma_limb_hemorrhage_27m` | 0,14 | `explicit_case` | `engine.trauma.arrival_deficit` |
| `trauma_hemothorax_41m` | 0,16 | `explicit_case` | `engine.trauma.arrival_deficit` |
| `gi_bleed_57m` | 0,18 | `synthetic_probe` | `GI_CANDIDATE_ARRIVAL_STATES` (esta capa) |
| `gi_bleed_72f` | 0,20 | `synthetic_probe` | `GI_CANDIDATE_ARRIVAL_STATES` (esta capa) |

Las dos fuentes son **distintas a propósito**, y la distinción viaja hasta dentro de las anclas: cuando el
mecanismo rellena la casilla, `declared["reference_preload_fraction"]` guarda `explicit_case` o `synthetic_probe`
según de dónde salió. Una sonda de desarrollo no se puede confundir con un caso que lo escribe.

### Los casos originales no se tocaron

La decisión lo pidió con esas palabras. Los dos casos de GI del banco **no declaran nada**: `clinical_cases.py` no
se editó, y una prueba comprueba que ninguna clave de su motor contiene «deficit». Los tres testigos —`LOW`,
`CENTER_REFERENCE`, `HIGH`— son **tres por caso** justamente para que no haya nada que confundir con una elección.

### Lo que falla cerrado

Una fuente que el núcleo no acepta, y una fracción que no es una fracción. Las dos levantan
`DeclarationRefused`, y las dos están probadas con un adaptador sustituido.

---

## 4 · Trauma y hemotórax: cinco cantidades separadas

> «No adoptes el residual torácico de 0,55 como definitivo. Diferencia explícitamente: la pérdida sanguínea · el
> efecto del drenaje · el control de la fuente hemorrágica · la reposición de volumen y contenido de oxígeno · la
> evolución posterior de la perfusión. Compara trayectorias y sensibilidad.»

### Lo que el 0,55 carga a la vez

`trauma_hemorrhage.RESIDUAL_AFTER_CONTROL["thoracic"] = 0.55` mezcla tres afirmaciones clínicas distintas —que un
tubo drena lo acumulado, que un tubo **no** cierra el vaso, y que algunos hemotórax sí se detienen al reexpandir—
y por eso no se puede ni discutir ni calibrar: no hay dónde tocarlo.

### Las cinco, con la medición que las separa

| | qué mide | unidad |
|---|---|---|
| 1 pérdida | lo que el vaso pierde | mL/min |
| 2 drenaje | lo acumulado que sale y el pulmón que se reexpande | mL y fracción |
| 3 control de la fuente | lo que cierra el vaso | fracción de pérdida residual |
| 4 reposición | volumen **y** contenido de oxígeno, que no son lo mismo | mL y mL de O₂ |
| 5 evolución | lo que las cuatro dejan, minuto a minuto | — |

**La medición que prueba que están separadas.** `blood_loss_ml_per_min` **acepta** el argumento `drained` y no lo
usa en la cuenta: que esté y no aparezca es comprobable por prueba, y es más fuerte que decirlo en un comentario.

Trayectorias comparadas (hemotórax, 60 minutos, mismas fuentes):

| camino | perdido | déficit | drenado | pulmón | arresto |
|---|---|---|---|---|---|
| nada | 4200 mL | 4200 mL | 0 | 0,00 | min 36 |
| sólo tubo | **4200 mL** | 4200 mL | 4200 mL | 0,47 | min 36 |
| tubo + sangre | 4200 mL | 3600 mL | 4200 mL | 0,47 | min 45 |
| tubo + sangre + toracotomía | 1872 mL | 1272 mL | 1872 mL | 0,47 | — |

**Sólo tubo pierde exactamente lo mismo que no hacer nada**, y sin embargo drena 4200 mL y reexpande el 47 % del
pulmón. El tubo hace algo, y ese algo no es cerrar el vaso. Eso es lo que el 0,55 no puede decir.

### El 0,55 no se adopta: tres candidatos, tres fronteras

| candidato | residual | déficit a 60 min | arresto | separa las cinco |
|---|---|---|---|---|
| `LEGACY_REFERENCE_NOT_ADOPTED` | 0,55 | 2625 mL | min 57 | **no** |
| `DRAINAGE_DOES_NOT_CLOSE_THE_VESSEL` | 1,00 | 4200 mL | min 36 | sí |
| `REEXPANSION_TAMPONADES_A_PARENCHYMAL_SOURCE` | 0,35 | 1925 mL | — | sí |

Tres minutos distintos de la misma trayectoria. Esa es la comparación que un número solo no deja hacer.

**Las fronteras de arresto son resultados experimentales.** `arrest_boundary` lleva
`EXPERIMENTAL_RESULT_NOT_CLINICALLY_VALIDATED` y `is_clinically_validated: False` **dentro del resultado**, para
que no se pueda citar sin el rótulo. Son una consecuencia aritmética de las cinco cantidades, no un hallazgo.

### Volumen y contenido de oxígeno

El motor heredado tiene `CRYSTALLOID_REPLACEMENT_FRACTION` y nada más: no puede representar la dilución. Aquí
`replacement` devuelve tres cosas, y la medición es que **dos reposiciones del mismo volumen dan contenidos de
oxígeno de signo opuesto** — probado contra los números del propio motor heredado.

---

## 5 · Cólico renal infectado: el control de la fuente tras una obstrucción

> «Separa la logística de la intervención, el efecto antimicrobiano, el control de la fuente y la respuesta
> fisiológica posterior. No fuerces una recuperación inmediata para que ocurra dentro de los 60 minutos del
> encuentro. Si el horizonte temporal resulta insuficiente para observar determinados efectos, estudia cómo
> representar esa evolución de manera coherente.»

### Lo que el motor heredado dice de sí mismo

```python
antibiotic_effect = 0 if elapsed_abx < 60 else .0022 * f["antibiotic_exposure"]
# An antibiotic reaches an obstructed collecting system poorly, and this engine does not decompress anything:
# a referral is recorded, never its result. So treatment slows the course and cannot turn it.
f["circulation"] += .0032 - antibiotic_effect
```

Tres consecuencias, **medidas**: dentro de los 60 minutos del encuentro `elapsed_abx < 60` siempre, así que el
antibiótico **no hace nada**; pasados los 60, su efecto máximo (0,0022) es **menor** que el deterioro (0,0032), así
que frena y no da vuelta; y la interconsulta se **registra** sin que su resultado exista.

### Las cuatro separadas

| | qué es | es fisiología |
|---|---|---|
| 1 logística | aceptar la interconsulta, quirófano, traslado, procedimiento | **no**: es el tiempo del hospital |
| 2 efecto antimicrobiano | el antibiótico, **condicionado al drenaje** | sí |
| 3 control de la fuente | la descompresión: la obstrucción deja de serlo | sí |
| 4 respuesta fisiológica | la recuperación, con su propia constante | sí |

La frase del motor heredado —«llega mal a un sistema obstruido»— pasa de ser una constante a ser una **condición**:
`ABX_EFFECT_OBSTRUCTED = 0.0022` es el número heredado **sin tocar**, y `ABX_EFFECT_DRAINED = 0.0070` es el mismo
antibiótico en un sistema abierto, `PROVISIONAL`. Medido: el obstruido **no** vence al deterioro; el drenado sí.

### La recuperación no se fuerza dentro de la hora

| camino | drenaje | abx útil | da vuelta | 50 % recuperado |
|---|---|---|---|---|
| sólo analgesia | — | — | — | — |
| sólo antibiótico | — | min 75 ⨯ | — | — |
| antibiótico + interconsulta no alcanzada | — | min 75 ⨯ | — | — |
| antibiótico + nefrostomía | min 75 ⨯ | min 75 ⨯ | min 75 ⨯ | min 138 ⨯ |

⨯ = fuera de los 60 minutos del encuentro (`BEYOND_THE_ENCOUNTER_HORIZON`).

**Con la vía de referencia, nada da vuelta dentro de la hora.** Y no es que nada quepa: la vía decide.

| vía logística | descomprime al | dentro del encuentro |
|---|---|---|
| `URGENT_INTERVENTIONAL_RADIOLOGY_IN_HOUSE` | min 55 | **sí** |
| `CENTER_REFERENCE` | min 75 | no |
| `UROLOGY_FROM_HOME_AT_NIGHT` | min 115 | no |

### Cómo se representa el horizonte, en vez de recortarlo

`horizon_report` dice, para cada hito, si se alcanza a ver dentro del encuentro **y cuándo ocurriría si no**. Un
efecto que el encuentro no alcanza queda `BEYOND_THE_ENCOUNTER_HORIZON` **con su minuto**: el encuentro termina, el
curso no. Eso es la representación coherente que la decisión pidió, y no un recorte: la recuperación **ocurre**, y
una prueba comprueba que supera el 50 % fuera del encuentro.

---

## Lo que ninguna de las tres hace

Ninguna edita `clinical_core/`, `family_engine.py`, `trauma_hemorrhage.py` ni el lector de órdenes —comprobado por
una prueba que lee el diff—. Ninguna enciende nada por omisión, alcanza una pantalla, escribe en una instantánea o
una concesión, ni amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. Ninguna magnitud
está elegida y **nada está validado clínicamente**.

## Decisiones docentes que esto deja abiertas

1. **Cuál de los tres residuales torácicos rige.** Los tres están medidos; elegir es clínico.
2. **Si `gi_bleed` debe declarar un déficit de llegada en el caso**, y con qué fracción. Hoy son tres sondas.
3. **Qué vía logística representa al hospital del piloto**, porque de eso depende que el encuentro muestre o no el
   giro del curso.
4. **Si un encuentro de 60 minutos es el horizonte correcto** para una obstrucción infectada, o si esta familia
   necesita decir explícitamente qué parte de su curso queda fuera.

Arnés: `test_phase6_arrival_and_source_control.py` (27 pruebas) y `test_phase6_haemorrhage_obstruction.py` (24).
