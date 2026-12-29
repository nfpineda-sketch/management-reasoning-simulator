# Los seis tipos de oportunidad educativa: cuáles existen, cuáles exigen que el paciente empeore y tres que ya no

**Decisión que lo autoriza:** punto 10 del mandato del 2026-12-29 — «**Autorizo declarar oportunidades educativas
en versiones candidatas de casos existentes.** Incluye reconocimiento de estabilidad, anticipación de
complicaciones, prevención del deterioro, decisiones de no intervenir, interpretación de ausencia de respuesta y
reevaluación. **No exijas que el paciente empeore para crear una oportunidad educativa. No fuerces un único curso
correcto. No atribuyas comprensión clínica por haber ejecutado una orden adecuada.**»

**Estado: medición y declaración candidata.** Rama `phase-8-educational-opportunities`. **Ninguna persona docente
ha revisado ninguna de las tres declaraciones nuevas**, ninguna está registrada en el banco y ninguna pantalla las
importa. No se tocó `clinical_core/`, el lector, `validation/`, los baselines, `clinical_cases.py`, las concesiones,
las instantáneas ni ningún registro sellado de `docs/revision/`. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
Sin IA, sin red, sin puntaje y sin iniciar el piloto. Deuda: `TD-640` a `TD-644`.

Arnés (sólo lectura): `test_stability_opportunities_analysis.py`. Pruebas: `test_stability_opportunities.py`
(**34**, verdes). Declaración: `curricular_chain/stability_opportunities.py`.

---

## 0 · La respuesta, en cuatro frases

**De los seis tipos que el punto 10 nombra, uno no tiene ninguna declaración en todo el repositorio** —la
interpretación de la ausencia de respuesta— **y dos de los cinco declarados exigen un observable fuera de su mejor
valor**: el reconocimiento de estabilidad y la anticipación de complicaciones.

**La sospecha del encargo es cierta, y por una razón distinta de la esperada.** No es que los predicados estén mal
puestos: es que **el banco no tiene un paciente que PUDIERA deteriorarse y no lo haga**. De los 25 casos que
anclan, **12 empeoran sin que nadie haga nada** —**11 de ellos ya en el primer minuto**— y los **13** restantes no
mueven **ningún** observable **ni en 240 minutos**. La partición es estricta.

**Por eso la paradoja del tipo central:** el reconocimiento de estabilidad, cuyo sentido es justamente que el
paciente **no** empeore, es uno de los dos que hoy exigen que algo esté peor, y su predicado publicado lee la banda
de ambigüedad de la **gravedad**, no la estabilidad.

**Se declaran tres sobre versiones candidatas de `gi_bleed_57m`**, con un contrafáctico almacenado: reconocimiento
de estabilidad, prevención del deterioro e interpretación de la ausencia de respuesta. **La estabilidad que se puede
reconocer hoy es siempre una estabilidad tratada**, y eso se dice dentro de la declaración en vez de taparse.

---

## 1 · Los seis tipos, medidos en tres sitios distintos

«Exigir que el paciente empeore» puede querer decir tres cosas que no son la misma, y se miden por separado.

| tipo del punto 10 | ¿declarado hoy? | ¿existe con el paciente en su mejor estado? | presente en los 12 que empeoran | presente en los 13 que se mantienen |
|---|:-:|:-:|:-:|:-:|
| reconocimiento de estabilidad | sí (`severity_and_stability_recognition`) | **no** | 6 / 12 | 4 / 13 |
| anticipación de complicaciones | sí (`anticipation`) | **sólo con la frecuencia respiratoria en su extremo bajo** | **0 / 12** | 2 / 13 |
| prevención del deterioro | sí (`preventing_deterioration`) | sí | 10 / 12 | 9 / 13 |
| decisión de no intervenir | sí (`deciding_not_to_intervene`) | sí | 8 / 12 | 7 / 13 |
| **interpretación de ausencia de respuesta** | **no, en ninguna parte** | — | — | — |
| reevaluación | sí (`reassessment`) | sí | 12 / 12 | 13 / 13 |

**Qué es «el mejor estado».** Cada observable en el valor **más favorable que alguna trayectoria real del banco
alcanza**, no un número nuevo: una prueba comprueba que cada cifra de esa sonda sale de alguna lectura medida. Si el
predicado de una oportunidad es falso ahí, esa oportunidad exige un paciente peor que el mejor que el banco sabe
mostrar.

