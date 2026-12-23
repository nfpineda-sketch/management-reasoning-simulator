# Informe consolidado de la jornada del 2026-12-22

Responde al apartado 10 del mandato de continuidad: **qué está implementado, qué está verificado
experimentalmente, qué está certificado técnicamente, qué está integrado en la aplicación, qué está validado
clínicamente, qué está validado educativamente, qué procesos están realmente activos y qué decisiones requieren
intervención humana.** Las ocho categorías son excluyentes y se usan tal como las definió el mandato: una fila está
en la categoría más alta que su evidencia sostiene, **no** en la que describiría su intención.

No repite ningún análisis: cada fila remite al expediente donde está la medición. El estado operativo al minuto vive
en `docs/JORNADA_2026-12-22_ESTADO.md`; las decisiones abiertas, en
`docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`.

---

## 1. Implementado y verificado experimentalmente

Nueve líneas corrieron en paralelo, cada una en su rama y su worktree, con commits incrementales y ramas publicadas.
Seis han informado e **integrado** en `phase-5-integration`; dos siguen corriendo.

| Línea | Rama | Qué quedó implementado | Pruebas propias | Pruebas sobre el árbol fusionado |
|---|---|---|---|---|
| Informe y datos privados | `phase-5-report` | las cinco regresiones del informe corren **sin** `local-data/`, con fixture sintética; mordida medida con 5 mutaciones | 20 | — |
| Mecanismos comunes | `phase-5-mech` | **F-1 y F-2 como un problema conjunto**: siete cantidades separadas (demanda, entrega, extracción usada, reserva disponible, agotamiento, déficit efectivo, carga reversible); 11 invariantes, **0 violaciones** | 66 | 167 |
| Familias clínicas | `phase-5-families` | opioide (control prolongado y resedación), hipoglucemia por el núcleo real, edema (intersección ya no vacía), y **anafilaxia** elegida midiendo como la distributiva | 131 | 286 |
| Hemorragia digestiva | `phase-5-gi` | C-D3 **efectivamente resuelta**; C-D0, C-D1, C-D2, C-D4, C-D5 y C-D6 resueltas **experimentalmente**; control de la fuente con cinco desenlaces desde un calendario por minuto | 308 | 166 |
| Currículo y casos | `phase-5-curriculum` | `curricular_chain/`: cadena completa documento → competencia → comportamiento → oportunidad → evidencia → retroalimentación, con interfaz **exclusivamente docente** | 207 | 112 (cinco archivos: la cadena, su análisis, el costo de integración y las dos guardas del registro) |
| Razonamiento de manejo | `phase-5-reasoning` | los ocho pasos leídos seguidos y **una** pregunta de comparación retrospectiva que **sustituye** una lectura ajena, no la suma | 57 | **230** |
| Enrutado y procedencia | `phase-5-routing` | el **segundo lote** del enrutado N1, elegido por el **cruce** de coste, relevancia clínica, dependencias, **frecuencia de ejecución real** e impacto; y el adaptador que comunica el valor **y su motor** sin presentarlos como equivalentes | 75 (25 + 22 + 28) | 201 |
| Encuentros de principio a fin | `phase-5-e2e` | el recorrido completo por las **pantallas reales** con `AppTest`, sobre SQLite y PostgreSQL: entrada, apertura, **reanudación**, tres decisiones con su razonamiento, cierre con la revisión completa y el Management Trace leído en las dos pantallas. **Ni una línea de código de producción**: el único archivo nuevo lleva prefijo `test_` | 9 (+ 8 sobre PostgreSQL) | **10 + 8 omitidas** |

| Sexta familia clínica | `phase-5-family6` | la sexta **elegida midiendo**: la infección con compromiso respiratorio, con **tres** acoplamientos comunes estrenados frente a uno de las otras candidatas | 57 | **70** (con el encuentro por familia) |

**Regresiones sobre el árbol fusionado: 56/56 activas aprobadas, 10 retiradas conservadas sin correr.**

| Séptima familia clínica | `phase-5-seventh` | **no la hay**, medido con el mismo censo de la sexta; y los dos acoplamientos que quedan, cuantificados uno por uno | 14 | 14 |

### Lo que cada línea midió antes de construir

El mandato pide evaluar lo que ya existe antes de añadir nada, y en cuatro casos esa medición **cambió lo que se
construyó**:

