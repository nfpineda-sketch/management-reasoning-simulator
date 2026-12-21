# Fase 3 · Consolidación de las familias migradas al núcleo común (medición del 2026-12-21)

Rama `phase-3-family-consolidation`, desde `281098f1d172608918b964235fc427fc4d89aeec`
(`phase-2-amendment-5-common-mechanisms`). Arnés: `test_family_consolidation_analysis.py`. Pruebas:
`test_family_consolidation.py` (56). Cada cifra de este documento se recalcula ahí; el documento resume y no
sustituye al arnés.

**Qué es.** Una **medición**, no fisiología nueva. Todo corre **fuera de** `clinical_core/`, por los mismos
adaptadores certificados que usa la sombra, y **sólo lee**. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`,
nada cambia lo que ve el residente, ninguna magnitud clínica se elige y ningún registro sellado se toca. Donde
la consolidación exige decidir, la decisión se **nombra** (§7) y no se toma.

**Por qué se llama `test_*`.** El invariante de aislamiento de la Fase 3 (`test_shadow_core_isolation`) prohíbe
que un módulo de runtime fuera de la capa de sombra declarada alcance `clinical_core`. El arnés no es un módulo
de runtime y no entra en `runtime_shadow.LAYER_SOURCES` —añadirlo movería la capa que cubre el digesto de los
artefactos—, así que lleva el nombre que ya llevan los arneses de este tipo. **El invariante cazó la violación**
cuando el archivo se llamaba `family_consolidation.py`; está registrado porque es el ejemplo de que la guarda
funciona.

---

## 1 · Primero, cuántas familias hay (el encargo decía «tres»)

Medido, no leído de la documentación. **Hay seis familias migradas con adaptador certificado y diez casos**, y
las diez corridas abren y avanzan sesenta minutos:

| familia | casos | sombra en vivo |
|---|---|---|
| `acs` | `acs_70f_left_main` | no |
| `asthma` | `asthma_49m`, `asthma_24f` | no |
| `gi_bleed` | `gi_bleed_57m`, `gi_bleed_72f` | **sí** |
| `opioid` | `opioid_35m`, `opioid_67f` | **sí** |
| `pulmonary_edema` | `pulmonary_edema_58m` | no |
| `pulmonary_embolism` | `pulmonary_embolism_61m`, `pulmonary_embolism_33f` | no |

«Tres familias» no es un número que el repositorio sostenga hoy. Los tres números que sí existen, y a qué se
refiere cada uno:

- **seis**, las que tienen adaptador certificado y módulo `*_migration.py` (lo medido aquí);
- **tres**, las mecanísticamente distintas que FD-P3-116 declaró causales para el manejo (GI, ACS, opioide);
- **dos**, las que `runtime_shadow.LIVE_FAMILIES` admite en un encuentro vivo (`gi_bleed`, `opioid`).

La contradicción se señala y no se resuelve en silencio. Lo que sigue mide **las seis**: medir menos habría
ocultado precisamente las asimetrías que el encargo pedía.

## 2 · Qué escribe cada familia en el núcleo común

Leído de la procedencia por minuto del propio núcleo (`MinuteRecord`), nunca de un docstring.

| familia | canal que se atribuye a su módulo | ruta no-canal | lo que escribe el núcleo por acoplamiento |
|---|---|---|---|
| `acs` | `L`, `P` | — | `D`, `L`, `T` |
| `asthma` | — | `mechanics` | — |
| `gi_bleed` | `V` | `blood` | `D`, `V`, `hb` |
| `opioid` | — | `availability` | — |
| `pulmonary_edema` | `L` | — | `G`, `L` |
| `pulmonary_embolism` | `G`, `P` | — | `D`, `T` |

Dos lecturas que la tabla exige, y que una prueba fija:

- **GI aparece en `V` y no escribe `V`.** El contrato del núcleo prohíbe que un módulo escriba el volumen o la
  hemoglobina (`integration._check_owned`); lo que ocurre es que el integrador **atribuye** a su módulo el delta
  que produce su `BloodFlow`. La ruta es la sangre.
- **La embolia pulmonar tiene un dueño de `L` que escribe exactamente 0.** Declarar la autoridad del agua
  pulmonar (P2O-3) con generación cero es cómo se **apaga** el acoplamiento común de sobrecarga sin añadir agua.
  No es lo mismo que no tener escritor, y se mide aparte.

## 3 · El hallazgo central: qué vía común EJERCE cada familia

Las seis corren el **mismo** código común, así que «comparten los mecanismos» es cierto por construcción y no
dice nada. Lo que decide si hay consolidación es cuáles de las vías comunes **disparan**, y de ésas cuáles
disparan **por el mecanismo de la familia** y no porque la llegada del caso traiga una deuda, un exceso de
lactato o una carga ácida que luego decae. La columna «llegada» es la resta del **control negativo**: la misma
llegada y el mismo perfil **sin** los escritores de la familia.

| vía común | la ejercen | se mueve sólo por la llegada |
|---|---|---|
| `aux.lactate_excess_mmol_l ← lactate_kinetics` | `gi_bleed` | las otras cinco |
| `aux.sympathetic_drive ← sympathetic_drive` | `gi_bleed`, `pulmonary_edema` | `acs`, `pulmonary_embolism` |
| `L ← lung_water_clearance` | `acs`, `pulmonary_edema` | — |
| `T ← vascular_tone` | `acs`, `pulmonary_embolism` | — |
| `D ← oxygen_debt` | `gi_bleed` | `acs`, `pulmonary_embolism` |
| `V ← plasma_refill` | `gi_bleed` | — |
| `hb ← blood_composition` | `gi_bleed` | — |
| `G ← lung_water_gas_exchange` | `pulmonary_edema` | — |
| `aux.mechanics_efficiency ← respiratory_mechanics` | `asthma` | — |
| `aux.central_availability ← central_availability` | `opioid` | — |
| `aux.metabolic_acid_burden ← acid_base` | **ninguna** | `acs`, `asthma`, `pulmonary_edema`, `pulmonary_embolism` |

**De las once vías comunes que llegan a disparar, ninguna la ejercen más de dos de las seis familias.** La vía
ácido-base dispara en cuatro y **no la ejerce causalmente ninguna**. La cinética del lactato dispara en las seis
y la ejerce una. Sin la resta del control negativo, esta misma medición se leería al revés: la ácido-base
parecería la vía más compartida del núcleo.

Lo que **sí** está consolidado, y también está medido: **cada una de las seis familias ejerce al menos una vía
común**. Ninguna corre su fisiología por fuera del núcleo.

La vista inversa, que es la pregunta del encargo —qué mecanismos comparten de verdad y cuáles siguen siendo
propios de una—. «Propia» es aquí una **medición, no un diseño**: la vía es común y vive en el núcleo; lo que es
de una sola familia es que alguien la ejerza.

| familia | vías que comparte con otra familia | vías que ejerce ella sola | vías que sólo se le mueven por la llegada |
|---|---|---|---|
| `acs` | `L ← lung_water_clearance`, `T ← vascular_tone` | — | 4 |
| `asthma` | **ninguna** | `aux.mechanics_efficiency` | 2 |
| `gi_bleed` | `aux.sympathetic_drive` | `V ← plasma_refill`, `hb ← blood_composition`, `D ← oxygen_debt`, `aux.lactate_excess_mmol_l` | **0** |
| `opioid` | **ninguna** | `aux.central_availability` | 1 |
| `pulmonary_edema` | `L ← lung_water_clearance`, `aux.sympathetic_drive` | `G ← lung_water_gas_exchange` | 2 |
| `pulmonary_embolism` | `T ← vascular_tone` | — | 4 |

**Asma y opioide no comparten ninguna vía común con nadie**: cada una ejerce exactamente una, y ninguna otra
familia la ejerce. Son, medidas, las dos familias más aisladas del conjunto, y son precisamente las dos que la
§5.4 muestra sin ninguna consecuencia oxigenatoria. **GI es la única familia que no trae nada declarado en la
llegada que después decaiga**, y por eso es también la única en la que la dirección del lactato es la del
mecanismo y no la de la llegada.

## 4 · El punto de perfil: compartido no implica el mismo número

De los **76** campos del perfil común: **44 idénticos** en las seis, **16 en `None`** en las seis, **16 partidos**
en exactamente cuatro particiones.

| el campo está activo en | cuántos campos | cuáles |
|---|---|---|
| las seis | 8 | `deficit_to_tone_gain`, `sympathetic_per_pressure_deficit`, `debt_to_sympathetic_gain`, `acute_deficit_to_sympathetic_gain`, `baroreflex_to_sympathetic_gain`, `debt_to_lactate_gain`, `oxygen_extraction_reserve`, `lactate_clearance_tau_min` — **con otro valor en GI** |
| las cinco no hemorrágicas | 4 | `baroreflex_map_set_mmhg`, `deficit_to_acid_gain`, `acid_clearance_tau_min`, `acid_to_drive_gain` — **ausentes en GI** |
| `asthma`, `pulmonary_edema`, `pulmonary_embolism` | 3 | el mapeo de oxigenación de `G` de P2O-1 (`lung_water_to_gas_exchange_gain`, `spo2_per_gas_exchange_unit`, `oxygen_response_loss_per_gas_exchange_unit`) |
| `asthma`, `opioid` | 1 | `respiratory_mechanics` |

**Las cinco familias no hemorrágicas coinciden entre sí en los 76 campos** salvo los cuatro de las dos últimas
filas, que son sus lectores propios. Corren el **mismo** punto, `acs_reference.common_profile()`, declarado en el
repositorio como *«un punto de la incertidumbre común que cargan los paquetes de GI»*. **GI corre
`derived.DEFAULT_PROFILE`**, el perfil del cierre. El punto se derivó de los paquetes de GI y GI es la única
familia que no lo lleva. Hay un control negativo para esto: si las cinco no coincidieran entre sí, «GI es la
excepción» sería falso y lo que habría sería dispersión.

## 5 · Las incoherencias, con su prueba y su control negativo

Doce hallazgos. Cada uno se calcula sobre la medición y lleva al menos una prueba determinista; los que afirman
«el mecanismo funciona, falta la declaración» llevan además un control negativo que lo declara en una **copia
local de prueba** y mide el efecto. Ninguna copia se adopta, se aprueba ni la lee ninguna pantalla.

| código | familias | qué se midió |
|---|---|---|
| `NO_COMMON_PATHWAY_IS_EXERCISED_BY_MORE_THAN_TWO_FAMILIES` | las seis | §3 |
| `COMMON_INTERVENTION_MAPPED_IN_ONE_FAMILY_AND_A_GAP_IN_OTHERS` | `gi_bleed`, `acs`, `pulmonary_embolism` | §6 |
| `COMMON_INTERVENTION_WRITERS_NO_FAMILY_ADAPTER_BUILDS` | las seis | §6 |
| `LUNG_WATER_WRITTEN_WITHOUT_A_READER` | `acs` | abajo |
| `LUNG_WATER_READER_WITHOUT_A_WRITER` | `asthma`, `pulmonary_embolism` | abajo |
| `COMMON_REFERENCE_POINT_NOT_CARRIED_BY_THE_FAMILY_IT_CAME_FROM` | `gi_bleed` | §4 |
| `COMMON_ACID_BASE_PHYSIOLOGY_ABSENT_IN_ONE_FAMILY` | `gi_bleed` | abajo |
| `BAROREFLEX_ABSENT_IN_THE_ONLY_HYPOVOLAEMIC_FAMILY` | `gi_bleed` | abajo |
| `VENTILATION_CHANNEL_W_HAS_NO_WRITER_IN_ANY_FAMILY` | las seis | abajo |
| `OXYGENATION_IS_NEVER_REACHED_THROUGH_VENTILATION` | `asthma`, `opioid` | abajo |
| `UNKNOWN_POINT_READS_AS_UPPER_CORNER` | las seis | abajo |
| `COMMON_PROFILE_FIELDS_NO_CERTIFIED_FAMILY_READS` | las seis | §4 |

### 5.1 · El canal `L` tiene generadores en un conjunto de familias y lector en otro

- **ACS genera agua pulmonar que no alcanza nada.** Su módulo escribe `L` a 0,1475 por minuto y su perfil no
  declara el acoplamiento `L → G`. Medido: `G` vale **exactamente 0,0 en los 61 estados** mientras `L` termina
  en 0,136, y la SpO₂ no se mueve ni un punto.
- **El asma declara el lector y nunca mueve `L`**: `L` vale idénticamente 0 en todos los minutos. El campo viaja
  en su perfil por uniformidad con las migraciones de edema y embolia (`asthma_migration.profile`). Control
  negativo: **quitarle el lector no cambia ni un bit** de su trayectoria.
- **La embolia pulmonar es otro caso**: dueña de `L` con generación 0 a propósito; su SpO₂ sí se mueve, por su
  escritura **directa** de `G`.

**El costo de cerrarlo está medido, y no es un campo.** El núcleo **rechaza** declarar sólo la ganancia
`L → G`: P2O-1 la exige junto con todo el mapeo de oxigenación de `G`, porque *«L → G sin G → oxigenación
escribiría una G que nadie lee»*. Son **tres** magnitudes clínicas. Control negativo con el mapeo completo
copiado del perfil de edema: la misma agua pulmonar de ACS **sí** baja la SpO₂, y el agua pulmonar es
idénticamente la misma. Lo que falta es el lector, no el agua.

### 5.2 · La fisiología ácido-base común no existe en GI

Los tres campos están en `None` sólo en GI y con el mismo valor en las otras cinco; la carga ácida metabólica de
GI vale **idénticamente 0**. Control negativo: declarados los tres campos del punto común en una copia de prueba
del perfil de GI, su carga ácida **deja de ser 0**. Lo que falta es la declaración, no el estímulo. Además es
**prerrequisito** de otros lectores comunes: el núcleo exige la fisiología ácido-base de P2K-2 para componer el
impulso respiratorio con el impulso hipoxémico o con la disponibilidad central.

### 5.3 · El barorreflejo común está apagado en la única familia hipovolémica

`baroreflex_to_sympathetic_gain` vale 0 y `baroreflex_map_set_mmhg` es `None` **sólo** en GI, que es la única
familia cuya ruta de enfermedad es la sangre, es decir la única hipovolémica: donde la compensación de presión
pesa más.

**El costo también está medido, y tampoco es añadir dos campos.** El núcleo **rechaza** el barorreflejo mientras
GI conserve su término de presión relativa (`sympathetic_per_pressure_deficit = 1,0`, que las otras cinco tienen
retirado en 0): *«the baroreflex and the relative-pressure term are never active together»* (P2J-4, una sola
señal de presión). Hay que **retirar** la señal con la que hoy se compone la frecuencia cardíaca de GI y poner
otra. Control negativo con el intercambio completo: la frecuencia cardíaca de GI cambia y la pérdida de volumen
**no**.

### 5.4 · El canal `W` no tiene escritor en ninguna familia, y la oxigenación no se alcanza por la ventilación

`W` no se mueve en ninguna de las diez corridas y ningún acoplamiento del núcleo lo escribe. El propio núcleo lo
dice de sí mismo (`CHANNEL_BOUNDS[Channel.W]`: *«guard only; no module writes W yet»*); aquí queda medido. La
ventilación llega a la oxigenación por la capa derivada, no por su canal.

Y en **asma y opioide** —las dos familias cuya migración describe precisamente la cadena mecánica → `W` → PaCO₂
→ SpO₂— el escritor mueve su coordenada (eficiencia mecánica 0,418 → 0,378 en `asthma_49m`; disponibilidad
central 0,375 → 0,278 en `opioid_35m`) y **la SpO₂ no se mueve ni un punto**: el enlace
`hypoventilation_oxygenation_transmission_fraction` está en `None` en los seis perfiles comprometidos. Control
negativo con el testigo de desarrollo que la propia capa ya publica (`CENTER_REFERENCE`, sin elegirlo): la SpO₂
del opioide **sí** baja. La cadena existe; lo que no hay es la fracción adoptada, que es FD-NEW-1 y sigue sin
decidirse.

### 5.5 · Un nombre de punto desconocido no falla cerrado (defecto de la capa, no del núcleo)

`runtime_shadow_families._bundle_profile` lee un nombre de punto que no conoce como la **esquina superior** de la
región, y `_point_index` devuelve el último punto de cada tramo. Una errata selecciona el **testigo ALTO de
todas las magnitudes** en vez de ser rechazada. Medido:
`_bundle_profile("una_errata") == _bundle_profile("upper")` y `_point_index("una_errata", (1,2,3)) == 2`.

Es el único hallazgo de este ciclo que es un **defecto de código** y no una asimetría declarada. Encontrado
porque bitó a esta propia medición: una primera pasada pasó la cadena `"committed"` en vez de
`runtime_shadow_families.COMMITTED` (`"committed_default"`) y midió, sin avisar, la esquina superior de GI. Las
cifras de este documento están tomadas después de corregirlo, y una prueba comprueba que **ninguna** corrida de
la medición usa un nombre no declarado. Queda como `TD-190`.

## 6 · La capa de intervención: qué falta, nombrado

Veinte clases de orden nombradas por los seis adaptadores:

- **una sola está mapeada en las seis**: `oxygen`;
- **quince son hueco declarado en toda familia que las nombra**: `anticoagulation`, `aspirin`, `bag_mask`,
  `bronchodilator`, `continuous_bronchodilator`, `diuretic`, `intubation`, `naloxone_infusion`, `nitroglycerin`,
  `nitroglycerin_bolus`, `niv`, `opioid_analgesia`, `p2y12`, `steroid`, `thrombolysis`;
- **tres están mapeadas en una familia sola**: `blood` y `ppi` en GI, `naloxone` en opioide;
- **una está mapeada en una familia y declarada hueco en otras dos**: `fluid`, mapeada en `gi_bleed`, hueco en
  `acs` y en `pulmonary_embolism`.

`fluid` es la incoherencia. El escritor que la ejecuta —`Crystalloid`— es **común y agnóstico de familia**: no
tiene campo de familia. Lo que falta no es fisiología; es el **mapeo de entrega** del adaptador, y su compuerta
está medida y es explícita: `legacy_adapter.SUPPORTED_FAMILIES` vale `{"gi_bleed"}`. Los propios adaptadores lo
dicen: *«no certified ACS fluid mapping in the shadow adapter»*.

Y **tres escritores de intervención del núcleo común que ningún adaptador de familia construye**: `Crystalloid`,
`PackedRedCells` y `Norepinephrine`. La norepinefrina no es un olvido: la ejerce la autoridad viva de desarrollo
de GI por su propio camino (`runtime_ne_authority`), no el mapeo de un adaptador.

## 7 · Decisiones docentes que la consolidación abre, y que aquí NO se toman

| id | pregunta | opciones | costo medido |
|---|---|---|---|
| **FAM-D1** | ¿La hemorragia digestiva pasa al punto común de referencia, o se declara que corre el perfil del cierre a propósito? | A mover GI al punto común · B declarar y conservar la diferencia · C mover sólo los mecanismos hoy en `None` | A y C no son «añadir campos»: hay que **retirar** el término de presión relativa con el que hoy se compone la FC de GI (el núcleo rechaza la otra combinación). Mueven la presión, la FC, el lactato y la consciencia de la **única** familia con autoridad viva de desarrollo, de la que cuelgan `GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1`, las concesiones publicadas V8 y V6, el golden de GI y los registros sellados de la etapa 3B; exigen certificación nueva del núcleo y revisión docente de trayectorias. **B no cuesta nada ejecutable** y deja «mecanismo común» sin implicar «mismo número». |
| **FAM-D2** | ¿El agua pulmonar del ACS transmite al intercambio gaseoso, o `L` es allí una observación declarada? | A declarar el mapeo de oxigenación de `G` también en ACS · B declarar que en ACS `L` es observación y no vía · C separar el canal | A son **tres** magnitudes clínicas (el núcleo rechaza la ganancia sola) y ninguna evidencia del repositorio las identifica para ACS. B es gratis y deja el mismo canal común con **dos significados**. C es arquitectura del núcleo y mueve su digesto. |
| **FAM-D3** | ¿Se enciende la fisiología ácido-base común en la hemorragia digestiva? | A encenderla con el punto común · B dejarla apagada y declararlo | A son tres magnitudes y mueve el golden de GI; es prerrequisito de otros lectores comunes. B es gratis. |
| **FAM-D4** | ¿Se adopta una fracción de transmisión hipoventilación → oxigenación? | A adoptar un punto de la región declarada · B seguir sin adoptarla | A es elegir una magnitud dentro de FD-NEW-1 y exige revisión docente; su efecto fuera de la región es grande. B deja dos familias sin ninguna consecuencia oxigenatoria. |

Ninguna de las cuatro se decide aquí. Las tres primeras son la razón material por la que el techo de §3 vale 2 y
no más.

## 8 · Lo que esta medición no hace

Sin fisiología nueva. Sin parámetro elegido ni calibrado. Sin tocar `clinical_core/`, el lector
(`family_parser.py`, `active_order_context.py`), los baselines, `validation/` ni ningún registro sellado de
`docs/revision/`. Sin ampliar ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. Sin cambiar
la puntuación ni lo que ve el residente. Sin iniciar el piloto, que sigue pospuesto. Sin IA: la medición es
determinista y el arnés no importa ningún proveedor. Ninguna pantalla importa el arnés y nada se persiste.

**Lo que NO está probado aquí**: que mover cualquiera de las cuatro decisiones sea clínicamente correcto, que
las trayectorias resultantes sean válidas, y que las copias locales de prueba de los controles negativos sean
candidatas a nada. Son controles, no propuestas.
