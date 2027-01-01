# Informe consolidado — jornada del 2027-01-01

Cumple el apartado 36 del mandato maestro y el punto 12 del mandato ampliado del 2027-01-01. Sus siete secciones
son las siete que ese punto 12 enumera.

**Este informe describe el último estado realmente comprobado, no resultados esperados.** Cada cifra que aparece
aquí se midió sobre el árbol o se leyó de una corrida identificada; donde algo no se midió, se dice que no se midió.

**Estado al cierre de este documento:** cabeza `3510e29b` en `phase-13-integration`, publicada y comprobada contra
la remota. `demo-estable` intacta en `b3c9c58a`. `COMMON_CORE_RUNTIME_AUTHORITY = False`.

---

## A · Commits

Veintiséis commits sobre la cabeza con la que se abrió la jornada, en siete ramas integradas en
`phase-13-integration`.

| rama | qué trajo |
|---|---|
| `phase-14-eighth-certified` | La certificación de la octava enmienda y la inversión de las guardas que medían el estado anterior |
| `phase-15-substitution` | La sustitución efectiva de la presión de GI |
| `phase-15-parallel` | La tercera casilla del Management Trace y la medición del 3/17 en encuentros reales |
| `phase-15-debts` | Siete deudas, entre ellas `TD-2410`, `C-D34` y el enlace del opioide |
| `phase-15-state-change` | Las rojas que el cambio de estado dejó y la lista derivada de guardas dependientes del linaje |
| `phase-16-observable-reach` | El techo de atribución, que resultó ser dos líneas de código, y las tres clases de observable |
| `phase-16-engine-attribution` | El mapa de qué motor gobierna cada observable, medido con cuatro rompedores |

Cabezas de integración: `19b7425f` (certificación), `3c79ff73` (sustitución y Trace), `19468214` (la octava),
`2ea1ad5d` (las deudas y el sucesor V5), `3510e29b` (el cambio de estado y las guardas derivadas), `0511f114` (la
ocupación del Trace), `b66973f1` (las cinco rojas de la confirmación), `f8b6e4d9` (el techo de atribución),
`218483d2` (el mapa de motores) y **`b67670a9`** (las dos cachés ciegas de `TD-2952`), que es la cabeza con la que
se cierra este documento.

---

## B · Certificaciones

**La Enmienda 8 del núcleo común quedó certificada técnicamente.** Serie completa, con el candidato de cada
corrida y sus fallas, porque el mandato prohíbe confundir una corrida iniciada con una completada:

| corrida | candidato | fallas |
|---|---|---|
| `52978199332` | `3bc856ed` | 23 |
| `53011626726` | `51736012` | 11 |
| `53038495025` | `01f1b54a` | 6 |
| **`53053992665`** | **`27cb445e`** | **0** — 22 046 pruebas, 67 omitidas, **0 por configuración**, manifiesto `success` |

`core_lineage_verdict()` devuelve hoy `CERTIFIED` con `PHASE2_AMENDMENT_8` activo y **cero miembros fallidos**, y
lo devuelve **sin vista previa**, que es la única lectura que cuenta.

**Lo que la certificación NO es.** Es técnica: **nada quedó validado clínica ni educativamente**, y **ninguna
magnitud provisional quedó aprobada**. El propio registro de la octava declara `magnitudes_introduced: []`.

**La sexta y la séptima siguen `CANDIDATE`.** El mandato lo pide literalmente —«No marques retrospectivamente la
sexta o séptima como certificadas si sus propias certificaciones no ocurrieron»— y así están: la octava se
certificó directamente, que es lo que `TD-1900` resolvió, y las anteriores se **reconstruyen** desde ella en cada
verificación sin heredar su sello.

**Confirmación sin vista previa: de 47 fallas a 1, y luego a ninguna conocida.** La serie, con su candidato:

| corrida | candidato | fallas | errores | manifiesto |
|---|---|---|---|---|
| `53074248330` | `19b7425f` | **47** | 0 | 12 · 10 · 15 · 10 entre los cuatro fragmentos |
| `53104028249` | `3510e29b` | **4** | 1 | **cerrado**: esperadas 21 882 = vistas 21 882, 0 faltan, 0 duplicadas, 0 inesperadas |
| `53114749036` | `b66973f1` | **1** | 0 | fragmento 0 con **0 fallas**, rojo sólo por las 51 omisiones por configuración |
| `53133556665` | `b67670a9` | **1** | 0 | manifiesto cerrado (21 983 = 21 983); fragmentos 1, 2 y 3 verdes y **0 omisiones por configuración** |
| **`53150065735`** | **`04cf63b7`** | **0** | **0** | **VERDE. 22 295 pruebas, manifiesto cerrado (22 020 = 22 020), 0 omisiones por configuración en los cuatro fragmentos** |

De las 47 primeras, **43** las cubría `phase-14-eighth-certified`, **1** `phase-15-debts` y **4** la línea del cambio
de estado. Las cinco de `53104028249` se reprodujeron localmente y se cerraron por **tres causas distintas**, sin
admitir ninguna en una lista de excepciones. La única de `53114749036` era el censo de cachés de diccionario, y sus
dos cachés nuevas **eran de esta misma jornada**: se repararon con el token canónico en vez de mover el pin
(`TD-2952`).

**Y una de las rojas era cobertura perdida, no una falla.** El fragmento 0 de `53114749036` devolvió **0 fallas y 0
errores** y aun así quedó rojo, por **51 omisiones por configuración** cuyo motivo —«el linaje activo está en
`CANDIDATE`»— **ya era falso**: la guarda **deducía** el estado de que faltara la variable de entorno en vez de
leerlo. Al certificarse la octava, 51 pruebas obligatorias dejaron de correr sin que nadie lo notara. Reparada la
guarda para que **lea** el veredicto, las 51 **pasan todas** (`TD-2950`).

---

## C · Observables efectivamente transferidos

**Cero de diecisiete.**

Ésta es la cifra honesta y hay que leerla con precisión, porque durante la jornada circuló otra. El `3 / 17` que
aparece en material anterior es un **hipotético** —lo que la sala mostraría si alguien pusiera las diez banderas
del entorno de desarrollo—, y está publicado con ese rótulo y con sus tres configuraciones. **La cifra efectiva de
lo que el residente ve hoy es `0 / 17`**, medida en encuentros reales por dos líneas independientes: cero banderas
puestas, cero minutos comprometidos, 38 llamadas a `family_engine._surface`, y los diecisiete campos atribuidos al
motor heredado uno por uno, campo por campo.

**El techo estructural se midió, y resultó ser dos líneas de código, no una arquitectura.** `TD-2602` afirmaba que
para catorce campos «no hay ancla de procedencia que los cubra». **La premisa era falsa**: `advance_anchor` recibe el
punto comprometido **como parámetro** y no impone dominio; llamándolo tal cual está se obtiene un ancla de `hr` o de
`crt` que verifica contra su propio verificador. Lo que había era una lista blanca comprobada **antes** que la
evidencia y una **constante** `return LEGACY_ENGINE` en la vista de perfusión. Reparadas, el techo de atribución pasó
de **3 / 17 a 7 / 17** —`hr`, `spo2`, `respiratory_rate` y `crt` ganaron vía de lectura—. **Sigue siendo un
hipotético y la cifra efectiva no se movió.** Lo que queda estrecho es otra cosa: el **único sitio de llamada** del
escritor del ancla, y cambiarlo es cambiar lo que la autoridad **escribe** (`TD-2800`).

De los diez que siguen sin vía, la razón no es una lista de campos sino **dos**: cinco porque el valor es una
**palabra** y la procedencia viaja dentro del valor —los portadores son subclases de `int`/`float`—, y cinco porque
el valor **no está en `state["observable"]`** sino en el historial de diagnósticos. Por esa segunda razón
`hemoglobin_g_dl` y `lactate_mmol_l` siguen sin vía **pese a que el núcleo publica su misma cantidad**, y **no** por
una decisión docente (`TD-2802`).

