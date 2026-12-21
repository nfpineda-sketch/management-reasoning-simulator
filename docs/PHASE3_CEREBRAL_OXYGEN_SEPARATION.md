# FD-A5-04 · la disponibilidad cerebral de oxígeno, separada en capas y medida

**Estado: candidato de desarrollo medido. Ninguna magnitud elegida, ninguna regla adoptada, ningún corte del núcleo
movido.** `test_core_cerebral_oxygen.py` · `test_phase3_cerebral_oxygen.py` (20 pruebas, 20 en verde). No se editó
`clinical_core/`, ni el lector, ni ningún registro sellado. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

Encargo: mandato docente del 2026-12-21, punto 2. Hallazgo investigado: FD-A5-04.

## 1. El hallazgo, reproducido exacto, y su margen

Al paciente del arribo neutro que llega con FiO₂ 1,0 se le retira el oxígeno:

| magnitud | valor |
|---|---|
| SpO₂ | 97,0 → **73,3** |
| entrega relativa al arribo | **0,755670** |
| corte `delivery_normal` del testigo central | 0,75 |
| **margen** | **0,005670** |
| carga de consciencia | **0,000000** → nivel 0 |

**El hallazgo depende del testigo**, y eso no estaba dicho: con la misma región de la Enmienda 2,

| testigo | `delivery_normal` | carga |
|---|---|---|
| LOW | 0,70 | 0,00000 |
| CENTER_REFERENCE | 0,75 | 0,00000 |
| **HIGH** | **0,80** | **0,17732** |

FD-A5-04 se midió en el central. En el alto la carga no es cero (sigue por debajo del primer corte de categoría, 0,25,
así que el nivel observable sigue siendo 0).

**Este paciente llega con `arrival_delivery_ratio` = 1,0**, así que sus dos referencias coinciden: FD-A5-04 **no** es
un problema de normalización. Lo de la normalización es otro hallazgo, el de la §3.

## 2. La raíz: el núcleo se contradice sobre el mismo estado

Dos lecturas del mismo oxígeno, en el mismo núcleo, sobre el **mismo** estado:

| lectura | valor | llega a la consciencia |
|---|---|---|
| `systemic_consciousness.delivery_failure(relative_delivery)` | **0,000000** | **sí** |
| `derived.acute_deficit_signal` (oferta contra demanda) | **0,244330** | no |

La primera lee una **razón sin demanda** (entrega de ahora contra entrega de llegada); la segunda lee **oferta contra
demanda**. `clinical_core/encephalopathy.py` (P2L-2) ya las tenía separadas, y tenía además una señal propia de
hipoxemia con esta nota escrita en el código: «el déficit sistémico con su reserva de extracción **se pierde la
hipoxemia cerebral**». La Enmienda 2 redujo esas seis señales a una. **FD-A5-04 es esa reducción, no un umbral.**

## 3. ¿La normalización al arribo oculta déficits preexistentes? Sí, y son 47 minutos

Los dos casos de hemorragia declaran `arrival_delivery_ratio` = **0,85**: llegan con el 85 % de **su propia** entrega
normal. `systemic_consciousness.relative_delivery` cancela ese factor —literalmente `(arrival × delivery_rel) /
arrival`—, así que la coordenada de la consciencia vale **1,0 exacto** en ese estado.

Medido sobre la trayectoria real (`gi_bleed_57m`, rescate tardío al minuto 120, 301 minutos), el primer minuto en que
la rampa deja de valer cero:

| testigo | referida al arribo | referida al basal | **retraso** |
|---|---|---|---|
| LOW | 106 | 60 | **46 min** |
| CENTER_REFERENCE | **87** | **40** | **47 min** |
| HIGH | 69 | 20 | **49 min** |

El retraso existe en los tres testigos y siempre en el mismo sentido. **Leer el índice absoluto no es una corrección**
—los límites de la región se declararon sobre la coordenada relativa al arribo— sino la medida de cuánto depende el
resultado de haber elegido esa coordenada.

Las tres referencias temporales, con los campos que el núcleo ya declara y quién las lee:

| referencia | campos | ¿la lee la consciencia? |
|---|---|---|
| **basal fisiológico** | `arrival_delivery_ratio` 0,85 · `metabolic_demand_baseline` 1,0 · `reference_preload_fraction` 0,7 · `arrival_oxygen_debt` 120 · `arrival_lactate_excess` 3,4 | **no** |
| **arribo** | `spo2` 97 · `hb` 6,7 · `preload_fraction` 0,35 · `consciousness_level` 0 | **sí, sólo ésta** |
| **curso** | `V`, `hb`, `fio2`, `P`, `T`, `D`, `aux` | sí, relativo al arribo |

