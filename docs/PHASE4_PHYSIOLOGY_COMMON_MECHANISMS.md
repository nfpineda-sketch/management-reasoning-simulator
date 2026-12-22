# Fase 4 · Los siete mecanismos comunes separados, y `F-1` y `F-2` resueltas como un solo problema (2026-12-22)

**Estado: candidatos experimentales y provisionales. Nada validado clínicamente, nada aprobado, nada encendido,
ninguna autoridad ampliada, ninguna concesión ni instantánea tocada, ningún registro sellado modificado.**
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y la Enmienda 5 sigue `CANDIDATE`. Rama `phase-5-mech`, desde
`86ba95f`.

Arneses nuevos, los tres `test_*` y los tres **sólo lectura**: `test_physiology_common_mechanisms_analysis.py` (las
siete cantidades y las mediciones), `test_physiology_common_mechanisms_trajectories.py` (los pacientes) y
`test_physiology_common_mechanisms.py` (**66** pruebas; verdes con la vista previa de certificación, **66 saltadas**
sin ella, por el portón de linaje). `clinical_core/` **no se tocó**: todo vive fuera, por los adaptadores certificados.

Lo que el ciclo anterior midió **no se repite**: la elección de `MECH-D1`, la partición en la reserva, la consciencia
multifactorial y `W4` están en `docs/PHASE4_PHYSIOLOGY_MECHANISM_CHOICES.md` y aquí se **citan**. Los pacientes van
aparte, en `docs/PHASE4_PHYSIOLOGY_COMMON_TRAJECTORIES.md`.

---

## 0 · La respuesta, en siete frases

**Las siete cantidades del encargo se separan y se cuentan, y seis de las siete ya tenían dueño.** La que no lo tiene
en ninguna parte es el **agotamiento de la compensación**, y este ciclo la construye **declarándola lo que es**: una
*escala* sobre un suceso que ya existe, no una coordenada nueva. La matriz de sucesos lo comprueba: «extracción
utilizada» y «agotamiento» son el **mismo** suceso en los **488** minutos en que el agotamiento está definido, con
**0** desacuerdos. Por eso nunca se suman.

**La frase del encargo se convierte en un número.** La lectura publicada de la rampa difusiva pone carga cerebral en
**120** de los **366** minutos en que el paciente tiene la demanda **cubierta** y reserva **de sobra** —el edema
hipertensivo y la embolia de 33 años, 60 minutos cada uno—. Eso es, literalmente, *«utilizar una reserva compensatoria
se traduce automáticamente en deterioro neurológico»*.

**`F-1` se resuelve en su dirección sin inventar ninguna magnitud: la extremidad difusiva AGRAVA y nunca INICIA.** Con
`H2` esos 120 minutos pasan a **0**, y el número publicado **no se tira**: cambia de destino, al **margen difusivo
gastado**, que es consecuencia del canal de extracción —fragilidad ante el insulto siguiente— y nunca llega al cerebro.

**`F-2` no es «declarar la reserva o dejarla neutra»: las dos salidas son EXCLUYENTES, medido.** Con la reserva neutra
de 1,0 el canal de extracción no tiene capacidad y el agotamiento **no está definido**, pero el déficit, la deuda y la
señal aguda están vivos y el canal del tono **sí** mueve la presión (+3,64 mmHg de PAM al minuto 60 con la ganancia de
las otras cinco familias, y el déficit **peor**: 0,201929 contra 0,178141). Con cualquier reserva por encima de
**1,216754** el déficit, la deuda y la señal caen a **cero en los 61 minutos**, y con ellos el canal del tono queda
muerto. **No hay ninguna reserva que deje los dos canales vivos.**

**La regla de composición sigue sin elegir, y ahora por una DEPENDENCIA medida.** La extremidad convectiva **sí** puede
hablar: en **29** de **2700** puntos de sonda declarados, **todos** en una sola corrida y **sólo** bajo una de las tres
reglas de reserva vasodilatadora —la única monótona en shock—, y en **28** de esos 29 la que manda sigue siendo la
difusiva. `CHOSEN_COMPOSITION_RULE` no se puede elegir **antes** que `CHOSEN_RESERVE_RULE`. `TD-340` queda contestada
y reemplazada.

**`W4` avanza protegiendo la separación, y uno de los números que la protege es incómodo.** En el material certificado
el tono sólo pasa del de llegada en **2** de las 10 corridas y la fracción nutritiva no baja de **0,979523**: el
término regional **no añade un solo minuto de déficit**. Sobre los cursos publicados sí se ve la separación —al
llenado alto el vasopresor sube la PAM de 53,73 a 58,61 mientras la perfusión regional cae de 0,8224 a 0,6987—, y allí
el tono sube **porque un fármaco lo escribe**, no porque la fisiología lo pida: la ganancia de déficit a tono de esa
familia vale **0,0**.

