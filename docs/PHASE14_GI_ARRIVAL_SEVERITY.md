# Fase 14 · `D0`: la severidad fisiológica de llegada de los dos casos de hemorragia digestiva, caracterizada por paciente

**Alcance.** Resuelve `D0` —la severidad fisiológica de llegada no declarada de `gi_bleed_57m` y `gi_bleed_72f`— bajo
el apartado 6 del mandato del 2026-12-31, que la manda resolver «mediante una caracterización individual de los
pacientes» y nombra quince cantidades que hay que separar, y bajo el apartado 12, que fija el orden: **primero la
entrega de llegada, después la reserva de extracción**. `D0` era la causa única y medida de cuatro bloqueos de la línea
anterior.

**El resultado en una frase.** Con la llegada caracterizada por paciente, **una hemorragia digestiva no tratada se
deteriora en los tres horizontes y en los dos pacientes** —el bicarbonato baja, la carga ácida sube y la frecuencia
respiratoria sube a 60, a 120 y a 240 minutos—, que es exactamente lo que no pasaba. Y la caracterización **no inventa
ningún número**: cada valor es un nivel de la banda del propio caso, y la selección es el **superviviente único** de
dos criterios independientes.

**Lo que este ciclo NO hace.** No toca `clinical_core/`, el lector, `family_parser.py`, `active_order_context.py`,
`family_engine.py`, `clinical_cases.py`, `cognitive_generator.py`, `validation/`, los baselines, las concesiones, las
instantáneas, `runtime_authority.py` ni `docs/PHASE14_FOTO_ANTES_GI.json`. No cambia el adaptador registrado de GI, su
perfil, sus escritores, su instantánea ni su versión. No abre ni promueve ninguna enmienda. No afloja ninguna guarda:
las dos que fijan la no-declaración en el adaptador registrado (`test_gi_acid_base_integration::test_b1` y `::test_c2`)
**siguen exactamente como estaban y siguen verdes**. Ni un `skip`, ni un `xfail`, ni una deselección, ni una tolerancia.
No amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no cambia lo que ve ningún residente y
**no es una revisión docente: nadie ha revisado nada de esto**.

**Dónde está la medición.** `test_gi_arrival_severity_resolution_analysis.py` (capa de **sólo lectura**, prefijo
`test_` a propósito para quedar fuera del censo de módulos raíz, que sigue en **370**) y su arnés
`test_gi_arrival_severity_resolution.py`, **43 pruebas**, verdes con la vista previa de certificación y sin ella, sin
ningún `SALTADO`. Huella de la medición: `a6feb744637baaff8e4fb49633785b90224ef8f789751d37e73b9085f2f71fb2`.

---

## 1 · La prohibición central, que no es abstracta: hoy el núcleo convierte la llegada en basal

> «Los valores de llegada descritos por el caso no deben convertirse automáticamente en valores fisiológicos basales.»

No es una advertencia sobre lo que podría pasar. El **propio núcleo declara de sí mismo** que hace esa conversión
cuando el caso no declara nada, y `arrival_is_not_basal()` la mide campo por campo contra
`clinical_core.derived.case_parameter_provenance`. En el adaptador registrado, los **nueve** parámetros de caso están
en `default_unmapped`, y dos de ellos son conversiones de la llegada en fisiología basal, con las palabras del núcleo:

| parámetro | valor que toma | la nota que el núcleo escribe de sí mismo |
|---|---|---|
| `intrinsic_sinus_rate` | **124,0** (57m) · **112,0** (72f) | «not declared: the arrival HR is read as intrinsic; any drive the arrival physiology calls for adds to it» |
| `arrival_lactate_excess` | **0,0** | «not declared: the arrival lactate is the clearance baseline, so lactate does not fall below arrival» |
| `arrival_delivery_ratio` | **1,0** | «not declared: arrival delivery read as adequate» |
| `arrival_oxygen_debt` | **0,0** | «not declared: no debt accrued before arrival» |
| `reference_preload_fraction` | **None** | «not declared: no euvolemic reference, so no explicit volume deficit» |

Un varón de 57 años que llega con FC 124 **porque se está desangrando** recibe una frecuencia sinusal de reposo de
124. Su lactato de 4,4 **es** su línea de base, de modo que no puede bajar ni reanimándolo. Y su entrega de oxígeno de
llegada se lee como **adecuada**, que es el cero del que cuelgan los cuatro bloqueos.

