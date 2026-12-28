# Qué mueve de verdad la consciencia que el núcleo común reporta

*2026-12-28 · `test_cerebral_oxygenation_channels.py` (17 pruebas, sólo lectura) · nada declarado, nada elegido*

El mandato pide profundizar en «oxigenación cerebral, consciencia y transición hacia el paro circulatorio». Esto mide
el primer par, y el resultado cambia cómo hay que leer los dos ciclos anteriores.

---

## 1 · El hallazgo, en una frase

**La consciencia que el núcleo común reporta en el encuentro no es un mecanismo neurológico: es un umbral leído de la
presión arterial y de la saturación.**

Con el perfil comprometido —`amendment_2 = None` en las diez corridas— el nivel es, exactamente:

```
nivel = max(nivel de llegada, escalera de presión(SBP), escalera de saturación(SpO2))
```

con las escaleras `((80, 1), (65, 2))` para la sistólica y `((87, 1), (80, 2))` para la saturación. Recomputado aquí
minuto a minuto desde el propio perfil, en las diez corridas: **coincide siempre**.

Y el propio núcleo llama a esas escaleras **«duplicativas»** en su comentario, diciendo que con la Enmienda 2 «ya no
alcanzan la consciencia». Esa frase está en `clinical_core/derived.py`, no en este arnés.

---

## 2 · Son dos razones por las que el mecanismo está mudo, no una

El ciclo anterior (`TD-519`, `TD-520`) midió el techo: con la Enmienda 2 declarada, el opioide **sí** progresa, y lo
que sube es la carga **sistémica**. Lo que no estaba medido es la otra mitad:

| canal de la Enmienda 2 | medido en las 10 corridas × 60 minutos | por qué |
|---|---|---|
| deterioro **primario** (`N`) | **0,00 siempre** | **ningún escritor**: nada en ninguna familia migrada escribe `N` |
| carga **sistémica** (`F`) | **0,00 siempre** | la enmienda está apagada por omisión en las diez |

Así que la Enmienda 2 no está muda sólo por estar apagada: **la mitad primaria estaría muda igualmente**, porque nada
escribe `N`. Es la misma forma que la ruta dura del paro circulatorio (`TD-521`): un canal que existe, que se lee, y
que no tiene quien lo escriba.

Con `N` en cero, `primary_neurologic` se reduce al **piso del nivel de llegada** —0,00, 0,25 o 0,50 según el caso— y
es **estático en el encuentro**, por contrato y comprobado.

---

## 3 · Cuál escalera mueve a cuál, de las diez

| corrida | llegada | presión | saturación | nivel observado |
|---|---|---|---|---|
| `gi_bleed/gi_bleed_57m` | 0 | **1** | 0 | 0 → 1 |
| `pulmonary_edema/pulmonary_edema_58m` | 0 | 0 | **2** | 1 → 2 |
| `pulmonary_embolism/pulmonary_embolism_61m` | 0 | 0 | **1** | 0 → 1 |
| `pulmonary_embolism/pulmonary_embolism_33f` | 0 | 0 | **1** | 0 → 1 |
| `opioid/opioid_35m` | 2 | 0 | **1** | 2 (tapado) |
| `opioid/opioid_67f` | 2 | 0 | **1** | 2 (tapado) |
| `acs`, `asthma` ×2, `gi_bleed_72f` | — | 0 | 0 | sin movimiento |

- **Una** sola corrida se mueve por la **presión**: la hemorragia digestiva del varón.
- **Cinco** se mueven por la **saturación**, y en los dos opioides el peldaño queda **tapado** porque su llegada ya es
  2 y el nivel es un máximo: suben y no se nota.
- El edema pulmonar sube **dos** peldaños, y los dos son de saturación.
- **Cuatro** de las diez no se mueven en absoluto.

---

## 4 · El único parámetro específicamente cerebral está sin valor

