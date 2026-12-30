# La puerta del listado de la vista histórica, compuesta a lo largo de la cadena (`TD-762`)

*2026-12-30, rama `phase-11-view-chain`, desde `origin/clinical-encounter-v0.13` (`20e062e1`). Reparación de la
**causa A** del triaje de la certificación de la séptima enmienda (`docs/PHASE11_CERT_TRIAGE.md`): **109 de las 124**
rojas. Decisión: `FD-VIEW-01`. Deudas: `TD-810` a `TD-813`.*

Este documento es el registro de **una** reparación técnica. No valida fisiología, no elige ningún parámetro, no
amplía ninguna autoridad y no promueve la séptima enmienda, que sigue **`CANDIDATE`**. `COMMON_CORE_RUNTIME_AUTHORITY`
sigue en **`False`**.

---

## §1 · Qué estaba roto, y por qué no se veía

La vista histórica compuesta —`newest.closure_view()`, la que reconstruye el árbol del cierre de la Fase 2 desde la
etapa vigente— tiene **tres puertas** por las que un lector puede llegar a un archivo del núcleo:

| puerta | cómo se usa | cómo componía |
|---|---|---|
| **texto** (`aN_text`, `p2x1a_text`) | `a1.closure_sources()`, las pruebas de linaje | **bien**: `_widen_aN_view` parcha `_live`/`_live_text` de la etapa de abajo, así que el texto atraviesa toda la cadena |
| **bytes** (`aN_bytes`) | `a1.common_untouched()`, que lee `ROOT / relative` | **bien** desde `TD-615`, y el propio `_bytes_of` de la séptima documenta por qué |
| **listado** (`glob`, `rglob`, `iterdir`) | `blood_fluid_calibration.freeze_sources()`, que **recorre** el paquete | **mal**: era la que faltaba |

`freeze_sources()` hace, literalmente, `for path in sorted((ROOT / "clinical_core").rglob("*.py"))` y luego
`hashlib.sha256(path.read_bytes())`. Los envoltorios de ruta (`_TreeDir`, `_A1Dir` … `_A6Dir`) sí implementaban
`glob`/`rglob`/`iterdir`, pero **sólo para esconder** los archivos propios de la etapa: devolvían `PosixPath` llanos
para todo lo demás, así que cada entrada se leía **del disco**. La puerta de la división (`__truediv__`) sí sustituía,
y por eso `common_untouched()` quedó bien y `freeze_sources()` no.

Las **dos** puertas que sí sustituían preguntaban, además, lo mismo: `relative in REVERSAL`, es decir **sólo la tabla
de la propia etapa**. Un módulo que cambió una etapa **posterior** no está en la tabla de la anterior, así que caía al
disco aunque la etapa de abajo sí supiera reconstruirlo.

**Consecuencia medida, antes de la reparación:**

- de los 21 archivos que la séptima declara, **14** se leían con sus **bytes vivos** dentro de la vista del cierre y
  **0** como los dejó la sexta (`test_phase11_cert_triage_analysis.puerta_del_recorrido`);
- el mapa de fuentes que la vista entrega daba `21605c1b547a8c4847b07060981a3e5e4ec3fa1a732b39f7de440881c32bdde7`
  en vez del sellado `3afa71b2dfa0f47eb1a00e8987c79cd18b246788e366ac07fe58eacc21815a0e`;
- `common_untouched()` declaraba **tocados** exactamente los **15** archivos de cierre de la reparación en cascada,
  con `reversal_proven`, `closure_digest_recomputes` y `closure_record_states_it` los tres en `True`: era una
  **lectura de bytes**, no una reversión rota;
- de los **cinco** digestos de congelamiento del cierre, **2 recomputaban** y **3 no** (`closure_guard_P2X1A`,
  `lactate_slice`, `tone_domain_on_the_live_tree`, los tres sobre un mapa construido con `rglob`).

---

## §2 · El remedio prescrito era más grande que el necesario, y la medición lo dice

`TD-762` y `FD-A7-20` prescribían: «cada envoltorio tendría que **delegar** su `glob`/`rglob`/`iterdir` en el de la
etapa inmediatamente anterior en vez de en `Path`, y llevar las declaraciones de **toda** la cadena, porque el cierre
necesita las de todas y una etapa sólo conoce las suyas (`TD-577`)».

