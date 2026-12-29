# La séptima familia clínica: por qué no la hay, y qué ocupa su lugar

Responde al apartado 4 del mandato de continuidad —«expansión de familias clínicas… 6 las siguientes según
dependencias»— con el **mismo instrumento** con que se eligió la sexta (`phase5_families/sixth_census.py`), aplicado
con las seis ya migradas. La respuesta sale de la medición y no de una preferencia: **por ese criterio no hay
séptima familia**. Lo que queda en su lugar es una pregunta distinta, medible y ya medida.

Nada de este ciclo toca `clinical_core/`, el lector, las concesiones, las instantáneas ni ningún registro sellado.
No elige ninguna magnitud, no abre ninguna enmienda y no amplía ninguna autoridad.

---

## 1. La regla, aplicada con seis migradas

`phase5_families/seventh_census.py` reutiliza la regla de `sixth_census.RULE` sin reescribirla y cambia sólo dos
entradas: qué cuenta como ya migrada (seis en vez de cinco) y qué acoplamientos comunes siguen sin estreno.

Las seis migradas se **derivan** de `sixth_census` (`MIGRATED = sc.MIGRATED + (sc.CHOSEN,)`), de modo que las dos
listas no pueden discrepar sin que una prueba lo diga.

| Lo que quedaba sin estreno | Quién lo estrenó | Dónde está medido |
|---|---|---|
| `vasodilatory_burden` | la quinta familia (anafilaxia) | `sixth_census.PREMIERED_BY_THE_FIFTH` |
| `oxygen_demand`, `respiratory_distress`, `systemic_stress` | la sexta (infección febril) | `test_phase5_sixth_family.py` serie B, sobre `febrile_infection.the_premiere` |
| **`collapse`, `preload_congestion`** | **nadie** | este ciclo |

El descuento se comprueba en los dos sentidos: un nombre que el núcleo ya no declare, y un nombre reclamado como
estrenado que no estuviera pendiente, se **dicen** en vez de arrastrarse. Los dos controles dan vacío.

### Las doce familias del banco, clasificadas

| Motivo | Familias |
|---|---|
| `YA_MIGRADA` | `gi_bleed`, `opioid`, `hypoglycemia`, `pulmonary_edema`, `anaphylaxis`, `pneumonia` |
| `LA_COMPUERTA_DE_LA_SECUENCIA_UNICA_LA_RECHAZA` | `acs`, `pulmonary_embolism`, `renal_colic` |
| `NO_ESTRENA_NINGUN_MECANISMO_COMUN` | `asthma`, `bradycardia`, `trauma` |

**Cero candidatas.** `asthma` y `trauma` eran las dos que seguían en pie tras la sexta, y las dos alimentaban
únicamente `respiratory_distress`, que la sexta ya estrenó.

El control negativo de la regla: con las cinco de entonces **sí** elegía, y eligió `pneumonia`. Sin ese control,
«cero candidatas» no distinguiría una regla que mide de una regla que nunca elige.

### Por qué los dos que quedan no son familias

Los dos acoplamientos sin estreno no tienen entrada de familia, y el censo anterior ya decía por qué:

- **`collapse`** no es una entrada: es la consecuencia terminal de un gasto críticamente bajo sostenido (P2E-3).
  Hacerlo disparar es llevar a un paciente del banco hasta ahí, **no** migrar una familia.
- **`preload_congestion`** tampoco: su entrada es el cruce de un volumen administrado con una bomba sin reserva
  (KD-S4), y lo deciden el perfil de la bomba y la orden de volumen, no un valor autorizado del caso.

---

## 2. Hasta dónde llega hoy la congestión por precarga

Esto es lo que ocupa el lugar de la séptima familia, y es una medición con paciente concreto.

**El paciente no se elige:** `acs_70f_left_main` es el **único** de los diez casos anclables del banco cuya reserva
de bomba no es plena (0,5), y la congestión por precarga necesita exactamente eso — una bomba con reserva plena
nunca congestiona por precarga sola (`clinical_core.derived.congestion_rate`). Los otros nueve tienen reserva 1,0.