Dos déficits basales más, declarados por el caso y que **ningún mecanismo lee**: el paciente llega en la posición de
llenado 0,35 contra una referencia euvolémica de 0,70, y llega con **120 índice-minutos de deuda** ya acumulados antes
del encuentro.

## 4. Las aproximaciones del cálculo de entrega: cuáles son materiales

| aproximación | veredicto | número |
|---|---|---|
| producto de tres cocientes `(Q/Q_a)(Hb/Hb_a)(SpO₂/SpO₂_a)` | **NO es una aproximación** | el contenido ligado es proporcional a Hb × SaO₂: el cociente **es** el producto, exacto a 1e-12 |
| **oxígeno disuelto omitido** | **MATERIAL** | ver abajo |
| **SpO₂ leída como SaO₂** | **MATERIAL** | sobreestima la entrega en 0,0309 (sesgo 3 pt) / 0,0619 (6 pt) |
| **el arribo como denominador** | **MATERIAL** | §3: 47 minutos |
| **sin coordenada cerebral** | **MATERIAL** | §5 |
| meseta de la ODC no identificada | **limita esta medición** | el núcleo ya lo declara (`ODC_PLATEAU_IDENTIFIABILITY_DEBT`) |

**Oxígeno disuelto**, con la ODC del propio núcleo (Severinghaus) y las dos constantes físicas (Hüfner 1,34;
solubilidad 0,0031), sobre el escenario de FD-A5-04:

| PaO₂ supuesta al arribo | entrega relativa | error del núcleo | parte disuelta al arribo |
|---|---|---|---|
| **CORE_LATENT** (90,6: lo que la ODC devuelve con SpO₂ 97) | 0,750321 | +0,005349 | 1,63 % |
| CLINICAL_LOW (300) | 0,722996 | +0,032674 | 5,22 % |
| CLINICAL_CENTER_REFERENCE (500) | 0,698697 | +0,056973 | 8,40 % |
| CLINICAL_HIGH (600) | **0,687150** | **+0,068520** | 9,92 % |

**Ninguna de las cuatro está elegida.** La primera es la internamente consistente; las otras tres son las de un
paciente realmente con FiO₂ 1,0, que el núcleo **no puede expresar** porque su SpO₂ ya está en la meseta. Con las
tres clínicas la entrega cae por debajo de 0,75 y la rampa central deja de valer cero **sin mover el corte**: el error
de la aproximación es del tamaño del hallazgo. Es el escenario donde la omisión pesa más, porque la FiO₂ alta es
exactamente donde el oxígeno disuelto cuenta.

Y el sesgo de medición, que el núcleo supone nulo: con el testigo central (3 puntos) la entrega real ya está por
debajo de 0,75 mientras la medida sigue en 0,755670.

## 5. Las siete capas, y lo que cada una aporta que ninguna otra aporta

| capa | de dónde sale | estado |
|---|---|---|
| L1 entrega sistémica | `derived._perfusion` → `delivery_rel`; `effective_delivery` para el basal | núcleo certificado |
| L2 distribución regional | `test_core_regional_perfusion.fraction` (W4) | candidato, no promovido |
| L3 disponibilidad cerebral | este módulo: autorregulación sobre `derive().map` × contenido | **candidato nuevo** |
| L4 capacidad compensatoria | `oxygen_extraction_reserve`, `effective_oxygen_deficit` | **en el núcleo y neutra** |
| L5 demanda metabólica | `oxygen_demand` sobre `metabolic_demand_baseline` | **en el núcleo y no ejercitada** |
| L6 duración de la agresión | `encephalopathy.burden_after` + deuda `D` + deuda de llegada | núcleo certificado |
| L7 manifestación observable | `systemic_consciousness.category_index`, una vez y al final | núcleo certificado |

**L4 y L5 existen y están quietas.** En los cinco minutos muestreados de la trayectoria real: reserva de extracción
**1,0** en todos (y el núcleo dice de ese 1 que es «el modelo previo a P2I-2P conservado como omisión neutra, **no un
valor fisiológico**»: con reserva 1 la entrega normal y la crítica coinciden y **no hay capacidad compensatoria
modelada**), y demanda **sin moverse de su basal** en ninguno. El déficit del minuto 120 contra la demanda es del
**43,8 %** leído contra el basal, frente al 33,9 % que la coordenada del arribo deja ver.

## 6. La disponibilidad cerebral no es la entrega sistémica escalada

Al minuto 120 de la hemorragia (PAM 43,8 · Hb 6,6 · flujo 0,67):

| | valor |
|---|---|
| flujo cerebral dependiente de la presión | 0,729749 |
| contenido arterial relativo | 0,986250 |
| **disponibilidad cerebral** | **0,719715** |
| entrega sistémica relativa al arribo | 0,660665 |
| **desacople** | **+0,059050** |

