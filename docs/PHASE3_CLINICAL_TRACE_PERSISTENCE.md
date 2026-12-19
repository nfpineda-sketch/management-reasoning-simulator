# Contrato de persistencia del Management Trace determinista

**Fecha:** 2026-12-18 (propuesta) · **2026-12-19: IMPLEMENTADO** (FD-CT-17) · **Rama:**
`phase-3-runtime-integration` · **Decisiones:** FD-CT-13, FD-CT-16 (la propuesta) y FD-CT-17 (la implementación) ·
**Deuda:** `TD-172`, `TD-173`.

Qué autoriza este documento: nada. Las §1–§3 describen la base; las §4–§6 eran la propuesta y **hoy están
implementadas** tal como se describen, con la §4.4 nueva (qué se resolvió y qué sigue siendo política
institucional). No se tocó fisiología, autoridad, parámetros, puntuación, el lector ni `clinical_core/`.

---

## 1. La pregunta

Una modificación futura del código o del currículo **no debe alterar retroactivamente la evidencia de un encuentro
histórico**. Eso exige separar tres cosas que hoy se confunden con facilidad:

| Capa | Qué es | Cambia cuando… | Dónde vive hoy |
|---|---|---|---|
| **A · evidencia** | los eventos que el encuentro registró turno a turno (`management_trace_v1` + `phase0_v1`) | **nunca** después de cerrar el encuentro | dentro del intento (`payload.session.management_trace`), con la revisión del intento |
| **B · representación** | la lectura determinista de esos eventos (`clinical_management_trace_v1`) | cambia el **código** que la produce | **no se persiste**: se calcula al leer |
| **C · interpretación** | lo que un marco curricular lee en B (`curricular_view_v1`) | cambia el **currículo** | no se persiste: se calcula al leer |

La confusión peligrosa es tratar B como si fuera A. Si el registro determinista se guardara sin decir de qué
eventos salió ni qué código lo produjo, una versión nueva del lector lo reescribiría «en silencio» y el encuentro
histórico parecería haber dicho otra cosa.

## 2. Lo que ya está garantizado hoy (implementado y probado)

1. **A es inmutable por el contrato del intento.** Los eventos se guardan con el intento y su revisión; el
   encuentro cerrado no los reescribe.
2. **B es una función pura de A y del código.** Mismos eventos y mismo código → los mismos bytes
   (`clinical_trace.reproduces`). No hay estado oculto, no hay reloj, no hay IA.
3. **B dice de qué evidencia salió.** Desde FD-CT-13 el registro lleva `encounter.events_digest`, el digesto de
   los eventos que leyó, y `clinical_trace.representation(trace)` entrega la identidad completa de una
   representación: **qué leyó** (`events_digest`), **qué código la leyó** (`version`, `schema`) y **qué salió**
   (`trace_digest`). `reads_the_same_events(trace, events)` responde, sin ambigüedad, si un registro guardado
   corresponde a un encuentro guardado.
4. **Un código nuevo produce un SUCESOR, no una corrección.** Dos lecturas de los mismos eventos bajo códigos
   distintos comparten `events_digest` y difieren en `version` y `trace_digest`: pueden convivir, y la antigua no
   queda «mal». Hay una prueba que lo fija (`test_f1`).
5. **C nunca entra en B.** La interpretación nombra el `trace_digest` que leyó y el registro no lleva ningún
   criterio, ningún marco ni ninguna vista (`test_f2`). Un currículo que cambie mañana no puede cambiar lo que
   este encuentro registró.
6. **Un registro editado se detecta**: el sello `trace_digest` no recomputa y `curricular_view` se niega a leerlo.

## 3. Lo que **no** está garantizado hoy

**Nada de B ni de C se persiste.** Al abrir un encuentro histórico, la aplicación lo lee con el código del día.
Hoy eso es correcto y seguro —el registro dice de qué eventos salió y qué versión lo produjo—, pero tiene dos
consecuencias que conviene decidir antes de que haya encuentros históricos que importen:

* no queda constancia de **cómo se leyó ese encuentro cuando se revisó**: si una persona docente evaluó un
  objetivo mirando la lectura de diciembre, y en marzo el lector es otro, no hay forma de recuperar aquella;
