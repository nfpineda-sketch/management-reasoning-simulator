# Fase 3 · La compuerta general de fuente única, la participación causal y las coordenadas compartidas (medición del 2026-12-22)

**Estado: medición. Ninguna magnitud elegida, ningún dueño de coordenada escogido, ningún testigo elegido, ningún
registro sellado tocado.** Rama `phase-3-shared-coordinates`, desde `0d92024`
(`phase-2-amendment-5-common-mechanisms`). Arnés: `test_shared_coordinates_analysis.py`. Pruebas:
`test_shared_coordinates.py` (**34**, todas en verde con la vista previa de certificación; **34 saltadas** sin ella,
por el portón de linaje).

Encargo (decisión docente del 2026-12-21): *«Continúa con MECH-D1 y las decisiones pendientes sobre las coordenadas
fisiológicas compartidas. Preserva una única fuente de verdad para cada mecanismo, evita el doble conteo y demuestra
la participación causal de las vías mediante intervenciones y contrapruebas.»*

**Qué es y qué no es.** Todo corre **fuera de** `clinical_core/`, por los mismos adaptadores certificados que usa la
sombra, y **sólo lee**. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, nada cambia lo que ve el residente, ninguna
pantalla importa el arnés, nada se persiste y no hay IA. Donde hay que decidir, la decisión se **nombra** (§7) y no se
toma.

**Qué se reutiliza y no se vuelve a derivar.** La columna 3 (ablación) y la columna 4 (la orden que mueve la vía) de
`docs/PHASE3_MECHANISM_MATRIX.md`, con el **mismo** valor neutro que aquella barrida aceptó para cada compuerta; la
identidad `E_puntos = AV × required_extraction × (s/b)` y los costes de K1/K2/K3, citados de
`docs/PHASE3_DIFFUSIVE_VS_RESERVE.md`; y la matriz de activación de `docs/PHASE3_FAMILY_CONSOLIDATION.md`. Lo nuevo
son la **gráfica de lectura** (§2), las **dos lecturas de alcance** (§3), la **compuerta general con sus tres
controles** (§4), la **contraprueba 2×2** (§6) y los expedientes de decisión (§7).

---

## 0 · La respuesta, en cinco frases

**Hoy ningún mecanismo común tiene más de una fuente de verdad: cero de 182 rutas medidas.** Se midió par por par
—cantidad del estado contra coordenada escrita— en las diez corridas certificadas, moviendo **una sola** cantidad y
volviendo a integrar el mismo minuto. En ninguna de las diez hay un par con dos fuentes.

**Y la compuerta que lo dice falla cuando debe.** Con un segundo escritor que lee **la misma** cantidad, cuenta 2 y
rechaza; con un segundo escritor que lee una cantidad **distinta**, la coordenada pasa a tener dos escritores y sigue
pasando. No cuenta escritores: cuenta cantidades que llegan dos veces.

**Hallazgo material: la carga ácida metabólica no cuelga del débito `D`.** Mover **sólo** `D` no la mueve en ninguna
de las seis familias; mover el lado de la entrega mueve las dos. Es un **segundo lector directo** del mismo déficit
del mismo minuto, y la §6.4 de la matriz la describe dentro de «la cadena de la deuda (L4 → D → lactato / carga ácida
/ FR / FC)». Lo que impide que la misma cantidad llegue dos veces a la frecuencia respiratoria **no es** esa
compuerta —que da 1 igual en las dos cuentas— sino una **regla de reemplazo** dentro de `derive` que ninguna prueba
publicada fijaba. Aquí queda fijada.

**La participación causal está demostrada en 17 de 26 pares, y en 10 con una ablación aislada.** Ninguna orden de las
seis familias llega al residente por **una sola** vía común: en los 26 pares, la ablación de una vía **cambia** el
efecto observable de la orden y nunca lo **borra**. Y una vía que una orden mueve puede no tener contribución
demostrada: `L ← lung_water_clearance` en ACS la mueve la reperfusión y su ablación no cambia un bit.

**MECH-D1, MECH-D2, MECH-D3, MECH-D4 y la nueva COORD-D1 quedan abiertas y preparadas, no decididas.** Las tres
opciones de MECH-D1 llevan ahora qué afirma cada una **sobre el paciente**, qué se vería distinto en una trayectoria
real y qué queda afectado —incluidos los **92 registros sellados** de `docs/revision/` que nombran la hemorragia
digestiva—.

---

## 1 · Qué se mide, y por qué la compuerta anterior no bastaba

