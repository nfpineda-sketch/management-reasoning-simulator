# El agotamiento respiratorio: progresión temporal y fracaso ventilatorio

*2026-12-29. Punto 4 del mandato nocturno: «Investiga también el agotamiento respiratorio, su progresión temporal
y la relación entre compensación y fracaso ventilatorio.»*

> ## ⚠ Corrección del mismo día, antes de cualquier lectura humana
>
> La primera versión de este documento midió los cursos con `run(anchors, (), ...)`, **sin los escritores del
> adaptador**, es decir **sin el mecanismo de la propia enfermedad**. Lo descubrió el experimento de mecanismos
> concurrentes: el paciente de la hemorragia digestiva corrido así **no mueve un solo observable** en 61 minutos.
> Dos de las cuatro conclusiones eran falsas y quedan corregidas en su sitio:
>
> | lo que decía | lo que mide el curso correcto |
> |---|---|
> | «asma y opioide **no progresan**: su PaCO₂ no se mueve» | **Progresan, y son los que más suben**: asma 95,62 → **105,87** (+10,25), opioide 69,00 → **93,68** (+24,68) |
> | «el margen **nunca** se consume» | **Sí se consume** en las tres que compensan: ACS 0,1365 → 0,0840, edema 0,1430 → 0,0875, embolia 0,5957 → 0,5417 (ninguno llega a cero) |
>
> **Lo que se mantiene**, ahora sobre el curso correcto: el patrón clásico sigue sin aparecer (el margen se
> consume pero **no** llega a cero antes del fracaso); el fracaso ventilatorio empieza en el **minuto 1** en las
> cinco familias medibles; «agotado ≠ deprimido» se **refuerza** (el opioide pasa de −0,9662 a **−1,1189**); y GI
> sigue sin poder medirse. Las cifras originales no se borran: están en la tabla de abajo, regenerada.

**Nada aquí está aprobado, elegido ni validado.** Esta capa **sólo lee** lo que el núcleo ya calcula. No edita
`clinical_core/`, no abre ninguna enmienda, no elige ningún corte ni constante de tiempo, no declara ningún
testigo y **ninguna pantalla la importa**.

## 1. Las tres piezas, separadas a propósito

«Agotamiento» en un paciente respiratorio no es «la frecuencia sube». Son tres cosas medibles distintas, y
medirlas por separado es justo lo que impide confundirlas:

1. **la eficiencia mecánica cae** — el mismo esfuerzo mueve menos aire;
2. **el margen de compensación se consume** — lo que quedaba por reclutar se gasta;
3. **la PaCO₂ sube** — la ventilación ya no basta: **eso** es el fracaso ventilatorio.

El orden entre las tres **no se supone, se mide**. Y ningún corte se elige: «fracaso» es *la PaCO₂ sube respecto
de su propio minuto 0 del mismo paciente*, y «margen agotado» es *cero*, que es el suelo que el núcleo ya define.
Elegir 45, 50 o 60 mmHg habría sido aprobar una magnitud.

## 2. Lo medido, sin intervenir, sesenta y un minutos


- **Fracaso ventilatorio** = la PaCO2 sube respecto de su propio minuto 0 del mismo paciente.
- **Margen agotado** = el margen de compensación vale 0, que es el suelo que el núcleo ya define.

| familia | caso | margen al llegar | agotado en | fracaso desde | PaCO2 inicio → fin | veredicto |
|---|---|---:|---:|---:|---|---|
| `acs` | `acs_54m_inferior` | 0.1365 | None | 1 | 35.00 → 36.69 | **VENTILATORY_FAILURE_WITH_MARGIN_STILL_OPEN** |
| `asthma` | `asthma_49m` | 0.0000 | 0 | 1 | 95.62 → 105.87 | **ARRIVED_WITH_NO_MARGIN_LEFT** |
| `gi_bleed` | `gi_bleed_57m` | — | — | — | — | **NOT_MEASURABLE_IN_THIS_FAMILY** |
| `opioid` | `opioid_35m` | -0.9662 | 0 | 1 | 69.00 → 93.68 | **ARRIVED_WITH_NO_MARGIN_LEFT** |
| `pulmonary_edema` | `pulmonary_edema_58m` | 0.1430 | None | 1 | 49.00 → 51.50 | **VENTILATORY_FAILURE_WITH_MARGIN_STILL_OPEN** |
| `pulmonary_embolism` | `pulmonary_embolism_61m` | 0.5957 | None | 1 | 28.00 → 28.98 | **VENTILATORY_FAILURE_WITH_MARGIN_STILL_OPEN** |

