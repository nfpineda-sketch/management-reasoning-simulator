# La hemorragia digestiva como primera familia sostenida por el núcleo común: los nueve dominios, medidos

**Encargo que lo autoriza:** punto 6 del mandato del 2026-12-29 — «Trabaja hacia la **hemorragia digestiva como
primera familia sostenida integralmente por el núcleo común**. … **Para cada dominio, completa el itinerario hasta
su transferencia efectiva o deja identificado el impedimento concreto.** Prepara un **paquete docente único de
trayectorias representativas** … **en lugar de revisarlas una por una durante el desarrollo**» — y los cinco
indicadores del punto 1, con su límite: «**No optimices artificialmente los porcentajes de integración.**»

**Qué es esta etapa.** **Medición y arquitectura, no fisiología.** Dice, con números, dónde está cada uno de los
nueve dominios y qué lo bloquea exactamente.

**Qué NO hace.** No transfiere ninguna autoridad, no abre ninguna concesión, no toca ninguna bandera
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no escribe fisiología, no elige ni calibra ningún parámetro, no
cambia lo que ve el residente, no cablea el paquete docente a ninguna pantalla, no llama a ninguna IA, no toca la
red y no inicia el piloto. No edita `clinical_core/`, el lector, `validation/`, los baselines, `clinical_cases.py`,
`app.py`, `perfusion_view/`, las concesiones, las instantáneas ni ningún registro sellado.

---

## 0. Lo que esta medición cambia, en cinco frases

1. **Ningún paciente está sostenido por el núcleo**, y el porcentaje honesto tiene dos cifras: **0 de 17** campos en
   la configuración por omisión y **3 de 17** bajo la concesión de desarrollo publicada, sólo en los minutos que la
   autoridad comprometió.
2. **El obstáculo mayor no es clínico ni de certificación: es que no hay dónde escribir.** Cinco de los nueve
   dominios no tienen hoy **ningún sitio** donde un valor del núcleo pueda aterrizar.
3. **El equilibrio ácido-base de esta familia no existe en ninguno de los dos motores**: el heredado devuelve el gas
   que el caso declara, **idéntico en los 117 minutos medidos de los ocho brazos**, y el núcleo **se niega** a
   calcularlo porque el perfil de la familia no declara la física.
4. **La hemoglobina es la divergencia más grande de las nueve y nadie la había medido**: un orden de magnitud.
5. **Cinco de las seis decisiones clínicas de GI están «resueltas experimentalmente» en arneses `test_*`** que el
   tiempo de ejecución no alcanza. Es la capa transitoria más importante y la menos visible.

---

## 1. La matriz: nueve dominios por ocho pasos

`o` cumplido · `x` no cumplido · `-` no medible en ese dominio. El orden de los pasos es el del punto 7 del mandato
anterior y no se renumera.

| dominio | 1 fuente | 2 núcleo | 3 llegada | 4 intervención | 5 consistencia | 6 la app lo lee | 7 sin doble autoridad | 8 retiro |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| presión arterial | o | o | o | o | − | **o** | o | x |
| perfusión y relleno capilar | o | o | o | o | − | x | o | x |
| frecuencia cardíaca | o | o | o | o | − | x | o | x |
| volumen y hemoglobina | o | o | o | − | − | x | o | x |
| lactato | o | o | o | o | − | x | o | x |
| respiración y equilibrio ácido-base | o | **x** | o | o | − | x | o | x |
| consciencia | o | o | o | o | − | x | o | x |
| control definitivo de la fuente | o | **x** | − | − | − | x | o | x |
| deterioro, recuperación y recaída | o | **x** | − | − | − | x | o | x |

**El paso 5 está en `−` en los nueve a propósito.** Los once invariantes de coherencia ya publicados dan 0
violaciones sobre las veinte trayectorias de la etapa 3B y **no se vuelven a correr aquí**. Lo que esta capa mide de
ese paso es la **cobertura**, que es otra pregunta, y el hallazgo es que **la frecuencia cardíaca y el equilibrio
ácido-base no tienen ningún invariante propio**: su paso 5 no lo mide nada.

**El paso 8 está en `x` en los nueve, y la cuenta es 0 de 9.** Ningún mecanismo heredado de esta familia se ha
retirado. Ni siquiera el de la presión: la autoridad **escribe encima** del refresco del motor, no lo sustituye, y
por eso un encuentro sin autoridad vuelve a ver el mecanismo heredado entero.

### El impedimento concreto de cada dominio

«Concreto» quiere decir **comprobable**: un módulo, una bandera, una excepción, una cifra. «Falta validación
clínica» no aparece aquí sin su objeto nombrado.

