# El paciente respiratorio completo: el aferente de distress y el agotamiento

**Decisión que lo autoriza:** punto 4 del mandato del 2026-12-29 — «El objetivo es representar pacientes
respiratorios completos, no simplemente modificar su frecuencia respiratoria o saturación.» `TD-605`, `TD-606`,
`FD-RESP-05`.

**Nada de aquí está aprobado, elegido ni validado.** Todo son candidatos reversibles, aplicados sobre copias.
No se editó `clinical_core/`, no se abrió ninguna enmienda del linaje, no se alteró el candidato en certificación
(`13059bf`), no se tocó el lector, ni `validation/`, ni los baselines, ni las concesiones, ni las instantáneas, ni
ningún registro sellado. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y ninguna pantalla importa nada de esto.

---

## 1. `TD-605` no está cerrada en el sentido que su cierre promete

El encargo pedía comprobarlo midiendo, no suponerlo. Medido:

| lo que se comprueba | resultado |
|---|---|
| `runtime_respiratory_view.respiratory_view()` publica las diez cantidades | **sí**, si alguien le entrega una `Respiration` |
| `clinical_core.derived.Derived.to_dict()` lleva `paco2` | **no** (16 claves, y ninguna es la PaCO2 ni el pH) |
| módulos que importan la capa | **6, y los seis son código de prueba** |

La cantidad es calculable y la función de capa existe. **Lo que no existe es el camino desde un paciente hasta un
observable publicado**: ninguna pantalla, ningún adaptador y ningún módulo de producción construye la
`Respiration` ni llama a la vista. El propio `test_respiratory_work_connection.test_c1` lo afirma y sigue verde:
«si el derivado publica la PaCO2, este hueco se cerró y hay que rehacer la medición». No se cerró.

## 2. El hallazgo material: la PaCO2 publicada está equivocada por el factor exacto del impulso que falta

Esto es lo que más pesa de todo el encargo, y cambia la lectura de dos documentos ya publicados.

La eficiencia mecánica de llegada del asma **se construyó** para reproducir la PaCO2 autorizada **a la frecuencia
autorizada**: `clinical_core.asthma_reference` declara `E = PaCO2_reference × demand × intrinsic RR / (PaCO2 ×
RR)`. El núcleo, en cambio, **expresa otra frecuencia**, porque el impulso respiratorio del asma vale cero. Así
que publica la PaCO2 escalada por el cociente de las dos frecuencias:

| caso | PaCO2 que el banco declara | RR que declara | RR que el núcleo expresa | PaCO2 que el núcleo publica | error |
|---|---:|---:|---:|---:|---:|
| `asthma_49m` | **51,0** | 30,0 | **16,00** | **95,62** | **+44,62 mmHg** |
| `asthma_24f` | **31,0** | 34,0 | **21,65** | **48,69** | **+17,69 mmHg** |

Y los dos cocientes son **el mismo número**, comprobado a nueve decimales: 95,625 / 51,0 = 30 / 16 = **1,875**.

Tres consecuencias, y ninguna es cosmética:

1. **`docs/PHASE7_RESPIRATORY_WORK.md` interpretó un artefacto como fisiología.** Dice que «una PaCO2 de 105,7
   mmHg en un asma severa es insuficiencia respiratoria hipercápnica, que es exactamente lo que un asma severa
   produce» y concluye «la física es clínicamente coherente». La física interna lo es; **el paciente no es el
   paciente autorizado**. El `+10,07 mmHg` del trabajo respiratorio se midió sobre una PaCO2 de partida que sobra
   en 44 mmHg.
2. **En el caso compensado el signo clínico está invertido.** El banco declara `asthma_24f` **hipocápnica** (31
   mmHg: el asmático que hiperventila, la presentación de libro del asma aguda grave compensada) y el núcleo la
   publica **hipercápnica en los sesenta y un minutos**, de 48,69 a 59,65. No es un error de magnitud: es el
   paciente contrario.
3. **El caso severo llega sin ningún impulso respiratorio.** Carga ácida **0,0000**, impulso hipoxémico UNSET,
   distress 0: un asma que amenaza la vida respirando a su frecuencia intrínseca de 16 /min. El hueco de llegada
   es de **−14,00 /min** en la frecuencia y de **−52 bpm** en el pulso.

