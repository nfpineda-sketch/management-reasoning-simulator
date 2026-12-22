# Fase 3 · La matriz de los mecanismos fisiológicos comunes (medición del 2026-12-21)

**Estado: medición. Ninguna magnitud elegida, ningún dueño de coordenada escogido, ningún registro sellado tocado.**
Rama `phase-3-mechanism-matrix`, desde `3046e22` (`phase-2-amendment-5-common-mechanisms`).
Arnés: `test_mechanism_matrix_analysis.py`. Pruebas: `test_mechanism_matrix.py` (**37**, todas en verde con la vista
previa de certificación; **37 saltadas** sin ella, por el portón de linaje).

Encargo: una matriz que distinga **cinco** cosas y no cuatro —mecanismos disponibles, activados, con participación
causal **demostrada**, las intervenciones que los modifican, y las familias que todavía no ejercen cada vía—, con la
instrucción expresa: *«No confundas activación de una vía con demostración de su contribución fisiológica.»*

**Qué es y qué no es.** Todo corre **fuera de** `clinical_core/`, por los mismos adaptadores certificados que usa la
sombra, y **sólo lee**. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, nada cambia lo que ve el residente, ninguna
pantalla importa el arnés, nada se persiste y no hay IA. Donde la matriz exige decidir, la decisión se **nombra** (§7)
y no se toma.

**Qué se reutiliza, y qué es nuevo.** Las columnas 1, 2 y 5 se apoyan en la medición ya publicada de la consolidación
(`docs/PHASE3_FAMILY_CONSOLIDATION.md`, `test_family_consolidation_analysis.coupling_matrix`), **sin rehacerla**: una
prueba comprueba que la columna 2 *es* esa matriz y no una segunda. Lo nuevo son la **columna 3** (la ablación de la
vía), la **columna 4** (la orden que la mueve, medida sobre lo que los adaptadores construyen de verdad), los dos
cruces de §5 y la **compuerta ejecutable** de la coordenada compartida (§6). La identidad
`E_puntos = AV × required_extraction × (s/b)` **no se vuelve a derivar**: se cita de
`docs/PHASE3_DIFFUSIVE_VS_RESERVE.md`.

---

## 0 · La respuesta, en cuatro frases

**Activación y contribución no son lo mismo, y discrepan en las dos direcciones.** Una vía que la familia *ejerce*
puede no alcanzar nada (`L ← lung_water_clearance` en ACS; `aux.mechanics_efficiency` en asma), y una vía que
**ninguna** familia ejerce causalmente puede llegar a la pantalla en cuatro (`aux.metabolic_acid_burden ← acid_base`).
Sin las dos restas, las dos lecturas se leen al revés.

**El denominador que faltaba: 17, no 11.** El núcleo declara **diecisiete** acoplamientos comunes con procedencia
propia y **dos** coordenadas reversibles sin ella. Once de los diecisiete llegan a disparar; **seis no disparan en
ninguna de las diez corridas certificadas**.

**El módulo de enfermedad del asma es inerte en el núcleo común.** Retirarle su único escritor deja la trayectoria
observable **y** los índices internos idénticos bit a bit, en los **dos** casos certificados. No es que la SpO₂ no se
mueva: es que no se mueve nada.

**El riesgo de doble conteo de la coordenada compartida está concentrado en una sola familia, y es la que tiene
autoridad viva.** Sólo en la hemorragia digestiva las dos capas llevan a la vez la razón demanda / entrega (61 de 61
minutos cada una). En ACS y embolia la rampa está pegada a su techo en todos los minutos; en asma, opioide y edema el
déficit de L4 vale 0 en todos. **Hoy no hay doble conteo ejecutable**: un solo camino, en las seis familias.

---

## 1 · Cómo se mide cada columna

