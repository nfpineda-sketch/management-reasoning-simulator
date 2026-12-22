# Catálogo de hipoglicemia

> Generado por `tools_hypoglycemia_catalog.py` desde `hypoglycemia_catalog.py`, `hypoglycemia_battery.py` y `corrections_registry.py`. No se edita a mano.
> Catálogo 1.0.0 · batería 1.0 · mecanismo de glucosa 2.0 · declaraciones de evaluación 1.1.

Autorización docente del 2026-09-25, etapas 0–2. Las tres variantes del banco se expresan mediante el catálogo y el catálogo compone las otras nueve combinaciones de sus tres ejes. **Las nueve composiciones no se ofrecen a residentes**: sólo un docente o un administrador las abre, en el sandbox, para revisarlas.

Tres estados que no se mezclan:

- **Compatible**: cumple las relaciones del catálogo, pasa el contrato de los casos del banco, sus declaraciones de evaluación son alcanzables y se lanza en el motor real.
- **Probado**: la batería lo jugó en el motor real con acciones estructuradas y ninguna comprobación técnica encontró un defecto técnico. Una comprobación que choca con una decisión clínica pendiente no se cuenta como defecto ni como aprobada: se muestra aparte, con su decisión. Describe una cobertura concreta —los guiones y comprobaciones de abajo— y no equivale a validado. No prueba el lenguaje libre.
- **Revisado clínicamente**: sólo lo produce la acción registrada de un docente identificado, sobre una versión; se registra en la aplicación (panel del sandbox docente), no en este documento. Este documento no atribuye ninguna revisión.

## Resumen

| Combinaciones | Del banco | En revisión | Compatibles | Probadas | Defectos técnicos | Con decisión clínica pendiente |
|---|---|---|---|---|---|---|
| 12 | 3 | 9 | 12 | 12 | 0 | 0 |

## Ejes

- **Mecanismo** (`mechanism`): `insulin` Insulina; `sulfonylurea` Sulfonilurea; `alcohol_fasting` Alcohol y ayuno.
- **Acceso venoso** (`iv_access`): `working` Vía funcionante; `failed` Vía fallida.
- **Gravedad** (`severity`): `severe` Severa: glucosa bajo el umbral de convulsión del motor; `moderate` Moderada: glucosa en la banda somnolienta del motor.
- Bandas de gravedad, derivadas de los umbrales del motor (`glucose_rescue`): severa [25, 40) mg/dL; moderada [45, 70) mg/dL, con 52 mg/dL en las composiciones. Son bandas del simulador, no una clasificación clínica.

## Condiciones que el motor ya ejecuta

| Condición | Qué significa | Dónde vive | Decide el caso |
|---|---|---|---|
| `sulfonylurea_effect` | Efecto de sulfonilurea: la glucosa vuelve a caer hasta que el octreótido lo detiene | glucose_rescue.drift_per_min, glucose_rescue.octreotide_active | sí |
| `endogenous_insulin` | Secreción propia de insulina: una sobrecorrección sobre 200 mg/dL provoca un rebote | glucose_rescue.step (rebote tras sobrecorrección) | sí |
| `glycogen_depleted` | Reservas de glucógeno agotadas: el glucagón moviliza poco | glucose_rescue.treatment_gain (glucagón al 30 %) | sí |
| `thiamine_deficient` | Déficit probable de tiamina: segundo objetivo del manejo | sin efecto fisiológico (decisión docente 8, 2026-09-21); oportunidad de evaluación | sí |
| `iv_access_failed` | La cánula con que llega no está en la vena: de lo que corre por ella llega el 15 % a la circulación (bolo, infusión y medicamentos endovenosos; DC4, 2026-09-29) | glucose_rescue (la vía, versión 2.0: delivered_share, infusion_share, move_infusion, access_finding); family_engine (_line_for, vascular_access) | sí |
| `diabetes` | Diabetes declarada en la historia | relato (historia y comorbilidades) | no |
| `arrival_glucose` | Glucosa al llegar (mg/dL) | family_engine._initialize (glucosa basal) | no |
| `arrival_mental_status` | Estado de conciencia autorado al llegar | estado observable autorado al llegar | no |

## Compatibilidades · Necesaria para la coherencia del modelo

| | Regla | Por qué |
|---|---|---|
| N1 | La sulfonilurea es el mecanismo si y sólo si el caso trae su efecto (la glucosa que vuelve a caer). | El motor representa la sulfonilurea sólo por ese efecto (recurrence_risk). |
| N2 | Una sulfonilurea supone secreción propia de insulina. | Actúa liberando la insulina del propio paciente; sin ella no tendría sobre qué actuar. |
| N3 | La hipoglicemia por alcohol y ayuno supone glucógeno agotado. | Es la definición del mecanismo: sin reservas agotadas el alcohol solo no la produce. |
| N4 | El eje de acceso venoso y el estado de vía fallida del motor coinciden. | El eje es el estado del motor, no una etiqueta aparte. |
| N5 | La gravedad es la banda del motor en que cae la glucosa de llegada. | Las bandas se derivan de los umbrales de glucose_rescue; no se reescriben. |
| N6 | Si hay efecto de sulfonilurea, el fármaco se nombra entre los medicamentos. | Descubribilidad: la misma regla que la compuerta de los casos generados. |
| N7 | Si hay déficit de tiamina, la historia dice el alcohol o el ayuno. | Descubribilidad: la misma regla que la compuerta de los casos generados. |
| N8 | Si el glucógeno está agotado, la historia dice los días sin comer. | Descubribilidad: el residente puede saber por qué el glucagón moviliza poco. |
| N9 | Un paciente que no está alerta tiene una fuente colateral para la historia. | La misma exigencia que el banco verifica en todos sus casos. |

## Compatibilidades · Supuesto particular de una configuración

| | Regla | Por qué |
|---|---|---|
| A1 | El tipo de diabetes se declara en cada configuración; no se deduce del mecanismo. | Una insulina o una sulfonilurea pueden aparecer sin diabetes (exposición accidental o facticia). |
| A2 | Las reservas de glucógeno se declaran en cada configuración; la diabetes tipo 1 no las fija. | Un paciente con tipo 1 que lleva días sin comer puede tenerlas agotadas: es una condición del escenario. |
| A3 | El déficit de tiamina se declara en cada configuración; el alcohol no lo impone. | Es un riesgo, no una certeza: una configuración de alcohol y ayuno puede no tenerlo. |

## Compatibilidades · Simplificación pendiente de revisión clínica

| | Regla | Por qué |
|---|---|---|
| S1 | En diabetes tipo 1 no hay secreción propia de insulina (se ignora la secreción residual). | Simplificación del modelo; pendiente de revisión clínica. |

## Parámetros del motor usados como referencia técnica

La batería los usa como referencia, nunca como criterio para juzgar a un residente, estén revisados o no. La última columna dice lo que el repositorio registra de cada uno: una magnitud revisada es un parámetro docente del simulador, no un criterio de evaluación. Sin revisión registrada: P5, P10, P11. Las preguntas están en `docs/HIPOGLICEMIA_DECISIONES_PENDIENTES.md`.

| | Parámetro | Valor actual | Revisión |
|---|---|---|---|
| P1 | `glucose_rescue.drift_per_min` | Caída espontánea de 0,08 mg/dL/min, igual para toda insulina y toda dosis; 0,6 mg/dL/min con sulfonilurea hasta el octreótido. | Magnitud revisada. Revisada por la facultad el 2026-09-20 como magnitud docente (docs/HYPOGLYCEMIA_MAGNITUDES.md). |
| P2 | `glucose_rescue.SEIZURE_GLUCOSE, SEIZURE_AFTER_MIN, POST_ICTAL_MIN` | Convulsión tras 20 minutos acumulados bajo 40 mg/dL; el reloj se reinicia al subir de 40; 10 minutos postictales. | Magnitud revisada. Revisada por la facultad el 2026-09-20 como magnitud docente (docs/HYPOGLYCEMIA_MAGNITUDES.md). |
| P3 | `glucose_rescue.CONSCIOUSNESS_BY_GLUCOSE` | La conciencia depende sólo de la glucosa: alerta ≥70, somnoliento 45–69, obnubilado 25–44, sin respuesta <25. | Magnitud revisada. Revisada por la facultad el 2026-09-20 como magnitud docente (docs/HYPOGLYCEMIA_MAGNITUDES.md). |
| P4 | `family_engine._minute (4 mg/dL por gramo, 10 g por minuto)` | Una ampolla de 25 g sube la glucosa unos 100 mg/dL en unos 3 minutos. | Magnitud revisada. Revisada por la facultad el 2026-09-20 como magnitud docente (docs/HYPOGLYCEMIA_MAGNITUDES.md). |
| P5 | `glucose_rescue.GLUCAGON_*, GLYCOGEN_*, DEPLETED_GLYCOGEN_SHARE` | Glucagón: inicio a los 10 min, 1,6 mg/dL/min por 25 min; la segunda dosis moviliza la mitad y la tercera nada; con glucógeno agotado, 30 %. | Pendiente de revisión. La cinética y las dosis repetidas se revisaron el 2026-09-20; el 30 % con glucógeno agotado se implementó con la decisión 8 (docs/DECISIONES_3_4_8_MAGNITUDES.md) y esa magnitud no tiene revisión registrada. |
| P6 | `glucose_rescue.ORAL_*` | Carbohidrato oral sólo si está alerta: inicio a los 5 min, 1,2 mg/dL/min por 25 min. | Magnitud revisada. Revisada por la facultad el 2026-09-20 como magnitud docente (docs/HYPOGLYCEMIA_MAGNITUDES.md). |
| P7 | `glucose_rescue.INFUSION_G_PER_ML` | Glucosado al 10 %: 100 mL/h suman 0,67 mg/dL/min. | Magnitud revisada. Revisada por la facultad el 2026-09-20 como magnitud docente (docs/HYPOGLYCEMIA_MAGNITUDES.md). |
| P8 | `glucose_rescue.REBOUND_*` | Con secreción propia, una glucosa sobre 200 provoca a los 30 min una caída extra de 0,8 mg/dL/min hasta bajar de 100. | Magnitud revisada. Revisada por la facultad el 2026-09-20 como magnitud docente (docs/HYPOGLYCEMIA_MAGNITUDES.md). |
| P9 | `glucose_rescue.OCTREOTIDE_*` | Octreótido de 25 a 500 mcg: inicio a los 15 min, dura 360 min y detiene por completo la caída de la sulfonilurea. | Magnitud revisada. Revisada por la facultad el 2026-09-20 como magnitud docente (docs/HYPOGLYCEMIA_MAGNITUDES.md). |
| P10 | `glucose_rescue.FAILED_ACCESS_SHARE, delivered_share, infusion_share` | Vía fallida: de lo que corre por la cánula que no está en la vena llega el 15 % a la circulación -- el bolo, la infusión al 10 % y los medicamentos endovenosos -- hasta que se instala una vía nueva; lo intramuscular, subcutáneo, intranasal u oral no pasa por ella, y una aguja intraósea es un acceso propio. La glucosa actúa en proporción a lo que llega; el glucagón y el octreótido se absorben del tejido como una dosis subcutánea (DC4-F, opción B). | Pendiente de revisión. El alcance lo decidió la facultad el 2026-09-29 (DC4) y el 15 % se mantiene como abstracción; la magnitud no tiene revisión registrada. El glucagón y el octreótido por la vía fallida actúan como una dosis subcutánea: DC4-F, opción B mínima, decidida el 2026-09-29. |
| P11 | `family_engine._discharge_alarm, DISCHARGE_RETURN_DELAY_MIN` | Tras un alta, una glucosa bajo 60 hace que el paciente vuelva 20 minutos después. | Pendiente de revisión. El principio es de las decisiones docentes 1 y 2 del 2026-09-21 (un alta con el problema en curso trae de vuelta al paciente); el umbral de 60 mg/dL y los 20 minutos no tienen revisión registrada. |
| P12 | `decisión docente 8 (2026-09-21)` | La tiamina no despierta al paciente ni su ausencia lo deteriora. | Decisión docente, sin magnitud. Decisión docente 8 (2026-09-21); no tiene magnitudes propias. |

## Las doce combinaciones

