# Fase 17 · La llegada, el balance intravascular y la hemoglobina de la hemorragia digestiva, sobre **una sola base**

**Alcance.** Los apartados 9, 10 y 11 del mandato de continuidad nocturna del 2027-01-01: el estado de llegada y la
severidad (`C-D0`, `C-D1`, `C-D22`, `C-D24`), la hemorragia y el balance intravascular (`C-D7`, `C-D12` a `C-D18`) y
la hemoglobina (`GI-D1`, `GI-D2`). Son tres mitades de una misma cuenta, y el apartado 11 da la regla que las une:
**conservación de masa, volumen y concentración**.

**El resultado en una frase.** La hemorragia digestiva no tiene dos cuentas de volumen: tiene **tres**, y las tres
corren a la vez sobre los **mismos dos pacientes**. La que gobierna lo que el residente lee retiene el **39,34 %** de
cada litro de cristaloide **para siempre**; el estudio en sombra de la sangre retiene el 5,00 % asintótico; y la
autoridad viva de desarrollo, que ya ejecuta estos dos casos desde el 2026-11-16, retiene el 3,52 %. Resolver «las
dos» y dejar la tercera gobernando la pantalla no sería integración efectiva.

**Lo que este ciclo NO hace.** No toca `clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`,
`validation/`, los baselines, las concesiones, las instantáneas ni ningún registro sellado. No abre ni promueve
ninguna enmienda y no re-liga ninguna concesión. No amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue
en `False`), no cambia lo que ve ningún residente, no registra ningún adaptador, no enciende ninguna bandera, no
persiste nada y **no es una revisión docente: nadie ha revisado nada de esto**. Ni un `skip`, ni un `xfail`, ni una
deselección, ni una tolerancia nueva.

**Dónde está la medición.** `test_gi_arrival_balance_analysis.py` (capa de **sólo lectura**, con prefijo `test_` a
propósito para quedar fuera del censo de módulos de la raíz, que sigue en **370**) y su arnés
`test_gi_arrival_balance.py`, **45 pruebas**, verdes con la vista previa de certificación y sin ella, sin ningún
`SALTADO`. Huella de la medición:
`3bd103f42ebcc14319d16f6114d4d7a7e317c7a7cc71ffe70f1f2e3b6c6711c8`.

---

## 1 · Las cuatro premisas con las que esta línea abrió, medidas una a una

El mandato lo pide expresamente. **Tres de las cuatro resultaron falsas.**

| premisa, tal como llegó escrita | veredicto | qué dice la medición |
|---|---|---|
| «tu tramo `(3050, 3099)` ya está reservado; no lo reclames otra vez» | **FALSA tal como se recibió** | el commit que lo reclamó dejó una **segunda entrada de la misma clave** treinta líneas más abajo, `(3050, 3099): None`, y en un diccionario la segunda gana en silencio: el tramo leía `None` con el nombre escrito arriba, y `siguiente_tramo_libre()` lo **ofrecía como tramo libre a la línea siguiente**. `TD-3050` |
| «de 42 combinaciones admisibles **1** cumple la regla de ±5 /min y **ninguna** reproduce los 124» | **VERDADERA** | se volvió a correr la encuesta entera: 42 filas, 1 dentro de la regla, 0 que reproduzcan la frecuencia escrita, y la más alta alcanzable del varón se queda en **112,39** contra los 124 |
| «resuelve **las dos** formulaciones de retención del cristaloide» | **FALSA** | son **tres** (§2), y la tercera es la que hoy gobierna la pantalla |
| «el núcleo sube ≈0,94 g/dL por unidad y el heredado ≈0,05» | **FALSA** | el heredado **declara 0,85** g/dL por unidad; el 0,05 era una transfusión a medio entregar leída de un canal redondeado a un decimal. `TD-3052` |

Y una quinta, que esta línea se puso a sí misma y también resultó falsa: que adoptar la tasa del punto ratificado
bastaba para adoptar su base. **No basta**: la tasa es `c × escala` y la escala es otra (§3.2.1). La medición
incorrecta se conserva como control negativo en vez de borrarse.

