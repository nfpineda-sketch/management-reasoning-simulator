# Fase 4 · `MECH-D1` elegida, la consciencia multifactorial medida, la reserva como estado previo y el costo de distribución con su referencia (2026-12-22)

**Estado: candidatos experimentales y provisionales. Nada validado clínicamente, nada aprobado, nada encendido,
ninguna autoridad ampliada, ninguna concesión ni instantánea tocada, ningún registro sellado modificado.**
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y la Enmienda 5 sigue `CANDIDATE`. Rama `phase-4-physiology`, desde
`75c6d06`.

Arneses nuevos, los tres `test_*` y los tres **sólo lectura**: `test_physiology_mechanism_choices_analysis.py` (las
elecciones y sus mediciones), `test_physiology_candidate_trajectories_analysis.py` (los pacientes) y
`test_physiology_mechanism_choices.py` (**50** pruebas; verdes con la vista previa de certificación, **50 saltadas**
sin ella, por el portón de linaje). `clinical_core/` **no se tocó**: todo vive fuera, por los adaptadores certificados.

Encargo (2026-12-22), en lo que manda de verdad: *«elegir mecanismos y magnitudes provisionales para candidatos
experimentales»* siempre que *«exista fundamento fisiológico explícito; se documente su carácter provisional; se
comparen alternativas relevantes; se evalúe su sensibilidad; se mantengan los controles negativos y las invariantes;
no se duplique una misma carga o coordenada fisiológica»*; y *«no detengas el desarrollo esperando que elija entre
alternativas matemáticas»*, porque lo que se quiere revisar son **trayectorias clínicas comparativas**. Esas
trayectorias van aparte, en `docs/PHASE4_PHYSIOLOGY_CANDIDATE_TRAJECTORIES.md`.

---

## 0 · La respuesta, en cinco frases

**`MECH-D1` se elige, y se elige `K1`: la rampa difusiva lee la extracción que el paciente REALIZA, topada por su
reserva.** La razón no es una trayectoria, es fisiología: una extracción que el paciente no puede realizar no retira
oxígeno de la sangre capilar y por tanto no puede bajar la PO2 de salida; y la demanda que esa extracción no cubre ya
tiene dueño en el núcleo, `effective_oxygen_deficit`. La lectura de hoy —la requerida entera— baja el capilar por una
extracción que no ocurre **y** deja el mismo faltante contado dos veces.

**Y la partición que lo sostiene no se afirma: se mide.** En **610 de 610** minutos, «la extracción requerida pasa de
la reserva» y «el déficit efectivo es positivo» son el **mismo** suceso, con **0** desacuerdos. `min(requerida,
reserva)` y `max(0, requerida − reserva)` suman la requerida: dos mitades, **un** lector cada una. La lectura de hoy
es estrictamente mayor que la elegida en **120** minutos, todos en las dos hemorragias, que es exactamente la familia
con autoridad viva de desarrollo.

**La consciencia multifactorial existe en el núcleo y no está parametrizada, y eso es lo que había que medir.** El
núcleo declara **seis** señales agudas de estrés cerebral y las compone por `max`, nunca por suma; con el perfil
comprometido **ninguna** está mapeada, de modo que el estrés agudo vale 0 en los 610 minutos. Este ciclo mapea **una**,
y sólo aquella cuyo mapeo no exige elegir ninguna magnitud. Con ella, los factores **disocian**: en **5** corridas el
nivel de consciencia que el propio núcleo deriva es positivo con la señal en cero, y en **2** la señal es positiva con
el nivel en cero.

**La regla de composición de la carga cerebral sigue sin elegir, y ahora por una razón medida.** Compuesta por
`WORST_OF_BOTH` con la rampa tal como está publicada, la extremidad difusiva satura en cuanto el paciente usa **toda**
su reserva: el ACS de tronco y la embolia de 61 años saldrían en la categoría más profunda desde el minuto 1, mientras
el propio núcleo los lee en 0 y en 1. La **dirección** la decide la fisiología; la **magnitud** de la rampa en el tramo
de extracción máxima necesita un ancla clínica, y aquí no se inventa.

