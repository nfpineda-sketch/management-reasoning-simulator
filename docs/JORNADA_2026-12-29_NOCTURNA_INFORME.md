# Informe consolidado de la jornada nocturna del 2026-12-29

Responde a los trece apartados que pide el punto 11 del mandato. **Nada de lo que sigue es validación clínica ni
educativa.**

## 1. Estado inicial y final

| | inicio | final |
|---|---|---|
| linaje del núcleo | `PHASE2_AMENDMENT_7` (`CANDIDATE`) | **igual**: no se abrió ninguna enmienda |
| `COMMON_CORE_RUNTIME_AUTHORITY` | `False` | **`False`** |
| módulos raíz | 369 | **370** (`runtime_respiratory_view.py`) |
| casos que corren sobre el núcleo | 25 / 31 | **25 / 31** |
| observables que llegan a la app | `sbp`, `dbp`, `map` (2 casos de GI) | **iguales** |
| `COMMON_VIEW_READERS` | vacío | **vacío** |
| concesión viva | `GI_PRESSURE_..._GRANT_V11` | **igual** |
| `demo-estable` | `b3c9c58a` | **`b3c9c58a`**, intacta |

**La brecha de autoridad no se redujo**, y el informe no la presenta como reducida. Lo que sí se hizo fue
**medir exactamente por qué** no se reduce, que es el apartado 4.

## 2. Mecanismos fisiológicos integrados

**Ninguno nuevo dentro del núcleo.** La PaCO₂ y el pH **ya los calculaba** `clinical_core.derived.respiration`
(diez cantidades); lo que faltaba era publicarlos, y eso se hizo **fuera** de `clinical_core/`, en una capa que
**no lo importa siquiera**. Es publicación, no fisiología nueva.

## 3. Casos ejecutables sobre el núcleo

**25 de 31, y los seis restantes tienen tres causas distintas** (medido):

- **sin adaptador (4):** `renal_colic_34m`, `obstructive_pyelonephritis_58f`, `trauma_limb_hemorrhage_27m`, `trauma_hemothorax_41m`;
- **fuera del adaptador (1):** `pulmonary_edema_75f`;
- **rechazado por la regla de llegada (1):** `anaphylaxis_63m_betablocked`, que declara ritmo `AF` — **su bloqueo
  es correcto**, y anclarlo exige la arquitectura de ritmo, no un adaptador.

**No se añadió ningún adaptador**, porque el punto 5 dice que sumarlos no basta.

## 4. Observables y dominios efectivamente transferidos

**Ninguno nuevo.** Lo medido, que es el valor de la noche:

- `pulse_rate_bpm` **no se transfirió**: faltan la condición de que la app lo lea (`COMMON_VIEW_READERS` vacío) y un
  procedimiento de retiro verificable, y **no existe ninguna aprobación clínica** de la trayectoria del pulso, que
  el propio mandato exige;
- **la discrepancia de frecuencia de llegada quedó explicada:** `intrinsic_sinus_rate` existe y vale 80 porque es
  el **punto medio de una banda candidata de incertidumbre** que el núcleo declara «never identified», topada por
  la observada. Cuatro casos la cumplen por banda topada; **seis están bloqueados por incertidumbre declarada**, y
  ese bloqueo **es correcto**;
- **corrección de un diagnóstico mío anterior:** el canal simpático **sí existe y está conectado**
  (`sympathetic_drive` + `sympathetic_increment` + `chronotropic_reserve_bpm`), y varía entre pacientes (embolia
  0,6315; bradicardia CCB 0,4000; ACS inferior 0,1556; **asma 0,0000**). Lo que falta es **su entrada**.

## 5. Familias clínicas incorporadas

**Ninguna nueva.** Las nueve dimensiones del punto 5, medidas sobre diez familias: **cinco medidas, cuatro no
existen en ninguna familia** (interacciones entre tratamientos, complicaciones, recuperación, recaída), cada una
por una razón estructural. Dos buenas noticias: **ninguna familia se queda quieta en 60 minutos** y **la respuesta
al oxígeno es graduada en seis**.

## 6. Dependencias del motor heredado eliminadas

**Ninguna.** Y queda medido por qué: **ninguna familia es defendible en las nueve dimensiones**, así que el
heredado no puede retirarse de ninguna — lo que el núcleo no representa, el heredado no deja de sostenerlo. Ése es
el límite real del punto 8, y es una conclusión medida, no una estimación.

## 7. Certificaciones completadas

**Ninguna.** Dos siguen `in_progress` (`1e74fed`, `a9332d6`), llevan horas y son de nivel 2.

**Diagnóstico de las cuatro que fallaron antes**, que es lo que el punto 1 pedía: **no falla ninguna prueba por
fisiología**. Falla porque cuatro archivos quedan sin terminar y el manifiesto no cierra (931 esperadas, 812
vistas, **faltan 119**). Las nueve rojas son todas de `test_phase2_amendment_5_unset_invariance.py`, y
**reproducidas localmente** dan: `clinical_core/decision_pack.py is not the fourth amendment's file plus
PHASE2_AMENDMENT_5's insertions`. **Es un arnés escrito contra un linaje de cinco cuando ya hay siete**: la
reversión tendría que encadenarse 7 → 6 → 5 para llegar a la 4. **Comprobado y reparado después de escribir esto:** la cadena **verifica entera desde `amendment_7`**
—la 4, la 5 y la 6 se reconstruyen byte a byte y el cierre histórico verifica—, así que **no hay ninguna
regresión**. La fixture parte ahora de `a7.a4_bytes(...)` y excluye los archivos propios de las tres etapas:
medido, da **exactamente `AMENDMENT_4_DIGEST` sobre 148 fuentes**. **11 de 12 en verde.**

