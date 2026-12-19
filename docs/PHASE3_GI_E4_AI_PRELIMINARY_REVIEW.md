# E4 · Revisión preliminar de las veinte trayectorias (análisis de IA, **no** una revisión docente)

**Fecha:** 2026-12-19 · **Conjunto revisado:** `docs/revision/PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json`
(`GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_2`) · **Decisiones:** FD-E4-09 a FD-E4-20.

> **Qué es y qué no es.** Es el análisis que pediste: una lectura de las veinte trayectorias como pacientes
> completos, primero a ciegas y después con las diferencias entre motores, contrastada con literatura. **No es una
> revisión docente.** No se registró en el almacén de la *Faculty Trajectory Review*, no cuenta para la retención del
> vigésimo envío, no produce veredictos `ACCEPT`/`RECALIBRATE` y no sustituye tu lectura. La evidencia de la revisión
> humana sigue siendo **cero trayectorias revisadas**. Donde este documento dice «recomendado» quiere decir
> *recomendado a ti para que decidas*, no decidido.
>
> Cada afirmación lleva su clase: **[MEDIDO]** sobre el conjunto o sobre el núcleo, **[PUBLICADO]** de literatura
> clínica, **[INFERENCIA]** mía a partir de lo anterior, **[MODELADO]** una decisión de modelado del repositorio.

---

## 0. Resumen en cinco líneas

1. La **presión** es coherente, con dosis-respuesta ordenada y erosión correcta mientras el sangrado sigue. No se
   reabre.
2. **Cuatro de las cinco variables no se mueven por una sola causa, y no es un coeficiente:** los dos casos de GI
   **no declaran ninguna severidad de llegada**, así que la deuda de oxígeno compartida vale cero todo el encuentro
   y los mecanismos que la leen no tienen de dónde moverse.
3. **La sala no es la referencia.** El motor heredado normaliza de más: muestra FR 17 y relleno 2,5 s en un paciente
   que sigue sangrando. Donde los dos motores difieren, la respuesta clínica está **entre** ellos, no en la sala.
4. **El relleno capilar es el acierto del núcleo** y hay que protegerlo: es la única variable con mecanismo de dos
   lados, y empeora con noradrenalina mientras la presión sube. Eso es «presión no es perfusión» funcionando.
5. **Un defecto de integridad del conjunto se halló y se reparó antes de tu revisión** (cuatro trayectorias
   prometían un vasopresor que nunca se dio): FD-E4-05 a FD-E4-08.

---

## 1. Primera lectura, a ciegas (sólo el paciente del modelo de desarrollo)

Leí las veinte como pacientes, sin mirar la sala ni la mecánica: contexto, llegada, qué se hizo, y las ocho
variables sobre un solo reloj.

### 1.1 La llegada

| | 57 años, varón | 72 años, mujer |
|---|---|---|
| Presión | 88/54 (PAM 65) | 98/62 (PAM 74) |
| FC · FR · SpO₂ | 124 · 26 · 97 % | 112 · 24 · 96 % |
| Relleno · Hb · lactato | 5,0 s · 6,7 g/dL · 4,4 mmol/L | 4,0 s · 6,4 g/dL · 3,4 mmol/L |
| Consciencia | Alerta | Alerta |

**[INFERENCIA]** Las dos llegadas son internamente coherentes y clínicamente reconocibles: hemorragia digestiva alta
con anemia grave, hipoperfusión periférica e hiperlactatemia, el varón en shock de clase III y la mujer en el límite
clase II–III. Que ambos estén alerta con esas cifras es correcto: **[PUBLICADO]** la alteración del sensorio en
hemorragia aparece tarde y la autorregulación cerebral sostiene el flujo hasta PAM en torno a 60 mmHg en los datos
clásicos (rango humano estimado muy amplio, 40–90 mmHg).

### 1.2 Lo que hace la presión (lo que está bien)

**[MEDIDO]** Leída **contra su propio contrafactual sin tratar** —que es como hay que leerla con un sangrado
activo— la respuesta es correcta en dirección, magnitud y tiempo:

| Intervención | Efecto medido sobre la presión sistólica |
|---|---|
| 1 L cristaloide + 2 U de glóbulos (camino A vs H) | +10,9 mmHg al minuto 15; +14,6 al 30; +22,6 al 60; +24,3 al 120 |
| Noradrenalina 2 mcg/min | +4,1 mmHg |
| Noradrenalina 5 mcg/min | +9,5 mmHg |
| Noradrenalina 10 mcg/min | +15,0 mmHg |
| Escalada 5 → 10 → 15 → 20 sin volumen | +9,8, luego **+2,7, +0,6 y −0,3** |
| 1 L cristaloide en 60 min, sin sangre (G vs H) | evita 32,5 % de la caída al minuto 60 y 10,1 % al 120 |
| Suspensión de la noradrenalina (E, J) | la presión vuelve al curso de sólo volumen |

