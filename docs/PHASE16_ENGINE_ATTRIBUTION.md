# Fase 16 · Qué motor determina cada observable, cada transición y cada consecuencia

**Qué es esto.** El apartado 5 del mandato del 2027-01-01 —«comprueba mediante encuentros completos y trazabilidad
de ejecución qué motor determina **cada observable, cada transición fisiológica y cada consecuencia de las
intervenciones**»— y la octava comprobación del apartado 26 del mandato base —«demostrar que el mecanismo heredado
correspondiente **dejó de gobernar** el dominio transferido»—, extendidos más allá de la presión con el método que
ya funciona: **el centinela** de `docs/PHASE15_EFFECTIVE_GOVERNANCE.md` §3. El método se **reutiliza**, no se
reinventa.

**Qué NO es.** **No es una validación clínica** ni educativa. **Ninguna persona docente** ha revisado ninguna de
estas trayectorias. No es una certificación, no amplía ninguna autoridad y no cambia lo que ve un residente.
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`; `clinical_core/`, `family_engine.py`, `family_parser.py`,
`active_order_context.py`, `clinical_cases.py`, `validation/`, los baselines y los registros sellados **no se
tocaron**; ninguna bandera, concesión ni instantánea se movió; `physiology_view` **no se tocó** (otra línea está
levantando su techo de lectura, y el comportamiento es independiente de la etiqueta). **Esta etapa sólo mide.**

---

## 1 · Qué se midió, y por qué el método tenía que crecer en tres direcciones

La etapa anterior demostró para la **presión** que comparar los números no distingue *sustituir* de *sobrescribir*,
y que lo que sí lo distingue es romper al motor heredado a propósito y mirar si el encuentro cambia. Esta etapa lo
extiende:

1. **Por dominio.** No sobre los tres campos del dominio transferido, sino sobre **todos los observables que el
   encuentro tiene de verdad**, que se **miden** y no se declaran.
2. **Por transición.** El observable entero se registra en **cada llamada real de `family_engine._surface`** —una
   por minuto simulado— y no sólo en los bordes de turno. Un campo puede tener su valor final de un motor y su
   trayectoria de otro, y había que poder verlo.
3. **Por consecuencia.** El delta de cada campo en cada turno, con un control nuevo: **el mismo paciente y el mismo
   reloj sin ninguna intervención**, porque el delta de un turno mezcla la orden con el tiempo del turno.

### 1.1 · El primer hallazgo es del propio conjunto: los observables del encuentro son **24**, no 17

Medido, no declarado. `state["observable"]` lleva **19** claves durante todo el encuentro, y el residente lee además
**5 canales de laboratorio** que no viajan por ahí: llegan por `state["diagnostics"]` cuando se extrae una muestra.
Y los dos conjuntos **no son uno subconjunto del otro**:

| | cuántos | cuáles |
|---|---|---|
| la tabla de 17 de la sala (`candidate_lab.bedside.FIELDS`) | 17 | — |
| observables del encuentro, medidos | **24** | 19 en el observable + 5 en el laboratorio |
| en el encuentro y **no** en los 17 | **7** | `discomfort`, `glucose_mg_dl`, `pain_score`, `pulse_present`, `rhythm`, `temperature_c`, `visual` |
| en los 17 y **nunca** en el observable | **5** | `ph`, `pco2_mm_hg`, `bicarbonate_mmol_l`, `hemoglobin_g_dl`, `lactate_mmol_l` |

Una cifra «x / 17» no cubre el encuentro: deja fuera siete observables que el motor heredado escribe cada minuto y
cuenta cinco que no están donde la cifra los busca. Queda como `TD-2850`.

---

## 2 · Los cuatro rompedores, todos declarados y todos en memoria

Ninguno edita un archivo. `family_engine.py` sigue sellado y una prueba comprueba que su fuente no nombra ninguno de
los cuatro (`test_a2`).

| rompedor | qué hace | qué contesta |
|---|---|---|
| **el marcador** | antes de que `_surface` corra escribe en cada clave **presente** un valor que ningún motor produce; después mira qué pasó con él y **restaura** las claves que `_surface` no escribió | **quién escribe** cada campo, en **cada minuto** |
| **el centinela** | `_surface` corre entero y **después** se deja en un campo un valor imposible a propósito | si el número heredado **tiene consecuencias** |
| **el núcleo mudo** | `AuthoritySite.minute` devuelve `None`: el núcleo no escribe. Reusado de `test_effective_substitution_analysis.instrumented` | el control **opuesto** |
| **el dato de llegada** | cambia en memoria el resultado que el caso trae para una investigación (`case["investigations"]["vbg"]["result"]`) | quién calcula un canal que **no** sale de ninguna variable que el motor evolucione |

### 2.1 · El control positivo del instrumento

El marcador tiene que medir el encuentro, no cambiarlo. **Medido:** el recorrido del marcador es **idéntico** al
limpio —la misma forma, los mismos minutos comprometidos, las mismas 46 evoluciones y los mismos 19 campos, minuto a
minuto—. Lo único que infla es la cuenta de escrituras rechazadas (138 → 275), y la diferencia es **exactamente** la
de los marcadores de los campos con dueño: 137 = 46 + 46 + 45. `test_b1`.

Tres desenlaces del marcador, y los tres son informativos: la capa **rechazó** la escritura, `_surface` la
**sobrescribió**, o el marcador **sobrevivió** (nadie reescribe ese campo). En este encuentro el tercero está
**vacío**, y eso se dice en vez de callarse (`test_b4`).

### 2.2 · Un defecto de medición propio, hallado y reparado

La primera corrida de esta capa dijo que el valor del centinela «llegaba a la pantalla» para los tres campos del
dominio, que es justo donde **no** aterriza. La causa: `str(value) in text` con un centinela de un solo dígito
(`sbp = 7`) coincide con cualquier pantalla que escriba un 7 en cualquier parte —un minuto, una dosis—. Reparado: la
lectura se decide **contra la pantalla limpia**, y cuando el texto ya está ahí sin centinela la pregunta se declara
**no decidible con este instrumento** en vez de contestarse. De los 19 campos: 4 llegan a la pantalla, 5 no llegan y
**10 no son decidibles** así.

Y un segundo, del mismo tipo: la primera versión registraba el observable **después** del centinela, de modo que «la
trayectoria cambió» salía cierto por construcción en todo campo cuyo centinela aterriza. Reparado: se registran
**dos** instantáneas por minuto —lo que el minuto dejó y lo que el encuentro se llevó— y la trayectoria se atribuye
con el **marcador**, que mide cada minuto, no con el centinela.

---

## 3 · La tabla: los 24 observables del encuentro de GI

`gi_bleed_57m`, configuración de desarrollo autorizada **con** la capa de sustitución, recorrido de diez turnos con
las cinco intervenciones de la familia y dos extracciones de laboratorio. «núcleo» es el núcleo común por la
autoridad de desarrollo de presión de GI; «heredado» es `family_engine`. Cada celda se sostiene en lo que hizo un
rompedor, **no** en una etiqueta leída de una tabla de configuración.

| # | observable | valor | trayectoria (min) | ¿la intervención lo mueve? | evidencia de comportamiento |
|---|---|---|---|---|---|
| 1 | `sbp` | **núcleo** | **núcleo 46 / 46** | sí (38 min) | la escritura heredada se rechaza en los 46 minutos; el centinela no cambia nada |
| 2 | `dbp` | **núcleo** | **núcleo 46 / 46** | sí (38 min) | ídem |
| 3 | `map` | **núcleo** | **núcleo 45 / 45** | sí (38 min) | ídem; en el primer minuto la capa escribe su derivación declarada porque la clave aún no existe |
| 4 | `hr` | heredado | heredado 46 / 46 | sí (40 min) | `_surface` lo escribe cada minuto; el centinela (301 /min) cambia lo que el encuentro deja |
| 5 | `spo2` | heredado | heredado 46 / 46 | sí (38 min) | ídem (11 %) |
| 6 | `respiratory_rate` | heredado | heredado 46 / 46 | sí (35 min) | ídem (99 /min) |
| 7 | `crt` | heredado | heredado 46 / 46 | sí (42 min) | ídem (99,9 s) |
| 8 | `respiratory_support` | heredado | heredado 45 / 45 | sí | ídem (etiqueta) |
| 9 | `work_of_breathing` | heredado | heredado 46 / 46 | no | ídem (etiqueta) |
| 10 | `extremities` | heredado | heredado 46 / 46 | no | ídem (etiqueta) |
| 11 | `mental_status` | heredado | heredado 46 / 46 | no | ídem (etiqueta) |
| 12 | `peripheral_perfusion` | heredado | heredado 46 / 46 | no | ídem (etiqueta) |
| 13 | `rhythm` | heredado | heredado 46 / 46 | no | ídem |
| 14 | `pulse_present` | heredado | heredado 46 / 46 | no | ídem, **y es el único cuyo centinela cambia el encuentro entero** (§4.2) |
| 15 | `temperature_c` | heredado | heredado 46 / 46 | no | ídem |
| 16 | `glucose_mg_dl` | heredado | heredado 46 / 46 | no | ídem |
| 17 | `pain_score` | heredado | heredado 45 / 45 | no | ídem |
| 18 | `discomfort` | heredado | heredado 45 / 45 | no | ídem |
| 19 | `visual` | heredado | heredado 45 / 45 | no | ídem |
| 20 | `hemoglobin_g_dl` | heredado | — (es una extracción) | sí | el centinela de `family_state["hemoglobin"]` cambia lo que el residente lee: 6,7 → **99,9** g/dL |
| 21 | `lactate_mmol_l` | heredado | — | sí | el centinela de `family_state["lactate"]` cambia lo que lee: 4,4 → **99,9** mmol/L |
| 22 | `ph` | heredado | — | no | el centinela del **dato de llegada** cambia lo que lee: 7,33 → **6,5** |
| 23 | `pco2_mm_hg` | heredado | — | no | ídem: 38 → **199** |
| 24 | `bicarbonate_mmol_l` | heredado | — | no | ídem: 19,4 → **99,9** |

**El mapa real, con su cifra: 3 observables de 24 los gobierna el núcleo y 21 el motor heredado.** Es el resultado
correcto y se publica tal cual. En ninguno de los 24 el valor y la trayectoria discrepan: donde el núcleo escribe el
valor escribe también los 46 minutos, y donde escribe el heredado escribe los 46.

### 3.1 · Los cinco canales del laboratorio no tienen trayectoria: son una extracción

No se mueven minuto a minuto: existen desde que una muestra vuelve. Su centinela no puede ser el del observable
—nunca están ahí— y por eso son **dos rompedores distintos**: la hemoglobina y el lactato salen de una variable que
el motor heredado evoluciona, y las tres de la gasometría no salen de ninguna. `family_engine._diagnostic` las
**copia verbatim** del dato que el caso ya trae (`result = deepcopy(case["investigations"][diagnostic]["result"])`),
y por eso su centinela es ese dato. Las tres llegan a la pantalla del residente con el valor del centinela.

---

## 4 · Que el motor heredado dejara de gobernar la presión es una propiedad de **la capa**, y tiene dos modos de fallo silenciosos

### 4.1 · Las dos direcciones, campo a campo y minuto a minuto

| | `sbp` | `dbp` | `map` | los otros 16 |
|---|---|---|---|---|
| **sin** la capa, `_surface` escribe el campo | 46 / 46 min | 46 / 46 | 45 / 45 | 45–46 / 45–46 |
| **con** la capa, la misma escritura aterriza | **0 / 46** | **0 / 46** | **0 / 45** | 45–46 / 45–46 |

Y la reproducción de lo publicado, corrida aquí con el guion de la etapa anterior y **no heredada**: sin la capa el
mismo centinela convierte el encuentro en otro paciente —el reloj recorre `[0, 2, 4, 4, 6, 8]` en vez de
`[0, 2, 12, 12, 17, 37]`, el motor heredado evoluciona **9** minutos en vez de 38 y la presión final es **90/55 en
vez de 103/63**—. Coincide con `docs/PHASE15_EFFECTIVE_GOVERNANCE.md` §3.1 cifra por cifra.

La **trazabilidad de ejecución**: en el recorrido limpio las 138 escrituras rechazadas vienen de **un** solo sitio,
`family_engine.py::_surface`; con el centinela puesto la traza nombra **los dos** —ese y el propio envoltorio del
centinela— y no los confunde (`test_c3`).

### 4.2 · `TD-2851`: la sustitución no tiene modo degradado, y los dos que tiene son silenciosos

Los dos controles opuestos dan **dos** modos de fallo, distintos entre sí y ninguno visible en la pantalla.

**(a) Si la autoridad se detiene, el motor heredado vuelve a gobernar la presión en medio del encuentro.** Basta
**un** observable absurdo: con `pulse_present = False` la autoridad se detiene, no compromete **ningún** minuto, y
las escrituras rechazadas caen de 138 a **6** —la capa deja de rechazar—. La presión que el residente lee al final
pasa de **112/69 a 104/63**, y nada en la pantalla dice que el motor cambió.

> **Corrección medida el 2027-01-01** (`docs/PHASE16_DEGRADED_MODE.md` §3.1). Esta línea decía **60**, y el 60 era un
> artefacto de la propia medición: cuando la autoridad se detiene, la capa dejaba de publicar la procedencia del
> turno, de modo que la página conservaba el informe del último turno en el que **sí** estaba instalada y los diez
> turnos del brazo leían ese mismo informe —seis rechazos, contados diez veces, y los diez afirmando una propiedad
> que ya no existía—. Con la procedencia del turno degradado publicada, la serie real por turno es
> `[6, 0, 0, 0, 0, 0, 0, 0, 0, 0]` y el total es **6**. Lo que el hallazgo de (a) dice no cambia: la capa deja de
> rechazar y el motor heredado vuelve a gobernar la presión. Lo que cambia es la cifra y, sobre todo, que el registro
> ya no afirma lo contrario. Es el **único** de los 16 campos del
motor heredado cuyo centinela cambia el encuentro entero. Y es el único, de los 19, cuyo centinela cambia **lo que
otro campo deja** —y son exactamente los tres de la presión, porque la autoridad es quien lee el pulso—: los otros 18
no mueven ningún campo ajeno ni ningún canal del laboratorio, que es lo que permite leer la tabla fila por fila
(`test_c7`).

**(b) Si el núcleo calla, el campo se congela en la llegada.** Con el núcleo mudo la capa **no** deja de rechazar
—las mismas 138 escrituras heredadas se siguen rechazando— y el campo no desaparece ni vuelve al heredado: se queda
en **88/54/65**, el valor con el que el paciente llegó, durante los 45 minutos. El encuentro recorre los mismos
minutos y no se detiene. El control negativo anterior (`docs/PHASE14_EFFECTIVE_SUBSTITUTION.md`) esperaba que el
campo quedara **ausente**; medido con la capa puesta, no queda ausente: queda **quieto**.

Los 16 campos del motor heredado no dependen del núcleo en nada: con el núcleo mudo ninguno cambia (`test_d2`).

### 4.3 · El observable es una **salida**, no un estado

Medido sobre los 19 campos: el centinela de un campo **no cambia lo que el minuto siguiente deja** en ningún campo,
ni en el suyo. El motor heredado recalcula su observable entero de su propio estado (`family_state`) en cada minuto,
así que un número absurdo escrito en el observable no llega al minuto siguiente: lo único que sobrevive es el valor
del **último** minuto de cada turno, que es el que el residente lee. La única excepción no pasa por el motor
heredado sino por la **autoridad**, que sí lee `pulse_present`.

---

## 5 · Qué motor determina cada **consecuencia de las intervenciones**

### 5.1 · La verificación del hallazgo publicado

El encargo manda tomar como punto de partida y **verificar** que la consecuencia de una misma transfusión la calculan
dos motores a la vez. Corrido aquí con el mismo guion de la etapa anterior, el turno de la transfusión reproduce
**cada** delta publicado y **ningún campo más se mueve**:

| campo | de → a | motor |
|---|---|---|
| `sbp` | 85 → 89 | **núcleo** |
| `dbp` | 52 → 55 | **núcleo** |
| `map` | 63 → 66 | **núcleo** |
| `hr` | 125 → 124 | heredado |
| `respiratory_rate` | 27 → 26 | heredado |
| `crt` | 5,1 → 5,0 | heredado |

### 5.2 · Extendido a las demás intervenciones: **siete de los diez turnos los calculan dos motores a la vez**

Recorrido de diez turnos sobre `gi_bleed_57m`. «+n min» es lo que el turno movió el reloj.

| turno | clase | +min | lo que movió el **núcleo** | lo que movió el **motor heredado** |
|---|---|---|---|---|
| pregunta | tiempo clínico | +2 | `sbp` 88→87, `map` —→65 | `pain_score`, `discomfort`, `respiratory_support`, `visual` (aparecen) |
| hemoglobina + lactato + gasometría | extracción | +1 | — | — |
| **1 L de cristaloide** | intervención | +5 | `sbp` 87→89, `dbp` 54→55, `map` 65→66 | — |
| **oxígeno a 4 L/min** | intervención | +5 | `sbp` 89→90, `dbp` 55→56, `map` 66→67 | `hr` 124→123, `spo2` 97→99, `crt` 5,0→4,9, `respiratory_support` |
| vía venosa | sin fisiología | +0 | **ninguno** | **ninguno** |
| **2 unidades de sangre** | intervención | +5 | `sbp` 90→97, `dbp` 56→59, `map` 67→72 | `hr` 123→121, `respiratory_rate` 26→24, `crt` 4,9→4,6 |
| **pantoprazol 80 mg IV** | intervención | +1 | `sbp` 97→98, `dbp` 59→60, `map` 72→73 | `crt` 4,6→4,5 |
| segunda extracción | extracción | +1 | `sbp` 98→99, `dbp` 60→61, `map` 73→74 | — (y los laboratorios vuelven: Hb 6,7→6,2, lactato 4,4→4,2) |
| esperar 20 minutos | tiempo clínico | +20 | `sbp` 99→112, `dbp` 61→69, `map` 74→83 | `hr` 121→116, `respiratory_rate` 24→21, `crt` 4,5→3,7 |
| **interconsulta de gastroenterología** | intervención | +5 | `sbp` 112→114, `dbp` 69→70, `map` 83→85 | `hr` 116→115, `crt` 3,7→3,6 |

**Siete de los diez turnos los calculan dos motores a la vez**, y la división es siempre la misma: la presión el
núcleo, todo lo demás el motor heredado. De las **cinco** intervenciones, **cuatro** mueven campos de los dos
motores y una —el litro de cristaloide— mueve en este recorrido **sólo** la presión, es decir sólo el núcleo: la
frecuencia cardíaca, la respiratoria y el relleno capilar no se mueven en ese turno. La asimetría es el resultado y
se publica así; la primera versión de la prueba afirmaba «todas» y la medición no lo sostenía. La vía venosa no
mueve nada —la separación entre acción y fisiología se declara en el guion y se **comprueba**—.

### 5.3 · El control que impide leer esta tabla de más: el reloj solo

Un delta de turno mezcla la orden con el tiempo del turno. El pantoprazol lo deja ver: su turno dura un minuto y el
relleno capilar se mueve, y sin control se le atribuiría al fármaco. El brazo **sin ninguna intervención** —el mismo
paciente, el mismo reloj, una sola espera— se compara **por minuto**, que es exacto.

De los 19 observables, **8 se mueven por lo que el residente hizo** y **11 son idénticos tratado o no**:

| observable | minutos que difieren (de 46) | primer minuto que difiere | al minuto 45: tratado vs reloj solo |
|---|---|---|---|
| `crt` | 42 | 5 | 3,6 s vs **5,5 s** |
| `hr` | 40 | 7 | 115 /min vs **127 /min** |
| `sbp` | 38 | 9 | 112 vs **87** mmHg |
| `spo2` | 38 | 9 | 99 % vs **97 %** |
| `respiratory_rate` | 35 | 12 | 21 /min vs **28 /min** |
| `dbp` | 38 | 9 | 69 vs **54** mmHg |
| `map` | 38 | 9 | 83 vs **65** mmHg |
| `respiratory_support` | 38 | 9 | «Nasal cannula» vs «Room air» |
| los otros 11, `mental_status` incluido | **0** | — | idénticos |

`mental_status` no difiere en **ningún** minuto: «Alert» tratado y sin tratar. No es un juicio clínico sobre el curso
sin tratar —no lo hay aquí, y nadie lo ha revisado—: es un control de **atribución**.

---

## 6 · La replicación en el segundo caso

Los dos casos que la concesión nombra. En `gi_bleed_72f` se miden los **tres** campos del dominio transferido —los
únicos con un veredicto que no es el motor heredado— más cinco controles del heredado, entre ellos el único campo
cuyo centinela cambia el encuentro. Es un subconjunto **declarado**, con su razón dicha: medir los 19 en los dos
casos cuesta otros nueve minutos y repite catorce veredictos que el primer caso ya fija.

**Todo replica.** En `gi_bleed_72f`: los mismos 19 observables, el recorrido del marcador vuelve a ser el encuentro
limpio, `_surface` escribe los tres campos del dominio **sin** la capa y **ninguno** con ella, el centinela de los
tres no cambia nada, el núcleo mudo cambia **sólo** esos tres, `pulse_present` vuelve a ser el único cuyo centinela
cambia el encuentro entero, y los mismos **siete** turnos los calculan dos motores. Los números son del paciente y
por eso son otros —la transfusión le da `sbp` 101→108, `dbp` 64→68 y `map` 76→81 por el núcleo, y `hr` 111→109 y
`crt` 3,9→3,6 por el motor heredado—, pero la **división de motores es idéntica**.

---

## 7 · La norepinefrina en esta configuración, medida y no supuesta · `TD-2852`

El estado aprobado que la página de este experimento nombra es `gi_pressure_committed`, el de la concesión de
**presión**. La de norepinefrina (`GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V1`) es otra y no está en esta
configuración. Medido, sin mover ninguna bandera ni conceder nada: la orden detiene la autoridad con
`UNSUPPORTED_AUTHORITY_ACTION: ['norepinephrine']`, y **el encuentro no puede continuar** —la página deja de ofrecer
el área de texto de las órdenes, de modo que el turno siguiente ni siquiera ocurre—. Es una configuración, no un
defecto de la semántica de norepinefrina, que está ratificada y promovida bajo **su** concesión; qué estado aprobado
debe nombrar este experimento es una decisión docente.

---

## 8 · Qué cuenta y qué no, contra el apartado 33

| lo que el apartado 33 prohíbe contabilizar | ¿esta etapa lo hizo? |
|---|---|
| aumentar el número de pruebas | no como logro: las pruebas son el instrumento de la medición, no su resultado |
| reparar el ejecutor | no se tocó |
| regenerar documentos | **ninguno** |
| registrar adaptadores | **ninguno** |
| calcular cantidades que nadie lee | ninguna: esta capa **sólo lee** |
| mostrar etiquetas sin gobernar su fuente | ninguna etiqueta nueva; y se mide que 21 de 24 observables no los gobierna el núcleo |
| sobrescribir resultados del heredado | no se añadió ninguna sobrescritura; se midió dónde la sustitución **deja** de sostenerse |
| retirar dependencias transitorias que no sustituyen fisiología | ninguna se retiró |

**Las cifras de progreso no se movieron.** `0 de 26` mecanismos heredados sustituidos y `0 / 17` efectivos en la sala
siguen donde estaban: esta etapa no integró nada, y el techo hipotético «si alguien pusiera las banderas» pasó
entretanto de `3 / 17` a **`7 / 17`**, porque la línea del alcance observable destapó que dos de las tres piezas que
lo sostenían eran una lista blanca comprobada antes que la evidencia y una constante `return LEGACY_ENGINE`. Sigue
siendo un **hipotético**, y ninguna de las dos etapas movió la cifra efectiva. Lo que esta etapa aporta es que la
cifra honesta de la configuración **con la capa** es **3 de 24**, no de 17, porque el denominador medido del
encuentro es 24 --y que los dos conjuntos no se contienen: hay 7 observables que el heredado escribe cada minuto y
la sala no nombra, y 5 campos de la sala que nunca viajan en el observable.

---

## 9 · Límites

* **Un** dominio con autoridad viva (la presión de GI) y **dos** casos, los que la concesión nombra.
* **Un** recorrido de diez turnos. Otro recorrido daría otros números; lo que no cambiaría, y se replica en los dos
  casos, es **quién** escribe cada campo.
* La atribución de la consecuencia de una intervención es de la consecuencia **visible**: que el núcleo determine el
  cambio de un campo no dice que la orden llegue a un mecanismo del núcleo. Eso es otra medición y hoy son **4 de 6**
  órdenes (`test_phase12_gi_matrix_analysis.quantities_moved_by_each_order()`).
* La lectura de pantalla del centinela es **no decidible** para 10 de los 19 campos con este instrumento, y se dice.
* El coste: el módulo de pruebas abre **46 encuentros reales** y tarda unos 18 minutos (`TD-2853`).
* **Ninguna persona docente ha revisado nada de esto y no es una validación clínica.**

## 10 · Dónde está la evidencia

* Las primitivas de medición: `test_engine_attribution_analysis.py` (sólo lectura).
* Las pruebas: `test_engine_attribution.py`, **36**, en doce familias: A el instrumento, B la autoría, C el
  centinela, D el núcleo mudo, E las consecuencias, F el laboratorio, G la tabla, H la replicación en el segundo
  caso, I los 24 observables, J la norepinefrina, K que la medición no deje ninguna bandera puesta en el proceso, y
  **L que cada cifra de cabecera de este documento sea la que salió de la medición** —construida desde el resultado
  medido, no desde un literal copiado a mano, de modo que si una celda del código cambia y este documento no, la
  prueba falla—.
* La etapa anterior, cuyo método se reutiliza: `docs/PHASE15_EFFECTIVE_GOVERNANCE.md` y
  `docs/PHASE14_EFFECTIVE_SUBSTITUTION.md`.
* Cómo reproducirlo:

```bash
python3.11 -m pytest -q -p no:cacheprovider test_engine_attribution.py
```

**Estado:** `PHASE16_ENGINE_ATTRIBUTION_MEASUREMENT_DEVELOPMENT_ONLY_NO_CLINICAL_VALIDATION`.
