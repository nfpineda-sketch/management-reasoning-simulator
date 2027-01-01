# Fase 17 · El laboratorio en cuatro capas, los cinco desenlaces del control de la fuente y el triaje del colapso

**Qué es esto.** Los puntos 14, 17 y 18 del mandato de continuidad nocturna del 2027-01-01, sobre la hemorragia
digestiva: la ruta de escritura y lectura del laboratorio del núcleo con sus **cuatro capas separadas** (`GI-D5`); la
integración experimental del control definitivo de la fuente, de la indicación al desenlace (`C-D6`, `C-D17`); y la
clasificación del colapso en las **tres situaciones** que el mandato separa (`C-D8` a `C-D11`, `C-D34`).

**Qué NO es.** **No es una validación clínica ni educativa.** **Ninguna persona docente** ha revisado ninguna de
estas trayectorias. No es una certificación, no amplía ninguna autoridad y no cambia lo que ve un residente.
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. `clinical_core/`, `family_engine.py`, `family_parser.py`,
`active_order_context.py`, `clinical_cases.py`, `validation/`, los baselines y los registros sellados **no se
tocaron**; ninguna bandera, concesión ni instantánea se movió; la compuerta del estudio del control de la fuente
sigue **apagada por omisión**. **Ningún parámetro se eligió ni se calibró en esta etapa.**

---

## 1 · Tres premisas del encargo que resultaron falsas al medirlas

Se ponen primero porque cambian cómo se lee todo lo demás.

| premisa del encargo | qué dice la medición |
|---|---|
| «del inventario de control de la fuente se recuperó el catálogo y **no** se implementó resangrado ni hemostasia incompleta» | **Falsa.** Los cinco desenlaces —completo, parcial, fallido, resangrado y repetición— están implementados, corren y salen ordenados. Lo que era cierto es **dónde** vivían: en un arnés `test_*`, que ningún paquete de la aplicación puede importar. Esta etapa mueve eso. |
| «la regla del colapso está apagada por omisión y **0 de 10** casos la declaran» | **Medio falsa.** La regla sigue apagada y **nadie** la declara, pero el denominador es **0 de 27** casos anclables, no de 10. La cifra de 10 es de `docs/PHASE5_SEVENTH_FAMILY.md` (2026-12-23) y el banco anclable creció desde entonces. La conclusión es la misma y **más fuerte**. |
| «tu tramo de deuda `(3200, 3249)` ya está reservado» (corrección del coordinador) | **Cierta para este tramo y falsa para el de al lado.** La declaración por adelantado se insertó **encima** de un hueco viejo con la misma clave, así que `(3050, 3099)` quedó dos veces y la segunda ganó: el tramo de `phase-17-gi-arrival` aparecía **libre**. `TD-3200`. |

Y una premisa propia que también resultó falsa: la primera versión de la medición del laboratorio leía «la verdad
fisiológica» de una variable del estado oculto. Para la hemoglobina coincide; para el lactato **no**, y por eso la
medición llegó a decir que el lactato publicado no era el de la muestra cuando sí lo era (§2.4).

---

## 2 · El laboratorio, en cuatro capas (punto 14, `GI-D5`)

### 2.1 · Las cuatro capas existían, repartidas en tres sitios, y ninguna estaba en la ruta del núcleo

`laboratory_site` (FD-P10-03) resolvió **dónde** aterriza un valor de laboratorio del núcleo. Lo que esa región no
tenía es **tiempo**: escribe «el valor», con una procedencia de un solo minuto. Medido sobre la fuente, las cuatro
capas que el mandato pide distinguir ya existen en el repositorio, repartidas:

| capa | dónde ya está | módulos raíz que la nombran |
|---|---|---|
| **verdad fisiológica** | `family_engine::_diagnostic`, que la recalcula a pedido desde el estado oculto | — |
| **momento de la muestra** | `result['collected_at_min']`, calculado sobre `collection_state = deepcopy(candidate)` | **11**, 22 menciones |
| **disponibilidad** | `family_state['pending_diagnostics'][*]['due_min']`, sellada en `result['time_min']` al publicar | **27**, 154 menciones |
| **conocido por el residente** | `clinical_trace: available_information.visible_at_the_decision`, con `results_pending` al lado | **5**, 14 menciones |

