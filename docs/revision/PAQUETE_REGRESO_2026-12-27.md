# Paquete de regreso · 2026-12-27

Los diez entregables del mandato, con lo que está **verificado**, lo que está **publicado y esperando**, y lo que
**depende de ti**. Las cifras son medidas; donde algo no se probó, lo dice.

---

## 1 · La URL

**`https://clinical-management-reasoning-dev.streamlit.app/`**

Existe, responde y sirve la aplicación. La dirección directa `…/~/+/` la abre sin pasar por la pantalla de acceso de
Streamlit Cloud; la protección real de la demostración es el **sistema de cuentas de la propia aplicación**, que exige
una invitación de un solo uso.

**Lo que falta, y es tuyo:** la aplicación hospedada **sigue sirviendo la versión anterior**. El candidato consolidado
está publicado en la rama que esa app despliega (`clinical-encounter-v0.13`, cabeza `9b32615`), pero Streamlit Cloud no
lo ha reconstruido en los ~25 minutos siguientes al empuje. No tengo credenciales de Streamlit Cloud, así que esto
necesita un clic tuyo: **Manage app → Reboot app** (y, si está apagado, encender la actualización automática desde la
rama).

**Cómo comprobar que ya se desplegó, sin entrar:** la portada escribe su huella de build antes del acceso.

| | |
|---|---|
| lo que sirve **ahora** | `build 7ff2ff44522b` (estado anterior a la consolidación) |
| lo que debe servir **tras el reinicio** | `build c2a10836f0e8` |

Si ves `c2a10836f0e8`, está desplegada la versión estable de la demostración.

> La huella `2cefbc7f68a9` que decía aquí antes era la del 2026-12-27. Desde entonces se publicaron `TD-507` a
> `TD-512`, y la huella es la de la versión estable de abajo. Las dos anteriores quedan nombradas y ninguna se borra.

### Apuntar el despliegue a `demo-estable`: exactamente qué hacer

**No tengo acceso administrativo a Streamlit Cloud.** Comprobado en esta sesión: no hay credenciales de Streamlit en el
entorno ni en el contenedor (`~/.streamlit/credentials.toml` no existe, ninguna variable `STREAMLIT_*`), así que
`share.streamlit.io` responde pero no puedo administrar la aplicación. Estos cuatro pasos son tuyos.

1. Entra a **share.streamlit.io** con la cuenta dueña de la aplicación.
2. En la aplicación `clinical-management-reasoning-dev`: **⋮ → Settings → General**, campo **Branch**.
3. Cámbialo de `clinical-encounter-v0.13` a **`demo-estable`** y guarda. La aplicación se reconstruye sola.
4. Si la reconstrucción no arranca en unos minutos: **Manage app → Reboot app**.

**Lo que esto NO toca, y por qué puedes hacerlo con tranquilidad:**

| | |
|---|---|
| el enlace | **se conserva**: la URL pertenece a la aplicación, no a la rama |
| la base de datos | **intacta**: vive fuera, detrás de tu secreto `MRS_DATABASE_URL`; un cambio de rama no la toca |
| las cuentas y las invitaciones | **intactas**: están en esa base, no en el código |
| los *Secrets* | **intactos**: son de la aplicación y sobreviven al cambio de rama |
| el despliegue anterior | **no se elimina**: es la misma aplicación sirviendo otro commit |

**Una salvedad, dicha antes y no después:** si tu panel no deja editar el campo *Branch* en su sitio y sólo ofrece
borrar y volver a crear la aplicación, **detente y dímelo**. Eso sí liberaría el subdominio y podría costarte el enlace,
y entonces conviene decidirlo juntos en vez de arriesgarlo.

**Cómo comprobar que salió bien, sin firmar:** abre
`https://clinical-management-reasoning-dev.streamlit.app/~/+/` y mira la línea bajo el título. Debe decir
**`v0.24.13-clinical-encounter · build c2a10836f0e8`**.

> Estado medido hoy, 2026-12-28: la aplicación está **viva** y sirve `build 7ff2ff44522b`, es decir, **la versión
> anterior**; el reinicio todavía no ocurrió. La ruta `…/~/+/` abre sin pasar por el acceso de Streamlit Cloud y
> muestra la pantalla de la propia aplicación: «Sign in to continue your training. New accounts require an invitation.»
> La protección real es ésa.