**[INFERENCIA]** Tres cosas que un revisor clínico pediría, y que están: la respuesta al vasopresor **satura y luego
se agota** sin volumen (la escalada a 20 mcg/min no compra nada); el cristaloide solo rinde durante la infusión y se
redistribuye después; y la mejoría del minuto 15 **se erosiona** mientras el sangrado sigue, sin que ningún texto
insinúe control. La hemoglobina sube +0,85 g/dL por unidad con pérdida activa, completa hacia el minuto 60, y
**vuelve a bajar** después: concentración y volumen separados, correcto. **[PUBLICADO]** el ancla docente de una
unidad ≈ +8 a +18 mmHg queda contenida en el rango medido.

### 1.3 Lo que no se mueve (lo que hay que decidir)

**[MEDIDO]** Sobre el conjunto: SpO₂ inerte en **20/20**; FR y lactato inertes en **10/20** (`A, B, D, E, J` de
ambos casos); FC inerte en **1/20**. Pero el conteo de «inerte» subestima el problema. En el camino A del varón, al
**minuto 60**, con la entrega de oxígeno **32 % por encima** de la de llegada:

```
FC 124,0  (llegada 124)      FR 26,00 (llegada 26)      lactato 4,40 (llegada 4,4)      D = 0,00
```

Las tres están **exactamente** en su valor de llegada, con cuatro cifras, durante setenta y cinco minutos. No es
lentitud: **no hay camino de vuelta**.

**[MEDIDO]** La causa es una y está en el estado compartido, no en los mecanismos:

| Ancla de llegada de los dos casos | Valor |
|---|---|
| `arrival_oxygen_debt` | **0,0** |
| `arrival_lactate_excess` | **0,0** |
| `arrival_delivery_ratio` | **1,0** (la entrega de llegada iguala exactamente la demanda) |
| `intrinsic_sinus_rate` | **sin declarar** (y entonces la FC de llegada *es* la frecuencia intrínseca) |

Con la entrega igual a la demanda y sin deuda acumulada, la deuda `D` **no sale de cero en ningún minuto** de
cualquier curso reanimado. Y entonces: el término de deuda de la FC es una ganancia por cero; el lactato es su valor
de llegada más un exceso que arranca en cero y no tiene qué lo produzca; y la parte metabólica de la FR es «la que
ese lactato de llegada explica», que nunca baja porque el lactato nunca baja. Un paciente con lactato 4,4 y relleno
5 s está, por definición, en deuda de oxígeno: **la llegada se escribió como cifras en pantalla sin el estado que
las habría producido.**

**[MEDIDO]** Los mecanismos **sí existen y son de dos lados**: el lactato del núcleo aclara hacia una línea de base
que el caso puede declarar; la FR retira como mucho la parte metabólica de la frecuencia de llegada y nunca produce
bradipnea por sí sola; el relleno ya responde en ambas direcciones. Falta **la declaración de la llegada**, no el
mecanismo. Lo comprobé ejecutando el propio núcleo (`test_gi_arrival_severity_survey.py`, 12 pruebas): declarando **una**
severidad de llegada admisible, FC, FR, lactato y relleno adquieren camino por debajo de su valor de llegada, y con
el mismo ancla pero sin reanimación empeoran en vez de mejorar.

**[INFERENCIA]** Tres consecuencias clínicas de esto, por si se deja como está:
- el residente que reanima bien **no ve mejorar nada salvo la presión y el relleno**;
- el lactato, que es el marcador de reanimación por excelencia, **no enseña nada**: **[PUBLICADO]** los umbrales
  clínicos usados son caídas de ~10 % en 1 h o 10–20 % en 2 h, y el modelo da 0,00 % en dos horas de reanimación;
- en el deterioro, el castigo metabólico es mínimo: con `D` = 32,5 al minuto 120 del camino F, el lactato sube
  **+0,5 mmol/L** y la FR **+1,7 /min**. **[PUBLICADO]** en shock hemorrágico clase III–IV sostenido el lactato
  llega a 4–10 mmol/L y sigue subiendo; el recorrido de dos horas del modelo es del orden de diez veces menor.

### 1.4 Lo que el modelo no representa, y conviene decir en voz alta

**[MEDIDO]** La pérdida de sangre es **exactamente independiente de la presión arterial**: los caminos F
(noradrenalina, sistólica 99,7) y H (nada, sistólica 83,6) han perdido **134,6 mL idénticos** al minuto 15.
**[PUBLICADO]** la hipotensión permisiva existe porque subir la presión antes del control de la fuente aumenta la
pérdida; la guía europea de trauma de 2023 la pone como estrategia por omisión hasta el control, con noradrenalina
transitoria sólo por debajo de 80 mmHg de sistólica, y la evidencia de daño del vasopresor es **mecanicista, no de
ensayos**. **[INFERENCIA]** Con la pérdida independiente de la presión, el único castigo del vasopresor en el modelo
es el relleno capilar, y el camino I (escalada sin volumen) sale **mejor** de presión que el camino H (nada) a las
dos horas. Eso no es falso dentro del modelo, pero **no puede enseñar** por qué no se sube la presión a cualquier
precio.

