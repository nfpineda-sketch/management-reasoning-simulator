# La concesión de desarrollo del relleno capilar: construida, cableada y **no activada**

**Encargo que lo autoriza:** punto 3 del mandato docente del 2026-12-29 — «**preparar desde ahora** la concesión de
desarrollo del relleno capilar para los dos casos de hemorragia digestiva», «**no esperes a esa activación para
construir y verificar el cableado completo**», «**aislar la dependencia indirecta** entre relleno capilar y
consciencia antes de transferir autoridad», «**mantener una relación fisiológica explícita** entre perfusión y
consciencia, sin eliminarla simplemente para facilitar la integración», «garantizar que número, etiquetas, tendencias
y registros provengan de una fuente coherente» y «**renunciar a sucesiones innecesarias** de lectores sellados cuando
se demuestre que reciben correctamente el valor común».

**Qué NO hace esta etapa.** No activa la concesión, no transfiere ninguna autoridad, no toca
`COMMON_CORE_RUNTIME_AUTHORITY` (sigue en `False`), no elige ni calibra ningún parámetro, no cambia lo que ve el
residente, no edita `clinical_core/`, el lector (`family_parser.py`, `active_order_context.py`), `family_engine.py`,
`validation/`, los baselines, `clinical_cases.py`, ninguna concesión o instantánea anterior ni ningún registro
sellado, no llama a ninguna IA, no toca la red y no inicia el piloto.

**Lo que no se vuelve a medir**, porque ya está publicado en `docs/PHASE8_OBSERVABLE_TRANSFER.md`: que el relleno
iguala a la presión en el criterio de transferibilidad (15/15 de arribo exacto, salto 0,00), que el núcleo lo mueve
por el mecanismo de la enfermedad en `acs`, `gi_bleed` y `pulmonary_embolism`, el censo de sitios del dominio y la
brecha numérica entre los dos motores.

---

## 1. La concesión

`GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V1`, en `perfusion_view/grant.py`. Escrita como las dos concesiones vivas
que ya existen (`runtime_pressure_grant`, `runtime_ne_grant`): **sólo datos**, sin importar nada del repositorio —a
propósito, para que nada pueda alcanzar el registro a través de ella—, cuerpo congelado, huella fijada en el propio
archivo y un guardián de importación que se niega si el cuerpo cambió.

| | |
|---|---|
| identificador | `GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V1` |
| huella | `1a8d741bef4f19b22460baa7cf7ca3e1ed4c3b77702653df1410559665d8ea21` |
| **estado** | **`PREPARED_NOT_ACTIVE_PENDING_CERTIFICATION_ISOLATION_TRACEABILITY_AND_CLINICAL_APPROVAL`** |
| modo | `PERFUSION_ONLY` |
| familia | `gi_bleed` |
| casos | `gi_bleed_57m`, `gi_bleed_72f` — y ningún otro |
| observable | `crt` en la aplicación, `crt_s` en el núcleo (los dos nombres viajan, porque difieren) |
| etiquetas derivadas | `peripheral_perfusion`, `extremities` |
| excluidos expresamente | `consciousness`, `mental_status`, `collapse`, `terminal`, `sbp`, `dbp`, `map`, `pulse`, `oxygenation`, `lactate`, `hb` |
| instantánea de parámetros | **no existe**: `UNSET_NO_FACULTY_APPROVED_PERFUSION_SNAPSHOT` |
| linaje | `PHASE2_AMENDMENT_7`, hoy `CANDIDATE` |
| extiende, sin mutar | la concesión de presión V11 y la de norepinefrina V9 |

La presión está en la lista de excluidos **aunque la familia ya tenga su propia autoridad de presión**: esta concesión
no la amplía ni la hereda.

### 1.1 Se niega por tres vías independientes

`permits()` devuelve `False` siempre, y cada una de las tres vías basta por sí sola:

1. **el registro** — `grant_problems()` juzga veintitantas dimensiones ligadas;
2. **el estado** — `PREPARED_NOT_ACTIVE` no es `ACTIVE_FOR_DEVELOPMENT_EXPERIMENT`;
3. **las condiciones de activación** — ocho, ninguna satisfecha.

