# Fase 16 · El techo de la lectura: qué observables se pueden **atribuir**, y por qué catorce no se podían

**Qué es esto.** El apartado 6 del mandato del 2027-01-01 pide «avanzar desde los tres observables inicialmente
habilitados hasta los restantes, respetando garantías fisiológicas, dependencias y controles de seguridad».
`TD-2602` midió que eso era imposible por una razón **estructural y no clínica**: la vía de lectura devolvía el
motor heredado para los catorce campos restantes **por construcción**, de modo que el `0 / 17` de la sala era
honesto pero su techo era `3 / 17` aunque la fisiología estuviera transferida. Esta etapa levanta **ese techo, y
sólo eso**: la capacidad de leer y atribuir, no la autoridad de gobernar.

**Qué NO es.** **No es una validación clínica** ni educativa, y ninguna persona docente ha revisado nada de esto.
**No transfiere ningún observable.** No amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`,
ninguna concesión, instantánea ni bandera se movió, ningún dominio nuevo se registró, ninguna magnitud, constante ni
regla clínica se eligió y lo que ve el residente no cambió. `clinical_core/`, el lector congelado,
`family_engine.py`, `active_order_context.py`, `clinical_cases.py`, `validation/`, los baselines, `runtime_authority`
y la capa de sustitución **no se tocaron** (`test_observable_reach::test_e4` lo comprueba sobre el diff).

**La cifra de progreso no se actualiza.** Los observables que el núcleo gobierna efectivamente siguen en **0 / 17**
en la configuración con que corre la aplicación, y así queda en la matriz publicada. Levantar el techo de la lectura
no es integración efectiva, y confundir las dos cosas sería exactamente lo que el apartado 33 prohíbe.

---

## 1 · La medición, antes de cambiar nada: los diecisiete, en tres clases

El denominador es **lo que el residente ve**: los mismos 17 campos de la cuenta publicada
(`candidate_lab.bedside.FIELDS`, once del panel, uno del examen y cinco del laboratorio). La clase **no se escribe**:
se deriva de la clase de procedencia que ese laboratorio ya publica por campo, medida contra el núcleo
(`test_observable_reach_analysis.HOW_THE_CLASS_IS_DERIVED`).

| # | observable | qué publica el núcleo | clase | decisión docente abierta |
|---|---|---|---|---|
| 1 | `sbp` | la misma cantidad | **(a)** | — |
| 2 | `dbp` | la misma cantidad | **(a)** | — |
| 3 | `map` | la misma cantidad (derivada de las dos) | **(a)** | — |
| 4 | `hr` | la misma cantidad (`monitor_rate_bpm`) | **(a)** | — |
| 5 | `spo2` | la misma cantidad | **(a)** | — |
| 6 | `respiratory_rate` | la misma cantidad | **(a)** | — |
| 7 | `crt` | la misma cantidad (`crt_s`) | **(a)** | — |
| 8 | `hemoglobin_g_dl` | la misma cantidad (canal de estado `hb`) | **(a)** | — |
| 9 | `lactate_mmol_l` | la misma cantidad | **(a)** | — |
| 10 | `work_of_breathing` | el número es del núcleo, la regla de etiqueta es del heredado | **(b)** | `S-3` / `TD-453` |
| 11 | `extremities` | ídem | **(b)** | `C-D4` |
| 12 | `mental_status` | ídem (nivel entero ↔ palabra) | **(b)** | `C-D4` |
| 13 | `peripheral_perfusion` | ídem | **(b)** | `C-D4` |
| 14 | `respiratory_support` | **otra** cantidad: un ajuste de soporte (`fio2`), no un canal | **(c)** | ninguna bastaría: fracción→dispositivo **no es una función**, medido |
| 15 | `ph` | se **niega** para este perfil | **(c)** | `GI-D3` |
| 16 | `pco2_mm_hg` | se **niega** para este perfil | **(c)** | `GI-D3` |
| 17 | `bicarbonate_mmol_l` | se **niega** para este perfil | **(c)** | `GI-D3` |

**Cuenta: (a) 9 · (b) 4 · (c) 4.** Las clases (b) y (c) **no se tocan**: se declaran, cada una con el nombre de la
decisión que le falta. Ninguna de esas decisiones se resuelve aquí, y tres de las cuatro de la clase (b) esperan la
**misma**, `C-D4`.

### 1.1 · Y el registro de dominios, al que se le pregunta campo por campo

Lo que impide que esto sea una ampliación no es una promesa: es que `runtime_authority.admissible_domain` **rechaza
por nombre**. Preguntado por cada uno de los 17 por separado, admite exactamente **uno** —el relleno capilar, cuyo
dominio registrado es `('crt',)`—, rechaza las tres etiquetas derivadas por serlo
(`DERIVED_LABELS_ARE_NOT_OWNED`) y rechaza los once restantes por no ser el dominio de ninguna especificación
registrada (`DOMAIN_NOT_REGISTERED`). Los dominios registrados siguen siendo **dos** y sólo **uno** está vivo.

---

## 2 · Qué impedía exactamente la atribución, medido construyendo la evidencia

Aquí está el hallazgo que **acota** `TD-2602`, y es más estrecho de lo que aquella deuda decía.

`TD-2602` dice que para catorce campos «no hay ancla de procedencia que los cubra». Medido, **sí la hay**: el
escritor del ancla, `runtime_authority_session.advance_anchor`, recibe el punto comprometido **como parámetro** y no
impone ningún dominio. Llamándolo tal cual está —sin editarlo, sin bandera, sin conceder nada— se obtiene un ancla
de la frecuencia cardíaca, del relleno capilar o de la saturación que **verifica contra su propio verificador**
(`anchor_problems() == []`, con su digesto recomputado).

Y con esa ancla delante, la vía de lectura seguía contestando el motor heredado:

| lo que se probó, con el escritor real | respuesta **antes** | por qué |
|---|---|---|
| ancla que compromete `hr = 124,0`, estado con `hr = 124` en ese minuto | `LEGACY_FAMILY_ENGINE` | `physiology_view.engine_of_state` comprobaba `name not in FIELDS` **antes** de mirar la evidencia |
| ancla que compromete `crt = 4,2`, estado con `crt = 4,2` en ese minuto | `LEGACY_FAMILY_ENGINE` | lo mismo en `physiology_view`; y `perfusion_view.engine_of_state` era una **constante** `return LEGACY_ENGINE` |

De modo que el techo no era la fisiología, ni la concesión, ni el registro: eran **dos líneas de código**, una lista
blanca de tres campos en una vista y una constante en la otra. Lo que sí sigue siendo estrecho es el **único sitio de
llamada** del escritor, que le pasa siempre el punto de presión (`runtime_authority.py`, una línea): eso no se toca
aquí, porque cambiarlo es cambiar lo que la autoridad escribe y no lo que la lectura puede leer (`TD-2800`).

---

## 3 · La extensión: la procedencia se lee del cálculo efectivo, nunca de una tabla

El criterio es el apartado 33 del mandato base: «mostrar etiquetas sin gobernar su fuente» **no cuenta como
integración**. Así que la extensión no declara procedencia en ningún sitio; la **deriva**, de dos evidencias que el
encuentro deja y que las dos escribe el tiempo de ejecución:

1. **el ancla de procedencia durable**, que un compromiso REAL de la autoridad escribe en el propio estado. El
   alcance lee su **contenido** —las claves del punto comprometido— y no una lista de campos
   (`physiology_view.committed_point`, `covers`, `COMMITTED_POINT_IS_READ_NOT_ASSUMED`). La clave con que el ancla
   guarda ese punto se llama `last_pressure` por razones históricas —la puso el primer dominio que existió— y ese
   nombre es justamente lo que invitaba a suponer que sólo cabía la presión;
2. **el informe del turno de la capa de sustitución**, que anota cada escritura heredada rechazada con el **marco de
   pila real** que la intentó (`physiology_view.turn_report_of`, `owned_in_the_turn`,
   `legacy_writes_refused_for`). No es una lectura de la fuente: es quién escribió de verdad.

`governance_of(state, field, report=...)` es el punto por el que un generador pregunta, en vez de escribir
`engine_of_state(...) if campo in FIELDS else "el heredado"`. Sin informe contesta igual y deja
`the_legacy_write_was_refused` en `None`: **no se afirma lo que no se puede comprobar.**

### 3.1 · Lo que `FIELDS` decide ahora, y lo que ya no decide

`FIELDS` sigue siendo exactamente `('sbp', 'dbp', 'map')` —el dominio propio de esa vista, y una prueba lo fija
contra `runtime_authority.AUTHORITY_DOMAIN`—. Lo que cambió es **para qué sirve**: ya no decide si un campo se puede
atribuir, sino **qué etiqueta de motor sale**.

* para su propio dominio, `CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY`, la de siempre;
* para cualquier otro campo, `CERTIFIED_DEVELOPMENT_DOMAIN_AUTHORITY`, que no nombra la presión. Existe por una
  razón medida y no por simetría: dar la etiqueta «de presión» a la frecuencia cardíaca sería nombrar un motor que
  no es el suyo, y el dominio lo nombra la **concesión que el ancla trae**, que esta vista no interpreta porque no
  importa el registro de dominios;
* y el relleno capilar lo atribuye **su propia vista**, con su propia etiqueta
  (`CERTIFIED_DEVELOPMENT_PERFUSION_AUTHORITY`).

**El eje publicado de motores no se movió.** La etiqueta genérica vive en `REACH_ENGINES`, `REACH_SAYS` y
`REACH_PROVENANCE_OF_ENGINE`, **aparte** de `ENGINES`, `SAYS` y `PROVENANCE_OF_ENGINE`, que son byte por byte los de
antes y los que una prueba compara con `test_physiology_provenance`. Y **no se añadió ninguna procedencia**: la de la
etiqueta genérica es la que ya existía, `CERTIFIED_DEVELOPMENT_AUTHORITY_COMMITTED_MINUTE`, porque un minuto
comprometido por una autoridad certificada tiene la misma procedencia sea de presión o de otro dominio.

---

## 4 · El techo, después: **7 / 17**, y por qué no los diez restantes

Medido con el observable de un encuentro **real** —reutilizado, no vuelto a correr— y con el ancla que el escritor
real produce para cada campo, con el valor que ese encuentro tiene:

| lo medido | antes | después |
|---|---|---|
| campos que la vía de lectura puede **expresar** | **3** | **7** |
| cuáles | `sbp`, `dbp`, `map` | `sbp`, `dbp`, `map`, **`hr`**, **`spo2`**, **`respiratory_rate`**, **`crt`** |
| de ellos, de la clase (a) | 3 de 9 | **7 de 9** |
| observables que el núcleo gobierna efectivamente en la sala | **0 / 17** | **0 / 17** |

**Los cuatro que ganaron vía de lectura son los cuatro de la clase (a) cuyo valor el encuentro guarda como número en
`state["observable"]`.** Y los diez restantes quedan fuera por dos razones medidas, ninguna de las cuales es una
lista de campos:

| por qué no | campos | qué es, exactamente |
|---|---|---|
| **el valor no es un número** | `respiratory_support`, `work_of_breathing`, `extremities`, `mental_status`, `peripheral_perfusion` | la procedencia viaja **dentro** del valor y los portadores son subclases de `int` y de `float`. Una palabra no puede llevarla, y `carry()` la devuelve tal cual sin inventarle ninguna. Es la misma razón por la que el relleno capilar sí entra y sus dos etiquetas no |
| **el valor no está en el observable** | `hemoglobin_g_dl`, `lactate_mmol_l`, `ph`, `pco2_mm_hg`, `bicarbonate_mmol_l` | el laboratorio vive en el historial de diagnósticos y sólo aparece cuando alguien lo pide. El ancla y las dos vistas leen `state["observable"]`: no hay dónde leer ni qué comparar. Es lo que el techo de la transferencia ya publicaba —«una autoridad sólo sabe escribir en `state['observable']` y el laboratorio no está ahí»—, medido aquí desde el lado de la lectura |

**Dos de la clase (a) siguen sin vía de lectura por esta segunda razón**, y no por una decisión docente:
`hemoglobin_g_dl` y `lactate_mmol_l`. Llevarlos al observable sería cambiar lo que el residente ve y lo que se
persiste: otro encargo y otra decisión (`TD-2802`).

---

## 5 · El control negativo: la atribución **cambia** cuando se falsea el productor

Una vista que dijera «núcleo» tanto si el núcleo calculó como si no no mediría nada. Es el mismo patrón del
centinela ya probado para la presión, aplicado al eslabón que aquí decide: la evidencia. Por cada uno de los **7**
campos que la vía puede expresar se comprueba que con la evidencia responde una autoridad, y que **cada una** de
cuatro falsificaciones lo devuelve al motor heredado **con su razón nombrada**:

| falsificación | qué rompe | respuesta | razón |
|---|---|---|---|
| el valor del estado no es el comprometido (se pone 7, imposible a propósito) | la correspondencia valor↔compromiso | heredado | `THE_LIVE_VALUE_IS_NOT_THE_ONE_THE_AUTHORITY_COMMITTED` |
| el ancla es de otro minuto | la vigencia del compromiso | heredado | `THE_ANCHOR_IS_OF_ANOTHER_MINUTE_THAN_THE_STATE` |
| el punto comprometido no cubre el campo | la cobertura | heredado | `THE_COMMITTED_POINT_DOES_NOT_COVER_THIS_FIELD` |
| el encuentro no trae ancla | la evidencia entera | heredado | `THE_ENCOUNTER_CARRIES_NO_PROVENANCE_ANCHOR` |

**7 campos × 4 falsificaciones, las 28 cambian.** Y el **control del control**: se construye una `engine_of_state`
que devuelve siempre la autoridad, se comprueba que pasaría la primera mitad de la prueba y reventaría la segunda, y
que la de verdad no (`test_observable_reach::test_c3`). Una falsificación que nadie declaró levanta `ValueError` en
vez de pasar en silencio.

---

## 6 · Que el dominio de presión no cambió, ejecutando la vía anterior

No es una promesa. La `engine_of_state` del commit base se compila **de su propia fuente** con `ast` y se **ejecuta**
contra la de hoy, sobre los mismos estados: los 17 campos preguntados en 88 estados —cada campo comprometido, sus
cuatro falsificaciones, un estado sin ancla, uno sin observable y uno con la presión comprometida—.

| lo medido | cifra |
|---|---|
| respuestas comparadas | **1 496** |
| respuestas que coinciden | **1 492** |
| discrepancias | **4** |
| discrepancias en el dominio de presión | **0** |

Y las cuatro discrepancias son exactamente las cuatro esperadas: `hr`, `spo2`, `respiratory_rate` y `crt` en el
estado que las compromete, donde la vía anterior decía el motor heredado y la de hoy nombra una autoridad. **Ninguna
va al revés**, que sería haber perdido una atribución que ya existía.

---

## 7 · El defecto publicado que esto destapó, reparado

La matriz publicada decía, en su primer hallazgo:

> «los 17 que ve vienen de `LEGACY_ENGINE`, `LEGACY_FAMILY_ENGINE`, y del núcleo común vienen **0**»

Dos motores, y **uno de ellos no existe en este repositorio**. Salía de la tabla que contestaba por los catorce
campos que la vista no sabía atribuir —`... if name in pv.FIELDS else "LEGACY_ENGINE"`— y el literal ni siquiera era
el nombre del motor heredado, que es `LEGACY_FAMILY_ENGINE`. Es la forma exacta del defecto que el apartado 33
prohíbe, visto del otro lado: una etiqueta puesta a mano donde debía haber una lectura.

Reparado preguntándole a la vista por **todos** los campos, que es lo que ahora puede contestar. El documento se
regeneró y el diff es **una sola línea**: el motor inexistente desaparece. **La cifra de la sala no se movió**: sigue
siendo `0 / 17`, y el `3 / 17` sigue declarándose como el cómputo hipotético que es (`TD-2801`).

---

## 8 · Qué cuenta y qué no, contra el apartado 33

| lo que el apartado 33 prohíbe contabilizar | ¿esta etapa lo hizo? |
|---|---|
| aumentar el número de pruebas | no como logro: las pruebas son el instrumento de la medición, no su resultado |
| reparar el ejecutor | no se tocó |
| regenerar documentos | se regeneró **uno**, y porque publicaba un motor inexistente; la reparación es de la tabla que lo producía |
| registrar adaptadores | **ninguno**; tampoco ningún dominio |
| calcular cantidades que nadie lee | ninguna cantidad nueva: esta etapa sólo **lee** |
| **mostrar etiquetas sin gobernar su fuente** | ninguna etiqueta nueva en pantalla; la vista de procedencia sigue apagada por omisión, y se **mide** que la atribución cambia cuando el productor se falsea |
| sobrescribir resultados del heredado | nada se escribe |
| retirar dependencias transitorias que no sustituyen fisiología | ninguna se retiró |

**Y la cifra de progreso no se tocó**, que es la prohibición explícita de este encargo: `0 / 17` observables
gobernados, `0 de 26` dependencias heredadas retiradas. Lo que cambió es el **techo** de lo que se puede atribuir,
no el **hecho** de quién gobierna.

---

## 9 · Límites

* **Ningún observable se transfirió.** Después de medirlo, los observables efectivamente gobernados por el núcleo
  siguen siendo **cero**.
* El relleno capilar ganó vía de lectura y **no** autoridad: su concesión sigue `PREPARED_NOT_ACTIVE`, `permits()`
  sigue devolviendo `False` y sus cuatro decisiones docentes siguen abiertas, más el quinto requisito técnico que
  `TD-2606` nombra (la derivación de sus dos palabras, que es `C-D4`). **Nada de eso se resolvió.**
* La regla del alcance está escrita **dos veces**, una por vista, porque ninguna puede importar a la otra —una
  guarda por AST se lo prohíbe, y es la que impide que sean un cruce nuevo hacia el núcleo—. Que las dos copias
  digan lo mismo no se promete: se comprueba sobre los mismos estados (`TD-2803`).
* `physiology_view` tiene ahora **dos papeles**: la vista del dominio de presión y el alcance genérico. Separarlos es
  una decisión de arquitectura, no de esta línea (`TD-2804`).
* La medición del techo se hace sobre **un** caso del dominio vivo y sobre el observable de un encuentro real
  reutilizado; el tipo de cada valor no depende del caso, pero eso no se volvió a medir en los dos.
* El bloque de verificación de este diff deja **seis rojas y una omisión**, y las seis son **previas**: pasan solas
  sobre el candidato y sobre el árbol base, y fallan igual al correrse con el bloque entero, con la cadena de
  resultados de `pytest` coincidiendo carácter por carácter con la del árbol base en los 1 062 tests comparados.
  Medidas, clasificadas y **no reparadas** en `TD-2805`: nada se marcó, se desactivó ni se reordenó.
* **Ninguna persona docente ha revisado nada de esto y no es una validación clínica.**

## 10 · Dónde está la evidencia

* La medición: `test_observable_reach_analysis.py` (las clases, el techo, los controles, la comparación con la vía
  anterior).
* Las pruebas: `test_observable_reach.py` (A la tabla, B el techo, C los controles negativos, D que la presión no
  cambió, E lo que no se tocó).
* La vía de lectura: `physiology_view/__init__.py` §5 y §10, y `perfusion_view/__init__.py` §5.
* Lo que esta etapa acota: `TD-2602`, `TD-2604` y `TD-2606` en `docs/REGISTRO_DEUDA_TECNICA.md`.
* Cómo reproducirlo:

```bash
python3.11 -m pytest -q -p no:cacheprovider test_observable_reach.py test_phase4_pressure_view.py \
  test_observable_transfer.py test_phase5_provenance_adapter.py
```

**Estado:** `OBSERVABLE_READING_REACH_MEASUREMENT_NO_AUTHORITY_GRANTED_NO_OBSERVABLE_TRANSFERRED`.
