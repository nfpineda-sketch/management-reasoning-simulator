# La familia distributiva: anafilaxia, elegida con la medición al lado (2026-12-22)

**Qué es.** La familia distributiva que el encargo pide abrir, **elegida midiendo** el criterio que el encargo da —«su
capacidad para ejercitar los mecanismos comunes»— y abierta **para investigación y desarrollo**, con la coordenada
común que `TD-344` midió inmóvil moviéndose por primera vez.

**Qué no es.** Ninguna persona docente ha revisado ninguna trayectoria. No registra la familia, no la mete en la lista
de familias vivas, no elige ninguna magnitud, no cambia ninguna pantalla y no amplía ninguna autoridad:
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

**Se abre UNA.** El encargo dice «eligiendo sepsis o anafilaxia»; se abre una y la otra no se toca.

**Derivado, no escrito a mano.** Cada cifra sale del arnés y la huella de la §7 lo comprueba.

## 1 · La elección, medida

| qué | **anafilaxia** | **sepsis** |
|---|---|---|
| ¿está en el banco? | **sí** | **no** |
| casos autorizados | **2** | **0** |
| acciones definitivas que declara | `epinephrine_im`, `fluid`, `glucagon`, `oxygen` | ninguna |
| cursos que la sala distingue en su mejor arribo | **3** | — |
| ¿pasa la compuerta de la secuencia única (mínimo 2)? | **sí** | — |
| vías comunes que mueven sus órdenes | **9** | — |
| coordenadas comunes `UNSET` que ejercitaría | `AuxiliaryState.vasodilatory_burden`, `CoreProfile.vasodilatory_burden_to_tone_gain` | — |
| qué costaría abrirla | un adaptador de desarrollo y **una** magnitud nueva | **escribir contenido clínico nuevo** |

**Lo de la sepsis no es una cifra baja: es que no hay nada que medir.** No es una familia del banco —cero casos, cero
acciones definitivas, cero órdenes—, de modo que la pregunta del encargo no tiene respuesta para ella. Abrirla no
sería desarrollo experimental de una familia: sería escribir casos, un arribo, un diagnóstico docente y un conjunto de
acciones definitivas, que es una decisión docente.

**Y es la primera candidata que pasa las DOS medidas.** `TD-353` midió que «ninguna familia candidata pasa a la vez las
dos medidas publicadas»: por vías comunes la cabeza de la cola era el ACS (6) y la embolia (5), que son exactamente las
dos que la compuerta de la secuencia única rechaza. La anafilaxia mueve **9** vías comunes —más que cualquier familia
publicada— **y** ofrece **3** cursos distinguibles. Por eso `TD-353` queda tocada desde este lado.

Vías comunes que mueve cada orden suya, medidas orden por orden sobre la corrida:

| orden | canales | cuántos |
|---|---|---|
| `epinephrine_im` | `crt_s`, `dbp`, `delivery_rel`, `map`, `pulse_rate_bpm`, `sbp`, `tone`, `vasodilatory_burden` | **8** |
| `fluid` | `crt_s`, `dbp`, `delivery_rel`, `map`, `pulse_rate_bpm`, `sbp` | 6 |
| `oxygen` | `delivery_rel`, `pulse_rate_bpm`, `spo2` | 3 |
| **unión** | los nueve | **9** |

## 2 · La coordenada de `TD-344`, ejercitada

`TD-344` midió que `AuxiliaryState.vasodilatory_burden` vale **0,0 en las diez corridas** y su lector está **UNSET en
los seis perfiles**, y concluyó: «la familia distributiva viene antes que su magnitud». Medido ahora, con la
adrenalina intramuscular en el minuto 5:

| qué | medido |
|---|---|
| mínimo de la coordenada | 0,6463 |
| máximo | 1,1554 |
| excursión | **0,5091** |
| ¿se mueve? | **sí** |
| ¿los perfiles comprometidos siguen sin el lector? | **sí**, los seis |

**Y la negativa que hace honesta esa medición.** Sin declarar el lector, el núcleo **no deja escribir** la coordenada:
«changed the vasodilatory burden while its reader is UNSET (P2W-1): nothing would read it». La prueba la provoca y la
lee, de modo que lo que se publica no es que el lector esté declarado, sino que sin él no hay escritura.

## 3 · La arquitectura es la certificada, no una nueva

El par **escritor de la enfermedad + señal del tratamiento** es exactamente el del edema (`EdemaCongestion` +
`DecongestiveTreatment`, P2P-1):

* `AnaphylacticReaction` **posee** su propia gravedad y escribe **una** cosa, la carga vasodilatadora común. No escribe
  presión, ni frecuencia cardíaca, ni relleno capilar, ni lactato: todos llegan por la vía certificada del núcleo;
