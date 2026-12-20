# Instantánea de llegada de la hemorragia digestiva, elegida para desarrollo

Estado: **candidato de desarrollo**, en la rama experimental `phase-3-gi-arrival-development-snapshot`, sobre la
Enmienda 4. No es calibración clínica, no es autoridad, no cambia lo que ve el residente y **nada registrado la
lee**. La aprobación clínica definitiva de estas magnitudes es una decisión posterior, como la propia autorización
del 2026-12-20 dice.

Decisiones: `FD-E4-23` (D0), `FD-E4-24` (D1), `FD-A4-01`. Módulos: `runtime_arrival_snapshot.py`,
`test_gi_arrival_snapshot_compare.py`, `test_phase3_arrival_snapshot.py` (14 pruebas).

---

## 1. Qué se eligió, y por qué ése

| | 57m | 72f |
|---|---:|---:|
| deuda de oxígeno de llegada | **120** | **60** |
| frecuencia sinusal intrínseca | 100 | 100 |
| exceso de lactato de llegada | punto medio | punto medio |
| razón de entrega de llegada | punto medio | punto medio |
| **reserva cronotrópica individual** | **63 /min** | **48 /min** |
| edad, y techo implicado (220 − edad) | 57 → 163 | 72 → 148 |
| reserva que la familia da hoy a todos | 75 | 75 |
| vectores admisibles de los que sale | 6 de 162 | 12 de 162 |
| diferencia con la frecuencia de llegada escrita | **+0,11 /min** | **+0,39 /min** |

**La regla de selección, declarada:** de los vectores que cumplen los cinco criterios de la región ya medida —tres
de **orden**, una **tolerancia que el propio repositorio declara** (±5 /min en la llegada) y una **cota publicada**
(lactato de llegada entre 4 y 10 mmol/L)—, el de menor diferencia absoluta con la frecuencia de llegada escrita y,
después, el **punto medio** de cada banda que quede libre. El punto medio no es preferencia por el centro: es el
único punto de una banda declarada que no se compromete con ninguno de sus extremos, y los dos extremos siguen
disponibles como los testigos `LOW` y `HIGH` que la región ya tiene.

**La reserva es una decisión de modelado y se declara como tal:** el techo de la frecuencia sinusal de cada
paciente se toma como 220 menos su edad, una regla publicada y gruesa que sobreestima la dispersión entre
individuos y que ninguna parte de este repositorio trata como verdad clínica.

---

## 2. Qué cambia: las cuatro variables inertes se mueven

Las dos curvas canónicas de cada caso, recalculadas en el integrador del propio núcleo a 120 minutos. «Inerte»
significa que el valor no se movió **en absoluto** del de llegada en todo el encuentro.

### 57 años, varón

| Variable | Certificada, tratado | Declarada, tratado | Certificada, sin tratar | Declarada, sin tratar |
|---|---:|---:|---:|---:|
| frecuencia cardíaca | 124 → **124 (inerte)** | 124 → **108,46** | 124 → 129,97 | 124 → **134,10** |
| frecuencia respiratoria | 26 → **26 (inerte)** | 26 → **36,47** | 26 → 27,10 | 26 → **38,83** |
| lactato | 4,40 → **4,40 (inerte)** | 4,40 → **7,83** | 4,40 → 4,60 | 4,40 → **10,55** |
| relleno capilar | 5,00 → 4,55 | 5,00 → 4,55 | 5,00 → 5,38 | 5,00 → 5,38 |

**Separación tratado / sin tratar a los 120 minutos:** FC **25,64**, FR 2,36, lactato **2,725**, relleno 0,829.

### 72 años, mujer

| Variable | Certificada, tratado | Declarada, tratado | Certificada, sin tratar | Declarada, sin tratar |
|---|---:|---:|---:|---:|
| frecuencia cardíaca | 112 → **112 (inerte)** | 112 → **101,95** | 112 → 117,98 | 112 → **123,47** |
| frecuencia respiratoria | 24 → **24 (inerte)** | 24 → **33,38** | 24 → 25,63 | 24 → **39,55** |
| lactato | 3,40 → **3,40 (inerte)** | 3,40 → **4,89** | 3,40 → 3,60 | 3,40 → **6,80** |
| relleno capilar | 4,00 → 3,55 | 4,00 → 3,55 | 4,00 → 4,38 | 4,00 → 4,38 |

**Separación a los 120 minutos:** FC **21,52**, FR 6,17, lactato 1,909, relleno 0,829.