### 1.1 · Por qué la cuarta importa más de lo que parece

La fila `GI-D2` del registro único descansa sobre «los dos no pueden ser correctos», y de ahí sale su requisito: «un
ancla clínica, que fija las dos». Medido, los dos **constantes declaradas** son 0,85 (heredado) y 0,93–1,05 (núcleo):
un **20 %**, no un orden de magnitud. Y por conservación de masa cada una implica una unidad de concentrado
perfectamente posible —18,88 g/dL la del heredado, 18,34 a 23,07 g/dL la del núcleo, contra los 20,0 que el
repositorio declara—. La diferencia real entre los dos motores **no es la magnitud**: es que la del heredado es un
paso fijo y la del núcleo emerge del contenido y del volumen. Y eso sí es decidible sin ancla clínica, porque el
apartado 11 lo pide como **forma**, no como cifra.

## 2 · Apartado 10 · Las formulaciones de retención: son tres, y la cantidad y la evolución son dos preguntas

| formulación | dónde vive | retenido **inicial** de 1 L | retenido **asintótico** | τ | semivida |
|---|---|---|---|---|---|
| `LEGACY` | `family_engine.GI_BLEED["hemodilution_g_dl_per_ml"]` | **39,3443 %** | **39,3443 %** | — | — |
| `REFERENCE` | `clinical_core.blood_anchors.REFERENCE` (PROVISIONAL) | 12,5000 % | 5,0000 % | 30,0 min | 20,79 min |
| `SNAPSHOT` | `runtime_authority.JOINT_PRESSURE_SNAPSHOT` (autoridad viva) | 21,3116 % | 3,5164 % | 60,624 min | 42,02 min |

La primera **no es un núcleo de volumen**: el motor heredado escribe un decremento directo de concentración
(`f["hemoglobin"] -= fluid * .0006`), sin mililitro, sin fuga y sin nada que conservar. Su retención no se declara:
se **deriva** de la dilución que produce, con el propio probador de conservación del núcleo
(`haemorrhage_probes.implied_retained`) sobre la mezcla de llegada de estos casos (4000 mL). Retiene **7,87 veces**
lo que el estudio en sombra y **11,19 veces** lo que el punto ratificado, y lo retiene para siempre.

### 2.1 · La identificación independiente que el mandato pide, hecha de verdad

> «Identifica de forma independiente la cantidad retenida y su evolución temporal.»

Con el núcleo `e / s / τ` las dos son cantidades distintas y separables: la **cantidad** es `e` (el efecto inicial) y
`e(1−s)` (lo que queda), y la **evolución** es `τ`, que no entra en ninguna de las dos. Separadas así, las dos
formulaciones del núcleo **se mueven en direcciones opuestas**:

* la cantidad inicial del `SNAPSHOT` es **1,705 veces** la de `REFERENCE`;
* su cantidad asintótica es **0,703 veces** la de `REFERENCE`, es decir **menor**;
* y su evolución es **2,021 veces** más lenta.

Retiene más al principio, menos al final, y tarda el doble en soltarlo. No son dos posiciones de un mismo eje.

### 2.2 · Por qué promediarlas no es una pereza, sino un error medido

> «No promedies las formulaciones por conveniencia.»

Promediar los tres números da `e` 0,169058 · `s` 0,7175 · `τ` 45,312, y con ellos la retención asintótica vale
**4,7759 %**. El punto medio de las dos cantidades es **4,2582 %**. El promedio del **triple** no es el promedio de la
**cantidad** —se separa 0,518 puntos porcentuales— y queda **más cerca de `REFERENCE`** aunque el parámetro se movió
a mitad de camino, porque `e(1−s)` no es lineal en `(e, s)`. Promediar no produce un punto intermedio: produce una
**cuarta formulación sin fundamento**. Y la tercera, la del heredado, no está ni cerca de ninguna.

## 3 · Apartado 3 · La selección, criterio por criterio y en su orden