**La reparación destapó un defecto real que la fixture rota escondía (`TD-611`):** `acs_54m_inferior` —y sólo él
entre los cinco casos de ACS— produce un arribo que **el propio núcleo rechaza** como estado inicial
(`CoreInvariantError`). No es divergencia entre implementaciones: el arribo coincide en los dos árboles. Vive
**dentro de `clinical_core/`**, que esta etapa no puede editar, así que **la prueba queda roja a propósito**: ni
`skip`, ni `xfail`, ni quitarle el caso.

## 8. Avances curriculares

En rama aparte, `phase-8-curriculum-specialties` (dos commits):

- **añadir una especialidad cuesta 0 módulos y 2 archivos de datos**, medido sobre 26 celdas con dos
  especialidades de sonda;
- **cruce de 132 celdas** (11 competencias × 12 familias): **7 construibles**, 8 que sólo esperan una segunda
  trayectoria, 117 que necesitan capacidad fisiológica. Todo lo construible está en **una** familia;
- **el núcleo no llega a 6 de las 12 familias** del banco;
- **los documentos oficiales no se verificaron**: la red rechazó `www.acgme.org` y `www.hospitalmedicine.org` con
  403. Interna y Hospital Medicine siguen **provisionales** y **no pueden leer la evidencia de ningún encuentro
  real**. «Investiga los documentos oficiales y verifica sus fuentes» **no se pudo hacer**, y nada lo sustituye.

## 9. Avances en generación de casos

`from_competency(...)` falla cerrado en tres sitios y nombra lo que falta en cuatro clases. Sobre `gi_bleed`: **7
`READY` / 4 `NOT_READY`**; sobre `asthma`: **0 `READY`**. **Nada escrito, nada registrado, nada revisado, nada
usable con residentes.**

## 10. Defectos cerrados y problemas encontrados

**Cerrados:** `TD-605` (PaCO₂ publicada), `TD-600` (estaba **mal diagnosticada por mí** y se corrigió en su sitio,
sin borrar sus cifras), `TD-602` (parcial).

**Problemas encontrados, todos nuevos:**

1. **El asma se deterioraba sin que se viera**: PaCO₂ 95,62 → 105,69 y pH 7,026 → **6,983** en 60 minutos con la
   **SpO₂ clavada en 89,0**. El margen de compensación ventilatoria del caso grave es **0,0000 → 0,0000**: nunca
   compensó.
2. **La SpO₂ no se mueve en ninguno de los cuatro casos** en 60 minutos sin intervención (97,0 / 89,0 / 80,0 /
   96,0): **el deterioro de la oxigenación no progresa por sí solo**.
3. **`TD-606` y la discrepancia del asma son el mismo problema**, porque el lector que los une es
   `distress_to_sympathetic_gain`.
4. **La literatura prohíbe la ganancia más cómoda**: un estudio de urgencias **no halló correlación** entre la
   frecuencia cardíaca y el grado de obstrucción, así que derivar la ganancia de la eficiencia mecánica
   construiría una correlación no respaldada. El fundamento bibliográfico se declara **DÉBIL**.
5. **Una oportunidad declarada puede no existir en el caso elegido**: `preventing_deterioration` está **0 de 61
   minutos** en `opioid_35m` porque el paciente **llega ya deteriorado** (SpO₂ 80,0). Bajar el umbral sería
   fabricarla.
6. **13 pruebas rojas en la rama**, por conteos publicados que el trabajo del encuadre dejó desfasados (crecimiento
   y cierre, **nunca pérdida**). **Dos de ellas no son conteos sino garantías semánticas** y podrían ser defectos
   reales. **En reparación, no cerradas.**
7. **`TD-607`:** el broncodilatador no tiene contribuyente mapeado.
8. **Defecto mío, cerrado:** `runtime_respiratory_view.py` dejó **siete guardas de censo rojas** y **no lo detecté**
   porque corrí sólo `test_integration_cost.py`. Cerradas: 369 → 370 en tres archivos, **cada una con su motivo
   escrito**, más el conteo de concesiones superadas (14 → 18, por las re-ligaciones de las Enmiendas 6 y 7) y la
   huella del documento regenerado. **Ninguna aserción borrada.**
9. **La compuerta vuelve a retener por linaje:** con `PHASE2_AMENDMENT_7` **`CANDIDATE`**, `phase2_digest` está otra
   vez entre las condiciones que fallan. Es el comportamiento **declarado**, no un defecto.
10. **Diez pruebas rojas más**, en `test_phase6_transition.py` (5) y `test_phase5_seventh_census.py` (5). Una de
    ellas **no es un conteo**: cambió **qué acoplamiento sigue sin estrenar** (antes la membrana, ahora uno de
    consciencia), lo que sugiere que la Enmienda 6 estrenó la membrana. **En reparación, no cerradas.**
11. **`TD-610`** (del trabajo de la Enmienda 8): con `sympathetic_decay_tau_min = 15`, que el núcleo **ya declara**,
    la taquicardia de una hemorragia **no tratada** se resuelve sola (124 → **80,8** al minuto 60). **Clínicamente
    falso**: la compensación necesita **causa que la sostenga**, no inyección en la llegada.

