# TD-615 resuelto en su raíz: la cascada 2ⁿ era una lectura repetida, y el parámetro para evitarla ya existía

*2026-12-29. Rama `phase-8-reconstruction-linear`, **fuera** del candidato que se está certificando.*

## 1. La causa, verificada en el código y no sólo en el reloj

Cada una de las **22** capas de reconstrucción expone su función de texto con esta forma exacta:

```python
def p2o1_text(relative: str) -> str:
    if relative in REVERSAL:
        if not proved(relative):                          # ← lee _live(relative) por dentro
            raise AssertionError(...)
        return _reverse(relative, _live(relative))[0]     # ← vuelve a leerlo
    return _live(relative)
```

Y `chain(patch)` ata el `_live` de cada capa a la función de texto de la **siguiente**. Dos lecturas por eslabón ×
*n* eslabones encadenados = **2ⁿ lecturas reales de disco**, sin memoria en ningún nivel.

Medido por la línea que lo diagnosticó: leer **una sola vez** `clinical_core/derived.py` por la vista encadenada
cuesta **51,69 s y 65 536 = 2¹⁶ lecturas**; un solo `freeze_sources()` cuesta **4 295 528 lecturas ≈ 3 388 s**, con
`clinical_core/decision_pack.py` releído **4,19 millones** de veces. El factor es exactamente 2 en los eslabones
cuyo `REVERSAL` contiene el fichero y exactamente 1 en los que no.

## 2. Lo que convierte esto en una reparación y no en un parche

**El parámetro para evitarlo ya existía y nadie lo usaba.** De las 24 capas, **23** declaran:

```python
def proved(relative: str, text: str | None = None) -> bool:
```

y **ninguna** le pasaba el texto. El diseño preveía la lectura única; el uso la perdió. Así que la reparación es
leer `_live` **una vez** y pasárselo a los dos consumidores:

```python
        text = _live(relative)          # una sola lectura: leerlo dos veces hacia 2**n
        if not proved(relative, text):
            raise AssertionError(...)
        return _reverse(relative, text)[0]
```

**2ⁿ → n.** Aplicado a las 22 capas que tenían el patrón; no queda ninguna doble lectura en el árbol.

**Por qué es preferible a una memoria por eslabón.** Una caché exige una clave que invalide por candidato, fuentes,
linaje, configuración, entorno y manifiesto, y deja un riesgo residual: una prueba que planta una mutación en
memoria aguas arriba de un eslabón vería texto cacheado. Esto **no guarda nada**, así que no hay nada que pueda
quedar obsoleto y no hay clave que mantener. La propiedad protegida es idéntica: `proved()` y `_reverse()` siguen
ejecutándose **en cada llamada**, con su comparación SHA-256 contra el hash fijado.

## 3. Las cifras, antes y después, sobre condiciones equivalentes

| medición | antes | después |
|---|---|---|
| `test_clinical_core_collapse_architecture.py` + `test_clinical_core_acid_base.py` | **no terminan en 7000 s** (18 de 57) | **57 aprobadas en 12,81 s** |
| `collapse_architecture.py` solo | no termina en 5000 s (1 de 32) | incluido en los 12,81 s |
| el fragmento 3 de la certificación | agotó sus 5400 s con 0 pruebas | — |

## 4. El control negativo que el mandato exige

Alteré deliberadamente `clinical_core/derived.py` añadiéndole una línea y volví a pedir la reconstrucción:

```
cierre historico tras la alteracion: {'reversal_proven': False, 'closure_digest_recomputes': False}
DETECTADA: True
```

**Una alteración del núcleo sigue siendo detectable.** El árbol quedó restaurado byte a byte después.

## 5. El costo, que no escondo

La reparación **toca 22 fuentes de `clinical_core/`**, y el digesto del núcleo cubre todas sus fuentes:

```
digesto vivo     : 02d06fb3476039f2fd6afb70396b5fbc90baecf01546ea3a801b6f6286f8c490
digesto declarado: 091a6445728dffd1e24a814acaf56d12a71dddb85e344195284a032d2600c8d7
COINCIDEN        : False
```

Dos pruebas de `test_phase2_amendment_7_lineage.py` caen por eso —**y está bien que caigan**: son las que afirman
que el digesto vivo reproduce el declarado y que las anteriores se reconstruyen. La prueba hace su trabajo.

