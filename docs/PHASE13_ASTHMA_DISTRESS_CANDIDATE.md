# Fase 13 · el candidato de impulso respiratorio por distrés del asma

**Alcance.** Cierra la medición que `TD-831` dejó abierta: qué le pasa al signo de la PaCO₂ del asma con cada
testigo del candidato de distrés, y por qué la compuerta de fidelidad sigue rechazando sus casos. Es el
entregable que el apartado 8 del mandato nocturno del 2026-12-30 autoriza («**desarrolla candidatos de impulso**
**respiratorio por distrés en asma**»). No cubre la hemorragia digestiva ni `candidate_lab/`, que son de otra línea.

**Lo que este ciclo NO hace.** No elige ni calibra ningún testigo; no declara ninguna ganancia ni ningún distrés
en ningún perfil ni en ningún caso del banco; no edita `clinical_core/` —el candidato se aplica sobre copias—;
no abre ninguna enmienda del linaje; no amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en
`False`); no toca el lector, el banco, `validation/`, los baselines ni ningún registro sellado; y no cambia lo
que ve el residente.

**Dónde está la medición.** `test_asthma_distress_candidate_analysis.py` (capa de **sólo lectura**, prefijo
`test_` a propósito para quedar fuera del censo de módulos raíz) y su arnés `test_asthma_distress_candidate.py`.
Huella de `measured()`: `991328d1e5b1694f5f101ea473396054adc4be2f3560ab3df5b1a0b7db5fda4a`.

---

## 1 · Las dos entradas son una sola, y por eso la región va en el producto

El núcleo compone el impulso respiratorio sumando términos excitatorios **antes** de la saturación, y el término
del distrés es exactamente `ganancia × distrés` (`clinical_core.derived._composition`). De modo que la ganancia
—una constante del modelo— y el distrés de llegada —una cantidad del paciente— **no son identificables por**
**separado**: sólo su producto lo es.

| par (ganancia, distrés) | producto | PaCO₂ de `asthma_24f` |
|---|---|---|
| (2,0 · 5,0) | 10,00 | 37,6067 |
| (1,0 · 10,0) | 10,00 | 37,6067 |
| (0,5 · 20,0) | 10,00 | 37,6067 |

Los tres dan el **mismo** arribo, cifra por cifra. Dar una región de la ganancia sin decir el distrés prometería
una precisión que la física del núcleo no tiene, así que **la región se da en el producto**.

## 2 · De dónde salen los extremos, que esta capa no escribe

| extremo | valor | de dónde |
|---|---|---|
| ganancia, mínima | 1,0 | `clinical_core.respiratory_distress.RESPIRATORY_GAIN y OTHER_GAINS[0] (SYNTHETIC_ONLY)` |
| ganancia, máxima | 2,0 | la misma |
| distrés, rejilla | 0,0 · 2,5 · 5,0 · 10,0 | `clinical_core.respiratory_distress.DISTRESS_GRID (SYNTHETIC_ONLY)` |
| **producto máximo de la envolvente** | **20,0** | el producto de los dos máximos |

Es el mismo camino que recorrió la única familia que ya declara el lector, la infección febril
(`phase5_families.febrile_infection`): leer los extremos del núcleo en vez de escribir una magnitud nueva.

## 3 · El hallazgo que ordena todo: el error de la PaCO₂ es, entero, un error de la frecuencia

La eficiencia mecánica de llegada que el banco declara **ya codifica** el par (FR autorizada, PaCO₂ autorizada).
Puesta la FR del modelo en la FR que el banco autoriza, el error de la PaCO₂ cae a **0,000 exacto**:

| caso | FR autorizada | FR del modelo | PaCO₂ autorizada | PaCO₂ en la FR autorizada | error |
|---|---|---|---|---|---|
| `asthma_49m` | 30,0 | 16,00 | 51,0 | 51,000 | **0,000** |
| `asthma_24f` | 34,0 | 21,65 | 31,0 | 31,000 | **0,000** |

El candidato ataca, pues, **la única causa que hay** y no una correlación. Es también lo que protege la
limitación que `TD-606` registró: la ganancia no se deriva de la obstrucción, que la literatura no respalda.

## 4 · Los tres testigos, y qué le hace cada uno al signo

Los nombres son los de siempre y el centro **no es una calibración**: es el punto medio de la región, puesto por
simetría. Cada testigo es un par de los extremos que el núcleo publica.

| testigo | ganancia | distrés | producto |
|---|---|---|---|
| `LOW` | 1,0 | 2,5 | 2,50 |
| `CENTER_REFERENCE` | 1,5 | 5,0 | 7,50 |
| `HIGH` | 2,0 | 10,0 | 20,00 |

**La medición, en el punto comprometido (`midpoint`):**

`asthma_49m` · el banco declara **51,0 mmHg** (hipercápnico)