`cerebral_glucose_gain` —el único término del perfil que nombra lo cerebral— vale `None` en las diez. Es decir: hoy
**no hay ninguna entrada cerebral propia**; lo que llega a la consciencia llega por la presión y por la saturación
sistémicas, que no son lo mismo que la oxigenación del cerebro.

---

## 5 · Lo que esto NO es

No se declaró ninguna enmienda, no se eligió ni calibró ninguna magnitud, no se editó `clinical_core/`, no se tocó el
lector, los baselines ni ningún registro sellado, no se amplió ninguna autoridad y no cambió ninguna pantalla. Las
diez corren con su perfil publicado, sin copia ni sustitución.

---

## 6 · Quién podría escribir `N`: leído, no supuesto

La pregunta era si algún contribuyente de alguna familia *podría* escribir `N`, y cuál sería su entrada. La respuesta
no hizo falta medirla: **el propio núcleo ya la declara**, y lo declarado coincide exactamente con lo medido arriba.

- `clinical_core/consciousness_audit.py` fija la regla de escritores, verbatim: «**only the arrival constructors
  (anchored_state, N=0.0); no contributor, integrator step or case writes N**», y la de lectores: «no reader: N is
  touched only by the generic scalar-channel loops». Del canal dice, sin rodeos: «**the unused placeholder: no writer,
  no reader, no dynamics**».
- `clinical_core/integration.py` dice lo mismo en su guarda del canal: «**guard only; no module writes N yet**».

Es decir: mi medición de que `N` vale 0,00 en las diez corridas **no contradice al núcleo, lo confirma**. Lo que la
medición agrega es que esa frase tiene consecuencia observable: la mitad primaria de la Enmienda 2 está muerta, y lo
estaría aunque la enmienda se declarara.

**Y hay algo más, que es donde esto se cruza con `TD-532`.** La Enmienda 5 **sí** abrió una entrada cerebral —el
sustrato de `clinical_core/cerebral_substrate.py`, que mapea glucosa a una carga sistémica **reversible**—, pero esa
entrada **no apunta a `N`**: apunta a la carga sistémica. Y está plomada en **un solo** sitio,
`phase5_families/hypoglycaemia.py`, que es **uno de los cuatro adaptadores que el registro no lleva**. Ese módulo,
además, **se niega a elegir la magnitud**: «Los valores los trae el llamador; este módulo no elige ninguno», y con
los tres campos `UNSET` —lo que declara todo adaptador registrado— el sustrato aporta `0,0`.

Así que el mapa completo es:

| canal | ¿existe? | ¿tiene escritor? | ¿dónde |
|---|---|---|---|
| `N`, deterioro primario | sí, con guarda y lectores genéricos | **no, por regla declarada** | en ninguna parte |
| carga sistémica `F` | sí | sí, pero la enmienda está apagada | en los adaptadores registrados |
| sustrato cerebral (glucosa) | sí, desde la Enmienda 5 | **sí, y sin valor** | sólo en un adaptador **no registrado** |
| escaleras de presión y saturación | sí | **sí: es lo único que corre** | en las diez corridas |

---

## Lo que queda a decisión clínica y docente

1. **¿La consciencia debe venir de un mecanismo, o pueden quedarse los dos umbrales?** Hoy la pantalla muestra un
   número que es una lectura de presión y saturación, no de perfusión cerebral. El núcleo mismo dice que esas
   escaleras son duplicativas.
2. **¿`N` debe tener escritor, y cuál?** Sin él, la mitad primaria de la Enmienda 2 es un canal muerto aunque la
   enmienda se declare. Es la misma pregunta que la ruta dura del paro.
3. **¿Debe existir una entrada cerebral propia?** `cerebral_glucose_gain` es el único sitio donde cabría, y está sin
   valor. Elegirlo es elegir una magnitud, y eso no se hace aquí.

Las tres son una sola pregunta clínica: **qué significa, en este simulador, que un cerebro esté mal perfundido.** Hoy
la respuesta que da el código es «que la presión bajó de 80 o la saturación de 87», y conviene decidir si eso basta.
