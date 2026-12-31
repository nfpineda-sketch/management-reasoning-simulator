# `TD-983`: la naloxona, la saturación y el único coeficiente que lleva dos objetivos

**Rama** `phase-14-opioid-transmission`, sobre `phase-13-integration`. **2026-12-31.**
**Nada ejecutable cambió**: ningún perfil comprometido declara nada nuevo, `clinical_core/` no se editó, el
lector no se tocó y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. Lo que esta etapa entrega es **medición**.

---

## 0 · El encargo, y la parte de su premisa que no se sostiene

El encargo partía de una lectura razonable de la cabecera de `clinical_core/amendment_1.py`: la transmisión
ventilación → oxigenación es la ecuación del gas alveolar, ya certificada, y lleva apagada desde la Enmienda 1
porque «no committed profile declares it». De ahí seguía que bastaba con **declarar la fracción en el perfil del
opioide**, eligiendo `1` —«la transmisión completa que la Enmienda 1 ya certificó»— sin inventar ninguna
magnitud.

Medido contra el árbol, **dos piezas de esa premisa no son así**, y las dos cambian la conclusión:

1. **El interruptor no es la fracción.** `ventilated_oxygenation` necesita `respiratory_quotient` (P2T-5) para
   existir y lee `hypoventilation_oxygenation_transmission_fraction` (`PHASE2_AMENDMENT_1`) **sólo para
   escalarse**. El invariante del núcleo lo dice y lo hace cumplir: provocado, contesta
   `CoreInvariantError: hypoventilation_oxygenation_transmission_fraction scales the hypoventilation ->
   oxygenation link, so it is declared only with it`. Los **dos** campos están en `None` en los **once** perfiles
   comprometidos, así que declarar la transmisión cuesta **dos** campos, no uno, y el segundo —R— es una
   magnitud que el propio registro de parámetros marca «0.8 only as a `SYNTHETIC_PHYSIOLOGIC_REFERENCE` in
   probes; **not approved**». *(`docs/PHASE3_MECHANISM_MATRIX.md` §3 ya había medido y dicho exactamente esto;
   aquí se reproduce, no se descubre.)*
2. **`1` no es una elección libre de magnitud: es una elección fuera de la región que una decisión docente ya
   aprobó.** `FD-P3-129` (2026-11-10) aprobó para desarrollo la región f ∈ [0; 0,060621], con R = 0,8 declarado,
   y tres testigos **sólo de prueba** (LOW 0,015 · CENTER_REFERENCE 0,03 · HIGH 0,06), y decidió en su punto (4)
   que **no se incrustaran como valores por omisión del adaptador del opioide**. `1` es **16,5 veces** el techo
   de esa región.

Y por eso el apartado 25 del mandato —«no dejes mecanismos permanentemente apagados por falta de una decisión
provisional que este mandato delega»— **no aplica aquí**: la decisión no falta y no está delegada. Existe, tiene
fecha, aprobó una región, nombró testigos y decidió expresamente cómo usarlos (como conjunto, no como valor por
omisión). Lo que mantiene la saturación quieta no es una magnitud sin elegir.

---

## 1 · Lo que se comprobó antes de medir nada

| afirmación | veredicto | cómo |
|---|---|---|
| el campo existe en `CoreProfile`, por omisión `None`, `provisional` | **cierta** | `field_census()` lee `dataclasses.fields` y `derived.PARAMETERS` |
| ningún perfil comprometido lo declara | **cierta**, en los **once** adaptadores registrados | `field_census()` |
| ningún perfil comprometido declara tampoco **la compuerta** | **cierta** | `field_census()` |
| `None` reproduce la transmisión certificada bit a bit | **cierta**, con el enlace declarado: `None` y `1` dan el mismo curso, byte por byte, en los dos casos y en los tres regímenes de orden | `identity()` |
| la fracción `0` reproduce el **perfil comprometido** bit a bit | **cierta** | `identity()` |

La quinta fila es la que deshace la confusión. Las dos frases de la cabecera de la enmienda son ciertas y hablan
de **bases distintas**: `None` es la transmisión completa **del enlace, cuando el enlace está declarado**; el
estado comprometido de hoy, donde el enlace **no** está declarado, es en conducta **«fracción 0»**, no «fracción
1 apagada». Leerlo al revés es lo que hace creer que hay un interruptor pendiente donde hay un enlace apagado.