`laboratory_route` las nombra y las junta para el núcleo, **con los nombres que el repositorio ya usa**. Importa sólo
`laboratory_site`, que no importa nada del repositorio: la ruta entera no tiene un solo cruce.

**Hallazgo: la cuarta capa no vive en el motor.** `family_engine.py` no aparece entre los módulos que la nombran, y
en el resultado publicado **no hay ningún campo** que diga si el residente lo leyó (medido: `[]`). Lo que el motor sí
separa es **pendiente** de **disponible**: mientras el resultado no vuelve, `pending_results` lo nombra con su minuto
y la sala no lo tiene. «Disponible» y «conocido» sólo se distinguen en el Management Trace.

### 2.2 · Pedir un examen revela información y no mueve la física

Medido de la forma más directa que existe: se toma un estado real, se duplica, se le pide el examen a la copia y se
comparan los dos estados **clave por clave**, definiendo «el paciente» por exclusión —todo el estado menos el
registro de lo revelado—.

| | `gi_bleed_57m` | `gi_bleed_72f` |
|---|---|---|
| canales pedidos (`hemoglobin`, `lactate`, `vbg`, `abg`, `basic_labs`) | 5 | 5 |
| canales que movieron algo del paciente | **0** | **0** |
| claves de primer nivel que se movieron | `diagnostics`, `diagnostic_history` | ídem |
| **control positivo** (rompedor que escribe en `family_state`) | **5 de 5** cazados | — |

El rompedor vive en memoria, no edita ningún archivo, y una prueba comprueba que `family_engine.py` no nombra ni su
campo ni su valor. Sin él la medición no demostraría nada: una comparación que no caza una escritura cuando la hay no
mide.

### 2.3 · La muestra congela la verdad de su minuto, y los dos relojes son dos

Con una transfusión corriendo **dentro** del intervalo de proceso, sobre los dos casos y tres canales (6 de 6):

| caso · canal | la muestra dice | una extracción del minuto en que vuelve diría | publicado | `collected_at_min` → `time_min` |
|---|---|---|---|---|
| 57m · hemoglobina | 6,5 g/dL | 6,8 | **6,5** | 20 → 25 |
| 57m · lactato | 4,5 mmol/L | 4,2 | **4,5** | 20 → 25 |
| 57m · analítica básica | 6,5 g/dL | 6,9 | **6,5** | 20 → 30 |
| 72f · hemoglobina | 6,2 g/dL | 6,5 | **6,2** | 20 → 25 |
| 72f · lactato | 3,5 mmol/L | 3,2 | **3,5** | 20 → 25 |
| 72f · analítica básica | 6,2 g/dL | 6,6 | **6,2** | 20 → 30 |

En los seis el número publicado es el de la muestra y **difiere** del presente: la separación no es vacía. Y los dos
relojes son dos, leídos de `clinical_time` y de la duración que declara el caso: una analítica le cuesta al residente
**1 minuto** de tiempo activo y vuelve a los **5** (hemoglobina, lactato, gasometría) o a los **10** (analítica
básica); seis de los nueve estudios medidos tienen los dos relojes distintos.

### 2.4 · Dos defectos del sello de extracción, declarados y sin reparar (`TD-3203`)

1. **El canal del lactato es una función de dos variables ocultas**, no de una: `round(max(.8, f['lactate'] +
   (f['circulation'] - 1) * 2), 1)`. Una transfusión que no mueve `f['lactate']` sí mueve la cifra que el residente
   lee. Consecuencia para quien mida: la verdad de un canal **se le pregunta al motor**, no se le lee una variable.
2. **El sello de extracción se borra en tres canales.** `_diagnostic` escribe `collected_at_min` y después reemplaza
   el diccionario entero para `lactate`, `poc_glucose` y `temperature`. Se recupera en `_release_diagnostic` por un
   `setdefault` que cae en `time_min`, que en ese momento todavía lleva el minuto de la extracción: funciona **por el
   orden de dos líneas**. Por la vía de publicación el sello sale correcto en los tres; cualquier lectura que no pase
   por ella se queda sin la segunda capa.

### 2.5 · La ruta, activada: los valores del núcleo escritos y leídos de vuelta