| columna | qué pregunta | cómo se mide |
|---|---|---|
| **1 · disponible** | ¿el núcleo declara el mecanismo? | introspección del paquete: constantes `Source` de clase `CORE_COUPLING` en `clinical_core.derived` y `clinical_core.integration`, más los campos de `AuxiliaryState` **sin** `Source` propio. No es una lista escrita a mano, y cada fila dice **dónde** la declara el núcleo |
| **2 · activado** | ¿dispara en esa familia, y quién lo dispara? | `coupling_matrix` de la consolidación, **reutilizada**: trae la primera resta (el control negativo por familia, la misma llegada y el mismo perfil **sin** los escritores de la familia) |
| **3 · contribución demostrada** | ¿quitarle su escritor cambia la trayectoria? | **la ablación de la vía**, con dos asas: (a) campo por campo del perfil común, la **compuerta** cuya neutralización cambia *lo que la vía escribe*; (b) **retirarle su propio escritor**, uno por vez. En los dos casos se compara la **trayectoria observable** |
| **4 · la intervención que la mueve** | ¿qué orden del residente la mueve? | se arma el evento espejado de cada clase de orden, se le pide al adaptador el contribuidor (`interventions`), y se corre el caso **con** y **sin** él |
| **5 · quién no la ejerce** | — | el complemento exacto de la 3 sobre las seis familias; una prueba comprueba que es una partición |

### 1.1 Por qué la columna 3 exige una compuerta *específica*

`deficit_to_tone_gain` mueve la trayectoria y mueve lo que escriben casi todas las vías, porque está aguas arriba de
todas: con ella sola no se demuestra nada de ninguna vía en particular. Por eso la demostración limpia exige un campo
que cambie lo que escribe **esa** vía y **ninguna otra**. Medido en ACS, como control de la propia medida:

| campo neutralizado | vías cuya escritura cambia | la trayectoria se mueve |
|---|---|---|
| `debt_to_lactate_gain` | **sólo** `aux.lactate_excess_mmol_l ← lactate_kinetics` | sí → **demostración aislada** |
| `deficit_to_tone_gain` | cinco vías a la vez | sí → **no demuestra ninguna** |

Las cinco clases de la columna 3, y ninguna es un juicio:

- `NOT_ACTIVATED_IN_THIS_FAMILY`;
- `ACTIVATED_WITH_NO_DEMONSTRATED_CONTRIBUTION` — escribe y **ninguna** ablación que cambie lo que escribe mueve la
  trayectoria observable: su escritura no se lee;
- `CONTRIBUTION_DEMONSTRATED_BY_A_SPECIFIC_GATE`;
- `CONTRIBUTION_DEMONSTRATED_BY_REMOVING_ITS_OWN_WRITER` — es literalmente lo que el encargo nombra, y es la única
  ablación posible de una coordenada auxiliar que el núcleo **compone** de los cambios que las familias declaran (no
  hay campo del perfil que apague una suma);
- `CONTRIBUTION_DEMONSTRATED_ONLY_THROUGH_A_SHARED_GATE` — se mueve, pero toda compuerta que la mueve mueve también
  otras: la ablación no es aislable y **no se afirma más de lo medido**;
- `NO_ABLATION_THE_CORE_ACCEPTS`.

La escalera de valores neutros se declara: `0.0` apaga una ganancia, `None` retira un lector opcional, `False` apaga un
interruptor estructural booleano, y un valor muy grande es **sólo** para un campo cuyo nombre termina en `_tau_min`,
donde «apagado» no es 0 (una división por cero que el núcleo rechaza) sino aclaramiento infinito. Una prueba comprueba
que esa regla no se le aplica a ningún otro campo. **Un neutro que el núcleo rechaza queda registrado como rechazado,
nunca como «la ablación no hizo nada»** — y en ACS el núcleo rechaza **17** de los **52** campos ablacionables (corren
**35**), de modo que la distinción no es teórica.

---

## 2 · COLUMNA 1 CONTRA COLUMNA 2: seis mecanismos comunes que ninguna familia prueba

Diecisiete acoplamientos declarados, once que disparan, **seis que no disparan en ninguna de las diez corridas**:

| no dispara en ninguna familia | qué es |
|---|---|
| `collapse` | el colapso terminal por gasto críticamente bajo sostenido (P2E-3) |
| `oxygen_demand` | el producto de la demanda basal del caso por los modificadores declarados (P2E-2) |
| `preload_congestion` | el acoplamiento de precarga excesiva sobre una bomba sin reserva hacia `L` (KD-S4) |
| `respiratory_distress` | el distrés respiratorio común (P2T-1) |
| `systemic_stress` | el estrés sistémico común (P2V-1) |
| `vasodilatory_burden` | la carga vasodilatadora común (P2W-1) |

Y las **dos coordenadas reversibles** que las enmiendas añadieron —`systemic_encephalopathy_burden` (Enmienda 2) y
`vasoconstrictor_support` (Enmienda 3)— no tienen `Source` propio: nada las escribe salvo un perfil que las declare, y
**ninguno de los seis perfiles comprometidos las declara**. Por eso no aparecen en ninguna procedencia.

Una prueba fija el control en el otro sentido: **nada dispara que el núcleo no declare**
(`fire_but_are_not_declared_couplings == ()`). Si eso cayera, la columna 1 estaría incompleta.

---

## 3 · COLUMNA 3: las dos asimetrías, con su cifra

### 3.1 Escribe y no se lee

| vía | familia | qué se midió |
|---|---|---|
| `L ← lung_water_clearance` | `acs` | la familia **la ejerce** (control negativo por familia) y ninguna ablación que cambie lo que escribe mueve un bit de la trayectoria observable. Control: en `pulmonary_edema`, la **misma** vía sí demuestra contribución |
| `aux.mechanics_efficiency ← respiratory_mechanics` | `asthma` | igual, y además **retirarle el escritor no cambia nada**: ver §3.3 |

### 3.2 No la ejerce nadie y aun así llega a la pantalla

`aux.metabolic_acid_burden ← acid_base`: **cero** familias la ejercen causalmente, **cuatro** la tienen demostrada
—`acs`, `asthma`, `pulmonary_edema`, `pulmonary_embolism`— y en las cuatro con **compuerta específica**
(`deficit_to_acid_gain`). Es decir: la carga ácida que la llegada del caso trae **sí** alcanza al residente, por el
impulso respiratorio, sin que la enfermedad que se está tratando la haya producido.

La consolidación había medido la mitad de esto («dispara en cuatro y no la ejerce ninguna»), que leído solo sugiere que
da igual. La matriz mide la otra mitad: no da igual, se ve.

Lo mismo, con menor amplitud, en otras tres vías: `D ← oxygen_debt` (en `acs` y `pulmonary_embolism`),
`aux.lactate_excess_mmol_l ← lactate_kinetics` (en cinco familias) y `aux.sympathetic_drive ← sympathetic_drive` (en
`acs` y `pulmonary_embolism`) **alcanzan la trayectoria observable en familias donde las activa la llegada y no el
mecanismo de la familia**.

### 3.3 El módulo de enfermedad del asma no cambia nada observable

Retirando `disease_module:p3-asthma-obstruction` —su único escritor— de la corrida, con la misma llegada y el mismo
perfil:

| caso | lo único que cambia | trayectoria observable | índices internos |
|---|---|---|---|
| `asthma_49m` | `aux.mechanics_efficiency ← respiratory_mechanics` | **idéntica** | **idénticos** |
| `asthma_24f` | `aux.mechanics_efficiency ← respiratory_mechanics` | **idéntica** | **idénticos** |

Y en la corrida completa de `asthma_49m`, con todos sus escritores certificados y 60 minutos, **el único valor derivado
que se mueve es el lactato**, que baja de 2,6 a 1,968 porque el exceso de la llegada se aclara. La frecuencia
respiratoria, la SpO₂, la frecuencia cardíaca, la presión, el relleno capilar y la consciencia son constantes.

**Por qué, medido y no supuesto.** Su cadena es mecánica → `W` → PaCO₂. El perfil del asma declara el candidato común
de mecánica (`respiratory_mechanics = True`) y la PaCO₂ **se calcula cada minuto**, pero:

- `DerivedReading` **no tiene campo de PaCO₂**: la capa de lectura no la expone, así que ninguna pantalla ni ningún
  consumidor derivado puede leerla;