* por lo mismo, **no hay a qué comparar**: la sucesión existe como mecanismo pero no se guarda ninguna serie.

## 4. La propuesta: dos registros escritos una sola vez

### 4.1 Representación almacenada (capa B)

Una fila por intento y por versión del lector, **escrita una sola vez** y nunca editada:

```
attempt_id        el intento al que pertenece
schema            "clinical_management_trace_v1"
version           la versión del lector que la produjo (hoy "CT-1")
events_digest     el digesto de los eventos que leyó      ← la liga con la capa A
trace_digest      el digesto del registro resultante
record            el registro completo, tal como se produjo
generated_at      cuándo se escribió
supersedes        {version, trace_digest} de la representación anterior del MISMO intento, o nulo
```

Invariantes:

1. **Escritura única.** Si ya existe una fila con el mismo `(attempt_id, version)`, no se reescribe: se compara.
   Si difiere, es un defecto, no una actualización (los mismos eventos y el mismo código dan los mismos bytes).
2. **Sucesión, no corrección.** Una versión nueva del lector escribe una fila **nueva** que nombra la anterior.
   Las anteriores se conservan.
3. **Ligada a su evidencia.** Al mostrar una representación junto a un encuentro se comprueba
   `reads_the_same_events`; si no corresponde, no se muestra: se informa.
4. **Cuándo se escribe.** Al finalizar el encuentro (cuando el intento queda `completed` con su reflexión
   bloqueada), no al abrir una pantalla: una lectura nunca escribe.

### 4.2 Interpretación almacenada (capa C)

Una fila por lectura curricular que alguien quiera conservar:

```
attempt_id        el intento
framework_id      el marco que la produjo
framework_source  el documento y su versión, tal como el marco los declara
trace_digest      la representación exacta que leyó       ← la liga con la capa B
view_digest       el digesto de la lectura
view              la lectura completa
generated_at      cuándo se escribió
```

Invariantes: escritura única; **nunca** se escribe dentro de la representación; y una lectura cuyo `trace_digest`
no exista como representación almacenada no se guarda. Una interpretación **no es una evaluación**: la evaluación
sigue siendo la rúbrica confirmada por una persona docente, que no cambia.

### 4.3 Regla de lectura

* Un encuentro **histórico** se muestra con la representación almacenada que corresponda a sus eventos.
* Si el lector del día es otro, su lectura se ofrece **además**, rotulada como sucesora, nunca en lugar de la
  anterior.
* Si no hay representación almacenada (todo lo anterior a esta decisión), se calcula al vuelo y se dice que se
  calculó con el lector del día.

## 4.4 Lo implementado (2026-12-19, FD-CT-17) y lo que sigue siendo política

**Implementado** en `clinical_trace_store.py`, con las dos tablas de §4.1 y §4.2 creadas como las crea cada store
de este repositorio (`schema_ready` / `mark_schema_ready`, `CREATE TABLE IF NOT EXISTS`):

| Decisión | Resuelta así, y por qué se pudo resolver sin política |
|---|---|
| **Escritura única e idempotencia** | `UNIQUE (attempt_id, version)`. Volver a pedirla devuelve la guardada; una segunda escritura que diera **otros** bytes bajo la misma versión se **rechaza** como el defecto que sería. Es una propiedad del lector, no una política |
| **Sucesión** | una versión nueva escribe una fila nueva que **nombra** la anterior (`supersedes`), y la anterior sigue legible byte por byte |
| **Dónde se escribe** | al cerrar el encuentro, donde la evidencia queda final (`curriculum_runtime.write_session` con `status == "completed"`), **best effort**: una lectura nunca escribe, y un almacén que no puede escribir **no impide** que el encuentro cierre |
| **Intentos incompletos** | un intento `active`, uno `abandoned` y uno con la reflexión sin bloquear **no** se representan, y el almacén dice por qué: su evidencia todavía no es final |
| **Encuentros sin decisiones** | tampoco: no hay nada que representar, y se dice así |
| **Registros históricos** | un intento anterior a este contrato no tiene representación; recibe la **primera** cuando alguien la pide, ligada a sus propios eventos, y **el intento no cambia** (misma revisión, mismo payload) |
| **Ligadura con la evidencia** | `for_this_encounter` sólo devuelve la representación cuyo `events_digest` es el de estos eventos. Y no puede romperse desde arriba: el propio almacén de intentos **rechaza** cambiar un encuentro cerrado |
| **Interpretaciones** | ligadas por `trace_digest` a una representación **almacenada**; sin ella no se guardan. Una versión distinta del mismo marco es otra fila, al lado |
| **Qué ve el residente** | la lectura **guardada con su encuentro**; si el código del día lee distinto, la nueva se ofrece **al lado**, rotulada, nunca en lugar de la anterior (en pantalla, con su propio aviso) |

