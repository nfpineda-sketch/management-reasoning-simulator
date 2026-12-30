# Las cinco direcciones clínicas del 2026-12-30 · qué quedó de cada una, y por qué ninguna termina en una cifra

**Encargo que lo autoriza:** el usuario resolvió hoy las cinco decisiones clínicas que la etapa anterior le
planteó (`docs/PHASE10_OTHER_FAMILIES.md` §6: `C-D19` a `C-D23`). Sus palabras son el alcance y no se
interpretan de más.

**Rama:** `phase-11-clinical-directions`, desde `206a68d4` (cabeza publicada de `clinical-encounter-v0.13`).

**Qué NO hace.** No elige, calibra ni propone ninguna magnitud. No abre ninguna enmienda del núcleo —y donde una
dirección la exigiría, lo dice y se detiene—. No edita `clinical_core/`, el lector (`family_parser.py`,
`active_order_context.py`), `validation/`, los baselines, `clinical_cases.py`, las concesiones, las instantáneas,
`app.py` ni ningún registro sellado de `docs/revision/`. **No toca las guardas de aislamiento ni ensancha ninguna
lista de excepciones.** No amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. No toca la
puntuación, no alcanza ninguna pantalla, no usa IA ni red, no persiste nada y no inicia el piloto. **No resuelve la
contradicción abierta de `TD-660` / `TD-680`**: pide el punto del perfil por su constante (`runtime_shadow_families.COMMITTED`).

**Dónde vive.** `test_phase11_clinical_directions_analysis.py` (la capa, sólo lectura) y
`test_phase11_clinical_directions.py` (el arnés, 41 pruebas). Con prefijo `test_` **a propósito y por las dos
razones ya medidas**: el censo de módulos raíz cuenta los `*.py` de la raíz que no empiezan por `test_`, así que
**sigue en 370**; y la guarda de aislamiento salta todo archivo cuyo nombre empieza por `test_`, así que su
superficie no cambia. Ponerlo en un paquete habría exigido ensanchar `DEVELOPMENT_ONLY_PACKAGES`.

**El único cambio ejecutable** es la corrección declarativa de `C-D20` en `bradycardia_support.py`, que **no mueve
ninguna cifra de ningún paciente** (§4).

---

## 0. La respuesta, en seis frases

**Las cinco se intentaron y las cinco quedaron medidas**, con un criterio que se explica antes de aplicarlo y que
**rechaza cuatro de los nueve pasos** que se le pusieron delante (§1).

**`C-D22` resulta no ser una decisión sobre un número.** La mitad que el usuario manda resolver primero ya está
resuelta en el árbol **como banda** —`[0,6; 1,0]`, punto medio 0,85, con sus ocho filas de evidencia— y lo que
faltaba era medir qué hace esa banda: multiplica por **5,1** la deuda de oxígeno y mueve **4,45 lpm** la
frecuencia, no mueve la presión, el punto que el código corre está en el **borde superior** de la banda con
`declared` vacío, y la banda **no distingue a los dos pacientes** que la anclan.

**`C-D23` tiene una respuesta exacta y sin parámetro libre.** El punto de quiebre de un paciente **es su propia
PAM**: los seis conteos que la etapa anterior publicó contando reglas se reproducen contando PAM por debajo del
límite, los tres testigos caen en tramos de **53,9 / 6,7 / 2,4 mmHg** de ancho, y la variante de paciente que
desplaza el límite —la hipertensión crónica— está declarada en el banco como comorbilidad en **5 de 15** casos y
**no la lee nada**.

**`C-D20` se resolvió del lado de la capa y no movió una sola cifra.** Donde el caso declara que no hay bloqueo, la
localización declarada deja de leerse; el caso que sí lo declara conserva su conducta entera; y lo que compra la
atropina sin bloqueo declarado queda como **decisión clínica abierta** en vez de un cero con una premisa falsa
detrás.

**`C-D19` tiene siete lecturas, no dos ni seis**, y la séptima es la del motor heredado: la **más empinada** de las
siete y la **única que un residente ve**. En el único potasio que el banco declara, cuánta conducción ha perdido
ese paciente va de **0,21 a 1,00** según la lectura, y **el arribo declarado del paciente codifica la que corre** —`72 − 34 × 1,0 = 38`, su frecuencia de
escape exacta—, de modo que elegir otra obligaría a mover también el caso. **Ningún umbral universal de bloqueo
completo se fija.**

**Y `C-D21` no necesita ninguna enmienda para lo que el usuario pidió:** el núcleo ya tiene **dos** primitivas
distintas en el eje cronotrópico y están medidas como **identificables** —hasta 19,6 lpm de divergencia—, de modo
que diferenciar bloqueo beta de depresión nodal es escribirlas en primitivas distintas. El glucagón sí exigiría una
enmienda, y queda **declarado y no abierto**.

**Ninguna magnitud se elige, se calibra ni se propone en todo este expediente.**

---

## 1. El criterio, dicho antes de aplicarlo

Un criterio que se explica después del resultado no es un criterio. Son cuatro compuertas en orden de dependencia:

| | compuerta | qué pregunta | de dónde sale la lección |
|---|---|---|---|
| **H1** | material | ¿el entregable se construye con lo que el árbol ya tiene, **sin elegir una magnitud**? | «no inventes magnitudes para cerrar artificialmente el mecanismo» |
| **H2** | control | ¿la afirmación que haría tiene un control negativo que **muerda solo**, con su positivo? | una medición sin control no distingue una propiedad de una sonda |
| **H3** | perímetro | ¿no exige una enmienda, ni reescribir un registro sellado, ni tocar un artefacto prohibido? | una dirección sin destino se **dice** y no se abre |
| **H4** | invariancia | si cambia conducta ejecutable, ¿la invariancia se mide sobre **pacientes**? | la invariancia del núcleo se mide sobre pacientes, no sobre pruebas |

