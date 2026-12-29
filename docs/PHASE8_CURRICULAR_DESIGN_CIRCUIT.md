# El circuito de diseño: del documento curricular al caso, y la compuerta que no deja inventar fisiología (2026-12-29)

**Estado: implementado y probado. Ningún caso escrito, ninguna oportunidad declarada para el banco, ningún marco
aprobado, ninguna etapa concedida y ningún documento oficial verificado.** Rama `phase-8-curriculum-specialties`.
Módulo nuevo: `curricular_chain/design_circuit.py`. Arnés: `test_curricular_design_circuit.py` (**26** pruebas).
Esta etapa continúa `docs/PHASE8_CURRICULUM_SPECIALTY_ONBOARDING.md`, que midió el **costo** de incorporar una
especialidad; aquí se cierra el **circuito** que esa especialidad recorre.

Encargo, literal: «Desarrolla el circuito completo documento → competencia → comportamiento observable →
oportunidad educativa → capacidades fisiológicas necesarias → diseño del caso. Donde una competencia necesite un
mecanismo fisiológico que **no existe**, regístralo como necesidad del roadmap fisiológico; **no generes casos que
simulen capacidades inexistentes**.»

---

## 1 · Por qué esto no es una tercera versión del circuito

Este repositorio ya recorría la cadena curricular de dos maneras. Las dos siguen donde están, sin un byte de
cambio, porque contestan otra pregunta:

| recorrido | qué pregunta | cuándo corre |
|---|---|---|
| `curricular_chain.chain` (6 eslabones) | qué quedó registrado de un encuentro | **después**, sobre un encuentro que ya ocurrió |
| `curricular_circuit.walk` (8 pasos) | ¿se puede recorrer la cadena entera de punta a punta? | sobre el encuentro **sellado** de ejemplo |
| `curricular_chain.design_circuit.walk` (6 pasos) | ¿se puede **diseñar** un caso que ejercite esta competencia con la fisiología que existe? | **antes** de que exista ningún caso |

La diferencia es de tiempo, no de vocabulario: ésta es la cadena de **diseño**. Los cuatro primeros nombres de paso
(`OFFICIAL_DOCUMENT`, `COMPETENCY`, `OBSERVABLE_BEHAVIOR`, `CLINICAL_OPPORTUNITY`) y los tres estados
(`RESOLVED_WITH_ITS_EVIDENCE`, `NOT_SUPPLIED_AND_DECLARED_MISSING`, `REFUSED_BY_A_GUARD_OF_THIS_REPOSITORY`) **son
los mismos objetos** que usa la cadena de lectura, importados y no redeclarados: dos vocabularios para lo mismo
serían dos verdades. Lo comprueba una prueba.

Ningún paso se reimplementa. Cada uno llama al módulo que ya lo hacía:

| paso | lo resuelve |
|---|---|
| 1 · documento curricular | `curricular_chain.document_link` |
| 2 · competencia | `curricular_chain.competency_link` |
| 3 · comportamiento observable | `curricular_chain.behavior_link` |
| 4 · oportunidad educativa | `curricular_chain.opportunity.declare` |
| 5 · capacidades fisiológicas | `curricular_chain.physiology_capability.required_observables` + `.verdict` |
| 6 · diseño del caso | `curricular_chain.candidates.from_competency` |

---

## 2 · La regla dura: el paso 6 **no se llama** cuando el mecanismo no existe

Lo único que esta capa añade es **una compuerta**, y una compuerta sólo vale si se mide que muerde y que no muerde
de más.

**Muerde.** Si en esa familia ningún escritor certificado mueve algo que la competencia necesita observar, el paso 6
queda `REFUSED`, `specification` es `None` y el resultado **nombra la ruta que no se llamó**. No es un aviso junto a
una propuesta: la propuesta no se produce. Se comprueba de la única manera que no admite interpretación —rompiendo
`curricular_program.propose` con un `monkeypatch` que revienta si alguien la llama, y viendo que el circuito **igual
termina**—.

