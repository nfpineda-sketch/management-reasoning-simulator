# `R1-04` · la siguiente integración del edema pulmonar hipertensivo

**Qué es.** El ciclo de anticipación y reevaluación de `R1-04` ya está jugado y publicado sobre el motor heredado, y
aquí **no se rehace**: lo que esta línea mide es la **siguiente** integración —qué de ese ciclo podría llevar hoy el
núcleo común— y si las intervenciones tienen **horizonte temporal suficiente**, en los dos motores, con el número.

**La fisiología no se tocó, y es la mitad del encargo.** Ni un parámetro elegido o calibrado, ni un testigo de la
región de descongestión escogido, ni un horizonte alargado, ni una orden mapeada al núcleo. Donde el horizonte no
alcanza está **el número**, no un arreglo.

**Qué no es.** No es una pantalla. No abre esta familia a la lista de familias vivas de la sombra, no elige ningún
testigo, no aprueba ningún marco, no declara ninguna oportunidad, no firma nada y no puntúa nada.

**Derivado, no escrito a mano.** Cada cifra sale de la medición que la produce, y ninguna se teclea.

## 0 · La respuesta, en cuatro frases

**El horizonte no es lo que falta.** De las órdenes con que este ciclo se juega, la sala muestra 3 dentro del alcance
medido, y todas con lectura posterior con qué reevaluarlas: el ciclo de anticipación y reevaluación **se puede jugar
hoy**, y de hecho está jugado.

**Lo que falta es un blanco en el núcleo.** La intersección entre lo que la sala muestra y lo que el núcleo mapea es
**vacía**: la sala muestra ventilación no invasiva, nitroglicerina en infusión, cristaloide y el núcleo mapea oxígeno
suplementario. Mientras eso sea así, el ciclo no se puede llevar al núcleo común, y no por el reloj.

**El núcleo tampoco lee todo lo que el ciclo declara.** De las 24 expectativas comprobables que las seis trayectorias
declaran, 4 nombran el **trabajo respiratorio**, que el núcleo no lee en ningún canal, y 2 nombran la **presión
sistólica**, que en el núcleo de esta familia **no se mueve** en los 60 minutos medidos.

**Y la región de descongestión no es observable a este horizonte.** Con la terapia en el minuto 0 los tres testigos
dan **1 lectura distinta de 3**; con la terapia en el minuto 30, **2 de 3**. La ordenación por dosis que el núcleo
demuestra está medida a 180 minutos y el encuentro tiene 60. Se dice con el número; no se estira el encuentro.


## 1 · Lo que el ciclo declara esperar, y quién lo lee

Las variables no las elige este documento: se leen de las expectativas que las propias trayectorias declararon
**antes** de conocer el resultado. Si el núcleo no lee una de ellas, el ciclo no se puede llevar al núcleo tal como
está escrito, y eso es una propiedad de las trayectorias.

| variable | expectativas que la nombran | dirección declarada | ¿la lee el núcleo? | canal del núcleo |
|---|---|---|---|---|
| respiratory_rate | 10 | falls | sí | `respiratory_rate` |
| sbp | 2 | falls | sí | `sbp` |
| spo2 | 8 | rises | sí | `spo2` |
| work_of_breathing | 4 | changes | **no** | — |

**El campo que el núcleo no tiene.** work_of_breathing: no hay canal del núcleo que lo lea, y por eso se nombra en vez
de buscarle uno parecido. La presión sistólica sí la lee, y la sección 3 mide que en esta familia no la mueve.

## 2 · Qué órdenes del ciclo tienen blanco en el núcleo

El adaptador registrado es el que correría si esta familia entrara a la sombra. El de desarrollo existe fuera de línea
y lleva un testigo de una región declarada: **ninguno está elegido**.

