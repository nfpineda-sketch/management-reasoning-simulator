# Desarrollo del núcleo común — 2026-12-20

Rama `phase-2-amendment-5-common-mechanisms`. Seis candidatos de desarrollo, **ninguno edita `clinical_core/`** y
ninguno está elegido, calibrado ni aprobado. Las filas del Decision File van aparte, en el ciclo que las autorice:
este documento es el registro de lo medido, para que la decisión se tome sobre números y no sobre prosa.

## W1 · Consciencia bidireccional, un solo mecanismo para todas las familias

`test_core_bidirectional_consciousness.py` · `test_phase3_bidirectional_consciousness.py` (12 pruebas).

Tres causas en un solo mecanismo: primaria neurológica, sistémica reversible y farmacológica. **Medido:** el opioide
revertido recupera **3 → 0**; la hemorragia también recupera y **coincide con el núcleo** (los dos llegan alerta).
De los tres testigos farmacológicos, **sólo `LOW`** reproduce el nivel 2 escrito del caso. Nunca baja del nivel
**escrito** del caso, que es el piso, no la lectura de llegada.

## W2 · Oxígeno suplementario, y el límite de la saturación

`test_core_supplemental_oxygen.py` · `test_phase3_supplemental_oxygen.py` (14 pruebas).

**Primero, una corrección:** el informe anterior dijo que el oxígeno «no tiene representación» y era **falso** —la
sonda cambiaba la FiO₂ de las anclas y el núcleo lee el beneficio **sobre** la FiO₂ de llegada, así que daba cero por
construcción—. Lo que faltaba era un contribuidor que la suba durante el encuentro.

**Medido:** con no-reinhalación desde el minuto 10, SpO₂ **94,06** y PaCO₂ **125,9** (contra 93,6 en aire). La curva
de disociación es 0 sólo con PaO₂ 0, estrictamente creciente, y nunca 100 para una PaO₂ finita: **no hay piso
impuesto**.

## W3 · Consecuencias del retraso, desde la fisiología acumulada

**Medido:** nivel 0 al minuto **21** con naloxona precoz contra el minuto **62** con naloxona tardía; la insuficiente
nunca llega; la resedación recupera y vuelve a caer a 3. En el minuto 60 de la tardía, quien pone el nivel es
`SYSTEMIC_ENCEPHALOPATHY`. **No hay penalidad por tiempo**: el daño sale de la deuda acumulada.

## W4 · Maldistribución regional — y el hallazgo que contradice la hipótesis

`test_core_regional_perfusion.py` · `test_phase3_regional_perfusion.py` (16 pruebas).

La **fracción nutritiva** separa por construcción presión, gasto cardíaco, perfusión periférica y entrega a los
órganos, con dos entradas generales (redistribución por tono y cortocircuito) y un suelo de 0,20.

**Y no cierra la inversión de D5.** El tono que el vasopresor escribe es **1,2 en las tres posiciones de volumen**,
así que la fracción es la misma (0,9346) y la privación regional sólo **escala** la global: 6,68 / 9,69 con el
término apagado, 11,05 / 16,03 en el testigo central, 13,84 / 20,08 en el alto. El orden no cambia en ningún testigo.

Dos cosas se aprendieron, las dos medidas:

1. **La causa está aguas arriba de cualquier término de distribución:** la respuesta vasoconstrictora es un
   incremento fijo, no una respuesta al llenado sobre el que actúa. La mitad que el modelo ya hace bien es que el
   mismo tono **compra menos presión** cuanto más vacío el tanque (+1,7 mmHg abajo contra +4,9 arriba).
2. **El núcleo ya cobra la vasoconstricción**, por la poscarga: el relleno capilar empeora con el vasopresor
   (6,954 s contra 6,649 s al minuto 120). Lo que no tiene es un costo de **distribución** independiente del gasto.

La decisión que esto deja sobre la mesa no es «¿se aprueba la fracción nutritiva?» sino **«¿la respuesta
vasoconstrictora debe depender del llenado?»**, que es otra cosa y más grande.

## W5 · Quién hizo qué: el residente, otra persona clínica, o el simulador

`test_gi_source_control_stages.py` · `test_phase3_source_control_stages.py` (21 pruebas).

La vía del control de la fuente tiene las tres clases de actor a la vez y su bitácora no las distinguía: todas las
etapas se leían igual. Ahora cada una declara su actor **y el porqué de la atribución**:

| Etapa | Actor | Por qué |
|---|---|---|
| 1 indicación | el simulador | es una propiedad del caso; lo del residente es **pedirla** |
| 2 solicitud y coordinación | **el residente** | la solicitud y su momento son suyos; que el equipo esté listo, no |
| 3 recursos | el simulador | que haya sala es configuración del escenario |
| 4 condición fisiológica | el simulador | y **la protección de vía aérea a la que escala la hace el simulador** |
| 5 preparación y momento | otra persona clínica | lo ejecuta el equipo de endoscopia |
| 6 resultado | otra persona clínica | es de quien hace el procedimiento |

`what_the_resident_did` devuelve **las dos listas**: lo suyo y lo que explícitamente no lo es, con el porqué. De la
vía completa de un curso exitoso, **sólo la etapa 2** es conducta del residente.

**Defecto encontrado y reparado al hacerlo.** `curricular_view._limited` leía sólo las limitaciones con forma de
registro y su clave `kind`, así que una limitación anotada **como texto** —que es como esta vía las nombra— quedaba
**invisible**: el paso se leía como si nada automático hubiera pasado en él, que es exactamente la confusión que esa
capa existe para impedir. Ahora acepta las dos formas y, ante cualquier otra, la conserva tal cual. Cambió el código
generador del ejemplo sellado, así que el ejemplo ganó su **quinta** representación (`..._SUCCESSOR_4`), y las cuatro
anteriores siguen donde están, byte por byte.

## W6 · La tercera familia: hipoglucemia, y el hueco medido

`test_core_hypoglycemia_family.py` · `test_phase3_hypoglycemia_family.py` (13 pruebas).

**Por qué ésta.** Las dos familias de este ciclo deterioran por la **entrega de oxígeno** y terminan en el mismo sitio
del núcleo. La hipoglucemia es la primera cuya dimensión **no es el oxígeno**: el cerebro se queda sin sustrato con
presión, saturación, hemoglobina y lactato normales. Es la prueba más dura que el mecanismo común de consciencia
puede recibir, porque lo obliga a responder a algo que no es perfusión. **Medido:** con 26 mg/dL el paciente queda
arreactivo con entrega de oxígeno relativa 1,0 — un cuadro que ni la hemorragia ni el opioide pueden producir.

**Qué capacidad exige de verdad, medida en el núcleo y no supuesta.** Resulta que **el núcleo ya lee la glucosa**:
el impulso simpático tiene `sympathetic_per_hypoglycaemia_mg_dl` con umbral `hypoglycaemia_threshold_mg_dl = 70,0`
(PROVISIONAL), leído de `state.glucose` relativo al de llegada, y `aux.systemic_stress` nombra la contrarregulación
hipoglucémica. **La mitad adrenérgica de esta familia ya está construida.** Lo que falta es exactamente la otra
mitad: el lector **cerebral**, un mapeo de glucosa a carga sistémica reversible con la misma forma que
`hypoxaemic_drive_mapping` tiene para la saturación. **Un mapeo.** Que el hueco sea tan pequeño es el argumento para
migrar ésta y no otra. Y el primer punto del mapeo candidato (70 mg/dL) **coincide con el umbral que el núcleo ya
usa**: el lector cerebral empezaría donde el adrenérgico ya empieza.

**Qué no hay que construir, dicho para que no se construya:** ni un mecanismo de consciencia propio, ni una vía
adrenérgica propia, ni una curva de recuperación de la dextrosa, ni un valor de glucemia visible nuevo (la pantalla
ya muestra `glucose_mg_dl`), ni contrarregulación hormonal, ni un segundo motor.

**Cinco trayectorias, y dos limitaciones declaradas en vez de ajustadas.** Sin dextrosa: 0 → 3 (el testigo BAJO llega
sólo a 2, y la diferencia entre testigos es lo que un testigo es para). Dextrosa suficiente: recupera. Recurrencia por
sulfonilurea: corrige y vuelve a caer a 2, **sin mecanismo nuevo** — es otra duración, como la resedación del opioide.
Abiertas: (a) con dextrosa corta la glucemia queda en 58 mg/dL y el nivel vuelve a 0, así que se lee **recuperada**,
y clínicamente no lo es — el corte más bajo de la escala común es más grueso que la hipoglucemia leve, y afinarlo es
**elegir** un mapeo; (b) la dextrosa tardía recupera igual que la precoz: **no hay secuela neuroglucopénica**, la
misma dimensión que W3 dejó abierta para el opioide.

## X6 · La tercera familia, corrida por el núcleo de verdad (ciclo de consolidación)

