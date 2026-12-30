# Fase 3 · Endurecimiento de la negativa curricular y medición del camino a un caso

**Fecha:** 2026-12-21 · **Rama:** `phase-3-curriculum-cases-2`, desde `281098f1d172608918b964235fc427fc4d89aeec`
(`phase-2-amendment-5-common-mechanisms`) · **Filas:** FD-CURR-01 a FD-CURR-05 · **Deuda:** `TD-195`, `TD-196`

Continúa el ciclo de `phase-3-curriculum-cases` (FD-SPEC-01 a 07, FD-GAP-01 a 06, FD-INT-01 a 03, FD-P3-320), que
puso el estado del documento **dentro** del documento y cerró la ruta de `curricular_program.framework_of`.

**Nada de esto aprueba un marco, habilita una capa, genera un caso ni cambia lo que ve el residente.** Ninguna
lectura curricular aparece en pantalla, el piloto con residentes sigue pospuesto y `COMMON_CORE_RUNTIME_AUTHORITY`
sigue en `False`. No se tocaron `clinical_core/`, el lector, los baselines, `validation/` ni ningún registro
sellado de `docs/revision/`.

## 1 · Lo que estaba abierto, medido sobre el código y no supuesto

FD-CT-21 declaró la línea: un programa **provisional** —aquel cuyo documento oficial no se ha obtenido ni
verificado— no puede usarse para leer la evidencia de ningún encuentro real, para nadie. FD-GAP-01 y FD-GAP-02
hicieron que el estado viajara **dentro** del marco en vez de en quien lo llama.

Ambas cerraron **una** ruta. Medidas el 2026-12-21 sobre el candidato `281098f`, otras tres llegaban a una traza
real y reportaban evidencia en **cada** criterio:

| # | Ruta | Por qué pasaba |
|---|---|---|
| 1 | `curricular_sources.framework_from_declaration` con un `source` que nombra un documento y no lo verifica | `curricular_view.interpret` rechaza **sólo** un `may_read_evidence: False` explícito, y la declaración no mencionaba la pregunta: su `source` salía con una sola clave, `approval` |
| 2 | `curricular_sources.framework_from_challenge` | legítima —es el currículo que este repositorio verificó— pero permitida **por omisión**, no por afirmar nada |
| 3 | `curricular_view.Framework(...)` construido a mano con un `source` con aspecto de documento | igual que 1: la pregunta sin responder no es una negativa |
| 4 | `curricular_program.propose` → `case_specification.completeness` → `case_pipeline.start` | la especificación llevaba los ocho `DOCUMENT_FIELDS` y **dejaba fuera el estado**; `verified_on` podía decir «not verified» y `verified_by` «nobody: this is the adaptability test, not a source», dos cadenas no vacías, y la completitud sólo comprobaba que el campo estuviera lleno |

La cuarta es la que cruza a la línea de casos: **el programa provisional de la prueba de adaptabilidad producía
una especificación `COMPLETE` y arrancaba una tubería de caso.**

## 2 · La reparación

**El estado de verificación viaja afirmativamente en toda declaración, y falla cerrado.**
`framework_from_declaration` resuelve el estado del documento (`document_state` en la declaración o en su
`source`), omitirlo es `NOT_VERIFIED`, y `may_read_evidence` se **computa** del estado en vez de tomarse de quien
escribió la declaración. Una declaración que afirma `VERIFIED` debe decir **quién** verificó y **cuándo**: una
verificación que nadie firmó ni fechó no es una verificación, que es lo que `curricular_program.declare_document`
ya exigía de un documento.

**El currículo propio del repositorio mide su estado en vez de afirmarlo.** `_measured_verification` lee
`competency_mapping.SOURCES` —los tres documentos y la fecha en que alguien los verificó— y el mapeo del reto, y
exige las dos cosas: que **todas** las fuentes lleven fecha de verificación y que ese reto **cite** al menos una
competencia de ellas. Si alguna deja de cumplirse, el estado cae solo a `NOT_VERIFIED` y ese marco deja de leer
evidencia: no conserva un sí viejo.

**La compuerta.** `curricular_sources.may_read_evidence(framework)` / `curricular_sources.read(trace, framework)`,
por la que pasa toda ruta de esta capa que toca un encuentro real, incluido `clinical_trace_store.interpret`, que
es donde la lectura de un encuentro real se vuelve evidencia persistida junto al intento. Ahí la negativa se
levanta **antes** de abrir la transacción que escribiría la fila.

**La especificación lleva su verificación.** `curricular_program.proposal_inputs` añade `document_state` y
`may_read_evidence` al documento de la especificación, y `case_specification.completeness` exige una verificación
**afirmativa**: cualquier otra forma de la respuesta —ausente, vacía, desconocida, `NOT_VERIFIED` o
`PROVISIONAL`— deja la especificación `INCOMPLETE`, y la tubería la rechaza nombrando el campo. La razón no es
nueva: la fila `document` de `case_specification.REQUIRED_FIELDS` ya decía que la revisión curricular «no puede
confirmar una competencia cuyo documento nadie verificó». Lo que faltaba era **exigirlo**.

### Lo que deliberadamente NO se tocó

`curricular_view.py`. Sus bytes están dentro de la huella del registro publicado del ejemplo
(`clinical_trace_example.generating_code`), así que añadir la comprobación **ahí** cambia el digesto de un registro
sellado, y un registro sellado no se reescribe (FD-RECORD-01). Se comprobó midiendo: con la comprobación dentro,
`record_digest` pasaba de `c7a69e65…` a `e5e2e43f…`. Se revirtió y la compuerta quedó fuera.

