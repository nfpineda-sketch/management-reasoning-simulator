# Fase 3 · Etapa 3B — Decisiones clínicas agrupadas (entregables E2 y E3)

**Encargo docente del 2026-12-16 (FD-MANDATE-01 a FD-MANDATE-13; aprobación de E2 y E3 del mismo día).**
Este documento **no cambia fisiología, parámetros ni autoridad**. Reúne en un solo paquete lo que hoy hace el
núcleo común en la hemorragia digestiva, lo que hace el motor heredado al lado, y las **seis decisiones clínicas
agrupadas** que requieren tu criterio: frecuencia cardíaca, frecuencia respiratoria, saturación, consciencia,
perfusión y control definitivo de la fuente.

Cada decisión se presenta como pedía el mandato: **con su consecuencia clínica a la vista**, no como una magnitud
aislada; y diciendo si el mecanismo en juego es **común** (reutilizable en otras familias), **propio de la
enfermedad** o **característica individual del caso**.

Rama: `phase-3-runtime-integration`. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. El piloto con residentes
sigue pospuesto.

## 1. De dónde salen estos números

| | |
|---|---|
| Conjunto de revisión | `docs/revision/PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json` |
| Identidad del registro | `GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_2`, **sucesor** de `..._SUCCESSOR_1`, que a su vez sucede a `..._FACULTY_REVIEW` |
| Digesto del registro (fijado en código) | `16059cb1276e1d1acd0574ad57dde71fe26a3a48116543bffcae5f6f14826cb9` |
| Por qué hay un segundo sucesor | las veinte trayectorias **no cambiaron** (misma fisiología, mismos motores, mismos cursos byte por byte): el segundo sucesor agrega **qué pasos del plan no llegaron a ocurrir** y **qué curso repite** una pantalla, porque los diez caminos son condicionales y cuatro de los de la mujer de 72 años prometían en su título un vasopresor que el encuentro nunca dio (FD-E4-05) |
| Representaciones anteriores | `..._SUCCESSOR.json` (digesto `1ffeda1d0b3a7a03014129681f0210d5957c669c96b61d1b431ad8f5f36e7cdc`) y `..._REVIEW_SET.json` siguen donde están, byte por byte |
| Índice | indexado como `VERSIONED` en `docs/revision/HISTORICAL_RECORD_INDEX.json` |
| Qué se ejecutó | los **diez caminos ya revisados** (`GI_MANAGEMENT_TRACE_V1`) sobre los **dos** casos de GI, con la autoridad viva de desarrollo de presión y el control manual de norepinefrina **tal como están publicados** |
| Qué se registró por minuto | presión (sistólica, media, diastólica), frecuencia cardíaca, frecuencia respiratoria, saturación, relleno capilar, hemoglobina, lactato, consciencia, más lo que mostró la sala en cada punto de decisión |
| Respuesta esperada y observada | cada turno lleva **lo que el modelo espera de esa acción** (la línea ya certificada de la traza de manejo, verbatim); la respuesta **observada** es la figura conjunta, no una variable |
| Capa que lee y comprueba | `development_trajectory.py` (versión `3B-E2-1`): **sólo lee** lo ya calculado y aplica los invariantes |
| Fisiología nueva | **ninguna**. Ningún parámetro se eligió, cambió ni calibró; `clinical_core/` y el lector no se tocaron |

Las veinte trayectorias son reproducibles: el conjunto almacenado es, campo por campo, lo que el código vivo
vuelve a generar (`test_phase3_gi_stage3b.py::test_a2`).

## 2. El hallazgo que ordena las seis decisiones

La divergencia entre el núcleo común y la sala **no es pareja**: aparece casi toda cuando se transfunden glóbulos.

| Camino | Qué se hizo | Brecha máx. FC | FR | Relleno | Presión |
|---|---|---|---|---|---|
| A, B, C, D, E, J (×2 casos) | cristaloide **y glóbulos** (con o sin norepinefrina) | **13–15 /min** | **8,4–9 /min** | **2,2–2,6 s** | ≤ 0,5 mmHg |
| F, I (×2 casos) | norepinefrina sin volumen ni sangre | 3–6 /min | 3,0–3,8 /min | 0,2–0,4 s | ≤ 0,5 mmHg |
| G (×2 casos) | cristaloide lento solo | 6 /min | 3,0–3,2 /min | 0,2 s | ≤ 0,5 mmHg |
| H (×2 casos) | nada durante dos horas | 5,4–5,5 /min | 3,8–4,1 /min | 0,1 s | ≤ 0,5 mmHg |

