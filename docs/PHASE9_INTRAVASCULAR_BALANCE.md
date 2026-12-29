# El balance intravascular efectivo: las ocho cantidades, y el paciente que se transfunde y empeora

**Encargo que lo autoriza:** puntos 4 y 5 del mandato del 2026-12-29. Punto 4, literal: «La respuesta del paciente
debe depender del **estado fisiológico y del balance intravascular efectivo**, no simplemente de que se haya
registrado una orden. […] **No fuerces una mejoría por transfusión si el sangrado y el estado fisiológico explican
que el paciente continúe deteriorándose.** Este principio queda aprobado. **Las magnitudes no fundamentadas
permanecen como candidatas.**» Punto 5: «El motor heredado **no es la verdad fisiológica**. No calibres el núcleo
para imitar un resultado heredado incorrecto.»

**Rama:** `phase-9-intravascular-balance`, desde `01e61a07`. **Capa:** `intravascular/` (paquete, apagado por
omisión). **Medición:** `test_intravascular_balance_analysis.py`. **Aserciones:**
`test_phase9_intravascular_balance.py`.

**Qué NO hace esta etapa.** No transfiere ninguna autoridad, no abre ninguna concesión, no toca ninguna bandera
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), **no elige ni calibra ningún parámetro**, no cambia lo que ve
el residente, no edita `clinical_core/`, el lector, `validation/`, los baselines, `clinical_cases.py`, `app.py`,
`perfusion_view/`, las concesiones, las instantáneas ni ningún registro sellado, no llama a ninguna IA, no toca la
red y no inicia el piloto. **Ninguna persona docente ha revisado ninguna de las diez trayectorias.**

---

## 1. El inventario, que es lo primero porque decide si hace falta una enmienda

El mandato lo prohíbe expresamente: no se abre una enmienda para lo que se resuelva integrando cantidades ya
representadas. Así que antes de declarar nada faltante, **el inventario**, comprobado campo por campo contra el
núcleo y no escrito a mano:

| # | Cantidad del mandato | Dónde vive hoy | De dónde se lee exactamente |
|---|---|---|---|
| 1 | déficit de volumen previo | **núcleo** | `Anchors.preload_fraction` · `reference_preload_fraction` · `derived.arrival_volume_deficit` |
| 2 | pérdida activa | **núcleo** | `BloodState.shed_ml` · `GIHaemorrhage.blood_loss_ml_per_min` × `bleeding_fraction` |
| 3 | volumen administrado | **núcleo**, en el registro interno del contribuyente | `intervention:*.delivered_ml` · `delivered_units` |
| 4 | **volumen efectivamente retenido** | **núcleo** | `BloodState.volume_ml`, de los cinco procesos |
| 5 | relleno transcapilar | **núcleo** | `BloodState.refill_ml` (`PLASMA_REFILL`) |
| 6 | capacidad de transporte de oxígeno | **núcleo** | `BloodState.red_cells` · `CoreState.hb` |
| 7 | perfusión resultante | **núcleo** | `Derived.output_rel` · `delivery_rel` · `crt_s` |
| 8 | control de la fuente | **núcleo** | `disease_module:*.controlled_at` · `bleeding_fraction` |

**Las ocho existen en el núcleo común. Ninguna falta, ninguna es sólo del heredado y ninguna necesita una
enmienda.** Los cinco procesos que mueven la circulación están declarados y son exactamente cinco:
`whole_blood_loss`, `crystalloid_in`, `crystalloid_out`, `red_cell_transfusion`, `plasma_refill`.

**Lo que sí faltaba, y no es una cantidad: el CRUCE.** El volumen **administrado** vive en el registro interno del
contribuyente y el **retenido** en el libro de la sangre, y **ningún módulo del repositorio los leía juntos**. Eso
es una integración, no fisiología nueva, y es lo que esta capa hace.

**Lo que esta capa no puede decir, y queda escrito.** La pérdida activa sale del volumen circulante **común**, no
de una ruta: después del primer minuto de hemorragia no existe «cuánto queda de este litro». La retención por ruta
que se reporta es la **contribución** de la ruta al volumen circulante, y la pérdida se reporta aparte, al nivel
del pool, que es donde ocurre.

---

## 2. El volumen efectivamente retenido, y la asimetría que el núcleo ya tiene

Medido sobre el brazo combinado (1 L de salino + 2 unidades), **idéntico al mililitro en los dos pacientes**:

| minuto | cristaloide retenido | de lo administrado | glóbulos retenidos | de lo administrado | relleno | derramado | **neto** |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 15 | 108,04 mL | **10,80 %** | 150,0 mL | **100 %** | 0,00 | 37,5 | +220,54 |
| 30 | 85,20 mL | 8,52 % | 300,0 mL | 100 % | 0,00 | 75,0 | +310,20 |
| 60 | 62,95 mL | 6,30 % | 600,0 mL | 100 % | 0,00 | 150,0 | +512,95 |
| 120 | 51,75 mL | **5,18 %** | 600,0 mL | 100 % | 0,00 | 300,0 | +351,75 |
| 240 | 50,03 mL | **5,00 %** | 600,0 mL | 100 % | 0,00 | 600,0 | +50,03 |

**Tres cosas, y las tres son del núcleo tal como está:**

1. **El cristaloide tiene modelo de retención y los glóbulos no tienen ninguno.** `fluids.Crystalloid` declara
   `effective_ml_per_ml` (0,125), `transient_share` (0,6) y `leak_tau_min` (30), de modo que de un litro entran
   125 mL y el 60 % de ellos se redistribuye: el valor asintótico es **50,0 mL exactos**, y el integrado a los 240
   minutos da 50,03. `fluids.PackedRedCells` declara volumen por unidad (300 mL) y concentración de la unidad, y
   **ningún parámetro de retención**: cada mililitro transfundido se retiene por construcción. La asimetría —**20
   a 1 por mililitro**— se **declara, no se corrige**: corregirla sería elegir una magnitud (`C-D12`).
2. **El relleno transcapilar vale exactamente cero en todos los minutos de todos los brazos con el volumen
   repuesto**, y sólo actúa por debajo de la llegada. No es una suposición: está medido, y la condición está en el
   propio núcleo (`derived.plasma_refill`: «only while the circulation is below arrival»).
3. **Los dos pacientes dan el mismo libro**, al mililitro, en los cinco brazos: la firma de un mecanismo común y no
   de un ajuste por caso.

**Las tres magnitudes del cristaloide y el volumen por unidad son `CANDIDATE`:** salen del motor de familias
heredado por el adaptador certificado (`family_engine.GI_BLEED`, literales `0,00015` · `0,6` · `30,0` y `0,36`
convertido a 300 mL), **no están validadas clínicamente** y esta etapa no las toca.

---

## 3. Transfundir y seguir deteriorándose: existe, y no hace falta ninguna magnitud nueva

El principio aprobado exige que esto pueda pasar. **Pasa**, y se alcanza por un camino que no cambia un solo
parámetro: la misma tasa publicada, la misma dosis, leída **más allá del horizonte publicado de 120 minutos**.

| brazo | minuto | neto respecto de la llegada | rama de **balance** | rama de **historia** |
|---|---:|---:|---|---|
| 1 unidad | 120 | **+0,00 mL** | `UNCHANGED` | `IMPROVED` |
| 1 unidad | **240** | **−150,86 mL** | **`DETERIORATED`** | `MIXED` |
| 2 unidades | 120 | +300,00 mL | `IMPROVED` | `IMPROVED` |
| 2 unidades | **240** | **+0,00 mL** | `UNCHANGED` | `IMPROVED` |

**Los dos pacientes coinciden exactamente.** El punto de equilibrio es `dosis × volumen por unidad ÷ tasa`:
300 ÷ 2,5 = **120 minutos** para una unidad y 600 ÷ 2,5 = **240** para dos, y el cruce medido cae en ese minuto
al mililitro (`net` cruza cero entre el 240 y el 241, con 1,1 × 10⁻¹³ mL de residuo).

**Por qué el paciente publicado siempre mejora, y no es que se fuerce la mejoría.** Con la dosis canónica de la
etapa 3B (2 unidades) y la tasa publicada (2,5 mL/min), el **horizonte publicado es la mitad del punto de
equilibrio**. No es una mejoría forzada: es el balance, y en cuanto el reloj pasa de 240 el mismo paciente
empeora.

**Y moviendo el único eje del brazo —la tasa— el signo cambia exactamente donde la relación dice** (2 unidades,
minuto 120, los dos pacientes):

| tasa (mL/min) | punto de equilibrio | neto a 120 min | rama de balance | PAM del varón |
|---:|---:|---:|---|---|
| 2,50 | 240 min | +300,00 | `IMPROVED` | 65,3 → 102,0 |
| 3,75 | 160 min | +150,00 | `IMPROVED` | 65,3 → 85,3 |
| **5,00** | **120 min** | **+0,00** | **`UNCHANGED`** | **65,3 → 65,3** |
| 6,25 | 96 min | −90,93 | `DETERIORATED` | 65,3 → 51,3 |
| 7,50 | 80 min | −194,85 | `DETERIORATED` | 65,3 → 33,4 |
| 10,00 | 60 min | — | la corrida **se detiene** en el minuto 111 | — |

