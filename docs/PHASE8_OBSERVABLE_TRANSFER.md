# La transferencia efectiva del siguiente observable: el relleno capilar

**Encargo que lo autoriza:** punto 7 del mandato del 2026-12-29 — «Esta es la prioridad funcional del proyecto. La
cobertura de ejecución del núcleo **no equivale** a su utilización efectiva», con los ocho pasos obligatorios por
observable y el límite «**no fuerces resultados para aumentar los porcentajes de integración**».

**Qué NO hace esta etapa.** No transfiere ninguna autoridad, no abre ninguna concesión, no toca ninguna bandera
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no elige ni calibra ningún parámetro, no cambia lo que ve el
residente, no edita `clinical_core/`, el lector, `validation/`, los baselines, las concesiones, las instantáneas ni
ningún registro sellado, no llama a ninguna IA, no toca la red y no inicia el piloto.

---

## 1. El observable elegido, y con qué medición

El itinerario anterior (`docs/PHASE7_AUTHORITY_TRANSFER_ITINERARY.md`) eligió `pulse_rate_bpm` **por cuántas
familias lo producen**. Ese criterio choca con un hallazgo ya cerrado: la frecuencia cardíaca de llegada no es
reproducible desde la intrínseca y **no es promovible por declaración** (`TD-594`, `TD-603`). Así que el criterio
se vuelve a derivar, y se valida con un control: **tiene que elegir también al único dominio que de verdad se
transfirió**, la presión de GI. El criterio tiene dos mitades, las dos verificables:

1. **el valor de llegada sale exacto**, porque un cambio de motor que mueve un número en el minuto cero lo mueve
   delante del residente;
2. **el núcleo lo mueve por el mecanismo de la propia enfermedad**, medido corriendo cada familia con y sin los
   escritores de su adaptador, para que «se mueve» no se confunda con «decae hacia su basal».

| observable | arribo exacto | peor salto | familias donde el movimiento ES la enfermedad | la app lo llama |
|---|---:|---:|---|---|
| `sbp` · `dbp` *(control: ya transferido)* | **15 / 15** | 0,00 | acs · gi_bleed · pulmonary_embolism | igual |
| **`crt_s`** | **15 / 15** | **0,00** | **acs · gi_bleed · pulmonary_embolism** | **`crt`** |
| `lactate` | 15 / 15 | 0,00 | gi_bleed · pulmonary_embolism | *(no es un observable visible)* |
| `spo2` | 15 / 15 | 0,00 | pulmonary_edema · pulmonary_embolism | igual |
| `pulse_rate_bpm` | 3 / 15 | **−52,00** | acs · gi_bleed · pulmonary_edema · pulmonary_embolism | `hr` |
| `consciousness_level` | 14 / 15 | +1,00 | gi_bleed · pulmonary_edema · pulmonary_embolism | `mental_status` |
| `respiratory_rate` | 5 / 15 | −19,71 | gi_bleed · opioid · pulmonary_embolism | igual |

**El control funciona:** el criterio elige a `sbp`/`dbp` con 15 de 15, que es lo que se transfirió. Y el orden
derivado es `crt_s`, `lactate`, `spo2`, `pulse_rate_bpm`, `consciousness_level`, `respiratory_rate`.

**La sospecha del encargo se confirma, y con un matiz.** El relleno capilar es el mejor candidato, pero no por ser
«donde el núcleo acierta» (eso es un juicio clínico ya publicado, no una medición de transferibilidad): es el
mejor porque **es el único no transferido que iguala a la presión en las dos mitades del criterio**. `lactate`
empata en la primera mitad pero no es un observable que la pantalla muestre como número del estado, y se mueve por
la enfermedad en dos familias, no tres. `spo2`, lo mismo con dos familias.

---

## 2. Los ocho pasos

### Paso 1 · Su fuente actual
El motor de familias heredado. `family_engine._surface` escribe `observable["crt"]` como
`clamp(crt_llegada + (circulación − 1) × 4, 2, 8)` y **de ese mismo número deriva dos etiquetas** que la pantalla
muestra a su lado, `peripheral_perfusion` y `extremities`. Es la única autoridad en tiempo de ejecución.