| orden | ¿la declara la familia? | ¿la mapea el adaptador registrado? | ¿la mapea el de desarrollo? | hueco declarado |
|---|---|---|---|---|
| ventilación no invasiva | sí | **no** | **no** | NIV, bag-mask and intubation have no core target (P2K-3 recruitment is off) |
| nitroglicerina en infusión | sí | **no** | sí | the decongestive writer is a construction parameter of EdemaCongestion, not a mapped runtime action |
| diurético intravenoso | sí | **no** | sí | the decongestive writer is a construction parameter of EdemaCongestion, not a mapped runtime action |
| oxígeno suplementario | no | sí | sí | — |
| cristaloide | no | **no** | **no** | — |

El adaptador registrado es `pulmonary_edema/P3-141`, con la bandera de familia viva en no y una tasa de descongestión
de 0 por minuto; la familia **no** está en la lista de familias vivas de la sombra, que hoy son `gi_bleed`, `opioid`.

Los testigos de la región de descongestión son `CENTER_REFERENCE` = 0,005/min, `HIGH` = 0,01/min, `LOW` = 0,0025/min,
en la región 0.0025–0.01. Los tres son testigos de prueba de una región de desarrollo declarada: ninguno está elegido,
ninguno está calibrado y esta línea no elige ninguno.

## 3 · Si el horizonte alcanza, en cada motor

`R1-04` necesita dos cosas de una intervención: que **se vea**, y que **quede lectura posterior** con qué reevaluarla.
Una intervención que sólo se viera en el último minuto medido no se podría reevaluar, y por eso son dos columnas y no
una.

| orden | primera diferencia en la sala | veredicto en la sala | primera diferencia en el núcleo | veredicto en el núcleo |
|---|---|---|---|---|
| ventilación no invasiva | 5 | se ve y queda lectura posterior | — | **el motor no tiene blanco** para esta orden |
| nitroglicerina en infusión | 5 | se ve y queda lectura posterior | — | **el motor no tiene blanco** para esta orden |
| diurético intravenoso | — | **no se ve** dentro del alcance medido | — | **el motor no tiene blanco** para esta orden |
| oxígeno suplementario | — | no está en la tabla de horizonte publicada de este motor | 1 | se ve y queda lectura posterior |
| cristaloide | 5 | se ve y queda lectura posterior | — | **el motor no tiene blanco** para esta orden |

**La intersección.** Lo que la sala muestra con lectura posterior: ventilación no invasiva, nitroglicerina en
infusión, cristaloide. Lo que el núcleo mapea: oxígeno suplementario. En las dos: **ninguna**.

**Qué significa.** Las órdenes con que el ciclo de `R1-04` se juega de verdad son las que la sala muestra; la única
que el núcleo mapea hoy no está entre ellas. Mientras la intersección sea vacía, el ciclo no se puede llevar al
núcleo: no es un problema de horizonte, es que no hay blanco.

**Y el diurético, que es el caso incómodo.** En la sala no se separa de esperar sin intervenir en ninguna variable
hasta el minuto 60; en el núcleo no hay blanco que medir con el adaptador registrado. Es una propiedad de lo que este
simulador modela a ese horizonte, y no una afirmación clínica sobre ese tratamiento.

## 4 · El ciclo en sus cinco formas, contado y no supuesto

Las cuatro primeras formas viven en los ejes ya publicados y se **citan**. La quinta —la necesidad de modificar— no es
un veredicto nuevo del eje: es una lectura **derivada** de dos cosas que ya están medidas, y por eso se dice aparte.

**La regla de la quinta forma.** Un turno obliga a modificar cuando lo declarado no ocurrió —el veredicto no es
`CONCORDANT`— y además, en el campo que el turno declaró, la lectura del minuto comprobado no está mejor que la del
arribo. Sin umbral: sólo la dirección. Continuar igual no tiene con qué justificarse.

