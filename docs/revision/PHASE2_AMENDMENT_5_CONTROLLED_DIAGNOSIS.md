# Enmienda 5 · Diagnóstico controlado de las pruebas rojas (2026-12-21 / 22)

**Estado: diagnóstico en curso.** Ninguna tolerancia tocada, ningún registro sellado reescrito, ningún criterio
fisiológico cambiado. Lo que está medido lleva su cifra; lo que falta lleva «pendiente» y no una conjetura.

Encargo: «Compara cada falla utilizando el mismo commit, la misma configuración de vista previa, las mismas
versiones de dependencias, el mismo manifiesto, y ejecución individual y agrupada. Distingue regresiones del
núcleo, problemas de aislamiento entre pruebas, diferencias ambientales y defectos del ejecutor. **No atribuyas
las diferencias al entorno hasta demostrarlo sobre candidatos equivalentes.**»

---

## 1 · El método, antes que los resultados

`.claude/skills/verificar-y-entregar/scripts/comparar_falla.py` corre la MISMA prueba bajo condiciones que se
diferencian en UNA sola cosa cada vez:

| condición | qué aísla |
|---|---|
| `solo` | la prueba por sí misma, en su propio proceso |
| `solo_sin_vista` | si depende de la vista previa de certificación |
| `archivo` | la interacción entre pruebas **del mismo archivo** |
| `grupo` | la interacción **entre archivos** en el mismo proceso |
| `ejecutor_1` | el ejecutor, sin concurrencia |
| `ejecutor_n` | la concurrencia entre procesos del ejecutor |

**La primera condición en la que el veredicto cambia nombra la causa.** Si ninguna cambia, la diferencia es
ambiental, y entonces **hay que demostrarla comparando las dos huellas**, no suponerla. La huella fija commit,
árbol limpio o sucio, vista previa, versión de Python, plataforma, núcleos y un digesto de `pip freeze` con su
cuenta: nombres de variables, nunca valores. El flujo de GitHub Actions publica la suya en cada corrida focalizada
desde `3dcaeea`, para que la comparación sea una medición.

La herramienta está comprobada en las dos direcciones (11 pruebas). La que importa, `test_b3`, **fabrica a
propósito** un fallo de aislamiento entre vecinas del mismo archivo —sola pasa, con su vecina falla— y comprueba
que la tabla lo muestra: sin ese control, la herramienta podría decir «todas verdes» y mandar a culpar al entorno.

---

## 2 · El conjunto rojo, y su firma común

Son **25**, no 21: las 21 de los cinco archivos pesados más cuatro que aparecieron al repartir los guardias de
nivel 2 en diez fragmentos.

| archivo | rojas | dónde se midió |
|---|---|---|
| `test_clinical_core_tone_domain.py` | 8 | corrida focalizada `50906854426` y `50914693511`, candidato `3046e22` / `8c1ced4` |
| `test_clinical_core_systemic_stress.py` | 4 | las mismas |
| `test_clinical_core_distributive_tone.py` | 3 | las mismas |
| `test_clinical_core_opioid_migration.py` | 3 | las mismas |
| `test_clinical_core_oxygenation_link.py` | 3 | las mismas |
| `test_clinical_core_closure_guard.py` | 2 | guardias de nivel 2 `50916965029`, fragmento 7, candidato `477b856` |
| `test_clinical_core_asthma_distress_migration.py` | 1 | el mismo, fragmento 4 |
| `test_clinical_core_acid_base.py` | 1 | el mismo, fragmento 0 |

**Comparten firma.** Cada archivo pesado da la misma terna: `test_the_readiness` (el veredicto de preparación
cambia), `test_the_record_comes_from_the_frozen_package_and_is_reproduced_live`, y `test_the_non_regression` o
`test_the_pXXX_record_is_reproduced_on_its_tree`, este último con `*_record_reproduced_on_its_tree: False`.
`closure_guard` lo dice sin rodeos: «P2X-1's record no longer reproduces on its tree». `tone_domain` añade cinco
—la sonda estructural X11, la exactitud del predecesor, tres caminos de bloqueo por criterio y
`test_x12_computes_course_digests_it_never_compares`, cuyo mensaje es «aquí es donde la exactitud bit a bit se
establece de verdad»—.

Que compartan firma es una **hipótesis de causa común**, no una medición. Se comprueba, no se declara.

---

## 3 · La única falla que se reprodujo sola, y lo que enseñó

`test_clinical_core_acid_base.py::test_the_acid_base_physiology_is_off_by_default_and_declared_whole` falla
**sola, en menos de un segundo**. Por eso fue la puerta de entrada.

| condición | veredicto | cifra |
|---|---|---|
| `solo`, con vista previa, candidato `8c1ced4` | **FALLA** | 1 falla en 0,82 s |
| `solo`, con vista previa, candidato `966d50a` (anterior a la reparación de `FD-A5-14`) | **FALLA, idéntica** | 1 falla en 1,59 s |
| `solo`, con vista previa, tras la reparación de `TD-203` | **verde** | 1 pasa en 0,59 s |

**Clasificación: regresión del núcleo, previa.** No es una diferencia ambiental —falla aquí—, no es aislamiento
entre pruebas —falla sola—, no es un defecto del ejecutor —falla con `pytest` a secas—, y no la introdujo la
reparación de ayer: se reproduce igual en el commit anterior a ella. Aquella reparación fue **necesaria pero a
medias**, que es la tercera vez en este ciclo que una clase no se cierra por haber corregido una causa probable.

La causa, medida y no leída del código: la etapa oculta sus tres nombres a la vista de un árbol anterior por
**dos caminos**, y sólo uno llega a todos los lectores. Está escrita en `TD-203` y en `FD-A5-15`.

---

## 4 · Los dos archivos que pasan aquí y fallan allá

| archivo | aquí, corrido solo, mismo commit y misma vista previa | en GitHub Actions |
|---|---|---|
| `test_clinical_core_oxygenation_link.py` | **53/53 en 1094 s** | 3 fallas |
| `test_clinical_core_tone_domain.py` | **65/65 en 2961 s** | 8 fallas |

**Lo que ya está descartado**, con su medición:

- **No es que la vista previa no llegue a los obreros del ejecutor.** Medido: el banner
  `core certification preview: ACTIVE for PHASE2_AMENDMENT_5` está en el log del obrero, y el ejecutor parte
  `--pytest-extra` por espacios, así que `-p test_core_certification_preview` llega como dos argumentos.
