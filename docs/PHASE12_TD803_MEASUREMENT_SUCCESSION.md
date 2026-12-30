# `TD-803` · Las dos mediciones que la reparación de `TD-597` dejó atrás, y sus versiones sucesoras

Fecha: 2026-12-30. Rama: `phase-12-td803`, desde la cabeza publicada de `clinical-encounter-v0.13` (`1771791d`).
Decisión que lo autoriza: **mandato docente del 2026-12-30, punto 2** («Autorizo medir primero el alcance de las
diferencias y, cuando estén justificadas, emitir versiones sucesoras de las dos mediciones. No reescribas ni elimines
los BEFORE históricos»). Deuda: cierra `TD-803`, reconcilia `TD-623`, abre `TD-804`.

Distingo en todo el documento: **implementado** · **efectivamente probado** · **pendiente**.

Lo que esto **no** es: ni una certificación, ni una magnitud aprobada, ni una autoridad ampliada, ni una validación
clínica o educativa. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y `PHASE2_AMENDMENT_7` sigue `CANDIDATE`.
`clinical_core/` no se editó: **0 líneas de diff**, comprobado con `git diff --numstat -- clinical_core/` y fijado por
una prueba.

---

## 1 · El hallazgo que va primero: **ninguna de las diez es un cambio de fisiología**

Las diez pruebas rojas venían de **un solo commit** y de **ninguna enmienda**.

La prueba decisiva es una reconstrucción: se le da al núcleo de **hoy** —el candidato de la Enmienda 7, cuatro
enmiendas después de `cc3dede`— el **arribo histórico**, y devuelve el `BEFORE` entero **byte a byte**: los diez
digestos por caso y el digesto del conjunto
(`da37e103384f9a1c906929c05be06d498f871acae4da95068774c0e30d5d136a`). No hay que copiar nada ni fijar una tabla a
mano, porque `clinical_core/acs_reference.py` tiene **0 líneas de diff** contra `cc3dede`: la reconstrucción llama a
la misma función que llamaba el adaptador de entonces.

La segunda medición, independiente: revertir **sólo** el adaptador de ACS en memoria, sin tocar el núcleo, deja los
dos archivos enteros en verde — **51 aprobadas, 0 fallas** sobre el candidato de la Enmienda 7 con la vista previa.

Así que las Enmiendas 4, 5, 6 y 7 **no movieron a ningún paciente de ninguna familia**, que es exactamente lo que el
encabezado de `test_phase2_amendment_4_invariance.py` afirma. Lo que estaba desfasado era la medición, no el núcleo.

## 2 · Qué pasó, medido sobre los árboles donde se escribió cada cifra

`1e74fed4` («El punto de extensión del arribo») reparó un defecto real y declarado (`TD-597`): el adaptador de ACS
**ignoraba el `case_id`** y devolvía una referencia fija de la Fase 2. La `sbp` 104 de esa referencia es exactamente
la de `acs_70f_left_main`, y esa coincidencia tapaba el defecto. Tras la reparación el adaptador lee el caso que se
está atendiendo y declara los **seis** pacientes de ACS del banco en vez de uno.

| Árbol | Qué entregaba el adaptador de ACS | Las dos mediciones |
|---|---|---|
| `cc3dede` | la referencia fija de la Fase 2 | `BEFORE` se midió aquí |
| `085cfd78` | la referencia fija de la Fase 2 | las dos **verdes** |
| `1e74fed4` | el arribo del propio caso, seis casos | **diez** rojas |
| `1771791d` (base de esta rama) | ídem | las mismas diez rojas |

## 3 · Las cuatro clases del mandato, con cada diferencia en la suya