| forma | con qué eje se contesta | veredicto | turnos medidos |
|---|---|---|---|
| respuesta concordante | `against_the_expectation` | `CONCORDANT` | 6 (TRAJ-R1-04-A turno 1, TRAJ-R1-04-A turno 2, TRAJ-R1-04-B turno 2, TRAJ-R1-04-D turno 2, TRAJ-R1-04-E turno 2, TRAJ-R1-04-F turno 1) |
| respuesta parcial | `against_the_expectation` | `PARTIAL` | 1 (TRAJ-R1-04-B turno 1) |
| respuesta ausente | `against_waiting` | `INDISTINGUISHABLE` | 2 (TRAJ-R1-04-C turno 1, TRAJ-R1-04-E turno 1) |
| deterioro inesperado | `against_the_expectation` | `OPPOSITE_TO_THE_EXPECTED` | 3 (TRAJ-R1-04-C turno 1, TRAJ-R1-04-D turno 1, TRAJ-R1-04-E turno 1) |
| necesidad de modificar | `fifth_form` | `THE_RESPONSE_OBLIGES_A_CHANGE` | 4 (TRAJ-R1-04-B turno 1, TRAJ-R1-04-C turno 1, TRAJ-R1-04-D turno 1, TRAJ-R1-04-E turno 1) |

**Un veredicto que el eje no emite aquí.** Ninguna de las seis trayectorias produce `NONE_OF_THE_EXPECTED`. La
«respuesta ausente» que el encargo nombra existe en este material, pero vive en el segundo eje —la lectura idéntica a
no haber intervenido—, no en el primero. Un veredicto que el eje no emite no se fabrica.

| trayectoria | frente a lo declarado | frente a esperar | ¿cambió el manejo? | ¿hay comparación en el registro? |
|---|---|---|---|---|
| `TRAJ-R1-04-A` | `CONCORDANT`, `CONCORDANT` | `DISTINGUISHABLE`, `DISTINGUISHABLE` | no | sí |
| `TRAJ-R1-04-B` | `PARTIAL`, `CONCORDANT` | `DISTINGUISHABLE`, `DISTINGUISHABLE`, `DISTINGUISHABLE` | sí | sí |
| `TRAJ-R1-04-C` | `OPPOSITE_TO_THE_EXPECTED` | `INDISTINGUISHABLE`, `INDISTINGUISHABLE`, `INDISTINGUISHABLE` | no | sí |
| `TRAJ-R1-04-D` | `OPPOSITE_TO_THE_EXPECTED`, `CONCORDANT` | `DISTINGUISHABLE`, `DISTINGUISHABLE`, `DISTINGUISHABLE` | sí | sí |
| `TRAJ-R1-04-E` | `OPPOSITE_TO_THE_EXPECTED`, `CONCORDANT` | `INDISTINGUISHABLE`, `DISTINGUISHABLE`, `DISTINGUISHABLE` | sí | sí |
| `TRAJ-R1-04-F` | `CONCORDANT` | `DISTINGUISHABLE`, `DISTINGUISHABLE` | no | no |

**Y lo que el ciclo enseña de verdad.** De los 4 turnos en que la respuesta obliga a modificar, el curso cambió
después en 3 y **no** cambió en 1 (`TRAJ-R1-04-C`). Ese contraste es la oportunidad educativa, y está en el material
sin haberlo fabricado.

## 5 · Qué necesita la siguiente integración, con su medida

Ninguna de estas decisiones se toma aquí. Cada una va con el número que la mide, para que se pueda discutir sobre una
cifra y no sobre una impresión.

### `FD-FAM2-02` · Un blanco en el núcleo para las órdenes con que este ciclo se juega.

* *Medido:* La intersección entre lo que la sala muestra y lo que el núcleo mapea es vacía: la sala muestra
  ventilación no invasiva, nitroglicerina en infusión, cristaloide y el núcleo mapea oxígeno suplementario.
* *La decisión pendiente:* Mapear la ventilación no invasiva al núcleo exige encender el reclutamiento, que está
  apagado; mapear la nitroglicerina y el diurético exige elegir una tasa de descongestión. Las dos son decisiones
  docentes y de arquitectura.

### `FD-FAM2-03` · Un canal de presión que se mueva en esta familia dentro del núcleo.

* *Medido:* La presión sistólica del núcleo es la misma al minuto 60 con oxígeno y sin él (constante), mientras dos
  expectativas del ciclo declaran que la sistólica baje.
