# Qué lleva de verdad el registro determinista, y por qué lo vacío está vacío

**Rama:** `phase-16-trace-curriculum`, desde `origin/phase-13-integration` (`3510e29b`).
**Fecha:** 2027-01-01. **Estado:** medición de sólo lectura. **Nada aprobado, nada concedido, nada cableado.**

Esta línea atiende el **punto 8** del mandato del 2027-01-01 —«continúa en paralelo con fisiología, currículo
multiespecialidad, Management Trace y generación de casos»— por el lado del **Trace y el currículo**, bajo los
apartados 28 y 27. Todo lo que sigue se midió sobre el árbol; lo que se midió y resultó **falso** se dice en §1.

---

## 1 · Las premisas del encargo, comprobadas antes de actuar sobre ellas

El encargo avisaba de que varias deudas publicadas de esta área resultaron falsas al remedirlas. Se comprobaron
**cuatro** premisas y **tres** resultaron, en todo o en parte, no vigentes.

| premisa del encargo | veredicto al medirla |
|---|---|
| «el Management Trace y sus **doce** observables» | **no verificable: la lista no está en el árbol.** Lo declarado son las **ocho** piezas (`test_management_trace_eight_pieces_analysis.EIGHT_PIECES`) y las **siete** dimensiones (`test_reasoning_evidence.DIMENSIONS`). `TD-2352` ya lo había medido. No se inventan doce nombres: se mide sobre las ocho y se dice. → `TD-2900` |
| `TD-281`: el intento marca `decision_review` entero `retrospective: True` y tres de sus cuatro preguntas no preguntan por lo que ya pasó | **cierta en el hecho, ya reparada en la mitad que era de código.** La marca sigue en `app.py` (línea 2996) y las cuatro preguntas siguen siendo 1 retrospectiva + 3 prospectivas; pero `curricular_behaviors.reflection_of` ya devuelve `answers_by_question` y dice que la marca es **del bloque**. La mitad que queda son los intentos ya guardados, y el punto 9 del mandato prohíbe los rellenos retroactivos: `TD-745` fijó su criterio de retiro y **no es de esta línea**. Se comprobó además que **ningún** módulo de la aplicación lee esa marca; los accesos a `entry["retrospective"]` de `urgent_interventions.py` y `faculty_analysis.py` leen **otra clave**, la de un evento, no la del bloque |
| `TD-282`: la regla estructural deja sin contar una comparación escrita en la casilla de expectativa | **cierta y vigente, y ya acompañada.** Medido sobre los tres encuentros: en el edema la lectura estructural de `INTERPRETATION` sigue siendo `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY` mientras la lectura por texto devuelve `A_COMPARISON_WRITTEN_IN_THESE_WORDS`. Las dos conviven y ninguna corrige a la otra, que es como `FD-REAS2-04` lo dejó. Cerrarla exige decidir si el conteo deja de ser estructural, o abrir una casilla: **las dos son decisiones docentes** |
| «hay material real de tres encuentros» | **cierta.** 3 encuentros, 6 pasos: la página publicada (2 pasos, el único con texto que escribió una persona) y los dos del banco que el motor juega con decisiones autoradas (2 pasos cada uno) |

**Ninguno de los dos hallazgos del punto 2 era reparable sin añadir una casilla o sin reescribir intentos.** No se
añadió ninguna casilla, ninguna pregunta y ningún campo, y no se tocó ni un intento.

---

## 2 · La pregunta que sí faltaba, y su respuesta

Dos capas ya miraban las ocho piezas, y **ninguna** miraba la ocupación:

* `pieces()` mide **qué campo lleva cada pieza**, derivado de las declaraciones. Contesta «¿existe dónde ponerlo?».
* `pieces_that_reach_the_offered_reading()` mide cuáles llegan a la **lectura curricular**. Es la frontera
  registro/lectura.

