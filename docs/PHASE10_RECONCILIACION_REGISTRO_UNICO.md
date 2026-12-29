# Reconciliación del registro único de decisiones pendientes

**Generado.** Este archivo lo produce `test_decision_reconciliation_analysis.render` y se compara byte a
byte con su generador: no se edita a mano. Apartado 9 del mandato del 2026-12-29.

**Qué es.** La clasificación de **cada** entrada de `docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md` en una
de las siete clases que el mandato fija, con sus dependencias y con la autorización que ya tiene, para no
volver a pedirla. **Nada se borra:** el registro sigue siendo la fuente y conserva su texto; esto dice en
qué clase queda cada fila.

**Qué no es.** No es una decisión, no concede nada, no toca fisiología, autoridad, el lector,
`clinical_core/`, `validation/`, los baselines ni ningún registro sellado, y no usa IA.

## El inventario, leído del registro

- entradas con identificador propio: **95**
- secciones con los seis campos y sin identificador: **17**
- **total: 112**, todas clasificadas
- secciones estructurales excluidas, por no llevar ni identificador ni campos de decisión: 5

El inventario se **lee** del documento y no se escribe a mano: una entrada nueva que esta capa no clasifique
deja la reconciliación incompleta y su prueba roja. Es la única forma de que el número signifique algo.

## Las siete clases

| Clase | Entradas | Qué dice | Qué **no** se sigue de ella |
|---|---|---|---|
| `RESUELTA_EXPLICITAMENTE` (resuelta explícitamente) | **23** | una decisión nombrada la resolvió, y el registro conserva la fila con su nueva clase. | Que esté implementada, certificada o validada clínicamente. Resolver una dirección no aprueba ninguna magnitud. |
| `AUTORIZADA_PARA_IMPLEMENTACION` (autorizada para implementación) | **21** | el trabajo está autorizado y no requiere volver a preguntar; lo que falta es hacerlo. | Que su resultado esté aprobado, ni que activarlo esté concedido. La autorización es del trabajo, no de su efecto sobre lo que el residente ve. |
| `AUTORIZADA_PARA_INTEGRACION_EXPERIMENTAL` (autorizada para integración experimental) | **6** | puede construirse, encenderse en desarrollo y medirse, con sus magnitudes marcadas como candidatas. | UNA DECISIÓN EXPERIMENTAL NO EQUIVALE A UNA APROBACIÓN CLÍNICA. No valida ninguna magnitud, no amplía ninguna autoridad y no llega a ningún residente. |
| `SUPERADA_POR_EVIDENCIA_POSTERIOR` (superada por evidencia posterior) | **6** | una medición o una decisión posterior cambió su premisa o la repartió en otras entradas. | Que la pregunta haya desaparecido: la fila sigue, y dice qué entrada la sustituye. |
| `PENDIENTE_DE_VALIDACION_CLINICA` (pendiente de validación clínica) | **32** | exige elegir una magnitud fisiológica, un ancla clínica o un juicio clínico que nadie ha dado. | Que el desarrollo esté detenido: cada fila declara qué sigue siendo posible sin ella. |
| `PENDIENTE_DE_VALIDACION_EDUCATIVA` (pendiente de validación educativa) | **17** | exige una decisión docente sobre metodología, currículo o lo que el residente ve. | Que la infraestructura falte: en casi todas está hecha, probada y apagada. |
| `DIFERIDA_POR_DECISION_INSTITUCIONAL` (diferida por decisión institucional) | **7** | se posterga por indicación expresa, y NO SE ELIMINA DEL REGISTRO. | Que detenga ninguna línea independiente. Diferida es diferida, no cancelada. |

## Lo que el mandato de hoy mueve

De las 112 entradas, **38** cambian de clase por un
apartado del mandato de hoy. Por apartado:

- **mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico)**: `C-D12`, `C-D13`, `C-D14`, `C-D16`, `C-D22`, `P-1`
- **mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 2 (resolución de TR-1 a TR-5)**: `TR-3`, `TR-4`, `TR-5`
- **mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 3 (resolución de D0 a D8)**: `C-D0`, `C-D1`, `C-D2`, `C-D3`, `C-D4`, `C-D5`, `C-D6`, `C-D7`, `C-D8`, `F-2`, `GI-D3`
- **mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 8 (currículo y Management Trace)**: `E-C1`, `E-C2`, `E-C3`, `N-1`, `N-3`, `P-2`, `Q-1`, `Q-3`, `U-1`, `U-2`, `U-7`, `casillas_encuadre`, `contradiccion_casillas`, `encuadre_r1_06`, `observado_solo_por_ordenes`
- **mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 9 (reconciliación del registro único)**: `N-2`, `R-1`, `R-2`

Las que el encargo nombra expresamente como resueltas —`TR-1` a `TR-5`, `D0` a `D8` y `C-D12` a `C-D14`—
cambian todas de clase, y ninguna se retira del registro. Tres no quedan en `RESUELTA_EXPLICITAMENTE`, y la
razón está declarada, no deducida:

| Entrada | Clase en que queda | Por qué no es «resuelta explícitamente» |
|---|---|---|
| `TR-1` | `SUPERADA_POR_EVIDENCIA_POSTERIOR` | el ciclo del 2026-12-29 midió que su premisa era parcialmente falsa y la repartió dentro de TR-5, que es la que el mandato aprueba: resolverla es resolver TR-5. |
| `TR-2` | `SUPERADA_POR_EVIDENCIA_POSTERIOR` | su plomería quedó construida y medida, y la pregunta clínica que quedaba se trasladó a TR-4, que es la que el mandato aprueba. |
| `TR-3` | `AUTORIZADA_PARA_IMPLEMENTACION` | el mandato autoriza «toda la implementación necesaria» y dice expresamente que la **activación** sigue condicionada a sus cuatro requisitos técnicos y cuatro docentes: autorizar implementar no es resolver la concesión. |

**Lo que no se leyó, dicho donde importa.** El apartado 3 del mandato llegó recortado a esta
reconciliación, de modo que las resoluciones de `C-D12`, `C-D13`, `C-D14`, `C-D5`, `C-D6`, `C-D7`, `C-D8`
se clasifican **por la instrucción del encargo** y no por su literal, que no se leyó. La clase es la que el
encargo indica; el texto de cada una cita lo que su propia fila recomendaba, no una frase del mandato que
esta capa no tiene delante.

## La clasificación, entrada por entrada

### Resuelta explícitamente — `RESUELTA_EXPLICITAMENTE` (23)

