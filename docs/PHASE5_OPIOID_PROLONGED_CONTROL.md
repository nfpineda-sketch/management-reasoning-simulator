# El control prolongado sin tratamiento y la resedación del opioide (2026-12-22)

**Qué es.** La limitación que `TD-302` dejó abierta —«el curso sin tratar de esta familia termina en el minuto 20, así
que los minutos 25 a 60 **no tienen control** con qué compararse» y por eso «el desvanecimiento de la reversión no es
medible»— medida hasta el final, y la **resedación** representada sobre el mismo núcleo.

**Qué no es.** Ninguna persona docente ha revisado ninguna de estas trayectorias. Nada se cableó a ninguna pantalla,
ninguna familia nueva entró a la sombra viva, ninguna autoridad se amplió y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en
`False`.

**La frase que hay que leer antes que cualquier número.** El núcleo común **no tiene semántica terminal**. Una
trayectoria suya más allá del minuto en que la sala se detiene **nunca** significa que el paciente sobrevivió, fue
reanimado o está a salvo: es el mecanismo corriendo sin frontera. Va dentro de cada lectura
(`opioid_prolonged.BEYOND_THE_ROOM`), no en una nota al pie.

**Derivado, no escrito a mano.** Cada cifra sale del arnés y la huella de la §5 lo comprueba.

## 1 · Por qué la sala se detiene en el minuto 20, medido

No es un ajuste de horizonte: es un **estado terminal**. Medido con la misma función que ya publica el alcance de una
familia (`test_next_family_analysis.waiting_ends_because`), sobre los dos casos:

| qué | `opioid_35m` | `opioid_67f` |
|---|---|---|
| alcance pedido | 60 | 60 |
| alcance alcanzado | **20** | **20** |
| turnos que avanzaron el reloj | 4 | 4 |
| turnos que el encuentro **no ejecutó** | 8 | 8 |
| destino de esos turnos | `TERMINAL_NOT_EXECUTABLE` | `TERMINAL_NOT_EXECUTABLE` |
| limitación que el encuentro nombró | `resuscitation_not_modelled` | `resuscitation_not_modelled` |

**Qué significa.** El paciente sin tratar llega a un estado terminal al minuto 20 y a partir de ahí ninguna orden es
ejecutable. Alargar el curso sin tratar **en la sala** exigiría semántica terminal, que es una decisión docente. Por
eso `TD-302` queda abierta por el lado de la sala y cerrada por el lado del mecanismo, y las dos cosas se dicen.

## 2 · El control prolongado, que sí existe en el núcleo

El curso largo no se inventa: es el que el propio núcleo declara, `opioid_migration.LONG_COURSE_MINUTES = 120`. Los
tres brazos llegan a ese minuto y **ninguno se detiene solo**.

| brazo | qué es | de dónde salen sus constantes |
|---|---|---|
| **sin tratar** | el control: el escritor de ahondamiento certificado, solo, todo el curso | `DEEPENING_PER_MIN` (SYNTHETIC_ONLY) |
| **reversión sostenida** | el antagonista desde su minuto comprometido y nunca detenido | `NALOXONE` (SYNTHETIC_ONLY) |
| **resedación** | el antagonista **detenido** y el ahondamiento reanudado | `RECURRENCE` (SYNTHETIC_ONLY) |

**Ninguna magnitud nueva, y es el punto central.** La resedación es el **mismo escritor certificado**
(`OpioidCentralDepression`) declarado **dos veces** con ventanas distintas, más el antagonista con su `stop`. El
núcleo obliga a nombrarla: dos contribuyentes que comparten fuente se rechazan, así que la segunda declaración tiene
que llevar su propia identidad.

## 3 · El desvanecimiento, medido contra **dos** controles