**No muerde de más.** Las siete competencias que la hemorragia digestiva sí puede ejercitar llegan al diseño, y son
**exactamente** las mismas siete que la ruta publicada llama `READY`: una prueba las compara celda por celda sobre
las dos familias, porque si no coincidieran una de las dos rutas estaría midiendo otra cosa.

### El mismo cierre en la ruta publicada

`curricular_chain.candidates.from_competency` tenía el mismo hueco: producía la especificación de todos modos y la
marcaba `NOT_READY` con `MISSING_A_MECHANISM`. Una propuesta de caso sobre una capacidad que no existe es justo lo
que el encargo prohíbe, así que ahora el veredicto fisiológico **se calcula primero** y `cp.propose` ni llega a
llamarse: `specification` queda en `None` y `specification_withheld_because` dice por qué. **El estado y lo que
falta no cambian** —las cifras publicadas de 7 `READY` y 4 `NOT_READY` sobre la hemorragia digestiva siguen siendo
las mismas—; lo que cambia es que ya no queda un diseño.

### Lo que la compuerta **no** bloquea, dicho para que nadie lo confunda

Que **nadie haya declarado una oportunidad educativa** es un hueco **curricular**, no uno de fisiología: se nombra
en su paso, `blocks_the_design` es `False` y el diseño continúa. Declarar una oportunidad para un caso es una
decisión docente y no una consecuencia de que el mecanismo exista. Medido: hoy las once competencias de Urgencia
recorren el circuito con el paso 4 en `MISSING`, y `opportunity.declared_for_the_bank()` sigue contestando **cero**.

La guarda contra el guion sí muerde donde debe: una oportunidad con **una sola** alternativa de manejo se rechaza
—es un guion que fuerza una única trayectoria— y una declarada para **otra** competencia no habla por ésta. Las dos
negativas son del paso 4 y no castigan al paso 6.

### Las capacidades que la oportunidad nombra en palabras no son el veredicto

El campo `physiological_capabilities` de una oportunidad es prosa que escribió una persona; los observables del
paso 5 son nombres que el repositorio mide. Se declaran **por separado**: el circuito reporta qué nombró la
oportunidad y cuáles de esos nombres **no son un observable**, y el veredicto fisiológico se calcula **sólo** de los
observables declarados. Medido: una oportunidad que nombra «un mecanismo que no existe en ninguna parte» **no
cambia** el veredicto, porque de un texto no se deduce fisiología.

### El orden de las negativas

La **autorización** se mira antes que la fisiología, porque es categórica: un marco cuyo documento nadie verificó no
deriva casos, haya declarado lo que haya declarado. Contestar antes «nadie declaró qué necesita moverse» sería
cierto y escondería la negativa más fuerte. Medido sobre Medicina Interna y Hospital Medicine: el eslabón del
documento queda `REFUSED` —una guarda lo rechaza, no es que «falte»—, el paso 6 queda `REFUSED` por la autorización
y **no** se registra ninguna necesidad de roadmap, porque lo que falta ahí no es un mecanismo.

---

## 3 · Dónde se detiene hoy, medido

Once competencias de Medicina de Urgencia, con la tabla publicada
(`test_curricular_physiology_matrix_analysis.NEEDS`) y la medición de qué mueve cada familia
(`...matrix.by_family`), inyectadas y no recalculadas. Las seis familias son **las que el núcleo común alcanza**;
las otras seis del banco no tienen ningún escritor certificado.

| familia | llega al diseño | rechazado por mecanismo inexistente | diferencia |
|---|---|---|---|
| `gi_bleed` | **7** | 4 | — |
| `acs` | 0 | 8 | 3 celdas con la fisiología presente y sin segunda trayectoria corrida |
| `pulmonary_embolism` | 0 | 7 | 4 celdas igual |
| `pulmonary_edema` | 0 | 10 | 1 celda igual |
| `asthma` | 0 | 11 | — |
| `opioid` | 0 | 11 | — |

