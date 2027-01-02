# Fase 17 · El lactato y la vía ácido-base / ventilatoria de la hemorragia digestiva

**Qué es esto.** La medición de los puntos 12 y 13 del mandato del 2027-01-01 sobre los dos casos de la familia, y
la **activación experimental** de la vía ácido-base del núcleo detrás de su propia bandera, apagada por omisión.

**Qué NO es.** No es una sustitución, y no se cuenta como una. No decide `GI-D3` ni `GI-D4`: el adaptador registrado
no se toca y sigue rehusando el gas. No elige ninguna magnitud, no calibra nada, no valida nada clínicamente ni
educativamente, no amplía ninguna autoridad —`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`— y no cambia lo que ve
el residente. No toca `clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`, `validation/`, los
baselines, las concesiones, las instantáneas ni ningún registro sellado. **Ninguna persona docente ha revisado
ninguna trayectoria de esta etapa.**

**Dónde vive.** `test_gi_acid_lactate_analysis.py` (el arné de sólo lectura), `gi_acid_lactate/` (la activación,
apagada por omisión) y `test_gi_acid_lactate.py` (56 pruebas, verdes). El censo de módulos raíz de la aplicación
sigue en **370**: la activación es un paquete, como `phase5_families`, `phase6_mechanisms` y `perfusion_authority`,
y está declarada en `test_shadow_core_isolation.DEVELOPMENT_ONLY_PACKAGES` con su barrera medida —nada que no sea
código de prueba lo importa, y no es alcanzable desde ninguna raíz del tiempo de ejecución—. La guarda de la región
del laboratorio también lo exime, **leyendo** esa misma declaración en vez de abrir una segunda lista, y el precio es
una comprobación nueva dentro de ella cuya mordida está medida (§5.4).

---

## 1 · Las siete cantidades del punto 12, separadas y con identidad contra el núcleo

El mandato pide «consolidar la Enmienda 8 y la secuencia entrega, demanda, extracción, metabolismo, deuda,
producción y aclaramiento». Las siete **ya existen separadas** en el núcleo certificado: `clinical_core/oxygen_cascade.py`
las lee una a una y prueba cada separación contra el valor del propio núcleo. Este arné **no las reimplementa**: las
lee y mide su comportamiento sobre los dos pacientes. Las **once identidades dan 0 problemas** en todos los estados
de las doce corridas medidas (dos casos × dos escenarios × dos configuraciones × 241 minutos, más los escenarios
restantes), sin una sola tolerancia.

| minuto | entrega | demanda | extracción | metabolismo (déficit) | deuda `D` | producción | aclaramiento | lactato (mostrado) |
|---|---|---|---|---|---|---|---|---|
| **`gi_bleed_57m`, sin tratar** |
| 0 | 1,0000 | 1,00 | 1,0000 | 0,0000 | 0,000 | 0,000000 | 0,000000 | 4,4000 (4,4) |
| 60 | 0,8219 | 1,00 | 1,0000 | 0,1781 | 5,279 | 0,002933 | 0,000758 | 4,4455 (**4,4**) |
| 120 | 0,6485 | 1,00 | 1,0000 | 0,3515 | 21,103 | 0,011724 | 0,005043 | 4,7026 (4,7) |
| 240 | 0,3097 | 1,00 | 1,0000 | 0,6903 | 83,478 | 0,046377 | 0,028925 | 6,1355 (6,1) |
| **`gi_bleed_57m`, 2 u de sangre al minuto 10** |
| 60 | 1,6455 | 1,00 | 0,6077 | **0,0000** | 0,083 | 0,000046 | 0,000040 | 4,4024 (4,4) |
| 120 | 1,6475 | 1,00 | 0,6070 | 0,0000 | 0,030 | 0,000017 | 0,000032 | 4,4019 (4,4) |
| 240 | 1,2657 | 1,00 | 0,7901 | 0,0000 | 0,004 | 0,000002 | 0,000009 | 4,4005 (4,4) |