- **No es que falten pruebas.** El manifiesto cuadra exacto en las dos: 335 esperadas, 335 vistas, 0 faltantes,
  0 duplicadas, 0 inesperadas; cero errores y cero omisiones por configuración.
- **No es el tiempo de espera.** Con 20 000 s por archivo, los cinco terminaron entre 893 y 3825 s.

**Lo que queda**, y no se decide hasta medirlo: la concurrencia entre procesos del ejecutor, las versiones de
dependencias, y la plataforma. El experimento que discrimina el primero —los cinco archivos por el ejecutor con
cuatro particiones, sobre el **mismo** candidato `8c1ced4`— está corriendo en esta máquina. Los otros dos se
deciden comparando las dos huellas, que es para lo que el flujo publica la suya.

**Pendiente, y por eso no hay aquí ninguna frase que diga «es el entorno».**

---

## 4b · La escalera de eliminación, cerrada hasta donde llega hoy (2026-12-22)

Todo sobre el **mismo** archivo `test_clinical_core_oxygenation_link.py`, el mismo candidato y la misma vista
previa. Cada fila cambia **una** cosa respecto de la anterior.

| # | condición | dónde | resultado |
|---|---|---|---|
| 1 | el archivo entero, solo, con `pytest` a secas | aquí | **53/53**, 1094 s |
| 2 | el archivo entero, por el **ejecutor**, con **cuatro particiones** y sus cuatro hermanos a la vez | aquí | **53/53**, 1261 s |
| 3 | el archivo entero, solo, con las **versiones de dependencias exactas de GitHub Actions** | aquí | **53/53**, 1238 s |
| 4 | el archivo entero, **solo en su propio fragmento** | GitHub Actions | **3 fallas**, 885 s |

Y lo mismo, fila 2 contra fila 4, en los otros archivos pesados: `distributive_tone` **72/72** aquí con
concurrencia contra **3 fallas** allá en solitario; `opioid_migration` **65/65** contra **3**;
`systemic_stress` **80/80** contra **4**.

**Lo que esto descarta, con su medición y no por descarte:**

- **La concurrencia entre procesos del ejecutor.** Va en las dos direcciones: aquí pasan **compartiendo** la máquina
  con sus hermanos, y allá fallan estando **solos**. Es el cruce, no una ausencia de evidencia.
- **El propio ejecutor.** La fila 2 lo usa y pasa.
- **Las versiones de dependencias.** La fila 3 instala las **mismas** que CI, leídas de su propio registro de
  instalación —`altair` 6.4.0, `pandas` 3.1.2, `narwhals` 2.31.0, `packaging` 26.4, `httpx` 0.29.0,
  `psycopg` 3.3.10 y las demás— y pasa. Las dos corridas comparten además versión de Python (3.11.18), de pytest
  (9.2.0), plataforma x86_64 y número de núcleos (4).
- **El tiempo de espera, las pruebas que faltan y la vista previa**, ya descartados en §4.

**Lo que NO está descartado, y es lo único que queda en pie:** algo de la **máquina o de su imagen** —la biblioteca
matemática del sistema es el candidato con nombre, porque una diferencia de último bit en una exponencial cambia un
digesto sin cambiar nada clínico— o algo del **contenido del árbol de trabajo** que los dos sitios no comparten.
Ninguna de las dos está medida todavía, y por eso aquí no hay una frase que diga cuál es.

**Lo que el arreglo de `TD-203` sí resolvió, confirmado en CI:** `test_clinical_core_acid_base.py` pasa **25/25**
allá, donde antes daba una falla. Una de veinticinco. **La hipótesis de causa común era mía y era falsa** para las
otras veinticuatro: comparten firma y no comparten causa, o al menos no esta causa.

**El paso siguiente, en marcha:** el informe de CI ya imprime el cuerpo entero del fallo, así que una corrida de un
solo archivo devuelve **qué campo** difiere. Sin ese dato, cualquier cosa que se diga de la máquina es conjetura.

---

## 4c · La biblioteca matemática, descartada también (2026-12-22)

Era mi hipótesis con mecanismo y **los datos la refutan**. La dejo escrita con el mismo detalle con que la propuse.

**Qué sostenía.** El núcleo calcula con ocho funciones trascendentes —`exp`, `expm1`, `log`, `log1p`, `log2`,
`log10`, `sqrt`, `tanh`— cuyo último bit no está obligado a coincidir entre bibliotecas matemáticas del sistema, y
los registros congelados guardan cientos de valores con doce o más decimales. Una diferencia de último bit rompería
la comparación sin mover nada clínico.

**Qué se midió.** La huella numérica —144 evaluaciones de esas ocho funciones en argumentos fijos del orden de
magnitud en que el núcleo las usa, comparadas por su representación hexadecimal, que es exacta— en las dos máquinas:

| | entorno de referencia | GitHub Actions |
|---|---|---|
| glibc | **2.39** | **2.43** |
| Python / implementación / máquina / sistema | 3.11.18 · CPython · x86_64 · Linux | iguales |
| digesto de las 144 evaluaciones | `475d87eb…` | **`475d87eb…`, el mismo** |
| evaluaciones que difieren | — | **0** |

**La conclusión, que es contra mí.** Las dos máquinas llevan versiones distintas de glibc y, aun así, las 144
evaluaciones son **idénticas bit a bit**. La biblioteca matemática **no explica** las diferencias. Es la cuarta
hipótesis descartada por medición, y la única que había llegado a tener un mecanismo con nombre.

**El límite honesto de este descarte.** La rejilla es una muestra, no el conjunto de argumentos que la fisiología
recorre: un argumento concreto fuera de ella todavía podría diferir. Lo que queda refutado es la afirmación amplia
—«las dos bibliotecas dan resultados distintos»—, no la posibilidad puntual. Esa posibilidad la cierra o la abre la
sonda de diferencias, que nombra las hojas de verdad.

**Y dos candidatos más, descartados de paso**, porque explicarían una diferencia sistemática por máquina:

- **Rutas absolutas dentro del registro.** Medido: cero cadenas con `/home`, `/tmp`, `/runner`, `/opt` o `/usr`, y
  cero cadenas que empiecen por `/`, en los dos registros.
