# Cierre progresivo de la hemorragia digestiva

**Fecha:** 2026-12-22 · **Rama:** `phase-5-gi` (desde `86ba95f`) · **Decisiones:** `FD-GI5-01` a `FD-GI5-20` ·
**Deuda:** `TD-370` a `TD-379` · **Registro:** `docs/revision/PHASE5_GI_CLOSURE.json` (`GI_CLOSURE_V1`), un registro **del contrato de registros
históricos**: bloque de procedencia, huella del código generador, digesto de los datos de origen, sello y **entrada
en el índice** (`HISTORICAL_RECORD_INDEX.json`, 143 entradas; el digesto fijado de las entradas se movió en el mismo
cambio, donde un revisor lo ve). Ningún registro anterior se reescribió y ninguna fijación legada se movió.

**Lo que este documento es.** El expediente del ciclo que la decisión docente del 2026-12-22 autorizó: C-D3, C-D0,
C-D1 y C-D2 conjuntamente, la unificación experimental de la lectura de consciencia, el control definitivo de la
fuente y la logística de la endoscopia, con las trayectorias integrales regeneradas y el cuadro de qué quedó
**efectivamente** resuelto y qué sólo **experimentalmente**.

**Lo que no es.** No duplica el análisis de `docs/PHASE3_GI_E4_AI_PRELIMINARY_REVIEW.md` §3, que sigue siendo la
fuente del mecanismo, las alternativas y la literatura de cada decisión. Aquí va lo que este ciclo **midió e
implementó**, con sus cifras.

**Lo que no se tocó, en ninguno de los cinco frentes:** `clinical_core/` (todo se enciende desde la capa de la Fase
3 con `dataclasses.replace` y subclases de desarrollo), el lector, `family_engine.py`, `family_parser.py`,
`active_order_context.py`, `validation/`, los baselines, las concesiones, las instantáneas ratificadas, la
puntuación, el banco de casos y lo que ve el residente. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y el
piloto con residentes sigue **pospuesto**. Ningún registro sellado de `docs/revision/` se reescribió: se **añadió**
uno nuevo.

---

## 0. Resumen en seis líneas

1. **C-D3 queda efectivamente resuelta**, y es la única de las ocho que lo queda: las tres cantidades se separan y
   se miden, la SpO₂ no se toca y hay un invariante que lo comprueba en cada trayectoria, sin depender de ninguna
   magnitud provisional.
2. **La regla de ±5 /min no bloqueaba C-D1.** Con la cinética comprometida la llegada escrita se reproduce con
   **0,23 /min** de diferencia en el varón y **0,22** en la mujer. **No hace falta una variante del caso** para
   cerrarla: lo que falta es una decisión sobre la banda de deuda de llegada de la familia.
3. **El resangrado dejó de ser terminal.** Los cinco desenlaces salen ahora de **un** calendario por minuto, y la
   unificación de la forma **no cambió la física** de los cuatro publicados (idénticos al mililitro).
4. **La logística se resuelve sin tocar un umbral**: la regla heredada se traba sola en la mujer de 72 años y la vía
   de seis etapas realiza el procedimiento en los dos pacientes.
5. **Las trayectorias integrales, regeneradas con todo encendido**: de las cinco variables que E4 encontró inertes
   queda inerte **sólo la saturación**, que es lo correcto.
6. **Dos hallazgos nuevos y materiales:** el lactato y la carga ácida son dos lecturas del mismo agotamiento y se
   contradicen en el paciente reanimado; y un invariante heredado compara dos unidades distintas, defecto **previo**
   que la llegada declarada destapó.

---

## 1. C-D3 · La saturación, el contenido y la entrega

**Lo autorizado, literal:** «mantener diferenciadas la saturación arterial, el contenido de oxígeno y la entrega
tisular. **No modificar artificialmente la SpO₂** para representar anemia o hipoperfusión aisladas».

Las tres cantidades ya estaban en el núcleo y **nadie las leía por separado**: `relative_delivery` forma el producto
flujo × contenido y ninguna pantalla ni ningún registro lo descomponía. `test_gi_oxygen_cascade.py` lo lee.

**Medido**, varón de 57 años sin tratar, a los 120 minutos de hemorragia no controlada:

| Cantidad | Cambio | Qué dice |
|---|---|---|
| Saturación arterial | **0,00 %** | el monitor no se mueve |
| Contenido arterial relativo | **−1,42 %** | la capacidad de transporte apenas cae |
| Entrega tisular (índice) | **−33,93 %** | el paciente se está quedando sin oxígeno |

Las tres dicen cosas distintas del mismo minuto, y la que el residente ve es la única que no se mueve. **El 95,9 %
de la caída de la entrega es flujo y el 4,1 % contenido**: es la consecuencia medida de C-D7 (la pérdida de sangre
apenas mueve la hemoglobina), no un fallo de C-D3, y por eso se reporta como reparto.

**El control negativo, por tres vías independientes.** La SpO₂ es exactamente la de llegada en **todos** los minutos
de **todos** los cursos; el estudio **no declara ningún contribuidor**, así que no tiene por dónde escribirla; y el
único canal que podría moverla —el agua pulmonar— vale cero y **se lee**, no se supone. Y se cuantifica el error que
se evitó: con la saturación siguiendo al contenido, el monitor habría mostrado **95,6 %** en el varón a las dos
horas, una hipoxemia inventada que habría borrado la enseñanza de que en este paciente la SpO₂ no informa.

**La cadena del agotamiento**, en las cinco cantidades que el mandato pide distinguir, todas leídas del núcleo:
demanda, entrega, extracción requerida, reserva de extracción disponible y agotamiento. Hallazgo: la familia
**hereda la reserva neutra 1,0**, de modo que el estado intermedio `COMPENSATED` **no existe** y el paciente entra
`CRITICAL` en el minuto 0 con una razón de suministro de 0,85. Declararla es `F-2`, de otra línea de trabajo: aquí
se mide y se nombra, no se elige.

---

## 2. C-D0, C-D1 y C-D2 · La llegada, la reserva cronotrópica y la vía ácido-base, juntas

Las tres estaban resueltas **por separado** (`docs/REGISTRO_DEFECTOS_D0_D7.md`, D0, D1 y D2) y la configuración que
las junta ya existe en `test_gi_consciousness_response`: severidad de llegada declarada, déficit de volumen, reserva
cronotrópica individual, insumos respiratorios, vía ácido-base, consciencia sistémica y lector del tono. Este ciclo
**no vuelve a declarar ninguna de esas coordenadas** —declararlas dos veces sería tener dos llegadas— y hace lo que
faltaba: correr el cuadro completo bajo esa configuración y medirlo (§5).

### 2.1 La variante del caso: medida, y **no hace falta** para cerrar C-D1

La decisión docente autorizó proponer una variante del caso en vez de doblar la fisiología, sobre la premisa de que
ninguna combinación admisible reproduce los 124 /min del varón. **Medido, la premisa ya no vale**, y la causa está
publicada en el propio estudio de severidad: el límite de 112,4 /min se derivó **dentro de la banda declarada de
deuda de llegada de la familia (0 a 60)**, y esa banda se construyó con una constante de repago de 60 minutos que el
perfil comprometido **ya no usa**. Con la cinética comprometida —ganancia de déficit 2, repago 120— el techo
alcanzable es **240**, y dentro de él:

| Caso | Deuda de llegada | FC de llegada que el núcleo lee | Escrita | Diferencia |
|---|---|---|---|---|
| `gi_bleed_57m` | 120 | **123,77** | 124 | **−0,23 /min** |
| `gi_bleed_72f` | 60 | **112,22** | 112 | **+0,22 /min** |

Las dos dentro de la regla de ±5 /min del propio repositorio, **sin tocar ninguna ganancia certificada**. Cerrar
C-D1 **no es** una variante del caso ni una enmienda de la ganancia cronotrópica: es una **declaración contra la
cinética comprometida**, y lo que falta es la decisión docente sobre la banda, cuyo propio texto dice que un límite
de alcanzabilidad es decisión docente.

**Dónde la variante sí hace falta, y ya existe:** el fenotipo de respuesta apagada llega a 104,95 /min, **19,05 por
debajo** de lo escrito. Eso no es un error que corregir ajustando la llegada —un paciente betabloqueado **no puede**
llegar a esa frecuencia, y clínicamente eso *es* la «estabilidad engañosa»—, y por eso `BLUNTED` corre sobre
`gi_bleed_57m_blunted_development_variant`, declarada, fuera del banco de casos, con el caso original intacto y
comprobadamente intacto (`runtime_compensatory_phenotype.py`, D1). **Promover una variante a caso del banco sigue
siendo decisión docente.**