| | `gi_bleed_57m` | `gi_bleed_72f` |
|---|---|---|
| hemoglobina del núcleo en el minuto de la muestra (20) | 7,3 g/dL | 7,1 g/dL |
| lactato del núcleo en ese minuto | 5,4 mmol/L | 3,9 mmol/L |
| disponible en el minuto | 25 | 25 |
| la verdad del paciente cuando vuelve | 7,49 | 7,21 |
| **diferencia entre lo que se lee y lo que el paciente tiene** | **+0,151 g/dL** | **+0,154 g/dL** |
| claves de primer nivel que se movieron | `common_laboratory` | ídem |
| revertir deja el estado idéntico byte a byte | sí | sí |

La cuarta capa se deja **vacía** a propósito: un resultado disponible que nadie ha leído es un estado legítimo, y
rellenarlo con la disponibilidad sería justo la confusión que esta capa existe para impedir. El orden de las capas
**falla cerrado**: siete negativas con nombre, y disponible-antes-de-extraído o conocido-antes-de-disponible se
rechazan.

### 2.6 · Y esto **no** es una sustitución (`TD-3202`)

Las seis pruebas causales del punto 31, respondidas una por una sobre `hemoglobin_g_dl`:

| prueba | ¿se cumple? | evidencia |
|---|---|---|
| el núcleo lo produce | **sí** | 7,3 g/dL en el minuto 20, escrito en la región por la ruta |
| sus entradas son las correctas | **no medido** | exige comparar el libro de la sangre del núcleo contra el del heredado campo por campo |
| sus lectores usan ese valor | **no** | **ningún** módulo raíz contiene la cadena `common_laboratory` |
| el heredado dejó de gobernarlo | **no** | el centinela de `family_state['hemoglobin']` cambia lo que el residente lee: **6,5 → 99,9 g/dL** |
| las consecuencias dependientes son coherentes | **no medido** | no hay consecuencia que comparar mientras nadie lea el valor |
| el sistema falla explícitamente si el núcleo no puede producirlo | **sí** | siete negativas con nombre; un valor no finito no se escribe |

**2 de 6.** El centinela es el método ya verificado en `test_engine_attribution_analysis` y **no se reinventó**.

---

## 3 · El control definitivo de la fuente (punto 17, `C-D6`, `C-D17`)

### 3.1 · Los cinco desenlaces, en una capa que se puede importar (`TD-3201`)

`docs/PHASE13_GI_SOURCE_CONTROL_REACH.md` §6 declaró el entregable y el motivo para no hacerlo entonces —el cierre
estaba dentro de un candidato en certificación—. Ese motivo ya no rige. Los cinco desenlaces viven ahora en
`source_control_outcomes`, y los dos arneses que antes los declaraban los **leen**:

| desenlace | forma del calendario | fracción residual |
|---|---|---|
| hemostasia completa | un tramo | `(0 → 0,10)` |
| hemostasia parcial | un tramo | `(0 → 0,40)` |
| hemostasia fallida | un tramo | `(0 → 1,00)` |
| resangrado | **dos** tramos | `(0 → 0,10)`, `(45 → 1,00)` |
| resangrado y repetición | **tres** tramos | `(0 → 0,10)`, `(45 → 1,00)`, `(65 → 0,10)` |

Los cuatro que el mandato pide diferenciar se distinguen **por la forma del calendario**, no por prosa: número de
tramos, fracción inicial y fracción final dan cuatro combinaciones distintas. Ninguna cifra cambió al mudarse: se
comprueban una por una contra una tabla independiente copiada de lo publicado.

### 3.2 · Ninguna probabilidad universal de éxito

Se cumple **por ausencia**, y una ausencia hay que medirla. `no_probability_problems()` recorre la propia fuente por
AST y devuelve `[]`: ningún módulo de azar importado, ningún nombre de tasa de éxito, ningún sorteo, ninguna semilla.
El detector **muerde** sobre una sonda con `import random` y `success_rate = 0.85`. Un desenlace es **del escenario**,
que lo nombra; pedir uno que nadie nombró falla cerrado.

### 3.3 · Una hemostasia completa cesa **la pérdida correspondiente**, no el sangrado