### 2bis. Y la taquipnea que «se cansa» era lavado de ácido

`docs/PHASE7_RESPIRATORY_PUBLICATION.md` lee la caída de la frecuencia de `asthma_24f` (21,65 → 19,59) como «el
paciente se cansa, su frecuencia baja y su CO2 sube — es el patrón del asma que progresa al fracaso ventilatorio».

Medido **con y sin el escritor de la enfermedad**, el curso de la frecuencia y el de la carga ácida son
**idénticos** (21,646451 → 19,560819 y 3,2 → 1,920696 en los dos). La obstrucción no interviene. La frecuencia
cae porque `acid_burden_after_minute` lava la carga de llegada con aclaramiento de primer orden y **sin término de
producción**. El núcleo **no tiene ningún mecanismo de fatiga**, que es justamente lo que el punto 3 del encargo
pide construir.

---

## 3. El análisis dimensional, que corrige el documento publicado

`docs/PHASE7_DISTRESS_GAIN.md` §2 declara las dos ganancias del distress **«adimensional[es]»**. Contra las
cadenas de procedencia del propio núcleo:

| lector | lo publicado | lo medido | veredicto |
|---|---|---|---|
| `distress_to_respiratory_drive_gain` | adimensional | **(respiraciones/min) / (unidad de distress)** | **FALSO** |
| `distress_to_sympathetic_gain` | adimensional | (unidad de impulso simpático) / (unidad de distress) | adimensional **por accidente** |

Lo primero se cita del núcleo, no de la memoria: `clinical_core.derived.PARAMETERS` dice «respiratory drive
(**breaths/min-equivalent**) per unit of the common respiratory distress», y `rate_from_drive` forma el exponente
`exp(-drive / S)` con `S = rr_drive_saturation` en respiraciones/min — un exponente no lleva unidad, de modo que
impulso y saturación comparten unidad **por construcción**. Lo segundo es adimensional sólo porque el aferente
*tampoco* tiene unidad declarada, no porque la ganancia no transporte dimensión.

**La consecuencia es de identificabilidad, y es la que importa.** El aferente no tiene escala («0 none, no upper
bound»), así que **sólo el producto ganancia × distress es identificable**: duplicar la ganancia y partir el
aferente a la mitad da *exactamente* el mismo paciente. Está medido a nueve decimales con ganancias 12,5, 25 y 50
(`test_c3`). Elegir una ganancia sin fijar antes la escala del aferente no es elegir una constante de más: es
elegir **una constante que no significa nada por separado**.

### Por qué la literatura no puede fijar la ganancia

- Las escalas de disnea se correlacionan con la ventilación de forma aproximadamente lineal, pero la **pendiente
  Borg/V̇E tiene un coeficiente de variación intrasujeto del 20,2 %** entre ensayos, con gran variación
  intersujeto (r² medio 0,75 contra V̇E en sanos).
- **Ninguna** de las fuentes recuperadas da una pendiente en unidades Borg por L/min, que es lo que haría falta.
- Es decir: **la ganancia varía más entre personas que la cantidad que debería predecir**. La literatura fija su
  **orden de magnitud** y su **signo**; nunca su valor. Un número único presentado como «el de la literatura»
  sería una magnitud arbitraria con una cita encima.

### Acceso a las fuentes, dicho con el host exacto

La política de red de esta sesión rechaza con **HTTP 403** todos los repositorios primarios necesarios:
`pmc.ncbi.nlm.nih.gov`, `pubmed.ncbi.nlm.nih.gov`, `www.ncbi.nlm.nih.gov`, `journals.physiology.org`,
`www.atsjournals.org`, `publications.ersnet.org`, `erj.ersjournals.com`, `link.springer.com` y `www.nejm.org`.
Lo que sí se pudo leer son **resúmenes de buscador**, que identifican los trabajos (título, autores, año, PubMed
ID) pero **no permiten verificar una cita textual contra su fuente**. Por eso toda cita de este expediente va
marcada «CITA NO VERIFICADA EN SU FUENTE PRIMARIA», y **ninguna magnitud se apoya en una cifra no comprobada**.