**Todo lo que llega al diseño está en una sola familia.** Las 8 celdas de la columna «diferencia» no esperan un
mecanismo: esperan que alguien **corra y revise una segunda trayectoria de manejo**, que es trabajo de desarrollo y
no fisiología nueva. La distinción importa porque las dos cosas se arreglan de maneras distintas, y por eso el
resultado las nombra por separado (`MISSING_PLURALITY` frente a `MISSING_A_MECHANISM`).

---

## 4 · El registro de necesidades del roadmap fisiológico

`design_circuit.roadmap(program, moves_by_family=..., published=...)` es la otra mitad del encargo: **registrar** la
necesidad cuando la competencia necesita un mecanismo que no existe. Reutiliza `physiology_capability.bridge` —que
es quien cruza— y agrupa sus entradas por **familia y observable**, nombrando qué competencias esperan cada una.

Sobre Urgencia y las seis familias que el núcleo alcanza: **66 celdas**, 15 ejercitables, **51 entradas** por celda,
que agrupadas son **27 necesidades** distintas.

| familia | necesidades | | observable | necesidades |
|---|---|---|---|---|
| `asthma` | 8 | | `lactate` | 5 |
| `opioid` | 7 | | `consciousness_level` | 4 |
| `acs` | 4 | | `respiratory_rate` | 4 |
| `pulmonary_edema` | 4 | | `spo2` | 4 |
| `gi_bleed` | 2 | | `crt_s` | 3 |
| `pulmonary_embolism` | 2 | | `sbp` | 3 |
| | | | `delivery_rel` | 2 |
| | | | `pulse_rate_bpm` | 2 |

Cada necesidad nombra la familia, el observable, cuántas competencias la esperan y cuáles. **No elige mecanismo, no
propone ecuación y no fija magnitud**: una prueba mide que lo único con dígitos que una necesidad puede contener es
un código de competencia, el nombre del observable o el número de competencias que esperan.

Y las dos negativas simétricas, medidas: sin medición entregada el registro contesta **cero necesidades** y
`NOT_MEASURED` en las once celdas —no adivina—; y un programa **provisional** registra **cero**, porque una
declaración que falta no es un mecanismo que falte.

---

## 4bis · Dos hallazgos materiales en el **primer** paso, y son de Interna y de Hospital Medicine

Recorrer el circuito con las dos especialidades que el encargo nombra destapó que su cadena **no se corta en la
fisiología: se corta en el documento**, y de dos maneras que nadie había medido. Las dos están probadas y **ninguna
se reparó aquí**, con su razón escrita.

**Hallazgo 1 · una entrada verificada se lee, pasa la puerta y se ignora.** `curricular_registry.IN_CODE` declara en
código a Urgencia, a Interna, a Hospital Medicine y a la combinada superada, y la regla —deliberada— es que una
entrada **no reemplaza** un programa declarado en código. Consecuencia medida: el día que alguien abra los
*Milestones* de la ACGME y llene la entrada con sus tres campos de verificación, el registro la leerá, la aceptará y
la dejará en `ignored`; seguirá sirviendo la muestra provisional (`SAMPLE-IM1`) y `may_read_evidence` seguirá en
`False`. Es decir que **hoy verificar el documento de estas dos exigiría editar `curricular_registry.py`**, que es
justo el costo que §1 de la otra etapa mide en **cero** para una especialidad nueva. El control en la otra dirección
está medido: la **misma** declaración bajo un identificador que el módulo no declara en código **sí** se carga, se
sirve y lee la evidencia de un encuentro real. Lo que corta la cadena es estar en `IN_CODE`, y nada más.

**Hallazgo 2 · rellenar la plantilla publicada crearía un cuarto programa.** La única plantilla para estas dos es
`curricular_internal_medicine.intake_template()`, y su `program_id` es `INTERNAL_HOSPITAL_MEDICINE`, que **no
coincide con ninguna constante del registro**: ni con la de Interna, ni con la de Hospital Medicine, ni siquiera con
la combinada superada (`..._ADAPTABILITY_TEST`). Como no está en `IN_CODE`, quien la rellene y la verifique **no
actualiza ninguna de las dos**: se sirve un **cuarto** programa, combinado, junto a las dos provisionales,
deshaciendo en silencio la separación que cerró `TD-252`.