**La frecuencia respiratoria queda fuera de la dirección favorable, a propósito y dicho.** No es monótona:
contarla hacia abajo llamaría «mejoría» a la bradipnea del opioide y hacia arriba llamaría «mejoría» a la taquipnea
de la neumonía. Por eso se prueba en **los dos extremos** de su rango medido (4,44 a 38,49 /min) y se dice cuál de
los dos hace verdadero un predicado.

**La anticipación es el caso más estrecho, y no por su definición.** Su predicado —frecuencia respiratoria por
debajo de 12— es cierto en **2 de los 25** casos del banco, y los dos son del opioide, que es justo la familia donde
la complicación anticipada **no puede ocurrir** (su propia declaración lo dice: la broncoaspiración no está
representada).

## 2 · El hallazgo que cambia la respuesta

| | casos | qué les pasa sin ninguna intervención |
|---|---:|---|
| empeoran | **12** | y **11** de los 12 ya en el **primer minuto** |
| no empeoran | **13** | y **ninguno** mueve un solo observable en **240** minutos |

**El doceavo que espera es la anafilaxia.** `anaphylaxis_29f` no mueve ningún observable con dirección favorable en
el primer minuto —su mecanismo tarda— y después cae de 84 a 55,6 mmHg de sistólica y de 0 a 2 de nivel de
consciencia. Es el único caso del banco cuyo deterioro **empieza después de llegar**.

**Lo que esto significa para el reconocimiento de estabilidad.** Reconocer la estabilidad de un paciente que **no
puede** empeorar no observa nada: la alternativa que el residente tendría que descartar no existe en el modelo. Y en
los 12 que sí pueden, el deterioro ya está en marcha al llegar. Así que no hay dónde poner un «se mantuvo estable
por sí mismo».

**Lo que esto NO es.** No es que los umbrales estén mal puestos. Bajar uno hasta que diera verde sería **fabricar la
oportunidad**, y es exactamente lo que el ciclo del punto 6 ya se negó a hacer con `preventing_deterioration`.

## 3 · Las tres que se declaran, y por qué necesitan un contrafáctico

`curricular_chain/stability_opportunities.py` es un **conjunto sucesor** de `CURR6-BANK-OPPORTUNITIES-1`: lo
**nombra** en `SUCCEEDS` y **no lo edita**, de modo que las ocho clases y los conteos que
`docs/PHASE7_BANK_OPPORTUNITIES.md` publicó no se mueven. Una prueba lo comprueba.

**La aportación estructural.** Una oportunidad cuya situación es la **ausencia** de un cambio no se puede evaluar en
un minuto suelto. «Se mantuvo», «no se deterioró» y «no respondió» son propiedades de una trayectoria **y de su
contrafáctico**. Por eso el predicado de este conjunto recibe **dos series alineadas** —el brazo y el control sin
intervención— y falla cerrado si no lo están. El conjunto anterior no podía expresarlas porque su predicado mira un
solo minuto de un solo curso.

| oportunidad | brazo | control | presente | aparece | qué prueba el control |
|---|---|---|---:|---|---|
| reconocimiento de estabilidad | `3B-M-A` | `3B-M-H` | 7 / 8 | **min 30** | que empeorar era posible: sin la conducta pierde perfusión y nivel de consciencia |
| prevención del deterioro | `3B-M-A` | `3B-M-H` | 4 / 8 | **min 75** | que la complicación está representada y **ocurre**: el control la alcanza en el mismo registro sellado |
| interpretación de ausencia de respuesta | `3B-M-F` | `3B-M-H` | 8 / 8 | min 15 | que la perfusión **no respondió**, y no simplemente «no cambió» |

**Nadie las movió.** Dos de las tres están `ABSENT` al empezar y pasan a `AVAILABLE` y luego a `SUSTAINED` por el
curso del control, sin que ninguna orden intervenga.

**Y ninguna existe sobre el control sin intervención** (0 de 8 en las tres): un predicado que diera verde en los
tres brazos no estaría leyendo la situación, estaría sellando.

**La prevención está en los DOS brazos tratados, y eso es correcto.** Tanto la reanimación con volumen y sangre
como el vasopresor solo conservan el nivel de consciencia que el control pierde. Decir que sólo lo crea una de las
dos conductas sería forzar un único curso correcto, que es lo que el punto 10 prohíbe.

**Lo que no se demuestra, y se dice en vez de afirmarse:** **ninguna de las tres se cierra** en este material. De
los diez escenarios sellados del caso, ninguno mejora la perfusión y después la pierde: o la mejora de forma
monótona o la pierde desde el principio. El cierre está declarado en `closes_when` y **no se ha observado**.

