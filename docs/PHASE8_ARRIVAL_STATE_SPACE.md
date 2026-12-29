# Fase 8 · el estado fisiológico de llegada: los 124 /min no se reproducen sin inventar una magnitud

**Estado: medido y verificado en una capa de sólo desarrollo. Veredicto `A`: NO hace falta abrir una Enmienda 8 para
este problema.** `clinical_core/` no se tocó, ninguna concesión se re-ligó, ninguna autoridad se amplió y lo que ve
el residente no cambió. No valida fisiología y no elige ningún parámetro.

**Autorización:** encargo del 2026-12-29 sobre el estado fisiológico de llegada y la discrepancia de la frecuencia
cardíaca. El principio que lo gobierna, en palabras del propietario: «**El paciente no comienza su enfermedad al
comenzar el encuentro**» y «**no conviertas automáticamente un valor observable de llegada en un parámetro
fisiológico basal**».

**Rama:** `phase-8-chronotropic-architecture`. **Código:** `phase8_chronotropic/arrival_space.py` (paquete de sólo
desarrollo). **Arneses:** `test_phase8_arrival_state_space_analysis.py` (15 pruebas, mide) y
`test_phase8_arrival_state_space.py` (23 pruebas, fija). Reutiliza `phase8_chronotropic/` y no vuelve a medir la
separación de las ocho cantidades, que está en `docs/PHASE8_CHRONOTROPIC_ARCHITECTURE.md`.

## 1. La pregunta exacta

No es «¿puede el núcleo mostrar 124 /min?». Puede, y es lo que hace hoy: el respaldo lee la frecuencia observada
como basal, de modo que el número sale por definición y no por fisiología. La pregunta es:

> **¿Qué valor tendría que tomar cada cantidad ya representada para que el núcleo derive 124,0 /min en el minuto 0 de
> `gi_bleed_57m` partiendo de un basal declarado POR DEBAJO de 124, sin elegir ninguna magnitud nueva?**

Y la respuesta, con las palabras que el encargo pedía si fuera el caso: **no se logra reproducir los 124 /min sin
inventar magnitudes.** No por falta de recorrido. El supremo del espacio entero queda **11,5 /min por debajo** de la
frecuencia que el caso declara.

## 2. Cómo se recorre el espacio, y por qué la reserva no se muestrea

El pulso sinusal del núcleo es `pulso = base + RESERVA · tanh(25 · (1 − β) · impulso / RESERVA)`. Invertido:

* el incremento que hace falta es `I = objetivo − base`, y exige **`I < RESERVA` estrictamente**: un paciente cuya
  reserva cronotrópica no exceda `I` **no alcanza el objetivo con ningún impulso** (medido: reservas de 44, 20 y 1
  devuelven `reachable: False`);
* `RESERVA · atanh(I / RESERVA)` **decrece** en la reserva y tiende a `I`. Por lo tanto, **sobre todas las reservas
  posibles**, `impulso ≥ I / (25 · (1 − β))`. Eso cierra la dimensión entera con una cota exacta en vez de con
  muestras, y es por lo que este análisis no elige ningún testigo de reserva: mide el **supremo** de lo alcanzable
  (comprobado numéricamente sobre reservas de 45 a 10 000).

Las cuatro dimensiones del encargo quedan así: **intrínseca** × **compensación** × **reserva (por su supremo)** ×
**déficit acumulado**, y el déficit acumulado son **dos** cantidades que conviene no confundir: la deuda de oxígeno y
el déficit de volumen.

## 3. El hallazgo de la dimensión 2: de ocho lectores, uno solo puede mover la llegada

De los **ocho** lectores declarados del impulso simpático común, en la llegada del perfil comprometido de GI
**siete valen cero**, y no por casualidad:

| lector | por qué vale 0 en la llegada |
|---|---|
| déficit de presión | es una **desviación respecto de la llegada**: 0 en la llegada por construcción |
| hipoxemia | ídem |
| hipoglucemia | ídem |
| déficit agudo | ganancia `acute_deficit_to_sympathetic_gain` = **0,0** en el perfil comprometido |
| barorreflejo | ganancia `baroreflex_to_sympathetic_gain` = **0,0** |
| distress respiratorio | **UNSET** (`None`): sin lector |
| estrés sistémico | **UNSET** (`None`): sin lector |
| **deuda de oxígeno de llegada** | **VIVO**: ganancia 1/120, y el caso declara `arrival_oxygen_debt = 0,0` |