### La versión estable, identificable y lista para desplegar

Para que los desarrollos posteriores **no** cambien lo que ven las dos personas docentes, la versión de la demostración vive en
una rama propia que sólo se mueve a propósito:

| | |
|---|---|
| rama | **`demo-estable`** |
| commit | **`b3c9c58`** (adelanta a `fc4160e` por una sola corrección verificada, `TD-518`) |
| huella de build | **`c2a10836f0e8`** |
| versión | `v0.24.13-clinical-encounter` |
| certificación del nivel 2 | **4/4 verde**, corrida `52229850864`, cerrada el 2026-12-28 (ver «7 ter», abajo) |

**Lo que falta, y es tuyo, en una sola pantalla:** hoy la app despliega `clinical-encounter-v0.13`, que es la rama de
desarrollo, así que **cada empuje mío cambia lo que serviría un reinicio**. En *Manage app → Settings → Branch*,
cámbiala a **`demo-estable`**. Desde ese momento la demostración queda congelada en `b3c9c58` y yo sigo trabajando sin
tocarla; cuando haya una versión mejor, muevo la rama y te digo la huella nueva.

Si prefieres no tocar la configuración, la demostración funciona igual desde la rama de desarrollo: sólo que la huella
cambiará cada vez que publique algo, y entonces lo que comprobaste deja de ser lo que sirve.

**Límite declarado:** quería dejar también una etiqueta inmutable (`demo-v1-2026-12-28`). Esta sesión **no puede
publicar etiquetas** --GitHub las rechaza con 403, las ramas no--, así que la identificación descansa en la rama, el
commit y la huella de build, que la propia portada escribe y puedes comprobar sin entrar.

---

## 2 · Dar acceso a las dos personas docentes

*[2026-12-30: el procedimiento de acceso de esta sección sigue siendo el vigente y no cambia. Lo que se añadió ese día
es el **estado medido** del despliegue —la aplicación responde y sirve su armazón; la huella servida y la rama que
apunta **no** se pueden leer sin navegador— en `docs/revision/RUNBOOK_DESPLIEGUE_DEMO_ESTABLE.md` §4 bis. Las
invitaciones **siguen sin enviarse**, por instrucción expresa.]*

Dentro de la aplicación, sin tocar Git ni mandar contraseñas:

1. Entra con tu cuenta de administración.
2. Barra lateral → **Account administration**.
3. **Invite role** → `faculty` → **Create invitation**.
4. Copia el código y mándaselo **en privado** a la primera persona. Repite para la segunda: cada invitación es **de un solo uso**.
5. Cada uno entra a la URL → pestaña **Create account** → elige su usuario y su contraseña → pega la invitación.

Nadie comparte contraseña, cada uno tiene su cuenta, y ninguna credencial pasa por el repositorio.

**Verificado el 2026-12-27 en navegador real**, no deducido del código: sobre un despliegue local con PostgreSQL y
cuentas sintéticas, el paso 5 funciona de punta a punta. La pestaña **Create account** pide exactamente cuatro
campos —`Invitation code`, `Choose a username`, `Choose a password`, `Confirm password`—, y al pulsar **Create
account** la sesión queda **abierta en el portal docente**, con el nombre y el rol **Faculty** en la barra lateral.
No hace falta volver a entrar.

Dos cosas que conviene saber antes de invitar:

- el portal de cuentas **sólo existe si el despliegue está en modo cuentas**: con `MRS_AUTH_MODE = "accounts"` en los
  *secrets*. En el modo compartido la aplicación pide una contraseña única y va directa al encuentro, sin cuentas ni
  portal docente. El despliegue en línea ya está en modo cuentas —su portada pide usuario y contraseña—;
- las cuentas **exigen PostgreSQL**. Con SQLite la aplicación cierra el portal con un aviso y sirve el encuentro sin
  cuentas. Es a propósito y no hace falta tocar nada: el despliegue ya tiene su base.

---

## 3 · Entre tres y cinco casos recomendados

Los cinco, por lo que **enseña** cada uno. Los doce casos del banco abren, avanzan y cierran: lo mide
`test_e2e_every_family.py`, **25 pruebas en verde** sobre este mismo árbol.

