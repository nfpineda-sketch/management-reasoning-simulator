# Enmienda 7 del núcleo común · La procedencia del deterioro de llegada y las cinco causas separadas

**Fecha:** 2026-12-29 · **Decisiones:** `FD-A7-01` a `FD-A7-05` · **Estado del registro:** `CANDIDATE`, **no
certificada** · **Rama:** `clinical-encounter-v0.13` · **Autorización:** mandato del 2026-12-29, puntos 2, 5 y 6.

Certificar no es validar. Esta etapa **no** está certificada técnicamente, **no** está validada clínicamente, **no**
está validada educativamente, **no** elige ninguna magnitud y **no** amplía ninguna autoridad:
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y la regla nueva está `UNSET`.

## 1. Qué problema cierra, y cuál no

La medición que abrió esta etapa está en `docs/PHASE7_CONSCIOUSNESS_RECOVERY_FINDING.md` y dice tres cosas que aquí
se dan por establecidas, no por repetidas:

- la cadena **presión → flujo → entrega → carga cerebral** está **intacta** y el canal **no** está muerto: la embolia
  pulmonar lo enciende dentro del encuentro (minuto 59) y la hemorragia digestiva es la **más lenta** de las seis
  familias (minuto 331);
- el defecto real es que el **piso de llegada es irreversible**: el opioide llega en nivel 2 (piso 0,50) y el asma en
  nivel 1 (piso 0,25), los dos con la entrega **intacta**, y arrastran ese piso constante — un solo valor distinto en
  61 minutos;
- el control decisivo: con el contribuyente certificado de naloxona aplicado al minuto 10, la consciencia **no cambia
  ni una milésima** en los 61 minutos. El antídoto no mueve nada porque el piso no sabe de dónde viene.

Esta etapa cierra **la primera mitad** del problema: hace que el piso **declare su procedencia**, que es lo que un
mecanismo de recuperación necesita para existir. **No** implementa todavía la recuperación ni la recaída: ésas son el
siguiente tramo del itinerario (§5), y decir lo contrario sería presentar como hecho lo que no se probó.

## 2. Lo que la etapa añade

Dos archivos propios, `clinical_core/amendment_7.py` (la etapa) y `clinical_core/arrival_consciousness.py` (la
física), y **una** inserción declarada en cada uno de dos archivos comunes que ya eran de etapas anteriores.

### 2.1 La procedencia del piso de llegada

Cuatro clases, ninguna con magnitud propia:

| procedencia | qué significa | ¿revierte dentro del encuentro? |
|---|---|---|
| `STRUCTURAL_ARRIVAL_IMPAIRMENT` | lesión o daño establecido antes de llegar | **no** |
| `PHARMACOLOGICAL_ARRIVAL_DEPRESSION` | depresión por un fármaco presente al llegar | **sí, en principio** |
| `METABOLIC_SUBSTRATE_ARRIVAL_DEFICIT` | falta de sustrato (glucosa) al llegar | **sí, en principio** |
| `PROVENANCE_NOT_DECLARED_BY_THE_CASE` | el caso no lo dice | **no se afirma** |

`partition(level, declared=, rule=)` reparte el piso que la enmienda **certificada** ya declara, y las partes lo
suman **exacto**: no es un piso nuevo ni otro corte. Por omisión la regla es `None` y la partición entera cae en
`PROVENANCE_NOT_DECLARED_BY_THE_CASE`, que **no** es `STRUCTURAL`: no declarar no es declarar irreversible.

### 2.2 Las cinco causas que el punto 2 manda separar

El mandato dice: «preservando la separación entre presión, perfusión, entrega de oxígeno, sustrato metabólico y
depresión farmacológica». Medido sobre el núcleo vigente, esas cinco causas llegan hoy a **tres** destinos:

| causa | canal de hoy | ¿revierte? | nota |
|---|---|---|---|
| presión | `F` (carga cerebral) | sí | comparte canal |
| perfusión | `F` | sí | comparte canal |
| entrega de oxígeno | `F` | sí | comparte canal |
| sustrato metabólico | **ninguno** | — | `causes_without_a_channel_of_their_own()` lo declara |
| depresión farmacológica | `N` (piso de llegada) | **no, hoy** | estático: es el defecto del §1 |

`CAUSE_CHANNELS` declara eso y `CHANNELS_THAT_DO_NOT_FIT` declara lo que **no** encaja. La separación que el punto 2
pide **no existe todavía**: esta etapa la deja **declarada y medible**, que es el paso que permite construirla sin
inventar magnitudes.

## 3. Ninguna magnitud nueva

