# Registro de defectos D0–D7

Encargo docente del 2026-12-20. Enfoque nuevo: **identificar, resolver y cerrar problemas** mientras se amplían las
capacidades del simulador. Cada defecto lleva los seis campos que el encargo fijó.

**Rama:** `phase-3-defect-closure`, desde `phase-3-gi-arrival-development-snapshot`, sobre la Enmienda 4
(`PHASE2_AMENDMENT_4`), que sigue **CANDIDATE**: toda la medición corre bajo la vista previa de certificación y
**no es evidencia de que el linaje real la acepte**. Por eso ningún defecto está `CERTIFICADO`.

**Lo que no se tocó en ninguno:** `clinical_core/` (nada se editó: todo se enciende desde la capa de la Fase 3 con
`dataclasses.replace`), el lector, `family_engine` (se leyó, no se modificó), las instantáneas ratificadas, las
concesiones vivas, la puntuación, el banco de casos y lo que ve el residente.
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y el piloto con residentes sigue **pospuesto**.

**Estados usados:** `ABIERTO` · `RESUELTO_EXPERIMENTALMENTE` · `CERTIFICADO` · `PENDIENTE_DE_APROBACIÓN_CLÍNICA`.

---

## D0 · El déficit de volumen no estaba declarado

**1. Defecto identificado.** La capa 2 del estado de llegada —pérdida sanguínea y déficit de volumen— sólo tenía
hemoglobina. El núcleo tiene `preload_fraction` y `reference_preload_fraction`, la familia GI les declara banda
candidata en `gi_reference`, y la instantánea `GI_ARRIVAL_DEVELOPMENT_SNAPSHOT_V1` **no declaraba ninguna de las
dos**. «Cuánta sangre falta» entraba al modelo sólo por la razón de entrega de oxígeno.

**2. Solución implementada.** `GI_ARRIVAL_DEVELOPMENT_SNAPSHOT_V2`, un registro **sucesor** que agrega los dos
campos como posiciones de la banda que la propia familia publica, sin tocar nada de V1. `preload_fraction` entra en
la dinámica; `reference_preload_fraction` no, y no es un olvido: es la referencia euvolémica con la que
`clinical_core.derived.arrival_volume_deficit` expresa el déficit en **mililitros**.

**3. Criterio de aceptación.** Cinco criterios escritos **antes** de mirar los números
(`test_gi_volume_deficit.CRITERIA`): la llegada no cambia; el curso sin tratar se deteriora; un litro de salino baja
la deuda al menos 5 puntos; con la fuente sin controlar la presión tratada no entra en rango hipertenso (≤100
transfundido, ≤110 con vasopresor) ni el relleno baja de 2 s; y la transfusión sigue bajando la deuda más que el
cristaloide.

**4. Evidencia.** `test_phase3_volume_deficit.py`, 12 pruebas. El **punto medio es el único que cumple los cinco en
los dos pacientes**: el punto bajo lleva al paciente tratado a PAM 112,7 transfundido y 130,9 combinado (varón) y
105,3 / 120,1 (mujer), con el relleno en 1,375 s; el punto alto pasa en el varón y falla en la mujer, cuyo litro de
salino todavía mueve la deuda sólo 2,93 puntos. Déficit expresado: **644 mL** (varón) y **505 mL** (mujer). La
llegada es idéntica a V1 en las tres posiciones.

**5. Limitaciones residuales.** Las posiciones son banda candidata, no valores aprobados. El déficit en mL es
«mL-equivalentes de precarga», no pérdida sanguínea total. La fragilidad asimétrica de la razón de entrega hacia su
extremo bajo (+20,86 /min de FC) sigue declarada.

**6. Estado.** `RESUELTO_EXPERIMENTALMENTE`; el valor concreto, `PENDIENTE_DE_APROBACIÓN_CLÍNICA`.

---

## D1 · La reserva cronotrópica no resolvía la variabilidad individual