**Esto NO está integrado, y es deliberado.** Hay una certificación corriendo sobre el candidato inmutable
`13059bf9`, y el mandato prohíbe modificarlo. La vía limpia existe y es barata: `PHASE2_AMENDMENT_7` es
**`CANDIDATE`** y su registro **no está sellado** —no declara candidato inmutable—, así que la reparación puede
entrar en su candidato recalculando su digesto, **sin tocar ningún registro sellado y sin reescribir nada
histórico**. Eso es lo que recomiendo, **después** de que la corrida actual termine.

## 6. Qué queda abierto

- **La integración**, arriba: entra en el candidato de la séptima recalculando su digesto, no antes de que la
  certificación en curso cierre.
- **Mi falso rastro, retirado.** Dije que la misma prueba cambiaba de duración según cómo se invocase. **No se
  reproduce**: siete formas de invocación (incluido `pytest.main`, `-p no:randomly`, `--assert=plain` y CPython
  3.13) se cortan igual a 240 s. No establezco su causa y deja de hacer falta: la causa real quedó establecida por
  medición directa del mecanismo.
- **Hallazgo colateral**: cualquier censo que recorra la raíz del repositorio se pone rojo mientras exista un
  worktree bajo `.claude/worktrees/`. **No afecta a CI** —comprobado: git los ignora, así que un checkout limpio no
  los tiene—, pero sí a las mediciones locales mientras corran agentes en paralelo.

## 7. Lo que esta línea NO hizo

No tocó el lector, `validation/`, los baselines, las concesiones, las instantáneas ni ningún registro sellado. No
relajó ninguna prueba: las dos que caen lo hacen **porque funcionan**. No certificó ni promovió nada, y no se
integró en la rama autorizada.

---

## 8. La reparación no acelera un fragmento: acelera toda la verificación del núcleo

Medición del 2026-12-29, posterior al resto de este documento. La línea respiratoria había medido **sin** la
reparación, sobre su propio candidato `6974dee8`, los cuatro archivos de sondas del núcleo respiratorio:
**177 aprobadas, 0 fallas, `3 711,86 s` (1 h 01 min 52 s), código de salida 0**. Esa cifra es de otra rama y
cubre archivos que este documento no había tocado.

Los mismos cuatro archivos, **con** la reparación de raíz:

| medición | sin la reparación | con la reparación | factor |
|---|---:|---:|---:|
| `test_respiratory_transmission.py` + `test_clinical_core_respiratory_{distress,drive,mechanics}.py` | **3 711,86 s** | **77 s** | **≈ 48×** |
| `test_clinical_core_respiratory_distress.py` solo | (parte de la hora) | **22,24 s** | — |

**Las 7 fallas que aparecen son el control negativo funcionando, no un defecto de la reparación.** Son todas del
mismo archivo y la diferencia que informan es exactamente ésta:

```
Differing items:
{'proof': {'common_untouched': {'clinical_core/__init__.py': True, 'clinical_core/a9.py': True, ...
{'non_regression': {'p2s2_record...
```

Es decir: las guardas dicen **«el núcleo común fue tocado»**. Y es verdad —la reparación toca 22 de sus
fuentes— y es precisamente lo que deben decir. Ninguna falla es de física: ninguna cifra de ningún paciente
aparece en las diferencias, sólo la prueba de intocabilidad y la reproducción de registros cerrados. Las otras
**40 pruebas del archivo pasan**, y los otros tres archivos pasan enteros.

**Consecuencia para la decisión pendiente.** Hasta esta medición, el argumento para integrar la reparación era
«un fragmento de la certificación cae por tiempo agotado». Ahora es otro: **el nivel 2 entero paga la cascada**.
Cuatro archivos que ninguna de las dos ramas había relacionado con `TD-615` cuestan una hora por la misma causa,
y con la reparación cuestan 77 segundos. El cuello de botella de la certificación no era un par de archivos
patológicos: era el mecanismo de reconstrucción, en todo archivo que lea el árbol por la vista encadenada.

---

## 9. La integración en el candidato: qué queda exactamente

Medido el 2026-12-29 en la rama `phase-9-reconstruction-integration`, partiendo de `01e61a07`.

**Lo que está probado:**

1. **La reparación no cambia ni una cifra de ningún paciente.** Sonda independiente sobre los dos casos de GI con
   el perfil `committed_default`, 121 derivadas × 16 campos cada uno:
   `DIGESTO_DERIVADAS 281501a7db3b8d148e0a775528d90784eb5dc64be4bac9b167bfd6a6fae09626` en el árbol **con** la
   reparación y **el mismo** en el árbol sin ella. Idéntico.
2. **El registro de la séptima es editable sin violar nada.** `docs/revision/HISTORICAL_RECORD_INDEX.json` declara
   su entrada como `"class": "LINEAGE_RECORD_OPEN_UNTIL_CERTIFIED"` y **sin `file_sha256`**, a diferencia de los
   sellados, que llevan `file_sha256` y `record_digest`.