**[MEDIDO]** Las **20/20** terminan en la frontera de desarrollo con el sangrado activo: `bleeding_fraction` 1,0 y
`controlled_at` nulo en todos los minutos de todas.

---

## 2. Segunda lectura: las diferencias técnicas entre los motores

Sólo después de lo anterior.

### 2.1 La presión es una sola fuente

**[MEDIDO]** Brecha ≤ 0,5 mmHg en los 160 puntos de decisión: es redondeo. La autoridad viva de desarrollo escribe la
presión y los dos motores la muestran igual. **Esto no se reabre.**

### 2.2 El hallazgo que reordena las decisiones: **la sala normaliza de más**

**[MEDIDO]** Camino A del varón, minuto 60, con el sangrado **no controlado**, Hb 8,3 y sistólica 93:

| | sala (motor heredado) | núcleo |
|---|---|---|
| FC | **109** | 124 |
| FR | **17** | 26 |
| Relleno | **2,5 s** | 4,8 s |

Y en la mujer, camino A, minutos 45 a 105: relleno de sala **2,0 s** fijo y FC **97**.

**[INFERENCIA]** Esa no es la respuesta correcta: un paciente que sigue sangrando, con lactato 4,4 y hemoglobina 8,
**no respira 17 por minuto con relleno capilar normal**. **[PUBLICADO]** el umbral de normalidad del relleno es 3 s
(ANDROMEDA-SHOCK lo usa como objetivo), de modo que la sala declara perfusión **normal** en plena hemorragia activa;
y la validación de las clases de ATLS muestra que la frecuencia respiratoria sube **menos** de lo que ATLS supone,
no que caiga a 17 con el sangrado abierto. **[INFERENCIA]** Conclusión que cambia el marco de D1, D2 y D5: **ninguno
de los dos motores acierta.** El núcleo está congelado; la sala sobre-recupera. La respuesta clínica está en medio, y
el objetivo de la etapa no puede ser «que el núcleo se parezca a la sala».

Brechas máximas medidas: FC hasta **15 /min** (20/20 trayectorias), FR hasta **9 /min** (20/20), relleno hasta
**2,5 s** (12 trayectorias).

### 2.3 Consciencia: hay **tres** lecturas, y la del residente es la peor

**[MEDIDO]** Coexisten tres:

1. **la sala** — `mental_status` del motor heredado: lo que el residente ve hoy;
2. **la escalera del núcleo** — `consciousness_level`, leída de la presión y la saturación;
3. **la superposición de la Enmienda 2** — derivada del estado neurológico compartido, candidata de comparación.

El canal neurológico compartido `N` vale **0,0000 en todos los minutos de todas las trayectorias**. Divergen **25 de
los 160 puntos de decisión**, todos en las ocho trayectorias que llegan a hipotensión grave. En los extremos se
contradicen de frente:

| | presión | sala | mecanismo compartido |
|---|---|---|---|
| `3B-F-H` min 120 | 60/45 | **Alerta** | Obnubilado |
| `3B-M-F` min 120 | 64/48 | **Alerta** | **Arreactivo** |
| `3B-M-I` min 120 | 68/50 | **Alerta** | **Arreactivo** |
| `3B-M-G` min 90 | 67/50 | Somnoliento | Alerta |

**[MEDIDO]** La sala **nunca pasa de «Somnoliento»** en ninguna de las veinte: no puede representar obnubilación.
**[INFERENCIA]** Clínicamente, una mujer de 72 años con PAM 45 durante dos horas de hemorragia no está alerta: ahí la
sala está claramente equivocada y el mecanismo compartido está más cerca. Pero «Arreactivo» con PAM 48 también se
pasa: **[PUBLICADO]** por debajo del límite de autorregulación el flujo cae y aparecen signos de hipoperfusión, pero
la arreactividad requiere presiones bastante menores o sostenidas más tiempo, y las estimaciones humanas del límite
varían demasiado (40–90 mmHg) para fijar un umbral. **[INFERENCIA]** De las tres lecturas, la que el residente ve es
la menos defendible, y la escalera del núcleo **no es un mecanismo**: el invariante ya reporta tres trayectorias en
que el nivel mostrado cambió sin que el estado compartido cambiara (`57m A` min 113, `57m E` min 115, `57m G` min 43).

### 2.4 El acierto del núcleo que hay que proteger