| Entrada | Clase | Por qué, y qué deja fuera | Depende de |
|---|---|---|---|
| `C-D0` | `RESUELTA_EXPLICITAMENTE` | el apartado 3 resuelve D0: estados de llegada individuales, empezando por los candidatos ya medidos de los dos pacientes de GI, y la deuda de oxígeno no se deduce sólo del lactato. La implementación ya estaba hecha y probada; lo que faltaba era la posición, y es la que el mandato da. **Lo que su clase no cubre:** ninguna magnitud queda aprobada como calibración clínica: la banda sigue siendo candidata y la dirección del desajuste medido (corto en 108 de 117 minutos) sigue sin revisión docente de trayectorias. | — |
| `C-D1` | `RESUELTA_EXPLICITAMENTE` | el apartado 3 resuelve D1: separar frecuencia observada, basal, compensación simpática, reserva cronotrópica, conducción y escape. La premisa de que exigía una Enmienda ya había resultado falsa al medirla, así que la resolución no reabre ninguna ganancia certificada. **Lo que su clase no cubre:** la separación en seis términos es trabajo nuevo, no una fila cerrada: autorizada, no hecha. | `C-D0` |
| `C-D12` | `RESUELTA_EXPLICITAMENTE` | el encargo de hoy declara C-D12 resuelta. La fila recomendaba (a) —declarar la asimetría de retención como limitación vigente— hasta que hubiera revisión docente. **Lo que su clase no cubre:** el literal no se leyó; (b) y (c) seguirían siendo elegir magnitudes y reabrirían la calibración de presión de GI, hoy cerrada para desarrollo. | `C-D13` |
| `C-D13` | `RESUELTA_EXPLICITAMENTE` | el encargo de hoy declara C-D13 resuelta. La fila recomendaba (a) —enseñar el deterioro alargando el reloj—, la única que no elige ninguna cifra y no reabre C-D7. **Lo que su clase no cubre:** el literal no se leyó; qué horizonte muestra el paquete docente sigue siendo lo que cambia, no la fisiología. | — |
| `C-D14` | `RESUELTA_EXPLICITAMENTE` | el encargo de hoy declara C-D14 resuelta. La fila recomendaba (b) —adoptar el lector sucesor con `DELIBERATE_PHYSIOLOGICAL_DIFFERENCE` y declarar exactamente dos entradas— sin tocar la garantía histórica ni el *golden* sellado. **Lo que su clase no cubre:** el literal no se leyó; cada diferencia declarada sigue exigiendo su dirección comprometida de antemano, su fundamento y la referencia de una revisión de trayectoria. | `C-D3` |
| `C-D2` | `RESUELTA_EXPLICITAMENTE` | el apartado 3 resuelve D2: desarrollar la respiración desde la fisiología ácido-base y ventilatoria, respetando las demás causas de taquipnea —que es exactamente la fracción de la taquipnea de llegada que esta fila pedía decidir. **Lo que su clase no cubre:** la fracción atribuible a la acidemia queda acotada por la instrucción, no numerada. | `C-D0`, `GI-D3` |
| `C-D22` | `RESUELTA_EXPLICITAMENTE` | cual mitad del producto de GI se declara primero. El mandato de hoy ya fija el orden: resolver la entrega de llegada antes de fijar la reserva de extraccion. **Lo que su clase no cubre:** la medicion respalda ese orden en vez de solo obedecerlo: el inventario ancla la entrega de llegada con 8 filas y la reserva con 0, que no esta ni entre los 17 parametros. Con el producto fijo, mover la reserva de 1,0 a 3,0 deja deficit, deuda y presion media identicos en los 61 minutos y cambia UNA etiqueta en UN minuto. El valor sigue siendo clinico. | `C-D0` |
| `C-D3` | `RESUELTA_EXPLICITAMENTE` | el apartado 3 resuelve D3: separar saturación, contenido arterial y entrega tisular, y «en GI aislada no debe existir una caída de saturación simplemente porque disminuya la hemoglobina». Es lo que la fila recomendaba y lo que el ciclo `phase-5-gi` ya había dejado `RESUELTO_EFECTIVAMENTE`: la SpO₂ no se tocó. **Lo que su clase no cubre:** ninguno; es la única de las nueve que no depende de magnitud ni aprobación. | — |
| `C-D4` | `RESUELTA_EXPLICITAMENTE` | el apartado 3 resuelve D4: una lectura común de consciencia basada en mecanismos específicos por causa. El apartado 2 añade que el destino es que perfusión y consciencia emerjan del estado fisiológico común por sus respectivos mecanismos. **Lo que su clase no cubre:** `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta, y la unificación no se puede juzgar sobre la paciente de 72 años, que no mueve la consciencia en ninguna condición. | `C-L1`, `TR-4` |
| `C-D5` | `RESUELTA_EXPLICITAMENTE` | el encargo de hoy declara D5 resuelta. La fila pedía revisar la respuesta del gasto a precarga frente a poscarga, no subir la ganancia del relleno, y protegía el signo. **Lo que su clase no cubre:** el literal de la resolución de D5 no se leyó en esta reconciliación (ver `LITERAL_NO_LEIDO`); y no hay ancla publicada por litro, así que la magnitud sigue siendo modelado y la ganancia sigue `CANDIDATE`. | `TR-3`, `TR-4` |
| `C-D6` | `RESUELTA_EXPLICITAMENTE` | el encargo de hoy declara D6 resuelta. La alternativa (c) —hemostasia con fracción residual y resangrado— está implementada y probada tras `MRS_PHASE5_GI_SOURCE_CONTROL`, apagada por omisión, sin ajustar ningún número. **Lo que su clase no cubre:** el literal no se leyó; y la advertencia material de la propia fila sigue en pie: la puerta de gastroenterología es alcanzable en la página viva y nunca fue revisada (`TD-377`). Cablear el rediseño en la autoridad viva sigue sin hacerse. | `C-D0`, `C-D4` |
| `C-D7` | `RESUELTA_EXPLICITAMENTE` | el encargo de hoy declara D7 resuelta. La fila la dejaba `ABIERTO` a propósito, dependiente de la escala absoluta de la tasa, que sólo se identifica junto con la de presión. **Lo que su clase no cubre:** el literal no se leyó; y acoplar la pérdida a la presión cambia a la vez el significado de las ocho trayectorias con vasopresor y volumen insuficiente. | `C-D6`, `C-D13` |
| `C-D8` | `RESUELTA_EXPLICITAMENTE` | el encargo de hoy declara D8 resuelta. El invariante heredado compara la entrega relativa a la de llegada con una demanda relativa al reposo: dos unidades. La fila recomendaba (a) —dejarlo, con el invariante propio corriendo al lado— porque corregirlo en el sitio invalidaría la procedencia de un registro sellado. **Lo que su clase no cubre:** el literal no se leyó; si la resolución fuese (b), exige una sucesión declarada del conjunto de la etapa 3B, no una edición en el sitio. | `C-D0` |
| `E-1` | `RESUELTA_EXPLICITAMENTE` | resuelta por la decisión docente del 2026-12-22: el criterio es el cruce de las cinco columnas (`FD-ROUTE2-01`), implementado y medido. | — |
| `E-2` | `RESUELTA_EXPLICITAMENTE` | resuelta por la misma decisión: la firma de los dos lectores de la pantalla cambió de forma reversible (`FD-ROUTE2-09`). | — |
| `E-C1` | `RESUELTA_EXPLICITAMENTE` | el apartado 8 aprueba el marco de Medicina de Urgencia «para lectura formativa en el entorno correspondiente, sin conceder evaluación sumativa ni certificación de competencias». Es la alternativa (a) sola, que es lo que la fila recomendaba, y deja (b) expresamente no concedida: las dos decisiones siguen siendo dos. **Lo que su clase no cubre:** la condición de diseño del propio apartado —que la lectura aparezca en el momento educativo adecuado, sin contaminar el razonamiento inicial ni la reflexión previa a la comparación— es parte de la aprobación, y la escalera de seis etapas sigue con S1 a S3 `NOT_GRANTED`, de modo que S4 no se puede conceder sin salto. | — |
| `F-1a` | `RESUELTA_EXPLICITAMENTE` | resuelta en su dirección por `FD-MECH3-04`: la vía difusiva agrava y nunca inicia, y los 120 minutos de carga cerebral sobre pacientes que compensaban pasaron a 0, sin inventar ninguna magnitud. **Lo que su clase no cubre:** su requisito —confirmarla sobre la embolia de 33 años— es lectura humana de trayectorias y sigue en cero. | — |
| `N-2` | `RESUELTA_EXPLICITAMENTE` | **cambia de clase hoy**, y en la dirección de no tocar los intentos. El apartado 9 prohíbe los rellenos retroactivos masivos, de modo que reescribir la marca de los intentos ya guardados queda descartado y la alternativa vigente es la que la fila recomendaba: leer campo por campo. Lo que queda es que ninguna lectura trate la marca del bloque como evidencia de retrospección. **Lo que su clase no cubre:** `reflection_of` ya distingue a qué pregunta contesta cada respuesta; la marca del bloque sigue en los intentos guardados y no se toca. | `N-1` |
| `Q-3` | `RESUELTA_EXPLICITAMENTE` | **cambia de clase hoy**. La fila decía «va con E-C1: el mismo tipo de concesión», y separaba abrir la compuerta en desarrollo de conceder la lectura formativa. El apartado 8 concede las dos cosas: los campos de captura y la lectura formativa de Urgencia. **Lo que su clase no cubre:** la lectura formativa queda concedida con su condición de momento; el instrumento de evaluación sigue sin conceder. | `E-C1`, `N-1` |
| `TR-4` | `RESUELTA_EXPLICITAMENTE` | el apartado 2 aprueba la neutralidad transitoria de la compuerta de consciencia durante la transferencia del relleno capilar, y dice que es **una solución transitoria de integración, no una afirmación fisiológica definitiva**. **Lo que su clase no cubre:** el destino declarado —que perfusión y consciencia emerjan del estado fisiológico común por sus respectivos mecanismos— sigue sin implementar, y `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta. | — |
| `TR-5` | `RESUELTA_EXPLICITAMENTE` | el apartado 2 aprueba conservar sin modificaciones innecesarias los tres lectores que reciben correctamente el valor común y resolver los otros tres según su función, más la re-aserción del observable por minuto comprometido y el aislamiento de autoridades dentro de la transacción. **Lo que su clase no cubre:** la sucesión declarada del cierre de la Fase 2 queda descartada por innecesaria, no concedida: si alguna vez se abre, sigue exigiendo el cierre reconstruible byte a byte. | — |
| `U-7` | `RESUELTA_EXPLICITAMENTE` | **cambia de clase hoy**. `may_be_shown` era falso para los tres programas porque ninguno estaba aprobado; el apartado 8 aprueba Medicina de Urgencia para lectura formativa, y añade la mitad que la fila nombraba aparte —a quién y en qué momento— como condición de diseño: en el momento educativo adecuado, sin contaminar el razonamiento inicial ni la reflexión previa a la comparación. **Lo que su clase no cubre:** sólo para Urgencia: Interna y Hospital Medicine siguen provisionales y la capa de lectura las sigue rechazando contra evidencia real. | `E-C1` |
| «Contradicción entre fuentes, señalada y no resuelta (2026-12-28)» | `RESUELTA_EXPLICITAMENTE` | **esta reconciliación la cierra, y es lo que más se mueve hoy.** La contradicción era que el punto 3 del mandato anterior pedía desarrollar las dos capacidades del encuadre y varias decisiones docentes vigentes cerraban exactamente esa puerta —«sin añadir ninguna casilla ni pregunta al encuentro»—. El apartado 8 de hoy **decide**: se autorizan campos nuevos de captura cuando aporten evidencia que no exista en otros campos y no conviertan el encuentro en un cuestionario paralelo. Es el criterio que faltaba, y no es una tercera versión: es la decisión que las dos fuentes pedían. **Lo que su clase no cubre:** el criterio decide **si** se puede añadir, no **qué** se añade: cada casilla sigue teniendo que demostrar que su evidencia no está en otro campo, y el texto en español aprobado sigue siendo docente. | — |

