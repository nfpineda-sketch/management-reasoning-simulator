# La transición hacia el paro circulatorio

*2026-12-28 · `test_circulatory_arrest_transition.py` (11 pruebas) · sólo lectura, sin elegir ninguna magnitud*

El mandato pide profundizar en «la transición hacia el paro circulatorio». Esto lo mide. Declara la Enmienda 2 sobre
**copias** del perfil, con los tres testigos que ya existen y están ratificados sólo para desarrollo, y lee. No toca
`clinical_core/`, no elige ningún parámetro y no escribe ningún registro.

---

## 1 · La ruta blanda sí es alcanzable, y lo que la retrasa es el tiempo

`TD-468` registra que la regla del colapso está apagada por omisión, con **0 de 10** casos que la declaren. Eso es
cierto **del encuentro**: en los 60 minutos que usan las diez corridas publicadas la señal del colapso es **0 en las
diez**, medido. Pero la razón no es un mecanismo que falte. **Es el tiempo.**

La hemorragia digestiva sin tratar, estirada, recorre la transición completa:

| minuto | perfusión | entrega | fallo perf. | fallo entr. | señal | carga | salida | SBP | estado |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 1,0000 | 1,0000 | 0 | 0 | 0 | 0 | 1,0000 | 88 | `NONE` |
| 60 | 0,8252 | 0,8219 | 0 | 0 | 0 | 0 | 0,8252 | 73 | `NONE` |
| 120 | 0,6579 | 0,6485 | 0 | **0,4059** | 0 | 0 | 0,6579 | 58 | `NONE` |
| 180 | 0,4925 | 0,4786 | **0,2873** | 1,0000 | 0,2873 | 0,2521 | 0,4925 | 43 | `NONE` |
| 240 | 0,3242 | 0,3097 | 1,0000 | 1,0000 | 1,0000 | 0,9996 | 0,3242 | 29 | **`ESTABLISHED`** |
| 300 | 0,1487 | 0,1393 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 0,1487 | 13 | `ESTABLISHED` |
| 348 | 0,0007 | 0,0006 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 0,0007 | 0 | `ESTABLISHED` |

Los cruces exactos, idénticos en los dos casos:

- el canal de **entrega** abre en el minuto **85**;
- el de **perfusión**, en el **160**;
- `IMPENDING` en el **190**;
- `ESTABLISHED` en el **209**.

**El veredicto no depende del testigo**: los tres llegan a `ESTABLISHED` y separan sólo el cuándo.

---

## 2 · Lo que lo retrasa es la conjunción, y es la regla que las personas docentes eligieron

El colapso blando lee `min(fallo de perfusión, fallo de entrega)` —A2-FD-018—: hacen falta los **dos** canales a la
vez, y el máximo, que dejaría que uno solo bastara, es exactamente lo que se rechazó. Por eso la conjunción abre con
el **segundo** canal, 75 minutos después del primero.

Y por eso **los dos opioides no pueden colapsar**, por mucho que caiga su saturación: llevan su canal de entrega al
fallo **total** (1,0000) y su perfusión **nunca** falla. Medido en el horizonte del encuentro:

| corrida | mín. perfusión | mín. entrega | máx. fallo perf. | máx. fallo entr. | máx. señal |
|---|---|---|---|---|---|
| `opioid_35m` | 1,0000 | **0,3051** | 0,0000 | **1,0000** | 0,0000 |
| `opioid_67f` | 1,0000 | 0,4431 | 0,0000 | 1,0000 | 0,0000 |
| `gi_bleed_57m` / `72f` | 0,8252 | 0,8219 | 0,0000 | 0,0000 | 0,0000 |
| `acs_70f_left_main` | 0,9270 | 0,8884 | 0,0000 | 0,0000 | 0,0000 |
| `pulmonary_embolism_33f` | 0,9000 | 0,8625 | 0,0000 | 0,0000 | 0,0000 |
| las otras cuatro | ≥ 0,9370 | ≥ 0,8465 | 0,0000 | 0,0000 | 0,0000 |

La hemorragia es el **único** caso que mueve las dos coordenadas. Es coherente con `TD-520`: allí la consciencia del
opioide progresaba por la carga sistémica, que lee **un** canal; el colapso exige los dos.

---

## 3 · `ESTABLISHED` se alcanza y no tiene consecuencia

El estado dura **140 minutos** —del 209 al 348— con el **pulso presente** todo el tiempo y la presión cayendo de 29 a
**0 mmHg**. Durante esos 140 minutos no pasa nada: no hay transición terminal, no hay paro, no hay nada que el estado
produzca. **Se alcanza, se queda, y no significa nada todavía.**

---

## 4 · El núcleo rehúsa, y lo rehúsa bien

En el minuto **349** la salida efectiva llega a cero con el pulso presente, y el núcleo **detiene la corrida**:

> `minute 349: effective output reached zero while a pulse is present and no declared terminal transition applied (the
> collapse rule is off or its criterion is not met; threshold and dwell are TBD), so the run stops instead of showing a
> pulse and a blood pressure without output`

Es una **frontera declarada**, no un resultado callado: el núcleo dice el minuto, dice qué pasó, dice que el umbral y
la permanencia están por decidir, y se niega a mostrar un pulso y una presión sin gasto. Eso es lo correcto, y nombra
con precisión la decisión que falta.

---

## 5 · La ruta dura no tiene escritor

En todo `clinical_core/` la **única** línea que asigna `pulse_present=False` es el **lector** de `derived.py:1994`.
Ningún contribuidor puede apagar el pulso. La ruta dura del predicado —«sin pulso es inmediato y estructuralmente
suficiente»— existe, está escrita, y **nada puede activarla**.

---

