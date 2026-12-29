# El laboratorio del candidato: encuentros sostenidos por el núcleo común en un entorno explícitamente experimental

**Encargo que lo autoriza:** punto 5 del mandato del 2026-12-29 — «desarrollar un modo docente y experimental que me
permita **jugar con encuentros sostenidos por los mecanismos candidatos del núcleo común**» — y su primer
entregable del hito: «**los dos pacientes de hemorragia digestiva ejecutándose con fisiología común en el entorno
interactivo de revisión**». Con su propia aclaración: «La existencia de una revisión clínica pendiente no debe
impedir construir el entorno en el cual realizaremos esa revisión.»

**Qué es esta etapa.** **Un entorno, no fisiología.** El mismo candidato, el mismo lector de órdenes y el mismo
camino de órdenes del encuentro real, corriendo en una página donde lo que se muestra al lado del paciente es el
valor del núcleo común **y lo dice, celda por celda**.

**Qué NO hace.** No transfiere ningún dominio, no abre ninguna concesión, no toca ninguna bandera
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no escribe fisiología, no elige ni calibra ningún parámetro, no
cambia lo que ve el residente, no toca la puntuación, no llama a ninguna IA, no toca la red y no inicia el piloto.
No edita `clinical_core/`, el lector, `validation/`, los baselines, `clinical_cases.py`, las concesiones, las
instantáneas ni ningún registro sellado. **Ninguna persona docente ha revisado ninguna trayectoria.**

---

## 0. Lo que esta etapa cambia, en cinco frases

1. **Los dos pacientes de hemorragia digestiva corren con fisiología común en un entorno interactivo**: se abren, se
   tratan, se reevalúan y se guardan, con el reloj del núcleo y el del encuentro en el mismo minuto.
2. **Los lectores que consumen resultados del núcleo dejan de ser cero**: ocho de los diecisiete campos que un
   residente ve salen del núcleo en esta página, con el portador de procedencia dentro del valor. Fuera de ella no
   cambia nada: `COMMON_VIEW_READERS` sigue vacío en las tres vistas y el encuentro del residente es idéntico.
3. **No es un segundo motor, y es comprobable**: el paquete no importa `clinical_core`, no importa ninguno de los
   dos cruces declarados y no calcula ni una cantidad fisiológica. Toda la fisiología sale de
   `clinical_core.integration.run` por la primitiva única de ejecución.
4. **El ocho de diecisiete del laboratorio NO es el mismo ocho del techo de la transferencia**, y los dos son
   correctos: el laboratorio no escribe, así que lleva el lactato y la frecuencia respiratoria y no puede llevar las
   etiquetas derivadas ni la palabra de la consciencia.
5. **Seis de los once invariantes de coherencia no protegen nada aquí**, medido con un control positivo cada uno.
   Decirlo es parte del resultado: contarlos como «0 violaciones» habría sido el error.

---

## 1. Lo que se reutilizó, y lo poco que hubo que construir

El encargo ordena: «**Prioriza reutilizar el entorno docente de revisión existente antes de desarrollar otra
infraestructura.**» Inventario primero, diseño después.

| qué | de dónde sale | qué se reutiliza exactamente |
|---|---|---|
| el **encuentro** | `pilot_acceptance.Encounter` | la rama de familia del camino de órdenes de la página sin Streamlit: el reloj, el libro de órdenes, los recibos y los resúmenes de acción |
| el **lector de órdenes** | `family_parser.parse_family_actions` (congelado, segundo sucesor) | tal cual, por el encuentro; con `time_semantics` y las **dos barreras** de `order_pipeline` intactas |
| la **fisiología** | la sesión de sombra que ese encuentro ya abre (`enc.shadow`) | el adaptador registrado `gi_haemorrhage/P3-11`, su perfil, sus anclas, sus escritores y su mapeo de intervenciones |
| la **primitiva única de ejecución** | `runtime_shadow_families.ShadowPhysiologyRunner.advance` | sin tocarla y sin importarla: el encuentro la mueve y el laboratorio lee el resultado |
| los **portadores de procedencia** | `physiology_view.carry`, `perfusion_view.carry` | los dos portadores publicados; el nombre del motor se **lee** de ellos y no se escribe aquí |
| la **tabla de presentación** | `development_trajectory.VARIABLES` | el puente núcleo↔sala y las tres clases de mecanismo de la etapa 3B |
| la **trayectoria y sus invariantes** | `development_trajectory.trajectory` y `coherence` | los once invariantes ya publicados, sin recalcular ninguno |
| la **compuerta y su falla cerrada** | el patrón del entorno docente de revisión (`docs/PHASE3_FACULTY_REVIEW_ENVIRONMENT.md` §3) y el de `curricular_chain.ui` | las mismas reglas: entorno del proceso y nunca un Secret, cuentas individuales, rol docente, sin Streamlit Cloud, un proceso una página, y la relectura de las condiciones en cada turno |
| el **almacén crear-sólo** | la disciplina de `runtime_faculty_bundle` | escritura atómica por archivo temporal y enlace, comparación por contenido |

