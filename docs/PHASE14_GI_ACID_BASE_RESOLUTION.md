# Fase 14 · Línea C · la terna ácido-base de GI, resuelta por mandato y comprobada: los valores reproducen, su ancla no

**Alcance.** Resuelve `GI-D3` con la terna que el mandato del 2026-12-31 fija, bajo su instrucción expresa de
«comprobar unidades, procedencia y vigencia». Integra la carga ácida, el bicarbonato, la PaCO₂, el pH y la compensación
respiratoria de la hemorragia digestiva, y los mide en **deterioro, reanimación, estabilización y recuperación**, no
sólo en el minuto cero. Verifica además las tres frecuencias intrínsecas del apartado 7.

**El resultado en una frase.** Los tres valores reproducen **dígito a dígito**; el **ancla** de la que se derivaron
**no reproduce**, y por eso, declarada la vía, una hemorragia digestiva no tratada **mejora** su equilibrio ácido-base
dentro del horizonte del encuentro. La terna no es lo que está mal: la llegada lo está.

**Lo que este ciclo NO hace.** No toca `clinical_core/`, el lector, `validation/`, los baselines, las concesiones, las
instantáneas ni ningún registro sellado, y **no abre ninguna enmienda**. No cambia el adaptador registrado de GI, su
perfil, sus escritores, su instantánea ni su versión. No enciende la compuerta del laboratorio. No calibra `tau`, `B`
ni ninguna ganancia. No elige una frecuencia respiratoria intrínseca. No declara reserva de extracción para GI. No
amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no cambia lo que ve el residente y no es
una revisión docente: **nadie ha revisado nada de esto**.

**Dónde está la medición.** `test_gi_acid_base_mechanism_analysis.py` (capa de **sólo lectura**, prefijo `test_` a
propósito para quedar fuera del censo de módulos raíz, que sigue en **370**) y su arnés
`test_gi_acid_base_mechanism.py`, **25 pruebas**, verdes con la vista previa de certificación y sin ella. Huella de la
medición: `67d595afe2715cedd98d4c7893329a4f8e06fda544ef642eb1b269a4aa74cf91`.

---

## 1 · Vigencia y procedencia: lo primero, porque un número que ya no reproduce no es un candidato

### 1.1 · Los tres valores reproducen exactamente

| cantidad | mandato | leído del árbol | unidad | ¿reproduce? |
|---|---|---|---|---|
| `deficit_to_acid_gain` | 0,16166666666666665 | 0,16166666666666665 | mEq/L por minuto y por unidad de déficit efectivo | **sí** |
| `acid_clearance_tau_min` | 120,0 | 120,0 | minutos (aclaramiento de primer orden) | **sí** |
| `acid_to_drive_gain` | 2,0 | 2,0 | unidades de impulso por mEq/L | **sí** |

Se leen de `clinical_core.acid_base.VALIDATION_CANDIDATE`, que es de donde el repositorio los toma; el módulo de
análisis copia los del mandato **sólo para fijar la comparación**. Las tres frecuencias intrínsecas del apartado 7
también reproducen: **54,112452** (`acs_54m_inferior`), **64,667680** (`opioid_35m`), **58,112545** (`opioid_67f`),
dentro de 5·10⁻⁵ de los valores que el mandato nombra. Su procedencia se conserva tal como el mandato exige:
**inferidas por ajuste, no mediciones independientes**.

### 1.2 · El ancla NO reproduce, y eso es lo que importa

`deficit_to_acid_gain` es un **cociente**, `B / tau`. Que el cociente reproduzca no dice nada de su numerador. `B` se
ancló por la regla que el propio núcleo declara (`acid_base.CANDIDATE_RULE`): la carga de llegada es la carga de
**estado estacionario del déficit de llegada**, `B = A0 / d0`.

| | déficit de llegada del ancla (demanda ×1 / ×1,1) | déficit de llegada **que el adaptador produce hoy** | umbral de equilibrio |
|---|---|---|---|
| `gi_bleed_57m` | 0,40 / 0,50 | **0,0** | 0,3454 |
| `gi_bleed_72f` | 0,15 / 0,25 | **0,0** | 0,2165 |

El `arrival_delivery_ratio` del adaptador registrado vale 1,0 en los dos casos, así que el déficit de llegada es
**exactamente cero**. La llegada no es un estado estacionario de la terna, y la carga ácida de llegada —6,7 y 4,2
mEq/L, derivadas del gas que el banco escribe— **sólo puede bajar**: el aclaramiento `A/tau` supera a la producción
`k·déficit` desde el minuto 0. Deuda: `TD-2150`.

