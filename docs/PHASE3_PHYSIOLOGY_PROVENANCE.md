# La procedencia fisiológica de cada valor, y la mezcla que falla cerrado (`TD-227`)

**Qué es.** El mecanismo y la medición de una sola frase del mandato docente: «no presentes respuestas del motor
heredado como respuestas certificadas del núcleo común». Lleva cuatro cosas: un eje de procedencia nuevo —el motor
de registro de cada valor—, una compuerta que rechaza una lectura que junta dos motores sin declararlo y **nombra
el campo**, el inventario medido de los dos casos de hemorragia digestiva campo por campo e intervención por
intervención, y la verificación de la secuencia que el mandato pide mirar en `R2-01`: presión que sube sin mejoría
concordante de flujo y perfusión.

**Qué no es.** No es una pantalla. **Ninguna lectura de la aplicación pasa hoy por esta compuerta**: enchufarla es
una decisión docente y arquitectónica que este documento deja medida y nombrada, no tomada. No hay fisiología
nueva, ningún parámetro elegido ni calibrado, ninguna autoridad ampliada, ninguna concesión ni instantánea tocada,
ninguna IA y ningún puntaje. Medir la compuerta de la autoridad no la abre.

---

## 1 · La capa: un valor no sale sin decir qué motor lo produjo

El eje es **el motor de registro**. Son cuatro, y sólo uno puede producir un valor certificado:

- `LEGACY_FAMILY_ENGINE` — el motor de familias heredado, que es y ha sido la única autoridad en tiempo de ejecución (`COMMON_CORE_RUNTIME_AUTHORITY = False`).
- `COMMON_CORE_SHADOW_WITHOUT_AUTHORITY` — el núcleo común corriendo en sombra: calcula el valor, no gobierna nada, no lo ve el residente y no entra en la puntuación.
- `CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY` — la autoridad viva de desarrollo de presión de GI, con su concesión publicada y su instantánea ratificada, en un minuto que comprometió — **el único que puede ser certificado**, y sólo con su testigo.
- `NO_ENGINE_THE_ORDER_WAS_RECORDED_AND_NOT_MODELLED` — ningún motor: el encuentro registró la orden y no modeló ningún efecto de ella.

Las procedencias de la lectura heredada **no se reescriben**: son literalmente las de `TD-227` (`test_case_trajectories.PROVENANCE`), y esta capa añade 2 —una por cada motor que aquélla no nombraba—. El eje de *cómo* se obtuvo un valor (`OBSERVED`, `AUTHORED`, `MODEL_DERIVED`, …) sigue siendo el del registro determinista (`clinical_trace.py`) y no se duplica: un mismo valor puede llevar los dos ejes, que responden a preguntas distintas —de dónde se leyó, y qué motor lo calculó—.

**Lo que hace imposible la confusión, y no sólo improbable.** `certified` no es un campo que se escriba: es una propiedad derivada del motor, y el motor certificado exige un testigo cuya concesión, caso, canal, entorno y minuto comprometido se **leen del repositorio**. Una lectura que junta dos motores sólo sale si los declara. Los controles son **positivos**: los casos prohibidos se construyen y se comprueba que la compuerta los rechaza, en vez de dar por hecho que nadie los construirá.

**Los 9 casos que la compuerta rechaza, con el mensaje que da cada uno:**

- `a_case_the_grant_does_not_name` → «sbp: la concesión GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12 no nombra el caso 'pulmonary_edema_58m'».
- `a_channel_no_grant_governs` → «hr: la concesión GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12 no gobierna ese canal (su dominio es ['sbp', 'dbp', 'map'])».
- `a_grant_the_repository_does_not_publish` → «sbp: el testigo nombra la concesión 'GI_PRESSURE_AUTHORITY_GRANT_V99', que el repositorio no publica como vigente».
- `a_legacy_value_borrowing_a_witness` → «hr: la produce LEGACY_FAMILY_ENGINE y lleva un testigo de la autoridad: un valor que no viene de la autoridad no se acredita con el testigo de otra lectura».
- `a_legacy_value_dressed_as_certified` → «sbp: una lectura certificada exige el testigo de la autoridad, y no hay ninguno».
- `a_superseded_grant` → «sbp: el testigo nombra la concesión 'GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V1', que está **sustituida** por 'GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12': una lectura no se certifica con una versión que ya no gobierna».
- `one_field_two_engines` → «la presión de un minuto comprometido: sbp: la misma lectura lleva el valor de dos motores (CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY y LEGACY_FAMILY_ENGINE) bajo un solo nombre».
- `the_mix_declaring_only_one_engine` → «la sala de un minuto comprometido: hr: lo produce LEGACY_FAMILY_ENGINE y la lectura no lo declara».
- `the_mix_without_declaring_it` → «la sala de un minuto comprometido: sbp: lo produce CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY y la lectura no lo declara; hr: lo produce LEGACY_FAMILY_ENGINE y la lectura no lo declara».