La autorregulación la **sostiene** por encima de la entrega sistémica mientras la PAM aguanta, y la hunde por debajo
cuando no. Son dos cosas distintas, y por eso son dos capas.

## 7. Un resultado que no se tapó: la entrega convectiva **no** es monótona en la saturación

Sobre el paciente neutro (PAM 90, Hb 13, flujo 1,0), desaturar **SUBE** la disponibilidad cerebral convectiva:

| SpO₂ | 97,0 | 88,0 | 80,0 | **73,3** | 65,0 | 60,0 |
|---|---|---|---|---|---|---|
| convectiva | 1,0000 | 1,0145 | 1,1193 | **1,1214** | 1,0729 | 1,0265 |
| difusiva (extremo capilar) | 0,0000 | 0,2914 | 0,5004 | **0,6552** | 0,8330 | 0,9370 |

La subida máxima es **+0,072948** y ocurre con **las tres** reglas de reserva vasodilatadora. **No es un defecto de las
reglas: es una propiedad verdadera de la entrega convectiva.** Con la PAM en el plató, la vasodilatación hipóxica
(1,49462) supera la caída de contenido (0,750321). Es decir: **el daño de una hipoxemia aislada no viaja por el flujo
de contenido, sino por el gradiente difusivo de presión parcial.** Ningún corte de la rampa de entrega arregla eso.

Las tres reglas de reserva, sobre el paciente **en shock** (donde sí se separan):

| regla | peor subida | monótona |
|---|---|---|
| `PRODUCT` (reservas independientes) | **+0,051693** | no |
| `GRADED_SHARED_RESERVE` | +0,029551 | no |
| `EXHAUSTED_BELOW_LIMIT` | **0,000000** | **sí** |

Ninguna elegida (`CHOSEN_RESERVE_RULE is None`).

## 8. Por qué hacen falta dos lecturas difusivas, y no una

La variante **arterial** depende sólo de la saturación, de modo que la misma SpO₂ da la misma carga en dos pacientes
distintos: **eso es exactamente la relación automática SpO₂ → categoría que el mandato prohíbe**. La variante de
**extremo capilar** descuenta la extracción que la demanda obliga, y esa extracción depende del flujo, de la
hemoglobina y de la demanda.

La misma SpO₂ 73,3 en dos pacientes:

| paciente | variante | convectiva | difusiva | carga | **nivel** |
|---|---|---|---|---|---|
| neutro (Hb 13,0 · flujo 1,00 · PAM 90,0) | arterial | 0,000000 | 0,605657 | 0,605657 | 2 |
| GI m120 (Hb 6,6 · flujo 0,67 · PAM 43,8) | arterial | 0,079909 | **0,605657** | 0,605657 | **2** |
| neutro | **extremo capilar** | 0,000000 | **0,655189** | 0,655189 | **2** |
| GI m120 | **extremo capilar** | 0,079909 | **1,000000** | 1,000000 | **3** |

Y el detalle del extremo capilar, anclado al **basal** del paciente y no al arribo —lee 0 en su propio basal por
construcción, no por un corte elegido—:

| estado | SaO₂ | extracción (pt) | ScO₂ | PcO₂ | déficit |
|---|---|---|---|---|---|
| neutro, SpO₂ 97 | 97,0 | 25,00 | 72,00 | 37,91 (= su basal) | **0,000000** |
| neutro, SpO₂ 73,3 | 73,3 | 25,00 | 48,30 | 26,18 | 0,655189 |
| **GI m120, SpO₂ 97** | 97,0 | **44,52** | 52,48 | 27,88 | **0,560233** |
| GI m120, SpO₂ 73,3 | 73,3 | 44,52 | 28,78 | 18,79 | 1,000000 |

**La variante de extremo capilar ve al paciente en shock sin desaturarlo** (0,560233 con SpO₂ 97), que es justo lo que
la arterial no puede hacer. Y es monótona no decreciente al desaturar en los dos pacientes.

## 9. El hallazgo se resuelve sin tocar ningún corte

Con la parte convectiva **en cero** y los cortes de la Enmienda 2 **intactos**:

| regla de composición | carga cerebral | nivel observable |
|---|---|---|
| `CONVECTIVE_ONLY` (lo que el núcleo hace hoy) | 0,000000 | **0** |
| `BOTH_REQUIRED` (conjunción) | 0,000000 | **0** |
| `WORST_OF_BOTH` (el `max` que la Enmienda 2 ya usa) | **0,655189** | **2** |

**Lo que cambia el resultado es qué se lee, no dónde está el corte.** Ninguna regla elegida
(`CHOSEN_COMPOSITION_RULE is None`).

## 10. La atribución logarítmica: exacta, y aun así sin identificar el mecanismo

