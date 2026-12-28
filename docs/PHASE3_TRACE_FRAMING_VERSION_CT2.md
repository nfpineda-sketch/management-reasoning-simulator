# El encuadre del encuentro entra en el registro: la versión `CT-2`

**Fecha:** 2026-12-28 · **Arnés:** `test_trace_version_succession.py` (10 pruebas) más las reconciliadas ·
**Estado:** implementado y probado. **Sin fisiología, sin autoridad, sin validación clínica.**

El encargo pidió «una propuesta versionada para incorporar los campos de encuadre, respetando la inmutabilidad de los
registros históricos». Está implementada, y la mitad honesta de la frase es que **cerró sólo la mitad del problema**.

---

## 1 · Lo que entró

La **impresión de la entrega** —la frase que seis casos catalogados anexan a la presentación que el residente lee—
llega ahora al registro:

| | |
|---|---|
| dónde | `clinical_trace_view.clinical_context_of()` → `ct.read(..., context=...)` → `step.context.handover.interpretation` |
| de dónde sale | `encounter_framing.handover_impression_of(case_id)`, el texto del propio banco, **verbatim** |
| procedencia | **`AUTHORED`**, como la llegada: es del caso, no del residente |
| en pantalla | «Lo que otra persona entregó en la puerta: …», **antes** de lo que la persona dijo |
| casos con traspaso | **6 de 6** recuperados: `acs_54m_inferior`, `anaphylaxis_63m_betablocked`, `asthma_49m`, `bradycardia_ccb_68m`, `pneumonia_83m`, `pulmonary_embolism_33f` |
| un caso sin traspaso | queda en `UNKNOWN`, y eso **no** es una ausencia de desempeño |

**No hace falta retener nada durante el encuentro**, y está medido: el intento que llega a la capa de lectura ya viene
sin su contexto docente (`app._strip_private_review_data` lo quita) y el traspaso se recupera igual, porque el banco lo
indexa por caso y el intento guarda el caso.

## 2 · Lo que NO cerró, y por qué no se simula cerrado

`R1-07·b1` es «**Separates** the handover interpretation from the underlying observations». El traspaso entra como
**contexto** —material que el encuentro produjo— y **no** como evidencia:

```
bound: False · reads: [] · context: ['context.handover.interpretation'] · frases: ['handover']
```

Ligarlo como evidencia habría dado por observado un comportamiento desde una casilla donde el residente no dijo nada:
inferir evidencia donde no la hay. Lo que falta es **una casilla donde la persona diga qué hizo con el traspaso**, que
es un campo nuevo del encuentro y no otra versión del registro. El hueco lo dice con esas palabras.

Y el **contexto de caso reciente** (`R2-03·b2`) sigue abierto por una razón **distinta**: se indexa por sesgo cognitivo,
no por caso, así que leerlo después exigiría que el encuentro **retuviera** algo que hoy no retiene. Su declaración
decía «la misma versión que `R1-07·b1`, y nada menos»; eso quedó **corregido**: la versión llegó y lo dejó abierto.

## 3 · La inmutabilidad, medida

| | |
|---|---|
| las seis representaciones anteriores | **byte por byte**, cada una contra el `sha256` que el índice fija, y todas siguen diciendo `CT-1` |
| la nueva | `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_6`, **sellada e indexada**, que nombra a `SUCCESSOR_5` como antecesora |
| el índice | **153** entradas, `index_problems()` → `[]` |
| mismos eventos | el digesto de los eventos **no** cambia; el del registro **sí** |
| el almacén | `record()` abre **fila nueva** con `supersedes_version`, no tiene un solo `UPDATE`, y rehúsa con `CONFLICT` si alguien cambiara el contenido **sin** subir la versión |

Este ejemplo **no gana la frase** —su caso no es uno de los seis—, así que lo único que dice distinto es su propia
versión. El contrato pide un sucesor igual: una representación se liga a **su** lector.

## 4 · Un defecto previo que esto destapó

`test_curricular_gap_closure.py::test_h2` afirmaba que **ningún campo de un paso es una ruta de encuadre**. Es **falso**,
y lo era **antes de este cambio**: `context.handover.*` y `context.recent_cases` han sido siempre campos de un paso —la
ranura existía, vacía—. La prueba **fallaba igual en `fc4160e` y en `538ddc2`**, comprobado sobre árboles exportados de
cada commit con el intérprete de referencia. Quedó reescrita para decir lo que es cierto, protegiendo lo mismo.

---

## Lo que queda a decisión docente

1. **Una casilla donde el residente diga qué hizo con el traspaso** (cerraría la mitad de conducta de `R1-07·b1`).
2. **Que el encuentro retenga el contexto de caso reciente** donde el registro pueda leerlo después (`R2-03·b2`).
3. Si esa casilla debe existir, **dónde**, sin añadir un cuestionario redundante.

## Límites

La lectura curricular sigue **sin aparecer en ninguna pantalla** y ningún marco está aprobado. No se tocó
`clinical_core/`, el lector de órdenes, los baselines, `validation/`, las concesiones ni las instantáneas. **Ningún
registro sellado se reescribió.** `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, no hay validación clínica, nadie ha
revisado esto y el piloto sigue pospuesto.
