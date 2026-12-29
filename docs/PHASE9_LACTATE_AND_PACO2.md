# Los dos observables del punto 7: el lactato y la PaCO₂ publicada

**Encargo que lo autoriza:** punto 7 del mandato del 2026-12-29 — «Publicación de PaCO₂ y otros observables
fundamentados» y «Lactato, producción y aclaramiento».

**Rama:** `phase-9-lactate-paco2`, desde `2298569b` (cabeza publicada de `clinical-encounter-v0.13`).

**Qué NO hace esta etapa.** No elige, calibra ni propone ninguna magnitud. No cambia el término de producción del
lactato. No abre ninguna enmienda del núcleo. No edita `clinical_core/`, el lector (`family_parser.py`,
`active_order_context.py`), `validation/`, los baselines, `clinical_cases.py`, las concesiones, las instantáneas,
`app.py` ni ningún registro sellado de `docs/revision/`. No reescribe ningún digesto histórico. No calibra el núcleo
para imitar el motor heredado. No amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. No
toca la puntuación, no alcanza ninguna pantalla, no usa IA ni red, y no inicia el piloto. **No resuelve la
contradicción abierta de `TD-660` / `TD-680`.**

**Dónde vive.** `test_phase9_observables_analysis.py` (la capa, sólo lectura) y `test_phase9_observables.py` (el
arnés, 56 pruebas). Con prefijo `test_`, como los demás arneses de análisis del proyecto, para que **el censo de
módulos raíz siga en 370** y la superficie de la guarda de aislamiento no cambie.

---

## 0. El inventario, que es lo primero que el encargo pide

### 0.1 Lactato: los dos términos existen y están separados

`clinical_core.derived.lactate_after_minute` (regla `KD-S1`) es

    X' = X + k · D − X / τ_L

con `k = debt_to_lactate_gain` (**producción**) y `τ_L = lactate_clearance_tau_min` (**aclaramiento**). No es una
sola cantidad. Comprobado sobre un estado real del minuto 90 de la hemorragia digestiva, y **contra el propio paso
del núcleo**, sin reimplementarlo: la reconstrucción coincide con una tolerancia de 1 × 10⁻¹⁵, duplicar `k` duplica
sólo la producción y duplicar `τ_L` reduce a la mitad sólo el aclaramiento.

Lo que mueve el lactato hoy es la **deuda acumulada `D`**, un *stock*. La carga ácida del **mismo** agotamiento lee
el **déficit del minuto**, un *flujo*. Ésa es la cuestión que `docs/PHASE5_GI_CLOSURE.md` §6.1 dejó medida y sin
adoptar (`TD-372`), y este expediente la confirma con números nuevos.

### 0.2 PaCO₂: existe entera y ya está publicada — **no se construye nada**

`clinical_core.derived.respiration` devuelve **diez** cantidades (`intrinsic_rr`, `acid_burden`, `bicarbonate`,
`drive`, `respiratory_rate`, `efficiency`, `ventilation`, `resting_paco2`, `paco2`, `ph`), y
`runtime_respiratory_view.respiratory_view` las publica desde el 2026-12-29 (`TD-605`). **La mitad de PaCO₂ del
punto 7 estaba cerrada antes de empezar**, y el encargo manda decirlo en vez de construir una capa nueva. Lo único
que faltaba por medir es su **cobertura**, y eso está en §6.

### 0.3 Lo que otra línea ya midió el mismo día, y esto **no rehace**

`docs/PHASE9_GI_DOMAIN_SEQUENCE.md` (rama `phase-9-gi-domain-sequence`, cabeza `10964fae`) midió el mismo terreno.
Se da por medido y se cita, no se repite:

| ya medido allí | decisión que abrió |
|---|---|
| el equilibrio ácido-base **no existe** en esta familia en ninguno de los dos motores: 1 valor distinto en 117 lecturas de pH, PaCO₂ y HCO₃; pH inmóvil en 7,33 durante dos horas | `GI-D3` |
| el lactato del núcleo es **invisible a 60 minutos**: +0,0455 mmol/L, 4,4 → 4,4, cero minutos de cambio visible, contra 5,1 del motor heredado | `GI-D4` |
| **el lactato no tiene dónde aterrizar**: `lactate_mmol_l` no está en `state["observable"]`, el único mecanismo de escritura escribe ahí y nada más, y el laboratorio se recalcula a pedido desde el estado oculto | `GI-D5` |
| la PaCO₂ de llegada del asma no se lee del caso sino de `paco2_reference_mmhg` / W: declarado y **no reparado** | — |