**Progresa en:** `acs`, `asthma`, `opioid`, `pulmonary_edema`, `pulmonary_embolism`.
**Quieto en:** —.
**No medible en:** `gi_bleed` — el perfil no declara las ganancias ácido-base (P2K-2): el núcleo rehúsa derivar la respiración.

## 3. Tres hallazgos materiales

### 3.1 El patrón clásico no aparece en ninguna familia

Compensar, agotarse y **entonces** fallar: **cero de cinco** familias medibles. Lo que pasa en su lugar son dos
cosas, y ninguna es ésa.

### 3.2 El fracaso empieza con el margen todavía abierto

En ACS, edema pulmonar y embolia la PaCO₂ sube **desde el minuto 1**, con margen de compensación disponible
(0,1365 · 0,1430 · 0,5957) que **se consume pero nunca se agota** en sesenta minutos (baja a 0,0840 · 0,0875 ·
0,5417). Es decir: el fracaso ventilatorio de estas
tres familias **no es consecuencia de haber gastado la compensación**. La compensación sigue ahí.

Eso deja una pregunta clínica abierta que no se puede contestar midiendo: si la PaCO₂ sube mientras queda
taquipnea por reclutar, ¿qué impide reclutarla? O el impulso no responde a la PaCO₂ en esta fisiología, o el
margen que medimos no es el que el paciente puede usar. **Decisión clínica, no técnica.**

### 3.3 Los dos pacientes respiratorios más graves del banco son los que más progresan

*(Corregido: ver el aviso del principio. La primera medición, sin los escritores, los daba por quietos.)*

Asma (margen 0,0000) y opioide (margen **−0,9662**) llegan sin margen **y son los que más suben**: la PaCO₂ del
asma pasa de 95,62 a **105,87** y la del opioide de 69,00 a **93,68**. Es decir: los dos casos en que el
agotamiento respiratorio *sería* el mecanismo son precisamente los dos que más se deterioran, y lo hacen **sin
margen que gastar** — el deterioro no viene de consumir compensación, porque no había.

## 4. Agotado no es deprimido

El margen puede ser **negativo**, y eso no es «agotado»:

| familia | margen al llegar | estado medido | lo que diría la función publicada |
|---|---:|---|---|
| `acs`, `pulmonary_edema`, `pulmonary_embolism` | > 0 | `COMPENSATING` | la taquipnea compensa la mecánica |
| `asthma` | 0,0000 | `EXHAUSTED_AT_ITS_OWN_FLOOR` | «no queda compensación: la frecuencia está en la intrínseca» |
| `opioid` | **−0,9662** | `DEPRESSED_BELOW_ITS_OWN_MECHANICS` | **el mismo texto** |

- **agotado** = ya no queda taquipnea que reclutar; el paciente hace **todo** lo que puede;
- **deprimido** = el impulso está frenado; el paciente **no** hace lo que podría.

La diferencia cambia el manejo: a un paciente agotado se le asiste la ventilación; a uno deprimido se le retira la
causa. `ventilatory_compensation` los junta en una sola frase. **La distinción queda medida; cambiar el texto del
módulo publicado es decisión pendiente** (`TD-612`), no un arreglo silencioso.

## 5. La hemorragia digestiva no puede medir esto

El núcleo **rehúsa** derivar la respiración cuando el perfil no declara las ganancias ácido-base (`P2K-2`), y la
rehúsa explícitamente en vez de devolver un número inventado. Eso es correcto. Y convierte la pregunta en dos:
en qué familias **se puede** medir, y de ésas, en cuáles progresa. Una familia que no se puede medir **no es una
familia que mida cero**, y por eso no se sustituye por ceros en ninguna tabla.

## 6. Un defecto cerrado por el camino

`exhaustion()` pedía `compensation_margin` a las filas del curso, pero `respiratory_view()` **no publica esa
clave** —la produce `ventilatory_compensation`—, así que la función **reventaba con `KeyError` la primera vez que
se la corría sobre un curso real**: se publicó sin ejercitarse. La reparación va en la función y no en quien
llama, porque su propio docstring promete leer el margen: dejarlo al llamador la convertiría en una trampa.

## 7. Lo que esta línea NO hizo

- No eligió ningún corte de PaCO₂ ni de margen, ni ninguna constante de tiempo.
- No cambió el texto de `ventilatory_compensation` (es `TD-612`).
- No tocó `clinical_core/`, el lector, los baselines, `validation/` ni ningún registro sellado.
- No amplió ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
- No cambió lo que ve el residente: ninguna pantalla importa estos módulos.
- **Ninguna persona docente ha revisado nada de esto.** No está validado clínica ni educativamente.