- **`test_numeric_reference.py` en GitHub Actions**: pasa. La huella no añade rojo allá; el rojo de esa corrida
  viene del archivo del asma, que es el que se está diagnosticando.

---

### Enmienda a esta sección (2026-12-22, `TD-273`)

Lo que esta sección descartó vale **para las ocho funciones que la huella cubría entonces**: `exp`, `expm1`, `log`,
`log1p`, `log2`, `log10`, `sqrt` y `tanh`. No cubría **`atanh`**, que el núcleo llama en `target_needed`
(`asthma_distress_migration.py:188`) y en la cota de `hr_shock.py:204`, porque la prueba de cobertura intersecaba
contra una lista de trascendentes escrita a mano en la que `atanh` no figuraba. La §4f midió después que el único
tipo de magnitud fuera del redondeo de la última cifra es **`y`**, con 32 ULP, y que `y` sale justamente de
`target_needed`.

Es decir: **la función no medida era la de la magnitud más dispersa**. La conclusión de esta sección no se retira
—las ocho coinciden, con 0 evaluaciones distintas— pero **no alcanza** a `atanh`.

**Y medido después (§4h): `atanh` sí difiere.** 2 de las 160 evaluaciones de la huella sucesora, las dos de `atanh`,
a 1 ULP cada una. De modo que esta sección queda así: la biblioteca matemática está descartada **para las ocho
funciones que se midieron** y es **la causa establecida** para la novena. No fue un error de razonamiento sino de
cobertura, y la lección es la misma que el resto del ciclo: una conclusión vale exactamente sobre lo que se midió, y
el alcance de la medición hay que escribirlo junto a la conclusión.

## 4d · El control de la sonda: el entorno de referencia reproduce exacto (2026-12-22)

Antes de leer lo que la sonda diga en la otra máquina, hay que saber que la sonda funciona y que aquí no hay nada
que encontrar. Las dos cosas están medidas:

| registro | hojas comparadas | difieren | sólo en uno | en clases que exigen exactitud | ULP máximo |
|---|---|---|---|---|---|
| `P2T5_oxygenation_link.json` | 860 | **0** | 0 | **0** | — |
| `P2T3_asthma_distress_migration.json` | 2691 | **0** | 0 | **0** | — |

**Cero diferencias, cero hojas que estén en un registro y no en el otro, cero en las clases que exigen exactitud.**
Es lo que significa «entorno de referencia»: el registro congelado y su recálculo vivo son el mismo objeto, hoja por
hoja, y no por aproximación sino por identidad.

Y es el control que hace legible lo que venga de la otra máquina: cualquier hoja que la sonda nombre allá es una
hoja que **aquí** coincide. Sin esta fila, un informe con diferencias no distinguiría «la otra máquina difiere» de
«la sonda compara mal».

---

## 4e · Cerrado: los campos exactos, el origen y la cadena causal (2026-12-22)

La sonda en GitHub Actions, sobre el mismo candidato y con el entorno de referencia dando cero diferencias como
control. **Los dos registros cuentan cosas distintas, y ésa es la respuesta.**

### El origen: 88 magnitudes derivadas, de 1 a 32 ULP

| | `P2T3_asthma_distress_migration.json` |
|---|---|
| hojas comparadas | 2691 |
| hojas que difieren | **88** |
| en clases que **exigen exactitud** | **0** |
| hojas presentes en un registro y no en el otro | 0 |
| distancia mínima / máxima | **1 / 32 ULP** |
| a exactamente un ULP | **39** |

Las rutas son todas cálculos derivados: `effective_rho[0]`, `residual_target_at_intrinsic_80`, `chosen_x_at_mid`,
`y[0]`, `share_of_residual_at_least_distress`, bajo `cross_family` y `region.points`. Ejemplo literal, con sus dos
hexadecimales, que es la forma exacta de decirlo:

```
cross_family.1.acs_70f_left_main.residual_target_at_intrinsic_80
  almacenado 0.8560735582014851   0x1.b64f45fee436ep-1
  vivo       0.8560735582014853   0x1.b64f45fee4370p-1   → 2 ULP
```

**Es aritmética de punto flotante, y queda demostrado y no supuesto.** Ninguna de las 88 cae en una clase que exija
exactitud; ninguna hoja falta ni sobra; 39 están a un solo ULP, que es la firma de un último bit, y el máximo de 32
dice que en algunas se **acumula** a través de las iteraciones.

**Y refina el descarte de §4c sin contradecirlo.** La huella de 144 evaluaciones da el mismo digesto en las dos
máquinas: en esos argumentos las dos bibliotecas coinciden bit a bit. La fisiología llega a argumentos **fuera de
esa rejilla**, y allí no coinciden. La afirmación amplia seguía siendo falsa; la puntual, que §4c dejó
explícitamente abierta, es la verdadera.

### La consecuencia: cinco diferencias categóricas que NO son independientes

| | `P2T5_oxygenation_link.json` |
|---|---|
| hojas comparadas | 860 |
| hojas que difieren | **5** |
| en clases que **exigen exactitud** | **5** |
| distancia en ULP | **ninguna es un número** |

Las cinco, enteras:

| ruta | clase | almacenado | vivo |
|---|---|---|---|
| `non_regression.p2t3_record_reproduced_on_its_tree` | invariante | `true` | **`false`** |
| `non_regression.pass` | invariante | `true` | **`false`** |
| `readiness.criteria[10].holds` | invariante | `true` | **`false`** |
| `readiness.blocker` | ausencia | `null` | «non-regression: P2T-3's record on its tree, every other file proven» |
| `readiness.verdict` | estado categórico | `…_READY` | **`…_NOT_READY - non-regression: …`** |

**Las cinco hablan de lo mismo: de si el registro del asma se reproduce.** No son cinco fallas: son el veredicto
sobre la primera, repetido en los cuatro sitios donde ese veredicto vive. El resto del registro de
`oxygenation_link` —sus 855 hojas restantes, magnitudes incluidas— coincide **exacto**.

### La cadena causal, completa

1. En una máquina que no es la referencia, **88 magnitudes derivadas** del registro del asma difieren en 1 a 32 ULP.
2. `p2t3_record_reproduced_on_its_tree` se define como **igualdad exacta del registro entero**, así que basta una de
   esas 88 para que valga `false`.
