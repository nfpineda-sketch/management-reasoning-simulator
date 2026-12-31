# Fase 14 · Los dos campos ausentes del panel: el soporte aplicado y la respuesta fisiológica

**Estado:** medición y conexión. **No se cambió ninguna física, ningún parámetro, ningún adaptador y ninguna
autoridad.** De los dos campos, **uno queda conectado por el número que el núcleo ya calcula** y el otro queda
**declarado no alcanzable, con la cifra que lo prueba**.

*[P14-03, 2026-12-31 · **LOS DOS VEREDICTOS SE INVIRTIERON AL MEDIRLOS DE NUEVO, Y ÉSTA ES LA VERSIÓN VIGENTE.** Las
secciones 2 y 3 de abajo son el ciclo anterior (P14-01) y se conservan porque su medición sigue siendo cierta; lo que
cambió es lo que esa medición **significa**, y eso está en las secciones **5** y **6**:*

* *`respiratory_support` **no es alcanzable**, y lo que lo prueba no es que el dispositivo no se recupere de la
  fracción: es que de las **cuatro** ramas de esa fila **una** llega al núcleo, y que con una orden de VNI el propio
  motor heredado lleva su FiO₂ a **0,60** mientras el núcleo se queda en **0,21**, con la tabla de comparación
  **certificada** registrando una divergencia de `fio2`, que declara `exact`;*
* *`work_of_breathing` **sí es alcanzable**, y **no por el canal que P14-01 midió**: los cuatro mecanismos que le
  faltan al canal de distrés del núcleo siguen faltando, pero la carga respiratoria de **esta** familia no es ese
  canal, es su **circulación**, que la misma tabla certificada declara `exact` contra `state.V`. El número es del
  núcleo; la regla que lo convierte en palabra es la del motor heredado, **llamada y no reimplementada**.]*

**Encargo que lo autoriza:** «Desarrolla también los dos campos todavía ausentes: `respiratory_support` y
`work_of_breathing`, **distinguiendo el soporte aplicado de la respuesta fisiológica**.»

## 1. La distinción es el encargo, y no se inventa aquí

El **soporte aplicado** es lo que el paciente recibe: una orden ejecutada. La **respuesta fisiológica** es lo que su
fisiología hace con ello. El propio núcleo ya tiene la distinción escrita, y de ahí se copia:

> «``fio2`` is a support setting, **not a channel**» — `clinical_core.state.CoreState`

Por eso el laboratorio gana un prefijo nuevo, `setting:`, distinto de `state:`. Un **ajuste** no se cuenta entre los
observables gobernados por el núcleo, y hay una regla nueva de la compuerta de presentación que lo impide: *lo que
el paciente recibe no es lo que su fisiología hace con ello*.

## 2. `respiratory_support` · el soporte aplicado SÍ llega, y la palabra no

La declaración anterior del campo —«ningún dominio de los nueve lo reclama: el núcleo no publica ninguna etiqueta de
soporte»— es **medidamente falsa en una de sus dos mitades**.

### El camino, medido eslabón por eslabón (`test_gi_respiratory_fields.py`, 15 pruebas, sólo lectura)

```
orden de oxígeno → MirroredAction(kind="oxygen", fio2_after)
      → gi_interventions(...) → clinical_core.interventions.oxygen.Oxygen
      → SettingChange("fio2", ...) → CoreState.fio2 → canal publicado por minuto → celda del panel
```

| comprobación | resultado |
|---|---|
| el adaptador registrado construye el contribuidor del núcleo para una cánula nasal a 4 L/min | `Oxygen(fio2=0.37)`, **0 huecos** |
| el ajuste viaja en una **sesión real** y la celda lo muestra | `respiratory_support = 0.37` (= 0,21 + 0,04 × 4) |
| sin la bandera la celda queda vacía **y lo dice** | `unavailable_because`: «NEVER filled with the legacy engine's device label» |
| el ajuste **no** sube la cifra gobernada | `governed_now` 9 → 9; `sustained` 9 → 9 |

### Por qué la celda enseña la fracción y **no** el dispositivo

La regla del motor heredado es `0,21` (aire ambiente) · `min(0,45; 0,21 + 0,04 × flujo)` (cánula nasal) · `0,50`
(mascarilla simple) · `0,85` (el resto), leída por AST de `family_engine`. **Su inversa no es una función**:

* **0,85** lo alcanzan la mascarilla con reservorio, el balón-mascarilla y un ventilador al 85 %;
* **0,45** lo alcanza una cánula nasal a **cualquier** flujo de 7 L/min en adelante, por el tope.

Y **tres de las cuatro ramas** que la sala muestra —ventilación invasiva, VNI, balón-mascarilla— **no tienen destino
en el núcleo**, lo cual declara con sus propias palabras un adaptador registrado: «bag-mask has no core target
(P2K-3 recruitment is off)». Ninguno de los seis adaptadores mapea una ventilación.

**Conclusión honesta:** el campo pasa de `NOT_PRODUCED_BY_THE_CORE` a `CORE_PRODUCES_ANOTHER_QUANTITY`, que es
exactamente lo que es —el núcleo lleva una cantidad **emparentada pero distinta**— y **no** a la clase de lo
gobernado. Deuda: `TD-912`.

## 3. `work_of_breathing` · NO es alcanzable hoy, y faltan tres piezas y una decisión

Medido sobre los **101 estados** de cada uno de los dos casos, repitiendo el insumo capturado por la primitiva única:

| qué falta | medición |
|---|---|
| **1 · no hay escritor** | `arrival_respiratory_distress` = 0,0 en los dos casos; ningún contribuidor de la familia escribe `DistressChange`; `aux.respiratory_distress` = **0,0 en los 101 estados** |
| **2 · no hay lector** | `distress_to_respiratory_drive_gain` y `distress_to_sympathetic_gain` siguen `None` en el perfil comprometido |
| **3 · no hay regla** | el núcleo lo declara: «**no WOB mapping exists**» (`clinical_core/respiratory_distress.py`) |
| **4 · la que sí se mueve es otra** | la única cantidad respiratoria del núcleo que se mueve es la **ventilación alveolar efectiva** (y sólo con el candidato de `GI-D3`); `efficiency` vale 1,0 en todos los minutos; la eficiencia mecánica vale 1,0 y el núcleo **rehúsa** otro valor sin P2S-2 |

El cuarto punto es el que decide. La decisión docente del 2026-09-21 que creó este campo mantiene **expresamente
apartadas** tres cosas (`work_of_breathing.py`): la **carga respiratoria**, el **esfuerzo visible** y la **eficacia
ventilatoria**. La única que el núcleo mueve aquí es la tercera. Enseñarla en esta celda sería **rotular mal, no
integrar**.

Y aún con el canal escrito quedarían fuera dos piezas más, sin canal, ancla ni campo de perfil en el núcleo: la
**palabra de autoría del caso** —que manda mientras el paciente está donde el caso lo dejó— y el **reloj de
agotamiento** (25 minutos cargando ≥ 1,25).

**Lo que lo cerraría:** un escritor del canal de distrés para esta familia, un lector declarado para él y una
**decisión docente** sobre la regla distrés → esfuerzo. Las tres son decisiones, no implementaciones. Deuda:
`TD-911`.

### El campo dice qué le falta, y la compuerta lo exige

Un «no producido» a secas no le dice a quien revisa si falta un escritor, una regla, una decisión o la física
entera. Desde P14-01 un campo cuya procedencia declarada es `NOT_PRODUCED_BY_THE_CORE` **tiene** que nombrar el
mecanismo que le falta (`missing_mechanism`), y la compuerta de presentación rechaza el panel si no lo hace. Hay un
control positivo que lo comprueba.

## 4. Lo que no se tocó

`clinical_core/`, `family_parser.py`, `active_order_context.py`, `family_engine.py`, `clinical_cases.py`,
`validation/`, los baselines, las concesiones, las instantáneas y los registros sellados de `docs/revision/`.
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. El laboratorio sigue **apagado por omisión** y el campo nuevo
tiene además su propia bandera, `MRS_CANDIDATE_LAB_RESPIRATORY_SUPPORT`, también apagada por omisión. Ningún
residente ve nada de esto y nada de esto entra en la puntuación.


---

## 5. `respiratory_support` · NO alcanzable, y la cifra es 1 de 4 (P14-03)

### La fila es logística, y se lee entera del motor

```python
o["respiratory_support"] = ("Invasive ventilation" if f["invasive"] else "NIV" if f["niv"]
                            else "Bag-mask ventilation" if f["bag_mask"] else f["oxygen_device"])
```

