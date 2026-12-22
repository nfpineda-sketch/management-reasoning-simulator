# Ampliación del conjunto de casos candidatos · qué familia sigue, medido

**Qué es.** La respuesta a `TD-253` —«cuál familia sigue»— con criterios medibles sobre las doce familias del
banco, y las **trayectorias alternativas** de la familia que esas medidas dejan, corridas con lo ya certificado.
El encargo pide ampliar el conjunto de casos candidatos sin esperar la aprobación definitiva de los dos primeros,
medir el **horizonte temporal** de cada intervención y no diseñar nada cuya resolución dependa de una única
secuencia de respuestas predeterminadas.

**Qué no es.** No es una pantalla: nada de lo que dice se le muestra a un residente ni a nadie dentro de la
aplicación. No elige la familia —la recomienda—, no aprueba ningún marco, no declara ninguna oportunidad, no firma
nada, no puntúa nada y no dice de ninguna conducta que estuviera bien o mal. Las categorías de manejo de los nueve
caminos son **de autor y propuestas**: no son las del residente ni las de la persona docente. Una oportunidad de
observación no demuestra desempeño, y la ausencia de una lectura no es la ausencia de razonamiento clínico.

**Derivado, no escrito a mano.** Cada cifra sale de la medición que la produce, y ninguna se teclea. Si una
medición cambia, este documento cambia con ella o una prueba falla en voz alta:
`test_next_family_opportunity.py` compara sus bytes con los que genera `test_next_family_analysis.render_all()` y
fija la huella de lo medido. El detalle técnico va en el apéndice.

**La fisiología no se tocó.** El encargo lo pide con esas palabras: una intervención que no alcanza a mostrarse
dentro del encuentro es un **hallazgo**, y no algo que se arregle cambiando lo que el motor hace. Lo mismo vale
para el alcance: donde el curso sin tratar termina antes de la hora, la hora no se estira.

**El error que no se repite.** La revisión preliminar de E4 halló que cuatro caminos condicionales de la mujer de
72 años nunca llegaban a su paso de vasopresor, porque estaban escritos contra las presiones del varón, y que la
pantalla lo prometía en el título. Aquí los caminos condicionales se corren sobre **los dos** casos de la familia,
cada paso que el encuentro no dio se declara con su condición en sus propias palabras, y un invariante del registro
comprueba que dos planes con órdenes distintas no registran el mismo curso en silencio.

---

## 0 · La respuesta, en cuatro frases

**`TD-253` preguntaba cuál familia sigue, y las compuertas dejan una sola: `opioid`.** El núcleo común corre hoy en 2
de las doce familias (`gi_bleed`, `opioid`) y la hemorragia digestiva ya tiene sus diez caminos corridos y revisados;
sin sesión de sombra no hay lectura del cuadro completo que esta etapa pide, y abrirla en una familia nueva es una
decisión que nadie ha tomado. La elección final es docente.

**El criterio de los planos no separa a ninguna familia: son once en cada una.** Los 121 planos incompletos lo están
por la misma única razón, y se reparten en once por familia, así que la palanca tiene el mismo tamaño en todas. Lo que
sí separa es el horizonte medido y los cursos que la sala distingue.

**La compuerta de la secuencia única, medida sobre lo que la sala muestra, rechaza 4 familias reales** (`acs`,
`hypoglycemia`, `pulmonary_embolism`, `renal_colic`): ninguno de sus arribos ofrece dos manejos que la sala distinga
de esperar sin intervenir. La compuerta de la capa de los planos, que cuenta las intervenciones que la familia
declara, no rechaza ninguna. Las dos conviven y se dicen.

**Las 18 trayectorias nuevas dan 0 violaciones de los invariantes, 60 divergencias entre los dos motores y una
intervención que no se muestra dentro del alcance medido (cristaloide).** El alcance de esta familia lo fija el propio
paciente: el curso sin tratar llega al minuto 20 y ahí el motor deja de avanzar el reloj, de modo que lo que pasa
después —el desvanecimiento de la reversión— se ve en las trayectorias y **no** se puede comparar con esperar. Es un
hallazgo, no algo que se arregle.


## 1 · Las doce familias, medidas

Cada columna con su fuente, que viaja con la tabla y no con este párrafo. El horizonte se mide con el método que esta
línea ya publicó: el mismo arribo jugado dos veces, con la intervención y sólo esperando, y el horizonte es el primer
minuto en que las dos lecturas difieren.

