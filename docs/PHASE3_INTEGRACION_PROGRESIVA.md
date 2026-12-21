# Integración progresiva en el simulador: el mapa

**Fecha:** 2026-12-21 · **Rama:** `phase-3-curriculum-cases` · **Base:** `966d50a` · **Deuda:** `TD-190`.

**Qué autoriza este documento: nada.** Es un mapa del terreno, no una autorización ni un plan aprobado. Ningún
marco curricular queda aprobado, ninguna capa queda habilitada, el piloto con residentes sigue **pospuesto** y
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. El orden de la §5 es una lectura del riesgo, no una decisión
tomada.

**Por qué existe.** Hay siete capas construidas en seis ciclos, y la pregunta «¿qué de esto está enchufado?» se
contestaba leyendo siete documentos y creyéndoles. Aquí la respuesta está **medida**: qué módulo importa a qué
módulo, qué pantalla llama a qué función y en qué línea. Donde no se pudo medir, se dice.

---

## 1. Los seis estados, que no son una escala

Son **seis preguntas distintas** sobre la misma capa, y ninguna implica la siguiente. Una capa puede estar
integrada y no validada clínicamente; puede estar certificada y no integrada. Decir «listo» sin decir **en cuál de
los seis** es lo que este documento existe para evitar.

| Estado | Qué afirma | Quién lo responde | Cómo se comprueba aquí |
|---|---|---|---|
| **implementado** | el código existe y corre | nadie: se lee | el módulo está en el repositorio |
| **verificado experimentalmente** | pruebas enfocadas pasan sobre él | nadie: se mide | conteo de pruebas por archivo, en esta corrida |
| **certificado técnicamente** | entra en la compuerta de certificación del candidato inmutable | la corrida de certificación | si el archivo de prueba lo ejercita la suite completa del candidato |
| **integrado** | una **pantalla real** lo llama | nadie: se mide | `import` + llamada, con módulo y línea |
| **validado clínicamente** | la medicina que produce es correcta | una persona clínica | revisión docente registrada |
| **validado educativamente** | enseña lo que dice enseñar | una persona docente, con residentes | piloto; hoy **ninguna** capa lo tiene |

**Ninguna capa de este mapa está validada educativamente.** Eso exige el piloto, que está pospuesto. Y ninguna de
las capas curriculares está validada clínicamente, porque no produce medicina: produce lecturas.

## 2. Las capas, medidas

| # | Capa | Módulos | Implementado | Verificado (pruebas) | Integrado — **medido** | Validado clínicamente |
|---|---|---|---|---|---|---|
| 1 | **Registro determinista** del encuentro | `clinical_trace.py` | sí | **38** (`test_clinical_trace.py`) | **sí**: `resident_pages.py:189-190` y `progress_portal.py:170-171`, por `clinical_trace_view.render` | n/a (no produce medicina) |
| 2 | **Presentación** del registro en forma clínica | `clinical_trace_view.py` | sí | **9** (`test_clinical_trace_screens.py`) | **sí**: las dos mismas pantallas; lee con `NO_PROFILE` y no muestra ningún valor `MODEL_DERIVED` | n/a |
| 3 | **Persistencia** de la representación (capas A y B) | `clinical_trace_store.py` | sí | **12** (`test_clinical_trace_store.py`) | **sí, *best effort***: la escribe `curriculum_runtime._keep_representation` (línea 119, sólo con `status == "completed"`) y la lee `clinical_trace_view._kept` | n/a |
| 4 | **Persistencia de la interpretación** (capa C) | `clinical_trace_store.interpret` | sí | cubierta por `test_clinical_trace_store.py` (s8, s9) | **no**: su único llamador fuera de las pruebas es el propio almacén (`clinical_trace_store.py:229`). **Ninguna pantalla la invoca** | n/a |
| 5 | **Lectura curricular** | `curricular_view.py`, `curricular_sources.py`, `curricular_behaviors.py`, `curricular_registry.py`, `curricular_program.py` | sí | **32** (6 + 6 + 8 + 7, más 5 de separación de actores); `test_curricular_gap_closure.py` (4) cubre esta capa y la 6 juntas | **no**. `curricular_view` tiene **un** importador fuera de la capa y de las pruebas: `clinical_trace_store.py:218`, y ese `import` es **perezoso, dentro de `interpret`**, que no tiene llamador de pantalla — así que una pantalla ni siquiera lo carga. Los otros cuatro no los importa nada fuera de la capa. **Ninguna lectura curricular aparece en ninguna pantalla** | n/a |
| 6 | **Encuadre que el encuentro entrega** | `encounter_framing.py` | sí | **5** (`test_encounter_framing.py`) | **no**: sólo lo importan `curricular_program` y `curricular_behaviors` | n/a |
| 7 | **Generación de casos por competencia** | `curricular_program.propose`, `case_specification.py`, `case_pipeline.py` | sí, **hasta la especificación** | **11** (5 de la cadena más 6 de la completitud) | **no**: `case_pipeline` y `case_specification` no tienen **ningún** llamador fuera de las pruebas | n/a: no hay caso que validar |
| 8 | **Traza de manejo de GI** (desarrollo) | `development_trajectory.py`, el paquete de la etapa 3B | sí | las de la etapa 3B | **no**: `development_trajectory` no lo importa ningún módulo fuera de las pruebas | ratificada **para desarrollo**, no clínicamente |
| 9 | **Piloto controlado de GI** | `gi_pilot.py`, `gi_pilot_ui.py` | sí | las del piloto | **sí, apagado por omisión**: `app.py:109`, sólo con `MRS_PHASE3_GI_PILOT` puesto; fuera de eso el bloque entero es un no-op | **el piloto real no se inició** |

