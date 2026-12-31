# La frontera común de los adaptadores: cinco categorías, un solo validador

**2026-12-31 · rama `phase-14-adapter-contract` · base `phase-13-integration` (`3a214f7e`)**

Mandato: «Autorizo centralizar la validación de los puntos de desarrollo en la frontera común de los adaptadores.
Distingue explícitamente: **Adaptador registrado · Adaptador experimental · Punto de región · Testigo experimental ·
Configuración comprometida.** Un adaptador no debe poder recibir otro adaptador donde corresponde un punto. Un punto
desconocido nunca debe caer silenciosamente en el extremo superior ni ser ignorado sin una razón declarada. Puedes
refactorizar las firmas cuando sea necesario, conservando compatibilidad y controles negativos.»

**Lo que este trabajo NO es.** No elige ningún testigo ni ninguna magnitud. No amplía ninguna autoridad
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`). No certifica ni promueve la Enmienda 8, que sigue `CANDIDATE`. No
cambia lo que ve el residente. No toca `clinical_core/`, el lector, `family_parser.py`, `active_order_context.py`,
`family_engine.py`, `clinical_cases.py`, `cognitive_generator.py`, `validation/`, los baselines, las concesiones, las
instantáneas ni ningún registro sellado: `docs/revision/` no perdió ni una entrada. El piloto sigue pospuesto.

## 1 · Dónde quedó la frontera, y por qué ahí

En **`runtime_shadow_families.py`**, el módulo que define `RuntimeFamilyAdapter`, inmediatamente después del
resolvedor de índices. No en un módulo nuevo, por una razón medida: `reader_census()['application_root_modules']`
cuenta los `.py` de la raíz que no empiezan por `test_`, y la verificación obligatoria lo fija en **370**. Un módulo
raíz nuevo lo habría puesto en 371. La frontera tampoco podía vivir en `phase5_families/`, que es un paquete de sólo
desarrollo del que ningún módulo raíz lee.

```
REGISTERED_ADAPTER · EXPERIMENTAL_ADAPTER · REGION_POINT · EXPERIMENTAL_WITNESS · COMMITTED_CONFIGURATION
         categorise(valor) -> exactamente una de las cinco, o UNCLASSIFIED
         require_point(valor, family=, call=) -> un nombre declarado, o AdapterContractError
         arrival_point(valor, ...)            -> require_point, y COMMITTED se traduce a 'midpoint'
         point_reading(adaptador)             -> familia, categoría, si está registrado, qué lee del punto