**Y aplicándole a `W4` la prohibición del propio encargo, la separación resulta CONDICIONAL.** Con el tono **quieto**
—los tres cursos sin tratar enteros, y los **90** minutos en que el vasopresor ya está asentado— **tres de las cuatro
cantidades son el mismo número escalado por tres constantes**, porque `presión = flujo × tono` y
`perfusión regional = flujo × f(tono)`. La única que se mantiene independiente es la **entrega de oxígeno**. El costo
de distribución existe y se paga **mientras** el tono cambia; después no añade una cantidad nueva. Se declara donde se
usa en vez de taparse con un veredicto de las diez corridas.

---

## 1 · Las siete cantidades, con su unidad y su dueño

| # | cantidad | unidad | dueño hoy en el núcleo |
|---|---|---|---|
| 1 | **demanda metabólica** | índice de VO2 sobre el consumo normal de reposo | `AuxiliaryState.oxygen_demand`, por `derived.oxygen_demand` |
| 2 | **entrega de oxígeno** | índice de DO2 sobre la DO2 normal de reposo | `derived.effective_delivery` sobre `_perfusion(...)[3]` |
| 3 | **extracción utilizada** | índice de extracción (1 = la normal) | `derived.oxygen_balance.required_extraction`, topada en la reserva |
| 4 | **reserva de extracción disponible** | índice de extracción por reclutar | **sin campo**; se deriva de `profile.oxygen_extraction_reserve` menos la utilizada |
| 5 | **agotamiento de la compensación** | fracción adimensional [0, 1] de la capacidad gastada | **`NO_CORE_OWNER`** |
| 6 | **déficit funcional efectivo** | índice de VO2 sin cubrir | `derived.effective_oxygen_deficit` |
| 7 | **carga reversible acumulada** | déficit integrado con aclaramiento | `CoreState.D`, con `debt_clearance_tau_min` |

### 1.1 El censo: qué se mueve siquiera

Sobre las **610** filas de las diez corridas certificadas, cuántos minutos difiere cada cantidad de **su propia
referencia** (la demanda, de la basal del caso; la entrega y la extracción, del índice 1; la reserva disponible, de la
capacidad del canal; la carga reversible, de la deuda de arribo):

| cantidad | minutos que se mueve | minutos indefinida |
|---|---|---|
| demanda metabólica | **0** | 0 |
| entrega de oxígeno | 362 | 0 |
| extracción utilizada | 242 | 0 |
| reserva de extracción disponible | 242 | 0 |
| agotamiento de la compensación | 242 | **122** |
| déficit funcional efectivo | 242 | 0 |
| carga reversible acumulada | 238 | 0 |

**La demanda metabólica no se mueve en ningún minuto de ninguna corrida.** No es un defecto de la medición: ninguna de
las diez declara un factor de demanda, así que el numerador de todo lo demás es constante. Lo que significa es que la
primera de las siete **no tiene nada que leer** en este material, y que cualquier mecanismo que dependa de una demanda
que sube —fiebre, trabajo respiratorio, agitación— es fisiología que ninguna familia migrada ejercita.

### 1.2 La matriz de sucesos: que no haya dos lectores de una cosa

Se cruzan las siete dos a dos y se cuenta, minuto a minuto, si **las dos están por encima de su referencia** o
**ninguna lo está**. Una pareja con 0 desacuerdos es la misma cosa contada dos veces.

| pareja | veredicto | evidencia |
|---|---|---|
| **extracción utilizada · agotamiento** | **el mismo suceso** | 488 coincidencias, **0** desacuerdos |
| déficit efectivo · carga reversible | sucesos distintos | 2 desacuerdos (el retardo de un minuto al empezar) |
| agotamiento · déficit efectivo | sucesos distintos | **120** desacuerdos, que son **exactamente** los 120 de la §2 |
| demanda · entrega, demanda · reserva disponible, entrega · reserva disponible | **coincidencia por vacío** | ninguna de las dos es nunca positiva: el acuerdo no significa nada |

**Las tres coincidencias por vacío se declaran y NO se cuentan como hallazgo.** Es el mismo defecto que un ciclo
anterior encontró en los once invariantes de la etapa 3B —contar como aprobada una comprobación que no tenía nada que
leer—, y aquí se evita contándolas aparte.

### 1.3 La séptima cantidad: una escala, no una coordenada

`EXHAUSTION` es la única de las siete sin dueño en ninguna parte del núcleo, y este ciclo la construye como
`(utilizada − 1) / (reserva − 1)`. **No es una coordenada nueva, y eso se mide**: comparte suceso con la extracción
utilizada en los 488 minutos en que está definida, con 0 desacuerdos. Por eso:

* **nunca se le suma** nada: componer el agotamiento con la extracción sería contar lo mismo dos veces;
* **no está definida** donde la capacidad del canal es 0, que son los **122** minutos de las dos hemorragias. Devolver
  un 0 allí sería decir «no ha gastado nada de su margen» de un paciente que **no tiene** margen;
* lo que aporta sobre la extracción utilizada es la **normalización**: 1,1594 de extracción sobre una reserva de 2,5
  es un 10,6 % del margen, y sobre una reserva de 1,25 sería el 64 %. La misma extracción, dos pacientes distintos.

---

## 2 · `F-1`: que compensar no sea deteriorarse

### 2.1 El número que define el problema

Un minuto cuenta como **compensación con margen** cuando el déficit funcional efectivo es **0** —el paciente cubre su
demanda— y queda reserva por reclutar —todavía puede más—. En las diez corridas hay **366**.

| candidato | qué afirma | minutos de compensación con margen en que pone carga | lectura máxima |
|---|---|---|---|
| **`H0`** · la publicada (`K1` del ciclo anterior) | cualquier extracción por encima de la normal cierra el gradiente | **120** | 1,000000 |
| **`H1`** · suelo compensado | la cota normal es la PO2 que daría usar TODA la reserva | 0 | 0,000000 |
| **`H2`** · **la elegida** | la difusiva **agrava** y nunca **inicia** | **0** | 1,000000 |
| **`H3`** · control negativo | gastar el margen **es** la carga | **120** | 1,000000 |

Los 120 son el edema hipertensivo (60) y la embolia de 33 años (60). **Las dos hemorragias aportan 0 a este censo**, y
no porque estén bien: porque con su reserva neutra de 1,0 no tienen **ningún** minuto de compensación con margen.

### 2.2 El fundamento fisiológico de `H2`, escrito

1. **Qué lee la rampa de verdad.** La PO2 al final del capilar, que baja con la extracción que el tejido **realiza**.
   Eso no se discute y no se cambia: es la elección `MECH-D1` del ciclo anterior y sigue en pie.
2. **Por qué eso no es una carga cerebral.** Si el consumo está **cubierto** —y «cubierto» es exactamente
   `effective_oxygen_deficit == 0`, por la definición del propio núcleo— entonces ese gradiente **sí** abasteció al
   tejido. Lo que cayó no es la función: es el **margen**.
3. **Adónde va el margen.** Al **margen difusivo gastado**, que predice **fragilidad** ante el insulto siguiente, no
   deterioro de ahora. Es consecuencia del canal de extracción y **nunca** llega al cerebro.
4. **Qué conserva la difusiva.** Agravar: una vez que el consumo **no** está cubierto, el gradiente de extremo capilar
   dice cuánto peor es ese mismo déficit, y eso es información que el déficit solo no lleva.
5. **Por qué no es circular.** El déficit se calcula de cantidades **convectivas** (demanda contra reserva por entrega)
   y la rampa de una **PO2**. El déficit entra como **condición** y nunca como magnitud, de modo que las dos no se
   suman ni se multiplican. Una coordenada, un conteo.
6. **Qué NO decide.** La **magnitud** de la rampa en el tramo de extracción máxima sigue sin ancla clínica. `H2` no la
   inventa: deja de aplicarla a quien compensa. En el ACS y en la embolia de 61 años, que **sí** tienen déficit desde
   el minuto 0, `H2` sigue leyendo 1,000000 mientras el núcleo los lee en 0 y en 1, y esa discrepancia **sigue
   abierta** (`TD-341`, estrechada).

### 2.3 Por qué `H1` se descarta, y es un descarte estructural

`H1` es la alternativa elegante: mover la cota normal al **suelo que la compensación completa alcanzaría**, de modo
que compensar salga gratis por construcción. **No es representable.** El suelo es
`pao2(SpO2_basal − AV_normal × reserva)`, y con una reserva de 2,5 y una diferencia AV de 25 puntos cae **por debajo**
del límite severo publicado en cuanto la saturación de llegada baja de ~96. La propia función del núcleo falla cerrado
(`the critical capillary PO2 must lie below the patient's baseline one`).

**Medido: no representable en 488 de los 610 minutos, que son 8 de las 10 corridas enteras.** Salvarla exigiría mover
el límite severo, que es **elegir una magnitud**, y aquí no se inventa ninguna.

### 2.4 La sensibilidad: el veredicto no depende del testigo

Se recorren los **nueve** cruces de los dos ejes de la rampa —AV basal 20/25/30 y PO2 capilar crítica 15/20/25— y se
mide **qué candidatos sostienen la invariante** en cada uno. El conjunto es el **mismo en los nueve**: `{H1, H2}`.
`THE_VERDICT_IS_THE_SAME_IN_EVERY_WITNESS_CROSS`, `CHOSEN_WITNESS is None`.