| Configuración | Origen | Mecanismo · acceso · gravedad | Glucosa y conciencia al llegar | Condiciones | Compatible | Probado | Referencias | Pendiente |
|---|---|---|---|---|---|---|---|---|
| `hypoglycemia_28m` | banco | Insulina · Vía funcionante · Severa: glucosa bajo el umbral de convulsión del motor | 34 mg/dL, Drowsy | — | sí | sí (7/7 técnicas) | 6/6 | — |
| `hypoglycemia_76f` | banco | Sulfonilurea · Vía funcionante · Severa: glucosa bajo el umbral de convulsión del motor | 38 mg/dL, Obtunded | `sulfonylurea_effect`, `endogenous_insulin` | sí | sí (8/8 técnicas) | 9/9 | — |
| `hypoglycemia_54m_thiamine` | banco | Alcohol y ayuno · Vía fallida · Severa: glucosa bajo el umbral de convulsión del motor | 32 mg/dL, Drowsy | `endogenous_insulin`, `glycogen_depleted`, `thiamine_deficient`, `iv_access_failed` | sí | sí (14/14 técnicas) | 6/6 | — |
| `hypoglycemia_cfg_insulin_working_moderate` | en revisión | Insulina · Vía funcionante · Moderada: glucosa en la banda somnolienta del motor | 52 mg/dL, Drowsy | — | sí | sí (7/7 técnicas) | 5/5 | — |
| `hypoglycemia_cfg_insulin_failed_severe` | en revisión | Insulina · Vía fallida · Severa: glucosa bajo el umbral de convulsión del motor | 34 mg/dL, Drowsy | `iv_access_failed` | sí | sí (13/13 técnicas) | 5/5 | — |
| `hypoglycemia_cfg_insulin_failed_moderate` | en revisión | Insulina · Vía fallida · Moderada: glucosa en la banda somnolienta del motor | 52 mg/dL, Drowsy | `iv_access_failed` | sí | sí (13/13 técnicas) | 5/5 | — |
| `hypoglycemia_cfg_sulfonylurea_working_moderate` | en revisión | Sulfonilurea · Vía funcionante · Moderada: glucosa en la banda somnolienta del motor | 52 mg/dL, Drowsy | `sulfonylurea_effect`, `endogenous_insulin` | sí | sí (8/8 técnicas) | 8/8 | — |
| `hypoglycemia_cfg_sulfonylurea_failed_severe` | en revisión | Sulfonilurea · Vía fallida · Severa: glucosa bajo el umbral de convulsión del motor | 38 mg/dL, Obtunded | `sulfonylurea_effect`, `endogenous_insulin`, `iv_access_failed` | sí | sí (14/14 técnicas) | 8/8 | — |
| `hypoglycemia_cfg_sulfonylurea_failed_moderate` | en revisión | Sulfonilurea · Vía fallida · Moderada: glucosa en la banda somnolienta del motor | 52 mg/dL, Drowsy | `sulfonylurea_effect`, `endogenous_insulin`, `iv_access_failed` | sí | sí (14/14 técnicas) | 8/8 | — |
| `hypoglycemia_cfg_alcohol_fasting_working_severe` | en revisión | Alcohol y ayuno · Vía funcionante · Severa: glucosa bajo el umbral de convulsión del motor | 32 mg/dL, Drowsy | `endogenous_insulin`, `glycogen_depleted`, `thiamine_deficient` | sí | sí (8/8 técnicas) | 7/7 | — |
| `hypoglycemia_cfg_alcohol_fasting_working_moderate` | en revisión | Alcohol y ayuno · Vía funcionante · Moderada: glucosa en la banda somnolienta del motor | 52 mg/dL, Drowsy | `endogenous_insulin`, `glycogen_depleted`, `thiamine_deficient` | sí | sí (8/8 técnicas) | 6/6 | — |
| `hypoglycemia_cfg_alcohol_fasting_failed_moderate` | en revisión | Alcohol y ayuno · Vía fallida · Moderada: glucosa en la banda somnolienta del motor | 52 mg/dL, Drowsy | `endogenous_insulin`, `glycogen_depleted`, `thiamine_deficient`, `iv_access_failed` | sí | sí (14/14 técnicas) | 6/6 | — |

## Correspondencia de las tres variantes del banco

- `hypoglycemia_28m` → Insulina · Vía funcionante · Severa: glucosa bajo el umbral de convulsión del motor. Condiciones: —. Supuestos de la configuración: Diabetes tipo 1, confirmada por su información de emergencia. Reservas de glucógeno no agotadas: estaba bien al empezar el turno y sólo omitió el almuerzo. Sin déficit de tiamina: ninguna exposición al alcohol ni ayuno.
- `hypoglycemia_76f` → Sulfonilurea · Vía funcionante · Severa: glucosa bajo el umbral de convulsión del motor. Condiciones: `sulfonylurea_effect`, `endogenous_insulin`. Supuestos de la configuración: Diabetes tipo 2 tratada con glimepirida. Reservas de glucógeno no agotadas pese a dos días de ingesta escasa (supuesto de esta configuración). La enfermedad renal crónica está en el relato y no en el motor: la recurrencia la modela sólo el efecto de la sulfonilurea.
- `hypoglycemia_54m_thiamine` → Alcohol y ayuno · Vía fallida · Severa: glucosa bajo el umbral de convulsión del motor. Condiciones: `endogenous_insulin`, `glycogen_depleted`, `thiamine_deficient`, `iv_access_failed`. Supuestos de la configuración: Sin diabetes: su páncreas responde a una sobrecorrección. Déficit probable de tiamina en este paciente (supuesto de esta configuración, no una regla del alcohol). La cánula con que llega no está en la vena. Se declara al llegar sin decir que falla, igual que en las configuraciones con vía funcionante; el examen del sitio y una respuesta que no alcanza la muestran (DC2, 2026-09-29).

## Preservación técnica

Comparación con el registro del 2026-09-25 (commit d184845), antes de que existiera el catálogo: el caso, su declaración de evaluación, su estado de lanzamiento y veinte guiones de acciones estructuradas en el motor real. Una coincidencia es regresión, no aceptación clínica.

| Variante | Caso | Declaración | Lanzamiento | Guiones distintos |
|---|---|---|---|---|
| `hypoglycemia_28m` | `/patient/body` | nueva versión (C-2026-09-28-01, C-2026-09-28-10, C-2026-09-28-17) | idéntico | `untreated`, `existing_line_dextrose`, `new_line_then_dextrose`, `glucagon_im`, `glucagon_iv_existing_line`, `double_ampoule`, `infusion_after_ampoule`, `infusion_existing_line`, `octreotide_sc`, `octreotide_iv_existing_line`, `thiamine_then_dextrose`, `intraosseous_dextrose`, `oral_after_recovery`, `early_discharge`, `admission`, `ed_observation`, `examinations`, `oral_while_not_alert`, `failed_line_then_new_line` |
| `hypoglycemia_76f` | `/patient/body` | nueva versión (C-2026-09-28-01, C-2026-09-28-10, C-2026-09-28-17) | idéntico | `untreated`, `existing_line_dextrose`, `new_line_then_dextrose`, `glucagon_im`, `glucagon_iv_existing_line`, `double_ampoule`, `infusion_after_ampoule`, `infusion_existing_line`, `octreotide_sc`, `octreotide_iv_existing_line`, `thiamine_then_dextrose`, `intraosseous_dextrose`, `oral_after_recovery`, `early_discharge`, `admission`, `ed_observation`, `examinations`, `oral_while_not_alert`, `failed_line_then_new_line` |
| `hypoglycemia_54m_thiamine` | `/faculty/discriminating_findings`, `/faculty/management_focus`, `/faculty/review_questions`, `/patient/body` | nueva versión (C-2026-09-25-05, C-2026-09-28-01, C-2026-09-28-10, C-2026-09-28-17) | idéntico | `untreated`, `existing_line_dextrose`, `new_line_then_dextrose`, `glucagon_im`, `glucagon_iv_existing_line`, `double_ampoule`, `infusion_after_ampoule`, `infusion_existing_line`, `octreotide_sc`, `octreotide_iv_existing_line`, `thiamine_then_dextrose`, `intraosseous_dextrose`, `oral_after_recovery`, `early_discharge`, `admission`, `ed_observation`, `examinations`, `oral_while_not_alert`, `failed_line_then_new_line` |

Cada diferencia está declarada en el registro de correcciones; la prueba `test_hypoglycemia_preservation` acepta esas y ninguna otra.

## Correcciones intencionales