`test_core_hypoglycemia_family.py` · `test_phase3_hypoglycemia_family.py` (20 pruebas, antes 13). Lo que W6 dejó
escrito arriba era un candidato **medido sobre sí mismo**: calculaba la carga con su propio mapeo y le ponía nivel
con cortes propios, sin pasar por el mecanismo común. Este ciclo lo pasó por el núcleo, y aparecieron tres cosas.

**1 · La escala no era la del núcleo.** `_level` usaba los cortes 0,20 / 0,50 / 0,75 mientras su propia docstring
afirmaba que eran «los mismos cortes que el mecanismo común usa». Los del núcleo son
`systemic_consciousness.CATEGORY_CUTS = (0,25 / 0,50 / 0,80)`. Ahora se leen de ahí, de modo que una decisión docente
que mueva los cortes mueve también a esta familia. En las trayectorias declaradas **no cambió ningún nivel medido**:
la diferencia vive en las franjas [0,20; 0,25) y [0,75; 0,80), por las que ninguna pasa en los minutos observados.

**2 · La dinámica común atenúa el pico y retrasa el deterioro.** El mecanismo común integra la carga con
`encephalopathy.burden_after` (tau_rise 1,65 min, tau_clear 8,5 min del perfil de consciencia ya ratificado); el
candidato la aplicaba entera en el mismo minuto. Corrida por el mecanismo común, con la glucemia interpolada minuto
a minuto entre los puntos declarados:

| trayectoria | estacionario (lo que W6 publicó) | mecanismo común | carga común en los minutos declarados |
|---|---|---|---|
| sin dextrosa | 0 → 1 → 2 → 3 | 0 → **0** → 2 → 3 | 0 · 0,2473 · 0,6297 · 0,8712 |
| dextrosa suficiente | 0 → 1 → 0 → 0 | 0 → **0** → 0 → 0 | 0 · 0,2473 · 0,0015 · 0 |
| dextrosa corta | 0 → 1 → 0 → 0 | 0 → **0** → 0 → 0 | 0 · 0,2473 · 0,1485 · 0,1852 |
| dextrosa tardía | 0 → 2 → 2 → 0 | 0 → 2 → 2 → 0 | 0 · 0,5752 · 0,7171 · 0,0073 |
| recurrencia por sulfonilurea | 0 → 1 → 0 → 2 | 0 → 1 → 0 → **1** | 0 · 0,2905 · 0,0018 · 0,4505 |

Los dos cambios materiales: al minuto 60 el deterioro **todavía no se ve** (0,2473 contra el corte 0,25), y la
recaída por sulfonilurea queda en nivel 1 y no en 2 (0,4505 contra 0,50) **aunque su carga sea mayor que la de la
primera caída** (0,2905). Si una recaída debe verse peor que la caída inicial es **decisión docente**: no se tocaron
el mapeo, ni los cortes, ni las constantes. Queda como la tercera limitación declarada,
`COMMON_DYNAMICS_ATTENUATES_THE_PEAK`. Las dos lecturas conviven y se declaran por lo que son: `trajectory()` es un
**límite superior** (`STEADY_UPPER_BOUND`) y `course()` es la que manda (`COMMON_MECHANISM`).

**3 · La mitad adrenérgica corre, y la perfusión no se mueve.** Medido con la función del núcleo que lee la glucosa
(`derived.sympathetic_target`, relativa a la glucemia de llegada): a 26 mg/dL el impulso sube **+0,44** y la
frecuencia pasa de **80 a 91 lpm**, mientras el relleno capilar (2,00 s), el lactato (1,00) y la entrega relativa
(1,000) **no se mueven**. Es la respuesta directa a lo que `what_would_break_first` temía: el núcleo **no** infiere
perfusión desde la consciencia ni desde la glucemia. El impulso se integra al avanzar el minuto y no al derivar un
estado, así que cambiar `state.glucose` y derivar no mueve nada: eso explica por qué la sonda directa no veía el
efecto. La ganancia (`sympathetic_per_hypoglycaemia_mg_dl = 0,01`/mg/dL) es **PROVISIONAL (KD-S2)**: +11 lpm a
26 mg/dL es modesto para una hipoglucemia grave, y elegir otra ganancia es decisión docente — **no se tocó**.