| dominio | paso donde se detiene | impedimento concreto | de quién es |
|---|---|---|---|
| **presión arterial** | 6 | es el único transferido, y sólo en desarrollo, sólo en los dos casos de GI, sólo sobre `sbp`/`dbp`/`map`, bajo `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V11` y sólo en los minutos comprometidos | **aprobación docente** (ampliar el alcance) |
| **perfusión y relleno capilar** | 6 | falta la concesión que nombre el dominio; antes, la certificación del linaje (`PHASE2_AMENDMENT_7` está en `CANDIDATE`) | **aprobación docente** + certificación técnica |
| **frecuencia cardíaca** | 6 | lo mismo; y el arribo exacto que lo califica es **en GI**: en el banco falla con un salto de hasta **−52,00 /min** | **aprobación docente** |
| **volumen y hemoglobina** | 6 | **no hay dónde escribirlo**: `hemoglobin_g_dl` no está en `state["observable"]`; `family_engine::_diagnostic` lo recalcula a pedido desde el estado oculto | **decisión arquitectónica** |
| **lactato** | 6 | lo mismo: `lactate_mmol_l` tampoco está en `observable` | **decisión arquitectónica** |
| **respiración y equilibrio ácido-base** | **2** | el núcleo **se niega**: `CoreInvariantError: the acid-base physiology is off in this profile (P2K-2 gains undeclared)`; el perfil de la familia declara `acid_base_active = False` | **aprobación docente** (declarar las ganancias) |
| **consciencia** | 6 | falta la concesión; y la paciente de 72 años **no mueve ninguna de las tres lecturas** en 60 minutos | **aprobación docente** |
| **control definitivo de la fuente** | **2** | el núcleo certificado no tiene mecanismo: los cinco desenlaces viven en `phase6_mechanisms.obstructed_source`, paquete de sólo desarrollo que el tiempo de ejecución **no alcanza**, detrás de `MRS_PHASE5_GI_SOURCE_CONTROL`, apagada por omisión | **decisión arquitectónica** |
| **deterioro, recuperación y recaída** | **2** | el deterioro sí es la integración misma; la **recuperación y la recaída no están implementadas**, y una carga reversible exigiría una constante de tiempo que el núcleo no declara | **código** |

**Las cuatro clases no se mezclan.** Certificación técnica sobre candidato inmutable **no es una decisión**;
aprobación clínica o docente lo es; decisión arquitectónica es una tercera cosa; y código es lo que alguien tiene
que escribir. Repartidos: **aprobación docente** 5 (presión, relleno, frecuencia, ácido-base, consciencia),
**arquitectura** 3 (hemoglobina, lactato, control de la fuente), **código** 1 (recuperación y recaída).

---

## 2. El orden de transferencia, derivado y con su control

### Las cinco compuertas, todas medidas

| # | compuerta | qué se mide exactamente |
|---|---|---|
| 1 | el núcleo **produce** el dominio para esta familia | se invoca y, si se niega, se anota la excepción |
| 2 | el **arribo** sale exacto | el valor del núcleo y el que el caso declara, **redondeados como la pantalla los muestra** |
| 3 | el movimiento es el **mecanismo de la enfermedad** | la familia se corre con los escritores de su adaptador y **sin ninguno** |
| 4 | el residente **vería moverse** el valor | cuántos de los 120 minutos el valor mostrado difiere del mostrado al llegar |
| 5 | existe un **sitio donde escribirlo** | si el campo vive en `state["observable"]`, que es lo único que una autoridad sabe escribir |

**El coste de censo ordena dentro de las que las cumplen y nunca por encima de ellas.** La prueba de que es así:
**la presión es el dominio más caro de los nueve —115 sitios de lectura— y es el único transferido.**

### El criterio elige a la presión, que es el control

| dominio | 1 núcleo | 2 llegada GI | 2' llegada banco | 3 enfermedad | 4 visible (60 / 120 min) | 5 dónde escribir | censo |
|---|:-:|:-:|:-:|:-:|---|:-:|---:|
| **presión** *(control)* | ✓ | ✓ | ✓ | ✓ | 59 / **119** | ✓ | 115 |
| relleno capilar | ✓ | ✓ | ✓ | ✓ | 56 / **116** | ✓ | 51 |
| frecuencia cardíaca | ✓ | ✓ | **✗** (−52,00) | ✓ | 54 / **114** | ✓ | 44 |
| hemoglobina | ✓ | ✓ | n/a | ✓ | **0** / 37 · 35 | **✗** | 7 |
| lactato | ✓ | ✓ | ✓ | ✓ | **0** / 58 | **✗** | 10 |
| ácido-base | **✗** | ✓ *(sólo la FR)* | ✗ | ✓ | **0** / 31 · 40 | **✗** | 43 |
| consciencia | ✓ | ✓ | ✗ (+1,00) | ✓ *(57 m)* · ✗ *(72 f)* | 30 · **0** / 90 · 57 | ✓ | 67 |
| control de la fuente | ✗ | n/a | n/a | ✗ | 0 / 0 | ✗ | 11 |
| recuperación y recaída | ✗ | n/a | n/a | ✗ | 0 / 0 | ✗ | 5 |

**El control pasa las cinco compuertas en los dos alcances.** Si no las pasara, el criterio no serviría para elegir
a nadie.

