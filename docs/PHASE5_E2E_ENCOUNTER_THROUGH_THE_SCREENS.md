# Un encuentro completo de principio a fin, por las pantallas reales (2026-12-22)

Rama `phase-5-e2e`, desde `bb2490f`. Arnés `test_e2e_encounter_through_the_screens.py` (9 pruebas; 17 ejecuciones
con los dos motores). Deuda `TD-440` a `TD-444`. Filas `FD-E2E5-01` a `FD-E2E5-10` en el Decision File.

## 1 · Qué hueco llena

El punto 8 del mandato del 2026-12-22 pide «construir y verificar encuentros completos de principio a fin».
`test_competency_e2e_chain.py` (FD-E2E-01), `test_phase3_competency_e2e.py` y `test_runtime_authority_e2e.py` ya
cierran la cadena eslabón por eslabón sobre un encuentro real, con control negativo por eslabón. Pero el primero
dice de sí mismo, literal: **«Ninguna lectura llega a una pantalla»**. Nadie había comprobado que un residente
complete un encuentro **entero a través de las pantallas reales** y que el Management Trace determinista aparezca
después.

Este ciclo no agrega fisiología, no amplía autoridad y **no cambia lo que ve el residente**. Conduce la aplicación
publicada y mide.

## 2 · Qué se condujo, exactamente

`AppTest.from_file(app.py)` —la aplicación real— con una cuenta de residente sintética (año 3), el caso del banco
`gi_bleed_57m` fijado por `MRS_DEFAULT_VARIANT`, sin red (guarda de socket del `conftest.py`), sin clave de
despliegue y con `openai.OpenAI` sustituido por un constructor que levanta durante todo el módulo.

Lo **único** del camino que este arnés no ejercita de verdad es la elección curricular del reto: se sustituye
`curriculum_runtime.assign_challenge` por una función que devuelve siempre `R2-05`, el mismo patrón que
`test_encounter_screen.py`, para que dos corridas den el mismo encuentro. Ninguna aserción depende de ese valor,
sólo de que no cambie entre corridas (`TD-441`).

| paso | por dónde pasa de verdad | medido |
|---|---|---|
| 1 · la cuenta entra | `app.py` con el token de sesión de `AccountStore` | la página ofrece «Begin Encounter» y la base no tiene ningún intento |
| 2 · se abre el encuentro | `render_dashboard` → `start_encounter` → `create_attempt` | **1** fila en `mrs_attempts`, `active`, no sandbox |
| 2b · se reanuda al volver | sesión de navegador nueva → «Resume encounter» → `restore_attempt` | el **mismo** `attempt_id`, el mismo minuto, el mismo número de turnos, **1** fila |
| 3 · varias decisiones | `family_parser` → `order_pipeline` → `family_engine` | **3** decisiones: minutos 0, 5 y 15 |
| 3b · el razonamiento donde la página lo pide | las cuatro casillas de la orden retenida | la primera decisión con `slot_provenance = completed`; las otras dos `stated` |
| 4 · el encuentro se cierra | «Complete Encounter & Begin Review» y la revisión entera | **18** campos: 2 puntos × 4, 2 comparaciones × 2, 6 del plan |
| 5a · pantalla del residente | «My encounters», sección **1 · Management Trace** | el registro está, y **antes** de la sección 3 (rúbrica) |
| 5b · pantalla docente | «Resident activity and recorded evidence» → «Encounter record» → el intento | el **mismo** registro, con «Where each line of this record comes from» |
| 6 · ligado a su evidencia | `clinical_trace_store` | `events_digest` = el digesto de los eventos del intento; **1** fila, idempotente |

Costo medido: **157 s** las 9 pruebas sobre SQLite, **122 s** las 8 parametrizadas sobre PostgreSQL.

## 3 · Qué se comprobó que **no** pasa

* **Ningún puntaje antes de tiempo.** Ni la sala ni la página de la revisión ya completa dicen «Satisfactory»,
  «Needs improvement», «overall score», «percentile», «leaderboard» ni «ranked»; en «My encounters» la rúbrica dice
  «No confirmed rubric assessment yet» y las observaciones «No observation has been recorded for this encounter
  yet», **debajo** del registro.
* **Leer no escribe nada.** Tras abrir las dos pantallas, el registro del intento es **idéntico** byte a byte
  (estado, revisión y carga), los objetivos de progreso son idénticos, las representaciones siguen siendo **1** y
  las interpretaciones curriculares siguen siendo **0**.
* **Ningún valor `MODEL_DERIVED`.** `clinical_trace_view.PROFILE is ct.NO_PROFILE`, el perfil del registro es
  `NONE`, `expected_by_model` es `None` en las tres decisiones y ninguna de las dos pantallas dibuja «What the
  declared model represents for these actions».
* **Ninguna llamada de IA.** `openai.OpenAI` levanta durante todo el módulo, y una prueba de control positivo
  comprueba que de verdad levanta: sin ella, «ninguna ruta llamó a un modelo» sólo diría que el parche no se usó.

## 4 · Hallazgos materiales

### 4.1 · La segunda barrera de la reparación de hoy **no la alcanza la página** (`TD-440`)

La reparación del 2026-12-22 dejó dos barreras para el invariante «un residente, un encuentro abierto»: el índice
único parcial `mrs_active_resident_attempt` y la **negativa de `create_attempt` a elegir** cuando hay dos activos.
La segunda existe y la tienda la ejerce; **la página no pasa por ella**.

