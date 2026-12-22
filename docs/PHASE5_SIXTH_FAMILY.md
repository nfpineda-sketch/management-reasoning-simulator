# La sexta familia clínica por el núcleo común: cuál es, medido, y qué estrena

**Qué es.** El censo que decide **cuál** es la sexta familia —no por intuición clínica ni por el orden del banco, sino
por la única medida que esta etapa puede aprovechar: **qué mecanismo común estrena**— y la migración en sombra de la
familia que gana, la **infección con compromiso respiratorio** (`pneumonia`).

**Qué no es.** Ni una calibración clínica, ni una familia viva, ni un adaptador registrado, ni una autoridad. Ninguna
persona docente ha revisado ninguna trayectoria de esta familia. Ninguna magnitud de aquí está elegida ni aprobada.

**Rama y base.** `phase-5-family6`, creada desde `origin/phase-5-integration` cuando esa cabeza era `4655774`. La
cabeza integrada **avanzó después** a `da10a49` (tres commits de otra línea), y `4655774` es antepasado suyo: esta
rama está detrás, no divergida, y no se rebasó porque rebasar no está autorizado en este encargo.

---

## 1 · El censo: las doce familias con las tres medidas al lado

`phase5_families/sixth_census.py`. Cada cifra sale del banco, del núcleo o de una medición ya publicada que se
**reutiliza**; ninguna se teclea.

| familia | casos | acciones definitivas | casos con fiebre | cursos que la sala distingue | acoplamientos comunes que estrenaría | ¿ya migrada? |
|---|---|---|---|---|---|---|
| `acs` | 6 | 3 | 0 | **0** | — | no |
| `anaphylaxis` | 2 | 4 | 0 | 3 | `respiratory_distress` | **sí** (5.ª) |
| `asthma` | 2 | 3 | 0 | 3 | `respiratory_distress` | no |
| `bradycardia` | 4 | 6 | 0 | 2 | **ninguno** | no |
| `gi_bleed` | 2 | 3 | 0 | 2 | — | **sí** (1.ª) |
| `hypoglycemia` | 3 | 3 | 0 | **1** | — | **sí** (3.ª) |
| `opioid` | 2 | 3 | 0 | 2 | — | **sí** (2.ª) |
| **`pneumonia`** | **2** | **3** | **2** | **2** | **`systemic_stress`, `oxygen_demand`, `respiratory_distress`** | **no** |
| `pulmonary_edema` | 2 | 3 | 0 | 2 | `respiratory_distress` | **sí** (4.ª) |
| `pulmonary_embolism` | 2 | 3 | 0 | **1** | `respiratory_distress` | no |
| `renal_colic` | 2 | 6 | 1 | **1** | `systemic_stress`, `oxygen_demand` | no |
| `trauma` | 2 | 5 | 0 | 3 | `respiratory_distress` | no |

**La regla del orden, escrita una sola vez** (`sixth_census.RULE`, y aplicada en ese orden):

1. la familia **no** está ya migrada;
2. su arribo lo ancla la regla certificada en al menos un caso;
3. **pasa** la compuerta de la secuencia única (mínimo dos cursos que la sala distinga de esperar);
4. estrena el mayor número de acoplamientos comunes sin estreno;
5. a igualdad, el mayor exceso de fiebre autorizado del banco.

**El resultado.** Candidatas que pasan la compuerta: `pneumonia` (3 estrenos), `asthma` (1), `trauma` (1). La
distancia no necesita interpretación. Descartadas, con su cifra:

| descartada | motivo medido | cifra |
|---|---|---|
| `acs`, `pulmonary_embolism`, `renal_colic` | `LA_COMPUERTA_DE_LA_SECUENCIA_UNICA_LA_RECHAZA` | 0, 1 y 1 cursos contra un mínimo de 2 |
| `bradycardia` | `NO_ESTRENA_NINGUN_MECANISMO_COMUN` | 0 entradas candidatas que la familia escriba |
| las cinco migradas | `YA_MIGRADA` | con el motivo de cada una |