**El censo cubre nueve pasos y no cinco**: las cinco direcciones del usuario y los **cuatro pasos que alguien podría
leer como autorizados por ellas**. Los cuatro se rechazan.

| paso | H1 | H2 | H3 | H4 | veredicto |
|---|:-:|:-:|:-:|:-:|---|
| **`C-D22` · resolver la entrega de llegada** | o | o | o | o | **`ALCANZABLE`** |
| **`C-D23` · el límite como primer eslabón** | o | o | o | o | **`ALCANZABLE`** |
| **`C-D20` · no leer una localización donde el caso niega el bloqueo** | o | o | o | o | **`ALCANZABLE`** |
| **`C-D19` · la progresión del deterioro por potasio** | o | o | o | o | **`ALCANZABLE`** |
| **`C-D21` · mecanismos farmacológicos diferenciados** | o | o | o | o | **`ALCANZABLE`** |
| declarar el **punto** de la entrega de llegada en el adaptador registrado | **x** | o | o | **x** | `SIN_MATERIAL_EN_EL_ARBOL` |
| fijar el **umbral universal** de bloqueo completo por potasio | o | **x** | o | o | `SIN_CONTROL_QUE_MUERDA` |
| dar **canal propio al glucagón** | o | o | **x** | **x** | `FUERA_DEL_PERIMETRO` |
| declarar **en el banco** la localización que cada causa implica | o | o | **x** | **x** | `FUERA_DEL_PERIMETRO` |

Los cuatro rechazos son exactamente los cuatro pasos que una lectura generosa de las cinco direcciones habría
autorizado, y cada uno cae por una compuerta distinta. **El segundo es el que el propio usuario prohíbe**, y la
regla lo rechaza por su cuenta: no hay control que distinga un umbral universal de una convención, porque ningún
paciente del banco llega a él.

### 1.1 Los controles, de uno en uno

Relajando **sólo** lo que cada paso rechazado incumple, ese paso entra y los demás siguen fuera:

| control | qué se relaja | qué admite | qué sigue fuera |
|---|---|---|---|
| negativo H2 | «tiene control que muerda» | el umbral universal de potasio, y **nada más** | los tres restantes |
| negativo H1+H4 | «material» e «invariancia» | el punto de la entrega en el adaptador, y **nada más** | los dos de perímetro |
| negativo H3+H4 | «perímetro» e «invariancia» | el glucagón y la localización en el banco | el umbral y el punto |
| positivo | el resolvedor de nombres | `bradycardia_support.structural_block_declaration` y `clinical_core.state.CASE_PARAMETERS` resuelven; un nombre inventado y un módulo inventado **no** | — |

**Una nota sobre el resolvedor.** El de la etapa anterior recorre los prefijos **hasta dos partes**, de modo que un
atributo de un módulo de la **raíz** nunca llega a importarse y da `False` por el motivo equivocado. Se delega en
él y se añade ese caso en esta capa, en vez de editar una capa ya publicada que sus propias pruebas fijan.

---

## 2. `C-D22` · la entrega de llegada, resuelta primero

> «Resuelve primero la entrega de llegada.»

**Lo que ya estaba medido y se cita, no se rehace** (`docs/PHASE10_OTHER_FAMILIES.md` §2): sólo el **producto**
`reserva × entrega` llega al déficit; con el producto fijo, mover la reserva de 1,0 a 3,0 deja los 61 minutos
idénticos y cambia una etiqueta en un minuto; y la tabla de evidencia de la familia ancla la entrega de llegada con
**8 filas** y la reserva con **0**.

### 2.1 Lo que la evidencia ancla es una banda, y es la misma para los dos pacientes

`clinical_core.gi_reference.delivery_ratio_band` es lo que el núcleo publica de esta cantidad:

| | |
|---|---|
| banda | **0,6 – 1,0**, punto medio **0,85** |
| estado | `CANDIDATE` |
| lo que el propio núcleo escribe | «impaired perfusion …, hypotension and severe anaemia place arrival delivery at or below adequacy; **the case does not measure delivery**» |
| filas que la anclan | 4 por paciente: relleno capilar, extremidades, perfusión periférica y hemoglobina |

**El hallazgo sale de pedir la banda de los dos casos: es la misma**, aunque sus ocho filas difieran —relleno 5 s
contra 4 s, hemoglobina 6,7 contra 6,4 g/dL—. La banda es **de la familia y no del paciente**.

Por eso la primera frase del encargo del usuario no se puede cumplir con un número: la mitad que manda resolver
primero **ya está resuelta en el árbol, y lo está como banda**. Lo que faltaba era medir qué hace.

### 2.2 El análisis de sensibilidad: moverse dentro de la banda sí mueve al paciente

`gi_bleed_57m`, minuto 60, el punto del perfil pedido por su constante, cada valor declarado como `synthetic_probe`:

| entrega de llegada | deuda de oxígeno | PAM | frecuencia | consciencia | relleno |
|---:|---:|---:|---:|:-:|---:|
| **0,60** (borde inferior) | **27,167210** | 53,9114 | 133,90 | 1 | 5,70 |
| 0,70 | 21,695078 | 53,9114 | 132,80 | 1 | 5,70 |
| **0,85** (punto medio) | 13,486880 | 53,9114 | 131,13 | 1 | 5,70 |
| **1,00** *(el que corre hoy)* | **5,278683** | 53,9114 | 129,45 | 1 | 5,70 |