- su **único** lector dentro del núcleo es el enlace hipoventilación → oxigenación (`ventilated_oxygenation`), cuya
  **compuerta maestra** es `respiratory_quotient` — y vale `None` en los **seis** perfiles comprometidos, igual que la
  fracción de transmisión que lo escala.

El control que lo convierte en hallazgo y no en un defecto de la medida: la **misma** ablación en el opioide —la otra
familia que escribe una sola coordenada auxiliar— **sí** mueve la trayectoria observable, porque su coordenada
(`aux.central_availability`) tiene lector declarado. Las dos familias que la consolidación midió como «las más
aisladas» no están igual de aisladas: una transmite y la otra no.

> **Precisión sobre la consolidación.** `docs/PHASE3_FAMILY_CONSOLIDATION.md` §5.4 atribuye la cadena apagada a que
> `hypoventilation_oxygenation_transmission_fraction` está en `None`. Medido aquí: esa fracción **escala** el enlace;
> la compuerta que lo enciende es `respiratory_quotient`. Las dos están en `None` en los seis, de modo que la
> conclusión de §5.4 se sostiene; lo que cambia es que **son dos campos, no uno**, y eso cambia el coste de la
> decisión FAM-D4 / MECH-D2.

---

## 4 · COLUMNA 4: qué orden mueve qué vía, medido sobre lo que el adaptador construye

Sobre el primer caso certificado de cada familia, con el evento espejado que la sombra entrega:

| familia / orden | contribuidor que construye | vías comunes que mueve | la trayectoria observable se mueve |
|---|---|---|---|
| `gi_bleed` / `blood` | `PackedRedCells` | `D`, `V ← plasma_refill`, `hb ← blood_composition`, lactato, impulso simpático | sí |
| `gi_bleed` / `fluid` | `Crystalloid` | las mismas cinco | sí |
| `gi_bleed` / `ppi` | `ProtonPumpInhibitor` | las mismas cinco | sí |
| `gi_bleed` / `(endoscopy_at)` | `EndoscopicHemostasis` | las mismas cinco | sí |
| `gi_bleed` / `oxygen` | `Oxygen` | `D`, lactato, impulso simpático | sí |
| `acs` / `oxygen` | `Oxygen` | `D`, `T ← vascular_tone`, lactato, carga ácida, impulso simpático | sí |
| `acs` / `(reperfusion_at)` | `CoronaryReperfusion` | las cinco anteriores **y** `L ← lung_water_clearance` | sí |
| `pulmonary_embolism` / `oxygen` | `Oxygen` | `D`, `T`, lactato, carga ácida, impulso simpático | sí |
| `opioid` / `naloxone` | `NaloxoneReversal` | **sólo** `aux.central_availability ← central_availability` | sí |
| `opioid` / `oxygen` | `Oxygen` | **sólo** `aux.sympathetic_drive ← sympathetic_drive` | sí |
| `pulmonary_edema` / `oxygen` | `Oxygen` | **sólo** `aux.sympathetic_drive ← sympathetic_drive` | sí |
| `asthma` / `oxygen` | `Oxygen` | **ninguna** | **sí** |
| quince clases más, en toda familia que las nombra | **ninguno** | ninguna | no |

Dos lecturas que la tabla obliga:

- **La reperfusión del ACS es la única orden que mueve el agua pulmonar**, y la mueve en la familia donde esa agua no
  alcanza nada (§3.1). El residente puede modificar una vía cuya consecuencia no existe.
- **El oxígeno del asma mueve lo que el residente ve sin pasar por ninguna vía común**: cambia la SpO₂ por la capa
  derivada y no cambia ni una escritura de acoplamiento. Es la contrapartida exacta del hallazgo de que la oxigenación
  no se alcanza por la ventilación: en esa familia el oxígeno y el núcleo común son dos caminos que no se tocan.

---

## 5 · Los dos cruces, que son el valor de tener las cinco columnas juntas

### 5.1 Activación × contribución