### 1.1 · El coste de la conversión, dicho con el dato más tajante que hay

La descomposición del propio núcleo (`derived.heart_rate_decomposition`) publica el **incremento cronotrópico que la
llegada implica**: la diferencia entre la FC observada y la basal. Con la basal sin declarar vale **exactamente 0,0**
en los dos pacientes. Es decir: el modelo afirma que dos personas que sangran **no están taquicárdicas**, porque sus
124 y 112 /min *son* sus frecuencias de reposo. Es el enunciado más claro posible de por qué la prohibición existe.

## 2 · Vigencia de los candidatos existentes, antes de usarlos

> «Utiliza los candidatos existentes de GI como punto de partida, **comprueba su vigencia**.»

Los candidatos existen y son los **cinco pares de llegada** de `clinical_core.arrival_severity` (P2I-2AI), con la regla
ordinal que la decisión docente del 2026-10-29 congeló **antes de cualquier conteo** y que, por su propio texto, «no
lee la FC». De las veinticinco combinaciones, **siete** son `CLINICALLY_ADMISSIBLE`. Esa parte reproduce.

**Lo que no reproduce** es la deuda reproductora que la encuesta de severidad publica: `REPRODUCING_DEBT` = 120,0
(57m) y 60,0 (72f). Bajo el perfil **comprometido** del adaptador registrado, el techo de alcanzabilidad de la deuda es
`debt_per_delivery_deficit × demanda × debt_clearance_tau_min` = 1,0 × 1,0 × 60,0 = **60,0**, así que **120,0 no es
alcanzable desde ningún déficit**. La causa está declarada en el propio módulo: su `profile()` pide el rincón superior
y no el punto comprometido (`TD-680`), y con el rincón superior el techo es 240. El valor no está mal calculado: está
medido **contra otro perfil**. Deuda: `TD-2306`. La caracterización **no** lo usa.

## 3 · Apartado 12, primer paso: la entrega de llegada, y por qué la selección es única

La selección **no es una elección entre iguales**. De los siete pares admisibles:

| 57m | 72f | déficit de entrega 57m | déficit 72f | ¿los dos con déficit? | deuda estricta | entrega estricta |
|---|---|---|---|---|---|---|
| (midpoint, midpoint) | (lower, upper) | 0,15 | 0,00 | no | sí | sí |
| (upper, lower) | (lower, upper) | 0,40 | 0,00 | no | sí | sí |
| **(upper, lower)** | **(midpoint, midpoint)** | **0,40** | **0,15** | **sí** | **sí** | **sí** |
| (upper, lower) | (lower, lower) | 0,40 | 0,40 | sí | sí | **no** |
| (upper, lower) | (upper, upper) | 0,40 | 0,00 | no | no | sí |
| (lower, lower) | (lower, upper) | 0,40 | 0,00 | no | no | sí |
| (upper, upper) | (lower, upper) | 0,00 | 0,00 | no | sí | no |

**Dos** de los siete dan déficit de entrega a los dos pacientes, y **uno solo** satisface además las dos desigualdades
de la regla ordinal de forma estricta. Ese uno es el seleccionado. Los dos criterios son independientes y ninguno es
«reproduce al heredado»: el primero es la regla congelada que la decisión docente construyó con el **fenotipo de
perfusión sin FC** de cada caso; el segundo es que un paciente que se desangra tenga un déficit de entrega.

| caso | nivel | razón de entrega | déficit de llegada | el fenotipo que lo elige |
|---|---|---|---|---|
| `gi_bleed_57m` | `lower` | **0,60** | **0,40** | PA 88/54, lactato 4,4, relleno 5 s, VCI 0,9 cm con colapso casi completo, VI casi obliterado, HCO₃ 17,3 — las palabras de la propia banda para su extremo inferior: «a severe ongoing deficit» |
| `gi_bleed_72f` | `midpoint` | **0,85** | **0,15** | PA 98/62, lactato 3,4, relleno 4 s, VCI 1,1 cm > 50 %, VI hiperdinámico, HCO₃ 19,8 — perfusión comprometida pero no en el extremo grave, luego el punto medio |

**Ningún número nuevo**: los dos valores son niveles de la banda del propio caso, cuyo estado es `CANDIDATE`. Y con la
reserva en su valor neutro el déficit de llegada es `1 − razón` **exactamente**, de modo que resolver la razón resuelve
el déficit y no hay nada más que elegir.