---

## 4. Los candidatos del distress, medidos sobre pacientes completos

Seis candidatos, cada uno con su fundamento separado en **evidencia publicada / inferencia / decisión de
modelado**, su dimensión y su incertidumbre. **Ninguno aprobado.** Medido sobre los seis observables, 61 minutos:

### `asthma_49m` — el banco declara RR 30, PaCO2 51, SpO2 89, FC 132, consciencia 1

| candidato | magnitudes nuevas | RR | PaCO2 min 0 → 60 | pH | FC | SpO2 |
|---|---|---:|---:|---:|---:|---:|
| **C0** sin distress (control) | — | 16,00 | 95,62 → 105,87 | 7,026 → 6,982 | 80,0 | 89,0 |
| **C1** consistencia de llegada | **ninguna** | **30,00** | **51,00** → 56,46 | 7,299 → 7,255 | 80,0 | 89,0 |
| **C2** C1 + simpático por identidad | **ninguna** | **30,00** | **51,00** → 56,46 | 7,299 → 7,255 | **100,2** | 89,0 |
| **C3** aferente de la carga (1 − E) | ninguna | 27,03 | 56,61 → 62,68 | 7,254 → 7,210 | 94,4 | 89,0 |
| **C4** ganancia unitaria | `gain = 1.0` | 16,57 | 92,31 → 102,19 | 7,041 → 6,997 | 94,4 | 89,0 |
| **C5** ganancia del ácido por analogía | ninguna | 17,14 | 89,28 → 98,84 | 7,056 → 7,012 | 94,4 | 89,0 |

### `asthma_24f` — el banco declara RR 34, PaCO2 31, SpO2 90, FC 126, consciencia 0

| candidato | RR | PaCO2 min 0 → 60 | pH | FC |
|---|---:|---:|---:|---:|
| **C0** | 21,65 → 19,56 | 48,69 → 59,65 | 7,253 → 7,191 | 80,0 |
| **C1** | **34,00** → 33,25 | **31,00** → 35,10 | 7,450 → 7,422 | 80,0 |
| **C2** | **34,00** → 33,25 | **31,00** → 35,10 | 7,450 → 7,422 | **104,8** |
| **C3** | 27,93 → 26,52 | 37,73 → 43,99 | 7,364 → 7,323 | 89,8 |

### Lo que la medición dice de cada uno

**C1 / C2 — consistencia de llegada. Ninguna magnitud nueva, y el arribo sale exacto.** La frecuencia expresada es
**30,0000** y **34,0000**, y la PaCO2 **51,0000** y **31,0000**: exactamente la gasometría que el banco autoriza.
No es coincidencia: `E` se construyó para eso, así que en cuanto el núcleo expresa la frecuencia autorizada la
PaCO2 sale bien **por construcción**. La escala del aferente se **deriva** de la condición de consistencia de
llegada, igual que el núcleo ya deriva `E` (`LATENT_ARRIVAL_STATE`, `FAMILY_CANDIDATE`), y la ganancia se **lee**
de `rr_drive_saturation`. **Cero constantes elegidas.**

> **La tensión con una convención del propio proyecto es real y no se disimula.**
> `clinical_core.derived.arrival_drive` declara «Nothing is solved to match the authored HR», mientras
> `asthma_reference` **sí** deriva `E` de la PaCO2 y la RR autorizadas. El proyecto no puede sostener las dos a la
> vez: o la frecuencia de llegada es un ancla de estado latente (y entonces derivar de ella es legítimo, y es lo
> que hace C1), o es una predicción a comprobar (y entonces `E` tampoco debería derivarse de ella). **Es una
> decisión docente, y está abierta.**

> **Y «ninguna magnitud nueva» no quiere decir «sobre magnitudes aprobadas».** `rr_drive_saturation` está marcada
> `provisional` en `clinical_core.derived.PARAMETERS`. C1 **no añade** ningún número —eso es todo lo que afirma— y
> **hereda entera** la provisionalidad de aquél. Lo mismo vale para el ancla del agotamiento (§6.4). Y la única
> constante `adopted` que interviene en C2, los 25 bpm por unidad de impulso, tiene en el propio registro del
> núcleo esta procedencia: «family_engine._surface: hr + (circulation − 1) × 25», es decir que **se leyó del motor
> heredado**. Nada de esto calibra contra el heredado, pero la constante en la que C2 se apoya sí salió de ahí, y se
> declara en vez de presentarse como independiente.