## 11. Commits y ramas publicados

**Once commits** en `clinical-encounter-v0.13` (`92b86a5f` … `bbf0e8b6`) y **dos ramas nuevas**:
`phase-8-curriculum-specialties` (dos commits) y **`phase-8-chronotropic-architecture`** (`a95de6a3`), que trae la
arquitectura cronotrópica en un paquete de **sólo desarrollo**, con la inserción candidata **probada ida y vuelta y
NO aplicada**, los tres testigos **leídos** del núcleo y **ninguno elegido**. **La Enmienda 8 del linaje no se
abrió**: abrirla obliga a una **sexta re-ligación** de las concesiones (presión V11 → V12, norepinefrina V9 → V10),
y la séptima sigue `CANDIDATE`.
**`demo-estable` no se tocó** (`b3c9c58a`, comprobado dos veces).

## 12. Procesos que siguen ejecutándose

1. Dos certificaciones de nivel 2 (`1e74fed`, `a9332d6`), `in_progress`.
2. El agente que **repara las pruebas rojas** de la rama: las 13 curriculares y las 10 que se le sumaron después.

**Terminados:** el de currículo (`phase-8-curriculum-specialties`) y el de la **Enmienda 8**
(`phase-8-chronotropic-architecture`), que **acató la corrección** sobre el canal simpático y replanteó el trabajo:
no construyó una segunda arquitectura, sino que **lee** del núcleo lo que ya existe.

## 13. Decisiones clínicas verdaderamente pendientes, con recomendación

| # | decisión | recomendación |
|---|---|---|
| 1 | **La ganancia del distress y el distress de llegada por caso** (`TD-606`) | Declararlos como **candidato reversible con tres testigos (0,10 · 0,30 · 0,60), ninguno elegido**, en la **Enmienda 8** y en **rama independiente**. Revertirlo es no declararlo. Validarlo con una revisión docente de trayectorias, nunca con una magnitud suelta. Ancla que ofrecer: FC > 110 /min como criterio de severidad. |
| 2 | **La frecuencia intrínseca de los seis casos bloqueados** | **No igualarla a la observada**: sería inventar un basal y destruiría una incertidumbre declarada a propósito. Pedir el basal al diseño del caso. |
| 3 | **Las cuatro dimensiones que no existen en ninguna familia** | Empezar por **mapear una segunda intervención por familia**: tres de las cuatro dependen de eso. Cada una es una magnitud y necesita decisión. |
| 4 | **El caso de `preventing_deterioration`** | **Elegir otro caso** (`gi_bleed_57m` o `acs_54m_inferior`, donde existe los 61 minutos) o una versión candidata del opioide que llegue menos deteriorada. Es diseño de caso, no parámetro. |
| 5 | **`anaphylaxis_63m_betablocked`** | Dejarlo bloqueado hasta que la arquitectura de ritmo exista. Forzar su anclaje sería anclar un arribo en fibrilación con una regla que sólo sabe de ritmo sinusal. |
| 6 | **Verificar los documentos de Interna y Hospital Medicine** | **No es técnico**: hace falta habilitar `www.acgme.org` y `www.hospitalmedicine.org`, o entregar los PDF por otra vía. El procedimiento ya está listo. |
| 7 | **Las 8 celdas que sólo esperan una segunda trayectoria** | Es **el avance más barato**: las vuelve construibles **sin fisiología nueva**. |
| 8 | **`TD-611`: el arribo que el núcleo rechaza** (sustituye a la decisión anterior sobre el arnés, ya reparado) | Decidir si el defecto está en el **invariante** (demasiado estricto para un caso que declara referencias de llegada) o en **`arrival_state`** (no idempotente para ese caso). Es trabajo **dentro de `clinical_core/`** y por tanto decisión docente y arquitectónica. Mientras tanto la prueba sigue roja a propósito. |
| 10 | **¿Se abre la Enmienda 8?** | **Sí, pero después** de que la séptima deje de estar `CANDIDATE`: encadenar una tercera etapa candidata y una sexta re-ligación sobre un linaje en movimiento es lo que ya costó caro dos veces. La inserción y su coste están medidos. |
| 11 | **¿Qué sostiene la compensación de llegada?** (`TD-610`) | **La entrada** —el distress de llegada **por caso**— y **nunca** una inyección en el minuto 0: la ruta que decae se desmiente a sí misma en 60 minutos (124 → 80,8 sin tratar) y la que persiste afirma permanencia sin mecanismo. |
| 9 | **El broncodilatador sin contribuyente** (`TD-607`) | Mapearlo exige una magnitud de respuesta: decisión clínica. Hasta entonces, tratar la obstrucción del asma **no cambia la fisiología**. |

## Lo que esta jornada NO hizo

No abrió ninguna enmienda, no eligió ni calibró ningún parámetro, no amplió ninguna autoridad, no cambió lo que ve
el residente, no tocó el lector, `clinical_core/`, `clinical_cases.py`, `validation/`, los baselines, las
concesiones, las instantáneas ni ningún registro sellado, no inició el piloto, no usó IA para verdad clínica, y no
tocó `demo-estable` ni su despliegue.

## 14. Lo añadido tras escribir este informe (mismo turno)

### 14.1 Punto 4 cerrado: el agotamiento respiratorio