- **El razonamiento.** De las cinco preguntas que el encuentro pone en pantalla, **ninguna** pregunta por lo que ya
  pasó; de las diez frases del material real escritas en una entrada posterior, dos enuncian lo observado, dos se
  refieren a haberlo visto y una compara, **todas en casillas que pedían otra cosa**. Por eso se añadió **una** sola
  pregunta y no un cuestionario.
- **La frecuencia cardíaca de GI.** La premisa de que ninguna severidad admisible alcanza los 124 /min escritos
  resultó **falsa**: el techo de 112,4 venía de una constante de repago que el perfil comprometido ya no usa. Con la
  cinética comprometida la llegada se reproduce con **−0,23** y **+0,22 /min** sin tocar ninguna ganancia
  certificada, así que C-D1 dejó de exigir una Enmienda.
- **La familia distributiva.** Se eligió **anafilaxia** midiendo: mueve nueve vías comunes y la sepsis no es una
  familia del banco (0 casos).
- **La consciencia bajo carga.** La hipótesis de que usar una reserva compensatoria debía traducirse en deterioro
  neurológico se rechazó midiendo: la vía difusiva **agrava y nunca inicia**, y los 120 minutos de carga cerebral
  sobre pacientes que compensaban pasaron a **0**.

---

## 2. Certificado técnicamente

**La Enmienda 5 queda certificada técnicamente.** El núcleo activo `PHASE2_AMENDMENT_5`, digesto `4cf26c7d…`
sobre 150 fuentes, pasó a **`CERTIFIED`** el 2026-12-22 sobre el candidato inmutable `1f1d13e`, en la quinta ronda
de certificación integral. Toda la medición de la jornada corrió bajo la **vista previa de certificación**, que hace
leer un `CANDIDATE` como certificado en las pruebas que no lo marcan y **no es evidencia de que el linaje real lo
acepte** —así lo dice cada corrida en su salida—; por eso la promoción se **confirmó después y sin vista previa**:
`successor_status` devuelve `CERTIFIED` sobre la evidencia real, y 200 pruebas de linaje, índice, candidato común y
regeneración integral pasan sin ella.

**Qué cambió en la aplicación, medido:** el soporte vasoconstrictor común deja de refusar, y **ninguno de los 6
adaptadores registrados lo lee**. La concesión de la autoridad de desarrollo de presión de GI, las **cinco** barreras
que la mantienen fuera de producción y `COMMON_CORE_RUNTIME_AUTHORITY = False` **no se movieron**. La certificación
es **técnica**: no es validación clínica, ni autoridad de producción, ni aprobación para residentes.

De las cuatro condiciones que el propio registro declara para promover:

Las cifras son **del candidato vigente `1f1d13e`**: una cifra de otro candidato no cuenta para éste, y las
condiciones 2 y 3 se repitieron sobre él porque la fusión de `phase-5-certfix` movió el mapa de concesiones, el
panel docente y el revisor de salida.

| Condición | Estado sobre `1f1d13e` |
|---|---|
| 1 · nivel 3 sobre candidato inmutable, 0 fallas, 0 errores, manifiesto cerrado | **cumplida** (`51166027810`): 17 756 pruebas, **0 fallas, 0 errores**, 65 omitidas, manifiesto 17 481 = 17 481 con 0 faltan, 0 duplicadas y 0 inesperadas, `problemas: []` |
| 2 · regresiones activas pasando | **cumplida**: 56/56, 0 fallas, 10 retiradas |
| 3 · el cierre histórico y las Enmiendas 1 a 4 recomputando desde el árbol vivo | **cumplida**: 141 pruebas de linaje, 0 fallas |
| 4 · ninguna omisión por configuración, con PostgreSQL levantado por el ejecutor | **cumplida**: 0 en cada uno de los diez fragmentos, con PostgreSQL **levantado** en los seis que lo pedían |

**Dónde corrió, que no es un detalle.** La certificación integral de la Enmienda 5 corrió en **`ubuntu-latest`**
(glibc 2.43), que **no** es el entorno de referencia —la Enmienda 4 se certificó al revés, en el contenedor de
referencia (glibc 2.39)—. Las cuatro condiciones del registro no nombran la plataforma, y el diseño ya separa las dos
cosas: `test_certification_readiness` excluye expresamente la clave del entorno de referencia de lo que exige en
cualquier máquina, porque «esta máquina no es la referencia» no es un defecto del árbol.

