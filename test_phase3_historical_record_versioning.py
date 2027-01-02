"""P3-388: the versioning contract of code-derived historical records (faculty decision of 2026-11-17).

The contract in one line: a historical record is immutable and says what generated it; a regeneration is compared with it only under the
same generating code; a newer representation is a successor record. Each rule has its negative control here.
"""
import ast
import json
import shutil
from pathlib import Path

import pytest

import historical_records as hr

ROOT = Path(__file__).resolve().parent
#: Written as a literal ON PURPOSE: the digest of the 101 legacy entries the contract found. Moving a legacy pin to make a rewritten record
#: pass would have to change this line too, which is a visible act and not a silent regeneration.
LEGACY_ENTRIES_DIGEST = "1afe6c43ab5e4accb33e4b6924d5f63e8c36e23c21c81760eec7251605b38789"
#: The digest of EVERY entry of the repository's index (legacy, versioned and lineage). It is typed here on purpose: adding a record, or certifying the open lineage
#: record, moves this constant in the same change, and nothing else can move a pin without moving it (adversarial review, finding 3).
#: Moved once, on 2026-12-19, by ADDING PHASE2_AMENDMENT_4.json as an OPEN lineage record (its certification is still to be written). No pin was
#: edited and no record was rewritten: the previous value, dff13ac9ee2943063f1d8c8098fb51584186e16b36b33a7ef140cbce73abae10, covered 137 entries and this one covers 138.
#: Moved again on 2026-12-21 (PHASE2_AMENDMENT_5) by ADDING CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3.json: the sealing and curricular layers changed after
#: 2026-12-19, so the published example stopped being what this code produces and the contract asks for a SUCCESSOR, never a rewrite. No pin was edited and no record
#: was rewritten -- the three earlier representations stay byte for byte and the new one names SUCCESSOR_2 with that file's digest. The previous value,
#: fbd7fdff1d110396f986850d88db3760abfc9fb2abdeefd0e00832119c37d432, covered 139 entries and this one covers 140.
#: Moved again on 2026-12-21 by ADDING CERTIFICATION_RUN_966D50A_SUPERSEDED.json: la corrida de certificacion de 966d50a quedo incompleta por un
#: reinicio del contenedor y la SUPERO el candidato reparado 281098f, asi que sus cifras se sellan como registro VERSIONED -- evidencia de ESE
#: candidato y no una certificacion-- para que no vivan solo en un directorio temporal que ya se perdio dos veces. No lleva datos sensibles: nombres
#: de archivos de prueba y conteos. Ningun pin se edito y ningun registro se reescribio. El valor anterior,
#: 297c44c5c5eeba0d12cb926b3030ffe6bf899215a2a093780d323cf9bb000e07, cubria 140 entradas y este cubre 141.
#: Moved again on 2026-12-22 by ADDING PHASE4_OPIOID_REVIEW_SET.json: el conjunto almacenado de las dieciocho trayectorias de la
#: intoxicacion por opioides, sellado como registro VERSIONED para que una persona docente pueda revisarlas por lotes. No lleva datos
#: sensibles: casos sinteticos de desarrollo, lecturas del motor y las limitaciones declaradas. Ningun pin se edito y ningun registro se
#: reescribio. El valor anterior, 3a7ad856dab3ed953471949957f3689cb7db68bce231dd469eae1675726fe7f8, cubria 141 entradas y este cubre 142.
#: Moved again on 2026-12-22 by ADDING PHASE5_GI_CLOSURE.json: el registro del cierre progresivo de la hemorragia
#: digestiva, sellado como registro VERSIONED, con las cifras agregadas de los cuatro estudios del ciclo. No lleva
#: datos sensibles: casos sinteticos de desarrollo, lecturas del nucleo y del motor, y las limitaciones declaradas.
#: Ningun pin se edito y ningun registro se reescribio. El valor anterior,
#: 866f194e8e200e2b9f9523469411875dabe3ad1a396abf691bd0ef3147208acc, cubria 142 entradas y este cubre 143.
#: Moved again on 2026-12-22 (FD-ROUTE2-15) by ADDING the two measurement records of the second routing batch:
#: PHASE5_ROUTING_EXECUTION_FREQUENCY.json, la frecuencia de ejecucion real de cada sitio del censo del dominio de presion -- que es la cuarta
#: columna del criterio de priorizacion y la LEE codigo ejecutable--, y PHASE5_ROUTED_READER_REACH.json, cuantas veces cada lector enrutado
#: llega de verdad a la vista. Los dos son mediciones de desarrollo sin datos sensibles: conteos de llamadas por funcion en dos encuentros
#: sinteticos. Se sellaron como registros VERSIONED y se indexaron ANTES de que ningun indice ni ninguna lectura los tocara, que es el unico
#: momento en que reemplazar la representacion es correcto. Ningun pin se edito y ningun registro se reescribio. El valor anterior,
#: 866f194e8e200e2b9f9523469411875dabe3ad1a396abf691bd0ef3147208acc, cubria 142 entradas y este cubre 144.
#: Moved again on 2026-12-22 by INTEGRATING the two cycles above into one tree: ninguno de los tres registros se
#: reescribio y ningun pin anterior se edito; el indice es la UNION de las entradas de los dos lados, comprobada
#: entrada por entrada (ninguna choca), y por eso el digesto no es el de ninguno de los dos. El del cierre de GI,
#: cd745dfbabd2cff6ea5fcca5c11d7f3b00bc8e65c417aca7180bb45788ecff38, cubria 143 entradas y el del segundo lote de
#: enrutado, f2933a401f4184b8b3e7ae7f9a33644fa504c8542c9428e6ef547fbbb981b490, cubria 144 contando desde 142: los dos
#: partieron del mismo valor de 142 entradas. Este cubre las 145 del arbol integrado, y se recomputo con
#: hr.entries_digest sobre el indice resuelto, no a mano.
#: 2026-12-22, promocion tecnica de la Enmienda 5: su entrada paso de LINEAGE_RECORD_OPEN_UNTIL_CERTIFIED,
#: que no lleva sha porque el registro todavia cambia, a LINEAGE_RECORD con el sha256 del archivo ya
#: certificado (c9faa671...). Es el mismo movimiento que hizo la Enmienda 4 al certificarse: NO entra una
#: entrada nueva -- siguen siendo 145 -- y ningun pin anterior se edito. El indice vuelve a dar 0 problemas y
#: el digesto se recomputo con hr.entries_digest sobre el indice resuelto, no a mano. El valor anterior,
#: 1724bf3dcc197084c53fdb591e650274bcb18ce54ce3211c07ce9b27d1deb2fa, es el de esas mismas 145 entradas con la
#: de la Enmienda 5 todavia abierta.
#: 2026-12-23 (TD-481): 145 -> 147. Las DOS entradas nuevas son los sucesores que la promocion de la Enmienda 5
#: obligo a sellar -- cambio `test_integration_cost_analysis.py`, una de las tres partes del codigo generador
#: de los dos registros de enrutado, asi que el contrato pide una representacion nueva --:
#: PHASE5_ROUTING_EXECUTION_FREQUENCY_SUCCESSOR.json y PHASE5_ROUTED_READER_REACH_SUCCESSOR.json. Las dos
#: primeras representaciones siguen indexadas con sus bytes y ningun pin anterior se edito.
#: 2026-12-27 (consolidacion): 147 -> 149. Las dos entradas nuevas, y por que cada una:
#:  · PHASE2_AMENDMENT_5_PREVIEW_FREE_CONFIRMATION.json -- la EVIDENCIA de la confirmacion integral SIN vista
#:    previa (corrida 51490381945 sobre bb78690). El registro de linaje `PHASE2_AMENDMENT_5.json` NO se edito:
#:    es LINEAGE_RECORD con sus bytes fijados, y la confirmacion se escribe como registro propio que lo nombra.
#:  · CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3_PHASE5_PARALLEL.json -- el gemelo que la fusion destapo: la
#:    linea `clinical-encounter-v0.13` y la linea phase-5 acunaron EN PARALELO dos representaciones distintas con
#:    el mismo nombre. La de v0.13 (20 dic) conserva el nombre y la cadena; la de phase-5 (21 dic) se conserva
#:    byte a byte bajo otro nombre y se indexa con sus propios bytes. Ninguna se reescribio. Cual de las dos
#:    historias vale es una decision docente, declarada en el registro de deuda.
#: Ningun pin anterior se movio, y `LEGACY_ENTRIES_DIGEST` sigue siendo el mismo.
# `TD-498`, 2026-12-27: el digesto sube a 151 entradas con la QUINTA representacion del ejemplo publicado
# (`CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_5`). Nacio porque la consolidacion cambio
# `clinical_trace_example.py` --gano la nota de la colision gemela-- y ese archivo entra en la huella del
# codigo generador: se midio, y las tres unicas claves distintas respecto de la cuarta son ese digesto, la
# huella y el digesto del registro. Ni una palabra de lo que el registro DICE cambio. `LEGACY_ENTRIES_DIGEST`
# no se movio, y ninguna representacion anterior se toco.
# `TD-501`, 2026-12-27: el digesto sube a 152 entradas con `CASE_WORKSHOP_ANCHORING`, el registro NUEVO que
# devuelve al taller docente el veredicto de anclaje que `TD-493` le quito al cortar el camino de la
# aplicacion al nucleo. No reescribe ni sustituye a nadie: es una lectura fechada de la regla certificada
# del arribo sobre las 31 variantes del banco, que la pantalla lee como JSON. `LEGACY_ENTRIES_DIGEST` no se
# movio, y ninguna representacion anterior se toco.
# `TD-522`, 2026-12-28: 153 -> 154 con `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_7`, el sucesor que la
# version `CT-3` del lector obliga a sellar. La version del lector es parte de lo que el registro dice de si
# mismo, asi que un lector nuevo produce una representacion SUCESORA y nunca una correccion: las siete
# representaciones anteriores siguen indexadas con sus bytes y ningun pin anterior se edito. El valor anterior,
# d9b1d890adac9c541a6061e8ca160951678324ed3f438c700e971653148e6154, es el de esas mismas 153 entradas bajo
# `CT-2`. `LEGACY_ENTRIES_DIGEST` no se movio.
#
# 2026-12-29 (`FD-GREEN-20`): 154 -> **158**, y la constante llevaba **tres registros sin mover**, que es justo lo
# que esta guarda existe para delatar. Medido contra `895c124b`, que es donde se fijo el valor anterior, desde
# entonces se indexaron cuatro registros y solo UNO es de este cambio:
#   · `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_8.json` -- `9147db22`, la version `CT-4` del lector;
#   · `PHASE2_AMENDMENT_6.json` -- `8c32cf47`, el bloqueo AV estructural, CANDIDATE;
#   · `PHASE2_AMENDMENT_7.json` -- `102a9e99`, la procedencia del deterioro de consciencia de llegada, CANDIDATE;
#   · `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_9.json` -- **este** cambio, el sucesor que obliga a sellar la
#     reparacion del `NameError` de `STATED` en `clinical_trace._framing_use`.
# Con las tres primeras y sin la cuarta el indice daba
# `fe75f203d75dc98a9774ada48ca933a06fb9e9cd71ed7a13bc9d1902f1cf9791`, y se deja escrito aqui para que un lector vea
# cual de los dos tramos es de quien en vez de tener que recalcularlo. Ningun pin anterior se edito, ningun registro
# sellado se reescribio y `LEGACY_ENTRIES_DIGEST` no se movio: el indice solo crecio.
#
# 2026-12-30 (P10-TP, el paquete unico de trayectorias para revision humana): 158 -> **159**. La entrada nueva es
# `PHASE10_TRAJECTORY_REVIEW_PACKAGE_V1.json`, el INDICE del paquete: no reescribe ni sustituye a ningun conjunto de
# revision, y no copia ninguna trayectoria. Los nombra por archivo, digesto de archivo y escenario, de modo que el
# contrato de sucesion no se toca: los conjuntos de origen siguen byte a byte donde estaban y ningun digesto
# historico se recalculo como propio. El valor anterior,
# e2e04c494085b3e96550bab331d033c91f364960cee0a0d6e54bb854da8f6f64, es el de esas mismas 158 entradas.
# `LEGACY_ENTRIES_DIGEST` no se movio y ningun pin anterior se edito: el indice solo crecio.
#
# 2026-12-30 (`TD-803`, mandato docente del 2026-12-30): 159 -> **161**. Las dos entradas nuevas son los registros
# sucesores de las dos mediciones que la reparacion de `TD-597` (`1e74fed4`) dejo atras:
#   · `PHASE12_AMENDMENT_4_INVARIANCE_SUCCESSOR.json` -- la invariancia de la Enmienda 4 sobre los quince casos del
#     censo de hoy;
#   · `PHASE12_MECHANISM_MATRIX_SUCCESSOR.json` -- las diez cifras de la matriz de mecanismos que se movieron, cada
#     una con su clase y su motivo medido.
# Los dos llevan `supersedes: null` **a proposito**: sus antecesores no son archivos de `docs/revision/` sino pines en
# codigo (`BEFORE`, `BEFORE_DIGEST`, `mm.MEASURED`, `fca.MEASURED`), y el contrato exige que `supersedes` nombre un
# registro ya indexado -- `index_problems` lo comprueba. El antecesor va dentro del cuerpo, en
# `succeeds_a_code_pin`, con sus valores literales, y ningun pin se reescribio: los `BEFORE` siguen en sus modulos
# byte por byte y se reconstruyen en cada corrida. El valor anterior,
# becf4178148062bf9ddfdb68d900d45cf4aa21b44cae93f4b7015f0e11a33645, es el de esas mismas 159 entradas.
# `LEGACY_ENTRIES_DIGEST` no se movio, ningun registro sellado se reescribio y el indice solo crecio: el diff del
# archivo es de 12 lineas anadidas y 0 quitadas.
#: *[2026-12-30, `TD-851`]* El digesto se movió al integrar las siete líneas de la jornada, y se mueve
#: **declarando qué entró**: el índice pasó de 161 a **165** registros con cinco sucesores nuevos
#: (`CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_2`, `_10` y `_11`, y `PHASE13_HUMAN_REVIEW_PACKAGE_V1`
#: y `_V2`). Ninguna entrada anterior se reescribió —el índice sólo creció, `index_problems()` sigue
#: vacío— y lo que esta constante protege no cambia: cualquier movimiento POSTERIOR vuelve a romperla.
#: El valor anterior, por si hay que reconstruir la jornada:
#:     af33858f6b792cef36fef22251b684c8abaa5c26378af268a4b61350f83d8e6b
#: *[2026-12-31, `TD-923`]* Se movió otra vez, y otra vez **declarando qué entró**: el índice pasó de 165 a **166**
#: registros con **un** sucesor nuevo, `PHASE14_INTEGRATION_LEVEL_FIGURES_SUCCESSOR.json`
#: (`INTEGRATION_LEVEL_FIGURES_MEASURED_V2`), que publica las tres cifras de `TD-862` recomprobadas sobre el árbol de
#: hoy. Lleva `supersedes: null` por la misma razón que los dos de `TD-597`: su antecesor es texto publicado y
#: comentarios de módulo, no un registro indexado, y va nombrado dentro del cuerpo con sus valores literales. Ninguna
#: entrada anterior se reescribió —el diff del índice es de **6 líneas añadidas y 0 quitadas**—,
#: `LEGACY_ENTRIES_DIGEST` no se movió y `index_problems()` sigue vacío.
#: El valor anterior, el de esas mismas 165 entradas:
#:     5c2a0da39cd9d97b34f27a687285f1210a74ad0a0b0f9195396e0449a4cd8a9c
#: *[2026-12-31, PHASE2_AMENDMENT_8, `TD-902`]* El digesto se mueve de 165 a **168** entradas, y las tres nuevas son
#: exactamente éstas:
#:   · `PHASE2_AMENDMENT_8.json` — el registro de linaje de la OCTAVA enmienda (la cascada de entrega de oxígeno al
#:     lactato), `LINEAGE_RECORD_OPEN_UNTIL_CERTIFIED` y por tanto sin bytes fijados: `CANDIDATE`;
#:   · `PHASE12_AMENDMENT_4_INVARIANCE_SUCCESSOR_2.json` y `PHASE12_MECHANISM_MATRIX_SUCCESSOR_2.json` — las
#:     representaciones SUCESORAS de las dos mediciones cuyo código generador incluye el digesto del núcleo vivo.
#:     Abrir la octava etapa lo movió, así que el contrato pide un sucesor y nunca una reescritura. Las dos V2 siguen
#:     indexadas con sus bytes, y las dos V3 las NOMBRAN en `supersedes` —lo cual la V2 no podía hacer, porque su
#:     antecesor era un pin en código—. **Ninguna cifra medida se movió**: las quince de la invariancia y las diez de
#:     la matriz son idénticas, que es precisamente la invariancia de la octava etapa.
#: Ningún pin anterior se editó, ningún registro sellado se reescribió y `LEGACY_ENTRIES_DIGEST` no se movió: el
#: índice sólo creció. El valor anterior, por si hay que reconstruir esta tanda:
#:     5c2a0da39cd9d97b34f27a687285f1210a74ad0a0b0f9195396e0449a4cd8a9c
#: *[2026-12-31, integracion]* Las dos tandas de arriba se escribieron en paralelo sobre las MISMAS 165 entradas,
#: asi que ninguno de sus dos valores describe el arbol fusionado: una contaba 166 y la otra 168. Al integrarlas el
#: indice queda con las CUATRO entradas nuevas juntas (165 + 1 + 3 = 169 registros, comprobado), y el digesto de abajo se RECOMPUTO sobre el indice ya
#: fusionado en vez de elegir uno de los dos lados. Los dos valores que describian cada tanda por separado:
#:     f01a6f1bf9c00f09dfeee2db9a00ee145a946a7638a5a98b3f51ebd13bd9ca88  (las 166 de TD-923)
#:     362f1fc9920fdde15e95de632ec28e6e08db4b1d0abe51f3b5d9fda09109e278  (las 168 de la octava enmienda)
#: *[2026-12-31, `TD-867`, `TD-868` y `TD-877`]* Se movió otra vez, y otra vez **declarando qué entró**: el índice
#: pasó de 166 a **171** registros con **cinco** nuevos. Uno es la declaración de procedencia de los documentos
#: derivados que el mandato pide de todo indicador dinámico (`DERIVED_DOCUMENT_PROVENANCE.json`,
#: `DERIVED_DOCUMENT_PROVENANCE_V1`); los otros cuatro son los sucesores de las cifras que el censo de ACS dejó
#: obsoletas (`PHASE14_SHARED_COORDINATES_FIGURES_SUCCESSOR.json`, `PHASE14_COMMON_MECHANISMS_FIGURES_SUCCESSOR.json`,
#: `PHASE14_PHYSIOLOGY_DECISIONS_FIGURES_SUCCESSOR.json` y `PHASE14_MECHANISM_MATRIX_PROSE_SUCCESSOR.json`). Los cinco
#: llevan `supersedes: null` por la misma razón que el de `TD-862`: su antecesor es **texto publicado**, no un registro
#: indexado, y va nombrado dentro del cuerpo con sus valores literales. Ninguna entrada anterior se reescribió —el diff
#: del índice es de **30 líneas añadidas y 0 quitadas**—, `LEGACY_ENTRIES_DIGEST` no se movió y `index_problems()`
#: sigue vacío.
#: El valor anterior, el de esas mismas 166 entradas:
#:     f01a6f1bf9c00f09dfeee2db9a00ee145a946a7638a5a98b3f51ebd13bd9ca88
#: *[2026-12-31, integración]* Las dos declaraciones de arriba son correctas **cada una para su línea** y
#: **ninguna describe el árbol fusionado**: una contaba 169 registros (`3dde5901…`) y la otra 171
#: (`9f9852f9…`), porque las dos líneas añadieron registros en paralelo. El valor de abajo se **recomputó**
#: con `historical_records.entries_digest` sobre el índice ya fusionado, que tiene los **174** de ambas
#: (169 + los 5 de los documentos derivados y las cifras sucesoras). No se eligió un lado, y el índice
#: sigue **sólo creciendo**: 0 borrados.
#: *[2026-12-31, `TD-1700`, la duodécima familia]* Se movió otra vez, y otra vez **declarando qué entró**: el
#: índice pasó de 174 a **175** registros con **una** entrada nueva, y una sola:
#:   · `PHASE14_FAMILY_CENSUS_FIGURE_SUCCESSOR.json` (`FAMILY_CENSUS_FIGURE_MEASURED_V3`) — el sucesor de la cifra
#:     del censo de familias, que la integración de la familia del trauma (`92cce6c8`) obligó a sellar al pasar los
#:     adaptadores **registrados** de 10 a 11. Es un sucesor y no una regeneración: el antecesor sigue donde estaba.
#: Medido, no supuesto, contra `bfb24674`, que es donde se fijó el valor anterior: el diff del índice es de **6 líneas
#: añadidas y 0 quitadas**; las entradas añadidas son exactamente una, las quitadas **0** y las entradas comunes
#: reescritas **0** (comparadas una por una, no por el digesto). `LEGACY_ENTRIES_DIGEST` no se movió —sigue siendo el
#: de las mismas 101 heredadas— e `index_problems()` sigue vacío. Lo que esta constante protege no cambia: cualquier
#: movimiento POSTERIOR vuelve a ponerla roja, que es exactamente para lo que existe.
#: El valor anterior, el de esas mismas 174 entradas:
#:     7e747e7fda7f1d8c22ddb685525a3483494dad1d0d5f3aecfd7e62ca978517d8
#: *[2026-12-31, integración de la jornada]* Se movió otra vez, y por la razón que las dos líneas de la tanda
#: documentaron por separado: **un registro sellado envejece en cuanto otra línea mueve su código generador**, y el
#: rojo no dice eso, dice «el contenido no reproduce». Aquí convergen TRES movimientos reales de esta tanda --la
#: corrida limpia añadió el sucesor de los requisitos de la octava; la línea de registros sucesores añadió los cuatro
#: del tono, el opioide y el censo de familias; y esta integración los fusionó--, así que el valor se **recomputa
#: desde el árbol fusionado** y no se hereda de ninguna rama: ninguna de las dos lo medía entero.
#: Medido al integrar, no supuesto: **182** entradas, `index_problems()` vacío, **0** entradas quitadas y **0**
#: comunes reescritas --`docs/revision/` sólo creció, que es lo que el contrato exige--. Lo que esta constante protege
#: no se afloja: cualquier movimiento POSTERIOR vuelve a ponerla roja, que es exactamente para lo que existe.
#: Los valores anteriores, por si hay que reconstruir la cadena: 175 entradas, luego 176
#: (`0366eea317ba7a08ec524706c5ee97a82a16dd895431ab2c830399bf58d139cb`), luego 177
#: (`4d07b2c492ff8f1562f9f55e6075c6bdb8d3766768d55deb226596db7cc11e1a`).
#: *[2026-12-31, `TD-2403` y `TD-2406`, los dos sucesores de los paquetes de revisión]* Se movió otra vez, y otra vez
#: **declarando qué entró**: el índice pasa de **182** a **184** registros con **dos** entradas nuevas, y sólo dos:
#:   · `PHASE10_TRAJECTORY_REVIEW_PACKAGE_V2.json` (`TRAJECTORY_REVIEW_PACKAGE_V2`) — el sucesor del paquete único de
#:     trayectorias, que el sellado de los sucesores del opioide y del conjunto multiescenario del tono obligó a
#:     escribir: la V1 nombraba las representaciones que esos sucesores dejaron **superadas**, así que el paquete
#:     rechazaba su propio conjunto por su regla `A_SUPERSEDED_REPRESENTATION` y la ruta de revisión ya no alcanzaba la
#:     representación viva. Es un sucesor y no una regeneración: la V1 sigue donde estaba, byte por byte.
#:   · `PHASE13_HUMAN_REVIEW_PACKAGE_V3.json` (`HUMAN_REVIEW_PACKAGE_V3`) — el sucesor del paquete de revisión clínica
#:     humana, por la misma razón aguas abajo: su documento derivado se regeneró sin volver a sellar la V2, de modo que
#:     el `document_sha256` de la V2 describía un texto que ya no existía, y sus cifras eran las de antes de esos dos
#:     sucesores. La V1 y la V2 siguen donde estaban, byte por byte.
#: Medido, no supuesto: el diff del índice es de **13 líneas añadidas y 1 quitada** (la quitada es esta misma cifra),
#: las entradas añadidas son exactamente dos, las quitadas **0** y las comunes reescritas **0**;
#: `LEGACY_ENTRIES_DIGEST` no se movió e `index_problems()` sigue vacío.
#: El valor anterior, el de esas mismas 182 entradas:
#:     87da62d69d4c1260755c7e4a94abf9164ef9b522fb5c1a610c0f2b5470a2366d
#: *[2027-01-01, `TD-2550`, certificación técnica de la octava enmienda]* Se movió otra vez, y **qué entró está
#: medido, no supuesto**: el índice pasa de **184** a **185** entradas, con el diff medido contra `27cb445e` en
#: **9 líneas añadidas y 2 quitadas**. Los dos movimientos, y ninguno más:
#:   · `PHASE2_AMENDMENT_8.json` pasa de `LINEAGE_RECORD_OPEN_UNTIL_CERTIFIED` --que no lleva huella, porque el
#:     registro todavía iba a cambiar-- a `LINEAGE_RECORD` con el sha256 del archivo ya certificado (`2016fe5c…`).
#:     Es el mismo movimiento que hicieron la cuarta y la quinta al certificarse: **no** entra una entrada nueva por
#:     este lado y ningún pin anterior se edita.
#:   · `PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS_SUCCESSOR_3.json` (`…MEASURED_V4`) es la entrada nueva: el tercer
#:     sucesor del registro que mide los requisitos de certificación de la octava, que el contrato exige porque el
#:     SUJETO medido cambió de estado (`CANDIDATE` → `CERTIFIED`) y porque su código generador cambió. Los tres
#:     antecesores siguen indexados con sus bytes.
#:   · `PHASE13_HUMAN_REVIEW_PACKAGE_V4.json` (`TD-2555`) y `PHASE10_TRAJECTORY_REVIEW_PACKAGE_V3.json` (`TD-2556`)
#:     son las otras dos entradas nuevas: los dos paquetes de revisión humana guardaban el estado del candidato en el
#:     linaje, y la certificación lo movió. Sus antecesores siguen indexados con sus bytes y no se reescribieron.
#: La línea quitada es el propio `entries_digest` del índice, que se **recomputa** con
#: `historical_records.entries_digest` sobre el índice resuelto. `LEGACY_ENTRIES_DIGEST` no se movió --las mismas 101
#: heredadas-- e `index_problems()` sigue vacío. Lo que esta constante protege no cambia.
#: Total: 184 → **187** entradas, 3 nuevas y 0 quitadas; un pin anterior, el de la octava, pasa de no tener huella a
#: tenerla, que es lo que certificarse hace con un registro de linaje abierto.
#: El valor anterior, el de las 184 entradas de antes de la certificación:
#:     b7cc11e86fb99280a9bb1ebed069ad9b1a646d46efb252f06a5eb93c908535e1
#:
#: `TD-2555`, tercera vez (2027-01-01, integración de las cuatro líneas de la jornada): **187 → 188**, una entrada
#: nueva y 0 quitadas. La entrada es `PHASE13_HUMAN_REVIEW_PACKAGE_V5.json`, el **quinto** sucesor del paquete de
#: revisión humana, y la causa es la misma que la tercera y la cuarta: el registro fija por digesto el documento que
#: describe, y la integración lo regeneró porque las deudas nuevas mueven su conteo. El V4 **no se reescribió** --
#: sigue indexado con sus bytes y el V5 lo nombra como antecesor--, el cambio es de **conteo** y no de contenido
#: clínico (ninguna trayectoria, ninguna limitación, ningún grupo y ningún orden de desbloqueo se mueven), y el V5 se
#: generó con **su propio constructor**, que liga su código generador, no editando un JSON a mano.
#: Que esta constante se mueva es el mecanismo previsto, no una excepción: protege contra un movimiento
#: **silencioso**, y por eso cada movimiento se declara aquí con su entrada y su razón. `LEGACY_ENTRIES_DIGEST` no
#: se movió --las mismas 101 heredadas-- e `index_problems()` sigue vacío.
#: El valor anterior, el de las 187 entradas de la certificación de la octava:
#:     c8c94f9fb34f59e3bf525d2869bdc1290290f63bc6c3d7b90f82bf1734bb2018
ALL_ENTRIES_DIGEST = "346367879df1aa661612ce6d1dbd5f1ce277ca98f1ee733584225391ccb5a9af"
CODE = {"core_digest": "c" * 64, "phase3_layer_digest": "d" * 64, "generator": {"some_generator.py": "e" * 64}}