**[MEDIDO]** El relleno capilar del núcleo es exactamente `llegada + ganancia × déficit de gasto`, de dos lados, y
reproduce los valores del registro con cuatro decimales. Tres consecuencias que ningún otro motor da:

- **empeora con noradrenalina mientras la presión sube.** Camino B, del minuto 75 al 80, en un solo paso: la presión
  relativa sube de 1,008 a **1,116** (+10,8 %) y el gasto relativo baja de 1,008 a **0,938** (−6,9 %); el relleno pasa
  de 4,97 a 5,25 s y sigue hasta 5,64 s al minuto 120, cuando la presión ya volvió a la de llegada y el gasto está en
  **0,840** (−16,7 %). Es exactamente «presión arriba, flujo abajo», medido.
- **mejora al suspenderla mientras la presión se desploma** (camino J: sistólica 101 → 84 y relleno 5,5 → 5,3 s);
- la **deuda** sube más rápido con vasopresor que sin tratar (minuto 15: `D` 1,35 con noradrenalina y sistólica 99,7
  frente a 0,35 sin nada y sistólica 83,6).

**[PUBLICADO]** Es el fenómeno real que ANDROMEDA-SHOCK explora con su prueba de vasopresor, y la base de que el
relleno responda antes que el lactato. **[INFERENCIA]** Es la señal didáctica más valiosa del conjunto y **no debe
aplanarse** al resolver D5.

**[MEDIDO]** Pero la magnitud está mal repartida, y el desbalance no está en el relleno sino **en el gasto**: 1 L de
cristaloide con 2 unidades de sangre suben el gasto relativo **+6,8 %** (1,006 → 1,074 entre los minutos 1 y 15) y
5 mcg/min de noradrenalina lo bajan **−6,9 %** (1,008 → 0,938 entre los minutos 75 y 80). Sobre el relleno eso son
−0,30 s contra +0,28 s. **[INFERENCIA]** Una bolsa de cristaloide con dos unidades de sangre compra tanto flujo como
cuesta un vasopresor a dosis baja: el orden es correcto, el peso relativo no. Y **subir la ganancia del relleno no lo
arregla**, porque escala las dos ramas por igual: lo desbalanceado es la respuesta del gasto a la precarga frente a la
poscarga, que es fisiología de la bomba, dentro del núcleo.

### 2.5 La saturación: inerte **y correcta**

**[MEDIDO]** SpO₂ plana en 20/20 porque el agua pulmonar `W` es cero: el intercambio gaseoso está intacto.
**[PUBLICADO]** el contenido arterial es `CaO₂ = 1,34 · Hb · SaO₂ + 0,003 · PaO₂`: con Hb 6,3 y SpO₂ 97 % el
contenido está a la mitad y la saturación **no lo refleja**; una saturación normal no excluye hipoxia tisular en
anemia grave. **[INFERENCIA]** El cuadro dice lo correcto, y además enseña lo correcto. No hay nada que arreglar.

---

## 3. Propuesta de resolución de las seis decisiones

Para cada una: problema, mecanismo, alternativas, recomendada y por qué, consecuencias sobre las trayectorias e
incertidumbre. **Prioridad al mecanismo, no al ajuste de la variable.**

> **Lo primero, antes de las seis.** D1, D2, el lactato y buena parte de D4 **son una sola decisión aguas arriba**:
> si la llegada de un paciente que sangra lleva la deuda de oxígeno que su propio lactato implica. Mi recomendación
> es resolver **esa** y volver a generar; cuatro de las seis se mueven solas.

### D0 (nueva) · La severidad de llegada de los dos casos