Esta capa mide la tercera: **sobre el material real, qué campo lleva un valor y cuál queda vacío, y por qué.** La
unidad es el **campo**, no la pieza, porque una pieza con dos campos de los que sólo uno se llena no está ni presente
ni ausente, y decir cualquiera de las dos cosas sería falso.

### 2.1 · La ocupación, en números

| | |
|---|---:|
| celdas pieza×campo | **108** |
| pares campo×paso distintos (las ocho piezas comparten campos) | **72** |
| llevan un valor | **82** |
| `NOT_EXPRESSED` | **11** |
| el encuentro no registró nada | **15** |
| ningún campo del registro lo lleva | **0** |

Y quién puso cada valor, que es la distinción que el apartado 28 exige — las cuatro categorías **suman exacto**:

| quién | celdas |
|---|---:|
| el residente lo escribió | **43** |
| el simulador lo produjo | **33** |
| lo derivó un modelo | **0** |
| rutas de **grupo**, que no son un campo con valor (`reasoning`) | **6** |

### 2.2 · Los tres campos que no llevan nada en ningún paso

`observed.events` y `reassessment.timing` (el encuentro no registró nada) y `reasoning.rationale`
(`NOT_EXPRESSED`). **Ninguno de los tres lo pregunta una casilla de pantalla.** → `TD-2902`

### 2.3 · El hallazgo material: `NOT_EXPRESSED` significa dos cosas

El registro guarda `NOT_EXPRESSED` bajo la procedencia del residente, lo que invita a leerlo como su silencio. Eso
**sólo** es correcto si alguna casilla se lo preguntó. De las **11** celdas:

* **2** en un campo que una casilla **sí** pregunta (`expected_by_resident`) → es su silencio, y **ninguna** de las
  cuatro clases de limitación lo explica: decir «limitación» ahí convertiría un silencio en un defecto de alguien;
* **9** en campos que **ninguna** casilla pregunta (`reasoning.rationale` ×6, `priority` ×3) → esas ranuras las
  **compone** la aplicación del texto libre, y lo que no produjo nada fue la composición. Clase
  `THE_CAPTURE_MECHANISM`, y la salida dice con todas las letras que **no deben leerse como el silencio del
  residente**. → `TD-2901`

### 2.4 · La expectativa del modelo, que es un campo de nadie más

El cero de «lo derivó un modelo» no es un campo muerto, y se dice por qué:

1. `expected_by_model` **es** una ruta de un paso, así que el campo existe;
2. **ninguna** de las ocho piezas lo nombra entre sus campos: la separación es **estructural**, no consecuencia de
   que esté vacío;
3. `clinical_trace_view.PROFILE` **es** `NO_PROFILE`, así que tampoco se llena en pantalla.

Con un perfil declarado el campo **sí** se llena, con procedencia `MODEL_DERIVED` (control positivo, `test_c3`), y
aun lleno la tabla de las ocho piezas sigue sin llevarlo. El cero es una separación medida, no un accidente.

### 2.5 · La reflexión posterior, que es otra fuente

Se mide **por el texto** y no se afirma: cada frase guardada en `precomparison_decision_review` se busca entre las que
los campos de los pasos llevan de verdad. **No aterriza en ninguno**, y el control positivo muestra que la medición
**sí** la encontraría si estuviera (`test_d2`).

En **producción**, los dos módulos que la leen (`objectives`, `curriculum`) **no** la mezclan con la conducta:
`objectives` la devuelve bajo `kind: "reflection"`, separada de `kind: "decision"`, y preserva expresamente la
reflexión **anterior** a la comparación experta. Pero las dos exigen las **cuatro** respuestas, y como sólo **una** de
las cuatro preguntas mira atrás, una reflexión que conteste sólo esa llega a **cero** en las dos salidas. No se lee
como fracaso de nadie; se dice que la evidencia de haber mirado atrás está condicionada a tres respuestas que miran
adelante, y cambiar esa condición es decisión docente. → `TD-2903`

---