Llega con la bomba en 1,0 y el llenado en 0,50; la rodilla de la congestión está en **0,85** y la ganancia en 0,05.

### Los tres escenarios

| Escenario | ¿Congestiona? | Volumen mínimo que suma agua pulmonar | Agua pulmonar |
|---|---|---|---|
| El paciente **con sus escritores** | **no, a ningún volumen** | — (medido hasta 20 000 mL) | **0,136314 invariable**, igual con 0 mL que con 20 L |
| El mismo **sin el dueño del agua pulmonar** (control negativo) | **sí** | **12 000 mL** (10 000 mL en rejilla fina, L = 0,0031) | 0 → 0,609 a 20 L |
| La **sonda sintética** que el núcleo ya publica (`acs_migration.fluid`) | sí | **6 000 mL** | 0 → 0,664 a 12 L |

### Las dos barreras, y cuál manda

Son dos, independientes, y el control negativo es lo que las separa:

1. **El dueño del agua pulmonar.** El escritor de la enfermedad de esta paciente, `disease_module:acs-congestion`,
   declara `lung_water_authority = True`. Por la regla P2O-3 del núcleo —un escritor de familia que posee el agua
   pulmonar **reemplaza** el acoplamiento común para toda la corrida, nunca los dos— el acoplamiento queda apagado.
   Consecuencia: en la única paciente que podría congestionarse, **veinte litros de cristaloide dejan su agua
   pulmonar exactamente igual que cero**.
2. **La rodilla.** Quitado ese escritor, el acoplamiento sí actúa, pero el llenado de esta paciente sólo llega a
   0,8184 con 8 litros, por debajo de la rodilla de 0,85: hacen falta ~10–12 litros para cruzarla.

**Hasta 4 000 mL los dos escenarios son indistinguibles** —misma posición de llenado, ninguna escritura— y de ahí
saldría la conclusión equivocada de que la causa es sólo la rodilla. Hay que llevar el control a volúmenes altos
para que diga cuál manda. Una prueba fija precisamente eso (`test_b4`).

### Lo que esto significa, y lo que no

Significa que **ninguna familia del banco ejerce hoy la congestión por precarga con volúmenes clínicamente
plausibles**, y que en el único paciente donde sería clínicamente relevante hay además un cortocircuito de diseño.
No significa que la física del núcleo esté mal escrita: `congestion_rate` hace exactamente lo que su documentación
dice. Lo que está sin decidir es su **escala** —la rodilla, la ganancia— y si la regla «nunca los dos» debe dejar
que el volumen administrado sume agua pulmonar incluso cuando la enfermedad ya la escribe.

Las dos son **decisiones clínicas** y están en el registro de decisiones pendientes. Este ciclo no toca ninguna.

---

## 2bis. El otro acoplamiento sin estreno: el colapso

No hace falta correr una trayectoria, y ésa es la respuesta. P2E-3 deja la regla del colapso **apagada** (`None`)
salvo que un perfil la declare, y el núcleo exige que quien la declare declare **las dos** magnitudes a la vez —el
umbral de gasto y el límite de carga— o falla cerrado.

| Qué | Medido |
|---|---|
| El perfil por omisión | `collapse_output_threshold = None`, `collapse_burden_limit = None` |
| Casos anclables del banco | 10 |
| Casos que declaran la regla | **0** |

Así que **no hay paciente al que llevar hasta el colapso sin elegir antes esas dos cifras**, y el núcleo dice
expresamente que no fija ningún umbral clínico. Elegirlas es una **decisión clínica**, no una configuración.

El control positivo de esa razón está medido y no supuesto: con una sola de las dos magnitudes el núcleo rechaza el
perfil (`CoreInvariantError`), y con las dos lo acepta. Es decir, lo que falta es **elegirlas**, no que no se pueda.

Y si se encendiera: el estado de colapso del núcleo común **es sólo estado fisiológico y no termina un encuentro**.
Lo fija el charter, no esta capa.

---

## 3. Un defecto de medición, declarado y no corregido

