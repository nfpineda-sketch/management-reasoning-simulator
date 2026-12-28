# Las demás familias: cuáles siguen y cuáles quedan

**Qué es.** La cola de familias ordenada por lo único que esta etapa puede aprovechar de verdad —los **mecanismos
compartidos** que las propias órdenes de cada familia mueven— y, con la medida al lado, **cuáles quedaron sin tocar en
este ciclo y por qué**.

**Qué no es.** Una propuesta ordenada por una medida, no una elección. No abre ninguna familia a la lista de familias
vivas de la sombra, no escribe ningún adaptador, no corre ninguna trayectoria nueva y no recalcula la matriz de
mecanismos: la **cita**.

**Derivado, no escrito a mano.** Cada cifra sale del banco, de los adaptadores del repositorio o de la matriz ya
publicada. Ninguna se teclea.

## 1 · Las doce familias, con lo que de cada una ya está medido


| familia | casos | acciones definitivas | ¿adaptador? | ¿viva en la sombra? | vías comunes que mueven sus órdenes | trayectorias ya corridas |
|---|---|---|---|---|---|---|
| síndrome coronario agudo (`acs`) | 6 | 3 | sí | no | 6 | ninguna |
| anafilaxia (`anaphylaxis`) | 2 | 4 | **no** | no | — | ninguna |
| asma con limitación al flujo aéreo (`asthma`) | 2 | 3 | sí | no | 0 | ninguna |
| bradicardia con mala perfusión (`bradycardia`) | 4 | 6 | **no** | no | — | corridas, sin revisar |
| hemorragia digestiva alta (`gi_bleed`) | 2 | 3 | sí | sí | 5 | corridas y revisadas |
| hipoglucemia (`hypoglycemia`) | 3 | 3 | **no** | no | — | ninguna |
| intoxicación por opioides (`opioid`) | 2 | 3 | sí | sí | 2 | ninguna |
| infección con compromiso respiratorio (`pneumonia`) | 2 | 3 | **no** | no | — | ninguna |
| edema pulmonar agudo (`pulmonary_edema`) | 2 | 3 | sí | no | 1 | corridas, sin revisar |
| embolia pulmonar (`pulmonary_embolism`) | 2 | 3 | sí | no | 5 | ninguna |
| cólico renal y pielonefritis obstructiva (`renal_colic`) | 2 | 6 | **no** | no | — | ninguna |
| trauma con shock (`trauma`) | 2 | 5 | **no** | no | — | ninguna |

**Lo que la matriz dice de cada una de las que midió**, citado:

* **síndrome coronario agudo** · cinco por el oxígeno y seis por la reperfusión, la única orden que mueve el agua
  pulmonar
* **asma con limitación al flujo aéreo** · ninguna vía común la mueve ninguna de sus órdenes, y su módulo de
  enfermedad es inerte en el núcleo
* **hemorragia digestiva alta** · cinco vías comunes por orden (D, V, hemoglobina, lactato, impulso simpático)
* **intoxicación por opioides** · la naloxona mueve la disponibilidad central y el oxígeno el impulso simpático: una
  vía cada una
* **edema pulmonar agudo** · sólo el impulso simpático, por el oxígeno
* **embolia pulmonar** · cinco vías comunes, sólo por el oxígeno

## 2 · La cola propuesta

**El criterio.** Cuántas vías comunes mueven sus propias órdenes, citado de la matriz de mecanismos ya publicada; a
igualdad, cuántas acciones definitivas declara la familia.

**Lo que no es.** Una propuesta ordenada por una medida, no una elección. Abrir una familia a la lista de familias
vivas de la sombra sigue siendo una decisión docente y de arquitectura, y aquí no se abre ninguna.

| orden | familia | vías comunes | acciones definitivas | cursos que la sala distingue | qué falta para abrirla |
|---|---|---|---|---|---|
| 1 | síndrome coronario agudo (`acs`) | 6 | 3 | 0 · **rechazada** | entrar en la lista de familias vivas de la sombra |
| 2 | embolia pulmonar (`pulmonary_embolism`) | 5 | 3 | 1 · **rechazada** | entrar en la lista de familias vivas de la sombra |

**La tensión, dicha donde se propone.** Las dos medidas no ordenan igual: por vías comunes la cabeza de la cola es una
familia a la que la compuerta medida de la secuencia única —dos manejos del mismo arribo que la sala distinga— le
cuenta menos de dos cursos. Una familia puede mover muchas vías del núcleo y no ofrecer dos cursos distinguibles en la
pantalla, y entonces el cuadro completo no tiene qué comparar. Hoy la cabeza de la cola (`acs`) **sí** es una de las
que la compuerta medida rechaza, y las rechazadas de esta cola son `acs`, `pulmonary_embolism`. Los cursos se citan de
docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md §3.

**Y las tres que este ciclo consolidó**, que no vuelven a la cola:

* **hemorragia digestiva alta** · R2-01 cerrada como dirección de desarrollo
* **intoxicación por opioides** · dieciocho trayectorias listas para revisión humana
* **edema pulmonar agudo** · la siguiente integración de R1-04, medida

## 3 · Cuáles quedaron fuera de este ciclo, y por qué

El encargo lo pide con esas palabras. Cada grupo con la razón medida, no con una preferencia.

