# Etapa 3B · Lo que E5, E6 y E7 necesitan, preparado por adelantado

**Fecha:** 2026-12-19 · **Decisiones:** FD-E4-15 a FD-E4-20 · **Dependencia:** las tres esperan la revisión humana
de E4 y las decisiones de `docs/PHASE3_GI_E4_DECISION_PACKAGE.md`. Nada de lo que sigue las adelanta: **ninguna
autoridad se amplió, ningún parámetro se eligió y ninguna pantalla cambió por este documento.**

---

## 1. E5 · promoción a autoridad de desarrollo de lo que la revisión acepte

### 1.1 Qué ejecuta hoy la autoridad viva

`sbp`, `dbp` y la `map` derivada, sólo en `gi_bleed_57m` y `gi_bleed_72f`, sólo en el entorno de desarrollo, con la
instantánea `GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1`, el linaje certificado activo y la concesión
`GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V3`, más `GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V1` para el control
manual de tasa. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

### 1.2 Qué exige promover una variable más

Por cada variable que la revisión acepte, E5 necesita, en este orden:

1. **la decisión docente registrada** en el Decision File, nombrando la variable y los dos casos;
2. **la magnitud derivada de la fisiología que ya existe**, no elegida: para las cuatro variables compensatorias eso
   significa una **severidad de llegada declarada por caso**, porque sin ella los mecanismos no tienen entrada
   (§3 de `docs/PHASE3_GI_E4_AI_PRELIMINARY_REVIEW.md`);
3. **una trayectoria regenerada** con esa magnitud, que vuelve a esta misma revisión **antes** de cualquier autoridad;
4. **una concesión nueva y versionada**, que no muta ninguna anterior y que el selector no abre solo;
5. **artefacto y repetición**: el encuentro debe reproducirse valor por valor desde su propio artefacto;
6. **aislamiento**: el núcleo sigue alcanzándose sólo por los dos cruces declarados.

### 1.3 Lo que ya está medido, para que E5 no empiece de cero

`test_gi_arrival_severity_survey.py` (12 pruebas) mide el paso 2 para las cuatro variables compensatorias: qué declara
hoy la llegada, qué pasa al declarar una severidad admisible, y qué **no alcanza** el perfil comprometido. Resultado
que condiciona E5: de las 42 combinaciones admisibles, **1** reproduce la frecuencia de llegada de la mujer y
**ninguna** la del varón. La frecuencia cardíaca, por tanto, **no es promovible por declaración**: exige reabrir la
ganancia cronotrópica, que es recertificación de Fase 2.

### 1.4 Orden de promoción que el análisis sugiere