Cuatro campos del **estado del encuentro**, ninguno una variable del paciente. Barridos del árbol sintáctico de
`family_engine`, los escriben exactamente **cuatro** clases de orden —`bag_mask`, `intubation`, `niv`, `oxygen`—, y
esa lista **no se copia a mano**: el arnés repite el barrido y se pone rojo si aparece una quinta.

### Lo que P14-01 no había medido: no se pierde la palabra, se pierde la fracción

| comprobación, en una sesión real de `gi_bleed_57m` | resultado |
|---|---|
| la sala tras `Start NIV, BiPAP, IPAP 12, EPAP 5, FiO2 60%` | `respiratory_support = "NIV"` |
| el **propio motor heredado** | `oxygen_fio2 = 0,60` |
| el **ajuste que el núcleo recibió** | `fio2 = 0,21` — aire ambiente |
| la orden en la sombra | hueco declarado, `kind = "niv"`, «no core intervention for this order type yet» |
| la tabla de comparación **certificada** | divergencia de `fio2` (0,60 contra 0,21) en los minutos comparados, y `fio2` está declarada **`exact`** |

De las cuatro ramas, **una** llega al núcleo: la del oxígeno, como un **ajuste**. Las otras tres no llegan a nada, y
ninguno de los seis adaptadores registrados mapea una ventilación, invasiva o no.

**Veredicto: no alcanzable, y no por un mecanismo que falte afinar.** La fila nombra un **hecho del encuentro**;
mapear la VNI, la ventilación invasiva o el balón-mascarilla al núcleo es **fisiología nueva** y ya tiene su fila en
el registro único (`M-6`: «la intersección entre lo que la sala muestra y lo que el núcleo mapea es vacía»). La clase
`CORE_PRODUCES_ANOTHER_QUANTITY` se **mantiene**, que es lo que el campo es. Deuda: `TD-1802`.

### Lo único que sí se reparó, y es de presentación

La celda del ajuste **nombra** ahora las clases de orden de soporte que el encuentro aplicó y el núcleo no recibió, y
**dice qué significa eso para su número** (`support_not_received_by_the_core`, `support_incomplete_because`). Sin eso
la celda enseñaba `0,21` para un paciente con mascarilla al 60 %. La compuerta de presentación lo **exige**, con
control positivo.

## 6. `work_of_breathing` · SÍ alcanzable, y por la cantidad que el núcleo ya calcula (P14-03)

### Los cuatro mecanismos de la §3 siguen ausentes, y se midieron sobre OTRA vía

Todo lo de la §3 sigue siendo cierto, y se vuelve a comprobar: `aux.respiratory_distress` vale 0,0 en los 101 estados
de los dos casos, sus dos lectores siguen `None`, el núcleo declara «no WOB mapping exists», y el canal vale 0,0 en
**23 de los 25 casos anclables**, moviéndose sólo en **neumonía** (0,5), la única familia que declara un lector.

Lo que faltaba medir es que **la carga respiratoria de esta familia no es ese canal**. La decisión docente 9 del
2026-09-21 puso el determinante en cada fisiopatología —«the determinants belong to each pathophysiology rather than
to one generic variable»— y para la hemorragia digestiva el determinante es la **circulación**:

```python
elif family == "gi_bleed":
    effort = 1 + (circulation - 1)
...
f["respiratory_load"] = float(effort)
wob = work_of_breathing.describe(family, baseline_wob, effort, f, support)
```

### Y la circulación del motor es una cantidad del núcleo, por la tabla CERTIFICADA

```python
Variable("V_ml_eq", "exact", "mL-eq",
         lambda s: (1.0 - s["circulation"]) * LEGACY_ML_PER_CIRCULATION_UNIT,
         lambda c, d, p: c.V, ...)
```

La correspondencia **no se declara en esta capa**: la declara el núcleo, con tipo `exact`, y con **su propio** factor
(`clinical_core.derived.LEGACY_ML_PER_CIRCULATION_UNIT`). La conversión del laboratorio es su inversa exacta.

### Las cuatro piezas, y ninguna se elige aquí

| pieza | de dónde sale |
|---|---|
| el **número** | `state.V`, canal de estado que la capa ya publica por minuto |
| la **conversión** | el factor que el núcleo declara y que su tabla certificada usa |
| la **regla** carga → palabra | `work_of_breathing.describe`, **llamada**: su coeficiente por familia (3,0) y su escalera de cinco palabras no se copian |
| la **palabra de autoría** | el banco de casos (`Normal` en los dos). Sin ella se **rehúsa**: nunca se supone |

