# Incorporar una especialidad: medido en archivos, y el puente con la fisiología (2026-12-29)

**Estado: implementado y probado. Ningún documento oficial verificado, ningún currículo escrito, ningún marco
aprobado, ninguna etapa concedida, ningún caso escrito.** Rama `phase-8-curriculum-specialties`, desde
`clinical-encounter-v0.13` (`93294913`). Arneses: `test_curriculum_specialty_onboarding_analysis.py` (**25** pruebas)
y `test_curricular_physiology_bridge_analysis.py` (**24** pruebas). Infraestructura nueva, dentro del paquete:
`curricular_chain/decisions.py` y `curricular_chain/physiology_capability.py`. Censo de módulos raíz **sin mover: 369**.
*[2026-12-29, segundo ciclo: tercera especialidad, catorce etapas, la prueba byte a byte y
`curricular_chain/design_circuit.py` con su arnés `test_curricular_design_circuit.py` (**23** pruebas), registrado
aparte en `docs/PHASE8_CURRICULAR_DESIGN_CIRCUIT.md`. El censo sigue en **369**: el módulo nuevo vive en el paquete
y el arnés es un `test_`.]*

Encargo del 2026-12-29, punto 7, literal:

> «Avanza sustantivamente durante esta noche con **Medicina Interna y Hospital Medicine**. Investiga los documentos
> curriculares oficiales, **verifica sus fuentes** y prepara los marcos candidatos con trazabilidad. **Consolida la
> infraestructura** para incorporar posteriormente **pediatría, urología** y otras especialidades. **Quiero que
> agregar una especialidad sea principalmente un proceso de incorporación curricular y diseño de casos, no la
> construcción de una nueva aplicación.** Continúa desarrollando la **generación de casos a partir de competencias**.
> Vincula ese proceso con la **matriz de capacidades fisiológicas** para identificar qué casos pueden construirse con
> los mecanismos existentes y cuáles necesitan capacidades nuevas.»

---

## 0 · Lo primero: la red rechazó los dos sitios oficiales

Se intentó **una vez** cada uno, como el encargo indica, y no se insistió:

```
$ curl -sS -o /dev/null -w '%{http_code}' https://www.acgme.org/
curl: (56) CONNECT tunnel failed, response 403
$ curl -sS -o /dev/null -w '%{http_code}' https://www.hospitalmedicine.org/
curl: (56) CONNECT tunnel failed, response 403
```

Texto exacto del proxy:

```
www.acgme.org:443 — connect_rejected, HTTP 403 (this session's network settings don't allow this host)
www.hospitalmedicine.org:443 — connect_rejected, HTTP 403 (this session's network settings don't allow this host)
```

### La segunda ronda, más ancha: **18 hosts**, y 16 rechazados

El encargo del mismo día pidió intentarlo por **rutas permitidas** —almacenamiento, otro subdominio, un PDF servido
desde otro sitio— antes de darlo por bloqueado. Se hizo, en tres tandas acotadas y con la ronda cerrada después:

| host | código | qué es |
|---|---|---|
| `www.acgme.org`, `acgme.org` | **403** `connect_rejected` | el sitio oficial |
| `www.hospitalmedicine.org`, `hospitalmedicine.org` | **403** `connect_rejected` | el sitio oficial |
| `inte.acgme-i.org`, `prep2.acgme.org` | **403** `connect_rejected` | subdominios de la propia ACGME que sirven el mismo PDF |
| `www.abim.org` | **403** `connect_rejected` | la ABIM, coautora de los *Milestones* de Interna |
| `cdn.mdedge.com`, `www.journalofhospitalmedicine.com` | **403** `connect_rejected` | la editorial del *Journal of Hospital Medicine*, donde se publicó la revisión de 2017 |
| `shmpublications.onlinelibrary.wiley.com`, `onlinelibrary.wiley.com` | **403** `connect_rejected` | la editorial actual de la revista |
| `pmc.ncbi.nlm.nih.gov`, `www.ncbi.nlm.nih.gov`, `europepmc.org`, `doi.org` | **403** `connect_rejected` | repositorios y resolución de DOI |
| `web.archive.org` | **403** `connect_rejected` | archivo (y no habría sido una fuente oficial) |
| `s3.amazonaws.com` | **307** | alcanzable, pero es el **endpoint genérico**: sin un bucket y una clave que sirvan estos documentos, no hay nada que pedirle |
| `storage.googleapis.com` | **400** | alcanzable, y lo mismo |

