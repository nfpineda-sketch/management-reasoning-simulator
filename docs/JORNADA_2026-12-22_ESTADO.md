# Estado de la jornada de desarrollo autónomo del 2026-12-22

**Para qué existe.** El mandato de la jornada extendida pide «dejar un registro persistente de tareas completadas,
tareas activas y próximas tareas» y «conservar evidencia suficiente para retomar el trabajo ante un reinicio del
entorno». Esto es ese registro. Se actualiza al cerrar cada bloque; no sustituye al Decision File ni al registro de
deuda.

**Rama autorizada de la jornada:** `phase-2-amendment-5-common-mechanisms`.
**Cabeza al abrir este registro:** `d584aa9`.
**Base de las ramas de la jornada:** `86ba95f`.

---

## 1. Cerrado y verificado

| Bloque | Evidencia | Estado |
|---|---|---|
| Los **siete archivos de física** en el entorno de referencia | corrida `51040774320`: **455 pruebas, 0 fallas, 0 errores, 0 omitidas**; glibc 2.39, CPython 3.11.18, huella idéntica; compuerta **11 de 11** | **certificado técnicamente** para esos archivos, con vista previa |
| El **entorno de certificación de referencia** en CI | `runs-on: ubuntu-24.04`, CPython 3.11.18 exacta, `requirements-lock.txt`, comprobación de intérprete completo y compuerta de huella que falla cerrado; extendida a `nivel3` | implementado y verificado |
| El **factor de amplificación de `atanh`** | 23 de 25 casos mueven `y` 0–2 ULP; `acs_70f_left_main` la mueve **64**; el amplificador es la resta de `rows_at`, con razón **58,8** medida | verificado experimentalmente |
| La reparación de **`create_attempt`** | 17 pruebas en SQLite, 9 en PostgreSQL 16.15, 136 sobre los trece archivos del almacén; dos barreras, cada una protege sola | verificado experimentalmente |
| El **mecanismo de equivalencia multiplataforma** | 26 pruebas; veredicto ternario; **no declara ningún límite** y no escribe nada, comprobado por lectura del código | implementado y verificado |
| Las **cinco ramas del ciclo anterior**, integradas | 327 pruebas sobre el árbol fusionado + 56/56 regresiones; 351 módulos raíz; ids únicos | integrado en la rama, **no** en la aplicación |
| **Seis de las doce fallas** de la primera certificación integral | tres guardas de privacidad (texto del propio registro), dos pines que no se movieron con sus enmiendas, un documento generado desfasado | cerrado con causa medida |

## 1b. Las cuatro condiciones de la promoción de la Enmienda 5

El propio registro `docs/revision/PHASE2_AMENDMENT_5.json` declara qué exige certificarse. Las cifras de abajo son
**del candidato vigente `1f1d13e`**, no de uno anterior: una cifra de otro candidato no cuenta para éste.

| # | Condición | Estado sobre `1f1d13e` |
|---|---|---|
| 1 | un nivel 3 sobre un candidato inmutable con 0 fallas y 0 errores y el manifiesto cerrado | **CUMPLIDA**: `51166027810`, 17 756 pruebas, **0 fallas, 0 errores**, 65 omitidas, manifiesto 17 481 = 17 481 (0 faltan, 0 duplicadas, 0 inesperadas), `problemas: []` |
| 2 | las regresiones activas pasando | **CUMPLIDA: 56/56**, 0 fallas, 10 retiradas |
| 3 | el cierre histórico y las enmiendas 1 a 4 recomputando desde el árbol vivo | **CUMPLIDA: 141 pruebas de linaje**, 0 fallas |
| 4 | ninguna omisión por configuración, con PostgreSQL levantado por el ejecutor | **CUMPLIDA**: 0 en cada uno de los diez fragmentos, PostgreSQL **levantado** en los seis que lo pedían |