**Lo que hubo que construir, y por qué lo existente no servía.** Cuatro módulos y una página, todos en un paquete
(`candidate_lab/`), porque un registro sellado fija el número de módulos de la raíz sin prefijo `test_` y a este
paquete lo importa `app.py`. El motivo de cada uno:

* **la presentación con procedencia** (`bedside.py`) no existía: `physiology_view` y `perfusion_view` **devuelven
  siempre el valor heredado** —es su regla 3, con `COMMON_VIEW_READERS` vacío— y la *Faculty Trajectory Review*
  dibuja trayectorias **ya almacenadas**, no un paciente que se está tratando ahora;
* **la identidad del candidato** (`identity.py`) no existía reunida: la versión y el digesto viven en el expediente
  de la sombra, el estado de certificación en el registro del linaje y los parámetros en el perfil, y nadie los
  juntaba en una cabecera;
* **la sesión** (`session.py`) no existía fuera de `test_*`: el único encuentro de desarrollo multiturno del
  repositorio es el arnés de la traza de manejo (`test_gi_management_trace_paths.DevelopmentEncounter`), que es
  **código de prueba** y que corre **con la autoridad viva**, que aquí está prohibida;
* **el almacén** (`evidence.py`) y la **página** (`ui.py`): el paquete de revisión docente (`runtime_faculty_bundle`)
  vive dentro de la capa declarada y nombra la autoridad, sus siete escenarios y su comparador; importarlo desde
  aquí habría abierto un camino nuevo de la aplicación al núcleo que la guarda de aislamiento prohíbe.

**Por qué no se reutilizó el entorno docente de revisión tal cual.** Porque ese entorno **es la autoridad viva de
desarrollo de presión**: sus catorce condiciones exigen `MRS_PHASE3_AUTHORITY`, su instantánea y su concesión, y
sus siete encuentros son guionados contra una serie certificada. El punto 5 pide lo contrario: jugar libremente, y
**sin** autoridad. Las reglas de ese entorno se reutilizan; su compuerta no se puede, porque pide justo lo que aquí
se prohíbe.

---

## 2. Las once condiciones del encargo, una por una