| # | Aserción | Antes | Ahora | Clase |
|---|---|---|---|---|
| 1 | `invariance::test_no_case_…_declares_a_reserve` | `seen == 10` | 15 | **censo** |
| 2 | `invariance::…derives_exactly_what_it_derived…` (cinco claves nuevas) | 10 claves | 15 claves | **censo** |
| 3 | `invariance::…` · `acs_70f_left_main` | `59be7ffcbe2c9e2c` | `77c7cae87b6f2c55` | **representación del arribo** |
| 4 | `matrix::test_h1` · `M["cases"]` | 10 | 15 | **censo** |
| 5 | `matrix::test_c2` · `exercise_ceiling` | 2 | 3 | **representación del arribo** |
| 6 | `matrix::test_d2` · veredicto del agua pulmonar del ACS | `ACTIVATED_WITH_NO_DEMONSTRATED_CONTRIBUTION` | `CONTRIBUTION_DEMONSTRATED_BY_REMOVING_ITS_OWN_WRITER` | **representación del arribo** |
| 7 | `matrix::test_d6` · compuerta específica en `acs_70f_left_main` | 1 escritura, mueve | 0 escrituras, no mueve | **representación del arribo** |
| 8 | `matrix::test_d7` · `written_and_not_read` | 2 vías | 1 vía | **representación del arribo** |
| 9 | `matrix::test_e3` · órdenes sin vía común | `{asthma}` | `{acs, asthma}` | **representación del arribo** |
| 10 | `matrix::test_g3` · `l3b_is_at_its_ceiling…` en ACS | `True` | `False` (y `l4_deficit…` `False` → `True`) | **representación** + **censo** |

**Infraestructura: 0.** La vista previa de certificación no causa ninguna de estas diferencias: las dos fallas de la
invariancia salen **igual con ella y sin ella**, y las ocho de la matriz sólo son *visibles* con ella porque sin la
vista previa el portón de linaje salta ese archivo entero (40 saltadas). **Fisiología: 0**, por la §1.

### 3.1 · El motivo exacto de la única diferencia que no es de censo

El arribo de `acs_70f_left_main` cambió en **cinco** campos, y en ninguno más. Los quince valores que el caso sí
declara —`sbp` 104 incluida— son **idénticos** en los dos árboles:

| Campo | Referencia fija de la Fase 2 | El caso, por la regla certificada |
|---|---|---|
| `pump_reserve` | 0,5 | 1,0 |
| `arrival_oxygen_debt` | 20,0 | 0,0 |
| `arrival_lactate_excess` | 2,1 | 0,0 |
| `arrival_delivery_ratio` | 0,34 | 1,0 |
| `intrinsic_respiratory_rate` | 16,0 | `None` |

De ahí cuelgan las seis diferencias de la matriz, por **una** causa aguas arriba: sin deuda de oxígeno ni exceso de
lactato en la llegada, ese paciente pasa de **traer** la pulsión simpática a **ejercerla**, su oxígeno deja de cambiar
ninguna escritura común, la compuerta del lactato se queda sin nada que compuertar, y retirarle su propio escritor del
agua pulmonar **sí** mueve la trayectoria.

**El alcance clínico, medido en los 61 minutos de ese paciente:** presión sistólica, diastólica, PAM, SpO₂, relleno
capilar, gasto relativo y entrega relativa quedan **idénticos** (diferencia máxima 0,0). Se mueven la frecuencia
cardíaca (hasta 10,9 /min: 91,8 → 83,1 al minuto 0, y la vieja derivaba hasta 94 mientras la nueva se queda plana), la
frecuencia respiratoria (hasta 10,0 /min) y el lactato (hasta 0,54 mmol/L: la vieja aclaraba de 3,10 a 2,56, la nueva
se queda en 3,10).

## 4 · Las versiones sucesoras, con los siete elementos que el mandato enumera

Los antecesores **no se tocan**. `BEFORE`, `BEFORE_DIGEST`, `mm.MEASURED` y `fca.MEASURED` siguen en sus módulos byte
por byte, y las pruebas los vuelven a comprobar por lo que son. Lo que se añade:

| Elemento del mandato | Dónde está |
|---|---|
| valores originales | `succeeds_a_code_pin.values` / `.pins` de cada registro, y los pines intactos en el código |
| procedencia | bloque `provenance` del contrato `P3-388` (huella del código generador, pieza por pieza) |
| candidatos | `cc3dede` para el antecesor; el candidato de la Enmienda 7 con su digesto para el sucesor |
| entornos | `measured_on.environment`, incluida la razón de la vista previa |
| digestos | el del conjunto antes y después, y `record_digest` sellando cada registro |
| posibilidad de reconstrucción | `test_every_family_derives_exactly_what_it_derived_before_the_amendment`, que **reconstruye** el `BEFORE` en cada corrida |
| motivo exacto de cada diferencia | `superseded_figures`, diez filas con su clase y su causa medida |