**Las cuatro están cumplidas y la promoción técnica está ejecutada**, que es lo que el apartado 1 del mandato
autoriza sin pedir permiso otra vez. El registro quedó en `CERTIFIED` y la promoción se **confirmó después y sin
vista previa**: `successor_status` devuelve `CERTIFIED` leyendo la evidencia real, y **200** pruebas de linaje,
índice, candidato común y regeneración integral pasan sin ella.

La ronda anterior (`51145569254`, candidato `ac5ecb53`) cerró el manifiesto con **una** falla, que es `TD-460`; las
condiciones 2 y 3 se habían verificado sobre candidatos anteriores y **se repitieron sobre éste**, porque la fusión
de `phase-5-certfix` movió el mapa de concesiones, el panel docente y el revisor de salida.

La plantilla del registro CERTIFIED es la de la Enmienda 4: `candidate_fingerprint`, `candidate_head`,
`candidate_tree`, `certified_core_digest`, `certified_on`, `earlier_runs`, `focused_evidence_before_the_suite`,
`full_suite`, `ran_through_a_container_restart`, `regressions`, `status`.

## 1c. Las quince fallas de la primera certificación integral, cerradas

Tres clases, y ninguna era de la física: tres guardas de privacidad que un texto del propio registro de deuda
disparaba; **cuatro censos escritos a mano** que se quedaron atrás (dos pines de enmienda, dos cadenas de versiones
de concesión); dos documentos generados desfasados; dos registros congelados cuya única deriva eran declaraciones de
parámetro nuevas —y que **no** se regeneraron, porque lo que afirman es histórico—; y cinco regresiones del informe
que sólo pasaban con los datos privados de una demostración.

## 2. Activo ahora mismo

*Actualizado a las 19:40 UTC del 2026-12-22.*

**Las nueve líneas están integradas** —las ocho de la jornada más la sexta familia clínica—, `phase-5-integration` va
por `7c5be5b` y el **candidato de certificación** es `phase-5-certfix` en **`ac5ecb53`**, publicado. Invariantes:
**351** módulos raíz, **150** fuentes del núcleo, **145** entradas del índice con **0** problemas, **168** deudas sin
repetidas.

| Proceso | Identificador | Qué decide |
|---|---|---|
| **Certificación integral** sobre `ac5ecb53` | `51145569254` | las condiciones 1 y 4 de la promoción |
| **Nivel 2 + equivalencia** sobre el mismo candidato | `51146712521` | las cifras del nivel 2, que la corrida anterior no alcanzó a dar |

### 2n. Las rondas de certificación, y qué encontró cada una

| Ronda | Candidato | Pruebas | Fallas | Qué eran |
|---|---|---|---|---|
| `51058552169` | `86ba95f` | — | **15** | 3 guardas de privacidad por el texto del propio registro, **4 censos escritos a mano** que se quedaron atrás, 2 documentos generados desfasados, 2 registros congelados con sólo declaraciones nuevas, 5 regresiones dependientes de datos privados |
| `51084603984` | `bc852e9` | **17 173** | **1** | el mapa de concesiones leído del registro en vez de calcularse dentro del módulo que puede leerlo; más un fragmento con 2 367 pruebas verdes que quedó rojo por el revisor de salida |
| `51116568346` | `20758cf` | **17 695** | **7** | **todas censos, inventarios y listas declaradas** que el código nuevo del día movió |
| `51145569254` | `ac5ecb53` | **17 756** | **1** | el censo de constructores del cambio de estrés sistémico, que no conocía a la sexta familia (`TD-460`). **Manifiesto cerrado**: 17 481 esperadas = 17 481 vistas, 0 faltan, 0 duplicadas, 0 inesperadas, `problemas: []` |
| `51165626401` | `1f1d13e` | *en curso* | — | la ronda con esa reparación y con `phase-5-certfix` ya fusionada en la rama de integración |