| # | condición | dónde se cumple | cómo se comprueba |
|---|---|---|---|
| 1 | el **mismo** núcleo fisiológico | `session.LabSession` sobre `pilot_acceptance.Encounter` | `test_b1`: el paquete no importa `clinical_core`; `test_d2`: cada celda es el número del núcleo, redondeado y nada más |
| 2 | reutilizar adaptadores, lector e interfaz | la tabla del apartado 1 | `test_f3`: la barrera del lector sigue mordiendo también aquí |
| 3 | **identificar inequívocamente** el candidato y sus parámetros | `identity.candidate` | `test_c1`, `test_c2`: versión, digesto, **estado de certificación leído del registro del linaje**, punto de parámetros, los 78 campos del perfil y las anclas |
| 4 | **procedencia de los observables** | `bedside.panel` | `test_d1`, `test_d3`, `test_d4`, `test_d5`: tres clases, el portador dentro del valor, y una celda que el núcleo no produce **nunca** se rellena con el heredado |
| 5 | reloj fisiológico coherente | `session.clock_problems` | `test_e1`: el núcleo y el encuentro en el mismo minuto, minutos contiguos; `test_e2`: un reloj que no cuadra se informa |
| 6 | intervenciones, reevaluación y revisión posterior | `order()`, `panel()`, `trajectory()`, `coherence_in_the_lab()` | `test_f1`: el paciente se mueve por el manejo; `test_g1`, `test_g2` |
| 7 | conservar la evidencia de cada trayectoria | `evidence.write` | `test_g4` a `test_g7`: una sola vez, atómica, crear-sólo, con el digesto del insumo de repetición |
| 8 | **aislado** de la versión estable y del piloto | la compuerta | `test_a3`: cada otra página docente y cada bandera del piloto lo niegan, de una en una |
| 9 | no obtener autoridad por estar disponible | la compuerta y el grafo | `test_a3`: las **cinco** banderas de autoridad lo niegan; `test_b1`: no importa `runtime_authority` |
| 10 | no habilitar ni eludir las compuertas reales | — | `test_b5`, `test_b6`: `COMMON_CORE_RUNTIME_AUTHORITY` en `False`, `COMMON_VIEW_READERS` vacío, `UNROUTED_DOMAIN_READERS_REMAIN` en `True`, y con el laboratorio nombrado la autoridad real **no abre nada** |
| 11 | la vista previa de certificación no es un interruptor de producción | la compuerta | `test_a3`: `MRS_CORE_CERTIFICATION_PREVIEW` nombrada en el proceso **niega** el laboratorio |

**Y la que el encargo pone por encima de todas:** «Este modo **no es un segundo motor**.» La prueba no es una
promesa: el paquete no importa `clinical_core`, y `test_d2` comprueba, minuto a minuto, que **cada valor que el
panel muestra es el número que el núcleo publicó**, con el redondeo copiado del motor heredado y nada más. Si se
borrara el paquete entero no desaparecería ni una ecuación.

---

## 3. Cómo alcanza el núcleo sin abrir un cruce nuevo

La guarda de aislamiento (`test_shadow_core_isolation.py`) fija tres cosas por nombre: quién puede importar el
puente declarado (`app.py` y `pilot_acceptance.py`), quién puede importar el segundo cruce (`app.py`), y que
**cortados los dos, la aplicación no alcanza `clinical_core` por ningún camino**.

`candidate_lab` respeta las tres **sin que la guarda tenga que cambiar**:

* no importa `runtime_shadow` ni `runtime_authority`: llega a la fisiología por `pilot_acceptance.Encounter`, que
  ya es uno de los dos importadores permitidos y que ya abre la sesión de sombra;
* lee de esa sesión **por atributo** (`enc.shadow`) y por su expediente (`record()`), que es la ruta de lectura que
  la propia capa publica;
* no usa `__import__` dinámico ni ningún otro rodeo: un rodeo dinámico es invisible al AST de la guarda, que es
  exactamente lo que la haría inútil.

Medido sobre el árbol con el laboratorio cableado a `app.py`: `candidate_lab` **es** alcanzable desde las raíces del
tiempo de ejecución (si no lo fuera, la medición no diría nada) y, cortados los dos cruces declarados,
`clinical_core` **no** lo es. `test_b2` y `test_b3`.

**Lo que este camino cuesta, y se declara.** La sesión de sombra guarda, por minuto, el digesto del estado y sus
**observables derivados**; los **canales de estado** —el volumen, el tono, la deuda, la hemoglobina— se leen
repitiendo el insumo capturado, y la primitiva que lo repite vive detrás del cruce. De modo que el laboratorio
**no tiene los canales**, y eso decide dos cosas del apartado siguiente: la hemoglobina no se puede mostrar, y seis
de los once invariantes no protegen nada.

---

## 4. Los diecisiete campos, y por qué ocho no son los ocho de antes

El denominador es **lo que el residente ve**: los mismos 17 campos que contó
`docs/PHASE9_GI_DOMAIN_SEQUENCE.md` §3 —once del panel, uno del examen, cinco del laboratorio—. Tres clases de
procedencia, y la tercera es la honesta.