### 3.1 · La objeción de `C-D24` no se aplica a esta selección, y está medido

La fila `C-D24` del registro único rechaza la alternativa (a) —«situar el punto dentro de la banda publicada, **igual
para la familia**»— porque «publicaría un número de familia como si fuera de paciente, que es exactamente lo que
`TD-790` mide», y recomienda (b): reconstruir la banda **por caso**.

Esta selección **no es (a)**, y la diferencia es medible:

| | entrega 57m | entrega 72f | deuda a 60 min 57m | deuda a 60 min 72f | ¿idénticas? |
|---|---|---|---|---|---|
| el **punto medio en los dos** (la alternativa (a)) | 0,85 | 0,85 | 33,486880 | 33,486880 | **sí**, con Hb 6,7 y 6,4 |
| **esta selección** | **0,60** | **0,85** | **87,167210** | **33,486880** | **no** |

La fila superior reproduce la cifra que `TD-790` publica —13,486880445 de deuda **acumulada** sobre los 20,0 de
llegada—, de modo que el defecto que esa deuda mide está confirmado y no supuesto. La inferior lo evita: los dos
pacientes reciben **posiciones distintas de la misma banda publicada**, leídas de su propio fenotipo, así que la
evidencia del caso sí llega al paciente.

**Lo que esto no contesta, y va dicho:** si la **banda misma** debe construirse por caso desde las cuatro
observaciones de cada paciente. Ésa es la alternativa (b) de `C-D24`, toca `clinical_core/gi_reference.py` y está
fuera del alcance de esta línea: aquí la banda publicada se **lee** y no se reconstruye. `C-D24` sigue abierta en esa
mitad.

### 3.2 · `C-D22` queda contestada por una razón más fuerte que la que tenía

La fila `C-D22` —«cuál de las dos mitades del producto de GI se resuelve primero»— estaba cerrada «por 8 filas de
evidencia contra 0». La medición de §4 la cierra por **estructura y no por recuento**: la reserva no entra en el
déficit más que por el producto, exactamente, de modo que no hay nada que resolver primero salvo la entrega.

## 4 · Apartado 12, segundo paso: la reserva, y el hallazgo que justifica el orden

> «No impongas a GI una reserva tomada de otras familias si elimina artificialmente el déficit de entrega.»

Las dos mitades están medidas, y la primera convierte una pregunta de calibración en una de estructura.

**1. La reserva no es identificable desde el déficit de esta familia.** Con `reserva × razón` constante, la serie
**entera** de sesenta minutos del déficit es idéntica:

| reserva | razón re-anclada (57m) | déficit de llegada | déficit a 60 min | diferencia máxima contra reserva 1 |
|---|---|---|---|---|
| 1,00 | 0,6000 | 0,4000 | 0,5069 | — |
| 1,25 | 0,4800 | 0,4000 | 0,5069 | **1,11·10⁻¹⁶** |
| 1,50 | 0,4000 | 0,4000 | 0,5069 | 1,11·10⁻¹⁶ |
| 2,00 | 0,3000 | 0,4000 | 0,5069 | 0,00 |
| 2,50 | 0,2400 | 0,4000 | 0,5069 | 1,11·10⁻¹⁶ |

Lo mismo en la paciente de 72 años. No es que la reserva sea difícil de identificar: es que **no entra** en el déficit
más que por ese producto, porque `effective_oxygen_deficit` es `max(0, demanda − reserva × entrega)` y
`effective_delivery` es `arrival_delivery_ratio × entrega relativa`. **El orden del apartado 12 no es una preferencia
de secuencia: es lo único que se puede hacer.** Por eso la reserva se **conserva** en 1,0 en vez de elegirse.

Y su único discriminador posible está **degenerado en el valor vivo**: con reserva 1,0 la entrega crítica **es** la
demanda, así que toda entrega por debajo de la demanda lee `CRITICAL` y la etiqueta no distingue una entrega de otra.
Los dos pacientes llegan en `CRITICAL`. Deuda: `TD-2301`.

**2. La prohibición muerde, medida.** Con la reserva de las otras cinco familias (2,5) y la razón de la banda **sin
re-anclar**, el déficit vale **exactamente cero los sesenta minutos** en los dos pacientes: 0 minutos con cualquier
déficit, máximo 0,0000. Es literalmente la eliminación artificial que el mandato prohíbe.

## 5 · Las quince cantidades, separadas por paciente