*(Que `H1` aparezca en ese conjunto no lo rescata: sostiene la invariante porque casi siempre no es representable, que
es otra manera de no decir nada.)*

### 2.5 Los controles

| control | qué prueba | resultado |
|---|---|---|
| **interno** · `H0` contra la lectura elegida del ciclo anterior | que la aritmética es la misma y no una variante | idéntica en los **610** minutos de las diez corridas |
| **discriminación** · bajar la glucemia 40 mg/dL en copias locales de prueba | que la sonda no dispara con cualquier perturbación | **0** cambios en los cuatro candidatos, en los 610 minutos |
| **negativo** · `H3` | que la invariante **puede** fallar | la rompe en los mismos 120 minutos |
| **de no edición** · búsqueda textual | que nada ejecutable lee las lecturas | **0** fuentes de `clinical_core/` y **0** módulos no-`test_` las nombran |

---

## 3 · Una coordenada con dos lectores, medida

La «extracción requerida» del **balance de oxígeno** del núcleo y la de la **rampa difusiva** no son el mismo número.

| | |
|---|---|
| minutos medidos | **610** |
| minutos en que difieren | **360** |
| la de la rampa es mayor | 87 |
| la del balance es mayor | 273 |
| **brecha máxima** | **0,148062** (`pulmonary_embolism_61m`) |
| **desacuerdos al cruzar la reserva** | **0** |

**No es un defecto escondido, es una diferencia deliberada mal nombrada.** La rampa divide la saturación **fuera** de
la capacidad convectiva para volver a ponerla en el eje arterial; el balance la deja **dentro** de la entrega. Las dos
cosas son defendibles. Lo que no es defendible es que **se llamen igual**: cualquier lectura futura que cruce las dos
estará comparando dos cantidades con una etiqueta. `TD-380`.

**Y el veredicto de la partición del ciclo anterior sobrevive**: los 0 desacuerdos al cruzar la reserva son lo que hace
que «requerida > reserva» y «déficit efectivo > 0» sigan siendo el mismo suceso. Eso **no se reescribe**.

---

## 4 · La regla de composición: la dependencia que la bloquea

`TD-340` decía que la extremidad convectiva está muda en las diez corridas y que por eso las tres reglas de composición
no se pueden comparar. La pregunta que faltaba era si la mudez es del **material** o de la **regla**.

Se recorren las **tres** reglas de reserva vasodilatadora × los **tres** testigos de la Enmienda 2 × las **diez**
corridas × **tres** estados declarados de cada una (arribo, punto medio, último minuto) × los **diez** puntos de la
sonda de desaturación ya publicada: **2700** puntos.

| | |
|---|---|
| puntos de sonda | **2700** |
| puntos en que la convectiva es positiva | **29** |
| corridas en que habla | **1** (`gi_bleed_57m`) |
| reglas de reserva bajo las que habla | **1** (`EXHAUSTED_BELOW_LIMIT`) |
| disponibilidad cerebral más baja alcanzada | **0,545937** |
| de esos 29, la que manda en `WORST_OF_BOTH` es la difusiva | **28** |
| … es la convectiva | **0** |
| empates | **1** |
| `BOTH_REQUIRED` positiva | **29** |

**La mudez es de la regla, no del material.** `EXHAUSTED_BELOW_LIMIT` es la única de las tres que el propio núcleo
declara monótona en el paciente en shock; las otras dos **suben** la disponibilidad cerebral al desaturar, que es la
no-monotonía que `CONVECTIVE_LIMIT` ya tenía medida y que aquí se **cita**, no se redescubre.

`CHOSEN_COMPOSITION_RULE is None` y `CHOSEN_RESERVE_RULE is None`, y el veredicto es
`THE_COMPOSITION_RULE_CANNOT_BE_CHOSEN_BEFORE_THE_VASODILATORY_RESERVE_RULE`. **Lo que decide la persona docente, en
este orden:** primero, cuánta reserva vasodilatadora queda cuando la presión ya se la ha gastado; sólo después, si el
cerebro sufre cuando falla **cualquiera** de las dos extremidades o cuando fallan **las dos**.

---

## 5 · `F-2`: la reserva de GI y la ganancia de tono, como un solo par

El perfil de la familia con autoridad viva lleva **dos** campos en su neutro, no uno:
`oxygen_extraction_reserve = 1.0` y `deficit_to_tone_gain = 0.0`, contra 2,5 y 0,5 en las otras cinco familias.

### 5.1 La rejilla

Cuatro reservas × dos ganancias, sobre **copias locales de prueba**, en `gi_bleed_57m` (la otra da el mismo cuadro
desde otro arribo):

