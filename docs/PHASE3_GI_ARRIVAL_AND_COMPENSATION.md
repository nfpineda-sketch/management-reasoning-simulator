# Estado de llegada, respuesta cardíaca y respuesta respiratoria de la hemorragia digestiva (D0, D1, D2)

Encargo docente del 2026-12-20. Resuelve las tres decisiones como **un solo problema** —el estado del paciente al
llegar y su capacidad de responder— y regenera las clases de intervención sobre los dos casos en una misma
línea temporal.

**Qué es y qué no es.** Es un experimento de **desarrollo**: mide lo que la fisiología publicada hace y lo que no
puede expresar. No elige ni calibra un parámetro, no escribe ningún registro de revisión, no toca `clinical_core/`
ni el lector, no amplía ninguna autoridad y no se validó clínicamente. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en
`False` y el piloto con residentes sigue pospuesto.

**Candidato.** Rama `phase-3-gi-arrival-development-snapshot`, sobre la Enmienda 4
(`PHASE2_AMENDMENT_4`, digesto `830a7186…`), que sigue **CANDIDATE**: todo lo de aquí corre bajo la vista previa
de certificación y **no es evidencia de que el linaje real la acepte**.

---

## 1. D0 — El estado fisiológico de llegada, por capas

`runtime_arrival_state.py` separa el estado de llegada en las **siete capas** que el encargo pidió distinguir, y
dice de cada campo si el caso lo declara, si está en su valor neutro, o si **el núcleo tiene el campo y el caso no
lo declara**. No inventa capas: cada una se nombra con campos reales de `Anchors`.

| Capa | Lo que el caso declara | Lo que el núcleo tiene y el caso deja vacío |
|---|---|---|
| 1 · estado basal | `intrinsic_sinus_rate` 100,0 | `intrinsic_respiratory_rate`, `reference_preload_fraction` |
| 2 · pérdida sanguínea y déficit de volumen | Hb 6,7 (varón) / 6,4 (mujer) | `preload_fraction` |
| 3 · entrega y demanda de oxígeno | `arrival_delivery_ratio` 0,85; SpO₂ 97/96 | — |
| 4 · deuda acumulada | `arrival_oxygen_debt` 120 / 60 | — |
| 5 · producción y aclaramiento de lactato | `arrival_lactate_excess` | `arrival_bicarbonate`, `arrival_paco2` |
| 6 · mecanismos compensatorios ya activos | — (se derivan de 3 y 4) | — |
| 7 · características individuales | `chronotropic_reserve_bpm` 63 / 48 | — |

**Hallazgo material.** El **déficit de volumen no está declarado en absoluto**: la capa 2 sólo tiene hemoglobina.
`preload_fraction` y `reference_preload_fraction` existen en el núcleo y los dos casos las dejan vacías, de modo
que «cuánta sangre falta» hoy entra al modelo **sólo** por la razón de entrega de la capa 3. Y la capa 5 entra sin
su amortiguación: `arrival_bicarbonate` y `arrival_paco2` vacíos son la razón de que D2 no pueda distinguir el
lactato de la acidemia (§3).

### Robustez del candidato elegido

Se perturbó cada valor de llegada de forma razonable y se midió el efecto a los 120 minutos del curso tratado:

| Perturbación | FC | FR | lactato | relleno |
|---|---|---|---|---|
| deuda ±20 % | ∓2,5 /min | ∓1,1–1,6 /min | ∓0,93 | **0,000** |
| exceso de lactato, a cada extremo de su banda | **0,00** | ∓0,1–0,5 /min | ∓0,08–0,39 | **0,000** |
| frecuencia intrínseca ±10 | ±10,0 exacto | 0,00 | 0,000 | **0,000** |
| razón de entrega, extremo **alto** | −2,9 /min | −1,3 /min | −0,53 | **0,000** |
| razón de entrega, extremo **bajo** | **+20,86 /min** | +2,60 /min | **+3,278** | **0,000** |

Tres lecturas, y las tres importan:

1. **El candidato es robusto donde debe serlo.** Mover la deuda un 20 % cambia la frecuencia 2,5 /min: el estado
   de llegada no es un equilibrio fino que se rompa con una estimación distinta.
2. **El exceso de lactato no determina la frecuencia cardíaca: la mueve 0,00 /min.** Es la confirmación medida de
   lo que el encargo pedía no asumir —que un lactato determine una única deuda—: en esta fisiología son dos
   entradas separadas y la frecuencia sólo lee una.