> «No construyas diecisiete soluciones aisladas para diecisiete observables.»

Las quince del apartado 6, en su orden, bajo la configuración seleccionada. Lo que la separación compra es que **basal
y observado de llegada son dos columnas**, no una:

| cantidad | `gi_bleed_57m` | `gi_bleed_72f` | procedencia |
|---|---|---|---|
| 1 · estado basal | FC **80**, FR **16**, demanda 1,0 | FC **80**, FR **16**, demanda 1,0 | DECLARADA: posición de banda del propio paciente |
| 2 · observado de llegada | FC **124**, FR **26**, PAM 65,33, lactato 4,4, HCO₃ 17,3, PaCO₂ 31,0 | FC **112**, FR **24**, PAM 74,0, lactato 3,4, HCO₃ 19,8, PaCO₂ 33,0 | EL BANCO: lo que el caso escribe |
| 3 · déficit intravascular | volumen circulante 4000,0 mL, vertido 0,0 | ídem | derivado de los términos compartidos de sangre (P2I-2T); **la referencia euvolémica no la declara ningún caso** |
| 4 · masa eritrocitaria | contenido 1,0 · Hb 6,70 g/dL | 1,0 · 6,40 | derivada: masa sobre volumen, una **concentración** |
| 5 · contenido arterial de O₂ | SpO₂ 97 % · Hb 6,70 | 97 % · 6,40 | derivado |
| 6 · gasto | 1,00 relativo | 1,00 | derivado de precarga, tono y reserva de bomba |
| 7 · entrega | relativa 1,00 · **índice 0,60** | 1,00 · **índice 0,85** | DECLARADA (§3) |
| 8 · demanda | índice 1,00 · cociente 0,60 | 1,00 · 0,85 | derivada |
| 9 · reserva de extracción | **1,0** · extracción requerida 1,667 | 1,0 · 1,176 | CONSERVADA (§4) |
| 10 · deuda acumulada | **60,0** | **20,0** | DECLARADA: nivel de banda; es historia (§6) |
| 11 · capacidad compensatoria | reserva cronotrópica **sin declarar** · estado O₂ `CRITICAL` | ídem | **no la declara ningún caso**; nunca por edad |
| 12 · carga ácida | 6,700 mEq/L · pH 7,3696 | 4,200 · 7,4010 | derivada del gas del banco por la terna del mandato |
| 13 · fracción reversible del lactato | exceso **2,4** sobre una basal irreversible de 2,0 | **1,4** sobre 2,0 | DECLARADA: nivel de banda |
| 14 · frecuencia intrínseca | **80,0** | **80,0** | candidato provisional **inferido**, nunca una medición |
| 15 · observada e incremento | observada 124 · implicado **44,0** · el que el núcleo produce **12,43** | 112 · **32,0** · **4,16** | derivado (§7) |

## 6 · La deuda de llegada: tres reglas que no coinciden, declaradas

El repositorio tiene **tres** reglas para derivar la deuda de llegada y dan tres respuestas:

| caso | nivel de la banda (**seleccionado**) | estado estacionario con su propio déficit | estado estacionario con su propio exceso de lactato |
|---|---|---|---|
| `gi_bleed_57m` | **60,0** | 24,0 | 72,0 / 102,0 / 108,0 |
| `gi_bleed_72f` | **20,0** | 9,0 | 42,0 / 72,0 / 78,0 |

La segunda es la **misma** regla con la que el núcleo ancló la carga ácida (`B = A0/d0`). La tercera excede el techo de
alcanzabilidad en cinco de sus seis valores. **Se selecciona el nivel de la banda**, por tres razones y ninguna es que
haga pasar una prueba: es el candidato que ya existía, no exige ningún número nuevo, y la banda **dice de sí misma** que
«la llegada no tiene por qué estar en estado estacionario» —que es clínicamente cierto: un paciente que lleva horas
sangrando en casa acumuló su deuda con una entrega **peor** que la que se le mide al llegar—. El desacuerdo va dicho y
no escondido en un residual. Deuda: `TD-2302`.

**La prohibición del apartado 6 se cumple y está comprobada**: la deuda seleccionada **no** es ninguno de los valores
que el lactato implicaría, en ninguno de los dos pacientes.

## 6.1 · El exceso de lactato de llegada: la coordenada peor fundamentada, dicha entera