| reserva | ganancia | canal de extracción | agotamiento definido | minutos con déficit | canal del tono | PAM al minuto 60 | déficit al minuto 60 |
|---|---|---|---|---|---|---|---|
| **1,0** (hoy) | **0,0** (hoy) | **muerto** | **0 / 61** | 60 | **muerto** | 53,91 | 0,178141 |
| 1,0 | 0,5 | **muerto** | **0 / 61** | 60 | **vivo** | **57,55** | **0,201929** |
| 1,25 | 0,0 | vivo | 61 / 61 | **0** | muerto | 53,91 | 0,000000 |
| 1,25 | 0,5 | vivo | 61 / 61 | **0** | **muerto** | 53,91 | 0,000000 |
| 1,5 | 0,0 ó 0,5 | vivo | 61 / 61 | **0** | muerto | 53,91 | 0,000000 |
| 2,5 | 0,0 ó 0,5 | vivo | 61 / 61 | **0** | muerto | 53,91 | 0,000000 |

**Ninguna celda deja los dos canales vivos.** `THE_EXTRACTION_RESERVE_AND_THE_TONE_CHANNEL_CANNOT_BOTH_BE_LIVE_IN_THIS_FAMILY`.

### 5.2 Los dos hallazgos, y los dos materiales

1. **Encender el canal del tono mejora la presión y empeora el déficit.** +3,64 mmHg de PAM y +0,023788 de déficit,
   con la deuda subiendo de 5,2787 a 6,0353. **No es una contradicción**: es el costo declarado del tono, la poscarga,
   que se lleva salida. Es la primera vez que ese intercambio se mide en la familia con autoridad viva.
2. **Darle a esta familia la reserva de las otras cinco apaga tres lectores.** Por encima de **1,216754** —el techo de
   extracción requerida del curso— el déficit, la deuda y la señal aguda caen a **cero en los 61 minutos**, y con la
   señal muere el canal del tono, cualquiera que sea su ganancia. Un paciente con una PAM de 54, un lactato de 4,4 y
   un relleno de 5,7 s quedaría, para el núcleo común, **sin un solo déficit de oxígeno**.

### 5.3 Dónde está la palanca de verdad

Con una reserva `r`, un déficit residual exige una entrega por debajo de `demanda / r`:

| reserva | entrega que haría falta | ¿el curso la alcanza? |
|---|---|---|
| 1,25 | 0,800000 | **no** |
| 1,5 | 0,666667 | **no** |
| 2,5 | **0,400000** | **no** |

El curso no baja de **0,821859**. **La palanca no es la reserva: es la entrega de llegada**, que es exactamente `D0`,
la severidad de llegada que la revisión preliminar de E4 ya propuso desde el otro lado.
`CHOSEN_GI_RESERVE is None`, `CHOSEN_GI_TONE_GAIN is None`, y la elección de este ciclo es de **orden**:
`THE_ARRIVAL_SEVERITY_COMES_BEFORE_THE_EXTRACTION_RESERVE`.

### 5.4 Lo único que SÍ se puede seleccionar ahora, y su costo entero

El encargo permite *«seleccionar mecanismos y magnitudes provisionales para seguir desarrollando»*. La rejilla dice que
**elegir una reserva sería elegir qué lector apagar**, así que no se elige. Lo que sí se puede seleccionar sin apagar
nada y **sin inventar un número** es la otra mitad del par: dejar la reserva donde está y darle a esta familia la
ganancia de déficit a tono que **las otras cinco ya llevan**. `GI_TONE_CHANNEL_DEVELOPMENT_PAIRING_V1_CANDIDATE`,
**provisional**, en copias locales de prueba, **sin cambiar ningún perfil** y sin que nada lo lea.

La consecuencia, al minuto 60 y **entera** —informar sólo la presión sería pedir la magnitud aislada que el encargo
prohíbe—:

| | `gi_bleed_57m` | `gi_bleed_72f` |
|---|---|---|
| **PAM** | 53,91 → **57,55** (**+3,64**) | 61,06 → **65,19** (**+4,12**) |
| **frecuencia cardíaca** | 129,4 → **128,2** (**−1,22**) | 117,5 → **116,2** (**−1,23**) |
| **relleno capilar** | 5,70 → 5,79 s (**+0,10**) | 4,70 → 4,79 s (**+0,10**) |
| **lactato** | 4,452 → 4,458 (**+0,007**) | 3,452 → 3,458 (**+0,007**) |
| **déficit funcional efectivo** | 0,178141 → **0,201929** (**+0,023788**) | igual |
| **carga reversible acumulada** | 5,2787 → **6,0353** (**+0,756659**) | igual |
| nivel de consciencia | **sin cambio** | **sin cambio** |
| agotamiento de la compensación | **sigue indefinido** | **sigue indefinido** |