| Variable | ¿Promovible tras una decisión docente? | Qué falta |
|---|---|---|
| Saturación | **no hace falta**: se queda donde está | sólo declarar la limitación |
| Relleno capilar | sí, el mecanismo ya es el correcto | la respuesta del gasto a precarga frente a poscarga |
| Frecuencia respiratoria | sí, si se declara la severidad de llegada | la fracción de la taquipnea de llegada atribuible a la acidosis |
| Lactato | sí, con la misma declaración | nada más |
| Consciencia | primero una sola lectura (E6), después mecanismo | `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta |
| Frecuencia cardíaca | **no** | la ganancia cronotrópica, en Fase 2 |

---

## 2. E6 · retirada del ocultamiento por expresiones regulares y del acoplamiento heredado

### 2.1 Inventario exacto de lo que E6 retira

Todo está en `gi_pilot.py` y es **transformación de texto pura**: no lee ningún campo de estado mental, clasifica o
retiene la frase que los lectores inventariados ya escribieron, y el registro almacenado queda intacto.

| Superficie | Función | Qué hace hoy |
|---|---|---|
| Rejilla del monitor | `display_cells` | reetiqueta la celda `MENTAL STATUS` como del modelo anterior, o la retiene tras la noradrenalina |
| Frase de respuesta del paciente | `display_update_text` (`UPDATE_MENTAL`) | clasifica la palabra entre `/min. ` y `; respiratory effort`; tras la noradrenalina la retiene **y barre** toda la lista `MENTAL_WORDS` por si hay una segunda mención |
| Línea de apariencia | `display_appearance` (`APPEARANCE_MENTAL`) | clasifica o retiene `Mental status: <Palabra>` |
| Evento de examen | `display_examination` (`EXAM_ENGAGEMENT`, `EXAM_CURRENT`) | clasifica `Current mental status:`, borra la frase de interacción derivada del nivel y barre `Mental status:` suelto |
| Modo Talk | el propio piloto | se omite tras la noradrenalina |

### 2.2 Precondición

E6 **depende de D4**: mientras convivan tres lecturas de consciencia y el residente vea la escalera de presión del
motor heredado, retirar el ocultamiento mostraría una lectura que el proyecto no respalda. El orden es: decidir una
sola lectura → retirar el ocultamiento → (si se decide) acoplar el estado neurológico a la entrega.

### 2.3 Qué prueba que la retirada es segura

No hace falta escribir pruebas nuevas: `test_gi_pilot.py` ya ejerce las cuatro funciones de arriba (13 referencias) en
los dos estados, antes y después de la noradrenalina. La retirada se verifica cambiando esas pruebas a su forma
final —las cinco superficies leen la consciencia del encuentro y **ninguna transformación corre**— y comprobando
que el registro almacenado sigue siendo el mismo byte a byte. Duplicar hoy esa cobertura sería trabajo perdido.

---

## 3. E7 · punto de control de la etapa: borrador de las limitaciones que quedarían

Borrador, no el punto de control. Se cierra cuando E4 y E5 existan.

| Limitación | Estado propuesto | Origen |
|---|---|---|
| `GI_ARRIVAL_SEVERITY_NOT_DECLARED` | **abierta**, decisión docente | los dos casos no declaran severidad de llegada; cuatro hallazgos quedan en su valor de llegada |
| `GI_ARRIVAL_HEART_RATE_OUT_OF_REACH` | **abierta**, decisión docente | ninguna severidad admisible reproduce 124 /min con el perfil comprometido |
| `LEGACY_ENGINE_OVER_NORMALISES` | **declarada** | la sala muestra FR 17 y relleno 2,5 s con el sangrado no controlado; la sala no es la referencia |
| `SPO2_DOES_NOT_DESCRIBE_DELIVERY_IN_THIS_FAMILY` | **declarada, correcta** | la saturación es plana en 20/20 y debe serlo |
| `THREE_READINGS_OF_CONSCIOUSNESS_COEXIST` | **abierta**, decisión docente | 25 de 160 puntos de decisión divergen; la sala nunca pasa de «Somnoliento» |
| `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` | **abierta** (ya existía) | nadie decidió qué hace la consciencia bajo soporte vasoconstrictor |
| `PERFUSION_RESPONSE_WEIGHTS_NOT_CALIBRATED` | **monitoreada** | el costo del vasopresor y el beneficio del volumen pesan lo mismo sobre el relleno |
| `NO_DEFINITIVE_SOURCE_CONTROL` | **declarada** | 20/20 terminan en la frontera; resangrado y hemostasia incompleta sin implementar |
| `BLOOD_LOSS_IS_INDEPENDENT_OF_PRESSURE` | **declarada** | F y H pierden lo mismo con 16 mmHg de diferencia |
| `TRANSFUSION_OVERLOAD_NOT_MODELLED` | **declarada** (ya existía en el núcleo) | ningún módulo escribe agua pulmonar por transfusión |
| `GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE` | **monitoreada** (ya existía) | ratificación de la región conjunta |
| `CONDITIONAL_PATHS_ARE_NOT_CASE_INDEPENDENT` | **declarada** | los diez caminos se escribieron contra las presiones del varón; cuatro no llegan a su paso en la mujer (FD-E4-05) |
| `FACULTY_REVIEW_LOG_IS_UNSIGNED` | **aceptada para esta revisión** (ya existía) | entorno docente de revisión controlada |

---

## 4. Lo que este documento no hace

No amplía autoridad, no elige magnitudes, no abre ninguna Enmienda, no toca `clinical_core/` ni el lector, no cambia
ninguna pantalla, no inicia el piloto y no registra ninguna revisión humana.