Es la más débil de las cinco y va escrito, no insinuado. La banda es «el lactato de llegada menos una línea de
aclaramiento de no-choque de 0,8 a 2,0 mmol/L, que el caso no declara». Los tres niveles, medidos a 60 minutos sin
tratar:

| caso · nivel | exceso | línea de aclaramiento implicada | lactato | forma | ¿termina por encima de su llegada? |
|---|---|---|---|---|---|
| 57m · **`lower`** | **2,4** | **2,0** | 4,400 → **4,465** | U, cruza en el min. 50 | **sí** |
| 57m · `midpoint` | 3,4 | 1,0 | 4,400 → 3,830 | U, no cruza | no |
| 57m · `upper` | 3,6 | 0,8 | 4,400 → 3,703 | cae | no |
| 72f · **`lower`** | **1,4** | **2,0** | 3,400 → **3,082** | U, no cruza | **no** |
| 72f · `midpoint` | 2,4 | 1,0 | 3,400 → 2,447 | cae | no |
| 72f · `upper` | 2,6 | 0,8 | 3,400 → 2,320 | cae | no |

**El fundamento independiente**: el nivel `lower` del exceso es el extremo **superior** de la línea de aclaramiento, de
modo que es la atribución **más conservadora** al mecanismo que se está estudiando: la que menos afirma sobre cuánto
del lactato de llegada es choque.

**La segunda razón, dicha abiertamente**: `lower` es también el único nivel con el que el lactato del varón no tratado
termina por encima del de llegada dentro del encuentro. Eso **solo** no sería un fundamento —el apartado 24 prohíbe
elegir un parámetro «exclusivamente porque mejora una métrica»— y por eso se publica en vez de quedarse con la razón
que suena mejor.

**Cuán débil es, medido.** Una línea de base situada exactamente en el límite superior de lo normal en **los dos**
pacientes es, ella misma, una suposición; y para un varón con PAM 65 y relleno de 5 s probablemente **subestima**
cuánto de sus 4,4 es choque. Y la selección **no rescata** a la paciente de 72 años: **ningún** nivel de su banda
termina por encima de su llegada en 60 minutos (`TD-2303`). Deuda: `TD-2307`.

## 7 · Las tres frecuencias, y la cantidad que resulta atar

> «No presentes una frecuencia inferida por ajuste como una medición independiente. No disminuyas artificialmente el
> estímulo simpático… No utilices bloqueo beta ficticio… No asignes reserva reducida exclusivamente por edad.»

Las cuatro palancas prohibidas quedan sin usar, y está comprobado: `beta_blockade` 0,0, reserva cronotrópica sin
declarar, `hr_per_sympathetic_drive` intacta en 25,0 y la **misma** basal en los dos pacientes —no se le baja a la
paciente de 72 años por su edad—.

| caso | basal | incremento que la llegada implica | incremento que las ganancias del núcleo producen | FC del modelo | diferencia | ¿±5 /min? |
|---|---|---|---|---|---|---|
| 57m | sin declarar (= 124) | **0,0** | 12,26 | 136,26 | +12,26 | no |
| 57m | 60 | 64,0 | 12,45 | 72,45 | −51,55 | no |
| 57m | **80** | **44,0** | **12,43** | **92,43** | **−31,57** | no |
| 57m | 100 | 24,0 | 12,39 | 112,39 | −11,61 | no |
| 72f | sin declarar (= 112) | **0,0** | 4,16 | 116,16 | +4,16 | sí |
| 72f | **80** | **32,0** | **4,16** | **84,16** | **−27,84** | no |
| 72f | 100 | 12,0 | 4,16 | 104,16 | −7,84 | no |

**Lo que la medición dice, y no es lo que se esperaba.** La cantidad que ata **no es la frecuencia basal**: el
incremento que el núcleo produce varía **menos de 1 /min** entre las tres basales exploradas, de modo que ninguna basal
plausible cubre los 44 /min que la llegada implica. Y de ese incremento **todo** viene de la deuda y **cero** del
déficit agudo, porque `acute_deficit_to_sympathetic_gain` vale 0,0 en el perfil comprometido: **la entrega de llegada,
que es lo que `D0` resuelve, no llega al corazón**.

**Por eso la FC no adjudica la severidad de llegada, y la regla congelada ya lo decía.** La única lectura que cae
dentro de la regla de ±5 es la de la mujer con la basal sin declarar, y es **peor**: con ella su incremento implicado
vale 0, es decir, el modelo dice que no está taquicárdica. Se declara la basal, se publica la diferencia y **no se
ajusta nada**. Es la fila abierta de `C-D1`, con su cantidad limitante nombrada. Deuda: `TD-2300`.