**No hace falta delegar, y no hace falta que una etapa lleve las declaraciones de otra.** La razón, medida:

1. La puerta del **texto** ya compone. `_widen_aN_view` parcha `_live` y `_live_text` de la etapa de abajo, de modo
   que `p2x1a_text(relative)` **dentro de la vista** devuelve el texto del cierre para **cualquier** fuente del
   núcleo, la declare quien la declare. Medido: bajo la vista anidada, `a1.p2x1a_text('clinical_core/state.py')`
   da `74bc9337…`, que es exactamente el SHA que el registro del cierre tiene para ese archivo.
2. Lo único que faltaba era que las puertas de **listado** y **división** dejaran de preguntar «¿la declaré **yo**?»
   y preguntaran «¿es una **fuente del árbol que esta vista reconstruye**?» — y respondieran por la puerta del texto,
   que ya está compuesta.
3. Con eso, el envoltorio que **sobreviva** en la ruta responde bien, y da igual cuál sea: no hay que delegar hacia
   adentro ni reemplazar a nadie.

El cambio es, por etapa, un método nuevo y dos condiciones reescritas:

```python
    def _of_this_tree(self, relative) -> bool:
        """Una FUENTE del árbol que esta vista reconstruye, no sólo un archivo que ESTA etapa declaró (``TD-762``)."""
        return (relative is not None and relative.startswith("clinical_core/")
                and relative.endswith(".py") and relative not in OWN)
```

Hizo falta una pieza más, y la halló la **medición en la otra dirección**: con las dos puertas respondiendo por
`_of_this_tree`, un lector que **lista** el paquete recibe un envoltorio de archivo para **cada una** de las 154
fuentes, no ya para los dos o tres que la etapa declaraba. Los envoltorios de archivo eran objetos llanos con
`__getattr__` y `__fspath__`, sin `__str__`: medido, `str(p)` devolvía `'<clinical_core.amendment_1._TreeFile object
at 0x…>'`, y con eso se rompían `sorted()`, `relative_to`, `Path(p)` y todo lo que los lectores del propio núcleo ya
hacen con una ruta —`clinical_core/collapse_audit.py:110` falla con `ValueError: '<…_A6File object…>' is not in the
subpath of '…/clinical_core'`—. **23 pruebas** en tres archivos (`test_clinical_core_collapse_audit.py`,
`test_clinical_core_consciousness_audit.py`, `test_clinical_core_encephalopathy.py`) se pusieron rojas por eso. La
reparación: los siete envoltorios de archivo **son** `Path`, como los de directorio ya lo eran desde la tercera etapa
y por la misma razón declarada, y el nombre relativo se **deriva** de la ruta en vez de almacenarse, así que una ruta
derivada (`.parent`, `/`) sigue siendo coherente. Con eso sobran `__lt__`, `__gt__`, `relative_to`, `__getattr__` y
`__fspath__`: se fueron. Las 23 quedaron verdes.

Y la puerta de los **bytes** de cada etapa dejó de tener el `if … else (ROOT / relative).read_bytes()`: ahora responde
siempre por la puerta del texto, que es lo que `_bytes_of` ya documentaba para la séptima. La precondición está
medida: en **154 de 154** fuentes del núcleo `read_text(encoding="utf-8").encode("utf-8") == read_bytes()`, 0
excepciones.

**Ningún nombre se excluyó de ninguna lista, ninguna aserción se aflojó, ninguna tolerancia se tocó y ningún digesto
sellado se recalculó.** Una etapa sigue revirtiendo **sólo** sus propias inserciones; ninguna lee la tabla de otra.

Alcance: `clinical_core/amendment_1.py` … `clinical_core/amendment_7.py`, las **siete** etapas (la prescripción decía
cinco; las siete tienen la misma puerta). `clinical_core/closure_guard.py` **no** se tocó: su listado filtra y pasa
los elementos tal cual, que es lo que hace falta para que componga.

---

## §3 · La declaración, que es lo que hace que esto no sea una excepción