La fracción del desenlace completo es **0,10**, no 0: es la fracción residual que la familia ya declara. Y dentro del
propio dato viajan las cinco cosas que un desenlace **no** es, incluida la que la medición de la fase 13 fijó: un
procedimiento que nunca ocurrió no es un procedimiento que falló, aunque la sangre perdida coincida.

### 3.4 · Controlar la fuente no es reponer el volumen ni recuperar la perfusión

Tres minutos distintos **de la misma corrida**, sin declarar ninguna cifra de «recuperado»: se leen los extremos que
la propia serie produce.

| | `gi_bleed_57m` | `gi_bleed_72f` |
|---|---|---|
| la fuente se controla en el minuto | **35** | 35 |
| el volumen llega a su máximo en el minuto | **60** | 60 |
| el lactato llega a su pico en el minuto | **125** | **110** |
| en el minuto del control: presión arterial media | 85,0 mmHg | 88,6 mmHg |
| en el minuto del control: relleno capilar | 3,50 s | 3,01 s |
| en el minuto del control: lactato | 6,03 mmol/L | 4,15 mmol/L |

El lactato sigue subiendo **90 minutos** (57m) y **75** (72f) después de controlada la fuente. En el minuto del control el paciente no
está ni repuesto ni perfundido, y eso es lo que la separación mide.

### 3.5 · Lo que el laboratorio puede decir ahora, y lo que sigue sin poder

`candidate_lab/source_effect.py` lee los cinco nombres, sus formas y sus calendarios de la capa importable, en vez de
copiarlos de dos arneses. Su explicación de por qué cuatro desenlaces no tienen observable **decía la mitad que dejó
de ser cierta** —«existe sólo en una capa de sólo desarrollo detrás de su propia compuerta, que este laboratorio no
lee»— y ahora dice el motivo estructural entero: el módulo de enfermedad del núcleo certificado lleva **una** fracción
residual constante por caso, **leer el calendario no es correrlo**, y cablearlo a una corrida es una decisión
docente. La compuerta sigue sin nombrarse en el laboratorio.

---

## 4 · El colapso, en las tres situaciones del mandato (punto 18)

### 4.1 · La clasificación, con la evidencia que cada clase exige

Ninguna clase se asigna por su nombre. **Representado**: la trayectoria llega y ninguna capa se niega.
**Frontera**: el modelo levanta `UnresolvedBoundary` y su mensaje **nombra** lo que falta. **Artefacto**: la corrida
se acaba por el horizonte y con otro horizonte sigue. Y una cuarta, que no es una situación del mandato sino un
defecto: una frontera que no se anuncia.

| brazo | al horizonte publicado (**120 min**) | más allá |
|---|---|---|
| no tratado | **artefacto** | **frontera** · 57m: último horizonte que corre **400**, rehúsa en **401** · 72f: **597** / **598** |
| fuente no controlada | **artefacto** | **frontera** · los mismos minutos |
| transfusión | **artefacto** | **artefacto** · corre hasta el techo buscado de 600 |
| control de la fuente | **artefacto** | **artefacto** · ídem |

**Hallazgo: la clase «desenlace representado» queda vacía para los finales**, y se dice en vez de rellenarla. Al
horizonte publicado los **ocho** finales (cuatro brazos × dos casos) son artefactos: la corrida termina en el minuto
que el estudio pidió. `TD-3204`.

### 4.2 · La frontera es **ruidosa**, y dice exactamente qué falta

> `minute 401: effective output reached zero while a pulse is present and no declared terminal transition applied
> (the collapse rule is off or its criterion is not met; threshold and dwell are TBD)`

Nombra las cuatro cosas: el minuto, el pulso presente, que la regla del colapso está apagada, y que el umbral y la
permanencia están TBD. **Ningún umbral de arresto se inventó** para que una trayectoria terminara, y ningún horizonte
se movió para ocultarla: `no_invented_threshold_problems()` recorre la fuente de esta capa por AST y devuelve `[]`, y
su control positivo muerde.

### 4.3 · Qué estados de colapso sí se representan **dentro** de la corrida

Es una pregunta distinta de cómo se acaba una trayectoria, y se contesta aparte para que no se mezclen.