El residuo que eso deja está **medido, no declarado**: un marco construido a mano **y** leído llamando a
`curricular_view.interpret` directamente sigue bajo la regla vieja. Ninguna ruta del repositorio hace eso —la
comprobación de `test_n6` lo fija sobre el código del almacén— y cerrarlo exige un registro sucesor, que es una
decisión docente y arquitectónica que esta línea no toma: `TD-195`.

## 3 · Dos defectos de integridad de la máquina de estados de casos

**La revisión curricular no tenía el documento delante.** `case_pipeline.start` guardaba cinco claves de la
especificación y el documento no era una de ellas, justo el campo cuya exigencia se justifica porque esa revisión
lo consume. Ahora viaja con la tubería, y una prueba comprueba que **todo** campo que el informe de completitud
declara consumido por la revisión curricular es alcanzable desde la tubería.

**Una tubería podía llevarse de una especificación a otra entre dos pasos.** `start` registraba el digesto de la
especificación y nada volvía a mirarlo: la revisión curricular habría confirmado un conjunto de comportamientos y
la validación clínica habría validado la medicina de otra familia, con un historial de aspecto intacto.
`case_pipeline.verify(pipeline, specification)` lo mide y `advance(..., specification=…)` lo rechaza.

**`blocked_by` devolvía una lista vacía** al llegar al último estado, al lado de un `usable_with_residents` que
seguía en falso: las dos mitades de la respuesta estaban en sitios distintos y «nada bloquea» se podía leer como
«listo». Ahora la última entrada es `THE_PILOT_DECISION_WITH_RESIDENTS`, que **no** es un estado de la máquina y
no se consigue terminándola.

## 4 · El camino determinista a un caso, medido en las 132 combinaciones

`case_specification.coverage(program)` recorre **cada** competencia en el año de formación que el currículo le
asigna, en **cada** contexto clínico que el simulador modela, y reporta lo que recibiría cada una de las dos
validaciones. Sin modelo, sin azar y sin reloj: dos corridas dan los mismos bytes, y una prueba lo compara.

Medicina de Urgencia, al 2026-12-21:

| Medición | Valor |
|---|---|
| Combinaciones (11 competencias × 12 contextos) | **132** |
| Especificaciones construidas · completas · incompletas | **132 · 132 · 0** |
| Combinaciones que un caso existente podría satisfacer | **0** |
| Combinaciones que necesitan un caso que nadie ha escrito | **132** |
| Contextos cuya fisiología existe | **12 de 12** |
| Campos de un caso ejecutable que exigen autoría clínica | **12**, iguales en las 132 |
| Comportamientos declarados · vinculados · huecos | **33 · 29 · 4** (eran 33 · 23 · 10 al escribirse esta medición; `docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md` §3) |
| Digestos de especificación distintos | **132** (ninguna celda comparte uno) |

Los 12 campos de autoría clínica son una propiedad del **constructor**, leída de la firma real de
`clinical_cases._case` (15 argumentos obligatorios: 1 que la especificación suministra —la familia—, 2 que
restringe —el identificador y las acciones definitivas— y 12 que no deriva nadie). No cambian con la competencia
ni con el contexto.

### Hallazgo material: los dos vocabularios de oportunidad no se tocan

**Ningún caso del banco declara una oportunidad para ninguna de las once competencias de decisión.** El banco (31
casos) declara bajo sus propios códigos de objetivo —`C1`, `C3`, `C4`, `C14`, `F1`, `TD1`— y las competencias del
programa son los ids de reto del currículo (`R1-03` … `R3-01`); la intersección es **vacía**.

Como sólo una oportunidad **declarada** es lo que lee `observation_opportunities.resolve`, ninguna de las 132
combinaciones puede satisfacerse con lo que ya existe. **No es un defecto de ningún caso**: un caso que no declara
nada para una competencia de decisión puede ser un caso excelente. Declarar una oportunidad es una decisión
docente, caso por caso, y esta línea no toma ninguna. Queda como `TD-196`.

## 5 · Los cuatro huecos de Urgencia que siguen abiertos

Los cuatro están bloqueados por decisiones ya nombradas, y `test_curricular_gap_closure.py` (FD-GAP-04 a FD-GAP-06)
lo fija: los dos de reflexión (`R1-06·b1`, `R1-06·b2`) exigen una decisión docente sobre leer la reflexión, que hoy
**nunca** se lee como conducta; los dos de encuadre (`R1-07·b1`, `R2-03·b2`) exigen que el encuadre autorado
llegue al registro, lo que es una **versión nueva** del registro y un sucesor del ejemplo publicado.

**Ninguno se cierra sin una de esas decisiones**, y cerrarlos ensanchando una frase del léxico está prohibido por
construcción: toda frase añadida debe casar con **exactamente un** comportamiento del currículo, y una prueba lo
mide frase por frase.

## 6 · Lo que esta línea no hizo

Sin fisiología nueva, sin parámetro elegido ni calibrado, sin tocar `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad; **sin aprobar ningún
marco** —la lectura formativa y el instrumento de evaluación de competencia siguen siendo **dos** decisiones
distintas y ninguna está concedida—; **sin promover** Interna / Hospital Medicine, que sigue provisional y sin
poder leer la evidencia de ningún encuentro real; **sin generar ningún caso** ni llamar a ningún modelo; sin
lectura curricular en pantalla; sin cambiar la puntuación; sin iniciar el piloto; sin PR, merge ni despliegue.