**La tensión, dicha donde se produce.** Por la medida del estreno la segunda candidata sería `renal_colic`, que
estrena **dos** y es la otra familia del banco con una fiebre autorizada (38,9 °C) y la **única** que declara el
antipirético y la analgesia como acciones definitivas. La compuerta de la secuencia única la rechaza con **un** curso
distinguible. Las dos medidas no ordenan igual y esto se resuelve **por la compuerta**, que es la prohibición literal
del encargo, no por preferencia. Si docencia decidiera que esa compuerta no aplica a una familia de desarrollo en
sombra, `renal_colic` sería la siguiente y su primer estreno ya está escrito aquí: lo único que le falta es el
adaptador.

### 1.1 · Qué acoplamientos comunes seguían sin estreno

Los seis de la matriz ya publicada (`docs/PHASE3_MECHANISM_MATRIX.md` §2, **citados** y no recalculados), menos el que
la quinta familia estrenó:

| acoplamiento | ¿entrada candidata que una familia pueda escribir? |
|---|---|
| `vasodilatory_burden` | **estrenado por la 5.ª familia** (anafilaxia) |
| `systemic_stress` | **sí**: el núcleo nombra `glucose_to_stress`, `temperature_to_stress` y `pain_to_stress`, las tres «UNSET and not approved» |
| `oxygen_demand` | **sí**: `provenance.DemandModifier` dice de sí misma *«The factors themselves (sepsis, **fever**, seizure) are TBD»* |
| `respiratory_distress` | **sí**: el núcleo ya publica la región ordinal del trabajo respiratorio autorizado (`CANDIDATE_REGIONS`), con estado `ORDINAL_EVIDENCE_ONLY; WOB_NUMERIC_MAPPING_UNSET` |
| `collapse` | **no**: es la consecuencia terminal de un gasto críticamente bajo sostenido, no una entrada |
| `preload_congestion` | **no**: su entrada es el cruce de un volumen con una bomba sin reserva, que lo deciden el perfil y la orden |

Y la medida que convierte la fiebre en la entrada: de las tres entradas candidatas del estrés, el banco escribe un
**número** para dos —glucosa, que ya está anclada y leída por el término certificado de la hipoglucemia, y
temperatura— y para `pain_to_stress` **ninguno**. De las doce familias, **sólo dos** escriben una fiebre
(`pneumonia`: 39,1 y 37,8 °C; `renal_colic`: 38,9 °C en un caso) y **las dos estaban sin migrar**.

---

## 2 · La familia: la infección febril sobre el MISMO núcleo

`phase5_families/febrile_infection.py`. La arquitectura es la certificada, no una nueva: el par **escritor de la
enfermedad + señal del tratamiento** (P2P-1), el mismo del edema y el de la anafilaxia.

* **`FebrileInfection`** (`DISEASE_MODULE`) posee su fiebre y escribe **dos** consecuencias comunes: el estrés
  sistémico (`SystemicStressChange`) y un factor sobre la demanda de oxígeno (`DemandModifier`, de clase `disease`).
  No escribe la frecuencia cardíaca, ni la respiratoria, ni la presión, ni la saturación, ni el lactato.
* **`Antipyretic`** (`INTERVENTION`) **publica la señal y no escribe nada**. La infección la oye por la interfaz de
  señales del núcleo (`responds_to` / `heard`).
* **La caída de la fiebre la calcula la propia función de la sala**, `antipyretics.temperature` (decisión docente 14
  del 2026-09-21), llamada con un estado sintético: esta capa **no la reimplementa**, y una prueba lo comprueba
  comparando los dos resultados minuto a minuto.
* **El arribo** declara las dos entradas candidatas derivadas de **valores autorizados**: la temperatura del caso y su
  trabajo respiratorio. Ninguno de los dos números es de esta capa.
* **Lo que el núcleo no debe reproducir**, citado: `family_engine`, rama `pneumonia`, mueve la SpO₂ y la frecuencia
  respiratoria directamente desde su propio índice de pulmón. Aquí la fiebre produce una **causa** y lo observable lo
  produce la vía certificada. Que las dos trayectorias no coincidan es el contrato.