### Los dos órdenes, que no se mezclan

La concesión que existe nombra **dos casos de una familia**, así que el alcance natural de la siguiente
transferencia es el mismo. Por eso el orden recomendado usa la compuerta del arribo **de los dos casos de GI**, y el
del banco entero se publica al lado porque califica otra cosa.

| alcance | dominios que califican, por coste ascendente |
|---|---|
| **esta familia** | **frecuencia cardíaca (44) → relleno capilar (51) → consciencia (67)** |
| el banco entero | **relleno capilar (51)**, y ninguno más |

**Qué va después del relleno capilar, con números.** El relleno va primero porque el mandato aprobó priorizarlo y su
plomería ya está hecha. Con el mismo criterio, **el siguiente es la frecuencia cardíaca**: califica las cinco
compuertas en GI, su valor se mueve visiblemente en **114 de los 120 minutos** en los dos pacientes, tiene **dónde
escribirse** y su censo es **44 sitios**, siete menos que el del relleno. Después, **la consciencia** (67 sitios),
que califica en GI pero cuyo movimiento en la paciente de 72 años es **cero en 60 minutos** y aparece sólo a los
120.

**Y la advertencia que impide leer mal ese resultado.** La frecuencia cardíaca **no es promovible por declaración en
el banco** —eso está cerrado y medido: 0 de 2 501 combinaciones alcanzan la observada y el supremo queda 11,5 /min
por debajo—. Lo que esta capa mide es otra cosa: en los dos casos de GI el núcleo **arranca en 124,0 y 112,0
/min**, exactos, porque **copia el ancla que el caso declara**. Medido moviendo el ancla: el arribo la sigue uno a
uno. Las dos afirmaciones son ciertas y no se contradicen, porque la compuerta del arribo afirma **«el residente no
ve saltar el número al cambiar de motor»** y no «el mecanismo reproduce al paciente». Cinco dominios arrancan
copiando, la presión entre ellos.

---

## 3. Qué significaría «sostenida íntegramente por el núcleo», medido

**El denominador es lo que el residente ve**, no lo que el núcleo calcula: contar sobre las cantidades del núcleo
daría un porcentaje más alto y mediría otra cosa. Son **17 campos**: once del panel de constantes, uno del examen y
de la actualización clínica, y cinco del laboratorio.

Los dos campos que **ningún dominio de los nueve reclama** —la saturación y el soporte respiratorio— se cuentan en
el **denominador** y nunca en el numerador. Dejarlos fuera subiría el porcentaje sin que nada cambiara para el
paciente.

| etapa | qué añade | campos del núcleo | fracción |
|---|---|---:|---|
| **hoy, por omisión** | nada | **0** | **0 / 17** |
| **hoy, bajo la concesión de desarrollo** | `sbp` · `dbp` · `map`, y sólo en los minutos comprometidos | 3 | **3 / 17** (17,6 %) |
| 1 · frecuencia cardíaca | `hr` | 4 | 4 / 17 (23,5 %) |
| 2 · relleno capilar | `crt` · `extremities` · `peripheral_perfusion` | 7 | 7 / 17 (41,2 %) |
| 3 · consciencia | `mental_status` | 8 | **8 / 17 (47,1 %)** |

**Al final del orden recomendado, nueve de los diecisiete campos siguen viniendo del motor heredado**:
`hemoglobin_g_dl`, `lactate_mmol_l`, `ph`, `pco2_mm_hg`, `bicarbonate_mmol_l`, `respiratory_rate`,
`work_of_breathing`, `spo2` y `respiratory_support`. **El 47,1 % no es un paso hacia el 100 %: es el techo de este
orden**, y lo que falta para pasar de ahí son las tres cosas del apartado 5 y no más trabajo del mismo tipo.

**Un dominio del mandato que la medición parte en dos.** «Respiración y equilibrio ácido-base» es **un** dominio en
el punto 6 y son **dos** cosas medidas: la **frecuencia respiratoria** la calcula el núcleo, se publica en `Derived`,
llega exacta, se mueve por la enfermedad y **tiene dónde escribirse**; la **PaCO2 y el pH** no se pueden calcular en
esta familia. Si se partiera, la frecuencia respiratoria calificaría y el techo pasaría de **8 / 17 a 9 / 17
(52,9 %)**. Los nueve dominios **no se renumeran**: queda dicho aparte.

### Las dependencias restantes del motor heredado, una por una

Se cuentan **tres cosas distintas que no se suman**: los sitios de lectura que el censo ve, los que un encuentro
**ejecuta de verdad** (perfilados en una sola pasada sobre un encuentro real con una transfusión y tres exámenes), y
los **mecanismos** que tendrían que retirarse.