- la deuda de oxígeno se multiplica por **5,1** de un borde al otro;
- la frecuencia se mueve **4,45 lpm**;
- la **PAM no se mueve** en absoluto: esta cantidad no es la que decide la presión;
- y **el punto que el código corre es el borde superior de la banda**, con `declared` **vacío** — es decir, el
  extremo que la propia banda llama «a compensated arrival», en dos pacientes cuyos cuatro observables la banda lee
  como «at or below adequacy».

### 2.3 El control negativo: la banda no separa a los dos pacientes

Declarando el punto medio en los dos:

| caso | deuda de oxígeno al minuto 60 | PAM | hemoglobina de llegada |
|---|---:|---:|---:|
| `gi_bleed_57m` | **13,486880445** | 53,9114 | 6,7 |
| `gi_bleed_72f` | **13,486880445** | 61,0629 | 6,4 |

**Idéntica**, con hemoglobinas distintas. De modo que «resolver la entrega de llegada» con la banda publicada
**pone a los dos pacientes el mismo número**, y la diferencia que sus ocho filas de evidencia muestran no llega a
ninguna parte. `TD-790`.

### 2.4 Y la otra mitad deja de ser una decisión clínica

Resuelta la entrega, la reserva es aritmética y no una decisión nueva:

| entrega de llegada | reserva que conservaría el producto de hoy | producto si la reserva queda en su neutro |
|---:|---:|---:|
| 0,60 | 1,666667 | 0,60 |
| 0,85 | 1,176471 | 0,85 |
| 1,00 | 1,000000 | 1,00 |

La reserva **no tiene ni una fila** en la tabla de evidencia de la familia y el núcleo la declara `PROVISIONAL` con
«the value above 1 is TBD». **Ésa es la precedencia dicha en la otra dirección**: no es que la reserva vaya
después, es que después de la entrega la reserva ya no pregunta nada.

### 2.5 Qué queda, y es más estrecho que `C-D22`

`C-D22` preguntaba **cuál de las dos mitades se resuelve primero**. Está contestada: la entrega de llegada, por la
razón contada y no razonada de las 8 filas contra 0. Lo que queda es **el punto dentro de la banda**, que es una
pregunta distinta y más estrecha, y que el censo de §1 **rechaza** por H1: el punto no está en el árbol, la banda
sí. `C-D24`.

---

## 3. `C-D23` · el límite inferior de autorregulación, como primer eslabón

> «Incorpora el límite inferior de autorregulación como el primer eslabón del estudio. Utiliza análisis de
> sensibilidad y variantes de pacientes; no adoptes una cifra universal sin fundamento.»

**Lo que ya estaba medido y se cita** (`docs/PHASE10_OTHER_FAMILIES.md` §3): las tres reglas de reserva
vasodilatadora son indistinguibles en 15 de 15 casos con el testigo bajo a los 60 minutos, y cuántos pacientes las
distinguen lo decide el límite, que el propio candidato declara `WEAKLY_IDENTIFIED`.

### 3.1 La sensibilidad tiene una respuesta exacta y sin parámetro libre

`cerebral_flow_fraction` es `min(1, PAM / L)`. De modo que un paciente distingue las tres reglas **exactamente
cuando su flujo de presión es menor que 1**, es decir **cuando su propia PAM está por debajo de `L`**. La
sensibilidad de la respuesta al límite **es la distribución de las PAM del banco**, y el punto de quiebre de cada
paciente es su propia PAM.

**El control que convierte la identidad en una medición**, porque una analogía no es un resultado: la etapa
anterior contó, para cada testigo y horizonte, en cuántos casos las **tres reglas** dan respuestas distintas. Esta
capa cuenta en cuántos la **PAM** está por debajo del límite. Los **seis pares coinciden**:

| límite | a los 60 min (reglas / PAM) | a los 120 min (reglas / PAM) |
|---|:-:|:-:|
| `LOW` = 50 mmHg | 0 / **0** | 2 / **2** |
| `CENTER_REFERENCE` = 60 mmHg | 1 / **1** | 3 / **3** |
| `HIGH` = 70 mmHg | 4 / **4** | 6 / **6** |

Dos caminos independientes, la misma cuenta. **La pregunta del eslabón 2 estaba decidida por el eslabón 1 y por
nada más.**

### 3.2 Los puntos de quiebre, que son los pacientes

PAM de los quince casos de los adaptadores registrados, ordenadas. Cada una es el límite al que ese paciente
empieza a distinguir las reglas:

| a los 60 minutos | | a los 120 minutos | |
|---|---:|---|---:|
| `gi_bleed_57m` | **53,91** | `gi_bleed_57m` | **42,98** |
| `pulmonary_embolism_61m` | 60,59 | `gi_bleed_72f` | 48,68 |
| `gi_bleed_72f` | 61,06 | `pulmonary_embolism_61m` | 55,75 |
| `acs_54m_inferior` | 68,40 | `acs_54m_inferior` | 60,80 |
| `acs_70f_left_main` | 70,80 | `acs_70f_left_main` | 62,93 |
| `pulmonary_embolism_33f` | 75,00 | `pulmonary_embolism_33f` | 66,67 |
| `opioid_67f` | 76,00 | `acs_52m_de_winter` | 75,73 |
| `opioid_35m` | 78,00 | `opioid_67f` | 76,00 |
| `acs_52m_de_winter` | 85,20 | `acs_61m_posterior` | 77,87 |
| `acs_61m_posterior` | 87,60 | `opioid_35m` | 78,00 |
| `acs_48m_wellens` | 91,80 | `acs_48m_wellens` | 81,60 |
| `acs_66f_nonst` | 95,40 | `acs_66f_nonst` | 84,80 |
| `asthma_24f` | 102,00 | `asthma_24f` | 102,00 |
| `asthma_49m` | 104,67 | `asthma_49m` | 104,67 |
| `pulmonary_edema_58m` | 150,00 | `pulmonary_edema_58m` | 150,00 |