3. **La fragilidad es asimétrica y está toda en la razón de entrega**, hacia el extremo bajo: +20,9 /min de
   frecuencia y +3,3 mmol/L de lactato, contra ≤3 /min hacia el alto. Es la variable que hay que acotar primero si
   alguna vez se calibra esta llegada.

Y un hallazgo negativo que atraviesa toda la tabla: **el relleno capilar no se mueve con ninguna perturbación del
estado de llegada** (0,000 en las diez). Es independiente de la llegada y sólo responde a lo que pasa después.

---

## 2. D1 — La respuesta cardíaca: seis palancas, no una

La Enmienda 4 añadió la reserva cronotrópica por paciente. El encargo pidió explícitamente **no** tratarla como la
solución de la variabilidad individual, y la medición le da la razón. `test_gi_chronotropic_capacity.py` barre las
**seis** palancas juntas sobre el varón (llegada / sin tratar a los 120):

| Palanca | Recorrido | Llegada | Sin tratar @120 | Qué hace |
|---|---|---|---|---|
| intensidad simpática (`hr_per_sympathetic_drive`) | 10 → 35 | 109,9 → 131,8 | 115,0 → 143,5 | mueve las dos juntas |
| **sensibilidad barorrefleja** (`sympathetic_per_pressure_deficit`) | 0,5 → 4,0 | **123,8 invariante** | 132,0 → 136,7 | **la única que mueve el deterioro sin mover la llegada** |
| ganancia de la deuda (`debt_to_sympathetic_gain`) | 1/240 → 1/60 | 112,3 → 141,6 | — | mueve las dos |
| frecuencia intrínseca | ±10 | desplazamiento puro, +1 por +1 | — | traslada la curva entera |
| **reserva cronotrópica** | 20 → 75 | 117,0 → 124,1 | 119,1 → 135,2 | **importa, y sobre todo por debajo de 30** |
| bloqueo beta | 0 → 0,75 | 123,8 → 106,2 | — | baja la llegada y **aplana** el ascenso a 3,3 /min |

**La reserva sola no resuelve la variabilidad**: entre 20 y 75 mueve la llegada 7,1 /min, mientras la intensidad
simpática la mueve 21,9 y el bloqueo beta 17,6. Su efecto es real pero está en el extremo bajo del recorrido —por
encima de 30 la respuesta ya no la toca— y por eso la Enmienda 4 es una pieza del problema, no el problema.

### Dos fenotipos, declarados por capacidad y no por edad

| | llegada | sube sin tratar | baja con tratamiento | separación |
|---|---|---|---|---|
| `PRESERVED_COMPENSATION` (varón) | 123,77 | +10,33 | **15,31** | 25,64 |
| `BLUNTED_COMPENSATION` (varón) | 104,95 | +1,99 | **2,52** | 4,51 |
| diferencia | 18,82 | 8,34 | 12,79 | 21,13 |

Esto es exactamente lo que el encargo pidió: **la reanimación modifica la respuesta compensatoria de forma
distinta en cada fenotipo** (15,31 /min contra 2,52 /min), sin que ninguno de los dos quede fijado por la edad.
El fenotipo apagado combina cuatro palancas —intensidad 10, barorreflejo 0,5, reserva 30, bloqueo 0,5—, y ninguna
de ellas sola lo produce.

**Hallazgo estructural.** La llegada y la capacidad compensatoria **no son independientes**: el fenotipo apagado
llega a 104,95 /min, **19,05 por debajo** de los 123,8 /min que el caso tiene escritos. No es un defecto que haya
que corregir ajustando la llegada: un paciente con la respuesta apagada **no puede** llegar a esa frecuencia, y
clínicamente eso *es* el fenómeno —la «estabilidad engañosa» del paciente betabloqueado—. Lo que no se puede
hacer es pedir las dos cosas a la vez: la frecuencia escrita y la respuesta apagada.

---

## 3. D2 — Por qué la frecuencia respiratoria sube de 26 a 36,5

La pregunta del encargo tiene una respuesta exacta, no una interpretación. `test_gi_respiratory_decomposition.py`
reconstruye el valor que el núcleo reporta con un error ≤0,01 /min y lo separa en sus términos:

| | varón 57 a | mujer 72 a |
|---|---|---|
| FR de llegada | 26,0 | 24,0 |
| término **ventilatorio** (basal), todo el encuentro | **14,00 constante** | **14,93 constante** |
| término **metabólico** a los 120 min, tratado | 22,47 | 18,46 |
| parte metabólica de la FR final | **61,6 %** | 55,2 % |
| atribuido al lactato **ya en la llegada** | 12,0 de 26 (**topado por el piso**) | 9,07 de 24 |
| saturación del techo metabólico, tratado / sin tratar | 88 % / **96 %** | 73 % / 88 % |

