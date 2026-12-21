# Preparación de la Enmienda 5 del núcleo común

**Estado: preparación. La Enmienda 5 NO está abierta.** Este documento ordena lo que ya está medido en la rama
`phase-2-amendment-5-common-mechanisms` y dice en qué orden podría integrarse, qué costaría cada pieza y qué queda
fuera. No elige ningún parámetro, no toca `clinical_core/` y no concede ninguna autoridad.

**La condición de apertura ya se cumple (2026-12-20).** Abrir la etapa exigía que la **Enmienda 4 estuviera
certificada** —mientras fuera `CANDIDATE`, una etapa encima rompería la reconstrucción del linaje, porque cada etapa
reconstruye a su predecesora y una predecesora no certificada no es un punto de partida válido—. La Enmienda 4 quedó
`CERTIFIED` el 2026-12-20 (FD-A4-17) y esta rama ya parte de ese núcleo: `core_lineage_verdict()` da `ok: true`,
`status: CERTIFIED`, `failed: []` sobre `PHASE2_AMENDMENT_4`. Que la condición se cumpla **no abre la etapa**: abrirla
sigue siendo una decisión de etapa, y la secuencia de la §2 sigue siendo el orden que el riesgo sugiere, no uno
aprobado.

## 1. Lo que hay medido, y lo que cada pieza exige

| Pieza | Qué es hoy | Qué exigiría integrarla | Riesgo sobre lo certificado |
|---|---|---|---|
| **W1 · consciencia bidireccional** | un solo mecanismo para todas las familias, medido fuera del núcleo | un estado común que suba y baje con la causa, con su reversión declarada | toca el canal neurológico compartido, que hoy vale cero en las veinte trayectorias de 3B |
| **W2 · oxígeno suplementario** | la atribución respiratoria verificada (D9): el efecto en el opioide **no** es un artefacto, porque el impulso hipóxico está **estructuralmente no disponible** y el efecto que queda es el de la saturación | nada nuevo en el núcleo: lo verificado es que el mecanismo existente basta | ninguno: es una verificación, no una física nueva |
| **W4 · fracción nutritiva** | `REGIONAL_PERFUSION_CANDIDATE_V1`, con la medición de que **no** cierra la inversión de D5 | la fracción en el núcleo, la integración leyendo entrega **regional** y no global, dos parámetros `PROVISIONAL`, y el relleno capilar leyendo esa perfusión | el relleno capilar es un valor **ADOPTADO** del motor heredado: cambiar lo que lee lo toca |
| **W6 · familia de hipoglucemia** | `HYPOGLYCEMIA_DEVELOPMENT_FAMILY_V1`, ya **corrida por el motor** (X6): la glucemia cae a 26 mg/dL en tres horas y el paciente termina despierto, con el relleno capilar, el lactato y la entrega quietos y once latidos más | **una** capacidad del núcleo: un mapeo glucosa → carga sistémica reversible, `UNSET` por omisión, con la misma forma que el mapeo hipoxémico ya tiene. Más los **dos escritores propios** de la familia, que no son del núcleo | el menor de los cuatro: una entrada apagada por omisión |

## 1.1 · La pieza de W6, con su forma exacta (medida el 2026-12-20, ciclo de consolidación)

Es la pieza que el orden pone primero, así que su contrato de inserción se escribe antes y no durante.

**Lo que entraría en `CoreProfile`,** con la misma forma que el par hipoxémico ya tiene y `UNSET` por omisión:

| campo | forma | por omisión |
|---|---|---|
| `hypoglycaemic_cerebral_mapping` | puntos (mg/dL → señal 0..1), lineal entre ellos y sostenido fuera | `None` |
| `hypoglycaemic_to_burden_gain` | la ganancia sobre esa señal | `None` |

**Dónde se lee.** En la señal que alimenta `encephalopathy.burden_after`, al lado de `delivery_failure`. Nada más:
ni el canal simpático (que **ya** lee la glucosa, con `sympathetic_per_hypoglycaemia_mg_dl`), ni la escala de
categorías, ni las constantes de tiempo, ni el relleno capilar, ni el lactato, ni ninguna pantalla.

**La decisión que la inserción obliga a tomar, y que esta preparación NO toma:** cómo se combinan dos señales sobre
la misma coordenada reversible cuando un paciente tiene las dos cosas —hipoglucemia e hipoperfusión—. El máximo, la
suma acotada o una con prioridad son tres respuestas distintas y clínicamente distintas. Es el mismo problema de «un
solo dueño» que el canal T resolvió en la Enmienda 3, y aquí está **abierto**: los experimentos de X6 corrieron un
paciente con la entrega intacta, que no lo plantea.

**Un aviso para quien elija los puntos del mapeo.** Elegirlos mirando la lectura estacionaria **sobreestima** el
deterioro: el mecanismo común integra la carga con tau_rise 1,65 min y tau_clear 8,5 min, de modo que la carga va por
detrás de la glucemia. En la trayectoria sin dextrosa el minuto 60 cae del nivel 1 al nivel 0 al pasar del
estacionario al curso integrado, y la recaída por sulfonilurea del 2 al 1. La elección debe hacerse **sobre el curso
integrado** (`course`), no sobre el límite superior (`trajectory`).

