# Paquete único de trayectorias para revisión humana (P10-TP)

**Qué cierra.** El cuarto entregable del punto 11 del mandato del 2026-12-29. Era el único de los siete sin dueño, y
cierra la limitación con la que termina cada línea de esta jornada: *ninguna persona docente ha revisado ninguna
trayectoria*. El problema no es que falten trayectorias. Es que están **repartidas en muchas etapas** y **no hay una
ruta por la que una persona las revise de una sentada**.

**Qué es.** Un **índice** y un **conjunto de revisión** para la *Faculty Trajectory Review* que ya existe, más una ruta
apagada por omisión. No es una pantalla nueva: el registro encadenado, el bloqueo irreversible de la primera
impresión, el juicio global y el registro atómico de crear-sólo vienen de `faculty_trajectory_review.py` y
`faculty_trajectory_rereview.py` **sin tocarlas** (punto 5 del mandato: reutilizar antes de desarrollar).

**Qué NO es.** No corre ninguna fisiología, no genera ni regenera ninguna trayectoria, no recalcula ningún digesto
histórico, no mezcla evidencia entre candidatos distintos, no ordena nada por ninguna cifra y **no concede ninguna
autoridad**: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. Empaquetar **no** es certificar y **no** es validar.

---

## 1. Primero la medición: el censo de lo que ya existe

`trajectory_package/census.py` lee `docs/revision/` —sólo lectura, sólo biblioteca estándar— y cuenta los registros con
forma de conjunto de revisión (los que declaran `record_type` terminado en `REVIEW_SET` y traen `items`).

*[2026-12-31, `TD-2403`: las cifras de abajo son las del registro **sucesor** `…_PACKAGE_V2.json`. Las de la V1 —10
archivos, 121 representaciones, 51/30 de ruta y 31/50 de veredicto— siguen en la V1, byte por byte. Lo que cambió es el
árbol: el mismo día se sellaron los sucesores del conjunto del opioide y del conjunto multiescenario del tono, así que
los archivos pasan de 10 a 12 y los superados de 2 a 4. Las trayectorias **vivas** siguen siendo 81.]*

| | |
|---|---|
| archivos sellados con forma de conjunto de revisión | **12** |
| representaciones de trayectoria en todos ellos | **144** |
| archivos vivos (4 superados por un sucesor) | **8** |
| **trayectorias vivas** | **81** |
| con ruta de revisión / sin ella | **46 / 35** |
| con procedencia declarada / sin ella | **58 / 23** |
| con veredicto humano / sin él | **26 / 55** |
| digestos que no recomputan | **0** |

Por archivo, con todo medido y nada declarado:

| archivo (`docs/revision/`) | n | ruta | procedencia | candidato | veredicto humano |
|---|---|---|---|---|---|
| `PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET.json` *(superado)* | 5 | sí | sí | `PHASE2_AMENDMENT_3` | sí |
| `PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET_SUCCESSOR.json` | 5 | **no** | sí | `PHASE2_AMENDMENT_8` | no |
| `PHASE3_FACULTY_TRAJECTORY_REVIEW_SET.json` | 7 | sí | **no** | — | sí |
| `PHASE3_GI_MANAGEMENT_TRACE_V1_REVIEW_SET.json` | 10 | sí | sí | `PHASE2_AMENDMENT_3` | sí |
| `PHASE3_GI_STAGE_3B_REVIEW_SET.json` *(superado)* | 20 | sí | sí | `PHASE2_AMENDMENT_3` | no |
| `PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR.json` *(superado)* | 20 | sí | sí | `PHASE2_AMENDMENT_3` | no |
| `PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json` | 20 | sí | sí | `PHASE2_AMENDMENT_3` | no |
| `PHASE3_JOINT_REGION_V1_CANDIDATE_REVIEW_SET.json` | 12 | **no** | **no** | — | no |
| `PHASE3_JOINT_REGION_V1_FACULTY_REREVIEW_SET.json` | 4 | sí | **no** | — | sí |
| `PHASE3_NOREPINEPHRINE_TITRATION_V1_REVIEW_SET.json` | 5 | sí | sí | `PHASE2_AMENDMENT_3` | sí |
| `PHASE4_OPIOID_REVIEW_SET.json` *(superado)* | 18 | **no** | sí | `PHASE2_AMENDMENT_5` | no |
| **`PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json`** | **18** | **no** | **sí** | **`PHASE2_AMENDMENT_8`** | **no** |

