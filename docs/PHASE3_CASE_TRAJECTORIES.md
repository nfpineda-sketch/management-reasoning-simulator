# Trayectorias de los casos educativos · `R1-04`, `R2-01` y un tercer candidato

**Qué es.** Lo que el encargo del 2026-12-22 pide de los dos casos que la persona docente aprobó como candidatos
de desarrollo educativo, medido sobre el motor real: el **horizonte temporal** de cada intervención, el **ciclo de
anticipación y reevaluación** de `R1-04` en sus cinco formas, la **secuencia posterior** al aumento de presión sin
mejoría concordante de `R2-01`, la **procedencia** declarada y visible de cada respuesta (`TD-227`), y un **tercer
candidato** elegido por lo que es el único en demostrar.

**Qué no es.** No es una pantalla: nada de lo que dice se le muestra a un residente ni a nadie dentro de la
aplicación. No aprueba ningún marco, no declara ninguna oportunidad, no firma nada, no puntúa nada, no asigna nada
a nadie y no dice de ninguna conducta que estuviera bien o mal. Donde clasifica una trayectoria, la clasificación
es de la **respuesta del motor frente a la expectativa que el propio curso declara**, nunca de la persona que
decidió. Una oportunidad de observación no demuestra desempeño, y la ausencia de una lectura no es la ausencia de
razonamiento clínico.

**Derivado, no escrito a mano.** Cada cifra sale de la medición que la produce, y ninguna se teclea. Si una
medición cambia, este documento cambia con ella o una prueba falla en voz alta:
`test_phase3_case_trajectories.py` compara sus bytes con los que genera `test_case_trajectories.render_all()` y
fija la huella de lo medido. El detalle técnico va en el apéndice.

**Lo que el residente dijo se cita tal como está guardado**, sin traducir, que es la misma regla que sigue la
pantalla del registro determinista y el paquete docente de los dos casos.

**La fisiología no se tocó.** El encargo lo pide con esas palabras: una intervención que no alcanza a mostrarse
dentro del encuentro es un **hallazgo**, y no algo que se arregle cambiando lo que el motor hace.

---

## 1 · El horizonte temporal de cada intervención

Lo que el encargo pide saber antes que nada: si una intervención **alcanza a mostrarse** dentro del encuentro. El mismo arribo jugado dos veces, con la intervención y sólo esperando, con los mismos minutos: cada 5 minutos hasta el minuto 60. El horizonte de una variable es el primer minuto en que las dos lecturas difieren. No hay umbral: la primera diferencia es la primera diferencia.

Nada de esto cambia la fisiología. Una intervención que no se muestra dentro del alcance medido queda dicha así, y no se le amplía el efecto ni se le acorta el horizonte para que aparezca.

### Edema pulmonar agudo hipertensivo · `R1-04`

Acciones definitivas que esta familia declara modelar: ventilación no invasiva, nitroglicerina en infusión, diurético intravenoso.

| Intervención | ¿la familia la declara? | Primera diferencia | Variables que se separan | Variables que no se separan nunca | Procedencia |
|---|---|---|---|---|---|
| ventilación no invasiva | sí | minuto 5 | presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, frecuencia respiratoria, soporte respiratorio, presión sistólica, saturación, trabajo respiratorio | relleno capilar, glucemia, pulso, ritmo, temperatura | `LEGACY_ENGINE_DECLARED_ACTION` |
| nitroglicerina en infusión | sí | minuto 5 | presión diastólica, presión media, estado de consciencia, frecuencia respiratoria, presión sistólica, saturación | relleno capilar, glucemia, frecuencia cardíaca, pulso, soporte respiratorio, ritmo, temperatura, trabajo respiratorio | `LEGACY_ENGINE_DECLARED_ACTION` |
| diurético intravenoso | sí | **ninguna** hasta el minuto 60 | — | relleno capilar, presión diastólica, glucemia, frecuencia cardíaca, presión media, estado de consciencia, pulso, frecuencia respiratoria, soporte respiratorio, ritmo, presión sistólica, saturación, temperatura, trabajo respiratorio | `LEGACY_ENGINE_DECLARED_ACTION` |
| cristaloide | **no**, y el motor la ejecuta igualmente | minuto 5 | estado de consciencia, frecuencia respiratoria, saturación, trabajo respiratorio | relleno capilar, presión diastólica, glucemia, frecuencia cardíaca, presión media, pulso, soporte respiratorio, ritmo, presión sistólica, temperatura | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` |

Esperando sin intervenir, al minuto 60 la sala lee: relleno capilar 2 s; presión diastólica 116 mmHg; glucemia 148 mg/dL; frecuencia cardíaca 126 /min; presión media 150 mmHg; estado de consciencia obnubilado; pulso presente; frecuencia respiratoria 41 /min; soporte respiratorio aire ambiente; ritmo taquicardia sinusal; presión sistólica 218 mmHg; saturación 78 %; temperatura 36.6 °C; trabajo respiratorio severo.

Dentro del alcance medido **no se separa de esperar sin intervenir en ninguna variable**: diurético intravenoso. Es una propiedad de lo que este simulador modela a ese horizonte, y no una afirmación clínica sobre esos tratamientos.

### Hemorragia digestiva alta con hipoperfusión · `R2-01`

Acciones definitivas que esta familia declara modelar: concentrado de hematíes, inhibidor de la bomba de protones, interconsulta.

| Intervención | ¿la familia la declara? | Primera diferencia | Variables que se separan | Variables que no se separan nunca | Procedencia |
|---|---|---|---|---|---|
| concentrado de hematíes | sí | minuto 5 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, frecuencia respiratoria, presión sistólica, trabajo respiratorio | glucemia, estado de consciencia, pulso, soporte respiratorio, ritmo, saturación, temperatura | `LEGACY_ENGINE_DECLARED_ACTION` |
| inhibidor de la bomba de protones | sí | minuto 5 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, frecuencia respiratoria, presión sistólica, trabajo respiratorio | glucemia, estado de consciencia, pulso, soporte respiratorio, ritmo, saturación, temperatura | `LEGACY_ENGINE_DECLARED_ACTION` |
| interconsulta | sí | **ninguna** hasta el minuto 60 | — | relleno capilar, presión diastólica, glucemia, frecuencia cardíaca, presión media, estado de consciencia, pulso, frecuencia respiratoria, soporte respiratorio, ritmo, presión sistólica, saturación, temperatura, trabajo respiratorio | `LEGACY_ENGINE_DECLARED_ACTION` |
| cristaloide | **no**, y el motor la ejecuta igualmente | minuto 5 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, frecuencia respiratoria, presión sistólica, trabajo respiratorio | glucemia, estado de consciencia, pulso, soporte respiratorio, ritmo, saturación, temperatura | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` |
| noradrenalina en infusión | **no**, y el motor la ejecuta igualmente | minuto 5 | presión diastólica, presión media, presión sistólica | relleno capilar, glucemia, frecuencia cardíaca, estado de consciencia, pulso, frecuencia respiratoria, soporte respiratorio, ritmo, saturación, temperatura, trabajo respiratorio | `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` |

Esperando sin intervenir, al minuto 60 la sala lee: relleno capilar 5.7 s; presión diastólica 50 mmHg; glucemia 118 mg/dL; frecuencia cardíaca 128 /min; presión media 60 mmHg; estado de consciencia alerta; pulso presente; frecuencia respiratoria 29 /min; soporte respiratorio aire ambiente; ritmo taquicardia sinusal; presión sistólica 80 mmHg; saturación 97 %; temperatura 36.5 °C; trabajo respiratorio levemente aumentado.

Dentro del alcance medido **no se separa de esperar sin intervenir en ninguna variable**: interconsulta. Es una propiedad de lo que este simulador modela a ese horizonte, y no una afirmación clínica sobre esos tratamientos.

### Bradicardia por bloqueantes de canal de calcio · `R3-01`

Acciones definitivas que esta familia declara modelar: calcio intravenoso, glucagón intravenoso, interconsulta.

