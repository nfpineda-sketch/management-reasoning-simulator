# Fase 14 · ¿La norepinefrina alcanza hoy el mecanismo del núcleo en la hemorragia digestiva?

**Estado:** medido por puerta, con las tres capas separadas. **No se registró ningún adaptador, no se abrió ni se
re-ligó ninguna concesión, no se tocó ninguna instantánea, no se eligió ninguna magnitud y no se promovió ninguna
enmienda.** `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

**Encargo que lo autoriza.** Mandato del 2026-12-31, apartado 5: «Autorizo completar la conexión de norepinefrina, la
intervención que sigue pendiente de las seis medidas. Mantén explícita la diferencia entre **efecto fisiológico**,
**ejecución logística** y **orden solicitada**.»

**Dónde vive.** `test_phase14_norepinephrine_mechanism_analysis.py` (la medición) y
`test_phase14_norepinephrine_mechanism.py` (25 pruebas: 22 pasan y 3 se **saltan** sin la vista previa de
certificación; 25 pasan con ella).

---

## 1. La contradicción aparente, resuelta: las dos miden puertas distintas

`docs/PHASE14_FOTO_ANTES_GI.json` mide «4 de 6 intervenciones alcanzan el mecanismo del núcleo» y nombra la
norepinefrina entre las dos que no. `CLAUDE.md` dice que la norepinefrina está conectada a la autoridad viva de
desarrollo desde el 2026-11-21 (`FD-AUTHNE-01` a `FD-AUTHNE-12`). **Las dos son ciertas**, y el propio `limit` de la
foto ya lo decía sin medirlo: «la norepinefrina además [actúa] sobre la autoridad viva por su propia concesión, **que
no pasa por el adaptador**».

Lo que faltaba era medirlo. Hay **tres** puertas al mismo mecanismo, y sólo una de ellas es la que la foto cuenta.

| puerta | qué es | declara el lector del tono | escritores que construye | cantidades que mueve |
|---|---|:-:|:-:|:-:|
| **1 · adaptador registrado** `runtime_shadow_families.ADAPTERS['gi_bleed']` | el que corre la sombra propia de **cada** encuentro y alimenta los registros certificados. **Es la puerta que mide la foto** | no (`None`) | **0** | **0** |
| **2 · copia con testigo** `runtime_tone_support.with_tone_support` | la copia de desarrollo del laboratorio, sobre una copia del perfil que se descarta (P14-02, `TD-910`) | sí, `CENTER_REFERENCE` | 1 · `norepinephrine` | **9** (57 m) · **8** (72 f) |
| **3 · adaptador ligado** `runtime_ne_authority.bound_adapter` | el que ejecuta las **dos instantáneas ratificadas**: es lo que `FD-AUTHNE` puso en la autoridad viva de desarrollo | sí, `CENTER_REFERENCE` | 1 · `norepinephrine` | **9** · **9** |

**La respuesta, en una línea.** Por el adaptador **registrado**, **no**: la orden no construye ningún escritor y no
mueve ninguna cantidad, y su cero lleva su hueco declarado (`no core intervention for this order type yet`). Por el
adaptador **ligado a las instantáneas ratificadas**, **sí**: mueve nueve cantidades en los dos pacientes — y esa
puerta **no se puede abrir hoy**, porque la compuerta de la autoridad falla por una sola condición, la del linaje
(§4).

La foto **no está mal**: su cifra es correcta de lo que mide, y mide el adaptador registrado, que es lo que un
encuentro corre de verdad. Lo que le faltaba era la segunda cifra al lado.

---

## 2. Las tres capas, que no son la misma cosa, medidas una por una

### Capa 1 · la orden **solicitada** — lo que el lector congelado entendió

Leído del lector (**segundo sucesor**, `FD-ORDER-01`), que aquí sólo se consulta.

| tal como se escribió | tipo | operación | tasa | unidades | ¿llega al espejo? |
|---|---|---|---:|---|:-:|
| `Start norepinephrine at 10 mcg/min` | `norepinephrine` | `start` | 10,0 | mcg/min | sí |
| `Increase norepinephrine to 16 mcg/min` | `norepinephrine` | `adjust` | 16,0 | mcg/min | sí |
| `Stop norepinephrine` | `norepinephrine` | `stop` | — | — | sí |
| `continue norepinephrine` | `norepinephrine` | `continue` | — | — | sí |
| `start norepinephrine at 0.1 mcg/kg/min` | `norepinephrine` | `start` | 0,1 | mcg/kg/min | sí |
| `titrate norepinephrine to MAP 65` | `clarification` | `adjust` | **ninguna** | — | **no** |
| `increase norepinephrine to 12` | `clarification` | `adjust` | **ninguna** | — | **no** |
| `restart norepinephrine` | `clarification` | `start` | **ninguna** | — | **no** |

Las tres últimas son la **pregunta aprobada de tasa incompleta**, sin número y sin ejecutar nada. **Esta capa existe
aunque el núcleo no represente el fármaco**: es un hecho del lector y no de ninguna puerta.

### Capa 2 · la **ejecución logística** — qué hace con la ÚNICA infusión del encuentro

Dos lecturas **independientes a propósito** del mismo hecho: la del espejo (`runtime_tone_support`) y la **propia de
la autoridad** (`runtime_ne_authority.read_order`). El repositorio dice que las dos se comparan; aquí se comparan.

| forma de la orden | la autoridad la lleva | problema que declara | ¿coinciden las dos lecturas? |
|---|:-:|---|:-:|
| tasa absoluta explícita (`start … 10 mcg/min`) | sí | — | sí |
| aumento con tasa absoluta (`adjust … 16 mcg/min`) | sí | — | sí |
| suspensión (`stop`) | sí | — | sí |
| dosis por peso (`0.1 mcg/kg/min`) | **no** | `NE_RATE_IN_UNITS_OTHER_THAN_MCG_MIN` | sí |
| número sin unidades | **no** | `NE_RATE_WITHOUT_UNITS` | sí |
| continuación pelada (`continue`) | **no** | `NE_CONTINUATION_WITHOUT_AN_EXPLICIT_RATE` | **no** |

La dosis por peso **nunca se convierte**: la autoridad devuelve `rate_mcg_min = None`, no un número.
Sobre la última fila, que es un hallazgo material, §5.

### Capa 3 · el **efecto fisiológico** — qué cantidad del núcleo se movió, y cuánto

La misma orden (`start` a 10 mcg/min, minuto 10), los mismos sesenta minutos, la misma primitiva única, una corrida
con el escritor y otra sin él. Puerta **3**, `gi_bleed_57m`:

| cantidad | sin la orden | con la orden | diferencia |
|---|---:|---:|---:|
| `sbp` | 70,79 | 84,43 | **+13,64** |
| `map` | 52,56 | 62,68 | **+10,13** |
| `dbp` | 43,44 | 51,81 | +8,37 |
| `monitor_rate_bpm` | 130,12 | 126,99 | −3,13 |
| `crt_s` | 5,78 | 6,05 | **+0,27** |
| `respiratory_rate` | 26,19 | 26,32 | +0,13 |
| `lactate` | 4,45 | 4,49 | **+0,036** |
| `consciousness_level` | 1 | 0 | −1 |

`pulse_rate_bpm` acompaña a `monitor_rate_bpm`, cantidad por cantidad. En `gi_bleed_72f` las nueve se mueven igual
(`sbp` +15,19 · `map` +11,47). No hay en ningún sitio una ecuación «fármaco → mmHg»: el camino es
`orden → espejo → escritor de norepinefrina → soporte vasoconstrictor común → objetivo de tono `T` → presión`.

---

## 3. Los dos controles cruzados: las tres capas no se deducen una de otra

Medido en las **dos** direcciones, que es lo que hace que la separación sea una medición y no una afirmación.

| control | capa 1 | capa 2 | capa 3 |
|---|:-:|:-:|:-:|
| **solicitada y ejecutada sin mover nada** — la norepinefrina por la puerta 1 | sí (`start`, 10,0 mcg/min) | sí (el motor la ejecuta) | **0 cantidades**, con su hueco declarado |
| **se mueve sin que exista la orden** — la hemostasia endoscópica por la puerta 1 | **no existe la orden** | el motor la realiza por su **propio reloj** | **9 cantidades** (57 m) · 8 (72 f) |

De la segunda fila: `endoscopy` y `procedure` **no están** en el vocabulario de acciones del motor
(`family_parser.NEW_TREATMENT_ACTIONS`). El residente pide `consult gastroenterology`; `family_engine` fija
`family_state['endoscopy_at']` cuando la interconsulta ha tenido tiempo y la presión y la hemoglobina lo permiten; y
el adaptador **registrado** construye `EndoscopicHemostasis` a partir de ese campo. La sonda de la matriz no lo ve
porque le pasa `state=None`, que es lo que explica la diferencia entre «4 de 6» y «5 de 6» (§6).

**Consecuencia:** una orden puede estar **solicitada** y no mover nada, y una cantidad del núcleo puede moverse sin
que exista la **orden**. Contar las tres capas juntas da una cifra falsa aunque pase verde.

### Un hallazgo clínico que cae de este control

La presión **comprada con vasoconstricción** y la presión **recuperada al detener el sangrado** llegan al mismo
número de presión por caminos opuestos, y el núcleo las distingue:

| | `sbp` | `map` | `crt_s` | `lactate` |
|---|---:|---:|---:|---:|
| norepinefrina a 10 mcg/min | +13,64 | +10,13 | **+0,27** (empeora) | **+0,036** (sube) |
| hemostasia endoscópica | +12,16 | +9,03 | **−0,55** (mejora) | **−0,027** (baja) |

Es la misma dirección que `TD-350` ya había medido en otra familia, y es la razón por la que el **signo** del relleno
capilar hay que protegerlo: dos presiones iguales no son el mismo paciente.

---

## 4. La compuerta: ya no la cierra ninguna condición, y ninguna era una magnitud

Se le pregunta a `runtime_authority.gate` con el entorno que nombra **las dos** instantáneas, de modo que juzgue por
la concesión de norepinefrina y no por la de presión. El diccionario es local y `os.environ` no se toca.

*[2027-01-01, `TD-2754`: esta sección decía que la compuerta fallaba por **una** condición, `phase2_digest`, y citaba
su motivo palabra por palabra. Era cierto mientras el núcleo común activo fuera `CANDIDATE`. La **certificación
técnica** de la Enmienda 8 (2027-01-01, corrida `53053992665` sobre el candidato `27cb445e`) cerró esa condición, así
que la tabla se vuelve a medir. Lo demás de este documento **no se tocó**: las dos cuentas del §7 siguen en 4 / 6 y
5 / 6, medidas de nuevo, y ninguna cifra clínica cambió.]*

| | hoy | con el linaje leído como `CANDIDATE` |
|---|---|---|
| concedida | **sí**, con el entorno de desarrollo que el arnés construye | no |
| condiciones que fallan, de **diez** | **0** | **1**: `phase2_digest` |
| motivo, palabra por palabra | — | «the live common core PHASE2_AMENDMENT_8 is not a certified member of the core lineage: CANDIDATE (active_core_certified)» |

**Que la compuerta conceda aquí no enciende nada.** El entorno es un diccionario local que se pasa como argumento;
`os.environ` no se toca y ninguna bandera queda encendida (`test_g3`), la concesión sigue fuera de
`runtime_authority.SUPPORTED_ACTIONS` (`test_g2`), `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y **ningún
adaptador registrado declara el lector del tono**, que es lo que de verdad mantiene la sexta intervención fuera de la
cuenta por la puerta registrada.

