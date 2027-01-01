# Fase 15 · Qué motor gobierna cada observable hoy, y la prueba de que el heredado dejó de gobernar

**Qué es esto.** La medición que la autorización expresa del 2027-01-01 pide en su apartado 5 —«comprueba mediante
encuentros completos y trazabilidad de ejecución **qué motor determina cada observable**, cada transición
fisiológica y cada consecuencia de las intervenciones»— y la activación de la sustitución efectiva que autoriza en
su apartado 4: «el núcleo debe sustituir al motor heredado, **no sobrescribir posteriormente sus resultados**».

**Qué NO es.** **No es una validación clínica** ni educativa. **Ninguna persona docente** ha revisado ninguna de
estas trayectorias. No es una certificación, no es una ampliación de autoridad y no cambia lo que ve un residente
fuera del experimento de desarrollo ya autorizado. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`,
`clinical_core/` no se tocó, el lector congelado no se tocó, `family_engine.py` **no se editó**, ninguna concesión
ni instantánea se movió y ningún registro sellado se reescribió. `demo-estable` y el despliegue de Nathan y Sofía
quedan intactos; el piloto formal sigue pospuesto.

---

## 1 · Lo primero: la cifra de la sala, medida y no deducida

Al certificarse técnicamente la Enmienda 8, los documentos derivados pasaron de «observables que el núcleo gobierna
efectivamente · sala: **0 / 17**» a «**3 / 17**». El cambio no fue una integración: fue que la última condición que
cerraba la compuerta de autoridad de desarrollo de presión de GI era el estado `CANDIDATE` del núcleo, y la
certificación la abrió.

**Qué es exactamente ese 3 / 17, medido llamando a la compuerta y no leyendo un documento:** es el **hipotético**
«si alguien pusiera las diez banderas». La consulta que lo produce (`the_authority_gate_today()`) construye un
diccionario con las diez y pregunta si se abriría. Hoy se abriría: sus **diez** condiciones pasan y ninguna falla.

**Qué es la configuración por omisión, medida en un encuentro real ejecutado por las pantallas:**

| lo medido, por omisión (ninguna bandera puesta) | cifra |
|---|---|
| banderas de la configuración de desarrollo autorizada que este proceso nombra | **0 de 6** |
| sitio de autoridad en la sesión | **no existe** |
| minutos que la autoridad comprometió | **0** |
| llamadas reales de `family_engine._surface` | **38** (una por minuto simulado) |
| campos de los 17 que la atribución da al núcleo | **0** |
| campos de los 17 que la atribución da al motor heredado | **17** |

`COMMON_CORE_RUNTIME_AUTHORITY` se comprobó, no se supuso: vale `False`.

**Y qué condiciones quedan entre el estado de hoy y que la autoridad de presión de GI ejecute de verdad.** Medido
preguntando a la compuerta con un entorno **vacío** (`the_authority_gate_by_default()`): quedan **cuatro**, y las
cuatro son de **configuración de proceso**, no aprobaciones que falten —

`approved_snapshot`, `authority_flag`, `environment`, `explicit_development_grant`.

Es decir: desde la certificación **no queda ninguna condición que exija una decisión nueva** para que la autoridad
de presión de GI ejecute; lo que queda es que un proceso nombre la configuración de desarrollo autorizada, que es
justamente el alcance que la decisión docente le puso. La condición del linaje (`phase2_digest`) pasa porque el
núcleo activo está **certificado**, y eso se comprueba en una prueba que volvería a ponerse roja si regresara a
`CANDIDATE`.

### 1.1 · Por eso la cifra tiene tres valores, y cada uno dice su configuración

| configuración | cifra | qué es |
|---|---|---|
| **por omisión** | **0 / 17** | el núcleo común no corre; los 17 campos los calcula y los escribe el motor heredado |
| **desarrollo autorizado, sin la capa de sustitución** | **3 / 17 sobrescritos** | la autoridad reescribe la presión al cerrar cada turno, y el motor heredado la calculó y la escribió igual, 38 veces. **El apartado 33 del mandato prohíbe contabilizarlo** como integración fisiológica |
| **desarrollo autorizado, con la capa de sustitución** | **3 / 17 gobernados** | ninguna escritura heredada del dominio aterriza; el número del núcleo es el único que existe |

**«3 / 17 gobernados» a secas afirma una integración que no ocurrió**, y por eso el generador de la matriz ya no lo
imprime así.

### 1.2 · El defecto del generador, reparado

El generador tenía cosido a mano el final de su primera frase («…, **no** 3 / 17») y pegaba la lista de condiciones
fallidas sin preguntarse si estaba vacía. Al certificarse la Enmienda 8 publicó dos sinsentidos:

> «la compuerta de autoridad **sigue cerrada** por una sola condición: ``. La cifra honesta de la sala es
> **3 / 17**, no 3 / 17.»

Las dos salían del mismo supuesto: que siempre quedaría una condición sin cumplir. Ahora la frase se **genera
entera** y se bifurca según el veredicto, la cifra nombra su configuración, y
`test_phase12_gi_matrix::test_h5_el_documento_no_se_contradice_ni_deja_la_condicion_en_blanco` fija las dos formas
del defecto para que no vuelvan. **Ninguna bandera ni concesión se movió para ajustar la cifra.**

---

## 2 · La tabla: qué motor gobierna cada uno de los 17 observables de la sala

Una sola procedencia por valor, medida con `physiology_view.engine_of_state` sobre el estado de un encuentro real
en cada una de las tres configuraciones. «núcleo» es `CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY`; «heredado» es
`LEGACY_FAMILY_ENGINE`.

| # | observable | por omisión | desarrollo autorizado, sin capa | con la capa | dominio registrado | ¿la vista puede atribuirlo? | qué publica el núcleo |
|---|---|---|---|---|---|---|---|
| 1 | `sbp` | heredado | núcleo (sobrescrito) | **núcleo** | `pressure` (propio) | sí | `COMMON_CORE_SHADOW` |
| 2 | `dbp` | heredado | núcleo (sobrescrito) | **núcleo** | `pressure` (propio) | sí | `COMMON_CORE_SHADOW` |
| 3 | `map` | heredado | núcleo (sobrescrito) | **núcleo** | `pressure` (propio) | sí | `COMMON_CORE_SHADOW` |
| 4 | `hr` | heredado | heredado | heredado | — | **no** | `COMMON_CORE_SHADOW` |
| 5 | `spo2` | heredado | heredado | heredado | — | **no** | `COMMON_CORE_SHADOW` |
| 6 | `respiratory_support` | heredado | heredado | heredado | — | **no** | `CORE_PRODUCES_ANOTHER_QUANTITY` |
| 7 | `respiratory_rate` | heredado | heredado | heredado | — | **no** | `COMMON_CORE_SHADOW` |
| 8 | `work_of_breathing` | heredado | heredado | heredado | — | **no** | `CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE` |
| 9 | `crt` | heredado | heredado | heredado | `perfusion` (propio, **no vivo**) | **no** | `COMMON_CORE_SHADOW` |
| 10 | `extremities` | heredado | heredado | heredado | `perfusion` (derivado) | **no** | `CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE` |
| 11 | `mental_status` | heredado | heredado | heredado | — | **no** | `CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE` |
| 12 | `peripheral_perfusion` | heredado | heredado | heredado | `perfusion` (derivado) | **no** | `CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE` |
| 13 | `hemoglobin_g_dl` | heredado | heredado | heredado | — | **no** | `COMMON_CORE_SHADOW` |
| 14 | `lactate_mmol_l` | heredado | heredado | heredado | — | **no** | `COMMON_CORE_SHADOW` |
| 15 | `ph` | heredado | heredado | heredado | — | **no** | `CORE_REFUSES_FOR_THIS_PROFILE` |
| 16 | `pco2_mm_hg` | heredado | heredado | heredado | — | **no** | `CORE_REFUSES_FOR_THIS_PROFILE` |
| 17 | `bicarbonate_mmol_l` | heredado | heredado | heredado | — | **no** | `CORE_REFUSES_FOR_THIS_PROFILE` |

**Hallazgo material de la tabla, medido:** para **14 de los 17** campos no existe hoy **ningún mecanismo** que
pudiera atribuirlos al núcleo. `physiology_view.FIELDS` son exactamente `['sbp', 'dbp', 'map']` y
`engine_of_state` devuelve el motor heredado para cualquier otro campo **por construcción**. Que el núcleo publique
una cantidad para `hr`, para el lactato o para la hemoglobina **no los atribuye**: no hay ancla de procedencia que
los cubra. Es exactamente lo que el apartado 33 llama «mostrar etiquetas sin gobernar su fuente», visto del otro
lado.

### 2.1 · La declaración incómoda: la atribución sola **no** distingue sustituir de sobrescribir

Medido, no supuesto: `engine_of_state` da **3 / 17 en los dos** regímenes de autoridad. Y tiene razón en los dos —
el ancla dice que la autoridad comprometió ese minuto y que su valor es el que el estado tiene—. Lo que el ancla
**no** dice es si el motor heredado calculó y escribió ese mismo campo 38 veces antes de que la autoridad lo
repusiera.

Por eso la prueba de la sustitución **no puede ser que los números coincidan**. Es el centinela.

---

## 3 · El centinela: la prueba que falla si lo que hay es sobrescritura

La medición anterior de esta línea (`docs/PHASE14_EFFECTIVE_SUBSTITUTION.md` §3.2) declara un límite propio:
comparar los **números** del brazo con capa y del brazo sin ella no distingue nada, porque coinciden; lo único que
distinguía era la **ausencia** del campo en el brazo del control negativo.

El centinela cierra esa brecha por el otro lado. **Rompedor declarado y acotado:** `family_engine._surface` se
envuelve en memoria para que, **después** de correr entero y calcular exactamente lo que calculaba, deje en el
dominio transferido `sbp = 7` y `dbp = 3` —un valor imposible a propósito, para que no pueda coincidir con el del
núcleo por azar—. `family_engine.py` **no se edita**: está sellado, y una prueba comprueba que su fuente no nombra
ni el centinela ni la capa.

La pregunta no es si ese número se **ve** —la autoridad lo repone al cerrar el turno en los dos regímenes, y en
ningún brazo llega a la pantalla—. La pregunta es si **tiene consecuencias**.

### 3.1 · El resultado, en los dos casos que la concesión nombra

`gi_bleed_57m`, recorrido completo de cinco turnos (pregunta, espera de 10 min, vía venosa, transfusión, espera de
20 min):

| brazo | minutos del reloj | minutos comprometidos | llamadas de `_surface` | escrituras heredadas rechazadas | presión paso a paso |
|---|---|---|---|---|---|
| **sin capa · limpio** | 0, 2, 12, 12, 17, 37 | 2, 12, 17, 37 | 38 | 0 | 88/54 · 87/54 · 85/52 · 85/52 · 89/55 · 103/63 |
| **sin capa · centinela** | 0, 2, **4, 4, 6, 8** | **2, 4, 6, 8** | **9** | 0 | 88/54 · 87/54 · 87/53 · 87/53 · 89/54 · **90/55** |
| **con capa · limpio** | 0, 2, 12, 12, 17, 37 | 2, 12, 17, 37 | 38 | **114** | 88/54 · 87/54 · 85/52 · 85/52 · 89/55 · 103/63 |
| **con capa · centinela** | 0, 2, 12, 12, 17, 37 | 2, 12, 17, 37 | 38 | **190** | 88/54 · 87/54 · 85/52 · 85/52 · 89/55 · 103/63 |

`gi_bleed_72f`, el mismo recorrido:

| brazo | minutos del reloj | minutos comprometidos | llamadas de `_surface` | escrituras rechazadas | presión paso a paso |
|---|---|---|---|---|---|
| **sin capa · limpio** | 0, 2, 12, 12, 17, 37 | 2, 12, 17, 37 | 38 | 0 | 98/62 · 97/62 · 94/60 · 94/60 · 99/63 · 115/73 |
| **sin capa · centinela** | 0, 2, **4, 4, 6, 8** | **2, 4, 6, 8** | **9** | 0 | 98/62 · 97/62 · 97/61 · 97/61 · 99/62 · **100/63** |
| **con capa · limpio** | 0, 2, 12, 12, 17, 37 | 2, 12, 17, 37 | 38 | **114** | 98/62 · 97/62 · 94/60 · 94/60 · 99/63 · 115/73 |
| **con capa · centinela** | 0, 2, 12, 12, 17, 37 | 2, 12, 17, 37 | 38 | **190** | 98/62 · 97/62 · 94/60 · 94/60 · 99/63 · 115/73 |

**Lo que esto demuestra, y es el titular de esta etapa:**

* **Sin la capa**, el mismo centinela convierte el encuentro en **otro paciente**: el reloj avanza 8 minutos en vez
  de 37, la autoridad compromete los minutos 2, 4, 6 y 8 en vez de 2, 12, 17 y 37, y el motor heredado evoluciona
  **9** minutos en vez de 38. Y la presión que el residente lee al final es **90/55 en vez de 103/63**. El número
  que el motor heredado calculó para el dominio **sigue gobernando el encuentro entero** aunque la autoridad
  reponga el último valor de cada turno. Eso es sobrescribir.
* **Con la capa**, el centinela no cambia **nada**: las dos trayectorias son idénticas campo a campo —los mismos
  minutos, los mismos minutos comprometidos, las mismas 38 evoluciones y las mismas seis presiones—. El número que
  el motor heredado calculó para el dominio transferido **no tiene ninguna consecuencia**. Eso es sustituir.
* Y las 76 escrituras de diferencia (190 − 114 = 38 minutos × 2 campos) son exactamente las del centinela, **todas
  rechazadas y todas con su sitio de llamada**.

`test_substitution_governance::test_c1` exige las dos direcciones sobre los dos casos: que con la capa el centinela
no cambie nada **y** que sin la capa sí lo cambie. **Falla si lo que hay es sobrescritura**, y falla por el camino
del paciente, no por una bandera. Con esto queda cubierto `TD-2054`, que el ciclo anterior dejó abierto porque
había recorrido **un** solo caso.

### 3.2 · La trazabilidad de ejecución, leída del intérprete

La capa anota, por cada escritura rechazada, el marco de pila real que la intentó. En el recorrido limpio con capa
**todas** las 114 vienen de un solo sitio:

```
family_engine.py::_surface
```

Y el control positivo de la traza: con el centinela puesto, la traza nombra **los dos** sitios —
`family_engine.py::_surface` y el propio envoltorio del centinela— y no los confunde. La traza no es una lectura de
la fuente: es quién escribió de verdad.

### 3.3 · El defecto de medición propio, hallado y reparado

La primera corrida del centinela dio un resultado que no cuadraba: para `gi_bleed_72f` el brazo «sin capa · limpio»
recorría ya los 8 minutos cortos y el centinela «no cambiaba nada», y el brazo «con capa · limpio» daba 190
escrituras rechazadas donde el recorrido aislado da 114.

La causa, medida: `monkeypatch` pertenece a la **prueba**, no al recorrido, y `setattr` sobre
`family_engine._surface` encadena un envoltorio sobre el anterior. Con cuatro brazos en una sola prueba, el
centinela del segundo brazo **seguía en la cadena** durante el tercero y el cuarto. Las 76 escrituras de más eran
exactamente las del centinela filtrado. Reparado: cada recorrido abre su propio `monkeypatch.context()` y lo
cierra, de modo que un brazo no puede contaminar al siguiente. Los números de arriba son los de **después** de la
reparación.

Queda declarado que `test_effective_substitution_analysis.drive()` tiene la misma forma —sus brazos comparten el
`monkeypatch` de la prueba—; ahí no corrompe la medición porque todos los brazos de cada experimento usan el mismo
rompedor, pero es la misma clase de fragilidad (`TD-2603`).

---

## 3.4 · Qué motor determina cada **consecuencia de las intervenciones**

El apartado 5 de la autorización pide esto aparte de los observables, y con razón: decir quién **escribe** un campo
no dice quién determina el **cambio** que una orden produce en él. Derivado del mismo recorrido, campo por campo,
sobre `gi_bleed_57m` con la capa puesta. Un campo que no se mueve no tiene consecuencia que atribuir, y se dice.

| turno | reloj | campos que se movieron | motor que los determina |
|---|---|---|---|
| pregunta | +2 min | `sbp` 88→87, `map` —→65 | **núcleo** |
| | | `respiratory_support` —→«Room air» | heredado |
| esperar 10 min | +10 min | `sbp` 87→85, `dbp` 54→52, `map` 65→63 | **núcleo** |
| | | `hr` 124→125, `respiratory_rate` 26→27, `crt` 5,0→5,1 | heredado |
| vía venosa | +0 min | **ninguno** (acción sin fisiología) | — |
| **transfundir 2 unidades** | +5 min | `sbp` 85→89, `dbp` 52→55, `map` 63→66 | **núcleo** |
| | | `hr` 125→124, `respiratory_rate` 27→26, `crt` 5,1→5,0 | heredado |
| esperar 20 min | +20 min | `sbp` 89→103, `dbp` 55→63, `map` 66→76 | **núcleo** |
| | | `hr` 124→119, `respiratory_rate` 26→23, `crt` 5,0→4,2 | heredado |

**Siete observables se mueven en este encuentro: tres los determina el núcleo y cuatro el motor heredado.** La
consecuencia de **una misma transfusión** sobre **un mismo paciente** la calculan **dos motores distintos** a la
vez: la presión el núcleo común, la frecuencia cardíaca, la respiratoria y el relleno capilar el motor heredado.
Eso es lo que hoy significa «3 / 17 gobernados», dicho en consecuencias en vez de en campos.

Lo que esta tabla **no** dice: que el núcleo determine la consecuencia visible de un campo no dice que la orden
llegue a un mecanismo del núcleo. Eso es otra medición, y hoy son **4 de 6** órdenes
(`test_phase12_gi_matrix_analysis.quantities_moved_by_each_order()`): la norepinefrina y la hemostasia endoscópica
no las representa el adaptador registrado.

---

## 4 · El observable siguiente: qué falta, medido

El cuarto campo del itinerario es el **relleno capilar** (`crt`), y su dominio `perfusion` ya está **registrado**
—con `peripheral_perfusion` y `extremities` como sus etiquetas derivadas—. Sus ocho requisitos de activación,
leídos de la capa que los mide (`perfusion_authority.requirements.status()`):

| requisito | veredicto |
|---|---|
| `CERTIFIED_ACTIVE_CORE_LINEAGE` | **cerrado en el árbol** (lo cerró la certificación de la Enmienda 8) |
| `AUTHORITY_GATE_ADMITS_THE_PERFUSION_DOMAIN` | **cerrado en el árbol** |
| `THE_LEGACY_REASSERTION_OF_THE_FIELD` | **cerrado en el árbol** |
| `THE_GATE_NEUTRALITY_RESTORATION_IS_WIRED` | **cerrado en el árbol** |
| `FACULTY_APPROVED_PERFUSION_SNAPSHOT` | **decisión docente** |
| `FACULTY_REVIEWED_TRAJECTORIES_WITH_THIS_OBSERVABLE` | **decisión docente** |
| `FACULTY_DECISION_ON_THE_MENTAL_STATUS_GATE` | **decisión docente** |
| `FACULTY_DECISION_ON_THE_RENUNCIATION_TO_THE_SUCCESSIONS` | **decisión docente** |

**No queda ninguna condición técnica abierta**, y **las cuatro que quedan son humanas**. La concesión
`GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V2` sigue `PREPARED_NOT_ACTIVE`, `activation_problems()` sigue nombrando
las ocho y `permits()` sigue devolviendo `False`.

**Esta línea no puede promoverlo, y no lo promueve.** La primera de las cuatro es una **instantánea de parámetros
aprobada**: elegirla aquí sería inventar una aprobación, que el mandato prohíbe expresamente, y el apartado 24
—que sí delega constantes provisionales— no delega aprobaciones. Un observable cuya magnitud no está elegida **no
se promueve por declaración**.

### 4.2 · Un quinto requisito técnico que la lista de ocho no nombra

Medido ejercitando el contrato de la capa directamente —sin página, sin sitio de autoridad, sin conceder nada y sin
tocar `os.environ`—, con la llegada tal como el paciente la trae: el número presente y los campos que la pantalla
deriva **ausentes**, que es lo que el motor heredado crea en su primera evolución.

| dominio | campos con dueño | escrituras heredadas rechazadas | lo que la capa escribió en su lugar | campos derivados que quedan **ausentes** |
|---|---|---|---|---|
| `pressure` | `sbp`, `dbp`, `map` | las 3 | `map` = 65 (la derivación declarada) | **ninguno** |
| `perfusion` | `crt`, `peripheral_perfusion`, `extremities` | las 3 | **ninguno** | `peripheral_perfusion`, `extremities` |

**Las dos direcciones, y las dos importan:**

* **La propiedad y el rechazo ya son del DOMINIO, no de la presión.** `Ownership` lleva `domain_id`, `fields` y
  `derived`, y no nombra la presión en ninguna parte. Sobre el dominio del relleno capilar las tres escrituras
  heredadas se rechazan exactamente igual, sin tocar nada. La capa no habría que reescribirla.
* **La derivación de pantalla NO.** `display_derivation` conoce **una** derivación, la media arterial, y para el
  relleno capilar devuelve `None`. Las dos etiquetas del dominio quedarían **ausentes de la pantalla** en vez de
  derivadas, y una pantalla a la que le falta una palabra que dibuja no es una sustitución: es una pantalla rota.

Así que promover el relleno capilar necesita, **además** de las cuatro decisiones docentes, una **derivación
inyectada más**: la de sus dos palabras a partir de `crt`. Y tampoco es una elección libre —esa correspondencia
palabra↔número es **`C-D4`**, una decisión docente abierta—, de modo que el quinto requisito técnico desemboca en
una quinta decisión humana. **No se elige aquí.**

### 4.1 · Y los once campos que ni siquiera tienen dominio

De los 17, tres son el dominio vivo y tres pertenecen al dominio `perfusion`. Los **once** restantes no tienen
dominio registrado, y el registro los **rechaza por nombre** —que es lo que impide que esto sea una ampliación—:

| lo que el núcleo publica para ellos | campos | qué haría falta |
|---|---|---|
| `COMMON_CORE_SHADOW` | `hr`, `spo2`, `respiratory_rate`, `hemoglobin_g_dl`, `lactate_mmol_l` | un dominio registrado; y antes, la severidad de llegada (**D0**), porque la frecuencia cardíaca ya está medida como **no promovible por declaración** |
| `CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE` | `mental_status`, `work_of_breathing` | además, la regla palabra↔nivel (**C-D4**), que sigue abierta |
| `CORE_PRODUCES_ANOTHER_QUANTITY` | `respiratory_support` | el núcleo no produce esta cantidad: produce otra |
| `CORE_REFUSES_FOR_THIS_PROFILE` | `ph`, `pco2_mm_hg`, `bicarbonate_mmol_l` | el perfil comprometido de la familia tiene sus tres ganancias de ácido-base en `None`: **el núcleo se niega** |

Comprobado llamando al registro: `admissible_domain(('hr',))`, `(('spo2',))`, `(('sbp','crt'))` y
`(('crt','peripheral_perfusion'))` se rechazan las cuatro, cada una con su nombre.

---

## 5 · Qué cuenta y qué no, contra el apartado 33

| lo que el apartado 33 prohíbe contabilizar | ¿esta etapa lo hizo? |
|---|---|
| aumentar el número de pruebas | no como logro: las pruebas son el instrumento de la medición, no su resultado |
| reparar el ejecutor | no se tocó |
| regenerar documentos | se regeneró **uno**, y porque su generador publicaba una contradicción; la reparación es del generador |
| registrar adaptadores | **ninguno** |
| calcular cantidades que nadie lee | ninguna cantidad nueva; esta etapa sólo **lee** |
| mostrar etiquetas sin gobernar su fuente | ninguna etiqueta nueva; y se **mide** que 14 de 17 no pueden atribuirse |
| **sobrescribir resultados del heredado** | **es exactamente lo que se retiró**, y se mide con el centinela |
| retirar dependencias transitorias que no sustituyen fisiología | ninguna se retiró |

---

## 6 · Límites

* **Un** dominio (la presión de GI, el único con autoridad viva) y **dos** casos, los que la concesión nombra.
* La capa exige su propia bandera de proceso, **apagada por omisión**, además de la configuración de desarrollo
  autorizada completa. Con la bandera apagada el árbol se comporta como se comportaba, y se mide.
* El motor heredado sigue usando su propia presión **dentro** de `_surface` para la escalera del estado mental y el
  ancla del nivel de presión: influencia heredada indirecta, medida y **no reparada** (`TD-2052`).
* Sin el dominio en el estado el motor heredado no puede correr (`TD-2053`).
* El relleno capilar y los once campos sin dominio siguen gobernados por el motor heredado, y su promoción es
  decisión docente.
* **Ninguna persona docente ha revisado nada de esto y no es una validación clínica.**

## 7 · Dónde está la evidencia

* Las primitivas de medición: `test_substitution_governance_analysis.py`.
* Las pruebas: `test_substitution_governance.py` (A la cifra, B los tres regímenes, C el centinela, D el observable
  siguiente, E la tabla).
* La capa que invierte el orden de la escritura: `substitution_site/__init__.py`; su único cruce,
  `runtime_authority.authority_turn`.
* El ciclo anterior: `docs/PHASE14_EFFECTIVE_SUBSTITUTION.md`.
* Cómo reproducirlo, **sin vista previa de certificación** (la Enmienda 8 está certificada):

```bash
python3.11 -m pytest -q -p no:cacheprovider test_substitution_governance.py test_effective_substitution.py
```

**Estado:** `PHASE15_EFFECTIVE_GOVERNANCE_MEASUREMENT_DEVELOPMENT_ONLY_NO_CLINICAL_VALIDATION`.