Las siete etapas son fuentes del núcleo, así que editarlas **mueve el digesto**. Para que el linaje siga
reconstruyéndose, cada edición tiene que estar **declarada** en la tabla de reversión de la etapa que la introduce.
La séptima ganó `LISTING_REVERSAL`, con los pares literales `(vivo, antes)` de los **seis** módulos de etapa
anteriores (el suyo propio no lo necesita: está en `OWN`), y `REVERSAL` pasó a ser la unión de las tres tablas:

```python
REVERSAL = {relative: (PHYSICS_REVERSAL.get(relative, ()) + MECHANISM_REVERSAL.get(relative, ())
                       + LISTING_REVERSAL.get(relative, ()))
            for relative in dict.fromkeys(tuple(PHYSICS_REVERSAL) + tuple(MECHANISM_REVERSAL)
                                          + tuple(LISTING_REVERSAL))}
```

`CORE_AT_AMENDMENT_6_MECHANISM` y `CORE_AT_AMENDMENT_6_PHYSICS` **no se tocaron**: los SHA del «antes» siguen siendo
los sellados.

Cada par lleva **dos anclas únicas**: la viva, con la que se revierte, y la de antes, con la que se **reinserta**.
La segunda la exigió una guarda que ya existía y que mordió —`test_phase2_amendment_7_lineage::test_cada_archivo_declarado_se_revierte_byte_a_byte_y_vuelve_a_su_texto_vivo`—:
el primer generador emitía un par cuya ancla de reinserción era la cadena **vacía** (una inserción pura), y una
declaración sin ancla de vuelta puede «funcionar» por **quitar de más**, que es justo lo que esa guarda impide. El
generador se endureció en los dos sentidos antes de volver a emitir la tabla.

**Verificado:** `a7.proofs()` da **23 / 23**, y para los **7 de 7** archivos de etapa, aplicar los pares al revés
sobre el texto vivo reproduce `git show 20e062e1:<archivo>` **byte a byte** (el SHA del revertido es el del `HEAD`
anterior, archivo por archivo) **y volver a aplicarlos reproduce el texto vivo exactamente**. `a7.amendment_6_digest_now()` sigue dando
`ca1481c80956d0c977effa8e225109770692803f80b4d7fd852b74c8eb2f91bd`, el digesto sellado de la sexta: **ningún digesto
histórico se movió**.

---

## §4 · Lo que la reparación mide después

| medición | antes | después |
|---|---|---|
| declarados leídos con bytes **vivos** dentro de la vista | **14** | **0** |
| declarados leídos como los dejó la sexta | 0 | **14** |
| mapa de fuentes que la vista entrega | `21605c1b…` | **`3afa71b2…` = el sellado** |
| control positivo (sustituir los digestos declarados) | `3afa71b2…` | `3afa71b2…` (idéntico) |
| control negativo · un byte distinto | `005d0a28…` ≠ sellado | `005d0a28…` ≠ sellado (**sigue mordiendo**) |
| control negativo · ceros | `fc12d975…` ≠ sellado | `fc12d975…` ≠ sellado (**sigue mordiendo**) |
| `common_untouched()` | `False`, **15** tocados | **`True`**, **0** tocados |
| digestos de congelamiento del cierre que recomputan | **2 / 5** | **5 / 5** |
| `a7.proofs()` | 22 / 22 | **23 / 23** |
| digesto sellado de la sexta | recomputa | recomputa (sin cambio) |

Los **tres** digestos que el intento anterior no pudo mover —`closure_guard_P2X1A` (`eca47d35…`), `lactate_slice`
(`3c4648e7…`) y `tone_domain_on_the_live_tree` (`a9634ffd…`)— recomputan ahora **carácter por carácter**.

---

## §5 · Invariancia sobre pacientes

Obligatoria, porque el cambio toca fuentes que el digesto del núcleo cubre. Medida contra el árbol de `20e062e1`
materializado aparte (`git archive`), con los dos pacientes de la familia migrada y el punto de perfil
`committed_default`:

| caso | derivadas | estados | digesto de la trayectoria |
|---|---|---|---|
| `gi_bleed_57m` | **61 == 61**, idénticas | **61 == 61**, idénticos | `6f9875b6…` **idéntico** |
| `gi_bleed_72f` | **61 == 61**, idénticas | **61 == 61**, idénticos | `be7ad89a…` **idéntico** |