**Esta etapa no abre ninguna decisión nueva.** Sus mediciones se añaden a `GI-D3`, a `GI-D4` y a la decisión ya
abierta «qué parte del lactato de llegada es reversible». Las deudas nuevas son `TD-700` a `TD-702`.

---

## 1. La señal terapéutica del lactato es **un solo número**, y es menor que una décima

Es la cantidad que decide si el lactato puede enseñar algo sobre una reanimación: **cuánto separa el lactato del
núcleo a un paciente transfundido de uno que sigue sangrando**. Medido sobre los dos casos del banco, con los
contribuyentes que el propio núcleo publica (2 unidades de glóbulos en el minuto 10):

| horizonte | separación (mmol/L) | ¿depende del exceso de llegada? |
|---|---:|---|
| **60 min** — la hora con la que se juzga una reanimación | **0,0431** | **no** |
| 120 min — el horizonte del encuentro | 0,3007 | no |
| 240 min — el de `TD-548` | 1,7350 | no |

**Que no dependa del exceso de llegada es la propiedad que la convierte en una cifra y no en una familia de
cifras**, y está medida con cuatro excesos distintos (0,0 · 0,4 · 1,0 · 1,6): la separación no se mueve ni en la
novena cifra. La razón es estructural: la diferencia entre dos cursos con el mismo exceso **es** la integral del
término de producción, y el aclaramiento, siendo lineal sobre el exceso, se cancela. Control que lo demuestra: con
`debt_to_lactate_gain = 0` la separación es **exactamente 0** (`test_k3`).

**Y sigue por debajo de una décima en los tres rincones del perfil:**

| rincón | τ_L | separación a 60 min |
|---|---:|---:|
| `lower` | 45 | 0,0670 |
| `committed_default` = `midpoint` | 60 | 0,0431 |
| `upper` | 240 | 0,0243 |

Un lactato se informa con **una décima** (es la convención con la que el propio banco escribe la cifra: decisión de
modelado, no umbral clínico). De modo que, a la hora en que se juzga una reanimación, **la diferencia que el núcleo
pone entre un paciente completamente transfundido y uno que sigue sangrando no alcanza a aparecer en el número que
se informaría**, y eso vale en todos los rincones de la región ratificada.

---

## 2. La región `(0,4 ; 1,6)` de `TD-548` es la de 240 minutos, no la del encuentro

`TD-548` publicó `REGION_FRACCION_ACLARABLE = (0,4 ; 1,6)` como la región del exceso de llegada en la que las dos
conductas son correctas a la vez: **sin tratar sube, transfundido baja**. Esa medición se hizo a **240 minutos**. El
encuentro dura **120**. Medido por bisección sobre el propio núcleo:

| horizonte | ventana donde sin tratar sube y transfundido baja | ancho | testigos publicados dentro |
|---|---|---:|---|
| 60 min | (0,0038 ; 0,0716) | 0,068 | **ninguno** |
| **120 min (el encuentro)** | **(0,0022 ; 0,3490)** | 0,347 | **ninguno** |
| 240 min | (0,0005 ; 1,7668) | 1,766 | `LOW`, `CENTER_REFERENCE`, `HIGH` |

- La ventana de 240 minutos **contiene** a `(0,4 ; 1,6)`, lo que confirma la medición publicada y explica su
  frontera «entre 1,6 y 2,0»: cae en **1,7668**.
- Al horizonte del encuentro la frontera cae en **0,3490**, y **los tres testigos quedan fuera**. `LOW` 0,4,
  `CENTER_REFERENCE` 1,0 y `HIGH` 1,6 producen, los tres, un paciente **sin tratar cuyo lactato baja** dentro de los
  120 minutos.
- La frontera del encuentro es **idéntica en los dos pacientes** (0,349040077196937 en ambos) pese a que llegan con
  4,40 y 3,40: la pone el **mecanismo común**, no el paciente. Es la misma propiedad que hacía defendible la región
  de `TD-548`, ahora medida en el horizonte que el encuentro usa.