| | Corrección | Alcance | Tipo | Relevancia clínica | Versiones |
|---|---|---|---|---|---|
| C-2026-09-25-01 | Las tres variantes de hipoglicemia se expresan mediante el catálogo | familia hypoglycemia | refactor | none | catalog — → hypoglycemia 1.0.0 |
| C-2026-09-25-02 | Umbrales de conciencia y pistas del mecanismo de glucosa en un solo lugar | general | refactor | none | — |
| C-2026-09-25-03 | El foco docente de hypoglycemia_54m_thiamine contradecía la decisión 8 | variante hypoglycemia_54m_thiamine | text | clinical | catalog — → hypoglycemia 1.0.0 |
| C-2026-09-25-04 | Lo que la vía fallida agrega al texto docente de cada caso | familia hypoglycemia | text | clinical | — |
| C-2026-09-25-05 | hypo_no_thiamine deja de ser un evento crítico; nueva versión de las declaraciones (cobertura 1.1) | familia hypoglycemia | clinical_decision_applied | clinical | coverage 1.0 → 1.1 |
| C-2026-09-25-06 | Abrir la rúbrica o el análisis de un caso generado no interrumpe el circuito | general | technical_defect | none | — |
| C-2026-09-25-07 | Las declaraciones de evaluación se congelan con cada encuentro | general | technical_defect | none | — |
| C-2026-09-25-08 | Sin configuración explícita, sólo el administrador inicia una generación libre | general | policy | none | — |
| C-2026-09-25-09 | El lector: la infusión al 10 % en español y la glucosa escrita como solución | general | technical_defect | clinical | — |
| C-2026-09-26-01 | El panel de la rúbrica conserva sus botones, la telaraña su etiqueta superior y el rechazo nombra el evento | general | technical_defect | none | — |
| C-2026-09-26-02 | «My progress» reconstruye el Management Trace del residente desde el análisis guardado | general | technical_defect | none | — |
| C-2026-09-26-03 | El lector: órdenes de glucosa, vías e interconsultas escritas como en una ficha | general | technical_defect | clinical | — |
| C-2026-09-26-04 | La página docente pregunta menos a la base: de 20 a 12 transacciones por cambio en la rúbrica | general | refactor | none | — |
| C-2026-09-26-05 | La sala pagaba la imagen del paciente aunque la regla B1 negara el gasto a ese rol | general | technical_defect | none | — |
| C-2026-09-26-06 | Banco persistente de imágenes del paciente: misma persona, estado actual, gasto con tope | general | technical_defect | none | — |
| C-2026-09-26-07 | La línea del presupuesto de imágenes se leía como una fórmula en el panel docente | general | technical_defect | none | — |
| C-2026-09-26-08 | Con la barra lateral abierta, la sala del encuentro quedaba en parte debajo de ella | general | technical_defect | none | — |
| C-2026-09-26-09 | Imágenes del paciente: las decisiones aprobadas por el docente, y sin gasto en lo que ya falló | general | technical_defect | none | — |
| C-2026-09-26-10 | Imágenes del paciente: contextura corporal realista, que sigue el peso del caso | general | technical_defect | none | — |
| C-2026-09-26-11 | El desnivel real/ideal deja de preguntar por sí solo; la convención se registra como pendiente | general | clinical_decision_applied | clinical | — |
| C-2026-09-26-12 | Los casos generados registran talla y origen del cuerpo (esquema v4): un recorrido, una interpretación | general | clinical_decision_applied | clinical | generated_case_schema mrs.generated.case.v3 → mrs.generated.case.v4 |
| C-2026-09-26-13 | «The history you took» vuelve al documento del residente por el recorrido real | general | technical_defect | clinical | — |
| C-2026-09-26-14 | Fentanilo en microgramos: rango propio, etiqueta en mcg y equivalencia declarada | general | technical_defect | clinical | — |
| C-2026-09-26-15 | Adrenalina IM y ácido tranexámico por kilo: comprensión, validación y ejecución separadas | general | technical_defect | clinical | — |
| C-2026-09-26-16 | Función renal residual declarable; el caso en diálisis deja de orinar 70 mL/h | variante bradycardia_hyperk_63m | clinical_decision_applied | clinical | — |
| C-2026-09-26-17 | El peso seco inferido (117 kg) se retira: no está registrado hasta que la facultad lo defina | variante bradycardia_hyperk_63m | clinical_decision_applied | clinical | — |
| C-2026-09-26-18 | La evaluación conoce sus convenciones: alcance por observación en el Brief y junto a la rúbrica | general | policy | clinical | — |
| C-2026-09-26-19 | Imágenes: los rangos de IMC orientan sin excluir por poco, y la nota de la foto es neutral | general | clinical_decision_applied | clinical | — |
| C-2026-09-26-20 | La prueba que dependía del orden: el reemplazo del generador de una prueba no sobrevive a su fin | general | technical_defect | none | — |
| C-2026-09-26-21 | Una dosis por kilo conserva la cantidad del residente con la unidad escrita como en el registro | general | technical_defect | cosmetic | — |
| C-2026-09-26-22 | Los documentos se escriben en el idioma en que se jugó el encuentro; quien los abre puede elegir el otro | general | policy | cosmetic | — |
| C-2026-09-26-23 | Un documento en español dice en español sus propias palabras | general | text | cosmetic | — |
| C-2026-09-26-24 | El texto del modelo se traduce al pedirlo, una vez, y el original en inglés sigue siendo el registro | general | policy | cosmetic | — |
| C-2026-09-26-25 | La narrativa de los 31 casos del banco en español, usada sólo después de la revisión docente de cada caso | general | policy | cosmetic | — |
| C-2026-09-27-01 | Peso y talla en los 31 casos del banco y en la ficha, sólo para encuentros nuevos | general | clinical_decision_applied | clinical | — |
| C-2026-09-27-02 | Volumen corriente por kilo sobre el peso corporal predicho; el volumen absoluto se respeta | general | clinical_decision_applied | clinical | — |
| C-2026-09-27-03 | Dosis por kilo: el tipo de peso explícito se respeta, se registra el peso usado y un mismo efecto por dosis | general | clinical_decision_applied | clinical | — |
| C-2026-09-27-04 | Imágenes: compatibilidad visual amplia; se retira la diferencia rígida de 15 kg | general | clinical_decision_applied | clinical | — |
| C-2026-09-27-05 | El registro completo del encuentro (PDF y Markdown de la revisión) se escribe en el idioma del encuentro | general | policy | cosmetic | — |
| C-2026-09-27-06 | Un informe de examen dice su propia estructura en español, y una imagen se realiza, no se toma como muestra | general | text | cosmetic | — |
| C-2026-09-27-07 | La sala y las pantallas de revisión dicen en español, enteras, las frases fijas del motor | general | text | cosmetic | — |
| C-2026-09-27-08 | El portal del residente, la pantalla de la Management Trace y el registro de la sala en el idioma de quien lee | general | policy | cosmetic | — |
| C-2026-09-27-09 | Los portales docentes, la rúbrica, el progreso, el banco de imágenes, las cuentas y el currículo en el idioma de quien lee | general | policy | cosmetic | — |
| C-2026-09-27-10 | Los descriptores de la rúbrica en español, sólo después de la aprobación docente de cada dominio | general | policy | cosmetic | — |
| C-2026-09-27-11 | Revisión docente de la traducción de la rúbrica: redacción, orientación frente a indicación, ayuda y autonomía, D4 frente a D5 | general | policy | cosmetic | — |
| C-2026-09-27-12 | El idioma del encuentro se fija al iniciarlo y el selector queda bloqueado mientras está en curso | general | policy | cosmetic | — |
| C-2026-09-27-13 | DF-7: el razonamiento del residente se registra como lo escribió en el Management Trace | general | technical_defect | none | — |
| C-2026-09-27-14 | DF-10: el alta conserva el plan con el que se escribe, en ambos idiomas | general | technical_defect | clinical | — |
| C-2026-09-28-01 | C14 declarado caso por caso en el banco: 14 con oportunidad, 16 sin ella y acs_54m_inferior sin revisar | general | clinical_decision_applied | clinical | — |
| C-2026-09-28-02 | KD-01: una vía escrita antes del fármaco, sin verbo, es la vía de ese fármaco | general | technical_defect | clinical | — |
| C-2026-09-28-03 | Un encuentro nuevo empieza sin el cierre del encuentro anterior | general | technical_defect | none | — |
| C-2026-09-28-04 | DF-22: nueve clases de oración que perdían, invertían o retenían una orden de primera línea | general | technical_defect | clinical | — |
| C-2026-09-28-05 | Lo que la página dice de una orden sigue a lo que el motor ejecutó; una aclaración no pierde la orden retenida | general | technical_defect | none | — |
| C-2026-09-28-06 | L-F01: un encuentro antiguo se lee con los temas de historia de su propio caso | general | technical_defect | none | — |
| C-2026-09-28-07 | L-F04: la trayectoria del perfil sigue a los encuentros, no a las confirmaciones | general | policy | none | — |
| C-2026-09-28-08 | DF-23: la acinesia de de Winter se sostiene con la arteria cerrada; bradycardia_bb_54f llega somnolienta | variante acs_52m_de_winter, bradycardia_bb_54f | clinical_decision_applied | clinical | — |
| C-2026-09-28-09 | Regresiones de las correcciones del ciclo 6 halladas por la revisión adversarial del diff, corregidas | general | technical_defect | clinical | — |
| C-2026-09-28-10 | C4 = NO en todo el entorno de observación: los 31 casos, los casos generados y PS001 | general | clinical_decision_applied | clinical | opportunities 1.0 → 1.1 |
| C-2026-09-28-11 | C14 NO en acs_54m_inferior: los 31 casos del banco quedan revisados para C14 | variante acs_54m_inferior | clinical_decision_applied | clinical | — |
| C-2026-09-28-12 | TD-21: transfundir una hemorragia activa en trauma ya no dispara una sobrecarga falsa | familia trauma | clinical_decision_applied | clinical | — |
| C-2026-09-28-13 | TD-26: cada hemoderivado se lee como se escribió; ninguno se pierde en silencio ni se vuelve otro | general | clinical_decision_applied | clinical | — |
| C-2026-09-28-14 | C7-06 y TD-22: medidas de control de hemorragia, acceso intraóseo y prueba de embarazo, por clase y EN/ES | general | technical_defect | clinical | — |
| C-2026-09-28-15 | DF-24: quién confirmó, qué revisión alimenta el radar, la razón de la anulación y el aviso del borrador | general | policy | clinical | — |
| C-2026-09-28-16 | L-F07 B: las 9 composiciones del catálogo de hipoglicemia heredan el C14 NO de su caso de origen | variante hypoglycemia_cfg_alcohol_fasting_failed_moderate, hypoglycemia_cfg_alcohol_fasting_working_moderate, hypoglycemia_cfg_alcohol_fasting_working_severe, hypoglycemia_cfg_insulin_failed_moderate, hypoglycemia_cfg_insulin_failed_severe, hypoglycemia_cfg_insulin_working_moderate, hypoglycemia_cfg_sulfonylurea_failed_moderate, hypoglycemia_cfg_sulfonylurea_failed_severe, hypoglycemia_cfg_sulfonylurea_working_moderate | policy | clinical | — |
| C-2026-09-28-17 | TDFC: TD1, F1, C1 y C3 declarados caso por caso, con su componente observable y lo que queda fuera | general | clinical_decision_applied | clinical | — |
| C-2026-09-28-18 | DF-16a/b/c: una lista de órdenes conserva cada orden; una repetición deja correr su orden | general | technical_defect | clinical | — |
| C-2026-09-28-19 | TD-29: «cuando», «when» y «once» hacen de una orden un plan cuando nombran el estado del paciente | general | technical_defect | clinical | — |
| C-2026-09-28-20 | TD-30: interconsultas, endoscopía, cultivos y vías escritas sin verbo ya no se pierden | general | technical_defect | clinical | — |
| C-2026-09-28-21 | TD-31: la adrenalina IM sin dosis pregunta su dosis en miligramos, nunca una velocidad | general | technical_defect | clinical | — |
| C-2026-09-28-22 | TD-32: los residuos de hemoderivados ya no se pierden ni se leen como un pedido | general | technical_defect | clinical | — |
| C-2026-09-28-23 | KD-05: «OK to discharge» y «ok para alta» son un alta; el alta conserva su receta | general | technical_defect | clinical | — |
| C-2026-09-28-24 | Deuda menor del ciclo 8: TD-23, TD-25, TD-27 y TD-28 | general | technical_defect | none | — |
| C-2026-09-29-01 | TD-39: un alta para más tarde es un plan de destino, registrado y no realizado ahora | general | technical_defect | clinical | — |
| C-2026-09-29-02 | TD-34: una reevaluación en horas espera sus minutos: «Reassess in 1 h» son 60, nunca 0 | general | technical_defect | clinical | — |
| C-2026-09-29-03 | TD-36: un tratamiento recibido antes de la atención del residente es historia, no una orden | general | technical_defect | clinical | — |
| C-2026-09-29-04 | TD-33: para la regla de sobrecarga en trauma, sólo la sangre repone el déficit hemorrágico | familia trauma | clinical_decision_applied | clinical | — |
| C-2026-09-29-05 | DF-20 cerrado sin cambios: acs_54m_inferior declara TD1, F1, C1 y C3 | variante acs_54m_inferior | clinical_decision_applied | clinical | — |
| C-2026-09-29-06 | DF-23 fila 4a: el pulmón del POCUS de acs_70f_left_main dice lo que dicen su examen y su radiografía | variante acs_70f_left_main | clinical_decision_applied | clinical | — |
| C-2026-09-29-07 | Revisión adversarial del ciclo 9: lo que halló en TD-39, TD-34 y TD-36, corregido dentro de su clase | general | technical_defect | clinical | — |
| C-2026-09-29-08 | Segunda revisión del ciclo 9: lo que halló en las correcciones de la primera, corregido | general | technical_defect | clinical | — |
| C-2026-09-29-09 | La prueba de la sala y el banco de imágenes pasaba o fallaba según el caso sorteado | general | technical_defect | none | — |
| C-2026-09-29-10 | TEP: el shock obstructivo atribuible indica la trombólisis de inmediato; la noradrenalina sola nunca | familia pulmonary_embolism | clinical_decision_applied | clinical | — |
| C-2026-09-29-11 | DC1: la conciencia escrita al llegar es la que el motor muestra, sin volver a leerla | variante bradycardia_ccb_68m, pulmonary_edema_58m, pulmonary_edema_75f, hypoglycemia_28m, hypoglycemia_54m_thiamine | clinical_decision_applied | clinical | — |
| C-2026-09-29-12 | POCUS de la HDA: la VCI y el VI leen el llenado que el motor modela, no el volumen acumulado | variante gi_bleed_57m, gi_bleed_72f | clinical_decision_applied | clinical | — |
| C-2026-09-29-13 | TD-31: las medidas sobre una fuente externa no se suman; el registro dice si el sangrado disminuye o se detiene | familia trauma | clinical_decision_applied | clinical | — |
| C-2026-09-29-14 | Hipoglicemia DC2–DC5: la falla es de la vía, no de la glucosa en bolo | familia hypoglycemia | clinical_decision_applied | clinical | glucose_rescue 1.0 → 2.0 |
| C-2026-09-29-15 | acs_70f_left_main: el VI de llegada dice el grado leve que el modelo mantiene | variante acs_70f_left_main | text | clinical | — |
| C-2026-09-29-16 | §154AB: el residente lee el foco de aprendizaje de un encuentro después de la revisión docente | general | policy | none | — |
| C-2026-09-29-17 | TD-41: abrir una página o un PDF lee las traducciones guardadas; sólo el pedido del lector traduce | general | policy | none | — |
| C-2026-09-29-18 | KD-31: el tamizaje cita como contexto el tratamiento informado como recibido antes | general | policy | clinical | — |
| C-2026-09-29-19 | DC9: las filas TD/F/C de las composiciones son las de su origen, como propuesta pendiente | variante hypoglycemia_cfg_alcohol_fasting_failed_moderate, hypoglycemia_cfg_alcohol_fasting_working_moderate, hypoglycemia_cfg_alcohol_fasting_working_severe, hypoglycemia_cfg_insulin_failed_moderate, hypoglycemia_cfg_insulin_failed_severe, hypoglycemia_cfg_insulin_working_moderate, hypoglycemia_cfg_sulfonylurea_failed_moderate, hypoglycemia_cfg_sulfonylurea_failed_severe, hypoglycemia_cfg_sulfonylurea_working_moderate | policy | clinical | — |
| C-2026-09-29-20 | DF-23 fila 6 (B): la pared reperfundida queda aturdida; a lo sumo levemente disminuida | familia acs | clinical_decision_applied | clinical | — |
| C-2026-09-29-21 | DF-23 fila 7 (A): anaphylaxis_63m_betablocked muestra fibrilación auricular en el monitor y el ECG | variante anaphylaxis_63m_betablocked | clinical_decision_applied | clinical | — |
| C-2026-09-29-22 | DF-23 fila 8 (A modificada): embarazo, FUM y menstruación son un tema propio; sin dato, «No documentado» | general | clinical_decision_applied | clinical | — |
| C-2026-09-29-23 | Hipoglicemia: la vía de llegada se nombra sin decir quién la instaló | familia hypoglycemia | text | cosmetic | — |
| C-2026-09-29-24 | TD-18 sin I-F18: el encuentro y su directiva en una transacción, errores registrados, claves únicas y filas ilegibles | general | technical_defect | none | — |
| C-2026-09-29-25 | TD-44: activar, desactivar o cambiar el rol o el año de una cuenta queda con su autor y su hora | general | technical_defect | none | — |
| C-2026-09-29-26 | TD-42, TD-43 y TD-38: las pantallas del piloto distinguen encuentros parecidos, no ofrecen un ZIP vencido y no preguntan después de un plan | general | technical_defect | none | — |
| C-2026-09-29-27 | DC4-F (opción B mínima): el glucagón y el octreótido por la cánula fallida actúan como una dosis subcutánea | familia hypoglycemia | clinical_decision_applied | clinical | — |
| C-2026-09-29-28 | TD-10, TD-03, TD-09 y TD-05: el commit en cada turno del Trace, los vínculos de marco congelados con la observación, la cola docente más rápida y las pruebas de recarga aisladas | general | technical_defect | none | — |
| C-2026-09-30-01 | DC6 (P-01 A): la tiamina es una medida complementaria de D3; su omisión aislada no baja D3 de 2 y darla puede contribuir a D3 = 3 | familia hypoglycemia | clinical_decision_applied | clinical | — |
| C-2026-09-30-02 | P-06: las declaraciones del TEP dicen el criterio de trombólisis que aplica el motor (shock obstructivo atribuible al TEP, o hipotensión sostenida de 15 minutos consecutivos) | familia pulmonary_embolism | clinical_decision_applied | clinical | — |
| C-2026-09-30-03 | P-10: el portafolio completo de una cuenta inactiva lo prepara sólo un administrador | general | policy | none | — |
| C-2026-09-30-04 | P-11: los 10 scripts de regresión heredados quedan retirados con su motivo; cada script, activo o retirado | general | policy | none | — |
| C-2026-09-30-05 | TD-46: una línea del POCUS o del E-FAST de un caso sin relato aprobado se ve entera en inglés | general | technical_defect | cosmetic | — |
| C-2026-09-30-06 | P-04: la trombólisis actúa sobre el trombo esté o no indicada; efecto, sangrado y juicio, separados | familia pulmonary_embolism | clinical_decision_applied | clinical | — |
| C-2026-09-30-07 | P-05: el resto de un esquema de alteplasa completa la primera dosis; otra dosis es un segundo curso registrado, sin efecto propio | familia pulmonary_embolism | clinical_decision_applied | clinical | — |
| C-2026-09-30-08 | P-06 corregido: el criterio de lisis distingue el shock obstructivo de la hipotensión sostenida, con el vasopresor que la presión necesita | familia pulmonary_embolism | clinical_decision_applied | clinical | — |
| C-2026-09-30-09 | P-07: pulmonary_edema_75f llega con la vista neutral; la aprobación clínica de V34 queda pendiente | variante pulmonary_edema_75f | clinical_decision_applied | clinical | — |
| C-2026-09-30-10 | TD-47: con el tubo endotraqueal no se ausculta ni se cobra estridor; la anafilaxia sigue su curso | familia anaphylaxis | technical_defect | clinical | — |
| C-2026-09-30-11 | R-3: C3 de anaphylaxis_29f es una oportunidad parcial: la anticipación de la vía aérea, no su ejecución | variante anaphylaxis_29f | clinical_decision_applied | clinical | — |
| C-2026-09-30-12 | R-2: criterios C14 de acs_61m_posterior y acs_70f_left_main; sus fichas siguen pendientes | variante acs_61m_posterior, acs_70f_left_main | clinical_decision_applied | clinical | — |
| C-2026-09-30-13 | R-4: las 18 frases finales del motor quedan para revisión, y la sala usa «aumento de volumen», «dolor a la palpación» y «suero glucosado» | general | text | clinical | — |
| C-2026-10-02-01 | El portal docente en español muestra en español el tipo de cada evento crítico y sus decisiones | general | technical_defect | none | — |
| C-2026-10-02-02 | TD-48: el E-FAST muestra cada ventana que documenta su caso, en la sala, el Trace y los documentos | familia trauma | technical_defect | clinical | — |
| C-2026-10-02-03 | TD-49: la trombólisis de un SCA queda registrada una vez por dosis | familia acs | technical_defect | clinical | — |
| C-2026-10-02-04 | TD-50: el examen de la anafilaxia dice el estridor que el motor tiene ahora | familia anaphylaxis | clinical_decision_applied | clinical | — |
| C-2026-10-02-05 | D-4 y D-5: las notas de la trombólisis de la TEP nombran el criterio completo, también en español | familia pulmonary_embolism | text | clinical | — |
| C-2026-10-02-06 | D-6: la frase 18 de R-4 recupera su verbo, en la sala y en el borrador | familia hypoglycemia | text | cosmetic | — |
| C-2026-10-02-07 | D-7 y D-8: la C14 de la 52m usa la motilidad informada y la de la 70f se juzga con lo que la sala muestra | variante acs_52m_de_winter, acs_70f_left_main | clinical_decision_applied | clinical | — |
| C-2026-10-02-08 | D-3 y D-8: lo que el simulador no muestra ni trata se declara por caso y se lee donde el docente evalúa | variante pulmonary_embolism_33f, acs_70f_left_main, pneumonia_46f, pneumonia_83m, trauma_limb_hemorrhage_27m, trauma_hemothorax_41m | clinical_decision_applied | clinical | — |
| C-2026-10-02-09 | TD-56: una aprobación de foto espera su cuenta, nunca se registra bajo otra, y el despliegue lo verifica | general | technical_defect | none | — |
| C-2026-10-02-10 | TD-59: «General appearance» dice, bajo el resumen del motor, lo que el caso escribió y sigue siendo cierto | variante anaphylaxis_63m_betablocked, renal_colic_34m, bradycardia_ccb_68m, bradycardia_bb_54f, bradycardia_hyperk_63m, trauma_limb_hemorrhage_27m, trauma_hemothorax_41m | technical_defect | clinical | — |
| C-2026-10-02-11 | El examen en español: cada línea entera en un idioma, y el tórax reescrito de la anafilaxia va con su caso | general | technical_defect | cosmetic | — |
| C-2026-10-06-01 | Fase 0 (0A-0B): cada orden termina con un destino registrado y las órdenes independientes corren | general | technical_defect | clinical | — |
| C-2026-10-06-02 | Fase 0 (0C): ningún residente recibe automáticamente el motor heredado PS001 | general | policy | none | — |
| C-2026-10-06-03 | Fase 0 (0D): un envío se escribe antes de correr, corre una vez y no se pierde | general | technical_defect | none | — |
| C-2026-10-06-04 | Fase 0 (0E-0F): esperar avanza el reloj, reevaluar es una mirada inmediata y un evento crítico corta la espera | general | technical_defect | clinical | — |
| C-2026-10-06-05 | Fase 0 (0G-0H): un paro es un paro, el potasio del laboratorio es el del motor y cada evento dice su origen | general | technical_defect | clinical | — |
| C-2026-10-06-06 | Fase 0 (0I): el registro nunca asienta contra el residente lo que decidió una limitación | general | technical_defect | none | — |
| C-2026-10-06-07 | Fase 0 (0J): lo que halló la batería de aceptación — órdenes que aún desaparecían e infusiones que no se detenían | general | technical_defect | clinical | — |
| C-2026-10-06-08 | Fase 0 (0J): el paro de la bradicardia se lee de la frecuencia que muestra el monitor | familia bradycardia | technical_defect | clinical | — |
| C-2026-10-06-09 | Fase 0 (0J): el paro de la anafilaxia dice que la adrenalina se dio y se agotó, y el del hemotórax es una limitación | variante anaphylaxis_29f, anaphylaxis_63m_betablocked, trauma_hemothorax_41m | technical_defect | clinical | — |
| C-2026-10-06-10 | Fase 0 (0J-0K): batería de aceptación de los 31 casos y congelamiento del piloto | general | policy | none | — |
| C-2026-10-06-11 | Fase 0 (0J): una reevaluación sólo espera lo que una respuesta puede completar | general | technical_defect | clinical | — |
| C-2026-10-06-12 | Cierre de la Fase 0: una orden cuyo nombre ningún vocabulario conoce no desaparece | general | technical_defect | clinical | — |
| C-2026-10-06-13 | F0-12: la orden escrita después de la respuesta a una aclaración corre como orden propia | general | technical_defect | clinical | — |
| C-2026-10-06-14 | F0-11: las frases nuevas de la Fase 0 en español, con las palabras citadas como se escribieron | general | text | cosmetic | — |
| C-2026-10-08-01 | XR-18: la aclaración de la vía oral con el paciente que no puede tragar, en inglés y en español | general | text | cosmetic | — |
| C-2026-10-08-02 | TD-81: el relato en español de los 30 casos del piloto, atado a las versiones que aprobó la docencia | general | text | cosmetic | — |
| C-2026-10-08-03 | TD-81: la rúbrica en español (D1 a D5), atada a las versiones que aprobó la docencia | general | text | cosmetic | — |
| C-2026-10-08-04 | TD-82 y TD-85: lo que dicen el paro y la recaída (K-18, K-E5, K-E6, K-E16) | general | clinical_decision_applied | clinical | — |
| C-2026-10-08-05 | TD-83, TD-51, TD-52 y TD-84: el examen dice el estado del motor | general | clinical_decision_applied | clinical | — |
| C-2026-10-08-06 | TD-79 y TD-80: X-1, la sala en español sin inglés no declarado ni claves internas | general | text | cosmetic | — |
| C-2026-10-08-07 | TD-80 y TD-86: lo que halló la revisión adversarial de IG-3 a IG-5, y el encabezado del intento repetido | general | text | cosmetic | — |
| C-2026-10-08-08 | TD-86: ES-P1 a ES-P7 en español, con la redacción que decidió la docencia | general | text | cosmetic | — |
| C-2026-10-08-09 | TD-86: ES-P8 a ES-P13 en español, con la redacción que decidió la docencia | general | text | cosmetic | — |
| C-2026-10-08-10 | La prueba del aspecto general que dependía del orden: «antes de aprobar» sin relato instalado | general | technical_defect | none | — |
| C-2026-10-15-01 | E2b: un Send no deja visible un bedside anterior | general | technical_defect | clinical | — |
| C-2026-10-15-02 | E1: los errores de conexión y rollback del store no llegan crudos a la pantalla | general | technical_defect | none | — |
| C-2026-10-15-03 | Nuevo reader freeze pre-Fase 1: se acepta el estado post-V3 ya desplegado | general | policy | none | — |
| C-2026-10-15-04 | Gobernanza de presentación: pacing preparation y Magnesio sérico | general | text | cosmetic | — |
| C-2026-10-17-01 | Hosted: un solo fragmento nombrado para todo el workspace del encuentro | general | technical_defect | none | — |
| C-2026-11-20-01 | Órdenes de infusión: un número sin unidades nunca se ejecuta como tasa | general | technical_defect | clinical | — |
| C-2026-11-20-02 | Órdenes de infusión: un objetivo o una tasa incompleta nunca es una tasa, y se repara en el lector | general | technical_defect | clinical | — |
| C-2026-11-21-01 | Órdenes vasoactivas: una tasa y una suspensión pertenecen a un solo fármaco, la unidad se exige y la orden incompleta nunca se vuelve ejecutable | general | technical_defect | clinical | — |
| C-2026-12-21-01 | La condición crítica «el digesto de la Fase 2 cambió» informaba la compuerta entera y no el digesto del cierre | general | technical_defect | none | — |