Los dos registros sellados, `VERSIONED` bajo el contrato `P3-388` e indexados (159 → **161** entradas, diff del índice
de **12 líneas añadidas y 0 quitadas**):

- `docs/revision/PHASE12_AMENDMENT_4_INVARIANCE_SUCCESSOR.json` (`PHASE2_AMENDMENT_4_INVARIANCE_V2`);
- `docs/revision/PHASE12_MECHANISM_MATRIX_SUCCESSOR.json` (`MECHANISM_MATRIX_MEASURED_V2`).

**Por qué los dos llevan `supersedes: null`, y no es un descuido.** El contrato exige que `supersedes` nombre un
registro **ya indexado** en `docs/revision/`, y `historical_records.index_problems` lo comprueba (`SUCCESSOR_BROKEN`).
Los antecesores de estas dos mediciones no son archivos: son **pines en código**. Usar `supersedes` para ellos rompería
el índice. El antecesor va, entero y con sus valores literales, en el bloque `succeeds_a_code_pin` del cuerpo, que
declara además por qué el campo va en nulo.

## 5 · El control adversarial de cada sucesor

Cada medición nueva tiene que **seguir mordiendo**, y las dos mitades de lo que un pin protege —las entradas y el
código— se controlan por separado:

| Control | Qué inyecta | Resultado medido |
|---|---|---|
| `…pin_still_bites_when_a_patient_really_moves` | +0,1 mmHg de sistólica en el arribo, en memoria | los **15** digestos se mueven |
| `…bites_a_change_in_the_core_itself_measured_on_a_copy` | una parte por millón en el retorno de `arterial_pressures`, **sobre una copia** de `clinical_core/` en un subproceso | `c4e96b6c4bce35e2` → `0704c10abd4a6e4f`, y el árbol queda con **0 líneas** de diff en el núcleo |
| `test_i2_…_still_bites_when_the_arrival_moves` | devolver a ACS la referencia fija, en memoria | **las diez** cifras vuelven a su valor anterior, y al salir vuelven a la sucesora |
| `…restores_an_arrival_the_live_adapter_no_longer_gives` | nada: mide | los cinco campos difieren y **sólo** esos cinco; la reconstrucción no es una tautología |
| `test_i3_the_core_is_not_edited_by_any_of_this` | nada: mide | `git diff --numstat -- clinical_core/` vacío |

**Por qué el control del pin perturba el arribo y no una ganancia del perfil, medido y no supuesto:** la medición de
la invariancia llama al núcleo **sin ningún escritor de enfermedad** (`cc.run(anchors, (), …)`), que es como se midió
`BEFORE`. Sin escritores no hay déficit que las ganancias escalen, así que la mayoría es inerte aquí —`gi_bleed_57m`
cierra los 60 minutos con pulsión simpática 0,0— y usarlas como control daría una **mordida falsa**. Esa misma inercia
explica por qué `acs_70f_left_main` fue el único paciente que se movió: era el único cuyo **arribo** declaraba deuda,
exceso de lactato y reserva de bomba, y por tanto el único con algo que el núcleo hiciera evolucionar.

## 6 · Lo que la reparación dejó abierto, y que no se tapa (`TD-804`)

El arribo certificado de ACS **no lee** la severidad de llegada que la referencia fija sí llevaba, y el mapeo
certificado **no lo declara**: `CERTIFIED_ARRIVAL_MAPPINGS["acs"]["does_not_cover"]` nombra sólo la reserva
cronotrópica y los arribos no sinusales. Medido sobre los 15 casos del censo de hoy: **ninguno** declara una reserva
de bomba distinta de 1,0, y sólo `pulmonary_embolism_61m` declara deuda de oxígeno y razón de entrega < 1.