Las tres piezas —eficiencia mecánica, margen de compensación y PaCO₂— medidas **por separado**, sin elegir ningún
corte: «fracaso» es *la PaCO₂ sube respecto de su propio minuto 0* y «agotado» es *cero*, el suelo del núcleo.

- **El patrón clásico no aparece en ninguna familia**: compensar, agotarse y *entonces* fallar, **0 de 5**.
- El fracaso ventilatorio empieza en el **minuto 1** en las cinco familias medibles.
- El margen **se consume pero no llega a cero** (0,1365 → 0,0840 · 0,1430 → 0,0875 · 0,5957 → 0,5417).
- **Agotado ≠ deprimido** (`TD-612`): el opioide llega con margen **−0,9662** y termina en **−1,1189** —ventilación
  por debajo de su propia mecánica—, y `ventilatory_compensation` le dice lo mismo que al asma, que está en
  0,0000. Para el opioide eso es **falso**, y los dos estados piden manejos opuestos.
- **GI no puede medirse**: el núcleo **rehúsa** sin las ganancias ácido-base, explícitamente.
- Defecto cerrado: `exhaustion()` **reventaba con `KeyError`** la primera vez que se la corría sobre un curso real.

**Corrección del mismo día, antes de cualquier lectura humana.** La primera medición corría **sin los escritores
del adaptador**, o sea sin el mecanismo de la enfermedad. Dos conclusiones eran falsas: asma y opioide **sí
progresan** (95,62 → **105,87**; 69,00 → **93,68**, los que más suben) y el margen **sí se consume**. Corregido en
su sitio, con las cifras originales conservadas.

### 14.2 Punto 5 cerrado: pacientes experimentales con mecanismos concurrentes

- **Sin los escritores no hay experimento:** `gi_bleed_57m` corrido sin ellos **no mueve un solo observable** en 61
  minutos; con el escritor de su adaptador mueve **13** y la sistólica baja de 88 a **72,4**. Esto es lo que
  destapó la corrección de arriba.
- **La obstrucción concurrente mueve siete observables, el nivel de consciencia incluido** (`+1`): una hemorragia
  con obstrucción al llenado no es «más grave en grado», además se deteriora neurológicamente.
- **Dos de los tres mecanismos son inertes** (`TD-613`): `pump_reserve = 0,5` y los dos anclajes ácido-base no
  mueven nada. Consecuencia honesta: **esta capa todavía no ha medido ninguna composición real.**
- Defecto reparado: el clasificador devolvía `ADDS_UP` cuando un delta era cero (`0 + x == x`), **declarando
  composición donde sólo actúa un mecanismo**.
- **Hipótesis refutada midiendo:** a GI no le faltan dos anclajes del caso —con ellos el núcleo sigue rehusando—
  sino **tres ganancias del perfil de la familia** (`deficit_to_acid_gain`, `acid_clearance_tau_min`,
  `acid_to_drive_gain`), hoy en `None`. **No es un dato olvidado: son tres magnitudes que nadie ha elegido.**
- El núcleo **valida la procedencia** (nueve campos, tres fuentes) y no se le falsea: lo que no admite declarar se
  declara como no declarable.

### 14.3 Punto 1: la certificación, diagnosticada y su arnés reparado

No fallaba por fisiología. El manifiesto no cerraba (faltaban **119** pruebas, cuatro archivos sin terminar) y las
nueve rojas eran todas de un arnés escrito contra un linaje de cinco cuando ya hay siete. **No había regresión:** la
cadena verifica entera desde la séptima. Reparado componiendo la reversión (**11 de 12** en verde), y la reparación
**destapó `TD-611`**: `acs_54m_inferior` produce un arribo que **el propio núcleo rechaza** como estado inicial. Vive
dentro de `clinical_core/`, así que **la prueba queda roja a propósito**.

Además, **siete guardas de censo que mi módulo de la PaCO₂ dejó rotas** quedan cerradas con su motivo, más el
conteo de concesiones superadas (14 → 18) y dos documentos regenerados.

### 14.5 Puntos 2 y 8: el inventario de lo que nadie ha elegido

El patrón de toda la jornada, contado de una vez. De los **78** campos del perfil, **18 están apagados en las seis
familias** (GI 25, ACS 21, opioide 21, asma 18, edema 18, embolia 18), repartidos en tres clases, ninguna sin
clasificar:

| clase | cuántos | qué exige |
|---|---:|---|
| **magnitudes** | **12** | un número, con fundamento **clínico**. Copiarlo de otra familia **no** es elegirlo |
| **reglas** | **4** | a quién se le aplica. Decisión **docente**, sin número |
| **mapeos** | **2** | qué entra en qué: **diseño** |

**Hallazgo del punto 8, que es lo contrario de lo que el punto teme.** Las Enmiendas **2, 5, 6 y 7 tienen CERO
implementaciones activas**: ninguna familia declara ninguno de sus campos. No hay duplicación que retirar; hay
**inexistencia de uso**. Un mecanismo que nadie usa no tiene itinerario de retiro: tiene uno de **estreno** que no
ha empezado.

**La condición que el punto 2 pedía identificar:** ninguna familia puede sostenerse íntegramente en el núcleo
mientras los mecanismos que el núcleo **ya tiene** no estén declarados en su perfil; y declararlos exige elegir
magnitudes, decidir reglas y diseñar mapeos, que es trabajo **clínico y docente, no de adaptador**. Dicho al
revés: **seguir escribiendo adaptadores no acerca el retiro del motor heredado ni un paso.** Lo que lo acerca son
doce decisiones clínicas, cuatro docentes y dos de diseño.