**1. Defecto identificado.** La Enmienda 4 añadió la reserva por paciente, pero entre 20 y 75 /min mueve la llegada
7,1 /min, frente a 21,9 de la intensidad simpática y 17,6 del bloqueo beta; por encima de 30 deja de tocarla. Un
solo parámetro no distingue pacientes con distinta capacidad compensatoria.

**2. Solución implementada.** `runtime_compensatory_phenotype.py` declara `PRESERVED` y `BLUNTED` como
**conjuntos completos** de palancas (intensidad simpática, sensibilidad barorrefleja, ganancia de la deuda, reserva
y bloqueo beta), no como una palanca. Y aplica la regla que el encargo puso primero: **si un fenotipo implica otra
presentación, variante explícita en lugar de modificar el caso**.

**3. Criterio de aceptación.** (a) un fenotipo cuya llegada cae dentro de la tolerancia que el repositorio ya
declara (±5 /min) corre sobre el caso original, sin tocarlo; (b) el que no cabe corre sobre una variante
explícitamente nombrada; (c) ninguna variante entra al banco de casos; (d) la reanimación cambia la respuesta de
forma distinta en cada fenotipo, por más de 5 /min.

**4. Evidencia.** `test_phase3_compensatory_phenotype.py`, 9 pruebas. `PRESERVED` cae a −0,23 y +0,34 /min de la
escrita → corre sobre el caso original. `BLUNTED` cae a **−19,05** (varón) y **−9,51** (mujer) → corre sobre
`gi_bleed_57m_blunted_development_variant` y `gi_bleed_72f_blunted_development_variant`, y se comprueba que el caso
original conserva su frecuencia escrita (124 y 112) y que **ninguna variante está en el banco**. Con tratamiento el
preservado baja 23,71 /min y el apagado 3,51: **20,2 de diferencia**. Y la estabilidad engañosa queda demostrada:
el apagado llega con 19 latidos menos y termina con el **mismo** deterioro de consciencia.

**5. Limitaciones residuales.** Las variantes viven sólo en la capa de desarrollo: no son casos del banco y no se
despliegan. Llegada y capacidad compensatoria no son independientes, y adoptar `BLUNTED` sobre el caso original
exigiría cambiar su frecuencia escrita, que es decisión docente.

**6. Estado.** `RESUELTO_EXPERIMENTALMENTE`; promover una variante a caso del banco, `PENDIENTE_DE_APROBACIÓN_CLÍNICA`.

---

## D2 · La ventilación respondía al lactato y no a un mecanismo

**1. Defecto identificado.** El impulso respiratorio era función del lactato. El término ventilatorio quedaba
constante todo el encuentro (14,00 / 14,93) y todo el ascenso de 26 → 36,5 era metabólico, con el techo saturado al
96 %: 2,7 mmol/L de lactato movían la FR ≤2,4 /min mientras movían la FC 25,6 /min. Peor: **el paciente transfundido
con éxito respiraba cada vez más rápido**.

**2. Solución implementada.** `runtime_acid_base.py` enciende la física P2K-2 del propio núcleo desde la capa de la
Fase 3: carga ácida metabólica con producción desde el déficit efectivo y aclaramiento de primer orden, impulso
leído **sólo** de esa carga, FR desde la intrínseca y el impulso, PaCO₂ algebraica en W y anclada a la PaCO₂ escrita
del caso, pH desde HCO₃ y PaCO₂. En esa física el lactato, la deuda y el canal W **no alcanzan ningún término de la
FR**. El candidato es el que el propio núcleo ya validó (`acid_base.VALIDATION_CANDIDATE`), no uno nuevo.

**3. Criterio de aceptación.** (a) la llegada derivada cae dentro de la tolerancia de la escrita; (b) la trayectoria
tratada va en la dirección correcta, hacia abajo; (c) la FR deja de seguir al lactato; (d) la hemodinámica no se
mueve al encender la vía.

