# Acceso al encuentro experimental del núcleo común

Cómo abrir, con las manos, el laboratorio del candidato: los dos pacientes de hemorragia digestiva
sostenidos por la fisiología común. Todo lo que sigue está **medido en este árbol**, no supuesto.

Este documento no concede ninguna autoridad. El laboratorio es un entorno **explícitamente experimental**:
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, la séptima enmienda sigue `CANDIDATE`, y estar disponible
no otorga autoridad de producción.

*[2026-12-30, apartado 17 del mandato: el documento se **recorrió de verdad** —servidor levantado, navegador
real, un encuentro entero de principio a fin— y con eso se corrigieron tres afirmaciones suyas que la medición
desmintió y se añadió lo que faltaba para poder interactuar con el paciente sin engañarse. El runbook probado
está en el apartado **4 ter**; qué órdenes llegan al núcleo, en el **5 bis**; la medición de que la
norepinefrina no mueve nada de lo que se mira, en el **5 ter**; el estudio del acceso remoto, en el
**5 quater**; y el registro del apartado, en el **8**.]*

## 1. La configuración exacta, medida

La puerta (`candidate_lab.decide`) evalúa **trece** condiciones a la vez, no cinco
*[corregido el 2026-12-30, apartado 17: `len(candidate_lab.CONDITIONS) == 13`, medido. La redacción anterior
decía «cinco», que es el número de **variables que el operador escribe**, no el de condiciones: las otras ocho
son rechazos (banderas de autoridad, otro entorno docente, el piloto, la vista previa de certificación, los
Secrets, la nube) y las dos de la cuenta. El lanzador siempre dijo «trece»; este documento decía «cinco».]*.

Lo que el operador **escribe** son cuatro variables:

| variable | valor exacto | por qué |
|---|---|---|
| `MRS_CANDIDATE_LAB` | `on` | la bandera del modo; cualquier otro valor no lo pide |
| `MRS_PHASE3_SHADOW` | `shadow_compare` | el núcleo corre en sombra comparada |
| `MRS_OFFLINE_CASES` | `1` | **exactamente `1`**, no `on`: el laboratorio corre sólo casos del banco escritos |
| `MRS_CANDIDATE_LAB_STORE` | una ruta **absoluta** a un **directorio que ya existe**, **fuera** del repositorio | la evidencia de cada trayectoria necesita dónde quedar |

`MRS_PHASE3_SHADOW_FAMILIES` **no es una de ellas**, y la fila que antes decía «la familia debe nombrarse; sin
nombrarla no abre» era **falsa** *[corregido el 2026-12-30, apartado 17]*. La condición es al revés, y está
medida sobre la puerta:

| `MRS_PHASE3_SHADOW_FAMILIES` | `shadow_family` | el laboratorio |
|---|---|---|
| **ausente** | `True` | **abre** — sin lista, la sombra usa su propio conjunto vivo, con `gi_bleed` dentro |
| `gi_bleed` | `True` | abre |
| `gi_bleed,acs` | `True` | abre |
| `acs` | `False` | **cerrado** — una lista que deja `gi_bleed` fuera lo apaga |

Es decir: la variable sólo sirve para **estorbar**. El recorrido del apartado 17 se hizo **sin** ella.

Las tres trampas, las tres medidas: `MRS_OFFLINE_CASES=on` **no sirve** (la condición compara contra `1`); una
ruta cuyo directorio no existe **tampoco** (la puerta no crea nada; devuelve `is not an existing directory`); y
una ruta **dentro** del repositorio se rechaza con `is inside the repository`.

Con las cuatro: `enabled = True`, `access = GRANTED`, `configuration_complete = True`, y **ninguna condición
pendiente**.

## 2. Que la puerta muerde, comprobado de uno en uno

Quitando **cada** variable por separado, el laboratorio **se cierra**:

| se quita | resultado |
|---|---|
| `MRS_CANDIDATE_LAB` | cerrado |
| `MRS_PHASE3_SHADOW` | cerrado |
| `MRS_OFFLINE_CASES` | cerrado |
| `MRS_CANDIDATE_LAB_STORE` | cerrado |

Y además se cierra, con la configuración completa, en los tres casos que importan:

| situación | resultado |
|---|---|
| `on_cloud = True` | **cerrado** |
| la bandera llega desde `secrets` | **cerrado** |
| el papel de quien entra es `resident` | **cerrado** |

Con la bandera **ausente**, `app.py` **ni siquiera importa el paquete**: el import vive dentro del `if`.