Dando por satisfechas las ocho condiciones, `permits()` **sigue negándose** por el estado
(`test_g3`). Y con el estado cambiado a activo en un cuerpo de prueba, la concesión deja de ser la registrada y se
niega por `PERFUSION_GRANT_STATUS_IS_NOT_THE_PREPARED_ONE` y por su huella.

### 1.2 Cada condición muerde sola, probada una a una

No en bloque: se rompe **exactamente una** dimensión, se comprueba que aparece **su** negativa y que la concesión
intacta **no** la da (`test_g4` a `test_g8`, 35 nombres de negativa). Las diecisiete dimensiones ligadas van
parametrizadas una por una: clase, modo, propósito, estado, referencia de decisión, identificador, versión, dominio,
puente de nombres, etiquetas, exclusiones (faltantes y solapadas), familia, casos, entorno, ventana y linaje.

Las cuatro que son **propias de este dominio** y que ninguna concesión anterior tuvo que escribir (`test_g5`):

| romper esto | se niega con |
|---|---|
| nombrar una instantánea de perfusión, o declararla aprobada | `PERFUSION_GRANT_NAMES_A_PERFUSION_SNAPSHOT_NO_FACULTY_DECISION_APPROVED` |
| declarar que levanta un congelamiento del lector | `PERFUSION_GRANT_NAMES_ANOTHER_READER_SUCCESSOR` |
| reclamar autoridad sobre la compuerta del estado mental, o escribir `mental_status` | `PERFUSION_GRANT_CLAIMS_AUTHORITY_OVER_THE_MENTAL_STATUS_GATE` |
| **borrar la relación fisiológica** en vez de aislar el disparo | `PERFUSION_GRANT_REMOVES_THE_PHYSIOLOGICAL_RELATION_INSTEAD_OF_ISOLATING_THE_TRIGGER` |

Y las ocho condiciones de activación, cada una sola: se dan por satisfechas las otras siete y **queda exactamente
una**, por su nombre (`test_g10`). El control positivo —con las ocho dadas— deja cero.

---

## 2. El aislamiento del acoplamiento con la consciencia

### 2.1 Qué pasaría si no se aislara, medido

`family_engine._perfusion_is_recovered` es una conjunción de tres condiciones que se **leen** del propio motor
(`MENTAL_RECOVERY`: SpO₂ ≥ 92, PAS ≥ 100, relleno < 3,5 s). Un minuto que las cumple suma al contador
`perfusion_recovered_min`, uno que no las cumple resta, y a los 30 minutos el motor fija `mental_recovered`, que sube
el estado mental **un peldaño**.

Medido sobre ocho encuentros reales —dos casos × cuatro brazos (sin tratar, dos unidades de glóbulos, cuatro
unidades, norepinefrina sola), 60 minutos cada uno, sombra encendida— sustituyendo el relleno heredado por el del
núcleo y rehaciendo la aritmética del contador:

| brazo | minutos en que la compuerta cambia de veredicto | el motor fija la recuperación en | con el relleno común |
|---|---:|---:|---|
| 57 m · sin tratar | 0 | nunca | nunca |
| **57 m · dos unidades de glóbulos** | **27 / 60** (minutos 84–110) | **minuto 94** | **nunca** |
| 57 m · cuatro unidades | 0 | minuto 154 | minuto 154 |
| 57 m · norepinefrina sola | 0 | nunca | nunca |
| 72 f · sin tratar | 0 | nunca | nunca |
| 72 f · dos unidades | 0 | minuto 94 | minuto 94 |
| 72 f · cuatro unidades | 0 | minuto 154 | minuto 154 |
| 72 f · norepinefrina sola | 0 | nunca | nunca |

**El acoplamiento es real y es estrecho:** **1 de los 8 brazos** y **27 de sus 60 minutos**. En ese brazo la mayor
diferencia del contador llega a **46 minutos**, y la recuperación que el motor heredado da por cumplida **nunca
ocurriría**. La causa está medida: el relleno del núcleo cruza el corte de 3,5 s mientras el heredado se queda en 3,1
(minuto 84: 3,5046 contra 3,1).