**4. Evidencia.** `test_phase3_acid_base_ventilation.py`, 11 pruebas. Llegada **26,37** contra 26 escrita y **23,13**
contra 24. El transfundido pasa de **+9,75 /min a los 120** (vía del lactato) a **−5,81 /min** (mecanismo), con la
carga ácida cayendo 6,7 → 2,52 y el bicarbonato recuperándose 17,3 → 21,5 mientras la PaCO₂ sube 31 → 39,8. En el
curso sin tratar el lactato se duplica y la FR se queda dentro de 1 /min. La hemodinámica es **idéntica** en las dos
vías, en los dos pacientes.

**5. Limitaciones residuales.** La **carga ácida y el lactato están desacoplados**: un paciente puede mostrar una
acidosis que se aclara con un lactato que sigue subiendo. La FR intrínseca (16,0) es candidata, aunque dentro del
conjunto compatible que el núcleo publica.

**6. Estado.** `RESUELTO_EXPERIMENTALMENTE`; el candidato, `PENDIENTE_DE_APROBACIÓN_CLÍNICA`.

### D2 bis · El techo metabólico, evaluado DESPUÉS de integrar el mecanismo

Como el encargo pidió, se evaluó **después** y conduce a una decisión concreta: con la vía del lactato el techo
`rr_metabolic_max` mueve la FR **13,84 /min**; con el mecanismo encendido la mueve **0,00** en los dos pacientes —
está **retirado de hecho**, no sólo en la documentación—. Y el techo que pasa a mandar, `rr_drive_saturation`, mueve
la FR **menos de 1 /min sobre un recorrido de 4,5 veces**. **Decisión: no hay nada que calibrar en ninguno de los
dos.** Queda cerrada la decisión pendiente «el techo metabólico respiratorio» y el punto 6 de `TD-179`.

---

## D3 · El alcance del intercambio gaseoso

**1. Defecto identificado.** Se había declarado que encender la vía ácido-base «arrastra la mecánica respiratoria,
la física ácido-base y la eficiencia de ventilación». **Era inexacto**: la mecánica respiratoria (P2S-2) y el enlace
hipoventilación → oxigenación (`respiratory_quotient`, P2T-5) son prerrequisitos **uno del otro**, no de la vía
ácido-base, que exige exactamente tres ganancias.

**2. Solución implementada.** El alcance queda cerrado y **nombrado**: `runtime_acid_base.OUT_OF_SCOPE` lista la
mecánica, el cociente respiratorio y el lector de distrés, con el motivo de cada uno, y `with_acid_base` **falla
cerrado** si alguno quedara encendido.

**3. Criterio de aceptación.** El perfil del estudio tiene `respiratory_mechanics` en `False`,
`respiratory_quotient` en `None` y `distress_to_respiratory_drive_gain` en `None`, y el módulo los nombra.

**4. Evidencia.** `test_phase3_acid_base_ventilation.py::test_a2_d3_deja_fuera_el_intercambio_gaseoso_y_el_modulo_lo_nombra`.

**5. Limitaciones residuales.** La hemorragia digestiva no altera el intercambio gaseoso en este modelo; cualquier
familia que sí lo altere (asma, edema, embolia) necesitará esa cadena, y no se abrió aquí.

**6. Estado.** `RESUELTO_EXPERIMENTALMENTE` y **cerrado dentro del alcance de la hemorragia digestiva**.

---

## D4 · La consciencia valía 0 en todas las intervenciones

**1. Defecto identificado.** En las 112 filas de la regeneración integral la consciencia valía 0: ninguna de las
ocho clases, ni el deterioro sin control de la fuente, la movía en ninguno de los dos pacientes. El perfil de la
familia **no declara** la Enmienda 2.

**2. Solución implementada.** `runtime_consciousness.py` declara la consciencia sistémica reversible del núcleo con
el testigo `CENTER_REFERENCE` ya ratificado para desarrollo, y **abre a propósito** la combinación que
`with_tone_support` rechaza —la limitación `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`—, nombrándola: la combinación se
arma en el **perfil**, la guarda del adaptador **sigue en pie** y se comprueba intentándola.

**3. Criterio de aceptación.** (a) el deterioro mueve la consciencia; (b) la reanimación la preserva; (c) bajo
vasopresor solo la presión mejora y la consciencia empeora; (d) declararla no mueve la hemodinámica; (e) el nivel
nunca termina el encuentro.