El déficit queda **abolido desde el minuto 13** en el brazo tratado de los dos casos.

### 1.1 · Las cuatro del lactato, diferenciadas

| cantidad | valor en esta familia | de dónde |
|---|---|---|
| **basal** | 4,4 y 3,4 mmol/L — **el lactato de llegada** | `derived.lactate_baseline` = llegada − exceso reversible declarado |
| **exceso de llegada** | **0,0** en los dos casos | `Anchors.arrival_lactate_excess` |
| **producción** | `debt_to_lactate_gain` (0,000556) × `D` | el *stock*, no el flujo |
| **capacidad de aclaramiento** | exceso / 60 min, de primer orden y **siempre encendida** | `lactate_clearance_tau_min` |

Como el exceso de llegada declarado es **0**, el basal **es** el lactato de llegada y el lactato **no puede bajar por
debajo de él**, tratado o no. No hay nada que obligue al lactato a bajar tras tratar, y esta etapa no añade nada que
lo obligue.

### 1.2 · Hallazgo: los dos pacientes tienen la MISMA cascada sin tratar

Las siete cantidades del brazo sin tratar son **idénticas dígito a dígito** entre `gi_bleed_57m` y `gi_bleed_72f`:
entrega 0,8219 / 0,6485 / 0,3097, déficit 0,1781 / 0,3515 / 0,6903, deuda 5,279 / 21,103 / 83,478, y también el
contenido arterial y el flujo. Lo único que los distingue es el **desplazamiento** del lactato (4,4 contra 3,4), que
es su basal. Es decir: **la cascada de oxígeno no lleva ninguna característica individual del paciente en el brazo
sin tratar**, y sólo se separa cuando se transfunde, por la hemoglobina (contenido 1,2246 contra 1,2405 al minuto 60).
Es la otra cara de lo ya publicado: los dos casos **no declaran severidad de llegada**.

Y la razón por la que el primer minuto de entrega reducida ya es un déficit está en el perfil: la **reserva de
extracción comprometida es 1,0**, el valor neutro, así que la extracción usada vale 1,0000 **desde el minuto 0** y
estos pacientes llegan con la extracción agotada por construcción. La medición publicada de la Enmienda 8 corre con
reserva 2,5, que es la **severidad candidata** y no el punto comprometido.

---

## 2 · Las ocho cantidades del punto 13, separadas

| cantidad del mandato | sitio del núcleo |
|---|---|
| demanda ventilatoria | `Respiration.intrinsic_rr` y el cociente `aux.oxygen_demand / metabolic_demand_baseline` |
| compensación metabólica | `DriveComposition.acid_drive` = `acid_to_drive_gain` × ardor ácido, y `rate_from_drive` |
| ventilación alveolar | `Respiration.ventilation` = eficiencia × (FR / FR intrínseca) / cociente de demanda |
| PaCO₂ | `Respiration.paco2` = `resting_paco2` / ventilación |
| bicarbonato | `Respiration.bicarbonate` = HCO₃ de llegada − (ardor actual − ardor de llegada) |
| pH | `derived.carbonic_ph` = 6,1 + log₁₀(HCO₃ / (0,03 × PaCO₂)) |
| oxigenación | `Derived.spo2` |
| contenido de oxígeno | `oxygen_cascade.arterial_content_rel` = (Hb/Hb_a) × (SpO₂/SpO₂_a) |

Las ocho se reconstruyen de sus propios términos en la prueba, sin tolerancia: el pH desde sus dos términos y la
ventilación desde los cuatro suyos.

### 2.1 · La premisa que comprobé y que NO es cierta como me la dieron

