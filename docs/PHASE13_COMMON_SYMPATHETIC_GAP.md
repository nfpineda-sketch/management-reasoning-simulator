# Fase 13 · la brecha de la frecuencia cardíaca es una sola, y es común

**Alcance.** El apartado 7 del mandato nocturno del 2026-12-30 pide priorizar «mecanismos genuinamente
comunes y reutilizables» y **no duplicar física para resolver una familia**, y no dejar desconectado un
mecanismo si existe una ruta técnicamente viable. Esta capa mide cuál es ese mecanismo para las familias de
la cola, y si la ruta existe. No cubre la hemorragia digestiva, que es de otra línea: sus dos casos aparecen
en el censo porque están en el banco, y **nada de aquí los modifica**.

**Lo que este ciclo NO hace.** No declara ninguna ganancia ni ningún estímulo de llegada en ningún perfil ni
en ningún caso; no elige ni calibra ninguna magnitud; no registra ningún adaptador; no edita `clinical_core/`,
el lector, el banco, `validation/`, los baselines ni ningún registro sellado; no abre ninguna enmienda; no
amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`); y no cambia lo que ve el
residente.

**Dónde está la medición.** `test_common_sympathetic_gap_analysis.py` (capa de **sólo lectura**, prefijo
`test_` a propósito para quedar fuera del censo de módulos raíz) y su arnés
`test_common_sympathetic_gap.py`. Huella de `measured()`: `96bec0c03ae6cc53cd5c2c9ca3ea9550f2a8dc893d8ac3f8fb2b7308c62bfb54`.

---

## 1 · De dónde sale la pregunta

La cola de familias publicó, para cada una, cuántos observables reproduce el núcleo exacto y cuáles no. Leída
familia por familia, la cifra parecía once problemas distintos. **Leída de una vez, no lo es**: de las siete
familias de la cola, **seis fallan el mismo observable** —`pulse_rate_bpm`— y la séptima, `bradycardia`, lo
reproduce por una razón que este documento mide.

## 2 · El hallazgo, sobre los 29 casos anclables de las doce familias

**1. `arrival_drive` vale 0,0000 en los 29**, en la configuración del banco con el perfil
por omisión. El canal simpático común del núcleo —el que convierte un estímulo de llegada en latidos por
encima de la frecuencia intrínseca— no tiene entrada ahí. **El alcance importa y está medido en el §6**:
con el perfil comprometido de los adaptadores registrados, seis casos sí lo tienen.

**2. El núcleo acierta la frecuencia exactamente en 7 casos, y en todos por la
misma razón**: el caso declara una frecuencia intrínseca igual a la observada, así que no hay taquicardia que
explicar.

| caso | observada | intrínseca | predicha | brecha |
|---|---|---|---|---|
| `acs_48m_wellens` | 76,0 | 76,0 | 76,0 | **0,00** |
| `acs_54m_inferior` | 58,0 | 58,0 | 58,0 | **0,00** |
| `bradycardia_bb_54f` | 40,0 | 40,0 | 40,0 | **0,00** |
| `bradycardia_ccb_68m` | 38,0 | 38,0 | 38,0 | **0,00** |
| `bradycardia_hyperk_63m` | 38,0 | 38,0 | 38,0 | **0,00** |
| `opioid_35m` | 68,0 | 68,0 | 68,0 | **0,00** |
| `opioid_67f` | 62,0 | 62,0 | 62,0 | **0,00** |

Las dos familias con **todos** sus casos exactos son `bradycardia` y
`opioid`. El C4 de 8 del opioide —el máximo publicado del banco— se
apoya, **en este observable**, en que su paciente no está taquicárdico.

**3. En los otros 22 la brecha es exactamente el incremento simpático que el caso
declara**, entre 8,0 y 52,0 /min. No
es ruido ni dispersión: es una cantidad que el banco escribe y el núcleo no lee.

| caso | familia | observada | intrínseca | brecha | incremento declarado |
|---|---|---|---|---|---|
| `acs_52m_de_winter` | `acs` | 96,0 | 80,0 | -16,00 | **16,00** |
| `acs_61m_posterior` | `acs` | 88,0 | 80,0 | -8,00 | **8,00** |
| `acs_66f_nonst` | `acs` | 102,0 | 80,0 | -22,00 | **22,00** |
| `acs_70f_left_main` | `acs` | 112,0 | 80,0 | -32,00 | **32,00** |
| `anaphylaxis_29f` | `anaphylaxis` | 126,0 | 80,0 | -46,00 | **46,00** |
| `asthma_24f` | `asthma` | 126,0 | 80,0 | -46,00 | **46,00** |
| `asthma_49m` | `asthma` | 132,0 | 80,0 | -52,00 | **52,00** |
| `gi_bleed_57m` | `gi_bleed` | 124,0 | 80,0 | -44,00 | **44,00** |
| `gi_bleed_72f` | `gi_bleed` | 112,0 | 80,0 | -32,00 | **32,00** |
| `hypoglycemia_28m` | `hypoglycemia` | 112,0 | 80,0 | -32,00 | **32,00** |
| `hypoglycemia_54m_thiamine` | `hypoglycemia` | 104,0 | 80,0 | -24,00 | **24,00** |
| `hypoglycemia_76f` | `hypoglycemia` | 96,0 | 80,0 | -16,00 | **16,00** |
| `obstructive_pyelonephritis_58f` | `renal_colic` | 118,0 | 80,0 | -38,00 | **38,00** |
| `pneumonia_46f` | `pneumonia` | 118,0 | 80,0 | -38,00 | **38,00** |
| `pneumonia_83m` | `pneumonia` | 108,0 | 80,0 | -28,00 | **28,00** |
| `pulmonary_edema_58m` | `pulmonary_edema` | 126,0 | 80,0 | -46,00 | **46,00** |
| `pulmonary_edema_75f` | `pulmonary_edema` | 114,0 | 80,0 | -34,00 | **34,00** |
| `pulmonary_embolism_33f` | `pulmonary_embolism` | 124,0 | 80,0 | -44,00 | **44,00** |
| `pulmonary_embolism_61m` | `pulmonary_embolism` | 132,0 | 80,0 | -52,00 | **52,00** |
| `renal_colic_34m` | `renal_colic` | 94,0 | 80,0 | -14,00 | **14,00** |
| `trauma_hemothorax_41m` | `trauma` | 126,0 | 80,0 | -46,00 | **46,00** |
| `trauma_limb_hemorrhage_27m` | `trauma` | 132,0 | 80,0 | -52,00 | **52,00** |

**4. Los 6 adaptadores registrados dejan los tres lectores UNSET** y todos sus casos
declaran estímulo 0,0 y distrés 0,0. El canal existe en el núcleo y **ningún adaptador registrado lo
alimenta**.

## 3 · La ruta técnicamente viable existe, y está demostrada

La infección febril (`phase5_families.febrile_infection`, **no registrada**) declara los dos campos, y el canal se
enciende:

| caso | predicha sin el par | predicha con el par | ganancia | brecha antes | brecha después | parte cerrada |
|---|---|---|---|---|---|---|
| `pneumonia_46f` | 80,0 | 90,70 | **+10,70** | -38,00 | -27,30 | **28,1 %** |
| `pneumonia_83m` | 80,0 | 85,93 | **+5,93** | -28,00 | -22,07 | **21,2 %** |

**Lo que prueba:** que la ruta es técnicamente viable: los dos campos existen, el núcleo los lee y la frecuencia se mueve, sin tocar `clinical_core/` ni abrir ninguna enmienda.

**Lo que NO prueba:** que la magnitud esté identificada: con el par declarado quedan 27,30 y 22,07 /min de brecha, así que elegir la ganancia por lo que cierra sería calibrar contra la respuesta del banco.

## 4 · «No dupliques física»: un canal, once declaraciones

| cuenta | cifra |
|---|---|
| canales comunes en el núcleo | **1** |
| lectores que el núcleo declara para él | 2 |
| familias con al menos un caso fallado | **10** |
| familias que declaran el par | 1 |
| de ésas, registradas | **0** |
| campos nuevos que haría falta añadir al núcleo | **0** |
| enmiendas que haría falta abrir | **0** |

**La lectura:** hay UN canal común y lo que falta es declararlo, no construirlo: once declaraciones de dos campos que el núcleo ya tiene, contra once fisiologías nuevas.

**El límite de la cuenta:** esta cuenta dice que la física no hace falta duplicarla; NO dice que una sola ganancia sirva para las once familias, que es una pregunta clínica y no de arquitectura.

## 5 · El tamaño de lo que habría que declarar, y si algo ya declarado lo ordena

La pregunta que decide la arquitectura no es si el canal se puede alimentar, sino **cuánto** haría falta y
**de dónde** saldría. Las dos se miden poniendo el producto `ganancia × estímulo` como única variable libre
y buscando por bisección el que deja la frecuencia predicha dentro del latido que el monitor muestra.

**Todos los 22 casos son alcanzables.** El techo de la reserva cronotrópica queda muy por encima de toda frecuencia observada del banco, así que ningún caso es inalcanzable: lo contrario de lo que pasa con el piso de saturación del candidato del asma.

**El producto necesario va de 0,2805 a 2,2789,
un factor de 8,12.** De los 22, sólo
**1** cae dentro de la envolvente que abarcan los propios valores de
sonda del núcleo (0,50). La magnitud queda, entonces, **fuera de lo que
las constantes del propio núcleo sugieren**: es un hueco declarado, no una elección.

**Lo que la dispersión significa:** una sola ganancia puede servir para todas las familias, pero el estímulo de llegada tiene que ser por paciente: entre el menor y el mayor hay un factor de ocho, y eso no lo absorbe una constante.

### 5.1 · Ninguna cantidad ya declarada ordena como el estímulo que haría falta

**Para qué se mide esto:** por su resultado negativo: si ninguna cantidad ya declarada ordena como el estímulo necesario, el estímulo hay que declararlo y no se puede derivar. El acuerdo de orden es
`(concordantes − discordantes) / pares comparables`, con los empates fuera, en aritmética declarada.

| cantidad ya declarada | acuerdo de orden | pares comparables |
|---|---|---|
| `lactate` | 0,528 | 212 |
| `spo2` | -0,443 | 201 |
| `crt_s` | 0,427 | 157 |
| `hb` | -0,224 | 214 |
| `sbp` | -0,311 | 212 |
| `dbp` | -0,317 | 208 |
| `glucose` | 0,080 | 213 |
| `k` | 0,524 | 21 |
| `arrival_oxygen_debt` | — | **constante en los 22**: no ordena nada |
| `arrival_delivery_ratio` | — | **constante en los 22**: no ordena nada |
| `arrival_lactate_excess` | — | **constante en los 22**: no ordena nada |
| `metabolic_demand_baseline` | — | **constante en los 22**: no ordena nada |
| `preload_fraction` | — | 22 casos no la declaran |
| `fio2` | — | **constante en los 22**: no ordena nada |

**El mejor acuerdo es `lactate`, con 0,528**, y **ninguna llega a 1**.
Cinco de las catorce candidatas son **constantes** en los 22 casos
(`arrival_delivery_ratio`, `arrival_lactate_excess`, `arrival_oxygen_debt`, `fio2`, `metabolic_demand_baseline`), así que por
construcción no pueden ordenar nada: es el mismo hallazgo de la deuda compartida que vale cero en todo el
banco.

**Lo que esta medición NO autoriza:** derivar el estímulo de la cantidad mejor correlacionada: seguiría siendo calibrar contra la respuesta del banco.

**La salvedad:** un acuerdo alto tampoco bastaría: el orden no fija la escala, y dos cantidades con el mismo orden dan frecuencias distintas.

## 6 · Dos configuraciones, no una · corrección del alcance de este documento

**Lo que este documento afirmaba de más.** El censo del §2 dice que el impulso de llegada vale cero en los
29 casos. Eso es cierto **en la configuración del banco con el perfil por omisión**, que es la
que `test_phase12_families_analysis.arrival_of` declara usar en su propia documentación. **No** lo es en la
configuración del adaptador registrado con su perfil comprometido, y esta sección la mide.

De los 29 casos, **15** tienen las dos
configuraciones (los que tienen adaptador) y 14 sólo la del
banco. Bajo el perfil comprometido, **6 tienen
impulso de llegada distinto de cero**:

| caso | intrínseca | impulso (banco) | impulso (comprometido) | brecha (banco) | brecha (comprometido) |
|---|---|---|---|---|---|
| `acs_54m_inferior` | 58,0 | 0,000000 | **0,155556** | 0,00 | 3,89 |
| `acs_70f_left_main` | 80,0 | 0,000000 | **0,125926** | -32,00 | -28,85 |
| `opioid_35m` | 68 | 0,000000 | **0,133333** | 0,00 | 3,33 |
| `opioid_67f` | 62 | 0,000000 | **0,155556** | 0,00 | 3,89 |
| `pulmonary_embolism_33f` | 80,0 | 0,000000 | **0,074074** | -44,00 | -42,15 |
| `pulmonary_embolism_61m` | 80,0 | 0,000000 | **0,631481** | -52,00 | -36,36 |

### 6.1 · Dos lecturas que engañan, y cómo se comprueban

**`arrival_state(...).hr` es `None` en todo caso y toda configuración** (sí),
porque el estado de arribo no deriva frecuencia: la frecuencia sale de `heart_rate_decomposition`. Leer ese
`None` como «el núcleo no deriva frecuencia para este perfil» confunde una propiedad universal con una del
perfil.

**`Anchors` no tiene un campo `intrinsic_heart_rate`**: el campo real es `intrinsic_sinus_rate`. Leer el
primero con un valor por omisión devuelve `None` y parece decir que el caso no declara su frecuencia
intrínseca. Y **el impulso vive en `arrival_state(anchors, profile).aux.sympathetic_drive`**: leerlo del estado devuelve `None` siempre. Las
dos cosas están fijadas por pruebas contra la propia estructura del núcleo.

## 7 · La guarda · la intrínseca y el impulso son una sola decisión

**La regla que la guarda exige:** un caso que declara frecuencia intrínseca Y recibe impulso de llegada debe seguir reproduciendo la frecuencia autorizada; las excepciones de hoy van nombradas una a una, de modo que una nueva rompe la construcción.

Medido, hoy **no se cumple**, así que esto es un **defecto abierto y no una deuda preventiva**
(sí).

**Y lo primero que hay que leer, al mismo nivel que las violaciones:** de los seis casos que reciben impulso, tres pierden una reproducción exacta y **tres reducen una brecha que ya existía**: el canal acierta en la mitad de los casos en que entra, así que la salida no es apagarlo.

Los 6 casos que declaran las dos cosas se parten en dos grupos, y la
mitad de cada lado:

**Pierden una reproducción exacta** (eran exactos con el perfil del banco y dejan de serlo):

| caso | intrínseca | impulso | predicha de más |
|---|---|---|---|
| `acs_54m_inferior` | 58,0 | 0,155556 | **+3,89 /min** |
| `opioid_35m` | 68 | 0,133333 | **+3,33 /min** |
| `opioid_67f` | 62 | 0,155556 | **+3,89 /min** |

**El impulso acerca en vez de alejar** (ya tenían brecha y la reducen):

| caso | brecha antes | brecha después |
|---|---|---|
| `acs_70f_left_main` | -32,00 | -28,85 |
| `pulmonary_embolism_33f` | -44,00 | -42,15 |
| `pulmonary_embolism_61m` | -52,00 | -36,36 |

**No todo impulso rompe**, y la guarda no confunde las dos cosas: nombra como excepción sólo a los que
pierden una reproducción exacta, con su magnitud, de modo que **un caso nuevo que entre al conjunto rompe la
construcción**. Ése es el punto de que sea una prueba y no una tabla.

**Limitación:** `INTRINSIC_RATE_AND_ARRIVAL_DRIVE_ARE_ONE_DECISION`. Deuda: `TD-863`.

**Lo que la guarda NO decide:** si la respuesta correcta es bajar el impulso, declarar otra intrínseca o que el canal no deba leer este caso: son tres salidas clínicas distintas y elegir una es decisión docente.

## 8 · Valor y costo, como dos dimensiones independientes

El apartado 8 autoriza «utilizar mecanismos comunes nuevos como dimensión de valor y costo de integración
como dimensión independiente». Van separadas, y **ninguna es un puntaje**.

| dimensión | medida |
|---|---|
| **valor** · casos cuya frecuencia el canal atiende | 22 de 29 |
| **valor** · familias alcanzadas | 10 |
| **costo** · campos nuevos del núcleo | 0 |
| **costo** · enmiendas | 0 |
| **costo** · lo que no se paga con código | la magnitud |

La magnitud de la ganancia y el estímulo de llegada de cada paciente: la precedencia febril demuestra que la ganancia mueve la frecuencia y no la cierra, así que identificar el punto es decisión docente.

**Por qué el costo es costo y no valor:** declarar el par en una familia cuya magnitud nadie identificó deja un arribo que no es el del paciente autorizado, que es exactamente lo que la compuerta de fidelidad del ácido-base ya rechaza en el asma.

**Por qué van separadas:** el valor se mide en casos y familias alcanzadas; el costo, en campos nuevos, enmiendas y decisiones docentes. Mezclarlos daría un número único que ninguna de las dos preguntas contesta.

## 9 · Estado, sin mezclar las categorías

| categoría | qué cae aquí |
|---|---|
| **implementado** | la capa de medición del canal y su arnés |
| **ejecutado experimentalmente** | el censo de la frecuencia de llegada de los 29 casos; los lectores de los seis adaptadores registrados; la precedencia febril |
| **integrado efectivamente** | **nada** · ningún adaptador registrado declara el par y la familia que lo declara no está registrada |
| **certificado técnicamente** | **nada de este ciclo** |
| **validado clínicamente** | **nada** |
| **disponible para usuarios** | **nada** · lo que ve el residente no cambió |

## 10 · Decisiones pendientes

1. **La magnitud de la ganancia y del estímulo de llegada de cada paciente**: la precedencia febril demuestra
   que la ganancia mueve la frecuencia y **no** la cierra, así que elegirla por lo que cierra sería calibrar
   contra la respuesta del banco.
2. **Si una sola ganancia sirve para las diez familias** o cada una necesita la suya: es una pregunta clínica
   y no de arquitectura, y esta capa no la contesta.
3. **Si la infección febril debe registrarse como adaptador**: hoy demuestra la ruta y no la integra.
4. **Si los casos del banco deben declarar una severidad de llegada** —el estímulo es exactamente esa
   cantidad—, que es la decisión que ya está abierta en el registro.

