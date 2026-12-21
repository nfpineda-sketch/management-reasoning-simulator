# Enmienda 5 · los mecanismos cerebrales, corriendo sobre la sombra publicada de las seis familias migradas

**Estado: candidato de desarrollo medido. Ninguna magnitud elegida, ninguna regla adoptada, ningún corte del núcleo
movido.** `development_cerebral.py` · `test_phase3_cerebral_shadow.py` (23 pruebas, 23 en verde con la vista previa de
certificación, 23 omitidas sin ella). No se editó `clinical_core/`, ni el lector, ni los baselines, ni
`validation/`, ni ningún registro sellado de `docs/revision/`. El digesto del núcleo **no se movió** y por eso no hubo
que re-sincronizar los cinco sitios ni las concesiones vivas V8 y V6. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en
`False`. Sin validación clínica y sin despliegue a residentes.

Rama: `phase-3-cerebral-mechanisms-2`, desde la cabeza publicada `281098f`.

## 0. El hueco que este ciclo cierra, medido antes de abrirlo

La Enmienda 5 declara tres campos de perfil `UNSET` por omisión —`cerebral_glucose_mapping`,
`cerebral_glucose_gain` y `reversible_load_rule`— y `clinical_core/cerebral_substrate.py` escribe de sí mismo que «la
capa de desarrollo de la Fase 3 los lee, en la sombra». Medido sobre `281098f`: **no los leía nadie**. Los únicos
importadores de `cerebral_substrate` eran el propio núcleo (`amendment_5.py`, `decision_pack.py`, `derived.py`) y las
dos pruebas de linaje e invariancia. Y los mecanismos cerebrales de FD-A5-04 se habían medido siempre sobre cursos
**reconstruidos dentro de módulos de prueba** (`test_core_prior_state_reach.families()`), nunca sobre la corrida que
la capa publicada produce para una familia migrada.

Este ciclo pone los mecanismos a correr sobre **esa** corrida y mide lo que sale. Nada se enciende: los tres campos
siguen `UNSET` en los diez arribos comprometidos de los seis adaptadores registrados, y eso se comprueba uno por uno.

## 1. Qué corre, y por dónde

`development_cerebral.py` vive **fuera** de `clinical_core/` y es una lectura, no una segunda fisiología:

* recibe los estados que la corrida publicada ya produjo —el llamador se los entrega, replicados por la **única**
  primitiva de repetición de su capa— junto con las anclas y el perfil de esa misma corrida. El módulo **no importa**
  la capa de ejecución ni ningún módulo de prueba, y eso se comprueba leyendo su árbol de sintaxis: lo único que
  importa del repositorio es `clinical_core`;
* compone con las piezas **certificadas** del núcleo: la rampa de la Enmienda 2 (`delivery_failure`), su integración
  (`encephalopathy.burden_after`) con sus propias constantes de tiempo, su escala observable (`category_index`) y su
  piso neurológico (`primary_neurologic`). Ningún corte se mueve;
* lee el sustrato **por el módulo de verdad**, `clinical_core.cerebral_substrate`, con los campos tal como el perfil
  de la corrida los declara;
* las dos coordenadas cerebrales de FD-A5-04 —la convectiva L3a y la difusiva L3b— entran **sólo** si el llamador
  entrega su función. Por omisión no se leen.

**Por qué la lectura tiene que nombrar un testigo de la Enmienda 2.** Todo adaptador registrado declara
`amendment_2 = None` —apagada por omisión—, de modo que la corrida publicada **no escribe F**. Una lectura de la rampa
tiene por fuerza que nombrar un testigo o no hay rampa que leer: se usa el central, la lectura lo devuelve con cada
fila, y `CHOSEN_AMENDMENT_2_WITNESS` sigue en `None` para que nadie lo confunda con un valor aprobado.

## 2. El contrato de omisión, medido y no declarado

`series` pasa por el lector de sustrato y por `combine_reversible`; `core_delivery_series` llama a las piezas del
núcleo directamente y no pasa por ninguno de los dos. Son dos caminos construidos aparte, y con los tres campos
`UNSET` dan el **mismo número** —señal compuesta, carga integrada y categoría— en **cada uno de los 31 minutos de cada
una de las diez corridas**. El sustrato aporta `0.0` exacto en todos ellos, y leer la sombra no la cambia: los
digestos de estado de la corrida son los mismos antes y después de recorrerla entera con las cuatro coordenadas.