**`W4` avanza eligiendo su referencia y disolviendo su base.** El cortocircuito es la **interacción** tono × llenado
que `Y1` midió como la única que reordena; «lleno» es el **arribo del propio caso**, que conserva la convención de
normalización del núcleo; y la base deja de ser 0,25 porque esa misma convención la fija en **0**. De los **dos**
parámetros nuevos que `Y1` dijo que promover exigiría, queda **uno**. El orden que `Y1` publicó **sobrevive**: 21,19 ·
19,37 · 18,64 (vacío → lleno), en los dos casos y en los seis testigos.

---

## 1 · `MECH-D1`, elegida

`CHOSEN_RAMP_EXTRACTION_OWNER = K1_THE_RAMP_READS_THE_EXTRACTION_CAPPED_BY_THE_RESERVE`, estado
`PROVISIONAL_EXPERIMENTAL_CANDIDATE_WITHOUT_AUTHORITY_AND_NOT_CLINICALLY_VALIDATED`.

### 1.1 El fundamento fisiológico, escrito

1. **Qué lee la rampa.** La PO2 al final del capilar, que baja con la extracción que el tejido **realiza** a lo largo
   de ese capilar.
2. **Por qué no la requerida.** Una extracción que excede la reserva **no ocurre**, y lo que no ocurre no retira
   oxígeno de la sangre capilar: no puede bajar la PO2 de salida. La demanda que queda sin cubrir no vacía el capilar;
   se queda sin cubrir.
3. **Dónde vive ya esa demanda sin cubrir.** En `clinical_core.derived.effective_oxygen_deficit`,
   `max(0, demanda − reserva × entrega)`, de donde cuelgan la deuda, el lactato y la señal aguda de déficit.
4. **Por qué la extracción realizada sí cuenta.** Un tejido que extrae por encima de lo normal baja su PO2 de extremo
   capilar y con ella el gradiente difusivo hacia el centro del tejido. Es la base de la disfunción cerebral isquémica
   **con saturación arterial normal**, que es la pregunta que `MECH-D1` planteaba: un cerebro hipoperfundido por
   pérdida de tono o de llenado **sí** tiene consecuencia cerebral antes de que caiga la saturación.

### 1.2 Las alternativas descartadas, con su razón medida

| lectura | qué afirma | por qué se descarta | medición |
|---|---|---|---|
| **`K3`** | sólo la saturación arterial mueve la rampa | afirma que un cerebro hipoperfundido no tiene consecuencia cerebral hasta que le caiga la saturación. El síncope por hipotensión y la encefalopatía del shock ocurren con saturación normal | se cita: `K3` no se mueve con **nada** en los 610 minutos, ni con el tono, ni con la precarga, ni con la demanda |
| **la de hoy** (la requerida entera) | la rampa lee la extracción requerida, se pueda realizar o no | baja la PO2 capilar por una extracción que el paciente no realiza, **y** el faltante del que viene ya lo lleva el déficit efectivo: doble cuenta | **120** minutos en que es estrictamente mayor que la elegida, los **60** de cada hemorragia, con el déficit efectivo positivo en esos mismos minutos |
| **lectura B de `K1`** | `1 + max(0, requerida − reserva)` | la **misma** doble cuenta leída al revés: lee exactamente el faltante que el déficit efectivo lleva | se cita del ciclo anterior: donde la reserva vale 1,0 coincide número a número con la lectura publicada |

### 1.3 La sensibilidad: el veredicto no depende del testigo

La pregunta de sensibilidad que importa no es cuánto vale la brecha, sino si la **elección** cambiaría con otro
testigo. Se recorren los **nueve** cruces de los dos ejes de la rampa —la diferencia arterio-venosa basal (20 / 25 /
30 puntos) y la PO2 capilar crítica (15 / 20 / 25 mmHg)— y se mide **qué corridas separan `K1` de `K3`**:

| cruce (AV basal × PO2 crítica) | brecha máxima en ACS | en la embolia de 61 a. | en la de 33 a. |
|---|---|---|---|
| 20 × 15 | 0,608979 | 0,645165 | 0,055313 |
| 20 × 20 | 0,766734 | 0,854450 | 0,071953 |
| 20 × 25 | 1,000000 | 1,000000 | 0,102915 |
| 25 × 15 | 0,770493 | 0,857370 | 0,070380 |
| **25 × 20** (el publicado) | **1,000000** | **1,000000** | **0,095998** |
| 25 × 25 | 1,000000 | 1,000000 | 0,150940 |
| 30 × 15 | 1,000000 | 1,000000 | 0,088623 |
| 30 × 20 | 1,000000 | 1,000000 | 0,128131 |
| 30 × 25 | 1,000000 | 1,000000 | 0,231198 |

**Un solo veredicto en los nueve cruces**: las mismas **3** corridas separan las dos lecturas y las mismas **7**
coinciden, siempre. Lo que cambia es el tamaño. `THE_VERDICT_IS_THE_SAME_IN_EVERY_WITNESS_CROSS`, y
`CHOSEN_WITNESS is None`: no se elige ninguno. El control interno de la sonda es que en el cruce central reproduce
**exactamente** la función publicada, minuto a minuto.

### 1.4 Los controles

| control | qué prueba | resultado |
|---|---|---|
| **discriminación** · la glucosa, que ninguna lectura lee | que la sonda no dispara con cualquier perturbación | **0** minutos en las tres lecturas |
| **positivo** · la demanda, numerador de la coordenada | que la sonda **puede** disparar, sin lo cual el 0 de `K3` no significaría nada | mueve la elegida en **366** minutos y la de hoy en **488**; la descartada, en **0** |

### 1.5 Que no duplica ninguna carga: la partición, medida

| | minutos |
|---|---|
| minutos medidos | **610** |
| `requerida > reserva` | **242** |
| `déficit efectivo > 0` | **242** |
| las dos a la vez | **242** |
| **desacuerdos** | **0** |
| la lectura de hoy es mayor que la elegida | **120** (`gi_bleed_57m` y `gi_bleed_72f`, 60 cada una) |
| la elegida es mayor que la de hoy | **0** |

`THE_EXTRACTION_SHORTFALL_IS_PARTITIONED_AT_THE_RESERVE_AND_EACH_HALF_HAS_ONE_READER`. La elección sólo puede
**quitar** respecto de la lectura de hoy, nunca añadir, y lo que quita es exactamente lo que el déficit efectivo ya
lleva.

**Y no cambia nada ejecutable**, comprobado por búsqueda y no afirmado: **0** módulos de `clinical_core/` nombran la
función de la rampa, que está definida en código de pruebas.

---

## 2 · La interacción entre patologías: la saturación y la extracción no se suman

La rampa se lee en cuatro puntos del mismo minuto: el basal, **sólo** la saturación del minuto (con extracción basal),
**sólo** la extracción del minuto (con la saturación del ancla), y las dos juntas.

La fila de cada corrida es su **peor minuto por la lectura conjunta**, elegido por la propia medición y no a mano; en
las dos que saturan, ese minuto es el **primero**, lo que ya dice algo (§3.2).

| corrida | minuto | basal | sólo saturación | sólo extracción | juntas |
|---|---|---|---|---|---|
| `pulmonary_edema_58m` | 60 | 0,000000 | **0,061813** | 0,000000 | 0,061813 |
| `pulmonary_embolism_33f` | 60 | 0,000000 | **0,139601** | **0,104611** | **0,235599** |
| `pulmonary_embolism_61m` | **0** | 0,000000 | 0,000000 | **1,000000** | 1,000000 |
| `acs_70f_left_main` | **0** | 0,000000 | 0,000000 | **1,000000** | 1,000000 |
| las otras seis | 0 | 0,000000 | 0,000000 | 0,000000 | 0,000000 |

*(En la embolia de 61 años la saturación sí aporta más tarde —0,144195 al minuto 60—, pero no cambia la lectura
conjunta porque la extracción ya la tiene en su techo desde el minuto 0.)*