Texto exacto del proxy en los 16: `connect_rejected, HTTP 403 (this session's network settings don't allow this
host)`. Por la otra ruta disponible —el `WebFetch` de primera parte, que no pasa por el mismo proxy—
`www.acgme.org` contestó `getaddrinfo ENOTFOUND`, es decir que el host **no resuelve** porque está fuera de los
dominios permitidos de la sesión. **Los dos únicos hosts alcanzables son endpoints de almacenamiento genéricos**, y
adivinar nombres de bucket es exactamente lo que el propio entorno pide no hacer. Ahí se detuvo: no se siguió
probando hosts.

La búsqueda web del lado del servidor **sí** responde, y se usó para **una sola cosa**: localizar dónde vive cada
documento oficial, que es lo que necesita quien lo vaya a verificar. **De ahí no salió ni una competencia, ni un
conteo, ni una cita**: un resumen de búsqueda mediado por un modelo no es una fuente, y este repositorio no declara
verificado un documento que nadie abrió. Los localizadores que confirmó ya estaban en
`docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md`, incluido que el candidato 5 es el artículo de **metodología** y que el
compendio completo es el suplemento *J Hosp Med* 12(4) Suppl 1. No se escribió nada nuevo en la recopilación.

**Consecuencia, dicha sin rodeos:** los *ACGME Internal Medicine Milestones*, su *Supplemental Guide* y las *Core
Competencies in Hospital Medicine* de la SHM **no se abrieron**. Ninguno se declara verificado, ninguna competencia
suya se escribió y los dos programas siguen `PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM`, con
`may_read_evidence = False`. «Investiga los documentos oficiales y verifica sus fuentes» **no se pudo hacer** en este
entorno, y nada de lo que sigue lo sustituye: la verificación formal sigue preparada
(`curricular_source_verification.py`, seis pasos, `attest` que no registra) y **sin hacer**. Lo que sí se hizo es lo
que no depende de la red, que es lo que el punto 7 pide a continuación y resultó ser la parte sustantiva.

---

## 1 · Qué cuesta hoy incorporar una especialidad: **0 módulos, 2 archivos de datos**

La pregunta del encargo tenía dos respuestas publicadas, las dos ciertas y ninguna suficiente:
`curricular_registry.adaptability` contesta «una declaración», y `test_curriculum_specialty_scaling_analysis` mide que
la cadena de **10** módulos del motor y de la observación es una sola y que **0** ramifican por especialidad. Las dos
miran **la lectura de evidencia**. Incorporar una especialidad es más: declararla, vincular sus comportamientos,
nombrar sus huecos, recorrer el circuito, aparecer en la pantalla docente, contestar a la escalera de seis etapas,
autorizar su uso de desarrollo, medir su necesidad curricular y cruzarla con la matriz de capacidades fisiológicas.

`test_curriculum_specialty_onboarding_analysis.py` recorre **las catorce etapas** con **tres especialidades
nuevas** —pediatría, urología y anestesiología—, declaradas **sólo como datos** en un directorio temporal, y cuenta
cuántos archivos tendría que editar una persona. Resultado, con 14 etapas × 3 especialidades = **42 celdas**:

| escenario | archivos de datos | **módulos a editar** | funcionó | rechazado por una compuerta |
|---|---|---|---|---|
| documento provisional | 3 | **0** | 30 | 12 |
| documento verificado | 3 | **0** | 36 | 6 |
| verificado + decisión de uso | 4 | **0** | 38 | 4 |

*[2026-12-29, segundo ciclo: la medición se hacía con **dos** sondas y **trece** etapas (26 celdas: 20/6, 24/2,
25/1). La tercera especialidad —anestesiología, que el encargo añadió— costó **una constante y una entrada en una
tabla de datos**, las dos en el propio arnés, y la etapa catorce es el circuito de diseño de
`docs/PHASE8_CURRICULAR_DESIGN_CIRCUIT.md`. Las cifras de arriba son las del recorrido completo de hoy.]*

### Las dos pruebas que esta medición ganó en el segundo ciclo