3. Ese `false` es el criterio 10 de la preparación de `oxygenation_link`, de modo que su veredicto pasa a
   `NOT_READY` y aparece un `blocker` donde había `null`.
4. Los otros cinco archivos del núcleo que **anidan** esa misma reconstrucción heredan el mismo `false`, y por eso
   la firma era común: una sola diferencia numérica aguas arriba, siete archivos rojos aguas abajo.

**El hallazgo arquitectónico, que es lo que de verdad hay que decidir:** el invariante de reproducción está
definido como igualdad exacta de **todo** el registro, así que **convierte una diferencia numérica en una
diferencia categórica**. No es un defecto de la fisiología ni de las pruebas: es dónde está puesta la frontera.

### Lo que esto NO autoriza

Nada. Que las 88 estén entre 1 y 32 ULP **no las vuelve aceptables**: quedan descritas. Que las 5 categóricas sean
consecuencia y no causa **no las vuelve tolerables**: una diferencia en una clase que exige exactitud sigue sin
serlo, y lo que cambia es que ahora se sabe que no hay **ninguna** diferencia categórica independiente. Y nada de
esto dice que dos trayectorias que difieran en 32 ULP sean clínicamente equivalentes: eso no lo decide la magnitud
de una diferencia.

Lo que queda abierto, y es decisión docente: **qué límite tiene cada tipo de magnitud**, con los 107 y 95 tipos ya
repartidos por §del documento de la taxonomía, y **dónde debe estar la frontera del invariante de reproducción**
—igualdad exacta de todo el registro, como hoy, o exactitud en las clases que la exigen más un límite por tipo en
las magnitudes—. Esta medición no toma ninguna de las dos.

---

## 4f · El reparto por tipo de magnitud, medido en GitHub Actions (2026-12-22)

La unidad de un límite de equivalencia numérica no es «el registro»: es el **tipo de magnitud**. Esta sección trae la
medición, no el límite. Corrida `50952108562`, candidato `5db3203`, un solo fragmento, con la vista previa activa.

**`oxygenation_link`: 5 diferencias de 860 hojas, las 5 en clases que exigen exactitud.** Y son las cinco que la
§4e ya nombró: el veredicto sobre la reproducción del registro del asma, repetido en cuatro sitios
(`non_regression.p2t3_record_reproduced_on_its_tree`, `non_regression.pass`, `readiness.criteria[10].holds`,
`readiness.blocker`, `readiness.verdict`). Ninguna es una deriva categórica propia: **ULP máximo `null`**, porque no
hay ningún par de flotantes que comparar. Son booleanos y cadenas.

**`asthma_distress_migration`: 88 diferencias de 2691 hojas, 0 en clases que exigen exactitud**, repartidas en 18
tipos de magnitud:

| tipo | cuántas | ULP máximo | relativa máxima | ejemplo |
|---|---:|---:|---:|---|
| `y` | 30 | **32** | **6,742e-15** | `cross_family.1.41421.pulmonary_embolism_61m.y[0]` |
| `g_hr_d49` | 11 | 2 | 3,017e-16 | `region.points.1.41421.at.lo.asthma.g_hr_d49[0]` |
| `rho` | 10 | 2 | 3,000e-16 | `region.points.1.41421.at.lo.rho` |
| `pulmonary_embolism_61m` | 4 | 2 | 2,967e-16 | `…at.mid.order.chosen.pulmonary_embolism_61m` |
| `residual_target_at_intrinsic_80` | 3 | 2 | 2,594e-16 | `…acs_70f_left_main.residual_target_at_intrinsic_80` |
| `effective_rho` | 3 | 2 | 3,000e-16 | `cross_family.1.41421.effective_rho[0]` |
| `chosen_x_at_mid` | 3 | 2 | 2,967e-16 | `…pulmonary_embolism_61m.chosen_x_at_mid` |
| `41421` | 3 | 2 | 2,994e-16 | `hypoxaemic_sensitivity.primary.1.41421[0]` |
| `1` | 3 | 2 | 3,000e-16 | `hypoxaemic_sensitivity.primary.1[0]` |
| `2` | 3 | 2 | 2,662e-16 | `hypoxaemic_sensitivity.primary.2[0]` |
| `pulmonary_edema_58m` | 3 | 2 | 3,414e-16 | `…at.lo.order.chosen.pulmonary_edema_58m` |
| `floors` | 3 | 2 | 3,414e-16 | `region.points.1.41421.at.lo.order.floors[4]` |
| `effective` | 3 | 2 | 3,000e-16 | `region.points.1.41421.effective[0]` |
| `hr_if_intrinsic_80` | 2 | 1 | 1,350e-16 | `heart_rate.rows.LOW.asthma_49m.hr_if_intrinsic_80` |
| `share_of_residual_at_least_distress` | 1 | 3 | 3,414e-16 | `…acs_70f_left_main.share_of_residual_at_least_distress` |
| `diagnostic_robust_intersection` | 1 | 2 | 2,662e-16 | `region.diagnostic_robust_intersection[0]` |
| `x24` | 1 | 1 | 1,160e-16 | `region.points.1.at.hi.asthma.x24[1]` |
| `g_hr` | 1 | 1 | 2,147e-16 | `witnesses.LOW.g_hr` |

**Lo que el reparto enseña, y es lo que no se veía en el agregado.** Diecisiete de los dieciocho tipos están en
**1 a 3 ULP** y por debajo de **3,5e-16**, es decir, en el redondeo de la última cifra de un doble. Uno solo se
sale: **`y`, con 32 ULP y 6,74e-15**, treinta veces el épsilon del doble. `y` es el objetivo de tono compatible con
la FC autorizada (`rows_at`: `y = target_needed(hr, …) − existing_target`), una **diferencia de dos cantidades
cercanas** sobre bandas intrínsecas: la cancelación catastrófica explica por qué acumula más que sus vecinas, y por
qué 30 de las 88 diferencias caen justo ahí.

**Lo que esta sección NO hace.** No propone ningún límite, ni por tipo ni global. Medir la dispersión no autoriza a
declarar equivalencia: un límite por tipo de magnitud es una decisión metodológica que necesita, para cada tipo, el
significado clínico de la magnitud y la consecuencia de que dos plataformas difieran en ella; y las clases que
exigen exactitud (estados categóricos, decisiones, eventos, transiciones, invariantes) **no admiten límite alguno**,
por pequeño que sea. Lo único que esta sección cambia es que la pregunta ya no es «qué tolerancia ponemos», sino
«qué pasa con `y`», que es **un** tipo de **una** familia.