---

## 3. C-D4 · La unificación experimental de la lectura de consciencia

`test_gi_consciousness_unification.py` construye la unificación como un **experimento ejecutable**: una sola lectura
del encuentro, con **procedencia en cada minuto**, y las otras dos conservadas al lado. Nada se borra: la regla del
repositorio es que el registro preserva lo ejecutado, de modo que unificar la lectura del encuentro no puede
significar perder las otras dos. `CHOSEN_BY_FACULTY` es `None` y sigue siéndolo.

**Se escribió sobre una hipótesis y la medición la refutó.** Esperaba que, con la Enmienda 2 declarada, la escalera
de presión quedara **absorbida** y la unificación fuera elegir entre dos. Es falso: en el varón sin tratar las dos
lecturas del núcleo difieren en **90 de 121 minutos** y la escalera llega **más profundo** que el mecanismo (rango
0–2 contra 0–1). Las tres lecturas son tres.

**Y el signo de la divergencia se invirtió respecto de E4.** Allí la sala se quedaba corta: decía «Alerta» donde el
mecanismo decía «Arreactivo». Bajo esta configuración —llegada declarada y Enmienda 2 encendida—, de los **117**
minutos en que la lectura unificada y la sala difieren, **108 son del mecanismo quedándose corto** y sólo **9** van
más profundo, y esos nueve están todos en el curso con vasopresor solo. **Resolver C-D0 no acercó las dos lecturas:
las separó en la otra dirección.** Es exactamente lo que hay que saber antes de elegir cuál lee el encuentro.

