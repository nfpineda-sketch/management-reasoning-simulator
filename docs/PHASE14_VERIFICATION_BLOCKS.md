# El bloque de verificación y los documentos derivados

> *[2026-12-31, integración]* Las cifras de abajo se midieron sobre **18** documentos generados. Al integrar
> este frente con el de la clase de evidencia curricular (`TD-842`), que se escribió en paralelo y trajo un
> documento generado propio, el censo por AST lo descubrió y puso la guarda en rojo —que es exactamente para
> lo que existe—, de modo que hoy son **19**. Las proporciones medidas (3 que mueven el censo, 15 cuya guarda
> no corría, 3 que tardan de 22 a 60 s) **no se recalcularon**: se midieron sobre los 18 y así se leen.

*2026-12-31. Cierra `TD-867`, `TD-866` y `TD-868`, y publica los sucesores de `TD-877`. Deja `TD-930` a `TD-933`.*

Las cuatro deudas comparten un mecanismo: **el repositorio no sabía qué garantías dependen de qué archivos**. De ahí
salían las cuatro consecuencias: una ruta declarada inocua que rompía una guarda, un selector que pedía el bloque caro
sin correr la guarda que habría cazado el cambio, un documento desincronizado que nadie comparaba, y cifras publicadas
que una medición defectuosa dejó obsoletas.

---

## 1. La contradicción medida (`TD-867`)

`docs/REGISTRO_DEUDA_TECNICA.md` estaba declarado en `INOCUAS` --«demuestra que no afecta ninguna guarda»-- y a la vez
`render_sucesor()` cuenta sus encabezados y compara el documento **byte a byte**. Resultado: **añadir una entrada de
deuda rompía una guarda que el mapa de bloques no pedía**. Lo mismo con `docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`.

No se supuso que fueran sólo esas dos. **Se midió tocando cada ruta declarada inocua y mirando si alguna guarda cae**:

| ruta declarada inocua | se tocó | guarda que cae |
|---|---|---|
| `docs/REGISTRO_DEUDA_TECNICA.md` | se anexa una entrada | `test_decision_reconciliation_successor.py::test_g1` |
| `docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md` | se anexa una decisión | la misma |
| `faculty_review_kit/README.md` | se anexa una línea | **ninguna** |
| `docs/**` (el patrón entero) | ver abajo | **187 rutas** |

`INOCUAS` quedó **vacía**, y las dos rutas retiradas no se borraron: pasaron a `RETIRADAS_DE_INOCUAS`, donde cada una
nombra **la guarda que mueve**, **por qué** y **cómo se midió**. Retirar sin dejar la medición habría repetido el
defecto en la dirección contraria.

### 1.1 Las 187 rutas que el patrón `docs/**` silenciaba

Lo que `INOCUAS` declaraba no era «dos archivos»: era el patrón `docs/**` entero, 705 archivos contando
`faculty_review_kit/`. Medido archivo por archivo, **187** de ellos mueven una guarda:

* **169** bajo `docs/revision/` llevan su SHA-256 fijado en el índice de registros históricos (de 279 archivos allí;
  el índice tiene 171 entradas). Tocar cualquiera rompe `historical_records.index_problems()`. Se comprobó tocando
  `docs/revision/CASE_WORKSHOP_ANCHORING.json`: `index_problems()` cae y la guarda de prioridades sigue verde, o sea
  que las dos mediciones son independientes.
* **18** son los documentos generados del censo de la §2. Se comprobó tocando `docs/PHASE4_FAMILY_PRIORITIES.md`: su
  guarda byte a byte cae y el índice sigue verde.
* **2** llevan su SHA fijado fuera de `docs/revision/`: `docs/PAQUETE_REVISION_CLINICA_HUMANA.md` y
  `docs/PHASE10_RECONCILIACION_REGISTRO_UNICO.md`.

Y el contraste que hace no vacua la medición: `docs/PHASE3_SHARED_COORDINATES.md` --un `docs/*.md` ordinario-- **no**
mueve ninguna guarda. El patrón no era falso para todo: era falso para 187 archivos, que es peor, porque funcionaba
casi siempre.

---

## 2. El censo de documentos derivados

`test_derived_documents_analysis.py` (`test_`, fuera del conteo de módulos raíz, que sigue en **370**) es el censo:
**18** documentos publicados que se comparan byte a byte con su generador, cada uno con su generador, su guarda, su
bloque, su clase y la razón de su clase.