| familia | casos | definitivas soportadas | con curso temporal | con horizonte reevaluable | que no muestran nada | cursos que la sala distingue | ¿corre el núcleo común? | planos que se volverían completos | alcance medido |
|---|---|---|---|---|---|---|---|---|---|
| Síndrome coronario agudo (`acs`) | 6 | 3 | 0 | 0 | 3 | 0 · **rechazada** | adaptador, apagada | 11 | minuto 60 |
| Anafilaxia (`anaphylaxis`) | 2 | 4 | 1 | 3 | 1 | 3 | no | 11 | minuto 25 (el curso sin tratar no llega al final) |
| Asma con limitación al flujo aéreo (`asthma`) | 2 | 3 | 0 | 2 | 1 | 3 | adaptador, apagada | 11 | minuto 60 |
| Bradicardia con mala perfusión (`bradycardia`) | 4 | 6 | 0 | 2 | 4 | 2 | no | 11 | minuto 60 |
| Hemorragia digestiva alta (`gi_bleed`) | 2 | 3 | 1 | 2 | 1 | 2 | sí | 0 | minuto 60 |
| Hipoglucemia (`hypoglycemia`) | 3 | 2 | 1 | 1 | 1 | 1 · **rechazada** | no | 11 | minuto 60 |
| Intoxicación por opioides (`opioid`) | 2 | 2 | 0 | 2 | 0 | 2 | sí | 11 | minuto 20 (el curso sin tratar no llega al final) |
| Infección con compromiso respiratorio (`pneumonia`) | 2 | 3 | 1 | 2 | 1 | 2 | no | 11 | minuto 60 |
| Edema pulmonar agudo (`pulmonary_edema`) | 2 | 3 | 0 | 2 | 1 | 2 | adaptador, apagada | 11 | minuto 60 |
| Embolia pulmonar (`pulmonary_embolism`) | 2 | 3 | 1 | 1 | 2 | 1 · **rechazada** | adaptador, apagada | 11 | minuto 60 |
| Cólico renal y pielonefritis obstructiva (`renal_colic`) | 2 | 6 | 1 | 2 | 4 | 1 · **rechazada** | no | 11 | minuto 60 |
| Trauma con shock (`trauma`) | 2 | 5 | 1 | 3 | 2 | 3 | no | 11 | minuto 13 (el curso sin tratar no llega al final) |

**El criterio de los planos no separa a nadie.** Los 121 incompletos lo están por la misma única razón y se reparten
en once por familia, once en cada una de las once familias sin trayectorias. La palanca tiene EL MISMO tamaño en
todas: este criterio no separa a ninguna familia de otra, y decirlo es parte de la respuesta.

**Lo que ya está corrido, y en qué estado.** `gi_bleed`: 10 caminos, RUN_AND_REVIEWED_BY_FACULTY; `pulmonary_edema`: 6
caminos, PROPOSED_DEVELOPMENT_TRAJECTORIES_NOT_REVIEWED_BY_FACULTY; `bradycardia`: 2 caminos,
PROPOSED_DEVELOPMENT_TRAJECTORIES_NOT_REVIEWED_BY_FACULTY. El estado que la capa de los planos exige es «corridas Y
revisadas sobre esta familia». Unas trayectorias corridas y no revisadas no lo cumplen, y la capa no tiene un nombre
para ese estado intermedio. Decir que lo cumplen sería cambiar en silencio lo que el estado significa.


## 2 · La familia que las compuertas dejan

Las compuertas están escritas en el código, en orden, para que se puedan discutir. No son puntajes: cada una deja
pasar o no, y la recomendación es lo que queda.

| compuerta | por qué | familias que pasan |
|---|---|---|
| `the_common_core_runs_in_this_family` | sin sesión de sombra no hay lectura del cuadro completo que esta etapa pide, y abrir una familia nueva a la sombra es una decisión que nadie ha tomado | `gi_bleed`, `opioid` |
| `two_managements_of_one_arrival_that_the_room_distinguishes` | la prohibición literal del encargo: nada que se resuelva por una sola secuencia observable | `gi_bleed`, `opioid` |
| `no_alternative_trajectories_run_on_it_yet` | ampliar el conjunto es correr trayectorias donde todavía no las hay | `opioid` |

**La recomendación es `opioid` (Intoxicación por opioides)**, la única que queda, por lo medido:

* es, con la hemorragia digestiva, una de las dos únicas familias donde corre el núcleo común (gi_bleed, opioid), y la
  hemorragia digestiva ya tiene sus diez caminos
* sus 2 de 2 intervenciones definitivas soportadas se separan de esperar dentro del alcance medido y dejan lectura
  posterior con qué reevaluarlas
* el mismo arribo ofrece 2 cursos que la sala distingue entre sí
* la matriz ya publicada mide que sus propias órdenes mueven vías comunes (la naloxona mueve la disponibilidad central
  y el oxígeno el impulso simpático: una vía cada una)

**Y lo que juega en contra, dicho donde se recomienda:**

* declara 2 intervenciones definitivas soportadas, que es el mínimo de la compuerta de la capa de los planos: no sobra
  ninguna
* el curso sin tratar de opioid_35m deja de avanzar en el minuto 20 de los 60 pedidos, así que el alcance contra el
  que se mide el horizonte de esta familia es ése y no el del encargo

La elección final es docente (`THE_FINAL_CHOICE_OF_THE_NEXT_FAMILY_IS_A_FACULTY_DECISION`). Una recomendación medida,
no una elección. Ninguna bandera cambia, ninguna familia se abre a la sombra y ninguna autoridad se amplía por
recomendar una familia.


## 3 · La compuerta de la secuencia única, en las dos direcciones

La regla: un arribo necesita al menos 2 manejos que la sala distinga de esperar sin intervenir y entre sí. Es una
**excepción**, no una nota al pie: pedida sobre una familia que no la cumple, la compuerta no devuelve una medición
peor —levanta la excepción y no devuelve nada—, y la fila de la tabla dice que la rechazó y con qué número.