**Control negativo**, de uno en uno: un límite por debajo de la PAM más baja no distingue a **nadie** (0 de 15) y
uno por encima de la más alta los distingue a **todos** (15 de 15). Sin esto, la tabla no distinguiría «la PAM
decide» de «cualquier límite da el mismo número».

### 3.3 Y la parte que impide adoptar una cifra: los tramos

Entre dos PAM consecutivas la respuesta es **constante**. El entregable es, pues, **el tramo y no el número**, y los
tres testigos publicados caen en tres tramos de anchos muy distintos:

| testigo | a los 60 min: tramo | ancho | casos por debajo |
|---|---|---:|:-:|
| `LOW` = 50 | (0 ; 53,91] | **53,91 mmHg** | 0 |
| `CENTER_REFERENCE` = 60 | (53,91 ; 60,59] | **6,68 mmHg** | 1 |
| `HIGH` = 70 | (68,40 ; 70,80] | **2,40 mmHg** | 4 |

De donde sale lo que importa para una decisión docente: **el testigo alto es el más frágil de los tres**. Un límite
de 71 mmHg en vez de 70 ya daría **5** pacientes y no 4, mientras que el testigo bajo puede moverse 53 mmHg sin
cambiar nada. Elegir un número dentro de un tramo **no elige nada**; elegir el tramo sí.

### 3.4 La variante de paciente está declarada en el banco, y no la lee nada

**La dirección, escrita antes de medir** (una predicción escrita después del resultado no es una predicción): el
propio candidato dice que el límite está «desplazado en el hipertenso crónico». Si el banco declara hipertensión
crónica en alguno de sus pacientes, entonces para **ese** paciente un límite de población está **por debajo** del
suyo, de modo que lo clasifica como autorregulado cuando su propio límite ya lo dejaría por debajo: el error
**subestima** la caída y nunca la exagera.

Medido: la hipertensión crónica está declarada como comorbilidad en **5 de los 15** casos —`acs_54m_inferior`,
`acs_66f_nonst`, `acs_61m_posterior`, `acs_70f_left_main` y `pulmonary_edema_58m`— y **nada la lee**.

Y el dato que lo vuelve material: de esos cinco, **`acs_54m_inferior` a los 60 minutos y `acs_54m_inferior` más
`acs_70f_left_main` a los 120** caen **dentro** de la ventana de 50–70 mmHg en que los tres testigos discrepan. Es
decir: **los pacientes cuya clasificación decide el límite incluyen justamente a aquellos cuyo límite estaría
desplazado**, y el error va en la dirección declarada.

**Corrección de la nota publicada:** el candidato escribe que el hipertenso crónico es algo «que ninguna familia
declara». Medido, lo que ninguna familia declara es el **límite**; la hipertensión crónica sí está declarada.
`TD-791`.

De modo que un límite por paciente **no sería una cifra universal**: sería la lectura de un dato que el banco ya
tiene. Cuál es ese límite para un hipertenso crónico sigue sin estar en el árbol, y no se inventa aquí. `C-D25`.

---

## 4. `C-D20` · no usar una localización de bloqueo como si existiera bloqueo

> «No utilices una localización de bloqueo estructural como si existiera bloqueo cuando el caso declara que no
> existe.»

**Lo que ya estaba medido y se cita** (`docs/PHASE10_OTHER_FAMILIES.md` §4.1): los cuatro casos de bradicardia
declaran `av_block_location: 'infranodal'` y **tres** declaran a la vez `block: False`, y de ese campo depende si la
atropina contribuye.

### 4.1 La corrección, y por qué va en la capa

De las tres alternativas registradas, **(a)** cambiaba `clinical_cases.py` —el banco— y **(b)** la capa. El encargo
prohíbe tocar el banco, y la dirección del usuario es exactamente **(b)**: donde el caso declara que no hay bloqueo,
la localización declarada **deja de leerse**, porque una localización describe dónde está un bloqueo y un caso que
no declara ninguno **no tiene tal sitio**.

**Tres estados y no dos**, que es lo que decide si esto corrige una contradicción o cambia fisiología:

| estado | cuándo | qué contesta `location` |
|---|---|---|
| `STRUCTURAL_BLOCK_DECLARED` | el `spec` lleva `block: True` | la localización declarada |
| `STRUCTURAL_BLOCK_DECLARED_ABSENT` | el `spec` lleva `block: False` | **`no_structural_block_declared`** |
| `STRUCTURAL_BLOCK_NOT_DECLARED` | el `spec` **no lleva** la clave | lo de siempre |

El tercero es el que importa: **el `spec` coronario no lleva ninguna clave `block`** —su bloqueo llega por su propio
curso, en `av_block_at`— de modo que leer «no la declara» como «la niega» le habría quitado al infarto inferior el
bloqueo nodal que se gana, que es el único caso que debe conservarlo. Es la misma regla que el potasio ya sigue: un
dato desconocido no es un dato negado.

### 4.2 El control obligatorio, en sus dos direcciones

| caso | declara bloqueo | estado | localización que lee la capa | atropina | frecuencia efectiva |
|---|:-:|---|---|---:|---:|
| `bradycardia_ccb_68m` | **no** | `..._DECLARED_ABSENT` | **ninguna** | 0,0 | 38,0 |
| `bradycardia_avb3_78f` | **sí** | `..._DECLARED` | **`infranodal`** | 0,0 | 32,0 |
| `bradycardia_bb_54f` | **no** | `..._DECLARED_ABSENT` | **ninguna** | 0,0 | 40,0 |
| `bradycardia_hyperk_63m` | **no** | `..._DECLARED_ABSENT` | **ninguna** | 0,0 | 38,0 |