**Supra-aditivos: 0 minutos de 610. Sub-aditivos: 120.** En la paciente de 33 años, 0,139601 + 0,104611 = 0,244212 y
juntas pesan **0,235599**: la rampa las compone en **un solo eje** —la PO2 de extremo capilar— y por eso componerlas
por una **suma** contaría de más. Es la segunda mitad de la prohibición de duplicar, medida en vez de razonada.

Y es la razón de que **el edema no discrimine y la embolia sí**: en el edema el descenso es de saturación y la rampa
ya la lee por su propio eje; en la embolia hay las dos cosas. Las **dos** corridas con las dos extremidades positivas
son las dos embolias.

---

## 3 · La reserva de extracción como estado previo al encuentro

### 3.1 La elección sólo habla de un paciente que **tiene** reserva

Se recorre la reserva sobre copias **locales de prueba** del perfil de la familia con autoridad viva de desarrollo —la
única de las seis cuyo valor es el neutro de 1,0, del que el propio núcleo dice que es «el modelo previo a P2I-2P
conservado como omisión neutra, **no un valor fisiológico**»—:

| caso | reserva | minutos en que la elección cuesta algo | elegida máx | descartada máx | requerida máx |
|---|---|---|---|---|---|
| `gi_bleed_57m` | **1,0** (hoy) | **0 / 61** | 0,000000 | 0,000000 | 1,216754 |
| | 1,5 | **60 / 61** | 0,184703 | 0,000000 | 1,216754 |
| | 2,5 (la de las otras cinco) | 60 / 61 | 0,184703 | 0,000000 | 1,216754 |
| `gi_bleed_72f` | **1,0** (hoy) | **0 / 61** | 0,000000 | 0,000000 | 1,216754 |
| | 1,5 | 60 / 61 | 0,185663 | 0,000000 | 1,216754 |
| | 2,5 | 60 / 61 | 0,185663 | 0,000000 | 1,216754 |

**La extracción requerida no cambia**: toda la diferencia viene de la reserva, que es una propiedad del paciente
**antes** del encuentro. `THE_CHOICE_ONLY_SPEAKS_ABOUT_A_PATIENT_WHO_HAS_EXTRACTION_RESERVE`. Y 1,5 y 2,5 dan lo mismo
porque el techo no muerde por encima de la requerida: lo que importa es **tener** reserva, no cuánta.

Es el hueco `oxygen_extraction_reserve` que `GI_SPECIFIC_CORE_PROFILE_V1_CANDIDATE` ya declara, con su consecuencia
medida y **sin elegir ningún valor** (`chosen_value is None`). Esto es lo que este ciclo aporta a los perfiles
específicos de familia: no un valor, sino **qué compra** llenar ese hueco.

### 3.2 Dos de las diez corridas **llegan** ya por debajo de su propio basal

La rampa lee 0 en el basal fisiológico del paciente por construcción. Lo que no estaba dicho en ninguna parte es si el
**arribo** de un caso es su basal. Devolviéndole al estado de arribo la saturación de su propia ancla —de modo que lo
único que puede quedar positivo es la capacidad convectiva—:

| corrida | entrega de arribo | deuda de arribo | lectura difusiva en el arribo |
|---|---|---|---|
| `acs_70f_left_main` | **0,34** | **20,0** | **1,000000** |
| `pulmonary_embolism_61m` | **0,34** | **20,0** | **1,000000** |
| las otras ocho | 1,00 | 0,0 | 0,000000 |

`SOME_RUNS_ARRIVE_ALREADY_PAST_THEIR_OWN_PHYSIOLOGICAL_BASELINE`. No es una violación de nada: es estado previo, y es
la propiedad que `D0` nombró desde el otro lado. Y explica el hallazgo de la §4: el techo de la rampa en esas dos
corridas **viene de su arribo declarado**, no de lo que pasa en el encuentro.

---

## 4 · La consciencia multifactorial, medida

### 4.1 Seis señales declaradas, cero mapeadas

El núcleo declara **seis** señales agudas de estrés cerebral —hipoperfusión cerebral, déficit de oxígeno, hipoxemia,
acidemia, hipercapnia e hipoglucemia— y las compone por `max`, **nunca** por suma, con la razón escrita en su propio
código: «los insultos correlacionados de un shock no son lesiones aditivas independientes». Medido sobre las diez
corridas:

| señal | mapeada | no disponible | sin mapeo | minutos positiva |
|---|---|---|---|---|
| `oxygen_deficit` | **610** | 0 | 0 | **242** |
| `acidemia` | 0 | **610** | 0 | 0 |
| `hypercapnia` | 0 | **610** | 0 | 0 |
| `cerebral_hypoperfusion` | 0 | 0 | **610** | 0 |
| `hypoxaemia` | 0 | 0 | **610** | 0 |
| `hypoglycaemia` | 0 | 0 | **610** | 0 |

Con el perfil **comprometido** las seis están sin mapear y el estrés agudo vale **0,0 en los 610 minutos**: la vía
multifactorial **existe y no está parametrizada**.

### 4.2 La única señal que se mapea, y por qué no es una calibración

`MULTIFACTOR_CONSCIOUSNESS_IDENTITY_MAPPING_CANDIDATE_V1` mapea **una** señal: el déficit de oxígeno, con cota normal
0 y severa 1. **No es una magnitud elegida: es la ausencia de una.** `derived.acute_deficit_signal` ya es una fracción
en [0, 1] —el déficit efectivo sobre la demanda—, así que la identidad es el **único** mapeo que la conserva, y una
prueba comprueba que el estrés resultante es exactamente esa señal.

Las otras cinco **no** se mapean, y cada una dice por qué: dos son **no disponibles** sin el cierre respiratorio (el pH
y la PaCO2 no vienen en estas trayectorias) y tres exigen un **ancla clínica** que no se deriva de nada que el núcleo
ya calcule (a qué PAM empieza el deterioro —cuya región de testigos existe y no tiene ninguno elegido—, a qué
saturación, y el corte bajo de la hipoglucemia leve, que es una decisión ya abierta en otro ciclo).

**Y se cuenta una sola vez**: los minutos en que esa señal es positiva son los **mismos 242** de la partición de la
§1.5. Una coordenada, un conteo.

### 4.3 Los factores disocian, y por eso la consciencia es multifactorial

| | corridas |
|---|---|
| nivel de consciencia positivo **con** la señal en cero | **5** · `asthma_49m`, `opioid_35m`, `opioid_67f`, `pulmonary_edema_58m`, `pulmonary_embolism_33f` |
| señal positiva **con** el nivel en cero | **2** · `acs_70f_left_main`, `gi_bleed_72f` |

`DIFFERENT_FACTORS_SET_THE_LEVEL_IN_DIFFERENT_RUNS`. No es la lista de seis lo que hace multifactorial a la
consciencia: es que **factores distintos fijan el nivel en familias distintas, y ninguno es el otro**. En el opioide y
el edema lo fija el estado neurológico primario; en el ACS y una de las hemorragias habría una señal que hoy no se lee.

---

## 5 · Por qué la regla de composición **no** se elige

Se componen las dos extremidades de la carga cerebral por las tres reglas publicadas, con la lectura difusiva
**elegida**, y se mira en qué categoría de la escala del núcleo cae cada paciente. **Ningún corte se mueve.**

| corrida | convectiva máx | difusiva máx (elegida) | `WORST_OF_BOTH` | `BOTH_REQUIRED` | `CONVECTIVE_ONLY` | nivel del núcleo |
|---|---|---|---|---|---|---|
| `acs_70f_left_main` | **0,000000** | **1,000000** | **3 · Sin respuesta** | 0 | 0 | **0 · Alerta** |
| `pulmonary_embolism_61m` | **0,000000** | **1,000000** | **3 · Sin respuesta** | 0 | 0 | **1 · Somnoliento** |
| `pulmonary_embolism_33f` | 0,000000 | 0,235599 | 0 | 0 | 0 | 1 |
| `pulmonary_edema_58m` | 0,000000 | 0,061813 | 0 | 0 | 0 | **2** |
| las otras seis | 0,000000 | **0,000000** | 0 | 0 | 0 | 0 a 2 |

**Dos hallazgos, los dos materiales.**