Lo demás, confirmado: la sala **nunca pasa de «Somnoliento»** en ningún curso de ningún caso; la paciente de 72 años
**no mueve ninguna de las tres** en ninguna condición (limitación ya declarada en D4); y
`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue **abierta**, con su entrada medida: el vasopresor solo empeora la
lectura unificada respecto de no hacer nada (nivel 2 contra 1).

---

## 4. C-D6 · El control definitivo de la fuente, cerrado, y la logística

### 4.1 El quinto desenlace, y por qué no cabía

La vía de seis etapas ya separaba la logística con histéresis y con salida, y declaraba cuatro desenlaces. Lo que
quedaba abierto es que **el resangrado era un callejón sin salida**: perdida la hemostasia, el modelo no tenía cómo
volver a conseguirla, de modo que enseñaba que un resangrado es intratable. **[PUBLICADO]** la recomendación es la
contraria y explícita: ante evidencia clínica de resangrado tras una hemostasia inicial exitosa se **repite la
endoscopia con hemostasia**, antes que pasar a cirugía o radiología intervencionista.

La causa de que el quinto no cupiera era la **forma**: tres desenlaces salían como instancias del contribuidor del
núcleo con una fracción constante y uno como una subclase con una condición, y un desenlace con **dos** cambios de
fracción no cabe en ninguna de las dos. Ahora los cinco salen de **un calendario por minuto** de la fracción
residual —exactamente lo que `test_gi_integral_regeneration.what_d6_would_add` declaraba que faltaba—, en una
subclase de desarrollo de esta capa, igual que `runtime_tone_support.NorepinephrineRateHistory` lo es del escritor
de norepinefrina del núcleo. **`clinical_core/` no se edita**: toda la contabilidad del libro de la sangre, los
eventos y el registro interno siguen siendo del núcleo, y lo único que esta capa decide es qué fracción rige en cada
minuto.

**Medido**, varón de 57 años, sangre que **no** se derrama a las cuatro horas, contra el desenlace fallido en el
mismo minuto (que comparte exactamente la misma reanimación):

| Desenlace | Sangre no derramada | Fracción al horizonte |
|---|---|---|
| Fallido | 0,0 mL | 1,00 |
| Resangrado | 101,25 mL | 1,00 |
| Parcial | 309,0 mL | 0,40 |
| **Resangrado y repetición** | **418,5 mL** | **0,10** |
| Exitoso | 463,5 mL | 0,10 |

El orden es el que la clínica exige y **no se ajustó ningún número para conseguirlo**. Y unificar la forma no cambió
la física: las series de sangre derramada de los cuatro desenlaces publicados son **idénticas al mililitro** (peor
diferencia 0,000000) entre el contribuidor anterior y el calendario.

**Las dos lecturas siguen separadas**, que es lo que el encargo pidió: el **control del sangrado** en el canal de la
pérdida y la **recuperación del paciente** en deuda, lactato, presión, relleno y consciencia. Nada se normaliza a
mano. Se conserva la limitación ya declarada de que, en un paciente bien reanimado, la deuda se aclara a su propia
constante y **no distingue** un control logrado de uno fallido: la presión y el relleno sí.

### 4.2 La logística, sin tocar un umbral

| | Regla heredada (la que corre en la autoridad viva) | Vía de seis etapas |
|---|---|---|
| `gi_bleed_57m` | endoscopia al minuto 60, margen **+0,268 g/dL** | procedimiento al minuto **35** |
| `gi_bleed_72f` | **nunca**, margen **−0,04 g/dL** y el sangrado la empeora en cada reintento | procedimiento al minuto **35** |

La regla heredada **se traba a sí misma**: no puede tener la endoscopia porque sangra, y sangra porque no tiene la
endoscopia. El rediseño lo resuelve **sin cambiar ningún umbral**: separa la indicación de la condición, lee la
condición de la trayectoria que el paciente realmente tiene y **escala a protección de vía aérea** tras un número
declarado de reintentos (al cuarto), que es lo que la evidencia describe para la hemorragia exanguinante.
`family_engine.py` **no se modifica**: sus umbrales son parámetros clínicos que este mandato no autoriza a cambiar,
y la autoridad viva sigue corriendo la regla heredada.

### 4.3 La advertencia material, convertida en compuerta

La solicitud de control definitivo **es alcanzable hoy en la página viva** por la interconsulta de
gastroenterología, y **nunca fue revisada**; el piloto lo acota terminando el encuentro en la frontera de
desarrollo. Mientras la hemostasia era una frontera, eso bastaba. **En cuanto la hemostasia es fisiología —y aquí lo
es, con cinco desenlaces— esa puerta deja de ser una frontera y pasa a ser el primer paso de un mecanismo que nadie
revisó.** Por eso:

- compuerta propia, **apagada por omisión** y que falla cerrado: `MRS_PHASE5_GI_SOURCE_CONTROL`, que sólo `on`
  enciende;
- ningún adaptador registrado lo lee y **ninguna pantalla lo importa** (una prueba recorre los módulos raíz que no
  son de prueba y lo comprueba);
- la salida del piloto por la frontera (`DEFINITIVE_CONTROL_REQUESTED`) se comprueba **intacta en cada corrida**.

**Cablear el rediseño o los cinco desenlaces a la página viva exige revisar esa puerta antes. No está hecho y no se
hace aquí.**

---

## 5. Las trayectorias integrales, regeneradas

La regeneración publicada (`test_gi_integral_regeneration`) corre el perfil comprometido **más el lector del tono y
nada más**: sin llegada declarada, sin vía ácido-base y sin consciencia. Es decir, **no incluía ninguna reparación
del ciclo**. `test_gi_full_regeneration.py` la vuelve a correr con la configuración conjunta completa: **dieciséis
trayectorias**, dos pacientes por ocho clases de intervención.

**Qué dejó de estar inerte.** En el conjunto de E4, con la llegada sin declarar: SpO₂ inerte en 20/20, FR y lactato
en 10/20, FC en 1/20. Bajo la configuración conjunta, sobre las dieciséis, queda inerte **sólo la saturación**, en
16/16, y eso es **correcto**: en hemorragia digestiva el intercambio gaseoso está intacto y una saturación que se
moviera sería un canal doblado.

**Separación entre el curso reanimado y el que no se trata, a los 120 minutos:**

| Variable | Varón de 57 | Mujer de 72 | ¿el tratado baja de su llegada? |
|---|---|---|---|
| Frecuencia cardíaca | **44,94 /min** | **30,35 /min** | sí (123,77 → 100,02 y 112,22 → 100,01) |
| Frecuencia respiratoria | **5,41 /min** | **4,82 /min** | sí (26,37 → 20,61 y 23,13 → 19,14) |
| Relleno capilar | **2,96 s** | **1,79 s** | sí (5,00 → 3,69 y 4,00 → 3,29) |
| Lactato | 3,62 mmol/L | 2,23 mmol/L | **no** (4,40 → 7,46 y 3,40 → 4,86) |
| Saturación | **0,00** | **0,00** | no, y es lo correcto |

**Los invariantes.** Los **once** de la etapa 3B se corren **sin tocarlos**, más **tres propios** de este cierre (la
saturación nunca escrita, el resangrado declarado y los dos canales del agotamiento) y **uno corregido** (§6.2).
Nueve de los once no tuvieron nada que leer y **se nombran**: esta regeneración no lleva observación del motor
heredado, porque no hay autoridad viva en ella y fabricar una comparación sería comparar dos físicas distintas y
llamarlo divergencia. La medición motor contra motor es del conjunto de revisión de la etapa 3B.

**La integridad del conjunto, comprobada antes de publicarlo.** Es la misma clase de defecto que la revisión
preliminar de E4 halló y reparó en la etapa 3B —cuatro trayectorias prometían un vasopresor que nunca se dio, bajo
títulos que lo prometían—, así que se comprueba aquí antes de publicar nada: qué clases producen **exactamente** el
mismo curso, y si el paso que el nombre de la clase promete llegó a ocurrir. Dos hallazgos:

- `untreated` y `uncontrolled_source` son el mismo curso en los dos casos, **por construcción**, y la propia clase
  lo declara;
- **en `gi_bleed_72f`, `source_controlled` produce el mismo curso que `resuscitated_only`**, porque la regla
  heredada no realiza nunca la endoscopia en esa paciente: `controlled_at` es nulo en los 121 minutos. La clase que
  lleva el nombre de la recuperación **tras** el control de la fuente muestra un curso en el que la fuente **no se
  controla nunca**. En el varón sí: `controlled_at` al minuto 60.

Las dos quedan **declaradas** con su motivo (`DECLARED_DUPLICATES`), y una prueba exige que **toda** duplicación esté
declarada. No se arregla cambiando la clase: arreglarlo sería tocar la regla heredada o inventar una hemostasia
(`TD-376`).

**Los cinco desenlaces del control de la fuente corren bajo los mismos invariantes**, y por una razón concreta: dos
de ellos —el heredado del control de la fuente y el propio del resangrado— **no tienen nada que leer** en las
dieciséis, porque ninguna de las ocho clases pierde y recupera la hemostasia. Sobre las diez trayectorias de los
cinco desenlaces: **0 violaciones**, con el resangrado presente en los datos (fracción 0,1 al minuto 79, **1,0** al
80 con el resangrado declarado desde ese minuto, y 0,1 otra vez al 100 con la repetición declarada).

**Las veinte pantallas de revisión no se regeneran.** Salen de la autoridad viva de desarrollo de presión, que no
toma su llegada de ninguna instantánea de desarrollo, y su registro es inmutable: una representación nueva sería un
registro sucesor y una decisión docente, no un efecto colateral de este ciclo.

---

## 6. Los dos hallazgos nuevos

### 6.1 El lactato y la carga ácida son dos lecturas del mismo agotamiento, y se contradicen

**[MEDIDO]** Varón de 57 años, curso reanimado, a las dos horas: la carga ácida metabólica cae **−62,0 %** y el
lactato sube **+69,6 %**. No es ruido: es estructural. La carga ácida se produce desde el **déficit del minuto** (un
flujo) y el lactato desde la **deuda acumulada D** (un stock). Con la reanimación el déficit llega a cero en el
minuto 15 y la deuda no, así que los dos canales del mismo fenómeno se separan.

**Caminar la banda declarada no lo resuelve.** `clinical_core.calibration` declara 45 / 120 / 240 minutos para la
constante de aclaramiento del lactato, con la justificación publicada de «vidas medias de 0,5 a 3 h bajo
reanimación», y el perfil comprometido corre en el extremo **alto**. Contra los dos anclajes publicados —el tratado
baja ~10 % en 1 h; el no tratado sigue subiendo—:

| τ_L | Tratado a 60 min | Sin tratar a 60 min | ¿cumple los dos? |
|---|---|---|---|
| 45 | **−14,0 %** ✔ | **−0,5 %** ✘ | no |
| 120 | +32,8 % ✘ | +49,0 % ✔ | no |
| 240 (comprometido) | +54,5 % ✘ | +71,8 % ✔ | no |

**Ninguna posición cumple los dos.** Es decir: no es un problema de constante, es un problema de **término de
producción**. La alternativa —producir el lactato desde el déficit del minuto, igual que la carga ácida— se midió
post-procesando la serie de déficit que el propio núcleo produjo, con la **misma forma de recurrencia** del núcleo y
con la única ganancia que no hay que inventar (la que deja el minuto 0 sin cambios): **tratado −14,6 % a 60 min y
sin tratar +9,0 %**, los dos anclajes cumplidos.

**No se adopta.** `lactate_after_minute` vive en `clinical_core/derived.py` y cambiar de qué se produce el lactato
es una **enmienda del núcleo** con su certificación integral. Queda medida, con su cifra, para que la decisión se
tome sobre un número (`TD-372`).

### 6.2 Un invariante heredado compara dos unidades distintas — defecto **previo**

Al regenerar bajo la configuración conjunta, el invariante heredado `debt_follows_delivery` reportó **10 violaciones
en 10 de las 16 trayectorias**, todas en el minuto 2 de los cursos que reaniman. **La física no las cometió.** El
invariante compara `delivery_rel` —la entrega **respecto de la de llegada**— con la demanda, que está **respecto de
la normal en reposo**: son dos unidades. Con la llegada declarada del varón, `delivery_rel` 1,005 es un **índice de
entrega de 0,854**, por debajo de la demanda 1,000, así que la deuda crece correctamente.

**Es previo y estaba latente:** la llegada certificada de los dos casos declara la razón de entrega **neutra** (1,0),
y con ella las dos unidades coinciden numéricamente. Por eso nunca había aparecido en ningún registro generado, y
por eso aparece ahora: **C-D0 lo destapó, no lo causó.**

**Qué se hizo, y qué no.** `development_trajectory.py` **no se edita**: su digesto está fijado por el conjunto de
revisión de la etapa 3B (`test_phase3_gi_stage3b.GENERATING_CODE_AT_GENERATION`) y editarlo invalidaría la
procedencia de un registro sellado; una prueba comprueba que el digesto sigue siendo el fijado. En su lugar:

- el defecto se clasifica **hallazgo por hallazgo, con la cuenta rehecha** en el minuto exacto y con el índice de
  entrega: los 10 quedan explicados y **ninguno sin explicar**; lo que la cuenta corregida no exonerara seguiría
  siendo una violación;
- se añade un invariante propio que protege **la misma relación causal en la misma unidad**
  (`debt_follows_the_delivery_index`): **0 violaciones en las dieciséis**;
- el registro reporta las dos cuentas: 0 violaciones, y las que el lector heredado contaría tal como cuenta él.

Corregir el lector heredado en su sitio exige una **sucesión declarada** del conjunto de la etapa 3B y es una
decisión docente (`TD-371`).

---

## 7. Qué quedó resuelto, y de qué manera

`RESUELTO_EFECTIVAMENTE` se reserva para lo que **no depende de ninguna magnitud provisional ni de ninguna
aprobación clínica**. Todo lo que descansa en una magnitud provisional es `RESUELTO_EXPERIMENTALMENTE`, **aunque
esté probado**, porque la magnitud sigue siendo una decisión clínica pendiente. El cuadro vive en código
(`test_gi_full_regeneration.STATUS`) y una prueba comprueba que sólo una fila está en `EFECTIVAMENTE`.

| Decisión | Estado | Lo que falta |
|---|---|---|
| **C-D3** saturación / contenido / entrega | **`RESUELTO_EFECTIVAMENTE`** | nada en el alcance de GI; la sobrecarga transfusional es una limitación aparte ya declarada |
| **C-D0** severidad de llegada | `RESUELTO_EXPERIMENTALMENTE` | aprobación clínica de la posición: todas son banda candidata |
| **C-D1** frecuencia cardíaca | `RESUELTO_EXPERIMENTALMENTE` | aprobación de la deuda de llegada, por encima de la banda declarada de la familia |
| **C-D2** frecuencia respiratoria | `RESUELTO_EXPERIMENTALMENTE` | aprobación del candidato y la fracción de la taquipnea atribuible a la acidemia |
| **C-D4** consciencia | `RESUELTO_EXPERIMENTALMENTE` | la elección docente de qué lectura lee el encuentro; `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta |
| **C-D5** perfusión | `RESUELTO_EXPERIMENTALMENTE` | no hay ancla publicada por litro: la magnitud es modelado |
| **C-D6** control de la fuente | `RESUELTO_EXPERIMENTALMENTE` | revisar la puerta de gastroenterología antes de cablearlo; el acoplamiento fracción → pérdida es modelado |
| **C-D7** pérdida independiente de la presión | `ABIERTO` (a propósito) | la escala absoluta de la tasa, que sólo se identifica junto con la de presión |
| Los dos canales del agotamiento | `ABIERTO` | adoptar la alternativa es una enmienda del núcleo |
| La logística en la autoridad viva | `ABIERTO` | la autoridad viva sigue con la regla heredada: cablear el rediseño es decisión docente |