Declarar cualquiera de esas ganancias **es elegir una magnitud**, que es justo lo prohibido. Así que el espacio real
tiene **un** canal, y ese canal está acotado por una banda que la **propia familia** declara:
`gi_reference.arrival_debt_band` = 0–60 index-minutos, estado `CANDIDATE`. El propio núcleo escribe además que una
deuda por encima de `debt_per_delivery_deficit × demanda × debt_clearance_tau_min` **no puede acumularse desde ningún
déficit**; con el tau comprometido eso da 60, el mismo número.

## 4. El recorrido, contado

Banda de la intrínseca (60–100, paso 1) × banda de la deuda (0–60, paso 1) = **2 501 combinaciones**, cada una
evaluada por su supremo sobre toda la reserva, **en los tres puntos reales del perfil**:

| paciente | observada | combinaciones | dentro de ±5 /min | **la alcanzan** | supremo mayor | falta |
|---|---:|---:|---:|---:|---:|---:|
| `gi_bleed_57m` | 124,0 | 2 501 | **0** | **0** | 112,500 | **11,5** |
| `gi_bleed_72f` | 112,0 | 2 501 | 90 | 3 | 112,500 | −0,5 |

El veredicto **no depende del punto del perfil** (`lower`, `committed_default`, `upper`): 0 de 2 501 en los tres,
porque la aritmética de la llegada sólo usa la respuesta cronotrópica (25 /min por unidad, ADOPTADA) y la ganancia
de la deuda (1/120), y las dos son iguales en los tres puntos. Lo que el punto mueve son las constantes de tiempo,
que no entran en el minuto 0.

**La lectura inversa, que dice de cuánto es la brecha:** el basal más bajo desde el que los 124 son alcanzables es
**111,5 /min** con la deuda en el extremo de su banda, y **119,8 /min** con la deuda en su punto medio. La banda de
la intrínseca de la familia topa en **100**. No hay intersección, y el basal que haría falta está tan cerca de la
observada que declararlo sería precisamente «convertir el observable de llegada en el parámetro basal».

**Y la asimetría entre los dos pacientes es un resultado, no ruido:** los 12 /min de diferencia en la observada
deciden el veredicto. La mujer sólo se reproduce en la **esquina simultánea** de dos bandas independientes —
intrínseca en su extremo superior (100) y deuda en 58–60, casi su extremo — con el pulso derivado en 112,386. Eso no
es una medición: es una coincidencia en los extremos, y por eso no se promueve.

**Ampliar el espacio no lo salva.** Con la ganancia 1,0 que la referencia de SCA declara (y que es la propia ganancia
de sonda **estructural** del núcleo, declarada «no gain read from them»), el déficit agudo y el barorreflejo aportan
a lo sumo 25 /min sin saturar **cada uno**, porque los dos son fracciones acotadas por su definición —el barorreflejo
es `max(0, (MAP_set − MAP) / MAP_set)` y el déficit agudo es una fracción de la demanda—. Los 44 /min que hacen falta
desde el punto medio de la banda exigirían **dos** de esos canales cerca de su máximo **fisiológico absoluto** a la
vez: un déficit de oxígeno igual a la demanda entera y una PAM cerca de cero, en un paciente que el caso declara con
SpO₂ 97 %, PAS 88 mmHg y consciencia 0. Eso no es una integración: es una contradicción con el propio caso.

## 5. El costo en las demás variables, que es la otra mitad de la pregunta

Una frecuencia correcta con un relleno capilar absurdo no sirve. Medido sobre el **paciente completo**, 61 minutos,
**con la hemorragia puesta** (los escritores del adaptador registrado), comparando el rincón más favorable
(basal 100 + deuda 60) contra el curso comprometido:

| observable | minuto 0 | minuto 60 | veredicto |
|---|---:|---:|---|
| presión sistólica, diastólica y PAM | 0,0 | 0,0 | **idénticas** |
| relleno capilar | 0,0 | 0,0 | **idéntico** |
| SpO₂ | 0,0 | 0,0 | **idéntica** |
| consciencia | 0 | 0 | **idéntica** |
| **lactato** | 0,0 | **+1,270 mmol/L** | se paga |
| **frecuencia respiratoria** | 0,0 | **+3,804 /min** | se paga |
| frecuencia cardíaca | −11,614 | −11,815 | sigue sin llegar |