**Y el denominador está mal, que es el hallazgo más incómodo de la jornada.** El encuentro tiene **24** observables,
no 17: 19 en `state["observable"]` y 5 canales de laboratorio que llegan por `state["diagnostics"]`. Los dos
conjuntos **no se contienen**: hay **7** observables que el heredado escribe cada minuto y que ningún campo de la
sala nombra (`discomfort`, `glucose_mg_dl`, `pain_score`, `pulse_present`, `rhythm`, `temperature_c`, `visual`) y
**5** campos de la sala que nunca viajan en el observable. Los 17 son lo que la sala **muestra**; los 24 son lo que
el encuentro **tiene**. Una cifra «x / 17» no cubre el encuentro, y la cifra honesta de la configuración con la capa
de sustitución es **3 de 24** (`TD-2850`). Cuál de los dos lleva la cifra de progreso —o si deben ser dos cifras con
su nombre— **es decisión docente y de metodología, y no se tomó**.

**El cuarto observable (`crt`) tiene las cuatro condiciones técnicas cerradas y sigue bloqueado por decisión
humana**: espera cuatro decisiones docentes **más un quinto requisito que nadie había nombrado** —
`display_derivation` sólo conoce la media arterial, así que sobre `perfusion` las dos etiquetas quedarían
**ausentes del observable**, y esa correspondencia palabra↔número es **`C-D4`**, abierta (`TD-2606`).

---

## D · Mecanismos heredados retirados

**Cero de veintiséis retirados. Uno dejó de gobernar su dominio, que no es lo mismo y es el hito de la jornada.**

El mandato pide, en su apartado 26, una octava comprobación: «Demostrar que el mecanismo heredado correspondiente
dejó de gobernar el dominio transferido». Para la **presión de la hemorragia digestiva** está demostrado, con un
experimento diseñado para **fallar si lo que hay es sobrescritura**: un rompedor envuelve `family_engine._surface`
y escribe valores absurdos (`sbp: 7`, `dbp: 3`) **después** de que el heredado corra.

| brazo | reloj del encuentro | llamadas a `_surface` | presión final (57 m) |
|---|---|---|---|
| sin la capa · limpio | `[0, 2, 12, 12, 17, 37]` | 38 | 103/63 |
| sin la capa · **centinela** | `[0, 2, 4, 4, 6, 8]` | **9** | **90/55** |
| con la capa · limpio | `[0, 2, 12, 12, 17, 37]` | 38 | 103/63 |
| con la capa · **centinela** | `[0, 2, 12, 12, 17, 37]` | 38 | **103/63** |

Sin la capa, sabotear al heredado convierte el encuentro en **otro paciente**. Con ella, no cambia nada, y es
idéntico en los dos casos de GI. **El heredado dejó de gobernar la presión: no la sobrescribe después.** El
centinela nunca llega a la pantalla en ningún brazo, que es exactamente por qué comparar valores finales no
distingue una cosa de la otra y hubo que medir el comportamiento.

**El mapa completo, campo por campo.** El centinela se extendió con tres rompedores más —un **marcador** de autoría
que escribe antes de `_surface` un valor que ningún motor produce y restaura lo que no se sobrescribió, un **núcleo
mudo** como control opuesto, y un **dato de llegada** que alcanza los canales que no salen de ninguna variable que el
motor evolucione—. Resultado: **3 de 24 los gobierna el núcleo** (`sbp`, `dbp`, `map`, en 46/46 y 45/45 minutos, con
la escritura heredada rechazada en **todos** sus minutos) y **21 el heredado**. Valor y trayectoria no discrepan en
ninguno de los 24. De los 19 campos del observable, el centinela de **uno** solo (`pulse_present`) mueve otro campo,
y son exactamente los tres de la presión, porque la autoridad lee el pulso: los otros 18 son salidas independientes.

**Siete de los diez turnos los calculan dos motores a la vez.** De las cinco intervenciones, cuatro mueven campos de
los dos motores y **el litro de cristaloide mueve sólo la presión**. Y con un control nuevo —el **reloj sin
intervención**, porque un delta de turno mezcla la orden con el tiempo—: de los 19 observables, **8 se mueven por lo
que el residente hizo** y **11 son idénticos tratado o no**; `mental_status` no difiere en **ningún** minuto.

