# La cinética del sangrado y de la reposición: `C-D12`, `C-D13` y `C-D14` llevadas a donde el mandato las mandó

**Encargo que lo autoriza:** las tres decisiones que el usuario resolvió el 2026-12-29 sobre
`docs/PHASE9_INTRAVASCULAR_BALANCE.md`. Literales:

- **`C-D12`** — autorizado «el desarrollo de una **cinética de distribución, retención y eliminación fundamentada**»,
  distinguiendo volumen administrado, volumen circulante, redistribución, pérdida activa y relleno transcapilar. Con
  tres prohibiciones: «**No adoptes el 5 % de retención del cristaloide ni una relación fija entre sangre y
  cristaloide como verdad universal**»; «**No contabilices dos veces la pérdida hemorrágica**»; y «las modificaciones
  que alteren una instantánea previamente ratificada deben construirse como **candidatos independientes**».
- **`C-D13`** — aprobado que la evolución depende del balance efectivo **y del estado del paciente**, con la
  advertencia que es el corazón del encargo: «**no consideres resuelto el problema de escala del sangrado únicamente
  porque el paciente se deteriore después de varias horas**». Y la exigencia: escenarios de distintas severidades,
  ritmos de pérdida y tiempos de control, cuyos desenlaces **emerjan del mecanismo**, sin forzar ninguno.
- **`C-D14`** — aprobado el lector sucesor con `DELIBERATE_PHYSIOLOGICAL_DIFFERENCE`, y lo que faltaba: «**prepara las
  entradas específicas para `V_ml_eq` y `spo2`**». Con dos límites: no reclasificar una divergencia como aceptada
  sólo porque su causa matemática esté explicada, y no permitir que la categoría **oculte regresiones estructurales o
  críticas**.

**Rama:** `phase-10-bleeding-kinetics`, desde `2d8292ca`. **Capa:** `intravascular/` (`kinetics`, `scenarios`,
`deliberate`; el paquete sigue sin importar nada del repositorio). **Medición:**
`test_bleeding_kinetics_analysis.py`. **Aserciones:** `test_phase10_bleeding_kinetics.py` (52 pruebas).