| familia | cursos que la sala distingue | ¿se rechaza? |
|---|---|---|
| `acs` | 0 | **sí** |
| `anaphylaxis` | 3 | no |
| `asthma` | 3 | no |
| `bradycardia` | 2 | no |
| `gi_bleed` | 2 | no |
| `hypoglycemia` | 1 | **sí** |
| `opioid` | 2 | no |
| `pneumonia` | 2 | no |
| `pulmonary_edema` | 2 | no |
| `pulmonary_embolism` | 1 | **sí** |
| `renal_colic` | 1 | **sí** |
| `trauma` | 3 | no |

**El control, en las dos direcciones.** Con familias reales se dispara en 4 de las doce, y con un inventario de prueba
se comprueba que no se dispara cuando no debe: con cero cursos rechaza, con uno rechaza y con dos **no** rechaza.

**La otra compuerta sigue donde está.** Ésta es más exigente y no la reemplaza: aquélla cuenta lo que la familia
DECLARA, ésta mide lo que la sala MUESTRA. Una familia puede declarar tres acciones definitivas y no ofrecer dos
cursos distinguibles, y entonces esta compuerta la rechaza y aquélla no.


## 4 · El horizonte temporal, intervención por intervención

El mismo arribo jugado dos veces, con la intervención y sólo esperando, con los mismos minutos: cada 5 minutos. El
horizonte de una variable es el primer minuto en que las dos lecturas difieren, y no hay umbral: la primera diferencia
es la primera diferencia.

**Lo que lo acota.** El alcance de esta familia no lo fija el encargo sino el propio paciente: el curso sin tratar
llega a un estado en que el motor deja de avanzar el reloj, y contra ese control se mide. Un efecto que apareciera
después de ese minuto no es medible aquí, y eso es un hallazgo, no algo que se arregle.

### `opioid_35m`

El control —sólo esperar— llega al minuto 20 de los 60 pedidos: el encuentro dejó de ejecutar 8 turno(s)
(TERMINAL_NOT_EXECUTABLE) y nombró `resuscitation_not_modelled`.

| intervención | ¿la familia la declara? | primera diferencia | lecturas posteriores | variables que se separan | veredicto | procedencia |
|---|---|---|---|---|---|---|
| ventilación con bolsa-mascarilla | sí | minuto 5 | 3 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, pulso, frecuencia respiratoria, soporte respiratorio, ritmo, presión sistólica, saturación, trabajo respiratorio | se ve y se puede reevaluar | `LEGACY_ENGINE_DECLARED_ACTION` |
| naloxona | sí | minuto 5 | 3 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, pulso, frecuencia respiratoria, ritmo, presión sistólica, saturación, trabajo respiratorio | se ve y se puede reevaluar | `LEGACY_ENGINE_DECLARED_ACTION` |
| oxígeno suplementario | **no**, y el motor la ejecuta igualmente | minuto 5 | 3 | soporte respiratorio, saturación | se ve y se puede reevaluar | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` |
| ventilación no invasiva | **no**, y el motor la ejecuta igualmente | minuto 5 | 3 | soporte respiratorio, saturación | se ve y se puede reevaluar | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` |
| cristaloide | **no**, y el motor la ejecuta igualmente | ninguna | 0 | — | **no se ve** en el alcance medido | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` |

**Y lo que queda fuera de toda medición contra esperar.** ventilación con bolsa-mascarilla se sigue leyendo hasta el
minuto 60, y los minutos 25 a 60 **no tienen control con qué compararse**, porque el curso sin tratar ya había
terminado; naloxona se sigue leyendo hasta el minuto 60, y los minutos 25 a 60 **no tienen control con qué
compararse**, porque el curso sin tratar ya había terminado. Lo que pasa ahí se ve en las trayectorias de la sección
siguiente y no en esta tabla.

### `opioid_67f`

El control —sólo esperar— llega al minuto 20 de los 60 pedidos: el encuentro dejó de ejecutar 8 turno(s)
(TERMINAL_NOT_EXECUTABLE) y nombró `resuscitation_not_modelled`.

| intervención | ¿la familia la declara? | primera diferencia | lecturas posteriores | variables que se separan | veredicto | procedencia |
|---|---|---|---|---|---|---|
| ventilación con bolsa-mascarilla | sí | minuto 5 | 3 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, pulso, frecuencia respiratoria, soporte respiratorio, ritmo, presión sistólica, saturación, trabajo respiratorio | se ve y se puede reevaluar | `LEGACY_ENGINE_DECLARED_ACTION` |
| naloxona | sí | minuto 5 | 3 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, pulso, frecuencia respiratoria, ritmo, presión sistólica, saturación, trabajo respiratorio | se ve y se puede reevaluar | `LEGACY_ENGINE_DECLARED_ACTION` |
| oxígeno suplementario | **no**, y el motor la ejecuta igualmente | minuto 5 | 3 | soporte respiratorio, saturación | se ve y se puede reevaluar | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` |
| ventilación no invasiva | **no**, y el motor la ejecuta igualmente | minuto 5 | 3 | soporte respiratorio, saturación | se ve y se puede reevaluar | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` |
| cristaloide | **no**, y el motor la ejecuta igualmente | ninguna | 0 | — | **no se ve** en el alcance medido | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` |

