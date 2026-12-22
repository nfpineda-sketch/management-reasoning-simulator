# Fase 3 · La cadena de extremo a extremo: competencia → retroalimentación formativa

**Fecha:** 2026-12-21/22 (encargo docente del 2026-12-21; cierre el 2026-12-22) · **Rama:** `phase-3-competency-e2e`, desde `f0519b0`
(`phase-2-amendment-5-common-mechanisms`) · **Filas propuestas:** FD-E2E-01 a FD-E2E-13 · **Deuda:** `TD-203` a
`TD-206`

Continúa el ciclo de `phase-3-competency-cases` (FD-CURR-07 a 13,
`docs/PHASE3_COMPETENCY_CASE_CANDIDATES.md`), que declaró los seis candidatos y midió la **lectura**. Esta línea
**no añade candidatos**: demuestra, de forma ejecutable y medida, que la cadena del encargo del 2026-12-21 cierra
eslabón por eslabón **sobre un encuentro que el motor real juega**.

Esto **no aprueba ningún marco**, **no declara ninguna oportunidad**, **no genera ningún caso**, no llama a ningún
modelo y no cambia lo que ve el residente. **Ninguna lectura de esta línea aparece en pantalla**, el piloto con
residentes sigue pospuesto y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. No se tocaron `clinical_core/`, el
lector, los baselines, `validation/` ni ningún registro sellado de `docs/revision/`.

## 1 · Qué faltaba

Los seis candidatos miden la lectura: la competencia, los comportamientos, la declaración, el congelado, el
registro y los cuatro estados. Sus encuentros son **ficticios** y su propio registro lo dice: «los turnos están
autorados: ningún motor los produjo y ningún residente los escribió». De ahí que tres eslabones de la cadena no
estuvieran demostrados en ninguna parte:

| Eslabón | Antes de esta línea |
|---|---|
| **decisión del residente** | un texto escrito en un diccionario; no pasaba por el lector, ni por el libro de órdenes, ni por el motor |
| **respuesta fisiológica** | constantes vitales escritas a mano, turno por turno |
| **retroalimentación formativa** | no existía como pieza: la capa curricular devuelve estados y evidencia, y nadie los había puesto en la forma que una persona lee |

Lo que esta línea hace es cerrar esos tres sin reimplementar ninguno de los otros cuatro.

## 2 · El conjunto: dos, y por qué ésos

De los seis candidatos se eligieron **dos**. La razón de cada uno es lo que deja de estar demostrado si se quita,
y la razón de los otros cuatro es que **un encuentro real no añade nada a lo que ya demuestran**.

| Conjunto | Candidato · competencia · caso REAL | Lo único que demuestra |
|---|---|---|
| `E2E-R1-04-PULMONARY-EDEMA` | `CC-R1-04-PULMONARY-EDEMA` · R1-04 (año 1) · `pulmonary_edema_58m` | Los **tres** comportamientos caen en **tres grupos de campos distintos** del registro, así que un solo encuentro real cierra tres eslabones a la vez. Y es la familia cuya respuesta el motor produce de forma más visible **dentro** del encuentro —oxigenación, frecuencia respiratoria, trabajo respiratorio—, que es exactamente lo que la frase de oportunidad de R1-04 pide: una intervención cuyo efecto se puede anticipar y comprobar a la cabecera. |
| `E2E-R2-01-GI-BLEED` | `CC-R2-01-GI-BLEED` · R2-01 (año 2) · `gi_bleed_57m` | El **único** comportamiento ligado a la vez a una ruta de **evidencia** y a una de **contexto**, así que es el único conjunto donde la cadena tiene que mantener separada la integración propia del residente de la lectura que el encuentro le puso delante — y esa lectura ya **no** está escrita a mano: la calculó el motor. Es además la familia donde varias variables circulatorias se mueven de forma distinta bajo una misma decisión (seis campos, medidos abajo). |

Los cuatro que quedan fuera, con su razón:

- `CC-R1-06-HYPOGLYCEMIA` — lo que demuestra (declarar no vuelve observable un hueco de reflexión) es una
  propiedad de la **declaración** y del léxico, no del encuentro.
- `CC-R3-01-BRADYCARDIA` — lo que demuestra (una oportunidad no es una demostración) se mide aquí **sobre un
  encuentro real** y sin candidato aparte: `silent_resident` juega el mismo encuentro con un residente que no dice
  nada.