### Autorizada para implementación — `AUTORIZADA_PARA_IMPLEMENTACION` (21)

| Entrada | Clase | Por qué, y qué deja fuera | Depende de |
|---|---|---|---|
| `C-D16` | `AUTORIZADA_PARA_IMPLEMENTACION` | que hecho puede fijar una decision de retencion. Medido: el asintota fija solo el producto de la eficiencia por el complemento del reparto, asi que tres triples con el mismo 5,00 % difieren 338,6 mL en el minuto 15 sobre el mismo litro. **Lo que su clase no cubre:** la decision docente puede dar dos hechos -cuanto queda y en cuanto tiempo-, nunca tres numeros. No cambia ninguna cifra: cambia la forma de la pregunta. | — |
| `E-3` | `AUTORIZADA_PARA_IMPLEMENTACION` | qué hacer con el código muerto que el orden pone primero es mantenimiento. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). | — |
| `E-4` | `AUTORIZADA_PARA_IMPLEMENTACION` | cuándo deja de ser cierto `UNROUTED_DOMAIN_READERS_REMAIN` se contesta completando el enrutado, y construir, conectar y verificar experimentalmente el enrutado N1 ya está autorizado. Quedan 110 sitios. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). **Lo que su clase no cubre:** **activar** el enrutado sigue sujeto a las compuertas y no es esta fila. | `E-5` |
| `E-5` | `AUTORIZADA_PARA_IMPLEMENTACION` | `N3` —la persistencia— es una migración con versión, es decir arquitectura reversible, y por el filtro del apartado 9 ya está autorizada. `N4` —el sellado— no: exige una sucesión declarada y es garantía histórica, que sigue siendo del usuario. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). **Lo que su clase no cubre:** `N4` queda fuera de la autorización: una sucesión declarada del sellado es decisión suya. | — |
| `E-6` | `AUTORIZADA_PARA_IMPLEMENTACION` | si la columna honesta es «alcanza la vista» es decisión de método dentro de un enrutado ya autorizado: ordena dentro de un lote y no decide el lote. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). | — |
| `E-8` | `AUTORIZADA_PARA_IMPLEMENTACION` | escribir la procedencia dentro del evento almacenado es tocar la persistencia, que es `N3`: va con E-5 y bajo su misma autorización. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). | `E-5` |
| `GI-D5` | `AUTORIZADA_PARA_IMPLEMENTACION` | un sitio de escritura para los valores de laboratorio, paralelo al de `observable`, es **arquitectura reversible**: no toca ningún módulo sellado, no exige sucesión y resuelve los tres dominios de laboratorio a la vez. La propia fila dice que por el filtro del apartado 9 podría estar ya autorizada; lo está. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). **Lo que su clase no cubre:** fija el techo de integración de la familia: sin ella, cinco de los nueve dominios no tienen dónde aterrizar. | — |
| `M-7` | `AUTORIZADA_PARA_IMPLEMENTACION` | cuál compuerta es la de registro es metodología de **selección de familias experimentales**, que el filtro del apartado 9 del 2026-12-22 ya autoriza. No se vuelve a plantear como autorización. Sustituida por `seccion:familia_siguiente`. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). **Lo que su clase no cubre:** abrir la bradicardia arrastra el canal del potasio, que sí es clínico. | — |
| `N-1` | `AUTORIZADA_PARA_IMPLEMENTACION` | **cambia de clase hoy**. La fila recomendaba «dejarlo por ahora» porque abrir una casilla toca la pantalla del encuentro; el apartado 8 autoriza expresamente «campos nuevos de captura cuando aporten evidencia que no exista en otros campos y no conviertan el encuentro en un cuestionario paralelo». La casilla que pedía `TD-280` existe desde el 2026-12-22 (`retrospective_capture`), apagada por omisión: lo que faltaba era la autorización de ofrecerla. **Autorización ya concedida:** mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 8 (currículo y Management Trace). **Lo que su clase no cubre:** la autorización es de la captura, no de su lectura curricular en pantalla, que sigue condicionada al momento educativo de E-C1. | — |
| `N-3` | `AUTORIZADA_PARA_IMPLEMENTACION` | `TD-282` dice que con una casilla que mire hacia atrás esta deuda «se cierra sola». Autorizada N-1, esta queda como trabajo, no como decisión. | `N-1` |
| `Q-1` | `AUTORIZADA_PARA_IMPLEMENTACION` | **cambia de clase hoy**. El tramo abierto para la última decisión es capa de lectura, y el apartado 8 pide que el Management Trace haga visible la relación entre los siete eslabones: la evidencia más tardía del encuentro es hoy la que peor se lee. | `N-1` |
| `Q-5` | `AUTORIZADA_PARA_IMPLEMENTACION` | ampliar el marcador del clasificador y el léxico del movimiento es mantenimiento con su remedición al lado; con casilla propia el léxico dejó de sostener nada. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). **Lo que su clase no cubre:** ampliarlos reabre cifras ya publicadas de su propio ciclo: la remedición va con el cambio. | `N-1` |
| `S-2` | `AUTORIZADA_PARA_IMPLEMENTACION` | si la compuerta de secuencia única aplica a una familia que se abre sólo para desarrollo en sombra es metodología de selección experimental de familias, ya autorizada por el filtro. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). | `M-7` |
| `T-1` | `AUTORIZADA_PARA_IMPLEMENTACION` | la alternativa (a) —certificación exacta en el entorno de referencia y equivalencia numérica multiplataforma con límites por magnitud— es la que el mandato ordena, y (b) está excluida por él. No es una decisión pendiente: es trabajo con su requisito escrito. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). **Lo que su clase no cubre:** los límites deben declararse por campo y nunca como tolerancia global, y la magnitud de una diferencia numérica no declara equivalencia clínica. | — |
| `TR-3` | `AUTORIZADA_PARA_IMPLEMENTACION` | el apartado 2 autoriza «toda la implementación necesaria para la concesión de autoridad de perfusión en desarrollo» y dice expresamente que no hace falta una autorización técnica nueva para completar sus requisitos. **Autorización ya concedida:** mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 2 (resolución de TR-1 a TR-5). **Lo que su clase no cubre:** «La activación de la concesión real seguirá condicionada a sus cuatro requisitos técnicos y cuatro requisitos docentes»: implementar sí, activar no. | `TR-4`, `TR-5` |
| `U-12` | `AUTORIZADA_PARA_IMPLEMENTACION` | comprobar la página encendida en un navegador es mantenimiento; apagada, el texto visible es idéntico carácter por carácter al del árbol base. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). | — |
| `U-2` | `AUTORIZADA_PARA_IMPLEMENTACION` | **cambia de clase hoy**. El apartado 8 pide «preparar su firma y procedencia versionadas», que es la primera mitad de esta fila; persistirlas sigue yendo con R-1. **Autorización ya concedida:** mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 8 (currículo y Management Trace). **Lo que su clase no cubre:** la persistencia y la firma almacenada siguen diferidas con la política de retención. | `E-C1`, `R-1` |
| `U-6` | `AUTORIZADA_PARA_IMPLEMENTACION` | regenerar el documento con su propia función es decisión de mantenimiento, ya resuelta así y protegida por el bloque obligatorio del censo. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). | — |
| «Si las dos casillas de encuadre se ofrecen de verdad en el encuentro (2026-12-28)» | `AUTORIZADA_PARA_IMPLEMENTACION` | **cambia de clase hoy.** Lo que faltaba eran dos cosas: el texto en español aprobado y «la decisión de que dos casillas más en el encuentro no son un cuestionario paralelo». El apartado 8 da la segunda, con su criterio; el mecanismo ya está construido, medido y apagado. **Autorización ya concedida:** mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 8 (currículo y Management Trace). **Lo que su clase no cubre:** el texto en español aprobado por docentes sigue siendo decisión docente, y sin él la compuerta no debería abrirse fuera de desarrollo. | — |
| «Qué familia se abre a continuación, y con qué criterio (2026-12-28)» | `AUTORIZADA_PARA_IMPLEMENTACION` | ordenar la cola, registrar adaptadores escritos y elegir familias experimentales está autorizado por el filtro; lo que no lo está es el canal del potasio, que viaja en su propia entrada. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). | `conduccion_potasio`, `orden_cola_familias`, `M-7` |
| «El criterio de orden de la cola de familias» | `AUTORIZADA_PARA_IMPLEMENTACION` | si la cola debe seguir ordenándose por vías comunes ya migradas es método de selección experimental, autorizado por el filtro: la medición muestra que premia a quien ya migró. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). | `M-7` |

