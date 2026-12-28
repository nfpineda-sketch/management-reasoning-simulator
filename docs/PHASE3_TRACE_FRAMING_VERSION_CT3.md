# El segundo hueco del encuadre: la versión `CT-3`

*2026-12-28 · `clinical_trace.VERSION = "CT-3"` · sucesor `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_7`*

El mandato pide «desarrollar las dos capacidades restantes del encuadre, respetando el versionado y distinguiendo
contexto de evidencia de conducta». Esto hace la mitad que se podía hacer **sin añadir nada al encuentro**, y mide por
qué.

---

## 1 · La razón declarada del hueco era falsa

`R2-03·b2` declaraba, hasta hoy:

> «this context is indexed by cognitive bias, and the attempt that reaches the reading layer has had its teaching
> context stripped. Reading it later would need the encounter to **RETAIN** something it does not retain today.»

**Medido, eso es falso.** El sesgo no indexa el contexto: lo declara el **desafío**, y el `challenge_id` es
exactamente uno de los cuatro identificadores que el intento ya guarda (`clinical_trace_view.identifiers_of`). La
cadena está completa y es determinista:

```
challenge_id  →  cognitive_catalog.BIAS_CHALLENGES[challenge_id]["bias_id"]
              →  cognitive_catalog.BIAS_CONTEXTS[bias_id]["prime_text"]
```

Es **la misma forma** que el traspaso, no un hueco distinto: aquél se recupera del `case_id`, éste del
`challenge_id`. No hace falta retener nada.

Es el **segundo** hueco declarado cuyo motivo se cae al medirlo, después del que encontré ayer en
`test_curricular_gap_closure.py::test_h2`. Las dos veces el error tenía la misma forma: una afirmación sobre lo que el
registro **no podía** llevar, escrita sin comprobarla.

---

## 2 · Qué se midió del catálogo

| | |
|---|---|
| entradas de `BIAS_CONTEXTS` | **1** (`availability`) |
| desafíos con texto de cebado | **1** — `R2-03` |
| desafíos con sesgo pero sin texto | **7** (`R1-05`, `R1-06`, `R1-07`, `R2-02`, `R2-04`, `R2-05`, `R3-01`) |
| desafíos sin sesgo | 0 |

Es decir: el material existe para **exactamente un** desafío, y es justo aquel cuyo comportamiento `R2-03·b2` lo
nombra.

---

## 3 · Qué cerró, y qué no

**Cerró la mitad material.** La frase del turno simulado llega al registro con procedencia `AUTHORED`, por
`encounter_framing.recent_case_context_of` y `clinical_trace_view.clinical_context_of`, y la pantalla la muestra al
lado del traspaso («Antes, en este turno simulado: …»).

**No cerró la mitad de conducta**, y el hueco lo dice: la ruta es **contexto** —lo que el encuentro *ofreció*— y el
comportamiento pregunta si el residente lo **sopesó**, que es su propia conducta. Medido, `R2-03·b2` queda:

```
bound: False · reads: [] · context: ['context.recent_cases'] · matched_phrases: ['recent-case context']
```

**Las palabras del léxico son las del propio currículo** (`ELEMENT_WORDS[RECENT_CASE_CONTEXT]`), no palabras sueltas.
Eso importa: `_match` casa por **cualquiera** de las palabras de una entrada, así que una entrada como
`("recent", "shift")` habría ligado medio currículo. Con las frases correctas alcanza **exactamente un**
comportamiento, medido.

---

## 4 · El defecto que esto destapó

`curricular_gap_kind.classify` leía **toda** ruta casada como un vínculo, incluidas las de contexto. Desde `CT-2` eso
está mal por la distinción que el propio ciclo estableció: un comportamiento cuya única coincidencia es una ruta de
contexto **sigue siendo un hueco**. Sin reparar esto, `CT-2` y `CT-3` habrían hecho **desaparecer del censo** los dos
huecos reales del simulador —el traspaso y el contexto de caso reciente—, que es lo contrario de lo que querían.

Reparado leyendo lo mismo que `bindings_of`: el contexto no liga. Evidencia de que la reparación es exacta: el censo
vuelve a dar **4 / 2 / 2** —los mismos números que el árbol anterior a `CT-2`— y los dos huecos de mecanismo vuelven a
ser `handover` y `recent-case`.

---

## 5 · El versionado

`CT-3` es una **versión nueva** y un **registro sucesor**, nunca una corrección: las siete representaciones anteriores
siguen byte por byte, cada una diciendo la versión con la que nació (seis `CT-1`, una `CT-2`), y el índice histórico
pasó de 153 a **154** entradas con `index_problems() == []`.

---

## Lo que queda a decisión docente

Las **dos** mitades de conducta, que ahora cuestan exactamente lo mismo y son **un** campo cada una:

1. Un lugar donde el residente diga **qué hizo con el traspaso** (`R1-07·b1`).
2. Un lugar donde diga **qué hizo con esa exposición** (`R2-03·b2`).

Ninguna se toma aquí: añadir un campo al encuentro es decisión docente y arquitectónica. Y conviene decidirlas juntas,
porque son la misma pregunta dos veces.