**La región no se reescribe ni se sustituye.** Lo que esta medición dice es a **qué horizonte** corresponde, y que
elegir un punto dentro de ella sin decir el horizonte elegiría una conducta distinta de la que el residente vería.

---

## 3. Cuánto tarda el lactato en bajar tras corregir la causa

El encargo lo pide explícitamente, y la respuesta con lo que los casos declaran hoy es: **nunca**.

**Con `arrival_lactate_excess = 0,0`, que es lo que los dos casos declaran** (240 minutos, `gi_bleed_57m`; el caso
femenino da la misma forma con 3,40 de llegada):

| brazo | llegada | 60 min | 120 min | 240 min | 1er descenso | 1er minuto por debajo de la llegada |
|---|---:|---:|---:|---:|---:|---|
| sin tratamiento | 4,400 | 4,445 | 4,703 | 6,136 | — | **nunca** |
| sangre 2 U min 10 | 4,400 | 4,402 | 4,402 | 4,401 | min 69 | **nunca** |
| hemostasia min 20 | 4,400 | 4,431 | 4,522 | 4,798 | — | **nunca** |
| sangre + hemostasia | 4,400 | 4,402 | 4,402 | 4,401 | min 69 | **nunca** |

**En los cuatro brazos, en los dos pacientes y en 240 minutos, el lactato no queda por debajo de su valor de llegada
en ningún minuto.** El único descenso que existe es el del minuto 69 de los brazos transfundidos, y es de
**milésimas**: a los 240 minutos el paciente transfundido está en 4,401 contra 4,400 de llegada. Es la consecuencia
exacta de que `lactate_baseline = lactate − arrival_lactate_excess` y el caso declare el exceso en cero: el valor al
que tiende el aclaramiento **es** la cifra de llegada.

**Dos hallazgos clínicos colaterales, medidos:**

- **Controlar la fuente sola no revierte el lactato.** La hemostasia frena la subida (4,798 contra 6,136 a las
  cuatro horas) y **no la invierte**. Detener la pérdida no repone lo perdido: es clínicamente defendible y nadie lo
  programó.
- **Una vez dada la sangre, la hemostasia no añade nada al lactato**: los brazos «sangre» y «sangre + hemostasia»
  tienen, punto por punto, la misma serie.

**Con un exceso declarado como sonda sintética, aparece una inversión**, y es el fondo del problema. Con
`CENTER_REFERENCE` = 1,0 y **sin tratamiento**, el paciente sigue sangrando y su lactato **baja** hasta el minuto
**86** (4,400 → 3,759), vuelve a subir desde el **87** y sólo recupera su cifra de llegada en el minuto **189**. Con
`LOW` 0,4 el mínimo cae en el **63** y la recuperación en el **128**; con `HIGH` 1,6, en el **100** y el **231**.
Dicho en clínica: **dentro del encuentro, un paciente con una hemorragia digestiva no controlada y sin tratamiento
muestra un lactato que mejora.**

La causa es la misma que §6.1 nombró: la producción arranca de una deuda que vale **cero** al llegar y tarda una
hora en construirse, mientras el aclaramiento actúa sobre el exceso desde el minuto 1.

---

## 4. El signo de la respuesta lo decide una constante sin valor elegido

`docs/PHASE9_INTRAVASCULAR_BALANCE.md` §3.1 midió que, en el brazo con el que el balance intravascular vuelve a
cero, el lactato **cambia de signo entre los rincones**: −1,69 / −2,79 en el comprometido y el inferior, **+2,98** en
el superior. Reproducido aquí sin cambios (−1,685863 / −2,791586 / +2,982059 en el varón; −1,423701 / −2,036069 /
+1,313307 en la mujer). Lo que faltaba era **por qué**.

Control, con el rincón **fijo** y moviendo **sólo** `τ_L` por su propia banda declarada (45 / 120 / 240, con la
justificación publicada «half-lives of roughly 0.5-3 h under resuscitation»):