| dominio | sitios del censo | módulos | lecturas | sitios que un encuentro ejecuta | de ésos, sellados |
|---|---:|---:|---:|---:|---:|
| presión arterial | **115** | 56 | 412 | 8 | 7 |
| consciencia | 67 | 36 | 127 | 6 | **6 (todos)** |
| perfusión y relleno capilar | 51 | 27 | 154 | 6 | 5 |
| frecuencia cardíaca | 44 | 27 | 81 | 3 | 2 |
| respiración y ácido-base | 43 | 22 | 118 | 4 | **4 (todos)** |
| control de la fuente | 11 | 5 | 18 | 4 | **4 (todos)** |
| lactato | 10 | 8 | 11 | **0** | no medible |
| volumen y hemoglobina | 7 | 6 | 10 | 1 | **1 (todos)** |
| deterioro, recuperación y recaída | 5 | 2 | 10 | 2 | **2 (todos)** |

La unión de los nueve son **14 sitios distintos**, de los que **12** están en módulos sellados.

**Por qué el relleno sale en 51 y no en los 44 publicados.** `TD-649` censó **un** campo, `crt`. El dominio del
mandato es «perfusión **y** relleno capilar», así que aquí se censan los **tres** campos que el residente ve de él
—`crt`, `peripheral_perfusion` y `extremities`—. Las dos cifras son correctas y miden cosas distintas; la publicada
no se toca. Lo mismo vale para la respiración, que aquí son cuatro campos, y para el control de la fuente y la
recaída, que comparten `hemostasis_relief`: por eso sus filas no se suman entre sí.

**El hallazgo que esto produce.** En **cinco** de los nueve dominios, **todos** los sitios de lectura que un
encuentro real ejecuta están en módulos **sellados** por el congelamiento de la Fase 2. Los tres dominios con al
menos un lector ejecutado no sellado son la presión, el relleno y la frecuencia cardíaca —y la presión es
exactamente el que se transfirió—. No es casualidad: es la misma medición que `TD-649` hizo para el relleno,
extendida a los nueve.

**Y el caso del lactato, que se declara en lugar de redondearse.** El encuentro perfilado ejecuta **cero** sitios
del dominio del lactato: el laboratorio sólo se recalcula cuando alguien pide el examen, y en la pasada de perfilado
los sitios que leen `lactate_mmol_l` no llegaron a correr. «Todos sellados» de un conjunto vacío sería cierto y
engañoso a la vez, así que esta fila dice **no medible** y no «todos».

**Y por qué eso no bloquea tanto como parece.** Por la ruta de escritura esos lectores sellados reciben el número
**sin que haya que editar nada**: el motor vuelve a leer el campo vivo que la autoridad escribió. Lo que sí bloquea
es el apartado siguiente.

---

## 4. El hallazgo que decide cinco dominios: no hay dónde escribir

El único mecanismo de escritura que existe —`runtime_authority.AuthoritySite._reassertion`, el de la autoridad viva
de desarrollo de presión— **escribe `state["observable"]` y nada más**, y comprueba que el conjunto de campos
movidos esté contenido en su dominio (`AUTHORITY_DOMAIN = ("sbp", "dbp", "map")`).

Un encuentro de hemorragia digestiva tiene, cinco minutos después de llegar, **19 campos** en `state["observable"]`.
**El laboratorio no está entre ellos.** `family_engine::_diagnostic` recalcula la hemoglobina, el lactato y el gas
**cada vez que alguien pide el examen**, desde el estado oculto de la familia.

| dominio | campos en `observable` | campos que se recalculan a pedido | ¿hay dónde escribir? |
|---|---|---|:-:|
| presión arterial | `sbp` · `dbp` · `map` | — | **sí** |
| perfusión y relleno | `crt` · `extremities` · `peripheral_perfusion` | — | **sí** |
| frecuencia cardíaca | `hr` | — | **sí** |
| consciencia | `mental_status` | — | **sí** |
| volumen y hemoglobina | — | `hemoglobin_g_dl` | **no** |
| lactato | — | `lactate_mmol_l` | **no** |
| respiración y ácido-base | `respiratory_rate` | `ph` · `pco2_mm_hg` · `bicarbonate_mmol_l` | **no** |
| control de la fuente | — | `endoscopy_at` *(y `hemostasis_relief`, en el estado oculto)* | **no** |
| deterioro, recuperación, recaída | — | `hemostasis_relief` · `perfusion_recovered_min` *(estado oculto)* | **no** |

**Por qué importa más que el coste.** La hemoglobina (7 sitios) y el lactato (10) son, de lejos, los dominios más
**baratos** de enrutar de los nueve. Y son **intransferibles hoy**, no por caros sino porque **el valor no tiene
dónde aterrizar**. Un censo barato con un destino inexistente no es una oportunidad.

Esta medición se hizo **con el motor corriendo cinco minutos y no en la llegada**: varios campos —`map`,
`respiratory_support`, el alivio de la hemostasia— no existen en el minuto cero. Medirlo en la llegada habría dicho
«en ninguna parte» de campos que sí tienen sitio, y habría hecho fallar al propio control de la presión.

---