| cruce | resultado medido |
|---|---|
| escribe y no se lee | `L ← lung_water_clearance` en `acs`; `aux.mechanics_efficiency` en `asthma` |
| llega a la pantalla, pero la activa la llegada y no la familia | `acid_base` en 4 · `lactate_kinetics` en 5 · `oxygen_debt` en 2 · `sympathetic_drive` en 2 |

Si las dos restas coincidieran, la columna 3 sería redundante. Una prueba lo fija: **no coinciden en ninguna de las dos
direcciones**.

### 5.2 Intervención × ejercicio: el mecanismo que se observa y no se puede tocar

| familia | vía que ejerce y ninguna orden suya mueve | por qué |
|---|---|---|
| `asthma` | `aux.mechanics_efficiency ← respiratory_mechanics` | `bronchodilator`, `continuous_bronchodilator`, `steroid`, `bag_mask`, `niv` e `intubation` son **huecos declarados** de su propio adaptador |
| `pulmonary_edema` | `G ← lung_water_gas_exchange`, `L ← lung_water_clearance` | `diuretic`, `nitroglycerin`, `nitroglycerin_bolus`, `niv`, `bag_mask` e `intubation`, igual |

No es fisiología que falte del todo: el edema tiene su `DecongestiveTreatment` certificado y una región de desarrollo
con tres testigos, **ninguno elegido**, y el adaptador **registrado** se construye sin tasa de descongestión a
propósito. En el asma es distinto: no hay escritor de la obstrucción al que una orden pueda llegar.

---

## 6 · La coordenada compartida: una sola fuente de verdad, y la compuerta que falla el día que haya dos

### 6.1 Qué se cita y qué se añade

Se **cita**, sin volver a derivarla: `E_puntos(L3b) = AV × required_extraction(L4) × (s/b)`, con error máximo
**4,92789e-05** en **729 de 848** minutos, y el techo de extracción de la rampa **es** la desigualdad `CRITICAL` del
núcleo, con **0 desacuerdos** en los 848. Fuente: `docs/PHASE3_DIFFUSIVE_VS_RESERVE.md`. Una prueba comprueba que el
arnés declara `re_measured_here = False`, para que nadie lea estas cifras como una segunda medición.

Lo que se añade es una **compuerta ejecutable**, y la diferencia con el mapa de coordenadas que ya existe es que ésta
**mide** en vez de declarar.

### 6.1b La entrada: una sola definición, dieciséis llamadores

La compuerta de §6.4 mide los **caminos de salida** —cuántas veces la coordenada llega al residente—. La otra mitad de
«una única fuente de verdad» es la **entrada**: cuántas veces se calcula. Censado por AST sobre `clinical_core/`:

| qué | medido |
|---|---|
| definiciones de `effective_oxygen_deficit` en el núcleo | **1** (`clinical_core/derived.py:1400`) |
| módulos del núcleo que la llaman | **16**, `integration.py` entre ellos |

Una sola definición y muchos llamadores es exactamente lo correcto: **un llamador no es una fuente**. Dos definiciones
serían dos fuentes de verdad, y esta lectura lo vería. La excepción, y es la razón de que `MECH-D1` exista: la rampa
difusiva de extremo capilar **reconstruye** la razón en puntos de saturación, que es la identidad citada en §6.1.

### 6.2 La prueba de si un lector lleva la coordenada compartida

Se mueve **sólo la demanda** —el numerador— y se mira. Es lo que separa un lector de `demanda / entrega` de un lector
de la entrega sola:

| lector candidato | minutos en que se mueve al perturbar sólo la demanda (`gi_bleed_57m`, 61 minutos) |
|---|---|
| `L4_EXTRACTION_RESERVE_THROUGH_THE_DEBT` | **61** |
| `L3b_DIFFUSIVE_RAMP` | **61** |
| `L1_DELIVERY_REVERSIBLE_READER` (la consciencia de la Enmienda 2, que lee `relative_delivery`) | **0** |
| `A5_CEREBRAL_GLUCOSE_SUBSTRATE` (el sustrato de la Enmienda 5) | **0** |