**La ruta se mide, no se declara.** Para cada archivo se busca en el texto de los módulos raíz quién lo carga, quién lo
fija como **su** conjunto (`^SET_PATH\s*=.*<archivo>`) y si `app.py` importa su página. El conjunto del opioide no
aparece en ninguno de los tres sitios: `loaded_by: []`, `owned_by: []`, `page_in_app: []`.

**La procedencia se resuelve de cuatro maneras y nunca se adivina**: por el digesto del núcleo que el registro declara en
su procedencia (`PROVENANCE_CORE_DIGEST`), por la **declaración explícita** del bloque de sucesión, con su digesto
cotejado contra el linaje (`DECLARED_BY_THE_SUCCESSION_BLOCK`, `TD-2401`), por el nombre de la enmienda que el registro
escribe de sí mismo (`NAMED_IN_THE_RECORD`), o `NOT_DECLARED` / `SEVERAL_NAMED`, que no entran. La tercera vía existe
porque la representación viva del opioide **no** trae `clinical_core` en su procedencia y su bloque de diferencias
medidas cita el candidato del antecesor junto al suyo: el escaneo de nombres encontraba dos y el censo informaba
`SEVERAL_NAMED` de un registro que dice su candidato con todas las letras.

## 2. Quién entra, y por qué el paquete honesto es pequeño

Siete razones de rechazo, cada una medida sobre las 144 descripciones (una trayectoria puede caer en varias):

| razón | cuántas rechaza |
|---|---|
| `ANOTHER_CANDIDATE` | 98 |
| `ALREADY_HAS_A_ROUTE` | 91 |
| `THE_STORED_ITEM_IS_NOT_A_DRAWABLE_TRAJECTORY` | 88 |
| `A_SUPERSEDED_REPRESENTATION` | 63 |
| `ALREADY_CARRIES_A_HUMAN_VERDICT` | 31 |
| `NO_DECLARED_PROVENANCE` | 23 |
| `THE_CANDIDATE_IS_NOT_DECLARED` | 23 |

**126 rechazadas, 18 admitidas.** Las 18 son las del opioide **en su representación viva**, y son las únicas que cumplen
a la vez las condiciones que importan: selladas, con procedencia completa, **sin revisar**, **sin ruta**, no superadas y
con los campos que la revisión dibuja.

*[2026-12-31, `TD-2405`: la séptima razón, `THE_STORED_ITEM_IS_NOT_A_DRAWABLE_TRAJECTORY`, es la única que mira el ítem
y no el conjunto. El contrato de campos vivía sólo en `review.load`, que al encontrar un ítem incompleto lo informaba
como problema del paquete **entero** y dejaba la página sin abrir. Se notó al quedar admisible el sucesor del conjunto
multiescenario del tono, que guarda sus ítems con otra forma y no trae `series`, `room`, `consciousness`, `markers`,
`boundary`, `not_reached` ni `same_course_as`. No es una deselección: es el mismo contrato, aplicado una trayectoria a
la vez y con su motivo escrito en el registro.]*

**El candidato se deriva, no se elige.** Se prueba cada candidato presente y se cuenta cuántas admite:
`PHASE2_AMENDMENT_3` → **0**; `PHASE2_AMENDMENT_5` → **0** (su representación quedó superada);
`PHASE2_AMENDMENT_8` → **18**. Queda uno solo, y por medición.

Dicho sin adornos: **el paquete correcto es más pequeño de lo que parecía.** De 81 trayectorias vivas, 51 ya tienen por
dónde revisarse y 31 ya llevan un veredicto humano; lo que de verdad falta es una ruta para **18**. Un paquete honesto
de 18 vale más que uno grande que mezcle evidencia de dos candidatos.

## 3. Agrupadas por la decisión clínica que informan

No por etapa ni por familia. El puente entre una decisión del registro único y un rasgo **medible** de la trayectoria
está declarado en `trajectory_package/groups.py`, con las palabras del registro citadas y qué decidiría una revisión.