| # | criterio | ¿decide? | qué dice la medición |
|---|---|---|---|
| 1 | coherencia fisiológica y dimensional | no, pero **elimina** | `LEGACY` no es una cuenta de volumen: no hay mililitro que conservar. Las dos del núcleo empatan |
| 2 | conservación de cantidades fundamentales | no | las dos del núcleo pasan la identidad del propio núcleo y su guarda `crystalloid_out_ml ≤ crystalloid_in_ml`. Empate |
| 3 | **evidencia clínica y bibliográfica verificable** | **sí** | es el único criterio que las separa, y las separa por completo (§3.1) |
| 4 | características individuales del paciente | no | **ninguna de las tres es por paciente**. Empate, y es un límite (§3.3) |
| 5 | comportamiento tratado **y no tratado** | no, pero **confirma** | §4 |
| 6 | robustez ante variaciones razonables | no | las dos conservan el orden de sus tres variaciones ±25 % y las dos se quedan por debajo de la retención del heredado |
| 7 | invariancia de mecanismos no afectados | no | cambiar de base mueve `V`, `hb` y `D` y deja **idénticos** los otros nueve campos, en los dos pacientes |
| 8 | simplicidad | no | misma forma, mismo número de parámetros. Empate |

**Seleccionada: `SNAPSHOT`**, estado `PROVISIONAL_DEVELOPMENT_CONFIGURATION_NOT_CLINICALLY_VALIDATED`.
`REFERENCE` y `LEGACY` quedan **conservadas** para análisis de sensibilidad.

### 3.1 · El criterio que decide, y por qué no es «reproduce al heredado»

Los tres valores del `SNAPSHOT` llevan `EVIDENCE_GI_IDENTIFIABLE` con su identificación publicada **dentro de la
región cerrada del cristaloide**, junto con la escala y la tasa, contra las **dos anclas docentes** que el
repositorio publica (una unidad ≈ +8 a +18 mmHg; cristaloide lento ≈ 15–35 % evitado), y pasaron la **re-revisión
humana ciega** del 2026-11-16. Los tres de `REFERENCE` son, con las palabras de la propia fila `C-D15`, «decisiones
de modelado heredadas, ninguna con fundamento publicado».

La prohibición del mandato anterior —«no elijas un parámetro exclusivamente porque reproduce al heredado»— se cumple
en la dirección **contraria**: la evidencia que decide es humana y publicada, y el motor heredado queda **eliminado
en el criterio 1**, antes de que la evidencia llegue a mirarse.

### 3.2 · Ninguna magnitud fue elegida, y eso es comprobable

Los tres valores seleccionados **ya estaban pinchados**, y la autoridad viva de desarrollo de presión de GI ya los
ejecuta sobre estos dos mismos casos desde el 2026-11-16 (`runtime_pressure_snapshot.apply_interventions`). Lo que la
selección hace es **quitar una incoherencia**: hoy los mismos dos pacientes tienen dos retenciones de cristaloide a
la vez, según qué capa los mire, que difieren 1,705 veces en la cantidad inicial y 2,021 veces en la evolución.

**La tasa viaja con el núcleo y no es elegible por separado.** `FD-RATE-17` la fija como `c × escala` del punto
ratificado, identificada **junto** con la escala y el núcleo del cristaloide. Adoptar la base adopta la tasa
(8,970853509 mL-eq/min en vez de 2,5) **y su escala de precarga** (2697,136369656 mL-eq en vez de 833,333).
**No se ajustó ninguna tasa para obtener ninguna respuesta a la transfusión**, que es lo que el apartado 10 prohíbe;
lo que se hizo fue dejar de tener dos.

### 3.2.1 · Un error de esta línea, medido y publicado: la tasa cruda no es comparable entre bases

La primera medición de esta línea aplicó la tasa del punto ratificado **sobre la escala de precarga del punto
comprometido**, y con eso concluyó que el paciente no tratado se detiene en el minuto 74. **Era falso, y la causa
estaba en la frase que esta misma sección cita**: la tasa es `c × escala`, así que usarla con otra escala no produce
ninguna de las dos bases.