La sonda de volumen que el núcleo publica para la migración de ACS cierra con una clave llamada
`congestion_visible`, y lo que compara es `L_con >= L_sin`. En la sonda tal como está publicada **los dos valen
0,0**, así que la comparación se cumple **por empate**: la clave dice «congestión visible: sí» de una congestión que
no ocurrió, y diría lo mismo en cualquier mundo donde nunca ocurra.

| Qué | Valor medido |
|---|---|
| `L_without` | 0,0 |
| `L_with` | 0,0 |
| `congestion_visible` | `True` |
| ¿hubo congestión? | **no** |

Está en `clinical_core/acs_migration.py::fluid`, se publica en `acs_migration_report` y queda escrita en el registro
sellado `docs/revision/P2N2_acs_migration.json`.

**No se corrige aquí, y es a propósito.** `clinical_core/` está cubierto por el digesto del núcleo certificado
(`PHASE2_AMENDMENT_5`, `4cf26c7d…` sobre 150 fuentes) y el registro es sellado: un registro generado es inmutable y
una representación nueva sería un registro sucesor (FD-RECORD-01). Se declara con la cifra que lo demuestra, y la
reparación es una decisión fuera de esta capa. Queda como `TD-466`.

---

## 4. Qué quedó implementado y qué está probado

| Qué | Dónde | Estado |
|---|---|---|
| La regla de la séptima, con seis migradas | `phase5_families/seventh_census.py` | implementado y probado |
| El censo de reserva de bomba del banco | `seventh_census.pump_reserve_census` | implementado y probado |
| El alcance de `preload_congestion` en tres escenarios | `seventh_census.preload_reach` | implementado y probado |
| El alcance del colapso y por qué no dispara | `seventh_census.collapse_reach` | implementado y probado |
| El defecto de `congestion_visible` | `seventh_census.congestion_visible_is_a_tautology` | declarado y probado |
| La escala de la congestión | — | **decisión clínica, no tomada** |
| La regla «nunca los dos» frente al volumen administrado | — | **decisión clínica, no tomada** |
| Las dos magnitudes del colapso | — | **decisión clínica, no tomada** |

**Pruebas:** `test_phase5_seventh_census.py`, **14 aprobadas**, cuatro series (A la regla, B el alcance de la
congestión, C el defecto de medición, D el colapso), con control negativo en A4, B3 y B4, control positivo del
propio detector de escrituras en C2 y control positivo del rechazo del núcleo en D2.

**Fronteras:** ningún módulo de este ciclo escribe nada —comprobado por árbol sintáctico y no por texto, con su
control positivo—, ninguno edita `clinical_core/` y el censo de módulos raíz sigue en **351**.

---

## ⚠ Corrección del 2026-12-29 · el motivo publicado de esta conclusión quedó falso

**La conclusión no se debilita: se refuerza. Lo que quedó falso es su razón.**

Este documento y `TD-466`–`TD-468` concluyeron que la congestión por precarga alcanza a **un** paciente,
`acs_70f_left_main`, «el único con reserva de bomba 0,5». **Medido hoy sobre la rama publicada:**

| medición | resultado |
|---|---|
| `pump_reserve` de los seis casos de ACS en `committed_default` | **1.0 los seis**, `acs_70f_left_main` incluido |
| pacientes con adaptador en las seis familias | **15** |
| de ésos, con reserva de bomba **reducida** (`< 1.0`) | **0** |

**De dónde venía el 0,5.** No del banco, sino de la **referencia fija de la Fase 2** (`clinical_core/acs_reference`).
`TD-597` (2026-12-29) hizo que el adaptador lea el **arribo del banco**, y el banco no declara una reserva
reducida en ningún caso con adaptador. Así que hoy el acoplamiento de congestión por precarga **no alcanza a un
paciente: alcanza a cero**, y está implementado **sin estrenar**.

**Qué queda abierto a decisión docente.** Si algún caso del banco **debe** declarar una reserva de bomba reducida.
Hasta que se decida, la frase «el único con reserva de bomba 0,5» de las secciones anteriores **no describe el
estado actual**; se conserva donde está, sin reescribirla, porque era verdadera cuando se midió.

**Las cifras originales no se tocaron.** Esta corrección se añade; no sustituye nada.