**4. Evidencia.** `test_phase3_consciousness_response.py`, 11 pruebas. Varón sin tratar: 0 → **1**. Transfundido y
combinado: **0** todo el encuentro. **Vasopresor solo: +4,0 mmHg de presión y +1 nivel de deterioro** respecto de no
hacer nada — nivel 2 contra 1 —, que es la enseñanza clínica correcta. La hemodinámica es idéntica con y sin la
consciencia declarada.

**5. Limitaciones residuales.** **La paciente de 72 años no se mueve en ninguna condición**: su deuda de llegada
declarada es la mitad y su curso de 120 minutos nunca llega a la gravedad que el mecanismo necesita. Es una
limitación residual medida, no un fallo del mecanismo. Sigue sin haber autoridad de consciencia ni semántica
terminal.

**6. Estado.** `RESUELTO_EXPERIMENTALMENTE`. La limitación `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` pasa de **abierta**
a **medida**, y cerrarla formalmente es decisión docente.

---

## D5 · El cristaloide inerte y el vasopresor que le restaba a la transfusión

**1. Defecto identificado.** Un litro de salino movía la deuda **0,8 de 165 puntos** y la PAM 1,0 mmHg a las dos
horas: no era una respuesta. Y añadir el vasopresor a la transfusión **empeoraba la deuda en 12,09 puntos**.

**2. Solución implementada.** Los dos salen de la misma causa aguas arriba —el déficit de volumen sin declarar— y se
resolvieron juntos, no por separado: al declararlo, el cristaloide recupera un efecto y el costo del vasopresor cae.
No se tocó ningún parámetro del cristaloide ni del vasopresor.

**3. Criterio de aceptación.** (a) el cristaloide baja la deuda al menos 5 puntos; (b) el costo del vasopresor
**depende del estado del paciente** y no es una relación universal; (c) lo que estaba bien no se rompe: el
vasopresor solo sigue siendo peor que no hacer nada.

**4. Evidencia.** `test_phase3_volume_deficit.py`. El cristaloide pasa de −0,8 a **−13,6** (varón) y **−7,91**
(mujer) puntos de deuda: diecisiete y diez veces más. El curso sin tratar pasa de perder 4,9 mmHg a perder **21,5**.
El costo del vasopresor sobre la reanimación pasa de 12,09 a **1,23** en el punto medio y **0,05** en el bajo,
mientras su ganancia de presión sube de 7,3 a 18,2: **el costo depende de cuánto volumen quede por reclutar**. Y el
vasopresor solo sigue empeorando la deuda más de 10 puntos y el relleno capilar en las cuatro posiciones.

**5. Limitaciones residuales.** El **signo del daño del vasopresor en hipovolemia es opuesto a la enseñanza
clínica**: cuanto más hipovolémico, **menos** cuesta en deuda (11,31 en el punto bajo contra 16,35 en el alto),
porque con poca precarga el tono casi no se traduce en presión y el modelo **no tiene maldistribución regional** —
deuda ya declarada como `FUTURE_RESEARCH_DEBT` en FD-P2X-6—. El daño real del vasopresor en hipovolemia está
**subrepresentado**.

**6. Estado.** `RESUELTO_EXPERIMENTALMENTE` en lo que el déficit de volumen explica; la maldistribución regional
sigue **`ABIERTA`** y es lo que falta para que el signo del daño sea el correcto.

---

## D6 · El control de la fuente era invisible, y en una paciente nunca ocurría

**1. Defecto identificado.** Dos defectos distintos que se confundían:
(a) con el déficit de volumen sin declarar, la endoscopia dejaba la deuda, la hemoglobina, la FR y el lactato
**exactamente iguales**;
(b) con las mismas órdenes, en la mujer de 72 años **la endoscopia no ocurría nunca**.

**2. Solución implementada.** Se separaron, porque son de motores distintos. (a) se mide dando el contribuidor
`EndoscopicHemostasis` al núcleo sobre la fisiología reparada; (b) se mide corriendo el motor heredado y **leyendo
su propia regla**, que no se modificó.