| clase | campos | qué significa |
|---|---|---|
| **del núcleo** (8) | `sbp` · `dbp` · `map` · `hr` · `spo2` · `respiratory_rate` · `crt` · `lactate_mmol_l` | el núcleo produce **esta misma cantidad**, con el puente de nombres declarado |
| **otra cantidad** (1) | `mental_status` | el núcleo publica un **nivel entero** 0–3 (`consciousness_level`) y la sala una **palabra**: qué palabra corresponde a qué nivel es `C-D4`, abierta, y el laboratorio **no la inventa** |
| **no producidos** (8) | `respiratory_support` · `work_of_breathing` · `extremities` · `peripheral_perfusion` · `hemoglobin_g_dl` · `ph` · `pco2_mm_hg` · `bicarbonate_mmol_l` | la celda dice que el núcleo no lo produce; **nunca** se rellena con el valor heredado |

**Las dos cuentas dan ocho y no son el mismo ocho.** El techo de la **transferencia** publicado es
`sbp`, `dbp`, `map`, `hr`, `crt`, `extremities`, `peripheral_perfusion`, `mental_status`: lleva las dos etiquetas
derivadas y la palabra porque una autoridad escribe en `state["observable"]` y el motor heredado vuelve a derivarlas
del número escrito. El laboratorio **no escribe nada**: por eso entran el **lactato** y la **frecuencia
respiratoria**, que la transferencia no puede llevar porque no tienen sitio donde aterrizar, y salen las etiquetas y
la palabra, que el núcleo no deriva. `test_d1` lo fija.

**Por qué la hemoglobina no está, siendo el dominio más barato de enrutar.** Porque el núcleo la calcula como un
**canal de estado** y el cruce declarado publica por minuto los observables derivados, no los canales. Es el mismo
hallazgo del apartado 4 de la etapa 9 —«no hay dónde escribir»— visto desde el otro lado: aquí no hace falta dónde
escribir, hace falta **por dónde leer**, y tampoco lo hay.

**El redondeo es copiado y se dice.** Entero para presión, frecuencia cardíaca, frecuencia respiratoria y
saturación; un decimal para el relleno, el lactato y la hemoglobina; dos para el pH. Viene de
`family_engine::_surface` y de su laboratorio, igual que lo copió la etapa 9. No es una magnitud del núcleo, no se
eligió aquí y no está validada clínicamente: se copia para poder preguntar por el número que el residente vería, en
lugar del número interno, que es la pregunta equivocada.

---

## 5. Lo que el laboratorio no puede proteger, medido con controles positivos

Los once invariantes de la etapa 3B corren sobre cada trayectoria. **Seis no protegen nada aquí.** No se deduce de
una lectura del código: se mide inyectando en la trayectoria real del laboratorio la rotura que cada invariante
busca y comprobando que sabe hablar (`test_candidate_lab.py::test_i1`). Un invariante que calla sobre la trayectoria
y habla sobre la rotura **no estaba protegiendo: estaba sin datos**.

| invariante | en el laboratorio | qué le falta |
|---|---|---|
| `no_effect_before_its_cause` | **no protege** | el libro de sangre (`state.blood`) |
| `loss_is_not_undone` | **no protege** | el libro de sangre |
| `debt_follows_delivery` | **no protege** | la deuda (`state.D`) y la demanda (`state.aux`) |
| `haemoglobin_follows_red_cells_and_volume` | **no protege** | la hemoglobina y el volumen (`state.hb`, `state.V`) |
| `consciousness_follows_a_mechanism` | **no protege** | la superposición de la Enmienda 2, que sólo lleva un registro de autoridad |
| `source_control_is_recorded` | **no protege** | el registro de cada módulo de enfermedad (`state.disease`) |
| `perfusion_follows_output_not_pressure` | protege | — |
| `one_source_for_each_variable` | **su premisa es falsa aquí** | ver abajo |
| `cross_engine_divergence` | protege | — |
| `common_variables_respond` | protege | — |
| `no_arrest_is_invented` | protege | — |