- El piso de llegada es el que ya declara `systemic_consciousness.ARRIVAL_FLOOR`, **leído**, no redefinido.
- Los cortes de categoría (`0,25 · 0,50 · 0,80`) **no se tocaron**.
- La partición suma exacto por construcción y está probada.
- El único campo de perfil nuevo, `arrival_impairment_provenance_rule`, es `None` por omisión y entra en `PARAMETERS`
  como `PROVISIONAL` con su estado `UNSET`.
- **Nada descarga**: dejar que una carga reversible de llegada se relaje exigiría una **constante de tiempo** que esta
  etapa no tiene y no inventa. Está dicho en el propio código, no sólo aquí.

## 4. La invariancia, medida sobre pacientes

Con la regla `UNSET` —que es como queda— los dos pacientes de la familia con autoridad viva de desarrollo dan, contra
el árbol reconstruido desde la sexta enmienda:

| caso | derivadas idénticas | estados idénticos |
|---|---|---|
| `gi_bleed_57m` | **61 / 61** | **61 / 61** |
| `gi_bleed_72f` | **61 / 61** | **61 / 61** |

El **digesto de la trayectoria sí cambia**, porque cubre el perfil y el perfil ganó un campo. Eso se **exige** en vez
de esconderse: un digesto que no se moviera al cambiar el perfil no estaría cubriendo el perfil.

## 5. El itinerario (punto 6 del mandato)

El punto 6 dice: «No quiero acumular nuevas enmiendas que permanezcan indefinidamente apagadas. Cada mecanismo debe
tener un itinerario explícito desde candidato experimental hasta integración, activación controlada, revisión de
pacientes completos y retiro de su implementación transitoria.»

`test_phase6_transition_analysis.MECHANISM_ITINERARY` lo declara por mecanismo y `itinerary_problems()` lo comprueba.
Hoy, medido:

| mecanismo | etapa alcanzada | qué falta para la siguiente |
|---|---|---|
| `structural_conduction_block` | `INTEGRATED_IN_THE_COMMON_CORE` | que un adaptador **declare** la regla; la bradicardia **no corre** por el núcleo (`anchors` sin implementar), así que el curso completo **no se puede comprobar** y la capa transitoria **no se retira** |
| `arrival_impairment_provenance` | `EXPERIMENTAL_CANDIDATE` | certificación técnica, y una decisión docente sobre qué caso declara qué procedencia |
| `consciousness_cause_separation` | `EXPERIMENTAL_CANDIDATE` | un canal propio para el sustrato y para la depresión farmacológica; es el tramo de recuperación y recaída |

## 6. Lo que se re-ligó, y lo que no se tocó

Abrir la enmienda **detiene** la autoridad viva de desarrollo de presión de GI, porque la compuerta exige que el
núcleo activo sea un miembro del linaje. Se re-ligaron las tres, como **re-ligado puro de linaje**, sin mutar ninguna
versión anterior y sin tocar la condición `certified` de la compuerta:

| concesión | versión nueva | huella |
|---|---|---|
| presión de GI | `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V11` | `03a8d7180f08…` |
| norepinefrina | `GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V9` | `41487a38ff00…` |
| el par presión + consciencia | **quinta** re-ligación, pin declarado **una vez** en `REBOUND_CORES` | — |

**No se tocaron**: el lector (`family_parser.py`, `active_order_context.py`), `clinical_cases.py`, `validation/`, los
baselines, ningún registro sellado anterior, las instantáneas, `demo-estable` ni su despliegue.

## 7. Plan de retiro de la capa transitoria

Lo que esta etapa aporta **no tiene** implementación transitoria que retirar: la procedencia del piso y la
declaración de las cinco causas **nacen** en el núcleo común. Lo que sí queda por retirar es lo de la sexta enmienda,
medido en `docs/PHASE2_AMENDMENT_6_CONDUCTION.md` §6, y sigue igual: **no se retira nada hoy**, y la razón está
nombrada en §5.

## 8. Lo que esta etapa NO hace

`arrival_consciousness.what_this_stage_does_not_do()` lo declara en el código, y es lo mismo que aquí:

- no elige qué procedencia tiene ningún caso del banco;
- no recupera ni recae: nada descarga, porque falta una constante de tiempo que no se inventa;
- no da un canal propio al sustrato ni a la depresión farmacológica;
- no cambia los cortes de categoría ni el piso;
- no toca la consciencia que **ve** el residente, que sigue viniendo del motor heredado;
- no amplía ninguna autoridad, ni de consciencia ni terminal; `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta;
- no inicia el piloto con residentes, que sigue **pospuesto**.