La compuerta publicada en la matriz (§6.4) mide **una** coordenada —la razón `demanda / entrega` que comparten la
reserva de extracción (L4) y la rampa difusiva (L3b)— y cuenta sus caminos **a mano**, porque conoce de antemano a
sus dos pretendientes. El encargo pide lo otro: que **cada** mecanismo común tenga una fuente de verdad única
comprobada. Eso exige una compuerta que no sepa de antemano quién escribe qué, y por eso aquí **no hay ninguna lista
de vías**: una prueba comprueba que los nombres `oxygen_debt`, `lung_water_clearance`, `acid_base` y
`lactate_kinetics` no aparecen en el cuerpo de la gráfica de lectura.

| qué | cómo se mide |
|---|---|
| **las cantidades perturbables** | introspección de `CoreState` y `AuxiliaryState`: **12** canales numéricos y **12** coordenadas auxiliares, **24** en total. `R` (el ritmo) y `minute` quedan fuera: no son cantidades que se puedan mover en una unidad |
| **quién lee qué, dentro del minuto** | se mueve **una sola** cantidad de un estado real y se vuelve a integrar **ese mismo minuto** con `integration.step`. Toda escritura cuyo importe cambie es un **lector directo**, con su procedencia |
| **qué coordenada alcanza lo observable** | dos lecturas, y las dos se declaran: dentro del minuto (se vuelve a derivar) y a lo largo del horizonte (se integra el resto desde el estado movido) |
| **la compuerta** | por cada par (cantidad, coordenada), cuántas **fuentes distintas** la escriben y responden a mover sólo esa cantidad. Límite **uno** |
| **la participación causal** | la intervención (columna 4, reutilizada) emparejada con la **contraprueba**: cuatro corridas y la comparación de las dos **diferencias** |

### 1.1 La escalera de perturbación, y por qué un rechazo no es un cero

`1,5 ×` sobre un valor no nulo, `1/1,5 ×` si el núcleo rechaza el primero —muchas coordenadas comunes están acotadas
en [0, 1] y subirlas un 50 % las saca del dominio—, y aditiva (`+1,0`, `+0,5`, `+0,1`, `−0,1`) sobre un cero, donde
multiplicar no perturba nada. **Una cantidad que el núcleo rechaza en todos sus valores queda registrada como
rechazada, nunca como «no se mueve»**, y una que el perfil no declara queda como `NOT_DECLARED_BY_THIS_PROFILE`: es
la misma disciplina que `NO_ABLATION_THE_CORE_ACCEPTS` de la matriz. Hoy las dos coordenadas de las enmiendas
—`systemic_encephalopathy_burden` (Enmienda 2) y `vasoconstrictor_support` (Enmienda 3)— son `None` en los seis
perfiles comprometidos y quedan declaradas como no declaradas, no como inertes.

### 1.2 V y Hb no son cantidades independientes, y hacía falta descubrirlo

El núcleo **rechaza** mover `V` o `Hb` solas: su identidad de sangre (`V = κ·C + outside_v`, `Hb = composición +
outside_hb`, P2I-2T) las liga al libro de la sangre, y un estado que no la cumple no existe. El propio núcleo publica
el canal de sonda —`outside_v` / `outside_hb`, literalmente «V movida por sondas y cotas declaradas, fuera del estado
de sangre»— y la perturbación va por ahí, conservando la identidad. **Que haga falta es parte del hallazgo**: `V` y
`Hb` son una coordenada con su libro, no dos números sueltos. Una prueba comprueba las dos mitades: que el núcleo
rechaza la perturbación ingenua y acepta la del canal de sonda.

---

## 2 · La gráfica de lectura: quién lee qué, dentro del minuto

Dentro del minuto, y no a lo largo del horizonte, es lo que separa dos caminos **paralelos** de una misma cadena **en
serie**. El lactato se produce del `D` del minuto **anterior** y por eso no aparece al mover `D` en el mismo minuto;
la carga ácida y el débito sí aparecen **juntos** al mover el lado de la entrega, porque los dos leen el déficit del
mismo minuto.

Un ejemplo completo, `gi_bleed_57m`, 61 minutos sondeados, 24 cantidades:

| cantidad movida | coordenada que responde | fuente |
|---|---|---|
| `P` | `D` · `aux.sympathetic_drive` | `oxygen_debt` · `sympathetic_drive` |
| `T` | `D` · `aux.sympathetic_drive` | `oxygen_debt` · `sympathetic_drive` |
| `V` (por el canal de sonda) | `D` · `aux.sympathetic_drive` | `oxygen_debt` · `sympathetic_drive` |
| `hb` (por el canal de sonda) | `D` · `aux.sympathetic_drive` | `oxygen_debt` · `sympathetic_drive` |
| `fio2` | `D` · `aux.sympathetic_drive` | `oxygen_debt` · `sympathetic_drive` |
| `D` | `aux.lactate_excess_mmol_l` · `aux.sympathetic_drive` | `lactate_kinetics` · `sympathetic_drive` |
| `L` | `L` | `lung_water_clearance` |
| `lactate_excess_mmol_l` | `aux.lactate_excess_mmol_l` | `lactate_kinetics` |
| `oxygen_demand` | `aux.oxygen_demand` | `oxygen_demand` |
| `sympathetic_drive` | `aux.sympathetic_drive` | `sympathetic_drive` |