**Lo que la familia trae ella misma, y no es de la enmienda:** un módulo de enfermedad que baje la glucemia y una
intervención que la suba, sobre `Channel.GLUCOSE` —que existe, con banda adoptada [15; 350], y que **ningún** módulo
de enfermedad del núcleo escribe hoy—. En X6 corren como sondas (`GlucoseFallProbe`, `DextroseProbe`) y reproducen
exactamente la glucemia declarada; promoverlas es escribir el módulo de la familia, trabajo de la migración.

## 1.2 · La pieza, implementada como candidato y medida (2026-12-20)

`test_core_amendment_5_candidate.py` · `test_phase3_amendment_5_candidate.py` (8 pruebas). La pieza entra por donde
§1.1 dice y por ningún otro sitio: el compuesto se calcula con las piezas reales del núcleo
(`systemic_consciousness.delivery_failure`, `encephalopathy.burden_after`, `systemic_consciousness.category_index`,
las constantes de la Enmienda 2) y lo único que se añade es **una fuente más para la misma coordenada**. No se tocó
`clinical_core/`.

**La decisión de §1.1, ahora con números.** El paciente que la obliga: una hemorragia digestiva con rescate tardío al
minuto 120 **y** una hipoglucemia concurrente hasta 38 mg/dL —un diabético en tratamiento que sangra, que no es una
rareza—. Las tres reglas sobre **el mismo** paciente, 301 minutos:

| regla | qué dice | peor nivel | carga máxima |
|---|---|---|---|
| `OXYGEN_PRIORITY` | la entrega manda mientras haya déficit; la glucosa sólo cuenta cuando no lo hay | **1** | 0,452 |
| `MAXIMUM` | la coordenada tiene un valor y lo fija quien más la empuja; no se suman insultos | **2** | 0,623 |
| `BOUNDED_SUM` | los dos insultos se acumulan, acotados en 1 | **3** | 0,968 |
| *(el núcleo de hoy)* | *sólo mira la entrega: de las dos cosas que tiene el paciente, ve una* | *1* | — |

**Elegir la regla mueve el nivel observable dos categorías, de 1 a 3.** Por eso es una decisión clínica y no una
preferencia de implementación, y por eso se mide antes de pedirla. Con las tres el paciente **recupera** al nivel 0
tras el rescate: la pieza no toca la reversibilidad, que sigue siendo la del núcleo.

**Y lo que la pieza cambia en la tercera familia**, que es la razón de ser de la enmienda: hoy el motor lleva una
glucemia de 118 a 26 mg/dL sin mover la consciencia en ninguna de las 181 filas —el paciente llega **despierto**—.
Con la pieza puesta, el mismo paciente recorre 0 → 0 → 2 → 3. La mitad adrenérgica no cambia: sigue dando 80 → 91 lpm.

**Lo que sigue sin decidirse:** ninguna regla elegida (`CHOSEN_RULE is None`), ninguna ganancia aprobada
(`APPROVED_GAIN is None`), ningún punto del mapeo calibrado, la enmienda sin abrir y nada de esto en ninguna pantalla.

## 1.3 · El agregador multifactorial, construido y medido (2026-12-21)

`test_core_multifactor_consciousness.py` · `test_phase3_multifactor_consciousness.py` (15 pruebas). El mandato que
autoriza la enmienda pide una arquitectura que combine las **cargas** antes de traducirlas a categorías, y nombra
cuatro cosas que hay que evitar. Están atadas por construcción, no por disciplina:

| hay que evitar | cómo queda atado | comprobado |
|---|---|---|
| doble contabilización | la entrega es una **vía final común** y un producto exacto: aporta **una** carga, repartida entre flujo, transportador y saturación por su parte del déficit logarítmico | el producto de los factores reproduce la entrega del núcleo; las tres partes suman 1; la carga de la vía es la suma de sus tres partes y no el triple |
| enmascaramiento | se devuelve la carga de **cada** causa activa y cuál mandó | hemorragia + hipoglucemia: las dos activas, `set_by` dice cuál, y la carga es la de la que más empuja |
| aritmética de ordinales | las cargas van en [0, 1] y la categoría se deriva **una vez**, al final | el nivel del compuesto es `category_index` de la carga total, y nunca la suma de las categorías por separado, que exagera |
| irreversibilidad por omisión | sólo la lesión neurológica es piso; el resto limpia | una glucemia corregida devuelve la carga a 0 y el nivel a 0; una lesión estructural sostiene el nivel aunque todo lo demás esté corregido |

**Seis causas, por su mecanismo y no por el órgano que lo sufre:** flujo (`Q/Q_a`), transportador (`Hb/Hb_a`),
saturación (`SpO₂/SpO₂_a`), sustrato (glucemia), depresor central (`aux.central_availability`) y lesión estructural
(`state.N`). Las tres primeras **comparten la vía de la entrega** y por eso no suman tres cargas: suman una.

