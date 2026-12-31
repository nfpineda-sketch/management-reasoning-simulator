# Fase 14 · El trauma con shock hemorrágico en el núcleo común

**Rama `phase-14-next-family`. 2026-12-31. `TD-1100` y `TD-1101`.**

Documento **escrito a mano**: no lo genera ningún módulo y no tiene guarda byte a byte. Las cifras que contiene salen
de `test_trauma_family.py`, `test_remaining_families_analysis.py` y `test_gi_observables_reach.py`, que son los que
las comprueban. Si una cifra de aquí y una prueba no coinciden, **manda la prueba**.

Nada de lo que sigue certifica una enmienda, valida fisiología, elige una magnitud ni amplía ninguna autoridad.
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y el adaptador nuevo tiene `live = False`.

---

## 1 · Medir antes de elegir

La primera tarea del encargo no era integrar una familia: era **medir cuál**. El censo que había estaba vencido.

| pregunta | respuesta medida |
|---|---|
| familias del banco | **12** |
| adaptadores registrados antes de este ciclo | **10** |
| familias **sin** adaptador | **2**: `renal_colic` y `trauma` |
| familias vivas | **2**: `gi_bleed`, `opioid` (sin cambio) |

`docs/PHASE5_SEVENTH_FAMILY.md` cerró el 2026-12-23 con «no hay séptima familia» y puso a `trauma` entre las que «no
estrenan ningún mecanismo común». Cuatro adaptadores se registraron el **2026-12-28**, después de ese cierre, así que
el conjunto de candidatas se había reducido a dos sin que nadie volviera a mirarlas.

### La compuerta decide, no la preferencia

`test_next_family_analysis.distinguishable_managements` pide que algún arribo ofrezca al menos **dos** cursos que la
sala distinga de esperar. Sobre las doce familias:

| manejos distinguibles | familias |
|---|---|
| **3** | `anaphylaxis`, `asthma`, **`trauma`** |
| **2** | `bradycardia`, `gi_bleed`, `opioid`, `pneumonia`, `pulmonary_edema` |
| **1** | `hypoglycemia`, `pulmonary_embolism`, **`renal_colic`** |
| **0** | `acs` |

De las **dos** candidatas, la compuerta **acepta** al trauma y **rechaza** al cólico renal. Y la aceptada tiene más
pluralidad que `gi_bleed`, que hasta hoy era la **única** familia con pluralidad demostrada y la razón por la que 121
de 132 planos de oportunidad quedaban incompletos por un solo motivo.

En `trauma`, los 3 son de `trauma_limb_hemorrhage_27m`; el hemotórax da 1. Eso no descalifica al caso: la compuerta
pide **un** arribo con pluralidad, no todos.

---

## 2 · Qué estrena esta familia

### El déficit de volumen de llegada **explícito**

`clinical_core.derived.arrival_volume_deficit` devolvía `None` para **todos** los casos anclables del banco. No era un
defecto: el núcleo lo dice de sí mismo —«not declared: no euvolemic reference, so no explicit volume deficit»—. Falta
`Anchors.reference_preload_fraction`, y ninguna familia la declaraba.

El trauma es la **primera** que la declara, y puede hacerlo porque su sala **sí** tiene una cifra de llegada escrita
por un autor: `trauma_hemorrhage.py` publica `arrival_deficit` = 0,14 y 0,16. Barridos los bloques de motor de las
doce familias, ese campo es el **único** déficit de volumen de llegada escrito por un autor en todo el banco.

La referencia se deriva por álgebra sobre la **propia** curva del núcleo, sin elegir nada:

```
R = 1 − (1 − p) · exp(−déficit_mL / escala)
```

y cierra exactamente: **700,0 mL** y **800,0 mL**, con ida y vuelta. (Con el testigo `LOW`: R = 0,7841447382854602 y
0,808553557012444.)

### Qué **no** estrena

El hueco de la **frecuencia cardíaca de llegada** no se movió ni un bpm:

| caso | FC predicha | FC declarada | diferencia | señal aguda |
|---|---|---|---|---|
| `trauma_limb_hemorrhage_27m` | 86,10 /min | 132 /min | **−45,90** | **0,0** |

La señal aguda lee la **entrega de oxígeno**, no el volumen, así que declarar un déficit de volumen no la alimenta, y
`arrival_delivery_ratio` / `arrival_oxygen_debt` siguen sin declararse. La frecuencia de llegada **no es promovible
por declaración**: eso ya estaba medido para GI y sigue valiendo aquí.

---

## 3 · Qué se integró, y con qué cifras

`phase5_families/trauma_haemorrhage.py`, **fuera** de `clinical_core/`:

* `TraumaHaemorrhage` (módulo de enfermedad) — emite **un** `BloodFlow(BloodProcess.WHOLE_BLOOD_LOSS, …)`;
* `HaemorrhageControl` y `TranexamicAcid` — contribuyentes de **señal**, que no escriben nada.

**Todas** las cifras son de la sala, ninguna se eligió aquí:

| cifra | valor | de dónde |
|---|---|---|
| tasas por fuente | externa 145 · torácica 70 · pélvica 55 · abdominal 48 mL/min | `trauma_hemorrhage.BLEED_ML_PER_MIN` |
| residual tras el control | externa 0,0 · pélvica 0,35 · torácica 0,55 · abdominal 1,0 | `RESIDUAL_AFTER_CONTROL` |
| medidas de control | torniquete 1,0 · presión directa 0,75 · empaquetado 0,75 | `MEASURE_CONTROL` |
| ácido tranexámico | −12 %, ventana 180 min | `TXA_REDUCTION`, `TXA_WINDOW_MIN` |

La regla de `TD-31` se conserva entera: **cuenta el mejor control, nunca una suma**.

`TraumaAdapter` queda registrado con `live = False`. Sus cuatro llamadas (`anchors`, `writers`, `profile`,
`snapshot`) pasan por `fam.require_point`, y el censo por AST de `test_adapter_point_contract.py::test_d3` subió de
**40** a **44** llamadas guardadas. El testigo de la región se llama `preload_witness` a propósito, para **no** añadir
un cuarto significado al atributo `witness` —que es exactamente el defecto que `TD-865` midió—.

### Lo que el núcleo **no** reproduce

La sala calcula el shock por una regla de tres sobre un déficit fraccional (`SHOCK_SBP_AT_FULL`, `SHOCK_HR_AT_FULL`,
`SHOCK_CRT_AT_FULL`). El núcleo **no la copia**: la presión sale de la bomba y del tono, el relleno de la perfusión.
Una invariante lo **exige** (`check_the_room_equation_is_not_reproduced`), y una prueba por AST comprueba que ninguna
invariante nombra una magnitud de shock de la sala ni fija un valor flotante — es decir, que las invariantes **no
imponen una presentación clínica**.

### Las siete invariantes, separadas

**0 violaciones** sobre cada corrida que el núcleo deja completar, y un control positivo construido a mano que las
hace disparar. Son **siete**, no las once de la etapa 3B: aquéllas son de otra familia y de otro ciclo.

| invariante | clase |
|---|---|
| `pressure_follows_volume` | común |
| `refill_follows_perfusion` | común |
| `the_room_equation_is_not_reproduced` | común |
| `no_effect_before_its_cause` | común (lleva su causa aparte: el minuto del control) |
| `loss_is_not_undone` | común (lleva su causa aparte: el minuto de la transfusión) |
| `only_the_declared_sources_bleed` | de la enfermedad |
| `control_only_reduces` | de la enfermedad |

---

## 4 · La magnitud que queda sin identificar

**Dónde se sienta un arribo hipovolémico de trauma en la curva de precarga del núcleo.**