### 3.1 · La ausencia de respuesta, exacta en 16 de 16 lecturas

| caso | brazo | ganancia de presión | relleno, frecuencia cardíaca y respiratoria idénticas al control |
|---|---|---|:-:|
| `gi_bleed_57m` | `3B-M-F` | +10 a +16 mmHg | **8 / 8** |
| `gi_bleed_72f` | `3B-F-F` | +12 a +18 mmHg | **8 / 8** |

El vasopresor solo sube la presión y deja el relleno capilar, la frecuencia cardíaca y la respiratoria **idénticos**
a no hacer nada, **mientras el relleno sigue empeorando** (5,2 → 6,4 s en el varón). La ausencia de respuesta es el
hallazgo, no un dato que falte.

**La limitación viaja dentro de la declaración, no en una nota al pie.** La ausencia es exacta en la sala y el
núcleo común **no** coincide: mueve el relleno y la frecuencia (`TD-350`). Los dos motores **no responden, y no
responden distinto**. Esa frase está en `observation_limitations`.

## 4 · «No intervenir» no se lee en el libro de órdenes

Medido sobre el encuentro de desarrollo ya publicado (`clinical_trace_example`), en tres variantes del **mismo**
registro:

| variante | cómo se lee `action.orders` | estados de los cuatro retos |
|---|---|---|
| tal como está | evidencia | `R1-04` 3/3, `R2-01` 3/3, `R3-01` 3/3, `R2-04` 2 obs. + 1 no evaluable |
| libro vacío, **razonamiento intacto** | `THE_ENCOUNTER_RECORDED_IT_AND_IT_IS_EMPTY` | **idénticos** |
| libro vacío **y nada dicho** | `THE_ENCOUNTER_RECORDED_IT_AND_IT_IS_EMPTY` | `R2-01` 1/3, `R2-04` 1 obs. |

**La respuesta a la pregunta del encargo es sí:** un libro de órdenes vacío se lee como una **ausencia**, y se lee
**igual** haya explicado el residente por qué no intervino o no haya dicho nada. La decisión de no intervenir **no
es representable en el libro de órdenes** y sólo existe si la escribe. La propia declaración publicada ya lo
declaraba como limitación; esta medición lo confirma por una ruta independiente.

**Y la mitad buena de la misma medición:** **vaciar el libro de órdenes no cambia ningún estado**, mientras que
vaciar lo que el residente dijo sí los cambia. La lectura ya no depende de haber ordenado algo.

**Lo que esto no es.** No es que la no intervención se lea como desempeño insuficiente: **ningún estado empeora** al
vaciar el libro, y en particular `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY` no sube en ninguno de los cuatro retos. Es
que no se lee en absoluto.

## 5 · `TD-250` ya está resuelta, y el residuo es exactamente uno

El encargo pedía implementar un candidato reversible que separase la orden del razonamiento, sobre la base de que
«la regla conjuntiva está **medida y no adoptada**». **Eso dejó de ser cierto el 2026-12-28.** La decisión docente
de ese día lo resolvió —no con la regla conjuntiva, sino con las **seis clases de observación** y
`WEAK_FOR_REASONING = ("priority", "action.orders")`— y la deuda está cerrada como `TD-559`. **Implementar un
candidato ahora sería una tercera lectura de la misma decisión, y la fuente de verdad dice que eso no se hace en
silencio.** Así que se mide y se informa.

Medido sobre los 33 comportamientos del marco de Urgencia:

| | cifra |
|---|---:|
| comportamientos | 33 |
| con evidencia **exigible** | 30 |
| vinculados **sólo** a campos débiles | 2 |
| **observados por la orden a solas** | **1** |

El único es **`R1-07·b2`**, «Obtains a focused independent assessment or relevant corroboration», y es **el único de
los 33** cuya intención declarada es la `EXECUTION_OF_AN_ACTION`: obtener una valoración **es** ejecutar algo, y la
orden es evidencia de eso y de nada más. Es exactamente lo que el punto 10 dice que una orden es.

**El segundo vinculado sólo a campos débiles ya no queda observado por la orden.** `R2-04·b3` («Protects immediate
patient needs while working through uncertainty») sigue leyendo `priority` y `action.orders`, pero
`requirement_of` devuelve `required = ()` y `missing_for = CAUSAL_REASONING`: es un hueco, no un observado.