| testigo | producto | PaCO₂ | error | lado de 40 | signo del banco | compuerta |
|---|---|---|---|---|---|---|
| `UNSET` | — | 95,625 | +44.625 | hipercápnico | **sí** | rechaza |
| `LOW` | 2,50 | 83,247 | +32.247 | hipercápnico | **sí** | rechaza |
| `CENTER_REFERENCE` | 7,50 | 68,062 | +17.062 | hipercápnico | **sí** | rechaza |
| `HIGH` | 20,00 | 51,400 | +0.400 | hipercápnico | **sí** | **acepta** |

`asthma_24f` · el banco declara **31,0 mmHg** (hipocápnico)

| testigo | producto | PaCO₂ | error | lado de 40 | signo del banco | compuerta |
|---|---|---|---|---|---|---|
| `UNSET` | — | 48,692 | +17.692 | hipercápnico | **no** | rechaza |
| `LOW` | 2,50 | 44,874 | +13.874 | hipercápnico | **no** | rechaza |
| `CENTER_REFERENCE` | 7,50 | 39,531 | +8.531 | hipocápnico | **sí** | rechaza |
| `HIGH` | 20,00 | 32,628 | +1.628 | hipocápnico | **sí** | rechaza |

**El signo sólo estaba invertido en un caso**, `asthma_24f`: `asthma_49m` ya salía hipercápnico como su banco,
con la magnitud muy equivocada. De los tres testigos, **`CENTER_REFERENCE` y `HIGH` corrigen ese signo** y
`LOW` no. El cruce exacto está medido: el producto que lleva `asthma_24f` a 40 mmHg es
**6,96**, muy por debajo del máximo de
20,0 que la envolvente permite. Para `asthma_49m` el umbral funciona al revés: el
producto debe quedar **por debajo** de 55,18
para no volverlo hipocápnico, y la envolvente ya lo garantiza.

### 4.1 · Los tres testigos que `TD-606` publicó: medidos, y no borrados

`TD-606` publicó las ganancias 0,10 · 0,30 · 0,60. Medidas en el extremo
superior de la rejilla de distrés —el producto más grande
que cada una puede dar— **ninguna corrige el signo que está invertido** y **ninguna abre la compuerta**:

| ganancia de `TD-606` | producto máximo | PaCO₂ de `asthma_24f` | lado de 40 |
|---|---|---|---|
| `LOW` = 0,10 | 1,00 | 47,042 | hipercápnico |
| `CENTER_REFERENCE` = 0,30 | 3,00 | 44,221 | hipercápnico |
| `HIGH` = 0,60 | 6,00 | 40,891 | hipercápnico |

La razón está medida: las tres ganancias se razonaron para el camino **simpático**, donde el incremento está
topado por la reserva cronotrópica (0 a 1); en el camino **respiratorio** quedan por debajo de la propia sonda
del núcleo (1,0) y su producto máximo es 6,00,
menor que el 6,96 que el signo pide.
**No se borran**: el ciclo que las publicó razonó la dimensión y la
literatura, y eso sigue vigente; lo que esta medición añade es que, en el camino respiratorio, no alcanzan.

## 5 · La región completa, y la segunda dimensión que una primera lectura no vio

**Corrección declarada.** Una primera medición de este ciclo concluyó que el arribo del asma no depende del punto
del tramo de obstrucción. Era **falsa**: pasaba los nombres `low` y `high`, que no son los puntos (`lower`,
`midpoint`, `upper`), y el adaptador los degrada en silencio a `midpoint`
(`point if point in POINTS else "midpoint"`). Con los nombres reales el punto mueve **la frecuencia intrínseca**
**y la eficiencia mecánica a la vez**, de modo que la región del producto hay que darla en los tres puntos.

| punto | caso | PaCO₂ sin candidato | piso de saturación | producto para entrar en el dígito | alcance |
|---|---|---|---|---|---|
| `lower` | `asthma_49m` | 127,500 | 41,351 | 29,844 | hace falta **más producto** del que la envolvente publica |
| `lower` | `asthma_24f` | 59,729 | 28,486 | 39,027 | hace falta **más producto** del que la envolvente publica |
| `midpoint` | `asthma_49m` | 95,625 | 37,317 | 19,247 | **alcanzable** dentro de la envolvente |
| `midpoint` | `asthma_24f` | 48,692 | 25,707 | 21,891 | hace falta **más producto** del que la envolvente publica |
| `upper` | `asthma_49m` | 76,500 | 34,000 | 11,827 | **alcanzable** dentro de la envolvente |
| `upper` | `asthma_24f` | 41,097 | 23,422 | 11,819 | **alcanzable** dentro de la envolvente |

**El piso de saturación no es una elección**: la saturación del impulso topa la frecuencia en `intrínseca + S`,
así que la ventilación tiene techo y la PaCO₂ piso. Por eso la alcanzabilidad tiene **tres** clases y no dos: en
`lower`, `asthma_49m` no puede volverse hipocápnico con **ningún** producto, y decirlo no es lo mismo que decir
que haría falta más producto.