---

## 7b. Un error propio que un invariante del repositorio cazó

Las dos primeras representaciones del registro que escribí en este ciclo eran JSON corriente en `docs/revision/`:
sin bloque de procedencia, sin sello y **fuera del índice de registros históricos**. `historical_records.index_problems`
las rechazó por nombre (`RECORD_IS_NOT_IN_THE_INDEX`) a través de `test_phase3_gi_stage3b.py`, y tenía razón: **no
eran registros del contrato**. No se corrigieron en el sitio ni se declararon sucesoras entre sí —una sucesión entre
dos archivos que nunca fueron registros habría sido una ficción—: se reemplazaron, antes de que nadie las leyera y
antes de que entraran a ningún índice, por **un** registro del contrato, sellado e indexado. El digesto fijado de las
entradas del índice se movió en el mismo cambio, con su motivo escrito al lado, que es el camino que el contrato
prevé para un registro nuevo.

Queda dicho porque es la clase de cosa que conviene que esté escrita: el invariante funcionó, el error era mío, y la
reparación no consistió en aflojar el invariante.

---

## 8. Limitaciones de este ciclo

1. **Nada está certificado.** Toda la medición corre bajo la vista previa de certificación de
   `PHASE2_AMENDMENT_5`; esta rama no ejecuta la certificación integral ni el nivel 3, que corren aparte en el
   entorno de referencia.
