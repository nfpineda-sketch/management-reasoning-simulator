# Retiro de dependencias transitorias redundantes

**Estado: seis retiradas, medidas sobre pacientes; una medida como retirable y NO retirada; las heredadas intactas.**
No promueve ninguna enmienda, no certifica nada, no valida fisiología, no amplía ninguna autoridad y no cambia lo que
ve el residente. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

Autorización: apartado 7 del mandato («retira dependencias transitorias redundantes») y apartado 10, que pide que el
informe muestre las dependencias retiradas.

## 1. La distinción, que es la que decide el encargo

Dos cosas distintas caben en «dependencia transitoria redundante», y confundirlas hace que un retiro parezca técnico
cuando es clínico.

| | **dependencia transitoria redundante** | **dependencia fisiológica heredada** |
|---|---|---|
| qué es | andamiaje: código que sostenía algo mientras se construía y que hoy **vuelve a declarar** lo que el núcleo común ya posee | el motor heredado calculando algo que el núcleo todavía **no gobierna** |
| prueba de que lo es | retirarla **no mueve ninguna cifra** de ningún paciente | no la hay: retirarla **cambia** la cifra, porque nadie más la produce |
| quién decide | nadie: decisión técnica reversible, y la medición es la que la autoriza | una decisión docente, y antes la certificación del linaje y la autoridad en tiempo de ejecución |
| en este ciclo | **6 retiradas**, 1 medida retirable y no retirada | **0 retiradas**, y no son de esta línea |

Si al medir resulta que lo que parecía andamiaje sostiene una cifra, deja de ser lo primero y pasa a ser lo segundo:
eso **no se retira**, se declara. Pasó una vez en este ciclo, en el respaldo del escape (§4).

## 2. Lo primero: que la medición de §6 siga siendo cierta

`docs/PHASE2_AMENDMENT_6_CONDUCTION.md` §6 contiene un plan de retiro medido el **2026-12-28**. Desde entonces entraron
la séptima enmienda, la octava, una duodécima familia y cinco re-ligaciones de concesión. Que siga valiendo se
**vuelve a medir** (`test_transitional_retirement::test_c3`), no se asume:

| lo que el plan midió el 2026-12-28 | medido hoy |
|---|---|
| 4 casos en el banco | **4** |
| 4 declaran su propio escape (38, 32, 40, 38 /min) | **4**, los mismos cuatro números |
| 1 en bloqueo completo (`bradycardia_avb3_78f`) | **1** |
| la capa y el núcleo dan lo mismo en ese caso: 32,0 /min | **32,0 /min en los dos** |
| ninguno de los dos usa el 38 del testigo | **ninguno** |

**La medición sigue siendo cierta.** Y aun así el retiro de la pieza estructural **no se hace**: ver §5.

## 3. Lo que se retiró, y qué era exactamente

El criterio es el quinto modo de volverse un segundo motor que `test_phase6_transition_analysis` ya enumeraba —«que
recalcule física que el núcleo ya calcula, en vez de leerla»— y que, medido, era el **único de los cinco sin
detector**: los otros cuatro tienen el suyo en `transition_problems()`, y por eso una segunda copia de un número del
núcleo podía entrar sin que nada se pusiera rojo. Entró dos veces.

| retirado | dueño | qué era | cifras movidas |
|---|---|---|---|
| `phase6_mechanisms.bradycardia.STRUCTURAL_BLOCK_NONE` | `clinical_core.conduction.STRUCTURAL_BLOCK_NOT_DECLARED` | la declaración del 0,0, no la vía | **0** |
| `phase6_mechanisms.bradycardia.STRUCTURAL_BLOCK_DECLARED` | `clinical_core.conduction.STRUCTURAL_BLOCK_DECLARED` | la declaración del 1,0, no la vía | **0** |
| la precedencia del escape declarado, en `sustained_rate_bpm` | `clinical_core.conduction.escape_rate_bpm` | la regla «el escape del paciente manda», reescrita | **0** |
| `phase6_mechanisms.arrival_deficit.ML_EQ_PER_ML_LOST` | `phase6_mechanisms.haemorrhage.ML_EQ_PER_ML_LOST` | la **segunda** declaración de la magnitud provisional de `TD-585` | **0** |
| `phase6_mechanisms.arrival_deficit.SENSITIVITY_WITNESSES` | `phase6_mechanisms.haemorrhage.SENSITIVITY_WITNESSES` | la segunda declaración de sus tres testigos | **0** |
| `phase6_mechanisms.arrival_deficit.SWITCH` | `phase6_mechanisms.haemorrhage.SWITCH` | la segunda declaración del nombre del interruptor | **0, y vacuo** |

Las cuatro primeras y la quinta son magnitudes y su cero está **medido**. La del interruptor es un **nombre**: ninguna
cifra puede depender de él, así que su cero no lo prueba la comparación —cambiarlo mueve exactamente las mismas cifras
que no cambiarlo, es decir ninguna— sino el hecho de que no entra en ningún cálculo. Se **declara vacuo** en vez de
contarse como evidencia (`test_c2b`).

