# Informe consolidado — jornada del 2027-01-01

Cumple el apartado 36 del mandato maestro y el punto 12 del mandato ampliado del 2027-01-01. Sus siete secciones
son las siete que ese punto 12 enumera.

**Este informe describe el último estado realmente comprobado, no resultados esperados.** Cada cifra que aparece
aquí se midió sobre el árbol o se leyó de una corrida identificada; donde algo no se midió, se dice que no se midió.

**Estado al cierre de este documento:** cabeza `3510e29b` en `phase-13-integration`, publicada y comprobada contra
la remota. `demo-estable` intacta en `b3c9c58a`. `COMMON_CORE_RUNTIME_AUTHORITY = False`.

---

## A · Commits

Veinte commits sobre la cabeza con la que se abrió la jornada, en cinco ramas integradas en
`phase-13-integration`.

| rama | qué trajo |
|---|---|
| `phase-14-eighth-certified` | La certificación de la octava enmienda y la inversión de las guardas que medían el estado anterior |
| `phase-15-substitution` | La sustitución efectiva de la presión de GI |
| `phase-15-parallel` | La tercera casilla del Management Trace y la medición del 3/17 en encuentros reales |
| `phase-15-debts` | Siete deudas, entre ellas `TD-2410`, `C-D34` y el enlace del opioide |
| `phase-15-state-change` | Las rojas que el cambio de estado dejó y la lista derivada de guardas dependientes del linaje |

Cabezas de integración: `19b7425f` (certificación), `3c79ff73` (sustitución y Trace), `19468214` (la octava),
`2ea1ad5d` (las deudas y el sucesor V5), `3510e29b` (el cambio de estado y las guardas derivadas).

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

**Confirmación sin vista previa.** La corrida `53074248330` sobre `19b7425f` dio **47 fallas y 0 errores**, repartidas
12 · 10 · 15 · 10 entre los cuatro fragmentos, con **51 omitidas por configuración** que las corridas con vista
previa daban en cero. De esas 47, **43 las cubría** `phase-14-eighth-certified`, **1** `phase-15-debts` y **4** eran
de la línea del cambio de estado. La confirmación sobre la cabeza actual `3510e29b` es la corrida
**`53104028249`**, y **al cerrar este documento estaba en curso: su resultado no se conoce**.

---

## C · Observables efectivamente transferidos

**Cero de diecisiete.**

Ésta es la cifra honesta y hay que leerla con precisión, porque durante la jornada circuló otra. El `3 / 17` que
aparece en material anterior es un **hipotético** —lo que la sala mostraría si alguien pusiera las diez banderas
del entorno de desarrollo—, y está publicado con ese rótulo y con sus tres configuraciones. **La cifra efectiva de
lo que el residente ve hoy es `0 / 17`**, medida en encuentros reales por dos líneas independientes: cero banderas
puestas, cero minutos comprometidos, 38 llamadas a `family_engine._surface`, y los diecisiete campos atribuidos al
motor heredado uno por uno, campo por campo.

**Y hay un techo estructural que explica por qué la cifra no puede subir de tres sin trabajo de arquitectura.**
`physiology_view` mide **tres** campos y devuelve «heredado» para los **catorce** restantes **por construcción**
(`TD-2602`): no es que estén gobernados por el heredado y haya que cambiarlos, es que ningún mecanismo puede
siquiera **expresar** que el núcleo gobierne uno de ellos.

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
5. **El despliegue de la demostración no se completó.** El enlace responde HTTP 303 y la huella de build no es
   legible sin iniciar sesión; reapuntar la rama exige la consola de Streamlit Cloud, que esta sesión no tiene.
6. **La confirmación integral sin vista previa sobre la cabeza actual estaba en curso al cerrar este documento**
   (corrida `53104028249`). Su resultado no se conoce y no se anticipa aquí.
7. **El piloto con residentes sigue pospuesto**, no cancelado, con sus dos candidatos preservados por SHA.
   `pilot-residents-v1` no es utilizable con residentes hasta resolver `TD-168`.

---

## Qué quedó en marcha al cerrar este documento

Tres líneas independientes, cada una en su propio worktree, publicando a su propia rama:

* **`phase-16-observable-reach`** — levantar el techo estructural de `physiology_view`, para que los catorce
  observables que hoy no pueden atribuirse **puedan** serlo. La capacidad de leer, no la autoridad de gobernar.
* **`phase-16-engine-attribution`** — extender el método del centinela a los demás dominios, a las **transiciones**
  y a las consecuencias de cada intervención, para levantar el mapa real de qué motor determina qué.
* **`phase-16-trace-curriculum`** — el Management Trace y sus doce observables, y el currículo multiespecialidad,
  sin aprobar ningún marco, conceder ninguna etapa ni declarar verificada ninguna fuente.