| qué | `opioid_35m` | `opioid_67f` |
|---|---|---|
| se separa de la reversión sostenida en el minuto | **40** | **40** |
| el antagonista se detiene en el minuto | 40 | 40 |
| vuelve al control sin tratar (±0,01) en el minuto | **109** | **92** |
| minutos **por debajo** del control sin tratar | 9 | 27 |
| primer minuto por debajo | 112 | 94 |
| disponibilidad al minuto 120 · sin tratar | 0,2055 | 0,2740 |
| disponibilidad al minuto 120 · reversión sostenida | 0,9524 | 0,9524 |
| disponibilidad al minuto 120 · **resedación** | **0,1813** | **0,1821** |

**El hallazgo, y de quién es.** Un paciente al que se le revirtió y luego resedó termina **por debajo** del que nunca
se trató. No es una elección de esta línea: la tasa de la recurrencia que el núcleo declara (`0,02` por minuto) es
**cuatro veces** la del ahondamiento inicial (`0,005`), y las dos son `SYNTHETIC_ONLY`. Lo que la medición aporta es
que, con esas constantes, el curso cruza el control y queda debajo, y en qué minuto. Si esa relación de cuatro a uno
no es la clínica, lo que hay que revisar es la constante del núcleo, no esta lectura.

**Y por qué nada de esto cabía en la sala.** Los dos minutos que importan —el 40 de la separación y el 92 o el 109 del
reencuentro— están **fuera** del alcance de 20 minutos. El desvanecimiento no es que fuera difícil de medir en la
sala: es que ocurre entero después de que la sala se detiene.

## 4 · Ninguna orden alcanza la resedación, y eso es un hueco de **mapeo**

| qué | medido |
|---|---|
| adaptador | `opioid/P3-141L` |
| órdenes mapeadas | `naloxone`, `oxygen` |
| lo que el mapeo **no lee** de la naloxona | `dose_mg`, `route` |
| una orden que **detenga** la reversión | **ninguna** |
| `naloxone_infusion` | hueco declarado: «the certified reversal is one signal with one committed rate» |

La reversión certificada es **una**, con **una** tasa comprometida; una segunda dosis se declara y no se construye dos
veces. De modo que la resedación es **representable** en el núcleo y **no alcanzable** desde ninguna orden que un
residente pueda escribir. La distinción importa: lo que falta no es fisiología, es un mapeo —y mapearlo exige decidir
qué parte de la farmacología de la naloxona entra en el modelo, que es una decisión docente.

## 5 · Lo que esta línea no hizo

- No tocó la fisiología: ni un parámetro elegido o calibrado, ni `clinical_core/`, ni el lector, ni
  `family_parser.py`, ni `active_order_context.py`, ni `validation/`, ni los baselines, ni ningún registro sellado.
- No alargó el curso sin tratar de la sala ni añadió semántica terminal.
- No registró ninguna familia, no amplió ninguna autoridad y no cambió ninguna pantalla.
- No sometió ninguna trayectoria a revisión y no dice de ninguna conducta que estuviera bien o mal.
- No usó ningún modelo de lenguaje en ninguna ruta.

---

## Apéndice técnico

- **Dónde vive.** `phase5_families/opioid_prolonged.py`, fuera de `clinical_core/` y fuera del censo de módulos raíz
  de la aplicación (un paquete no entra en él). Pruebas: `test_phase5_opioid_prolonged.py`, **26**.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad y sin reloj; dos corridas del mismo brazo dan lo mismo y una
  prueba lo compara.
- **Deuda que este documento toca.** `TD-302` (medida por el lado del mecanismo, abierta por el lado de la sala) y la
  que esta línea abre: `TD-390`.
- **Huella de lo medido:**

  - `opioid_prolonged_control_v1` → `96181d07e6e1c31722419ae46a3108968fb529f28af26ff74038815f461cb5a7`

**Sin:** fisiología nueva, magnitud elegida, familia registrada, autoridad ampliada, pantalla cambiada, registro
sellado, revisión humana, IA, puntaje ni piloto.