## 2 · Qué mueve declarar la terna: cuatro campos, no tres

Lo esperado era que se movieran **exactamente tres** campos, los tres que el núcleo rehúsa. Medido campo por campo y
minuto a minuto, contra el mismo adaptador sin la vía:

| | lo que pasa |
|---|---|
| `ph`, `pco2_mm_hg`, `bicarbonate_mmol_l` | de **rehusados** a **producidos** (los tres esperados) |
| `respiratory_rate` | **se mueve**, hasta 2,21 /min (57m) y 2,46 /min (72f), **incluida la de llegada** |
| `sbp`, `dbp`, `map` y las otras 12 cantidades derivadas | **idénticas**, diferencia máxima < 10⁻¹² |

**La comprobación de seguridad que esto deja hecha:** el dominio que la autoridad viva de desarrollo de presión de GI
escribe —`sbp`, `dbp`, `map`— **no se mueve** en ninguno de los dos casos. Declarar la vía no cambia nada que la
autoridad escriba.

**La cuarta cantidad no la mueve el mandato.** Las tres ganancias que fija no tocan la frecuencia respiratoria. La
mueve una **cuarta cantidad que el mismo candidato arrastra**: la frecuencia respiratoria intrínseca de **16,0, igual
en los dos casos**, donde el mandato pide «conserva las variables individuales declaradas por cada paciente» y «no
impongas valores universales de familia cuando corresponden a características individuales». El bicarbonato y la PaCO₂
de llegada sí son individuales y se leen del banco (17,3/31,0 y 19,8/33,0); la intrínseca no lo es.

### 2.1 · Observada, intrínseca y compensada: las tres frecuencias respiratorias

Es la estructura que el ciclo de la frecuencia cardíaca separó, aplicada a la respiración. El núcleo ya la publica por
su cuenta, y reporta el desacuerdo en vez de absorberlo en un residual:

| caso | observada (el caso) | intrínseca (el candidato) | compensación | modelada | desacuerdo | fracción ácida de la FR |
|---|---|---|---|---|---|---|
| `gi_bleed_57m` | 26,0 | 16,0 | 10,372902 | 26,372902 | **+0,372902** | 39,9 % |
| `gi_bleed_72f` | 24,0 | 16,0 | 7,134422 | 23,134422 | **−0,865578** | 29,7 % |

**La prohibición del apartado 13 se cumple y está medida**: la fracción de la taquipnea atribuible a acidemia **no se
impone**, se deriva del gas que cada caso tiene escrito, y sale **distinta en cada uno** (39,9 % contra 29,7 %).

### 2.2 · La alternativa individualizada, medida y conservada sin elegirla

Como `RR = intrínseca + S·(1 − e^(−impulso/S))` es monótona en la intrínseca y el impulso no depende de ella, la
intrínseca que reproduce **exactamente** la frecuencia de llegada que el caso declara es `observada − compensación`,
sin resolver nada numéricamente: **15,627098** (57m) y **16,865578** (72f). Deja el desacuerdo en cero y **no mueve
ninguna otra cantidad**.

**No se adopta por omisión**, y las dos lecturas quedan conservadas, porque adoptarla deja la llegada exacta **por
construcción** y con eso deja de reportarse un desacuerdo que el núcleo reporta a propósito; y porque una sola
observación de llegada **no identifica** por separado la intrínseca y el impulso: cualquier par que sume la observada
reproduce la llegada. Es la misma incertidumbre que el apartado 7 nombra para la frecuencia cardíaca. Deuda:
`TD-2152`.

## 3 · Deterioro, reanimación, estabilización y recuperación, no sólo el minuto cero

Ocho trayectorias, con las órdenes que la familia **ya mapea** (ninguna inventada, 0 huecos):

| caso · régimen | carga ácida | forma | HCO₃ | pH | FR | minutos que la carga sube |
|---|---|---|---|---|---|---|
| 57m · deterioro | 6,700 → 4,786 | cae | 17,30 → 19,21 | 7,3696 → 7,3733 | 26,37 → 23,95 | **0 / 60** |
| 57m · sangre | 6,700 → 4,074 | cae | 17,30 → 19,93 | 7,3696 → 7,3706 | 26,37 → 22,95 | 0 / 60 |
| 57m · cristaloide | 6,700 → 4,312 | cae | 17,30 → 19,69 | 7,3696 → 7,3718 | 26,37 → 23,29 | 0 / 60 |
| 57m · control de fuente | 6,700 → 4,074 | cae | 17,30 → 19,93 | 7,3696 → 7,3706 | 26,37 → 22,95 | 0 / 60 |
| 72f · deterioro | 4,200 → 3,273 | cae y sube | 19,80 → 20,73 | 7,4010 → 7,3943 | 23,13 → 21,76 | 3 / 60 |
| 72f · sangre | 4,200 → 2,561 | cae | 19,80 → 21,44 | 7,4010 → 7,3858 | 23,13 → 20,63 | 0 / 60 |
| 72f · cristaloide | 4,200 → 2,798 | cae | 19,80 → 21,20 | 7,4010 → 7,3890 | 23,13 → 21,01 | 0 / 60 |
| 72f · control de fuente | 4,200 → 2,561 | cae | 19,80 → 21,44 | 7,4010 → 7,3858 | 23,13 → 20,63 | 0 / 60 |