## 3. La consecuencia que cambia la respuesta: en la nube no se puede

La tercera fila de la segunda tabla es el hallazgo de este documento. **El laboratorio se niega a abrir en la
nube**, por diseño y no por accidente: la puerta pregunta por `on_cloud` y refusa. Y la bandera tampoco puede
llegar desde `secrets`, que es como se configuran las variables en Streamlit Cloud.

Por lo tanto, **el encuentro experimental no se puede probar en el despliegue de la nube**, y hacerlo posible
exigiría **relajar una guarda**. No se hace: el mandato vigente prohíbe relajar guardas para acelerar el trabajo,
prohíbe que la vista previa de certificación se convierta en un interruptor de producción, y exige que el entorno
experimental no habilite ni eluda las compuertas de la autoridad real. `demo-estable` y su despliegue quedan
intactos y separados de esto.

La vía concreta es, pues, **local**: un proceso en la máquina de quien revisa, que es exactamente lo que el
entorno docente de revisión ya hacía («sólo desarrollo, un solo proceso»).

## 4. El comando

**La vía corta, y la que recomiendo**: el laboratorio trae su propio lanzador, que dibuja **exactamente la
misma página** y no obliga a montar cuentas ni a tener papel docente. Desde la raíz del repositorio:

```bash
MRS_CANDIDATE_LAB=on MRS_PHASE3_SHADOW=shadow_compare MRS_OFFLINE_CASES=1 \
MRS_CANDIDATE_LAB_STORE="$(mktemp -d)" python3.11 -m streamlit run candidate_lab/launch.py
```

Después: **Open the encounter** → escribir la orden → **Send**.

- Para **ver moverse** los cinco campos: consulta de gastroenterología, 1 L de salino, 2 unidades de glóbulos,
  reevaluar a los 30 minutos.
- Para ver **el otro lado**, el curso sin tratar: `Reassess in 120 minutes.` como única orden.

**No es una puerta trasera, y está comprobado por dos pruebas**: una dibuja ese mismo archivo —de modo que lo que
se prueba es lo que se abre— y la otra comprueba que con una bandera de autoridad nombrada **se niega, enumera el
problema y no ofrece botón**, y que ningún módulo de la aplicación lo importa.

## 4 bis. La vía larga, por la aplicación completa

Desde la raíz del repositorio, en la rama autorizada:

```bash
mkdir -p ~/mrs-evidencia-laboratorio
MRS_CANDIDATE_LAB=on \
MRS_PHASE3_SHADOW=shadow_compare \
MRS_PHASE3_SHADOW_FAMILIES=gi_bleed \
MRS_OFFLINE_CASES=1 \
MRS_CANDIDATE_LAB_STORE="$HOME/mrs-evidencia-laboratorio" \
  python3.11 -m streamlit run app.py
```

Después, entrar con una cuenta cuyo papel sea docente: con papel de residente la puerta refusa.

El intérprete de referencia del proyecto es **CPython 3.11**. Con otro intérprete el encuentro puede fallar por
razones ajenas al laboratorio.

## 4 ter. El recorrido completo, comando por comando, probado el 2026-12-30

Apartado 17 del mandato: *«Quiero poder interactuar personalmente con el paciente experimental y comprobar cómo
responde a mis decisiones.»* La respuesta medida es **sí, ya se puede, hoy, sin construir nada**. Lo que sigue
no es una reconstrucción de lo que debería pasar: es un encuentro que **se recorrió entero** —página real,
navegador real, servidor real— el 2026-12-30, y cada cifra de este apartado salió de esa corrida.

### Levantarlo

Desde la raíz del repositorio. El directorio de la evidencia va **fuera** del repositorio y tiene que existir
antes:

```bash
mkdir -p ~/mrs-evidencia-laboratorio
MRS_CANDIDATE_LAB=on \
MRS_PHASE3_SHADOW=shadow_compare \
MRS_OFFLINE_CASES=1 \
MRS_CANDIDATE_LAB_STORE="$HOME/mrs-evidencia-laboratorio" \
  python3.11 -m streamlit run candidate_lab/launch.py \
    --server.port 8731 --server.address 127.0.0.1 --server.headless true \
    --browser.gatherUsageStats false
```

Queda en **`http://127.0.0.1:8731`**, y `--server.address 127.0.0.1` es deliberado: escucha **sólo** en la
máquina de quien revisa (ver el apartado 5 quater). Sin `--server.port` Streamlit toma 8501, su puerto por
omisión. El repositorio **no** trae configuración de despliegue que haya que tocar: `.streamlit/config.toml`
fija una sola cosa, `fastReruns = false`, y no nombra dirección ni puerto.