**El control del control.** La misma mezcla del vasopresor, declarada, sí sale: `CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY`, `LEGACY_FAMILY_ENGINE`, con la concesión `GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12`, el campo certificado `sbp` y el no certificado `hr`, cada uno con su procedencia. Si la compuerta rechazara todo, no serviría de nada.


## 2 · El inventario medido de los dos casos de hemorragia digestiva

Jugado sobre el encuentro real, no leído de una lista: el mismo arribo dos veces —con la intervención y sólo esperando— cada 5 minutos hasta el minuto 60. Un campo «se mueve» bajo una intervención cuando las dos lecturas difieren en algún minuto; no hay umbral.

**Qué concesión gobierna, resuelta y no escrita.** Las vigentes son `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V14` (versión 14) para los canales de presión y `GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12` (versión 12) para la orden de vasopresor, con 24 versiones sustituidas entre las dos. Se resuelven por la indirección del repositorio (`test_grant_version.live`), no por una constante. La medición de `TD-227` nombraba dos versiones **sustituidas**, escritas como constantes; desde el cierre de `TD-295` resuelve también por la indirección y nombra `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V14` y `GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12`, que son las vigentes. El alcance no cambió —mismos canales, mismos casos, mismo entorno—: cambió el nombre que se cita.

### `gi_bleed_57m`

La familia declara modelar `blood`, `ppi`, `consult`. La sala muestra 14 campos. La concesión de presión vigente nombra los canales `sbp`, `dbp`, `map`, y la del vasopresor nombra la orden `norepinephrine`; las dos nombran este caso: sí.

| Intervención | ¿la familia la declara? | ¿una vía certificada la nombra? | primer minuto que difiere de esperar | campos que mueve | campos que no mueve |
|---|---|---|---|---|---|
| `blood` | sí | no | 5 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, frecuencia respiratoria, presión sistólica, trabajo respiratorio | 7 |
| `ppi` | sí | no | 5 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, frecuencia respiratoria, presión sistólica, trabajo respiratorio | 7 |
| `consult` | sí | no | — | **ninguno** | 14 |
| `fluid` | no | no | 5 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, frecuencia respiratoria, presión sistólica, trabajo respiratorio | 7 |
| `norepinephrine` | no | sí | 5 | presión diastólica, presión media, presión sistólica | 11 |

«Se mueve» no dice **cuánto**: sin umbral, una décima cuenta igual que treinta milímetros. Al final del alcance medido (minuto 60), presión sistólica y relleno capilar de cada intervención, al lado de esperar sin intervenir:

| Intervención | presión sistólica | relleno capilar |
|---|---|---|
| *esperar sin intervenir* | 80 mmHg | 5.7 s |
| `blood` | 112 mmHg | 2.8 s |
| `ppi` | 82 mmHg | 5.6 s |
| `consult` | 80 mmHg | 5.7 s |
| `fluid` | 83 mmHg | 5.4 s |
| `norepinephrine` | 92 mmHg | 5.7 s |

Y por campo, el motor de registro de hoy y el que daría la configuración de desarrollo publicada:

| Campo | motor de registro hoy | procedencia bajo la orden de vasopresor | ¿la nombra una concesión? | motor bajo la configuración publicada | ¿se mueve con el vasopresor? | ¿con los glóbulos? |
|---|---|---|---|---|---|---|
| relleno capilar | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | sí |
| presión diastólica | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` | sí | `CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY` | sí | sí |
| glucemia | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| frecuencia cardíaca | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | sí |
| presión media | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` | sí | `CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY` | sí | sí |
| estado de consciencia | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| pulso | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| frecuencia respiratoria | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | sí |
| soporte respiratorio | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| ritmo | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| presión sistólica | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` | sí | `CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY` | sí | sí |
| saturación | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| temperatura | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| trabajo respiratorio | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | sí |

### `gi_bleed_72f`

La familia declara modelar `blood`, `ppi`, `consult`. La sala muestra 14 campos. La concesión de presión vigente nombra los canales `sbp`, `dbp`, `map`, y la del vasopresor nombra la orden `norepinephrine`; las dos nombran este caso: sí.

| Intervención | ¿la familia la declara? | ¿una vía certificada la nombra? | primer minuto que difiere de esperar | campos que mueve | campos que no mueve |
|---|---|---|---|---|---|
| `blood` | sí | no | 5 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, frecuencia respiratoria, ritmo, presión sistólica, trabajo respiratorio | 6 |
| `ppi` | sí | no | 5 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, frecuencia respiratoria, presión sistólica, trabajo respiratorio | 7 |
| `consult` | sí | no | — | **ninguno** | 14 |
| `fluid` | no | no | 5 | relleno capilar, presión diastólica, frecuencia cardíaca, presión media, frecuencia respiratoria, presión sistólica, trabajo respiratorio | 7 |
| `norepinephrine` | no | sí | 5 | presión diastólica, presión media, presión sistólica | 11 |

«Se mueve» no dice **cuánto**: sin umbral, una décima cuenta igual que treinta milímetros. Al final del alcance medido (minuto 60), presión sistólica y relleno capilar de cada intervención, al lado de esperar sin intervenir:

| Intervención | presión sistólica | relleno capilar |
|---|---|---|
| *esperar sin intervenir* | 90 mmHg | 4.7 s |
| `blood` | 122 mmHg | 2 s |
| `ppi` | 92 mmHg | 4.6 s |
| `consult` | 90 mmHg | 4.7 s |
| `fluid` | 93 mmHg | 4.4 s |
| `norepinephrine` | 102 mmHg | 4.7 s |

Y por campo, el motor de registro de hoy y el que daría la configuración de desarrollo publicada:

| Campo | motor de registro hoy | procedencia bajo la orden de vasopresor | ¿la nombra una concesión? | motor bajo la configuración publicada | ¿se mueve con el vasopresor? | ¿con los glóbulos? |
|---|---|---|---|---|---|---|
| relleno capilar | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | sí |
| presión diastólica | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` | sí | `CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY` | sí | sí |
| glucemia | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| frecuencia cardíaca | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | sí |
| presión media | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` | sí | `CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY` | sí | sí |
| estado de consciencia | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| pulso | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| frecuencia respiratoria | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | sí |
| soporte respiratorio | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| ritmo | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | sí |
| presión sistólica | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_IN_A_DOMAIN_A_CERTIFIED_PATH_WOULD_GOVERN` | sí | `CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY` | sí | sí |
| saturación | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| temperatura | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | no |
| trabajo respiratorio | `LEGACY_FAMILY_ENGINE` | `LEGACY_ENGINE_OUTSIDE_THE_DECLARED_ACTIONS` | no | `LEGACY_FAMILY_ENGINE` | no | sí |

**Lo que la tabla dice y hay que leer entero.** Hoy **todos** los campos de los dos casos salen del motor heredado, el vasopresor incluido, que no está entre las acciones que la familia declara. Bajo la configuración de desarrollo publicada, los tres canales de presión —y sólo ésos— los gobernaría una autoridad certificada: es decir, en los dos casos la lectura que el residente ve quedaría **partida entre dos motores dentro de la misma pantalla**, con la presión certificada y todo lo demás no, y hoy nada en la lectura lo dice. Esa es la frontera por canal que `TD-242` nombró y que este inventario mide campo por campo.


## 3 · `R2-01` · la secuencia posterior a un aumento de presión que los otros indicadores no acompañan