### 2.1 · Las órdenes: tres mapeadas y cuatro declaradas

| orden | qué hace | por qué |
|---|---|---|
| `antipyretic` | **mapeada**: la señal de familia | es la única orden que toca la fiebre |
| `oxygen` | **mapeada**: la vía común de oxigenación (`Oxygen`) | certificada |
| `fluid` | **mapeada**: el **mismo** núcleo de cristaloide que usa la hemorragia digestiva | declarado en `NOT_READ`: el núcleo de circulación propio de la neumonía de la sala no se lee |
| `antibiotics` | **hueco declarado** | ver §3.3 |
| `niv`, `intubation`, `bag_mask` | **hueco declarado** | `fam.NIV_GAP`, el mismo de los demás adaptadores |

Y lo que una orden mapeada lleva y el contribuyente **no** lee va en `NOT_READ`, nunca en silencio: del antipirético
no se leen el agente, la dosis ni la vía, porque la señal del núcleo no lleva carga útil y **cada señal es una dosis
de referencia**, exactamente como la reversión certificada del opioide y como la adrenalina intramuscular del ciclo
anterior.

### 2.2 · La región: cinco coordenadas y **una sola** magnitud nueva de verdad

Todas **provisionales** (`PROVISIONAL_EXPERIMENTAL_CANDIDATE_WITHOUT_AUTHORITY_AND_NOT_CLINICALLY_VALIDATED`).

| coordenada | región | centro | de dónde salen los extremos |
|---|---|---|---|
| `stress_per_degree_c` | [0,5; 2,0] | **1,0 · la identidad** | **la única cuyos extremos no son del núcleo**: la misma mitad y el mismo doble de la identidad con que el ciclo anterior acotó la única magnitud nueva de la familia distributiva |
| `stress_to_sympathetic_gain` | [0,05; 0,2] | 0,125 | los **dos sondeos declarados del propio núcleo**: `systemic_stress.SYMPATHETIC_GAIN` y `OTHER_GAIN` |
| `wob_region_position` | [0,0; 1,0] | 0,5 | **la región es del núcleo**: la posición es adimensional y su centro es el punto medio, que para el rótulo que estos dos casos escriben («Increased», región (0,0; 1,0)) **es** el representante del propio núcleo, 0,5 |
| `distress_to_respiratory_drive_gain` | [1,0; 2,0] | 1,5 | los **dos sondeos declarados del núcleo**: `respiratory_distress.RESPIRATORY_GAIN` y el primero de `OTHER_GAINS` |
| `demand_factor_per_degree_c` | [0,0625; 0,625] | 0,25 | **invertidos de la rejilla del núcleo**: los factores de demanda que el núcleo ya sondea por encima de 1 (1,1 · 1,4 · 2,0, de `lactate_adequacy.DEMAND_FACTORS` y `distributive_tone.DEMANDS`) puestos sobre el mayor exceso de fiebre que el banco escribe para esta familia (1,6 °C). **Ninguna cifra clínica se toma de ninguna parte** |

**Lo que se deja UNSET a propósito.** `distress_to_sympathetic_gain` no se declara: así el distrés llega **sólo** al
impulso respiratorio y el estrés **sólo** al blanco simpático, y las dos señales nunca escriben el mismo blanco. El
núcleo exige además su candidato común de mecánica para que un distrés de llegada lea el impulso (P2T-1A, M1), y
declararlo **no cambia nada por sí solo**: medido, la trayectoria con la mecánica encendida y apagada es idéntica.

Testigos `LOW` / `CENTER_REFERENCE` / `HIGH`, cada uno un extremo o el centro de las cinco coordenadas. **Ninguno
está elegido, calibrado ni aprobado.**

---

## 3 · Lo medido

### 3.1 · El estreno, con la procedencia del propio núcleo