**Dos detalles que cuestan una hora si no se saben, los dos medidos.** El primero: hay que invocarlo con
`python3.11 -m streamlit`, **desde la raíz del repositorio**, porque es el `-m` el que pone el directorio actual
en `sys.path`. Streamlit, por su parte, sólo añade el directorio **del guion** (`candidate_lab/`), medido en
`streamlit.web.bootstrap`: `sys.path.insert(0, os.path.dirname(main_script_path))`. Y el paquete **no** está
instalado en el sistema. De modo que quien lo arranque envuelto en otro guion —un lanzador propio, un
supervisor— perderá ese `-m` y verá `ModuleNotFoundError: No module named 'candidate_lab'`; el remedio es
`PYTHONPATH="$PWD"`, y no hay ningún defecto que arreglar en el laboratorio. *(Las pruebas no cubren esto:
`test_j9` y `test_j10` dibujan `launch.py` con `AppTest` **dentro** del proceso de pytest, donde la raíz ya está
en `sys.path`.)* El segundo: `--browser.gatherUsageStats false` apaga la telemetría de Streamlit, que si no sale
a la red.

Comprobación de que arrancó, antes de abrir el navegador:

```bash
curl -s http://127.0.0.1:8731/_stcore/health    # -> ok
```

### Lo que se ve, pantalla por pantalla

| paso | lo que se hace | lo que aparece |
|---|---|---|
| 1 | abrir la URL | el rótulo `CANDIDATE PHYSIOLOGY LAB · faculty-only development environment…`, la línea de que nada en la página escribe un observable vivo, **«Of the 17 fields a resident sees, this lab shows 9 / 17 computed by the candidate common core»**, el selector de caso (`gi_bleed_57m`, `gi_bleed_72f`) y **un solo botón**: `Open the encounter` |
| 2 | `Open the encounter` | la cabecera con **`certification status: CANDIDATE`** en la primera línea, la tabla de los 17 campos **con la procedencia dentro de cada celda**, y el aviso `THE CORE HAS NOT RUN A MINUTE YET`: antes del primer turno **todos los valores están vacíos**, y ninguno se rellena con el valor de llegada del motor heredado |
| 3 | escribir una orden en `Write an order, or ask to reassess` y pulsar `Send` | el reloj avanza, la tabla del paciente se repuebla con los números **del núcleo**, y aparecen «What each turn did», «The source, and what controlling it did», «Consciousness», «The physiological clock» y la revisión de la trayectoria |
| 4 | `Store this trajectory` | `Stored: …/candidate_lab/trajectories/<caso>__interactive__<huella>.json` |
| 5 | `Leave this encounter` | vuelve al paso 1 |

Si la configuración está incompleta **no se abre a medias**: la página dice `CANDIDATE PHYSIOLOGY LAB
UNAVAILABLE`, **enumera el problema** y **no ofrece ningún botón de entrada**. Comprobado en el navegador
quitando `MRS_PHASE3_SHADOW`:

```
CANDIDATE PHYSIOLOGY LAB UNAVAILABLE
No candidate encounter can run in this process: the configuration is incomplete or not allowed.
• shadow: MRS_PHASE3_SHADOW must be 'shadow_compare': the candidate core runs through the shadow
  session, and without it there is no candidate physiology to play with
```

### El encuentro que se recorrió, y el reloj

Seis órdenes sobre `gi_bleed_57m`. El reloj lo mueve la reevaluación que la orden pide, no un botón:

| minuto | orden | ¿corrió? | lo que el lector leyó |
|---|---|---|---|
| 0 → 2 | `Reassess the patient now.` | sí | `reassessment:EXECUTED` |
| 2 → 12 | `Start normal saline 1000 mL IV bolus. Reassess in 10 minutes.` | sí | `fluid:EXECUTED; reassessment:EXECUTED` |
| 12 → 27 | `Transfuse 2 units of packed red blood cells. Reassess in 15 minutes.` | sí | `blood:EXECUTED; reassessment:EXECUTED` |
| 27 → 37 | `Start norepinephrine 8 mcg/min. Reassess in 10 minutes.` | sí | `norepinephrine:EXECUTED; reassessment:EXECUTED` |
| 37 → 57 | `Consult gastroenterology for urgent endoscopy. Reassess in 20 minutes.` | sí | `consult:EXECUTED; reassessment:EXECUTED` |
| 57 → 57 | `Titrate norepinephrine to MAP 65.` | **no** | `clarification:HELD_CLARIFICATION` |