| | `gi_bleed_57m` | `gi_bleed_72f` |
|---|---|---|
| colapso profundo con pulso: minuto | 400 | 597 |
| presión arterial media | **0,11 mmHg** | **0,10 mmHg** |
| gasto relativo | 0,0018 | 0,0014 |
| relleno capilar | 9,99 s | 8,99 s |
| pulso presente · ritmo | sí · sinusal | sí · sinusal |
| minutos sin pulso · minutos terminales | **0 · 0** | **0 · 0** |

Un pulso con una presión casi nula es un **colapso profundo representado**, y el propio núcleo lo declara
representable. El **arresto sin pulso** es una **frontera**: necesita un ritmo no perfundente y en esta familia
ningún caso declara un evento de ritmo.

### 4.4 · Ritmo, pulso, gasto y perfusión siguen separados, y una de las separaciones no se ejercita (`TD-3205`)

| pregunta | respuesta medida |
|---|---|
| ¿son cuatro conjuntos de campos distintos? | **sí**: `rhythm`+`monitor_rate_bpm` · `pulse_present`+`pulse_rate_bpm` · `output_rel` · `crt_s`+`pressure_rel`+`map` |
| ¿son el gasto y la perfusión el mismo número reescalado? | **no**, en ningún minuto de las 401 y 598 lecturas |
| ¿se deriva el pulso de la presión? | **no**: con 0,11 mmHg sigue presente |
| ¿difieren la frecuencia del monitor y la del pulso? | **0 minutos** en los dos casos |

La separación de las dos frecuencias es estructural y real; que **no se ejercite** aquí es el resultado, no un
defecto, y se informa para que nadie lea «cuatro canales separados» como «cuatro canales disociados».

### 4.5 · La regla del colapso, y el defecto heredado de la congestión

Los **cinco** cupos clínicos de `clinical_core.collapse.CollapseProfile` siguen en `None`
(`perfusion_mapping`, `burden_tau_min`, `terminal_burden`, `current_nonviability`, `terminal_rhythm`), la ROSC no se
modela, un ritmo sin pulso es arresto y no colapso, y **ninguno** de los **27** casos anclables del banco declara la
regla. Encenderla exige declarar **a la vez** el umbral de gasto y el límite de carga, que son dos magnitudes
clínicas: no se eligieron.

`congestion_visible` sigue cumpliéndose **por empate** (`TD-3206`). El defecto vive en `clinical_core/` y su registro
está sellado, así que no se corrige: lo que esta etapa añade, calculado **fuera** del núcleo, es la pregunta estricta
`L_con > L_sin`. La clave vale `True`, la estricta `False`, el agua pulmonar vale 0,0 en los dos brazos, y la
diferencia entre las dos respuestas es exactamente el empate.

---

## 5 · Qué NO se pudo medir

* **Las entradas del laboratorio del núcleo y sus consecuencias dependientes** (dos de las seis pruebas del punto
  31): la primera exige comparar los dos libros de la sangre campo por campo; la segunda no tiene objeto mientras
  ningún lector use el valor.
* **El encuentro real por las pantallas** para la ruta del laboratorio: las mediciones de las cuatro capas corren
  sobre el motor y sobre el núcleo directamente, no por `AppTest`. Lo que sí está medido por la página es el
  gobierno del canal, en la etapa 16, y su resultado no cambió.
* **La disociación ritmo / pulso**: existe como dos campos y ninguna trayectoria de esta familia la ejercita, así
  que no se pudo medir en un caso real.
* **Un desenlace representado de una trayectoria**: no hay ninguno en esta familia, ni de muerte ni de alta, así que
  la clase se informa vacía en vez de ilustrada.
* **El coste en llamadas de IA**: cero llamadas de la aplicación en todo lo anterior, y eso **no** es «coste total
  cero».

---

## 6 · Qué no se tocó

`clinical_core/`, `family_engine.py`, `family_parser.py`, `active_order_context.py`, `clinical_cases.py`,
`validation/`, los baselines, las instantáneas, las concesiones, ningún registro sellado de `docs/revision/`,
`demo-estable` ni su despliegue. Ninguna pantalla del residente. Ninguna bandera cambió de valor por omisión y la
compuerta `MRS_PHASE5_GI_SOURCE_CONTROL` sigue apagada. No se creó ningún registro sellado nuevo ni se movió el
índice: esta etapa no publica trayectorias para revisión docente.