**Cómo leer la columna «integrado».** Dice si una pantalla real lo llama, nada más. La capa 3 está integrada y
escribe *best effort*: si el almacén no puede escribir, el encuentro cierra igual y la pantalla queda como antes de
que ese contrato existiera. La capa 9 está integrada **y apagada**: estar cableado detrás de una bandera apagada no
es estar en uso.

**Sobre «certificado técnicamente».** El registro de las regresiones (`run_regressions.py`) **no incluye** ninguna
prueba de estas capas: son `regression_*.py`, otra familia. Lo que las cubre es la suite de pytest del candidato,
y por eso en la tabla la columna que se mide es «verificado». Decir que estas capas están «certificadas» porque la
corrida de certificación del candidato pasó sería decir más de lo que esa corrida comprueba.

## 3. Qué decisión concreta falta para enchufar cada capa

No «qué más habría que programar»: **qué decisión**, de quién, y qué queda bloqueado hasta que exista.

| Capa | La decisión que falta | De quién | Qué desbloquea |
|---|---|---|---|
| 4 · interpretación persistida | **ninguna lectura curricular se muestra**, así que no hay qué persistir todavía. La decisión es la de la capa 5, y ésta la sigue | — | nada por sí sola |
| 5 · lectura curricular | **aprobar un marco**. Hoy todo marco es `NOT_APPROVED_FOR_ASSESSMENT`, y la aprobación son **dos** decisiones distintas, no una: `APPROVED_AS_A_FORMATIVE_READING_FRAMEWORK` (puede leerse al lado del encuentro) y `APPROVED_AS_AN_INSTRUMENT_OF_COMPETENCE_ASSESSMENT` (puede participar en decidir que una competencia se demostró). **La segunda no se sigue de la primera** | persona docente | que la lectura de Urgencia aparezca en la pantalla docente |
| 6 · encuadre | una **versión nueva del registro** (`clinical_trace.VERSION`, hoy `CT-1`) y un **registro sucesor** del ejemplo publicado | docente y arquitectónica | cerrar los dos huecos `GAP_AUTHORED_FRAMING` (§4) |
| 7 · generación | **autorizar el paso de generación**, que usa un modelo de lenguaje, y decidir qué entra en su prompt y dónde se guarda el borrador | docente | pasar de `SPECIFIED_FROM_A_COMPETENCY` a `DRAFTED_BY_THE_SEPARATE_GENERATION_STEP` |
| 8 · traza de manejo | **cablearla a una pantalla**, que es la decisión que `TD-171` dejó abierta | docente y arquitectónica | que la traza de los diez caminos se vea fuera de las pruebas |
| 9 · piloto | **iniciar el piloto**, pospuesto por FD-MANDATE-01, y antes resolver `TD-168` | docente | uso con residentes |