El contrafáctico es de **una sola pasada**, y eso se puede afirmar porque está comprobado aparte: por AST, las únicas
funciones que tocan el indicador y su contador son `_minute` y `_mental_after_recovery`, y la única consecuencia del
indicador es la palabra del estado mental; el relleno se deriva del arribo y de la circulación, de modo que
sustituirlo en un minuto no cambia el de los siguientes (`test_i2`).

### 2.2 La otra mitad del hallazgo: en estos dos casos la palabra no se movería, y eso no es una garantía

`_mental_after_recovery` devuelve el estado sin tocar cuando el caso llegó «Alert». **Los dos casos de hemorragia
digestiva llegan «Alert»** (57 m y 72 f), de modo que en ellos la compuerta mueve el **contador y el indicador** pero
no la palabra que el residente ve.

Eso **no** se presenta como una garantía: es una propiedad del **caso**, no del mecanismo. Un caso de la misma familia
que llegara por debajo de «Alert» —o una edición del banco— haría visible lo que hoy no se ve, y la concesión no puede
descansar en un atributo autorizado del caso.

### 2.3 Cómo se aísla: restaurando, no cortando

El aislamiento es `GATE_NEUTRALITY_RESTORATION`. La escritura del relleno deja el estado de la compuerta
**exactamente** en el que la trayectoria heredada le habría dejado, y el único valor que la restauración puede poner
es ése. **No elige: restaura.** Ésa es la propiedad estructural por la que escribir el relleno no concede autoridad
sobre la consciencia, y se comprueba sobre los estados, no sobre una promesa:
`wiring.restoration_can_only_restore(before, after)` exige que los dos campos de la compuerta sean idénticos, y
cualquier otro valor —en cualquiera de los dos campos, por separado— se niega con
`the_write_moved_the_mental_status_gate_of_another_domain` y el nombre del campo que se movió (`test_i3`).

No se comprueba sobre un ejemplo: se comprueba sobre **los 27 minutos** en que la compuerta cambiaría de veredicto, y
en cada uno se verifica además que **sin aislar sí cambiaría** (`test_i4`). La medición y la defensa hablan del mismo
minuto.

**La distinción que el mandato pide, dicha:** el acoplamiento **existe en la fisiología** y se conserva; lo que se
impide es que **se dispare desde un campo escrito por otro dominio**. No es lo mismo que dos variables desciendan de
la misma causa que que una variable de pantalla sea la entrada de una compuerta de otra.

### 2.4 Y la relación fisiológica sigue existiendo, explícita

En el núcleo común la relación está donde la fisiología la pone, **aguas arriba**:

- el relleno sale del déficit de gasto: `crt_s = anchors.crt_s + crt_per_output_deficit_s × (1 − output_rel)`;
- la consciencia sale de la presión, de la saturación o —con la Enmienda 2— del canal sistémico `F`;
- **ninguno de los dos lee al otro**, y los dos descienden del mismo `output_rel`.

Medido por AST sobre `clinical_core/`, no por coincidencia textual: de **11** funciones que calculan consciencia,
encefalopatía o estado neurológico, **0** leen el relleno. El control positivo va con ella: la misma sonda encuentra
**24** funciones que **sí** lo leen, así que su cero no es un cero de sonda rota (`test_i5`).

Y la relación no está sólo escrita: **está viva** en estos pacientes. En los **8 de 8** brazos el gasto relativo se
mueve y con él el relleno y la presión; y en **2 de los 8** —`57 m` sin tratar y con norepinefrina sola— se mueve el
**propio nivel de consciencia del núcleo**, de 0 a 1, acompañando a una presión que baja hasta 72,6 mmHg
(`test_i6`).

---

## 3. La fuente coherente: número, etiquetas, tendencias y registros

### 3.1 La derivación heredada estaba copiada a medias, y eso es lo que decide

La etapa anterior copió **la escalera** de la etiqueta de perfusión (2,6 · 3,5 · 5,5 · 7 s) y la de extremidades
(3 · 5,5 s). El motor heredado tiene además **una banda de histéresis** que la escalera no tiene: mientras el relleno
no se separe **0,75 s** del que el caso declaró en el arribo, la palabra de perfusión es la que el **caso** escribió y
la de extremidades no se recalcula (`family_engine._surface`, `if abs(crt - baseline_crt) < .75`).