### Paso 2 · Qué calcula el núcleo
`clinical_core.derived.Derived.crt_s`: el relleno de llegada más el déficit de gasto relativo. **No lee ningún
umbral de presión**, que es lo que el invariante `perfusion_follows_output_not_pressure` protege.

### Paso 3 · Sus condiciones iniciales
**Salto de llegada 0,00 s en los 15 casos del banco con adaptador registrado.** El caso declara `crt_s` como ancla
y el núcleo lo reproduce exacto. Es la condición que descalifica al pulso en 12 de 15 casos.

### Paso 4 · Su respuesta a las intervenciones — *dirección sí, magnitud no decidida*
Medido al minuto 60 en los dos pacientes de GI, **en las dos configuraciones que existen**:

| intervención | perfil comprometido | instantánea ratificada *(la que ejecuta la autoridad viva)* |
|---|---:|---:|
| 2 unidades de glóbulos | **−2,225 s** | **−0,82 s** |
| 1 unidad de glóbulos | −1,359 s | −0,50 s |
| 1 litro de cristaloide | −0,338 s | −0,21 s |
| oxígeno al 40 % | 0,000 s | 0,000 s |

El **orden** es el clínicamente esperable en las dos, y los **dos pacientes concuerdan exactamente** (diferencia
0,000 s), que es la firma de un mecanismo común y no de un ajuste por caso. Lo que **no** está decidido es la
magnitud: bajo la instantánea que la autoridad viva ejecuta, el núcleo responde a los glóbulos bastante menos que
el motor heredado. **Es exactamente la decisión D5 de la etapa 3B** —el coeficiente por déficit de gasto y si el
gasto relativo debe responder a los glóbulos— y **no se toma aquí**. En las otras cinco familias el adaptador no
mapea glóbulos ni volumen, así que esta comprobación **no se puede hacer** y no se declara cumplida.

### Paso 5 · Su consistencia con los demás observables
**0 violaciones** del invariante `perfusion_follows_output_not_pressure` sobre los 15 casos. El invariante no se
reescribió: se corre el que `development_trajectory.py` ya publica.

### Paso 6 · Que la aplicación lea efectivamente su resultado — **NO se cumple**

Lo que **sí** está hecho y medido:

- la vista existe (`perfusion_view/`), y **la importa `app.py`**, no sólo las pruebas;
- dos lectores piden el valor por ella, elegidos por el censo y no a gusto: `app.py::_perfusion_response_direction`
  (el más barato, `N1_PANTALLA` con 0 dependientes, el mismo primer pick que la presión) y `app.py::_vitals_cells`
  (la celda «CRT · EXTREMITIES» que el residente mira). **El censo de ahora ya no los ve**, porque un lector
  enrutado deja de leer el dominio directamente: esa disjunción es, ella misma, la prueba de que el enrutado
  ocurrió, y una prueba lee la fuente para comprobar que cada uno pide el valor **por su propio nombre**. Los dos
  sitios que el censo daba como elegibles antes de enrutar nada eran `app.py::_perfusion_response_direction` y
  `faculty_trajectory_rereview.py::build_set`, medidos sobre el árbol previo al enrutado (commit `926fb2ce`);
- con la vista encendida el valor llega al lector **con su motor dentro**, y el texto visible es **idéntico**,
  carácter por carácter, con la vista apagada y encendida.

El censo del dominio, con la máquina publicada de `docs/PHASE3_INTEGRATION_COST.md` y el dominio cambiado (el censo
de la presión se vuelve a correr sin cambiarlo, como control de fidelidad):

| dominio | sitios | módulos | lecturas | N4 sellado | N3 persistencia | N2 bytes fijados | N1 pantalla | N0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `crt` | **44** | 24 | 103 | 8 | 2 | 10 | 12 | 12 |
| `sbp`·`dbp`·`map` *(control)* | 115 | 56 | 412 | 16 | 4 | 12 | 65 | 18 |

El relleno es **casi cuatro veces más barato** de enrutar que la presión. Pero:

**El hallazgo que decide el paso 6.** Medido con un perfilador sobre un encuentro real de hemorragia digestiva
—sesenta minutos, una transfusión, la sombra encendida—, los sitios de lectura del relleno que la **ruta del
motor** ejecuta son **cinco, y los cinco están en módulos sellados** por el congelamiento de calibración de la
Fase 2:

| sitio | veces | qué decide |
|---|---:|---|
| `family_engine.py::_surface` | 60 | escribe el `crt` y deriva de él las dos etiquetas |
| `family_engine.py::_perfusion_is_recovered` | 60 | **la compuerta de recuperación del estado mental** |
| `family_engine.py::clinical_update` | 1 | la frase de actualización clínica |
| `family_engine.py::current_findings` | 1 | el hallazgo de perfusión periférica del examen |
| `cognitive_generator.py::generate_cognitive_encounter` | 2 | la perfusión tisular del encuentro cognitivo |

Enrutarlos **no es caro: es imposible en esta etapa**. `family_engine.py` es una de las fuentes de
`clinical_core.calibration.INPUT_PATH_SOURCES`, de modo que editarlo mueve los digestos del cierre de la Fase 2 y
exige una sucesión declarada, como la que el lector de órdenes ya tuvo dos veces. **La presión no tuvo este
problema**: sus lectores consecuentes del motor eran tres y la vista los dejó declarados como bloqueadores sin
necesitar enrutarlos, porque la autoridad escribe el campo vivo y el motor vuelve a leer el mismo número. Con el
relleno no basta: el motor heredado **deriva** de él dos etiquetas y **decide** con él la recuperación del estado
mental.

**Lo que falta exactamente, y de quién es cada cosa:**

| qué falta | medido | de quién es |
|---|---|---|
| certificación técnica del linaje activo | `PHASE2_AMENDMENT_7` está en `CANDIDATE`; `phase2_digest` se niega con el motivo `active_core_certified` | no es una decisión: es una certificación sobre un candidato inmutable |
| una concesión versionada que nombre familia, caso y **este** observable | la concesión viva cubre `sbp`, `dbp`, `map` y ninguna nombra el relleno | **decisión docente** |
| una instantánea de parámetros aprobada para este observable | la respuesta a los glóbulos difiere entre el perfil comprometido y la ratificada: es D5 | **decisión docente** |
| una revisión docente de trayectorias con el relleno al mando | cero trayectorias revisadas con este observable como fuente | **decisión docente** |
| una **sucesión declarada** del cierre de la Fase 2, o la renuncia a enrutar los lectores ejecutados | los 5 sitios que un encuentro ejecuta están todos sellados | **decisión docente y arquitectónica** |

> **La frase honesta:** el relleno capilar **no puede llegar hoy a la pantalla como valor del núcleo**. Lo que esta
> etapa deja hecho es la plomería y la medición; la distancia que queda son esas cinco cosas y ninguna más.

### Paso 7 · Evitar la doble autoridad — *medido primero, impedido después*

**Qué pasaría si los dos motores escribieran el relleno.** Tres consecuencias, medidas minuto a minuto sobre dos
pacientes y tres brazos de manejo en encuentros reales con la sombra encendida:

| brazo | peor brecha | minuto | la palabra cambia | por debajo del recorte |
|---|---:|---:|---:|---:|
| 57 m · sin tratar | −0,0604 s | 46 | **5 / 60** | 0 |
| 57 m · dos unidades de glóbulos | **+0,4943 s** | 69 | **27 / 60** | 0 |
| 57 m · cuatro unidades | +0,4943 s | 69 | 6 / 60 | 0 |
| 57 m · norepinefrina sola | −0,0604 s | 46 | 5 / 60 | 0 |
| 72 f · sin tratar | −0,0604 s | 46 | 0 / 60 | 0 |
| 72 f · dos unidades de glóbulos | +0,4525 s | 77 | **23 / 60** | 0 |
| 72 f · cuatro unidades | **−0,5579 s** | 140 | 0 / 60 | **41 / 60** |
| 72 f · norepinefrina sola | −0,0604 s | 46 | 0 / 60 | 0 |