### 7.1 · La frecuencia respiratoria intrínseca: la pregunta que la línea anterior dejó abierta, decidida

Las dos lecturas quedan conservadas y se selecciona la **posición de banda** —el punto medio de la 12 / 16 / 20 que la
regla del candidato explora **por paciente**— y no el valor inferido por caso (15,627098 y 16,865578):

| caso | observada | intrínseca seleccionada | compensación | modelada | desacuerdo | fracción ácida de la FR |
|---|---|---|---|---|---|---|
| `gi_bleed_57m` | 26,0 | **16,0** | 10,372902 | 26,372902 | **+0,372902** | 39,9 % |
| `gi_bleed_72f` | 24,0 | **16,0** | 7,134422 | 23,134422 | **−0,865578** | 29,7 % |

**Por qué no el valor inferido.** Su único fundamento es que reproduce la llegada escrita **exactamente, por
construcción**, y el apartado 24 dice: «no elijas un parámetro exclusivamente porque reproduce al heredado». Adoptarlo
además silenciaría un desacuerdo que el núcleo reporta a propósito, y el que deja —+0,37 y −0,87 /min— está por debajo
de la variabilidad de observador de una frecuencia respiratoria contada.

**Por qué el mismo valor en los dos no es imponer una constante de familia.** Es la **misma posición** de la banda que
cada paciente explora por su cuenta, y **ningún dato de ninguno de los dos casos distingue sus frecuencias
respiratorias basales**: la única forma de distinguirlas sería inferirlas de la llegada, que es la conversión
prohibida. La incertidumbre va dicha: una sola observación de llegada no separa la intrínseca del impulso, porque
cualquier par que sume la observada reproduce la llegada.

**Y la prohibición del apartado 13 sigue cumpliéndose**: la fracción de la taquipnea atribuible a acidemia **no se
impone**, se deriva del gas que cada caso tiene escrito, y sale **distinta en cada uno**. Estos números son los de la
línea anterior, sin recalcular: `D0` no los toca, porque el gas de llegada lo escribe el banco.

## 8 · El criterio de éxito: ¿se deteriora ahora el que no recibe nada?

Medido en los **tres** horizontes que el apartado 14 obliga a comprobar, sin ninguna intervención:

| caso · llegada · horizonte | déficit de llegada | carga ácida | HCO₃ | FR | minutos que la carga sube | **¿mejora sin tratar?** |
|---|---|---|---|---|---|---|
| 57m · sin declarar · 60 | 0,000 | 6,700 → 4,786 | 17,30 → 19,21 | 26,37 → 23,95 | 0 / 60 | **sí** |
| 57m · sin declarar · 120 | 0,000 | 6,700 → 4,972 | 17,30 → 19,03 | 26,37 → 24,20 | 38 / 120 | **sí** |
| 57m · **declarada** · **60** | **0,400** | 6,700 → **7,557** | 17,30 → **16,44** | 26,37 → **27,34** | **60 / 60** | **no** |
| 57m · **declarada** · **120** | 0,400 | 6,700 → **8,882** | 17,30 → **15,12** | 26,37 → **28,72** | **120 / 120** | **no** |
| 57m · **declarada** · **240** | 0,400 | 6,700 → **12,210** | 17,30 → **11,79** | 26,37 → **31,59** | **240 / 240** | **no** |
| 72f · sin declarar · 60 | 0,000 | 4,200 → 3,273 | 19,80 → 20,73 | 23,13 → 21,76 | 3 / 60 | **sí** |
| 72f · sin declarar · 120 | 0,000 | 4,200 → 4,056 | 19,80 → 19,94 | 23,13 → 22,93 | 63 / 120 | **sí** |
| 72f · **declarada** · **60** | **0,150** | 4,200 → **4,312** | 19,80 → **19,69** | 23,13 → **23,29** | **36 / 60** | **no** |
| 72f · **declarada** · **120** | 0,150 | 4,200 → **5,522** | 19,80 → **18,48** | 23,13 → **24,93** | **96 / 120** | **no** |
| 72f · **declarada** · **240** | 0,150 | 4,200 → **9,589** | 19,80 → **14,41** | 23,13 → **29,39** | **216 / 240** | **no** |