## 5. Los tres hallazgos clínicos nuevos

### 5.1 El equilibrio ácido-base no existe en ninguno de los dos motores

Medido sobre los **ocho** encuentros reales (dos pacientes × cuatro brazos), con la gasometría venosa pedida de
verdad cada veinte minutos durante dos horas:

| | lecturas | valores distintos | primera → última |
|---|---:|---:|---|
| **pH** *(57 m, sin tratar)* | 117 | **1** | 7,33 → 7,33 |
| **PaCO2** | 117 | **1** | 38 → 38 |
| **bicarbonato** | 117 | **1** | 19,4 → 19,4 |
| lactato *(control)* | 119 | 6 | 4,4 → 5,1 |
| hemoglobina *(control)* | 118 | 6 | 6,7 → 5,7 |

En **las ocho corridas** el gas tiene **un solo valor**: el que el caso declara. La causa está en el motor y es
explícita: `respiratory_failure = state["engine_family"] in {"asthma", "opioid"}`. **La hemorragia digestiva no es
una de las dos.** El lactato y la hemoglobina del mismo encuentro sí se mueven, que es el control sin el cual este
hallazgo sería del arnés y no del motor.

Y el núcleo, por su parte, **se niega**: `CoreInvariantError: the acid-base physiology is off in this profile
(P2K-2 gains undeclared)`. De modo que un paciente con un lactato que sube de 4,4 a 5,3 mmol/L y una sistólica que
cae de 87 a 67 mmHg tiene un **pH inmóvil en 7,33** durante dos horas, y lo que falta no es elegir un motor:
**ninguno de los dos produce esta parte del paciente**.

> **Sobre la línea respiratoria y su aviso de corrección.** El encargo advierte que los expedientes respiratorios
> leyeron un artefacto como fisiología. Medido aquí, el artefacto es localizable con precisión: con la mecánica
> respiratoria encendida, `respiration()` usa como referencia `profile.paco2_reference_mmhg` —40 mmHg,
> `PROVISIONAL`— y **no lee la PaCO2 que el caso declara**. En las dos asmas eso produce un arribo publicado de
> **95,62** y **48,69** mmHg frente a los **51** y **31** que los casos declaran: saltos de **+44,6** y **+17,7**.
> En las otras trece de las quince el arribo sale exacto, opioide incluido, porque su eficiencia mecánica de
> llegada sí reproduce su gas. Así que la PaCO2 de 105,69 mmHg que se publicó como «insuficiencia respiratoria
> hipercápnica coherente» es **40 dividido por la ventilación de llegada del asma**, no una lectura del paciente
> autorizado. Esta capa lo **declara y no lo repara**: el candidato no se abre y `runtime_respiratory_view` no se
> toca.
>
> **Con la precisión que merece:** lo medido aquí es el **arribo** —los 95,62 mmHg son 40 dividido por la eficiencia
> mecánica de llegada del asma (`0,41830065 = 40 / 95,625`), con la razón de frecuencias en 16/16 = 1—. Los 105,69
> publicados son ese arribo **más** la progresión por agotamiento, de modo que la progresión puede ser correcta y el
> número del que parte no serlo. Qué parte del expediente respiratorio se sostiene y qué parte no es trabajo de esa
> línea, no de ésta.

### 5.2 La hemoglobina: un orden de magnitud, no un coeficiente

| brazo | **sala** Δ Hb a 120 min | **núcleo** Δ Hb a 120 min |
|---|---:|---:|
| sin tratar | **−1,0 g/dL** | **−0,10 g/dL** |
| 1 unidad de glóbulos | *(no medida en la sala)* | **+0,94** |
| 2 unidades | **+0,1** | **+1,77** |
| 4 unidades | **+1,3** | **+3,06** |

Los dos pacientes dan exactamente lo mismo, que es la firma de un mecanismo común y no de un ajuste por caso
(57 m: 6,7 → 5,7 en la sala, 6,7 → 6,605 en el núcleo; 72 f: 6,4 → 5,4 y 6,4 → 6,309).

**Y la razón está declarada en el núcleo, no es un defecto.** `clinical_core.derived.blood_haemoglobin` modela la
hemoglobina como una **concentración**: perder sangre entera se lleva contenido y volumen en la misma proporción y
**deja la concentración donde estaba**; lo único que la baja es el relleno de plasma, que es lento. De modo que **la
caída de la hemoglobina en las dos primeras horas depende enteramente de la constante del relleno de plasma**, que
es una magnitud provisional. Eso es una decisión clínica y va al paquete docente.

En el otro sentido el reparto se invierte: el núcleo sube la hemoglobina **≈ 0,94 g/dL por unidad** y la sala
**≈ 0,05** (0,1 g/dL por dos unidades). Los dos no pueden ser correctos, y cuál lo es **no se decide aquí**: no hay
en el repositorio un ancla publicada de g/dL por unidad, y ponerla sería escribir fisiología.

### 5.3 El lactato del núcleo es invisible a sesenta minutos