**Tres cosas que hay que leer juntas.**

1. **Mejora la presión y empeora el déficit.** No es una contradicción: es la poscarga llevándose salida, que es el
   costo que el núcleo ya declara para el tono. La deuda sube un 14 %.
2. **La frecuencia cardíaca BAJA**, 1,2 latidos. Mejor presión es menos empuje barorreflejo, así que el par mueve la
   FC en la dirección **contraria** a la que `C-D1` pide. Si lo que se busca es un cuadro más taquicárdico, este par
   no es el camino. `TD-387`.
3. **No resuelve `F-2`.** El canal de extracción sigue sin capacidad y el agotamiento sigue sin estar definido en los
   61 minutos. Lo que hace es dejar de ser la excepción en **uno** de los dos campos neutros, no en los dos.

---

## 6 · Las cinco familias del encargo

| familia | corrida | cantidades de las siete que ejercita | minutos de compensación con margen |
|---|---|---|---|
| **hemorragia digestiva** | `gi_bleed_57m`, `gi_bleed_72f` | **3** de 7 | **0** |
| **síndrome coronario agudo** | `acs_70f_left_main` | **6** de 7 | 0 |
| **embolia pulmonar** | `pulmonary_embolism_61m`, `…_33f` | **6** de 7 | **61** |
| **intoxicación por opioides** | `opioid_35m`, `opioid_67f` | **0** de 7 | 122 |
| **hipoglucemia** | **ninguna** | — | — |

**Dos cosas que hay que decir sin disimulo.**

* **La hipoglucemia no tiene corrida certificada.** Es `HYPOGLYCEMIA_DEVELOPMENT_FAMILY_V1`, una familia de desarrollo
  con `READ_BY_ANY_REGISTERED_ADAPTER = False`. Va en el paquete **sin tabla** y como **control**: su propia familia
  comprueba que, con la glucemia en 26 mg/dL y el paciente arreactivo, la entrega de oxígeno vale **1,0**, la
  hemoglobina y la saturación no se han movido y el lactato del déficit de oxígeno vale **0,0**. Seis de las siete
  cantidades **no tienen nada que leer** allí, y ése es su aporte: la consciencia no puede colgar sólo del oxígeno.
* **La intoxicación por opioides no ejercita ninguna de las siete.** Entrega 1,0, extracción normal, déficit 0, deuda 0
  en los 61 minutos de las dos corridas, con la pantalla en «Obnubilado». Es el mismo mensaje por otra vía.

---

## 7 · `W4`: la separación protegida, con sus dos lecturas

### 7.1 Sobre el material certificado

| | |
|---|---|
| corridas en que el tono pasa del de llegada | **2** de 10 (ACS y embolia de 61 años) |
| minutos con el tono por encima | **118** |
| fracción nutritiva más baja | **0,979523** |
| minutos con déficit **sólo** regional | **0** |
| minutos con los dos déficits | 242 |
| minutos con déficit **sólo** global | 0 |

**El término regional no añade un solo minuto de déficit** que la lectura global no tenga ya. Con la ganancia central
de redistribución, el costo de distribución del material certificado es de un **2 %**, y las ocho corridas en que el
tono no se mueve no tienen **nada** que leer.

### 7.2 Sobre los cursos publicados

Los cursos con los que `W4` e `Y1` se midieron **sólo se recalculan con la vista previa de certificación puesta**,
porque el soporte de tono exige un núcleo activo **certificado** y el activo de este árbol es `PHASE2_AMENDMENT_5`, que
sigue `CANDIDATE`. Sin la vista previa fallan cerrado, y una prueba lo comprueba en vez de afirmarlo.

Con ella, la separación se ve de verdad. `gi_bleed_57m`, llenado **alto**, minuto 120:

| | sin tratar | con vasopresor |
|---|---|---|
| **presión** (PAM) | 53,73 | **58,61** |
| **flujo sistémico** | 0,8224 | 0,7476 |
| **perfusión regional** | 0,8224 | **0,6987** |
| **entrega de oxígeno** | 0,8107 | 0,7370 |
| entrega **regional** de oxígeno | 0,8107 | **0,6888** |
| déficit global | 0,3109 | 0,3735 |
| déficit **regional** | 0,3109 | **0,4145** |
| relleno capilar | 5,89 s | 6,26 s |

**La presión sube y la entrega regional baja.** Las cuatro cantidades se mueven en direcciones distintas y
`pairs_with_a_constant_ratio_in_every_run` está **vacío**: ninguna pareja es un múltiplo fija de otra en ninguna
corrida. `THE_FOUR_QUANTITIES_STAY_FOUR_AND_NONE_IS_ANOTHER_RE_READ`.