**Ninguna de las seis lecturas declaradas mejora.** Y el déficit declarado cruza el umbral de equilibrio **dentro** del
encuentro en los dos pacientes —en el **minuto 0** el varón, porque arranca ya por encima, y en el **minuto 27** la
mujer—, donde el sin declarar no lo cruzaba nunca dentro de los 60 minutos y lo cruzaba en el 118 y el 74 al ampliar el
horizonte. La inversión que la línea anterior midió a 60 y a 120 minutos **era la llegada**, exactamente como
concluyó.

### 8.1 · El puente de identidad, sin el cual esto no sería comparable

«Ahora se deteriora» sólo significa algo contra «antes mejoraba» si las dos frases salen de **la misma** medición.
`identity_bridge()` llama a `horizon_sensitivity()` de la capa anterior —no copia sus números— y comprueba que, en la
llegada **sin declarar**, esta capa reproduce las seis filas publicadas **dígito a dígito**: carga, bicarbonato, pH,
forma de la serie, minuto del cruce y el veredicto de si mejora. **Idénticas las seis.**

Y las **ocho invariantes** de coherencia y las **ocho trayectorias** de los cuatro regímenes vuelven a correr con **su
propio código** —esta capa importa `_plan`, `_gas`, `_deficit`, `_shape` y `REGIMES` en vez de rehacerlos— sobre la
llegada declarada: **488 minutos, 0 violaciones, 0 huecos de mapeo**. Ninguna invariante impone una presentación
clínica: cada una es una relación del propio núcleo.

## 9 · Las dos deudas abiertas: una de cada

El encargo pedía comprobar si `TD-2153` y `TD-2154` se mueven solas al resolverse `D0`. **Las dos se mueven a medias, y
las dos mitades que no se mueven tienen su causa nombrada.**

### 9.1 · `TD-2153`, el lactato: eran dos lactatos y sólo uno se mueve

| | sin declarar | **declarada** |
|---|---|---|
| lactato **mostrado** 57m | 4,400 → 4,445 (`RISES`, +0,045) | 4,400 → **4,465**, mínimo 4,324, cruza su llegada en el **minuto 50** |
| lactato **mostrado** 72f | 3,400 → 3,445 (`RISES`) | 3,400 → **3,082**, mínimo 3,082, cruza su llegada en el **minuto 125** |
| canal **`L`** del núcleo común | 0,0 → 0,0, plano | **0,0 → 0,0, plano** |

El lactato **mostrado** pasa de casi plano a seguir al déficit, y la comprobación que `TD-2153` dejaba «declarada y no
hecha» se puede hacer ahora sobre él: las dos series tienen formas distintas, de modo que el lactato **no** sustituye a
la carga ácida. El **canal `L` del propio núcleo** sigue plano en cero porque nada del mapeo de esta familia lo
escribe. Residuo: `TD-2304`.

La U de la paciente de 72 años es una limitación clínica acotada y va dicha: en el horizonte del encuentro su lactato
**baja** sin tratar. Pero es **exactamente la misma forma** que tiene su carga ácida, por la **misma** causa de aguas
arriba —su déficit de llegada está por debajo del umbral y lo cruza más tarde que el del varón—: un mecanismo, dos
canales, la misma U, que es lo contrario de diecisiete soluciones aisladas. Deuda: `TD-2303`.

### 9.2 · `TD-2154`, el control de la fuente: visible salvo donde el déficit se recorta

| caso | sin transfundir (sin tratar ↔ sólo endoscopia) | transfundido (sólo sangre ↔ sangre + endoscopia) | déficit tras 2 U solas |
|---|---|---|---|
| `gi_bleed_57m` | **0,1598** visible | **0,1162** visible | 0,0127 |
| `gi_bleed_72f` | **0,2264** visible | **0,0000** invisible | 0,0000 |

Donde antes las dos filas eran **idénticas bit a bit** en los dos pacientes, ahora el control definitivo de la fuente es
visible sin transfundir en los dos y **también transfundido** en el varón. Queda invisible en el único caso en que dos
unidades cierran por completo el déficit: un déficit recortado en cero absorbe toda diferencia de entrega. Eso no es un
defecto del recorte —una entrega que cubre la demanda no deja déficit—, sino que el gas no tiene por dónde ver la
hemorragia una vez cubierta la demanda. Residuo: `TD-2305`.

## 10 · La caracterización, con su procedencia, su incertidumbre y su reversibilidad