### 14.6 Comprobación de contaminación del error de los escritores

Verificado que las demás mediciones de la jornada **sí** corrían con los escritores del adaptador
(`test_bank_opportunities_analysis.py:27`, `test_family_consolidation_analysis.py:103`): el error afectó
**sólo** a las dos mediciones de este tramo, y las dos están corregidas.

### 14.8 Punto 9: la decisión de la respiración de GI, fundamentada (y `FD-CONC-07` corregida)

`FD-CONC-07` decía que a GI le faltan «tres magnitudes que nadie ha elegido». Verdad **pero incompleto**, y lo que
falta cambia la decisión entera: **el núcleo ya analizó este problema para los dos casos exactos de GI**
(`clinical_core/acid_base.py`; las frecuencias escritas que usa, 26 y 24, son las de esos dos pacientes). Su
veredicto: **las cantidades no son identificables** desde lo que el caso declara. Nadie las eligió **porque no hay
con qué**.

- **No son tres números independientes:** `deficit_to_acid_gain = B / tau`. Dos están **acoplados por
  construcción**, y elegirlos por separado sería elegirlos mal.
- **Los candidatos tienen fundamento escrito:** `B` del ancla de llegada `A₀/d₀`; `tau` de 60 (nada se normaliza al
  instante) a 240 (el HCO₃ se regenera más lento de lo que se aclara el lactato); las ganancias construidas para
  abarcar las **FR escritas**.
- **Medido: 6 de 7 cantidades `NON_IDENTIFIABLE`**, y sólo `acid_burden` **`WELL_CONSTRAINED`** (exacta en la
  llegada desde el HCO₃ escrito). El motivo de las dos del perfil es literal y el mismo: *no authored observation
  after arrival*.
- **Recomendación:** o el caso **declara una observación posterior a la llegada** —un gas o un bicarbonato de
  control a los 30 o 60 minutos— que identifique `(B, tau)`, **o** se acepta la **región** de nueve pares con su
  sensibilidad publicada, como ya se hizo con la región conjunta de presión. Lo primero es decisión de **diseño del
  caso**, no de parametrización, y es barata.

### 14.9 Commits del tramo (final)

`bbf0e8b6` · `0992f15a` · `8c648fd1` · `5bd5fd24` · `264dc886` · `c87dbdeb` · `a82666ee` · `708ec14e`, todos en
`clinical-encounter-v0.13`.

### 14.10 Verificación del hallazgo del agente de la Enmienda 8: **no se reproduce como lo dice**

El agente de `phase-8-chronotropic-architecture` informó, como hallazgo clínico, que «con
`sympathetic_decay_tau_min = 15`, **que el núcleo ya declara**, la taquicardia de una hemorragia **no tratada** se
resuelve sola: 124 → **80,806** al minuto 60», y concluyó de ahí que la compensación necesita una causa que la
sostenga.

**Comprobado sobre la fisiología publicada, y no se reproduce:**

| lo que informó | lo medido en `clinical-encounter-v0.13` |
|---|---|
| la tau «que el núcleo ya declara» es **15** | el perfil comprometido de `gi_bleed` declara **5,0** |
| sin tratar, el pulso cae 124 → **80,806** | **con el sangrado corriendo, el pulso SUBE**: 124,00 → 125,18 → 126,49 → 127,91 → **129,45** |
| — | **sin ningún escritor, el pulso no se mueve**: 124,00 en los cinco cortes |

El 124 → 80,8 es un resultado **de su ruta experimental**, donde él mismo inyecta un basal —su informe lo dice en
otro párrafo: «con un basal puesto, 124 → 80»—, **no** de la fisiología publicada. La frase «que el núcleo ya
declara» hace que se lea como lo segundo.

**Qué queda en pie y qué no.** Su conclusión —que la compensación necesita una causa que la sostenga y no una
inyección en el minuto 0— **puede seguir siendo correcta**, y es coherente con lo que la Enmienda 7 ya midió sobre
el piso de consciencia; pero **la evidencia que la sostiene no es la que su informe presenta**. Su rama **no está
integrada** y esta corrección no la modifica: queda anotada aquí para que nadie la cite como medición de la
fisiología actual.

### 14.11 HALLAZGO QUE REORDENA LA PRIORIDAD · la autoridad viva de GI está **detenida**

El mandato parte de que hay «**dos con autoridad parcial**». **Medido: no la tienen ahora mismo.**

Con la configuración de desarrollo y los **nombres reales** de las variables que `runtime_authority` lee, para los
dos pacientes de GI:

```
CONCEDIDA: False
condiciones que fallan: ['authority_flag', 'phase2_digest']
  - the live common core PHASE2_AMENDMENT_7 is not a certified member of the core lineage:
    CANDIDATE (active_core_certified)
```

| condición | qué es | cómo se arregla |
|---|---|---|
| `authority_flag` | configuración del operador | poniendo el valor correcto |
| **`phase2_digest`** | el núcleo activo debe ser **miembro CERTIFICADO** | **sólo certificando** |

Comprobado por prueba que **ninguna cantidad de configuración mueve la segunda**.

**Re-ligar se hizo bien y aun así no alcanza.** La concesión **V11** está atada correctamente a la séptima
(`LINEAGE_REBIND_ONLY`, `new_authority: False`, mismo alcance e instantánea). **Re-ligar mantiene la concesión
válida; certificar es lo que la vuelve ejecutable.**