1. **Las tres sondas se comportan igual, celda por celda.** Se compara el vector completo de las catorce etapas de
   las tres: si un solo módulo ramificara por especialidad, no podrían ser iguales. La única diferencia admitida
   está en el escenario autorizado, donde la decisión docente **nombra** a una sola sonda: ahí difieren **dos**
   etapas —el alcance de uso y el circuito de diseño—, y la segunda es **consecuencia** de la primera, porque el
   paso del caso tiene compuerta de autorización. Las dos sondas sin decisión siguen siendo idénticas entre sí.
2. **Una especialidad que este repositorio no declara en ninguna parte resuelve los seis pasos del circuito de
   diseño** con sus dos archivos de datos y una oportunidad declarada: documento, competencia, comportamiento,
   oportunidad, capacidades fisiológicas y diseño del caso, sin un módulo editado. Y sigue sin obtener nada: el caso
   no se escribe, no se registra, nadie lo ha revisado y no es utilizable con ningún residente.
3. **Incorporar tres especialidades no cambia un byte del repositorio**, medido y no deducido: huella SHA-256 de
   **cada** `*.py` del árbol (1 469) y de **cada** archivo de `docs/revision/` (270) antes y después de recorrer los
   tres escenarios completos. Ningún archivo nuevo, ninguno perdido, ninguno con otro contenido. La prueba anterior
   contaba los archivos que una persona tendría que editar; ésta comprueba la otra mitad.

Las seis celdas rechazadas del caso provisional son **la respuesta correcta y no un fallo**: un documento que nadie
verificó no construye marco de lectura, no lee un encuentro y no resuelve el eslabón del documento. El control va en
las dos direcciones, porque el rechazo sólo significa algo si la misma declaración, verificada, **sí** lee: con el
documento verificado se construyen **3 criterios** desde sus comportamientos ligados y se leen **3 criterios** del
registro sellado de ejemplo.

Medición de la cadena de los seis eslabones, y la diferencia es exactamente el documento:

* **verificado: 3 de 6** eslabones resueltos con su evidencia (documento, competencia, comportamiento observable);
* **provisional: 2 de 6** — falta el del documento;
* los tres últimos (oportunidad, evidencia del Management Trace, retroalimentación) quedan **declarados ausentes** en
  los dos casos, porque la especialidad todavía no tiene caso, encuentro ni retroalimentación.

### Las dos reparaciones, que son estructurales y no escriben currículo

Antes de esta línea, dos etapas **sí** exigían editar un módulo, y se repararon:

1. **La decisión docente de alcance de uso.** Vivía sólo en el diccionario `FACULTY_USE_DECISIONS` de
   `curricular_registry.py`, así que autorizar a una especialidad a derivar casos sintéticos exigía editar un módulo —
   y quien toma una decisión docente no es quien edita módulos. Es el mismo defecto que `TD-526` cerró para la
   declaración, un paso más allá en la cadena. Ahora `curricular_chain/decisions.py` la acepta como **archivo**, por
   una puerta con los **mismos cinco campos** que exigen la escalera y `APPROVAL_DECISION_FIELDS` (comprobado por
   prueba, no por comentario), el **mismo** rechazo de marcadores de posición que la entrada curricular (importado,
   no reescrito), fecha ISO que no está en el futuro, y `scope` que **nombra** al programa.
2. **La medición de la necesidad curricular.** `curricular_chain.candidates.needs()` traía el programa escrito
   dentro. Ahora es `needs(program=...)`, con el de referencia **por omisión**, de modo que la respuesta publicada de
   Urgencia (11 competencias, las 3 del motor heredado sin contexto clínico) **no cambia**.

### Lo que esa ruta **no** puede conceder, por construcción

`curricular_chain/decisions.py` rechaza **por nombre** los **8** valores que no le corresponden: los **2** niveles de
aprobación que conceden algo —leer formativamente y evaluar competencia; el tercero, `NOT_APPROVED`, no concede
nada— y las **6** etapas de la escalera. La prueba mide que los **8 de 8** se rechazan con su motivo escrito, y que la
lista coincide con `curricular_registry` y con `test_curriculum_stage_ladder_analysis.STAGES` en vez de derivar. Dos propiedades más, medidas:

* una decisión cuyo `scope` nombra a otro programa **no concede nada** aquí;
* con la decisión puesta, una especialidad cuyo documento nadie verificó **sigue** sin poder derivar casos:
  `use_scope` sí, `may_read_evidence` **no**, `may_be_used_for_synthetic_cases` **no**. La ruta de datos **no puede
  saltarse la verificación del documento**.