**El número de fallas subió porque el candidato creció**, no porque algo empeorara: entre la segunda ronda y la
tercera entraron el currículo, el razonamiento, el encuentro de punta a punta, el enrutado y la sexta familia. Cada
reparación va con su motivo escrito, y **en las cuatro cifras protegidas no se movió nada**: lectores vivos **32**,
registros que guardan la frecuencia del núcleo **3**, valores en riesgo **480** y el digesto fijado del índice
intacto. **Ninguna de las 24 fallas de las cuatro rondas cerradas fue un defecto de fisiología.**

**La cuarta ronda es la primera que cierra el manifiesto con una sola falla**, y esa falla dice algo que vale la
pena: la sexta familia escribe la activación simpática de la fiebre **por la vía común del estrés**, que es
exactamente lo que el apartado 4 del mandato pide; el censo de constructores se había escrito cuando los únicos
eran el módulo del núcleo y su sonda. El patrón de las cuatro rondas es el mismo y ya no sorprende: **el candidato
integrado mueve censos, no fisiología**.

### 2r. El tramo que el encuentro de punta a punta no ejercitaba, y lo que apareció al ejercitarlo (`TD-441`)

El arnés de punta a punta sustituía la elección curricular del reto por una que devuelve siempre `R2-05`. Era el
**único** tramo del camino que no corría de verdad. Al dejarlo correr aparecieron dos cosas que la deuda no suponía:

1. **La semilla es irrelevante.** Con el desempate por situaciones no vistas, el primer encuentro de un residente de
   tercer año recibe **siempre `R2-04`** —600 de 600 semillas probadas—, porque ofrece **13** situaciones no vistas,
   el máximo de los ocho retos elegibles, y el desempate deja **un** candidato. No había nada que fijar.
2. **El arnés fijaba un reto que el currículo no daría.** `R2-04` admite `acs`, `pulmonary_embolism`, `bradycardia`
   y `trauma`, y **no** `gi_bleed`. Con la elección real y el caso que el arnés fija, la aplicación levanta. Las
   nueve pruebas de punta a punta corrían con un reto **que ese residente no recibiría en su primer encuentro**.

`test_e10` cierra el tramo: el currículo elige de verdad, el caso es uno de la familia que el reto elegido admite, y
se comprueba el reto, su motivo, que el desempate es `unmet_situations` y no la semilla, la versión del currículo y
que el reto queda **en la fila** del intento. El archivo entero: **10 aprobadas, 8 omitidas** (las de PostgreSQL, que
levanta el ejecutor, no la prueba).

### 2q. El primer barrido de censos sobre el candidato, con lo que no salió

Sobre `1f1d13e`, con la vista previa, cuatro particiones y cuatro núcleos: **36 archivos, 948 pruebas, 0 fallas, 0
errores**, candidato inmutable de principio a fin. Y **la corrida no es satisfactoria**: faltan **127** de las 1 075
esperadas, porque tres archivos —la auditoría de colapso, el estrés sistémico y el tono vascular— **expiraron a los
1 800 s exactos** y murieron antes de dejar su XML, de modo que aportan **cero** pruebas y no un rojo.

Lo digo así a propósito: **33 de 36 en verde y 3 sin terminar no es «verde»**, y contar 948 como si fueran las 1 075
sería exactamente la clase de cuenta que este repositorio no admite. Los tres se repiten solos, con el tiempo de
espera ampliado y sin competencia por los núcleos. En la certificación de CI no se da esa carrera: cada fragmento
tiene su propio ejecutor.

**Lo que sí quedó medido, y es lo que el barrido buscaba:** de los 33 que terminaron, **ninguno** dio una sola falla
de censo. Y los 26 rojos que un barrido anterior había mostrado en `test_phase3_tone_support.py` **desaparecen con la
vista previa**: eran la compuerta del linaje refusando un núcleo `CANDIDATE`, no un defecto. Esa confusión es
justamente el motivo de que el barrido deba correr con la vista previa, como la certificación.

### 2p. Qué cambia en la aplicación al promover la Enmienda 5, **medido** y no razonado

