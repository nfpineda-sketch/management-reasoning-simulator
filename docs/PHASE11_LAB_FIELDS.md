# Fase 11 · Los campos del laboratorio del candidato

**Rama** `phase-11-lab-fields`, desde `clinical-encounter-v0.13` (`206a68d4`).
**Encargo**: la prioridad del mandato del 2026-12-29 — «aumentar los ocho campos disponibles del entorno
experimental de GI, incluyendo hemoglobina, consciencia, equilibrio ácido-base, lactato dinámico y los efectos del
control de la fuente».

**Lo que esta etapa NO es.** No es una certificación técnica, no valida clínicamente ninguna cifra y no aprueba
ningún parámetro. El candidato que corre sigue siendo `PHASE2_AMENDMENT_7`, cuyo propio registro dice `CANDIDATE`.
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, el laboratorio sigue detrás de `MRS_CANDIDATE_LAB` —apagada por
omisión— y **ninguna persona docente ha revisado ninguna trayectoria**.

---

## §0 · El criterio, declarado antes de aplicarlo

El encargo pide ordenar por **lo que se puede ver moverse**, no por coste ni por elegancia, y advierte que «un campo
que aparece y no se mueve es peor que un campo ausente». De ahí la regla que gobierna toda la etapa:

> Un campo cuenta como **entregado** cuando (a) existe con su procedencia, (b) **se mueve cuando la fisiología dice
> que debe** y (c) **no se mueve cuando no debe**, con el control positivo y el negativo medidos **de uno en uno**.
> Un campo que no puede moverse sin elegir una magnitud que nadie ha decidido se **declara con su procedencia**, y
> se dice **que no se mueve y por qué**.

La lectura que el llamador propuso —hemoglobina primero por barata, ácido-base segundo por lo que desbloquea— se
siguió en el orden pero **no en el motivo**: lo barato de la hemoglobina resultó ser la piedra angular de los otros
cuatro campos, y el ácido-base resultó **no poder** entrar como campo del paciente. Las dos cosas están medidas
abajo.

## §1 · La piedra angular: un solo movimiento, cinco campos

`TD-710` decía que los canales de estado del núcleo no llegan al laboratorio porque la primitiva de repetición vive
detrás del cruce declarado, y que el laboratorio no puede importarla (`_reachable` mete los módulos `test_*` en el
grafo, de modo que un import así abriría un camino aplicación → núcleo: es el defecto que midió `TD-446`).

La salida **no** fue un cruce nuevo. Fue que **la capa declarada publique la lectura** y que el laboratorio la pida
**por atributo**:

- `runtime_shadow_families.state_channels_from_runner(runner)` (bloque **P11-01**) repite la corrida por
  `_replay_trajectory`, **la única primitiva de repetición**, y devuelve por minuto los doce canales de estado, el
  libro de sangre entero —con los dos desplazamientos de `BLOOD_OFFSETS`, para que las identidades que el núcleo
  mantiene comprobables se puedan comprobar también desde fuera— y los registros de la enfermedad.
- `ShadowSession.state_channels()`, `.acid_base_witness()`, `.lactate_sensitivity()` y `.replay_primitive()` las
  exponen.
- `candidate_lab.session` las pide con `getattr(self.enc.shadow, ...)`: **no importa la capa**, y una prueba lo fija.

Un solo movimiento desbloqueó a la vez la hemoglobina, el registro del control de la fuente, la deuda de oxígeno, el
libro de sangre y **cinco de los seis invariantes que la Fase 10 midió vacíos**. Coste de la repetición: **47 ms
para 121 minutos**, de modo que no hizo falta caché.

## §2 · Hemoglobina — **se mueve** (`state:hb`)

Pasa de `NOT_PRODUCED` a `CORE_PRODUCES_IT`, novena de las diecisiete. Los tres brazos, medidos de uno en uno sobre
`gi_bleed_57m`:

| brazo | hemoglobina | lo que dice |
|---|---|---|
| **dos unidades de glóbulos** | 6,700 → **8,463** g/dL (min 60) | control positivo: transfundir la sube |
| **un litro de cristaloide** | 6,700 → **6,529** g/dL (min 20) | control positivo: diluir la baja |
| **sin ninguna orden, 120 min** | 6,700 → **6,605** g/dL | control negativo |

**Hallazgo material.** Sangrar casi **no mueve la concentración**: en dos horas cae una décima, con `shed_ml` 300 y
`shed_red_cells` 0,07 en el libro. **No es un defecto: es la fisiología correcta** —una hemorragia se lleva volumen
y glóbulos a la vez, de modo que no cambia una concentración; lo único que la diluye es el relleno de plasma
(`refill_ml` 54,79). Quien mire el campo esperando ver caer la hemoglobina de un sangrado verá que no cae, y la
razón es buena. `gi_bleed_72f` da lo mismo: 6,400 → 6,309.