El punto comprometido del núcleo (`arrival_preload_fraction = 0,5`, que el propio núcleo declara `PROVISIONAL`/`TBD`)
da ~577 mL-eq de llenado. A 145 mL/min una herida arterial lo vacía en **4 minutos**, mientras la sala llega al paro
con un déficit del **50 %**, que son 2500 mL. Las dos escalas son inconmensurables, y la distancia tiene número: GI
pierde **2,5 mL/min**, el trauma **145** — un factor de **58**.

Por eso se declara `TRAUMA_ARRIVAL_PRELOAD_REGION` con **tres testigos transparentes** y `REGION_STATUS` dice, con
esas palabras, que **ningún testigo está elegido**.

Medido, con torniquete al minuto 4 en `trauma_limb_hemorrhage_27m`:

| | arribo | minuto 4 (sistólica) | 60 minutos |
|---|---|---|---|
| `LOW` | sbp 96,0 · FC 86,1 · relleno 4,0 s · lactato 4,4 · Hb 10,2 | **0,3** | completa |
| `CENTER_REFERENCE` | *idéntico* | **83,5** | completa |
| `HIGH` | *idéntico* | **95,4** | completa |

El arribo es **el mismo en los tres** y al minuto 4 hay **unos 95 mmHg** de separación. Elegir uno es **decisión
docente**: no se tomó. El volumen deja de caer en −576,41 y se recupera a −469,6; la Hb baja de 10,2 a 9,88 por
dilución del relleno transcapilar, que es lo que debe pasar.

---

## 5 · Dos hallazgos que son la enfermedad, no un defecto

**(1) Sin tratar, el núcleo detiene la corrida.** «effective output reached zero while a pulse is present…» al minuto
**5 / 13 / 22** (`27m`) y **9 / 26 / 47** (`41m`) para LOW / CENTER_REFERENCE / HIGH. `HIGH` aguanta **más** y cae
por **otra** razón: no el gasto efectivo en cero, sino la guarda del volumen compartido (V fuera de [−3000, 3000]).
Las dos razones son del núcleo y ninguna es terminal: son el final de la corrida, no la muerte del paciente. Consecuencia medida aguas abajo: `anchorable_by_the_development_rule` suma **dos** rechazos
`UnresolvedBoundary` y `reachable_by_the_development_rule` sigue en **25** y no en 27 — ese sondeo corre 5 minutos
**sin tratar**, y un paciente que pierde 145 mL/min no llega.

**(2) Con drenaje al minuto 8, el hemotórax no se salva: gana tiempo.** Porque
`RESIDUAL_AFTER_CONTROL["thoracic"] = 0,55` de la propia sala deja la fuente abierta. Medido, el drenaje **sí mueve el
reloj** y no lo detiene: `LOW` sigue cayendo al minuto 9 (igual que sin tratar), `CENTER_REFERENCE` pasa de **26 a 42**
—dieciséis minutos ganados— y `HIGH` **completa los 60**. Es el punto docente que la sala ya enseña: «el tratamiento es
un teatro que este motor no tiene», y aquí se ve con número: drenar reexpande y **no** controla la fuente.

Ninguno de los dos se «arregló». Arreglarlos sería elegir una magnitud o inventar una hemostasia.

---

## 6 · Lo que **no** se hizo

* **La compresión pulmonar del hemotórax y su reexpansión.** El escritor emite un solo flujo y el agua pulmonar **no
  tiene escritor**: la SpO₂ del núcleo **no se mueve** con el drenaje, y está medido. La fila `AMENDMENT_6_THORACIC`
  de la matriz de promoción decía «no como paciente completo: la familia `trauma` no tiene adaptador»; **la razón
  cambió y la respuesta no**, y la fila se reescribió para decir lo que hoy es cierto.
* **El cólico renal.** La compuerta lo rechaza con 1 manejo distinguible en sus dos arribos. Abrirlo exigiría o una
  segunda intervención que la sala distinga, o una decisión docente sobre la compuerta. Es la **única** familia del
  banco que queda sin adaptador.