Al final, la página dijo: **«The core and the encounter are both at minute 57, with 57 contiguous core
minutes.»** El reloj fisiológico quedó coherente y `clock_problems()` devolvió vacío.

La última fila es la **barrera de seguridad del lector congelado**, mordiendo en vivo: «objetivo ≠ tasa». La
orden **no corrió**, **el reloj no avanzó** y la página pidió una tasa explícita con sus unidades. No es un
fallo del laboratorio: es la protección que `FD-TARGET-01` y `FD-ORDER-01` dejaron puesta, y se comporta igual
aquí que en el encuentro real.

### Los 17 campos, con lo que hicieron en esa corrida

Leído de la tabla que la página dibujó, turno a turno. La columna «de dónde viene» es literal de la celda:

| campo | de dónde viene | lo que hizo en el recorrido |
|---|---|---|
| Presión sistólica | `COMMON_CORE_SHADOW` | **87 → 91 → 105 → 110 → 120** mmHg |
| Presión diastólica | `COMMON_CORE_SHADOW` | **54 → 56 → 64 → 68 → 74** mmHg |
| Presión arterial media | `COMMON_CORE_SHADOW` | **65 → 67 → 78 → 82 → 89** mmHg |
| Relleno capilar | `COMMON_CORE_SHADOW` | **5,0 → 4,9 → 4,2 → 4,0 → 3,6** s |
| Hemoglobina | `COMMON_CORE_SHADOW` (`state:hb`) | **6,7 → 6,6 → 7,0 → 7,4 → 8,0** g/dL |
| Frecuencia cardíaca | `COMMON_CORE_SHADOW` | **124 /min, plana** |
| Saturación | `COMMON_CORE_SHADOW` | **97 %, plana** |
| Frecuencia respiratoria | `COMMON_CORE_SHADOW` | **26 /min, plana** |
| Lactato | `COMMON_CORE_SHADOW` | **4,4 mmol/L, plano** |
| Estado mental | `CORE_PRODUCES_ANOTHER_QUANTITY` | el **nivel entero `0`**; la palabra no se inventa (`C-D4`, abierta) |
| pH · PaCO₂ · bicarbonato | `CORE_REFUSES_FOR_THIS_PROFILE` | **vacíos**, con la razón en la celda (`GI-D3`, abierta) |
| Soporte respiratorio · trabajo respiratorio · extremidades · perfusión periférica | `NOT_PRODUCED_BY_THE_CORE` | **vacíos**; ninguno se rellena con el valor heredado |

Cinco de los nueve que el núcleo sostiene **se movieron con el manejo**; cuatro no cambiaron el número en
ningún minuto. Es exactamente lo que `test_candidate_lab.py::test_f1` ya medía, reproducido aquí **a mano y en
pantalla** en vez de sólo en una prueba.

### Por qué esto funciona aunque la autoridad viva **no se arme**

Conviene no confundir dos cosas que hoy dan resultados opuestos, porque de ello depende leer bien la pantalla.

**La autoridad viva de desarrollo de presión de GI no se arma hoy.** `runtime_authority.gate()` devuelve
`granted: False`, y la compuerta de linaje falla en **una sola** condición:
`runtime_shadow_evidence.core_lineage_verdict()` devuelve `failed: ['active_core_certified']`, porque el núcleo
activo `PHASE2_AMENDMENT_7` está `CANDIDATE`. Lo demás del linaje está bien —`active_core_in_lineage: True`,
`active_core_recomputes: True`, `historical_closure_verifies: True`—: lo único que falta es la certificación.
Consecuencia: **en la sala del residente el núcleo común gobierna hoy 0 de los 17 campos**, porque una autoridad
que no se arma no escribe ningún `state["observable"]`.

**El laboratorio no necesita la autoridad, y por eso sí funciona.** No *escribe* el valor del núcleo en el
paciente: lo **lee** y lo enseña, diciendo en cada celda de dónde salió. Por eso los nueve campos de la tabla de
arriba son del núcleo candidato aun con la compuerta cerrada, y por eso el laboratorio **no** se añade a
`COMMON_VIEW_READERS`: mira el valor del núcleo porque es una página experimental, no porque se haya autorizado
a ningún lector del encuentro del residente a verlo.

De ahí la respuesta exacta a «¿responde a mis decisiones por el núcleo común o por el motor heredado?»:

- **Por el núcleo común**, en los nueve campos que la tabla marca `COMMON_CORE_SHADOW`, y sólo para las órdenes
  que el mapeo representa (apartado 5 bis).
- **Por ninguno de los dos**, en los ocho restantes: están vacíos y dicen por qué. **Nunca** se rellenan con el
  valor del motor heredado, lo cual está medido con control negativo
  (`test_candidate_lab.py::test_d3`).
- **Por el motor heredado y no por el núcleo**, en las órdenes que el núcleo no representa: el motor las ejecuta,
  el núcleo las ignora, y lo que se mira no se mueve por ellas (apartado 5 ter).

Y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, que es lo que la propia página declara en su cabecera.

### La evidencia que queda

Un archivo por trayectoria, escrito **una sola vez** y sin sobrescribir:
`gi_bleed_57m__interactive__c477a593d8da4665.json`, **869 625 bytes**, con el expediente completo —`candidate`,
`identity`, `turns`, `minutes`, `trajectory`, `coherence_in_the_lab`, `source_control_effect`,
`unrepresented_by_the_core`, `replay_input`, `replay_digest`, `content_digest`, `what_this_is_not`—. Son datos
**sintéticos y de desarrollo**: la política institucional de retención sigue pendiente por indicación expresa.

## 5 bis. Qué órdenes llegan al núcleo, y cuáles no

Esta es la pregunta que decide si el experimento vale, y el documento no la contestaba. Medida orden por orden,
con **una sesión nueva por orden** para que no se contaminen, sobre `gi_bleed_57m`:

| orden escrita | ¿corrió? | clase que leyó el lector | ¿llega al núcleo? |
|---|---|---|---|
| `Start normal saline 1000 mL IV bolus.` | sí | `fluid:EXECUTED` | **sí** |
| `Give lactated Ringer's 500 mL IV now.` | sí | `fluid:EXECUTED` | **sí** |
| `Stop the normal saline.` | sí | `fluid:EXECUTED` | **sí** (el cese tiene equivalente) |
| `Transfuse 2 units of packed red blood cells.` | sí | `blood:EXECUTED` | **sí** |
| `Start pantoprazole 80 mg IV bolus.` | sí | `ppi:EXECUTED` | **sí** |
| `Give oxygen 4 L/min by nasal cannula.` | sí | `oxygen:EXECUTED` | **sí** |
| `Consult gastroenterology for urgent endoscopy.` | sí | `consult:EXECUTED` | **sí**, como hemostasia endoscópica |
| `Reassess the patient now.` | sí | `reassessment:EXECUTED` | no es fisiológica: sólo mueve el reloj |
| `Order a CBC and type and crossmatch.` | sí | `diagnostic:…` | no es fisiológica |
| `Start norepinephrine 8 mcg/min.` | sí | `norepinephrine:EXECUTED` | **NO — hueco declarado** |
| `Give tranexamic acid 1 g IV.` | sí | `tranexamic_acid:EXECUTED` | **NO — hueco declarado** |
| `Transfuse 1 unit of fresh frozen plasma.` | sí | `not_modelled:RECORDED_NOT_MODELLED` | el motor heredado tampoco lo modela |
| `Titrate norepinephrine to MAP 65.` | **no** | `clarification:HELD_CLARIFICATION` | nada corre; el reloj no avanza |
| `Intubate the patient.` | **no** | `intubation:HELD_CLARIFICATION` | nada corre; el reloj no avanza |

Las cinco primeras más la interconsulta son las que **mueven de verdad** los nueve campos del núcleo. El mapeo
que lo decide es `runtime_shadow_families.gi_interventions`, y las clases que no son fisiológicas
—`consult`, `diagnostic`, `reassessment`— están declaradas en `clinical_core.legacy_adapter.NOT_PHYSIOLOGICAL`.

**Hallazgo, abierto a decisión docente:** el ácido tranexámico es un **segundo hueco**, y ningún documento lo
nombraba. La docstring de `candidate_lab/session.py` dice que los huecos de esta familia son hoy «la
norepinefrina y el procedimiento endoscópico», y las dos mitades de esa frase están desactualizadas: el
procedimiento endoscópico **sí** se representa (entra por `endoscopy_at` como `EndoscopicHemostasis`), y el
ácido tranexámico, que no se nombra, **no**. Medido, no deducido.

## 5 ter. La medición que decide la lectura: la norepinefrina no mueve nada de lo que ves