### 6.3 Dónde muerde, por familia, y por qué no muerde en las otras cinco

| familia | lectores que llevan la coordenada | razón medida de la insensibilidad |
|---|---|---|
| `gi_bleed` | **L4 y L3b, los dos, 61/61 minutos** | — |
| `acs` | sólo L4 | la rampa está **a su techo en todos los minutos** |
| `pulmonary_embolism` | sólo L4 | igual |
| `pulmonary_edema` | sólo L3b | el déficit de L4 vale **0 en todos los minutos** |
| `asthma` | sólo L3b | igual |
| `opioid` | sólo L3b | igual |

**La hemorragia digestiva es la única familia donde las dos capas llevan la coordenada a la vez**, y es exactamente la
familia de la que cuelgan la autoridad viva de desarrollo de presión, sus concesiones publicadas y los registros
sellados de la etapa 3B. El riesgo no está repartido: está donde ya hay autoridad.

### 6.4 La compuerta, y sus dos controles

La compuerta cuenta **cuántos caminos independientes llevan la coordenada compartida hasta algo que el residente puede
ver**, y el límite es **uno, no cero**: la cadena de la deuda (L4 → `D` → lactato / carga ácida / FR / FC) ya la lleva
hoy, y eso es correcto — es la fuente de verdad única. Dos es la doble cuenta.

> **Corrección del 2026-12-22 (`FD-COORD-03`, `FD-COORD-11`, `TD-215`).** El párrafo de arriba se conserva tal como se
> publicó y **ese eslabón es inexacto**: la carga ácida **no** cuelga de `D`. Medido moviendo **sólo** `D` de un estado
> real y volviendo a integrar el mismo minuto, en las seis familias: el lactato se mueve en las **seis** y la carga
> ácida en **ninguna**. `integration._oxygen_debt` y `integration._acid_burden` llaman **los dos** a
> `derived.effective_oxygen_deficit` con la demanda y la entrega del mismo minuto, así que la carga ácida es un
> **segundo lector directo** de la coordenada compartida y no una consecuencia del débito. La cadena correcta es
> L4 → {`D` → lactato → FR/FC} **y** L4 → {carga ácida → impulso respiratorio → FR}, dos ramas del mismo déficit.
>
> El **veredicto** de esta compuerta no cambia: sigue habiendo una sola fuente de verdad por coordenada, y la compuerta
> general lo comprueba sobre 182 rutas en las diez corridas (`docs/PHASE3_SHARED_COORDINATES.md`). Lo que cambia es
> **quién lo garantiza**: no esta compuerta —que cuenta 1 igual en la familia cuya FR mueve el lactato y en las cinco
> cuya FR mueve la carga ácida, porque sólo mira que el perfil declare la ganancia de deuda— sino una **regla de
> reemplazo** dentro de `derived.derive`, documentada y verificada formalmente el 2026-12-22 en
> `docs/PHASE3_SINGLE_SOURCE_RULES.md` y fijada por `test_coord_d1.py`. Esta compuerta **no** se modifica: la
> corrección es de redacción y de atribución de la garantía.

| corrida | caminos | veredicto |
|---|---|---|
| los **seis** perfiles comprometidos, tal como están publicados | **1** cada uno | `THE_SHARED_COORDINATE_REACHES_THE_OBSERVABLE_THROUGH_ONE_PATH` |
| **control negativo**: con la rampa difusiva declarada como segundo lector de la coordenada reversible | **2** | `THE_SHARED_COORDINATE_REACHES_THE_OBSERVABLE_THROUGH_MORE_THAN_ONE_PATH` → **falla** |
| **control de discriminación**: con el sustrato de glucosa de la Enmienda 5 como segundo lector | **1** | pasa |

El tercero es lo que la hace una compuerta y no una prohibición: **admite** una segunda fuente genuinamente
independiente —que es exactamente el par que la Enmienda 5 existe para componer— y **rechaza** la que comparte la
coordenada. Y no lo decide por una lista: la pertenencia se toma del conjunto **medido** de §6.2.

### 6.5 Y una lectura sobre la regla de composición que no estaba escrita