**El invariante cuya premisa no se cumple.** `one_source_for_each_variable` exige que, «en un minuto que la
autoridad posee», la presión del núcleo y la de la sala sean el mismo número. Esa premisa es verdadera donde se
escribió —las veinte trayectorias de la etapa 3B corrieron **con** la autoridad viva de desarrollo de presión— y es
**falsa aquí por construcción**: una de las trece condiciones del laboratorio es que ninguna bandera de autoridad
esté nombrada, así que ningún minuto es de nadie y las dos presiones pueden diferir. Se **declara**, no se corrige:
la lectura publicada viaja entera (`as_published`), el hallazgo se recoloca bajo
`PREMISE_DOES_NOT_HOLD_IN_THE_LAB` con su motivo, y el recuento se rehace con lo que queda. `test_g1`.

---

## 6. Los dos pacientes, que son el primer entregable

Medido sobre la página de verdad y sobre la sesión, con los dos casos, el mismo manejo y 120 minutos:

| | `gi_bleed_57m` | `gi_bleed_72f` |
|---|---|---|
| minutos del núcleo | **120**, contiguos | **120**, contiguos |
| reloj del núcleo = reloj del encuentro | **sí** | **sí** |
| campos del núcleo en el panel | **8 / 17** | **8 / 17** |
| problemas de presentación | **0** | **0** |
| violaciones de mecanismo (con la premisa declarada) | **0** | **0** |
| expediente guardado y juzgable | **sí** | **sí** |

Un ejemplo del panel al minuto 120, tras un litro de cristaloide y dos unidades de glóbulos (el número **del
núcleo**, no el de la sala): `gi_bleed_57m` sistólica 118, diastólica 73, PAM 88, FC 124, FR 26, SpO₂ 97, relleno
3,6 s, lactato 4,4; `gi_bleed_72f` 132 / 83, PAM 100, FC 112, FR 24, SpO₂ 96, relleno 2,6 s, lactato 3,4.
**Ninguna de estas cifras está validada clínicamente** y el candidato que las produce es `PHASE2_AMENDMENT_7`, cuyo
propio registro dice `CANDIDATE`.

**De los ocho campos que el núcleo sostiene, sólo cuatro se mueven.** Medido al decimal que el residente leería,
con el mismo manejo y en los dos casos:

| campo | valores distintos en 110 minutos | |
|---|---:|---|
| `sbp` · `dbp` · `map` | 40 · 25 · 30 | se mueven |
| `crt` | 18 | se mueve |
| `hr` | 2 (124 → 125) | apenas |
| `spo2` · `respiratory_rate` · `lactate_mmol_l` | **1 · 1 · 1** | **no cambian ni una vez** |

Esto **no es un defecto de esta etapa**: es la medición del apartado 5 de la etapa 9 —cuatro de las cinco variables
quietas por una causa aguas arriba— reproducida ahora de forma **interactiva**. Que un residente trate una hemorragia
durante dos horas y la saturación, la frecuencia respiratoria y el lactato del núcleo no cambien ni una vez es
exactamente lo que el paquete docente tiene que poder mostrar. `test_f1` lo fija.

**Lo que el laboratorio dice en voz alta cuando pasa.** El adaptador registrado mapea `fluid`, `blood`, `oxygen` y
`ppi`, y **no mapea la norepinefrina** ni el procedimiento endoscópico. Una orden de norepinefrina se ejecuta en el
motor heredado y el núcleo la ignora: el laboratorio publica el hueco con el motivo del propio adaptador —`no core
intervention for this order type yet`— y lo dice donde se ve. Sin eso, quien revisa creería estar viendo al mismo
paciente tratado con lo mismo, y no lo está. `test_f2`.

---

## 7. Cómo se enciende

Trece condiciones, **todas** obligatorias, todas del entorno del **proceso** salvo las dos de la cuenta, la de los
Secrets y la de la nube, que decide la página. Falta una y el laboratorio **no está disponible**: a una persona
docente con las razones, a cualquier otra cuenta con un texto genérico sin nombres de configuración.

| variable (proceso, nunca un Secret) | valor |
|---|---|
| `MRS_CANDIDATE_LAB` | `on` |
| `MRS_PHASE3_SHADOW` | `shadow_compare` |
| `MRS_OFFLINE_CASES` | `1` |
| `MRS_CANDIDATE_LAB_STORE` | ruta **absoluta, fuera del repositorio**, existente y escribible |
| cuentas | `MRS_AUTH_MODE=accounts` y una cuenta `faculty` o `admin` |