| decisión | clase en la reconciliación | trayectorias | qué rasgo pide |
|---|---|---|---|
| `M-4` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | **18** | lo pide el registro mismo (son estas 18) |
| `M-5` | `PENDIENTE_DE_VALIDACION_CLINICA` | **12** | un curso más allá del minuto 20 |
| `canales_consciencia` | `PENDIENTE_DE_VALIDACION_CLINICA` | **18** | dos lecturas de la consciencia que difieren |
| `C-D18` | `PENDIENTE_DE_VALIDACION_EDUCATIVA` | **18** | una diferencia de SpO₂ entre los dos motores |
| `C-D17` | `PENDIENTE_DE_VALIDACION_CLINICA` | **0** | control definitivo de la fuente |
| `C-D19` | `PENDIENTE_DE_VALIDACION_CLINICA` | **0** | un bloqueo de conducción |
| `C-D23` | `PENDIENTE_DE_VALIDACION_CLINICA` | **0** | un bloqueo de conducción |

Las tres con **0** se declaran con 0 y con la razón, en vez de esconderse: ninguna de las 18 lleva lo que esas
decisiones piden, así que **revisar este paquete no las informa**. Las clases salen de
`docs/PHASE10_RECONCILIACION_REGISTRO_UNICO.md` y se comprueban contra él.

De las **112** entradas del registro único, **13** piden explícitamente una revisión docente de trayectorias
(`M-4`, el tramo del aclaramiento de lactato, `TR-3`, `C-D12`, `C-D13`, `C-D14`, `GI-D3`, `GI-D5`, `C-D15`, `C-D17`,
`C-D18`, `C-D19`, `C-D23`); **5** de ellas están en el puente. Las otras **8** piden material que este paquete no
tiene: se nombran y no se fuerzan.

## 4. Lo que una revisión de este paquete **no** podría concluir

Esto importa más que el tamaño, y va **por trayectoria** dentro del registro sellado. Siete razones medidas; las 18
llevan al menos estas tres:

- **`THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST`** — las 18 se produjeron en una sesión de sombra que la
  compuerta de linaje abrió **rechazando** el núcleo activo (el propio registro lo dice: «*the live common core
  PHASE2_AMENDMENT_5 is not a certified member of the core lineage: CANDIDATE*»). Aceptarlas **no** dice que el linaje
  real las acepte. Que hoy `PHASE2_AMENDMENT_5` figure `CERTIFIED` en su registro de linaje y que la sesión se abriera
  con la compuerta rechazándolo son **las dos ciertas**, y es la segunda la que limita.
- **`NO_AUTHORITY_OWNS_THESE_VALUES`** — ninguna autoridad viva escribe estos valores: aceptarlos no los promueve.
- **`NEITHER_ENGINE_IS_A_REFERENCE_STANDARD`** — se ven dos lecturas por variable y ninguna es el estándar.
- **`SOME_OBSERVABLES_NEVER_MOVE`** — un observable que no se mueve en toda la trayectoria **no informa nada sobre su
  mecanismo**, y se nombra uno por uno.
- `A_STEP_OF_THE_PLAN_NEVER_HAPPENED`, `THIS_SCREEN_REPEATS_ANOTHER_COURSE` y
  `THE_CONTROL_STOPS_BEFORE_THE_TRAJECTORY_DOES` completan las siete.

Control positivo de la medición: una trayectoria inventada con núcleo certificado, ruta, nada quieto y nada sin
alcanzar declara **cero** razones (`test_d3`). Si no, la lista no diría nada.

## 5. Lo construido

| archivo | qué es |
|---|---|
| `trajectory_package/census.py` | el censo de `docs/revision/`: procedencia, observables, ruta y veredictos humanos |
| `trajectory_package/groups.py` | el puente declarado decisión → rasgo medible |
| `trajectory_package/index.py` | las reglas de admisión, las no-conclusiones y el armado del índice |
| `trajectory_package/review.py` | la revisión, sobre `faculty_trajectory_review` y `faculty_trajectory_rereview` |
| `trajectory_package/pin.py` | el digesto fijado, **fuera** de la huella del código generador |
| `trajectory_package/ui.py` | la página y la compuerta de once condiciones |
| `test_trajectory_package.py` | el constructor del registro y **67** guardas |
| `docs/revision/PHASE10_TRAJECTORY_REVIEW_PACKAGE_V1.json` | el registro sellado e indexado |

El paquete es un **directorio**, no un módulo raíz: el censo de módulos raíz sigue en **370**, sin moverse.

### La ruta, apagada por omisión