Dos lecturas se siguen de ahí:

1. **La presión es una sola fuente.** La autoridad de desarrollo la escribe y la sala la muestra: la brecha nunca
   pasa de medio mmHg (es redondeo). Ahí no hay decisión pendiente.
2. **Sin tratar, los dos motores coinciden; al transfundir, se separan.** En el camino H (nada durante dos horas)
   el relleno capilar del núcleo y el de la sala coinciden en 0,1 s y la frecuencia cardíaca en 5 /min. La
   separación la produce el tratamiento: **la sala responde a los glóbulos y el núcleo no**.

Ejemplo concreto, camino A (un litro de salino y dos unidades al minuto 0, luego sólo reevaluación), caso de 57 años:

| Minuto | Presión (una sola fuente) | FC sala | FC modelo | FR sala | FR modelo | Relleno sala | Relleno modelo |
|---|---|---|---|---|---|---|---|
| 15 | 94 | 117 | 124,0 | 22 | 26,0 | 3,9 s | 4,7 s |
| 60 | 93 | 109 | 124,0 | 17 | 26,0 | 2,5 s | 4,8 s |
| 120 | 78 | 113 | 126,7 | 20 | 26,0 | 3,3 s | 5,4 s |

La sala cuenta una historia clínica («respondió a la reanimación y volvió a deteriorarse»); el modelo común, con
la misma presión, cuenta otra («nunca respondió»). **Las dos no pueden ser el mismo paciente.** Ésta es,
exactamente, la incoherencia que la etapa 3B existe para cerrar.

## 3. Las seis decisiones agrupadas

### D1 · Frecuencia cardíaca — *mecanismo común*

**Hoy.** El núcleo ya deriva la frecuencia por minuto (`monitor_rate_bpm`: la frecuencia del ritmo compuesta con
el tono simpático, que lee la deuda de oxígeno y el déficit agudo). Bajo el perfil vivo de GI responde poco: se
mantuvo plana las 120 minutos en 1 de las 20 trayectorias y subió lentamente en las otras. La sala, en cambio,
baja la frecuencia tras los glóbulos y vuelve a subirla cuando el sangrado continúa.

**Consecuencia clínica.** Con el núcleo como fuente, un residente que transfunde correctamente **no vería
taquicardia que ceda**: el signo con el que se juzga la respuesta a la reanimación desaparecería de la pantalla.
Con la sala como fuente, la frecuencia se desacopla de la presión que escribe la autoridad (minuto 120 del camino
A: presión 78 mmHg con frecuencia 113 y bajando desde 124).

**Qué se decide.** Cuál de las dos lecturas es la clínicamente correcta para esta familia **y**, si es la del
núcleo, qué términos de su composición simpática deben estar activos en GI (hoy la compensación de tono y el
barorreflejo del perfil están en 0). No se pide elegir un número: se pide decidir **si la frecuencia debe
responder a los glóbulos y en qué dirección**.

**Qué no se decide aquí.** La magnitud exacta: una vez decidido el mecanismo, la magnitud se propondrá con su
trayectoria completa, nunca como cifra suelta.

### D2 · Frecuencia respiratoria — *mecanismo común*

**Hoy.** El núcleo compone el impulso respiratorio (intrínseco, ácido, hipoxémico). Bajo el perfil vivo de GI la
frecuencia quedó **plana las 120 minutos en 10 de las 20 trayectorias** (24,0 o 26,0 según el caso) y se movió
poco en el resto. La sala la baja tras la reanimación y la sube al deteriorarse (22 → 17 → 20 en el camino A;
27 → 31 en el camino H).

**Consecuencia clínica.** La taquipnea de la hipoperfusión es un signo de alarma precoz. Plana, el modelo no
permite enseñarlo ni evaluarlo; además contradice al lactato cuando éste sube.