**Qué se retira y qué no, en las dos filas del bloqueo.** Se retira la **declaración** del número; la **vía
estructural sigue entera** en la capa, con sus tres entradas —potasio, fármaco y bloqueo estructural—. Sacar la vía de
`phase6_mechanisms/bradycardia.py` es el paso 4 del plan de §6 y **no es lo que este ciclo hace**.

Los dos casos son distintos en un punto que importa: en los tres primeros el dueño es el **núcleo común**; en los tres
últimos el dueño es **otro módulo de la misma capa**. `phase6_mechanisms/arrival_deficit.py` es la generalización de
`phase6_mechanisms/haemorrhage.py` —mismo interruptor, misma cuenta, misma inversa de la curva del núcleo— y al nacer
volvió a declarar lo que su predecesor ya declaraba. `TD-585` habla de `ML_EQ_PER_ML_LOST` como de **una** magnitud
provisional, y de una magnitud hay un número: el día que una decisión docente lo elija, con dos declaraciones habría
que acertarle a las dos y nada delataría el olvido.

## 4. Lo que NO se delegó, porque habría movido una cifra

El respaldo del escape cuando **ningún** caso lo declara. El núcleo cae en su bloqueo de referencia ya declarado
(`collapse_architecture.AVB`, **30 /min**) y la capa cae en el testigo (**45 / 38 / 30** según `LOW`,
`CENTER_REFERENCE`, `HIGH`). Son dos respuestas distintas a la misma pregunta y sólo una es del núcleo.

Delegar también el respaldo habría movido la cifra de `LOW` y de `CENTER_REFERENCE`. **No se delegó**: lo que mueve
una cifra no es un retiro. Los cuatro casos del banco declaran su escape, así que hoy ninguna trayectoria de ningún
paciente pasa por ese respaldo; reconciliar los dos es una decisión docente y queda en `TD-1852`.

De paso, la lectura del núcleo es **más estricta** que la que había: un escape declarado no positivo falla cerrado
(`CoreInvariantError`), donde la capa lo aceptaba. Ninguna llamada del árbol pasa uno. Endurecer una guarda al
retirar es admisible; aflojarla sería la señal de que la pieza sí sostenía algo.

## 5. Lo medido como retirable y NO retirado

**La vía estructural entera de `phase6_mechanisms/bradycardia.py`.** La equivalencia con el núcleo está medida y es
exacta en el único caso donde el estado se aplica (§2). Lo que se entrega es **la medición**; el retiro no se hace, y
los tres bloqueos se comprueban en `test_d1`, no se citan:

1. `PHASE2_AMENDMENT_6` sigue **`CANDIDATE`**, y el paso 1 del propio plan dice que mientras el registro lo diga no se
   retira nada;
2. `conduction_block_rule` sigue **UNSET** en el perfil del árbol, y que un adaptador registrado la declare es una
   **decisión docente**;
3. `MECHANISM_ITINERARY` sitúa el mecanismo en `CONTROLLED_ACTIVATION` y nombra el paso que falta:
   **ninguna persona docente ha revisado todavía a los cuatro pacientes completos** de la familia.

**Las dependencias fisiológicas heredadas: 0 retiradas, y la razón está medida.**

La cifra del apartado 10 es **0 de 26** y su fuente es la fila homónima de `docs/PHASE12_GI_EFFECTIVE_MATRIX.md` §8,
derivada de `test_phase12_gi_matrix_analysis.legacy_dependencies()`. Las **26 son las filas de esa matriz** —17 campos
del laboratorio y 9 dominios fisiológicos de GI—, no 26 mecanismos sueltos. No se mueve por **tres hechos**, cada uno
comprobable por separado (`test_d4`), y ninguno se arregla midiendo mejor:

1. **la autoridad escribe encima, no sustituye.** `runtime_authority.AuthoritySite._reassertion` vuelve a poner la
   presión comprometida sobre el refresco del motor, de modo que un encuentro **sin** autoridad vuelve a ver el
   mecanismo heredado entero. Retirar el mecanismo no es dejar de escribir sobre él;
2. **los lectores heredados que un encuentro real ejecuta viven en módulos sellados**: `family_engine.py` y
   `clinical_cases.py`, exactamente los que el proyecto declara intocables. Retirar uno exigiría editarlos, y este
   encargo los prohíbe expresamente;
3. **el núcleo no tiene autoridad sobre ninguna de las 26 filas.** `COMMON_CORE_RUNTIME_AUTHORITY` es `False`, el
   linaje activo está en `CANDIDATE` y la compuerta rechaza el núcleo activo. El dominio de la única autoridad viva
   que existe es `('dbp', 'map', 'sbp')`, y escribe sobre el motor sin sustituirlo.

**Qué la movería:** certificar el linaje, conceder autoridad sobre una fila, y entonces una **decisión docente** sobre
si la autoridad **sustituye** al mecanismo en vez de escribir encima. Las tres son decisiones, no mediciones.

Y `TD-830` ya midió que la cifra cuenta **ejecución** y no fisiología; reinterpretarla para que suba sería cambiar lo
que mide, no retirar nada. Aquí **no se mueve y no se reinterpreta**.