### `NO_TIENE_ADAPTADOR_DE_SOMBRA`

* *Familias:* anafilaxia, bradicardia con mala perfusión, cólico renal y pielonefritis obstructiva, hipoglucemia,
  infección con compromiso respiratorio, trauma con shock.
* *Por qué:* No hay adaptador de sombra: el primer paso no son las trayectorias sino decidir si la familia entra, y
  escribir el adaptador que no existe.

### `TIENE_ADAPTADOR_Y_NO_ESTA_EN_LA_LISTA_DE_FAMILIAS_VIVAS`

* *Familias:* embolia pulmonar, síndrome coronario agudo.
* *Por qué:* Hay adaptador y la familia no está en la lista de familias vivas: abrirla es una decisión que nadie ha
  tomado, y esta línea no la toma.

### `NINGUNA_VIA_COMUN_MUEVEN_SUS_ORDENES`

* *Familias:* asma con limitación al flujo aéreo.
* *Por qué:* Ninguna vía común mueven sus órdenes, según la matriz ya publicada: consolidarla sobre el núcleo común no
  tendría de dónde agarrarse hoy.

## 4 · Lo que esta línea no hizo

- No abrió ninguna familia a la lista de familias vivas de la sombra, no escribió ningún adaptador y no mapeó
  ninguna orden nueva al núcleo.
- No corrió ninguna trayectoria nueva y no sometió nada a revisión.
- No recalculó la matriz de mecanismos: la cita, y dice de dónde.
- No tocó la fisiología, ningún parámetro, ninguna concesión, ninguna instantánea ni ningún registro sellado, y
  `COMMON_CORE_RUNTIME_AUTHORITY` sigue apagada.
- No eligió la familia que sigue: la ordena por una medida y la elección es docente.
- No usó ningún modelo de lenguaje en ninguna ruta.


---

## Apéndice técnico

- **De dónde sale cada columna.** Las variantes y las acciones definitivas, de `clinical_cases.FAMILIES`; los
  adaptadores, de `runtime_shadow_families.ADAPTERS`; la lista de familias vivas, de
  `runtime_shadow.LIVE_FAMILIES`; las vías comunes, **citadas** de docs/PHASE3_MECHANISM_MATRIX.md §4 y §3.3, citado y
no recalculado; las trayectorias ya corridas, de
  `test_next_family_analysis.alternative_trajectories_already_run`, reutilizado.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad, sin reloj y sin jugar ningún encuentro: esta medición es
  de lectura.
- **Huella de lo medido:**

  - `family_priorities_v1` → `4254e4fa0b8bc5a246870e112dc12dd89c0a85f6dbe39ca99b009341d4fa1fbc`

**Sin:** familia nueva abierta a la sombra, adaptador nuevo, orden nueva mapeada, trayectoria nueva, fisiología
nueva, parámetro elegido, autoridad ampliada, pantalla cambiada, IA, puntaje ni piloto.

## Anexo (2026-12-28, `TD-543`) · El alcance de esta cola

La conclusión de arriba —«ninguna familia candidata pasa a la vez las dos medidas»— es cierta **de la cola**, y la cola
excluye antes de ordenar. Medido (`test_family_queue_scope.py`, 15 pruebas):

| familia | cursos distinguibles | compuerta | por qué está fuera de la cola |
|---|---|---|---|
| `anaphylaxis` | 3 | **pasa** | `NO_TIENE_ADAPTADOR_DE_SOMBRA` (escrito y no registrado, `TD-532`) |
| `trauma` | 3 | **pasa** | `NO_TIENE_ADAPTADOR_DE_SOMBRA` (no hay adaptador escrito) |
| `asthma` | 3 | **pasa** | `NINGUNA_VIA_COMUN_MUEVEN_SUS_ORDENES` (0 vías) |
| `bradycardia` | 2 | **pasa** | `NO_TIENE_ADAPTADOR_DE_SOMBRA` (no hay adaptador escrito) |
| `pneumonia` | 2 | **pasa** | `NO_TIENE_ADAPTADOR_DE_SOMBRA` (escrito y no registrado, `TD-532`) |
| `acs` | 0 | rechaza | — (está **en** la cola) |
| `pulmonary_embolism` | 1 | rechaza | — (está **en** la cola) |

**Lo que esto muestra.** Entrar en la cola exige **tener adaptador de sombra**, y el criterio de orden —cuántas vías
comunes mueven sus propias órdenes— sólo tiene valor donde ya lo hay: en las cuatro excluidas por falta de adaptador,
`shared_pathways` es `None`, no cero. La cola premia a las familias cuyos mecanismos **ya están migrados**, de modo que
no puede proponer una que **añadiría** uno.

Y `bradycardia` —la familia que `TD-537` midió como la única de la cola con mecanismo propio nuevo, con **ninguna** de
sus seis acciones mapeada— **pasa la compuerta**. Quedó fuera de esta medición por no tener adaptador, es decir por no
haber migrado todavía lo que la haría valiosa.

**Lo que no se decide aquí.** Ninguna familia se elige ni se abre, ningún adaptador se registra (siguen **seis**) y
ninguna oportunidad se declara. A las dos decisiones abiertas de `TD-353` se añade una tercera: si la cola debe
ordenarse por un criterio que sólo pueden cumplir las familias ya migradas.