Concesión viva: `GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12`. La concesión **lleva** la clase de acción
`norepinephrine`; **no** está en `runtime_authority.SUPPORTED_ACTIONS` y esta línea no cambió ninguna de las dos.

### ¿Cerrar la conexión exigiría **elegir una magnitud**? Medido: no

La instantánea ratificada `COMMON_TONE_DEVELOPMENT_SNAPSHOT_V1` (`FD-TONE-RATIFY-01` a `-09`, 2026-11-18) y el
testigo `CENTER_REFERENCE` del núcleo llevan los **mismos cuatro números**, campo por campo:

| campo | instantánea | testigo | ¿el mismo? |
|---|---:|---:|:-:|
| `tone_gain` | 0,6 | 0,6 | sí |
| `half_effect_rate_mcg_min` | 10,0 | 10,0 | sí |
| `onset_tau_min` | 1,5 | 1,5 | sí |
| `offset_tau_min` | 2,5 | 2,5 | sí |

Por eso `TD-910` nombra **de más** entre lo que le falta. Dice que cerrarlo exige «una **decisión docente** sobre qué
testigo de la región se declara»; medido, ese número **ya está ratificado** y la instantánea lo fija, de modo que
declarar el lector con la instantánea **no elige ninguna magnitud**: la lee de un registro. Lo que sigue faltando son
otras dos cosas, y ninguna es un número:

1. ~~**el linaje**: que el núcleo común vivo sea un miembro **CERTIFICADO**.~~ **Resuelto el 2027-01-01**
   (`TD-2754`): `PHASE2_AMENDMENT_8` quedó **certificada técnicamente** y `runtime_tone_support.availability()`
   devuelve `None`, o sea que el lector del tono ya puede correr. Certificar es **técnico**: no valida la fisiología
   clínicamente, no valida nada educativamente, no aprueba ninguna magnitud y no amplía ninguna autoridad;
2. **el alcance de la ratificación**, que es una decisión **docente** y no técnica: la instantánea se ratificó para la
   **autoridad viva de desarrollo** sobre **dos** casos y en el entorno de desarrollo. Declararla en el adaptador
   **registrado** la extendería a la sombra propia de **todos** los encuentros de la familia y a los **registros
   certificados**, que es un alcance distinto del que se ratificó. **No se tomó.** Residuo: `TD-1753`.

**Por eso la conexión no se completa hoy por la puerta registrada, y la respuesta correcta es decirlo con la cifra en
vez de maquillar el denominador.** *[2027-01-01: de las dos cosas que faltaban queda **una**, y es la docente. La
cifra **no se movió** por certificar: sigue siendo 5 / 6 por el mecanismo, porque lo que la retiene es el alcance de
la ratificación y no el estado del linaje.]*