3. **El digesto vivo recalculado** es `02d06fb3476039f2fd6afb70396b5fbc90baecf01546ea3a801b6f6286f8c490`,
   actualizado en `runtime_shadow.py` y en el registro. Con eso, `test_phase2_amendment_7_lineage.py` pasa de **2
   fallas a 1**, y corre en **0,67 s**: la cascada ya no está.

**Lo que falta, con su causa exacta:** `test_las_seis_anteriores_se_reconstruyen_desde_la_septima` falla con
`('amendment_1_verifies', 'digest_recomputes', False)`. La causa no es física: la reconstrucción histórica revierte
las **inserciones declaradas** de cada enmienda, y las 22 ediciones de esta reparación **no están declaradas como
inserciones de la séptima**, así que sobreviven al revertir y cambian el digesto del árbol reconstruido de la
Enmienda 1 —y, por el mismo motivo, el de todas las anteriores—.

**La vía correcta es declararlas**, no recalcular ningún digesto histórico: la séptima ya tiene el mecanismo de
inserciones declaradas con reversión probada byte a byte, y esta reparación debe entrar por ahí, declarada por lo
que es —un cambio del **mecanismo de reconstrucción**, no de la física— y revertida al reconstruir cualquier
miembro anterior. Recalcular los digestos históricos está **prohibido** y no se intentó.

---

## 10. La integración, hecha: la reparación entra **declarada** y las seis anteriores vuelven a reconstruirse

*2026-12-29, rama `phase-9-reconstruction-integration`, desde `e12c0bfd`.*

### 10.1 Lo que faltaba, y por dónde entró

La §9 dejó una sola prueba en rojo —`test_las_seis_anteriores_se_reconstruyen_desde_la_septima`, con
`('amendment_1_verifies', 'digest_recomputes', False)`— y su causa establecida: las 22 ediciones de la reparación
**no estaban declaradas** como inserciones de la séptima enmienda, así que sobrevivían al revertir y cambiaban el
digesto del árbol reconstruido de la Enmienda 1 y, por lo mismo, de todas las anteriores.

Entraron por el mecanismo que la etapa ya tenía, **declaradas por lo que son**. `clinical_core/amendment_7.py`
declara ahora dos tablas separadas y nunca mezcladas:

| tabla | archivos | qué es |
|---|---:|---|
| `PHYSICS_REVERSAL` | 2 | lo que la etapa cambió **por la fisiología**: `derived.py`, `decision_pack.py` |
| `MECHANISM_REVERSAL` | 21 | lo que cambió la reparación de `TD-615`: un cambio del **mecanismo de reconstrucción**, de nada más |

`REVERSAL` es la unión, y la vía de reversión las trata igual, porque **una inserción declarada se revierte por lo
que dice, no por por qué se hizo**. Se mantienen separables para que siempre se pueda preguntar cuál es cuál.

**Ningún digesto histórico sellado se recalculó, reescribió ni relajó.** El del cierre
(`22b90a6f7f38929cc5c18aa2000579155b4d9109198e35e29ad3991e81d6ce6a`) y los de las seis enmiendas se **verifican**
desde el árbol vivo y se recomputan. Tampoco se relajó ninguna prueba ni se añadió archivo alguno a una lista de
excepciones.

**La edición se declara una vez y los 21 archivos la referencian** (`MECHANISM_EDIT`), porque es un hecho medido que
la reparación es la misma edición en todos: su diff entero se reduce a **cinco líneas distintas** (3 añadidas y 2
quitadas, 22 veces cada una, sin una sola variación). Escribir el par 21 veces dejaría que una copia derivara sin que
ninguna guarda lo notase.

**Los 21 SHA anteriores se obtuvieron REVIRTIENDO el texto vivo** y se cotejaron byte a byte contra el archivo tal
como estaba en `01e61a07`, el commit previo a la reparación: **22 de 22 coincidieron**. El módulo de la propia etapa
recibió la misma reparación y **no** se declara: está en `OWN`, así que ningún árbol anterior lo contiene y no hay un
«antes» suyo que reconstruir. Quedan 21.

### 10.2 El defecto que declarar los 21 archivos destapó

No se veía mientras toda declaración vivía en archivos que la predecesora **ya tenía**: **la puerta de BYTES y la de
TEXTO daban respuestas distintas para el mismo archivo.**

