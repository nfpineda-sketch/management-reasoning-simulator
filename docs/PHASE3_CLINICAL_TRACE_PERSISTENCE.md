# Contrato de persistencia del Management Trace determinista (propuesta)

**Fecha:** 2026-12-18 · **Rama:** `phase-3-runtime-integration` · **Decisiones:** FD-CT-13 (implementado) y la
**propuesta** de las §4–§6, que requiere decisión docente · **Deuda:** `TD-172`.

Qué autoriza este documento: nada. Las §1–§3 describen lo implementado y probado; las §4–§6 son una **propuesta**
que no se implementó. No se tocó fisiología, autoridad, parámetros, puntuación, el lector ni `clinical_core/`.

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

## 5. Qué requiere decisión docente

1. **Crear el almacenamiento** (una tabla por capa, o dos columnas en el intento): es un cambio de esquema y de
   migración, y no está autorizado.
2. **Dónde se escribe la representación**: al cerrar el encuentro (propuesta) o al primer acceso.
3. **Qué ve el residente** cuando hay dos lecturas: la de su encuentro, la del día, o ambas.
4. **Retención**: si las representaciones sucesoras se conservan indefinidamente.
5. **Si las interpretaciones se guardan**, dado que ningún marco curricular está aprobado todavía.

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

* `clinical_trace.representation` y `reads_the_same_events`, con sus pruebas (`test_e1`, `test_f1`, `test_f2`).
* El primer registro intacto y el sucesor nombrándolo, comprobado contra el índice sellado del repositorio.
* `test_phase3_historical_record_versioning.py` (28 pruebas) con el pin de entradas movido en este mismo cambio.