**La cuenta de «una sola capacidad», ahora completa.** La capacidad que falta en el **núcleo** sigue siendo una (el
mapeo cerebral). Pero `Channel.GLUCOSE` existe con banda adoptada [15; 350] y **ningún módulo de enfermedad del
núcleo la escribe**: los siete que hay (ACS, asma, hemorragia digestiva, opioide, edema pulmonar, embolia pulmonar y
los eventos de ritmo) no la tocan. La familia trae por tanto sus **dos escritores propios** —uno que baja la glucemia
y una dextrosa que la sube—, como el opioide trajo los suyos. Se declara en `BRINGS_ITS_OWN` para que la cuenta sea
verdadera y completa a la vez.

**Una cuarta categoría de trayectoria.** `crystalloid_without_dextrose` (`NOT_BENEFICIAL`): el error de leer el
cuadro como hipovolemia. La glucemia es la misma que sin tratar y el curso es **idéntico byte a byte**, lo que se
**declara** (`repeats_the_course_of: untreated`) en vez de prometer un curso propio, como el conjunto de la etapa 3B
tuvo que aprender a hacer. Esa identidad es la medición: una intervención que no toca el sustrato no cambia nada.

**4 · El motor, de extremo a extremo, y el hueco visible.** Lo anterior mide piezas; esto corre el paciente. Dos
escritores de canal declarados como **sondas** —el núcleo las reconoce solo, porque `_is_a_probe` mira el módulo que
las define y éste empieza por `test_`— bajan y suben la glucemia sobre `Channel.GLUCOSE`, y `integration.step`
integra 180 minutos con su procedencia. La glucemia del motor reproduce **exactamente** la declarada en las tres
trayectorias probadas, y el resultado es el argumento central de esta familia:

| minuto | glucemia | impulso simpático | FC | relleno | lactato | entrega | consciencia |
|---|---|---|---|---|---|---|---|
| 0 | 118,0 | 0,000 | 80,0 | 2,00 s | 1,00 | 1,000 | 0 |
| 60 | 87,3 | 0,000 | 80,0 | 2,00 s | 1,00 | 1,000 | 0 |
| 120 | 56,7 | 0,133 | 83,3 | 2,00 s | 1,00 | 1,000 | 0 |
| 180 | 26,0 | 0,440 | 91,0 | 2,00 s | 1,00 | 1,000 | 0 |

**El paciente llega a 26 mg/dL despierto**, con once latidos más y todo lo demás quieto. Ninguna de las 181 filas
mueve la consciencia. No es un defecto del motor: es el hueco, visto faltar de extremo a extremo. Falta exactamente
una cosa —el lector cerebral— y mientras no esté, el motor común lleva una hipoglucemia grave como si no pasara nada.

**Y 219 pruebas que no corrían.** Diecisiete archivos de la Fase 3 se saltaban con `skipif` sobre la variable
`MRS_CORE_CERTIFICATION_PREVIEW`, cuya razón declaraba que «el linaje de la Enmienda 4 todavía es un CANDIDATE».
Certificada la enmienda, la razón dejó de ser cierta pero el `skipif` seguía: en toda corrida que no declarara la
vista previa —la de confirmación incluida— **219 pruebas se omitían sin que nada lo dijera**. Ahora la condición es
el estado real (`runtime_shadow_evidence.core_lineage_ok()`): corren con o sin el complemento y vuelven a saltarse
solas durante la certificación del sucesor siguiente. Medido tras el cambio: **219 pasan en 181 s**, ninguna falla,
así que el salto no ocultaba ningún defecto.

## Y1 · W4, resuelto: no es el tono, es la interacción

`test_core_filling_dependent_shunt.py` · `test_phase3_filling_dependent_shunt.py` (8 pruebas). W4 cerró con una
pregunta —«¿la respuesta vasoconstrictora debe depender del llenado?»— y este ciclo la contesta con tres hipótesis
medidas sobre el mismo caso, el mismo gradiente de volumen y el mismo curso con vasopresor.

**La respuesta corta: el tono no, el desvío sí.** Un agonista α actúa sobre el receptor del músculo liso vascular;
su efecto sobre el tono es farmacología, no volumen, y hacerlo función del llenado sería inventar una farmacología
para tapar un agujero que está en otro sitio. Lo que depende del llenado es el **costo de distribución** de ese tono:
vasoconstreñir un lecho vacío desvía más flujo del compartimento nutritivo que vasoconstreñir uno lleno. Y el núcleo
ya tiene dónde ponerlo: el cortocircuito es la segunda entrada de la fracción nutritiva de W4, hoy constante.

**Las tres reglas, medidas** (pérdida del lecho nutritivo que el vasopresor **solo** causa, en las tres posiciones de
volumen; `gain` 0,35, testigo central):