Es el riesgo central del apartado 17, y conviene leerlo antes de sacar conclusiones de la pantalla. En el
recorrido de arriba, la presión subió de 105 a 110 mmHg **después** de la norepinefrina. Quien la ordenó podría
concluir que el vasopresor funcionó. **No funcionó: no hizo nada.**

Dos encuentros idénticos, uno **con** la orden de norepinefrina en el minuto 27 y otro **sin** ella (con una
reevaluación de los mismos 10 minutos en su lugar), comparados minuto a minuto en los nueve campos:

| caso | minutos comparados | campos que difieren |
|---|---|---|
| `gi_bleed_57m` | 57 (0…57) | **ninguno — las dos series son idénticas** |
| `gi_bleed_72f` | 57 (0…57) | **ninguno — las dos series son idénticas** |

La subida de presión era la **transfusión que seguía corriendo**, no el fármaco. El motor heredado sí ejecutó la
orden (`norepinephrine:EXECUTED`); el núcleo candidato no la representa, y por eso lo que el revisor mira no se
movió ni una milésima por ella.

Lo que impide que esto engañe es que **la página lo dice donde se ve**, con un recuadro rojo:

> `ORDERS THE CANDIDATE CORE DOES NOT REPRESENT · the two engines are not treating the same patient with the
> same thing, and the trajectory below is read with that in mind.`
> `m027-t04-0-norepinephrine | norepinephrine | no core intervention for this order type yet`

Consecuencia práctica para quien vaya a jugar con el paciente: **el manejo que el laboratorio responde de verdad
es volumen, sangre, oxígeno, inhibidor de bomba y control de la fuente**. El vasopresor se escribe, se registra
y no mueve nada de lo que se mira, y la página lo declara. Que la vía común de tono vascular (Enmienda 3,
`runtime_tone_support`) no esté cableada al adaptador de esta familia es una **decisión docente pendiente**, no
un defecto de la plomería.

## 5 quater. La vía de acceso remoto: estudiada, no construida

El mandato permite **estudiar** una vía de acceso remoto aislada y restringida, y prohíbe relajar las guardas
que impiden exponer el laboratorio en producción. Aquí no se construyó nada: no se abrió ningún puerto al
exterior, no se tocó configuración de despliegue, y **`demo-estable` y su despliegue no se tocaron** (apartado
18). Lo que sigue es el estudio.

**Las guardas que hoy lo impiden, comprobadas:**

| guarda | qué impide | comprobado |
|---|---|---|
| `not_streamlit_cloud` | abrirlo en Streamlit Community Cloud | la puerta pregunta por `on_cloud` y refusa; y si **no puede saberlo**, `_on_cloud()` devuelve `True`, o sea **un «no sé» es un no** |
| `not_in_secrets` | configurarlo por `secrets`, que es como se configuran las variables en la nube | la bandera sólo se lee del entorno del **proceso** |
| `accounts` + `faculty_role` | el acceso por contraseña compartida, y el acceso de un residente | por la vía de `app.py` exige cuentas individuales **y** papel docente |
| `no_authority_flag` | que el proceso comparta máquina con la autoridad viva | cinco banderas; cualquiera nombrada cierra el laboratorio |
| `no_other_environment`, `no_pilot` | compartir proceso con otro entorno docente o con el piloto | un proceso corre uno |
| `store` fuera del repositorio | que la evidencia caiga dentro del árbol | se rechaza con `is inside the repository` |

**Qué haría falta, si alguna vez se autoriza.** No es trabajo de la nube: la nube está cerrada por diseño y
abrirla exigiría relajar dos guardas (`not_streamlit_cloud` y `not_in_secrets`), que es justo lo prohibido. La
forma que **no** relaja ninguna guarda es dejar el proceso donde está —escuchando en `127.0.0.1`, con
`--server.address 127.0.0.1`— y que el túnel lo ponga quien revisa desde su propia máquina (por ejemplo
`ssh -L 8731:127.0.0.1:8731`), de modo que el laboratorio siga sin escuchar en ninguna interfaz pública y la
autenticación siga siendo la del canal, no la de la aplicación. **No está implementado, no está autorizado y no
se pide aquí**: queda como estudio, que es lo que el mandato permite.

## 5. Qué se va a ver, y qué no

Medido sobre el laboratorio tal como está publicado, para que nadie espere de más:

Los cinco campos de la etapa del 2026-12-30 **entraron**: tres se mueven y dos se declaran con su razón.