| | |
|---|---|
| **Problema** | Los dos casos no declaran severidad de llegada (deuda 0, exceso de lactato 0, entrega = demanda, frecuencia intrínseca sin declarar). La deuda compartida vale cero todo el encuentro y cuatro hallazgos que la leen quedan clavados en su valor de llegada. **[MEDIDO]** |
| **Mecanismo** | Deuda de oxígeno `D` ← déficit de entrega contra demanda, con repago propio; lactato ← producción desde `D` y aclaramiento hacia la línea de base que el caso declare; parte metabólica de la FR ← la que el lactato de llegada explica; término de deuda de la FC ← ganancia × `D`. Todo existe, está certificado y es de dos lados. |
| **Alternativas** | **(a)** Declarar para cada caso una de las parejas de llegada que `clinical_core.arrival_severity` ya certifica como **clínicamente admisibles** (siete pares, decisión docente abierta desde 2026-10-29). **(b)** Dejarlo sin declarar y declarar la limitación. **(c)** Abrir una Enmienda del núcleo con un mecanismo nuevo. |
| **Recomendada** | **(a)**, con dos reservas que mido abajo. Fundamento: no inventa ningún número, usa el andamiaje que el propio núcleo construyó para esto, cada valor entra al núcleo declarado como sonda, y la selección ya estaba identificada como decisión docente pendiente. **(c) no hace falta.** |
| **Consecuencias** | **[MEDIDO]** Con la pareja del punto medio y frecuencia intrínseca 80, en el camino A del varón: FC 84 → 80, FR 26,0 → 24,0, lactato 4,40 → 3,97 (−9,8 % en dos horas, justo en el umbral clínico publicado), relleno 5,0 → 4,55. Sin reanimar, las tres empeoran. Afecta a **20/20**. |
| **Incertidumbre** | **Alta, y con dos límites duros medidos.** (1) **Ninguna** de las 42 combinaciones admisibles reproduce la FC de llegada de 124 del varón con el perfil comprometido: el máximo alcanzable es **112,4** (lo más que la ganancia cronotrópica comprometida agrega desde una deuda admisible son ~12,4 /min sobre el tope de la banda intrínseca, que es 100). Sólo **1 de 42** cumple la regla de ±5 /min, y es la mujer con la pareja (`upper`,`upper`) e intrínseca 100. (2) Con el exceso de lactato en el punto medio, la mujer tratada baja la FR a **14,9 /min**, el piso ventilatorio: clínicamente inverosímil a las dos horas con sangrado activo. Las dos acotan la región desde lados opuestos. |

### D1 · Frecuencia cardíaca

| | |
|---|---|
| **Problema** | La FC del núcleo no tiene camino por debajo de su valor de llegada: sube cuando la presión cae bajo la de llegada y no baja nunca. **[MEDIDO]** |
| **Mecanismo** | `FC = intrínseca + reserva × tanh(respuesta × impulso / reserva)`, con el impulso no negativo. Bajo el perfil vivo de GI el único término activo es el de presión, recortado en cero; el de deuda es ganancia × 0 y el de déficit agudo tiene ganancia 0. Como la llegada no declara frecuencia intrínseca, **la FC de llegada es la intrínseca** y no hay nada que pueda bajar. |
| **Alternativas** | **(a)** Resolver D0 y nada más. **(b)** D0 **más** reabrir la ganancia cronotrópica (los cinco puntos que P2I-2AF ya exploró), que es recertificación de Fase 2, es decir Enmienda. **(c)** Dejarla como está, declarado. |
| **Recomendada** | **(b)**, sabiendo que es la más cara de las seis. Fundamento: **[MEDIDO]** (a) sola no alcanza —ninguna severidad admisible reproduce 124 /min—, y aceptar una llegada de 112 en un caso cuya historia dice 124 cambia al paciente, que es lo que la regla de ±5 /min protege. **[PUBLICADO]** además conviene no sobreajustar la FC: hasta ~28–30 % de los pacientes con hemorragia no taquicardizan, y el índice de shock predice mejor que la FC sola; una FC perfectamente calibrada no es el objetivo. |
| **Consecuencias** | **20/20** mueven la FC hoy en alguna dirección; **19/20** sólo hacia arriba. Con (b), las que reaniman bien bajarían la FC y las que no la subirían más. |
| **Incertidumbre** | **Alta.** Es la única de las seis que exige tocar una ganancia certificada del núcleo. |

### D2 · Frecuencia respiratoria

| | |
|---|---|
| **Problema** | Inerte en 10/20 y casi inerte en el resto: en dos horas de deterioro grave sube 1,7 /min. **[MEDIDO]** |
| **Mecanismo** | `FR = parte ventilatoria (del agua pulmonar) + impulso metabólico (del lactato), anclada a la llegada`, con la regla explícita de que aclarar lactato **no** puede causar bradipnea por sí solo. En GI el agua pulmonar es cero y el lactato no se mueve, así que ninguna de las dos partes cambia. |
| **Alternativas** | **(a)** Resolver D0: la FR se mueve sola, en los dos sentidos, sin tocar nada suyo. **(b)** Ajustar `rr_per_lactate` o el piso ventilatorio. **(c)** Dejarla, declarado. |
| **Recomendada** | **(a)**, y **no** tocar sus propios coeficientes todavía. Fundamento: el mecanismo es correcto y ya trae su propia protección contra la bradipnea; lo que no tiene es entrada. **[PUBLICADO]** y conviene moderación: la validación de ATLS encontró que la FR sube **menos** de lo que ATLS supone, de modo que una FR muy reactiva sería un error en la otra dirección. |
| **Consecuencias** | **[MEDIDO]** Con D0 en el punto medio: varón tratado 26,0 → 24,0; sin tratar sube. **Cuidado:** en la mujer, con el exceso de lactato en el punto medio, el tratado cae a **14,9 /min** (el piso). Eso dice que el punto medio del exceso **atribuye a la acidosis demasiada parte de la taquipnea de llegada**: parte de ese 24 es dolor, anemia y ansiedad, no acidemia. **La fracción atribuible es una decisión clínica tuya**, y acota la región por arriba. |
| **Incertidumbre** | Media. El mecanismo no se discute; la fracción atribuible sí. |