El censo **se descubre, no se declara**: `guardas_descubiertas()` recorre el árbol por AST buscando comparaciones byte
a byte y halla **42**; `descubrimiento_vs_mapa()` las cruza con el mapa y exige `faltan == ()` y `sobran == ()`. Las
**25** excluidas están nombradas una a una --24 son guardas de bloque de registros sellados de `clinical_core/` y una
compara una representación del Trace, no un documento--. Una guarda nueva pone el censo rojo en vez de pasar
inadvertida, que es la propiedad que lo mantiene vivo.

---

## 3. Medición sellada contra indicador dinámico (`TD-868`)

El mandato pide separar dos cosas que estaban mezcladas. El criterio **no es la etiqueta**: es **dónde están fijados
sus bytes**, y se comprueba sobre el árbol.

| clase | cuántos | qué la define | qué se hace con ella |
|---|---|---|---|
| `MEDICION_SELLADA` | **1** | sus bytes están fijados **fuera** del documento, y su guarda acota la diferencia con el generador de hoy línea por línea | **nunca** se regenera; una representación nueva es un **registro sucesor** |
| `INDICADOR_DINAMICO` | **4** | su entrada es el repositorio tal como está hoy | **debe** regenerarse cuando su fuente cambia |
| `DERIVADO_DE_ENTRADAS_DECLARADAS` | **13** | su entrada es un conjunto declarado, no el árbol | se regenera cuando su generador o ese conjunto cambian |

La única medición sellada es **`docs/PHASE10_RECONCILIACION_REGISTRO_UNICO.md`**, y conviene decirlo con precisión
porque se había reportado como «desincronizado de su generador y nadie lo compara»:

* **desincronizado de su generador: cierto.** Publicado 64 731 bytes, generado hoy 69 854.
* **nadie lo compara: no.** `test_decision_reconciliation_successor.py::test_c1` lo compara, acepta expresamente
  `reconstruye == False` y **acota el diff línea por línea** --toda línea que sale debe volver con sólo un número
  distinto, y toda línea que entra y no es un contador debe nombrar `C-D28`…`C-D31`--; `test_c2` fija su SHA dentro
  del documento sucesor. Medido: `sha256` publicado = declarado = `ANTECESOR_SHA256`, y los dos archivos de ese flujo
  dan **90 aprobadas**.
* **regenerarlo sería reescribir un registro sellado**, que FD-RECORD-01 a FD-RECORD-04 prohíben. Por eso
  `regenerar()` lo **rechaza por su nombre** y dice que la vía es un sucesor.

Las cuatro clases dinámicas se separaron **con la sonda de crecimiento**, en las dos direcciones: añadir **un módulo
raíz** mueve **3** de los 18 documentos; añadir **un módulo `test_*`** mueve **0**. Tres de los cuatro indicadores
dinámicos salen de ahí. El cuarto, `docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md`, **no se mueve con el árbol y aun así es
dinámico**: su fuente es **el linaje del núcleo** --hoy publica literalmente que `PHASE2_AMENDMENT_7` es `CANDIDATE`--.
Por eso la clase no se deduce de la sonda sola, y por eso el paso de promoción está escrito en el runbook (§5).

### 3.1 La procedencia, sin tolerancias

`procedencia()` construye el bloque que el mandato exige --**candidato, fecha, generador y procedencia**-- y
`procedencia_problems()` lo rechaza por el nombre del campo que falte. El bloque **no va dentro del texto comparado**,
y la razón está escrita y probada: un commit dentro de un documento generado lo cambiaría **en cada commit** y su
guarda byte a byte no podría estar verde nunca. Va en el registro sellado
`docs/revision/DERIVED_DOCUMENT_PROVENANCE.json` (`DERIVED_DOCUMENT_PROVENANCE_V1`).

**Ninguna tolerancia entró por aquí**, y hay una prueba que lo comprueba sobre la fuente: el mandato lo prohíbe por su
nombre, y una comparación byte a byte no admite margen.

---

## 4. El selector, y la demostración de que muerde (`TD-866`)

`test_verification_blocks_analysis.py` pasa de **3** bloques de contenido a **5**: entra `documentos_generados`, con
los 13 archivos de guarda que ningún bloque corría. `GENERADOS` pasa de **4** documentos escritos a mano a los **18**
del censo, leídos de él.

Lo que el selector pide ahora cuando se toca cada clase que el mandato enumera, **medido en las dos direcciones** --el
selector de hoy y el **congelado** de la cabeza anterior, que viaja en el mismo archivo para que la comparación no sea
una declaración--:

| clase del mandato | ruta tocada | guarda que debe correr | hoy la pide | ayer la pedía |
|---|---|---|---|---|
| adaptadores | `runtime_shadow_families.py` | `test_phase4_family_priorities.py` | **sí** | no |
| registro de deuda técnica | `docs/REGISTRO_DEUDA_TECNICA.md` | `test_decision_reconciliation_successor.py` | **sí** | no |
| registro único de decisiones | `docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md` | la misma | **sí** | no |
| generadores de documentos | `test_family_priorities_analysis.py` | `test_phase4_family_priorities.py` | **sí** | no |
| matrices de integración | `docs/PHASE12_GI_EFFECTIVE_MATRIX.md` | `test_phase12_gi_matrix.py` | **sí** | no |

Y el contraste: `app.py` y `docs/PHASE3_SHARED_COORDINATES.md` **no** piden el bloque de documentos. Un selector que
pidiera todo pasaría la mitad de esta tabla y fallaría la otra mitad.

Lo que alimenta cada ruta se mide por el **cierre de importaciones** (AST), y se dice que es una **cota superior**: ve
los `import`, no si el generador usa lo importado. Para decidir qué correr, una cota superior es lo correcto, porque
falla hacia correr de más. Medido: **237** módulos raíz no alimentan ningún documento.

### 4.1 Dos correcciones del propio selector

* Un caso real estaba etiquetado `rompio_la_guarda: False` **porque su ruta estaba en `INOCUAS`**. Medido, la guarda
  sí cae: la etiqueta se corrigió a `True` y lleva la razón escrita.
* El selector anterior decía que tocar un documento generado «pide el bloque caro». Medido, eso **no hacía correr su
  guarda** en 15 de los 18 documentos, porque el bloque del censo corre **un** archivo. Ahora pide **la guarda del
  documento**, y el bloque caro **sólo** a los tres que la sonda de crecimiento demuestra que miden el árbol: 80
  segundos que se dejan de gastar sin perder ninguna comprobación.

### 4.2 La regeneración, automatizada hasta donde se puede

`documentos_afectados()` deriva del selector **qué** hay que regenerar, y `ordenes()` emite la orden de regeneración
**antes** que las guardas que la comprobarían. `regenerar_todos()` es idempotente --con el árbol en su sitio no
escribe-- y **conserva** las mediciones selladas. La skill de verificación cubre el bloque nuevo y **falla cerrado**:
si la lista de guardas del bloque llegara vacía, el bloque cuenta como no cubierto.

Lo que **no** quedó automatizado, y por qué: la regeneración sigue siendo un paso que alguien lanza, no un hook. Tres
de los 18 documentos tardan entre 22 y 60 segundos en regenerarse, y dos de ellos (`docs/PHASE3_CASE_TRAJECTORIES.md`
y `docs/PHASE3_FACULTY_CASE_PACKAGE.md`) tienen hoy su guarda **en rojo** por un frente que no es éste. Un hook que
regenerara a ciegas escribiría sobre esos dos. Lo que sí dejó de depender de la memoria es **saber cuáles** y **en qué
orden**.

---

## 5. `TD-861`: medido, acotado y declarado

El ejecutor decide qué archivo recibe una base de datos **leyendo los bytes** del archivo en busca de
`MRS_TEST_POSTGRES_URL`, así que una fixture heredada no se la llevaría. La reparación propia --preguntarle a pytest
qué fixtures resuelve cada archivo-- **no se hizo**, y queda en `TD-932` con su costo.

Lo que sí se hizo es medir si el defecto **muerde hoy**, que es lo que decide si era urgente. Medido: la única mención
de `conftest.py` --que todo archivo hereda-- está en la **documentación** de `_no_machine_wide_streamlit_files`, y
`ningún` módulo auxiliar usa la variable: los **16** que la usan son todos `test_*.py` que el ejecutor ve por sus
propios bytes. El defecto es **latente**, no activo. Y queda la guarda que lo dirá el día que empiece a morder, con su
control positivo sobre un archivo que sí la usa.

---

## 6. Los sucesores de las cifras del censo de ACS (`TD-877`)

Cuatro documentos publicados citan cifras que la reparación del arribo de ACS dejó obsoletas. **Son tres efectos, no
dos**, y el tercero no lo había nombrado nadie:

1. **El censo creció**: el adaptador de ACS declara los seis pacientes del banco en vez de uno; 10 → 15 corridas,
   610 → 915 minutos, con el 61 por corrida invariante.