**Y un residuo de redacción, no de código.** El párrafo de `TD-559` que lo declara «un caso que NO cayó en la
regla» quedó **superado** por una cláusula posterior del **mismo** registro —«El que cambió de signo. `R2-04·b3`
pasó de observado a hueco»— unas doscientas líneas más abajo. No hay contradicción entre el código y la decisión:
hay un párrafo que el propio documento corrige más adelante, y quien lea sólo `TD-559` se llevará la cifra
equivocada. `TD-643`.

**Y la capa de la oportunidad tampoco atribuye.** Las tres declaraciones nuevas se comprueban **sobre sus propios
campos** `appears_when` y `closes_when`: ninguna orden abre ni cierra ninguna. No es una afirmación en prosa.

## 6 · La segunda familia: qué le falta al opioide

| | medido en `opioid_35m`, 240 minutos sin intervención |
|---|---|
| frecuencia respiratoria | 6,0 → **1,80** /min |
| saturación, consciencia, presión, relleno capilar | **no se mueven en absoluto** |
| lactato | 2,6 → 1,21 (**mejora**) |

**Qué le falta: que el deterioro llegue a algún sitio.** La hipoventilación no baja la saturación, no profundiza la
consciencia y no sube el lactato. Sin consecuencia aguas abajo no hay deterioro que prevenir ni ausencia de
respuesta que interpretar.

**Qué NO le falta: un control.** El conjunto sellado del opioide tiene 18 trayectorias verificadas por un lector
(`docs/revision/PHASE4_OPIOID_REVIEW_SET.json`). El material de comparación está; lo que falta es el mecanismo.

## 7 · Lo que **no** se declara, y por qué

Declarar una oportunidad que necesita un mecanismo inexistente sería simular una capacidad que no existe. Las cuatro
van a la hoja de ruta y **no** al conjunto:

| lo que no se declara | por qué no, medido | qué haría falta |
|---|---|---|
| reconocimiento de estabilidad sobre un paciente **sin tratar** | ningún caso del banco pudo empeorar y no lo hizo (§2) | una familia cuyo deterioro sea **condicional** y no automático |
| ausencia de respuesta al **broncodilatador** | su único escritor mueve `aux.mechanics_efficiency` y ningún observable la lee (`TD-600`, `TD-607`) | un contribuyente con un observable que lo lea |
| ausencia de respuesta a la **naloxona** | el piso de consciencia de llegada es irreversible (Enmienda 7) y nada aguas abajo se mueve (§6) | una consecuencia aguas abajo y un piso reversible |
| anticipación de una complicación **que ocurra** en el opioide | la broncoaspiración no está representada, así que la complicación no puede ocurrir ni dejar de ocurrir | la complicación representada |

**Dónde quedan, y por qué no en la hoja de ruta de mecanismos.** El encargo pide incorporarlas a
`curricular_chain/design_circuit.py :: roadmap`. **Ese módulo no existe en el repositorio**; la hoja de ruta real es
`test_curricular_physiology_matrix_analysis.roadmap_entries()`, que agrupa las necesidades **por observable que
ningún escritor certificado mueve**. Hoy **no corre**: un renombre del mismo día dejó rotos sus tres llamadores
(`TD-645`), así que ni siquiera se puede confirmar el conteo de 27 que el encargo cita. Y aunque corriera, estas
cuatro no tienen su forma: no son «ningún escritor mueve este observable», sino «el deterioro no llega a ningún
sitio» y «ningún caso pudo empeorar y no lo hizo». Por eso viven en
`curricular_chain.stability_opportunities.NOT_DECLARED` y en `TD-644`, con su clase y su razón.

## 8 · Lo que esta línea NO hace

- **No registra ninguna oportunidad en el banco**: son versiones candidatas de casos existentes.
- **No escribe ninguna firma docente.** `REVIEWED` es `None` y se dice que lo es; falsificar un `reviewed` es lo
  único que `observation_opportunities.verify_block` no perdona, y `TD-350` ya nombró ese campo como la firma.
- **No edita el conjunto publicado del punto 6** ni mueve ninguna de sus cifras.
- **No cablea ninguna pantalla** y no cambia lo que ve el residente.
- **No puntúa, no ordena y no juzga.** Los cuatro estados son del encuentro, no del residente, y una prueba
  comprueba que no hay vocabulario de juicio en ninguna declaración.
- **No implementa una tercera versión de la regla de `TD-250`**, que ya está resuelta.
- **No toca** `clinical_core/`, el lector, `validation/`, los baselines, `clinical_cases.py`, las concesiones, las
  instantáneas ni ningún registro sellado.
- **Sin IA, sin red y sin gasto**, medido sobre el AST de los tres módulos de esta línea.