def _record(**changes) -> dict:
    block = hr.provenance(record_id="EXAMPLE_RECORD_V1", generating_code=CODE, source_data={"rows": [1, 2, 3]}, generated_on="2026-11-17",
                          source_snapshot_id="SOME_SNAPSHOT", grant_id="SOME_GRANT")
    return hr.seal({"record_type": "EXAMPLE", "result": {"value": 42}, "provenance": block, **changes})


# -- the module ---------------------------------------------------------------------------------------------------------------------------------

def test_v1_the_module_is_pure_it_reads_no_clock_and_imports_nothing_of_the_repository():
    tree = ast.parse((ROOT / "historical_records.py").read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add(str(node.module).split(".")[0])
    # *[TD-805, 2026-12-30: `ast` entra con la huella por pieza. Sigue sin ser un reloj, sin leer el entorno y sin
    #  importar nada del repositorio: la pieza se localiza PARSEANDO el archivo, precisamente para no importarlo.]*
    assert imported == {"__future__", "ast", "hashlib", "json", "pathlib", "typing"}
    source = (ROOT / "historical_records.py").read_text(encoding="utf-8")
    for clock in ("datetime", "time.time", "os.environ", "subprocess"):
        assert clock not in source, clock
    assert hr.CONTRACT == "P3-388_HISTORICAL_RECORD_VERSIONING" and hr.SCHEMA_VERSION == 1


# -- the fingerprint of a PIECE, not of the file that contains it (TD-805, 2026-12-30) --------------------------------------------------------

#: A module written for these tests: two pieces that matter and bulk that does not.
PIECE_MODULE = """import os

TABLE = {"a": 1, "b": 2}


@staticmethod
def generate(rows):
    return sorted(rows)


def unrelated_bulk():
    return os.sep
"""


def _piece_module(tmp_path, source=PIECE_MODULE):
    path = tmp_path / "generator.py"
    path.write_text(source, encoding="utf-8")
    return path


def test_v1b_a_part_of_the_generating_code_may_be_a_piece_and_its_fingerprint_is_that_piece_not_the_file(tmp_path):
    """The defect this closes: a generator's file hash makes the fingerprint depend on every byte of the module, so a
    module that grows for unrelated reasons demands a new record although nothing that produces the content moved."""
    path = _piece_module(tmp_path)
    before = {name: hr.piece_sha256(path, name) for name in ("TABLE", "generate")}
    assert before["TABLE"] != before["generate"] and len(set(before.values())) == 2

    grown = tmp_path / "grown" / "generator.py"
    grown.parent.mkdir(parents=True, exist_ok=True)
    grown.write_text(PIECE_MODULE + "\n\ndef more():\n    return 1\n", encoding="utf-8")
    assert hr.file_sha256(grown) != hr.file_sha256(path), "the control does not grow: it measures nothing"
    assert {name: hr.piece_sha256(grown, name) for name in before} == before

    # and a real change of the piece is still caught -- including a change of only its decorator
    for edit in (lambda s: s.replace("return sorted(rows)", "return list(rows)"),
                 lambda s: s.replace("@staticmethod", "@classmethod"),
                 lambda s: s.replace('"b": 2', '"b": 3')):
        changed = tmp_path / "changed.py"
        changed.write_text(edit(PIECE_MODULE), encoding="utf-8")
        moved = {name for name in before if hr.piece_sha256(changed, name) != before[name]}
        assert moved, "a real change of a piece did not move its fingerprint"


def test_v1c_a_piece_that_does_not_resolve_to_exactly_one_definition_fails_closed(tmp_path):
    """A part of the generating code that silently resolved to nothing would be a fingerprint that covers nothing."""
    path = _piece_module(tmp_path)
    for missing in ("nope", "os", "rows"):
        with pytest.raises(ValueError):
            hr.piece_sha256(path, missing)
    twice = tmp_path / "twice.py"
    twice.write_text("def f():\n    return 1\n\n\ndef f():\n    return 2\n", encoding="utf-8")
    with pytest.raises(ValueError):
        hr.piece_sha256(twice, "f")


def test_v1d_code_pieces_builds_the_parts_and_a_module_mapped_to_nothing_is_still_the_whole_file(tmp_path):
    _piece_module(tmp_path)
    parts = hr.code_pieces(tmp_path, {"generator.py": ("TABLE", "generate")})
    assert sorted(parts) == ["generator.py::TABLE", "generator.py::generate"]
    assert parts["generator.py::TABLE"] == hr.piece_sha256(tmp_path / "generator.py", "TABLE")
    whole = hr.code_pieces(tmp_path, {"generator.py": ()})
    assert whole == {"generator.py": hr.file_sha256(tmp_path / "generator.py")}
    # the fingerprint of the two declarations is not the same: narrowing is visible in the record, not silent
    assert hr.code_fingerprint(parts) != hr.code_fingerprint(whole)


# -- the provenance block --------------------------------------------------------------------------------------------------------------------------

def test_v2_a_generated_record_names_its_schema_its_generating_code_its_snapshot_its_grant_its_source_data_and_its_date():
    block = _record()["provenance"]
    assert set(block) == set(hr.PROVENANCE_FIELDS)
    assert block["record_schema_version"] == 1 and block["contract"] == hr.CONTRACT and block["generated_on"] == "2026-11-17"
    assert block["source_snapshot_id"] == "SOME_SNAPSHOT" and block["grant_id"] == "SOME_GRANT" and block["supersedes"] is None
    assert block["generating_code"] == CODE and block["generating_code_fingerprint"] == hr.code_fingerprint(CODE)
    assert block["source_data_digest"] == hr.digest_of({"rows": [1, 2, 3]}) != hr.digest_of({"rows": [1, 2, 4]})
    # a record that stands on no snapshot and no grant says so, explicitly
    free = hr.provenance(record_id="X", generating_code=CODE, source_data=[], generated_on="2026-11-17")
    assert free["source_snapshot_id"] is None and free["grant_id"] is None and hr.provenance_problems(free) == []


@pytest.mark.parametrize("edit, expected", [
    (lambda b: b.pop("grant_id"), hr.MISSING_FIELD),
    (lambda b: b.pop("generated_on"), hr.MISSING_FIELD),
    (lambda b: b.update(contract="ANOTHER_CONTRACT"), hr.WRONG_CONTRACT),
    (lambda b: b.update(record_schema_version=0), hr.WRONG_SCHEMA),
    (lambda b: b.update(record_schema_version=True), hr.WRONG_SCHEMA),
    (lambda b: b.update(record_schema_version="1"), hr.WRONG_SCHEMA),
    (lambda b: b["generating_code"].update(core_digest="f" * 64), hr.FINGERPRINT_MISMATCH),
    (lambda b: b.update(generating_code_fingerprint="0" * 64), hr.FINGERPRINT_MISMATCH),
    (lambda b: b.update(generating_code={}), hr.FINGERPRINT_MISMATCH),
    (lambda b: b.update(generated_on="17/11/2026"), hr.BAD_DATE),
    (lambda b: b.update(generated_on="2026-13-01"), hr.BAD_DATE),
    (lambda b: b.update(record_id="  "), hr.MISSING_FIELD),
    (lambda b: b.update(source_data_digest="abc"), hr.MISSING_FIELD),
    (lambda b: b.update(supersedes={"record": "docs/revision/OLD.json"}), hr.BAD_SUCCESSION),
    (lambda b: b.update(supersedes="docs/revision/OLD.json"), hr.BAD_SUCCESSION),
])
def test_v3_every_defect_of_a_provenance_block_is_refused_by_name(edit, expected):
    block = json.loads(json.dumps(_record()["provenance"]))
    edit(block)
    assert any(item.startswith(expected) for item in hr.provenance_problems(block)), hr.provenance_problems(block)
    with pytest.raises(ValueError):
        hr.seal({"record_type": "EXAMPLE", "provenance": block})


def test_v4_what_is_not_a_record_or_carries_no_provenance_is_named_and_nothing_raises():
    for thing in (None, 7, "record", [], {"record_type": "EXAMPLE"}, {"provenance": "x"}, {"provenance": {}}):
        assert hr.record_problems(thing), thing
    assert hr.NOT_A_RECORD in hr.record_problems(None) and hr.NO_PROVENANCE in hr.record_problems({"a": 1})
    with pytest.raises(ValueError):
        hr.code_fingerprint({})


# -- the seal ----------------------------------------------------------------------------------------------------------------------------------------

def test_v5_a_record_is_sealed_by_the_digest_of_its_content_and_any_edit_breaks_the_seal():
    record = _record()
    assert hr.record_problems(record) == [] and len(record["record_digest"]) == 64
    for edit in (lambda r: r["result"].update(value=43), lambda r: r.update(extra=1), lambda r: r["provenance"].update(grant_id="ANOTHER_GRANT"),
                 lambda r: r.pop("record_type")):
        forged = json.loads(json.dumps(record))
        edit(forged)
        assert hr.SEAL_MISMATCH in hr.record_problems(forged)
    unsealed = {key: value for key, value in record.items() if key != "record_digest"}
    assert hr.record_problems(unsealed) == [hr.NOT_SEALED]
    assert hr.seal(record) == record                                   # sealing a sealed record changes nothing


# -- a regeneration is compared only under the same generating code ------------------------------------------------------------------------------------

def test_v6_a_stored_record_is_compared_with_a_regeneration_only_when_the_same_code_generated_it():
    record = _record()
    assert hr.same_generating_code(record, CODE) is True
    for other in ({**CODE, "phase3_layer_digest": "a" * 64}, {**CODE, "core_digest": "b" * 64}, {**CODE, "generator": {"some_generator.py": "0" * 64}},
                  {key: value for key, value in CODE.items() if key != "generator"}):
        assert hr.same_generating_code(record, other) is False
    assert hr.same_generating_code({"record_type": "LEGACY, NO PROVENANCE"}, CODE) is False
    assert hr.same_generating_code(None, CODE) is False


def test_v7_a_record_is_never_overwritten_with_other_content_and_only_a_sealed_one_is_written(tmp_path):
    record, target = _record(), tmp_path / "EXAMPLE.json"
    first = hr.write(target, record)
    assert first == hr.file_sha256(target) and json.loads(target.read_text(encoding="utf-8")) == record
    assert hr.write(target, record) == first                            # the same content again is the same file
    regenerated = _record(result={"value": 43})
    with pytest.raises(FileExistsError, match="successor"):
        hr.write(target, regenerated)                                   # new code's output is a NEW record, never this one rewritten
    assert hr.file_sha256(target) == first
    with pytest.raises(ValueError):
        hr.write(tmp_path / "UNSEALED.json", {"record_type": "EXAMPLE"})
    assert not (tmp_path / "UNSEALED.json").exists()


# -- the index: immutability on disk ---------------------------------------------------------------------------------------------------------------------

def test_v8_every_record_of_the_repository_is_indexed_and_is_byte_for_byte_what_the_index_pins():
    """THE no-silent-regeneration check of the whole repository: a historical record whose bytes moved fails here, by name."""
    assert hr.index_problems(ROOT) == []
    index = hr.load_index(ROOT)
    on_disk = {path.name for path in (ROOT / hr.RECORD_DIR).glob("*.json")} - {Path(hr.INDEX_PATH).name}
    assert set(index["records"]) == on_disk
    assert all(entry["class"] in hr.CLASSES for entry in index["records"].values())
    assert index["contract"] == hr.CONTRACT and index["adopted_on"] == "2026-11-17"


def test_v9_the_legacy_entries_are_the_ones_the_contract_found_and_their_pins_cannot_be_moved_silently():
    index = hr.load_index(ROOT)
    legacy = {name for name, entry in index["records"].items() if entry["class"] == hr.LEGACY_UNVERSIONED}
    assert len(legacy) == 101 and index["legacy_entries_digest"] == hr.legacy_digest(index) == LEGACY_ENTRIES_DIGEST
    assert {"P2X3_phase2_closure.json", "PHASE2_AMENDMENT_1.json", "PHASE2_AMENDMENT_2.json", "PHASE3_FACULTY_REVIEW_CHECKPOINT.json",
            "PHASE3_GI_PRESSURE_PROMOTION_CHECKPOINT.json", "GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1.json", "GI_DEVELOPMENT_SNAPSHOT_V1.json"} <= legacy
    assert "HISTORICAL_RECORD_INDEX.json" not in index["records"]
    assert not any(entry.get("class") == hr.LEGACY_UNVERSIONED and "provenance" in entry for entry in index["records"].values())
    assert hr.entries_digest(index) == ALL_ENTRIES_DIGEST, "an entry of the index moved: a new record, a certified lineage record, or a pin that must not move"
    versioned = {name: entry for name, entry in index["records"].items() if entry["class"] == hr.VERSIONED}
    assert versioned and all(set(entry) == {"class", "file_sha256", "record_id", "record_digest"} for entry in versioned.values())
    lineage = {name for name, entry in index["records"].items() if entry["class"] in (hr.LINEAGE_RECORD_OPEN, hr.LINEAGE_RECORD)}
    # PHASE2_AMENDMENT_5: el conjunto se DERIVA del linaje en vez de nombrarse a mano, para que abrir una enmienda no
    # cueste una edición aquí. Son los registros de los miembros del linaje que no están entre los heredados: hoy la
    # tercera, la cuarta y la quinta (los de la primera y la segunda son entradas heredadas, y el del cierre también).
    # Lo que esta prueba protege no cambia, y queda MÁS fuerte: una entrada ABIERTA es exactamente la de un miembro sin
    # certificar y no lleva pin de bytes; una certificada sí lo lleva; y ninguna otra entrada puede estar abierta.
    import runtime_shadow as rs
    miembros = {Path(member.record).name for member in rs.CORE_LINEAGE if member.record}
    assert lineage == miembros - legacy, sorted(lineage ^ (miembros - legacy))
    abiertos = {name for name, entry in index["records"].items() if entry["class"] == hr.LINEAGE_RECORD_OPEN}
    sin_certificar = {name for name in lineage
                      if json.loads((ROOT / hr.RECORD_DIR / name).read_text(encoding="utf-8"))
                      .get("certification", {}).get("status") != "CERTIFIED"}
    assert abiertos == sin_certificar, sorted(abiertos ^ sin_certificar)
    assert all(set(index["records"][name]) == {"class", "file_sha256"} for name in lineage - abiertos)
    assert all(set(index["records"][name]) == {"class"} for name in abiertos)


@pytest.fixture
def small_repository(tmp_path):
    """A repository with three records and their index: a legacy one, a versioned one and its successor."""
    directory = tmp_path / hr.RECORD_DIR
    directory.mkdir(parents=True)
    (directory / "LEGACY.json").write_text(json.dumps({"old": True}) + "\n", encoding="utf-8")
    first = _record()
    first_sha = hr.write(directory / "EXAMPLE_V1.json", first)
    block = hr.provenance(record_id="EXAMPLE_RECORD_V2", generating_code={**CODE, "phase3_layer_digest": "a" * 64}, source_data={"rows": [1, 2, 3]},
                          generated_on="2026-12-01", supersedes={"record": f"{hr.RECORD_DIR}/EXAMPLE_V1.json", "file_sha256": first_sha})
    hr.write(directory / "EXAMPLE_V2.json", hr.seal({"record_type": "EXAMPLE", "result": {"value": 43}, "provenance": block}))
    index = {"contract": hr.CONTRACT, "records": {
        "LEGACY.json": hr.index_entry(directory / "LEGACY.json", hr.LEGACY_UNVERSIONED),
        "EXAMPLE_V1.json": hr.index_entry(directory / "EXAMPLE_V1.json", hr.VERSIONED),
        "EXAMPLE_V2.json": hr.index_entry(directory / "EXAMPLE_V2.json", hr.VERSIONED)}}
    index["legacy_entries_digest"] = hr.legacy_digest(index)
    (tmp_path / hr.INDEX_PATH).write_text(json.dumps(index), encoding="utf-8")
    return tmp_path


def _rewrite_index(root, edit):
    index = json.loads((root / hr.INDEX_PATH).read_text(encoding="utf-8"))
    edit(index)
    (root / hr.INDEX_PATH).write_text(json.dumps(index), encoding="utf-8")


def test_v10_a_successor_record_leaves_the_record_it_supersedes_where_it_was(small_repository):
    assert hr.index_problems(small_repository) == []
    directory = small_repository / hr.RECORD_DIR
    newer = json.loads((directory / "EXAMPLE_V2.json").read_text(encoding="utf-8"))
    assert newer["provenance"]["supersedes"]["file_sha256"] == hr.file_sha256(directory / "EXAMPLE_V1.json")
    assert json.loads((directory / "EXAMPLE_V1.json").read_text(encoding="utf-8"))["result"] == {"value": 42}     # the older evidence, untouched


def test_v11_every_way_of_regenerating_or_losing_a_record_is_refused_by_name(small_repository):
    directory = small_repository / hr.RECORD_DIR
    saved = {name: (directory / name).read_bytes() for name in ("LEGACY.json", "EXAMPLE_V1.json", "EXAMPLE_V2.json")}

    def restore():
        for name, content in saved.items():
            (directory / name).write_bytes(content)

    # the bytes of a legacy record changed (a "regeneration under new code")
    (directory / "LEGACY.json").write_text(json.dumps({"old": True, "regenerated": True}) + "\n", encoding="utf-8")
    assert hr.index_problems(small_repository) == [f"{hr.BYTES_CHANGED}: LEGACY.json"]
    # ... and moving its pin to the new bytes does not make it pass: the legacy part of the index is sealed
    index_before = (small_repository / hr.INDEX_PATH).read_bytes()
    _rewrite_index(small_repository, lambda index: index["records"]["LEGACY.json"].update(file_sha256=hr.file_sha256(directory / "LEGACY.json")))
    assert hr.index_problems(small_repository) == [hr.LEGACY_REWRITTEN]
    (small_repository / hr.INDEX_PATH).write_bytes(index_before)
    restore()
    # a versioned record edited in place, with its seal recomputed: the index still pins the bytes it had
    forged = json.loads(saved["EXAMPLE_V1.json"])
    forged["result"] = {"value": 99}
    (directory / "EXAMPLE_V1.json").write_text(json.dumps(hr.seal(forged), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    assert f"{hr.BYTES_CHANGED}: EXAMPLE_V1.json" in hr.index_problems(small_repository)
    restore()
    # a record deleted, a record nobody indexed, an entry of no known class
    (directory / "EXAMPLE_V2.json").unlink()
    assert hr.index_problems(small_repository) == [f"{hr.RECORD_MISSING}: EXAMPLE_V2.json"]
    restore()
    (directory / "UNINDEXED.json").write_text("{}", encoding="utf-8")
    assert hr.index_problems(small_repository) == [f"{hr.NOT_INDEXED}: UNINDEXED.json"]
    (directory / "UNINDEXED.json").unlink()
    _rewrite_index(small_repository, lambda index: index["records"]["EXAMPLE_V1.json"].update({"class": "REGENERABLE"}))
    assert f"{hr.UNKNOWN_CLASS}: EXAMPLE_V1.json" in hr.index_problems(small_repository)
    (small_repository / hr.INDEX_PATH).write_bytes(index_before)
    # a successor whose predecessor is not the pinned one
    _rewrite_index(small_repository, lambda index: index["records"].pop("EXAMPLE_V1.json"))
    (directory / "EXAMPLE_V1.json").unlink()
    assert any(item.startswith(hr.SUCCESSOR_BROKEN) for item in hr.index_problems(small_repository))
    # an index that cannot be read is a refusal, never a pass
    (small_repository / hr.INDEX_PATH).write_text("{not json", encoding="utf-8")
    assert hr.index_problems(small_repository) and hr.index_problems(small_repository)[0].startswith(hr.NOT_A_RECORD)


def test_v12_a_lineage_record_is_open_only_until_it_is_certified_and_then_it_is_pinned(tmp_path):
    directory = tmp_path / hr.RECORD_DIR
    directory.mkdir(parents=True)
    path = directory / "PHASE2_AMENDMENT_9.json"
    path.write_text(json.dumps({"certification": {"status": "CANDIDATE"}}), encoding="utf-8")
    index = {"contract": hr.CONTRACT, "records": {path.name: hr.index_entry(path, hr.LINEAGE_RECORD_OPEN)}}
    index["legacy_entries_digest"] = hr.legacy_digest(index)
    (tmp_path / hr.INDEX_PATH).write_text(json.dumps(index), encoding="utf-8")
    assert "file_sha256" not in index["records"][path.name] and hr.index_problems(tmp_path) == []
    path.write_text(json.dumps({"certification": {"status": "CANDIDATE", "note": "still being written"}}), encoding="utf-8")
    assert hr.index_problems(tmp_path) == []                            # open: its bytes may still move
    path.write_text(json.dumps({"certification": {"status": "CERTIFIED"}}), encoding="utf-8")
    assert hr.index_problems(tmp_path) == [f"{hr.OPEN_RECORD_IS_CERTIFIED}: {path.name}"]      # the moment it says CERTIFIED it must be pinned
    _rewrite_index(tmp_path, lambda data: data["records"].update({path.name: hr.index_entry(path, hr.LINEAGE_RECORD)}))
    assert hr.index_problems(tmp_path) == []
    path.write_text(json.dumps({"certification": {"status": "CERTIFIED", "edited": True}}), encoding="utf-8")
    assert hr.index_problems(tmp_path) == [f"{hr.BYTES_CHANGED}: {path.name}"]


def test_v12b_no_class_of_the_index_can_be_used_to_unpin_another_record(small_repository):
    """Adversarial review, finding 3: a lineage class is only for the own record of a core successor, and a versioned entry names the record's own id and seal."""
    directory = small_repository / hr.RECORD_DIR
    assert hr.is_lineage_record_name("PHASE2_AMENDMENT_3.json") and hr.is_lineage_record_name("PHASE2_AMENDMENT_12.json")
    for name in ("PHASE2_AMENDMENT_X.json", "PHASE2_AMENDMENT_3.md", "PHASE3_FRF_TONE_V1_CANDIDATE.json", "XPHASE2_AMENDMENT_3.json", "PHASE2_AMENDMENT_.json"):
        assert not hr.is_lineage_record_name(name), name
    # a versioned record reclassified as an OPEN lineage record would be free to change: refused by name, whatever its bytes
    for kind in (hr.LINEAGE_RECORD_OPEN, hr.LINEAGE_RECORD):
        _rewrite_index(small_repository, lambda data, kind=kind: data["records"].update({"EXAMPLE_V1.json": hr.index_entry(directory / "EXAMPLE_V1.json", kind)}))
        assert f"{hr.LINEAGE_CLASS_MISUSED}: EXAMPLE_V1.json" in hr.index_problems(small_repository)
    _rewrite_index(small_repository, lambda data: data["records"].update({"EXAMPLE_V1.json": hr.index_entry(directory / "EXAMPLE_V1.json", hr.VERSIONED)}))
    assert hr.index_problems(small_repository) == []
    before = hr.entries_digest(hr.load_index(small_repository))
    # a re-sealed rewrite with its pin moved: the entry is consistent again, and the digest of the entries is what moved
    stored = json.loads((directory / "EXAMPLE_V1.json").read_text(encoding="utf-8"))
    rewritten = hr.seal({**{key: value for key, value in stored.items() if key != "record_digest"}, "result": {"value": 99}})
    (directory / "EXAMPLE_V1.json").write_text(json.dumps(rewritten, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    assert f"{hr.BYTES_CHANGED}: EXAMPLE_V1.json" in hr.index_problems(small_repository)
    _rewrite_index(small_repository, lambda data: data["records"]["EXAMPLE_V1.json"].update({"file_sha256": hr.file_sha256(directory / "EXAMPLE_V1.json")}))
    assert f"{hr.ENTRY_NAMES_ANOTHER_RECORD}: EXAMPLE_V1.json" in hr.index_problems(small_repository)      # the pinned seal is still the old record's
    _rewrite_index(small_repository, lambda data: data["records"].update({"EXAMPLE_V1.json": hr.index_entry(directory / "EXAMPLE_V1.json", hr.VERSIONED)}))
    assert hr.entries_digest(hr.load_index(small_repository)) != before, "what no check of the index alone can see is seen by the pinned digest of its entries"


def test_v13_the_real_index_on_a_copy_refuses_a_regenerated_historical_checkpoint(tmp_path):
    """The same control on the repository's own records: regenerate one certified checkpoint in a copy and the index names it."""
    shutil.copytree(ROOT / hr.RECORD_DIR, tmp_path / hr.RECORD_DIR)
    assert hr.index_problems(tmp_path) == []
    target = tmp_path / hr.RECORD_DIR / "PHASE3_GI_PRESSURE_PROMOTION_CHECKPOINT.json"
    record = json.loads(target.read_text(encoding="utf-8"))
    record["regenerated_under_new_code"] = True
    target.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    assert hr.index_problems(tmp_path) == [f"{hr.BYTES_CHANGED}: PHASE3_GI_PRESSURE_PROMOTION_CHECKPOINT.json"]