Y **ninguna** de éstas puede estar nombrada: las cinco de la autoridad (`MRS_PHASE3_AUTHORITY`,
`MRS_PHASE3_AUTHORITY_SNAPSHOT`, `MRS_PHASE3_AUTHORITY_TONE_SNAPSHOT`, `MRS_PHASE3_AUTHORITY_ENVIRONMENT`,
`MRS_PHASE3_AUTHORITY_STORE`), las otras tres páginas docentes (`MRS_FACULTY_DEVELOPMENT_REVIEW`,
`MRS_PHASE3_GI_PILOT`, `MRS_CURRICULUM_CANDIDATE_REVIEW`), las dos del piloto (`MRS_PILOT`, `MRS_PILOT_RESIDENTS`)
y la vista previa de certificación (`MRS_CORE_CERTIFICATION_PREVIEW`).

Las nueve condiciones que decide el entorno del proceso se **releen en cada turno**: una bandera que cambia después
de que la página decidió no deja el encuentro a medias, lo detiene (`test_a6`).

---

## 8. Los cinco indicadores del punto 1, con su matiz al lado

| indicador | cifra | el matiz, que es parte de la cifra |
|---|---:|---|
| **dominios transferidos** | **0 nuevos** | esta etapa no transfiere nada: la presión sigue siendo el único dominio con autoridad, y de desarrollo |
| **observables consumidos por la aplicación** | **8 de 17, sólo en esta página** | fuera de ella, `COMMON_VIEW_READERS` sigue vacío en las tres vistas y el encuentro del residente es byte a byte el del árbol base |
| **pacientes sostenidos íntegramente por el núcleo** | **0 de 2** | «íntegramente» sigue siendo 17 de 17; en el laboratorio son 8, y nueve campos siguen sin producirse |
| **mecanismos heredados sustituidos** | **0** | el motor heredado sigue corriendo debajo: es quien consume la orden, mueve el reloj y emite los recibos |
| **dependencias restantes** | **las mismas** | esta etapa no retira ninguna; añade una página que lee el núcleo y no quita ningún lector heredado |

**Y la capacidad de generar consecuencias fisiológicas relevantes para el razonamiento de manejo**, que el mandato
pide medir: en el laboratorio el manejo mueve **cuatro** de los ocho campos que el núcleo sostiene —las
tres presiones y el relleno capilar— y **no mueve los otros cuatro**: la saturación, la frecuencia respiratoria y el
lactato no cambian **ni una vez** en 110 minutos, y la frecuencia cardíaca cambia una vez. Es la medición de la etapa
9 vista desde el lado del manejo, ahora **jugable** en vez de sólo medida: la consecuencia fisiológica relevante para
el razonamiento existe y está **concentrada en la presión y la perfusión**.

---

## 9. Lo implementado, lo probado y lo pendiente

| | |
|---|---|
| **Implementado** | el paquete `candidate_lab/` (cinco módulos: la compuerta, la identidad, la presentación, la sesión y el almacén, más la página), un punto de entrada de siete líneas en `app.py` tras la bandera, el arnés `test_candidate_lab.py` y este documento. **Ni un módulo raíz nuevo**: el censo sigue en 370 |
| **Efectivamente probado** | que los dos pacientes de GI corren 120 minutos con el reloj del núcleo y el del encuentro en el mismo minuto; que cada valor del panel es el número que el núcleo publicó; que un campo que el núcleo no produce nunca se rellena con el heredado; que la procedencia viaja dentro del valor por los portadores publicados; que la compuerta falla cerrado ante cada una de sus trece condiciones, de una en una y con su control positivo; que cortados los dos cruces declarados la aplicación sigue sin alcanzar el núcleo con esto cableado; que la autoridad real no abre nada con el laboratorio nombrado; que la barrera del lector sigue mordiendo; que una orden que el núcleo no representa se publica como hueco; que la evidencia se escribe una sola vez; que seis de los once invariantes no protegen nada aquí, con un control positivo cada uno; y que con la bandera apagada el texto visible del encuentro es indistinguible del del árbol base |
| **Pendiente** | la **revisión docente**, que sigue en **cero trayectorias**; la certificación técnica del linaje activo (`PHASE2_AMENDMENT_7` está en `CANDIDATE`); y las cinco deudas nuevas (`TD-710` a `TD-714`) |
| **No hecho a propósito** | ninguna transferencia, ninguna concesión, ningún parámetro, ningún cambio de lo que ve el residente, ningún mecanismo retirado, ningún registro sellado tocado, ninguna palabra inventada para el nivel de consciencia |