**C2 cubre la taquicardia sólo en parte, y no se disimula:** lleva la FC a **100,2** y **104,8** contra 132 y 126
declaradas, o sea el **38,9 %** y el **53,9 %** del hueco. Que `rr_drive_saturation` y `hr_per_sympathetic_drive`
valgan los dos 25 es **numerología, no fisiología**: sus unidades son distintas y la coincidencia no justifica
nada.

**C3 rompe una ortogonalidad a propósito.** Leer el aferente de la carga mecánica (`d = 1 − E`) ata el distress a
un mecanismo en vez de a un observable, que es más satisfactorio, y tiene respaldo en Campbell y Howell: la disnea
como desajuste entre la orden motora y el resultado mecánico. Pero rompe una propiedad que P2T-1 congeló como
prueba («mechanics / distress orthogonality»), y además **no reproduce el arribo**: deja la PaCO2 del caso severo
en 56,61 contra 51,0. La forma `1 − E` es decisión de modelado: Campbell liga la disnea a la desproporción, no a
esa fórmula.

**C4 y C5 quedan descartados por medición.** Mueven la frecuencia menos de dos respiraciones por minuto
(cubren el 4,1 % y el 8,1 % del hueco en el caso severo). No son candidatos: son el contraste que demuestra que la
ganancia está **tres órdenes de magnitud** por encima de «1».

---

## 5. Lo que sigue inerte, y por qué

**En los seis candidatos, la saturación y la consciencia no se mueven ni una décima.** La causa está medida y son
dos cadenas apagadas en el perfil del asma:

- `hypoventilation_oxygenation_transmission_fraction` = **None**: una PaCO2 de 105 mmHg no tiene ninguna
  consecuencia sobre la saturación;
- `hypoxaemic_drive_mapping` = **None**: una saturación de 89 no produce ningún impulso respiratorio.

**Y la primera no se traslada.** La región de la transmisión está clasificada `CONDITIONAL_DEVELOPMENT_REGION`: su
borde se midió con la profundización del **opioide** a una tasa sintética comprometida y «is valid only there».
Encenderla en el asma usaría la región **fuera de la condición bajo la que se midió**, así que **no se adopta
aquí**. Medir una región propia para el asma es trabajo pendiente, no un interruptor.

---

## 6. El agotamiento respiratorio

El propio núcleo lo pide por su nombre: `asthma_reference.SELECTION_RULE` describe el caso primario como
«life-threatening asthma **with fatigue** and hypercapnia», y `clinical_core.modules.asthma` declara que «fatigue
memory is not authorized». **El paciente autorizado tiene fatiga y el modelo no la tiene.**

### 6.1 Tres piezas, y sólo la tercera es una magnitud nueva

1. **el ÍNDICE de carga** — `L = (RR / intrínseca) / eficiencia`. Adimensional, referencia **1 exacto** (el estado
   con frecuencia intrínseca y eficiencia 1, que es el `STRUCTURAL_REFERENCE` del núcleo). **Ninguna magnitud.**
   Es el análogo estructural del índice tensión-tiempo del diafragma, `TTdi = (Pdi/Pdimax) × (Ti/Ttot)`;
2. **el UMBRAL** — la carga de llegada **del propio paciente**, `L(0)`. Se **lee** del caso. Fundamento declarado:
   el caso está escrito como un paciente que llega compensando, así que por construcción sostiene su carga de
   llegada; sólo la carga que **todavía no ha demostrado sostener** produce agotamiento. Es la misma convención
   con la que el proyecto fijó W4 («lleno» = el arribo del propio caso);
3. **la VELOCIDAD** — `per_excess_load_min`, en min⁻¹ por unidad de carga en exceso. **La única magnitud nueva, y
   no está elegida.**