Y una que atraviesa todo: **la política de retención** de las tres capas persistidas sigue pendiente por indicación
expresa (`docs/PHASE3_CLINICAL_TRACE_PERSISTENCE.md`), y no es una decisión de arquitectura sino institucional.

## 4. Lo que este ciclo midió y cambió

**El agujero de la negativa provisional, hallado y reparado.** La regla «un marco provisional no puede leer
evidencia real» dependía de `document_state`, y **sólo `curricular_registry` lo ponía**. Un programa declarado
derecho por `curricular_program` —con `verified_by` diciendo literalmente «nobody has verified this»— no llevaba
estado, `framework_of` no emitía `may_read_evidence`, y `curricular_view.interpret`, que rechaza sólo un `False`
explícito, **leía un encuentro real contra un currículo que nadie verificó**. Medido antes de repararlo. Ahora el
estado se declara **con el documento**, su valor por omisión es `NOT_VERIFIED`, el programa lo hereda y
`framework_of` emite siempre la respuesta: la negativa viaja **dentro** del marco y no en el llamador
(`test_curricular_gap_closure.py::test_h4`).

**La especificación de caso ya tiene una definición de «completa».** Hasta hoy `case_pipeline.start` exigía el
esquema y un comportamiento: un diccionario con esas dos claves entraba y viajaba al último estado, y una revisión
curricular habría tenido que confirmar comportamientos sin ver la competencia, el documento ni la oportunidad.
`case_specification.completeness` dice qué campos exige y **qué paso posterior consume cada uno**, y `start`
rechaza la incompleta nombrando lo que falta (§6 de `docs/PHASE3_CASE_GENERATION_PROCESS.md`).

**Los cuatro huecos de Urgencia no se cierran con lo que existe.** Son **4**, no 8 —la consolidación anterior cerró
cuatro—, y el costo de los dos de encuadre está medido en tres patas independientes: la aplicación nunca llena el
`arrival` que el registro reserva (su única lectura real, `clinical_trace_view.trace_of`, no lo pasa); ninguno de
los 32 campos de paso es una ruta de encuadre; y un criterio que nombre una **se rechaza al declararse**. Por eso lo
que falta es una versión nueva del registro, no un vínculo más.

## 5. El orden que sugiere el riesgo

Una lectura, no una decisión. El criterio es **cuánto cuesta deshacerlo** si resulta equivocado.

1. **Nada que escriba en pantalla** antes de aprobar un marco. Mostrar una lectura curricular sin marco aprobado
   convierte una lectura en un juicio sin que nadie lo haya decidido, y lo que un residente ya vio no se deshace.
2. **La aprobación formativa antes que la de evaluación**, y nunca las dos en la misma decisión. La primera es
   reversible —se deja de mostrar—; la segunda entra en el expediente de alguien.
3. **La versión nueva del registro antes que el encuadre en pantalla.** Un registro sucesor es barato y auditable;
   mostrar un encuadre que el registro no lleva obliga a inventar la procedencia, que es justo lo que el registro
   existe para no hacer.
4. **La generación de casos al final.** Es la única capa que usa un modelo de lenguaje, la única cuyo producto
   necesita validación clínica antes de existir, y la única cuyo error no lo ve nadie hasta que un residente
   trabaja sobre un caso mal escrito.
5. **El piloto después de todo lo anterior**, y después de `TD-168`.

**Lo que este orden no dice:** no dice que haya que hacer los cinco, ni cuándo, ni que el quinto sea deseable. Dice
en qué orden hacerlos haría menos daño si alguno sale mal.

## 6. Lo que este mapa no hace

- No aprueba ningún marco, no habilita ninguna capa y no inicia ningún piloto.
- No cambia lo que ve el residente hoy: ninguna de las capas 4 a 8 toca una pantalla.
- No toca fisiología, el lector, `clinical_core/`, las concesiones, las instantáneas ni ninguna autoridad.
- No convierte un conteo de pruebas en una garantía clínica: la columna «verificado» mide pruebas, no medicina.