### Autorizada para integración experimental — `AUTORIZADA_PARA_INTEGRACION_EXPERIMENTAL` (6)

| Entrada | Clase | Por qué, y qué deja fuera | Depende de |
|---|---|---|---|
| `F-2b` | `AUTORIZADA_PARA_INTEGRACION_EXPERIMENTAL` | encender el par de desarrollo del canal del tono es selección experimental con magnitud provisional, que el filtro del apartado 9 del 2026-12-22 ya autoriza: no cambia ningún perfil y nada lo lee. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). **Lo que su clase no cubre:** hay que leer el costo entero y tomarla junto con C-D1, porque el par mueve la FC en la dirección contraria (baja 1,22 lpm). | `C-D1` |
| `GI-D3` | `AUTORIZADA_PARA_INTEGRACION_EXPERIMENTAL` | **cambia de clase hoy**. El apartado 3 ordena «desarrollar la respiración desde la fisiología ácido-base y ventilatoria», que es la alternativa (a) de esta fila y descarta la (c), que era la de hoy sin decirlo. Desarrollar es desarrollar: las ganancias quedan candidatas, no aprobadas. **Autorización ya concedida:** mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 3 (resolución de D0 a D8). **Lo que su clase no cubre:** declarar las ganancias sigue siendo declarar magnitudes: exige la posición dentro de la región candidata y una revisión docente de trayectorias con el gas moviéndose, hoy cero. | `C-D2`, `GI-D5` |
| `P-2` | `AUTORIZADA_PARA_INTEGRACION_EXPERIMENTAL` | el apartado 8 autoriza «la generación de casos sintéticos, su ejecución experimental y su revisión docente», que es la alternativa (a) de esta fila. **Autorización ya concedida:** mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 8 (currículo y Management Trace). **Lo que su clase no cubre:** «su incorporación al banco para residentes requiere un procedimiento separado»: la alternativa (b) sigue sin conceder, y ningún estado habilita el uso con residentes. | — |
| `U-5` | `AUTORIZADA_PARA_INTEGRACION_EXPERIMENTAL` | el apartado 8 autoriza la revisión docente de los casos sintéticos, que es lo que esta fila necesitaba; la primera revisión fuera del simulador sigue siendo la recomendada y no toca `clinical_cases.py`. **Autorización ya concedida:** mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 8 (currículo y Management Trace). **Lo que su clase no cubre:** entrar al banco para residentes requiere el procedimiento separado de P-2. | `P-2` |
| «La conducción y el potasio como mecanismos comunes candidatos» | `AUTORIZADA_PARA_INTEGRACION_EXPERIMENTAL` | **cambia de clase.** La conducción entró al núcleo como mecanismo común candidato en la Enmienda 6 del 2026-12-28 —bloqueo AV estructural, `CANDIDATE`, sin ninguna magnitud nueva—, que es exactamente lo que esta entrada proponía. El **potasio como canal** sigue sin escritor. **Lo que su clase no cubre:** el potasio sigue transportándose a tres sitios sin que ningún mecanismo lo lea, y `conduction_block_rule` está `UNSET`: que un adaptador la declare es decisión docente pendiente. | — |
| «Si el lector del déficit de volumen declarado se enciende (2026-12-28, `TD-558`)» | `AUTORIZADA_PARA_INTEGRACION_EXPERIMENTAL` | encender el lector del déficit de volumen declarado con `ML_EQ_PER_ML_LOST` provisional es selección experimental con sensibilidad ya medida y sin cambio de signo; el filtro la autoriza. Lo que la fila arrastraba —si la hemorragia digestiva recibe su propia severidad de llegada— lo resolvió D0. **Autorización ya concedida:** apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro). **Lo que su clase no cubre:** el valor de `ML_EQ_PER_ML_LOST` sigue provisional y no elegido: experimental no es aprobación clínica. | `C-D0` |

