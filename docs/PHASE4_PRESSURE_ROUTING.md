# Fase 4 · El primer lote experimental de enrutado del dominio de presión (2026-12-22)

**Estado: implementado y probado; nada validado clínicamente, ninguna autoridad ampliada, ninguna pantalla
cambiada.** La decisión docente de hoy autorizó «abrir el primer lote experimental de enrutado N1» empezando por un
subconjunto de bajo riesgo entre los 69 sitios que `docs/PHASE3_INTEGRATION_COST.md` midió. Esto es ese lote, con la
interfaz por la que pasa, la comparación con el núcleo común, la comprobación de que la pantalla no cambió y el
interruptor que lo revierte.

`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y se lee, no se afirma. Ninguna de las diez condiciones de la
compuerta de la autoridad acotada se tocó: `granted` sigue siendo `False` con sus diez condiciones evaluadas.

## 1 · La interfaz fisiológica explícita

`physiology_view` es, para el dominio de presión (`sbp`, `dbp`, `map`), lo que `observable_view.py` es para la
palabra de la consciencia: una función por la que **cada lector pide el valor para sí mismo**, nombrándose.

```python
import physiology_view as _physiology_view
sbp = _physiology_view.pressure_for(state, "sbp", "resuscitation_room.py::monitor_html", "—")
```

Cuatro reglas, estructurales y no prometidas:

1. **Por omisión no hay vista.** Con el interruptor apagado —el estado de omisión— `pressure_for` devuelve **el
   mismo objeto** que el estado guarda: identidad `is`, no igualdad. `required_pressure_for` levanta el **mismo**
   `KeyError`, con la misma clave, que levantaba `state["observable"][campo]`. La interfaz no construye nada, así
   que no hay nada que pueda comportarse distinto.
2. **La procedencia va dentro del valor, no al lado.** Con el interruptor encendido el valor es una subclase de
   `int` o de `float`: vale lo mismo, se imprime igual (`str`, `repr`, f-string), entra en la misma aritmética y en
   el mismo JSON, y además sabe de qué motor viene. No viaja en un campo paralelo que alguien pueda olvidar de
   copiar. Lo que no puede llevarla dentro —`None`, un texto, un booleano— se devuelve **tal cual** y
   `engine_of()` dice que no la lleva, en vez de inventarle una.
3. **El eje de procedencia no es nuevo.** Las etiquetas de motor son, literalmente, las de
   `test_physiology_provenance.ENGINES`, y una prueba falla si dejan de ser idénticas. La procedencia **heredada**
   sigue derivándose donde ya se derivaba —del caso, de la orden y de lo que la familia declara modelar, a partir de
   `TD-227`—: esta vista declara el **motor de registro**, que es el eje que un lector necesita para no presentar
   como del núcleo algo que escribió el motor heredado.
4. **Ningún lector puede ver el valor del núcleo común.** `COMMON_VIEW_READERS` está **vacío** y
   `common_view_problems()` nombra además que el resto del dominio sigue sin enrutar. Las dos cosas sólo cambian por
   una decisión docente; ninguna bandera, configuración ni superposición las abre.

**De qué motor viene el valor que el estado guarda.** `engine_of_state()` lee el **ancla de procedencia durable**
que un compromiso real de la autoridad escribe en el propio estado (`phase3_authority_anchor`), **por clave y sin
importar la capa**: leer una clave de un diccionario no es un cruce hacia el núcleo. Es conservadora y falla hacia
el motor heredado —el único con autoridad en tiempo de ejecución—: dice `CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY`
sólo si el ancla nombra el minuto del estado, cubre ese campo y su valor comprometido es el que el estado tiene.
Límite declarado: **no verifica el digesto del ancla**, que es trabajo de la capa que la escribe.

La vista **no importa nada del repositorio**: sólo `os`, `types` y `typing`. Por eso no es un cruce nuevo hacia
`clinical_core` y no pertenece a la capa declarada de la Fase 3, cuyo digesto llevan los artefactos ya publicados.
Es un **paquete** y no un módulo de la raíz porque un registro sellado fija en 351 el número de módulos raíz sin
prefijo `test_`, y un módulo con ese prefijo es, por convención de este repositorio, uno que ningún módulo del
tiempo de ejecución importa —y a esta vista la importan `app.py`, `clinical_physiology.py` y
`resuscitation_room.py`—. El conteo sigue en **351** y una prueba lo comprueba.

## 2 · El lote: cinco lectores, y por qué ésos

No se eligieron a gusto. Salen de dos criterios derivados, y cada uno se vuelve a aplicar en una prueba.

**Grupo A · el subconjunto de menor riesgo del orden ya publicado (4 sitios).** De los **69** sitios de
`N1_PANTALLA` del commit base, los que cumplen las dos condiciones de menor riesgo:

- `dependientes == 0`: ninguna función los llama, ni transitivamente, así que el enrutado no se propaga por el
  grafo de llamadas;
- módulo **fuera** de la capa declarada de la Fase 3 (`runtime_shadow.LAYER_SOURCES`): enrutar un módulo de esa capa
  obligaría a que esta vista entrara en ella y movería el digesto de capa que llevan los artefactos ya publicados.

Son los sitios 4 a 7 del orden publicado: `app.py::_perfusion_response_direction` y los tres de
`clinical_physiology.py` (`amiodarone_transition`, `apply_natural_disease`, `cardioversion_transition`). Los sitios
1, 2, 3, 8 y 9 —los cinco de `runtime_authority.py` y `runtime_authority_pair.py`— quedan fuera por la segunda
condición, y es la única razón por la que el lote no empieza por el primero de la lista.

**Grupo B · el lector que un encuentro real ejecuta (1 sitio).** `TD-311` dejó dicho que «pantalla» es una **cota
superior** y que saber cuáles cambiarían algo visible exige **ejecutar la aplicación**. Este ciclo la ejecutó, con un
perfilador, sobre dos encuentros completos. El resultado está en el apartado 3 y obliga a añadir un criterio: sin un
lector que de verdad se ejecute, comprobar que la pantalla no cambió no comprueba nada. El grupo B es el sitio de
`N1_PANTALLA` con **menos dependientes** que un encuentro ejecuta: `resuscitation_room.py::monitor_html`, la NIBP del
monitor de cabecera, 4 dependientes frente a los 27 del otro ejecutado.

## 3 · Hallazgo material: de los 67 sitios de pantalla, un encuentro ejecuta **dos**

Medido con `sys.setprofile` y `threading.setprofile` —AppTest corre el guion en otro hilo— sobre dos encuentros
completos en entornos sintéticos sin red, **sobre el árbol con el grupo A ya enrutado**, que es donde la medición
tenía que hacerse para decidir el grupo B: 119 sitios en total y 67 en `N1_PANTALLA`. Los dos encuentros son: hemorragia digestiva (`gi_bleed_57m`, 13 pasos: llegada, orden retenida con
sus campos, pregunta, examen, transfusión, norepinefrina a 8 mcg/min, estudios, tres reevaluaciones y cierre) y
síndrome coronario agudo (`acs_61m_posterior`, los 16 pasos del perfil del repositorio).

| | GI | ACS |
|---|---|---|
| funciones distintas del árbol ejecutadas | 1362 | 1426 |
| sitios de `N1_PANTALLA` ejecutados (de los 67 de entonces) | **2** | **2** |
| `resuscitation_room.py::monitor_html` | 25 llamadas | 29 llamadas |
| `encounter_generator.py::generate_encounter` | 1 llamada | 1 llamada |
| sitios del grupo A ejecutados | **0** | **0** |
| sitios de cualquier nivel ejecutados (de los 119 de entonces) | **20** | — |

Y los veinte que sí se ejecutan en el encuentro de GI están donde la medición de coste los puso: siete en
`family_engine.py` (sellado, `N4`), los dos lectores de la persistencia (`app.py::learner_vitals_snapshot` y
`app.py::management_state_snapshot`, `N3`), `clinical_cases.py::_from_catalog` (el sitio más caro del árbol) y
`cognitive_generator.py::generate_cognitive_encounter`.

**Lo que esto dice, y hay que decirlo entero:** lo que el residente ve sale de los sitios **caros**, y los baratos
son baratos en parte porque **nada los ejecuta**. Del grupo A, uno —`app.py::_perfusion_response_direction`— es
código que `app.py` no llama, cosa que la auditoría previa a la autoridad de GI ya había clasificado como tal, y los
otros tres son del motor de casos generados, al que un encuentro del banco no entra. Enrutarlos preserva el
comportamiento, y lo preserva **trivialmente donde no se ejecutan**: ésa es exactamente la razón por la que el lote
lleva además el grupo B.

## 4 · La comparación: el núcleo común al lado del motor heredado, en sombra y sin autoridad

`compare()` pone los dos valores lado a lado, **declara los dos motores** y nunca devuelve el del núcleo como el
valor del lector (`shown_to_the_reader` lo dice y no hay rama que lo cambie). Una comparación mal formada —campo que
no es del dominio, lector no enrutado, valor que no es un número, mezcla sin declarar, declaración de un motor del
que no trae valor— **falla cerrado y nombra el campo**. Nueve controles negativos la ejercitan.

Medida sobre las **veinte trayectorias certificadas y almacenadas** que el lector docente real carga y verifica
—ningún valor lo calcula esta capa—, en sus **160** puntos de decisión:

- coinciden exactamente: **14** de 160;
- diferencia máxima absoluta: **0,5 mmHg**; mediana: 0,3 mmHg; ninguna por encima de 1 mmHg;
- es decir: en el canal de presión los dos motores coinciden **dentro del redondeo con que la sala muestra el
  valor** (la sala muestra un entero y el núcleo una décima). Concuerda con lo que la etapa 3B ya había hallado: la
  presión es **una sola fuente**, y la divergencia entre motores es una divergencia de transfusión que se ve en la
  frecuencia cardíaca, la respiratoria y el relleno, no aquí.

La mezcla pasa además por la compuerta que ya existía: una prueba construye las dos lecturas con
`test_physiology_provenance.reading()` y las presenta con `present(..., declares=[heredado, sombra])`, y comprueba
que **sin declarar** los dos motores la presentación no sale.

## 5 · El impacto real en la pantalla, verificado corriendo la aplicación

Con la skill `ux-antes-despues` del repositorio: dos árboles aislados (base `75c6d06` y árbol de trabajo), bases
sintéticas, sin red ni credenciales, autoprueba de red bloqueada y **0 intentos de salida** en cada corrida.

| | ACS · 16 pasos | GI · 13 pasos |
|---|---|---|
| caracteres de texto visible comparados | 1 030 214 | 562 203 |
| texto visible idéntico, carácter por carácter | **sí** (mismo sha256) | **sí** (mismo sha256) |
| estado clínico por paso idéntico | sí | sí |
| eventos por paso idénticos | sí | sí |
| hechos clínicos visibles nuevos | 0 | 0 |
| rutas que difieren | 776 | 586 |
| las mismas rutas al comparar el base consigo mismo | **776** | **586** |
| rutas que difieren sólo en el candidato | **ninguna** | **ninguna** |

El control del mismo árbol corrido dos veces es lo que hace legible el número de diferencias: son identificadores
aleatorios y relojes de pared —`order_id`, `submission_id`, `id`, `form_id`, `received_at`, `started_at`,
`finished_at`— y **el conjunto de rutas que difieren es exactamente el mismo** comparando el base consigo mismo que
comparando el base con el candidato. Ninguna es clínica.

**Y con la vista encendida también.** Las mismas dos corridas con `MRS_PHASE4_PRESSURE_VIEW=routed` ejecutan la
vista de verdad —**50** llamadas en GI y **58** en ACS, todas con el valor envuelto— y el texto visible sigue siendo
**idéntico al del base**, con el mismo conjunto de rutas que el control. Es la comprobación que el grupo A no podía
dar: aquí el lector enrutado es el monitor que el residente mira, y se ejecuta.

## 6 · La reversión

`MRS_PHASE4_PRESSURE_VIEW`, un interruptor del operador **apagado por omisión**. Sin valor, vacío o desconocido es
`off`; sólo `routed` lo enciende, y **un Secret del despliegue no lo enciende** —la misma comprobación que
`runtime_shadow.mode()` hace, porque Streamlit copia cada clave escalar de `secrets.toml` al entorno—. Con él
apagado la vista devuelve el objeto que ya estaba en el estado y no construye nada.

La prueba de que apagado el árbol se comporta **como antes** no es el interruptor: es la comparación contra el
commit base, función por función. Las funciones del base se extraen de su propia fuente y se ejecutan al lado de las
de hoy, con la misma semilla:

- `app.py::_perfusion_response_direction`: 36 eventos (presiones que suben, bajan, no cambian, ausentes, estados
  vacíos), con el interruptor apagado y encendido;
- las tres transiciones de `clinical_physiology.py`: 20 estados × 6 llamadas × 2 estados del interruptor, con el
  resultado **y el estado resultante** comparados campo a campo, y comprobando que lo que queda escrito en el estado
  es un `int` normal y no el portador;
- `resuscitation_room.py::monitor_html`: 13 observables × 2 idiomas × 2 estados del interruptor, comparando el
  **HTML completo** del monitor.

## 7 · Las compuertas, leídas

| compuerta | valor hoy |
|---|---|
| `COMMON_CORE_RUNTIME_AUTHORITY` | `False` |
| `runtime_authority.gate` | `granted: False`, 10 condiciones evaluadas |
| `physiology_view.COMMON_VIEW_READERS` | vacío |
| `physiology_view.UNROUTED_DOMAIN_READERS_REMAIN` | `True` |
| módulos raíz de la aplicación | 351 |
| lectores del dominio de presión enrutados | 5; el censo mide hoy 118 sitios y 116 siguen sin enrutar |

## 8 · Lo que esto NO hizo

- **No amplió ninguna autoridad** y no abrió ninguna compuerta; no tocó ninguna concesión ni instantánea.
- **No cambió lo que ve el residente**: el texto visible es idéntico, carácter por carácter, en los dos encuentros
  medidos, con la vista apagada y encendida.
- **No tocó la persistencia** (`app.py::learner_vitals_snapshot`, `app.py::management_state_snapshot`, nivel `N3`),
  ni `clinical_core/`, ni el lector de órdenes, ni `family_parser.py`, ni `active_order_context.py`, ni
  `validation/`, ni los baselines, ni ningún registro sellado de `docs/revision/`.
- **No hay fisiología nueva**, ningún parámetro elegido ni calibrado, ningún puntaje y **ninguna llamada de IA**.
- No enrutó ningún lector de los niveles `N2`, `N3` ni `N4`, que son los que la medición de la etapa anterior
  encontró caros y los que —según el apartado 3— de verdad se ejecutan.

## 9 · Decisiones que esto deja planteadas y no toma

1. **Si el segundo lote se elige por coste o por ejecución.** El apartado 3 dice que no son el mismo orden: los
   sitios baratos casi no se ejecutan y los que pintan la pantalla son caros. Recomendación: que el criterio de
   ejecución sea una **columna más** de la medición de coste, y que el segundo lote salga de cruzar las dos.
2. **Si un lector del encuentro debe recibir el estado en vez del observable.** `monitor_html` recibe el observable,
   así que la vista no le puede decir qué motor escribió el valor y responde heredado
   (`READERS_WITHOUT_THE_STATE`). Cambiar la firma de un lector de la pantalla es una decisión arquitectónica y no
   se toma enrutando.
3. **Qué hacer con el código muerto que el orden publicado pone primero.** `app.py::_perfusion_response_direction`
   no lo llama nadie. Enrutarlo fue barato y correcto según el criterio, y no acerca nada a ninguna pantalla.
4. **Cuándo deja de ser cierto `UNROUTED_DOMAIN_READERS_REMAIN`**, que es la condición estructural por la que hoy
   ningún lector puede ver el valor del núcleo común. Mientras queden 116 sitios sin enrutar, no es una decisión
   que haga falta tomar.

## Apéndice · cómo se reproduce

- Interfaz: `physiology_view/__init__.py`. Pruebas: `test_phase4_pressure_view.py` (**24**, verdes con la vista
  previa de certificación).
- Medición de qué se ejecuta: los dos perfiles de la skill `ux-antes-despues` con un envoltorio que enciende el
  interruptor y cuenta las llamadas, fuera del repositorio.
- Comparación ANTES/DESPUÉS: `equivalencia.py correr` en cada árbol y `equivalencia.py comparar`, más el control del
  mismo árbol corrido dos veces, que es lo que calibra el número de diferencias.
- Censos actualizados: `docs/PHASE3_INTEGRATION_COST.md` y `docs/PHASE3_PHYSIOLOGY_PROVENANCE.md` se **regeneraron
  con sus propios arneses**, porque enrutar mueve la medición que publican: los sitios bajaron de 121 a **118**
  —tres desaparecieron del censo y dos de los cinco enrutados siguen contando, porque la ESCRITURA en el campo vivo
  también es un subíndice y esa medida cuenta nodos, no contextos de lectura— y los enrutados subieron de 0 a 5. En
  `test_integration_cost_analysis.py` se derivó además la frase que comparaba los dos censos con dos cifras escritas
  a mano («un módulo y tres lecturas»), que el enrutado volvió falsa. Las huellas anteriores quedan nombradas en
  `test_phase3_physiology_provenance.py`.