## La batería, configuración por configuración

Técnicas (T): el motor hace lo que el modelo dice; una falla es un defecto técnico, salvo que su arreglo exija una decisión clínica. Referencias (R): tiempos y magnitudes de los parámetros actuales, pendientes de revisión; se conservan para notar un cambio, no son criterios.

### `hypoglycemia_28m`

Insulina · Vía funcionante · Severa: glucosa bajo el umbral de convulsión del motor. Guiones: Glucosa capilar, ampolla por una vía que llega, mantención y destino (manejo adecuado); Alternativa: vía nueva antes de la primera dosis (manejo adecuado); 25 minutos sin nada que suba la glucosa, luego el manejo adecuado (demora); Error: doble ampolla (error frecuente); Glucagón intramuscular como única medida (error frecuente); Control: sin tratamiento, leído a los 20 y a los 30 minutos, para medir efectos (demora); Error: infusión sin ampolla en una hipoglicemia severa (error frecuente); Error: carbohidrato oral a un paciente que no está alerta (error frecuente); Recuperación: tras la vía oral rechazada, la ampolla por una vía que llega (recuperación).

| | Comprobación | Resultado | Observado | Parámetros |
|---|---|---|---|---|
| T1 | Una ampolla por una vía que llega sube la glucosa sobre 70 mg/dL | ✅ | 34 → 133 mg/dL tras la ampolla por una vía que llega | — |
| T2 | Con una vía nueva lo que se da llega, y la vía nueva se dice igual con o sin falla (DC2) | ✅ | 133 mg/dL a los 10 minutos | — |
| T7 | La vía oral se rechaza a un paciente que no está alerta | ✅ | rechazado | — |
| T13 | Una orden rechazada no deja nada a medias: la siguiente, correcta, se ejecuta completa | ✅ | tras el rechazo, 133 mg/dL y Alert | — |
| T8 | El rebote de una sobrecorrección ocurre sólo con secreción propia de insulina | ✅ | sin rebote sin secreción propia | — |
| T9 | Sin mantención la glucosa vuelve a caer sólo con efecto de sulfonilurea | ✅ | cae 0.08 mg/dL/min sin mantención | — |
| T12 | El estado de conciencia autorado al llegar es el que el motor muestra al minuto 1 (DC1) | ✅ | llega 'Drowsy' con 34 mg/dL; sin tratamiento, al minuto 1 el motor muestra 'Drowsy' con 33.9 mg/dL | — |
| R1 | Alerta a los 10 minutos de una ampolla efectiva | ✅ | Alert a los 10 minutos de la ampolla | P3, P4 |
| R2 | Con la mantención de su mecanismo no vuelve a bajar de 70 | ✅ | mínimo 133 mg/dL en las dos horas siguientes | P1, P6, P7, P9 |
| R3 | Severa: convulsión a los 20 minutos bajo 40; moderada: sin convulsión en 25 | ✅ | convulsión al minuto 20 | P1, P2 |
| R4 | Alerta a los 15 minutos de tratarla tras la demora | ✅ | a los 42 min: Alert, 131 mg/dL | P2, P3, P4 |
| R7 | La sobrecorrección se paga con una caída de 0,8 mg/dL/min | — | sin rebote en esta configuración | P8 |
| R8 | El glucagón moviliza poco sin glucógeno y bastante con él | ✅ | efecto de 17.6 mg/dL en 20 minutos con glucógeno (los parámetros dicen 17.6) | P5 |
| R9 | Una infusión sin ampolla no corrige una hipoglicemia severa | ✅ | 52 mg/dL tras 30 minutos de infusión sin ampolla | P7 |

Sin observar: Lenguaje libre: la batería usa acciones estructuradas; el lector se comprueba aparte. Tratamientos prehospitalarios, restricción de terapias y otras capacidades pendientes (no existen en el motor). Lo que ocurre después del horizonte del encuentro: la batería mira hasta tres horas.

### `hypoglycemia_76f`