Así que la pieza que faltaba se midió **aquí**, en el entorno de referencia, sobre el árbol ya promovido:
`entorno_de_referencia_para_la_reproduccion_exacta` → **`cumple: true`**, `es_la_referencia: true`, digesto numérico
`aaab6cdf…`, **0 magnitudes difieren**. Y eso convive sin contradicción con la equivalencia multiplataforma, que
sobre 160 hojas encontró **exactamente 2** magnitudes distintas entre las dos plataformas —`atanh(0,5)` y
`atanh(0,9999)`, **1 ULP** cada una—: exacto en la referencia, y una función con dos puntos a un bit fuera de ella.
**Son dos procesos independientes y los dos están medidos.**

**Cuatro rondas cerradas, y el patrón es el mismo en las cuatro.** 15 fallas, luego 1, luego 7, luego 1: **24 en
total y ninguna de fisiología**. Todas fueron censos, inventarios y listas declaradas que el código nuevo del día
movió. La cuarta (`51145569254`, candidato `ac5ecb53`) es la primera que **cierra el manifiesto** —17 481 esperadas
= 17 481 vistas, 0 faltan, 0 duplicadas, 0 inesperadas— con una sola falla, `TD-460`.

Ese patrón, repetido cuatro veces, dejó un instrumento: un nivel `censos` del ejecutor que corre exactamente esos
archivos —**36 de los 780 archivos de prueba**, derivados del texto de las propias pruebas, no de una lista a mano— antes de pedir una
certificación de hora y media. `TD-461`, que además destapó tres salidas del ejecutor escritas como
`int(bool(print(...)))`, es decir, **verdes sin haber corrido nada**.

---

### Lo que la jornada añadió después de cerrar la certificación

| Línea | Qué quedó medido |
|---|---|
| El tramo curricular del encuentro (`TD-441`) | el arnés de punta a punta fijaba **un reto que el currículo no daría**: con el desempate por situaciones no vistas, el primer encuentro de un residente de tercer año recibe **siempre `R2-04`** (600 de 600 semillas, 13 situaciones no vistas, el máximo de ocho), y `R2-04` **no admite** la familia del caso que el arnés fijaba. `test_e10` cierra el tramo con la elección real |
| El encuentro en **las doce familias** (`TD-465`, **cerrada el 2026-12-23**) | primero **13 aprobadas** en 56 s de camino estructural; luego el **camino completo** en las doce —tres decisiones con su razonamiento, los dos puntos de revisión, la comparación con el experto, el plan de adaptación y el registro leído en las dos pantallas—: **12 aprobadas** en 4 min 47 s, y **35 aprobadas con 8 omitidas** en los dos archivos de punta a punta juntos. Ninguna familia necesitó un camino distinto |
| El nivel de censos y su reloj (`TD-461`, `TD-463`) | 36 archivos derivados del propio código; y tres de ellos morían en el tiempo de espera por omisión dejando la corrida **incompleta con aspecto de verde** —948 de 1 075—, que al repetirlos solos dio **127 pruebas, 0 fallas** |
| La **séptima familia** (`TD-466` a `TD-468`) | medida con el mismo censo de la sexta: **no hay séptima** —`asthma` y `trauma`, las dos que seguían en pie, alimentaban sólo lo que la sexta ya estrenó—, y los dos acoplamientos que quedan **no son familias**: la congestión por precarga sólo alcanza a una paciente del banco y ahí la apaga el dueño del agua pulmonar (20 L dejan su agua igual que 0), y la regla del colapso está apagada y **0 de 10** casos la declaran. **14 aprobadas** |
| El revisor de salida (`TD-464`) | tercer falso positivo de la jornada y de la **misma forma** que los dos anteriores: la regla cogía el prefijo `MRS_` en vez de lo que el nombre significa, y dejaba el nivel 2 rojo sin un solo secreto |

---

## 3. Integrado en la aplicación

Tres líneas tocaron la aplicación real. **Las tres preservan el comportamiento vigente con su compuerta apagada, y
eso está medido, no supuesto**: texto visible idéntico por sha256 en los 16 pasos del perfil del encuentro, con las
mismas diferencias exactas que produce comparar el árbol contra sí mismo.