* *La decisión pendiente:* Si la poscarga de esta familia entra en el núcleo, y con qué mecanismo. No se propone
  ninguno aquí.

### `FD-FAM2-04` · Una lectura del trabajo respiratorio en el núcleo.

* *Medido:* De las 24 expectativas que las trayectorias declaran, 4 nombran el trabajo respiratorio
  (work_of_breathing) y el núcleo no lo lee en ningún canal.
* *La decisión pendiente:* Si el trabajo respiratorio es un observable del núcleo o se queda en la sala.

### `TD-352` · La región de descongestión no es observable dentro del encuentro.

* *Medido:* Con la terapia en el minuto 0 los tres testigos dan 1 lectura(s) distinta(s) de 3; con la terapia en el
  minuto 30, 2 de 3. La ordenación por dosis que el núcleo demuestra está medida a 180 minutos, y el encuentro tiene
  60.
* *La decisión pendiente:* Nada que esta línea pueda cerrar: elegir un testigo es una decisión docente y alargar el
  encuentro es otra. El horizonte se dice con el número y no se estira.

## 6 · Lo que esta línea no hizo

- No tocó la fisiología: ni un parámetro elegido o calibrado, ni `clinical_core/`, ni el lector, ni
  `family_parser.py`, ni `active_order_context.py`, ni `validation/`, ni los baselines, ni ningún registro sellado
  de `docs/revision/`.
- No eligió ni calibró ningún testigo de la región de descongestión, y no mapeó ninguna orden nueva al núcleo.
- No abrió esta familia a la lista de familias vivas de la sombra, no amplió ninguna autoridad y
  `COMMON_CORE_RUNTIME_AUTHORITY` sigue apagada.
- No alargó el encuentro para que la región de descongestión se viera, ni acortó ningún horizonte.
- No cambió ninguna pantalla, no declaró ninguna oportunidad en el banco y no escribió nada en ningún almacén de
  revisión.
- No rehizo el ciclo publicado: lo lee, lo cuenta y le añade la quinta forma, derivada de lo ya medido.
- No usó ningún modelo de lenguaje en ninguna ruta.


---

## Apéndice técnico

- **De dónde sale cada cosa.** El horizonte de la sala, de `test_case_trajectories.horizons_of_case`,
  **reutilizado**; el ciclo, de `test_case_trajectories.play_trajectory` sobre las trayectorias ya escritas, con
  los dos ejes ya publicados; las corridas del núcleo, de `test_management_generalization._run`, que es el camino
  que esta capa ya tiene para correr el núcleo fuera de línea; los adaptadores y los testigos, leídos de
  `runtime_shadow_families`. Nada se reimplementa.
- **Cómo se mide el horizonte en el núcleo.** El mismo arribo, el mismo perfil y los mismos minutos, con la orden y
  sin ella; el horizonte de un canal es el primer minuto en que las dos corridas difieren. El único umbral es el de
  coma flotante (1e-09).
- **Qué lleva una orden además de su clase.** El oxígeno sin una fracción inspirada distinta de la del aire
  ambiente no es una orden de oxígeno sino la misma corrida, así que se le pasa la suya. Está declarado en
  `ORDER_PAYLOAD` y no escondido en una llamada.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad y sin reloj. Dos corridas dan los mismos bytes y una prueba
  lo compara.
- **Deuda que este documento nombra.** `TD-352`, que esta línea abre, y las decisiones `FD-FAM2-02` a
  `FD-FAM2-04`.
- **Huella de lo medido:**

  - `edema_r1_04_integration_v1` → `d6d8495be003638ee6aea616975300c8471f9a55d0c6b7044763b2e9c1b7f86e`

**Sin:** fisiología nueva, parámetro o testigo elegido, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado; sin ampliar ninguna autoridad; sin abrir ninguna familia a la sombra; sin
cambiar ninguna pantalla; sin IA; sin puntaje, ranking ni tabla de posiciones; sin iniciar el piloto.