### 7.3 El hallazgo que protege la separación por el otro lado

En esos cursos el perfil del soporte de tono lleva `deficit_to_tone_gain = 0.0`. **El tono no sube porque la
fisiología lo pida: sube porque un fármaco lo escribe.** Sin tratar, el tono se queda en 1,000 en los 120 minutos; con
norepinefrina llega a 1,200. Eso significa que todo el costo de distribución que `W4` mide en esta familia es **costo
de una intervención**, nunca de una compensación espontánea — y que un paciente con el mismo shock y sin vasopresor no
paga ninguno. `IN_THIS_FAMILY_THE_TONE_ONLY_RISES_BECAUSE_A_DRUG_WRITES_IT`.

### 7.4 Y la separación, aplicándole al propio `W4` la prohibición del encargo

La comprobación de la §7.1 —ninguna pareja con cociente constante— se sostiene en las diez corridas **porque el tono se
mueve en dos de ellas**. Aplicando la misma regla al revés, sobre los cursos publicados y **en el tramo en que el tono
ya es constante**:

| curso | tonos distintos | parejas con cociente fijo |
|---|---|---|
| los **tres** sin tratar | **1** (el tono nunca se mueve) | **3**, en todo el curso: `presión/flujo = 65,333`, `presión/regional = 65,333`, `flujo/regional = 1,0` |
| los **tres** con vasopresor | 30 | 0 en todo el curso; **3** en los **90** minutos en que el tono ya está asentado: `presión/flujo = 78,4`, `presión/regional = 83,888`, `flujo/regional = 1,07` |

**La separación es CONDICIONAL, y hay que decirlo donde se usa.** `presión = flujo × tono` y
`perfusión regional = flujo × f(tono)`: con el tono quieto, **tres de las cuatro cantidades son el mismo número
escalado por tres constantes**. La única que se mantiene independiente es la **entrega de oxígeno**, porque lleva
hemoglobina y saturación, que no pasan por el tono.

Esto no invalida `W4` —el costo de distribución existe y se paga **mientras** el tono cambia—, pero sí significa que
las cuatro cantidades sólo llevan información independiente **mientras el tono se mueve**, y que en esta familia el
tono sólo se mueve porque un fármaco lo escribe (§7.3). `THE_SEPARATION_IS_CONDITIONAL`, `TD-386`.

### 7.5 La segunda entrada, otra vez sin valor

`AuxiliaryState.vasodilatory_burden` vale **0,0** en los 610 minutos y `vasodilatory_burden_to_tone_gain` es `None` en
**los seis** perfiles publicados. No se le elige ninguna magnitud: sería fisiología que ninguna familia migrada
ejercita. `THE_COORDINATE_EXISTS_AND_NO_MIGRATED_FAMILY_EXERCISES_IT`, igual que el ciclo anterior, confirmado desde
este lado y **sin duplicar la medición**.

---

## 8 · Las invariantes

**Once invariantes, 0 violaciones**, separadas por clase, porque una de mecanismo común tiene que valer en toda familia
que corra el núcleo y una de enfermedad habla de una sola y **no** se cuenta como aprobada donde no tiene nada que leer.

### 8.1 De mecanismo común (9)

| | qué afirma | con qué se comprueba que puede fallar |
|---|---|---|
| **J1** | utilizar una reserva compensatoria con la demanda cubierta no pone carga cerebral | `H3`, el control negativo, la rompe en 120 minutos |
| **J2** | el agotamiento no está definido donde el canal no tiene capacidad | los 122 minutos de las dos hemorragias |
| **J3** | la extracción utilizada y el agotamiento son el mismo suceso: una escala, no una coordenada | 488 coincidencias, 0 desacuerdos |
| **J4** | el déficit efectivo y la carga reversible **no** son el mismo suceso | 2 desacuerdos medidos |
| **J5** | una cantidad que ningún candidato lee no mueve ningún candidato | la glucemia, −40 mg/dL, 0 cambios en 610 minutos |
| **J6** | el veredicto de `J1` no depende del testigo de la rampa | un solo conjunto en los nueve cruces |
| **J7** | las cuatro cantidades de la distribución no se deducen unas de otras **mientras el tono se mueva** | 0 parejas con cociente constante en las diez corridas |
| **J9** | la separación de la distribución es **condicional**, y se declara | 3 parejas con cociente fijo con el tono asentado; la única independiente es la entrega de oxígeno |
| **J8** | una coordenada declarada y sin ejercitar no recibe una magnitud | `vasodilatory_burden` = {0,0} |

### 8.2 De la enfermedad (2)