- `CC-R2-04-PULMONARY-EMBOLISM` — sus tres ligaduras nuevas leen casillas de razonamiento, que son palabras del
  residente; la parte que un encuentro real añade —la fisiología— no toca ninguna de las tres.
- `CC-R2-03-ACS` — su punto es que al registro le **falta** un campo. Un encuentro real no crea el campo que falta.

## 3 · La cadena, eslabón por eslabón

Cada eslabón pasa por el módulo que lo posee. Lo medido sobre `f0519b0`, con semilla fija `1234`:

| # | Eslabón | Módulo | Qué se midió | Qué quedó sin demostrar |
|---|---|---|---|---|
| 1 | competencia | `curricular_registry.emergency_medicine()` | R1-04 (año 1) y R2-01 (año 2); documento `VERIFIED`; la etiqueta es la del currículo | Ninguna **aprobación del marco**: `may_be_read_formatively` y `may_assess_competence` son dos decisiones docentes distintas y **ninguna** está concedida |
| 2 | comportamiento observable | `curricular_behaviors.bindings_of` | 3 + 3 comportamientos ofrecidos, **0 huecos** en estas dos competencias; 4 + 3 rutas, todas campos reales de un paso; la evidencia esperada se **deriva** de las ligaduras | El léxico sigue `PROPOSED_NOT_APPROVED` |
| 3 | oportunidad clínica | `evaluation_basis.freeze` + `observation_opportunities.resolve` | **Las dos configuraciones.** Contra el caso real: `not_reviewed` · `transition_fallback` · **no elegible** (declara `C1`, `C3`, `C4`, `C14`, `F1`, `TD1` y nada para la competencia). Contra la declaración del candidato: `yes` · `declared` · **elegible** | **La firma docente.** Es la **costura** de esta cadena y se dice en la §5 |
| 4 | decisión del residente | `family_parser` (congelado) → `order_pipeline` → `order_ledger` | 2 turnos por conjunto, 5 órdenes por conjunto, **5 de 5 ejecutadas**; procedencia del texto `RESIDENT_EXPRESSED`; cada orden con su id y su clase del libro; cuatro casillas de razonamiento registradas | **El residente.** Sus órdenes y sus palabras están escritas en el arnés; lo que no está escrito es lo que el simulador hace con ellas |
| 5 | respuesta fisiológica | `family_engine`, vía `pilot_acceptance.Encounter` | Minutos `[0→10, 10→20]` y `[0→15, 15→30]`; 6 y 5 cambios leídos en el edema, 5 y 6 en la hemorragia; **el contraste** (§4) | La fisiología del **núcleo común**: en esta rama la autoridad viva de presión de GI **no abre** (§5) |
| 6 | Management Trace | `clinical_trace.read` | `reads_the_same_events` ✔; **0** problemas estructurales; **0** afirmaciones del modelo; perfil `NONE` y **ningún campo** `MODEL_DERIVED` en todo el registro; dos corridas, los mismos bytes | Nada de esta cadena llega a una pantalla |
| 7 | retroalimentación formativa | `curricular_behaviors.read` + `formative_feedback` | **6** comportamientos `OBSERVED` en la cadena directa (3 + 3), con 4 · 2 · 2 y 2 · 2 · 2 piezas de evidencia y **2** de contexto en `R2-01·b1`; **0** frases de juicio; **0** totales; reflexión como fuente aparte | **Que alguien la lea.** Se construye y se inspecciona; ofrecérsela exige la aprobación del marco |

Y un eslabón más que el encargo no pedía y que la línea anterior declaró como limitación suya («nada de esta línea
se persiste»): **las tres capas persistidas**. Sobre un intento **real** de la base de cuentas que lleva los
eventos de este encuentro, `clinical_trace_store` escribe la representación (capa B) y la interpretación (capa C)
**una vez cada una**, idempotentes, con la interpretación ligada a la representación por su propio digesto y con
`events_digest` igual al de los eventos del intento. Ningún objetivo, ningún crédito y ninguna rúbrica cambian.

## 4 · Los controles negativos

Ninguna de las aserciones de arriba se afirma sin su contraprueba. Las que importan:

| Control | Qué comprueba | Resultado medido |
|---|---|---|
| **El contraste de la decisión** (`physiology_contrast`) | Que la respuesta fisiológica la produce el motor **a partir de la decisión**, y no está escrita | Mismo caso, misma semilla, **los mismos minutos**, distinta decisión → **9** campos distintos en el edema (`sbp`, `dbp`, `map`, `hr`, `spo2`, `respiratory_rate`, `work_of_breathing`, `respiratory_support`, `mental_status`) y **6** en la hemorragia (`sbp`, `dbp`, `map`, `hr`, `crt`, `respiratory_rate`) |
| **El arnés no nombra fisiología** | Que la afirmación «no escribe valores observables» es medible y no una promesa | Su código no contiene **ni uno** de los 14 campos que el encuentro muestra como literal, y los únicos números que lleva son los siete de los eslabones, el 0 y el 1 de los índices y la semilla |
| **El residente callado** (`silent_resident`) | Que una oportunidad no es una demostración, y que una ausencia no se lee como un juicio | El mismo encuentro real, el motor hace lo mismo: **1 `OBSERVED` + 2 `NOT_OBSERVED_DESPITE_AN_OPPORTUNITY`** en cada conjunto. El que sigue observado es el que lee **las órdenes**: una orden también es conducta. Ninguna razón dice «omisión» ni «falló» |
| **La decisión que el lector no reconoce** (`unreadable_decision`) | Que donde decidió el simulador no se lee conducta | `unrecognized_order` en el turno, el registro lo dice, `not_executed`, y el lector **no se tocó** |
| **El caso real sin declaración** | Que la compuerta de la oportunidad es real | `transition_fallback` · `not_reviewed` · no elegible, con la base igualmente `frozen` |
| **La declaración sin firma** | Que el verificador la rechaza por eso y sólo por eso | Problemas de la declaración propuesta: todos sobre `reviewed` |
| **El evento alterado** | Que la representación está ligada a la evidencia que leyó | Cambiar una palabra de un evento → `reads_the_same_events` pasa a `False` |
| **La semilla** | Que la reproducibilidad no es una tautología | Con otra semilla el encuentro es **otro**; con la misma, los mismos bytes |
| **La frase de juicio** (`judgment_problems`) | Que la retroalimentación no puede asignar | Inyectar «el desempeño fue satisfactorio y la conducta, correcta» → la guarda la caza. Y **lo citado no se vigila**: unas palabras del residente que digan «mi lectura fue incorrecta» no son un problema, porque son suyas |
| **El total** (`total_problems`) | Que no hay puntaje, nivel ni tabla | Un número bajo una clave de total se caza; un número de **paso** no |
| **La compuerta de la oferta** | Que construir la lectura y ofrecérsela a alguien son dos cosas | Con el marco en `NOT_APPROVED`, `offer=True` **falla cerrado**; con una aprobación hipotética construida en memoria, la misma lectura sí se ofrece — y el marco real sigue `NOT_APPROVED` después |
| **El marco provisional** | Que Interna / Hospital Medicine no lee la evidencia de ningún encuentro real | `clinical_trace_store.interpret` lo **rechaza** antes de escribir nada, y el intento conserva sólo la interpretación del marco verificado |
| **El encuentro sin cerrar** | Que una evidencia que no es final no se representa | `TraceStoreError`, y cero filas |
| **El año de formación** | Que el intento vive bajo el reto de la propia competencia | Un residente de año 1 **no** puede abrir un intento de R2-01 |

## 5 · Hallazgos materiales

### 5.1 · La costura de esta cadena es una firma, y está medida en las dos direcciones

El encuentro que esta cadena juega es de un caso **real** del banco; la declaración que abre la compuerta de la
oportunidad es la del **candidato**. No se forzó lo contrario: `observation_opportunities` lee la declaración
congelada con el encuentro, y el repositorio **rechaza** registrar la del candidato bajo el id de un caso que ya
existe («un candidato nunca ensombrece uno»). Así que la cadena se mide en las dos configuraciones y la diferencia
queda a la vista: **con la declaración, la oportunidad abre; sin ella, no**, y entre las dos no cambia ni una
línea de código ni un minuto del encuentro. Lo único que falta entre una y otra es que una persona docente revise
y declare la oportunidad para ese caso. Esa es la costura, y no se tapa.