- **negativo**: los tres que niegan el bloqueo dejan de recibir una localización estructural;
- **positivo**: el que lo declara la conserva, y los cuatro siguen exactamente en su frecuencia de escape declarada;
- **positivo, el que de verdad importa**: un `spec` que no dice nada del bloqueo conserva su lectura **nodal**
  entera y la atropina le sigue comprando sus **18 latidos** de primera dosis. Si esto se rompiera, se habría
  cambiado fisiología en vez de corregir una contradicción;
- y el banco sigue declarando `infranodal` en los cuatro: **no se tocó**.

### 4.3 Lo que la corrección deja abierto, dicho y no cerrado con un número

**Ninguna cifra de ningún paciente se movió**, y eso es deliberado. `NODAL_FIRST_DOSE_BEATS` (18,0) se decidió para
el bloqueo nodal de un infarto inferior (decisión docente 5 del 2026-09-21) y **no tiene fundamento fuera de él**:
darle a la atropina un efecto en una intoxicación por bloqueante beta o de canal de calcio habría sido exactamente
la precisión artificial que el mandato prohíbe.

Lo que cambia es **el motivo** por el que la atropina no contribuye, y el motivo pasa a estar nombrado:

| antes | ahora |
|---|---|
| «la localización es infranodal» — una premisa que el caso niega | `NO_MAGNITUDE_FOR_A_BRADYCARDIA_WITHOUT_A_DECLARED_STRUCTURAL_BLOCK` |

La consecuencia clínica que el registro de `C-D20` ya anotaba —que en las dos intoxicaciones por fármaco la
atropina **es** un primer paso razonable y hoy no contribuye nada— **sigue en pie**, y ahora está donde pertenece:
en una decisión clínica y no en un campo del banco. Ninguno de los tres casos la lleva entre sus acciones
definitivas. `C-D26`, `TD-792`.

---

## 5. `C-D19` · la progresión del deterioro de conducción por potasio

> «Estudia la progresión de la alteración de conducción por potasio sin establecer un umbral universal de bloqueo
> completo.»

**Lo que ya estaba medido y se cita** (`docs/PHASE10_OTHER_FAMILIES.md` §4.3): las dos lecturas publicadas son la
**misma** forma de dos parámetros, `deterioro = pendiente × (K − inicio)`, con error por debajo de 4 × 10⁻¹⁶ sobre
una rejilla de 76 puntos.

### 5.1 Una contradicción con la recomendación publicada, señalada y no resuelta en silencio

La recomendación publicada de `C-D19` era **(a)**: pedir a quien decida **dos potasios** — a partir de cuál empieza
a deteriorarse la conducción **y a cuál se detiene**. El segundo de esos dos **es** un umbral de bloqueo completo, y
el usuario prohíbe establecerlo como universal.

De modo que la dirección del usuario **acota** la recomendación publicada, y hay que decirlo en vez de absorberlo:
el entregable ya **no** es la pareja (inicio, bloqueo) sino la **progresión**, y el potasio de bloqueo se reporta
como **consecuencia aritmética** de cada lectura y nunca como una cifra adoptada. Por la misma razón, **la región
publicada de §4.4 queda fuera de esta etapa**: se construyó sobre la condición «el bloqueo completo es alcanzable
dentro del canal», que es exactamente la clase de umbral que el usuario prohíbe fijar. Se cita y **no se usa para
excluir a nadie**.

### 5.2 Son siete lecturas, y la séptima es la única que un residente ve

**Hallazgo material de esta etapa.** `bradycardia_toxicology` —el motor heredado, que es la **única** autoridad en
tiempo de ejecución— lleva su propia pareja y **no es ninguna de las seis publicadas**:

| lectura | inicio (mmol/L) | pendiente (/mmol) | bloqueo completo *(consecuencia)* | ¿corre hoy? |
|---|---:|---:|---:|:-:|
| rampa `LOW` | 5,0 | 0,400 | 7,5 | no |
| rampa `CENTER_REFERENCE` | 5,5 | 0,400 | 8,0 | no |
| rampa `HIGH` | 6,0 | 0,400 | 8,5 | no |
| membrana `LOW` | 5,5 | 0,100 | 15,5 | no |
| membrana `CENTER_REFERENCE` | 5,5 | 0,150 | 12,17 | no |
| membrana `HIGH` | 5,5 | 0,225 | 9,94 | no |
| **motor heredado** | **5,5** | **0,500** | **7,5** | **sí** |

La séptima **coincide con la misma forma de dos parámetros** (error máximo por debajo de 1 × 10⁻¹² sobre la rejilla
de 76 puntos, con su control positivo: una pareja equivocada **no** coincide), empareja el inicio del testigo
central con el bloqueo del testigo bajo, y es **la más empinada de las siete**. La nota publicada habla de «dos
lecturas vivas»; medido, son tres, y la tercera es la que se ve. `TD-793`.

### 5.3 La progresión, medida donde el paciente la tiene

El banco declara **un** potasio: 7,6 mmol/L, en `bradycardia_hyperk_63m`. Ahí la progresión es una cantidad que el
paciente tiene, mientras que el potasio de bloqueo es una extrapolación que ningún caso del banco alcanza.