| regla de cortocircuito | pérdida absoluta (vacío / medio / lleno) | pérdida relativa | ¿reordena? |
|---|---|---|---|
| constante (la de W4) | 8,29 · 10,96 · 12,02 | 17,79 · 17,79 · 17,79 | **no** |
| `base + k · déficit` (suma) | 4,69 · 8,23 · 11,37 | 17,79 · 17,79 · 17,79 | **no** |
| `base + k · déficit · (T−1)` (**interacción**) | 12,36 · 14,04 · 12,77 | **26,84 · 22,88 · 18,92** | **sí** |

**Por qué fallan las dos primeras, que es lo que más enseña.** La suma baja la entrega regional en las tres
posiciones, pero lo hace **igual en el curso tratado y en el no tratado**, así que se cancela en la comparación. Y la
pérdida **relativa** sale idéntica —17,79 en las tres— con las dos reglas: eso no es un defecto de la lectura, es que
**el efecto del vasopresor sobre la entrega es proporcional y no distingue llenados**. Ninguna forma de leer un
número puede inventar una diferencia que la física no tiene. La interacción sí la tiene, porque sólo carga al curso
que vasoconstriñe.

**Y hacen falta las dos piezas.** La interacción leída en **absoluto** todavía no ordena (12,36 · 14,04 · 12,77: el
punto medio sale el mayor, porque el suelo limita lo que a un lecho casi vacío se le puede quitar). Leída contra lo
que el lecho **tenía** —0,268 abajo contra 0,642 arriba— sí ordena. La interacción explica el mecanismo; la lectura
relativa lo hace visible.

**Lo que no toca:** el tono que el vasopresor escribe, la forma de la fracción nutritiva (que es la del núcleo), el
relleno capilar —valor **ADOPTADO** y acierto del núcleo— y la deuda del núcleo, que sigue integrando la entrega
global. Con el lecho lleno ninguna regla mueve el caso que W4 ya midió: la base es su testigo central.

**Lo que promoverlo exigiría, sin adornos:** dos parámetros nuevos (la base del cortocircuito y la pendiente por
déficit), elegir un testigo de los tres, y que algo del núcleo lea la entrega **regional** en vez de la global —que
es lo que tocaría un valor comprometido—. Nada de eso se hizo aquí y ninguna magnitud está elegida.

## Decisiones que este ciclo deja abiertas, agrupadas

Ninguna se tomó aquí, y ninguna es técnica: las cuatro son clínicas o metodológicas. Van juntas para que el paquete
periódico las recoja de una vez y no una a una.

1. **Cómo se combinan dos señales sobre la coordenada reversible** cuando el paciente tiene hipoglucemia *e*
   hipoperfusión: máximo, suma acotada o prioridad. Es el problema de «un solo dueño» que el canal T resolvió en la
   Enmienda 3. Lo obliga la inserción de la pieza de W6 y **no** lo plantean los experimentos de X6, que corrieron
   con la entrega intacta.
2. **Si una recaída debe verse peor que la caída inicial.** Con la dinámica común, la recaída por sulfonilurea tiene
   más carga que la primera caída (0,4505 contra 0,2905) y el **mismo** nivel observable, porque el corte de la
   categoría 2 queda justo por encima. Afinarlo es mover un corte del núcleo, que afecta a todas las familias.
3. **La ganancia del canal simpático de la glucosa** (`sympathetic_per_hypoglycaemia_mg_dl = 0,01`/mg/dL,
   **PROVISIONAL**, KD-S2): a 26 mg/dL da +11 lpm, modesto para una hipoglucemia grave. Elegir otra es calibración
   clínica y **no se tocó**; tampoco se ajustó para parecerse al motor heredado, que no representa esta familia.
4. **El corte más bajo de la escala común frente a la hipoglucemia leve** (abierta desde W6): con 58 mg/dL la
   trayectoria se lee recuperada y clínicamente no lo es.
5. **Si el costo de distribución de la vasoconstricción entra en el núcleo** (Y1): la interacción tono × llenado es
   la única de las tres reglas que reordena el costo del vasopresor, y promoverla exige dos parámetros nuevos, elegir
   un testigo y que algo del núcleo lea la entrega regional en vez de la global.

## Lo que ninguno de los seis hace

No editan `clinical_core/`. No cambian la deuda, el lactato, la consciencia que ve el residente, el relleno capilar,
la puntuación ni ninguna pantalla. No amplían ninguna autoridad. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
Ninguna magnitud está aprobada: promover cualquiera de ellos es una **Enmienda 5**, y abrirla antes de que la
Enmienda 4 cierre rompería la reconstrucción del linaje.