**Qué NO hace esta etapa.** No elige ni calibra ninguna magnitud, no transfiere ninguna autoridad, no abre ninguna
concesión, no toca ninguna bandera (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no cambia lo que ve el
residente, no edita `clinical_core/`, el lector, `validation/`, los baselines, `clinical_cases.py`, las concesiones,
las instantáneas ni ningún registro sellado, no reescribe ningún digesto histórico, no toca el clasificador histórico
de divergencias, no llama a ninguna IA, no toca la red, no toca la puntuación y no inicia el piloto. **Ninguna persona
docente ha revisado ninguna trayectoria de esta etapa.**

---

## 1 · `C-D12` · La cinética, y el ancla que permite construirla sin tocar el núcleo

Antes de comparar nada hay que poder comparar. `intravascular/kinetics.py` reproduce la **recurrencia** del
integrador del núcleo (`fluids.Crystalloid.contribute`: de lo entregado entra `effective_ml_per_ml`, de eso
`transient_share` va a un depósito y el depósito se vacía de primer orden con `leak_tau_min`) y, con los parámetros
del núcleo, **da exactamente el mismo libro**:

| caso | brazo | minutos | brecha de lo distribuido | brecha de lo redistribuido |
|---|---|---:|---:|---:|
| varón de 57 años | 1 L de salino | 225 | **0,0 mL** | **0,0 mL** |
| varón de 57 años | combinado | 241 | **0,0 mL** | **0,0 mL** |
| mujer de 72 años | 1 L de salino | 241 | **0,0 mL** | **0,0 mL** |
| mujer de 72 años | combinado | 241 | **0,0 mL** | **0,0 mL** |

Cero, no «dentro de tolerancia». Por eso comparar candidatos con esta recurrencia es comparar lo que el núcleo haría,
y **no hace falta editar `clinical_core/`** para preguntarse qué pasaría con otra retención.

### 1.1 Las cinco cantidades, y la pérdida que vive en el pool y no en una ruta

El encargo manda distinguir cinco. La capa las separa **estructuralmente**, que es distinto de nombrarlas:

| etapa de la ruta | de dónde sale |
|---|---|
| **volumen administrado** (`administered_ml`) | el registro interno de la intervención |
| **distribuido** (`distributed_ml`) | lo que de eso entró a la circulación |
| **redistribuido** (`redistributed_out_ml`) | lo que de eso volvió a salir |
| **retenido** (`retained_ml`) | distribuido − redistribuido: el **volumen circulante** que la ruta aportó |

Y los dos procesos del **pool**, que no pertenecen a ninguna ruta: **pérdida activa** (`shed_ml`) y **relleno
transcapilar** (`refill_ml`). La reconciliación es una sola:

```
neto = Σ retenido de las rutas − pérdida + relleno
```

## 2 · La prohibición 1, medida: ni siquiera hay **un** 5 % que adoptar

El hallazgo que esta etapa no esperaba. El repositorio tiene **dos** núcleos de retención del cristaloide corriendo,
y **no coinciden**:

| núcleo | dónde vive | `e` | `s` | `τ` | retención asintótica | de 1 L quedan | semivida | asimetría implícita frente a los glóbulos |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| punto anterior de la sombra | `runtime_authority_pair.OLDER_POINT` | 0,125 | 0,6 | 30,0 | **5,000 %** | 50,0 mL | 20,8 min | **20,0 : 1** |
| instantánea **ratificada** | `runtime_pressure_snapshot.BINDING['crystalloid_kernel']` | 0,213115961 | 0,835 | 60,624 | **3,516 %** | 35,2 mL | 42,0 min | **28,4 : 1** |

El segundo es el que **la autoridad viva de desarrollo de presión de GI ejecuta** (`GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1`,
`RATIFIED_FOR_DEVELOPMENT_EXPERIMENTS`). El primero es el que mide el estudio en sombra del balance. Las dos cifras
son **comparables** porque la retención asintótica es adimensional —mililitros retenidos por mililitro
administrado—; lo que **no** es comparable sin reabrir la calibración de presión es su efecto en mmHg, y esta etapa
no lo intenta. En la coordenada enlazada tasa/escala, que es la que la región conjunta declara, los dos puntos valen
0,003000 y 0,003326 por minuto.

Lo publicado en `docs/PHASE9_INTRAVASCULAR_BALANCE.md` §2 **es correcto**: mide el punto que el estudio en sombra
corre. Lo que no estaba dicho es que la autoridad corre otro. De modo que la prohibición del mandato queda sostenida
**por medición y sin ningún juicio clínico**: «el 5 %» no es un número del repositorio, es el número de **uno** de
sus dos núcleos.

### 2.1 La relación entre las dos rutas no es una constante, y pedirla levanta

`kinetics.the_ratio()` **no existe**: llamarla lanza una excepción con la razón. Lo que hay es `ratio_band`, que
exige nombrar los dos candidatos y la posición y devuelve un intervalo. Sobre los **12** pares declarados, el rango
completo va de **1,4 : 1** a **20,0 : 1** — más de un orden de magnitud. Y la fuente se comprueba con una prueba de
AST: la **única** asignación numérica de módulo en `kinetics.py` es `EPS`; no hay ninguna constante de retención ni
de relación suelta en la capa.

### 2.2 Los tres parámetros no son identificables desde la retención

**Es el hallazgo que cambia la pregunta que hay que hacerle a una persona docente.** El asíntota fija sólo el
*producto* `e × (1 − s)`. Tres triples con el **mismo** asíntota del 5,00 %, con la misma τ y sobre el mismo litro:

| triple | retenido a los 5 min | a los 15 | a los 30 | a los 60 | a los 120 |
|---|---:|---:|---:|---:|---:|
| `e` 0,0625 · `s` 0,2 | 20,4 mL | 59,7 | 55,9 | 52,2 | 50,3 |
| `e` 0,1250 · `s` 0,6 *(el del núcleo)* | 39,3 mL | 108,0 | 85,2 | 63,0 | 51,8 |
| `e` 0,5000 · `s` 0,9 | 152,5 mL | **398,3** | 261,2 | 127,7 | 60,5 |

**338,6 mL de diferencia a los quince minutos, con el mismo asíntota.** Así que «la efectividad del cristaloide» no
es un número que ninguna observación de retención determine. Lo que una decisión docente **puede** dar son **dos**
hechos independientes —cuánto queda al final y en cuánto tiempo se llega— y el tercero queda libre. Pedir tres
números sería pedir precisión que los datos no sostienen.

### 2.3 Los siete candidatos, con su procedencia por clase y su **consecuencia clínica**

Ninguno está elegido. Cada uno trae su banda (nunca un punto), su clase de procedencia y la instantánea ratificada
que alteraría. Cuatro para el cristaloide y tres para los glóbulos; **3 `PUBLISHED`, 1 `INFERENCE`, 3
`MODELLING_DECISION`**.

Y lo que el registro de decisiones exige y una tabla de mililitros no da: **qué paciente produce cada uno**. Varón de
57 años, 1 litro de salino, tasa publicada, mismo perfil y mismas órdenes; sólo cambia la retención:

| candidato | posición | retención | PAM 30 | PAM 60 | **PAM 120** | PAM 240 | relleno 120 | neto 120 | se detiene |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `core_as_is` **(lo que corre hoy)** | punto medio | 5,0 % | 66,8 | 53,9 | **33,2** | — | 6,97 s | −195,9 mL | **min 225** |
| `volume_kinetics_normovolaemic` | inferior | 15,0 % | 88,6 | 70,5 | **49,1** | 15,8 | 6,00 s | −105,0 mL | no |
| `volume_kinetics_normovolaemic` | punto medio | 20,0 % | 102,2 | 83,9 | **57,3** | 24,8 | 5,49 s | −53,4 mL | no |
| `volume_kinetics_normovolaemic` | superior | 25,0 % | 114,0 | 96,8 | **65,8** | 33,4 | 4,97 s | +3,1 mL | no |
| `atls_teaching_ratio` | punto medio | 33,3 % | 119,5 | 98,9 | **71,7** | 45,6 | 4,61 s | +45,0 mL | no |
| `volume_kinetics_hypovolaemic` | punto medio | 37,5 % | 138,0 | 126,2 | **100,6** | 55,5 | 2,84 s | +286,5 mL | no |
| `volume_kinetics_hypovolaemic` | superior | 50,0 %¹ | 122,8 | 115,3 | **98,4** | 63,0 | 2,98 s | +265,1 mL | no |

¹ *No admisible con la fracción transitoria del núcleo: ese asíntota exigiría que entre más de lo administrado. Se
**declara** en vez de ajustarse, y por eso corre con una fracción transitoria menor y una τ mayor — razón por la que
su PAM a los 120 es más baja que la del punto medio pese a retener más.*

**La consecuencia clínica de `C-D12`, dicha en una línea: la misma orden —un litro de salino— deja al mismo paciente
con PAM 33 o con PAM 72 a las dos horas, según una decisión de modelado que nadie tomó.** Y con el candidato que hoy
corre es el **único** de los siete que pierde el gasto antes del horizonte largo.

### 2.4 La prohibición 2: la pérdida aparece exactamente una vez

Estructural, no prometido: los términos de una ruta son cinco y la pérdida **no es ninguno** de ellos. Medido sobre
los libros reales de los dos pacientes y los cuatro brazos, en los minutos 0, 60 y 120: **cero problemas** en todos,
con al menos seis libros con pérdida en curso. Y su control positivo, que es lo que lo hace una medición: el mismo
libro con la pérdida metida **dentro** de la ruta de los glóbulos —la forma exacta de contarla dos veces— se detecta,
con el motivo `the_route_kinetics_carries_a_pool_term`. Los **cinco** motivos de la guarda muerden **solos**, probado
uno a uno con un libro por motivo.

### 2.5 La prohibición 3: candidatos independientes

Cada candidato nombra la instantánea ratificada que alteraría (`GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1`; cinco de
los siete la alterarían, uno la **confirma** y otro no la toca) y declara que **no la muta**. Los candidatos se
llevan al núcleo con `dataclasses.replace` sobre el **contribuyente**, que es donde esos tres parámetros viven como
parámetros de la orden. Comprobado tras correr las 16 filas de la tabla: el núcleo de la instantánea está byte a
byte como estaba y su `CONFIGURATION_DIGEST` se re-deriva igual.

---

## 3 · `C-D13` · Los tres ejes, y los desenlaces que emergieron

**144 escenarios por paciente**, producto cartesiano completo de los cuatro ejes: posición de llegada (las **tres**
que la familia ya publica para su banda de déficit de volumen) × ritmo de pérdida (2,5 — la publicada —, 5,0 y 10,0
mL/min) × minuto del control definitivo de la fuente (nunca, 30, 60, 120) × dosis (nada, 1 L de salino, 1 unidad, 2
unidades). **288 corridas en total.**

Que no se fuerza ningún desenlace es **estructura y no promesa**, y las tres piezas se comprueban por separado:

1. **`Scenario` no tiene campo de desenlace.** Sus cuatro campos son los ejes; ninguno nombra un desenlace. No hay
   dónde escribir «que se deteriore».
2. **La rejilla es el producto cartesiano completo**, y `selected_by_outcome` es `False`: ningún escenario entra ni
   sale por lo que produzca. Las celdas aburridas se reportan igual.
3. **El clasificador no recibe el escenario.** Comprobado sobre su **firma**: sus parámetros son `series`, `channel`,
   `stopped` y `better_is_lower`, y ninguno es el escenario. No puede saber qué «debería» pasar.

El grano con que se decide qué es un cambio tampoco es una tolerancia inventada: es la **resolución con que el valor
existe para quien lo mira** — la sala muestra la presión en mmHg enteros, y el libro de la sangre se lleva en
mililitros.

### 3.1 Qué salió, sin curar nada

| | frontera del núcleo | sin alejarse | deterioro monótono | estabilización | recuperación | recaída tras mejoría |
|---|---:|---:|---:|---:|---:|---:|
| varón 57 · libro del volumen | 52 | 0 | 11 | **0** | 13 | 68 |
| varón 57 · presión visible | 52 | 1 | 12 | **0** | 13 | 66 |
| mujer 72 · libro del volumen | 38 | 0 | 13 | **0** | 20 | 73 |
| mujer 72 · presión visible | 38 | 2 | 16 | **0** | 19 | 69 |

**Cuatro de los seis desenlaces emergieron**, y ninguno está escrito en ningún escenario: deterioro, recuperación,
recaída y la frontera en que el núcleo se niega a mostrar un pulso sin gasto. La **recaída** es, con diferencia, la
más frecuente, y su mecanismo es el que el principio aprobado describe: la unidad repone, el balance sube, y el
sangrado que sigue se lo lleva.

### 3.2 La estabilización **no** emergió, y la razón está medida

No se le inventa una etiqueta. La clase exige terminar **dentro del grano de la llegada**, y con la fracción residual
que el propio caso declara tras la hemostasia —**0,1** de la tasa, un parámetro del adaptador certificado que esta
etapa no toca— la pérdida **nunca se detiene**: el libro sigue derivando para siempre y ningún curso vuelve a su
llegada y se queda ahí.

Lo que sí emerge es **deterioro con cola plana**, y se cuenta aparte en vez de renombrarlo — con las **tres** ventanas
a la vez, porque elegir una sola sería introducir una precisión que nada fundamenta:

| | terminan peor que su llegada | de ésos, con cola plana a 30 min | a 60 min | a 120 min |
|---|---:|---:|---:|---:|
| varón 57 · **presión visible** | 50 | 18 | **9** | 4 |
| varón 57 · **libro del volumen** | 50 | 3 | **0** | 0 |
| mujer 72 · **presión visible** | 64 | 23 | **15** | 8 |
| mujer 72 · **libro del volumen** | 64 | 3 | **0** | 0 |

**Lo que el residente ve puede llevar una hora quieto mientras el libro sigue drenando.** Es, de todo lo medido en
esta etapa, lo que más se parece a una enseñanza, y no se forzó: salió de contar.

### 3.3 El balance es común; la consecuencia es del paciente

La otra mitad del principio aprobado, y resultó más nítida de lo esperado. En los **68** grupos comparables —misma
tasa, mismo control, misma dosis, las tres posiciones de llegada alcanzando el horizonte—:

- la diferencia del libro de la sangre entre las tres posiciones es **0,0 mL**, exactamente;
- la diferencia de la presión que ese **mismo** libro produce llega a **85,1 mmHg**.

**La posición de llegada no cambia un solo mililitro del balance y cambia hasta 85 mmHg de su consecuencia**, además
del minuto en que el núcleo se queda sin gasto.

Y una advertencia sobre el propio eje, porque «más grave» no es un solo número en esta banda. La banda mueve a la vez
la posición en la curva de precarga **y** la referencia euvolémica, y la conversión a mililitros es logarítmica:

| caso | posición | precarga de llegada | referencia | déficit expresado |
|---|---|---:|---:|---:|
| varón 57 | inferior | **0,20** | 0,6 | 577,6 mL |
| varón 57 | punto medio | 0,35 | 0,7 | 644,3 mL |
| varón 57 | superior | **0,50** | 0,8 | **763,6 mL** |

El punto **más comprometido en la dinámica** (precarga 0,20) es el que expresa **menos** mililitros de déficit. Las
dos caras son ciertas y no apuntan al mismo sitio; quien decida tiene que saber cuál de las dos está mirando.

---

## 4 · La advertencia del encargo: un reloj largo **no** arregla la escala

Es el corazón de `C-D13` y conviene decirlo sin adornos. **Lo que un horizonte largo demuestra**: que el mecanismo
del balance efectivo produce deterioro cuando la pérdida supera a lo retenido. Eso queda demostrado y no se discute.
**Lo que no demuestra**: que el ritmo sea el de la enfermedad.

Contrastado con los umbrales publicados de pérdida sanguínea, a la tasa publicada de 2,5 mL/min:

| umbral | mL | minutos para alcanzarlo | horas | ¿dentro del horizonte publicado (120)? | ¿dentro del largo (240)? | tasa que haría falta para alcanzarlo a los 120 |
|---|---:|---:|---:|---|---|---:|
| inicio de clase II | 750 | **300** | 5,0 | **no** | **no** | 6,25 mL/min |
| inicio de clase III | 1 500 | **600** | 10,0 | **no** | **no** | 12,5 mL/min |

**[PUBLICADO]** las clases de la enseñanza clásica del trauma empiezan alrededor del 15 % y del 30 % de la volemia,
del orden de 750 y 1 500 mL en un adulto. **[INFERENCIA, declarada]** el adulto de esa tabla es de unos 70 kg y 5 L
de volemia, y **los casos de esta familia no declaran peso**, de modo que el porcentaje de volemia **no es
calculable** y sólo se usan los mililitros; además la tabla está publicada como orientación y su validación muestra
que los signos no siguen sus escalones con fidelidad.

En números del propio encuentro: en el horizonte publicado el paciente pierde **300 mL**, que es el **46,6 %** de los
644 mL con que ya llegó; la pérdida activa tarda **258 minutos** en igualar el déficit de llegada. Y lo que más lo
dice, porque es el escenario clínicamente realista:

| control de la fuente | sangre perdida en ese minuto | sangre perdida a las 4 horas | fracción residual |
|---|---:|---:|---:|
| minuto 30 | **72,8 mL** | 125,3 mL | 0,1 |
| minuto 60 | **147,8 mL** | 192,8 mL | 0,1 |

**Con la endoscopia a los 30 o a los 60 minutos, el encuentro entero de cuatro horas pierde menos de 200 mL.** El
veredicto de la lectura es uno solo en los dos pacientes: `THE_SCALE_IS_NOT_RESOLVED_BY_A_LONGER_HORIZON`. La escala
sigue siendo `C-D7`, abierta a propósito, y alargar el reloj no cambia una tasa.

Conviene además señalar una **convergencia** que no es una elección. La tasa que haría falta para alcanzar el umbral
publicado de clase II dentro del horizonte publicado es **6,25 mL/min**, y ésa es exactamente la primera fila del
barrido ya publicado (`docs/PHASE9_INTRAVASCULAR_BALANCE.md` §3) en la que el paciente, con **dos** unidades y al
minuto 120, termina **peor que su llegada** (`DETERIORATED`, neto −90,93 mL; el signo cambia justo antes, a 5,00
mL/min, donde el neto es exactamente cero). Es también la celda que ese estudio señala como la que enseña las dos
mitades del principio a la vez. Dos caminos independientes —un umbral publicado de pérdida y el punto de equilibrio
de la reposición— apuntan a la misma región. **No se elige**: se reporta, y sigue siendo `C-D7`.

---

## 5 · `C-D14` · Las dos entradas, preparadas, y las dos mordidas que impiden tapar una regresión

### 5.1 La sucesión tiene ahora tres niveles y conserva los tres

1. `runtime_shadow._classify` — **la garantía histórica**. No se importa, no se edita, no se envuelve en el sitio.
2. `intravascular/divergence.py` — **el primer sucesor** (Fase 9). **No se editó**: `intravascular/deliberate.py` lo
   llama, le entrega el registro y le deja hacer sus propias cuatro comprobaciones y su mordida de dirección.
3. `intravascular/deliberate.py` — **el segundo sucesor**: trae las dos entradas y dos mordidas más.

Comprobado con `git diff` contra el commit base: `runtime_shadow.py` y `intravascular/divergence.py` están byte a
byte como estaban. **El segundo sucesor no añade ninguna clase nueva**: reutiliza la del primero.

### 5.2 Las dos entradas, con dirección comprometida de antemano, fundamento y evidencia

| | `V_ml_eq` | `spo2` |
|---|---|---|
| **dirección, declarada antes de medir** | `HIGHER_THAN_LEGACY` | `UNMOVED_WHILE_LEGACY_MOVES` |
| **fundamento** | `DECLARED_MODELLING` | `DECLARED_MODELLING` |
| **mecanismo** | `blood.refill_ml` (`PLASMA_REFILL`): el núcleo tiene relleno transcapilar y el motor heredado **no lo tiene en absoluto** | ninguno que mueva el valor: la **inmovilidad** es el mecanismo, y `C-D3` y el punto D3 del mandato la exigen |
| **evidencia** | **[MEDIDO]** en 2 345 minutos, brecha de 169,8 mL-eq donde el neto baja de la llegada y, restado el relleno, residual de **2,2 × 10⁻¹¹**. **[PUBLICADO]** el relleno transcapilar tras una hemorragia es un fenómeno descrito | **[PUBLICADO]** `CaO₂ = 1,34 · Hb · SaO₂ + 0,003 · PaO₂`: la saturación no describe el contenido. **[MEDIDO]** la brecha de `spo2` entre los dos motores es **exactamente 0,0** en las diez trayectorias |
| **piso del residual** | 10⁻⁶ mL-eq: el libro se lleva en mililitros, así que un millonésimo es ruido por construcción — **cinco órdenes por encima** del residual medido y seis por debajo del mililitro | 10⁻⁹: la saturación se muestra en enteros; el piso se pone nueve órdenes por debajo para que ni una milésima de deriva pase inadvertida |
| **revisión docente de una trayectoria** | **ninguna** | **ninguna** |

**Las dos están preparadas y ninguna está concedida.** No es pudor: es medición. `problems()` sobre cada una, con el
residual real, devuelve **exactamente un** motivo —`no_faculty_review_of_a_trajectory_carrying_this_difference`— y es
la única condición que una medición no puede fabricar. El registro concedido sigue **vacío**, y con él los **tres**
niveles de la sucesión devuelven lo mismo en las **quince** variables del censo.

### 5.3 Un hallazgo sobre `spo2` que cambia lo que conceder significaría

**La divergencia de `spo2` en esta familia es exactamente cero.** Los dos motores la mantienen en el valor de llegada
(97 % y 96 %) en las diez trayectorias y los 2 345 minutos. Y aun así la garantía histórica la clasifica como
`UNEXPECTED_STRUCTURAL_DIVERGENCE` y **bloquea**. La razón está en la fuente y no es un defecto de intención: el
clasificador lee el nombre de la variable, el *golden* de la familia y las ganancias del perfil, y **nunca lee el
tamaño de la diferencia**.

De modo que conceder la entrada de `spo2` **no desbloquearía ninguna divergencia que exista hoy**: protegería una
inmovilidad que es correcta, y dejaría de aplicarse en cuanto alguno de los dos motores la moviera.

### 5.4 Las dos mordidas nuevas, que son los dos límites del encargo

- **Una divergencia crítica de seguridad nunca es deliberada.** Aunque todas las demás condiciones se cumplieran, si
  la garantía histórica dice `SAFETY_CRITICAL_DIVERGENCE`, esta capa **no concede**.
- **El residual que el mecanismo declarado no explica deja la clase sin conceder.** Una entrada no dice «esta
  variable puede diferir»: dice «difiere **por este mecanismo**». La capa **mide** el residual y, si supera el piso
  declarado, cae al clasificador anterior. Y el mecanismo no puede ser la aritmética: una entrada cuyo mecanismo
  declarado sea «su causa matemática está explicada» se rechaza por nombre.

**Los controles, cada uno con su pareja** —porque una guarda que nunca concede no demuestra nada y una que siempre
concede, tampoco—:

| control | resultado |
|---|---|
| **concede** cuando todo está (entrada con revisión ficticia, residual 0) | `DELIBERATE_PHYSIOLOGICAL_DIFFERENCE`, aplicada |
| **no concede** con 1 mL de residual que el relleno no explica — *la forma exacta de una regresión estructural del libro* | no aplicada, motivo `a_residual_the_declared_mechanism_does_not_explain_remains`, y **vuelve** `PARTIALLY_EXPLAINED_DIVERGENCE`, la clase bloqueante del histórico |
| **no concede nunca** `pulse_present`, con todo lo demás cumplido | no aplicada, motivo `a_safety_critical_divergence_is_never_a_deliberate_difference`, y queda `SAFETY_CRITICAL_DIVERGENCE` |
| `spo2` **mientras no se mueve** | `DELIBERATE_PHYSIOLOGICAL_DIFFERENCE`, aplicada |
| `spo2` **en cuanto se mueve** (núcleo 91 frente a llegada 96) | no aplicada, motivo `the_measured_direction_contradicts_the_declared_one`, y vuelve `UNEXPECTED_STRUCTURAL_DIVERGENCE` |

Las entradas de estos controles se construyen **dentro del control** con `dataclasses.replace` y una revisión
**ficticia**; el registro concedido del módulo sigue vacío. Y las **cinco** mordidas nuevas se prueban **una a una**,
cada una con una entrada que tiene exactamente ese defecto y ningún otro.

---

## 6 · Lo implementado, lo efectivamente probado y lo pendiente

| | |
|---|---|
| **Implementado** | `intravascular/kinetics.py`, `intravascular/scenarios.py` e `intravascular/deliberate.py`, los tres sin importar nada del repositorio: las cinco cantidades separadas estructuralmente, siete candidatos con banda y procedencia por clase, la recurrencia del núcleo reproducida, la no identificabilidad, la relación como banda, la separación de la pérdida, la independencia frente a la instantánea, los cuatro ejes, el clasificador de desenlace, la lectura de escala, las dos entradas preparadas y las dos mordidas de protección |
| **Efectivamente probado** | 52 aserciones en 47 s: la reproducción exacta (brecha 0,0 mL en los cuatro brazos); los tres triples con el mismo asíntota y 338,6 mL de diferencia temprana; los dos núcleos de retención y sus dos asíntotas; las 16 filas de consecuencia clínica; los cinco motivos de la doble contabilidad mordiendo solos y su control positivo; la rejilla de 144 × 2 con el producto cartesiano completo; que el clasificador no recibe el escenario (sobre su firma); las seis clases alcanzables sobre series sintéticas; que la estabilización no emergió; los 68 grupos con el mismo libro y hasta 85,1 mmHg de diferencia; la escala con sus umbrales publicados; los residuales reales (2,2 × 10⁻¹¹ y 0,0); los tres niveles de la sucesión idénticos con el registro vacío; los cinco controles de protección con su pareja; y que `runtime_shadow.py` y `divergence.py` están byte a byte como estaban |
| **Pendiente** | `C-D15` (cuál de los dos núcleos de retención es el de la familia), `C-D16` (los dos hechos que una decisión de retención sí puede dar), `C-D17` (si la fracción residual tras la hemostasia debe permitir una estabilización verdadera) y `C-D18` (conceder o no las dos entradas preparadas). Y, antes que todas, la revisión docente: **cero trayectorias** |
| **No hecho a propósito** | ninguna magnitud elegida, ninguna concesión, ninguna autoridad, ninguna pantalla, ningún registro sellado nuevo, ninguna edición de `runtime_shadow` ni del primer sucesor, ningún digesto histórico reescrito, ninguna reapertura de la calibración de presión de GI |

## 7 · Limitaciones

1. **Nada está certificado ni validado.** El linaje activo (`PHASE2_AMENDMENT_7`) está en `CANDIDATE`, y ninguna de
   las magnitudes que esta etapa compara está aprobada clínicamente.
2. **Ninguna revisión humana.** Cero trayectorias revisadas con la cinética o con la rejilla como lectura.
3. **Las anclas publicadas no se verificaron contra su fuente en este entorno**, porque no hay red: se declaran con
   su clase y su hedging, y una persona docente debe contrastarlas. La regla 3:1 se declara expresamente como un
   **ancla de enseñanza discutida**, no como un dato farmacocinético.
4. **El porcentaje de volemia no es calculable**: los casos no declaran peso, así que toda la comparación de escala
   va en mililitros.
5. **El eje del tiempo de control es logístico y no fisiológico.** Qué consigue el procedimiento —la fracción
   residual de 0,1— lo declara el propio caso y esta etapa no lo toca; el **resangrado programado** vive en
   `test_gi_source_control_closure.py`, detrás de su propia compuerta, y **no se usa aquí**.
6. **La comparación en mmHg entre los dos núcleos de retención no se hizo** y no se puede hacer sin reabrir la
   calibración de presión de GI, cerrada para desarrollo.
7. **El residual de 2,2 × 10⁻¹¹ mL-eq** es ruido de coma flotante del integrador, no una tolerancia clínica, y el
   piso declarado de 10⁻⁶ está puesto para que no pueda absorber un mililitro.
8. **Nada llega a una pantalla** ni cambia lo que el residente ve: ningún módulo de la aplicación importa esta capa,
   comprobado por AST sobre todo el árbol, y el censo de módulos raíz sigue en **370**.