**Consecuencia:** el **punto 1 es precondición del punto 2**, no una línea paralela. Mientras la séptima siga
candidata, la brecha real **no es «2 de 31» sino 0 de 31**, y más observables, adaptadores o familias **no cambian
nada**, porque todos pasan por la misma compuerta. No es un defecto: es la compuerta fallando cerrado como se
diseñó, y es el precio declarado de abrir dos enmiendas seguidas.

`docs/PHASE7_AUTHORITY_HALTED.md`, `FD-HALT-01` a `FD-HALT-04`.

### 14.12 Los cuatro bloques obligatorios, verdes sobre la cabeza del tramo

| bloque | archivos | resultado |
|---|---|---|
| censo + aislamiento | `test_integration_cost.py`, `test_shadow_core_isolation.py` | **55 aprobadas** |
| curricular | `test_clinical_trace.py`, `test_curricular_behaviors.py`, `test_curricular_capabilities.py` | **66 aprobadas** |
| regresiones | `run_regressions.py` | **56/56 activas**, 10 retiradas (conservadas, no corridas) |

Todo verde sobre la cabeza del tramo **salvo**: las 10 rojas delegadas (`test_phase6_transition.py` ×5,
`test_phase5_seventh_census.py` ×5) y la **roja a propósito** `test_i6[acs]` de `TD-611`.

### 14.13 Certificación de la Enmienda 7 **lanzada**, y las dos rojas esperadas

El agente delegado cerró **las 23 rojas del encargo y 15 más de la misma clase** (`b74f82ba`). Verificado por mí,
no dado por bueno: las **10** que yo había medido rojas (`test_phase6_transition.py` ×5,
`test_phase5_seventh_census.py` ×5) dan hoy **32 aprobadas**.

**Certificación lanzada:** run **`52474889545`**, candidato inmutable
**`b74f82ba6c7b4c1e0c419c5dc63efb44ec0b9d69`** — el primero que incluye todas las reparaciones. Los dos runs
anteriores (`1e74fed`, `a9332d6`) corren sobre candidatos **sin** ellas y repetirán el fallo.

**Dos rojas esperadas, ambas declaradas de antemano** (ninguna se relajó):

| prueba | por qué | cómo se cierra |
|---|---|---|
| `test_i6[acs]` | **`TD-611`**: el núcleo rechaza el arribo de `acs_54m_inferior`; vive dentro de `clinical_core/` | decisión sobre el núcleo |
| `test_l5_…_does_not_open_on_this_branch` | **`FD-HALT-01`** + **`TD-614`**: afirma que la compuerta **sí abre**, y hoy no abre porque la séptima es `CANDIDATE` | **certificar** |

Verificado además que `test_mechanism_matrix.py` **está verde**, al contrario de lo que el informe delegado
anunciaba como «roja a propósito».

**`TD-614` (nuevo):** esa prueba se llama «no abre en esta rama» y afirma lo contrario. No es contradicción oculta
sino **adaptación declarada** en `FD-A5-PROMO-01`, cuando la quinta se promovió; el nombre quedó del estado
anterior. Queda **acoplada al estado de certificación** y oscila con cada enmienda. No se reparó: la aserción es
correcta hoy y cambiarla toca una garantía.

---

# 15. CIERRE CONSOLIDADO · el estado final de los once apartados

*Las secciones 1 a 13 se escribieron antes de la segunda mitad de la jornada y **no se reescriben**: siguen donde
están, como registro de lo que se sabía entonces. Esta sección es su **sucesora** y es la que hay que leer para el
estado final. Donde difieran, rige ésta.*

## 15.1 Estado inicial y final

| | inicial | final |
|---|---|---|
| linaje activo | `PHASE2_AMENDMENT_7` `CANDIDATE` | `PHASE2_AMENDMENT_7` `CANDIDATE` (**certificación en curso**) |
| autoridad viva de presión de GI | se suponía activa en 2 casos | **detenida, medido: 0 casos** (`FD-HALT-01`) |
| pruebas rojas conocidas | 23 + las que aparecieran | **2**, ambas declaradas (`TD-611`, `FD-HALT-01`/`TD-614`) |
| bloques obligatorios | sin correr en el tramo | **los cuatro verdes** |
| `COMMON_CORE_RUNTIME_AUTHORITY` | `False` | `False` |

## 15.2 Mecanismos fisiológicos integrados

**Ninguno nuevo dentro del núcleo**, y es deliberado: esta jornada midió, no añadió. Lo medido:

- **agotamiento respiratorio** en las 6 familias con adaptador, con la corrección de que medirlo sin los escritores
  del adaptador daba dos conclusiones falsas;
- **mecanismos concurrentes** sobre un paciente experimental, con la obstrucción moviendo 7 observables y la
  reserva de bomba y el ácido-base **inertes**;
- **identificabilidad ácido-base de GI**: 6 de 7 cantidades `NON_IDENTIFIABLE`.

## 15.3 Casos ejecutables sobre el núcleo

**25 de 31**, sin cambio. 5 sin adaptador, 1 declarado que falla. **Con autoridad: 0** (era el dato que el mandato
daba como 2).

## 15.4 Observables y dominios efectivamente transferidos