Y el estado de hoy: **el directorio de decisiones no existe y no hay ningún archivo entregado**. Leerlo devuelve cero
decisiones y cero rechazos; la decisión de Urgencia (`FD-CURR4-01`) sigue donde estaba, escrita en el módulo, y las
decisiones escritas en el módulo **mandan** sobre un archivo. Las seis etapas siguen `NOT_GRANTED` para los tres
programas declarados y para las dos sondas.

### Lo que se dejó como edición de módulo, con su motivo

| etapa | archivo | por qué se dejó |
|---|---|---|
| derivar un candidato desde la pantalla docente | `curricular_chain/ui.py :: page()` | es una **pantalla**, y **no es alcanzable desde la aplicación**: la compuerta curricular se retiró de `app.py` el 2026-12-22 por el aislamiento (`TD-446`). Cambiarla pide el procedimiento de UX antes/después y no entra en el costo real de incorporar una especialidad hoy. |
| la tabla fisiológica publicada | `test_curricular_physiology_matrix_analysis.py :: NEEDS` | una tabla publicada no se reescribe para una especialidad que nadie verificó. El puente la **reutiliza** y deja que otra especialidad declare la suya, o conteste `NOT_DECLARED`. |

### Dos propiedades del código nuevo, medidas sobre su AST

`curricular_chain/physiology_capability.py` importa **sólo** `__future__` y `typing`; `curricular_chain/decisions.py`
importa `curricular_intake`, `datetime`, `json`, `os`, `pathlib` y `typing`. Ninguno importa un módulo `test_*` ni
`clinical_core`, y ninguno ramifica por especialidad. No es una formalidad: por un módulo de análisis importado desde
el paquete curricular la aplicación alcanzó el núcleo en `TD-446`, y por eso **la medición se inyecta**.

---

## 2 · El puente con la matriz de capacidades fisiológicas

### 2.1 · La regla que impide inventar currículo

`curricular_chain/physiology_capability.py` generaliza el puente que la matriz de Urgencia ya tenía. Lo que una
competencia necesita que se mueva **se declara**, con su procedencia, y **jamás se infiere de su texto**:

* `COMPETENCY_DECLARATION` — lo declaró quien llenó la entrada curricular, que es quien abrió el documento oficial.
  Es la **única** procedencia que habla por el documento, y **manda** sobre la siguiente (probado).
* `REPOSITORY_DECLARATION` — lo declara una tabla que **este repositorio publicó**, deducida del enunciado. No es lo
  que dice el documento, y se nombra así para que nadie lo lea como si lo fuera.
* `NOT_DECLARED` — **nadie lo ha dicho**. No es «bloqueada», no es cero y **no genera entrada del roadmap**: lo que
  falta es una declaración curricular, no un mecanismo.

Y sin medición de qué mueve la familia el veredicto es `NOT_MEASURED`, **nunca** una suposición.

### 2.2 · El cruce: qué casos pueden construirse hoy

`test_curricular_physiology_bridge_analysis.py` cruza las **dos** mediciones que ya existían y no rehace ninguna: la
fisiología de `test_curricular_physiology_matrix_analysis.by_family` y el plano de
`test_case_opportunity_blueprint_analysis.coverage`. **Son dos motores distintos y no se difuminan**: la fisiología
se mide sobre el **núcleo común en sombra y sin autoridad** (`COMMON_CORE_RUNTIME_AUTHORITY = False`, comprobado en
la prueba) y el soporte de intervenciones sobre el **motor heredado**, que es el único que corre.

**132 celdas** (11 competencias × 12 familias del banco):

| veredicto | celdas |
|---|---|
| `BUILDABLE_WITH_THE_MECHANISMS_AND_THE_INTERVENTIONS_THAT_EXIST` | **7** |
| `THE_PHYSIOLOGY_IS_THERE_AND_NO_ALTERNATIVE_TRAJECTORY_HAS_BEEN_RUN` | **8** |
| `NEEDS_A_PHYSIOLOGICAL_CAPABILITY_THAT_DOES_NOT_EXIST` | **117** |
| `NOBODY_HAS_DECLARED_WHAT_THIS_COMPETENCY_NEEDS_TO_MOVE` | **0** |

Por familia:

| familia | construible | fisiología sí, trayectorias no | necesita capacidad |
|---|---|---|---|
| `gi_bleed` | **7** | 0 | 4 |
| `acs` | 0 | 3 | 8 |
| `pulmonary_embolism` | 0 | 4 | 7 |
| `pulmonary_edema` | 0 | 1 | 10 |
| `asthma`, `opioid` | 0 | 0 | 11 cada una |
| `anaphylaxis`, `bradycardia`, `hypoglycemia`, `pneumonia`, `renal_colic`, `trauma` | 0 | 0 | 11 cada una |

Tres hallazgos materiales:

1. **Todo lo construible está en una sola familia**, y es la única con trayectorias alternativas corridas y revisadas:
   la hemorragia digestiva. Dentro de ella, **7 de las 11** competencias, exactamente aquellas cuya fisiología el
   núcleo cubre entera.
2. **El núcleo no llega a la mitad del banco**: `anaphylaxis`, `bradycardia`, `hypoglycemia`, `pneumonia`,
   `renal_colic` y `trauma` —**6 de 12** familias— no tienen **ningún** escritor certificado del núcleo común, así que
   ninguna de las once competencias puede ejercitarse ahí por la vía del núcleo.
3. **Las 8 celdas de `acs`, `pulmonary_embolism` y `pulmonary_edema` no esperan un mecanismo**: esperan que alguien
   corra y revise una segunda trayectoria de manejo. Lo que falta ahí es trabajo de desarrollo, y la distinción
   importa porque las dos cosas se arreglan de maneras distintas.

**33 entradas del roadmap fisiológico**, una por familia y observable que ningún escritor certificado mueve, cada una
con las competencias que la esperan. Una prueba mide que ninguna necesidad contiene una magnitud: lo único con
dígitos que puede nombrar es el código de una competencia o el nombre del observable.

### 2.3 · Los tres programas declarados

Esta tabla mide sobre las **6** familias que el núcleo alcanza (no sobre las 12 del banco), y cuenta una entrada de
roadmap **por celda**; las **33** de §2.2 son las mismas necesidades agrupadas por familia y observable sobre las 12.

| programa | documento | competencias | celdas | procedencia del requisito | ejercitables | entradas de roadmap |
|---|---|---|---|---|---|---|
| Medicina de Urgencia | verificado | 11 | 66 | 66 `REPOSITORY_DECLARATION` | **15** | 51 |
| Medicina Interna | provisional | 1 | 6 | 6 `NOT_DECLARED` | 0 | **0** |
| Hospital Medicine | provisional | 1 | 6 | 6 `NOT_DECLARED` | 0 | **0** |

Las dos especialidades provisionales dan **cero** entradas de roadmap, y eso es la regla funcionando: una
declaración que falta no es un mecanismo que falte. Cuando alguien abra los documentos oficiales y llene la entrada,
sus requisitos entrarán como `COMPETENCY_DECLARATION` y el cruce contestará sin tocar una línea de código.

---

## 3 · Generación de casos a partir de competencias

`curricular_chain.candidates.from_competency(program, code, family=..., moves=..., published=...)` es la ruta que
**empieza por la competencia** en vez de por una configuración escrita. Reutiliza `curricular_program.propose` tal
cual (probado: la especificación es **idéntica**) y le añade la mitad que le faltaba, que es si el simulador de
verdad mueve lo que esa competencia necesita observar. **Falla cerrado en tres sitios**:

* sin la decisión docente de alcance de uso y el documento verificado, `NotAuthorized` (probado sobre los dos
  programas provisionales);
* sin requisito declarado, `NOT_READY` con `MISSING_A_DECLARATION` y **sin** entrada de roadmap;
* sin medición entregada, `NOT_READY` con `MISSING_A_MEASUREMENT` — esta capa no la inventa.

Lo que falta se nombra **por separado**, en cuatro clases con su significado escrito, para que nadie lea un hueco
curricular como uno de fisiología: declaración, mecanismo, medición y pluralidad de manejos demostrada. Sobre la
hemorragia digestiva la ruta da **7 `READY` y 4 `NOT_READY`**, exactamente las mismas celdas que el cruce llama
construibles (probado: si no coincidieran, una de las dos rutas estaría midiendo otra cosa). Sobre el asma, **0
`READY`**, y las 11 declaran **las dos** carencias por separado.