La clase es `CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE`, la misma que las dos etiquetas de perfusión y la palabra del
estado mental. **`governed_now` no se mueve** (9); `governed_now_including_pinned_labels` pasa de 9 a 10 con esta sola
bandera puesta, y el denominador sigue en 17.

### Donde las dos mitades del mandato se tocan: el reloj, que falla cerrado

`count_minute` pone el reloj a **cero** cuando hay soporte ventilatorio y `describe` devuelve `EXHAUSTED` cuando el
reloj llega a 25 minutos. El soporte del motor son `invasive`, `niv` y `bag_mask`, y **el núcleo no recibe ninguno**.
De modo que:

* mientras la ventana de 25 minutos **no** esté llena, la palabra es **demostrablemente** independiente del soporte,
  porque el soporte sólo pone el reloj a cero y nunca lo sube;
* en cuanto la ventana se llena, la palabra **depende de un dato que el núcleo no tiene**, y ese minuto se **rehúsa**
  nombrando el motivo —no «no viajó»—.

No es una guarda vacua: en una corrida real de 180 minutos sin tratar se rehúsan **58 de 181** minutos.

### Las dos direcciones de la distinción, medidas

| sentido | medición |
|---|---|
| **soporte sin cambio de trabajo** | una orden de oxígeno lleva el ajuste de 0,21 a 0,37 y la palabra del esfuerzo **no cambia** |
| **cambio de trabajo sin cambio de soporte** | sin ninguna orden de soporte la palabra pasa de `Normal` a `Mildly increased` en el minuto **63**, con el ajuste fijo en 0,21 |

### El hallazgo que no se esconde: la palabra del núcleo puede no ser la de la sala

En 120 minutos sin tratar la sala reporta **«Exhausted: shallow and ineffective effort»** (su circulación llega a
1,36 y su reloj a 36 minutos) y el número del núcleo da **«Mildly increased»** (carga 1,2943, con **22** minutos por
encima del umbral y nunca los **25 consecutivos**). **La causa no es la regla de la etiqueta: es el volumen**, y la
divergencia de `V_ml_eq` ya está **declarada por el propio golden** del repositorio como
`PARTIALLY_EXPLAINED_DIVERGENCE`. Al final de la corrida larga valen ~0,066 unidades de circulación, que son **tres
minutos de reloj**. No se repara aquí. Deuda: `TD-1801`, con una prueba que se pone roja si las dos palabras vuelven
a coincidir sin que nadie lo haya medido.

### Y una consecuencia aguas abajo, medida y declarada

El vigía de sustitución de `docs/PHASE12_GI_EFFECTIVE_MATRIX.md` pasa de **2** sustituciones silenciosas a **3**: la
sala enseña ahora la palabra del heredado bajo el nombre clínico de una cantidad que el núcleo **sí** calcula, y nada
de lo que se ve ni de lo que queda registrado dice de qué motor viene. Es la **misma** decisión docente que `TD-1005`,
con un tercer campo dentro. No se repara aquí.

### Lo que queda abierto, y no se responde

Si la carga respiratoria de esta familia **debe** leerse como su carga circulatoria (`TD-1800`). El núcleo pone la
carga respiratoria en su propio canal, que en esta familia no tiene escritor ni lector —`S-3` / `TD-453`— y vale 0,0
en 23 de los 25 casos anclables. Que el motor heredado derive el esfuerzo de la circulación es **su** decisión de
modelado; esta capa la **transporta con su procedencia dentro** y la pregunta viaja en el propio dato
(`work_of_breathing_witness.open_question`).

## 7. Lo que no se tocó (P14-03)

`clinical_core/`, el lector, `family_engine.py`, `family_parser.py`, `active_order_context.py`, `clinical_cases.py`,
`cognitive_generator.py`, `validation/`, los baselines, las concesiones, las instantáneas, `runtime_authority.py`,
`perfusion_view/grant.py`, `docs/PHASE14_FOTO_ANTES_GI.json` y los registros sellados de `docs/revision/`.
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. Ninguna enmienda se abrió ni se promovió. La bandera del campo
nuevo, `MRS_CANDIDATE_LAB_WORK_OF_BREATHING`, está **apagada por omisión** como las otras cuatro del laboratorio.
Ningún residente ve nada de esto y nada de esto entra en la puntuación. Medición: `test_gi_work_of_breathing.py`
(25 pruebas).