**La secuencia, definida una vez:** la presión sube y el relleno capilar NO mejora en el mismo paso: un aumento de presión que la perfusión no acompaña. Medida sobre las 480 transiciones de minuto de las 20 trayectorias **ya certificadas y almacenadas** del conjunto `GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_2`, cargado y verificado por el lector docente real (digesto `16059cb1276e…`).

**Ocurre.** No hubo que fabricarla y no se tocó ningún parámetro. Antes del número, lo que el propio registro declara de su conjunto: 4 de 20 trayectorias repiten el curso de otra porque un paso de su plan nunca se alcanzó (`3B-F-B`, `3B-F-D`, `3B-F-E`, `3B-F-J`), así que los cursos distintos son menos que las pantallas:

- en la serie del núcleo común, **21 pasos** de **10 de 20** trayectorias;
- en los puntos de decisión —el muestreo que de verdad se lee—, **9 de 140** pares en el núcleo y **5 de 140** en la sala, con 5 coincidentes;
- el paso más ancho medido: `3B-M-E`, del minuto 75 al 80: la sistólica del núcleo pasa de 88.67 a 103.49 mmHg y el relleno de 4.97 a 5.35 s, con el gasto relativo cayendo de 1.008 a 0.912 y el lactato quieto en 4.4.

**Y qué pasa después, que es lo que el mandato pide verificar.** Medido en la lectura que el residente ve —la del motor heredado— jugando el vasopresor solo contra no hacer nada, en `gi_bleed_57m`: la sistólica queda **+12 mmHg** en el minuto 5 y **+12 mmHg** en el minuto 60 —la ganancia no se erosiona, aunque la presión absoluta siga cayendo con el sangrado—, mientras relleno capilar, frecuencia cardíaca, estado de consciencia, frecuencia respiratoria quedan **idénticos a no haber intervenido en todos los minutos medidos**, cifra por cifra. No es que mejoren poco: no se mueven. Con los glóbulos, en el mismo caso y los mismos minutos, la ganancia va de +3 a +32 mmHg y los otros indicadores sí acompañan, de modo que la disociación no es una propiedad del horizonte.

| Minuto | esperar sin intervenir | con el vasopresor | con los glóbulos |
|---|---|---|---|
| 5 | PAS 87 · FC 124 · relleno 5.1 s · FR 26 | PAS 99 · FC 124 · relleno 5.1 s · FR 26 | PAS 90 · FC 123 · relleno 4.8 s · FR 25 |
| 15 | PAS 86 · FC 125 · relleno 5.2 s · FR 27 | PAS 98 · FC 125 · relleno 5.2 s · FR 27 | PAS 94 · FC 121 · relleno 4.5 s · FR 24 |
| 30 | PAS 84 · FC 126 · relleno 5.4 s · FR 27 | PAS 96 · FC 126 · relleno 5.4 s · FR 27 | PAS 100 · FC 117 · relleno 3.9 s · FR 22 |
| 60 | PAS 80 · FC 128 · relleno 5.7 s · FR 29 | PAS 92 · FC 128 · relleno 5.7 s · FR 29 | PAS 112 · FC 111 · relleno 2.8 s · FR 18 |

**El hallazgo de procedencia, que es el que importa aquí.** La secuencia existe en los dos motores, y **no en los mismos pasos**: en 4 de los 9 pares en que la serie del núcleo la enseña, la sala enseña **lo contrario** —el relleno mejorando— en el mismo minuto del mismo encuentro.

| Trayectoria | minutos | núcleo: presión → relleno | sala: presión → relleno |
|---|---|---|---|
| `3B-M-C` | 45 → 60 | 104→104 mmHg · 5.4→5.4 s | 104→104 mmHg · 4.3→3.9 s |
| `3B-M-C` | 75 → 90 | 105→105 mmHg · 5.3→5.3 s | 105→105 mmHg · 3.4→2.9 s |
| `3B-F-C` | 45 → 60 | 116→116 mmHg · 4.4→4.4 s | 116→116 mmHg · 3.3→2.9 s |
| `3B-F-C` | 75 → 90 | 117→117 mmHg · 4.3→4.3 s | 117→117 mmHg · 2.4→2 s |