`READY` dice que el caso **podría escribirse** con lo que existe. Nada se escribió: `written`,
`registered_anywhere`, `reviewed_by_anybody` y `usable_with_residents` son **falsos**, y `clinical_cases.variant_by_id`
levanta para el identificador (probado).

---

## 4 · Verificación

| suite | resultado |
|---|---|
| `test_curriculum_specialty_onboarding_analysis.py` | **22 pruebas, verdes** |
| `test_curricular_physiology_bridge_analysis.py` | **24 pruebas, verdes** |
| `test_clinical_trace.py test_curricular_behaviors.py test_curricular_capabilities.py test_shadow_core_isolation.py` | **75 pruebas, verdes** (50 s) |
| los dos arneses + el bloque exigido + entrada, registro, programa, cadena, escalera, rechazo provisional y generación sintética (13 módulos) | **276 pruebas, verdes** (49 s) |
| todo el bloque curricular, de casos y de generación (48 módulos) | 435 pasan, 3 saltadas, **13 fallan** |

**Las 13 fallas son previas a esta línea y ninguna es suya.** Se comprobó dejando el árbol exactamente como estaba —
las tres ediciones revertidas y los cuatro archivos nuevos retirados— y corriendo los mismos módulos: **las mismas 13,
con las mismas cifras**. Son deriva de conteos publicados, en `test_curricular_gap_closure` (2),
`test_curricular_gap_kind` (3), `test_curricular_internal_medicine` (4), `test_curricular_strategy_space` (1),
`test_curriculum_specialty_separation` (2) y `test_curricular_circuit` (1): `30 == 29`, `15 == 13`, `18 == 16`,
`48 == 39`, `9 == 7`, `3 == 4`.

*[2026-12-29, segundo ciclo: **nadie tiene que cerrarlas, y la frase anterior se corrige**. No son «de otra línea
sobre la misma rama»: ya están **cerradas aguas arriba**. Los mismos seis módulos corridos sobre la cabeza de
`clinical-encounter-v0.13` (`1d836168`) dan **104 pasan, 0 fallan**; esta rama salió de `93294913`, que es un
ancestro, y **nació con ellas**. Los commits que las cerraron son `5bd5fd24`, `c87dbdeb` y `708ec14e`, de las líneas
de mecanismos. Desaparecen solas cuando esta rama se integre, y por eso **no se tocan aquí**: editarlas sería
reabrir un conteo que otra línea ya reconcilió.]*

---

## 5 · Lo que esta línea **no** hizo

* **No verificó ningún documento oficial**, y no podía: la red rechazó `acgme.org` y `hospitalmedicine.org` con 403.
* No escribió currículo de ninguna especialidad. Las muestras de pediatría y urología dicen de sí mismas que son
  «una muestra escrita para esta medición, no el currículo de ninguna especialidad», y lo dicen **donde están los
  números** (probado).
* No aprobó ningún marco, no concedió ninguna etapa, no declaró ninguna oportunidad para ningún caso del banco y no
  escribió ningún caso.
* No tocó `clinical_core/`, el lector (`family_parser.py`, `active_order_context.py`), `clinical_cases.py`,
  `validation/`, los baselines ni ningún registro sellado. No tocó `demo-estable` ni su despliegue.
* No movió el censo de módulos raíz: **369**, antes y después.
* No usó IA para verdad clínica, anotación de referencia ni traducción, y no llamó a ningún modelo.
* No inició el piloto y no cambió lo que ve el residente.

---

## 6 · Decisiones docentes pendientes

1. **Verificar los tres documentos de Interna y Hospital Medicine.** Es el bloqueo real y no es técnico: hace falta
   una persona con el PDF delante. El procedimiento está preparado (`curricular_source_verification.py`, seis pasos) y
   la entrada que llenaría está lista (`curricular_intake`). Mientras tanto los dos programas no leen la evidencia de
   ningún encuentro, y eso es correcto.
2. **Qué observable necesita cada competencia de Interna y de Hospital Medicine.** Hoy son 12 celdas `NOT_DECLARED`.
   La entrada ya transporta el campo (`observables`, `observables_why`); quien verifique el documento lo llena.
3. **Si una decisión docente puede entregarse como archivo.** La ruta existe, su puerta rechaza los 8 valores que no
   le corresponden y **el directorio está vacío**. Que alguien entregue el primer archivo es una decisión docente,
   no una consecuencia de que la ruta exista.