El factor de flujo es a su vez un producto **exacto** de cuatro factores, así que el mismo reparto se puede hacer
dentro de él. Al minuto 120 de la hemorragia: bomba 1,0 · ritmo 1,0 · poscarga 1,0 · **precarga 0,670177**, de modo
que el déficit de flujo es **100 % precarga** —medido, no supuesto—. Y aun así el candidato se niega a llamarlo una
causa demostrada, por dos medidas:

1. **Equifinalidad.** Una pérdida de 200 mL deja `output_rel` = **0,728751**. La bomba que reproduce **exactamente** ese
   mismo gasto es **P = 0,728751**: misma entrega (0,728751 en las dos), mismo reparto logarítmico, **tratamiento
   opuesto** (volumen contra inotrópico).
2. **El factor «precarga» no es sólo volumen.** La bomba escala la curva de precarga
   (`pump_preload_coupling` = 1,0): con V = −245,2 fijo, `preload_rel` va de 0,657894 (P = 1,0) a 0,691167 (P = 0,70).

Y el tono es un **tercer** mecanismo del mismo factor, con el signo cruzado: T = 1,5 baja el gasto a **0,869565**
mientras **sube** la presión a **1,304348**. Una caída de entrega puede venir de vasoconstricción con la presión
subiendo.

## 11. Lo que esto NO hace

Ninguna magnitud elegida ni calibrada: `CHOSEN_WITNESS`, `APPROVED_MAGNITUDE`, `CHOSEN_RESERVE_RULE`,
`CHOSEN_COMPOSITION_RULE` y `CHOSEN_DIFFUSIVE_VARIANT` son todos `None`. Ningún corte del núcleo movido. Ninguna
autoridad ampliada. No se editó `clinical_core/`, ni el lector, ni ningún registro sellado. Nada de esto escribe el
`consciousness_level` de nadie ni aparece en ninguna pantalla. Sin validación clínica y sin despliegue a residentes.

**Regiones nuevas declaradas, todas con testigos y ninguna elegida:** límite inferior de autorregulación (50 / 60 /
70 mmHg), ganancia de vasodilatación hipóxica (1,3 / 1,7 / 2,1), PaO₂ del arribo para el oxígeno disuelto (latente /
300 / 500 / 600), sesgo de medición de SpO₂ (0 / 3 / 6 puntos), diferencia arterio-venosa basal (20 / 25 / 30 puntos)
y PO₂ capilar crítica (15 / 20 / 25 mmHg).

## 12. Decisiones clínicas que quedan abiertas

1. **Qué coordenada lee la consciencia**: relativa al arribo (hoy) o relativa al basal del paciente. Mueve el inicio
   del deterioro **47 minutos** en la trayectoria real.
2. **Si la lectura difusiva entra**, y con qué regla de composición: `WORST_OF_BOTH` resuelve FD-A5-04 y lleva el nivel
   de 0 a 2; `BOTH_REQUIRED` y `CONVECTIVE_ONLY` lo dejan en 0.
3. **Cuál variante difusiva**: la arterial es un mapa automático de SpO₂ a categoría; la de extremo capilar no lo es.
4. **Si se cuenta el oxígeno disuelto**, y con qué PaO₂ de arribo: cambia la entrega entre 0,750321 y 0,687150.
5. **Si SpO₂ y SaO₂ se separan** en el modelo, y con qué sesgo.
6. **Si la reserva de extracción deja de ser 1,0** (el propio núcleo dice que 1 no es un valor fisiológico) y si alguna
   familia mueve alguna vez la demanda metabólica.
7. **Cómo se reparte la reserva vasodilatadora** entre la presión y la hipoxemia: las tres reglas se separan en el
   paciente en shock y sólo `EXHAUSTED_BELOW_LIMIT` conserva el sentido ahí.
8. **Si el déficit de llenado basal declarado** (0,35 contra 0,70) y los **120 índice-minutos de deuda de llegada**
   deben llegar a alguna lectura: hoy están declarados y ningún mecanismo los lee.

## 13. Lo que NO se midió

- Ninguna de las otras cinco familias: todo lo de arriba está medido sobre el arribo neutro sintético y sobre
  `gi_bleed_57m`. `gi_bleed_72f` **no** se recorrió.
- La **PIC** y la presión de perfusión cerebral real: `derive().map` es la aproximación que el núcleo ya usa, sin PIC.
- El **desplazamiento del límite de autorregulación** en el hipertenso crónico: ninguna de las dos familias declara
  hipertensión crónica, así que la región se recorre con el rango clásico y nada más.
- La **hipercapnia** sobre el flujo cerebral: existe como señal en P2L-2 y aquí no se tocó.
- El efecto de cualquiera de estas capas sobre la **deuda D**, el **lactato** o el **relleno capilar**: todas siguen
  leyendo la entrega global del núcleo, que no se tocó.