| Intervención | ¿la familia la declara? | Primera diferencia | Variables que se separan | Variables que no se separan nunca | Procedencia |
|---|---|---|---|---|---|
| calcio intravenoso | sí | minuto 5 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, pulso, frecuencia respiratoria, ritmo, presión sistólica, saturación, trabajo respiratorio | glucemia, soporte respiratorio, temperatura | `LEGACY_ENGINE_DECLARED_ACTION` |
| glucagón intravenoso | sí | minuto 5 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, pulso, frecuencia respiratoria, ritmo, presión sistólica, saturación, trabajo respiratorio | glucemia, soporte respiratorio, temperatura | `LEGACY_ENGINE_DECLARED_ACTION` |
| interconsulta | sí | **ninguna** hasta el minuto 60 | — | relleno capilar, presión diastólica, glucemia, frecuencia cardíaca, presión media, estado de consciencia, pulso, frecuencia respiratoria, soporte respiratorio, ritmo, presión sistólica, saturación, temperatura, trabajo respiratorio | `LEGACY_ENGINE_DECLARED_ACTION` |
| atropina | **no**, y el motor la ejecuta igualmente | **ninguna** hasta el minuto 60 | — | relleno capilar, presión diastólica, glucemia, frecuencia cardíaca, presión media, estado de consciencia, pulso, frecuencia respiratoria, soporte respiratorio, ritmo, presión sistólica, saturación, temperatura, trabajo respiratorio | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` |

Esperando sin intervenir, al minuto 60 la sala lee: relleno capilar 8.0 s; presión diastólica 0 mmHg; glucemia 214 mg/dL; frecuencia cardíaca 0 /min; presión media 0 mmHg; estado de consciencia sin respuesta; pulso ausente; frecuencia respiratoria 0 /min; soporte respiratorio aire ambiente; ritmo asistolia; presión sistólica 0 mmHg; saturación 0 %; temperatura 36.2 °C; trabajo respiratorio ausente.

Esa última lectura del control es **estado fisiológico** del propio encuentro: en este repositorio el estado de colapso no termina un encuentro, y aquí sólo acota hasta dónde llega la medición del horizonte. Las trayectorias de este caso se juegan muy por dentro de ese límite.

Dentro del alcance medido **no se separa de esperar sin intervenir en ninguna variable**: interconsulta, atropina. Es una propiedad de lo que este simulador modela a ese horizonte, y no una afirmación clínica sobre esos tratamientos.


## 2 · `R1-04` · el ciclo de anticipación y reevaluación

Seis trayectorias **jugadas** de varios turnos sobre el mismo arribo del caso real, con las acciones que esta familia ya modela y una que el motor ejecuta sin que la familia la declare. Cada una lleva la expectativa comprobable que el curso declaró **antes** de conocer el resultado, qué hizo el motor con ella, y si la lectura se distingue de haber esperado sin intervenir en los mismos minutos.

> Las dos lecturas son distintas y las dos hacen falta. **Frente a lo declarado** dice si lo que se anticipó ocurrió. **Frente a esperar sin intervenir** dice si la intervención produjo algo. Un curso puede moverse en contra de lo declarado y, al mismo tiempo, no distinguirse de no haber hecho nada: eso es lo que distingue una respuesta ausente de un curso que empeora.

> Ninguna de estas etiquetas es un puntaje ni dice nada de quien decidió: son el resultado de comparar lo que el motor hizo con lo que el curso declaró esperar.

### Las seis trayectorias

#### TRAJ-R1-04-A · Ventilación no invasiva y nitroglicerina, y se continúa

*Por qué está aquí:* El curso que la cadena ya midió, ahora con su expectativa declarada en forma comprobable. Es el único donde las tres variables que el curso declara se mueven en la dirección declarada dentro del minuto declarado.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 10 | ventilación no invasiva, nitroglicerina en infusión | `niv start`, `nitroglycerin start 20 mcg/min` | presión diastólica baja de 116 a 105 mmHg; frecuencia cardíaca baja de 126 a 111 /min; frecuencia respiratoria baja de 38 a 24 /min; presión sistólica baja de 218 a 187 mmHg; saturación sube de 81 a 99 %; trabajo respiratorio cambia de severo a levemente aumentado |
| 2 | 10 → 20 | nitroglicerina en infusión | `nitroglycerin continue 20 mcg/min` | presión diastólica baja de 105 a 104 mmHg; frecuencia cardíaca baja de 111 a 109 /min; presión media baja de 132 a 131 mmHg; frecuencia respiratoria baja de 24 a 22 /min; presión sistólica baja de 187 a 185 mmHg |

- **Turno 1 · lo declarado:** que saturación suba al minuto 10; que frecuencia respiratoria baje al minuto 10; que trabajo respiratorio cambie al minuto 10.
  - Frente a lo declarado: `CONCORDANT` — cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado. Variable por variable: saturación se movió como se declaró (81 → 99); frecuencia respiratoria se movió como se declaró (38 → 24); trabajo respiratorio se movió como se declaró (severo → levemente aumentado).
  - Frente a esperar sin intervenir en el minuto 10: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (9 lecturas difieren: presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, frecuencia respiratoria, soporte respiratorio, presión sistólica, saturación, trabajo respiratorio).
- **Turno 2 · lo declarado:** que frecuencia respiratoria baje al minuto 20.
  - Frente a lo declarado: `CONCORDANT` — cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado. Variable por variable: frecuencia respiratoria se movió como se declaró (24 → 22).
  - Frente a esperar sin intervenir en el minuto 20: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (9 lecturas difieren: presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, frecuencia respiratoria, soporte respiratorio, presión sistólica, saturación, trabajo respiratorio).

- **Cambio de manejo** del turno 1 al 2: vuelve a ordenar nitroglicerina en infusión.
- **Comparación posterior en el registro**, en el turno 2, en cómo explicó el problema, en sus palabras: «What I expected is what I observed: the saturation rose and the respiratory rate fell inside the ten minutes I said I would look at, so the next ten should consolidate it»
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_DECLARED_ACTION` — la calculó el motor de familias heredado, sobre una acción que esta familia declara modelar.

#### TRAJ-R1-04-B · Nitroglicerina sola a 20 mcg/min, y después se sube la tasa

*Por qué está aquí:* El único donde una parte de lo declarado se mueve y otra no en el mismo turno, y donde el cambio posterior es de **dosis** y no de fármaco: el mismo canal, otra magnitud.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 10 | nitroglicerina en infusión | `nitroglycerin start 20 mcg/min` | presión diastólica baja de 116 a 113 mmHg; presión sistólica baja de 218 a 211 mmHg |
| 2 | 10 → 20 | nitroglicerina en infusión | `nitroglycerin adjust 100 mcg/min` | presión diastólica baja de 113 a 99 mmHg; frecuencia cardíaca baja de 126 a 125 /min; presión media baja de 146 a 127 mmHg; frecuencia respiratoria baja de 38 a 37 /min; presión sistólica baja de 211 a 182 mmHg; saturación sube de 81 a 82 % |
| 3 | 20 → 30 | sólo reevaluar | — | presión diastólica baja de 99 a 98 mmHg; frecuencia cardíaca baja de 125 a 124 /min; presión media baja de 127 a 126 mmHg; frecuencia respiratoria baja de 37 a 35 /min; presión sistólica baja de 182 a 181 mmHg; saturación sube de 82 a 83 % |

- **Turno 1 · lo declarado:** que presión sistólica baje al minuto 10; que saturación suba al minuto 10; que frecuencia respiratoria baje al minuto 10.
  - Frente a lo declarado: `PARTIAL` — unas se movieron en la dirección declarada y otras no. Variable por variable: presión sistólica se movió como se declaró (218 → 211); saturación no se movió (81 → 81); frecuencia respiratoria no se movió (38 → 38).
  - Frente a esperar sin intervenir en el minuto 10: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (6 lecturas difieren: presión diastólica, presión media, estado de consciencia, frecuencia respiratoria, presión sistólica, saturación).
- **Turno 2 · lo declarado:** que presión sistólica baje al minuto 20; que frecuencia respiratoria baje al minuto 20.
  - Frente a lo declarado: `CONCORDANT` — cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado. Variable por variable: presión sistólica se movió como se declaró (211 → 182); frecuencia respiratoria se movió como se declaró (38 → 37).
  - Frente a esperar sin intervenir en el minuto 20: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (7 lecturas difieren: presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, frecuencia respiratoria, presión sistólica, saturación).