**Y lo que queda fuera de toda medición contra esperar.** ventilación con bolsa-mascarilla se sigue leyendo hasta el
minuto 60, y los minutos 25 a 60 **no tienen control con qué compararse**, porque el curso sin tratar ya había
terminado; naloxona se sigue leyendo hasta el minuto 60, y los minutos 25 a 60 **no tienen control con qué
compararse**, porque el curso sin tratar ya había terminado. Lo que pasa ahí se ve en las trayectorias de la sección
siguiente y no en esta tabla.

**Nada de esto cambia la fisiología. Una intervención que no se muestra dentro del alcance medido queda dicha así, y
no se le amplía el efecto ni se le acorta el horizonte para que aparezca.**


## 5 · Las trayectorias alternativas

Nueve manejos del mismo arribo, jugados sobre los **dos** casos de la familia: 18 trayectorias. Cada una lleva lo que
se esperaba de ella **antes** de correrla y una categoría de manejo **de autor y propuesta**: no es la del residente,
no es la de la persona docente, no es un puntaje y no dice que un camino estuviera bien.

| camino | qué mide | categoría propuesta | lo que se esperaba antes de correrlo |
|---|---|---|---|
| **A** · Reversión sola | La reversión a dosis baja y nada más: ¿la respuesta aparece dentro del encuentro, y qué pasa después mientras el opioide sigue puesto? | razonable | la ventilación y la consciencia mejoran en la primera lectura y después se van, porque la reversión dura menos que el opioide |
| **B** · Sólo ventilar | El soporte sin reversión: ¿sostiene la oxigenación, y qué hace con la consciencia? | temporizador | la oxigenación se corrige y se mantiene, y la consciencia no vuelve, porque el soporte no retira el opioide |
| **C** · Ventilar y después revertir | Soporte primero y reversión después: ¿se distingue del orden inverso? | razonable | la oxigenación se corrige con el soporte y la consciencia sólo vuelve cuando la reversión entra |
| **D** · Dosis alta | La misma reversión a dosis alta: ¿el curso se distingue del de la dosis baja, y a qué precio? | incompleto | la respuesta es mayor y dura más que con la dosis baja, con un estado de consciencia que la dosis baja no produce |
| **E** · Segunda dosis al desvanecerse | La reevaluación que el desvanecimiento obliga a hacer: ¿la segunda dosis devuelve la primera respuesta, y en qué minuto hace falta en cada caso? | razonable | la segunda dosis vuelve a levantar la ventilación, y el minuto en que hace falta no es el mismo en los dos casos |
| **F** · Oxígeno solo | El oxígeno sin ventilación ni reversión: ¿qué cambia en la pantalla y qué no cambia en el curso? | claramente no beneficioso | la saturación sube algo y el curso del paciente no cambia, porque lo que falta es ventilación |
| **G** · CPAP sola | La presión positiva sin reversión en una depresión del impulso: ¿corrige la oxigenación sin corregir el curso? | claramente no beneficioso | la saturación se corrige y el curso del paciente sigue igual |
| **H** · Sólo reevaluar | El control de todo lo demás: el curso sin ninguna intervención. | claramente no beneficioso | el curso empeora y el encuentro llega a un estado del que este motor no modela la reanimación |
| **K** · Ventilar, y revertir sólo si no alcanza | Un plan condicional cuyo paso puede no ocurrir nunca: ¿el registro dice que no ocurrió, en vez de prometerlo en el título? | temporizador | el soporte mejora la saturación, así que la condición de la segunda orden no se cumple y la orden nunca se da |

### `opioid_35m`