### Superada por evidencia posterior — `SUPERADA_POR_EVIDENCIA_POSTERIOR` (6)

| Entrada | Clase | Por qué, y qué deja fuera | Depende de |
|---|---|---|---|
| `F-1` | `SUPERADA_POR_EVIDENCIA_POSTERIOR` | el ciclo `phase-5-mech` la partió en tres y midió cada parte: la fila original ya no es la pregunta. Sustituida por `F-1a`, `F-1b`, `F-1c`. | — |
| `F-2` | `SUPERADA_POR_EVIDENCIA_POSTERIOR` | la fila se reformuló (`TD-384`) y la medición mostró que la palanca no es la reserva sino la entrega de llegada, que es D0: resuelto D0 por el apartado 3, esta fila se vuelve a medir, no se vuelve a preguntar. Sustituida por `F-2b`. | `C-D0` |
| `F-3` | `SUPERADA_POR_EVIDENCIA_POSTERIOR` | la familia distributiva se eligió midiendo: anafilaxia quedó elegida como la distributiva y su adaptador registrado (`TD-549`). La pregunta «abrir o no» ya no está abierta. Sustituida por `seccion:magnitudes_tres_familias`. | — |
| `S-4` | `SUPERADA_POR_EVIDENCIA_POSTERIOR` | el ciclo de la séptima familia midió los dos acoplamientos que esta fila anticipaba y les puso paciente y cifra: la fila queda sustituida por las tres que salieron de ahí. Sustituida por `C-D9`, `C-D10`, `C-D11`. | — |
| `TR-1` | `SUPERADA_POR_EVIDENCIA_POSTERIOR` | el ciclo del 2026-12-29 midió que su premisa era parcialmente falsa —reciben 4 de 6, no los seis— y la repartió: queda reconciliada dentro de TR-5. Sustituida por `TR-5`. | — |
| `TR-2` | `SUPERADA_POR_EVIDENCIA_POSTERIOR` | el aislamiento está construido y medido como `GATE_NEUTRALITY_RESTORATION`; la pregunta que quedaba es clínica y se trasladó a TR-4. Sustituida por `TR-4`. | — |

### Pendiente de validación clínica — `PENDIENTE_DE_VALIDACION_CLINICA` (32)