## Apéndice A · la verificación, con su número y su tiempo

| qué | resultado |
|---|---|
| `test_candidate_lab.py` | **60 pruebas, 60 pasan**, 20,2 s |
| bloque de censo y grafo + bloque de aislamiento (`test_integration_cost`, `test_shadow_core_isolation`, `test_phase3_site_isolation`) | **55 pasan, 5 saltadas**, 161 s |
| bloque curricular y de Trace (siete archivos) | **86 pasan**, 29 s |
| `run_regressions.py` | **56 / 56**, 55 s |
| censo de módulos raíz de la aplicación | **370**, sin mover (medido con `reader_census()`) |
| equivalencia ANTES/DESPUÉS con la bandera apagada | **776 diferencias, 0 en texto visible, 0 hechos clínicos nuevos**; la corrida de control del árbol base contra sí mismo da **las mismas 776 en las mismas 23 rutas**, todas identificadores aleatorios de envío |
| capturas de la página nueva (navegador aislado) | **9 capturas, 0 problemas, 0 destinos no locales, 0 peticiones externas** |

**Las fallas, clasificadas contra un árbol del commit base en un worktree aparte y sin `git stash`.** El mismo
conjunto de 35 archivos, en el mismo orden, en los dos árboles: **153 fallas y errores en el árbol candidato y las
**mismas 153** en el árbol base, sin una sola entrada de diferencia en ninguna de las dos direcciones. Es decir,
**ninguna falla nueva**. Las conocidas y ajenas que se volvieron a ver: `test_i6[acs]` (`TD-611`),
`test_l5_the_live_development_gi_authority_does_not_open_on_this_branch` (`TD-614`), `test_a1` de
`test_decision_file_ids.py` (`TD-646`), `test_g7` y `test_g8` de `test_phase3_pressure_grant.py`, `test_a1` y
`test_b1` de `test_decision_register.py`, los dos errores de recolección por `profile("committed")`
(`TD-660`/`TD-680`), y los 134 de las suites de autoridad y de sombra, que fallan por la misma causa: el linaje
activo es `CANDIDATE`. Ninguna se tocó.

## Apéndice B · las deudas que esta etapa abre

| id | deuda |
|---|---|
| `TD-710` | los **canales de estado** del núcleo (volumen, tono, deuda, hemoglobina, el registro de cada módulo de enfermedad) no llegan al laboratorio, porque la primitiva que repite el insumo capturado vive detrás del cruce declarado. Consecuencia medida: la hemoglobina no se puede mostrar y **seis de los once invariantes no protegen nada**. Lo que lo cerraría es una lectura por minuto de los canales publicada por la capa declarada, que es una decisión arquitectónica |
| `TD-711` | `one_source_for_each_variable` lleva dentro la premisa «la autoridad posee este minuto», que en el laboratorio es falsa. Hoy el laboratorio la declara y recoloca el hallazgo; lo que lo cerraría es que la capa publicada reciba explícitamente si había autoridad, lo cual cambia una capa ya publicada |
| `TD-712` | el núcleo publica el estado de consciencia como un **nivel entero** y la sala como una **palabra**. El laboratorio enseña el nivel y no inventa la palabra: cerrarlo es `C-D4`, decisión docente abierta |
| `TD-713` | el panel del laboratorio **copia** los diecisiete campos y su redondeo de `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` y de `family_engine::_surface`; nada ata automáticamente esa descomposición a `app.py::_vitals_cells`, que agrupa los campos en cinco celdas y no uno a uno. Un cambio del panel de la sala no se propagaría solo |
| `TD-714` | el laboratorio corre el **adaptador registrado**, que no mapea la norepinefrina ni el procedimiento endoscópico; las dos se ejecutan en el motor heredado y el núcleo las ignora. Hoy se publica el hueco. Mapearlas es trabajo de la línea de la vía común de tono y del control de la fuente, no de ésta |