| caso | por qué éste |
|---|---|
| `acs_61m_posterior` | el que recorrí de punta a punta. El ECG y la troponina llegan cuando se piden, y la orden retenida obliga a decir **qué esperas** antes de ejecutar. |
| `hypoglycemia_28m` | el más claro para ver que **no es un guion**: la dextrosa mueve la glucemia y con ella la consciencia, minuto a minuto. |
| `gi_bleed_57m` | la familia con más trabajo del núcleo común: la presión responde al volumen y a la norepinefrina en el experimento de desarrollo. |
| `opioid_35m` | un curso **reversible**: la naloxona deshace la depresión respiratoria, y no hacerlo también tiene consecuencia. |
| `pulmonary_edema_58m` | manejo rico —VNI y descongestión— con dos mecanismos comunes a la vez. |

El residente recibe el encuentro que le toca; **elegir el caso es de la persona docente**, desde *Direct a resident's
next encounter*.

---

## 4 · Un encuentro completo, verificado

Recorrido en **Chromium real** sobre el árbol consolidado, no en pruebas: entrar → comenzar → hipótesis → pedir
estudios → tratar → reevaluar → adaptar → cerrar → elegir cómo termina → reflexión posterior.

Lo que quedó medido en el camino: el reloj avanzó 0 → 13 min, el ECG se ejecutó en los minutos 10 y 11, la troponina
quedó pendiente como corresponde, y la aspirina **se retuvo** hasta que el razonamiento estuvo completo («What do you
think is going on?»). Al cerrar, la aplicación pregunta **cómo** termina el encuentro y ofrece las cuatro etapas de
revisión: *Decision Review*, *Expert Comparison*, *Adaptation Plan*, *Final Summary*.

Y **las cuatro etapas de revisión, recorridas hasta el final**: *Decision Review* (cuatro preguntas por cada una de
las dos decisiones: cómo cambió tu modelo, qué hallazgo movería tu prioridad, qué alternativa, qué esperabas y qué
reevaluarías), el **bloqueo** de esa reflexión, *Expert Comparison* (dos puntos), *Adaptation Plan* (seis campos) y
*Final Summary*. La barra lo midió: **18/18 campos · 2/2 decisiones · 2/2 comparaciones · 6/6 del plan**. Al terminar,
la página «Completed encounter review» muestra **Your Management Trace** —el registro decisión por decisión— y **Your
Adaptation Plan** redactado con las palabras del propio residente.

Dos cosas que conviene saber antes de enseñarlo:

* el comparador **no es una clave de respuestas**: construye un modelo experto defendible **con las observaciones
  registradas** del propio encuentro —las constantes antes y después de cada decisión, las acciones ejecutadas— y lo
  dice en pantalla («not an answer key and not a score»). La reflexión se **bloquea** antes de revelarlo, para que la
  comparación no pueda reescribir lo que el residente pensó primero;
* el Trace **analizado** necesita un proveedor de IA, y la demostración no lo tiene. La página lo dice sin disimulo:
  «AI analysis is not configured for this application. You can still review and download your original encounter
  record». El registro **determinista** está ahí igual, que es el que importa.

---

## 4 bis · Lo que verán las dos personas docentes, que entran con el rol `faculty`

Comprobado en el navegador sobre este árbol, con una cuenta docente:

* el **portal de residentes**, con la nota de método a la vista: «Faculty-confirmed evidence only. There is no overall
  score and no ranking»; y, ya, «Needs your attention: 1 completed encounter(s) awaiting review» —el encuentro que
  acabo de completar, esperando revisión—;
* **Direct a resident's next encounter**: ahí se **elige el caso**, que es lo que el residente no elige;
* **Begin Encounter**: una persona docente puede correr un encuentro ella misma, que es lo que harán primero;
* **Faculty case workshop**, que aparece sólo con su interruptor encendido;
* **Curricular framework (faculty reading)**, nuevo el 2026-12-27, también con su interruptor.

**Los interruptores que querrás en el panel de Secrets de Streamlit** (yo no tengo esas credenciales):

```toml
MRS_CASE_WORKSHOP      = "on"   # para que el taller docente se vea
MRS_CURRICULAR_FRAMEWORK = "on" # para que se vea la lectura del marco curricular
```

Sin ellos, esas dos secciones no aparecen: están apagadas por omisión a propósito, y eso **no** es un fallo.