```

`_point_index` y `_bundle_profile` **dejaron de reimplementar** la comprobación y delegan en `require_point`: hay
**una** validación en el repositorio, no tres con tres mensajes distintos.

## 2 · Las cinco categorías, en el código

| categoría | prueba de pertenencia, en el código | ejemplo real del árbol |
|---|---|---|
| `REGISTERED_ADAPTER` | `isinstance(..., RuntimeFamilyAdapter)` y está en `REGISTERED_ADAPTERS` **por identidad** | `ADAPTERS["gi_bleed"]` |
| `EXPERIMENTAL_ADAPTER` | un adaptador, su clase, o un `classmethod` ligado a una de ellas, que el registro no tiene | `GiHaemorrhageAdapter.witness("LOW")`, `adaptador.witness` **sin llamar** |
| `REGION_POINT` | la cadena está en `POINTS` | `'lower'`, `'midpoint'`, `'upper'` |
| `EXPERIMENTAL_WITNESS` | la cadena está en `WITNESS_NAMES` | `'LOW'`, `'CENTER_REFERENCE'`, `'HIGH'` |
| `COMMITTED_CONFIGURATION` | la cadena es `COMMITTED`, o el objeto tiene `snapshot_id` y `configuration_digest` | `'committed_default'`, `PressureConfiguration` |

Dos decisiones de la tabla, dichas en voz alta:

- **la identidad, no la igualdad.** `REGISTERED_ADAPTERS` tiene los **mismos objetos** que `ADAPTERS`, y la plomería
  del tono y la sombra viva del opioide ya comparan adaptadores por identidad. Una copia igual de un adaptador
  registrado es, correctamente, `EXPERIMENTAL_ADAPTER`;
- **la fábrica cuenta como adaptador.** `witness` y `configured` son `classmethod`s; pasar `adaptador.witness` sin
  llamarla entrega un objeto de método cuyo `__self__` es la clase. No es ni un punto ni un adaptador, y **cinco
  sitios del árbol lo pasaban de verdad**, en verde. La frontera los trata por lo que son.
- **`WITNESS_NAMES` no es una cuarta lista tecleada.** `test_a4` comprueba que es exactamente la unión de lo que
  declaran los **once** adaptadores registrados y las cuatro tablas de `phase5_families`.
  *[2026-12-31, al integrar la duodécima familia: eran diez cuando se escribió esto; el trauma registró el
  undécimo. La cifra se pone al día porque describe lo que `test_a4` comprueba contra el registro, y la prueba
  lo deriva del registro en vez de tenerlo tecleado: **registrar no es certificar**, y los certificados siguen
  siendo seis.]*

`'midpoint'` se declara `REGION_POINT` aunque `_bundle_profile` devuelva para él el perfil comprometido: son dos
declaraciones distintas que hoy coinciden, y `region_notes()` dice exactamente dónde se separan.

## 3 · La decisión que el mandato pedía tomar con criterio

`TD-922` dejaba dos salidas: **o** las tres llamadas validan el nombre en las diez, **o** cada adaptador declara «este
adaptador no lee el punto» como la razón declarada. Se eligió **validar en las diez**, y la razón es una medición:

> Llamando a las tres con los cuatro nombres declarados y comparando los resultados, **`anchors()` elige un valor del
> punto en 9 de los 10 adaptadores** — las **cinco** que `TD-922` contaba como «ninguna llamada lee el punto»
> incluidas. `writers()` lo hace en 4 de 10 y `profile()` en 1 de 10. **Ningún adaptador ignora el punto en las tres.**

La segunda salida habría sido **falsa** para nueve de los diez. Lo que esas cinco ignoraban no era el punto: era el
nombre **no declarado**, que la coerción `point if point in arrival.POINTS else "midpoint"` convertía en el punto medio
antes de que la regla lo viera. Esa coerción era la misma puerta de `TD-862` con el pestillo a medio echar, y además
era la que **desarmaba** a `ShadowParameterSnapshot.__post_init__`, que ya validaba el punto y nunca llegaba a verlo
porque la coerción lo limpiaba antes.

Se conserva de todos modos `reads_point` por adaptador —la «razón declarada» que el mandato nombra—, pero **medida y
no creída**: `test_d1` la vuelve a derivar llamando, y una declaración que no coincida con lo medido es una falla. Una
frase que nadie mantiene es exactamente lo que acaba publicando una cifra falsa.

## 4 · Los controles negativos

| control | qué se pasa | dónde | resultado |
|---|---|---|---|
| el que el mandato nombra | un adaptador registrado | 10 familias × `anchors`/`writers`/`profile` | **falla** en las 30 |
| | una copia de desarrollo | 10 × 3 | **falla** en las 30 |
| | la clase del adaptador | 10 × 3 | **falla** en las 30 |
| | la fábrica sin llamar | 10 × 3 | **falla** en las 30 |
| el punto desconocido | 8 sondas (`CENTER_REFERENCE`, `LOW`, `HIGH`, `''`, `Upper`, `esto_no_existe`, `MIDDLE`, `committed`) | 10 × 4 llamadas | **falla** en las 40 |
| | `None` | 10 × 4 | **falla** en las 40 |
| nunca al extremo superior | las 8 sondas a los dos resolvedores | `_point_index`, `_bundle_profile` | **falla**, y el perfil `upper` sigue siendo distinto del comprometido |
| la dirección contraria | los 4 nombres de punto a `witness()` | GI y opioide | **falla** |

El mensaje **nombra la categoría recibida**, de modo que el error dice qué se confundió con qué.

**Las dos direcciones, en una sola cuenta.** Barriendo las diez familias por las **cuatro** llamadas:

| dirección | qué se pasa | cruces | resultado |
|---|---|---|---|
| **muerde donde debe** | el adaptador, su clase y su fábrica de testigo | 100 | **100 fallan cerrado** |
| | nueve nombres no declarados (`'CENTER_REFERENCE'`, `'LOW'`, `'HIGH'`, `'UPPER'`, `'upper_end'`, `'committed'`, `'gi_pressure_committed'`, `''`, `None`) | 360 | **360 fallan cerrado** |
| **no muerde donde no debe** | los cuatro nombres declarados (`committed_default`, `lower`, `midpoint`, `upper`) | 160 | **0 fallan** por la frontera |

Ningún cruce cae al extremo superior y ninguno se ignora en silencio.

**Y la cobertura no se queda en los diez.** Recorriendo `RuntimeFamilyAdapter.__subclasses__()` en profundidad y por
el AST —un comentario que nombre `require_point` no es una guarda—, **0** llamadas quedan sin guarda. La única que no
llama a `super()` ni al validador es `BoundSnapshotAdapter.profile`, que es **más estricta**: acepta sólo el punto
comprometido. Su `snapshot()`, que no leía el punto, era el último agujero y está cerrado; es el camino de la
autoridad viva de desarrollo de presión, y la concesión no se tocó.

## 5 · Compatibilidad, medida y no declarada

- **Identidad de valor.** `require_point(p) is p` para los cuatro nombres declarados; `arrival_point(p)` da
  **exactamente** `p if p in POINTS else "midpoint"` para los cuatro. La frontera es un paso sin cambio de valor.
- **Identidad de resultado.** El barrido de 10 familias × 4 puntos × todos los casos certificados × 4 llamadas, más los
  tres testigos de GI y los tres del opioide, da el **mismo digesto** en el árbol base `3a214f7e` y en el candidato:
  `be67e794a49718540739db4d9bfc9b300687f96fe44ffd96027d20d266c2cd1e`.
- **Tipo del error, y su texto.** `AdapterContractError` hereda de `ValueError`, que es lo que los tres sitios que ya
  fallaban cerrado lanzaban y lo que `test_phase9_intravascular_balance.py` pincha. El mensaje **conserva literal** la
  frase «no es un punto de perfil declarado», porque
  `test_consciousness_recovery_measurement.py::test_a2` la pincha con `match=`; la categoría recibida se añade detrás. Conservar compatibilidad incluye el texto por el que un control negativo pregunta.
- **Los llamadores.** Corridos, no declarados: ver el informe de cierre y `TD-961`.

## 6 · Lo que apareció al centralizar

Diez pruebas de siete archivos medían con algo que no es un punto y corrían en verde. Las seis formas están en
`TD-961`, con el hallazgo que más vale: **`adapter.witness` es tres cosas distintas** según la familia —una fábrica de
adaptador en dos, el nombre de un testigo en tres, y nada en absoluto en cinco—, y las tres se pasaron donde va un
punto. La del nombre pasaba incluso la única validación que existía. La más cara de las nueve: **`adapters_that_run_a_course()`**, que publica «los diez
adaptadores registrados corren un curso por el núcleo», lo medía pasando **un adaptador** en 2 de las 10 familias y
`None` en las otras 8. La cifra era correcta por casualidad. Las nueve se repararon **en la llamada**, y las nueve
vuelven a pasar sin que se moviera un número: las dos de linaje comparan contra digestos pinchados y pasan con los
mismos.

## 7 · Lo que queda abierto

En `TD-962`: el rojo **previo** de `test_b7` del registro de figuras (medido en el árbol base, causado por la Enmienda
8 y el contrato de versionado, y cuya resolución exigiría un sucesor que el mandato prohíbe duplicar); el censo de
`TD-922`, reemplazado por uno más fuerte; el representante del paciente de `TD-878`, que esta frontera hace **visible**
sin decidirlo —`point_reading` devuelve los casos certificados y dice que `cases[0]` es una elección de quien mide, no
una decisión clínica—; y el documento del coste, que se movió y se regeneró.
