# El trabajo respiratorio y sus observables

**Decisión que lo autoriza:** punto 4 del mandato del 2026-12-29 (`TD-600`) — «Autorizo conectar experimentalmente
el trabajo respiratorio con los observables pertinentes. **Reutiliza la física existente y no introduzcas
constantes arbitrarias.**»

## 1. `TD-600` estaba mal diagnosticado, en los dos sentidos

Esa deuda decía que el escritor del asma «mueve `aux.mechanics_efficiency` y **ningún observable la lee**».
Medido, es inexacto:

1. **La frecuencia respiratoria no la lee, y eso es diseño declarado, no un defecto.** La semántica única de `W`,
   citada del propio núcleo (`respiratory_mechanics.DECISIONS["UNIQUE_W_SEMANTICS"]`), es: «Drive + availability →
   expressed RR; RR + mechanics efficiency + need → W; W → PaCO2; **no W → RR**». La eficiencia **no debe** mover
   la frecuencia.
2. **La PaCO2 sí la lee, y con una magnitud grande.**

| caso | PaCO2 con el escritor | sin ninguno | efecto |
|---|---:|---:|---:|
| `asthma_49m` (severa) | **105,69** | 95,62 | **+10,07** |
| `asthma_24f` (leve) | **59,47** | 53,81 | **+5,66** |

Una PaCO2 de 105,7 mmHg en un asma severa es **insuficiencia respiratoria hipercápnica**, que es exactamente lo
que un asma severa produce, y el caso severo retiene más que el leve. **La física es clínicamente coherente y no
hizo falta ninguna constante nueva.**

## 2. El hueco real: el destino existe y no se publica

La PaCO2 del núcleo **no está entre los observables que el derivado publica** — `DerivedView.to_dict()` no la
lleva, y aquí se obtuvo llamando a `analytic_paco2` a mano, que es justo lo que una pantalla no puede hacer.

Así que el hueco **no es que nadie lea la eficiencia mecánica**, sino que **su destino clínico no se publica**.
Cerrarlo es una decisión de qué observa el simulador, **no una constante nueva**.

## 3. Una segunda cantidad, distinta, sigue en cero

`aux.respiratory_distress` —el aferente no químico, el «trabajo» que el paciente siente— vale 0 con y sin el
escritor, por **tres** ausencias a la vez:

- el caso declara `arrival_respiratory_distress = 0.0`;
- el escritor `AirwayObstruction` **no tiene campo de distress**: no aporta nada aditivo;
- los dos lectores están **UNSET** (`distress_to_respiratory_drive_gain` y `distress_to_sympathetic_gain`).

La mecánica común **sí** está encendida en el asma, así que el invariante P2T-1A se cumpliría. **Declarar una
ganancia es elegir una constante**, y el punto 4 lo prohíbe: aquí se mide y no se elige.

## 4. Las seis relaciones

| relación | ¿medida? | hallazgo |
|---|:-:|---|
| ventilación | sí | la ventilación efectiva es `W`, y el escritor la deja en 0 con y sin |
| mecánica respiratoria | sí | la eficiencia baja 0,0398 en el caso severo: es lo único que el escritor mueve |
| **intercambio gaseoso** | sí | **la PaCO2 sube 10,07 mmHg: es el destino real del trabajo respiratorio** |
| impulso respiratorio | sí | es el lector del distress, y está UNSET; declararlo sería elegir una constante |
| compensación | sí | la frecuencia no compensa: «no W → RR» es decisión de diseño declarada |
| agotamiento | **no** | exigiría una constante de tiempo que el núcleo no declara, y el punto 4 prohíbe inventarla |

## 5. Lo que esto NO hace

- no declara ninguna ganancia del distress ni ningún distress de llegada;
- no publica la PaCO2 en el derivado;
- no edita `clinical_core/` ni añade física nueva;
- no cambia lo que ve el residente;
- no mide el agotamiento, que exigiría una constante de tiempo.