**Comprobado, no supuesto** (`TD-511`). Las dos secciones leen el **entorno del proceso**, no `st.secrets`, así que
poner los interruptores en el panel de Secrets sólo funciona si Streamlit los exporta al entorno. Lo probé: puse los
dos **únicamente** en `secrets.toml`, sin ninguna variable en el proceso, y en el navegador, con cuenta docente, se
ven las dos --«Faculty case workshop · development drafts» y «Curricular framework (faculty reading)»-- junto al
tablero docente completo. Es decir: **el bloque de arriba, tal como está escrito, funciona en el panel de Secrets**.

| desde Secrets, sin nada en el proceso | ¿se ve? |
|---|:--:|
| Faculty case workshop · development drafts | **sí** |
| Curricular framework (faculty reading) | **sí** |
| Residents · Faculty sandbox | **sí** |

### El quinto punto, comprobado en español

«Comprender el potencial de adaptación curricular» ya se puede ver, en español, con cuenta docente y el
interruptor del marco puesto. La sección **«Marco curricular (lectura docente)»** muestra:

* el programa elegido y sus **tres documentos oficiales**, cada uno con su organización, su versión exacta y la
  fecha en que se verificó --*Emergency Medicine Milestones* (ACGME, hoja 2.1, segunda revisión de febrero de 2021),
  *Emergency Medicine EPA Guide* y *Pathway to Competence* (ambos del Royal College de Canadá)--;
* el estado del documento, `VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT`;
* y, debajo, qué se cuenta y cuántos hay, contado de la propia declaración.

Encabezados, explicaciones y columnas se leen en español. Lo que queda en inglés es **dato almacenado**, no palabra
de pantalla: el nombre del programa y el código del estado del documento, que es como el repositorio los nombra.

La sección lo dice de sí misma, en español: «no se lee ningún encuentro, no se juzga a nadie y no se puntúa nada.
Ningún marco está aprobado como instrumento de evaluación, y nada de esto autoriza el uso con residentes».

---

### Qué casos abrir, y en qué orden

El **sandbox docente** les deja elegir entre los **11 desafíos** del banco, así que no dependen de lo que el currículo
asignaría a un residente. De esos once, estos tres son los que recomiendo, y digo por qué cada uno:

| orden | desafío | familias | por qué éste |
|---|---|---|---|
| 1 | **`R1-05` · «Revisit the first explanation»** | neumonía, edema pulmonar | Es el **único que recorrí entero en un navegador real**, de la llegada al resumen final: la fisiología respondió turno a turno (PA 96/60 → 99/62 → 105/65, relleno 4 s → 3,2 s), el Management Trace se llenó y la revisión tiene sus cuatro etapas. Empezar por lo verificado. |
| 2 | **`R2-05` · «Explain what remains after the first finding»** | hemorragia digestiva, neumonía, cólico renal, trauma | La hemorragia digestiva es la familia con **más desarrollo detrás**: la autoridad viva de desarrollo de presión, el control manual de norepinefrina, los diez caminos revisados y el cuadro clínico completo de la etapa 3B. Es donde el motor tiene más que enseñar. |
| 3 | **`R3-01` · «Choose the next action from the observed response»** | edema pulmonar, asma, anafilaxia | Tercer año, y es el desafío que el **ejemplo publicado del Management Trace** cubre: sirve para comparar lo que ellos vean en pantalla con el registro sellado del repositorio. |

Los tres son **sintéticos**, como todo el banco. Un encuentro completo les llevará unos 15–20 minutos; el sandbox
docente **se excluye del progreso de los residentes**, así que pueden abrir, cerrar y repetir sin consecuencias.

**Lo que conviene decirles antes de empezar:** el simulador no busca el diagnóstico correcto. Lo que registra es el
**manejo**: qué vieron, qué priorizaron, qué esperaban, qué pasó y qué hicieron entonces. No hay puntaje global, ni
ranking, ni tabla de posiciones, y la retroalimentación formativa llega **después** de que una persona docente
revise, no sola.

---

## 5 · Management Trace y retroalimentación

El registro determinista está en dos pantallas reales y **sin IA**: el residente lo ve en *My encounters* antes de
cualquier puntaje, y la persona docente en la pantalla del intento, donde **leerlo no registra nada**. La
retroalimentación formativa llega después de la revisión docente: la aplicación lo dice en pantalla («Your learning
focus for this encounter is shared after a faculty member reviews it»).