**El ascenso de 26 a 36,5 es íntegramente metabólico: el término ventilatorio no se mueve ni un decimal en 120
minutos.** Y como el impulso satura, una diferencia de 2,7 mmol/L de lactato entre el curso tratado y el no tratado
se traduce en **≤2,4 /min** de frecuencia respiratoria, cuando la misma diferencia mueve la frecuencia cardíaca
25,6 /min.

### Sensibilidad: cuál de los tres parámetros manda

| Parámetro | Recorrido | FR @120 | Comportamiento |
|---|---|---|---|
| ganancia (`rr_per_lactate`) | 3 → 18 | 33,2 → **36,9** (máx. en 9) → 34,4 | **no monótona**; todo el recorrido cabe en 2 /min alrededor del valor vivo |
| **techo** (`rr_metabolic_max`) | 10 → 30 | **27,01 → 36,47** | monótono: **es la palanca real del nivel** |
| umbral (`lactate_drive_threshold`) | 2,0 → 4,0 | 34,57 → **45,08** | **al revés de lo intuitivo**, y en direcciones opuestas en los dos casos (mujer a 5,0 → 24,00) |

Que la ganancia no sea monótona y el umbral se comporte al revés **no es un error de la medición**: es lo que
produce el reparto entre el término ventilatorio y el metabólico cuando el piso lo topa. Subir la ganancia atribuye
más FR de llegada al lactato, lo que **baja** el término ventilatorio y deja la FR final casi donde estaba.

### ¿Consecuencia plausible del sangrado, o limitación del mecanismo?

**Limitación del mecanismo modelado**, y la vía alternativa está identificada. El impulso respiratorio es función
del **lactato**, no de la acidemia: `respiratory_quotient` es `None`, la mecánica respiratoria está apagada y no
hay lector de distrés (`distress_to_respiratory_drive_gain` `None`). El núcleo **sí tiene** la vía ácido-base
(`clinical_core/acid_base.py`, con `arrival_bicarbonate`, `arrival_paco2` e `intrinsic_respiratory_rate`), pero
encenderla exige una cadena declarada de prerrequisitos: el cociente respiratorio exige la mecánica respiratoria
(P2T-5), y la mecánica exige la física ácido-base y la eficiencia de ventilación.

Dicho clínicamente: el modelo responde a la **dirección** correcta —una hemorragia que acumula deuda taquipneiza—
pero por el canal equivocado, y la magnitud que entrega está comprimida por la saturación del techo. Dos pacientes
con lactatos muy distintos respiran casi igual. Eso es lo que hay que resolver, y no se resuelve ajustando la FR
para que reproduzca el motor heredado.

---

## 4. Regeneración integral: ocho clases, una línea temporal

`test_gi_integral_regeneration.py` corre los dos casos bajo las **ocho clases** —las seis que el encargo pidió
comparar, más la recuperación tras el control de la fuente y su propio control— con
el mismo estado de llegada, el mismo perfil y las mismas doce columnas: presión (sistólica, diastólica, media),
gasto cardíaco relativo, entrega de oxígeno relativa, deuda, hemoglobina, FC, FR, lactato, relleno capilar y
consciencia. Las órdenes de volumen las mapea el adaptador heredado certificado; la norepinefrina no —el mapeo no
tiene intervención de sombra para ella— y su escritor lo construye la capa de tono de la Fase 3 con las constantes
ya ratificadas de `COMMON_TONE_DEVELOPMENT_SNAPSHOT_V1`.

**Cambio a los 120 minutos contra el curso sin tratar.** El signo dice si la clase es mejor o peor que no hacer
nada (varón de 57 años; la mujer de 72 da la misma estructura con la mitad de la deuda de llegada):

| Clase | PAM | gasto | entrega | deuda | Hb | FC | FR | lactato | relleno | consciencia |
|---|---|---|---|---|---|---|---|---|---|---|
| cristaloide | **+1,0** | +0,016 | +0,005 | **−0,8** | −0,07 | −0,71 | −0,01 | −0,02 | −0,082 | **0** |
| transfusión | +10,0 | +0,154 | +0,450 | **−108,5** | +1,86 | −25,05 | −2,36 | −2,72 | −0,769 | **0** |
| vasopresor | +5,4 | **−0,084** | **−0,083** | **+17,3** | 0,00 | −0,43 | +0,22 | **+0,49** | **+0,42** | **0** |
| combinada | **+17,3** | +0,067 | +0,327 | −96,4 | +1,77 | −27,74 | −1,47 | −2,01 | −0,334 | **0** |
| *(sin tratar @120)* | *60,4* | *0,924* | *0,911* | *164,9* | *6,6* | *134,1* | *38,8* | *10,56* | *5,38* | *0* |