Medido sobre los 480 minutos de los ocho brazos:

| reproducción | minutos que dan las dos etiquetas que el motor escribió |
|---|---:|
| la escalera sola, lo que la etapa anterior copió | **420 / 480** (60 fallan) |
| la escalera **más** la banda | **480 / 480** |

**La banda hace falta**, y sin ella el número del núcleo acabaría al lado de una palabra del heredado precisamente
cerca del arribo, que es donde más minutos hay.

### 3.2 `TD-648`, descompuesta: el redondeo explica una minoría

`TD-648` dice que la palabra escrita y su propio número no concuerdan en **23 de los 60 minutos** del paciente de 57
años sin tratar, y atribuye la causa al redondeo. El número se reproduce exacto. **La causa se descompone y resulta
ser, en su mayor parte, otra:**

| brazo | minutos de desacuerdo | por la banda de histéresis | por el redondeo | por las dos |
|---|---:|---:|---:|---:|
| 57 m · sin tratar | 23 | **19** | 4 | 0 |
| 57 m · dos unidades | 4 | 0 | 4 | 0 |
| 57 m · norepinefrina sola | 24 | **20** | 4 | 0 |
| 72 f · dos unidades | 1 | 0 | 1 | 0 |
| los otros cuatro brazos | 0 | 0 | 0 | 0 |
| **total** | **52** | **39** | **13** | **0** |

Importa porque **una re-derivación que sólo arreglara el redondeo seguiría sin reproducir la palabra**: en el brazo que
`TD-648` midió, 19 de sus 23 minutos vienen de la banda. Queda abierto como `TD-650`; `TD-648` no se reescribe.

### 3.3 Lo que el cableado garantiza

Con la concesión activa **en simulación** —sin activarla—, sobre los 480 minutos:

- **un solo valor** alimenta el número, las dos etiquetas y las dos derivaciones ocultas que `_surface` saca del mismo
  relleno (`hidden["tissue_perfusion"]` y `hidden["oxygen_delivery"]`, con sus fórmulas copiadas verbatim y su
  procedencia declarada);
- las etiquetas se derivan del **número mostrado** —el redondeado a un decimal—, de modo que la re-derivación **no
  hereda** el defecto de `TD-648`: la palabra y el número que se ven siempre concuerdan;
- **0 minutos incoherentes** de 480;
- y la mezcla está **impedida**, no prometida: en los **106** minutos en que las dos palabras difieren de verdad, el
  par «número del núcleo + palabra del heredado» se rechaza **por su nombre**. En los otros 374 las palabras coinciden
  y no hay mezcla que rechazar; eso se dice, no se cuenta como mérito.

La tendencia y el registro **no tienen número propio**: de los 42 sitios de lectura del dominio que el censo ve hoy,
el de tendencia es `app.py::learner_vitals_snapshot` y los de registro son
`::_trace_observable_delta`, `::_trace_state_text`, `::_trace_state_words`, `::management_state_snapshot` y el propio
`::learner_vitals_snapshot`, que aparece en las dos listas. Los cinco leen `observable["crt"]`, el mismo campo del
mismo minuto, y la clasificación es **por el nombre del sitio**: es una clasificación de lectura, no un grafo de
llamadas. Lo que esa lista **no** puede decir es si existe un almacén aparte que nadie lee por ese nombre, y
así queda dicho.

### 3.4 La compuerta de escritura: diez motivos, cada uno solo

Los seis que la etapa anterior ya publica (que no se modifica: se **compone**) y los cuatro de esta capa:

| motivo | de qué etapa | qué impide |
|---|---|---|
| `no_grant_names_the_perfusion_domain` | 8 | ninguna concesión versionada nombra el dominio |
| `sealed_legacy_readers_still_read_their_own_crt` | 8 | los lectores sellados seguirían leyendo su propio número |
| `the_write_moved_a_field_outside_the_domain` | 8 | una escritura que toca algo fuera de `crt` y sus dos etiquetas |
| `derived_labels_not_rederived_from_the_written_value` | 8 | un número nuevo con las etiquetas del anterior |
| `the_written_value_is_outside_the_legacy_display_clamp` | 8 | un valor fuera de [2, 8] |
| `the_written_value_is_not_a_number` | 8 | lo que no es un número no se escribe |
| **`no_registered_grant_is_active_for_the_perfusion_domain`** | **9** | la concesión de la Fase 9 está preparada y no activa |
| **`derived_labels_not_rederived_from_the_displayed_value`** | **9** | una palabra derivada del número **sin redondear** |
| **`the_write_moved_the_mental_status_gate_of_another_domain`** | **9** | la escritura movió la compuerta de la consciencia |
| **`hidden_perfusion_derivations_not_rederived_from_the_written_value`** | **9** | las dos derivaciones ocultas quedaron hablando del número anterior |

Tres son **permanentes hoy**, así que `may_write()` es siempre `False`. Cada uno de los tres muerde solo, quitados los
otros dos (`test_w3`), y cada uno de los otros siete muerde solo con los tres permanentes quitados —el control
positivo, donde una escritura bien formada y aislada **pasaría** (`test_w1`, `test_w2`, `test_w4`)—.

Los dos motivos de etiquetas **se solapan a propósito** y eso se dice en vez de esconderse (`test_w2b`): una etiqueta
rancia la ven los dos; una etiqueta derivada de 5,49 s mientras la pantalla muestra 5,5 s **sólo la ve el de esta
capa**, porque el de la anterior compara contra la escalera del valor crudo. Es exactamente el caso de `TD-648`.

---

## 4. La renuncia a las sucesiones: demostrada, no declarada

El mandato la aprueba «cuando se demuestre que reciben correctamente el valor común». Se demuestra escribiendo el
valor común en el campo vivo de un encuentro real —como lo haría una autoridad en un minuto comprometido— y llamando a
cada lector sellado **tal como está**. Ninguno se tocó.

| lector sellado | ¿recibe el valor escrito? | qué se midió |
|---|---|---|
| `family_engine.py::clinical_update` | **sí** | la frase dice «capillary refill 6.4 s» |
| `family_engine.py::current_findings` | **sí** | «Capillary refill 6.4 s; extremities cold.» |
| `family_engine.py::examination_finding` | **sí** | la misma frase por la vía del examen |
| `family_engine.py::_perfusion_is_recovered` | **sí** | con los otros dos campos en su umbral, el veredicto es `True` con 3,4 s y `False` con 3,6 s: el campo escrito decide la compuerta |
| `family_engine.py::_surface` | **no** | el minuto siguiente devuelve 5,1 s y **borra** el 6,4 escrito |
| `cognitive_generator.py::generate_cognitive_encounter` | **no** | lee el relleno del estado que ella misma construye **al generar** el encuentro |

**La renuncia procede para tres** —`clinical_update`, `current_findings`, `examination_finding`—: reciben el valor
común por la ruta de escritura y enrutarlos sería una sucesión del lector sin necesidad.

**No procede para tres, y cada uno por su razón distinta:**

1. **`_perfusion_is_recovered` lo recibe, y por eso recibirlo no basta.** Es un lector de **otro dominio**: recibir
   bien el valor es exactamente el problema, no la solución. Lo que necesita no es una sucesión: es el aislamiento del
   §2.
2. **`_surface` no lo recibe: lo sobreescribe.** No lee el campo vivo, lo vuelve a calcular del arribo y de la
   circulación, así que el minuto siguiente borra lo escrito. Es la misma razón por la que la autoridad de presión
   tiene una **re-aserción** por minuto comprometido, y es una condición de activación de certificación técnica, no
   una decisión.
3. **`generate_cognitive_encounter` no lee el campo vivo de ningún encuentro en curso.** Corre al **generar** el caso,
   antes de que exista ningún minuto comprometido. Para él la renuncia no es que reciba bien el valor: es que no lo
   lee, y decir «recibe bien» habría sido falso.

De los **cinco** sitios que `TD-649` cuenta como ejecutados, uno —`examination_finding`— aparece aquí además porque la
misma frase se alcanza por la vía del examen; el censo y esta medición cuentan cosas distintas y eso queda dicho.

---

## 5. Lo exacto que falta para activar