4. **Las 6 familias que el núcleo no alcanza.** `anaphylaxis`, `bradycardia`, `hypoglycemia`, `pneumonia`,
   `renal_colic` y `trauma` no tienen escritor certificado. Cuáles migrar, y en qué orden, es decisión clínica; el
   roadmap nombra la necesidad y no elige el mecanismo.
5. **Las 8 celdas que sólo esperan una segunda trayectoria** en `acs`, `pulmonary_embolism` y `pulmonary_edema`.
   Correrlas y revisarlas las volvería construibles sin fisiología nueva.
6. ~~**Las 13 pruebas que fallan desde antes.** Decidir quién las cierra.~~ **Resuelta el 2026-12-29**: están
   cerradas aguas arriba en `clinical-encounter-v0.13` (`1d836168`), donde los seis módulos dan 104/104. No hay nada
   que decidir y no hay nada que reparar en esta rama. Ver §4.

---

## 7 · Cómo se incorpora pediatría, urología o cualquier otra especialidad

Esto es el entregable de «consolida la infraestructura»: el procedimiento completo, y son **dos archivos de datos**.
Ninguno de los dos directorios existe hoy en el repositorio, y un directorio ausente **no es un error**: significa
que nadie ha entregado nada. Los dos se pueden mover con una variable de entorno (`MRS_CURRICULAR_INTAKE_DIR`,
`MRS_CURRICULAR_DECISION_DIR`) para trabajar sobre una copia.

**Archivo 1 — la declaración, en `curricular_intake/<especialidad>.json`.** Lo llena **quien abrió el documento
oficial**, y esa es la única procedencia que habla por el documento:

```json
{
  "program_id": "PEDIATRICS",
  "document_state": "VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT",
  "document": {
    "organization": "...", "document": "...", "version": "...", "url": "...",
    "verified_on": "AAAA-MM-DD", "verified_by": "quien lo verificó",
    "specialty": "pediatrics", "page_convention": "qué numeración usa este documento"
  },
  "competencies": [{
    "code": "...", "label": "...", "locator": "dónde está en el documento",
    "training_year": 1,
    "behaviors": [{"behavior": "con las palabras del documento", "locator": "..."}],
    "observables": ["pulse_rate_bpm", "sbp"],
    "observables_why": "por qué esos y no otros, desde el enunciado de la competencia"
  }]
}
```

Los tres campos de la verificación —`verified_by`, `verified_on`, `page_convention`— se comprueban **por texto**
contra las formas con que este repositorio dice «todavía no», y una fecha en el futuro se rechaza. Mientras el
documento no esté verificado, se declara `PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM`: la entrada se acepta con
los marcadores de posición puestos y la especialidad **no puede leer la evidencia de ningún encuentro**, que es la
regla que ya regía.

`observables` y `observables_why` son opcionales y **nadie los completa por omisión**: sin ellos, el puente con la
matriz de capacidades fisiológicas contesta `NOT_DECLARED`, que es una respuesta y no un cero.

**Archivo 2 — la decisión de alcance de uso, en `curricular_decisions/<especialidad>.json`.** Sólo hace falta si se
quiere **derivar casos candidatos** de ese marco, y exige además que el documento esté verificado:

```json
{
  "decision_id": "FD-...", "decided_on": "AAAA-MM-DD", "decided_by": "quién decidió",
  "scope": "PEDIATRICS",
  "grants": "AUTHORIZED_FOR_DEVELOPMENT_FORMATIVE_USE_SYNTHETIC_CASES_AND_FACULTY_DEMONSTRATIONS",
  "as_worded": "las palabras de la decisión",
  "audience": "para quién, y para quién no"
}
```

Y eso es todo: con esos dos archivos la especialidad recorre **las catorce etapas** —declaración, vinculación de
comportamientos, huecos, circuito, marco de lectura, lectura de un encuentro real, los seis eslabones, la pantalla
docente, la escalera de seis etapas, el alcance de uso, la necesidad curricular, el puente fisiológico, la
generación desde una competencia y el circuito de diseño— **sin editar un módulo**. Lo que la especialidad nueva **no** obtiene, y no lo
obtiene por diseño: ningún nivel de aprobación, ninguna de las seis etapas, ningún caso en el banco y ningún
residente.