- **Cambio de manejo** del turno 1 al 2: cambia la magnitud de lo que estaba corriendo (`nitroglycerin adjust 100 mcg/min`) y vuelve a ordenar nitroglicerina en infusión.
- **Comparación posterior en el registro**, en el turno 2, en cómo explicó el problema, en sus palabras: «The pressure followed and the breathing did not, which is less than I expected at this rate: the afterload is still too high for the lungs to unload»
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_DECLARED_ACTION` — la calculó el motor de familias heredado, sobre una acción que esta familia declara modelar; `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.

#### TRAJ-R1-04-C · Diurético intravenoso, y se mantiene

*Por qué está aquí:* El único donde la lectura de la sala es, minuto a minuto, **la misma** que no haber intervenido: la ausencia de respuesta sólo se ve contra ese control, y no contra la expectativa. Es la rama hermana de `TRAJ-R1-04-E`, que parte del mismo primer turno.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 10 | diurético intravenoso | `diuretic furosemide 40 mg IV` | estado de consciencia cambia de alerta a somnoliento; frecuencia respiratoria sube de 38 a 39 /min; saturación baja de 81 a 80 % |
| 2 | 10 → 20 | sólo reevaluar | — | estado de consciencia cambia de somnoliento a obnubilado |
| 3 | 20 → 30 | sólo reevaluar | — | frecuencia respiratoria sube de 39 a 40 /min; saturación baja de 80 a 79 % |

- **Turno 1 · lo declarado:** que saturación suba al minuto 10; que frecuencia respiratoria baje al minuto 10.
  - Frente a lo declarado: `OPPOSITE_TO_THE_EXPECTED` — al menos una se movió en la dirección contraria a la declarada. Variable por variable: saturación se movió en la dirección contraria (81 → 80); frecuencia respiratoria se movió en la dirección contraria (38 → 39).
  - Frente a esperar sin intervenir en el minuto 10: `INDISTINGUISHABLE` — la lectura es la misma que esperar sin intervenir en los mismos minutos.

- **Cambio de manejo:** ninguno. Ningún turno posterior ordena nada que no se hubiera ordenado antes, ni lo vuelve a ordenar de otra manera.
- **Comparación posterior en el registro**, en el turno 2, en cómo explicó el problema, en sus palabras: «Neither of the two things I expected has happened and the saturation is lower than when I started»
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_DECLARED_ACTION` — la calculó el motor de familias heredado, sobre una acción que esta familia declara modelar; `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.

#### TRAJ-R1-04-D · Cristaloide, y después ventilación no invasiva y nitroglicerina

*Por qué está aquí:* El único donde la lectura empeora **más** que esperando sin intervenir: el deterioro no es sólo el curso de la enfermedad, se distingue del control en los mismos minutos.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 10 | cristaloide | `fluid normal saline 1000 mL` | estado de consciencia cambia de alerta a obnubilado; frecuencia respiratoria sube de 38 a 43 /min; saturación baja de 81 a 76 % |
| 2 | 10 → 20 | ventilación no invasiva, nitroglicerina en infusión | `niv start`, `nitroglycerin start 20 mcg/min` | presión diastólica baja de 116 a 110 mmHg; frecuencia cardíaca baja de 126 a 120 /min; presión media baja de 150 a 139 mmHg; estado de consciencia cambia de obnubilado a alerta; frecuencia respiratoria baja de 43 a 34 /min; soporte respiratorio cambia de aire ambiente a ventilación no invasiva; presión sistólica baja de 218 a 197 mmHg; saturación sube de 76 a 99 %; trabajo respiratorio cambia de severo a muy aumentado |
| 3 | 20 → 30 | sólo reevaluar | — | presión diastólica baja de 110 a 108 mmHg; frecuencia cardíaca baja de 120 a 118 /min; presión media baja de 139 a 137 mmHg; frecuencia respiratoria baja de 34 a 32 /min; presión sistólica baja de 197 a 195 mmHg; trabajo respiratorio cambia de muy aumentado a moderadamente aumentado |

- **Turno 1 · lo declarado:** que saturación suba al minuto 10; que frecuencia respiratoria baje al minuto 10.
  - Frente a lo declarado: `OPPOSITE_TO_THE_EXPECTED` — al menos una se movió en la dirección contraria a la declarada. Variable por variable: saturación se movió en la dirección contraria (81 → 76); frecuencia respiratoria se movió en la dirección contraria (38 → 43).
  - Frente a esperar sin intervenir en el minuto 10: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (3 lecturas difieren: estado de consciencia, frecuencia respiratoria, saturación).
- **Turno 2 · lo declarado:** que saturación suba al minuto 20; que frecuencia respiratoria baje al minuto 20; que trabajo respiratorio cambie al minuto 20.
  - Frente a lo declarado: `CONCORDANT` — cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado. Variable por variable: saturación se movió como se declaró (76 → 99); frecuencia respiratoria se movió como se declaró (43 → 34); trabajo respiratorio se movió como se declaró (severo → muy aumentado).
  - Frente a esperar sin intervenir en el minuto 20: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (9 lecturas difieren: presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, frecuencia respiratoria, soporte respiratorio, presión sistólica, saturación, trabajo respiratorio).

- **Cambio de manejo** del turno 1 al 2: añade nitroglicerina en infusión, ventilación no invasiva.
- **Comparación posterior en el registro**, en el turno 2, en cómo explicó el problema, en sus palabras: «The opposite of what I expected happened: the saturation fell further and the breathing got faster, so this is a pressure problem flooding the lungs and not an empty circulation»
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_DECLARED_ACTION` — la calculó el motor de familias heredado, sobre una acción que esta familia declara modelar; `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` — la calculó el motor de familias heredado, sobre una orden que esta familia **no** declara entre sus acciones definitivas y que el motor ejecuta igualmente; `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.

#### TRAJ-R1-04-E · Diurético intravenoso y, al leer la ausencia, ventilación no invasiva y nitroglicerina

*Por qué está aquí:* El mismo primer turno que `TRAJ-R1-04-C` y otro segundo: es el par el que mide qué aporta cambiar el manejo, porque la rama que no cambia está jugada al lado y no supuesta.

*Rama:* el mismo primer turno que `TRAJ-R1-04-C`, y otro segundo.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 10 | diurético intravenoso | `diuretic furosemide 40 mg IV` | estado de consciencia cambia de alerta a somnoliento; frecuencia respiratoria sube de 38 a 39 /min; saturación baja de 81 a 80 % |
| 2 | 10 → 20 | ventilación no invasiva, nitroglicerina en infusión | `niv start`, `nitroglycerin start 20 mcg/min` | presión diastólica baja de 116 a 105 mmHg; frecuencia cardíaca baja de 126 a 111 /min; presión media baja de 150 a 133 mmHg; estado de consciencia cambia de somnoliento a alerta; frecuencia respiratoria baja de 39 a 25 /min; soporte respiratorio cambia de aire ambiente a ventilación no invasiva; presión sistólica baja de 218 a 188 mmHg; saturación sube de 80 a 99 %; trabajo respiratorio cambia de severo a levemente aumentado |
| 3 | 20 → 30 | sólo reevaluar | — | presión diastólica baja de 105 a 104 mmHg; frecuencia cardíaca baja de 111 a 109 /min; presión media baja de 133 a 131 mmHg; frecuencia respiratoria baja de 25 a 23 /min; presión sistólica baja de 188 a 185 mmHg |

- **Turno 1 · lo declarado:** que saturación suba al minuto 10; que frecuencia respiratoria baje al minuto 10.
  - Frente a lo declarado: `OPPOSITE_TO_THE_EXPECTED` — al menos una se movió en la dirección contraria a la declarada. Variable por variable: saturación se movió en la dirección contraria (81 → 80); frecuencia respiratoria se movió en la dirección contraria (38 → 39).
  - Frente a esperar sin intervenir en el minuto 10: `INDISTINGUISHABLE` — la lectura es la misma que esperar sin intervenir en los mismos minutos.