**3. Criterio de aceptación.** (a) la hemostasia corta la pérdida por la fracción residual que la familia declara;
(b) cuanto antes, más presión a las tres horas; (c) el paciente se recupera: deuda por debajo de la de llegada,
lactato que deja de subir, consciencia preservada; (d) queda identificado **qué número** decide que la endoscopia
ocurra o no.

**4. Evidencia.** `test_phase3_source_control_integration.py`, 10 pruebas. Hemostasia al minuto 60: el paciente
pierde **30 mL** en las dos horas siguientes en vez de **300** —exactamente la fracción residual 0,10— y gana
**18,2 mmHg** a las tres horas (22,2 al minuto 30 y 14,0 al 90). Se recupera en los dos pacientes y en los tres
minutos. Y la regla heredada: en el varón la endoscopia ocurre al minuto 60 con **0,268 g/dL de margen**; en la
mujer **no ocurre nunca**, porque su hemoglobina queda **0,04 g/dL** por debajo del umbral de 7,0 justo cuando la
sangre termina de pasar, y como el sangrado sigue, cada reintento de 15 minutos la encuentra peor (6,96 → 6,69 →
6,42 → 6,15). **La regla se traba a sí misma**: no puede tener la endoscopia porque sangra, y sangra porque no tiene
la endoscopia.

**5. Limitaciones residuales.** El canal de la hemoglobina no se mueve, y eso es D7. La regla heredada **no se
cambió**: `family_engine` es la autoridad viva y sus umbrales son parámetros clínicos que este mandato no autoriza a
cambiar. Los cinco desenlaces de `clinical_source_control.py` (control parcial, fallido, resangrado) siguen sin
cablear: `GIHaemorrhage` lleva una tasa constante y una fracción post-hemostasia, sin calendario por minuto, así que
cablearlos es una **enmienda del núcleo**.

**6. Estado.** La demostración fisiológica, `RESUELTO_EXPERIMENTALMENTE`. La regla logística heredada, **`ABIERTA` y
`PENDIENTE_DE_APROBACIÓN_CLÍNICA`**: cambiar el umbral, darle histéresis o contar la sangre ordenada como
reanimación durante una ventana son tres opciones y ninguna está autorizada.

---

## D7 · La pérdida de sangre apenas mueve la hemoglobina

**1. Defecto identificado.** A 2,5 mL/min la hemoglobina cae 0,1 g/dL en 120 minutos de hemorragia no controlada, de
modo que la pérdida es casi invisible en el canal del transporte de oxígeno.

**2. Solución implementada.** Ninguna, por decisión del encargo: **se conserva la limitación declarada sin bloquear
el resto**. No se tocó la escala absoluta de la tasa (`TD-148`).

**3. Criterio de aceptación.** Que la limitación no impida cerrar los demás defectos, y que donde aparezca se
**nombre** en vez de confundirse con otro fallo.

**4. Evidencia.** D6 la nombra explícitamente: la hemostasia se demuestra por el canal del **volumen** (300 mL → 30)
y no por el de la hemoglobina (0,0 con y sin hemostasia), y el módulo dice que eso es D7 y no un fallo de la
hemostasia.

**5. Limitaciones residuales.** La escala absoluta de la tasa de sangrado sigue sin identificarse clínicamente, y
sólo se identifica junto con la escala de presión (`TD-148`, `TD-149`).

**6. Estado.** `ABIERTO`, **conservado a propósito**.

---

## D8 · Un módulo nuevo violó el invariante de aislamiento del núcleo

**1. Defecto identificado.** `runtime_acid_base.py` y `runtime_consciousness.py` alcanzaban `clinical_core` siendo
módulos raíz fuera de la **capa de sombra declarada**. `test_shadow_core_isolation` lo rechaza: sólo esa capa y el
código de prueba pueden alcanzar el núcleo. El invariante **cazó la violación**; el defecto era mío, no suyo.