### §2.1 · D3, el control negativo obligatorio — **pasa**

Con la hemoglobina cayendo, la SpO₂ del núcleo tiene **un solo valor distinto (97)** en los 120 minutos, y lo mismo
en los cuatro brazos a la vez. **No hay caída de saturación por una hemoglobina que baja en una hemorragia digestiva
aislada.**

## §3 · Equilibrio ácido-base — **no entra como campo del paciente**, y entra como testigo

Las tres celdas (`ph`, `pco2_mm_hg`, `bicarbonate_mmol_l`) pasan de `NOT_PRODUCED` a una **cuarta clase de
procedencia nueva**, `CORE_REFUSES_FOR_THIS_PROFILE`, con el porqué exacto dentro de la celda: P2K-2 exige **juntas**
las tres ganancias (`deficit_to_acid_gain`, `acid_clearance_tau_min`, `acid_to_drive_gain`), el perfil comprometido
de GI no las declara, y pedirle la respiración lanza `CoreInvariantError`. La PaCO₂ existe entera y es legible en
**13 de 15** casos; **negada en los dos de GI** (`TD-671`, `GI-D3`).

Declarar las magnitudes es una **decisión clínica abierta**, así que el laboratorio **no las declara**. Lo que
publica es el **testigo** (bloque **P11-02**): la misma corrida repetida sobre el candidato de estudio que el
repositorio **ya tiene publicado y probado**, leyendo sus cinco cifras de `clinical_core.acid_base`, con el aviso
**dentro del dato** de que no es el gas de este paciente ni la respuesta del núcleo para este perfil.

| lectura | min 0 | min 120 (reanimado y fuente controlada) |
|---|---|---|
| pH | 7,370 | 7,355 |
| PaCO₂ | 31,0 | 39,9 |
| HCO₃ | 17,3 | 21,5 |
| carga ácida | 6,700 | 2,476 |
| frecuencia respiratoria | 26,4 | 20,5 |

El testigo **arranca exactamente en la gasometría que el caso ya tiene escrita** (`gi_reference.INVENTORY`), no en
un arribo inventado, y una prueba lo fija. Falla cerrado: sin corrida, en un caso que la referencia no cubre, en un
perfil que ya declara la física, y ante cualquier cosa que `GI-D3` deje fuera.

**Hallazgo material.** En el brazo **sin tratar**, la carga ácida baja hasta el minuto 90 (6,700 → 4,680) y **se
vuelve después** (4,972 a los 120): el exceso de llegada aclara desde el minuto 1 y la producción tarda en
construirse — **el mismo defecto estructural que el lactato**. Aun así el tratamiento **sí separa**: 2,476 contra
4,972 a los 120 minutos.

## §4 · Lactato — **el campo está, y dice por qué no se mueve** (bloque P11-04)

`docs/PHASE9_LACTATE_AND_PACO2.md` §4 dejó medido que el **signo** de la respuesta del lactato lo decide `τ_L`,
declarada `CANDIDATE` **sin valor elegido**, y que el perfil corre en su canónico **60**, que no es ninguna de las
tres posiciones de su banda (`TD-701`). El laboratorio recorre ahora la banda **declarada** —leída de
`clinical_core.calibration.REGISTRY`, sin escribir ninguna posición— y enseña lo que el lactato haría en cada una.

| posición | τ (min) | llegada → final | dirección | valores distintos **a un decimal** |
|---|---|---|---|---|
| inferior | 45,0 | 4,400 → 4,403 | SUBE | **1** |
| canónica (la que corre) | 60,0 | 4,400 → 4,404 | SUBE | **1** |
| media | 120,0 | 4,400 → 4,406 | SUBE | **1** |
| superior | 240,0 | 4,400 → 4,408 | SUBE | **1** |

**Hallazgo material, y matiza lo publicado.** Dentro del encuentro del laboratorio —120 minutos, este manejo— `τ_L`
**no es lo que bloquea el campo**: a un decimal, que es la cifra que un residente lee, el número **no cambia en
ninguna de las cuatro posiciones** y el signo tampoco. Lo publicado en §4 vale en el horizonte en que se midió (240
minutos, con el balance restituido); aquí no.

