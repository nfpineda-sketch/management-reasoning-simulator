# El punto de extensión del arribo, y los seis casos de ACS (TD-597)

**Decisión que lo autoriza:** punto 2 del mandato del 2026-12-29 — «Autorizo desarrollar el mapeo de llegada
necesario para integrar los seis casos de ACS dentro de la arquitectura común. **La guarda de aislamiento debe
mantenerse.** Resuelve la separación entre infraestructura de desarrollo, anclaje certificado y mecanismos de
enfermedad utilizando los puntos de extensión apropiados. **No introduzcas un segundo motor ni dependencias de
producción hacia paquetes exclusivamente experimentales.** La solución debe ser reutilizable para futuras familias
clínicas.»

## 1. El defecto, en las palabras del propio código

El adaptador de ACS declaraba **un** caso y su `anchors` devolvía una referencia fija de la Fase 2, que no leía al
paciente que se está atendiendo. Esa referencia lleva `sbp = 104`, que es **exactamente** la de
`acs_70f_left_main`: la coincidencia tapaba el defecto.

El intento anterior de repararlo leyendo `phase5_families.arrival` desde el adaptador **lo rechazó la guarda de
aislamiento**, con razón, y se revirtió.

## 2. Las tres cosas, separadas

| qué | dónde vive | por qué ahí |
|---|---|---|
| **infraestructura de desarrollo** (variantes, testigos, sondas) | `phase5_families` | fuera de todo camino del tiempo de ejecución; un módulo raíz no la lee, y la guarda lo comprueba |
| **anclaje certificado** (la regla que lee lo que el caso declara) | `runtime_shadow_families` | es la capa de sombra declarada y **ya** es un cruce declarado hacia el núcleo: no añade ni un paquete ni un cruce |
| **mecanismos de enfermedad** (los escritores) | cada adaptador | sin tocar |

## 3. Una sola regla, no dos

`anchors_from_truth` es **la única** construcción de anclas desde un caso del banco, y
`phase5_families.arrival.anchors_of_truth` pasó a **llamarla** en vez de tener la suya. Igual con
`refusals_of_truth` y con `intrinsic_rate`. Así no hay dos implementaciones que puedan separarse.

**Medido:** las anclas de los **31** casos del banco son idénticas antes y después, con **0 diferencias**.

## 4. Los seis pacientes

| caso | sbp | FC observada | FC intrínseca |
|---|---:|---:|---:|
| `acs_54m_inferior` | 100 | 58 | 58 |
| `acs_66f_nonst` | 146 | 102 | 80 |
| `acs_61m_posterior` | 132 | 88 | 80 |
| `acs_52m_de_winter` | 128 | 96 | 80 |
| `acs_48m_wellens` | 138 | 76 | 76 |
| `acs_70f_left_main` | 104 | 112 | 80 |

La FC **observada** y la **intrínseca** viajan en campos distintos, y su diferencia es la compensación simpática:
eso es la base de `TD-594`, y aquí queda conservada en vez de tapada.

## 5. Lo que cambió en la matriz

| nivel | antes | ahora |
|---|---:|---:|
| 2 · anclables por un adaptador registrado | 20 | **25** |
| 3 · corren un curso sobre el núcleo | 20 | **25** |
| 6 · casos con observables producidos | 21 | **26** |
| 7 · observables **leídos por la aplicación** | 2 | **2** |

Cobertura de ejecución **80,6 %** contra sustitución efectiva **6,5 %**. La brecha **creció**, y es la cifra que
el punto 1 del mandato manda cerrar.

## 6. Reutilizable

Añadir una familia es **añadir una fila** a `CERTIFIED_ARRIVAL_MAPPINGS`, con lo que lee, para qué está aprobada y
lo que no cubre. Declarar una fila **no concede autoridad**: eso lo deciden `COMMON_CORE_RUNTIME_AUTHORITY` y la
concesión viva, y la regla no las mira.

## 7. Lo que sigue abierto

Dos casos declarados por sus adaptadores **no** anclan por la regla del banco —
`anaphylaxis_63m_betablocked` y `bradycardia_avb3_78f`, los dos por llegar con un ritmo que no es sinusal — y aun
así corren, porque su adaptador ancla por su propia vía. Y `pulmonary_edema_75f` ancla por la regla y su adaptador
no lo declara. Los dos conjuntos **se cruzan y no se anidan**, y conviene decirlo en vez de cuadrar la resta.