| | tasa (mL-eq/min) | escala de precarga (mL-eq) | `c = tasa / escala` |
|---|---|---|---|
| `REFERENCE` | 2,5 | 833,333 | **0,003000** |
| `SNAPSHOT` | 8,970853509 | 2697,136 | **0,003326** |
| razón | **3,5883 ×** | 3,2366 × | **1,1087 ×** |

En mililitros por minuto las dos bases parecen diferir **3,59 veces**; normalizadas por su propia escala, que es la
unidad en la que la identificación las fijó, difieren **un 10,87 %**. La medición incorrecta queda **conservada** como
control negativo (`rate_only=True`, `test_d5c`): con las dos bases mezcladas el núcleo se detiene en el minuto **74**,
y con la base entera llega al **291**.

### 3.3 · El límite del criterio 4, dicho entero

De las **siete** cantidades del apartado 10, los dos pacientes difieren hoy en **una sola**: la hemoglobina, y sólo
porque sus concentraciones de llegada difieren (6,7 contra 6,4 g/dL). Sangre perdida, relleno transcapilar,
contenido eritrocitario y volumen neto salen **idénticos al mililitro** en los dos, porque la tasa y el núcleo son de
familia y ningún caso declara su propio volumen circulante. `TD-3051`.

## 4 · Apartado 10 · La cuenta común y conservativa, y lo que cuesta

Las siete cantidades se leen del **estado de sangre compartido** del núcleo (`CoreState.blood`), no se reconstruyen,
y la identidad de conservación del propio núcleo se comprueba en cada lectura.

| | `gi_bleed_57m` | `gi_bleed_72f` |
|---|---|---|
| minuto | **120**, el horizonte publicado (alcanzable: 291) | **120** |
| 1 · volumen de llegada | 4000 mL, desviación 0,0 | 4000 mL, desviación 0,0 |
| 2 · sangre perdida | 1076,50 mL | 1076,50 mL |
| 3 · contenido eritrocitario | 0,736078 (vertido 0,263922) | 0,736078 (vertido 0,263922) |
| 3 · hemoglobina (concentración) | **6,3225 g/dL** | **6,0394 g/dL** |
| 4 · volumen administrado | 0 mL | 0 mL |
| 5 · fracción intravascular retenida | 0 mL | 0 mL |
| 6 · relleno transcapilar | 196,59 mL | 196,59 mL |
| 7 · control de la hemorragia | 8,970853509 mL/min · 0,8 con IBP · 0,1 tras hemostasia | ídem |
| volumen neto | −879,91 mL | −879,91 mL |
| identidad de conservación | **se cumple** | **se cumple** |
| rama del balance | `DETERIORATED` | `DETERIORATED` |

### 4.1 · `C-D13` queda contestada sin mover ningún término

La fila preguntaba «qué término mover para que una transfusión no mejore al paciente». Medido: **sobre la base que la
autoridad viva ya ejecuta no hay que mover ninguno.** El punto de equilibrio es `dosis × volumen por unidad ÷ tasa`,
y con la dosis canónica de dos unidades vale:

| base | 1 U | **2 U** | 4 U |
|---|---|---|---|
| `REFERENCE` | 120,00 min | **240,00 min** · fuera del horizonte | 480,00 min |
| `SNAPSHOT` | 33,44 min | **66,88 min** · **dentro** del horizonte | 133,77 min |
| `LEGACY` | — | — | — (no declara ninguna tasa en mL/min) |

Por eso «el paciente publicado siempre mejora»: el horizonte publicado son 120 minutos y el equilibrio de la base en
sombra está en 240, **exactamente el doble**. Sobre la base seleccionada el paciente transfundido vuelve al volumen
de llegada en el minuto 67 y se deteriora después, dentro del encuentro, **sin elegir ninguna cifra**.

### 4.2 · El coste de la selección, publicado y no escondido