**Dos hallazgos de seguridad, abiertos a decisión docente.** `TD-2851`: la sustitución **no tenía modo degradado, y
sus dos modos de fallo eran silenciosos**. Con `pulse_present = False` la autoridad se detiene y **el motor heredado
vuelve a gobernar la presión en medio del encuentro** (112/69 → 104/63), sin que nada en pantalla lo diga. Con el
núcleo mudo la capa **no** deja de rechazar y el campo **se congela en la llegada** (88/54/65 durante 45 minutos): el
control negativo esperaba que quedara *ausente*; medido, queda *quieto*, **que parece un paciente estable**.

*[2027-01-01, `TD-3001`: **una cifra de este párrafo estaba mal, y era mía.** Yo publiqué aquí que «los rechazos caen
de 138 a 60». La línea del modo degradado lo midió y la cifra no existe: al detenerse la autoridad, `publish` no
corría, así que la página **conservaba el informe del último turno con capa instalada** --seis rechazos-- y se
contaba diez veces. Peor que mudo: los diez turnos seguían afirmando que el dominio estaba **en propiedad** cuando ya
no lo estaba. Reparado, la serie real es `[6, 0, 0, 0, 0, 0, 0, 0, 0, 0]` y el total es **6**. El hallazgo de fondo
**no cambia**: la capa deja de rechazar y el heredado vuelve a gobernar.]*

**Y el silencio quedó cerrado, sin decidir qué significa.** La capa **deriva** tres estados --gobierna, se detuvo, el
núcleo no produjo valor-- del veredicto de cierre, del reloj y de si la autoridad escribió; la procedencia del turno
los lleva, y un informe anterior se lee como «no lo dice», nunca como «gobierna». El valor congelado ya no se
atribuye al motor heredado, que era **falso** --la capa rechazó esa escritura--, sino a **nadie**. Control negativo
sobre diez encuentros reales: con la autoridad sana **10/10 gobierna y 0 degradados**; con el centinela, 9 de 10
`STOPPED`; con el núcleo mudo, 9 de 10 `NO_CORE_VALUE` nombrando `sbp`, `dbp` y `map`; con la capa apagada, ninguno.
**Un lector falso que siempre diga «gobierna» revienta la comprobación** y nombra los brazos que rompe. El reloj
resultó imprescindible: un turno que no lo mueve y el núcleo mudo cierran con el **mismo** veredicto, y sin el reloj
son indistinguibles --ése era el silencio exacto--. Qué debe **pasar** en cada estado sigue siendo decisión docente
(`TD-3004`), y hoy el encuentro **no se detiene**: recorre los diez turnos y la presión final pasa de 114/70 a
104/63. Medido además que la detención *después* de gobernar **no es alcanzable por la página** (`TD-3002`), así que
«dejó de gobernar en el minuto 23» no ocurre hoy en ningún encuentro real. Y `TD-2852`: en esta configuración la norepinefrina detiene la autoridad y el encuentro
no puede continuar, porque el experimento nombra la concesión de presión y la semántica de norepinefrina está
promovida bajo **otra**.

**Lo que esto no autoriza a contar.** El apartado 33 enumera lo que **no** es integración fisiológica, y la
jornada se atuvo a ello: no se contaron como integración más pruebas, reparar el ejecutor, regenerar documentos,
registrar adaptadores, calcular cantidades que nadie lee, mostrar etiquetas sin gobernar su fuente, sobrescribir
resultados del heredado, ni retirar dependencias transitorias.

---

## E · Familias integradas

**Ninguna familia está íntegramente sostenida por el núcleo común.** La hemorragia digestiva es la más avanzada y
la única con autoridad viva de desarrollo, acotada a `sbp`, `dbp` y `map` derivada, a los dos casos
(`gi_bleed_57m`, `gi_bleed_72f`) y al entorno de desarrollo.

Dato medido que conviene no perder: **la consecuencia de una misma transfusión la calculan dos motores a la vez**
—la presión por el núcleo (85→89, 52→55, 63→66) y la frecuencia cardíaca, la respiratoria y el relleno capilar por
el heredado—. Es la forma concreta en que hoy conviven los dos motores dentro de una misma intervención.

`REGISTERED_ADAPTERS` son **11** y `ADAPTERS`, el corredor certificado, son **6**: son dos cosas distintas y no
deben sumarse ni confundirse.