`clinical_core.cerebral_substrate.combine_reversible` es un combinador **genérico** de dos cargas sobre la misma
coordenada reversible: no sabe si sus dos entradas son independientes. Medido sobre el propio combinador, con dos
cargas de 0,3 y 0,4:

| regla | resultado | ¿suma la magnitud? |
|---|---|---|
| `BOUNDED_SUM` | 0,7 | **sí** |
| `MAXIMUM` | 0,4 | no |
| `OXYGEN_PRIORITY` | 0,3 | no |

Consecuencia: con `MAXIMUM` o `OXYGEN_PRIORITY` la doble cuenta **no se ve en el número**, pero **quién fija la
coordenada lo sigue decidiendo una cantidad contada dos veces**. Por eso la compuerta de §6.4 no mira la regla: una
regla no es una garantía de no duplicar, sólo de no sumar.

### 6.6 Las tres opciones de dueño, con su coste, y la decisión **no tomada**

| opción | qué dice | qué cuesta (medido en la investigación previa) |
|---|---|---|
| **K1** la reserva (L4) la posee | la rampa sólo ve la extracción que la compensación no cubrió | con la reserva neutra de 1,0 —la del perfil GI-común— el techo **es** la extracción normal y la rampa se apaga del todo: 0,000000 en los 301 minutos de las dos hemorragias |
| **K2** la rampa (L3b) la posee | la reserva pasa a ser función del gradiente (R2 `DIFFUSION_FLOOR`) | la reserva deja de ser una propiedad del paciente; R2 y la rampa leen la **misma** constante (la PO₂ capilar crítica), así que componerlas es el gradiente dos veces |
| **K3** ninguna la posee | cada capa se queda sólo con su coordenada propia | la rampa pierde el flujo, la hemoglobina y la demanda, y cae a 0,000000 en ACS y en las dos hemorragias |
| ~~K0~~ | las dos como cargas independientes | **es la doble cuenta** |

**No se elige aquí, y no por prudencia: las tres no difieren en implementación sino en qué se afirma del paciente** —si
la compensación por extracción protege o no la presión parcial tisular. Es `MECH-D1` y exige decisión docente.

---

## 7 · Las decisiones que la matriz abre, y que aquí NO se toman

| id | pregunta | opciones | coste medido |
|---|---|---|---|
| **MECH-D1** | ¿Qué capa posee la coordenada compartida `demanda / entrega`? | K1 · K2 · K3 (K0 rechazada) | §6.6. Bloquea el resto de la línea cerebral |
| **MECH-D2** | El módulo de enfermedad del asma no cambia nada observable. ¿Su mecánica transmite, o la eficiencia mecánica es allí una observación declarada? | A declarar el enlace hipoventilación → oxigenación · B declararla observación · C exponer la PaCO₂ en la capa derivada | A son **dos** campos y no uno (el cociente respiratorio, que es la compuerta maestra, y la fracción que la escala), ninguna evidencia del repositorio los identifica, y enciende la misma cadena en el opioide, que ya la recorre entera. **B no cuesta nada ejecutable** y deja una familia migrada sin ninguna consecuencia. C cambia el contrato de lectura del núcleo y mueve su digesto |
| **MECH-D3** | Seis de los diecisiete acoplamientos no disparan en ninguna corrida certificada. ¿Se conservan declarados sin ejercicio o se retiran? | A conservarlos y declararlo · B retirarlos | **A no cuesta nada ejecutable**. B edita `clinical_core/`, mueve su digesto y obliga a re-certificar el linaje y a re-sincronizar las concesiones vivas |
| **MECH-D4** | Dos familias ejercen una vía que ninguna orden suya puede mover. ¿Observación, o hueco de entrega que certificar? | A declararlas de observación · B certificar el mapeo de entrega | **A no cuesta nada ejecutable** y deja al residente observando un mecanismo sobre el que no puede actuar. B es ingeniería sobre fisiología que en parte ya existe (el edema tiene `DecongestiveTreatment` y tres testigos, ninguno elegido), amplía lo que la sombra ejerce y, en el asma, no hay escritor de la obstrucción al que llegar |