1. **los números se contradicen.** Sin tratar la brecha es ≤ 0,06 s; con dos unidades de glóbulos llega a 0,49 s;
   con cuatro, a 0,56 s. Y es **dependiente de la configuración**: bajo la instantánea ratificada la
   brecha es mayor, porque el núcleo responde menos a los glóbulos;
2. **una diferencia de centésimas cambia una palabra de la pantalla.** Las escaleras de perfusión y de extremidades
   tienen cortes duros (2,6 · 3,5 · 5,5 · 7 s), así que con el paciente de 57 años **sin tratar** —brecha ≤ 0,06 s—
   la palabra de perfusión **cambia en 5 de los 60 minutos**, y con dos unidades en **27 de 60**. «La diferencia es
   pequeña» **no** es «no cambia nada». La medición es *like for like*: la misma escalera aplicada a los dos
   números, por la razón de la consecuencia 2 bis;
3. **los dos motores ni siquiera comparten el rango.** El heredado recorta el relleno a [2, 8] y el núcleo no: en
   el brazo de cuatro unidades de la paciente de 72 años el relleno del núcleo cae por debajo del recorte en
   **41 de los 60 minutos**, hasta 1,44 s — un número que el heredado nunca podría mostrar.

#### Paso 7 · consecuencia 2 bis — un defecto del motor heredado hallado de paso

`family_engine._surface` deriva la palabra de perfusión del relleno **sin redondear** y muestra el número
**redondeado a un decimal**. Con 5,49 s la pantalla dice «5.5 s» y «impaired», cuando 5,5 s en su propia escalera es
«severely impaired». Medido: en el paciente de 57 años sin tratar, la palabra escrita y su propio número **no
coinciden en 23 de los 60 minutos**. Es un defecto **del motor heredado, no del núcleo**, está en un módulo sellado
por el cierre de la Fase 2 y aquí se **declara y no se repara**. Importa por una razón metodológica: obliga a medir
la divergencia de palabra *like for like* y no contra la palabra que el heredado escribió, que ya no es la de su
propio número; comparar contra la escrita habría dado 18 de 60 en vez de 5 de 60, y el exceso no habría sido del
núcleo.

**Cómo se impide, por estructura y no por promesa.** `perfusion_view.write_problems()` enumera seis motivos por los
que el valor del núcleo no puede escribirse en el campo vivo, y **cada uno basta por sí solo**:

| motivo | qué impide |
|---|---|
| `no_grant_names_the_perfusion_domain` | ninguna concesión versionada nombra este dominio |
| `sealed_legacy_readers_still_read_their_own_crt` | los 8 lectores sellados del motor heredado seguirían leyendo su propio número |
| `the_write_moved_a_field_outside_the_domain` | una escritura que toca cualquier cosa fuera de `crt` y sus dos etiquetas |
| `derived_labels_not_rederived_from_the_written_value` | un número nuevo con las etiquetas del número anterior |
| `the_written_value_is_outside_the_legacy_display_clamp` | un valor fuera de [2, 8], que la pantalla nunca mostró |
| `the_written_value_is_not_a_number` | lo que no es un número no se escribe |

Los dos primeros son permanentes hoy, así que `may_write()` es **siempre `False`**. Que los otros cuatro muerden se
demuestra con un control positivo: quitando los dos permanentes, una escritura bien formada pasa y cada una de las
cuatro malformadas sigue siendo rechazada por su propio motivo.

**Dos de esos seis motivos son propios de este dominio y la presión no los tuvo**: las etiquetas derivadas y el
recorte de rango.

### Paso 8 · El retiro de la implementación heredada, con su condición medida de antemano

La unidad de retiro es **el observable, no la familia** (el itinerario anterior ya lo fijó). La condición se
escribe **antes** de transferir nada, a propósito: una condición redactada después de ver el resultado no es una
condición.

**Hay que demostrar dos igualdades, y son dos, no una:**

1. **el número**, redondeado a un decimal como la pantalla lo muestra, es el mismo en **todos los minutos** del
   encuentro y en **cada brazo de manejo declarado**;