| rincón | τ_L = 45 | τ_L = 60 | τ_L = 120 | τ_L = 240 | ¿cambia de signo? |
|---|---:|---:|---:|---:|---|
| `committed_default` · 57m | −2,250 | −1,686 | **+0,011** | +1,580 | **sí** |
| `lower` · 57m | −2,792 | −2,367 | −0,997 | **+0,328** | **sí** |
| `upper` · 57m | −1,536 | −0,827 | **+1,187** | +2,982 | **sí** |
| `committed_default` · 72f | −1,758 | −1,424 | −0,396 | **+0,570** | **sí** |
| `lower` · 72f | −2,036 | −1,772 | −0,907 | −0,063 | no (llega a −0,06 y no cruza) |
| `upper` · 72f | −1,380 | −0,969 | **+0,228** | +1,313 | **sí** |

**En 5 de los 6 pares rincón × paciente, mover sólo `τ_L` cambia el signo**, y el sexto llega a seis centésimas de
cero. De modo que el cambio de signo entre rincones **no es un efecto combinado**: es `τ_L`.

`τ_L` está declarada `PROVISIONAL` en `clinical_core.calibration`, **sin valor elegido**. Y el perfil comprometido
de la hemorragia digestiva corre en **60**, que **no es ninguna de las tres posiciones declaradas de su banda**.

**Conclusión medida:** hoy la dirección en que el lactato responde a una reanimación completa la decide una constante
que nadie ha elegido, y la posición en que corre no pertenece a la banda que la declara.

---

## 5. La alternativa de `TD-372`: por qué no se adopta y por qué tampoco se puede generalizar hoy

`TD-372` dejó medida la alternativa —producir el lactato desde el **déficit del minuto**, como la carga ácida— con
la misma forma de recurrencia del núcleo y «la única ganancia que no hay que inventar»,
`k_f = exceso_llegada / (τ_L × déficit_llegada)`, que deja el minuto 0 en equilibrio. Dos mediciones nuevas la
acotan.

### 5.1 Ningún parámetro del perfil convierte el *stock* en el *flujo* — control negativo

Si bastara con mover `debt_clearance_tau_min`, la alternativa no exigiría ninguna enmienda. Medido sobre el minuto
60 de la hemorragia digestiva, con `τ_D` recorriendo 1 · 5 · 15 · 60 · 240 · 10 000 minutos:

- la deuda vale **5,2787 en los seis**, sin variación por encima de 10⁻¹²: mientras dura un déficit la deuda **no se
  salda** (`P2I-2AC` / `P2I-2AD`), así que `τ_D` no actúa en ese tramo;
- la deuda vale **29,63 veces** el déficit de ese minuto.

Control positivo, para que el anterior no se lea como «`τ_D` es inerte»: cuando el déficit desaparece, `τ_D` **sí**
manda — con transfusión precoz, `τ_D` = 5 deja menos deuda a los 120 minutos que `τ_D` = 240.

**Queda confirmado que adoptar la alternativa es una enmienda del núcleo**, y esta etapa no la abre.

### 5.2 Y su ganancia está indefinida en **14 de los 15 casos** del banco

La ganancia publicada exige un déficit de llegada **positivo**. Medido sobre los quince casos de los seis
adaptadores registrados: el déficit de llegada es positivo en **uno solo**, `pulmonary_embolism_61m` (0,15). En los
otros catorce la expresión es 0/0, y la publicada la lee como cero, de modo que **la alternativa no produciría
nada**.

Es un callejón **medido**, no un fracaso: dice exactamente qué lo abre. Lo abre **declarar la severidad de llegada de
cada caso** —`C-D0`, que sigue abierta— o **declarar una ganancia nueva**, que este encargo prohíbe inventar. Por eso
aquí no se propone ninguna.

---

## 6. La PaCO₂ publicada no es legible justo en la familia que tiene autoridad viva

La publicación existe. Su cobertura, medida sobre los quince casos y pidiendo el punto de perfil **por su
constante**:

| | casos |
|---|---|
| **legible** | **13 de 15** |
| con la PaCO₂ de llegada **exacta** | 11 de los 13 |
| **negada** | **2 de 15: `gi_bleed_57m` y `gi_bleed_72f`** |

- **La negativa es del núcleo, no un número inventado**: `respiration` lanza `CoreInvariantError` —«the acid-base
  physiology is off in this profile (P2K-2 gains undeclared)»— en vez de devolver una PaCO₂ sin física detrás. Eso
  es correcto y se registra como tal.