Y el fondo del asunto: el relleno de la sala está por **debajo de 3 s** —perfusión normal— en **61 de 160** puntos de decisión con el sangrado no controlado, y el del núcleo en **0 de 160**. Quien lea la secuencia en una pantalla sin saber de qué motor sale cada número no está leyendo una fisiología: está leyendo dos.

**Lo que esta sección no hace.** No elige cuál de los dos motores acierta —`TD-242` y la revisión preliminar de E4 ya dejaron medido que ninguno lo hace—, no recalibra nada y no amplía el horizonte para que la secuencia se vea mejor.


## 4 · Presión, flujo y perfusión: tres nombres, dos cantidades y una reparametrización

El encargo pide tratarlos como tres cosas con evidencia separada. Medido sobre los 480 minutos de mecanismo que el registro almacenado trae:

- **presión y flujo son el mismo número en 300 de 480 minutos**, exactamente iguales;
- en los 180 restantes difieren, y en **180 de 180** la diferencia es **exactamente el tono** (`pressure_rel = output_rel × T`, con 0 excepciones). Lo único que separa la presión del flujo en este modelo es el vasopresor;
- **la perfusión no añade evidencia al flujo**: el relleno capilar es una función afín del gasto relativo en **20 de 20** trayectorias, con un residuo máximo de **0.00574 s** y pendientes entre -4.0121 y -3.9902 s por unidad de gasto. Es el mismo número en otras unidades, más la constante de llegada;
- **y el control de ese ajuste**: el mismo relleno contra la **presión** relativa deja un residuo máximo de **0.71558 s** —125 veces mayor— con pendientes de -5.9558 a -0.3902. El relleno **es** el flujo y **no es** la presión: no es un artefacto de ajustar cualquier cosa;
- **el lactato, que sería la evidencia separada, no se mueve**: su recorrido más ancho en dos horas es 0.5 mmol/L y en 10 de 20 trayectorias no se mueve en absoluto. La causa aguas arriba está medida y no es de esta línea: los dos casos **no declaran severidad de llegada**, la deuda compartida vale cero y por eso no hay qué aclarar (`docs/PHASE3_GI_E4_AI_PRELIMINARY_REVIEW.md`, D0).

**Dónde el modelo no los separa, dicho sin rodeos.** En el núcleo común hay **dos** cantidades independientes —el gasto y el tono— presentadas con **tres** nombres: la presión es el gasto por el tono y la perfusión es el gasto reescalado. El único eje que de verdad separa presión de perfusión es el vasopresor, y es justo el que produce la secuencia de la sección 3.

**Y en la lectura que el residente ve.** Medido sobre el encuentro real de `gi_bleed_57m`: con el vasopresor solo, relleno capilar, frecuencia cardíaca, estado de consciencia, frecuencia respiratoria son **idénticos a no intervenir**, mientras la presión sube. En el motor heredado la presión y la perfusión tampoco comparten vía —el refuerzo del vasopresor entra en la presión y no toca el relleno—, de modo que los dos motores separan presión de perfusión **por el mismo sitio** y discrepan en el valor, no en la estructura.


## 5 · Qué lecturas pasan hoy por la compuerta: ninguna, y lo que costaría

La capa existe y está probada; **no está enchufada**. Decir eso con un número es lo honesto, y el número es éste:

- módulos raíz de la aplicación: 370;
- los que leen el dominio de presión (`sbp`, `dbp`, `map`) del estado visible: **57**, con **415** lecturas; los más cargados: `coupled_encounter.py` (37), `clinical_physiology.py` (33), `app.py` (30), `runtime_authority.py` (26), `development_management_trace.py` (22);
- de ésas, las que pasan por una vista explícita que diga de qué motor sale el valor: **11**;
- las que pasan por esta compuerta: **0**.