Con la base **entera**, el horizonte publicado de 120 minutos **sí es alcanzable sin tratamiento**: el núcleo llega
al minuto **291** en los dos pacientes, contra los 300 de la base en sombra, y la presión al minuto 120 queda en
54/33 (PAM 40) contra 58/36 (PAM 43). El coste real de la selección no es un acantilado: es que **la hemoglobina baja
cuatro veces más** —0,3775 g/dL contra 0,0951 en el varón, 0,3606 contra 0,0908 en la mujer—, que es precisamente lo
que `GI-D1` pedía y lo que §5.3 desarrolla.

El acantilado existe, pero es de **mezclar** las dos bases, no de elegir una: la tasa del punto ratificado sobre la
escala del punto comprometido detiene al paciente en el minuto 74. Queda publicado como control negativo, porque fue
el primer resultado de esta línea y era falso. `TD-3053`.

## 5 · Apartado 11 · La hemoglobina, resuelta conjuntamente por conservación

### 5.1 · Las cuatro mecánicas, separadas, y la suma que cierra

> «Diferencia pérdida de sangre entera, reposición plasmática, hemodilución y transfusión.»

Medidas por diferencia sobre el mismo paciente a 60 minutos, base `REFERENCE`:

| mecánica | contribución |
|---|---|
| pérdida de sangre entera **sola** | **+0,000000 g/dL** |
| reposición plasmática | −0,026920 |
| hemodilución por cristaloide (1 L) | −0,097552 |
| transfusión (1 U) | +0,948700 |
| **suma** | **+0,824228** · medición directa **+0,824228** |

La primera fila **es** el enunciado de conservación, medido y no argumentado: perder sangre entera se lleva contenido
y volumen en la misma proporción, de modo que por sí sola no mueve la concentración. **El único mecanismo que diluye
a un paciente no tratado es la reposición plasmática.**

### 5.2 · `GI-D2` · La respuesta por unidad **emerge**, y eso es lo que el apartado 11 exige

> «La respuesta por unidad debe emerger del estado del paciente y del sangrado concurrente, no de una asignación
> directa arbitraria.»

La misma unidad, medida contra cinco ejes —paciente, minuto, dosis, sangrado concurrente y volumen previo—, da **28
valores distintos** entre **0,8122 y 1,1419 g/dL**:

| eje | medición |
|---|---|
| paciente | 57m +1,0313 · 72f +1,0481 (1 U al minuto 0, base `REFERENCE`) |
| dosis | 1 U +1,0313/U · 2 U +0,9290/U · 4 U +0,8122/U — **baja con la dosis**, como la concentración obliga |
| sangrado concurrente | con sangrado +1,0313 · **sin sangrado +0,9362** |
| volumen previo | tras un litro de cristaloide +0,9748 |
| base | `SNAPSHOT` +0,9743 al minuto 0, +1,0148 al 30 |

El paso del heredado es `f["hemoglobin"] += blood * .85`: **no lee el contenido, ni el volumen, ni la hemorragia
concurrente**. Es exactamente la asignación directa que el apartado prohíbe. El veredicto es por **estructura**, no
por magnitud, y por eso no necesita el ancla clínica que `GI-D2` pedía.

### 5.3 · `GI-D1` · Lo que mueve la caída es cuánto se ha perdido, no la constante del relleno

La fila ofrecía como alternativa (a) «acelerar el relleno de plasma del núcleo hasta reproducir la caída de la sala».
Medido sobre los **27** puntos de la rejilla publicada del relleno (`share` 0,25/0,5/0,75 × `τ` 60/120/240 ×
`capacidad` 100/500/1000), **en las dos bases**, y con el punto comprometido al lado:

| caída a 120 min | base `REFERENCE` | base `SNAPSHOT` entera |
|---|---|---|
| en el **punto comprometido** del relleno | **0,0951 g/dL** | **0,3775 g/dL** |
| máxima en la rejilla publicada | 0,2159 | — |
| máxima en el **límite físico** del mecanismo (`share` 1,0 · `τ` 1 min · capacidad sin tope) | **0,4786** | **1,5691** |
| la del motor heredado (0,009 g/dL/min × 120) | **1,0800** | **1,0800** |
| **¿alcanzable?** | **no**, ni en el límite | **sí**, pero **sólo** en el límite |