Siete hallazgos, todos de magnitud y no sólo de dirección:

1. **El vasopresor solo compra presión y pierde perfusión en todo lo demás.** +5,4 mmHg de PAM, y al mismo tiempo
   el gasto cae 8,4 puntos, la entrega 8,3, la deuda empeora 17,3 y el relleno capilar **empeora 0,42 s respecto de
   no hacer nada**. Es decir: en los dos pacientes el vasopresor sin volumen y sin capacidad de transporte es
   **peor que no hacer nada en todas las variables de perfusión**, y mejor sólo en la que se mira en el monitor.
   Es la enseñanza clínica correcta y el núcleo la produce sin que nadie se la haya escrito.
2. **La transfusión es la única clase que revierte la deuda**: de 120 de llegada a 56,4, con la Hb subiendo 1,86
   g/dL por dos unidades (≈0,93 por unidad, dentro del ancla docente) y la FC bajando 25 /min. Magnitud plausible.
3. **Un litro de cristaloide no cambia casi nada a las dos horas**: +1,0 mmHg y **−0,8 de 165 puntos de deuda**,
   con la hemoglobina cayendo por dilución. La dirección es correcta; la magnitud es prácticamente nula, y
   clínicamente un litro de cristaloide en esta situación produce más mejoría transitoria que eso. Queda declarado
   como hallazgo abierto, no como acierto.
4. **Agregarle el vasopresor a la transfusión da más presión y peor deuda.** La combinación es la mejor en presión
   (+17,3) y la **segunda** en deuda (−96,4 contra −108,5) y en relleno capilar (−0,33 contra −0,77). La
   comparación conjunta deja ver lo que ninguna clase sola muestra: el vasopresor **le resta** a la transfusión.
5. **La consciencia vale 0 en las 112 filas de la regeneración.** Ninguna clase, ni la combinación, ni el deterioro
   sin control de la fuente la mueve en ninguno de los dos pacientes. Es el canal neurológico que E4 encontró en
   cero, ahora medido también **bajo intervención**: la consciencia no distingue ninguna de las clases.

Y, confirmando D2 desde otro ángulo: a los 120 minutos la **FR separa a las clases por 2,6 /min** (varón)
mientras la **deuda las separa por 125,8**. La respiración casi no informa sobre cuál intervención se eligió.

**Invariancia verificada.** El curso sin tratar es **idéntico** con y sin el lector del tono declarado, en los dos
pacientes: declarar la vía del tono no mueve a quien no la escribe.

### La recuperación posterior al control de la fuente

El encargo pidió también «recuperación posterior, conforme avance D6». D6 **no está cableado**, pero la
recuperación **sí es alcanzable con la fisiología publicada**: la interconsulta de gastroenterología lleva a la
endoscopia que el motor heredado realiza, y el mapeo certificado la entrega como `EndoscopicHemostasis`. Para medir
qué cambia la endoscopia y **nada más**, la clase `source_controlled` (reanimación + interconsulta) corre junto a su
control exacto `resuscitated_only` (la misma reanimación, sin interconsulta).

**Lo que el control definitivo de la fuente cambia, a los 120 minutos:**

| | PAM | FC | relleno | **deuda** | **Hb** | **FR** | **lactato** | consciencia |
|---|---|---|---|---|---|---|---|---|
| varón 57 a (endoscopia al min 60) | +1,9 | −1,11 | −0,148 | **0,000** | **0,000** | **0,000** | **0,000** | 0 |
| mujer 72 a (**la endoscopia no ocurre**) | 0,000 | 0,000 | 0,000 | **0,000** | **0,000** | **0,000** | **0,000** | 0 |

Dos hallazgos materiales, y los dos son nuevos:

6. **Controlar la fuente es casi invisible.** En el varón la endoscopia ocurre al minuto 60 y a los 120 deja la
   deuda, la hemoglobina, la frecuencia respiratoria y el lactato **exactamente iguales**; lo único que mueve es
   +1,9 mmHg de presión, −1,1 /min de frecuencia y −0,15 s de relleno capilar. Es coherente con lo que ya se sabía
   —la pérdida de sangre apenas mueve la hemoglobina (−0,1 g/dL en 120 minutos sin tratar)— y lo lleva a su
   conclusión: **en esta fisiología detener el sangrado no cambia el curso**. Es el límite de la escala de la tasa
   (`TD-148`) visto desde la intervención que más debería importar.