Cada celda tiene **una** fuente. Eso es lo que la compuerta cuenta.

---

## 3 · Las dos lecturas de alcance, y el caso que las obliga

| coordenada | dentro del minuto | a lo largo del horizonte |
|---|---|---|
| `D` (el débito de oxígeno) | **ningún** campo observable | **sí**, por el lactato del minuto siguiente |
| `P`, `T`, `V` | presión, PAM, relleno capilar (y en GI la consciencia, por la escalera de PAS) | sí |
| `aux.sympathetic_drive` | frecuencia del pulso y del monitor | sí |
| `aux.metabolic_acid_burden` | frecuencia respiratoria (donde el perfil la declara) | sí |
| `aux.mechanics_efficiency` | ninguno **en el asma, donde sí se prueba** | **ninguno** |
| `aux.mechanics_efficiency` | en ACS, edema y embolia el núcleo **no acepta ninguna perturbación** de ella | — |

Medida **sólo** dentro del minuto, la deuda de oxígeno se declararía inerte. Por eso las dos lecturas se publican
juntas, y una prueba fija que el veredicto de alcance no cambia midiéndolo desde otro minuto (30 contra 10): el
minuto de la sonda se declara y no se elige por su resultado.

Agregado sobre las diez corridas:

| clase | cuántas | cuáles |
|---|---|---|
| alcanzan lo observable **dentro del minuto** | 10 | `G`, `P`, `T`, `V`, `W`, `fio2`, `aux.central_availability`, `aux.lactate_excess_mmol_l`, `aux.metabolic_acid_burden`, `aux.sympathetic_drive` |
| **sólo** a lo largo del horizonte | 4 | `D`, `L`, `hb`, `aux.oxygen_demand` |
| declaradas y no alcanzan **nada** observable en ninguna familia | 8 | `N`, `glucose`, `k`, `aux.collapse_burden`, `aux.mechanics_efficiency`, `aux.respiratory_distress`, `aux.systemic_stress`, `aux.vasodilatory_burden` |
| ningún perfil comprometido las declara | 2 | `aux.systemic_encephalopathy_burden`, `aux.vasoconstrictor_support` |
| el núcleo no acepta **ninguna** perturbación de ellas en alguna familia | 1 | `aux.mechanics_efficiency` (en ACS, edema y embolia) |

**Un rechazo nunca se lee como inercia.** `aux.mechanics_efficiency` está acotada y el núcleo rechaza moverla —ni
`1,5 ×` ni `1/1,5 ×` sobreviven a la lectura— en los tres perfiles que no declaran el candidato de mecánica. Queda
como `NO_PERTURBATION_THE_CORE_ACCEPTS_FOR_THIS_COORDINATE`, con los valores que falló y por qué. En el asma, en
cambio, **sí** se prueba, y ahí «no alcanza ningún campo observable» es una medición y no un hueco: es la misma
coordenada de `TD-200`. La primera versión de esta página lo hacía mal y contaba los cuatro rechazos como «no alcanza
nada»; el defecto de la propia medida se reparó antes de publicar y una prueba lo fija
(`test_shared_coordinates::test_e1b`).

---

## 4 · LA COMPUERTA GENERAL, y sus tres controles

### 4.1 El veredicto, sobre los perfiles publicados

| corrida | rutas contadas | máximo de fuentes por par | coordenadas que alcanzan lo observable |
|---|---|---|---|
| `acs/acs_70f_left_main` | 31 | **1** | 11 |
| `asthma/asthma_49m` | 13 | **1** | 10 |
| `asthma/asthma_24f` | 13 | **1** | 10 |
| `gi_bleed/gi_bleed_57m` | 16 | **1** | 9 |
| `gi_bleed/gi_bleed_72f` | 16 | **1** | 9 |
| `opioid/opioid_35m` | 14 | **1** | 9 |
| `opioid/opioid_67f` | 14 | **1** | 9 |
| `pulmonary_edema/pulmonary_edema_58m` | 14 | **1** | 11 |
| `pulmonary_embolism/pulmonary_embolism_61m` | 35 | **1** | 13 |
| `pulmonary_embolism/pulmonary_embolism_33f` | 16 | **1** | 11 |
| **total** | **182** | **1** | — |