Las dos mitades van publicadas, no sólo la que suena mejor. **Sobre la base del estudio en sombra la alternativa (a)
no existe**: ningún ajuste del relleno llega, ni el físicamente máximo. **Sobre la base entera del punto ratificado
sí llega**, pero el único punto que la alcanza es reponer **cada mililitro perdido, al instante** (`share` 1,0,
`τ` 1 min), que no es una calibración sino el borde del mecanismo; y el núcleo **se niega** a pasar de ahí con
`CoreInvariantError`, porque no se puede reponer más plasma del que se perdió.

**El hallazgo, entonces, no es una imposibilidad: es que la palanca estaba en otro sitio.** El punto comprometido del
relleno —sin mover ni un parámetro— pasa de 0,0951 a **0,3775 g/dL** sólo por correr la base entera, casi **cuatro
veces más**. Y por conservación la caída del heredado en dos horas exige una pérdida mínima de **746 mL**, es decir
**6,22 mL/min**: entre los 2,5 del estudio en sombra y los 8,97 del punto ratificado. Lo que el heredado pide no es
más relleno, es **más hemorragia**, y la base seleccionada ya trae casi toda.

### 5.4 · Y las dos decisiones son **una**: la caída y la ganancia son la misma cantidad vista dos veces

Sobre los mismos 27 puntos, la caída sin tratar y la ganancia por unidad **suben juntas**: del punto más bajo
(caída 0,0278 → ganancia 0,9773) al más alto (caída 0,2159 → ganancia 1,1363). Las dos son efectos de concentración
del **mismo** volumen.

El motor heredado pide lo contrario: una caída **grande** (1,08) y una ganancia **pequeña** (la 0,05 que la fila
citaba). Esa pareja **la conservación no puede producir en ningún punto**, ni dentro ni fuera de la banda. Por eso
`GI-D1` y `GI-D2` no son dos decisiones que se tomen «en la misma sesión»: son **una sola**, y está resuelta en su
forma.

La relación no se promete monótona: sobre los 27 puntos hay **2 inversiones**, la mayor de **3,42 × 10⁻³ g/dL**, muy
por debajo de cualquier resolución observable. Se publica el número en vez de un booleano.

### 5.5 · Una no-identificabilidad más, y la segunda vez que rehacerla cambió la respuesta

La **capacidad** del relleno no es identificable por encima de 500 mL **en nada observable**, y la frase tiene dos
mitades porque las dos bases contestan distinto:

| | base `REFERENCE` | base `SNAPSHOT` entera |
|---|---|---|
| vertido a 120 min | 300,00 mL | **1076,50 mL** |
| meta del relleno (`0,5 × vertido`) | 150,00 mL | **538,25 mL** |
| ¿la capacidad de 500 muerde? | **no**, ni de lejos | **sí**, por 38,25 mL |
| caída con capacidad 500 | 0,095095 | 0,375085 |
| caída con capacidad 1000 | 0,095095 (**idéntica**) | **0,377458** |
| caída con capacidad 2000 | 0,095095 | 0,377458 (vuelve a saturar) |

Sobre la base en sombra es **estrictamente** no identificable: 500, 1000 y 2000 dan la misma cifra al sexto decimal.
Sobre la base entera **sí** es identificable, y ahí está la segunda corrección de esta línea: la redacción anterior
decía «no identificable» a secas y sólo valía para una de las dos bases. Pero lo que la capacidad mueve son
**0,0024 g/dL**, y el canal de la hemoglobina se publica con **un decimal**: identificable en la aritmética, **no** en
nada que nadie pueda ver. Por encima de 1000 vuelve a saturar, porque con `τ` 120 el relleno sólo llega a 196,59 mL en
dos horas y nunca alcanza su objetivo. No se elige: se conserva en su valor comprometido y se declara. `TD-3054`.