`GI_D0_ARRIVAL_SEVERITY_DEVELOPMENT_CHARACTERIZATION_V1`, estado
`PROVISIONAL_DEVELOPMENT_CONFIGURATION_NOT_CLINICALLY_VALIDATED`:

| qué | `gi_bleed_57m` | `gi_bleed_72f` | procedencia |
|---|---|---|---|
| razón de entrega de llegada | **0,60** (`lower`) | **0,85** (`midpoint`) | nivel de la banda del propio paciente, leído de su fenotipo de perfusión documentado |
| deuda de oxígeno de llegada | **60,0** (`upper`) | **20,0** (`midpoint`) | nivel de la banda del par admisible seleccionado; es historia, no un estado estacionario |
| exceso de lactato de llegada | **2,4** (`lower`) | **1,4** (`lower`) | nivel de la banda del propio paciente |
| frecuencia sinusal intrínseca | **80,0** | **80,0** | candidato provisional **inferido**, jamás ajustado a la FC escrita |
| frecuencia respiratoria intrínseca | **16,0** | **16,0** | punto medio de la banda 12/16/20 que la regla explora por paciente |
| gas de llegada | HCO₃ 17,3 · PaCO₂ 31,0 | 19,8 · 33,0 | **el banco**: variables individuales que el mandato manda conservar |
| reserva de extracción | **1,0**, conservada | **1,0**, conservada | medida **no identificable** (§4) |

**Incertidumbre, declarada.** (1) Todo valor es un nivel de una banda cuyo estado es `CANDIDATE`: la banda **es** la
incertidumbre, y ninguna posición dentro de ella está clínicamente aprobada. (2) La deuda de llegada es historia y
ningún caso declara una duración previa al arribo; tres reglas la derivan y discrepan. (3) Una sola observación de
llegada no separa una frecuencia intrínseca del impulso que ya está encima, ni para el corazón ni para la respiración.
(4) **La FC de llegada escrita no se reproduce** bajo esta caracterización, y eso es la fila abierta de `C-D1`, no algo
que ésta cierre. (5) De las cinco coordenadas, **cuatro tienen un fundamento independiente del resultado y la quinta
no**: el exceso de lactato de llegada tiene dos razones y la segunda es una métrica, lo cual va publicado y no
insinuado (§6.1, `TD-2307`).

**Reversibilidad.** Nada ejecutable se encendió: la llegada se declara sobre la **copia de desarrollo no registrada**
que el repositorio ya construía, cada campo declarado lleva la procedencia `synthetic_probe` —y un control positivo
comprueba que la guarda del núcleo **muerde** sin ella, con su mensaje exacto—, y revertir es **borrar esta capa**.

**Lo que no es.** No es una calibración clínica, no es una validación, no es un parámetro aprobado, no es una revisión
docente, no es visible para ningún residente y no amplía ninguna autoridad.

## 11 · Lo que queda, y lo que esto deja preparado

Con `D0` caracterizada, la vía ácido-base corre en la dirección clínicamente esperada en el horizonte del encuentro, de
modo que **la razón clínica por la que la compuerta del laboratorio se conservaba apagada (`TD-2151`) deja de existir
bajo esta configuración**. Encenderla no es, sin embargo, decisión de esta línea: `TD-2151` está declarada contra el
adaptador registrado, que esta capa no cambia, y cambiarlo es una decisión docente sobre qué llegada tienen dos
pacientes concretos.

Lo que esta línea **no** cierra y deja medido: la FC de llegada (`TD-2300`, la fila de `C-D1`), la identificabilidad de
la reserva (`TD-2301`), el desacuerdo de las tres reglas de la deuda (`TD-2302`), la U del lactato de la paciente de 72
años dentro del encuentro (`TD-2303`), el canal `L` del núcleo (`TD-2304`), el control de la fuente bajo transfusión
completa (`TD-2305`), la deuda reproductora publicada medida contra otro perfil (`TD-2306`) y la debilidad del nivel
del exceso de lactato (`TD-2307`).

**Las entradas de `TD-2150` a `TD-2155` no se tocan.** Pertenecen al tramo reservado de la línea anterior, que sigue
viva esta misma noche, y el registro no se reescribe hacia atrás: la referencia cruzada va desde las deudas de esta
línea —`TD-2304` y `TD-2305` nombran a `TD-2153` y `TD-2154` como `PARCIALMENTE_RESUELTA`— y desde este documento.