## 4g · La cadena de `y`, comprobada contra la fuente, y la asimetría que la señala (2026-12-22)

La §4f dejó una sola pregunta abierta: **qué pasa con `y`**. Esta sección la responde hasta donde la estructura
alcanza, y dice explícitamente dónde deja de alcanzar.

### La cadena, eslabón por eslabón

No es una narración: `test_record_diff_analysis.cadena()` la comprueba contra el árbol real por AST, de modo que si
el núcleo cambia, la cadena **falla nombrando el eslabón** en vez de quedarse escrita.

| eslabón | escribe | lee del anterior | `math` que llama | dependen de la plataforma |
|---|---|---|---|---|
| `target_needed` | `y` | — | `atanh` | **`atanh`** |
| `rows_at` | `y` | — | — | — |
| `rho_bounds` | `rho` | `y` | — | — |
| `order` | `floors` | `rho` | — | — |

**La única función de biblioteca en toda la cadena es `atanh`.** Todo lo demás son sumas, restas, divisiones y
multiplicaciones, que IEEE-754 exige exactamente redondeadas y que por tanto dan el mismo bit en cualquier
plataforma conforme. Y las entradas son constantes del perfil —`sinus_rate_ceiling_bpm`,
`hr_per_sympathetic_drive`, las bandas `I_HR`— y la FC autorizada del caso, no magnitudes derivadas.

### La asimetría, que es lo que el agregado no dejaba ver

`x` e `y` salen de la **misma** función (`rows_at`), de las **mismas** constantes y en las **mismas** dos
plataformas. Se diferencian en una sola cosa:

| hermana | función trascendente | campo | ¿difiere entre plataformas? |
|---|---|---|---|
| `drive_needed` | `log` — **cubierta** por la huella numérica | `x` | **no**, 0 hojas |
| `target_needed` | `atanh` — **no cubierta** (`TD-273`) | `y` | **sí**, 30 hojas, hasta 32 ULP |

Y los tres campos restantes de `rows_at` —`existing_target`, `burden`, `h`—, que son aritmética exacta sin ninguna
trascendente, tampoco difieren. Medido en la corrida `50952108562`: de los 18 tipos de magnitud que difieren,
ninguno es `x`, `existing_target`, `burden` ni `h`.

Dicho de otro modo: **la función que la huella cubría no produjo ninguna diferencia, y la que no cubría produjo
todas las que están fuera del redondeo de la última cifra.** Los otros 17 tipos que difieren están aguas abajo de
`y` por esta misma cadena (`rho` y `effective_rho` se calculan como `ylo / xhi` y `yhi / xlo`; `floors`, `chosen` y
`chosen_x_at_mid` salen de `order(rows, rho)`; los testigos y la región, de ahí).

### Lo que esta sección NO establece

Lo anterior es **estructural**: dice qué funciones de biblioteca *pueden* mover cada eslabón, no cuál lo movió. Que
`atanh` difiera **de hecho** entre glibc 2.39 y glibc 2.43 es una medición aparte —la de la huella numérica sucesora,
9 funciones y 160 evaluaciones— y **está en curso**. Hasta que esa medición exista, la causa de los 32 ULP de `y`
**no está establecida**: la estructura señala a `atanh` y la §4c no lo descartó porque no lo midió, pero señalar no
es medir. Esta es exactamente la distinción que este ciclo ya tuvo que hacer dos veces, con la causa común y con la
biblioteca matemática: una hipótesis propia, por bien fundada que esté, no es un resultado.

## 4h · La medición que cierra la cadena: `atanh` difiere entre las dos plataformas (2026-12-22)

La §4g señaló a `atanh` por estructura y dijo expresamente que señalar no es medir. Esta es la medición, y cierra la
cadena.

Corrida `50958362084`, fragmento 5 de 10, candidato `60280f9`, huella sucesora de 9 funciones y **160**
evaluaciones. De las 160, glibc 2.39 (esta máquina, la referencia) y glibc 2.43 (GitHub Actions) difieren en
**exactamente 2**, y las **dos** son `atanh`:

| evaluación | glibc 2.39 | glibc 2.43 | distancia |
|---|---|---|---|
| `atanh(0.5)` | `0x1.193ea7aad030ap-1` | `0x1.193ea7aad030bp-1` | **1 ULP** |
| `atanh(0.9999)` | `0x1.3ce8f5de1814cp+2` | `0x1.3ce8f5de1814dp+2` | **1 ULP** |

Las **158** restantes son idénticas bit a bit, y entre ellas están las **144** de la huella anterior: todo `exp`,
`expm1`, `log`, `log1p`, `log2`, `log10`, `sqrt` y `tanh`.

### La cadena causal, cerrada

```
glibc: math.atanh difiere en 1 ULP
  → target_needed (única función de biblioteca de la cadena, §4g)
    → y                             30 hojas, hasta 32 ULP
      → rho = ylo/xhi, yhi/xlo       rho, effective_rho
        → order(rows, rho)           floors, chosen, chosen_x_at_mid
          → región y testigos        g_hr, g_hr_d49, hr_if_intrinsic_80, …
            → P2T3_asthma_distress_migration.json      88 hojas de 2691, 0 en clases que exigen exactitud
              → invariante de reproducción, definido como igualdad EXACTA del registro entero
                → 5 campos categóricos de P2T5_oxygenation_link.json, que son el mismo veredicto cuatro veces
```

Cada eslabón está medido o comprobado contra la fuente: el primero aquí, el segundo en la §4g por AST, los tres
intermedios por el reparto por tipo de la §4f, y los dos últimos en la §4e.

### Lo que sigue sin estar establecido

El **factor de amplificación**. De 1 ULP en `atanh` a 32 ULP en `y` median una multiplicación por `reserve/hr_gain`
—4,6 en la embolia, 3 en la banda alta— y una resta de `existing_target`, que puede cancelar cifras significativas.
Cuál de las dos pesa más **no se midió**, y no hace falta para la causa: hace falta si alguna vez se quiere acotar
la magnitud por tipo, que es decisión docente.

### Lo que esta medición NO autoriza