**Qué haría falta para que no mejore, dicho como relación y no como cifra:**
`dosis × volumen por unidad < tasa × fracción residual × minutos`. **Cuál de los cuatro términos mover es la
decisión clínica** (`C-D13`), y este estudio no la toma: ninguno de los cuatro está aprobado.

**La celda que enseña las dos mitades del principio a la vez.** Mujer de 72 años, tasa 6,25, minuto 120: la rama de
balance es `DETERIORATED` y la de historia es `IMPROVED`. Presión y perfusión peores que a la llegada **mientras**
la entrega, la hemoglobina y la deuda están mejor. Es exactamente «transfundida, capacidad de transporte repuesta,
y siguiendo desangrándose», y ningún número único lo diría.

**El núcleo se niega a mentir cuando se queda sin gasto.** Con la tasa más alta del barrido la corrida del varón se
detiene en el minuto 111: «el gasto efectivo llegó a cero con pulso presente y sin transición terminal declarada».
El mismo mecanismo detiene el brazo sin tratar en el **minuto 192** y el de un litro de salino en el **225**: un
litro de cristaloide **aplaza 33 minutos** ese momento y no cambia nada en el horizonte. La mujer de 72 años llega
a los 240 en los cinco brazos.

### 3.1 Las dos ramas, medidas y no declaradas

Con el balance de vuelta a **cero** (una unidad, minuto 120), comparado con la llegada:

| vuelve exactamente a la llegada | no vuelve |
|---|---|
| `sbp`, `dbp`, `map`, `output_rel`, `crt_s` — peor desviación **0,00** en el varón y **2,84 × 10⁻¹⁴** en la mujer | `delivery_rel` **+0,14 / +0,15**, `hb` **+0,936 / +0,957 g/dL**, deuda **−99,3 / −49,0**, `lactate`, las dos frecuencias |

Es decir: **la presión y la perfusión son función del volumen efectivamente retenido y de nada más que este brazo
moviera; el transporte y el estado metabólico llevan la historia.** Las dos mitades del enunciado del mandato están
las dos vivas, y no se promedian: un resumen único escondería la que importa.

**El control de robustez: los tres rincones del perfil.** La rama de balance vuelve a la llegada en los **tres**
rincones (`committed_default`, `lower`, `upper`) y en los **dos** pacientes — seis de seis, peor desviación
2,84 × 10⁻¹⁴ — así que **el resultado es estructural y no depende de ninguna magnitud sin elegir**. Y dentro de la
rama de historia hay dos niveles, que a quien decide le dicen qué mueve qué:

- **igual en los tres rincones:** `delivery_rel` y `hb`, que salen del puro libro de la sangre;
- **dependiente del rincón:** la deuda y las dos frecuencias en magnitud, y **el lactato hasta en el signo**
  (−1,69 / −2,79 en el comprometido y el inferior, **+2,98** en el superior, varón de 57 años). Es la misma
  cuestión del término de producción del lactato que `docs/PHASE5_GI_CLOSURE.md` §6.1 dejó medida y sin adoptar.

---

## 4. El punto 5 aplicado a una garantía concreta

### 4.1 Las cuatro categorías, medidas sobre el libro del volumen retenido

El núcleo declara él mismo la conversión entre su libro y el del motor heredado
(`clinical_core.comparison.VARIABLES['V_ml_eq']`, clase **`exact`**: `(1 − circulation) × 300/0,36`). Corrida sobre
las **diez trayectorias** y **2 345 minutos**:

- **equivalencia técnica entre dos lectores de una misma fuente** — en los brazos donde el neto nunca baja de la
  llegada (`two_units`, `combined`) los dos libros coinciden con una brecha peor de **9,4 × 10⁻¹³ mL-eq**: los
  cuatro procesos que los dos motores comparten dan exactamente lo mismo;
- **diferencia fisiológica deliberada y fundamentada** — donde el neto baja de la llegada la brecha llega a
  **169,8 mL-eq**, y **restado el relleno transcapilar el residual es 2,2 × 10⁻¹¹ mL-eq en los 2 345 minutos**.
  Es decir: **toda** la divergencia del libro es un mecanismo que el núcleo tiene y el motor heredado **no tiene en
  absoluto**;
- **regresión verdadera** — ninguna;
- **invariancia de casos no afectados** — fuera de esta medición: la vigilan las guardas de invariancia.