El mandato autoriza la promoción técnica, y la pregunta que importa antes de ejecutarla es si promover **amplía la
autoridad fisiológica efectiva**, que el mandato prohíbe. No se contesta leyendo la compuerta: se contesta
poniéndola en los tres estados y preguntándole. Sobre el mismo candidato `1f1d13e`, en un árbol efímero que se
borró después, con el registro de la Enmienda 5 en cada estado:

| Registro | `successor_status` | Concesión de desarrollo | Barreras de producción | `COMMON_CORE_RUNTIME_AUTHORITY` | Soporte vasoconstrictor común |
|---|---|---|---|---|---|
| `CANDIDATE` (hoy) | `CANDIDATE` | `DEVELOPMENT_AUTHORITY_EXPERIMENT_ONLY` | **5** | `False` | **refusa** |
| `CERTIFIED` **sin** su evidencia | **`CERTIFIED_WITHOUT_EVIDENCE`** | la misma | **5** | `False` | **refusa igual** |
| `CERTIFIED` **con** su evidencia | `CERTIFIED` | la misma | **5** | `False` | **disponible** |

**Lo único que la promoción cambia es que el soporte vasoconstrictor común deja de refusar.** La concesión de la
autoridad de desarrollo de presión de GI, las **cinco** barreras que mantienen esa autoridad fuera de producción
—el ámbito de las dos aprobaciones registradas, `MRS_PHASE3_AUTHORITY_ENVIRONMENT`, las banderas del primer piloto,
los secretos de Streamlit— y `COMMON_CORE_RUNTIME_AUTHORITY = False` **no se mueven en ninguno de los tres
estados**.

Y el soporte que queda disponible **no lo lee nadie**: de los **6** adaptadores registrados de familia, **0**
declaran el lector de tono. Promover no cambia una sola lectura del encuentro.

**Una garantía comprobada en positivo, no supuesta.** Escribir `CERTIFIED` **sin** el bloque de evidencia no abre
nada: el portón lo nombra `CERTIFIED_WITHOUT_EVIDENCE` y refusa exactamente igual que a un `CANDIDATE`. La
evidencia que exige está escrita en `runtime_shadow_evidence._carries_its_evidence`: el digesto certificado tiene
que ser el de la entrada del linaje, la cabeza del candidato un commit de 40 hex, la suite con pruebas y sin
fallas ni errores, y las regresiones con alguna aprobada y ninguna fallida. **Una palabra no es una promoción.**

### 2o. El instrumento que faltaba: un nivel que corre los censos del árbol (`TD-461`)

Cinco rondas de certificación integral encontraron **la misma clase de falla**, una por ronda: inventarios del árbol
de módulos que cada capa de código nuevo mueve. `TD-456`, `TD-458`, `TD-459` y `TD-460` son la misma forma. El nivel
3 los encuentra **tarde y caro** —hora y media de CI por ronda— y repararlos cuesta minutos.

Se añadió un nivel `censos` al ejecutor escalonado. La lista **no se escribe a mano**: se deriva del texto de las
propias pruebas, las que recorren el árbol con `rglob("*.py")`. Hoy son **36 archivos de los 780 de prueba**. El nivel elige
**qué** correr, no cómo: por dentro es un nivel 1, con el mismo manifiesto y la misma huella del candidato.

**Un defecto previo que esto destapó, y que importa más que el nivel nuevo.** Los tres avisos de argumentos del
ejecutor estaban escritos como `int(bool(print(...)))`, que **vale 0 siempre**: un `nivel1` sin archivos, o un
`--fragmento` fuera de rango, imprimía qué faltaba y **salía con éxito sin haber corrido nada**. En CI eso es un
paso verde que no verificó nada. Reparado en los tres sitios, con la prueba que lo fija.

### 2a. Una corrida propia que tuve que **invalidar**