| campo | qué hace | medido |
|---|---|---|
| **hemoglobina** | **se mueve** | transfundir 2 unidades la sube de 6,700 a **8,463** g/dL; 1 L de cristaloide la **baja** a 6,529; sin órdenes, 6,605 |
| **consciencia** | **se mueve** | sin tratar 0 → 1 → 2 en los minutos 31 y 91; reanimado y con la fuente controlada, **plana en 0** |
| **control de la fuente** | **se mueve** | la pérdida pasa de 2,4625 a **0,25 mL/min** al minuto 60; sin interconsulta la lectura **dice** que nunca se controló, en vez de dejar un hueco |
| **equilibrio ácido-base** | **declarado**, como testigo | el núcleo lo **rechaza para este perfil** y lo dice dentro de la celda; el testigo corre aparte y **nunca rellena las celdas del paciente** |
| **lactato** | **declarado**, con su razón | recorre las cuatro posiciones de su banda y da **un solo valor a un decimal**; lo que lo bloquea no es esa constante |

De los once invariantes, los vacíos pasaron de **seis a uno**.

Tres hallazgos que conviene leer antes de sacar conclusiones de lo que se ve en pantalla:

- **Sangrar casi no mueve la concentración de hemoglobina**, y eso **no es un defecto**: una hemorragia se lleva
  volumen y glóbulos a la vez, y lo único que diluye es el relleno de plasma.
- **La saturación no cae por una hemoglobina que baja** (D3): con la hemoglobina cayendo, la SpO₂ tiene **un solo
  valor distinto** en 120 minutos, y lo mismo en los cuatro brazos.
- **Lo que mueve la consciencia es la presión y la saturación**, no el canal neurológico común: ese canal vale
  **0,0000 en los 120 minutos** de los dos brazos y los dos casos.

**Un campo que aparece y no se mueve promete algo que no cumple**, así que los dos que no se mueven lo dicen en la
celda. Y el techo de esta familia **ya no es técnico**: de los ocho campos que siguen faltando, tres están negados
por `GI-D3`, cuatro son etiquetas que el núcleo no produce y uno es el nivel de consciencia. **Ninguno se
desbloquea con más plomería**: hacen falta decisiones clínicas.

## 6. Lo que una sesión aquí no demuestra

- No demuestra que el linaje real acepte la séptima enmienda: la etapa es `CANDIDATE`, y el laboratorio existe
  justamente para jugar con un candidato sin certificar. *[Corregido el 2026-12-30, apartado 17: la redacción
  anterior decía que «las mediciones del núcleo corren bajo la **vista previa de certificación**», y de una
  sesión del laboratorio eso **no** puede ser cierto: la condición `not_certification_preview` **rechaza** el
  proceso que nombre `MRS_CORE_CERTIFICATION_PREVIEW` (medido: `enabled = False`). Quien corre bajo la vista
  previa son las **pruebas de linaje**, no el laboratorio. En una sesión del laboratorio la compuerta de linaje
  **falla** y se publica como hallazgo —`CoreLineageNotCertified` aparece en «Shadow findings»—, y **no** detiene
  el encuentro: que el candidato sea `CANDIDATE` es su razón de ser.]*
- No es validación clínica ni educativa de ninguna magnitud.
- No es el piloto con residentes, que sigue **pospuesto**.
- La evidencia que quede en el directorio nombrado es de **desarrollo**: datos sintéticos, sin política
  institucional de retención, que sigue pendiente por decisión expresa.

## 7. Decisiones del 2026-12-29 que este documento registra

- **Retención de fluidos (C-D12).** Queda ratificada como **referencia del comportamiento vigente** la
  configuración que la autoridad **ejecuta hoy**: la de `runtime_pressure_snapshot` (retención **3,516 %**,
  semivida **42,0 min**). El otro núcleo medido, el de `runtime_authority_pair` (**5,000 %**, semivida
  **20,8 min**), queda como **candidato comparativo**, registrado y legible. Esto resuelve cuál de los dos es la
  referencia; **no** valida clínicamente ninguna de las dos, y la diferencia medida entre ellas sigue siendo
  material: con la misma orden daban **PAM 33 frente a PAM 72** a las dos horas.
- **TR-4 y TR-5** quedan ratificados en los términos ya autorizados. La neutralidad de la compuerta de consciencia
  sigue siendo **transitoria** y no una afirmación fisiológica definitiva.

## 8. Apartado 17 del mandato · lo medido el 2026-12-30

El apartado 17 pedía medir antes de construir, y acota: *«No desarrolles infraestructura adicional si el entorno
existente permite realizar esa revisión.»*

