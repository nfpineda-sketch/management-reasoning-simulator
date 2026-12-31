# Fase 13 · Las capturas del encuentro llegan al registro, y la reevaluación deja de bastar

**Fecha:** 2026-12-30 · **Lector:** `CT-5` · **Capa de análisis:** `CB-1`

Dos reparaciones de una misma raíz: el registro determinista **no leía** lo que el residente escribía en las tres casillas del encuentro, y el currículo contaba como evidencia de comprensión causal unos campos que sólo muestran qué se vuelve a mirar y cuándo. Ninguna de las dos añade una casilla, una pregunta ni un cuestionario: la primera **lee** lo que ya se escribía y la segunda **deriva** una regla que ya estaba dicha en la documentación de la función que la aplica.

## 1 · ANTES y DESPUÉS de las tres capturas

| captura | de dónde sale | ANTES (docs/PHASE12_CURRICULAR_RECONCILIATION.md §5 (TD-837), medido el 2026-12-30 sobre CT-4) | DESPUÉS |
|---|---|---|---|
| `observed_by_resident` | el evento del turno (`retrospective_capture.words`) | no llegaba | la ranura existe y lleva las palabras del residente; un marco puede nombrarla |
| `non_intervention` | el evento del turno (`non_intervention_capture.words`) | no llegaba | la ranura existe y lleva las palabras del residente; un marco puede nombrarla |
| `framing_use.handover_impression` | el estado del encuentro (`framing_capture.words`) | no llegaba | la ranura existe y lleva las palabras del residente; un marco puede nombrarla |
| `framing_use.recent_case_context` | el estado del encuentro (`framing_capture.words`) | no llegaba | la ranura existe, y las palabras llegan por el puente de la pantalla (abajo); un marco puede nombrarla |

De extremo a extremo, por la pantalla real (`clinical_trace_view.trace_of (lo que llama la pantalla)`) y con las tres compuertas encendidas en el arnés, las tres frases centinela caen **cada una en su ranura** —`framing`, `non_intervention`, `retrospective`—, el minuto en que se escribió **viaja con ellas** (`written_at_min == 15`, y la respuesta de encuadre se reconoce como escrita **después** de la primera decisión: `True`), y lo que la pantalla lee no lleva ningún valor derivado del modelo (`model_derived_values_in_what_the_screen_reads == 0`). El control: la lectura que hace el propio simulador **no** lleva palabras de nadie (`True`).

Un marco curricular puede **nombrar** estas ranuras (`curricular_view.READABLE`), y cuatro rutas de las capturas quedaron **fuera** a propósito (`NOT_EVIDENCE_OF_ANYONE`): el texto de la pregunta de dos de ellas, la leyenda fija de lo que la casilla de no-intervención no significa, y el campo que dice qué lectura ajena sustituye la retrospectiva. Un criterio que nombrara una de esas cuatro quedaría observado por una constante que siempre está, que es la degeneración que `TD-250` prohíbe. Que una ranura esté disponible **no** declara ninguna oportunidad ni liga nada: el léxico compartido no ganó ni una entrada, y declarar una para «lo que dijo que vio» es una decisión docente.

## 2 · Qué gana la pantalla, y qué no

Con las compuertas apagadas la pantalla escribe **11** de estas líneas: lo que ve el residente **no cambia**. Con una captura escrita escribe **14**, y son las de sus propias palabras. Ninguna de las nuevas dice que la casilla quedara vacía (`no_line_says_the_box_was_empty == True`): una ausencia no debe parecerse a una omisión.

## 3 · La reevaluación deja de bastar para la comprensión causal

El mandato del 2026-12-30 dice que «registrar una decisión o una reevaluación no demuestra que el residente comprende sus consecuencias». Estaba implementado para las órdenes y la priorización, y **no** para la reevaluación. Se aplicó **derivando** la regla de las propias declaraciones del repositorio —es débil para razonamiento todo campo de una clase que no exige razonamiento— en vez de añadir dos nombres a una lista escrita a mano.

| | ANTES | DESPUÉS |
|---|---|---|
| comportamientos vinculados | 30 | 29 |
| huecos declarados | 3 | 4 |

**Los huecos suben de 3 a 4**, y se dice así: es la única dirección en la que esta regla puede mover el conteo, y el mandato prohíbe inflar la cobertura. El comportamiento que se movió es `R3-01·b2`, y se movió por la razón que la regla mide y no por una lista: sus únicos campos requeridos eran `reassessment.resident`, `reassessment.timing`, y lo que pretende observar incluye CAUSAL_REASONING.

Lo que **no** hace: no retira la evidencia de un comportamiento que pretende sólo reevaluación. La casilla de la reevaluación sigue siendo la evidencia de su clase; lo que no es, es evidencia de haber comprendido la consecuencia.

## 4 · Lo que queda abierto

* **`TD-842` · RESUELTA el 2026-12-31** (`FD-EVIDENCE-01`). Era esto: `curricular_linkage.link()` informaba el comportamiento movido como vinculado y como alcanzando el registro, porque llegaba por una **segunda ruta** —una capacidad declarada— que no pasaba por `requirement_of`. La persona docente resolvió a favor del criterio más riguroso, de modo que esa ruta pasa ahora por la misma regla: `linked` y `reaching_the_record` bajaron de 30 a 29 y se igualaron con `through_the_record`. La cobertura bajó al hacerlo, que es lo que la decisión acepta. Ver `docs/PHASE14_CURRICULAR_EVIDENCE_CLASS.md`.

* **`non_intervention_capture` no está cableada a ninguna pantalla.** El lector existe y la ranura del registro también; la casilla, no. Cablearla pondría una casilla nueva en el encuentro, que es exactamente lo que el mandato acota: queda declarada y sin hacer.

* **La regla conjuntiva de `TD-250`** sigue medida y sin adoptar; su alcance bajó de 12 a 10 comportamientos al pasar los dos campos de la reevaluación a corroborantes.

* **Asimetría declarada**, no un olvido: `framing_use.*.answers` es también el texto de una pregunta y **sigue disponible**, porque entró con `CT-4` y retirarla cambiaría un conteo ya publicado por un criterio y no por un defecto. Ninguna entrada del léxico la nombra. Unificarlo es decisión docente.

---

**Lo que este documento no es.** Ni una aprobación de marco, ni una concesión de etapa, ni una lectura curricular de nadie, ni un puntaje, ni una validación clínica o educativa. Las seis etapas siguen `NOT_GRANTED` y la sexta explícitamente no concedida. Ninguna de las tres casillas se abrió: las tres compuertas siguen **apagadas por omisión** y, con ellas apagadas, lo que ve el residente **no cambia**.