A los 60 minutos el lactato del núcleo se mueve **+0,0455 mmol/L** en los dos pacientes: redondeado al decimal que
el laboratorio muestra, **4,4 → 4,4**. **Cero** de los sesenta minutos cambian el número que el residente lee. A los
120 llega a 4,7 y cambia en 58 minutos. La sala, en cambio, lo mueve de 4,4 a 5,1 en el mismo encuentro. **Es el
mismo tipo de hallazgo que el de la hemoglobina, en la otra dirección**, y el horizonte decide cuál de los dos
relatos se cuenta: por eso las dos cifras —60 y 120 minutos— van siempre juntas en este documento.

---

## 6. El paquete docente único

Está **agrupado por la decisión que cada trayectoria permite resolver**, y no por dominio. Agrupar por dominio
reproduce justo lo que el mandato pide evitar: una misma trayectoria contesta a varias decisiones y una misma
decisión necesita varias trayectorias.

> **NINGUNA PERSONA DOCENTE HA REVISADO NINGUNA DE ESTAS TRAYECTORIAS.** El paquete **no está cableado a ninguna
> pantalla** y esta capa no lo cablea.

| grupo | resuelve | trayectorias | la pregunta única |
|---|---|---|---|
| **A · la gravedad que se lee del laboratorio** | `GI-D1` · `GI-D2` · `GI-D4` · `C-D0` | 6: los dos pacientes × sin tratar, 2 unidades, 4 unidades | ¿cuánto debe bajar la hemoglobina en dos horas de hemorragia activa no tratada, y cuánto debe subirla una unidad? |
| **B · el equilibrio ácido-base, que hoy no existe** | `GI-D3` · `C-D2` · `C-D3` | 2: los dos pacientes sin tratar, con el gas pedido cada 20 min | ¿se declaran las ganancias ácido-base para esta familia —y entonces el pH se mueve con el lactato— o se declara la limitación de que no enseña gasometría? |
| **C · la consciencia, con las tres lecturas a la vista** | `C-D4` · `C-L1` · `TR-2` | 4: los dos pacientes × sin tratar y vasopresor solo | ¿qué lectura del estado mental lee el encuentro, y qué pasa con ella bajo soporte vasoconstrictor? |
| **D · la perfusión y el gasto** | `C-D5` · `TR-3` | 4: los dos pacientes × 2 unidades y vasopresor solo | ¿se corrige la respuesta del **gasto** a precarga frente a poscarga, o se escala la ganancia del relleno —que C-D5 descarta—? |
| **E · el control de la fuente y lo que viene después** | `C-D6` · `C-D7` | los cinco desenlaces ya implementados fuera del alcance del tiempo de ejecución | ¿se cablea el rediseño, y se revisa antes la puerta de gastroenterología? |
| **F · lo que es arquitectura y aun así hay que decidirlo** | `GI-D5` · `TR-1` · `C-D8` | ninguna: se deciden sobre la medición | ¿se añade un sitio de escritura para los valores de laboratorio, o los tres dominios de laboratorio quedan declarados no transferibles en esta etapa? |
| **G · la frecuencia cardíaca, el siguiente del orden** | `C-D1` | 6: los dos pacientes × sin tratar, 2 unidades, 4 unidades | ¿se aprueba la deuda de llegada, sabiendo que el núcleo arranca **copiando** el ancla del caso y que al transfundir **no baja** la frecuencia como la sala la baja? |

**Las trayectorias son ocho encuentros reales** (dos pacientes × cuatro brazos, 120 minutos cada uno, con la sombra
encendida y los exámenes pedidos de verdad), reutilizados entre grupos. Los brazos son **los cuatro ya publicados**
del itinerario del relleno —sin tratar, 2 unidades, 4 unidades, norepinefrina sola—, no otros: comparar dos dominios
sobre brazos distintos no compara nada.

**Una advertencia que el paquete lleva dentro.** El adaptador registrado de la familia mapea `fluid`, `blood`,
`oxygen` y `ppi`, y **no mapea la norepinefrina** (declara el hueco: `no core intervention for this order type
yet`). En el brazo con vasopresor, por tanto, **los dos motores no están tratando al mismo paciente con lo mismo**:
la divergencia de ese brazo mide una intervención ausente en un motor y presente en el otro, no un desacuerdo de
fisiología. Tampoco mapea el procedimiento endoscópico.

### Las cinco decisiones que esta medición añade

| id | qué se decide |
|---|---|
| **`GI-D1`** | la caída de la hemoglobina: 1,0 g/dL en la sala contra 0,10 en el núcleo, en dos horas sin tratar |
| **`GI-D2`** | la ganancia por unidad de glóbulos: ≈ 0,94 g/dL en el núcleo contra ≈ 0,05 en la sala |
| **`GI-D3`** | si se declaran las ganancias ácido-base de esta familia, o se declara la limitación |
| **`GI-D4`** | si el lactato del núcleo es demasiado lento (+0,05 mmol/L en 60 min) o el de la sala demasiado rápido (+0,7) |
| **`GI-D5`** | dónde aterriza un valor de laboratorio del núcleo: es arquitectura, y condiciona a tres dominios a la vez |