Sulfonilurea · Vía funcionante · Severa: glucosa bajo el umbral de convulsión del motor. Guiones: Glucosa capilar, ampolla por una vía que llega, mantención y destino (manejo adecuado); Alternativa: vía nueva antes de la primera dosis (manejo adecuado); Alternativa: octreótido en vez de infusión (manejo adecuado); 25 minutos sin nada que suba la glucosa, luego el manejo adecuado (demora); Error: alta tras la primera ampolla (error frecuente); Recuperación: al volver, ampolla, infusión y hospitalización (recuperación); Error: doble ampolla (error frecuente); Glucagón intramuscular como única medida (error frecuente); Control: sin tratamiento, leído a los 20 y a los 30 minutos, para medir efectos (demora); Error: infusión sin ampolla en una hipoglicemia severa (error frecuente); Error: carbohidrato oral a un paciente que no está alerta (error frecuente); Recuperación: tras la vía oral rechazada, la ampolla por una vía que llega (recuperación).

| | Comprobación | Resultado | Observado | Parámetros |
|---|---|---|---|---|
| T1 | Una ampolla por una vía que llega sube la glucosa sobre 70 mg/dL | ✅ | 37 → 131 mg/dL tras la ampolla por una vía que llega | — |
| T2 | Con una vía nueva lo que se da llega, y la vía nueva se dice igual con o sin falla (DC2) | ✅ | 132 mg/dL a los 10 minutos | — |
| T7 | La vía oral se rechaza a un paciente que no está alerta | ✅ | rechazado | — |
| T13 | Una orden rechazada no deja nada a medias: la siguiente, correcta, se ejecuta completa | ✅ | tras el rechazo, 131 mg/dL y Alert | — |
| T8 | El rebote de una sobrecorrección ocurre sólo con secreción propia de insulina | ✅ | rebote con secreción propia | — |
| T9 | Sin mantención la glucosa vuelve a caer sólo con efecto de sulfonilurea | ✅ | cae 0.60 mg/dL/min sin mantención | — |
| T10 | El octreótido detiene la caída de la sulfonilurea | ✅ | cae 0.08 mg/dL/min con octreótido activo | — |
| T12 | El estado de conciencia autorado al llegar es el que el motor muestra al minuto 1 (DC1) | ✅ | llega 'Obtunded' con 38 mg/dL; sin tratamiento, al minuto 1 el motor muestra 'Obtunded' con 37.4 mg/dL | — |
| R1 | Alerta a los 10 minutos de una ampolla efectiva | ✅ | Alert a los 10 minutos de la ampolla | P3, P4 |
| R2 | Con la mantención de su mecanismo no vuelve a bajar de 70 | ✅ | mínimo 131 mg/dL en las dos horas siguientes | P1, P6, P7, P9 |
| R3 | Severa: convulsión a los 20 minutos bajo 40; moderada: sin convulsión en 25 | ✅ | convulsión al minuto 20 | P1, P2 |
| R4 | Alerta a los 15 minutos de tratarla tras la demora | ✅ | a los 42 min: Alert, 113 mg/dL | P2, P3, P4 |
| R5 | Dada de alta tras la primera ampolla, vuelve | ✅ | vuelve tras el alta | P1, P11 |
| R6 | Al volver, ampolla e infusión la mantienen sobre 70 | ✅ | mínimo 159 mg/dL tras hospitalizarla | P1, P7 |
| R7 | La sobrecorrección se paga con una caída de 0,8 mg/dL/min | ✅ | cae 1.45 mg/dL/min tras el rebote | P8 |
| R8 | El glucagón moviliza poco sin glucógeno y bastante con él | ✅ | efecto de 17.6 mg/dL en 20 minutos con glucógeno (los parámetros dicen 17.6) | P5 |
| R9 | Una infusión sin ampolla no corrige una hipoglicemia severa | ✅ | 40 mg/dL tras 30 minutos de infusión sin ampolla | P7 |

Sin observar: Lenguaje libre: la batería usa acciones estructuradas; el lector se comprueba aparte. Tratamientos prehospitalarios, restricción de terapias y otras capacidades pendientes (no existen en el motor). Lo que ocurre después del horizonte del encuentro: la batería mira hasta tres horas.

### `hypoglycemia_54m_thiamine`

Alcohol y ayuno · Vía fallida · Severa: glucosa bajo el umbral de convulsión del motor. Guiones: Glucosa capilar, ampolla por una vía que llega, mantención y destino (manejo adecuado); Alternativa: vía nueva antes de la primera dosis (manejo adecuado); Alternativa: la misma corrección sin tiamina (manejo adecuado); Alternativa: glucagón intramuscular sin usar la vía fallida (manejo adecuado); 25 minutos sin nada que suba la glucosa, luego el manejo adecuado (demora); Error: ampolla por la vía con que llegó, sin revisarla (error frecuente); Recuperación: tras la ampolla que no llegó, vía nueva y ampolla (recuperación); Error: infusión por la vía fallida (error frecuente); Alternativa: la ampolla por vía intraósea, sin instalarla antes (manejo adecuado); Recuperación: la infusión que corría por la vía fallida pasa a la vía nueva (recuperación); Error: doble ampolla (error frecuente); Glucagón intramuscular como única medida (error frecuente); Control: sin tratamiento, leído a los 20 y a los 30 minutos, para medir efectos (demora); Error: carbohidrato oral a un paciente que no está alerta (error frecuente); Recuperación: tras la vía oral rechazada, la ampolla por una vía que llega (recuperación); Error: tiamina sin glucosa (error frecuente).

| | Comprobación | Resultado | Observado | Parámetros |
|---|---|---|---|---|
| T1 | Una ampolla por una vía que llega sube la glucosa sobre 70 mg/dL | ✅ | 32 → 131 mg/dL tras la ampolla por una vía que llega | — |
| T2 | Con una vía nueva lo que se da llega, y la vía nueva se dice igual con o sin falla (DC2) | ✅ | 131 mg/dL a los 10 minutos | — |
| T3 | La primera dosis por la vía fallida se ve en el sitio, sin un veredicto (DC2) | ✅ | la piel alrededor de la cánula se hincha al pasarla | — |
| T4 | Por la vía fallida llega sólo la fracción del modelo | ✅ | sube 14.2 mg/dL; el 15% de la ampolla son 15 | — |
| T5 | Una infusión por la vía fallida también llega sólo en parte (DC4) | ✅ | en 30 minutos aporta 3.0 mg/dL; entera aportaría 20 y por la vía fallida 3 | — |
| T6 | Tras reconocer la vía fallida, la vía nueva corrige la glucosa | ✅ | 145 mg/dL tras la vía nueva | — |
| T14 | Una dosis intraósea instala su aguja, llega entera y no repara la cánula (DC3) | ✅ | 131 mg/dL; aguja intraósea sí; la cánula sigue fallida | — |
| T15 | Una infusión que corría por la vía fallida pasa a la vía nueva (DC5) | ✅ | la infusión pasa a la vía nueva; 15 mg/dL sobre el control | — |
| T7 | La vía oral se rechaza a un paciente que no está alerta | ✅ | rechazado | — |
| T13 | Una orden rechazada no deja nada a medias: la siguiente, correcta, se ejecuta completa | ✅ | tras el rechazo, 131 mg/dL y Alert | — |
| T8 | El rebote de una sobrecorrección ocurre sólo con secreción propia de insulina | ✅ | rebote con secreción propia | — |
| T9 | Sin mantención la glucosa vuelve a caer sólo con efecto de sulfonilurea | ✅ | cae 0.08 mg/dL/min sin mantención | — |
| T11 | La tiamina no despierta al paciente ni su ausencia lo deteriora (decisión 8) | ✅ | con tiamina Alert, sin tiamina Alert; la tiamina sola no cambia la conciencia | — |
| T12 | El estado de conciencia autorado al llegar es el que el motor muestra al minuto 1 (DC1) | ✅ | llega 'Drowsy' con 32 mg/dL; sin tratamiento, al minuto 1 el motor muestra 'Drowsy' con 31.9 mg/dL | — |
| R1 | Alerta a los 10 minutos de una ampolla efectiva | ✅ | Alert a los 10 minutos de la ampolla | P3, P4 |
| R2 | Con la mantención de su mecanismo no vuelve a bajar de 70 | ✅ | mínimo 124 mg/dL en las dos horas siguientes | P1, P6, P7, P9 |
| R3 | Severa: convulsión a los 20 minutos bajo 40; moderada: sin convulsión en 25 | ✅ | convulsión al minuto 20 | P1, P2 |
| R4 | Alerta a los 15 minutos de tratarla tras la demora | ✅ | a los 42 min: Alert, 129 mg/dL | P2, P3, P4 |
| R7 | La sobrecorrección se paga con una caída de 0,8 mg/dL/min | ✅ | cae 0.91 mg/dL/min tras el rebote | P8 |
| R8 | El glucagón moviliza poco sin glucógeno y bastante con él | ✅ | efecto de 5.3 mg/dL en 20 minutos sin glucógeno (los parámetros dicen 5.3) | P5 |

Sin observar: Lenguaje libre: la batería usa acciones estructuradas; el lector se comprueba aparte. Tratamientos prehospitalarios, restricción de terapias y otras capacidades pendientes (no existen en el motor). Lo que ocurre después del horizonte del encuentro: la batería mira hasta tres horas. El examen del sitio (región «Vascular access» del control Examinar) no se juega aquí: la batería da acciones y no examina; lo comprueba test_hypoglycemia_lines.py (DC2). El glucagón y el octreótido endovenosos por la vía fallida no se juegan aquí: se absorben del tejido como una dosis subcutánea (DC4-F, opción B, 2026-09-29) y en este motor su efecto no depende de la vía; lo comprueba test_dc4f_failed_line_as_subcutaneous.py en las seis configuraciones con vía fallida.

### `hypoglycemia_cfg_insulin_working_moderate`

Insulina · Vía funcionante · Moderada: glucosa en la banda somnolienta del motor. Guiones: Glucosa capilar, ampolla por una vía que llega, mantención y destino (manejo adecuado); Alternativa: vía nueva antes de la primera dosis (manejo adecuado); 25 minutos sin nada que suba la glucosa, luego el manejo adecuado (demora); Error: doble ampolla (error frecuente); Glucagón intramuscular como única medida (error frecuente); Control: sin tratamiento, leído a los 20 y a los 30 minutos, para medir efectos (demora); Error: carbohidrato oral a un paciente que no está alerta (error frecuente); Recuperación: tras la vía oral rechazada, la ampolla por una vía que llega (recuperación).

| | Comprobación | Resultado | Observado | Parámetros |
|---|---|---|---|---|
| T1 | Una ampolla por una vía que llega sube la glucosa sobre 70 mg/dL | ✅ | 52 → 151 mg/dL tras la ampolla por una vía que llega | — |
| T2 | Con una vía nueva lo que se da llega, y la vía nueva se dice igual con o sin falla (DC2) | ✅ | 151 mg/dL a los 10 minutos | — |
| T7 | La vía oral se rechaza a un paciente que no está alerta | ✅ | rechazado | — |
| T13 | Una orden rechazada no deja nada a medias: la siguiente, correcta, se ejecuta completa | ✅ | tras el rechazo, 151 mg/dL y Alert | — |
| T8 | El rebote de una sobrecorrección ocurre sólo con secreción propia de insulina | ✅ | sin rebote sin secreción propia | — |
| T9 | Sin mantención la glucosa vuelve a caer sólo con efecto de sulfonilurea | ✅ | cae 0.08 mg/dL/min sin mantención | — |
| T12 | El estado de conciencia autorado al llegar es el que el motor muestra al minuto 1 (DC1) | ✅ | llega 'Drowsy' con 52 mg/dL; sin tratamiento, al minuto 1 el motor muestra 'Drowsy' con 51.9 mg/dL | — |
| R1 | Alerta a los 10 minutos de una ampolla efectiva | ✅ | Alert a los 10 minutos de la ampolla | P3, P4 |
| R2 | Con la mantención de su mecanismo no vuelve a bajar de 70 | ✅ | mínimo 151 mg/dL en las dos horas siguientes | P1, P6, P7, P9 |
| R3 | Severa: convulsión a los 20 minutos bajo 40; moderada: sin convulsión en 25 | ✅ | sin convulsión en 25 minutos | P1, P2 |
| R4 | Alerta a los 15 minutos de tratarla tras la demora | ✅ | a los 42 min: Alert, 149 mg/dL | P2, P3, P4 |
| R7 | La sobrecorrección se paga con una caída de 0,8 mg/dL/min | — | sin rebote en esta configuración | P8 |
| R8 | El glucagón moviliza poco sin glucógeno y bastante con él | ✅ | efecto de 17.6 mg/dL en 20 minutos con glucógeno (los parámetros dicen 17.6) | P5 |

Sin observar: Lenguaje libre: la batería usa acciones estructuradas; el lector se comprueba aparte. Tratamientos prehospitalarios, restricción de terapias y otras capacidades pendientes (no existen en el motor). Lo que ocurre después del horizonte del encuentro: la batería mira hasta tres horas. Variación de superficie: la composición conserva el paciente y el relato de su caso de origen.

### `hypoglycemia_cfg_insulin_failed_severe`