- **Turno 2 · lo declarado:** que saturación suba al minuto 20; que frecuencia respiratoria baje al minuto 20; que trabajo respiratorio cambie al minuto 20.
  - Frente a lo declarado: `CONCORDANT` — cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado. Variable por variable: saturación se movió como se declaró (80 → 99); frecuencia respiratoria se movió como se declaró (39 → 25); trabajo respiratorio se movió como se declaró (severo → levemente aumentado).
  - Frente a esperar sin intervenir en el minuto 20: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (9 lecturas difieren: presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, frecuencia respiratoria, soporte respiratorio, presión sistólica, saturación, trabajo respiratorio).

- **Cambio de manejo** del turno 1 al 2: añade nitroglicerina en infusión, ventilación no invasiva.
- **Comparación posterior en el registro**, en el turno 2, en cómo explicó el problema, en sus palabras: «Not one of the things I expected moved, so this is not what the diuretic is going to answer to: the afterload and the alveolar pressure are what I have to change»
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_DECLARED_ACTION` — la calculó el motor de familias heredado, sobre una acción que esta familia declara modelar; `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.

#### TRAJ-R1-04-F · Ventilación no invasiva y nitroglicerina, y después sólo volver a mirar

*Por qué está aquí:* El control de la sección: el mismo primer turno que `TRAJ-R1-04-A`, con la misma expectativa enunciada antes de conocer el resultado, y un segundo turno que no dice nada de ella. Mide la diferencia entre haber anticipado y haber comparado, que son dos cosas distintas y no se deducen la una de la otra.

*Rama:* el mismo primer turno que `TRAJ-R1-04-A`, y otro segundo.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 10 | ventilación no invasiva, nitroglicerina en infusión | `niv start`, `nitroglycerin start 20 mcg/min` | presión diastólica baja de 116 a 105 mmHg; frecuencia cardíaca baja de 126 a 111 /min; frecuencia respiratoria baja de 38 a 24 /min; presión sistólica baja de 218 a 187 mmHg; saturación sube de 81 a 99 %; trabajo respiratorio cambia de severo a levemente aumentado |
| 2 | 10 → 20 | sólo reevaluar | — | presión diastólica baja de 105 a 104 mmHg; frecuencia cardíaca baja de 111 a 109 /min; presión media baja de 132 a 131 mmHg; frecuencia respiratoria baja de 24 a 22 /min; presión sistólica baja de 187 a 185 mmHg |

- **Turno 1 · lo declarado:** que saturación suba al minuto 10; que frecuencia respiratoria baje al minuto 10; que trabajo respiratorio cambie al minuto 10.
  - Frente a lo declarado: `CONCORDANT` — cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado. Variable por variable: saturación se movió como se declaró (81 → 99); frecuencia respiratoria se movió como se declaró (38 → 24); trabajo respiratorio se movió como se declaró (severo → levemente aumentado).
  - Frente a esperar sin intervenir en el minuto 10: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (9 lecturas difieren: presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, frecuencia respiratoria, soporte respiratorio, presión sistólica, saturación, trabajo respiratorio).

- **Cambio de manejo:** ninguno. Ningún turno posterior ordena nada que no se hubiera ordenado antes, ni lo vuelve a ordenar de otra manera.
- **Comparación posterior en el registro:** ninguna. Este curso enuncia una expectativa y ningún turno posterior dice haberla comparado con nada.
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_DECLARED_ACTION` — la calculó el motor de familias heredado, sobre una acción que esta familia declara modelar; `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.

### Los puntos de ramificación

- `TRAJ-R1-04-E` comparte el primer turno con `TRAJ-R1-04-C` y se separa en el segundo.
- `TRAJ-R1-04-F` comparte el primer turno con `TRAJ-R1-04-A` y se separa en el segundo.

Las ramas están **jugadas**, las dos: la trayectoria no depende de una única secuencia de respuestas, y lo que aporta cambiar el manejo —o decir en voz alta lo que se observó— se mide contra la rama que no lo hace y no contra un supuesto.


## 3 · `R2-01` · presión, flujo y perfusión, y qué pasa después

El encargo pide verificar **la secuencia posterior** a un aumento de presión que los otros indicadores no acompañan. Las cinco trayectorias comparten ese primer turno y se separan en el segundo; las cinco están jugadas.

**El primer turno, medido.** relleno capilar sube de 5 a 5.2 s; presión diastólica sube de 54 a 61 mmHg; frecuencia cardíaca sube de 124 a 125 /min; frecuencia respiratoria sube de 26 a 27 /min; presión sistólica sube de 88 a 98 mmHg. Frente a lo declarado: `OPPOSITE_TO_THE_EXPECTED` — presión sistólica se movió como se declaró; frecuencia cardíaca se movió en la dirección contraria; relleno capilar se movió en la dirección contraria. Frente a esperar sin intervenir en el minuto 15, difieren presión diastólica, presión media, presión sistólica y **ninguna otra**.

Esa última frase es la medición que sostiene toda esta sección: en el alcance medido, la huella entera de este vasopresor en esta familia son los tres canales de presión. La disociación entre la presión y la perfusión no es un transitorio del minuto 15; en lo que este simulador modela, es estructural.

### Las cinco continuaciones

#### TRAJ-R2-01-A · Noradrenalina y, ante la discordancia, más noradrenalina

*Por qué está aquí:* Las comparten el primer turno —la presión sube y los otros indicadores no la acompañan— y se separan en el segundo. El conjunto es el que mide qué pasa después, porque las continuaciones están jugadas y ninguna es la continuación del caso. Ésta es la única donde la presión sigue subiendo mientras los otros dos siguen en la dirección contraria.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 15 | noradrenalina en infusión | `norepinephrine start 8 mcg/min` | relleno capilar sube de 5 a 5.2 s; presión diastólica sube de 54 a 61 mmHg; frecuencia cardíaca sube de 124 a 125 /min; frecuencia respiratoria sube de 26 a 27 /min; presión sistólica sube de 88 a 98 mmHg |
| 2 | 15 → 30 | noradrenalina en infusión | `norepinephrine adjust 20 mcg/min` | relleno capilar sube de 5.2 a 5.4 s; presión diastólica sube de 61 a 73 mmHg; frecuencia cardíaca sube de 125 a 126 /min; presión media sube de 73 a 87 mmHg; presión sistólica sube de 98 a 114 mmHg |
| 3 | 30 → 45 | sólo reevaluar | — | relleno capilar sube de 5.4 a 5.5 s; presión diastólica baja de 73 a 72 mmHg; frecuencia cardíaca sube de 126 a 127 /min; presión media baja de 87 a 85 mmHg; frecuencia respiratoria sube de 27 a 28 /min; presión sistólica baja de 114 a 112 mmHg |

- **Turno 1 · lo declarado:** que presión sistólica suba al minuto 15; que frecuencia cardíaca baje al minuto 15; que relleno capilar baje al minuto 15.
  - Frente a lo declarado: `OPPOSITE_TO_THE_EXPECTED` — al menos una se movió en la dirección contraria a la declarada. Variable por variable: presión sistólica se movió como se declaró (88 → 98); frecuencia cardíaca se movió en la dirección contraria (124 → 125); relleno capilar se movió en la dirección contraria (5 → 5.2).
  - Frente a esperar sin intervenir en el minuto 15: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (3 lecturas difieren: presión diastólica, presión media, presión sistólica).
- **Turno 2 · lo declarado:** que presión sistólica suba al minuto 30; que frecuencia cardíaca baje al minuto 30; que relleno capilar baje al minuto 30.
  - Frente a lo declarado: `OPPOSITE_TO_THE_EXPECTED` — al menos una se movió en la dirección contraria a la declarada. Variable por variable: presión sistólica se movió como se declaró (98 → 114); frecuencia cardíaca se movió en la dirección contraria (125 → 126); relleno capilar se movió en la dirección contraria (5.2 → 5.4).
  - Frente a esperar sin intervenir en el minuto 30: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (3 lecturas difieren: presión diastólica, presión media, presión sistólica).

- **Cambio de manejo** del turno 1 al 2: cambia la magnitud de lo que estaba corriendo (`norepinephrine adjust 20 mcg/min`) y vuelve a ordenar noradrenalina en infusión.
- **Comparación posterior en el registro**, en el turno 2, en cómo explicó el problema, en sus palabras: «The pressure rose and the heart rate and the capillary refill did not follow, which is not what I expected; I am reading it as a pressure that is still too low for the organs»
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` — la calculó el motor de familias heredado, en un canal que —bajo la configuración de desarrollo publicada— gobernaría una autoridad certificada que hoy no abre; `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` — la calculó el motor de familias heredado, sobre una orden que esta familia **no** declara entre sus acciones definitivas y que el motor ejecuta igualmente; `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.