| Qué | Dónde | Compuerta | Evidencia con la compuerta cerrada |
|---|---|---|---|
| ~~Revisión de candidatos curriculares~~ · **retirada el mismo día** (`TD-446`) | las 11 líneas de `app.py` **ya no están** | — | el paquete y sus pruebas se conservan; la página **no es alcanzable desde la aplicación** |
| Casilla de comparación retrospectiva | 42 líneas en `app.py`, dentro de la región que una sesión detenida nunca dibuja | `MRS_RETROSPECTIVE_COMPARISON`, apagada | 16 de 16 pasos idénticos por sha256; la pregunta **no existe** |
| Control definitivo de la fuente de GI | capa de Fase 3 | `MRS_PHASE5_GI_SOURCE_CONTROL`, apagada | las cuatro series publicadas, idénticas al mililitro |

**Lo que el residente ve no cambió.** Ninguna compuerta está encendida en ningún despliegue, ninguna lectura
curricular aparece en pantalla y ninguna de las dos que quedan toca la puntuación.

**Y una de las tres se retiró el mismo día.** El aislamiento del núcleo midió que, con los dos cruces declarados
cortados, la aplicación **sí** alcanzaba `clinical_core`, por este camino: `app.py` → `curricular_chain` → tres
módulos de **análisis de prueba** → `clinical_core`. La causa es que el paquete curricular construye los candidatos
llamando a módulos de prueba, y esos importan el núcleo. **Que la compuerta estuviera apagada no lo arreglaba**: la
garantía es estructural y el censo es del grafo, no de la ejecución. Se cortó el camino retirando las once líneas,
como `FD-3B-07` cortó la misma clase de defecto por otra ruta en diciembre. El paquete y sus pruebas se conservan;
**la página ya no es alcanzable desde la aplicación**, y volver a cablearla exige antes sacar el generador de los
módulos de prueba (`TD-446`).

### La composición de las tres compuertas, medida sobre el árbol fusionado

Cada línea midió su propia compuerta en su propia rama, y **dos mediciones independientes de «idéntico con la
compuerta apagada» no se componen solas**: un `import` en el sitio equivocado, un nombre repetido o un anidamiento de
`expander` bastan para romperlo. Así que se midió la composición, con el mismo arnés, sobre el árbol fusionado:

| Corrida | Diferencias |
|---|---|
| **Control** — el árbol base `86ba95f` contra **sí mismo**, dos corridas | **776** (identificadores de orden y de envío, marcas de tiempo) |
| **Comparación** — el árbol base contra el árbol fusionado `bc24753`, las tres compuertas apagadas | **914** |
| **Diferencia** | **138**, y las 138 son `code_version` |

Las 138 son literalmente el identificador del commit que el Management Trace registra de sí mismo
(`86ba95f0f84e` → `bc2475322e0e`): es lo que **debe** cambiar, porque el registro dice honestamente qué código lo
produjo. **Ninguna ruta de texto visible difiere en ningún paso**, ninguna ruta difiere que no sea identificador,
marca de tiempo o versión del código, **0** hechos clínicos visibles nuevos, y **0** rutas difieren en el control que
no difieran también en la comparación. Las dos corridas: 16 pasos, 25 eventos, 9 entradas de traza, red saliente
bloqueada con autoprueba y **0** intentos bloqueados en cada lado.

---

## 4. Validado clínicamente

**Nada.** Ninguna magnitud provisional está aprobada como calibración clínica. La lectura humana de las veinte
trayectorias de la etapa 3B sigue en **cero**; la revisión preliminar de E4 es **de IA y no es una revisión
docente**, y no se registró en el almacén de la revisión ni cuenta para la retención del vigésimo envío.

---

## 5. Validado educativamente

**Nada.** Ningún marco curricular está aprobado. El de Medicina de Urgencia está **ensamblado y verificado
documentalmente en parte** (25 comportamientos vinculados, 8 huecos declarados); el de Interna / Hospital Medicine
es **provisional** y **no puede leer la evidencia de ningún encuentro real** por construcción, porque su documento
oficial no se ha obtenido ni verificado. La **lectura formativa** y el **instrumento de evaluación de competencia**
siguen declarados como **dos decisiones distintas**, y ninguna concedida.

---

## 6. Procesos realmente activos

| Proceso | Identificador | Qué decide |
|---|---|---|
| Certificación integral de la Enmienda 5 | `51084603984`, 10 fragmentos, entorno de referencia | las condiciones 1 y 4 de la promoción |
| Nivel 2 y **equivalencia multiplataforma** | `51097656789`, `ubuntu-latest` (glibc 2.43) | nada que certifique: mide, hoja por hoja, en qué difiere una plataforma que **no** es la de referencia, y emite el veredicto ternario |
| Enrutado y procedencia | agente `phase-5-routing` | — |
| Encuentros de principio a fin | agente `phase-5-e2e` | — |

