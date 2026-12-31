# Matriz única de promoción de las diez enmiendas de destino de la Fase 6

**Generado** por `test_phase6_promotion_matrix_analysis.render()`. **No editar a mano:** se regenera.

**Fecha:** 2026-12-28 · **Mandato:** punto 1 · **Estado:** recomendación razonada, **ninguna decisión tomada** (`decided: False` en las diez filas)

## 1. El orden recomendado

Los tres criterios del mandato, cada uno medido y no opinado:

- utilidad transversal: a cuántas familias del banco alcanza
- madurez: si hay trayectoria de paciente completo y cuántas magnitudes faltan
- dependencia: de cuántas otras enmiendas depende

| # | Enmienda | Familias | Parámetros pendientes | ¿Paciente completo? | Depende de | ¿Promover ahora? |
|---|---|---|---|---|---|---|
| 1 | `AMENDMENT_6_CONSCIOUSNESS` | 6 | 0 | **sí** | 0 | **SÍ** |
| 2 | `AMENDMENT_6_HAEMORRHAGE` | 2 | 0 | **sí** | 0 | **SÍ** |
| 3 | `AMENDMENT_6_CONDUCTION` | 1 | 5 | **sí** | 0 | **SÍ** |
| 4 | `AMENDMENT_6_ARRIVAL_STATE` | 6 | 1 | no | 1 | no |
| 5 | `AMENDMENT_6_SOURCE_CONTROL` | 3 | 2 | **sí** | 1 | no |
| 6 | `AMENDMENT_6_CIRCULATORY_COLLAPSE` | 5 | 2 | no | 2 | no |
| 7 | `AMENDMENT_6_LACTATE` | 5 | 3 | no | 2 | no |
| 8 | `AMENDMENT_9_CONSCIOUSNESS_RECOVERY` | 2 | 2 | no | 2 | no |
| 9 | `AMENDMENT_6_THORACIC` | 1 | 2 | no | 2 | no |
| 10 | `AMENDMENT_8_INTRAVASCULAR_BALANCE` | 2 | 2 | **sí** | 3 | no |

**Recomiendo promover 3 de 10**, no todas: `AMENDMENT_6_CONSCIOUSNESS`, `AMENDMENT_6_HAEMORRHAGE`, `AMENDMENT_6_CONDUCTION`. Las tres tienen **cero dependencias** y un **paciente completo** con el que juzgarlas; las dos primeras no piden **ninguna** magnitud nueva.

## 2. El paciente completo que se puede recorrer aquí mismo

La enmienda de la conducción es la única cuyo paciente completo se recorre en esta misma medición (`bradycardia_hyperk_63m`, calcio al minuto 5). Las demás remiten a trayectorias ya publicadas.

| Minuto | K (mmol/L) | Reposo (mV) | Umbral (mV) | Distancia | Deterioro | Estado |
|---|---|---|---|---|---|---|
| 4 | 7.6 | -83.7 | -70.0 | 13.7 | 0.315 | `slowed` |
| 7 | 7.6 | -83.7 | -63.0 | 20.0 | 0.000 | `intact` |
| 20 | 7.6 | -83.7 | -63.0 | 20.0 | 0.000 | `intact` |
| 40 | 7.6 | -83.7 | -70.0 | 13.7 | 0.315 | `slowed` |

El potasio **no se mueve en ninguna fila** y el reposo tampoco: sólo el umbral. La conducción se recupera con el potasio todavía en 7,6 y vuelve al punto de partida cuando el calcio se agota. Eso es lo que distingue al calcio de lo que baja el potasio, y es la razón de que no sea intercambiable.

## 3. La matriz, enmienda por enmienda

### 1. `AMENDMENT_6_CONSCIOUSNESS`

**Módulos:** `consciousness` · **Canales:** N · **Familias (6):** `gi_bleed`, `acs`, `pulmonary_edema`, `pulmonary_embolism`, `opioid`, `asthma`

**Mecanismo que incorpora**
- la composición de causas independientes de deterioro de consciencia

**Fundamento fisiológico y evidencia**

- *Mecanismo establecido:*
  - varias causas pueden deprimir la consciencia a la vez y por vías distintas
  - una causa que baja la entrega de oxígeno al cerebro y una que lo deprime directamente no son la misma cosa y no se cancelan
- *Inferencia razonada:*
  - que esas causas se compongan como independientes —una sola basta— en vez de sumarse