El encargo decía que «`GI-D3` se resolvió antes a favor de P2K-2, con `deficit_to_acid_gain` 0,16166666666666665,
`acid_clearance_tau_min` 120,0 y `acid_to_drive_gain` 2,0», y pedía comprobarlo. **Los tres números son exactos y la
decisión no está tomada.** Lo que existe es el candidato `GI_ACID_BASE_DEVELOPMENT_CANDIDATE_V1`, que el propio
núcleo validó (`clinical_core.acid_base.VALIDATION_CANDIDATE`), declarado sobre una **copia de desarrollo que nunca
se registra**. El adaptador registrado deja las tres ganancias en `None` y el núcleo **rehúsa** el gas con
`CoreInvariantError` en los dos casos, medido. Seis afirmaciones en cinco archivos del árbol codifican que `GI-D3`
sigue abierta, y esta etapa las deja intactas a propósito: declararla en el adaptador registrado sería registrar una
aprobación docente inexistente.

---

## 3 · Las cuatro prohibiciones clínicas del mandato, medidas

| prohibición | hoy (sin la vía) | con la vía activada |
|---|---|---|
| **la taquipnea no depende sólo del lactato** | **FALLA** en los dos casos | **pasa** en los dos |
| **la anemia no se lee como desaturación** | pasa | pasa |
| **no hay caída sostenida durante hipoperfusión progresiva** | pasa (el lactato no baja ni un minuto) | **FALLA** en los dos casos (el **ardor ácido** baja 82 y 57 minutos) |
| **la compensación no se lee como insuficiencia respiratoria** | no hay gas que leer | **FALLA** en `57m`; en `72f` pasa por **0,38 mmHg** |

Activar la vía **arregla una prohibición y rompe una o dos**. Ése es el resultado y se publica tal cual.

### 3.1 · La taquipnea depende hoy EXCLUSIVAMENTE del lactato — medido con un pinchazo

Pinchado un exceso de lactato imposible (90 mmol/L) en el estado, **sin** la vía la frecuencia respiratoria del
núcleo lo sigue en los cuatro minutos medidos (0, 60, 120, 240) en los dos casos, y el otro canal de la frecuencia
—`W`— vale **0,0 en los 241 minutos**, así que no hay ningún otro término. **Con** la vía la frecuencia **no se mueve
ni en la última cifra** (delta exactamente 0,0), porque `respiration` no lee lactato, ni `D`, ni `W`.

Sin la vía, la frecuencia sin tratar va de 26,00 a 30,94 /min en 240 minutos (`57m`) y de 24,00 a 30,67 (`72f`), y
todo ese movimiento es lactato.

### 3.2 · Hallazgo: el ardor ácido CAE durante 82 minutos mientras el paciente empeora por todo lo demás

Con la vía activada y sin tratar, el ardor ácido de `gi_bleed_57m` va de 6,70 a **4,79** al minuto 60, toca su
**mínimo en el minuto 82** (4,6653) y sólo entonces empieza a subir; el HCO₃ sube de 17,30 a 19,21 y el pH **sube**
de 7,3696 a 7,3733, con el **pH máximo en el minuto 35**. En `gi_bleed_72f` la caída dura **57 minutos**. Mientras
tanto la entrega cae de 1,0000 a 0,8219, el déficit sube de 0 a 0,1781 y la deuda de 0 a 5,279.

**El mecanismo que la produce, nombrado y con su cifra.** `acid_burden_after_minute` es
`A' = A + k·déficit − A/τ`, con `k` = 0,16166666666666665 y `τ` = 120. El **déficit de equilibrio** —aquel en el que
la producción iguala al aclaramiento— es `A₀ / τ / k`: **0,3454** en `57m` y **0,2165** en `72f`. El curso sin tratar
lo cruza en el minuto **118** y el **74**. Por debajo de él, el aclaramiento de primer orden del ardor **de llegada**
supera a la producción del minuto, y el paciente se alcaliniza aunque empeore.

Es **exactamente el defecto estructural que la Enmienda 8 nombró para el lactato** —«el aclaramiento no sabe si el
paciente puede aclarar»— ocurriendo en el ardor ácido, que la Enmienda 8 **no** nombra. Y por eso la restricción
docente `FD-LAC-06`, escrita contra el lactato, no lo detiene.

