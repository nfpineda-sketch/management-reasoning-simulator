# Fase 14 · Los dos campos ausentes del panel: el soporte aplicado y la respuesta fisiológica

**Estado:** medición y conexión parcial. **No se cambió ninguna física, ningún parámetro, ningún adaptador y ninguna
autoridad.** Uno de los dos campos queda **conectado**; el otro queda **declarado no alcanzable**, con los cuatro
mecanismos que le faltan medidos uno por uno.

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