**Dos lecturas materiales salen de esta tabla.**

1. **El paciente no tratado mejora.** En deterioro puro el bicarbonato **sube** en los dos casos. Deuda: `TD-2151`.
2. **El control definitivo de la fuente es invisible para el gas.** Las filas de «sangre» y «control de fuente» son
   **idénticas bit a bit** —diferencia `0,000e+00` en las cuatro cantidades— aunque la hemostasia sí cambie al
   paciente: la sangre vertida pasa de 150,00 a 69,00 mL y el volumen de 350,91 a 431,91 mL. Transfundido, el déficit
   queda **clavado en 0** por el recorte `max(0, …)` y toda diferencia de entrega se vuelve invisible para la
   producción de ácido. Toca `C-D13` de frente. Deuda: `TD-2154`.

### 3.1 · La comprobación que el apartado 14 obliga a hacer: 60, 120 y 240 minutos

> «No adoptes los candidatos de 240 minutos sin comprobar su comportamiento en encuentros de 60 y 120 minutos.»

Comprobado, sin tratar:

| caso · horizonte | carga ácida | HCO₃ | pH | ¿mejora sin tratar? | minuto en que el déficit cruza el umbral |
|---|---|---|---|---|---|
| 57m · **60** | 6,700 → 4,786 | 17,30 → 19,21 | 7,3696 → 7,3733 | **sí** | **nunca** |
| 57m · 120 | 6,700 → 4,972 | 17,30 → 19,03 | — | sí | 118 |
| 57m · **240** | 6,700 → **8,554** | 17,30 → **15,45** | 7,370 → 7,352 | **no** | 118 |
| 72f · **60** | 4,200 → 3,273 | 19,80 → 20,73 | 7,4010 → 7,3943 | **sí** | **nunca** |
| 72f · 120 | 4,200 → 4,056 | 19,80 → 19,94 | — | sí | 74 |
| 72f · **240** | 4,200 → **8,218** | 19,80 → **15,78** | — | **no** | 74 |

El candidato corre **al derecho a 240 minutos** —el régimen en el que se validó— y **al revés a 60**, que es el
horizonte del encuentro. Es exactamente la trampa que el mandato mandó buscar.

### 3.2 · La sonda que separa «la terna está mal» de «la llegada está mal»

Poniendo el déficit de llegada sobre el que el propio candidato se ancló, y volviendo a correr los mismos 60 minutos:

| caso · lectura | déficit de llegada | carga ácida | HCO₃ | FR | minutos que la carga sube |
|---|---|---|---|---|---|
| 57m · **como vive hoy** | 0,0 | 6,700 → 4,786 | 17,30 → 19,21 | 26,37 → 23,95 | 0 / 60 |
| 57m · **en el ancla del candidato** | 0,40 | 6,700 → **7,557** | 17,30 → **16,44** | 26,37 → **27,34** | **60 / 60** |
| 72f · como vive hoy | 0,0 | 4,200 → 3,273 | 19,80 → 20,73 | 23,13 → 21,76 | 3 / 60 |
| 72f · en el ancla del candidato | 0,15 | 4,200 → **4,312** | 19,80 → **19,69** | 23,13 → **23,29** | **36 / 60** |

Con el ancla, el mecanismo corre en la dirección clínicamente esperada dentro del encuentro: la carga sube, el
bicarbonato baja y la frecuencia respiratoria sube. **La terna no es lo que está mal.** El `arrival_delivery_ratio` de
la sonda se declara `synthetic_probe`, que es la procedencia que el núcleo exige para un parámetro de caso fuera de su
valor neutro; **no se elige ningún valor para ningún paciente y ningún adaptador cambia**. Un control positivo
comprueba que la guarda del núcleo **muerde**: sin declarar la procedencia, el parámetro se rechaza.