---

## 6 · El taller docente

Genera, revisa, modifica y **prueba** un caso candidato. Desde `TD-491` el cuarto verbo dejó de comprobar la forma:
ancla el arribo **propio** del borrador con la regla certificada y lo **corre** por los mecanismos comunes, mostrando
qué lectura deriva el núcleo y cuál copia del caso. Once de las doce familias anclan su esqueleto; la doceava se
rechaza **por nombre**. Está apagado por omisión (`MRS_CASE_WORKSHOP=on`) y **ningún estado suyo habilita nada**.

Un detalle del 2026-12-27 que conviene que sepas antes de que lo pregunten: desde que la pantalla dejó de alcanzar
el núcleo común —un corte de aislamiento necesario, `TD-493`—, el veredicto de anclaje de una plantilla llega
desde un **registro sellado y fechado**, no de una lectura viva. La pantalla lo dice con esas palabras: «The
certified arrival rule anchored this template when it was read on 2026-12-27. It is a dated reading of a sealed
record, not a live one.» Las dos lecturas coinciden —29 de 31 variantes se anclan, y las dos que no son las de
siempre, por arribo no sinusal—, y una prueba las empareja. **Correr** el borrador contra la fisiología sigue
siendo del arnés de desarrollo, y la pantalla también lo dice.

---

## 6 bis · La lectura del marco curricular

**Es el quinto punto que pediste**: que las dos personas docentes comprendan el potencial de adaptación curricular. Hasta hoy
no tenía pantalla. Ahora es una sección del portal docente (`MRS_CURRICULAR_FRAMEWORK=on`) que muestra, de la
**propia declaración** del programa:

* los **documentos oficiales** que lo sostienen, con organización, versión y fecha de verificación —tres en
  Urgencia: ACGME *Milestones*, y dos del Royal College—;
* las cuatro cifras: **11 competencias, 33 comportamientos observables, 29 con un campo del registro que los
  lleva y 4 huecos declarados**;
* la aprobación y el uso declarado, **con las palabras del registro**: `NOT_APPROVED_FOR_ASSESSMENT`, y
  `AUTHORIZED_FOR_DEVELOPMENT_FORMATIVE_USE_SYNTHETIC_CASES_AND_FACULTY_DEMONSTRATIONS`;
* los comportamientos de la competencia que se elija, con **dónde quedaría registrada su evidencia** o su hueco.

Y lo que importa para la pregunta de la adaptación: **Interna** y **Hospital Medicine** están ahí, cada una con su
documento, y la pantalla **avisa** que, al ser provisionales, no pueden leer la evidencia de ningún encuentro
real. Agregar una especialidad costó **una declaración**; ningún módulo del motor ramifica por especialidad.

No lee la evidencia de ningún encuentro, no juzga, no puntúa, no aprueba nada y no escribe nada. Lo mide una
prueba, no una declaración.

---

## 7 · El mensaje para las dos personas docentes

> **Subject: A first look at the Management Reasoning Simulator**
>
> Hi <primera persona>, hi <segunda persona>,
>
> I'd like your eyes on something we've been building. It's a clinical simulator, but not one about reaching the right
> diagnosis — it's about making *management reasoning* visible: what you think is going on, what you decide and why,
> what you expect to happen, what you check, and what you do when the patient doesn't do what you expected.
>
> You manage a simulated patient in your own words. The physiology is a real model, not a script: the patient responds
> to what you actually order, and to what you don't. When the encounter ends, you get a Management Trace — a record of
> your reasoning, decision by decision. It is a record, not a score. The simulator never grades anyone.
>
> Link: https://clinical-management-reasoning-dev.streamlit.app/
> I'm sending each of you a one-time invitation code separately; use it on the "Create account" tab.
>
> Try one encounter end to end — 15 minutes is enough. I'd love to know: did it feel like clinical reasoning or like a
> quiz? Did the patient's response to your decisions make sense? And what would you want to see that isn't there?
>
> All patients are synthetic. This is a development build, not a finished product — some things are rough on purpose.
>
> Thank you,

---

## 7 bis · El nivel 2 que comprobaste, conciliado

Las **dos** situaciones que nombraste están cerradas, y lo confirma el propio CI en el intérprete de referencia.
Corrida `52112448474`, sobre el candidato `9ad455f`:

| fragmento | pruebas | fallas | errores | omitidas | archivos | tiempo | resultado |
|---|---:|---:|---:|---:|---:|---:|---|
| 0 | 1132 | 0 | 0 | 1 | 30 | 64 min | **success** — era el del aislamiento |
| 1 | 843 | 0 | 0 | 0 | 30 | 109 min | **success** — era el que excedía el tiempo |
| 2 | 955 | **1** | 0 | 0 | 29 | 81 min | failure |
| 3 | 57 | 0 | 0 | 0 | 2 | 40 min | success |
| **total** | **2987** | **1** | **0** | **1** | **91** | | |

* **manifiesto cerrado: 2987 = 2987.** No quedó ninguna prueba sin ejecutar;
* **una sola huella** del candidato (`c17f965d…`) en los cuatro fragmentos: fue inmutable de principio a fin;
* **0 omisiones por configuración**; la única omisión no lo es.

### El candidato corregido, en verde

La corrida `52123767586`, sobre `7bb9add` --el candidato con `TD-504` reparado--, cerró **los cuatro fragmentos en
`success`**:

| fragmento | pruebas | fallas | errores | omitidas | archivos | manifiesto | tiempo |
|---|---:|---:|---:|---:|---:|:--:|---:|
| 0 | 1132 | 0 | 0 | 1 | 30 | 1132 = 1132 | 79 min |
| 1 | 843 | 0 | 0 | 0 | 30 | 843 = 843 | 83 min |
| 2 | 955 | 0 | 0 | 0 | 29 | 955 = 955 | 84 min |
| 3 | 57 | 0 | 0 | 0 | 2 | 57 = 57 | 40 min |
| **total** | **2987** | **0** | **0** | **1** | **91** | **2987 = 2987** | |

* **ningún archivo quedó sin terminar** en ninguno de los cuatro;
* **0 omisiones por configuración**; la única omisión no lo es;
* **una sola huella** del candidato (`b6eaf63c…`) y `candidato_inmutable: true` en los cuatro: fue inmutable de
  principio a fin.

Con esto, las dos situaciones que nombraste están cerradas y **la conciliación del nivel 2 está completa**: lo que
antes fallaba pasa, y lo único que había fallado después --mi propia regresión-- también.

---

La única falla era **mía**, y de hoy: la memoización que hizo terminar el fragmento 1 pedía la etapa más nueva del
núcleo **por su nombre**, y eso rompe la guarda del linaje, que existe justamente para que un archivo no se quede
atrás cuando se certifique la Enmienda siguiente. Reparada como la guarda pide —las etapas salen de la indirección
y crecen solas— en `TD-504`, y el nivel 2 del candidato corregido está en curso.

---

## 7 ter · El encuentro completo, recorrido en un navegador real

Lo que los cinco puntos que pediste necesitan, probado hoy en el navegador con la cuenta docente sintética
`faculty_demo`, sobre PostgreSQL y con las cuentas activas. **No es la app en línea**: es el mismo código, corriendo
aquí. Lo de allá queda pendiente de tu Reboot.

| punto | estado |
|---|---|
| (1) crear la cuenta por invitación | **verificado**: pestaña «Create account», cuatro campos, y al enviar la sesión queda abierta en el portal docente |
| (2) seleccionar y realizar un encuentro completo | **verificado**: «Begin Encounter» → monitor (FC 108, SpO₂ 91, PA 96/60, FR 28) → dos decisiones en texto libre → 0, 15 y 30 min → «Complete Encounter & Begin Review» |
| (3) revisar el Management Trace | **verificado**: «Your Management Trace» está en la pantalla de revisión, con el **registro completo del encuentro en PDF, Markdown y JSON** y su propio selector de idioma |
| (4) explorar el taller docente | **verificado** (apartado 6) |
| (5) entender la adaptación curricular | **verificado** (apartado 6 bis) |

**La fisiología respondió a lo que se decidió**, y la pantalla lo dice en palabras clínicas: tras 500 mL de salino
al 0,9 % en 20 minutos y oxígeno a 2 L/min, «375 mL de 500 infundidos al minuto 15», PA 96/60 → 99/62 → 105/65,
FC 108 → 106 → 103, SpO₂ 91 → 93 → 92 y el relleno capilar de 4 s a 3,2 s. El lactato pedido en el segundo turno
volvió a los 20 minutos: 3 mmol/L.