Veredicto: `EVERY_COMMON_MECHANISM_REACHES_THE_OBSERVABLE_THROUGH_ONE_SOURCE_OF_TRUTH`. **Mecanismos con más de una
fuente de verdad hoy: 0.** El límite es **uno, no cero**, igual que en la compuerta de la coordenada compartida: que
una cantidad llegue al residente por un camino **es** la fuente de verdad.

### 4.2 Control negativo: la compuerta falla cuando debe

Un **escritor de prueba** —definido en el archivo de pruebas, nunca en el núcleo, que el propio núcleo clasifica como
no clínico por el módulo que lo define (`integration._is_a_probe`, la regla publicada en P2J-1)— escribe `D` a partir
de `P`, que es **la misma** cantidad que el acoplamiento del núcleo de `D` lee.

| | medido |
|---|---|
| fuentes que escriben `D` al mover `P` | `oxygen_debt` **y** `control-negative-second-reader` |
| veredicto | `A_COMMON_MECHANISM_REACHES_THE_OBSERVABLE_THROUGH_MORE_THAN_ONE_SOURCE_OF_TRUTH` → **falla** |

Y falla **por la cuenta**, no por una lista: el escritor de control no está nombrado en ninguna parte de la compuerta.

### 4.3 Control de discriminación sintético: una segunda fuente independiente se admite

El **mismo** escritor de prueba, cambiando **sólo** la cantidad que lee: `glucose`, que ningún escritor del núcleo de
`D` lee.

| | medido |
|---|---|
| fuentes que escriben `D` al mover `P` | `oxygen_debt` |
| fuentes que escriben `D` al mover `glucose` | `control-independent-second-source` |
| veredicto | `EVERY_COMMON_MECHANISM_REACHES_THE_OBSERVABLE_THROUGH_ONE_SOURCE_OF_TRUTH` → **pasa** |

La coordenada pasa a tener **dos** escritores y la compuerta pasa igual. Es lo que la hace compuerta y no
prohibición. Los dos controles corren por el **mismo** `gate_from` que la medición publicada, y una prueba lo fija
contando las llamadas: si no fuera el mismo camino de código, no serían controles de esta compuerta.

### 4.4 Control de discriminación sobre datos publicados: tres coordenadas ya tienen dos escritores

Es el control más fuerte de los tres, porque corre sobre lo que ya está publicado y no sobre un escritor inventado.

| coordenada | escritores | a qué cantidad responde cada uno | la compuerta la condena |
|---|---|---|---|
| `acs` / `L` | `acs-congestion` · `lung_water_clearance` | **`P`** · **`L`** | **no** — discriminada por diferencia medida |
| `pulmonary_edema` / `L` | `edema-congestion` · `lung_water_clearance` | ninguna perturbable · `L` | **no**, pero la sonda no los separa |
| `gi_bleed` / `V` | `gi_haemorrhage` · `plasma_refill` | ninguna perturbable · ninguna perturbable | **no**, pero la sonda no los separa |

En ACS la compuerta demuestra lo que hay que demostrar: los dos escritores de `L` llevan cantidades **distintas** —un
término de generación desde la precarga y uno de aclaramiento desde la propia `L`—, así que dos escritores no son dos
fuentes de verdad. En las otras dos, la compuerta **no las condena** y **tampoco demuestra** que lleven cantidades
distintas: sus escritores no responden a ninguna cantidad perturbable, porque la hemorragia escribe por su propio
calendario y el relleno de plasma por el libro de la sangre, al que esta sonda no llega sin romper la identidad. Es
una limitación declarada, no un aprobado (`TD-216`).

---

## 5 · HALLAZGO MATERIAL · la carga ácida no cuelga del débito, y lo que de verdad impide la doble cuenta

### 5.1 Lo medido

| familia | mover sólo `D` mueve el lactato | mover sólo `D` mueve la carga ácida |
|---|---|---|
| `acs`, `asthma`, `gi_bleed`, `opioid`, `pulmonary_edema`, `pulmonary_embolism` | **sí**, en las seis | **no**, en ninguna |

El núcleo produce **dos** cuentas metabólicas del **mismo** déficit del **mismo** minuto, y lo hace en dos funciones
distintas: `_oxygen_debt` escribe `D` y `_acid_burden` escribe `aux.metabolic_acid_burden`, y **las dos** llaman a
`effective_oxygen_deficit` con la demanda y la entrega del minuto. La carga ácida no es una consecuencia de `D`: es un
**segundo lector directo** de la coordenada compartida.

La §6.4 de `docs/PHASE3_MECHANISM_MATRIX.md` la describe dentro de «la **cadena de la deuda** (L4 → `D` → lactato /
carga ácida / FR / FC)». **Esa descripción es inexacta en ese eslabón**, y se nombra aquí en vez de repararse en
silencio: el registro de la matriz es la medición del 2026-12-21 y no se reescribe (`TD-215`).