A diferencia de una enmienda de fisiología, aquí el digesto de la trayectoria **no debe** moverse: esta reparación no
añade ningún campo al perfil. No se movió.

---

## §6 · El digesto vivo se movió, así que hubo re-ligado puro de linaje

Sobre las **mismas 154 fuentes**:

```
antes:    a6c97f4b63732fe7100645c4cfcca06f345da0853bff51823dc2db912984d07b
después:  b941a298bba50b817a307f6ec4eebb98c2778dee30a3523c45aa30a29e882e08
```

Eso detuvo la autoridad viva de desarrollo de presión de GI, como las seis veces anteriores. Tres piezas re-ligadas,
**séptima** re-ligación:

- presión: **`GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V13`**, huella
  `a85aa54452d78b6b7f821832dabfdb99b502c358a60c2bf7b64817b10d5396be`;
- norepinefrina: **`GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V11`**, huella
  `78b4c05e8772d7c31f9ba8700018194ab8a5c568a54400c1cc39088b8ed2035f`, que extiende la V13 de presión;
- el pin del par (`FIFTH_REBOUND_CORE_DIGEST`), re-ligado **en el sitio**, porque `PHASE2_AMENDMENT_7` sigue siendo el
  **mismo** miembro: una entrada aparte para el mismo `version_id` **ensancharía** lo aceptado, y esto lo estrecha.

**Divergencia con el encargo, dicha:** el encargo pedía presión **V12** y norepinefrina **V10**. Medido, ésas **ya
existían**, emitidas el 2026-12-29 por `FD-A7-12` para la reparación en cascada y ligadas a `a6c97f4b…`. Las nuevas
son por tanto **V13** y **V11**.

Es un re-ligado **puro**: misma instantánea, mismos dos casos, mismo dominio de sólo presión, misma ventana, mismas
políticas, mismo contrato de orden, mismo lector y mismo escritor. **Ninguna versión anterior se mutó** y la condición
`certified` de la compuerta **no se tocó**. El veredicto de la compuerta real es idéntico antes y después:

```
active_core: PHASE2_AMENDMENT_7 | historical_closure_verifies: true | active_core_in_lineage: true
active_core_recomputes: true    | active_core_certified: FALSE      | failed: ['active_core_certified']
status: CANDIDATE               | ok: false                         | COMMON_CORE_RUNTIME_AUTHORITY: False
```

`runtime_shadow.CORE_LINEAGE` y `docs/revision/PHASE2_AMENDMENT_7.json` (`/amended/core_digest`) quedaron al día. Ese
registro está clasificado `LINEAGE_RECORD_OPEN_UNTIL_CERTIFIED` en `HISTORICAL_RECORD_INDEX.json`, es decir **no
sellado mientras sea `CANDIDATE`**: por eso se actualiza en el sitio y no se escribe un sucesor. Ningún registro
sellado se tocó.

---

## §7 · Las dos direcciones

**Verdes:** de las 124 rojas del triaje, **109 pasaron a verde** — las 109 de la causa A, las **109**, ninguna
pendiente. Medido sobre los mismos 28 archivos con la misma invocación: **124 → 15 rojas, 1023 → 1132 verdes**, mismo
total (1147). Las 15 que quedan son **exactamente** las otras seis causas (B 10, C 1, D 1, E 1, F 1, G 1), que el
encargo mandó no perseguir.

**Rojas nuevas:** en esos 28 archivos, **0**. El control directo del triaje —sustituir los digestos en el arnés—
producía **14**; reparar el mecanismo en vez del arnés produce **0**, y ésa es la diferencia entre las dos cosas.

Fuera de esos 28 aparecieron **4**, todas mediciones que **fijaban el defecto** y que la reparación dejó obsoletas.
Ninguna es una garantía aflojada:

1. `test_phase11_cert_triage::test_b2…` afirmaba «14 declarados con bytes vivos, 0 históricos». Ahora afirma lo
   contrario, con el número de antes dicho en el cuerpo, y sigue mordiendo en el otro sentido.