El escritor usa `MechanicsChange`, porque la primera fase de la fatiga del fuelle **es** respiración rápida y
superficial: el volumen corriente cae, la fracción de espacio muerto sube y la ventilación alveolar efectiva baja
aunque la frecuencia no — que es exactamente lo que `alveolar_ventilation` llama eficiencia. **No hace falta canal
nuevo ni editar el núcleo.** No es confusión con la obstrucción: cada cambio **nombra su `Source`**, y medido, las
dos procedencias quedan separadas (`test_g10`: dos fuentes distintas sobre la misma coordenada).

### 6.2 El umbral publicado NO se traslada, y se dice

Bellemare y Grassino (1982) fijan el TTdi crítico en ≈ **0,15**, con el patrón sostenible **más de 45 minutos**
por debajo, y el tiempo hasta la falla cayendo de forma hiperbólica por encima. **El 0,15 no es trasladable**: el
núcleo no tiene `Pdimax`, así que `L` no es el TTdi y su umbral no es 0,15. Lo que se traslada es la
**estructura** (hay un umbral; por encima el tiempo hasta la falla es finito) y el **orden temporal** (decenas de
minutos). Y el propio ancla viene con su objeción publicada: una crítica de 1986 sostiene que aplicar el índice a
humanos en respiración espontánea es cuestionable.

### 6.3 La primera forma del índice divergió, y el descarte se publica

La primera construcción usó el exceso **absoluto** `X = L − L*`. **No está acotada**: cuando la eficiencia baja,
`L` crece sin cota, la pérdida por minuto crece con su propio efecto y el núcleo acaba refusando el factor. Medido:
el testigo central y el alto **fallan en 6 de 12 combinaciones**, nunca el bajo, y los 6 que no fallan con esos
testigos son justamente aquéllos en los que el agotamiento ni siquiera engancha — o sea que la forma absoluta
**falla siempre que actúa** (ejemplo: factor −20,14 en el minuto 39, con carga en exceso 783).

Eso **no es la espiral de fatiga**: es una divergencia matemática de la forma elegida. La forma **acotada**
`X = 1 − L*/L` —la fracción de la carga actual que el paciente no ha demostrado sostener— vive en [0, 1), de modo
que la pérdida por minuto nunca pasa de la propia velocidad, y **comparte forma con el TTdi, que también es un
cociente a un máximo**. No añade magnitud: es la misma `L` y el mismo umbral, escritos como cociente en vez de como
resta. Con ella **ningún testigo se refusa**.

### 6.4 La banda de testigos se re-deriva de su regla, no se teclea

`WITNESSES = {LOW: 0,0105, CENTER_REFERENCE: 0,0315, HIGH: 0,0946}`, y `witness_problems()` las vuelve a derivar
por bisección desde la regla y comprueba que coinciden, de modo que un número tecleado se cae solo.

La regla, entera:

- el **orden temporal** lo ancla la literatura (decenas de minutos). Fija la **década**, nunca el valor;
- la **escala** se ancla en una magnitud que la propia familia ya declara: `CENTER_REFERENCE` es la velocidad a la
  que, **a los 45 minutos y en el caso primario bajo C1**, el agotamiento quita **tanta eficiencia como la
  obstrucción del asma** en el mismo tiempo (pérdida de 0,030201 cada uno, total 0,060401). Es un **ancla de orden
  de magnitud sobre un número que el proyecto ya tiene**, y se declara como tal: **no identifica la velocidad del
  paciente**, y el ancla misma es un `SYNTHETIC_ONLY` del adaptador, no una magnitud aprobada;
- la **banda** es un escalón de factor 3 a cada lado.

### 6.5 Medido sobre pacientes completos (forma acotada, 61 minutos)

| base | caso | testigo | PaCO2 min 0 → 60 | pH final | eficiencia |
|---|---|---|---:|---:|---:|
| C1 | `asthma_49m` | *ninguno* | 51,00 → 56,46 | 7,255 | 0,4183 → 0,3778 |
| C1 | `asthma_49m` | LOW | 51,00 → 58,64 | 7,238 | 0,4183 → 0,3638 |
| C1 | `asthma_49m` | **CENTER** | 51,00 → **67,33** | **7,179** | 0,4183 → 0,3169 |
| C1 | `asthma_49m` | HIGH | 51,00 → **332,56** | **6,485** | 0,4183 → 0,0641 |
| C1 | `asthma_24f` | CENTER | 31,00 → 40,26 | 7,362 | 0,6072 → 0,4782 |
| C0 | `asthma_24f` | LOW / CENTER | 48,69 → 59,65 (**sin cambio**) | 7,191 | 0,6072 → 0,5485 |