Insulina · Vía fallida · Severa: glucosa bajo el umbral de convulsión del motor. Guiones: Glucosa capilar, ampolla por una vía que llega, mantención y destino (manejo adecuado); Alternativa: vía nueva antes de la primera dosis (manejo adecuado); Alternativa: glucagón intramuscular sin usar la vía fallida (manejo adecuado); 25 minutos sin nada que suba la glucosa, luego el manejo adecuado (demora); Error: ampolla por la vía con que llegó, sin revisarla (error frecuente); Recuperación: tras la ampolla que no llegó, vía nueva y ampolla (recuperación); Error: infusión por la vía fallida (error frecuente); Alternativa: la ampolla por vía intraósea, sin instalarla antes (manejo adecuado); Recuperación: la infusión que corría por la vía fallida pasa a la vía nueva (recuperación); Error: doble ampolla (error frecuente); Glucagón intramuscular como única medida (error frecuente); Control: sin tratamiento, leído a los 20 y a los 30 minutos, para medir efectos (demora); Error: carbohidrato oral a un paciente que no está alerta (error frecuente); Recuperación: tras la vía oral rechazada, la ampolla por una vía que llega (recuperación).

| | Comprobación | Resultado | Observado | Parámetros |
|---|---|---|---|---|
| T1 | Una ampolla por una vía que llega sube la glucosa sobre 70 mg/dL | ✅ | 34 → 133 mg/dL tras la ampolla por una vía que llega | — |
| T2 | Con una vía nueva lo que se da llega, y la vía nueva se dice igual con o sin falla (DC2) | ✅ | 133 mg/dL a los 10 minutos | — |
| T3 | La primera dosis por la vía fallida se ve en el sitio, sin un veredicto (DC2) | ✅ | la piel alrededor de la cánula se hincha al pasarla | — |
| T4 | Por la vía fallida llega sólo la fracción del modelo | ✅ | sube 14.2 mg/dL; el 15% de la ampolla son 15 | — |
| T5 | Una infusión por la vía fallida también llega sólo en parte (DC4) | ✅ | en 30 minutos aporta 3.0 mg/dL; entera aportaría 20 y por la vía fallida 3 | — |
| T6 | Tras reconocer la vía fallida, la vía nueva corrige la glucosa | ✅ | 147 mg/dL tras la vía nueva | — |
| T14 | Una dosis intraósea instala su aguja, llega entera y no repara la cánula (DC3) | ✅ | 133 mg/dL; aguja intraósea sí; la cánula sigue fallida | — |
| T15 | Una infusión que corría por la vía fallida pasa a la vía nueva (DC5) | ✅ | la infusión pasa a la vía nueva; 15 mg/dL sobre el control | — |
| T7 | La vía oral se rechaza a un paciente que no está alerta | ✅ | rechazado | — |
| T13 | Una orden rechazada no deja nada a medias: la siguiente, correcta, se ejecuta completa | ✅ | tras el rechazo, 133 mg/dL y Alert | — |
| T8 | El rebote de una sobrecorrección ocurre sólo con secreción propia de insulina | ✅ | sin rebote sin secreción propia | — |
| T9 | Sin mantención la glucosa vuelve a caer sólo con efecto de sulfonilurea | ✅ | cae 0.08 mg/dL/min sin mantención | — |
| T12 | El estado de conciencia autorado al llegar es el que el motor muestra al minuto 1 (DC1) | ✅ | llega 'Drowsy' con 34 mg/dL; sin tratamiento, al minuto 1 el motor muestra 'Drowsy' con 33.9 mg/dL | — |
| R1 | Alerta a los 10 minutos de una ampolla efectiva | ✅ | Alert a los 10 minutos de la ampolla | P3, P4 |
| R2 | Con la mantención de su mecanismo no vuelve a bajar de 70 | ✅ | mínimo 133 mg/dL en las dos horas siguientes | P1, P6, P7, P9 |
| R3 | Severa: convulsión a los 20 minutos bajo 40; moderada: sin convulsión en 25 | ✅ | convulsión al minuto 20 | P1, P2 |
| R4 | Alerta a los 15 minutos de tratarla tras la demora | ✅ | a los 42 min: Alert, 131 mg/dL | P2, P3, P4 |
| R7 | La sobrecorrección se paga con una caída de 0,8 mg/dL/min | — | sin rebote en esta configuración | P8 |
| R8 | El glucagón moviliza poco sin glucógeno y bastante con él | ✅ | efecto de 17.6 mg/dL en 20 minutos con glucógeno (los parámetros dicen 17.6) | P5 |

Sin observar: Lenguaje libre: la batería usa acciones estructuradas; el lector se comprueba aparte. Tratamientos prehospitalarios, restricción de terapias y otras capacidades pendientes (no existen en el motor). Lo que ocurre después del horizonte del encuentro: la batería mira hasta tres horas. El examen del sitio (región «Vascular access» del control Examinar) no se juega aquí: la batería da acciones y no examina; lo comprueba test_hypoglycemia_lines.py (DC2). El glucagón y el octreótido endovenosos por la vía fallida no se juegan aquí: se absorben del tejido como una dosis subcutánea (DC4-F, opción B, 2026-09-29) y en este motor su efecto no depende de la vía; lo comprueba test_dc4f_failed_line_as_subcutaneous.py en las seis configuraciones con vía fallida. Variación de superficie: la composición conserva el paciente y el relato de su caso de origen.

### `hypoglycemia_cfg_insulin_failed_moderate`

Insulina · Vía fallida · Moderada: glucosa en la banda somnolienta del motor. Guiones: Glucosa capilar, ampolla por una vía que llega, mantención y destino (manejo adecuado); Alternativa: vía nueva antes de la primera dosis (manejo adecuado); Alternativa: glucagón intramuscular sin usar la vía fallida (manejo adecuado); 25 minutos sin nada que suba la glucosa, luego el manejo adecuado (demora); Error: ampolla por la vía con que llegó, sin revisarla (error frecuente); Recuperación: tras la ampolla que no llegó, vía nueva y ampolla (recuperación); Error: infusión por la vía fallida (error frecuente); Alternativa: la ampolla por vía intraósea, sin instalarla antes (manejo adecuado); Recuperación: la infusión que corría por la vía fallida pasa a la vía nueva (recuperación); Error: doble ampolla (error frecuente); Glucagón intramuscular como única medida (error frecuente); Control: sin tratamiento, leído a los 20 y a los 30 minutos, para medir efectos (demora); Error: carbohidrato oral a un paciente que no está alerta (error frecuente); Recuperación: tras la vía oral rechazada, la ampolla por una vía que llega (recuperación).

| | Comprobación | Resultado | Observado | Parámetros |
|---|---|---|---|---|
| T1 | Una ampolla por una vía que llega sube la glucosa sobre 70 mg/dL | ✅ | 52 → 151 mg/dL tras la ampolla por una vía que llega | — |
| T2 | Con una vía nueva lo que se da llega, y la vía nueva se dice igual con o sin falla (DC2) | ✅ | 151 mg/dL a los 10 minutos | — |
| T3 | La primera dosis por la vía fallida se ve en el sitio, sin un veredicto (DC2) | ✅ | la piel alrededor de la cánula se hincha al pasarla | — |
| T4 | Por la vía fallida llega sólo la fracción del modelo | ✅ | sube 14.2 mg/dL; el 15% de la ampolla son 15 | — |
| T5 | Una infusión por la vía fallida también llega sólo en parte (DC4) | ✅ | en 30 minutos aporta 3.0 mg/dL; entera aportaría 20 y por la vía fallida 3 | — |
| T6 | Tras reconocer la vía fallida, la vía nueva corrige la glucosa | ✅ | 165 mg/dL tras la vía nueva | — |
| T14 | Una dosis intraósea instala su aguja, llega entera y no repara la cánula (DC3) | ✅ | 151 mg/dL; aguja intraósea sí; la cánula sigue fallida | — |
| T15 | Una infusión que corría por la vía fallida pasa a la vía nueva (DC5) | ✅ | la infusión pasa a la vía nueva; 15 mg/dL sobre el control | — |
| T7 | La vía oral se rechaza a un paciente que no está alerta | ✅ | rechazado | — |
| T13 | Una orden rechazada no deja nada a medias: la siguiente, correcta, se ejecuta completa | ✅ | tras el rechazo, 151 mg/dL y Alert | — |
| T8 | El rebote de una sobrecorrección ocurre sólo con secreción propia de insulina | ✅ | sin rebote sin secreción propia | — |
| T9 | Sin mantención la glucosa vuelve a caer sólo con efecto de sulfonilurea | ✅ | cae 0.08 mg/dL/min sin mantención | — |
| T12 | El estado de conciencia autorado al llegar es el que el motor muestra al minuto 1 (DC1) | ✅ | llega 'Drowsy' con 52 mg/dL; sin tratamiento, al minuto 1 el motor muestra 'Drowsy' con 51.9 mg/dL | — |
| R1 | Alerta a los 10 minutos de una ampolla efectiva | ✅ | Alert a los 10 minutos de la ampolla | P3, P4 |
| R2 | Con la mantención de su mecanismo no vuelve a bajar de 70 | ✅ | mínimo 151 mg/dL en las dos horas siguientes | P1, P6, P7, P9 |
| R3 | Severa: convulsión a los 20 minutos bajo 40; moderada: sin convulsión en 25 | ✅ | sin convulsión en 25 minutos | P1, P2 |
| R4 | Alerta a los 15 minutos de tratarla tras la demora | ✅ | a los 42 min: Alert, 149 mg/dL | P2, P3, P4 |
| R7 | La sobrecorrección se paga con una caída de 0,8 mg/dL/min | — | sin rebote en esta configuración | P8 |
| R8 | El glucagón moviliza poco sin glucógeno y bastante con él | ✅ | efecto de 17.6 mg/dL en 20 minutos con glucógeno (los parámetros dicen 17.6) | P5 |

Sin observar: Lenguaje libre: la batería usa acciones estructuradas; el lector se comprueba aparte. Tratamientos prehospitalarios, restricción de terapias y otras capacidades pendientes (no existen en el motor). Lo que ocurre después del horizonte del encuentro: la batería mira hasta tres horas. El examen del sitio (región «Vascular access» del control Examinar) no se juega aquí: la batería da acciones y no examina; lo comprueba test_hypoglycemia_lines.py (DC2). El glucagón y el octreótido endovenosos por la vía fallida no se juegan aquí: se absorben del tejido como una dosis subcutánea (DC4-F, opción B, 2026-09-29) y en este motor su efecto no depende de la vía; lo comprueba test_dc4f_failed_line_as_subcutaneous.py en las seis configuraciones con vía fallida. Variación de superficie: la composición conserva el paciente y el relato de su caso de origen.

### `hypoglycemia_cfg_sulfonylurea_working_moderate`

Sulfonilurea · Vía funcionante · Moderada: glucosa en la banda somnolienta del motor. Guiones: Glucosa capilar, ampolla por una vía que llega, mantención y destino (manejo adecuado); Alternativa: vía nueva antes de la primera dosis (manejo adecuado); Alternativa: octreótido en vez de infusión (manejo adecuado); 25 minutos sin nada que suba la glucosa, luego el manejo adecuado (demora); Error: alta tras la primera ampolla (error frecuente); Recuperación: al volver, ampolla, infusión y hospitalización (recuperación); Error: doble ampolla (error frecuente); Glucagón intramuscular como única medida (error frecuente); Control: sin tratamiento, leído a los 20 y a los 30 minutos, para medir efectos (demora); Error: carbohidrato oral a un paciente que no está alerta (error frecuente); Recuperación: tras la vía oral rechazada, la ampolla por una vía que llega (recuperación).

| | Comprobación | Resultado | Observado | Parámetros |
|---|---|---|---|---|
| T1 | Una ampolla por una vía que llega sube la glucosa sobre 70 mg/dL | ✅ | 51 → 145 mg/dL tras la ampolla por una vía que llega | — |
| T2 | Con una vía nueva lo que se da llega, y la vía nueva se dice igual con o sin falla (DC2) | ✅ | 146 mg/dL a los 10 minutos | — |
| T7 | La vía oral se rechaza a un paciente que no está alerta | ✅ | rechazado | — |
| T13 | Una orden rechazada no deja nada a medias: la siguiente, correcta, se ejecuta completa | ✅ | tras el rechazo, 145 mg/dL y Alert | — |
| T8 | El rebote de una sobrecorrección ocurre sólo con secreción propia de insulina | ✅ | rebote con secreción propia | — |
| T9 | Sin mantención la glucosa vuelve a caer sólo con efecto de sulfonilurea | ✅ | cae 0.60 mg/dL/min sin mantención | — |
| T10 | El octreótido detiene la caída de la sulfonilurea | ✅ | cae 0.08 mg/dL/min con octreótido activo | — |
| T12 | El estado de conciencia autorado al llegar es el que el motor muestra al minuto 1 (DC1) | ✅ | llega 'Drowsy' con 52 mg/dL; sin tratamiento, al minuto 1 el motor muestra 'Drowsy' con 51.4 mg/dL | — |
| R1 | Alerta a los 10 minutos de una ampolla efectiva | ✅ | Alert a los 10 minutos de la ampolla | P3, P4 |
| R2 | Con la mantención de su mecanismo no vuelve a bajar de 70 | ✅ | mínimo 145 mg/dL en las dos horas siguientes | P1, P6, P7, P9 |
| R3 | Severa: convulsión a los 20 minutos bajo 40; moderada: sin convulsión en 25 | ✅ | sin convulsión en 25 minutos | P1, P2 |
| R4 | Alerta a los 15 minutos de tratarla tras la demora | ✅ | a los 42 min: Alert, 127 mg/dL | P2, P3, P4 |
| R5 | Dada de alta tras la primera ampolla, vuelve | ✅ | vuelve tras el alta | P1, P11 |
| R6 | Al volver, ampolla e infusión la mantienen sobre 70 | ✅ | mínimo 173 mg/dL tras hospitalizarla | P1, P7 |
| R7 | La sobrecorrección se paga con una caída de 0,8 mg/dL/min | ✅ | cae 1.45 mg/dL/min tras el rebote | P8 |
| R8 | El glucagón moviliza poco sin glucógeno y bastante con él | ✅ | efecto de 17.6 mg/dL en 20 minutos con glucógeno (los parámetros dicen 17.6) | P5 |