## 6. Cómo se midió que no se movió ninguna cifra

No sobre el código: sobre los pacientes. La capa se **repone** al estado que tenía —con sus números escritos a mano—
y las dos lecturas se comparan hoja por hoja (`figure_movement`).

| | medido |
|---|---|
| hojas comparadas | **1 417** |
| cifras movidas | **0** |
| derivadas de los dos pacientes de GI | **122** (61 + 61), idénticas |
| estados de los dos pacientes de GI | **122** (61 + 61), idénticos |
| digestos de trayectoria | **idénticos**, los dos |
| casos de la bradicardia, por los tres testigos | 4 × 3, idénticos |
| casos que declaran su déficit de llegada | 4, idénticos |

**Qué sí cambia, y por qué se exige en vez de esconderse: nada, ni siquiera el digesto.** Y eso es la diferencia con
una enmienda. Una enmienda **mueve** el digesto de la trayectoria porque el digesto cubre el **perfil** y el perfil
gana un campo; la sexta, la séptima y la octava lo exigen así. Un retiro en la capa transitoria **no toca el perfil**,
así que aquí se exige lo contrario: un digesto que se hubiera movido significaría que el retiro tocó el núcleo sin
declararlo. Los dos son `8e69a4ab…` y `e595954e…`, antes y después.

**Y la comparación no es vacua.** Las cuatro magnitudes retiradas se reponen una a una con un número **distinto** y
las cifras se mueven: 18, 78, 16 y 16 respectivamente. Construir ese control encontró un defecto de la propia
medición: reponer sólo el atributo del módulo movía **0** cifras en dos de los cuatro, porque Python ata el valor
**por omisión** de una función cuando la **define**, no cuando la llama. La reposición alcanza ahora también esos
valores ya atados; sin eso, el cero de `test_c1` habría sido cierto por la razón equivocada.

## 7. El detector que faltaba

`restatement_problems()` mide el quinto criterio en dos direcciones y distingue cuatro clases: que la capa **copie**
una magnitud del núcleo, que la **contradiga** (mismo nombre, otro valor: peor que una copia), que la propia capa la
declare **dos veces**, y que esas dos declaraciones **diverjan**. Sobre el árbol base `d20bc296` devuelve **3**
problemas; sobre este árbol, **0**.

Una magnitud es, para el detector, un número **o una tupla plana de números**, y eso importa: sin la extensión a
tuplas no veía la segunda declaración de `SENSITIVITY_WITNESSES`, que era una de las dos del déficit de llegada. Los
tres testigos de una magnitud son esa magnitud.

**Lo que no cuenta, y por qué, con el caso real de cada exclusión** (`WHAT_THE_DETECTOR_DOES_NOT_COUNT`, comprobado en
`test_b3b`):

* un **vocabulario** compartido. `WITNESS_NAMES = ('LOW', 'CENTER_REFERENCE', 'HIGH')` está declarado en **9** módulos
  del árbol, el núcleo entre ellos, con el mismo nombre y el mismo valor. No es una cantidad, y contarlo haría que la
  guarda señalara una convención del proyecto hasta que nadie la mirara;
* una **coincidencia de valor con otro significado**. `phase6_mechanisms.lactate.INCONSISTENT_TODAY` vale exactamente
  lo que `clinical_core.gi_reference.GI_CASES` —los dos casos de GI—, y no es una copia: una lista dice qué casos son
  inconsistentes **hoy** y la otra qué casos son **de esa familia**. Por eso el criterio es nombre **y** valor;
* una copia **renombrada**, que el criterio por nombre no ve nunca. Así escapó `STRUCTURAL_BLOCK_NONE`, que en la capa
  se llamaba distinto que en el núcleo (`STRUCTURAL_BLOCK_NOT_DECLARED`); ésa la encontró leer la tabla de cobertura
  del propio §6. Por eso hay un **segundo eje**: `reads_its_owner()` exige **identidad de objeto** —no igualdad— para
  cada par declarado a mano. Dos literales iguales son iguales y no son el mismo objeto: el `is` es lo que distingue
  leer de volver a copiar. Lo que ninguno de los dos ejes cubre queda en **`TD-1850`**;
* un diccionario **anidado** de testigos, que es una tabla de candidatos y cuya comparación entre capas sería ruido.

## 8. Lo que esta etapa NO afirma

Ninguna validación clínica. Ninguna validación educativa. Ninguna certificación técnica. Ninguna magnitud aprobada
—`ML_EQ_PER_ML_LOST` sigue `PROVISIONAL` y no elegida, y ahora en un solo sitio—. Ninguna regla elegida:
`conduction_block_rule` sigue `UNSET`. Ninguna autoridad nueva. Ninguna dependencia fisiológica heredada retirada.
`clinical_core/`, el lector, `clinical_cases.py`, `validation/`, los baselines, las concesiones, las instantáneas y
`demo-estable` no se tocaron. Ningún registro sellado se reescribió. El piloto con residentes sigue **pospuesto**.
