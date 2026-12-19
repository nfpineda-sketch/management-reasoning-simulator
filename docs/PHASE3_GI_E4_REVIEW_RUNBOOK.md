# E4 abierta: cómo revisar las veinte trayectorias, y qué se decide después

**Fecha:** 2026-12-19 · **Decisiones:** FD-E4-01 a FD-E4-04 · **Entregable:** E4 de la etapa 3B
(`docs/PHASE3_STAGE_3B_PLAN.md` §7) · **Conjunto:** `GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_1`,
20 trayectorias, digesto fijado en el cargador.

Qué es: el procedimiento para abrir la revisión E4 y leerla como pacientes completos. **No sustituye tu revisión
clínica**: aquí no hay ninguna evaluación de IA de las trayectorias, y ningún mecanismo que requiera aprobación se
modificó para abrirla.

---

## 1. Cómo abrirla

La revisión vive en el **entorno docente de desarrollo**, un solo proceso, sólo docentes, sólo los dos casos de GI
(`docs/PHASE3_FACULTY_REVIEW_ENVIRONMENT.md`). El lanzador **retiene** los otros modos mientras una revisión
anterior siga pendiente para esa cuenta, y las retenciones van en orden: re-revisión → tono → titulación →
manejo → **etapa 3B**. Para aterrizar directamente en E4, el operador libera las cuatro anteriores y deja en pie
la de 3B:

```
MRS_FACULTY_DEVELOPMENT_REVIEW=1        # el entorno docente de revisión
MRS_FACULTY_REREVIEW_GATE=off           # libera la re-revisión de la región conjunta
MRS_FACULTY_TONE_GATE=off               # libera la revisión multiescenario de tono
MRS_FACULTY_TITRATION_GATE=off          # libera la revisión de titulación
MRS_FACULTY_MANAGEMENT_GATE=off         # libera la revisión de la traza de manejo
#  MRS_FACULTY_STAGE3B_GATE  SIN DEFINIR: es la retención que mantiene abierta E4
```

Con esa configuración, al iniciar sesión con una cuenta docente el lanzador **aterriza en la revisión de la etapa
3B** y no ofrece otra cosa hasta el vigésimo envío. Si en algún momento necesitas salir de ella antes de
terminar, `MRS_FACULTY_STAGE3B_GATE=off` libera también esta retención; la revisión y tus respuestas quedan donde
están.

**Dónde se guardan tus respuestas:** en la bitácora del propio entorno de revisión, por cuenta y por escenario,
con el bloqueo de la primera impresión registrado con su hora. La limitación conocida se mantiene: el registro de
esa bitácora **no lleva firma** y se aceptó como limitación sólo para esta revisión de un proceso (FD-FAC).

## 2. Qué verás en cada una de las veinte pantallas, y en qué orden

El orden es deliberado: **primero el paciente, después la técnica.**

| # | Sección | Qué responde de tu lista |
|---|---|---|
| 1 | **Contexto clínico** y línea de llegada (PAS/PAD, PAM, FC, FR, SpO₂, Hb, lactato, consciencia) | **Presentación clínica inicial** |
| 2 | **Hallazgos de base (autoría)**: sangrado digestivo alto, sangrado durante todo el encuentro, ninguna trayectoria controla la fuente, todas terminan en la frontera a las dos horas | contexto invariable de las veinte |
| 3 | **Qué se hizo, y qué espera de ello el modelo** · cada turno en orden, con lo que el encuentro hizo con la orden | **Secuencia de intervenciones** y **respuesta esperada** |
| 4 | **El cuadro completo** · cada hallazgo sobre el mismo reloj, con las intervenciones marcadas en el minuto exacto | **Evolución multivariable** y **respuesta observada** |
| 5 | **Consciencia** · minuto a minuto, **una** lectura, la del mismo modelo que el resto de la figura | el estado mental dentro del cuadro clínico |
| 6 | **Frontera del modelo de desarrollo** · nunca significa paciente recuperado, sangrado detenido, manejo completo ni alta segura | el límite de lo que juzgas |
| 7 | **Tu primera impresión** · Q1 a Q7, se guarda mientras respondes y **al bloquear no se puede cambiar** | **coherencia clínica global**, en tus palabras |
| — | *bloqueo* | |
| 8 | **Diferencias técnicas** · la consciencia en sus **dos** lecturas del mismo minuto y lo que mostró la sala al lado del modelo, variable por variable y punto de decisión por punto de decisión | **divergencias materiales entre el motor heredado y el núcleo** |
| 9 | **Juicio global de esa trayectoria** y comentario opcional | tu veredicto |

**La primera impresión es ciega** (FD-E4-01): hasta que bloqueas no hay comparador de motores, ni categorías
propuestas, ni mecanismo, ni parámetros. Lo que ves es un paciente. Las **limitaciones** del conjunto aparecen una
sola vez, en la pantalla final, después del vigésimo envío.

### 2.1 Las preguntas

Q1 a Q5 son las de siempre (dirección, magnitud, tiempo, coherencia del conjunto, contradicción), Q6 es el
significado del manejo y **Q7** es la que esta etapa añadió: si los hallazgos del cuadro completo encajan entre
sí. El bloqueo espera a que las siete estén respondidas.

## 3. Las veinte trayectorias

Los **diez caminos ya revisados** del mismo arribo, sobre los **dos** casos (`gi_bleed_57m` y `gi_bleed_72f`):
razonables, temporizadores, incompletos y claramente no beneficiosos. Cada presión de cada trayectoria es un
minuto **comprometido** de la autoridad viva de desarrollo, y la repetición coincide.

## 4. El paquete único de decisiones, después de revisar

Las seis decisiones clínicas **no se piden como parámetros sueltos**: van agrupadas, cada una con su consecuencia
clínica y **con las trayectorias a las que afecta**, en `docs/PHASE3_GI_E4_DECISION_PACKAGE.md`. Ese paquete se
lee **después** de las veinte pantallas, no antes.

## 5. Lo que esta apertura no cambió

- Ninguna fisiología, ningún parámetro, ninguna autoridad, ningún registro sellado.
- Ninguna evaluación de IA de las trayectorias: la revisión es tuya.
- El piloto con residentes sigue pospuesto y nada se despliega para residentes.
- El único cambio ejecutable de esta apertura es **de pantalla**: el comparador de motores y las dos lecturas de
  la consciencia pasaron a **después** del bloqueo, que es lo que una primera impresión ciega exige.