**Lo permite.** Se midió leyendo el código **y ejecutándolo**: se levantó el servidor, se recorrió un encuentro
entero en un navegador real —abrir, seis órdenes, guardar la evidencia, salir— y se comprobó el reloj, la
procedencia campo por campo y la barrera de seguridad. **Por eso no se escribió una línea de código de
aplicación**: el entregable de este apartado es este runbook, probado, y las correcciones de lo que este mismo
documento decía mal.

**Lo que se corrigió de este documento**, cada cosa con su medición:

| decía | mide |
|---|---|
| «la puerta exige **cinco** condiciones» | son **trece** (`len(candidate_lab.CONDITIONS)`) |
| «`MRS_PHASE3_SHADOW_FAMILIES`: la familia debe nombrarse; sin nombrarla no abre» | **falso**: ausente **abre**; sólo cierra si se nombra una lista que deja `gi_bleed` fuera |
| «las mediciones del núcleo corren bajo la vista previa de certificación» | de una sesión del laboratorio **no** puede ser cierto: la puerta **rechaza** `MRS_CORE_CERTIFICATION_PREVIEW` |

**Lo que se añadió, y antes no estaba en ninguna parte:** qué órdenes llegan al núcleo y cuáles no (apartado
5 bis), y la medición de que **la norepinefrina no mueve nada de lo que se mira** (apartado 5 ter).

**Cómo se corrió, y qué no está controlado.** El servidor se levantó **sin red y sin credenciales**: entorno
armado desde cero (sin claves, tokens ni proxies), `HOME` dentro del directorio de la corrida, telemetría de
Streamlit apagada y escucha sólo en `127.0.0.1`. El recorrido se hizo bajo la guardia de red en proceso de la
skill `ux-antes-despues` (`scripts/aislamiento.py`), cuya autoprueba bloqueó sus tres sondas y no registró
ningún intento real de salida; el navegador fue el Chromium aislado de esa misma skill, y **ninguna petición de
la página fue a un destino no local** (cero abortos de ruta). El comando publicado arriba se verificó **aparte**,
tal cual, sin el envoltorio: dibuja la misma pantalla de entrada. Lo que **no** está controlado y se declara: el
net log de Chromium registró diez intentos a `redirector.gvt1.com`, que son su descarga del diccionario de
corrección ortográfica —se disparan con el primer `textarea`, el de las órdenes, y no aparecen en la página de
rechazo, que no lo tiene—; **no salieron**, porque la regla de resolución los dejó en `notfound`. Es una
limitación conocida del juego de banderas de esa skill con este Chromium, ajena al laboratorio y a este cambio.

**Hallazgos abiertos a decisión docente**, ninguno resuelto aquí:

1. **El ácido tranexámico es un segundo hueco de mapeo** y ningún documento lo nombraba. La docstring de
   `candidate_lab/session.py` nombra como huecos «la norepinefrina y el procedimiento endoscópico», y sus dos
   mitades están desactualizadas: el procedimiento endoscópico **sí** se representa, el ácido tranexámico **no**.
   Corregir esa docstring es una edición de la capa del laboratorio que este apartado **no** hizo, por no tocar
   código cuando el mandato pedía medir.
2. **La vía común de tono vascular no está cableada al adaptador de esta familia.** Mientras no lo esté, un
   vasopresor escrito en el laboratorio se registra y no mueve ningún observable. Cablearlo no es plomería: es
   una decisión docente, y hoy la norepinefrina a tasa absoluta **sí** es orden de la autoridad viva
   (`GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V1`) pero esa autoridad **no se arma**, porque la séptima
   enmienda está `CANDIDATE`.
3. **La única condición que separa al laboratorio de la autoridad viva es la certificación.**
   `core_lineage_verdict()` falla en `active_core_certified` y en nada más. Certificar técnicamente la Enmienda 7
   es una decisión de otro apartado, y **no** validaría clínicamente nada.
4. **El acceso remoto queda en estudio** (apartado 5 quater): ninguna guarda se relajó, ningún puerto se abrió al
   exterior, ninguna configuración de despliegue se tocó y `demo-estable` no se tocó.

**Lo que este apartado no hizo, y sigue sin autorización:** ampliar ninguna autoridad
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), tocar `clinical_core/`, el lector, `family_engine.py`,
`clinical_cases.py`, `validation/`, los baselines, las instantáneas, las concesiones ni ningún registro sellado;
elegir o calibrar ninguna magnitud clínica; iniciar el piloto con residentes, que sigue **pospuesto**; y
persistir ningún dato real.