| lectura | deterioro de conducción a 7,6 mmol/L |
|---|---:|
| membrana `LOW` | **0,2100** |
| membrana `CENTER_REFERENCE` | 0,3150 |
| membrana `HIGH` | 0,4725 |
| rampa `HIGH` | 0,6400 |
| rampa `CENTER_REFERENCE` | 0,8400 |
| rampa `LOW` | **1,0000** |
| **motor heredado** *(el que corre)* | **1,0000** |

Una dispersión de **4,8 veces** en cuánta conducción ha perdido **el mismo paciente**, y la lectura que corre lo
pone **ya en el tope de su escala**: lo que ese paciente muestra hoy es deterioro **1,0**, pérdida de **34 lpm** y un
QRS de **180 ms**, es decir el extremo de la escala desde el minuto de llegada. Cuatro de las siete lecturas lo
pondrían a media progresión.

### 5.4 Y lo que amarra la elección: el arribo declarado del paciente codifica la lectura viva

**Hallazgo que sólo se ve poniendo el banco junto al motor.** El motor deriva la frecuencia del paciente como
`well_rate − 34 × deterioro`, y `bradycardia_hyperk_63m` declara `well_rate` 72 y frecuencia de escape **38**.
Con la lectura que corre, el deterioro vale 1,0 y la cuenta da **72 − 34 = 38**: **exactamente** la frecuencia que el
caso declara.

| lectura | deterioro a 7,6 | frecuencia que derivaría | distancia del arribo declarado |
|---|---:|---:|---:|
| **motor heredado** *(corre)* | 1,0000 | **38,00** | **0,00** |
| rampa `LOW` | 1,0000 | **38,00** | **0,00** |
| rampa `CENTER_REFERENCE` | 0,8400 | 43,44 | +5,44 |
| rampa `HIGH` | 0,6400 | 50,24 | +12,24 |
| membrana `HIGH` | 0,4725 | 55,94 | +17,93 |
| membrana `CENTER_REFERENCE` | 0,3150 | 61,29 | +23,29 |
| membrana `LOW` | 0,2100 | 64,86 | **+26,86** |

**Control negativo**, sin el cual la coincidencia no distinguiría «el banco codifica la lectura viva» de «cualquier
lectura da el arribo»: **cinco de las siete no lo reproducen**, y las cinco dejan al paciente **más rápido** de lo
que el caso declara, hasta **26,86 lpm**. Las dos que lo reproducen son la viva y la rampa baja, que comparten su
deterioro saturado.

**Consecuencia para quien decida:** el arribo declarado de este paciente **codifica** la lectura viva. Situar la
progresión en cualquiera de las cinco restantes dejaría su frecuencia de llegada sin explicación por su potasio, de
modo que habría que mover también el caso. **Esto no elige ninguna lectura**: dice qué más habría que mover si se
eligiera otra, que es justamente lo que una decisión clínica necesita saber **antes** de elegir.

### 5.5 La curva, que es el entregable

El deterioro a lo largo del canal que el núcleo declara (1,5–9,0 mmol/L), en las tres lecturas centrales:

| K (mmol/L) | 4,0 | 4,5 | 5,0 | 5,5 | 6,0 | 6,5 | 7,0 | 7,5 | 8,0 | 8,5 | 9,0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **motor heredado** | 0 | 0 | 0 | 0 | 0,250 | 0,500 | 0,750 | **1,000** | 1,000 | 1,000 | 1,000 |
| rampa `CENTER_REFERENCE` | 0 | 0 | 0 | 0 | 0,200 | 0,400 | 0,600 | 0,800 | **1,000** | 1,000 | 1,000 |
| membrana `CENTER_REFERENCE` | 0 | 0 | 0 | 0 | 0,075 | 0,150 | 0,225 | 0,300 | 0,375 | 0,450 | 0,525 |

**Lo único en que las siete coinciden sin elegir ninguna magnitud**: un potasio normal (4,2 mmol/L) no deteriora la
conducción en ninguna de ellas. Todo lo demás es progresión, y **la tabla no termina en un umbral**: termina donde
termina el canal.

**Ningún punto elegido, y ningún umbral fijado.** Lo que una decisión docente puede hacer con esto es situarse en la
curva, no en su extremo.

---

## 6. `C-D21` · mecanismos farmacológicos diferenciados, sobre primitivas que ya existen

> «Desarrolla mecanismos farmacológicos diferenciados, reutilizando las primitivas comunes del núcleo.»

**Lo que ya estaba medido y se cita** (`docs/PHASE10_OTHER_FAMILIES.md` §4.2): `BLOCKADE_CANDIDATES` mapea `bb` y
`ccb` al **mismo** campo del núcleo (`anchors.beta_blockade`); lo único que las distingue hoy es el valor del
testigo; el glucagón no existe en ninguno de los dos motores; y el calcio es acción definitiva de tres causas con
tres mecanismos, de los que la capa de membrana modela uno.

### 6.1 La primitiva ya existe, y son dos

El usuario pide reutilizar las primitivas comunes, así que lo primero es buscarlas. **El eje cronotrópico del
núcleo tiene dos parámetros de caso distintos, no uno:**

- **`anchors.beta_blockade`** escala la **respuesta**: `unconstrained_increment` es `25 × (1 − beta) × impulso`, de
  modo que un bloqueo completo deja al paciente sin poder subir la frecuencia ante ningún impulso simpático;
- **`anchors.intrinsic_sinus_rate`** fija la **base**: la frecuencia sinusal sin impulso, a la que el incremento se
  suma.

Y ésa es la distinción clínica: un bloqueante beta **embota la respuesta** —el paciente no puede taquicardizar ante
la hipovolemia— mientras que la depresión directa del nodo **baja la frecuencia de la que parte**. *(Un bloqueante
no dihidropiridínico de canal de calcio hace **las dos cosas**, porque la corriente lenta de calcio es la vía final
del efecto simpático sobre el nodo: por eso el **reparto** entre las dos primitivas es una decisión clínica y no se
elige aquí. Esto es mecanismo establecido de electrofisiología, no un hallazgo de este proyecto.)*