- **No autoriza ninguna tolerancia**, ni global ni por tipo. Saber que la causa es el último bit de una función de
  biblioteca no dice qué diferencia es clínicamente indiferente: eso depende del significado de la magnitud, no de
  su tamaño.
- **No cambia el invariante de reproducción.** Que esté definido como igualdad exacta del registro entero sigue
  siendo lo que convierte una diferencia numérica en categórica (§4e), y moverlo es una decisión que nadie ha
  tomado.
- **No declara que GitHub Actions sea un entorno de verificación equivalente.** Es, medidamente, **otra**
  plataforma: la condición 10 de la compuerta de la integral lo dice con su evidencia, y las pruebas que afirman ser
  la referencia se omiten allí **por configuración**, lo que sigue impidiendo el verde (`TD-275`).

## 4i · El nivel 2 completo sobre el candidato reparado: ningún rojo nuevo (2026-12-22)

La pregunta que quedaba del ciclo de estabilización era si, además de los siete archivos ya explicados, había algún
**rojo nuevo**. Corrida `50958362084`, candidato `60280f9` —el primero que lleva dentro la reparación de `TD-270`—,
98 archivos en 10 fragmentos, con la vista previa activa. Los diez fragmentos informaron: ninguno murió sin dejar
cifras, que es lo que esa reparación venía a garantizar.

| fragmento | pruebas | fallas | archivos rojos | omisiones por configuración | condiciones |
|---:|---:|---:|---|---:|---:|
| 0 | 409 | 0 | — | 0 | 8 / 10 |
| 1 | 314 | 3 | `opioid_migration` 3 | 0 | 8 / 10 |
| 2 | 238 | 0 | — | 0 | 9 / 10 |
| 3 | 225 | **0** | — | **6** | 7 / 10 |
| 4 | 207 | 3 | `oxygenation_link` 3 | **14** | 7 / 10 |
| 5 | 257 | 5 | `asthma_distress_migration` 1 · `test_numeric_reference` 4 | 0 | 9 / 10 |
| 6 | 333 | 4 | `systemic_stress` 4 | 0 | 9 / 10 |
| 7 | 276 | 8 | `tone_domain` 8 | 0 | 9 / 10 |
| 8 | 306 | 5 | `closure_guard` 2 · `distributive_tone` 3 | 0 | 9 / 10 |
| 9 | 456 | 0 | — | 0 | 9 / 10 |
| **total** | **3021** | **28** | **8 archivos** | **20** | — |

**De las 28 fallas, 24 son los siete archivos ya explicados** —`tone_domain` 8, `systemic_stress` 4,
`opioid_migration` 3, `oxygenation_link` 3, `distributive_tone` 3, `closure_guard` 2,
`asthma_distress_migration` 1—, y las otras **4 son `test_numeric_reference`**, que es de este ciclo y ya está
reparado (`TD-275`): eran afirmaciones sobre si **esta** máquina es el entorno de referencia, escritas como si
fueran universales. **Ningún rojo nuevo en ningún archivo del núcleo común.**

Tres cosas más que la tabla deja ver y que no se veían antes:

- **El fragmento 3 falla con 0 pruebas rojas.** Sus 6 omisiones por configuración bastan para que la corrida no sea
  satisfactoria, que es exactamente la regla del ejecutor. Un fragmento rojo sin ninguna prueba roja es la forma que
  tiene esa regla de verse.
- **Las 14 omisiones del fragmento 4 son las de PostgreSQL**, que en esa corrida todavía no podía levantarse
  (`TD-274`, reparado después y confirmado en la corrida `50965394429`). Ésa es la razón de que sólo dos fragmentos
  bajen de 9 condiciones.
- **Ningún fragmento llega a 10 de 10, y ninguno puede.** La décima es el entorno de referencia para la
  reproducción exacta, y GitHub Actions no lo es: la §4h midió por qué (glibc 2.43 difiere de glibc 2.39 en
  `atanh`). La compuerta lo dice con su evidencia en vez de dejar pasar el candidato.

### Lo que esto habilita y lo que no

Habilita cerrar la pregunta: **la clase de defectos no creció**. No habilita lanzar la certificación integral, por
dos razones medidas y no supuestas: la condición de PostgreSQL sólo se ha ejercitado en **dos** fragmentos (los de
la corrida corta de confirmación) y no en los diez, y `TD-277` —una prueba de persistencia que pasa aquí y falla
allá— sigue **sin explicación**. Mientras una prueba obligatoria se comporte distinto según la máquina y no se sepa
por qué, una certificación integral verde no significaría lo que dice.

## 4j · El nivel 2 relanzado sobre el candidato con las dos reparaciones (2026-12-22)

La §4i cerró la pregunta del rojo nuevo pero dejó dos cosas sin medir a escala: que las pruebas obligatorias de
PostgreSQL corrieran de verdad en los diez fragmentos, y que la huella numérica **omitiera** en vez de fallar.
Corrida `50971605232`, candidato `4a27e2e`, con `TD-274` y `TD-275` dentro.

| fragmento | pruebas | fallas | archivos rojos | omisiones por configuración | condiciones |
|---:|---:|---:|---|---:|---:|
| 0 | 409 | 0 | — | 0 | 9 / 10 |
| 1 | 314 | 3 | `opioid_migration` 3 | 0 | 8 / 10 |
| 2 | 238 | 0 | — | 0 | 9 / 10 |
| 3 | 225 | 0 | — | **0** | 9 / 10 |
| 4 | 207 | 3 | `oxygenation_link` 3 | **0** | 9 / 10 |
| 5 | 259 | 1 | `asthma_distress_migration` 1 | 1 | 8 / 10 |
| 6 | 333 | 4 | `systemic_stress` 4 | 0 | 9 / 10 |
| 7 | 281 | 8 | `tone_domain` 8 | 0 | 9 / 10 |
| 8 | 328 | 5 | `closure_guard` 2 · `distributive_tone` 3 | 0 | 9 / 10 |
| 9 | 471 | 0 | — | 0 | 9 / 10 |
| **total** | **3065** | **24** | **7 archivos** | **1** | — |

*(«de 10» es lo que esa corrida midió; la compuerta tiene **once** condiciones desde `TD-314`, cerrado después. Los
números históricos se dejan como se midieron.)*

**Contra la §4i, lo que cambió:**