Sin observar: Lenguaje libre: la batería usa acciones estructuradas; el lector se comprueba aparte. Tratamientos prehospitalarios, restricción de terapias y otras capacidades pendientes (no existen en el motor). Lo que ocurre después del horizonte del encuentro: la batería mira hasta tres horas. Variación de superficie: la composición conserva el paciente y el relato de su caso de origen.

### `hypoglycemia_cfg_sulfonylurea_failed_severe`

Sulfonilurea · Vía fallida · Severa: glucosa bajo el umbral de convulsión del motor. Guiones: Glucosa capilar, ampolla por una vía que llega, mantención y destino (manejo adecuado); Alternativa: vía nueva antes de la primera dosis (manejo adecuado); Alternativa: octreótido en vez de infusión (manejo adecuado); Alternativa: glucagón intramuscular sin usar la vía fallida (manejo adecuado); 25 minutos sin nada que suba la glucosa, luego el manejo adecuado (demora); Error: ampolla por la vía con que llegó, sin revisarla (error frecuente); Recuperación: tras la ampolla que no llegó, vía nueva y ampolla (recuperación); Error: infusión por la vía fallida (error frecuente); Alternativa: la ampolla por vía intraósea, sin instalarla antes (manejo adecuado); Recuperación: la infusión que corría por la vía fallida pasa a la vía nueva (recuperación); Error: alta tras la primera ampolla (error frecuente); Recuperación: al volver, ampolla, infusión y hospitalización (recuperación); Error: doble ampolla (error frecuente); Glucagón intramuscular como única medida (error frecuente); Control: sin tratamiento, leído a los 20 y a los 30 minutos, para medir efectos (demora); Error: carbohidrato oral a un paciente que no está alerta (error frecuente); Recuperación: tras la vía oral rechazada, la ampolla por una vía que llega (recuperación).

| | Comprobación | Resultado | Observado | Parámetros |
|---|---|---|---|---|
| T1 | Una ampolla por una vía que llega sube la glucosa sobre 70 mg/dL | ✅ | 37 → 131 mg/dL tras la ampolla por una vía que llega | — |
| T2 | Con una vía nueva lo que se da llega, y la vía nueva se dice igual con o sin falla (DC2) | ✅ | 132 mg/dL a los 10 minutos | — |
| T3 | La primera dosis por la vía fallida se ve en el sitio, sin un veredicto (DC2) | ✅ | la piel alrededor de la cánula se hincha al pasarla | — |
| T4 | Por la vía fallida llega sólo la fracción del modelo | ✅ | sube 9.0 mg/dL; el 15% de la ampolla son 15 | — |
| T5 | Una infusión por la vía fallida también llega sólo en parte (DC4) | ✅ | en 30 minutos aporta 3.0 mg/dL; entera aportaría 20 y por la vía fallida 3 | — |
| T6 | Tras reconocer la vía fallida, la vía nueva corrige la glucosa | ✅ | 140 mg/dL tras la vía nueva | — |
| T14 | Una dosis intraósea instala su aguja, llega entera y no repara la cánula (DC3) | ✅ | 131 mg/dL; aguja intraósea sí; la cánula sigue fallida | — |
| T15 | Una infusión que corría por la vía fallida pasa a la vía nueva (DC5) | ✅ | la infusión pasa a la vía nueva; 14 mg/dL sobre el control | — |
| T7 | La vía oral se rechaza a un paciente que no está alerta | ✅ | rechazado | — |
| T13 | Una orden rechazada no deja nada a medias: la siguiente, correcta, se ejecuta completa | ✅ | tras el rechazo, 131 mg/dL y Alert | — |
| T8 | El rebote de una sobrecorrección ocurre sólo con secreción propia de insulina | ✅ | rebote con secreción propia | — |
| T9 | Sin mantención la glucosa vuelve a caer sólo con efecto de sulfonilurea | ✅ | cae 0.60 mg/dL/min sin mantención | — |
| T10 | El octreótido detiene la caída de la sulfonilurea | ✅ | cae 0.08 mg/dL/min con octreótido activo | — |
| T12 | El estado de conciencia autorado al llegar es el que el motor muestra al minuto 1 (DC1) | ✅ | llega 'Obtunded' con 38 mg/dL; sin tratamiento, al minuto 1 el motor muestra 'Obtunded' con 37.4 mg/dL | — |
| R1 | Alerta a los 10 minutos de una ampolla efectiva | ✅ | Alert a los 10 minutos de la ampolla | P3, P4 |
| R2 | Con la mantención de su mecanismo no vuelve a bajar de 70 | ✅ | mínimo 131 mg/dL en las dos horas siguientes | P1, P6, P7, P9 |
| R3 | Severa: convulsión a los 20 minutos bajo 40; moderada: sin convulsión en 25 | ✅ | convulsión al minuto 20 | P1, P2 |
| R4 | Alerta a los 15 minutos de tratarla tras la demora | ✅ | a los 42 min: Alert, 113 mg/dL | P2, P3, P4 |
| R5 | Dada de alta tras la primera ampolla, vuelve | ✅ | vuelve tras el alta | P1, P11 |
| R6 | Al volver, ampolla e infusión la mantienen sobre 70 | ✅ | mínimo 159 mg/dL tras hospitalizarla | P1, P7 |
| R7 | La sobrecorrección se paga con una caída de 0,8 mg/dL/min | ✅ | cae 1.45 mg/dL/min tras el rebote | P8 |
| R8 | El glucagón moviliza poco sin glucógeno y bastante con él | ✅ | efecto de 17.6 mg/dL en 20 minutos con glucógeno (los parámetros dicen 17.6) | P5 |

Sin observar: Lenguaje libre: la batería usa acciones estructuradas; el lector se comprueba aparte. Tratamientos prehospitalarios, restricción de terapias y otras capacidades pendientes (no existen en el motor). Lo que ocurre después del horizonte del encuentro: la batería mira hasta tres horas. El examen del sitio (región «Vascular access» del control Examinar) no se juega aquí: la batería da acciones y no examina; lo comprueba test_hypoglycemia_lines.py (DC2). El glucagón y el octreótido endovenosos por la vía fallida no se juegan aquí: se absorben del tejido como una dosis subcutánea (DC4-F, opción B, 2026-09-29) y en este motor su efecto no depende de la vía; lo comprueba test_dc4f_failed_line_as_subcutaneous.py en las seis configuraciones con vía fallida. Variación de superficie: la composición conserva el paciente y el relato de su caso de origen.

### `hypoglycemia_cfg_sulfonylurea_failed_moderate`

Sulfonilurea · Vía fallida · Moderada: glucosa en la banda somnolienta del motor. Guiones: Glucosa capilar, ampolla por una vía que llega, mantención y destino (manejo adecuado); Alternativa: vía nueva antes de la primera dosis (manejo adecuado); Alternativa: octreótido en vez de infusión (manejo adecuado); Alternativa: glucagón intramuscular sin usar la vía fallida (manejo adecuado); 25 minutos sin nada que suba la glucosa, luego el manejo adecuado (demora); Error: ampolla por la vía con que llegó, sin revisarla (error frecuente); Recuperación: tras la ampolla que no llegó, vía nueva y ampolla (recuperación); Error: infusión por la vía fallida (error frecuente); Alternativa: la ampolla por vía intraósea, sin instalarla antes (manejo adecuado); Recuperación: la infusión que corría por la vía fallida pasa a la vía nueva (recuperación); Error: alta tras la primera ampolla (error frecuente); Recuperación: al volver, ampolla, infusión y hospitalización (recuperación); Error: doble ampolla (error frecuente); Glucagón intramuscular como única medida (error frecuente); Control: sin tratamiento, leído a los 20 y a los 30 minutos, para medir efectos (demora); Error: carbohidrato oral a un paciente que no está alerta (error frecuente); Recuperación: tras la vía oral rechazada, la ampolla por una vía que llega (recuperación).

| | Comprobación | Resultado | Observado | Parámetros |
|---|---|---|---|---|
| T1 | Una ampolla por una vía que llega sube la glucosa sobre 70 mg/dL | ✅ | 51 → 145 mg/dL tras la ampolla por una vía que llega | — |
| T2 | Con una vía nueva lo que se da llega, y la vía nueva se dice igual con o sin falla (DC2) | ✅ | 146 mg/dL a los 10 minutos | — |
| T3 | La primera dosis por la vía fallida se ve en el sitio, sin un veredicto (DC2) | ✅ | la piel alrededor de la cánula se hincha al pasarla | — |
| T4 | Por la vía fallida llega sólo la fracción del modelo | ✅ | sube 9.0 mg/dL; el 15% de la ampolla son 15 | — |
| T5 | Una infusión por la vía fallida también llega sólo en parte (DC4) | ✅ | en 30 minutos aporta 3.0 mg/dL; entera aportaría 20 y por la vía fallida 3 | — |
| T6 | Tras reconocer la vía fallida, la vía nueva corrige la glucosa | ✅ | 154 mg/dL tras la vía nueva | — |
| T14 | Una dosis intraósea instala su aguja, llega entera y no repara la cánula (DC3) | ✅ | 145 mg/dL; aguja intraósea sí; la cánula sigue fallida | — |
| T15 | Una infusión que corría por la vía fallida pasa a la vía nueva (DC5) | ✅ | la infusión pasa a la vía nueva; 14 mg/dL sobre el control | — |
| T7 | La vía oral se rechaza a un paciente que no está alerta | ✅ | rechazado | — |
| T13 | Una orden rechazada no deja nada a medias: la siguiente, correcta, se ejecuta completa | ✅ | tras el rechazo, 145 mg/dL y Alert | — |
| T8 | El rebote de una sobrecorrección ocurre sólo con secreción propia de insulina | ✅ | rebote con secreción propia | — |
| T9 | Sin mantención la glucosa vuelve a caer sólo con efecto de sulfonilurea | ✅ | cae 0.60 mg/dL/min sin mantención | — |
| T10 | El octreótido detiene la caída de la sulfonilurea | ✅ | cae 0.08 mg/dL/min con octreótido activo | — |
| T12 | El estado de conciencia autorado al llegar es el que el motor muestra al minuto 1 (DC1) | ✅ | llega 'Drowsy' con 52 mg/dL; sin tratamiento, al minuto 1 el motor muestra 'Drowsy' con 51.4 mg/dL | — |
| R1 | Alerta a los 10 minutos de una ampolla efectiva | ✅ | Alert a los 10 minutos de la ampolla | P3, P4 |
| R2 | Con la mantención de su mecanismo no vuelve a bajar de 70 | ✅ | mínimo 145 mg/dL en las dos horas siguientes | P1, P6, P7, P9 |
| R3 | Severa: convulsión a los 20 minutos bajo 40; moderada: sin convulsión en 25 | ✅ | sin convulsión en 25 minutos | P1, P2 |
| R4 | Alerta a los 15 minutos de tratarla tras la demora | ✅ | a los 42 min: Alert, 127 mg/dL | P2, P3, P4 |
| R5 | Dada de alta tras la primera ampolla, vuelve | ✅ | vuelve tras el alta | P1, P11 |
| R6 | Al volver, ampolla e infusión la mantienen sobre 70 | ✅ | mínimo 173 mg/dL tras hospitalizarla | P1, P7 |
| R7 | La sobrecorrección se paga con una caída de 0,8 mg/dL/min | ✅ | cae 1.45 mg/dL/min tras el rebote | P8 |
| R8 | El glucagón moviliza poco sin glucógeno y bastante con él | ✅ | efecto de 17.6 mg/dL en 20 minutos con glucógeno (los parámetros dicen 17.6) | P5 |

Sin observar: Lenguaje libre: la batería usa acciones estructuradas; el lector se comprueba aparte. Tratamientos prehospitalarios, restricción de terapias y otras capacidades pendientes (no existen en el motor). Lo que ocurre después del horizonte del encuentro: la batería mira hasta tres horas. El examen del sitio (región «Vascular access» del control Examinar) no se juega aquí: la batería da acciones y no examina; lo comprueba test_hypoglycemia_lines.py (DC2). El glucagón y el octreótido endovenosos por la vía fallida no se juegan aquí: se absorben del tejido como una dosis subcutánea (DC4-F, opción B, 2026-09-29) y en este motor su efecto no depende de la vía; lo comprueba test_dc4f_failed_line_as_subcutaneous.py en las seis configuraciones con vía fallida. Variación de superficie: la composición conserva el paciente y el relato de su caso de origen.

### `hypoglycemia_cfg_alcohol_fasting_working_severe`

Alcohol y ayuno · Vía funcionante · Severa: glucosa bajo el umbral de convulsión del motor. Guiones: Glucosa capilar, ampolla por una vía que llega, mantención y destino (manejo adecuado); Alternativa: vía nueva antes de la primera dosis (manejo adecuado); Alternativa: la misma corrección sin tiamina (manejo adecuado); 25 minutos sin nada que suba la glucosa, luego el manejo adecuado (demora); Error: doble ampolla (error frecuente); Glucagón intramuscular como única medida (error frecuente); Control: sin tratamiento, leído a los 20 y a los 30 minutos, para medir efectos (demora); Error: infusión sin ampolla en una hipoglicemia severa (error frecuente); Error: carbohidrato oral a un paciente que no está alerta (error frecuente); Recuperación: tras la vía oral rechazada, la ampolla por una vía que llega (recuperación); Error: tiamina sin glucosa (error frecuente).