---

## F · Resultados clínicos experimentales

Todos son **experimentales y reversibles**, bajo el apartado 24, y **ninguno está validado**.

**El enlace del opioide: no falta un valor, falta una forma.** Reproducido de forma independiente: en el techo de
cada caso la naloxona deja el PaCO₂ por debajo del de llegada **y** de lo normal (72,55 → 27,79 y 64,14 → 32,61
mmHg) y la saturación sigue **por debajo del 90 %**. Una brecha que persiste cuando su motor ya desapareció **no es
ventilatoria**; y con el enlace apagado la saturación no se aparta **ni una milésima** de la de llegada, de modo
que **la hipoxemia de llegada no tiene mecanismo en el modelo**. El control negativo lo cierra: a transmisión
completa, el PaCO₂ y la frecuencia respiratoria del minuto 40 son idénticos a los del techo y la saturación pasa de
82,9 % a 97,4 %, así que lo que separa los desenlaces es el **coeficiente** y no la ventilación. **Es decisión
docente, no un número que elegir.**

**`C-D34` resuelta por clasificación, no por número.** Cada rechazo de frontera queda en una de tres clases: el
núcleo declina anclar la llegada, la enfermedad alcanza la frontera sin tratar, o es un artefacto de la sonda.
Elegir el umbral habría significado fijar dos magnitudes TBD, y «tratar antes de medir» lo prohíbe el apartado 22.

**Hallazgo con consecuencia clínica, no reparado aquí (`TD-2651`):** el sondeo de la regla de desarrollo mide **un
caso con los escritores de otro**; con los suyos, el hemotórax completa sus cinco minutos. **Los dos casos de
trauma detenidos en la frontera son uno.** La cifra vive en registros sellados, así que corregirla exige un
registro sucesor.

---

## G · Limitaciones restantes

1. **Nadie ha revisado nada clínicamente en toda la jornada.** Ni una trayectoria, ni un parámetro, ni un
   resultado. Todo lo clínico sigue reservado a revisión humana: ratificación clínica definitiva, revisión docente
   formal, validación educativa, despliegue a residentes, políticas institucionales de datos y gastos.
2. **La cifra de integración efectiva es `0 / 17` y no debe presentarse de otro modo.** Lo que la jornada movió es
   la **evidencia** de que un dominio dejó de ser gobernado por el heredado, no el número de observables que el
   residente ve gobernados por el núcleo.
3. **67 guardas del árbol dependen del estado del linaje**, en 33 módulos, derivadas del árbol y no buscadas a
   mano: **47 pasarán de verde a rojo con la próxima promoción** y 19 siguen rojas hoy por la última. El módulo con
   más dependencias (19) es `test_phase3_gi_preauthority_review`, que **no estaba en ninguna lista previa**. Y
   **nueve módulos no se dejan ni recorrer** según ese estado: no fallan, **desaparecen**, y son la clase que ni un
   `grep` ni una barrida de verde/rojo alcanza.
4. **El ciclo documento → registro → índice se rompe sólo en ese orden**, y se tropezó con él tres veces
   (`TD-2406`, `TD-2555`, y una tercera en esta integración). Que haya pasado tres veces es el argumento de
   `TD-2555`, no una excepción.
5. **El despliegue de la demostración no se completó, y la causa NO es la aplicación.** Medido: el enlace responde
   **HTTP 200 `ok`** en `/~/+/_stcore/health` —la aplicación está viva y sirviendo— y **HTTP 303** en la raíz, hacia
   `share.streamlit.io/-/auth/app`, que es el muro de autenticación de **la plataforma**, no de la aplicación. La
   aplicación **sí cumple FD-CT-20**: `app.py` dibuja `build_identity.label()` con `st.caption` antes de que nadie
   inicie sesión, y este árbol publicaría `v0.24.13-clinical-encounter · build dd17529d65f6`. Lo que impide leerla es
   que el muro de Streamlit Cloud está **delante** de esa leyenda. Reapuntar la rama exige la consola de Streamlit
   Cloud, que esta sesión no tiene, y **no se pidieron credenciales para ella**.