La verificación de 63 archivos del radio de la reparación de la concesión terminó con **1 583 verdes, 4 rojos y 2
omitidas**, y **esos cuatro rojos no son evidencia de nada**: fusioné tres veces en ese mismo worktree mientras
corría (15:55, 15:56 y 16:01, con la corrida de 15:30 a 16:35). Es la regla del candidato estable de la propia skill,
y la rompí yo. Los cuatro archivos se relanzaron sobre el árbol estable; hasta que vuelvan, no se afirma nada sobre
ellos. **Lección operativa: no cambiar el árbol que una verificación está leyendo, ni para una fusión que parece
inocua.**

### 2b. El índice de registros, resuelto a mano en la fusión

Los dos ciclos que añadieron registros movieron el pin **desde el mismo valor**: GI lo llevó de 142 a 143 y el
segundo lote de enrutado de 142 a 144. El árbol fusionado tiene **145** entradas, así que el digesto no es el de
ninguno de los dos. Se resolvió como **unión comprobada entrada por entrada** —ninguna choca—, se recomputó
`ALL_ENTRIES_DIGEST` con `hr.entries_digest` (no a mano) y se conservaron **los dos motivos** anteriores más el de la
integración. `index_problems()` da **0**.

### 2b. La certificación integral `51084603984` cerró: el consolidado

| Cifra | Valor |
|---|---|
| Pruebas | **17 173** |
| Fallas | **1** |
| Errores | **0** |
| Omitidas | 65 (ninguna por configuración; `problemas: []`) |
| Manifiesto | **esperadas 16 898 · vistas 16 898 · faltan 0 · duplicadas 0 · inesperadas 0** → **cerrado** |
| Fragmentos | 8 en verde, 2 en rojo; todos `inmutable`, ninguno `sin_terminar` |

**Las dos fallas de fragmento, y su reparación**

| Falla | Qué era | Reparación |
|---|---|---|
| `test_phase3_pressure_grant::test_g13` (fragmento 3) | la reparación anterior del censo de concesiones hizo que `runtime_faculty_bundle` leyera **el registro**, y esa prueba protege que sólo la compuerta lo lea | el mapa `id → concesión` se calcula ahora **dentro** del módulo de la concesión (`GRANTS_BY_ID`). 45/45 en ese archivo, 184 en su vecindad, 177 en los consumidores del digesto de capa |
| fragmento 8 | **ninguna prueba falló**: 2 367 en verde y el trabajo rojo por el paso que revisa que los resultados no expongan credenciales, que marcó el **nombre** de una prueba que verifica que un URL con `token=private` se **rechace** | la exención de `TD-192` se escribió sobre el manifiesto y exige `::`; en un JUnit XML la prueba se nombra en dos atributos y ninguno lo lleva. Extendida a **ese sitio y ninguno más**, con cuatro contrapruebas. `TD-445` |

**Lección, por segunda vez en el día:** la primera reparación de un censo escrito a mano fue *derivarlo del
registro*, y eso rompió una garantía distinta. Derivar está bien; **de dónde** se deriva es parte de la garantía.

**Las cuatro condiciones de la promoción, al cierre de esa corrida**

| Condición | Estado |
|---|---|
| 1 · nivel 3 sobre candidato inmutable, 0 fallas, 0 errores, manifiesto cerrado | **a una prueba**, y esa prueba está reparada; el manifiesto ya cerró |
| 2 · regresiones activas pasando | **cumplida**: 56/56 |
| 3 · cierre histórico y Enmiendas 1 a 4 recomputando desde el árbol vivo | **cumplida**: 107 pruebas sobre la cabeza de certificación |
| 4 · ninguna omisión por configuración, PostgreSQL levantado | **cumplida**: `problemas: []`, 0 omisiones por configuración en los diez fragmentos |

## 3. Lo siguiente, por orden de impacto

1. Leer los 7 fragmentos que faltan de `51084603984`, reparar lo que aparezca y **relanzar la integral** sobre una
   cabeza nueva con `GRANTS_BY_ID` y lo que salga.