### 5.2 Y lo que de verdad impide que la misma cantidad llegue dos veces al residente

| familia | fisiología ácido-base declarada | el lactato mueve la FR | la carga ácida mueve la FR | cuentas que llegan a la FR |
|---|---|---|---|---|
| `acs` | sí | no | **sí** | **1** |
| `asthma` | sí | no | **sí** | **1** |
| `opioid` | sí | no | **sí** | **1** |
| `pulmonary_edema` | sí | no | **sí** | **1** |
| `pulmonary_embolism` | sí | no | **sí** | **1** |
| `gi_bleed` | **no** | **sí** | no | **1** |

Exactamente **una** cuenta metabólica llega a la frecuencia respiratoria en cada familia, nunca dos y nunca cero.
Quien lo garantiza es una **regla de reemplazo** explícita dentro de `derive` —*«la fisiología candidata reemplaza la
FR de P2K-1: el impulso lee sólo la carga ácida (sin lactato y sin W)»*— y **no** la compuerta de la coordenada
compartida, que da `paths = 1` tanto en `gi_bleed` (cuenta del lactato) como en `acs` (cuenta del ácido) porque mira
una sola cosa: que el perfil declare la ganancia de deuda. Una prueba fija las dos mitades. **Ninguna prueba publicada
fijaba esa regla de reemplazo**; desde esta medición la fija `test_shared_coordinates.test_f1`.

Es la misma clase de garantía que la Enmienda 2 ya había hecho explícita en la consciencia —*«las escaleras directas
de PAS y SpO₂ son duplicativas y ya no alcanzan la consciencia»*—. El núcleo tiene **dos** reglas de fuente única
escritas a mano, en la FR y en la consciencia, y hasta hoy ninguna estaba medida.

### 5.3 Qué costaría «repararlo»

| qué | coste |
|---|---|
| describir correctamente el eslabón y fijar la regla de reemplazo con una prueba | **nada ejecutable**: es lo que hace este registro. El registro de la matriz conserva su redacción y gana una corrección nombrada |
| que la compuerta cuente por **campo observable** en vez de por **coordenada** | reclasificaría cinco familias como 2 caminos (el déficit alcanza el lactato por `D` y la FR por el ácido) y exigiría decidir si una causa con dos signos es una fuente o dos. Es `COORD-D1`, y **ninguna medición puede decidirlo** |
| que la compuerta de §6.4 mire la regla de reemplazo | tocaría `test_mechanism_matrix_analysis.py`, que es de otra línea en curso, y duplicaría una lectura que ya existe aquí. **No se hizo** |

---

## 6 · PARTICIPACIÓN CAUSAL: la intervención Y la contraprueba

### 6.1 Por qué la contraprueba compara la diferencia y no la trayectoria

El encargo pide la contraprueba «mostrando que el efecto observable desaparece». Medido: una orden de la hemorragia
digestiva mueve **cinco** vías comunes a la vez, así que exigir que la trayectoria con la orden vuelva a ser la de sin
la orden al ablacionar **una** de las cinco es una prueba que ninguna vía podría pasar. Lo que sí distingue es si la
**diferencia** que la orden hace cambia cuando la vía no está. Cuatro corridas por par —base sin orden, base con
orden, ablacionada sin orden, ablacionada con orden— y se comparan las dos diferencias, campo a campo y minuto a
minuto. Una prueba comprueba que la firma de la diferencia **no es vacua**: si devolviera siempre lo mismo, todas las
contrapruebas pasarían por estar vacías.

### 6.2 Los 26 pares

| clase | cuántos |
|---|---|
| **participación causal demostrada** por intervención **y** contraprueba | **17** |
| &nbsp;&nbsp;· de ellos, con una ablación **aislada** (compuerta específica de esa vía, o su propio escritor) | **10** |
| &nbsp;&nbsp;· de ellos, **sólo por una compuerta compartida** (mueve también otras vías: no se afirma aislada) | **7** |
| la ablación **borra** el efecto observable entero de la orden | **0** |
| la ablación deja el efecto de la orden **idéntico** | **0** |
| la vía dispara y **ninguna orden de su familia la mueve** | **8** |
| la vía dispara, una orden la mueve y **su ablación no cambia nada observable** | **1** |

Las 10 demostradas con ablación aislada, con la compuerta que la columna 3 ya había identificado:

| vía | familia | compuerta de la ablación | órdenes cuyo efecto cambia |
|---|---|---|---|
| `aux.lactate_excess_mmol_l ← lactate_kinetics` | `acs` | `debt_to_lactate_gain` | `(reperfusion_at)`, `oxygen` |
| `aux.lactate_excess_mmol_l ← lactate_kinetics` | `gi_bleed` | `debt_to_lactate_gain` | `(endoscopy_at)`, `blood`, `fluid`, `oxygen`, `ppi` |
| `aux.lactate_excess_mmol_l ← lactate_kinetics` | `pulmonary_embolism` | `debt_to_lactate_gain` | `oxygen` |
| `aux.metabolic_acid_burden ← acid_base` | `acs` | `acid_clearance_tau_min` | `(reperfusion_at)`, `oxygen` |
| `aux.metabolic_acid_burden ← acid_base` | `pulmonary_embolism` | `acid_clearance_tau_min` | `oxygen` |
| `aux.sympathetic_drive ← sympathetic_drive` | `acs` | `acute_deficit_to_sympathetic_gain` | `(reperfusion_at)`, `oxygen` |
| `aux.sympathetic_drive ← sympathetic_drive` | `gi_bleed` | `debt_to_sympathetic_gain` | `(endoscopy_at)`, `blood`, `fluid`, `oxygen`, `ppi` |
| `aux.sympathetic_drive ← sympathetic_drive` | `pulmonary_edema` | `hypoxaemia_threshold_spo2` | `oxygen` |
| `aux.sympathetic_drive ← sympathetic_drive` | `pulmonary_embolism` | `acute_deficit_to_sympathetic_gain` | `oxygen` |
| `aux.central_availability ← central_availability` | `opioid` | **su propio escritor** (`disease_module:p2u1-opioid`) | `naloxone` |

La última es la ablación que el encargo **nombra literalmente**, y es la única posible para una coordenada auxiliar
que el núcleo compone de sumas: no hay campo del perfil que apague una suma. La columna 3 ya la había usado para
clasificar esa vía; aquí se usa además para la contraprueba.

Las 7 que sólo se demuestran por una compuerta compartida —`D ← oxygen_debt` en ACS, GI y embolia; `T ←
vascular_tone` en ACS y embolia; `V ← plasma_refill` y `hb ← blood_composition` en GI— cambian el efecto de la orden,
pero la compuerta que lo consigue (`afterload_sensitivity`, `plasma_refill_capacity_ml`) mueve también otras vías:
**el cambio no se puede atribuir a esa vía sola** y el veredicto lo dice en su propio nombre.

### 6.3 Las dos asimetrías que el emparejamiento descubre

**Ninguna orden llega al residente por una sola vía común.** En los 26 pares la ablación nunca borra el efecto
entero. La razón está medida: el oxígeno mueve la SpO₂ por la capa derivada **sin pasar por ninguna vía común** —lo
que la matriz ya había medido en el asma—, y las órdenes de la hemorragia digestiva mueven cinco vías a la vez. No es
un fallo del modelo: es que «la orden actúa por esta vía» y «la orden actúa **sólo** por esta vía» son dos
afirmaciones distintas, y la segunda hoy es falsa en las seis familias.

**Una vía que una orden mueve puede no tener contribución demostrada.** `L ← lung_water_clearance` en ACS: la
reperfusión la mueve y **ninguna** ablación que cambie lo que escribe mueve un bit de la trayectoria observable. Esta
lectura es otra que la de la matriz y llega a lo mismo; una prueba comprueba que no se contradicen.

Y, por el otro lado, **8 vías disparan sin que ninguna orden de su familia las mueva** —entre ellas
`aux.mechanics_efficiency` en el asma y `L ← lung_water_clearance` y `G ← lung_water_gas_exchange` en el edema—: ahí
la contraprueba **ni se plantea**, y eso se dice en vez de darlo por demostrado o por refutado.

---

## 7 · Las decisiones, preparadas para decidir y **NO** decididas

### 7.1 `MECH-D1` — qué capa posee la coordenada compartida `demanda / entrega`

Lo que faltaba para que una persona docente pueda decidirla no eran los costes —§6.6 de la matriz ya los tenía— sino
**qué afirma cada opción sobre el paciente**. Las tres no difieren en implementación: difieren en si la compensación
por extracción **protege o no** la presión parcial tisular.

