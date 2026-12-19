# D0 + D1 + D2 como un solo problema fisiológico

**Fecha:** 2026-12-19 · **Decisiones:** FD-E4-23 a FD-E4-25 (aprobadas), FD-E4-33 a FD-E4-38 · **Instrucción 1** del
encargo del 2026-12-19 · **Herramientas:** `test_gi_arrival_joint_solve.py` (9 pruebas) y
`test_gi_arrival_severity_survey.py` (18 pruebas).

> **Nada elegido, nada aprobado, ninguna autoridad ampliada, `clinical_core/` sin tocar.** Lo que sigue es el
> problema resuelto **conjuntamente** y la región que queda, con sus testigos y sin ninguno seleccionado.

---

## 1. Por qué no son tres calibraciones

La condición de FD-E4-23 es explícita: **el lactato no determina de manera unívoca la deuda de oxígeno**. Y D2 se
resuelve «inicialmente mediante D0». Así que no hay tres ajustes: hay **un estado de llegada** juzgado contra todo lo
que el caso declara al llegar.

### 1.1 Lo que la estructura del núcleo impone al problema

Medido primero, porque decide la forma del problema: **al minuto 0 la frecuencia respiratoria, el lactato, el relleno
capilar y la presión están anclados a los valores autorizados**, y el gasto y la entrega relativos valen 1,0 por
definición (son relativos a la llegada). **Sólo la frecuencia cardíaca está compuesta** (intrínseca + un impulso
saturado), así que es la única lectura de llegada que puede desviarse. Un barrido puntuado al minuto 0 sería
degenerado: el estado de llegada **no** determina lo que se ve al llegar, determina **la respuesta**.

### 1.2 Con qué se juzga, y de dónde sale cada criterio

| Criterio | Clase | De dónde |
|---|---|---|
| La FC de llegada cae dentro de ±5 /min de la autorizada | **tolerancia que el repositorio declara** | la regla de llegada de `clinical_core.arrival_severity` y `baroreflex` |
| La FC **baja** en el curso tratado y **sube** en el no tratado | **orden**, sin magnitud | el defecto que midió la revisión: una respuesta compensatoria que no puede bajar |
| El lactato tratado queda **por debajo** del no tratado | **orden** | reanimar frena la deuda, no detiene el sangrado |
| El relleno **mejora** tratado y **empeora** sin tratar | **orden** | el mecanismo que la revisión pidió proteger |
| El lactato tratado a las dos horas cae entre 4 y 10 mmol/L | **cota publicada** | shock hemorrágico clase III–IV sostenido; el sangrado no se controla en ninguna |

Tres de los cinco son **de orden**: no necesitan ninguna tolerancia inventada. El único umbral numérico es el que el
propio repositorio declara. **El motor heredado no se lee**: una prueba recorre el árbol sintáctico del módulo y exige
que ni sus nombres ni sus lecturas aparezcan.

### 1.3 Los ejes, y de dónde sale cada punto

| Eje | Puntos | Origen |
|---|---|---|
| Deuda de oxígeno de llegada | 0 · 20 · 60 · **120 · 180 · 240** | la banda declarada de la familia (0 / 20 / 60) **extendida** al techo de alcanzabilidad de las cinéticas comprometidas (ganancia de déficit × demanda × tiempo de repago = 240); la banda se derivó con un repago de 60 min que el perfil ya no usa y su propio texto deja ese límite a decisión docente |
| Frecuencia intrínseca | 60 · 80 · 100 | las frecuencias por caso que explora `clinical_core.arrival_severity` |
| Exceso de lactato aclarable | inferior · medio · superior | la banda del propio caso en `clinical_core.gi_reference` |
| Razón de entrega de llegada | inferior · medio · superior | la banda del propio caso |

162 vectores por caso.

---

## 2. La región conjunta

| | 57 años, varón | 72 años, mujer |
|---|---|---|
| Vectores corridos | 162 | 162 |
| **Cumplen los cinco criterios** | **6** | **12** |
| Deuda de llegada | **120** (único) | **60 o 180** |
| Frecuencia intrínseca | **100** (única) | **80 o 100** |
| Exceso de lactato | **los tres puntos de la banda** | **los tres puntos de la banda** |
| Razón de entrega | medio o superior | medio o superior |