**El segundo eje, y el que sí decide.** El aclaramiento tiende al lactato de llegada **menos** la parte que el caso
declara reversible, y los dos casos declaran esa parte en **0,0**: con el valor base igual a la cifra de llegada, el
lactato sólo puede subir. Medido por bisección sobre el propio núcleo —con la cota de arriba **leída del caso** (el
núcleo no admite más que su lactato de llegada) y la sonda **declarada sonda**, porque el núcleo rechaza, y hace
bien, un parámetro de caso que no nombra su fuente—: la parte reversible más pequeña que movería el número a un
decimal es **0,0622 mmol/L**, la misma en los dos pacientes, lo que dice que la fija el **mecanismo común** y no el
paciente. Qué parte del lactato de llegada es reversible es la **decisión clínica abierta**, y aquí **no se elige**:
lo que se mide es cuánto tendría que conceder para que el campo sirva.

## §5 · Consciencia — **se mueve**, y lo que la mueve no es el canal neurológico (bloque P11-05)

| brazo | niveles vistos | canal neurológico `N` |
|---|---|---|
| **sin tratar, 120 min** | **0 → 1 → 2** (minutos 31 y 91) | 0,0000 en los 120 |
| **reanimado y fuente controlada** | **0**, plano | 0,0000 en los 120 |

Es la dirección correcta: el paciente que no se trata se obnubila y el reanimado no. **Hallazgo material**: lo que
mueve el nivel es la **escalera leída de la presión y de la saturación** —los cortes que el perfil declara,
`pressure_levels` y `oxygen_levels`—, y el **canal neurológico compartido**, que es la vía de la Enmienda 2 y de la
7, **vale cero en los 120 minutos de los dos brazos y de los dos casos**. Confirma sobre pacientes lo que
`docs/PHASE3_GI_E4_AI_PRELIMINARY_REVIEW.md` midió sobre las veinte trayectorias.

La **palabra** sigue sin inventarse: el núcleo publica un entero 0–3, la sala enseña una palabra, y cuál palabra va
con cuál nivel es `C-D4`, abierta (`TD-712`). La celda enseña el nivel y lo dice.

## §6 · El control de la fuente y sus efectos (bloque P11-03)

Ningún observable derivado lo publica, así que va en **sección propia**, leído del registro de la enfermedad que
viaja en los canales:

| | con interconsulta de gastroenterología | sin ella |
|---|---|---|
| minuto del control | **60** | **ninguno**, y lo dice |
| parte restante de la fuente | 1,0 → **0,1** | 1,0 |
| pérdida por minuto antes → después | **2,4625 → 0,25 mL/min** (×9,85) | 2,4625, sin después |

Con IBP solo, la parte restante baja a 0,8 y **no hay control**: la lectura lo declara en vez de dejar un hueco. Y
lo que controlar la fuente **nunca** significa —paciente curado, sangrado detenido, manejo completo, alta segura—
viaja **dentro del dato**, no en un comentario.

## §7 · Lo que el panel enseña ahora

**9 de 17** campos con procedencia del núcleo (eran 8), en **cuatro** clases: `CORE_PRODUCES_IT`,
`CORE_PRODUCES_ANOTHER_QUANTITY`, **`CORE_REFUSES_FOR_THIS_PROFILE`** (nueva) y `NOT_PRODUCED`, que queda en **cuatro
etiquetas** y ningún número.

**Cuántos se mueven, con el criterio dicho.** Contando valores distintos a lo largo de la corrida: **cinco** toman más
de cinco valores —las tres presiones, el relleno capilar y **la hemoglobina**, que es la que esta etapa añadió—; la
**frecuencia cardíaca** toma exactamente **dos** en el brazo transfundido y **uno** sin transfusión, que es la
divergencia de transfusión que la etapa 3B ya había medido (13–15 /min); y los tres restantes del núcleo —SpO₂,
frecuencia respiratoria y lactato— toman **uno**. Fuera del panel se mueven además la **consciencia** y el **control
de la fuente**, cada uno en su sección.

De los **once** invariantes de coherencia, los **vacíos** bajan de **seis a uno**
(`consciousness_follows_a_mechanism`, que sigue necesitando la superposición). El discriminador tuvo que
**reescribirse**: con los canales viajando, «callar sobre la trayectoria y hablar ante la rotura» ya no distingue
*sin datos* de *satisfecho*, así que ahora un invariante es vacío sólo si el control tuvo que **añadir** un dato que
la trayectoria real no llevaba.

## §8 · Verificación

