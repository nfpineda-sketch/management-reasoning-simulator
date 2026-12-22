# Fase 4 · Trayectorias clínicas comparativas de los candidatos de fisiología (2026-12-22)

**Para revisión docente. Candidatos experimentales y provisionales: nada validado clínicamente, nada aprobado, nada
encendido, ninguna autoridad ampliada. Ninguna de estas lecturas llega a ninguna pantalla y ninguna cambia lo que ve
el residente.** `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

Capa: `test_physiology_candidate_trajectories_analysis.py`, **sólo lectura**. Las elecciones y sus mediciones están en
`docs/PHASE4_PHYSIOLOGY_MECHANISM_CHOICES.md`; aquí van **los pacientes**, que es lo que el encargo pidió revisar.

---

## 0 · Cómo se leen estas tablas, y cómo **no**

**Las constantes vitales de las dos columnas de una comparación son las mismas, dígito a dígito.** No es un descuido
de la presentación: la rampa difusiva **no vive en el núcleo** y ninguna capa ejecutable la lee, así que elegir una
lectura o la otra no mueve una presión, una frecuencia ni un nivel de consciencia de ninguna pantalla. Por eso las
vitales van **una sola vez** y las lecturas al lado, en vez de dos tablas que parecerían dos pacientes distintos.

**Lo que cambia es lo que se afirma del cerebro de ese paciente.** Tres columnas:

| columna | qué es |
|---|---|
| **elegida** | la rampa lee la extracción que el paciente **realiza**, topada por su reserva (`K1`). Si sube, este candidato afirma que el gradiente difusivo hacia el tejido se está cerrando |
| **descartada** | la rampa sólo se mueve con la **saturación arterial** (`K3`). Si se queda quieta mientras la elegida sube, la diferencia **es** la afirmación clínica que se decide |
| **la de hoy** | la rampa lee la extracción **requerida entera**, se pueda realizar o no: la lectura publicada, que este ciclo descarta por doble cuenta |

Las tres están en la escala de deterioro [0, 1] del núcleo. Donde se nombra una categoría se usan los **cortes
publicados** del núcleo (0,25 / 0,50 / 0,80) y las palabras del castellano ya aprobado del simulador. **Ninguna de esas
categorías llega a ninguna pantalla.**

Los minutos mostrados son cada **10**, declarados de antemano: enseñar sólo los minutos donde la diferencia se ve sería
la calibración al resultado deseado que el mandato prohíbe.

---

## 1 · El edema hipertensivo: las dos lecturas dicen **lo mismo**

`pulmonary_edema_58m`. Está aquí porque es la corrida que un ciclo anterior nombró como «lo que mediría la diferencia»
y que **no** la mide: el descenso de este paciente es de **saturación**, y la rampa ya lee la saturación por su propio
eje.

| min | PA | PAM | FC | FR | SpO₂ | relleno | lactato | consciencia | elegida | descartada | la de hoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 218/116 | 150 | 80 | 18 | 81 | 2,0 | 2,8 | Somnoliento | 0,000000 | 0,000000 | 0,000000 |
| 10 | 218/116 | 150 | 80 | 18 | 81 | 2,0 | 2,7 | Somnoliento | 0,011508 | 0,011508 | 0,011508 |
| 20 | 218/116 | 150 | 80 | 18 | 81 | 2,0 | 2,5 | Somnoliento | 0,022498 | 0,022498 | 0,022498 |
| 30 | 218/116 | 150 | 80 | 18 | 80 | 2,0 | 2,4 | Somnoliento | 0,033004 | 0,033004 | 0,033004 |
| 40 | 218/116 | 150 | 80 | 18 | 80 | 2,0 | 2,3 | Somnoliento | 0,043040 | 0,043040 | 0,043040 |
| 50 | 218/116 | 150 | 81 | 18 | 80 | 2,0 | 2,2 | Obnubilado | 0,052636 | 0,052636 | 0,052636 |
| 60 | 218/116 | 150 | 81 | 17 | 80 | 2,0 | 2,1 | Obnubilado | 0,061813 | 0,061813 | 0,061813 |

**Las tres columnas coinciden en los 61 minutos.** Su extracción requerida no pasa de 1,0000, así que «la que realiza
topada por la reserva» y «la normal» son el mismo número. La pantalla lo lleva a «Obnubilado» por su propia vía; las
dos lecturas candidatas se quedan por debajo del primer corte.

**Qué revisar aquí:** si este cuadro —presión 218/116 sostenida, frecuencia y relleno sin moverse, saturación cayendo
de 81 a 80 en una hora— es el edema pulmonar que se quiere; y si que la consciencia pase de Somnoliento a Obnubilado
con la saturación casi quieta tiene sentido clínico. Las lecturas candidatas no tienen nada que decir en este paciente,
y eso es el resultado.

---

## 2 · La embolia de 33 años: la paciente de la **pregunta clínica**

`pulmonary_embolism_33f`. Está aquí porque es la única corrida que separa las dos lecturas **sin que ninguna cruce un
corte**: llega sin déficit convectivo, la saturación cae y la extracción sube.

| min | PA | PAM | FC | FR | SpO₂ | relleno | lactato | consciencia | elegida | descartada | la de hoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 110/70 | 83 | 82 | 21 | 90 | 3,0 | 2,0 | Alerta | 0,000000 | 0,000000 | 0,000000 |
| 10 | 108/69 | 82 | 83 | 21 | 89 | 3,1 | 1,9 | Alerta | 0,040357 | 0,024183 | 0,040357 |
| 20 | 106/68 | 81 | 83 | 20 | 89 | 3,1 | 1,8 | Alerta | 0,080191 | 0,047978 | 0,080191 |
| 30 | 104/66 | 79 | 84 | 20 | 88 | 3,2 | 1,8 | Alerta | 0,119571 | 0,071401 | 0,119571 |
| 40 | 103/65 | 78 | 85 | 20 | 88 | 3,3 | 1,7 | Alerta | 0,158557 | 0,094469 | 0,158557 |
| 50 | 101/64 | 76 | 85 | 20 | 87 | 3,3 | 1,7 | Somnoliento | 0,197212 | 0,117197 | 0,197212 |
| 60 | 99/63 | 75 | 86 | 19 | 86 | 3,4 | 1,6 | Somnoliento | 0,235599 | 0,139601 | 0,235599 |

**Las dos lecturas difieren en 60 de sus 61 minutos, y ninguna cruza el primer corte.** Al minuto 60 la elegida dice
0,2356 y la descartada 0,1396: la diferencia, **0,0960**, es lo que la extracción subida aporta por encima de lo que la
saturación sola explica. Descompuesto: saturación sola 0,1396, extracción sola 0,1046, las dos juntas 0,2356 — menos
que su suma, porque la rampa las compone en un solo eje.

**Qué revisar aquí, y es la pregunta de `MECH-D1`:** esta paciente, con la presión casi intacta y la saturación en 86,
¿tiene una consecuencia cerebral **añadida** por estar extrayendo más oxígeno del normal? La lectura elegida dice que
sí y la pone en 0,2356; la descartada dice que no y la deja en 0,1396. **En esta paciente las dos caben dentro de
«Alerta»**: la elección no cambia la categoría de nadie aquí, sólo la afirmación.

---

## 3 · La embolia de 61 años: donde la **magnitud** se rompe, no la dirección

`pulmonary_embolism_61m`. Está aquí porque **llega con un déficit declarado** —entrega de arribo 0,34 y deuda de
arribo 20,0— y porque en él la lectura elegida está en su **techo** desde el primer minuto.

| min | PA | PAM | FC | FR | SpO₂ | relleno | lactato | consciencia | elegida | descartada | la de hoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 86/54 | 65 | 96 | 26 | 88 | 5,0 | 4,8 | Alerta | **1,000000** | 0,000000 | 1,000000 |
| 10 | 85/53 | 64 | 97 | 25 | 87 | 5,1 | 4,5 | Alerta | 1,000000 | 0,024892 | 1,000000 |
| 20 | 84/53 | 63 | 99 | 25 | 87 | 5,2 | 4,3 | Somnoliento | 1,000000 | 0,049419 | 1,000000 |
| 30 | 83/52 | 63 | 100 | 25 | 86 | 5,2 | 4,1 | Somnoliento | 1,000000 | 0,073599 | 1,000000 |
| 40 | 82/52 | 62 | 102 | 25 | 86 | 5,3 | 3,9 | Somnoliento | 1,000000 | 0,097445 | 1,000000 |
| 50 | 82/51 | 61 | 103 | 25 | 85 | 5,4 | 3,8 | Somnoliento | 1,000000 | 0,120972 | 1,000000 |
| 60 | 81/51 | 61 | 105 | 25 | 84 | 5,5 | 3,6 | Somnoliento | 1,000000 | 0,144195 | 1,000000 |

**La lectura elegida llegaría a «Sin respuesta» y la pantalla muestra «Somnoliento».** El ACS de tronco se comporta
igual, con la pantalla en «Alerta».

Lo que esto enseña, y es el hallazgo que **detiene** la elección de la regla de composición: un tejido que extrae 2,5
veces lo normal tiene una PO2 de extremo capilar en el límite crítico, y la rampa lo lee como fallo difusivo **total**.
Pero extraer al límite de la reserva es **compensación**, no fallo. La **dirección** de `MECH-D1` sigue decidida; su
**magnitud** en ese tramo no.

**Qué revisar aquí, y es la decisión que hace falta:** ¿la extracción máxima, por sí sola y con la demanda cubierta, es
un insulto cerebral? Y si lo es, ¿contra qué PO2 de extremo capilar se mide su gravedad? Dos observaciones que la
persona docente necesita al lado: este paciente **llega** con entrega 0,34 y deuda 20, de modo que el techo viene de su
arribo declarado y no del encuentro; y la saturación arterial de 88 a 84, por sí sola, sólo da 0,1442.

---

## 4 · Las dos hemorragias: la elección es **libre** y la lectura de hoy cuenta dos veces

`gi_bleed_57m` y `gi_bleed_72f`, la familia con autoridad viva de desarrollo de presión.

| min | PA | PAM | FC | FR | SpO₂ | relleno | lactato | consciencia | elegida | descartada | la de hoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 88/54 | 65 | 124 | 26 | 97 | 5,0 | 4,4 | Alerta | 0,000000 | 0,000000 | 0,000000 |
| 10 | 85/52 | 63 | 125 | 26 | 97 | 5,1 | 4,4 | Alerta | 0,000000 | 0,000000 | 0,028473 |
| 20 | 83/51 | 61 | 126 | 26 | 97 | 5,2 | 4,4 | Alerta | 0,000000 | 0,000000 | 0,057799 |
| 30 | 80/49 | 60 | 126 | 26 | 97 | 5,4 | 4,4 | Alerta | 0,000000 | 0,000000 | 0,088024 |
| 40 | 78/48 | 58 | 127 | 26 | 97 | 5,5 | 4,4 | Somnoliento | 0,000000 | 0,000000 | 0,119203 |
| 50 | 75/46 | 56 | 128 | 26 | 97 | 5,6 | 4,4 | Somnoliento | 0,000000 | 0,000000 | 0,151404 |
| 60 | 73/45 | 54 | 129 | 26 | 97 | 5,7 | 4,4 | Somnoliento | 0,000000 | 0,000000 | 0,184703 |

*(`gi_bleed_72f` da el mismo cuadro desde otro arribo —98/62, FC 112, relleno 4,0— y la misma columna de hoy, hasta
0,185663, con la pantalla en «Alerta» al minuto 60.)*

**Tres cosas a la vez, y las tres importan.**

1. **La elegida y la descartada coinciden en 0 en los 61 minutos.** Con la reserva neutra de 1,0 que esta familia
   hereda, la extracción que el paciente *realiza* **es** la normal: el techo la topa. Elegir `K1` o `K3` **no cambia
   nada** en la familia con autoridad viva.
2. **La lectura de HOY es la única de las tres que dice algo**, y sube hasta 0,1847. Lo que afirma es un déficit
   difusivo producido por una extracción que este paciente **no puede realizar** — y el faltante del que viene ya lo
   lleva el déficit efectivo, que es positivo en esos **mismos 60 minutos**. Es la doble cuenta, vista en un paciente.
3. **Y la reserva de 1,0 es la razón de todo esto**, no una propiedad de la hemorragia: es el neutro del que el propio
   núcleo dice que «no es un valor fisiológico». Subiéndola un paso —a 1,5— sobre una copia de prueba, la elección pasa
   a costar 60 de 61 minutos y la elegida llega a 0,1847, **con la misma extracción requerida**. Lo que cambia es el
   paciente, no el encuentro.

**Qué revisar aquí:** si una persona con una hemorragia digestiva y una PAM de 54 debe tener **cero** reserva de
extracción —que es lo que hoy dice su perfil por omisión— o la de las otras cinco familias. Esa pregunta es previa a
`MECH-D1` y la decide un perfil de familia, no una rampa.

---

## 5 · El costo de distribución, en los tres llenados del mismo paciente

`gi_bleed_57m` con norepinefrina a tasa absoluta, en las tres posiciones del gradiente de volumen con que `W4` e `Y1`
se midieron. **Las dos columnas de la derecha no son comparables en nivel**: la base de `W4` recorta un 25 % plano
desde el minuto 0 y la elegida no recorta nada antes de que pase algo. Lo comparable es la **forma**; el número que
decide es la pérdida frente al curso **sin tratar**, que está en el otro documento (21,19 · 19,37 · 18,64).

### 5.1 Lecho vacío (llegada 0,20)

| min | PA | FC | FR | SpO₂ | relleno | consciencia | llenado | al lecho (`W4`) | al lecho (elegido) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 88/54 | 124 | 26 | 97 | 5,0 | Alerta | 0,2000 | 0,750000 | 1,000000 |
| 40 | 72/44 | 135 | 34 | 97 | 6,6 | Somnoliento | 0,1490 | 0,473849 | 0,617300 |
| 80 | 49/30 | 147 | 38 | 97 | 7,7 | Obnubilado | 0,1020 | 0,322837 | 0,411471 |
| 120 | 28/17 | 155 | 39 | 97 | 8,7 | Obnubilado | 0,0579 | 0,181926 | 0,227059 |

### 5.2 Lecho medio (llegada 0,35)

| min | PA | FC | FR | SpO₂ | relleno | consciencia | llenado | al lecho (`W4`) | al lecho (elegido) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 88/54 | 124 | 26 | 97 | 5,0 | Alerta | 0,3500 | 0,750000 | 1,000000 |
| 40 | 85/52 | 129 | 34 | 97 | 6,0 | Alerta | 0,3086 | 0,560733 | 0,739678 |
| 80 | 74/46 | 138 | 38 | 97 | 6,5 | Somnoliento | 0,2704 | 0,488912 | 0,638539 |
| 120 | 64/39 | 145 | 39 | 97 | 7,0 | Obnubilado | 0,2346 | 0,420985 | 0,544651 |

### 5.3 Lecho lleno (llegada 0,50)

| min | PA | FC | FR | SpO₂ | relleno | consciencia | llenado | al lecho (`W4`) | al lecho (elegido) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 88/54 | 124 | 26 | 97 | 5,0 | Alerta | 0,5000 | 0,750000 | 1,000000 |
| 40 | 90/55 | 126 | 34 | 97 | 5,7 | Alerta | 0,4681 | 0,595486 | 0,789427 |
| 80 | 84/52 | 133 | 38 | 97 | 6,0 | Alerta | 0,4388 | 0,555342 | 0,732295 |
| 120 | 79/48 | 139 | 39 | 97 | 6,3 | Alerta | 0,4112 | 0,516608 | 0,677801 |

**Qué revisar aquí:** la afirmación es que el **mismo** vasopresor, en el **mismo** paciente, cuesta más cuanto más
vacío está el tanque — y el paciente de arriba, que pasa de 88/54 a 28/17 mientras el de abajo se mantiene en 79/48,
es lo que esa afirmación significa en una sala. Dos preguntas al lado: si el relleno capilar de 8,7 s del lecho vacío
y el de 6,3 s del lleno son lo que la clínica espera a los 120 minutos; y si la consciencia debe quedarse en
«Obnubilado» con una presión de 28/17.

---

## 6 · Lo que este paquete **no** es

No es una revisión docente: **ninguna persona docente ha leído ninguna de estas trayectorias** y el paquete lo dice de
sí mismo (`reviewed_by_faculty = False`). No está registrado en el almacén de ninguna revisión, no cuenta para ninguna
retención y no sustituye ninguna lectura humana. Las lecturas candidatas no llegan a ninguna pantalla, no cambian lo
que ve el residente, no tocan la puntuación y no tienen ninguna autoridad. Las vitales son las de la trayectoria
certificada tal como está publicada: esta capa **sólo lee**.
