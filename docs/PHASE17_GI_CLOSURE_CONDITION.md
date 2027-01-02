# La condición de cierre de la hemorragia digestiva, hecha decidible

**Rama:** `phase-13-integration`. **Tramo de deuda:** `(3450, 3499)`. **Qué lo abre:** el **punto 19**.

El punto 19 pide la condición de cierre de GI con siete situaciones: «deterioro, recuperación, tratamiento parcial,
tardío, combinado, control de la fuente y desenlaces desfavorables», con encuentros completos y sustitución
demostrada. Hasta ahora esa condición **no era decidible**: no existía en el árbol ninguna lista de sus requisitos,
de modo que «¿está GI cerrada?» se contestaba por impresión.

**Lo que esta capa no hace:** no corre ningún encuentro nuevo. Lee el conjunto **ya sellado** de las veinte
trayectorias de la etapa 3B, generadas con la autoridad viva de desarrollo de presión y el control manual de
norepinefrina tal como están publicados. Regenerarlas costaría unos 19 minutos y no añadiría certeza sobre lo que
aquí se pregunta.

**Cómo se clasifica:** sobre las **series y la línea de tiempo**, nunca sobre el título. Una prueba lo comprueba
por inspección de la fuente, en la función y en sus cuatro ayudantes. El motivo no es teórico: el defecto que el
segundo sucesor de este mismo conjunto tuvo que declarar fue exactamente un título que prometía un paso de
vasopresor que el curso no alcanzaba.

## Las siete situaciones, medidas sobre las veinte

| situación | trayectorias | cómo se decide |
|---|---|---|
| DETERIORATION · *deterioro* | 18 / 20 | la presión sistólica termina por debajo de la de llegada, o el lactato termina por encima |
| RECOVERY · *recuperación* | 4 / 20 | la presión sistólica sube al menos 5 mmHg desde su mínimo después del primer tratamiento |
| PARTIAL_TREATMENT · *tratamiento parcial* | 4 / 20 | el registro declara pasos del plan que no ocurrieron (`not_reached` no vacío) |
| LATE_TREATMENT · *tratamiento tardío* | 0 / 20 | el primer tratamiento marcado ocurre después del minuto 0 |
| COMBINED_TREATMENT · *tratamiento combinado* | 12 / 20 | la línea de tiempo ejecuta dos clases distintas de tratamiento o más |
| SOURCE_CONTROL · *control de la fuente* | 0 / 20 | algún paso ejecutado pide control definitivo de la fuente |
| UNFAVOURABLE_OUTCOMES · *desenlaces desfavorables* | 20 / 20 | el encuentro termina en la frontera de desarrollo sin control de la fuente |

## Hallazgo material: **faltan dos de las siete**, y no es pobreza del léxico

**Ninguna de las veinte trayectorias pide control definitivo de la fuente.** Comprobado enumerando las acciones:
las veinte ejecutan **12 acciones distintas en total** —cristaloide, glóbulos, norepinefrina al iniciar, subir,
bajar y suspender, y «Reassess in 15 minutes»—, y ninguna nombra endoscopia, gastroenterología ni control de la
fuente con ningún vocabulario.

**Ningún primer tratamiento llega tarde.** Los dieciocho escenarios con tratamiento lo marcan en el **minuto 0**;
los otros dos (`3B-M-H` y `3B-F-H`) son «sin tratamiento por dos horas» y no tratan nunca. Es decir: o se trata
al minuto 0, o no se trata.

**Y sin embargo las dos existen en el árbol.** El estudio del control de la fuente produce **cinco desenlaces por
paciente** —hemostasia lograda, parcial, fallida, resangrado y resangrado con rehemostasia—, diez trayectorias con
su calendario por minuto sobre las que ya corren los once invariantes de coherencia. Medido: cubren
`SOURCE_CONTROL` **10 / 10** y `LATE_TREATMENT` **10 / 10**, porque el control llega al **minuto 35** y el
resangrado al **80**. Cuesta unos seis segundos leerlas enteras, así que no hay razón de eficiencia para no
mirarlas.

Por eso el requisito **R1 se cumple** —las siete situaciones ocurren en trayectorias reales— y el hueco del
paquete docente conserva su nombre propio y separado. Son dos cosas distintas, y confundirlas borraría el
hallazgo: que una situación exista en el árbol no la pone delante de quien revisa.