**Hallazgo material.** Los dos casos entran en el dígito, dentro de la envolvente, **sólo en el punto `upper`**,
con una ventana de producto compartida de 11,827 a 13,791. El punto comprometido **no** es uno de ellos.
`lower` y `upper` son los testigos del tramo que el adaptador ya publica; ninguno se elige aquí y el comprometido sigue siendo `midpoint`. Que la compuerta cierre en `upper` **no** es una razón para moverlo: elegir el punto por el resultado que da sería calibrar contra la respuesta.

Y **ninguno de los tres testigos cae en esa ventana**: ni `LOW` (2,50), ni `CENTER_REFERENCE` (7,50), ni `HIGH`
(20,00). Es la comprobación más directa de que el candidato no está elegido.

## 6 · Por qué la compuerta sigue rechazando, exactamente

| caso | producto que el dígito pide | máximo disponible | alcance | distrés que exigiría con la ganancia máxima |
|---|---|---|---|---|
| `asthma_49m` | 19,247 | 20,0 | **alcanzable** dentro de la envolvente | 9,623 |
| `asthma_24f` | 21,891 | 20,0 | hace falta **más producto** del que la envolvente publica | 10,946 |

**`asthma_49m` pasa** con el testigo `HIGH`: su error cae de +44,63 a +0,40 mmHg, por debajo
del dígito que la pantalla heredada distingue, y la compuerta lo publica.

**`asthma_24f` sigue rechazado, y la razón es aritmética**: entrar en el dígito pide un
producto de 21,891; con la ganancia máxima que el núcleo publica
(2,0) eso exige un distrés de
10,946, por encima del
10,0 con que termina la rejilla del propio núcleo. El déficit es
un factor de **1,0946** — es decir, un **9,5 %**
por encima de lo que la envolvente publicada permite. Cerrarlo **no** es un problema de este candidato: es
exactamente la magnitud que nadie ha declarado.

## 7 · El aislamiento: un solo observable se mueve

De los 16 observables que el arribo publica, con el testigo `HIGH`
se mueve **exactamente uno** en los dos casos: `respiratory_rate`.

| caso | observables | se mueven | no se mueven |
|---|---|---|---|
| `asthma_49m` | 16 | `respiratory_rate` | 15 |
| `asthma_24f` | 16 | `respiratory_rate` | 15 |

La frecuencia cardíaca **no se mueve**, porque el lector simpático sigue UNSET: el candidato escribe un solo observable; la taquicardia del asma que `TD-606` liga al mismo distrés NO la toca, porque el lector simpático sigue UNSET: son dos decisiones y no una.

## 8 · Gobernanza: por qué esto no abre una enmienda

Los dos campos que el candidato declara —`distress_to_respiratory_drive_gain` en el perfil y
`arrival_respiratory_distress` en las anclas— **ya existen en el núcleo**, y el perfil del asma ya cumple los dos
requisitos que el núcleo impone para leerlos:

* un distrés de llegada distinto de 0 exige un lector declarado (P2T-1, `derived.arrival_state`)
* un distrés > 0 leído por el impulso respiratorio exige la mecánica respiratoria común (P2T-1A, `check_distress_respiratory_effect`); el perfil del asma ya la lleva encendida
* declarar el lector exige la química ácido-base (P2K-2, `acid_to_drive_gain`); el perfil del asma la declara en 2,0

Por eso integrar el candidato **no añade física** y no exige abrir la Enmienda 8. Y por eso esta capa lo aplica
sobre copias (`dataclasses.replace`): el perfil comprometido sigue con el lector UNSET y los dos casos siguen
declarando un distrés de llegada de 0.

## 9 · Estado, sin mezclar las categorías

| categoría | qué cae aquí |
|---|---|
| **implementado** | la capa de medición del candidato y su arnés |
| **ejecutado experimentalmente** | los tres testigos sobre los dos casos en los tres puntos; los umbrales del producto; el piso de saturación; la medición de los testigos de `TD-606` |
| **integrado efectivamente** | **nada** · el lector sigue UNSET en el perfil comprometido y ningún caso declara un distrés |
| **certificado técnicamente** | **nada de este ciclo** |
| **validado clínicamente** | **nada** · ninguna persona docente revisó este candidato |
| **disponible para usuarios** | **nada** · lo que ve el residente no cambió |

## 10 · Decisiones pendientes

1. **Qué producto, si alguno**: los tres testigos siguen sin elegir. El candidato muestra que el signo se corrige
   dentro de la envolvente y que la compuerta no se cierra en el punto comprometido.
2. **Si el distrés de llegada puede declararse por encima de la rejilla publicada** (`asthma_24f` exigiría
   10,95 contra el
   10,0 con que termina), **o** que el mapeo certificado declare que no cubre
   la PaCO₂ de llegada del asma (`TD-831`).
3. **Si el lector simpático debe declararse también**: la taquicardia del asma que `TD-606` liga al mismo distrés
   sigue sin tocarse, y son dos decisiones y no una.
4. **Qué punto del tramo es el del caso**: la compuerta cierra en `upper` y no en el comprometido; elegir el punto
   por el resultado que da sería calibrar contra la respuesta, y no se hace.