- **La causa está medida**: el perfil comprometido de la hemorragia digestiva deja sin declarar los tres parámetros
  de P2K-2 (`deficit_to_acid_gain`, `acid_clearance_tau_min`, `acid_to_drive_gain`). Control que lo aísla:
  declarados los tres, `respiration` responde; declarados **dos**, el núcleo **ni siquiera construye el perfil**,
  porque P2K-2 los exige juntos o ninguno. Y la sonda no deja residuo: el perfil del adaptador sigue con los tres
  sin declarar.
- **Los dos casos negados son la única familia con autoridad viva de desarrollo** (`gi_bleed`, presión y
  norepinefrina). Es decir: el observable recién publicado **no se puede leer en el único sitio donde los
  observables del núcleo llegan hoy a alguien**.
- Los dos del asma son los únicos legibles cuya PaCO₂ de llegada **no** es exacta: salen **95,625 y 48,692** contra
  **51 y 31** declarados por el caso. Con la mecánica respiratoria encendida (P2S-2) la PaCO₂ sale de
  `paco2_reference_mmhg` (40,0, `PROVISIONAL`) dividido por `W` y **no lee la PaCO₂ que el caso declara**. Es
  conducta declarada y **no reparada**, y la midió antes la línea de `docs/PHASE9_GI_DOMAIN_SEQUENCE.md`; aquí sólo
  se confirma sobre los quince casos.
- **Ninguna pantalla la lee todavía**, y esta etapa no cablea ninguna.

---

## 7. Un hallazgo colateral: el arribo de ACS dejó de declarar su fracción reversible de lactato

El 2026-12-29 el adaptador de ACS pasó de una referencia fija de la Fase 2 a `bank_arrival` (`TD-597`, punto 2 del
mandato). **Ese cambio es correcto en lo que lo motivó**: la referencia llevaba una presión sistólica de 104 que
coincidía con la de un solo paciente, y ahora los seis anclan desde su propio caso.

Lo que no estaba medido es su efecto sobre el lactato:

| | lactato | `arrival_lactate_excess` | basal del aclaramiento | ¿lo declara? |
|---|---:|---:|---:|---|
| referencia fija de la Fase 2 | 3,10 | **2,10** | **1,00** | **sí** |
| `bank_arrival`, hoy (los seis casos) | 1,40 – 3,10 | **0,00** | la cifra de llegada | **no** |

**Consecuencia:** las seis trayectorias de ACS tienen hoy exactamente el mismo defecto que las dos de la hemorragia
digestiva — su lactato sólo puede subir. Medido sobre los quince casos del banco, los que no pueden bajar **no son
dos, son ocho**, y las seis de ACS nunca se habían nombrado: `TD-548` llamó «la excepción» a la pareja de GI cuando
era la única familia medida.

**No es un defecto del mecanismo ni del anclaje**: es una **declaración del caso que se perdió por el camino**. Y no
se repara aquí, porque qué parte del lactato de un paciente es reversible es una decisión clínica ya abierta (§8, y
`TD-700`).

**Y no es una hipótesis: ya tiene cinco pruebas rojas en el árbol, sin diagnosticar.** En un `git worktree` limpio del
commit base `2298569b` —sin un solo cambio— `test_lactate_production_clearance.py` da **5 fallas de 22**, y las cinco
son exactamente esto: `acs_70f_left_main` arriva con deuda **0,0** donde el arnés de `TD-545` exige **20,0**, y las
corridas cuyo lactato sube son **3** donde ese arnés espera **4**. Las mismas cinco fallan igual en esta rama, de modo
que son **previas y no una regresión** de este trabajo (§9).

---

## 8. A qué decisiones ya abiertas alimenta esto, y dónde se detiene

**Ninguna decisión nueva.** Las mediciones van bajo tres decisiones que ya existen, agrupadas y con su consecuencia
clínica en `docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`:

- **`GI-D4` · si el lactato del núcleo es demasiado lento.** Su recomendación (b) se apoya en que «la producción del
  núcleo responde al déficit de entrega». **Medido, no lo hace**: lee la deuda acumulada, un *stock* (§0.1). (b)
  sigue siendo defendible, pero no por esa razón. Y lo que hay que añadir a la decisión es que el lactato no sólo no
  se mueve, sino que **no distingue a un transfundido de uno que sigue sangrando** (0,043 mmol/L, §1), que el signo
  lo decide `τ_L` (§4) y que la alternativa exige una enmienda y hoy es ejecutable en un caso de quince (§5).