Un detalle que la medición obliga a decir: el ancla de la demanda ×1 supera el umbral de llegada en el varón y **no**
en la mujer, porque `B` = 19,4 es la **media geométrica de las cuatro combinaciones** y no el ancla propia de cada caso
(las suyas serían 16,75 y 28,0). Aun así, en los dos la carga termina más alta y sube en más minutos.

## 4 · Coherencia causal dentro de la misma trayectoria

> «No construyas diecisiete soluciones aisladas para diecisiete observables.»

**Ocho invariantes, 488 minutos medidos, 0 violaciones.** Cada una es una relación del **propio núcleo**, no un rango
clínico, y **ninguna impone una presentación clínica**:

1. el bicarbonato es el de llegada menos lo ganado desde la llegada (identidad, no ajuste);
2. el impulso es la ganancia por la carga: el **único** camino de la carga a la respiración;
3. la FR sale del impulso por la saturación del núcleo y nunca cae por debajo del piso intrínseco;
4. carga e impulso se mueven **juntos**, nunca en sentidos opuestos;
5. impulso y FR, lo mismo;
6. más carga, **menos** bicarbonato: la otra cara de (1);
7. el pH sale de HCO₃ y PaCO₂ por la **misma ecuación por los dos lados**;
8. el bicarbonato nunca deja de ser positivo.

Un control positivo comprueba que las identidades **muerden** y no se dan por buenas.

### 4.1 · El lactato no sustituye a la carga ácida, y el cero dice por qué

> «No uses el lactato como sustituto universal de toda la carga ácida.»

Se cumple, y de la forma más tajante posible: en los 61 minutos de los dos casos el lactato vale **0,0 y no se mueve**,
mientras la carga ácida sí. Nada del gas lee el lactato y la propia fuente lo declara. Pero el cero es el hallazgo: es
**el mismo cero de aguas arriba** de `TD-2150`, porque el lactato también se produce del déficit efectivo. Hoy no se
puede comprobar en GI si las dos cantidades se separan como deberían, porque una de las dos nunca arranca. La
comprobación queda **declarada y no hecha**. Deuda: `TD-2153`.

## 5 · Apartado 9: la hemoglobina es una concentración, y el gramo por unidad es referencia

Los **siete** términos que el apartado 9 manda separar **ya existen** en `clinical_core.state.BloodState` (P2I-2T):
seis son campos declarados —sangre vertida en mL y en masa eritrocitaria, transfundida en mL y en masa, relleno
transcapilar, cristaloide entrado— y el séptimo, el volumen circulante, es una propiedad **derivada** de ellos. Esta
capa los **lee** y no escribe ninguno. La hemoglobina sale de `derived.blood_haemoglobin`: contenido eritrocitario
sobre volumen circulante.

Medido a 60 minutos, con la ganancia de cada brazo contra el mismo paciente sin intervenir:

| brazo | Hb del 57m | ganancia | Hb del 72f | ganancia |
|---|---|---|---|---|
| sin intervenir | 6,70 → 6,67 | — | 6,40 → 6,37 | — |
| **1 unidad** al min 10 | 6,70 → 7,64 | **+0,967** | 6,40 → 7,36 | **+0,987** |
| 2 unidades al min 10 | 6,70 → 8,21 | +1,532 | 6,40 → 7,94 | +1,565 |
| 1 unidad **+ 1000 mL** de cristaloide | 6,70 → 7,52 | +0,845 | 6,40 → 7,24 | +0,869 |

**Las dos mitades de la frase del mandato se cumplen, y la segunda es la que importa.**

1. **La referencia se cumple sin estar impuesta**: una unidad da **+0,97 y +0,99 g/dL**, y nadie escribió ese número
   en ninguna parte — emerge de masa sobre volumen.
2. **No es un efecto obligatorio de toda transfusión**: dos unidades dan **+1,53**, no +1,93, porque la segunda entra
   en un volumen mayor; y una unidad **con cristaloide al lado** da **menos** que la unidad sola (+0,85 contra +0,97),
   porque la dilución se lleva parte de la ganancia de concentración. Eso es `C-D13` comportándose como `C-D13` dice.
3. **No hay caída universal por hora**: sin intervenir la concentración queda **casi donde estaba** (6,70 → 6,67) pese
   a haber perdido sangre de verdad (150 mL y su masa eritrocitaria), porque perder **sangre entera** se lleva
   contenido y volumen en la misma proporción.

Este tramo del apartado 9 **no deja deuda**: `GI-D1`, `GI-D2` y `C-D13`, en lo que toca a la conservación de masa y
volumen, están resueltas en el núcleo y aquí quedan **comprobadas** y no sólo afirmadas.

