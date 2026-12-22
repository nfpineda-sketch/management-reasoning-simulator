# Fase 4 · Trayectorias comparativas de los mecanismos comunes: un paciente por familia (2026-12-22)

**Para revisión docente. Candidatos experimentales y provisionales: nada validado clínicamente, nada aprobado, nada
encendido, ninguna autoridad ampliada. Ninguna de estas lecturas llega a ninguna pantalla y ninguna cambia lo que ve
el residente.** `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

Capa: `test_physiology_common_mechanisms_trajectories.py`, **sólo lectura**. Las mediciones y las elecciones están en
`docs/PHASE4_PHYSIOLOGY_COMMON_MECHANISMS.md`; aquí van **los pacientes**, que es lo que el encargo pidió revisar, y
**no se pide ninguna magnitud aislada**.

---

## 0 · Cómo se leen estas tablas, y cómo **no**

**Las constantes vitales de un paciente son las mismas cualquiera que sea la lectura candidata**, dígito a dígito. No
es un descuido de la presentación: ninguna capa ejecutable lee la rampa difusiva, así que elegir una lectura u otra no
mueve una presión, una frecuencia ni un nivel de consciencia de ninguna pantalla. Una prueba lo comprueba por búsqueda:
**0** módulos que no sean de prueba nombran estas lecturas.

**Lo que cambia entre columnas es lo que se afirma del cerebro de ese paciente.** Dos bloques por tabla:

| bloque | qué lleva |
|---|---|
| **el paciente** | presión, PAM, FC, FR, SpO₂, relleno capilar, lactato y consciencia, con las palabras del castellano **ya aprobado** del simulador |
| **las siete cantidades** | demanda, entrega, extracción utilizada, reserva disponible, agotamiento, déficit efectivo y carga reversible, cada una en su unidad y **sin mezclarlas** |
| **las lecturas candidatas** | `H0` la publicada, `H2` la elegida y `H3` el control negativo, en la escala de deterioro [0, 1] del núcleo |

Los minutos mostrados son cada **10**, declarados de antemano: enseñar sólo los minutos donde la diferencia se ve sería
la calibración al resultado deseado que el mandato prohíbe.

**Dónde mirar primero.** La columna **«compensando»**: dice si en ese minuto el paciente tiene la demanda **cubierta**
y **todavía le queda reserva**. Que una lectura candidata ponga carga cerebral en una fila con «sí» es, exactamente, la
afirmación que esta revisión decide.

---

## 1 · La embolia de 33 años: **la paciente de la pregunta**

`pulmonary_embolism/pulmonary_embolism_33f`. Reserva de extracción 2,5; ganancia de déficit a tono 0,5.
**61 de sus 61 minutos son compensación con margen, y la lectura publicada le pone carga en 60.**

| min | PA | PAM | FC | FR | SpO₂ | relleno | lactato | consciencia | compensando | entrega | usa | reserva libre | agotamiento | déficit | D | `H0` | `H2` | `H3` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 110/70 | 83 | 82 | 21 | 90 | 3,0 | 2,0 | Alerta | **sí** | 1,0000 | 1,0000 | 1,5000 | 0,0000 | 0,0000 | 0,0 | 0,000000 | 0,000000 | 0,0000 |
| 10 | 108/69 | 82 | 83 | 21 | 89 | 3,1 | 1,9 | Alerta | **sí** | 0,9765 | 1,0241 | 1,4759 | 0,0160 | **0,0000** | 0,0 | **0,040357** | **0,000000** | 0,0160 |
| 20 | 106/68 | 81 | 83 | 20 | 89 | 3,1 | 1,8 | Alerta | **sí** | 0,9532 | 1,0491 | 1,4509 | 0,0327 | **0,0000** | 0,0 | **0,080191** | **0,000000** | 0,0327 |
| 30 | 104/66 | 79 | 84 | 20 | 88 | 3,2 | 1,8 | Alerta | **sí** | 0,9302 | 1,0750 | 1,4250 | 0,0500 | **0,0000** | 0,0 | **0,119571** | **0,000000** | 0,0500 |
| 40 | 103/65 | 78 | 85 | 20 | 88 | 3,3 | 1,7 | Alerta | **sí** | 0,9074 | 1,1020 | 1,3980 | 0,0680 | **0,0000** | 0,0 | **0,158557** | **0,000000** | 0,0680 |
| 50 | 101/64 | 76 | 85 | 20 | 87 | 3,3 | 1,7 | Somnoliento | **sí** | 0,8848 | 1,1302 | 1,3698 | 0,0868 | **0,0000** | 0,0 | **0,197212** | **0,000000** | 0,0868 |
| 60 | 99/63 | 75 | 86 | 19 | 86 | 3,4 | 1,6 | Somnoliento | **sí** | 0,8625 | 1,1594 | 1,3406 | 0,1063 | **0,0000** | 0,0 | **0,235599** | **0,000000** | 0,1063 |

**Léelo así.** Al minuto 60 esta mujer de 33 años cubre su demanda entera —déficit **0,0000**, deuda **0,0**— con una
extracción de 1,1594 veces la normal, y le queda **1,3406** de reserva por reclutar: ha gastado el **10,6 %** de su
margen. Su presión está casi intacta y su saturación es 86.

**Qué se decide aquí.** ¿Tiene esta paciente una consecuencia cerebral **añadida** por estar extrayendo más oxígeno del
normal, cuando su consumo está cubierto y le sobra el 89 % de su margen? La lectura publicada (`H0`) dice que **sí** y
la pone en 0,2356. La elegida (`H2`) dice que **no** y la deja en 0,0000, y manda ese 0,2356 al **margen difusivo
gastado**, donde significa «ha consumido parte de su reserva difusiva», no «su cerebro está sufriendo».

**Las dos caben dentro de «Alerta»** por los cortes publicados del núcleo, así que la elección no cambia la categoría
de nadie **aquí**. Lo que cambia es la afirmación — y es la misma afirmación que en el edema hipertensivo, los otros
60 de los 120 minutos.

---

## 2 · El síndrome coronario agudo de tronco: donde la lectura **satura** y el déficit es real

`acs/acs_70f_left_main`. Reserva 2,5; ganancia 0,5. **Llega con la reserva ya agotada y con un déficit declarado.**

| min | PA | PAM | FC | FR | SpO₂ | relleno | lactato | consciencia | compensando | entrega | usa | reserva libre | agotamiento | déficit | D | `H0` | `H2` | `H3` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 104/66 | 79 | 92 | 26 | 94 | 3,0 | 3,1 | Alerta | no | **0,3400** | **2,5000** | **0,0000** | **1,0000** | **0,1500** | **20,000** | **1,000000** | **1,000000** | 1,0000 |
| 10 | 103/65 | 78 | 93 | 25 | 94 | 3,1 | 3,0 | Alerta | no | 0,3337 | 2,5000 | 0,0000 | 1,0000 | 0,1658 | 21,570 | 1,000000 | 1,000000 | 1,0000 |
| 20 | 102/64 | 77 | 94 | 25 | 94 | 3,1 | 2,9 | Alerta | no | 0,3273 | 2,5000 | 0,0000 | 1,0000 | 0,1818 | 23,300 | 1,000000 | 1,000000 | 1,0000 |
| 30 | 100/64 | 76 | 95 | 25 | 94 | 3,2 | 2,8 | Alerta | no | 0,3209 | 2,5000 | 0,0000 | 1,0000 | 0,1977 | 25,190 | 1,000000 | 1,000000 | 1,0000 |
| 40 | 99/63 | 75 | 96 | 25 | 94 | 3,3 | 2,7 | Alerta | no | 0,3146 | 2,5000 | 0,0000 | 1,0000 | 0,2135 | 27,237 | 1,000000 | 1,000000 | 1,0000 |
| 50 | 98/62 | 74 | 97 | 25 | 94 | 3,4 | 2,6 | Alerta | no | 0,3083 | 2,5000 | 0,0000 | 1,0000 | 0,2292 | 29,443 | 1,000000 | 1,000000 | 1,0000 |
| 60 | 96/61 | 73 | 99 | 24 | 94 | 3,4 | 2,6 | Alerta | no | **0,3021** | 2,5000 | 0,0000 | 1,0000 | **0,2448** | **31,805** | 1,000000 | 1,000000 | 1,0000 |

**Léelo así.** Esta paciente **no** está compensando con margen en ningún minuto: su agotamiento vale 1,0000 desde el
minuto 0 y su déficit es positivo desde el minuto 0. La elección de `F-1` **no la toca**: `H0` y `H2` coinciden en
1,000000 en los 61 minutos, porque aquí el consumo de verdad **no** está cubierto.

**Qué se decide aquí, y es lo que sigue abierto.** La **magnitud**. La lectura dice «fallo difusivo total» desde el
primer minuto mientras la pantalla muestra «Alerta» y el núcleo la lee en 0. Dos observaciones al lado: esta paciente
**llega** con entrega 0,34 y deuda 20, de modo que el techo viene de su **arribo declarado** y no de lo que pasa en el
encuentro; y su lactato **baja** de 3,1 a 2,6 mientras su deuda **sube** de 20,0 a 31,8, que es el aclaramiento del
núcleo haciendo su trabajo y probablemente otra pregunta para ti.

*(La embolia de 61 años se comporta igual, con la pantalla en «Somnoliento». Sus dos trayectorias ya estaban en el
paquete anterior y no se repiten aquí.)*

---

## 3 · La hemorragia digestiva: la familia donde **dos de los cuatro canales están inertes**

`gi_bleed/gi_bleed_57m`. Reserva de extracción **1,0** —el neutro del que el propio núcleo dice que «no es un valor
fisiológico»— y ganancia de déficit a tono **0,0**. La otra hemorragia da el mismo cuadro desde otro arribo.

| min | PA | PAM | FC | FR | SpO₂ | relleno | lactato | consciencia | compensando | entrega | usa | reserva libre | agotamiento | déficit | D | `H0` | `H2` | `H3` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 88/54 | 65 | 124 | 26 | 97 | 5,0 | 4,4 | Alerta | no | 1,0000 | 1,0000 | **0,0000** | **—** | 0,0000 | 0,000 | 0,000000 | 0,000000 | **—** |
| 10 | 85/52 | 63 | 125 | 26 | 97 | 5,1 | 4,4 | Alerta | no | 0,9700 | 1,0000 | **0,0000** | **—** | 0,0300 | 0,135 | 0,000000 | 0,000000 | **—** |
| 20 | 83/51 | 61 | 126 | 26 | 97 | 5,2 | 4,4 | Alerta | no | 0,9401 | 1,0000 | **0,0000** | **—** | 0,0599 | 0,570 | 0,000000 | 0,000000 | **—** |
| 30 | 80/49 | 60 | 126 | 26 | 97 | 5,4 | 4,4 | Alerta | no | 0,9103 | 1,0000 | **0,0000** | **—** | 0,0897 | 1,303 | 0,000000 | 0,000000 | **—** |
| 40 | 78/48 | 58 | 127 | 26 | 97 | 5,5 | 4,4 | Somnoliento | no | 0,8807 | 1,0000 | **0,0000** | **—** | 0,1193 | 2,333 | 0,000000 | 0,000000 | **—** |
| 50 | 75/46 | 56 | 128 | 26 | 97 | 5,6 | 4,4 | Somnoliento | no | 0,8512 | 1,0000 | **0,0000** | **—** | 0,1488 | 3,659 | 0,000000 | 0,000000 | **—** |
| 60 | 73/45 | 54 | 129 | 26 | 97 | 5,7 | 4,4 | Somnoliento | no | **0,8219** | 1,0000 | **0,0000** | **—** | **0,1781** | **5,279** | 0,000000 | 0,000000 | **—** |

**El guion de la columna «agotamiento» no es un cero: es un «no está definido».** Un paciente sin capacidad de
compensación no puede haber gastado el 0 % de su margen, porque no tiene margen. Devolver un 0 allí sería decir que
está entero.

**Léelo así.** Esta persona pierde entrega hasta 0,8219, acumula una deuda de 5,279 y cae a una PAM de 54 **sin usar
un solo punto de extracción extra y sin un solo punto de tono**: los dos canales que el núcleo tiene para eso están
apagados en su perfil. Su frecuencia cardíaca sube de 124 a 129 —5 latidos en una hora— y su relleno capilar de 5,0 a
5,7 s.

**Qué se decide aquí, y es `F-2`.** La rejilla medida dice que las dos salidas son **excluyentes**:

| si se declara… | lo que gana | lo que pierde |
|---|---|---|
| **la reserva neutra de hoy (1,0) con la ganancia de tono de las otras cinco (0,5)** | el canal del tono se enciende: la PAM al minuto 60 sube de **53,91** a **57,55** | el déficit **empeora** (0,178141 → 0,201929) y la deuda también (5,279 → 6,035), que es el costo de la poscarga. El canal de extracción sigue muerto y el agotamiento sigue indefinido |
| **la reserva de las otras cinco (2,5), con cualquier ganancia** | el canal de extracción se enciende: 61 de 61 minutos con el agotamiento definido, gastando el 14,5 % del margen | **el déficit, la deuda y la señal aguda caen a CERO en los 61 minutos**, y con la señal muere el canal del tono. Una persona con PAM 54, lactato 4,4 y relleno 5,7 s quedaría, para el núcleo común, sin un solo déficit de oxígeno |

**Y la palanca de verdad no es ninguna de las dos.** Con una reserva de 2,5 un déficit residual exigiría una entrega por
debajo de **0,40**, y este curso no baja de **0,8219**. Lo que hace falta es que el caso **declare su severidad de
llegada** (`D0`), no que se le cambie la reserva. Esto es lo que este ciclo somete: **el orden**, no el valor.

**Mientras tanto, lo único que sí se puede encender sin apagar nada.** Dejar la reserva donde está y darle a esta
familia la ganancia de déficit a tono que **las otras cinco ya llevan** (0,5) — un valor que ya existe en el
repositorio, no uno nuevo. Al minuto 60, en los dos casos y **entero**:

| | `gi_bleed_57m` | `gi_bleed_72f` |
|---|---|---|
| **PAM** | 53,91 → **57,55** (**+3,64**) | 61,06 → **65,19** (**+4,12**) |
| **frecuencia cardíaca** | 129,4 → **128,2** (**−1,22**) | 117,5 → **116,2** (**−1,23**) |
| **relleno capilar** | 5,70 → 5,79 s | 4,70 → 4,79 s |
| **lactato** | 4,452 → 4,458 | 3,452 → 3,458 |
| **déficit funcional efectivo** | 0,1781 → **0,2019** | igual |
| **carga reversible acumulada** | 5,279 → **6,035** | igual |
| nivel de consciencia | sin cambio | sin cambio |
| agotamiento de la compensación | **sigue indefinido** | **sigue indefinido** |

**Mejor presión, peor déficit, y la frecuencia cardíaca BAJA.** Lo primero y lo segundo son la poscarga llevándose
salida, que es el costo que el núcleo ya declara para el tono. Lo tercero es que mejor presión es menos empuje
barorreflejo: si lo que se busca es un cuadro más taquicárdico (`C-D1`), **este par va en la dirección contraria**. Y
no resuelve `F-2`: el canal de extracción sigue sin capacidad.

---

## 4 · La intoxicación por opioides: **cero** de las siete, y aun así Obnubilado

`opioid/opioid_67f`. Reserva 2,5; ganancia 0,5. **Ejercita ninguna de las siete cantidades en sus 61 minutos.**

| min | PA | PAM | FC | FR | SpO₂ | relleno | lactato | consciencia | compensando | entrega | usa | reserva libre | agotamiento | déficit | D | `H0` | `H2` | `H3` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 104/62 | 76 | 66 | 8 | 84 | 2,0 | 2,2 | **Obnubilado** | sí | 1,0000 | 1,0000 | 1,5000 | 0,0000 | 0,0000 | 0,0 | 0,000000 | 0,000000 | 0,0000 |
| 20 | 104/62 | 76 | 66 | 7 | 84 | 2,0 | 2,0 | **Obnubilado** | sí | 1,0000 | 1,0000 | 1,5000 | 0,0000 | 0,0000 | 0,0 | 0,000000 | 0,000000 | 0,0000 |
| 40 | 104/62 | 76 | 66 | 7 | 84 | 2,0 | 1,9 | **Obnubilado** | sí | 1,0000 | 1,0000 | 1,5000 | 0,0000 | 0,0000 | 0,0 | 0,000000 | 0,000000 | 0,0000 |
| 60 | 104/62 | 76 | 66 | 6 | 84 | 2,0 | 1,7 | **Obnubilado** | sí | 1,0000 | 1,0000 | 1,5000 | 0,0000 | 0,0000 | 0,0 | 0,000000 | 0,000000 | 0,0000 |

**Léelo así.** Una mujer de 67 años con una frecuencia respiratoria de 6 y una saturación de 84 está Obnubilada en la
pantalla con la **entrega de oxígeno intacta**: índice 1,0000, extracción normal, cero déficit, cero deuda. Su
consciencia la fija el **estado neurológico primario** y ninguna de las siete cantidades del oxígeno dice nada de ella.

**Qué se revisa aquí.** Que eso sea coherente —y, si lo es, que la consciencia no puede colgar sólo de las siete—. Dos
preguntas al lado: si una saturación de 84 sostenida una hora debe dejar la entrega sistémica **exactamente** en 1,0000
(lo deja, porque la hemoglobina y el flujo están intactos y la saturación entra por el contenido, que el núcleo
normaliza contra el arribo del propio caso); y si un lactato que **baja** de 2,2 a 1,7 es lo que esperas de esta
paciente.

---

## 5 · La hipoglucemia: **sin tabla**, y por eso está

`HYPOGLYCEMIA_DEVELOPMENT_FAMILY_V1`. **No tiene corrida certificada** y no se le inventa una: es una familia de
desarrollo sin adaptador registrado (`READ_BY_ANY_REGISTERED_ADAPTER = False`), así que no hay ninguna trayectoria que
estos arneses puedan leer por los adaptadores.

Lo que **sí** se lee, de su propia familia:

| | |
|---|---|
| glucemia | **26 mg/dL** |
| nivel de consciencia | **arreactivo** |
| entrega de oxígeno relativa | **1,0** |
| hemoglobina y saturación | **sin mover** |
| lactato del déficit de oxígeno | **0,0** |

**Seis de las siete cantidades no tienen nada que leer aquí**, y ése es su aporte al paquete: **un paciente arreactivo
con la entrega de oxígeno intacta existe**. Ninguna hemorragia y ninguna hipoventilación producen este cuadro.

**Qué se revisa aquí.** Que la consciencia del simulador **no** puede derivarse sólo de las siete cantidades del
oxígeno, por bien separadas que estén — que es la misma conclusión a la que llegó el opioide por otra vía, y la razón
de que la vía multifactorial del núcleo exista aunque esté sin parametrizar.

---

## 6 · La maldistribución regional, en el mismo paciente con y sin vasopresor

`gi_bleed_57m`, llenado **alto**, minuto 120. La misma persona, dos cursos.

| | sin tratar | con norepinefrina |
|---|---|---|
| **presión** (PAM) | 53,73 | **58,61** |
| **flujo sistémico** | 0,8224 | 0,7476 |
| **perfusión regional** | 0,8224 | **0,6987** |
| **entrega de oxígeno** | 0,8107 | 0,7370 |
| **entrega regional de oxígeno** | 0,8107 | **0,6888** |
| déficit leído globalmente | 0,3109 | 0,3735 |
| déficit leído **regionalmente** | 0,3109 | **0,4145** |
| relleno capilar | 5,89 s | 6,26 s |
| tono | 1,000 | **1,200** |

**La presión sube casi 5 mmHg y la entrega regional de oxígeno baja un 15 %.** Esa es la afirmación entera de `W4`, y
las cuatro cantidades que la componen se mueven en direcciones distintas: ninguna pareja es un múltiplo fijo de otra en
ninguna de las diez corridas.

**Y hay un dato que conviene tener delante al revisarlo:** en esta familia el tono **no sube porque la fisiología lo
pida**. Su ganancia de déficit a tono vale **0,0**, así que sin tratar el tono se queda en 1,000 durante los 120
minutos. Todo el costo de distribución que se ve arriba es **costo de una intervención**, nunca de una compensación
espontánea.

**Y una cosa más que conviene saber antes de decidir.** Las cuatro cantidades llevan información independiente
**mientras el tono se mueve**. En los **90** minutos en que el tono ya está asentado en 1,200, tres de las cuatro son
el mismo número escalado por tres constantes —`presión/flujo = 78,4`, `presión/regional = 83,888`,
`flujo/regional = 1,07`— y en los cursos **sin tratar**, donde el tono no se mueve nunca, lo son durante todo el
curso. La única que se mantiene independiente es la **entrega de oxígeno**, porque lleva hemoglobina y saturación, que
no pasan por el tono. El costo de distribución existe y se paga **mientras** el tono cambia; después, no añade una
cantidad nueva.

**Qué se revisa aquí.** Si el relleno capilar de 6,26 s con norepinefrina frente a los 5,89 s sin ella es lo que la
clínica espera; si la afirmación «el mismo vasopresor, en el mismo paciente, cuesta más entrega regional cuanto más
vacío está el tanque» es la que quieres que el simulador haga; y si una perfusión regional que, con el tono quieto, es
el flujo sistémico por una constante merece ser una cantidad aparte en la pantalla o en la traza.

---

## 7 · Lo que este paquete **no** es

No es una revisión docente: **ninguna persona docente ha leído ninguna de estas trayectorias** y el paquete lo dice de
sí mismo (`REVIEWED_BY_FACULTY = False`). No está registrado en el almacén de ninguna revisión, no cuenta para ninguna
retención y no sustituye ninguna lectura humana. Las lecturas candidatas no llegan a ninguna pantalla, no cambian lo
que ve el residente, no tocan la puntuación y no tienen ninguna autoridad. Las vitales son las de la trayectoria
certificada tal como está publicada: esta capa **sólo lee**.

**Y no se te pide ninguna magnitud aislada.** Las cuatro decisiones que este paquete somete son, en este orden:

1. si **utilizar una reserva compensatoria con la demanda cubierta** es un insulto cerebral (§1);
2. si la **extracción máxima con el consumo NO cubierto** se lee en la categoría cerebral más profunda, y contra qué
   PO2 de extremo capilar (§2);
3. cuál de las **dos salidas excluyentes** de la hemorragia digestiva quieres, sabiendo que la palanca de verdad es la
   severidad de llegada (§3);
4. si la **maldistribución regional** debe ser un costo que el simulador afirme, sabiendo que hoy sólo lo paga quien
   recibe un vasopresor (§6).