### 5.2 · La autoridad viva de desarrollo de presión de GI no abre en esta rama, por el linaje y por nada más

Medido, no supuesto, y sin poner ninguna bandera en el proceso: con la configuración de desarrollo publicada,
**9 de las 10 condiciones** de la compuerta se cumplen para `gi_bleed_57m` y la que falla es **una sola**,
`phase2_digest`, con la razón que la compuerta misma da: *«the live common core PHASE2_AMENDMENT_5 is not a
certified member of the core lineage: CANDIDATE»*. Es la conducta que el charter describe —la compuerta de linaje
exige que el núcleo activo sea un miembro **certificado**— y es el estado declarado de una enmienda bajo
certificación, no un defecto.

Consecuencia para esta cadena, dicha en vez de dejarse descubrir: **toda la fisiología de los dos conjuntos la
produce el motor de familias heredado**, que es la única autoridad en tiempo de ejecución. La cadena está escrita
para volver a correrse sobre `gi_bleed_57m` cuando el linaje vuelva a estar certificado, y entonces la respuesta
del eslabón 5 vendría del núcleo común; hoy no viene de ahí y el registro no lo insinúa.

### 5.3 · `reassessment.timing` sólo lleva evidencia junto con una limitación

`TD-198` (FD-CURR-12) registró que ese campo es la lectura que el **encuentro** hace de las palabras de tiempo y
que se queda vacío. Medido ahora sobre el motor real, el mecanismo es más preciso y peor:

- «Reassess in 20 minutes.» — el lector congelado la reconoce como orden de reevaluación, el reloj avanza
  **exactamente** los 20 minutos que el residente nombró, la capa de semántica del tiempo **no tiene nada que
  anotar**, y `reassessment.timing` queda **vacío** (`UNKNOWN`), sin ninguna limitación en el paso.
- «Recheck the vital signs in 20 minutes.» — ésta **sí** llena el campo (`{"rule": "vital_signs", "minutes": 20}`,
  `OBSERVED`)… y el mismo paso queda con una limitación `unrecognized_order`, porque el lector no reconoce esa
  cláusula como orden.

Es decir: **en un encuentro real, el único de los dos textos que llena ese campo es el que el lector no entiende**.
El campo no mide «el residente nombró un tiempo»: mide «la capa de semántica del tiempo tuvo que intervenir». Una
declaración que nombre `reassessment.timing` como su evidencia esperada puede quedarse sin ella por una razón que
no tiene nada que ver con la conducta — y la mitad que sí es del residente (`reassessment.resident`) está, por lo
que el comportamiento igualmente se lee observado. La evidencia de que el encuentro **respetó** el tiempo está en
`decision_minute`, `response_minute` y `advance_minutes`, que el léxico no lee.

**Qué se hizo:** medirlo y declararlo. **Qué no:** tocar el lector, que está congelado y cuyo estado aceptado es su
segundo sucesor. Queda como `TD-203`, que refina `TD-198`.

### 5.4 · Una orden también es conducta, y eso cambia lo que significa una ausencia

En el control del residente callado, uno de los tres comportamientos de cada competencia sigue `OBSERVED`: el que
está ligado a `action.orders`. No es un accidente del control: es que el registro conserva **lo ejecutado** además
de **lo expresado**, y la capa curricular lee los dos. Un residente que no escribe una palabra deja igualmente
evidencia de la conducta que el libro de órdenes registró. La consecuencia práctica es que un conteo de estados
**no** se puede leer como «cuánto dijo»: dos de los seis comportamientos de este conjunto no dependen de que el
residente escriba nada.

## 6 · La retroalimentación formativa: qué es y qué no puede ser

`formative_feedback` devuelve, **por comportamiento y nunca agregado**: el estado que la capa curricular resolvió,
su significado en las palabras del propio repositorio (`curricular_behaviors.STATE_MEANING`), una frase formativa
declarada por estado, la evidencia que el registro conserva con su paso, su ruta y su procedencia —y, para las
casillas del residente, **cómo** llegó cada palabra al registro—, lo que el encuentro mostró alrededor (mostrado y
**nunca** contado como la conducta), la clase de cada ausencia, la oportunidad tal como la compuerta la resolvió, y
los pasos donde decidió el simulador. La reflexión posterior viaja como la **fuente distinta** que es.