**Contradicción documental que señalo y no resuelvo.** `TD-623` y `CLAUDE.md` dicen que `acs_70f_left_main` es «el
único caso del banco con reserva de bomba 0,5». Esa frase describe la **referencia fija de la Fase 2**, no al
paciente: el caso nunca declaró una reserva de bomba, y desde `1e74fed4` el adaptador entrega 1,0. Las mediciones que
dependían de esa lectura —entre ellas la de la séptima familia, que apoya en ese 0,5 la congestión por precarga— están
midiendo algo que el árbol ya no entrega. **Qué hacer con eso es una decisión clínica y docente**, no una cifra que
reajustar: declarar una severidad de llegada para un caso de ACS significa elegir magnitudes (reserva de bomba, deuda
de oxígeno, exceso de lactato, razón de entrega), que es exactamente lo que el mandato reserva. Es la misma pregunta
que `C-D0` ya tenía abierta para la hemorragia digestiva, ahora también para ACS.

## 6 bis · Un defecto del contrato que la integración destapó, con su medición (y por qué **no** hay sucesor)

Al integrar la cabeza publicada (`7b7acd4d`) en esta rama, las dos pruebas de sellado fallaron con «el registro
guardado no es el que este código genera». **Medido campo por campo, en los dos registros:**

| Pieza del `generating_code` | Antes | Después |
|---|---|---|
| `clinical_core` (digesto del núcleo) | `b941a298…` | **igual** |
| `test_phase2_amendment_4_invariance.py::pins` | `e9dd3fba…` | **igual** |
| `test_mechanism_matrix_analysis.py` | `d611dd99…` | **igual** |
| `test_family_consolidation_analysis.py` | `93a82dc0…` | **igual** |
| `runtime_shadow_families.py` | `520edf82…` | **`9414146…` — se movió** |

Y **los doce campos de contenido quedaron idénticos**: las quince trayectorias, el digesto del conjunto, las diez
cifras superadas con su clase y su motivo, todo. Lo que movió el SHA fue que `runtime_shadow_families.py` ganó 227
líneas del **control de la fuente del laboratorio** (`0861bbe6`), sin tocar **ni una** del adaptador de ACS, de
`bank_arrival`, de `anchors_from_truth` ni de `arrival_truth`: medido, 0 líneas del diff tocan esos nombres.

**Es decir: una huella de archivo entero sobre un módulo que crece por razones ajenas hace que cada integración
inocua pida un registro nuevo.** Es el mismo defecto que hoy tiene rojas las tres pruebas de
`test_phase5_routing_priority.py` (`TD-481` ya lo vio una vez, y lo resolvió encadenando sucesores).

**Lo que hice, y por qué no es emitir un sucesor.** El defecto estaba en **mi prueba**, no en los registros: el
contrato ya trae la regla y yo no la había aplicado. `docs/PHASE3_HISTORICAL_RECORD_VERSIONING.md` §2, regla 3: «Una
regeneración se compara con el registro guardado **sólo bajo el mismo código generador** (`same_generating_code`);
bajo otro código, el registro guardado se verifica por lo que es». Mi prueba comparaba byte a byte sin condición, que
es exactamente la salida que la regla 3 sustituye. Ahora:

- **siempre** se exige que **el contenido** del registro sea lo que el árbol mide hoy, cifra por cifra;
- la igualdad **byte a byte** se exige sólo bajo el mismo código generador;
- bajo otro código se mide **qué** se movió, y las piezas que se derivan del *contenido* y no de los bytes de un
  archivo —el digesto del núcleo y el digesto de los pines— tienen que seguir iguales: una integración que mueve el
  núcleo **no** se cuela por esa rama.

Así, el disparador de un sucesor pasa a ser **que el contenido cambie**, que es lo que el contrato quiere decir, y no
que alguien añada una función a un módulo vecino. Los dos registros siguen **byte por byte** donde estaban, el pin del
índice no se tocó y `index_problems()` sigue `[]`.