6. **La confirmación integral sin vista previa cerró VERDE sobre `04cf63b7`** (corrida `53150065735`): **22 295
   pruebas, 0 fallas, 0 errores**, manifiesto cerrado (22 020 esperadas = 22 020 vistas, 0 faltan, 0 duplicadas, 0
   inesperadas) y **0 omisiones por configuración en los cuatro fragmentos**, con `MRS_CORE_CERTIFICATION_PREVIEW`
   vacío. Es el **primer verde sin vista previa de la jornada** y cumple el punto 2 del mandato ampliado. El camino
   fue `47 → 4 + 1 error → 1 → 0`, y cada paso se cerró reproduciendo la falla localmente, nunca deseleccionando.
   Lo que sí
   está medido es la tendencia de las tres anteriores: 47 → 4 → 1 fallas, con el manifiesto cerrado y exacto.
7. **Ninguna de las mediciones de esta jornada es una revisión clínica.** El apartado 29 lo permite expresamente
   —«Puedes realizar revisión preliminar estructurada mediante IA, pero no registrarla como revisión clínica
   humana»— y así se hizo: nada se registró en el almacén de revisión, nada cuenta para ninguna retención, y un
   dato clínico que apareció medido (la hemoglobina que va de **6,7 a 6,2 g/dL** tras 2 unidades de concentrado más
   1 L de cristaloide con sangrado activo) quedó **registrado con sus causas nombradas y sin juzgar**, porque
   juzgarlo es juicio clínico.
8. **El piloto con residentes sigue pospuesto**, no cancelado, con sus dos candidatos preservados por SHA.
   `pilot-residents-v1` no es utilizable con residentes hasta resolver `TD-168`.

---

## Qué quedó en marcha al cerrar este documento

**Las cuatro líneas de la Fase 16 publicaron y quedaron integradas.** `phase-16-trace-curriculum` (la ocupación del
Trace: 108 celdas, 82 con valor, 11 `NOT_EXPRESSED` de las cuales **9 en campos que ninguna casilla pregunta**),
`phase-16-observable-reach` (el techo, que eran dos líneas), `phase-16-engine-attribution` (el mapa de motores y el
denominador de 24) y `phase-16-degraded-mode` (los tres estados de la capa, y la corrección de `TD-3001`). Ninguna
amplió autoridad ni cambió lo que ve el residente.

**Nada sigue abierto mecánicamente**: la confirmación sin vista previa cerró verde sobre `04cf63b7` y ninguna línea
queda viva. Lo que queda son **decisiones**, y tres esperan al usuario, planteadas y registradas, **sin resolver en
silencio**:

1. **el apartado 28 del mandato habla de doce observables del Management Trace y el árbol declara ocho piezas y siete
   dimensiones** (`TD-2900`), planteada tres veces y **sin inventar doce nombres**;
2. **el denominador del progreso**: `17` es lo que la sala muestra y `24` lo que el encuentro tiene, y los dos
   conjuntos **no se contienen** (`TD-2850`);
3. **qué debe pasar en cada estado degradado** (`TD-3004`): hoy el encuentro **no se detiene**, el residente **no ve
   nada**, y el retroceso al motor heredado ocurre **de hecho** --ahora declarado en el registro, que no es lo mismo
   que decidido--.

**Cuatro cifras que yo publiqué resultaron falsas al medirlas, y las cuatro las corrigió la medición, no el
criterio:** que catorce observables no tuvieran ancla de procedencia (eran dos líneas de código), que el residente
viera dos motores (`LEGACY_ENGINE` es el nombre de la variable cuyo valor es el único motor), que los rechazos
cayeran de 138 a 60 (era un turno contado diez veces; son 6) y que la huella de build no fuera legible por culpa de
la aplicación (la aplicación cumple; el muro es de la plataforma). Queda dicho aquí porque un informe que sólo
recoge los aciertos no sirve para decidir.

Las decisiones que quedaron explícitamente para revisión humana, sin excepción: ratificación clínica definitiva,
revisión docente formal, validación educativa, despliegue a residentes o uso asistencial, políticas institucionales
de datos y gastos no autorizados. **Nadie ha revisado nada clínicamente en toda la jornada.**