---

## 7. Las capas transitorias, con su destino y su criterio verificable de retiro

El punto 7 del mandato anterior exige que **toda capa transitoria tenga un mecanismo de destino y un criterio
verificable de retiro**. Inventario de las diez que hoy existen para esta familia. **Sólo una tenía su criterio
escrito en el repositorio antes de esta medición**; los demás se escriben aquí.

| capa | interruptor | mecanismo de destino | criterio verificable de retiro |
|---|---|---|---|
| `physiology_view` *(presión)* | `MRS_PHASE4_PRESSURE_VIEW` | desaparece cuando el dominio es del núcleo y ninguna pantalla conserva la ruta heredada | `UNROUTED_DOMAIN_READERS_REMAIN` es `False`, `COMMON_VIEW_READERS` cubre todos los lectores enrutados, y el número mostrado es el mismo en todos los minutos de los brazos declarados con la vista puesta y quitada |
| `perfusion_view` *(relleno)* | `MRS_PHASE8_PERFUSION_VIEW` | la misma | **ya escrito**: `perfusion_view.RETIREMENT_CONDITION`, con sus dos igualdades |
| `observable_view` *(estado mental)* | ninguno propio | se retira con `C-D4`, cuando el encuentro lea **una** sola lectura | `live_field_mapping_blockers` es el conjunto vacío y una sola lectura queda declarada como la del encuentro, con las otras dos conservadas en el registro |
| `runtime_pressure_snapshot` y las concesiones V1..V11 | la concesión versionada | una calibración clínica aprobada **dentro del perfil del núcleo** | el perfil comprometido produce los mismos números que la instantánea en los dos casos y todos los minutos, de modo que `apply_profile` sea la identidad; y una decisión docente declara la calibración aprobada |
| `runtime_tone_support` | ningún adaptador registrado lo declara | el escritor propio de la Enmienda 3, declarado por el adaptador | el adaptador registrado declara el escritor del núcleo y la subclase queda sin lectores: **0** importaciones desde cualquier módulo que el tiempo de ejecución alcance |
| `runtime_respiratory_view` | ninguno: **el tiempo de ejecución no lo alcanza** | la vista `Derived` lleva la PaCO2 y el pH, lo que exige una Enmienda | `Derived` publica `paco2` y `ph`, la Enmienda que los añade está **CERTIFICADA**, y esta capa queda sin lectores |
| `phase6_mechanisms` *(once mecanismos)* | uno por mecanismo, todos apagados | una Enmienda del núcleo por mecanismo promovido | el mecanismo está dentro de una Enmienda **CERTIFICADA**, el perfil de la familia lo declara, y la reversión de sus inserciones se prueba byte a byte, como ya se hace con las Enmiendas 6 y 7 |
| `phase5_families` | paquete de sólo desarrollo | un adaptador registrado por familia | la familia tiene adaptador registrado con `live` declarado y el estudio queda sin lectores fuera de las pruebas |
| **la configuración de estudio de la llegada declarada** | **ninguno: son módulos `test_*`** | el perfil y las anclas del **adaptador registrado** | el adaptador registrado produce, para los dos casos, la misma llegada y la misma cinética que la configuración de estudio —de modo que el estudio pueda construir su perfil **llamando al adaptador** y no declarando campos—; y una decisión docente aprueba la posición dentro de la región candidata |
| `gi_pilot` y `gi_pilot_ui` | `MRS_PHASE3_GI_PILOT` | **ninguno declarado**: el piloto está **pospuesto**, no en curso | no corresponde: no es una capa de tránsito hacia el núcleo sino un entorno de evaluación. Se incluye para que el inventario no parezca incompleto |

**La capa transitoria más importante es la menos visible.** Cinco de las seis decisiones clínicas de GI —`C-D0`,
`C-D1`, `C-D2`, `C-D4` y `C-D6`— están «resueltas experimentalmente» en configuraciones que viven en arneses
`test_*` (`test_gi_volume_deficit`, `test_gi_acid_base_candidate`, `test_gi_consciousness_candidate`,
`test_gi_consciousness_response`). Medido con la guarda de aislamiento ya publicada, el tiempo de ejecución alcanza
**247 módulos** y **ninguno de esos arneses está entre ellos**. El adaptador registrado sigue con el perfil
comprometido, donde la severidad de llegada no está declarada y la física ácido-base está apagada. **«Resuelto
experimentalmente» quiere decir, literalmente, resuelto donde nada que el residente pueda ver lo lee.**

---

## 8. Los cinco indicadores del punto 1, con su matiz al lado

Dar la cifra sin el matiz sería exactamente optimizar el porcentaje.