### 3.3 · Hallazgo: recuperarse se lee como hipoventilación

Con la vía activada y 2 unidades de sangre al minuto 10 —el paciente cuyo déficit queda **abolido desde el minuto
13**—, `gi_bleed_57m` evoluciona así:

| minuto | 0 | 60 | 120 | 240 |
|---|---|---|---|---|
| PaCO₂ (mmHg) | 31,0 | 35,62 | 39,93 | **46,08** |
| frecuencia respiratoria (/min) | 26,37 | 22,95 | 20,48 | **17,74** |
| HCO₃ (mEq/L) | 17,30 | 19,93 | 21,53 | 23,10 |
| pH | 7,3696 | 7,3706 | 7,3547 | **7,3229** |

El bicarbonato se recupera, que es correcto; la PaCO₂ **sube** y el pH **baja**. En `72f` el patrón es idéntico y la
PaCO₂ llega a 44,62 — por debajo de 45 por 0,38 mmHg, de modo que su «pase» es una cuestión de umbral y no de
conducta.

**El mecanismo, nombrado.** `paco2 = resting_paco2 / ventilación`, y `resting_paco2` es la PaCO₂ que el modelo
implica a ventilación 1: la PaCO₂ de llegada por la ventilación de llegada. Vale **51,10 mmHg** en `57m` y **47,71**
en `72f`, contra la referencia común del perfil, **40,0**. Es decir, el ancla de P2K-2 **absorbe la
hiperventilación compensadora del arribo dentro del estado de reposo del paciente**, así que cuando la acidosis se
resuelve el modelo descompensa hacia una hipercapnia que es del ancla, no del paciente.

### 3.4 · Y debajo de eso: el arribo de estos dos casos está SOBREDETERMINADO

Cuatro cifras no pueden ser ciertas a la vez: la frecuencia respiratoria que el caso declara, su gas, la frecuencia
intrínseca que el candidato declara y una PaCO₂ de reposo de 40 mmHg. **Tres determinan la cuarta.** Las tres
reconciliaciones, cuantificadas y **ninguna elegida**:

| ceder… | `gi_bleed_57m` | `gi_bleed_72f` |
|---|---|---|
| …la PaCO₂ de reposo (lo que el modelo hace **hoy**) | queda en 51,10 mmHg (**+11,10**) | 47,71 (**+7,71**) |
| …la frecuencia intrínseca del caso | tendría que ser **35,73** /min (+19,73) | **33,63** (+17,63) |
| …la ganancia de ardor a pulsión | tendría que ser **0,767** (no la común 2,0), y deja la FR del modelo en 20,65 contra las 26 declaradas (**−5,35**) | **0,8685**, FR 19,39 contra 24 (**−4,61**) |

Con lo que hay hoy el desajuste del arribo es pequeño —el modelo da 26,37 contra 26,00 en `57m` y 23,13 contra 24,00
en `72f`—, y eso es lo que hace que el problema no se vea hasta que el paciente mejora. **Elegir cuál cede es una
decisión docente y aquí no se toma.**

---

## 4 · La compuerta de adecuación de la Enmienda 8: medida, no adoptada

`CoreProfile.lactate_clearance_adequacy_rule` existe desde la Enmienda 8, vale `None` y **ningún lector del núcleo la
lee**: medido por AST, sólo `derived.py` nombra el campo —y lo **declara**, no lo consulta: ninguna expresión lo
lee— y `integration.py` **no importa** `oxygen_cascade`. Declararla en un perfil hoy **no cambiaría ni una cifra**.

Para medir qué cambiaría si un lector existiera, las dos cinéticas se **reproducen fuera del núcleo** alimentadas con
la serie de déficit que el propio núcleo produjo, con **error máximo 0,0 exacto** contra el núcleo en las dos y en los
dos escenarios. La reproducción es legítima porque ni el lactato ni el ardor retroalimentan nada aguas arriba, lo que
se comprueba en vez de afirmarse.