1. **La extremidad convectiva está muda en las diez corridas.** La disponibilidad cerebral nunca baja del límite normal
   de la Enmienda 2 en ningún minuto de ninguna corrida, así que hoy toda la lectura cerebral candidata descansa en la
   extremidad **difusiva**. Es la misma observación que la revisión preliminar de E4 hizo desde otro lado («el canal
   neurológico compartido vale cero en las veinte»).
2. **Con la rampa tal como está publicada, usar TODA la reserva satura la extremidad difusiva.** Un tejido que extrae
   2,5 veces lo normal tiene una PO2 de extremo capilar en el límite crítico, y la rampa lo lee como fallo difusivo
   total. Pero extraer al límite de la reserva es **compensación**, no fallo. Por eso el ACS de tronco y la embolia de
   61 años saldrían «Sin respuesta» desde el minuto 1 mientras el núcleo los lee en 0 y en 1 —y, como dice la §3.2, su
   techo viene de un **arribo declarado** con entrega 0,34 y deuda 20, no de lo que pasa dentro del encuentro—.

`CHOSEN_COMPOSITION_RULE is None`, y el veredicto es
`THE_DIRECTION_IS_DECIDABLE_BY_PHYSIOLOGY_AND_THE_RAMP_MAGNITUDE_IS_NOT`. **Lo que decide la persona docente:** si la
extracción máxima, por sí sola y con la demanda cubierta, es un insulto cerebral; y, si lo es, contra qué PO2 de
extremo capilar se mide su gravedad. Las trayectorias de esos dos pacientes están en el paquete de revisión.

---

## 6 · `W4`: el costo de distribución, con su referencia elegida y su base disuelta

`REGIONAL_DISTRIBUTION_CANDIDATE_V2`, **provisional**, expresado **sin una sola constante nueva**: las dos funciones
publicadas (`test_core_regional_perfusion.fraction` y `test_core_filling_dependent_shunt.shunt_from_tone_and_filling`)
ya admiten la base y la referencia por parámetro, así que ninguna de las dos se tocó.

### 6.1 Las elecciones

| qué | elegido | fundamento | descartado |
|---|---|---|---|
| **regla del cortocircuito** | **interacción** `base + k · déficit · (T−1)` | vasoconstreñir un lecho vacío desvía más flujo fuera del compartimento nutritivo que vasoconstreñir uno lleno: el costo es del **tono sobre el llenado**, no de ninguno por separado | la **constante** (recorte plano, ciega a la familia) y la **suma** (carga igual al que vasoconstriñe y al que no, así que se cancela en la comparación) |
| **referencia de «lleno»** | **el arribo del propio caso** | el resto del núcleo normaliza todo contra el arribo, y **ningún caso declara una euvolemia**. El 0,5 absoluto es exactamente la posición de precarga de llegada de **siete de los nueve** cursos de referencia: no es un punto neutral, es el filo | la **absoluta** (exige declarar la euvolemia como propiedad clínica nueva y rompe la convención) y **no leer el llenado** (que es la constante ya descartada) |
| **base del cortocircuito** | **0,0** | **no es una magnitud: es la misma convención.** La fracción vale exactamente 1 en el arribo y el costo aparece sólo cuando pasa algo. Reemplaza el 0,25 del testigo central de `W4`, que la encuesta de alcance midió como un recorte plano del 25 % que por construcción no distingue una familia de otra | — |
| **pendiente por déficit** | `CENTER_REFERENCE` = **0,45** · **PROVISIONAL** | el **único** parámetro que queda, y no hay dato que lo fije: se toma el centro de la región ya declarada y se mide la sensibilidad en los tres testigos | — |
| **ganancia de redistribución** | `CENTER_REFERENCE` = **0,35** · **PROVISIONAL** | el centro de la región de `W4`, con la sensibilidad medida | — |

**De los dos parámetros nuevos que `Y1` dijo que promover exigiría, queda uno.**

### 6.2 Qué cambia en número, con el control interno primero

Lectura: la de `Y1`, la suma minuto a minuto de la pérdida relativa, para que los números se comparen sin traducir.