Cada `aN_bytes` tiene la misma forma —`aN_text(relative).encode() if relative in REVERSAL else (ROOT / relative).read_bytes()`—,
así que un archivo que esa etapa no declara se lee **de disco**, por su `ROOT`. Cada etapa envuelve el `ROOT` de la
que tiene justo debajo (`_A6Dir` aquí, `_A5Dir` allá), el envoltorio responde **sólo** por los archivos de su propia
tabla, y una etapa más profunda reconstruye ese atributo desde la cadena de la ruta, de modo que **un envoltorio dos
peldaños arriba no se arrastra hacia abajo**. Medido: `a4_bytes` devolvía los bytes **vivos** de `tone_domain.py`
mientras `a4_text` devolvía los de la sexta enmienda.

Y el mismo defecto, en el sitio que más importa: la guarda en pie del cierre es
`amendment_1.common_untouched()`, que lee cada fuente por `amendment_1.ROOT` —y **ninguna etapa envuelve ese
atributo**: la vista del cierre de la segunda enmienda repone el lector propio de la primera y desenvuelve sólo las
rutas de los paquetes **cerrados**, y ninguna etapa posterior nombra a la primera entre los módulos cuyas rutas
redirige—. Con 15 de los 21 archivos siendo fuentes del propio cierre, la guarda leía los bytes **reparados** y los
informaba como tocados.

**Se cerró sin tocar ninguna etapa anterior**, que es la condición que `TD-577` fijó («la cadena se compone, no se
saltea»): una etapa sólo puede deshacer **sus propias** inserciones.

- `_bytes_of` manda la puerta de bytes por la puerta de **texto ya compuesta** para los archivos que **esta** etapa
  declara —que es lo que cada `aN_bytes` ya hace con su propia tabla—; para un archivo que no declara, la llamada va
  a la etapa de abajo exactamente como antes.
- `amendment_1` entra en la lista de módulos cuyas rutas esta etapa redirige, con el `_A6Dir` que ya existía, que
  responde **sólo** por los archivos de esta tabla y con la reversión probada por SHA **en cada llamada**.

Medido antes y después: `touched` pasó de **15 archivos a ninguno**, y las dos puertas coinciden en los cuatro
peldaños (`a6`, `a5`, `a4`, `a2`) para los 23 archivos declarados.

### 10.3 Las cifras

| medición | resultado |
|---|---|
| `test_phase2_amendment_7_lineage.py` | **14 aprobadas, 0 fallas, 1,86 s** (eran 7 pruebas con 1 falla; se añadieron 7 guardas) |
| reversiones probadas byte a byte | **23 / 23** |
| `amendment_1…6_verifies` + `historical_closure_verifies` | todas `True`, `touched: []` |
| `test_clinical_core_collapse_architecture.py` + `test_clinical_core_acid_base.py` | **57 aprobadas, 13,13 s** |
| `python3.11 run_regressions.py` | **56/56 activas**, código 0, 63 s |
| censo de módulos raíz | **370**, sin mover |
| lecturas reales de disco en `historical_closure_verifies()` | base **331** → candidato **350** (lineal, no 2ⁿ) |
| los cuatro archivos de sondas respiratorias | **17 fallas / 160 aprobadas**, el **mismo conjunto exacto** que en la base |

Sobre el tiempo de esas sondas: 98,8 s en el candidato contra 80,0 s en la base **es carga de la máquina, no la
declaración**. Medido espalda con espalda sobre `test_clinical_core_respiratory_distress.py`, dos pasadas alternadas:
base 29,8 s / candidato 29,0 s, y base 28,7 s / candidato 23,6 s. Lo que separa `n` de `2ⁿ` es el **conteo de
lecturas**, que es independiente de la carga: 331 → 350, es decir **+19**, los 21 archivos declarados que ahora se
leen una vez como texto en lugar de como bytes.

### 10.4 El control negativo

**En memoria**, por el punto de indirección que el módulo declara para esto (`_live`), y **en disco de verdad**,
escribiendo una línea en la fuente y restaurándola:

```
--- alterando EN DISCO clinical_core/tone_domain.py ---   (uno de los 21 del mecanismo)
  cierre: {'reversal_proven': False, 'common_untouched': False, 'closure_digest_recomputes': False, ...}
  DETECTADA: True          amendment_1_verifies: {'digest_recomputes': False, 'reversal_proven': False}
  arbol restaurado byte a byte: True    digestos recomputan de nuevo: True True
--- alterando EN DISCO clinical_core/derived.py ---       (uno de los 2 de la fisica)
  ... idéntico ...
```