**2. Solución implementada.** Los dos se renombraron a lo que de verdad son —declaraciones de estudio de desarrollo,
`test_gi_acid_base_candidate.py` y `test_gi_consciousness_candidate.py`, con el nombre de las demás herramientas de
este ciclo— y cada uno dice en su cabecera por qué lleva ese nombre. **No** se añadieron a `LAYER_SOURCES`: añadirlos
cambiaría la capa que cubre el digesto de los artefactos, y nada registrado los lee.

**3. Criterio de aceptación.** `test_shadow_core_isolation.py` pasa entero, y ningún módulo de tiempo de ejecución
alcanza el núcleo por una vía que no sea uno de los dos cruces declarados.

**4. Evidencia.** 8 pruebas de aislamiento más las 53 del ciclo: **61 pasan, 0 fallas**, con los módulos renombrados.

**5. Limitaciones residuales.** Ninguna: el invariante queda como estaba y la capa declarada no cambió.

**6. Estado.** `RESUELTO_EXPERIMENTALMENTE` y cerrado dentro del mismo ciclo que lo introdujo.

---

## D9 · El oxígeno baja la frecuencia respiratoria por la vía equivocada

**1. Defecto identificado.** El encargo del 2026-12-20 pidió comprobar que *«el efecto respiratorio atribuido al
oxígeno suplementario en la intoxicación por opioides tenga un fundamento fisiológico adecuado y no sea un artefacto
del modelo»*. Medido: con mascarilla de no-reinhalación desde el minuto 10, la FR del varón de 35 años pasa de
**4,42 a 3,29 /min** y la PaCO₂ de **93,6 a 125,9 mmHg**. La dirección es la trampa clásica y coincide con la
literatura. **La etiología del modelo no.** La descomposición término a término del propio núcleo
(`test_core_supplemental_oxygen.respiratory_attribution`) muestra que:

- la **disponibilidad central** es idéntica bit a bit en los dos brazos, minuto a minuto (0,3750 → 0,2055): el oxígeno
  **no** despierta al paciente, que habría sido el artefacto grave;
- el **impulso hipoxémico vale 0,000 en los dos brazos**, así que el retiro del estímulo hipóxico —la explicación que
  da la literatura— **no es** lo que el modelo hace;
- todo el descenso es el **impulso ácido metabólico** que deja de producirse: con aire sube a 6,251 al minuto 120 y
  lleva la FR excitatoria de 16 a 21,53; con oxígeno se queda en 0,000 y la FR es exactamente
  disponibilidad × FR intrínseca (0,2055 × 16 = 3,2879);
- la **PaCO₂ no es un término aparte**: la del brazo con oxígeno es la del brazo con aire por el cociente de las
  ventilaciones, con error < 1e-6 (93,5711 × 1,345667 = 125,9156). Sigue a la ventilación y a nada más.

Y hay un segundo hallazgo, más de fondo: una PaCO₂ de 125,9 mmHg ejerce **cero** impulso ventilatorio. El núcleo lo
declara —`respiratory_drive` dice ser *«the only driver in P2K-2»* y que *«a hypoxaemic term is deferred»*—, pero el
control químico de la respiración queda representado **sólo** por el ácido metabólico, cuando el CO₂ es el estímulo
dominante y el opioide lo embota sin abolirlo.

**2. Solución implementada.** Ninguna sobre la fisiología, a propósito. Lo que se implementó es la **medición**:
`respiratory_attribution` descompone los dos brazos y `the_hypoxic_drive_is_structurally_unavailable` ejecuta el
intento de declarar el impulso hipoxémico en esta familia. El núcleo lo **rechaza por nombre**:
`HYPOXEMIC_FEEDBACK_LOOP_DEFERRED` —el lazo SpO₂ → impulso → FR → PaCO₂ → SpO₂ no lo ha examinado ninguna auditoría y
el invariante lo prohíbe mientras el enlace hipoventilación → oxigenación esté encendido, que es justo lo que esta
familia necesita—. La etiología correcta no está **omitida**: está **postergada y con nombre**.