| | §4i (`60280f9`) | aquí (`4a27e2e`) |
|---|---:|---:|
| fallas | 28 | **24** |
| de las que son los siete archivos conocidos | 24 | **24** |
| de las que son `test_numeric_reference` | 4 | **0** |
| omisiones por configuración | 20 | **1** |
| fragmentos que fallan con 0 pruebas rojas | 1 | **0** |

- **`TD-274` confirmado a escala.** Los archivos de PostgreSQL cayeron en los fragmentos 3 y 4, y los dos informan
  **0 omisiones por configuración**: corrieron. En la §4i el fragmento 4 traía **14** omisiones y el 3 fallaba con
  **cero pruebas rojas** por culpa de otras 6.
- **`TD-275` confirmado.** Las 4 fallas de `test_numeric_reference` son ahora **1 omisión**, con el motivo
  `MRS_NUMERIC_REFERENCE_ENVIRONMENT` y las dos evaluaciones que difieren nombradas. La compuerta sigue contándola
  como **no cumplida**: la garantía es la misma y el rojo que no era un defecto desapareció.
- **Las 24 fallas restantes son exactamente los siete archivos de siempre**, con el mismo reparto.
- **La condición del entorno de referencia falla en los diez**, y seguirá fallando: GitHub Actions no es la
  referencia, y la §4h midió por qué.

### Lo que esta corrida NO mide

**No ejercita la reparación de `TD-278`.** `test_verificacion_executor.py` no estaba en su lista de archivos, así que
el ejecutor no corrió dentro del ejecutor y la colisión del cluster no podía aparecer. Esa reparación está medida
**aquí**, en el contenedor, donde el fallo sí se reproduce. Una corrida de diez fragmentos libre de los **tres**
defectos del verificador —`TD-270`, `TD-274`/`TD-275` y `TD-278`— todavía no existe, y es lo que falta antes de
plantear una certificación integral.

### La tercera corrida, sobre el candidato con las tres reparaciones (`50986006133`, `fd69b1b`)

No se repite el análisis: cambia poco y lo que cambia se dice aquí. 104 archivos, 10 fragmentos, **3205 pruebas, 24
fallas, 2 omisiones por configuración**. Las 24 fallas son, una vez más, **exactamente los siete archivos conocidos**
con el mismo reparto, y **ocho de los diez fragmentos alcanzan 10 de 11 condiciones**, que es el techo en CI: en los
ocho lo único que falta es el entorno de referencia.

Dos cosas que sólo esta corrida podía enseñar:

- **`TD-314` confirmado en el entorno real.** El fragmento 1 **sigue teniendo** un archivo en
  `ninguna_prueba_recogida` y ya **no incumple** «sin interrupciones ni tiempos de espera», ni la condición nueva,
  porque el manifiesto esperaba cero pruebas de él. En la corrida anterior ese mismo fragmento se quedaba en 8 de 10
  por esa interrupción que no existía.
- **La segunda omisión por configuración es de diseño y es nueva:** la condición del entorno de referencia dentro de
  la propia compuerta (`test_certification_readiness.py::test_d3b`), que `TD-275` separó de las que dependen del
  árbol. Omite y sigue impidiendo el verde, que es lo que se buscaba.

**Y esta corrida tampoco ejercita `TD-278`,** por la misma razón y comprobada esta vez archivo por archivo:
`test_verificacion_executor.py` cayó en el fragmento **0**, que no lleva **ningún** archivo de PostgreSQL. El reparto
por tiempos los separa, así que un nivel 2 completo no prueba esa reparación por sí solo: hace falta una corrida que
los ponga juntos a propósito, y la reparación ya está medida en el contenedor, donde el fallo se reproduce.

## 5 · Los dos defectos del ejecutor que este diagnóstico encontró de paso

Ninguno de los dos es la causa de las rojas. Los dos hacían **imposible clasificarlas**, que es lo que el encargo
pide:

- **`TD-202`, y es el grave.** `archivos_sin_terminar` dice «no terminó» y significa «salida distinta de 0 y de 5»,
  con el 1 queriendo decir «hubo fallas». Peor: `ejecutar_archivo` cerraba su rama de expiración con
  `codigo = 124 if codigo == 0 else codigo`, y un proceso al que se mata con `SIGTERM` **sale −15**, así que la
  marca del tiempo de espera **casi nunca se ponía**. Un archivo expirado y uno con fallas caían en la misma
  lista sin nada que los distinguiera. Reparado: el informe lleva `clasificacion_de_salida`, con cada archivo bajo
  el código con que salió pytest, y el 124 se pone siempre que expira.
- **`TD-201`.** El PostgreSQL desechable lo decidía el nivel y no los archivos, así que en nivel 1 y 2 quince
  pruebas se omitían **por configuración** con los binarios instalados. Reparado: lo deciden los archivos. Medido:
  antes `NO_APLICA`, cero pruebas y 15 omisiones; después `LEVANTADO`, 15 pruebas y cero omisiones.

---

## 6 · Lo que este documento NO afirma

- No afirma que las 24 rojas restantes compartan causa con la de `acid_base`. Comparten **firma**; la comprobación
  está en vuelo.
- No afirma que la diferencia entre esta máquina y GitHub Actions sea ambiental, ni que no lo sea.
- No afirma que el candidato esté certificado: la Enmienda 5 sigue `CANDIDATE` y la compuerta de linaje lo refleja.
- No sustituye ninguna revisión docente, y ninguna de estas mediciones es clínica.

## §4k · El mecanismo de equivalencia multiplataforma, separado de la certificación exacta

El mandato del 2026-12-22 pide «mantener separadas la certificación exacta y la equivalencia numérica
multiplataforma», sin modificar registros sellados ni introducir tolerancias globales. La primera mitad ya tiene su
sitio: el contenedor `ubuntu:24.04` **es** el entorno de referencia, medido el 2026-12-22 con la huella numérica
idéntica (digesto `aaab6cdfdcf860041dc451cf620d0b887f009eee67d9b956536e2c99f2e294c8`, 0 de 160 evaluaciones
distintas, glibc 2.39, CPython 3.11.18, x86_64). La segunda mitad no tenía con qué medirse, y ahora sí.