Lo que eso cuesta, dicho sin rodeos: **la revisión docente que se prepare sobre este conjunto no puede
pronunciarse** sobre el control de la fuente —la intervención que decide el desenlace de una hemorragia
digestiva— ni sobre la consecuencia del retraso. No es que el simulador no los tenga: el control de la fuente es
alcanzable en la página viva por la interconsulta de gastroenterología, y así lo registró la traza de manejo. Es
que **este conjunto no los ejerce**.

## Una limitación de esta medición, no del conjunto

`UNFAVOURABLE_OUTCOMES` da **20 / 20** porque su criterio es «termina en la frontera sin control de la fuente»:
la **misma ausencia** que deja `SOURCE_CONTROL` en cero pone esa cifra en veinte. La cifra es literalmente cierta
y a la vez poco informativa, y **no** debe leerse como veinte desenlaces desfavorables distintos: se midió una
frontera común. Queda declarado en `COUPLED_CRITERIA` y fijado por una prueba.

## Los cinco requisitos del cierre

| requisito | ¿cumplido? | medición | fuente |
|---|---|---|---|
| `R1_THE_SEVEN_SITUATIONS_ARE_COVERED` | **no** | 5 de 7 situaciones cubiertas | census(), sobre el conjunto sellado de la etapa 3B |
| `R2_EVERY_SITUATION_IS_GOVERNED_BY_THE_CORE` | **no** | el encuentro va por 3 / 24 (sbp, dbp, map) | test_integration_metrics_analysis.the_eight(), métrica 2 |
| `R3_EVERY_DOMAIN_PASSES_THE_SIX_CAUSAL_TESTS` | **no** | gi_acid_base 3 / 6, gi_intravascular_volume 4 / 6, gi_laboratory 2 / 6, gi_pressure 6 / 6 | test_causal_substitution_analysis.all_scores(), punto 31 |
| `R4_THE_ENCOUNTERS_ARE_COMPLETE` | **no** | las veinte terminan en la frontera de desarrollo, antes del control definitivo de la fuente | census(), campo `boundary` de cada trayectoria |
| `R5_NO_SITUATION_REPEATS_ANOTHERS_COURSE` | **no** | 4 trayectorias registran el curso de otra | census(), campo `same_course_as`, declarado por el segundo sucesor |

**Veredicto: la familia NO está cerrada** (1 de 5 requisitos cumplidos: R1).

**El que ata es `R2_EVERY_SITUATION_IS_GOVERNED_BY_THE_CORE`.** R1 y R5 ya se cumplen y R3 depende de las dos pruebas causales que una concesión concede; R2 es el único requisito que ninguna decisión sobre GI resuelve por sí sola, porque exige que el núcleo gobierne campos que hoy ni siquiera viajan desde la sala.

## Qué no queda establecido

* que la fisiología de cualquiera de estas situaciones sea clínicamente correcta
* que una persona docente haya revisado ninguna de las veinte trayectorias
* que cubrir una situación autorice a usarla con residentes
* que el conjunto sellado represente el estado de hoy del motor, si el motor cambió después


## La frontera: una disyunción, no una ausencia

Al medir R4 sobre las dos fuentes —y no sólo sobre el conjunto, que es como estaba primero— aparece algo que la
redacción inicial no decía:

| material | ¿son encuentros? | ¿pasan la frontera? |
|---|---|---|
| las veinte del conjunto de revisión | **sí** | no |
| los diez desenlaces del control de la fuente | no | **sí** (240 min, hemostasia al 35, resangrado al 80) |

**Lo que pasa la frontera no es un encuentro, y lo que es un encuentro no la pasa.** Los desenlaces son calendarios
fisiológicos sin residente: `interventions`, `steps_given` y `decision_points` están vacíos en los cinco.

Lo que cerraría R4 es un encuentro, con las decisiones del residente registradas, que siga después del control
definitivo de la fuente. Hoy el control de la fuente **es alcanzable** en la página viva por la interconsulta de
gastroenterología, y el piloto lo acota a propósito: la primera solicitud termina el encuentro en la frontera.
Levantar esa barrera es **decisión docente, no de implementación**.