### 6.2 El censo: qué mecanismo recibiría qué primitiva, y cuál no tiene ninguna

| mecanismo | primitiva del núcleo | ¿existe? | qué quedaría por decidir |
|---|---|:-:|---|
| respuesta cronotrópica embotada (bloqueo beta) | `anchors.beta_blockade` | **sí** | cuánto bloqueo declara cada causa |
| depresión directa del nodo sinusal | `anchors.intrinsic_sinus_rate` | **sí** | cuánto baja la frecuencia intrínseca cada causa |
| inotropismo negativo del bloqueante cálcico | `anchors.pump_reserve` | **sí** | si la causa la reduce y cuánto |
| techo cronotrópico propio del paciente | `anchors.chronotropic_reserve_bpm` | **sí** | **ningún caso del banco lo declara** |
| estabilización de membrana por calcio | `phase6_mechanisms.membrane_excitability` *(candidato, fuera del núcleo)* | no | los **otros dos** mecanismos del calcio no tienen pieza |
| **glucagón** (vía Gs, por fuera del receptor beta) | **ninguna** | **no** | darle canal propio es una **Enmienda del núcleo** |

**La Enmienda queda declarada y NO abierta**, que es lo que el encargo exige. Y conviene saber que abrirla **no**
resolvería el calcio, que necesita tres mecanismos y tiene uno.

### 6.3 El control que `C-D22` obliga a hacer: ¿son dos parámetros o una degeneración?

La lección de la mitad del producto de GI es que dos nombres pueden ser una cantidad. Así que se mide, no se
supone: se igualan las dos rutas en el impulso de llegada del propio paciente y se les sube el impulso.

`bradycardia_bb_54f`, frecuencia de llegada 40 lpm, impulso de llegada 0,348148:

| impulso | ruta «respuesta embotada» | ruta «base bajada» | diferencia |
|---|---:|---:|---:|
| 0 (sin impulso) | 40,00 | 31,31 | 8,69 |
| **×1 (el de llegada)** | **40,00** | **40,00** | **0,00** |
| ×1,5 | 40,00 | 44,33 | −4,33 |
| ×2 | 40,00 | 48,63 | −8,63 |
| ×3 | 40,00 | 57,13 | **−17,13** |

`bradycardia_ccb_68m` da lo mismo con su propio arribo, hasta **−19,61 lpm**.

**No son una degeneración.** Igualadas donde el caso las ancla, divergen varios latidos en cuanto el impulso sube, y
la divergencia es exactamente la clínica: la ruta de la respuesta embotada deja la frecuencia **clavada** en 40
haga lo que haga el paciente, y la de la base bajada le deja subir.

**El control positivo, que es el que prueba que no son el mismo botón:** con impulso **cero** el bloqueo beta es
**invisible** —cualquier valor, de 0 a 1, da exactamente la frecuencia de partida, porque multiplica un incremento
que no existe— mientras que la frecuencia intrínseca se ve entera. Un parámetro que desaparece donde el otro manda
no es el otro escrito de otra manera.

### 6.4 El residuo que aparece al mirar las dos primitivas a la vez

Con la frecuencia intrínseca puesta en la de llegada —que es lo que el adaptador de la familia hace hoy—, **ninguno
de los tres testigos publicados de cada causa reproduce la frecuencia de llegada que el caso declara**:

| caso | causa | testigo | bloqueo beta | frecuencia predicha | residuo |
|---|---|---|---:|---:|---:|
| `bradycardia_bb_54f` (40 lpm) | `bb` | `LOW` | 0,40 | 45,22 | **+5,22** |
| | | `CENTER_REFERENCE` | 0,60 | 43,48 | +3,48 |
| | | `HIGH` | 0,80 | 41,74 | +1,74 |
| `bradycardia_ccb_68m` (38 lpm) | `ccb` | `LOW` | 0,35 | 44,50 | **+6,50** |
| | | `CENTER_REFERENCE` | 0,55 | 42,50 | +4,50 |
| | | `HIGH` | 0,75 | 40,50 | +2,50 |

El único bloqueo beta que cierra el residuo es el **completo**. No es grande y es real, y es de la clase de residuo
que sólo se ve cuando las dos primitivas se miran a la vez: **el reparto entre ellas está sin decidir y el residuo
lo enseña**. `TD-794`, `C-D27`.

---

## 7. La capa transitoria y sus seis campos