## 6 · Recaída: la quinta forma, con lo que no es construible dicho

Una recaída **de la enfermedad** —resangrado, hemostasia incompleta— **no está implementada en ninguno de los dos
motores**, de modo que no es medible sin inventar fisiología, y no se inventa. Las dos que sí existen:

| recaída | ¿llega al paciente? | ¿la registra el gas? |
|---|---|---|
| **retirar la reanimación** (el `stop` del cristaloide, que la familia ya mapea) | **sí**: el cristaloide entregado deja de crecer en el minuto 31 y se queda en 125,0 mL | **no**: la carga ácida sigue bajando de forma monótona en los dos casos |
| la **forma en U del no tratado** a 240 minutos | no es una intervención | **sí**: `FALLS_THEN_RISES`, pero el cruce ocurre en el minuto 118 y 74, **fuera** del encuentro |

La retirada de la reanimación llega al paciente y es invisible para el gas por la **misma causa** que el control
definitivo de la fuente lo es (§3, `TD-2154`): el déficit está recortado en cero y absorbe toda diferencia de entrega.
La única recaída que el gas muestra es la del **propio mecanismo**, y está fuera del horizonte del encuentro.

## 7 · La resolución, con su procedencia, su incertidumbre y su reversibilidad

`GI_D3_ACID_BASE_DEVELOPMENT_RESOLUTION_V1`, estado
`PROVISIONAL_DEVELOPMENT_CONFIGURATION_NOT_CLINICALLY_VALIDATED`:

| qué | valor | procedencia |
|---|---|---|
| las tres ganancias | 0,16166666666666665 · 120,0 · 2,0 | el mandato, reproducidas del núcleo dígito a dígito |
| eficiencia ventilatoria | 1,0 | referencia estructural, no una elección |
| gas de llegada | por caso: 17,3/31,0 y 19,8/33,0 | **el banco de casos**: variables individuales que el mandato manda conservar |
| FR intrínseca | **ABIERTA** | el candidato trae una constante de familia; la alternativa por caso está medida; **ninguna elegida** |

**Incertidumbre.** Que el valor sea común en el repositorio **no demuestra** que una hemorragia digestiva produzca
ácido por el **mismo** acoplamiento déficit → ácido que un infarto o una crisis asmática. Y el ancla de la carga
estacionaria **no reproduce** en el estado de llegada del adaptador registrado.

**Reversibilidad.** Nada ejecutable se encendió: la vía se declara sobre la **copia de desarrollo no registrada** que
el repositorio ya construía, la compuerta del laboratorio sigue **apagada por omisión**, y revertir es **borrar esta
capa**.

### 7.1 · Por qué la compuerta se conserva apagada, que es una decisión y va dicha

El mandato ordena no dejar mecanismos apagados «porque nadie ha elegido una constante provisional». La constante **está
elegida y declarada**: ése era el motivo original de la compuerta y ya no existe. Lo que la conserva ahora es
**distinto y está medido**: encenderla publicaría un gas que, en el horizonte del encuentro, hace que una hemorragia
digestiva no tratada mejore. Esa es una razón clínica, no una decisión sin tomar, y por eso la compuerta queda con
`TD-2151` como su motivo declarado en vez de con un hueco.

## 8 · Dependencia declarada, y lo que sigue

Todo lo que bloquea este tramo converge en **un** punto de aguas arriba: **`D0`, la severidad de llegada no declarada**
de `gi_bleed_57m` y `gi_bleed_72f`. Es el mismo hueco que ya se había medido como causa única de que otros cuatro
observables no se movieran, y aquí explica las cuatro deudas: el ancla que no reproduce (`TD-2150`), la dirección
invertida en 60 minutos (`TD-2151`), el lactato en cero (`TD-2153`) y el control de fuente invisible (`TD-2154`).

**No se declara aquí**, porque elegir la severidad de llegada de un paciente es una decisión clínica sobre un caso
concreto y porque el apartado 12 fija el orden: **resolver la entrega de llegada antes de seleccionar la reserva**.
Tampoco se toca la reserva de extracción, que en GI está en su valor neutro de 1,0 y por tanto ya da el déficit
**máximo**: subirla lo reduciría, que es exactamente lo que ese apartado prohíbe.

Lo que queda preparado y no hecho: con `D0` resuelta, las ocho invariantes, las ocho trayectorias, los tres horizontes
y la sonda del ancla vuelven a correr sin cambiar una línea, y la comparación entre las dos lecturas de la frecuencia
intrínseca queda lista para una decisión clínica.