### 4.2 La garantía que confunde las dos primeras con la tercera

`runtime_shadow._classify` y, encima, `runtime_shadow_evidence.readiness`, que **bloquea** la preparación de la
integración. Censo corrido sobre el clasificador real de `gi_bleed`:

| clase | variables | ¿bloquea? | fundamento que la concede |
|---|---|---|---|
| `EXPECTED_ARCHITECTURAL_DIVERGENCE` | `sbp` `dbp` `map` `hb_g_dl` `lactate_mmol_l` `respiratory_rate` | **no** | el *golden* la declara en **sus 20** escenarios |
| `PARTIALLY_EXPLAINED_DIVERGENCE` | `crt_s` (18/20) · `hr` (19/20) · **`V_ml_eq` (10/20)** · `consciousness_level` (1/20) | **sí** | — |
| `UNEXPECTED_STRUCTURAL_DIVERGENCE` | **`spo2`** · `D` · cualquier nombre nuevo | **sí** | — |
| `SAFETY_CRITICAL_DIVERGENCE` | `pulse_present` · `rhythm` | **sí** | — |

**Las dos cantidades centrales de esta línea bloquean.** `V_ml_eq` es el **volumen efectivamente retenido**, el
corazón del principio aprobado, y toda su divergencia es el relleno. `spo2` es la que `C-D3` mantiene
**deliberadamente** inmóvil, y es la única manera en que el repositorio puede decirlo: bloqueando.

**Dónde está exactamente la confusión.** La única clase que no bloquea se llama «arquitectónica», no
«fisiológica», y los únicos fundamentos que `_classify` acepta son: que el *golden* ya declarara la diferencia, que
la ganancia del mecanismo valga cero (`PARAMETER_DISABLED`) o que no haya valor (`BOUNDARY`). **Ninguno de ellos es
«una persona docente decidió que esta diferencia es la correcta».** Probado mecánicamente y no prometido: la firma
de `_classify` es `(variable, core_value, family)` y sus únicas llamadas son `_disabled`, `golden_explained`,
`golden_partial` y `golden_scenarios`. **No hay parámetro por donde una decisión pueda entrar.** Y el *golden* es un
artefacto sellado del cierre de la Fase 2, anterior a cualquier revisión docente: la única salida que la garantía
ofrece es editar precisamente lo que no se puede editar.

**Lo que NO es la confusión, y conviene decirlo:** el propio texto del repositorio es correcto donde lo dice
(`NO_GOLDEN`: «the legacy engine is not a baseline here, and it is never a calibration target»), y la separación
entre `exact` y `display` de `comparison.py` está bien hecha. La confusión no es de intención: es que **a la tercera
categoría del mandato le falta una clase**.

### 4.3 La revisión versionada, conservando la histórica

`intravascular/divergence.py` es un **lector sucesor**, no un parche:

- **no toca `runtime_shadow`, no lo importa y no cambia ninguna de sus clases**: el llamador entrega el
  clasificador original y todo lo que el sucesor no reclasifica **cae a él literalmente**;
- **añade exactamente una clase**, `DELIBERATE_PHYSIOLOGICAL_DIFFERENCE`, y la concede sólo con **cuatro**
  condiciones cumplidas a la vez: una **decisión** docente que la declare, la **dirección comprometida de
  antemano**, un **fundamento** (`PUBLISHED` o `DECLARED_MODELLING`, y no hay un tercero) y la referencia de una
  **revisión docente** de una trayectoria que la lleve. Hay una **quinta mordida**, que no es de la entrada sino de
  la medición: si la dirección medida **contradice** la declarada, no se concede;
- **el registro está vacío**, y es lo honesto: declarar una diferencia es una decisión docente. Con el registro
  vacío el sucesor devuelve, **en las quince variables del censo**, exactamente lo mismo que el histórico.

Cada condición muerde sola, probado una a una, y el mecanismo se demuestra con **controles positivos** —uno
genérico y uno sobre el caso real de esta línea (`V_ml_eq` con el relleno como fundamento)—, no poblando el
registro. Y un sucesor **no puede sustituir** a la garantía histórica: sin ella levanta.

---

## 5. El paquete de trayectorias para la decisión clínica

`GI_INTRAVASCULAR_BALANCE_TRAJECTORIES_V1`: **diez trayectorias** (dos pacientes × cinco brazos), cada una como
**un cuadro clínico entero** —nueve variables con lo que cada motor pone, las ocho cantidades por minuto, la
hemoglobina y la deuda— agrupadas en **tres preguntas**, y el mandato de reanudación prohíbe expresamente pedir
magnitudes aisladas, así que **ninguna de las tres pide una cifra**:

| | pregunta | trayectorias | minuto |
|---|---|---|---:|
| **Q1** | Una unidad a la tasa publicada deja al paciente, a las dos horas, **exactamente** en la presión, el gasto y el relleno de su llegada, con la hemoglobina y la entrega mejores. ¿Es ése el paciente correcto? | `one_unit` × 2 | 120 |
| **Q2** | El mismo paciente a las cuatro horas: transfundido y **peor** que a su llegada. ¿Es ése el paciente correcto, y es correcto que la presión siga al balance mientras el lactato y la hemoglobina siguen a la historia? | `one_unit` × 2 | 240 |
| **Q3** | Un litro de salino retiene el **5 %** y aplaza **33 minutos** el momento en que el varón deja de tener gasto. ¿Es ése el paciente correcto, y es correcto que los glóbulos no tengan ninguna pérdida de retención frente al cristaloide? | `crystalloid_1l` y `untreated` × 2 | 120 |

**Un dato de Q1 que conviene ver antes de juzgarla:** al minuto 120 **los dos motores muestran exactamente los
valores de llegada** (la sala: 88/54, PAM 65, relleno 5,0 s, FC 124, «Alert»; el núcleo: PAM 65,333 y relleno
5,000). El residente que transfunde una unidad y revisa la presión a las dos horas no ve ningún cambio **en los dos
motores**, y la hemoglobina ha subido casi un gramo. La pregunta clínica es si eso es lo que debe enseñar.

**El paquete lleva su propia huella** (`sha256`, reproducible) y **no es un registro sellado de `docs/revision/`**:
sellarlo exigiría mover el digesto fijado de las entradas de `HISTORICAL_RECORD_INDEX.json`, que es un recurso
compartido entre líneas de trabajo del mismo día. Se dice así a propósito. **No está cableado a ninguna pantalla y
ninguna persona docente lo ha revisado: la lectura humana está en cero.**

---

## 6. Lo implementado, lo efectivamente probado y lo pendiente

| | |
|---|---|
| **Implementado** | `intravascular/` (apagado por omisión, sin importar nada del repositorio): las ocho cantidades declaradas y leídas, la retención por ruta, el punto de equilibrio como relación, el deterioro por ramas, la compuerta de escritura y la revisión versionada del clasificador de divergencia |
| **Efectivamente probado** | el inventario campo por campo contra el núcleo; la retención por ruta en diez trayectorias; el relleno en cero con el volumen repuesto; el punto de equilibrio exacto y el cambio de signo en el minuto que la relación dice; la rama de balance volviendo a la llegada en los tres rincones y los dos pacientes; la equivalencia de los dos libros y que toda su divergencia es el relleno (2 345 minutos, residual 2,2 × 10⁻¹¹); el censo del clasificador; que el sucesor con el registro vacío devuelve lo mismo que el histórico; que cada motivo de la compuerta y cada condición del sucesor muerden solos |
| **Pendiente** | `C-D12` (la asimetría de retención entre las dos rutas), `C-D13` (qué término del punto de equilibrio mover), `C-D14` (la clase que le falta a la tercera categoría del punto 5), y la revisión docente de las diez trayectorias |
| **No hecho a propósito** | ninguna magnitud elegida, ninguna concesión, ninguna autoridad, ninguna pantalla, ningún registro sellado nuevo, ninguna edición de `runtime_shadow` |

## 7. Limitaciones

1. **Nada está certificado.** El linaje activo (`PHASE2_AMENDMENT_7`) está en `CANDIDATE`, y por eso
   `the_active_core_lineage_is_not_certified` es uno de los cuatro motivos permanentes de la compuerta.
2. **Ninguna magnitud está aprobada.** Las tres del cristaloide, el volumen por unidad y la concentración de la
   unidad son provisionales en el propio núcleo; la escala absoluta de la tasa es `C-D7`, abierta a propósito.
3. **Ninguna revisión humana.** Cero trayectorias revisadas con el balance como lectura.
4. **Nada llega a una pantalla** ni cambia lo que el residente ve.
5. **La retención por ruta no es atribuible después del primer minuto de hemorragia**, y el paquete lo dice en
   cada fila en vez de esconderlo.
6. **El brazo de deterioro por tasa sustituye un parámetro del caso** con `dataclasses.replace`, sin editar
   `clinical_core/`. Es el eje del brazo, no una elección: el estudio reporta el cruce y ningún valor preferido.
7. **El residual de 2,2 × 10⁻¹¹ mL-eq** es ruido de coma flotante del integrador, no una tolerancia clínica.