* `IntramuscularAdrenaline` **publica una señal y no escribe nada** —ni un canal, ni una coordenada—, y lo que su dosis
  hace lo decide quien la oye;
* la reacción la oye por la interfaz de señales del núcleo (`responds_to` / `heard`), que rechaza por nombre una señal
  que no declara.

**Las magnitudes son las ya aprobadas de la sala**, reutilizadas sin cambiar: la progresión de la reacción, la
absorción del depósito intramuscular, el efecto por dosis, la tasa de alivio, el aclaramiento, la respuesta
beta-bloqueada y el umbral de resolución (`anaphylaxis_reaction.py`, decisiones docentes del 2026-09-20). **Una sola es
nueva**: cuánta carga vasodilatadora común es una unidad de la gravedad propia de la familia, y su centro es la
**identidad** —la ausencia de una escala elegida—. La segunda magnitud de la región, el lector del núcleo, tiene por
extremos las **dos sondas que el propio núcleo declara**: `OTHER_TONE_GAIN` = 0,4 y `TONE_GAIN` = 1,0.

**Lo que el núcleo NO debe reproducir, citado de él mismo.** «the legacy family moves SBP and HR directly from its own
severity, which is exactly what the common core must not reproduce; P2W-1 adds a cause (the burden) and lets the
certified pressure path produce the pressure». Por eso la diferencia se publica como diferencia:

| qué | medido |
|---|---|
| caída de la sistólica en 25 minutos sin tratar, **en el núcleo** | **14,44 mmHg** |
| lo que la **sala** bajaría con su propia ecuación | **30,00 mmHg** |
| la regla de la sala | 40 mmHg por unidad de gravedad, con la gravedad subiendo 0,03 por minuto |

No es un objetivo que esta etapa ajustó: las dos cifras van una al lado de la otra porque el núcleo produce la presión
desde una **causa** y la sala desde una **ecuación**, y que no coincidan es el contrato.

**La presión de llegada no cambia.** Declarar una carga de arribo —que sale de la **gravedad autorizada** del caso, no
de un número por caso— deja la sistólica y la diastólica del arribo en **84 / 46**, exactamente las autorizadas, porque
la composición del núcleo está normalizada en el arribo. La carga de arribo está declarada y la presión de llegada
sigue siendo la escala del mapeo aceptado.

## 4 · La frontera la pone el propio núcleo: su guarda del tono

Lo más importante que esta línea midió y nadie encargó. El núcleo **refusa antes de ejecutar** una combinación cuyo
objetivo de tono alcanzable llegue a su guarda («strict and unconditional since P2X-1A»):

| cruce | ¿el núcleo lo ejecuta? | ¿lo refusa la guarda del tono? |
|---|---|---|
| `LOW` / alivio de la carga | **sí** | no |
| `LOW` / soporte vasoconstrictor | **sí** | no |
| `CENTER_REFERENCE` / alivio de la carga | **sí** | no |
| `CENTER_REFERENCE` / soporte vasoconstrictor | **no** | **sí** · 4,08 contra 3,0 |
| `HIGH` / alivio de la carga | **no** | **sí** · 4,5 contra 3,0 |
| `HIGH` / soporte vasoconstrictor | **no** | **sí** · 7,2 contra 3,0 |

**3 de 6 cruces son ejecutables.** La región conserva sus cotas declaradas —son las sondas del propio núcleo y la
identidad— y la parte **ejecutable** se publica al lado: el testigo alto **no lo es**. Que la región esté acotada por la
guarda del núcleo y no por una preferencia de esta capa es exactamente lo que había que medir antes de proponer
cualquier punto.

## 5 · Las dos vías del fármaco, medidas. Ninguna elegida

La comparación sólo es posible en el **único** testigo en que el núcleo ejecuta las dos (`LOW`), y que sólo lo sea en
un rincón de la región **es parte del resultado**.

| qué | **alivia la carga** | **añade soporte vasoconstrictor** |
|---|---|---|
| coordenada que escribe | `vasodilatory_burden` | `vasoconstrictor_support` |
| primera diferencia en la PAM | minuto 7 | minuto 7 |
| PAM de llegada | 58,67 | 58,67 |
| mejor PAM | 61,19 | **66,08** |
| minuto de la mejor PAM | 33 | **11** |
| PAM al minuto 60 | 58,67 | **50,58** |

**Lo que la comparación enseña.** El soporte llega **antes y más alto** y luego cae **por debajo del arribo**, porque la
reacción sigue progresando mientras el fármaco se agota; el alivio llega más tarde y más bajo y **no** cae por debajo.
Es una diferencia clínica real y es material para una revisión docente, no una preferencia de implementación.