| | `gi_bleed_57m` sin tratar | | |
|---|---|---|---|
| | 60 min | 120 min | 240 min |
| lactato sin compuerta | 4,4455 | 4,7026 | 6,1355 |
| lactato **con** compuerta | 4,4568 (+0,0113) | 4,8632 (+0,1606) | 8,1063 (**+1,9708**) |
| ardor sin compuerta | 4,7858 | 4,9716 | 8,5536 |
| ardor **con** compuerta | 7,4976 (+2,71) | 10,0558 (+5,08) | 20,1398 (+11,59) |
| HCO₃ sin compuerta | 19,21 | 19,03 | 15,45 |
| HCO₃ **con** compuerta | 16,50 | 13,94 | **3,86** |

**Lo que arregla:** la bajada más larga del ardor pasa de **82 minutos a 1** (y de 57 a 1 en `72f`). La prohibición
del punto 12 deja de incumplirse en el brazo sin tratar.

**Lo que no arregla:** el brazo tratado. El déficit se abole en el minuto 13 y desde ahí el factor vale 1, así que
la PaCO₂ del paciente que mejora sigue subiendo igual. Los dos defectos son **independientes** y piden reparaciones
distintas.

**Lo que cuesta, dicho:** sin tratar y a 240 minutos el bicarbonato llega a **3,86 mEq/L**, un valor que ninguna
revisión humana ha visto y que a 60 minutos todavía es razonable (16,50). Es justo el aviso del mandato anterior
sobre los candidatos medidos a 240 minutos, aquí medido en los tres horizontes. Y la regla es **binaria**: un
aclaramiento **parcial** bajo déficit —probablemente la fisiología más cierta— exige una magnitud que nadie ha
identificado, y esta etapa no la inventa.

**Lo que exige:** una **enmienda del núcleo**. El campo del perfil existe y no tiene lector, y extender la regla al
ardor ácido ni siquiera está en el alcance de la Enmienda 8, que nombra el lactato. **No se abre aquí**, y la razón
es medida: abrir una enmienda detiene la autoridad viva de desarrollo de presión de GI y obliga a re-ligar la
concesión de presión, la de norepinefrina y el par —la octava enmienda llevó la de presión a la **V14**—, y esta
noche corren cinco líneas sobre los mismos archivos.

### 4.1 · Una corrección de mi propia primera lectura

Escribí que en el brazo tratado la compuerta quedaba «inerte». **No lo está.** El déficit se abole en el minuto 13,
no en el 0, y los trece minutos anteriores sí la cruzan: dejan un residuo de **8,76 µmol/L**, idéntico en los dos
pacientes hasta la décima cifra. Son cinco órdenes de magnitud por debajo del decimal que el laboratorio muestra, de
modo que **no cambia ningún número que alguien lea** — que es una afirmación distinta y más estrecha, y es la que la
prueba exige ahora.

---

## 5 · La activación experimental, y por qué NO es una sustitución

`gi_acid_lactate/` une lo que estaba suelto: el mecanismo, el candidato validado y el destino. Bandera
`MRS_GI_ACID_LACTATE`, **apagada por omisión**, con tres modos (`off`, `read`, `publish`). Falla cerrado ante la
bandera apagada, ante un caso que no es uno de los dos, ante un arribo cuya PaCO₂ no es la que el caso declara y ante
un minuto que el núcleo rehúsa — cada negativa con su nombre y cada una probada sola.

Medido sobre la escritura: mueve **una sola** clave de primer nivel (`common_laboratory`), `write_problems` está
vacía, el estado heredado **no se muta** y `without_the_site` lo revierte byte a byte. El valor viaja con su
procedencia y con `is_the_patients_value = False` dentro del propio dato.

**La compuerta de fidelidad del arribo la pasa esta familia y no el asma:** la PaCO₂ publicada al minuto 0 es
**exactamente** la que el caso declara (31,0 y 33,0 mmHg, error 0,0), donde el asma se desvía +17,69 y +44,63.