**Lo que había y lo que faltaba.** `test_numeric_equivalence_analysis.py` dice **de qué está hecho** un registro:
clasifica cada hoja y fija que cinco clases más la ausencia exigen igualdad exacta. Lo que no hacía —ni debía— es
comparar dos plataformas. `test_platform_equivalence_analysis.py` es ese mecanismo, y reutiliza la taxonomía en vez
de escribir otra.

**Qué hace.** `instantanea(objeto)` deja la huella de un registro tal como lo ve esta máquina, con su plataforma al
lado y **el patrón de bits** de cada flotante —sin él, `-0.0 == 0.0` daría por idénticas dos máquinas que no lo
son—. `desde_json(ruta)` hace lo mismo con un registro ya almacenado, **en sólo lectura**. `comparar(a, b)` las
enfrenta hoja por hoja y devuelve un veredicto **ternario**:

| Veredicto | Qué significa |
|---|---|
| `IDENTICOS` | ninguna hoja difiere |
| `VIOLACION_DE_EXACTITUD` | al menos una hoja de una clase que exige exactitud difiere, **y eso no lo afloja ningún límite** |
| `SOLO_MAGNITUDES_DIFIEREN` | ninguna clase exacta difiere y las magnitudes que sí difieren quedan **medidas y sin límite** |

El tercero **no es un aprobado**, y el propio informe lo dice en su campo `significa`. Aprobar exigiría un límite por
tipo de magnitud, que es una decisión docente; el mecanismo no la toma ni la propone, y el campo `limites` va
vacío.

**La diferencia se mide en ULP y en términos relativos, agrupada por el nombre de la hoja.** El reparto por tipo no
se agrega nunca: un número único para todas las magnitudes **sería** la tolerancia global que el mandato prohíbe por
su nombre.

**Tres cosas que el mecanismo trata como estructura y no como magnitud,** porque confundirlas sería la vía por la
que una tolerancia entraría de lado: una hoja que existe en una plataforma y no en la otra; una hoja que **cambia de
clase** entre plataformas; y una lista que cambia de longitud.

**Pruebas.** `test_platform_equivalence.py`, 26 pruebas: la diferencia más pequeña posible de una clase exacta —un
entero que cambia en 1, un booleano que se invierte, un valor que pasa a ausente— es una violación; una magnitud que
difiere da el tercer veredicto y queda medida; ningún tipo trae límite propuesto; el reparto no se agrega; la
aritmética del ULP cruza el cero sin romperse y devuelve `None` para lo que no es un flotante finito; un registro
real sellado es idéntico a sí mismo sobre sus cientos de hojas; el informe dice si las dos instantáneas vienen de la
misma máquina —comparar una máquina consigo misma no mide equivalencia multiplataforma—; y **dos pruebas cuyo único
trabajo es comprobar, por lectura del código, que el módulo no contiene ninguna comparación contra un umbral y que
no escribe nada**.

**Lo que esto NO hace.** No declara ningún límite, no aprueba ninguna equivalencia, no toca ningún registro sellado,
no cambia la certificación exacta y no sustituye la decisión docente de `T-1` en
`docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`. Es el instrumento con el que esa decisión podrá tomarse sobre datos
medidos en vez de sobre una impresión.

## §4l · El factor de amplificación de `atanh`, medido

Faltaba el puente entre las dos cifras que §4h dejó: `atanh` difiere entre glibc 2.39 y 2.43 en **2 de 160**
evaluaciones, 1 ULP cada una, y la magnitud `y` del registro del asma difería **hasta 32 ULP**. Decir «se amplifica»
sin la cifra era precisamente lo que este repositorio no acepta de sí mismo.

**Cómo se midió.** Perturbando `math.atanh` en **exactamente 1 ULP** (`nextafter`) y volviendo a derivar las filas
reales con `rows_at`, sobre los 25 casos de la evidencia, en el entorno de referencia. No se tocó `clinical_core/`:
la perturbación vive en el proceso de la medición y se deshace en un `finally`, y una prueba comprueba que no deja
rastro.

**El resultado, y no es uniforme:**

| | casos | ULP de `y` por 1 ULP de `atanh` |
|---|---:|---|
| Amplificación ~1 | **23 de 25** | 0, 1 o 2 |
| Amplificación alta | **1** (`acs_70f_left_main`) | **64** |
| Sin nada que mover (`y` = 0) | 1 (`acs_54m_inferior`) | 0 |

**El amplificador no es la multiplicación: es la resta.** `target_needed` devuelve
`reserve / hr_gain * atanh(share)`, y multiplicar por una constante **conserva** el error relativo: de ahí el 1 ULP
de los 23. Lo que amplifica es la línea de `rows_at`

    ylo = max(0.0, target_needed(hr, min(I_HR[1], hr), c) - p)

cuando los dos operandos casi coinciden. En `acs_70f_left_main`, con HR 112 y la banda intrínseca (60, 100):

| | valor |
|---|---|
| `target_needed(112, 100)` | 0,48416008839457658 |
| `existing_target` | 0,47592592592592603 |
| `y_lo` | **0,0082341624686505521** |
| el resultado es **58,8 veces menor** que el operando | |

58,8 es el factor, y 58,8 × 1 ULP ≈ 64 ULP es exactamente lo que se mide. Es **cancelación catastrófica**, un
mecanismo conocido y no una rareza del compilador: la diferencia de 1 ULP que `atanh` introduce sobrevive entera a
la resta mientras el resultado encoge dos órdenes de magnitud, y el cociente entre operando y resultado es la
amplificación.

**Qué cierra y qué no.** Cierra la limitación «el factor de amplificación no está medido», que este diagnóstico
arrastraba desde §4h, y da el mecanismo con su número. **No** afirma que explique las 24 pruebas rojas de los siete
archivos: eso lo dice la corrida de esos archivos en el entorno de referencia, que es otra medición. Y **no** cambia
ninguna tolerancia, ningún registro sellado ni ningún criterio: la cancelación es una propiedad de la aritmética de
`rows_at`, no un defecto que esta sección repare.

**Pruebas que la fijan.** `test_numeric_reference.py`, serie E: la amplificación medida y su falta de uniformidad
(`test_e1`), que el amplificador es la resta y su razón es del mismo orden que los ULP (`test_e2`), el control de que
donde el `existing_target` vale cero no hay amplificación —más de quince casos— (`test_e3`) y que la perturbación no
deja rastro en `math.atanh` (`test_e4`).