**Por qué no se reparan aquí, y por qué van juntos.** Apuntar la plantilla al identificador separado la dejaría
cayendo en el hallazgo 1 —una entrada que el registro ignora—, así que el arreglo cambiaría un cuarto programa
silencioso por un no-op igual de silencioso. Y que una entrada verificada mande sobre una declaración en código **es
una decisión**, no un arreglo: la precedencia actual es una guarda puesta a propósito. Se arreglan juntos, y la
decisión es de quien la puso.

---

## 5 · Verificación

| suite | resultado |
|---|---|
| `test_curricular_design_circuit.py` | **26 pruebas, verdes** |
| `test_curricular_physiology_bridge_analysis.py` | **24 pruebas, verdes** (sin cambios en sus cifras) |
| `test_curriculum_specialty_onboarding_analysis.py` | **25 pruebas, verdes** (incluye el recorrido completo de los seis pasos por una especialidad nueva) |
| `test_shadow_core_isolation.py` | **9 pruebas, verdes** (43 s) |

El módulo nuevo importa **sólo** `__future__`, `typing`, `curricular_chain` y `curricular_registry`; no importa
ningún módulo `test_*`, no importa `clinical_core` ni `clinical_cases` y **no ramifica por especialidad** (medido
sobre su AST, con los comentarios fuera). La medición de qué mueve una familia **se inyecta**: por un módulo de
análisis importado desde el paquete curricular la aplicación alcanzó el núcleo en `TD-446`, y por eso no se importa
ninguno.

## 6 · Lo que esta etapa **no** hizo

* No escribió ningún caso, no registró nada en el banco y no declaró ninguna oportunidad para ningún caso real.
* No verificó ningún documento oficial y no aprobó ningún marco ni concedió ninguna etapa.
* No tocó `clinical_core/`, el lector (`family_parser.py`, `active_order_context.py`), `clinical_cases.py`,
  `validation/`, los baselines ni ningún registro sellado de `docs/revision/`.
* No tocó ninguna pantalla, no cambió lo que ve el residente, no llamó a ningún modelo y no persistió nada.
* No eligió ningún parámetro, no propuso ninguna ecuación y no validó ninguna fisiología.

## 7 · Decisiones pendientes que deja

1. **Declarar la primera oportunidad educativa de un caso real.** La estructura, su guarda y su estado dinámico
   existen; declarar una para un caso del banco es una decisión docente y sigue en cero.
2. **Las 8 celdas que sólo esperan una segunda trayectoria** en `acs`, `pulmonary_embolism` y `pulmonary_edema`:
   correrlas y revisarlas las volvería diseñables sin fisiología nueva.
3. **Las 27 necesidades registradas.** Cuáles cubrir y en qué orden es una decisión clínica; el registro nombra la
   necesidad y no elige el mecanismo. Las dos cabezas por volumen son `lactate` (5 familias) y
   `consciousness_level` (4).
4. **Cómo se verifica el documento de Interna y de Hospital Medicine sin editar un módulo** (§4bis). Las dos
   opciones, dichas sin elegir: (a) que una entrada **verificada** mande sobre una declaración en código del mismo
   identificador —cambia una guarda deliberada y habría que acotarla a `document_state = VERIFIED`—, o (b) retirar
   esos dos identificadores de `IN_CODE` y dejar las muestras provisionales como lo que son, con el riesgo de que
   desaparezcan del registro si nadie entrega la entrada. Lo decide quien puso la precedencia.
5. **La plantilla que nombra `INTERNAL_HOSPITAL_MEDICINE`** (§4bis). Se arregla con lo anterior y no antes.
6. **Si estas 27 necesidades entran en `docs/ROADMAP_INTEGRAL.md`.** Hoy viven en la función que las calcula y en
   esta tabla; llevarlas al roadmap integral es una decisión de registro, no técnica, y ese archivo lo están
   editando otras líneas en paralelo.