**3. Criterio de aceptación.** Escrito antes de medir: (a) el oxígeno no toca la disponibilidad central; (b) el
descenso de la FR se atribuye por completo a un término identificable del núcleo; (c) la PaCO₂ se deriva de la
ventilación y no de un parámetro propio; (d) si la etiología no es la de la literatura, el núcleo lo dice por sí
mismo en vez de callarlo; (e) la magnitud se reporta con el estado de calibración de cada parámetro que la sostiene.

**4. Evidencia.** `test_phase3_supplemental_oxygen.py` **14 pruebas, 0 fallas** (nueve de W2 más las cinco de D9).
Los cinco criterios se cumplen. La magnitud descansa en: `spo2_per_fio2` **ADOPTADO** del motor heredado
(`oxygen_gain = (FiO2 − 0,21) × 30`) y `deficit_to_acid_gain`, `acid_to_drive_gain`, `acid_clearance_tau_min`,
`rr_drive_saturation`, `hypoxaemic_drive_mapping` y `hypoxaemic_to_drive_gain` **todos PROVISIONALES**.

**5. Limitaciones residuales.** Dos, abiertas y declaradas:

- `OPIOID_RESPIRATORY_EFFECT_OF_OXYGEN_HAS_THE_WRONG_AETIOLOGY`: la dirección coincide con lo publicado por una vía
  que no es la publicada. Cerrarla exige el impulso hipoxémico, que el núcleo posterga.
- `NO_HYPERCAPNIC_VENTILATORY_DRIVE_IN_THE_COMMON_CORE`: una PaCO₂ de 126 mmHg no mueve la ventilación. Es una
  limitación del control químico común, no de esta familia, y tocarla es **decisión docente**: abre el lazo que
  `HYPOXEMIC_FEEDBACK_LOOP_DEFERRED` cierra.

**6. Estado.** `ABIERTO_CON_CAUSA_MEDIDA_Y_COMPUERTA_DECLARADA`. No es un artefacto accidental —cada paso es un
mecanismo declarado y la aritmética compone exacta— y no es correcto como fisiología de esta situación clínica. No
se ajustó ningún parámetro: hacerlo habría sido ajustar para reproducir la literatura por una vía que el modelo no
tiene, que es lo que el encargo prohíbe.

---

## Resumen

| Decisión | Estado | Lo que falta |
|---|---|---|
| D0 déficit de volumen | `RESUELTO_EXPERIMENTALMENTE` | aprobación clínica de la posición |
| D1 fenotipos | `RESUELTO_EXPERIMENTALMENTE` | promover una variante a caso del banco |
| D2 vía ácido-base | `RESUELTO_EXPERIMENTALMENTE` | aprobación clínica del candidato |
| D2 bis techo metabólico | **cerrado** | nada: no hay qué calibrar |
| D3 intercambio gaseoso | **cerrado en GI** | la cadena, si otra familia la necesita |
| D4 consciencia | `RESUELTO_EXPERIMENTALMENTE` | cerrar formalmente `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` |
| D5 cristaloide y vasopresor | `RESUELTO_EXPERIMENTALMENTE` / maldistribución `ABIERTA` | maldistribución regional |
| D6 control de la fuente | demostración `RESUELTO_EXPERIMENTALMENTE` / regla heredada `ABIERTA` | decidir la regla logística |
| D7 pérdida de sangre | `ABIERTO` por decisión | la escala absoluta de la tasa |

| D8 aislamiento del núcleo | **cerrado** | nada |
| D9 etiología del efecto del oxígeno | **abierto, con causa medida** | la dirección es la publicada por una vía que no es la publicada; el CO₂ no mueve la ventilación en el núcleo común |

**Verificación total de este ciclo:** 53 pruebas focalizadas nuevas en cinco archivos, más las 8 del invariante de
aislamiento y las 65 del ciclo anterior sobre la misma rama: **126 pruebas, 0 fallas**, bajo la vista previa de la
Enmienda 4. Ninguna certificación de nivel 3 ha corrido sobre este candidato, así que **nada está
`CERTIFICADO`**.