De modo que **la frecuencia de llegada se compra con un lactato que el caso no declara**: la deuda produce lactato
(`debt_to_lactate_gain × D` por minuto) y la respiración lee el lactato. La presión y el relleno no se mueven porque
el canal de la deuda no los lee — y no es un cero de este perfil, es estructural: `pressure_tone.FORBIDDEN` nombra
`sympathetic_drive`, `rate_bpm` e `intrinsic_sinus_rate` entre lo que el dominio de la presión **no puede leer**.

**El déficit de volumen acumulado no puede mover la llegada.** Declarando la precarga en cualquier punto de la banda
de la familia (0,2–0,5 en el varón), las nueve observables del **minuto 0** quedan **exactamente iguales**: la presión
de llegada está anclada por el caso y el pulso sinusal no lee la precarga. A 60 minutos de hemorragia sí mueve el
curso entero y mucho — con la precarga en el extremo bajo, la mujer pierde **22,8 mmHg** más de sistólica, el relleno
sube **0,93 s** y la consciencia baja **dos niveles** al minuto 50. Es decir: «explicar» la taquicardia de llegada con
un déficit acumulado es **imposible en la llegada** y **caro después**.

**Y un hallazgo lateral que es exactamente el principio del encargo:** declarar la precarga en 0,5 —el mismo valor que
el perfil usa cuando el caso calla— produce las 61 derivadas y los 61 estados **idénticos** y un **digesto distinto**,
porque el digesto cubre `anchors.to_dict()`, es decir la **declaración**. El registro ya distingue «no declarado,
resuelto por omisión» de «declarado con el mismo número». El valor se ejecuta; el estado se declara.

## 6. Dos correcciones de medición sobre el registro anterior, con su evidencia

**(a) Las corridas de `variants.py` no llevan la enfermedad.** Usan `run(anchors, (), MINUTES, profile)`: sin
escritores, es decir sin hemorragia. Sobre un paciente que no sangra, un impulso inyectado en el minuto 0 no tiene
nada que lo sostenga. **Con los escritores del adaptador registrado el curso comprometido sube de 124,000 a 129,449
/min en 60 minutos**, sin ninguna intervención, y el impulso pasa de 0 a 0,219 porque el déficit de presión respecto
de la llegada —ganancia **1,0, ya viva**— se enciende cuando la presión cae.

Esto cambia la lectura del problema: **la compensación no falta y no se apaga sola. Está referida a la llegada.** El
núcleo ya sostiene y escala la taquicardia de una hemorragia no tratada; lo que no hace es atribuir los 124 de la
llegada a un basal más una compensación, porque toma la llegada como el punto cero.

La conclusión de la etapa anterior —que inyectar la compensación en la llegada es clínicamente falso— **se sostiene**,
y ahora con la medición correcta: con el testigo del medio y la hemorragia corriendo, la frecuencia parte de 121,102,
cae y termina en **85,464 /min** al minuto 60, y eso ocurre **en toda la banda** de la constante de decaimiento
(2, 5 y 15 min). El extremo superior sólo lo retrasa: termina en el mismo sitio.

Y aparece un **argumento nuevo contra la ruta sostenida**, que el análisis anterior no tenía: sostener el impulso no
sólo afirma permanencia sin mecanismo, **enmascara la escalada que el propio núcleo produce**. El curso comprometido
sube 5,449 /min en 60 minutos; el sostenido queda plano en 121,102 los 61 minutos, con todas las demás observables
idénticas. El residente dejaría de ver que el paciente se deteriora.

**(b) Un punto de perfil desconocido se resuelve en silencio al rincón superior.** La etapa anterior corrió su
análisis de sensibilidad con `POINT = "CENTER_REFERENCE"`, que **no es un punto de perfil**: los puntos son
`committed_default`, `midpoint`, `lower` y `upper`. `runtime_shadow_families._bundle_profile` devuelve el rincón
**superior** para cualquier otra cadena, de modo que `CENTER_REFERENCE`, `esto_no_existe` y `committed` dan todos el
mismo perfil que `upper` — comprobado. Por eso aquella tabla informó `sympathetic_decay_tau_min = 15`: 15 es el
**extremo superior** de la banda `CANDIDATE` de `calibration` (2 / 5 / 15) y el comprometido es **5,0**. En el rincón
superior el tau de la deuda también sube a 120 y la precarga a 0,7: todo en su borde más lento.