Leído con la **misma** función con la que la matriz mide las diez corridas publicadas
(`test_mechanism_matrix_analysis.pathway_writes`), reutilizada y no reescrita. Testigo central.

| caso | corrida | lo que el núcleo firma en su procedencia |
|---|---|---|
| `pneumonia_46f` | sin tratar | `aux.oxygen_demand ← oxygen_demand` = **0,4** |
| `pneumonia_46f` | con antipirético | `aux.oxygen_demand ← oxygen_demand` = 0,725 · `aux.systemic_stress ← systemic_stress` = **1,3** |
| `pneumonia_83m` | con antipirético | `aux.oxygen_demand ← oxygen_demand` = 0,15 · `aux.systemic_stress ← systemic_stress` = **0,3** |

Y la precisión que separa medir de afirmar, publicada en la propia medición:

* **`oxygen_demand` es CAUSAL en toda corrida**: el factor se declara cada minuto;
* **`systemic_stress` es de LLEGADA hasta que algo mueve la fiebre**, y lo único del banco que mueve una fiebre es el
  antipirético. Con él, es causal;
* **`respiratory_distress` es de LLEGADA siempre**, porque no se declara ningún escritor de su evolución. Eso es un
  **hueco declarado**, no una omisión: el núcleo dice de la mecánica del trabajo respiratorio que es evidencia de
  orden y nada más, y la regla de la sala que lo movería (su propio índice de pulmón, +0,002/min) es un literal del
  motor y no una magnitud aprobada.

### 3.2 · Las dos consecuencias de la fiebre son separables

Ablación a ablación, con antipirético y bajo la reserva de extracción que §3.4 mide como la que alcanza la
trayectoria. Mayor diferencia contra escribir las dos:

| caso | se quita | FC | FR | lactato | relleno | deuda | estrés | demanda |
|---|---|---|---|---|---|---|---|---|
| `pneumonia_46f` | la demanda | 8,45 | 2,91 | 0,127 | 0,182 | 16,85 | **0** | 0,4 |
| `pneumonia_46f` | el estrés | 3,05 | 0 | 0 | 0 | 0 | 1,1 | **0** |
| `pneumonia_83m` | la demanda | 1,99 | 0,47 | 0,020 | 0,048 | 2,18 | **0** | 0,075 |
| `pneumonia_83m` | el estrés | 0,93 | 0 | 0 | 0 | 0 | 0,3 | **0** |

Cada ablación mueve **su** coordenada y deja la otra intacta: la fiebre tiene dos consecuencias en el núcleo común, no
una escrita dos veces. Y las dos llegan a la frecuencia cardíaca **por caminos distintos** —el estrés por el blanco
simpático, la demanda por el déficit de entrega—, que es lo que hace que la separación importe.

### 3.3 · El antibiótico no hace nada dentro del encuentro, y en los dos motores

* **En el núcleo**: la corrida con la orden es **idéntica** a la corrida sin ella, porque el antibiótico es un hueco
  declarado.
* **En la sala**: su propia latencia es de **60 minutos** y después actúa sobre los índices de pulmón y circulación
  del motor, para los que esta familia no tiene escritor común. La compuerta de la secuencia única **no lo distingue
  de esperar en ninguno de los dos arribos**: los dos manejos que la sala sí distingue son `fluid` y `oxygen`.

Esto no es un hueco que esta etapa dejara: es un hueco que **la sala tiene**, medido en la sala, y llenarlo exige una
magnitud que nadie ha escrito.

### 3.4 · Hasta dónde llega el estreno de la demanda: la frontera la pone el núcleo

El déficit efectivo es `max(0, demanda − entrega × reserva)`, de modo que **la reserva de extracción decide si un
factor de demanda declarado llega a ser un déficit**. Los perfiles comprometidos **no están de acuerdo** sobre ese
lector, y esta capa **no elige**:

| reserva | perfiles comprometidos que la declaran | deuda al final (`46f`) | ¿alcanza lo observable? | mayor diferencia observable (`46f`) |
|---|---|---|---|---|
| **1,0** | `gi_bleed` | 26,64 | **sí** | FC +12,16 · FR +4,63 · lactato +0,165 · relleno +0,182 |
| **2,5** | `acs`, `asthma`, `opioid`, `pulmonary_edema`, `pulmonary_embolism` | 0,0 | **no** | todo 0 |

**Hallazgo material.** Bajo el valor que cinco de los seis perfiles comprometidos declaran, el estreno escribe una
coordenada que el núcleo nombra en su procedencia y que **no alcanza nada observable**: es la misma clase de asimetría
que la matriz llamó «escribe y no se lee». Bajo el valor que declara el sexto, la **misma** fiebre llega a la deuda, al
lactato, a la frecuencia y al relleno capilar. Cuál de los dos es el correcto es una decisión del núcleo que nadie ha
tomado, y aquí queda abierta.

### 3.5 · «Comfort is not cure», producido por el núcleo y no por la ecuación de la sala

Paracetamol de referencia IV en el minuto 5, testigo central:

| caso | fiebre | estrés de llegada | estrés más bajo | minuto | ¿vuelve la fiebre? | vuelve en el minuto |
|---|---|---|---|---|---|---|
| `pneumonia_46f` | 39,1 °C | 1,60 | 0,50 | 26 | **sí, dentro del encuentro** | 36 |
| `pneumonia_83m` | 37,8 °C | 0,30 | 0,00 | 26 | sí, **fuera** del encuentro publicado | 211 |

Lo que el antipirético mueve, medido: el estrés, la demanda —porque **las dos** se leen de la misma temperatura— y la
frecuencia cardíaca (hasta −3,09 bpm contra esperar, en el caso de 39,1 °C). Lo que **no** mueve: el distrés
respiratorio, la saturación y la presión, porque no tiene camino hasta ellos. Y nunca vuelve por encima del arribo:
nada aquí empeora la fiebre.

### 3.6 · El residuo de frecuencia cardíaca, medido y **no cerrado**

`systemic_stress.DECISIONS['residuals']`: *«a common causal signal, never an observable residual fit: no
family-specific bpm term closes an HR residual here»*. Publicado para que se vea que ningún testigo lo cierra:

| caso | FC autorizada | FC del núcleo (LOW / CENTRO / HIGH) | residuo (LOW / CENTRO / HIGH) | lo que el estrés cierra como máximo |
|---|---|---|---|---|
| `pneumonia_46f` | 118 | 86,73 / 90,70 / 101,37 | 31,27 / 27,30 / 16,63 | 10,67 bpm |
| `pneumonia_83m` | 108 | 85,18 / 85,93 / 87,98 | 22,82 / 22,07 / 20,02 | 2,05 bpm |

La fiebre es un contribuyente **medido** de la taquicardia autorizada y **no da cuenta de ella**. Ninguna ganancia de
aquí está ajustada para cerrar la brecha, y elegir una que lo hiciera sería exactamente lo que el núcleo prohíbe.

### 3.7 · Vías comunes que mueven sus propias órdenes: nueve

En los dos casos, con el mismo reparto: el antipirético mueve 3 (`systemic_stress`, `oxygen_demand`, la frecuencia
cardíaca), el cristaloide 6, el oxígeno 3 y el antibiótico **0**.

---

## 4 · Lo que esta etapa NO hizo, medido y no afirmado

- **No edita `clinical_core/`**: sus 150 fuentes siguen siendo 150, el digesto del núcleo activo **recomputa** y el
  cierre histórico **verifica**.
- **No registra la familia**: `runtime_shadow_families.ADAPTERS` no la contiene, `runtime_shadow.LIVE_FAMILIES` sigue
  siendo `('gi_bleed', 'opioid')` y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
- **No declara ninguna compuerta**, porque no hace falta ninguna: nada de lo que añade está registrado ni cableado.
  Lo que hay que medir, por tanto, es exactamente esto, y está medido: **la huella de los cursos de la sala en las
  doce familias es byte por byte la del árbol base** (`e3fe5c9e…`, capturada en el árbol base antes de añadir nada).