- *Decisión de modelado — **no** evidencia:* ninguna.

**Parámetros pendientes:** 0 — ninguno.


**Rango de sensibilidad estudiado.** Recorrido: las diez corridas de desarrollo ya publicadas, con el canal neurológico común en cero en las veinte trayectorias de la etapa 3B. Resultado: la vía difusiva AGRAVA y nunca INICIA, y los 120 minutos de carga cerebral sobre pacientes que compensaban pasaron a 0.

**Trayectorias representativas.** SÍ, pacientes completos: las veinte trayectorias de la etapa 3B leen la consciencia en las tres lecturas que conviven. Ninguna persona docente las ha revisado con esta pregunta.

**Dependencias:** ninguna.

**Recomendación razonada.** Promover PRIMERO, y es la única de las diez que recomendaría promover ya. No pide ninguna magnitud nueva —su tabla de decisiones de modelado está vacía—, beneficia a seis de las familias migradas, y su bloqueo no es un número sino una unificación: hoy conviven tres lecturas de la consciencia y el canal común vale cero en las veinte trayectorias. Promoverla ES resolver `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`, no esperarla.

**Criterio de aceptación.** que las tres lecturas que hoy conviven queden reducidas a una; que el canal neurológico común deje de valer cero donde la fisiología dice que no debería; y que ninguna familia cambie su presentación clínica sin que una persona docente lo revise

**Criterio de retiro de la capa experimental**
- el núcleo compone las causas de consciencia y las tres lecturas se unifican