`app.py` gana **un** bloque de 7 líneas con el `import` **dentro** del `if`, igual que `MRS_CANDIDATE_LAB`. Con la
bandera ausente —todo despliegue ordinario, `demo-estable`, el primer piloto, cualquier prueba que no la nombre— es
**una consulta del entorno** y nada más. Las once condiciones de `trajectory_package.decide` fallan cerrado:
`process_flag`, `not_in_secrets`, `no_authority_flag`, `no_other_environment`, `no_pilot`,
`not_certification_preview`, `store`, `package`, `accounts`, `faculty_role`, `not_streamlit_cloud`. Ninguna bandera
sola la abre, y **ninguna bandera de autoridad puede estar nombrada en el proceso**.

### Lo que la revisión le muestra a la persona

El paciente primero: el cuadro clínico completo sobre un solo reloj, con cada intervención marcada; lo que se hizo
turno por turno; lo que la sala mostraba al lado; y las dos lecturas de la consciencia. Luego las **seis** preguntas a
ciegas —las cinco de siempre más `Q6`, la del significado del manejo, que es exactamente la que estas trayectorias
esperan—, el bloqueo irreversible, el juicio global y un solo envío. Al final, el resumen, las limitaciones y, por
trayectoria, lo que esa revisión no podría concluir.

Dos digestos por ítem, a propósito: `stored_item_digest` es el del ítem **tal como está sellado** y es el vínculo con
la trayectoria; `item_digest` es el de **lo que la persona ve**, que incluye `Q6`. El ítem sellado **no se modifica**.

## 6. Verificación

- `python3.11 run_regressions.py` → **56/56** activas, 10 retiradas.
- `test_trajectory_package.py` → **67** pruebas, verdes.
- Bloque de aislamiento y censo (`test_shadow_core_isolation.py`, `test_phase3_site_isolation.py`,
  `test_integration_cost.py`) → **55 pasaron, 5 omitidas**; las cinco omisiones son las que declaran que la compuerta
  de linaje rechaza `PHASE2_AMENDMENT_7` por `CANDIDATE`, que es su estado declarado y no un defecto.
- Bloque curricular y de traza (diez módulos) → **221** pruebas, verdes.
- **Control de inyección**: con `import clinical_core` inyectado en `submission_guard.py`, un módulo raíz de tiempo de
  ejecución, `test_shadow_core_isolation.py` da **3 fallas**; sin la inyección, **9 pasan**. La guarda muerde.
- **Texto visible del encuentro**: un encuentro completo conducido por `AppTest` sobre `app.py` —7 pantallas, 745
  líneas visibles— con la bandera apagada da **0 líneas distintas** respecto del árbol base `206a68d4`, y el **control
  del árbol base contra sí mismo** da también **0**: la diferencia medida no viene del mecanismo de medición.
- El índice histórico pasa de **158** a **159** entradas por **inserción textual mínima**: ningún byte de ninguna
  entrada ajena se reescribió, y `hr.index_problems()` devuelve `[]`.

## 7. Lo que sigue pendiente, y de quién es

1. **Nadie ha revisado nada.** El paquete existe y está probado; **ninguna persona docente ha abierto ninguna de las 18
   trayectorias**. Esto no cambia con empaquetar.
2. **Cablear la ruta a la pantalla de inicio es la decisión `M-4`**, del registro único, clasificada
   `PENDIENTE_DE_VALIDACION_EDUCATIVA`. Su reparo registrado es que «cablearlo cambia lo que se ve al iniciar sesión»;
   por eso **no** se añadió retención al lanzador docente y la ruta vive detrás de su propia bandera. Que el lanzador
   la ofrezca es decisión docente.
3. **Las 23 trayectorias sin procedencia declarada** (`PHASE3_FACULTY_TRAJECTORY_REVIEW_SET`,
   `PHASE3_JOINT_REGION_V1_CANDIDATE_REVIEW_SET`, `PHASE3_JOINT_REGION_V1_FACULTY_REREVIEW_SET`) **no pueden entrar en
   ningún paquete** mientras no declaren su candidato, y declararlo pide un sucesor: `TD-770`.
4. **Las 12 del `JOINT_REGION_V1_CANDIDATE` no tienen ruta ni procedencia ni veredicto**: hoy nada las puede revisar.
5. **Las 20 de la etapa 3B tienen ruta y ningún veredicto humano**: su revisión está abierta y es otra decisión.
6. El alcance de 20 minutos del control del opioide (`M-5`, `PENDIENTE_DE_VALIDACION_CLINICA`) alcanza a **12** de las
   18: las otras seis (F, G, H en los dos casos) se detienen en el minuto 20.