**Y una tercera vía que no se implementó.** Escribir las dos coordenadas desde una orden haría que un solo fármaco
escribiera dos coordenadas a la vez, y la regla del ciclo anterior es explícita: son **una** coordenada con **dos**
consecuencias en unidades distintas y **nunca se suman**. Hacerlo es una decisión que nadie ha tomado.

**La sensibilidad separa los testigos en el pico, no en el final.** Al minuto 60 la reacción ha vuelto a cerca de su
gravedad de llegada en los dos testigos ejecutables (58,669 y 58,673, separación **0,004**), y lo que los distingue es
la mejor PAM que el tratamiento alcanzó (61,19 y 65,33, separación **4,14**).

## 6 · El segundo caso no se puede anclar, y es el del hallazgo educativo

`anaphylaxis_63m_betablocked` es el caso cuyo sentido docente es la **respuesta embotada**: «shock with warm
peripheries and no compensatory tachycardia, beta blockade in the medication history». Su mecanismo **sí** está
mapeado: la respuesta del receptor es la aprobada de la sala, **0,35**. Lo que falta es el arribo: su ritmo es
**fibrilación auricular**, y la regla certificada del anclaje refusa por nombre —«only a sinus arrival is anchored: the
case declares rhythm 'AF'»—.

De modo que la familia entra con **un** caso de dos, y lo que bloquea al otro no es fisiología de la familia sino la
regla de arribo del núcleo. Anclar un arribo no sinusal es una decisión de arquitectura que esta línea no toma.

## 7 · Los huecos, declarados

| orden | por qué el núcleo no la lee |
|---|---|
| `glucagon` | la sala restaura con él lo que el bloqueo beta quitó, que es un escritor que cambia la **respuesta** de otro escritor, y el núcleo no tiene interfaz para uno |
| `steroid` | la sala tampoco le da efecto fisiológico agudo, y la recurrencia bifásica para la que se da no está representada |
| `bronchodilator` | el broncoespasmo no tiene blanco **en esta familia**: el escritor de obstrucción de la vía aérea es de la familia del asma, y prestar el escritor de una familia a otra es una decisión que nadie tomó |
| `niv`, `intubation`, `bag_mask` | el hueco ya declarado del núcleo: sin reclutamiento no hay blanco |

Y lo que una orden mapeada lleva y el contribuyente **no lee**: de la adrenalina, `dose_mg`, `route` y `site` —cada
señal es una dosis de referencia, exactamente como la reversión certificada del opioide—; del cristaloide, la **fuga
capilar** de una reacción distributiva, porque el núcleo del cristaloide es el **común**, el mismo que usa la
hemorragia digestiva, y se usa su implementación y no una copia.

## 8 · Lo que esta línea no hizo

- No tocó la fisiología: ni `clinical_core/`, ni el lector, ni los baselines, ni `validation/`, ni ningún registro
  sellado, ni ninguna concesión ni instantánea.
- No eligió ninguna magnitud ni ningún testigo, y no eligió entre las dos vías del fármaco.
- No abrió la sepsis, no escribió ningún caso nuevo y no tocó el banco.
- No registró la familia, no la metió en la lista de familias vivas, no amplió ninguna autoridad y no cambió ninguna
  pantalla.
- No ancló ningún arribo no sinusal y no sometió nada a revisión.
- No usó ningún modelo de lenguaje en ninguna ruta.

---

## Apéndice técnico

- **Dónde vive.** `phase5_families/distributive.py` y `phase5_families/arrival.py`, fuera de `clinical_core/`.
  Pruebas: `test_phase5_distributive.py`, **22**.
- **Qué se reutiliza y no se reimplementa.** El par escritor + señal, del edema; el cristaloide, de
  `legacy_adapter.delivery_contributors` con el núcleo común; las anclas autorizadas y la ranura de la magnitud, de
  `clinical_core/distributive_tone.py`; las cinéticas y la respuesta beta-bloqueada, de `anaphylaxis_reaction.py`; los
  cursos distinguibles, de `test_next_family_analysis.arrivals_of`.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad y sin reloj; dos corridas dan lo mismo.
- **Deuda que este documento toca.** `TD-344` (la coordenada, ejercitada) y `TD-353` (tocada desde este lado). Abre
  `TD-395`, `TD-396` y `TD-397`.
- **Huella de lo medido:**

  - `distributive_family_v1` → `d53c534e92bfe40df9ab259171c99ed6e68f8b97dc3907fa4db8613ca608b39a`

**Sin:** fisiología nueva, magnitud o testigo elegidos, caso nuevo, familia registrada, autoridad ampliada, pantalla
cambiada, registro sellado, revisión humana, IA, puntaje ni piloto.