**La comparación con el modelo experto no usa IA**, y lo dice ella misma: «AI analysis is not configured for this
application». Lee de vuelta lo que la persona expresó y lo que el encuentro registró, minuto a minuto, y termina
con la frase que importa: *un cambio después del tratamiento no establece por sí mismo su causa*.

### Una advertencia de operación que sólo se ve probándolo

Los tres interruptores **no se encienden los tres a la vez**. `MRS_CURRICULUM_CANDIDATE_REVIEW` **reemplaza el
tablero** de una cuenta docente: con él puesto, las dos personas docentes ven la revisión de candidatos y **no** el portal, los
residentes, el taller ni el encuentro. Es su diseño y está declarado, pero no es lo que querrías en una demostración.
Para la demostración: `MRS_CASE_WORKSHOP` y `MRS_CURRICULAR_FRAMEWORK` encendidos, y la revisión de candidatos
**apagada**, encendiéndola sólo para mirarla.

**Medido, no supuesto** (`TD-510`). No es que los interruptores se peleen: con los tres puestos los tres dicen que
sí --la revisión de candidatos responde `GRANTED` y los otros dos `True`--, y aun así en el navegador, con cuenta
docente, sólo se ve esto:

| con los tres interruptores puestos | ¿se ve? |
|---|:--:|
| Curricular candidate review | **sí** |
| Case workshop | no |
| Curricular framework | no |
| Residents · Faculty sandbox (el tablero docente) | no |

La causa es el **orden**, no un permiso: la revisión de candidatos se dibuja antes del tablero y lo detiene, así
que el taller y el marco --que se dibujan **dentro** del tablero, como el décimo paso de la ruta de demostración--
nunca llegan a la pantalla aunque estén encendidos. Las únicas exclusiones reales que la página declara son contra
`MRS_FACULTY_DEVELOPMENT_REVIEW` y `MRS_PHASE3_GI_PILOT`, y ésas sí responden `REFUSED`.

**Decisión tuya, no la tomé:** las otras tres superficies de desarrollo son **secciones** del tablero docente y
ésta lo **reemplaza**. Podría ser una sección más, con las mismas seis condiciones de acceso intactas --cuentas
individuales, rol docente, fuera de Streamlit Cloud, fuera de Secrets, un solo entorno--, que son las que de verdad
la protegen; lo que cambiaría es que deja de presentarse como un entorno aparte, y eso lo dice su propio rótulo.
No lo cambié porque es cómo se presenta una superficie de sólo docentes, no un defecto.

---

## 8 · Certificaciones y motor fisiológico

**Enmienda 5 · cerrada técnicamente.** La confirmación integral **sin vista previa** (corrida `51490381945` sobre
`bb78690`) está registrada y sellada en `docs/revision/PHASE2_AMENDMENT_5_PREVIEW_FREE_CONFIRMATION.json`: 782
archivos, **17 839 ejecuciones, 0 fallas, 0 errores**, 66 omitidas, manifiesto 17 564/17 564 sin faltantes, duplicadas
ni inesperadas, diez fragmentos en el entorno de referencia. **Cero omisiones por configuración.** El registro de
linaje no se editó: la confirmación lo nombra por su digesto.

**Núcleo activo:** `PHASE2_AMENDMENT_5`, 150 fuentes. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

**La consolidación está verificándose aparte.** La certificación de un árbol no se transfiere a otro: el nivel 2 sobre
el candidato consolidado corre en CI mientras escribo esto, y su resultado no está leído.

---

## 9 · Disponible, experimental y pendiente

**Disponible y verificado:** el encuentro completo por las pantallas reales en las doce familias; el registro
determinista en dos pantallas; las cuentas con invitación; la introducción nueva de la portada; el taller docente
detrás de su interruptor.

**Experimental, detrás de compuertas apagadas:** la autoridad de desarrollo de presión de GI y el control manual de
norepinefrina (sólo dos casos, sólo desarrollo); la ruta de demostración docente; el piloto de GI; la Enmienda 2 de
consciencia sistémica. Ninguno cambia lo que ve un residente salvo donde está declarado.