### 5.1 · Las seis pruebas del punto 31: tres sí, tres no

| prueba | estado | por qué |
|---|---|---|
| el núcleo lo produce | **SÍ** | las diez del gas y los siete eslabones se leen en los dos casos; sin la vía, el núcleo rehúsa |
| sus entradas son las correctas | **SÍ** | el gas de llegada y la frecuencia intrínseca son del propio caso, y la compuerta de fidelidad lo comprueba |
| sus lectores usan ese valor | **NO** | ninguna pantalla lee la región, y cablearla cambiaría lo que ve el residente |
| el heredado dejó de gobernarlo | **NO** | `family_engine::_diagnostic` recalcula el lactato y copia el gas a pedido; el centinela publicado lleva el lactato que el residente lee de 4,4 a **99,9** |
| las consecuencias dependientes son coherentes | **SÍ** | 0 problemas de identidad y error 0,0 de la reproducción |
| el sistema falla explícitamente si el núcleo no puede producirlo | **NO** | la **capa** falla cerrado; el **encuentro** no: el laboratorio heredado sigue devolviendo su número |

`is_a_substitution()` devuelve **`False`** y lo dice con esta tabla. Una etiqueta de procedencia no es una
sustitución, y esta capa no se cuenta como una.

### 5.2 · La dependencia exacta que impide la integración

Las tres pruebas que faltan dependen de **una** cosa: el laboratorio que el residente lee sale de
`family_engine::_diagnostic`, que lo **recalcula a pedido** desde el estado oculto. Mientras eso siga así, ningún
valor del núcleo puede gobernar el laboratorio, escriba donde escriba. Resolverlo es la alternativa **(b)** de
`GI-D5` —llevar el laboratorio a `observable`—, que toca el motor sellado y exige una sucesión declarada; la
alternativa **(a)**, el destino paralelo, ya está hecha desde la Fase 10 y es la que esta capa usa. **La decisión
entre (a) bastante y (b) necesaria sigue abierta.**

### 5.3 · Por qué la frecuencia respiratoria **tampoco** se transfiere, medido

`respiratory_rate` sí vive en `observable`, sí lo muestra la pantalla y sí lo produce el núcleo: es el dominio del
laboratorio que **no** está bloqueado por `GI-D5`. Y aun así esta etapa no lo transfiere, por una razón medida al
**mismo minuto** en el que el centinela ya publicado comparó tratado contra el reloj solo (el 45):

| al minuto 45 | sin tratar / reloj solo | tratado | separación |
|---|---|---|---|
| **motor heredado** (citado, §5.3 de la atribución) | **28** /min | **21** /min | **7,00** |
| núcleo, sin la vía ácido-base (hoy) | 26,07 | 26,01 | **0,065** |
| núcleo, sin la vía (`72f`) | 24,10 | 24,01 | **0,087** |
| núcleo, **con** la vía (`57m`) | 24,27 | 23,72 | 0,550 |
| núcleo, **con** la vía (`72f`) | 21,81 | 21,18 | 0,631 |

Transferir el dominio **hoy** cambiaría una señal terapéutica de 7 /min por una de 0,065 —**110 veces más pequeña**,
y 80 veces en `72f`—, y con la vía declarada la señal crece pero la frecuencia del paciente **que sigue sangrando
baja** por debajo de la de llegada (26,37 → 24,27), que es peor. Las dos opciones empeoran lo que el residente ve.

Es, además, el argumento decisivo contra transferir la frecuencia antes de resolver `GI-D3`: **sin la vía, la
frecuencia que vería el residente dependería exclusivamente del lactato**, que es justo lo que el punto 13 prohíbe.
Transferir el dominio instalaría la conducta prohibida en la pantalla.

### 5.4 · La guarda que este trabajo hizo fallar, y lo que costó arreglarla bien