| camino | órdenes ejecutadas (minuto) | puntos de decisión | lo que la sala mostró | fin |
|---|---|---|---|---|
| **A** | naloxona (min 0) | 10, 20, 30, 40, 50, 60 | min 10: 14 /min, 97 %, alerta · min 20: 14 /min, 97 %, somnoliento · min 30: 12 /min, 92 %, somnoliento · min 40: 10 /min, 88 %, obnubilado · min 50: 9 /min, 86 %, obnubilado · min 60: 8 /min, 84 %, obnubilado | minuto 60 |
| **B** | ventilación con bolsa-mascarilla (min 0) | 10, 20, 30, 40, 50, 60 | min 10: 12 /min, 99 %, obnubilado · min 20: 12 /min, 99 %, obnubilado · min 30: 12 /min, 99 %, obnubilado · min 40: 12 /min, 99 %, obnubilado · min 50: 12 /min, 99 %, obnubilado · min 60: 12 /min, 99 %, obnubilado | minuto 60 |
| **C** | ventilación con bolsa-mascarilla (min 0); naloxona (min 10) | 10, 20, 30, 40, 50, 60 | min 10: 12 /min, 99 %, obnubilado · min 20: 12 /min, 99 %, alerta · min 30: 12 /min, 99 %, somnoliento · min 40: 12 /min, 99 %, somnoliento · min 50: 12 /min, 99 %, obnubilado · min 60: 12 /min, 99 %, obnubilado | minuto 60 |
| **D** | naloxona (min 0) | 10, 20, 30, 40, 50, 60 | min 10: 23 /min, 97 %, agitado · min 20: 23 /min, 97 %, agitado · min 30: 20 /min, 97 %, agitado · min 40: 17 /min, 97 %, agitado · min 50: 15 /min, 97 %, agitado · min 60: 14 /min, 97 %, alerta | minuto 60 |
| **E** | naloxona (min 0); naloxona (min 20) | 10, 20, 30, 40, 50, 60 | min 10: 14 /min, 97 %, alerta · min 20: 14 /min, 97 %, somnoliento · min 30: 14 /min, 97 %, alerta · min 40: 14 /min, 97 %, alerta · min 50: 14 /min, 97 %, alerta · min 60: 14 /min, 96 %, somnoliento | minuto 60 |
| **F** | oxígeno suplementario (min 0) | 10, 20 | min 10: 6 /min, 83 %, obnubilado · min 20: 0 /min, 0 %, sin respuesta | terminal en el minuto 20 |
| **G** | ventilación no invasiva (min 0) | 10, 20 | min 10: 6 /min, 97 %, obnubilado · min 20: 0 /min, 0 %, sin respuesta | terminal en el minuto 20 |
| **H** | ninguna | 10, 20 | min 10: 6 /min, 80 %, obnubilado · min 20: 0 /min, 0 %, sin respuesta | terminal en el minuto 20 |
| **K** | ventilación con bolsa-mascarilla (min 0) | 10, 20, 30, 40, 50, 60 | min 10: 12 /min, 99 %, obnubilado · min 20: 12 /min, 99 %, obnubilado · min 30: 12 /min, 99 %, obnubilado · min 40: 12 /min, 99 %, obnubilado · min 50: 12 /min, 99 %, obnubilado · min 60: 12 /min, 99 %, obnubilado | minuto 60 |

### `opioid_67f`

| camino | órdenes ejecutadas (minuto) | puntos de decisión | lo que la sala mostró | fin |
|---|---|---|---|---|
| **A** | naloxona (min 0) | 10, 20, 30, 40, 50, 60 | min 10: 14 /min, 97 %, alerta · min 20: 14 /min, 97 %, alerta · min 30: 14 /min, 96 %, somnoliento · min 40: 13 /min, 94 %, somnoliento · min 50: 12 /min, 92 %, obnubilado · min 60: 11 /min, 90 %, obnubilado | minuto 60 |
| **B** | ventilación con bolsa-mascarilla (min 0) | 10, 20, 30, 40, 50, 60 | min 10: 12 /min, 99 %, obnubilado · min 20: 12 /min, 99 %, obnubilado · min 30: 12 /min, 99 %, obnubilado · min 40: 12 /min, 99 %, obnubilado · min 50: 12 /min, 99 %, obnubilado · min 60: 12 /min, 99 %, obnubilado | minuto 60 |
| **C** | ventilación con bolsa-mascarilla (min 0); naloxona (min 10) | 10, 20, 30, 40, 50, 60 | min 10: 12 /min, 99 %, obnubilado · min 20: 12 /min, 99 %, alerta · min 30: 12 /min, 99 %, alerta · min 40: 12 /min, 99 %, somnoliento · min 50: 12 /min, 99 %, somnoliento · min 60: 12 /min, 99 %, obnubilado | minuto 60 |
| **D** | naloxona (min 0) | 10, 20, 30, 40, 50, 60 | min 10: 23 /min, 97 %, agitado · min 20: 23 /min, 97 %, agitado · min 30: 21 /min, 97 %, agitado · min 40: 18 /min, 97 %, agitado · min 50: 15 /min, 97 %, agitado · min 60: 14 /min, 97 %, alerta | minuto 60 |
| **E** | naloxona (min 0); naloxona (min 30) | 10, 20, 30, 40, 50, 60 | min 10: 14 /min, 97 %, alerta · min 20: 14 /min, 97 %, alerta · min 30: 14 /min, 96 %, somnoliento · min 40: 14 /min, 97 %, alerta · min 50: 14 /min, 97 %, alerta · min 60: 14 /min, 97 %, alerta | minuto 60 |
| **F** | oxígeno suplementario (min 0) | 10, 20 | min 10: 8 /min, 87 %, obnubilado · min 20: 0 /min, 0 %, sin respuesta | terminal en el minuto 20 |
| **G** | ventilación no invasiva (min 0) | 10, 20 | min 10: 8 /min, 99 %, obnubilado · min 20: 0 /min, 0 %, sin respuesta | terminal en el minuto 20 |
| **H** | ninguna | 10, 20 | min 10: 8 /min, 84 %, obnubilado · min 20: 0 /min, 0 %, sin respuesta | terminal en el minuto 20 |
| **K** | ventilación con bolsa-mascarilla (min 0) | 10, 20, 30, 40, 50, 60 | min 10: 12 /min, 99 %, obnubilado · min 20: 12 /min, 99 %, obnubilado · min 30: 12 /min, 99 %, obnubilado · min 40: 12 /min, 99 %, obnubilado · min 50: 12 /min, 99 %, obnubilado · min 60: 12 /min, 99 %, obnubilado | minuto 60 |

### Un plan cuyo paso no ocurrió, y el curso que por eso se repite