2. **Promoción técnica de la Enmienda 5** cuando se cumplan las cuatro condiciones —la 2 (56/56 regresiones) y la 3
   (97 pruebas de reconstrucción del linaje) ya están—, y **confirmación posterior sin vista previa**.
3. Integrar `phase-5-routing` y `phase-5-e2e` cuando informen, y escribir **una sola vez** la cláusula consolidada
   de `CLAUDE.md` con las frases que cada línea propuso.
4. El **informe consolidado** del apartado 10, con las ocho categorías, y el **paquete único de decisiones** para el
   regreso.

## 3b. Una lección medida: no cargar la máquina y verificar a la vez

El nivel 2 local se detuvo a propósito tras **tres archivos del núcleo expirados a 1 800,02 s con 0 pruebas
contadas**. La causa **no** es que el tiempo por archivo sea pequeño: en CI, con la misma configuración, el nivel 2
corrió 3 205 pruebas sin un solo tiempo de espera. Es **contención**, medida mientras ocurría: **4 núcleos**, carga
media **6,23 · 7,93 · 7,54** y **6** procesos de pytest a la vez, es decir la máquina sobresuscrita al doble por mis
propios agentes. Un archivo del núcleo que tarda entre 1 800 y 4 000 s en una máquina libre no cabe en 1 800 s así.

**Lo que NO se hizo, y es lo importante:** no se subió el tiempo de espera del nivel 2 en el flujo de CI. Habría
sido cambiar una garantía a partir de una medición tomada en un entorno que no la puede satisfacer. La certificación
pesada vive en CI, sobre ejecutores dedicados; la máquina local es de los agentes.

## 4. Cómo retomar tras un reinicio

- Todo lo publicado está en `origin`. Las ramas de la jornada llevan el prefijo `phase-5-`.
- La certificación en curso se lee con `gh api repos/nfpineda-sketch/management-reasoning-simulator/actions/runs/51058552169/jobs`.
- La vista previa de certificación se pide **dos veces**: la variable `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5`
  **y** el plugin `-p test_core_certification_preview`. Con una sola, el ejecutor falla cerrado.
- Los worktrees viven bajo el directorio de borradores de la sesión y **no sobreviven** a un reinicio del entorno:
  lo que sobrevive son las ramas publicadas.

## 5. Lo que no cambia

`COMMON_CORE_RUNTIME_AUTHORITY = False`. El piloto con residentes sigue **pospuesto**. Ningún marco curricular
aprobado y ninguna lectura curricular en pantalla. El lector, `clinical_core/`, los baselines, las concesiones, las
instantáneas y los registros sellados no se tocan. La IA nunca asigna.

---

## §2s · El ciclo de la séptima familia (2026-12-23), rama `phase-5-seventh`

**Las tres líneas que el informe dejaba «en curso» ya tienen cifra sobre el árbol fusionado `21eb9f6`**, medidas
aquí y no en CI:

| Línea | Archivos | Resultado |
|---|---|---|
| Razonamiento de manejo | los ocho de razonamiento | **230 aprobadas**, 0 fallas, 62 s |
| Sexta familia + encuentro por familia | `test_phase5_sixth_family.py`, `test_e2e_every_family.py` | **70 aprobadas**, 0 fallas, 121 s |
| Encuentro por las pantallas reales | `test_e2e_encounter_through_the_screens.py` | **10 aprobadas, 8 omitidas** (las de PostgreSQL), medido en el ciclo anterior sobre este mismo árbol |

**La séptima familia, medida.** `phase5_families/seventh_census.py` aplica la regla de `sixth_census.RULE` con las
seis migradas: **cero candidatas**. Doce familias repartidas en seis migradas, tres que la compuerta de la secuencia
única rechaza y tres que no estrenan nada. Control negativo medido: con cinco migradas la regla **sí** elegía.

