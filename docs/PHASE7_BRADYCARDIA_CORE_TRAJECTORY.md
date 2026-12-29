# La trayectoria funcional de bradicardia sobre el núcleo común

**Decisión que lo autoriza:** punto 1 del mandato del 2026-12-29 — «Autorizo declarar `conduction_block_rule`
experimentalmente en los casos pertinentes, utilizando el bloqueo estructural ya declarado por cada paciente, sin
introducir magnitudes nuevas» y «Avanza hasta conseguir una trayectoria funcional de bradicardia sobre el núcleo
común y preparar el retiro de la capa transitoria correspondiente».

**Estado:** implementado y verificado experimentalmente. **No** certificado técnicamente, **no** validado
clínicamente, **no** validado educativamente. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y la familia sigue en
sombra (`live = False`).

## 1. Qué estaba bloqueado, y por qué no era la física

Los cuatro casos de bradicardia del banco fallaban con `NotImplementedError`: el adaptador registrado **no
implementaba `anchors` ni `profile`**. Los mecanismos ya existían —potasio, deterioro de la conducción, ritmo, tasa
sostenida y reserva cronotrópica—; lo que faltaba era el camino de entrada al núcleo.

Al abrirlo apareció el nudo real, y es uno solo:

> `phase5_families/arrival.py` ancla **sólo** un arribo sinusal (`refusals_of_truth`) y escribe `RhythmCode.SINUS`
> con la frecuencia observada.

De ahí se sigue el reparto exacto, medido sobre el banco:

| caso | FC | ritmo que declara | ¿anclaba antes? |
|---|---:|---|---|
| `bradycardia_ccb_68m` | 38 | Sinus bradycardia | sí |
| `bradycardia_bb_54f` | 40 | Sinus bradycardia | sí |
| `bradycardia_hyperk_63m` | 38 | Sinus bradycardia | sí |
| `bradycardia_avb3_78f` | 32 | **Complete AV block** | **no** |

Tres de los cuatro no necesitaban ninguna decisión clínica: les faltaba el método. El cuarto es exactamente el
paciente que la Enmienda 6 existe para representar, y su propio registro lo dice: «*the rhythm came from the arrival
anchors ... and the block was a label rather than a cause*».

## 2. Qué se hizo, y qué NO se inventó

`BradycardiaAdapter` implementa `profile` y `anchors`. Para un caso que declara el bloqueo, el ritmo lo **deriva**
`clinical_core.conduction.rhythm_under_block` y el anclaje no opina sobre él. Las dos cifras del ritmo se **leen**:

- el **escape** es el del propio paciente cuando el caso lo declara; este caso no lo declara, así que el lector usa
  la referencia ya declarada (30,0 /min) y **lo dice**, en vez de que la capa invente una;
- el **factor de gasto** es `collapse_architecture.AVB.output_factor` (0,50), sin cambiar.

**Ninguna magnitud nueva.** El deterioro de un bloqueo declarado es 1,0 por definición.

### La invariante que no se aflojó

El primer intento chocó con `state.py`: «*an intrinsic sinus rate needs a sinus arrival at the observed HR*». La
invariante es **clínicamente correcta** —en un bloqueo completo la frecuencia que se observa **es el escape**, no el
nodo sinusal— así que no se tocó: lo que se dejó de afirmar es la frecuencia sinusal intrínseca, una cantidad que en
ese paciente no aplica.

### La mordida, medida en las dos direcciones

- con la regla **apagada** (`conduction_block_rule = None`) el caso del bloqueo vuelve a ser inanclable con su mismo
  motivo escrito, y los tres sinusales siguen anclando igual: la conducta comprometida vuelve entera;
- un ritmo no sinusal que **no** sea un bloqueo declarado **sigue rechazado**: la fibrilación auricular de
  `anaphylaxis_63m_betablocked` es el control, y declarar la regla no la ancla.

El perfil difiere del común en **un** campo, comprobado campo a campo: `conduction_block_rule`.

## 3. Las seis comprobaciones del punto 1

| lo que el punto 1 pide | resultado |
|---|---|
| potasio normal, elevado y desconocido | ver §4: hay normal (×3) y elevado (×1); el «desconocido» **no existe hoy** en esta familia |
| bloqueo estructural, metabólico y farmacológico | tres causas distintas del mismo observable: `avb3` · `hyperk` · `ccb`/`bb` |
| efecto del calcio sin reducción artificial del potasio | el reposo **no se mueve** y la distancia al umbral sí se recupera |
| recuperación de la conducción | sólo por lo que mueve el potasio de verdad; el estabilizador de membrana queda como hueco declarado |
| pérdida del efecto protector y recaída | la duración del calcio **termina** (testigo `LOW`, 20 min), que es lo que hace posible una recaída |
| respuesta a lo que modifica realmente el potasio | `insulin_with_glucose`, `sodium_bicarbonate`, `salbutamol_nebulised`, `haemodialysis` entran como corrección; el calcio **no** |

### Conducción supranormal: imposible por construcción

El límite explícito del punto 1 está medido sobre **18 combinaciones** (seis potasios × tres niveles de calcio): la
distancia al umbral nunca supera la de referencia del propio módulo, y el deterioro nunca es negativo.

## 4. Hallazgo material: dos fuentes del potasio que se contradicen

Los cuatro casos traen un potasio en `investigations.basic_labs.potassium_mmol_l`, que `arrival.truth` lee y pone en
el canal del núcleo: **4,4 · 4,8 · 4,2 · 7,6**. La capa de la familia, en cambio, lee otro sitio y llama
`UNKNOWN_NOT_A_NORMAL_VALUE` a los tres primeros.

Las dos cosas pasan a la vez y **se contradicen**: el núcleo arranca con un potasio normal declarado por el
laboratorio del caso, mientras la capa tiene ese mismo potasio por desconocido y deja su mecanismo mudo. No se
resolvió en silencio ni se creó una tercera versión: queda declarado como `TD-590`, y cuál de los dos sitios es el
potasio del paciente es una **decisión docente**.

Consecuencia para el punto 1: los tres estados del potasio **sí** son comprobables hoy (normal ×3, elevado ×1), y el
estado «desconocido» no está representado por ningún caso de esta familia.

## 5. Lo que esto NO hace

- no certifica técnicamente la Enmienda 6 ni valida nada clínica o educativamente;
- no elige ninguna magnitud, ningún testigo ni ningún mapeo;
- no da autoridad en tiempo de ejecución, no toca ninguna pantalla, ninguna puntuación ni ningún lector de órdenes;
- no modela el bloqueo de segundo grado, la progresión entre grados, la captura del marcapasos ni la reversibilidad
  de un bloqueo: los declara el propio núcleo como fuera de su alcance;
- no toca `clinical_core/`, el lector, `clinical_cases.py`, `validation/`, los baselines, las concesiones, las
  instantáneas ni ningún registro sellado;
- no toca `demo-estable` ni su despliegue, y el piloto con residentes sigue **pospuesto**.