| base × referencia | vacío | medio | lleno | ¿ordena? |
|---|---|---|---|---|
| **0,25 × absoluta** (la de `Y1`, **control interno**) | **26,84** | **22,88** | **18,92** | sí |
| 0,00 × absoluta | 24,57 | 21,61 | 18,64 | sí |
| **0,00 × relativa** (**la elegida**) | **21,19** | **19,37** | **18,64** | **sí** |
| 0,25 × relativa | 22,32 | 19,89 | 18,92 | sí |

La primera fila reproduce **exactamente** los números ya publicados: sin eso, nada de lo demás significaría nada.
`THE_ORDER_Y1_PUBLISHED_SURVIVES_THE_CONVENTION_PRESERVING_CHOICE`: la elección conserva el **orden** —que es lo que el
mecanismo afirma— y comprime el **tamaño** (**2,55** puntos entre el vacío y el lleno, en vez de **7,92**). Y la lectura
**absoluta** sigue sin ordenar, igual que en `Y1`: hacen falta las dos piezas.

### 6.3 Sensibilidad y controles

| eje | vacío · medio · lleno | ¿ordena? |
|---|---|---|
| pendiente `LOW` (0,20) | 19,30 · 18,49 · 18,16 | sí |
| pendiente `CENTER` (0,45) | 21,19 · 19,37 · 18,64 | sí |
| pendiente `HIGH` (0,70) | 23,08 · 20,24 · 19,11 | sí |
| ganancia 0,15 | 17,42 · 15,52 · 14,77 | sí |
| ganancia 0,35 | 21,19 · 19,37 · 18,64 | sí |
| ganancia 0,60 | 25,53 · 23,79 · 23,09 | sí |
| **segundo caso** (`gi_bleed_72f`, elegida) | **19,77 · 18,83 · 18,35** | **sí** |

**El orden sobrevive a los seis testigos y al segundo caso.** `CHOSEN_WITNESS is None`.

Dos controles:

* **el que debe no disparar**: con el tono en el del arribo y el lecho en su llenado de arribo la fracción vale
  **exactamente 1,0** — no hay costo de distribución **antes de que pase nada**;
* **el control del filo**: en la posición alta del gradiente, cuya llegada **es** 0,5, la lectura relativa y la
  absoluta dan el **mismo** número (18,64). Si difirieran, la diferencia entre las dos no vendría de la referencia.

### 6.4 La segunda entrada del cortocircuito: declarada y **sin valor**

La función publicada de `W4` ya dice que la vasodilatación empeora la distribución «por la otra entrada», y el núcleo
ya tiene **una** coordenada para eso, `AuxiliaryState.vasodilatory_burden`, con su propia ancla de arribo. Medido:
vale **0,0 en las diez corridas** y su lector está **UNSET en los seis perfiles**.

Por eso **no se le elige ninguna magnitud**: sería fisiología que ninguna familia migrada ejercita.
`THE_COORDINATE_EXISTS_AND_NO_MIGRATED_FAMILY_EXERCISES_IT`, y la recomendación de la encuesta de alcance se sostiene
desde este lado: **la familia distributiva viene antes que su magnitud**. Esto también es, dicho con precisión, por qué
la segunda entrada **no duplica** la vía del tono: es **una** coordenada con **dos** consecuencias en unidades
distintas (el objetivo de tono, que entra en la presión, y la fracción nutritiva, que reparte el flujo), y las dos
nunca se suman.

---

## 7 · Las invariantes de coherencia

**Once invariantes, 0 violaciones.** Van separadas por clase, porque una de mecanismo común tiene que valer en toda
familia que corra el núcleo y una de enfermedad habla de una sola y **no** se cuenta como fallo donde no tiene nada que
leer —que es el defecto que un ciclo anterior ya encontró en los once invariantes de la etapa 3B—.

### 7.1 De mecanismo común (9)