2. `test_phase11_cert_triage::test_c1…` afirmaba que el mapa **no** era el sellado antes del control. Ahora afirma
   que la vista sola lo devuelve. El control positivo (`c2`) y los dos negativos (`c3`) **no se tocaron**.
3. `test_phase11_cert_triage::test_d1…` afirmaba 15 tocados. Ahora afirma 0, y `d2` —las otras tres condiciones—
   sigue igual.
4. `test_phase3_amendment_2_integration::test_pi1_the_nested_first_amendment_view_misreads…` es el único de los
   cuatro que **no** es del triaje. Afirmaba que la vista anidada de la primera enmienda lee el texto **crudo del
   disco** para `state.py` e `integration.py`. Ya no: lo responde el envoltorio de la etapa que está **en** la ruta,
   que en ese anidamiento es el de la **tercera**, porque `amendment_1_tree` sólo reemplaza atributos cuyo valor es un
   `Path` y ese envoltorio no lo es. El **artefacto del arnés sigue siendo el mismo y sigue acotado a esos dos
   archivos**: la aserción que lo acota no se tocó, y la prueba afirma ahora, medido, que el anidado no responde ni el
   texto vivo ni el del cierre, y que la puerta del **texto** de la primera enmienda **sí** responde el del cierre.
   Queda declarado como `TD-810`.

### Fuera de los 28 archivos, medido archivo por archivo

Para no quedarse en «ninguna de las 28» se midió una segunda vez, sobre los **217** archivos de prueba del árbol que
nombran la vista de cierre, una etapa, el congelamiento, la sucesión del lector, el linaje o cualquiera de las tres
piezas de autoridad —**4 971 pruebas**—. Cada roja se volvió a correr sobre un **clon con `.git` de verdad** en
`20e062e1`, porque un árbol materializado con `git archive` no tiene repositorio y las guardas que preguntan
`git diff` pasan ahí por vacío: medirlas contra esa copia habría dado cinco falsos «nuevos».

Resultado: **84 rojas** en el candidato, de las cuales **80 son rojas en `20e062e1` también** y las **4** nuevas
venían, todas, del **re-ligado de concesiones**, no de la vista:

1. `test_phase3_grant_supersession::test_six_grants_are_registered_and_the_five_older_ones_are_what_they_were` —
   exigía que cada entrada de supersesión nombrara una decisión de una lista cerrada de prefijos; `FD-VIEW` se añadió
   a la lista y **lo que la guarda exige —que la nombre— no se tocó**.
2. `test_phase3_physiology_provenance::test_a1b` — el conteo de concesiones superadas pasó de **20** a **22** (la V12
   de presión y la V10 de norepinefrina). Es un conteo declarado, movido con su razón, como en las seis re-ligaciones
   anteriores; la segunda mitad de la línea —que ninguna superada coincida con una viva— se sigue exigiendo igual.
3. y 4. `::test_e1` y `::test_e2` — `docs/PHASE3_PHYSIOLOGY_PROVENANCE.md` es un documento **generado**: se regeneró
   con su propio generador (`python3.11 test_physiology_provenance.py`), **no** se editó a mano, y su huella se
   re-pinó con la razón medida.

Una quinta, `test_cerebral_oxygenation_channels::test_a1_son_diez_corridas`, parecía nueva y **no lo es**: falla
igual en `20e062e1` cuando su archivo se corre solo. Lo que cambia su cifra (10 frente a 15 corridas) es el **orden
de colección**, no esta reparación.

**De pasada se cerró** la tercera roja de `TD-762`:
`test_phase3_amendment_2_integration::test_pi1_both_freeze_digests_recompute_exactly_under_the_closure_view_of_the_stage_that_knows_the_whole_chain`,
roja en `20e062e1` y verde ahora. No se persiguió ninguna de las otras seis causas.

---

## §8 · Lo que esta reparación **no** hace

No certifica la séptima enmienda, no valida fisiología ni educación, no elige ni aprueba ninguna magnitud, no amplía
ninguna autoridad, no cambia lo que ve el residente, no toca el lector (`family_parser.py`,
`active_order_context.py`), `validation/`, los baselines, `clinical_cases.py`, las instantáneas, `closure_guard.py`,
las guardas de aislamiento ni ningún registro **sellado**, y no inicia el piloto, que sigue pospuesto.