- **`GI-D3` · si la hemorragia digestiva declara ganancias ácido-base.** Esto añade la mitad de la publicación: la
  PaCO₂ ya existe entera y ya está publicada, su cobertura es 13 de 15, y los 2 negados son los de esta familia
  (§6). La recomendación (a) de `GI-D3` **se abarata**, porque los valores que habría que declarar ya corren en las
  otras cinco familias; que sean los correctos para ésta sigue siendo decisión docente.
- **«Qué parte del lactato de llegada es reversible».** La región publicada es la de 240 minutos y ninguno de sus
  tres testigos la cumple a 120 (§2); los casos que no pueden bajar son ocho de quince, no dos (§7).

Deudas nuevas: **`TD-700`** (el arribo de ACS dejó de declarar su fracción reversible), **`TD-701`** (el punto
comprometido de `τ_L` corre fuera de su banda y esa constante decide un signo), **`TD-702`** (la ganancia de la
alternativa está indefinida en catorce de quince casos).

### Dónde se detiene esto, y por qué es un resultado y no una interrupción

**El lactato no se puede cerrar hasta que `GI-D5` se resuelva** —no tiene dónde aterrizar—, y esta medición añade que
**resolver `GI-D5` es necesario pero no suficiente**: aunque el valor tuviera destino, a los 60 minutos el número que
el residente leería sería **el mismo** para un paciente transfundido y para uno que sigue sangrando (§1), y con la
declaración de hoy **nunca** bajaría (§3). Cerrar el lactato exige las **tres** decisiones a la vez —dónde aterriza,
de qué se produce, y desde dónde puede bajar— y **ninguna de las tres es una medición**.

La PaCO₂, en cambio, **no está esperando ninguna decisión para existir**: está calculada y publicada. Lo que espera
es `GI-D3` para ser legible en la familia que importa, y `GI-D5` para tener destino. Por eso esta etapa **no
construyó ninguna capa nueva para ella**, que es lo que el encargo pedía decir si así era.

Ninguna magnitud se propone en todo este expediente.

---

## 9. Verificación

- `test_phase9_observables.py`: **58 pruebas, verdes, 37,7 s**. Los controles negativos muerden **de uno en uno**
  (demostrado por mutación, sección K y guardas `j1`/`j2`), cada uno con su control positivo.
- `python3.11 run_regressions.py`: **56/56 activas**.
- Censo de módulos raíz: **370**, sin mover (la capa lleva prefijo `test_`).
- Bloques obligatorios que el selector pide para este diff (`test_verification_blocks_analysis.bloques_para`):
  sólo **regresiones**, porque el diff toca únicamente módulos `test_*` de la raíz y `docs/`.
- Las dos rojas conocidas y **no relajadas** del repositorio se reproducen **idénticas** en un `git worktree` del
  commit base `2298569b` y en esta rama, y no se tocaron: `test_i6_every_family_computes_the_same_thing_in_both_implementations[acs]`
  de `test_phase2_amendment_5_unset_invariance.py` (`TD-611`, roja sólo con la vista previa de certificación; sin ella
  queda saltada) y `test_l5_the_live_development_gi_authority_does_not_open_on_this_branch` de
  `test_phase3_competency_e2e.py` (`TD-614`, roja con y sin vista previa).
- **Otras fallas previas halladas al reutilizar material, clasificadas en un `worktree` aparte del commit base y no
  con `git stash`:**
  - `test_lactate_production_clearance.py`: **5 fallas de 22**, idénticas en base y en esta rama. Causa diagnosticada
    aquí por primera vez: el arribo de ACS (`TD-700`).
  - `test_phase5_gi_oxygen_cascade.py` con la vista previa de certificación: **29 fallas de 30**, todas por
    `test_gi_consciousness_response.py:50`, que pide `profile("committed")` — la contradicción abierta de `TD-660` /
    `TD-680`, que este encargo tiene **prohibido** resolver. Consecuencia práctica: el arnés publicado del término de
    producción (`test_gi_oxygen_cascade.flow_driven_alternative`) **no corre hoy**, y por eso esta etapa midió lo
    mismo por su cuenta pidiendo el punto **por su constante**.
  - Ninguna de las dos se tocó, y ninguna es una regresión de este trabajo.