---

## 5. Hallazgo material: las dos lecturas de la capa 2 difieren en una forma alcanzable

Sobre la secuencia `start 10 mcg/min` (minuto 10) y `continue norepinephrine` (minuto 20):

| | el espejo (`runtime_tone_support`) | la autoridad (`runtime_ne_authority`) |
|---|---|---|
| la segunda orden | **llevada**, `IDEMPOTENT_NO_CHANGE` (la infusión sigue a 10) | **rechazada**, `NE_CONTINUATION_WITHOUT_AN_EXPLICIT_RATE` |
| huecos declarados | 0 | 1 problema; la sesión no se lleva |
| historia de tasa | `norepinephrine_rate_history` | `[[10, 10.0]]` |

El mapeo del espejo lee **cuatro** operaciones (`start`, `adjust`, `continue`, `stop`, P3-431 / `FD-TITRATE`); la
autoridad hace cumplir las **cinco formas ratificadas** por `FD-NR-01`, todas con tasa absoluta explícita. Las dos
respuestas son **seguras** y **no son la misma**, y la forma **es alcanzable**: `continue norepinephrine` es un texto
que el lector congelado entrega como acción de norepinefrina (§2, capa 1).

Cuál de las dos lecturas se alinea con la otra es una **decisión** —estrechar el espejo cambia el contrato del espejo
compartido; ensanchar la autoridad amplía la semántica ratificada— y **no se tomó**. Deuda: `TD-1752`.

---

## 6. Las cifras, sin forzarlas

| indicador | cifra | qué cuenta | qué deja fuera |
|---|:-:|---|---|
| intervenciones por el **camino de la orden**, adaptador registrado | **4 / 6** | las órdenes que el adaptador registrado construye de un evento espejado: sangre, cristaloide, oxígeno, IBP. Es la cifra de la foto y es correcta de lo que mide | la hemostasia (llega por el reloj del motor) y la norepinefrina (no la representa) |
| intervenciones por el **mecanismo**, adaptador registrado | **5 / 6** | los mecanismos del núcleo que el adaptador registrado construye, venga la causa de una orden o del reloj del motor. Ya publicada en `PHASE14_GI_NOREPINEPHRINE_LAB.md` §5 | la norepinefrina: es **la que falta** |
| la sexta por el **adaptador registrado** | **0 / 1** | si la orden mueve una cantidad del núcleo en la sombra propia de un encuentro | — |
| la sexta por el **adaptador ligado a las instantáneas ratificadas** | **1 / 1** | si la orden mueve una cantidad del núcleo por la puerta que `FD-AUTHNE` puso en la autoridad viva | sólo en un proceso que nombre las dos instantáneas y supere las diez condiciones: **hoy falla una**, la del linaje |

