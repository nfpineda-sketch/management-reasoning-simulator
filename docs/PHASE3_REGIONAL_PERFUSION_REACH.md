# W4 · Alcance del costo de distribución en las familias migradas

Rama `phase-3-regional-perfusion`, desde `281098f`. Candidato de desarrollo
`REGIONAL_DISTRIBUTION_REACH_SURVEY_V1`, **fuera de `clinical_core/`**, que sólo lee. Ninguna magnitud elegida,
calibrada ni aprobada; `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

Este documento **no repite** W4 ni Y1: están en `docs/PHASE3_COMMON_CORE_DEVELOPMENT_2026_12_20.md` (§W4 y §Y1), con
sus números y su refutación de las dos reglas que no funcionan. Aquí va sólo lo que aquéllos no midieron.

## 1 · El estado real de W4, leído del código

Seis comprobaciones de fuente o de valor, ninguna de prosa (`test_core_regional_distribution_reach.the_state_of_w4_in_the_code`,
probadas en la sección E de `test_phase3_regional_distribution_reach.py`).

| Qué | Medido | Cómo |
|---|---|---|
| La fracción nutritiva en el núcleo | **No está** | 0 apariciones de `nutritive_fraction`, `nutritive`, `regional_delivery`, `shunt_fraction`, `distribution_cost` en las fuentes de `clinical_core/` |
| La fila derivada del núcleo | **16 campos, ninguno regional** | `minute, pulse_present, rhythm, monitor_rate_bpm, pulse_rate_bpm, output_rel, pressure_rel, delivery_rel, sbp, dbp, map, spo2, respiratory_rate, crt_s, lactate, consciousness_level` |
| `peripheral_perfusion` | **Sí está, y es otra cosa** | aparece en 8 fuentes del núcleo, siempre como el **observable que el caso escribe** («impaired»), mapeado a `arrival_delivery_ratio`; no es un campo derivado |
| La deuda D | **Sigue integrando la entrega GLOBAL** | `delivery = effective_delivery(before.delivery_rel, anchors)` en `clinical_core/integration.py` |
| El relleno capilar | **Sigue leyendo el déficit de GASTO** | `crt = max(0.0, anchors.crt_s + profile.crt_per_output_deficit_s * (1.0 - output_rel))`, valor **ADOPTADO** |
| Los tres candidatos | **Código de pruebas** | 0 módulos de aplicación del repositorio los importan; los tres declaran `edits_the_core=False`, `chosen=None`, `clinically_approved=False` |

**Lo que está sólo declarado tiene nombre y clasificación.** El núcleo nombra la maldistribución regional una sola
vez, y es para dejarla fuera: la **decisión docente 6** del cierre de la Fase 2
(`clinical_core/closure_guard.DECISION_FILE_MARKS["6_maldistribution"]`) la clasifica como `FUTURE_RESEARCH_DEBT`,
junto con el relleno capilar distributivo, la heterogeneidad de extracción, el lactato distributivo y la fuga de
plasma. Promover W4 **reabre esa clasificación**: no es añadir un parámetro.

**Lo que falta**, en orden de tamaño: que algo del núcleo lea la entrega **regional** en vez de la global (hoy D lee
la global y el relleno lee el gasto); una familia distributiva que ejercite la segunda entrada de la fracción; y la
referencia euvolémica de la que habla la §3.

**Por qué W4 no es redundante con P2W-1.** La única entrada «distributiva» que el núcleo tiene hoy es la carga
vasodilatadora (`AuxiliaryState.vasodilatory_burden`), y escribe el **objetivo de tono** `T`, que entra en la presión.
Ni ella ni la respuesta compensatoria reparten el flujo entre lechos. Su lector
(`vasodilatory_burden_to_tone_gain`) está **UNSET** en los siete perfiles comprometidos y la carga vale 0 en los nueve
cursos de referencia.

## 2 · Hasta dónde alcanza el término en las familias ya migradas

Lo que W4 e Y1 midieron fue **un** caso (`gi_bleed_57m`), **un** gradiente de volumen y **un** curso con vasopresor —el
del experimento de autoridad de desarrollo de presión de GI—. Esta encuesta recorre los **nueve cursos de referencia**
que el propio núcleo publica (`clinical_core.systemic_stress.reference_courses`), con la regla de interacción de Y1,
la referencia que Y1 usó, ganancia 0,35, testigo central y base 0,25.

El término sólo puede tocar un curso que cumpla **dos** condiciones a la vez: que el tono suba por encima del de
llegada, y que el lecho esté por debajo de la referencia euvolémica. Medido curso a curso:

| Curso de referencia | Veredicto | T máx | Déficit máx | Privación regional (constante → regla) |
|---|---|---|---|---|
| `pulmonary_embolism` | **REACHED** | 1,1148 | 0,3000 | 45,41 → 45,95 (**+0,544 · +1,20 %**) |
| `acs` | NO_FILLING_DEFICIT | 1,0863 | 0,0000 | 41,47 → 41,47 (0) |
| `gi_57m` | NO_VASOCONSTRICTION | 1,0000 | 0,7448 | 59,74 → 59,74 (0) |
| `asthma_49m` | NO_VASOCONSTRICTION | 1,0000 | 0,0000 | 30,25 → 30,25 (0) |
| `pulmonary_edema` | NO_VASOCONSTRICTION | 1,0000 | 0,0000 | 31,68 → 31,68 (0) |
| `opioid_35m_opioid` | NO_VASOCONSTRICTION | 1,0000 | 0,0000 | 15,25 → 15,25 (0) |
| `opioid_67f_opioid` | NO_VASOCONSTRICTION | 1,0000 | 0,0000 | 15,25 → 15,25 (0) |
| `p2p2_hypoxaemic` | NO_VASOCONSTRICTION | 1,0000 | 0,0000 | 15,25 → 15,25 (0) |
| `p2s2_mechanics` | NO_VASOCONSTRICTION | 1,0000 | 0,0000 | 7,75 → 7,75 (0) |

Los ocho ceros son **igualdad exacta de la serie minuto a minuto**, no aproximación: si la regla tocara algo, la
prueba fallaría.

**Tres hallazgos materiales.**

1. **La hemorragia digestiva queda fuera en su propio curso de referencia** — y no por falta de llenado: su déficit es
   el **mayor** de los nueve (0,7448). Queda fuera porque **nada vasoconstriñe**: el perfil comprometido de GI tiene la
   respuesta compensatoria apagada (`deficit_to_tone_gain = 0,0`) y el curso de referencia no lleva orden. Lo que Y1
   midió es, por tanto, una propiedad **de la orden de vasopresor**, no de la familia migrada.
2. **La única familia migrada que el término alcanza es la embolia pulmonar**, y por **+1,20 %** de privación regional
   acumulada. Es el único curso cuyo tono sube por su propia respuesta compensatoria *y* cuyo lecho está por debajo de
   la referencia (llega en 0,35 y sube a 0,4164).
3. **El suelo de la fracción (0,20) no se acerca en ninguna familia.** La fracción más baja de los nueve cursos es
   0,7127, a 0,51 del suelo; y en **siete** de los nueve vale exactamente 0,75, es decir, todo el costo de distribución
   es la base y el tono no aporta nada: un recorte plano del 25 % que por construcción no distingue una familia de
   otra. (El suelo que Y1 nombra al explicar por qué la lectura absoluta no ordena es la cota de la propia privación,
   no éste.)

Y una confirmación de la refutación de Y1, ahora sobre las familias: la regla de la **suma** sí alcanza dos cursos
—GI (+30,15 %) y la embolia (+24,13 %)— precisamente porque **no exige vasoconstricción**, y por eso carga igual a
quien vasoconstriñe y a quien no. Con la referencia relativa deja de alcanzar la embolia y sólo le queda GI, que es el
único curso cuyo lecho **se vacía** durante el encuentro.

## 3 · La pregunta del llenado, y la decisión que deja abierta

Y1 contestó «¿el costo de distribución debe leer el llenado?» con un sí para el desvío y un no para el tono. Medido
sobre las familias migradas, esa respuesta **se sostiene** pero **no tiene todavía dónde aplicarse**, y aparece una
pregunta que nadie había formulado: **¿el llenado leído contra qué referencia?**

«Dónde está lleno» es una **referencia euvolémica que ningún caso declara**. Y1 la fijó en 0,5 con una razón honesta
(«sin referencia euvolémica declarada en el caso, la del perfil del núcleo»), y ese 0,5 es **exactamente la posición
de precarga de llegada de siete de los nueve cursos**: no es un número neutral, es el filo. Las dos lecturas posibles,
las dos medidas, dan respuestas distintas:

| Lectura de «lleno» | Qué familia migrada alcanza el término | Qué pasa con el resultado de Y1 (GI con vasopresor) |
|---|---|---|
| **Absoluta** · la llegada sana del núcleo (0,5). Un caso que llega por debajo llega **ya con déficit**. | `pulmonary_embolism` (+1,20 %) | ordena: 26,84 · 22,88 · 18,92 (vacío → lleno) |
| **Relativa** · la llegada del **propio caso**. El déficit es 0 al llegar, y sólo crece si el lecho se vacía. Es la convención de normalización del resto del núcleo. | **ninguna** (inerte en las nueve, bit a bit) | ordena igual, comprimido: 22,32 · 19,89 · 18,92 |

El resultado de Y1 es **robusto** a la referencia; el alcance sobre las familias migradas **no lo es**: la embolia
entra o no entra según cuál se elija. Las dos filas de la tabla están medidas en
`test_phase3_regional_distribution_reference.py`, que va aparte porque corre los cursos de GI y exige el linaje
certificado: con la referencia absoluta reproduce exactamente los números publicados de Y1, y en la posición **alta**
del gradiente —cuya llegada es 0,5, el mismo punto— las dos lecturas dan el **mismo** número, que es el control
interno de que la diferencia viene de la referencia y no de otra parte.

### Decisión docente pendiente · `REGIONAL_DISTRIBUTION_EUVOLEMIC_REFERENCE`

**Qué se decide:** contra qué llenado se lee el déficit que encarece la distribución, si es que se lee alguno.

| Opción | Qué implica | Costo |
|---|---|---|
| **A · absoluta (0,5)** | un caso que llega hipovolémico llega ya con costo de distribución | hay que **declarar la euvolemia** como propiedad clínica del caso: hoy sólo existe la posición de precarga de llegada, que es otra cosa. Rompe la convención del núcleo de normalizar todo contra la llegada. Alcanza una familia migrada, y por +1,20 % |
| **B · relativa a la llegada del caso** | el costo aparece sólo cuando el lecho se vacía durante el encuentro | conserva la convención del núcleo y **no cuesta ninguna declaración nueva**, pero deja el término **inerte en las nueve familias migradas**: se promovería fisiología que ninguna familia ejercita |
| **C · no leer el llenado** | el cortocircuito sigue siendo la constante de W4 | cero costo y cero capacidad nueva: la inversión de D5 sigue sin cerrarse en la deuda del núcleo, y lo que Y1 midió queda como medición |

**Lo que la decisión NO resuelve y sigue pendiente aparte:** que algo del núcleo lea la entrega regional (es una
enmienda del núcleo, con reversión, digesto y certificación); la ganancia de redistribución y la pendiente por
déficit, que nacerían `PROVISIONAL / UNSET`; que el relleno capilar pase a leer la perfusión periférica, lo que toca
un valor **ADOPTADO**; y la clasificación `FUTURE_RESEARCH_DEBT` de la decisión 6, que habría que reabrir.

**Recomendación de desarrollo, no clínica:** mientras no exista una familia distributiva (anafilaxia, sepsis) que
ejercite la segunda entrada, ninguna de las tres opciones compra capacidad clínica medible. Lo que esta encuesta
sugiere es que **el orden del trabajo está al revés**: la familia que ejercita el término debería venir antes que la
elección de la referencia.

## 4 · Verificación

| Corrida | Resultado |
|---|---|
| `test_phase3_regional_distribution_reach.py` (sin vista previa) | **23 pasan en 1,84 s** |
| `test_phase3_regional_distribution_reference.py` con `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5` | **3 pasan en 2,77 s** |
| `test_phase3_regional_distribution_reference.py` sin la vista previa | **3 se saltan**, que es lo correcto: la compuerta del linaje las retiene mientras la enmienda esté abierta |
| `test_phase3_regional_perfusion.py` + `test_phase3_filling_dependent_shunt.py` (W4 e Y1, con vista previa) | **24 pasan en 25,0 s**, sin cambios: este ciclo no tocó ninguno de los dos |

**Defecto previo encontrado y no reparado aquí.** `test_phase3_tone_review_records.py::test_c2` falla en `281098f`
—316 contra 317— porque `case_specification.py`, un módulo raíz añadido el 2026-12-21 en `42af943` por la línea
curricular, no está declarado en la tupla `newer` de esa prueba. Es exactamente el patrón que `TD-180` ya registró.
**No lo tocó este ciclo**: es de otra línea, que puede estar editando el mismo archivo. Los dos módulos nuevos de este
ciclo empiezan por `test_` y `application_modules()` los excluye, así que no mueven ese conteo.

## 5 · Qué no hace nada de esto

No edita `clinical_core/`, así que **el digesto del núcleo no se mueve** y los cinco sitios que lo re-sincronizan no
se tocan. No toca el lector, los baselines, `validation/` ni ningún registro sellado de `docs/revision/`. No escribe
ningún estado del núcleo (comprobado campo a campo tras correr la encuesta entera). No amplía ninguna autoridad, no
cambia nada de lo que ve el residente, no toca la puntuación y no corre en ningún runtime: ningún módulo de
aplicación importa el candidato. El piloto con residentes sigue pospuesto.