| indicador | cifra | el matiz, que es parte de la cifra |
|---|---:|---|
| **pacientes sostenidos íntegramente por el núcleo** | **0 de 2** | bajo la concesión de desarrollo vienen del núcleo 3 de los 17 campos que el residente ve, y sólo en los minutos comprometidos |
| **dominios con autoridad efectiva** | **1 de 9** | autoridad de **desarrollo**, en dos casos de una familia, sobre tres campos, bajo una concesión versionada y con `COMMON_CORE_RUNTIME_AUTHORITY` en `False` |
| **mecanismos heredados sustituidos y retirados** | **0** | ni siquiera el de la presión: la autoridad escribe **encima** de su refresco, no lo sustituye |
| **lectores que consumen resultados del núcleo** | **18 enrutados · 0 permitidos** | las tres vistas devuelven **siempre** el valor heredado; `COMMON_VIEW_READERS` está **vacío en las tres**. El único camino por el que un valor del núcleo llega al residente es la escritura de la autoridad en el campo vivo |
| **dependencias restantes del motor heredado** | **14 sitios ejecutados, 12 sellados** · 115 a 5 sitios de censo por dominio | el censo ve cientos de sitios y un encuentro ejecuta unas pocas decenas: son dos cuentas distintas y se publican aparte |

---

## 9. Lo implementado, lo probado y lo pendiente

| | |
|---|---|
| **Implementado** | dos arneses de **sólo lectura** (`test_gi_domain_sequence_analysis.py`, `test_gi_domain_sequence.py`) y este documento. Ni un módulo raíz nuevo: el censo sigue en **370** |
| **Efectivamente probado** | que el atajo del censo reproduce **byte a byte** el recorrido completo del árbol; que el criterio elige al único dominio transferido en los dos alcances; que el dominio más caro es el transferido; que cada campo del panel declarado aparece de verdad en `app.py::_vitals_cells`; que cada invariante citado existe; que el gas no se mueve en ninguna de las ocho corridas y que el lactato y la hemoglobina del mismo encuentro sí; que la divergencia de la hemoglobina es de un orden de magnitud; que cinco dominios no tienen dónde escribir; que **0** lectores reciben el valor común; que el paquete docente cubre **todas** las decisiones abiertas; y que esta capa no escribe, no llama a ninguna IA y no toca ninguna bandera |
| **Pendiente** | las cinco decisiones nuevas (`GI-D1` a `GI-D5`), las trece abiertas que el paquete agrupa, la certificación técnica del linaje activo (`PHASE2_AMENDMENT_7` está en `CANDIDATE`) y la revisión docente, que sigue en **cero trayectorias** |
| **No hecho a propósito** | ninguna transferencia, ninguna concesión, ningún parámetro, ninguna pantalla cambiada, ningún mecanismo retirado, ningún registro sellado tocado |

## Apéndice · cómo se reproduce

Arnés `test_gi_domain_sequence_analysis.py`; pruebas `test_gi_domain_sequence.py`. Llamadas de IA: **0**, comprobado
por AST. Las mediciones largas —el censo de los nueve dominios, el perfilado y los ocho encuentros de 120
minutos— tardan varios minutos: son recorridos del árbol y encuentros reales, no pruebas unitarias.

**La procedencia de lo que esta capa copió.** Los redondeos con que se pregunta «¿cambia el número que el residente
ve?» —entero para la presión, la frecuencia, la frecuencia respiratoria y la PaCO2; un decimal para el relleno, el
lactato y la hemoglobina; dos para el pH— **vienen del motor de familias heredado y del laboratorio heredado**
(`family_engine._surface`, `family_engine::_diagnostic`). No son magnitudes del núcleo, no se eligieron aquí y no
están validadas clínicamente. Se copian para una sola cosa: poder preguntar por el número que el residente ve en
lugar del número interno, que es la pregunta equivocada. Queda dicho aquí, como ya se hizo en la línea del relleno y
en la respiratoria.

**Verificación de este candidato** (2026-12-29, rama `phase-9-gi-domain-sequence`, desde
`01e61a07094e54c011c35e7e8ae0879b7dfcb850`):

| qué | resultado |
|---|---|
| `python3.11 -m pytest test_gi_domain_sequence.py -q` | **34 pasan, 0 fallan** (5 m 20 s) |
| `python3.11 run_regressions.py` | **56/56 guiones activos**; 10 retirados, conservados y no corridos |
| censo de módulos raíz (`ls *.py \| grep -v "^test_" \| wc -l`) | **370**, sin cambio |
| llamadas de IA de la aplicación | **0**, comprobado por AST sobre el arnés |
| banderas, concesiones e instantáneas | **ninguna tocada**; `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` |

**Lo que esta verificación NO dice.** No es una certificación técnica: no corrió la suite completa sobre un
candidato inmutable en CI, y el linaje activo (`PHASE2_AMENDMENT_7`) sigue en `CANDIDATE`. Y no es validación
clínica ni educativa de nada: **cero trayectorias revisadas por una persona docente.**