Ocho condiciones, ninguna satisfecha, cada una con de quién es. **Ninguna se cierra inventando una magnitud.**

### Certificación técnica — no son decisiones

| | qué falta | hoy |
|---|---|---|
| `CERTIFIED_ACTIVE_CORE_LINEAGE` | el linaje que la concesión nombra tiene que estar certificado | `PHASE2_AMENDMENT_7` está en `CANDIDATE`; la compuerta se niega por `phase2_digest` |
| `AUTHORITY_GATE_ADMITS_THE_PERFUSION_DOMAIN` | la compuerta de autoridad tiene que admitir un dominio que no sea la presión | `runtime_authority.AUTHORITY_DOMAIN == ('sbp', 'dbp', 'map')`: un dominio de perfusión la hace fallar por `authority_domain`, **haga lo que haga este registro** |
| `THE_LEGACY_REASSERTION_OF_THE_FIELD` | una re-aserción por minuto comprometido | medido: el minuto siguiente borra el valor escrito |
| `THE_GATE_NEUTRALITY_RESTORATION_IS_WIRED` | el aislamiento tiene que correr dentro de la transacción del turno | está construido y medido, y **no está cableado** a ninguna autoridad |

### Aprobación clínica o docente — nada de lo construido las sustituye

| | qué falta | hoy |
|---|---|---|
| `FACULTY_APPROVED_PERFUSION_SNAPSHOT` | una instantánea de parámetros del relleno aprobada para desarrollo | **no existe**: la respuesta a los glóbulos difiere entre el perfil comprometido y la instantánea de presión ratificada. Es **D5** de la etapa 3B |
| `FACULTY_REVIEWED_TRAJECTORIES_WITH_THIS_OBSERVABLE` | una revisión docente con el relleno al mando | **cero** trayectorias revisadas con este observable como fuente |
| `FACULTY_DECISION_ON_THE_MENTAL_STATUS_GATE` | qué debe pasar con la compuerta de recuperación | la restauración está construida y medida; **que la neutralidad sea lo clínicamente correcto no está decidido** |
| `FACULTY_DECISION_ON_THE_RENUNCIATION_TO_THE_SUCCESSIONS` | la renuncia a enrutar los tres lectores que sí reciben bien el valor | medido cuáles la admiten y cuáles no; la renuncia es decisión docente y arquitectónica |

**La segunda técnica es la que conviene leer dos veces:** la compuerta de autoridad exige hoy el dominio de presión
exacto. De modo que esta concesión **no se puede activar por configuración**, por completo y bien formada que esté, y
eso es una propiedad estructural y no una promesa.

---

## 6. Lo implementado, lo efectivamente probado y lo pendiente

| | |
|---|---|
| **Implementado** | la concesión versionada, inmutable y con huella (`perfusion_view/grant.py`); el cableado completo —fuente coherente, aislamiento por restauración, compuerta de diez motivos— (`perfusion_view/wiring.py`); el arnés de medición de sólo lectura (`test_perfusion_grant_analysis.py`) |
| **Efectivamente probado** | 58 pruebas: que la concesión se niega por tres vías independientes; que **cada una** de sus dimensiones y **cada una** de sus ocho condiciones muerden solas; que la restauración sólo puede restaurar, sobre los 27 minutos en que el acoplamiento movería la compuerta; que la reproducción de la derivación heredada es fiel en 480/480 y la escalera sola no; la descomposición de `TD-648`; que los diez motivos de la compuerta muerden solos, con su control positivo; qué recibe cada uno de los seis lectores sellados; que el núcleo no mezcla relleno con consciencia (11 funciones, 0 lecturas; control positivo 24) y que el origen compartido está vivo (8/8 brazos) |
| **Pendiente** | las ocho condiciones de activación del §5 |
| **No hecho a propósito** | ninguna activación, ninguna transferencia, ningún parámetro, ninguna pantalla cambiada, ninguna sucesión del lector, ninguna edición de `clinical_core/` ni de ningún módulo sellado |

**La frase honesta:** la concesión está entera y el cableado está construido y medido; lo único que esta etapa **no**
puede cerrar, y no cierra, son las cuatro certificaciones técnicas y las cuatro aprobaciones docentes del §5.