Sólo tres de los once perfiles comprometidos tienen siquiera la precondición estructural del enlace
(`respiratory_mechanics`): `asthma`, `opioid` y `pneumonia`.

---

## 2 · La tabla de `TD-983`, reproducida sobre los dos casos

Perfil comprometido, orden al minuto 10, horizonte 60. Las dos primeras filas son las de la deuda, y coinciden.

| caso | orden | FR min 10 → 40 | SpO₂ min 40 | compensada min 40 |
|---|---|---|---|---|
| `opioid_35m` | sólo naloxona | 5,7067 → **14,8962** | **80,000** | 3,33226 (sin mover) |
| `opioid_35m` | sólo oxígeno | 5,7067 → 4,9099 | **100,000** | **0,00832** |
| `opioid_67f` | sólo naloxona | 7,6089 → **14,9645** | **84,000** | 3,88735 (sin mover) |
| `opioid_67f` | sólo oxígeno | 7,6089 → 6,5466 | **100,000** | **0,00960** |

La deuda afirmaba de los dos casos lo que había medido en uno. **Se confirma**: la segunda pareja se comporta
igual en especie, con la saturación clavada en su valor de llegada y la compensada exactamente donde estaba.

Dicho como mecanismo, y medido: con el enlace apagado, la naloxona sube la FR y **baja el PaCO₂** —de 72,55 a
27,79 mmHg en el varón al minuto 40— y la saturación no se entera. No falta un canal naloxona → SpO₂: **no debe
haberlo**. Lo que falta es que el PaCO₂ tenga consecuencia.

---

## 3 · Qué recupera la naloxona cuando el enlace **sí** está declarado

`opioid_35m`, naloxona al minuto 10, SpO₂ al minuto 40 y ganancia respecto del minuto de la orden:

| fracción | SpO₂ min 10 | SpO₂ min 40 | ganancia | SpO₂ min 120 | compensada que queda a los 120 |
|---|---|---|---|---|---|
| comprometido / 0 | 80,000 | 80,000 | **0,0000** | 80,000 | **100 %** |
| 0,015 (LOW) | 79,931 | 80,780 | +0,8483 | 80,791 | 87,2 % |
| 0,03 (CENTER_REFERENCE) | 79,862 | 81,524 | +1,6620 | 81,546 | 75,3 % |
| 0,06 (HIGH) | 79,723 | 82,915 | +3,1915 | 82,955 | 53,5 % |
| 1 (transmisión completa) | 74,772 | **97,449** | **+22,6769** | 97,508 | 2,8 × 10⁻¹⁰ |

`opioid_67f`: +0,4634 · +0,9141 · +1,7789 · **+15,8100**, con SpO₂(40) = 96,302 a transmisión completa.

**La respuesta a la pregunta del encargo, con número: sí, la naloxona recupera la saturación cuando la
transmisión está declarada, y la magnitud de lo que recupera es la magnitud de la fracción.** A transmisión
completa la lleva de 74,8 a 97,4 % y el impulso simpático se extingue (queda 2,8 × 10⁻¹⁰ de su valor en el
minuto de la orden). Dentro de la región que `FD-P3-129` aprobó, recupera entre **0,85 y 3,19 puntos** y deja al
paciente hipoxémico.

La compensada se mide como **fracción que queda**, no como «resuelta»: decae asintóticamente y declararla
resuelta exigiría un umbral que esta etapa no inventa.

A 120 minutos la lectura no cambia de signo en ninguna fracción: lo de 60 minutos no era un transitorio.

El déficit agudo se mantiene en 0,0000 con los tres testigos, incluso sin tratar: dentro de la región aprobada la
compensada que sube lo hace por **hipoxemia**, no por déficit agudo. Sólo a transmisión completa, y sólo sin
tratar, el déficit agudo despega (0,2372 al minuto 60; 0,5285 al 120).

---

## 4 · El resultado central: un coeficiente, dos objetivos, y no se cortan

La fracción escala el enlace **en los dos sentidos a la vez**. La misma que modera la caída del paciente sin
tratar modera la recuperación de la reversión. Medido sobre una rejilla de 21 puntos: la SpO₂ del curso sin
tratar **nunca sube** con la fracción y la de la reversión **nunca baja**. No son dos parámetros; es uno.

Sobre ese único coeficiente recaen dos objetivos:

* **Objetivo A** (`FD-P3-129`, y la región es su preimagen): en `opioid_35m`, sin tratar, **SpO₂(60) ∈ [78, 88] %**.
* **Objetivo B** (lo que `TD-983` pide sin ponerle número): que la reversión **restituya** la saturación.

Derivados los dos por bisección de la simulación —el techo de A se reproduce en **0,060621** para `opioid_35m` y
**0,233153** para `opioid_67f`, exactamente los del documento de la generalización, sin copiarlos—:

| umbral de B (SpO₂ min 40 con naloxona) | f exigida en `opioid_35m` | SpO₂(60) sin tratar ahí | ¿dentro de A? | veces el techo |
|---|---|---|---|---|
| ≥ 85 % | 0,110859 | 76,171 | **no** | 1,83 × |
| ≥ 90 % | 0,278640 | 68,773 | **no** | 4,60 × |
| ≥ 92 % | 0,378258 | 63,320 | **no** | 6,24 × |
| ≥ 94 % | 0,515798 | 54,410 | **no** | 8,51 × |

En el techo mismo de la región aprobada (f = 0,060621) la naloxona lleva a `opioid_35m` de 79,720 a **82,942 %**
al minuto 40. Sigue hipoxémico.

**Veredicto: los dos objetivos no se cortan.** Desde el 90 % en adelante en los **dos** casos a la vez, y en el
caso que **ata** la región común —el varón— ya desde el 85 %. Y la transmisión completa, que sí restituye,
coloca al paciente sin tratar en **SpO₂(60) = 25,249 %**, muy fuera de [78, 88].

### 4.1 · Por qué, y cuál es el eslabón que falta

No falta un valor. Falta una **forma**. El enlace certificado es RELATIVO y SIMÉTRICO —lo declara por su nombre:
`SYMMETRIC_RELATIVE_ALVEOLAR_LINK`— y está anclado al PaCO₂ de llegada: con ΔPaCO₂ = 0 devuelve la saturación de
llegada sea cual sea la fracción. De modo que:

* **toda** la hipoxemia de llegada (80 % en el varón, 84 % en la mujer) queda **sin atribuir** a nada. El enlace
  no la explica: sólo mueve la saturación **alrededor** de ella;
* la caída y la recuperación comparten coeficiente, así que no se pueden calibrar por separado.

Separarlas exige una de dos cosas, y el enlace certificado **rechaza las dos por su nombre**:

* una transmisión **asimétrica** (distinta por encima y por debajo del PaCO₂ de llegada) — contra
  `SYMMETRIC_RELATIVE_ALVEOLAR_LINK`;
* un componente **no ventilatorio** de la hipoxemia de llegada, es decir la ecuación **absoluta** del gas
  alveolar con su propia fracción de cortocircuito o de V/Q — y P2T-5 la excluye expresamente: «Patm, PH2O and
  the absolute alveolar gas equation are not used (they cancel in the relative form)».

Las dos son **fisiología nueva** y decisión de una persona. Esta línea no las propone como implementadas.

---

## 5 · El radio, medido caso por caso

Declarar el enlace **en el perfil del opioide** no puede mover a otra familia, y no se argumenta: se mide. Cada
caso con adaptador registrado se corre dos veces —con su perfil comprometido y con el perfil que tendría si la
declaración se hiciera sólo en el del opioide— y se comparan las filas observables (SpO₂, frecuencia, nivel de
consciencia, lactato y `D`) de los 61 minutos.

| resultado | casos |
|---|---|
| **cambian** | **2**: `opioid_35m`, `opioid_67f` |
| idénticos byte por byte | **23** |
| el núcleo rehúsa, **igual antes y después** | 3 (`anaphylaxis_63m_betablocked`, `trauma_limb_hemorrhage_27m`, `trauma_hemothorax_41m`) |

Las tres negativas son **previas** y no las causa la declaración: se comprueba que son la **misma** negativa en
los dos sentidos. Una excepción no es un cambio.

**La fila de «sólo oxígeno» no empeora** en ninguna fracción: SpO₂ = 100,000 al minuto 40 y al 60 en los dos
casos, y nunca por debajo de la línea base en ningún minuto posterior a la orden. Lo que sí sube, y se declara en
vez de taparse, es la **compensada residual** al minuto 40 del varón: 0,00832 → 0,01474 con la transmisión
completa. No es el oxígeno portándose peor: es que, con el enlace declarado, el paciente estuvo realmente
hipoxémico antes de la orden y llega al minuto 40 con algo más de deuda. A los 120 minutos vuelve a 0 en las dos.