| | qué afirma | dónde no tiene nada que leer |
|---|---|---|
| **E1** | en la familia con autoridad viva no existe reserva que deje vivos los dos canales | las otras ocho corridas |
| **E2** | en la hipoglucemia la vía del oxígeno está intacta con el paciente arreactivo | las diez corridas certificadas, que no incluyen esa familia |

---

## 9 · Las magnitudes provisionales de este ciclo

**Son tres, y las tres se declaran como lo que son. Ninguna es una calibración clínica.**

| qué | valor | carácter | fundamento | alternativas comparadas | sensibilidad |
|---|---|---|---|---|---|
| **el enrutado de `F-1`** | `H2` · la difusiva agrava y nunca inicia | **`PROVISIONAL`** · elección de **dirección**, no de magnitud | §2.2, seis frases, ninguna basada en una trayectoria | `H0`, `H1` y `H3`, las tres con su razón medida (§2.1, §2.3) | el mismo veredicto en los nueve cruces de testigo (§2.4) |
| **el destino del número publicado** | el margen difusivo gastado | **`PROVISIONAL`** · re-enrutado, no descarte | el número es real; lo que cambia es de qué es consecuencia | tirarlo (pierde información útil) o dejarlo en el cerebro (`H0`) | idéntico a `H0` por construcción, comprobado minuto a minuto |
| **el par de desarrollo de GI** | reserva **1,0** (sin tocar) + ganancia de tono **0,5** | **`PROVISIONAL`** · selección de desarrollo, no cambio de perfil | §5.4: enciende el canal del tono, que hoy está muerto por la ganancia y no por la señal | la reserva ≥ 1,25 (apaga tres lectores) y dejarlo todo como está (dos canales inertes) | su costo entero medido en los dos casos: PAM, FC, relleno, lactato, déficit y deuda |

**Y las que este ciclo NO elige, con la razón:** la regla de composición (depende de la regla de reserva, §4), la
regla de reserva vasodilatadora (es una calibración clínica), la reserva de extracción de GI y su ganancia de tono
(las dos salidas son excluyentes y la palanca está en `D0`, §5), cualquier testigo de la rampa, de la Enmienda 2 o de
la redistribución, y la magnitud de la segunda entrada del cortocircuito.

---

## 10 · Verificación

| corrida | resultado |
|---|---|
| `test_physiology_common_mechanisms.py` con `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5` y `-p test_core_certification_preview` | **66 pasan** |
| la misma **sin** la vista previa | **66 se saltan**, que es lo correcto: el portón de linaje las retiene mientras la enmienda esté abierta |
| nivel 1 del ejecutor sobre los tres módulos nuevos | en el informe del encargo |
| `run_regressions.py` | en el informe del encargo |

Dos comprobaciones que son parte del resultado y no de la higiene: tras correr el ciclo entero —que hace copias
locales de la reserva, de la ganancia de tono y de la glucemia— los **diez** perfiles publicados siguen **idénticos
campo a campo**, y la trayectoria observable de las diez corridas —presión, pulso, saturación, relleno y nivel de
consciencia— sigue igual minuto a minuto.

---

## 11 · Lo que **no** se hizo

Sin fisiología nueva **dentro del núcleo**, sin aplicar ningún candidato, sin encender nada, sin editar
`clinical_core/`, el lector, `family_parser.py`, `active_order_context.py`, los baselines, `validation/` ni ningún
registro sellado de `docs/revision/`; sin tocar ninguna concesión ni instantánea; sin ampliar ninguna autoridad
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`); sin abrir la Enmienda 6 ni modificar la 5, que sigue `CANDIDATE`;
sin elegir la regla de composición, la regla de reserva, ningún testigo ni la reserva de GI —y el par de
desarrollo de la §5.4 **no cambia ningún perfil**, vive en copias locales de prueba y nada lo lee—; sin
revisión docente, sin validación clínica, sin IA, sin persistir nada, sin llegar a ninguna pantalla, sin cambiar la
puntuación, sin iniciar el piloto y sin despliegue a residentes.

**Lo que este ciclo no tocó de lo que el encargo nombra**, dicho sin disimulo: `K2` (mover la reserva de extracción
dentro del núcleo cambia fisiología **ejecutable** y no cabe en el carril de «candidato fuera del núcleo»); `F-3`, la
familia distributiva, que es lo único que daría material a la segunda entrada del cortocircuito; `F-4`, las tres
señales de consciencia sin ancla; la severidad de llegada como declaración de caso (`D0`), de la que aquí sólo se mide
la **consecuencia** y se demuestra que es la palanca; y la promoción de cualquiera de estos candidatos, que sería una
enmienda del núcleo con su reversión, su digesto y su certificación.

**Deuda nueva:** `TD-380` a `TD-387`. **Filas propuestas para el Decision File:** `FD-MECH3-01` a `FD-MECH3-17`.