### D3 · Saturación

| | |
|---|---|
| **Problema** | Plana en 20/20. **[MEDIDO]** |
| **Mecanismo** | Intercambio gaseoso desde el agua pulmonar y la fracción inspirada. En hemorragia digestiva no hay agua pulmonar: `W` = 0. |
| **Alternativas** | **(a)** Dejar el mecanismo como está y **declarar** la limitación. **(b)** Hacer que responda a la entrega o a la hemoglobina. |
| **Recomendada** | **(a)**, sin reservas. Fundamento: **[PUBLICADO]** `CaO₂ = 1,34 · Hb · SaO₂ + 0,003 · PaO₂`; la saturación no describe el contenido y una saturación normal no excluye hipoxia tisular en anemia grave. **(b) sería introducir un error clínico**, y además borraría la enseñanza de que en este paciente la SpO₂ no informa. |
| **Consecuencias** | Ninguna: nada cambia en 20/20. Lo único que cambia es que la pantalla de revisión lo diga. |
| **Incertidumbre** | **Baja.** Es la decisión más barata y más clara de las seis. |
| **Nota** | Lo que sí falta es la sobrecarga transfusional, que sí actuaría sobre el agua pulmonar y hoy ningún módulo escribe. No es D3; es una limitación aparte, ya declarada en el núcleo. |

### D4 · Consciencia