`curriculum_runtime.render_dashboard` elige el activo con

    active = next((a for a in own if a["status"] == "active"), None)

sobre `list_attempts`, que ordena por `updated_at DESC, a.id`, y lo reanuda con `restore_attempt` **sin llamar a
`create_attempt`**. `start_encounter` repite la misma comprobación antes de generar nada. Medido con mutaciones:

* quitar la rama de reanudación de `create_attempt` (`if activos: return activos[0]["id"]`) **no hace fallar
  ninguna** de las 9 pruebas;
* quitar la comprobación de la página (las **dos** apariciones de esa línea) hace fallar `e2` y `e4`.

Con dos activos —el estado que sólo alcanza una base a la que `store_integrity.enforce` dejó sin el índice— la
página reanuda **el más recientemente actualizado**, en silencio, que no es el que el criterio escrito de la tienda
(`created_at, id`) nombra primero. La tienda, al mismo tiempo, rehúsa: «Your account has more than one open
encounter, which should not be possible».

Dónde sí sirve la rama de `create_attempt`: en la ventana entre la lectura de `list_attempts` de `start_encounter`
y la escritura, que incluye la generación del encuentro. Es una barrera de **concurrencia**, no el camino de la
reanudación de todos los días.

**No se reparó.** Cambiarlo altera lo que ve el residente en un estado que no debería existir, y este encargo es de
verificación. Queda a decisión docente.

### 4.2 · La primera barrera no es opcional (resultado, no deuda)

Quitar `mrs_active_resident_attempt` de `store_integrity.UNIQUE_KEYS` **no es una mutación aplicable**: la tienda
deja de abrir (`KeyError` en `store_integrity.py:42`, desde `AccountStore._initialize`), porque `_initialize` pide
esa clave por nombre. En una base nueva el segundo intento activo de un residente **no se puede escribir**, y el
arnés lo comprueba intentándolo.

### 4.3 · El registro aparece después de la **reflexión**, no después del encuentro (`TD-442`)

`clinical_trace_store._finalized` exige `status == "completed"` **y** `review_completed is True`, y el estado
`completed` sólo lo escribe `write_session` cuando `review_completed` es cierto. Son **18** campos en cuatro pasos.
Un encuentro jugado y cerrado cuya reflexión queda a medias —o que termina por «End this attempt without completing
review»— **no deja registro en «My encounters»**: la página del residente no lo lista, porque sólo lista los
completados.

### 4.4 · Si la representación no se guarda al cerrar, nada lo dice (`TD-443`)

`curriculum_runtime._keep_representation` es *best effort* a propósito (FD-CT-17): una lectura nunca es la
evidencia, así que una tienda que no puede escribirla no detiene el cierre. Medido: con `_keep_representation`
convertida en un `return`, la pantalla del residente **sigue mostrando el registro** —leído en vivo— y `e6` pasa;
fallan `e5`, `e7` y `e8`, que miran el almacén. La única señal en pantalla es la **ausencia** de la frase «This is
the record kept with the encounter when it closed», y nada dice que debería estar.

### 4.5 · `MODEL_DERIVED` no es una cadena que la pantalla escriba (`TD-444`)

Buscar `MODEL_DERIVED` en el texto de la pantalla no es una guarda: `clinical_trace_view` no escribe esa palabra en
ningún caso. La guarda real son tres cosas que sí cambian: `PROFILE is ct.NO_PROFILE`, `expected_by_model` en
`None`, y la sección docente «What the declared model represents for these actions». Medido: con la aplicación
leyendo con el perfil de `clinical_trace_example`, fallan `e6` y `e7`; la cadena sola no habría visto nada.

## 5 · La mordida, una por una

Once mutaciones del código de producción, aplicadas y revertidas una por una. «Atrapada por» es la prueba que falla.

| mutación | atrapada por |
|---|---|
| M1 · `create_attempt` deja de reanudar | **ninguna** (§4.1) |
| M2 · la página deja de reanudar (las dos apariciones) | `e2`, `e4` |
| M3 · sin la clave única parcial | no aplicable: la tienda no abre (§4.2) |
| M4 · `create_attempt` elige en silencio con dos activos | `e4` |
| M5 · no se guarda la representación al cerrar | `e5`, `e7`, `e8` |
| M6 · la pantalla del residente pierde el registro | `e6`, `e8` |
| M7 · la pantalla docente pierde el registro | `e7` |
| M8 · la aplicación lee con un perfil declarado | `e6`, `e7` |
| M9 · la escritura deja de ser idempotente | `e8` |
| M10 · el enlace con la evidencia se ignora | `e8` |
| M11 · una ruta del registro construye un cliente de modelo | `e6`, `e7` |

## 6 · Qué NO se hizo

Sin fisiología nueva; sin tocar `clinical_core/`, el lector, `family_parser.py`, `active_order_context.py`,
`validation/`, los baselines, los registros sellados, las concesiones ni las instantáneas; sin cambiar lo que ve el
residente; `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`; sin puntaje global, ranking ni tabla de posiciones;
sin IA; sin despliegue a residentes; sin iniciar el piloto; sin validación clínica ni educativa; sin datos reales ni
nombres de médicos; sin gastos.