| qué | resultado |
|---|---|
| `test_candidate_lab.py` | **70 pasan / 70** (60 de la Fase 10 + 10 nuevas) |
| censo y grafo (`test_integration_cost.py`) | **46 / 46** |
| currículo y Trace (11 archivos) | **221 / 221** |
| aislamiento (`test_shadow_core_isolation.py`, `test_phase3_site_isolation.py`) | **9 pasan, 5 saltadas** |
| `run_regressions.py` | **56 / 56** |
| censo de módulos raíz | **370**, sin mover |
| **control de inyección** | un import prohibido desde una raíz del tiempo de ejecución hace **fallar dos guardas**; revertido |
| **la página se dibuja** (`AppTest` sobre el propio atajo) | **sin una sola excepción**, antes y después de un turno, con las cinco secciones |
| **el atajo falla cerrado** | con una bandera de autoridad nombrada se niega, enumera el problema y **no ofrece botón** |
| `app.py` | **no tocado** |

El documento generado `docs/PHASE3_INTEGRATION_COST.md` se **regeneró con su propia herramienta**: una sola línea
cambió, **+10 nodos y +12 aristas**, que son exactamente las funciones nuevas. Nada más se movió, lo que confirma de
paso que el censo y las ocho piezas siguen donde estaban.

## §9 · Lo que esta etapa **no** tocó

`clinical_core/`, el lector (`family_parser.py`, `active_order_context.py`), `clinical_cases.py`, `validation/`, los
baselines, las concesiones, las instantáneas ratificadas, los registros sellados de `docs/revision/`, las guardas de
aislamiento, `app.py` y el perfil del adaptador registrado —que sigue **sin** la física ácido-base y con `τ_L` en 60
después de haberse recorrido su banda, y una prueba lo fija—. Ninguna magnitud clínica elegida. Ninguna autoridad
ampliada.

## §10 · Decisiones clínicas que esto deja planteadas y **no** resuelve

- **`GI-D3`** — declarar las tres ganancias de P2K-2 para el perfil de GI, que es lo único que convertiría el gas en
  campo del paciente. `TD-671`.
- **`GI-D4`** — qué parte del lactato de llegada es reversible. Medido: con **0,0622 mmol/L** el campo empieza a
  moverse; el caso declara 0,0.
- **`τ_L`** — sigue `CANDIDATE` y sin valor, corriendo en un punto que su banda no contempla (`TD-701`). Dentro del
  encuentro, elegirla no haría moverse el campo.
- **`C-D4`** — qué palabra va con cada nivel de consciencia. `TD-712`.
- **El canal neurológico compartido vale cero** en esta familia: que la consciencia pase por él es fisiología que
  nadie ha autorizado.

---

## §11 · Cómo abrirlo para probarlo

`app.py` llega al laboratorio sólo con el modo de cuentas encendido y una cuenta **docente**, que es lo correcto para
la aplicación y un estorbo para quien sólo quiere abrir el entorno y jugar con él. El atajo de desarrollo
`candidate_lab/launch.py` dibuja **exactamente la misma página** —el mismo `candidate_lab.ui.page`, con la misma
decisión de la compuerta— y nada más. Desde la raíz del repositorio:

```bash
MRS_CANDIDATE_LAB=on \
MRS_PHASE3_SHADOW=shadow_compare \
MRS_OFFLINE_CASES=1 \
MRS_CANDIDATE_LAB_STORE="$(mktemp -d)" \
python3.11 -m streamlit run candidate_lab/launch.py
```

Luego: **Open the encounter** → escribir una orden en «Write an order, or ask to reassess» → **Send**. Para ver los
cinco campos moverse de una vez, una secuencia que la etapa midió entera:

```
Consult gastroenterology for urgent endoscopy. Reassess in 10 minutes.
Give 1 L of normal saline over 20 minutes.
Transfuse 2 units of packed red cells.
Reassess in 30 minutes.
```

Y para ver el otro lado —la hemoglobina que apenas se mueve, la consciencia que se deteriora y la fuente que nunca se
controla— basta `Reassess in 120 minutes.` como primera y única orden.

**Qué garantiza esto y qué no.** Que la página se dibuja sin excepciones antes y después de un turno, con las cinco
secciones, está **probado** (`test_j9`), igual que el atajo **fallando cerrado** con una bandera de autoridad
nombrada (`test_j10`): el atajo no es una puerta trasera, y ninguna raíz de la aplicación lo importa, lo que también
se comprueba. Lo que **no** garantiza: nada clínico. El núcleo que corre dice `CANDIDATE` de sí mismo,
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y ninguna persona docente ha revisado ninguna trayectoria.

La compuerta sigue **fallando cerrado** ante sus trece condiciones. Si falta una de las cuatro variables, o si en ese
proceso hay nombrada una bandera de autoridad, una vista previa de certificación, otro entorno o el piloto, la página
dice que el laboratorio no está disponible y **enumera el problema** en vez de abrirse a medias. El almacén tiene que
ser un directorio que exista: de ahí el `mktemp -d`.