**Pendiente, y dicho como pendiente:** el Trace **analizado**, que necesita un proveedor de IA que la demostración no
tiene (el determinista sí está); la re-medición del costo de integración sobre el árbol fusionado; el marco de Interna / Hospital Medicine, que sigue
**provisional** porque su documento oficial no se ha obtenido ni verificado y por eso **no puede leer la evidencia de
ningún encuentro real**; el piloto con residentes, **pospuesto, no cancelado**.

---

## 10 · Lo que de verdad necesita tu decisión

1. **Reiniciar la app en Streamlit Cloud** para que sirva `2cefbc7f68a9`. Es el único bloqueo de infraestructura y es
   un clic; no tengo esas credenciales.
2. **Dos representaciones selladas con el mismo nombre** (`…SUCCESSOR_3`), una por línea paralela. Ninguna se
   reescribió y la gemela se conserva entera; cuál de las dos historias vale es tuyo (`TD-492`).
3. **Once identificadores de decisión tomados dos veces** (`FD-A4-06/07`, `FD-CURR-01..08`, `FD-P3-320`). Renumerar a
   ciegas reescribiría la historia de uno de los dos ciclos.
4. **«protects …» ligado a dos ranuras distintas** del léxico curricular: prioridad y orden en una línea, objetivo de
   preservación en la otra. Entraron las que no chocan; ésta espera.
5. Lo que el mandato ya reservaba: validación clínica, aprobación educativa formal, ampliación de autoridad
   fisiológica, políticas de datos, inicio del piloto y cualquier gasto.

Ninguna de las cinco bloquea el resto del desarrollo.

---

## 7 ter · El nivel 2 del candidato de la demostración, cerrado y conciliado

*Añadido el 2026-12-28, al cerrar la corrida.*

El candidato de `demo-estable` —**`b3c9c58`**, huella **`c2a10836f0e8`**— tiene su nivel 2 **cerrado en verde**.
Corrida **`52229850864`**, conclusión de la corrida completa: `success`.

| fragmento | archivos | pruebas | fallas | errores | omitidas | manifiesto |
|---|---|---|---|---|---|---|
| 0 de 4 | 30 | 1 132 | 0 | 0 | 1 | esperadas 1 132 = vistas 1 132, faltan 0 |
| 1 de 4 | 30 | 843 | 0 | 0 | 0 | esperadas 843 = vistas 843, faltan 0 |
| 2 de 4 | 29 | 955 | 0 | 0 | 0 | esperadas 955 = vistas 955, faltan 0 |
| 3 de 4 | 2 | 57 | 0 | 0 | 0 | esperadas 57 = vistas 57, faltan 0 |
| **total** | **91** | **2 987** | **0** | **0** | **1** | **2 987 = 2 987, faltan 0** |

Los cuatro fragmentos **suman exactamente** el total del manifiesto: 1 132 + 843 + 955 + 57 = **2 987**. Y lo que más
importa del verificador: **cero omisiones por configuración** (`"cuantas": 0`, `"motivos": []`) en los cuatro. Es
decir, **ninguna prueba obligatoria dejó de correr por faltarle algo al entorno**, que es la condición que el propio
verificador pone para llamar satisfactoria a una corrida.

El trabajo independiente de **equivalencia multiplataforma** —que nunca es una compuerta— también cerró `success`,
con `cuantas_difieren: 0`.

El candidato anterior, `fc4160e`, ya había cerrado 4/4 verde en la corrida `52222438054`. Los dos están verificados,
y `b3c9c58` es el que la rama `demo-estable` apunta.

**Una limitación que conviene decir con todas sus letras.** La barrida **local** de este mismo candidato **no
verificó nada**: murió por su propio tiempo de espera (código de salida 124 en las cuatro particiones, 0 pruebas
contadas, ~47 minutos, 18 % recorrido). No se relanzó, y la cobertura de `b3c9c58` la da el CI, no esa barrida. Con
esto queda conciliado lo que el punto 7 bis dejó en curso.

**Lo que sigue siendo tuyo y no mío:** apuntar Streamlit Cloud a `demo-estable` (*Manage app → Settings → Branch*).
Desde aquí no puedo leer la huella desplegada —la sonda devuelve la pantalla de ingreso y `data.streamlit.io` está
bloqueado por el proxy—, así que **no afirmo si la rama ya cambió**.