| Entrada | Clase | Por qué, y qué deja fuera | Depende de |
|---|---|---|---|
| `C-D10` | `PENDIENTE_DE_VALIDACION_CLINICA` | que el volumen administrado sume agua pulmonar cuando la enfermedad ya la escribe es decisión clínica **y** de arquitectura del núcleo: exigiría una enmienda. | `C-D9` |
| `C-D11` | `PENDIENTE_DE_VALIDACION_CLINICA` | las dos magnitudes de la regla del colapso son dos umbrales fisiológicos; hoy 0 de 10 casos anclables la declaran y el perfil por omisión la tiene apagada. Sustituida por `seccion:regla_colapso`. | — |
| `C-D15` | `PENDIENTE_DE_VALIDACION_CLINICA` | cual de los dos nucleos de retencion es el de esta familia. Medido: el punto anterior del par retiene 5,000 % asintotico y el de la instantanea que la autoridad viva de presion de GI ejecuta retiene 3,516 %, de modo que lo publicado en la etapa anterior mide el nucleo que la autoridad NO corre. **Lo que su clase no cubre:** la consecuencia clinica es PAM 33 frente a PAM 72 a las dos horas tras la misma orden. Alinear el estudio con el nucleo ratificado parece inocuo y moveria el 5,00 % publicado de los informes de la etapa anterior sin revision humana. | `C-D16` |
| `C-D17` | `PENDIENTE_DE_VALIDACION_CLINICA` | si la fraccion residual tras la hemostasia debe permitir una estabilizacion verdadera. Medido: con la fraccion actual la perdida nunca se detiene y la estabilizacion salio 0 veces en 288 corridas, mientras las otras cuatro clases si emergieron. **Lo que su clase no cubre:** lo que el mecanismo produce hoy es el contraste entre una pantalla quieta una hora y un libro que sigue drenando: 9 de 50 y 15 de 64 cursos que terminan peor que su llegada. | `C-D7` |
| `C-D19` | `PENDIENTE_DE_VALIDACION_CLINICA` | el punto de la conduccion por potasio, dicho en dos potasios y no en milivoltios por milimol. Medido: las dos lecturas del nucleo no son dos mecanismos irreconciliables sino la MISMA forma de dos parametros -rejilla de 76 puntos, error por debajo de 4e-16-, donde cada una explora el eje que la otra deja quieto. **Lo que su clase no cubre:** dicho como frase clinica, la discrepancia es 'la conduccion se detiene a 8,0 mmol/L' frente a 'a 15,5'. Los tres testigos de una capa caen dentro de la region y los tres de la otra fuera, por el alcance y no por el inicio. Ningun punto elegido. | `C-D20` |
| `C-D20` | `PENDIENTE_DE_VALIDACION_CLINICA` | la localizacion del bloqueo esta declarada donde no hay bloqueo: infranodal en los cuatro pacientes, tres de ellos con bloqueo en falso, y de ese campo depende si la atropina contribuye. **Lo que su clase no cubre:** hoy la atropina no contribuye nada en las dos intoxicaciones. La contradiccion es entre el banco y la capa, no dentro de una de las dos. | — |
| `C-D21` | `PENDIENTE_DE_VALIDACION_CLINICA` | dos causas farmacologicas escriben el mismo campo y las distingue un testigo, no un mecanismo; el glucagon no tiene canal; y el calcio es accion definitiva de tres causas con tres mecanismos, de los que la capa de membrana modela uno. **Lo que su clase no cubre:** darle canal propio al glucagon es una Enmienda del nucleo: queda dicho y NO abierto. | `C-D19` |
| `C-D23` | `PENDIENTE_DE_VALIDACION_CLINICA` | el limite inferior de autorregulacion. Es el eslabon que la precedencia del mandato no nombra y que va DELANTE de los dos que si nombra: las tres reglas de reserva vasodilatadora son indistinguibles en 15 de 15 casos a los 60 minutos, y cuantos pacientes las distinguen lo decide este limite, que el candidato declara debilmente identificado. **Lo que su clase no cubre:** sin desaturar a nadie las tres coinciden en 44 de 45 lecturas; en la unica que las separa dos de las tres ponen a un paciente hipoxemico e hipotenso por encima de su propio basal. La cadena tiene tres eslabones, no dos, y ninguno esta elegido. | — |
| `C-D9` | `PENDIENTE_DE_VALIDACION_CLINICA` | bajar la rodilla de la congestión por precarga es elegir una magnitud fisiológica, y la fila pide pedirla **antes** de cualquier promoción, nunca junto con ella. | — |
| `C-L1` | `PENDIENTE_DE_VALIDACION_CLINICA` | las tres limitaciones siguen declaradas y ninguna autoridad depende de ellas. `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue **abierta** en `CLAUDE.md` al 2026-12-29, y las otras dos, monitoreadas y sin recalibración. | `C-D4`, `TR-4` |
| `F-1b` | `PENDIENTE_DE_VALIDACION_CLINICA` | la magnitud del tramo saturado exige decidir contra qué PO2 de extremo capilar se mide una extracción máxima. Alcanza sólo a los 122 minutos del ACS de tronco y la embolia de 61 años. | `F-1c` |
| `F-1c` | `PENDIENTE_DE_VALIDACION_CLINICA` | fija el **orden** de dos decisiones clínicas y no su contenido: primero la reserva vasodilatadora, porque elegir la composición antes sería elegirla sobre una extremidad que la otra regla apaga. | — |
| `F-4` | `PENDIENTE_DE_VALIDACION_CLINICA` | mapear las tres señales agudas sin ancla es, una por una, calibración clínica: no hay ancla publicada por señal. | — |
| `F-5` | `PENDIENTE_DE_VALIDACION_CLINICA` | si el costo de distribución regional es un costo que el simulador afirme depende de leer un paciente con y sin vasopresor y de decidir si la perfusión regional merece ser una cantidad aparte en régimen estacionario. | — |
| `GI-D1` | `PENDIENTE_DE_VALIDACION_CLINICA` | la caída de la hemoglobina en dos horas exige un ancla clínica de g/dL por hora de hemorragia no controlada, **que el repositorio no tiene**. La fila además dice que preguntarla por separado está mal planteado: va con GI-D2. | `GI-D2`, `GI-D5` |
| `GI-D2` | `PENDIENTE_DE_VALIDACION_CLINICA` | la ganancia por unidad de glóbulos la fija el mismo ancla: una decisión sobre una fija la otra, y las dos van al grupo A del paquete docente en la misma sesión. | `GI-D1`, `GI-D5` |
| `GI-D4` | `PENDIENTE_DE_VALIDACION_CLINICA` | si el lactato del núcleo es demasiado lento o el de la sala demasiado rápido exige un ancla de mmol/L por hora de hipoperfusión, que el repositorio tampoco tiene. **Lo que su clase no cubre:** la fila lo cruza con el aclaramiento medido el 2026-12-28, que es otra línea de trabajo. | `GI-D5` |
| `M-3` | `PENDIENTE_DE_VALIDACION_CLINICA` | qué motor acierta en el relleno bajo transfusión es juicio clínico; con vasopresor solo la medición ya está cerrada y no depende de esto. | `C-D5` |
| `M-5` | `PENDIENTE_DE_VALIDACION_CLINICA` | el control más allá del minuto 20 del opioide es una decisión de modelado; la limitación ya está declarada dentro del registro y las 18 trayectorias se revisan igual. | `M-4` |
| `M-6` | `PENDIENTE_DE_VALIDACION_CLINICA` | los blancos del núcleo para ventilación no invasiva y descongestión son fisiología nueva: encender el reclutamiento y elegir una tasa son dos magnitudes. | — |
| `S-1` | `PENDIENTE_DE_VALIDACION_CLINICA` | la reserva de extracción decide si una fiebre cuesta algo y es una decisión **del núcleo**, no de la familia: afecta a más de una a la vez. | `C-D0`, `F-2` |
| `S-3` | `PENDIENTE_DE_VALIDACION_CLINICA` | el escritor de la evolución del distrés respiratorio exige una magnitud que nadie ha escrito, con su región y su revisión. | — |
| `U-4` | `PENDIENTE_DE_VALIDACION_CLINICA` | escribir frases clínicas nuevas para una familia es juicio clínico sobre lo escrito. | — |
| `U-9` | `PENDIENTE_DE_VALIDACION_CLINICA` | qué cuenta como «nombrar» un antecedente es juicio clínico; los dos candidatos nuevos los declaran vacíos y lo dicen en lo que requiere revisión. | — |
| «El aclaramiento del lactato no es observable dentro del encuentro (2026-12-28)» | `PENDIENTE_DE_VALIDACION_CLINICA` | las tres preguntas son clínicas y de modelado, y ninguna se puede resolver midiendo. La línea 1 del mandato nombra producción y aclaramiento del lactato: desarrollar está autorizado, decidir la constante no. | `GI-D4`, `lactato_reversible` |
| «Qué canales de consciencia reciben escritor propio» | `PENDIENTE_DE_VALIDACION_CLINICA` | cuántos canales hay es la pregunta, y de eso depende si una intervención puede revertir lo que causó. La Enmienda 7 midió que hoy el sustrato no tiene canal y la depresión farmacológica comparte `N`, estático; elegir los canales sigue siendo clínico. | `C-D4`, `F-4` |
| «Paquete de revisión clínica · Qué significa aquí que un cerebro esté mal perfundido (2026-12-28)» | `PENDIENTE_DE_VALIDACION_CLINICA` | las cuatro preguntas exigen elegir una magnitud fisiológica o escribir dentro del núcleo certificado. La Enmienda 7 del 2026-12-29 declaró la procedencia del piso de llegada y las cinco causas, y midió que hoy llegan a tres destinos; eso **acota** las cuatro, no las contesta. | `C-D4`, `canales_consciencia` |
| «El desenlace del control de la fuente del cólico renal infectado (2026-12-28, `TD-558`)» | `PENDIENTE_DE_VALIDACION_CLINICA` | qué pasa cuando se descomprime la vía urinaria es una decisión clínica; construirlo sin ella sería inventarla. El retraso de 60 minutos del antibiótico frente a un encuentro de 60 minutos es la misma forma que `TD-352`. | `M-6` |
| «Qué parte del lactato de llegada es reversible» | `PENDIENTE_DE_VALIDACION_CLINICA` | la región en la que las dos conductas son correctas a la vez está medida —`[0,4 ; 1,6]`, idéntica en los dos casos— y no hay ningún punto elegido: `LOW`, `CENTER_REFERENCE` y `HIGH` son testigos de prueba. | `C-D0` |
| «Si las magnitudes de anafilaxia, hipoglucemia y neumonía se mueven al núcleo común» | `PENDIENTE_DE_VALIDACION_CLINICA` | mover un parámetro al núcleo lo mete bajo el digesto certificado y exige una enmienda; dejarlo fuera las mantiene registradas y fuera de toda certificación. No es un bloqueo: es un techo. | `F-3` |
| «La regla del colapso: si el mínimo sigue, y qué pasa con la entrega aislada» | `PENDIENTE_DE_VALIDACION_CLINICA` | si la conjunción del colapso sigue siendo el mínimo, y qué pasa con la entrega aislada, son decisiones clínicas con sus cuatro alternativas medidas y ninguna elegida. La transición extrema del minuto 349 es parte de la misma decisión. | `C-D11` |
| «El residual torácico de 0,55 y el hemotórax que arresta igual (2026-12-28, `TD-558`)» | `PENDIENTE_DE_VALIDACION_CLINICA` | si es clínicamente correcto que un hemotórax masivo arreste con cualquier manejo dentro de la hora modelada es juicio clínico sobre el residual de 0,55 que el motor heredado declara. | — |

### Pendiente de validación educativa — `PENDIENTE_DE_VALIDACION_EDUCATIVA` (17)

| Entrada | Clase | Por qué, y qué deja fuera | Depende de |
|---|---|---|---|
| `C-D18` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | conceder o no las dos entradas de diferencia deliberada. A cada una le falta exactamente un motivo, y es el que ninguna medicion fabrica: la revision docente de una trayectoria que cargue esa diferencia. **Lo que su clase no cubre:** la divergencia de la saturacion es exactamente 0,0 en las diez trayectorias y la garantia historica la bloquea igual, porque nunca lee el tamano de la diferencia: concederla no desbloquearia ninguna divergencia existente. | `C-D14` |
| `E-7` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | si la marca de procedencia debe verse, y con qué texto, es revisión docente del texto: es lo primero que distinguiría, en la sala, quién escribió una cifra. El interruptor está apagado por omisión. | — |
| `E-C2` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | la vinculación comportamiento ↔ campo sigue abierta por su primera sub-decisión. `TD-251` quedó reconciliada (FD-CURR4-05) y `TD-252` cerrada (FD-CURR4-02); lo que queda es `TD-250`, la regla de combinación, medida y no adoptada. El apartado 8 **la acota sin elegirla**: «la evidencia de ejecución no demuestra por sí sola razonamiento o comprensión» descarta una de las dos respuestas, pero no fija la regla. **Lo que su clase no cubre:** los cuatro huecos restantes quedan declarados como huecos, que es lo correcto mientras no se decidan. | `E-C1` |
| `E-C3` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | el apartado 8 confirma la conducta vigente —«no trates un documento no verificado como fuente oficial aprobada»— y conserva a Interna y Hospital Medicine como marcos diferenciados y provisionales. La verificación en sí sigue sin hacerse y ninguno de sus seis pasos lo puede dar una máquina. **Lo que su clase no cubre:** la preparación está hecha y autorizada (`curricular_source_verification.attest` construye la declaración y no la registra); falta quién abre el documento. | `U-3` |
| `M-1` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | el verificador real deja exactamente un problema y es el campo `reviewed`, que es la firma docente. No falta medición: falta firma. | — |
| `M-2` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | el alcance de esa oportunidad —la consciencia de la sala acompaña a la presión desde el minuto 75 y sólo en el varón de 57— va en la misma firma. | `M-1` |
| `M-4` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | las 18 trayectorias del opioide están selladas, indexadas y verificadas, y **ninguna persona docente las ha revisado**. La revisión por lotes es la que el mandato pide. | — |
| `Q-2` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | si una decisión intermedia sin contestar vuelve a ofrecerse es una decisión de significado: volver a ofrecerla cambia «lo que vio justo después» por «lo que recuerda haber visto», y entonces deja de ser evidencia de reevaluación. | — |
| `U-1` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | si el alcance de uso de hoy **es** la etapa 4 es exactamente la pregunta que la aprobación de E-C1 pone sobre la mesa: la etapa 4 es `S4_FORMATIVE_USE` y su correspondencia con `APPROVED_FOR_FORMATIVE_READING` ya está declarada, pero la escalera no admite saltos y S1 a S3 siguen `NOT_GRANTED`. **Lo que su clase no cubre:** **contradicción nueva, medida**: el registro honraría la aprobación de hoy y la escalera la rechazaría por salto. No se elige aquí. | `E-C1` |
| `U-10` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | hacer alcanzable una de las tres competencias sin contexto son dos decisiones docentes, y la segunda toca el motor heredado que `curriculum.py` conserva «para la migración». | — |
| `U-3` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | `V1` —qué documento es **el** documento— es decisión docente, y `V2` a `V5` exigen que una persona abra el PDF. Cero campos suministrables por máquina. | `E-C3` |
| `U-8` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | el nivel que describe el documento sólo está en 3 de 11 competencias, y antes de mapear las ocho hay que decidir si ese eje sirve para algo que el año de formación no sirva ya. Es trabajo de mapeo con el PDF delante. | — |
| `X-1` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | alinear el criterio de desempate de la página con el de la tienda cambia lo que ve el residente en un estado que no debería existir: es decisión docente. | — |
| `X-2` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | que el registro aparezca tras la reflexión y no tras el encuentro es una decisión docente sobre qué significa «encuentro cerrado». Se cruza con la condición de momento de hoy, que ordena la lectura curricular **después** de la reflexión: ordenar la lectura no decide cuándo existe el registro. | `E-C1` |
| «La contradicción entre los dos clasificadores de hueco (`TD-531`, viva en código el 2026-12-28)» | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | cuál de las dos clasificaciones de los dos comportamientos de `R1-06` es la correcta sigue siendo decisión docente: las dos conviven en el árbol y `test_a4` fija las dos, de modo que la contradicción queda señalada y no resuelta por decreto. | `encuadre_r1_06` |
| «Paquete de revisión docente · `R1-06` y las dos mitades de conducta del encuadre (2026-12-28)» | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | si la reevaluación que el residente ya nombra sirve de evidencia para distinguir «el paciente respondió» de «el problema se resolvió» es decisión docente, y las dos fuentes del repositorio siguen contradiciéndose. Lo que el apartado 8 **sí** desbloquea es la mitad de conducta: una casilla donde el residente diga qué hizo con el traspaso ya es un campo de captura autorizado. **Lo que su clase no cubre:** el censo curricular de Urgencia sigue con dos cifras —29/4 sin las dos entradas de léxico, 31/2 con ellas— y seis pruebas rojas señaladas. | `dos_clasificadores_hueco`, `casillas_encuadre` |
| «Si un comportamiento puede quedar observado sólo por las órdenes (`TD-250`, medido de nuevo el 2026-12-28)» | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | si un comportamiento puede quedar `OBSERVED` sólo por `priority` y `action.orders` es metodología de observación. El apartado 8 **la acota y no la elige**: «la evidencia de ejecución no demuestra por sí sola razonamiento o comprensión» descarta contar eso como razonamiento, pero no dice si la regla es conjuntiva o si el producto debe decir que `OBSERVED` por órdenes significa «hizo algo compatible». **Lo que su clase no cubre:** adoptar la regla conjuntiva baja el conteo de `OBSERVED` en todo el repositorio y repunta varias guardas de cifras. | `E-C2` |

### Diferida por decisión institucional — `DIFERIDA_POR_DECISION_INSTITUCIONAL` (7)

| Entrada | Clase | Por qué, y qué deja fuera | Depende de |
|---|---|---|---|
| `N-4` | `DIFERIDA_POR_DECISION_INSTITUCIONAL` | ampliar el material exige encuentros reales, y el piloto sigue pospuesto. La cota —un solo par escrito por una persona— queda dicha. | `P-1` |
| `P-1` | `DIFERIDA_POR_DECISION_INSTITUCIONAL` | el piloto con residentes sigue **pospuesto, no cancelado**, con sus dos candidatos preservados por SHA. Ninguna de las clases del apartado 9 la mueve. **Lo que su clase no cubre:** `TD-168` sigue abierta: `pilot-residents-v1` no es utilizable con residentes hasta resolverla. Es la única fila cuyo bloqueo es total sobre sí misma y nulo sobre lo demás. | — |
| `Q-4` | `DIFERIDA_POR_DECISION_INSTITUCIONAL` | si la lectura de los ocho pasos es una capa del almacén o una vista va con R-1, pendiente por indicación expresa. | `R-1` |
| `R-1` | `DIFERIDA_POR_DECISION_INSTITUCIONAL` | el apartado 9 mantiene pospuesta la política institucional definitiva de retención y ordena usar datos sintéticos para desarrollo. La fila ya decía «pendiente por indicación expresa tuya»; hoy se reconfirma. **Lo que su clase no cubre:** no detiene nada: la persistencia funciona, es idempotente, una versión nueva no sobrescribe y los registros son legibles. | — |
| `R-2` | `DIFERIDA_POR_DECISION_INSTITUCIONAL` | el apartado 9 prohíbe expresamente «rellenos retroactivos masivos» y ampliar accesos a encuentros ajenos sin la política correspondiente. El relleno bajo demanda —la alternativa (a), ya implementada— no es un relleno masivo y sigue en pie; el relleno en lote queda diferido con R-1. **Lo que su clase no cubre:** la fila se conserva entera: diferir el lote no retira el mecanismo bajo demanda. | `R-1` |
| `U-11` | `DIFERIDA_POR_DECISION_INSTITUCIONAL` | que la revisión docente de un candidato deje rastro va con U-2 y R-1, pendientes por indicación expresa. | `R-1`, `U-2` |
| `X-3` | `DIFERIDA_POR_DECISION_INSTITUCIONAL` | que una representación no guardada no se anuncie va con R-1: volver bloqueante la escritura cambia el cierre del encuentro y distinguirlo en pantalla cambia la pantalla. Medido con la escritura anulada, la pantalla del residente pasa igual. | `R-1` |

## Dependencias entre decisiones

Una dependencia es «esta entrada no se puede resolver con sentido antes que aquélla», y cada una sale del
campo **Requisito** de su propia fila. Las más dependidas, con cuántas entradas las esperan:

| Entrada | Cuántas la esperan |
|---|---|
| `C-D0` | 9 |
| `E-C1` | 6 |
| `N-1` | 5 |
| `R-1` | 5 |
| `C-D4` | 4 |
| `GI-D5` | 4 |
| `TR-4` | 4 |
| `M-7` | 3 |
| `C-D13` | 2 |
| `E-5` | 2 |
| `C-D1` | 1 |
| `C-D11` | 1 |

Entradas que no dependen de ninguna otra: **49**. Son las que se pueden tomar
en cualquier orden.

**Las parejas que se deciden juntas.** Una dependencia en los dos sentidos no es un ciclo del grafo: es que
el propio registro dice que las dos se deciden a la vez. Son éstas, y no hay ninguna otra:

| Pareja | Por qué van juntas |
|---|---|
| `C-D2` + `GI-D3` | la frecuencia respiratoria y las ganancias ácido-base son los dos lados de lo mismo: el apartado 3 ordena desarrollar la respiración DESDE la fisiología ácido-base, de modo que la fracción de la taquipnea y el movimiento del gas se deciden a la vez. |
| `C-D4` + `C-L1` | `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` es una de las tres limitaciones de `C-L1` y a la vez el requisito de la segunda mitad de `C-D4`: la fila lo dice, «es la misma pregunta». |
| `E-C3` + `U-3` | son la misma verificación de fuentes vista desde el paquete docente y desde el ciclo curricular: `V1` es la decisión y `V2`-`V5` el trabajo con el PDF delante. |
| `GI-D1` + `GI-D2` | la hemoglobina de llegada y la ganancia por unidad salen de la misma constante de relleno de plasma: «una decisión sobre una fija la otra», y las dos van al grupo A del paquete docente en la misma sesión. |
| `dos_clasificadores_hueco` + `encuadre_r1_06` | es la misma pregunta de `TD-531` escrita dos veces en el registro: qué clasificación de los dos comportamientos de `R1-06` es la correcta. |

## Autorizaciones ya concedidas, que no se vuelven a pedir

El mandato dice: «evita pedir nuevamente autorizaciones ya otorgadas». Estas entradas la tienen, con la
fuente que la concede:

| Entrada | Dónde está su autorización |
|---|---|
| `E-3` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| `E-4` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| `E-5` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| `E-6` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| `E-8` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| `F-2b` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| `GI-D3` | mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 3 (resolución de D0 a D8) |
| `GI-D5` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| `M-7` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| `N-1` | mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 8 (currículo y Management Trace) |
| `P-2` | mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 8 (currículo y Management Trace) |
| `Q-5` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| `S-2` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| `T-1` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| `TR-3` | mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 2 (resolución de TR-1 a TR-5) |
| `U-12` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| `U-2` | mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 8 (currículo y Management Trace) |
| `U-5` | mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 8 (currículo y Management Trace) |
| `U-6` | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| «Si las dos casillas de encuadre se ofrecen de verdad en el encuentro (2026-12-28)» | mandato del 2026-12-29 (cierre de decisiones e integración efectiva del motor fisiológico), apartado 8 (currículo y Management Trace) |
| «Si el lector del déficit de volumen declarado se enciende (2026-12-28, `TD-558`)» | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| «Qué familia se abre a continuación, y con qué criterio (2026-12-28)» | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |
| «El criterio de orden de la cola de familias» | apartado 9 del mandato del 2026-12-22, tabla «Ya autorizado, sin consultarte» (§5 del registro) |

## La contradicción que no se resuelve

`CLAUDE.md` manda señalar una contradicción entre fuentes y pedir decisión, sin elegir en silencio ni crear
una tercera versión. Ésta es la única entrada de esta reconciliación **sin una sola clase**: tiene dos
candidatas y ninguna escogida.

### TD-660 / TD-680

**Qué es.** La misma medición, leída de dos maneras. Ocho módulos publicados piden `ADAPTERS[...].profile("committed")`; el punto se llama `committed_default`, y antes del fallo cerrado cualquier cadena desconocida devolvía en silencio el rincón superior. Medido en `gi_bleed`, `"committed"` da el digesto de `upper` y `committed_default` el de `midpoint`: **difieren**.

| Deuda | Cómo lo lee | Qué recomienda | Clase a la que llevaría |
|---|---|---|---|
| `TD-660` | un literal equivocado: `profile("committed")` por `COMMITTED == "committed_default"` | sustituirlo por la constante; «no es una decisión, es un literal equivocado» | `AUTORIZADA_PARA_IMPLEMENTACION` |
| `TD-680` | una cifra publicada: esos arneses midieron el rincón superior y se revisaron así | dejar `profile("upper")` explícito, que no mueve ninguna cifra, y decidirlo | `PENDIENTE_DE_VALIDACION_EDUCATIVA` |

**Por qué no se elige.** Las dos son defendibles y llevan a resultados distintos. Si el literal era un error de tecleo, la corrección es la constante y las cifras publicadas estaban mal desde el principio; si esos arneses midieron, se revisaron y se publicaron con el rincón superior, sustituirlo cambia conclusiones ya asentadas sin que nadie lo haya decidido. `CLAUDE.md` prohíbe elegir en silencio y prohíbe inventar una tercera versión.

**El estado que la deja decidible.** `profile("upper")` explícito, probado que no mueve ninguna cifra. No es una resolución: es el estado que la deja decidible.

**Qué la resuelve.** Una decisión docente sobre si esos arneses debían medir el punto comprometido. Con la respuesta, una de las dos deudas se cierra y la otra se ejecuta. Ninguna magnitud nueva está en juego.

**Fuente.** docs/REGISTRO_DEUDA_TECNICA.md, entradas `TD-660` y `TD-680 · continuación`

## Lo que no cambia

- `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
- El piloto con residentes sigue **pospuesto, no cancelado**.
- La política institucional de retención sigue **pospuesta**, y con ella todo relleno retroactivo masivo y
  toda ampliación de accesos a encuentros ajenos.
- Ninguna magnitud provisional queda aprobada como calibración clínica: una decisión experimental **no equivale a una aprobación clínica**.
- Una decisión diferida **no se elimina del registro** ni detiene ninguna línea independiente.