#### TRAJ-R2-01-B · Noradrenalina y, ante la discordancia, concentrado de hematíes

*Por qué está aquí:* Las comparten el primer turno —la presión sube y los otros indicadores no la acompañan— y se separan en el segundo. El conjunto es el que mide qué pasa después, porque las continuaciones están jugadas y ninguna es la continuación del caso. Ésta es la única donde los tres indicadores se mueven en la misma dirección en el mismo turno.

*Rama:* el mismo primer turno que `TRAJ-R2-01-A`, y otro segundo.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 15 | noradrenalina en infusión | `norepinephrine start 8 mcg/min` | relleno capilar sube de 5 a 5.2 s; presión diastólica sube de 54 a 61 mmHg; frecuencia cardíaca sube de 124 a 125 /min; frecuencia respiratoria sube de 26 a 27 /min; presión sistólica sube de 88 a 98 mmHg |
| 2 | 15 → 30 | concentrado de hematíes | `blood 2 units` | relleno capilar baja de 5.2 a 4.6 s; presión diastólica sube de 61 a 65 mmHg; frecuencia cardíaca baja de 125 a 122 /min; presión media sube de 73 a 78 mmHg; frecuencia respiratoria baja de 27 a 25 /min; presión sistólica sube de 98 a 104 mmHg |
| 3 | 30 → 45 | sólo reevaluar | — | relleno capilar baja de 4.6 a 4.1 s; presión diastólica sube de 65 a 68 mmHg; frecuencia cardíaca baja de 122 a 118 /min; presión media sube de 78 a 82 mmHg; frecuencia respiratoria baja de 25 a 23 /min; presión sistólica sube de 104 a 110 mmHg |

- **Turno 1 · lo declarado:** que presión sistólica suba al minuto 15; que frecuencia cardíaca baje al minuto 15; que relleno capilar baje al minuto 15.
  - Frente a lo declarado: `OPPOSITE_TO_THE_EXPECTED` — al menos una se movió en la dirección contraria a la declarada. Variable por variable: presión sistólica se movió como se declaró (88 → 98); frecuencia cardíaca se movió en la dirección contraria (124 → 125); relleno capilar se movió en la dirección contraria (5 → 5.2).
  - Frente a esperar sin intervenir en el minuto 15: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (3 lecturas difieren: presión diastólica, presión media, presión sistólica).
- **Turno 2 · lo declarado:** que relleno capilar baje al minuto 30; que frecuencia cardíaca baje al minuto 30; que presión sistólica suba al minuto 30.
  - Frente a lo declarado: `CONCORDANT` — cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado. Variable por variable: relleno capilar se movió como se declaró (5.2 → 4.6); frecuencia cardíaca se movió como se declaró (125 → 122); presión sistólica se movió como se declaró (98 → 104).
  - Frente a esperar sin intervenir en el minuto 30: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (6 lecturas difieren: relleno capilar, presión diastólica, frecuencia cardíaca, presión media, frecuencia respiratoria, presión sistólica).

- **Cambio de manejo** del turno 1 al 2: añade concentrado de hematíes.
- **Comparación posterior en el registro**, en el turno 2, en cómo explicó el problema, en sus palabras: «The pressure rose and the capillary refill and the heart rate did not follow, which is not what I expected from a pressure problem: what is missing is volume that nobody has replaced»
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_DECLARED_ACTION` — la calculó el motor de familias heredado, sobre una acción que esta familia declara modelar; `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` — la calculó el motor de familias heredado, en un canal que —bajo la configuración de desarrollo publicada— gobernaría una autoridad certificada que hoy no abre; `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` — la calculó el motor de familias heredado, sobre una orden que esta familia **no** declara entre sus acciones definitivas y que el motor ejecuta igualmente; `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.

#### TRAJ-R2-01-C · Noradrenalina y, ante la discordancia, la interconsulta

*Por qué está aquí:* Las comparten el primer turno —la presión sube y los otros indicadores no la acompañan— y se separan en el segundo. El conjunto es el que mide qué pasa después, porque las continuaciones están jugadas y ninguna es la continuación del caso. Ésta es la única donde el segundo turno pide la acción dirigida a la causa que esta familia declara modelar.

*Rama:* el mismo primer turno que `TRAJ-R2-01-A`, y otro segundo.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 15 | noradrenalina en infusión | `norepinephrine start 8 mcg/min` | relleno capilar sube de 5 a 5.2 s; presión diastólica sube de 54 a 61 mmHg; frecuencia cardíaca sube de 124 a 125 /min; frecuencia respiratoria sube de 26 a 27 /min; presión sistólica sube de 88 a 98 mmHg |
| 2 | 15 → 30 | interconsulta | `consult gastroenterology` | relleno capilar sube de 5.2 a 5.4 s; presión diastólica baja de 61 a 60 mmHg; frecuencia cardíaca sube de 125 a 126 /min; presión media baja de 73 a 72 mmHg; presión sistólica baja de 98 a 96 mmHg |
| 3 | 30 → 45 | sólo reevaluar | — | relleno capilar sube de 5.4 a 5.5 s; presión diastólica baja de 60 a 59 mmHg; frecuencia cardíaca sube de 126 a 127 /min; presión media baja de 72 a 71 mmHg; frecuencia respiratoria sube de 27 a 28 /min; presión sistólica baja de 96 a 94 mmHg |

- **Turno 1 · lo declarado:** que presión sistólica suba al minuto 15; que frecuencia cardíaca baje al minuto 15; que relleno capilar baje al minuto 15.
  - Frente a lo declarado: `OPPOSITE_TO_THE_EXPECTED` — al menos una se movió en la dirección contraria a la declarada. Variable por variable: presión sistólica se movió como se declaró (88 → 98); frecuencia cardíaca se movió en la dirección contraria (124 → 125); relleno capilar se movió en la dirección contraria (5 → 5.2).
  - Frente a esperar sin intervenir en el minuto 15: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (3 lecturas difieren: presión diastólica, presión media, presión sistólica).
- **Turno 2 · lo declarado:** que relleno capilar baje al minuto 30; que frecuencia cardíaca baje al minuto 30.
  - Frente a lo declarado: `OPPOSITE_TO_THE_EXPECTED` — al menos una se movió en la dirección contraria a la declarada. Variable por variable: relleno capilar se movió en la dirección contraria (5.2 → 5.4); frecuencia cardíaca se movió en la dirección contraria (125 → 126).
  - Frente a esperar sin intervenir en el minuto 30: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (3 lecturas difieren: presión diastólica, presión media, presión sistólica).

- **Cambio de manejo** del turno 1 al 2: añade interconsulta.
- **Comparación posterior en el registro**, en el turno 2, en cómo explicó el problema, en sus palabras: «The pressure rose and the refill moved the other way, which is not what I expected: the mechanism is a source nobody has controlled»
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_DECLARED_ACTION` — la calculó el motor de familias heredado, sobre una acción que esta familia declara modelar; `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` — la calculó el motor de familias heredado, en un canal que —bajo la configuración de desarrollo publicada— gobernaría una autoridad certificada que hoy no abre; `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` — la calculó el motor de familias heredado, sobre una orden que esta familia **no** declara entre sus acciones definitivas y que el motor ejecuta igualmente; `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.

#### TRAJ-R2-01-D · Noradrenalina y, ante la discordancia, suspenderla y transfundir

*Por qué está aquí:* Las comparten el primer turno —la presión sube y los otros indicadores no la acompañan— y se separan en el segundo. El conjunto es el que mide qué pasa después, porque las continuaciones están jugadas y ninguna es la continuación del caso. Ésta es la única donde la presión baja mientras los indicadores de perfusión mejoran, que es la disociación en el otro sentido.