| opción | qué afirma **del paciente** | qué se vería distinto en una trayectoria real | qué cuesta (citado) |
|---|---|---|---|
| **K1** la reserva (L4) la posee | la compensación por extracción **sí** protege la presión parcial tisular: mientras la reserva alcance, el gradiente no es una carga | en una reanimación de hemorragia digestiva la carga cerebral candidata sería 0 mientras la reserva alcance, y con la reserva neutra de 1,0 del perfil GI-común eso es **nunca** | 0,000000 en los 301 minutos de las dos hemorragias |
| **K2** la rampa (L3b) la posee | la reserva **no** es una propiedad del paciente sino una función de su saturación del minuto | la reserva —y con ella el umbral del déficit, `D`, el lactato y la FR— se movería **dentro del encuentro** al desaturar y al volver a subir, en toda familia migrada y no sólo en la cerebral | R2 `DIFFUSION_FLOOR` y la rampa leen la **misma** constante: componerlas es el gradiente dos veces |
| **K3** ninguna la posee | la presión parcial tisular y la deuda de entrega son dos cosas **sin relación declarada** | en los cuatro pacientes `CRITICAL` la carga caería de 1,000000 a 0,000000: la lectura desaparecería justo en los más graves | la rampa pierde el flujo, la hemoglobina y la demanda |
| ~~K0~~ | las dos como cargas independientes | — | **es la doble cuenta** |

**Lo que las tres comparten, y es nuevo:** ninguna cambia hoy **una sola cifra** de la trayectoria observable, porque
la rampa difusiva es una lectura candidata que **nada ejecutable lee**. Lo que cambian es qué se afirmaría del
paciente el día que se enchufe. Decidirla ahora no mueve ninguna pantalla; no decidirla bloquea el resto de la línea
cerebral.

**Qué queda afectado**, medido: la hemorragia digestiva es la **única** familia donde las dos capas llevan la
coordenada a la vez, y de ella cuelgan la autoridad viva de desarrollo de presión, sus concesiones publicadas y
**92 de los 142 registros sellados** de `docs/revision/` que nombran `gi_bleed`. El censo cuenta y **sólo lee**: un
registro que no nombra la familia no puede depender de su fisiología; uno que la nombra **puede**, y es donde habría
que mirar.

**Recomendación, con su evidencia, y la fila sigue abierta.** Los datos **no** obligan a ninguna de las tres: las tres
son consistentes con todo lo medido, porque la lectura que distinguen no alcanza hoy a ningún consumidor. Lo que los
datos sí dicen es cuál es la **pregunta clínica** que hay que contestar primero, y es la del bloque B del registro
anterior: *¿un paciente compensado tiene o no tiene una carga cerebral?* `pulmonary_edema` recorre esa región entera
—déficit 0,0 y gradiente hasta 0,109048— y es la **única** donde las dos capas dicen cosas distintas. Contestada esa,
K1 y K3 quedan decididas por construcción; K2 sigue necesitando la decisión aparte sobre R2. **Estado: decisión
pendiente.**

### 7.2 Las otras cuatro

| id | pregunta | qué añade esta medición | solape que se **señala** y no se resuelve |
|---|---|---|---|
| **MECH-D2** | El módulo de enfermedad del asma no cambia nada observable. ¿Su mecánica transmite, o la eficiencia mecánica es allí una observación declarada? | `aux.mechanics_efficiency` no alcanza **ningún** campo observable en **ninguna** de las dos lecturas de alcance, ni dentro del minuto ni a lo largo del horizonte, **en la familia donde se puede probar** (el asma); en ACS, edema y embolia el núcleo no acepta ninguna perturbación de ella y ahí la medición **no dice nada**. 26 registros sellados nombran `asthma` | `FAM-D2` y `FD-MECH-03`; el coste de dos campos y no uno se **cita** de la matriz |
| **MECH-D3** | Seis de los diecisiete acoplamientos no disparan en ninguna corrida. ¿Se conservan declarados o se retiran? | la compuerta general los cuenta como **0** caminos, no como 1: un acoplamiento que no dispara no es fuente de verdad de nada, y retirarlo **no quita ningún camino** | `FD-MECH-02` |
| **MECH-D4** | Dos familias ejercen una vía que ninguna orden suya puede mover. ¿Observación, o hueco de entrega que certificar? | la participación causal las clasifica como `NO_ORDER_OF_THE_FAMILY_MOVES_THIS_PATHWAY`: la contraprueba **ni se puede plantear**, porque no hay intervención que emparejar con la ablación. 23 registros sellados nombran `pulmonary_edema` | `FAM-D4` y `FD-MECH-05` |
| **COORD-D1** *(nueva)* | La carga ácida es un segundo lector directo del mismo déficit y lo que impide la doble cuenta en la FR es una regla de reemplazo de `derive`. ¿Se declara esa regla como la garantía de fuente única que de hecho es, o se la deja como detalle de implementación? | 5 familias en la cuenta del ácido, 1 en la del lactato, 0 donde el ácido cuelgue del débito. **Encender la fisiología ácido-base en la hemorragia digestiva (`FAM-D3`, opción A) cambia de cuenta la FR de la única familia con autoridad viva de desarrollo**: hoy la mueve el lactato y pasaría a moverla la carga ácida. Eso **no estaba** en el coste publicado de `FAM-D3` | `FAM-D3` y `FD-MECH-06` |