El defecto de fondo es que ese resolutor **falla abierto, no cerrado**: un nombre mal escrito no produce un error,
produce la esquina más lenta de la región. **No se repara aquí** porque es infraestructura compartida por las doce
familias y por ramas de otros encargos; repararla es una decisión propia, con su propia medición.

## 6 bis. La invariancia sobre el banco entero, y los dos defectos que destapó

La invariancia anterior se midió sobre **dos** pacientes de **una** familia. Medida sobre las **seis** familias
registradas de la sombra y sus **15** casos, con los escritores de cada familia y los 61 minutos, y con la regla
apagada y con **cada una** de las dos declaradas —45 corridas—, aparecieron **dos defectos de la propia capa**, los
dos reparados aquí y los dos invisibles desde la familia migrada:

**(a) El modo inerte no era inerte, y movía 9 de los 15 casos.** `executable_baseline_rate` no distinguía «la regla
está apagada» de «la regla está encendida y el caso no declara basal»: las dos ramas caían en el respaldo y devolvían
la **observada**. De modo que con `rule = None` —el modo que la capa documenta como «el núcleo lee lo que lee hoy,
exactamente igual»— el lector sustituto **ignoraba** la intrínseca que traen las anclas. El reparto del banco explica
por qué no se vio: **2** casos sin intrínseca (los dos de GI, donde las dos ramas coinciden), **9** con una sonda
sintética de 80 /min **sin topar** —los que el respaldo movía— y **4** con la sonda **topada** en la observada, donde
el respaldo devolvía por casualidad el mismo número. Apagada, la lectura devuelve ahora lo que devuelve el lector del
núcleo capturado al importar.

**(b) La capa cambiaba el tipo del número, y con él el digesto.** La lectura de `declared_baseline` presenta el valor
como `float` para que una lectura sea legible, pero `executable_baseline_rate` **ejecutaba con ese `float`**: el 68
entero que traen las anclas de opioide se convertía en 68,0 y el digesto de la trayectoria se movía **sin mover
ninguna cifra** —las 61 derivadas eran idénticas y los 61 estados no—. Lo que esta capa cambia es lo que el modelo
**afirma** del número; nunca el número, y ahora tampoco su tipo.

Tras las dos reparaciones: **15 de 15 casos, 6 familias, 3 ajustes de la regla, 45 corridas, las 61 derivadas, los 61
estados y el digesto idénticos.** Es la afirmación que el punto 3 del encargo pedía, y ahora cubre el banco de la
sombra y no dos pacientes.

## 7. Por qué el veredicto es `A` y no hace falta abrir la Enmienda 8

El mandato es explícito: «reutiliza los mecanismos existentes y evita abrir nuevas enmiendas para problemas que
puedan resolverse mediante una correcta integración de cantidades ya representadas», y pide **demostrar midiendo**
que no basta antes de proponer una enmienda. Se midió, y **sí basta**:

1. **la separación honesta no cambia nada ejecutable** — con el lector de la capa sustituyendo al del núcleo, los
   **15** casos de las **seis** familias de la sombra dan 61 derivadas, 61 estados y el **mismo digesto**, fila por
   fila, con la enfermedad de cada familia corriendo, y eso vale con la regla sin declarar y con **cada una** de las
   dos reglas declaradas (45 corridas), una vez reparados los dos defectos del §6 bis;
2. **reproducir la observada desde un basal declarado no es alcanzable** con lo ya declarado — 0 de 2 501 en los tres
   puntos del perfil, con 11,5 /min de déficit en el supremo;
3. **lo que falta no es un mecanismo, es una entrada** — el único canal vivo está acotado por una banda de la propia
   familia, y los otros dos están en ganancia 0,0 o `UNSET`.

De (1) y (3): lo que arreglaría la honestidad del modelo **ya está representado**, y lo que falta es una
**declaración clínica**. Abrir una enmienda del linaje para esto costaría la sexta re-ligación de las dos concesiones
vivas y no compraría ninguna fisiología. Por eso la inserción candidata que la etapa anterior dejó declarada
(`phase8_chronotropic/insertion.py`, `DECLARED_NOT_APPLIED`) **sigue sin aplicarse, y esta etapa recomienda no
aplicarla para este problema**.

## 8. El itinerario de integración, en las siete etapas del encargo