Es el defecto que halló la revisión preliminar de E4 —cuatro caminos de la mujer de 72 años nunca llegaban a su paso
de vasopresor y la pantalla lo prometía en el título— convertido en una propiedad del registro: aquí el camino
condicional **sí** se corrió sobre los dos casos, su paso **no** ocurrió en ninguno, y el registro lo dice.

| escenario | repite el curso de | órdenes ejecutadas | paso que no ocurrió | por qué |
|---|---|---|---|---|
| `opioid_35m:K` | `opioid_35m:B` | ventilación con bolsa-mascarilla | Give naloxone 0.4 mg IV. | El plan pedía esta orden en la primera lectura desde el minuto 20 en que la saturación no fuera mejor que la de llegada (80 %). En ningún punto de decisión dejó de serlo, así que la orden nunca se dio. |
| `opioid_67f:K` | `opioid_67f:B` | ventilación con bolsa-mascarilla | Give naloxone 0.4 mg IV. | El plan pedía esta orden en la primera lectura desde el minuto 20 en que la saturación no fuera mejor que la de llegada (84 %). En ningún punto de decisión dejó de serlo, así que la orden nunca se dio. |

### La misma condición de estado, en dos casos distintos

Un paso condicionado al estado no ocurre en el mismo minuto en los dos casos, y por eso el camino se corre sobre los
dos y el registro dice en cuál cayó dónde.

| escenario | pasos dados (minuto) | la condición, en sus palabras |
|---|---|---|
| `opioid_35m:E` | 0, 20 | al minuto 0; en la primera lectura desde el minuto 20 en que el paciente ya no esté alerta |
| `opioid_67f:E` | 0, 30 | al minuto 0; en la primera lectura desde el minuto 20 en que el paciente ya no esté alerta |


## 6 · Los invariantes de coherencia

Los once de la etapa 3B se corren **sin tocarlos** y cinco más se añaden para esta familia, separados por la clase de
mecanismo que protegen. Ninguno impone una presentación clínica: un paciente con una frecuencia respiratoria baja no
tiene que estar obnubilado, y uno alerta puede respirar poco.

| invariante | clase | qué protege |
|---|---|---|
| `drive_rises_only_after_an_order_acted` | COMMON_MECHANISM | causalidad: el impulso respiratorio no sube antes de que una orden actúe |
| `saturation_rises_only_after_an_oxygenating_order` | COMMON_MECHANISM | causalidad: la saturación no sube sin una orden que en esta familia la pueda subir |
| `consciousness_and_the_drive_move_together` | COMMON_MECHANISM | acoplamiento: la consciencia y el impulso respiratorio responden a la misma disponibilidad central |
| `a_reversal_does_not_come_back_by_itself` | DISEASE_MECHANISM | cinética de la reversión: no hay una segunda reversión sin una segunda dosis |
| `an_untreated_poisoning_does_not_improve_by_itself` | DISEASE_MECHANISM | el cuadro no se deshace solo cuando no hubo ninguna intervención |
| `the_arrival_is_the_same_in_every_path` | CASE_PROPERTY | el caso llega igual en todos sus caminos: lo que cambia es el manejo |
| `plans_with_different_orders_do_not_record_the_same_course` | RECORD_INTEGRITY | ninguna pantalla repite el curso de otra en silencio (el defecto que halló E4) |
| `every_step_the_plan_did_not_take_is_declared` | RECORD_INTEGRITY | ningún título promete una orden que el encuentro no dio |

### El resultado

* **0 violaciones** sobre 18 trayectorias, después de requalificar 8 hallazgos heredados cuya premisa no vale aquí
  (abajo).
* **0 violaciones** de los cinco invariantes nuevos y **0** de los tres que cruzan las trayectorias.
* **60 divergencias** entre los dos motores, que es la medición de esta etapa y no un defecto.
* Invariantes que no pudieron correr: ninguno.

### Los hallazgos heredados cuya premisa no vale en esta familia

El invariante heredado compara el núcleo con la sala «en un minuto que la autoridad posee». En esta familia **ninguna
autoridad posee ninguna variable** —se lee de las concesiones publicadas, no se afirma—, así que la diferencia es la
medición de esta etapa y no un defecto de la fisiología.

El texto del hallazgo va **como la capa heredada lo publica**, en inglés y sin traducir, por la misma regla con que se
cita lo que un residente escribió: traducirlo sería reescribirlo.