**Las cuatro miden cosas distintas y ninguna sustituye a otra.** Juntarlas en un solo «X de 6» es lo que produjo la
contradicción aparente.

---

## 6 bis. Por qué la cifra no se puede maquillar: el propio núcleo lo impide

El mandato dice «sin forzar artificialmente estas cifras». La forma barata de forzarla sería mapear la orden en el
adaptador registrado **sin** declarar el lector: la columna diría «sí llega al mecanismo» y nada se movería. Medido,
el núcleo lo rechaza en **dos** sitios:

1. el escritor **no se construye** sin sus tres magnitudes —
   `clinical_core.vascular_support.Norepinephrine` exige la tasa de medio efecto y las dos constantes de tiempo y
   lanza `CoreInvariantError`: «the norepinephrine half-effect rate (mcg/min) is a finite positive number, declared by
   the run (**no value is approved**)»;
2. aunque se le den, la corrida **lanza** — `ProvenanceError` del integrador: «minute 11: intervention:ne-1 changed the
   vasoconstrictor support while its **reader is UNSET** (PHASE2_AMENDMENT_3): **nothing would read it**».

**Representar la orden y declarar el lector son LO MISMO en esta familia.** No existe un mapeo no-op que suba la
cuenta, y por eso la respuesta correcta a «¿se puede completar?» es la de §4 y no una cifra nueva.

---

## 7. Un defecto de medición, reparado en la fuente

La sonda publicada de la matriz entregaba la norepinefrina con `kind = "infusion"` y el fármaco en un campo `drug`.
El espejo pone en `kind` el `type` de la acción que el motor ejecutó (`runtime_shadow`), y ni `infusion` ni ese campo
existen en el vocabulario del motor: el tipo es `norepinephrine` y la tasa viaja en `rate` con sus `units`.

* **La cifra publicada no se movía** y el documento generado es **byte por byte el mismo**: el adaptador registrado no
  mapea ninguna de las dos formas y las dos caen en el mismo hueco declarado;
* **pero la sonda habría dicho «el mecanismo no responde» de cualquier adaptador que SÍ declarara el lector**, porque
  `runtime_tone_support` lee exactamente ese `kind`. Es decir: la sonda estaba midiendo su propia forma, no el
  mecanismo, y el día que la puerta se abriera habría seguido diciendo cero.

Reparado en `ORDER_PROBES` (`TD-1750`). La sonda de la hemostasia prueba `kind = "procedure"`, que **tampoco** existe
en ese vocabulario; **eso no se cambia**, porque ninguna orden de hemostasia existe y el camino de la orden vacío es
la representación correcta (`TD-1751`, `test_gi_source_control_reach::test_b1`).

---

## 8. Lo que no se tocó

`clinical_core/`, el lector (`family_parser.py`), `active_order_context.py`, `family_engine.py`, `clinical_cases.py`,
`cognitive_generator.py`, `validation/`, los baselines, **las concesiones y las instantáneas**, `runtime_authority.py`,
`perfusion_view/grant.py`, `runtime_shadow_families.ADAPTERS` y todos los registros sellados de `docs/revision/`.
`docs/PHASE14_FOTO_ANTES_GI.json` se lee y no se edita. Sin titulación automática por PAM, sin objetivo de presión,
sin lazo cerrado, sin dosis por peso, sin otro vasopresor, sin recalibrar el tono ni el acoplamiento con la bomba,
sin fisiología nueva, sin ampliar ninguna autoridad y sin validación clínica ni educativa. Ningún residente ve nada de
esto y nada de esto entra en la puntuación.