**La asimetría que esto deja a la vista.** El otro campo que una autoridad de desarrollo escribiría —`mental_status`— ya tiene su capa de vista explícita desde `P3-211`: 36 módulos lo leen con 129 lecturas, de las que 5 pasan por `observable_view.mental_status_for(state, reader_id)`, 0 tienen permitido ver el valor común, y un intento de dárselo a un lector congelado se rechaza. El dominio de presión, que es el **único** que una autoridad certificada escribe hoy de verdad, tiene desde `FD-ROUTE-01` su propia vista explícita (`physiology_view`), por la que piden el valor los 11 lectores de los dos lotes de enrutado; el resto del dominio lo consume del campo vivo **sin saber quién lo puso**, y por eso `UNROUTED_DOMAIN_READERS_REMAIN` sigue siendo la condición estructural que impide que ningún lector vea el valor del núcleo común.

**Por qué no se enchufó aquí.** Porque no es una línea de código sino una decisión: con 415 lecturas, enrutarlas cambia la forma de lo que se congela en cada evento del encuentro —`app.py::learner_vitals_snapshot` y `app.py::management_state_snapshot`, que son la persistencia de la que cuelgan la traza, las revisiones y los registros ya sellados— y lo que el residente ve en su pantalla. Qué se enruta primero, qué ve el residente y qué ve sólo el registro son decisiones docentes y arquitectónicas que esta línea deja planteadas con su medida.


## 6 · Lo que esta línea no hizo

- **No abrió ninguna autoridad.** `COMMON_CORE_RUNTIME_AUTHORITY`, leída de `runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY`: `False`. La compuerta de la autoridad viva de desarrollo de presión de GI cumple 10 de 10 condiciones **con la configuración de desarrollo con que se mide** —banderas del operador, entorno y concesión—, que es lo que la decisión docente de FD-P3-203 ya autorizaba y la promoción de la Enmienda 5 deja de retener. En un proceso ORDINARIO, el de la aplicación, cumple 6 de 10 y falla `authority_flag`, `approved_snapshot`, `environment`, `explicit_development_grant`: **no abre**. Esta capa lo dice midiéndolo, no afirmándolo, y no enciende ninguna de las dos configuraciones.
- **No tocó la fisiología.** Ni un parámetro elegido o calibrado, ni `clinical_core/`, ni el lector, ni `validation/`, ni los baselines, ni ningún registro sellado de `docs/revision/`.
- **No fabricó la secuencia.** Ocurre en el material que ya estaba almacenado; el mandato prohíbe expresamente mover la fisiología para producir oportunidades educativas, y no se movió.
- **No cambió ninguna pantalla.** Lo que ve el residente y lo que ve la persona docente es, byte por byte, lo de antes.
- **No tomó ninguna decisión docente.** Ni sobre si el motor heredado debe seguir ejecutando un vasopresor que la familia no declara, ni sobre qué lectores se enrutan, ni sobre cuál de los dos motores acierta en el relleno, la frecuencia o la consciencia.
- **Sin IA.** Ninguna ruta de este módulo llama a ningún modelo.


---

## Apéndice técnico

- **Dónde está el código.** `test_physiology_provenance.py` (la capa y la medición) y
  `test_phase3_physiology_provenance.py` (las pruebas, con sus controles). El prefijo `test_` es deliberado: las
  guardas que cuentan los módulos raíz de la aplicación lo excluyen, y este módulo no lo importa ningún módulo del
  runtime.
- **De dónde sale cada número.** Del motor real jugado con semilla fija (1234) y del registro
  `docs/revision/PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json`, cargado y verificado por el lector docente (`faculty_gi_review.load_set`). Ningún valor clínico de
  este documento está escrito a mano.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad y sin reloj. Dos corridas dan los mismos bytes y una
  prueba lo compara.
- **Deuda que este documento nombra.** `TD-206` (el linaje que cierra la compuerta), `TD-227` (los dos proveedores
  de una orden), `TD-242` (la frontera por canal), y las que esta línea abre: `TD-290` a `TD-295`.
- **Huella de lo medido**, para que un cambio de medición no pase inadvertido:

  - `physiology_provenance_v1` → `d3e36f4410a8cc850dcb86e73f3795121f50fc6ecfb9b5edeee8ccc8d9910e81`

**Sin:** fisiología nueva, parámetro elegido o calibrado, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad; sin tocar ninguna
concesión ni instantánea; sin cambiar ninguna pantalla; sin IA; sin puntaje, ranking ni tabla de posiciones; sin
iniciar el piloto.
