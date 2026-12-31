# Fase 14 · basal, observada y compensada son tres frecuencias, y hoy una declaración hace dos trabajos

**Alcance.** Resuelve `TD-863`, la brecha simpática de ACS, bajo el mandato del 2026-12-31. Separa la
frecuencia cardíaca **basal**, **observada** y **compensada**; comprueba su comportamiento en **deterioro,
reanimación y recuperación**; estudia la intrínseca inferida de la descomposición cronotrópica como candidato
explícito; y extiende la misma metodología a los casos de opioide y a las demás familias.

**Lo que este ciclo NO hace, empezando por las dos prohibiciones del propio mandato.** No baja el estímulo
simpático de ningún caso —se comprueba que vale lo mismo, 0,155556, en **cada** configuración experimental— y no
excluye a ningún paciente del mecanismo. No sustituye la declaración de los 58 lpm, que sigue en
`clinical_cases.py` intacta. No abre ninguna enmienda, no elige ningún testigo, no aprueba ninguna magnitud, no
declara reserva ni bloqueo en ningún caso, no registra ningún adaptador, no toca el lector, `validation/`, los
baselines, las concesiones, las instantáneas ni ningún registro sellado, no amplía ninguna autoridad
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`) y no cambia lo que ve el residente.

**Dónde está la medición.** `test_heart_rate_three_rates_analysis.py` (capa de **sólo lectura**, prefijo `test_`
a propósito para quedar fuera del censo de módulos raíz, que sigue en **370**) y su arnés
`test_heart_rate_three_rates.py`, 31 pruebas. Huella de la medición:
`e52903f1d6ea7826b300f6ed914cc9442c739b4e2eacc89a336cd5aa69a6db5f`.

---

## 1 · El diagnóstico, y es una frase

El caso declara **un** número —58 lpm— y el repositorio lo usa para **dos** cosas distintas: la frecuencia que el
paciente **muestra al llegar** y la frecuencia a la que su nodo **correría sin impulso**. Los dos números
coinciden sólo si la compensación de llegada es exactamente cero. La fisiología dice que vale 3,89 /min, no cero.

De modo que el conflicto que `TD-863` nombra **no es un problema de magnitud**: es **una declaración haciendo dos
trabajos**. No hace falta elegir entre bajar el impulso y declarar otra intrínseca, porque la pregunta no era
cuál de los dos números está mal.

Contado sobre los 30 casos anclables del banco, en tres grupos exhaustivos y disjuntos:

| grupo | casos | qué significa |
|---|---|---|
| no declara basal; el núcleo cae a la observada | **3** | `gi_bleed_57m`, `gi_bleed_72f`, `bradycardia_avb3_78f` |
| declara basal **igual** a la observada | **7** | afirma compensación de llegada **cero** |
| declara basal **por debajo** de la observada | **20** | es el único grupo que dice algo propio de su compensación |

`acs_54m_inferior` está en el segundo. Y el primero es el defecto que el mandato del 2026-12-29 ya había nombrado
por su nombre: «la frecuencia observada al ingreso no debe convertirse automáticamente en el estado fisiológico
basal».

## 2 · Las tres frecuencias ya son tres cantidades del núcleo certificado

No hubo que construirlas. `derived.derive` compone la frecuencia sinusal de **todo** minuto como
`R.rate_bpm + sympathetic_increment(...)`, y `derived.arrival_state` pone en `R.rate_bpm` la frecuencia
**intrínseca**. Las tres se **leen**, nunca se recalculan aquí:

| frecuencia | de dónde se lee | qué es |
|---|---|---|
| **basal** | `CoreState.R.rate_bpm` | lo que el corazón haría sin impulso |
| **compensada** | `Derived.pulse_rate_bpm` − `R.rate_bpm` | lo que el impulso añade |
| **observada** | `Anchors.hr` | lo que el caso declara, **al minuto 0** |

La suma de las dos primeras es la frecuencia del núcleo con exactitud de coma flotante, comprobada en los
**25** pacientes con curso medible y en los 61 minutos de cada régimen: **0** casos donde no cierre.

### 2.1 · La brecha publicada es la diferencia entre DOS compensaciones

Separadas, son dos cantidades distintas que el repositorio contaba como una:

* la **implícita por el caso**: `hr − intrinsic_sinus_rate(anchors)`, que es `arrival_sympathetic_bpm`;
* la **producida por la fisiología**: la compensada del minuto 0, que es `saturated_bpm`.

Y entonces `mismatch_bpm = modelada − implícita`, identidad que se **mide** caso por caso en vez de suponerse.
Para `acs_54m_inferior`: implícita 0,00, modelada 3,8875, desacuerdo **+3,8875**.

### 2.2 · Hoy hay TRES clases de brecha y las tres se llaman `mismatch_bpm`

Y **dos de las tres no son brechas de compensación**, así que tratarlas como una sola es la confusión en estado
puro:

| clase | casos | qué mide de verdad |
|---|---|---|
| `COMPENSATION_DISAGREEMENT` | **27** | modelada − implícita, en llegada sinusal |
| `ESCAPE_RATE_VERSUS_OBSERVED_RATE` | **1** | el escape que el núcleo lleva contra lo que el caso declara |
| `NO_GAP_BECAUSE_THE_BASAL_WAS_DEFINED_AS_THE_OBSERVED` | **2** | nada: el cero es la definición, no un acierto |

El bloqueo AV completo es la primera: `bradycardia_avb3_78f` llega a 32, el escape vale 30, la compensada vale
**0,0** —un escape no responde al impulso— y el impulso **se calcula igual** (0,370370, el mayor de su familia) y
deliberadamente no se aplica. Sus 2 /min de desajuste no tienen nada que ver con la compensación.

La tercera es la más peligrosa, porque **se lee como exactitud**: los dos casos de GI no declaran basal, el
núcleo cae a la observada y el desajuste vale 0,00. No es un acierto; es la pregunta escondida.

## 3 · Los tres regímenes, no sólo el minuto cero

Cada régimen se construye con lo que ya existe y nada se inventa por familia: el **deterioro** es el curso con
los escritores de la propia familia; la **reanimación** es ese curso con la orden de oxígeno que la familia ya
mapea —la única intervención que toda familia mapea igual, por la vía común—, al minuto 10; y la **recuperación**
son los minutos posteriores en los que la compensada cae, que es la vía de decaimiento asimétrica que el núcleo
ya tiene (`sympathetic_decay_tau_min` = 5,0).

**El resultado estructural, sobre 25 pacientes y 60 minutos:** la basal **no se movió en ninguno** y la suma fue
exacta en **todos**. La compensada lleva **todo** el cambio, en los tres regímenes. La separación no es una
propiedad del minuto 0.

**Deterioro** · `acs_54m_inferior`, basal fija en 58,0:

| minuto | 0 | 15 | 30 | 45 | 60 |
|---|---|---|---|---|---|
| compensada | 3,8875 | 4,4146 | 4,9415 | 5,4682 | **5,9947** |

**Reanimación y recuperación** · `opioid_35m`, basal fija en 68,0, oxígeno al minuto 10:

| minuto | 10 | 11 | 12 | 15 | 20 | 30 | 40 | 60 |
|---|---|---|---|---|---|---|---|---|
| compensada | 3,3323 | 2,7285 | 2,2341 | 1,2262 | 0,4511 | 0,0611 | 0,0083 | **0,0002** |

La recuperación devuelve el **100 %** de la compensada y la basal sigue siendo exactamente la que el caso
declara, antes y después. Ésa es la lectura consistente de la declaración: **68 es la frecuencia a la que este
paciente converge cuando se recupera del todo**, que es una afirmación distinta de «68 es su frecuencia de
llegada».

**Y lo que no ocurrió, dicho y no disfrazado.** De los 25, la orden es **inerte** en **11** (los seis de `acs`,
los dos de `asthma`, los tres de `hypoglycemia`), la familia de bradicardia **no la sabe leer** (`TD-982`) y sólo
en **7** la compensada cae. `acs` declara `maps = ('oxygen',)`, así que la familia del caso del mandato **no
tiene hoy ninguna intervención en la sombra que baje su impulso** y su régimen de reanimación no existe
(`TD-984`). La capa lo declara en vez de contar un régimen que no pasó.

## 4 · La intrínseca inferida: un candidato explícito, rotulado por lo que es

El mandato autoriza «revisar la declaración de frecuencia intrínseca mediante una configuración experimental
individualizada» y «estudiar una frecuencia intrínseca inferida de la descomposición cronotrópica como candidato
explícito, conservando la declaración anterior y **reconociendo que una inferencia ajustada a la frecuencia
observada no es una medición independiente**».

La configuración se construye **desde fuera** del núcleo, con `dataclasses.replace` sobre las anclas del
adaptador, que no se mutan. Resolviendo sobre la intrínseca hasta que el modelo devuelva la observada:

| caso | declarada (se conserva) | inferida | Δ | reproduce | impulso antes → después |
|---|---|---|---|---|---|
| `acs_54m_inferior` | 58,0 | **54,1125** | −3,8875 | 58,000 exacto | 0,155556 → **0,155556** |
| `opioid_35m` | 68 | **64,6677** | −3,3323 | 68,000 exacto | 0,133333 → **0,133333** |
| `opioid_67f` | 62 | **58,1125** | −3,8875 | 62,000 exacto | 0,155556 → **0,155556** |

**Esa cifra salió de ajustar a la frecuencia observada.** No es una medición de la frecuencia intrínseca de
estos pacientes: es el número que hace falta para que el modelo devuelva la cifra que el caso ya declaraba. Por
eso viaja en el código con la etiqueta
`INFERRED_BY_FITTING_THE_OBSERVED_RATE_NOT_AN_INDEPENDENT_MEASUREMENT` y con ninguna otra, y por eso **no se
propone adoptarla**.

El estímulo simpático es idéntico antes y después en los tres, comprobado sobre el resultado y no prometido en un
comentario.

## 5 · No se identifica de forma única: región admisible y testigos, ninguno elegido

Una observación —la frecuencia de llegada— contra **tres** palancas del propio paciente que la reproducen, las
tres ya certificadas y las tres ya en `Anchors`:

| palanca | qué hace | estado en el banco |
|---|---|---|
| `intrinsic_sinus_rate` | baja el basal | la declaran **27 de los 30** |
| `chronotropic_reserve_bpm` (Enmienda 4) | acota cuánto puede subir **este** paciente | **`None` en los 30** |
| `beta_blockade` | escala el incremento que el impulso pide | **0,0 en los 30** |

Un sistema de una ecuación con tres incógnitas está subdeterminado **por construcción**, no por falta de datos.
Los tres testigos, todos con el mismo estímulo de 0,155556 y todos reproduciendo la misma llegada:

| testigo | palanca | valor | reproduce | lectura clínica |
|---|---|---|---|---|
| `W_SLOWER_NODE` | intrínseca | **54,1125** | 58,000 exacto | nodo genuinamente más lento, capacidad conservada |
| `W_EXHAUSTED_RESERVE` | reserva | **→ 0⁺** | 58,001, **nunca** 58,000 | nodo a la frecuencia declarada que **no puede acelerar** |
| `W_COMPLETE_BLOCKADE` | bloqueo | **1,0** | 58,000 exacto | bloqueo cronotrópico farmacológico completo |

**La reserva sola no llega, y es estructura y no magnitud:** el incremento satura **en** la reserva, así que la
reserva la acota por arriba y sólo una reserva nula la anularía; una reserva nula no es una reserva —lo dice el
contrato de la Enmienda 4— sino una afirmación de ritmo.

**El interior es una curva**, no tres puntos: para cada reserva hay **una** intrínseca que reproduce la
observada, monótona.

| reserva | de la familia | 117,0 | 20,0 | 5,0 | 2,0 | 1,0 | 0,5 |
|---|---|---|---|---|---|---|---|
| intrínseca que reproduce 58,0 | 54,1125 | 54,1125 | 54,1594 | 54,7429 | 56,0802 | 57,0008 | 57,5000 |

### 5.1 · Lo que el curso sí identifica, y lo que no lo identifica nunca

El minuto 0 **no** separa los tres testigos: los tres dan 58,0. El **deterioro sí** separa dos clases:

| testigo | minuto 0 | 15 | 30 | 60 |
|---|---|---|---|---|
| `W_SLOWER_NODE` | 58,0000 | 58,5272 | 59,0541 | **60,1075** |
| `W_EXHAUSTED_RESERVE` | 58,0010 | 58,0010 | 58,0010 | **58,0010** |
| `W_COMPLETE_BLOCKADE` | 58,0000 | 58,0000 | 58,0000 | **58,0000** |
| la declaración de hoy, tal cual | 61,8875 | 62,4146 | 62,9415 | 63,9947 |

De modo que **un nodo que puede acelerar y otro que no se distinguen en el curso y no en la llegada**. Ésa es la
razón por la que el mandato pide mirar más allá del minuto cero, y es la medición que lo demuestra.

Pero dentro de la clase que no compensa, **una reserva que tiende a cero y un bloqueo completo anulan el mismo
término** y producen la misma serie en los 61 minutos de todo régimen: **ninguna observación de frecuencia los
separa**. Eso es una no-identificabilidad **estructural**, no un hueco de medición, y separarlos exigiría una
observación que no sea una frecuencia.

**Veredicto: `NOT_UNIQUELY_IDENTIFIED_REGION_AND_WITNESSES_PRESERVED`.** Deuda: `TD-980`.

## 6 · La extensión a opioides y a las demás familias

La misma metodología, el mismo solver, sin un camino por familia. Medida sobre los **diez** adaptadores
registrados y no sobre los seis certificados —la cifra publicada antes era 3 y 3 sobre los seis—, de los **13**
casos que reciben impulso:

**Los 6 que pierden una reproducción exacta:**

| caso | observada | implícita | modelada | brecha |
|---|---|---|---|---|
| `bradycardia_ccb_68m` | 38,0 | 0,00 | 9,9823 | **+9,9823** |
| `bradycardia_bb_54f` | 40,0 | 0,00 | 8,6917 | **+8,6917** |
| `bradycardia_hyperk_63m` | 38,0 | 0,00 | 7,9540 | **+7,9540** |
| `acs_54m_inferior` | 58,0 | 0,00 | 3,8875 | **+3,8875** |
| `opioid_67f` | 62,0 | 0,00 | 3,8874 | **+3,8874** |
| `opioid_35m` | 68,0 | 0,00 | 3,3323 | **+3,3323** |

**Los 7 que reducen una brecha previa:**

| caso | observada | implícita | modelada | brecha antes | brecha después |
|---|---|---|---|---|---|
| `pneumonia_46f` | 118,0 | 38,00 | 10,6952 | −38,00 | **−27,3048** |
| `pulmonary_embolism_61m` | 132,0 | 52,00 | 15,6433 | −52,00 | **−36,3567** |
| `anaphylaxis_29f` | 126,0 | 46,00 | 8,6794 | −46,00 | **−37,3206** |
| `pneumonia_83m` | 108,0 | 28,00 | 5,9298 | −28,00 | **−22,0702** |
| `acs_70f_left_main` | 112,0 | 32,00 | 3,1470 | −32,00 | **−28,8530** |
| `hypoglycemia_54m_thiamine` | 104,0 | 24,00 | 1,1111 | −24,00 | **−22,8889** |
| `pulmonary_embolism_33f` | 124,0 | 44,00 | 1,8516 | −44,00 | **−42,1484** |

**0** casos quedan igual.

### 6.1 · Qué los distingue, y es UN predicado que separa perfecto

No es la familia ni el diagnóstico: es **si el caso implica compensación cero**. Medido: **6 de 6** de los que
empeoran la implican cero, **0 de 7** de los que mejoran. El canal empeora exactamente a los pacientes cuyo caso
afirma que no hay compensación —los que llegan sin taquicardia, ninguno por encima de **68** /min— y mejora
exactamente a los que declaran una compensación propia —los taquicárdicos, ninguno por debajo de **104** /min.
No es una dispersión: es un predicado.

### 6.2 · El hallazgo clínico de la extensión, y no es una nota al pie

**Los tres peores desacuerdos de todo el banco son los tres pacientes que, por definición de su familia, no
pueden compensar**: bloqueo del canal de calcio, sobredosis de betabloqueante e hiperpotasemia. Los tres
declaran compensación implícita cero, el modelo les da entre 7,95 y 9,98 /min, y los tres llegan a 40 /min o
menos.

Y el núcleo tiene **dos** palancas para decir «este nodo no puede acelerar». La familia de bradicardia **no
declara ninguna**: `chronotropic_reserve_bpm` es `None` en los tres y `beta_blockade` vale **0,0** incluso en el
caso de **sobredosis de betabloqueante**.

De modo que el extremo «no puede acelerar» de la región admisible del §5 **no es una abstracción**: es la lectura
que esta familia necesita, y el campo que la expresaría es el que la Enmienda 4 ya certificó y que nadie declara.
Elegir un valor sigue siendo decisión docente, y esta capa no lo elige.

## 7 · Por qué NO se abrió una novena enmienda

El mandato la autoriza «si resulta necesaria para una representación correcta de la frecuencia basal, observada y
compensada». Medido, no lo es:

| lo que una enmienda tendría que añadir | estado medido |
|---|---|
| un campo nuevo en el estado o las anclas | **0**: las tres palancas ya están en `Anchors` |
| una regla nueva | **0**: la composición basal + incremento ya es la del núcleo, en todo minuto |
| una magnitud nueva | **0**: nada se eligió, y lo inferido salió de ajustar a la observada |
| una vía para la configuración individualizada | **0**: se construye desde fuera, sin tocar el núcleo |

Y lo que habría costado, medido en el precedente de la octava: dos sucesores de registro y una re-ligación de la
concesión de presión, la de norepinefrina y el par, con la autoridad viva de desarrollo de presión de GI detenida
mientras tanto, para apoyarse además en una predecesora `CANDIDATE` que impediría certificar. **Nada de eso
compra una sola de las cuatro cosas que el encargo pide.**

`clinical_core/` no se tocó, y eso se **mide** y no se promete: sus **156** fuentes recomputan al digesto
`ddb546186e49dccb7dc151c05d7e74e8cfae4b372fb32d94e7e82ca24ddfaf5b` de `PHASE2_AMENDMENT_8`, comprobado en el
propio arnés.

## 8 · Estado, sin mezclar las categorías

| categoría | qué cae aquí |
|---|---|
| **implementado** | la capa de lectura de las tres frecuencias, los tres regímenes, el solver de la inferida, la región y su arnés |
| **ejecutado experimentalmente** | el censo de los 31 casos en las dos configuraciones; los tres regímenes de 25 pacientes a 60 minutos; los tres testigos y la curva interior de `acs_54m_inferior`; la inferida de los tres casos |
| **integrado efectivamente** | **nada** · ningún adaptador declara reserva ni bloqueo y ningún caso cambió |
| **certificado técnicamente** | **nada de este ciclo** |
| **validado clínicamente** | **nada** |
| **disponible para usuarios** | **nada** · lo que ve el residente no cambió |

## 9 · Decisiones pendientes

1. **Qué punto de la región admisible describe a `acs_54m_inferior`** —nodo más lento, reserva agotada o bloqueo
   completo—, sabiendo que la llegada no los distingue, que el deterioro distingue dos de los tres y que dos de
   ellos no los distingue ninguna observación de frecuencia (`TD-980`).
2. **Si los casos de bradicardia deben declarar la reserva cronotrópica de la Enmienda 4 o el bloqueo
   farmacológico**, que es lo que haría que el canal dejara de darles una compensación que su propia familia
   niega (§6.2).
3. **Si los 7 casos que declaran basal igual a la observada deben seguir afirmando compensación cero**, o si lo
   que declaran es la frecuencia de recuperación y no la de llegada (§3).
4. **Si los 3 casos sin basal declarado deben declararlo**, en vez de recibir la observada como basal por caída
   (§1 y §2.2).
5. **Si el acoplamiento ventilación → saturación del opioide es deliberado** (`TD-983`).
6. **Si `acs` debe mapear alguna intervención que baje su impulso**, porque hoy no tiene ninguna (`TD-984`).
