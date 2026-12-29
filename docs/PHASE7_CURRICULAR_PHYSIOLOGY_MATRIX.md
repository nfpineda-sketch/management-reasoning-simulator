# Qué competencias pueden ejercitarse de verdad

**Decisión que lo autoriza:** punto 7 del mandato del 2026-12-29 — «La generación de casos debe utilizar la matriz
de capacidades fisiológicas para determinar qué competencias pueden ejercitarse realmente. Cuando una competencia
exija un mecanismo que todavía no existe, **identifica esa necesidad como entrada del roadmap fisiológico**.»

## 1. El puente

Las once competencias del marco de Urgencia son de **razonamiento clínico**: «revisar la primera explicación»,
«elegir la acción siguiente a partir de la respuesta observada». Ninguna pide un mecanismo por su nombre. Pero todas
necesitan lo mismo: que el paciente **cambie de una manera que el residente pueda ver**, porque un razonamiento que
nada provoca no deja evidencia de haber ocurrido.

Así que la capacidad fisiológica que una competencia exige se expresa como **qué observable debe moverse**, y eso lo
decide la matriz que el punto 5 ya midió: de los nueve escritores certificados, seis mueven observables, uno escribe
en el estado sin mover ninguno y dos no escriben nada.

## 2. Por qué la cifra agregada engaña

Agregando por observable a través de todas las familias, **las once competencias salen ejercitables** y el roadmap
queda vacío. Esa cifra contesta «¿existe en el simulador alguna fisiología que mueva esto?», y la respuesta es sí
para los nueve observables.

Pero un residente no atiende «el simulador»: atiende un paciente de **una** familia. Un asma no deja comprobar el
efecto de una intervención por mucho que la hemorragia digestiva mueva once observables.

## 3. La cobertura real, familia por familia

| familia | competencias ejercitables | qué le falta |
|---|---:|---|
| `gi_bleed` | **7 / 11** | consciencia, SpO₂ |
| `pulmonary_embolism` | **4 / 11** | lactato, frecuencia respiratoria |
| `acs` | **3 / 11** | consciencia, lactato, FR, SpO₂ |
| `pulmonary_edema` | **1 / 11** | relleno capilar, lactato, FR, presión |
| `asthma` | **0 / 11** | los ocho |
| `opioid` | **0 / 11** | siete |

**Ninguna familia permite ejercitar las once.** Dos no permiten ejercitar ninguna, y el motivo está medido:
`asthma:p3-asthma-obstruction` escribe en el estado sin llegar a ningún observable (`TD-596`), y el escritor del
opioide mueve **uno solo**, la frecuencia respiratoria.

Que la hemorragia digestiva encabece no es casualidad: es la familia más trabajada y la única con autoridad de
desarrollo.

## 4. Las seis entradas del roadmap fisiológico

Una por familia, cada una nombrando **la necesidad** y no un parámetro: elegir cómo se mueve un observable es una
decisión clínica que esta capa no toma.

El observable más esperado es **`consciousness_level`**: cuatro de las seis familias no lo mueven, y eso encaja con
la limitación que el registro ya declara abierta, `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`.

## 5. Lo que este puente NO hace

- no declara ninguna oportunidad ni la registra en el banco;
- no genera ningún caso;
- no aprueba ningún marco ni concede ninguna etapa;
- no juzga a ningún residente: dice qué **podría** ejercitarse, no qué alguien hizo;
- que un observable se mueva no dice que se mueva **bien**: eso es validación clínica, que no existe.