* **Elegir el testigo de la región de precarga.** Decisión docente.
* **Nada en `clinical_core/`, el lector, las concesiones, las instantáneas, los baselines ni ningún registro sellado
  anterior.** `docs/revision/` creció en **uno** y el índice en **una** entrada (175).

---

## 7 · Los observables de GI que faltan (`TD-1101`)

El panel de `candidate_lab/bedside.py` **no se movió**: sigue en **9 gobernados enteros / 12 producidos / 15
representados**, de 17 campos. Las cuatro clases que el encargo pide distinguir, medidas:

| clase | n | campos |
|---|---|---|
| producido **entero** por el núcleo | **9** | sbp, dbp, map, hr, spo2, respiratory_rate, crt, hemoglobin_g_dl, lactate_mmol_l |
| número del núcleo con **etiqueta heredada** | **3** | extremities, mental_status, peripheral_perfusion |
| **sigue dependiendo** del motor heredado | **1** | respiratory_support (el núcleo produce **otra cantidad**: la fracción, no el dispositivo) |
| **no representado** | **1** | work_of_breathing |
| el núcleo lo calcula entero y lo **rechaza para este perfil** | **3** | ph, pco2_mm_hg, bicarbonate_mmol_l |

### El gas: alcanzable, y lo único que falta es la decisión

| medición | resultado |
|---|---|
| familias que declaran la terna de P2K-2 | **10 de 11**, con **los mismos tres números** |
| el valor | `deficit_to_acid_gain` 0,16166666666666665 · `acid_clearance_tau_min` 120,0 · `acid_to_drive_gain` 2,0 |
| familia que la deja en `None` | **`gi_bleed`, la única** |
| el candidato que el **núcleo** validó para los dos casos de GI | **bit a bit esa misma terna** |
| casos en que el gas se **lee** | **25 de 28** |
| casos que lo **rechazan** con `CoreInvariantError` | **exactamente los dos de GI** |

`GI-D3` deja entonces de ser «tres ganancias sin declarar». La región tiene **un solo punto**, el punto **ya corre en
diez familias**, y declararlo movería **tres** campos y ninguno más: de 9/12/15 a **12 / 15 / 15**.

**No se declaró.** El mismo número en otra familia sigue siendo una **elección para ésta**; la declaración de estudio
ya publicada dice qué deja `GI-D3` **fuera** (mecánica respiratoria común, enlace hipoventilación → oxigenación); y el
testigo ya construido dice de sí mismo que **no es el gas del paciente**. Elegir es decisión docente.

### El trabajo respiratorio: no alcanzable, y el hueco no es de esta familia

Sobre 60 minutos **sin tratar** de cada caso de cada adaptador registrado:

| medición | resultado |
|---|---|
| `aux.respiratory_distress` idénticamente 0,0 | **23 de los 25** casos que corren |
| se mueve | **sólo neumonía** (0,5, sus dos casos) |
| familias que declaran `distress_to_respiratory_drive_gain` | **1** (neumonía, 1,5) |
| familias que declaran `distress_to_sympathetic_gain` | **0** |

Escritor y lector **coinciden**, y coinciden en **una sola** familia, que no es ésta. Aun ahí el campo seguiría sin ser
alcanzable, porque el núcleo **no declara ninguna regla** distrés → esfuerzo visible: lo dice su propio módulo, «no
WOB mapping exists». Lo que cerraría el campo, en orden: **un escritor** del canal en la familia, **un lector**
declarado y **una decisión docente** sobre la regla. Ninguna de las tres es una medición.

### Conclusión, sin forzar ninguna cifra

De los **cinco** campos que no son `COMMON_CORE_SHADOW`: **tres** son alcanzables hoy sin inventar nada y están **a una
decisión docente**; **dos** no lo son por falta de mecanismo — uno porque el núcleo no tiene la regla, el otro porque
la cantidad pedida no es la que el núcleo produce. **17/17 no es alcanzable en este ciclo. 12/17 gobernados enteros
sí lo es, y la llave no está en este repositorio.**