2. **Ninguna magnitud provisional está aprobada** como calibración clínica, y las publicadas sostienen la
   **estructura** de las reglas, no sus números: el intervalo hasta la repetición endoscópica y el acoplamiento
   fracción → pérdida por minuto son decisiones de modelado declaradas.
3. **Ninguna revisión humana se hizo** sobre nada de este ciclo. La lectura humana de las veinte trayectorias sigue
   en cero.
4. **Nada de esto llega a una pantalla**, ni cambia lo que el residente ve, ni amplía ninguna autoridad.
5. **El lactato del curso reanimado sigue subiendo**, y queda así: la alternativa está medida y sin adoptar.
6. **La paciente de 72 años no mueve la consciencia en ninguna condición**: su deuda de llegada declarada es la
   mitad y su curso de 120 minutos nunca llega a la gravedad que el mecanismo necesita.

---

## 9. Verificación

| Qué | Resultado |
|---|---|
| `test_phase5_gi_oxygen_cascade.py` | 30 pruebas |
| `test_phase5_gi_source_control_closure.py` | 26 pruebas |
| `test_phase5_gi_consciousness_unification.py` | 13 pruebas |
| `test_phase5_gi_full_regeneration.py` | 35 pruebas |
| `test_phase5_gi_closure_record.py` | 8 pruebas |
| `test_phase3_historical_record_versioning.py`, `test_phase3_gi_stage3b.py` | 64 pruebas (el índice y la fijación del conjunto de la etapa 3B) |
| `test_phase3_source_control_stages.py`, `…_integration.py`, `test_shadow_core_isolation.py` | sin regresión |

El ejecutor escalonado, nivel 1, sobre los veintidós módulos del cierre y su vecindad: **308 pruebas, 0 fallas, 0
errores, 0 omitidas**, con el manifiesto completo (308 esperadas, 308 vistas, 0 que faltan, 0 duplicadas, 0
inesperadas) y 0 obreros caídos. `run_regressions.py` sobre el candidato final: **56/56** guiones activos.
`test_clinical_core_*.py` y el nivel 3 **no** se corrieron aquí, por indicación expresa: la certificación integral
corre aparte en el entorno de referencia.

Todas con la vista previa pedida **dos veces**: `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5` **y** el plugin
`-p test_core_certification_preview`.
