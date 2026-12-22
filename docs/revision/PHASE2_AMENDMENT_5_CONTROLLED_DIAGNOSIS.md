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