Y lo que la etapa no representa **falla cerrado**, con control negativo propio: un mapeo que sube en glucosa, uno no
monótono, una carga fuera de [0, 1], una ganancia negativa, una regla de **otra** decisión (`WORST_OF_BOTH`, que es la
de la composición cerebral y no la de la coordenada reversible) y una regla inexistente. Dos barreras protegen el
canal ausente, y cada una protege sola: el propio invariante del núcleo refuta un estado sin glucemia, y la capa se
niega a leer un portador sin el canal cuando el lector está declarado.

## 3. Lo que de verdad se mueve en las diez corridas publicadas

Horizonte de aceptación: **30 minutos**, que es el que la batería de la capa publicada recorre. Sin acciones
espejadas: es el curso no tratado.

| llegada | entrega relativa (mín.) | carga de entrega (máx.) | disponibilidad cerebral (mín.) | carga convectiva (máx.) | minutos con L3b > 0 | reserva × índice |
|---|---|---|---|---|---|---|
| `acs_70f_left_main` | 0,943932 | **0,000000** | 0,992555 | **0,000000** | 31 de 31 | 0,85 |
| `asthma_49m` | 1,000000 | 0,000000 | 1,080492 | 0,000000 | 0 | 2,5 |
| `asthma_24f` | 1,000000 | 0,000000 | 1,031373 | 0,000000 | 0 | 2,5 |
| `gi_bleed_57m` | 0,910339 | 0,000000 | 0,991290 | 0,000000 | 30 de 31 | 1,0 |
| `gi_bleed_72f` | 0,910339 | 0,000000 | 0,998974 | 0,000000 | 30 de 31 | 1,0 |
| `opioid_35m` | 1,000000 | 0,000000 | 1,366269 | 0,000000 | 0 | 2,5 |
| `opioid_67f` | 1,000000 | 0,000000 | 1,263526 | 0,000000 | 0 | 2,5 |
| `pulmonary_edema_58m` | 0,991278 | 0,000000 | 1,342988 | 0,000000 | 30 de 31 | 2,5 |
| `pulmonary_embolism_61m` | 0,921455 | 0,000000 | 1,124363 | 0,000000 | 31 de 31 | 0,85 |
| `pulmonary_embolism_33f` | 0,930208 | 0,000000 | 1,031373 | 0,000000 | 30 de 31 | 2,5 |

**La coordenada reversible vale cero en las diez.** No es que el mecanismo no exista: la rampa corre los 31 minutos
de las diez corridas y la coordenada relativa al arribo no baja lo suficiente para pesar. El nivel observable que
tres de las diez muestran —`asthma_49m` en 1, los dos opioides en 2— viene **entero del piso neurológico**, el nivel
de llegada que el caso escribió, y no se mueve en todo el curso. Se mide aparte para no confundirlo con un mecanismo.

**La coordenada convectiva tampoco lee un déficit, y en siete de las diez queda POR ENCIMA del arribo.** La
disponibilidad cerebral no baja del 0,99 en ninguna, y en siete pasa de 1 porque la vasodilatación hipóxica compensa
más de lo que el contenido pierde. Es la no monotonía que esta línea ya había medido, apareciendo ahora en la corrida
publicada: no se movió ningún corte para que el número saliera distinto.

### 3.1 El resultado que ordena todo lo demás

De las cuatro coordenadas que esta lectura puede leer —entrega, convectiva, sustrato y difusiva— en la sombra
publicada **sólo la difusiva es distinta de cero**, y es exactamente la que comparte su coordenada con la reserva de
extracción del núcleo. O sea: **hoy, lo único que separa a la sombra publicada de una lectura cerebral idénticamente
nula es precisamente la coordenada cuyo dueño está sin decidir.** La decisión 6 no es académica.

### 3.1.1 Y lo que costaría componerla, medido sobre la sombra publicada

La decisión 2 de FD-A5-04 —si la lectura difusiva entra, y con qué regla— se midió antes sobre el minuto 60 de las
parametrizaciones del banco de auditoría. Sobre **estas** corridas, con la variante de extremo capilar y la
integración del propio núcleo:

| regla | resultado sobre las diez corridas |
|---|---|
| `WORST_OF_BOTH` | **dos** llegadas saturan en 1,0 y llegarían a la **categoría 3** dentro del horizonte de aceptación: `acs_70f_left_main` y `pulmonary_embolism_61m`, las dos de índice de entrega 0,34, **que llegan alerta**. Las dos hemorragias apenas pasan de 0,084; el edema 0,032; `pulmonary_embolism_33f` 0,115 |
| `BOTH_REQUIRED` | 0,000000 en las diez |
| `CONVECTIVE_ONLY` | 0,000000 en las diez |

