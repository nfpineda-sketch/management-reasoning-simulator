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