`test_laboratory_write_site.py::test_d4` barre el árbol por AST y exige que **nadie** importe `laboratory_site` ni
nombre su clave de región. La activación de esta etapa lo hace a propósito, así que la guarda **falló**, que es lo
correcto: estaba haciendo su trabajo.

La afirmación real de esa guarda es «ningún lector **de la aplicación**», y `gi_acid_lactate` es un paquete de sólo
desarrollo que nada fuera del código de prueba alcanza. Así que la exención es cierta, pero no se regaló:

* se **lee** de `test_shadow_core_isolation.DEVELOPMENT_ONLY_PACKAGES`, la única declaración de esa clase, en vez de
  abrir en esta guarda una segunda lista que podría desviarse de ella;
* **cuesta** una comprobación nueva dentro de la misma guarda: ningún archivo que no sea de prueba importa un paquete
  exento;
* y esa comprobación **muerde**, medido: un solo archivo en la raíz con `import gi_acid_lactate` la hace fallar, y
  retirarlo la devuelve a verde. No es una exención que pase sin medir, que es el defecto que `TD-1062` encontró en
  esta misma guarda y `TD-446` en el paquete curricular.

---

## 6 · Los controles negativos

| control | qué mide | resultado |
|---|---|---|
| **producción apagada** (`debt_to_lactate_gain = 0`) | atribuye el lactato a la deuda | la separación tratado / sin tratar pasa a **exactamente 0,0** en los tres horizontes; viva, no es 0 |
| **producción de ardor apagada** (`deficit_to_acid_gain = 0`) | atribuye la producción de ardor al déficit del minuto | **0** minutos que suben de 240; viva, sí suben |
| **lactato pinchado** (90 mmol/L en el estado) | la prohibición del punto 13, directa | sin la vía, la FR lo sigue en **4 de 4** minutos; con la vía, en **0 de 4** y el delta es 0,0 exacto |
| **hemoglobina pinchada** (0,9 g/dL en el estado) | anemia ≠ desaturación | el contenido arterial baja, la SpO₂ **no se mueve** en los tres minutos medidos |

Y, sin pinchar nada: en 240 minutos sin tratar la hemoglobina cae de 6,7 a 6,40 (`57m`) y de 6,4 a 6,11 (`72f`), el
contenido arterial de 1,0000 a 0,9553, y la **SpO₂ tiene un solo valor en los 241 minutos** (97,0 y 96,0).

---

## 7 · Lo que esta etapa NO demuestra

* No demuestra que una hemorragia digestiva produzca ácido por el mismo acoplamiento déficit → ácido que un infarto:
  eso es `GI-D3` y sigue abierto.
* No demuestra que la cinética del lactato del núcleo sea la correcta: eso es `GI-D4`, cuya premisa publicada ya
  estaba medida como falsa (la producción lee la **deuda**, un *stock*, no el déficit de entrega).
* No elige la severidad de llegada de ninguno de los dos casos.
* No mide la mecánica ni el trabajo respiratorio: el canal común existe, vale 0 en esta familia y el perfil no
  declara ninguno de sus dos lectores.
* No mide el gas del motor heredado como si evolucionara: `family_engine::_diagnostic` **copia** el dato de llegada
  de la investigación, que no cambia en el encuentro.
* No hay revisión docente de nada de esto.

## 8 · Punto exacto de reanudación

1. **Decidir entre las tres reconciliaciones del arribo sobredeterminado** (§3.4). Es la única de las dos conductas
   que **no** se arregla con una regla sin magnitud, y bloquea la cuarta prohibición del mandato.
2. **Enmienda 9 del núcleo**: un lector de `lactate_clearance_adequacy_rule` en `derived.lactate_after_minute` y su
   extensión al ardor ácido, con el coste de §4 medido y la re-ligación de las tres concesiones presupuestada.
3. **`GI-D5` alternativa (b)**: sin ella ningún valor de laboratorio del núcleo puede gobernar nada.
4. Sólo después, declarar la vía en el adaptador registrado —que es `GI-D3`— tiene sentido clínico.