**Qué se decide.** Si el impulso ácido debe estar activo en esta familia (es la vía por la que la acidosis de la
hipoperfusión produciría taquipnea), sabiendo que es un mecanismo **común** y que activarlo afecta a toda familia
que acumule deuda de oxígeno, no sólo a GI.

### D3 · Saturación — *mecanismo común*

**Hoy.** La saturación del núcleo quedó **plana las 120 minutos en las 20 trayectorias** (96 % o 97 % según el
caso). Es consistente: el intercambio gaseoso del núcleo depende del agua pulmonar, y la hemorragia digestiva no
la mueve. La sala muestra lo mismo.

**Consecuencia clínica.** Los dos motores coinciden, así que **no hay divergencia que resolver**. La pregunta es
clínica: en una anemia grave con hipoperfusión, ¿debe la saturación de pulso seguir siendo normal? (Clínicamente
suele serlo; lo que cae es el **contenido** y la **entrega** de oxígeno, no la saturación.)

**Qué se decide.** Si la respuesta es «sí, normal», esta decisión se cierra sin trabajo: se declara como
limitación conocida y correcta. Si la respuesta es «debe caer en algún escenario», hace falta un mecanismo nuevo
(por ejemplo, el consumo tisular en bajo gasto), y eso **sí** sería fisiología nueva, no incluida en esta etapa.

### D4 · Consciencia — *mecanismo común, hoy no mecánico*

**Hoy.** Con el perfil vivo de GI (`amendment_2 = None`), el nivel de consciencia del núcleo **no es un mecanismo**:
es el máximo entre el nivel de llegada, una escalera de presión sistólica y una escalera de saturación. Es decir,
reproduce la arquitectura del motor heredado. Con la Enmienda 2 activa, el nivel deriva del estado neurológico
compartido `F` (entrega relativa y carga de colapso), que es lo que el mandato pide.

La superposición de consciencia que la autoridad ya registra por minuto permite verlo: en 7 de las 20
trayectorias el nivel mostrado **cambió mientras el estado neurológico compartido `F` no cambió** (quedó en 0,0);
en 8 trayectorias el nivel de la sala y el del mecanismo compartido discrepan en algún punto de decisión (camino
H del caso de 57 años, minuto 120: la sala dice «Drowsy» y el mecanismo compartido «Obtunded»; camino F,
minuto 75: la sala dice «Alert» y el mecanismo «Unresponsive»).

**Consecuencia clínica.** Hoy la pantalla puede obnubilar a un paciente porque su presión cruzó un umbral, no
porque su cerebro esté mal perfundido; y puede dejarlo alerta con una entrega claramente insuficiente. Ninguna de
las dos cosas es defendible frente a un residente, y el invariante de esta etapa **no** las marca como violación
precisamente porque la consciencia no tiene hoy un mecanismo que proteger: las marca como **divergencia
declarada**.

**Qué se decide.** Si la consciencia de GI pasa a derivarse del mecanismo compartido (Enmienda 2 del núcleo,
hoy **apagada por omisión** y ratificada sólo para experimentos de desarrollo), con sus causas posibles —entrega,
carga de colapso, y en otras familias también fármacos e hipoxemia— y **no exclusivamente la presión arterial**.
La limitación `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` (qué hace la consciencia bajo soporte vasoconstrictor) sigue
abierta y forma parte de esta misma decisión.

**Qué no se decide aquí.** Dar autoridad de consciencia en tiempo de ejecución: eso es un paso posterior y
separado.

### D5 · Perfusión (relleno capilar) — *mecanismo común ya correcto, magnitud por decidir*

**Hoy.** El relleno del núcleo **ya es un mecanismo común y bien planteado**: parte del relleno de llegada y
crece con el déficit de gasto (`crt = crt_llegada + coeficiente × (1 − gasto_relativo)`). No lee ningún umbral de
presión, que es exactamente lo que el mandato pide y lo que el invariante
`perfusion_follows_output_not_pressure` protege. La temperatura de extremidades, cuando exista, debe derivarse de
la misma vía.

