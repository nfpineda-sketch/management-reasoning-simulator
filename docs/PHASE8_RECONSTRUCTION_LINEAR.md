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