**El control de que esto no dejó la prueba sin dientes** (`test_the_sealing_gate_bites_in_both_of_its_branches`,
sobre copias en memoria, sin tocar archivos): si el **contenido** se mueve, cae y el mensaje pide un **sucesor**; con
el mismo código generador y bytes distintos, cae; y si se mueve el **digesto del núcleo**, cae aunque el contenido
coincida. Lo único que no cae es el caso real de hoy: otra SHA de archivo, ninguna cifra movida.

**Recomendación de este expediente, ya aplicada (2026-12-30, `TD-805`):** que el contrato permita declarar la huella
de una pieza por **lo que esa pieza aporta** (una función, una tabla) y no por los bytes del archivo que la contiene.
Está implementada y medida en la **§6 quater**, y cerró también las tres rojas de enrutado sin encadenar sucesores.

## 6 ter · Colisión del número `TD-804`, declarada y no resuelta

Al integrar la cabeza publicada apareció que **`TD-804` está usado dos veces**: la línea de `TD-800` abrió con ese
número «la comparación del inventario de lectores contra el registro almacenado», y este ciclo abrió con el mismo
número la severidad de llegada de ACS. Las dos entradas están publicadas y **ninguna se reescribe**; los dos registros
sellados de esta sucesión citan `TD-804` en `open_finding` y están fijados por sus bytes, así que renumerar no los
alcanza. Cuál conserva el número era **decisión de quien integra**, y quedó **resuelta al revés de lo que
este expediente recomendaba**: `TD-804` se queda con la severidad de llegada de ACS y la comparación del inventario de
lectores pasó a `TD-822`. El motivo que dio quien integró es mejor que el de la recomendación: las citas de `TD-804`
de esta sucesión viven dentro del `open_finding` de dos registros **sellados y fijados por sus bytes**, así que
renumerarlas habría cambiado el **contenido** de los dos registros y disparado —por la regla 4— una cadena de
sucesores; las citas de la otra entrada viven sólo en prosa editable. Cambiaron dos citas de
`docs/PHASE11_CERT_TRIAGE.md` y el encabezado de la entrada, y **ni un byte de `docs/revision/`**.

## 6 quater · `TD-805`: la huella del código generador, declarada **por pieza** y no por archivo

El defecto de la §6 bis es del contrato y no de un registro, así que se cerró en el contrato. `generating_code`
nombraba sus partes con `file_sha256`: la huella dependía de **todos** los bytes del módulo que contiene al
generador, de modo que un módulo que crece por razones ajenas la movía y `same_generating_code()` dejaba de aceptar
la comparación aunque el contenido del registro no se hubiera movido. La salida era un sucesor por integración.

**El repositorio ya lo había dejado escrito dos veces.** El bloque `SUCCESSION` de `test_routing_priority.py` dice
desde el 2026-12-23 que lo que cambió fueron `GATES`, `gates()` y `render_gates()` de
`test_integration_cost_analysis.py` y que «ninguna de las tres entra en el camino» de esos registros. La tercera vez
fue el 2026-12-28: la Enmienda 6 del núcleo común volvió a tocar ese archivo.

**Medido, no supuesto.** Un trazador sobre la generación de los dos registros de enrutado da:

| Archivo que la huella ancha nombraba | Funciones **ejecutadas** al generar | ¿Puede mover el contenido? |
|---|---|---|
| `test_routing_priority.py` | **7** (`successors`, `_successor_of`, `first_execution_record`, `first_reach_record`, `reach_record`, `generating_code`, un `dictcomp`) | sí |
| `test_integration_cost_analysis.py` | **0** | **no** (comprobado inutilizándolo entero) |
| `physiology_view/__init__.py` | **0** | **no** (comprobado inutilizándolo entero) |

Y la parte que se movió desde el sellado es exactamente una: `test_integration_cost_analysis.py`. El **contenido** de
los dos registros es **idéntico** al almacenado, campo por campo.