## 6 · Apartado 31 · Las seis pruebas causales, sin prometer ninguna

| prueba | la cuenta de volumen intravascular | la hemoglobina que el residente lee |
|---|---|---|
| el núcleo lo produce | **sí** · las siete cantidades, con la identidad cerrada | **sí** · `CoreState.hb` como concentración |
| sus entradas son las correctas | **sí** · llegada de `D0`, tasa y núcleo del punto ratificado | **sí** · contenido y volumen del estado compartido |
| **sus lectores usan ese valor** | **no** · no es observable: es un intermedio | **no** · el residente lee `round(f["hemoglobin"], 1)` de `family_engine._diagnostic` |
| **el heredado dejó de gobernarlo** | **no** · el motor sigue con su `circulation` | **no** · el centinela de `family_state["hemoglobin"]` cambia lo que se lee, 6,7 → 99,9 |
| las consecuencias dependientes son coherentes | **sí** · la descomposición cierra y la invariancia aguanta | **sí** · caída y ganancia suben juntas |
| **falla explícitamente si el núcleo no puede** | **sí** · `UnresolvedBoundary` con las dos bases mezcladas | **sí** · `CoreInvariantError` ante un relleno que no conserva |

**Ninguno de los dos dominios está transferido: 4 de 6 en cada uno.** Las dos que faltan son las mismas en los dos y
dependen de **una sola cosa que una medición no puede fabricar: una concesión docente** que extienda la autoridad
viva de desarrollo más allá de `sbp`/`dbp`/`map`. Esta línea **no la tiene y no se la concede a sí misma**.

Contar esto como sustitución sería exactamente lo que el apartado 31 prohíbe: «no cuentes como sustitución una mera
etiqueta de procedencia, una coincidencia numérica o una sobrescritura». El destino paralelo **sí existe**
(`laboratory_site`, `GI-D5` resuelta por la alternativa (a)) y sigue **sin escritor registrado y sin lector de la
aplicación**. `TD-3055`.

### 6.1 · Cómo se reutilizó el centinela sin volver a correrlo

La medición del centinela de la hemoglobina ya existe y está publicada (`docs/PHASE16_ENGINE_ATTRIBUTION.md`, fila
20). En vez de repetir un recorrido de diecinueve minutos, esta capa comprueba **la vigencia de los cinco sitios de
la fuente de los que esa medición depende**, por lectura de texto y no por memoria: el paso por unidad, la deriva del
sangrado, la hemodilución, el recorte y la línea que el residente lee. Los cinco están. Si uno desapareciera, el
control negativo `test_g4` lo diría y la reutilización dejaría de ser válida.

## 7 · Los controles negativos, y qué mide cada uno

| control | qué rompe | qué mide, y cuántos cambian |
|---|---|---|
| `g1` · el promedio | nada: construye el triple promedio y mide su cantidad | que promediar **no** da el punto medio: se separa 0,518 pp. Control positivo: el punto medio de las dos **cantidades** sí lo es, por construcción |
| `g2` · la reposición que no conserva | `plasma_refill_target_share = 2,0` | el núcleo levanta `CoreInvariantError`. Y con 1,0 **corre**: la guarda distingue, no rechaza todo |
| `g3` · el paso fijo | construye la serie que una asignación directa daría | 28 valores pasan a **1**: la prueba de emergencia sí puede fallar |
| `g4` · la vigencia del centinela | retira cada uno de los cinco sitios de una copia en memoria de `family_engine.py` | que la reutilización no es un acto de fe; en el árbol real los **5 / 5** están |
| `g5` · sólo lectura | nada: recorre el AST de la propia capa | **0** llamadas de escritura y **0** accesos al entorno |
| `g6` · aislamiento | nada: recorre los `import` de la propia capa | `app`, `family_engine`, `family_parser` y `active_order_context` **no** están entre ellos: el motor se lee como **texto** |
| `g7` · el informe | construye un veredicto que diga que las seis pasan | que `problems()` lo rechazaría; el verdadero no lo dice |
| `d5c` · la base entera | corre la base con `rate_only=True`, es decir mezclada | que mezclar detiene al paciente en el minuto **74** y la base entera llega al **291**: la propiedad no es retórica |