`IMPLEMENTATION` → `VERIFICATION` → `CERTIFICATION` → `INTEGRATION` → `CONTROLLED_ACTIVATION` → `CLINICAL_REVIEW` →
`TRANSITIONAL_LAYER_RETIRED`. Tener una etapa **no concede** la siguiente. El itinerario de cinco de `itinerary.py` es
el mismo camino con la integración, la activación controlada y la revisión clínica colapsadas en `IN_EFFECTIVE_USE`:
aquí se separan porque son **tres decisiones distintas con tres decisores distintos**, y porque sólo la revisión
clínica —de **trayectorias**, nunca de una magnitud suelta, y de personas— puede decir que la fisiología es aceptable.

| pieza | etapa hoy | qué la haría avanzar |
|---|---|---|
| la separación honesta basal / observada | `VERIFICATION` | nada arquitectónico: ya está medida e inerte |
| el recorrido del espacio y su conteo | `VERIFICATION` | es el insumo de la decisión clínica, no una pieza a promover |
| la entrada de llegada que falta | `IMPLEMENTATION` | que un caso declare su **severidad de llegada** |
| la declaración del basal por caso | `IMPLEMENTATION` | decisión clínica, junto con la deuda |
| la reserva cronotrópica por paciente | `IMPLEMENTATION` | que un caso declare la de **su** paciente (Enmienda 4) |

**Ninguna pasa de la segunda**, y el retiro de la capa transitoria tiene su condición medida de antemano: se retira
cuando retirarla no cambie ninguna cifra de ningún paciente del banco, y eso se **mide** antes de retirarla.

## 9. Decisiones pendientes, con recomendación

1. **¿Se declara la severidad de llegada de estos dos casos?** *Recomendación:* **sí, y como un paquete correlacionado,
   nunca como cantidades sueltas.* El basal, la deuda y el lactato de llegada **no se identifican por separado**: la
   deuda produce lactato, el caso declara el lactato, y por eso subirla cuesta +1,270 mmol/L al minuto 60. Es
   exactamente la lección de la tasa de sangrado, que no se identificaba sin la escala de presión. Lo que la validaría
   es una revisión docente de **trayectorias de frecuencia y lactato juntas**.
2. **¿Se declara un basal para estos casos?** *Recomendación:* **no por ahora.* El basal que haría falta (111,5–119,8
   /min) está tan cerca de la observada que declararlo sería convertir el observable en el parámetro, que es lo
   prohibido. Mientras la entrada no exista, el respaldo **con nombre** —el mismo número, y la lectura diciendo que
   **no es una afirmación de basal**— es la respuesta correcta, y está medido que no cuesta nada.
3. **¿Se declara alguna de las dos ganancias UNSET?** *Recomendación:* **no sin una revisión clínica previa**, y en
   todo caso no para resolver la frecuencia: ni el distress ni el estrés sistémico se identifican desde la frecuencia
   observada, y `docs/PHASE7_DISTRESS_GAIN.md` ya halló que la frecuencia del asma **no sigue a la obstrucción**.
4. **¿Se añade el límite de alcanzabilidad de la deuda?** *Recomendación:* **sí**, porque el núcleo ya escribe que una
   deuda por encima de ese producto no puede acumularse desde ningún déficit, y hoy la banda admite valores que la
   propia cinética no produciría. Es una decisión docente que el propio núcleo deja anotada, y es **barata**: no
   cambia ninguna cifra de ningún paciente, porque los dos casos declaran deuda 0.
5. **¿Se repara el resolutor de puntos de perfil?** *Recomendación:* **sí, y en un encargo propio**, haciendo que
   falle **cerrado** ante un punto desconocido. Mide primero cuántos llamadores pasan hoy una cadena que no es un
   punto: cada uno de ellos ha estado midiendo el rincón superior sin saberlo.

## 10. Lo que esta etapa NO afirma

Ninguna validación clínica. Ninguna validación educativa. Ninguna certificación técnica. Ninguna magnitud aprobada.
Ningún basal, deuda, ganancia, testigo, reserva ni ruta elegidos. Ninguna autoridad nueva:
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. No se tocaron `clinical_core/`, el lector, `clinical_cases.py`,
`validation/`, los baselines, las concesiones, las instantáneas, ningún registro sellado ni la rama `demo-estable`.
El piloto con residentes sigue **pospuesto**.