`MECH-D2` y `MECH-D4` **se solapan** con `FAM-D2` y `FAM-D4` de la consolidación y no las sustituyen: añaden el coste
que la medición nueva descubrió (dos campos y no uno; y que en el asma el hueco no es de lector sino de escritor). La
contradicción se señala y no se resuelve en silencio.

Deuda registrada: **`TD-200`** (el módulo de enfermedad del asma es inerte en el núcleo común) y **`TD-199`** (dos
familias ejercen vías que ninguna orden mapeada puede mover). Filas propuestas para el Decision File:
`FD-MECH-01` a `FD-MECH-06`.

---

## 8 · Verificación

Corrida en el worktree `phase-3-mechanism-matrix`, desde `3046e22`. La máquina estaba compartida con otras líneas, de
modo que los tiempos de pared no son los de un equipo en reposo.

| qué | resultado |
|---|---|
| `test_mechanism_matrix.py` **con** la vista previa de certificación | **37 pasan** (18,5 s) |
| el mismo archivo **sin** la vista previa | **37 se saltan** (el portón de linaje, evaluado en la corrida) |
| `test_shadow_core_isolation.py` + el guardia de módulos raíz de `test_phase3_tone_review_records.py` | **9 pasan** — los dos archivos nuevos empiezan por `test_` y esos guardias los excluyen; **no** se declaró ningún módulo raíz nuevo |
| `python3 run_regressions.py` | **PASS: 56 / 56 activas**; 10 retiradas (conservadas, no corridas) |
| coste de la medición completa | ~350 corridas de 60 minutos del núcleo; **19 s** con la memorización de las lecturas puras (**146 s** sin ella, el mismo resultado) |

Línea de órdenes:

```
MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5 python3 -m pytest -q -p no:cacheprovider \
    -p test_core_certification_preview test_mechanism_matrix.py
```

Un defecto **de la propia medida** se encontró y se reparó antes de publicar: la primera versión de la guarda «el
arnés sólo lee» prohibía toda llamada llamada `open`, y `ShadowPhysiologyRunner.open(...)` **no es E/S**. Ahora separa
la llamada a la función incorporada (`ast.Name`) de la llamada a un método con ese nombre (`ast.Attribute`), y una
aserción comprueba que el arnés sí llama a la segunda, para que la prueba no pase por estar vacía. Es la misma clase de
defecto que la consolidación ya había registrado en su propio docstring.

---

## 9 · Lo que esta medición NO hace

Sin fisiología nueva. Sin parámetro elegido ni calibrado. Sin dueño de la coordenada compartida escogido
(`CHOSEN_SHARED_COORDINATE_OWNER`, `CHOSEN_REVERSIBLE_RULE` y `APPROVED_MAGNITUDE` son `None`, y una prueba lo fija).
Sin tocar `clinical_core/`, el lector (`family_parser.py`, `active_order_context.py`), los baselines, `validation/`
ni ningún registro sellado de `docs/revision/`. Sin ampliar ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en
`False`. Sin cambiar la puntuación ni lo que ve el residente. Sin iniciar el piloto, que sigue pospuesto. Sin IA: la
medición es determinista y el arnés no importa ningún proveedor. Las copias de perfil de la ablación son **copias
locales de prueba** por `dataclasses.replace`, y una prueba comprueba que los seis perfiles publicados son idénticos
antes y después de la barrida: son **controles, nunca candidatos**.

**Lo que NO está probado aquí**: que adoptar cualquiera de las cuatro decisiones sea clínicamente correcto; que la
trayectoria resultante de cualquiera de ellas sea válida; que las vías con `ACTIVATED_WITH_NO_DEMONSTRATED_CONTRIBUTION`
deban encenderse (puede ser correcto que una familia observe sin transmitir); y que la contribución demostrada en el
horizonte de 60 minutos lo esté en otro. **Una contribución no demostrada no es una contribución ausente: es una
contribución que esta medición no demuestra**, exactamente como una oportunidad de observación no demuestra
desempeño.