**Qué la bloquea hoy**
- `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta
- conviven tres lecturas de consciencia y el canal neurológico compartido vale cero

### 2. `AMENDMENT_6_HAEMORRHAGE`

**Módulos:** `haemorrhage` · **Canales:** HB, V · **Familias (2):** `gi_bleed`, `trauma`

**Mecanismo que incorpora**
- la pérdida de sangre y su relación con la presión, separadas

**Fundamento fisiológico y evidencia**

- *Mecanismo establecido:*
  - la pérdida de sangre reduce el volumen y la masa de hemoglobina por separado
  - la presión se sostiene por compensación hasta que la pérdida la supera
  - transfundir repone masa de hemoglobina y volumen; el cristaloide repone sólo volumen
- *Inferencia razonada:*
  - que la pérdida sea independiente de la presión instantánea
- *Decisión de modelado — **no** evidencia:* ninguna.

**Parámetros pendientes:** 0 — ninguno.


**Rango de sensibilidad estudiado.** Recorrido: las veinte trayectorias de la etapa 3B sobre los dos casos de GI, sin tratar y con cada intervención. Resultado: sin tratar los dos motores COINCIDEN; al transfundir se separan en FC 13–15 /min, FR 8,4–9 /min y relleno capilar 2,2–2,6 s.

**Trayectorias representativas.** SÍ, pacientes completos: las veinte de la etapa 3B, con presión, FC, FR, SpO₂, relleno, hemoglobina, lactato y consciencia, con las intervenciones marcadas y la sala al lado.

**Dependencias:** ninguna.

**Recomendación razonada.** Promover en SEGUNDO lugar, después de la consciencia y antes que todas las demás. Tampoco pide magnitud nueva, y su bloqueo está acotado por medición a un punto: la divergencia es una divergencia DE TRANSFUSIÓN, no un desacuerdo general entre motores. Resolver ese punto es más barato que cualquiera de las seis que esperan un número.

**Criterio de aceptación.** que los dos motores converjan bajo transfusión en las tres variables que hoy divergen, o que una decisión docente declare cuál de los dos describe la respuesta a transfusión

**Criterio de retiro de la capa experimental**
- el núcleo deriva la pérdida y los dos motores convergen bajo transfusión

**Qué la bloquea hoy**
- la divergencia de transfusión entre motores sigue abierta (etapa 3B)

### 3. `AMENDMENT_6_CONDUCTION`

**Módulos:** `bradycardia`, `membrane_excitability` · **Canales:** K, N · **Familias (1):** `bradycardia`

**Mecanismo que incorpora**
- potasio, conducción, ritmo y reserva cronotrópica utilizable
- la distancia reposo↔umbral: el potasio mueve el reposo, el calcio mueve el umbral. Va en la MISMA enmienda que la conducción porque es su sustrato, no un mecanismo aparte

**Fundamento fisiológico y evidencia**

- *Mecanismo establecido:*
  - el potasio extracelular fija el potencial de reposo (Nernst)
  - un reposo menos negativo inactiva los canales rápidos de sodio y enlentece la conducción
  - el calcio desplaza el umbral SIN cambiar la concentración de potasio
  - el efecto del calcio es rápido y transitorio; el de los que mueven potasio, más lento
  - un bloqueo AV de tercer grado interrumpe la conducción por una vía estructural, no farmacológica ni electrolítica
- *Inferencia razonada:*
  - que la conducción se deje describir por una sola cantidad, la distancia reposo↔umbral normalizada, en vez de por el curso temporal del potencial de acción
- *Decisión de modelado — **no** evidencia:*
  - la pendiente del desplazamiento del reposo por mmol/L
  - el potasio desde el que el reposo empieza a moverse
  - el tamaño del desplazamiento del umbral por dosis de calcio
  - el inicio y la duración del efecto del calcio
  - el bloqueo farmacológico que cada causa implica

**Parámetros pendientes:** 5

- la pendiente del desplazamiento del reposo por mmol/L
- el potasio desde el que el reposo empieza a moverse
- el tamaño del desplazamiento del umbral por dosis de calcio
- el inicio y la duración del efecto del calcio
- el bloqueo farmacológico que cada causa implica

**Rango de sensibilidad estudiado.** Recorrido: potasio de 5,5 a 9,0 mmol/L en los tres testigos, y el curso del calcio minuto a minuto de 4 a 45. Resultado: los tres testigos dan tres lecturas distintas en todo el rango (la magnitud es material), y NINGUNO llega a bloqueo completo en el límite del canal.

**Trayectorias representativas.** SÍ, paciente completo: `bradycardia_hyperk_63m` con calcio al minuto 5, cinco minutos observados. El reposo no se mueve en ninguna fila, sólo el umbral; la conducción se recupera con el potasio en 7,6 y vuelve al punto de partida al minuto 40. Los otros tres pacientes de la familia tienen lectura, no curso temporal.

**Dependencias:** ninguna.

**Recomendación razonada.** Promover en DOS pasos y no en uno. Paso 1, el bloqueo estructural: no exige elegir ninguna magnitud —un bloqueo declarado interrumpe la conducción por definición— y repara un defecto demostrado, que el bloqueo AV completo se leyera como conducción intacta. Paso 2, la membrana, SÓLO después de que una decisión clínica resuelva cuál de las dos lecturas del potasio vale: promoverla antes dejaría dos lecturas de la misma cantidad dentro del núcleo, que es lo que el núcleo no puede tener.

**Criterio de aceptación.** que el bloqueo estructural declarado produzca bloqueo completo y el escape del propio paciente; que una sola lectura del potasio quede elegida; y que las dos vías compongan como causas independientes, sin sumarse

**Criterio de retiro de la capa experimental**
- un módulo del núcleo escribe `Channel.K` y la conducción sale de esta capa
- una decisión clínica elige una de las dos lecturas del potasio y el núcleo escribe `Channel.K` con la membrana como sustrato de la conducción

**Qué la bloquea hoy**
- el bloqueo farmacológico de dos casos es un candidato de la capa, no un dato del banco
- el efecto del calcio sobre la conducción es una decisión clínica no tomada
- tres de los cuatro casos no declaran potasio
- hay DOS lecturas de cuánto deteriora el potasio la conducción —la rampa ya publicada y esta membrana— y divergen; `TWO_READINGS_OF_THE_SAME_QUANTITY.chosen` es None
- ningún testigo de la membrana llega a bloqueo completo en el límite del canal (9,0 mmol/L), y un potasio de 9,0 sí puede producirlo: corregirlo exige elegir una magnitud
- las cuatro magnitudes (pendiente del reposo, inicio, desplazamiento del umbral, duración del calcio) son candidatos con tres testigos y ninguno elegido

### 4. `AMENDMENT_6_ARRIVAL_STATE`

**Módulos:** `arrival_deficit` · **Canales:** L, V · **Familias (6):** `gi_bleed`, `trauma`, `acs`, `pulmonary_embolism`, `pneumonia`, `anaphylaxis`

**Mecanismo que incorpora**
- el déficit de volumen y la deuda previos al encuentro, declarados por el caso

**Fundamento fisiológico y evidencia**

- *Mecanismo establecido:*
  - un paciente llega con un déficit ya acumulado, no en su estado basal
  - la deuda previa al encuentro condiciona la respuesta a la primera intervención
- *Inferencia razonada:*
  - que el déficit de llegada se pueda declarar como una cantidad del caso en vez de derivarse de su historia
- *Decisión de modelado — **no** evidencia:*
  - la severidad de llegada de cada caso, que hoy ningún caso del banco declara

**Parámetros pendientes:** 1

- la severidad de llegada de cada caso, que hoy ningún caso del banco declara

**Rango de sensibilidad estudiado.** Recorrido: 42 combinaciones admisibles de las bandas candidatas de la familia de GI. Resultado: SÓLO 1 cumple la regla de ±5 /min y NINGUNA reproduce los 124 /min del varón, de modo que la frecuencia cardíaca NO es promovible por declaración.

**Trayectorias representativas.** NO como paciente completo. Hay un barrido de 42 combinaciones y dos casos, pero ninguna trayectoria de un paciente con su estado de llegada declarado: haría falta una variante del banco que lo declare, y el mandato autorizó crearla.

**Dependencias:** `AMENDMENT_6_HAEMORRHAGE`

**Recomendación razonada.** NO promover todavía, y no por falta de mecanismo. El barrido ya midió que declarar la severidad de llegada no reproduce la frecuencia cardíaca de los casos reales, así que promoverla cambiaría la presentación de seis familias sin que nadie haya visto un paciente completo con el déficit declarado. Primero la variante del banco y su trayectoria; después la decisión.

**Criterio de aceptación.** que exista al menos una variante que declare su estado de llegada, con su trayectoria completa revisada, y que la frecuencia cardíaca de llegada quede explicada por un mecanismo y no por declaración

**Criterio de retiro de la capa experimental**
- el núcleo lee el déficit declarado y las variantes del banco lo declaran

**Qué la bloquea hoy**
- ningún caso del banco declara su estado de llegada: sin entrada, el mecanismo queda mudo
- la severidad de llegada es una decisión clínica agrupada para revisión (D0)

### 5. `AMENDMENT_6_SOURCE_CONTROL`

**Módulos:** `obstructed_source` · **Canales:** — · **Familias (3):** `gi_bleed`, `renal_colic`, `pneumonia`

**Mecanismo que incorpora**
- fuente obstruida, logística de la intervención y recuperación posterior, separadas

**Fundamento fisiológico y evidencia**

- *Mecanismo establecido:*
  - controlar la fuente y tratar la consecuencia son dos cosas distintas
  - entre la decisión y el control efectivo hay un tiempo, y ese tiempo es clínico
- *Inferencia razonada:*
  - que la logística se pueda separar del efecto fisiológico en etapas
- *Decisión de modelado — **no** evidencia:*
  - los tiempos de cada etapa
  - la disponibilidad de cada recurso

**Parámetros pendientes:** 2

- los tiempos de cada etapa
- la disponibilidad de cada recurso

**Rango de sensibilidad estudiado.** Recorrido: los cinco desenlaces del control definitivo desde un calendario por minuto, en la familia de GI. Resultado: los cinco se obtuvieron SIN ajustar ningún número.

**Trayectorias representativas.** SÍ, parcial: los diez caminos de la traza de manejo de GI llegan a la frontera del control de la fuente, y los cinco desenlaces están medidos. Falta la trayectoria con perfiles de logística distintos, que es lo que el mandato pide.

**Dependencias:** `AMENDMENT_6_HAEMORRHAGE`

**Recomendación razonada.** NO promover la logística; SÍ adelantar los perfiles sintéticos. Los 5 desenlaces del procedimiento ya están medidos desde 1 solo calendario por minuto y sin ajustar ningún número, así que el mecanismo está maduro; lo que falta son los tiempos, y el mandato dice que no se asuma que todos los hospitales funcionan igual y autoriza perfiles sintéticos explícitos mientras no haya caracterización verificada. Esos perfiles se pueden construir y medir sin promover nada, y son lo que hace falta antes de decidir ningún tiempo.

**Criterio de aceptación.** que existan perfiles de recursos y tiempos configurables y declarados como sintéticos; y que ninguna recuperación sea inmediata por construcción

**Criterio de retiro de la capa experimental**
- existe una caracterización institucional verificada y el núcleo modela la fuente

**Qué la bloquea hoy**
- los perfiles de logística hospitalaria son sintéticos explícitos, sin caracterización verificada
- no hay recuperación inmediata y el curso posterior exige magnitudes

### 6. `AMENDMENT_6_CIRCULATORY_COLLAPSE`

**Módulos:** `collapse` · **Canales:** P, V · **Familias (5):** `gi_bleed`, `trauma`, `acs`, `anaphylaxis`, `pulmonary_embolism`

**Mecanismo que incorpora**
- la frontera del colapso circulatorio, compuesta y no categórica

**Fundamento fisiológico y evidencia**

- *Mecanismo establecido:*
  - el colapso circulatorio es un continuo con un punto a partir del cual la compensación deja de sostener la perfusión
- *Inferencia razonada:*
  - que ese punto se componga de varias cargas en vez de declararse como un umbral
- *Decisión de modelado — **no** evidencia:*
  - dónde está la frontera
  - el peso de cada carga que la compone

**Parámetros pendientes:** 2

- dónde está la frontera
- el peso de cada carga que la compone

**Rango de sensibilidad estudiado.** Recorrido: las fronteras observadas en los experimentos de trauma y hemotórax, y el censo de la séptima familia. Resultado: 0 de 10 casos declaran la regla del colapso; la congestión por precarga alcanza a 1 solo paciente del banco (`acs_70f_left_main`, el único con reserva de bomba 0,5) y ahí la apaga el dueño del agua pulmonar —20 litros de cristaloide dejan su agua pulmonar igual que 0—. Las fronteras de arresto son resultados EXPERIMENTALES, no clínicamente validados, por decisión docente.

**Trayectorias representativas.** NO como paciente completo bajo el mecanismo común: con 0 de 10 casos que la declaren, no hay paciente del banco que la ejercite. Haría falta que al menos un caso la declare.

**Dependencias:** `AMENDMENT_6_ARRIVAL_STATE`, `AMENDMENT_6_HAEMORRHAGE`

**Recomendación razonada.** NO promover, y es la que más lejos está de las 8: 0 de 10 casos la declaran, su frontera no está elegida y depende de 2 enmiendas que tampoco están. Promoverla hoy encendería una regla que ningún paciente ejercita, que es la peor forma de integrar un mecanismo: sin nada que la contradiga si está mal. Lo que SÍ recomiendo adelantar sin decidir nada: reparar el defecto de medición ya declarado —`congestion_visible` se cumple por empate— y declarar en un caso la reserva de bomba que hoy sólo tiene 1 de 10, que es lo que daría el primer paciente con el que ejercitarla.

**Criterio de aceptación.** que al menos un caso del banco la declare y su trayectoria completa se revise; y que la frontera salga de una decisión docente, no de reproducir el motor heredado

**Criterio de retiro de la capa experimental**
- la regla del colapso del núcleo se enciende con casos que la declaren

**Qué la bloquea hoy**
- la regla del colapso está apagada por omisión y 0 de 10 casos la declaran (`PHASE5_SEVENTH_FAMILY`)
- las fronteras observadas son resultados experimentales, no clínicamente validados

### 7. `AMENDMENT_6_LACTATE`

**Módulos:** `lactate` · **Canales:** L · **Familias (5):** `gi_bleed`, `trauma`, `pneumonia`, `anaphylaxis`, `hypoglycemia`

**Mecanismo que incorpora**
- basal fisiológica, exceso previo, producción actual, deuda y aclaramiento, separados

**Fundamento fisiológico y evidencia**

- *Mecanismo establecido:*
  - el lactato tiene una basal fisiológica, una producción actual y un aclaramiento, y son tres cosas distintas
  - un exceso acumulado antes del encuentro no es producción actual
- *Inferencia razonada:*
  - que las cinco cantidades del mandato —basal, exceso previo, producción, deuda y aclaramiento— basten para describir el curso
- *Decisión de modelado — **no** evidencia:*
  - la basal fisiológica
  - la tasa de aclaramiento
  - la conversión deuda → concentración

**Parámetros pendientes:** 3

- la basal fisiológica
- la tasa de aclaramiento
- la conversión deuda → concentración

**Rango de sensibilidad estudiado.** Recorrido: la comparación contra la fórmula heredada en `test_lactate_reference_comparison.py`. Resultado: el desacople lactato–entrega está medido y la fórmula heredada NO es la referencia fisiológica, por decisión docente del 2026-12-27.

**Trayectorias representativas.** PARCIAL: el lactato aparece en las veinte trayectorias de la etapa 3B como una de las ocho variables, pero no hay una trayectoria construida para juzgar las cinco cantidades por separado, que es lo que el mandato pide distinguir.

**Dependencias:** `AMENDMENT_6_HAEMORRHAGE`, `AMENDMENT_6_CONSCIOUSNESS`

**Recomendación razonada.** NO promover todavía. El mandato prohíbe expresamente fijar una basal común elevada sólo para evitar que el lactato baje durante una hemorragia no tratada, y las tres magnitudes que faltan son justo las que decidirían eso. Lo que SÍ recomiendo adelantar sin decidir nada: una trayectoria que muestre las cinco cantidades por separado sobre un paciente real, que es lo que hoy no existe.

**Criterio de aceptación.** que las cinco cantidades sean legibles por separado en un paciente completo; que la basal no se haya elegido para tapar un comportamiento; y que el curso sea coherente con el estado inicial

**Criterio de retiro de la capa experimental**
- el núcleo integra la concentración completa y la fórmula heredada deja de ser referencia

**Qué la bloquea hoy**
- la basal común elevada es una decisión clínica NO tomada (mandato del 2026-12-28)
- la fórmula heredada no debe constituir la referencia fisiológica

### 8. `AMENDMENT_9_CONSCIOUSNESS_RECOVERY`

**Módulos:** `consciousness_recovery` · **Canales:** N · **Familias (2):** `opioid`, `hypoglycemia`

**Mecanismo que incorpora**
- los cuatro momentos de la recuperación —causa corregida, fisiología recuperada, función observable recuperada y lesión estructural que persiste— y la recaída por una corrección que termina antes que la causa

**Fundamento fisiológico y evidencia**

- *Mecanismo establecido:*
  - la consciencia empieza a perderse unos 8 s después del último latido, y en una asistolia súbita el proceso puede tomar unos 7 s
  - la naloxona empieza a actuar en 2 min por vía intravenosa, 5 intramuscular y 10 nasal, y dura del orden de 30 a 90 min, menos que muchos opioides
  - la toxicidad opioide puede recurrir y exigir una reversión nueva hasta 187 min después de la primera dosis
  - corregir la causa, recuperar la fisiología y recuperar la función observable son tres momentos distintos, y la lesión estructural es un cuarto que no se recupera
- *Inferencia razonada:*
  - que una corrección activa levante SÓLO el pedazo del piso de llegada de su propia procedencia, de modo que la recuperación, la parcial, la persistente y la recaída emerjan de dos duraciones publicadas en vez de una constante de retorno
- *Decisión de modelado — **no** evidencia:*
  - la constante de tiempo del RETORNO de la consciencia, que ninguna fuente consultada mide para ninguna de las cinco causas
  - cuál de los tres candidatos comparables vale, si se decidiera usar uno

**Parámetros pendientes:** 2

- la constante de tiempo del RETORNO de la consciencia, que ninguna fuente consultada mide para ninguna de las cinco causas
- cuál de los tres candidatos comparables vale, si se decidiera usar uno

**Rango de sensibilidad estudiado.** Recorrido: los tres candidatos comparables, expresados como el minuto en que la mitad de la carga reversible habría desaparecido —`CAUSE_SPECIFIC` entre 2 y 10 según la vía, `SYNCOPE_SCALE` del orden de 1, `SYMMETRIC_WITH_THE_LOSS` del orden de 0,13—. Resultado: difieren entre sí por casi DOS órdenes de magnitud, así que elegir uno no es calibración sino una decisión docente; y el análisis dimensional cierra con cualquier valor, de modo que NO elige ninguno. De las 5 causas, 1 tiene duración publicada de su corrección.

**Trayectorias representativas.** NO como paciente completo. La capa recorre un curso y nada de él llega al núcleo ni a ninguna pantalla, y ningún caso del banco declara la procedencia de su piso de llegada, así que la partición que esta capa consume no tiene entrada en ningún paciente real: haría falta una variante que declare esa procedencia.

**Dependencias:** `AMENDMENT_6_CONSCIOUSNESS`, `AMENDMENT_6_ARRIVAL_STATE`

**Recomendación razonada.** NO promover, y es la única de las diez cuyo bloqueo es del estado del CONOCIMIENTO y no del repositorio: la constante de la pérdida está publicada y la del retorno no lo está para ninguna de las 5 causas. Promoverla hoy obligaría a elegir entre 3 candidatos que difieren por dos órdenes de magnitud, que es exactamente lo que el mandato prohíbe. Lo que SÍ recomiendo adelantar sin decidir nada: la recaída, que es la parte con mejor respaldo y no pide constante nueva —se sigue de que la corrección termine antes que la causa, con las dos duraciones publicadas de la naloxona—.

**Criterio de aceptación.** que la procedencia estructural NO descargue nunca, por mucho que la causa se corrija; que lo levantado y lo que queda sigan sumando el piso original; y que ninguna mejoría de la presión se lea como una recuperación de la consciencia

**Criterio de retiro de la capa experimental**
- el núcleo descarga la carga reversible con una constante que una decisión docente eligió, y la recaída se deriva de las dos duraciones en vez de esta capa

**Qué la bloquea hoy**
- la constante de tiempo de la RECUPERACIÓN no está publicada para ninguna de las cinco causas, mientras que la de la PÉRDIDA sí lo está (unos 8 s tras el último latido): la asimetría es del estado del conocimiento y no del modelo
- los tres candidatos comparables difieren entre sí por casi dos órdenes de magnitud, así que elegir uno no es calibración sino una decisión docente

### 9. `AMENDMENT_6_THORACIC`

**Módulos:** `thoracic_haemorrhage` · **Canales:** V, W · **Familias (1):** `trauma`

**Mecanismo que incorpora**
- pérdida sanguínea, reexpansión pulmonar, control de la fuente y recuperación, distinguidos

**Fundamento fisiológico y evidencia**

- *Mecanismo establecido:*
  - un hemotórax pierde sangre Y comprime el pulmón, y son dos consecuencias distintas
  - drenarlo reexpande el pulmón sin controlar la fuente
  - el control de la fuente y la recuperación fisiológica posterior son dos momentos
- *Inferencia razonada:*
  - que las cuatro cosas —pérdida, reexpansión, control y recuperación— se puedan separar en el mismo mecanismo
- *Decisión de modelado — **no** evidencia:*
  - el residual torácico
  - la velocidad de reexpansión

**Parámetros pendientes:** 2

- el residual torácico
- la velocidad de reexpansión

**Rango de sensibilidad estudiado.** Recorrido: tres magnitudes candidatas del residual torácico y las fronteras de arresto. Resultado: por decisión docente del 2026-12-28, NINGUNA de las tres se adopta, y las fronteras de arresto son resultados experimentales, no clínicamente validados.

**Trayectorias representativas.** NO como paciente completo: la familia `trauma` ya tiene adaptador y corre por el núcleo común, pero lo que corre es la pérdida de sangre; la compresión pulmonar del hemotórax y su reexpansión no tienen escritor, así que no hay ningún paciente del banco que corra por el núcleo común con ESTE mecanismo.

**Dependencias:** `AMENDMENT_6_HAEMORRHAGE`, `AMENDMENT_6_CIRCULATORY_COLLAPSE`

**Recomendación razonada.** NO promover. La decisión docente del 2026-12-28 dice expresamente que no se adopte ninguna de las tres magnitudes, y la familia no tiene adaptador: hay mecanismo y no hay paciente. Lo que sí recomiendo: la explicación mecanística que distinga las cuatro cosas, que el mandato pide y que no exige elegir ningún número.

**Criterio de aceptación.** que la familia tenga adaptador y al menos un paciente completo; que las cuatro cosas se lean por separado en su trayectoria; y que el residual salga de una decisión docente

**Criterio de retiro de la capa experimental**
- una decisión docente elige el residual y el núcleo modela el hemotórax

**Qué la bloquea hoy**
- el residual torácico NO se adopta: ninguna de las tres magnitudes (mandato del 2026-12-28)
- las fronteras de arresto son resultados experimentales, no clínicamente validados

### 10. `AMENDMENT_8_INTRAVASCULAR_BALANCE`

**Módulos:** `intravascular_balance` · **Canales:** Hb, V · **Familias (2):** `gi_bleed`, `trauma`

**Mecanismo que incorpora**
- las cinco piezas del volumen intravascular en una sola cuenta: el déficit de llegada, la pérdida persistente, la reposición, el relleno transcapilar y el control de la fuente, que no es un término sino el que CORTA el de la pérdida

**Fundamento fisiológico y evidencia**

- *Mecanismo establecido:*
  - el volumen que le falta a un paciente es el que le faltaba al llegar más el perdido desde entonces menos el retenido de lo que se le dio, y esa cuenta tiene que cerrar
  - controlar la fuente no añade volumen: corta el término de la pérdida
  - el cristaloide se retiene en una fracción pequeña y los glóbulos enteros: las dos rutas no son intercambiables
  - el relleno transcapilar repone volumen sin reponer capacidad de transporte
- *Inferencia razonada:*
  - que las cinco piezas del mandato basten para describir el curso del volumen sin un sexto término, lo cual es lo que la identidad comprueba en vez de suponerlo
- *Decisión de modelado — **no** evidencia:*
  - el equivalente de volumen por mL perdido (`ML_EQ_PER_ML_LOST` = 1,0, PROVISIONAL): no es una magnitud de esta cuenta, que no introduce ninguna, sino la que bloquea a tres de sus cinco piezas fuera del núcleo (TD-585)
  - el efecto del drenaje sobre el foco (`ABX_EFFECT_DRAINED` = 0,007), provisional por la misma razón y en la misma deuda

**Parámetros pendientes:** 2

- el equivalente de volumen por mL perdido (`ML_EQ_PER_ML_LOST` = 1,0, PROVISIONAL): no es una magnitud de esta cuenta, que no introduce ninguna, sino la que bloquea a tres de sus cinco piezas fuera del núcleo (TD-585)
- el efecto del drenaje sobre el foco (`ABX_EFFECT_DRAINED` = 0,007), provisional por la misma razón y en la misma deuda

**Rango de sensibilidad estudiado.** Recorrido: los cinco brazos (`untreated`, `crystalloid_1l`, `one_unit`, `two_units`, `combined`) sobre los dos pacientes de GI hasta el minuto 240, con los tres rincones del perfil como control de robustez. Resultado: la identidad cierra al mililitro con tolerancia de redondeo (1e-6 mL) y la retención del cristaloide va del 10,80 % al minuto 15 al 5,00 % asintótico mientras la de los glóbulos es del 100 %; la cuenta cierra hoy con CUATRO piezas y no con cinco, porque ningún caso declara su déficit de llegada (TD-586).

**Trayectorias representativas.** SÍ, pacientes completos: las diez trayectorias de `GI_INTRAVASCULAR_BALANCE_TRAJECTORIES_V1` (dos pacientes × cinco brazos), cada una como un cuadro clínico entero y agrupadas en tres preguntas que no piden ninguna cifra aislada. Ninguna persona docente ha revisado ninguna de las diez.

**Dependencias:** `AMENDMENT_6_HAEMORRHAGE`, `AMENDMENT_6_ARRIVAL_STATE`, `AMENDMENT_6_SOURCE_CONTROL`

**Recomendación razonada.** NO promover como enmienda propia, y puede que no haga falta ninguna. Lo que esta capa aporta es un CRUCE —el volumen administrado vive en el registro del contribuyente y el retenido en el libro de la sangre, y ningún módulo los leía juntos—, no una cantidad: las 8 del inventario ya están en el núcleo. Promoverla antes que las 3 enmiendas de las que depende integraría una cuenta cuyos términos siguen fuera. Lo que SÍ recomiendo adelantar sin decidir nada: la revisión docente de las diez trayectorias, que está en 0 y es lo único que falta para juzgar el cuadro clínico que la cuenta produce.

**Criterio de aceptación.** que la identidad cierre con las CINCO piezas a la vez sobre un paciente real, lo que exige que al menos un caso declare su déficit de llegada; y que las dos magnitudes provisionales salgan de una decisión docente antes de que las tres piezas entren al núcleo

**Criterio de retiro de la capa experimental**
- el núcleo lleva la cuenta completa y el banco declara el déficit de llegada de al menos un caso, de modo que los cinco términos se ejerciten sobre un paciente real

**Qué la bloquea hoy**
- tres de las cinco piezas están fuera del núcleo y las bloquea `ML_EQ_PER_ML_LOST`, una magnitud provisional que nadie eligió (TD-585)
- ningún caso del banco declara su déficit de llegada, así que ese término vale cero por falta de entrada y no por falta de mecanismo (TD-586)

## 4. Lo que esta matriz no es

- una promoción
- una elección de magnitud
- una validación clínica
- una decisión: todas las filas llevan `decided: False`

Recomendar no es elegir. Ninguna recomendación de arriba se ejecuta, ninguna se escribe en una instantánea y ninguna cambia lo que corre hoy: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y el piloto con residentes sigue pospuesto.