## 3 · Currículo multiespecialidad

El mapeo al revés de Medicina Interna / Hospital Medicine declara una fila por campo que el léxico compartido puede
ligar, con la **competencia vacía** porque ningún documento verificado puede llenarla. Esta línea añade la pregunta
que no dependía de ningún documento: **qué filas tienen hoy algo que leer.**

De las **15** filas, **7** llevan algo en al menos un paso y **8** están vacías en los seis; de esas ocho, **cinco**
son ranuras de **conducta**. Una fila vacía no espera una competencia: espera **material**. → `TD-2904`

**Lo que esta línea no hizo, y conviene leer como parte del resultado:** no asignó ninguna competencia (la columna
sigue vacía en las quince), no declaró verificado ningún documento (`competencies_declarable_today` sigue en **0** y
los candidatos de Interna y Hospital Medicine siguen **recopilados y ninguno verificado**), no quitó ninguna fila, no
aprobó ningún marco, no concedió ninguna etapa —las seis siguen `NOT_GRANTED`— y **no tocó la red**.

---

## 4 · Generación de casos

Antes de que nadie revise las tres trayectorias del candidato sintético (`TD-366`), se midió qué podrían mostrar.
Cada manejo declarado se compone de `orders`, `short`, `category` y `expected`, y **ninguna** de esas cuatro claves es
una ranura de razonamiento: intersección **vacía** con `reasoning_provenance.SLOTS`. Un registro de esas trayectorias
llevaría el libro de órdenes y el curso del motor y **cero** palabras del residente, frente a las **43** celdas
escritas por una persona en el material real. Una revisión puede juzgar el curso y la secuencia; **no** puede ver
razonamiento, y no porque el residente no lo expresara, sino porque **no hubo residente**.

Y una trampa que se deja dicha antes de cablear nada: la clave `expected` es la expectativa de **quien escribió la
tabla**. `run_trajectory` la devuelve bajo `expected_before_it_ran`, y se midió sobre el texto del generador que la
cadena `expected_by_resident` **no aparece** en él. Presentarla como la del residente sería la atribución que el
apartado 28 prohíbe. → `TD-2905`

`TD-365` y `TD-366` **siguen abiertas**: las dos piden una decisión docente, no código.

---

## 5 · Lo que esta línea no tocó

Sin fisiología nueva, sin parámetro elegido ni calibrado, sin IA, sin red, sin gasto, sin persistir nada y sin
puntaje. **No** se tocaron `clinical_core/`, el lector, `family_parser.py`, `active_order_context.py`,
`family_engine.py`, `clinical_cases.py`, `cognitive_generator.py`, `validation/`, los baselines ni ningún registro
sellado de `docs/revision/` —**no se añadió ninguno**, así que el índice histórico sigue con sus **188** registros y su
digesto no se movió (`historical_records.index_problems() == []`)—. No se aprobó ningún marco, no se concedió ninguna etapa, no se declaró verificada ninguna
fuente y no se inventó ninguna cita. No se añadió ninguna casilla ni pregunta al encuentro. No se cableó ninguna
pantalla: los dos módulos son `test_*`, el censo de módulos raíz sigue en **370**, y una prueba comprueba con la
guarda de aislamiento que **ninguno de los dos es alcanzable desde la aplicación**. `COMMON_CORE_RUNTIME_AUTHORITY`
sigue en `False` y el piloto sigue **pospuesto**.

**Nada de esto es un puntaje:** `score_problems` recorre el informe entero y devuelve **0**, con su control positivo
(`test_f2`). Toda la salida queda `PROPOSED_NOT_APPROVED`.

---

## 6 · Dónde está

| | |
|---|---|
| medición | `test_trace_population_analysis.py` |
| controles | `test_trace_population.py` (**35** pruebas) |
| deudas | `TD-2900` a `TD-2905` |
| tramo reservado | `(2900, 2949)`, `phase-16-trace-curriculum` |