## 8 · La configuración que esta línea deja declarada

`GI_ARRIVAL_AND_INTRAVASCULAR_BALANCE_DEVELOPMENT_CONFIGURATION_V1`, estado
`PROVISIONAL_DEVELOPMENT_CONFIGURATION_NOT_CLINICALLY_VALIDATED`:

| qué | valor | procedencia |
|---|---|---|
| llegada | `GI_D0_ARRIVAL_SEVERITY_DEVELOPMENT_CHARACTERIZATION_V1` | **heredada sin recalcular**; su vigencia comprobada por la encuesta |
| retención del cristaloide | `e` 0,213115961 · `s` 0,835 · `τ` 60,624 | el punto ratificado que la autoridad viva ya ejecuta |
| tasa de pérdida | 8,970853509 mL-eq/min | **viaja con el núcleo**; no es coordenada independiente (`FD-RATE-17`) |
| escala de precarga | 2697,136369656 mL-eq | **viaja con la tasa**: `c = 0,003326`, un 10,87 % sobre la de `REFERENCE` |
| relleno de plasma | `share` 0,5 · `τ` 120 · capacidad 1000 mL | **conservado** en su punto comprometido: la capacidad mueve 0,0024 g/dL, bajo la resolución del canal |
| unidad de concentrado | 300 mL · 20,0 g/dL | `blood_anchors.REFERENCE`, **PROVISIONAL**, no aprobada |
| reserva de extracción | 1,0 | **conservada**: `D0` §4 la midió no identificable; no se reabre |
| conservadas para sensibilidad | `REFERENCE` y `LEGACY` | no se borran ni se promedian |

**Incertidumbre, declarada.** (1) Los tres valores del cristaloide están identificados **juntos** y ninguno por
separado: moverlos de uno en uno no tiene significado. (2) La tasa no es una coordenada independiente. (3) El
repositorio **no tiene ancla docente** de g/dL por unidad ni de g/dL por hora de hemorragia no controlada, así que la
**magnitud** de la hemoglobina queda sin fundamento clínico y sólo su **forma** queda resuelta. (4) La unidad de
concentrado y el relleno siguen marcados `PROVISIONAL` por el propio repositorio. (5) **Ninguna de las tres
formulaciones es por paciente**, y de las siete cantidades del apartado 10 los dos pacientes difieren en una.

**Reversibilidad.** Nada ejecutable se encendió. La capa es de sólo lectura, no tiene bandera, no escribe ningún
estado, no registra ningún adaptador y revertirla es **borrarla**.

## 9 · Lo que queda, con su punto exacto de reanudación

| qué | dónde |
|---|---|
| el tramo duplicado y lo que el defecto destapó de la tabla | `TD-3050` |
| la cuenta de volumen no es por paciente: 1 de 7 cantidades difiere | `TD-3051` |
| la cifra «0,05 g/dL por unidad» de `GI-D2` es un artefacto de medición | `TD-3052` |
| la base viaja entera: mezclar tasa y escala detiene al paciente en el minuto 74 | `TD-3053` |
| la capacidad del relleno no es identificable en nada observable (mueve 0,0024 g/dL) | `TD-3054` |
| la hemoglobina tiene destino paralelo y sigue sin escritor registrado ni lector | `TD-3055` |
| las dos formulaciones conservadas siguen coexistiendo en el árbol | `TD-3056` |

**El punto de reanudación es uno solo**: una concesión docente que extienda la autoridad viva de desarrollo de GI al
canal del laboratorio. Con ella, las dos pruebas causales que faltan son las únicas dos que quedan, y las otras
cuatro ya están medidas en este documento. Sin ella, todo lo demás de esta línea está hecho.