**La certificación exacta y la equivalencia multiplataforma son dos procesos independientes y se mantienen así.** La
exacta se **detiene cerrada** si la máquina no es la referencia; la equivalencia **no puede** poner roja ninguna
verificación, porque `SOLO_MAGNITUDES_DIFIEREN` dice dónde está la diferencia, **no** que sea aceptable. No se
introdujo ninguna tolerancia global.

### La equivalencia multiplataforma, **con su resultado**

Corrió sobre `ubuntu-latest` (glibc **2.43**) contra los valores fijados del entorno de referencia (glibc 2.39,
CPython 3.11.18):

| | |
|---|---|
| Hojas comparadas | **160** |
| Violaciones de exactitud | **0** |
| Magnitudes que difieren | **2**, las dos de `atanh`: `atanh(0.5)` y `atanh(0.9999)` |
| Diferencia | **1 ULP** cada una (relativa 2,02e-16 y 1,79e-16) |
| Límite propuesto | **ninguno** |

Veredicto **`SOLO_MAGNITUDES_DIFIEREN`**, que no aprueba nada. Junto con la amplificación ya medida —perturbar
`math.atanh` en 1 ULP mueve la magnitud `y` de `acs_70f_left_main` **64** ULP, y el amplificador es la **resta**
cuyo resultado es 58,8 veces menor que sus operandos—, esto cierra el diagnóstico: **toda la divergencia
multiplataforma del repositorio es una función, dos puntos y un bit**, más una resta que lo multiplica por sesenta.
Si la reproducción exacta debe seguir perteneciendo **sólo** al entorno de referencia, o si se declara un límite para
esas dos evaluaciones, es **decisión docente** (`TD-450`): aquí no se declara ninguna.

**Dos defectos del propio proceso, cerrados el mismo día:** rotulaba el lado de referencia con la plataforma de la
máquina que lo corría, de modo que decía «misma plataforma» comparando 2.39 contra 2.43 (`TD-448`); y el trabajo del
nivel 2 **se agotó a los 120 minutos exactos** y se quedó sin cifras, así que **el nivel 2 de hoy no tiene números**
—el paso de equivalencia alcanzó a correr sólo porque es `if: always()`— (`TD-449`).

---

## 7. Decisiones que requieren intervención humana

Van en **un solo paquete**, agrupadas por mecanismo, en `docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`. Nada de lo
que ese registro lista como implementación, arquitectura reversible o selección experimental vuelve a plantearse:
está autorizado y hecho.

Lo que sí está esperando una decisión que sólo tú puedes tomar, por orden de lo que desbloquea:

1. **La posición de la región conjunta de GI** (C-D0, C-D1, C-D2). Las tres están implementadas y probadas; lo que
   falta es aprobar **dónde** dentro de la banda candidata, y la fracción de la taquipnea de llegada atribuible a la
   acidemia. Desbloquea las cuatro variables del cuadro clínico que hoy siguen inertes.