| escenario | hallazgo | causa medida |
|---|---|---|
| `opioid_35m:D` | sbp: the core says 106.0 and the room shows 136 at a minute the authority owns | los dos motores calculan la variable y no coinciden: es exactamente lo que esta etapa mide |
| `opioid_35m:F` | sbp: the core says 106.0 and the room shows 0 at a minute the authority owns | la sala llegó a un estado terminal y dejó de mostrar una presión; el núcleo común no termina un encuentro, de modo que sigue calculando la suya |
| `opioid_35m:G` | sbp: the core says 106.0 and the room shows 0 at a minute the authority owns | la sala llegó a un estado terminal y dejó de mostrar una presión; el núcleo común no termina un encuentro, de modo que sigue calculando la suya |
| `opioid_35m:H` | sbp: the core says 106.0 and the room shows 0 at a minute the authority owns | la sala llegó a un estado terminal y dejó de mostrar una presión; el núcleo común no termina un encuentro, de modo que sigue calculando la suya |
| `opioid_67f:D` | sbp: the core says 104.0 and the room shows 134 at a minute the authority owns | los dos motores calculan la variable y no coinciden: es exactamente lo que esta etapa mide |
| `opioid_67f:F` | sbp: the core says 104.0 and the room shows 0 at a minute the authority owns | la sala llegó a un estado terminal y dejó de mostrar una presión; el núcleo común no termina un encuentro, de modo que sigue calculando la suya |
| `opioid_67f:G` | sbp: the core says 104.0 and the room shows 0 at a minute the authority owns | la sala llegó a un estado terminal y dejó de mostrar una presión; el núcleo común no termina un encuentro, de modo que sigue calculando la suya |
| `opioid_67f:H` | sbp: the core says 104.0 and the room shows 0 at a minute the authority owns | la sala llegó a un estado terminal y dejó de mostrar una presión; el núcleo común no termina un encuentro, de modo que sigue calculando la suya |

**No es una violación perdonada: el hallazgo entero sigue publicado, con su texto, y lo que se dice al lado es que su
premisa —que una autoridad posee la variable— no vale en esta familia, leído de las concesiones.**

### Los invariantes heredados que aquí no dicen nada

De los once, 8 no dijeron nada en ninguna de las 18 trayectorias: `no_effect_before_its_cause`, `loss_is_not_undone`,
`debt_follows_delivery`, `perfusion_follows_output_not_pressure`, `haemoglobin_follows_red_cells_and_volume`,
`consciousness_follows_a_mechanism`, `no_arrest_is_invented`, `source_control_is_recorded`. Un invariante heredado que
no dijo nada aquí o bien no halló nada que decir o bien no tiene entradas que leer en esta familia. Lo segundo es lo
que pasa con los del libro de la sangre y el del control de la fuente, que esta familia no tiene.

### Lo que la sombra registró al abrirse

La sesión de sombra de las dieciocho trayectorias registró el mismo fallo declarado, que es anterior a este trabajo y
no lo produce: el núcleo vivo de este árbol es un **candidato** del linaje y la compuerta lo dice. Se publica porque
un lector tiene que saber con qué núcleo se midió.

* `ShadowFailure(minute=0, where='ensemble:lineage', exception='CoreLineageNotCertified', message='the live common
  core PHASE2_AMENDMENT_5 is not a certified member of the core lineage: CANDIDATE (active_core_certified)',
  classification='MAPPING_GAP')`


## 7 · Lo que esta línea no hizo

- No se tocó la fisiología. Ninguna intervención cambió de efecto, de horizonte ni de magnitud, y ninguna trayectoria
  se construyó modificando lo que el motor hace.
- No se eligió ni se calibró ningún parámetro, y no se abrió ninguna enmienda del núcleo común.
- No se amplió ninguna autoridad, no se tocó ninguna concesión ni ninguna instantánea, no se abrió ninguna familia
  nueva a la sombra y `COMMON_CORE_RUNTIME_AUTHORITY` sigue apagada.
- No se tocó `clinical_core/`, el lector, `family_parser.py`, `active_order_context.py`, los baselines, `validation/`
  ni ningún registro sellado de `docs/revision/`.
- No se tocó `development_trajectory.py`: los once invariantes heredados se corren tal como están, y lo que no vale de
  uno de ellos en esta familia se dice al lado, no se corrige en su archivo.
- No se generó la narrativa de ningún caso, no se añadió nada al banco y no se avanzó ninguna etapa de la máquina de
  estados de generación.
- No se eligió la familia: se recomienda una, medida, y la elección es docente.
- No hay puntaje, nivel, ranking ni tabla de posiciones, y de ninguna conducta se dice que estuviera bien o mal.
- Ninguna persona docente ha revisado todavía ninguna de estas dieciocho trayectorias, y nada se escribió en ningún
  almacén de revisión.
- No se usó ningún modelo de lenguaje en ninguna ruta de este trabajo.

## 8 · Lo que queda abierto a decisión docente

- **Cuál familia sigue.** La medición recomienda `opioid` y deja dicho por qué, con lo que juega en contra. Elegirla,
  elegir otra o abrir primero una familia nueva a la sombra es una decisión docente. `FD-CASES-01`.
- **El estado intermedio que la capa de los planos no nombra.** Hay familias con trayectorias **corridas y no
  revisadas** —el edema pulmonar y la bradicardia, de la línea de los casos educativos— y la capa de los planos sólo
  reconoce «corridas y revisadas». Nombrar ese estado cambiaría el significado de una compuerta publicada, así que no
  se tocó. `FD-CASES-02`, `TD-305`.
- **Abrir una tercera familia al núcleo común.** Para cualquier familia que no sea la hemorragia digestiva o el
  opioide, el primer paso no son las trayectorias: es decidir si entra en la lista de familias vivas de la sombra, y
  en seis de ellas, si se escribe el adaptador que no existe. `FD-CASES-03`.
- **Las categorías de manejo de los nueve caminos.** Son de autor y propuestas, con el mismo alcance que las de los
  diez caminos de la hemorragia digestiva. Confirmarlas, cambiarlas o descartarlas es docente. `FD-CASES-04`.