## 6 · Una observación lateral que confirma lo ya registrado

Las dos hemorragias son **idénticas en cada coordenada relativa** a lo largo de los 348 minutos y difieren sólo en la
presión absoluta (88 contra 98 mmHg al llegar). Confirma que la presión es **una sola fuente** escalada por el arribo
de cada paciente, como ya decía el cierre de la etapa 3B.

---

## Lo que esto NO es

Ni una decisión de encender la regla del colapso, ni una elección de testigo, ni una propuesta de umbral o de
permanencia, ni validación clínica. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, los tres testigos siguen siendo
testigos y nadie ha revisado estas trayectorias.

## Lo que queda a decisión docente

1. **Qué debe hacer `ESTABLISHED`.** Hoy se alcanza y dura 140 minutos sin consecuencia. El núcleo mismo dice que el
   umbral y la permanencia están por decidir.
2. **Si la ruta dura debe tener un escritor**, y cuál: qué puede apagar el pulso de un paciente.
3. **Si la conjunción debe seguir siendo el mínimo** en todo contexto. Está decidida (A2-FD-018) y la medición muestra
   su costo: un paciente en fallo **total** de entrega, con la presión intacta, no colapsa. Puede ser correcto —es
   justamente el opioide, que se trata con naloxona y ventilación, no con vasopresores—, pero conviene que la
   decisión se tome **viendo** ese caso.
4. **Si un encuentro debe poder llegar a esto.** A 60 minutos no llega ninguno; el primer cruce está a 190. Si la
   transición debe ser alcanzable en un encuentro, lo que hay que decidir es la **escala temporal**, no el mecanismo.

## Anexo (2026-12-28) · Quién liga la conjunción, minuto a minuto

Las cuatro preguntas de `TD-521` siguen abiertas. Esta medición no contesta ninguna: añade la evidencia que a la
primera —si la conjunción debe seguir siendo el mínimo— le faltaba. Los cruces ya estaban medidos; **quién liga** la
conjunción en cada minuto, no.

Con el mínimo, la extremidad que liga es la **menos** fallada: el freno, no la que falla antes. Medido sobre los 349
minutos del curso sin tratar, en los dos casos y los tres testigos (`test_collapse_binding_limb.py`, 49 pruebas):

| | `LOW` | `CENTER_REFERENCE` | `HIGH` |
|---|---|---|---|
| minutos que liga la **entrega** | **0** | **0** | **0** |
| minutos que liga la **perfusión** | **146** | **146** | **146** |
| primer minuto de la ventana | 103 | 85 | 68 |
| empates en 0 | 103 | 85 | 68 |
| empates en 1 | 100 | 118 | 135 |
| empates intermedios | 0 | 0 | 0 |

Los dos casos dan las seis columnas idénticas, como `FD-3B` ya había medido por otra vía.

**Lo que se lee de ahí.** La conjunción hace trabajo durante 146 minutos, en un solo tramo continuo, y **todo** ese
trabajo lo hace **una sola** de sus dos extremidades. El testigo mueve la ventana y **no** cambia su largo, de modo que
el ancho en que la conjunción importa no es algo que el testigo gradúe: sale de la fisiología. El máximo —la regla que
las personas docentes rechazaron— habría dejado la señal en manos de la entrega durante todo el curso.

**Lo que no se decide aquí.** Si el mínimo debe seguir siendo la regla. Nada se encendió, ningún testigo se eligió,
ningún umbral se propuso y `clinical_core/` quedó intacto.

### Por qué la entrega no liga (2026-12-28, `TD-541`)

El anexo anterior midió **que** no liga. Esto mide **por qué**, y la razón alcanza a las seis familias migradas, no sólo
a la hemorragia (`test_collapse_limb_dominance.py`, 28 pruebas).

| | `LOW` | `CENTER_REFERENCE` | `HIGH` |
|---|---|---|---|
| umbrales de la **perfusión** (normal / grave) | 0,50 / 0,30 | 0,55 / 0,35 | 0,60 / 0,40 |
| umbrales de la **entrega** (normal / grave) | 0,70 / 0,45 | 0,75 / 0,50 | 0,80 / 0,55 |
| margen que la entrega necesitaría sobre la perfusión | +0,15 a +0,50 | +0,16 a +0,20 | +0,15 a +0,25 |
| máximo real de `entrega − perfusión` en las diez corridas |   | **+0,00000** |   |

Los umbrales de la entrega están **por encima** de los de la perfusión, así que su falla sólo sería la menor si la
entrega relativa corriera muy por encima de la perfusión relativa. **Nunca lo hace**: el máximo de la diferencia es
exactamente cero —el arranque compartido en 1,0— y por lo demás es negativa, tanto en los sesenta minutos de las diez
corridas como en los 349 del curso sin tratar.

Ninguna de las dos condiciones basta por sí sola, y eso está comprobado: con la entrada bastante por encima la entrega
**sí** ligaría, y con las dos entradas iguales **nunca**.

**Lo que esto corrige de la lectura anterior.** Los **146 minutos** invariantes **sí** son de GI: dependen de que aquí
las dos entradas casi coincidan (≤ 0,0033 a sesenta minutos, ≤ 0,0149 en el curso entero), de modo que el testigo, que
traslada los cuatro umbrales por el mismo +0,05, mueve los dos extremos de la ventana los mismos minutos. En el opioide
las dos entradas difieren hasta **0,77**. Que la entrega no ligue es general; que la ventana mida 146 no lo es.

**Lo que no se decide aquí.** Si el mínimo sigue siendo la regla, si los umbrales de la entrega deben bajar, o si la
conjunción sobra. Nada se encendió, ningún testigo se eligió y `clinical_core/` quedó intacto.