| | |
|---|---|
| **Problema** | Tres lecturas coexisten y se contradicen; la que el residente ve es una escalera de presión que nunca pasa de «Somnoliento»; el estado neurológico compartido vale cero en todas las trayectorias. **[MEDIDO]** |
| **Mecanismo** | La superposición de la Enmienda 2 deriva el nivel del estado neurológico compartido `F`; la escalera por omisión lo lee de la presión y la saturación. En GI, `F` no responde a la entrega. |
| **Alternativas** | **(a)** Declarar **una sola** lectura (la de mecanismo) como la del encuentro y retirar la escalera y el acoplamiento heredado — que es exactamente **E6**. **(b)** Además, acoplar `F` a la entrega, lo que es **Enmienda 4** del núcleo. **(c)** Dejar las tres, declarado. |
| **Recomendada** | **(a) primero y (b) después, en ese orden y como dos decisiones separadas.** Fundamento: hoy el daño no es que falte mecanismo, es que **conviven tres respuestas y el residente ve la menos defendible**. Unificar la lectura no requiere fisiología nueva y cierra la contradicción «PAM 45 y alerta». Acoplar `F` sí la requiere y debe discutirse con su propia evidencia. **[PUBLICADO]** y ahí la literatura no da un umbral: las estimaciones humanas del límite inferior de autorregulación van de 40 a 90 mmHg y se desplazan con la hipertensión crónica, así que una escalera por presión será siempre arbitraria — razón de más para que el nivel salga de un mecanismo de entrega y no de un número de presión. |
| **Consecuencias** | **[MEDIDO]** Unificar afecta a las **8 trayectorias** que llegan a hipotensión grave y a **25 de 160** puntos de decisión; en 4 de ellos la sala dice «Alerta» donde el mecanismo dice «Arreactivo». Las otras 12 trayectorias no cambian. |
| **Incertidumbre** | Media para (a) —es capa de lectura—, **alta para (b)**. Y la limitación `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta: bajo soporte vasoconstrictor nadie ha decidido qué debe pasar. |

### D5 · Perfusión (relleno capilar)

| | |
|---|---|
| **Problema** | El mecanismo es el correcto y la magnitud no: 1 L + 2 U mueven −0,30 s y 5–10 mcg/min de noradrenalina mueven +0,20 a +0,30 s. **[MEDIDO]** |
| **Mecanismo** | `relleno = llegada + ganancia × déficit de gasto`. De dos lados, anclado y ya verificado al cuarto decimal. |
| **Alternativas** | **(a)** Subir la ganancia del relleno. **(b)** Revisar la respuesta del **gasto** a precarga frente a poscarga (**+6,8 %** del gasto relativo por 1 L + 2 U, **−6,9 %** por 5 mcg/min: medido sobre el propio registro), que es fisiología de la bomba. **(c)** Dejarlo, declarado. |
| **Recomendada** | **(b)**, no (a). Fundamento: **(a) escala las dos ramas por igual y deja intacto el desbalance**, que es el problema real; el cociente beneficio-del-volumen / costo-del-vasopresor es lo que está mal, y vive en la bomba. **[PUBLICADO]** el relleno responde a los cambios de flujo sistémico más rápido que el lactato y responde a una prueba de vasopresor en más del 40 % de los casos, así que la dirección del modelo está respaldada; lo que no hay en la literatura es una magnitud por litro con la que calibrar. **Protege el signo:** que el relleno empeore con noradrenalina y mejore al suspenderla es correcto y es lo mejor del conjunto. |
| **Consecuencias** | Afecta a las que transfunden y a todas las que usan vasopresor; el relleno es la única variable que hoy diverge de la sala **en el sentido correcto** (la sala llega a 2,0 s en plena hemorragia). |
| **Incertidumbre** | Media en la dirección, **alta en la magnitud**: la ganancia sigue `CANDIDATE` y no hay ancla publicada por litro. |

### D6 · Control definitivo de la fuente

| | |
|---|---|
| **Problema** | **20/20** terminan en la frontera con el sangrado activo; el inventario existe (hemostasia endoscópica, fracción de sangrado tras hemostasia, inhibidor de bomba) y resangrado y hemostasia incompleta no están implementados. **[MEDIDO]** |
| **Mecanismo** | `bleeding_fraction` (1,0 en todos los minutos de todas) y `controlled_at` (nulo en todas). La estructura para una hemostasia parcial o fallida **ya está**: falta ejercerla. |
| **Alternativas** | **(a)** No implementarlo y mantener la frontera. **(b)** Hemostasia **completa** solamente. **(c)** Hemostasia con **fracción residual y resangrado**. |
| **Recomendada** | **(c)**, pero **después** de D0 y D4, y no en este ciclo. Fundamento: **[PUBLICADO]** el resangrado tras hemostasia endoscópica es ~12 % a tres días en úlceras de alto riesgo, < 10 % global con inhibidor de bomba, con una tasa agrupada de 8,94 % (3,93–21,05 %) y, sin inhibidor, por Forrest: Ia 23 %, Ib 5 %, IIa 11 %, IIb 18 %. Es decir, **hay anclas publicadas utilizables**, cosa que no ocurre con D5. Y **(b) sola sería peor que nada**: enseñaría que la endoscopia resuelve, que es justo lo que la frontera de desarrollo evita decir. |
| **Consecuencias** | Hoy **20/20** terminan igual. Con (c), el encuentro dejaría de terminar siempre en el mismo sitio y aparecería la reevaluación tras el control, que es donde vive la mitad del razonamiento de manejo. |
| **Incertidumbre** | **Baja para las tasas** (publicadas), **alta para el acoplamiento**: cómo la fracción residual se traduce a pérdida por minuto no está publicado y sería una decisión de modelado. |
| **Advertencia** | **[MEDIDO]** La solicitud de control definitivo **es alcanzable hoy en la página viva** por la interconsulta de gastroenterología y **nunca fue revisada**; el piloto lo acota terminando el encuentro en la frontera. Si se implementa (c), esa puerta deja de ser una frontera y pasa a ser fisiología: hay que revisarla antes. |

### D7 (nueva) · La pérdida de sangre no depende de la presión

| | |
|---|---|
| **Problema** | **[MEDIDO]** F (sistólica 99,7) y H (sistólica 83,6) pierden 134,6 mL idénticos al minuto 15. |
| **Mecanismo** | La fracción de sangrado es independiente de la presión arterial. **[MODELADO]** Es una decisión de modelado, no un defecto. |
| **Alternativas** | **(a)** Declararlo como limitación vigente. **(b)** Acoplar la pérdida a la presión. |
| **Recomendada** | **(a)** ahora, **(b)** sólo junto con D6. Fundamento: el acoplamiento cambia el significado de todas las trayectorias con vasopresor a la vez, y sin él el camino I (escalada sin volumen) termina con mejor presión que no hacer nada. **[PUBLICADO]** la guía europea de 2023 pone la hipotensión permisiva como estrategia por omisión hasta el control de la hemorragia; la evidencia de daño del vasopresor es mecanicista y no de ensayos, así que el acoplamiento no tiene magnitud publicada. |
| **Consecuencias** | Hoy afecta al significado de las **8** trayectorias con vasopresor y volumen insuficiente. |
| **Incertidumbre** | Baja para el hecho, **muy alta para la magnitud**. |

---

## 4. Lo que implementé en este ciclo, y lo que deliberadamente no

**Implementado y probado** (reversible, aislado, sin autoridad):

1. **La reparación del defecto de integridad de E4** (FD-E4-05 a FD-E4-08): el registro y la pantalla dicen qué pasos
   del plan no llegaron a ocurrir y qué curso repite una pantalla; registro sucesor; seis pruebas nuevas, una de ellas
   sobre la página real.
2. **`test_gi_arrival_severity_survey.py`**: el estudio de la severidad de llegada, con 12 pruebas. Lee las bandas
   candidatas de la propia familia, las parejas que el núcleo ya certifica como admisibles y el integrador del
   núcleo. **No elige nada, no aprueba nada, no escribe ningún registro, no tiene autoridad y ninguna pantalla lo
   importa** (una prueba lo exige). Cada valor entra al núcleo declarado como sonda.

**No implementado, a propósito:** ninguna de las seis decisiones. Todas requieren tu juicio clínico, y cuatro de ellas
(D0, D1, D4-b, D6) tocarían `clinical_core/`, el perfil comprometido o la autoridad.

---

## 5. Lo que recomiendo que decidas, en orden

| Orden | Decisión | Por qué primero | Costo |
|---|---|---|---|
| 1 | **D3** · la saturación se queda como está, declarada | única sin reservas; la literatura la respalda | nulo |
| 2 | **D0** · declarar la severidad de llegada de los dos casos | desbloquea D1, D2 y el lactato de una vez; usa andamiaje ya certificado | medio |
| 3 | **D2** · la FR se mueve con D0, sin tocar sus coeficientes; tú fijas la fracción atribuible a la acidosis | se resuelve sola si D0 avanza | bajo |
| 4 | **D4-a** · una sola lectura de consciencia (es E6) | cierra «PAM 45 y alerta» sin fisiología nueva | medio |
| 5 | **D5** · revisar la respuesta del gasto a precarga frente a poscarga, no la ganancia del relleno | el signo ya es correcto; protégelo | medio |
| 6 | **D1** · reabrir la ganancia cronotrópica | la más cara; ninguna severidad admisible alcanza 124 /min | **alto** |
| 7 | **D6 + D7** · hemostasia incompleta, resangrado y pérdida dependiente de la presión | el único con anclas publicadas, pero cambia el significado de todas | alto |

---

## 6. Fuentes

Literatura consultada para el contraste de §1 a §3. Calidad desigual y señalada donde corresponde; **ninguna se usó
como estándar de referencia clínico ni para anotar evidencia**, y la IA no hace de estándar de referencia (DF-15).

- Validez de la clasificación de ATLS (TraumaRegister DGU; ~9 % de los pacientes encajan en una sola clase; la FR sube
  menos de lo que ATLS supone): <https://www.sciencedirect.com/science/article/abs/pii/S0020138314003751>,
  <https://pubmed.ncbi.nlm.nih.gov/23513233>
- Ausencia de taquicardia en hemorragia (hasta ~28–30 %; el índice de shock predice mejor que la FC sola):
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC6541057/>, <https://bhsai.org/pubs/Reisner_2018_Tachycardic_and_Non_Tachycardic_Responses.pdf>
- Relleno capilar: umbral de 3 s, medición cada 30 min, respuesta más rápida que el lactato, prueba de vasopresor con
  respuesta en > 40 %: <https://jamanetwork.com/journals/jama/fullarticle/2724361>,
  <https://link.springer.com/article/10.1007/s00134-024-07361-3>
- Cinética del lactato (vida media 15–30 min en salud, aclaramiento a la mitad tras la hemorragia, umbrales clínicos
  de 10 % en 1 h y 10–20 % en 2 h): <https://pmc.ncbi.nlm.nih.gov/articles/PMC7603544/>,
  <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4796961/>
- Saturación y contenido de oxígeno en anemia grave: <https://www.statpearls.com/ArticleLibrary/viewarticle/26491>
- Autorregulación cerebral y su límite inferior (60–160 mmHg clásico; estimaciones humanas 40–90; desplazamiento con
  hipertensión crónica): <https://www.ncbi.nlm.nih.gov/books/NBK53082/>,
  <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11947574/>
- Resangrado tras hemostasia endoscópica (~12 % a 3 días en alto riesgo; < 10 % global con inhibidor de bomba; tasa
  agrupada 8,94 %, 3,93–21,05 %; por Forrest sin inhibidor Ia 23 %, Ib 5 %, IIa 11 %, IIb 18 %):
  <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8843020/>, <https://www.ijgii.org/journal/PubReader.html?volume=7&number=3&spage=123>,
  <https://ecronicon.net/assets/ecmi/pdf/prevalence-of-re-bleeding-after-initial-endoscopic-management-in-peptic-ulcer-a-systematic-review-and-meta-analysis.pdf>
- Vasopresores e hipotensión permisiva en hemorragia no controlada (estrategia por omisión hasta el control;
  noradrenalina transitoria bajo 80 mmHg; la evidencia de daño es mecanicista):
  <https://emcrit.org/wp-content/uploads/2022/04/Vasopressors_in_Trauma__A_Never_Event_.13.pdf>,
  <https://www.arkansastraumasociety.org/wp-content/uploads/2020/02/Evidence-Based-Guidelines-for-Treatment-of-Hemorrhagic-Shock_Final-012520.pdf>