- **Cuál de las dos compuertas de la secuencia única rige.** La de los planos cuenta lo que la familia declara y no
  rechaza ninguna familia; la de aquí mide lo que la sala muestra y rechaza cuatro. Cuál de las dos es la compuerta de
  registro es una decisión docente. `FD-CASES-05`.
- **Qué se hace con las cuatro familias que la compuerta medida rechaza.** Que un síndrome coronario agudo no muestre
  ninguna respuesta a ninguna de sus acciones definitivas dentro de una hora es un hallazgo sobre el simulador, y qué
  hacer con él —acotar la oportunidad declarada, ampliar el horizonte o declarar la ausencia observable— sigue sin
  decidirse. `FD-CASES-06`, y es la misma decisión que `TD-226` ya nombraba.
- **La revisión humana de estas trayectorias.** Si se revisan por lotes como las veinte de la etapa 3B, en la misma
  *Faculty Trajectory Review*, o si no se usan. Esta línea no las somete a ninguna revisión y no toca ninguna
  retención del lanzador. `FD-CASES-07`.
- **El invariante heredado cuya premisa necesita una autoridad.** `one_source_for_each_variable` llama violación a una
  diferencia entre el núcleo y la sala «en un minuto que la autoridad posee», y fuera de la hemorragia digestiva
  ninguna autoridad posee nada. Aquí se requalifica con la concesión leída y el hallazgo se publica entero; arreglarlo
  en su archivo movería el digesto que el registro sellado de la etapa 3B nombra. `FD-CASES-08`, `TD-300`.


---

## Apéndice técnico

Para quien quiera comprobar una cifra. Nada de esto hace falta para leer lo de arriba.

- **De dónde sale cada cosa.** Lo que el motor soporta, de
  `test_case_opportunity_blueprint_analysis.engine_action_kinds` y `clinical_context`, **reutilizados**; el
  horizonte, de `test_case_trajectories.horizon_of`, **reutilizado**; los encuentros de las trayectorias, de
  `pilot_acceptance.Encounter`, que es el camino de órdenes de la página, con el lector congelado y el libro de
  órdenes; el cuadro completo, de `development_trajectory`, que **sólo lee** lo que el núcleo ya calculó, por la
  **primitiva única de repetición** (`runtime_shadow_families._replay_trajectory`); las concesiones, de
  `runtime_pressure_grant` y `runtime_ne_grant` por `test_case_trajectories.certified_domain`; las vías comunes por
  familia, **citadas** de `docs/PHASE3_MECHANISM_MATRIX.md` §4 y §3.3 y **no recalculadas**. Nada se reimplementa.
- **Cómo se mide el horizonte.** El mismo arribo jugado dos veces —con la intervención y sólo esperando— con los
  mismos minutos, cada 5 minutos hasta el minuto 60 **o hasta donde el control llegue**. El horizonte de
  una variable es el primer minuto en que las dos lecturas difieren. **No hay umbral ni tolerancia**: un umbral
  sería un parámetro elegido.
- **La orden con que se mide cada intervención** está escrita en `ORDER_TEXT` y **comprobada contra el lector**: si
  el encuentro no la lee como la clase que la fila nombra, la medición falla en vez de publicar una fila que nombra
  otra cosa. Una clase que el lector lee como otra se dice en la fila (`READS_AS_ANOTHER_CLASS`).
- **Los invariantes.** Los once de la etapa 3B se corren sin tocarlos; cinco más se añaden para esta familia y tres
  cruzan las trayectorias. Cada uno nombra la clase de mecanismo que protege, y los tres del registro se dicen del
  registro y no de la fisiología. Un invariante que no puede leer sus entradas **se nombra**, en vez de contarse
  como un invariante que pasó.
- **Las trayectorias.** 6 turnos de 10 minutos sobre cada caso, con la reevaluación en el mismo texto
  de la orden, de modo que los puntos de decisión de los nueve caminos son los mismos minutos. Ninguna autoridad se
  abre: las banderas de autoridad y de piloto se quitan del entorno mientras cada encuentro trabaja y se reponen al
  salir.
- **La semilla.** Fija, 1234. Dos corridas dan los mismos bytes, y una prueba lo compara.
- **Deuda que este documento abre.** `TD-300` (la premisa del invariante heredado), `TD-301` (el mensaje de un
  invariante heredado que nombra el perfil de la hemorragia digestiva en cualquier familia), `TD-302` (el alcance
  medido de esta familia), `TD-303` (el linaje candidato con que se midió), `TD-304` (la clase definitiva que el
  lector nunca emite) y `TD-305` (la capa de los planos no ve las trayectorias de otras familias).
- **Huella de lo medido**, para que un cambio de medición no pase inadvertido:

  - `next_family_opportunity_v1` → `a84c5b00940b2ce125de12ac50cc71db286453cc827b0b02bc28b3368648034a`

**Sin:** fisiología nueva, parámetro elegido o calibrado, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad; sin tocar ninguna
concesión ni instantánea; sin abrir ninguna familia nueva a la sombra; sin aprobar ningún marco; sin declarar
ninguna oportunidad; sin generar casos ni añadirlos al banco; sin IA; sin puntaje, ranking ni tabla de posiciones;
sin iniciar el piloto.