---

## 8 · Verificación

Corrida en el worktree `phase-3-shared-coordinates`, desde `0d92024`. La máquina estaba compartida con otras tres
líneas, de modo que los tiempos de pared no son los de un equipo en reposo.

| qué | resultado |
|---|---|
| `test_shared_coordinates.py` **con** la vista previa de certificación | **34 pasan** (de 33,3 s a 53,5 s según la carga de la máquina, que estaba compartida) |
| el mismo archivo **sin** la vista previa | **34 se saltan** (1,5 s; el portón de linaje, evaluado en la corrida) |
| `test_mechanism_matrix.py` **con** la vista previa, para comprobar que su arnés se reutiliza y no se tocó | **37 pasan** (40,3 s) |
| `test_shadow_core_isolation.py` (aislamiento y módulos raíz) | **8 pasan** |
| `test_phase3_tone_review_records.py` | **17 pasan** |
| `python3 run_regressions.py` | **PASS: 56 / 56 activas**; 10 retiradas (conservadas, no corridas) |
| coste de la medición completa | ~400 corridas del núcleo y ~14.000 pasos de minuto, con las lecturas memorizadas |

Línea de órdenes:

```
MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5 python3 -m pytest -q -p no:cacheprovider \
    -p test_core_certification_preview test_shared_coordinates.py
```

**Un defecto de la propia medida, encontrado y reparado antes de publicar.** La primera versión de esta página
importaba el portón de linaje **sólo** en su alcance de función, como hacen otras veinticuatro de la Fase 3. Una
fixture de módulo se prepara **antes** que una autouse de función, así que sin la vista previa la página se saltaba
igual pero **después** de pagar la medición entera: **38,0 s para saltar las pruebas de esta página**, frente a **1,5 s** importando
además `lineage_gate_module`. El mismo defecto sigue vivo en seis páginas de la Fase 3 y queda registrado sin reparar
(`TD-217`), porque tres de ellas pertenecen a líneas en curso.

---

## 9 · Lo que esta medición NO hace, y lo que NO queda demostrado

Sin fisiología nueva. Sin parámetro elegido ni calibrado. Sin dueño de coordenada escogido
(`CHOSEN_SHARED_COORDINATE_OWNER`, `CHOSEN_COORDINATE_OWNER` y `APPROVED_MAGNITUDE` son `None`, y una prueba lo fija).
Sin tocar `clinical_core/`, el lector (`family_parser.py`, `active_order_context.py`), los baselines, `validation/`
ni ningún registro sellado de `docs/revision/` —que se **leen** para contar nombres y nada más—. Sin abrir la
Enmienda 6 ni modificar la 5, que sigue `CANDIDATE`. Sin ampliar ninguna autoridad:
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. Sin cambiar la puntuación ni lo que ve el residente. Sin iniciar el
piloto. Sin IA: la medición es determinista y el arnés no importa ningún proveedor, comprobado por AST junto con que
no escribe ningún archivo.

**Lo que NO está demostrado aquí:**

- **que los dos escritores de `V` en la hemorragia digestiva y los dos de `L` en el edema lleven cantidades
  distintas.** La compuerta no los condena y **tampoco** los discrimina: ninguno de los dos responde a una cantidad
  perturbable, porque el libro de la sangre y el calendario de la hemorragia quedan fuera del alcance de esta sonda
  (`TD-216`);
- **que «una fuente de verdad por coordenada» sea la unidad correcta.** Bajo una unidad por **campo observable**, el
  déficit alcanzaría al residente por dos caminos en cinco familias (el lactato por `D` y la FR por el ácido).
  Ninguna medición decide entre las dos unidades: es `COORD-D1`;
- **que las seis vías que no disparan no tengan fuente duplicada.** No disparan en ninguna de las diez corridas
  certificadas, de modo que la compuerta no tiene nada que contar en ellas: su silencio no es un aprobado;
- **que una contribución no demostrada sea una contribución ausente.** Es una contribución que esta medición no
  demuestra, exactamente como una oportunidad de observación no demuestra desempeño;
- **que adoptar cualquiera de las cinco decisiones sea clínicamente correcto**, ni que la trayectoria resultante de
  cualquiera de ellas sea válida;
- **que `aux.mechanics_efficiency` sea inerte fuera del asma.** En ACS, edema y embolia el núcleo no acepta
  **ninguna** perturbación de ella: ahí no está medida, ni a favor ni en contra;
- **que la compuerta cubra un horizonte distinto de 60 minutos**, ni perturbaciones distintas de la escalera
  declarada: una vía que sólo respondiera a una perturbación mayor o menor no aparecería;
- **cualquier validación humana**: ninguna persona docente ha revisado nada de esto.