Cuatro lecturas, todas medidas:

1. **El mecanismo hace lo que el encargo pide**: con C1 y el testigo central, la PaCO2 del caso severo sube de 51 a
   **67,33** en una hora con la frecuencia clavada en 30 — una taquipnea que ya no basta. **Eso es el fracaso
   ventilatorio**, y aparece sin elegir ningún corte de PaCO2.
2. **La banda no es simétrica en significado.** `HIGH` lleva la PaCO2 a **332,56 mmHg** y el pH a **6,49**: eso no es
   un paciente. **El tercio superior queda excluido por implausibilidad clínica sin necesidad de revisión
   docente.** `LOW` apenas se distingue de la obstrucción sola. Decirlo importa más que los tres decimales.
3. **Los dos mecanismos son concurrentes y dependientes, no aditivos.** En el caso compensado **sin** el candidato
   de distress, los tres testigos dan **exactamente el mismo paciente** que no poner ninguno: la frecuencia cae
   (por el lavado del ácido) más deprisa de lo que cae la eficiencia, el índice nunca supera su umbral y el
   agotamiento **ni siquiera engancha**. Sin impulso respiratorio **no hay agotamiento posible**.
4. **La compensación se consume y no llega a cero.** En `asthma_24f` bajo C1 + CENTER el margen
   (`ventilación − eficiencia`) cae de **0,6831 a 0,5154** pero **nunca toca cero**, y la PaCO2 ya sube desde el
   **minuto 1**. El patrón clásico —el margen se agota *y entonces* empieza el fracaso— **sigue sin aparecer**, lo
   mismo que ya había medido `docs/PHASE7_RESPIRATORY_EXHAUSTION.md`.
5. **Y un efecto secundario que no se buscaba: el candidato de distress le devuelve al caso severo su
   compensación.** Bajo C0 el margen de `asthma_49m` es **0,0000 exacto** —llega sin nada que dar, con la
   frecuencia pegada a la intrínseca—; bajo C1 arranca en **0,3660** y se consume hasta 0,2772 con el testigo
   central. Un asma que amenaza la vida **debe** llegar compensando y agotarse después; es el candidato de
   distress, y no el del agotamiento, el que hace posible esa historia.

### 6.6 Lo que el agotamiento NO implementa, declarado

- **la bradipnea terminal** (fase 2): pediría `aux.central_availability`, que es el canal de la depresión
  **central** (el del opioide), y usarlo para una falla periférica confundiría dos mecanismos distintos;
- **la recuperación tras el tratamiento**: exigiría una constante de tiempo de recuperación que no se inventa. Un
  paciente tratado **no se des-agota**;