**El lactato no determina la deuda, y está medido:** entre los vectores que cumplen **todo**, el exceso de lactato
recorre **su banda entera** mientras la deuda queda fijada en uno o dos puntos de seis. Lo que fija la deuda es la
**frecuencia de llegada** junto con la **dirección de la respuesta**, no el lactato. Una prueba lo exige.

**Qué excluye cada criterio:**

| | varón | mujer |
|---|---|---|
| FC de llegada fuera de ±5 | 144 | 135 |
| La FC no baja tratada o no sube sin tratar | 72 | 72 |
| Lactato tratado fuera de 4–10 mmol/L | 84 | 81 |
| Dirección del lactato | **0** | **0** |
| Dirección del relleno | **0** | **0** |

Los dos mecanismos que la revisión halló **correctos** no fallan nunca; los dos que halló rotos son los que excluyen
casi todo. Y **ninguna llegada con deuda 0 cumple los criterios**: es la medición directa de por qué hoy nada se mueve.

El orden de severidad de `arrival_severity` se cumple: la deuda mínima del varón (120) es mayor que la de la mujer (60).

---

## 3. D1: qué le falta de verdad al mecanismo cronotrópico

La instrucción pide una respuesta compensatoria **coherente y variable entre pacientes**, y prohíbe ajustar la FC
contra el motor heredado. Medido:

- la **reserva cronotrópica** —`sinus_rate_ceiling_bpm` menos la frecuencia de reposo— vive en el **perfil de la
  familia** (comprometido en 175), **no** en las anclas del paciente;
- las únicas palancas cronotrópicas por paciente son la **frecuencia de reposo** y `beta_blockade`, que es un **efecto
  farmacológico**;
- por tanto, la **reserva reducida de una persona de 72 años** —la razón clásica de que un paciente mayor que sangra
  no pueda montar la taquicardia y parezca engañosamente estable— **no tiene representación** salvo etiquetándola como
  bloqueo beta, que es otra cosa.

Sondeando la reserva (sin cambiar nada: el perfil se reemplaza para una corrida y no se escribe):

| reserva (techo − reposo) | FC de llegada | FC tratada a 2 h | FC sin tratar a 2 h | separación |
|---|---|---|---|---|
| 40 | 122,2 | 108,4 | 129,7 | 21,3 |
| 50 | 123,1 | 108,4 | 132,2 | 23,7 |
| 75 (comprometida) | 124,1 | 108,5 | 135,2 | 26,7 |
| 100 | 124,5 | 108,5 | 136,4 | 27,9 |

La reserva **mueve el deterioro** (hasta dónde sube la frecuencia sin tratar) y **apenas mueve la lectura de llegada**
(2,3 /min en todo el rango). Es decir: es un eje **por paciente casi separable** del problema de la llegada.

**Propuesta de la enmienda controlada y versionada de D1:** llevar la **reserva cronotrópica a las anclas del
paciente**, distinta del bloqueo farmacológico, con su banda declarada por caso. No es un ajuste de la FC: es la
palanca que hoy no existe y que da la variabilidad entre pacientes que el encargo pide. **No implementada**: editar
`clinical_core/` exige una Enmienda 4 con su candidato, su certificación, su digesto y la reconstrucción de los
miembros anteriores del linaje, que es un ciclo propio.

---

## 4. D2: qué queda por distinguir antes de tocar un coeficiente

FD-E4-25 pide distinguir el componente metabólico de los demás estímulos **antes** de modificar nada. Lo que el
barrido ya dice: el exceso de lactato de llegada **es libre en toda su banda** dentro de la región conjunta, de modo
que **la elección de cuánto de la taquipnea de llegada explica la acidemia no está forzada por el resto del problema**.
Es una decisión clínica independiente, y la región no se estrecha con ella. Los coeficientes de la frecuencia
respiratoria (`rr_per_lactate`, el piso ventilatorio) **no se tocaron**.

---

## 5. Lo que este trabajo no hizo

No eligió ningún vector, no fijó ninguna magnitud, no abrió ninguna Enmienda, no tocó `clinical_core/`, el lector, las
instantáneas ni las concesiones, no amplió ninguna autoridad, no cambió ninguna pantalla, no regeneró todavía las
veinte trayectorias, no registró ninguna revisión humana y no inició el piloto.