Es la misma forma del resultado que el barrido de familias ya había obtenido sobre el perfil ácido-base, apareciendo
ahora en la corrida publicada y con la misma causa aguas arriba. **Adoptar `WORST_OF_BOTH` sobre lo que hay hoy no es
una decisión de composición**: depende de que el índice de entrega signifique **una** cosa, que es la decisión de
arriba y sigue abierta. Ninguna regla ni variante se elige aquí: `CHOSEN_COMPOSITION_RULE` y
`CHOSEN_DIFFUSIVE_VARIANT` siguen en `None`.

### 3.2 El horizonte es un parámetro de la medición, no un umbral

Callarlo sería presentar «no se mueve» como una propiedad del mecanismo. La **misma** corrida publicada, no tratada y
avanzada más lejos:

| llegada | 30 min | 120 min | 240 min |
|---|---|---|---|
| `gi_bleed_57m` · `gi_bleed_72f` | 0,000000 | **0,392152** (nivel 1) | **1,000000** (nivel 3) |
| `pulmonary_embolism_61m` | 0,000000 | 0,159572 | 1,000000 (nivel 3) |
| `pulmonary_embolism_33f` | 0,000000 | 0,056728 | 0,991313 (nivel 3) |
| `acs_70f_left_main` | 0,000000 | 0,000000 | 0,707603 (nivel 2) |
| `asthma_49m` · `asthma_24f` · `opioid_35m` · `opioid_67f` · `pulmonary_edema_58m` | 0,000000 | 0,000000 | **0,000000** |

**Tres familias enteras —asma, opioide y edema pulmonar— no mueven la coordenada en ningún horizonte**, y en cuatro de
esas cinco llegadas la entrega relativa se queda en **1 exacto** durante las 240 minutos: la saturación con la que
llegan no se mueve durante el curso. Las tres mediciones están en las pruebas.

### 3.3 Dos pacientes distintos, una sola coordenada

`gi_bleed_57m` llega con hemoglobina 6,7 g/dL y `gi_bleed_72f` con 6,4, y la coordenada que la consciencia lee es
**idéntica minuto a minuto** en las dos corridas, en los tres horizontes. La normalización al arribo cancela la anemia
de llegada. No es un defecto de esta lectura —la coordenada es la que el núcleo certificó— y es exactamente lo que una
referencia al arribo no puede expresar. La coordenada cerebral convectiva, que sí lee la hemoglobina, los separa.

### 3.4 La sombra publicada no declara déficit de llegada en ocho de las diez

Ocho de los diez arribos declaran índice de entrega **1,0** y deuda de llegada **0**; los otros dos, índice 0,34 y
deuda 20. **Ninguno** declara posición de precarga de referencia, y la demanda basal es 1,0 en los diez. Es el mismo
hallazgo **D0** de la revisión preliminar de E4 —los casos no declaran severidad de llegada—, medido ahora sobre las
seis familias migradas a través de la corrida publicada y no sólo sobre el conjunto de 3B.

Y la parametrización de la hemorragia **no es ninguna de las dos que esta línea midió antes**: es una tercera. Las
mediciones previas corrieron sobre índice 0,34 con reserva 2,5 y sobre 0,85 con reserva 1,0 —mismo producto 0,85, que
es lo único que el núcleo identifica—; la sombra publicada declara índice 1,0 con reserva 1,0, producto **1,0**. Una
medición hecha sobre otra parametrización **no se transfiere** a ésta, y por eso las veinte mediciones de este ciclo
se hicieron de nuevo sobre la publicada.

## 4. La decisión que la Enmienda 5 obliga, y por qué estas corridas no la pueden separar

La inserción obliga a decidir cómo se juntan dos cargas sobre la **misma** coordenada reversible cuando un paciente
tiene hipoglucemia e hipoperfusión. **Ninguna de las diez corridas publicadas puede separar las tres reglas**, y la
razón es aritmética y está medida: con la carga de entrega en cero —que es su valor en los 310 minutos de las diez—
`MAXIMUM`, `BOUNDED_SUM` y `OXYGEN_PRIORITY` devuelven las tres el mismo número, el del sustrato. Con la carga de
entrega distinta de cero sí se separan, y eso es el control negativo de la propia afirmación.