**Los dos acoplamientos que quedan, con su cifra.**

- `preload_congestion`: un solo paciente posible del banco (`acs_70f_left_main`, reserva 0,5; los otros nueve, 1,0).
  **Con sus escritores no congestiona a ningún volumen hasta 20 L** —el dueño del agua pulmonar lo reemplaza por
  P2O-3—; sin ese escritor congestiona desde 12 000 mL; la sonda sintética del núcleo, desde 6 000 mL. Rodilla 0,85.
- `collapse`: la regla está apagada por omisión y **0 de 10** casos la declaran; con una sola de sus dos magnitudes
  el núcleo falla cerrado, con las dos lo acepta.

**Un defecto declarado y no corregido:** `congestion_visible` del núcleo se cumple por empate (`0,0 >= 0,0`).

**Verificación del candidato.** `test_phase5_seventh_census.py` **14 aprobadas**; `test_shadow_core_isolation.py`
**9 aprobadas**; el censo R-F5 del estrés no se toca —`SystemicStressChange` aparece **0 veces** en los dos archivos
nuevos, que es su condición literal—; `test_debt_register_cites_its_corrections.py` y
`test_decision_register_analysis.py` **2 aprobadas**. Módulos raíz **351** sin cambio; archivos de prueba 780 → **781**.

**Lo que este ciclo NO hizo:** no tocó `clinical_core/`, el lector, las concesiones, las instantáneas ni ningún
registro sellado; no eligió ninguna magnitud; no abrió ninguna enmienda; no amplió ninguna autoridad.

**Interrupción del contenedor.** A las 02:4x el contenedor se reinició y mató una verificación de censos en segundo
plano (`test_clinical_core_systemic_stress.py` + `test_shadow_core_isolation.py`). El aislamiento se volvió a correr
solo y pasó; el censo del estrés se resolvió por su propia condición literal, que es determinista y no necesita la
corrida de 50 minutos.

### §2t · El camino completo por familia (2026-12-23), rama `phase-5-e2e-full`

`test_f2` lleva `TD-465` de lo estructural al camino entero, **por familia**, con los mismos ayudantes del arnés de
`gi_bleed` y sin reescribir ninguno: tres decisiones —la primera con su razonamiento donde la página lo pide—, los
dos puntos de revisión, la comparación con el experto, el plan de adaptación, el intento en `completed` con una fila
y no dos, y el registro leído en la pantalla del residente y en la del docente.

| Corrida | Resultado |
|---|---|
| `test_f2` solo, las doce familias | **12 aprobadas, 0 fallas**, 4 min 47 s |
| Los dos archivos de punta a punta juntos | **35 aprobadas, 8 omitidas** (las de PostgreSQL), 0 fallas, 8 min 1 s |

**Un falso hallazgo, y de quién era.** La primera corrida dio 11 de 12 rojas y sólo `gi_bleed` verde, lo que parecía
un hallazgo sobre el producto. No lo era: el `begin` del arnés comprueba la constante de caso de **su** familia, y
reutilizarlo para otra fallaba en la primera aserción. **Las once fallas eran de la prueba, no del simulador.**

Sigue medido sólo en `gi_bleed`: el contenido fino del registro (`test_e6`, `test_e7`), la reanudación y el
recorrido sobre PostgreSQL.

### §2u · La selección del intento activo, en un solo sitio (2026-12-23), rama `phase-5-active-barrier`

`TD-440` queda **parcialmente resuelta**: `curriculum_runtime.active_attempt_of` reemplaza las dos selecciones
duplicadas por una, y con `MRS_SINGLE_ACTIVE_ATTEMPT_BARRIER` encendido la página **no elige** cuando hay más de un
intento activo —levanta el mismo texto que la tienda— en vez de reanudar el más reciente en silencio. Apagado, que
es lo que hay por omisión, devuelve **exactamente** lo que devolvía la expresión original, medido contra esa
expresión.