**Lo implementado.** `historical_records.piece_sha256(path, name)` da la huella del texto de esa función, clase o
tabla, con sus decoradores, y `code_pieces()` arma las partes escritas `módulo.py::pieza`. La pieza se localiza
**parseando** el archivo, nunca importándolo: el módulo sigue sin importar nada del repositorio (entra `ast`, que no
es un reloj ni lee el entorno, y la prueba de pureza lo dice con su motivo). Un nombre que no resuelve a exactamente
una definición del nivel superior **falla cerrado**. `test_routing_priority.generating_code()` declara desde hoy sus
**catorce** piezas: las seis funciones del camino medido y las ocho tablas que leen.

**Las dos condiciones del encargo, comprobadas con inyección.**

* *(i) un cambio real de la pieza se sigue cazando* — `test_f2f`: se inyecta sobre una **copia** un cambio en cada una
  de las catorce piezas y la huella de esa pieza se mueve en las catorce, **sin** mover la de ninguna otra. En el
  módulo de prueba del contrato (`v1b`) se cazan además un cambio de cuerpo, uno de **decorador** y uno de **tabla**.
  En la misma prueba va el control del defecto: 100 funciones nuevas al final del módulo mueven la huella del
  **archivo** y no mueven la de **ninguna** pieza.
* *(ii) estrechar no esconde un cambio del adaptador de ACS ni de nada que mueva el contenido* — `test_f2e`: se
  **inutilizan enteros** los dos módulos excluidos (cualquier atributo suyo revienta) y los dos registros salen con el
  **mismo contenido**. No es «estas funciones no se llaman en esta corrida»: es que los módulos pueden no existir.
  Por qué basta: el contenido de estos dos sucesores se **copia** de la primera representación sellada y se vuelve a
  sellar, así que el camino que lo produce no pasa por la capa de coste ni por la vista. El adaptador de ACS no entra
  en la huella de estos registros ni entraba antes.

**Qué cierra cada cosa, dicho sin mezclarlo.** La huella por pieza es lo que impide que el defecto **vuelva** a pasar;
no puede arreglar lo ya sellado, porque los dos registros llevan dentro la huella **ancha** con que se sellaron y eso
no se reescribe. Lo que deja verificables a los dos registros almacenados es la **regla 3 del propio contrato**,
aplicada donde faltaba: el contenido se compara siempre —si se mueve, hace falta un sucesor— y los bytes sólo bajo el
mismo código generador. **No** se emitió un tercer sucesor y **no** se tocó un byte de `docs/revision/`.

**La tercera roja de enrutado no era este defecto.** `test_d1` compara el documento publicado con lo que su función
genera, y difería en **dos líneas**: «**21** sitios del censo en el nivel de los bytes fijados» contra los **22** que
el árbol mide. Es **censo**, no fisiología, y es **previa**: el mismo diff de dos líneas sale en la base `1771791d`.
El sitio número 22 es `family_engine.py::_pe_attributable`, que **no** mueve ningún literal al enrutar y **no**
comparte línea con ninguna lectura, así que las dos tablas del documento no cambian: sólo la cuenta. Se cerró
regenerando el documento con su propia función (`test_routing_priority.write_document()`), que es lo que el mensaje
de la propia prueba manda hacer, y el diff es de **2 líneas**, las dos de la cifra.

## 7 · Implementado · efectivamente probado · pendiente

**Implementado.** Los dos pines sucesores (`AFTER_TD597`/`AFTER_TD597_DIGEST`, `mm.MEASURED_SUCCESSOR_1`,
`fca.MEASURED_SUCCESSOR_1`), la reconstrucción del `BEFORE`, los dos registros sellados e indexados, los cinco
controles adversariales y este documento.

**Efectivamente probado.** `test_mechanism_matrix.py` + `test_phase2_amendment_4_invariance.py`: **65 aprobadas, 0
fallas** con la vista previa sobre la cabeza integrada `7b7acd4d`, y **24 aprobadas · 40 saltadas** sin ella (las dos que antes fallaban, aprobadas).
Robusto al orden: con el control que muta el adaptador corrido **primero**, 40 aprobadas. El `BEFORE` se reconstruye
byte a byte. `clinical_core/`: 0 líneas de diff. Censo de módulos raíz: **370**, sin cambio.

**Pendiente, y no lo decido yo.** `TD-804` (la severidad de llegada de ACS) y la contradicción documental de la §6.
