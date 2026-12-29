# La ganancia del distress: fundamento, dimensión y tres testigos que nadie elige

**Decisión que lo autoriza:** punto 4 del mandato nocturno del 2026-12-29 (`TD-606`) — «Investiga TD-606,
incluyendo el fundamento fisiológico, dimensional y bibliográfico de la ganancia del distress. **Construye
alternativas reversibles cuando sea necesario, sin aprobar magnitudes arbitrarias.**»

## 1. Por qué esta deuda importa más de lo que parecía

El impulso simpático del asma vale **0,0000**, y por eso su pulso se queda en la intrínseca candidata (80) mientras
el caso declara 132 (`docs/PHASE7_ARRIVAL_RATE_DISCREPANCY.md`). El lector que conectaría el distress al impulso es
`distress_to_sympathetic_gain`: **el mismo que esta deuda deja abierto**. La taquicardia ausente del asma y el
distress en cero **son un solo problema**.

## 2. Los dos lectores y su dimensión

| lector | destino | dimensión | protección |
|---|---|---|---|
| `distress_to_respiratory_drive_gain` | impulso respiratorio | **adimensional** | un distress > 0 exige la mecánica común (P2T-1A, ya probado); el efecto llega a la PaCO2 **por `W`** |
| `distress_to_sympathetic_gain` | impulso simpático | **adimensional** | el incremento está **topado por la reserva cronotrópica**: la ganancia **no puede fabricar latidos por encima de la reserva** |

**Ninguna de las dos puede introducir una unidad nueva.** Lo que sigue faltando es el **distress de llegada por
caso**, que es una cantidad *del paciente*, no una constante del modelo.

Comprobado sobre los perfiles reales: **los dos lectores están UNSET en las seis familias**.

## 3. Fundamento bibliográfico, con su debilidad declarada

La búsqueda del 2026-12-29 devolvió, para la taquicardia del asma aguda grave: impulso simpático por **distress,
hipoxia y trabajo respiratorio**; **β-agonistas** sobre receptores cardíacos; y **ansiedad con hiperventilación**.
Como ancla citable aparece el umbral de guía **FC > 110 /min como criterio de asma severa**.

**Las fuentes son débiles para esta pregunta concreta** —divulgación, una página de preguntas clínicas y una
enciclopedia generada— y harían falta fuentes primarias o GINA. Se declara así y no se suaviza.

Fuentes consultadas:
- [Autonomic dysregulation: a mechanism of asthma death](https://erj.ersjournals.com/content/44/5/1357)
- [How should tachycardia be managed during an acute asthma attack?](https://www.droracle.ai/articles/958052/how-should-tachycardia-be-managed-during-an-acute-asthma)
- [Can Asthma Cause Tachycardia or a Rapid Heart Rate?](https://biologyinsights.com/can-asthma-cause-tachycardia-or-a-rapid-heart-rate/)
- [Acute severe asthma (Grokipedia)](https://grokipedia.com/page/Acute_severe_asthma)

## 4. El hallazgo que prohíbe la ganancia más cómoda

Un **estudio de urgencias halló esencialmente ninguna correlación entre la frecuencia cardíaca y el grado real de
obstrucción**. Si eso es cierto, **ligar la ganancia a `aux.mechanics_efficiency` construiría una correlación que
la literatura no respalda** — y sería justo lo más cómodo, porque esa cantidad sí se mueve.

Queda registrada como limitación **`ASTHMA_HEART_RATE_DOES_NOT_TRACK_OBSTRUCTION`**, abierta a decisión docente.
Lo que deja abierto: derivar la ganancia del **distress declarado**, que es la cantidad que la literatura sí asocia
a la taquicardia, y que ningún caso declara todavía.

## 5. Tres testigos, ninguno elegido

| testigo | simpática | respiratoria | por qué está ahí |
|---|---:|---:|---|
| `LOW` | 0,10 | 0,10 | apenas separa al paciente con distress del que no lo tiene |
| `CENTER_REFERENCE` | 0,30 | 0,30 | **punto medio por simetría, NO por calibración** |
| `HIGH` | 0,60 | 0,60 | agota la reserva cronotrópica con un distress moderado |

**Ninguno está elegido, calibrado ni aprobado.**

## 6. Recomendación fundamentada

- **Hacer:** declarar el distress de llegada por caso y la ganancia simpática como **candidato reversible con los
  tres testigos**, en la **Enmienda 8** y en **rama independiente**.
- **No hacer:** elegir un testigo, derivar la ganancia de la obstrucción, ni igualar la intrínseca a la observada
  para tapar el salto.
- **Por qué es reversible por construcción:** el mecanismo se apaga poniendo los dos lectores en `None`, que es su
  estado de hoy. **Revertirlo es no declararlo**: no hay nada que deshacer.
- **Qué lo validaría:** una revisión docente de trayectorias de frecuencia ante un distress declarado, como la que
  ratificó el tono vascular. **Nunca una magnitud suelta.**
- **Ancla que ofrecerle a las personas docentes:** FC > 110 /min como criterio de severidad.