| campo | qué declara |
|---|---|
| **mecanismo de destino** | **ninguno propio: no implementa fisiología.** La única pieza ejecutable es la corrección declarativa de `bradycardia_support` que pide `C-D20`, y no mueve ninguna cifra de ningún paciente |
| **dependencias** | lee `test_phase10_other_families_analysis` (y por él `clinical_core` y los adaptadores registrados), `test_core_cerebral_oxygen`, `clinical_cases`, `bradycardia_support`, `bradycardia_toxicology`, `phase5_families.bradycardia`, `phase6_mechanisms.{bradycardia, membrane_excitability}` y `clinical_core.gi_reference`. **No escribe en ninguno** |
| **criterios de aceptación** | cinco, y los cinco probados: toda cifra sale del núcleo, del banco o del motor y lleva su clase de fundamento; ninguna magnitud elegida ni propuesta; cada control negativo muerde de uno en uno con su control positivo; el censo de módulos raíz sigue en 370 y la guarda de aislamiento no cambia de superficie; y la corrección de `C-D20` deja la conducta del caso que **sí** declara bloqueo byte a byte igual |
| **estado de certificación** | **ninguno: no es un candidato.** Corre sobre `PHASE2_AMENDMENT_7`, que está en `CANDIDATE`, así que sus mediciones del núcleo exigen la vista previa y **sin ella quedan saltadas**, nunca verdes por omisión |
| **itinerario de integración** | no se integra: es una medición, más una corrección declarativa ya integrada en `bradycardia_support`. Lo que de aquí puede integrarse —declarar la entrega de llegada en el adaptador registrado, un límite por paciente, un segundo canal farmacológico— entraría por otra capa y **las tres exigen una decisión docente** |
| **plan verificable de retiro** | se retira cuando las cinco direcciones tengan su magnitud decidida y la medición ya no distinga nada, **y es comprobable**: (a) `arrival_delivery_sensitivity` dejará de medir nada cuando el adaptador registrado declare la entrega de llegada, porque `declared` dejará de estar vacío; (b) `autoregulation_breakpoints` se retira cuando `AUTOREGULATION_LOWER_LIMIT_WITNESSES` deje de tener tres entradas; (c) `progression_at_the_declared_potassium` se retira cuando las siete lecturas sean una; (d) `the_two_primitives_are_separable` se retira cuando `BLOCKADE_CANDIDATES` deje de mapear dos causas al mismo campo |

---

## 8. Lo que esto abre, y lo que no

**Cuatro decisiones clínicas nuevas**, agrupadas y con su consecuencia clínica en
`docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`: `C-D24` (el punto dentro de la banda de la entrega de llegada, que
es más estrecho que `C-D22`), `C-D25` (el tramo del límite de autorregulación y si se lee por paciente), `C-D26`
(qué compra la atropina en una bradicardia sin bloqueo estructural declarado) y `C-D27` (el reparto de cada causa
farmacológica entre las dos primitivas del eje cronotrópico). **Ninguna pide una magnitud aislada:** las cuatro
piden una posición dentro de una región, un tramo, o la forma de la pregunta.

**Cinco deudas nuevas:** `TD-790` a `TD-794`.

**Las cinco decisiones del usuario quedan contestadas**, y dos de ellas quedan **cerradas por medición**:

| decisión | estado |
|---|---|
| `C-D19` | **contestada**: la progresión está medida en siete lecturas y ningún umbral se fija. Abre `TD-793` |
| `C-D20` | **cerrada**: la corrección está implementada en la capa, con su control en las dos direcciones. Abre `C-D26` |
| `C-D21` | **contestada**: la primitiva ya existe y es identificable; la enmienda del glucagón queda declarada y no abierta. Abre `C-D27` |
| `C-D22` | **cerrada en lo que preguntaba** (cuál mitad va primero): la entrega de llegada, por 8 filas contra 0. Lo que queda es más estrecho: `C-D24` |
| `C-D23` | **contestada**: el límite es el primer eslabón y su sensibilidad es exacta. Abre `C-D25` |

**Lo que esto NO abre.** Ninguna enmienda del núcleo. La del glucagón está **dicha y no abierta**. Y una
contradicción queda **señalada y no resuelta**: la recomendación publicada de `C-D19` pedía un potasio de bloqueo y
el usuario prohíbe fijarlo como universal (§5.1). **No se elige en silencio: queda para decisión docente.**

---

## 9. Verificación

| qué | resultado |
|---|---|
| `test_phase11_clinical_directions.py` | **41 pruebas, verdes** con la vista previa de certificación; **15 verdes y 26 saltadas** sin ella — el linaje activo está en `CANDIDATE` y **ninguna medición del núcleo queda verde por omisión** |
| censo de módulos raíz | **370**, sin mover, medido con la herramienta del proyecto (`test_physiology_provenance.reader_census`) y **no** con `ls *.py \| wc -l` |
| bloques obligatorios (`test_verification_blocks_analysis.bloques_para`) | **tres**: censo y grafo, aislamiento y regresiones — el diff toca `bradycardia_support.py`, que es un módulo raíz de la aplicación |
| bloque de **aislamiento** + su control de inyección | `test_shadow_core_isolation.py` y `test_phase3_site_isolation.py`: **9 verdes, 5 saltadas**; `isolation_block_problems()` → **`[]`**. **Su superficie no cambió**: no se añadió ningún paquete ni se ensanchó ninguna lista de excepciones |
| bloque de **censo y grafo** | `test_integration_cost.py`: **46 verdes**. El documento medido se regeneró con su propio renderizador (2802 → 2804 nodos, 7734 → 7737 aristas: los dos módulos nuevos y sus tres importaciones, **y nada más**) |

**Controles negativos, de uno en uno, cada uno con su control positivo:** H2, H1+H4 y H3+H4 relajadas por separado
(§1.1), cada una admitiendo exactamente el paso que incumple esas compuertas y ninguno más; el control positivo del
resolvedor de nombres; el control positivo del detector de escrituras de estado; el control negativo de la banda que
no separa a los dos pacientes (§2.3); el control negativo del límite fuera de rango (§3.2); el control positivo de
la familia de dos parámetros, que comprueba que una pareja equivocada **no** coincide (§5.2); y el control positivo
del bloqueo beta invisible sin impulso (§6.3), sin el cual la separabilidad no distinguiría dos parámetros de uno
escrito dos veces.

**El control obligatorio de `C-D20`**, en sus dos direcciones y declarado como tal: un caso que declara que no hay
bloqueo deja de recibir el trato de bloqueo estructural (§4.2, mitad negativa) y el que sí lo declara **lo sigue
recibiendo con el mismo número** (§4.2, mitad positiva), igual que un `spec` que no dice nada del bloqueo.