**Declarar 21 archivos no volvió invisible una alteración de ellos**, que es lo único que haría valer cero a la
declaración. Queda como guarda permanente en
`test_control_negativo_alterar_una_fuente_del_nucleo_sigue_siendo_detectable`, con el árbol comprobado byte a byte
sobre sus 154 fuentes antes y después.

### 10.5 Lo que esta línea NO hizo, y lo que queda abierto

No tocó el lector, `validation/`, los baselines, las concesiones, las instantáneas ni ningún registro sellado. No
certificó ni promovió nada: la séptima sigue **`CANDIDATE`** y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. El
registro de la séptima se editó porque el índice lo declara `LINEAGE_RECORD_OPEN_UNTIL_CERTIFIED` y **sin**
`file_sha256`, a diferencia de los sellados.

Queda abierto, con su deuda y su medición: `TD-690` (los rojos que preguntan por un solo eslabón, que declarar en la
séptima no cierra **por diseño**), `TD-691` (un `SyntaxError` llegó a la cabeza publicada y abortaba la colección
entera) y `TD-692` (las concesiones siguen ligadas a un digesto que dejó de ser el vivo en `e12c0bfd`).

### 10.6 Segundo sitio donde la declaración no se honraba: el mapa de fuentes que llega de fuera

Hallado midiendo, igual que el anterior. `closure_sources_of` **recibe** el mapa de fuentes del llamador, y la vista
que la etapa instala sólo redirige a los lectores que **buscan** ellos mismos los hashes vivos: un mapa entregado se
leyó antes de todo eso. a3, a2 y a1 sustituyen sólo los archivos de **sus** tablas, los 21 del mecanismo no están en
ninguna, y sus hashes reparados pasaban de largo. Medido: entregado el mapa vivo, `a7.closure_sources_of` devolvía
`c890c0fbb943…` donde el cierre es `22b90a6f7f38…`.

La etapa sustituye ahora sus propios archivos declarados en el mapa **antes** de preguntar hacia abajo —que es lo
que cada `aN_sources` ya hace con el mapa que construye— y es **idempotente**: componerlo dos veces no deja caer
nada dos veces ni sustituye otra cosa.

Con eso vuelven al verde las cuatro guardas de «el digesto del cierre de la Fase 2 no se movió». Tres de ellas
(`test_h1`, `test_r17`, `test_e6`) ya preguntaban por el accesor uniforme de la etapa activa y pasaron solas;
`test_u28` preguntaba por `amendment_3.closure_sources_of` —una generación nombrada— y pasa a preguntar por
`newest.closure_sources_of`, **sin que cambie ninguna de sus aserciones**: 141 fuentes, `rs.PHASE2_DIGEST`, y el
árbol vivo sigue teniendo que diferir de él. Es la tercera «adaptación declarada» del mismo arnés, después de
FD-A4-05 y de la de la quinta enmienda, y las dos anteriores ya pedían por escrito exactamente esto.

### 10.7 El balance, sobre 106 archivos de prueba y los cuatro árboles

Los 106 archivos que nombran el linaje, el núcleo común o la evidencia del sucesor, con la misma invocación y
`--continue-on-collection-errors` en los cuatro:

| árbol | fallas | errores | **rojos únicos** | aprobadas |
|---|---:|---:|---:|---:|
| `01e61a07`, antes de la reparación | 523 | 266 | **789** | 1658 |
| `e12c0bfd`, reparación **sin declarar** (cabeza publicada) | 607 | 269 | **876** | 1545 |
| `28dcf694`, reparación **declarada** | 581 | 262 | **843** | 1585 |
| `e365ad9b`, + el mapa de fuentes | 577 | 262 | **839** | 1590 |

- **Frente a la cabeza publicada: 38 rojos cerrados y 1 «nuevo»**, que no es nuevo —
  `test_i6…[acs]` era **ERROR** allí, porque su fixture no lograba reconstruir el árbol de la Enmienda 4, y aquí es
  **FALLA**: es `TD-611`, el rojo conocido y **no relajado**, que vuelve a verse porque la fixture tras la que estaba
  escondido quedó reparada. Las otras cinco familias de ese mismo parametrizado **pasan**.
- **La reparación abrió 94 rojos. Declararla cerró 38. Quedan 56**, en dos grupos limpios: **36** son guardas que
  preguntan por **un solo eslabón** del linaje (`TD-690`) y **20** son la concesión ligada a un digesto que dejó de
  ser el vivo (`TD-692`).
- Los **789** rojos de `01e61a07` **no son de esta línea** y no los clasifiqué: son el estado previo de la rama en
  esta selección de archivos, y buena parte depende de la configuración del entorno (PostgreSQL, vista previa de
  certificación) más que del código.