Lo que no puede ser, y no se le deja a la honestidad de quien la escriba:

- **ninguna frase propia suya contiene una palabra de juicio** — `judgment_problems` mide 37 palabras sobre las
  frases que este módulo escribe, y **sólo** sobre ésas: lo citado del currículo y lo citado del residente no se
  vigilan, porque vigilarlos sería vigilar a la persona equivocada;
- **ningún total, ningún nivel, ninguna comparación** — `total_problems` caza un número bajo cualquier clave que
  parezca un total; el texto dice «aquí no hay suma, ni orden, ni comparación con nadie»;
- **no se le ofrece a nadie** — `offer=True` falla cerrado mientras el marco no tenga la decisión docente de
  lectura formativa, y hoy no la tiene;
- y dice, en sus propias palabras, que **una ocasión de observación no demuestra desempeño** y que **la falta de
  ocasión o de evidencia no es desempeño insuficiente**.

Los textos en español de este módulo **no están aprobados por docentes** y **no llegan a ninguna pantalla**. Rige
TD-46 para cualquier texto que llegue a una: eso queda como `TD-204`.

## 7 · Lo que esta línea no hizo

Sin fisiología nueva, sin parámetro elegido ni calibrado, sin tocar `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, y la compuerta de GI se **midió** sin abrirse ni dejar una
bandera puesta); **sin aprobar ningún marco** —la lectura formativa y el instrumento de evaluación siguen siendo
dos decisiones distintas y ninguna está concedida—; **sin promover** Interna / Hospital Medicine, que sigue
provisional y que esta línea **comprueba** que no puede leer la evidencia de un encuentro real; sin generar ningún
caso ni llamar a ningún modelo; sin añadir nada al banco; sin puntaje, ranking ni tabla de posiciones; sin cambiar
la puntuación; sin cambiar lo que ve el residente; sin iniciar el piloto; sin PR, merge ni despliegue.

**Un cambio de alcance sí hay que declararlo:** esta línea **persiste** la representación y la interpretación de un
encuentro en una base de cuentas **de prueba** que las pruebas crean y destruyen. No toca ninguna base real,
ningún intento real y ninguna fila de ningún encuentro; lo que demuestra es que el contrato de persistencia
funciona sobre eventos reales, que es justo lo que la línea anterior declaró que no había demostrado.

## 8 · Lo que sigue faltando para usar esto con residentes

Las **seis** faltas que `test_competency_case_candidates.still_missing()` ya mide, sin cambios y ninguna
consecuencia de otra: la firma docente de la oportunidad, los 12 campos de autoría clínica del constructor real, la
revisión curricular, la validación clínica, las **dos** aprobaciones del marco y la decisión del piloto, que no es
un estado de ninguna máquina. Más las cuatro que esta línea añade y declara en vez de dejar que se descubran:

- **el residente es ficticio** (§3, eslabón 4): un residente humano es la decisión del piloto, pospuesta;
- **la declaración es la del candidato y el caso es real** (§5.1): la costura es una firma docente;
- **la fisiología es la del motor heredado** (§5.2): el núcleo común no interviene en esta rama;
- **nada de esto aparece en pantalla**: ningún módulo de la aplicación importa estos dos archivos, y una prueba lo
  mide sobre el repositorio entero.

## 9 · Dónde está

- `test_competency_e2e_chain.py` — el arnés: la decisión del residente unida al turno real del motor, los dos
  conjuntos, las dos configuraciones de la oportunidad, la retroalimentación formativa con sus dos guardas, los
  controles y la persistencia de las tres capas. **No escribe ni un valor fisiológico**, y una prueba lo mide
  sobre su propio código.
- `test_phase3_competency_e2e.py` — la demostración: **35** pruebas deterministas, sin IA, cada eslabón con su
  control negativo.

Los dos se llaman `test_*` a propósito, por lo mismo que `test_competency_case_candidates.py`: las dos guardas que
cuentan los módulos raíz de la aplicación —el conteo sellado de `test_phase3_tone_review_records.py::test_c2` y el
aislamiento de `test_shadow_core_isolation.py`— excluyen ese prefijo. Medido: ninguno de los dos entra en
`application_modules()`, que en esta rama cuenta 350. Ninguno importa nada de `clinical_core`.