**Lo que falla es la magnitud y la respuesta al tratamiento.** El relleno del núcleo corre entre 2,2 y 2,6 s por
encima del de la sala en los seis caminos que transfunden, y **no mejora** tras la reanimación (4,7 → 4,8 → 5,4 s
en el camino A, mientras la sala va 3,9 → 2,5 → 3,3 s). En los caminos sin sangre la diferencia es de 0,1–0,4 s.

**Consecuencia clínica.** Un relleno que empeora mientras la presión mejora enseña lo contrario de lo que se
quiere enseñar. Y un relleno fijo de 5 s en un paciente que la sala muestra reanimado es incompatible con el
resto del cuadro.

**Qué se decide.** El coeficiente por déficit de gasto (hoy un parámetro `CANDIDATE` sin aprobación) **y** si el
gasto relativo del núcleo debe responder a los glóbulos, que es la misma pregunta de D1 vista por otra variable.
Se propondrá con la trayectoria completa delante.

### D6 · Control definitivo de la fuente — *mecanismo propio de la enfermedad*

Ésta es la única de las seis que es un mecanismo de la enfermedad, no común. El mandato pidió **recuperar primero
lo que ya existe y determinar qué falta, sin inventar parámetros**. Esto es lo que hay, verificado hoy en el
código:

**Lo que existe.**

| Pieza | Dónde | Estado |
|---|---|---|
| Procedimiento como proceso logístico (`EndoscopicHemostasis`, con su minuto de término) | `clinical_core/logistics.py` | existe y es genérico |
| Respuesta del módulo de la enfermedad a la hemostasia y al inhibidor de bomba | `clinical_core/modules/gi_haemorrhage.py` | existe: una **fracción** de la tasa no tratada |
| `gi_fraction_after_hemostasis = 0,10` y `gi_fraction_with_ppi = 0,80` | `clinical_core/calibration.py` | **`CANDIDATE`, sin aprobación docente** |
| Registro de que la fuente se controló (`controlled_at`, evento `source_controlled`) | mismo módulo | existe |
| Reglas de elegibilidad de la endoscopia (60 min tras la interconsulta, PAS ≥ 90, Hb ≥ 7,0 **o** transfusión en curso, reintento cada 15 min) | `family_engine.py` (motor **heredado**) | existen **sólo** en el motor heredado |
| Alivio posterior condicional (`recovery_tau_min = 45`, `recovery_min_hemoglobin = 7,0`) | `family_engine.py` | existe **sólo** en el heredado |

**Lo que falta.**

1. **Resangrado: no está representado en ningún motor.** El texto del motor heredado dice «Rebleeding remains
   possible», pero nada lo implementa: una vez controlada, la fuente queda en el 10 % para siempre.
2. **Hemostasia incompleta o fallida: no está representada.** Hay una sola fracción fija; no existe «la
   hemostasia no logró el control» ni grados de control.
3. **Quién decide el minuto del procedimiento.** El núcleo acepta un minuto de término; no tiene reglas de
   elegibilidad propias. Las del heredado **no deben heredarse automáticamente sin revisión clínica** (mandato
   FD-MANDATE-05): fijan umbrales (PAS 90, Hb 7,0) y una espera de 60 minutos que nadie ha revisado como decisión
   clínica.
4. **La recuperación posterior no se puede mostrar hoy**, porque el lactato del núcleo quedó plano en 10 de las 20
   trayectorias: sin un lactato que baje, «se controló la fuente y el paciente mejora» no tiene cómo verse.
5. En la página viva, el control definitivo **es alcanzable** por la interconsulta de gastroenterología y nunca ha
   sido revisado (hallazgo abierto desde `GI_MANAGEMENT_TRACE_V1`). En el piloto, la primera solicitud de control
   definitivo termina el encuentro en la frontera de desarrollo (FD-FINALPILOT-04).

**Propuesta de trayectorias para la revisión docente del control de la fuente.** Seis situaciones, en el orden en
que conviene revisarlas, con lo que cada una exige:

| # | Situación | Qué exige | ¿Se puede construir hoy? |
|---|---|---|---|
| 1 | Sangrado persistente sin control | nada nuevo | **sí**: son los diez caminos ya revisados |
| 2 | Reanimación sin control de la fuente | nada nuevo | **sí**: caminos A–E y J |
| 3 | Hemostasia exitosa | el minuto del procedimiento y la fracción posterior | **sí**, con la fracción `CANDIDATE` 0,10 — **requiere tu decisión** sobre esa fracción y sobre quién fija el minuto |
| 4 | Hemostasia incompleta o fallida | un segundo grado de control | **no**: falta el mecanismo |
| 5 | Resangrado | que la fracción pueda volver a subir, y por qué | **no**: falta el mecanismo |
| 6 | Recuperación posterior | un lactato y una deuda que bajen, y un relleno que mejore | **no con el perfil actual**: depende de D2 y D5 |

No se implementa nada de 4, 5 ni 6 en esta etapa: el mandato pidió explícitamente que no hiciera falta
implementarlo todavía. Lo que se pide decidir ahora es **el orden y el alcance**: si 3 se revisa con la fracción
actual declarada como candidata, y si 4, 5 y 6 entran en la etapa 3B o en una posterior.

## 4. Qué se probó de la coherencia, y qué no

Once invariantes corren sobre cada trayectoria (`development_trajectory.CHECKS`). Diez protegen **mecanismos
comunes**; uno solo (`source_control_is_recorded`) es de la enfermedad.

| Invariante | Qué protege |
|---|---|
| `no_effect_before_its_cause` | el efecto de un tratamiento nunca precede al tratamiento |
| `loss_is_not_undone` | el libro de lo perdido y lo administrado sólo crece |
| `debt_follows_delivery` | la deuda de oxígeno responde a la entrega frente a la demanda, **nunca** a una presión |
| `perfusion_follows_output_not_pressure` | el relleno responde al déficit de gasto, **nunca** a un umbral de presión |
| `haemoglobin_follows_red_cells_and_volume` | la hemoglobina es una concentración: suben los glóbulos o cae el volumen |
| `consciousness_follows_a_mechanism` | la consciencia responde a su propio motor, no a la lectura del minuto |
| `one_source_for_each_variable` | una variable que la autoridad escribe se lee igual en los dos lados |
| `cross_engine_divergence` | cuánto se separan los dos motores donde ninguno es dueño |
| `common_variables_respond` | un mecanismo compartido que nunca se mueve se **declara**, no se esconde |
| `no_arrest_is_invented` | el pulso se pierde sólo donde el ritmo lo perdió |
| `source_control_is_recorded` | una fuente controlada no vuelve a estar descontrolada sin razón |

**Resultado: 0 violaciones en las 20 trayectorias.** Lo que sí aparece son 60 divergencias entre motores
(`cross_engine_divergence`), 7 divergencias de consciencia sin mecanismo (`consciousness_follows_a_mechanism`)
y 41 limitaciones declaradas (las variables comunes inertes de D1 a D3).

**Los invariantes no imponen una presentación clínica.** Está probado con sondas: una presión de 70 mmHg con el
sensorio claro es coherente, y una presión de 120 mmHg con relleno de 4,5 s también, porque ninguna de las dos
rompe un mecanismo (`test_phase3_gi_stage3b.py::test_b9`). Cada invariante **muerde** cuando el mecanismo sí se
rompe: los ocho que pueden declarar violación tienen cada uno su sonda, con el caso que sí es coherente al lado;
los tres restantes (divergencia entre motores, consciencia sin mecanismo y mecanismo común inerte) quedan
ejercidos por las veinte trayectorias reales.

**Lo que no se probó.** Ninguna persona docente ha revisado todavía estas veinte trayectorias: la pantalla de
revisión está construida y verificada, la **revisión humana no se hizo**. Tampoco hay validación clínica, ni
aprobación de producción, ni despliegue a residentes.

**Por qué el registro es un sucesor.** La primera representación del conjunto
(`PHASE3_GI_STAGE_3B_REVIEW_SET.json`) se publicó y **sigue donde está, byte por byte**: un registro generado no se
edita en el sitio (FD-RECORD-01 a 04). El sucesor se generó el mismo día, **antes de cualquier revisión humana**,
porque en la primera el cargador de la revisión iba a buscar la categoría propuesta al constructor en el momento de
dibujar la página, y por ahí la aplicación alcanzaba el núcleo común por un camino que **no** es ninguno de sus dos
cruces declarados —lo detectó el guardia de aislamiento de la sombra—. El sucesor lleva la categoría en su propia
auditoría y nombra al registro al que sucede con el digesto de ese archivo. De las veinte trayectorias no cambió nada
más.