| Verificación | Resultado |
|---|---|
| `test_single_active_attempt_barrier.py` | **6 aprobadas** (reversibilidad, interruptor en blanco, barrera, control negativo, texto de la tienda, censo por AST con su control positivo) |
| `test_attempt_selection.py` + `test_store_integrity.py` | **26 aprobadas** |
| Regresiones activas | **56/56**, 10 retiradas |
| Los dos archivos de punta a punta | **35 aprobadas, 8 omitidas**, 7 min 13 s |

**Sigue abierto:** la página no llama a `create_attempt` en la reanudación de todos los días, y los dos criterios de
desempate siguen siendo distintos a propósito, porque igualarlos cambiaría el comportamiento vigente con el
interruptor apagado. Encenderlo por omisión es una decisión de operación.

**Higiene del registro:** los encabezados de `TD-440` y `TD-441` decían «ABIERTA» aunque su propio cierre ya estaba
escrito más abajo. Conciliados sin reescribir ningún diagnóstico.

### §2v · El nivel 2, repartido (2026-12-23), rama `phase-5-level2-shards`

**El nivel 2 no cabía en su propio trabajo, y la corrida lo demostró.** `51201502386` terminó **`cancelled` a los
240 minutos exactos**, igual que `51097656789` a los 120 (`TD-449`): el paso quedó `cancelled`, las regresiones
`skipped` y el nivel 2 **se volvió a quedar sin cifras**. Son 90 archivos —17 de ellos censos del árbol— con 5 400 s
de tiempo de espera por archivo desde `TD-463`, y las dos cosas juntas no caben.

Sí alcanzaron a correr, y conviene que consten: la **equivalencia multiplataforma** (por su `if: always()`) y el
**revisor de salida reparado por `TD-464`**, que pasó **en verde** con la configuración `MRS_PHASE3_*` presente, que
era justo lo que antes lo volvía rojo. El artefacto no se pudo leer desde aquí: GitHub lo sirve desde un host que la
red de esta sesión no permite.

**La reparación:** el trabajo `nivel2` pasa a una matriz fija de cuatro fragmentos, cada uno con `--fragmento i/4`,
sin `fail-fast`, con las regresiones y la equivalencia sólo en el fragmento 0 y el artefacto nombrado por su índice.
Reparto medido sobre los 90 archivos reales: **29 / 30 / 29 / 2 archivos** y **2 080 / 2 080 / 2 080 / 2 240 s**
conocidos —equilibrado por tiempo y no por número—, cubriendo los 90 **sin hueco ni solape**.

| Verificación | Resultado |
|---|---|
| `test_verificacion_executor.py` + `test_revisar_salida.py` | **111 aprobadas** |
| YAML, con los condicionales de cada paso leídos del documento cargado | válido |
| El fragmento 3 de punta a punta, sobre `f45585f` | `ok: true`, candidato inmutable, **57 pruebas, 0 fallas, 0 errores, 0 omisiones por configuración**, manifiesto **57 = 57**, 3 474,6 s |
| El manifiesto completo, reparado | **2 946 pruebas en 89 archivos** (la lista del nivel 2), no el repositorio entero |

**Dos hallazgos del camino.** El manifiesto completo de un fragmento se calculaba del **patrón** y no de la lista que
se reparte, de modo que para el nivel 2 habría dicho que su fragmento cubre una fracción de todo el repositorio.
Y `test_g1` del ejecutor buscaba la etiqueta que `TD-464` había renombrado: medía una regla inexistente y, al fallar,
no decía que la regla siguiera funcionando. Reparado y atado a `revisar_salida.PATRONES`.

**Limitación declarada:** los tiempos guardados **subestiman** el coste en esta máquina (factor ~1,55 en el fragmento
más pesado), y el margen de los cuatro fragmentos **no está medido en el runner**, sólo aquí. Si una corrida
fragmentada volviera a tocar el límite, lo que toca es subir el número de fragmentos, no el reloj.