2. **Qué lectura de la consciencia lee el encuentro** (C-D4). Conviven tres y el residente ve la menos defendible.
   Unificar **no** requiere fisiología nueva. `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta y es aparte.
3. **La puerta de gastroenterología** (C-D6). La solicitud de control definitivo **es alcanzable hoy en la página
   viva** y **nunca fue revisada**. Hay que revisarla **antes** de cablear el control de la fuente, porque entonces
   deja de ser frontera y pasa a ser fisiología.
4. **C-D3: sólo confirmar.** Es la única de las ocho que no depende de ninguna magnitud ni de ninguna aprobación.
5. **El marco de Urgencia como marco de lectura formativa** (E-C1), y **por separado** si alguna vez se usa como
   instrumento de evaluación de competencia (E-C2). La segunda no se sigue de la primera.
6. **La verificación documental de la segunda especialidad** (E-C3), con el PDF, la versión, la página y la
   competencia ya nombrados uno por uno.
7. **La política de retención** (R-1) y el **relleno retroactivo** (R-2), que son política institucional de datos.
8. **El piloto con residentes** (P-1), que sigue **pospuesto por indicación expresa**, y **autorizar el paso de
   generación de casos** (P-2).
9. **La escala de la congestión por precarga** (C-D9), medida el 2026-12-23 sobre la única paciente del banco que
   puede tenerla: hoy hacen falta **diez o doce litros** de cristaloide para que su agua pulmonar suba, cuando uno o
   dos bastarían. La recomendación es mover **la rodilla sola** y no las dos magnitudes a la vez, para que se sepa
   cuál movió el resultado.
10. **Si el volumen administrado debe sumar agua pulmonar cuando la enfermedad ya la escribe** (C-D10). En esa misma
    paciente, **veinte litros dejan su agua pulmonar exactamente igual que cero**, porque su escritor de enfermedad la
    posee y la regla «nunca los dos» reemplaza el acoplamiento común. Tocarlo exigiría una enmienda del núcleo.
11. **Las dos magnitudes de la regla del colapso** (C-D11), que hoy está apagada y que **ningún** perfil del banco
    declara. No hay uso que la pida, así que la recomendación es dejarla apagada.

---

## 8. Lo que no cambió, y conviene que conste

- `clinical_core/` **no se editó** en ninguna de las ocho líneas; el lector, `active_order_context.py`,
  `validation/`, los baselines, las concesiones y las instantáneas tampoco.
- **Ningún registro sellado se reescribió.** Donde hizo falta una representación nueva, se escribió un **registro
  sucesor** que nombra al anterior, y el anterior sigue donde está, byte por byte.
- `COMMON_CORE_RUNTIME_AUTHORITY` sigue en **`False`**. Ninguna autoridad se amplió.
- **Sin IA** en nada de esto: ni para verdad clínica, ni para anotación de referencia, ni para traducción, ni para
  evaluar trayectorias. **Llamadas de IA de la aplicación: 0.** Eso no es «costo total cero»: el costo de esta
  sesión de asistencia existe y no se mide aquí.
- **Sin PR, sin merge a rama compartida, sin release y sin despliegue.** Las ramas de la jornada están publicadas y
  nada se fusionó a `clinical-encounter-v0.13` ni a `phase-3-runtime-integration`.
- **El piloto con residentes sigue pospuesto.**

---

## 8b. Una corrección de un informe anterior de hoy

Dije que la reparación de `create_attempt` era la **segunda barrera** de la elección del intento activo. El ciclo del
encuentro completo lo midió y es **más estrecho que eso**: la página reanuda por
`render_dashboard`/`start_encounter` → `restore_attempt` y **no llama a `create_attempt`**, de modo que quitar esa
rama **no hace fallar ninguna** de las nueve pruebas del recorrido. Sigue siendo barrera real de **concurrencia** —la
ventana que incluye la generación del encuentro—, pero **no** del camino de reanudación diaria, y los dos criterios de
desempate difieren: la página ordena por `updated_at DESC, id` y la tienda por `created_at, id`. La **primera**
barrera, en cambio, resultó más fuerte de lo que dije: quitar el índice único parcial no es siquiera una mutación
aplicable, porque la tienda deja de abrir. Queda abierto como `X-1` en el registro único.

---

## 9. Tres errores propios de la jornada, y qué enseñaron

Van escritos porque la clase de error importa más que el error.

1. **Derivar está bien; de dónde se deriva es parte de la garantía.** Un censo de concesiones escrito a mano se
   había quedado en la versión 6 con tres versiones ya registradas, y el panel docente mostraba el linaje vacío. La
   primera reparación fue derivarlo **del registro** — y eso rompió otra garantía, la de que sólo la compuerta lee
   el registro. La reparación buena calcula el mapa **dentro** del módulo de la concesión. Lo cazó la certificación,
   no yo.
2. **Medir la mordida es lo que distingue una barrera de una creencia.** Lo de arriba: dos barreras declaradas, una
   más fuerte de lo que dije y otra más estrecha. Ninguna de las dos se descubrió leyendo el código, sino quitándola
   y viendo qué prueba caía.
3. **Un invariante que funciona no se afloja.** Dos representaciones de un registro se escribieron fuera del índice
   de registros históricos y el invariante las rechazó por nombre. Tenía razón: no eran registros del contrato. No
   se corrigieron en el sitio ni se declararon sucesoras entre sí —habría sido una ficción—: se reemplazaron por un
   registro del contrato, sellado e indexado, antes de que nadie las leyera.