Minutos en los que la regla **podría** importar, por llegada y horizonte:

| horizonte | llegadas con algún minuto | cifra |
|---|---|---|
| 30 min | **0 de 10** | 0 de 31 en cada una |
| 120 min | 4 de 10 | `gi_bleed_57m` y `gi_bleed_72f` 36 de 121; `pulmonary_embolism_61m` 20; `pulmonary_embolism_33f` 8 |

**Lo que esto dice es dónde NO pedir la decisión.** Sobre estas corridas la pregunta no tiene evidencia que la separe;
la tiene el paciente concurrente que la preparación de la enmienda ya construyó (§1.2, con sus niveles 1 / 2 / 3) o
una familia que escriba `Channel.GLUCOSE`.

### 4.1 El lector está vivo, y su entrada está estructuralmente no disponible

Las dos cosas se midieron por separado, porque son distintas:

* **vivo:** declarado el lector sobre una glucemia de sonda, la carga responde —0,0 por encima del primer punto, 0,25
  a 60 mg/dL, 0,5 a 50, y **sostiene** 1,0 por debajo del último punto en vez de extrapolar— y con una carga de
  entrega distinta de cero las tres reglas dan tres números distintos. Las sondas no son valores candidatos: son los
  puntos de un mapeo cualquiera, declarado para comprobar que la lectura responde;
* **entrada no disponible:** el canal del sustrato **no se mueve en ninguna de las diez corridas** —glucemia constante
  en los 31 minutos, amplitud 0,0, declarada en todos los minutos—, porque ningún módulo de enfermedad del núcleo
  escribe hoy `Channel.GLUCOSE`. Con el lector declarado sobre las diez, la carga integrada **no cambia en ningún
  minuto de ninguna**: medido, no supuesto.

Un lector declarado sobre un canal que nadie escribe **corre todos los minutos y aporta siempre lo mismo**, lo que no
es lo mismo que «el lector no corre». Es la misma forma del resultado de W2 —el impulso hipóxico estructuralmente no
disponible en el opioide— y conviene no confundirlas.

## 5. La coordenada compartida: dónde mordería, sin volver a medirla

La investigación anterior ya midió que la rampa difusiva de extremo capilar y la reserva de extracción del núcleo
comparten **exactamente una** coordenada, `E_puntos(L3b) = AV × extracción_requerida(L4) × (s/b)`, con error máximo
4,93e-05 en 729 de 848 minutos, y que el techo de extracción de la rampa **es** la desigualdad `CRITICAL` del núcleo,
con 0 desacuerdos en 848 minutos. Aquí se **cita** y no se vuelve a derivar: `development_cerebral.SHARED_COORDINATE`
la lleva escrita con `re_measured_here: False`.

Lo que sí es población nueva son las corridas publicadas. Medido sobre ellas, en qué minutos están vivas **a la vez**
la rampa difusiva y el déficit de demanda del núcleo —es decir, en qué minutos componerlas sumaría la misma
compensación dos veces—:

| muerde en todos sus minutos útiles | no muerde en ninguno |
|---|---|
| `acs_70f_left_main` (31/31), `gi_bleed_57m` (30/31), `gi_bleed_72f` (30/31), `pulmonary_embolism_61m` (31/31) | `asthma_49m`, `asthma_24f`, `opioid_35m`, `opioid_67f`, `pulmonary_edema_58m`, `pulmonary_embolism_33f` |

**Y lo que decide en cuáles muerde no es el cuadro clínico: es el producto reserva × índice de entrega**, la única
cantidad que el núcleo identifica. Las cuatro en las que muerde son las de producto 0,85 y 1,0; las seis en las que
no, las de producto 2,5 —con reserva 2,5 e índice 1,0 haría falta que la entrega relativa bajara de 0,4, que no ocurre
en el horizonte—. Dos de esas seis (`pulmonary_edema_58m` y `pulmonary_embolism_33f`) tienen la rampa difusiva viva
en 30 de sus 31 minutos **con el déficit de demanda en cero**: la difusiva lee algo donde la capa compensatoria del
núcleo no lee nada.

La capa **no compone** ninguna de las dos: lo declara (`composed_here` falso) y quién es el dueño de la coordenada
sigue siendo la decisión 6.

## 6. Decisiones docentes pendientes, con lo que cuesta cada opción

Ninguna se toma aquí.