Las tres variables que estaban clavadas en el curso tratado —frecuencia, frecuencia respiratoria y lactato— se
mueven ahora en la dirección que los criterios pedían, y la separación entre tratar y no tratar deja de ser cero.
Ésa era la causa única aguas arriba que la revisión preliminar de E4 identificó, y la instantánea la resuelve.

---

## 3. Qué NO arregla

1. **La frecuencia respiratoria se dispara.** Con el lactato real, el término metabólico la lleva a **33–40 /min**,
   muy por encima de los **17** que muestra la sala. La magnitud del acoplamiento lactato → ventilación es lo que D2
   dejó abierto, y ahora tiene número: no se toca ningún coeficiente aquí.
2. **El relleno capilar no cambia.** Depende del gasto, no de la deuda. Es coherente con su mecanismo y con el
   hallazgo de que el relleno es el acierto del núcleo, pero significa que la instantánea no acerca el relleno a la
   sala.
3. **La reserva individual apenas mueve nada a estas severidades**, que es el hallazgo material de D1. Ver §4.
4. **Las veinte pantallas de revisión no se regeneraron.** Salen de la autoridad viva de desarrollo, que no toma su
   llegada de esta instantánea. Cablearla ahí es un paso aparte y una decisión docente aparte. Lo que sí se
   regeneró es la **fisiología** sobre la que las veinte están construidas: las dos curvas canónicas de cada caso.

---

## 4. La reserva cronotrópica, aislada: dónde empieza a morder

Mismo vector, misma severidad, sólo cambia la reserva. Curso sin tratar, 120 minutos, varón de 57 años:

| Reserva (/min) | Llegada | Sin tratar a 120 | Tratado a 120 | Separación |
|---:|---:|---:|---:|---:|
| 10 | 109,87 | 109,99 | 106,92 | 3,07 |
| 15 | 113,97 | 114,82 | 107,70 | 7,12 |
| 20 | 116,97 | 119,14 | 108,03 | 11,11 |
| 30 | 120,47 | 125,63 | 108,29 | 17,34 |
| 40 | 122,18 | 129,67 | 108,39 | 21,28 |
| **48** | 122,96 | 131,74 | 108,42 | 23,32 |
| **63** (elegida) | 123,77 | **134,10** | 108,46 | 25,64 |
| 75 (la de la familia) | 124,11 | 135,18 | 108,47 | 26,71 |

**El hallazgo material de D1:** pasar de la reserva de la familia (75) a la del paciente de 57 años (63) mueve la
frecuencia a las dos horas **1,08 /min**; la del paciente de 72 (48), **1,24 /min**. A estas severidades la reserva
individual **no produce una diferencia clínicamente apreciable** entre un paciente de 57 y uno de 72 años. La causa
está identificada y es estructural: el incremento simpático del núcleo vale `reserva · tanh(impulso / reserva)`, de
modo que mientras el impulso quede muy por debajo de la reserva la tangente hiperbólica es casi lineal y la reserva
no cambia nada.

La reserva **empieza a morder por debajo de 40 /min**, y el precio es que la lectura de llegada también baja: a 20
la llegada se aleja más de 5 /min de la escrita y rompe la tolerancia que el repositorio declara. La banda de
reservas que respeta esa tolerancia en el varón es **≥ 30**; en la mujer, por tener menor impulso, tolera bastante
menos.

**Lo que esto le plantea a la decisión docente:** si lo que se quiere representar es el paciente añoso que no monta
la taquicardia y parece engañosamente estable, un techo por edad no alcanza. O la reserva se declara mucho más
baja —y entonces hay que aceptar que la lectura de llegada baje con ella—, o el mecanismo que falta no es un techo
sino una **ganancia** reducida. Ninguna de las dos se implementa aquí.

---

## 5. Verificación

`test_phase3_arrival_snapshot.py`: **14 pruebas**, todas en verde, sobre este candidato. Fijan lo medido —el
vector, la reserva, las cuatro variables que se mueven, las cifras de separación, la frecuencia respiratoria que se
dispara, el relleno que no cambia, la reserva que apenas mueve nada y el punto en que empieza a morder— y la
declaración de que las veinte pantallas no se regeneraron.

**No se tocó:** `clinical_core/`, el lector, las instantáneas ratificadas, las concesiones, la puntuación, ninguna
pantalla del residente ni ningún registro sellado. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y el piloto
sigue pospuesto.