- **Ningún módulo de la aplicación importa la familia nueva**: una prueba recorre los `*.py` de la raíz que no
  empiezan por `test_` y comprueba que ninguno la nombra.
- **No añade ningún registro sellado** bajo `docs/revision/` y `historical_records.index_problems()` devuelve `[]`.
- **No mueve el censo sellado de módulos raíz**: sigue en **351**, porque los dos módulos nuevos viven en el paquete.
- **Los perfiles comprometidos siguen con los dos lectores UNSET**: el adaptador devuelve una **copia**, y además el
  punto común del núcleo es una instancia nueva en cada llamada —medido—, de modo que la protección es del núcleo y no
  de esta capa.

---

## 5 · Lo que queda abierto a decisión docente

1. **La reserva de extracción** (§3.4): dos valores comprometidos, dos conclusiones opuestas sobre si la fiebre cuesta
   algo. Es una decisión del núcleo y aquí no se toma.
2. **`renal_colic`** (§1): segunda por la medida del estreno, rechazada por la compuerta de la secuencia única. Si esa
   compuerta no aplica a una familia de desarrollo en sombra, es la siguiente.
3. **El escritor de la evolución del distrés** (§3.1): hoy el distrés es sólo de llegada. Darle evolución exige
   decidir qué vale un paso de trabajo respiratorio, que el núcleo deja como evidencia de orden.
4. **El antibiótico** (§3.3): llenar su hueco exige una magnitud que nadie ha escrito, y es la acción definitiva de
   esta familia.
5. **`collapse` y `preload_congestion`** (§1.1): sin entrada candidata que una familia escriba. Si han de dispararse
   alguna vez, no será migrando una familia.

---

## Apéndice técnico

- **De dónde sale cada columna.** Las variantes y las acciones definitivas, de `clinical_cases.FAMILIES`; la
  anclabilidad del arribo, de `phase5_families.arrival.refusals`; los cursos que la sala distingue, de
  `test_next_family_analysis.arrivals_of`, **reutilizado**; los acoplamientos declarados, por introspección del núcleo
  (`test_mechanism_matrix_analysis.declared_mechanisms`); los que no disparaban, **citados** de
  `test_mechanism_matrix_analysis.MEASURED`; las entradas candidatas, de los `UNSET_MAGNITUDES`, las
  `CANDIDATE_REGIONS` y la docstring de la interfaz de escritura del **propio núcleo**; la temperatura y el trabajo
  respiratorio autorizados, del banco.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad y sin reloj en toda la medición.
- **Huella de lo medido** (`phase5_families/measured.py`, recalculada por `test_phase5_measured.py`):

  - `sixth_family_census_v1` → `652fa8431050b5439698b9a5403db3e196ba5ea9c9c7c43e93801a7a81b3cad0`
  - `febrile_infection_family_v1` → `c03b2e197c67de58f8edff209c9df89fdab0314be61d7bc2721d8dc1f5900df2`
    (se movió dos veces dentro de este mismo ciclo y antes de publicarse nada, con el motivo de cada
    movimiento escrito al lado en `measured.py`)

- **La vista previa de certificación.** Toda la medición corre con
  `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5` y el plugin `-p test_core_certification_preview`. Una corrida
  bajo la vista previa **no es evidencia de que el linaje real acepte el núcleo**: el núcleo activo sigue
  `CANDIDATE`, y la vista previa sólo hace que un estado `CANDIDATE` de esa versión se lea como `CERTIFIED` dentro de
  esa corrida.

**Sin:** autoridad ampliada, adaptador registrado, familia viva nueva, fisiología nueva, parámetro elegido o
calibrado, registro sellado nuevo, cambio de lo que ve el residente, revisión docente, IA, puntaje ni piloto; sin
tocar `clinical_core/`, el lector, `family_parser.py`, `active_order_context.py`, `validation/`, los baselines, las
concesiones, las instantáneas ni ningún registro sellado anterior.