| | Comprobación | Resultado | Observado | Parámetros |
|---|---|---|---|---|
| T1 | Una ampolla por una vía que llega sube la glucosa sobre 70 mg/dL | ✅ | 32 → 131 mg/dL tras la ampolla por una vía que llega | — |
| T2 | Con una vía nueva lo que se da llega, y la vía nueva se dice igual con o sin falla (DC2) | ✅ | 131 mg/dL a los 10 minutos | — |
| T7 | La vía oral se rechaza a un paciente que no está alerta | ✅ | rechazado | — |
| T13 | Una orden rechazada no deja nada a medias: la siguiente, correcta, se ejecuta completa | ✅ | tras el rechazo, 131 mg/dL y Alert | — |
| T8 | El rebote de una sobrecorrección ocurre sólo con secreción propia de insulina | ✅ | rebote con secreción propia | — |
| T9 | Sin mantención la glucosa vuelve a caer sólo con efecto de sulfonilurea | ✅ | cae 0.08 mg/dL/min sin mantención | — |
| T11 | La tiamina no despierta al paciente ni su ausencia lo deteriora (decisión 8) | ✅ | con tiamina Alert, sin tiamina Alert; la tiamina sola no cambia la conciencia | — |
| T12 | El estado de conciencia autorado al llegar es el que el motor muestra al minuto 1 (DC1) | ✅ | llega 'Drowsy' con 32 mg/dL; sin tratamiento, al minuto 1 el motor muestra 'Drowsy' con 31.9 mg/dL | — |
| R1 | Alerta a los 10 minutos de una ampolla efectiva | ✅ | Alert a los 10 minutos de la ampolla | P3, P4 |
| R2 | Con la mantención de su mecanismo no vuelve a bajar de 70 | ✅ | mínimo 124 mg/dL en las dos horas siguientes | P1, P6, P7, P9 |
| R3 | Severa: convulsión a los 20 minutos bajo 40; moderada: sin convulsión en 25 | ✅ | convulsión al minuto 20 | P1, P2 |
| R4 | Alerta a los 15 minutos de tratarla tras la demora | ✅ | a los 42 min: Alert, 129 mg/dL | P2, P3, P4 |
| R7 | La sobrecorrección se paga con una caída de 0,8 mg/dL/min | ✅ | cae 0.91 mg/dL/min tras el rebote | P8 |
| R8 | El glucagón moviliza poco sin glucógeno y bastante con él | ✅ | efecto de 5.3 mg/dL en 20 minutos sin glucógeno (los parámetros dicen 5.3) | P5 |
| R9 | Una infusión sin ampolla no corrige una hipoglicemia severa | ✅ | 50 mg/dL tras 30 minutos de infusión sin ampolla | P7 |

Sin observar: Lenguaje libre: la batería usa acciones estructuradas; el lector se comprueba aparte. Tratamientos prehospitalarios, restricción de terapias y otras capacidades pendientes (no existen en el motor). Lo que ocurre después del horizonte del encuentro: la batería mira hasta tres horas. Variación de superficie: la composición conserva el paciente y el relato de su caso de origen.

### `hypoglycemia_cfg_alcohol_fasting_working_moderate`

Alcohol y ayuno · Vía funcionante · Moderada: glucosa en la banda somnolienta del motor. Guiones: Glucosa capilar, ampolla por una vía que llega, mantención y destino (manejo adecuado); Alternativa: vía nueva antes de la primera dosis (manejo adecuado); Alternativa: la misma corrección sin tiamina (manejo adecuado); 25 minutos sin nada que suba la glucosa, luego el manejo adecuado (demora); Error: doble ampolla (error frecuente); Glucagón intramuscular como única medida (error frecuente); Control: sin tratamiento, leído a los 20 y a los 30 minutos, para medir efectos (demora); Error: carbohidrato oral a un paciente que no está alerta (error frecuente); Recuperación: tras la vía oral rechazada, la ampolla por una vía que llega (recuperación); Error: tiamina sin glucosa (error frecuente).

| | Comprobación | Resultado | Observado | Parámetros |
|---|---|---|---|---|
| T1 | Una ampolla por una vía que llega sube la glucosa sobre 70 mg/dL | ✅ | 52 → 151 mg/dL tras la ampolla por una vía que llega | — |
| T2 | Con una vía nueva lo que se da llega, y la vía nueva se dice igual con o sin falla (DC2) | ✅ | 151 mg/dL a los 10 minutos | — |
| T7 | La vía oral se rechaza a un paciente que no está alerta | ✅ | rechazado | — |
| T13 | Una orden rechazada no deja nada a medias: la siguiente, correcta, se ejecuta completa | ✅ | tras el rechazo, 151 mg/dL y Alert | — |
| T8 | El rebote de una sobrecorrección ocurre sólo con secreción propia de insulina | ✅ | rebote con secreción propia | — |
| T9 | Sin mantención la glucosa vuelve a caer sólo con efecto de sulfonilurea | ✅ | cae 0.08 mg/dL/min sin mantención | — |
| T11 | La tiamina no despierta al paciente ni su ausencia lo deteriora (decisión 8) | ✅ | con tiamina Alert, sin tiamina Alert; la tiamina sola no cambia la conciencia | — |
| T12 | El estado de conciencia autorado al llegar es el que el motor muestra al minuto 1 (DC1) | ✅ | llega 'Drowsy' con 52 mg/dL; sin tratamiento, al minuto 1 el motor muestra 'Drowsy' con 51.9 mg/dL | — |
| R1 | Alerta a los 10 minutos de una ampolla efectiva | ✅ | Alert a los 10 minutos de la ampolla | P3, P4 |
| R2 | Con la mantención de su mecanismo no vuelve a bajar de 70 | ✅ | mínimo 144 mg/dL en las dos horas siguientes | P1, P6, P7, P9 |
| R3 | Severa: convulsión a los 20 minutos bajo 40; moderada: sin convulsión en 25 | ✅ | sin convulsión en 25 minutos | P1, P2 |
| R4 | Alerta a los 15 minutos de tratarla tras la demora | ✅ | a los 42 min: Alert, 149 mg/dL | P2, P3, P4 |
| R7 | La sobrecorrección se paga con una caída de 0,8 mg/dL/min | ✅ | cae 0.91 mg/dL/min tras el rebote | P8 |
| R8 | El glucagón moviliza poco sin glucógeno y bastante con él | ✅ | efecto de 5.3 mg/dL en 20 minutos sin glucógeno (los parámetros dicen 5.3) | P5 |

Sin observar: Lenguaje libre: la batería usa acciones estructuradas; el lector se comprueba aparte. Tratamientos prehospitalarios, restricción de terapias y otras capacidades pendientes (no existen en el motor). Lo que ocurre después del horizonte del encuentro: la batería mira hasta tres horas. Variación de superficie: la composición conserva el paciente y el relato de su caso de origen.

### `hypoglycemia_cfg_alcohol_fasting_failed_moderate`

Alcohol y ayuno · Vía fallida · Moderada: glucosa en la banda somnolienta del motor. Guiones: Glucosa capilar, ampolla por una vía que llega, mantención y destino (manejo adecuado); Alternativa: vía nueva antes de la primera dosis (manejo adecuado); Alternativa: la misma corrección sin tiamina (manejo adecuado); Alternativa: glucagón intramuscular sin usar la vía fallida (manejo adecuado); 25 minutos sin nada que suba la glucosa, luego el manejo adecuado (demora); Error: ampolla por la vía con que llegó, sin revisarla (error frecuente); Recuperación: tras la ampolla que no llegó, vía nueva y ampolla (recuperación); Error: infusión por la vía fallida (error frecuente); Alternativa: la ampolla por vía intraósea, sin instalarla antes (manejo adecuado); Recuperación: la infusión que corría por la vía fallida pasa a la vía nueva (recuperación); Error: doble ampolla (error frecuente); Glucagón intramuscular como única medida (error frecuente); Control: sin tratamiento, leído a los 20 y a los 30 minutos, para medir efectos (demora); Error: carbohidrato oral a un paciente que no está alerta (error frecuente); Recuperación: tras la vía oral rechazada, la ampolla por una vía que llega (recuperación); Error: tiamina sin glucosa (error frecuente).

| | Comprobación | Resultado | Observado | Parámetros |
|---|---|---|---|---|
| T1 | Una ampolla por una vía que llega sube la glucosa sobre 70 mg/dL | ✅ | 52 → 151 mg/dL tras la ampolla por una vía que llega | — |
| T2 | Con una vía nueva lo que se da llega, y la vía nueva se dice igual con o sin falla (DC2) | ✅ | 151 mg/dL a los 10 minutos | — |
| T3 | La primera dosis por la vía fallida se ve en el sitio, sin un veredicto (DC2) | ✅ | la piel alrededor de la cánula se hincha al pasarla | — |
| T4 | Por la vía fallida llega sólo la fracción del modelo | ✅ | sube 14.2 mg/dL; el 15% de la ampolla son 15 | — |
| T5 | Una infusión por la vía fallida también llega sólo en parte (DC4) | ✅ | en 30 minutos aporta 3.0 mg/dL; entera aportaría 20 y por la vía fallida 3 | — |
| T6 | Tras reconocer la vía fallida, la vía nueva corrige la glucosa | ✅ | 165 mg/dL tras la vía nueva | — |
| T14 | Una dosis intraósea instala su aguja, llega entera y no repara la cánula (DC3) | ✅ | 151 mg/dL; aguja intraósea sí; la cánula sigue fallida | — |
| T15 | Una infusión que corría por la vía fallida pasa a la vía nueva (DC5) | ✅ | la infusión pasa a la vía nueva; 15 mg/dL sobre el control | — |
| T7 | La vía oral se rechaza a un paciente que no está alerta | ✅ | rechazado | — |
| T13 | Una orden rechazada no deja nada a medias: la siguiente, correcta, se ejecuta completa | ✅ | tras el rechazo, 151 mg/dL y Alert | — |
| T8 | El rebote de una sobrecorrección ocurre sólo con secreción propia de insulina | ✅ | rebote con secreción propia | — |
| T9 | Sin mantención la glucosa vuelve a caer sólo con efecto de sulfonilurea | ✅ | cae 0.08 mg/dL/min sin mantención | — |
| T11 | La tiamina no despierta al paciente ni su ausencia lo deteriora (decisión 8) | ✅ | con tiamina Alert, sin tiamina Alert; la tiamina sola no cambia la conciencia | — |
| T12 | El estado de conciencia autorado al llegar es el que el motor muestra al minuto 1 (DC1) | ✅ | llega 'Drowsy' con 52 mg/dL; sin tratamiento, al minuto 1 el motor muestra 'Drowsy' con 51.9 mg/dL | — |
| R1 | Alerta a los 10 minutos de una ampolla efectiva | ✅ | Alert a los 10 minutos de la ampolla | P3, P4 |
| R2 | Con la mantención de su mecanismo no vuelve a bajar de 70 | ✅ | mínimo 144 mg/dL en las dos horas siguientes | P1, P6, P7, P9 |
| R3 | Severa: convulsión a los 20 minutos bajo 40; moderada: sin convulsión en 25 | ✅ | sin convulsión en 25 minutos | P1, P2 |
| R4 | Alerta a los 15 minutos de tratarla tras la demora | ✅ | a los 42 min: Alert, 149 mg/dL | P2, P3, P4 |
| R7 | La sobrecorrección se paga con una caída de 0,8 mg/dL/min | ✅ | cae 0.91 mg/dL/min tras el rebote | P8 |
| R8 | El glucagón moviliza poco sin glucógeno y bastante con él | ✅ | efecto de 5.3 mg/dL en 20 minutos sin glucógeno (los parámetros dicen 5.3) | P5 |

Sin observar: Lenguaje libre: la batería usa acciones estructuradas; el lector se comprueba aparte. Tratamientos prehospitalarios, restricción de terapias y otras capacidades pendientes (no existen en el motor). Lo que ocurre después del horizonte del encuentro: la batería mira hasta tres horas. El examen del sitio (región «Vascular access» del control Examinar) no se juega aquí: la batería da acciones y no examina; lo comprueba test_hypoglycemia_lines.py (DC2). El glucagón y el octreótido endovenosos por la vía fallida no se juegan aquí: se absorben del tejido como una dosis subcutánea (DC4-F, opción B, 2026-09-29) y en este motor su efecto no depende de la vía; lo comprueba test_dc4f_failed_line_as_subcutaneous.py en las seis configuraciones con vía fallida. Variación de superficie: la composición conserva el paciente y el relato de su caso de origen.

## Revisarlas en desarrollo

1. Entrar con una cuenta docente o de administrador a la aplicación de desarrollo.
2. En el sandbox docente elegir el desafío R1-06 o R1-07 (los que incluyen hipoglicemia).
3. En «Case to open (faculty review)» elegir la configuración. Se abre sin generación y sin imagen pagadas, como encuentro de sandbox, fuera del progreso de los residentes.
4. En «Clinical review of the hypoglycemia catalogue (faculty)» registrar la decisión y una nota. La revisión queda atada a la versión de la configuración; un cambio clínicamente relevante posterior la marca como desactualizada.