**Lo que la atribución enseña sobre un paciente real** (hemorragia con rescate tardío): al minuto 120 el déficit de
entrega es **97 % del flujo y 3 % del transportador**, que es exactamente lo que una hemorragia reanimada con
cristaloide hace —falta volumen, la hemoglobina apenas ha caído—; tras la transfusión los dos factores pasan **por
encima** del de llegada (1,318 y 1,244) y se declaran como compensadores, no como culpables.

**Un hallazgo que no se tapó.** La causa respiratoria sola —retirar el oxígeno a quien llegó con FiO₂ 1,0— baja la
saturación de 97 a 73 % y la entrega a 0,756, y **la carga de consciencia se queda en cero**: la rampa de fallo de
entrega del núcleo no empieza a pesar hasta más abajo. El agregador atribuye el déficit entero al factor
respiratorio; quien no lo cuenta es la rampa. Dónde debe empezar esa rampa es una **decisión clínica** (FD-A5-04), y
no se movió ningún corte para que el número saliera distinto.

**Qué falta para que esto sea la Enmienda 5 de verdad:** su módulo de etapa en `clinical_core/`, los dos campos de
perfil `UNSET` por omisión, el registro abierto hasta certificar, su entrada en el índice y su miembro en el linaje.
Eso es la **apertura formal**, y se hace sobre contenido ya medido: el de arriba.

## 2. El orden que el riesgo sugiere, no una decisión tomada

1. **W6 primero.** Es la pieza más pequeña (una entrada, apagada por omisión), ejercita el núcleo con una familia
   nueva sin tocar ningún valor adoptado, y es la que mejor comprueba la tesis de que una familia nueva se paga con
   fisiología general y no con mecanismos propios.
2. **W1 después.** Un estado común bidireccional es la pieza que más familias comparten y la que el hallazgo de 3B
   —el canal neurológico compartido en cero— señala como la siguiente carencia real.
3. **W4 al final, o no en esta etapa.** Exige dos parámetros nuevos y tocar lo que lee el relleno capilar, que es el
   acierto del núcleo y un valor adoptado. Una familia distributiva (anafilaxia) ejercitaría su segunda entrada; sin
   ella, la carga de cortocircuito queda medida y no ejercitada.
4. **W2 no entra como física.** Su resultado es una verificación: el mecanismo que ya existe basta y la atribución es
   correcta. Entra en el registro, no en el núcleo.

## 3. Lo que esta preparación NO decide

Ningún parámetro, ningún umbral, ninguna ganancia, ningún testigo elegido. Ninguna autoridad nueva: la Enmienda 5,
como las cuatro anteriores, nacería **apagada por omisión** y en sombra. Ninguna validación clínica. Ningún
despliegue a residentes. El piloto sigue pospuesto. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

## 4. Deuda que arrastra

**`TD-185` quedó cerrada el 2026-12-20, antes de abrir la etapa, que era el orden que este documento pedía.** La
indirección vive fuera del núcleo (`test_core_stage.NEWEST`, resuelto desde `CORE_LINEAGE[-1].reversal`): 65 archivos
y 70 importaciones pasaron a pedir «la más nueva» en vez de «la cuarta», seis siguen nombrándola con motivo escrito, y
una guarda sobre el árbol de sintaxis impide que vuelvan a nombrarla sin él. Ninguna fuente de `clinical_core/` se
tocó. Lo que sigue es el diagnóstico que llevó a eso, y queda por su valor de registro.

El repunte de etapa era manual y crecía con cada enmienda (`TD-185`): abrir la Enmienda 5 obligaba a repuntar de nuevo
todos los guardias que nombraban a la Enmienda 4. Es trabajo mecánico, no clínico, y conviene cerrarlo antes de
abrir la etapa, no después. **Medido sobre el candidato certificado:** 105 archivos de prueba nombran una etapa por su
nombre —**53** sólo leen la vista del árbol (repunte mecánico) y **48** usan una constante de la etapa—, más 8 módulos
que no son pruebas y que ya resuelven la etapa desde `CORE_LINEAGE[-1].reversal` y no necesitan nada. Los que nombran
una etapa **anterior** a propósito fijan un hecho histórico y **no** son deuda. El diseño medido es un módulo que
exponga la etapa más nueva resuelta desde el linaje, más una guarda que impida nombrarla por su nombre; **no** renombra
constantes, para no repetir la trampa que ya se pagó en este ciclo (un repunte demasiado ancho rompió la prueba de que
la norepinefrina existe sólo en los archivos de su propia etapa).

`TD-186` añade la otra: cada certificación de enmienda vuelve a chocar con la afirmación «el núcleo vivo está
certificado», y queda abierto si el repositorio quiere una forma explícita de decir «estoy certificando» en vez de
deducirlo de la palabra del registro. La adaptación que cerró el caso en la Enmienda 4 ya es genérica, así que esto
**no** bloquea abrir la Enmienda 5.