**Sigue siendo política institucional, y no se implementó:**

1. **Retención.** Nada borra ni caduca. Una prueba lo exige sobre el propio código: no hay `DELETE`, ni `purge`,
   ni `prune`, ni `expire`. Cuánto tiempo se conservan las representaciones sucesoras y las interpretaciones es
   una decisión de la institución, no del simulador.
2. **Si las interpretaciones de marcos no aprobados deben guardarse**: el mecanismo existe y ninguna pantalla lo
   usa, porque ningún marco está aprobado.
3. **Exportación y portabilidad** de estas capas fuera de la aplicación.
4. **Quién puede pedir una representación** de un encuentro ajeno: hoy, quien ya puede abrir ese intento
   (residente dueño, docente, administración), igual que el resto de los artefactos del intento.

## 5. Qué requiere decisión docente

Resueltas por FD-CT-17 las cuatro primeras de la lista original; **sigue abierta** la retención (§4.4), y con ella
el resto de la política institucional de arriba.

## 6. Aclaración pedida: el ejemplo sellado

**La regeneración no sustituyó ningún registro previamente sellado.** Evidencia, verificable en el repositorio:

* `docs/revision/CLINICAL_MANAGEMENT_TRACE_EXAMPLE.json` se **agregó** en el commit `fc48e2e` de este mismo ciclo
  (`git log --diff-filter=A` devuelve ese único commit) y **no existía** en `a5d3702` ni en ningún commit anterior.
* Las regeneraciones ocurrieron **antes** de que el archivo existiera en la historia: eran de un artefacto de
  desarrollo en el árbol de trabajo, no de un registro publicado.
* Su provenance dice `supersedes: null`, que es lo correcto para una **primera** representación.

Lo que sí ocurrió **después** de publicarlo: el registro ganó el digesto de los eventos (FD-CT-13), y eso **no** se
editó en el sitio. Se publicó un **sucesor**,
`docs/revision/CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR.json`
(`CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_1`), que nombra al primero y lleva su digesto de archivo; el primero
sigue donde está, **byte por byte** (`git diff` sobre él es vacío), y una prueba exige ambas cosas. Es, además, el
primer ejercicio real del contrato de sucesión sobre esta capa.

---

## 7. Verificación de esta parte

`test_clinical_trace_store.py`, **12 pruebas**: escritura única e idempotente; una versión nueva escribe una
sucesora y **no toca** la anterior; los mismos eventos bajo la misma versión deben dar los mismos bytes o se
rechaza; un intento incompleto, uno abandonado y uno vacío no se representan y dicen por qué; una representación
de otra evidencia no se muestra para este encuentro, y el almacén de intentos **rechaza** cambiar un encuentro
cerrado; un encuentro histórico recibe su primera representación **sin cambiar el intento** (misma revisión); un
residente no alcanza el registro de otro; una interpretación exige su representación, se liga por digesto y es
idempotente; nunca entra en la representación; guardar cualquiera de las dos **no registra** evaluación ni
crédito; y la retención no está implementada, comprobado sobre el propio código.

Más: `test_clinical_trace_screens.py::test_r6` comprueba en la **pantalla real** que se muestra la lectura
guardada con el encuentro y que, cuando el código del día lee distinto, la nueva se ofrece al lado.

* `clinical_trace.representation` y `reads_the_same_events`, con sus pruebas (`test_e1`, `test_f1`, `test_f2`).
* El primer registro intacto y el sucesor nombrándolo, comprobado contra el índice sellado del repositorio.
* `test_phase3_historical_record_versioning.py` (28 pruebas) con el pin de entradas movido en este mismo cambio.
