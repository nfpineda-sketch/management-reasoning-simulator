# Los adaptadores escritos que el registro no lleva

*2026-12-28 · `test_unregistered_adapters_analysis.py` (19 pruebas, sólo lectura) · nada registrado*

La cuarta línea del mandato pide «revisar la cola y determinar cómo continuar ampliándola **sin duplicar mecanismos
fisiológicos**». Medido, la respuesta no es la que sugiere la tabla publicada.

---

## 1 · La tabla publicada y el código no dicen lo mismo

`docs/PHASE4_FAMILY_PRIORITIES.md` §1 dice «¿adaptador? **no**» para seis familias. Para **tres** de ellas eso es
falso: el adaptador existe, está escrito, declara sus casos, su mapeo y sus huecos, y lo único que le falta es estar
en `runtime_shadow_families.ADAPTERS`. La propia consolidación de la hipoglucemia lo dice en su tabla: «adaptador
`hypoglycemia/P5-1D`, **no registrado**».

| adaptador escrito | familia | certifica | del banco | mapea | huecos declarados | registrar sería |
|---|---|---|---|---|---|---|
| `anaphylaxis/P5-1D` | anafilaxia | 2 | 2 — **entera** | `epinephrine_im`, `fluid`, `oxygen` | 6 | **aditivo** |
| `hypoglycemia/P5-1D` | hipoglucemia | 3 | 3 — **entera** | `dextrose`, `oxygen` | 7 | **aditivo** |
| `pneumonia/P5-1F` | infección respiratoria | 2 | 2 — **entera** | `antipyretic`, `fluid`, `oxygen` | 4 | **aditivo** |
| `pulmonary_edema/P5-1D` | edema pulmonar | 1 | 2 | `oxygen` | 6 | **sustitutivo** |

Las tres primeras **cubren su familia entera**: no hay un caso del banco que su adaptador no certifique.

---

## 2 · El cuarto no es aditivo, y es el único

`ADAPTERS` se indexa por familia (`{familia: adaptador}`), y el edema pulmonar **ya tiene** uno registrado, de otra
clase y otra versión. Registrar `pulmonary_edema/P5-1D` no lo añadiría: lo **sustituiría**, y el sustituto certifica
**un** caso donde el registrado abarca la familia. Es una decisión distinta de las otras tres y no debe mezclarse con
ellas.

---

## 3 · Qué cambiaría registrar los otros tres, exactamente

No es una impresión: son **dos** lectores en todo el árbol, y los dos quedaron medidos.

| lector | qué hace con el registro | efecto de una familia nueva |
|---|---|---|
| `runtime_tone_support.py` | cuenta quién declara el lector del soporte vasoconstrictor | **ninguno**: hoy no lo declara **nadie** —ni los 6 registrados ni los 4 escritos— |
| `runtime_shadow_evidence.py` | indexa `ADAPTERS["gi_bleed"]` **por nombre** | **ninguno**: no recorre el registro |

**Ninguna pantalla lee el registro**: la aplicación no aparece en esa lista. Y ninguno de los cuatro adaptadores
escritos podría conceder autoridad al registrarse: los cuatro declaran `live = False`, los únicos vivos siguen siendo
`gi_bleed` y `opioid`, y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

---

## 4 · El mecanismo común que ninguno duplica

La única vía que los cuatro comparten es el **oxígeno**. Las demás son propias de cada familia —adrenalina
intramuscular, dextrosa, antipirético— y cada una llega al núcleo por un contribuyente que ya existe. Eso es
exactamente «ampliar sin duplicar mecanismos»: para estas tres familias **no hay fisiología que escribir**, porque ya
está escrita y consolidada.

---

## 5 · Lo que este ciclo NO hizo

No registró nada (`ADAPTERS` sigue con sus seis, comprobado por prueba), no editó `clinical_core/`, no tocó el lector,
los baselines ni ningún registro sellado, no eligió parámetro, no amplió ninguna autoridad y no cambió ninguna
pantalla.

**No corrigió la tabla publicada** de `PHASE4_FAMILY_PRIORITIES.md`: su columna «¿adaptador?» describe el estado del
**registro**, no el del árbol, y cuál de las dos cosas debe decir esa columna es una decisión de quien la escribió.

---

## Lo que queda a decisión docente

1. **¿El registro lleva anafilaxia, hipoglucemia e infección respiratoria?** Cada consolidación declaró
   expresamente que **no** registraba. Revertir esa frontera en silencio sería elegir por quien la escribió. Costo
   medido: tres familias enteras en la sombra, sin autoridad, sin pantalla y sin fisiología nueva.
2. **¿Y el segundo adaptador del edema pulmonar?** Es la única de las cuatro que sustituye en vez de sumar, y el
   sustituto cubre menos casos. Son dos decisiones, no una.
3. **¿Qué debe decir la columna «¿adaptador?»** de la tabla de prioridades: lo que el registro lleva, o lo que el
   árbol tiene escrito? Hoy dice lo primero y se lee como lo segundo.

Las tres familias que **de verdad** no tienen nada escrito son **bradicardia, cólico renal y trauma** — y ésa, y no
la de seis, es la cola real.