2. **las dos etiquetas derivadas** coinciden **palabra por palabra**. Es una igualdad aparte porque está medido que
   una diferencia de 0,06 s junto a un corte cambia la palabra sin cambiar casi el número.

**Sobre qué pacientes:** los **15** casos de los 6 adaptadores registrados. Los **3 de las familias donde el núcleo
mueve el relleno por el mecanismo de su enfermedad** (`acs`, `gi_bleed`, `pulmonary_embolism`) y también los de las
**3 familias donde no lo mueve**: si ahí cambiara algo, el cambio no vendría de la enfermedad.

**Y sólo entonces:** ninguna pantalla conserva la ruta heredada, y los lectores sellados del motor heredado leen el
mismo número que la pantalla.

**Qué NO cuenta como cumplida la condición:** que la diferencia sea pequeña, que las pruebas pasen, o que un lector
no se ejecute. **La igualdad se demuestra sobre pacientes, no sobre promedios.**

---

## 3. Cómo llega de verdad un valor del núcleo a la pantalla

Importa decirlo porque es fácil confundirse: **la vista no devuelve el valor del núcleo, y la de la presión
tampoco**. `pressure_for` y `refill_for` devuelven siempre el valor del motor heredado. El valor del núcleo llega
al residente porque **la autoridad viva lo escribe en el campo vivo del observable** en un minuto que comprometió,
y el lector lo recibe de ahí. El papel de la vista es otro y es el que hace falta: que cada lector pida el valor
**para sí**, que el valor **diga de qué motor viene**, y que la escritura tenga una **compuerta** que se niegue
mientras la doble autoridad siga siendo posible. Por eso el paso 7 vive en `write_problems()` y no en `refill_for`.

**Y por esa misma ruta, dos cosas que la presión no tuvo.** Si una autoridad viva escribiera el relleno en el campo
vivo, los cinco lectores sellados lo leerían sin tocar `family_engine.py` —igual que con la presión—, pero:

1. **no se escribe un campo, se escriben tres.** El número y sus dos etiquetas derivadas salen del mismo valor; una
   escritura que mueva sólo el número deja en pantalla una palabra que describe otro tejido. La compuerta se niega
   por `labels_not_rederived` precisamente por eso;
2. **se mueve una consecuencia fuera del dominio.** `family_engine::_perfusion_is_recovered` decide con el relleno
   **la recuperación del estado mental**. Escribir el relleno mueve esa compuerta sin que nadie lo haya pedido, y
   el estado mental **no** es el dominio de perfusión. Eso no es un detalle de plomería: es una decisión docente, y
   aquí se **declara y no se toma**.

## 4. La procedencia de lo que esta etapa copió

Los cinco cortes de la escalera de perfusión (2,6 · 3,5 · 5,5 · 7 s), los dos de la de extremidades (3 · 5,5 s) y
el recorte [2, 8] **vienen del motor de familias heredado** (`family_engine._surface`). No son magnitudes del
núcleo común, no se eligieron en esta etapa y **no están validadas clínicamente**. Se copian para una sola cosa:
poder volver a derivar las etiquetas del **mismo** número, que es lo único que impide que dos motores hablen del
mismo tejido en la misma pantalla. Queda dicho aquí, como ya se hizo en la línea respiratoria.

## 5. Lo implementado, lo probado y lo pendiente

| | |
|---|---|
| **Implementado** | `perfusion_view/` (apagado por omisión), dos lectores reales enrutados en `app.py`, la compuerta de escritura, la re-derivación de etiquetas, la condición de retiro |
| **Efectivamente probado** | el criterio de elección y su control; el arribo exacto 15/15; la respuesta a las intervenciones en las dos configuraciones; 0 violaciones del invariante; la identidad del texto visible; que cada motivo de la compuerta muerde por sí solo; que los 5 lectores ejecutados están sellados |
| **Pendiente** | las cinco cosas del paso 6; la revisión docente; la decisión D5; la sucesión declarada o la renuncia a enrutar los lectores sellados |
| **No hecho a propósito** | ninguna transferencia, ninguna concesión, ningún parámetro, ninguna pantalla cambiada |
