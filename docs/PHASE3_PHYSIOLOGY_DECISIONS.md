# Fase 3 · Las cinco decisiones de fisiología: `MECH-D1` ampliado, `K2` aparte, el perfil específico de GI, el alcance de la concesión sobre la FR y la contraprueba de reemplazo (2026-12-22)

**Estado: medición y recomendación. Ningún dueño de coordenada elegido, ningún perfil aplicado, ninguna magnitud
escogida, ningún testigo elegido, nada encendido, ninguna autoridad ampliada, ninguna concesión tocada, ningún
registro sellado modificado.** `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y la Enmienda 5 sigue `CANDIDATE`.
Rama `phase-3-physiology-decisions`, desde `efc7e65` (`phase-2-amendment-5-common-mechanisms`).
Arnés: `test_physiology_decisions_analysis.py`. Pruebas: `test_physiology_decisions.py` (**39**, verdes con la vista
previa de certificación; **39 saltadas** sin ella, por el portón de linaje).

Encargo (2026-12-22), literal, en sus cinco partes: *«amplía la comparación de K1 y K3 al edema pulmonar y la embolia,
incluyendo tono vascular y precarga. Evalúa K2 separadamente»*; *«continúa el desarrollo experimental de un perfil
específico para GI, sin modificar universalmente el perfil común ni ampliar autoridades»*; *«documenta explícitamente
el alcance de la autoridad concedida respecto a frecuencia respiratoria»*; *«construye la contraprueba que distinga la
regla de reemplazo de una regla de máximo»*; *«amplía la evaluación de esfuerzo compensatorio, reserva remanente y
déficit funcional»* al tono y la precarga. Y las dos prohibiciones que rigen todo: *«no dupliques mecanismos cuando
distintas patologías puedan compartir una misma representación fisiológica»* y *«no calibres parámetros únicamente
para reproducir resultados deseados en casos particulares»*.

**Qué es y qué no es.** Todo corre **fuera de** `clinical_core/` y **sólo lee**: dos archivos nuevos en la raíz, por
los adaptadores certificados. Nada cambia lo que ve el residente, ninguna pantalla importa el arnés, nada se persiste,
no hay IA. Las copias de perfil y de estado son **copias locales de prueba** (`dataclasses.replace`), y una prueba
comprueba después que los seis perfiles publicados siguen idénticos campo a campo, que GI sigue siendo
`clinical_core.derived.DEFAULT_PROFILE` bit a bit y que su fisiología ácido-base sigue apagada.

---

## 0 · La respuesta, en seis frases

**La ampliación de `MECH-D1` corrige la indicación del ciclo anterior.** De las dos corridas que él nombró como «lo
que mediría la diferencia», `pulmonary_edema_58m` da el **mismo número** bajo `K1` y bajo `K3` en los **61** minutos
(brecha máxima **0,000000**): allí la carga compensada viene de la **desaturación**, y la rampa ya lee la saturación
arterial por su propio eje, así que el multiplicador de extracción —lo único que `K1` y `K3` arbitran— no cambia
nada. La embolia sí las separa: **60 de 61** minutos en `pulmonary_embolism_33f` (brecha hasta **0,095998**) y **61 de
61** en `pulmonary_embolism_61m` (brecha **1,000000**, con `K1` en su techo).

**Y la diferencia que no depende de la trayectoria se mide aparte: `K3` no se mueve con nada.** Ni con el tono, ni con
la precarga, ni con la demanda, en **ninguno** de los 610 minutos de las diez corridas. `K1` se mueve con el tono en
**366** minutos y con la precarga en **120**. En clínica: bajo `K3`, un paciente cuyo cerebro se hipoperfunde por
pérdida de tono o de llenado **no tiene consecuencia cerebral** hasta que le caiga la saturación arterial. Eso es lo
que la persona docente decide, y es independiente de que hoy los números coincidan en el edema.

**El tono no es un mecanismo nuevo: está aguas abajo de la extracción, y por eso añadirlo no duplica nada.** En las
dos corridas de carga compensada el canal del tono **tiene** capacidad (0,5) y gasta **cero**, porque lee el déficit
**efectivo** —el que la reserva de extracción no cubrió— y no la razón demanda/entrega. Es **un llamador más** de la
definición única de déficit efectivo —que ya tiene dieciséis módulos del núcleo llamándola, citado de la matriz de
mecanismos—, no una segunda fuente de verdad.

**`K2` es la única de las tres que mueve un campo observable, y su radio está medido en vez de citado.** Mover la
reserva de extracción por la escalera declarada mueve campos que el residente ve en **4 de las 10** corridas (ocho
campos en ACS y en `pulmonary_embolism_61m`; cuatro en cada hemorragia, la frecuencia respiratoria entre ellos). El
control negativo —un campo del perfil que el propio núcleo declara **no leído**— no mueve ninguno en ninguna. Y el
coste citado queda **refinado, no confirmado**: decía «en TODA familia migrada», y en las seis corridas donde el
déficit efectivo ya vale cero mover la reserva no cambia **ningún** campo derivado.

**El perfil específico de GI, como candidato, es hoy observacionalmente neutro, y eso es el hallazgo.** El candidato
es el perfil por omisión **campo a campo** —cero magnitudes elegidas—, con **12 huecos declarados** medidos (los
campos que las otras cinco familias sobrescriben **todas** y GI ninguna) de los que **3 no están autorizados** (el
triple ácido-base). Aplicado a una copia de control no cambia **ni un campo derivado ni el digesto** en los 61 minutos
de los dos casos. Lo que cambiaría es **quién recibe una edición futura**: hoy el perfil por omisión lo leen **45**
módulos del núcleo y **4** del runtime.

**`TD-220` partía de una premisa falsa y `TD-221` de un hueco que no está donde parecía.** La cuenta del lactato es la
mayor en **439** de los **488** minutos con fisiología ácido-base y en **8 de las 8** corridas que la declaran: la
contraprueba no hay que inventarla. Y el alcance de la autoridad sobre la frecuencia respiratoria **sí está escrito**,
no en el cuerpo de la concesión sino en el **contrato de dueños** de la autoridad, que asigna las **22** variables de
la tabla de comparación certificada y deja la FR en el **motor heredado**.

---

## 1 · Los cuatro canales de compensación (`TD-222`)

Las tres definiciones de la persona docente, con las **mismas** palabras del ciclo anterior, sobre **dos canales
más**. Ninguna magnitud nueva y ninguna constante nueva: las cuatro cantidades salen de primitivas que el núcleo ya
calcula. Y **nunca se suman**: un índice de extracción, latidos por minuto, un factor de tono relativo al arribo y una
posición en la curva de precarga son cuatro unidades distintas, y componerlas en un número sería la doble cuenta que
este ciclo existe para evitar.

| canal | esfuerzo compensatorio | reserva remanente | déficit funcional |
|---|---|---|---|
| **extracción** (índice) | `max(0, min(demanda/entrega, reserva) - 1)` | `max(0, reserva - max(1, reclutada))` | `effective_oxygen_deficit` |
| **cronotrópico** (lpm) | `sympathetic_increment(...)` | `sinus_rate_reserve(...) - incremento` | no declarado en el núcleo |
| **tono** (factor, arribo = 1) | `max(0, T - 1)` | `(1 + g) / (1 + g s0) - max(1, T)` | no declarado; el núcleo declara su **coste**: la poscarga |
| **precarga** (posición) | `max(0, pos(V) - pos(0))` | `1 - pos(V)` | `max(0, 1 - pos(V) / pos(0))` = `preload_rel` |

**La cota del tono se deriva, no se elige.** La señal que el tono lee es el déficit efectivo sobre la demanda, y el
déficit efectivo nunca pasa de la demanda (`max(0, demanda - reserva x entrega)`), así que `s <= 1` y el techo del
factor es `(1 + g) / (1 + g s0)`. Una prueba lo comprueba sobre dieciséis combinaciones de demanda, entrega y reserva.
La de la precarga es la **meseta** de la curva saturante del propio núcleo, que nunca llega a 1.

### 1.1 Las bandas, canal por canal, en los 610 minutos

| banda | extracción | cronotrópico | tono | precarga |
|---|---|---|---|---|
| en reposo | 248 | 125 | 492 | 490 |
| compensado **con** carga | **120** | 485 | **118** | 0 |
| agotado **con** déficit | 122 | 0 | 0 | 0 |
| déficit **con capacidad** y sin esfuerzo | 0 | 0 | 0 | **120** |
| déficit **sin capacidad modelada** | 120 | 0 | 0 | 0 |

Una advertencia de lectura, porque la tabla invita a leer de más: los ceros de las dos últimas filas en el canal
**cronotrópico** y en el del **tono** no son una afirmación sobre el paciente. Esos dos canales **no declaran** un
déficit funcional en el núcleo, así que sólo pueden caer en «en reposo» o en «compensado con carga» por construcción,
y lo que el núcleo sí declara del tono es su **coste**: la poscarga se lleva hasta **1,28 %** de la salida en
`acs_70f_left_main` y **1,76 %** en `pulmonary_embolism_61m`. Un coste de la compensación no es demanda descubierta, y
aquí no se cuenta como déficit.

Dos lecturas nuevas, y las dos importan:

* **la precarga no tiene esfuerzo en ningún minuto certificado.** `V` nunca sube por encima del arribo en ninguna de
  las diez corridas, así que el canal nunca compensa. Y **sí** tiene déficit propio, en **120** minutos y **sólo** en
  las dos hemorragias (hasta **0,174826** de la salida de arribo perdida por falta de llenado). Es el único de los
  cuatro canales con déficit propio fuera de la extracción, y por eso hizo falta una **banda más**, que los dos
  canales del ciclo anterior no podían producir;
* **el tono sólo gasta en dos corridas** —`acs_70f_left_main` (hasta 0,043380) y `pulmonary_embolism_61m` (hasta
  0,059730)—, las dos que **arriban** con una señal de 0,15. Y en la familia con autoridad viva su ganancia vale
  **0,0**, así que allí el canal **no modela compensación ninguna**: exactamente como la reserva de extracción en 1,0.

### 1.2 El hallazgo central: el tono está aguas abajo de la extracción

En `pulmonary_edema_58m` y `pulmonary_embolism_33f` —las dos corridas de carga compensada— el canal del tono tiene
capacidad **0,5** y esfuerzo **0,0** en todos sus minutos. No es que le falte capacidad: es que lee el déficit
**efectivo**, y mientras la reserva de extracción cubre la demanda ese déficit vale cero. El tono es un **llamador**
de la única definición de déficit del núcleo, no un mecanismo paralelo. **Ésta es la razón medida de que ampliar la
evaluación al tono no duplique un mecanismo**, que es la primera prohibición del encargo.

### 1.3 Las mismas comprobaciones de distinguibilidad

| comprobación | resultado |
|---|---|
| **dentro** del canal: ¿esfuerzo + remanente = capacidad? | extracción **610/610**, cronotrópico **610/610**, tono **610/610** · **precarga 490/610**, brecha máxima **0,087413** |
| **entre** canales: ¿uno agotado con el otro con remanente? | 3 de los 6 pares disocian (**122** minutos cada uno); los otros 3 **no pueden** disociarse |
| el **déficit** contra el **esfuerzo** | independiente también en la precarga (mismo esfuerzo, déficits distintos, en las dos hemorragias) |

Dos precisiones que la prueba **declara** en vez de esconder:

* **la precarga no es una sola libertad, y por una razón fisiológica.** Es el único de los cuatro canales que puede
  caer **por debajo** de su arribo: allí el remanente a la meseta crece sin que sea reserva utilizable. Los 120
  minutos en que la identidad no se cumple son exactamente los de las dos hemorragias con `V < 0`. La identidad se
  mide **sin redondear** a propósito: con los valores de presentación el residuo del tono llegaba a 1e-09 y habría
  cambiado el veredicto de ocho minutos, y el redondeo es presentación, no fisiología;
* **que un par no disocie no significa que sea una sola libertad.** La prueba busca un canal **agotado** (remanente 0
  con esfuerzo) junto a otro con remanente, y sólo la extracción llega a su techo con esfuerzo (**122** minutos; los
  otros tres canales, **0**). Los tres pares sin disociación quedan como `NO_DISSOCIATION_OBSERVED`, no como
  equivalentes.

---

## 2 · `MECH-D1`: `K1` contra `K3` en el edema y la embolia

Las tres lecturas de la rampa difusiva son **transformaciones de un solo número**: el multiplicador de extracción que
la rampa ve. Todo lo demás —los dos testigos, la cota normal anclada al basal del paciente, la rampa y su dirección—
se **reutiliza exacto** de la función publicada `diffusive_shortfall_end_capillary`, con su testigo por omisión
`CENTER_REFERENCE` en sus dos ejes. No se mueve ningún umbral y no se añade ninguna constante.

| lectura | qué extracción ve la rampa |
|---|---|
| **publicada** (la de hoy) | la requerida entera, `demanda / capacidad convectiva` |
| **`K1`** | `min(requerida, reserva)`: la recluta, topada por lo que el paciente tiene |
| **`K3`** | `1`, la extracción **normal**: sólo la saturación arterial mueve la rampa |

**Y cuál de las dos lecturas de la prosa de `K1` es `K1` no se elige aquí: lo elige la cifra ya publicada.** La matriz
dice de `K1` dos cosas que numéricamente no son la misma —«la rampa sólo ve la extracción que la compensación no
cubrió» (lectura B: `1 + max(0, requerida - reserva)`) y «el techo de extracción de la rampa **es** la desigualdad
`CRITICAL` del núcleo» (lectura A: `min(requerida, reserva)`)—, y su coste citado es «0,000000 en los 301 minutos de
las dos hemorragias». Medido: **sólo la lectura A** lo reproduce (0,000000 en los 61 minutos de cada hemorragia); la
lectura B coincide **exactamente** con la lectura publicada allí (hasta **0,185663**), que no es 0. `K1` es la lectura
del techo, y una prueba lo fija.

### 2.1 Lo que difiere en número

| corrida | minutos en que `K1 != K3` | brecha máxima | `K1` máx | `K3` máx |
|---|---|---|---|---|
| `pulmonary_edema/pulmonary_edema_58m` | **0 / 61** | **0,000000** | 0,061813 | 0,061813 |
| `pulmonary_embolism/pulmonary_embolism_33f` | 60 / 61 | 0,095998 | 0,235599 | 0,139601 |
| `pulmonary_embolism/pulmonary_embolism_61m` | 61 / 61 | **1,000000** | 1,000000 | 0,144195 |

En las diez corridas: **7 coinciden** en todos sus minutos, **3 difieren** y en **2** la lectura de `K1` está en su
techo. La razón medida de que el edema no discrimine es una sola: su extracción requerida no pasa de **1,0000**, así
que `min(requerida, reserva)` y la extracción normal son el mismo número. La rampa separa la parte **convectiva** del
descenso de la parte de **saturación**, y en el edema el descenso es de saturación.

### 2.2 Lo que difiere en qué dependen, que es lo que se afirma del paciente

La compuerta nueva mueve **una** cantidad por la escalera declarada del ciclo anterior (`sc._perturbations`,
`sc._with`, con `V` por el canal de sonda del propio núcleo) y mira si cada lectura se mueve.

| se mueve | `K1` | `K3` | publicada |
|---|---|---|---|
| **tono** (`T`) | **366** min | **0** | 488 |
| **precarga** (`V`) | **120** min | **0** | 240 |
| demanda (control que **debe** disparar) | 366 min | 0 | 488 |
| glucosa (control de **discriminación**) | **0** | **0** | **0** |

Los dos controles son lo que hace de esto una medición: si la demanda no moviera `K1`, el 0 de `K3` no significaría
nada; si la glucosa moviera algo, la sonda estaría disparando con cualquier perturbación. Y el 0 de `K3` **no** es un
artefacto del tamaño del paso: `K3` lee un multiplicador **constante**, así que lo único que podría moverlo es la
saturación arterial, y ni el tono ni la precarga la alcanzan —**0** de **1 220** perturbaciones la mueven—, mientras
que la **misma** perturbación sí mueve la capacidad convectiva, que es lo que `K1` lee. `K1` no se mueve en ACS ni
en `pulmonary_embolism_61m` porque allí su rampa está **saturada** en 1,0, y no en las dos hemorragias porque la
reserva en 1,0 la topa: las dos razones se miden, no se suponen.

### 2.3 Recomendación de `MECH-D1` (**no** es una elección)

`THE_CERTIFIED_TRAJECTORY_CANNOT_SEPARATE_K1_FROM_K3_WHERE_IT_WAS_EXPECTED_TO`.

* **dónde se puede contestar con lo que hay:** en la **embolia pulmonar**, la familia de las dos nombradas donde las
  dos lecturas difieren. En el edema la trayectoria certificada **no** puede contestarla;
* **qué pregunta queda, y es clínica:** si la compensación por extracción protege la presión parcial tisular, y si un
  cerebro hipoperfundido por pérdida de tono o de llenado tiene consecuencia cerebral antes de que caiga la saturación
  arterial. `K3` dice que no; `K1`, que sí. Eso no lo decide una trayectoria;
* **qué añaden el tono y la precarga:** no un cuarto y un quinto mecanismo —el tono está aguas abajo de la extracción
  y la precarga no compensa en ningún minuto certificado—, sino el **eje de sensibilidad** que separa las dos opciones
  incluso donde coinciden en número;
* **`K2` sigue sin ir en el mismo paquete**, y ahora por una razón medida: es la única de las tres que mueve un campo
  observable.

`CHOSEN_COORDINATE_OWNER is None`, y una prueba lo fija.

---

## 3 · `K2`, evaluada por separado

| corrida | campos observables que mueve la reserva | control negativo (campo no leído) |
|---|---|---|
| `acs/acs_70f_left_main` | **8**: `crt_s`, `dbp`, `lactate`, `map`, `monitor_rate_bpm`, `pulse_rate_bpm`, `respiratory_rate`, `sbp` | 0 |
| `pulmonary_embolism/pulmonary_embolism_61m` | **8**: los mismos | 0 |
| `gi_bleed/gi_bleed_57m` y `gi_bleed_72f` | **4**: `lactate`, `monitor_rate_bpm`, `pulse_rate_bpm`, `respiratory_rate` | 0 |
| las otras seis corridas | 0 | 0 |

Tres lecturas:

* **el radio es real y no es universal.** El coste citado decía «en TODA familia migrada». Medido: en las seis
  corridas donde el déficit efectivo ya vale cero, mover la reserva en cualquiera de los dos sentidos de la escalera
  no cambia **ningún** campo derivado. La diferencia importa para dimensionar la decisión, no para rebajarla;
* **en la familia con autoridad viva, `K2` movería la frecuencia respiratoria y no la presión.** Es exactamente el
  campo que la concesión no nombra (§4), y las tres presiones del dominio concedido **no** se mueven;
* **el núcleo rechaza parte de la sonda, y el rechazo se registra como rechazo.** En las dos hemorragias la reserva
  vale exactamente 1,0 y bajarla está prohibido por invariante («the oxygen extraction reserve is at least 1»).

**El contraste con `K1` y `K3` se comprueba por búsqueda, no se afirma:** **0** módulos de `clinical_core/` nombran la
función de la rampa, que está definida en código de pruebas (`test_core_cerebral_oxygen.py`). `K1` y `K3` cambian una
**lectura candidata que ninguna capa ejecutable lee**.

---

## 4 · `FAM-D1` y `FAM-D3`: el perfil específico de GI como candidato

`GI_SPECIFIC_CORE_PROFILE_V1_CANDIDATE`, estado
`EXPERIMENTAL_CANDIDATE_DECLARED_AND_NOT_APPLIED`, **fuera de** `clinical_core/`, construido como
`dataclasses.replace(DEFAULT_PROFILE)` **sin un solo campo cambiado**. No es un perfil con magnitudes nuevas: es la
**separación de perfil**, que es lo que `FAM-D1` pregunta.

**Los 12 huecos no se escriben a mano: se miden.** La regla es `EVERY_OTHER_FAMILY_OVERRIDES_IT_AND_GI_OVERRIDES_NOTHING`,
y da: `acid_clearance_tau_min`, `acid_to_drive_gain`, `acute_deficit_to_sympathetic_gain`, `baroreflex_map_set_mmhg`,
`baroreflex_to_sympathetic_gain`, `debt_to_lactate_gain`, `debt_to_sympathetic_gain`, `deficit_to_acid_gain`,
`deficit_to_tone_gain`, `lactate_clearance_tau_min`, `oxygen_extraction_reserve`, `sympathetic_per_pressure_deficit`.
**Valores elegidos: 0.** Y **3 de los 12 no están autorizados** en este ciclo: el triple ácido-base queda declarado
como **no autorizado**, no como pendiente de valor.

**Lo que cambiaría hoy: nada.** Ni un campo derivado ni el digesto de la trayectoria, en los 61 minutos de los dos
casos. **Lo que cambiaría en su lugar: el dueño.** Hoy el perfil por omisión lo leen **45** módulos del núcleo y **4**
del runtime, así que encender algo editándolo lo enciende para todos ellos y mueve el digesto del núcleo.

**La compuerta trae sus dos controles, porque «no cambia nada» es justo lo que diría una comparación ciega:**

* **el que debe disparar** es el trasplante ácido-base del ciclo anterior —UN campo distinto—: cambia
  `respiratory_rate` y el digesto en los dos casos. Se **cita** y no se vuelve a correr;
* **el de discriminación** es un candidato con un campo que **nada lee**. Y su resultado es un hallazgo propio: **no**
  mueve ningún campo derivado y **sí** mueve el digesto de la trayectoria, porque el digesto cubre el **perfil
  entero**. Consecuencia para la decisión: el candidato sale con el digesto intacto **sólo** mientras sea el mismo
  perfil campo a campo, y cualquier valor futuro —aunque nadie lo lea— mueve el digesto.

**La fisiología de GI está hoy definida por una ausencia de declaración.** Dos de los neutros que hereda —la reserva
de extracción en **1,0**, que el propio núcleo llama «el modelo previo a P2I-2P conservado como omisión neutra, no un
valor fisiológico», y la ganancia de tono en **0,0**— son la razón medida de que **dos de los cuatro canales de
compensación** estén inertes precisamente en la familia con autoridad viva.

Recomendación: los datos **no obligan**. `CHOSEN_GI_PROFILE is None`.

---

## 5 · `TD-221`: el alcance de la autoridad sobre la frecuencia respiratoria

Tres lecturas, ninguna supuesta, y **ninguna que escriba nada**:

1. **el cuerpo de la concesión sigue en silencio.** `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V9`, modo
   `PRESSURE_ONLY`, dominio `('sbp', 'dbp', 'map')`, exclusiones `('consciousness', 'mental_status', 'collapse',
   'terminal', 'pulse', 'oxygenation', 'lactate', 'hb')`. `respiratory_rate` **no está en ninguna de las dos listas**;
2. **el alcance sí está escrito, en el contrato de dueños de la autoridad.** `runtime_authority.ownership` asigna las
   **22** variables de la tabla de comparación certificada, **0 sin dueño**, y deja `respiratory_rate` en
   `legacy_authority`: bajo la autoridad viva la FR que ve el residente la pone el **motor heredado**. Eso es
   exactamente lo que `TD-221` pedía documentar, variable por variable y sin dejar ninguna sin asignar;
3. **y el silencio no es un hueco de permiso, porque la compuerta lo comprueba.** `runtime_pressure_grant.permits`
   con un dominio que nombre la FR devuelve `False` con el motivo `GRANT_DOMAIN_IS_NOT_EXACTLY_SBP_DBP_MAP`.

**Hallazgo, declarado sin exagerarlo:** `runtime_authority.domain_is_coherent` **acepta** un dominio que nombra la FR
—sólo exige que las tres presiones vayan juntas y que todo campo pedido tenga fila de dueño—. No es un defecto: esa
comprobación no es la barrera de alcance y no dice serlo. La barrera es la compuerta de la concesión, y protege sola.

**Lo que sigue faltando, y no se hace aquí:** nombrar la FR en el cuerpo de la concesión.
`NAMING_THE_RESPIRATORY_RATE_IN_THE_GRANT_BODY_WOULD_BE_A_NEW_GRANT_VERSION`, y **una concesión nunca se edita**: otro
cuerpo es otra versión, y esa decisión es docente y no está autorizada. La fila queda **pendiente**.

---

## 6 · `TD-220`: la contraprueba de reemplazo contra máximo

**La premisa de la deuda se midió, y es falsa.** `TD-220` dice que falta «un estado donde la cuenta del lactato sea la
mayor» y que «ninguna de las diez corridas certificadas lo tiene». Medido, minuto a minuto, sobre los **488** minutos
con fisiología ácido-base:

| | minutos |
|---|---|
| la cuenta del **lactato** es la mayor | **439** |
| la cuenta del **ácido** es la mayor | **47** (todos en `acs_70f_left_main`) |
| empatan | 2 (uno en cada corrida del opioide) |

En **8 de las 8** corridas que declaran la fisiología ácido-base hay minutos donde la cuenta del lactato es la mayor,
y en esos 439 minutos **un máximo devolvería la cuenta del lactato y `derive` devuelve la del ácido**: la identidad ya
distingue reemplazo de máximo allí. Precisión sobre la deuda: los 48 minutos coincidentes del conjunto de seis
corridas son **47 con el ácido mayor en ACS más un empate en el opioide**, no «todos en ACS y el opioide, donde el
ácido es el mayor».

**Y la sonda se construye igualmente, en el sitio difícil.** En `acs_70f_left_main`, **minuto 14**, donde la cuenta del
ácido es la mayor (25,130289 contra 25,095343), **un paso** de la escalera declarada sobre
`aux.metabolic_acid_burden` —la única cantidad que la cuenta del ácido lee y la del lactato no— basta:

| | cuenta del lactato | cuenta del ácido | `derive` | el máximo sería |
|---|---|---|---|---|
| antes | 25,095343 | **25,130289** | la del ácido | la del ácido |
| después | **25,095343** | 22,534574 | **22,534574** | **25,095343** |

La cuenta del lactato **no se movió**, lo que confirma que la perturbación separa las dos cuentas y no las arrastra; y
`derive` sigue devolviendo la del ácido cuando el máximo sería la del lactato. **Un máximo queda excluido en ese mismo
minuto**, que es lo que la identidad no podía demostrar allí. El control de discriminación —la glucosa, que la cuenta
del ácido no lee— no mueve ni reordena las dos cuentas en ninguno de los 61 minutos.

---

## 7 · Las dos prohibiciones del encargo, y cómo se respetaron

**«No dupliques mecanismos cuando distintas patologías puedan compartir una misma representación fisiológica.»** Los
dos canales nuevos no son mecanismos nuevos: el del tono es un **llamador** de la definición única de déficit efectivo
—una definición y dieciséis llamadores, citado de la matriz de mecanismos: «un llamador no es una fuente»—, y el de la precarga lee `preload_rel`, el
factor por el que `_perfusion` ya multiplica la salida. Ninguno de los cuatro canales se suma con otro. Y el hallazgo
de §1.2 es precisamente la medición de que el tono **no** compensa en paralelo con la extracción.

**«No calibres parámetros únicamente para reproducir resultados deseados en casos particulares.»** Ninguna magnitud se
eligió y ninguna se calibró: `APPROVED_MAGNITUDE is None`, los 12 huecos del candidato de GI van con **0 valores**, la
cota del tono y la de la precarga se **derivan** del propio núcleo, los testigos de la rampa son los **por omisión** de
la función publicada, los pasos de perturbación son los de la **escalera declarada** del ciclo anterior y el minuto de
la contraprueba se **buscó** y se registró en vez de fijarse. Una prueba fija cada una de estas cosas.

---

## 8 · Lo que **no** se hizo

Sin fisiología nueva, sin parámetro elegido ni calibrado, sin encender la fisiología ácido-base de GI, sin aplicar el
candidato de perfil, sin editar el perfil por omisión, sin tocar `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado; sin ampliar ninguna autoridad ni tocar ninguna concesión o instantánea
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`); sin abrir la Enmienda 6 ni modificar la 5, que sigue `CANDIDATE`;
sin elegir dueño de coordenada, perfil, magnitud ni testigo; sin revisión docente, sin IA, sin persistir nada, sin
llegar a ninguna pantalla, sin cambiar la puntuación, sin iniciar el piloto y sin despliegue a residentes.

**Las cinco filas quedan pendientes de decisión docente.** Deuda nueva: `TD-260` a `TD-263`. Filas propuestas para el
Decision File: `FD-PHYS-01` a `FD-PHYS-12`, más `FD-PHYS-04b` (la selección de la lectura de `K1`).