**Revisión adversarial independiente de este cambio.** Una revisión de sólo lectura halló trece conductas. Se
repararon, con una prueba cada una, las materiales: (1) la marca de «este minuto se comparó contra el motor
heredado» leía un campo con otro nombre y quedaba siempre en falso dentro del digesto de la trayectoria; (2) la
limitación que se muestra a la persona revisora afirmaba que la frecuencia cardíaca, la frecuencia respiratoria y
la saturación «no se mueven en absoluto», cuando la medición del propio registro dice que la frecuencia cardíaca se
mueve en 19 de 20 y que la inerte en las 20 es la saturación —habría sesgado justamente la pregunta nueva Q7—;
(3) el invariante del control de la fuente compartía un solo registro entre módulos de enfermedad y habría
denunciado a un segundo módulo nunca controlado con el minuto del primero; (4) dos documentos citaban el digesto de
una generación anterior; (5) la declaración del registro decía «un» caso y son dos; (6) la pantalla final, la única
que muestra las limitaciones y las categorías propuestas, era la única que ninguna prueba escaneaba; (7) la presión
media no la comprobaba ningún invariante; (8) un ritmo ausente se trataba como ritmo sinusal; (9) el resumen
mezclaba nombres de variable con nombres de invariante; (10) un invariante que no pudiera ejecutarse quedaba
declarado como limitación y la trayectoria seguía contándose coherente; (11) la guardia del cargador sólo exigía
las series de presión; (12) la tabla de consciencia se guardaba con 120 filas, 112 de ellas vacías en la columna de
la sala. Lo demás era una referencia a un archivo con el nombre cambiado, también corregida.

## 5. Lo que este paquete NO pide ni hace

- No amplía la autoridad del núcleo común (`COMMON_CORE_RUNTIME_AUTHORITY = False`).
- No cambia `clinical_core/`, el lector, las concesiones ni las instantáneas.
- No elige, cambia ni calibra ningún parámetro.
- No reabre la calibración de presión de GI ni la del tono, ambas cerradas para desarrollo.
- No inicia el piloto, no despliega para residentes y no altera registros certificados.
- No pide aprobar magnitudes aisladas: cada magnitud llegará con su trayectoria completa.

## 6. Propuesta para seguir hacia la autoridad completa de desarrollo de GI

En este orden, porque cada paso depende del anterior:

1. **Revisión docente de las veinte trayectorias** en la pantalla ya construida (modo «Whole-picture review (GI,
   stage 3B)»), con la primera impresión ciega y las limitaciones sólo al final. Es lo único que hace falta para
   que D1 a D5 dejen de ser preguntas abiertas.
2. **Decidir D1, D2 y D5 juntas**, porque son el mismo mecanismo visto tres veces: si el gasto y la composición
   simpática del núcleo responden a los glóbulos. Decidirlas por separado volvería al patrón de un ciclo por
   variable que el mandato descartó.
3. **Decidir D3 y D4**: D3 probablemente se cierra declarándola correcta; D4 es la decisión de encender el
   mecanismo común de consciencia para GI.
4. **Con eso, proponer la ampliación de la autoridad de desarrollo de GI** de la presión sola a la frecuencia
   cardíaca, la frecuencia respiratoria, el relleno capilar y la consciencia, con una concesión nueva y
   versionada, sólo en desarrollo, sólo en los dos casos de GI, igual que se hizo con la presión y con la
   norepinefrina.
5. **Decidir D6 (control de la fuente)** y, según su alcance, abrir o no el mecanismo de resangrado y de
   hemostasia incompleta.
6. **Cerrar la etapa 3B** con el criterio de FD-MANDATE-12: fuente de autoridad inequívoca por variable, sin
   contradicciones entre motores en lo que el residente ve, y limitaciones declaradas.

El Management Trace determinista sin IA (FD-MANDATE-06) es independiente de estas decisiones y puede avanzar en
paralelo.