2. **El arribo de esa corrida cambió**: el adaptador devolvía una **sonda sintética** de la Fase 2 (índice de entrega
   0,34 · deuda 20,0 · exceso de lactato 2,1 · reserva de bomba 0,5) y hoy devuelve el arribo del paciente (1,0 · 0,0
   · 0,0 · 1,0). Por eso hay cifras que **bajan** aunque el censo crezca, y restringir hoy el censo no las devuelve.
3. **La corrida representante de la familia cambió de paciente**: `adapter.cases[0]` era `acs_70f_left_main` y hoy es
   `acs_54m_inferior`. El anterior es el **único** paciente del banco con reserva de bomba 0,5 --el atípico de su
   familia-- y el de hoy es el ordinario. **No es un conteo ni es la sonda: es otro paciente.** Queda en `TD-878`.

**El incremento no se presenta como una integración nueva**: corresponde a corregir una medición defectuosa. Cada
registro lo dice en un campo propio (`is_a_new_integration: false`).

| documento | registro sucesor | cifras |
|---|---|---|
| `docs/PHASE3_SHARED_COORDINATES.md` | `SHARED_COORDINATES_FIGURES_SUCCESSOR_V1` | 7 cifras + 2 afirmaciones |
| `docs/PHASE4_PHYSIOLOGY_COMMON_MECHANISMS.md` | `COMMON_MECHANISMS_FIGURES_SUCCESSOR_V1` | 17 |
| `docs/PHASE3_PHYSIOLOGY_DECISIONS.md` | `PHYSIOLOGY_DECISIONS_FIGURES_SUCCESSOR_V1` | 17 |
| `docs/PHASE3_MECHANISM_MATRIX.md` (prosa) | `MECHANISM_MATRIX_PROSE_FIGURES_SUCCESSOR_V1` | 3 |

Los **pines de código** de la matriz ya tenían su sucesor del 2026-12-30 (`MECHANISM_MATRIX_MEASURED_V2`, 10 cifras);
el cuarto registro sucede la **prosa**, que es otra cosa --«las diez corridas certificadas» aparece tres veces en el
texto y no está en ningún pin-- y lo nombra en vez de repetirlo.

Dos afirmaciones del texto **cambiaron de sentido** y no se suavizaron:

* «Ninguna orden llega al residente por una sola vía común» → **una sí**: en `acs_54m_inferior`, quitarle su escritor
  a `L <- lung_water_clearance` borra el efecto entero de la orden de reperfusión. Lo detectó el **mismo** método que
  la afirmación anterior usaba, que es la razón de conservarlo.
* La asimetría publicada entre ACS y el edema **ya no existe**: las dos vías dicen ahora
  `CONTRIBUTION_DEMONSTRATED_BY_REMOVING_ITS_OWN_WRITER`.

Las cifras **se recomprobaron sobre el árbol de hoy**, no se copiaron: la compuerta de fuente única y la participación
causal se recalcularon en proceso (15 corridas, 225 rutas, 23 pares, 14 demostrados, 9 con ablación aislada), y los
arneses que recalculan cada cifra contra su pin corrieron verdes bajo la vista previa de certificación. Lo que **no**
se movió va escrito también: los 488 minutos irrepresentables para H1, los 122 de agotamiento indefinido, los 29
puntos positivos de la extremidad convectiva, el 0 del término regional, la fracción nutritiva más baja, y las once
invariantes con 0 violaciones. **Ninguna afirmación estructural se cayó.**

---

## 7. Lo que esta línea NO hizo

No tocó `clinical_core/`, el lector, `family_parser.py`, `active_order_context.py`, `family_engine.py`,
`clinical_cases.py`, `cognitive_generator.py`, `candidate_lab/`, `runtime_shadow_families.py`, `validation/`, los
baselines, las concesiones, las instantáneas ni ningún registro sellado anterior --los cinco nuevos se sellaron e
indexaron, y el índice **sólo creció**: 30 líneas añadidas y 0 quitadas, 166 → 171 entradas, `legacy_entries_digest`
sin moverse e `index_problems()` vacío--.

No certificó ni promovió nada: `PHASE2_AMENDMENT_7` sigue `CANDIDATE` y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en
`False`. No cambió lo que ve el residente. No usó IA, no hizo llamadas pagadas, no tocó `demo-estable` y el piloto
sigue **pospuesto**. No relajó ninguna prueba: cada reescritura de una prueba **conserva o refuerza** lo que protegía,
y las que se reescribieron lo dicen en su propia documentación con la medición que lo justifica.