1. **Quién es el dueño de la coordenada compartida** (la decisión 6, ya abierta, ahora con el peso de la §3.1).
   - *L4 la posee y la difusiva se apaga*: la lectura cerebral de la sombra publicada queda **idénticamente nula** en
     las diez corridas y en los tres horizontes, y FD-A5-04 vuelve sin resolver.
   - *L3b la posee*: la reserva de extracción deja de ser la capa compensatoria, y el 2,5 que cinco de las seis
     familias declaran queda decorativo —el propio núcleo ya dice que la reserva 1,0 «no es un valor fisiológico»—.
   - *Se reparte*: exige declarar la extracción **normal** y la **máxima** por separado, por caso, que es lo que la
     resolución de FD-A5-04 ya pidió (§9.3) y que hoy no existe: el núcleo identifica sólo el producto.
2. **La regla de la coordenada reversible** (`MAXIMUM`, `BOUNDED_SUM`, `OXYGEN_PRIORITY`). Pedirla sobre las corridas
   publicadas es pedirla **sin evidencia que la separe** (§4). Separarla cuesta una de dos cosas: el paciente
   concurrente que la §1.2 de la preparación ya construyó y midió, o un módulo de enfermedad que escriba la glucemia
   —que es trabajo de la familia, no de la enmienda—.
3. **Los puntos del mapeo y la ganancia.** Sin elegir. La preparación ya avisa de que elegirlos sobre la lectura
   estacionaria **sobreestima** el deterioro y que deben elegirse sobre el curso integrado.
4. **Si la sombra publicada debe declarar el testigo de la Enmienda 2.** Hoy no lo declara ningún adaptador
   registrado, así que la corrida publicada no escribe F y cualquier lectura de la consciencia tiene que traer su
   propio testigo. Declararlo en la sombra haría comparables las corridas entre sí; no declararlo mantiene la
   consciencia común fuera de la corrida publicada, que es la situación que la Enmienda 2 dejó.
5. **Si la lectura difusiva entra en la composición, y con qué regla** (la decisión 2 de FD-A5-04). Medido en
   §3.1.1: `WORST_OF_BOTH` llevaría dos llegadas que están alerta a la categoría 3 dentro del horizonte de
   aceptación, y las otras dos reglas dejan la lectura en cero. La decisión no es separable de la anterior.
6. **La severidad de llegada (D0).** Ocho de los diez arribos publicados no declaran ninguna (§3.4). Mientras no se
   declare, la coordenada vale 1 al llegar por construcción y ningún mecanismo puede ver un déficit previo.
7. **El horizonte con el que se juzga una familia.** No es una magnitud clínica, pero el resultado depende de él
   (§3.2) y conviene que quien lea la evidencia sepa cuál se usó.

## 7. Lo que esto NO hace

No edita `clinical_core/`: el digesto del núcleo no se movió y las concesiones vivas V8 de presión y V6 de
norepinefrina siguen ligadas a lo mismo. No toca el lector, los baselines, `validation/` ni ningún registro sellado de
`docs/revision/`. No escribe el `consciousness_level` de nadie, ni el estado mental visible, ni la puntuación, ni
ninguna pantalla: ninguna pantalla importa esta capa. No amplía ninguna autoridad. No elige ni calibra ninguna
magnitud —`CHOSEN_REVERSIBLE_RULE`, `CHOSEN_GLUCOSE_MAPPING`, `CHOSEN_GLUCOSE_GAIN`, `CHOSEN_CEREBRAL_COORDINATE`,
`CHOSEN_AMENDMENT_2_WITNESS` y `APPROVED_MAGNITUDE` son todos `None`—. Sin validación clínica, sin despliegue a
residentes y con el piloto pospuesto.

## 8. Lo que NO se midió

- **Las seis familias sin migrar** (`anaphylaxis`, `bradycardia`, `hypoglycemia`, `pneumonia`, `renal_colic`,
  `trauma`): no tienen adaptador registrado y pedirlas falla cerrado.
- **Las corridas con intervenciones espejadas.** Las diez son el curso **no tratado**: ninguna acción del residente se
  espejó. Lo que una transfusión o un vasopresor hacen con estas coordenadas en la corrida publicada no está medido.
- **El efecto de estas coordenadas sobre la deuda D, el lactato o el relleno capilar**: todas siguen leyendo la
  entrega global del núcleo, que no se tocó.
- **La identidad de la coordenada compartida**, que se cita de la medición anterior y no se vuelve a derivar.
- **Cualquier validación humana**: ninguna persona docente ha revisado nada de esto.