**Ninguno nuevo**, y ahora se sabe por qué no basta con escribir adaptadores: de los **78** campos del perfil, **18
están apagados en las seis familias**, y las Enmiendas **2, 5, 6 y 7 tienen cero implementaciones activas**. Lo que
acerca el retiro del motor heredado son **12 decisiones clínicas, 4 docentes y 2 de diseño**, no más código.

## 15.5 Familias clínicas incorporadas

Ninguna nueva. Se midió que **no hay séptima familia** y, según el trabajo delegado (`FD-GREEN-21`), **el motivo
publicado de esa conclusión quedó falso**: ningún paciente del banco declara hoy una reserva de bomba reducida, así
que el acoplamiento de congestión por precarga alcanza a **cero**, no a uno. La conclusión se refuerza; su razón
hay que reescribirla.

## 15.6 Dependencias del motor heredado eliminadas

**Ninguna.** Y la medición explica por qué: todas pasan por la misma compuerta, que hoy no abre.

## 15.7 Certificaciones completadas

**Ninguna completada.** Lanzada la de la Enmienda 7: run **`52474889545`**, candidato
**`b74f82ba6c7b4c1e0c419c5dc63efb44ec0b9d69`**. Dos runs anteriores (`1e74fed`, `a9332d6`) corren sobre candidatos
sin las reparaciones y repetirán el fallo.

## 15.8 Avances curriculares

La rama `phase-8-curriculum-specialties` (`b49bf4e1`, `9ebca70f`) **sigue sin integrar**, a propósito: integrarla
alteraría el candidato en certificación. La red rechazó `www.acgme.org` y `www.hospitalmedicine.org` con 403, así
que **los documentos siguen sin verificar**.

## 15.9 Avances en generación de casos

Ninguno en esta mitad de la jornada.

## 15.10 Defectos cerrados y problemas encontrados

**Cerrados:** el arnés de invariancia de la quinta; `KeyError` en `exhaustion()`; mi propio clasificador de
composición, que declaraba composición donde sólo actuaba un mecanismo; los siete censos de módulos raíz; y, por el
trabajo delegado, 5 defectos de código más —entre ellos un `NameError` que habría tirado el lector entero del Trace
en cuanto un encuentro contestara la casilla del encuadre—.

**Errores míos, corregidos y declarados:** medí el agotamiento respiratorio **sin los escritores del adaptador** y
publiqué dos conclusiones falsas; y presenté como «tres magnitudes que nadie eligió» lo que el núcleo ya había
analizado como **no identificable**.

**Hallazgo delegado que no se reproduce:** la caída 124 → 80,8 de la taquicardia no tratada es de una ruta
experimental con un basal inyectado, no de la fisiología publicada (`FD-VERIF-01`).

## 15.11 Commits y ramas publicados

Rama `clinical-encounter-v0.13`, **quince commits**: `bbf0e8b6` · `0992f15a` · `8c648fd1` · `5bd5fd24` ·
`264dc886` · `c87dbdeb` · `a82666ee` · `708ec14e` · `00d6ab66` · `b7fd8ee6` · `87ef773d` · `b74f82ba` · `dcae544b`
(más los dos del informe). `demo-estable` **intacta en `b3c9c58a`**. Las dos ramas de fase 8 **sin integrar**.

## 15.12 Procesos que siguen ejecutándose

El run **`52474889545`**. Nada más: el agente delegado terminó.

## 15.13 Decisiones clínicas verdaderamente pendientes, con recomendación

1. **La respiración de GI** (`TD-613`, `FD-IDENT-05`). **Recomiendo** declarar una observación posterior a la
   llegada —un gas o un bicarbonato de control a los 30 o 60 minutos—: es barato, es decisión de diseño del caso y
   es **lo único** que vuelve identificables a `(B, tau)`. La alternativa honesta es publicar la región de nueve
   pares con su sensibilidad.
2. **`TD-611`**: el núcleo rechaza el arribo de `acs_54m_inferior`. **Recomiendo** tratarlo como defecto del núcleo
   y resolverlo en la próxima enmienda, no con una excepción en el arnés.
3. **`TD-612`**: `ventilatory_compensation` nombra dos estados y hay tres; al opioide le dice lo mismo que al asma
   y es falso. **Recomiendo** separar «agotado en su propio suelo» de «deprimido por debajo de su mecánica».
4. **`TD-613` / `FD-CONC-07`**: `pump_reserve` es inerte en GI. **Recomiendo** decidir explícitamente si no se lee
   o no debe leerse, porque hoy no se ha medido **ninguna composición real** de mecanismos.
5. **`FD-GREEN-21`**: si algún caso del banco debe declarar una reserva de bomba reducida.
6. **`TD-614`**: si el nombre de `test_l5` se corrige o si la aserción vuelve a medir la propiedad del nombre con
   independencia del estado de certificación. **Recomiendo** lo segundo: deja de oscilar con cada enmienda.

## 15.14 Lo que esta jornada NO hizo

No validó nada clínica ni educativamente. No eligió ni aprobó ninguna magnitud. No tocó `clinical_core/`, el
lector, `clinical_cases.py`, `validation/`, los baselines, las concesiones, las instantáneas ni ningún registro
sellado anterior —el trabajo delegado selló uno **nuevo**, el noveno sucesor del ejemplo del Trace, por obligación
del contrato, dejando las nueve anteriores byte por byte—. No amplió ninguna autoridad. No cambió lo que ve el
residente. No inició el piloto. No tocó `demo-estable` ni su despliegue. **Ninguna persona docente ha revisado nada
de esta jornada.**