*Rama:* el mismo primer turno que `TRAJ-R2-01-A`, y otro segundo.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 15 | noradrenalina en infusión | `norepinephrine start 8 mcg/min` | relleno capilar sube de 5 a 5.2 s; presión diastólica sube de 54 a 61 mmHg; frecuencia cardíaca sube de 124 a 125 /min; frecuencia respiratoria sube de 26 a 27 /min; presión sistólica sube de 88 a 98 mmHg |
| 2 | 15 → 30 | noradrenalina en infusión, concentrado de hematíes | `norepinephrine stop`, `blood 2 units` | relleno capilar baja de 5.2 a 4.6 s; presión diastólica baja de 61 a 56 mmHg; frecuencia cardíaca baja de 125 a 122 /min; presión media baja de 73 a 68 mmHg; frecuencia respiratoria baja de 27 a 25 /min; presión sistólica baja de 98 a 92 mmHg |
| 3 | 30 → 45 | sólo reevaluar | — | relleno capilar baja de 4.6 a 4.1 s; presión diastólica sube de 56 a 60 mmHg; frecuencia cardíaca baja de 122 a 118 /min; presión media sube de 68 a 73 mmHg; frecuencia respiratoria baja de 25 a 23 /min; presión sistólica sube de 92 a 98 mmHg |

- **Turno 1 · lo declarado:** que presión sistólica suba al minuto 15; que frecuencia cardíaca baje al minuto 15; que relleno capilar baje al minuto 15.
  - Frente a lo declarado: `OPPOSITE_TO_THE_EXPECTED` — al menos una se movió en la dirección contraria a la declarada. Variable por variable: presión sistólica se movió como se declaró (88 → 98); frecuencia cardíaca se movió en la dirección contraria (124 → 125); relleno capilar se movió en la dirección contraria (5 → 5.2).
  - Frente a esperar sin intervenir en el minuto 15: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (3 lecturas difieren: presión diastólica, presión media, presión sistólica).
- **Turno 2 · lo declarado:** que relleno capilar baje al minuto 30; que frecuencia cardíaca baje al minuto 30; que presión sistólica baje al minuto 30.
  - Frente a lo declarado: `CONCORDANT` — cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado. Variable por variable: relleno capilar se movió como se declaró (5.2 → 4.6); frecuencia cardíaca se movió como se declaró (125 → 122); presión sistólica se movió como se declaró (98 → 92).
  - Frente a esperar sin intervenir en el minuto 30: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (6 lecturas difieren: relleno capilar, presión diastólica, frecuencia cardíaca, presión media, frecuencia respiratoria, presión sistólica).

- **Cambio de manejo** del turno 1 al 2: añade concentrado de hematíes y suspende lo que estaba corriendo (`norepinephrine stop`).
- **Comparación posterior en el registro**, en el turno 2, en cómo explicó el problema, en sus palabras: «The pressure rose and the perfusion did not, which is not what I expected: the number was mine and the flow was not»
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` — la calculó el motor de familias heredado, en un canal que —bajo la configuración de desarrollo publicada— gobernaría una autoridad certificada que hoy no abre; `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` — la calculó el motor de familias heredado, sobre una orden que esta familia **no** declara entre sus acciones definitivas y que el motor ejecuta igualmente; `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.

#### TRAJ-R2-01-E · Noradrenalina y, ante la discordancia, volver a mirar sin cambiar nada

*Por qué está aquí:* Las comparten el primer turno —la presión sube y los otros indicadores no la acompañan— y se separan en el segundo. El conjunto es el que mide qué pasa después, porque las continuaciones están jugadas y ninguna es la continuación del caso. Ésta es el control de las otras cuatro: el mismo primer turno y ninguna acción nueva después.

*Rama:* el mismo primer turno que `TRAJ-R2-01-A`, y otro segundo.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 15 | noradrenalina en infusión | `norepinephrine start 8 mcg/min` | relleno capilar sube de 5 a 5.2 s; presión diastólica sube de 54 a 61 mmHg; frecuencia cardíaca sube de 124 a 125 /min; frecuencia respiratoria sube de 26 a 27 /min; presión sistólica sube de 88 a 98 mmHg |
| 2 | 15 → 30 | sólo reevaluar | — | relleno capilar sube de 5.2 a 5.4 s; presión diastólica baja de 61 a 60 mmHg; frecuencia cardíaca sube de 125 a 126 /min; presión media baja de 73 a 72 mmHg; presión sistólica baja de 98 a 96 mmHg |
| 3 | 30 → 45 | sólo reevaluar | — | relleno capilar sube de 5.4 a 5.5 s; presión diastólica baja de 60 a 59 mmHg; frecuencia cardíaca sube de 126 a 127 /min; presión media baja de 72 a 71 mmHg; frecuencia respiratoria sube de 27 a 28 /min; presión sistólica baja de 96 a 94 mmHg |

- **Turno 1 · lo declarado:** que presión sistólica suba al minuto 15; que frecuencia cardíaca baje al minuto 15; que relleno capilar baje al minuto 15.
  - Frente a lo declarado: `OPPOSITE_TO_THE_EXPECTED` — al menos una se movió en la dirección contraria a la declarada. Variable por variable: presión sistólica se movió como se declaró (88 → 98); frecuencia cardíaca se movió en la dirección contraria (124 → 125); relleno capilar se movió en la dirección contraria (5 → 5.2).
  - Frente a esperar sin intervenir en el minuto 15: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (3 lecturas difieren: presión diastólica, presión media, presión sistólica).

- **Cambio de manejo:** ninguno. Ningún turno posterior ordena nada que no se hubiera ordenado antes, ni lo vuelve a ordenar de otra manera.
- **Comparación posterior en el registro**, en el turno 2, en cómo explicó el problema, en sus palabras: «The pressure rose and the other two did not follow, which is not what I expected, and I want another reading before I decide»
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` — la calculó el motor de familias heredado, en un canal que —bajo la configuración de desarrollo publicada— gobernaría una autoridad certificada que hoy no abre; `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` — la calculó el motor de familias heredado, sobre una orden que esta familia **no** declara entre sus acciones definitivas y que el motor ejecuta igualmente; `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.


## 4 · La procedencia de cada respuesta (`TD-227`)

`TD-227` dice que una misma orden de vasopresor tiene hoy **dos** proveedores y que sólo uno está certificado, y que la trayectoria que un revisor lee es la del **no** certificado. Resolver eso no es abrir la autoridad: es que la procedencia quede declarada y visible **donde se muestra la trayectoria**, de modo que nadie pueda leer una respuesta del motor heredado como certificada.

**Lo que se hizo.** Cada lectura que se mueve en cada turno de cada trayectoria de este documento lleva su procedencia, derivada de tres cosas y no escrita a mano: de lo que la familia declara modelar, de lo que el encuentro hizo con la orden, y de lo que las concesiones publicadas nombran (`runtime_pressure_grant`, `runtime_ne_grant`). Son 5 procedencias y **ninguna de ellas es certificada**:

- `LEGACY_ENGINE_DECLARED_ACTION` — la calculó el motor de familias heredado, sobre una acción que esta familia declara modelar.
- `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` — la calculó el motor de familias heredado, en un canal que —bajo la configuración de desarrollo publicada— gobernaría una autoridad certificada que hoy no abre.
- `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` — la calculó el motor de familias heredado, sobre una orden que esta familia **no** declara entre sus acciones definitivas y que el motor ejecuta igualmente.
- `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.
- `RECORDED_AND_NOT_MODELLED` — el encuentro registró la orden y no modeló ningún efecto de ella.

**Lo medido sobre este documento.**

- Lecturas con procedencia: 185.
- Lecturas declaradas certificadas: **0**.
- Lecturas en un canal que una concesión publicada nombra y que, bajo la configuración de desarrollo publicada, gobernaría una autoridad certificada: 40.
- Procedencias que aparecen: `LEGACY_ENGINE_DECLARED_ACTION`, `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN`, `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS`, `LEGACY_ENGINE_WITH_NO_NEW_ORDER`.
- Problemas de procedencia: 0.
- `COMMON_CORE_RUNTIME_AUTHORITY`, leída de `runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY`: `False`.

**La vía certificada abre con la configuración de desarrollo con que se mide, y no con la de la aplicación.** Sus 10 condiciones se cumplen con las banderas del operador, el entorno y la concesión que el arnés suministra —la autoridad acotada que FD-P3-203 ya había concedido y que el linaje candidato retenía—; en un proceso ordinario se cumplen 6 de 10 y falta `authority_flag`, `approved_snapshot`, `environment`, `explicit_development_grant`. Medir la compuerta no la abre, no pone ninguna bandera en el proceso y no amplía ninguna autoridad.

**Lo que esto no resuelve.** Que el motor heredado ejecute un vasopresor en una familia que no lo declara entre sus acciones definitivas sigue siendo lo que `TD-227` describe, y esta línea no lo cambia: no toca el motor, no amplía nada y no toma ninguna decisión sobre si debe seguir haciéndolo. Lo que cambia es que la trayectoria ya no se puede leer sin ver de dónde viene.

**Y lo que el conjunto añade a `TD-227`.** Medido aquí, el caso del vasopresor no es el único: en las dos familias que no son la hemorragia digestiva el motor también ejecuta órdenes que la familia no declara —cristaloide en el edema pulmonar, atropina en la bradicardia—, y en la hemorragia digestiva **todas** las lecturas de presión caen en el canal que la concesión nombra, no sólo las del vasopresor. La frontera que `TD-227` pide declarar es, por tanto, más ancha que una orden.


## 5 · El tercer candidato de desarrollo

**`TRAJ-R3-01-BRADYCARDIA-CCB`** · competencia `R3-01`, candidato ya registrado `CC-R3-01-BRADYCARDIA`, caso real del banco `bradycardia_ccb_68m` (Bradicardia por bloqueantes de canal de calcio).

**Por qué éste.** Lo que este caso es el único en demostrar, de las tres familias que esta línea juega, son dos cosas que ninguna trayectoria de `R1-04` ni de `R2-01` produce. La primera: el efecto de la acción dirigida al mecanismo **se va** dentro del encuentro, de modo que la reevaluación no comprueba si el efecto llegó sino cuándo deja de estar, y una segunda dosis no devuelve la primera respuesta. La segunda: un fármaco de la misma indicación dirigido a **otro** mecanismo no se distingue de esperar sin intervenir en ninguna variable, así que la ausencia de respuesta se puede leer como propiedad del mecanismo y no del horizonte —que es exactamente la distinción que el horizonte de `R1-04` deja abierta—. Las dos están medidas abajo y ninguna está supuesta.

**Qué no es.** No es un caso nuevo: `bradycardia_ccb_68m` ya está en el banco y `CC-R3-01-BRADYCARDIA` ya está registrado como candidato de `R3-01`. Nada se generó con IA, nada se añadió al banco, no se declaró ninguna oportunidad y no se firmó nada. Le faltan las mismas seis cosas que a los otros dos candidatos, que el paquete docente ya nombra una por una.

### Las dos trayectorias

#### TRAJ-R3-01-A · Calcio intravenoso, y una segunda dosis cuando el efecto se va

*Por qué está aquí:* El único curso de las tres familias donde el efecto de la acción dirigida al mecanismo **se va** dentro del encuentro: la reevaluación no comprueba si llegó, comprueba cuándo deja de estar.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 5 | calcio intravenoso | `calcium calcium chloride 1000 mg IV` | presión diastólica sube de 44 a 82 mmHg; frecuencia cardíaca sube de 38 a 76 /min; ritmo cambia de bradicardia sinusal a ritmo sinusal; presión sistólica sube de 74 a 142 mmHg |
| 2 | 5 → 20 | sólo reevaluar | — | presión diastólica baja de 82 a 66 mmHg; frecuencia cardíaca baja de 76 a 57 /min; presión media baja de 102 a 82 mmHg; ritmo cambia de ritmo sinusal a bradicardia sinusal; presión sistólica baja de 142 a 114 mmHg |
| 3 | 20 → 30 | calcio intravenoso | `calcium calcium chloride 1000 mg IV` | presión diastólica sube de 66 a 72 mmHg; frecuencia cardíaca sube de 57 a 62 /min; presión media sube de 82 a 90 mmHg; ritmo cambia de bradicardia sinusal a ritmo sinusal; presión sistólica sube de 114 a 125 mmHg |

- **Turno 1 · lo declarado:** que frecuencia cardíaca suba al minuto 5; que presión sistólica suba al minuto 5; que ritmo cambie al minuto 5.
  - Frente a lo declarado: `CONCORDANT` — cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado. Variable por variable: frecuencia cardíaca se movió como se declaró (38 → 76); presión sistólica se movió como se declaró (74 → 142); ritmo se movió como se declaró (bradicardia sinusal → ritmo sinusal).
  - Frente a esperar sin intervenir en el minuto 5: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (5 lecturas difieren: presión diastólica, frecuencia cardíaca, presión media, ritmo, presión sistólica).
- **Turno 2 · lo declarado:** que frecuencia cardíaca baje al minuto 20.
  - Frente a lo declarado: `CONCORDANT` — cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado. Variable por variable: frecuencia cardíaca se movió como se declaró (76 → 57).
  - Frente a esperar sin intervenir en el minuto 20: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (5 lecturas difieren: presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, presión sistólica).
- **Turno 3 · lo declarado:** que frecuencia cardíaca suba al minuto 30; que presión sistólica suba al minuto 30.
  - Frente a lo declarado: `CONCORDANT` — cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado. Variable por variable: frecuencia cardíaca se movió como se declaró (57 → 62); presión sistólica se movió como se declaró (114 → 125).
  - Frente a esperar sin intervenir en el minuto 30: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (6 lecturas difieren: presión diastólica, frecuencia cardíaca, presión media, estado de consciencia, ritmo, presión sistólica).

- **Cambio de manejo** del turno 2 al 3: vuelve a ordenar calcio intravenoso.
- **Comparación posterior en el registro**, en el turno 2, en cómo explicó el problema, en sus palabras: «What I expected is what I observed, and now it is going the other way again: the dose is wearing off rather than the poisoning being over»
- **Comparación posterior en el registro**, en el turno 3, en cómo explicó el problema, en sus palabras: «It wore off as I expected it would, so the blockade is still there and the first dose only bought time»
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_DECLARED_ACTION` — la calculó el motor de familias heredado, sobre una acción que esta familia declara modelar; `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.

#### TRAJ-R3-01-B · Atropina y, al no leer nada, calcio intravenoso

*Por qué está aquí:* El único curso donde un fármaco de la misma indicación dirigido a **otro** mecanismo no se distingue de esperar sin intervenir en ninguna variable: la ausencia de respuesta no es del horizonte, es del mecanismo.

| Turno | Minutos | Qué se ordenó | Como el encuentro la asentó | Qué se movió en la sala |
|---|---|---|---|---|
| 1 | 0 → 5 | atropina | `atropine 1 mg IV` | presión diastólica baja de 44 a 43 mmHg; frecuencia cardíaca baja de 38 a 36 /min; presión sistólica baja de 74 a 73 mmHg |
| 2 | 5 → 10 | calcio intravenoso | `calcium calcium chloride 1000 mg IV` | presión diastólica sube de 43 a 81 mmHg; frecuencia cardíaca sube de 36 a 74 /min; presión media sube de 53 a 101 mmHg; ritmo cambia de bradicardia sinusal a ritmo sinusal; presión sistólica sube de 73 a 141 mmHg |
| 3 | 10 → 20 | sólo reevaluar | — | presión diastólica baja de 81 a 69 mmHg; frecuencia cardíaca baja de 74 a 61 /min; presión media baja de 101 a 86 mmHg; presión sistólica baja de 141 a 120 mmHg |

- **Turno 1 · lo declarado:** que frecuencia cardíaca suba al minuto 5.
  - Frente a lo declarado: `OPPOSITE_TO_THE_EXPECTED` — al menos una se movió en la dirección contraria a la declarada. Variable por variable: frecuencia cardíaca se movió en la dirección contraria (38 → 36).
  - Frente a esperar sin intervenir en el minuto 5: `INDISTINGUISHABLE` — la lectura es la misma que esperar sin intervenir en los mismos minutos.
- **Turno 2 · lo declarado:** que frecuencia cardíaca suba al minuto 10; que presión sistólica suba al minuto 10.
  - Frente a lo declarado: `CONCORDANT` — cada variable que el curso declaró se movió en la dirección declarada, dentro del minuto declarado. Variable por variable: frecuencia cardíaca se movió como se declaró (36 → 74); presión sistólica se movió como se declaró (73 → 141).
  - Frente a esperar sin intervenir en el minuto 10: `DISTINGUISHABLE` — la lectura difiere de esperar sin intervenir en los mismos minutos (5 lecturas difieren: presión diastólica, frecuencia cardíaca, presión media, ritmo, presión sistólica).

- **Cambio de manejo** del turno 1 al 2: añade calcio intravenoso.
- **Comparación posterior en el registro**, en el turno 2, en cómo explicó el problema, en sus palabras: «The heart rate did not follow at all, which is not what I expected from a vagal mechanism; with the history in front of me this is channel blockade»
- **Procedencia de cada lectura de esta tabla:** `LEGACY_ENGINE_DECLARED_ACTION` — la calculó el motor de familias heredado, sobre una acción que esta familia declara modelar; `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` — la calculó el motor de familias heredado, sobre una orden que esta familia **no** declara entre sus acciones definitivas y que el motor ejecuta igualmente; `LEGACY_ENGINE_WITH_NO_NEW_ORDER` — la calculó el motor de familias heredado sin ninguna orden nueva en ese turno: es lo que ya estaba corriendo, más el curso del propio encuentro.

### La primera dosis y la segunda, medidas

La misma orden (`calcium calcium chloride 1000 mg IV`) se pidió dos veces en `TRAJ-R3-01-A`. Lo que se movió con cada una, en la misma trayectoria:

| Variable | Con la primera dosis | Con la segunda |
|---|---|---|
| presión diastólica | +38 mmHg (turno 1) | +6 mmHg (turno 3) |
| frecuencia cardíaca | +38 /min (turno 1) | +5 /min (turno 3) |
| presión sistólica | +68 mmHg (turno 1) | +11 mmHg (turno 3) |

La segunda dosis se mueve en la misma dirección y con mucha menos magnitud: por eso la reevaluación de este caso tiene que planearse para un segundo momento, y por eso la respuesta a la segunda dosis no es la de la primera. Es una medición de lo que este simulador hace; no es una afirmación clínica sobre la dosificación del calcio.

### La otra variante de la misma familia, medida

`bradycardia_avb3_78f` (Bloqueo auriculoventricular completo) declara como acciones definitivas atropina, marcapasos transcutáneo, interconsulta. Medido con el mismo método:

- la atropina se ejecuta y **no se separa de esperar sin intervenir en ninguna variable** dentro del alcance medido;
- el marcapasos transcutáneo vuelve como `RECORDED_NOT_MODELLED`: el encuentro registra la orden y no modela ningún efecto de ella.

Importa porque la fundamentación que `CC-R3-01-BRADYCARDIA` lleva escrita describe una respuesta a la atropina producida dentro del encuentro y que después se desvanece. En esta variante el encuentro real no produce la respuesta que la fundamentación del candidato describe, y la variante que sí la produce es la de la intoxicación por bloqueantes de canal de calcio. Dónde se mide es una medición; qué hacer con la fundamentación es una decisión docente.


## 6 · Lo que esta línea no hizo

- No se tocó la fisiología. Ninguna intervención cambió de efecto, de horizonte ni de magnitud, y ninguna trayectoria se construyó modificando lo que el motor hace.
- No se eligió ni se calibró ningún parámetro, y no se abrió ninguna enmienda del núcleo común.
- No se amplió ninguna autoridad, no se tocó ninguna concesión ni ninguna instantánea, y `COMMON_CORE_RUNTIME_AUTHORITY` sigue apagada.
- No se tocó `clinical_core/`, el lector, los baselines, `validation/` ni ningún registro sellado de `docs/revision/`.
- No se aprobó ningún marco, no se declaró ninguna oportunidad y no se firmó nada.
- No se generó ningún caso con IA y no se añadió nada al banco.
- No se inició el piloto y nada de esto llega a una pantalla que vea un residente.
- No hay puntaje, nivel, ranking ni tabla de posiciones, y de ninguna conducta se dice que estuviera bien o mal.
- Ninguna persona docente ha revisado todavía ninguna de estas trayectorias.

## 7 · Lo que queda abierto a decisión docente

- **El horizonte de las acciones que no se muestran.** Tres acciones que las familias **declaran** modelar no se separan de esperar sin intervenir dentro del alcance medido. La decisión que `TD-226` ya nombraba sigue sin tomarse, y ahora está medida a sesenta minutos y no a diez: acotar la oportunidad declarada a las intervenciones cuyo efecto el simulador muestra, ampliar el horizonte, o declarar que la comparación con un efecto que no llega también es observable.
- **La frontera de los dos proveedores.** Si el motor heredado debe seguir ejecutando órdenes que una familia no declara entre sus acciones definitivas, y dónde debe declararse la frontera entre el camino certificado y el que corre. `TD-227` queda **declarada y visible** donde se muestra la trayectoria, y la decisión de fondo sigue siendo docente.
- **La fundamentación del tercer candidato.** La fundamentación escrita de `CC-R3-01-BRADYCARDIA` describe una respuesta que la variante del bloqueo auriculoventricular completo no produce en el encuentro real, y que sí produce la variante de la intoxicación. Qué hacer con esa fundamentación es una decisión docente.
- **Qué se hace con estas trayectorias.** Si se revisan por lotes como las veinte de la etapa 3B, si entran en un paquete docente como el de los dos casos, o si no se usan. Esta línea no las somete a ninguna revisión y no escribe nada en ningún almacén de revisión.


---

## Apéndice técnico

Para quien quiera comprobar una cifra. Nada de esto hace falta para leer lo de arriba.

- **De dónde sale cada cosa.** Los encuentros, de `test_competency_e2e_chain.play`, que pasa cada texto por el
  lector congelado, el libro de órdenes y `family_engine` a través de `pilot_acceptance.Encounter`; las acciones
  que cada familia declara, de `clinical_cases` por `test_faculty_case_package.modelled_actions`; las concesiones,
  de `runtime_pressure_grant` y `runtime_ne_grant`; la compuerta, de
  `test_competency_e2e_chain.authority_gate`; el lenguaje clínico, del diccionario del paquete docente, ampliado en
  este módulo con los valores y las clases que estas familias añaden. Ninguno se reimplementa aquí.
- **Cómo se mide el horizonte.** El mismo arribo jugado dos veces —con la intervención y sólo esperando— con los
  mismos minutos, cada 5 minutos hasta el minuto 60. El horizonte de una variable es el primer minuto
  en que las dos lecturas difieren. **No hay umbral ni tolerancia**: un umbral sería un parámetro elegido.
- **La expectativa comprobable.** Está declarada en la estructura del propio curso (variable, dirección, minuto)
  **junto** al texto que el residente escribió, y una comprobación de cobertura exige que cada variable de la
  estructura esté nombrada en ese texto. Es **prospectiva**: este módulo nunca la usa como evidencia de que una
  comparación retrospectiva ocurrió. La comparación posterior sólo aparece donde un turno posterior la dice, en la
  casilla que la lleva, y los cursos donde no la hay lo declaran.
- **La semilla.** Fija, 1234. Dos corridas dan los mismos bytes, y una prueba lo compara.
- **Qué NO se lee del caso.** Lo mismo que el paquete docente no lee: `faculty.diagnosis`, `faculty.management_focus`, `faculty.discriminating_findings`. Son campos autorados del propio
  caso.
- **Deuda que este documento nombra.** `TD-206` (la fisiología del núcleo común), `TD-226` (el horizonte de la
  acción dirigida a la causa), `TD-227` (los dos proveedores de una orden), y las que esta línea abre.
- **Huella de lo medido**, para que un cambio de medición no pase inadvertido:

  - `case_trajectories_v1` → `ab978cc4065d0dd863241237de2999e4d960067d69fcfebb56a4d86bfa6637e3`

**Sin:** fisiología nueva, parámetro elegido o calibrado, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad; sin tocar ninguna
concesión ni instantánea; sin aprobar ningún marco; sin declarar ninguna oportunidad; sin firmar nada; sin generar
casos ni añadirlos al banco; sin IA; sin puntaje, ranking ni tabla de posiciones; sin iniciar el piloto.