---

## 6 · La decisión de esta línea

`OPIOID_TRANSMISSION_NOT_SELECTABLE_UNDER_TWO_TARGETS` · **`PROVISIONAL_DEVELOPMENT_FINDING`** · 2026-12-31.

**No se declara ninguna fracción ni ningún cociente respiratorio en el perfil comprometido del opioide**, y la
razón es medida, no prudencial: los dos objetivos que recaen sobre ese único coeficiente son incompatibles.
Cualquier valor dentro de la región aprobada pondría en una pantalla docente la **misma** queja de `TD-983` con
otro número —una naloxona que devuelve 3 puntos de saturación en vez de 0—, y cualquier valor que la restituya
sale de la región y del objetivo docente del que la región es preimagen.

`TD-983` **no se cierra eligiendo un número**. Lo que la cerraría es una decisión sobre la **forma** del enlace,
que es fisiología nueva.

**Reversible por construcción**: nada ejecutable cambió. **Procedencia**: `clinical_core/amendment_1.py`,
`clinical_core/derived.py` (`ventilated_oxygenation`, el invariante y el registro de parámetros),
`runtime_shadow_families.TRANSMISSION_*`, `docs/PHASE3_MANAGEMENT_GENERALIZATION.md` §2 y
`docs/PHASE3_MECHANISM_MATRIX.md` §3.

---

## 7 · Lo que esta etapa **no** es

- No declara ninguna fracción ni ningún cociente respiratorio en ningún perfil comprometido.
- No toca `clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`, `validation/`, los baselines, las
  concesiones, las instantáneas ni ningún registro sellado.
- No amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
- No cambia lo que ve un residente y no cablea nada a ninguna pantalla.
- No aprueba ninguna magnitud, ni la fracción ni R = 0,8.
- **No es ratificación clínica, revisión docente ni validación educativa, y no las transfiere de ninguna otra
  etapa. Nadie ha revisado ninguna de estas trayectorias.**
- Apartado 33: lo que esta etapa consigue es que un mecanismo certificado pase a estar **medido**, y que se sepa
  por qué no está declarado. **No** pasa a correr, y eso no es integración fisiológica.

## 8 · Dónde está

| pieza | archivo |
|---|---|
| la capa de medición, sólo lectura | `test_opioid_transmission_analysis.py` |
| las pruebas (24) | `test_opioid_transmission.py` |
| las deudas que esta etapa abre | `docs/REGISTRO_DEUDA_TECNICA.md`, `TD-2450` a `TD-2454` |

## 9 · Verificación, y lo que falla y no es de esta línea

| bloque | resultado |
|---|---|
| `run_regressions.py` | **56/56** activas, 10 retiradas |
| `test_phase3_dormant_guards.py` (con vista previa `PHASE2_AMENDMENT_8`) | **42/42** |
| `test_opioid_transmission.py` + `test_decision_file_ids.py` + `test_verification_blocks.py` | **156** pasan |
| censo y grafo (`test_integration_cost.py`) | **46** pasan |
| aislamiento (`test_shadow_core_isolation.py`, `test_phase3_site_isolation.py`) | 9 pasan, 5 omitidas (**previas**: esta etapa no añade ninguna) |
| lectores en sesión real | **187** pasan |
| currículo y trace | **393** pasan |
| documentos generados | **459** pasan, **3 fallan** |
| censo de módulos raíz · `census_problems` · `index_problems` | **370** · `[]` · `[]` |
| documentos derivados en sincronía · rangos de deuda | `True`, `{}` · `[]` |

Las **3 fallas** son de `test_review_package.py` y **no son de esta línea**: las mismas tres, con el mismo
conteo, fallan sobre el punto de partida **sin modificar** (`9746811c`, worktree limpio aparte). Están declaradas
con su medición en `TD-2454` y no se tocó ningún registro sellado para taparlas.

El punto de partida de esta rama es `9746811c`; `origin/phase-13-integration` avanzó a `a740ab66` mientras esta
línea trabajaba, así que la integración de las dos cabezas es del integrador y no se hizo aquí.