## 15.7-bis · La certificación falló por **tiempo**, no por fisiología (lectura de las 09:32Z)

El «Nivel 2 · fragmento 3 de 4» terminó en `completed/failure`. Su propio JSON lo clasifica:

```
fallas: 0 | errores: 0 | pruebas: 0 | segundos: 5400.0
archivos_sin_terminar: ["test_clinical_core_collapse_architecture.py",
                        "test_clinical_core_acid_base.py"]
```

**5400 s es exactamente el timeout del fragmento.** Ninguna prueba falló: **ninguna llegó a terminar**. Entre los
dos archivos hay sólo **57 pruebas recolectadas** (32 + 25), así que el tiempo no se va en el número de pruebas
sino en **alguna prueba individual muy lenta**. Los otros tres fragmentos seguían corriendo sin fallar.

**Lo que esto NO autoriza.** Subir el timeout sin saber qué lo consume sería tapar el síntoma. Está corriendo la
medición local de los dos archivos con `--durations` para nombrar la prueba concreta antes de decidir entre un
reparto más fino de fragmentos y un tiempo mayor. **Dar más tiempo a una prueba no es relajarla**, pero la
decisión tiene que apoyarse en la medición, no en la suposición.

**Hipótesis a comprobar, no afirmada:** `test_clinical_core_acid_base.py` recorre el espacio `(B, tau) × ganancias`
que esta misma jornada documentó —9 pares × 5 ganancias—, y abrir la séptima enmienda pudo multiplicar ese
recorrido. Si así fuera, la cifra lo dirá.

## 15.7-ter · Medido: lo que no cabe es **la reconstrucción del linaje**, y mi hipótesis anterior era falsa

Cronometradas una a una sobre `test_clinical_core_acid_base.py` (CPython 3.11.18, esta máquina):

| prueba | segundos |
|---|---:|
| `test_the_candidates_are_the_predeclared_ones_and_their_rules_reproduce_them` (control barato) | **0,89** |
| `test_the_record_comes_from_the_frozen_package_and_its_analytic_part_is_reproduced_live` | **63** |
| `test_p2k2_changed_the_core_only_by_its_declared_inert_insertions` | **436** |
| `test_the_closed_packages_see_the_core_at_their_own_hashes_only_while_proven` | **> 700** (seguía corriendo) |

**Corrección de la hipótesis de 15.7-bis.** Supuse que el tiempo se iba en el espacio `(B, tau) × ganancias` del
ácido-base. **Es falso**: una prueba que recorre justamente los candidatos declarados tarda **0,89 s**. Lo que
cuesta minutos son las pruebas de **reconstrucción encadenada del linaje** —las que comprueban que el núcleo sólo
cambió por sus inserciones declaradas, y que cada paquete cerrado ve el núcleo en su propia huella—.

**Por qué importa más que un timeout.** Ese costo es **O(enmiendas × fuentes del núcleo)**: cada reconstrucción
rehace el árbol archivo por archivo, y hoy hay **siete** enmiendas sobre **154** fuentes. Creció con la sexta y con
la séptima, y **volverá a crecer con la octava**. No es un límite mal puesto: es **deuda estructural de la
verificación**, y subirle el tiempo la aplaza sin resolverla.

**Recomendación, no aplicada todavía** (falta el costo total del archivo, que se está midiendo): **repartir más
fino antes que dar más tiempo**. Las pruebas de reconstrucción están amontonadas en un mismo fragmento; con 6 u 8
fragmentos en vez de 4 el reparto las separa **sin tocar ninguna garantía**. Subir el timeout sería lo segundo, y
sólo si el reparto no basta, porque cada enmienda nueva volvería a agotarlo.

## 15.7-quater · RESULTADO DE LA CERTIFICACIÓN: **falló, y la causa es un círculo**

**Los cuatro fragmentos fallaron.** No sólo el que agotó su tiempo. Corrijo lo escrito en 15.7-bis y 15.7-ter: «por
tiempo y no por fisiología» es cierto **del fragmento 3** y **falso del run entero**.

| fragmento | segundos | archivos | corridas | fallas | errores |
|---|---:|---:|---:|---:|---:|
| 0 | 11 692 | 29 | 745 | 3 | 0 |
| 1 | 12 010 | 31 | 637 | 4 | 0 |
| 2 | 10 957 | 30 | 909 | **52** | **26** |
| 3 | 5 400 | 2 | 0 | 0 | 0 |

**Reproducido localmente con cifras idénticas** —`52 failed, 143 passed, 26 errors`—, así que no es la plataforma.
La cadena: la séptima es `CANDIDATE` → la compuerta no concede → el sitio de autoridad no se crea → `self.site` es
`None` → `self.site.halted` revienta.

**El círculo:** certificar exige que esas pruebas pasen; que pasen exige que la compuerta conceda; que conceda exige
el núcleo **certificado**. **La enmienda no puede certificarse mientras no esté certificada.** Eso explica las
cuatro certificaciones fallidas de la jornada, **ninguna por fisiología**.

**No lo he tocado**, y es deliberado: cambiar 78 mediciones de autoridad es un cambio arquitectónico de la
verificación, y eso se decide, no se hace de noche. Tres salidas, con recomendación, en
`docs/PHASE7_CERTIFICATION_DEADLOCK.md`; registrado como `TD-616`, que **generaliza `TD-614`** de una prueba a 78.