| | qué relación afirma |
|---|---|
| **I1** | la rampa anclada al basal del propio paciente lee 0 en ese basal, sea cual sea |
| **I2** | tapar en la reserva sólo puede quitar, nunca añadir |
| **I3** | `requerida > reserva` y `déficit efectivo > 0` son el mismo suceso en todos los minutos |
| **I4** | la saturación y la extracción se componen en un solo eje y **nunca** son supra-aditivas |
| **I5** | una cantidad que ninguna lectura lee no mueve ninguna lectura |
| **I6** | el veredicto de la elección no depende del testigo |
| **I7** | el núcleo compone el cerebro por un **máximo** y nunca por una suma |
| **I8** | no hay costo de distribución antes de que pase nada |
| **I11** | una coordenada declarada y sin ejercitar no recibe una magnitud |

### 7.2 De la enfermedad (2)

| | qué afirma | dónde no tiene nada que leer |
|---|---|---|
| **I9** | en la familia con autoridad viva, cuya reserva es el neutro de 1,0, la elegida y la descartada coinciden | las otras **8** corridas |
| **I10** | el costo de distribución ordena por llenado sólo donde algo vasoconstriñe | las otras **8** corridas |

### 7.3 Y que ninguna impone una presentación clínica, **comprobado**

El criterio es operativo: una invariante que exigiera que un paciente muestre cierto valor fallaría al mover el arribo
del caso. Se mueven dos anclas **observables** de copias locales de prueba —la saturación del arribo, −6 puntos, y la
frecuencia cardíaca, +20— y se vuelven a correr las tres invariantes relacionales que se pueden evaluar sobre esa
copia:

* **12 arribos medidos**, y las tres invariantes **se sostienen en los doce**;
* **8 arribos rechazados** por el propio núcleo, siempre con el mismo motivo —«an intrinsic sinus rate needs a sinus
  arrival at the observed HR»—, registrado como **rechazo** y nunca como «sin efecto»;
* y la lectura de al lado, la que distingue el arribo del basal, vuelve a señalar las **mismas dos** corridas.

`NO_INVARIANT_NAMES_A_FIELD_VALUE_A_PATIENT_MUST_SHOW`.

---

## 8 · Verificación

| corrida | resultado |
|---|---|
| `test_physiology_mechanism_choices.py` con `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5` y `-p test_core_certification_preview` | **50 pasan** |
| la misma **sin** la vista previa | **50 se saltan**, que es lo correcto: el portón de linaje las retiene mientras la enmienda esté abierta |
| nivel 1 del ejecutor sobre los tres módulos nuevos | en el informe del encargo |
| `run_regressions.py` | en el informe del encargo |

Dos comprobaciones que son parte del resultado y no de la higiene: tras correr el ciclo entero —que hace copias
locales de la reserva y de los testigos— los **seis** perfiles publicados siguen **idénticos campo a campo**, y la
trayectoria observable de las **diez** corridas sigue igual bit a bit.

---

## 9 · Lo que **no** se hizo

Sin fisiología nueva **dentro del núcleo**, sin aplicar ningún candidato, sin encender nada, sin editar
`clinical_core/`, el lector, `family_parser.py`, `active_order_context.py`, los baselines, `validation/` ni ningún
registro sellado de `docs/revision/`; sin tocar ninguna concesión ni instantánea; sin ampliar ninguna autoridad
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`); sin abrir la Enmienda 6 ni modificar la 5, que sigue `CANDIDATE`;
sin elegir ningún testigo ni la regla de composición; sin revisión docente, sin validación clínica, sin IA, sin
persistir nada, sin llegar a ninguna pantalla, sin cambiar la puntuación, sin iniciar el piloto y sin despliegue a
residentes.

**Lo que este ciclo no tocó de lo que el encargo nombra**, dicho sin disimulo: `K2` (mover la reserva de extracción
cambia fisiología **ejecutable** y no cabe en el carril de «candidato fuera del núcleo»); los **otros once** huecos del
perfil específico de GI, incluido el triple ácido-base que sigue **no autorizado**; la severidad de llegada como
declaración de caso (`D0`), de la que aquí sólo se mide la **consecuencia**; y la promoción de cualquiera de estos
candidatos, que sería una enmienda del núcleo con su reversión, su digesto y su certificación.

**Deuda nueva:** `TD-340` a `TD-345`. **Filas propuestas para el Decision File:** `FD-MECH2-01` a `FD-MECH2-10`.