7. **Con las mismas órdenes, en la mujer de 72 años la endoscopia no ocurre.** El motor heredado no produce
   contribuidor de hemostasia ninguno: su condición —el paciente reanimado— no se cumple en el horizonte, y por eso
   sus doce diferencias son **cero exactas**. Es un hallazgo del **motor heredado**, no del núcleo, y es la primera
   vez que se mide: concuerda con lo que E4 dejó abierto —el control de la fuente es alcanzable en la página viva
   por la interconsulta y **nunca fue revisado**—.

**Qué de D6 no cabe aquí.** La clase `source_controlled` da la recuperación que la fisiología publicada produce, y
es real. Lo que no da son los otros cuatro desenlaces de D6 (`clinical_source_control.py`, rama
`phase-3-gi-source-control`): `GIHaemorrhage` lleva **una** tasa constante y **una** fracción post-hemostasia, sin
calendario por minuto, de modo que el control parcial, el fallido y el resangrado **no tienen dónde expresarse**.
Cablear D6 no es ajustar un número: es darle al contribuidor una serie por minuto, lo que es una **enmienda del
núcleo**.

**Qué no se regeneró.** Las **veinte pantallas** de revisión de la etapa 3B. Ésas salen de la autoridad viva, que
no toma su llegada de esta instantánea; regenerarlas exige una decisión docente sobre cablear el estado de llegada,
que no está tomada. Lo que aquí se regeneró es la fisiología que cualquiera de las veinte muestra por debajo.
`uncontrolled_source` es, exactamente, el curso sin tratar: **D6 es el candidato que lo cambiaría y no está
cableado**.

---

## 5. Verificación

| Archivo | Pruebas | Resultado |
|---|---|---|
| `test_phase3_arrival_state_layers.py` (D0, capas) | 10 | pasan |
| `test_phase3_arrival_snapshot.py` (D0, instantánea y robustez) | 14 | pasan |
| `test_phase3_chronotropic_capacity.py` (D1) | 11 | pasan |
| `test_phase3_respiratory_decomposition.py` (D2) | 10 | pasan |
| `test_phase3_integral_regeneration.py` (regeneración) | 20 | pasan |
| **total** | **65** | **65 pasan, 0 fallas** |

Todas bajo `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_4`, que **no es evidencia de que el linaje real acepte
la Enmienda 4**: sigue `CANDIDATE`.

---

## 6. Lo que esto NO hace

- No elige ni calibra ningún parámetro. Ni el estado de llegada, ni ninguna de las seis palancas, ni ninguno de los
  tres parámetros respiratorios.
- No enciende la vía ácido-base, no declara `preload_fraction`, no toca el techo metabólico.
- No cablea el estado de llegada a la autoridad viva ni a ninguna pantalla. Lo que ve el residente no cambió.
- No escribe ningún registro de revisión, no cuenta para ninguna retención y **no sustituye una revisión docente**.
- No toca `clinical_core/`, el lector, las instantáneas ni las concesiones.
- No amplía ninguna autoridad, no inicia el piloto y no se validó clínicamente.

## 7. Decisiones docentes pendientes

1. **El déficit de volumen de la capa 2.** Hoy no está declarado: «cuánta sangre falta» entra sólo por la razón de
   entrega. Declarar `preload_fraction` es la primera decisión de D0 y exige un ancla docente.
2. **La vía ácido-base de D2.** Encenderla es la única forma de separar el lactato de la acidemia, y arrastra la
   mecánica respiratoria, la física ácido-base y la eficiencia de ventilación. Es una decisión de alcance, no un
   ajuste.
3. **El techo metabólico respiratorio.** Es la palanca real del nivel de la FR y hoy comprime la diferencia entre
   pacientes a ≤2,4 /min. Cambiarlo es recalibrar, y no está autorizado.
4. **Los dos fenotipos de D1.** Si se adoptan, hay que aceptar que un paciente con la respuesta apagada **no llega**
   a la frecuencia escrita del caso: o se cambia la frecuencia escrita, o se acepta la diferencia como parte del
   fenotipo.
5. **La consciencia en cero.** Medida ahora también bajo intervención. Sigue abierta desde E4 y la regeneración
   la agrava: ninguna de las ocho clases la mueve.
6. **Controlar la fuente no cambia el curso, y en un paciente ni siquiera ocurre.** Las dos cosas son decisiones
   de alcance: la primera es la escala de la tasa de sangrado (`TD-148`); la segunda es la condición del motor
   heredado para la endoscopia, que nunca fue revisada.
7. **El vasopresor que le resta a la transfusión.** Dirección plausible, magnitud por revisar.
8. **El litro de cristaloide que no hace nada.** Magnitud por revisar.
