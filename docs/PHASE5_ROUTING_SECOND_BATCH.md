# Fase 5 · El segundo lote de enrutado y el adaptador de procedencia (2026-12-22)

**Estado: implementado y probado; nada validado clínicamente, ninguna autoridad ampliada, ningún valor del núcleo
común visible para ningún lector.** La decisión docente de hoy resolvió `FD-ROUTE-10` a favor del cruce —«apruebo
que el segundo lote y los siguientes se prioricen cruzando coste de integración, relevancia clínica, dependencias
arquitectónicas, frecuencia de ejecución real e impacto sobre la experiencia del encuentro»— con un límite expreso
—«no dediques esfuerzo prioritario a migrar código que ningún encuentro utiliza»— y autorizó «modificar
experimentalmente interfaces y pantallas, siempre que las rutas sean reversibles, estén protegidas por las
compuertas correspondientes y preserven el comportamiento vigente cuando estén desactivadas». Esto es ese ciclo.

`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y se lee, no se afirma. La compuerta de la autoridad acotada sigue
en `granted: False` con sus diez condiciones evaluadas. `COMMON_VIEW_READERS` sigue **vacío**.

## 1 · El criterio, implementado y medido

`test_routing_priority.py` cruza las cinco columnas que el mandato nombra. Ninguna se opina; cada una se mide, y
cada una dice de dónde sale y cuál es su límite. El documento generado es `docs/PHASE5_ROUTING_PRIORITY.md`, que se
regenera con `render_all()` y nunca a mano.

| columna | qué se mide | de dónde sale |
|---|---|---|
| `coste_de_integracion` | el nivel `N0`–`N4` del bloqueo más caro presente | reutilizado de `test_integration_cost_analysis`, sin recalcularlo |
| `relevancia_clinica` | cuántos de los tres canales lee, y si **decide** sobre la presión (la lectura entra en una comparación) y/o la **presenta** (se vuelve texto) | AST, con cuatro controles sintéticos |
| `dependencias_arquitectonicas` | dependientes transitivos, capa declarada de la Fase 3, sello, y si **recibe el estado** o sólo un observable | AST más `runtime_shadow.LAYER_SOURCES` |
| `frecuencia_de_ejecucion` | las llamadas al sitio en dos encuentros completos | `docs/revision/PHASE5_ROUTING_EXECUTION_FREQUENCY.json`, medido con `sys.setprofile` + `threading.setprofile` |
| `impacto_en_la_experiencia` | ejecutado × se vuelve texto × alcanzado por una pantalla | la conjunción de las tres medidas anteriores |

**La regla del orden está escrita una vez y se aplica a todos:** primero se parte por la frecuencia —lo que ningún
encuentro ejecuta va al final, por mandato expreso—; dentro de lo ejecutado, primero el coste más barato; a igual
coste, el de más impacto; a igual impacto, el de menos dependencias; a igual dependencia, el de más relevancia; y el
nombre, para que el orden sea total. Una prueba comprueba que no hay dos sitios con la misma clave.

**Dónde se cruza.** Sobre el **commit base**, que es el árbol sobre el que se midió la frecuencia: enrutar un lector
lo saca del censo, así que cruzar sobre el árbol de hoy mediría un censo y una frecuencia de dos árboles distintos.

## 2 · El lote que el cruce elige: seis lectores, y por qué son ésos y no otros

De los **118** sitios del censo, un encuentro completo ejecuta **19**. De esos 19, **13** están en los dos niveles
que este ciclo no puede tocar —`N3_PERSISTENCIA`, porque el valor llega a lo que se almacena, y `N4_SELLADO`,
porque exige una sucesión declarada— y los **6** restantes son el lote:

| # | sitio | nivel | llamadas (GI + ACS) | relevancia | impacto |
|---|---|---|---|---|---|
| 1 | `encounter_generator.py::generate_encounter` | `N1_PANTALLA` | 2 (1 + 1) | copia el valor | no |
| 2 | `app.py::format_clinical_update` | `N2_BYTES_FIJADOS` | 7 (2 + 5) | sólo presenta | sí |
| 3 | `app.py::_vitals_cells` | `N2_BYTES_FIJADOS` | **107** (37 + 70) | presenta y decide, 3 canales | sí |
| 4 | `app.py::_trace_observable_delta` | `N2_BYTES_FIJADOS` | 24 (6 + 18) | presenta y decide | sí |
| 5 | `app.py::_trajectory_expert_model` | `N2_BYTES_FIJADOS` | 10 (4 + 6) | copia el valor | no |
| 6 | `app.py::_trace_state_text` | `N2_BYTES_FIJADOS` | 24 (6 + 18) | copia el valor | no |

**El lote no es una selección dentro de lo ejecutado: es TODO lo ejecutado que este ciclo puede tocar.** Y después
de enrutarlo, sobre el árbol de hoy, el prefijo elegible está **vacío**: no queda ningún sitio que un encuentro
ejecute, que esté fuera de la persistencia y del sello, y que siga sin enrutar. El tercer lote exige por fuerza una
decisión docente sobre uno de los dos niveles caros. Una prueba lo comprueba.

**Lo que esto cambia respecto del primer lote.** El primer lote enrutó cinco sitios de los que **ninguno de cuatro**
se ejecuta en un encuentro, por el orden publicado de coste. Cruzando las cinco columnas, el sitio que encabeza el
orden es `app.py::_vitals_cells` entre los de su nivel: **107 llamadas en dos encuentros**, el más ejecutado de todo
el censo, tres canales, presenta y decide, y es literalmente el panel de constantes que el residente lee.

## 3 · Hallazgo material: `N2_BYTES_FIJADOS` es también una cota superior

La capa de coste pone 21 sitios en el nivel de los bytes fijados porque una prueba que abre su módulo fija un
literal dentro de esa función, y decía que «enrutarlo rompe esa prueba». Medido **literal por literal**, enrutar
mueve el texto de las *lecturas* del dominio y nada más:

- sitios del censo con algún literal fijado: **21**;
- sitios cuyo literal fijado **es** una lectura del dominio, de modo que enrutar lo movería: **1**
  (`clinical_physiology.py::recompute_coupled_physiology`, el mecanismo que la capa de coste ya había nombrado del
  otro lado: una regresión que fija el texto de quien lee el dominio);
- de ése, los que un encuentro **ejecuta**: **0**.

Los literales que esas seis funciones tienen fijados son el rótulo de una celda (`BP · MAP`), el nombre de la propia
función, una frase de la traza (`descriptive and non-scoring`, `pressure target`, `vasopressor`), el trozo de una
línea de la frecuencia cardíaca (`HR is {o["hr"]}/min,`) y el ritmo (`("Rhythm", b.get("rhythm"), a.get("rhythm")`).
Después de enrutar, una prueba comprueba que los **siete** literales de los seis sitios siguen en el árbol byte por
byte y siguen perteneciendo a la misma función.

## 4 · `FD-ROUTE-09` resuelto: el cambio de firma mínimo

El primer lote dejó declarado que `monitor_html` recibe el observable y no el estado, así que la vista no podía
decirle qué motor escribió el valor. El mandato autorizó cambiar interfaces de forma reversible. El cambio es el
mínimo posible y está probado en los dos sentidos:

```python
def monitor_html(o, time_label, profile='baseline', seed=0, language='en', *, state=None)
def _vitals_cells(snapshot, language="en", *, state=None)
def _vitals_grid_html(snapshot, variant="live", *, state=None)
```

`state` es de **sólo palabra clave** y por omisión `None`: ninguna llamada existente cambia, y una prueba lo
comprueba leyendo la firma. La entrada nueva de la vista, `pressure_from(mapping, field, reader, state=...)`,
separa dos cosas que no se mezclan:

- **el valor** sale del mapa plano —el observable o la instantánea de constantes—, sin tocarlo, exactamente como
  antes. No se sustituye por el del estado, porque una instantánea puede no ser el estado de ahora: la `MAP` que la
  pantalla muestra, por ejemplo, la **deriva** la propia aplicación de la sistólica y la diastólica;
- **el motor** se lee del estado, y sólo cuando se puede **comprobar**: hace falta que haya estado y que su valor
  vivo sea el mismo que el del mapa. Si no coinciden, o no hay estado, el valor sale tal cual y sin procedencia.
  **Sin poder comprobarlo no se afirma nada**, ni siquiera lo heredado, que sería lo más fácil de afirmar y es una
  afirmación.

**Lo que ninguna firma arregla, y queda declarado.** El panel de la **respuesta** del paciente dibuja
`event["learner_vitals"]`, una instantánea almacenada dentro de un evento. Ahí no hay estado del encuentro que
consultar —el evento es la evidencia— y la procedencia tendría que viajar dentro del propio evento, que es tocar la
persistencia (`N3`). `READERS_WITHOUT_THE_STATE` queda vacío y `PRESENTATIONS_WITHOUT_A_STATE` lo nombra.

## 5 · El adaptador: el valor y su procedencia, sin presentarlos como equivalentes

El mandato pide «adaptadores capaces de comunicar el valor fisiológico y su procedencia, evitando presentar como
equivalente un valor heredado y uno calculado por el núcleo». El problema que esto resuelve **ya existe hoy en la
pantalla viva**: en el experimento de desarrollo de presión de GI, el valor que la sala muestra puede haberlo
escrito la autoridad viva de desarrollo en un minuto que comprometió —el ancla de procedencia durable lo dice— y la
pantalla lo presenta **exactamente igual** que uno del motor heredado.

Tres piezas, cada una con su compuerta:

1. `mark_of(value, language)` devuelve **sólo la marca** de un valor, para una pantalla que arma su propio texto.
   Está **vacía** siempre que el adaptador esté apagado, el valor no lleve su motor dentro o el motor sea el
   heredado —porque sin marca es como se ve hoy, y marcarlo sería decir algo nuevo de lo que no cambió—. Nunca
   lanza: una pantalla que no puede saber la procedencia muestra lo que mostraba.
2. `text(value, language)` es `str(value)` con el adaptador apagado, y `str(value)` + la marca encendido.
3. `present_pressure(values, reader, declares)` es la compuerta de la presentación: si los valores vienen de más de
   un motor, **los dos tienen que estar declarados** o la presentación no sale; si un valor no lleva su motor
   dentro, tampoco, y el problema **nombra el campo**. `equivalent` es siempre `False` y lleva su frase al lado.
   Siete controles negativos la ejercitan.

**El interruptor es propio y distinto del de la vista:** `MRS_PHASE5_PROVENANCE_MARK`, apagado por omisión, y sólo
el literal `shown` lo enciende —un Secret del despliegue **no** lo enciende, la misma comprobación que hace
`runtime_shadow.mode()`—. Enrutar un lector y marcar la procedencia se encienden por separado.

**Qué se ve, exactamente.** Con un ancla de la autoridad viva de desarrollo en el minuto del estado:

| | monitor de cabecera (NIBP) | celda `BP · MAP` |
|---|---|---|
| marca apagada (por omisión) | `96.0/62.0` | `96.0/62.0 · MAP 73.0` |
| marca encendida | `96.0/62.0 · development pressure authority` | `96.0/62.0 · MAP 73.0 · development pressure authority` |

Sin el ancla, con la marca encendida, el texto es el de la primera fila: lo heredado no lleva marca. Sin el estado,
tampoco, aunque las dos compuertas estén encendidas.

**Lo que el adaptador no hace.** No le da a ningún lector el valor del núcleo común: `COMMON_VIEW_READERS` sigue
vacío, `common_view_problems()` nombra dos razones para cada lector y una prueba comprueba que ninguna de las cinco
funciones del adaptador lee siquiera esa constante. Dice de qué motor viene el valor que el lector **ya recibe**.

## 6 · El comportamiento preservado, medido

### 6.1 · Función por función, contra el commit base

Las funciones del base se extraen de su propia fuente y se ejecutan al lado de las de hoy, con el interruptor de la
vista **apagado y encendido**, comparando el resultado **y el error que cada una levanta**, porque un `KeyError` con
su clave es parte del contrato:

| lector | batería |
|---|---|
| `app.py::_vitals_cells` | 11 instantáneas × 2 idiomas × 2 estados del interruptor, y otra vez con el estado por palabra clave |
| `app.py::_trace_state_text` | 15 estados × 2 estados del interruptor |
| `app.py::_trace_observable_delta` | 14 pares de estados × 5 razonamientos × 2 estados del interruptor |
| `app.py::_trajectory_expert_model` | 14 eventos × 2 prompts × 2 estados del interruptor |
| `app.py::format_clinical_update` | 22 estados × 2 estados del interruptor, con su sesión sintética |
| `encounter_generator.py::generate_encounter` | 3 desafíos × 4 perfiles × 3 semillas × 2 estados del interruptor; 27 producen un encuentro y los 9 sin perfil levantan el mismo error |
| `resuscitation_room.py::monitor_html` | 13 observables × 2 idiomas × 2 estados del interruptor, comparando el HTML completo |

### 6.2 · Corriendo la aplicación, con la skill `ux-antes-despues`

Dos árboles aislados (base `86ba95f` y árbol de trabajo), bases sintéticas, sin red ni credenciales, autoprueba de
red bloqueada y **0 intentos de salida** en cada una de las diez corridas.

| | ACS · 16 pasos | GI · 13 pasos |
|---|---|---|
| caracteres de texto visible comparados | 1 015 383 | 522 755 |
| texto visible idéntico al del base, con las dos compuertas apagadas | **sí** (mismo sha256, y 0 pasos que difieren) | **sí** |
| texto visible idéntico con la **vista encendida** | **sí** | **sí** |
| texto visible idéntico con la **vista y la marca encendidas** | **sí** | **sí** |
| estado clínico por paso idéntico | sí | sí |
| eventos por paso idénticos | sí | sí |
| hechos clínicos visibles nuevos | 0 | 0 |
| rutas que difieren | 776 | 307 |
| las mismas rutas al comparar el base consigo mismo | **776** | **307** |
| rutas que difieren sólo en el candidato | **ninguna** | **ninguna** |

El control del mismo árbol corrido dos veces es lo que hace legible el número: el conjunto de rutas que difieren es
**exactamente el mismo** comparando el base consigo mismo que comparando el base con el candidato, con la vista
apagada y encendida. Ninguna es clínica.

**Que la marca encendida no cambie el texto en estos dos encuentros no es una prueba de que no haga nada, y hay que
decirlo entero:** en estos dos perfiles ningún minuto lo comprometió la autoridad viva de desarrollo, así que todos
los valores son del motor heredado y el heredado no lleva marca. Lo que el adaptador hace con un valor de otro motor
está probado en `test_phase5_provenance_adapter.py` y en la tabla del apartado 5, **no** en la página real.

### 6.3 · Y la vista se ejecuta de verdad, 825 veces

Para que la igualdad no sea igualdad de vacíos, las mismas dos corridas con las dos compuertas encendidas y un
perfilador (`docs/revision/PHASE5_ROUTED_READER_REACH.json`):

| lector enrutado | llamadas a la vista · GI | · ACS |
|---|---|---|
| `app.py::_vitals_cells` | 111 | 210 |
| `resuscitation_room.py::monitor_html` | 100 | 116 |
| `app.py::_trace_observable_delta` | 48 | 144 |
| `app.py::_trace_state_text` | 24 | 72 |
| **total** | **283** | **542** |

Frente a las 50 y 58 llamadas del primer lote. El valor viaja envuelto en las 825.

## 7 · Hallazgo material: la frecuencia de la función es una cota superior, y se midió cuánto

La columna de frecuencia cuenta llamadas a la **función** y se declaró cota superior de las lecturas del dominio que
de verdad se ejecutan, porque una rama puede saltarse la lectura. Enrutar permite medirlo, y lo mide: de los **11**
lectores enrutados,

- **4 alcanzan la vista** en un encuentro real: los cuatro del apartado 6.3;
- **3 ejecutan la función pero toman una rama que se salta la lectura**: `format_clinical_update` —en un encuentro
  de familia delega en `family_engine.clinical_update` antes de llegar a la frase—, `_trajectory_expert_model` —un
  caso del banco cognitivo sale por la revisión de trayectoria antes de la presión— y `generate_encounter` —un
  desafío de sesgo delega en `generate_cognitive_encounter` antes de la rama de PS001—;
- **4 no se ejecutan**: los del grupo A del primer lote.

Es decir: el criterio que el mandato fija se puede afinar una vez más, y la columna honesta para el **tercer** lote
sería «alcanza la vista», que **sólo** se puede medir después de enrutar. Eso no invalida el cruce: lo ordena. De
los seis del segundo lote, tres alcanzan la vista y tres no, y los tres que la alcanzan son los que la tabla había
puesto arriba por impacto en la experiencia.

## 8 · Las compuertas, leídas

| compuerta | valor hoy |
|---|---|
| `COMMON_CORE_RUNTIME_AUTHORITY` | `False` |
| `runtime_authority.gate` | `granted: False`, 10 condiciones evaluadas |
| `physiology_view.COMMON_VIEW_READERS` | vacío |
| `physiology_view.UNROUTED_DOMAIN_READERS_REMAIN` | `True` |
| `physiology_view.mode()` sin variable | `off` |
| `physiology_view.mark_mode()` sin variable | `off` |
| módulos raíz de la aplicación | 351 |
| lectores del dominio de presión enrutados | 11; el censo mide hoy 112 sitios, de los que 2 siguen contando porque la **escritura** en el campo vivo también es un subíndice, y **110** siguen sin enrutar |

## 9 · Lo que esto NO hizo

- **No amplió ninguna autoridad** y no abrió ninguna compuerta; no tocó ninguna concesión ni instantánea.
- **No cambió lo que ve el residente** con las compuertas apagadas, que es el estado de omisión: el texto visible es
  idéntico carácter por carácter en los dos encuentros medidos, también con la vista encendida y también con la
  marca encendida.
- **No tocó la persistencia** (`app.py::learner_vitals_snapshot`, `app.py::management_state_snapshot`,
  `observation_consistency.py::check`), ni `clinical_core/`, ni el lector de órdenes, ni `family_parser.py`, ni
  `active_order_context.py`, ni `validation/`, ni los baselines, ni ningún registro sellado de `docs/revision/`.
- **No enrutó ningún lector sellado**: los seis del motor de familias, los dos de `event_provenance.py`,
  `clinical_cases.py::_from_catalog` y `cognitive_generator.py::generate_cognitive_encounter` siguen como estaban.
- **No hay fisiología nueva**, ningún parámetro elegido ni calibrado, ningún puntaje y **ninguna llamada de IA**.
- No se tomó la decisión de `E-4`: `UNROUTED_DOMAIN_READERS_REMAIN` sigue siendo `True` con **110** sitios
  sin enrutar.

## 10 · Decisiones que esto deja planteadas y no toma

1. **De dónde sale el tercer lote**, ahora que el prefijo elegible está vacío. Las dos opciones son los dos niveles
   caros, y no son la misma decisión: `N3_PERSISTENCIA` cambia la forma de lo que se congela en cada evento, de lo
   que cuelgan la traza determinista y los registros ya escritos; `N4_SELLADO` exige una sucesión declarada como la
   que el lector de órdenes ya tuvo dos veces. Recomendación: **ninguna de las dos sin decisión docente**, y si hay
   que elegir, `N3` antes que `N4`, porque la sucesión del sello es irreversible y la persistencia es una migración
   con versión.
2. **Si la columna honesta pasa a ser «alcanza la vista»** en vez de «ejecuta la función». El apartado 7 lo mide: 3
   de los 6 del segundo lote no la alcanzan. Es una decisión de método, no de clínica.
3. **Si la marca de procedencia debe verse en el piloto**, y con qué texto. Hoy es un interruptor del operador
   apagado por omisión, su texto es de desarrollo y **ninguna persona docente lo ha revisado**. Que un residente vea
   «autoridad de presión de desarrollo» detrás de una cifra es una decisión educativa, no técnica.
4. **Si la procedencia debe viajar dentro del evento almacenado**, que es lo único que arreglaría el panel de la
   respuesta del paciente. Es tocar la persistencia, y por eso no se hizo.
5. **Qué hacer con los tres lectores enrutados que ejecutan la función y no la lectura.** Enrutarlos fue correcto
   según el criterio y no acerca nada a ninguna pantalla por esas rutas; dejarlos enrutados cuesta nada y retirarlos
   tampoco. Es mantenimiento, como `E-3`.

## 11 · Los dos registros de medición están bajo el contrato de versionado

Los dos JSON que este ciclo publica viven bajo `docs/revision/`, así que los gobierna el contrato de versionado de
registros históricos: **todo** `*.json` de esa carpeta está indexado, sellado y con su procedencia, y una
representación nueva es un registro **sucesor**, nunca una regeneración en el sitio. La primera versión de este
ciclo los publicó como JSON sueltos y `historical_records.index_problems()` los nombró por su nombre
(`RECORD_IS_NOT_IN_THE_INDEX`), que es el mismo defecto que el ciclo de GI tuvo.

**Son registros del contrato y no artefactos de análisis**, y la razón es concreta: a
`PHASE5_ROUTING_EXECUTION_FREQUENCY.json` lo **lee código ejecutable** —`test_routing_priority.execution_record()`,
de donde sale la cuarta columna del criterio—, así que dejarlo fuera del índice sería dejar sin sellar la medición
de la que cuelga el lote; y `PHASE5_ROUTED_READER_REACH.json` es la evidencia que el apartado 7 cita.

| | |
|---|---|
| clase en el índice | `VERSIONED`, los dos |
| `historical_records.index_problems()` | **vacía** |
| procedencia | contrato `P3-388`, huella del código generador recomputable de sus partes (`test_routing_priority.py`, `test_integration_cost_analysis.py`, `physiology_view/__init__.py`) |
| `supersedes` | `None`: son primeras representaciones |
| digesto fijado de las entradas del índice | movido de **142** a **144** entradas, con su motivo escrito al lado en `test_phase3_historical_record_versioning.py` |
| digesto de las entradas *legacy* | **sin tocar**, y ningún pin anterior se editó |

Se **reemplazaron** en vez de corregirse en el sitio porque todavía no habían entrado a ningún índice ni los había
leído nada: ése es el único momento en que reemplazar una representación es correcto. A partir de ahora, una
representación nueva de cualquiera de los dos es un registro **sucesor** con su propio nombre.

## Apéndice · cómo se reproduce

- Criterio y tabla: `test_routing_priority.py`; pruebas `test_phase5_routing_priority.py` (**21**). Documento
  generado: `docs/PHASE5_ROUTING_PRIORITY.md`.
- Interfaz y adaptador: `physiology_view/__init__.py`; pruebas `test_phase5_provenance_adapter.py` (**28**) y
  `test_phase4_pressure_view.py` (**24**, el primer lote, actualizado donde el segundo lo movió).
- Lote y comportamiento preservado: `test_phase5_second_batch.py` (**22**).
- Mediciones: `docs/revision/PHASE5_ROUTING_EXECUTION_FREQUENCY.json` (frecuencia, sobre el commit base) y
  `docs/revision/PHASE5_ROUTED_READER_REACH.json` (alcance, sobre el candidato).
- Comparación ANTES/DESPUÉS: la skill `ux-antes-despues`, con el perfil del encuentro clínico y el perfil nuevo
  `perfil_hemorragia_digestiva.json`, más el control del mismo árbol corrido dos veces.
- Censos regenerados con sus propios arneses, porque enrutar mueve la medición que publican:
  `docs/PHASE3_INTEGRATION_COST.md` (118 → 112 sitios, 5 → 11 enrutados) y
  `docs/PHASE3_PHYSIOLOGY_PROVENANCE.md`, cuya huella gana su tercera sucesora.