- el acoplamiento agotamiento ↔ consciencia: `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta;
- broncodilatador y esteroide: siguen declarados diferidos aguas arriba.

Y una barrera deliberada: **el escritor no está registrado** (`@register` ausente), de modo que no se puede
reconstruir desde una especificación y **no puede entrar por descuido en una repetición ni en una trayectoria
almacenada**. Es una barrera, no un olvido, y está comprobada.

---

## 7. Decisiones clínicas abiertas

Cada una queda además asentada como deuda técnica: `TD-630` (la publicación de la PaCO2), `TD-631` (el artefacto de
la PaCO2 y las dos lecturas que lo tomaron por fisiología), `TD-632` (ancla o predicción), `TD-633` (la transmisión
del asma) y `TD-634` (la velocidad del agotamiento).

| id | la pregunta exacta | alternativas medidas | recomendación |
|---|---|---|---|
| **R-D1** | ¿La frecuencia respiratoria de llegada es un **ancla de estado latente** (y derivar de ella es legítimo) o una **predicción a comprobar**? | C1 la trata como ancla y reproduce el arribo exacto sin magnitud nueva; C3 la trata como predicción y deja la PaCO2 en 56,61 contra 51,0 | **Ancla.** El proyecto ya deriva `E` de ella, así que tratarla como predicción obligaría a rehacer `E`. Pero hay que **decidirlo**, no heredarlo por omisión: hoy el repositorio sostiene las dos cosas a la vez |
| **R-D2** | ¿Qué escala tiene `aux.respiratory_distress`? | sin escala, sólo el producto es identificable (medido a 9 decimales) | **Fijar la escala primero**, y sólo después hablar de ganancias. Mientras no se fije, los dos números son uno solo y ninguna cita los separa |
| **R-D3** | ¿Se concede `distress_to_respiratory_drive_gain`, y con qué valor? | C1/C2 = `rr_drive_saturation` (sin magnitud nueva); C4 = 1,0 y C5 = 2,0, **descartados por medición** | **C1 como candidato a revisión docente**, no a aprobación. Es el único que no introduce ninguna constante y el único que reproduce el arribo autorizado |
| **R-D4** | ¿Se concede `distress_to_sympathetic_gain`? | C2 por identidad: cubre 38,9 % y 53,9 % del hueco de FC | **No todavía.** Cubre menos de la mitad y su fundamento es una convención; la taquicardia del asma probablemente necesita también el β-agonista, que no tiene escritor |
| **R-D5** | ¿Se abre una región propia de transmisión hipoventilación → oxigenación **para el asma**? | hoy UNSET; la región existente es `CONDITIONAL` a la tasa del opioide y **no se traslada** | **Sí, y es prioritario**: sin ella la saturación de un asma que retiene CO2 no se mueve, y la saturación es de lo poco que la aplicación ya muestra. Medir la región, no reutilizar la ajena |
| **R-D6** | ¿Qué velocidad de agotamiento? | banda `{0,0105 · 0,0315 · 0,0946}`, re-derivada de su regla; `HIGH` **excluido por implausibilidad medida** | **Ninguna todavía.** Recomendación acotada: descartar el tercio superior ya, y revisar `LOW`–`CENTER` sobre trayectorias clínicas, nunca pidiendo la cifra suelta |
| **R-D7** | ¿Se corrigen los dos documentos publicados que leyeron el artefacto como fisiología? | el error es de interpretación, no de cifra: las cifras de aquellos documentos **se reproducen** | **Anotar en su sitio, sin reescribir**, como el proyecto ya hace: las cifras son correctas y su **lectura clínica** no |
| **R-D8** | ¿`TD-605` se declara reabierta? | medido: el derivado no lleva la PaCO2 y sólo código de prueba importa la capa | **Reabrirla o reformularla.** Lo cerrado es «existe una función que publicaría»; lo que falta es el camino hasta una pantalla, que es una decisión de qué observa el simulador |

## 8. Fuentes consultadas

Todas por **resumen de buscador**: los repositorios primarios están bloqueados con HTTP 403 (§3). Ninguna cita de
este expediente está verificada contra su fuente primaria, y ninguna magnitud se apoya en una cifra no comprobada.

- Banzett, Lansing y colaboradores, «The affective dimension of laboratory dyspnea: air hunger is more unpleasant
  than work/effort», *Am J Respir Crit Care Med* (2008) — PubMed 18369200.
- Lansing, Gracely y Banzett, revisión sobre las dimensiones de la disnea, *Respir Physiol Neurobiol* (2008).
- Informe del comité de disnea de la ATS (la intensidad del «air hunger» se magnifica por desequilibrios entre
  impulso inspiratorio, activación eferente y retroalimentación aferente).
- Campbell y Howell (1963), desajuste eferente-aferente; McConnell y Romer (2004), revisión de la neurofisiología.
- Bellemare y Grassino (1982), *J Appl Physiol*, TTdi crítico ≈ 0,15 y tiempo hasta la falla
  (doi 10.1152/jappl.1982.53.5.1190); y la crítica de 1986 sobre su aplicación a la respiración espontánea.
- Reproducibilidad de la pendiente Borg/V̇E en EPOC (CV intrasujeto 20,2 %) y comparación escala analógica
  visual / Borg en sanos (r² medio 0,75).
