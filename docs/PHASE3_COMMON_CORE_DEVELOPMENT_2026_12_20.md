# Desarrollo del núcleo común — 2026-12-20

Rama `phase-2-amendment-5-common-mechanisms`. Cinco candidatos de desarrollo, **ninguno edita `clinical_core/`** y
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

## Lo que ninguno de los seis hace

No editan `clinical_core/`. No cambian la deuda, el lactato, la consciencia que ve el residente, el relleno capilar,
la puntuación ni ninguna pantalla. No amplían ninguna autoridad. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
Ninguna magnitud está aprobada: promover cualquiera de ellos es una **Enmienda 5**, y abrirla antes de que la
Enmienda 4 cierre rompería la reconstrucción del linaje.
