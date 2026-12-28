# Registro de deuda técnica

Ciclo 5 del AI Advisor (59BQ), 2026-09-28, con la extensión nocturna.
**Actualizado al cierre del ciclo 9** (2026-09-29): TD-39, TD-34, TD-36 y TD-33
pasan a «Corregido en el ciclo 9», y TD-01 se cierra con DF-20. Lo conocido y no
corregido al congelar V3 entra con su identificador del estado de V3 (KD-16 a
KD-31, `validation/KNOWN_DEFECTS_V3.md`). Lo que dejó la fase de roles y
pantallas, posterior a V3, entra como TD-41 a TD-44 (`docs/EXPERIENCIA_POR_ROL.md`).
Los cierres de los ciclos 8, 7 y 6 siguen más abajo.
**Actualizado el 2026-09-30** con la respuesta docente al paquete del ciclo 10: TD-19 queda decidida (P-08 A), TD-07 con P-12 B, TD-04 con la hoja R-2, TD-46 con una propuesta y TD-47 nueva (brief de T-1).
**Actualizado el 2026-09-30 (segunda respuesta):** TD-46 y TD-47 pasan a «Corregido el 2026-09-30»; entran como pendientes, sin corregir, los hallazgos de esa ronda: TD-48 a TD-52.
**Actualizado en la revisión clínica prepiloto (2026-10-02):** entran como pendientes, sin corregir, TD-53 a TD-59; el análisis y las opciones están en `docs/revision/PRE_PILOT_REVIEW_PACKET.md`. Nada clínico se cambió.
**Actualizado al cierre del paquete prepiloto (2026-10-02, D-1 a D-11):** TD-48, TD-49, TD-50, TD-56, TD-57 y TD-59 pasan a «Corregido el 2026-10-02»; TD-53, TD-54 y TD-55 quedan sin corregir para el piloto, con su límite declarado y su regla de evaluación (D-3, D-8); TD-51 queda diferida (D-9); TD-58 sigue igual.
**Actualizado con la UX del encuentro clínico (2026-10-02):** entran TD-60 (lo diferido del menú del encuentro) y TD-61 (las etiquetas de la sala que siguen en inglés en la vista en español); ninguna cambia lo que se registra.
**Actualizado con la Fase 0 de seguridad de la medición (2026-10-06):** TD-45 (g) se resuelve en la sala por la capa posterior al lector y (a) deja de perderse sin aviso (el lector sigue igual; decisiones F0-1 y F0-3); entran TD-62 a TD-68, lo que la Fase 0 declaró sin corregir (`docs/revision/PHASE_0_PILOT_SAFETY_REPORT.md`, `docs/revision/PILOT_FREEZE_MANIFEST.md`).
**Actualizado en el cierre de la Fase 0 (2026-10-06):** TD-67 pasa a corregida (C-2026-10-06-14), con su redacción a la firma docente; TD-68 suma lo que el cierre amplió de la cobertura (C-2026-10-06-12); entran TD-69 (lo que la cobertura todavía no ve, con su guarda) y TD-70 (lo que queda de F0-12, C-2026-10-06-13).
**Actualizado en la preparación para el despliegue (2026-10-06):** entran TD-71 a TD-74, sin corregir: el gate de configuración del preflight, las dependencias y el redespliegue, dos regresiones que quedaron atrás de la Fase 0 y la observabilidad (`docs/revision/PRE_DEPLOYMENT_READINESS_2026_10_06.md`). Ninguna cambió el runtime.
**Actualizado al resolver B-3, B-4 y B-6 (2026-10-06):** TD-71 y TD-73 pasan a «Corregido el 2026-10-06 (preparación para el despliegue)»; de TD-72 se corrige la parte de Streamlit de (a) y siguen el Python de (a), que se elige al crear la app (B-2), (b) y (c); TD-74 sigue igual. Ninguna corrección cambió la conducta del runtime (`docs/revision/PRE_DEPLOYMENT_READINESS_2026_10_06.md`, sección 14).
**Actualizado con B-2 (2026-10-07):** TD-72 (b) y (c) tienen su mitigación definida pero no aplicada: la rama del piloto, el contrato de promoción y el chequeo de encuentros abiertos (`docs/revision/PRE_DEPLOYMENT_READINESS_2026_10_06.md`, sección 15). Entra TD-75, sin corregir: configuración fuera del manifiesto que el preflight no verifica.
**Actualizado al resolver B-2 (2026-10-07, datos confirmados en los proveedores):** la mitigación de TD-72 quedó confirmada y se aplica en la promoción: app nueva `clinical-management-reasoning-pilot` con Python 3.11, rama `pilot-residents-v1` y rama de Neon propia (`docs/revision/PRE_DEPLOYMENT_READINESS_2026_10_06.md`, sección 16). TD-75 queda con el valor esperado de `MRS_PUBLIC_APP_URL`. Entra TD-76, sin corregir: el respaldo en PostgreSQL 17.
**Actualizado al resolver B-1 (2026-10-07):** B-1 se resolvió sin el simulacro de respaldo, que era opcional, así que TD-76 sigue sin corregir hasta antes del primer respaldo con datos de residentes. Entran, sin corregir, TD-77 (las pruebas de PostgreSQL leen los Secrets globales de Streamlit si no se aísla `HOME`) y TD-78 (el primer encuentro sobre una base vacía) (`docs/revision/PRE_DEPLOYMENT_READINESS_2026_10_06.md`, secciones 19 y 20).
**Actualizado con las decisiones docentes del lote 1 de B-5 (2026-10-07):** TD-51 (A-2) y TD-52 (a) (A-9) quedan decididas para antes del candidato final, y TD-61 y TD-79 entran en el alcance de X-1; ninguna está implementada.
**Actualizado con el lote 2 de B-5 (2026-10-07):** el español que falta para X-1 queda redactado para revisión, sin implementar (`docs/revision/X1_ESPANOL_PROPUESTO.md`): TD-61 y TD-79 tienen su propuesta, y TD-79 queda acotada, porque 40 de sus preguntas son del motor heredado, que ningún caso del piloto alcanza. TD-51 tiene su redacción en inglés y en español (§9 del mismo documento). TD-54: D-42 pide un español propio para la declaración de las neumonías (paquete, D-42).
**Actualizado con el lote 3 de B-5 (2026-10-07):** TD-51 tiene su redacción final docente (A-2); TD-54, el español de D-42 aprobado; TD-61 y TD-79, sus primeras decisiones de base (X1-0, I-10, L-01, V-4, M-02, L-17 y J). Entra TD-80, decidida y sin implementar: claves internas y nombres canónicos de fármacos que ve el residente.
**Actualizado con el lote 4 de B-5 (2026-10-07):** TD-80 alcanza también los documentos que se ofrecen al residente en español (X1-0). Entra TD-81, decidida y sin implementar: cómo llegan al candidato final las aprobaciones del relato en español (camino a, `case_text/es/approvals.json`) y de la rúbrica en español (mecanismo por identificar).
**Actualizado con el lote 5 de B-5 (2026-10-07):** de las frases de F0-11 (TD-67), K-1 a K-16 quedan aprobadas, y K-5, K-6, K-13 y K-14 con la regla de X1-0 (TD-80); faltan K-17 a K-21 y los eventos K-E1 a K-E17. Entra TD-82, sin corregir: la frase del paro de la anafilaxia tras una dosis describe, en el caso con betabloqueo, un curso que no ocurrió (a decisión docente en K-18).
**Actualizado con el lote final de nivel 1 de B-5 (2026-10-07):** TD-82 queda decidida (K-18, REVISE) y exige corregir el texto antes del candidato final; TD-67 queda con K-1 a K-21 decididas y los eventos K-E1 a K-E17 por firmar. Entra TD-83, sin corregir: en `asthma_49m`, el examen respiratorio pierde la gravedad de llegada desde la primera orden (a decisión docente en A-6).
**Actualizado con el lote 1 de nivel 2 de B-5 (2026-10-07):** TD-83 queda decidida (A-6, REVISE): el examen de la 49m conserva la gravedad de llegada mientras la obstrucción no mejore, antes del candidato final. TD-52 (a) suma la normalización cosmética «{n}/min» de A-9, A-10 y A-11. TD-45 suma dos formas de pedir una vía que el lector no lee.
**Actualizado con el lote 2 de nivel 2 de B-5 (2026-10-07):** TD-83 suma la redacción propuesta para los estados límite de A-6 y A-8 (A-6a, A-6b, A-8a), a la firma docente. Las dos formas de pedir una vía que el lector no lee quedan sólo en TD-45 y no cambian A-15.
**Actualizado con el lote 3 de nivel 2 de B-5 (2026-10-07):** TD-83 queda con la redacción aprobada de los estados límite de la 49m (A-6a, A-6b, A-8a) y con A-7 reabierta sólo para su estado grave de llegada (A-7-49m), sin implementar. TD-67 queda con K-E1 a K-E4 aprobadas. TD-82 suma un hallazgo, a decisión docente en K-E5: la etiqueta del paro de la anafilaxia en la espera interrumpida dice «untreated» también tras una dosis.
**Actualizado con el lote 4 de nivel 2 de B-5 (2026-10-07):** TD-82 queda con K-E5 decidida (REVISE): la etiqueta nueva del paro de la anafilaxia es cierta se haya dado adrenalina o no. TD-67 queda con K-E1 a K-E14 decididas, K-E5 y K-E6 con redacción nueva; faltan K-E15 a K-E17. TD-83 suma la aclaración docente: A-6 y A-6b se eligen por el estado del motor, no por el fármaco de inducción. Nada está implementado.
**Actualizado con el lote final de nivel 2 de B-5 (2026-10-07):** las 100 decisiones del paquete quedan tomadas. TD-67 queda con los 17 eventos decididos (K-E5 y K-E6 con redacción nueva). TD-61 y TD-79: las 98 decisiones pendientes del español de X-1 quedan consolidadas en 28 (XR-01 a XR-28, `docs/revision/X1_ESPANOL_PROPUESTO.md`, §12), con V-9 redactada. TD-80 suma un hallazgo: X1-C01 nombra la clase aunque el residente haya nombrado el fármaco. Nada está implementado.
**Actualizado con el lote 1 de X-1 de B-5 (2026-10-07):** TD-61 y TD-79 quedan con 67 de las 105 decisiones de X-1 tomadas (9 APPROVE y 5 REVISE en el lote 1) y 38 por tomar, en el lote 2. TD-80 queda con la opción b de XR-05: la pregunta de dosis repite el fármaco que el residente nombró. Nada se implementó.
**Actualizado con el lote 2 de X-1 de B-5 (2026-10-07):** TD-61 y TD-79 quedan con las 105 decisiones de X-1 tomadas, sin implementar; L-09 se resolvió con la opción (c). TD-80 suma las etiquetas aprobadas en XR-21 y XR-26. TD-81 tiene el diseño de la revisión del relato y de la rúbrica (`docs/revision/B5_REVISION_RELATO_Y_RUBRICA.md`), sin implementar. Nada se implementó.
**Actualizado con el diseño aprobado de la revisión del relato y de la rúbrica (B-5, 2026-10-07):** TD-81 queda con su diseño aprobado: el caso entero y el dominio como unidades, `{variant_id, version, decision}` y `{domain_id, version, decision}` sin nombres, los archivos sólo al terminar la revisión, y el camino de la rúbrica por identificar y probar antes de congelar. Lote 0 en revisión. Nada se implementó.
**Actualizado con el lote 0 del relato (B-5, 2026-10-07):** TD-81 suma el lote 0 aprobado (47 de 47 frases comunes, 527 apariciones trazables) y el lote RUB en revisión (`docs/revision/B5_RUBRICA_RUB.md`). Nada se implementó.
**Actualizado con la rúbrica en español (B-5, 2026-10-07):** TD-81 suma la rúbrica decidida (5 de 5; D4 con R-1, D5 con la opción b) y el lote R1A en revisión (`docs/revision/B5_RELATO_R1A.md`). Nada se implementó.
**Actualizado con R1A del relato (B-5, 2026-10-07):** TD-81 suma 3 de 30 casos aprobados y la regla de versión objetivo; R1B en revisión (`docs/revision/B5_RELATO_R1B.md`). Nada se implementó.
**Actualizado con R1B del relato (B-5, 2026-10-07):** TD-81 suma el bloque de SCA entero, 6 de 30 casos aprobados; R2A en revisión (`docs/revision/B5_RELATO_R2A.md`). Nada se implementó.
**Actualizado con R2A del relato (B-5, 2026-10-07):** TD-81 suma 9 de 30 casos aprobados; R2B en revisión (`docs/revision/B5_RELATO_R2B.md`), con P-1 en `asthma_24f` y sin decisión nueva en la intersección de `asthma_49m` con TD-83. Nada se implementó.
**Actualizado con R2B del relato (B-5, 2026-10-07):** TD-81 suma el bloque respiratorio entero, 12 de 30 casos aprobados, y P-1 (`asthma_24f`) entre los cambios del relato a implementar; R3A en revisión (`docs/revision/B5_RELATO_R3A.md`). Nada se implementó.
**Actualizado con R3A del relato (B-5, 2026-10-07):** TD-81 suma 15 de 30 casos aprobados; R3B en revisión (`docs/revision/B5_RELATO_R3B.md`), sin conflicto con T-3, V-9 ni K-E6. Nada se implementó.
**Actualizado con R3B del relato (B-5, 2026-10-08):** TD-81 suma el bloque de TEP y bradicardias entero, 18 de 30 casos aprobados; R4A en revisión (`docs/revision/B5_RELATO_R4A.md`), sin conflicto con A-12 a A-18, V-9 ni F0-12. Nada se implementó.
**Actualizado con la ronda de implementación local (B-5, 2026-10-08):** decisiones docentes del 2026-10-08 (relato 30 de 30, TD-84 y TD-85) e implementación local de IG-0 a IG-7. Pasan a implementadas en local TD-51, TD-52 (a), TD-79, TD-80, TD-81, TD-82, TD-83, TD-84 y TD-85, y TD-67 con su redacción nueva; TD-54 queda con D-42 en la guía. Entra TD-86: textos que el centinela halló fuera del inventario de X-1, a decisión docente; decididos (ES-P1 a ES-P13) e implementados en local el mismo día. Nada se empujó ni se desplegó.
**Actualizado con R4A del relato y la sesión autónoma (B-5, 2026-10-08):** TD-81 suma 21 de 30 casos aprobados; R4B, R5 y R6 en revisión (`docs/revision/B5_RELATO_R4B.md`, `docs/revision/B5_RELATO_R5.md` y `docs/revision/B5_RELATO_R6.md`); integridad de los 30 en `docs/revision/B5_RELATO_INTEGRIDAD_30.md`. Entra TD-84 (propuesta, sin decidir): el examen neurológico inglés de los opioides pierde «small reactive» antes de «pupils». Entra TD-85 (propuesta, sin decidir): el paro de la bradicardia y la reacción bifásica de la anafilaxia llegan en inglés a la sala en español. El plan de implementación, de promoción y de la Fase 1 está en `docs/revision/B5_IMPLEMENTATION_READINESS_MAP.md`, `docs/revision/PILOT_PROMOTION_DEPLOYMENT_RUNBOOK.md` y `docs/revision/PHASE_1_KICKOFF_PACKAGE.md`. Nada se implementó.
**Actualizado en B-5 (2026-10-07), con X-1 cerrada (piloto en inglés y en español):** entra TD-79, sin corregir: las preguntas de aclaración anteriores a la Fase 0 que se ven en inglés o mezcladas, y rótulos de la sala que TD-61 no nombra (`docs/revision/B5_GUIAS_Y_BRECHA_BILINGUE.md`, 2.4).
**Actualizado al aislar la suite (2026-10-08):** TD-77 pasa a corregida: un `~/.streamlit/secrets.toml` de la máquina ya no decide a qué base escribe la app bajo prueba (hallazgo de B-1, `docs/revision/PRE_DEPLOYMENT_READINESS_2026_10_06.md`, 18.5). Sólo cambió el arnés de pruebas; el runtime no cambió.
**Actualizado al abrir el ciclo 10** (2026-09-29): el resto de TD-31 y la parte de TD-19 que resolvieron las filas 7 y 8 de DF-23 pasan a «Corregido después de V3», y TD-41 cita su corrección. `test_debt_register_cites_its_corrections.py` exige que toda corrección cuyo título nombra un TD quede citada en una fila de ese TD.

**Qué es:** la consolidación de lo registrado en defectos conocidos (KD), el
Decision File (DF), las auditorías y las limitaciones conocidas, para que nada
importante se pierda entre documentos.

**Qué no hay:** deuda inventada. Cada fila cita dónde está la evidencia.

**Leyenda de «¿Bloquea el piloto?»:** el piloto de validación v1 (seis
casos, documentos en español, sin C14 ni SCA). Mide el lector: no lo bloquea
un defecto que el piloto puede medir.

## CRITICAL

| ID | Área | Descripción | Impacto en el usuario | Evidencia | Conocido desde | ¿Bloquea el piloto? | Momento recomendado |
|---|---|---|---|---|---|---|---|

## HIGH

| ID | Área | Descripción | Impacto en el usuario | Evidencia | Conocido desde | ¿Bloquea el piloto? | Momento recomendado |
|---|---|---|---|---|---|---|---|
| TD-14 (KD-28) | Lector | **Lo que queda tras DF-22, medido por los tres conjuntos ciegos del ciclo 6.** Vocabulario: «amp of D50», nitroglicerina SL o en infusión, heparina e insulina por kilo, «epi drip», «Narcan», «Page GI», «STEMI code», destinos (floor, OR, pabellón), fluidos (D5W, glucosalino, cristaloides), «run/hang/push», «5.000». Formas: una condición escrita como rótulo sin «si» (el rótulo ya no se salta, pero lo que sigue corre ahora); una retención después del fármaco («y alteplase tampoco por ahora»); una receta en lista tras el alta (KD-06); lo que hizo el equipo prehospitalario seguido de coma, o un pensamiento seguido de «y» («pensando en dar X y poner Y»); insulina con SG (H11); y las 14 clases HIGH de la auditoría del ciclo 5 (H01–H14). **Ciclo 8:** el conjunto ciego halló fuera de sus clases, casi todo retenido con una pregunta: exámenes abreviados («coags», «BMP», «BNP», «PCR», «TP/TTPA», «crea»), nombres comerciales y abreviados («protonix», «pip-tazo», «azithro», «duoneb», «solumedrol», «benadryl», «Mag sulfate», «Vitamin K», «SG 30 %»), el oxígeno «alto flujo» o «titrate 93–95 %», los horarios («q15min», «c/15 min», «may repeat in 5–15 min», «titulando a PAM > 65»), un hallazgo citado como orden («está con PA 85/50»), el verbo de una lista que no llega a lo siguiente («Pedir gases venosos, NBZ…») y el destino «medicina interna». Lo que de eso se pierde sin aviso está en TD-35 | En el motor, la mayoría se retiene con una pregunta (63 de 108 y 19 de 32 en los conjuntos ciegos); las tres lecturas falsas medidas quedaron retenidas | `MEDICION_RECONOCIMIENTO_ORDENES.md` (ciclo 6); `AUDITORIA_TRACE_CICLO5.md` (H01–H14) | ciclo 5 | No: el piloto las mide | Tras el piloto de validación, priorizadas por su medición |

## MEDIUM

| ID | Área | Descripción | Impacto en el usuario | Evidencia | Conocido desde | ¿Bloquea el piloto? | Momento recomendado |
|---|---|---|---|---|---|---|---|
| TD-53 | Motor · SCA | **Sin corregir para el piloto, con su regla (D-8, 2026-10-02).** En `acs_70f_left_main` el volumen pasado la tolerancia sube `lung` (`preload_response`), pero la superficie del SCA no lo lee: la SpO2, la FR, el examen y el POCUS siguen iguales; sólo aparece el mensaje «…past what this ventricle is carrying…». Para el piloto no se corrige la fisiología: la C14 se juzga con la presión que deja de responder y el mensaje, no se exige detectar la sobrecarga por examen ni por POCUS, y lo que el simulador no muestra no es evaluable (C-2026-10-02-07; límite declarado en C-2026-10-02-08) | Un POCUS de control después de 2000 mL muestra las mismas líneas B dispersas de la llegada | Sonda prepiloto (2000 mL: `lung` 1,47, nada visible cambia) | 2026-10-02 | No: regla de evaluación vigente | Con la fisiología del SCA, después del piloto |
| TD-55 | Motor · TEP | **Sin recalibrar para el piloto, con su alcance (D-3, 2026-10-02).** En la 33f, el sangrado mayor tras la lisis no se detiene; el ácido tranexámico y el crioprecipitado se registran sin efecto; «Stop alteplase» se rechaza y «Stop the alteplase infusion» responde «No infusion is running…»; el concentrado de fibrinógeno no se reconoce; la transfusión sí sube la Hb (unos 0,85 g/dL por unidad). Con la lisis sola: Hb 6,7 g/dL a los 180 min con 115/73. El límite queda declarado en el caso y se muestra donde el docente evalúa: esa respuesta no se evalúa, nunca juzga el rescate hemorrágico, no revertirla nunca se cobra y una medida escrita para ella nunca es una omisión (C-2026-10-02-08) | La presión tranquiliza mientras la Hb cae; detener el trombolítico no es posible en la sala | Sondas prepiloto | 2026-10-02 | No: alcance de evaluación declarado | Fuente antes de recalibrar (sin ajuste numérico) |
| TD-62 | Motor · trauma | **Sin corregir; caso excluido del primer piloto (Fase 0, 2026-10-06; decisión F0-2).** `trauma_hemothorax_41m` no tiene pabellón: tras el drenaje sangra hasta un paro verdadero hacia el minuto 60 haga lo que haga (drenaje en el minuto 0, transfusión repetida, búsqueda de otra fuente, cirugía llamada). Su decisión evaluada tras el drenaje (`trauma_drained_and_never_looked_again`, ventana 10–180) nunca sería evaluable. Ver también TD-58 (`theatre_indicated` sin uso) | Un residente que hace todo bien ve morir al paciente | Batería de aceptación (`test_phase0_acceptance_battery.py`: falla A y recuperación, y sólo eso); paro declarado ENGINE_LIMITATION (C-2026-10-06-09) | 2026-10-06 | Sí para ese caso: excluido; no para los 30 aceptados | Con la fisiología del trauma, después del piloto |
| TD-63 | Lector (congelado) · sala | **Sin corregir (Fase 0, 2026-10-06).** «Stop the infusion.» sin nombrar la infusión responde «No infusion is running. Name the drug and its starting rate.» aunque una corra (`active_order_context`, parte del lector). La orden queda RECORDED_NOT_MODELLED con esa razón y la regla A la lee como no ejecutada; desde C-2026-10-06-11 la reevaluación escrita con ella corre | El mensaje contradice lo que corre; nombrar el fármaco la detiene | Sonda de la Fase 0 (hipoglicemia con D10 al 100 mL/h) | 2026-10-06 | No: regla A | Ciclo del lector aprobado |
| TD-64 | Motor · bradicardia y anafilaxia | **Sin corregir por diseño, declarado (Fase 0, 2026-10-06).** El tratamiento definitivo no corre: insulina en dosis altas (calcioantagonista), infusión de glucagón (betabloqueo y anafilaxia con betabloqueo), insulina y diálisis (hiperpotasemia); dopamina, isoproterenol y vasopresina no se leen. Sí corren como puente los bolos de antídoto repetidos, la infusión de adrenalina y el marcapasos | El puente sostiene al paciente; lo definitivo queda registrado sin efecto | Batería de aceptación; manifiesto (C-BRADYCARDIA-DEFINITIVE, C-GLUCAGON-INFUSION) | 2026-10-06 | No: límite declarado, reglas A y D | Con la fisiología común (Fase 1 o posterior) |
| TD-65 | Tiempo | **Sin corregir, declarado (Fase 0, 2026-10-06).** Una orden para más tarde («in 30 minutes») se registra y no se programa (RECORDED_NOT_MODELLED, `unsupported_future_execution`): se pide escribirla cuando corresponda. Una espera de más de 120 minutos se rechaza y se explica (`pilot_time_step_limit`) | El residente debe volver a escribir lo diferido | `test_phase0_time_and_events.py`; manifiesto (G-LATER-ORDERS, G-STEP-120) | 2026-10-06 | No: regla A | Con un programador de órdenes, después del piloto |
| TD-66 | Motor · daño | **Sin corregir, declarado (Fase 0, 2026-10-06).** Varios excesos y errores no tienen daño modelado: cristaloide de más donde la familia no tiene pulmón que cargar, furosemida en la hipotensión séptica, midazolam en el asma grave, adrenalina IM, D50 o aspirina repetidas, albuterol nebulizado repetido. La orden corre con su destino; la ausencia de daño no es evidencia de que el exceso fuera inocuo | La categoría E de la batería sólo exige que el exceso no mejore al paciente | Batería de aceptación; manifiesto (G-HARM-NOT-MODELLED) | 2026-10-06 | No: ningún evento crítico declarado lee esas consecuencias | Con la fisiología común (Fase 1 o posterior) |
| KD-02 | Lector | Fármaco sin verbo ni dosis no es orden; en una lista se pierde sin aviso | Orden perdida en silencio | `KNOWN_DEFECTS.md` | ciclo 4 | No (medir) | Decisión docente: ¿preguntar la dosis? |
| KD-03 | Lector / interacción | Texto escrito con una aclaración pendiente se toma como su respuesta | Una orden nueva puede leerse como respuesta | ídem | ciclo 4 | No (la herramienta cancela) | Fase 2 |
| KD-11 | Trace | Una indicación de vigilancia queda como modelo de trabajo | Cita no fiel | ídem | ciclo 4 | No | Familia DF-7 |
| KD-15 | Lector | Fluido nombrado en palabras sin verbo («IV fluids 1 L») no es orden | Envío retenido | ídem | ciclo 5 | No (fase EN) | Clase de nombres de fluido, con decisión docente |
| TD-35 | Lector | **En una lista sin verbo, los exámenes abreviados y los nombres comerciales que el lector no conoce se pierden sin aviso** mientras lo demás corre: «CBC coags lactate now», «CBC BMP coags lactate», «hemgrama, TP/TTPA, BUN/crea», «protonix 80 IV». Igual en el V2. Es la clase de KD-02 con el vocabulario de TD-14 | Orden perdida sin aviso | conjunto ciego del ciclo 8 (H-C29-EN-01, H-C29-EN-02, H-C29-ES-01) | ciclo 8 (anterior al ciclo) | No (el piloto lo mide) | Con KD-02 (decisión: ¿preguntar?) y el vocabulario de TD-14 |
| TD-37 | Lector | **«Discharge prescription: prednisone 40 mg daily x 5 days, cetirizine 10 mg daily»:** el alta corre, la prednisona se pierde sin aviso y la cetirizina se registra como fármaco no modelado, no como receta. Igual en el V2 | Receta perdida | hallado en el ciclo 8 | ciclo 8 (anterior al ciclo) | No | Con las recetas del alta (KD-05, KD-06) |
| TD-40 | Lector | **Residuos de las clases del ciclo 8 que dejó la segunda revisión adversarial, iguales en el V2:** la endoscopía urgente con su propósito o su momento («EDA urgente para ligadura de várices», «EDA urgente previa estabilización», «Endoscopy within 24 h») y «IC urgente a cirugía ya» se pierden sin aviso; «Alta con adrenalina 0,3 mg IM SOS» pierde la receta; tras «hemocultivos tomados en SAPU y», una dosis contada como dada allá se da de nuevo (TD-36); en inglés, una condición con «we» o partida por «and» corre ahora («Norepinephrine 0.1 mcg/kg/min when MAP < 65 after we give 2 L», «Once she has had 30 mL/kg and MAP remains < 65, start norepinephrine»), y «when stridor recurs» también; «Return to OR if rebleeds» y «Reconsultar a cirugía si persiste el sangrado» se pierden. Dos lecturas quedan ambiguas y se mantienen: «When rechecked FSBG < 60, D50 50 mL IV now» queda como plan (el V2 lo daba) y «EDA hoy por gastro, sin sangrado activo» llama a gastroenterología. **El ciego 2 sumó, analizado después de medirlo:** «SatO2» no es un parámetro, y «Cuando la SatO2 baje de 92%, iniciar O2 por naricera» da el oxígeno ahora (su única ejecución falsa); «two sets of blood cultures» y «Evaluación por cardiólogo de turno» se pierden; «Adrenalina 1 mg/ml, 0,5 mg IM en el muslo, ahora» y un «, now» suelto tras el sitio de la inyección se preguntan; «pasar c/u en 1 hora» como cláusula propia se pregunta; «OK to send home», «OK for home», «Ok para irse a domicilio» y «Alta ok» no se leen; y «tras 6 h en observación», que ya ocurrió, se lee como observación ordenada | Orden perdida sin aviso o, en las condiciones, una orden que corre antes de tiempo | segunda revisión adversarial y ciego 2 del ciclo 8 (`docs/CICLO8_LECTOR.md`) | ciclo 8 (anterior al ciclo) | No (el piloto lo mide) | Con TD-14 y TD-36, por clase y con A–J |
| KD-16 | Lector | «d/c» y «dc» no se leen como alta: «d/c home» no lee nada; «Dc home w/ EpiPen x2» guarda la receta y pierde el alta sin aviso. «d/c NS» sigue deteniendo el suero | Alta perdida sin aviso | revisión adversarial del ciclo 9 (D01, D02, D05, D14, D15, D18, D34, H09) | ciclo 9 (anterior al ciclo) | No (el piloto lo mide) | Con los datos externos |
| KD-17 | Lector | Un alta escrita como intención, posibilidad o en pasado no corre ni se registra: «Plan to discharge home in 2 hours», «Planeo alta mañana», «Posible alta en unas horas», «Dada de alta» | Plan perdido sin registro | sondas y las dos revisiones del ciclo 9 (también «…, PEF 80%: alta», sin leer) | ciclo 9 (anterior al ciclo) | No (el piloto lo mide) | Con KD-16, como planes de destino |
| KD-18 | Lector | Una observación o un control sin «dejar en» no se lee: «Observe 6 h», «Observar 4 horas», «Control en 1 hora», «recheck in ED in 24 h» | Observación perdida | sondas del ciclo 9 | ciclo 9 (anterior al ciclo) | No | Con TD-14, por clase |
| KD-19 | Lector | Tras una reevaluación, lo que sigue en la oración se absorbe: «Reassess in 30 min, 2 L NS» pierde el suero; «…, discharge if improved» vuelve toda la oración un plan y la reevaluación no corre | Orden perdida sin aviso | sondas del ciclo 9 | ciclo 9 (anterior al ciclo) | No | Agrupación de la reevaluación, por clase |
| KD-20 | Lector | Intervalos fuera de horas y minutos: «20'» corre a los 0 minutos sin aviso; «a las 14 h» se lee como 840 minutos (el motor lo pregunta) | Reevaluación a destiempo | las dos revisiones del ciclo 9 (R20, R23, R26, H18; «en hora y media» se pregunta) | ciclo 9 (anterior al ciclo) | No | Si los datos externos traen esas formas |
| KD-21 | Lector · motor | Repetir o continuar lo recibido antes: «Repeat the epinephrine given by EMS» y «repetir adrenalina 0,5 mg IM» se retienen con una pregunta aun con la dosis escrita; «Continue NS started by EMS at 125 mL/h» pregunta un bolo | Adrenalina demorada por una pregunta | las dos revisiones del ciclo 9 (H27, S1–S3, P15–P17, P35, P36; «…en el SAPU, repetir» pierde el «repetir») | ciclo 9 (anterior al ciclo) | No | Repetición de un tratamiento previo como orden nueva |
| KD-22 | Lector | El segundo tratamiento de un relato prehospitalario: uno modelado se pregunta en vez de registrarse; uno no modelado queda como decisión del residente; tras un rótulo y «+», se pierde | Registro equivocado o ausente; nada se da de nuevo | las dos revisiones del ciclo 9 (P03, P13, H21–H24; la segunda dosis prehospitalaria y la nitroglicerina del SAMU no se registran) | ciclo 9 (anterior al ciclo) | No | El relato como un solo relato |
| KD-24 | Motor | Un fragmento no reconocido retiene todas las órdenes del envío, también la adrenalina: «Epi 0.5 mg IM now, already drawn up» | Orden urgente demorada por una pregunta | las dos revisiones del ciclo 9 (H29, H31, H32; «Segunda dosis de adrenalina…; la primera se la pusieron en el SAPU») | ciclo 9 (anterior al ciclo) | No | La prosa leída como prosa, por clase |
| KD-26 · KD-27 · KD-29 | Lector | TD-35, TD-37 y TD-40, con su identificador del estado de V3 (TD-14, arriba, es KD-28) | Ver sus filas | `validation/KNOWN_DEFECTS_V3.md` | ciclos 5–8 | No | Tras la medición externa |
| KD-31 | Tamizaje | El tamizaje de eventos críticos no cita un tratamiento previo registrado: la omisión de antiagregante (como lectura) o de adrenalina se propone aunque el residente haya registrado la dosis prehospitalaria. Ningún evento se acepta solo | Propuesta de evento sin el hecho que la matiza | revisión del tamizaje en el ciclo 9 | ciclo 9 | No | **Implementado después de V3 (2026-09-29, `fa1d910`), no validado:** el tamizaje cita el tratamiento informado como recibido antes (historia, no orden ni administración), con la fuente, la hora y el minuto que registró el lector, sin inventar hora; el evento, su peso y su resultado no cambian, y la fila marca `faculty_interpretation` (`test_prior_treatment_in_screening.py`). En V3 el defecto sigue presente |
| TD-02 | Evidencia | No existe «oportunidad ofrecida pero no demostrada»: se confunde con pendiente o con desempeño insuficiente | Lectura injusta del progreso | auditoría nocturna, anexo 59AJ | ciclo 5 | No | DF-17, tras el piloto C14 |
| TD-04 | Datos clínicos | Todo el POCUS del banco sigue marcado como borrador (`POCUS_DRAFT_PENDING_FACULTY_REVIEW = True`) | C14 declara oportunidades sobre hallazgos de POCUS que el código aún llama borrador | `clinical_cases.py:64` | antes del ciclo 1 | No | Que el docente confirme el POCUS de los casos C14 YES (DF-23). **2026-09-30 (R-2):** revisión humana prioritaria antes del piloto, caso por caso y no en bloque; hoja `docs/revision/R2_POCUS_C14.md` (12 CONFIRM, 2 DISCUSS, borrador del AI Advisor) |
| TD-08 | Datos clínicos | **Oclusiones coronarias, lo que queda tras el ciclo 6.** De Winter se corrigió (C-2026-09-28-08). El pulmón del POCUS del tronco se corrigió en el ciclo 9 (DF-23 4a, C-2026-09-29-06). **Cerrado el 2026-09-29:** el grado de `acs_70f_left_main` es leve (C-2026-09-29-15, con su español aprobado) y la pared reperfundida queda aturdida, a lo sumo levemente disminuida (DF-23 fila 6 B, C-2026-09-29-20). Queda el «reduced» sin grado de la llegada de `acs_54m_inferior`, (DF-23 fila 5): variabilidad plausible, que no se limpia (decisión del ciclo 7) | — | `docs/AUDITORIA_DF23_CICLO6.md` §1 y §5 | ciclo 5 | No | Cerrado |
| TD-41 | Pantallas · costo | **Resuelta el 2026-09-29 (decisión docente posterior a V3; C-2026-09-29-17).** Abrir o recargar una página, abrir la revisión del encuentro, o consultar o generar un PDF docente o del residente lee sólo las traducciones guardadas (`prose_translation.for_page`). Lo no traducido se muestra en su original inglés, el documento lo dice, y su lector puede pedirlo («Translate the AI reasoning into Spanish»): ese pedido, y sólo él, llama al proveedor, una vez y sólo por lo que falta; lo traducido se guarda y se reutiliza. Si el inglés de un documento cambió desde que se pidió su traducción, se marca **desactualizada** y no se vuelve a traducir sola (`mrs_prose_translation_documents`). Antes: con clave configurada, la revisión del encuentro y los PDF docentes pedían la traducción al cargar (§154FT) | — | `test_translations_are_asked_for.py` | anterior al ciclo 9 | No | Cerrada |
| TD-45 | Lector (congelado) | **Brechas registradas el 2026-09-29, con ejemplos reproducibles; el lector no se cambió.** (a) Fármaco sin verbo en una lista se pierde sin aviso mientras lo demás corre: «- Aspirin / - Ticagrelor 180 mg PO / - ECG now» y «Aspirin, heparin 5000 units IV, ECG» (KD-02). **En la sala, desde la Fase 0 (2026-10-06), ese fármaco queda UNRECOGNIZED con su recibo: ya no se pierde sin aviso (C-2026-10-06-07); el lector no cambió.** (b) «IV fluids 1 L» se retiene: «This order was not recognized» (KD-15); con verbo corre. (c) «Check the IV.» responde «The requested study was not recognized». (d) «Flush the IV.» y «Replace the IV.» responden la pregunta genérica. (e) «Get another IV.» responde «Specify which recorded drug or fluid to repeat». (f) «IO, then D50.» se retiene con la pregunta genérica (la forma completa «Place an IO, then give D50 50 mL IO» corre). (g) «Stop the dextrose infusion.» y «Suspender la infusión de glucosado.» con la infusión al 10 % corriendo responden «No infusion is running»; «Stop the D10.» la detiene. **En la sala, desde la Fase 0 (2026-10-06), las dos frases detienen la infusión:** una capa posterior al lector da al ajuste el nombre de la única infusión que sus palabras nombran (C-2026-10-06-07; decisión F0-3); el lector no cambió y la prueba lo sigue fijando. (h) «Epinephrine 0.5 mg IM given at OSH at 10:40» no separa la hora (queda en el texto). (i) Vistas el 2026-10-07 al preparar B-5, sin prueba propia todavía (el lector y sus pruebas no se tocan en esta etapa): «Insert a 16G cannula in the right antecubital fossa» queda UNRECOGNIZED, con su recibo; «Second IV access, 16G, right antecubital.» no deja fila en el ledger y queda sólo en el texto del turno (la familia de TD-69). «Insert a peripheral IV cannula» y «Get a second large-bore IV» sí se leen. Docente, 2026-10-07: no cambian A-15 y quedan sólo aquí; el lector congelado no se toca | Nada se ejecuta de más; órdenes perdidas o retenidas con una respuesta genérica o engañosa; en (g) la respuesta contradice lo que corre | `test_reader_gaps_registered.py` (fija la conducta actual: si una empieza a funcionar, la prueba falla y este registro se actualiza) | 2026-09-29 | No (el piloto las mide) | Ciclo del lector aprobado; (g) resuelta en la sala por la Fase 0, pendiente en el lector |
| TD-72 | Despliegue | **(a) corregida en cuanto a Streamlit; el resto sin corregir (2026-10-06; B-2 abierto, B-4 resuelto).** (a) `requirements.txt` admitía Streamlit `>=1.41,<2` y nada fija Python: se habría instalado Streamlit 1.65.0, verificado sólo en las pruebas de la Fase 0 y en 0D, no en la suite completa. **Desde `4d570a8`, `streamlit==1.64.0`** (B-4); Python 3.11 se elige al crear la app (B-2), y los demás paquetes y las dependencias de Streamlit siguen en rangos, como limitación declarada. (b) Streamlit Community Cloud redespliega la app al recibir un push en la rama que sigue y conserva los módulos ya importados hasta «Reboot app» (`docs/TANDA_LOCAL.md`); con `MRS_CODE_VERSION` fijo en los Secrets, el registro guardaría un SHA que ya no corre. (c) La regla «no desplegar con encuentros abiertos» es sólo documental: nada la hace cumplir ni lista los encuentros abiertos | El piloto podría correr con versiones o código no verificados y registrar una versión equivocada | PyPI (1.65.0); 968 pruebas de la Fase 0 y 0D en navegador con 1.65.0 (`docs/revision/PRE_DEPLOYMENT_READINESS_2026_10_06.md`, 3.2, 8 y 9.4) | 2026-10-06 | No el de validación; sí el despliegue (B-2, B-4) | En la promoción: Python 3.11 al crear `clinical-management-reasoning-pilot` (la app de desarrollo sigue en 3.12 y no se toca), la rama `pilot-residents-v1` y el contrato de 14 pasos; para (c), la puerta de encuentros abiertos. Confirmado el 2026-10-07 (B-2 resuelto, informe 16.4–16.12) y sin aplicar |
| TD-79 | Idioma · aclaración y sala | **Implementada en local el 2026-10-08 (B-5, IG-5): las 105 decisiones de X-1, frase entera, en inglés y en español (`test_b5_x1_spanish.py`), y el centinela del español sobre los 30 casos (`docs/revision/B5_CANDIDATO_LOCAL.md`). Lo que el centinela halló fuera del inventario de X-1 queda a decisión docente (TD-86).** Registro de correcciones: C-2026-10-08-06. Antes: **Sin corregir (B-5, 2026-10-07); dentro del alcance de X-1 (decisión docente del 2026-10-07): sin interfaz mezclada en el candidato final. Español redactado para revisión el 2026-10-07, sin implementar** (`docs/revision/X1_ESPANOL_PROPUESTO.md`): 34 plantillas para las 73 frases del motor por familias que el piloto alcanza. Aprobadas el 2026-10-07 sus decisiones de base: X1-0, con la aclaración de los nombres de fármacos (TD-80), e I-10. X-1 decidida entera el 2026-10-07 (105 de 105; §12.2 y §12.3), sin implementar. 40 de las preguntas de `app.py` son del motor heredado y ningún caso del banco llega a ellas (anexo A de ese documento). En un encuentro en español, la mayoría de las preguntas de aclaración anteriores a la Fase 0 se ven en inglés o mezcladas: `language.say` traduce palabras sueltas dentro de una oración que no conoce («What infusión de norepinephrine rate would you like to inicio (for example, 0.05 mcg/kg/min or 5 mcg/min)?», «Indica cardioversion energy in joules, from 1 to 360.»). De 102 textos escritos como literales (36 en `app.py`, 66 que devuelve `family_engine.py`), 52 quedan en inglés, 31 mezclados y 19 en español, según un detector de palabras inglesas (cifra aproximada). Las frases nuevas de la Fase 0 (F0-11) no están entre ellas. También siguen en inglés rótulos que TD-61 no nombra: «Diagnostics», «Cancel pending orders», «Examine patient», «Ask the patient», los nombres de las regiones del examen, el botón y la nota de la compuerta («Complete reasoning & execute held order», «Or answer naturally below…») y el texto de ejemplo del cuadro de escritura | Una persona residente en español lee en inglés, o a medio traducir, la pregunta que debe responder para completar una orden | `docs/revision/B5_GUIAS_Y_BRECHA_BILINGUE.md`, 2.4 | 2026-10-07 (B-5) | Sí (X-1) | Antes del candidato final, con frases enteras y su español firmado (TD-46) |
| TD-80 | Idioma · presentación de valores canónicos | **Implementada en local el 2026-10-08 (B-5, IG-5):** sin claves crudas en la sala (clase por V-1, acción y estudio por sus etiquetas, «ORDER CANCELLED» · «ORDEN CANCELADA» y «ECG»); los fármacos con su nombre en español (V-9) en la sala, en el registro de la revisión de decisiones (PDF y Markdown) y en el Management Trace del portafolio; las claves y los valores guardados no cambian (`test_b5_x1_spanish.py`). Registro de correcciones: C-2026-10-08-06. **Corregido el 2026-10-08 tras la revisión adversarial (H-1):** la pregunta de la vía había tomado la redacción de XR-05 (b), que es de la pregunta de dosis; vuelve a nombrar lo que nombraba antes, con la clase por su etiqueta («Please specify a supported route for antibiotic.» · «Indica una vía soportada para antibiótico.»), y en español se dice entera también con un fármaco de dos palabras. Registro de correcciones: C-2026-10-08-07. Antes: **Decidida el 2026-10-07, sin implementar.** Dos cosas que ve el residente muestran valores internos. (a) Claves crudas, en inglés y en español: la clase de fármaco cuando el residente no nombró uno (`beta_blocker`, `ppi`; `family_engine.py:645`, `:654` y `:656`), el tipo de acción (`family_engine.py:855`), la clave del estudio (`family_engine.py:611`) y los encabezados `ORDER_CANCELLED` y `DIAGNOSTIC` (`app.py:10118` y `:10753`). (b) En un encuentro en español, el nombre canónico en inglés de los fármacos que inserta el motor («Ejecutado ahora: **aspirin 300 mg PO**»; K-13, K-14 y las etiquetas que reusa I-10). Decisión docente: antes del candidato final, limpiar la presentación (por ejemplo, `beta_blocker` → beta blocker / betabloqueador; `ORDER_CANCELLED` → ORDER CANCELLED / ORDEN CANCELADA) y mostrar cada fármaco con su nombre en español (X1-0), sin cambiar las claves ni los valores canónicos guardados. Desde el lote 4 (2026-10-07), la regla de (b) vale también en los documentos que la app ofrece expresamente en español al residente; no exige traducir lo que se guarda en inglés por diseño (el ledger, el Trace canónico). Hallazgo del 2026-10-07, al preparar el lote 1 de X-1, sin cambiar código: X1-C01 nombra la clase también cuando el residente nombró el fármaco («Give ceftriaxone IV.» → «the antibiotics dose»; en español, «la dosis de antibiotics»); sólo P2Y12 usa hoy el fármaco nombrado. Decidida el 2026-10-07 la opción b de XR-05: si el residente nombró un fármaco reconocido, la pregunta lo repite («the ceftriaxone dose» · «la dosis de ceftriaxona»); si sólo se reconoció una clase, usa la etiqueta de la clase, con la columna inglesa de V-1 (`docs/revision/X1_ESPANOL_PROPUESTO.md`, §12.2). Las claves canónicas e internas no cambian. En el lote 2 (2026-10-07) se aprobaron también las etiquetas de X1-C27 (e) y X1-C28 en los dos idiomas, con «ECG» (XR-21), y «ECG» en vez de la clave DIAGNOSTIC (L-18, XR-26) | El residente lee un código interno, o una frase en dos idiomas | `docs/revision/X1_ESPANOL_PROPUESTO.md`, §0, §6, §10 y §12.2; Decision File, décima, undécima y decimonovena actualizaciones | 2026-10-07 (B-5) | Sí (X-1) | Antes del candidato final, en la capa de presentación |
| TD-81 | Idioma · aprobaciones del relato y de la rúbrica en el candidato | **Implementada en local el 2026-10-08:** relato 30 de 30 (IG-1, `6cdc77b`; `case_text/es/approvals.json`) y rúbrica 5 de 5 (IG-2, `6e09682`; `rubric_text/es/approvals.json`), cada uno atado a su hash aprobado; `tools_case_text_approvals --verify`. Registro de correcciones: C-2026-10-08-02 y C-2026-10-08-03. Antes: **Decidida el 2026-10-07, sin implementar.** El relato en español de los 30 casos y la rúbrica en español se revisan antes de congelar el candidato final. (a) Relato: las versiones aprobadas entran en el candidato en `case_text/es/approvals.json` (camino a), en el repositorio, de forma determinista y comprobable antes del congelamiento, sin nombres ni identificadores personales y con sólo lo que ata la aprobación al caso y a su versión exacta. El lector ya existe (`case_text.pack_approvals` y `case_text.status`; basta `{variant_id, version, decision}`). Faltan la exportación, que no existe, y la prueba que, con la base vacía, lea aprobados los 30 casos sólo por el archivo. El archivo se crea después de la revisión docente. (b) Rúbrica: falta identificar, antes de implementarla, el mecanismo exacto con que se activa en el candidato, comprobable de forma determinista; el código ya lee `rubric_text/es/approvals.json`, que hoy no existe. Diseño de la revisión, 2026-10-07, sin implementar (`docs/revision/B5_REVISION_RELATO_Y_RUBRICA.md`): 30 casos y 5 dominios como unidades de aprobación; `{variant_id, version, decision}` para el relato y `{domain_id, version, decision}` para la rúbrica. **Aprobado por la docencia el 2026-10-07:** `case_text/es/approvals.json` se genera sólo cuando los 30 casos terminen su revisión; las aprobaciones de la rúbrica siguen el mismo principio y no se crean todavía; antes de congelar, se identifica y se prueba el camino de activación que ya usa la app. Lote 0 aprobado el 2026-10-07 (`docs/revision/B5_RELATO_LOTE_0.md`); rúbrica decidida el mismo día (`docs/revision/B5_RUBRICA_RUB.md`: 5 de 5, cada dominio con su versión aprobada); R1, R2, R3 y R4A aprobados (21 de 30 casos; `docs/revision/B5_RELATO_R1A.md`, `docs/revision/B5_RELATO_R1B.md`, `docs/revision/B5_RELATO_R2A.md`, `docs/revision/B5_RELATO_R2B.md`, `docs/revision/B5_RELATO_R3A.md`, `docs/revision/B5_RELATO_R3B.md` y `docs/revision/B5_RELATO_R4A.md`); R4B, R5 y R6 en revisión (`docs/revision/B5_RELATO_R4B.md`, `docs/revision/B5_RELATO_R5.md` y `docs/revision/B5_RELATO_R6.md`); integridad de los 30 en `docs/revision/B5_RELATO_INTEGRIDAD_30.md`. Cambios del relato aprobados, a implementar en las versiones objetivo: T-1 a T-3 donde corresponda y P-1 en `asthma_24f`. Regla de versión (docente): la aprobación ata la versión objetivo presentada en la revisión, no la que está hoy en el repositorio. Al implementar, el español del repositorio tiene que dar exactamente ese hash antes de generar la entrada de aprobación; si da otro, se detiene y vuelve a revisión docente | Sin las aprobaciones en el candidato, el piloto bilingüe mostraría el relato o la rúbrica en inglés, o habría que registrarlas de nuevo a mano después del despliegue | Paquete, 4.1 y 4.2; Decision File, undécima actualización | 2026-10-07 (B-5) | Sí (congelamiento del candidato) | Antes del candidato final, después de la revisión docente |
| TD-82 | Motor · paro de la anafilaxia tras una dosis | **Implementada en local el 2026-10-08 (B-5, IG-3, `7cf3930`):** K-18 y K-E5 con la redacción docente, en inglés y en español (`test_b5_event_wording.py`). Registro de correcciones: C-2026-10-08-04. Antes: **Decidida el 2026-10-07 (K-18 y K-E5, REVISE), sin implementar: corrección de texto antes del candidato final.** Cuando ya se dio adrenalina, el paro dice que su efecto «se agotó» y que la reacción «había vuelto» (`anaphylaxis_reaction.ARREST_AFTER_DOSE_TEXT`). En `anaphylaxis_63m_betablocked`, con una sola dosis IM y espera, la reacción nunca mejora: empeora desde la llegada, y el paro llega en el minuto 71 con esa frase. Comprobado en la sala real con `pilot_acceptance`, sin cambiar código; en `anaphylaxis_29f` la frase es exacta. Redacción docente, cierta en los dos cursos: EN «Circulatory arrest after twenty-five minutes without effective adrenaline: the adrenaline given earlier did not keep the reaction under control. Nothing else that was given acts on the reaction.» · ES «Paro circulatorio tras veinticinco minutos sin adrenalina eficaz: la adrenalina administrada antes no logró mantener la reacción bajo control. Nada más de lo administrado actúa sobre la reacción.» Exige cambiar la frase del motor (`ARREST_AFTER_DOSE_TEXT`), su regla en español (`language.py`, `_PHASE0_RULES`) y sus pruebas. **K-E5, decidida el 2026-10-07 (REVISE), sin implementar:** la etiqueta del evento que corta la espera, hoy «circulatory arrest from untreated anaphylaxis» · «paro circulatorio por anafilaxia no tratada» (`event_provenance.FLAG_EVENTS["arrested"]`), es la misma con adrenalina o sin ella. Con una dosis IM aparece en la misma entrada que esta frase: 63m, minuto 71; 29f, minuto 93 (`pilot_acceptance`, sin cambiar código). Redacción docente, cierta tanto si no se dio adrenalina como si se dio sin control eficaz: «circulatory arrest from anaphylaxis without effective adrenaline» · «paro circulatorio por anafilaxia sin adrenalina eficaz». K-21 sigue siendo la frase de la anafilaxia realmente no tratada. Exige cambiar la etiqueta, su regla en español y sus pruebas | El residente, y quien lee el registro, leen un curso que no ocurrió: el efecto que se agota en lugar de una respuesta menor por el betabloqueo, que es lo que el caso enseña | Paquete, K-18 y K-E5; Decision File, duodécima, decimotercera, decimosexta y decimoséptima actualizaciones | 2026-10-07 (B-5) | Sí: es una corrección decidida para el candidato final | Antes del candidato final (cambio del motor y de su español: 16.4) |
| TD-83 | Motor · examen respiratorio del asma grave | **Implementada en local el 2026-10-08 (B-5, IG-4, `30334bb`):** A-6, A-6a, A-6b, A-7-49m y A-8a por el estado del motor; la 24f sin cambio (`test_b5_examination_by_state.py`). Registro de correcciones: C-2026-10-08-05. Antes: **Decidida el 2026-10-07 (A-6, REVISE), sin implementar: cambio del motor antes del candidato final.** En `asthma_49m`, el examen de llegada, escrito por el caso, describe un tórax casi silente: «Severe effort with very poor bilateral air entry and only faint wheeze». Desde la primera orden, aun con oxígeno solo y sin cambio fisiológico, el motor lo reemplaza por A-6: «Reduced bilateral air entry with prolonged expiration and wheeze.». El motor no distingue la gravedad de la 49m de la de la 24f: el índice de obstrucción es el mismo (1.00). Comprobado con el motor, sin cambiar código. Decisión docente: conservar el examen grave de llegada mientras la obstrucción no haya mejorado; la frase no cambia por la sola ejecución de una orden, tampoco el oxígeno solo; A-6 sólo cuando describe el estado actual del motor, y A-5 para la mejoría real tras el broncodilatador; sin cambiar la trayectoria ni la respuesta al tratamiento. Al implementar, con aprobación docente de cualquier texto nuevo: la 49m intubada sin mejoría (comprobado: con etomidato y rocuronio la obstrucción no baja, y la línea de llegada habla de esfuerzo y de flujo espiratorio máximo) y la segunda parte de A-8. Redacción aprobada por la docencia el 2026-10-07 (paquete, bloque A), con sus condiciones de uso: A-6a, la línea de llegada sin cambio mientras respira solo (la ventilación no invasiva cuenta como espontánea) y la obstrucción no haya mejorado; A-6b, «Endotracheal tube in place: air entry remains very poor bilaterally, with only faint wheeze.» · «Tubo endotraqueal instalado: el murmullo pulmonar sigue muy disminuido en forma bilateral, con solo sibilancias tenues.», con ventilación invasiva y la obstrucción en el estado grave de llegada; A-8a, «Breath sounds returning on the right after decompression; air entry remains very poor bilaterally, with only faint wheeze.» · «Reaparece el murmullo pulmonar en el hemitórax derecho tras la descompresión; sigue muy disminuido en forma bilateral, con solo sibilancias tenues.», tras una descompresión eficaz sin mejoría de la obstrucción grave (con mejoría real, A-8 ya aprobada). A-7 se reabrió sólo para la 49m en el estado grave de llegada, con la variante docente A-7-49m: «Breath sounds absent over the right hemithorax, which is hyper-resonant; air entry on the left remains very poor, with only faint wheeze.» · «Murmullo pulmonar abolido en el hemitórax derecho, que está hipersonoro; en el lado izquierdo el murmullo pulmonar sigue muy disminuido, con solo sibilancias tenues.» No cambia el momento del neumotórax, la fisiología, la respuesta al tratamiento, los signos vitales ni los eventos. Comprobado con el motor: el neumotórax ocurre sólo con ventilación invasiva y a la derecha; intubada con ketamina, el índice baja de su valor de llegada (mejoría parcial: rige A-6), y con etomidato y rocuronio no baja (rige A-6b). Aclaración docente (2026-10-07): la elección entre A-6 y A-6b es por estado; la intubación sola no fuerza A-6b; si la ketamina reduce de verdad la obstrucción, rige el examen de ese estado mejorado; el examen dice el estado del motor, no el fármaco de inducción, y la fisiología de la ketamina no cambia | El examen se lee menos grave que a la llegada sin cambio fisiológico; en un asma grave, la vuelta de las sibilancias puede leerse como mejoría. La gravedad sigue a la vista en «General appearance» (somnoliento, esfuerzo «Severe») | Paquete, A-6 y «Estados límite»; Decision File, decimotercera a decimoséptima actualizaciones | 2026-10-07 (B-5) | Sí: es una corrección decidida para el candidato final | Antes del candidato final (cambio del motor: 16.4) |
| TD-84 | Motor · examen neurológico de los opioides en inglés | **Decidida el 2026-10-08 e implementada en local (B-5, IG-4, `30334bb`):** el inglés dice «Pupils are small and reactive.» en los dos casos de opioides; el español no cambia (`test_b5_examination_by_state.py`). La diferencia menor de `bradycardia_ccb_68m` («no focal deficit») no fue parte de la decisión y sigue abierta. Registro de correcciones: C-2026-10-08-05. Antes: **Propuesta el 2026-10-08, sin decidir.** El examen neurológico de la sala no es el pasaje del relato: el motor compone «Current mental status: …» y le agrega las pupilas y la lateralización que extrae del relato inglés con expresiones regulares (`family_engine.py:3210–3218`). La de las pupilas empieza en la palabra «pupils», así que pierde los adjetivos que la preceden. En `opioid_35m` («Obtunded, with small reactive pupils and brief bilateral withdrawal…») la sala inglesa muestra «pupils and brief bilateral withdrawal to firm stimulation»; en `opioid_67f`, «pupils, briefly withdrawing both arms to a firm stimulus.». El español (`language._neurological_tail`, `language.py:1379–1398`) toma la frase entera de la traducción aprobada: «Pupilas pequeñas y reactivas, …». Menor, sin cambio de sentido: en `bradycardia_ccb_68m` el inglés deja «moving all limbs» y omite «no focal deficit», que el español sí muestra. En los otros 27 casos del piloto no hay diferencia | En inglés, la miosis (la pista del toxíndrome opioide) no aparece en el examen de la sala; en español sí. Los dos idiomas dicen cosas distintas sobre el mismo hallazgo | VERIFICADO con el motor, sólo lectura (sesión del 2026-10-08): examen neurológico de llegada de los 30 casos, en inglés y en español, con el relato instalado. Ninguna prueba fija hoy el fragmento inglés | 2026-10-08 (B-5, revisión de R4B) | Propuesta: sí para el piloto bilingüe (validez de la evaluación del toxíndrome en inglés); decisión docente | Con la implementación consolidada, antes del candidato final: capturar la cláusula entera que nombra las pupilas, con una prueba EN/ES de paridad para los 30 casos |
| TD-85 | Motor · dos frases de paro y de recaída en inglés en la sala en español | **Decidida el 2026-10-08 e implementada en local (B-5, IG-3, `7cf3930`):** en español, «Paro circulatorio por bradicardia profunda.» (K-E6) y «La reacción anafiláctica vuelve.» (K-E8), sin sinónimos; el inglés no cambia (`test_b5_event_wording.py`). Registro de correcciones: C-2026-10-08-04. Antes: **Propuesta el 2026-10-08, sin decidir.** Dos frases que el motor agrega a la sala como procedimiento no tienen español: `language.say(texto, "es")` las devuelve sin cambio, y ninguna está en `spanish_drafts`, en el inventario de X-1, en R-4 ni en F0-11. (a) El paro de la bradicardia (`bradycardia_toxicology.ARREST_TEXT`, `bradycardia_toxicology.py:145–148`; entra por `family_engine.py:2617–2621`; los 4 casos de bradicardia): «The rate has fallen away and the circulation with it. Nothing given so far reached the cause, and the rate was the only thing holding the output up.» Español propuesto: «La frecuencia se desplomó y, con ella, la circulación. Nada de lo administrado hasta ahora actuó sobre la causa, y la frecuencia era lo único que sostenía el gasto cardíaco.» (b) La reacción bifásica de la anafilaxia (`anaphylaxis_reaction.BIPHASIC_TEXT`, `anaphylaxis_reaction.py:133–137`; entra por `family_engine.py:2187–2190`; sólo `anaphylaxis_29f`, `clinical_cases.py:1081`): «The reaction returns: the wheeze and the flushing are back and the pressure is falling again, more than an hour after it first settled. The adrenaline that treated the first reaction has long since worn off.» Español propuesto: «La reacción vuelve: reaparecen las sibilancias y el enrojecimiento, y la presión vuelve a caer, más de una hora después de que se controló por primera vez. La adrenalina que trató la primera reacción perdió su efecto hace rato.» | Inglés en la sala española en dos momentos críticos (paro y recaída). Muestra que el inventario de X-1 no era exhaustivo | VERIFICADO con el motor, sólo lectura (sesión del 2026-10-08); barrido de las constantes de texto de 17 módulos del motor: sólo estas dos sin español y sin documento. El barrido no cubre el texto compuesto en el momento | 2026-10-08 (B-5, mapa de implementación) | Propuesta: sí para el piloto bilingüe; decisión docente sobre la redacción | Dos reglas en `language.py` dentro de IG-3 (`docs/revision/B5_IMPLEMENTATION_READINESS_MAP.md`, §3 y §6); el centinela del español (matriz A-3) debe cubrir los dos momentos |
| TD-86 | Idioma · textos de la sala fuera del inventario de X-1 | **Implementada en local el 2026-10-08 (B-5): ES-P1 a ES-P13 decididos por la docencia y dichos enteros en español.** ES-P8 (las 15 aclaraciones del lector, 8a a 8o), ES-P9, ES-P10a, ES-P10b, ES-P12 y ES-P13 con su redacción exacta en `language.py`, sin tocar el lector congelado; la lista de ES-P12 queda como la escribió el residente; ES-P11 («endoscopy performed») queda canónico, porque ninguna pantalla del residente lo muestra (sin ruta nueva). `PENDING_OUTSIDE_THE_WALK` queda vacía (registro de correcciones: C-2026-10-08-09). Antes: **ES-P1 a ES-P7 decididos por la docencia e implementados en local el 2026-10-08** (ES-P5 con su redacción exacta; registro de correcciones: C-2026-10-08-08). **Siguen abiertos, sin redacción docente:** ES-P8 a ES-P12 y ES-P13 (las variantes de ES-P5 con la presión sistólica, que la decisión no cubrió); el centinela los declara aparte (`PENDING_OUTSIDE_THE_WALK`). Antes: **Abierta el 2026-10-08 (B-5, IG-5), sin redacción docente.** El centinela del español (30 casos) y la cosecha a nivel del motor hallaron 11 textos, y la revisión adversarial uno más (12) que la sala muestra en inglés y que no estaban en el inventario de X-1: en el recorrido del centinela, la ayuda del selector de idioma (ES-P1), «Ask about {tema}» (ES-P2), «Latest response» (ES-P3), «Clinical chart · examination · results · treatment record» (ES-P4), la frase de gastroenterología de `gi_bleed_72f` (ES-P5), «units» en la dosis de heparina (ES-P6) y los nombres de respaldo «Hemorrhage control» y «Blood» (ES-P7); fuera de él, los mensajes del lector congelado sobre lo que no está activo (ES-P8, `active_order_context.py`, hoy mezclados), la base de la dosis del ácido tranexámico (ES-P9), la fibrilación ventricular tras una prueba de esfuerzo (ES-P10), «endoscopy performed» (ES-P11) y la última línea de una orden retenida, «Also recognized but not executable in this build: …» (ES-P12, `unexecuted_items.held_messages`; su lista, que es lo que escribió el residente, ya no se traduce a medias: C-2026-10-08-07). No se tradujeron: cada uno exige una redacción que la docencia no decidió. Propuestas en `docs/revision/B5_IG5_PENDIENTES_DOCENTES.md` | En la sala en español quedan líneas en inglés o mezcladas; el centinela no está limpio | `tools_spanish_sentinel.py` (`PENDING_FACULTY_WORDING`) y `test_spanish_sentinel.py`, que falla ante cualquier otro inglés y marca «xfail» los casos con estos ítems | 2026-10-08 (B-5, IG-5) | Sí para el piloto bilingüe sin interfaz mezclada (decisión X-1 del 2026-10-07); decisión docente | Hecho en local: frases enteras en `language.py` y la lista del centinela vacía; queda la firma de las guías (H-62/I-63) y el push autorizado |

## LOW

| ID | Área | Descripción | Evidencia | ¿Bloquea el piloto? | Momento recomendado |
|---|---|---|---|---|---|
| TD-51 | Motor · edema pulmonar | **Implementada en local el 2026-10-08 (B-5, IG-4, `30334bb`; decisión A-2):** con el esfuerzo «Exhausted», el examen dice «…consistent with exhaustion.» · «…compatible con agotamiento.»; prueba `test_b5_examination_by_state.py`. Registro de correcciones: C-2026-10-08-05. Antes: **Decidida el 2026-10-07 (A-2, REVISE), sin implementar:** el examen respiratorio que se muestra debe ser coherente con el estado; no debe decir «increased respiratory effort» con el paciente agotado. Redacción final docente del 2026-10-07, para el estado de agotamiento (`docs/revision/X1_ESPANOL_PROPUESTO.md`, §9): «Bilateral inspiratory crackles; respiratory effort is now shallow and ineffective, consistent with exhaustion.» / «Crépitos inspiratorios bilaterales; el esfuerzo respiratorio ahora es superficial e ineficaz, compatible con agotamiento.» Va antes del candidato final y deja atrás lo diferido en D-9 (2026-10-02: «TD-51 queda para después»). Sin tratamiento, el examen dice «Bilateral inspiratory crackles with increased respiratory effort.» durante los 12 o 13 minutos en que el esfuerzo es «Exhausted: shallow and ineffective effort» | Prueba de la fila 3 de R-4 | Sí (decisión A-2) | Antes del candidato final, con la redacción EN y ES firmada |
| TD-52 | Textos | **(a) implementada en local el 2026-10-08 (B-5, IG-4, `30334bb`; A-9, y «{n}/min» en A-10 y A-11); (c) y (d) siguen pendientes.** Registro de correcciones: C-2026-10-08-05. Antes: **Pendiente, sin corregir (2026-09-30); (a) decidida el 2026-10-07 (A-9, REVISE), sin implementar: el inglés pasa a «Respiratory rate {n}/min, provided by the assisted ventilation currently in progress.» y el español queda como está. Al implementarla, la frecuencia se escribe «{n}/min» también en A-10 y A-11 (normalización cosmética, docente, 2026-10-07).** (a) En inglés, «Respiratory rate {n} /min; assisted ventilation is in progress.» no dice que la frecuencia es la de la ventilación asistida (el motor la fija en 12/min; el borrador en español sí lo dice). (b) ~~El aviso del sangrado de la 33f no tiene español~~: tiene su español desde el 2026-10-02 (D-5, C-2026-10-02-05). (c) La etiqueta de una lisis con duración dice «given started over 120 min». (d) «Repeat alteplase 100 mg IV» responde que no hay un tratamiento registrado (lector, `active_order_context`) | Sondas del 2026-09-30 | No | Con R-4 y la deuda del lector |
| TD-54 | Motor · POCUS de control | **D-42 en la guía docente el 2026-10-08 (B-5, IG-6): la neumonía tiene su párrafo propio, con el español aprobado; el límite del motor sigue declarado.** Antes: **Sin corregir, con su límite declarado (2026-10-02). D-42 (2026-10-07, REVISE): el español de la declaración de las neumonías va aparte del párrafo que la guía comparte con el trauma; su traducción quedó aprobada el mismo día (paquete, D-42) y todavía no está en la guía.** El POCUS repetido no cambia en el trauma (VCI de 0,7 cm con colapso completo a 112/63 tras torniquete y 2 U en la 27m; el E-FAST de control repite las ventanas de llegada, también el receso drenado en la 41m), en la pielonefritis (VCI de 1,0 cm tras 2 L, declarado en su C14) ni en el pulmón de la neumonía con sobrecarga de cristaloides (6 L: sin líneas B nuevas; la SpO2 sí cae). No se exige ver un cambio que el simulador no muestra: el límite de la 27m, la 41m, la 46f y la 83m queda en su declaración y en la pantalla docente (C-2026-10-02-08) | Sondas prepiloto | No: límite declarado | Con la biblioteca POCUS futura |
| TD-58 | Código · trauma | **Pendiente, sin corregir (2026-10-02).** `trauma_hemorrhage.searched_again` y `theatre_indicated` sólo los usan las pruebas: `efast_at` y `pelvis_xray_at` nunca se escriben. El motor no aplica la regla del pabellón; el caso termina con el destino que escribe el residente | Lectura del código (2026-10-02) | No | Deuda menor |
| TD-60 | Pantalla del encuentro | **Diferido (UX del encuentro, 2026-10-02).** El menú «☰ Menú / Menu» que reemplaza la barra lateral durante el encuentro abre con un clic, el teclado o un toque y se cierra con Escape, un clic fuera o el mismo botón, sobre la sala y sin moverla. No abre al pasar el mouse (hover) ni tiene una «×»: el `st.popover` de Streamlit 1.64 no los ofrece, y hacerlo exigiría manipular la página con JavaScript, que la instrucción excluye | `test_encounter_screen.py`; prueba en navegador: tras 0,8 s de hover `aria-expanded` sigue «false» | No | Si una versión de Streamlit los ofrece |
| TD-61 | Idioma · sala | **Decidida el 2026-10-07 (X-1), sin implementar:** en el candidato final, todo rótulo que ve el residente en un encuentro en español va en español. Su español quedó redactado para revisión el 2026-10-07 (`docs/revision/X1_ESPANOL_PROPUESTO.md`, §5 a §8); sus dos lotes se decidieron el mismo día (§12.2 y §12.3), sin implementar. Aprobados el mismo día: los modos (L-01: Conversar · Examinar · Exámenes · Tratar), el encabezado de la escena (M-02: Urgencias / Cama 03), «ORDEN CANCELADA» (L-17) y el aviso de la foto (J). Antes, pendiente de decisión docente (2026-10-02). En la vista en español la sala conserva en inglés las etiquetas que nunca tuvieron una traducción aprobada: los modos (Talk, Examine, Tests, Treat), «Complete Encounter & Begin Review», «Save & return to dashboard», «End this attempt without completing review», «An understood order is being held…», «Held order», «Current treatments», «Current support», «ED / Bed 03 · …» y la nota de la foto. La UX del encuentro sólo agregó las palabras que la instrucción dio en ambos idiomas (Evolución, Historia y examen, Resultados, Indicaciones, Enviar, Tiempo simulado, Menú, Ver ECG) | Captura en español del 2026-10-02 | Sí (X-1) | Antes del candidato final, con su español firmado |
| TD-67 | Idioma · Fase 0 | **Redacción nueva implementada en local el 2026-10-08:** K-18, K-E5, K-E6 y K-E16 en IG-3 (`7cf3930`); K-5, K-6, K-13 y K-14 con los fármacos en español (V-9) en IG-5. Antes: **Corregido en el cierre de la Fase 0 (2026-10-06, C-2026-10-06-14; decisión F0-11); redacción a la firma docente.** Cada frase nueva de la sala se dice entera en español, antes de las reglas de palabras: recibos del ledger, paquete parcial, mirada en la cabecera, espera interrumpida y sus eventos, paro, examen y actualización sin pulso, límite de 120 minutos, envío interrumpido, orden después de una respuesta, flujo por omisión y los dos paros de la anafilaxia. Las palabras de la persona residente citadas quedan como las escribió. Hoja: `docs/revision/F0_11_FRASES_ES.md`. Firma (2026-10-07): K-1 a K-21 decididas, K-5, K-6, K-13 y K-14 con la regla de X1-0 y K-18 con redacción nueva (TD-82); los 17 eventos decididos: K-E5 (TD-82) y K-E6 con redacción nueva, sin implementar, y los demás aprobados. K-E6: EN «circulatory arrest from profound bradycardia» · ES «paro circulatorio por bradicardia profunda», el mismo evento terminal, sin cambiar su disparador, su prevenibilidad ni su fisiología. En K-E16, la diferencia «84 %» / «84%» del inglés se normaliza al implementar, sin otra decisión | `test_phase0_spanish.py` | No | Firma docente antes del piloto en español |
| TD-68 | Ledger | **Sin corregir (Fase 0, 2026-10-06); ampliada en el cierre (C-2026-10-06-12).** El mapa de cobertura es heurístico: (a) marca de más, con su recibo, frases que no son órdenes («Subir la PAM.», «Tomo glimepirida.», «Consider MTP», un nombre propio solo): seguro, porque no ejecuta nada y una orden no ejecutada lleva a «reading», nunca a una omisión, pero ruidoso; medido en el cierre sobre 3.082 textos del repositorio (ensayos, batería y pruebas; nunca el corpus de validación): 168 marcas nuevas, 0 perdidas, ninguna en los ensayos tanda20; (b) el texto citado de una orden es aproximado: tras un número con punto («Stop the D10. Reassess in 5 minutes.») las dos órdenes citan el texto entero | Sondas de la Fase 0; `test_phase0_unknown_names.py` | No | Con el ciclo del lector |
| TD-69 | Ledger · cierre de la Fase 0 | **Sin corregir, declarado; con guarda donde se pudo (2026-10-06, C-2026-10-06-12).** Lo que la cobertura no dice a la persona residente como orden no entendida. **Guardado en silencio** (UNRECOGNIZED, clase `unread_words`, sin recibo en la sala; la regla A no lee una omisión en su ventana): (a) nombres tras «with/con» que siguen a un nombre conocido que el lector leyó («Give ceftriaxone with zyvox»); (b) un nombre escrito como un verbo o un participio, solo («Suctioning.», «Lavado.», «Suboxone.», «- Proning»); (c) las formas en que tampoco un nombre conocido se toma por orden: una etiqueta con dos puntos («Sepsis: zyvox.»), una condición sin verbo («If hypotensive, zyvox.»), un número sin unidad («Zyvox 600»), un nombre unido a la nota con «y». **Sin guarda propia** (la persona docente lee el texto del turno, que el registro guarda entero): (d) una orden escrita sola con una palabra del vocabulario de notas («Vitals.», «Airway.», «Neuro checks.», «Diuresis.»; «Taponamiento.» solo ya no desaparece: queda UNRECOGNIZED con su recibo); (e) nombres escritos justo después de un nombre conocido que el lector leyó, sin «with/con» («Give ceftriaxone zyvox»): quedan en el texto citado de esa orden, sin destino propio; (f) un nombre que una acción del lector absorbe en su propio texto («Reassess BP and zyvox in 10 minutes»). Una guarda para (e) se midió y se descartó: marcaba palabras de descripción en 6 textos de los ensayos tanda20 («laboratorio básico», «VVP gruesas»). Medición en 3.200 textos del repositorio (nunca el corpus de validación): (a) y (b) suman 45 marcas silenciosas, ninguna en los ensayos tanda20, y ninguna marca con recibo cambia | `test_phase0_unknown_names.py`; informe de la Fase 0, cierre | No | Con el ciclo del lector |
| TD-70 | Sala · F0-12 | **Sin corregir, declarado (2026-10-06, C-2026-10-06-13).** (a) Si la respuesta a una aclaración deja algo de la orden retenida sin completar, la orden escrita después no se lee como orden propia: conserva el recibo protegido («Not run: … completes the held order only»); (b) la orden escrita después de la respuesta corre después de la orden retenida y de su espera: el registro guarda el minuto en que se escribió, y la regla B (0I) no lee la demora como del residente | `test_phase0_answer_parity.py` | No | Según el piloto |
| KD-04, KD-07, KD-08, KD-09, KD-10, KD-12, KD-13, KD-14 | Lector / Trace | Los residuos LOW de DF-16 y DF-11 | `KNOWN_DEFECTS.md` | No | Según el piloto |
| TD-07 | Idioma | La razón y la evidencia esperada de C14 se muestran en inglés en el portal docente en español. **Ciclo 10 (C10-08):** borrador de los 67 textos de C14 en `spanish_drafts.py`, inactivo, en la revisión R-4; los de TD1, F1, C1, C3 y C4 (392) son la decisión P-12. **2026-09-30:** P-12 = B por ahora: las 392 siguen en inglés (sólo las leen docentes); si el piloto muestra que afecta la usabilidad, A o C | auditoría nocturna, sección 5 | No | Al aprobarse R-4 (C14); las 392, según el piloto |
| TD-11 | Lenguaje de docs | «validated trajectory» significa «probada», no validación clínica | README | No | En textos nuevos |
| TD-18 | Integridad | **Corregido en el ciclo 10 (C-2026-09-29-24):** directiva y encuentro en una transacción (I-F09); `sequence` con restricción única (I-F06); una observación vigente duplicada o un JSON corrupto ya no tiran la vista, y `check_database.py --integrity` lista las repeticiones (I-F19/20); los errores quedan registrados por su clase (I-F10). **Queda:** la foto de una confirmación absorbe observaciones posteriores al migrar (I-F18) | auditoría nocturna, sección 1 | No | DF-24 dejó fuera I-F18 (ciclo 7) |
| TD-19 | Clínica menor | `bradycardia_bb_54f` corregida (llega somnolienta, C-2026-09-28-08). Después de V3 se resolvieron la FA de `anaphylaxis_63m_betablocked` (C-2026-09-29-21) y la pregunta por embarazo, FUM o menstruación, que es un tema propio y responde «No documentado» si el caso no lo escribió (C-2026-09-29-22). **Decidido el 2026-09-30 (P-08 A por ahora):** en `asthma_24f`, `anaphylaxis_29f`, `pulmonary_embolism_33f` y `pneumonia_46f` sigue «No documentado» mientras el caso no lo escriba; no se inventan FUM, embarazo, adherencia anticonceptiva ni resultado, y la prueba de embarazo queda pedida y sin resultado modelado. TD-22 no se reabre | `docs/AUDITORIA_DF23_CICLO6.md` §2–§4 | No | Enriquecer un caso sólo con una razón educativa clara |
| KD-23 | Lector | Formas de tratamiento previo fuera del reconocedor: «s/p», «PTA», «El 112 le puso…», «por el 061», la vía puesta por el SAMU; no se da ni se registra nada | revisión adversarial del ciclo 9 | No | Con los datos externos |
| KD-30 | Lector | Una indicación para casa tras el alta se lee como orden ahora y la retiene con una pregunta («Discharge home, start prednisone tomorrow»); «Adrenalina autoinyectable para casa» sin alta pregunta la velocidad de una infusión | revisión adversarial y sondas del ciclo 9 | No | Con las recetas del alta |
| TD-74 | Observabilidad | **Sin corregir, declarado (2026-10-06).** Un conflicto de revisión, un envío atascado o interrumpido y una inconsistencia del motor se ven en la sala y en el registro del encuentro, no en el registro del servidor; no hay conteo agregado de órdenes no entendidas ni herramienta que liste los encuentros abiertos. El registro del servidor sí guarda los fallos de la base (sólo su clase y dónde) y de las fotos | `docs/revision/PRE_DEPLOYMENT_READINESS_2026_10_06.md`, 11.1 | No | Según el piloto |
| TD-75 | Configuración · fuera del manifiesto | **Sin corregir; espera decisión (B-2, 2026-10-07).** Dos ajustes que el manifiesto no nombra y el preflight no verifica afectan al piloto. (a) `MRS_PUBLIC_APP_URL`: sin él, el enlace del PDF docente apunta por omisión a `clinical-management-reasoning-ai.streamlit.app` (`faculty_portal._public_app_url`), no a la app del piloto. Valor esperado en el piloto: la URL que Streamlit asigne a `clinical-management-reasoning-pilot` (informe 16.11). (b) `MRS_IMAGE_BANK=off` devuelve la sala a las fotos de sesión, sin el banco aprobado ni el orden de TD-56 (`image_scene.enabled`). Los demás ajustes fuera del manifiesto no tienen efecto sin clave ni conexión, o no cambian el desafío del residente (`MRS_DEFAULT_CHALLENGE`) | `docs/revision/PRE_DEPLOYMENT_READINESS_2026_10_06.md`, 15.7 | No el de validación; en el piloto, sólo como paso del procedimiento | Antes del despliegue: fijar `MRS_PUBLIC_APP_URL` y dejar ausente `MRS_IMAGE_BANK` en los Secrets (procedimiento, 15.7). O, con aprobación, sumarlos al manifiesto y al preflight, lo que cambia la herramienta del gate |
| TD-76 | Respaldo · PostgreSQL 17 | **Sin corregir (2026-10-07); B-1 se resolvió sin el simulacro, que era opcional.** El procedimiento de `docs/RESPALDO_Y_RESTAURACION.md` y el simulacro se probaron en PostgreSQL 16 local; la base del piloto estará en Neon con PostgreSQL 17. `pg_dump` y `pg_restore` deben ser de la versión 17 o mayor: un `pg_dump` 16 no respalda un servidor 17. Para el respaldo conviene la URL directa, no la *pooled*: `pg_dump` es una operación de sesión | `docs/revision/PRE_DEPLOYMENT_READINESS_2026_10_06.md`, 16.8 (J) y 16.10; `pg_dump --version` del contenedor de desarrollo: 16.13 | No el despliegue; sí antes del primer respaldo con datos de residentes | Antes del primer respaldo del piloto |
| TD-78 | Persistencia · primer encuentro | **Sin corregir, declarado (2026-10-07).** El primer «Begin Encounter» sobre una base vacía importa el paquete de fotos: abre 460 conexiones (una por transacción) y sube 15,3 MB; sobre una base ya cargada, abre 28. Desde el Mac de las pruebas, con 32–38 ms de ida y vuelta, tardó unos 170 s. En el piloto ocurre una vez, con el primer encuentro sobre la base nueva | `docs/revision/PRE_DEPLOYMENT_READINESS_2026_10_06.md`, 19.2 | No | En la prueba de humo (sección 11): hacer y medir ese primer encuentro antes de que entren residentes |
| TD-87 | Herramientas · suite particionada en macOS | **Sin corregir; no bloqueante (2026-10-08).** `.claude/skills/verificar-y-entregar/scripts/suite_particionada.py` lanza cada partición con el comando `timeout` de GNU coreutils (línea 117), que macOS no trae: en un Mac la suite particionada no arranca sin instalar coreutils (`gtimeout`) o sin otro ejecutor. No toca la app, las pruebas ni el candidato, y no está en el camino crítico del piloto: B-1 corre sus 23 pruebas directamente con pytest y la suite completa se certifica en Linux. La docencia decidió el 2026-10-08 no implementar el cambio propuesto ahora | Encargo del 2026-10-08 (B-1, defensa en profundidad), punto 9 | No | Cuando haga falta correr la suite completa en un Mac; sin fecha |
| TD-88 | Núcleo en sombra · resúmenes | **Sin corregir, declarado (2026-10-28, P2I-2X).** `lactate_slice.DOWNSTREAM_REPORTS` saca de los resúmenes del corte P2I-1, de las sondas P2I-2T y de las anclas P2I-2U tres módulos rotulados «sólo de presentación». Uno, `clinical_core/blood_filter_report.py`, también contiene `diagnostic()`, que calculó el diagnóstico histórico de P2I-2V (`P2I2V_blood_diagnostic.json`), un registro cerrado que ningún módulo hasheado lee; ese código ya no lo cubre ningún resumen. Otros textos inexactos en archivos congelados: el comentario de `DOWNSTREAM_REPORTS`; la docstring de `lactate_constraints.filter_digest` («no exclusion»); el rótulo «no es evidencia clínica» sólo en la primera rama de `decision_pack.p2f_rejection` (`p2f_evidence` cubre las dos); `blood_rate_boundary.DOMAIN` para la posición, cerrado, frente al núcleo, que la exige abierta (sin efecto hoy); y el comentario de `blood_fluid_calibration.probes` (P2I-2Y), que dice que todos los valores de REFERENCE son supervivientes, cuando sólo lo son las cinco claves que lee FD-BLD-06 (`crystalloid_effective_ml_per_ml` 0,125 no lo es). Corregirlos cambia resúmenes congelados | revisión adversarial de P2I-2X | No | En el próximo paquete que recongele `clinical_core` (mover `diagnostic()` a un módulo propio o volver a incluirlo) |
| TD-89 | Núcleo en sombra · dependencias | **Sin corregir, declarado (2026-10-28, P2I-2Z).** El registro `DOWNSTREAM_REPORTS` vive en `lactate_slice.py`, y los módulos de análisis congelados (`blood_rate_boundary.py`, `blood_fluid_calibration.py`) importan `lactate_slice` sólo para leerlo. No cambia qué se carga: el arnés de sangre (`blood_constraints` → `blood_anchors`) ya carga y usa `calibration`, `lactate_slice` (entradas del caso producidas por el motor, vía `legacy_adapter`) y `bands`; el motor de familias no se carga (una prueba lo comprueba). Moverlo a un módulo hoja toca módulos congelados | auditoría de P2I-2Z (P2I-2Z-6) | No | En el próximo paquete que recongele `clinical_core`, junto con TD-88 |
| TD-90 | Núcleo en sombra · reconstrucción del lactato | **Sin corregir, declarado (2026-10-28, P2I-2AB).** Cuatro detalles de `clinical_core/lactate_rebuild.py`, congelado, sin efecto en el registro: (1) la regla de reproducción toma de P2I-2Y sólo los pares de relleno con sobrevivientes (`by_refill`), así que una celda explorada y rechazada en las tasas 5 o 6 contaría como no explorada, y la cláusula `uncovered_explored_cells` es vacía por construcción (en el registro, nada queda fuera de lo explorado con 5 y 6); (2) el veredicto comprueba FD-LAC-04/05 evaluadas en cada caso por separado, no en un mismo candidato como dice su texto (hay 135 115 evaluados en ambos casos; una prueba lo fija); (3) la deuda de llegada figura como POORLY_IDENTIFIED, aunque sólo G × D0 llega al lactato (no identificable por separado); (4) `FACULTY["recovery"]` nombra sólo FD-LAC-06, aunque la misma lectura se aplica a FD-LAC-01 (sin efecto en L1). Corregirlos cambia el resumen congelado | revisión adversarial de P2I-2AB | No | En el próximo paquete que recongele `clinical_core`, junto con TD-88 y TD-89 |
| TD-91 | Núcleo en sombra · deuda de oxígeno | **Parcialmente resuelta (2026-10-29, P2I-2AD):** el punto (2) queda resuelto en el análisis vigente (`lactate_closure` lee la deuda de llegada como no identificable por separado, sólo k × D0); del punto (4), la procedencia de `lactate_per_output_deficit` en `derived.py` (y en el golden regenerado) ya no habla de estado estacionario: el núcleo no la lee desde P2I-2AD. Siguen abiertos: (1), (3), (5), del (4) los textos de `calibration.py` (banda de G, ahora histórica) y de `gi_reference.py` (cota de 60), y un punto nuevo, (6): los módulos históricos (P2F, P2G, P2I-1, sondas P2I-2T, anclas P2I-2U) siguen variando G, que ya no llega al núcleo; sus documentos regenerados muestran G sin efecto. **Declarado (2026-10-28, P2I-2AC).** (1) `faculty_constraints.debt_memory_coefficient`, congelado, sigue suponiendo que la deuda de llegada se devuelve desde la llegada; con la D de P2I-2AC (sin devolución mientras dura el déficit) es el término de la deuda de llegada del núcleo sólo cuando no hay déficit, y una cota inferior cuando lo hay (una prueba lo fija). FD-LAC-05 sólo lo informa y P2I-2AC no lo publica. (2) `lactate_adequacy` hereda de P2I-2AB la clase POORLY_IDENTIFIED de la deuda de llegada, aunque sólo G × D0 llega al lactato (TD-90, punto 3). (3) El docstring y `FACTORIZATION` de `lactate_adequacy.py`, congelados, dicen que la hemodinámica no lee D: vale para la entrega, la demanda, la hemostasia, el flujo y la detención, no para la FC (impulso simpático) ni la FR (lactato), que la nueva D cambia en L1 (informe P2I-2AC §2.1). (4) Textos que suponían el estado estacionario de D, que ya no existe: la procedencia ADOPTED de `lactate_per_output_deficit` («steady state of D», `derived.py` y el golden), la banda de `calibration.py` («a sustained deficit of 0.5 settles 1-6 mmol/L») y la cota de `gi_reference.py` («60 is the steady state»). (5) Sin hemostasia, `Context.adequacy` queda en None y `_l3_unit` fallaría con TypeError: la rama NO_HAEMOSTASIS de `l3_adequacy` es inalcanzable desde el filtro (falla en voz alta, nunca en silencio). Corregir (1) cambia `faculty_constraints.py`, que tiene un hash fijado; (3)–(5) cambian fuentes congeladas | P2I-2AC y su revisión adversarial | No | Cuando la docencia revise FD-LAC-05 o se recongele `clinical_core` |
| TD-92 | Núcleo en sombra · cierre de D y lactato | **Parcialmente resuelta (2026-10-29, P2I-2AE).** (1) **Resuelta:** el impulso por deuda es `debt_to_sympathetic_gain × D` (`derived.sympathetic_target`), sin τ_D; con D fija, τ_D no cambia la FC (sondas y pruebas de P2I-2AE). (2) **Aceptada por la docencia** como incertidumbre propagada: el borde superior abierto de k (P2I-2AD queda cerrado y no se reabre). (3) `_no_repayment_across` compara `amount >= 0.0`: con D = 0 en un cruce, −0,0 queda rotulado como «first-order repayment» (sin efecto numérico; sigue abierta). (4) En `lactate_closure._l3_unit` una L3 sin hemostasia se rotularía STOPPED_TRAJECTORY (inalcanzable; el módulo es ahora un registro cerrado y fijado). (5) **Resuelta de hecho:** τ_D ya es sólo devolución también para la FC, como dicen `PARAMETER_SEMANTICS` y la docstring | revisión adversarial de P2I-2AD; P2I-2AE | No | (3) en el próximo paquete que toque `integration.py`; (4) no se corrige (registro cerrado) |
| TD-93 | Núcleo en sombra · FC | **Parcialmente resuelta (2026-10-29, P2I-2AF).** (1) **Resuelta estructuralmente:** el resto de llegada era un CASE_CALIBRATION_OFFSET y se eliminó; la parte de shock la genera ahora `acute_deficit_to_sympathetic_gain × déficit efectivo / demanda`, que vale 0 sin déficit y se resuelve con él. La ganancia por defecto es 0 y ninguna está aprobada. Lo que queda de esta deuda pasa a TD-94(4) y (5). (2) **Resuelta estructuralmente:** el incremento sinusal satura suavemente (tanh) hacia `sinus_rate_ceiling_bpm` (175, provisional); el techo es TD-94(1). (3) Sigue: la intrínseca, las ganancias, el techo y la escala de D no son identificables por separado; sólo se informan compuestos (P2I-2AF §12). (4) **Resuelta:** sin resto, el núcleo acepta las 1054 llegadas P2F (0 rechazos) y el paquete P2G y el corte P2I-1 ya no leen ninguna sin impulso por deuda. `lactate_constraints.region` y `oxygen_probes` (históricos, congelados) no se recalcularon. (5) **Resuelta (P2I-2AF):** una llegada no sinusal o con betabloqueo completo y D0 > 0 corre y conserva el ritmo (GENERALIZATION_BLOCKER_ONLY; no afectaba a GI). (6) **Aceptada por la docencia** como incertidumbre propagada: la escala de D no está aprobada, la ganancia se lee con ella (D × c con ganancia / c da la misma FC, prueba) y ningún valor de D es ancla. (7) y (8) siguen como estaban (`sympathetic_per_debt` en tablas históricas; guardas tautológicas de `hr_structure`, módulo ahora cerrado) | P2I-2AE; revisión adversarial de P2I-2AE; P2I-2AF | No | (3) en el paquete de calibración numérica de la FC; (7) en el próximo paquete que recongele `clinical_core`; (8) no se corrige (registro cerrado) |
| TD-94 | Núcleo en sombra · FC | **Parcialmente resuelta (2026-10-29, P2I-2AG; P2I-2AI).** P2I-2AI: el punto (3) se atiende por decisión docente: cada caso toma su propio par existente (deuda, entrega) con la regla de orden, sin leer la FC, y su intrínseca propia (60 / 80 / 100, sin aprobar). Con ganancias y techos comunes hay 10 candidatos conjuntamente compatibles con la llegada (informe P2I-2AI); qué FC vería el residente en el minuto 0, el punto (2), sigue en la puerta de migración. P2I-2AG: (4) el término de presión queda DEFERRED para la calibración primaria de la FC (modo `PRIMARY_HR_CALIBRATION`, valor sólo diagnóstico) y sigue en la fisiología común, pendiente del dominio de la presión; (7) **resuelta para la calibración:** `check_hr` y la superficie primaria exigen la intrínseca declarada (`CALIBRATION_REQUIRES_EXPLICIT_INTRINSIC_HR`), y el respaldo en la FC registrada queda sólo fuera de la calibración; (9) **resuelta en parte:** los textos de AC1 y la descripción de `arrival_sympathetic_drive` en `calibration.REGISTRY` se actualizaron, y `gi_reference.FACULTY_DECISIONS` todavía lo lista. Además: con intrínseca y ganancias comunes, ningún candidato reproduce las dos llegadas registradas dentro de ±5 lpm (misma fisiología de llegada, ventanas disjuntas); es decisión docente, no deuda. Texto de P2I-2AF: (1) El rango del techo sinusal, 150 / 175 / 200 lpm, es fisiología general (máximo sinusal del adulto según la edad), no verdad del repositorio: la docencia debe confirmarlo o reemplazarlo. (2) Política de la FC de llegada antes de cualquier integración: el núcleo predice la FC de llegada y ya no reproduce la registrada (desajuste con mediana de −24 lpm en 57m y −12 en 72f sobre el soporte). Qué FC vería el residente en el minuto 0 es un ítem de la puerta de migración. (3) Con ganancias comunes y los mismos niveles de llegada, 57m y 72f reciben la misma FC predicha; la diferencia de 12 lpm entre las registradas sólo puede venir de una intrínseca o de niveles de llegada propios de cada caso. Decisión docente. (4) El término de presión relativa es NEEDS_PRESSURE_DOMAIN_REVIEW (correlación 0,75 con el agudo; descarga el impulso con déficit presente en 457 minutos). En L3, sobre la presión de llegada, cancela la parte de deuda: la taquicardia diferida sólo se ve con la mayor ganancia de deuda (36 de 432 lecturas más de 0,5 lpm sobre la intrínseca en los minutos 90 y 120; umbral de presentación). La condición registrada para conservarlo («si no cuenta dos veces») no se cumple del todo, mientras que el encargo pedía auditarlo: qué texto rige lo decide la docencia (informe, §15). (5) La ganancia aguda por defecto es 0: con el perfil por defecto no hay impulso agudo. Su valor sale del paquete numérico docente. (6) Guardas que no pueden fallar por construcción en `hr_shock` (revisión adversarial): `ACUTE_WITHOUT_DEFICIT`, `NEGATIVE_INCREMENT`, `HR_BELOW_INTRINSIC`, `DRIVE_FALLS_FASTER_THAN_ITS_DECAY` e `INSTANT_NORMALIZATION_AT_HAEMOSTASIS` (la misma igualdad exacta que TD-93(8), vuelta a congelar). Con ellas, `patient_like` y las invariantes 5 (ganancia × D(T*) > 0 tras filtrar ganancia y D positivas) y 7 son casi vacías. El veredicto descansa en la reconstrucción exacta, las sondas y las invariantes 1–4 y 8–12. La FC visible tras la adecuación la describe el §9 del informe. (7) Sin intrínseca declarada (el golden; valor por defecto de P2E-1), `intrinsic_sinus_rate` es la FC registrada, así que la taquicardia registrada queda como piso de la FC sinusal: con la FC registrada 10 lpm menor, el impulso es el mismo y la FC 10 lpm menor durante toda la corrida (prueba). «Sin resto» vale con la intrínseca declarada; `live_audit` y `authored_hr_probe` no ven esta ruta. Es comportamiento previo, el mismo modo de fallo que la docencia rechazó para el resto. (8) `sinus_rate_reserve` detiene el núcleo si la base sinusal está en el techo provisional (175) o por encima. Sin intrínseca declarada, una llegada sinusal a 180 lpm se detiene (prueba). No afecta a GI (124 / 112); es un bloqueo de generalización que depende de un techo no aprobado. (9) Textos que quedaron atrás: AC1 en `calibration.FROZEN_RULES` dice que la llegada reconstruye exactamente la observación registrada, y `check_arrival_reconstruction` ya no compara la FC. `calibration.REGISTRY` y `gi_reference` (banda y `FACULTY_DECISIONS`) todavía presentan `arrival_sympathetic_drive` («FC de llegada menos intrínseca») como entrada docente, cuando desde P2I-2AF es sólo un dato informado | P2I-2AF; revisión adversarial de P2I-2AF | No | (1), (3) y (5) en el paquete de calibración numérica de la FC; (2) y (7) en la puerta de migración o con una decisión docente sobre la intrínseca por defecto; (4) en el paquete del dominio de la presión; (6) no se corrige (módulo congelado), se declara; (8) con la decisión sobre el techo; (9) en el próximo paquete que recongele la calibración |
| TD-95 | Núcleo en sombra · severidad de llegada | **Declarada (2026-10-29, P2I-2AI, revisión adversarial).** Textos y comprobaciones de `clinical_core/arrival_severity.py`, congelado (`805eff4e…`), sin efecto en el registro: (1) `severity_reads()` sólo recorre los nombres que leen directamente `pair_values`, `case_pairs`, `admissible` y `_level`; no sigue las llamadas (`gi_reference.case_bands` construye también las bandas de FC del caso). Lo que prueba que la FC no entra son dos pruebas: las bandas leídas son sólo `arrival_oxygen_debt` y `arrival_delivery_ratio`, y el orden no cambia con la FC registrada + 50 lpm. (2) En el veredicto, `explicit_intrinsic` y `common_gains` son `True` literales, `pressure_deferred` compara una constante y `no_regression` repite la equivalencia sin evaluar la FR. En `classify`, `adequate_through_120` y `fd04_05_evaluated` casi no pueden fallar tras el filtro L3 (heredado de P2I-2AD). (3) `TRAJECTORY_RULE` dice «else the run stops»; el código bloquea vía el veredicto y no se detiene. (4) La mediana de las distribuciones es la superior con n par (`values[n // 2]`, convención heredada de `hr_primary`). Corregirlos cambia el digest congelado | revisión adversarial de P2I-2AI | No | En el próximo paquete que recongele `clinical_core` |
| TD-96 | Núcleo en sombra · paquete de observables de la FC | **Declarada (2026-10-29, P2I-2AJ, revisión adversarial).** En `clinical_core/hr_observables.py`, congelado (`2437e1b1…`), sin efecto en el registro: (1) `run()` comprueba la reutilización unidad por unidad sólo con demanda 1,0 (digest de P2I-2AI); con 0,9 y 1,1 compara conteos, y la clasificación CURRENTLY_COMPATIBLE es «al menos un sobreviviente». Las comprobaciones extra de P2I-2AI (estadística, representantes, relecturas) se definieron con 1,0. Lo cubre ahora una prueba que recertifica 1,1 sobre la fuente completa (digest de unidades fijado). (2) `dependency_digest()` excluye enteros `lactate_slice.py` y `decision_pack.py` (cuyos cambios eran sólo una tupla, verificado sobre git) y no cubre archivos fuera de `clinical_core` (motor heredado, casos). (3) La comprobación `common_gains` del veredicto es tautológica (`isinstance`); la comunidad de las ganancias la garantiza la estructura de `surface`. Corregirlos cambia el digest congelado | revisión adversarial de P2I-2AJ | No | En el próximo paquete que recongele `clinical_core` |
| TD-97 | Núcleo en sombra · filtro de envolventes de la FC | **Declarada (2026-10-30, P2I-2AK, revisión adversarial).** En `clinical_core/hr_envelope_filter.py`, congelado (`31f09265…`), sin efecto en el veredicto: (1) `counts.CASE_TRUTH_REJECTION.lactate_survivors` toma la cifra de demanda 1,0 de P2I-2AJ (25 613) para todas las demandas; con 1,1 son 8631. El informe lee ahora la cifra de cada demanda del registro de P2I-2AI. (2) La regla del veredicto nombra la igualdad con `hr_shock.full_run` con demanda 1,0, pero `validate()` compara con `hr_observables.full_run`. Se cumple por transitividad (P2I-2AJ) y por una prueba nueva. (3) `_survivor_task` vuelve a correr L3 por cada punto de cristaloide y en los dos casos (la mitad de sus corridas sobra), y `hr_post_processed` cuenta sólo las reconstrucciones de techo primario. (4) `verdict()`: `common_gains_by_construction` y `envelopes_hold` no pueden fallar por construcción. Corregirlos cambia el digest congelado | revisión adversarial de P2I-2AK | No | En el próximo paquete que recongele `clinical_core` |
| TD-98 | Núcleo en sombra · presión y tono vascular | **Declarada (2026-10-30, P2J-1).** P2J-1 hace la presión proporcional a gasto × tono (`derived.arterial_pressures`); las ganancias 45 y 25 y la rodilla quedan en el perfil sin leerse. Quedan atrás: (1) textos y bandas que todavía presentan esas ganancias y la rodilla como activas o como decisión docente: `calibration.REGISTRY` (bandas 35/45/55, 15/25/30 y 0,3/0,5/0,6), el grupo «pressure» y las reglas PR1–PR3 (ahora se cumplen por construcción), las notas de `gi_reference.INVENTORY` («pressure gains and knee», el límite de presión de pulso) y los ítems del paquete P2G (`decision_pack`). Cambiarlos cambia el congelamiento de calibración (`22bd65e4…`). (2) Los `run()` de P2I-2AJ y P2I-2AK, cerrados, ya no corren tal cual: su guarda interna de dependencias ve `derived.py` y `shadow.py` cambiados. Sus registros siguen valiendo por la prueba de P2J-1 (fuera de las sentencias declaradas, ambos árboles sintácticos son los de P2I-2AK; `pressure_tone.pressure_only_sources`), y la reproducción en vivo de la demanda 1,0 de P2I-2AK pasa. (3) `hemodynamic_probes` (P2I-2Q, histórico) calcula en vivo la relación nueva; su registro conserva la vieja, y la prueba lee el hallazgo del registro. (4) En `clinical_core/pressure_tone.py`, congelado (`92aa42cb…`): `hr_feedback_deferred` compara una constante; `candidate_surface_explicit` descansa en constantes más las sondas P5; las presiones registradas posteriores se buscan sólo en el inventario de `gi_reference` (el banco no trae otra observación); la regla 7 (paso de la PAM en el minuto de hemostasia) es laxa, y el contexto de déficit y D viene de seis unidades de muestra. (5) La atribución de conciencia de `shadow.py` lee `sbp_per_pressure_deficit` para describir la relación del motor heredado, que el núcleo ya no usa. (6) Sin respuesta del tono, la presión sigue al gasto: tras la reanimación supera la de llegada (PAS 133–136 en la fisiología conservada; hasta 330 en extremos de la exploración sintética de P2I-2U) y sin tratamiento cae sin compensación (PAS 44 en 57m a los 120). Es decisión docente, no deuda de código. (7) Revisión adversarial de P2J-1, en el módulo congelado: (a) `outside_digest` excluye toda sentencia de nivel superior que nombre una declarada y no mira el cuerpo de `arterial_pressures`, así que una sentencia nueva podría esconderse ahí. Las guardas de P2I-2AJ y P2I-2AK fijan además los hashes de `derived.py` y `shadow.py` tal como los dejó P2J-1 (pruebas). (b) `classify_mapping` sólo mira la cuadrícula de 0,002 y el 0,5, aunque `MAPPING_RULE` dice «anywhere». La relación actual queda fijada por pruebas también fuera de la cuadrícula. (c) `tone_paths` cuenta `ChannelDelta(Channel.T, …)` como lectura. Una prueba nueva exige que sólo `state.py` e `integration.py` nombren `Channel.T`. (d) Las direcciones 1–4 y 8 se cumplen por construcción (la identidad PAM = PAM de llegada × gasto × T, con T = 1); también `arrival_reconstruction`, la lista `changed.unchanged` y los literales `cartesian_sweep` y `legacy_read`. Sólo 5 y 7 prueban trayectorias. (e) `DEPENDENCY_RULE` habla de dos perfiles de FC, pero la variante «default» sólo cambia la intrínseca: las corridas base ya usan el término de presión 1,0. (f) `pressure_supremum_over_tone` (1 / a) supone T sin cota; con la guarda T ≤ 3 el máximo es 3 / (1 + 2a). (g) Los digests de `ast.dump` dependen de la versión de Python: desde 3.13 las guardas fallarían, siempre cerradas. (h) La entrada «approved» de P2J-1 en `shadow.DECISIONS` sostiene la clasificación del golden; cubre la dirección que pidió la docencia, no la forma, que está por confirmar. Es decisión docente. Corregir (a)–(f) cambia el digest congelado | P2J-1; revisión adversarial de P2J-1 | No | (1) en el próximo paquete que recongele la calibración; (2), (4) y (7a)–(7g) no se corrigen (módulos congelados): se declaran, y (7a)–(7c) quedan cubiertas por pruebas; (6) y (7h) con la decisión docente sobre la relación y una respuesta del tono |
| TD-99 | Núcleo en sombra · tono vascular dinámico | **Declarada (2026-10-30, P2J-2).** P2J-2 añade la respuesta común del tono (`deficit_to_tone_gain`, 0 por defecto) y su módulo de análisis congelado (`baa2ee12…`). Quedan atrás: (1) la composición con otro escritor de T (un vasopresor, un módulo de enfermedad) no está decidida: el integrador falla cerrado si coincide con la respuesta encendida. (2) `vascular_tone._fd_task` cuenta los candidatos que conservan FD-LAC y la adecuación L3, pero descarta qué regla falla; el informe lo decodifica con un script fuera del congelamiento (sólo FD-LAC-06 de 72f en L2). (3) La sensibilidad a `a`, FD-LAC con a = 0,1 y 0,5 y la FC se leen en la muestra de 3 unidades por demanda. (4) El registro (4 MB) se escribe en JSON compacto. (5) Cada cambio de `vascular_tone.py` deja obsoleto el corte P2I-1 (su digest incluye todo `clinical_core` salvo los informes). (6) Las pruebas AST de `derived.py` e `integration.py` (y las de P2J-1) dependen de `ast.dump`, que cambia con la versión de Python. (7) El tono sigue al déficit sin retraso y está normalizado a la llegada: T < 1 en cuanto s < s0, y s0 sale de un nivel de aporte de llegada sin aprobar. Un término de memoria, una constante de tiempo u otra referencia del tono es decisión docente, no deuda de código. (8) Revisión adversarial de P2J-2: (a) la prueba AST de P2J-2 exime enteras las sentencias declaradas (`CoreProfile`, `PARAMETERS`, `step`, el import de `.derived`). Lo cubren los pins de bytes `P2J2_SOURCES` y una prueba nueva que compara cada sentencia, sin lo del tono, con su AST en P2J-1. (b) El `run()` cerrado de P2J-1 ya no corre tal cual: `pt.freeze_digest()` y `pt.outside_unchanged()` ven `derived.py` cambiado, y `tone_paths` ve el escritor nuevo. Su registro sigue valiendo por `vascular_tone.p2j1_sources` (prueba). (c) El comentario de contracción en `CoreProfile.__post_init__` («slope below g x a») vale en el intervalo alcanzable, T ≥ 1 / (1 + g·s0); `FEEDBACK` lo dice bien. Corregir el comentario cambia el digest congelado. (d) La reconstrucción supone la regla de colapso apagada (el colapso lee el gasto, que depende de T); lo está en todas las corridas de P2J-2. (e) `reference_equals_p2j1` es una identidad (caché × PAM de llegada) y `pressure_to_hr_deferred` compara una constante; ninguna de las dos puede fallar en la práctica | P2J-2; revisión adversarial de P2J-2 | No | (1) cuando se autorice un segundo escritor de T; (2)–(6) y (8) se declaran (módulo congelado), y (8a) queda cubierta por pruebas; (7) con la decisión docente |
| TD-100 | Núcleo en sombra · filtro de presión y tono | **Declarada (2026-10-30, P2J-3).** P2J-3 filtra la superficie de P2J-2 con las envolventes docentes A–I, sin cambiar el núcleo (módulo congelado `611e1702…`). Quedan atrás: (1) la regla de identificabilidad cuenta como «envolventes» todas las reglas salvo I (también G, H y la estructural). (2) Los minutos de comparación de C, D y E son el final de cada intervención y el 120; otros minutos no se juzgan. (3) La FC diagnóstica repite L1, L3 y los contrafactuales de P2I-2AK, pero no L2 ni los observables de cristaloide. (4) Cada cambio de un módulo de análisis no informe deja obsoletos el corte P2I-1 y los registros que lo citan. (5) La ganancia de tono sigue sin identificar dentro de [0,25, 1], y las envolventes tampoco distinguen g = 0: es decisión docente, no deuda de código. (6) Revisión adversarial de P2J-3: (a) seis de las nueve comprobaciones del veredicto no pueden fallar en la rama READY (constantes, `units_equal` literal, `fd_lac_region_nonempty` implícita en los supervivientes, G por construcción para g ≤ 1, H exacta por la fórmula, guardia de T inalcanzable); (b) una corrida detenida o una fila sin pulso hace caer la evaluación (índice 120) en vez de contarse como SIMULATION; (c) la identificabilidad compara recuentos y no conjuntos, la clase global elige el caso más favorable y el compuesto presión / gasto está asignado a mano; (d) g = 0 y su FD-LAC se recalculan en cada pasada de poscarga sin leerse; (e) el texto de G menciona sondas sintéticas que P2J-3 no tiene; (f) `BAROREFLEX_NEXT` pide ambas demandas o una declaración docente, aunque la robustez de demanda no es criterio | P2J-3; revisión adversarial de P2J-3 | No | (1)–(4) y (6) se declaran (módulo congelado; corregir (6) cambia el digest); (5) con la decisión docente sobre una envolvente que distinga la ganancia, si se quiere |
| TD-101 | Núcleo en sombra · barorreflejo directo | **Declarada (2026-10-30, P2J-4).** P2J-4 añade el barorreflejo directo al núcleo (apagado por defecto) y recertifica la FC (módulo congelado `81ab565e…`). Quedan atrás: (1) el clasificador de interacción con las combinaciones latentes omite las que no sobreviven en ningún punto; según el texto de la regla, a demanda 1,0 es COUPLED y no UNCOUPLED. (2) Cada unidad valida contra el núcleo un solo punto del barorreflejo y una sola combinación (en rotación); el resto se reconstruye con la misma función del núcleo. (3) B3 y B4 dan la señal y la contribución sin saturar desde la sangre en caché de P2J-3, no la FC saturada. (4) El perfil común conserva el término de presión relativa (1,0) con el barorreflejo apagado, para no mover los goldens; nunca convive con el barorreflejo. (5) La llegada ±5 decide casi todo el recorte: la región superviviente (MAP_set, ganancia) depende del margen de llegada de cada combinación latente; ampliarla pide decisión docente sobre la malla latente o la tolerancia. (6) El rechazo por E con ganancia 1,5 es una interacción tono × barorreflejo tras la adecuación: es decisión docente, no deuda de código. (7) Revisión adversarial de P2J-4: (a) la validación rota con un mismo índice la combinación y el punto, y cubre 12 de 24 y 36 de 108 pares (una prueba cubre todos en una unidad por caso y demanda); (b) la prueba AST retira sentencias enteras por mención (una prueba fija lo retirado y la unicidad de los nombres); (c) `sign_violations` y `old_term_retired` no pueden fallar; (d) `by_tone` omite demandas sin supervivientes; (e) las desviaciones de hipoxemia e hipoglucemia pueden restar parte del barorreflejo antes del `max(0)` en familias futuras; (f) la trayectoria de estados de L3 se recalcula por duplicado. (8) La identificabilidad junta ambas demandas: leída por demanda, a 1,0 la ganancia queda acotada a ≤ 0,5 y la recomendación sería ONE_MORE_BAROREFLEX_DECISION | P2J-4; revisión adversarial de P2J-4 | No | (1)–(4) y (7) se declaran (módulo congelado; corregir (1) o (7) cambia el digest); (5), (6) y (8) con decisión docente |
| TD-102 | Núcleo en sombra · FR e impulso ventilatorio | **Declarada (2026-10-31, P2K-1).** La auditoría de la FR (módulo congelado `a3f098de…`, núcleo sin cambios) deja: (1) la concentración de lactato manda sobre la FR como sustituto de la acidemia (BIOMARKER_PROXY_REQUIRES_REFACTOR), con la ganancia heredada del motor GI; (2) D llega a la FR sólo por el lactato; (3) W es una construcción mixta (definida como ventilación, leída como impulso o carga), sin escritor GI ni salida de ventilación efectiva; (4) no hay pH, pCO2, HCO3 ni carga ácida en el estado; (5) no hay VNI ni ventilación mecánica; (6) el paquete P2G mantiene una copia offline del reparto de la FR (`decision_pack.rr_parts`) que debe cambiar junto con ella; (7) la comparación congelada de demanda no encontró unidades comunes (los puntos del lado lactato difieren entre demandas); una prueba la complementa. Tras la revisión adversarial: (8) el oxígeno y la hipoxemia llegan a la FR de forma indirecta (SpO2 → aporte → déficit → D → lactato), y el texto congelado del módulo dice «SpO2 only»; (9) R3 y R4 no son idénticos a los 120 min; (10) las comprobaciones congeladas de las direcciones 8 y 2, la sonda hipoxémica y el veredicto no pueden fallar (se complementan con pruebas); (11) la dirección 1 depende de la semántica de W y la 3 supone que la misma D es la misma necesidad; (12) los canales L, G y N existen y ni la FR ni la SpO2 los leen; (13) clases inconsistentes (déficit y demanda frente a D; techos como VALID_CAUSAL_PATH; el corte sin pulso no figura); (14) la búsqueda de lectores de W es sólo por glob y el texto a mano del informe no tiene prueba; (15) la carga ácida propuesta es isomorfa a D → lactato si no se distingue, y la demanda puede contarse dos veces | P2K-1 | No | (1)–(5) con decisión docente sobre la estructura mínima (carga ácida, CO2, W, soporte); (6) cuando cambie la FR; (7) se declara; (8)–(13) corregidos en el texto del informe y de §46, sin tocar el módulo congelado; (14) el contenido de las tuplas queda fijado por hash; (15) al diseñar (1) y (2) |
| TD-103 | Núcleo en sombra · carga ácida y ventilación | **Declarada (2026-10-31, P2K-2).** La fisiología ácido-base candidata (congelamiento `23aa0a38…`) está en el núcleo y apagada por defecto: (1) el perfil por defecto conserva la FR de P2K-1 (lactato como sustituto) para el golden y los registros cerrados; (2) la FR intrínseca y el gas de llegada son entradas candidatas de las anclas, fuera del registro de parámetros de caso y de la compuerta de migración; (3) el mapa FR → W es proporcional (volumen corriente constante), sin quimiorreflejo de CO2: con FR intrínseca 12–16 la PaCO2 en reposo implícita es hipercápnica; (4) k y τ del ácido no son identificables sin observaciones de autor posteriores a la llegada; (5) la regla congelada de identificabilidad clasifica por separado la ganancia y la FR intrínseca, que la llegada sólo restringe juntas; (6) la columna «deficit» de las tablas de P2K-1 era la fracción del déficit sobre la demanda; (7) la prueba AST acepta, dentro de las sentencias cambiadas, sólo comprobaciones que lanzan un error o actúan bajo exactamente `acid_base_active(profile)`, y fija por digest todo lo insertado (revisión adversarial: antes no lo hacía); (8) la eficiencia es constante en una corrida (no puede variar dentro de ella) y el canal W (C7) queda reservado sin guarda | P2K-2 | No | (1)–(2) cuando la docencia adopte la fisiología (encargo propio: golden, registros, migración); (3)–(4) con decisión docente (§13 del informe); (5)–(8) se declaran |
| TD-104 | Núcleo en sombra · ventilación efectiva | **Declarada (2026-10-31, P2K-3).** La ventilación efectiva candidata (congelamiento `38e30b84…`) vive en `clinical_core/ventilation.py`, que ningún paso del núcleo lee: (1) `derive()` informa la FR y `derived.respiration` conserva el W de P2K-2 (W ∝ FR), sólo para reproducir su registro cerrado; una integración tendrá que adoptar uno explícitamente; (2) la ganancia ácido → ventilación es un parámetro de `VentilationCandidate`, fuera de `CoreProfile`; (3) la demanda de W es relativa a la basal del paciente (BASELINE_RELATIVE), pendiente de confirmación docente; (4) con eficiencia 1 y demanda basal la FR y la PaCO2 de las trayectorias GI se mueven siempre en sentidos opuestos: la disociación sólo aparece en las sondas sintéticas; (5) sin volumen corriente, espacio muerto, mecánica ni fatiga explícitos (FUTURE_RESPIRATORY_GENERALIZATION); (6) en las trayectorias certificadas, R3 y R4 casi coinciden a los 120 min, así que sus observables no se separan a esa hora; (7) `paco2_reference_mmhg` cambia de papel en la candidata: en P2K-2 era el respaldo de la PaCO2 de llegada cuando el caso no la declara; aquí es la PaCO2 con W = 1, y la PaCO2 de autor sólo filtra la llegada (revisión adversarial B5) | P2K-3 | No | (1)–(3) y (7) cuando la docencia adopte la fisiología (encargo propio); (4)–(6) se declaran |
| TD-105 | Núcleo en sombra · filtro de envolventes respiratorias | **Declarada (2026-10-31, P2K-4).** El filtro docente A–I (módulo congelado `638b64f6…`, núcleo sin cambios) deja: (1) con la referencia HCO3 24, el mapeo lineal de P2K-3 (W = 1 + ganancia × carga) da un pH monótono decreciente en la carga sólo si la ganancia es ≤ 1/24 ≈ 0,042; con 0,05 y 0,06 la compensación supera a la completa a cargas bajas (el pH sube con la carga por debajo de 2,0 y 3,7 mEq/L; ≤ 0,015 de pH en estos casos), algo que una familia con cargas ácidas pequeñas notaría; en esa zona la regla «empeoran ambas» de E y F (más carga y menos pH) no puede dispararse, y ningún criterio prueba la dirección del pH (revisión M1, M2: para un próximo congelamiento, definir el empeoramiento por la carga y añadir un recuento diagnóstico de la dirección del pH); (2) la ganancia de ventilación no es identificable con estas envolventes (sobreviven 0,03–0,06 por igual); (3) el contrafactual F de R3 (R3 sin GR) es nuevo, validado contra el núcleo sólo con demanda 1,0 en el registro; `blood_state_differs` incluye `shed_ml`, que ya usa `bleeding_differs`, y `r3r4_class` no comprueba el déficit nulo que la docencia da como condición (revisión L2, L5); (4) los conteos de candidatos completos pesan por igual factores que ninguna regla lee; los observables se resumen sobre entradas únicas | P2K-4 | No | (1) **cerrado en P2K-5 (TD-106)**: la docencia exigió la monotonía, soporte 0,03–0,04; (2)–(4) se declaran |
| TD-106 | Núcleo en sombra · cierre de la monotonía respiratoria | **Declarada (2026-11-01, P2K-5).** Cierra el punto (1) de TD-105: la docencia exigió la monotonía y la regla analítica (g ≤ 1/HCO3_referencia) deja 0,03 y 0,04; la señal de tratamiento corregida resuelve la M1 en la regla (una carga mayor es empeoramiento) y define las marcas de paradoja de la M2, inalcanzables con 0,03 / 0,04, sin recuento sobre lecturas reales. Quedan: (1) el umbral crítico es 1 / HCO3 a carga cero, que coincide con 1/24 sólo si el HCO3 de autoría del caso no supera la referencia; una familia autorada por encima tendría un umbral menor (pregunta de generalización); (2) HCO3_referencia 24 y PaCO2_referencia 40 siguen provisionales; (3) la semántica corregida no se recalculó lectura por lectura: su alcance nulo sobre la región retenida se prueba con el registro de P2K-4 (ninguna lectura de superviviente con perfusión peor) y la monotonía estricta; no se recuentan las lecturas «mejora la perfusión, la señal respiratoria no» de la región retenida; (4) los conteos R3 / R4 de P2K-4 quedan como cota, no recalculados; (5) el modelo es mínimo (respiración espontánea, compensación ácida): EPOC, asma, hipoventilación por opioides, neumonía, edema pulmonar y ventilación mecánica lo pondrán a prueba; (6) revisión M-1: la regla congelada («una carga mayor es empeoramiento, haga lo que haga el pH») va más allá del texto docente y alcanza a 0,03 / 0,04 en el hueco de tolerancia (diferencias de carga < ~10⁻⁵ mEq/L con perfusión peor), sin efecto hoy; (7) revisión M-3: el criterio `extreme_acidemia_carried` es tautológico (la igualdad con P2K-4 la fija una prueba); (8) revisión L-2: 0,04 está al 96 % del umbral, admisible sólo con HCO3_referencia ≤ 25 | P2K-5 | No | (1) se decide al generalizar a otra familia; (6) decisión docente; (2)–(5), (7), (8) se declaran |
| TD-107 | Núcleo en sombra · conciencia y respuesta neurológica | **Declarada (2026-11-01, P2L-1).** La auditoría estructural (segundo congelamiento `f3ec29e6…`, desviación declarada tras la revisión adversarial; núcleo sin cambios) deja: (1) N es un marcador sin uso (sin escritor clínico ni lector) y su definición declarada mezcla depresión farmacológica y lesión primaria; (2) la conciencia observable lee sólo el piso de autoría y las escaleras de PAS y SpO2 adoptadas de `family_engine` (artefactos heredados; la PAM llega por la PAS), y el piso es una fuga semántica sin recuperación; (3) con la respuesta del tono, el déficit efectivo y la demanda llegan al nivel con el signo invertido (más déficit, más PAS, menos deterioro leído); la glucosa, el pH, la PaCO2, D y N no llegan; (4) una PAM más un déficit sumados contarían dos veces el shock de bajo gasto; la SpO2 no se cuenta dos veces en el rango de su escalera, pero el déficit sistémico no ve la hipoxemia cerebral; (5) no existe memoria común: si la docencia confirma que el estado mental se recupera más despacio que la fisiología, falta un estado F (distinto de N y de D) o un retraso en la capa de observación; D cubre sólo agresiones por déficit; (6) la hipercapnia compensada es representable a la llegada, pero no hay compensación renal durante el encuentro | P2L-1 | No | (1)–(5) decisión docente estructural antes de cualquier calibración numérica; (6) familia respiratoria |
| TD-108 | Núcleo en sombra · arquitectura de la encefalopatía sistémica | **Declarada (2026-11-01, P2L-2).** La arquitectura común queda lista (`COMMON_CONSCIOUSNESS_ARCHITECTURE_READY`, congelamiento `970db00d…`, núcleo sin cambios), pero sin números: (1) las doce cotas de las seis señales agudas (normal, grave) y la forma de la rampa están sin valor (UNMAPPED), y la PAM absoluta o relativa a la autorregulación es una decisión pendiente; (2) tau_subida y tau_aclaramiento de la memoria F están sin valor (UNSET), con una sola memoria para todas las agresiones; (3) no hay correspondencia entre la alteración I y una categoría observada de estado mental; (4) la redacción cerrada de N en `state.py` y el estado «adopted» de las escaleras en `derived.PARAMETERS` son deuda semántica documentada hasta la integración en tiempo de ejecución; (5) la memoria vive en la capa candidata y entra en `CoreState.aux` sólo con esa integración; (6) la depresión farmacológica del SNC queda como modificador futuro; (7) revisión adversarial: con señales sin mapear o no disponibles S vale 0 sin marca de cota inferior (los motivos sólo en `AcuteSignals.reasons`), `ramp` acepta NaN, una `SignalMapping` sin validar con cotas iguales divide por cero, y dos criterios del veredicto usan un escaneo de atributos (las pruebas agregan el escaneo por cadena); (8) interpretaciones pendientes: «suficientemente grave» = cota normal y F acotada por el pico agudo, F0 a la llegada (contradicción con la estructura mínima de P2L-1), lectura de la acidemia (pH total o componente metabólico) y su memoria propia por tau_acid, peso relativo PAM / déficit bajo compensación del tono, regla de paro | P2L-2 | No | (1)–(3), (8) decisión docente desde la fisiología general, nunca desde los casos GI; (4)–(5) integración en tiempo de ejecución; (6) familia farmacológica; (7) antes de cualquier uso de la conciencia candidata con un perfil declarado |
| TD-109 | Núcleo en sombra · seguridad ante colapso y paro | **Declarada (2026-11-02, P2M-1).** La auditoría estructural (congelamiento `c4aa95f6…`, núcleo sin cambios) deja: (1) la regla de colapso P2E-3 existe pero está apagada y lee sólo el gasto: no ve la vasoplejía, la anemia grave ni la hipoxemia arterial; falta reemplazar su entrada por una señal común de no viabilidad (máximo de la falla de presión de perfusión y de aporte de O2, y la oxigenación arterial si se decide); (2) el perfil admite un límite que produce paro en un minuto, y el repago es opcional: minutos críticos aislados acumulan hasta la transición; (3) con pulso es representable una PAM de ~2 mmHg (el pulso es semántica de ritmo); el gasto en el cero numérico detiene la corrida en vez de producir paro; (4) el ROSC no está modelado (dos guardas explícitas); (5) las cotas de las señales, el piso de persistencia y la selección del ritmo terminal están sin valor (UNSET); (6) la acidemia no llega a ninguna entrada; (7) revisión adversarial: el criterio de P2E-3 lee la carga y no la severidad del minuto, de modo que una carga vieja (un contribuyente movió el ritmo el minuto del criterio, o un ROSC futuro) para a un paciente con gasto normal, y el repago no lo evita: falta la tercera invariante, o un contador de minutos consecutivos; con el déficit como entrada la carga se parece a una D con umbral; el flujo puede fallar solo dentro de las guardas (premisa por confirmar); la guarda de P deja un pulso con PAM ~9 mmHg; la tercera entrada justificada es el contenido de O2 y no sólo la SpO2; falta la señal nula a la llegada; dos criterios congelados se apoyaban en la elección de las sondas (no se recongeló: decisión docente) | P2M-1 | No | (1)–(2), (5)–(6) decisión docente desde la fisiología general, nunca desde los casos GI; (3) capa de observación y decisión docente; (4) paquete futuro de reanimación |
| TD-110 | Núcleo en sombra · capa común de seguridad ante colapso | **Declarada (2026-11-03, P2M-2).** La capa común queda lista para generalizar (`COMMON_COLLAPSE_SAFETY_ARCHITECTURE_READY_FOR_GENERALIZATION`, congelamiento `5f96f860…`, núcleo sin cambios), pero sin números ni integración: (1) el mapeo de la PAM a falla de perfusión está sin valor (UNSET_CLINICAL_MAPPING) y la forma lineal de la rampa es provisional; (2) la falla de aporte es el déficit efectivo normalizado, sin umbral de inicio (si hace falta uno es decisión docente) y dependiente de la reserva de extracción; (3) τ de la carga, el límite terminal y el piso de no viabilidad actual están sin valor (UNSET), con una sola τ para acumular y repagar; (4) el fenotipo terminal está sin decidir (TERMINAL_RHYTHM_PHENOTYPE_UNSET); (5) la transición de prueba usa el evento de ritmo guionizado (su procedencia dice «scripted»): la integración necesita la fuente de colapso del núcleo y retirar la regla P2E-3, que sigue apagada en el núcleo; (6) la SpO2 directa queda DEFERRED y el aporte relativo a la llegada no ve la hipoxemia ya presente a la llegada; (7) el ROSC no está modelado (la carga en 0 tras el paro y un candidato que no lee terminal_since lo dejan posible); (8) cinco puntos de P2M-1 quedan SUPERSEDED_BY_P2M2 (TD-109 (2), (7) y la señal nula a la llegada); (9) revisión adversarial: en un minuto con la transición debida, `shadow_step` materializa primero un estado t+1 sin ella, que puede fallar (pulso con gasto 0) donde el orden declarado no falla; la escritura de la carga no queda en el registro del núcleo; el C7 congelado sólo comparaba la señal en un estado dominado por la PAM (reforzado en pruebas); comprobaciones constantes dentro de un criterio; tipos del perfil sin validar; la semántica de `aux.collapse_burden` en `state.py` y `derived.py` sigue siendo la de P2E-3 | P2M-2 | No | (1)–(4), (6) decisión docente desde la fisiología general, nunca desde los casos GI; (5), (9) antes de usar la capa sobre la trayectoria de una familia o en la integración (exige recongelar); (7) paquete futuro de reanimación |
| TD-111 | Núcleo en sombra · migración cardiogénica ACS | **Declarada (2026-11-03, P2N-2).** acs_70f_left_main corre en sombra sobre el núcleo común sin cambios (congelamiento `e7ff21e5…`). Queda: (1) los valores de familia (pérdida isquémica de P, piso, recuperación tras reperfusión, ganancia de congestión) y los candidatos de llegada (reserva de bomba, razón de aporte, D, exceso de lactato, FC intrínseca) sin aprobar; (2) la FC de llegada común (91,8 con la intrínseca media) bajo la autorizada (112); la intrínseca sola llega a 111,8 en su borde superior (POSSIBLE_COMMON_CORE_GAP: mapeo de caso o ganancias comunes); (3) el lactato bajo isquemia baja con el k_LD medio y sube sólo con los dos superiores: incertidumbre común que la segunda familia ayuda a discriminar; (4) L no tiene camino a G / SpO2 ni a la mecánica respiratoria (EXPECTED_RESPIRATORY_FAMILY_EXTENSION), y la VNI no está modelada; (5) una bomba deprimida no congestiona por el acoplamiento común, ni con 4000 mL (posición de precarga 0,77 bajo la rodilla 0,85), y la reserva de bomba de llegada no actúa en ningún curso: la disfunción de llegada actúa sólo por la razón de aporte (POSSIBLE_COMMON_CORE_GAP, decisión común pendiente; la familia cubre la congestión con un escritor que no depende del volumen); (7) los papeles de G y W del caso no están representados (extensión respiratoria); (6) la FV heredada a los 120 min queda diferida (LEGACY_FAMILY_EVENT_DEFERRED) | P2N-2 | No | (1)–(3), (5) decisión docente con la fisiología general y más casos de la familia; (4), (7) paquete de extensión respiratoria; (6) paquete de reanimación / eventos de ritmo |
| TD-112 | Núcleo en sombra · generalización a la familia ACS | **Declarada (2026-11-03, P2N-3).** Los escritores de P2N-2 generalizan sin variantes a acs_54m_inferior, acs_52m_de_winter y acs_66f_nonst (ACS_FAMILY_WRITERS_GENERALIZE_WITH_CASE_MAPPINGS; veredicto ACS_FAMILY_GENERALIZATION_PARTIAL; sólo sondas, sin código). Queda: (1) tres reglas de mapeo de llegada sin fijar: el punto de aporte con perfusión preservada, el borde del exceso de lactato dentro de la línea basal y la FC intrínseca fuera de la banda de reposo (bradicardia de 58, taquicardia de 102 sin hipoperfusión); (2) la FC de llegada en el punto medio de la banda falla en los cuatro casos ACS (amplía TD-111 (2)); (3) un solo P y una sola precarga no separan el llenado de la AD del llenado del VI, así que la respuesta del infarto con VD a fluidos y nitratos no es representable sin contradecir la VCI autorizada (COMMON_CORE_STRUCTURAL_GAP); (4) la FR, el pH y la PaCO2 de llegada necesitan un impulso no metabólico; (5) la evolución de la congestión y de los trastornos de conducción carece de verdad autorizada (INSUFFICIENT_AUTHORED_TRUTH) | P2N-3 | No | (1), (2) decisión docente de familia, nunca un residual de SCA; (3) decisión docente antes de un despliegue que enseñe el manejo del infarto con VD; (4) paquete de extensión respiratoria; (5) más verdad autorizada |
| TD-113 | Núcleo en sombra · intercambio gaseoso común | **Declarada (2026-11-03, P2O-1).** El camino L → G → SpO2 → aporte está en el núcleo, apagado por defecto (congelamiento `22bb29b9…`; veredicto COMMON_GAS_EXCHANGE_ARCHITECTURE_READY_FOR_GENERALIZATION). Queda: (1) k (G por L), s (SpO2 por G) y r (pérdida de la respuesta al O2) UNSET, sólo SYNTHETIC_ONLY en sondas; k·s es lo único identificable con un curso de agua pulmonar; (2) una sola G da la misma respuesta al O2 por unidad de G en todas las familias (SINGLE_G_OXYGEN_RESPONSE); (3) no se acredita mejoría por debajo de la llegada (L < 0, G < 0): falta la parte de la alteración de llegada que debe a la congestión; (4) la hipoventilación no baja la SpO2 (ALVEOLAR_GAS_OXYGENATION_DEFERRED), no hay impulso hipoxémico ni PaO2 representada; (5) la mecánica ventilatoria es la eficiencia estática de P2K-2; (6) el término de hipoxemia de la FC (PROVISIONAL) ahora lo alcanza G; (7) el volumen común no genera L en el caso cardiogénico (COMMON_CONGESTION_GENERATION_GAP, la M4); (8) los guardas de los paquetes cerrados leen el núcleo P2N-2 por una vista demostrada (gas_exchange_architecture.p2n2_*), así que un cambio futuro del núcleo debe extenderla; (9) la prueba de inserciones quita líneas enteras y fija el AST sin posiciones: por sí sola aceptaría código en la misma línea o una guarda movida; hoy lo cubre la fijación byte a byte de los dos archivos del núcleo (CORE_AT_P2O1, revisión M1); (10) si la guarda de G (±10) actúa con L → G activo, G deja de ser k·max(0, L) para siempre (debería detener la corrida, como V y Hb); (11) el texto de la guarda de G («no module writes G yet») quedó desactualizado y sale en la traza si actúa; (12) la escalera ADOPTED de conciencia por SpO2 (87 / 80) ahora la alcanza G | P2O-1 | No | (1), (2), (6) decisión docente; (3) paquete de composición de tratamientos; (4), (5) extensión respiratoria siguiente (TAREA 3, decisiones 3–5); (7) paquete de generación común de congestión; (8)–(11) el próximo paquete que cambie el núcleo; (12) decisión docente |
| TD-114 | Núcleo en sombra · generación de congestión y referencia | **Declarada (2026-11-03, P2O-2, auditoría; continúa TD-111 (5) y TD-113 (7)).** La generación cardiogénica de L queda como escritor de familia (decisión B; CONGESTION_GENERATION_STRUCTURE_READY_FOR_FACULTY_DECISION). Queda: (1) un generador común cardiogénico necesitaría un estado de presión de llenado izquierda o un P con lado (la posición de precarga no tiene lado y se ancla en la VCI); (2) el acoplamiento común de sobrecarga no tiene lado: con volumen sobre la rodilla, una P baja congestiona aunque la reserva sea completa (un VD débil más fluidos encharcaría el pulmón); P entra dos veces (escala P^c y falta de reserva) y, por encima de la rodilla, el escritor ACS cuenta otra vez la misma falla de bomba; (3) que no congestione en ACS depende de la fracción de precarga de llegada, no declarada (0,5 por defecto; con 0,7 sí congestiona); (4) no hay mejoría por debajo de la llegada: antes de los tratamientos descongestivos hace falta una cota L_rev por caso (por defecto 0), con crédito sólo en L → G, y decidir el aclaramiento bajo la llegada y si los escritores directos de G pueden bajar de la llegada; (5) al integrar P2L-2, retirar de la conciencia las escaleras ADOPTED de PAS y SpO2 de `derive` (una sola fuente); (6) el quimiorreflejo de la FC (0,02 por punto, umbral 94) es válido pero provisional; (7) una sola respuesta al O2 para todas las familias (requisito futuro de subtipos); (8) con recuperación parcial, el escritor ACS mantiene una fuente de congestión; (9) `congestion_rate` divide por cero si la posición de llegada sobre la curva actual redondea a 1, y el texto de la guarda de L está desactualizado desde P2N-2; (10) la sobrecarga circulatoria por transfusión (regla heredada, pregunta docente del 2026-09-20) es un requisito común que el acoplamiento no produce con volúmenes plausibles | P2O-2 | No | (1)–(3), (6), (8), (10) decisión docente; (4) antes de componer tratamientos descongestivos (el paquete de edema pulmonar); (5) la integración en tiempo de ejecución de P2L-2; (7) antes de migrar juntas la neumonía y el TEP; (9) el próximo paquete que cambie el núcleo |
| TD-115 | Núcleo en sombra · reversibilidad de L y autoridad del escritor | **Declarada (2026-11-03, P2O-3; continúa TD-114 (2) y (4)).** La autoridad del escritor de familia cierra el doble conteo de TD-114 (2) y L_rev da la mejora bajo la llegada de TD-114 (4) (L_REFERENCE_AND_WRITER_AUTHORITY_READY). Queda: (1) TRANSFUSION_OR_VOLUME_OVERLOAD_CONGESTION: TACO, sobrecarga de volumen y congestión renal necesitan una familia; el acoplamiento común sigue disponible sin dueño, sin calibrar; (2) CONGESTION_CLEARANCE_KINETICS_UNSET: τ 240 min provisional, nada lleva una L bajo la llegada de vuelta hacia ella, sin diuréticos ni VNI; (3) DIRECT_G_REVERSIBILITY_DEFERRED: los escritores directos de G no tienen cota reversible; (4) L_rev queda fuera de `CASE_PARAMETERS`, sin fuente `declared` exigida, hasta adoptar L → G; ningún valor aprobado salvo el 0; (5) con la autoridad, `pump_reserve` no actúa en ACS (su banda cita las líneas B); (6) la cota de crédito lee L en `_perfusion`: con G fija, L mueve la SpO2 sólo para negar crédito bajo la llegada; (7) LEGACY_SPO2_CONSCIOUSNESS_LADDER_MUST_BE_DISABLED_ON_P2L2_INTEGRATION; (8) FUTURE_GAS_EXCHANGE_SUBTYPE_REQUIREMENT; (9) TD-114 (9) sigue abierta (división por cero y texto de la guarda de L); (10) TD-113 (10), redeclarada: con L_rev < 0 la guarda de G detiene la corrida; con L_rev = 0 la sigue sosteniendo como en P2O-1, y TD-113 (11) (texto de la guarda de G) sigue abierta; (11) una corrida que empieza fuera de la llegada puede acreditar la G de un escritor directo hasta k × L_rev (NON_ARRIVAL_START_CREDIT); (12) un solo dueño de L por corrida (el segundo se rechaza) y, bajo la autoridad, la L de la familia ya no responde al volumen (un dueño con ganancia 0 suprime toda generación de L) | P2O-3 | No | (1) la familia de sobrecarga; (2) antes de componer tratamientos descongestivos; (3) antes de migrar neumonía y TEP; (4) la adopción de L → G; (5), (6), (12) decisión docente; (7) la integración de P2L-2; (8) antes de migrar juntas neumonía y TEP; (9), (10) decisión docente sobre el alcance; (11) antes de componer corridas que no empiecen en la llegada |
| TD-116 | Núcleo en sombra · edema pulmonar en sombra | **Declarada (2026-11-03, P2P-1; arquitectura satisfactoria, veredicto B).** `pulmonary_edema_58m` migra con un escritor de L de familia sin cambiar el núcleo común. Queda: (1) EXPECTED_RESPIRATORY_FAMILY_EXTENSION: sin impulso respiratorio por congestión o hipoxemia, mecánica, trabajo respiratorio ni demanda de O2 muscular; la FR autoral 38 no se reproduce (núcleo 18,3); (2) VNI_COMMON_EXTENSION_DEFERRED; (3) ARRIVAL_HR_COMMON_GAP, compartida con ACS: FC de llegada 126 frente a 80 con la frecuencia intrínseca de la regla GI; (4) la escalera ADOPTED de SpO2 de `derive` lee 81 % como somnolencia en la llegada (ONE_HYPOXEMIA_CONSCIOUSNESS_SOURCE_ONLY); (5) nitrato: entrada de vasodilatador al tono y a V (NEW_COMMON_MECHANISM_REQUIRED); diurético: proceso sanguíneo de diuresis (NEW_COMMON_MECHANISM_REQUIRED) además de la descongestión de familia; (6) con L_rev = 0 ningún tratamiento descongestivo mejora la oxigenación por encima de la llegada; (7) no hay regla común VCI → fracción de precarga (la VCI llena queda sin valor declarado); (8) MAPPING_DOCUMENTATION_DEBT: la banda de `pump_reserve` de ACS cita las líneas B; (9) `pulmonary_edema_75f` sin migrar; (10) las tasas de progresión y descongestión son FAMILY_CANDIDATE / SYNTHETIC_ONLY, sin calibrar; (11) la acción peligrosa autoral `edema_volume_loading` no se representa: el escritor de familia no tiene término de volumen (FAMILY_WRITER_REQUIRED) y falta una regla VCI → precarga; (12) el texto autoral espera que el soporte pueda «reducirse» (mejora respecto de la llegada), en contradicción con L_rev = 0; (13) sin tratar, la FR común baja (ácido de llegada) y el lactato baja (exceso sin deuda) mientras la SpO2 empeora | P2P-1 | No | (1), (2) la extensión respiratoria mínima; (3) decisión docente común; (4) la integración de P2L-2; (5) antes de componer tratamientos; (6) decisión docente (L_rev por caso o familia); (7), (8) decisión docente; (9) después de la extensión respiratoria; (10)–(12) decisión docente; (13) la extensión respiratoria |
| TD-117 | Núcleo en sombra · impulso respiratorio común | **Declarada (2026-11-04, P2P-2; arquitectura lista).** La FR de P2K-2 es disponibilidad central × FR del impulso excitatorio (ácido + hipoxémico absoluto), con el mapeo y la ganancia hipoxémicos UNSET y la disponibilidad 1. Queda: (1) RESPIRATORY_MECHANICS_EFFICIENCY_GAP / EXPECTED_RESPIRATORY_MECHANICS_EXTENSION: el impulso solo no da FR alta con PaCO2 alta; (2) el mapeo clínico de la hipoxemia y su ganancia; (3) ACID_HYPOXAEMIA_INTERACTION_UNSET y CENTRAL_DEPRESSION_RESPONSE_SHAPE_UNSET; (4) CENTRAL_AVAILABILITY_PER_MINUTE_ROUTE_DEFERRED (la disponibilidad es estática por corrida) y OPIOID_FAMILY_WRITER_DEFERRED; (5) ONE_CENTRAL_DEPRESSION_SOURCE_ONLY: la depresión por W < 0 de la vía P2K-1 debe retirarse al integrar; (6) DRIVE_TO_VENTILATION_SEMANTICS_SPLIT entre P2K-2 y P2K-3; (7) HYPOVENTILATION_TO_OXYGENATION_LINK_DEFERRED (sin gas alveolar); (8) con los términos nuevos activos la PaCO2 de llegada se aparta de la autoral, como con una eficiencia menor: el mapeo de llegada de la familia debe declararlo | P2P-2 | No | (1) evidencia de más familias y decisión docente; (2), (3) decisión docente; (4) la migración del opioide; (5) la integración en tiempo de ejecución; (6) decisión docente; (7) el gas alveolar; (8) cada migración que active el impulso |
| TD-118 | Núcleo en sombra · TEP en sombra | **Declarada (2026-11-04, P2Q-2; migración lista).** `pulmonary_embolism_61m` y `_33f` migran con escritores de familia: obstrucción sobre la P sin lado, G directa y dueño de L con generación cero, sin cambiar la fisiología común. Queda: (1) la magnitud de la banda de V leída del VI hipollenado (0,2–0,5, FAMILY_CANDIDATE); (2) la interdependencia ventricular: con la banda baja el bolo sintético eleva mucho el gasto y el núcleo sin lado no representa el daño del volumen sobre el VD (SIDED_PRELOAD_COMMON_STATE_DEFERRED); (3) MULTI_FAMILY_COMMON_HR_GAP: FC de llegada 132 frente a 95,6 predicha (61m) y 124 frente a 81,9 (33f); (4) la compensación presión → tono falta también en el TEP; (5) la FR de llegada (32 frente a 25,5, o 26,9 con el mapeo sintético): sin espacio muerto, mecánica ni impulso de receptores; (6) la escala de conciencia por SpO2 (ONE_HYPOXEMIA_CONSCIOUSNESS_SOURCE_ONLY); (7) la reperfusión y la anticoagulación sin efecto fisiológico | P2Q-2 | No | (1) decisión docente; (2)–(5) P2R-0 y decisión docente; (6) la integración en tiempo de ejecución; (7) un escritor de reperfusión |
| TD-119 | Núcleo en sombra · mecánica respiratoria común | **Declarada (2026-11-04, P2S-2; arquitectura lista).** El candidato común (apagado por defecto) da a W un solo significado: ventilación alveolar efectiva relativa a la necesidad, desde la FR, la eficiencia mecánica del estado (escribible por familias) y la demanda; PaCO2 = 40 / W, sin ancla de llegada. Queda: (1) ningún valor mecánico clínico ni mapeo de llegada aprobado (las regiones de llegada son diagnósticas y se solapan entre FR intrínsecas distintas); (2) el factor de frecuencia lineal lee la taquipnea normal como E < 1 (GI y SCA); (3) HYPOVENTILATION_TO_OXYGENATION_LINK_DEFERRED: la hipoventilación no baja la SpO2; (4) la FR de llegada sin impulso excitador mapeado: con el candidato encendido la PaCO2 de llegada difiere de la autoral (edema 58m: 35,0 frente a 49 con E de referencia); (5) HR_GAP_DISTRESS_AROUSAL_DOMINANT, hipótesis sin implementar; la señal de carga respiratoria queda sólo diagnóstica, sin lector; (6) el lector P2K-1 de W sigue activo con la fisiología ácido-base apagada (perfil por defecto, golden); (7) revisión adversarial, hallazgo medio: sin una FR intrínseca declarada el candidato toma la FR autoral como referencia de W (un ancla nueva; hoy sin efecto, todo caso comprometido declara 16); (8) con el candidato apagado, una eficiencia de estado distinta de 1 sólo se rechaza con la fisiología ácido-base encendida, e `initial_state` descarta la eficiencia de llegada (`run` lo detecta); (9) la descripción registrada de `paco2_reference_mmhg` quedó desactualizada para el candidato; (10) la serialización por defecto gana tres campos y un auxiliar anterior a P2S-2 no se carga | P2S-2 | No | (1) la migración del asma y decisión docente; (2) y (4) decisión docente con la familia; (3) un paquete de gas alveolar; (5) la auditoría de FC / distrés; (6) el retiro del perfil por defecto, con decisión docente; (7) decisión docente antes de la migración del asma (exigir la FR intrínseca declarada en el candidato, o declararla en el mapeo); (8) y (9) el próximo paquete que toque el núcleo; (10) informada, con precedente (P2K-2, P2I-2T) |
| TD-120 | Núcleo en sombra · asma en sombra | **Declarada (2026-11-04, P2S-3; NOT_READY — COMMON_CORE_BLOCKER_FOUND tras la revisión adversarial; la regla congelada decía READY sobre identidades del mapeo).** `asthma_49m` y `_24f` migran con un escritor de familia que sólo escribe la eficiencia mecánica común, sin cambiar la fisiología común. Queda: (1) COMMON_DRIVE_GAP visible en la llegada: la FR del núcleo es 16 / 21,6 frente a 30 / 34 autorales, y sin el ancla de PaCO2 eso da PaCO2 95,6 / 48,7 y pH 7,03 / 7,25 frente a 51 / 31 y 7,30 / 7,45 (la hipocapnia compensada del 24f no aparece con la FR del núcleo); hace falta un impulso excitador no químico; (2) la parte hipoventilatoria de la hipoxemia del 49m (EXPECTED_ALVEOLAR_GAS_EXTENSION); (3) BRONCHODILATOR_WRITER_DEFERRED y STEROID_ACUTE_PHYSIOLOGY_DEFERRED: el núcleo no tiene la acción y no hay curso autoral posterior; (4) las bandas de llegada se solapan (0,455–0,523) entre FR intrínsecas distintas; (5) HR_GAP_DISTRESS_AROUSAL_DOMINANT: FC predicha 80 frente a 132 / 126, con el β-agonista previo como factor de confusión propio del asma; (6) la conciencia no lee la PaCO2 (P2L-2 no integrado); (7) la mecánica no llega al gasto (sin paro hipercápnico); (8) revisión: casi la mitad del contraste de PaCO2 viene del impulso ácido del 24f; el curso del 24f sin empeoramiento deriva al aclararse su carga ácida; `anchors()` puede emparejar una E con otra FR intrínseca; la banda no usa el flujo pico ni la severidad clínica; constantes presentadas como resultados; una prueba fija el 24f no hipocápnico como invariante | P2S-3 | No | (1) decisión docente (P2T-0 discrimina la señal); (2) un paquete de gas alveolar; (3) una acción de broncodilatador en el núcleo y curso autoral; (4) decisión docente; (5) P2T-0; (6) la integración de P2L-2; (7) decisión docente; (8) el próximo paquete del asma |
| TD-121 | Núcleo en sombra · distrés respiratorio | **Declarada (2026-11-05, P2T-1; COMMON_RESPIRATORY_DISTRESS_ARCHITECTURE_READY, inerte por defecto).** Existe la entrada auxiliar común `respiratory_distress` con su latente de llegada, su escritor aditivo `DistressChange` y dos lectores independientes UNSET (impulso respiratorio antes de la saturación; objetivo simpático con saturación y β-bloqueo). Queda: (1) las dos ganancias, las regiones de llegada y el mapeo WOB → distrés, UNSET; (2) la semántica del ancla de PaCO2 de P2K-2 con un distrés de llegada y la mecánica apagada (revisión, medio: rechazar o incluir el término en el ancla), a decidir antes de cualquier valor; (3) el acoplamiento mecánica → distrés, sólo declarado (UNSET, apagado); (4) SYSTEMIC_STRESS_DEFERRED (dolor, contrarregulación de la hipoglucemia, estrés coronario, fiebre, agitación o ansiedad) y los residuales de FC del SCA, la hipoglucemia y el dolor; (5) WOB_OBSERVABLE_MAPPING_DEFERRED; (6) la magnitud de la composición con el ácido (CLINICAL_COMPOSITION_MAGNITUDE_UNSET; la tensión de la anafilaxia de P2T-0X); (7) revisión, bajos: rechazo por redondeo al deshacer cambios, `initial_state` descarta el distrés (y la mecánica) de llegada, las descomposiciones de FC y FR no muestran el distrés, comprobaciones que pasan por construcción, regiones del WOB comunes a todas las familias, cobertura de la función cerrada de P2S-2 y de 4 de 11 criterios | P2T-1; P2T-1A | No | (1) a (6) decisión docente; (7) el próximo paquete del núcleo que toque el distrés. **P2T-1A (2026-11-05, P2T1A_SEMANTIC_CLOSURE_READY):** (2) resuelto con la opción 1 docente (DISTRESS_REQUIRES_COMMON_MECHANICS_FOR_RESPIRATORY_EFFECT; DISTRESS_IN_ANCHOR = REJECTED); de (7), el rechazo por redondeo dentro del minuto resuelto (L1: `math.fsum` y cota de redondeo binario64). Nuevo: la deriva acumulada entre minutos sigue rechazándose (falla cerrado; cubrirla exige un campo de estado nuevo, decisión docente); cancelaciones enormes y exactas ensanchan la cota; −inf en la función auxiliar |
| TD-122 | Núcleo en sombra · asma con distrés | **Declarada (2026-11-05, P2T-3; ASTHMA_SHADOW_MIGRATION_READY, sin cambios en el núcleo).** El asma cabe en la región común de distrés con k ∈ [1, 2], ρ condicional y d(asthma_49m) = 1 sólo analítico. Queda: (1) escala absoluta del distrés, ganancias, distrés de llegada numérico y mapeo WOB → distrés, UNSET (decisión docente); (2) la parte de la taquicardia que viene del β-agonista (BETA_AGONIST_HR_EFFECT_UNSET) y SYSTEMIC_STRESS_DEFERRED, incluido el residual del SCA, que la región admite hasta 167 % sin forzarlo; (3) HYPOVENTILATION_TO_OXYGENATION_LINK_DEFERRED y CONSCIOUSNESS_INTEGRATION_DEBT; (4) escritor de broncodilatador y cinética del distrés (sólo sondas de dirección); (5) revisión: la regla congelada no lee la banda intrínseca, E ≤ 1, el orden estricto ni `every_carried_k`, comparte un booleano entre dos criterios y evalúa las familias sólo en el ρ medio; chequeos independientes añadidos en las pruebas | P2T-3 | No | (1) y (2) decisión docente; (3) el próximo paquete respiratorio; (4) cuando haya curso posterior autorado; (5) el próximo paquete congelado |
| TD-123 | Núcleo en sombra · enlace hipoventilación → oxigenación | **Declarada (2026-11-05, P2T-5; COMMON_HYPOVENTILATION_OXYGENATION_LINK_READY, apagado por defecto; atiende en sombra el punto (3) de TD-122).** Enlace relativo simétrico ΔPAO2 = −ΔPaCO2/R desde la PaCO2 de llegada del modelo, con transmisión completa a una PaO2 latente y la curva estándar; `respiratory_quotient` UNSET (None) en todo perfil comprometido. Queda: (1) valor clínico de R, UNSET; 0,8 sólo SYNTHETIC_PHYSIOLOGIC_REFERENCE (decisión docente); (2) ODC_PLATEAU_IDENTIFIABILITY_DEBT: con SpO2_base 100 (y en el piso 0) la PaO2 no se identifica y el enlace no mueve la SpO2; sin techo ni épsilon; (3) FIO2_RESPONSE_MAGNITUDE_DEBT: la regla de FiO2 sigue lineal y sin cambios, y satura a FiO2 0,5 en el paciente de sonda; (4) APNOEA_BOUNDARY_UNRESOLVED: sin ventilación alveolar, el enlace falla cerrado (UnresolvedBoundary); (5) CENTRAL_AVAILABILITY_STATE_DEFERRED: la disponibilidad central es constante del perfil, así que la depresión y la reversión opioides en el tiempo necesitan un escritor (migración opioide); (6) HYPOXEMIC_FEEDBACK_LOOP_DEFERRED: el enlace rechaza el impulso hipoxémico; (7) CONSCIOUSNESS_INTEGRATION_DEBT y HYPERCAPNIA_SIGNAL_STRUCTURALLY_SUPPORTED_BOUNDS_NOT_IDENTIFIABLE: la escalera ADOPTED lee sólo SpO2, sin narcosis por CO2; (8) M1 de la revisión: con el enlace, la ruta existente SpO2 → DO2 → déficit → carga ácida → impulso cierra un bucle hacia la PaCO2 y la SpO2 (desfasado un minuto, compensador, sin oscilación) cuando la entrega cae bajo la reserva de extracción; el criterio 8 congelado lo describe como «sin retroalimentación»; (8b) M2: suelo silencioso de SpO2 0 cuando ΔPaCO2 ≥ R × PaO2 latente, sin UnresolvedBoundary, y lectura PaO2 0 de una SpO2_base ya en 0; (9) los perfiles comprometidos de TEP y edema tienen la mecánica apagada y rechazan el enlace (sólo sondas estructurales con la mecánica encendida) | P2T-5 | No | (1), (2), (8) y (8b) decisión docente; (3) un paquete de FiO2; (4) el paquete de colapso / apnea; (5) la migración opioide; (6) un paquete del bucle hipoxémico; (7) el paquete de conciencia; (9) cada migración familiar con la mecánica encendida |
| TD-124 | Núcleo en sombra · opioides y disponibilidad central | **Declarada (2026-11-05, P2U-1; OPIOID_SHADOW_MIGRATION_READY, familia en sombra).** Cierra el punto (5) de TD-123 (CENTRAL_AVAILABILITY_STATE_DEFERRED): la disponibilidad central pasa a estado común escribible (campo auxiliar, ancla de llegada y `AvailabilityChange`, referencia 1 por defecto) y la familia opioide escribe sólo eso; FR, W, PaCO2, SpO2, DO2, D, FC y conciencia siguen por lecturas comunes. Queda: (1) valor clínico de la disponibilidad de llegada, UNSET: se lleva como región `FAMILY_CANDIDATE` por FR intrínseca (35m 0,30–0,50; 67f 0,40–0,67) (decisión docente); (2) STEADY_STATE_W_ARRIVAL_TENSION (revisión R2: afecta a los DOS casos): con la PaCO2 algebraica y la FR intrínseca llevada en 12–20, la eficiencia de llegada se lee sobre la referencia en el 35m (1,16–1,93) y también en el 67f en 16 y 20 (1,31 y 1,64), contra las «respiraciones superficiales» autorales, y restaurar la disponibilidad a 1 da PaCO2 hipocápnica (35m 20,7–34,5; 67f 24,4 y 30,5); salidas posibles, ninguna elegida: FR intrínseca bajo la banda llevada, cinética de CO2 (la llegada no en estado estacionario) o E sobre 1 tal como se lee; (3) NALOXONE_KINETICS_UNSET y RECURRENCE_KINETICS_UNSET: sin curso posterior autorado, las tasas son sintéticas y la recurrencia es sólo la depresión que se reanuda al parar el antagonista; (4) OPIOID_HR_FAMILY_GAP: la FC autoral del 67f (62) queda 1,89 lpm bajo la banda del modelo; no se añadió ningún término opioide de FC; (5) CONSCIOUSNESS_INTEGRATION_DEBT: la escalera ADOPTED lee sólo SpO2, así que el toxídromo (obnubilación, pupilas pequeñas) y la encefalopatía hipercápnica no se separan; N no se escribe; (6) FIO2_RESPONSE_MAGNITUDE_DEBT y el suelo de SpO2 0 de P2T-5 (M2) aplican en la hipoventilación profunda; (7) colapso sólo estructural, sin umbral; (8) el depósito opioide, la dosis y la vía del motor heredado no se mapean (9) revisión R1: la reproducción exacta de la llegada es algebraica (el par disponibilidad / eficiencia reproduce cualquier FR y PaCO2 autoral), así que el criterio 1 prueba menos de lo que su texto sugiere; R3: la dirección de recurrencia se leía en el suelo M2 de P2T-5 y quedó fijada antes del suelo; R4: cuatro booleanos del registro son literales o circulares, y la escalera de conciencia está fija en 2 por construcción (no registra la profundización ni la reversión); bajos: la región de llegada es una curva de un parámetro informada como dos bandas, seis análisis no entran en la regla del veredicto y `_records_only_availability` no mira transiciones, eventos ni demanda; chequeos independientes añadidos en las pruebas | P2U-1 | No | (1), (2) y (4) decisión docente; (3) cuando haya curso posterior autorado; (5) el paquete de conciencia; (6) un paquete de FiO2; (7) el paquete de colapso; (8) cuando la docencia autorice la cinética del fármaco; (9) el próximo paquete congelado |
| TD-125 | Núcleo en sombra · estrés sistémico común | **Declarada (2026-11-05, P2V-1; COMMON_SYSTEMIC_STRESS_ARCHITECTURE_READY, inerte por defecto).** Cierra arquitectónicamente el punto (4) de TD-121 (SYSTEMIC_STRESS_DEFERRED), no sus magnitudes: la FC no respiratoria tiene por fin una entrada común: `aux.systemic_stress` (0 o más, 0 por defecto, sin cota), `Anchors.arrival_systemic_stress`, `provenance.SystemicStressChange` y un único lector del objetivo simpático (`systemic_stress_to_sympathetic_gain`, UNSET), aguas arriba de la saturación y del bloqueo beta; nada respiratorio lo lee. Queda: (1) magnitud clínica de la ganancia, UNSET: ninguna familia la declara y las sondas son SYNTHETIC_ONLY (decisión docente); (2) valores de llegada por caso, UNSET: se llevan como región `FAMILY_CANDIDATE` constreñida por evidencia autoral independiente (glucosa medida, diaforesis, temblor, dolor severo, fiebre, agitación), nunca invertida desde el residual de FC; glucosa `GLUCOSE_CAN_ANCHOR_FAMILY_STRESS_REGION` y temperatura `TEMPERATURE_CAN_CONSTRAIN_FAMILY_STRESS_REGION`, sin mapeo numérico universal; (3) `SYSTEMIC_STRESS_KINETICS_UNSET`: sin escritor de familia no hay tasa de subida ni de resolución, y el núcleo no añade cinética; (4) `PNEUMONIA_STRESS_NOT_SEPARABLE`: fiebre, sepsis, hipoxemia y distrés coexisten en pneumonia_46f / 83m, así que no se propone región; (5) `PAIN_STRESS_COMPATIBILITY_ONLY`: renal_colic_34m no fuerza estrés (FC 94 dentro de la banda intrínseca, diaforesis ausente), así que el dolor justifica un escritor pero no un valor; (6) `ACS_STRESS_REGION_UNSET`: el residual de 20,16 lpm del acs_70f_left_main queda abierto, y cerrarlo con el distrés llevaría la FR a 33,2 contra la autoral 26; (7) sin escritor de familia, el estrés nunca se mueve en ninguna ejecución comprometida; (8) anafilaxia, tono distributivo, epinefrina y conciencia siguen fuera de alcance; (9) revisión adversarial: las siete afirmaciones se confirman sobre el código, pero las guardas propias prueban menos de lo que su texto sugiere: R-F1 la regla de veredicto no consulta `audit()`, S5 ni `carried_debts()`, así que tres secciones presentadas como soporte no condicionan el veredicto publicado; R-F2 `_stress_literals()` sólo ve palabras clave literales (una constante con nombre, una tabla o una fórmula serían invisibles) y su alcance declarado omite PROBE_STRESS, STRESS_GRID y STRESS_STEP, que es lo que el estrés recibe de verdad; R-F3 `every_case_unset` lee la cadena «UNSET» que los propios contrastes escriben, no el ancla; R-F4 `_neutral_band` son dos constantes de `gi_reference.RESTING_HR`, así que `forced_bpm` / `gap_bpm` es aritmética sobre la verdad autoral y el control negativo del cólico renal no puede fallar; R-F5 el guardia de escritores de familia sólo mira `clinical_core/modules`; R-F6 `p2u1_sources` degrada en silencio donde `p2u1_text` levanta; R-F7 la prueba por hash no cubre archivos que no son `.py` (el golden cambió por la entrada nueva del registro de parámetros); R-F8 dos `pass` débiles (la recuperación de la glucosa se lee en el objetivo con suelo; `_moved` no mira `monitor_rate_bpm`); R-F9 el bloqueo por criterio cubría 4 de 8; R-F10 dos constantes muertas. El módulo congelado y el registro no se re-cortaron: se añadieron 9 chequeos independientes en las pruebas (la verificación del modelo en el borde de la banda, el escaneo fuerte de escrituras al estrés en los dos archivos del paquete, el estrés real de cada ancla de contraste, el grep de todo el repositorio por `SystemicStressChange`, el término de hipoglucemia sin suelo, el pinchado de qué secciones condicionan el veredicto y los 8 criterios). Nota: con la cadena de este paquete, la comprobación `SYSTEMIC_STRESS_DEFERRED` de P2T-1 corre sobre un árbol donde el campo no existe, así que ya no puede fallar; lo vivo queda fijado por `representation()` | P2V-1 | No | (1), (2), (4), (5) y (6) decisión docente; (3) cuando una familia declare su escritor; (8) sus propios paquetes (P2W-0 y siguientes); (9) el próximo paquete congelado |
| TD-126 | Núcleo en sombra · tono distributivo común | **Declarada (2026-11-06, P2W-1; COMMON_DISTRIBUTIVE_TONE_COMPOSITION_READY, inerte por defecto).** Responde la pregunta que P2J-2 dejó abierta (cómo componen dos causas sobre T) sin relajar su guardia: el núcleo sigue siendo el único escritor del canal y lo que se añade es la entrada común que faltaba, `aux.vasodilatory_burden` (0 o más, 0 por defecto, sin cota), `Anchors.arrival_vasodilatory_burden`, `provenance.VasodilationChange` y un único lector del objetivo de tono (`vasodilatory_burden_to_tone_gain`, UNSET), que multiplica el objetivo por `(1 + k·b₀)/(1 + k·b)`, normalizado en la llegada; un delta de familia sobre T sigue rechazado y la presión no entra en el camino del tono. Queda: (1) magnitud clínica de la ganancia, UNSET: ninguna familia la declara y las sondas son SYNTHETIC_ONLY (decisión docente); (2) valores de llegada por caso, UNSET: `anaphylaxis_29f` y `anaphylaxis_63m_betablocked` quedan `FAMILY_CANDIDATE / REGION UNSET`, constreñidos sólo por evidencia autoral independiente (periferia caliente o enrojecida con presión baja, relleno lleno, flujo conservado o alto, urticaria, angioedema, exposición), nunca invertidos desde el residual de PAM; (3) `VASODILATION_KINETICS_UNSET`: sin escritor de familia no hay tasa de aparición ni de reversión, y el núcleo no añade cinética; (4) el motor heredado de la anafilaxia queda clasificado `DISEASE_SPECIFIC_BP_AND_HR_EQUATION` (PA 40 mmHg y FC 30 lpm por unidad de severidad, progresión 0,030/min), sin ajustarlo ni reproducirlo; (5) `EPINEPHRINE_EFFECT_UNSET`: sin escritor de tratamiento, la reversión por epinefrina no existe en el núcleo; (6) `PRESSURE_TO_TONE_NOT_REQUIRED_FOR_DISTRIBUTIVE_COMPOSITION` (P2W-0): la compensación sigue leyendo sólo el déficit de oxígeno, y la deuda de presión → tono de TD-118 (punto 4) sigue abierta para SCA y TEP; (7) sin cota clínica del tono: una carga grande aparca T en su guarda 0,1 con el recorte registrado, como cualquier canal; (8) la anafilaxia, la epinefrina y la conciencia siguen fuera de alcance, cada una en su propio paquete; (9) revisión adversarial: las claims estructurales se confirman sobre el código (la ecuación de T sigue agnóstica de familia, un único lector en todo el árbol, el déficit no doblemente contado, el estrés sistémico de P2V-1 no se filtra al tono, el bloqueo beta no lo cambia, el retardo de un minuto se mantiene, ninguna familia certificada cambia por defecto y la prueba de reversión falla en rojo al alterar la composición), y la regla del veredicto sí consulta todas las secciones ejecutables (corrige la R-F1 de P2V-1). Los hallazgos están en la región que las guardas congeladas no visitan y que hoy no corre, con toda ganancia UNSET: R-F2 «el factor nunca pasa de 1» es la rama `b ≥ b₀` (la rejilla de `reader_audit` corre con b₀ = 0); en la rama de resolución `b < b₀`, que la semántica admite, el factor sube hasta exactamente `1 + k·b₀` (k = 1, b₀ = 2 da objetivo 3,0 en b = 0); R-F3 la guarda de ganancia de `_vascular_tone` («1 + g» contra la cota de T, «so the guard never shapes the response») y la cota de contracción `g·a < 1` no ven el factor de dilatación, cuya cota efectiva es `(1 + k·b₀)·g·a`: con k = 2 y b₀ = 10 el objetivo de resolución es 21 y T se aparca en 3,0 con el recorte registrado tres minutos seguidos; R-F4 `still_below_arrival` (criterio 3) se prueba en una sola ganancia, la comprometida 0,5: con g = 1 —valor de la propia rejilla `COMPENSATION_GAINS`— y carga 0,5, por encima de demanda ≈ 3 el objetivo pasa de 1 (1,1594 en déficit completo), así que el criterio vale en la rejilla probada, no en todo el espacio declarado, y `never_erases` no puede detectarlo porque es la identidad `objetivo = compensación × dilatación`; R-F1 nada impide que un escritor de familia lea su propia PAM (el contribuidor recibe el estado y `derive` es pública) y cierre un lazo presión → tono sin cota de tasa: el núcleo no lo introduce y no existe tal escritor, pero la decisión queda abierta; R-F6 fijadas k y b₀ la carga se recupera exactamente del tono, y por tanto de la PAM y el flujo (en la llegada no es identificable), así que la región de llegada debe constreñirse con evidencia que no sea la presión; R-F7 `DISTRIBUTIVE_MALDISTRIBUTION_NOT_REPRESENTED`: el relleno del núcleo se acorta (2,00 → 1,29 s) y una carga pura baja el lactato, contra los 3 y 4 s y los lactatos 3,4 y 4,6 autorales, y `distributive_signature` nunca compara las dos; R-F5 el ancla de llegada es observacionalmente inerte sin escritor (V13 comprueba que `b₀` se anula consigo mismo) y su único efecto real es el techo de la reversión; R-F8 `lag_preserved` es `<cadena> in live or True` con una cadena que no existe: informa True siempre (no condiciona ningún `pass`); R-F9 el escaneo de escritores de familia sólo mira `clinical_core/modules`, no `clinical_core/interventions`, donde viviría un escritor de epinefrina o vasopresor; R-F10 `never_erases` y `burden_reads_pressure` no pueden fallar como están escritas, y la prueba de bloqueo por criterio voltea 8 de ~22 `pass`. El módulo congelado, el registro y el veredicto no se re-cortaron: se añadieron 9 chequeos independientes en las pruebas y el informe lleva los avisos de alcance en §4, §6 y §12. Decisiones abiertas, todas docentes: (a) la rama `b < b₀` y si el canal admite dirección vasopresora; (b) si la guarda y la cota de contracción deben incluir el factor de dilatación; (c) si un escritor de familia puede leer la presión; (d) la deuda de maldistribución y la descripción del relleno autoral | P2W-1 | No | (1), (2), (4) y (6) decisión docente; (3) y (5) cuando una familia o un tratamiento declare su escritor; (7) decisión docente si alguna vez se quiere una cota clínica; (8) sus propios paquetes (P2W-2 y siguientes); (9) el próximo paquete congelado |
| TD-127 | Núcleo en sombra · cierre de propiedades declaradas | **Declarada (2026-11-06, P2X-1; la regla congelada dio PHASE2_DECLARED_PROPERTIES_CLOSED y el veredicto operativo, corregido por la revisión adversarial, es NOT_CLOSED: `P2X1_FROZEN_VERDICT_SUPERSEDED_BY_ITS_REVIEW`, mismo patrón que P2S-3. Sólo se añadieron rechazos; no se re-cortó el paquete congelado).** Cierra las dos deudas previas a la salida que identificó P2X-0. (a) El dominio declarado del tono distributivo: el objetivo alcanzable queda derivado analíticamente (`C(s)·B(b)`, máximo `(1+g)(1+k·b₀)/(1+g·s₀)`, ínfimo 0) y la pendiente del lazo retardado también (`B(b)·[g/(1+g·s₀)]·a·A(T)·(1−s)` en la rama activa, 0 fuera), de donde la cota uniforme `(1+k·b₀)·g·a·A(T_lo)/(1+g·s₀)`, que es la `g·a < 1` de P2J-2 escalada por el factor distributivo (`FULL_TONE_CONTRACTION_GUARD_DERIVED`). `integration.tone_domain` guarda las formas cerradas y `_vascular_tone`, donde el lector está declarado, rechaza antes de ejecutar un dominio cuyo objetivo mayor sale del rango soportado de T o cuya cota no es contracción, y falla cerrado cada minuto cuyo objetivo saldría del rango (`TONE_CLAMP_AS_PHYSIOLOGY = REJECTED`). (b) `provenance.VasodilationChange` lleva el contrato del escritor: carga nunca negativa (y una carga negativa no es vasoconstricción), y ningún escritor de familia puede calcular su cantidad desde la PAM, `pressure_rel` ni T (`PRESSURE_DRIVEN_FAMILY_VASODILATION = DEFERRED / NOT_AUTHORIZED`), con un escaneo de todo el repositorio como mecanismo. Queda: (1) la magnitud de `vasodilatory_burden_to_tone_gain` y las regiones de llegada siguen UNSET (decisión docente), así que nada de lo que P2X-1 añade corre hoy; (2) la cota derivada se aplica sólo donde el lector está declarado, para no cambiar la región admisible de ningún perfil comprometido: si algún día se declara un lector con `a` alta, perfiles que hoy pasan serían rechazados, y eso es la cota honesta, no una regresión; (3) `A(T_lo)` usa la guarda inferior del canal como extremo del dominio soportado, que es la elección conservadora: la cota es suficiente, no necesaria; (4) la maldistribución y la dirección distributiva del relleno y del lactato siguen `FUTURE_RESEARCH_DEBT` (decisión 6), igual que las brechas de la anafilaxia (decisión 7); (5) presión → tono sigue abierta para SCA y TEP (TD-118 punto 4); (6) `TD120_HISTORICAL_SUPERSESSION_ACCEPTED`: el veredicto congelado de P2S-3 queda declarado superado por P2T-3 sin re-cortar ni reescribir nada, y la lectura V5 de P2W-1 queda superada por el rechazo con su registro y su digest intactos; (7) revisión adversarial: 14 hallazgos, dos de ellos bloqueo del cierre, confirmados con mis propias sondas. R-F1 (BLOQUEO): `step` llama a `_vascular_tone` sólo si `g > 0` o el lector está declarado, y tanto la guardia de segundo escritor de T de P2J-2 como la frontera por minuto de P2X-1 viven dentro de esa función; el perfil comprometido GI tiene g = 0 y lector UNSET, así que con un escritor de T (hoy inexistente, fijado por `test_no_contributor_names_the_tone_channel`) el canal cae 1,0 → 0,1 y el recorte fija el valor, con deltas registrados en los minutos 5 y 6; con SCA (g = 0,5) el mismo escritor se rechaza. La fila `incompatible_writer_ownership` de `contradictions()` publica lo contrario como hecho. R-F4 (BLOQUEO): la frontera es inclusiva y el canal reconstruye el valor con `fsum`, así que un objetivo exactamente en 0,1 se acepta y deja un recorte de 2,8e-17 en un minuto aceptado (k = 1, b₀ = 0, carga 9), contra «sin un solo recorte» de X8. R-F2: `contradictions()`, `debt_classification()` y `supersession()` devuelven `pass` constante, así que tres de los nueve criterios no pueden fallar (es la R-F1 de P2V-1 reaparecida). R-F3 y R-F12: el escaneo del contrato es evadible por constructor cualificado, función auxiliar, acceso posicional y observables del mismo lazo fuera de la lista (`output_rel`, `delivery_rel`, `crt_s`, `sympathetic_drive`); recorre `clinical_core`, no todo el repositorio; X15 pasa por vacío. R-F5 y R-F6: el único testigo de la cota nueva corre con b₀ = 0 (factor distributivo 1) y con el lector UNSET el chequeo se omite aunque la cota dé ≥ 1, si bien sobre el intervalo de T alcanzable sin lector el lazo sí es contracción en 392 combinaciones. R-F7: la pendiente nunca se verifica con `B(b) ≠ 1` (en b = 0 es `Bmax` veces mayor). R-F8: X12 calcula digests que nunca compara. R-F9: `only_refusals_added` es vacua. R-F10: el veredicto no lee la prueba de reversión. R-F11: la supersesión de TD-120 cita dos nombres de documento inexistentes y no fija ningún digest de P2S-3 (el hecho sí se sostiene: su registro es byte-idéntico al del head anterior). R-F13: `_refused` es ciego al mensaje en X5. R-F14: las ocho decisiones docentes no son trazables desde el Decision File. Lo que la revisión NO pudo romper, con evidencia: `Bmax = 1 + k·b₀` es el supremo real, la cota uniforme no se viola en 545 juegos aceptados, la forma cerrada coincide con las ecuaciones vivas, una carga severa falla cerrado, ninguna familia anterior cambia (9 trayectorias y 13 sondas de P2W-1 idénticas en digest contra `d4e6fe9`), la historia de P2W-1 es byte-idéntica, no entró fisiología ni magnitud, la presión no entra en el tono y los chequeos de P2J-2 están intactos. Respuesta: 10 chequeos independientes en las pruebas que fijan cada hallazgo, avisos de alcance en el informe, y el paquete mínimo P2X-1A recomendado (mover el rechazo de escritores y la frontera a `step`; frontera estricta en los extremos; `contradictions()` y `debt_classification()` ejecutables más un criterio que lea la reversión; escaneo del contrato reforzado y testigo de contracción con b₀ > 0; nombres y digest de la supersesión). Hasta entonces NO se ejecuta P2X-2 ni el congelado final de la Fase 2 | P2X-1 | No | (1), (4) y (5) decisión docente; (2) y (3) revisables si se declara un lector; (6) cerrado como registro de supersesión; (7) el próximo paquete congelado |
| TD-128 | Núcleo en sombra · reparación de las guardas del cierre | **Declarada (2026-11-06, P2X-1A; veredicto `PHASE2_DECLARED_PROPERTIES_CLOSED`, con los once criterios ejecutables y falsables, y los dos bloqueos de la revisión de P2X-1 cerrados).** Repara lo que la revisión adversarial de P2X-1 demostró, sin reabrir su derivación. (a) Propiedad del canal T incondicional: `integration._tone_ownership` corre desde `step` en todo minuto de todo perfil, antes de reconstruir el canal, y rechaza toda fuente clínica (`T_CHANNEL_SINGLE_OWNER_INVARIANT_UNCONDITIONAL`); el rechazo de composición de P2J-2 queda intacto donde la respuesta corre. (b) Dominio estricto: el intervalo soportado es abierto, y se comprueba el objetivo **y** la reconstrucción `T + (objetivo − T)` que el canal guardará, así que ningún minuto aceptado lleva `clamp:bounds:T` (`TONE_DOMAIN_ENDPOINTS = UNRESOLVED_BOUNDARY`, `ACCEPTED_TONE_MINUTE_HAS_ZERO_CLAMP`); sin épsilon, margen ni tolerancia. La admisibilidad del objetivo mayor pasa a estricta y a valer para todo perfil, no sólo con el lector declarado. (c) Falsabilidad: `contradictions` se decide por sondas, `debt_classification` exige clases disjuntas, cada entrada trazada a una fila de este registro y cada entrada exigida presente, `supersession` verifica documentos, registros y digests en el disco, y la regla de disposición lee la prueba de reversión (A19) y la deuda (A20). (d) El escaneo del contrato del escritor cubre alias, constructor cualificado, auxiliares del propio módulo, acceso posicional, subíndices y los observables del mismo lazo (`output_rel`, `delivery_rel`, `crt_s`, `sympathetic_drive` entre ellos), y lee el repositorio, no sólo este paquete. Queda: (1) la magnitud de `vasodilatory_burden_to_tone_gain` y las regiones de llegada siguen UNSET, así que nada de esto corre hoy; (2) la cota de contracción sigue aplicándose sólo donde el lector está declarado, como la dejó P2X-1 (decisión docente 4), con la limitación que TD-127 ya declara; (3) la interpretación de «cualquier otra contribución» rechaza toda fuente clínica y deja escribiendo T a las sondas sintéticas declaradas, según la clasificación que ya publican `_check_owned` (P2I-2T) y `pressure_tone.TONE_RULE` (P2J-1): la lectura amplia retiraría tres sondas de banda y las lecturas cerradas que las citan, y necesita otra autorización; (4) con el lector declarado y una carga cerca de la guarda inferior, el lazo retardado puede salir del rango soportado al tercer minuto y entonces falla cerrado: es el diseño, no un fallo, y la sonda A9 usa una carga que el lazo sostiene; (5) la supersesión de la sonda de la ganancia 2.0 de P2J-2 queda declarada, con su registro y su digest intactos. Revisión adversarial: una, 16 hallazgos, **dos de bloqueo**, los dos reproducidos y cerrados en este mismo paquete. H1: la exención de las sondas dejaba a la sonda de banda registrada parquear T en su guarda sobre el perfil GI con recortes en minutos aceptados (el agujero R-F4 movido de `DISEASE_MODULE` a `SCRIPTED_EVENT`); ahora un valor de T recortado o exactamente sobre un extremo falla cerrado en `step` para cualquier escritor, y la exención se decide por el módulo que define al contribuidor (`PROBE_CONTRIBUTOR_MODULES`, la lista publicada de P2J-1), no por el `SourceKind` autodeclarado. H2: el `slice_digest` publicado no correspondía a ningún árbol y los dos registros descendentes se habían re-serializado en vez de regenerarse; ambos regenerados con sus generadores y los documentos re-renderizados. H3–H16 atendidos (Decision File con `FD-P2X-9` y un criterio ejecutable que lo lee; escaneo que rechaza ocho evasiones nuevas; `cg.chain` devuelve la ejecutabilidad del análisis de P2J-2; criterio 4 acotado al lector declarado; A11/A12 leídas; `REQUIRED_DEBT` explícita; chequeo de tolerancia más estricto; dos pruebas renombradas; filas de `P2J2_TONE_ROWS` nombradas una por una). El congelado se re-cortó **una vez**, después de la revisión, para cerrar sus dos bloqueos | P2X-1A | No | (1) y (2) decisión docente; (3) pendiente de confirmación docente; (4) y (5) declarados |
| TD-129 | Núcleo en sombra · cierre formal de la Fase 2 | **Declarada (2026-11-07, P2X-3; sólo documentación, registros de cierre y congelamiento: ningún archivo de `clinical_core/` cambia).** Fija el artefacto autoritativo del cierre (`docs/PHASE2_CLOSURE.md`, leído del registro `docs/revision/P2X3_phase2_closure.json` y comprobado por `test_phase2_closure.py`) con las cuatro declaraciones `PHASE 2 CLOSED`, `SHADOW PHYSIOLOGY ONLY`, `NO RESIDENT-VISIBLE RUNTIME CHANGE` y `PHASE 3 NOT STARTED`, la cabeza ejecutable certificada `4e8d184`, el digesto de la Fase 2 `22b90a6f7f38…` (sha256 del JSON canónico de los 141 archivos `clinical_core/**/*.py`), los inventarios de familias, fisiología común, incertidumbre, deuda y supersesión, y la evidencia de certificación, aislamiento y reproducibilidad. Queda: (1) la aceptación docente del cierre (`FD-P2X-10`, PROPOSED); (2) la lectura amplia de `FD-P2X-9` sobre la exención de las sondas sintéticas declaradas, pendiente de confirmación docente, que exigiría retirar tres sondas de banda y es fisiología no autorizada; (3) `RUNTIME_INTEGRATION`, `RESIDENT_VISIBLE_BEHAVIOUR` (TD-127) y `CONSCIOUSNESS_WIRING` (TD-107) siguen deuda de la etapa siguiente: la Fase 3 no está iniciada y abrirla necesita un encargo explícito; (4) el registro no tiene generador en el paquete —crear un módulo en `clinical_core/` habría movido los digestos de fuentes de la rodaja de lactato y del paquete de decisiones—, así que lo recalcula la prueba campo por campo, con una sonda de 21 mutaciones que demuestra que cada clase de afirmación puede fallar | P2X-3 | No | (1) y (2) decisión docente; (3) etapa siguiente; (4) declarado |
| TD-130 | Fase 3 · integración en sombra sin autoridad | **Declarada (2026-11-07, P3-1/P3-4/P3-6/P3-8/P3-9; rama `phase-3-runtime-integration` desde `d2cca46`; ningún archivo de `clinical_core/` cambia).** El encuentro vivo puede correr el núcleo común cerrado junto al motor heredado, sin autoridad: bandera por proceso apagada por omisión, espejo de la lista asentada de acciones con la identidad del libro de órdenes, runner genérico con seis adaptadores de familia y diez casos certificados que replayean de forma determinista, instantáneas de parámetros por región con procedencia, envolvente y lectura legado-contra-región, diagnóstico no autoritativo de consciencia y colapso, traza de investigación con claves de unión, y aislamiento de fallos en tres clases. **P3-11 (2026-11-07) cerró (1) y (2) y abrió (7):** hay una sola primitiva de ejecución, así que «vivo = replay» es estructural y una prueba impide que otro módulo de la capa llame a `integration.run`; y una prueba conduce el enganche exacto de `app.py` con otra que fija por AST el orden del sitio de llamada, con lo que queda `UI_E2E_DEFERRED_BEFORE_AUTHORITY`, que no hace falta antes de una primera autoridad limitada porque la sombra no dibuja nada. Queda: (1) ~~unificación~~ cerrada; (2) ~~capa de Streamlit~~ cerrada salvo el extremo a extremo, que sólo haría falta si una autoridad llegara a la pantalla del residente; (3) vacíos de tratamiento en las cinco familias no GI, por los que su sombra en vivo queda apagada (`MULTIFAMILY_LIVE_SHADOW_READY_ONLY_FOR_GI`); (4) el mapeo de impairment a categoría mental y los umbrales del colapso siguen siendo decisión docente; (5) `PILOT_PREFLIGHT_FLAG_GATE_DEFERRED`: el preflight del piloto no puede exigir las dos banderas ausentes, porque `pilot_freeze.py` está en el conjunto congelado de la Fase 2 (`calibration.INPUT_PATH_SOURCES`) y la fila movería ese digesto y dos documentos generados (`PHASE2_FROZEN_INTERFACE_INSUFFICIENT`); hoy protege al piloto que ninguna de sus superficies nombre la bandera y que un entorno limpio no abra sesión; (6) `GENERATED_CASE_ENGINE_INTEGRATION_DEFERRED`: `clinical_physiology` queda fuera de alcance; (7) **`GI_PARTIALLY_EXPLAINED_READING`**: cuatro diferencias que el golden declara sólo en algunos de sus escenarios (`hr` 19/20, `crt_s` 18/20, `V_ml_eq` 10/20, `consciousness_level` 1/20) quedan reportadas con su conteo y bloquean la preparación hasta que una lectura docente las mire (FD-P3-17); (8) **`GI_TREATMENT_GAPS`**: la batería de aceptación de GI ordena anticoagulación, antiagregante y vasopresor, y el mapeo común no tiene escritor para ninguno. Van declarados como `TREATMENT_GAP` escenario por escenario; en esos seis escenarios no aparece ninguna divergencia inesperada, así que «sin divergencias inesperadas» no significa fidelidad ahí. Es el único bloqueo de `GI_FULL_LIVE_SHADOW_EVIDENCE_NOT_READY` y el bloqueo real de una primera autoridad hemodinámica en GI: un escritor de anticoagulación o de vasopresor es fisiología nueva y decisión clínica. El invariante de aislamiento de la Fase 2 queda reformulado, no debilitado: un puente declarado, y cortándolo el aislamiento vale exactamente como valía. Un único artefacto de la Fase 2 cambia, y no es fisiología: `test_phase2_closure.py` leía dos reclamaciones de repositorio contra el árbol de trabajo y ahora las lee contra el commit de cierre que el registro describe; el registro JSON no cambia ni un byte y la sonda de 21 mutaciones sigue detectando cada clase (FD-P3-09) **P3-14 a P3-18 (2026-11-07) añadieron la infraestructura dormida de autoridad limitada de presiones y cerraron (2):** arnés de nueve condiciones con `APPROVED_SNAPSHOTS` vacío a propósito y transacción atómica, elegibilidad que falla cerrada ante una acción sin escritor común (28 elegibles sólo por falta de instantánea y 6 inelegibles, de 34), pack de decisión de instantánea (siete magnitudes a nombrar, dos identificables, un candidato rechazado por el propio núcleo) y extremo a extremo real en la aplicación, con lo que `UI_E2E_DEFERRED_BEFORE_AUTHORITY` queda cerrado. Queda nuevo: (9) **`AUTHORITY_CALL_SITE_ABSENT_BY_DESIGN`**: ningún módulo del tiempo de ejecución importa `runtime_authority`, así que la máquina existe y es inalcanzable; el sitio de llamada en producción (`encounter_mode` al abrir y `capture → compute → validate → commit` por minuto) con el registro de procedencia del minuto autoritativo es el único paquete técnico que falta (P3-18, `ONE_TECHNICAL_PACKAGE_REMAINS`); (10) **`GI_AUTHORITY_SNAPSHOT_UNAPPROVED`**: sin la decisión docente del punto no hay activación posible, y llenar `APPROVED_SNAPSHOTS` sin ella está prohibido; (11) **`AUTHORITY_ACCEPTANCE_CRITERION_PENDING`**: el criterio de aceptación es estructural y causal, sin ninguna tolerancia numérica inventada y con el legado como comparador, y declararlo aceptable es decisión docente; (12) **`AUTHORITY_RECORD_MUST_NOT_RIDE_THE_CLOSED_TRACE`** (P3-17): la carga útil de producción es una lista blanca de claves de primer nivel, y dos de ellas —la traza cerrada y los eventos cerrados— se copian **tal cual**, así que un registro de autoridad anidado ahí sí viajaría a la persistencia; el arnés no escribe nada hoy y mantenerlo fuera es obligación del sitio de llamada de (9), igual que calcular de verdad los dos digestos de reproducibilidad y escribir el artefacto de retroceso que `validate` materializa. **P3-19 a P3-25 (2026-11-07) cerraron (9) y lo que (12) pedía del sitio:** el sitio de llamada de producción existe y está dormido, calcula sus propios digestos sobre una serialización canónica, replayea el minuto de verdad para comprobar su reproducibilidad, y cada minuto del artefacto lleva su entrada inmutable. Queda nuevo: (13) **`AUTHORITY_EXPERIMENT_SURFACE_ABSENT`**: el artefacto del experimento vive en la sesión y nada lo dibuja ni lo persiste, así que un fallo duro sería invisible en pantalla y la política `HARD_FAIL_VISIBLE_TO_FACULTY` no está implementada en la superficie; `authority_status()` es la lectura única que haría falta, y dónde vive el artefacto es la decisión docente F del pack de P3-24. Es el único bloqueo técnico de `ONE_TECHNICAL_PACKAGE_REMAINS` (P3-25); (14) **`AUTHORITY_MINUTE_COST`**: con la bandera puesta, cada minuto vuelve a correr la trayectoria completa del núcleo para obtener el digesto de replay (3–25 ms por minuto, coste cuadrático en la longitud del encuentro). Es el precio de no aceptar un digesto del llamador y en producción no se paga nunca. **P3-31 a P3-39 (2026-11-08) no cerraron ni abrieron ningún bloqueo de código y midieron dos cosas que cambian la decisión:** de las siete magnitudes de la instantánea sólo dos mueven la presión en GI, dos más sólo actuarían en condiciones que ninguna familia certificada produce y tres no están en la ecuación desde P2J-1 (FD-P3-39). Queda nuevo: (17) **`AUTHORITY_SNAPSHOT_BINDING_IS_A_LITERAL`**: `snapshot_is_wellformed` compara el `runtime_parameter_snapshot_id` de la aprobación contra `runtime_shadow.PARAMETER_SNAPSHOT_ID`, que es un literal de módulo y no una función del punto que el runner abrió. Hoy es exacto, porque `ShadowSession.start` abre el runner sin seleccionar punto y el único punto ejecutable en vivo es el comprometido; deja de serlo en cuanto otro punto sea ejecutable, y entonces la novena condición de la compuerta quedaría vacía para ese punto; (18) **`AUTHORITY_SECOND_CANDIDATE_NOT_RUNNABLE_LIVE`**: `gi_pressure_preload_high` es idéntico bit a bit, en las 34 trayectorias de SBP de GI, al testigo certificado `gi_region_upper`, pero ni `ShadowSession.start` ni `runtime_shadow_evidence._play_battery` aceptan un punto, así que la tubería completa no se puede ejercer sobre su fisiología. El subpaquete se detuvo en vez de escribir código. **P3-40 a P3-45 (2026-11-08) cerraron (10) y (11) y abrieron dos vacíos de procedencia:** la decisión docente A y G aprobó `gi_pressure_committed` **sólo** para el experimento de desarrollo, con el estado de evidencia de cada magnitud en el propio registro, y el primer encuentro real con autoridad común corrió, se validó desde su artefacto y resultó reproducible (FD-P3-42, FD-P3-44). El criterio de aceptación dejó de estar pendiente: es estructural y causal por decisión docente (FD-P3-38). Queda nuevo: (19) **`AUTHORITY_ACTION_FATES_EMPTY_AT_THE_CALL_SITE`**: el sitio de producción llama a `authority.minute(...)` **antes** de `order_pipeline.settle(...)`, así que el artefacto registra las clases de acción y deja `fate` y `order_id` vacíos; la vía certificada de la batería lee las órdenes del libro después del turno y sí los tiene, de modo que las dos vías no coinciden y la de producción es la más débil. Es forense, no de seguridad, y moverlo es una decisión arquitectónica sobre el sitio de llamada autorizado; (20) **`AUTHORITY_ARTIFACT_WITHOUT_ELIGIBILITY_ROW`**: `open_site` no adjunta la fila de elegibilidad que la batería sí adjunta, así que el artefacto de un encuentro real la deja nula **P3-26 a P3-30 (2026-11-08) cerraron (13):** la superficie docente dibuja el experimento leyendo sólo `authority_status()`, el artefacto se persiste en una superficie separada de investigación de la Fase 3 fuera del esquema congelado de la traza y fuera del alcance del residente, la detención es definitiva y declarada, y el veredicto técnico de P3-29 es A, sin bloqueadores. Queda nuevo: (15) **`AUTHORITY_EXPERIMENT_STORE_OPTIONAL_AND_UNSIGNED`**: el almacén está apagado salvo que se nombre una ruta absoluta fuera del repositorio —sin ubicación por omisión, a propósito: no se escribe dentro del repositorio y no se amplía ningún dato personal—, de modo que sin configurarlo el sitio **no abre**; y los registros no van firmados, así que el digesto detecta un cambio y no a un falsificador. Retención y ubicación definitivas son decisión docente; (16) **`AUTHORITY_SNAPSHOT_FIVE_PARAMETERS_UNIDENTIFIED`**: de las siete magnitudes de presión, con la evidencia de GI sólo dos mueven la presión, así que una instantánea docente nombra cinco valores que esta evidencia no distingue. Está dicho en la plantilla de autorización y es decisión docente, no deuda de código **P3-46 a P3-51 (2026-11-08) cerraron (19) y (20) y abrieron (21):** la procedencia se finaliza después de la liquidación sin mover el minuto de autoridad —el sitio lee los destinos del libro y no los infiere, y la trayectoria queda fijada contra lo medido antes de la reparación—, y `open_site` adjunta la fila de elegibilidad de 17 campos construida con la misma decisión del portón (FD-P3-46). Sobre eso corrió la serie: parada dura real en los dos casos, 34 escenarios con 26 completados y 8 detenidos coincidiendo exactamente con la lectura certificada, replay en proceso nuevo y 0 diferencias entre dos series (FD-P3-47 a FD-P3-49). Dos defectos reales se corrigieron en el camino: un escenario elegible que comprometía con una orden que el motor no modela, y un almacén que guardaba el registro previo a la liquidación. Queda nuevo: (21) **`AUTHORITY_PROVENANCE_UNMATCHED_CLASS`**: hay turnos cuyas clases ejecutadas y cuyas órdenes abiertas difieren legítimamente —un paquete que el pipeline divide, una orden abierta en un turno anterior—, así que «esta clase no tiene orden de su envío» no demuestra que la acción no actuó; la guarda quedó bajada a nota registrada y de ella no se concluye nada. Es el único punto abierto del veredicto `B · ONE_MORE_TECHNICAL_PACKAGE_REQUIRED` de P3-51 y el paquete siguiente recomendado. Y (22) **`AUTHORITY_HALT_NOT_DRIVEN_THROUGH_STREAMLIT`**: la parada se ejerció por `site.minute` y `settle_provenance` en la secuencia de producción, pero el cableado de Streamlit lo cubre la suite de AppTest y no se condujo en vivo para la parada (MEDIUM declarado en FD-P3-50) **P3-52 a P3-57 (2026-11-09) cerraron (21) y (22) y no abrieron ninguna deuda nueva.** La auditoría midió el linaje dentro de `order_pipeline.settle` y encontró que el enlace directo es total —170 de 170 acciones consumidas llevan `_order_id`— y que los 2 desajustes que P3-50 atribuyó a un paquete dividido o a una orden de un turno anterior son el escenario `reload_resume`, que reemplaza estado y libro sin restaurar el contador de turnos; el desajuste B no ocurre ni una vez. Sobre eso, `provenance_notes` desaparece y seis violaciones nombradas la sustituyen, la parada dura se ejerció por el cableado real de Streamlit, y la serie se recorrió con 26 completados y 8 detenidos, linaje válido en todo minuto comprometido en 34 de 34 y 0 diferencias entre dos series. Lo que **no** cambia: (16) sigue siendo decisión docente y es ahora el paso siguiente primario (FD-P3-57); (3), (5), (8) y el resto siguen como estaban. La colisión de identidad de un libro heredado queda **detectada y detenida**, no corregida en `pilot_acceptance`: es una propiedad del escenario de la batería, no de la aplicación, donde `ShadowSession.start` rechaza un encuentro reanudado **P3-58 a P3-68 (2026-11-09) no abrieron ninguna deuda de código y acotaron (16):** la presión GI se reduce exactamente a dos parámetros (verificado a 2,2·10⁻¹⁶), así que de las siete magnitudes de la instantánea **cinco no pueden ser calibradas por evidencia de GI** —tres no se leen desde P2J-1 y dos están inertes porque GI fija P ≡ 1 y T ≡ 1— y la sexta sólo existe para la calibración dentro de la razón `kappa/scale`. Lo que (16) llamaba «cinco magnitudes que esta evidencia no distingue» queda ahora dicho con precisión: no es falta de datos, es que la presión GI no las lee. Queda nuevo, y es análisis, no deuda de código: (23) **`GI_PRESSURE_SNAPSHOT_VALUE_HAS_LEGACY_PROVENANCE`**, el canónico de `preload_curve_scale_ml` tiene como razón declarada «mantiene la pendiente del legado», así que el valor activo del punto comprometido es reconstrucción del legado y «coincide con el legado» no es verificación independiente; y (24) **`VOLUME_PRELOAD_KAPPA_HAS_NO_DECLARED_REGION`**, la otra mitad de la razón identificable no está en el registro de calibración. Las dos son decisión docente, no trabajo de código **P3-68A a P3-68G (2026-11-09) añadieron una herramienta de análisis fuera de `clinical_core` y del registro de autoridad, y abrieron (25) y (26):** (25) **`GI_PRESSURE_POINT_OUTSIDE_THE_APPROVED_OUTPUT_ENVELOPE`**, el punto comprometido satisface la envolvente docente `U-OUT` en los dos casos GI a **una sola** tasa de sangrado (2,75 mL/min) y a la tasa de referencia del repositorio (2,5) sólo en `gi_bleed_72f`; es descriptivo y no se corrige moviendo el punto ni la región, y su lectura es docente; y (26) **`VOLUME_REFERENCE_VALUE_OUTSIDE_ITS_OWN_ENVELOPES`** —renombrado y **corregido** en P3-69…P3-75; se llamaba `VOLUME_RETENTION_MAP_OUTSIDE_ITS_OWN_ENVELOPES`—: el filtro congelado rechaza FD-BLD-04, 05 y 06 **en el punto de referencia del repositorio** por lecturas del estado sanguíneo que no dependen de las coordenadas de presión. La redacción original decía «63 de 63 puntos del barrido» y «el mapa está fuera de las envolventes»: los dos son inexactos. Los 63 puntos mantenían los tres parámetros del cristaloide en `REFERENCE`, así que son **un** punto del bloque de volumen repetido 63 veces —las lecturas de 04/05/06 son invariantes a todo lo que ese barrido movía— y lo que está fuera de las envolventes es **ese valor de referencia provisional** (`e = 0,125`, de P2I-2T, anterior a las envolventes de P2I-2U, ya registrado como no superviviente en TD-88), **no el modelo**: 62 de 200 puntos del bloque las satisfacen en los dos casos y 8 satisfacen las doce restricciones. Las dos son decisión docente y ninguna bloquea el cierre de ingeniería de la Fase 3 **P3-69 a P3-75 (2026-11-09) no abrieron ninguna deuda de código, corrigieron (26) y resolvieron la capa de semántica de volumen:** las tres restricciones de volumen quedan **`CURRENT_AND_APPLICABLE`**, el balance de masa es **coherente** como invariante del núcleo comprobado cada minuto, la calibración es **separable** (las cuatro lecturas del cristaloide son idénticas en todos los dígitos al variar sangrado, relleno, volumen de llegada y escala de precarga) y la región conjunta **no es vacía** (62/200 en el bloque, 8 puntos con las doce restricciones en los dos casos y en las diez lecturas). Veredicto `A · CURRENT_VOLUME_MODEL_CAN_BE_RECALIBRATED_WITH_EXISTING_CONSTRAINTS`: la violación es de **región de parámetros**, no semántica, no de implementación y no contradicción causal. Queda nuevo, y es decisión docente, no deuda de código: (27) **`VOLUME_BLOCK_IS_A_RIDGE_NOT_A_POINT`**, en las coordenadas crudas (`e`, `s`, τ) la región admisible cubre `e` en todo [0,16; 0,34] con (s, τ) compensatorios, porque lo que las envolventes identifican es la **trayectoria** de fracción retenida y no los tres parámetros por separado; el rango del Jacobiano es 3, así que no es no-identificabilidad estructural sino ancho de envolvente, y colapsarla a un punto pide una cuarta observación (la de mayor información es la dilución de Hb a 2 L) o la decisión de trabajar sobre la cresta. Y lo que **no** cambia: resolver el volumen **no** aporta información sobre (ν, f), así que (16) y las cuatro decisiones de FD-P3-68 siguen exactamente donde estaban **P3-76 a P3-80 (2026-11-09) cerraron la caracterización de la región de volumen y corrigieron el alcance de (26) y de FD-P3-72.** La fracción retenida tiene forma cerrada exacta, verificada contra el evaluador congelado a **1,110·10⁻¹⁶**, así que el intervalo de `e` admisible por cada (s, τ) sale en forma cerrada y una de las tres dimensiones se elimina sin llamar al evaluador; la transformada a comportamiento (Rpico, R30, R120) es **uno a uno**, verificada a 2,1·10⁻¹⁴; y la región analítica **explica punto por punto** el testigo de la rejilla anterior (200/200, 62 predichos = 62 medidos). `e > 0,15` queda probado para todo (s, τ) por `a_pico < 1`, de modo que el valor provisional 0,125 no lo rescata ningún par: está fuera de la **proyección** de la región. Veredictos `ANALYTIC_VOLUME_FEASIBLE_REGION_READY`, `A · EXISTING_THREE_CONSTRAINTS_ARE_SUFFICIENT_TO_DEFINE_A_USEFUL_REGION` y `A · FACULTY_CAN_NOW_DEFINE_VOLUME_BEHAVIORAL_REGION`. Queda nuevo, y es análisis o decisión docente, no deuda de código: (28) **`CRYSTALLOID_TRANSIENT_SHARE_AND_TAU_HAVE_NO_DECLARED_DOMAIN`**, ni `crystalloid_transient_share` ni `crystalloid_leak_tau_min` están en `blood_extension.DOMAIN`; sus únicos límites son estructurales (`s` es una fracción, `τ > 0`). Es la misma clase de hueco que (24) registró para `volume_preload_kappa`, y con el cierre analítico ahora importa, porque la región admisible llega hasta `s ≈ 0,995` y `τ ≈ 600` min sin que nada declarado lo acote; y (29) **`FD_BLD_06_CEILING_IS_PER_CASE`**, el techo que FD-BLD-06 impone sobre `Rpico` depende del volumen de llegada del caso —0,27072 en `gi_bleed_57m`, 0,28518 en `gi_bleed_72f`—, así que un tercer caso con otro volumen de llegada lo movería; es lo que corrige el alcance de FD-P3-72, cuyo veredicto `SEPARABLE_CALIBRATION` **se mantiene** porque lo que lo sostiene es la invariancia a las coordenadas de **presión**, medida para las tres restricciones. Y lo que **no** cambia: resolver el volumen **no** aporta información sobre (ν, f), así que (16) y las cuatro decisiones de FD-P3-68 siguen donde estaban **P3-81 a P3-87 (2026-11-09) registraron la región de comportamiento de volumen y cerraron su calibración como región, sin aprobar ningún punto.** Veredictos `FACULTY_VOLUME_BEHAVIOR_REGION_RECORDED`, `VOLUME_BEHAVIOR_REGION_VALIDATED_AGAINST_FD_BLD`, `A · VOLUME_BEHAVIORAL_CALIBRATION_REGION_CLOSED` y `B · PRESSURE_CALIBRATION_STILL_COUPLED_TO_BLEEDING_RATE`. El 0,125 queda clasificado formalmente como `HISTORICAL_PROVISIONAL_NON_SURVIVING_REFERENCE` **sin reescribir nada congelado**. Queda nuevo, y es decisión docente o declaración, no deuda de código: (30) **`BEHAVIOURAL_BOX_DOES_NOT_IMPLY_THE_SIXTY_MINUTE_READING`**, la caja de tres coordenadas que V-2 nombró no implica FD-BLD-05@60 —10 976 de 709 038 puntos probados la violan—, así que el registro lleva las cuatro lecturas como lectura de V-2 y eso queda pendiente de confirmación docente; (31) **`CLOSED_REGION_BOUNDARY_IS_NOT_TESTABLE_AT_MACHINE_PRECISION`**, el evaluador compara de forma inclusiva sobre un valor que difiere de la forma cerrada en ~10⁻¹⁶, así que un testigo puesto exactamente sobre el borde cae a cualquier lado; se registra el margen interior de 10⁻⁹ y no es un defecto; y (32) **`BEHAVIOUR_TO_PARAMETER_INVERSE_IS_ILL_CONDITIONED_WHERE_THE_CURVE_IS_FLAT`**, el número de condición de la inversa llega a 2,1·10⁷ a τ = 600 min y 2,6·10⁶ a s = 0,005, porque el divisor es la separación `Rpico − R120`; la inversa es exacta a 2,1·10⁻¹⁴ y aun así un comportamiento con incertidumbre da parámetros con mucha más, de modo que `s` y `τ` quedan direcciones anchas. Y lo que **no** cambia: fijar el volumen no informa la presión, medido con veredictos idénticos en tres puntos que atraviesan la región, así que (16), (23), (24) y las cuatro decisiones de FD-P3-68 siguen donde estaban, ahora con la ambigüedad infundido-contra-efectivo acotada a 1,8048× **P3-88 a P3-95 (2026-11-09) cerraron (30) con la confirmación docente y encontraron la circularidad estructural de la calibración de presión.** La confirmación de @60 queda registrada en `volume_behaviour_record.R60_INTERPRETATION` con `is_a_new_clinical_constraint = False`, así que (30) **se cierra**. Veredictos `C · BLEED_RATE_IS_A_SHARED_CANDIDATE_BUT_NOT_SEMANTICALLY_REQUIRED_TO_BE_COMMON`, `IDENTIFIABLE_ONLY_JOINTLY_WITH_PRESSURE` en los dos casos, `COMMON_REGION_WITH_CASE_POINTS_PREFERRED`, `JOINT_MANIFOLD_ONLY`, `C · BOTH_SHOULD_BE_REPORTED_WITH_EFFECTIVE_VOLUME_PRIMARY` y `C · RATE_AND_PRESSURE_MUST_BE_CALIBRATED_JOINTLY`. Queda nuevo, y es decisión docente o declaración, no deuda de código: (33) **`U_OUT_CONSTRAINS_ONLY_THE_PRODUCT_RATE_TIMES_NU`**, medido a nueve cifras —el intervalo de tasa depende sólo de `tasa/escala`—, de modo que la única evidencia docente no circular sobre la salida fija **un** grado de libertad y cualquier calibración secuencial de tasa y presión que la use dos veces es **circular por construcción**; la salida es dos anclas docentes independientes, una por capa, con `U-OUT` como comprobación; (34) **`NO_INDEPENDENT_AUTHORED_EVIDENCE_FOR_THE_BLEED_RATE`**, ningún caso declara tasa ni volumen perdido verificados, SBP y MAP están excluidas por decisión, `U-HB` es casi inerte porque la pérdida es de sangre entera, y ninguna tasa numérica está aprobada ni hay valor por omisión de familia poblado; y (35) **`THE_CASE_RATE_RATIO_IS_IDENTIFIED_BUT_NOT_THE_LEVEL`**, la razón entre las tasas que los dos casos exigen es 1,44–1,55 a lo largo de `f ∈ [0,30; 0,70]` mientras el nivel absoluto no está acotado, lo que respalda una región de familia con punto por caso y no una tasa común. Y una corrección de planteamiento: el «único valor compartido 2,75» de P3-87 era un **artefacto del muestreo de paso 0,25**; la banda común real en el punto comprometido es [2,5497; 2,8038], y no autoriza ningún valor **P3-104 a P3-116 (2026-11-09) dieron a las seis familias un estado explícito de causalidad de manejo y mapearon dos intervenciones definitorias, sin tocar el núcleo congelado.** Veredicto `B · ONE_MORE_MANAGEMENT_PACKAGE_REQUIRED`, con **tres** familias mecanísticamente distintas ya causales (GI, ACS, opioide). Se cierra (8) **sólo en parte**: sigue sin escritor de vasopresor, antiagregante ni anticoagulación, pero la reperfusión de ACS y la naloxona del opioide **ya están mapeadas**, así que `MULTIFAMILY_LIVE_SHADOW_READY_ONLY_FOR_GI` de (3) queda acotado: el replay multifamilia es causal en tres familias, y lo que sigue apagado es la sombra **viva**, que es el `live` del adaptador. Queda nuevo: (36) **`DECLARED_GAP_KEYS_WERE_NOT_ENGINE_ACTION_KINDS`**, **corregido**: tres adaptadores declaraban sus huecos bajo `"medicine"` y `"ventilation"`, que no son clases del motor —la clase es el fármaco—, así que no podían dispararse y su razón declarada no llegaba al registro; re-claveados en los seis, con una prueba que deriva las clases del propio motor; (37) **`HYPOVENTILATION_TO_OXYGENATION_LINK_IS_CERTIFIED_AND_OFF`**, el enlace de P2T-5 existe con `respiratory_quotient = None` y el perfil lo da el **adaptador**, así que encenderlo no tocaría el núcleo; a transmisión completa con el cociente estándar 0,8 la SpO₂ sin tratar cae a **25,2 %** en 60 min en un caso sobrevivible y la naloxona devuelve +72,2 puntos, así que **no se enciende**: es decisión docente de magnitud y cierra la cadena en **dos** familias a la vez; y (38) **`TREATMENT_AS_A_WRITER_CONSTRUCTION_PARAMETER_NEEDS_A_CONTRACT_EXTENSION`**, la descongestión del edema es un parámetro de construcción de `EdemaCongestion` y el contrato separa `writers()` de `interventions()`, así que mapearla exige extender infraestructura compartida por las seis familias **y** elegir una magnitud sin región declarada. Y un hallazgo transversal que cambia cómo se escriben las pruebas: el **coste de esperar** se mide en la **integral** para un tratamiento transitorio (el punto final favorece al tardío) y en la integral **y** el punto final para uno persistente | P3-1…P3-116 | No | (3), (5) y (8) paquetes siguientes o decisión docente; (4), (7), (10), (11), (15) y (16) decisión docente; (6) etapa posterior; (12) obligación del sitio de llamada; (13) cerrada en P3-26 y P3-27; (14) aceptado como precio de la reproducibilidad; (17) y (18) decisión docente condicional H antes de elegir el segundo candidato; (10) y (11) cerradas en P3-40; (19) y (20) cerradas en P3-46; (21) y (22) cerradas en P3-52 a P3-55; (16) acotada en P3-58 y convertida en las cuatro decisiones docentes de FD-P3-68; (23), (24), (25) y (26) decisión docente; (26) corregida en P3-69…P3-75 y acotada en P3-76; (27) resuelta en P3-76 (la región es cerrada y la transformada uno a uno); (28) y (29) decisión docente; (30) **cerrada** en P3-88 con la confirmación docente; (31) y (32) declaradas, no deuda de código; (33), (34) y (35) decisión docente o declaración; (36) corregida en P3-105; (37) decisión docente de magnitud, el paso de mayor rendimiento; (38) un paquete de Fase 3 |
| TD-131 | Núcleo común · enmienda formal PHASE2_AMENDMENT_1 | **Declarada (2026-11-10, P2-AMEND-1F; rama `phase-2-amendment-1-respiratory-transmission`; el cierre histórico no se reescribe).** Deuda y límites de la etapa sucesora y del linaje certificado: ver la sección «TD-131» de este registro y `docs/revision/PHASE2_AMENDMENT_1.md` §9 y §11. | P2-AMEND-1F (A1–A17) | No | (1), (2), (3), (6) y (7) declaradas; (4) y (5) etapa posterior si se necesita; (8) decisión del usuario, pendiente tras la integración |
| TD-132 | Fase 3 · generalización de la causalidad de manejo | **Declarada (2026-11-10, P3-137 a P3-144; rama `phase-3-runtime-integration` con la enmienda certificada integrada).** Deuda y límites del ciclo: ver la sección «TD-132» de este registro y `docs/PHASE3_MANAGEMENT_GENERALIZATION.md`. | P3-137…P3-144 | No | (1), (2) y (8) decisión docente; (3), (4) y (5) paquete de Fase 3 si se necesita; (6) decisión del usuario; (7) declarada; (9) auditoría propia antes de cualquier adopción |
| TD-133 | Fase 3 · segunda familia en sombra en vivo (opioide) | **Declarada (2026-11-10, ciclo de la segunda familia en vivo, paquetes P3-137 a P3-146 del encargo; sin autoridad).** Deuda y límites: ver la sección «TD-133» de este registro y `docs/PHASE3_SECOND_LIVE_FAMILY.md`. | P3-137…P3-146 (ciclo del 2026-11-10) | No | (1) antes de cualquier uso en vivo o incremental del edema; (2), (3), (4), (9) y (12) decisión docente; (5), (6), (10), (13), (14) y (15) declaradas; (7) paquete siguiente; (8) corregida |
| TD-134 | Fase 3 · sombra en vivo observable, persistente y con fallos visibles | **Declarada (2026-11-10, ciclo de observabilidad, paquetes P3-147 a P3-155 del encargo; sin autoridad y sin cambio de fisiología común).** Deuda y límites: ver la sección «TD-134» de este registro y `docs/PHASE3_SHADOW_OBSERVABILITY.md`. | P3-147…P3-155 (ciclo del 2026-11-10) | No | (1) y (2) decisión docente; (3) a (9) declaradas; (10) sólo si la docencia lo pide |
| TD-135 | Fase 3 · resolución de parámetros condicionales, órdenes retenidas y revisión de casos | **Declarada (2026-11-10, paquetes P3-156 a P3-166 del encargo; sin autoridad y sin cambio de fisiología común).** Deuda y límites: ver la sección «TD-135» de este registro y `docs/PHASE3_CONDITIONAL_RESOLUTION.md`. Actualiza TD-134 (1), (3), (4), (7), (8) y (9). | P3-156…P3-166 (ciclo del 2026-11-10) | No | (1), (3) y (8) decisión docente; (2) requiere tocar el camino de actividades de información; el resto, declaradas |
| TD-136 | Fase 3 · cierre de la sincronización de ejecución y diseño de la Enmienda 2 | **Declarada (2026-11-10, paquetes P3-167 a P3-171 y A2-001 a A2-010; sin autoridad y sin cambio de fisiología común).** Deuda y límites: ver la sección «TD-136» de este registro, `docs/PHASE3_EXECUTION_SYNCHRONIZATION.md` y `docs/revision/PHASE2_AMENDMENT_2_DESIGN.md`. Cierra TD-135 (2). | P3-167…P3-171, A2-001…A2-010 (ciclo del 2026-11-10) | No | (1) seis preguntas docentes; el resto, declaradas |

## Corregido el 2026-10-08 (aislamiento de la suite)

| ID | Qué | Registro |
|---|---|---|
| TD-77 | Un `~/.streamlit/secrets.toml` de la máquina ya no redirige la app bajo prueba. Streamlit lo leía antes que el del proyecto, `account_portal._setting` prefiere `st.secrets` al entorno, y Streamlit además copia cada valor a `os.environ`, por encima del `monkeypatch.setenv` de un fixture sin `at.secrets`. Ahora `conftest.py` (`_no_machine_wide_streamlit_files`) da a Streamlit una carpeta de usuario vacía durante toda la sesión: no lee el `config.toml` ni el `secrets.toml` del usuario. El `.streamlit` del proyecto se sigue leyendo, y `at.secrets` sigue mandando. Con una base señuelo nombrada en ese archivo: sin el cambio, la app abrió la señuelo y le creó 7 tablas, en SQLite y en PostgreSQL 16 local, como en 18.10; con el cambio, la señuelo quedó con 0 tablas y las 23 pruebas de PostgreSQL pasan. Sin cubrir: un `MRS_DATABASE_URL` en el `.streamlit/secrets.toml` del proyecto todavía manda sobre el entorno de la prueba | `test_a_machine_wide_secrets_file_does_not_redirect_the_app.py` (1); informe, 18.5 y 18.10 |

## Corregido el 2026-10-06 (preparación para el despliegue)

| ID | Qué | Registro |
|---|---|---|
| TD-71 | El preflight lee los Secrets con el analizador de Streamlit, los pasa al entorno con la regla de Streamlit (un booleano TOML no llega) y pregunta a los lectores de la app. Cada exigencia del manifiesto es una regla obligatoria: `MRS_OFFLINE_CASES` que la app no activa, `MRS_PAID_GENERATION` que no cierra la generación pagada, `MRS_FREE_GENERATION`, `MRS_DEFAULT_VARIANT` o `MRS_REPLAY_CASE` con cualquier valor, `MRS_CODE_VERSION` distinto del commit que se despliega, `MRS_IMAGE_REQUIRE_REVIEW` inactivo o `fastReruns` distinto de `false` en el commit que se despliega dan FALLA y «NO LISTA». Con `MRS_DEFAULT_VARIANT=trauma_hemothorax_41m` nunca pasa. Una regla que no se puede evaluar falla, y nunca se imprime un valor. Su mensaje de `MRS_REPLAY_CASE` dice «30 aceptados». La app no cambió (B-3) | `87bbbe1`; `test_tools_pilot_preflight.py` (70); informe, 14.1 |
| TD-73 | `regression_v06020_management_trace.py` y `regression_v06021_management_trace_ui.py` esperan el texto que la Fase 0 aprobó (`turn=None`; `interpreted_action` con `_untag`), con la misma intención y su motivo en un comentario; cinco mutaciones de `app.py` las siguen haciendo fallar; `run_regressions.py`: 56 de 56 (B-6) | `e200ccc`; informe, 14.3 |

## Corregido el 2026-10-02 (cierre del paquete prepiloto)

| ID | Qué | Registro |
|---|---|---|
| TD-48 | El E-FAST muestra sus cinco ventanas, con «Not documented» para la que el caso no documenta, en la sala, el Management Trace y los documentos; un resultado anterior conserva la línea que su sala mostró (D-1) | C-2026-10-02-02 |
| TD-49 | La trombólisis de un SCA queda registrada una vez por dosis (D-9); sin contenido clínico nuevo | C-2026-10-02-03 |
| TD-50 | El examen de la anafilaxia dice el estridor que el motor tiene ahora, también tras una intubación; el estridor se cobra respecto de la llegada y sólo donde el caso declara compromiso de la vía aérea alta (D-2) | C-2026-10-02-04 |
| TD-56 | Una aprobación de foto espera la cuenta que nombra y nunca se registra bajo otra; `check_database.py --photo-approvals` verifica el orden antes de abrir encuentros (runbook §3) | C-2026-10-02-09 |
| TD-57 | Las notas de la TEP en español dicen «administrada», «Trombólisis» con tilde y el fármaco en español; el aviso del sangrado tiene su español (D-5) | C-2026-10-02-05 |
| TD-59 | «General appearance» dice, bajo el resumen del motor, los hallazgos estables que el caso escribió y el estado actual de la herida que sangra; lo que no tiene evolución en el motor no se repite. Sin evolución definida, y por eso no se vuelven a decir tras la llegada: la urticaria, el enrojecimiento y el edema de labios y párpados de la 29f; el enrojecimiento y los habones de la 63m; el enrojecimiento y los escalofríos de la 58f; la inquietud de la 34m (su dolor lo informan las actualizaciones clínicas) | C-2026-10-02-10, C-2026-10-02-11 |

## Corregido el 2026-09-30 (segunda respuesta al paquete del ciclo 10)

| ID | Qué | Registro |
|---|---|---|
| TD-46 | Mientras el relato de un caso no está aprobado, cada línea de su POCUS o su E-FAST se ve entera en inglés, con su rótulo; un caso aprobado la lee entera en español; sin traducciones nuevas | C-2026-09-30-05 |
| TD-47 | Con el tubo endotraqueal no se ausculta ni se cobra estridor; la anafilaxia, su broncoespasmo y su circulación siguen igual; no se modela una vía aérea difícil | C-2026-09-30-10 |

## Corregido en el ciclo 10 (2026-09-29)

| ID | Qué | Registro |
|---|---|---|
| TD-18 (parte) | I-F09, I-F06, I-F19/20 e I-F10; I-F18 sigue fuera (DF-24) | C-2026-09-29-24 |
| TD-44 | Activar, desactivar o cambiar el rol o el año de una cuenta queda con autor y hora; sólo el administrador lo lee (paso 1 de la Fase 2) | C-2026-09-29-25 |
| TD-42 | El selector «Encounter record» del docente numera los encuentros que se leen igual («· #n») | C-2026-09-29-26 |
| TD-43 | Un ZIP del portafolio vencido deja de ofrecerse; la clave `Working model` ya no está duplicada; el radar de las tarjetas se ve a su propio ancho; «Through» de ancho medio; la evidencia por marco bajo la ficha del residente | C-2026-09-29-26 |
| TD-38 (KD-25) | Un envío que sólo trae planes se dice como registrado, sin la pregunta genérica, y el Trace lo guarda como no ejecutado | C-2026-09-29-26 |
| TD-10 | Cada turno del Trace guarda el commit del código que lo atendió | C-2026-09-29-28 |
| TD-03 | Una observación nueva guarda los vínculos de marco de su objetivo, y la evidencia por marco la cuenta bajo ellos; una anterior lee los de hoy | C-2026-09-29-28 |
| TD-09 | La cola docente lee la base congelada una vez por encuentro, no una por objetivo (2,9 → 0,3 ms por encuentro) | C-2026-09-29-28 |
| TD-05 | Ya no aplicaba: las pruebas de recarga corren en un intérprete aparte; una prueba estática lo mantiene | C-2026-09-29-28 |

## Corregido después de V3 (2026-09-29)

| ID | Qué | Registro |
|---|---|---|
| TD-31 (resto) | La hemostasia sobre una fuente externa no es una suma: la compresión y el taponamiento la reducen sin detenerla, y el registro dice si el sangrado quedó reducido o detenido | C-2026-09-29-13 |
| TD-19 (parte) | `anaphylaxis_63m_betablocked` muestra FA a 64 en el monitor y el ECG; embarazo, FUM y menstruación son un tema propio que responde «No documentado» si el caso no lo escribió | C-2026-09-29-21, C-2026-09-29-22 |
| TD-08 (resto) | El grado de `acs_70f_left_main` es leve y la pared reperfundida queda aturdida, a lo sumo levemente disminuida | C-2026-09-29-15, C-2026-09-29-20 |
| TD-41 | Ninguna página ni PDF pide una traducción al abrirse; sólo el pedido de su lector | C-2026-09-29-17 |

## Corregido en el ciclo 9

| ID | Qué | Registro |
|---|---|---|
| TD-39 | Un alta para más tarde (con su plazo, tras una observación o un resultado, o con una condición) es un plan de destino: se registra con las palabras del residente, no cierra el encuentro y el Trace lo distingue. El alta inmediata, negada, preguntada o de otro servicio no cambia. Tras la revisión adversarial: el reloj de cuatro cifras, el plazo al final de lo que el alta manda a casa, el «ahora» explícito y el valor medido | C-2026-09-29-01, C-2026-09-29-07 |
| TD-34 | Una reevaluación en horas espera sus minutos (h, hr, hora, hour, media hora, «1 h 30»); un solo valor va al motor, al reloj y al Trace | C-2026-09-29-02, C-2026-09-29-07 |
| TD-36 | Un tratamiento recibido antes de la atención del residente es historia: se registra con qué, dosis, vía, quién y cuándo, y nunca se da de nuevo. Tras la revisión adversarial: dónde se dio antes de urgencias y hace cuánto | C-2026-09-29-03, C-2026-09-29-07 |
| TD-33 | En la regla de sobrecarga transfusional en trauma, sólo la sangre repone el déficit hemorrágico (decisión docente) | C-2026-09-29-04 |
| TD-01 | Cerrado con DF-20, sin cambios en el caso: un compromiso fisiológico del VD puede coexistir con un POCUS cualitativo normal o no diagnóstico. Las filas TDFC de `acs_54m_inferior` quedaron declaradas | C-2026-09-29-05 |
| TD-08 (parte) | El pulmón del POCUS de `acs_70f_left_main` dice lo que dicen su examen y su radiografía (DF-23, fila 4a) | C-2026-09-29-06 |

## Corregido en el ciclo 8

| ID | Qué | Registro |
|---|---|---|
| TDFC | TD1, F1, C1 y C3 declarados caso por caso en 30 casos con el modelo de C14 (TD1 25 YES / 5 NO, F1 25/5, C1 18/12, C3 10/20). `acs_54m_inferior` espera DF-20 y conserva la transición | C-2026-09-28-17 |
| TD-29 | «Cuando», «when», «once», «en cuanto», «una vez que», «tan pronto como» (y «apenas» con subjuntivo) hacen de una orden un plan cuando nombran el estado del paciente. «Cuando puedas», un relato y lo que sólo se espera se leen como antes. Lo que una condición manda se guarda aunque el lector no pueda ejecutarlo. Tras la segunda revisión adversarial: «once» ante una razón es una dosis, y lo que el paciente hace seguido de lo que se vio es relato | C-2026-09-28-19 |
| TD-30 | Interconsultas sin verbo (también «IC uro», «cards», «gen surg»), la endoscopía pedida (una llamada a gastroenterología), los hemocultivos con su número, las vías por su número o calibre y «RL» ante un volumen. Lo ya hecho, pendiente o respondido no se pide, tampoco lo que se pide «después del TAC» | C-2026-09-28-20 |
| TD-31 (primera mitad) | La adrenalina IM sin dosis pregunta su dosis en miligramos, nunca una velocidad. La regla de medidas combinadas se corrigió después de V3 (C-2026-09-29-13, abajo) | C-2026-09-28-21 |
| TD-32 | «2 U. GR»; la desactivación del protocolo de transfusión masiva, registrada sin quitar ninguna unidad; las plaquetas según recuento como plan; el estado de las pruebas cruzadas, que no es un pedido; el tiempo de cada unidad, que se suma. Tras la segunda revisión adversarial: las unidades de otro fármaco no son glóbulos rojos, una suspensión negada o pospuesta no se registra y un torniquete «ya puesto» no se pone de nuevo | C-2026-09-28-22 |
| KD-05 | «OK to discharge» y «ok para alta» son un alta; el alta con su receta conserva el alta. Un plazo, una observación, una condición o el servicio que autoriza la posponen (segunda revisión adversarial). **Sigue presente en los dos baselines registrados:** el manifiesto de defectos conocidos no cambia hasta elegir uno nuevo | C-2026-09-28-23 |
| TD-06 | El registro nombra DF-7, DF-10 y DF-16a/b/c | C-2026-09-27-13, C-2026-09-27-14, C-2026-09-28-18 |
| TD-23 | La movilidad parietal del infarto, el aviso de intervención urgente y los de anulación docente, en español | C-2026-09-28-24 |
| TD-25 | La prueba se llama por lo que comprueba: `test_reperfusion_prevents_the_arrest_and_the_shock` | C-2026-09-28-24 |
| TD-27 | Los espacios seguidos se colapsan al leer: 8000 espacios bajan de 14 s a 0,001 s | C-2026-09-28-24 |
| TD-28 | La pregunta cita la orden como se escribió | C-2026-09-28-24 |
| — | El catálogo de hipoglicemia publicado se regeneró con las entradas nuevas del registro; la suite lo exige | ciclo 8 |

## Corregido en el ciclo 7

| ID | Qué | Registro |
|---|---|---|
| TD-21 | Transfundir una hemorragia activa en trauma ya no dispara una sobrecarga falsa (principio D); con el sangrado controlado y la pérdida repuesta, la regla vuelve. La HDA no cambia | C-2026-09-28-12 |
| TD-26 | Hemoderivados por clase, estándar A–J: glóbulos rojos en las unidades escritas; plasma, plaquetas, crioprecipitado y sangre total registrados como indicados, con su efecto no modelado; la activación del protocolo de transfusión masiva registrada, sin inventar nada; lo ambiguo, preguntado; nada que no sea una orden ahora transfunde. Residuos en TD-29, TD-30 y TD-32 | C-2026-09-28-13 |
| TD-22 | La prueba de embarazo se registra como pedida, sin resultado inventado, y no retiene nada | C-2026-09-28-14 |
| — | Control de hemorragia por medida y acceso intraóseo como tal (C7-06), EN/ES | C-2026-09-28-14 |
| DF-21 · C4 | C4 = NO en todo el entorno de observación | C-2026-09-28-10 |
| — | C14 NO en `acs_54m_inferior`: 31/31 casos revisados | C-2026-09-28-11 |
| TD-17 | La exportación dice quién confirmó (I-F02); el radar toma la revisión confirmada de mayor número (L-F02) | C-2026-09-28-15 |
| L-F07 | Las 9 composiciones de hipoglicemia heredan el C14 NO de su caso de origen | C-2026-09-28-16 |
| TD-24 | **PostgreSQL verificado** en un clúster PostgreSQL 16 local y descartable, sin datos reales, sobre el candidato final: 168 pruebas de persistencia pasan (115 bases creadas en PostgreSQL); las 3 que leen el archivo SQLite directamente no aplican, y su equivalente se comprobó a mano (la migración conserva las filas). El clúster se borró. Staging no se tocó (§9) | ciclo 7, C7-05 |
| — | El catálogo de hipoglicemia publicado estaba desactualizado desde `1c4194b` (no nombraba C-2026-09-28-10); `1c4194b` y `c61daf6` se subieron con esa prueba fallando. Regenerado | ciclo 7 |

## Corregido en el ciclo 6

| ID | Qué | Registro |
|---|---|---|
| TD-12 | Las nueve clases CRITICAL del lector (C01–C09), por clase. Después de medir, lo que hallaron los conjuntos ciegos en las correcciones mismas: el ácido tranexámico en una historia; lo unido con «y/and» a lo que hizo el equipo prehospitalario (se pregunta); un rótulo con umbral, estado o resultado; y la vía por la que pasa un suero («SF 500 mL por VVP», «via the PIV»), que perdía el bolo e instalaba una vía. Los residuos están en TD-14, TD-26 y `MEDICION_RECONOCIMIENTO_ORDENES.md` | C-2026-09-28-04 |
| KD-06 | La receta unida al alta con «con/with» queda como receta, nunca como dosis dada | C-2026-09-28-04 (clase C05) |
| 59O-06 (parte) | La pregunta por una orden fantasma: un hallazgo tras la orden («satura 86 % con la naricera») ya no es una segunda orden (C09). La vía ya escrita se había corregido en el ciclo 5 (KD-01). Queda la tasa de SG que se pregunta ante una insulina (H11, en TD-14) | C-2026-09-28-04 (clase C09) |
| TD-13 | «Urgent intervention executed» y la oferta de explicarla salen sólo de una ejecución real; «no sé» ante una orden retenida ya no la hace desaparecer | C-2026-09-28-05 |
| TD-15 | Los temas de historia se leen del caso congelado del encuentro (L-F01) | C-2026-09-28-06 |
| TD-16 | El perfil se ordena por la fecha del encuentro (L-F04) | C-2026-09-28-07 |
| — | Las regresiones de las propias correcciones que halló la revisión adversarial del diff: el «stop» prestado a la orden siguiente («Hold NS, O2 4 L NC» retiraba el oxígeno), la primera persona que ejecutaba preguntas, la prueba de historia que silenciaba órdenes comunes, el relato prehospitalario, el «RR» del ventilador, la sedación con su procedimiento, lo «ready», el tiempo de C01 y de C07, la página que caía al suspender un suero con duración, L-F01 con casos que eligió el modelo y «no se administra…». Y uno anterior al ciclo: la activación de un servicio se prestaba a los fármacos siguientes | C-2026-09-28-09 |
| TD-08 (parte) · TD-19 (parte) | De Winter conserva la acinesia con la arteria cerrada; `bradycardia_bb_54f` llega somnolienta | C-2026-09-28-08 |

## Corregido en la extensión nocturna

- **59Z · un encuentro nuevo heredaba el cierre del anterior**
  (C-2026-09-28-03).
  - El aviso de cierre abría el encuentro siguiente.
  - El registro de cierre se guardaba en él.
  - Corregido en `reset_session()`, con 3 pruebas en la página real.

## Conducta por diseño (no es deuda)

- **KB-01:** el oxígeno sin flujo absoluto se retiene para preguntar el flujo.
- **KB-02:** un «IN» suelto antes del fármaco no se lee como vía nasal.
- **KB-03 (ciclo 6):** tras lo que hizo el equipo prehospitalario, «y coloco…» o
  «y paso…» se pregunta: sin su tilde, el verbo es también el pasado del equipo
  («colocó», «pasó»). Una pregunta no pierde la orden.
- **Reenviar una orden es un turno nuevo.** Si el motor la repite depende del
  fármaco: una dosis única ya dada no se repite.

## TD-130 · Fase 3, ciclo de transmisión respiratoria (P3-117 a P3-126)

- **(39)** La temporalidad de las intervenciones comunes es **asimétrica en un minuto**.
  `Oxygen._running` usa `start_minute < minute` y fija el FiO2 en `start_minute + 1`,
  así que el oxígeno pedido en el minuto 10 cambia la lectura en el 11; la naloxona
  actúa **en** su propio minuto. Nada lo declara. Puede ser deliberado, pero la vía
  intravenosa también tiene inicio y la diferencia no está documentada. Vive en el
  núcleo congelado: **no se corrige**, queda fijada en la prueba R11 para que no se
  pierda. FD-P3-115.
- **(40)** Encender el enlace de P2T-5 cierra un **lazo indirecto** que su propio
  invariante no vigila: rechaza el impulso hipoxémico por ser un lazo sin auditar y
  exige el impulso ácido, por el que el lazo vuelve igual (SpO2 → déficit / carga
  ácida → impulso → FR → W → PaCO2 → SpO2). Medido, continuo, no un umbral. Si algún
  día se autoriza el enlace, este lazo necesita su propia auditoría. FD-P3-110.
- **(41)** `AcsIschaemiaAdapter.anchors()` **ignora el estado del encuentro** y devuelve
  una llegada de referencia fija de la Fase 2, donde el adaptador de GI mapea la que
  recibe. Es lo que impide correr ACS en vivo (FD-P3-112). Además el adaptador declara
  un solo caso mientras el motor redacta al menos seis variantes de ACS.
- **(42)** Defecto propio de `0aee3b3`, **ya corregido**: el adaptador de ACS registraba
  un hueco falso en `reperfusion_referral` por afirmar que era `NOT_PHYSIOLOGICAL`.
  Queda anotado porque el patrón —dar por `NOT_PHYSIOLOGICAL` una clase que no está en
  ese conjunto— puede repetirse en otra familia. FD-P3-113.
- **(43)** FD-P3-100 afirmó que mapear la descongestión del edema exigía una extensión
  del contrato compartido por las seis familias. **Rectificado** en FD-P3-114: el
  contrato alcanza; falta una magnitud autorizada. La fila original queda, con su
  corrección al lado.
- **(44)** La SpO2 del opioide es **plana**: `SpO2(1) == SpO2(60)` exactamente, en los dos
  casos. El nivel redactado cae dentro de la región docente, pero ninguna trayectoria de
  oxigenación lo produce. Es la deuda clínica que FD-P3-107 deja abierta. FD-P3-108.

## TD-131 · PHASE2_AMENDMENT_1, etapa sucesora y linaje certificado (P2-AMEND-1F)

- **(1)** La vista del cierre cubre los canales por los que los paquetes cerrados observan hoy el núcleo
  (texto, bytes, rutas, `inspect`, registro de parámetros, campos y `repr` del perfil, la copia de importación
  declarada y la tupla de exclusión del paquete de decisiones). Una etapa futura que observe por otro canal
  tendrá que extenderla. La prueba de copias de importación lo detecta para ese canal, no para todos.
- **(2)** La reversión no ata la **posición** de una inserción pura: la fija el digesto enmendado del linaje.
  Es la semántica heredada de las 15 etapas; queda probada como límite (NC3e), no corregida.
- **(3)** Dentro de la vista del cierre, copiar un perfil que declare la fracción la pierde. Ningún módulo del
  runtime abre la vista (hay prueba); no debe usarse con perfiles que la declaren.
- **(4)** Compatibilidad hacia adelante de artefactos: **no provista**. Un artefacto del núcleo enmendado trae
  la clave nueva y el núcleo del cierre lo rechaza.
- **(5)** La evidencia que exige `CERTIFIED` vive en el propio registro: es metadato declarado, no una prueba
  criptográfica. Protege de una promoción «de una palabra», no de quien pueda editar el repositorio.
- **(6)** La caché de digestos de la compuerta se indexa por nombre, tamaño y fecha de las fuentes (anterior a
  la enmienda, sin cambio): una edición que conserve ambos no se ve dentro del mismo proceso.
- **(7)** Los nombres `phase2_digest`, `phase2_digest_changed` y `PHASE2_DIGEST_CHANGED` se conservan por
  estabilidad del esquema de evidencia, aunque ahora significan «el núcleo vivo no es un miembro certificado
  del linaje». El motivo legible sí dice la condición que falló.
- **(8)** `CLAUDE.md` todavía describe la Fase 2 sólo por su digesto de cierre. Se actualiza al integrar la
  enmienda en la Fase 3, no en esta rama.

## TD-132 · Fase 3, generalización de la causalidad de manejo (P3-137 a P3-144)

- **(1)** Las dos regiones del ciclo —fracción de transmisión `[0, 0,060621]` y tasa de descongestión
  `[0,0025; 0,01]`— son `DEVELOPMENT_TEST_REGION`: ninguna tiene aprobación docente ni se adopta en un perfil
  comprometido. Dos de las cuatro vías completas descansan en ellas. FD-P3-120, FD-P3-124.
- **(2)** Los testigos de transmisión se declaran en las pruebas (subclase local del adaptador), no en los
  adaptadores de opioide y asma. La descongestión sí tiene un adaptador de desarrollo propio. La asimetría es
  deliberada —no adoptar un valor en un perfil— pero queda por decidir. FD-P3-128 (b).
- **(3)** El escritor de familia del edema tiene **una** tasa y una señal de inicio: una segunda orden
  decongestiva no añade nada y se declara como hueco. No hay dosis, vía ni fármaco distinguidos.
- **(4)** En el perfil del edema la FR **no** lee el agua pulmonar: la descongestión mejora L, G, SpO2 y entrega
  sin que la FR la siga. Es el perfil certificado; no se cambió.
- **(5)** Los adaptadores que heredan el método base registran la reevaluación como hueco genérico; los de
  opioide y ACS saltan los tipos `NOT_PHYSIOLOGICAL`. La fisiología es la misma (digestos iguales), el registro
  de huecos no es uniforme entre familias.
- **(6)** `CLAUDE.md` describe la Fase 2 sólo por su digesto de cierre y las 141 fuentes; en esta rama
  `clinical_core/` es ya el núcleo enmendado certificado (142 fuentes, linaje). No se editó: decisión del
  usuario. Cierra TD-131 (8) sólo cuando se decida.
- **(7)** El defecto del oxígeno perdido en silencio en edema, TEP y asma estuvo en la rama desde que esos
  adaptadores listaron `oxygen` hasta este ciclo; FD-P3-100 lo dio por correcto. Corregido (FD-P3-125). Queda
  anotado porque el patrón —listar un tipo en `maps` sin construir su contribuidor— ahora produce un hueco
  explícito en vez de silencio, y hay prueba.
- **(8)** Tres condiciones de las sondas de P2S-3 del asma dejan de cumplirse con cualquier transmisión no nula.
  El ciclo las clasifica como lo que el enlace sustituye; es una lectura, y la decisión es docente. FD-P3-122.
- **(9)** Con el enlace declarado en los tres testigos, la cadena ventilatoria (FR, ventilación, PaCO2) es
  idéntica bit a bit a la corrida sin enlace en los dos casos de opioide y los dos de asma: en esos perfiles el
  lazo indirecto de TD-130 (40) no se manifiesta. **No** es la auditoría que ese punto pide —otros perfiles
  pueden cerrarlo—: sigue abierta antes de cualquier adopción.
- **(10)** ACS sigue sin llegada en vivo (TD-130 (41), FD-P3-126) y sólo GI corre en sombra en vivo. El
  veredicto A es de simulación para desarrollo; todas las compuertas hacia una revisión de piloto están
  abiertas (FD-P3-128).

## TD-133 · Fase 3, segunda familia en sombra en vivo: opioide (ciclo del 2026-11-10)

**Cierra o actualiza deuda anterior.** TD-130 (40): **cerrada** por la auditoría de P3-138 (FD-P3-132), con el
horizonte y el límite que ahí se declaran. TD-130 (39): la asimetría de un minuto sigue en el núcleo congelado;
el adaptador del opioide ya no la traslada a la sombra (una orden ejecutada en el minuto m aparece en m + 1,
sea oxígeno o naloxona). TD-131 (8) y TD-132 (6): **cerradas**, `CLAUDE.md` actualizado (FD-P3-129). TD-132
(2): resuelta por decisión docente — los testigos no entran en los adaptadores registrados; el opioide los
corre como conjunto. TD-132 (8): resuelta por FD-P3-130. TD-132 (9): sustituida por la auditoría completa.

- **(1)** El adaptador de **desarrollo del edema** sigue fechando el tratamiento decongestivo en el propio
  minuto del motor (`max(1, minuto)`): es el mismo defecto de clase que L1 del opioide. Fuera de línea y de un
  golpe no reescribe nada; en vivo o por pasos, la guarda `HistoryRewritten` lo detendría a la vista. Debe
  corregirse (empezar en minuto + 1) antes de cualquier uso en vivo o incremental; mueve un minuto las cifras
  de retorno a la llegada (79, 55 y 43). No se tocó porque la familia no entra en este ciclo.
- **(2)** La naloxona tiene **una** tasa comprometida: la dosis y la vía de la orden real no se leen, una dosis
  repetida no añade nada (hueco declarado), la infusión no tiene contribuidor y no hay abstinencia por exceso.
  El motor heredado sí distingue todo eso.
- **(3)** Dos tasas son puntos `SYNTHETIC_ONLY` sin región: profundización 0,005/min y recuperación 0,10/min.
  El conjunto sólo cubre la fracción de transmisión.
- **(4)** Las bandas de llegada (FR intrínseca 12/16/20, exceso de lactato, frecuencia sinusal intrínseca) se
  leen en su punto comprometido y no se exploran en vivo: sin producto cartesiano. Meterlas en el conjunto es
  una decisión docente.
- **(5)** El motor heredado detiene al paciente de opioide sin revertir en el minuto 20 y el núcleo común no
  tiene transición terminal: cada encuentro así deja una divergencia `SAFETY_CRITICAL` en `pulse_present` y
  `rhythm`, y la sombra de las vías sin reversión termina en el minuto 20, que es el reloj real.
- **(6)** El opioide **no tiene golden**: sus diferencias con el motor son `NOT_COMPARABLE`. Que el cableado
  es correcto descansa en vivo = fuera de línea = replay, no en un golden. La recurrencia de `opioid_67f` no
  está representada en el adaptador.
- **(7)** La traza de sombra en vivo **no se persiste** (el almacén sólo admite experimentos de autoridad) y
  ninguna pantalla muestra un registro, un hueco ni un fallo de sombra. Es el paquete siguiente más corto.
- **(8)** **Corregida en el mismo ciclo** (revisión independiente, R4): el registro del opioide nombraba
  `phase2_committed_default_profile` como su instantánea; ahora nombra la suya (`opioid_committed_default`).
  El de GI no cambia.
- **(9)** La comprobación de identidad de llegada se considera una comparación, no semántica nueva (FD-P3-133).
  Es una lectura; si la docencia decide lo contrario, el opioide sale de `LIVE_FAMILIES`.
- **(10)** La serie en vivo se jugó con `pilot_acceptance.Encounter`, que es la rama de familias del camino de
  órdenes de la página sin Streamlit. La página en un navegador no se ejercitó en este ciclo; llama a las
  mismas dos funciones de la sesión.
- **(11)** Numeración: «P3-137 a P3-146» designa paquetes distintos en este ciclo y en el anterior (FD-P3-131).
- **(12)** **Ciclo de vida de la sesión tras un primer turno de cero minutos (anterior a este ciclo, compartido
  con GI).** `is_for` lee «minuto 0 con turnos ya vistos» como un encuentro nuevo, así que la página suelta la
  sesión y abre otra; la acción de ese turno y su hueco se pierden con la sesión descartada. El opioide
  rechaza ahora esa segunda sesión (no es una llegada intacta) y lo dice; **GI la sigue mapeando** como si
  fuera la llegada. Corregirlo toca la sombra en vivo de GI: decisión pendiente. FD-P3-138 (R8).
- **(13)** La compuerta de linaje del conjunto vive en la apertura del conjunto en vivo. Un adaptador testigo
  abierto a mano con el runner fuera de línea no pasa por ella: es un instrumento de prueba. FD-P3-138 (R5).
- **(14)** Dos cambios de oxígeno con FiO2 distinto dentro de un mismo minuto del motor harían que el núcleo
  rechazara el run (del opioide y de sus testigos, y el de GI por el mismo mapeo). Ninguna orden real produce
  un turno de oxígeno de cero minutos. FD-P3-138 (R9).
- **(15)** Coste: con la bandera puesta, cada turno de opioide recalcula cuatro trayectorias desde la llegada
  (unos 100 ms en el minuto 99, frente a 2 ms con la bandera apagada). Crece con la duración del encuentro.

## TD-134 · Fase 3, sombra en vivo observable, persistente y con fallos visibles (ciclo del 2026-11-10)

**Cierra o actualiza deuda anterior.** TD-133 (1): **cerrada** — el adaptador de desarrollo del edema empieza el
tratamiento en minuto + 1 (FD-P3-148); las cifras de retorno pasaron de 79, 55 y 43 a 81, 57 y 44. TD-133 (7):
**cerrada** — la traza de sombra en vivo se persiste en su propio almacén y un observador docente la muestra
(FD-P3-145 y FD-P3-146); queda lo que se declara abajo en (5) y (6). TD-133 (9): **resuelta** por decisión
docente — la identidad de llegada es una guarda de elegibilidad (FD-P3-139). TD-133 (12): **cerrada** — una
regla compartida de llegada y un ciclo de vida que no suelta la sesión por un turno de cero minutos (FD-P3-144).
TD-133 (3) y (4): **auditadas** (FD-P3-147), sin promoción al conjunto; lo que queda es (1) de esta lista.

- **(1)** **Decisión pendiente: la región de transmisión es condicional a la tasa de profundización.** La cota
  0,060621 es la del punto comprometido (0,005/min). El repositorio no declara intervalo para esa tasa, y en sus
  dos sondas (0,02 y 0,03) los tres testigos quedan fuera de la cota. No se promovió al conjunto. La docencia
  decide: declarar un intervalo (y rederivar la región en conjunto) o aceptar la región sólo en ese punto.
- **(2)** La tasa de recuperación sigue siendo un punto `SYNTHETIC_ONLY` sin intervalo declarado. En los valores
  que el repositorio tiene no cambia ningún veredicto; no se afirma nada fuera de ellos.
- **(3)** **Órdenes retenidas hasta un resultado (anterior a este ciclo, hallazgo R3 de la revisión).** El motor
  puede ejecutar más tarde una orden que retuvo; la sesión nunca la refleja y la corrida de sombra no lleva su
  efecto. Es visible —hueco declarado, fila `NOT_MIRRORED`, estado nunca `COMPLETE`— pero no está resuelto:
  reflejar la ejecución tardía requiere que el motor la anuncie en el turno en que ocurre.
- **(4)** **Residuo del ciclo de vida.** Un turno sin tiempo y sin huella en el paciente (una orden diagnóstica
  sin resultado todavía) no marca la salida de la llegada; un segundo intento inmediato del mismo caso sin el
  reinicio explícito de la página se lee como la misma sesión. La fisiología es la misma llegada; puede
  mezclarse una fila no fisiológica del espejo y, sólo en un arnés que reutilice identificadores de orden entre
  intentos, omitirse una acción del segundo (R15).
- **(5)** **El almacén de trazas es un directorio de desarrollo.** Lo nombra una variable de entorno; no hay
  política de retención, ni almacenamiento duradero para un despliegue, ni control de acceso propio. Guarda un
  registro por turno, cada uno con toda la historia: de 74 a 201 ms por turno de opioide y de 34 a 131 ms por
  turno de GI con el almacén encendido, y unos 4 a 6 MB por encuentro (R18). Apagado no cuesta.
- **(6)** **El observador es una herramienta fuera de la app.** No hay pantalla docente dentro de la app ni
  captura de decisiones docentes desde él. La visibilidad de fallos es de consulta: nada avisa; un almacén que
  no se puede escribir en absoluto queda sólo en el registro de la sesión y en la salida de la herramienta.
- **(7)** **La elegibilidad de llegada no tiene referencia redactada para el estado `hidden` ni para claves de
  nivel superior desconocidas** (R14): un estado sintético alterado sólo ahí se lee como llegada. Ningún turno
  real lo produce.
- **(8)** **Integridad sin firma.** El digesto y la coherencia interna detectan un cambio accidental y una
  edición resellada incoherente; una falsificación coherente en todas sus partes, no. El número de turnos no
  se contrasta.
- **(9)** La serie se jugó con `pilot_acceptance.Encounter` y con una emulación de las tres sentencias del
  ayudante de sesión de la página, fijadas por prueba. La página en un navegador no se ejercitó en este ciclo.
- **(10)** Una pantalla docente dentro de la app y un almacén desplegado no se construyeron: una guarda vigente
  prohíbe que la página pinte la sombra, y ningún módulo de cara al residente puede leer el almacén.

## TD-135 · Fase 3, resolución de parámetros condicionales, órdenes retenidas y revisión de casos (ciclo del 2026-11-10)

**Cierra o actualiza deuda anterior.** TD-134 (1): **decidida** — la región es condicional
(`CONDITIONAL_DEVELOPMENT_REGION`, FD-P3-151); queda (1) de esta lista. TD-134 (3): **cerrada** — la orden
retenida se refleja en su minuto real (FD-P3-153); queda (2). TD-134 (4): **reducida** — con registro de intento,
otro intento es otro encuentro (FD-P3-157); queda (4). TD-134 (7): **clasificada** — `hidden` es irrelevante
para el mapeo certificado. TD-134 (8): **documentada** — qué protege y qué no la integridad. TD-134 (9):
**cerrada** — la página se ejercitó en un navegador (FD-P3-154); queda (6).

- **(1)** **Decisión pendiente: la tasa de profundización no tiene evidencia.** Es un punto sintético; el
  repositorio sólo acota su signo y una combinación con la fracción. La pregunta docente exacta está en el
  registro. Mientras no se responda, la región vale sólo en 0,005/min y HIGH queda a 0,9 % del borde.
- **(2)** **Órdenes retenidas liberadas durante una actividad de información.** El motor también las libera
  mientras pasa el tiempo de una pregunta o de un examen, y ese camino no tiene turno de sombra. Hoy esa orden
  **no se refleja**: queda `NOT_MIRRORED`, con brecha declarada y estado nunca `COMPLETE` (antes de la revisión
  se leía como cancelada). Reflejarla exige observar ese camino desde la página o que el motor anuncie la
  ejecución; no se hizo en este ciclo.
- **(3)** El minuto de ejecución de una orden retenida **se lee** del registro del motor, porque su recibo no lo
  trae. Está contrastado con el sello del motor (naloxona) y por invariancia al troceo; si el motor cambia su
  regla de liberación, esta lectura debe cambiar con él. Una orden retenida sobre un ECG pedido en un turno
  posterior no se pudo construir ni contrastar.
- **(4)** La generación del encuentro existe sólo con registro de intento. Sin él, siguen las tres reglas de
  estado y su residuo. `ORDER_CANCELLED` queda reservado: el motor no tiene cancelación.
- **(5)** Integridad sin firma (heredado de TD-134 (8)): un reemplazo coherente, o quitar una orden retenida
  junto con su fila, no se detecta.
- **(6)** La prueba de navegador se lanzó desde el sandbox docente con una cuenta sintética de administración,
  compara texto renderizado y no píxeles, no llega al cierre y vive fuera de la suite. En las corridas con la
  bandera encendida el registro de red de Chromium anotó intentos de su propio servicio de actualización.
- **(7)** El paquete de revisión declara el primer canal esperado de cinco tipos de tratamiento; un tratamiento
  que actúa deteniendo otro (hemostasia) no se atribuye. En opioide todos los canales responden en el mismo
  minuto simulado: es una pregunta para la docencia, no un defecto corregido.
- **(8)** **Transición terminal y consciencia: `COMMON_CORE_EXTENSION_REQUIRED`.** Sólo auditado. La
  contradicción entre el motor heredado y el núcleo existe hoy y no es visible para un residente.
- **(9)** La comparación de casos es de ingeniería y no una selección; ninguna revisión docente se ha hecho.
- **(10)** `app.py` cambió en tres líneas del ayudante de sombra, que sólo corren con la bandera encendida.

## TD-136 · Fase 3, cierre de la sincronización de ejecución y diseño de la Enmienda 2 (ciclo del 2026-11-10)

**Cierra o actualiza deuda anterior.** TD-135 (2): **cerrada** — una orden que el motor ejecuta durante una
actividad de información se refleja una vez en su minuto real (FD-P3-161). TD-135 (8): **diseñada, no
resuelta** — queda (1). TD-135 (9): **decidida** — GI es el caso preferido (FD-P3-162).

- **(1)** **La Enmienda 2 está bloqueada en umbrales docentes.** Seis preguntas exactas en
  `docs/revision/PHASE2_AMENDMENT_2_DESIGN.md` §7. Mientras no se respondan, la consciencia del núcleo sigue
  siendo una escalera heredada adoptada, ningún paciente puede quedar sin pulso por regla y la contradicción
  terminal del opioide persiste (ahora explícita en cada traza).
- **(2)** La rama `phase-2-amendment-2-terminal-consciousness` existe sin commits propios: es un espacio de
  trabajo, no un candidato.
- **(3)** La frontera terminal de la traza vive en el runtime y no en el núcleo; sus predicados sólo afirman lo
  que no necesita magnitud. Como precondición de autoridad está diseñada, no construida.
- **(4)** Un intervalo avanzado sin el ayudante de la página sigue sin reflejarse (declarado `NOT_MIRRORED`). El
  minuto de ejecución se sigue leyendo del registro del motor (heredado de TD-135 (3)).
- **(5)** La prueba de navegador de una actividad de información se hizo con GI; en opioide el paciente no puede
  responder y la página no ofrece preguntas, así que ese caso se cubrió por el arnés. El arnés emula las
  sentencias del ayudante de la página, fijadas por prueba.
- **(6)** `app.py` cambió otra vez en un ayudante (el de tiempo clínico), para capturar y entregar a la sombra;
  sin la bandera no hace nada.
- **(7)** `CLAUDE.md` no se actualizó: el linaje vigente no cambió. Si la rama de la Enmienda 2 llega a tener un
  candidato, sus restricciones de ramas deberán nombrarla.

## TD-137 · Fase 3, la Enmienda 2 certificada en la sombra GI (ciclo del 2026-11-11)

**Cierra o actualiza deuda anterior.** TD-136 (1): **respondida** — la Enmienda 2 se implementó como etapa sucesora certificada sólo para GI
(consciencia compuesta con `F`, colapso blando); la escalera heredada deja de ser lo que mueve la consciencia **cuando el perfil declara la
enmienda** (apagada por omisión, así que ningún perfil comprometido cambia). TD-136 (2): **cerrada** (la rama tiene su candidato certificado).
TD-136 (3): **parcial** — la frontera de la traza declara ahora el estado del colapso por testigo junto al motor heredado; la terminalización
desde el núcleo sigue sin autorizarse.

- **(1)** **Una sola familia.** La enmienda se declara sólo en la sombra GI. Declarada en edema pulmonar o embolia, la compuesta lee más bajo
  (esos cursos tenían el nivel por la escalera de SpO2 que se retiró); opioide, ACS y asma no se tocan. El mecanismo de consciencia del
  opioide está diferido por la docencia.
- **(2)** **Lectura relativa a la llegada.** Los dos casos GI leen igual en la sombra (misma pérdida de volumen relativa), mientras el heredado los
  separa por PAS absoluta. Registrado como hallazgo para la docencia; no se ajustó nada.
- **(3)** **Recuperación y tiempo de infusión.** El 3–5 min se mide desde la recuperación aguas arriba; la entrega tarda 9–11 min en recuperarse tras una
  reposición grave (infusiones de 20–60 min en el reloj del motor), de modo que del pico a F < 0,50 hay 5–14 min desde la orden. La docencia debe
  decir si debe contarse desde la orden o desde la recuperación aguas arriba.
- **(4)** **Frontera `UnresolvedBoundary` (gasto cero con pulso).** Sin cambios: sesión y testigos la tocan en el mismo minuto (349 sin tratar). Un
  colapso establecido (desde el 195–219) no termina el encuentro y el heredado sigue activo.
- **(5)** **Muestreo del heredado.** Durante la ejecución de una orden el valor heredado se muestrea sólo al final: la comparación cubre los minutos
  muestreados.
- **(6)** **Coste en vivo.** Cada turno de GI recalcula cuatro corridas desde la llegada (una sesión y tres testigos); con la bandera apagada no hay
  coste, y el paquete de revisión se genera fuera del repositorio.
- **(7)** Sin validación clínica de ninguna magnitud: todas son `FACULTY_DEFINED_DEVELOPMENT_BEHAVIORAL_REGION`.

## TD-138 · Fase 3, la temporalidad de la recuperación GI queda a decisión docente (ciclo del 2026-11-11)

**Cierra o actualiza deuda anterior.** TD-137 (2): **cerrada** — la docencia confirmó la lectura relativa a la llegada (FD-GI-01). TD-137 (3):
**cerrada** — el reloj cuenta desde la entrada en la región de recuperación (FD-GI-02); la medida exacta mostró que la trayectoria completa no
puede cumplirlo literalmente y la docencia aprobó la recuperación graduada sin cambio del núcleo (FD-P3-177, opción (a)).

- **(1)** **Requisito incompatible con la ley certificada.** F limpia hacia un objetivo graduado desde un minuto después de la orden y la entrega
  tarda 8–9 min en volver a su región normal: el paciente entra en la región de recuperación en 0,43–0,56, no en ≈ 0,80. Ninguna constante de
  bajada hace las dos cosas (entrar en ≈ 0,80 y cruzar 0,50 en 3–5 min). **Cerrado por la docencia el 2026-11-11 (FD-P3-177): opción (a), limpieza
  graduada; el invariante es 6–8 min de 0,80 a < 0,50 en la trayectoria completa, 3–5 min en la ley aislada y 0–2 min tras la entrada.**
- **(2)** **Respuesta (a): `clinical_core/` no cambia.** La certificación de la Enmienda 2 sigue cubriendo el núcleo activo. (b) y (c) quedan descartadas
  y no existen en el núcleo ni en la capa.
- **(3)** **Los escenarios hipotéticos no son implementación.** La bajada más lenta y la limpieza retenida se calcularon fuera de línea sobre la
  entrega registrada (exacto porque F no realimenta nada); no existen en el núcleo ni en la capa.
- **(4)** **La medida anterior de la recuperación trataba a los tres testigos en el minuto del central.** La de este ciclo trata a cada uno en su
  propio primer minuto SIN RESPUESTA; el registro anterior (`PHASE3_GI_AMENDMENT_2_SERIES.json`) no se reescribió y sigue reproduciéndose.
- **(5)** Sin validación clínica de ninguna magnitud ni de ninguna de las tres respuestas.
- **(6)** **Pendiente siguiente, sin ejecutar.** La región GI de desarrollo queda lista para que la docencia elija una instantánea (FD-P3-177). Ninguna
  magnitud está aprobada ni validada clínicamente, y sigue sin haber autoridad, exposición al residente ni efecto en la puntuación.

## TD-139 · Fase 3, instantánea de desarrollo de GI y preparación para una autoridad de desarrollo (ciclo del 2026-11-11)

**Cierra o actualiza deuda anterior.** TD-138 (6): **cumplida** — la instantánea se eligió y se registró (`GI_DEVELOPMENT_SNAPSHOT_V1`); su **ratificación docente** queda abierta (FD-P3-181). TD-137 (7): sin cambio.

- **(1)** **La capa no puede correr la instantánea por identificador y huella.** Construye los testigos de Amendment 2 por **nombre** (`systemic_consciousness.WITNESSES`). El arnés de este ciclo corre la instantánea
  como testigo intermedio sustituyendo la entrada del diccionario dentro de un bloque. Una autoridad futura exige que la capa construya el perfil **desde el registro** y verifique valores, huellas y linaje (cambio de la capa y su certificación).
- **(2)** **La maquinaria de autoridad es de presión.** `AUTHORITY_DOMAIN`, la propiedad y `commit` (que rechaza campos no numéricos) no representan una categoría ni la regla de pareja presión + consciencia.
- **(3)** **Lectores de `mental_status`: listados, no auditados.** 36 módulos mencionan el campo; el motor heredado lo lee en la validación de la vía oral y la aplicación en retroalimentación, trazas e imágenes.
- **(4)** **La serie de autoridad de presión corrió en el núcleo de cierre** (`22b90a6f…`), no en el miembro activo (`a0af7d08…`): re-correrla. La nota de procedencia que dejó abierta (P3-51) no se re-audita.
- **(5)** **Los testigos LOW y HIGH no acotan todo el comportamiento:** hasta 12 min en el colapso establecido y 3 en el inminente; no son vértices en cuatro magnitudes. El barrido de la región completa es la comprobación vigente.
- **(6)** **El barrido depende de dos casos y nueve escenarios.** Otros casos GI, otros ritmos de reposición o tratamientos nuevos cambian la trayectoria física y obligan a repetirlo.
- **(7)** **Diferencias respecto del heredado sin decisión docente:** 461 min de consciencia (`POTENTIAL_EDUCATIONAL_PROBLEM`) y la respuesta de sentido opuesto de lactato y FR tras tratar. No se ajustan (FD-GI-03).
- **(8)** **La PAS común queda por debajo del mínimo del heredado** (50 / 58 mmHg) desde el minuto 153 / 144 sin tratar y llega a ≤ 20 mmHg hacia el 274: la ventana de un experimento se acota en 240 min.
- **(9)** **`UnresolvedBoundary` desde el minuto 349 sin tratar.** Acotada por el guion; sin mapeo terminal, ningún uso sin acotar ni visible al residente. No se inventa ninguna regla terminal.
- **(10)** **Hemoglobina:** la tabla de comparación la llama `exact`, pero en el curso GI en vivo el heredado cae (6,69 → 4,54 g/dL a los 240 min) y el común queda ≈ 6,4: el `exact` vale sólo para las corridas de la comparación certificada.
- **(11)** Sin validación clínica de ninguna magnitud ni de la instantánea.

## TD-140 · Fase 3, ratificación de la instantánea de GI y revisión previa a la autoridad (ciclo del 2026-11-11)

**Cierra o actualiza deuda anterior.** TD-139 (3): **hecha** — los lectores de `mental_status` se auditaron (32 lectores ejecutables del observable vivo tras la corrección de P3-208; hay efectos aguas abajo). TD-139 (4): **cerrada** — la serie de
autoridad de presión es idéntica en el núcleo activo, y la nota de procedencia de P3-51 estaba cerrada desde P3-55. TD-139 (1) y (2): **siguen abiertas**, ahora con un prototipo del lado de las pruebas (vínculo y
transacción en seco del par). TD-138 (6): la instantánea quedó **ratificada para experimentos de desarrollo** (FD-AUTH-01).

- **(1)** **El vínculo con la instantánea y la transacción del par viven del lado de las pruebas.** `test_gi_snapshot_binding.py` y `test_gi_pair_dry_run.py` no son la capa: la capa sigue construyendo testigos por
  nombre y `AuthorityTransaction.commit` sólo acepta presión numérica. Un experimento exige construirlos **dormidos en la capa** y certificarlos.
- **(2)** **Ocho guardas de los lectores de `mental_status` no existen:** disponibilidad de la anamnesis, texto y pantalla visibles, contrato y prompt de imagen, persistencia de traza y eventos, payloads del análisis de IA
  y docente (puntuación indirecta), **la retención de una sugerencia de IA en el portal docente (`record_findings.inert_observables`, hallada en P3-208)**, preguntas de reflexión, y la captura de la palabra heredada antes del compromiso.
- **(3)** **`vascular_access` no es una acción soportada.** «Place an IV line.» detiene un experimento de autoridad; las series anteriores de este trabajo (contrafactual, sensibilidad) usaron guiones **con** esa orden.
  No afecta a su fisiología (el acceso no tiene efecto fisiológico: los cursos coinciden), pero esos guiones no serían elegibles tal cual.
- **(4)** **Un turno, una transacción.** Una infusión avanza el reloj del motor dentro de un turno (4 U: 120 min): la recuperación ordenada en el 158 termina en el 278, fuera de la ventana, y sus minutos intermedios se
  cubren con una sola comprobación de frontera. La palabra saltaría de «Unresponsive» a «Alert» sin estados intermedios visibles.
- **(5)** **La palabra «Unresponsive» tiene dos sentidos posibles.** El heredado la escribe sólo en el paro; la instantánea la lee con pulso desde el minuto 158 sin tratar. Varios lectores (anamnesis, descripción
  visual, imagen) la tratan como incapacidad total.
- **(6)** **`app._perfusion_response_direction` no tiene llamador** (código muerto que lee la palabra).
- **(7)** **`app._trajectory_expert_model`:** su alcance en GI no se verificó (está escrito para los encuentros de sepsis).
- **(8)** **El arnés en seco parchea dos métodos de clase durante la corrida** (`ShadowSession.observe`, `Encounter.order`), como el arnés de autoridad existente; los restaura siempre, pero no es seguro entre hilos.
- **(9)** **34 de los 461 minutos de divergencia de consciencia** (72 años sin tratar, 207–240) quedan después de la frontera de colapso: un experimento con la guarda de FD-AUTH-06 no los alcanzaría.
- **(10)** Sin validación clínica de ninguna magnitud ni de la instantánea; las respuestas docentes a la tabla de divergencia están pendientes.
- **(11)** **(P3-208) El tiempo clínico fuera de un turno de orden no pasa por el sitio de autoridad.** `app.spend_clinical_time` (anamnesis, examen) avisa a la sombra por `observe_time` y nunca al sitio; el sitio no
  nota un turno que no vio. Con una autoridad activa en la página, esos minutos conservarían las presiones heredadas (lectura del código; **no ejecutado** con autoridad). Ata también a la autoridad de presión ya
  recertificada: su serie juega sólo turnos de orden por el arnés guionado.
- **(12)** **(P3-208) El sitio lee los fallos de la sombra del último minuto del turno**, no de todo el turno. Alcanzado sólo por inyección. La transacción en seco es más estricta que el sitio.
- **(13)** **(P3-208) La auditoría de lectores es un inventario, no una prueba de ausencia.** El recorrido por AST encuentra la clave literal: no ve una clave en una variable, un bucle sobre todo el observable ni el
  consumidor de un valor derivado. Los consumidores indirectos conocidos se listan a mano.
- **(14)** **(P3-208) Las comprobaciones del vínculo viven en un proceso de Python:** rechazan un registro u objeto forjado, no código que reescriba el propio verificador. La revisión no probó una edición real de los
  bytes del núcleo (la simuló), ni ejecutó la página del encuentro, ni repitió las bifurcaciones de ataque en el caso de 72 años.
- **(15)** **(P3-208) La huella de la ratificación queda fijada en el arnés:** regenerar `GI_DEVELOPMENT_SNAPSHOT_V1_RATIFICATION.json` con otro texto es otra ratificación y exige actualizar la constante.

## TD-141 · Fase 3, plomería dormida del par presión + consciencia y aislamiento aguas abajo (ciclo del 2026-11-12)

**Cierra o actualiza deuda anterior.** TD-140 (1): **cerrada** — el vínculo con V1 y la transacción del par viven **dormidos en la capa** (`runtime_authority_pair.py`) y están probados. TD-140 (2): **hecha** — las ocho
guardas están contabilizadas (5 lectores enrutados, 13 sobre trazas congeladas, 13 sobre un campo vivo que nadie escribe; siete de ellos consecuentes y sin enrutar bloquean el mapeo; ver el doc §1). TD-140 (3): **cerrada** por
FD-P3-NEW-03 (el IV se ejecuta y se reconoce). TD-140 (4): **hecha** en la evaluación en seco y en el par (`VALIDATED_ATOMIC_INTERVAL`); **parcial** en el sitio de presión sola. TD-140 (11) (C9): **cerrada** en la página y el
arnés (un solo gancho). TD-140 (5), (9), (10): **siguen abiertas** (docencia). TD-140 (6), (7), (8): sin cambio.

- **(1)** **No existe un sitio de autoridad del par** (R1): nada compone el evaluador, `PairAuthorityTransaction.commit`, el artefacto, la procedencia, la detención y el almacén. El compromiso del par sólo se ejerció en
  copias con una aprobación de prueba. Se construye sólo si la docencia lo encarga; construirlo no concede autoridad.
- **(2)** **El sitio de presión sola valida el candidato y el replay del minuto final**, más todo fallo aún no juzgado; la comprobación por minuto de un turno largo existe sólo en el evaluador del par (R2).
- **(3)** **Siete lectores consecuentes del campo vivo siguen sin enrutar:** cuatro de imagen (`image_broker.edit_prompt`, `image_consistency.photographic_targets`, `patient_appearance.contract_brief`,
  `visual_observations.visual_observations`) y los **tres del motor** (`family_engine._validate`, `_order`, `_discharge_alarm`), que **no se pueden enrutar en esta fase** porque `family_engine.py` es fuente del congelamiento de
  calibración de la Fase 2 (editarlo mueve los digestos que el cierre registra; lo halló la suite completa). Sólo importan si algún día se pide que el campo heredado lleve la palabra común (R3). El escaneo de lectores no ve acceso dinámico: la revisión halló uno
  (`trace_phase0.observation_snapshot`, ya enrutado) y la auditoría lo declara como límite.
- **(4)** **`PairAuthorityTransaction._pressure` es alcanzable por código del mismo proceso** (la transacción base tiene la misma propiedad); los estados terminales cierran la resurrección, no el acceso privado.
- **(5)** **El registro inmutable de V1** conserva una frase («ninguna importación por la capa ni la aplicación») que ya no es cierta; no se edita.
- **(6)** **La evaluación en seco encendida cuesta un replay de la corrida por turno** (corregido de uno por minuto); la serie usa turnos de 5 y de 2 minutos, no de uno.
- **(7)** **Un turno sin avance** es una excepción deliberada y acotada del sitio certificado; el comportamiento certificado de «minuto duplicado sin estado previo» se conserva.
- **Pruebas focalizadas:** véase el informe del ciclo; **suite completa del núcleo común:** no se corrió (diferencia vacía de `clinical_core/`).
- **Sin cambios de runtime visibles:** no se tocaron fisiología, scoring, D1–D5, textos visibles, el primer piloto, corpus, V3 ni baselines. **Validación externa:** sigue en espera.

## TD-142 · Fase 3, sitio dormido de autoridad GI (ciclo del 2026-11-12)

**Cierra o actualiza deuda anterior.** TD-141 R1: **cerrada** (el sitio dormido existe y está probado). TD-141 R2: **cerrada** (el sitio de presión sola valida cada minuto intermedio con la primitiva compartida; la serie certificada es idéntica). El límite declarado de
«el sitio no ve el tiempo clínico fuera de un turno de orden» ya estaba cerrado por el gancho único (P3-215).
**Deuda nueva (ninguna bloquea el veredicto A; ninguna es del residente):**
1. **Almacén del sitio dormido:** un archivo por turno con las dos entradas de replay completas (crecimiento cuadrático con el largo del encuentro); sólo existe si un entorno de desarrollo nombra el directorio. Conviene un solo archivo por experimento o un formato incremental antes de cualquier uso fuera de las series.
2. **Copia profunda del estado evaluado en memoria** (`_commit_evidence`), conservada para un compromiso futuro. Nunca se serializa; si el sitio se activa alguna vez, decidir cuánto de ese estado debe retenerse.
3. **Límites de un solo proceso de Python:** las constantes de la puerta y los atributos privados son alcanzables por código en proceso; la defensa es la revisión de código (pruebas por AST de que ningún otro módulo las asigna ni lee una concesión de un entorno), no una barrera técnica.
4. **`INVALID_FOR_CONTINUATION` es consultivo hoy** (el motor heredado manda). Si algún día se activa una autoridad, la parada debe ser **efectiva** (el encuentro no continúa en silencio) y eso exige un diseño de interfaz que este ciclo no construye.
5. **Replay parcial por diseño:** reconstruye lo que depende de la corrida; las razones que dependen de la sesión (acciones no soportadas, fallos registrados) sólo se comprueban por coherencia interna.
6. **Guarda del reloj:** el inventario estático no resuelve una clave de `sim_time` guardada en una variable; la cubre el tripwire dinámico sobre la página real. Un llamador nuevo de las dos funciones del motor fuera de la página falla una prueba que fija los llamadores (`test_phase3_site_review.py`).
7. **Sin consumidor de la palabra común:** `COMMON_VIEW_READERS` está vacío; si la docencia pidiera que algún lector la lea, o que el campo heredado la lleve, son paquetes aparte (los tres lectores del motor exigen el procedimiento de enmienda del congelamiento de la Fase 2).

## TD-143 · Fase 3, primer experimento real de autoridad de desarrollo de presión de GI (ciclo del 2026-11-12)

**Cierra o actualiza deuda anterior.** TD-142 §4 (`INVALID_FOR_CONTINUATION` consultivo): **sigue abierta y ahora es relevante** (véase §1). TD-142 §1 y §2 (almacén y copia profunda del sitio dormido): no aplican a este sitio, que tiene su propio almacén (véase §3).
**Deuda nueva (ninguna es del residente; las dos primeras **bloquean** cualquier uso fuera del desarrollo):**
1. **La parada tras un fallo posterior al primer compromiso es consultiva para el encuentro.** El experimento queda `INVALID_FOR_CONTINUATION` y el artefacto lo declara (`mixed_trajectory`, `experiment_outcome`, `post_commit_policy.what_the_page_does`), pero el motor heredado sigue corriendo el encuentro y desde el minuto fallido la presión de la página es la heredada. Una parada **efectiva** (el encuentro no continúa en silencio) exige un diseño de interfaz que este ciclo no construye y que **no** debe inventarse como regla terminal ni como muerte del paciente. Bloquea el uso con residentes.
2. **La concesión vive en el mismo proceso de Python que el sitio.** Está protegida por una huella fijada en el archivo (el módulo no se importa si el cuerpo cambia), por un cuerpo de sólo lectura y por pruebas por AST (ningún otro módulo asigna las constantes ni lee una concesión de un entorno), no por una barrera técnica: código del mismo proceso puede reasignar constantes. La defensa es la revisión de código.
3. **Almacén del sitio real:** un archivo por turno con las entradas de replay completas, incluida la de la superposición (crecimiento cuadrático con el largo del encuentro; sólo existe si un entorno de desarrollo nombra el directorio). Antes de cualquier uso fuera de las series conviene un solo archivo por experimento o un formato incremental.
4. **Semilla de pruebas en `conftest.py`** (`_pressure_grant_test_seam`): las pruebas certificadas anteriores inyectan puntos aprobados de prueba por el registro privado; la semilla responde «sí» a la décima condición **sólo** para una instantánea que no es el punto real registrado, y `@pytest.mark.strict_grant` la apaga. Un sitio abierto con un punto de prueba no lleva concesión ni superposición (comportamiento anterior a la concesión) y es alcanzable sólo inyectando en el registro privado. Conviene migrar esas pruebas a un registro de pruebas propio en un paquete aparte.
5. **La frontera de colapso se lee de la superposición** y es **falla cerrada**: sin superposición (o con una que no es la de la presión) no hay compromiso. Eso es deliberado, pero significa que cualquier defecto de la superposición detiene el experimento antes de comprometer; la superposición es una dependencia del sitio de presión **sólo** dentro de la concesión.
6. **La reafirmación de la presión** (`_reassertion`) existe porque el motor refresca su observable en un turno sin avance y devuelve la presión heredada del minuto ya comprometido. Es una reparación local de un efecto del motor que no se puede editar en esta fase (`family_engine.py` es fuente del congelamiento); si algún día se enmienda el motor, debe retirarse.
7. **Semántica relativa a la llegada y dos casos:** aceptada para GI en desarrollo (FD-AUTH-24); **no** se generaliza a otras familias ni a una población. La divergencia posterior al colapso está excluida de la aprobación (FD-AUTH-23). El mapeo al `mental_status` vivo (C5) sigue bloqueado por los lectores nombrados en TD-141 §3.
8. **Dos bajos de la revisión, declarados (L7, L8):** (L7) `event_provenance.Watch` lee `sbp` al inicio del turno, que tras un compromiso es el común: el aislamiento de eventos y texto frente a la corrida heredada se demostró en las 26 corridas de la serie y en 14 secuencias de esperas de la revisión, no **por construcción**; la diferencia máxima común-heredado de las trayectorias naturales es de ±26 mmHg. (L8) un turno inocuo de cero minutos (una vía central en el minuto 0) detiene el experimento con `NO_COMMON_CANDIDATE_FOR_THIS_MINUTE`: es el comportamiento declarado y previo de las clases no soportadas.
9. **Verificación del artefacto:** el digesto no tiene firma, así que quien reescribe a la vez una razón de parada no derivable (error interno, cambio de configuración, reanudación) y el fallo que la lleva no es refutable desde el artefacto; el replay lo dice (`halt_reason_rederived: False`, `verdict_notes`). Una firma exige una llave, que es decisión de la docencia.
10. **La reanudación se marca, no se previene** (revisión M1): la marca se busca por caso, minuto y presiones comprometidas, y la página (que no se toca en esta fase) sigue ofreciendo la reanudación. Prevenirla exige una decisión de interfaz.
- **Sin cambios de runtime visibles fuera de los valores de presión del experimento de desarrollo:** no se tocaron fisiología, scoring, D1–D5, textos visibles, el primer piloto, corpus, V3 ni baselines; `app.py`, `family_engine.py` y `clinical_core/` no se modificaron. **Validación externa:** sigue en espera.

## TD-144 · Fase 3, parada efectiva del experimento de autoridad de presión de GI (ciclo del 2026-11-12)

**Cierra o actualiza deuda anterior.** TD-143 §1 (la parada era consultiva): **cerrada para el experimento de desarrollo** — tras ≥ 1 compromiso real y un fallo posterior, la sesión queda `INVALID_FOR_CONTINUATION` y **no** continúa (ni tiempo clínico ni acciones; sin retroceso al heredado); el turno que falla sigue siendo el último que corre en el heredado (véase §1 abajo). TD-143 §10 (la reanudación se marca, no se previene): **cerrada** para los encuentros que traen su registro (`phase3_authority_session` viaja en `SESSION_FIELDS`) y para los que pierden el sitio (`RESUMED_WITHOUT_SITE`); **abierta** para el borde de §3. TD-142 §4 (consultivo): **cerrada** por lo mismo. TD-143 §2 (concesión en el mismo proceso), §3 (almacén creciente), §4 a §9: **sin cambio**.
**Deuda nueva (ninguna es del residente; las tres primeras bloquean el uso con residentes):**
1. **El turno que falla ya corrió en el motor heredado** cuando el sitio lo juzga: la parada se aplica desde la siguiente acción, y la presión que la página sigue mostrando después es la heredada de ese turno, **no marcada** como no autoritativa (BAJO-5 de la revisión; ejemplos medidos: 57m 43/26 @182 frente a 55/36 @242; 72f 64/40 @122 frente a 69/46 @212). Cerrarlo exige un diseño de interfaz (mostrar el último estado autoritativo o juzgar el turno **antes** de que el motor lo corra), que no se inventa aquí.
2. **El registro de sesión no tiene firma:** quien reescribe a la vez un registro menos restrictivo y recalcula su digesto no es refutable desde el registro (el sitio vivo y el artefacto siguen ganando si existen). Firmarlo exige una llave: decisión de la docencia.
3. **Borde que abre:** un guardado que pierde a la vez el registro y el sitio, y cuyo motor heredado avanza más allá del último compromiso, no se reconoce (la coincidencia duradera es por caso, minuto y presiones comprometidas). Sólo se cierra con la firma o con un guardado que lleve el artefacto.
4. **Un solo proceso de Python** (P3-260): varios procesos detrás de una dirección comparten sólo el almacén duradero (archivos escritos de una vez; un lector puede encontrar uno parcial y lo omite); dos encuentros de llegada **idéntica** (sólo el arnés sin cabeza; nunca la página real) que divergen a igual duración chocan en el almacén create-only y el segundo **se detiene**.
5. **Resoluciones del operador:** sólo se implementa salir (reiniciar, terminar el intento, volver al tablero); `RESET_FROM_PREAUTHORITY_SNAPSHOT` y `START_NEW_ENCOUNTER` están nombradas y **no construidas**; «Save & return to dashboard» guarda el intento detenido, que reabre detenido.
6. **Recuperación de la Fase 0** (BAJO-6): una orden sana interrumpida y recuperada revierte estado y registro pero no el sitio; la guarda detiene con `RESUMED_WITHOUT_SITE` y deja una marca duradera espuria (falla cerrada, sólo disponibilidad).
7. **Aviso sólo en inglés y de desarrollo:** no es texto del residente ni del primer piloto; un entorno piloto controlado sólo docente exigiría decidir su redacción e idioma.
8. **Una versión anterior de la aplicación que vuelva a guardar el intento pierde la clave nueva** (`phase3_authority_session`); no hay forma de impedirlo desde la capa.
9. **Series y checkpoints:** la serie certificada cambió **sólo** en las 4 filas de sesiones detenidas y el checkpoint P3-249 se regeneró **sólo** en el digesto de la serie; el P3-249 conserva literalmente que la parada era consultiva (lo era entonces) y el checkpoint P3-264 declara que lo **sustituye** en eso y en nada más.
- **Sin cambios de runtime visibles fuera de lo que hace la parada:** no se tocaron fisiología, scoring, D1–D5, el primer piloto, corpus, V3 ni baselines; con las banderas de autoridad apagadas la ejecución es idéntica byte a byte a la del HEAD (probado por el revisor en un GI con 8 pasos). `family_engine.py` y `clinical_core/` no se modificaron; `app.py` sólo cambia en la guarda (los dos chokepoints, las regiones no dibujadas, los botones deshabilitados y los manejadores no reloj). **Validación externa:** sigue en espera.

## TD-145 · Fase 3, turno controlado por la autoridad y ancla de procedencia durable (ciclo del 2026-11-13)

**Cierra o actualiza deuda anterior.** TD-144 §1 (el turno que falla ya corría en el motor heredado cuando el sitio lo juzgaba): **cerrada para el experimento de desarrollo** — tras ≥ 1 compromiso real, un turno que la autoridad rechaza **no ocurre en el encuentro real** (reloj, paciente, libro mayor, eventos, historial y traza idénticos; ningún compromiso nuevo; la parada rige desde ese mismo turno). TD-144 §3 (encuentro que pierde a la vez registro y sitio y cuyo motor heredado avanza): **cerrada** mediante el ancla de procedencia que viaja dentro del paciente guardado; permanece abierto sólo el caso en que no queda **ninguna** evidencia (ni ancla). Detalle y pruebas: `docs/PHASE3_AUTHORITY_TURN_TRANSACTION.md`.
**Deuda nueva o que subsiste (ninguna es del residente; las primeras bloquean el uso con residentes):**
1. **El ancla y el registro de sesión no tienen firma:** quien recalcula el digesto no es refutable. Firmarlos exige una llave: decisión de la docencia.
2. **Un encuentro reconstruido sin ancla, sin registro, sin sitio y sin artefacto alcanzable** (banderas apagadas) no es reconocible; con banderas encendidas y el almacén, el respaldo por caso/minuto/presiones sólo funciona si el motor heredado no avanzó.
3. **La sesión de sombra** conserva en memoria la observación del turno rechazado (no se persiste ni se muestra).
4. **ECG, cancelar pendientes y explicación retrospectiva** no los juzga la autoridad ni son transaccionales (no mueven reloj ni presión); se bloquean al detenerse.
5. **Las restantes de TD-144:** un solo proceso, resoluciones del operador (sólo salir), aviso en inglés de desarrollo, recuperación de la Fase 0 (BAJO-6), versión anterior que re-guarda el intento, dos casos de GI y consciencia común sin mapear.
- **Revisión independiente (P3-276):** H1, M1, M2 y L1–L3 reproducidos y reparados (FD-P3-216); 65 mutantes, 61 muertos y 4 equivalentes declarados. **Punto de control P3-278: veredicto A** (elegible para una revisión docente de un entorno controlado sólo para docentes; no es un piloto ni está listo para residentes). La certificación única y sus cifras se informan fuera de los documentos.
- **Sin cambios visibles fuera de lo que hace el turno controlado:** no se tocaron `clinical_core/`, `family_engine.py`, fisiología, puntuación, D1–D5, el primer piloto, corpus, V3 ni baselines; con las banderas de autoridad apagadas no hay turno transaccional, ancla ni clave de autoridad.

## TD-146 · Fase 3, entorno docente de revisión controlada de la autoridad de presión de GI (ciclo del 2026-11-13)

**Qué es.** Un entorno de desarrollo, sólo para docentes, de un solo proceso y limitado a los dos casos de GI, que no concede nada que la concesión no concediera (`docs/PHASE3_FACULTY_REVIEW_ENVIRONMENT.md`, FD-FAC-01 a FD-FAC-10, FD-P3-217 a FD-P3-220).
**Deuda nueva o que subsiste (ninguna es del residente; todas impiden el uso con residentes o fuera de un proceso):**
1. **El registro de sesión etiqueta mal el linaje (P3-251, `session_record_of`):** empareja la **versión** del núcleo activo (`PHASE2_AMENDMENT_2`) con el **digesto del cierre histórico** de la Fase 2 (`22b90a6f…`), no con el digesto de ese núcleo (`a0af7d08…`). Está certificado y su digesto sella el registro, así que no se corrige aquí; la vista docente muestra el par correcto del grant y el digesto del cierre aparte. Corregirlo exige recertificar el registro.
2. **El registro y el ancla siguen sin firma** (aceptado sólo para esta revisión de un proceso; FD-FAC-05).
3. **Proceso único por almacén en disco local:** no se resuelve el multiproceso ni el despliegue de varias instancias con discos separados; un sistema de archivos de tipo ilegible se informa como no verificable (FD-FAC-06).
4. **ECG, cancelar pendientes y explicación retrospectiva** quedan bloqueados y excluidos tras la parada (FD-FAC-07); **no hay** retomar, retroceder ni reiniciar (FD-FAC-08).
5. **`start_encounter` retoma en silencio un intento activo** en el resto de la app (el lanzador de revisión lo rechaza a propósito): en un entorno que no sea el de revisión sigue ocurriendo, con la consecuencia de un encuentro autoritativo sin su sitio (RESUMED_WITHOUT_SITE).
6. **Cuentas individuales obligatorias:** el modo se niega tras una contraseña compartida; un entorno sin cuentas no puede ser «sólo docentes».
7. **Alarmas, no garantías (revisión P3-288):** el filtro de identificadores de la retroalimentación no reconoce un nombre sin título ni etiqueta; el control de calificaciones del paquete lee palabras de las claves, no el texto libre de los valores; la API interna acepta una instantánea de respuestas ciegas fabricada por quien la llame (la página no la fabrica); el candado detecta un almacén manipulado a mano en la siguiente ejecución de página, no entre dos; el candado sólo vincula procesos en modo de revisión (un proceso sin la bandera puede compartir el almacén: la unicidad es por directorio de almacén, no global).
- **Sin cambios fuera de lo declarado:** no se tocaron `clinical_core/`, `family_engine.py`, fisiología, puntuación, D1–D5, el primer piloto, corpus, V3 ni baselines. Con la bandera del modo ausente la página no evalúa, publica ni importa nada del entorno de revisión.

## TD-147 · Fase 3, primera revisión docente humana: FR-G abierto y norepinefrina en hoja de ruta (ciclo del 2026-11-15)

**Qué es.** El registro de la primera revisión humana de trayectorias (`HUMAN_FACULTY_REVIEW`: `ACCEPT` 1, `ACCEPT_WITH_LIMITATION` 5, `RECALIBRATE` 1, `REJECT` 0), el análisis del único `RECALIBRATE` (FR-G) y la parada con veredicto `B` (`docs/PHASE3_FIRST_FACULTY_REVIEW_ANALYSIS.md`, FD-REVIEW-01 a FD-REVIEW-06, FD-P3-221 a FD-P3-224). **No cambió nada ejecutable.**
**Deuda nueva o que subsiste:**
1. **FR-G (`RECALIBRATE`) sigue abierto, a la espera de una decisión docente** (FD-P3-223). Con la región de volumen cerrada, el curso sin tratar aceptado (tasa de sangrado de 2,5 mL/min) y la expectativa del FR-G, una tiene que ceder. Mientras tanto: el tiempo de ejecución no cambia, el registro humano lo marca `RECALIBRATE` y el elemento original sigue en el conjunto de revisión. No existe `FR-G_V2_CANDIDATE`.
2. **El punto de ejecución del cristaloide está FUERA de la región cerrada, por debajo** (`Rpico` 0,104, `R30` 0,089, `R60` 0,064; `HISTORICAL_PROVISIONAL_NON_SURVIVING_REFERENCE`, TD-88 y §2.4 de la calibración). El FR-G se revisó sobre ese punto. **Al migrar el bloque de volumen a un punto dentro de la región, el FR-G protegerá MÁS** (la parte de la caída de presión sin tratar que evita a los 60 min sube de 63 % a 95 % en el punto menos protector de la región; cota general: ≥ 125 mL retenidos de 1 L en 60 min, es decir ≥ 83 % del sangrado concurrente frente al 55 % de hoy): el conflicto reaparecerá en esa migración si no se decide antes.
3. **Norepinefrina: PRIORIDAD ALTA FUTURA (FD-REVIEW-06), no implementada** *[2026-11-16: es la siguiente prioridad de fisiología tras el cierre de la presión de GI; ver `TD-152`, ítem 6]*. Arquitectura deseada: norepinefrina → **tono vascular** común `T` → presión y perfusión → entrega y deuda posteriores, con interacción de volumen y bomba. Hoy el simulador **se detiene** ante la orden (FR-F, parada correcta aceptada por la revisora). Al abrirlo: un mecanismo GENERAL de tono (no un parche de la orden); un contribuyente en el núcleo común vía un sucesor certificado, en su rama propia (`clinical_core/` no se edita desde la Fase 3); una región de comportamiento docente antes de cualquier autoridad; y su propio escenario en la revisión de trayectorias. No se tocó la parada.
4. **Escala de tiempo de la reversión de la mejoría (P3-309):** sin control de fuente, la mejoría del tratamiento temprano se revierte a −0,20 / −0,22 mmHg/min tras un pico hacia el minuto 65 y cruza por debajo de la llegada hacia el minuto 261; la mejoría inicial es grande (+24 mmHg a los 30 min en el 57 m; +44 en el pico del 72 f). No se pidió cambiarlo y el control de fuente no se inventa (FD-REVIEW-05); queda como dato para la decisión de (1).
5. **Limitaciones aceptadas de FR-A, FR-D y FR-C:** muestreo grueso a 60 min y cursos largos sin tratar como prueba de estrés contrafactual, no como manejo aceptable. No requieren código; deben seguir rotuladas en cualquier material docente que las use.
6. **Las respuestas ciegas Q1–Q5 de la revisora no están en el repositorio** (viven en su almacén local) y no se transcribieron: el registro humano lo dice (`NOT_TRANSCRIBED`). Si se quiere análisis por pregunta, la persona debe aportarlas.
7. **El arnés de reproducción** (`frg_crystalloid_analysis.py`; hoy `test_gi_frg_crystalloid_analysis.py`, FD-P3-238) reproduce las presiones comprometidas redondeadas de las seis trayectorias con serie; **no** sustituye a la página real y su regla de turnos (cinco minutos implícitos tras una orden que no es una reevaluación; la vía no avanza) se infirió de las disposiciones almacenadas y se comprobó contra ellas.
- **Sin cambios fuera de lo declarado:** no se tocaron `clinical_core/`, `family_engine.py`, fisiología, autoridad, concesión, instantánea, puntuación, D1–D5, el primer piloto, corpus, V3 ni baselines. Ni respuestas externas ni nombres de médicos en el repositorio.

## TD-148 · Fase 3, escala absoluta de la tasa de sangrado GI reabierta (ciclo del 2026-11-15)

**Qué es.** El análisis de sólo lectura que siguió a la decisión docente y de arquitectura de reabrir la tasa absoluta (`docs/PHASE3_GI_BLEED_RATE_SCALE.md`, FD-RATE-01 a FD-RATE-08, FD-P3-225 a FD-P3-229). Veredictos: identificabilidad `B` (región conjunta), Enmienda 3 `B` (calibración conjunta tasa × presión; no se abre). **No cambió nada ejecutable.**
**Deuda nueva o que subsiste:**
1. **El FR-G sigue en `RECALIBRATE` y ahora espera el ancla docente de respuesta a la sangre (M1)**, no una tasa: «¿cuánto debe subir la PAS una unidad de glóbulos en la llegada?». Sin esa ancla no hay punto conjunto que elegir y no existe `FR-G_V2_CANDIDATE`.
2. **El punto de ejecución (2,5 mL-eq/min; escala 833,33; posición 0,5) está fuera de las restricciones docentes congeladas por DOS lados:** `tasa/escala` 1,95 % por debajo de la banda común de `U-OUT`, y `FD-BLD-02` incumplida en 72f (una unidad sube el gasto 30,2 %, tope 30 %). Las siete trayectorias revisadas se generaron con ese punto.
3. **La tasa vive dentro de `clinical_core/`** (`legacy_adapter.haemorrhage_from_legacy`: 0,003 × 833,33). Cualquier punto conjunto nuevo exige, además de una instantánea de presión nueva, un sucesor certificado del núcleo o que la tasa pase a venir de la instantánea. No se diseñó ese camino.
4. **La banda declarada de `preload_curve_scale_ml` [600; 1500] es `CANDIDATE` y su canónico tiene procedencia heredada** (TD-130 (23)); `volume_preload_kappa` sigue sin región (TD-130 (24)). Dentro de esa banda un núcleo de cristaloide de la región cerrada deja el FR-G en 40–58 % de la caída evitada; llegar a un tercio exige ~2650 mL-eq (≈ 8 mL/min), fuera de la banda. Extenderla es una decisión, no un cálculo.
5. **Acoplamiento sangre–suero:** en este modelo el efecto de los dos es volumen en los mismos mL, así que la escala que vuelve modesto 1 L lento vuelve débiles dos unidades de glóbulos (FR-B +40 → +5,5 mmHg; FR-E deja de superar la llegada). Si la docencia quiere suero modesto **y** sangre robusta a la vez, eso ya no es calibración: es la retención del cristaloide (Enmienda 3) o un efecto de la sangre que no sea sólo volumen.
6. **Cualquier recalibración conjunta obliga a una nueva revisión humana ciega de TODAS las trayectorias tratadas** (FR-B, FR-C, FR-E y FR-G), no sólo del FR-G: su aceptación no se transfiere.
7. **Identificadores:** el encargo usó «FD-BLD-01» a «FD-BLD-08» para decisiones nuevas, que chocan con las restricciones congeladas `FD-BLD-01` a `FD-BLD-09`. Se registraron como `FD-RATE-01` a `FD-RATE-08`. **Resuelto:** nombre confirmado el 2026-11-15 (FD-P3-230).
8. **Norepinefrina:** sigue siendo prioridad alta futura y **no** se implementó (FD-RATE-07; TD-147 (3)). **Control de fuente:** no se añadió nada (FD-RATE-08); la hemostasia endoscópica heredada existe desde antes y ningún escenario revisado la activa.
9. **Límites del análisis:** una persona revisora, un escenario, un caso; límites de clase (½, ⅓) convencionales; posición `f` fija en 0,5 salvo en la esquina declarada; ventanas amplias de §4 operativas, no docentes.
- **Sin cambios fuera de lo declarado:** no se tocaron `clinical_core/` (digesto vivo = `a0af7d08…`), `family_engine.py`, `gi_pressure_committed`, la concesión, la región de cristaloide, los registros humanos ni los puntos de control anteriores, la puntuación, el primer piloto, corpus, V3 ni baselines.

## TD-149 · Fase 3, factibilidad conjunta tasa × presión de GI con las anclas docentes (ciclo del 2026-11-15)

**Qué es.** El análisis de sólo lectura que probó si la fisiología actual cumple a la vez el curso sin tratar, el ancla de una unidad de glóbulos (FD-RATE-09) y el ancla del cristaloide lento (FD-RATE-10) (`docs/PHASE3_GI_JOINT_FEASIBILITY.md`, FD-RATE-09 a FD-RATE-13, FD-P3-230 a FD-P3-233). Intersección `NONEMPTY`; compuerta `A · CURRENT_PHYSIOLOGY_HAS_FEASIBLE_JOINT_REGION`; la Enmienda 3 **no** se abre. **No cambió nada ejecutable y no se eligió ningún punto.**
**Deuda nueva o que subsiste:**
1. **El veredicto depende de la lectura de la ventana de FD-RATE-09.** Vale con los dos bordes leídos al minuto 30 (fin de la unidad por omisión). Si el piso de +8 mmHg debe verse ya al minuto 15, la intersección con la región de cristaloide cerrada es `EMPTY`. **Resuelto el 2026-11-15:** FD-RATE-14 confirma la lectura al minuto 30 (unidad completa).
2. **La región factible está fuera de lo declarado hoy:** escala 2258–3048 mL-eq, entera sobre la banda `CANDIDATE` [600; 1500] de `preload_curve_scale_ml` (dentro de la banda es `EMPTY` con un núcleo de la región cerrada), y tasa 7,60–9,33 mL-eq/min, 3,04–3,73 × la referencia histórica. Extender la banda es una decisión, no un cálculo.
3. **Es una esquina, no un interior:** parte baja de la ventana de glóbulos (+8,0…+12,2 mmHg), parte alta de la de cristaloide (25,3…35 %), y sólo el 53 % menos retentivo de la región cerrada. Los centros de las dos ventanas (+13 mmHg; 25 %) exigen un núcleo **bajo el piso** de la región cerrada: eso sería reabrirla (FD-RATE-12), no una Enmienda 3.
4. **El punto de ejecución no cumple ninguna de las dos anclas nuevas** (una unidad +26,6 / +29,6 mmHg; litro lento 63 % evitado) y su núcleo de cristaloide está **fuera** de la región cerrada (incumple `FD-BLD-04` y `FD-BLD-05`). Las siete trayectorias revisadas se generaron con ese punto.
5. **Límite de legibilidad del evaluador congelado:** por encima de 9,326 mL-eq/min la lectura de 140 minutos de `FD-BLD-06` (57m) llega a la frontera del núcleo y queda **ilegible** (no incumplida). El tramo 9,33–10,59 cumple las tres anclas pero no se cuenta como verificado. El evaluador no se modificó.
6. **Adoptar cualquier punto exige** una instantánea de presión nueva, un sucesor certificado del núcleo o que la tasa venga de la instantánea (la tasa vive en `clinical_core/legacy_adapter.py`; la banda, en `clinical_core/calibration.py`), mover el núcleo de cristaloide dentro de la región cerrada, y una **nueva revisión humana ciega de FR-B, FR-C, FR-E y FR-G**. Nada de eso se diseñó.
7. **El FR-G sigue en `RECALIBRATE`**, `bleed_ml_per_min` sigue `UNRESOLVED_ABSOLUTE_SCALE` (FD-RATE-11) y no existe `FR-G_V2_CANDIDATE`. **Norepinefrina:** sigue sin implementarse (FD-RATE-07). **Control de fuente:** no se añadió nada; el sangrado se controla contrafactualmente **sólo** en la lectura de una unidad.
8. **Límites del análisis:** anclas «aproximadas» usadas como intervalos cerrados; `f` en 0,5 con 0,4 como sensibilidad; la fibra de núcleos recorre `e` con `s` y `τ` fijos; los umbrales de «débilmente identificada» (× 3) y «numéricamente ambigua» (1 %) son convenciones de este análisis; FC en sombra no informativa en la lectura de una unidad.
- **Sin cambios fuera de lo declarado:** no se tocaron `clinical_core/` (digesto vivo = `a0af7d08…`), `family_engine.py`, `gi_pressure_committed`, la concesión, la región de cristaloide cerrada, los registros humanos ni los puntos de control anteriores, la puntuación, el primer piloto, corpus, V3 ni baselines. **Sin commit ni push de este ciclo** al escribirlo (la autorización cubría sólo P3-326); se publicó después (FD-P3-234).

## TD-150 · Fase 3, región conjunta de GI formalizada y paquete de re-revisión ciega (ciclo del 2026-11-15)

**Qué es.** La formalización de la región conjunta tasa × presión, sus márgenes, tres testigos de prueba y las trayectorias candidatas `JOINT_REGION_V1_CANDIDATE` para una re-revisión humana ciega (`docs/PHASE3_GI_JOINT_REGION.md`, FD-RATE-14 a FD-RATE-20, FD-P3-234 a FD-P3-239). Punto de control `A · JOINT_REGION_READY_FOR_BLINDED_HUMAN_REREVIEW`. **No cambió nada ejecutable y no se eligió ningún punto como calibración.**
**Deuda nueva o que subsiste:**
1. **La re-revisión humana no se ha hecho** *[2026-11-16: reportada como completada y registrada; ver `TD-152`]*. El kit (`faculty_review_kit/region_conjunta_v1/`) está preparado y **no** se probó con ninguna persona; su duración no se midió. Se revisa primero sólo `conjunto_1` (FR-B, FR-C, FR-E, FR-G); los conjuntos de sensibilidad no se abren salvo que se pidan (FD-P3-239). Hasta que exista ese registro humano, ninguna configuración conjunta puede adoptarse (FD-RATE-20).
2. **Las trayectorias tratadas cambian mucho en la región conjunta:** en `CENTER_REFERENCE` la PAS final baja 20 mmHg en FR-B (92 frente a 112), 28 en FR-C, 37 en FR-E y 7 en FR-G. Con el sangrado activo a ≈ 9 mL-eq/min la reanimación con 1 L y 2 unidades apenas supera la pérdida. Es la consecuencia de las dos anclas juntas; su aceptabilidad clínica y educativa es **juicio docente** y este análisis no la afirma.
3. **La región es estrecha:** el mayor margen simultáneo es 0,126 de cada ventana (1,26 mmHg; 2,5 puntos; 1,16 % de `c`); `LOW` no resiste +1 % de tasa sola (se movieron, de uno en uno, la tasa, la escala y el `e` del núcleo; no `s`, `τ` ni la posición de llegada). Los tres testigos son casi indistinguibles en pantalla (≤ 3 mmHg), así que los conjuntos de sensibilidad aportan poco.
4. **La pantalla de revisión no admite candidatos** (conjunto certificado y fijado por digesto): el ciego del kit es **de procedimiento** y nada bloquea la clave. Llevarlos a la pantalla sería un cambio ejecutable con certificación completa; no se autorizó ni se diseñó. **El ciego sólo protege de la identidad de los parámetros a quien no haya leído el material técnico:** el Decision File, este registro, `docs/PHASE3_GI_JOINT_REGION.md` y los informes del ciclo dan las presiones candidatas junto a las revisadas y dicen que `conjunto_1` es `CENTER_REFERENCE`. Una persona revisora que los haya leído no llega ciega a la dirección ni al tamaño del cambio. **Dos diferencias de protocolo** con la primera revisión, que impiden comparar los juicios uno a uno: el juicio global se da aquí en la primera pasada (en la pantalla se pedía tras ver el comparador heredado) y no hay revelado de comparador. **Nota (2026-11-16): superado en parte por `TD-151`:** la re-revisión interactiva (`docs/PHASE3_FACULTY_REREVIEW_INTERACTIVE.md`) lleva el conjunto candidato `CENTER_REFERENCE` a una página de la *Faculty Trajectory Review* con su propio conjunto versionado y fijado; la pantalla de la **primera** revisión sigue sin admitir candidatos. El ciego sigue siendo de procedimiento.
5. **FC y relleno capilar no dependen del testigo:** vienen del motor vigente y pueden mejorar más de lo que muestra la presión candidata (FR-B: 124 → 116/min con +4 mmHg). Límite de la autoridad sólo de presión, más visible cuanto más se aleja la configuración del heredado.
6. **La banda `CANDIDATE` [600; 1500] está marcada como superada sólo fuera del núcleo.** El registro de `clinical_core/calibration.py` sigue diciendo `CANDIDATE [600, 1500]`; llevar la marca ahí, igual que la tasa (que vive en `clinical_core/legacy_adapter.py`), exige un sucesor certificado. El evaluador congelado sigue **leyendo** la hemoglobina a escala 1500 y por eso no lee `FD-BLD-06` (57m) sobre 9,326 mL-eq/min.
7. **Adoptar una configuración sigue exigiendo**, además de la re-revisión: instantánea de presión nueva, sucesor certificado del núcleo (o tasa desde la instantánea), núcleo de cristaloide de ejecución dentro de la región cerrada (hoy está fuera) y una concesión nueva. Nada de eso se diseñó. *[2026-11-16, ciclo de promoción, `TD-153`: la adopción se hizo para desarrollo: instantánea ratificada y concesión `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V2`. **No** hizo falta un sucesor del núcleo: la tasa y el kernel se aplican en la capa de la Fase 3 (veredicto A).]*
8. **Etiquetas reutilizadas:** `LOW`, `CENTER_REFERENCE` y `HIGH` nombran aquí los testigos de prueba de la región conjunta (8,26 / 8,97 / 9,09 mL-eq/min). **No** son los testigos de factibilidad de FD-P3-232 (7,60 / 8,40 / 9,28) ni los testigos de consciencia `LOW` / `CENTER_REFERENCE` / `HIGH` de la sombra de GI (Enmienda 2): comparten etiqueta, no valores. **Convenciones de este análisis, no decisiones docentes:** el piso de robustez (0,05 de cada ventana), la regla «mitad del margen del centro» para `LOW`/`HIGH`, la normalización de márgenes y la familia de núcleos (el menos retentivo en cada profundidad, sobre la rejilla de P3-304).
9. **El FR-G sigue en `RECALIBRATE`**, `bleed_ml_per_min` sigue `UNRESOLVED_ABSOLUTE_SCALE`, la Enmienda 3 sigue cerrada (FD-RATE-19) y la norepinefrina sigue sin implementarse. No se añadió control de fuente.
10. **Regresión de aislamiento en la rama publicada (encontrada en este ciclo).** Tres guardas (`test_shadow_core_isolation`, dos; `test_runtime_shadow_plumbing::test_r13`) fallan en `ddfca36` desde `388f279`, porque los arneses de análisis de los tres ciclos anteriores eran módulos raíz que importaban `clinical_core` y el puente de sombra; las tandas focalizadas de esas publicaciones no incluían esos archivos. **Reparado** (en un commit propio, FD-P3-239)**:** los cuatro arneses son ahora módulos del lado de pruebas (`test_gi_*.py`), sin tocar ninguna guarda ni ningún registro sellado (que siguen nombrando los módulos por su nombre antiguo; equivalencia en `docs/PHASE3_GI_JOINT_REGION.md` §11). Queda como deuda de proceso: una tanda focalizada no certifica una publicación; debe incluir siempre las pruebas que recorren el árbol, y la publicación de este ciclo se condicionó a la suite completa y a las regresiones sobre una huella congelada (FD-P3-238, FD-P3-239).
- **Sin cambios fuera de lo declarado:** no se tocaron `clinical_core/` (digesto vivo = `a0af7d08…`), `family_engine.py`, `gi_pressure_committed`, la concesión, la región de cristaloide cerrada, `faculty_trajectory_review.py`, el conjunto de la primera revisión, los registros humanos ni los puntos de control anteriores, la puntuación, el primer piloto, corpus, V3 ni baselines. La publicación de este ciclo se autorizó después, condicionada a una certificación completa (FD-P3-239).

## TD-151 · Fase 3, re-revisión docente interactiva y ciega de la región conjunta (ciclo del 2026-11-16)

**Qué es.** La re-revisión ciega de FR-B, FR-C, FR-E y FR-G con las trayectorias `CENTER_REFERENCE` en la *Faculty Trajectory Review* existente (`docs/PHASE3_FACULTY_REREVIEW_INTERACTIVE.md`, FD-REREVIEW-01 a FD-REREVIEW-10, FD-P3-240 a FD-P3-245). Sólo capa de UX y plomería de revisión: **no cambió ninguna fisiología, parámetro, trayectoria ni autoridad, no se eligió ningún punto, la Enmienda 3 sigue cerrada.**
**Deuda nueva o que subsiste:**
1. **La re-revisión humana no se ha hecho** *[2026-11-16: reportada como completada; ver `TD-152`]* (nadie contestó por la persona revisora) y la página **no se probó con una persona**; los «≈ 4 min por escenario» son una estimación del autor, no una medición. Se probó con cuentas sintéticas (AppTest sobre la `app.py` real) y con un navegador real sin red.
2. **El ciego es de procedimiento.** La pantalla de primera pasada no lee ni muestra la identidad de la configuración, los otros conjuntos, el comparador ni la revisión anterior, pero: (a) quien haya leído el material técnico (documento del ciclo, Decision File, este registro, informes) sabe que es `CENTER_REFERENCE` y cuáles son las presiones revisadas antes; (b) el desplegable «Review mode» permite abrir la **primera** revisión a mitad de la re-revisión y ver las trayectorias anteriores y los juicios propios; no hay guardia que lo impida *[resuelto el 2026-11-16 por FD-REREVIEW-21: el lanzador no ofrece la primera revisión ni el modo en vivo antes del 4/4; ítem 11]*; (c) las capturas que la persona envía fuera de la aplicación no están bajo control de la aplicación, y la barra lateral muestra el nombre de usuario. **Decisión docente pendiente:** ¿bloquear la primera revisión (y el modo en vivo) mientras la re-revisión esté incompleta? Restringe una función existente y no se hizo.
3. **FC y relleno capilar** son los que mostró el encuentro con la trayectoria anterior (contexto, iguales en todos los conjuntos) y **no se recalcularon para la candidata**: junto a una presión candidata mucho más plana pueden verse incoherentes (FR-E minuto 160: PAS 72 con FC 111 y relleno 3,9 s, cuando la PAS anterior era 109; FR-C minuto 150: relleno 5,2 s con PAS 64) y son un **canal indirecto** de la trayectoria anterior. La pantalla lo dice («they were not recomputed for it») y FD-REREVIEW-08 los pide; quitarlos de la primera pasada era **decisión docente pendiente** (ver también `TD-150`, ítem 5). **Resuelto el 2026-11-16 por FD-REREVIEW-23: se quitan de la primera pasada ciega** (no se recalculan; ítems 12 y 13).
4. **Una diferencia de redacción entre dos fuentes (FR-G):** FD-REREVIEW-07 omite «that»; el kit certificado lo tiene; la pantalla muestra la del kit. Cambiarla exige regenerar el conjunto y repinear su digesto. **Resuelto el 2026-11-16 por FD-REREVIEW-24: se conserva la redacción certificada del kit.**
5. **El modo inicial del lanzador cambió** (la re-revisión, no la primera, es lo que se abre al iniciar sesión): decisión de ingeniería, **pendiente de confirmación docente** (FD-P3-243) *[confirmada el 2026-11-16 por FD-REREVIEW-22]*. Las instrucciones de la primera revisión (`faculty_review_kit/11_revision_de_trayectorias.md`) se actualizaron; sus pruebas eligen el modo de forma explícita.
6. **Registro sin firma, un solo proceso y sin cuentas fuera de la revisión controlada**, como en el entorno docente (FD-FAC): el registro encadenado por hash protege contra accidente, no contra quien tiene acceso al disco. Sin cambio.
7. **Cualquier comparación** con la trayectoria revisada antes, con `LOW`/`HIGH` o con el motor heredado, y cualquier adopción de una configuración, requieren una decisión docente posterior y un paso ejecutable propio (FD-REREVIEW-05; `TD-150`, ítem 7). Nada se diseñó.
8. **Sin prueba automatizada** de que un comentario escrito y seguido de un clic directo en **LOCK FIRST IMPRESSION** o **SUBMIT & NEXT** se guarda (AppTest no simula el desenfoque); se comprobó a mano en un navegador real y la revisión adversarial lo repitió en los cuatro escenarios.
9. **El aviso de cabecera** del lanzador («GI pressure development authority only») describe el entorno y se ve también sobre trayectorias que no son salida de una autoridad; sin cambio.
10. **El kit estático** (`faculty_review_kit/region_conjunta_v1/`) sigue siendo la referencia equivalente y se conserva sin tocar: otro test compara sus archivos con su generador y con registros sellados.
11. **Retención de los otros modos (FD-REREVIEW-21; FD-P3-246).** Mientras la re-revisión de **esa** cuenta no esté completa, el lanzador no ofrece la primera revisión ni el modo en vivo. **Falla cerrada.** Límites que subsisten: (a) es **por cuenta** y por registros que verifican; no hay un candado de proceso ni de disco; (b) un encuentro en vivo que ya estuviera empezado en una pestaña abierta **antes** del parche no se controla desde la pantalla retenida; (c) el material técnico del repositorio sigue siendo legible; el ciego sigue siendo **de procedimiento**; (d) los datos anteriores no se tocan ni se leen desde esa pantalla.
12. **Interruptor del operador nuevo (`MRS_FACULTY_REREVIEW_GATE=off`).** No existía ninguno. Es una variable de entorno del proceso; sólo el valor `off` (sin distinguir mayúsculas ni espacios en los bordes) libera los otros modos (`ON`, vacío u otro valor no liberan). Si el operador lo deja puesto al lanzar la re-revisión humana, **no hay retención**: queda en el procedimiento de operador (`faculty_review_kit/02_preparacion_operador.md`). Las pruebas de la primera revisión y del modo en vivo lo ponen de forma explícita.
13. **FC y relleno capilar siguen guardados** en el conjunto fijado (`c30ab7f1…`, sin cambio) y en el kit estático `faculty_review_kit/region_conjunta_v1/` (`conjunto_*.md`, que otra prueba compara byte a byte); la pantalla de la primera pasada **no los carga** (`blind_view`, `values_table`) y lo dice con una nota. Quien abra el kit estático o el JSON los verá. La llegada de la pantalla aún muestra **SpO₂ y frecuencia respiratoria** de la trayectoria anterior (FD-REREVIEW-23 nombra sólo FC y relleno capilar): quitarlas es un cambio de una línea (`ARRIVAL_SHOWN`), pendiente de decisión docente si se quiere.
14. **La retención no se probó con una persona**: se probó con cuentas sintéticas (AppTest sobre la `app.py` real, pruebas unitarias del predicado y de la retención) y con un navegador real sin red.
- **Sin cambios fuera de lo declarado:** no se tocaron `clinical_core/` (digesto vivo = `a0af7d08…`), `family_engine.py`, `gi_pressure_committed`, la concesión, la región de cristaloide cerrada, el conjunto de la primera revisión, los registros humanos ni los puntos de control anteriores, la puntuación, el primer piloto, corpus, V3 ni baselines.

## TD-152 · Fase 3, ratificación de la región conjunta de GI y cierre de la calibración de presión para desarrollo (ciclo del 2026-11-16)

**Qué es.** El registro de la re-revisión humana ciega (`HUMAN_FACULTY_REREVIEW`: `ACCEPT` 1, `ACCEPT_WITH_LIMITATION` 3, `RECALIBRATE` 0, `REJECT` 0), la ratificación de la región conjunta y de la instantánea `GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1` (`CENTER_REFERENCE`) **para experimentos de desarrollo**, la limitación monitoreada `GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE` y el estado `GI_PRESSURE_DEVELOPMENT_CALIBRATION_CLOSED` (`docs/PHASE3_GI_JOINT_REGION_RATIFICATION.md`, FD-RATIFY-01 a FD-RATIFY-07, FD-P3-248 a FD-P3-251). **Sólo registros, decisiones y documentos: no cambió nada ejecutable**, no hay calibración nueva, ni comparación nueva con el heredado, ni validación clínica.
**Deuda nueva o que subsiste:**
1. **El registro humano de la re-revisión está reportado, no verificado contra el almacén persistido.** El encargo pedía leer el registro persistido; no está en el contenedor (`~/faculty_review/R1/store` vacío). Docencia decidió registrar lo reportado (como P3-301). No verificados: respuestas Q1–Q5 y juicios contra los registros persistidos, orden y finalización persistidos, eventos de bloqueo y envío, comentarios libres. **Acción:** si la persona aporta `trajectory_rereview/`, `trajectory_rereviews/` y `session_summary_*.json`, compararlos con `PHASE3_HUMAN_FACULTY_REREVIEW.json`; **si difieren, detener y reabrir la ratificación.** Es el punto más débil de este cierre.
2. **Limitación monitoreada `GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE`** (FD-RATIFY-02): la respuesta de presión tras cristaloide más glóbulos rojos en FR-B, FR-C y FR-E está en el extremo bajo del rango plausible. `ACCEPTED_WITH_LIMITATION` · `MONITOR` · `NO_CURRENT_RECALIBRATION`. Se reabre sólo si otra familia muestra el mismo déficit, el orden de las intervenciones se vuelve incorrecto, el riesgo educativo pasa a ser material o una revisión docente nueva cambia el juicio; **no** por unos mmHg ni por una preferencia numérica menor. Cualquier material docente que use estas trayectorias debe seguir diciéndolo.
3. **La instantánea es un registro; no está vinculada a la autoridad viva.** La autoridad de desarrollo de presión de GI (`gi_pressure_committed`) no cambió y sigue corriendo la configuración que mostró la **primera** revisión; las trayectorias `CENTER_REFERENCE` que se aceptaron salen del arnés de la región conjunta. **Vincularla es un paso ejecutable aparte** y `TD-150`, ítem 7, sigue vigente: instantánea de presión nueva, sucesor certificado del núcleo (o tasa desde la instantánea), núcleo de cristaloide de ejecución dentro de la región cerrada (hoy está fuera) y una concesión nueva, más su recertificación. **Nada de eso se diseñó ni se autorizó.** Mientras tanto, lo que `TD-147` (ítems 1 y 2: FR-G, punto de cristaloide fuera de la región) describe **sigue siendo cierto de la configuración viva** y está resuelto sólo para el objeto de desarrollo ratificado. La condición de `FD-RATE-20` (no adoptar sin un registro humano) deja de bloquear el **diseño** de esa adopción, pero **no** la autoriza. **Decisión pendiente.** *[2026-11-16, ciclo de promoción, `TD-153`: **vinculada**. La autoridad viva de desarrollo ejecuta ahora esta instantánea (concesión V2); el texto de arriba es la situación al momento de la ratificación y se conserva.]*
4. **La re-revisión fue sólo de presión** (FD-REREVIEW-23): no hay juicio humano sobre FC, relleno capilar ni otros canales con esta configuración, y la llegada mostró SpO₂ y frecuencia respiratoria de la trayectoria anterior.
5. **Alcance de la evidencia:** una persona revisora, cuatro escenarios, dos casos de GI, tres de cuatro con limitación. **No** es validación clínica y **no** generaliza a otras familias ni a otras intervenciones.
6. **Siguiente prioridad de fisiología: vía común de tono vascular / vasopresor** (extiende `TD-147`, ítem 3; FD-P3-250). Arquitectura deseada: norepinefrina → tono vascular común `T` → presión y perfusión → entrega y deuda posteriores, con interacción de volumen / precarga y de bomba / flujo anterógrado. **No implementada**; hoy el simulador sigue deteniéndose ante la orden (FR-F, parada correcta). Se abre con un encargo propio y un mecanismo GENERAL de tono, no un parche de la orden.
7. **La región se ratifica como objeto correlacionado:** cualquier uso futuro debe conservar `tasa = c × escala` y el núcleo del cristaloide juntos; proyectarla en rangos independientes admite combinaciones inviables (`TD-148` a `TD-150`).
8. **Reapertura por evidencia futura** (FD-RATIFY-07): una contradicción entre familias, un efecto educativo peligroso, un fallo ante una intervención nueva o un fallo de generalización. Las diferencias numéricas menores de preferencia no la reabren.
- **Sin cambios fuera de lo declarado:** no se tocaron `clinical_core/` (digesto vivo = `a0af7d08…`), `family_engine.py`, la fisiología, `gi_pressure_committed`, la concesión, la autoridad, la región de cristaloide cerrada, el registro de la región, el conjunto de la primera revisión ni el de la re-revisión, los registros humanos anteriores, la puntuación, el primer piloto, corpus, V3 ni baselines. Ni respuestas externas ni nombres de médicos en el repositorio.

## TD-153 · Fase 3, promoción de la instantánea ratificada de presión de GI a autoridad viva de desarrollo (ciclo del 2026-11-16)

**Qué es.** La autoridad viva de desarrollo de presión de GI (`sbp`, `dbp`, `map`; sólo `gi_bleed_57m` y `gi_bleed_72f`; sólo desarrollo) ejecuta ahora **exactamente** `GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1` (`CENTER_REFERENCE`) en lugar de `gi_pressure_committed`: vínculo `runtime_pressure_snapshot.py`, aprobación registrada junto a la anterior y concesión `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V2` (la V1 no se tocó). Veredicto de sucesor **A** (sin núcleo sucesor). Detalle: `docs/PHASE3_GI_PRESSURE_PROMOTION.md`; decisiones FD-PROMOTE-01 a FD-PROMOTE-07 y FD-P3-252 a FD-P3-256.
**Deuda nueva o que subsiste:**
1. *[2026-11-17, resuelto por FD-TONE-09 y FD-P3-257: una concesión reemplazada ya no abre sesiones nuevas por configuración ordinaria; sólo una reconstrucción histórica declarada. Ver `TD-155`.]* **Decisión docente pendiente: retirar la V1 de la activación.** La V1 y el punto anterior siguen **registrados y ejecutables** (repetir artefactos antiguos; suites de maquinaria). Sólo el entorno docente de revisión exige V2 en sesiones nuevas. Si la docencia quiere que ninguna configuración nueva pueda arrancar la V1, es un cambio aparte (y obligaría a reescribir las suites que aún la usan). No se hizo sin esa decisión.
2. **Los registros ratificados dicen, tal como se decidió, que la instantánea no estaba vinculada a la autoridad viva y que nada ejecutable cambió.** Son históricos y están fijados por huella; siguen diciéndolo. La afirmación vigente es la de este ciclo. Nota fechada en `docs/PHASE3_GI_JOINT_REGION_RATIFICATION.md` y en `CLAUDE.md`.
3. *[2026-11-17: la regla general es ahora el contrato de versionado de P3-388 (FD-RECORD-01 a FD-RECORD-04, `TD-154`); estos registros quedan fijados byte a byte en el índice como `LEGACY_UNVERSIONED`.]* **Registros derivados del código encadenados por huella.** Los puntos de control de presión, de parada efectiva, de turno, del sitio dormido, de la serie, del par dormido y del entorno de revisión **no se regeneraron** (el del P3-300 está fijado por cuatro pruebas y embebe las huellas de otros). Sus pruebas aceptan **un** delta declarado: la lista de aprobaciones registradas ahora incluye la instantánea promovida (`test_phase3_promotion_record_delta.py`). **Riesgo:** si un ciclo futuro vuelve a cambiar esa lista, el delta debe extenderse de forma explícita; conviene decidir, antes de que se acumulen, un esquema de versionado de registros históricos.
4. **FR-A y FR-D con la configuración ratificada no pasaron por la re-revisión humana.** La re-revisión ciega fue de FR-B, FR-C, FR-E y FR-G (FD-REREVIEW-23). El deterioro sin tratar (FR-A, FR-D) se probó **por máquina** (sigue deteniéndose en la frontera de colapso con los mismos minutos comprometidos) pero **no** lo vio una persona con esta configuración. Con la hemorragia más rápida el colapso se **establece antes** (minuto 183 frente a 207); es coherente con la configuración ratificada, no una regresión, pero es comportamiento que la docencia no revisó.
5. **Entorno de revisión:** un proceso lanzado con el id anterior se **niega** (falla cerrado): es lo esperado. Las instrucciones del operador (kit, entorno, re-revisión) llevan una nota fechada con el id vigente.
6. **Limitación monitoreada `GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE`** (FD-RATIFY-02): **sigue vigente**; la promoción no la tocó (FD-PROMOTE-07).
7. **Endurecimiento de la verificación de artefactos** (hallazgo reproducido y reparado al probar la repetición, y ampliado por la revisión adversarial): toda identidad de instantánea que declara un artefacto debe ser la que liga su concesión **y** cada escenario capturado debe llevar los seis valores de esa instantánea. No cambia artefactos legítimos; sí rechaza un artefacto renombrado de forma coherente como la otra versión aunque se vuelva a sellar. **Límite que subsiste:** los artefactos siguen sin firma; quien reescriba a la vez valores, minutos y digestos coherentes no es refutable desde el artefacto.
7b. **Límites que dejó la revisión adversarial:** el evaluador en seco del par sigue vinculando el punto anterior aunque el entorno nombre V2 (dormido, sin autoridad); no hay `.gitattributes` que fije LF en los JSON fijados por huella (un *checkout* con CRLF haría que el vínculo se niegue: falla cerrado); una sesión de sombra corre la configuración promovida si el entorno nombra V2 aunque la bandera de autoridad esté apagada (no autoritativa).
8. **No es validación clínica**, ni calibración clínica, ni autoridad de producción, ni despliegue a residentes; la evidencia sigue siendo una persona revisora, cuatro escenarios, dos casos (TD-152, ítem 5), y su registro está **reportado, no verificado contra el almacén persistido** (TD-152, ítem 1).
9. **Siguiente prioridad de fisiología (sin implementar):** la vía común de tono vascular / vasopresor (FD-REVIEW-06; TD-152, ítem 6). *[2026-11-17: implementada **sólo en la sombra y apagada por omisión** como Enmienda 3; ver `TD-155`.]*
- **Sin cambios fuera de lo declarado:** no se tocaron `clinical_core/` (digesto vivo = `a0af7d08…`), `family_engine.py`, la fisiología, `LOW`/`HIGH`, el registro de la instantánea ni el de su ratificación ni el de la región, los registros humanos, la puntuación, el primer piloto, corpus, V3 ni baselines. Ni respuestas externas, ni IA, ni correo.

## TD-154 · Fase 3, versionado de registros históricos derivados de código (ciclo del 2026-11-17)

**Qué es.** El contrato de P3-388 (FD-RECORD-01 a FD-RECORD-04, FD-P3-258): un registro generado es inmutable, dice qué lo generó (bloque `provenance`, sello `record_digest`), se compara con una regeneración sólo bajo el mismo código generador, y una representación más nueva es un registro sucesor. `historical_records.py`, `docs/revision/HISTORICAL_RECORD_INDEX.json` y `docs/PHASE3_HISTORICAL_RECORD_VERSIONING.md`.
**Deuda nueva o que subsiste:**
1. **Los 101 registros anteriores no llevan procedencia** (`LEGACY_UNVERSIONED`): el índice sólo fija sus bytes. No se les inventó un bloque que no se registró al generarlos. Migrarlos a sucesores `VERSIONED` sólo tiene sentido cuando haga falta una representación nueva.
2. **El índice cubre `docs/revision/*.json`.** No cubre `faculty_review_kit/` ni otros directorios con evidencia generada; ampliarlo es una decisión pendiente.
3. **Las pruebas «regenerar y comparar» anteriores no se reescribieron en bloque.** Las que este ciclo tocó dejaron de regenerar (comparan lo que el registro dice de sí mismo); el resto sigue como estaba y volverá a plantear el problema cuando su generador cambie: entonces se aplica el contrato (registro sucesor), no una excepción.
4. **La comparación bajo «el mismo código generador» se salta cuando el código cambió** (por diseño). Lo que queda protegido entonces es el registro (sello, índice) y el comportamiento vivo (pruebas de comportamiento), no la igualdad entre ambos.
5. **Sin firma.** El sello detecta una edición descuidada, no una reescritura coherente de contenido, sello e índice a la vez (el mismo límite que los artefactos de autoridad, `TD-153` ítem 7).

## TD-155 · Fase 3, vía común de tono vascular y primer vasopresor: Enmienda 3 en la sombra (ciclo del 2026-11-17)

**Qué es.** La Enmienda 3 del núcleo común (FD-TONE-01 a FD-TONE-12, FD-P3-257 a FD-P3-264): un estado general, el soporte vasoconstrictor (`aux.vasoconstrictor_support`), que multiplica el objetivo de tono por `K(u) = 1 + k·u/(1+u)`; un primer escritor, la infusión de norepinefrina a tasa fija; y su mapeo de desarrollo en la sombra (`runtime_tone_support.py`). **Apagada por omisión**, sin autoridad, invisible para el residente y ausente de la puntuación. La concesión viva es la V3, un re-ligado puro de linaje de la V2. Detalle: `docs/PHASE3_COMMON_VASCULAR_TONE.md` y `docs/revision/PHASE2_AMENDMENT_3.md`.
**Deuda nueva o que subsiste:**
1. **El gasto y la entrega nunca suben con el tono**, y la sensibilidad a la poscarga es **un solo número** para toda bomba y todo volumen: un ventrículo que falla no pierde más gasto por unidad de poscarga. Es la limitación de mayor peso para el choque cardiogénico. **Decisión docente pendiente:** si hace falta una sensibilidad dependiente de la bomba antes de cualquier uso educativo del vasopresor.
2. **Sin retorno venoso, sin inotropismo y sin efecto coronario.** El soporte sólo constriñe.
3. **El factor es sobre la presión de llegada del propio paciente:** la misma orden compra más mmHg con una llegada hipertensa. Quien llega vasoconstreñido no está más cerca del techo, y quien llega **ya con un vasopresor** no puede representarse (la llegada es la escala).
4. **El agua pulmonar no lee el tono; el sangrado no depende de la presión.**
5. **No hay caso distributivo autorado.** El lector vasodilatador sigue `SYNTHETIC_ONLY`; el caso en que el vasopresor es el fármaco correcto sólo existe como sonda del núcleo.
6. **Sólo se mapea la primera orden de norepinefrina del encuentro, y sólo si es `start` a tasa fija en `mcg/min`.** Detener, titular, reiniciar, la dosis por peso y toda orden posterior a la primera son brechas declaradas: desde esa orden la corrida de sombra deja de reflejar el vasopresor del encuentro, y lo dice. Si la primera no es mapeable, ninguna posterior la reemplaza. *[2026-11-18, titulación: el mapeo de desarrollo lee ahora la historia de tasas —inicio, aumento, disminución, suspensión y reinicio, en mcg/min— por un solo escritor; la dosis por peso sigue sin mapearse; ver `TD-158`.]*
7. **La región es de desarrollo y ningún testigo está elegido** (todas las confianzas menores de 0,80). La cota superior de `tone_gain` (0,9) la fija la guarda del propio núcleo, no la clínica. *[2026-11-18, ratificación: la revisión humana multiescenario se reportó y `CENTER_REFERENCE` quedó ratificado como `COMMON_TONE_DEVELOPMENT_SNAPSHOT_V1`, sólo para desarrollo; `LOW` y `HIGH` siguen de prueba; todas las confianzas de la región siguen por debajo de 0,80; ver `TD-157`.]*
8. **FR-F es un candidato sin veredicto.** Falta la decisión docente de cómo presentarlo a una persona (qué testigos, a ciegas o no, con qué preguntas); no hay conjunto de revisión ni pantalla. *[2026-11-18, ratificación: FR-F recibió el veredicto humano `ACCEPT_WITH_LIMITATION` en la revisión multiescenario; ver `TD-157`.]*
9. **Las lecturas de consciencia se toman de la presión: con soporte leen mejor mientras el gasto y la entrega son menores** (la escalera directa de presión, y la conjunción de colapso blando de la Enmienda 2, que el soporte retrasa). El núcleo lo muestra en una sonda (`consciousness_reading`) y no lo juzga; el mapeo de desarrollo **rechaza** combinarse con un testigo de la Enmienda 2 y una corrida con soporte de tono no abre el conjunto de testigos de consciencia. **Decisión docente pendiente** antes de cualquier uso conjunto.
10. **Las suites anteriores que ejercitan el punto de presión anterior lo hacen como reconstrucción histórica declarada** (una *fixture* de sesión en `conftest.py` y cinco entornos explícitos). La configuración ordinaria se defiende en `test_phase3_grant_supersession.py`.
11. **El motor heredado conserva su propia regla de norepinefrina** (un bono fijo en mmHg, la forma que este ciclo prohíbe para el núcleo común). Sigue siendo la única autoridad en tiempo de ejecución y no se tocó: lo que ve hoy un residente ante esa orden es esa regla.
12. **No es validación clínica**, ni calibración, ni dosis-respuesta, ni autoridad de producción, ni despliegue a residentes.
13. **Rejilla de los escritores.** El aporte de cada escritor se guarda en múltiplos de 2⁻⁴⁰ y se rechaza un soporte estacionario de 2¹⁰ semiefectos o más: es lo que hace exacta la suma del estado (hallazgo H1 de la revisión adversarial). Es una regla de representación; un escritor futuro debe respetarla (`vascular_support.on_the_grid`) o el invariante de conservación del minuto lo rechaza.
14. **Las trazas de sombra almacenadas bajo la Enmienda 2 no se repiten sobre el núcleo vivo** (comportamiento preexistente en cada cambio de miembro del linaje): quedan como registro de lo que aquel núcleo produjo.
15. **Los mutantes sembrados de este ciclo son una herramienta de trabajo fuera del repositorio**, no una suite permanente.
- **Sin cambios fuera de lo declarado:** no se tocaron `family_engine.py`, `GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1` ni su configuración ejecutable, las concesiones V1 y V2, `LOW`/`HIGH` de GI, la limitación `GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE`, `SUPPORTED_ACTIONS`, la autoridad de consciencia ni la terminal, la página, la puntuación, el primer piloto, corpus, V3 ni baselines. Sin control de fuente. Ni respuestas externas, ni IA de la app, ni correo.

## TD-156 · Fase 3, revisión docente multiescenario de la vía común de tono vascular / norepinefrina (ciclo del 2026-11-18)

Capa de revisión (UX y persistencia) sobre trayectorias ya certificadas; **no** cambia fisiología, parámetros, trayectorias, autoridad ni el primer piloto. Detalle: `docs/PHASE3_COMMON_TONE_FACULTY_REVIEW.md`; decisiones FD-TONEREV-01 a FD-TONEREV-07 y FD-P3-265 a FD-P3-268.

1. **La revisión humana no se hizo.** Todo lo que sigue depende de lo que la persona revisora juzgue; nada de esto es una aceptación del tono, de la norepinefrina ni de ningún testigo. *[2026-11-18, ratificación: la revisión se reportó después como completada (`ACCEPT` 1, `ACCEPT_WITH_LIMITATION` 3, `RECALIBRATE` 0, `REJECT` 1) y se ratificó para desarrollo; ver `TD-157`. La frase «la revisión humana no se hizo» era cierta al escribir este ítem.]*
2. **Edema pulmonar hipertenso, sin corregir a propósito.** El caso autoral (218/116 mmHg) sube a 260/138 mmHg ante la orden (sin indicación clínica de un vasopresor ahí). Se incluyó porque el encargo lo exige; el eje del gráfico se adapta para no recortarlo. Se espera una respuesta de riesgo educativo o de magnitud; no se tocó la fisiología.
3. **Opioide y asma excluidos** (trayectoria exacta reproducible, sin sentido clínico para esta pregunta): si la persona docente quiere verlos, es una decisión suya y una variante del conjunto, no un cambio de este.
4. **Sin FC ni relleno capilar** en las trayectorias (no se recalcularon); sin consciencia, flujo, entrega, deuda ni colapso. `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` y `COMMON_TONE_PUMP_DEPENDENCE_NOT_YET_VALIDATED` quedan registradas y sólo se muestran en el resumen final.
5. **Bloqueos del lanzador.** Sigue vigente FD-REREVIEW-21 (el modo de tono no se ofrece mientras la re-revisión de esa cuenta esté incompleta en su almacén; el operador usa `MRS_FACULTY_REREVIEW_GATE=off` si sabe que ya se hizo en otro lugar) y se añadió el de esta revisión: hasta el quinto envío verificado no se ofrece ningún otro modo (`MRS_FACULTY_TONE_GATE=off` lo suelta). Si alguna de esas decisiones debe cambiar (por ejemplo, ofrecer el modo de tono también durante el bloqueo de la re-revisión) es una decisión docente.
6. **Sin firma** del registro del conjunto (sello y digesto fijado en código detectan una edición descuidada, no una reescritura coherente de contenido, sello e índice): el mismo límite que `TD-153` ítem 7; aceptado para una revisión de un solo proceso.
7. **El generador excluye de su huella los dos módulos de revisión** (el que carga el conjunto guarda su digesto): cualquier cambio posterior en otro módulo de aplicación obliga a regenerar el registro antes de publicarlo; publicado, es inmutable (FD-RECORD-01) y un cambio es un registro sucesor.
8. **`pressure_chart`** (compartido con las revisiones anteriores) ganó dos parámetros opcionales con sus valores anteriores por omisión; una prueba lo ata. El aviso del lanzador depende ahora del modo en vigor.
9. **Sin exportación ni persistencia de capturas**: la captura de pantalla es el medio de compartir; el resumen técnico de la sesión se escribe solo, en el almacén de la revisión, y no se muestra.
10. **Sensibilidad:** el gráfico dibuja la PAM de los tres ajustes (la tabla da PAS/PAD (PAM)); la regla de materialidad es de ingeniería (10 mmHg de PAM o 15 mmHg de PAS) y los cinco escenarios la cumplen. No se elige testigo.
11. **Sin cambios fuera de lo declarado:** no se tocó `clinical_core/`, `family_engine.py`, la instantánea de presión de GI, las concesiones, la autoridad de consciencia ni la terminal, la página del encuentro, la puntuación, el primer piloto, corpus, V3 ni baselines. Sin control de fuente. Ni respuestas externas, ni IA de la app, ni correo.


## TD-157 · Fase 3, ratificación de la instantánea de desarrollo de la vía común de tono vascular (ciclo del 2026-11-18)

Registro de decisión sobre lo ya certificado; **no** cambia fisiología, parámetros, trayectorias, acoplamiento con la poscarga, autoridad, puntuación ni el primer piloto. Detalle: `docs/PHASE3_COMMON_TONE_RATIFICATION.md`; decisiones FD-TONE-RATIFY-01 a FD-TONE-RATIFY-09 y FD-P3-269 a FD-P3-272.

1. **El registro humano es reportado, no verificado contra el almacén persistido** (`HUMAN_FACULTY_REVIEW_REPORTED_NOT_STORE_VERIFIED`): el almacén de esa revisión no está en el repositorio ni en el contenedor. No se verificaron las respuestas ni los juicios contra los registros por evento, el orden persistido, el estado de finalización, los eventos de bloqueo y envío ni la apertura del chequeo opcional de sensibilidad; no se reportaron comentarios libres (`NONE_REPORTED`) y no se registra la identidad de la persona revisora. Se cierra si se aporta el almacén y se compara.
2. **Una persona revisora, cinco escenarios, un solo orden** (un inicio a tasa fija), sólo presión (sin FC ni relleno capilar, que no se recalcularon). No es validación clínica ni calibración.
3. **La instantánea es un registro que nada ejecutable lee.** `runtime_tone_support.py` sigue tomando un nombre de testigo para una copia de desarrollo en la sombra; ningún adaptador registrado declara el lector; la autoridad viva de presión de GI sigue deteniéndose ante la orden de norepinefrina. Vincular algo a la instantánea es un paso ejecutable aparte con su propia autorización y recertificación.
4. **Los registros certificados anteriores siguen diciendo `chosen_witness: null`** (sondas y candidato FR-F): son historia inmutable (FD-RECORD-01); la ratificación es el registro que dice cuál testigo se revisó. Quien lea uno de ellos solo debe leer también la ratificación.
5. **`COMMON_TONE_PUMP_DEPENDENCE_NOT_YET_VALIDATED` (monitoreada).** El costo de salida del tono es una sensibilidad para toda bomba y todo volumen: la limitación de mayor peso para el choque cardiogénico (`TD-155`, ítem 1). Bloquea la promoción educativa del comportamiento del vasopresor en familias limitadas por la bomba, no el desarrollo del mecanismo. No se hace una poscarga específica de la bomba ni una recalibración global; se reabre sólo con una revisión docente que la pida, otra familia limitada por la bomba con el mismo déficit, o una propuesta de uso educativo.
6. **`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` (abierta).** Las lecturas de consciencia salen de la presión y con soporte leen mejor mientras el gasto y la entrega son menores (`TD-155`, ítem 9); sigue bloqueada su interpretación bajo soporte activo, sin autoridad de consciencia ni interpretación visible.
7. **`TITRATION_AND_STOP_NOT_SUPPORTED` (siguiente prioridad de manejo, sin implementar).** Sólo se mapea el primer inicio a tasa fija en mcg/min (`TD-155`, ítem 6). Siguiente objetivo: `NOREPINEPHRINE_TITRATION_AND_STOP_SEMANTICS` (iniciar, aumentar, disminuir y suspender por el mismo escritor común, sin atajo fármaco → mmHg, sin escritores en competencia, sin ramas por caso). Primer paso cuando se autorice: auditar qué refleja el motor ante un cambio de tasa y una suspensión y cómo el escritor representa una tasa que cambia en el tiempo. **No autorizado.** *[2026-11-18, titulación: autorizado por FD-TITRATE-01 e implementado en la sombra de desarrollo; ver `TD-158`. La frase «no autorizado» era cierta al escribir este ítem.]*
8. **Edema pulmonar hipertenso = `INAPPROPRIATE_INTERVENTION_CONTEXT`.** No se construyó el escenario de control negativo; sigue en el conjunto de la revisión tal como se certificó. Si se construye es una decisión docente; la norepinefrina no se hace indisponible y su fisiología no se altera.
9. **El mecanismo es proporcional por construcción:** la ganancia absoluta crece con la presión de llegada (edema: de 150 a 178,9 mmHg de PAM a los 30 minutos). Documentado; no se cambió. Es la lectura del modelo, no un juicio.
10. **Sensibilidad LOW/HIGH no corrida y no requerida** (FD-TONE-RATIFY-09); el *chequeo opcional* de esa revisión no se reportó.
11. **Sin firma** de los tres registros (sello y digesto en el índice detectan una edición descuidada, no una reescritura coherente de contenido, sello e índice): el mismo límite que `TD-153`, ítem 7 y `TD-156`, ítem 6.
12. **El generador (`test_tone_ratification_analysis.py`) fija en la huella el núcleo certificado y los arneses de tono, no todos los módulos de la raíz:** los registros copian lo certificado; un cambio posterior en un módulo no relacionado no los invalida y publicados son inmutables (FD-RECORD-01); un cambio es un registro sucesor.
13. **Sin cambios fuera de lo declarado:** no se tocó `clinical_core/`, `family_engine.py`, la instantánea de presión de GI ni su configuración, las concesiones, la autoridad de consciencia ni la terminal, la página del encuentro, la puntuación, el primer piloto, el lector, corpus, V3 ni baselines. Sin control de fuente, sin recalibración de GI. Ni respuestas externas, ni IA de la app, ni correo. **No es validación clínica**, ni aprobación para residentes.


## TD-158 · Fase 3, titulación y suspensión de norepinefrina por la vía común de tono (ciclo del 2026-11-18, cerrado el 2026-11-19)

Semántica de órdenes en la sombra de desarrollo; **no** cambia fisiología, constantes del tono, acoplamiento con la poscarga, autoridad, puntuación ni el primer piloto, y **no** edita `clinical_core/`. Detalle: `docs/PHASE3_NOREPINEPHRINE_TITRATION.md`; decisiones FD-TITRATE-01 a FD-TITRATE-13 y FD-P3-273 a FD-P3-276.

1. **Ninguna persona docente ha revisado una trayectoria de titulación.** La regla del cambio de tasa (constante de inicio mientras el aporte está por debajo del objetivo, de cese mientras está por encima) es la extensión continua del inicio ya revisado y de la suspensión del núcleo; es la más simple con esas propiedades, no la única concebible. Las sondas leen dirección, tiempo, orden, suavidad y cese, no mmHg. Es la siguiente acción humana.
2. **El espejo entrega la orden tal como se escribió, antes de que el motor la resuelva o la complete** (hallazgo bloqueante de la revisión adversarial). Consecuencias, hoy: (a) una orden que no nombra el fármaco («stop the infusion», «increase the infusion rate to 20 mcg/min») llega como `infusion_adjustment` con el recibo vacío, y con la norepinefrina en curso **cierra** la infusión; (b) un ajuste escrito sin unidades («increase norepinephrine to 12») se rechaza y también la cierra. En ambos casos la corrida lo declara, sigue calculando la historia que había mapeado y **deja de mostrar lo que corre el motor**, incluso ante una suspensión explícita posterior. La reparación de fondo —que el espejo entregue la orden **asentada** por el motor— es un cambio en `runtime_shadow`, compartido por todos los adaptadores, y no se hizo: decisión abierta.
3. **Defecto heredado, fuera del paquete:** «titrate norepinephrine to MAP 65» se interpreta como un ajuste a tasa 65 sin unidades, y el motor heredado lo ejecuta como 65 mcg/min cuando hay una infusión en curso. El mapeo lo rechaza. Hay que resolverlo antes de que la sombra pueda leer la orden asentada por el motor (ítem 2).
4. **El escritor de la historia de tasas vive en la capa de la Fase 3** (`runtime_tone_support.NorepinephrineRateHistory`, subclase del escritor del núcleo), no en `clinical_core/`: lo cubre la huella de la capa y sus pruebas, no el digesto del núcleo. Si alguna vez se quiere dentro del núcleo, es un sucesor del linaje y una decisión docente; hoy no hace falta.
5. **Una historia de tasas sólo se repite en un proceso que haya cargado el módulo de desarrollo** (ahí se registra su tipo); en otro, el artefacto se rechaza por nombre. Los artefactos de un solo inicio no lo nombran y se repiten igual que antes. El tipo queda listado dentro de las vistas históricas del linaje, que filtran sólo por los tipos nuevos del núcleo: nada lo construye allí, pero es una presencia que el núcleo no declara. **Dependencia de orden previa, encontrada por la certificación y no causada por este paquete** (falla igual en la base `b087215`): `integration.from_spec` importa `clinical_core.vascular_support` de forma perezosa; si esa primera importación ocurre bajo una vista histórica de alcance de módulo (la instala `test_clinical_core_edema_migration.py`), el escritor `norepinephrine` del núcleo se registra en el registro sustituido y, al terminar la vista, falta en el registro vivo por el resto del proceso. Una corrida de tono posterior construía entonces un escritor que su propio artefacto no podía reconstruir. El mapeo registra ahora los **dos** escritores que construye cada vez que construye (`ensure_registered`), lo que repara las corridas de tono; la causa —el alta perezosa del núcleo bajo una vista— sigue en `clinical_core/`, que no se edita, y puede afectar a cualquier otro tipo del núcleo que se importe por primera vez bajo una vista.
6. **Fallo cerrado que conserva lo mapeado.** Tras una orden rechazada la infusión queda cerrada: la corrida conserva la historia que había mapeado (la última tasa válida sigue corriendo), declara cada orden posterior como brecha y dice que ya no refleja el vasopresor. No adivina la tasa real del motor; tampoco la corrige si una orden posterior la volviera a fijar. Si eso debe cambiar es una decisión docente.
7. **La corrida debe haber visto iniciar la infusión:** un ajuste, una continuación o una suspensión como primera orden se rechazan (como ya estaba certificado), y ninguna orden posterior ocupa su lugar. Un caso que llegue con un vasopresor ya en curso sigue sin representarse (`TD-155`, ítem 3).
8. **Un ajuste con la infusión suspendida se lee como reinicio.** El motor real rechaza esa orden (no hay infusión activa), así que hoy no puede llegar; si llegara, el mapeo la lee como reinicio. Si debe rechazarse es una decisión docente.
9. **Dosis por peso (mcg/kg/min): rechazada, nunca convertida** (FD-TITRATE-06). El motor heredado sí la convierte y la ejecuta, de modo que en ese encuentro la corrida de desarrollo no refleja el vasopresor y lo declara.
10. **Una orden que el motor ejecutó en un intervalo que la sesión no observó** (una orden retenida liberada sin recibo) la declara la sesión, no este mapeo: la corrida no puede saber que la infusión cambió. Límite preexistente de toda orden, ahora relevante para una infusión.
11. **Dentro de un minuto la infusión lleva una sola orden, la última válida.** Las reemplazadas, y una suspensión cuando nada había corrido, no construyen nada y se declaran así. Una orden declarada nunca pasa a ser llevada cuando llegan más órdenes (las brechas de la sesión sólo se acumulan); el único caso en que una razón cambia es una contradicción de reloj posterior, que rechaza todo el flujo.
12. **El escritor valida su contabilidad contra sí mismo** (una orden por minuto, resultados recalculados, especificación con sus cuatro campos nombrados). No puede comprobar que las órdenes que nombra sean las del encuentro: eso lo sostiene el artefacto. El replay del núcleo no coteja las constantes del testigo de una especificación con el testigo declarado ni exige un solo escritor del tipo; es conducta del núcleo, que no se edita.
13. **Un solo testigo en las trayectorias** (`CENTER_REFERENCE`); LOW/HIGH no se corrieron como trayectorias (FD-TITRATE-13). La aritmética del escritor sí se prueba en los tres.
14. **Familias limitadas por la bomba (ACS, edema pulmonar): sólo no regresión.** `COMMON_TONE_PUMP_DEPENDENCE_NOT_YET_VALIDATED` sigue abierta y bloquea la promoción educativa. `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta: nada deriva consciencia de la presión bajo soporte.
15. **Control negativo: sólo un registro.** `HYPERTENSIVE_PULMONARY_EDEMA_NOREPI` no está construido en la aplicación, no es visible al residente y no puntúa; construirlo es una decisión aparte.
16. **Cuatro adaptaciones declaradas de pruebas anteriores:** tres porque el mapeo ya no dice «sólo el primer inicio» —`test_phase3_tone_support.py`, `test_tone_pathway_checkpoint.py` (la sección `mapping` del punto de control anterior es historia) y `test_phase3_tone_ratification.py` (t16)— y una tras la revisión adversarial: en `test_phase3_tone_support.py`, una orden fechada antes de otra que llegó primero ya no se ordena en su lugar, se rechaza todo el flujo (lo que la prueba protegía —que una orden posterior nunca ocupe el lugar de la primera— se cumple más estrictamente). Los registros anteriores no se editaron.
17. **La primera matriz de casos límite tenía una expectativa equivocada** (el renglón 7 esperaba que la orden reemplazada dentro de su minuto se informara como construida) y formas de orden que el intérprete real nunca emite. Se corrigió a la vista, con la expectativa original conservada en el registro. Que las expectativas se escribieron antes de ejecutar es una declaración que ninguna prueba puede demostrar.
18. **Sin firma** de los registros nuevos (sello y digesto en el índice): el mismo límite que `TD-153`, ítem 7.
19. **Sin cambios fuera de lo declarado:** no se tocó `clinical_core/`, `family_engine.py`, `family_parser.py`, `runtime_shadow.py`, `runtime_authority.SUPPORTED_ACTIONS`, las concesiones, la instantánea de presión de GI, los adaptadores registrados, la página del encuentro, la puntuación, el primer piloto, el lector, corpus, V3 ni baselines. Sin objetivos de PAM, sin lazo cerrado, sin otro vasopresor. **No es validación clínica.**

## TD-159 · Fase 3, revisión docente interactiva de la titulación y suspensión de norepinefrina (ciclo del 2026-11-19)

Capa de revisión (UX y plomería de persistencia); **no** cambia fisiología, constantes del tono, acoplamiento con la bomba, autoridad, puntuación ni el primer piloto, y **no** edita `clinical_core/`. Detalle: `docs/PHASE3_NOREPINEPHRINE_TITRATION_REVIEW.md`; decisiones FD-TITREV-01 a FD-TITREV-13 y FD-P3-277 a FD-P3-280.

1. **La revisión humana no se hizo.** Cinco trayectorias de titulación de la hemorragia digestiva (aumento, reducción, suspensión, secuencia, reinicio) están listas; lo que diga la persona revisora son juicios suyos, tabulados; no son una puntuación ni una validación. Sigue pendiente la decisión docente sobre si la regla del cambio de tasa (constante de inicio mientras el aporte sube, de cese mientras baja) es aceptable para desarrollo.
2. **Un solo testigo.** Sólo `CENTER_REFERENCE`: no hay corrida LOW/HIGH de estas historias y la revisión no muestra ni pide ninguna.
3. **Sólo tasas absolutas explícitas en mcg/min.** Sin dosis por peso, sin objetivos de PAM, sin dosis relativas, sin otro vasopresor. Una orden que cierra la infusión no se recupera después en ese encuentro (FD-TITREV-10); el espejo compartido sigue entregando la orden tal como se escribió y el defecto heredado de «MAP 65» sigue sin resolver (FD-TITREV-12; `TD-158`, ítems 2 y 3). *[2026-11-20, objetivo ≠ tasa: el defecto heredado de «MAP 65» se reparó antes del motor, sin tocar el lector congelado; el espejo sigue entregando la orden tal como se escribió (veredicto A de la frontera); ver `TD-160`.]*
4. **FC y relleno capilar no se muestran** (no se recalcularon para estas trayectorias); tampoco consciencia, flujo, entrega ni colapso. La dependencia de la bomba y la consciencia bajo tono siguen abiertas y no bloquean esta revisión (FD-TITREV-13).
5. **El eje de presión es el de las revisiones anteriores (0 a 140 mmHg).** Respuestas de 10 a 20 mmHg se leen como cambios pequeños en el gráfico; la tabla de valores da los números.
6. **Retención del lanzador.** Hasta el quinto envío verificado de esta persona no se ofrece nada más; si su almacén no contiene la re-revisión o la revisión de tono, las vería primero (el operador las suelta con sus interruptores). Cede el paso a esas dos retenciones, no las sustituye.
7. **Pruebas anteriores adaptadas** (declaradas; lo que protegen sigue protegido; lista en `docs/PHASE3_NOREPINEPHRINE_TITRATION_REVIEW.md`, §3): el entorno de pruebas de las páginas de revisión abre también el interruptor de titulación; las listas de modos tienen cinco; el aterrizaje del lanzador liberado es ahora el de titulación y la revisión de tono, una elección explícita; y el recuento de módulos de aplicación de la revisión de tono no cuenta los dos módulos posteriores de la titulación.
8. **Sin firma** del conjunto ni del punto de control (sello y digesto fijado en el código y en el índice): el mismo límite que `TD-153`, ítem 7, aceptado para una revisión de un solo proceso. **El cargador no re-deriva el texto autoral** del conjunto (contexto, hallazgos de base, columna de resultados, textos de las limitaciones): sólo el digesto fijado en el código lo guarda. Y el recuento de módulos de la revisión de tono es ahora una lista de excepciones que crece con cada revisión posterior.
9. **Sin cambios fuera de lo declarado:** no se tocó `clinical_core/`, el mapeo de desarrollo, `family_engine.py`, `runtime_authority.SUPPORTED_ACTIONS`, las concesiones, la instantánea de presión de GI, los adaptadores registrados, la página del encuentro, la puntuación, el primer piloto, el lector, corpus, V3 ni baselines. Sin autoridad de norepinefrina, de consciencia ni terminal, sin despliegue a residentes ni validación clínica.

## TD-160 · Fase 3, ratificación del control manual de tasa de norepinefrina y límite «objetivo ≠ tasa» (ciclo del 2026-11-20)

*[2026-11-20, FD-TARGET-01 a FD-TARGET-11 — superación parcial: los ítems 2, 3, 5 y 6 de esta deuda (el lector congelado emitía el número como tasa; el residuo de la nitroglicerina; el verbo «restart»; «increase norepinephrine» sin número) quedaron **reparados en la fuente** y su estado vigente es el de `TD-161`. Lo que esta sección dice del ciclo anterior no se reescribe.]*

Un **único** cambio ejecutable, en el paso previo al motor (`order_pipeline.py`) y el texto en español de su mensaje (`language.py`): una orden de infusión con un número sin unidades se retiene y nunca se ejecuta. **No** cambia fisiología, constantes del tono, instantánea, acoplamiento con la bomba, el motor, el espejo, la sombra, `clinical_core/`, la autoridad, la puntuación ni el primer piloto, y **no** es una validación clínica. **No se tocó el lector ni el motor** (congelados). Documento `docs/PHASE3_NOREPINEPHRINE_TARGET_ORDER_BOUNDARY.md`; decisiones FD-NR-01 a FD-NR-07 y FD-P3-281 a FD-P3-284.

1. **La semántica manual sólo está aceptada para desarrollo** (`NOREPINEPHRINE_MANUAL_RATE_CONTROL_DEVELOPMENT_SEMANTICS_CLOSED`) y la revisión humana es **reportada, no verificada contra el almacén persistido**: sólo se reportaron los cinco juicios globales (`ACCEPT` 5); Q1–Q5, comentarios, bloqueos, marcas de tiempo e identidad no se reportaron y no se inventaron.
2. **El lector congelado sigue emitiendo el número como tasa sin unidades** (`rate 65, units None`): la reparación está después, no en la fuente. Reparar el lector (y `active_order_context.py`) exige levantar el congelamiento del lector (`test_prephase1_reader_freeze.py`) y seguir el procedimiento de enmienda de la congelación de calibración de la Fase 2 (`family_parser.py`, `family_engine.py` y `active_order_context.py` están en su digesto): decisión docente, **no tomada**.
3. **Residuo de seguridad, anterior a este ciclo: la nitroglicerina.** Lleva su única unidad en el nombre del campo (`rate_mcg_min`), así que el paso por el turno no distingue un número suelto de una tasa explícita: «titrate nitroglycerin to SBP 120» sigue siendo 120 mcg/min y «start nitroglycerin for TAS 120» arranca a 120 mcg/min sin infusión previa. Fuera del encargo (norepinefrina) y en el lector congelado; la prueba `t18` lo registra y debe cambiar cuando se repare.
4. **Efecto declarado fuera del objetivo:** «Increase norepinephrine to 12» (una tasa sin unidades, que el motor completaba con las de la infusión en curso) ahora pregunta las unidades. Si se quiere recuperar la abreviatura, es una decisión docente.
5. **El intérprete no lee el verbo «restart»** («restart norepinephrine at 10 mcg/min» se retiene como orden no reconocida, sin dosis). El reinicio soportado es el inicio explícito tras suspender (lo que revisaron los cinco escenarios). Enseñarle el verbo es un cambio del lector congelado: decisión docente.
6. **«Increase norepinephrine» sin ningún número** el motor la completa con la tasa en curso («ajustada a 10 mcg/min» sin cambio real): no se adivina ninguna tasa, pero tampoco se avisa. La sombra la rechaza y lo declara. Decisión docente: si debe pedir la tasa.
7. **El mensaje nuevo en español** es una redacción de desarrollo coherente con las reglas vecinas; **no** está aprobada por la docencia (`TD-46`).
8. **Frontera de la sombra: la orden cruda es la correcta para esta etapa (veredicto A)**, con huecos de fidelidad declarados (orden sin fármaco; tasa sin unidades, que ahora ni llega al espejo; mcg/kg/min, que el motor convierte y la sombra rechaza sin convertir). Seguirlos exigiría un contrato nuevo del espejo compartido (híbrido con procedencia): **decisión arquitectónica docente, no tomada** (`TD-158`, ítem 2).
9. **Política ante una orden mal formada: sigue `PERMANENT_FAIL_CLOSED`** (FD-NR-07); tras el primer rechazo la sombra rechaza todo lo posterior y conserva la tasa que tenía, declarando que ya no refleja el vasopresor. La recomendación (no implementada) es mantenerla; recuperar exigiría un evento nuevo con el intervalo declarado y una tolerancia de continuidad fijada por la docencia.
10. **Pruebas adaptadas, declaradas:** `test_phase3_tone_titration.py::test_r2…` (sondas R3 y R5, que describían defectos heredados de la tasa sin unidades). El arnés `test_tone_titration_analysis.py` y los registros sellados de las sondas de titulación **no se editan**; siguen siendo el registro de lo observado.
11. **Sin firma** de los registros nuevos (sello y digesto en el índice): el mismo límite que `TD-153`, ítem 7.


## TD-161 · Fase 3, «objetivo ≠ tasa» reparado en la fuente: semántica de órdenes vasoactivas que sigue sin cubrirse (ciclo del 2026-11-20)

*[2026-11-21, FD-ORDER-01 a FD-ORDER-11 — superación parcial: los residuos **L-1 a L-8** de esta deuda (y el **L-9**) quedaron **reparados** en el ciclo siguiente y su estado vigente es el de `TD-162`. Lo que esta sección dice del ciclo anterior no se reescribe.]*

Correcciones: `C-2026-11-20-02` (y la anterior, `C-2026-11-20-01`, ahora defensa en profundidad). Documento: `docs/PHASE3_TARGET_RATE_SOURCE_REPAIR.md`. Registro sucesor del lector: `docs/revision/PHASE3_READER_SUCCESSION_TARGET_SAFETY.json`. **Cambio ejecutable** (sin tocar `clinical_core/`, `family_engine.py`, `active_order_context.py`, el espejo, la sombra, la fisiología ni la autoridad): `family_parser.py` (sucedido), `order_pipeline.py`, `order_ledger.py`, `pending_family_orders.py`, `app.py` (una línea del extractor de razonamiento) y `language.py`.

1. **Lo resuelto** (las pruebas de `TD-160`, ítems 2, 3, 5 y 6): el lector ya no entrega un número sin unidad como tasa; la nitroglicerina «a SBP 120» ya no es 120 mcg/min; «restart» de las cuatro infusiones es un inicio con tasa explícita; «increase norepinephrine» sin número pregunta la tasa. El texto español es el aprobado (FD-TARGET-10), por lo que el ítem 7 de `TD-160` queda **resuelto**.
2. **Residuos PREVIOS a este ciclo, idénticos con el lector del cierre, hallados por la revisión adversarial y NO reparados** (ninguno convierte un objetivo en tasa; cada uno es una decisión docente): **L-1** un ajuste «de la infusión» con otra unidad (`increase the infusion to 40 mL/h`) se ejecuta como 40 mcg/min si corre nitroglicerina (la unidad se descarta al completarla en código congelado); **L-2** la tasa de **otro fármaco** de la misma cláusula se atribuye al vasoactivo (`… to MAP 65 with propofol 5 mcg/min` → 5 mcg/min); **L-3** `stop NS, norepinephrine to MAP 65` suspende la norepinefrina (herencia del verbo de la lista; una suspensión nunca se retiene); **L-4** `… to 12 mcg/min in 5 minutes` se ejecuta **ahora** (`time_semantics` lee «/min» de «mcg/min»).
3. **Límites por diseño o sin emisor:** **L-5** `restart norepinephrine` sin tasa recibe la pregunta del motor, no el texto aprobado (nada se ejecuta ni se reutiliza la tasa); **L-6** `continue norepinephrine at 12` continúa a la tasa en curso sin mensaje; **L-7** la barrera 2 sólo mira `rate`/`rate_value`/`units` (el motor lee `rate_mcg_min` para cualquier infusión; el lector no emite esa forma); **L-8** la respuesta numérica de la ruta heredada de `app.py` (casos no familiares) a «¿qué dosis?» se acepta como tasa (función suelta, UI no conducida); **L-9** en nitroglicerina la fuente es la **única** barrera de la tasa suelta (su unidad vive en el nombre del campo); **L-10** la retención de una orden incompleta es por turno; sin recuperación de órdenes mal formadas (no autorizada).
4. **No se implementó, por mandato:** titulación automática por PAM, conversión de dosis por peso, recuperación de órdenes mal formadas, cambio de la frontera orden cruda/resuelta, otro fármaco. `mcg/kg/min` sigue entrando por `weight_based_doses` (la sombra falla cerrado).
5. **El congelamiento del lector se levantó UNA vez, acotado:** el estado aceptado del lector es ahora su **sucesor** (`test_prephase1_reader_freeze.py`), con el del cierre reconstruible. Cualquier cambio posterior del lector exige una nueva sucesión declarada (regenerar `reader_succession.py` y el registro sucesor) y una decisión docente. El cierre histórico de la Fase 2 y la Enmienda 1 siguen **inmutables y reconstruibles**.
6. **Pruebas adaptadas, declaradas:** 43 archivos de paquetes cerrados (sólo importación e instalación del lector histórico), los pines del lector y de la congelación de calibración, las pruebas del cierre y de la Enmienda 1 (que recalculan con el lector de su época), y `test_single_dose_is_not_an_infusion.py`, `test_functional_equivalence.py`, `test_reasoning_is_not_an_unreadable_order.py` (cada una protege lo mismo). El detalle va en el registro sucesor.
7. **Sin firma** del registro nuevo (sello y digesto en el índice): el mismo límite que `TD-153`, ítem 7.


## TD-162 · Fase 3, endurecimiento final de la seguridad de las órdenes vasoactivas: lo que sigue sin cubrirse (ciclo del 2026-11-21)

Correcciones: `C-2026-11-21-01` (y las del 2026-11-20). Documento: `docs/PHASE3_ORDER_SAFETY_HARDENING.md`. Registro sucesor del lector: `docs/revision/PHASE3_READER_SUCCESSION_ORDER_SAFETY.json`. **Cambio ejecutable** (sin tocar `clinical_core/`, `family_engine.py`, `active_order_context.py`, el espejo, la sombra, la fisiología ni la autoridad): `family_parser.py` (sucedido por segunda vez), `order_pipeline.py`, `time_semantics.py`, `pending_family_orders.py`, `app.py` (ruta heredada de la respuesta) y `reader_succession.py`.

1. **Lo resuelto** (los residuos de `TD-161`): **L-1** unidad compatible (un ajuste «de la infusión» en una unidad que ninguna infusión vasoactiva corre no se ejecuta); **L-2** una tasa pertenece a un solo fármaco; **L-3** una suspensión pertenece a un solo fármaco (ni heredada de una lista, ni por una excepción, ni elegida por la prioridad fija entre dos infusiones); **L-4** el «/min» de una tasa de un vasoactivo no es una duración; **L-5** y **L-6** `restart` sin tasa y `continue … at 12` son el texto aprobado de tasa incompleta; **L-7** la barrera posterior lee `rate_mcg_min` (la nitroglicerina deja de depender sólo del lector, **L-9 cerrado**); **L-8** la respuesta de sólo un número nunca es una tasa, y la respuesta es **una** tasa del fármaco que preguntó, sin tiempo de espera. La revisión adversarial independiente añadió y se **repararon** F01 a F13 (§11 del documento), entre ellas dos regresiones de este mismo cambio.
2. **Residuos declarados (decisión docente o fuera de alcance; ninguno es una ejecución nueva):**
   - **L-10** una orden aislada retenida sigue siendo por turno (`HELD_CLARIFICATION`); no hay recuperación de órdenes mal formadas (no autorizada, FD-ORDER-09).
   - **L-11** la propiedad de la tasa descansa en el **reconocimiento de nombres** (los de las cuatro infusiones, sus otros nombres y decenas de medicamentos): es una **lista cerrada**; un medicamento ausente de ella con una tasa en la misma pieza que una infusión sigue atribuyéndole la tasa a la infusión cuando es el único literal de la pieza. Cerrarlo del todo exige reconocimiento genérico de medicamentos (fuera de alcance).
   - **L-12** los giros de tiempo que el sistema de tiempo común no reconoce («después de», «luego de», «in 5 minutes,» con coma, «wait 5 minutes then», «in five minutes», «later») ejecutan **ahora** también una orden vasoactiva; es una limitación **previa y de todas las órdenes**, no del «/min».
   - **L-13** un techo, un paso o una base («to MAP 65 max 20 mcg/min», «in steps of 2 mcg/min», «starting at 5 mcg/min») se ejecuta como la tasa; es una decisión de semántica clínica.
   - **L-14** «… to 12 mcg/min to reach MAP 65 in 10 minutes» (meta y tiempo) queda como **plan diferido**, no se ejecuta; y una orden válida con una palabra que no es de dosis más otro medicamento en la misma pieza **se pregunta** (falla cerrado).
   - **L-15** una pieza no suspensión que nombra dos infusiones emite la orden de la primera en la prioridad del lector («start norepinephrine while dobutamine runs»: la pregunta es de la dobutamina); sólo la suspensión se cerró. «stop X then Y» también suspende Y; «restart X in 5 minutes» se pregunta en vez de quedar como plan; «levophed 12» y «epi 12» no se leen; «nor-epi» no se lee (se pregunta); «2 mcg/min more» se lee como absoluta (aritmética relativa, FD-ORDER-11).
   - **Sólo una capa** protege: la propiedad de una tasa **explícita** (la barrera posterior no la hace cumplir) y las frases de tiempo (el lector no las ve).
   - Fuera de lo vasoactivo (previo, no se tocó): «stop all except propofol» suspende la sedación.
3. **No se implementó, por mandato (FD-ORDER-11):** titulación automática por PAM/PAS, conversión de dosis por peso, aritmética relativa, otro vasopresor u otro fármaco, fisiología de la bomba, recalibrar el tono, ampliar la autoridad, recuperación de órdenes mal formadas, cambio de la frontera orden cruda/resuelta de la sombra.
4. **El congelamiento del lector se levantó por SEGUNDA vez, acotado:** el estado aceptado del lector es ahora su **segundo sucesor** (`test_prephase1_reader_freeze.py`), con el del primer sucesor y el del cierre reconstruibles byte a byte (tres lectores). Cualquier cambio posterior del lector exige una sucesión nueva y una decisión docente.
5. **Pruebas adaptadas, declaradas:** los pines del lector y de la congelación de calibración (los tres estados), las pruebas de sucesión y del primer registro, y las del ciclo anterior que fijaban lo que este ciclo cambió **a propósito** (`restart` sin tasa, un número tras `continue`); cada una protege lo mismo. El detalle va en el registro sucesor.
6. **Sin firma** del registro nuevo (sello y digesto en el índice): el mismo límite que `TD-153`, ítem 7.


## TD-163 · Fase 3, promoción del control manual de norepinefrina a autoridad viva de desarrollo: lo que sigue sin cubrirse (ciclo del 2026-11-21)

Decisiones: `FD-AUTHNE-01` a `FD-AUTHNE-12`. Documento: `docs/PHASE3_NOREPINEPHRINE_LIVE_AUTHORITY.md`. **Cambio ejecutable** (sin tocar `clinical_core/`, el lector, `family_engine.py`, `active_order_context.py`, el espejo, la V1/V2/V3 de la concesión de presión ni la fisiología): `runtime_ne_grant.py`, `runtime_tone_snapshot.py`, `runtime_ne_authority.py` (nuevos) y los puntos de enganche acotados de `runtime_authority.py`, `runtime_shadow.py`, `runtime_authority_pair.py`, `runtime_authority_session.py` y `runtime_faculty_review.py`. Sin autoridad de consciencia ni terminal, sin despliegue a residentes, sin validación clínica.

1. **Superposición de consciencia bajo tono (`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`, abierta).** La superposición V1 corre ahora la misma hemodinámica que la presión (con norepinefrina); sólo es la guarda de la frontera de colapso que ya era, no escribe `mental_status` y no es visible. **Esa combinación no ha sido revisada por la facultad.**
2. **`COMMON_TONE_PUMP_DEPENDENCE_NOT_YET_VALIDATED` (monitoreada).** No se promovió en familias limitadas por la bomba ni en el edema pulmonar.
3. **«Continue norepinephrine» sin tasa** es falla cerrada (no está en la lista ratificada; la sombra lo leía como «sin cambio»): decidir si se acepta como no-op.
4. **Órdenes compuestas con cláusulas de titulación (A7).** El lector congelado las deja fuera y la orden se ejecuta como la tasa explícita que contiene; no se reparó (tercera sucesión del lector y decisión docente). Una orden de norepinefrina retenida por la cola de pendientes no se probó de extremo a extremo.
5. **La igualdad con las trayectorias ratificadas es medida, no un juicio humano nuevo:** lo que la facultad revisó fue la sombra; que la autoridad viva lo reproduce se verificó minuto a minuto.
6. **Sin firma** del registro de punto de control (sello y digesto en el índice): el mismo límite que `TD-153`, ítem 7.
7. **No se implementó, por mandato (FD-AUTHNE-12):** familias limitadas por la bomba, titulación por objetivo, dosis por peso, otro vasopresor, autoridad de consciencia o terminal, piloto con residentes.

## TD-164 · Fase 3, traza de manejo de extremo a extremo en la hemorragia digestiva: lo que sigue sin cubrirse (ciclo del 2026-11-22)

Decisiones: `FD-MTRACE-01` a `FD-MTRACE-10`. Documento: `docs/PHASE3_GI_MANAGEMENT_TRACE.md`. **Cambio ejecutable** acotado (sin tocar `clinical_core/`, el lector, `family_engine.py`, el espejo, las concesiones, las instantáneas ni la fisiología): `development_management_trace.py`, `faculty_management_review.py`, `faculty_management_review_ui.py` (nuevos), la pregunta adicional Q6 en `faculty_trajectory_review.py` y el modo del lanzador en `faculty_review_ui.py` y `app.py`. Sin autoridad de consciencia ni terminal, sin despliegue a residentes, sin validación clínica.

1. **Control de fuente alcanzable en la página viva (H1, abierto a decisión docente).** Una interconsulta de gastroenterología lleva a una endoscopia del motor heredado y a `EndoscopicHemostasis` del núcleo común; nunca se revisó una trayectoria así. La frontera de este paquete termina el encuentro en la solicitud, pero la página viva no lo hace: bloquearla, marcarla o revisarla es decisión docente.
2. **Estado mental visible desacoplado de la presión bajo norepinefrina (H2, `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`).** En la página viva el estado mental y la FC son del motor heredado, cuyo propio modelo de norepinefrina sostiene su presión; con 64/40 de la autoridad puede verse «Alert». La traza y la revisión no lo muestran; la página del residente sí.
3. **Semántica de turno.** Sin intervalo declarado, 2 U de glóbulos ocupan 60 min en los que el residente no puede actuar; la presión sólo se observa al final del turno. Declarado, no corregido (sería trabajo del motor o del contrato temporal de la página).
4. **Caminos guionizados.** Las acciones de los caminos son de desarrollo (`AUTHORED`), no de un residente; ningún razonamiento de residente se ejercita en la revisión. Sólo una prueba sobre la página real ejercita la compuerta de razonamiento.
5. **Categorías propuestas** (razonable, temporizador, incompleto, claramente no beneficioso) son propuestas de desarrollo; la revisión humana decide. El horizonte de 120 min es propuesto.
6. **Segundo caso.** En `gi_bleed_72f` la hipotensión no reaparece antes del minuto 120 y los caminos de vasopresor tras el volumen no dan su paso; no se incluye en la revisión.
7. **El IBP** (modelado, nunca revisado en trayectoria) no se usa en los caminos.
8. **Sin firma** del conjunto de revisión ni del punto de control (sello y digesto en el índice): el mismo límite que `TD-153`, ítem 7.
9. **No se implementó, por mandato (FD-MTRACE-04 a 08):** control de fuente, fisiología nueva, recalibración de GI o del tono, familias limitadas por la bomba, autoridad de consciencia o terminal, piloto con residentes.
10. **Frontera conservadora por palabras.** La solicitud de control definitivo se reconoce por las palabras de la orden (gastroenterología, endoscopia, radiología intervencionista, embolización, cirugía) en las clases interconsulta, endoscopia, procedimiento, plan y no reconocida; una mención negada también termina el encuentro (la dirección conservadora). Una formulación fuera de esa lista no se reconoce.
11. **Razonamiento compuesto.** La página compone a veces una prioridad desde otras palabras; la traza ya no la muestra como del residente, pero la página del residente y su propio registro siguen guardándola, marcada como compuesta (sin cambio).

## TD-165 · Fase 3, preparación del piloto controlado de desarrollo de la hemorragia digestiva: lo que sigue sin cubrirse (ciclo del 2026-11-22)

Decisiones: `FD-PILOT-01` a `FD-PILOT-08`. Documento: `docs/PHASE3_GI_PILOT_READINESS.md`. **Cambio ejecutable** acotado, apagado por omisión (`MRS_PHASE3_GI_PILOT`), sin tocar `clinical_core/`, el lector, `family_engine.py`, `order_pipeline.py`, el espejo, la autoridad, las concesiones, las instantáneas ni la fisiología: `gi_pilot.py` y `gi_pilot_ui.py` (nuevos), `curriculum_runtime.start_pilot_encounter`, el parámetro `appearance` de `resuscitation_room.render_room` y los ganchos del piloto en `app.py`. Sin autoridad de consciencia ni terminal, sin despliegue a residentes, sin validación clínica. **El piloto real no se inició.**

1. **Turnos sin avance tras el primer compromiso (`MINUTE_ALREADY_COMMITTED`, bloqueo práctico del piloto).** La autoridad certificada (regla deliberada de P3-28) rechaza un turno que no mueve el reloj si alguna de sus acciones no es estructural (reevaluación, interconsulta, acceso venoso): la sesión se detiene de forma permanente. En la página viva lo hacen órdenes comunes de un residente que el lector responde con una pregunta o no entiende («Give normal saline.», «Start a pantoprazole infusion.», «Start norepinephrine.», «Titrate norepinephrine to MAP 65.», una pregunta escrita como orden, una orden no reconocida). Reproducido en la base `352d5fe` **sin** el piloto. El piloto no la elude ni la cambia: la declara en el lanzador, termina el encuentro con el mensaje operativo y la fija por prueba. Cambiarla es un cambio de la autoridad certificada: decisión docente.
2. **El ejecutor de desarrollo del ciclo anterior no reproduce esa detención** (no llama a la autoridad en esos turnos); los diez caminos revisados no la encontraron porque todos sus turnos mueven el reloj.
3. **Tolerancia del verificador de la traza.** El verificador del constructo (`development_management_trace.trace_problems`) rechaza la lectura arrastrada del estado nuevo en un turno sin avance; el piloto la tolera **sólo** en esa forma exacta (`gi_pilot.carried_reading_tolerated`) y la fija por prueba (una lectura forjada o movida no se tolera). `development_management_trace.py` no se editó porque los registros sellados fijan su digesto; corregirlo en la fuente exige un registro sucesor.
4. **Ácido tranexámico y otros medicamentos** ejecutados por el motor detienen la autoridad (acción no soportada): el encuentro termina por `AUTHORITY_STOP`; declarado en el lanzador.
5. **Hallazgos redactados del caso.** El texto autorado del caso puede describir el estado mental de llegada; el piloto no filtra hallazgos autorados (son del caso, no del motor bajo norepinefrina).
6. **Tras el encuentro** quedan elementos heredados de la vista cerrada que el piloto no usa; la pantalla del piloto los sustituye por su propia salida, sin capa de revisión heredada.
7. **Sólo en inglés.** El encuentro piloto se presenta en inglés aunque el participante haya elegido español (revisión P3-531, F1: la traducción salteaba la clasificación del estado mental, ahora aplicada sobre las palabras inglesas antes de traducir); la versión en español queda diferida (`TD-46`).
8. **Referencia seudónima.** `P-<12 hex>` es un hash del identificador de la cuenta con el identificador del piloto: no guarda la cuenta, pero como los ids son enteros pequeños se recupera el id enumerando (revisión P3-531, F9), y con la base de cuentas se llega a la persona. Es desidentificación, no anonimato.
9. **Registro sin firma.** Los registros del piloto (bitácoras encadenadas por hash, artefacto y traza) no se firman ni tienen clave; un actor con acceso al directorio puede reescribir una cadena completa de forma coherente, y la repetición no verifica `meta` ni contrasta las órdenes con el artefacto (revisión P3-531, F7). Mismo límite que `TD-153`, ítem 7.
10. **Activar el piloto real** exige una decisión docente aparte y el alcance de la concesión (`GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V1` declara «resident deployment» como no concedido); la detención dura de P3-533 rige.
11. **Un solo caso.** `gi_bleed_72f` corre con la misma autoridad pero no fue parte de la revisión humana de la traza: diferido.
12. **No se implementó, por mandato:** fisiología nueva, control de fuente, recalibración, autoridad en familias limitadas por la bomba, autoridad de consciencia o terminal, consecuencias de puntuación, validación clínica.
13. **Encuentro abandonado** (pestaña o sesión cerrada) queda `ACTIVE` en el registro hasta que el mismo participante empiece otro; un «Stop» docente sobre él queda registrado sin sesión que lo aplique (revisión P3-531, F11). Una segunda pestaña, en cambio, ya no puede continuar un encuentro interrumpido (F2, corregido).
14. **Modo de conversación** (sin reproducir): si el paciente puede hablar deriva del estado mental heredado y podría delatarlo tras la norepinefrina.
15. **Botones heredados tras el encuentro** («Save & return to dashboard», «End this attempt without completing review»): sin intento de cuenta no escriben nada, pero sus rótulos no son los del piloto.
16. **Código muerto:** la revisión de `procedure_events` en `gi_pilot.engine_source_control` (el motor vacía esa lista en cada ejecución); las de `consultations` y `endoscopy_at` bastan (revisión P3-531, F10).
17. **Filtros de estado mental por texto (P3-532).** Rotulan u ocultan la frase por la estructura de las oraciones que escribe el motor. Tras la norepinefrina, una oración desconocida se filtra por un vocabulario fijo (`gi_pilot.MENTAL_WORDS`). `test_u24` comprueba que cubre la escala del motor, pero una palabra nueva fuera de esa escala no estaría cubierta hasta agregarla.

## TD-166 · Fase 3, convergencia final previa al piloto de la hemorragia digestiva: lo que queda sin bloquear el piloto (ciclo del 2026-11-23)

Decisiones: `FD-FINALPILOT-01` a `FD-FINALPILOT-10`. Documento: `docs/PHASE3_GI_FINAL_PILOT_CONVERGENCE.md`. **Cambio ejecutable:** `runtime_authority.py` (el no-op de aclaración probado), `runtime_authority_turn.py` (el origen de sólo lectura), `gi_pilot.py` y `gi_pilot_ui.py` (frontera, Talk, cierre de encuentros, textos del lanzador) y tres líneas de `app.py`. Sin tocar `clinical_core/`, el lector, `order_pipeline.py`, `family_engine.py`, las concesiones, las instantáneas ni la fisiología. **El piloto real no se inició.**

**Resuelto de `TD-165`:** el ítem 1 (el bloqueo práctico: ahora un turno que no actúa es un no-op probado), el ítem 13 (una sesión nueva marca `INTERRUPTED` el encuentro abierto en cuanto muestra el inicio) y el ítem 14 (Talk no se ofrece tras la norepinefrina). Siguen abiertos los ítems 3, 5 a 12 y 15 a 17.

1. **Respuesta sola a una aclaración de tasa.** «12 mcg/min.» después de «Increase norepinephrine to 12.» no completa la orden: el lector congelado responde «Name one supported order to replace that item, or say cancel.» (FD-ORDER-01). El residente debe escribir la orden completa; el lanzador lo explica con un ejemplo. Cambiarlo exige una sucesión del lector y una decisión docente.
2. **Unidades de la aclaración de volumen.** A «Confirm the bolus volume in mL…» la respuesta «1 litre.» no se acepta, y el mensaje del lector es genérico («Please specify a question, investigation, treatment, or reassessment.»). Nada corre y el encuentro sigue; «1000 mL over 30 minutes.» sí completa la orden. Lector congelado.
3. **Órdenes rutinarias que el lector no reconoce.** Por ejemplo, «Transfuse 2 units of packed red cells over 30 minutes given ongoing GI bleeding.» queda no reconocida: no se transfunde y el residente ve que no se entendió. Es un no-op, el encuentro sigue y la traza lo muestra al docente. Lector congelado.
4. **Lo que el modelo no representa sigue terminando el encuentro** (decisión C, FD-P3-30; contrato FD-AUTHNE): otros medicamentos (ondansetrón, ácido tranexámico), sonda nasogástrica, sonda vesical, monitoreo cardíaco continuo y norepinefrina en mg/min o mcg/kg/min. El lanzador lo dice antes de empezar. Representarlos es fisiología o contrato nuevos.
5. **Lectura por palabras de la frontera.** Es un vocabulario cerrado, sólo en inglés; la garantía de seguridad es la barrera estructural. Una formulación rara puede no leerse como solicitud (el encuentro sigue, y una consulta a un servicio definitivo igual se detiene antes del motor) o leerse de más (el encuentro termina en la frontera). 36 formulaciones fijadas por prueba.
6. **El no-op se prueba sólo dentro del turno transaccional de un proceso.** Sin el origen del turno, la prueba es `UNKNOWN` y falla cerrado: un despliegue con varios procesos o réplicas no está soportado (contrato de un solo proceso).
7. **Respuesta mientras hay una orden retenida.** La página la trata como respuesta a esa orden; cuando no la completa, no siempre llega a la autoridad como turno propio (nada se ejecuta en ella). La traza y las bitácoras la registran.
8. **Registros históricos con su código generador.** El conjunto revisado de la traza (`GI_MANAGEMENT_TRACE_V1`) y los tres registros del ciclo del piloto conservan su código generador (sha de `runtime_authority.py` y de `gi_pilot.py` fijados). Bajo la capa actual, los dos digestos que fijan la capa difieren y el contenido es idéntico; no se regeneran (contrato de registros históricos).
9. **Encuentro abandonado de quien no vuelve.** Queda `ACTIVE` en el registro hasta que ese participante abra el inicio. Una detención docente sobre él queda registrada y se aplica en la siguiente ejecución de una sesión de ese encuentro; el docente puede además marcarlo inutilizable.
10. **La frase de molestia del modelo anterior tras la norepinefrina.** La actualización puede decir «The patient reports mild pain.». No deriva del estado mental (sale de la molestia del motor) y no delata el valor oculto, pero sugiere que el paciente se comunica. Se mantiene porque es información clínica del caso; ocultarla sería otra decisión.

## TD-167 · Fase 3, fotografía del paciente a su llegada en el piloto de GI (2026-11-26)

Decisión: `FD-P3-311` (pedido docente del 2026-11-26). Se reutiliza una fotografía ya aprobada del paquete local, fija y con el rótulo «Patient on arrival». El banco de imágenes sigue apagado en el piloto.

1. **La fotografía es de la llegada, no del estado actual.** No cambia con el manejo ni con el deterioro; el rótulo y la línea de apariencia actual lo dicen. Fotografías que sigan el estado durante el piloto exigirían resolver antes H2 (la consciencia del modelo anterior bajo norepinefrina) y una revisión docente de los estados nuevos.
2. **La palidez leve y el sudor leve no se ven en la fotografía.** Así lo fija la decisión docente 7 (2026-09-26): una fotografía fija no los dibuja. La nota neutra de la sala lo dice sin nombrar los hallazgos. Una fotografía que los muestre sería un activo nuevo, con generación externa y revisión docente.
3. **La complexión de V38** («severely obese») es la más cercana a la ficha (111 kg, 1,76 m) entre las personas compatibles con una fotografía aprobada del estado de llegada. Es la elección de la regla del banco, no un juicio nuevo.
4. **El rótulo «Patient on arrival» está sólo en inglés**, a la espera de su español firmado (TD-46).
5. **El registro sellado del alcance del piloto** (`GI_MANAGEMENT_TRACE_PILOT_SCOPE_V1`) sigue diciendo «patient photographs (the image bank is off)». No se reescribe (contrato de registros históricos); el agregado queda declarado en `FD-P3-311`. Si se quiere un alcance que lo nombre, corresponde un registro sucesor.

## TD-168 · El primer piloto formativo congelado y la seguridad de las tasas de infusión (2026-12-16)

Decisión: `FD-MANDATE-08`. Documento: `docs/PHASE3_PILOT_PRESERVATION.md`. **No se corrige en este ciclo**, por
decisión expresa: no se dedica un ciclo completo a reparar una versión que probablemente será reemplazada.

1. **El defecto.** En la rama `pilot-residents-v1` (cabeza `49ee226`, 2026-10-18) no existe la barrera
   `INCOMPLETE_EXPLICIT_RATE` de `order_pipeline.py`: lo comprobé contando sus apariciones en esa rama (0) y en la
   rama actual (6). Esa barrera se añadió el 2026-11-20 (`FD-NR`, `TD-160` a `TD-162`).
2. **Qué permitía.** Con una infusión en curso, una orden que da un objetivo fisiológico y no una tasa —el caso
   documentado es «titrate norepinephrine to MAP 65»— se leía como un ajuste sin unidades y el motor la
   completaba heredando las unidades de la infusión activa: se ejecutaba como 65 mcg/min. La reproducción, con
   sus diez textos y su cuantificación sobre 28, está en `docs/PHASE3_NOREPINEPHRINE_TARGET_ORDER_BOUNDARY.md`
   §4. **Esa reproducción se hizo sobre la rama de la Fase 3, no sobre la del piloto**: para esta rama es una
   inferencia por ausencia de la barrera, no una ejecución observada.
3. **Qué se establece.** Esa compilación **no puede utilizarse con residentes** mientras el defecto no se
   resuelva. Las dos salidas posibles —portar la barrera y recertificar, o declararla superada por el candidato
   de la Fase 3— son decisiones docentes pendientes.
4. **Alcance real.** Afecta a las cuatro infusiones vasoactivas que el motor completa por contexto. No afecta a
   la rama `phase-3-runtime-integration`, donde la barrera existe desde el 2026-11-20 y además se reparó en la
   fuente (`FD-TARGET-01`) y se endureció (`FD-ORDER-01`).

## TD-169 · Documentos vigentes desactualizados tras la auditoría del 2026-12-16

Decisión: `FD-MANDATE-10`. Se concilia lo que induce a error sobre el estado del sistema, **sin tocar ningún
registro histórico sellado**, que por contrato son inmutables. Conciliado en este ciclo:
`docs/PHASE3_RUNTIME_INTEGRATION.md` (nota de estado), el encabezado del Decision File y el puntero al runbook en
`CLAUDE.md`. **Queda pendiente**, sin bloquear nada:

1. **`README.md`** está encabezado como v0.24.6 y describe la generación con IA como la vía por omisión; la
   versión del código es 0.24.13 y el piloto corre sin IA.
2. **`docs/CURRICULUM_PILOT.md`** describe como asignables los tres desafíos heredados de PS001, que el código ya
   excluye de la asignación automática, y dice que no hay desafíos de tercer año, cuando `R3-01` existe.
3. **`docs/READINESS_PILOTO_FORMATIVO.md`** y `docs/revision/PRE_DEPLOYMENT_READINESS_2026_10_06.md` se
   detuvieron el 2026-10-08, con B-5 bloqueado y sin despliegue; la promoción posterior quedó registrada en otro
   documento. **No hay fila de GO** con fecha y SHA, que el runbook de promoción exige: si el primer piloto llegó
   a usarse con residentes, el repositorio no lo muestra.
4. **El conteo de casos**: 31 en los documentos de readiness contra 30 en el manifiesto de congelamiento, que
   excluye `trauma_hemothorax_41m`.
5. **`docs/EXPERIENCIA_POR_ROL.md`** dice que el portafolio contiene la traza de cada encuentro; el código la
   incluye sólo si hay un análisis de IA guardado, que no existe en la configuración sin IA (`FD-MANDATE-06`).
6. **`docs/DECISION_16_IDIOMA.md`** se contradice: su tabla marca la traza como hecha y su lista de pendientes la
   mantiene en inglés.

## TD-170 · Lo que la etapa 3B deja declarado y no bloqueado (2026-12-16)

Decisiones: `FD-3B-01` a `FD-3B-06`, `FD-P3-313`. Nada de esto impide revisar las veinte trayectorias; se declara
para que no se descubra después (FD-MANDATE-11: documentar las limitaciones menores sin convertirlas
automáticamente en bloqueos).

1. **La saturación del núcleo es inerte en las 20 trayectorias** y la frecuencia respiratoria en 10. Es coherente
   con el perfil (la hemorragia digestiva no mueve el agua pulmonar), y está **declarado** por el invariante
   `common_variables_respond`, no escondido. Decidirlo es D2 y D3 de
   `docs/PHASE3_GI_STAGE_3B_DECISIONS.md`.
2. **La consciencia del núcleo no es un mecanismo bajo el perfil vivo**: es el máximo entre el nivel de llegada y
   dos escaleras, de presión sistólica y de saturación. El invariante la reporta como **divergencia**, no como
   violación, precisamente porque hoy no hay mecanismo que proteger. Es D4.
3. **El relleno capilar del núcleo no responde a la reanimación** y corre 2,2–2,6 s por encima del de la sala en
   los caminos que transfunden. El mecanismo es el correcto (déficit de gasto, no umbral de presión); lo que falta
   es la respuesta al volumen y el coeficiente, hoy `CANDIDATE`. Es D5.
4. **La lista de palabras prohibidas de esta revisión se estrechó en tres alternativas** (`\bHR\b`,
   `consciousness`, `lactate`): son los signos que la revisión existe para mostrar. La retirada **exige** que cada
   una estuviera en la lista heredada, de modo que un cambio de esa lista falla en voz alta en vez de ampliar en
   silencio lo que puede llegar a una persona revisora. Siguen bloqueadas `heart rate`, `capillary` y
   `mental status` en texto libre, porque ningún campo del conjunto las usa, salvo en los **textos fijos aprobados**
   (`FIXED_TEXTS`: el mensaje de frontera y las ocho limitaciones), que nombran o niegan esas palabras a propósito y
   se comprueban por igualdad, nunca escaneando, como ya hacía el paquete de manejo con su mensaje de frontera.
5. **La figura se dibuja como nueve gráficos apilados, no como uno facetado.** Altair no permite facetar un
   gráfico en capas con los datos por capa, y el camino que sí lo permite (los datos en la faceta) hace que
   Streamlit los saque del `spec` y los mande aparte, donde las pruebas de página de este repositorio no los leen.
   Nueve paneles sobre un reloj fijado al mismo dominio dan la misma lectura y conservan la vía ya probada.
6. **El marcador de una intervención del minuto 0 queda fuera del dominio dibujado de las series**, que empiezan
   en el minuto 1 (el núcleo deriva desde ahí). La línea se dibuja igual, en el borde izquierdo; la leyenda de
   intervenciones dice el minuto exacto.
7. **Ninguna persona docente ha revisado estas veinte trayectorias.** La pantalla está construida y verificada; la
   revisión humana no se hizo.
8. **En la pantalla final tres palabras de la lista están ahí por diseño**: «Written as (proposal)» y «category»
   son las categorías propuestas, que este paquete muestra **sólo** ahí, y «titration» es el nombre de **otro** modo
   de revisión en el selector, que vuelve cuando esta revisión termina. La prueba de esa pantalla las declara una a
   una y sigue bloqueando todo lo del mecanismo.

## TD-171 · Lo que el Management Trace determinista deja declarado y no bloqueado (2026-12-18)

Decisiones: `FD-CT-01` a `FD-CT-10`, `FD-P3-314`. Nada de esto impide usar la capa; se declara para que no se
descubra después (FD-MANDATE-11: documentar las limitaciones menores sin convertirlas automáticamente en bloqueos).

1. **No está cableada a ninguna pantalla.** La capacidad está completa y probada; el residente y la persona
   docente todavía no la ven. Enchufarla cambia lo que ve el residente y es decisión docente y arquitectónica. El
   único camino del portafolio hoy es `management_trace_portal.render_management_trace_analysis()`, que depende de
   una llamada al proveedor: es exactamente el hueco que señala FD-MANDATE-06.
2. **El renderizado está en inglés**, como el resto de la capa de la Fase 3. Para una pantalla de residente rige
   TD-46 y lo aprobado por docentes; la traducción es parte de la decisión de cablearlo.
3. **Nada se persiste.** El registro se calcula al leer los eventos del intento. Si se decide persistirlo junto al
   intento, hace falta decidir bajo qué contrato de versionado.
4. **Los dos marcos son ejemplos declarados**, no currículos aprobados, y los marcos reales no se tocaron.
5. **Un criterio que lee varios campos informa cuál llevó la evidencia**, y nada más: «IM4 con evidencia» puede
   significar que se observó la respuesta aunque no hubiera expectativa enunciada. La lectura lo muestra; quien la
   interpreta debe mirarla.
6. **El texto de la acción llega como lo escribió el encuentro.** En la página real eso incluye el bloque de
   «Guided reasoning completion» que la aplicación concatena al `learner_input`; el registro no lo reescribe y
   declara por dónde entró el envío (`action.submission.entry_point`). Separarlos exigiría cambiar la capa 0.
7. **El perfil del ejemplo es de desarrollo**: reutiliza las frases ya ratificadas de
   `development_management_trace` y no inventa ninguna. No es autoridad clínica ni validación.
8. **El ejemplo publicado es un pin.** Si cambia cualquiera de los siete archivos que su provenance declara
   —`clinical_trace.py`, `curricular_view.py`, `clinical_trace_example.py`, `development_management_trace.py`,
   `reasoning_provenance.py`, `historical_records.py` o `trace_phase0.py`—, la prueba del ejemplo falla y lo que
   corresponde es publicar un **sucesor**, nunca editarlo en el sitio.

Residuos que la revisión adversarial halló y que **no** se repararon (declarados, no bloqueantes):

9. **El vocabulario prohibido de una lectura `MODEL_DERIVED` está en inglés** y es una lista de palabras: detiene a
   un perfil que puntúe o nombre una competencia en el idioma de esta capa, no en otro. Es una barrera, no una
   garantía semántica.
10. **El origen `completed` del turno 2 del ejemplo viene de la capa 0**: el formulario guiado reenvía la
    expectativa y la reevaluación del turno anterior y las marca `completed`, aunque `reasoning_provenance` declare
    que una expectativa pertenece a la decisión que la produjo. El registro lo repite con fidelidad; corregirlo es
    una decisión sobre la capa 0.
11. **Un objeto no serializable en un campo del evento** se escribiría con su `repr`, que cambia entre procesos.
    Hoy ningún evento almacenado lo produce (los `set` ya se ordenan), y `problems()` no lo detectaría: la señal
    sería que `reproduces()` devuelve falso.
12. **`key_of` del perfil del ejemplo lee la forma canónica por posición** (`"norepinephrine start 5 mcg/min"` →
    `NE_START`). Una forma canónica distinta no produce una frase equivocada: produce ninguna (falla cerrado).
13. **`steps_where_the_simulator_decided` no depende del criterio**: lista los pasos limitados del encuentro, estén
    o no entre los que llevaron evidencia de ese criterio. No afirma que la limitación explique la ausencia.
14. **`problems()` no compara el registro con los eventos**: esa comprobación es `reproduces()`, y ni `problems()`
    ni la capa curricular la llaman. Un registro forjado y vuelto a sellar pasa la comprobación estructural; lo que
    lo delata es volver a leer los eventos.

## TD-172 · Lo que la integración del Management Trace deja declarado y no bloqueado (2026-12-18)

Decisiones: `FD-CT-12` a `FD-CT-16`, `FD-P3-315`. Nada de esto impide usar lo integrado.

1. **Nada se persiste.** El registro se calcula al abrir la pantalla. El contrato está propuesto
   (`docs/PHASE3_CLINICAL_TRACE_PERSISTENCE.md` §4) y **no** implementado: crear el almacenamiento es un cambio de
   esquema no autorizado. Mientras tanto, un encuentro histórico se lee con el lector del día, que dice su versión
   y el digesto de los eventos que leyó.
2. **La verificación sobre la aplicación desplegada no se hizo**: esta sesión no dispone de credenciales de una
   cuenta de prueba del entorno de desarrollo. Lo verificado son **las pantallas reales** con AppTest, que es el
   método del repositorio, y que la aplicación desplegada responde.
3. **Ninguna lectura curricular se muestra**, porque ningún marco está aprobado. La pantalla docente muestra el
   registro, no una interpretación.
4. **La rotación no existe como entidad del repositorio**: hoy es un campo declarado en el marco, no un catálogo.
5. **El puente curricular liga por `evidence_field`, no por comportamiento observable individual.** Afinarlo
   —qué campo del registro observa cada comportamiento— es una decisión docente.
6. **Los once desafíos declaran el mismo hueco** (`reflection`): la reflexión posterior es otra capa del intento y
   el registro del encuentro no la lleva. Decidir si una lectura curricular debe alcanzarla es una decisión.
7. **La fila «Qué se indicó» de un encuentro histórico muestra el texto de la orden**, porque esos encuentros no
   guardaron libro de órdenes. Es lo que se escribió, no una interpretación de lo que se ejecutó.
8. **El idioma del expansor técnico** (sólo docente) y de las leyendas del registro sigue en inglés dentro del
   propio registro; la pantalla dice lo mismo en español a través del catálogo, sin reescribir el registro.

## TD-173 · Lo que la persistencia y la infraestructura curricular dejan declarado (2026-12-19)

Decisiones: `FD-CT-17` a `FD-CT-20`, `FD-P3-316`.

1. **La retención es política institucional y no está implementada.** Nada borra ni caduca; una prueba lo exige
   sobre el propio código. Con ella siguen abiertas: si se guardan interpretaciones de marcos no aprobados, la
   exportación de estas capas y quién puede pedir la representación de un encuentro ajeno (hoy, quien ya puede
   abrir ese intento).
2. **La escritura al cerrar el encuentro es *best effort*.** Si el almacén no puede escribir, el encuentro cierra
   igual y se lee con el código del día, como antes de este contrato. No hay reintento ni cola.
3. **Los encuentros ya cerrados antes de este ciclo no tienen representación** hasta que alguien la pida. No se
   hizo relleno retroactivo: hacerlo es una decisión, y cada encuentro histórico se leería con el lector de hoy.
4. **8 de 33 comportamientos observables siguen sin vincular.** Son los que describen razonamiento que los campos
   actuales del registro no aíslan; están declarados uno por uno y son la entrada del análisis de mecanismos.
5. **El léxico de comportamientos está en inglés** y es una lista de frases, no comprensión semántica: liga las
   palabras que el currículo usa, y una redacción distinta de la misma idea queda sin vincular en vez de mal
   vinculada.
6. **Ningún marco curricular está aprobado** y ninguna lectura curricular se muestra en pantalla: los estados de
   comportamiento existen como capa de lectura, no como pantalla.
7. **La etapa de propuesta de casos no genera nada.** Generar usa un modelo de lenguaje y es un paso aparte, no
   autorizado; la validación clínica va antes de usar cualquier caso con un residente.
8. **La huella de build cambia con cualquier fuente**, incluidos los tests y los documentos `.py`: identifica el
   build, no la versión clínica. Dos despliegues de la misma versión con un test distinto dan huellas distintas.
9. **La verificación manual de la aplicación desplegada sigue pendiente** (credenciales): lo verificado son las
   pantallas reales con AppTest y que el despliegue responde.

## TD-174 · Lo que el marco curricular de Urgencia deja declarado (2026-12-19)

Decisiones: `FD-CT-21` a `FD-CT-23`, `FD-P3-317`.

1. **El documento oficial de la segunda especialidad no se ha obtenido ni verificado.** Lo declarado para
   Interna / Hospital Medicine es una **muestra escrita para la prueba de adaptabilidad**, no un currículo, y el
   programa es provisional: no puede leer la evidencia de ningún encuentro real. Verificar un documento es trabajo
   humano (leerlo y registrar organización, versión, URL, fecha y convención de páginas).
2. **8 de los 33 comportamientos de Urgencia siguen sin vincular.** Están declarados uno por uno y son la entrada
   del análisis de mecanismos de la línea clínica.
3. **Ningún marco está aprobado** y ninguna lectura curricular se muestra en pantalla.
4. **Los niveles de formación son los años del currículo** (1–3). «Rotación» sigue siendo un campo declarado, no un
   catálogo del repositorio.
5. **La propuesta de caso no escribe el caso.** Entrega la especificación; la narrativa, los hallazgos y la
   fisiología son el paso aparte no autorizado, y la validación clínica va antes de usarlo con un residente.
6. **La especificación nombra las acciones definitivas que la familia modela**, leídas de los propios casos; no
   afirma que esas acciones basten para observar el comportamiento.
7. **El ejemplo sellado va por su tercera representación.** Cualquier cambio de los siete archivos que su
   provenance declara obliga a publicar un sucesor; los anteriores no se editan.
8. **La política de retención y el piloto con residentes siguen pendientes por indicación expresa** (no son deuda
   técnica: son decisión).

## TD-175 · Lo que la apertura de E4 y el paquete curricular dejan declarado (2026-12-19)

Decisiones: `FD-E4-01` a `FD-E4-04`, `FD-EM-01` a `FD-EM-03`, `FD-IM-01` a `FD-IM-03`, `FD-CASE-01`, `FD-P3-318`.

1. **La bitácora de la revisión docente sigue sin firma.** Se aceptó como limitación sólo para esta revisión de un
   proceso (FD-FAC) y sigue igual con E4 abierta.
2. **Las retenciones anteriores se liberan con interruptores del operador**, no porque sus revisiones consten
   verificadas contra el almacén: los registros de esas revisiones siguen **reportados, no verificados**.
3. **Ninguno de los cinco documentos de Interna / Hospital Medicine está verificado**, y por eso no hay
   localización de competencias. Es trabajo humano con el PDF delante.
4. **Dos competencias de Urgencia (R1-06 y R2-04) quedan con un solo comportamiento vinculado**: si el marco se
   aprobara tal como está, su lectura sería estrecha ahí, y debe decirse al leerla.
5. **No existe la tabla competencia × caso**: hoy la oportunidad la decide la declaración congelada con cada
   encuentro. Construirla es una decisión.
6. **El paso de generación de casos no está autorizado** y, con él, quedan abiertos qué entra en su prompt, dónde
   se guarda el borrador y bajo qué contrato de versionado, y si la vía de **composición** del catálogo (que no usa
   IA) se prefiere a un modelo.
7. **El piloto con residentes y la política de retención siguen pendientes por indicación expresa.**

## TD-176 · Lo que la revisión preliminar de E4 deja declarado (2026-12-19)

Decisiones: `FD-E4-05` a `FD-E4-20`, `FD-P3-319`.

1. **La revisión humana de E4 sigue en cero trayectorias.** El análisis de IA no la sustituye, no se registró en el
   almacén de la revisión y no cuenta para la retención del vigésimo envío. E5, E6 y E7 siguen bloqueadas por ella.
2. **Los diez caminos de manejo no son independientes del caso.** Se escribieron contra las presiones del varón de
   57 años; en la mujer de 72, cuatro nunca llegan a su paso de vasopresor y registran el mismo curso que `3B-F-A`.
   Las veinte pantallas cubren **16** cursos distintos. Reescribir los caminos por caso, o revisar una sola vez las
   cuatro degeneradas, es decisión docente (FD-E4-08).
3. **La severidad de llegada de los dos casos sigue sin declarar** y con ella quedan clavadas la frecuencia cardíaca,
   la frecuencia respiratoria y el lactato. La selección de una pareja admisible por caso es una decisión docente
   abierta desde 2026-10-29 que nadie ha tomado.
4. **La frecuencia cardíaca de llegada del varón es inalcanzable** con el perfil comprometido desde cualquier
   severidad admisible (máximo 112,4 /min frente a 124). Cerrar D1 exige reabrir la ganancia cronotrópica en Fase 2.
5. **La fracción de la taquipnea de llegada atribuible a la acidosis no está decidida**, y con el punto medio del
   exceso de lactato la mujer tratada cae al piso ventilatorio (14,9 /min), que es inverosímil.
6. **El peso relativo del volumen y del vasopresor sobre la perfusión no está calibrado**, y la ganancia del relleno
   no puede corregirlo: lo desbalanceado es la respuesta del gasto a precarga frente a poscarga, dentro del núcleo.
7. **Conviven tres lecturas de consciencia** y el residente ve la menos defendible; el canal neurológico compartido
   vale cero en las veinte trayectorias y la sala no puede representar obnubilación.
8. **La pérdida de sangre no depende de la presión**, de modo que el modelo no puede representar por qué existe la
   hipotensión permisiva; la magnitud de un acoplamiento no está publicada.
9. **La solicitud de control definitivo es alcanzable en la página viva** por la interconsulta de gastroenterología y
   nunca fue revisada; hoy el piloto la acota terminando el encuentro en la frontera.
10. **El estudio de la severidad de llegada no elige nada.** `test_gi_arrival_severity_survey.py` mide y declara; elegir
    una pareja, una frecuencia intrínseca o una fracción atribuible sigue siendo decisión docente.

## TD-177 · La Enmienda 4 y la verificación escalonada dejan abierto (2026-12-19)

Decisiones: `FD-E4-23` a `FD-E4-31` (las aprobaciones de D0 a D7), `FD-A4-01` a `FD-A4-05`, `FD-BRANCH-01`,
`FD-VERIF-01` a `FD-VERIF-07`.

1. **La Enmienda 4 no está certificada.** Su registro existe y dice `CANDIDATE`. Hasta que la certificación
   integral corra con la vista previa y ese registro diga `CERTIFIED`, la autoridad viva sigue sobre la Enmienda 3
   y la compuerta rechaza al sucesor sin certificar nombrando `active_core_certified` como la **única** condición
   que falla. Eso no es un fallo que ocultar: es la compuerta funcionando.
2. **Re-ligados: hechos, con una excepción razonada.** La concesión de presión (V4), la de norepinefrina (V2) y el
   par dormido ya nombran la Enmienda 4; `runtime_tone_snapshot.py` **no se re-liga y el registro dice por qué**:
   sus constantes describen la fuente de vinculación del registro **sellado**, no un requisito del núcleo vivo.
3. **Las pruebas de linaje se repartieron.** El portal del núcleo vivo vive en
   `test_phase2_amendment_4_lineage.py` (16 pruebas) y el archivo de la Enmienda 3 conserva lo suyo (33), leído
   sobre su árbol. Verificación focalizada del conjunto afectado: **11 archivos, 402 pruebas, 0 fallas, 0 errores**,
   manifiesto conciliado, con la vista previa. No es la suite completa y no certifica nada.
3b. **Dos límites declarados de la Enmienda 4**, el primero condición para certificarla:
   - bajo la vista del árbol de la **primera** enmienda compuesta a través de **dos** etapas, ninguno de los cinco
     digestos de congelamiento recalcula: se calculan sobre el listado del paquete y los envoltorios de ruta de dos
     etapas no se componen (el de la cuarta etapa no es un `Path`, así que el bucle de la anterior lo salta). Bajo
     la vista del **cierre**, que sí se compone, los valores del cierre sí recalculan, y es la vista que usa la
     compuerta;
   - la **cadena de reconstrucciones es de un solo paso**: una reconstrucción declarada de las concesiones de
     presión 1 y 2, ligadas a la Enmienda 2, ya no abre nada, y el rechazo lo dice con su nombre.
3c. **Lo que la primera certificación externa encontró** (run sobre `bc8d984`, cuatro fragmentos, ~36–67 min cada
   uno): **15 383 pruebas contadas, 24 fallas, 0 errores**, y **cinco guardias de `clinical_core` sin terminar** con
   el tiempo de espera de 2 400 s por archivo, ya subido a 5 400 s. Las 24 fallas **no están diagnosticadas**: es lo
   primero que hay que mirar de la certificación externa. El paso de privacidad falló por **siete falsos
   positivos** —nombres de pruebas parametrizadas del propio repositorio— ya corregidos y con tres pruebas que lo
   fijan.
4. **Ninguna reserva cronotrópica está elegida.** La enmienda crea el ancla; qué reserva declara cada paciente, y
   si la declara, es decisión docente. Mientras no se declare, el comportamiento es idéntico al anterior (probado).
5. **D4, D5 y D6 no están implementadas.** Aprobadas para desarrollo el 2026-12-19, sin candidato todavía.
   D7 queda explícitamente como limitación declarada, sin implementación.
6. **El flujo de integración continua no se ha ejecutado nunca.** Está escrito en
   `.github/workflows/verificacion.yml`; el proxy de este entorno bloquea la ruta de permisos de Actions, así que
   no se pudo comprobar si Actions está habilitado. La lista de flujos responde y devuelve cero.
7. **El ejecutor anterior no se retira.** `suite_particionada.py` queda como referencia histórica y como segunda
   implementación independiente. Mientras los dos existan, hay dos formas de contar y conviene que digan lo mismo.
8. **La base de tiempos nace de una sola máquina.** `tiempos.json` guarda el máximo medido en este contenedor
   (4 núcleos). En otra máquina el reparto será peor hasta que se vuelva a medir allí.

## TD-187 · Abrir una enmienda deja rojas las pruebas que afirman cuántas hay

**Qué pasa.** Al abrir `PHASE2_AMENDMENT_5` quedaron **17** pruebas en rojo, medidas archivo por archivo: 7 en
`test_phase2_amendment_3_lineage.py` (28 pasan), 2 en `test_phase2_amendment_lineage.py` (19 pasan), 1 en
`test_phase2_amendment_2_lineage.py` (12 pasan) y 7 en `test_runtime_shadow_evidence.py`. Las diecisiete son de **una
sola clase**: afirman que el linaje tiene cuatro enmiendas, o leen el texto vivo sin componer la vista de la etapa
nueva. **Ninguna es una falla de física**, y el archivo de la cuarta enmienda ya quedó verde (16/16) con sus
adaptaciones declaradas.

**Lo que ya se hizo y sirve de plantilla.** En el archivo de la cuarta: nombrarla por su POSICIÓN en el linaje y no
por «el último», leer su árbol con la fixture `amendment_4_tree` de la quinta, y hacer que las seis pruebas del
MECANISMO de la compuerta nombren el núcleo **vivo**, porque de él hablan. Lo que protegen no cambió.

**Dos caminos medidos y descartados, para que nadie los repita.** (1) Recortar el linaje dentro de la vista de la
cuarta rompe más de lo que arregla: el núcleo vivo deja de ser miembro y el motivo del rechazo pasa a decir
`NOT_IN_THE_LINEAGE`, que es otra cosa. (2) Pedirle el árbol de la tercera a la etapa **más nueva** la lleva de 2
fallas a 19, porque la vista compuesta oculta también las fuentes de la cuarta, que ese archivo sí espera ver.

**Y una reparación que sí entra en el patrón bueno:** `test_phase3_tone_review_records.py` tenía dos pruebas que
REGENERAN contenido corriendo la sombra, y la sombra no se abre con un núcleo que la compuerta rechaza
—`ShadowPhysiologyRunner.open` devuelve un runner sin anclas y la regeneración reventaba con un `AttributeError` en
vez de rechazarse—. Ahora se saltan por el **estado real** del linaje, como las 219 que TD-185 dejó bien, y el archivo
queda 15 pasadas + 2 omitidas.

**Por qué no se cerró del todo aquí.** Es trabajo mecánico de adaptación, del mismo tipo que la cuarta enmienda pagó
al abrirse (tres ciclos), y conviene hacerlo con la medición delante y no a ciegas. Queda como lo siguiente del
frente del núcleo, antes de certificar la quinta: **una certificación no puede declararse satisfactoria con pruebas
obligatorias en rojo**, igual que no puede con pruebas obligatorias omitidas.

## TD-185 · El repunte de etapa es manual y crece con cada enmienda

**Qué pasa.** Cada guardia de un paquete cerrado de `clinical_core/` pide la vista del cierre a *la etapa más nueva*:
hoy `amendment_4.chain(patch)`. El nombre de la etapa está escrito en el archivo de prueba. Abrir una enmienda nueva
obliga, por tanto, a repuntar a mano todos los archivos que nombraban la anterior —en este ciclo, **24 archivos de
guardia más 7 de concesión**— y cada uno que se olvida falla con un mensaje que parece un defecto de reconstrucción y
no lo es.

**Por qué no se resolvió al abrirla.** La indirección obvia (un `clinical_core.newest` que reexporte la etapa viva) no
se puede introducir sin que los archivos de los ancestros la nombren, y esos archivos están **sellados**: su digesto
recomputado los cubre y de ellos depende la reconstrucción del cierre. Cambiarlos para ahorrar trabajo futuro rompería
la garantía que el trabajo futuro existe para proteger.

**CERRADA el 2026-12-20**, por el camino que esa objeción deja abierto: la indirección **no vive en el núcleo**.
`test_core_stage.py` —capa de pruebas, que es la que el aislamiento de la Fase 3 admite para leer la sombra— expone
`NEWEST`, el módulo de etapa que el linaje certificado declara como reversión de su miembro activo
(`runtime_shadow.CORE_LINEAGE[-1].reversal`). Ninguna fuente de `clinical_core/` se tocó, así que ningún digesto se
mueve y la compuerta sigue en verde con el núcleo intacto.

Lo aplicado, medido: **65 archivos y 70 importaciones** pasaron de `from clinical_core import amendment_4 as newest` a
`from test_core_stage import NEWEST as newest`. El alias ya decía lo que querían decir —`newest`, no «la cuarta»—, y
por eso el cambio es de **dónde sale el objeto** y no de qué afirma la prueba: **no se renombró ninguna constante**
(`OWN`, `REVERSAL`, `REVISION`, `TUPLES_ADDED` son constantes DE la etapa, y repuntarlas con una sustitución ancha
cambia lo que la prueba afirma, cosa que ya hubo que revertir en este mismo ciclo).

**Seis archivos siguen nombrando la etapa por su nombre, con motivo escrito** en
`test_phase2_amendment_3_lineage.NOMBRAN_LA_ETAPA_CON_MOTIVO`: los cuatro de linaje, el de sucesión de concesiones y
el de sucesión del lector. Afirman algo de una etapa **concreta** —su digesto, su estado de certificación, su posición,
qué archivos son suyos—, y con la indirección esas afirmaciones se volverían tautologías. Una guarda nueva recorre el
árbol de sintaxis de cada prueba y falla si alguien más la nombra sin motivo, de modo que la Enmienda 5 no vuelve a
costar setenta ediciones y, si alguien las reintroduce, la guarda lo dice.

**Lo verificado y lo que falta.** Recolección de los 65 sin error de importación (2 131 pruebas), y ejecución del lote
de 35 —los 25 con la importación dentro de una función, que la recolección no cubre, más los baratos—. Los otros 32,
que son los guardias caros del núcleo (unas 8 h secuenciales), quedan para la primera suite completa de nivel 3 sobre
esta rama: el cambio es de importación y la recolección cubre su riesgo principal, pero **la suite completa todavía no
se corrió sobre este candidato**.

**Qué costaría cerrarla.** Un módulo nuevo en la capa de la Fase 3 —fuera de `clinical_core/`— que los archivos de
prueba importen en lugar de nombrar la etapa, más una prueba que falle si algún guardia vuelve a nombrar una etapa
por su nombre. No cambia ninguna fisiología ni ningún digesto. Es trabajo de infraestructura de pruebas, y no está
autorizado dentro de este ciclo.

**Consecuencia mientras siga abierta.** La certificación de cada enmienda incluye un ciclo de repunte mecánico cuyo
tamaño crece con el número de guardias. No afecta a la fisiología, a la autoridad ni a ningún registro sellado.

## TD-186 · Cada certificación de enmienda vuelve a chocar con «el núcleo vivo está certificado»

**Qué pasa.** Dos pruebas afirman que el miembro activo del linaje está `CERTIFIED`. Mientras un sucesor se está
certificando eso es falso por construcción, así que la corrida certificadora las ve rojas; y como la compuerta sólo
acepta un `CERTIFIED` cuyo bloque traiga `failures == 0` y `errors == 0`, sin ellas en verde **no existe ninguna
corrida que autorice escribir la palabra**. La Enmienda 3 lo resolvió con adaptaciones declaradas y la Enmienda 4 tuvo
que resolverlo otra vez (FD-A4-16). Son dos archivos por enmienda, y el patrón se repetirá en la quinta.

**Por qué no se cerró ahora.** La adaptación de la Enmienda 4 ya es genérica —acepta que la única condición que puede
faltar sea la propia certificación, y sigue rechazando cualquier otra— así que **no** habrá que volver a escribirla:
lo que queda abierto es si el repositorio quiere además una forma explícita de decir «estoy certificando», en vez de
que cada archivo lo deduzca de la palabra del registro. Eso es una decisión de diseño sobre la compuerta, no un
defecto, y hacerla durante una certificación habría cambiado el candidato.

**Qué no debe perderse al cerrarla.** Que una prueba marcada `real_core_lineage` nunca acepte la vista previa; que la
vista previa viva sólo en el entorno de pruebas; que una sub-sesión que hereda la variable **cargue también el plugin**,
porque si no, un mutante aparece cazado por la compuerta y no por el mutante; y que ninguna adaptación afloje las seis
condiciones que `_carries_its_evidence` exige de un `CERTIFIED`.

## TD-188 · Las concesiones de GI y el par siguen ligados a la Enmienda 4 — **CERRADA el 2026-12-21 (FD-A5-12)**

**Qué pasa.** `runtime_pressure_grant.py` (`GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V6`), `runtime_ne_grant.py`
(`GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V4`) y `runtime_authority_pair.py` nombran `PHASE2_AMENDMENT_4` y su
digesto `a7bdd4ad…`. Con la Enmienda 5 abierta el núcleo vivo es otro, así que la **autoridad viva de desarrollo de
presión de GI se detiene en el minuto 0 con `CORE_MISMATCH`**. Eso es la compuerta funcionando, no un defecto, y está
medido en los dos sentidos: las 63 mediciones de `test_phase3_management_trace.py` y `_page.py` se saltan hoy por el
portón del linaje, y **las mismas pasan sobre el árbol de la Enmienda 4 certificada (`b7f4f98`)**, así que no son una
regresión de esta enmienda.

**Qué se intentó y se revirtió, con su medición.** La re-ligación completa se construyó: concesión de presión **V7**,
norepinefrina **V5** y un **tercer** re-ligado del par, cada una como versión nueva (una concesión nunca se edita),
con sus huellas calculadas (`bf1fb0d9…`, `3ff1fcef…`) y el cuerpo copiado de la anterior salvo el linaje. Medido, deja
**decenas de fallas y errores** en los archivos de concesión y de autoridad, que fijan la versión viva por literal:
`test_phase3_grant_supersession.py`, `test_phase3_ne_authority.py` y los del par. Hacerlo a mitad de una certificación
convierte un candidato verificable en uno que nadie ha medido, así que se revirtió entero.

**Qué la cierra.** La re-ligación pertenece al **ciclo de certificación de la Enmienda 5**: emitir las tres versiones
nuevas, mover los anclajes de versión viva que los archivos de prueba fijan, y verificar el conjunto. Hasta entonces la
autoridad viva sigue sobre la Enmienda 4, que es lo correcto: está ligada por concesión a un miembro **certificado**.

**Qué no debe perderse al cerrarla.** Que una concesión emitida no se edita nunca; que el re-ligado es **puro** y no
amplía nada (misma instantánea, mismos dos casos, sólo presión); que la condición `certified` de la compuerta no se
toca, así que una corrida de desarrollo ordinaria sigue sin abrir nada mientras el registro diga `CANDIDATE`; y que
ninguna de las 63 mediciones se relaje para que pase.

## TD-189 · El portón del linaje no puede vivir en `conftest.py` — **CERRADA el 2026-12-21 (FD-A5-13)**

**Qué pasó.** La primera reparación del portón (TD-187, FD-A5-08) lo puso en `conftest.py` como marca `lineage_gated`
con su fixture. Funciona, pero rompe una garantía real que el repositorio ya comprueba: `conftest.py` lo carga **toda**
prueba y el aislamiento de la Fase 3 (R13, H20) sólo admite que lean la capa sombra los dos puntos de cableado y el
**código de pruebas**; `test_shadow_core_isolation.py` y
`test_phase2_amendment_3_lineage.py::test_the_certification_preview_is_an_explicit_test_plugin_and_nothing_loads_it`
lo verifican por nombre de archivo, y el segundo además prohíbe que `conftest.py` nombre la bandera de la vista previa.

**Cómo quedó.** El portón vive en `test_lineage_gate.py` —un archivo que empieza por `test_` a propósito, igual que el
plugin de la vista previa— como una **fixture autouse** que cada archivo importa en una línea. Veintisiete archivos lo
usan.

**Qué queda abierto.** Que la fixture se importe «por costumbre» en un archivo que no la necesita, o que se olvide en
uno nuevo que sí. Hoy no hay guarda que lo compruebe: la que existe (`test_phase2_amendment_3_lineage.py`) comprueba
que nadie se salte **por la bandera**, no que quien deba saltar por el estado lo haga. Una guarda que mida eso tendría
que saber qué archivo necesita la autoridad viva, y eso hoy sólo se sabe corriéndolo.
## TD-191 · Lo que la especificación completa y el mapa de integración dejan declarado (2026-12-21)

Decisiones: `FD-SPEC-01` a `FD-SPEC-07`, `FD-GAP-01` a `FD-GAP-06`, `FD-INT-01` a `FD-INT-03`, `FD-P3-320`.

1. **Nada se generó, y generar sigue sin autorización.** El camino llega hasta
   `COMPLETE_SPECIFICATION_NOT_A_CASE`, que es exactamente `SPECIFIED_FROM_A_COMPETENCY`. El paso siguiente usa un
   modelo de lenguaje y no está autorizado; qué entra en su prompt, dónde se guarda el borrador y bajo qué contrato
   de versionado siguen sin decidir.
2. **Doce de los quince argumentos de un caso ejecutable son autoría clínica**, y ninguna derivación los produce.
   Lo que la especificación aporta es uno (la familia) y acota dos. Decir que «falta poco» para generar un caso
   sería falso: falta el caso entero menos su contexto.
3. **El vínculo comportamiento → campo del registro sigue `PROPOSED_NOT_APPROVED`.** El léxico de
   `curricular_behaviors.BEHAVIOR_LEXICON` es revisable y nadie lo ha revisado; la completitud de una especificación
   no lo valida.
4. **Los cuatro huecos de Urgencia siguen abiertos, y su cierre no es trabajo de esta capa.** Los dos de encuadre
   esperan una versión nueva del registro (`clinical_trace.VERSION`, hoy `CT-1`) y un registro sucesor del ejemplo
   publicado. Los dos de reflexión esperan una ranura nueva del encuentro o una decisión docente sobre leer la
   reflexión, que hoy no está concedida. **Ninguna de las cuatro se cierra ensanchando una frase del léxico**, y
   hacerlo sería exactamente la lectura gruesa que esta capa existe para reemplazar.
5. **El estado del documento se cerró por omisión; lo que no se revisó es quién verifica.** `NOT_VERIFIED` por
   defecto cierra la ruta, pero **quién** verifica un documento oficial nuevo y lo registra en
   `competency_mapping.SOURCES` sigue sin decidir, y ninguna especialidad fuera de Urgencia está verificada.
   Interna / Hospital Medicine sigue provisional y sin documento oficial obtenido.
6. **Ningún marco está aprobado, y la aprobación son dos decisiones.** `APPROVED_AS_A_FORMATIVE_READING_FRAMEWORK`
   y `APPROVED_AS_AN_INSTRUMENT_OF_COMPETENCE_ASSESSMENT` responden preguntas distintas, y la segunda no se sigue de
   la primera. Mientras tanto **ninguna lectura curricular aparece en ninguna pantalla**, y por eso la capa C del
   almacén (la interpretación persistida) no tiene llamador fuera del propio almacén.
7. **La «certificación técnica» de esta línea no está medida.** El registro de regresiones
   (`run_regressions.py`) no incluye ninguna prueba de estas capas: son otra familia de archivos. Lo que hay es
   cobertura de pytest enfocada. Afirmar que estas capas están certificadas porque la corrida de certificación del
   candidato pasó diría más de lo que esa corrida comprueba.
8. **El mapa de integración es un mapa.** `docs/PHASE3_INTEGRACION_PROGRESIVA.md` mide qué está enchufado y nombra
   la decisión que falta en cada capa; el orden de su §5 es una lectura del riesgo y **no una decisión tomada**.
   Ninguna capa está validada educativamente, y eso exige el piloto, que sigue pospuesto.
9. **Numeración a reconciliar en el merge.** Esta entrada tomó `TD-191` y la fila de publicación `FD-P3-320`
   porque varias ramas hermanas avanzaban en paralelo sobre los mismos registros; si el merge encuentra otro uso de
   esos números, hay que renumerar esta entrada, no la otra.

### Cierre de TD-188 y TD-189 (2026-12-21)

**TD-188** se cerró con FD-A5-12: presión **V7**, norepinefrina **V5** y el tercer re-ligado del par, las tres sobre
`PHASE2_AMENDMENT_5`, cada una como **versión nueva** y sin editar ninguna anterior. Lo que la medición corrigió del
diagnóstico anterior: **la causa de las 86 fallas no era el identificador de la concesión** sino el digesto del perfil
del par, que se movió al ganar `CoreProfile` tres campos; el mecanismo que lo resuelve ya existía y lo único que
faltaba era declarar los tres, y ahora se **derivan del linaje**. Lo que queda abierto, y es lo que vale decir: la
cadena de reconstrucción no alcanza `PHASE2_AMENDMENT_1`, porque **ninguna** etapa viva —ni la cuarta ni la quinta—
nombra su recomputación; ese hueco está **declarado por prueba** en vez de tapado.

**TD-189** se cerró con FD-A5-13: el portón vive en `test_lineage_gate.py`, la versión vigente de cada concesión se
resuelve desde su registro de sucesión, y las dos exenciones por forma quedan atadas al linaje con controles
negativos. Lo que sigue sin guarda, y queda dicho: que la fixture del portón se importe «por costumbre» en un archivo
que no la necesita, o que falte en uno nuevo que sí. Medirlo exigiría saber de antemano qué archivo necesita la
autoridad viva, y eso hoy sólo se sabe corriéndolo.

## TD-190 · Un nombre de punto que la capa de sombra no conoce se lee como la esquina superior de la región — **ABIERTA (2026-12-21, FD-CONS-05)**

**Qué pasa.** `runtime_shadow_families._bundle_profile` acepta cuatro nombres de punto declarados
(`runtime_shadow_families.POINTS` más `COMMITTED = "committed_default"`) y resuelve **cualquier otro** como
`edge = "upper"`, es decir la esquina superior de la región de parámetros; `_point_index` hace lo mismo y devuelve el
último punto de cada tramo comprometido. Una errata en el nombre del punto, o un nombre nuevo que nadie registró, **no
es rechazada**: selecciona en silencio el testigo **ALTO** de todas las magnitudes.

**Cómo se encontró.** Bitando a la propia medición de la consolidación de familias: una primera pasada de
`test_family_consolidation_analysis.py` pasó la cadena `"committed"` —que parece el nombre del punto comprometido y no
lo es— y midió, sin avisar, la esquina superior del perfil de la hemorragia digestiva, con 25 campos distintos de los
reales. Las cifras publicadas están tomadas después de corregirlo.

**Por qué importa y por qué no es grave hoy.** El repositorio falla cerrado en todo lo demás de esta clase: unidades,
tasas, órdenes incompletas, linaje, concesiones. Aquí no. Lo que lo contiene es que ninguna ruta registrada pasa un
nombre no declarado —`ShadowPhysiologyRunner.open` tiene `point=COMMITTED` por omisión, y una prueba de
`test_family_consolidation.py` comprueba que ninguna de las diez corridas de la medición usa otro—, así que **no hay
ninguna evidencia publicada contaminada** por esto. Es un riesgo de uso futuro, no un defecto en producción.

**Qué lo cerraría.** Que los dos resolvedores rechacen un nombre que no esté en el conjunto declarado, con su control
negativo de que los cuatro nombres declarados siguen leyéndose igual. Es un cambio en la capa de la Fase 3, **fuera**
de `clinical_core/`, así que no mueve el digesto del núcleo ni ninguna concesión. No se hizo en este ciclo porque el
encargo era medir la consolidación y no reparar la capa, y porque tocar el resolvedor de puntos cambia el
comportamiento de todos los arneses que lo usan: pide su propia verificación.

**Pruebas que lo fijan.** `test_family_consolidation.py::test_an_unknown_point_name_reads_as_the_upper_corner_instead_of_failing`,
`::test_negative_control_the_declared_points_still_read_as_themselves` y
`::test_no_certified_run_is_affected_by_the_defect`.

### TD-197 · Los binarios de PostgreSQL estaban fijados a una versión — **CERRADA (2026-12-21)**
**Qué pasaba.** `PG_BIN` estaba escrito como `/usr/lib/postgresql/16/bin`. Este contenedor tiene la 16 y el ejecutor
de GitHub trae otra versión, así que allí `initdb` no existía: el PostgreSQL desechable no se levantaba, las pruebas
que lo piden se omitían **por configuración** y, por la regla del propio ejecutor, la corrida no era satisfactoria —
por una ruta, no por el código. Es la clase **«defecto del ejecutor»**, no una regresión ni un tiempo de espera.
**Cómo se cerró.** Los binarios se BUSCAN: `MRS_PG_BIN` si está, después la versión más alta instalada que tenga
`initdb`, después `pg_config --bindir`, después el PATH. Sin ninguno, el motivo sigue siendo `SIN_BINARIOS` con una
ruta que mirar, y la omisión sigue impidiendo el verde: no se relajó la garantía, se reparó la resolución.
**Pruebas que la fijan.** `test_verificacion_executor.py::test_e1`, `::test_e2`, `::test_e3`.

### TD-201 · El PostgreSQL desechable lo decidía el nivel y no los archivos — **CERRADA (2026-12-21)**
**Qué pasaba.** El ejecutor levantaba su PostgreSQL desechable sólo en `nivel3`: estaba escrito
`postgres_desechable(todos) if nivel == "nivel3" else (..., {"estado": "NO_APLICA"})`. En cualquier otro nivel el
informe declaraba `postgres: NO_APLICA` **aunque los archivos pedidos fueran justamente los de PostgreSQL**, y sus
pruebas se omitían **por configuración** con los binarios instalados y disponibles en la máquina. Medido el
2026-12-21 sobre los dos archivos reales, con `nivel1`:

| | antes | después |
|---|---|---|
| `postgres.estado` | `NO_APLICA` | `LEVANTADO`, puerto 55433, 2 bases |
| pruebas ejecutadas | 0 | **15** |
| omisiones por configuración | **15** (`MRS_TEST_POSTGRES_URL is not set`) | 0 |

El `nivel2` tenía el mismo agujero en cuanto las pruebas de lo tocado arrastraran un archivo de PostgreSQL, que es
exactamente lo que hace: `NIVEL2_FIJO` no los nombra, pero el nivel se amplía con lo tocado y lo afectado. Es la
clase **«defecto del ejecutor»**, no una regresión ni un tiempo de espera, y es hermana de `TD-197`: las dos
omitían las mismas pruebas, una por una ruta y otra por una condición de nivel. Por eso cerrar `TD-197` no cerró
la clase — y es el caso que el encargo nombra: no dar por cerrada una clase de defectos porque se corrigió una
causa probable.

**Cómo se cerró.** No hace falta ninguna condición de nivel: `postgres_desechable` ya devuelve `NO_HACE_FALTA` sin
levantar nada cuando ningún archivo menciona la variable, así que la decisión la toman **los archivos**. La
garantía no se tocó: si los binarios faltan, el estado sigue siendo `SIN_BINARIOS` y la omisión sigue impidiendo
el verde.

**Pruebas que la fijan.** `test_verificacion_executor.py::test_h1` (los tres niveles consultan al ayudante, con un
espía que devuelve un estado centinela para que la aserción no pueda pasar por un atajo), `::test_h2` (control
negativo con el ayudante real: decidir por archivo no levanta un servidor de más) y `::test_h3` (la pertenencia la
decide el texto del archivo). Comprobado que no son tautologías: reintroducido el defecto a propósito, fallan
exactamente las cuatro variantes de `nivel1` y `nivel2` y pasan las tres de `nivel3`.

### TD-202 · El informe no distinguía una regresión real de un tiempo de espera, y el 124 casi nunca se ponía — **CERRADA (2026-12-21)**
**Qué pasaba, en dos capas.**

*Capa 1, el informe.* El único campo que hablaba de archivos problemáticos era `archivos_sin_terminar`, cuyo nombre
dice «no terminó» y cuya definición es «pytest salió con un código distinto de 0 y de 5». El código 1 significa
«hubo fallas», así que un archivo que termina impecablemente con una falla cae en esa lista. El 2026-12-21 eso me
llevó a clasificar **35 fallas reales como artefactos del tiempo de espera**: los cinco archivos rojos aparecían
ahí y leí el nombre del campo en vez de su definición. Es exactamente la distinción que el encargo pide por su
nombre —regresiones reales, pruebas incompletas por tiempo de espera, defectos del ejecutor— y el informe no la
daba.

*Capa 2, y es peor: la marca del tiempo de espera casi nunca se ponía.* `ejecutar_archivo` terminaba su rama de
expiración con `codigo = 124 if codigo == 0 else codigo`. Un proceso al que se mata con `SIGTERM` **no sale 0**:
sale `-15`. Así que el 124 —la marca de «lo mató el límite»— sólo se ponía en el caso imposible de un proceso que
muere y aun así sale 0, y el archivo quedaba con un código negativo, dentro de `archivos_sin_terminar`, sin nada
que lo distinguiera de un archivo con fallas. **Aunque hubiera leído bien el campo, el dato para desmentirme no
estaba.** Lo encontró una prueba nueva de este mismo cierre, que esperaba `expiro_el_tiempo_de_espera` y recibió
`salida_-15_el_proceso_murio`.

**Cómo se cerró.** El informe lleva `clasificacion_de_salida`: cada archivo bajo el código con que salió pytest
—`verde`, `hubo_fallas`, `interrumpido`, `error_interno_de_pytest`, `mal_uso_de_pytest`,
`ninguna_prueba_recogida`, `expiro_el_tiempo_de_espera`, y `salida_N_el_proceso_murio` para lo demás—, con el campo
`significa` diciendo que `archivos_sin_terminar`, que se conserva porque lo leen el consolidado y el flujo, **no**
distingue esas tres cosas. Y el 124 se pone **siempre** que expira, con la señal real guardada aparte
(`senal_al_matarlo`) para diagnosticar. Los dos informes del flujo imprimen las clases en vez de la lista mezclada.

**Pruebas que la fijan.** `test_verificacion_executor.py::test_i1` (una falla es `hubo_fallas` y no un tiempo de
espera), `::test_i2` (un archivo que expira es `expiro_el_tiempo_de_espera` y no una falla), `::test_i3` (un
archivo sin pruebas no es ni lo uno ni lo otro) y `::test_i4`, que es la que importa: las cuatro clases a la vez en
una sola corrida, que es el caso que el informe de certificación no sabía contar; cada una comprueba además que el
campo viejo sigue mezclándolas, que es por lo que hacía falta el nuevo.

### TD-203 · La etapa ocultaba la forma del perfil a todos y el registro sólo a los de dentro — **CERRADA (2026-12-21)**
**Qué pasaba.** La quinta enmienda oculta sus tres nombres a la vista de un árbol anterior por **dos** caminos
distintos, y sólo uno llegaba a todos los lectores:

| qué se oculta | cómo | a quién llega |
|---|---|---|
| la **forma** del perfil | `patch.setattr(CoreProfile, "__dataclass_fields__", recortado)` — sobre la **clase** | a cualquiera que tenga una referencia a `CoreProfile`, la haya tomado cuando la haya tomado |
| las **entradas** del registro | reapuntando el atributo `PARAMETERS` en cada módulo del paquete | sólo a quien lo pida **por el módulo** |

Medido el 2026-12-21: `clinical_core.oxygenation_link.chain` **reapunta** `derived.PARAMETERS` a un diccionario
nuevo, de modo que desde ese eslabón en adelante el registro del módulo y el que tiene en la mano quien hizo
`from clinical_core.derived import PARAMETERS` al importarse **no son el mismo objeto**. Resultado: la misma vista
decía dos cosas —el perfil con tres campos menos y el registro con los tres todavía dentro—, y una etapa anterior
que compara las dos fallaba.

**Dónde se vio.** `test_clinical_core_acid_base.py::test_the_acid_base_physiology_is_off_by_default_and_declared_whole`,
que compara `set(PARAMETERS) == {f.name for f in fields(CoreProfile)}` con las dos referencias tomadas al
importarse. **Clasificación**, hecha como el encargo pide y no supuesta: reproducida idéntica en `966d50a`, el
commit **anterior** a la reparación de `FD-A5-14`, así que la falla es **previa** y aquella reparación fue
necesaria pero **a medias** — es otra vez el caso de no dar por cerrada una clase por haber corregido una causa
probable.

**Cómo se cerró.** El recorte se hace **en su sitio** sobre todas las vistas vivas del registro, buscadas por
nombre de atributo (`PARAMETERS`, `_PARAMETERS`) **y** por contenido, y deduplicadas por identidad. Las dos
acotaciones hacen falta: buscar sólo por contenido toca diccionarios que no son registros y **rompió 34 guardias
de linaje** antes de acotarlo; buscar sólo por nombre deja fuera los alias. Medido al final de la cadena, las
vistas vivas son **cinco** y las que llevan los tres nombres son **tres**: el registro original de 76 entradas que
`clinical_core.amendment_1._PARAMETERS` conserva —el mismo objeto que importó el archivo de prueba— y dos vistas de
73.

**Por qué el retorno de las claves va por un testigo y no por `delitem`.** El parcheador de dentro del paquete
(`_Patcher`) sólo sabe reponer atributos, y **no se le puede añadir** `delitem`: vive en una fuente del cierre que
debe reconstruirse byte a byte. El retorno se cuelga del único camino que los dos parcheadores comparten —guardan
el valor anterior de un atributo y lo vuelven a asignar al salir—, con un testigo que nace entero, se marca
recortado y devuelve las claves cuando lo reponen.

**Lo que costó.** Dos movimientos del digesto de las mismas 150 fuentes y, con ellos, la **versión 9** de la
concesión de presión y la **7** de la de norepinefrina, re-ligados puros: una concesión nunca se edita.

**Pruebas que la fijan.** Las 163 de etapa, linaje, invariancia y artefactos con la vista previa activa, incluida
la que estaba roja. Comprobado que no es una tautología: la misma prueba falla en `966d50a` y con cualquiera de
las dos versiones a medias del recorte.

### TD-270 · La reparación de `TD-201` mataba al ejecutor en GitHub Actions — **CERRADA (2026-12-22)**
**Qué pasaba.** `TD-201` hizo que el PostgreSQL desechable lo decidieran los archivos y no el nivel, que era lo
correcto. La consecuencia no prevista: desde entonces **cualquier** nivel intenta levantarlo, y la preparación del
cluster hace `shutil.chown(PG_HOME, "postgres", "postgres")`. En este contenedor la corrida es root y funciona; en
**GitHub Actions no lo es**, así que lanza `PermissionError: [Errno 1] Operation not permitted:
'/var/tmp/mrs-pg-nivel3'` y **mata al ejecutor antes de que escriba su informe**.

**Medido** en la corrida de nivel 2 del 2026-12-22 (95 archivos, 10 fragmentos, candidato `efc7e65`): **tres
fragmentos de diez murieron sin dejar ni una cifra** —ni manifiesto, ni clasificación de salida, ni nombres de
pruebas rojas—. El paso del informe lo dijo con las palabras que tenía: «sin informe: la corrida no alcanzó a
escribirlo». Los cinco archivos de PostgreSQL se reparten round-robin, y cayó uno en cada uno de esos tres.

**Lo que esto enseña, y no es menor.** La reparación de `TD-201` convirtió «quince pruebas omitidas en silencio» en
«el ejecutor muere en CI». En el contenedor era mejor y en GitHub Actions era peor, y ninguna prueba lo habría
detectado porque **aquí la corrida es root**: la diferencia de entorno que el ciclo entero estuvo persiguiendo
también afecta al propio verificador.

**Cómo se cerró.** Falla **cerrado**: cualquier fallo de preparación se devuelve como estado `NO_SE_PUDO_PREPARAR`
con su motivo, las pruebas que lo piden se omiten **por configuración** y, por la regla del propio ejecutor, la
corrida **no es satisfactoria**. La garantía no se afloja —una omisión sigue impidiendo el verde—; lo único que
cambia es que el informe se escribe. Y la compuerta de condiciones (`test_certification_readiness_analysis.py`)
rechaza ese estado igual que rechaza `NO_APLICA`, así que tampoco cuenta como cumplida.

**Pruebas que la fijan.** `test_verificacion_executor.py::test_j1` (un fallo al preparar no mata al ejecutor y la
omisión sigue impidiendo el verde), `::test_j2` (el informe se escribe igual, con su manifiesto y su clasificación)
y `::test_j3`, el control que impide que las dos anteriores pasen por estar rotas: sin la mutación, el cluster se
levanta de verdad y no hay ninguna omisión.

**Un defecto de la propia prueba, corregido antes de publicar.** La fixture afirmaba sobre la variable de entorno en
vez de saltarse con el motivo del repositorio, así que medía una falla donde tenía que medir una **omisión**, y
`test_j1` daba cero. Una prueba que mide otra cosa de la que dice no sirve de control.

---

### TD-271 · El ejecutor aceptaba la vista previa pedida a medias y entregaba sus fallas como si fueran del código — **CERRADA (2026-12-22)**
**Qué pasaba.** La vista previa de certificación hay que pedirla **dos veces y de forma explícita**, como documenta
el propio plugin: la variable `MRS_CORE_CERTIFICATION_PREVIEW` **y** `-p test_core_certification_preview` en la
línea de órdenes. Con la variable sola el plugin no se carga, la vista previa **no se aplica** y el portón de linaje
rechaza el candidato. El ejecutor conocía el nombre de la variable —está en `OMISION_POR_CONFIGURACION` desde el
ciclo anterior— y aun así corría, contaba y entregaba las cifras **sin avisar de nada**.

**Medido** el 2026-12-22, al integrar las cuatro líneas del mandato: una corrida de nivel 1 sobre 23 archivos con la
variable puesta y sin `--pytest-extra` dio **34 fallas de 552**, de las que **33 eran de
`test_runtime_authority_surface.py`**. El mismo archivo, en la misma cabeza, aprueba **40 de 40** con el plugin
cargado y falla **33 de 40** sin él. Es decir: el informe decía «hay 33 pruebas rojas» cuando lo que había era una
corrida mal pedida, y el operador —yo— pasó a buscar una regresión del merge que no existía.

**Cómo se cerró.** `correr()` **falla cerrado** antes de ejecutar nada: si la variable está puesta con un valor no
vacío y ningún argumento extra nombra el plugin, devuelve
`LA_VISTA_PREVIA_ESTA_PEDIDA_POR_VARIABLE_Y_EL_PLUGIN_NO_SE_CARGA`, con el valor, los extras recibidos y qué hacer.
No se añade el plugin por cuenta propia: pedirlo dos veces es justamente la garantía que el plugin declara, y
añadirlo en silencio la rompería desde el verificador.

**Pruebas que la fijan.** `test_verificacion_executor.py::test_k1` (la variable sola no corre nada: ni cifras, ni un
solo XML), `::test_k2` (control positivo, con el plugin cargado la corrida sigue su curso y cuenta sus pruebas, para
que `test_k1` no pase con una compuerta que bloquea siempre), `::test_k3` (control negativo, sin la variable no se
exige nada) y `::test_k4` (una variable en blanco no es una vista previa pedida, igual que para el plugin).

**Y un efecto de la propia compuerta, medido y reparado antes de publicar.** `test_verificacion_executor.py` corre
el ejecutor **dentro** de una corrida del ejecutor, así que hereda su entorno: con la variable puesta fuera, la
compuerta nueva se disparaba en **cada** corrida sintética, que no pide ninguna vista previa, y **33 de 55** pruebas
fallaban por ella. Lo repara una fixture autouse que borra la variable heredada; las de la serie K la ponen en su
propio cuerpo, que se ejecuta después de las fixtures. Medido en los dos regímenes: **55 aprobadas** con la variable
puesta fuera y **55 aprobadas** sin ella. Es el mismo aislamiento que exigió `TD-272`, por otra variable, y confirma
que una prueba del verificador que corre dentro del verificador tiene que aislarse variable por variable.

---

### TD-272 · La prueba del cluster heredaba la URL de la corrida de fuera y medía cero omisiones — **CERRADA (2026-12-22)**
**Qué pasaba.** `test_j1` mide que, cuando el cluster desechable no se puede preparar, la prueba que lo pide se
**omite por configuración** y la corrida no queda satisfactoria. La fixture escribe una prueba sintética que se
salta cuando `MRS_TEST_POSTGRES_URL` no está puesta. Pero cuando el ejecutor **de fuera** levanta su propio cluster,
exporta esa variable al proceso, el pytest de dentro la hereda, la prueba sintética **no se salta** y `test_j1`
cuenta cero omisiones.

**Medido** el 2026-12-22: la misma `test_j1` aprueba en una corrida de pytest a secas y falla con
`assert 0 >= 1` dentro de una corrida del ejecutor que levantó el cluster en el puerto 55433. El resultado dependía
de cómo se había invocado la corrida de fuera, que es exactamente lo que una prueba no puede permitirse.

**Cómo se cerró.** La fixture borra `MRS_TEST_POSTGRES_URL` del entorno (`monkeypatch.delenv`, sin exigir que
exista). El ejecutor nunca reutiliza una URL del ambiente —siempre levanta la suya y se la inyecta al hijo—, así que
borrarla no quita ninguna conducta: quita la contaminación. Desde ahí, `test_h1`, `test_h3`, `test_j1`, `test_j2` y
`test_j3` miden lo que hace el **ejecutor** y no cómo se lanzó la corrida que las contiene.

**Lo que esto enseña.** Es el mismo defecto que ya corrigió `TD-270` en esta misma fixture, por el otro extremo:
allí medía una falla donde tenía que medir una omisión; aquí medía la omisión de otra corrida. Una prueba del
verificador que se ejecuta **dentro** del verificador tiene que aislarse de él de forma explícita.

---

### TD-273 · La huella numérica no cubría `atanh`, que es justo la función del campo que más se mueve — **CERRADA (2026-12-22)**
**Qué pasaba.** La huella del entorno de referencia (`test_numeric_reference_analysis.py`) decía cubrir «toda función
trascendente que el núcleo usa», y su prueba de cobertura lo comprobaba **intersecando contra una lista de
trascendentes escrita a mano** —`exp`, `log`, `atan`, `asin`, `erf`…— pese a que el docstring afirmaba lo contrario.
`atanh` no estaba en esa lista. El núcleo la llama en dos sitios: `target_needed`
(`clinical_core/asthma_distress_migration.py:188`) y la cota de `clinical_core/hr_shock.py:204`. Como no estaba en la
lista, la intersección la descartaba, `faltan` quedaba vacío y la prueba pasaba **en verde**.

**Por qué importa aquí y no en abstracto.** El reparto por tipo de magnitud (§4f del diagnóstico controlado) dejó un
solo tipo fuera del redondeo de la última cifra: **`y`, con 32 ULP y 6,74e-15**, treinta veces el épsilon del doble,
y **30 de las 88** diferencias del registro del asma. `y` sale precisamente de `target_needed`, es decir, de
`atanh`. De modo que la función **no cubierta** era la de la magnitud **más dispersa**.

Y hay una consecuencia sobre una conclusión ya escrita: la §4c del diagnóstico descartó la biblioteca matemática
porque glibc 2.39 y glibc 2.43 dan el **mismo** digesto, con **0** evaluaciones distintas. Eso sigue siendo cierto
**para las ocho funciones que la huella cubría**, y `atanh` no era una de ellas. La §4c queda enmendada, no
retirada: lo descartado es lo medido.

**Cómo se cerró.** Tres cosas:

1. **`atanh` entra en la huella**, con la rejilla de fracciones y con puntos pegados al 1 (`0,99`, `0,995`, `0,999`,
   `0,9995`, `0,9999`), que es donde su derivada no está acotada y donde el núcleo la evalúa; el `1,0` va a
   propósito y se registra como error de dominio, no se esconde.
2. **La cobertura se exige desde el complemento**: se parte de todas las funciones de `math` que el núcleo llama
   —por AST del árbol real— y se restan las **exentas**, cada una con su razón escrita (exactas por manipulación de
   bits, predicados, aritmética exactamente redondeada de CPython como `fsum` y `prod`, y enteras). Lo que queda se
   exige. Así una función nueva que nadie eximió **rompe** la prueba hasta que se cubra, en vez de desaparecer en
   una intersección.
3. **La huella se sucede, no se reescribe.** La primera representación —8 funciones, 144 evaluaciones, digesto
   `475d87ebdc87d5ba9887fd111ac3316dfae4553b2f9ed57ef2c2a290838dac65`— queda nombrada como
   `REFERENCIA_DIGESTO_ANTERIOR`. La vigente —9 funciones, 160 evaluaciones,
   `aaab6cdfdcf860041dc451cf620d0b887f009eee67d9b956536e2c99f2e294c8`— la nombra. Comprobado hoja por hoja: las 144
   evaluaciones anteriores dan **el mismo valor** en la vigente, así que la sucesión **amplía y no corrige**.

**Pruebas que la fijan.** `test_numeric_reference.py::test_a1_cubre_toda_funcion_de_math_que_el_nucleo_usa_y_no_esta_exenta`,
`::test_a1b_atanh_esta_cubierta_y_cerca_del_uno_donde_el_nucleo_la_evalua`, `::test_a2` (control negativo del
mecanismo) y `::test_a2b_control_una_exencion_no_puede_tapar_una_trascendente`.

**Medido el 2026-12-22, y cierra la pregunta** (corrida `50958362084`, fragmento 5 de 10). De las **160**
evaluaciones de la huella sucesora, glibc 2.39 y glibc 2.43 difieren en **2**, y las **dos** son `atanh`:

| evaluación | glibc 2.39 (referencia) | glibc 2.43 (GitHub Actions) | distancia |
|---|---|---|---|
| `atanh(0.5)` | `0x1.193ea7aad030ap-1` | `0x1.193ea7aad030bp-1` | 1 ULP |
| `atanh(0.9999)` | `0x1.3ce8f5de1814cp+2` | `0x1.3ce8f5de1814dp+2` | 1 ULP |

Las **158** restantes —entre ellas las **144** de la huella anterior, es decir todo `exp`, `expm1`, `log`, `log1p`,
`log2`, `log10`, `sqrt` y `tanh`— son idénticas bit a bit. Así que la causa de las diferencias de `y` **queda
establecida**: es `math.atanh`, la única función de biblioteca de toda su cadena (§4g del diagnóstico controlado), y
la única que difiere entre las dos plataformas. Lo que **no** queda establecido es el factor de amplificación: de 1
ULP en `atanh` a 32 ULP en `y` hay una multiplicación por `reserve / hr_gain` y una resta de `existing_target`, y
cuál de las dos pesa más no se midió.

---

### TD-274 · El cluster desechable exigía ser root, así que las pruebas obligatorias de PostgreSQL no podían correr en CI — **CERRADA (2026-12-22)**
**Qué pasaba.** PostgreSQL se niega a correr como root. En este contenedor la corrida **sí** es root, así que el
ejecutor bajaba al usuario `postgres` con `su` y le daba el directorio del cluster con
`shutil.chown(..., "postgres", "postgres")`. En GitHub Actions la corrida **no** es root: no hay a quién bajar y el
`chown` lanza `PermissionError`. `TD-270` hizo que eso **fallara cerrado** en vez de matar al ejecutor, que era lo
urgente, pero dejó el fondo intacto: los cinco archivos de PostgreSQL seguían **sin correr nunca** fuera de este
contenedor.

**Medido** el 2026-12-22 en la corrida `50958362084`, sobre un candidato que ya llevaba la reparación de `TD-270`:
el informe se escribió —esa parte funcionó— y dijo `"estado": "NO_SE_PUDO_PREPARAR"` con su `PermissionError`, con
**14 omisiones por configuración** en un solo fragmento y con la compuerta de la integral en **7 de 10**, señalando
por su nombre `pruebas_obligatorias_de_postgresql`. Dicho de otro modo: la condición que el encargo declara
**obligatoria** no podía cumplirse en ningún entorno que no fuera esta máquina.

**Cómo se cerró.** Bajar a `postgres` y cambiar el dueño se hacen **sólo si la corrida es root**, que es cuando hacen
falta; si no lo es, el cluster corre como el usuario actual, que ya es dueño de lo que acaba de crear. No se afloja
ninguna garantía: una omisión por configuración sigue impidiendo el verde, y el estado `NO_SE_PUDO_PREPARAR` sigue
existiendo para los entornos donde de verdad no se pueda.

**Pruebas que la fijan.** `test_verificacion_executor.py::test_l1` (sin root no hay `su` ni `chown`, medido sobre la
forma de la orden), `::test_l2` (control positivo: con root la conducta de este contenedor no cambia y el cluster se
levanta) y `::test_l3` (lo decide el euid, no una variable de entorno).

**Confirmado en el entorno real (2026-12-22).** No quedó en simulación. En la corrida `50965394429` el cluster se
levantó en GitHub Actions —`LEVANTADO`, puerto 55433— y `test_the_image_bank_on_postgres.py` (4) y
`test_store_integrity_on_postgres.py` (5) pasaron **enteras allí por primera vez**. En la corrida de diez fragmentos
`50971605232`, el fragmento que antes fallaba con **6 omisiones por configuración** da ahora **225 pruebas, 0
fallas, 0 omisiones** y sube a **9 de 10** condiciones. La versión que levanta allí es PostgreSQL **18.7**, dos
mayores por encima de la **16.15** de este contenedor, y eso abre `TD-277`.

---

### TD-275 · La huella numérica mezclaba afirmaciones sobre ESTA máquina con propiedades de la huella — **CERRADA (2026-12-22)**
**Qué pasaba.** `test_numeric_reference.py` daba **4 fallas de 14** en GitHub Actions, y sólo una de las cuatro era
una afirmación que allí deba fallar:

- `test_c1` afirma que esta máquina **es** el entorno de referencia. Fuera de la referencia tiene que no cumplirse;
  el problema es que se leía como un defecto del código y quedaba roja **para siempre** en CI.
- `test_c3` comprobaba que el digesto **se deriva** de los valores —una propiedad de la huella, cierta en cualquier
  máquina— y de paso exigía que fuera igual al de la referencia. La segunda afirmación no es suya.
- `test_d4` comprobaba el **determinismo entre dos procesos** —también cierto en cualquier máquina— comparando
  contra el digesto de la referencia en vez de contra el del propio proceso.
- `test_c2`, el control que mueve un valor un ULP, exigía `cuantas_difieren == 1`: daba por supuesto que la base era
  cero. En GitHub Actions la base era **2** (las dos de `atanh`), así que el total era 3 y el control fallaba
  justamente donde más falta hacía.

**Cómo se cerró.** La afirmación sobre la máquina se separa de las propiedades de la huella. `test_c1` pasa por
`_solo_en_la_referencia()`, que fuera de la referencia **omite** con el motivo declarado
`MRS_NUMERIC_REFERENCE_ENVIRONMENT`, nombrando cuántas evaluaciones difieren y cuáles. Y ese token está en
`OMISION_POR_CONFIGURACION` del ejecutor, así que **la omisión sigue impidiendo el verde**, igual que una prueba de
PostgreSQL que no pudo correr: la garantía es la misma, lo que cambia es que deja de leerse como un defecto del
código. `test_c3` y `test_d4` comprueban lo suyo y nada más; `test_c2` mide el **delta** y no el total.

**Pruebas que la fijan.** `::test_c5` (fuera de la referencia se omite, y el motivo nombra qué evaluación difiere) y
`::test_c6`, que es lo que impide que esto sea una puerta de atrás: lee por AST el `OMISION_POR_CONFIGURACION` del
ejecutor y falla si alguien quita el token de allí.

**Y tres instancias más del mismo defecto, que la corrida de confirmación destapó el mismo día.** Reparar `TD-274`
hizo que el cluster se levantara en GitHub Actions, y entonces corrieron por primera vez allí pruebas que llevaban
meses corriendo sólo aquí. Cuatro fallaron, y **tres eran del mismo linaje que ésta**: una afirmación sobre **este
contenedor** escrita como si fuera universal.

| prueba | qué suponía | cómo se reparó |
|---|---|---|
| `test_numeric_reference::test_c5` | que mover `atanh(0.5)` un ULP lo haría **diferir**; en glibc 2.43 ya difiere, así que moverlo lo hacía **coincidir** y desaparecía de la lista | mueve `exp(-0.5)`, que las dos plataformas dan igual, y comprueba el **delta** |
| `test_verificacion_executor::test_j1` y `::test_j2` | que inyectar un fallo en `shutil.chown` llega al código; desde `TD-274` el `chown` sólo se llama **si la corrida es root** | fuerzan la rama de root, para que lo que miden sea igual en cualquier entorno |
| `test_verificacion_executor::test_l2` | que forzar la rama de root hace que el cluster **se levante**; en una máquina que no es root, `su postgres` falla | mide la **forma** de la orden siempre, y el estado sólo donde la corrida es root de verdad |
| `test_certification_readiness::test_d3` | que «las cuatro condiciones del repositorio» dependen del árbol; la cuarta es el **entorno de referencia** y depende de la máquina | se parte en dos: tres del árbol, que se exigen siempre, y la del entorno, que se omite por configuración |

La lección, por tercera vez en este ciclo: **una prueba que afirma algo sobre la máquina en la que corre tiene que
decirlo en su nombre y omitirse donde no aplique**, no fallar. Fallar mezcla «el código está roto» con «esta máquina
es otra», que es la distinción que todo este ciclo ha estado persiguiendo.

**Confirmado en el entorno real (2026-12-22, corrida `50971605232`).** El fragmento que llevaba
`test_numeric_reference.py` daba **4 fallas**; ahora da **1 omisión por configuración**, con el motivo
`MRS_NUMERIC_REFERENCE_ENVIRONMENT` y las dos evaluaciones que difieren nombradas, y la compuerta sigue contándola
como **no cumplida**. Es exactamente lo que se buscaba: la garantía intacta y el rojo que no era un defecto,
desaparecido.

---

### TD-277 · Una prueba de PostgreSQL pasa aquí y falla en GitHub Actions, y la causa no está establecida — **CERRADA (2026-12-22)**
**Qué pasa.** `test_phase0_submission_guard_on_postgres.py::test_an_order_written_after_an_answer_is_saved_with_it_and_runs_once`
—F0-12 sobre PostgreSQL: la orden escrita después de la respuesta se guarda con ella y se ejecuta una sola vez—
falla en GitHub Actions al reanudar la sesión:

```
assert [entry["status"] for entry in guard.log(again.session_state)] == ["processed"] * len(saved["submission_log"])
AssertionError: assert [] == ['processed', 'processed', 'processed']
```

El registro guardado tiene sus tres entradas; el **reanudado** llega vacío.

**Lo medido, y nada más.** Aquí, con el cluster desechable real (PostgreSQL **16.15**, Ubuntu 24.04), el archivo da
**10 pruebas, 0 fallas**. Allí, con el cluster que ahora también se levanta, da **1 falla de 10**. Es la **primera
vez** que este archivo corre en GitHub Actions: antes se omitía por configuración, así que la falla no es una
regresión de nada, es información nueva.

**El eje, medido (2026-12-22, corrida `50971605232`).** El informe del ejecutor decía `LEVANTADO`, el puerto y
cuántas bases, pero **no con qué versión**, así que ni siquiera se podía preguntar. Con `version` y `binarios` en el
informe, la comparación es ésta:

| | binarios | versión |
|---|---|---|
| este contenedor | `/usr/lib/postgresql/16/bin` | **16.15** (Ubuntu 16.15-0ubuntu0.24.04.1) |
| GitHub Actions | `/usr/lib/postgresql/18/bin` | **18.7** (Ubuntu 18.7-1.pgdg26.04+5) |

**Dos versiones mayores de diferencia.** Eso es un **eje identificado**, no una causa demostrada: que las dos
plataformas corran PostgreSQL 16 y 18 explica por qué una prueba de persistencia podría comportarse distinto, pero
no demuestra que ésa sea la razón de que el registro reanudado llegue vacío. Lo que cambia respecto a antes es que
ahora hay una hipótesis **comprobable** en lugar de un hueco.

**Lo que sigue sin saberse.** Si la pérdida ocurre al guardar, al leer o en el camino de la aplicación entre ambos;
y si la versión es la causa o sólo una diferencia más entre dos entornos que difieren en varias cosas. No se
reproduce aquí: este contenedor no tiene los binarios de la 18 y el registro de paquetes que los sirve no está en la
lista de hosts permitidos, así que **comprobarlo aquí exigiría una decisión sobre el entorno**, que no se toma sola.
La alternativa, más barata, es medir dónde se pierde el registro **allí**, que es donde falla.

**Dónde NO está, acotado leyendo el código (2026-12-22).** Dos cosas quedan descartadas o dimensionadas sin
necesidad de correr nada, y una de ellas era una hipótesis mía que la lectura refutó:

1. **La escritura no se pierde.** `_saved_session` lee **directamente del almacén** y encuentra sus tres entradas; es
   la sesión **reanudada**, que pasa por la aplicación, la que llega vacía. De modo que el dato está en PostgreSQL y
   lo que falla es el camino de vuelta.
2. **No es el orden de la lista de intentos, y eso era lo que yo sospechaba.** La pantalla elige con
   `next((a for a in own if a["status"] == "active"), None)` —el **primer** intento activo— sobre lo que devuelve
   `list_attempts`, y pensé que un `SELECT` sin orden podía devolver otro intento en otra versión del motor. Medido:
   `list_attempts` **sí** ordena, por `updated_at DESC, id`. La hipótesis no se sostiene y queda registrada como
   refutada en vez de borrada.

**Lo que la lectura sí encontró de paso, y es real aunque probablemente no sea esto:** `create_attempt` elige el
intento activo que ya existe con un `SELECT id FROM mrs_attempts WHERE user_id = ? AND status = 'active' AND
is_sandbox = 0` **sin `ORDER BY` ni `LIMIT`**, y toma `fetchone()`. Una consulta que debe elegir **una** fila y no
declara por cuál empieza es no determinista por definición, y dos versiones del motor pueden diferir legítimamente.
Sólo importa cuando una misma cuenta tiene **más de un** intento activo no-sandbox —precisamente la situación que
esa rama existe para evitar—, así que no se afirma que sea la causa de `TD-277`. Queda nombrada aquí porque es un
defecto de determinismo con o sin `TD-277`, y repararla toca la capa de persistencia: **decisión pendiente**.

**El paso siguiente, propuesto y no hecho:** medir **allí** en qué punto se pierde el registro —si el intento que la
pantalla reanuda es el mismo que el almacén guardó, y si su `payload` llega entero—, porque allí es donde falla. No
exige tocar la aplicación ni el entorno.

---

**CERRADA: la causa no era la aplicación ni la versión del motor. Era el verificador (2026-12-22).**

La sonda se escribió, se publicó y **no reprodujo el fallo**: en GitHub Actions, sobre `5d964a0`, el archivo entero
dio **10 pruebas, 0 fallas**, con el mismo PostgreSQL 18.7. Un fallo que no se reproduce en el mismo entorno no es
una diferencia de entorno, así que lo que cambiaba tenía que ser **otra cosa de la corrida**. Y lo era: en la corrida
que falló, el fragmento contenía **también** `test_verificacion_executor.py`.

**El mecanismo, reproducido aquí.** Los tres archivos juntos —`test_phase0_submission_guard_on_postgres.py`,
`test_verificacion_executor.py` y la sonda— dan en este contenedor:

```
psycopg.OperationalError: connection failed: connection to server at "127.0.0.1", port 55433 failed:
FATAL:  database "mrs_test_phase0_submission_guard_on_postgres" does not exist
```

La base **desaparece a mitad de corrida**. `test_verificacion_executor.py` corre el ejecutor **dentro** del
ejecutor, y la preparación del cluster del de dentro empieza por `parar()`, que hace `pg_ctl stop` y
`rmtree(PG_HOME)` sobre una ruta **fija del módulo** (`/var/tmp/mrs-pg-nivel3`, puerto `55433`). El de dentro
destruía el cluster del de fuera mientras los demás archivos de la misma corrida lo estaban usando. El detalle es
`TD-278`.

**Lo que explica, uno por uno:** por qué la escritura sí estaba en el almacén y la lectura posterior no encontraba
nada; por qué no se reproducía cuando el archivo corría solo; por qué pasaba aquí, donde yo los corría casi siempre
por separado; y por qué la comparación de versiones no llevaba a ninguna parte.

**Y lo que corrige de lo escrito más arriba.** La medición de PostgreSQL **16.15 contra 18.7** es correcta y se
conserva, pero **no es el eje de esto**: era una diferencia real entre dos entornos que no tenía nada que ver con la
causa. Llamarla «eje identificado» fue ir un paso más lejos de lo que los datos sostenían, aunque entonces dijera
expresamente que no era una causa demostrada. La hipótesis del orden de la lista, que ya quedó refutada, y ésta, que
quedó desmentida por una corrida que no reprodujo nada, son **las dos** del mismo tipo: explicaciones plausibles que
los datos no pedían.

**Medido tras la reparación:** los mismos tres archivos juntos dan **75 pruebas, 0 fallas**, con el cluster en
`/var/tmp/mrs-pg-3e7ac490f0` y el puerto 56297, propios de esa corrida.

**La sonda se conserva**, aunque ya no reproduzca nada: mide invariantes que tienen que seguir valiendo —el intento
reanudado es el guardado, el registro llega entero— y fue lo que, al **no** fallar, señaló dónde mirar.

---

### TD-278 · El cluster desechable tenía nombre global, y un ejecutor dentro de otro destruía el de fuera — **CERRADA (2026-12-22)**
**Qué pasaba.** `PG_HOME` y `PG_PORT` eran **constantes del módulo**: `/var/tmp/mrs-pg-nivel3` y `55433`. Toda
corrida del ejecutor usaba el mismo directorio y el mismo puerto. Y `postgres_desechable` empieza por `parar()`
—`pg_ctl stop` y `rmtree`— para limpiar restos de una corrida anterior, que es razonable cuando sólo hay una.

Pero `test_verificacion_executor.py` corre el ejecutor **dentro** del ejecutor, y además **en el mismo proceso**. Así
que la corrida de dentro borraba el cluster de la de fuera, con sus bases y todo, mientras los demás archivos de esa
corrida seguían conectados. El resultado no era un error del ejecutor: era una **prueba ajena en rojo**, con un
mensaje que apuntaba a la aplicación.

**Por qué importa más que los dos defectos anteriores de esta familia.** `TD-270` mataba al ejecutor —ruidoso y
evidente—. `TD-272` falseaba una medición de la propia fixture —acotado—. Éste **corrompe en silencio los resultados
de archivos que no tienen nada que ver**, y el rojo aparece lejos de la causa. Fue la causa de `TD-277`, que costó
dos hipótesis equivocadas y tres corridas de CI antes de que una corrida que **no** falló enseñara dónde mirar.

**Cómo se cerró.** La identidad del cluster pasa a ser **de la corrida**: `pg_home(salida)` y `pg_port(salida)` se
derivan de un resumen corto del directorio de salida, que es único por corrida, y el puerto se comprueba libre antes
de usarlo. El cluster **no vive dentro** del directorio de salida a propósito: el socket de dominio unix tiene un
límite de 107 caracteres y los directorios de salida de esta sesión ya pasan de cien, así que vive en un
`/var/tmp/mrs-pg-<resumen>` corto. Cada corrida borra sólo lo suyo. El informe dice ahora también `cluster`, la ruta,
que es lo que permitía verlo.

**Pruebas que la fijan.** `test_verificacion_executor.py::test_m1` (dos corridas, cada una su cluster y su puerto, y
al parar la de dentro **la base de la de fuera sigue ahí**), `::test_m2`, el control que da sentido a la anterior
—forzando el mismo directorio, la colisión **reaparece** y la base de la de fuera desaparece—, y `::test_m3` (la
derivación es estable, dos corridas difieren, y el socket cabe en el límite).

**Confirmado en GitHub Actions (2026-12-22, corrida `50994080932`).** No se quedó en la reproducción local. Dos
corridas de diez fragmentos **no** sirvieron para probarlo —el reparto por tiempos puso el ejecutor en un fragmento
sin ningún archivo de PostgreSQL, primero el 8 y después el 0—, así que se lanzó una corrida que los pone juntos a
propósito: `test_verificacion_executor.py` y los cuatro archivos que dependen de PostgreSQL, en **un solo
fragmento**, que es el escenario exacto que destruía la base.

Resultado: **84 pruebas, 0 fallas, 0 omisiones por configuración**, cluster `LEVANTADO`, **0 ocurrencias** de
«database does not exist», y **10 de 11** condiciones, el techo en CI. Los cinco archivos en verde, el ejecutor
incluido con sus 62 pruebas.

Con esto los **tres** defectos del verificador quedan confirmados donde aparecieron y no sólo donde se reprodujeron:
`TD-270` —todos los fragmentos escriben su informe—, `TD-274`/`TD-275` —PostgreSQL corre y la afirmación sobre la
máquina se omite— y `TD-278` —el cluster de dentro ya no se lleva por delante al de fuera—.

**Lo que queda abierto.** La consulta de `create_attempt` que elige el intento activo **sin `ORDER BY` ni `LIMIT`**
sigue ahí: la halló esta investigación y **no** era la causa, pero es un defecto de determinismo por su cuenta.
Repararla toca la capa de persistencia: **decisión pendiente**.

---

### TD-314 · La compuerta llamaba «interrupción» a un archivo que simplemente no declara pruebas — **CERRADA (2026-12-22)**
**Qué pasaba.** La condición `sin_interrupciones_ni_tiempos_de_espera` reunía, en una sola tupla, todos los códigos
de salida que no son «verde» ni «hubo fallas» —tiempo de espera, interrupción, error interno de pytest, mal uso—
**y también** el código 5, «ninguna prueba recogida». Medido el 2026-12-22 en el fragmento 1 de la corrida
`50971605232`: la condición la incumplía `test_gi_reader_guards.py`, que **no se interrumpió ni expiró**. Pytest
corrió entero y dijo, con razón, que ese archivo no declara ninguna prueba.

Es la misma distinción que `TD-202` tuvo que hacer **dentro** del ejecutor —una regresión real, un tiempo de espera y
un defecto son tres cosas—, y que esta compuerta, escrita después, no había heredado.

**Por qué no bastaba con sacarla de la tupla.** Un archivo sin pruebas puede ser legítimo —un generador, un módulo de
ayudas con prefijo `test_`— o puede ser un agujero: un archivo cuyas pruebas desaparecieron. Tratarlos igual en
cualquiera de los dos sentidos es falso. Y el repositorio tiene **tres** de los legítimos
(`test_case_trajectories.py`, `test_reasoning_evidence.py`, `test_gi_reader_guards.py`), así que dejarlo como
bloqueo habría impedido que la compuerta llegara nunca a cumplirlas todas.

**Cómo se cerró.** El código 5 pasa a su **propia** condición, `sin_archivos_cuyas_pruebas_faltan`, y la diferencia
entre legítimo y agujero **se deriva del manifiesto**, no de una lista: si el manifiesto esperaba **cero** pruebas de
ese archivo, lo que pytest dice coincide con lo que el candidato declara; si esperaba alguna, falta. La compuerta
pasa de **diez** condiciones a **once**.

**Pruebas que la fijan.** `test_certification_readiness.py::test_f1` (archivo sin pruebas coherente con el
manifiesto: no bloquea, y tampoco cuenta como interrupción), `::test_f2`, el control en el otro sentido (si el
manifiesto esperaba alguna, **sí** bloquea), `::test_f3` (separar las dos no afloja la primera: un tiempo de espera
sigue rompiendo la suya) y `::test_f4`, que comprueba por lectura del código que la distinción **no** se hace con una
lista de archivos permitidos.


**Lo que esta entrada no hace.** No relaja la prueba, no la salta y no la marca inestable. Una falla de persistencia
al reanudar una sesión es exactamente lo que esa prueba existe para detectar, y mientras no se explique, la corrida
de GitHub Actions **no es satisfactoria**.

**Prueba que fija la medición nueva.** `test_verificacion_executor.py::test_l4` (el informe dice con qué versión de
PostgreSQL se levantó y desde qué binarios).

---

### TD-276 · La comprobación de identificadores duplicados era ciega a 127 filas de 819 — **CERRADA (2026-12-22)**
**Qué pasaba.** Después de cada merge comprobaba a mano que ningún identificador del Decision File estuviera
repetido, con una expresión regular escrita en el momento. El patrón toleraba acentos graves pero **no la negrita**,
y el Decision File escribe muchas filas como `| **FD-ADAPT-01** |`. Así que contaba **692** filas donde había
**819**: no veía **127**, casi una de cada seis.

**Lo que el defecto costó y lo que no.** El veredicto era correcto —no hay ningún identificador repetido, ni antes
ni ahora, comprobado ya con el patrón entero— pero la cifra que lo acompañaba era falsa, y la informé como
evidencia. Una comprobación que no ve lo que dice ver no protege nada: si la colisión hubiera caído en una fila en
negrita, habría pasado inadvertida y una decisión docente habría quedado tapada por otra.

**Cómo se cerró.** Deja de ser una expresión regular de ocasión y pasa a ser una capa con pruebas:
`test_decision_file_ids_analysis.py` (sólo lectura) y `test_decision_file_ids.py` (15 pruebas). El patrón mete los
adornos en una clase de caracteres, de modo que ningún orden entre `**` y los acentos graves se queda fuera, y hay
una prueba parametrizada con las **seis** formas que el archivo puede llevar, más el control de que la negrita existe
**de verdad** en el archivo real —si no, el caso sería hipotético—, más el control de que una mención en la prosa de
otra fila no cuenta como fila, más los dos controles negativos: un `FD-*` repetido y un `TD-*` repetido se detectan.

**Medido hoy, con el patrón entero:** Decision File **819 filas, 819 distintas, 0 repetidas**, 49 prefijos; registro
de deuda **111 entradas, 111 distintas, 0 repetidas**, la mayor `TD-284`. Y la mezcla de niveles de encabezado del
registro (70 con `##`, 41 con `###`) se **informa y no se corrige**: es forma, no identidad.

### TD-192 · El revisor de salida marcaba el nombre de una prueba como una credencial — **CERRADA (2026-12-21)**
**Qué pasaba.** El paso «Revisar que los resultados no expongan credenciales ni datos personales» falló en cuatro de
los diez fragmentos de la certificación de `281098f` con tres hallazgos, y los tres eran IDENTIFICADORES de prueba del
manifiesto —de pruebas que verifican precisamente el manejo de credenciales—. El paso falla el trabajo y el trabajo
hace que la conciliación informe la certificación como incompleta: **una certificación en verde quedaba informada como
fallida por el nombre de tres pruebas**. El propio docstring del revisor ya decía que eso no era un hallazgo.
**Cómo se cerró.** Los dominios que la RFC 2606 reserva para ejemplos no son datos personales, y una coincidencia
dentro de un identificador de prueba no es una filtración. La exención es acotada —sólo los dos patrones heurísticos y
sólo la palabra, nunca la línea— y 28 pruebas nuevas la fijan en las dos direcciones.
**Pruebas que la fijan.** `test_revisar_salida.py` (28).

### TD-193 · Dos guardas de aislamiento confundían una mención con una lectura — **CERRADA (2026-12-21)**
**Qué pasaba.** `test_r13_nothing_authoritative_reads_the_shadow_result` y
`test_h20_h23_no_authoritative_surface_reads_the_shadow_and_the_pilot_keeps_it_off` buscaban la subcadena
`runtime_shadow` en los módulos raíz, y `corrections_registry.py` la contiene porque una corrección **nombra** el
módulo que corrigió. No era una brecha de aislamiento —el registro no importa nada—, pero dejaba dos pruebas en rojo
sobre el candidato publicado. Tres líneas de desarrollo la encontraron por separado.
**Cómo se cerró.** `_reaches_the_layer` decide por el AST y cuenta tres vías, las tres un import; la fuente que no se
puede parsear cuenta como alcance (falla cerrado). La regla vive en un solo sitio y la segunda guarda la importa.
**Pruebas que la fijan.** `test_runtime_shadow_plumbing.py::test_nc_r13`, en las dos direcciones.

### TD-194 · Los tres módulos de lectura de la Enmienda 5 están fuera de `LAYER_SOURCES` — **ABIERTA (2026-12-21)**
**Qué pasa.** `runtime_arrival_state.py`, `runtime_arrival_snapshot.py` y `runtime_compensatory_phenotype.py` no están
en `runtime_shadow.LAYER_SOURCES`, así que el digesto de la capa que llevan los artefactos publicados **no los cubre**.
**Por qué no es grave hoy.** Ningún ejecutable los lee. El día que una autoridad lea uno, el artefacto no lo fijaría.
**Qué lo cerraría.** Declararlos en la capa, lo que mueve el digesto de la capa y pide regenerar los artefactos que lo
llevan: por eso no se hizo dentro de un ciclo de certificación abierto.
**Origen.** Medido por la línea de integración progresiva (lo nombró `TD-191`, que ya estaba en uso en la base).

### TD-195 · El residuo de la compuerta curricular, que exige un registro sucesor (2026-12-21)

**Qué queda abierto.** `curricular_view.interpret` rechaza **sólo** un `may_read_evidence: False` explícito. Un
marco construido a mano con un `source` que nombra un documento y no lo verifica, **y** leído llamando a esa
función directamente, sigue bajo esa regla vieja y lee una traza real.

**Por qué no se cerró ahí.** Los bytes de `curricular_view.py` están dentro de la huella del registro publicado del
ejemplo (`clinical_trace_example.generating_code`). Medido: con la comprobación dentro, el `record_digest` del
ejemplo pasa de `c7a69e65a28727f169674c1413f1c15d867c224be504df3fbb3384eb5bfab0db` a
`e5e2e43f8523af60e22aa547edb5923808ca9da48ce9cd195cc573e15f6ab09a`. Un registro sellado no se reescribe
(FD-RECORD-01): cerrarlo ahí exige un **registro sucesor** del ejemplo, que es una decisión docente y
arquitectónica, no una reparación.

**Qué mitiga el riesgo hoy.** La compuerta `curricular_sources.may_read_evidence` / `read`, por la que pasa toda
ruta de esta capa que toca un encuentro real, incluido `clinical_trace_store.interpret`, que levanta la negativa
antes de abrir la transacción que escribiría la fila. **Ninguna ruta del repositorio** toma la ruta residual, y
`test_curricular_provisional_refusal.py::test_n7` la mide en vez de declararla, con el control negativo de que la
compuerta sí la rechaza.

**Lo que haría falta para cerrarla:** una decisión sobre generar el sucesor del ejemplo, y entonces mover la
comprobación a la capa de lectura. No es urgente y no se resuelve ensanchando nada.

### TD-196 · Los dos vocabularios de oportunidad no se tocan (2026-12-21)

**Medido.** Ningún caso del banco declara una oportunidad para ninguna de las once competencias de decisión. El
banco (31 casos) declara bajo sus propios códigos de objetivo —`C1`, `C3`, `C4`, `C14`, `F1`, `TD1`— y las
competencias del programa son los ids de reto del currículo (`R1-03` … `R3-01`); la intersección es **vacía**
(`case_specification.coverage(...)["declared_opportunities"]`,
`test_case_specification_coverage.py::test_v3`).

**Consecuencia medida.** Como sólo una oportunidad **declarada** es lo que lee
`observation_opportunities.resolve`, ninguna de las 132 combinaciones competencia × contexto se satisface con lo
que ya existe: las 132 necesitan un caso que nadie ha escrito.

**Lo que NO es.** Un defecto de ningún caso. Un caso que no declara nada para una competencia de decisión puede ser
un caso excelente para otra cosa. Y no se repara con código: declarar una oportunidad es una **decisión docente,
caso por caso**, y ninguna línea la toma por su cuenta. Lo que queda escrito es la evidencia para tomarla.

### Numeración de este ciclo

Esta entrada tomó `TD-195` y `TD-196`, y las filas `FD-CURR-01` a `FD-CURR-06`, dejando un hueco tras `TD-191`
porque tres ramas hermanas avanzaban en paralelo sobre los mismos registros. Si el merge encuentra otro uso de
esos números, hay que renumerar **esta** entrada, no la otra.

### TD-198 · La mitad del tiempo de la reevaluación la lee el encuentro, no el residente (2026-12-21)

**Medido.** `reassessment.timing` del Management Trace es la lectura que el **encuentro** hace de las palabras de
tiempo de la orden (`time_semantics`), no lo que dijo el residente, que vive en `reassessment.resident`. El léxico
curricular liga los dos a la vez (`curricular_behaviors.BEHAVIOR_LEXICON`, la entrada de la reevaluación), así que
una declaración de oportunidad construida desde esas ligaduras nombra `reassessment.timing` como evidencia
esperada. Sobre los seis candidatos de `test_competency_case_candidates.py`, dos de esas rutas quedan **vacías**
con el lector congelado: el lector no convierte en palabra de tiempo ni un **intervalo recurrente** («cada treinta
minutos durante seis horas», `CC-R1-06-HYPOGLYCEMIA`) ni una **condición** («si la frecuencia vuelve a bajar de
40», `CC-R3-01-BRADYCARDIA`). Medido en
`test_phase3_competency_cases.py::test_k5b_every_declared_path_that_carries_nothing_is_measured_and_its_reason_is_named`.

**Consecuencia.** El comportamiento igualmente se lee **observado**, porque la mitad del residente sí está —que es
exactamente por qué las dos mitades son campos separados—, de modo que esto **no** pierde evidencia de conducta.
Lo que sí hace es que una declaración pueda nombrar una evidencia esperada que el registro no lleva, por una razón
que no tiene nada que ver con lo que hizo la persona.

**Por qué no se cerró.** Ampliar lo que el lector reconoce como palabra de tiempo es tocar el lector, cuyo
congelamiento se levantó dos veces y cuyo estado aceptado es su **segundo sucesor**: exige una **sucesión nueva** y
una decisión docente (`reader_succession.py`, `docs/PHASE3_ORDER_SAFETY_HARDENING.md`). Esta línea no la toma.

**Lo que haría falta para cerrarla:** una decisión docente sobre si un intervalo recurrente y una condición de
escalada son palabras de tiempo del encuentro; y, si lo son, una sucesión declarada del lector. Alternativa sin
tocar el lector: que la evidencia esperada de una declaración distinga la mitad del residente de la del encuentro,
que es una decisión del léxico y también docente.

### Numeración de este ciclo

Esta entrada tomó `TD-198` y las filas `FD-CURR-07` a `FD-CURR-13`, continuando la línea curricular de `TD-195` y
`TD-196`. Varias ramas hermanas avanzaban en paralelo sobre los mismos registros: si el merge encuentra otro uso de
esos números, hay que renumerar **esta** entrada, no la otra.


## TD-200 · El módulo de enfermedad del asma es inerte en el núcleo común
*(Renumerada de TD-198 el 2026-12-21 al integrar: la línea curricular ya había publicado TD-198 para las
palabras de tiempo de la reevaluación. Se renumera ÉSTA, que llegó después, como dice su propia entrada.)*

**Qué se midió** (2026-12-21, `test_mechanism_matrix.py::test_d3`, rama `phase-3-mechanism-matrix`). Retirando
`disease_module:p3-asthma-obstruction` —el único escritor de la familia— de la corrida certificada, con la misma
llegada y el mismo perfil, la trayectoria **observable** y los **índices internos** quedan idénticos bit a bit, en los
**dos** casos certificados (`asthma_49m`, `asthma_24f`). Lo único que cambia es la coordenada que escribe,
`aux.mechanics_efficiency`. Y en la corrida completa de 60 minutos de `asthma_49m`, con todos sus escritores, el
**único** valor derivado que se mueve es el lactato (2,6 → 1,968), porque el exceso de la llegada se aclara.

**Por qué, medido.** Su cadena es mecánica → `W` → PaCO₂. La PaCO₂ se calcula cada minuto, pero `DerivedReading` no
tiene campo para ella y su único lector en el núcleo es el enlace hipoventilación → oxigenación, cuya compuerta
maestra `respiratory_quotient` vale `None` en los **seis** perfiles comprometidos, igual que la fracción de
transmisión que lo escala. **Son dos campos, no uno**, lo que corrige el coste que `docs/PHASE3_FAMILY_CONSOLIDATION.md`
§5.4 atribuía a la fracción sola.

**Control.** La misma ablación en el opioide —la otra familia que escribe una sola coordenada auxiliar— **sí** mueve la
trayectoria observable. No es un defecto de la medida.

**Lo que NO es.** No es un defecto del asma ni de su migración: puede ser correcto que una familia observe sin
transmitir. Qué hacer es la decisión `MECH-D2` de `docs/PHASE3_MECHANISM_MATRIX.md` §7, y **ninguna línea la toma**.

## TD-199 · Dos familias ejercen una vía común que ninguna orden suya puede mover

**Qué se midió** (2026-12-21, `test_mechanism_matrix.py::test_e4`). Cruzando la columna de ejercicio con la de
intervención, sobre los contribuidores que los adaptadores **registrados construyen de verdad**:

- el **asma** ejerce `aux.mechanics_efficiency ← respiratory_mechanics` y ninguna de las siete clases de orden que su
  adaptador nombra la mueve (`bronchodilator`, `continuous_bronchodilator`, `steroid`, `bag_mask`, `niv`,
  `intubation` son huecos declarados de su propio adaptador);
- el **edema pulmonar** ejerce `G ← lung_water_gas_exchange` y `L ← lung_water_clearance`, y ninguna de las suyas las
  mueve (`diuretic`, `nitroglycerin`, `nitroglycerin_bolus`, `niv`, `bag_mask`, `intubation`, igual).

Y la lectura inversa, de la misma medición: **la reperfusión del ACS es la única orden de las seis familias que mueve
una vía del agua pulmonar**, y la mueve justo en la familia donde esa agua no alcanza nada (`TD-190` y
`docs/PHASE3_MECHANISM_MATRIX.md` §3.1).

**Lo que NO es.** No es fisiología que falte del todo: el edema tiene su `DecongestiveTreatment` certificado y una
región de desarrollo con tres testigos, **ninguno elegido**, y el adaptador registrado se construye sin tasa de
descongestión a propósito. En el asma el hueco es distinto: no hay escritor de la obstrucción al que una orden pueda
llegar. Qué hacer es la decisión `MECH-D4`, y **no se toma**.

### Numeración de este ciclo

Esta entrada se propuso con `TD-198` y `TD-199`. El merge encontró que la línea curricular ya usaba `TD-198`, así que
la entrada del asma se renumeró a **`TD-200`** y ésta conservó `TD-199`, según la regla que la propia entrada fijó:
renumerar la de este ciclo y no la otra. Las filas `FD-MECH-01` a `FD-MECH-06` quedaron registradas en el Decision
File el 2026-12-21.


## TD-210 · La declaración de un documento no distingue una portada de una página web

**Qué se midió** (2026-12-21, `test_curricular_internal_medicine.py::test_a4`, rama
`phase-3-internal-medicine-2`). `curricular_program.declare_document` sólo exige que `version` sea una cadena no
vacía. «implementación 1 de julio de 2021», copiado de la página pública de ACGME, lo es; y la política del Royal
College dice que el **código de versión y la fecha están en la portada**, mientras que la edición internacional de
ACGME lleva otra fecha (segunda revisión de marzo de 2023). El validador no puede ver ninguna de las dos trampas:
para él, una versión leída del documento y una copiada de la web son la misma cadena.

Es la **misma clase** de defecto que halló `FD-CURR-02` —un campo no vacío pasando por completo— y lo único que hoy
separa las dos cosas son `verified_by` y `verified_on`, que sí se exigen y que nadie puede firmar sin tener el
documento delante.

**Qué se hizo.** Nada en el validador. La condición «la portada fue leída» se mide sobre un campo **declarado**
(`test_curricular_internal_medicine_analysis.candidates()[...]["version_from_the_cover_page"]`, hoy `None` en los cinco
candidatos), de modo que la medición no finge que el validador la comprueba.

**Lo que haría falta para cerrarla:** o bien que `declare_document` exija decir **de dónde** se leyó la versión —un
campo más, que es un cambio de contrato de las ocho `DOCUMENT_FIELDS` y afecta a los tres documentos de Urgencia ya
declarados—, o bien aceptar que la firma y la fecha son la única garantía y dejarlo declarado. Es una decisión
docente y de contrato, y **no se toma**.


## TD-211 · La tabla de mapeo publicada de Interna nombra 7 campos del registro y el léxico vincula 11

**Qué se midió** (2026-12-21, `test_curricular_internal_medicine.py::test_b4`). La propuesta de mapeo al revés de
`FD-IM-02` (`docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md` §3) parte de lo que el simulador sabe registrar y deja la
columna de competencia vacía para la revisión humana. Esa columna de la izquierda nombra **7** campos; el léxico
compartido (`curricular_behaviors.BEHAVIOR_LEXICON`) vincula **11**. Faltan en la tabla:

- `reasoning.rationale` — la justificación del propio residente, registrada en cada decisión y mostrada en la
  pantalla como «Rationale»;
- `reasoning.preservation_goal` — la restricción que el residente declara aparte de la mejoría que busca;
- `available_information.visible_at_the_decision` — contexto, nunca conducta;
- `observed.events` — contexto, nunca conducta.

**Tres** de las cuatro entraron al léxico el 2026-12-21 con el cierre de huecos de Urgencia, **después** de
escribirse la tabla: antes de ese cambio el léxico nombraba 8 campos (comprobado sobre el commit anterior de
`curricular_behaviors.py`). La cuarta, `observed.events`, ya estaba y la tabla la omitió igual.

**Consecuencia.** Rellenar la tabla tal como está publicada **declararía de menos** lo que el simulador ya sabe
registrar: dos campos de conducta del residente quedarían sin competencia enfrente aunque el registro los lleve.

**Qué se hizo.** La tabla **no se tocó**. La diferencia se mide (`test_curricular_internal_medicine_analysis.slot_delta`) y una
prueba comprueba, además, que las columnas de competencia siguen vacías mientras el documento no esté verificado: si
alguien las rellena antes, la prueba falla.

**Lo que haría falta para cerrarla:** una decisión docente —`IM2-D3`— sobre si la tabla se amplía a los once campos
antes de la revisión humana o se rellena como está y se amplía después.


## TD-212 · El roadmap integral dice 8 huecos de Urgencia en una sección y 4 en otra

**Qué se midió** (2026-12-21, `test_curricular_internal_medicine.py::test_c5`). `docs/ROADMAP_INTEGRAL.md` §3.1 pide
«afinar la vinculación de los **8** comportamientos de Urgencia que ningún campo del registro alcanza» y su §4 dice
«los **4** huecos que quedan en Urgencia». Medido sobre la rama: **11** competencias, **33** comportamientos, **29**
vinculados y **4** huecos. El número de §3.1 es el anterior al cierre de huecos del 2026-12-21.

**Qué se hizo.** Se **señala y no se reescribe**, como pide el propio `CLAUDE.md` ante dos afirmaciones que se
contradicen: la corrección es de una línea y pertenece a quien mantenga el roadmap, y varias ramas hermanas lo
estaban editando en paralelo. El número vivo queda fijado por una prueba, de modo que si vuelve a cambiar se verá.

**Lo que haría falta para cerrarla:** actualizar §3.1 de `docs/ROADMAP_INTEGRAL.md` a 4, o decir por qué esos 8 no
son los mismos 4.

### Numeración de este ciclo

Estas tres entradas tomaron `TD-210` a `TD-212` y las filas `FD-IM2-01` a `FD-IM2-09`, dejando libre el tramo
`TD-203` a `TD-209` que otras ramas hermanas pudieran estar usando. Si el merge encuentra otro uso de esos números,
hay que renumerar **estas** entradas, no las otras.
---

### TD-204 · `reassessment.timing` sólo se llena junto con una orden que el lector no reconoce — **ABIERTA (2026-12-22)**

> **Numeración.** Esta entrada y las tres siguientes se propusieron como `TD-203` a `TD-206` desde la línea
> de la cadena de extremo a extremo. El merge del 2026-12-22 encontró `TD-203` ya en uso por la reparación del
> ocultamiento del registro de parámetros, así que se renumeraron **éstas** y no la otra, según la regla que
> fijó `TD-199`: renumera la del ciclo que llega, no la que ya estaba. `TD-208` y `TD-209` quedan libres.

**Refina `TD-198`** (FD-CURR-12), que registró que ese campo es la lectura que hace el **encuentro** de las palabras
de tiempo y que se queda vacío. Medido ahora sobre el motor real, el mecanismo es más preciso y peor.

El campo lleva las **notas de la capa de semántica del tiempo** (`time_semantics`), y esa capa sólo anota cuando ha
tenido que intervenir. Las dos mediciones, sobre `pulmonary_edema_58m` con la semilla fija
(`test_competency_e2e_chain.timing_evidence_probe`):

| Texto del residente | Nota de la capa | `reassessment.timing` | Minutos que avanzó | Limitaciones del paso |
|---|---|---|---|---|
| «Reassess in 20 minutes.» | ninguna | **vacío** (`UNKNOWN`) | **20** | ninguna |
| «Recheck the vital signs in 20 minutes.» | `{"rule": "vital_signs", "minutes": 20}` | **lleno** (`OBSERVED`) | 20 | **`unrecognized_order`** |

Es decir: **el único de los dos textos que llena el campo es el que el lector congelado no reconoce como orden**, y
por eso el mismo paso queda marcado como un lugar donde decidió el simulador. La reevaluación bien formada —la que
el lector sí entiende y el reloj respeta exactamente— no deja nada en ese campo.

**Consecuencia.** Una declaración de oportunidad que nombre `reassessment.timing` como su evidencia esperada puede
quedarse sin ella por una razón que no tiene nada que ver con la conducta. La otra mitad del comportamiento
(`reassessment.resident`, las palabras del residente) sí está, por lo que el comportamiento igualmente se lee
`OBSERVED`; eso es exactamente por qué las dos mitades son campos separados. La evidencia de que el encuentro
**respetó** el tiempo está en `decision_minute`, `response_minute` y `advance_minutes`, que el léxico no lee.

**Lo que NO se hizo.** Tocar el lector: está congelado y su estado aceptado es su **segundo sucesor**
(`reader_succession.py`). Ampliar lo que reconoce exige una sucesión nueva y una decisión docente. Tampoco se añadió
`advance_minutes` al léxico: eso cambiaría qué cuenta como evidencia de un comportamiento, que es decisión docente.

---

### TD-205 · Los textos en español de la retroalimentación formativa no están aprobados — **ABIERTA (2026-12-22)**

`test_competency_e2e_chain.SAYS`, `HEADER`, `CLOSING` y `NOT_OFFERED` son textos en español escritos en el módulo de
desarrollo, **no** en el catálogo revisado (`screen_language`) y **no** aprobados por docentes. Hoy no llegan a
ninguna pantalla —ningún módulo de la aplicación importa ese archivo, y una prueba lo mide sobre el repositorio
entero—, así que la deuda no es un defecto en producción: es lo que haría falta **antes** de que cualquiera de esas
frases se le muestre a una persona.

**Qué haría falta.** Que rija TD-46 y lo aprobado por docentes: las frases pasan por el catálogo revisado, con su
traducción, y una decisión docente aprueba el texto. Y, por separado, la aprobación del marco: `offer=True` ya falla
cerrado mientras `curricular_registry.may_be_read_formatively` sea `False`.

---

### TD-206 · El eslabón fisiológico no se ha medido contra el núcleo común — **ABIERTA (2026-12-22)**

Toda la fisiología de los dos conjuntos de `docs/PHASE3_COMPETENCY_E2E_CHAIN.md` la produce el **motor de familias
heredado**, que es la única autoridad en tiempo de ejecución. Medido y no supuesto: con la configuración de
desarrollo publicada, **9 de las 10** condiciones de la compuerta de la autoridad viva de presión de GI se cumplen
para `gi_bleed_57m` y falla **una sola**, `phase2_digest`, con la razón que la compuerta misma da — *«the live common
core PHASE2_AMENDMENT_5 is not a certified member of the core lineage: CANDIDATE»*.

Es la conducta que el charter describe (la compuerta de linaje exige un miembro **certificado**) y el estado
declarado de una enmienda bajo certificación, no un defecto. La deuda es la **medición que falta**: volver a correr
`E2E-R2-01-GI-BLEED` cuando el linaje vuelva a estar certificado, para ver si la respuesta del eslabón 5 cambia
cuando la produce el núcleo común en lugar del motor heredado. La cadena ya está escrita para eso: `authority_gate`
mide la compuerta sin abrirla y sin dejar ninguna bandera puesta en el proceso.

---

### TD-207 · La cadena se mide en dos configuraciones de la oportunidad porque ningún caso del banco declara una — **ABIERTA (2026-12-22)**

El encuentro que la cadena juega es de un caso **real** del banco; la declaración que abre la compuerta de la
oportunidad es la del **candidato**. No se forzó lo contrario a propósito: `observation_opportunities` lee la
declaración congelada con el encuentro, y el repositorio **rechaza** registrar la de un candidato bajo el id de un
caso que ya existe (`test_competency_case_candidates._registered`: «un candidato nunca ensombrece uno»).

Por eso la cadena mide las dos configuraciones y deja la diferencia a la vista: con la declaración la oportunidad
abre (`yes` · `declared` · elegible) y sin ella no (`not_reviewed` · `transition_fallback` · no elegible), **sin que
cambie ni una línea de código ni un minuto del encuentro**. Lo único que falta entre una y otra es la firma docente
de FD-CURR-10.

**Qué cerraría esta deuda.** Que una decisión docente declare la oportunidad para un caso del banco, caso por caso.
Entonces la cadena se mediría sobre **un solo artefacto** en vez de sobre dos configuraciones. Esta línea no toma
esa decisión y no la simula: la única firma que aparece dice en sus propias palabras que no es una revisión.

### Numeración de este ciclo

Estas cuatro entradas se propusieron con `TD-204` a `TD-207`, tomadas después de `TD-202`, el último usado en la
cabeza publicada de `phase-2-amendment-5-common-mechanisms` (`f0519b0`). Si el merge encuentra una colisión,
**se renumera ésta** y no la otra, según la regla que fijó `TD-199`. Las filas `FD-E2E-01` a `FD-E2E-13` quedan
propuestas en el Decision File.
## TD-215 · La §6.4 de la matriz describe la carga ácida dentro de la cadena de la deuda, y no cuelga de ella — **CERRADA (2026-12-22)**

*(Cerrada el 2026-12-22 por `FD-COORD-11`: el archivo quedó en la misma rama, así que la corrección se hizo **dentro del documento**, fechada y visible, sin borrar lo que decía. `docs/PHASE3_MECHANISM_MATRIX.md` §6.4 conserva su párrafo y lleva debajo la corrección con la medición, y la atribución de la garantía pasa a la regla de reemplazo de `derived.derive`, ahora documentada y verificada en `docs/PHASE3_SINGLE_SOURCE_RULES.md`. La compuerta de la §6.4 **no** se modificó.)*

**Qué se midió** (2026-12-22, `test_shared_coordinates.py::test_c2` y `::test_f3`, rama
`phase-3-shared-coordinates`). Moviendo **sólo** el débito `D` de un estado real y volviendo a integrar el mismo
minuto, en las diez corridas certificadas:

- el lactato se mueve en las **seis** familias;
- la carga ácida metabólica (`aux.metabolic_acid_burden ← acid_base`) no se mueve en **ninguna**.

La razón está en el núcleo y es estructural: `integration._oxygen_debt` y `integration._acid_burden` llaman **los dos**
a `derived.effective_oxygen_deficit` con la demanda y la entrega del mismo minuto. La carga ácida no es una
consecuencia de `D`: es un **segundo lector directo** de la coordenada compartida `demanda / entrega`.

`docs/PHASE3_MECHANISM_MATRIX.md` §6.4 describe el camino como «la **cadena de la deuda** (L4 → `D` → lactato / carga
ácida / FR / FC)». Ese eslabón es inexacto.

**Lo que NO es.** No invalida el veredicto publicado de esa compuerta: sigue habiendo una sola fuente de verdad por
coordenada, y lo demuestra la compuerta general (`FD-COORD-01`, 0 de 182 rutas con dos fuentes). Lo que cambia es
**quién lo garantiza**: no la compuerta, que da `paths = 1` igual en las dos cuentas metabólicas, sino la regla de
reemplazo de `derived.derive` que fija `FD-COORD-04`.

**Por qué queda como deuda y no reparada aquí.** El registro de la matriz es la medición del 2026-12-21 y no se
reescribe; corregir la §6.4 en su propio texto, o hacer que su compuerta mire la regla de reemplazo, toca
`test_mechanism_matrix_analysis.py`, que pertenece a una línea en curso. Lo que esta línea hace es **nombrarlo** y
dejar la regla fijada por una prueba, que es lo que faltaba.

## TD-216 · Dos de las tres coordenadas con dos escritores no se pueden separar con esta sonda

**Qué se midió** (2026-12-22, `test_shared_coordinates.py::test_d5`). Tres coordenadas tienen hoy **dos** escritores
dentro de una misma corrida certificada, y la compuerta general no condena a ninguna:

| coordenada | escritores | a qué cantidad responde cada uno |
|---|---|---|
| `acs` / `L` | `acs-congestion` · `lung_water_clearance` | **`P`** · **`L`** — discriminada por diferencia medida |
| `pulmonary_edema` / `L` | `edema-congestion` · `lung_water_clearance` | ninguna perturbable · `L` |
| `gi_bleed` / `V` | `gi_haemorrhage` · `plasma_refill` | ninguna perturbable · ninguna perturbable |

En ACS la discriminación es una **medición**: los dos escritores de `L` llevan cantidades distintas, un término de
generación desde la precarga y uno de aclaramiento desde la propia `L`. En las otras dos la compuerta dice «no hay
ninguna cantidad que mueva a los dos» y eso es verdad, pero **no demuestra** que lleven cantidades distintas: ninguno
de esos escritores responde a cantidad perturbable alguna, porque la hemorragia escribe por su propio calendario y el
relleno de plasma por el libro de la sangre, al que la sonda no llega sin romper la identidad `V = κ·C + outside_v`.

**Qué costaría cerrarlo.** Una sonda que perturbe el **libro de la sangre** de forma coherente (los campos de
`BloodState`, no `V` ni `Hb`) y una que adelante o atrase el calendario del módulo de enfermedad. Las dos son
mediciones nuevas y ninguna toca el núcleo; no se hicieron aquí porque el encargo pedía la compuerta general y sus
controles, y el control publicado de ACS ya demuestra que la compuerta discrimina.

**Lo que NO es.** No es una doble cuenta encontrada ni descartada: es una pareja que esta medición **no separa**.

## TD-217 · Seis páginas de la Fase 3 pagan la medición entera antes de saltarse

**Qué se midió** (2026-12-22, sobre esta misma rama). `test_lineage_gate` publica el portón en dos alcances —uno de
función y uno de **módulo**— precisamente porque una fixture de módulo se prepara **antes** que una autouse de
función. Seis páginas con fixtures de módulo importan sólo el de función:

`test_mechanism_matrix.py`, `test_phase3_cerebral_shadow.py`, `test_phase3_extraction_reserve.py`,
`test_phase3_management_trace.py`, `test_phase3_management_trace_page.py`, `test_phase3_prior_state_reach.py`.

Resultado: **sin** la vista previa se saltan igual, pero **después** de pagar la medición entera. Medido en
`test_mechanism_matrix.py`: **15,17 s para saltar 37 pruebas**. Y medido sobre esta página antes de repararla:
**38,0 s para saltar 33**, frente a **1,5 s** importando además `lineage_gate_module`.

**Lo que NO es.** No es un fallo de corrección: las pruebas se saltan cuando deben y pasan cuando deben. Es coste
puro en la corrida sin vista previa, que es la que corre toda la suite.

**Por qué queda sin reparar.** La reparación es una línea por archivo —añadir `lineage_gate_module` al import— pero
tres de los seis archivos pertenecen a líneas en curso sobre la misma máquina, y tocarlos ahora colisionaría en el
merge. Esta página ya la lleva reparada, y la entrada deja el inventario hecho.

### Numeración de este ciclo

Estas entradas tomaron `TD-215`, `TD-216` y `TD-217`, por encargo expreso, dejando libre el tramo `TD-203` a `TD-214`
para las líneas hermanas que avanzaban en paralelo sobre los mismos registros. Si el merge encuentra otro uso de esos
números, hay que renumerar **estas** entradas, no las otras. Las filas `FD-COORD-01` a `FD-COORD-10` quedaron
registradas en el Decision File el 2026-12-22.


## TD-220 · La identidad de la regla de la FR no distingue reemplazo de máximo en 48 de 366 minutos

**Qué se midió** (2026-12-22, `test_coord_d1.py::test_c3`, rama `phase-3-coord-d1`). La regla de reemplazo de la
frecuencia respiratoria se verifica por identidad: `derive` devuelve **exactamente** una de las dos cuentas
metabólicas. La identidad falla ante cualquier composición **sólo donde las dos cuentas difieren**, y eso se midió
composición por composición sobre los 366 minutos de las seis familias:

| composición | distancia mínima a lo que `derive` devuelve | minutos en que coincide |
|---|---|---|
| suma | **6,0 /min** | **0 / 366** |
| media | 0,0 | 1 / 366 |
| **máximo** | **0,0** | **48 / 366** |

Los 48 minutos están todos en `acs` y en el `opioid`, las dos familias donde las dos cuentas difieren por menos de
1,6 /min y la del ácido resulta ser la **mayor**: allí un máximo devolvería el mismo número que el reemplazo.

**Qué falta para cerrarlo.** Un estado donde la cuenta del **lactato** sea la mayor de las dos. Ninguna de las diez
corridas certificadas lo tiene, así que no se puede construir sin inventar un estado, y eso sería una magnitud nueva.
La vía limpia es estructural: leer en `derived.derive` que la asignación **no nombra** la variable que reemplaza
—lo que `test_b1` ya comprueba por AST— y declararlo como la mitad estructural de la verificación.

**Lo que NO es.** No es una regla sin verificar: está verificada como «no es una suma» en **todo** minuto y como «no
es un máximo» en **318 de 366**. Es el alcance exacto de lo demostrado, escrito tal cual.

## TD-221 · La concesión viva no nombra la frecuencia respiratoria ni en el dominio ni en las exclusiones

**Qué se midió** (2026-12-22, `test_coord_d1.py::test_e5`). `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V9`, modo
`PRESSURE_ONLY`, concede el dominio `('sbp', 'dbp', 'map')` y excluye
`('consciousness', 'mental_status', 'collapse', 'terminal', 'pulse', 'oxygenation', 'lactate', 'hb')`.
**`respiratory_rate` no está en ninguna de las dos listas.**

**Por qué importa ahora.** Si la fisiología ácido-base de GI se encendiera, lo único observable que cambiaría sería la
frecuencia respiratoria (medido: hasta +1,2543 /min). Bajo la autoridad viva, la FR que ve el residente la pone el
motor heredado, así que el cambio sería **invisible en la página** y visible en la sombra y en los registros sellados
de desarrollo. Que el dominio sea una lista de **permiso** hace que la lectura segura sea «no concedido», pero el
silencio no está escrito en ninguna parte.

**Lo que NO es.** No es una autoridad ampliada ni un hueco demostrado: es una ausencia en el cuerpo de la concesión.
Declararla «no concedida» expresamente, o nombrarla en las exclusiones, es una decisión docente, y una concesión
**nunca se edita**: otro cuerpo es otra versión.

## TD-222 · Las tres distinciones se midieron en dos canales, y el núcleo modela más de dos

**Qué se midió** (2026-12-22, `test_coord_d1.py::test_f1` a `test_f5`). El esfuerzo compensatorio, la reserva
remanente y el déficit funcional se definieron operacionalmente sobre dos canales —la **extracción** (índice) y el
**cronotropismo** (lpm)—, y nunca se suman, porque sumar un índice de extracción con latidos por minuto sería la misma
doble cuenta que este ciclo existe para evitar.

Quedan **fuera** de la medición otras capacidades compensatorias que el núcleo sí modela: el **tono vascular** (la
respuesta compensatoria de `T`, con su ganancia y su cota) y la **precarga** (el relleno de plasma y la curva de
precarga). Si se midieran, la lectura de «reserva remanente» tendría más de dos canales y la dissociación entre
canales —hoy 122 minutos con la extracción agotada y el cronotropismo casi intacto— podría ser mayor o menor.

**Lo que NO es.** No es un error de la medición publicada: lo medido en los dos canales está medido, y la distinción
docente se sostiene sobre ellos. Es alcance que falta, y afecta a `MECH-D1` sólo en la dirección de **reforzar** la
recomendación: más canales significa más sitios donde la compensación puede estar gastada o intacta, no menos.

### Numeración de este ciclo

Estas entradas tomaron `TD-220`, `TD-221` y `TD-222`, por encargo expreso, dejando libre `TD-218` y `TD-219` para las
líneas hermanas (en la rama ya estaban `TD-201` a `TD-207` y `TD-210` a `TD-217`). Si el merge encuentra otro uso de
esos números, hay que renumerar **estas** entradas, no las otras. Las filas `FD-COORD-11` a `FD-COORD-18` quedaron
registradas en el Decision File el 2026-12-22.
---

### TD-225 · El paquete docente cita en inglés dentro de un documento en español — **ABIERTA (2026-12-22)**

`docs/PHASE3_FACULTY_CASE_PACKAGE.md` está escrito en español, y dentro cita **tal como está guardado**: el relato
del caso, el motivo del paciente, los comportamientos del currículo, la fundamentación de la oportunidad y las
palabras del residente, todos en inglés. Es la regla que ya sigue la pantalla del registro determinista —lo
almacenado se muestra como está almacenado, y las palabras del residente no se traducen—, y el documento la declara
en su cabecera.

**Por qué es deuda igualmente.** El paquete es hoy **un documento y no una pantalla**, así que TD-46 no lo alcanza.
Si algún día se muestra dentro de la aplicación, hacen falta dos cosas que nadie ha decidido: la aprobación docente
del texto en español que este módulo escribe, y una decisión sobre qué hacer con las citas —mostrarlas como están,
mostrarlas con una traducción al lado, o pedir el caso y el currículo en español—. Traducir lo que el residente
dijo no es una opción: sería cambiar su evidencia.

---

### TD-226 · La acción dirigida a la causa no muestra nada en el horizonte del encuentro — **ABIERTA (2026-12-22)**

Medido sobre el motor real en las **dos** familias del paquete, con la misma semilla y el mismo arribo:

| Familia | Curso | Lectura de la sala al final | Igual a… |
|---|---|---|---|
| Edema pulmonar | diurético solo, 10 min | saturación 81 → 80 %, FR 38 → 39 /min, consciencia alerta → somnoliento | **esperar sin intervenir** |
| Edema pulmonar | diurético a doble dosis, 10 min | la misma | **esperar sin intervenir** |
| Hemorragia digestiva | inhibidor de la bomba de protones solo, 15 min | relleno 5 → 5,1 s, sistólica 88 → 86 mmHg, FC 124 → 125 /min | **esperar sin intervenir** |

**Qué NO es.** No es una afirmación clínica sobre esos fármacos, y no dice que no sirvan: es una propiedad de lo que
este simulador modela **a ese horizonte**. El diurético y el inhibidor de la bomba de protones son acciones
definitivas que las dos familias **declaran** modelar, y el motor las ejecuta sin limitación alguna.

**Por qué importa, y a quién.** A la competencia `R1-04`, «anticipar y comprobar el efecto de una intervención». Un
residente que enuncie una expectativa sobre el efecto del diurético a diez minutos **no podrá compararla con nada**,
y comparar es justo lo que esa competencia pide observar. Un lector docente que decida si el caso puede mostrarla
necesita saberlo antes, no después. La oportunidad declarada de `CC-R1-04-PULMONARY-EDEMA` nombra la ventilación no
invasiva y la nitroglicerina —que sí mueven la sala— y nombra también el diurético.

**Qué haría falta.** Una decisión docente: acotar la oportunidad declarada a las intervenciones cuyo efecto el
simulador muestra en el horizonte del encuentro, o ampliar el horizonte, o declarar que la comparación con un efecto
que no llega también es observable. Esta línea no toma ninguna y no tocó la fisiología.

---

### TD-227 · La misma orden de vasopresor tiene dos proveedores, y sólo uno está certificado — **ABIERTA (2026-12-22)**

El curso F de la hemorragia digestiva del paquete da noradrenalina a tasa absoluta, y **el motor de familias
heredado la ejecuta** —sin concesión, sin instantánea y sin pasar por ninguna compuerta de linaje—, aunque la
noradrenalina **no** esté entre las acciones definitivas que esa familia declara (`blood`, `ppi`, `consult`). La
misma orden, bajo la configuración de desarrollo publicada, la gobernaría la autoridad viva de presión de GI con la
concesión `GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V1` y dos instantáneas, y hoy esa vía está cerrada por el
linaje (`TD-206`).

**Lo que esto no es.** No es algo que esta línea habilitara: es la conducta del motor heredado, que es la única
autoridad en tiempo de ejecución y lo ha sido siempre. `play()` no pone ninguna bandera en el proceso, y una prueba
de la línea anterior lo comprueba. Tampoco es una incoherencia de la autoridad: la autoridad exige lo que exige.

**Lo que sí es.** Que un mismo texto de orden produce hoy una respuesta de presión por **dos** caminos distintos
según la configuración, y que sólo uno de los dos está certificado y auditado. Para un paquete de revisión docente
eso importa, porque la trayectoria que el revisor lee es la del camino **no** certificado. El paquete lo nombra
donde la muestra.

**Qué haría falta.** Una decisión docente sobre si el motor heredado debe seguir ejecutando un vasopresor en esta
familia sin pasar por la concesión, o si la frontera entre los dos caminos debe declararse donde hoy no está
declarada. Esta línea no toma ninguna, no toca el motor y no amplía nada.

### Numeración de este ciclo

Estas tres entradas se propusieron con `TD-225` a `TD-227`, por indicación del encargo: `TD-201`–`TD-207` y
`TD-210`–`TD-217` estaban ocupadas y otra línea toma desde `TD-220`. Si el merge encuentra una colisión, **se
renumera ésta** y no la otra, según la regla que fijó `TD-199`. Las filas `FD-PACK-01` a `FD-PACK-10` quedan
propuestas en el Decision File.

---

### TD-240 · Hay acciones definitivas **declaradas** que no se separan de esperar sin intervenir en sesenta minutos — **ABIERTA (2026-12-22)**

`TD-226` midió esto a diez y a quince minutos en dos familias. Medido ahora cada 5 minutos **hasta el minuto 60**,
jugando el mismo arribo dos veces —con la intervención y sólo esperando— sobre cuatro casos reales del banco:

| Caso | Acción | ¿la familia la declara definitiva? | Primera diferencia con esperar sin intervenir |
|---|---|---|---|
| `pulmonary_edema_58m` | diurético intravenoso | **sí** | **ninguna**, en ninguna variable, hasta el minuto 60 |
| `gi_bleed_57m` | interconsulta | **sí** | **ninguna**, en ninguna variable, hasta el minuto 60 |
| `bradycardia_ccb_68m` | interconsulta | **sí** | **ninguna**, en ninguna variable, hasta el minuto 60 |
| `bradycardia_ccb_68m` | atropina | no, y el motor la ejecuta igualmente | **ninguna**, en ninguna variable, hasta el minuto 60 |
| `bradycardia_avb3_78f` | atropina | **sí** | **ninguna**, en ninguna variable, hasta el minuto 60 |
| `bradycardia_avb3_78f` | marcapasos transcutáneo | **sí** | la orden vuelve como `RECORDED_NOT_MODELLED` |

Las cinco primeras se **ejecutan** (`EXECUTED`): no es una orden que el lector no leyera, y una prueba lo comprueba.
En `bradycardia_avb3_78f` eso deja **dos de las tres** acciones definitivas que esa variante declara sin efecto
medible dentro del encuentro.

**Qué NO es.** No es una afirmación clínica sobre ninguno de esos tratamientos, y no dice que no sirvan: es una
propiedad de lo que este simulador modela a ese horizonte. La fisiología **no se tocó** para medirlo, y el encargo
pide expresamente que no se toque.

**Por qué importa, y a quién.** A `R1-04` —«anticipar y comprobar el efecto de una intervención»— y a `R3-01`. Un
residente que enuncie una expectativa sobre el efecto de una de esas acciones no podrá compararla con nada, y
comparar es lo que esas competencias piden observar. Y a la lectura del propio horizonte: cuando una acción no
muestra nada, el encuentro **no permite distinguir** si la ausencia es del horizonte o del mecanismo. La única
excepción medida es `bradycardia_ccb_68m`, donde un fármaco dirigido a otro mecanismo no muestra nada **y** el
dirigido al mecanismo muestra mucho en el mismo caso y en los mismos minutos: ahí, y sólo ahí, la ausencia se puede
atribuir al mecanismo.

**Qué haría falta.** La misma decisión docente que `TD-226` ya pedía y que sigue sin tomarse, ahora con el alcance
medido a sesenta minutos y sobre cuatro casos: acotar la oportunidad declarada a las intervenciones cuyo efecto el
simulador muestra, ampliar el horizonte, o declarar que la comparación con un efecto que no llega también es
observable. Esta línea no toma ninguna.

---

### TD-241 · La fundamentación de `CC-R3-01-BRADYCARDIA` describe una respuesta que su variante no produce — **ABIERTA (2026-12-22)**

El candidato registrado `CC-R3-01-BRADYCARDIA` lleva escrito que «la respuesta a la atropina se produce dentro del
encuentro y después se desvanece», y su decisión declarada habla del bloqueo auriculoventricular de alto grado.
Medido sobre el encuentro real de `bradycardia_avb3_78f`, la atropina se ejecuta y **no se separa de esperar sin
intervenir en ninguna variable** hasta el minuto 60, y el marcapasos transcutáneo —que esa variante también declara
definitivo— vuelve como `RECORDED_NOT_MODELLED` (`TD-240`).

La variante de la **misma familia** que sí produce ese patrón es `bradycardia_ccb_68m`: el calcio lleva la
frecuencia de 38 a 76 /min y la sistólica de 74 a 142 mmHg al minuto 5, el ritmo vuelve a sinusal, y a los veinte
minutos el efecto se ha ido y el ritmo vuelve a bradicardia sinusal.

**Qué NO es.** No dice nada de la medicina ni de quien escribió la fundamentación: es una medición de lo que el
simulador modela en cada variante. El candidato nunca se jugó sobre un encuentro real —sus turnos son fixtures
autorados, y el propio módulo lo declara—, así que la diferencia no se podía ver antes.

**Qué haría falta.** Una decisión docente sobre la fundamentación: dejarla como está y nombrar la variante que la
cumple, reescribirla, o decidir que la oportunidad de `R3-01` se declara sobre la otra variante. Esta línea no toma
ninguna y no tocó el candidato.

---

### TD-242 · La frontera de los dos proveedores es más ancha que una orden — **ABIERTA (2026-12-22)**

`TD-227` describe que una misma orden de vasopresor tiene hoy dos proveedores y que sólo uno está certificado. Lo
que esta línea deja **declarado y visible** es la procedencia de cada lectura donde se muestra la trayectoria: 185
lecturas, 0 declaradas certificadas, y una prueba con su control. Pero al medirlo aparecen dos cosas que `TD-227` no
nombraba:

- las concesiones publicadas (`runtime_pressure_grant`, `runtime_ne_grant`) declaran su dominio por **canal**
  (`sbp`, `dbp`, `map`) y no por orden, así que en los dos casos de hemorragia digestiva **toda** lectura de presión
  —venga del vasopresor, del volumen, de la transfusión o del propio curso del encuentro— cae en un canal que, bajo
  la configuración de desarrollo publicada, gobernaría una autoridad certificada. Medido en este conjunto: 40 de 185;
- el motor heredado ejecuta órdenes que la familia **no** declara entre sus acciones definitivas en las **tres**
  familias medidas, no sólo en la hemorragia digestiva: cristaloide en el edema pulmonar hipertensivo —que ahí mueve
  la saturación de 81 a 76 % y la consciencia de alerta a obnubilado en diez minutos, peor que no hacer nada— y
  atropina en la bradicardia.

**Qué NO es.** Nada de esto lo habilitó esta línea: es la conducta del motor heredado, que es y ha sido la única
autoridad en tiempo de ejecución. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, la compuerta de la autoridad
viva de desarrollo de presión de GI sigue cerrada (9 de 10, falla el linaje: `TD-206`), y medirla no la abre ni pone
ninguna bandera en el proceso.

**Qué haría falta.** La decisión docente que `TD-227` ya pedía, con el alcance que ahora se ve: si el motor heredado
debe seguir ejecutando órdenes que una familia no declara, y si la frontera entre el camino certificado y el que
corre debe declararse por **canal** y no sólo por orden. Esta línea no toma ninguna, no toca el motor y no amplía
nada.

---

### TD-243 · La expectativa comprobable de un curso la declara el curso, y nada la lee de un residente real — **ABIERTA (2026-12-22)**

Para poder comparar lo anticipado con lo ocurrido, cada trayectoria de desarrollo declara su expectativa en forma
estructurada —variable, dirección, minuto— **junto** al texto que el residente escribió, y una comprobación de
cobertura exige que la estructura no nombre una variable que las palabras no nombran. Esa estructura es **autoría
del curso**, no una lectura del registro: nada en el repositorio extrae una expectativa comprobable de lo que un
residente escribe, y el registro determinista guarda la expectativa sólo como texto.

**Por qué es deuda.** Mientras esto sea un documento de desarrollo, basta. Si algún día la comparación entre lo
anticipado y lo observado se mostrara a alguien dentro de la aplicación, harían falta dos decisiones que nadie ha
tomado: de dónde sale la expectativa comprobable de un residente real —de un campo que se le pida, de una lectura
del texto, o de ninguna parte— y qué se hace cuando el residente enuncia una expectativa que no es comprobable.
Leerla con IA no es una opción abierta: la IA no hace de estándar de referencia.

**Lo que esta línea sí distingue.** Una expectativa enunciada **antes** de conocer el resultado nunca se usa como
evidencia de que después hubo una comparación. La comparación posterior sólo aparece donde un turno posterior la
dice, en la casilla que la lleva; hay una trayectoria de control (`TRAJ-R1-04-F`) que enuncia la expectativa y no
compara nada, y una prueba comprueba que su registro no lleva ahí ninguna comparación.

### Numeración de este ciclo

Estas cuatro entradas se propusieron con `TD-240` a `TD-243`, por indicación del encargo (`TD-201`–`TD-207`,
`TD-210`–`TD-212`, `TD-215`–`TD-217`, `TD-220`–`TD-222` y `TD-225`–`TD-227` estaban ocupadas). Si el merge encuentra
otro uso de esos números, se renumeran **éstas**, según la regla que fijó `TD-199`. Las filas `FD-TRAJ-01` a
`FD-TRAJ-10` quedan propuestas en el Decision File.
### TD-230 · El momento de la reevaluación está registrado y la capa curricular no lo lee — **ABIERTA (2026-12-22)**

Refina `TD-204` (FD-E2E-01, §5.3), que registró que `reassessment.timing` se queda vacío salvo cuando el lector
congelado **no** entiende la cláusula de tiempo. Medido ahora por ciclo sobre los dos encuentros reales de la
cadena E2E, el mecanismo es más preciso y la consecuencia es otra.

**Lo medido.** El momento que el residente nombró **sí llega al registro**, y llega como una **orden suya**:
`action.orders[class=reassessment].timing`, con `delay_min` **10,0** en el edema y **15,0** en la hemorragia,
`fate: EXECUTED`, `observed_at_min` igual al minuto de respuesta del paso y el avance del reloj coincidiendo
exactamente con lo pedido en los dos casos. En los mismos pasos, `reassessment.timing` está **vacío**.

**El problema.** `curricular_behaviors.BEHAVIOR_LEXICON` liga la reevaluación a `reassessment.resident` y
`reassessment.timing`, y **nunca** a la orden de reevaluación del libro. De las dos mitades del plan —qué variables
y en qué momento— la segunda está registrada y es **invisible** para la capa que la busca, mientras el campo que sí
mira se queda vacío por una razón que no tiene nada que ver con la conducta.

**Qué se hizo.** `test_reasoning_evidence._moment_of` lee las tres fuentes posibles, dice **cuál** de ellas lleva el
momento y si esa fuente es el residente, y cuando no hay ninguna dice que el avance del reloj **no es el plan de
nadie** en vez de llenar el hueco con él. **Qué no:** tocar el léxico de los comportamientos ni el lector.

**Qué haría falta.** Una decisión docente sobre si el léxico de los comportamientos debe leer la orden de
reevaluación, que es evidencia de la conducta del residente tanto como sus palabras.

### TD-231 · El registro no tiene casilla para la interpretación posterior — **ABIERTA (2026-12-22)**

**Lo medido.** Lo que el residente dice sobre lo que ya pasó cae en las casillas **prospectivas** de su decisión
siguiente. En el edema, la frase «What I expected is what I observed: the saturation rose and the respiratory rate
fell inside the ten minutes I said I would look at…» está guardada en `expected_effect`, la casilla que el
encuentro pide **antes** de actuar. Y la misma casilla admite, con el origen `retrospective` (decisión docente 12
del 2026-09-25), una explicación escrita **después** de que la orden corriera: dos momentos, una casilla, y sólo el
origen los distingue.

**Por qué importa.** La riqueza educativa del encargo está en la relación temporal, y el acto que la cierra —mirar
lo que pasó y decir qué significa— es justamente el que no tiene dónde quedar. La lectura de esta línea lo sitúa
por el reloj y cita las palabras, pero **no** puede decir que sean una interpretación de esa respuesta, porque la
casilla en que cayeron pide otra cosa.

**Qué se hizo.** Situar esas palabras en el tiempo, decir en qué casilla cayeron, y acompañar **siempre** esa
lectura con la frase que dice lo que no dice. La clase de la limitación es el **mecanismo de captura**.

**Qué haría falta.** Un campo donde quepa, que es una **versión nueva** del registro (`clinical_trace.VERSION`) y
una **sucesora** de la representación publicada: decisión docente y arquitectónica, y ninguna se toma aquí. Añadir
una pregunta al encuentro queda expresamente fuera del encargo del 2026-12-22, que pide no construir un sistema
educativo paralelo ni cuestionarios redundantes.

### TD-232 · El léxico de variables y los textos en español de esta lectura no están aprobados — **ABIERTA (2026-12-22)**

`test_reasoning_evidence.VARIABLE_LEXICON` liga las palabras con que un residente nombra una variable a los **14**
campos que el encuentro muestra, y es la única pieza declarativa de esta capa. Una prueba comprueba que **cada
frase liga exactamente una** variable y que una frase ausente no liga nada —se devuelve sin ligar, nunca
adivinada—, pero la tabla entera queda `PROPOSED_NOT_APPROVED`, igual que el léxico de los comportamientos.

Los textos en español de la lectura formativa tampoco están aprobados por docentes y **no llegan a ninguna
pantalla**. Rige TD-46 para cualquiera que algún día llegue a una, igual que `TD-205` y `TD-225`.

### TD-233 · Un criterio de «diseño del caso» que ningún encuentro medido alcanza — **ABIERTA (2026-12-22)**

El criterio «el residente nombró una variable que este caso no muestra» está implementado y **ninguno** de los
encuentros medidos lo alcanza: `pulmonary_edema_58m` y `gi_bleed_57m` muestran los **14** campos de
`trace_phase0._VISIBLE`, así que al léxico no le falta ninguno. Tampoco aparecen en ellos las limitaciones
`observable_static` ni `scripted_event`, que son las de diseño que más importarían a `R1-04` (`TD-226`: la acción
dirigida a la causa no muestra nada en el horizonte del encuentro).

Se declara en vez de dejarse descubrir: ese criterio está probado **sobre el clasificador**, con una entrada
medida, y **no** sobre un encuentro. Cerrarlo pide un caso cuyo observable sea más pequeño, o un tramo autorado en
los que ya hay, y las dos cosas son decisiones del diseño del caso.

### TD-234 · El origen de una casilla decide el momento, y hoy sólo lo lee esta capa — **ABIERTA (2026-12-22)**

**Lo hallado, en la propia lectura de esta línea.** Su primera versión contaba como «palabras escritas con la
respuesta delante» **cualquier** casilla llena de un paso posterior. En `pulmonary_edema_58m` eso era falso: el
residente **arrastra** su interpretación al segundo turno (origen `carried`, que `reasoning_provenance` define como
«stated earlier in this encounter»), de modo que la aplicación vuelve a adjuntar ahí palabras de **antes** de la
respuesta. Contarlas era la misma confusión de momentos que la capa existe para impedir, cometida por dentro.

**Lo corregido.** La casilla arrastrada se conserva en el lado posterior —esconderla sería esconder lo que el
registro lleva— marcada con `words_are_new_at_this_minute: false`, y la lectura de la interpretación **no la cita**:
viaja al lado, con su frase. Medido: en el edema la evidencia pasa de 4 a **3** piezas con **1** arrastrada; en
`gi_bleed_57m`, que reenuncia su modelo (`stated`), son **3** y **0**. La guarda temporal lo comprueba y quitar el
filtro hace fallar **4** pruebas. La misma regla cerró el agujero gemelo de la expectativa: `BEFORE_THE_RESULT` es
ahora la lista declarada de orígenes con los que una expectativa precede al resultado, y un origen que el encuentro
**no registró** deja la lectura en `INSUFFICIENT_INFORMATION` en vez de afirmar que precedió a nada.

**Lo que sigue abierto.** Que el **momento** de unas palabras dependa del **origen** de su casilla, y no sólo del
paso en que aparecen, es una propiedad del registro que hoy **sólo esta capa lee**. Las seis casillas del encuentro
se arrastran o no según `reasoning_provenance.CARRYABLE`, y ni `curricular_view` ni `curricular_behaviors`
distinguen una palabra arrastrada de una escrita en ese minuto: las dos llegan como evidencia del paso. No es un
defecto de esas capas —leen campo por campo, y para un campo las dos son lo mismo—, pero sí un sitio donde la misma
confusión puede volver a entrar por otra puerta.

**Qué haría falta.** Una decisión docente sobre si la lectura curricular debe distinguir las dos, que es una
pregunta sobre qué cuenta como evidencia de la conducta y no sobre el código.

### Numeración de este ciclo

Estas cinco entradas se propusieron con `TD-230` a `TD-234`, por indicación del encargo del 2026-12-22:
`TD-201`–`TD-207`, `TD-210`–`TD-212`, `TD-215`–`TD-217`, `TD-220`–`TD-222` y `TD-225`–`TD-227` estaban ocupadas. Si
el merge encuentra una colisión, **se renumera ésta**, según la regla que fijó `TD-199`. Las filas `FD-REASON-01` a
`FD-REASON-11` quedan propuestas en el Decision File.
## TD-250 · Un vínculo con varios campos lee la acción como si fuera el razonamiento del residente

**Abierta (2026-12-22).** Origen: `FD-CURR3-05`. Arnés: `test_curricular_strategy_space_analysis.py`
(`disjunctive_attribution`, `strict_reading`); prueba: `test_curricular_strategy_space.py`.

**Qué pasa.** `curricular_behaviors.classify` da `OBSERVED` cuando hay evidencia en **cualquiera** de los campos que
el léxico vinculó al comportamiento. Donde uno de esos campos es `action.orders` —el libro de órdenes que el
encuentro ejecutó—, el comportamiento queda observado **por haber ordenado algo**, aunque el residente no haya
expresado nada. Medido con el mismo manejo y `express=()`:

| comportamiento | campos vinculados | de dónde vino la evidencia | clase |
|---|---|---|---|
| `R1-04·b1` «States a testable expectation of an intervention» | `expected_by_resident`, `action.orders` | `action.orders` | el vínculo nombra también la ranura del residente |
| `R3-01·b2` «Compares that action with monitored reassessment using the actual response» | `action.orders` + ranura | `action.orders` | igual |
| `R2-01·b2` «Proposes a mechanism and an action directed at it» | **sólo** `action.orders` | `action.orders` | el vínculo nombra sólo el libro |

**Por qué importa.** No es la degeneración que el encargo temía —no es un cotejo— sino la contraria: **atribuir a la
persona lo que hizo el encuentro**. Es exactamente lo que el principio del simulador prohíbe («el registro no
inventa razonamiento»), y aquí no lo inventa el registro: lo infiere la capa de lectura.

**Lo que esto no es.** No es un defecto del registro ni del encuentro: los campos están bien separados y cada uno
lleva su procedencia. Es la regla de combinación de la capa curricular, que es `PROPOSED_NOT_APPROVED`.

**La alternativa, medida y no adoptada.** `strict_reading` aplica la regla **conjuntiva** —evidencia en **todos**
los campos vinculados— y mide qué cambiaría: para `R1-04` con nada expresado, cambiaría `R1-04·b1`. No se adopta
porque movería los conteos publicados de comportamientos vinculados y de huecos (29 y 4 en Urgencia), que viven en
documentos ya emitidos.

**Qué haría falta.** Una decisión docente sobre tres cosas distintas: si un comportamiento vinculado a varios
campos exige evidencia en todos; si un comportamiento puede quedar vinculado **sólo** al libro de órdenes; y, si se
cambia, cómo se emiten los conteos sucesores sin reescribir los publicados.

## TD-251 · La escalera de etapas rechaza una declaración falsificada y el campo `approval` del registro no

**Abierta (2026-12-22).** Origen: `FD-CURR3-09`. Arnés: `test_curriculum_stage_ladder_analysis.py`
(`a_declaration_cannot_buy_a_stage`); prueba: `test_curriculum_stage_ladder.py`.

**Qué pasa.** `curricular_registry.approval_of` lee el campo `approval` del **propio diccionario de programa**, de
modo que un diccionario con `approval = APPROVED_AS_AN_INSTRUMENT_OF_COMPETENCE_ASSESSMENT` hace que
`may_assess_competence` devuelva `True`. La escalera de las seis etapas, en cambio, **no se lee del programa**: una
etapa sólo se abre con una decisión que la nombre, con identificador, fecha, quién, alcance y su evidencia propia.
Con el mismo diccionario falsificado: escalera, las seis en `NOT_GRANTED`; registro, `True`.

**Lo que esto no es.** No es algo que esta línea introdujera: la ruta es anterior, y ningún programa declarado hoy
lleva ese campo puesto. Tampoco es una contradicción entre dos vocabularios: los dos niveles del registro que
corresponden a etapas corresponden a las etapas 4 y 6, y la correspondencia está medida.

**Lo que sí es.** Que «el código lo hace imposible» vale donde se consulta la escalera y **no** donde se consulta
ese campo. Un módulo que pregunte por el campo obtiene una respuesta que nadie decidió.

**Qué haría falta.** Una decisión docente sobre si `approval_of` debe exigir la decisión en vez del campo, y, en tal
caso, qué pasa con los llamadores que hoy sólo pasan un diccionario. Esta línea no cambia `curricular_registry`.

## TD-252 · Medicina Interna y Hospital Medicine comparten una declaración, y sus documentos no

**Abierta (2026-12-22).** Origen: `FD-CURR3-17`. Arnés: `test_curriculum_specialty_scaling_analysis.py`
(`document_partition`); prueba: `test_curriculum_specialty_scaling.py`.

**Qué pasa.** El programa se llama `internal_hospital_medicine` y cubre dos especialidades. Los cinco documentos
candidatos que la recopilación publicada reúne son **4 de Medicina Interna** (ACGME ×2, Royal College ×2) y **1 de
Hospital Medicine** (Society of Hospital Medicine), medido por organización y título, sin abrir ninguno. Mientras
compartan declaración, `document_state` es uno solo para las dos: verificar uno de los cuatro de Interna **no**
verifica Hospital Medicine, y el estado no puede decir cuál quedó verificada.

**Lo que esto no es.** No es un defecto de la prueba de adaptabilidad, que cumplió su función: demostró que añadir
una especialidad cuesta una declaración. Y no es urgente hoy, porque ninguna de las dos puede leer la evidencia de
ningún encuentro.

**Lo que sí es.** Un obstáculo para el momento en que alguien verifique uno de los cinco: el estado verificado se
aplicaría a las dos especialidades a la vez.

**Qué haría falta.** Una decisión docente: separar las dos declaraciones —lo que exige al menos una competencia por
programa, y escribirla es escribir currículo— o declarar expresamente que la verificación de uno de los cinco vale
sólo para su especialidad y que el programa compartido se divide en ese momento. Esta línea no separa nada.

## TD-253 · La pluralidad de manejos sólo está demostrada en una de las doce familias

**Abierta (2026-12-22).** Origen: `FD-CURR3-15`. Arnés: `test_case_opportunity_blueprint_analysis.py`
(`coverage`, `alternative_trajectories`); prueba: `test_case_opportunity_blueprint.py`.

**Qué pasa.** De los **132** planos de oportunidad (11 competencias × 12 contextos clínicos), **11** llegan a
`COMPLETE_BLUEPRINT_NOT_A_CASE` —las 11 competencias en la hemorragia digestiva— y **121** quedan `INCOMPLETE` por
**una sola** razón, la misma en todos: ninguna trayectoria alternativa se ha corrido ni revisado sobre esa familia.
Las 12 familias tienen material para más de una secuencia (todas declaran dos o más intervenciones definitivas
soportadas), así que no es la compuerta la que las detiene.

**Lo que esto no es.** No es un defecto de los once contextos, y no es una afirmación de que sus casos sean malos.
Tampoco es un hueco de fisiología: el material está.

**Lo que sí es.** Que «ofrece oportunidades auténticas» sólo está **demostrado** donde la etapa 3B ya corrió y
revisó caminos de manejo distintos, y eso es hoy una sola familia. Es, medido, la palanca más barata para ampliar
el catálogo de oportunidades: correr y revisar trayectorias alternativas en una segunda familia convierte 11 planos
incompletos en completos sin fisiología nueva.

**Qué haría falta.** Una decisión docente sobre **cuál** familia sigue, y el trabajo de la etapa 3B sobre ella.
Esta línea no elige ninguna.

### Numeración de este ciclo

Estas cuatro entradas tomaron `TD-250` a `TD-253`, por indicación expresa del encargo: `TD-201`–`TD-207`,
`TD-210`–`TD-217`, `TD-220`–`TD-222` y `TD-225`–`TD-227` estaban ocupadas. Si el merge encuentra una colisión, **se
renumera ésta** y no la otra, según la regla que fijó `TD-199`. Las filas `FD-CURR3-01` a `FD-CURR3-19` quedan
propuestas en el Decision File.
### TD-260 · El canal de la precarga no tiene esfuerzo en ninguna corrida certificada — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_physiology_decisions.py::test_b5`, rama `phase-3-physiology-decisions`). Con las
tres definiciones operacionales aplicadas al canal de la precarga, el **esfuerzo compensatorio vale 0 en los 610
minutos** de las diez corridas certificadas: `V` nunca sube por encima del llenado de arribo en ninguna de ellas. El
canal **sí** tiene déficit funcional propio —**120** minutos, hasta **0,174826** de la salida de arribo perdida— y
**sólo** en las dos hemorragias.

**Por qué importa.** La reserva de precarga —el tramo de curva de Frank-Starling que al paciente le queda— es una
capacidad compensatoria que el núcleo **sí** modela y que ninguna corrida certificada **ejerce**. Una lectura de
«reserva remanente» que la incluya hoy devolvería la capacidad de arribo sin gastar, en toda familia, y eso no es una
afirmación sobre el paciente: es la ausencia de una entrada. Lo que la ejercería es un volumen por encima del arribo
—cristaloide o glóbulos que pasen de reponer—, y ninguna de las diez corridas lo tiene.

**Lo que NO es.** No es un error de las definiciones ni del canal: el déficit del canal está medido y es el único
déficit propio fuera de la extracción. Es alcance de ejercicio que falta, y afecta a `MECH-D1` sólo en la dirección de
hacer su recomendación **más** conservadora, no menos.

### TD-261 · La comprobación de coherencia del dominio acepta un dominio que nombra la FR — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_physiology_decisions.py::test_g4`). `runtime_authority.domain_is_coherent`
devuelve `True` para el dominio `('sbp', 'dbp', 'map', 'respiratory_rate')`: sólo exige que las tres presiones vayan
juntas y que todo campo pedido tenga fila de dueño, y `respiratory_rate` la tiene (`legacy_authority`). Quien rechaza
ese dominio es `runtime_pressure_grant.permits`, con el motivo `GRANT_DOMAIN_IS_NOT_EXACTLY_SBP_DBP_MAP`.

**Lo que NO es.** **No es un defecto y no se repara aquí.** Esa comprobación no es la barrera de alcance y no dice
serlo: su trabajo es que las tres presiones no se escojan una a una. La barrera es la compuerta de la concesión, y
protege sola, lo que la prueba comprueba. Queda registrado porque en este expediente «cada barrera protege sola» es
una garantía que se verifica, y aquí **sólo una de las dos** barreras cubre este caso: si alguna vez se quisiera que
la coherencia también lo cubriera, esa es una decisión y no una omisión.

### TD-262 · El digesto de la trayectoria se mueve con un campo del perfil que nada lee — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_physiology_decisions.py::test_f4`, el control de discriminación de la compuerta
del candidato de GI). Una copia de control del perfil con `low_output_pressure_knee` movido un factor de la escalera
declarada **no cambia ningún campo derivado** en los 61 minutos de los dos casos de GI y **sí cambia el digesto de la
trayectoria**. El propio núcleo declara ese campo **no leído** desde P2J-1 y lo conserva «para que los registros
históricos sigan siendo legibles».

**Por qué importa para `FAM-D1`.** El candidato de perfil específico de GI sale con el digesto **intacto** porque es
el mismo perfil campo a campo. En cuanto cualquier hueco reciba un valor —aunque **nadie lo lea**— el digesto de la
trayectoria se moverá, y con él lo que dependa de reproducirlo. Dicho de otro modo: la separación de perfil es gratis
y el primer valor no lo es, y el coste no se mide por cuánto cambia la clínica.

**Lo que NO es.** No es una afirmación de que el digesto esté mal construido: cubrir el perfil entero es una elección
razonable de un digesto de reproducibilidad. Es el coste exacto, medido, de dar a una familia su primer perfil propio.

### TD-263 · La premisa registrada en `TD-220` es falsa, medida — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_physiology_decisions.py::test_h1`). `TD-220` dice que para cerrar la contraprueba
falta «un estado donde la cuenta del lactato sea la mayor de las dos» y que «ninguna de las diez corridas certificadas
lo tiene». Medido minuto a minuto sobre los **488** minutos con fisiología ácido-base: la cuenta del **lactato** es la
mayor en **439**, la del **ácido** en **47** —todos en `acs_70f_left_main`— y empatan en **2** —uno en cada corrida
del opioide—. En **8 de las 8** corridas que declaran esa fisiología hay minutos donde la del lactato es la mayor.

Precisión adicional sobre el texto de `TD-220`: los 48 minutos en que un máximo coincide con el reemplazo, en el
conjunto de seis corridas, son **47 con el ácido mayor en ACS más un empate en el opioide**, no «todos en ACS y en el
opioide, donde la del ácido resulta ser la mayor».

**Qué queda.** `TD-220` puede cerrarse por medición: la identidad **ya** distingue reemplazo de máximo en los 439
minutos donde el máximo devolvería la otra cuenta, y la sonda construida lo cierra además **dentro** del único minuto
difícil (ACS, minuto 14, un paso de la escalera declarada). Cerrarla es una decisión del expediente, no de esta línea:
aquí sólo se registra que su premisa no se sostiene.

**Lo que NO es.** No es un error de la medición anterior: aquélla midió las **composiciones** y publicó correctamente
que el máximo coincide en 48 de 366 minutos. Lo que no se midió entonces fue **cuál de las dos cuentas es la mayor**,
y de ahí salió la premisa.

### Numeración de este ciclo

Estas cuatro entradas tomaron `TD-260` a `TD-263`, por encargo expreso (`TD-201`–`TD-207`, `TD-210`–`TD-212`,
`TD-215`–`TD-217`, `TD-220`–`TD-222` y `TD-225`–`TD-227` estaban ocupadas). Si el merge encuentra otro uso de esos
números, hay que renumerar **estas** entradas, no las otras, según la regla que fijó `TD-199`. Las filas `FD-PHYS-01`
a `FD-PHYS-12` quedan propuestas en el Decision File.

---

## Ciclo `phase-3-adapt` · la adaptación ante nueva información (2026-12-22)

Las cuatro entradas de abajo salen de `docs/PHASE3_REASONING_TEMPORAL_ADAPTATION.md` (`FD-ADAPT-01` a
`FD-ADAPT-11`). Ninguna se repara aquí: todas requieren una decisión docente o arquitectónica.

### TD-280 · El cruce «cambio de decisión × cita de la respuesta» no se puede cerrar dentro del encuentro — **ABIERTA (2026-12-22) · vínculo de la reflexión hecho; la casilla existe, apagada por omisión y sin usar**

> **Nota del 2026-12-22 (ciclo `phase-5-reasoning`, `FD-REAS3-08` a `FD-REAS3-13`).** La casilla que esta deuda pedía **existe**: `retrospective_capture`, una pregunta, detrás de `MRS_RETROSPECTIVE_COMPARISON` y apagada por omisión, ofrecida sólo tras una decisión cuya respuesta ya llegó y ligada a esa decisión por el número que la revisión usa. Lo que sigue abierto es lo que no depende del mecanismo: **nadie la ha usado** —el material real no lleva una sola captura (`TD-414`)— y la lectura no se le ofrece a nadie mientras el marco no tenga la decisión docente (`TD-418`).

Refina `TD-231` (FD-REASON-06, §6.2), que registró que el registro no tiene **campo** para la interpretación
posterior. Lo que se añade es la consecuencia al **contar**, y dónde está hoy el único mecanismo que pregunta.

**Lo medido.** En **2 de los 3** pares consecutivos con palabras de alguien, la decisión cambió y lo único que el
paso siguiente lleva son casillas de la decisión **nueva** (expectativa, plan de reevaluación, prioridad). El
formulario guiado pide exactamente cuatro cosas —modelo, prioridad, efecto esperado y reevaluación— y las cuatro
miran al futuro de la decisión que se está tomando: la cita de la respuesta observada **no tiene dónde ponerse
dentro del encuentro**. El cruce queda, en esos dos pares,
`THE_DECISION_CHANGED_AND_THE_RECORD_CITES_NO_OBSERVED_RESPONSE`, con clase **mecanismo de captura**.

**Dónde sí está.** El simulador **ya** pregunta por lo que pasó, pero **después** del encuentro: el `decision_review`
del intento, cuyos identificadores (`decision-{n}`, `decisions-{a}-{b}`) ligan cada pregunta al paso del que habla.
`answers_of` lo lee campo por campo y lo entrega bajo su propia fuente (`REFLECTION_AFTER_THE_ENCOUNTER`), sin
mezclarlo nunca con la conducta del encuentro.

**La decisión pendiente, que no se toma aquí.** Si el registro determinista debe **ligar** esa respuesta posterior al
paso del que habla —como fuente aparte, con su minuto y su advertencia— o si, en cambio, el encuentro debe ofrecer
una casilla que mire hacia atrás. Lo primero es una decisión de arquitectura del registro; lo segundo cambia lo que
ve el residente y es una decisión docente. Las dos están fuera del alcance de este encargo.

**[2026-12-22, ciclo `phase-4-reasoning`, `FD-REAS2-02`] La primera de las dos ya está hecha, por la vía de la
arquitectura del registro y no por la de la pantalla.** `test_reasoning_consolidation_analysis.
reflection_linked_to_its_decision` liga cada respuesta posterior al paso del que habla por el identificador que el
intento guarda, con los dos minutos de esa decisión, bajo su propia fuente y con la advertencia de que el minuto es
el de la decisión y **no** el de cuándo escribió esas palabras. Nunca entra en el tramo: `as_retrospective_conduct`
la rechaza por lo que es y `the_reflection_is_never_in_a_pair` lo comprueba sobre la lectura construida. **Sigue
abierta la segunda mitad**, que es la docente: si el encuentro debe ofrecer una casilla que mire hacia atrás. Nada
de lo que ve el residente cambió, y la lectura no llega a ninguna pantalla. Ver
`docs/PHASE3_REASONING_CONSOLIDATION.md` §2.

### TD-281 · El intento marca `decision_review` entero como retrospectivo, y tres de sus cuatro preguntas no lo son — **ABIERTA (2026-12-22) · lectura reparada, marca del bloque pendiente**

**Lo medido.** El intento guarda `"decision_review": {"retrospective": True, …}` y `"adaptation_plan":
{"prospective": True, …}`. Leídos del propio módulo de la aplicación con `ast` y no copiados, los cuatro campos de
`REVIEW_RESPONSE_FIELDS` quedan, por el tiempo verbal de su **propia** pregunta: **1** pregunta por lo que ya pasó
(«How has your working model changed?»), **2** por lo que haría después («What alternative action would you take?»,
«What response would you expect, and what would you reassess?») y **1** pide un hallazgo y un paso siguiente en la
misma pregunta («What finding or threshold should influence your next priority?»).

**El problema.** Quien lea la marca del bloque como evidencia de que hubo una comparación retrospectiva estará
contando declaraciones prospectivas, que es lo que el mandato prohíbe. Y la única lectura que hoy existe de esa
reflexión, `curricular_behaviors.reflection_of`, devuelve `answers: len(...)` **sin distinguir** a qué pregunta
contesta cada respuesta.

**Lo que esta capa hizo y lo que no.** Lee campo por campo, clasifica la **pregunta** (nunca la respuesta) con un
léxico declarado e inspeccionable, y no toca la aplicación: la marca del bloque sigue como está y
`reflection_of` sigue contando como contaba. Cambiar cualquiera de las dos es una decisión docente: la marca viaja
en registros de intentos ya guardados.

**[2026-12-22, ciclo `phase-4-reasoning`, `FD-REAS2-03`] La lectura ya distingue, y el código ya lo hace cumplir.**
`curricular_behaviors.reflection_of` devuelve ahora, además de lo que siempre devolvió, **a qué pregunta contesta
cada respuesta** (`answers_by_question`, por el campo bajo el que el intento la guardó, que es el único vínculo que
el intento tiene) y dice que la marca es del BLOQUE y no de cada pregunta. `answers` **no cambió de número**: sigue
contando los prompts que llevan algo. Y la admisión no se deja a la redacción: `as_a_reading_of_what_happened`
**rechaza** la respuesta de una pregunta que mira adelante (`alternative_action`,
`expected_response_reassessment`) y la de la que pide un hallazgo pasado y un paso siguiente en la misma pregunta
(`priority_trigger`), que tampoco se parte en dos porque decidir qué mitad es cuál sería decidir por el residente.
**Sigue abierta la marca del bloque en los intentos ya guardados**, que es lo que exige la decisión docente: no se
tocó ni un registro. Ver `docs/PHASE3_REASONING_CONSOLIDATION.md` §3.

### TD-282 · La regla de dirección de casilla deja sin contar una comparación escrita en una casilla prospectiva — **ABIERTA (2026-12-22) · captura mejorada por el texto; con casilla propia el léxico deja de sostenerla**

> **Nota del 2026-12-22 (ciclo `phase-5-reasoning`, `FD-REAS3-10` y `FD-REAS3-16`).** Con una casilla que pregunta exactamente esto, la distinción que el léxico tenía que hacer **por el texto** ya la hace la pregunta: una captura cuyas frases ninguna tabla liga sigue siendo la respuesta a la pregunta que la pidió, y la sonda lo muestra sobre la redacción que la propia pregunta invita. Donde hay captura, la lectura de los pasos 6 y 7 **sustituye** a la de la casilla ajena y ésta viaja marcada como sustituida. Sigue abierto todo lo que depende de que alguien la use.

**Lo medido.** En `E2E-R1-04-PULMONARY-EDEMA` el residente escribió *«What I expected is what I observed: the
saturation rose and the respiratory rate fell inside the ten minutes I said I would look at…»* **dentro** de
`expected_effect`, que es la casilla que el encuentro pide **antes** de actuar. La compuerta de este ciclo la
rechaza por `A_FORWARD_FACING_SLOT_OF_THE_LATER_ENTRY_IS_THAT_DECISIONS_OWN_EXPECTATION`, así que el par queda como
«sólo expectativa antes» aunque esas palabras estén ahí.

**Por qué se dejó así.** Contar esa frase exigiría decidir, por su lenguaje, que es una comparación —exactamente el
tipo de inferencia que este repositorio rechaza desde `FD-ORDER-01`—. La alternativa elegida es estructural: se
cuenta por **dónde** el registro pone las palabras, y lo no contado **se cita** con su clase de limitación
(mecanismo de captura) y con la frase de que una persona puede encontrar ahí una lectura que el conteo no lleva. La
lectura más ancha de la capa anterior viaja en el mismo renglón
(`the_wider_reading_of_the_previous_layer`), y ninguna de las dos corrige a la otra.

**La decisión pendiente.** Si se abre una casilla que mire hacia atrás (ligada a `TD-280`), esta deuda se cierra
sola. Si no, hay que decidir si el conteo sigue siendo estructural o si se acepta alguna lectura del lenguaje —y
entonces, cuál, medida frase por frase y con control positivo, como el léxico de variables de `TD-232`.

**[2026-12-22, ciclo `phase-4-reasoning`, `FD-REAS2-04`] La segunda alternativa está implementada y medida, y el
conteo estructural no se tocó.** La comparación se cuenta **aparte**, por un léxico declarado de dos lados con regla
conjuntiva —la misma frase tiene que nombrar algo que el residente ya había dicho **y** algo que el encuentro le
mostró—, y el léxico corre **después** de la compuerta, de modo que una frase escrita en la entrada que decidió o
arrastrada de antes no llega nunca a él (los dos controles positivos lo miden con la frase REAL del material). Medido
frase por frase: **52** frases declaradas, **7** ejercitadas por el material real, **0** que coincidan con nada
escrito al decidir y **0** ambiguas entre los dos lados. Sobre los tres tramos reales: **1** comparación escrita, en
`expected_effect` del paso posterior del edema, con su clase de diferencia. Lo que la lectura deja fuera está
declarado entero (`WHAT_IT_LEAVES_OUT`, 9 puntos). **Sigue abierta** la casilla que miraría hacia atrás, que es la
decisión docente de `TD-280`, y con ella la pregunta de si el conteo estructural debe seguir siendo el que decide la
celda —hoy lo es—. Ver `docs/PHASE3_REASONING_CONSOLIDATION.md` §4.

### TD-283 · Dos de las cuatro clases de limitación no las alcanza el material real — **ABIERTA (2026-12-22)**

**Lo medido.** Sobre los tres encuentros con palabras de alguien: mecanismo de captura **5**, interpretación del
lenguaje **1**, diseño del caso **0**, oportunidad ofrecida **0**. Las dos últimas no aparecen porque ninguno de los
cinco pasos lleva una limitación que el simulador decidiera (`trace_phase0.limitations` vacío en los cinco) y porque
los tres encuentros avanzaron el reloj en **cada** paso. Se ven sólo con sondas construidas a propósito.

**Lo que esto significa y lo que no.** Que las cuatro clases estén **implementadas** y cubiertas por pruebas no es lo
mismo que estén **ejercitadas por material real**; se declara en vez de dejarse descubrir. Continúa la misma
observación de `TD-233` sobre los criterios de diseño del caso que estos encuentros no alcanzan.

### TD-284 · El material con palabras de un residente real es un encuentro, dos pasos, un par — **ABIERTA (2026-12-22)**

**Lo medido, por fuente y sin sumarlo a ciegas.** Página real: 1 encuentro, 2 pasos, **1** par. Motor real con
decisiones autoradas: 2 encuentros, 4 pasos, **2** pares. Caminos guionados: 10 caminos / 80 pasos / 70 pares
(`PHASE3_GI_MANAGEMENT_TRACE_V1_REVIEW_SET`) y 20 trayectorias / 160 pasos / 140 pares
(`PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2`), que **se solapan** entre sí y de los cuales **0** pasos llevan
expectativa del residente y **80** llevan la del modelo.

**Por qué es deuda.** Toda afirmación sobre la relación temporal del razonamiento descansa hoy en **un** par escrito
por una persona. El material guionado puede medir la capa de lectura y la compuerta —para eso se usó— y **no** puede
mostrar la adaptación de nadie. Ampliar el material exige encuentros reales, y el piloto con residentes está
**pospuesto** (`FD-MANDATE-01`): no es una tarea de código.

### Numeración de este ciclo

Estas cinco entradas tomaron `TD-280` a `TD-284`, por indicación expresa del encargo (`TD-230`–`TD-234`,
`TD-250`–`TD-253` y `TD-260`–`TD-263` estaban ocupadas). Si el merge encuentra otro uso de esos números, hay que
renumerar **estas** entradas, no las otras, según la regla que fijó `TD-199`. Las filas `FD-ADAPT-01` a
`FD-ADAPT-11` quedan propuestas en el Decision File.
### TD-290 · La capa de procedencia existe y ninguna lectura de la aplicación pasa por ella — **ABIERTA (2026-12-22)**

Esta línea construye lo que `TD-227` pedía: un valor fisiológico no sale de ella sin decir qué motor lo produjo, y
una lectura que junta dos motores sin declararlo **falla cerrado nombrando el campo**
(`test_physiology_provenance.py`, con sus ocho controles positivos). Lo que queda abierto es **dónde se enchufa**, y
el tamaño está medido:

| | dominio de presión (`sbp`, `dbp`, `map`) | `mental_status` |
|---|---|---|
| módulos raíz de la aplicación que lo leen | **56** de 351 | 34 de 351 |
| lecturas | **445** | 121 |
| lectores enrutados por una vista explícita | **0** | 5 (`observable_view.ROUTED_READERS`) |
| lectores con permiso de ver el valor común | — | 0 |

**La asimetría, dicha entera.** El campo que una autoridad de desarrollo **podría** escribir algún día
—`mental_status`— tiene desde `P3-211` su capa de vista explícita, con lectores enrutados por nombre y una compuerta
que rechaza dárselo a un lector congelado. El dominio de presión, que es el **único** que una autoridad certificada
escribe hoy de verdad bajo la configuración de desarrollo publicada, no tiene ninguna: la autoridad escribe `sbp`,
`dbp` y `map` en el campo vivo y cada lector los consume sin saber quién los puso.

**Por qué no se enchufó aquí.** Porque no es una línea de código. Dos de esas lecturas
—`app.py::learner_vitals_snapshot` y `app.py::management_state_snapshot`, que `observable_view.ROUTED_READERS`
nombra como **persistencia**— son aquéllas de las que cuelgan la traza determinista, las revisiones docentes y
registros ya sellados: cambiar su forma cambia lo que se congela en cada evento del encuentro y lo que el residente
ve en su pantalla.

**Qué haría falta.** Una decisión docente y arquitectónica en tres partes: qué lectores se enrutan primero, si el
residente ve algo de la procedencia o sólo la ve el registro, y qué pasa con los registros ya sellados que se
generaron sin ella. Esta línea no toma ninguna y no cambió ninguna pantalla.

### TD-291 · La oportunidad educativa de `R2-01` vive en el motor que el residente NO lee — **ABIERTA (2026-12-22)**

El mandato pide verificar la secuencia «presión que sube sin mejoría concordante de los otros indicadores». Medida
sobre las veinte trayectorias ya certificadas y almacenadas (`GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_2`,
cargado y verificado por el lector docente real), **la secuencia ocurre**: 21 pasos de minuto en 10 de las 20 en la
serie del núcleo común, y 9 de 140 pares frente a 5 de 140 cuando se mide en los puntos de decisión en los dos
motores con el **mismo** muestreo. Pero no ocurre en los mismos pasos:

- en **4 de los 9** pares en que la serie del núcleo la enseña, la sala —el motor heredado, lo que el residente ve—
  enseña **lo contrario**: el relleno **mejorando** en el mismo minuto del mismo encuentro (`3B-M-C` y `3B-F-C`,
  minutos 45→60 y 75→90; la sala baja de 2,4 a 2,0 s donde el núcleo se queda en 4,3 s);
- el relleno de la sala está por **debajo de 3 s** —perfusión normal— en **61 de 160** puntos de decisión con el
  sangrado **no controlado**; el del núcleo, en **0 de 160**.

**Lo que esto no es.** No dice cuál de los dos motores acierta: la revisión preliminar de E4 ya midió que ninguno lo
hace, y esta línea no recalibra nada ni toca la fisiología. Tampoco es un hallazgo nuevo sobre el relleno: es el
mismo que E4 nombró, medido ahora **como oportunidad educativa y por procedencia**.

**Qué haría falta.** Una decisión docente: si la oportunidad de `R2-01` se declara sobre la lectura que el residente
ve —que en esos pasos la **borra**—, sobre la del núcleo —que no tiene autoridad y no llega a ninguna pantalla—, o
sobre ninguna hasta que una de las dos se resuelva.

### TD-292 · Presión, flujo y perfusión son dos cantidades con tres nombres — **ABIERTA (2026-12-22)**

El encargo pide tratarlos como tres cosas con evidencia separada. Medido sobre los 480 minutos de mecanismo del
registro almacenado:

- `pressure_rel` y `output_rel` son **el mismo número en 300 de 480 minutos**; en los 180 restantes difieren, y en
  **180 de 180** la diferencia es **exactamente el tono** (`pressure_rel = output_rel × T`, 0 excepciones). Lo único
  que separa la presión del flujo es el vasopresor;
- el relleno capilar es una **función afín del gasto relativo** en las 20 trayectorias, con un residuo máximo de
  **0,00574 s**; el control del ajuste —el mismo relleno contra la **presión**— deja **0,71558 s**, 125 veces mayor.
  El relleno **es** el flujo en otras unidades, más la constante de llegada;
- el **lactato**, que sería la evidencia separada, recorre como mucho **0,5 mmol/L** en dos horas y no se mueve en
  absoluto en **10 de 20** trayectorias. La causa aguas arriba ya está medida y no es de esta línea: los dos casos
  no declaran severidad de llegada y la deuda compartida vale cero (E4, `D0`).

**Por qué importa, y a quién.** A `R2-01`, que es exactamente «distinguir presión, flujo y perfusión». Un residente
que mire los tres está mirando dos, y el tercero —el lactato— no enseña nada en el horizonte del encuentro.

**Qué haría falta.** Una decisión docente sobre si la competencia puede declararse sobre evidencia que no es
independiente, o si antes hay que resolver `D0`. Esta línea no toma ninguna y no propone ninguna fisiología.

### TD-293 · El testigo de un valor certificado no lo emite nadie — **ABIERTA (2026-12-22)**

La capa exige, para llamar certificado a un valor, un **testigo**: la concesión publicada, el caso del dominio, el
canal, el entorno de desarrollo y el **minuto comprometido**. Hoy ese testigo sólo lo construyen las pruebas. La
autoridad viva de desarrollo de presión compromete minutos y registra su artefacto, pero **no publica un testigo
por valor** que una lectura pueda llevar consigo: `runtime_authority` quita el dominio de presión del observable
heredado (`current_legacy`) y escribe el suyo, y de ahí en adelante los dos valores viajan juntos sin marca.

**Lo que esto no es.** No es un defecto de la autoridad: la autoridad hace lo que su contrato dice. Es que el
contrato no incluye emitir procedencia, porque hasta ahora nadie la pedía.

**Qué haría falta.** Una decisión docente: si al comprometer un minuto la autoridad debe emitir el testigo de sus
tres canales. Es un cambio en el sitio de la autoridad —`runtime_authority.py`, cuyo digesto está fijado en
registros sellados—, así que no se toca aquí: queda nombrado con lo que costaría.

### TD-294 · Tres pruebas están en rojo en la base por una palabra castellana, no por una violación — **CERRADA (2026-12-22)**

Hallado al verificar esta línea, y **no causado por ella**: `test_phase3_nr_ratification_records.py::test_r7`,
`test_phase3_tone_ratification_records.py::test_r6` y
`test_phase3_tone_titration_records.py::test_r8` fallan en la **cabeza base** de esta rama (`60280f9`) con los
cambios de esta línea retirados, comprobado restaurando los dos registros y volviendo a correrlas: 3 fallas, 18
verdes, 1 saltada.

**La causa.** Las tres comprueban que ningún nombre de familia de modelos aparece en los documentos y filas de su
ciclo, y lo comprueban **por subcadena** sobre el texto en minúsculas. El texto que escanean incluye el registro de
deuda **desde `TD-157` hasta el final**, y una entrada de un ciclo posterior usa la forma de pretérito de tercera
persona del verbo «proponer», que **contiene** una de esas subcadenas de cuatro letras. No hay ningún nombre de
modelo en ningún documento: el repositorio sigue limpio y la privacidad no está comprometida.

**Por qué importa.** Porque una guarda de privacidad que falla por una palabra corriente deja de leerse: tres rojos
permanentes enseñan a ignorar ese rojo, y el día que entre un nombre de verdad nadie lo distinguirá del falso
positivo. Y porque el alcance de la comprobación crece solo: cada ciclo que escribe en el registro de deuda entra en
el texto escaneado por las tres.

**Qué haría falta.** Comprobar la palabra entera en vez de la subcadena —o acotar el escaneo a la entrada del propio
ciclo en vez de «desde `TD-157` hasta el final»—. Son tres pruebas de ciclos ya cerrados y esta línea **no** las
toca: el encargo no la autoriza a cambiar las pruebas de otro ciclo, y arreglarlas en silencio ocultaría que
estuvieron en rojo.

**Cómo se cerró, al integrar esta línea (2026-12-22).** Reparado con la primera de las dos opciones —palabra entera—
y **no** con la segunda: acotar el escaneo habría reducido lo que la guarda vigila, y lo que había que arreglar era
el emparejamiento, no el alcance. Las palabras exactas son las formas del verbo «proponer» —«se propuso»,
«propusieron», «propuesta», «propósito»—, que llevan dentro la subcadena de cuatro letras de una de las familias.

`test_model_name_guard_analysis.py` empareja por **palabra**, con el límite «no una letra», de modo que el nombre
suelto, el nombre con un guion detrás, con un dígito detrás y con un dígito delante se encuentran, y «propuso» no;
los prefijos de identificador siguen comparándose como subcadena, porque ahí el guion es parte de la forma buscada.
Y el hallazgo dice **qué y dónde**, con el fragmento alrededor: una guarda que sólo dice «hay algo» obliga a buscar
a mano.

**Y una lección de paso, cometida y corregida aquí mismo.** La primera redacción de este párrafo **citaba** la
familia entre comillas para explicar el falso positivo, y la guarda ya reparada la encontró —correctamente, porque
ahí sí era la palabra suelta—. No era un defecto de la guarda: era mío. `CLAUDE.md` prohíbe escribir la identidad
del modelo en los archivos del repositorio, y el ciclo anterior ya lo había resuelto llamándola «una de esas
subcadenas de cuatro letras». Describirla sin nombrarla es la forma correcta, y que la guarda lo detectara **es** la
prueba de que vigila.

Las tres guardas pasan por ahí. **No se acortó ninguna lista** y la frontera de la regla queda declarada y probada:
un nombre pegado a otras letras sin ningún límite no se encuentra por palabra, y la forma con guiones que un
identificador usa de verdad sí. Las dos formas concretas están en el código de prueba, no aquí.

**Pruebas que la fijan.** `test_model_name_guard.py` (22): cinco palabras castellanas que ya no disparan, **once
formas reales de nombre de modelo que sí disparan** —que es lo que impide que esto sea un agujero—, los secretos de
la lista larga (`api_key`, `password`, `BEGIN PRIVATE`), el hallazgo con su fragmento, el límite por dígito y por
guion, la forma anclada como subcadena y la frontera declarada. Las listas viven en el **código de prueba**, que es
donde ya vivían: lo que los documentos no pueden nombrar, la guarda sí tiene que nombrarlo para poder buscarlo.

**Medido tras la reparación:** los cinco archivos de guardas dan **74 aprobadas, 3 saltadas, 0 fallas**; las tres
saltadas son anteriores y por principio (un registro sellado no se regenera).

**Y un hallazgo que la reparación permitió medir, con una decisión detrás.** Con la guarda ya reparada se pasó por
**todos** los documentos de `docs/`: **13 archivos** tienen un hallazgo, y los **13** son el mismo nombre, el del
**proveedor de IA de la aplicación** en registros de procedencia de análisis de la propia app (rúbricas, informes,
imágenes). Eso **no** es una violación: `CLAUDE.md` prohíbe escribir la identidad del **asistente de código** y, en
el mismo apartado, **manda** conservar «modelo o proveedor cuando corresponda» de los análisis de IA de la
aplicación. Son dos reglas distintas con dos sentidos opuestos, y la lista de las guardas las mezcla en una sola
tupla.

Por eso **no** se añadió una guarda para todo el repositorio: con una sola lista marcaría como violación la
procedencia que la metodología exige conservar. En las tres guardas de ciclo la mezcla es inocua, porque sólo
escanean el texto de su propio ciclo, donde no aparece ninguna procedencia de la aplicación. **Separar las dos
listas —la prohibida y la obligatoria— y decidir si hace falta una guarda de repositorio completo es decisión
pendiente**, y los `0` hallazgos de las dos fuentes de verdad (registro de deuda y Decision File) se midieron con la
lista completa.

### TD-295 · La medición de `TD-227` nombra como vigentes dos concesiones **sustituidas** — **CERRADA (2026-12-22)**

Hallado al construir esta capa. `test_case_trajectories.certified_domain()` —la función con la que `TD-227` y
`TD-242` declaran «qué canales y qué órdenes nombra hoy una concesión certificada y publicada»— devuelve
`GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V3` y `GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V1` porque las
escribe como constantes (`pg.GRANT_ID_V3`, `neg.GRANT_ID`). Medido con la indirección del propio repositorio
(`test_grant_version.live`), las concesiones **vivas** son la **V9** de presión y la **V7** del vasopresor, y entre
las dos declaran **14** versiones sustituidas.

**Qué NO cambia.** El dominio, los casos y los entornos de las versiones vivas son los mismos que los de aquéllas
—`sbp`, `dbp`, `map`; los dos casos de hemorragia digestiva; sólo desarrollo—, así que **ninguna medición publicada
de `TD-227` o `TD-242` cambia de número**: lo que está mal es el **nombre** de la concesión que esas mediciones
citan, no su alcance. Y es exactamente lo que `TD-185` previene: decir «la vigente» escribiendo una constante de
versión envejece sin fallar. La guarda que existe (`test_phase3_amendment_5_rebind.py::test_r6`) persigue la
dirección contraria —nombrar la constante **viva**—, de modo que una constante ya envejecida no la dispara.

**Qué hizo esta línea.** No tocar aquélla: `published_grants()` resuelve la viva por la indirección, su testigo
rechaza una concesión sustituida con un control positivo, y el documento publicado nombra las vivas y **declara**
cuáles nombra todavía la medición anterior.

**Qué haría falta.** Cambiar `certified_domain()` para que resuelva la viva, y volver a generar el documento de
`TD-227` —que no imprime ningún identificador de concesión, así que sus bytes no cambian—. Es una línea de otro
ciclo y esta no la toca.

### Numeración de este ciclo

Estas seis entradas tomaron `TD-290` a `TD-295`, por encargo expreso (los rangos anteriores hasta `TD-263`
estaban ocupados y el encargo reserva `TD-290`–`TD-299` para esta línea). Si el merge encuentra otro uso de esos
números, hay que renumerar **estas** entradas, no las otras, según la regla que fijó `TD-199`. Las filas
`FD-PROV-01` a `FD-PROV-10` quedan propuestas en el Decision File.

**Cómo se cerró, al integrar esta línea (2026-12-22).** `certified_domain()` resuelve ahora la concesión vigente por
la indirección del propio repositorio (`test_grant_version.live`) en lugar de escribirla como constante, de modo que
nombra la versión 9 de presión y la 7 del vasopresor en vez de la 3 y la 1. `live()` falla cerrado si alguna vez
hubiera más de una versión sin sustituir, así que el nombre no puede volver a quedarse atrás en silencio.

**Lo que cambió y lo que no.** El alcance medido **no** cambió —mismos canales (`sbp`, `dbp`, `map`), mismos dos
casos, mismo entorno—: cambió el nombre que se cita. El documento publicado de `TD-227`
(`docs/PHASE3_CASE_TRAJECTORIES.md`) **no nombra ninguna concesión**, así que sus bytes no se movieron, comprobado
con su propia prueba de igualdad. Sí se movió la huella de la medición de esta línea
(`docs/PHASE3_PHYSIOLOGY_PROVENANCE.md`), que sí la cita: se regeneró con su generador, el mismo día y **antes de
cualquier revisión humana**, y la huella anterior queda nombrada al lado de la vigente en vez de reescribirse en
silencio. La prosa del generador decía «`TD-227` nombra todavía las versiones sustituidas»; regenerar sin tocarla
habría producido una frase que se contradecía a sí misma, así que la prosa también se corrigió.

**Pruebas que la fijan.** `test_phase3_case_trajectories.py::test_p4` (lo que se cita coincide con lo que la
indirección resuelve como vivo, y esa versión no está entre las sustituidas: **no** se exige «la versión 9», que
volvería a ser una constante), su control de que el módulo declara al menos dos versiones sustituidas —si no, el
control no mediría nada— y el control de que fuera de la concesión no se nombra ninguna. Y `::test_p2`, que ya
existía para exigir que el dominio se **lea** de las concesiones publicadas, pasa a compararse contra la vigente en
vez de contra la constante de la versión 1: era la propia prueba la que fijaba el nombre equivocado.
### TD-300 · Un invariante heredado llama violación a lo que fuera de la hemorragia digestiva no lo es — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_next_family_opportunity.py::test_f3`, rama `phase-3-cases`).
`development_trajectory.check_one_source_for_each_variable` compara la presión del núcleo con la de la sala y
clasifica la diferencia como `MECHANISM_VIOLATION` «en un minuto que la autoridad posee». En la intoxicación por
opioides **ninguna autoridad posee ninguna variable** —se lee de `runtime_pressure_grant` y `runtime_ne_grant`, no se
afirma—, de modo que su premisa no se sostiene: sobre las 18 trayectorias nuevas produce **8** violaciones, **0** de
ellas un defecto del mecanismo. Dos causas distintas: en 6, la sala llegó a un estado terminal y dejó de mostrar
presión mientras el núcleo sigue calculando la suya; en 2, los dos motores calculan la presión y no coinciden —la
dosis alta de naloxona sube la presión en la sala y no en el núcleo—.

**Qué se hizo aquí.** Requalificar el hallazgo en la capa de esta línea, con la concesión **leída**, publicando el
hallazgo entero y la razón al lado (`requalified_findings`). No se tocó `development_trajectory.py`.

**Por qué no se arregló en su archivo.** El digesto de ese archivo está **nombrado** en el registro sellado de la
etapa 3B (`GENERATING_CODE_AT_GENERATION` de `test_phase3_gi_stage3b.py`), y el encargo prohíbe tocar registros
sellados. Corregir la premisa allí es una decisión docente: `FD-CASES-08`.

### TD-301 · El mensaje de un invariante heredado nombra el perfil de GI en cualquier familia — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, mismas pruebas). `development_trajectory.check_common_variables_respond` publica, para
una variable que no se movió nunca, el texto «the shared mechanism is inert under the live GI profile». En las 18
trayectorias de la intoxicación por opioides ese mensaje aparece **52** veces y el perfil vivo **no** es el de la
hemorragia digestiva. El invariante acierta —esas variables no se mueven—; lo que no corresponde es el nombre del
perfil.

**Qué queda.** Es un texto, no una medición, y corregirlo mueve el mismo digesto que `TD-300` nombra. Queda abierta
con la misma razón y la misma decisión.

### TD-302 · El alcance medible de la intoxicación por opioides es de 20 minutos, no de 60 — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_next_family_opportunity.py::test_d4`). El horizonte de una intervención se mide
contra el mismo arribo **sin intervenir**, y en esta familia el curso sin tratar llega al minuto **20** y ahí el motor
deja de ejecutar turnos (`TERMINAL_NOT_EXECUTABLE`, con la limitación `resuscitation_not_modelled`). Las dos
intervenciones definitivas de la familia se siguen leyendo hasta el minuto **60**, y los minutos **25 a 60 no tienen
control con qué compararse**. Consecuencia concreta: el desvanecimiento de la reversión —que es la razón educativa
más fuerte de esta familia— se ve en las trayectorias y **no** es medible contra esperar.

**Lo que no es.** No es un defecto que se arregle alargando el curso sin tratar: el encargo prohíbe modificar la
fisiología para producir oportunidades. Qué control usar para medir más allá de ese minuto —si alguno— es una
decisión docente.

### TD-303 · La sombra de estas trayectorias se abrió con un linaje CANDIDATO — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `set_summary(...)['shadow_failures']`). Las 18 sesiones de sombra registran el mismo
fallo declarado al abrirse: `CoreLineageNotCertified`, «the live common core PHASE2_AMENDMENT_5 is not a certified
member of the core lineage: CANDIDATE», clasificado `MAPPING_GAP`. La sesión abre igual y entrega sus minutos. Es
**anterior** a esta línea —aparece con la vista previa y sin ella— y se publica porque un lector tiene que saber con
qué núcleo se midió.

**Qué queda.** Nada que esta línea pueda cerrar: depende de la certificación de la Enmienda 5.

### TD-304 · El ACS declara definitiva una clase que el lector congelado nunca emite — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_next_family_opportunity.py::test_d1`, `READS_AS_ANOTHER_CLASS`). Los seis casos
de ACS declaran `reperfusion_referral` entre sus acciones definitivas y el motor nombra esa clase, pero **ninguna**
regla de `family_parser.py` la emite: «Activate the cath lab for primary PCI.» se lee como un `consult` al servicio de
hemodinamia, y el motor trata las dos clases igual. La fila del horizonte lo dice en vez de llamar a la lectura por un
nombre que no tiene.

**Lo que no es.** No es un hueco de ejecución: la orden se ejecuta. Es una diferencia entre lo que la familia declara
y lo que el lector produce. Tocar el lector exige una sucesión declarada y una decisión docente, y esta línea no lo
toca.

### TD-305 · La capa de los planos no puede ver las trayectorias de otras familias — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_next_family_opportunity.py::test_b4`). `alternative_trajectories_already_run`
mide que hay **tres** familias con trayectorias corridas: la hemorragia digestiva (10 caminos, corridos **y
revisados**) y el edema pulmonar y la bradicardia (6 y 2 caminos, **corridos y no revisados**, de
`test_case_trajectories.TRAJECTORIES`). `test_case_opportunity_blueprint_analysis.declared_trajectories` devuelve
cero para toda familia que no sea `gi_bleed` por una condición escrita en el código, de modo que no vería esas
trayectorias aunque estuvieran revisadas.

**Qué se hizo aquí.** Nada sobre esa capa: el estado que su compuerta exige es «corridas **y** revisadas», y unas
trayectorias corridas y no revisadas no lo cumplen. Nombrar el estado intermedio cambiaría el significado de una
compuerta publicada: `FD-CASES-02`.

### Numeración de este ciclo

Estas seis entradas tomaron `TD-300` a `TD-305`, por indicación expresa del encargo. Si el merge encuentra otro uso de
esos números, hay que renumerar **estas** entradas, no las otras, según la regla que fijó `TD-199`. Las filas
`FD-CASES-01` a `FD-CASES-08` quedan propuestas en el Decision File.

### TD-310 · El grafo de llamadas no resuelve un método de un objeto — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_integration_cost_analysis.call_graph`). El grafo tiene **2691 nodos** y **7418
aristas** resueltas por nombre: una llamada a una función del propio módulo, una `m.f()` con `m` importado y una
`f()` que entró por `from m import f`. No resuelve una llamada a un método de un objeto (`self.f()`,
`store.save()`), ni a un valor guardado en una variable o en una tabla de despacho, ni a través de `getattr`. Los
almacenes de este repositorio son clases (`ManagementTraceStore`), así que sus escrituras entran al grafo por la
regla de los módulos `*_store.py` y no por sus llamadas.

**Qué significa.** El número de **dependientes** de cada sitio es una **cota inferior**, igual que el censo textual
de `TD-290` lo era del número de lectores. No cambia ningún nivel —los dependientes ordenan dentro de un nivel, no
lo definen— pero sí puede ordenar de menos dos sitios del mismo nivel.

**Qué se hizo aquí.** Declararlo en `GRAPH_LIMITS`, donde se usa, y probarlo con un control negativo
(`test_b3`): una llamada a un método no aparece en el grafo y la prueba lo afirma en vez de fingir que sí.

### TD-311 · «Pantalla» es alcance de imports, no «lo que el residente ve» — **ABIERTA (2026-12-22)**

**Qué se midió.** El criterio `pantalla` dice si el módulo está en el cierre de imports de alguna de las 21
pantallas reales: **225 módulos** del árbol lo están. Es una **cota superior** de «cambia lo que el residente ve»,
porque una vista que devuelve el valor heredado mientras no haya superposición no cambia ninguna pantalla —es
exactamente lo que `observable_view.py` hace hoy con `mental_status`, con `COMMON_VIEW_READERS` vacío—.

**Qué significa.** Los **69 sitios** de `N1_PANTALLA` no son 69 cambios de pantalla: son 69 sitios cuyo enrutado
exige comprobar el comportamiento real y no sólo las pruebas. Medir cuáles de ellos cambiarían de verdad un píxel
exige ejecutar la aplicación, que esta capa no hace.

**Qué se hizo aquí.** Decirlo donde se usa (`SCREEN_MEANS`), en el documento y en una prueba (`test_f2`).

### TD-312 · El dominio de presión sigue sin vista explícita, y la asimetría sigue en pie — **ABIERTA (2026-12-22)**

**Qué se midió.** Después de esta capa, los **0 lectores enrutados** del dominio de presión siguen en **0**
(`test_j3`), mientras `mental_status` —que ninguna autoridad escribe— tiene 5 lectores enrutados por
`observable_view.py`. La asimetría que `TD-290` nombró no se tocó: esta capa mide lo que costaría cerrarla y no la
cierra.

**Qué se hizo aquí.** Nada sobre los lectores. Escribir la vista explícita del dominio de presión y enrutar el
primer lote es la decisión docente de `FD-INTEG-03`, y el orden por el que empezaría está medido.

### TD-313 · La lista de nombres prohibidos empareja «llama» como palabra — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, al redactar `docs/PHASE3_INTEGRATION_COST.md`). La guarda de privacidad de
`test_model_name_guard_analysis.py` empareja **por palabra**, que es lo que arregló el falso positivo de «propuso».
Una lista que añadiera una familia de modelos cuyo nombre es además una palabra castellana corriente volvería a
dar falsos positivos: la frase «`record_management_trace(..., management_state_snapshot(state))` no **llama** al
lector, lo recibe» dispara una lista que la incluya. No es un defecto de la guarda: es un límite de cualquier lista
de palabras sueltas.

**Qué se hizo aquí.** No ampliar la lista: las pruebas de este ciclo usan `test_model_name_guard.LISTA` y
`LISTA_LARGA` tal como están, en vez de inventar una sexta copia con nombres añadidos. Si alguna vez hace falta
añadir un nombre que es palabra castellana, hay que anclarlo con su prefijo de identificador, como ya se hace
con los dos prefijos que `test_model_name_guard_analysis.PREFIJOS` declara.

*[2026-12-22, enmienda de esta misma entrada: esta frase **citaba los dos prefijos literalmente** y por eso la propia
guarda los encontraba aquí. Lo halló la primera certificación integral en el entorno de referencia (corrida
`51058552169`), que es la única que ejercita las tres guardas que leen este registro: `test_phase3_nr_ratification_records::test_r7`,
`test_phase3_tone_titration_records::test_r8` y `test_phase3_tone_ratification_records::test_r6`. Las tres
comparan por **subcadena** para los prefijos, que es correcto —ahí la subcadena ES la forma buscada—, así que el
defecto estaba en el texto, no en la guarda. La entrada queda nombrando la constante en vez de su contenido. No es
una regresión de la integración de hoy: el texto entró con `911d1e6` y el nivel 2 no cubre estos archivos.]*

### Numeración de este ciclo

Estas cuatro entradas tomaron `TD-310` a `TD-313`, dentro del rango `TD-310` a `TD-319` que el encargo reservó. Si
el merge encuentra otro uso de esos números, hay que renumerar **estas** entradas, no las otras, según la regla que
fijó `TD-199`. Las filas `FD-INTEG-01` a `FD-INTEG-09` quedan propuestas en el Decision File.

### TD-279 · La elección del intento activo no estaba especificada, y la unicidad tiene dos barreras, no una — **CERRADA (2026-12-22)**
**Qué pasaba.** `AccountStore.create_attempt` resolvía el encuentro abierto de un residente con

    SELECT id FROM mrs_attempts WHERE user_id = ? AND status = 'active' AND is_sandbox = 0

y `fetchone()`. **Sin `ORDER BY` y sin `LIMIT`.** Con una fila daba igual; con dos, el resultado quedaba al criterio
del motor y dos versiones podían devolver intentos distintos para la misma cuenta. Lo halló la investigación de
`TD-277` —no era su causa, que resultó ser `TD-278`— y el mandato del 2026-12-22 autorizó repararlo con tres
exigencias: selección determinista, semántica preservada y criterios de desempate explícitos, «sin ocultar una
violación del invariante de unicidad mediante la selección arbitraria de un intento».

**Lo que la reparación descubrió, y que cambia su sentido.** La unicidad **ya estaba en el esquema**:
`store_integrity.UNIQUE_KEYS` declara `mrs_active_resident_attempt`, un índice único parcial sobre
`mrs_attempts(user_id)` con `status = 'active' AND is_sandbox = 0`. En una base nueva, dos intentos activos de un
residente **no se pueden escribir**. La primera versión de `test_attempt_selection.py::test_c1` intentaba construir
ese estado con dos `INSERT` y moría con `IntegrityError`: **el defecto era de la prueba**, no de la tienda.

Pero el estado **sí es alcanzable**, por una puerta documentada y sólo por ella: `store_integrity.enforce` **no**
crea el índice sobre una base que ya repetía la clave, para que una base anterior al ciclo 10 siga abriendo; deja el
aviso en el log y `check_database.py --integrity` lista los repetidos. Esa base —y nada más que ésa— llega a
`create_attempt` con dos filas activas. Es exactamente el caso del mandato, y es el que la prueba reproduce quitando
el índice.

De modo que la unicidad tiene **dos barreras y cada una protege sola**: el índice, que impide escribir el estado, y
`create_attempt`, que al encontrarlo **lo dice** en vez de elegir.

**Cómo se cerró.** La consulta lee **todas** las filas activas con `ORDER BY created_at, id` y `fetchall()`. Con
exactamente una, la conducta es la de siempre. Con más de una se levanta `AccountError` con un mensaje que nombra el
estado —«more than one open encounter, which should not be possible»—, sin identificadores, y **no se escribe un
intento más**.

**Lo que no se afirma.** Con la regla «una o se avisa», el `ORDER BY` **no decide ningún resultado**: con una fila es
esa fila, y con dos se levanta el error. Lo que hace determinista la selección es la negativa a elegir, no el orden.
El orden queda igualmente escrito porque hace determinista *la lectura* y porque deja el criterio de desempate en la
consulta y no en el motor —el reloj de esta tabla son segundos enteros, así que el empate es posible—, que es lo que
el mandato pedía; pero decir que es lo que sostiene la garantía sería ir un paso más lejos de lo que el código hace.

**Pruebas que la fijan.** `test_attempt_selection.py` (17 pruebas: semántica preservada, orden y desempate escritos,
las dos barreras por separado, el control de que la puerta de `enforce` sigue abierta —si se cerrara, la rama de
`create_attempt` estaría protegiendo un estado inalcanzable y habría que decirlo—, y lo que la reparación no cambia)
y `test_attempt_selection_on_postgres.py` (creación, reanudación, persistencia entre instancias e integridad del
Management Trace sobre el motor de un piloto desplegado, que es donde el camino de escritura usa
`pg_advisory_xact_lock` y el índice parcial puede no haber llegado igual).

**Medido:** 136 pruebas, 0 fallas sobre los trece archivos del almacén de cuentas, el portal, la persistencia del
Trace y los permisos de rol.

**Dos supuestos míos que esta entrada corrige.** `status = "submitted"` no existe —`ATTEMPT_STATUSES` y el `CHECK`
de la tabla admiten `active`, `completed` y `abandoned`—; y la condición de etapa es
`int(challenge_id[1]) > training_year`, así que un residente de año 3 **sí** puede abrir `R3-01`: el límite está un
escalón más arriba de donde la prueba lo buscaba.

### TD-285 · El contenedor de referencia resolvía su intérprete a `sh`, y el primer paso moría en 40 ms — **CERRADA (2026-12-22)**
**Qué pasaba.** El trabajo `focalizada` pasó a correr dentro de `container: ubuntu:24.04` para ser el entorno de
referencia (glibc 2.39, CPython 3.11.18, PostgreSQL 16). En un trabajo con contenedor el ejecutor de GitHub resuelve
el intérprete por omisión **dentro de la imagen**, y en la corrida `51034061554` lo resolvió a `sh -e`. El primer
paso —el que instala git, PostgreSQL y las locales— empieza con `set -euo pipefail`, y `dash` no conoce
`-o pipefail`: murió con código 2 en 40 ms, antes de instalar nada. Como `actions/setup-python` quedó saltado, los
pasos de `if: always()` cayeron después con `python3: not found`, cinco veces seguidas, que es el ruido con el que
el fallo se presentaba.

**Cómo se cerró.** El intérprete se **declara** en vez de dejarlo a la imagen: `defaults.run.shell: bash` en el
trabajo. El primer paso es el único que corre antes de que ese intérprete exista con certeza, así que pide `shell: sh`
y su cuerpo es POSIX (`set -eu`, sin `pipefail`, sin tuberías), e instala `bash` explícitamente junto a lo demás.

**Lo que esta corrida midió de paso.** La imagen de `ubuntu-latest` es ya **ubuntu-26.04**. Es la segunda vez en el
ciclo que esa imagen se mueve bajo los pies de la certificación, y es la razón por la que el entorno de referencia se
fija con una imagen y una versión exacta de CPython en lugar de con el nombre `latest`.

**Lo que no se cerró con esto.** Que el contenedor **sea** el entorno de referencia sigue sin medirse: lo dirá la
corrida siguiente, cuando `test_numeric_reference.py::test_c1` **pase** en vez de omitirse. Hasta entonces el
contenedor está construido y no validado.

---

### TD-286 · El intérprete del contenedor arrancaba sin `ssl`, y pip culpaba al paquete — **CERRADA (2026-12-22)**
**Qué pasaba.** El CPython prefabricado que `actions/setup-python` deja en la caché de herramientas enlaza contra
bibliotecas del sistema que la imagen `ubuntu:24.04` mínima no trae. El intérprete arrancaba —y la huella numérica
pasaba: `es_la_referencia: true`, glibc 2.39—, pero **sin módulo `ssl`**. Pip no alcanzaba el índice y respondía

    ERROR: Could not find a version that satisfies the requirement altair==6.3.0 (from versions: none)

que **parece** un problema del paquete. No lo era: altair 6.3.0 existe en PyPI y está instalado en el entorno de
referencia. Dos líneas más arriba, el propio pip lo había dicho —«the ssl module in Python is not available»—, y esa
línea es la que importaba. Corrida `51038284905`.

**Por qué merece entrada.** Es el tercer defecto del mismo linaje en un día: una imagen mínima no es «la misma
distribución menos cosas que no importan». El intérprete por omisión se resolvió a `sh` (`TD-285`), `setup-python`
buscó `lsb_release` y después el binario `pip` de la caché de herramientas, y ahora la biblioteca de TLS. Los tres
dan síntomas que señalan a otra parte.

**Cómo se cerró.** Las bibliotecas se instalan con lo demás (`libssl3t64`, con `libssl3` de reserva, más `libffi8`,
`zlib1g`, `libbz2-1.0`, `liblzma5`, `libsqlite3-0`, `libncursesw6`, `libreadline8`), y el paso del intérprete pasa a
**fallar cerrado**: importa `ssl`, `sqlite3`, `zlib`, `lzma`, `bz2` y `ctypes`, imprime la versión de OpenSSL y
exige que `pip` responda. Un intérprete al que le falta un módulo de la biblioteca estándar **no es el entorno de
referencia**, y decirlo ahí evita que el síntoma mande a investigar al sitio equivocado.

**Lo que no cierra.** Que los siete archivos corran en la referencia sigue sin medirse: es lo que mide la corrida
siguiente.

---
## Ciclo `phase-4-physiology` · `MECH-D1` elegida y el costo de distribución con su referencia (2026-12-22)

Expediente: `docs/PHASE4_PHYSIOLOGY_MECHANISM_CHOICES.md`. Trayectorias para revisión:
`docs/PHASE4_PHYSIOLOGY_CANDIDATE_TRAJECTORIES.md`. Arneses: `test_physiology_mechanism_choices_analysis.py` y
`test_physiology_candidate_trajectories_analysis.py`; pruebas, `test_physiology_mechanism_choices.py` (**50**, verdes
con la vista previa de certificación). Las seis entradas de abajo son lo que esas mediciones dejaron **abierto**;
ninguna es un defecto introducido por este ciclo.

### TD-340 · La extremidad convectiva de la lectura cerebral está muda en las diez corridas — **ABIERTA (2026-12-22)**

**Qué se midió** (`why_the_composition_rule_stays_open`). La disponibilidad cerebral candidata nunca baja del límite
normal de la Enmienda 2 en **ningún** minuto de **ninguna** de las diez corridas certificadas: la carga convectiva vale
**0,000000** en las 610. Toda la lectura cerebral candidata descansa, hoy, en la extremidad **difusiva**.

**Qué significa.** Las tres reglas de composición publicadas —`WORST_OF_BOTH`, `BOTH_REQUIRED` y `CONVECTIVE_ONLY`— no
se pueden comparar sobre material donde una de las dos extremidades es constante: `CONVECTIVE_ONLY` devuelve 0 en todas
las corridas por construcción y `BOTH_REQUIRED` también. Es la misma observación que la revisión preliminar de E4 hizo
desde otro lado («el canal neurológico compartido vale cero en las veinte»), medida aquí sobre la lectura candidata.

**Qué se hizo aquí.** Declararlo donde se usa y probarlo (`test_e2`), y **no** elegir la regla de composición por una
comparación que el material no sostiene.

*[2026-12-22, ciclo `phase-5-mech`: **la pregunta queda contestada y esta entrada reemplazada por `TD-383`.** La mudez
es de la **regla de reserva vasodilatadora**, no del material: sobre 2700 puntos de sonda declarados la extremidad
convectiva es positiva en **29**, todos bajo `EXHAUSTED_BELOW_LIMIT` —la única de las tres que el núcleo declara
monótona en shock— y todos en `gi_bleed_57m`. Lo que se midió aquí sigue siendo cierto tal como está escrito: con la
regla de reserva por omisión la convectiva vale 0,000000 en las 610.]*

### TD-341 · La rampa difusiva satura con el uso completo de la reserva, y ese tramo no tiene ancla clínica — **ABIERTA (2026-12-22)**

**Qué se midió.** Con la lectura elegida de `MECH-D1`, un tejido que extrae al límite de su reserva (2,5 veces lo
normal) tiene una PO2 de extremo capilar en el límite crítico y la rampa la lee como fallo difusivo **total** (1,0).
Compuesta por `WORST_OF_BOTH`, `acs_70f_left_main` y `pulmonary_embolism_61m` saldrían en la categoría **más profunda**
desde el minuto 1, mientras el propio núcleo los lee en **0** y en **1**. La saturación arterial sola, en el segundo,
sólo da 0,1442.

**Qué significa.** Extraer al límite de la reserva es **compensación**, no fallo, y la rampa no distingue las dos
cosas. La **dirección** de `MECH-D1` —que la extracción realizada cuenta— queda decidida por fisiología; la **magnitud**
de este tramo necesita un ancla clínica que ninguna trayectoria da. Parte de la explicación es `TD-343`: las dos
corridas llegan con un déficit declarado, así que el techo viene de su arribo.

**Qué se hizo aquí.** Medirlo, declararlo (`THE_DIRECTION_IS_DECIDABLE_BY_PHYSIOLOGY_AND_THE_RAMP_MAGNITUDE_IS_NOT`),
probarlo (`test_e3`) y **no** mover ningún corte ni recalibrar la rampa. Las dos trayectorias van en el paquete de
revisión para que la pregunta se conteste sobre pacientes.

*[2026-12-22, ciclo `phase-5-mech`: **sigue abierta y queda estrechada.** Con el enrutado elegido allí —la extremidad
difusiva **agrava y nunca inicia**— el tramo saturado ya no alcanza a ningún paciente que compense con margen: la
lectura candidata vale 1,000000 **sólo** donde el déficit funcional efectivo es positivo, que son el ACS de tronco y
la embolia de 61 años. Lo que sigue sin ancla es exactamente lo mismo que decía esta entrada —contra qué PO2 de
extremo capilar se mide la gravedad de una extracción máxima—, pero ya no sobre 120 minutos de compensación sino sólo
sobre los 122 de esas dos corridas.]*

### TD-342 · Cinco de las seis señales agudas del núcleo no se pueden mapear hoy — **ABIERTA (2026-12-22)**

**Qué se midió** (`multifactor_consciousness`). El núcleo declara **seis** señales agudas de estrés cerebral y el
perfil comprometido no mapea **ninguna**: el estrés agudo vale 0 en los 610 minutos. De las seis, **dos** (`acidemia`
e `hypercapnia`) son `UNAVAILABLE` en los 610 minutos porque el pH y la PaCO2 vienen del cierre respiratorio, que estas
trayectorias no pasan; **tres** (`cerebral_hypoperfusion`, `hypoxaemia`, `hypoglycaemia`) quedan `UNMAPPED` porque su
mapeo exige una magnitud clínica que no se deriva de nada que el núcleo ya calcule.

**Qué significa.** La vía multifactorial **existe y no está parametrizada**, y sólo **una** de las seis se puede mapear
sin elegir nada (el déficit de oxígeno, que ya viene en la escala de deterioro). Mapear las otras tres es calibración
clínica: la de la hipoperfusión tocaría de lado la región de testigos del límite inferior de autorregulación, que no
tiene ninguno elegido, y la de la hipoglucemia es una decisión ya abierta en otro ciclo.

**Qué se hizo aquí.** Mapear **una** y declarar las cinco restantes señal a señal, con la razón de cada una
(`WHY_THE_OTHERS_ARE_NOT_MAPPED`) y probado (`test_d4`).

### TD-343 · Dos de las diez corridas llegan ya por debajo de su propio basal y ningún caso lo declara — **ABIERTA (2026-12-22)**

**Qué se midió** (`the_arrival_is_not_always_the_baseline`). Devolviéndole al estado de arribo la saturación de su
propia ancla —de modo que lo único que puede quedar positivo es la capacidad convectiva—, `acs_70f_left_main` y
`pulmonary_embolism_61m` leen **1,000000** en el arribo, con `arrival_delivery_ratio` **0,34** y `arrival_oxygen_debt`
**20,0**. Las otras ocho leen **0,000000**, con la entrega en 1,00 y sin deuda.

**Qué significa.** La rampa lee 0 en el basal **fisiológico** del paciente por construcción, pero el **arribo** de un
caso no es necesariamente su basal, y eso no está dicho en ninguna parte del núcleo. Un caso que llega con la capacidad
convectiva por debajo de su basal llega **ya** con lectura difusiva, y eso es estado previo al encuentro, no algo que
el encuentro produjo. Es la propiedad que `D0` nombró desde el otro lado.

**Qué se hizo aquí.** Medirlo sobre las diez corridas, separarlo de las invariantes —no es una violación de ninguna— y
probarlo (`test_c3`, `test_g4`). No se declaró ninguna severidad de llegada: eso es una propiedad del caso.

### TD-344 · La segunda entrada del cortocircuito existe y ninguna familia migrada la ejercita — **ABIERTA (2026-12-22)**

**Qué se midió** (`the_vasodilatory_slot`). `AuxiliaryState.vasodilatory_burden` —la única coordenada distributiva que
el núcleo declara, con su propia ancla de arribo— vale **0,0 en las diez corridas**, y su lector
(`vasodilatory_burden_to_tone_gain`) está **UNSET en los seis** perfiles.

**Qué significa.** La función publicada de `W4` dice que la vasodilatación empeora la distribución «por la otra
entrada», y esa entrada no tiene dónde ejercitarse: elegirle una magnitud sería fisiología que ninguna familia migrada
ejercita. La recomendación de la encuesta de alcance se sostiene desde este lado: **la familia distributiva (anafilaxia,
sepsis) viene antes que su magnitud.**

**Qué se hizo aquí.** Declararla como hueco con `chosen_value = None`, medir por qué no se llena y probarlo
(`test_f6`). Y dejar dicho que no duplica la vía del tono: es **una** coordenada con **dos** consecuencias en unidades
distintas, que nunca se suman.

### TD-345 · La comprobación de «no impone una presentación» se apoya en una sola ancla en ocho de las diez corridas — **ABIERTA (2026-12-22)**

**Qué se midió** (`no_invariant_fixes_a_field_value`). De los veinte arribos perturbados —dos anclas observables por
corrida—, **12 se midieron** y **8 fueron rechazados** por el propio núcleo, los ocho con el mismo motivo: «an intrinsic
sinus rate needs a sinus arrival at the observed HR». Sólo las dos corridas de la hemorragia digestiva aceptan la
perturbación de la frecuencia cardíaca de arribo.

**Qué significa.** El criterio operativo —una invariante que exigiera cierto valor fallaría al mover el arribo— queda
probado con **dos** anclas en dos corridas y con **una** en las otras ocho. Es una cota: en esas ocho, lo que se
comprueba es que las invariantes no dependen de la **saturación** de arribo, no que no dependan de ningún valor.
Ampliarlo exige construir arribos sintéticos admisibles, que es otro arnés.

**Qué se hizo aquí.** Registrar los rechazos **como rechazos**, con su motivo, en vez de contarlos como «sin efecto», y
probarlo (`test_g3`).

### Numeración de este ciclo

Estas seis entradas tomaron `TD-340` a `TD-345`, dentro del rango `TD-340` a `TD-349` que el encargo reservó. Si el
merge encuentra otro uso de esos números, hay que renumerar **estas** entradas, no las otras, según la regla que fijó
`TD-199`. Las filas `FD-MECH2-01` a `FD-MECH2-10` quedan propuestas en el Decision File.
---

## Ciclo `phase-4-reasoning` · la secuencia consolidada (2026-12-22)

Las cuatro entradas de abajo salen de `docs/PHASE3_REASONING_CONSOLIDATION.md` (`FD-REAS2-01` a `FD-REAS2-10`).
`TD-331` se **reparó** en este ciclo; las otras tres quedan abiertas y ninguna se puede cerrar sin una decisión
docente o sin encuentros reales. Este ciclo además dejó nota fechada en `TD-280`, `TD-281` y `TD-282`, que son las
tres deudas que el encargo autorizó resolver: de cada una se cerró la parte que no exige decisión docente y se dice
cuál sigue abierta.

### TD-330 · El identificador de la revisión cuenta decisiones ejecutadas, y en el material real eso no se nota — **ABIERTA (2026-12-22) · la regla ya vive en una hoja; la aplicación sigue siendo un tercer sitio**

> **Nota del 2026-12-22 (ciclo `phase-5-reasoning`, `FD-REAS3-14`).** El obstáculo que esta deuda nombraba —«ligarlas exige que la aplicación declare esa lista en un sitio que una lectura pueda leer sin importar `app`»— está resuelto a medias: `retrospective_capture.EXECUTED_STATUSES` y `decision_number` son esa hoja sin dependencias, y una prueba las confronta con la línea literal de `app.py`. Lo que falta es que la **aplicación** la lea en vez de reescribirla, que es la decisión de arquitectura. Ver `TD-410`.

**Lo medido.** `decision-{n}` y `decisions-{a}-{b}` los compone `app._review_prompt_records` enumerando los eventos
con `execution_status` en `{executed, terminal_locked}`: el número es el de la **decisión ejecutada**, no el del paso
del registro. En los **tres** encuentros con palabras de alguien todos los turnos se ejecutaron, así que los dos
números coinciden y una lectura que los confundiera habría parecido correcta. Con el primer turno no ejecutado
(sonda de `test_c2`), `decision-1` es el **paso 2**.

**Lo que se hizo.** `reflection_linked_to_its_decision` resuelve contra los pasos ejecutados, nombra de dónde sale
esa regla y **dice** si en ese registro los dos números coinciden.

**Por qué sigue siendo deuda.** La regla vive en dos sitios que nadie liga: el que compone el identificador
(`app`) y el que lo resuelve (esta lectura). Si alguna vez cambia el conjunto de estados que la revisión enumera,
nada hace fallar a la segunda. Ligarlas exige que la aplicación declare esa lista en un sitio que una lectura pueda
leer sin importar `app` —hoy `app` arrastra Streamlit—, y eso es una decisión de arquitectura.

### TD-331 · La revisión posterior no siempre se guarda por campo, y la lectura reventaba — **CERRADA (2026-12-22)**

**El defecto.** `test_reasoning_adaptation_analysis.answers_of` hacía `dict(stored.get(review_id) or {})` dando por
hecho que cada identificador guarda un diccionario de campos. Un intento del propio repositorio guarda una **sola
cadena** bajo el identificador (`test_curricular_gap_closure::test_h3`), y la lectura moría con
`ValueError: dictionary update sequence element #0 has length 1; 2 is required`. `curricular_behaviors.reflection_of`
heredó el mismo supuesto al distinguir las respuestas por pregunta.

**La reparación.** En los dos sitios: una respuesta que no viene por campo se conserva **citada y sin pregunta**
—decir a cuál de las cuatro contesta sería adivinarlo—, con el tiempo verbal sin clasificar, con su clase de
limitación (mecanismo de captura) y contada aparte
(`answers_the_attempt_stored_without_naming_a_question`). La compuerta la rechaza por
`THE_APPLICATION_DECLARES_NO_REVIEW_QUESTION_FOR_THIS_FIELD`, que es la razón exacta y no una genérica.

**Lo que no se hizo.** No se uniformó el almacén: un intento ya guardado sigue como está, y uniformarlo tocaría
registros de intentos.

### TD-332 · La única comparación escrita del material real está en la casilla que pide otra cosa — **ABIERTA (2026-12-22) · ya hay otra casilla; sigue sin usarse**

> **Nota del 2026-12-22 (ciclo `phase-5-reasoning`, `FD-REAS3-03` a `FD-REAS3-07`).** Medido campo por campo y frase por frase: de las **cinco** preguntas que el encuentro pone en pantalla mientras corre, **ninguna** pregunta por lo que ya pasó, y de las **10** frases escritas en una entrada posterior **2** enuncian lo observado, **2** se refieren a haberlo visto y **1** compara, todas en casillas que pedían otra cosa. Esa es la razón medida por la que hacía falta una casilla, y por la que hace falta **una**. Sigue abierta mientras no haya una comparación escrita **en** ella.

**Lo medido.** De los **3** tramos con palabras de alguien, **1** lleva una comparación escrita y está dentro de
`expected_effect` del paso posterior —la casilla que el encuentro pide **antes** de actuar—, no en ninguna casilla
que mire hacia atrás. Otro tramo lleva palabras que nombran lo que el encuentro mostró («…which is what the response
just told me») dentro de la casilla de la **prioridad** de la decisión nueva.

**Lo que esto significa.** La mejor captura posible hoy consiste en leer dentro de casillas que piden otra cosa, y
por eso la lectura por texto se cuenta aparte y lo no contado se cita. Refina `TD-280` y `TD-282`: mientras el
encuentro no tenga dónde decir qué vio, toda captura de la comparación es una lectura de una casilla ajena.

### TD-333 · El léxico de la comparación es grande y el material real lo ejercita poco — **ABIERTA (2026-12-22)**

**Lo medido.** **52** frases declaradas (18 + 15 de los dos lados y 7 + 12 de las dos tablas de diferencia) y
**7** ejercitadas por el material real, todas en inglés. Las **26** entradas en español no las puede ejercitar
ningún encuentro real de hoy, porque el único con palabras escritas en la página y los dos que el motor jugó están
en inglés.

**Por qué se declara y no se recorta.** Recortar las frases en español dejaría la lectura sin cubrir el idioma en
que está el repositorio y en que escribirá un residente del piloto; rellenarlas con sondas presentaría una frase
construida como si fuera material real. Se declara, con su cifra, y la decide quien amplíe el material. Continúa la
misma observación de `TD-284`.

### Numeración de este ciclo

Estas cuatro entradas tomaron `TD-330` a `TD-333`, dentro del rango `TD-330` a `TD-339` que el encargo reservó. Si
el merge encuentra otro uso de esos números, hay que renumerar **estas** entradas, no las otras, según la regla que
fijó `TD-199`. Las filas `FD-REAS2-01` a `FD-REAS2-10` quedan propuestas en el Decision File.
### TD-350 · La consciencia de la sala sí acompaña a la presión, tarde y en un solo caso — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_r2_01_opportunity_analysis.vasopressor_against_waiting`, sobre el registro
sellado `GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_2`). Con el vasopresor como única intervención, en las
dieciséis lecturas de los dos casos, el relleno capilar, la frecuencia cardíaca y la respiratoria son **idénticos** a
no intervenir, y la presión sistólica gana entre 10 y 18 mmHg. La consciencia **no** se comporta igual: en el varón
de 57 años la sala muestra al paciente del vasopresor despierto y al de no intervenir somnoliento desde el minuto
**75**, y en la mujer de 72 años en **ningún** minuto.

**Por qué importa, y a quién.** A la redacción de la oportunidad de `R2-01`. La medición ya publicada en
`docs/PHASE3_PHYSIOLOGY_PROVENANCE.md` §3 llega al minuto 60 y dice —correctamente a ese alcance— que los cuatro
indicadores quedan idénticos; el registro almacenado llega al 120 y ahí la consciencia se separa. No hay
contradicción entre las dos: hay dos alcances. Declarar la oportunidad «sobre las dos horas» sin decirlo sería
afirmar de los 120 minutos lo que sólo vale de los 60.

**Qué haría falta.** Una decisión docente sobre la redacción: acotar la oportunidad a la primera hora, declararla
sobre las dos con la diferencia dicha, o declararla por caso. Esta línea no la toma y no recalibra nada.

### TD-351 · El fallo de linaje de la sombra depende de la vista previa, y la deuda anterior lo decía a medias — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, al construir `docs/revision/PHASE4_OPIOID_REVIEW_SET.json`, sobre las cuatro
combinaciones de la vista previa de certificación). El fallo `CoreLineageNotCertified` que la sesión de sombra de
esta familia registra al abrirse aparece **sin nada**, **con la variable sola** y **con el plugin solo**, y **no**
aparece con las dos. `TD-303` lo describe como que aparece «con la vista previa y sin ella», que es cierto de la
variable sola y **no** lo es cuando el plugin de pytest también está cargado. No es un error de la vista previa:
pedirla dos veces es exactamente su contrato. Es la descripción la que estaba incompleta.

**Consecuencia concreta, y cómo se resolvió aquí.** Un registro generado bajo una condición y regenerado bajo la
otra difiere, y la diferencia no es un defecto de ninguno de los dos. El registro de las dieciocho trayectorias
**declara** la condición bajo la que se midió (`generated_under`) y una prueba comprueba que una regeneración bajo
la otra difiere **exactamente** en cinco rutas —el fallo de linaje, los dos campos de la condición, el digesto de
los datos de origen y el sello— y en ninguna otra. Si la diferencia tocara una serie, un arribo o un título, esa
prueba lo diría.

**Qué queda.** Corregir el texto de `TD-303` mueve una entrada ya publicada de este mismo registro y no se hace
aquí; queda dicho dónde está la imprecisión y con qué medición.

### TD-352 · La región de descongestión del edema no es observable dentro del encuentro — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_edema_r1_04_analysis.witnesses_at`). Con la terapia descongestiva en el minuto
0 —que es lo que hacen las trayectorias de `R1-04`— los tres testigos de la región (`LOW` 0,0025, `CENTER_REFERENCE`
0,005, `HIGH` 0,01 por minuto) dan **una** lectura distinta de **tres**: son indistinguibles, porque la terapia nunca
baja el agua pulmonar por debajo de la congestión de llegada y al minuto 0 no hay nada por encima de ella. Con la
terapia en el minuto 30 son **dos** de **tres**: sólo `LOW` se separa. La ordenación por dosis que el núcleo sí
demuestra está medida a **180** minutos (`management_generalization_record.MEASURED['edema']`) y el encuentro tiene
**60**.

**Lo que no es.** No es algo que se arregle alargando el encuentro ni eligiendo un testigo: el mandato prohíbe
expresamente mover la fisiología para producir oportunidades educativas, y elegir un testigo es una decisión
docente que nadie ha tomado. Tampoco dice que la región esté mal: dice a qué horizonte no se ve.

**Qué haría falta.** Una decisión docente sobre si el ciclo de `R1-04` debe poder distinguir la dosis dentro del
encuentro, y si para eso se elige un punto de la región o se cambia el alcance. Ninguna de las dos se toma aquí.

### TD-353 · Ninguna familia candidata pasa a la vez las dos medidas publicadas — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_family_priorities_analysis.priority`). Ordenadas por las vías comunes que mueven
sus propias órdenes —el criterio que esta etapa puede aprovechar—, las dos familias que quedan en la cola son el
síndrome coronario agudo (6 vías) y la embolia pulmonar (5). Son **exactamente** las dos que la compuerta medida de
la secuencia única ya rechazaba: 0 y 1 cursos del mismo arribo que la sala distingue, contra el mínimo de 2
(`docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md` §3). Las otras seis familias con vías comunes citadas o no tienen
adaptador de sombra, o su matriz las midió sin ninguna vía, o ya se consolidaron en este ciclo.

**Por qué importa.** Mover muchas vías del núcleo y ofrecer dos cursos distinguibles en la pantalla no es lo mismo, y
hoy ninguna familia candidata hace las dos cosas. Una familia que no ofrece dos cursos distinguibles no tiene qué
comparar en la lectura del cuadro completo que esta etapa pide, por muchas vías comunes que mueva.

**Qué haría falta.** Las dos decisiones que ya estaban nombradas y siguen sin tomarse: qué se hace con las familias
que la compuerta medida rechaza (`FD-CASES-06`, `TD-226`) y cuál de las dos compuertas es la de registro
(`FD-CASES-05`). Esta línea no elige ninguna familia y no abre ninguna a la sombra.

### Numeración de este ciclo

Estas cuatro entradas tomaron `TD-350` a `TD-353`, dentro del rango `TD-350` a `TD-359` que el encargo reservó. Si el
merge encuentra otro uso de esos números, hay que renumerar **estas** entradas, no las otras, según la regla que fijó
`TD-199`. Las filas `FD-FAM2-01` a `FD-FAM2-05` quedan propuestas en el Decision File.
### TD-360 · La recopilación publicada de Interna / Hospital Medicine es anterior a la separación — **ABIERTA (2026-12-22)**

**Qué pasa.** `docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md` reúne los cinco documentos candidatos y propone **una** tabla
de mapeo para las dos especialidades, con una sola columna de competencia. Desde `FD-CURR4-02` son **dos**
declaraciones, con dos documentos y dos estados, y la atribución de cada candidato a su especialidad la calcula el
arnés (`specialty_of_candidate`) leyendo esa misma tabla. El documento publicado no se editó: es el registro de lo
que se recopiló el 2026-12-19 y el contrato de versionado de registros dice que una representación nueva es un
registro **sucesor**, no una corrección.

**Lo que esto no es.** No es un error de la recopilación ni de la separación: las dos dicen lo que midieron el día que
lo midieron. Y no bloquea nada, porque el arnés lee la tabla y reparte los candidatos sin tocarla.

**Lo que sí es.** Que quien lea sólo el documento de diciembre verá una especialidad donde el registro declara dos, y
que la tabla de mapeo inversa de su §3 sigue siendo de las dos a la vez.

**Qué haría falta.** Una decisión docente sobre si se emite un registro sucesor de la recopilación, con los candidatos
repartidos y una tabla de mapeo por especialidad, o si basta con que el arnés y
`docs/PHASE4_CURRICULUM_SPECIALTY_SEPARATION.md` lo digan. Esta línea no emitió ningún sucesor.

### TD-361 · Una decisión de aprobación sigue viajando dentro del diccionario del programa — **ABIERTA (2026-12-22)**

**Qué pasa.** `FD-CURR4-05` cerró `TD-251`: `curricular_registry.approval_of` ya no se cree un campo `approval`
suelto y exige la decisión que lo concede, con sus cinco campos, su fecha con forma, la evidencia que su nivel pide y
el alcance nombrando a **ese** programa. Pero esa decisión sigue siendo un **diccionario que el llamador trae**: no hay
almacén de decisiones docentes, ni firma, ni nada que diga que la decisión existió fuera del proceso. Quien construya
un diccionario con una decisión bien formada obtiene el nivel.

**Lo que esto no es.** No es la ruta que `TD-251` nombraba: aquella se abría con **un campo**, y ésta exige el mismo
registro que la escalera de seis etapas exige de una decisión suya. Las dos rutas piden hoy lo mismo, que era el punto.

**2026-12-28 (`TD-539`), medido: la última frase no era exacta, y el residuo es más estrecho.**
`test_approval_routes_equivalence.py` (25 pruebas, sólo lectura) compara las dos rutas sobre material real:

- **Una decisión bien formada, sola, NO concede nada a ningún programa publicado.** Los tres —Urgencia, Interna y
  Hospital Medicine— llevan `approval = "NOT_APPROVED_FOR_ASSESSMENT"`, que **está** entre los niveles, de modo que la
  regla «una pretensión en desacuerdo con su decisión no concede nada» lo deja en cero. **Forjar un nivel pide dos
  ediciones coordinadas, no una**: la decisión y el campo. El residuo existe y es más estrecho de lo escrito.
- **La escalera pide MÁS, en dos cosas**: evidencia **propia de cada etapa** —la primera exige `behaviors_bound`,
  `behaviors_declared` y `gaps_declared`, y las seis no piden lo mismo— y el **escalón**: la etapa nombrada no se abre
  si las anteriores no están concedidas, y con cinco concedidas la sexta sigue cerrada. `approval_of` no tiene
  escalón: una decisión da el nivel más alto directamente. Así que **«las dos rutas piden hoy lo mismo» no es exacto**:
  coinciden en los cinco campos comunes y la escalera añade dos exigencias.
- **La diferencia de fondo, que es el modelo de la reparación**: la decisión de la escalera es un **tipo que valida al
  construirse** —una decisión mal formada **ni siquiera llega a existir**—, mientras que la del registro es un
  **diccionario sin tipo** que se construye igual y que la lectura se limita a ignorar. Las dos fallan cerrado; una lo
  hace antes.

Dónde viven las decisiones docentes, y si hacen falta firma o almacén, sigue siendo decisión de arquitectura y
gobernanza: **no se construyó ninguno**, y el arnés comprueba que el registro publicado queda sin aprobación y la
escalera con sus seis etapas sin conceder.

**Lo que sí es.** Que la garantía es «una decisión con la forma de una decisión», no «una decisión que alguien firmó».
La escalera tiene el mismo límite: `Decision` también se construye en memoria.

**Qué haría falta.** Una decisión docente sobre si las decisiones curriculares se persisten —dónde, con qué firma y con
qué política institucional— antes de que cualquier lectura curricular se muestre en una pantalla. La política de
retención y de datos sigue pendiente por indicación expresa, y esta entrada va con ella.

### TD-362 · El alcance de uso de desarrollo no corresponde a ninguna de las seis etapas — **ABIERTA (2026-12-22)**

**Qué pasa.** La decisión docente del 2026-12-22 autoriza el marco de Urgencia para «desarrollo formativo, casos
sintéticos y demostraciones docentes» y dice de sí misma que no es aprobación como instrumento de evaluación sumativa.
Eso se registró como un **alcance de uso** (`DEVELOPMENT_FORMATIVE_USE`), no como una etapa: la etapa 4 pregunta si una
lectura curricular puede mostrarse **junto a un encuentro**, su público aquí excluye a los residentes, y concederla
exigiría además la 2 —ningún caso del banco declara una oportunidad para ninguna competencia de este programa— y la 3
—la revisión curricular está preparada y nadie la ha hecho—. Las seis siguen `NOT_GRANTED`.

**Lo que esto no es.** No es una etapa concedida en silencio ni una séptima etapa inventada: la escalera sigue con seis
y con ninguna abierta, y una prueba lo mide.

**Lo que sí es.** Que el repositorio tiene ahora tres vocabularios de permiso —el estado del documento, los tres
niveles de aprobación y las seis etapas— más este alcance, y que la correspondencia entre ellos cubre **2 de 6**.

**Qué haría falta.** Una decisión docente: si este alcance **es** la etapa 4 restringida a un público de desarrollo
—y entonces qué evidencia se escribe para la 2 y la 3—, o si es lo que es, un permiso de trabajo previo a la escalera.
Esta línea no la toma.

### TD-363 · La composición de un caso sintético está acotada por el material revisado de su familia — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_synthetic_case_generation.py`). Las cinco compuertas de coherencia
(`voz`, `antecedentes`, `pronombre`, `consciencia`, `lateralidad`) rechazan composiciones construidas a propósito, una
por compuerta. Sobre la familia de la neumonía, que tiene **dos** casos revisados, la consecuencia es concreta: la
historia del varón de 83 años la cuenta su hija y la de la mujer de 46 la cuenta la paciente, así que **la historia del
candidato sale casi entera de un solo caso**; su examen respiratorio es del lado contrario al de los estudios del
candidato y su examen neurológico describe a un paciente somnoliento. Lo único que cruza es el examen abdominal, porque
el examen es la voz de quien explora.

**Lo que esto no es.** No es un defecto de las compuertas: cada rechazo evita un paciente que no podría existir. Y no es
un defecto de los casos del banco.

**Lo que sí es.** Que un candidato sintético puede diferir en el **paciente** y en la **llegada**, y no en la historia,
mientras la familia tenga dos casos con voces de narración distintas. Ampliar la variedad exige más material revisado o
escribir frases nuevas, que es **autoría clínica** y no composición.

**Qué haría falta.** Una decisión docente: autorizar la redacción de frases nuevas para una familia —con su revisión
clínica—, o aceptar que los candidatos de una familia varían en paciente y fisiología de llegada. Esta línea no escribió
ninguna frase clínica nueva.

### TD-364 · La coherencia comprueba un solo par hallazgo-llegada — **ABIERTA (2026-12-22)**

**Qué pasa.** La capa de coherencia comprueba que el examen neurológico reusado venga de un caso con el **mismo**
estado mental declarado, porque el material de la familia demostró que ese par hace falta. No comprueba los demás: que
un hallazgo respiratorio reusado concuerde con la frecuencia respiratoria o el trabajo respiratorio declarados, que un
hallazgo cardíaco concuerde con la frecuencia, o que la apariencia concuerde con la perfusión.

**Lo que esto no es.** No es una afirmación de que el candidato generado sea incoherente en esos pares: su llegada está
dentro de la envolvente de la familia y su material viene de casos de esa familia.

**Lo que sí es.** Que la coherencia **general** entre hallazgos y valores de llegada es lo que mira una revisión
clínica, y esta capa no la sustituye. El propio resultado lo dice en el campo `what_it_cannot_check`.

**Qué haría falta.** Decidir si se declara un par por cada dimensión observable —lo que exige, para cada una, saber qué
frase del examen la describe— o si la revisión clínica del caso candidato es la que lo cubre. Lo segundo es lo que el
flujo de seis etapas ya prevé.

### TD-365 · El caso candidato no llega a ninguna pantalla, y no hay ruta para que una persona docente lo revise — **ABIERTA (2026-12-22)**

**Qué se midió.** El caso generado no está en `clinical_cases.FAMILIES`, no es un candidato de revisión, no está en el
banco de evaluación y `variant_by_id` **levanta** al pedírselo: ninguna pantalla puede abrirlo. Eso es lo que el encargo
pide —«no autorices automáticamente casos para residentes»— y a la vez significa que **ninguna persona docente puede
verlo en el simulador**.

**Lo que esto no es.** No es un bloqueo del arnés: el caso, su narrativa, su fisiología con procedencia y sus tres
trayectorias corridas se pueden leer enteros desde el informe del módulo.

**Lo que sí es.** Que la ruta que el repositorio ya tiene para «composiciones a la espera de revisión docente»
—`clinical_cases.review_candidates`, que el entorno de revisión abre con `allow_review_candidates`— exigiría **editar
`clinical_cases.py`** y haría aparecer un caso sin validación clínica en una lista que una persona docente ve. Eso es un
cambio de pantalla y una decisión docente, y esta línea no lo hizo.

**Qué haría falta.** Una decisión docente sobre si los candidatos sintéticos entran por esa ruta —con su rótulo, su
estado y su aislamiento— o si la revisión se hace fuera del simulador, sobre el informe.

### TD-366 · Trayectorias corridas y no revisadas, otra vez, y la compuerta de los planos sigue exigiendo las dos cosas — **ABIERTA (2026-12-22)**

**Qué pasa.** Las tres trayectorias del candidato se corrieron por la ruta real y **ninguna persona docente las ha
mirado**, así que su estado es `RUN_ON_THIS_CANDIDATE_AND_NOT_REVIEWED_BY_FACULTY`. La capa de los planos exige
«corridas **y** revisadas» para llegar a `COMPLETE_BLUEPRINT_NOT_A_CASE`, y además su función de trayectorias declaradas
devuelve cero para toda familia que no sea `gi_bleed` (`TD-305`). Doble consecuencia: estas corridas **no** completan
ningún plano, y tampoco lo harían si se revisaran, porque fueron sobre un caso **sintético** y no sobre los casos del
banco de la familia.

**Lo que esto no es.** No es una contradicción con `FD-CASES-02` ni con `TD-253`: es el mismo estado que aquéllas
nombraron, ahora con una familia más y con un caso que no está en el banco.

**Lo que sí es.** Que «ofrece oportunidades auténticas» sigue demostrado sólo donde la etapa 3B corrió y revisó caminos,
y que esta línea añade material para una revisión docente de la neumonía sin convertirlo en un estado del catálogo.

**Qué haría falta.** Una decisión docente sobre si una revisión de estas tres trayectorias cuenta para algo, y sobre si
la capa de los planos debe distinguir «corridas y no revisadas» como estado propio. Esta línea no tocó esa capa.

### TD-367 · Un documento generado que cualquier módulo raíz nuevo invalida — **ABIERTA (2026-12-22)**

**Qué pasó.** `test_integration_cost.py::test_k1` exige que `docs/PHASE3_INTEGRATION_COST.md` sea **byte por byte** lo
que produce `render_all()`. Los cuatro módulos raíz nuevos de esta línea —los dos arneses y sus dos archivos de
prueba— movieron el grafo de llamadas de **2691 nodos y 7418 aristas** a **2698 y 7434**, y la tabla de las nueve
compuertas pasó de dos programas a tres. El documento se **regeneró** con la misma función que lo produjo, y las
nueve compuertas siguen cerradas.

**Lo que esto no es.** No es un registro sellado: los sellados viven en `docs/revision/` y ninguno se tocó. Y no es
un cambio de medición: es la misma medición sobre un árbol que tiene cuatro archivos más.

**Lo que sí es.** Que ese documento se invalida con **cualquier** módulo raíz nuevo, incluso un arnés de prueba que
la aplicación no ejecuta, y que quien lo regenere mueve números publicados el día anterior sin que nada del coste de
integración haya cambiado de verdad.

**Qué haría falta.** Decidir si el documento se regenera en cada cambio —como se hizo hoy—, si los conteos del grafo
salen del cuerpo del documento a un anexo, o si la prueba compara sólo las partes que no dependen del tamaño del
árbol. Esta línea regeneró y no cambió la prueba.

### Numeración de este ciclo

Estas ocho entradas tomaron `TD-360` a `TD-367`, dentro del rango `TD-360` a `TD-369` que el encargo reservó. Si el
merge encuentra otro uso de esos números, hay que renumerar **estas** entradas, no las otras, según la regla que fijó
`TD-199`. Las filas `FD-CURR4-01` a `FD-CURR4-15` quedan propuestas en el Decision File.
### TD-320 · El orden de coste y el orden de ejecución no son el mismo orden — **ABIERTA (2026-12-22)**

**Qué se midió.** Corriendo la aplicación con un perfilador sobre dos encuentros completos, de los 67 sitios de
`N1_PANTALLA` sólo **dos** se ejecutan: `resuscitation_room.py::monitor_html` (25 y 29 llamadas) y
`encounter_generator.py::generate_encounter` (una). Los cuatro primeros del orden publicado —el grupo A de este
lote— no se ejecutan ninguno. De los 119 sitios de cualquier nivel, un encuentro de hemorragia digestiva ejecuta
**20**, concentrados en `family_engine.py` (sellado), los dos lectores de la persistencia y el sitio más caro del
árbol.

**Qué se hizo aquí.** Añadir el grupo B al lote para que la comprobación de pantalla no fuera vacía, y decirlo. **No**
se añadió la ejecución como criterio de la medición de coste: hacerlo es cambiar aquella capa, y de qué sale el
segundo lote es `FD-ROUTE-10`, una decisión docente.

### TD-321 · Un lector que recibe el observable no puede conocer su procedencia — **ABIERTA (2026-12-22)**

**Qué se midió.** `resuscitation_room.py::monitor_html(o, ...)` recibe el **observable** y no el estado, así que la
vista no puede leer el ancla de procedencia durable y responde siempre el motor heredado. Enrutarlo da la vista
—quién pide el valor, y con qué nombre— pero no la procedencia.

**Qué se hizo aquí.** Declararlo en `physiology_view.READERS_WITHOUT_THE_STATE`, con una prueba que comprueba las dos
caras: con el estado la vista sí reconoce el minuto comprometido de la autoridad; con el observable responde
heredado. Cambiar la firma de un lector de la pantalla es una decisión arquitectónica (`FD-ROUTE-09`).

### TD-322 · Dos censos publicados se movieron porque el árbol se movió — **CERRADA (2026-12-22)**

**Qué se midió.** Enrutar un lector le quita el subíndice con el que leía el campo, así que los censos de
`docs/PHASE3_INTEGRATION_COST.md` y `docs/PHASE3_PHYSIOLOGY_PROVENANCE.md` dejan de contarlo: los sitios bajaron de
121 a **118** —tres desaparecieron y dos de los cinco enrutados siguen contando, porque la **escritura** en el campo
vivo también es un subíndice y esa medida cuenta nodos, no contextos de lectura— y las lecturas textuales, de 445 a
431.

**Qué se hizo aquí.** Regenerar los dos documentos **con sus propios arneses**, que es el mecanismo que esas capas
tienen para que un cambio de medición no pase inadvertido, y fijar las huellas nuevas dejando nombradas las
anteriores. Tres cifras escritas a mano que el enrutado volvió falsas se **derivaron**: los dos ceros de lectores
enrutados y la frase que comparaba los dos censos («un módulo y tres lecturas»). Lo que esas pruebas protegían
—que ningún lector quede enrutado sin estar declarado— se sigue comprobando, ahora contra la vista que los declara.

### TD-323 · La auditoría de lectores empareja por texto, también en prosa — **CERRADA (2026-12-22)**

**Qué se midió.** La auditoría de los lectores de la palabra de la consciencia escanea el árbol por coincidencia
textual, así que una **mención en prosa** del nombre de ese campo en la cabecera de `physiology_view` apareció en su
inventario como un sitio sin clasificar y rompió dos guardas. Es el mismo límite que `TD-313` registró para la lista
de nombres prohibidos: una lista de palabras sueltas no distingue el código de la prosa.

**Qué se hizo aquí.** No clasificar el paquete como un mecanismo de aquel campo —no lo es, no lo lee—, sino nombrar
`observable_view.FIELD` en vez del literal, y **decir en la propia cabecera por qué**. Ninguna guarda se tocó.

### Numeración de este ciclo

Estas cuatro entradas tomaron `TD-320` a `TD-323`, dentro del rango `TD-320` a `TD-329` que el encargo reservó. Si
el merge encuentra otro uso de esos números, hay que renumerar **estas** entradas, no las otras, según la regla que
fijó `TD-199`. Las filas `FD-ROUTE-01` a `FD-ROUTE-10` quedan propuestas en el Decision File.

### TD-430 · Nada impide que una prueba nueva vuelva a anclarse a `local-data/` — **CERRADA (2026-12-22)**

**Qué se midió.** Cinco regresiones del informe (`test_report_regressions.py`) sólo pasaban en una máquina que
tuviera `local-data/demo_2026-09-22/management_trace_payload.json`, que es un encuentro real y por metodología no se
commitea. En un checkout limpio `test_report_contract.saved_payload()` caía al payload sintético, cuyo
`record_findings.order_stages` devuelve `{"requested": [], "reported": [], "awaiting": [], "not_performed": []}`, y
las cinco fallaban con listas vacías. Medido en `75c6d06` y en `d584aa9`: **5 de 8**, idénticas, así que no era una
regresión de ningún cambio. La primera certificación integral en el entorno de referencia fue la primera corrida que
las ejercitó sin los datos.

**Qué se hizo aquí.** Las cinco construyen ahora, desde el payload compartido, la traza que su propio defecto
necesita, y pasan con los datos presentes y ausentes. Lo que **no** se hizo es impedir que vuelva a ocurrir: no hay
ninguna guarda que prohíba a un módulo de pruebas nuevo leer `local-data/` y degradar en silencio cuando no está.
Una prueba así se ve verde en todas partes y no protege nada en ninguna; el censo de hoy es el de `TD-432`.

**Cerrada el mismo día, con `test_local_data_anchoring.py` (4 pruebas).** Dos barreras, y cada una protege sola:
el **censo** de módulos de prueba que nombran la carpeta tiene que ser exactamente el declarado —con el motivo de
cada uno, y con «depende del CONTENIDO» reservado a uno solo—, y el módulo que sí depende del contenido tiene que
traer su **reemplazo sintético**, con la lectura del encuentro real guardada tras una comprobación de existencia.
Se añade una tercera comprobación barata: que la carpeta siga ignorada y que no haya ni un archivo suyo en el árbol
de git, porque si llegara a commitearse la guarda no serviría de nada y además sería una fuga de datos reales.
**Dos mutaciones** lo comprueban, revertidas una a una: un módulo de prueba nuevo que nombra la carpeta sin
declararse → `test_a1`; quitar la caída al sintético → `test_b1`. **No prohíbe leer la carpeta**, que para tres
módulos es legítimo —usan la ruta como cadena—: prohíbe hacerlo **en silencio**. `TD-431` y `TD-432` siguen
abiertas: son sobre lo que el payload sintético representa y sobre que la rama de los datos reales no se puede
verificar en CI, no sobre el anclaje.

### TD-431 · El payload sintético no representa un encuentro, sólo su estructura — **ABIERTA (2026-12-22)**

**Qué se midió.** `synthetic_payload()` repite seis veces un mismo paso —`learner_input` genérico, una sola acción
de fluido, sin `interpreted_action`, sin diagnósticos, sin soporte— porque se escribió para el **contrato** del
informe (estructura, truncado, saltos de página, procedencia), que no depende del encuentro. Cuatro descriptores del
stand-in son además constantes por construcción (presión diastólica, SpO₂, relleno capilar y alertness), de modo que
`record_findings.inert_observables` ya los marcaba inertes antes de este cambio.

**Qué se hizo aquí.** Dos constructores le dan exactamente la evidencia que los cinco defectos leen: estudios
pedidos, un resultado que llega después con su propia toma de muestra, una orden de sonda cuya frase del motor no es
una medición, y soporte ventilatorio seguido de un descriptor que no se mueve. Sigue sin representar un encuentro:
no hay destino, ni interconsulta, ni medicamentos, ni resultados no modelados, así que cualquier defecto futuro
sobre esos caminos volverá a necesitar su propio constructor. Los valores son **sintéticos de desarrollo** y están
declarados como tales en el módulo: ni validados clínicamente, ni calibrados, ni aprobados.

### TD-432 · Con los datos privados presentes, cinco regresiones prueban otro encuentro — **ABIERTA (2026-12-22)**

**Qué se midió.** El camino de los datos presentes y el del stand-in no ejercitan el mismo registro: las mismas cinco
aserciones se evalúan sobre dos trazas distintas según la máquina. En el repositorio, **cuatro** módulos de pruebas
nombran `local-data/` —`test_report_contract.py`, `test_batch_credentials.py`, `test_validation_readiness.py` y
`test_validation_corpus.py`—; sólo el primero dependía de su **contenido**. Los otros tres usan la ruta como cadena
en aserciones sobre lo que se ignora o se rechaza, y sus **38** pruebas pasan sin los datos (medido).

**Qué se hizo aquí.** Se conservó el camino de los datos presentes —cuando el encuentro guardado existe se lee tal
como se grabó y no se le escribe nada— y se comprobó por simulación, escribiendo bajo `local-data/` (ignorado, nunca
commiteado) un encuentro guardado que no es el stand-in y volviendo a correr las 20 pruebas. Lo que queda abierto es
que la rama de los datos reales **no se puede verificar en CI** y que, si ese encuentro dejara de registrar lo que
las cinco leen, fallarían sólo en esa máquina.

### TD-433 · La mordida de dos defectos del informe se solapa — **ABIERTA (2026-12-22)**

**Qué se midió.** Las cinco pruebas muerden: cinco mutaciones que reintroducen cada defecto hacen fallar su prueba
(medido, una por una). Pero la primera —no listar en «3 · WHAT YOU ORDERED» el estudio pedido aquí— hace fallar
**dos**: la suya y la del resultado que llega después, que cuenta menciones de «Lactate requested» y pasa de 2 a 0.
Las otras cuatro mutaciones fallan sólo en su prueba.

**Qué se hizo aquí.** Nada: las aserciones no se tocaron, porque medir el conteo de menciones es exactamente lo que
protege el defecto de la orden duplicada. Queda registrado que un diagnóstico por mordida no distingue esos dos
defectos y que, si en el futuro se quiere distinguirlos, hay que separar la lectura del número de menciones de la
lectura de que el estudio aparezca.

### TD-434 · La frase del motor sobre la sonda vive copiada en dos pruebas — **ABIERTA (2026-12-22)**

**Qué se midió.** `CATHETER_NARRATIVE` en `test_report_contract.py` y el mismo literal en `test_record_findings.py`
son copias textuales de `family_engine._SUPPORT_ORDERS["urinary_catheter"]`. Es deliberado —la frase sobre la orina
tiene que ser la que el motor realmente escribe, no una inventada— pero es una copia: si el motor la cambia, las dos
fixtures quedan viejas sin que nada lo diga.

**Qué se hizo aquí.** Se copió verbatim y se dijo en el módulo de dónde sale. No se importó el nombre privado del
motor desde una prueba del informe, que acoplaría la fixture a un detalle interno de `family_engine.py`. El acople
está parcialmente cubierto por otro lado: `record_findings._NO_URINE` tiene que seguir reconociendo esa frase, y
`test_record_findings.py` falla si deja de hacerlo.

### Numeración de este ciclo

Estas cinco entradas tomaron `TD-430` a `TD-434`, el rango que el encargo reservó. Si el merge encuentra otro uso de
esos números, hay que renumerar **estas** entradas, no las otras, según la regla que fijó `TD-199`. Las filas
`FD-REP5-01` a `FD-REP5-05` quedan propuestas en el Decision File.

---

## Deuda del cierre de la certificación integral (2026-12-22) — `phase-5-certfix`

### TD-445 · La exención del revisor de salida no alcanzaba al JUnit XML — **CERRADA (2026-12-22)**

*Renumerada de `TD-433` a `TD-445` al integrar: el ciclo del informe ya había tomado `TD-433` el mismo día, en otra rama. El commit que la escribió (`c4a1eb0`, rama `phase-5-certfix`) la nombra `TD-433`; no se reescribe la historia de git y queda dicho aquí, que es donde se busca.*

**Qué se midió.** El fragmento 8 de la certificación `51084603984` corrió **2 367 pruebas con 0 fallas, 0 errores y
0 omisiones** y el trabajo quedó en **rojo**. La falla no era de ninguna prueba: el paso que revisa que los
resultados no expongan credenciales informó un hallazgo en `test_faculty_portal.xml`, `token=private…`, que es el
**nombre** de una prueba que verifica precisamente que ese URL se **rechace**
(`test_public_pdf_url_rejects_credentials_and_private_query_parameters[https://example.org/?token=private]`).

**Por qué la exención de `TD-192` no bastaba.** Se escribió sobre el **manifiesto**, donde una prueba se nombra
`archivo.py::test_x[caso]`, y exige `::` en la palabra. En un JUnit XML la misma prueba se nombra en **dos
atributos** y **ninguno lleva `::`**: `classname="test_faculty_portal"` y `name="test_…[…]"`. El comentario del
propio revisor ya decía, del 2026-12-21, que incluir los corchetes «partía `[token=private]` en una palabra sin
`::`»; lo que no se vio es que en el XML no hay `::` **en ningún caso**.

**Qué se hizo.** La exención se extiende a **ese sitio y a ninguno más**: el atributo tiene que llamarse `name` o
`classname` y su valor tiene que empezar por `test_`. Serie P de `test_revisar_salida.py`, con el XML real del
fragmento 8 y **cuatro contrapruebas** que siguen siendo hallazgo —otro atributo del mismo caso, un nombre que no
empieza por `test_`, el contenido del elemento y el atributo del archivo— más la comprobación de que una credencial
inequívoca (PEM, GitHub, AWS, OpenAI) **no la exime** ningún nombre de prueba. 34 pruebas del revisor y 120 con el
ejecutor y el portal.

**Lo que no se tocó.** Ni los patrones, ni el umbral, ni la lista de dominios reservados, ni el comportamiento del
revisor en ningún otro archivo. El paso sigue fallando cerrado ante una credencial real esté donde esté.

**Declarado, no descubierto.** La exención del **correo** usa el mismo auxiliar, así que una dirección real dentro
del nombre de una prueba tampoco es un hallazgo —exactamente como ya ocurría en el manifiesto, y por la razón que el
propio revisor declara: el nombre viene de código revisado—. Un correo **suelto** en el XML sí lo es. Queda fijado
en `test_p4` para que, si alguna vez se decide que un nombre de prueba tampoco puede llevar un correo real, se
cambie en los dos sitios a la vez y no en uno solo.

---

## Ciclo `phase-5-mech` · los siete mecanismos comunes, `F-1` y `F-2` (2026-12-22)

Las ocho entradas de abajo salen de `docs/PHASE4_PHYSIOLOGY_COMMON_MECHANISMS.md` (`FD-MECH3-01` a `FD-MECH3-17`).
Este ciclo además deja **nota fechada** en `TD-340` —cuya pregunta queda contestada y reemplazada— y estrecha
`TD-341`, que sigue abierta pero ya sólo sobre los minutos con déficit positivo. Ninguna de las ocho se puede cerrar
sin una decisión docente o sin material que hoy no existe.

### TD-380 · «Extracción requerida» nombra dos cantidades distintas, con dos números — **ABIERTA (2026-12-22)**

**Qué se midió** (`the_required_extraction_has_two_readers`). El balance de oxígeno del núcleo
(`derived.oxygen_balance`) calcula la extracción requerida como `demanda / entrega efectiva`, y la rampa difusiva
(`test_core_cerebral_oxygen.end_capillary_saturation`) como `demanda / capacidad convectiva`, donde la capacidad tiene
la saturación **dividida fuera** para volver a ponerla en el eje arterial. Sobre las 610 filas: **difieren en 360
minutos**, la de la rampa es mayor en 87 y la del balance en 273, con una brecha máxima de **0,148062**
(`pulmonary_embolism_61m`). **Desacuerdos al cruzar la reserva: 0.**

**Qué significa.** Las dos lecturas son defendibles y la diferencia es **deliberada**; lo que no es defendible es que
se llamen igual. Que los 0 desacuerdos en el umbral sostengan el veredicto de la partición del ciclo anterior es
suerte del material, no una identidad: en cuanto una familia migrada tenga una saturación de arribo distinta o un
régimen de flujo distinto, las dos pueden cruzar la reserva en minutos distintos y la partición dejaría de ser exacta
sin que nada lo avise. Cualquier lectura futura que cruce las dos estaría comparando dos cantidades bajo una etiqueta.

**Qué se hizo aquí.** Medirlo, declararlo en el documento y en la cabecera del arnés, nombrar las dos por separado en
el código del ciclo (`required_extraction` del canal contra `ramp_required_extraction`) y **no** unificarlas:
unificarlas exige decidir si la saturación entra en la capacidad o en la entrega, que es fisiología del núcleo.

### TD-381 · La demanda metabólica no se mueve en ningún minuto de ninguna corrida — **ABIERTA (2026-12-22)**

**Qué se midió** (`the_seven_are_seven`). La primera de las siete cantidades del encargo difiere de la basal de su
caso en **0 de los 610 minutos**: ninguna de las diez corridas declara un factor de demanda.

**Qué significa.** El numerador de todas las demás es constante, así que **toda** la variación de las otras seis viene
del denominador. Tres consecuencias: la fiebre, el trabajo respiratorio y la agitación —que son demanda y no
entrega— son fisiología que ninguna familia migrada ejercita; cualquier mecanismo que se valide sobre este material no
queda validado para una demanda que sube; y tres parejas de la matriz de sucesos coinciden **por vacío**
(`demanda · entrega`, `demanda · reserva disponible`, `entrega · reserva disponible`), porque ninguna de las dos es
nunca positiva.

**Qué se hizo aquí.** Contar las coincidencias por vacío **aparte** y no como hallazgo —que es el defecto que un ciclo
anterior encontró en los once invariantes de la etapa 3B—, y declarar la demanda como una cantidad **sin nada que
leer** en vez de como una cantidad estable.

### TD-382 · El agotamiento de la compensación no tiene dueño en el núcleo, y no se le puede dar uno desde fuera — **ABIERTA (2026-12-22)**

**Qué se midió.** De las siete cantidades del encargo, **seis** tienen dueño en `clinical_core/` y **una** no lo tiene
en ninguna parte: el agotamiento de la compensación. Este ciclo la construye fuera, como
`(utilizada − 1) / (reserva − 1)`, y mide que **no es una coordenada nueva**: comparte suceso con la extracción
utilizada en los **488** minutos en que está definida, con **0** desacuerdos.

**Qué significa.** Lo que aporta sobre la extracción utilizada es la **normalización** —1,1594 de extracción es el
10,6 % de una reserva de 2,5 y el 64 % de una de 1,25—, y eso es exactamente lo que hace falta para distinguir «está
compensando» de «está al límite». Pero mientras viva fuera del núcleo, ninguna capa puede leerla: ni la señal aguda,
ni el tono, ni la consciencia. Darle dueño es **editar `clinical_core/`**, con su enmienda, su digesto, su reversión y
su certificación, y por eso no cabe en el carril de «candidato fuera del núcleo».

**Qué se hizo aquí.** Construirla fuera, declararla **escala y no coordenada**, probar que no se le suma nada y dejar
los **122** minutos en que no está definida como `None` y no como 0 —porque un paciente sin margen no ha gastado el
0 % de su margen—.

### TD-383 · La regla de composición no se puede elegir antes que la regla de reserva vasodilatadora — **ABIERTA (2026-12-22)**

**Qué se midió** (`when_the_convective_limb_speaks`). Recorriendo las **tres** reglas de reserva vasodilatadora × los
**tres** testigos de la Enmienda 2 × las **diez** corridas × **tres** estados declarados × los **diez** puntos de la
sonda de desaturación publicada —**2700** puntos—, la extremidad convectiva es positiva en **29**, **todos** en
`gi_bleed_57m` y **sólo** bajo `EXHAUSTED_BELOW_LIMIT`, con la disponibilidad cerebral bajando hasta **0,545937**. En
**28** de esos 29 la que manda en `WORST_OF_BOTH` sigue siendo la difusiva; en 1 empatan; `BOTH_REQUIRED` es positiva
en los 29.

**Qué significa.** La mudez que `TD-340` registró es de la **regla**, no del material: `EXHAUSTED_BELOW_LIMIT` es la
única de las tres que el propio núcleo declara monótona en el paciente en shock, y bajo las otras dos desaturar
**sube** la disponibilidad cerebral. Por tanto la regla de composición tiene una **dependencia** aguas arriba, y
elegirla antes sería elegirla sobre una extremidad que la regla de reserva apaga.

**Qué se hizo aquí.** Contestar la pregunta de `TD-340` —que queda **reemplazada** por ésta—, dejar
`CHOSEN_COMPOSITION_RULE` y `CHOSEN_RESERVE_RULE` en `None`, y escribir el orden de la decisión docente: primero la
reserva vasodilatadora, después la composición.

### TD-384 · Las dos salidas de la reserva de extracción de GI son excluyentes, y la palanca está en otro sitio — **ABIERTA (2026-12-22)**

**Qué se midió** (`the_gi_reserve_and_the_tone_gain`, `what_the_arrival_delivery_would_have_to_be`). Cuatro reservas ×
dos ganancias de tono, sobre copias locales de prueba de las dos corridas: **ninguna celda deja vivos los dos canales**
de compensación. Con la reserva neutra de 1,0 y la ganancia de las otras cinco familias, el tono sube la PAM al minuto
60 de **53,91** a **57,55** y empeora el déficit de **0,178141** a **0,201929** y la deuda de **5,2787** a **6,0353**.
Con cualquier reserva por encima de **1,216754** el déficit, la deuda y la señal aguda valen **0 en los 61 minutos** y
el canal del tono queda muerto. Un déficit residual con reserva 2,5 exigiría una entrega por debajo de **0,40** y el
curso no baja de **0,821859**.

**Qué significa.** `F-2` no es «declarar la reserva o dejarla neutra»: es elegir **cuál de los dos canales** queda
vivo, y ninguna de las dos opciones da el cuadro que las otras cinco familias sí tienen. La palanca que lo daría es la
**entrega de llegada** —la severidad de llegada, `D0`—, no la reserva. Con el perfil publicado, dar a esta familia la
reserva de las otras cinco dejaría a una persona con PAM 54, lactato 4,4 y relleno 5,7 s **sin un solo déficit de
oxígeno** para el núcleo común.

**Qué se hizo aquí.** Medir el par completo en vez de la reserva sola, dejar `CHOSEN_GI_RESERVE` y
`CHOSEN_GI_TONE_GAIN` en `None`, y someter a decisión docente el **orden** (`D0` antes que la reserva) en vez de un
valor. El intercambio presión-contra-déficit del canal del tono queda medido por primera vez en esta familia.

### TD-385 · En la familia con autoridad viva el tono sólo sube porque un fármaco lo escribe — **ABIERTA (2026-12-22)**

**Qué se midió** (`the_four_on_the_published_courses`, `the_four_stay_four`). El perfil con el que se corren los cursos
publicados de `W4` lleva `deficit_to_tone_gain = 0.0`: sin tratar, el tono se queda en **1,000** durante los 120
minutos de los tres llenados; con norepinefrina llega a **1,200**. En el material certificado el tono sólo pasa del de
llegada en **2 de las 10 corridas** (118 minutos), la fracción nutritiva no baja de **0,979523** y el término regional
**no añade un solo minuto de déficit** que la lectura global no tenga ya.

**Qué significa.** Todo el costo de distribución que `W4` mide en esta familia es **costo de una intervención**, nunca
de una compensación espontánea: un paciente con el mismo shock y sin vasopresor no paga ninguno. Y en las ocho
corridas en que el tono no se mueve, la comprobación de que las cuatro cantidades siguen separadas **no tiene nada que
leer**: se sostiene trivialmente porque la fracción vale 1.

**Qué se hizo aquí.** Declararlo junto a los números de `W4` para que no se lea como más de lo que es, medir la
separación sobre los cursos publicados —donde sí hay vasopresor y sí se ve— y comprobar que los cursos **sólo** se
recalculan con la vista previa de certificación puesta, porque el soporte de tono exige un núcleo activo certificado y
el activo de este árbol sigue `CANDIDATE`.

### TD-386 · La separación de las cuatro cantidades de la distribución es condicional al movimiento del tono — **ABIERTA (2026-12-22)**

**Qué se midió** (`the_separation_only_exists_while_the_tone_moves`). Aplicando al propio `W4` la prohibición del
encargo —«no dupliques una misma carga o coordenada»— sobre los cursos publicados: en los **tres** cursos **sin
tratar**, donde el tono no se mueve en ningún minuto, **3** de las 6 parejas tienen cociente **fijo** durante todo el
curso (`presión/flujo = 65,333`, `presión/regional = 65,333`, `flujo/regional = 1,0`); en los **tres** cursos con
vasopresor, **0** en el curso entero pero **3** en los **90** minutos en que el tono ya está asentado
(`presión/flujo = 78,4`, `presión/regional = 83,888`, `flujo/regional = 1,07`).

**Qué significa.** `presión = flujo × tono` y `perfusión regional = flujo × f(tono)`, así que con el tono **quieto**
tres de las cuatro cantidades son el mismo número escalado por tres constantes y no llevan información independiente.
La única que se mantiene independiente es la **entrega de oxígeno**, porque lleva hemoglobina y saturación, que no
pasan por el tono. No invalida `W4` —el costo de distribución existe y se paga **mientras** el tono cambia—, pero sí
significa que la comprobación de «las cuatro siguen siendo cuatro» sobre las diez corridas se sostiene **porque el
tono se mueve en dos de ellas**, y que presentar la perfusión regional como una cantidad aparte en una pantalla o en
una traza sería, en régimen estacionario, presentar el flujo sistémico por una constante.

**Qué se hizo aquí.** Medirlo, reescribir `J7` para que diga lo que de verdad comprueba —«mientras el tono se
mueva»—, añadir `J9` para la condicionalidad, y declararlo en el documento y en el paquete de revisión al lado de los
números de `W4`, en vez de taparlo con un veredicto de las diez corridas.

### TD-387 · Encender el canal del tono en la hemorragia digestiva BAJA la frecuencia cardíaca — **ABIERTA (2026-12-22)**

**Qué se midió** (`the_tone_pairing_consequence`). Con la reserva de extracción donde está (1,0) y la ganancia de
déficit a tono de las otras cinco familias (0,5), al minuto 60: la PAM sube **+3,64 mmHg** en el varón de 57 años y
**+4,12** en la mujer de 72, el relleno capilar sube **+0,10 s**, el lactato **+0,007**, el déficit funcional efectivo
**+0,023788**, la carga reversible **+0,756659** — y la frecuencia cardíaca **BAJA 1,22 lpm** en los dos casos. El
nivel de consciencia no cambia y el agotamiento de la compensación sigue indefinido.

**Qué significa.** Mejor presión es **menos empuje barorreflejo**, así que la única palanca disponible hoy para
encender el canal del tono en esta familia mueve la frecuencia cardíaca en la dirección **contraria** a la que `C-D1`
pide. La decisión clínica de GI sobre la frecuencia cardíaca y la de encender el canal del tono **no son
independientes**: tomarlas por separado puede dejar un cuadro peor que el de hoy. Y la mejora de presión tiene su
precio en la deuda, un **14 %** más al minuto 60, que es el costo declarado de la poscarga haciendo su trabajo.

**Qué se hizo aquí.** Medir la consecuencia **entera** —presión, frecuencia, relleno, lactato, déficit, deuda y
consciencia— en vez de informar sólo la presión, que habría sido pedir la magnitud aislada que el encargo prohíbe; y
declarar el par como **selección provisional de desarrollo**, en copias locales de prueba, sin cambiar ningún perfil y
sin que nada lo lea.

### Numeración de este ciclo

Estas ocho entradas tomaron `TD-380` a `TD-387`, dentro del rango `TD-380` a `TD-389` que el encargo reservó. Si el
merge encuentra otro uso de esos números, hay que renumerar **estas** entradas, no las otras, según la regla que fijó
`TD-199`. Las filas `FD-MECH3-01` a `FD-MECH3-15` quedan propuestas en el Decision File.
### TD-390 · La resedación del opioide es representable y ninguna orden la alcanza — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `phase5_families.opioid_prolonged`). La resedación se compone con escritores
**certificados** del núcleo y **sin una sola magnitud nueva**: es `OpioidCentralDepression` declarado dos veces con las
ventanas que el propio núcleo ya declara (`RECURRENCE`) más el antagonista con su `stop`. Y ninguna orden la alcanza:
el mapeo certificado construye **una** reversión con **una** tasa comprometida, **no lee** la dosis ni la vía
(`OpioidAdapter.NOT_READ`), declara la segunda dosis y la infusión como huecos, y **no existe** una orden que detenga
la reversión.

**Por qué importa.** Lo que falta no es fisiología sino un mapeo, y la diferencia decide qué hay que resolver: mapear
una suspensión o una duración de la naloxona exige decidir qué parte de su farmacología entra en el modelo —la dosis,
la vía, la vida media—, que es una decisión docente, no una pieza que escribir.

**Qué haría falta.** Esa decisión. Mientras tanto, la resedación se puede medir en el núcleo fuera de línea y **no** se
puede provocar desde la pantalla.

### TD-391 · El piso neurológico del arribo impide que una recuperación reversible se vea — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `phase5_families.hypoglycaemia.floor_blocks_recovery`). En los tres casos de la
hipoglucemia, con la glucemia corregida y la carga del sustrato de vuelta en **cero**, la tabla aprobada de la sala lee
«alerta» en **55** de los 61 minutos y el núcleo en **0**. La causa es el término estático del máximo con que el núcleo
compone la consciencia: `primary_neurologic` incluye `ARRIVAL_FLOOR[nivel de consciencia del arribo]` —0,25 para los dos
somnolientos y 0,50 para la obnubilada—, y ese piso no baja en el encuentro.

**Lo que no es.** No es un defecto de la capa que lo midió, que no toca ningún corte, ni una afirmación de que el piso
esté mal: para una **lesión neurológica primaria**, que es para lo que se escribió, es exactamente lo que debe hacer.

**Lo que sí es.** Que el núcleo no distingue hoy un nivel de consciencia de arribo que es una **lesión** de uno que es
un **síntoma reversible**, y que en la familia cuyo sentido educativo es la reversibilidad eso vuelve la recuperación
inobservable en la lectura del núcleo, aunque el mecanismo se corrija del todo.

**Y la sensibilidad lo confirma por el otro lado.** Entre la mitad y el doble de la magnitud reutilizada hay de **96** a
**143** mg/dL de diferencia en la glucemia final, con **tres** lecturas distintas en la pantalla, y **una sola** lectura
de consciencia: la misma categoría en los tres testigos y en los tres casos. Hoy, el nivel de consciencia que el núcleo
lee en esta familia no depende de cómo se calibre.

**Qué haría falta.** Una decisión docente sobre si el piso del arribo es un piso de toda causa o sólo de una causa
primaria, y, si es lo segundo, de dónde sale la distinción. Ninguna se toma aquí.

### TD-392 · La regla de carga reversible de la Enmienda 5 no tiene ningún paciente del banco que la discrimine — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `phase5_families.hypoglycaemia.rule_separation` y `rules_as_functions`). La Enmienda 5
declara tres reglas para componer dos cargas sobre la **misma** coordenada reversible y dice que son medidamente
distintas «en el mismo paciente». Sobre un par declarado **sintético** lo son: `MAXIMUM` 0,8, `BOUNDED_SUM` 1,0,
`OXYGEN_PRIORITY` 0,4. Sobre los tres casos de la hipoglucemia dan **una** lectura, porque sólo pueden diferir donde
**las dos** cargas son positivas y la de **entrega** vale **0 en los 61 minutos** de los tres.

**Por qué importa.** La familia que aporta la carga del sustrato deja la de entrega en cero, y las familias con déficit
de entrega dejan el sustrato en cero: ningún caso del banco produce las dos a la vez. La decisión que la enmienda
reserva a docencia no tiene hoy material que la discrimine.

**Qué haría falta.** O un caso que produzca las dos cargas —que es contenido clínico nuevo— o una decisión tomada sobre
el fundamento fisiológico de cada regla sin un paciente que las separe. Ninguna se toma aquí.

### TD-393 · La frecuencia respiratoria del núcleo en el edema no es la autorizada del caso — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `phase5_families.edema_support.the_respiratory_rate`). `pulmonary_edema_58m` declara
**38** respiraciones por minuto y el impulso respiratorio común expresa **18,29** en el arribo: una diferencia de
**19,71** por minuto.

**Por qué importa.** **Diez** de las veinticuatro expectativas comprobables del ciclo de `R1-04` nombran la frecuencia
respiratoria, y la lectura que el núcleo les daría no empieza donde la sala empieza. Cualquier comparación de esa
variable entre los dos motores parte de casi veinte respiraciones de diferencia.

**Lo que no es.** No lo abre la capa que lo midió, que no toca el impulso respiratorio, y no es una limitación de la
VNI: es una propiedad del impulso común sobre este arribo, visible en cuanto una lectura del edema se publica en
respiratorio.

**Qué haría falta.** Decidir si el arribo respiratorio de esta familia entra en el núcleo como el resto de su arribo
autorizado, y con qué mecanismo. No se propone ninguno.

### TD-394 · El trabajo respiratorio sigue sin canal, y la eficiencia mecánica no es su sinónimo — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `phase5_families.edema_support`). `FD-FAM2-04` midió que 4 de las 24 expectativas del
ciclo nombran el trabajo respiratorio y que el núcleo no lo lee en ningún canal. Sigue sin leerlo. Lo que hay ahora es
una **eficiencia de la mecánica** que la orden de VNI mueve —la primera coordenada común de esta familia que una orden
escribe— y que **no es** lo mismo.

**Por qué importa.** Es tentador leer la una como la otra, porque las dos suben cuando la ventilación mejora. Si el
trabajo respiratorio que la sala muestra es una **observación** de la eficiencia mecánica del núcleo es una decisión
docente, y afirmarlo sin tomarla convertiría una conveniencia en una equivalencia clínica.

**Qué haría falta.** Esa decisión. La capa que midió esto la **declara** y no la toma
(`edema_support.NOT_READ_BY_THE_CORE["work_of_breathing"]`).

### TD-395 · La guarda del tono del núcleo acota la región distributiva, y el testigo alto no es ejecutable — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `phase5_families.distributive.guard_feasibility`). De los **6** cruces de testigo y vía
del fármaco, el núcleo ejecuta **3**. Los otros tres los **refusa antes de ejecutar** su propia guarda del canal T
(`integration._vascular_tone`, P2X-1, «strict and unconditional»): el objetivo de tono alcanzable llega a **4,08**,
**4,5** y **7,2** contra la guarda de **3,0**. En particular el testigo **alto** de la región declarada **no es
ejecutable** con ninguna de las dos vías.

**Lo que no es.** No es un fallo de la región ni una elección de esta capa: las cotas de la región son las **dos sondas
que el propio núcleo declara** (0,4 y 1,0) y la identidad, y lo que las acota es el núcleo.

**Lo que sí es.** Que la región declarada y la región **ejecutable** no son la misma, y que un punto de esta familia no
se puede proponer sin la segunda. La parte ejecutable se publica al lado de las cotas y ningún punto se elige.

**Qué haría falta.** Si la región se estrecha a lo ejecutable, o si la guarda del canal T se revisa, es una decisión
docente y del núcleo. Ninguna se toma aquí.

### TD-396 · El caso beta-bloqueado de la anafilaxia no se puede anclar — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `phase5_families.distributive` y `phase5_families.arrival`). De los dos casos
autorizados de la familia distributiva, **uno** se ancla. El otro, `anaphylaxis_63m_betablocked`, lo refusa la regla
certificada del anclaje por nombre: «only a sinus arrival is anchored: the case declares rhythm 'AF'». Su **mecanismo**
sí está mapeado —la respuesta del receptor es la aprobada de la sala, 0,35— y lo que falta es el arribo.

**Por qué importa.** Es precisamente el caso cuyo sentido docente es la **respuesta embotada**: shock con periferias
calientes y sin taquicardia compensadora, con el bloqueo beta en la lista de medicación. La familia entra con un caso
de dos y pierde su contraste.

**Qué haría falta.** Anclar un arribo no sinusal, que es una decisión de arquitectura del anclaje del núcleo —afecta a
toda familia, no sólo a ésta— y no se toma aquí.

### TD-397 · Las dos vías del fármaco distributivo sólo son comparables en un rincón de la región — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `phase5_families.distributive.drug_path_comparison`). La adrenalina intramuscular se
implementó por las **dos** vías que el núcleo admite —aliviar la carga vasodilatadora, que es lo que hace el modelo
aprobado de la sala, y añadir soporte vasoconstrictor, que es la vía de la Enmienda 3— y la comparación sólo es posible
en el testigo **bajo**: en el central y en el alto la guarda del tono refusa la segunda. Donde se puede comparar, las
dos difieren materialmente: el soporte llega antes y más alto (mejor PAM **66,08** en el minuto **11**) y luego cae
**por debajo** del arribo (**50,58** contra **58,67**); el alivio llega más tarde y más bajo (**61,19** en el minuto
**33**) y no cae por debajo.

**Por qué importa.** No es una preferencia de implementación: es una diferencia clínica que una persona docente
reconocería, y la revisión que la decida sólo dispone hoy de un rincón de la región para verla.

**Qué haría falta.** Decidir la vía, o decidir que el fármaco escribe las **dos** coordenadas —que es lo que no se
implementó, porque la regla vigente dice que son una coordenada con dos consecuencias y **nunca se suman**—. Ninguna
se toma aquí.

### TD-398 · Las cuatro familias de esta etapa corren fuera de línea y su cableado es una decisión pendiente — **ABIERTA (2026-12-22)**

**Qué pasa.** `phase5_families` abre la hipoglucemia y la anafilaxia **para investigación y desarrollo**, y extiende el
edema y el opioide, sin registrar nada: `runtime_shadow_families.ADAPTERS` sigue con sus seis adaptadores y
`runtime_shadow.LIVE_FAMILIES` sigue siendo `("gi_bleed", "opioid")`. Ninguna trayectoria de esta etapa está cableada a
ninguna pantalla y ninguna retención del lanzador cambió.

**Por qué está así.** El encargo distingue expresamente abrir una familia «para investigación o desarrollo» de
integrar su autoridad fisiológica, y registrar un adaptador o abrir una familia viva es una decisión docente y de
arquitectura. El coste de cablear un paquete ya está medido en `docs/PHASE4_OPIOID_CONSOLIDATION.md` §5 y no se vuelve
a medir.

**Qué haría falta.** Esa decisión, familia por familia. Mientras tanto, lo que esta etapa produce es medible y no
visible.

### TD-399 · La hipoglucemia tampoco pasa la compuerta de la secuencia única — **ABIERTA (2026-12-22)**

**Qué se midió** (2026-12-22, `test_next_family_analysis.arrivals_of`). Los tres arribos de la hipoglucemia ofrecen
**1** curso que la sala distingue de esperar sin intervenir —la dextrosa—, contra el mínimo de **2**. En el caso de la
tiamina, la segunda orden **no** se distingue de esperar. La familia que mejor ejercita el mecanismo que la Enmienda 5
existe para leer es, a la vez, una de las que la compuerta rechaza.

**Por qué importa.** Es `TD-353` con una familia más, y desde el otro lado: no es que las familias con muchas vías
comunes no ofrezcan cursos distinguibles, es que tampoco lo hace la que mejor ejercita una coordenada nueva. La
anafilaxia, en cambio, pasa las dos medidas, y eso es lo que `TD-353` decía que ninguna candidata hacía.

**Qué haría falta.** Las mismas dos decisiones que `TD-353` ya nombraba —`FD-CASES-05` y `FD-CASES-06`—, que siguen sin
tomarse.

### Numeración de este ciclo

Estas diez entradas tomaron `TD-390` a `TD-399`, dentro del rango `TD-390` a `TD-399` que el encargo reservó. Si el
merge encuentra otro uso de esos números, hay que renumerar **estas** entradas, no las otras, según la regla que fijó
`TD-199`. Las filas `FD-FAM3-01` a `FD-FAM3-20` quedan propuestas en el Decision File.
## Cierre progresivo de la hemorragia digestiva (2026-12-22) — `phase-5-gi`

### TD-370 · El contenido arterial de oxígeno es un canal distinto y casi inerte — **ABIERTA (2026-12-22)**

**Qué se midió.** En el varón de 57 años sin tratar, a los 120 minutos de hemorragia no controlada, el contenido
arterial relativo cae **1,42 %** mientras la entrega cae **33,93 %**: el **95,9 %** de la caída de la entrega es
flujo y el **4,1 %** contenido. La separación de C-D3 funciona —las tres cantidades dicen cosas distintas— pero el
canal del contenido casi no se ejercita, porque la pérdida de sangre apenas mueve la hemoglobina.

**Por qué es deuda y no un defecto.** Es la consecuencia aguas abajo de `C-D7` / `TD-148`: a la tasa de sangrado
actual la hemoglobina cae 0,1 g/dL en dos horas. Mientras la escala absoluta de la tasa no se identifique, el
contenido seguirá siendo un canal correcto y poco informativo.

**Qué la cierra.** `C-D7` con la escala de tasa, que sólo se identifica junto con la de presión. Nada de este ciclo
la desbloquea.

### TD-371 · Un invariante heredado compara la entrega relativa con el índice de demanda — **ABIERTA (2026-12-22)**

**Qué se midió.** `development_trajectory.check_debt_follows_delivery` compara `delivery_rel` —entrega **respecto de
la de llegada**— con `oxygen_demand`, que está **respecto de la normal en reposo**. Son dos unidades y coinciden
numéricamente sólo mientras el caso declare la razón de entrega de llegada neutra (1,0). Con la llegada declarada de
C-D0 (0,85) reporta **10 violaciones en 10 de las 16 trayectorias**, todas en el minuto 2 de los cursos que
reaniman, que la física no cometió: `delivery_rel` 1,005 es un índice de entrega de **0,854**, por debajo de la
demanda 1,000.

**Por qué no se corrigió aquí.** El digesto de `development_trajectory.py` está **fijado** por el conjunto de
revisión de la etapa 3B (`test_phase3_gi_stage3b.GENERATING_CODE_AT_GENERATION`). Editarlo invalidaría la
procedencia de un registro sellado, y rehacer esa procedencia exige una **sucesión declarada** y una decisión
docente. Una prueba de este ciclo comprueba que el digesto sigue siendo el fijado.

**Lo que se hizo en su lugar.** El defecto se clasifica hallazgo por hallazgo, con la cuenta rehecha en el minuto
exacto (los 10 explicados, **ninguno** sin explicar), y se añade un invariante propio que protege la misma relación
causal en la misma unidad: `test_gi_full_regeneration.check_debt_follows_the_delivery_index`, **0 violaciones en
las dieciséis**.

**Qué la cierra.** Una sucesión declarada del conjunto de la etapa 3B que permita corregir el lector en su sitio, o
una decisión docente de dejar el heredado como está con el corregido al lado.

### TD-372 · El lactato se produce desde la deuda acumulada y la carga ácida desde el déficit del minuto — **ABIERTA (2026-12-22)**

**Qué se midió.** En el curso reanimado del varón, a las dos horas, la carga ácida metabólica cae **−62,0 %** y el
lactato sube **+69,6 %**: dos lecturas del mismo agotamiento en direcciones opuestas. La causa es estructural —una
lee un flujo (`deficit_to_acid_gain × déficit del minuto`) y la otra un stock (`debt_to_lactate_gain × D`)—, no una
constante mal puesta: **ninguna** de las tres posiciones declaradas de `lactate_clearance_tau_min` (45 / 120 / 240)
cumple a la vez el descenso publicado del tratado y el ascenso publicado del no tratado.

**La alternativa, medida y no adoptada.** Produciendo el lactato desde el déficit del minuto, con la misma forma de
recurrencia del núcleo y la ganancia que deja el minuto 0 intacto: **−14,6 %** el tratado y **+9,0 %** el no tratado
a los 60 minutos, los dos anclajes cumplidos.

**Qué la cierra.** Una enmienda del núcleo que cambie de qué se produce el lactato, con su certificación integral.
No se puede cerrar desde la capa de la Fase 3: `lactate_after_minute` vive en `clinical_core/derived.py`.

### TD-373 · La reserva de extracción de la familia de GI es el neutro, y el estado compensado no existe — **ABIERTA (2026-12-22)**

**Qué se midió.** `oxygen_extraction_reserve` vale **1,0** en el perfil comprometido, de modo que la entrega crítica
iguala a la demanda, el estado `COMPENSATED` **no es alcanzable en ningún minuto de ningún curso** y el paciente
entra `CRITICAL` en el minuto 0 con una razón de suministro de 0,85.

**Por qué no se resolvió aquí.** Es `F-2` del registro único de decisiones pendientes, que la decisión docente
manda resolver **junto con** `F-1` y en otra línea de trabajo. Duplicarla habría sido declarar dos veces la misma
coordenada fisiológica.

**Qué la cierra.** `F-1` y `F-2` resueltas como un problema conjunto.

### TD-374 · El intervalo hasta la repetición endoscópica es una decisión de modelado sin dato — **ABIERTA (2026-12-22)**

**Qué se midió.** El quinto desenlace necesita dos números: cuándo resangra (publicado: la tasa) y **cuánto tarda la
repetición**. La literatura describe la conducta —repetir la endoscopia ante un resangrado— y no un intervalo, así
que los 20 minutos del calendario son una decisión de modelado declarada como tal en `EVIDENCE`, con su clase
`MODELLING_DECISION`.

**Qué la cierra.** Un ancla clínica del intervalo, o la decisión docente de aceptarlo como modelado declarado.

### TD-375 · El acoplamiento fracción residual → pérdida por minuto no está publicado — **ABIERTA (2026-12-22)**

**Qué se midió.** Los cinco desenlaces se expresan como fracciones de la tasa no tratada (1,00 / 0,40 / 0,10), que
es el acoplamiento que el propio contribuidor del núcleo ya usa, aplicado ahora por minuto. **Cómo una hemostasia
parcial real se traduce a una pérdida por minuto no está publicado.**

**Qué la cierra.** Una decisión de modelado explícita, o un dato. Depende además de `TD-148`, porque la fracción
multiplica una tasa cuya escala absoluta no está identificada.

### TD-376 · El rediseño de la logística no está cableado, y la autoridad viva sigue con la regla que se traba — **ABIERTA (2026-12-22)**

**Qué se midió.** La regla heredada no realiza nunca la endoscopia en `gi_bleed_72f` (margen **−0,04 g/dL** en el
primer control, y el sangrado la empeora en cada reintento de 15 minutos) y la vía de seis etapas la realiza en los
**dos** pacientes al minuto 35, sin tocar ningún umbral.

**Por qué sigue abierta.** `family_engine.py` es la autoridad viva y sus umbrales son parámetros clínicos que el
mandato no autoriza a cambiar. Cablear el rediseño cambia qué ocurre en un encuentro real y exige, antes, la
revisión de la puerta de gastroenterología (`TD-377`).

**Consecuencia medida en el conjunto regenerado.** En `gi_bleed_72f` la clase `source_controlled` —la que lleva el
nombre de la recuperación **tras** el control de la fuente— produce **exactamente el mismo curso** que
`resuscitated_only`, porque la endoscopia no ocurre nunca: `controlled_at` es nulo en los 121 minutos. Es el mismo
defecto de integridad que la revisión preliminar de E4 halló en el conjunto de la etapa 3B (cuatro trayectorias
prometían un vasopresor que nunca se dio). Aquí se **declara** —`test_gi_full_regeneration.DECLARED_DUPLICATES`, con
su motivo, y una prueba exige que toda duplicación esté declarada— en vez de arreglarlo, porque arreglarlo sería
tocar la regla heredada o inventar una hemostasia.

**Qué la cierra.** Una decisión docente sobre cuál de las dos reglas corre en la autoridad viva.

### TD-377 · La puerta de gastroenterología de la página viva sigue sin revisar — **ABIERTA (2026-12-22)**

**Qué se midió.** La solicitud de control definitivo **es alcanzable hoy en la página viva** y nunca fue revisada; el
piloto lo acota terminando el encuentro en la frontera de desarrollo. Con los cinco desenlaces implementados, esa
puerta dejaría de ser una frontera y pasaría a ser el primer paso de un mecanismo sin revisar.

**Lo que la protege hoy.** Compuerta propia apagada por omisión (`MRS_PHASE5_GI_SOURCE_CONTROL`, sólo `on`
enciende, falla cerrado), ningún adaptador registrado la lee, ninguna pantalla la importa —comprobado recorriendo
los módulos raíz que no son de prueba— y la salida del piloto por la frontera comprobada intacta en cada corrida.

**Qué la cierra.** La revisión docente de esa puerta, **previa** a cablear cualquier parte del control de la fuente.

### TD-378 · La banda de deuda de llegada de la familia se derivó con una constante de repago que el perfil ya no usa — **ABIERTA (2026-12-22)**

**Qué se midió.** La banda declarada de `arrival_oxygen_debt` de la familia llega hasta **60**, derivada con una
constante de repago de 60 minutos; el perfil comprometido repaga con **120** a una ganancia de déficit de 2, cuyo
techo alcanzable es **240**. Dentro de esa cinética la llegada escrita de los dos casos se reproduce con **−0,23** y
**+0,22 /min** (deudas 120 y 60), **sin tocar ninguna ganancia certificada**.

**Por qué importa.** Es lo único que separa a C-D1 de quedar cerrada, y el propio texto de la banda dice que añadir
un límite de alcanzabilidad es decisión docente. No es una enmienda de la ganancia cronotrópica, como se había
supuesto: es una **declaración contra la cinética comprometida**.

**Qué la cierra.** La decisión docente sobre la banda, o una banda sucesora derivada de la cinética vigente.

### TD-379 · La prueba del registro del cierre reconstruye el cuerpo entero dos veces — **ABIERTA (2026-12-22)**

**Qué se midió.** `test_phase5_gi_closure_record.py` tarda **~72 s** porque la comprobación de reproducibilidad
construye el cuerpo del registro —los cuatro estudios completos— además de leerlo.

**Por qué se dejó así.** La comprobación de que el registro almacenado es exactamente lo que el código produce es la
garantía entera del registro; cachearla entre pruebas la debilitaría. El costo es de un solo archivo.

**Qué la cierra.** Una caché de alcance de módulo que no comprometa la garantía, o aceptar el costo.

### Numeración de este ciclo

Estas diez entradas tomaron `TD-370` a `TD-379`, que es el rango que el encargo reservó. Si el merge encuentra otro
uso de esos números, hay que renumerar **estas** entradas, no las otras, según la regla que fijó `TD-199`. Las filas
`FD-GI5-01` a `FD-GI5-20` quedan propuestas en el Decision File.
---

## Deuda del ciclo curricular 5 (2026-12-22) — `phase-5-curriculum`

Origen: `docs/PHASE5_CURRICULAR_CHAIN.md`, paquete `curricular_chain/`, arnés
`test_curricular_chain_analysis.py`, pruebas `test_curricular_chain.py` (**40**). Filas propuestas en el Decision
File: `FD-CURR5-01` a `FD-CURR5-20`.

### TD-420 · El sexto eslabón existe y no se lo puede mostrar a nadie — **ABIERTA (2026-12-22)**

**Qué se midió.** La retroalimentación formativa se compone entera y pasa su guarda de afirmaciones prohibidas (31
términos, 0 encontrados), y `may_be_shown` es `False` para los **tres** programas declarados, porque ninguno tiene
la aprobación de marco de lectura formativa. La cadena sale completa y su último eslabón no llega a ninguna
pantalla.

**Lo que esto no es.** No es un defecto de la cadena ni una compuerta que se pueda abrir desde aquí: es exactamente
la decisión `E-C1` del registro único de pendientes, y el estado correcto mientras no se tome.

**Lo que sí es.** Que esta línea produjo una capacidad cuyo valor sólo se ve cuando alguien decide **a quién** y **en
qué momento** se muestra, y que mientras tanto sólo se puede inspeccionar — igual que pasó con la lectura curricular
del ciclo de infraestructura.

**Qué haría falta.** `E-C1`, y con ella la decisión separada de audiencia y momento. No hace falta dato nuevo.

### TD-421 · La compuerta de antecedentes rechaza la lista del propio caso del que se copia — **ABIERTA (2026-12-22)**

**Qué se midió.** La compuerta de coherencia acepta un antecedente declarado sólo cuando alguna frase reusada lo
nombra **literalmente**. Los dos casos de la hemorragia digestiva declaran «previous peptic ulcer» y
«osteoarthritis», y sus historias dicen «I had a stomach ulcer years ago and have arthritis»: las palabras del
paciente, no la etiqueta codificada. Con la lista del caso del que la variante copia **todo**, la composición se
rechaza; con la lista vacía, la misma composición pasa. Las dos direcciones medidas.

**Lo que esto no es.** No es un fallo de la compuerta en su propósito: impedir que la narrativa nombre una
enfermedad que el paciente no declara sigue funcionando, y en la familia de neumonía la compuerta acierta porque
allí el antecedente sí aparece literal.

**Lo que sí es.** Que en una familia cuyas historias están escritas en primera persona ningún candidato puede
declarar los antecedentes que sus propios casos declaran, de modo que los dos candidatos nuevos los declaran
**vacíos** mientras su historia sigue hablando de una úlcera antigua y de antiinflamatorios. Eso está en lo que cada
uno requiere revisión, no escondido.

**Qué haría falta.** Una decisión sobre si la compuerta debe comparar el antecedente con un vocabulario de
sinónimos declarado por la familia, o si un candidato debe poder heredar la lista del caso del que copia toda su
narrativa. Esta línea **no tocó** el arnés del ciclo anterior ni sus conteos publicados.

### TD-422 · El eje del nivel del documento sólo existe donde ningún residente llega — **ABIERTA (2026-12-22)**

**Qué se midió.** De las **11** competencias del marco de referencia, sólo **3** —`R1-03`, `R1-04` y `R2-01`—
registran el nivel o la etapa que el documento oficial describe (`level_described`, `stage`), y son **exactamente**
las tres que `curriculum.assignable_challenges` retira de la asignación automática por correr en el motor heredado.
Las otras **8** no registran ninguno.

**Lo que esto no es.** No es que falte información en el documento oficial: es que el mapeo de las ocho restantes
cita el elemento sin decir qué nivel del hito lo describe, que es una decisión de alcance del propio mapeo.

**Lo que sí es.** Que la «vinculación por nivel de formación» que el encargo pide tiene dos ejes, que el segundo
está poblado sólo en la parte del catálogo que no se usa, y que por eso una lectura por nivel del documento hoy no
se podría construir para ninguna competencia alcanzable.

**Qué haría falta.** Decidir si el nivel descrito se registra también para las ocho, lo que es trabajo de mapeo con
el PDF delante y no una inferencia; y, antes, si ese eje sirve para algo que el año de formación no sirva ya.

### TD-423 · El candidato sintético no pasa su propia fuente de historia al constructor — **ABIERTA (2026-12-22)**

**Qué se midió.** La configuración de un candidato declara `history_source`, y la compuerta de la voz lo usa para
rechazar una mezcla de narradores; pero `build_case` **no** se lo pasa a `clinical_cases._case`, que lo deja en su
valor por omisión `"Patient"`. Hoy no cambia nada, porque los tres candidatos y los casos de los que copian narran
en la voz del paciente.

**Lo que esto no es.** No es un defecto activo ni un caso incoherente: es una coincidencia que lo tapa.

**Lo que sí es.** Que el primer candidato que se componga de un caso cuya historia cuente un tercero —`pneumonia_83m`
la cuenta su hija— quedaría construido como si la contara el paciente, con la compuerta de la voz conforme porque
mira la configuración y no el caso construido.

**Qué haría falta.** Pasarlo, que es una línea en el arnés del ciclo anterior. No se hizo aquí para no mover sus
conteos publicados sin decisión.

### TD-424 · Una necesidad curricular medida que un caso no cierra — **ABIERTA (2026-12-22)**

**Qué se midió.** Tres de las once competencias no declaran contexto clínico y ninguna asignación automática las
entrega; **0** casos del banco declaran una oportunidad de observación para ninguna de las once, sobre **31** casos.
La propuesta original de esta línea escribe un candidato para `R2-01` en la hemorragia digestiva.

**Lo que esto no es.** No es el cierre de la necesidad, y la propuesta lo dice de sí misma.

**Lo que sí es.** Que hacer alcanzable esa competencia exige además dos decisiones docentes que un caso no toma:
declarar esa familia contexto clínico de la competencia y decidir qué pasa con el motor heredado que
`curriculum.py` conserva «para la migración».

**Qué haría falta.** Esas dos decisiones. El candidato queda construido y a la espera.

### TD-425 · La página docente no guarda nada, y por eso una revisión no deja rastro — **ABIERTA (2026-12-22)**

**Qué se midió.** La página mantiene las notas de quien revisa en la sesión del navegador y compone un acta que se
copia; no escribe en ningún almacén, no crea ningún intento y ninguno de los módulos del paquete importa un
`*_store`.

**Lo que esto no es.** No es un olvido: persistir y firmar las decisiones curriculares es la fila `U-2` del registro
único, que va con la política de retención `R-1`, **pendiente por indicación expresa**.

**Lo que sí es.** Que la primera revisión docente de un candidato existirá sólo en lo que esa persona copie, y que
dos sesiones del mismo navegador no comparten nada.

**Qué haría falta.** `R-1` y `U-2`. Mientras no se tomen, el acta copiada es la forma correcta: no inventa un
almacén que luego habría que migrar.

### TD-426 · La interfaz docente se midió dibujándola, no en un navegador — **ABIERTA (2026-12-22)**

**Qué se midió.** Con la compuerta **apagada**, el texto visible de los 16 pasos del perfil del encuentro clínico es
idéntico carácter por carácter al de `86ba95f`, con el mismo sha256, por la ruta de AppTest de la skill
`ux-antes-despues`. Con la compuerta **encendida**, la página se midió dos veces: dibujándola entera sobre
un Streamlit anotador —100 elementos, 18 129 caracteres, cada uno anotado— y **renderizándola en el Streamlit real**
con `AppTest`, sin excepción. La segunda medición encontró un defecto que la primera no podía encontrar: pyarrow
rechaza una columna de tabla que mezcle un número con una palabra o que lleve una lista.

**Lo que esto no es.** No es una comparación visual que falte por un descuido: los servidores de esa skill arman su
entorno desde una lista permitida y no admiten nombrar una variable nueva, así que no hay forma de levantar el lado
«después» con la compuerta encendida sin tocar los scripts de la skill, que este encargo no autoriza.

**Lo que sí es.** Que de la página encendida se sabe exactamente **qué dice**, **qué no dice** y que el Streamlit
real la dibuja sin levantar, y no se sabe cómo se **ve**: recortes, superposiciones y scroll quedan sin comprobar.

**Qué haría falta.** Un parámetro de entorno adicional en `entorno.py iniciar`, o una decisión de mantenimiento
sobre cómo se capturan las pantallas que viven detrás de una compuerta del operador, que ya son varias
(`MRS_FACULTY_DEVELOPMENT_REVIEW`, `MRS_PHASE3_GI_PILOT` y ésta, entre otras).

### TD-427 · `TD-367` no mordió, y eso depende de dónde se ponga el código — **ABIERTA (2026-12-22)**

**Qué se midió.** Los dos módulos raíz nuevos de esta línea llevan prefijo `test_`, que `application_modules`
excluye, y el resto va en un paquete, que no se recorre: `docs/PHASE3_INTEGRATION_COST.md` **no** se invalidó y
`test_integration_cost.py` pasa (**46**) sin regenerar nada.

**Lo que esto no es.** No es que `TD-367` esté resuelta: sigue siendo cierto que cualquier módulo raíz **de
aplicación** nuevo mueve ese documento.

**Lo que sí es.** Que evitar el problema depende hoy de recordar dónde poner el código, y que la regla no está
escrita en ninguna guarda: nada impide que el próximo ciclo añada un módulo raíz y mueva cifras publicadas sin que
el coste de integración haya cambiado de verdad.

**Qué haría falta.** La decisión que `TD-367` ya pide (`U-6`), o una guarda que diga por qué un módulo nuevo tiene
que ser un paquete o una prueba.

### Numeración de este ciclo

Estas ocho entradas tomaron `TD-420` a `TD-427`, dentro del rango `TD-420` a `TD-429` que el encargo reservó. Si el
merge encuentra otro uso de esos números, hay que renumerar **estas** entradas, no las otras, según la regla que
fijó `TD-199`. Las filas `FD-CURR5-01` a `FD-CURR5-20` quedan propuestas en el Decision File.
---

## Ciclo `phase-5-reasoning` · los ocho pasos y la captura de lo observado (2026-12-22)

Las diez entradas de abajo salen de `docs/PHASE3_RETROSPECTIVE_CAPTURE.md` (`FD-REAS3-01` a `FD-REAS3-20`).
`TD-410` se **cerró a medias** en este ciclo y se dice qué mitad sigue abierta; las demás quedan abiertas y ninguna
se puede cerrar sin una decisión docente o sin encuentros reales. Este ciclo además deja nota fechada en `TD-280`,
`TD-282`, `TD-330` y `TD-332`.

### TD-410 · La regla del identificador de la revisión vive ahora en una hoja, y la aplicación sigue siendo un tercer sitio — **PARCIALMENTE CERRADA (2026-12-22)**

**Lo que se hizo.** `retrospective_capture.decision_number` aloja la regla —enumerar desde 1 los eventos con
`execution_status` en `{executed, terminal_locked}`— en un módulo hoja **sin dependencias**, que una lectura puede
importar sin arrastrar Streamlit. Era exactamente el obstáculo que `TD-330` nombraba. La prueba confronta la regla
con la línea literal de `app.py`, así que si la aplicación cambia el conjunto de estados, la prueba falla.

**Por qué sigue siendo deuda.** La aplicación sigue escribiendo la regla en su propio código
(`app._reflect_compare_items`) en vez de leerla de la hoja. Que la lea exige tocar el cuerpo de esa función, que es
parte de la revisión posterior de un intento, y eso es una decisión de arquitectura. Continúa `TD-330`.

### TD-411 · La pregunta de la captura evita un marcador del clasificador en vez de arreglarlo — **ABIERTA (2026-12-22)**

**Lo medido.** `mra.PAST_MARKERS` / `FUTURE_MARKERS` clasifica «What did you observe after your last order, and how
does it compare with what you **expected**?» como `ASKS_FOR_A_PAST_FINDING_AND_A_NEXT_STEP_IN_ONE_QUESTION`, porque
el marcador `expect` es **ciego al tiempo verbal** y coincide igual con «expected». La redacción elegida apunta al
registro («what you had said would happen») y el clasificador la lee como `ASKS_ABOUT_WHAT_ALREADY_HAPPENED`.

**Por qué se declara y no se arregla.** Partir `expect` en `expect` y `expected` cambiaría la clasificación de
`expected_response_reassessment`, que es una de las cuatro preguntas de la revisión ya medidas y reportadas en
`FD-REAS2-xx`. Tocarlo reabre esa medición. Es la misma clase de problema que `TD-333`: un léxico se amplía
midiendo, no añadiendo una línea.

### TD-412 · La captura de la última decisión no tiene tramo donde vivir — **ABIERTA (2026-12-22)**

**Lo medido.** La unidad de la secuencia es el **tramo**, y un tramo necesita una decisión POSTERIOR para su paso 8.
La captura se ofrece tras la decisión más reciente cuya respuesta ya llegó, que en un encuentro típico es la
**última**. En la sonda de página, la única captura del encuentro queda fuera de todos los tramos y la lectura la
reporta aparte, con la razón `THE_ENCOUNTER_OFFERED_NO_LATER_DECISION_SO_NO_STRETCH_COVERS_THIS_CAPTURE`.

**Lo que esto significa.** Los pasos 6 y 7 no necesitan un paso 8 para ser lo que son; lo que falta es el tramo, no
la evidencia. Darles un sitio propio en la secuencia —un «tramo abierto» cuyo paso 8 es la celda
`THE_ENCOUNTER_OFFERED_NO_LATER_DECISION` que `mra` ya declara— es una decisión docente sobre la forma de la
lectura, no un defecto. Mientras tanto la captura se conserva entera y citada.

### TD-413 · La casilla se ofrece una a la vez, y una decisión intermedia sin contestar queda sin ocasión — **ABIERTA (2026-12-22)**

**Lo medido.** `pending_for` devuelve **la última** decisión ejecutada cuya respuesta llegó y que no lleva captura,
y la pantalla dibuja **una** casilla. Si el residente deja pasar dos decisiones sin escribir nada, la primera ya no
se le vuelve a ofrecer: la ocasión fue y no vuelve.

**Por qué es así y qué decidiría otra cosa.** Ofrecer todas las pendientes a la vez convertiría el encuentro en un
cuestionario, que es lo que el encargo prohíbe. La alternativa —volver a ofrecer la más antigua sin contestar—
cambia el significado de lo que se registra: ya no sería «lo que vio justo después», sino «lo que recuerda haber
visto». Cuál de las dos corresponde es docente. La lectura lo dice: la ausencia cae en la clase **mecanismo de
captura** y nunca en un hallazgo sobre la persona.

### TD-414 · Nadie ha usado esta casilla, y no hay una sola palabra real dentro de ella — **ABIERTA (2026-12-22)**

**Lo medido.** El material real son **3** tramos con palabras de alguien y **1** escrito por una persona en la
página; **ninguno** lleva una captura, porque la casilla se abre en este ciclo. Todo lo que se afirma del contenido
de una captura descansa en **sondas declaradas**, nombradas como sondas, que miden la capa de lectura y nunca se
presentan como evidencia de que alguien razonara. Continúa `TD-284`.

**Qué la cerraría.** Encuentros reales con la compuerta abierta. El piloto está pospuesto.

### TD-415 · Las capturas de navegador del estado con la compuerta abierta no se tomaron — **ABIERTA (2026-12-22)**

**Los dos límites.** Primero, `playwright` **no está instalado** en este entorno, así que `capturas.py` no corre y
no hay captura de navegador de **ningún** lado: los dos servidores sintéticos se levantaron y se detuvieron bien
(autoprueba bloqueada, 0 intentos de red fuera de ella), y la corrida murió con
`ModuleNotFoundError: No module named 'playwright'`. Segundo, el arnés de aislamiento de `ux-antes-despues`
construye el entorno de los servidores desde una lista permitida (`aislamiento.PERMITIDAS`) y descarta
`MRS_RETROSPECTIVE_COMPARISON`, así que un servidor de esa corrida no dibujaría la casilla aunque hubiera
navegador. La evidencia del estado abierto es el inventario de elementos de `AppTest` y el texto
visible comparado por sha256; el estado **cerrado**, que es el vigente, sí quedó cubierto por los 16 pasos
idénticos.

**Qué lo cerraría.** Instalar `playwright` en el entorno de desarrollo, y un paso de la skill que permita pasar al
servidor una variable `MRS_*` declarada en el manifiesto de la corrida. Lo segundo es una decisión sobre la
herramienta, no sobre la aplicación, y tocarla afecta a todas las líneas que la usan.

### TD-416 · El léxico del movimiento es cerrado, corto y sólo lo ejercita el inglés — **ABIERTA (2026-12-22)**

**Lo medido.** **42** frases declaradas en las dos tablas nuevas y **3** ejercitadas por el material real (`rose`,
`fell`, `moved`), con **4** coincidencias. Las **16** entradas en español no las puede ejercitar ningún encuentro de
hoy, porque los tres están en inglés. Un residente que escriba «la presión mejoró» no coincide con nada: `improved`
y `empeoró` se dejaron **fuera** a propósito, porque son juicios de valor y no movimientos.

**Por qué se declara y no se recorta ni se amplía.** Es la misma razón de `TD-333`: recortar el español dejaría la
lectura sin cubrir el idioma del repositorio, y rellenarlo con sondas presentaría una frase construida como material
real. Ampliarlo se decide midiendo frase por frase.

### TD-417 · La captura no dice de qué variable habla, y a propósito — **ABIERTA (2026-12-22)**

**Lo medido.** La lectura reporta, en dos listas separadas, las variables que la frase nombra y las palabras de
movimiento que lleva, y **nunca** las empareja: decir cuál de las variables de una cláusula con varias subió es la
heurística del número más cercano que `FD-ORDER-01` rechazó. Tampoco dice si lo que escribió coincide con lo que el
registro muestra: eso sería un juicio.

**Qué decidiría otra cosa.** Una lectura por variable exigiría o bien una casilla por variable —un cuestionario— o
bien una atribución heurística dentro de la frase. Las dos son decisiones docentes, y la segunda está expresamente
rechazada para las órdenes.

### TD-418 · La aplicación no ofrece nada de esto a nadie, y la lectura formativa no está concedida — **ABIERTA (2026-12-22)**

**El estado.** La captura se **escribe** en el encuentro y la lectura de los ocho pasos se **construye**, pero no
llega a ninguna pantalla del residente ni de la persona docente: `formative_sequence(offer=True)` falla cerrado
mientras el marco no tenga la decisión docente de lectura formativa, que no está concedida. La casilla sí está en
la pantalla del encuentro, y sólo con la compuerta abierta.

**Qué la cerraría.** La decisión docente sobre el marco (la misma que `TD-174` y la fila `FD-EM-0x` esperan) y una
decisión de arquitectura sobre dónde se presenta.

### TD-419 · La captura no se persiste como representación ligada a su evidencia — **ABIERTA (2026-12-22)**

**Lo medido.** La captura viaja dentro del evento, así que la persiste el mismo almacén que guarda el intento, y el
digesto de los eventos cambia cuando se escribe —lo cual es correcto: liga la lectura a su evidencia—. Lo que **no**
existe es una representación almacenada de los ocho pasos: `clinical_trace_store` guarda la representación del
registro determinista y la interpretación curricular, y esta lectura no entra en ninguna de las dos.

**Por qué no se hizo.** Meterla exigiría decidir si es una tercera capa del almacén o una vista de la primera, y una
versión nueva del lector produciría una **sucesora**, no una corrección (`FD-CT-17` a `FD-CT-20`). Es una decisión
de arquitectura y de política de retención, y la retención sigue pendiente por indicación expresa.

### Numeración de este ciclo

Estas diez entradas tomaron `TD-410` a `TD-419`, el rango que el encargo reservó. Si el merge encuentra otro uso de
esos números, hay que renumerar **estas** entradas, no las otras, según la regla que fijó `TD-199`. Las filas
`FD-REAS3-01` a `FD-REAS3-20` quedan propuestas en el Decision File.

---


## Ciclo `phase-5-e2e` · un encuentro completo por las pantallas reales (2026-12-22)

Fuente: `docs/PHASE5_E2E_ENCOUNTER_THROUGH_THE_SCREENS.md`. Arnés `test_e2e_encounter_through_the_screens.py`
(9 pruebas, 17 ejecuciones con los dos motores). Filas `FD-E2E5-01` a `FD-E2E5-10` en el Decision File.

### TD-440 · La segunda barrera del intento activo no la alcanza la página — **ABIERTA (2026-12-22); PARCIALMENTE RESUELTA el 2026-12-23** (ver la continuación al final de este registro)

**Qué se midió.** La reparación del 2026-12-22 dejó dos barreras para «un residente, un encuentro abierto»: el
índice único parcial `mrs_active_resident_attempt` y la negativa de `AccountStore.create_attempt` a elegir cuando
hay dos activos. La segunda existe y la tienda la ejerce —`test_attempt_selection.py::test_c2` la protege—, pero
**la página no pasa por ella**: `curriculum_runtime.render_dashboard` (y de nuevo `start_encounter`) elige el activo
con `next((a for a in own if a["status"] == "active"), None)` sobre `list_attempts`, que ordena por
`updated_at DESC, a.id`, y lo reanuda con `restore_attempt` sin llamar a `create_attempt`.

Medido con mutaciones del código de producción: quitar la rama de reanudación de `create_attempt` **no hace fallar
ninguna** de las 9 pruebas del arnés; quitar la comprobación de la página (sus **dos** apariciones) hace fallar dos.
Con dos activos —el estado que sólo alcanza una base a la que `store_integrity.enforce` dejó sin el índice— la
página reanuda **el más recientemente actualizado**, en silencio y sin decir nada del invariante roto, mientras la
tienda, llamada en el mismo momento, rehúsa con «Your account has more than one open encounter, which should not be
possible». Los dos criterios de desempate son además distintos: `updated_at DESC, id` en la página y
`created_at, id` en la tienda.

**Qué significa.** La rama de `create_attempt` sigue siendo una barrera real de **concurrencia** —la ventana entre
la lectura de `list_attempts` de `start_encounter` y la escritura incluye la generación del encuentro—, pero no es
el camino de la reanudación de todos los días, que es el que un residente recorre. Hoy, un invariante roto se
resuelve en pantalla **eligiendo** uno de los dos, que es justo lo que el mandato de la reparación prohibía hacer
en la tienda.

**Qué se hizo aquí.** Medirlo y fijarlo en `test_e4_the_first_barrier_holds_and_the_page_never_reaches_the_second`,
que afirma la conducta de hoy y dice en su docstring que es una medición y no una aprobación. **No se reparó**:
cambiarlo altera lo que ve el residente en un estado que no debería existir, y este encargo era de verificación.

### TD-441 · El censo de pruebas del arnés depende de un reto curricular fijado a mano — **ABIERTA (2026-12-22); CERRADA el 2026-12-22** (ver «El encuentro con la elección curricular real»)

**Qué se midió.** Para que dos corridas den el mismo encuentro, el arnés sustituye `curriculum_runtime.assign_challenge`
por una función que devuelve siempre `R2-05` —el mismo patrón que `test_encounter_screen.py`—, mientras el caso lo
fija `MRS_DEFAULT_VARIANT`. Sin esa sustitución el reto lo elige el currículo con una semilla aleatoria
(`secrets.randbelow`), de modo que el reto que queda grabado en el intento cambia en cada corrida aunque el caso no.

**Qué significa.** La elección curricular del reto es lo **único** del camino que este arnés no ejercita de verdad.
Todo lo demás —apertura, reanudación, lector, motor, cierre, revisión, persistencia y las dos pantallas— es la
aplicación tal como está publicada. Un encuentro completo con la elección curricular real (la que un residente
recibiría) sigue sin medirse de punta a punta.

**Qué se hizo aquí.** Declararlo en el encabezado del módulo en vez de dejarlo implícito, y acotarlo: ninguna
aserción del arnés depende del valor `R2-05`, sólo de que no cambie entre corridas.

### TD-442 · El registro aparece después de la reflexión, no después del encuentro — **ABIERTA (2026-12-22)**

**Qué se midió.** `clinical_trace_store._finalized` exige `status == "completed"` **y** `review_completed is True`,
y el estado `completed` sólo lo escribe `curriculum_runtime.write_session` cuando `review_completed` es cierto. Para
llegar ahí hay que completar, en pantalla, **18** campos en cuatro pasos: dos puntos de revisión × cuatro casillas,
dos comparaciones × dos casillas y seis campos del plan de adaptación.

**Qué significa.** Un encuentro jugado y cerrado cuya reflexión queda a medias —o que termina por «End this attempt
without completing review»— **no deja registro en «My encounters»**: esa página sólo lista los completados, y el
almacén del Trace rehúsa representar lo que no es final. Es coherente con FD-CT-17 (una representación es una
lectura de evidencia **final**), pero quiere decir que «el Trace aparece después del encuentro» es, hoy, «después de
la reflexión completa». Para un piloto conviene saberlo antes, no descubrirlo con un residente que cerró y no ve
nada.

**Qué se hizo aquí.** Medir los 18 campos y conducirlos todos, para que el arnés demuestre el camino entero y no un
atajo; y dejar escrito el requisito. No se tocó ni el umbral ni la página.

### TD-443 · Si la representación no se guarda al cerrar, la pantalla no lo dice — **ABIERTA (2026-12-22)**

**Qué se midió.** `curriculum_runtime._keep_representation` es *best effort* a propósito (FD-CT-17): una lectura
nunca es la evidencia, así que una tienda que no puede escribirla no detiene el cierre. Con esa función convertida
en un `return`, la pantalla del residente **sigue mostrando el registro** —leído en vivo con el código del día— y la
prueba de esa pantalla pasa; fallan sólo las tres que miran el almacén.

**Qué significa.** La única señal en pantalla de que no se guardó nada es la **ausencia** de la frase «This is the
record kept with the encounter when it closed», y nada dice que debería estar. Quien lea esa pantalla dentro de un
mes no puede distinguir «el registro que se guardó al cerrar» de «una lectura de hoy porque aquel día la escritura
falló», que es precisamente la distinción que el contrato de las tres capas existe para preservar.

**Qué se hizo aquí.** Medirlo. No se cambió la pantalla ni se hizo bloqueante la escritura: las dos cosas son
decisión docente.

### TD-444 · Buscar `MODEL_DERIVED` en la pantalla no es una guarda — **CERRADA (2026-12-22)**

**Qué se midió.** La primera versión de la prueba de la pantalla afirmaba que la cadena `MODEL_DERIVED` no aparece
en el texto. No aparece **nunca**: `clinical_trace_view` no escribe esa palabra en ningún caso, ni con perfil ni sin
él, así que la aserción pasaba por construcción. Con la aplicación leyendo con el perfil de
`clinical_trace_example` —tres de sus clases de orden (`fluid`, `blood`, `ppi`) son exactamente las tres decisiones
del encuentro— la cadena sigue sin aparecer.

**Qué significa.** La guarda real son tres cosas que sí cambian: `clinical_trace_view.PROFILE is ct.NO_PROFILE`,
`expected_by_model` en `None` para cada decisión, y la sección docente «What the declared model represents for these
actions», que un perfil declarado sí dibuja.

**Qué se hizo aquí.** Añadir las tres aserciones a las dos pruebas de pantalla y conservar la de la cadena como
cinturón, no como guarda. Medido: con el perfil declarado fallan las dos pruebas de pantalla; con la cadena sola no
habría fallado ninguna.

### Numeración de este ciclo

Estas cinco entradas tomaron `TD-440` a `TD-444`, dentro del rango `TD-440` a `TD-449` que el encargo reservó. Si el
merge encuentra otro uso de esos números, hay que renumerar **estas** entradas, no las otras, según la regla que
fijó `TD-199`.

---

## Ciclo `phase-5-routing` · el segundo lote de enrutado y el adaptador de procedencia (2026-12-22)

### TD-400 · El tercer lote no tiene de dónde salir sin una decisión docente — **ABIERTA (2026-12-22)**

**Qué pasa.** El segundo lote agotó el prefijo elegible: medido sobre el árbol de hoy, no queda **ningún** sitio del
censo que un encuentro completo ejecute, que esté fuera de `N3_PERSISTENCIA` y de `N4_SELLADO`, y que siga sin
enrutar. De los 13 sitios ejecutados que quedan, 3 son de la persistencia y 10 del sello.

**Por qué no se resolvió aquí.** Las dos opciones son decisiones distintas y ninguna es técnica. `N3` cambia la
forma de lo que se congela en cada evento del encuentro, y de eso cuelgan la traza determinista, las revisiones
docentes y los registros ya escritos. `N4` exige una sucesión declarada del digesto, como la que el lector de
órdenes ya tuvo dos veces por decisiones docentes expresas.

**Recomendación, no decisión.** `N3` antes que `N4`: la sucesión del sello es irreversible y la persistencia es una
migración con versión. Fila `FD-ROUTE2-12`.

### TD-401 · La columna de frecuencia cuenta funciones, no lecturas, y se midió la diferencia — **ABIERTA (2026-12-22)**

**Qué pasa.** La frecuencia de ejecución se mide contando llamadas a la **función**, y se declaró cota superior de
las lecturas del dominio que de verdad se ejecutan, porque una rama puede saltarse la lectura. Enrutar permitió
medirlo: de los 11 lectores enrutados, **4** alcanzan la vista en un encuentro real, **3** ejecutan la función pero
toman una rama que se salta la lectura y **4** no se ejecutan.

- `app.py::format_clinical_update`: en un encuentro de familia delega en `family_engine.clinical_update` antes de
  llegar a la frase con la presión;
- `app.py::_trajectory_expert_model`: un caso del banco cognitivo sale por `cognitive_review.trajectory_review`
  antes de la presión;
- `encounter_generator.py::generate_encounter`: un desafío de sesgo delega en `generate_cognitive_encounter` antes
  de la rama de PS001.

**Por qué no se resolvió aquí.** La columna honesta —«alcanza la vista»— **sólo** se puede medir después de enrutar,
así que no puede ser la columna que decide a quién enrutar: sería circular. Lo que sí puede hacerse, y queda
propuesto, es usarla para **ordenar dentro** de un lote ya elegido. Es método, no clínica. Fila `FD-ROUTE2-11`.

### TD-402 · La procedencia no llega al panel de la respuesta del paciente — **ABIERTA (2026-12-22)**

**Qué pasa.** `FD-ROUTE-09` se cerró para los dos lectores de la pantalla con un parámetro de sólo palabra clave,
pero queda una presentación que ninguna firma arregla: `_vitals_grid_html(snapshot, variant="response")` dibuja
`event["learner_vitals"]`, una instantánea almacenada **dentro de un evento**. No hay estado del encuentro que
consultar —el evento es la evidencia— y la procedencia tendría que viajar dentro del propio evento.

**Por qué no se resolvió aquí.** Escribir la procedencia dentro del evento es tocar la persistencia
(`N3_PERSISTENCIA`), que es exactamente lo que este ciclo no toca. Queda declarada en
`physiology_view.PRESENTATIONS_WITHOUT_A_STATE`, con su razón dentro. Fila `FD-ROUTE2-10`.

### TD-403 · El texto de la marca de procedencia no lo ha revisado nadie — **ABIERTA (2026-12-22)**

**Qué pasa.** El adaptador escribe «development pressure authority» y «autoridad de presión de desarrollo» detrás de
una cifra cuando su interruptor está encendido. El texto lo escribió este ciclo y **ninguna persona docente lo ha
revisado**; tampoco se ha decidido si un residente debe verlo alguna vez.

**Por qué no bloquea.** El interruptor está apagado por omisión, sólo el literal `shown` lo enciende, un Secret del
despliegue no lo enciende, y con él apagado el texto visible es el del commit base carácter por carácter. Fila
`FD-ROUTE2-13`.

### TD-404 · Los dos censos publicados se movieron otra vez — **CERRADA (2026-12-22)**

**Qué pasó.** Enrutar seis lectores más los saca del censo del dominio, así que `docs/PHASE3_INTEGRATION_COST.md`
pasó de 118 a 112 sitios y de 5 a 11 enrutados, y `docs/PHASE3_PHYSIOLOGY_PROVENANCE.md` de 431 a 409 lecturas.

**Qué se hizo.** Los dos se **regeneraron con sus propias funciones**, nunca a mano, como `TD-322` y `U-6` ya
habían fijado. Además se derivó la frase que atribuía todos los enrutados «al primer lote», que el segundo volvió
falsa, y la frase del documento de procedencia que decía que «cada lector los consume sin saber quién los puso»,
que ahora distingue los 11 enrutados del resto. La huella de la procedencia gana su tercera sucesora y las
anteriores quedan nombradas en `test_phase3_physiology_provenance.py`, cada una describiendo el censo de su día.

### TD-405 · Una guarda emparejaba el nombre del lector sólo como literal de la llamada — **CERRADA (2026-12-22)**

**Qué pasó.** `test_b3` comprobaba que cada lector enrutado pide el valor **por su propio nombre** buscando el
literal entre los argumentos de la llamada. El segundo lote guarda ese nombre una vez en un `_reader` local —tres
lecturas en la misma función se nombrarían tres veces si no—, y la guarda dejó de encontrarlo. Un ayudante anidado
dentro de `_vitals_cells` hacía además que el sitio se atribuyera a la función anidada y no al lector.

**Qué se hizo.** La guarda resuelve ahora el `_reader = "..."` asignado **dentro de la misma función**, que es tan
verificable sin ejecutar nada como el literal en la llamada, y reconoce la entrada nueva `pressure_from`. El
ayudante anidado se deshizo: las tres lecturas son locales de `_vitals_cells`, de modo que el nombre del sitio sigue
coincidiendo con el del censo.

### TD-406 · Un JSON nuevo bajo `docs/revision/` entra en el contrato de versionado, se quiera o no — **CERRADA (2026-12-22)**

**Qué pasó.** Este ciclo publicó sus dos mediciones como JSON sueltos bajo `docs/revision/`, y
`historical_records.index_problems()` las nombró por su nombre: `RECORD_IS_NOT_IN_THE_INDEX`. El invariante exige
que **todo** `*.json` de esa carpeta esté indexado, sellado y con su bloque de procedencia; una medición que se
publica ahí no es «un archivo al lado del expediente», es un registro histórico. Es el mismo defecto que el ciclo de
GI tuvo por el mismo nombre (`docs/PHASE5_GI_CLOSURE.md` §7b).

**Qué se hizo.** Se trataron como lo que son: registros del contrato. Uno de los dos lo **lee código ejecutable**
—`test_routing_priority.execution_record()`, de donde sale la cuarta columna del criterio—, así que dejarlo fuera
del índice sería dejar sin sellar la medición de la que cuelga el lote. Los dos se sellaron con su procedencia
(`historical_records.provenance` + `seal`), se escribieron con `historical_records.write` y se añadieron al índice
como `VERSIONED`. Se **reemplazaron**, no se corrigieron en el sitio, porque todavía no habían entrado a ningún
índice ni los había leído nada: ése es el único momento en que reemplazar una representación es correcto, y a partir
de ahora una representación nueva es un registro **sucesor**. El digesto fijado de las entradas del índice se movió
de 142 a 144 con su motivo escrito al lado, en `test_phase3_historical_record_versioning.py`; el digesto de las
entradas **legacy** no se tocó y ningún pin anterior se editó.

**Lo que esto deja dicho para el próximo ciclo.** Publicar una medición bajo `docs/revision/` cuesta un sello, una
entrada de índice y mover un digesto fijado con su motivo. Si la medición no es evidencia de la que cuelgue algo,
sale más barato publicarla fuera de esa carpeta; si lo es —como aquí—, el contrato es el camino correcto.

### Numeración de este ciclo

Estas siete entradas tomaron `TD-400` a `TD-406`, dentro del rango `TD-400` a `TD-409` que el encargo reservó. Si el
merge encuentra otro uso de esos números, hay que renumerar **estas** entradas, no las otras, según la regla que
fijó `TD-199`. Las filas `FD-ROUTE2-01` a `FD-ROUTE2-15` quedan propuestas en el Decision File.

---

## Deuda del cierre de la integración de las ocho líneas (2026-12-22) — `phase-5-integration`

### TD-446 · La página curricular hacía que la aplicación alcanzara el núcleo por un camino no declarado — **CONTENIDA (2026-12-22)**

**Qué se midió.** Con los dos cruces declarados cortados, `test_shadow_core_isolation.py` encontró que la aplicación
**sí** alcanzaba `clinical_core`. El camino, reconstruido con el mismo censo del grafo que usa la prueba:

    app.py → curricular_chain → test_synthetic_case_generation_analysis
           → test_case_opportunity_blueprint_analysis → test_mechanism_matrix_analysis → clinical_core

La causa no es la página: es que `curricular_chain` **construye los candidatos llamando a módulos de análisis de
prueba**. `candidates.py` le pide ocho cosas a `test_synthetic_case_generation_analysis`
(`CANDIDATE_CONFIGURATION`, `build_case`, `case_digest`, `narrative`, `initial_physiology`, `coherence`,
`opportunities`, `nothing_was_registered`) y `verification.py` tres más a otros dos módulos de prueba
(`candidates()`, `_traps_for`, `VERIFICATION_STEPS`). El motivo escrito era legítimo —«una sola cadena y no dos»—,
pero el precio no se vio: esos módulos importan el núcleo.

**Que la compuerta esté apagada no lo arregla.** La garantía es **estructural** y el censo es del grafo de
importación, no de la ejecución. Es la misma clase de defecto que `FD-3B-07` reparó el 2026-12-16 por otra ruta
—entonces el cargador pedía la categoría al constructor al dibujar la página—, y entonces también se reparó
**cortando el camino**.

**Qué se hizo.** Se retiraron las **once líneas** de `app.py` que cableaban la página, con el motivo medido escrito
en su lugar. El paquete `curricular_chain` y sus pruebas **se conservan enteros** y siguen verdes (40 en los dos
archivos de la cadena); lo único que se retira es el cableado, que es reversible. Comprobado tras el cambio: con los
dos cruces cortados el núcleo **ya no** es alcanzable, `curricular_chain` **no** es alcanzable desde las raíces del
tiempo de ejecución, y cortando sólo el puente el núcleo sigue siéndolo, que es lo que la prueba espera. **Mutación:**
volver a cablear la página reproduce exactamente las dos fallas.

**Lo que esto cuesta, dicho claro.** La página curricular **ya no es alcanzable desde la aplicación**. Lo que la
línea curricular midió sobre la aplicación con la bandera presente describe un estado que hoy no existe. La propia
fila `U-5` del registro único recomendaba que la **primera** revisión docente de un candidato se hiciera **fuera**
del simulador, sobre el informe, así que esto adelanta esa recomendación en vez de contradecirla.

**Qué haría falta para volver a cablearla.** Sacar el generador de candidatos de los módulos de análisis de prueba a
un módulo de producción, e invertir la dependencia: que el módulo de prueba importe el de producción y no al revés.
Mientras eso no exista, cablear la página reintroduce el camino. **Queda abierta esa parte.**

### TD-447 · `phase5_families` lee el núcleo y no está en la capa declarada — **DECLARADA (2026-12-22)**

**Qué se midió.** Seis módulos de `phase5_families/` importan `clinical_core` directamente: es de lo que trata el
estudio de las familias migradas al núcleo común. No estaban en `runtime_shadow.LAYER_SOURCES`, así que la primera
prueba del aislamiento los marcaba.

**Por qué no se añaden a la capa.** Dos razones medidas: **nada registrado los lee** —sólo código de prueba, cinco
módulos— y añadirlos cambiaría **la capa que cubre el digesto de los artefactos ya publicados**, que es justo lo que
el contrato de versionado prohíbe mover sin motivo. Es la misma conclusión que `test_family_consolidation_analysis`
ya había escrito para un caso hermano.

**Qué se hizo.** `DEVELOPMENT_ONLY_PACKAGES`, una lista declarada con su razón al lado, y **una barrera nueva**:
`test_the_development_only_packages_are_reachable_only_from_test_code` exige que ningún módulo que no sea de prueba,
fuera del propio paquete, lo importe, y que no sea alcanzable desde las raíces del tiempo de ejecución. **La
exención no se regala: lo que la hace segura es esa barrera**, y es la que cae si alguien lo cablea. **Mutación:**
un `import phase5_families` en un módulo de producción pone en rojo tres pruebas, la nueva entre ellas.

### TD-448 · La equivalencia rotulaba el lado de referencia con la plataforma de esta máquina — **CERRADA (2026-12-22)**

**Qué se midió.** La primera corrida del proceso independiente de equivalencia informó `misma_plataforma: true`
estando comparando **glibc 2.39 contra 2.43**. La causa: `instantanea()` sella la plataforma de la máquina que la
llama, y el lado A no es una medición de esa máquina sino los **valores fijados** del entorno de referencia. La
comparación hoja por hoja era correcta —los valores de referencia contra los calculados aquí—; lo falso era la
etiqueta.

**Qué se hizo.** El paso sustituye la plataforma del lado A por `REFERENCIA_PLATAFORMA`. No se toca el mecanismo,
que no tiene por qué saber de dónde vienen los valores que le pasan.

### TD-449 · El nivel 2 ya no cabe en 120 minutos — **CERRADA (2026-12-22)**

**Qué se midió.** La corrida `51097656789` se agotó a los **120 minutos exactos** y GitHub la informó como
`cancelled`, de modo que **el nivel 2 se quedó sin cifras**; el paso de equivalencia alcanzó a correr sólo porque es
`if: always()`. La lista del nivel 2 creció con las ocho líneas del día.

**Qué se hizo.** El límite del **trabajo** sube a 240 minutos. **No** se toca el tiempo de espera por archivo del
ejecutor, que es lo que distingue una prueba colgada de un trabajo largo.

### TD-450 · La divergencia entre glibc 2.39 y 2.43 son dos evaluaciones de `atanh` — **MEDIDA Y ABIERTA (2026-12-22)**

**Qué se midió**, con el proceso independiente de equivalencia sobre `ubuntu-latest` (glibc 2.43) contra los valores
fijados del entorno de referencia (glibc 2.39, CPython 3.11.18):

| | |
|---|---|
| Hojas comparadas | **160** |
| Violaciones de exactitud | **0** |
| Magnitudes que difieren | **2**, las dos de `atanh`: `atanh(0.5)` y `atanh(0.9999)` |
| Diferencia | **1 ULP** cada una; relativa 2,02e-16 y 1,79e-16 |
| Límite propuesto | **ninguno**: `limite_propuesto: null`, `limites: {}` |

Veredicto **`SOLO_MAGNITUDES_DIFIEREN`**, que **no aprueba nada**: dice que ninguna hoja de clase exacta difiere y
que las magnitudes que sí difieren quedan medidas y **sin límite**.

**Qué significa junto con lo ya medido.** Toda la divergencia multiplataforma del repositorio se reduce a **dos
evaluaciones de `atanh`, de un último bit cada una**. El factor de amplificación ya estaba medido aparte: perturbar
`math.atanh` en 1 ULP mueve la magnitud `y` de `acs_70f_left_main` **64** ULP, y el amplificador no es la
multiplicación sino la **resta** `target_needed(...) - existing_target`, cuyo resultado es 58,8 veces menor que sus
operandos. Es decir: **una función, dos puntos, un bit**, y una resta que lo multiplica por sesenta.

**Lo que queda abierto, y es decisión docente.** Si la reproducción exacta debe seguir perteneciendo **sólo** al
entorno de referencia —que es lo que rige hoy y lo que la compuerta de `nivel3` hace cumplir fallando cerrado—, o si
se declara un límite para esas dos evaluaciones. **No se declara ninguno aquí**: el mandato prohíbe introducir
tolerancias globales y declarar equivalencia clínica por la magnitud de una diferencia numérica.

---


*Las cuatro entradas de este ciclo se **renumeraron** de `TD-446`–`TD-449` a `TD-451`–`TD-454` al integrar: la integración de las ocho líneas ya había tomado ese rango el mismo día. Los commits de la rama `phase-5-family6` las nombran con los números viejos; no se reescribe la historia de git y queda dicho aquí, que es donde se busca.*
## Ciclo `phase-5-family6` · la sexta familia clínica por el núcleo común (2026-12-22)

### TD-451 · `test_phase5_measured.py::test_p5_m03` ya estaba en rojo en el árbol base — **SUPERADA POR `TD-455` (2026-12-22)**

*Reconciliación del mismo día: la contradicción que esta fila señaló se resolvió en `TD-455`, nombrando los tres registros `PHASE5` de las otras líneas en la propia aserción y dejando intacto `entries_digest`. Medido sobre el candidato `1f1d13e` con la vista previa: `test_phase5_measured.py` da **19 aprobadas, 0 fallas**. Lo que sigue abajo es el diagnóstico tal como se escribió, que no se reescribe.*

**Qué se midió.** Sobre `4655774`, la cabeza integrada desde la que se abrió esta rama, y también sobre `da10a49`:
`MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5 python3 -m pytest -q -p test_core_certification_preview
test_phase5_measured.py` da **1 fallo y 14 pasadas**, y el fallo es
`test_p5_m03_esta_etapa_no_anade_ningun_registro_sellado`. No es de este ciclo: con los archivos de este ciclo
añadidos la misma corrida da **1 fallo y 18 pasadas**, el mismo fallo y cuatro casos nuevos en verde.

**Por qué.** `phase5_families/measured.py` declara de sí mismo que «esta etapa **no añadió ningún registro sellado**»
y la prueba lo comprueba con `not any("PHASE5" in str(name) for name in index["records"])`. Eso era cierto de la línea
que lo escribió y dejó de serlo al fusionar la jornada: otras dos líneas del mismo día sellaron
`PHASE5_GI_CLOSURE.json`, `PHASE5_ROUTED_READER_REACH.json` y `PHASE5_ROUTING_EXECUTION_FREQUENCY.json`, y
`FD-ROUTE2-15` lo asienta expresamente.

**Qué NO se hizo aquí, y por qué.** No se tocó la aserción. Es una contradicción **entre dos fuentes** —la
declaración de `measured.py` y los tres registros sellados que el Decision File ya acepta—, y la regla del proyecto
dice señalarla y pedir decisión, no elegir en silencio ni crear una tercera versión. Las dos salidas razonables, con
su coste: (a) acotar la aserción a los registros que la capa de familias añade, que es una afirmación sobre lo que
otra línea quiso decir; (b) corregir la declaración de `measured.py`, que es reconocer que la etapa sí añadió
registros sellados —y entonces `ADDS_A_SEALED_RECORD` y `MOVES_THE_HISTORICAL_INDEX` también mienten—.

**Qué sí se hizo.** `test_phase5_sixth_family.py::test_c4` comprueba lo que sí es cierto y es lo que esta rama tiene
que garantizar: `index_problems()` devuelve `[]` y el conjunto de `PHASE5*` bajo `docs/revision/` es **exactamente**
el del árbol base, nombrado archivo por archivo.

### TD-452 · El estreno de la demanda de oxígeno escribe una coordenada que, con cinco de los seis perfiles comprometidos, no alcanza nada — **ABIERTA (2026-12-22)**

**Qué se midió.** El déficit efectivo del núcleo es `max(0, demanda − entrega × reserva)`, y la reserva de extracción
vale **2,5** en `acs`, `asthma`, `opioid`, `pulmonary_edema` y `pulmonary_embolism`, y **1,0** en `gi_bleed`. Con la
misma fiebre de 39,1 °C y el mismo factor del testigo central: con reserva 2,5 la deuda al final es **0,0** y las
cinco variables observables se mueven **0**; con reserva 1,0 la deuda llega a **26,64** y la frecuencia cardíaca sube
12,16 /min, la respiratoria 4,63 /min, el lactato 0,165 mmol/L y el relleno 0,182 s.

**Qué significa.** Es la misma asimetría que `docs/PHASE3_MECHANISM_MATRIX.md` §3.1 llamó «escribe y no se lee», pero
ahora con el acoplamiento **estrenado**: el núcleo lo nombra en su procedencia y el residente no vería nada. No es un
defecto de esta capa: la capa declara el factor y **no elige** la reserva, que es un lector del núcleo.

**Qué falta.** Una decisión docente y de núcleo sobre si la reserva de extracción debe ser la misma para todas las
familias, si debe ser per-paciente como lo es la reserva cronotrópica de la Enmienda 4, o si la demanda debe alcanzar
algo que no sea el déficit de entrega. Nada de eso se hace aquí.

### TD-453 · El distrés respiratorio se estrena sólo en la llegada, y su evolución no tiene escritor — **ABIERTA (2026-12-22)**

**Qué pasa.** La familia declara el distrés de llegada desde el trabajo respiratorio autorizado, por la región que el
propio núcleo publica, y medido el acoplamiento **no se mueve en ningún minuto** de las dos corridas: no hay escritor
de su evolución.

**Por qué se dejó así.** El núcleo dice del trabajo respiratorio autorizado que es `ORDINAL_EVIDENCE_ONLY;
WOB_NUMERIC_MAPPING_UNSET`, evidencia de orden y nada más. La única regla del repositorio que movería el distrés de
esta familia es el índice de pulmón de la sala (`+0,002/min` en la rama `pneumonia` de `family_engine`), que es un
literal del motor y no una magnitud aprobada, y convertirlo a unidades de distrés exige una segunda magnitud que
nadie ha escrito. Rellenarlo habría sido inventar fisiología; declararlo es lo que el paquete pide.

**Coste de cerrarla.** Una magnitud nueva («cuánto distrés común es un paso de trabajo respiratorio» o «por unidad de
carga pulmonar») con su región y su revisión docente. No se abre aquí.

### TD-454 · La compuerta de la secuencia única y la medida del estreno no ordenan igual, y `renal_colic` queda fuera por eso — **ABIERTA (2026-12-22)**

**Qué se midió.** Por acoplamientos comunes estrenados, la segunda candidata del censo sería `renal_colic`: estrena
**dos** (`systemic_stress` y `oxygen_demand`), es la otra familia del banco con una fiebre autorizada (38,9 °C) y la
**única** que declara el antipirético y la analgesia opioide entre sus acciones definitivas, es decir, órdenes que
actúan directamente sobre dos de las tres entradas candidatas que el núcleo nombra para el estrés. La compuerta de la
secuencia única la rechaza: su mejor arribo ofrece **un** curso que la sala distingue de esperar y el mínimo es dos.

**Qué significa.** La tensión que `docs/PHASE4_FAMILY_PRIORITIES.md` ya había nombrado, ahora con un caso en el que
muerde de verdad: una familia puede estrenar mucho del núcleo y no ofrecer dos manejos distinguibles en la pantalla.
Aquí se resolvió **por la compuerta**, porque es la prohibición literal del encargo, y no por preferencia.

**Qué falta.** Decidir si esa compuerta aplica a una familia que se abre **sólo para desarrollo en sombra**, donde no
hay residente que resuelva nada por una sola secuencia. Si no aplica, `renal_colic` es la séptima y su primer estreno
ya está medido en `docs/PHASE5_SIXTH_FAMILY.md` §1.

### Numeración de este ciclo

El encargo decía que el máximo de la jornada había llegado a `TD-445`. Medido antes de numerar: el mayor encabezado
real del registro es **`TD-444`** (`test_decision_file_ids_analysis.informe()["registro_de_deuda"]["mayor"] == 444`),
y `TD-445` aparece **sólo** dentro del texto de una cláusula de `CLAUDE.md`, como extremo del rango `TD-430 a TD-445`
que esa jornada reservó. Estas cuatro entradas toman por eso `TD-451` a `TD-454`: no se reutiliza `TD-445`, que otra
cláusula reclama, y no se deja hueco por debajo. Si el merge encuentra otro uso de estos números, hay que renumerar
**estas** entradas según la regla que fijó `TD-199`.

### TD-455 · Una aserción probaba una propiedad del repositorio para sostener una de su etapa — **CERRADA (2026-12-22)**

**Qué se midió.** `test_phase5_measured.py::test_p5_m03` estaba **en rojo sobre el árbol integrado**, y lo detectó la
línea de la sexta familia midiéndolo sobre el árbol base, no sobre el suyo. La aserción era «ningún registro del
índice se llama `PHASE5`», y era cierta cuando se escribió porque la capa de familias era la única etapa 5 que
existía. Dejó de serlo el mismo día, **y con razón**: el cierre de la hemorragia digestiva y el segundo lote de
enrutado sellaron los suyos, que `FD-GI5` y `FD-ROUTE2-15` aceptan.

**Lo que era, exactamente.** Una contradicción **entre dos fuentes**: `phase5_families/measured.py` declara que su
etapa no sella ningún registro —cierto— y lo demostraba exigiendo que **nadie** sellara uno. Probar una propiedad
del repositorio entero para sostener una propiedad de **esta** etapa.

**Qué se hizo.** Se nombra el conjunto: `REGISTROS_PHASE5_DE_OTRAS_LINEAS`, con de qué línea es cada uno, y se exige
que los `PHASE5*` del índice y del disco sean **exactamente** ese conjunto; además, que ningún módulo de
`phase5_families/` nombre ninguno de ellos. **No es un aflojamiento:** la aserción del digesto fijado del índice
**no se tocó**, un registro nuevo de cualquier línea pone la prueba en rojo, y uno de esta capa la pone en rojo por
el nombre. Lo que protegía queda protegido y, además, pasa a ser **comprobable** en vez de cierto por accidente.
**Dos mutaciones**, revertidas: un `PHASE5_*.json` nuevo bajo `docs/revision/` → rojo; esta capa nombrando un
registro → rojo.

### TD-456 · Los censos de lectores que la jornada movió — **CERRADA (2026-12-22)**

**Qué se midió.** La certificación integral `51116568346` dejó **tres** fragmentos rojos por una sola clase: los
censos del grafo de lectores. Las ocho líneas del día añadieron **cuatro** sitios que el escáner encuentra y que la
tabla de clasificación no tenía: `phase5_families/arrival.py` (`<module>`, `anchors`, `refusals`) y
`curricular_chain/candidates.py` (`<module>`).

**Qué son esos cuatro sitios.** Los cuatro leen o escriben la **llegada autorizada del banco**, nunca el observable
vivo de un encuentro. `anchors` es, palabra por palabra, el mismo caso que
`clinical_core/legacy_adapter.py::anchors_from_legacy`, que ya estaba clasificado así desde antes.

**Qué se hizo, en tres sitios y sin aflojar nada.** (1) Los cuatro se **clasifican** en `READER_TABLE`, con su clase,
su dónde y su consecuencia, como el contrato de esa tabla pide: una lectura del código a mano. (2) Los conteos fijados
de `test_phase3_dormant_guards` pasan de 54 a **56** módulos y de 119 a **123** filas, con el motivo al lado.
(3) `test_phase3_gi_preauthority_review` nombra los cuatro **uno por uno** en el inventario almacenado, en vez de
relajar la comparación, y `test_phase3_dormant_record` recibe su **cuarta delta declarada** (+4 módulos, +7 sitios).

**El número que importa no se movió:** los **lectores vivos siguen en 32**, idénticos, y eso es lo que estas pruebas
existen para proteger. Un sitio que aparezca o desaparezca, o cuya clase, consecuencia o condición de lector cambie,
sigue poniéndolas en rojo.

### TD-457 · El manifiesto y la corrida no coincidían por una parametrización decidida al importar — **CERRADA (2026-12-22)**

**Qué se midió.** El fragmento 9 de `51116568346` corrió **2 939 pruebas con 0 fallas y 0 errores** y quedó **rojo**
igual: la conciliación encontró **8 inesperadas**, las ocho parametrizaciones `[postgres]` de
`test_e2e_encounter_through_the_screens.py`. La causa: la lista de motores se decidía **al importar**, leyendo
`MRS_TEST_POSTGRES_URL`, y la recolección del manifiesto es un **subproceso aparte** que no la veía.

**Qué se hizo.** Los dos motores se parametrizan **siempre** (`ENGINES = ("sqlite", "postgres")`) y el de PostgreSQL
**se omite en tiempo de ejecución** si el entorno no lo trae. La omisión **nombra la variable** a propósito: el
ejecutor la cuenta como **omisión por configuración**, de modo que una corrida local sin PostgreSQL sigue **sin ser
satisfactoria** y la certificación, que sí lo levanta, las ejecuta. Medido: la recolección pasa de 9 a **17**
pruebas, que es lo que la corrida ejecuta.

### TD-458 · El estudio de la familia distributiva construye la carga, y la guarda no lo sabía — **DECLARADA (2026-12-22)**

**Qué se midió.** `test_clinical_core_distributive_tone::test_nothing_anywhere_in_the_repository_writes_the_burden`
exige que sólo el dueño de la carga y sus pruebas la construyan, con una lista cerrada. `phase5_families/distributive.py`
—la quinta familia, anafilaxia— la construye **para medirla**, que es de lo que trata migrar una familia al núcleo
común. La falla estaba latente desde esa fusión y la destapó la certificación, no una corrida local.

**Qué se hizo.** Se declara en la lista, con su motivo. **Lo que la hace segura no es la declaración**, sino la
barrera de `TD-447`: nada registrado importa `phase5_families` y no es alcanzable desde las raíces del tiempo de
ejecución, y hay una prueba aparte que lo exige. Lo que esta guarda protege —que no exista un escritor **vivo** fuera
del dueño— queda protegido: la lista sigue cerrada y un escritor nuevo en cualquier otro sitio, o en
`clinical_core/interventions`, la pone en rojo igual.

### TD-459 · Cuántos registros sellados MENCIONAN la familia, y cuántos la ponen en riesgo — **CERRADA (2026-12-22)**

**Qué se midió.** `test_coord_d1::test_e4` fija cuatro cifras sobre los registros sellados de la hemorragia
digestiva. Dos se movieron y dos no:

| Cifra | Antes | Ahora | Qué significa |
|---|---|---|---|
| registros que **nombran** la familia | 92 | **95** | los tres `PHASE5*` que la jornada selló |
| registros que **además** llevan una frecuencia respiratoria | 22 | **23** | `PHASE5_GI_CLOSURE.json` |
| registros que **guardan** la frecuencia del núcleo | 3 | **3** | los mismos tres `PHASE3_GI_STAGE_3B_REVIEW_SET*` |
| valores en riesgo | 480 | **480** | sin mover |

**Las dos que importan no se movieron.** Lo que crece es cuántos registros sellados **mencionan** la familia, que
crece con cada registro nuevo sobre ella y no pone nada en riesgo; lo que estaría en riesgo —los que de verdad
guardan la frecuencia que el núcleo produciría— sigue siendo exactamente el mismo conjunto, comprobado por nombre en
la última aserción de la misma prueba. Las dos cifras se movieron **en los dos sitios** donde estaban fijadas, con
los tres registros nombrados al lado.

### TD-460 · El sexto escritor del estrés sistémico, y por qué el censo no lo conocía — **CERRADA (2026-12-22)**

**Qué falló.** La cuarta ronda de certificación integral del candidato `ac5ecb53` cerró el manifiesto
(17 481 esperadas = 17 481 vistas, 0 faltan, 0 duplicadas, 0 inesperadas) con **una sola** falla en 17 756 pruebas:
`test_clinical_core_systemic_stress::test_no_module_outside_the_core_and_this_package_names_the_stress_writer`
encontró `phase5_families/febrile_infection.py` entre los constructores de `SystemicStressChange(`.

**Por qué.** La sexta familia (infección febril) escribe la activación simpática no respiratoria de la fiebre
**por la vía común del estrés**, que es exactamente lo que pide el apartado 4 del mandato («cada familia debe
utilizar el mismo núcleo fisiológico»). El censo se escribió cuando los únicos constructores fuera del núcleo eran
el propio módulo y su sonda, y la familia se desarrolló en una rama paralela.

**Qué se cambió.** El censo literal se amplía con el tercer constructor **declarado por nombre**, con su motivo, y
la prueba se renombra a `test_only_the_declared_modules_build_the_stress_change`, que es lo que de verdad
comprueba. Se añade una aserción: todo constructor declarado fuera del núcleo es o la sonda de este archivo o vive
en el paquete de sólo desarrollo `phase5_families/`, cuya inalcanzabilidad desde código de producción prueba
`test_shadow_core_isolation.py`.

**Lo que sigue protegido.** El censo **sigue cerrado**: un séptimo constructor, en ese paquete o en cualquier otro
sitio, falla aquí hasta que se declare. Y la segunda aserción —que ningún módulo de `clinical_core/modules/`
siquiera nombra el tipo— no se tocó. Decisión: `FD-A5-28`.

### TD-461 · Un nivel que corre los censos del árbol antes de gastar una ronda de certificación — **CERRADA (2026-12-22)**

**El patrón que costó cinco rondas.** Las cinco certificaciones integrales de la Enmienda 5 encontraron, una por
ronda, la **misma clase** de falla: inventarios del árbol de módulos —cuántos hay, cuáles nombran qué, quién
construye qué— que cada capa de código nuevo mueve. `TD-456` (cuatro sitios nuevos en el censo de lectores),
`TD-458` (la familia distributiva en el censo del tono), `TD-459` (los registros sellados que nombran la familia) y
`TD-460` (el sexto escritor del estrés) son la misma forma. El nivel 3 los encuentra **tarde y caro**: hora y media
de CI por ronda, y la reparación de cada uno cuesta minutos.

**Qué se añadió.** Un nivel `censos` del ejecutor escalonado que corre exactamente esos archivos. La lista **no se
escribe a mano**: se deriva del texto de las propias pruebas —las que recorren el árbol con `rglob("*.py")` o
`glob("**/*.py")`—, de modo que un censo nuevo entra solo y uno retirado sale solo. Hoy son **36** archivos de los **780** de prueba del repositorio.
El nivel elige **qué** correr, no cómo: por dentro es un nivel 1, con el mismo manifiesto, la misma huella del
candidato y la misma conciliación.

**Un defecto previo que destapó.** Los tres avisos de argumentos del ejecutor estaban escritos como
`int(bool(print(...)))`, que **vale 0 siempre**: un `nivel1` sin archivos, o un `--fragmento` fuera de rango,
imprimía qué faltaba y **salía con éxito sin haber corrido nada**. En CI eso es un paso verde que no verificó nada.
Reparado en los tres sitios y fijado por `test_o5`.

**Lo que el primer barrido real midió, incluido lo que no salió.** Sobre el candidato `1f1d13e`, con la vista
previa y cuatro particiones en una máquina de cuatro núcleos: **36 archivos, 948 pruebas, 0 fallas, 0 errores**, el
candidato inmutable de principio a fin (`fe8c21da…` al inicio y al final) —y la corrida **no es satisfactoria**:
faltan **127** de las 1 075 pruebas esperadas, porque **tres** archivos expiraron a los 1 800 s exactos
(`test_clinical_core_collapse_audit.py`, `test_clinical_core_systemic_stress.py`,
`test_clinical_core_vascular_tone.py`), murieron antes de dejar XML y por eso aportan **cero** pruebas, no un rojo.
**Treinta y tres de treinta y seis en verde y tres sin terminar no es «verde»**, y el propio informe lo dice así en
vez de contar 948 como si fueran todas. Los tres se repiten solos, con `--timeout` ampliado y sin competencia; en la
certificación de CI cada fragmento tiene su propio ejecutor y no se dan esa carrera.

**Lo que no hace, y el límite de la derivación.** No sustituye al nivel 3 ni certifica nada: un censo verde no dice
nada de la fisiología. No entra en el nivel 2, que ya tarda más de dos horas: es un paso explícito antes de pedir una
certificación. Y la derivación reconoce **cuatro formas literales** del recorrido (`rglob` y `glob` recursivo, con
comilla simple o doble): un censo escrito de otra forma —una ruta en una variable, un patrón interpolado— **no
entra**, y eso es una limitación declarada, no una garantía. `test_o4` la acota por los dos lados sobre el
repositorio real: la lista no está vacía ni es el repositorio entero, y contiene los dos censos que las rondas 3 y 4
encontraron rojos.

### TD-462 · Las tres pruebas que afirmaban la ventana abierta de la Enmienda 5 — **CERRADA (2026-12-22)**

**Qué pasó.** Al escribir la certificación, tres pruebas de la serie D de `test_phase2_amendment_5_lineage.py`
quedaron rojas: afirmaban que el registro decía `CANDIDATE`, que el índice llevaba la entrada **sin** pin de bytes, y
que el registro enumeraba lo que certificar **exigiría**. Eran correctas mientras la ventana estaba abierta, y
dejaron de serlo al cerrarla. Es la misma forma que la Enmienda 4 tuvo que adaptar al certificarse.

**Qué se cambió, y por qué no es aflojar una garantía.** Las tres se adaptan al estado nuevo y **lo que protegen se
endurece**:

| Prueba | Antes | Ahora |
|---|---|---|
| `d1` | el registro dice la palabra `CANDIDATE` | `successor_status` devuelve `CERTIFIED`, que **sólo ocurre con la evidencia**: el digesto de la entrada, una cabeza de 40 hex, la suite sin fallas ni errores y las regresiones sin fallidas. La aserción pasó de comprobar una palabra a comprobar una corrida |
| `d2` | la entrada es de la clase abierta y **no** lleva pin de bytes | la entrada es `LINEAGE_RECORD`, lleva `file_sha256`, el pin es el de **esos** bytes recalculado en la propia prueba, y `index_problems()` vuelve a estar vacío |
| `d3` | el registro enumera lo que certificar exigirá | el registro conserva esa enumeración —`what_certifying_required`— y además se **contrasta** con lo que la corrida dio; y la ventana `CANDIDATE` sigue escrita en `the_candidate_window`, con su aserción |

**Lo que no se tocó.** El digesto del núcleo, las 150 fuentes, las concesiones, las instantáneas, el lector y
`clinical_core/`. La entrada del índice **no es nueva**: siguen siendo 145, y el digesto de las entradas se recomputó
con `hr.entries_digest` sobre el índice resuelto, no a mano, con el valor anterior escrito al lado.

### TD-463 · El nivel de censos moría en su propio tiempo de espera — **CERRADA (2026-12-22)**

**Qué se midió.** El primer barrido real del nivel `censos` sobre el candidato `1f1d13e`: **36 archivos, 948
pruebas, 0 fallas, 0 errores** y la corrida **no satisfactoria**, porque faltaban **127** de las 1 075 esperadas.
Tres archivos murieron a los **1 800 s exactos** —el tiempo de espera por archivo por omisión— y, al morir antes de
dejar su JUnit XML, aportaron **cero** pruebas: no un rojo, una ausencia.

**Qué eran, solos y con 5 400 s:**

| Archivo | Pruebas | Fallas | Segundos |
|---|---|---|---|
| `test_clinical_core_collapse_audit.py` | 22 | 0 | **2 941** |
| `test_clinical_core_systemic_stress.py` | 80 | 0 | **1 998** |
| `test_clinical_core_vascular_tone.py` | 25 | 0 | **1 592** |

**127 pruebas, 0 fallas, 0 errores, manifiesto cerrado** — y 948 + 127 = **1 075**, exactamente las esperadas. Los
tres superaban o rozaban el límite: no había ningún defecto que encontrar, sólo un reloj mal puesto.

**Qué se cambió.** El nivel `censos` sube su tiempo de espera por archivo a **5 400 s** y lo dice en su salida.
Es el valor **medido**, no estimado: por encima del censo más caro con margen. Si quien llama pide un valor, manda
el suyo, y `test_o6` fija las dos mitades. La razón de fondo está escrita al lado del código: **un tiempo de espera
que mata al censo más caro no protege de nada; sólo deja la corrida incompleta con aspecto de verde.** Los demás
niveles no se tocan: en la certificación de CI cada fragmento tiene su propio ejecutor y 12 000 s por archivo.

### TD-464 · El tercer falso positivo del revisor de salida, de la misma forma que los dos anteriores — **CERRADA (2026-12-22)**

**Qué pasó.** El nivel 2 `51146712521` dejó el paso del revisor en rojo **sin que hubiera un solo secreto**: una traza
de pytest imprimió el entorno sintético de una prueba y el patrón «variable del proyecto con valor» marcó quince
apariciones de la **configuración** del propio proyecto —`MRS_PHASE3_AUTHORITY': 'limited_common_authority'`,
`MRS_PHASE3_AUTHORITY_STORE': '/tmp/phase3-…'`, `MRS_PHASE3_AUTHORITY_ENVIRONMENT': 'development'`—.

**Es el tercero de la jornada y los tres tienen la misma forma.** `TD-192` eximió los identificadores de prueba con
`::`; el fragmento 8 de la segunda ronda quedó rojo porque el JUnit XML no lleva `::` y hubo que extender la exención
a `name=`; y ahora esto. Las tres veces **la regla cogía la forma en vez de lo que la cosa significa**.

**Qué se cambió.** El patrón se restringe a las variables del proyecto que **pueden llevar un secreto, por lo que su
nombre significa**: contraseña, clave, testigo, secreto, credencial, o una URL/DSN que admite `usuario:contraseña@`.
`MRS_BATCH_STAFF_PASSWORD`, `MRS_TEST_POSTGRES_URL` y `MRS_SOME_API_KEY` **siguen marcándose**; la configuración
declarada no. La regla que mira la **palabra** —«asignación de secreto con valor»— no se tocó, y es la que cubre el
caso general: `test_q3` lo fija. Serie Q nueva, con las cinco líneas del log real copiadas y sus contrapruebas.

**Lo que queda declarado, porque estrechar una regla deja un hueco:** una variable nueva que lleve un secreto y **no**
se llame como ninguna de esas cosas ya no se marca por el prefijo. Si se llama `password`, `secret`, `token`,
`api_key` o `credential` la coge la otra regla; si no se llama de ninguna de las dos formas, no la coge ninguna.

**Y la misma medición, aplicada al nivel 2 (`TD-463`).** Su paso corría con `--timeout 1800` por archivo y **catorce**
de sus 90 archivos expiraron: la lista fija del nivel 2 son en su mayoría censos y auditorías del núcleo, los más
lentos del repositorio. Subido a **5 400 s**, el mismo valor medido del nivel `censos`. Sus 59 fallas y 26 errores
son de un candidato (`ac5ecb53`) **anterior a la promoción** y corrieron **sin** vista previa con el núcleo todavía
`CANDIDATE`, así que hay que volver a medirlas sobre el árbol promovido antes de atribuirles nada.

### TD-441 · continuación — El encuentro con la elección curricular real — **CERRADA (2026-12-22), y lo que destapó al medirla**

**Qué decía esta deuda.** El arnés de punta a punta sustituye `curriculum_runtime.assign_challenge` por una función
que devuelve siempre `R2-05`, porque la elección real toma su semilla de `secrets.randbelow` y el reto grabado
cambiaría en cada corrida. Era el **único** tramo del camino que el arnés no ejercitaba de verdad.

**Lo que se encontró al dejarla correr, y no es lo que la deuda suponía.** Dos cosas, las dos medidas:

1. **La semilla es irrelevante.** Con el desempate por situaciones no vistas que `challenge_targeting.unmet`
   calcula, el primer encuentro de un residente de tercer año recibe **siempre `R2-04`**: 600 de 600 semillas
   probadas. `R2-04` ofrece **13** situaciones no vistas, el máximo de los ocho retos elegibles, y `_targeted` deja
   un solo candidato, así que `random.Random(seed).choice` elige sobre una lista de uno. **El tramo curricular es
   determinista por sí mismo y no había nada que fijar.**
2. **El arnés fijaba un reto que el currículo no daría.** `R2-04` admite `acs`, `pulmonary_embolism`, `bradycardia`
   y `trauma`, y **no** `gi_bleed`. Con la elección real y el caso que el arnés fija, la aplicación levanta
   `ValueError: This patient variant is not available for the selected challenge.` Es decir: las nueve pruebas de
   punta a punta corrían con `R2-05`, un reto **que ese residente no recibiría en su primer encuentro**.

**Qué se hizo.** El cuerpo del fixture se extrajo a `_un_programa(motor, …, reto_fijo)`, con la sustitución como
**única** diferencia, y se añadió `test_e10`: el currículo elige de verdad, el caso fijado es uno de la familia que
el reto elegido admite (`acs_54m_inferior`), y la prueba comprueba el reto, su motivo (`initial_exposure`), que el
desempate es `unmet_situations` y no la semilla, la versión del currículo, y que el reto queda **en la fila** del
intento. Con dos controles de que la sustitución está de verdad fuera: el reto que el arnés fijaba **no** es éste,
y su motivo `e2e_fixture` el currículo no lo emite nunca.

**Lo que queda declarado.** Por qué el arnés fija un caso del banco: el camino de producción genera el caso con IA
y este módulo prohíbe llamar a un modelo —`openai.OpenAI` está sustituido por un constructor que levanta—, así que
`MRS_OFFLINE_CASES=1` fuerza el modo del banco. Y que un **caso impuesto por variable de operador** con un reto
elegido puede ser un par inválido no es un defecto de producción: `tools_pilot_preflight` ya declara
`MRS_DEFAULT_VARIANT: no_pinned_case` y rechaza un despliegue que lo fije.

### TD-465 · Un encuentro completo de principio a fin **en cada familia del banco** — **ABIERTA (2026-12-22), medida; CERRADA el 2026-12-23** (ver la continuación al final de este registro)

**Qué faltaba.** El arnés de punta a punta recorre el camino entero —cuenta, apertura, reanudación, decisiones,
cierre, revisión, persistencia y las dos pantallas del registro— sobre **una** familia, `gi_bleed`. Nada decía si
ese camino se recorre igual en las otras once: cada familia trae su caso del banco, su motor de familia y su texto.
El apartado 8 del mandato del 2026-12-22 pide construir y verificar encuentros completos de principio a fin.

**Qué se midió.** `test_e2e_every_family.py`: las **doce** familias del banco, cada una con un caso suyo que el
congelamiento del piloto no excluye y **el reto que esa familia admite**, derivado de `BIAS_CHALLENGES` y
comprobado por `test_f0` contra el banco antes de abrir un solo encuentro. Resultado: **13 aprobadas** —la tabla y
las doce familias—, en 56 s, sin que ninguna ruta llame a un modelo de lenguaje. En las doce, el encuentro **se
abre, el reloj avanza con una decisión y el encuentro se cierra**, queda **un** intento y no dos, y la sala no dice
ninguna palabra de puntaje.

**Qué NO dice, y por eso la deuda queda abierta.** Es una prueba **estructural**: no juzga nada clínico, avanza con
**un** turno de texto libre en vez de las tres decisiones con su razonamiento, y no recorre la revisión completa ni
las dos pantallas del registro determinista, que sólo están medidas en `gi_bleed`. Lo que afirma es que **el camino
existe en las doce**, no que cada familia lo recorra con la misma riqueza.

---

## Ciclo `phase-5-seventh` · la séptima familia, y los dos acoplamientos que quedan (2026-12-23)

### TD-466 · `congestion_visible` se cumple por empate: un enunciado que vale lo mismo cuando no hay congestión — **ABIERTA (2026-12-23), medida y declarada**

**Qué está mal.** La sonda de volumen que el núcleo publica para la migración de ACS
(`clinical_core/acs_migration.py::fluid`) cierra con una clave `congestion_visible`, y lo que compara es
`L_con >= L_sin`. En la sonda tal como está publicada **los dos valen 0,0**, así que la comparación se cumple
**por empate**: la clave dice «congestión visible: sí» de una congestión que no ocurrió, y diría lo mismo en
cualquier mundo donde nunca ocurra. Se publica en `acs_migration_report` y queda escrita en el registro sellado
`docs/revision/P2N2_acs_migration.json`.

**Qué se midió.** `phase5_families.seventh_census.congestion_visible_is_a_tautology`, con la cifra al lado:
`L_without = 0,0`, `L_with = 0,0`, `congestion_visible = True`, hubo congestión = **no**. Lo fija
`test_phase5_seventh_census.py::test_c1`.

**Por qué queda abierta.** No se corrige aquí, y es a propósito: `clinical_core/` está cubierto por el digesto del
núcleo certificado (`PHASE2_AMENDMENT_5`, `4cf26c7d…` sobre 150 fuentes) y el registro es sellado —un registro
generado es inmutable y una representación nueva sería un registro **sucesor** (FD-RECORD-01)—. La reparación
exige abrir una enmienda del núcleo o emitir un registro sucesor, y ninguna de las dos cosas está autorizada en
este ciclo. Lo que sí queda hecho es que la afirmación ya no se puede leer como verdadera sin su cifra al lado.

### TD-467 · Ninguna familia del banco ejerce la congestión por precarga con volúmenes clínicamente plausibles — **ABIERTA (2026-12-23), medida**

**Qué faltaba.** `preload_congestion` es uno de los dos acoplamientos comunes que ninguna de las diez corridas
certificadas dispara, y el censo de la sexta familia ya había dicho que **no es una entrada de familia**: su entrada
es el cruce de un volumen administrado con una bomba sin reserva (KD-S4). Nadie había medido hasta dónde llega.

**Qué se midió.** `seventh_census.preload_reach`, sobre `acs_70f_left_main` —el **único** de los diez casos
anclables cuya reserva de bomba no es plena (0,5); los otros nueve tienen 1,0, y una bomba con reserva plena nunca
congestiona por precarga sola—:

| Escenario | ¿Congestiona? | Mínimo que suma agua pulmonar |
|---|---|---|
| El paciente con sus escritores | **no, a ningún volumen hasta 20 L** | — (`L = 0,136314` invariable) |
| El mismo sin el dueño del agua pulmonar | sí | **12 000 mL** (10 000 en rejilla fina, `L = 0,0031`) |
| La sonda sintética del propio núcleo | sí | **6 000 mL** |

**Dos barreras, independientes, y el control negativo las separa.** Hasta 4 000 mL los dos primeros escenarios son
**indistinguibles** —misma posición de llenado, ninguna escritura—, y de ahí saldría la conclusión equivocada de que
la causa es sólo la rodilla; hay que llevar el control a volúmenes altos para que diga cuál manda
(`test_b4`). La que manda es el **dueño del agua pulmonar**: por la regla P2O-3 del núcleo, un escritor de familia
que posee el agua pulmonar **reemplaza** el acoplamiento común para toda la corrida —nunca los dos—, y en esta
paciente lo posee `disease_module:acs-congestion`. La segunda es la **rodilla** de 0,85: aun quitado ese escritor, el
llenado sólo llega a 0,8184 con 8 litros.

**Por qué queda abierta.** La física hace exactamente lo que su documentación dice; lo que está sin decidir es su
**escala** —la rodilla, la ganancia— y si el volumen administrado debe sumar agua pulmonar incluso cuando la
enfermedad ya la escribe. Las dos son **decisiones clínicas** y están en el registro único de decisiones
pendientes. Este ciclo no toca ninguna.

### TD-468 · La regla del colapso está apagada y ningún perfil del banco la declara — **ABIERTA (2026-12-23), medida**

**Qué se midió.** `seventh_census.collapse_reach`: el perfil por omisión tiene `collapse_output_threshold = None` y
`collapse_burden_limit = None`, y de los **10** casos anclables del banco **0** declaran la regla. No hay paciente al
que llevar hasta el colapso sin elegir antes esas dos cifras, y el núcleo dice expresamente que no fija ningún
umbral clínico (P2E-3).

**El control positivo de esa razón, medido y no supuesto** (`test_d2`): con **una sola** de las dos magnitudes el
núcleo rechaza el perfil (`CoreInvariantError`), y con las dos lo acepta. Lo que falta es **elegirlas**, no que no se
pueda.

**Por qué queda abierta.** Elegir el umbral de gasto y el límite de carga es una decisión clínica. Y si se
encendiera, el estado de colapso del núcleo común **es sólo estado fisiológico y no termina un encuentro**: lo fija
el charter, no esta capa.

### Lo que este ciclo cierra, y no es una deuda

La pregunta «cuál es la séptima familia clínica» queda **contestada midiendo**: aplicada la regla de
`sixth_census.RULE` con las seis ya migradas, **no hay candidata**. Las doce familias del banco quedan repartidas en
seis migradas, tres que la compuerta de la secuencia única rechaza (`acs`, `pulmonary_embolism`, `renal_colic`) y
tres que no estrenan ningún mecanismo común (`asthma`, `bradycardia`, `trauma`), porque las dos que seguían en pie
alimentaban sólo `respiratory_distress`, que la sexta ya estrenó. El control negativo de la regla está medido: con
las cinco de entonces **sí** elegía, y eligió `pneumonia`.

Expediente: `docs/PHASE5_SEVENTH_FAMILY.md`. Pruebas: `test_phase5_seventh_census.py`, **14 aprobadas**.

### TD-465 · continuación — **CERRADA (2026-12-23)**: el camino completo, y no sólo el estructural, en las doce familias

**Qué faltaba, según la propia deuda.** `test_f1` avanzaba con **un** turno de texto libre, no recorría la revisión
completa ni las dos pantallas del registro determinista, y lo que afirmaba era que «el camino existe en las doce»,
no que cada familia lo recorriera con la misma riqueza.

**Qué se midió.** `test_f2` recorre, **por familia**, el camino entero con los **mismos** ayudantes del arnés de
`gi_bleed` y sin reescribir ninguno: tres decisiones —la primera con su razonamiento **donde la página lo pide**, que
es la orden sola que la página retiene—, los dos puntos de revisión de decisión, la comparación con el experto, el
plan de adaptación, el intento en `completed` con **una** fila y no dos, y el registro determinista leído en la
pantalla del residente («My encounters», con sus tres decisiones) y en la pantalla docente del intento. Resultado:
**12 aprobadas, 0 fallas, 4 min 47 s**, sin que ninguna ruta llame a un modelo de lenguaje.

**Lo que esto afirma, y es más que lo anterior.** No sólo que el camino existe: que en **las doce familias** la
página retiene la orden sola pidiendo su razonamiento, que las dos rondas de revisión y el plan se guardan, que el
intento queda cerrado y que el registro aparece en las dos pantallas. Ninguna familia necesitó un camino distinto.

**Un falso hallazgo, y de quién era.** La primera corrida dio **11 de 12 rojas** y sólo `gi_bleed` verde, lo que
parecía un hallazgo sobre el producto. No lo era: el `begin` del arnés comprueba la constante de caso de **su**
familia, y reutilizarlo para otra la hacía fallar en la primera aserción. La reparación fue dar el mismo clic en la
prueba y comprobar **este** caso, sin tocar el arnés. **Las once fallas eran de la prueba, no del simulador**, y
conviene que conste porque la cifra cruda invitaba a la conclusión contraria.

**Lo que sigue sin medirse por familia.** El contenido fino del registro —las etiquetas de cada decisión con su
minuto, el orden de las secciones, las palabras del residente tal como se guardaron, la ausencia de toda procedencia
del modelo— lo miden `test_e6` y `test_e7` **sobre `gi_bleed`**, y repetirlo doce veces sería pagar lo mismo dos
veces. También siguen sólo en `gi_bleed` la reanudación y el recorrido sobre PostgreSQL.

### TD-440 · continuación — **PARCIALMENTE RESUELTA (2026-12-23)**: la selección vive en un sitio y puede pasar por la barrera

**Qué se hizo.** `curriculum_runtime.active_attempt_of` reemplaza las **dos** apariciones de
`next((a for a in own if a["status"] == "active"), None)` por una sola selección, y con el interruptor del operador
`MRS_SINGLE_ACTIVE_ATTEMPT_BARRIER` encendido la página **no elige** cuando hay más de un activo: levanta el mismo
texto que `AccountStore.create_attempt`, en vez de reanudar el más recientemente actualizado en silencio.

**Reversible, y medido como tal.** Apagado el interruptor —lo que hay por omisión— la función devuelve **exactamente**
lo que devolvía la expresión original, y la prueba lo compara contra esa expresión y no contra una descripción de
ella (`test_a1`, sobre los cuatro estados: dos activos, uno, ninguno activo y lista vacía). Un valor en blanco no
enciende nada (`test_a2`). Encendido, con el invariante sano, no cambia nada (`test_b2`, control negativo). Así que
**lo que ve un residente hoy no cambia**: con un solo intento activo —el único estado alcanzable mientras el índice
único parcial exista— las dos ramas devuelven lo mismo.

**Qué sigue abierto, y por eso la deuda no se cierra.** La página sigue **sin llamar a `create_attempt`** en la
reanudación de todos los días: lo que se resolvió es que ya no elige en silencio y que la elección está en un solo
sitio, no que la reanudación pase por la tienda. Los dos criterios de desempate siguen siendo distintos
—`updated_at DESC, id` en la página, `created_at, id` en la tienda— porque igualarlos **sí** cambiaría el
comportamiento vigente con el interruptor apagado, que es lo que la reversibilidad prohíbe. Encender el interruptor
por omisión es una decisión de operación: hace que un invariante roto detenga la pantalla en vez de resolverse sola.

**Verificación.** `test_single_active_attempt_barrier.py` **6 aprobadas**, con el control positivo del detector por
árbol sintáctico —por texto no sirve, porque la docstring de la función **cita** la expresión que reemplazó—.
`test_attempt_selection.py` y `test_store_integrity.py` **26 aprobadas**; regresiones activas **56/56**; los dos
archivos de punta a punta, que son los que recorren esta pantalla, **35 aprobadas y 8 omitidas**.

---

## Ciclo `phase-5-level2-shards` · el nivel 2 repartido (2026-12-23)

### TD-469 · El nivel 2 no cabía en su propio trabajo, y subir el reloj por tercera vez no era la salida — **CERRADA (2026-12-23)**

**La historia, que es la que explica por qué esto ya no se arregla con un número.** `TD-449` subió el límite del
trabajo de 120 a 240 minutos porque a los 120 exactos GitHub informaba `cancelled` y el nivel 2 se quedaba **sin
cifras**. `TD-463` subió a 5 400 s el tiempo de espera **por archivo**, porque con 1 800 s catorce de los 90
archivos morían a medias y la corrida quedaba sin sus pruebas, no con un rojo. **Las dos cosas juntas no caben**: la
corrida `51201502386` llevaba unas **4 horas** en el paso del nivel 2, contra un límite de trabajo de 240 minutos y
un techo duro de 6 horas que GitHub pone a cualquier trabajo. Un tercer aumento sólo movería la pared.

**Qué se midió.** El nivel 2 son **90 archivos**, de los cuales **17 son censos del árbol** —los más lentos del
repositorio, y tres de ellos tardaron 2 941, 1 998 y 1 592 segundos corridos solos—. De los 90, **39 tienen tiempo
conocido** y suman unos **8 480 s** en serie.

**La reparación.** Repartir, que es lo que el nivel 3 ya hace y lo que el ejecutor ya sabía hacer: el trabajo
`nivel2` pasa a una matriz fija de cuatro fragmentos y cada uno corre `--fragmento i/4`. La matriz es **fija y no la
del trabajo `plan`**, porque ése valida el SHA de un candidato y el nivel 2 corre también en `push`, donde no hay
candidato que nombrar. Sin `fail-fast`, para que un fragmento rojo no impida a los demás medir lo suyo.

Medido sobre los 90 archivos reales, el reparto queda equilibrado **por tiempo y no por número**:

| Fragmento | Archivos | Segundos conocidos |
|---|---|---|
| 0 | 29 | 2 079,8 |
| 1 | 30 | 2 079,6 |
| 2 | 29 | 2 079,7 |
| 3 | **2** | 2 239,6 |

El fragmento 3 lleva **dos** archivos porque `test_clinical_core_acid_base.py` y
`test_clinical_core_collapse_architecture.py` solos pesan tanto como veintinueve de los otros. Y el reparto cubre
los 90 **sin hueco ni solape**, comprobado.

**Lo que no se repite cuatro veces.** Las regresiones activas y la equivalencia multiplataforma son procesos
independientes del nivel 2, no partes suyas, así que corren sólo en el fragmento 0 (`if: matrix.fragmento == 0`, y
la equivalencia conserva su `always()`). Correrlos una vez por fragmento sería pagar cuatro veces lo mismo. El
artefacto lleva su índice, o los cuatro chocarían por el nombre.

**Un defecto del ejecutor que esto destapó.** El «manifiesto completo» contra el que se concilia un fragmento se
calculaba del **patrón**, no de la lista que se reparte. Con el patrón son lo mismo mientras la lista venga de él
—el caso del nivel 3—, pero el nivel 2 corre una lista fija, y pedir el manifiesto del patrón diría que su fragmento
cubre una fracción de **todo** el repositorio. Un manifiesto completo que no es el del trabajo no concilia nada:
miente sobre la cobertura. Reparado en una línea.

**Y una falla preexistente, mía, de ayer.** `test_g1` del ejecutor buscaba la etiqueta
«variable del proyecto con valor», que `TD-464` renombró a «variable del proyecto que puede llevar un secreto, con
valor» sin actualizar la tabla de siembras: la prueba pasó a medir una regla que ya no existía y, al fallar, no
decía que la regla siguiera funcionando. Reparado y **atado**: `test_g0` deriva las claves de la tabla de
`revisar_salida.PATRONES`, así que renombrar una regla vuelve a fallar donde se ve por qué, y no en siete pruebas
parametrizadas a la vez. Lo que se siembra y no es un patrón —la dirección de correo— va nombrado aparte.

**Verificación.** `test_verificacion_executor.py` y `test_revisar_salida.py` **111 aprobadas**; el YAML validado con
`yaml.safe_load` y los condicionales de cada paso leídos del documento cargado; el reparto medido sobre los 90
archivos reales; y el fragmento 3 corrido de punta a punta con el camino exacto del flujo.

**Una cifra que conviene precisar.** El manifiesto completo del nivel 2, ya calculado sobre su propia lista, da
**2 946 pruebas en 89 archivos**, no en 90: `test_gi_reader_guards.py` está en `NIVEL2_FIJO` y **no tiene ninguna
función `test_`**. No es un defecto —es un módulo de análisis que otros importan, con el prefijo `test_` por la
convención del repositorio—, pero decir «90 archivos» sugiere noventa con pruebas, y son **89 con pruebas y uno de
análisis**.

**El diagnóstico quedó confirmado por la corrida misma.** `51201502386` terminó **`cancelled` a los 240 minutos
exactos**, igual que `51097656789` a los 120: el paso del nivel 2 quedó `cancelled`, las regresiones `skipped` y el
nivel 2 **se volvió a quedar sin cifras**. Dos cosas sí alcanzaron a correr, y conviene que consten: la
**equivalencia multiplataforma**, por su `if: always()`, y el **revisor de salida reparado por `TD-464`**, que pasó
en verde con la configuración `MRS_PHASE3_*` presente —que era justamente lo que antes lo volvía rojo—. El artefacto
de esa corrida no se pudo leer desde aquí: GitHub lo sirve desde un host que la red de esta sesión no permite.

**El camino del fragmento, corrido de punta a punta.** El fragmento 3 —los dos archivos más caros— sobre el candidato
`f45585f`: `ok: true`, **candidato inmutable** (la huella del inicio y la del final coinciden), **57 pruebas, 0
fallas, 0 errores, 0 omitidas, 0 omisiones por configuración**, manifiesto del fragmento **57 = 57** sin faltas ni
duplicadas ni inesperadas, 0 obreros caídos, y el manifiesto completo correcto: **2 946 pruebas en 89 archivos**, la
lista del nivel 2 y no el repositorio entero. Tardó **3 474,6 s** (58 min) con las cuatro particiones.

**Lo que ese tiempo dice del dimensionamiento, y es una limitación declarada.** `test_clinical_core_acid_base.py`
solo tardó **3 365 s** aquí, bastante más que su tiempo conocido: los tiempos guardados **subestiman** el coste en
esta máquina, por un factor de alrededor de 1,55 en el fragmento más pesado. Si los otros tres escalan igual
—2 080 s conocidos → unos 3 225 s—, más los **51 archivos sin tiempo conocido**, cada fragmento cabe en los 240
minutos con margen, pero **el margen no está medido en el runner**, sólo aquí. Si una corrida fragmentada volviera a
tocar el límite, lo que toca es subir el número de fragmentos, no el reloj.

---

## Ciclo `phase-5-case-workshop` · el circuito docente de casos, con sus cuatro verbos (2026-12-23)

### TD-473 · Generar, revisar, modificar y probar un caso sintético, de forma determinista — **ABIERTA (2026-12-23): la narrativa sigue siendo un hueco declarado**

**Dónde se detenía.** `curricular_program.propose` llega hasta la **especificación** y dice de sí misma que escribir
el caso «usa un modelo de lenguaje y es un paso autorizado aparte». Correcto para la narrativa; pero dejaba los cuatro
verbos del encargo sin ninguna pieza ejecutable, y con ellos sin circuito.

**Lo que `case_workshop.py` hace, y es determinista.** Genera el **esqueleto declarativo** —familia, identificador,
acciones definitivas, valores observables y bloque del motor— desde la propuesta y desde un caso de la familia
tomado como **plantilla declarada** (el primero por orden de su identificador, declarado y no elegido). Lo que no
viene de la propuesta se **hereda** y queda marcado como heredado, para que una persona docente vea qué cambió y qué
no. Medido sobre `gi_bleed`: plantilla `gi_bleed_57m`, tres bloques heredados y **cuatro huecos narrativos**.

**Lo que NO escribe, y por qué.** `presentation`, `history`, `examination` e `investigations` quedan **vacíos y
declarados como huecos**, uno por uno: son exactamente lo que un modelo escribiría y lo que la metodología no deja
que escriba una IA. Un borrador con huecos es un borrador, y el módulo lo dice de sí mismo.

**Los cuatro verbos, con su control.**

| Verbo | Qué deja | Su control |
|---|---|---|
| `generate` | el esqueleto, con huecos y heredados señalados | los campos narrativos **no están** en el caso |
| `review` | qué hay que mirar, **separando** hueco de heredado | nunca dice «listo para un residente» |
| `modify` | el cambio con **el valor anterior** al lado (FC 124 → 118) | una ruta que el caso no tiene **falla cerrado** |
| `probe` | si la plantilla se ancla y si una modificación vació un valor que la regla lee | vaciar un valor lo deja **sin anclar** |

**Una corrección de mi primer diseño de `probe`, que conviene que conste.** La primera versión comprobaba la presencia
de los valores autorizados dentro de `observable`, y eso habría dado un resultado **falso**: la regla certificada lee
quince valores y no todos viven en ese bloque —la hemoglobina, por ejemplo, viene del bloque del motor—. Lo que se
mide ahora es lo que de verdad decide: que la **plantilla** se ancle, con la propia `arrival.refusals` del
repositorio sobre el caso real del banco, y que ninguna modificación haya dejado en nada un valor que la regla lee.

**Ningún estado autoriza nada.** Ni `GENERATED`, ni `REVIEWED`, ni `MODIFIED`, ni `PROBED` habilitan el uso con
residentes: la validación clínica y la aprobación educativa son pasos **independientes** y ninguno ocurre aquí. El
piloto sigue pospuesto.

**Fronteras:** el módulo no importa `openai` ni `clinical_core`, no escribe nada —comprobado por árbol sintáctico— y
`modify` no muta el borrador de entrada.

Pruebas: `test_phase5_case_workshop.py`, **13 aprobadas**.

### TD-474 · Lo que falta para la segunda especialidad es el documento, y está medido — **ABIERTA (2026-12-23): la verificación documental es humana**

**Qué no se puede hacer, y por qué no es un pendiente de código.** El registro declara los programas **sin escribir
currículo**: las once competencias de Urgencia se ensamblan de los tres documentos que el repositorio ya verificó.
Añadir competencias a un marco cuyo documento nadie ha verificado sería **inventarlas**. Medido: Interna y Hospital
Medicine tienen **una** competencia cada uno —una muestra, no un marco— frente a las **once** de Urgencia, y su
estado de documento les impide leer la evidencia de cualquier encuentro real.

**Qué sí se preparó, y es lo que el encargo pide.** Que **el único obstáculo sea el documento**: cambiado el estado
**en una copia local**, el marco pasa a poder leer evidencia y se arma para una etapa de formación **sin tocar un
solo módulo**. Si algo más estuviera roto, esta prueba lo diría hoy y no el día de la verificación. Con su control:
el registro sigue diciendo `PROVISIONAL` después de la prueba, porque la copia no lo toca.

**Y qué parte del circuito no espera a nada.** El **taller de casos no depende del estado del documento**: trabaja
sobre la forma del caso y sobre la familia del banco, no sobre el currículo, así que puede ejercitarse hoy. Lo que
espera a la verificación es la **lectura de evidencia**, no la generación del esqueleto.

**Lo que queda es humano y va nombrado**: obtener y verificar el documento oficial de cada especialidad y ensamblar
sus competencias de ese documento (`E-C3`). La **aprobación educativa** es un paso distinto de la verificación, y
ninguno de los dos ocurre aquí.

Pruebas: `test_phase5_second_specialty_readiness.py`, **6 aprobadas** (19 con el taller).
## Reparación de lo que la confirmación sin vista previa destapó (2026-12-23) — `phase-5-promotion-repair`

### TD-481 · La promoción de la Enmienda 5 dejó dieciséis pruebas midiendo el estado anterior

**Qué pasó.** La confirmación integral **sin vista previa** de la promoción (corrida `51315404727`, cabeza
`9d876e5`, los diez fragmentos en `ubuntu-24.04`) terminó en rojo: 17 757 pruebas, **16 fallas**, 0 errores, 0
omisiones por configuración. Ninguna es una regresión fisiológica y ninguna es de plataforma: las dieciséis son
consecuencia de la promoción misma. Mientras la Enmienda 5 era un candidato, la condición `phase2_digest` de la
compuerta de la autoridad acotada de desarrollo de presión de GI no se cumplía, y dieciséis pruebas —y seis
documentos medidos— tenían escrito ese estado.

**Qué cambió de verdad al promover.** Medido, no supuesto:

- `runtime_shadow_evidence.core_lineage_ok()` pasa de `False` a `True`, y `core_lineage_reason()` queda vacía.
- Con la **configuración de desarrollo** que el arnés suministra —banderas del operador, entorno declarado,
  instantánea aprobada y concesión explícita—, la compuerta pasa de 9 de 10 a **10 de 10** y abre. Es la autoridad
  acotada que FD-P3-203, FD-PROMOTE-01 a 07 y FD-AUTHNE-01 a 12 **ya habían concedido** y que el linaje candidato
  retenía: no se concedió nada nuevo.
- En un **proceso ordinario**, que es el de la aplicación, la compuerta sigue cerrada: cumple **6 de 10** y faltan
  `authority_flag`, `approved_snapshot`, `environment` y `explicit_development_grant`.
- `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y el piloto sigue apagado.
- En el mapa de capacidades, `gi_pressure_authority` y `gi_norepinephrine_authority` pasan de
  `DORMANT_NOT_ACTIVABLE` a `WIRED_WITH_DEVELOPMENT_AUTHORITY`. Ninguna otra capacidad cambia de estado.
- La sesión de sombra de las dieciocho trayectorias deja de registrar el fallo `CoreLineageNotCertified`.

**Dos defectos de redacción que la promoción destapó.** Tres documentos construían la frase de la compuerta dando
por hecho que falla alguna condición: con cero fallas imprimían «y falla » con el nombre en blanco, y uno afirmaba
que el núcleo activo «hoy es una enmienda candidata». Las tres frases se reescribieron para que sean ciertas con y
sin condiciones que fallen, y para que digan **con qué configuración** se midió la compuerta, que antes no decían.

**Una medición que faltaba.** La compuerta se leía una sola vez, con la configuración de desarrollo del arnés.
Mientras el linaje era un candidato la diferencia no se veía, porque `phase2_digest` la cerraba en las dos lecturas.
Ahora `authority_gate()` y `certified_gate()` devuelven también la lectura de un **proceso ordinario**, y las pruebas
de «ninguna autoridad abre» se comprueban donde importa, que es ahí.

**Una taxonomía que estaba mezclada.** `core_lineage_ok` se publicaba entre las compuertas que **deben seguir
cerradas**. Mientras era un requisito pendiente, «cerrada» y «no se cumple» eran la misma cosa; con la promoción
dejaron de serlo, y `all_closed` habría dicho que algo que debía seguir cerrado se abrió. La fila pasó a
`requirements_met` y `all_closed` cubre sólo las que deben seguir cerradas, declaradas y no deducidas del valor.

**Un contrato que confundía dos caminos.** El registro de consolidación del opioide esperaba que una regeneración
bajo la otra condición del linaje difiriera en **cinco** rutas. Eran cinco cuando el único modo de estar en la otra
condición era pedir la vista previa. Con el núcleo CERTIFICADO de verdad, la bandera de la vista previa vale `None`
en el registro y en la regeneración, así que se mueven **cuatro**. El contrato compara ahora la bandera en vez de
darla por distinta.

**Estado.** Las dieciséis reparadas y verificadas; la confirmación integral se relanzó sobre la cabeza reparada. El
registro `PHASE2_AMENDMENT_5.json` **no se tocó**: ya decía que la confirmación sin vista previa se informa con la
entrega y no en el árbol, porque un árbol no puede contener el resultado de correrse a sí mismo.

**Abierto a decisión docente.** Que las dos capacidades de GI figuren como `WIRED_WITH_DEVELOPMENT_AUTHORITY` es el
efecto previsto de una autoridad ya concedida, no una autorización nueva. Si se quiere que siga retenida pese a la
certificación, hace falta una decisión expresa: hoy ninguna bandera de la aplicación la abre, y abrirla sigue
exigiendo las cuatro condiciones de configuración que un proceso ordinario no cumple.

### TD-481 · continuación — la confirmación sin vista previa encontró cinco fallas más, y sólo una era de la reparación

La confirmación integral sin vista previa de `67bc7cd` (corrida `51338691836`, diez fragmentos del nivel 3,
`ubuntu-24.04`) cerró con **seis fragmentos verdes y cuatro rojos**, y el job de conciliación en rojo detrás de
ellos. Entre los cuatro sumaban **cinco** pruebas fallidas, ninguna por omisión de configuración (0 en los cuatro).
Las cinco se reprodujeron en el entorno de referencia y se clasificaron corriendo los mismos cuatro archivos sobre
la **base** `3ef5efa`, no sobre el candidato:

| prueba | sobre `3ef5efa` | sobre `67bc7cd` | clase |
|---|---|---|---|
| `test_phase5_routing_priority::test_f2` | pasa | falla | **regresión de la reparación** |
| `test_screens_speak_the_readers_language[curriculum_runtime.py]` | falla | falla | anterior a la reparación |
| `test_decision_file_ids::test_a2` | falla | falla | anterior |
| `test_curriculum_assignment` (dos pruebas) | falla | falla | anterior |

**1 · La única regresión: un registro sellado que la reparación invalidó sin querer.** La reparación cambió
`test_integration_cost_analysis.py` —la taxonomía de las compuertas, que después de la promoción tenía que
distinguir una compuerta que DEBE SEGUIR CERRADA de un requisito que YA SE CUMPLE—, y ese archivo es una de las
**tres** partes que nombran al código generador de los dos registros de enrutado del 2026-12-22
(`test_routing_priority.generating_code()`: `physiology_view/__init__.py`, `test_integration_cost_analysis.py` y
`test_routing_priority.py`). La huella cambió y `historical_records.same_generating_code()` dejó de aceptar la
comparación, que es **exactamente** lo que ese contrato existe para hacer.

La respuesta no fue estrechar la huella a funciones —eso habría debilitado la garantía para conseguir verde— ni
reescribir el registro en el sitio, que el contrato prohíbe. Se sellaron dos **sucesores**:
`PHASE5_ROUTING_EXECUTION_FREQUENCY_SUCCESSOR.json` (`..._V2`) y `PHASE5_ROUTED_READER_REACH_SUCCESSOR.json`
(`..._V2`), cada uno nombrando a su primera representación por el digesto que el índice le fija. Las dos primeras
representaciones siguen donde estaban, **byte por byte**, indexadas y selladas.

Lo que el sucesor **no** hace: volver a correr el perfilador. La medición es un perfilado de la aplicación sobre dos
encuentros completos de AppTest, no una función de este árbol; sus cifras se **copian** y no se recalculan, y el
sucesor conserva el commit (`86ba95f0…`) y la fecha en que se midió, y lo dice dentro de sí mismo
(`succession.the_measurement_was_not_re_run`). Lo que sí se midió de nuevo, vivo y no declarado: que del código
generador sólo se movieron los dos archivos que la sucesión nombra, que el censo de hoy sigue siendo el que el
registro dice haber medido (118 sitios) y que la frecuencia por sitio del sucesor es, cifra por cifra, la de la
primera representación. `test_phase5_routing_priority.py` gana cinco pruebas (`f1b`, `f2b`, `f2c`, `f2d` y dos
aserciones nuevas en `f3`), y `test_f2` comprueba ahora las dos caras: con el código de hoy la huella **coincide**
con la de los registros vigentes y **no** con la de los primeros.

Consecuencias en cadena, todas medidas y ninguna editada a ojo: el índice pasa de 145 a 147 entradas y
`ALL_ENTRIES_DIGEST` se repinchó a `74e1ab38…`; `sealed_records_that_name_gi_bleed` pasa de 95 a 97 —las otras tres
cifras de esa medición (23, 3 y 480) **no** se movieron, porque ninguno de los dos sucesores lleva frecuencia
respiratoria—; y las dos capas que enumeran los registros `PHASE5*` los nombran, en su propia tupla, para que
«esta etapa no sella ninguno» siga diciendo algo.

**2 · El español de la barrera del intento activo.** `curriculum_runtime.MORE_THAN_ONE_OPEN` llegaba a la pantalla
sin traducción y el censo lo marcaba ya en `phase-5-integration`. Es el mismo hueco que `phase-5-case-workshop`
cerró con la misma traducción: aquí se cierra igual, porque esta rama es la que se certifica.

**3 · Dos ciclos no tomaron el mismo número de deuda: una deuda se continuó.** `test_decision_file_ids::test_a2`
contaba encabezados, no deudas, así que los segundos encabezados de `TD-440`, `TD-441` y `TD-465` —la misma deuda,
continuada ciclos después— le parecían colisiones. La diferencia no se puede adivinar del texto, así que ahora se
**declara**: el número se toma una vez, y todo encabezado posterior con ese número dice `· continuación`. Un segundo
encabezado sin la marca sigue siendo una colisión (`test_c2`, intacta) y una continuación de un número que nadie
declaró se informa aparte (`test_a4`, `test_c3`). `test_c4` es el control de la marca mal escrita: «(ver la
continuación al final)» dentro del título de apertura no convierte esa apertura en una continuación. El único
encabezado que no llevaba la marca era el segundo de `TD-441`, y se le puso.

**4 · El arnés del tablero no nombraba un ayudante que la página ya usaba.** `test_curriculum_assignment` compila
por AST dos funciones de `curriculum_runtime.py` y las ejecuta en un espacio de nombres **enumerado a mano**. Cuando
`TD-440` dio a la página un ayudante de nivel de módulo, `active_attempt_of`, y `render_dashboard` pasó a llamarlo,
las dos pruebas de visibilidad se caían con `NameError` dentro de la pantalla en vez de medir lo que dicen medir, y
el censo de objetivos dejó de proteger nada sin decirlo. Reparado donde estaba el defecto: el ayudante y las dos
constantes que lee se **compilan del mismo archivo** —no se sustituyen por una lambda—, y el espacio nombra ahora
**todo** lo que las dos pantallas alcanzan, sin lista de excepciones. La clase de defecto se cierra con una
medición: `namespace_gaps()` compara por AST los nombres libres de las funciones compiladas con las claves del
espacio, y su control comprueba que, si el ayudante no se compilara, el hueco se vería **por su nombre** y no como un
`NameError`. Dos pruebas más ejercitan el ayudante real, apagado y encendido el interruptor del operador.

**Lo que esto no toca.** Ni `clinical_core/`, ni el lector, ni las concesiones, ni las instantáneas, ni los
baselines, ni la autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y el piloto sigue apagado. Ninguna
tolerancia se movió y ningún registro sellado se reescribió.

**Pendiente.** La redacción en español de la barrera del intento activo no la ha revisado ninguna persona docente.
Y sigue abierta, de la primera parte de esta deuda, la decisión sobre qué cuerpo de `PHASE2_AMENDMENT_5.json` rige.

### TD-481 · continuación — la certificación integral cerró verde y el nivel 2 cerró rojo, y las 24 son anteriores

**La certificación integral de `f6c303f` cerró verde, sin vista previa.** Corrida `51367503674`: diez fragmentos del
nivel 3 más el job de conciliación, `MRS_CORE_CERTIFICATION_PREVIEW` **vacío**. **17.823 pruebas, 0 fallas, 0
errores, 66 omitidas y 0 omisiones por configuración**; `candidato_inmutable` verdadero y la misma huella al
principio y al final en los diez; el mismo `manifiesto_completo` (digesto `7cc33025f505`, 17.548 pruebas) en los
diez. Las **vistas** de los diez fragmentos suman **17.548 exactas** (86 + 493 + 865 + 1109 + 1345 + 2000 + 2483 +
2892 + 3281 + 2994): cada prueba del manifiesto vista una vez y sólo una, con `faltan 0, duplicadas 0, inesperadas
0` en la conciliación. PostgreSQL `LEVANTADO` en seis fragmentos y `NO_HACE_FALTA` en los otros cuatro.

**La Enmienda 5 corrió sobre su propio núcleo certificado, comprobado y no supuesto.** `git diff 1f1d13e4 f6c303f
-- clinical_core/` es **vacío**: el paquete es byte a byte el del candidato certificado. Y el digesto recalculado en
vivo, `amended_core_digest_now()`, da `4cf26c7d…`, que es el `certified_core_digest` del registro. Una
re-verificación del **mismo** núcleo no es una representación nueva, así que no exige un registro sucesor;
`PHASE2_AMENDMENT_5.json` lleva pin de bytes en el índice y no se tocó.

**Las 66 omitidas, medidas.** Un barrido AST del árbol encontró 66 llamadas de omisión, 57 fuera de las tres marcas
del criterio. Ninguna de las tres clases que dependen del entorno se disparó: los dos archivos que las llevan
—`test_tools_pilot_preflight.py` en el fragmento 3 y `test_the_image_bank.py` en el 4— salieron con **0 omitidas**.
Los motivos reales, medidos corriendo quince de esos archivos en el entorno de referencia (551 aprobadas, 58
omitidas), son condiciones del caso: 30 «this case does not describe a patient who is free of pain», 25 «this case
inherits the family's arrival pain», 2 «only the held-order scripts», 1 «no such case pe_70m». Y los skips de la
compuerta de linaje son **complementarios por diseño**: se disparan sólo con el núcleo en `CANDIDATE`, y con la
Enmienda 5 ya `CERTIFIED` corren, mientras se omiten los de «la ventana del candidato está cerrada».

**El nivel 2 (`51367673589`) cerró rojo: 24 fallas en siete archivos de `clinical_core`.** Fragmentos 0, 1 y 2
rojos y el 3 verde; 0 omisiones por configuración y candidato inmutable en los cuatro.

| fragmento | pruebas | fallas | archivos con fallas | expirados |
|---|---|---|---|---|
| 0 | 928 | 5 | `closure_guard`, `distributive_tone` | — |
| 1 | 948 | 14 | `opioid_migration`, `oxygenation_link`, `tone_domain` | `acs_migration`, `consciousness_audit` |
| 2 | 955 | 5 | `systemic_stress`, `asthma_distress_migration` | — |
| 3 | 57 | 0 | — | — |

**Las 24 son anteriores, y la evidencia es dura.** Se descargaron los logs de los fragmentos 0, 1 y 2 de la corrida
`51246367110`, sobre la base de integración `3ef5efa`: **5, 14 y 5 fallas, en exactamente los mismos siete
archivos**. El mismo patrón —0, 1 y 2 rojos, 3 verde— aparece en `51270021976`, sobre `ee359e0`. No las trajo la
promoción de la Enmienda 5 ni la reparación de esta deuda. Lo que **sí** varía entre corridas son los archivos que
expiran (la base perdió `encephalopathy`; esta corrida, `acs_migration` y `consciousness_audit`): el tiempo de
espera de 5 400 s por archivo está justo, y eso es otra cosa que las fallas.

**La diferencia CI–referencia es real y no se atribuye a la plataforma.** Los dos archivos del fragmento 2 pasan en
el entorno de referencia: **114 aprobadas, 0 fallas, en 4 438 s**. Como la configuración del nivel 2 y la del nivel
3 son idénticas salvo el tiempo de espera y las particiones, quedaba viva una hipótesis concreta: que el ejecutor
reparte entre cuatro obreros en paralelo y la reproducción había sido secuencial, de modo que la causa fuera un
recurso compartido entre procesos. Se midió: el **fragmento 2 completo**, con el propio ejecutor, su reparto y sus
cuatro obreros, sobre el mismo `f6c303f` y con la misma huella (`30cb24cf…`), da **955 pruebas, 0 fallas, 0 errores,
0 omitidas**, manifiesto 955/955 cerrado y `ok` verdadero — el mismo número de pruebas que CI recogió, con cero
fallas. **El paralelismo queda descartado como causa.** Lo que queda es una diferencia del runner que todavía **no
está explicada**, y nombrarla exige saber qué pruebas fallan, no sólo en qué archivos: de ahí `TD-485`.

**La promoción técnica de la Enmienda 5 no se declara cumplida.** La certificación integral está verde y el núcleo
es el suyo, pero el nivel 2 sigue rojo sobre el mismo candidato y esas 24 fallas son de `clinical_core`.

### TD-484 · El criterio de «omisión por configuración» se escribía a mano, y por eso se quedó corto

`OMISION_POR_CONFIGURACION` clasifica por **coincidencia de texto** en el mensaje del skip, contra una tupla de tres
marcas. El barrido AST del 2026-12-23 encontró 66 motivos de omisión en el árbol y **tres** que dependen del
entorno y no de la condición del caso quedaban fuera: `No pack in this checkout`, `the commit where Phase 0 started
is not in this clone` y `the failed encounter's store is not on disk in this environment`. En esas tres la prueba es
obligatoria y no corrió porque a **esta copia** le faltaba algo, que es justo lo que el criterio existe para
impedir.

El hueco era **latente, no activo**: ninguna se disparó en la certificación integral, así que el «0 omisiones por
configuración» de esa corrida es correcto y no esconde ninguna prueba obligatoria saltada. Por eso añadirlas
endurece el criterio sin reescribir ninguna cifra ya informada.

Y porque una lista escrita a mano puede volver a quedarse corta, el informe gana `omisiones.por_motivo`: **cada**
motivo de omisión con su conteo, clasificado o no, leído entero del XML. El criterio sigue gobernando el verde; lo
que ya no puede pasar es que un motivo nuevo no esté en ninguna parte del informe. Medido por `test_p6`, `test_p7` y
`test_p8` de `test_verificacion_executor.py`, la última sobre el repositorio real.

### TD-485 · Una corrida remota se podía clasificar por archivo, pero nunca por prueba

El log de pytest de cada archivo se escribe en `salida/logs/<archivo>.log`, que queda **dentro del artefacto**, y la
salida estándar del ejecutor imprime el informe **sin** `por_archivo`. Consecuencia: el log de una corrida de GitHub
Actions dice cuántas fallas hubo y en qué archivos, y nunca cuáles pruebas. El 2026-12-23 eso dejó las 24 fallas del
nivel 2 clasificables sólo por archivo, justo cuando hacía falta nombrarlas para explicar la diferencia
CI–referencia. El artefacto no se puede descargar desde esta sesión: vive en
`productionresultssa32.blob.core.windows.net`, que la red de la sesión no permite (HTTP 403 del proxy, tres veces,
sobre los tres fragmentos).

El identificador ya estaba calculado —`_contar` lo reconstruye para conciliar contra el manifiesto—, así que lo
único que faltaba era separar los que fallaron y subirlos al informe: `pruebas_fallidas`, en la **raíz**, que es lo
que el ejecutor imprime. Los errores cuentan igual que las fallas, porque para JUnit son otro atributo y una
excepción en una fixture no es una falla. Medido por `test_p1` a `test_p5`: el identificador es el mismo que da
`--collect-only` (`test_p2`), una corrida verde no nombra ninguna (`test_p3`), un error también se nombra
(`test_p4`) y el campo viaja en lo que se imprime, no sólo en lo que se archiva (`test_p5`).

**Pendiente de decisión.** Permitir el host del artefacto en la red de la sesión sigue sin pedirse: con el
identificador en el log ya no hace falta para clasificar, pero sí haría falta para leer el *traceback*.

### TD-486 · El tiempo de espera por omisión era un piso, y se usaba como si fuera un techo

`TD-463` ya había encontrado esto en los censos y lo había resuelto **sólo** para ellos, subiéndolos a 5 400 s. El
piso de 1 800 s es común a todos los niveles, así que el defecto seguía vivo fuera de los censos: el 2026-12-23 un
nivel 1 mató a `test_spanish_sentinel.py` en los 1 800 s exactos y dejó la corrida con **125 de sus 173 pruebas**,
con aspecto de incompleta por otra causa. Corrido solo y sin competencia, ese archivo tarda **1 987 s** (`real`
33 m 07, `user` 32 m 28: casi sin contención). No cabía ni en el mejor de los casos.

En vez de subir otra constante a mano —que es lo que volvería a quedarse corto— el techo se **deriva de la base de
tiempos medidos**: `techo_de_espera()` devuelve tres veces el archivo más lento conocido, redondeado al minuto y
nunca por debajo del piso. Hoy son **4 560 s**, contra los 1 515 s del más lento medido. Se mide contra el peor de
**toda** la base y no contra los archivos de la lista a propósito: el archivo que motivó esto no estaba en la base,
y uno ausente entra con la mediana. Quien pide `--timeout` manda el suyo, igual que en los censos. Medido por
`test_p9` (sobre la base real) y `test_p10` (el nivel sube el techo, y respeta el pedido).

### TD-487 · El nivel 2 declaraba una compuerta del lector que recoge cero pruebas

`NIVEL2_FIJO` lista `test_gi_reader_guards.py` como compuerta del lector, y ese archivo **no es una compuerta**: es
un módulo de análisis —`_row`, `live_reader_ids`, `inventory`, `by_kind`, `consequences`— y recoge **cero** pruebas.
Un barrido de los 90 archivos del nivel 2 (2 946 pruebas) confirmó que es el único que recoge cero. La compuerta
ejecutable del lector y de los mecanismos dormidos es `test_phase3_dormant_guards.py`, con **41** pruebas, y
**ningún** patrón de la lista la alcanzaba. El nivel 3 sí la corre, así que la garantía no se perdió en ninguna
certificación integral; lo que no era cierto es que el nivel 2 la llevara.

Reparado añadiendo la compuerta real a la lista. El archivo de análisis se **conserva**, porque cuesta cero y así
sus pruebas entrarían solas si algún día las tiene. Medido por `test_p11` y `test_p12`, sobre el repositorio real y
contando **pruebas**, no archivos: lo que engañó una vez fue contar archivos.

**Consecuencia que hay que decir:** el nivel 2 pasa a correr 41 pruebas más, así que una corrida suya ya no es
comparable archivo por archivo con las anteriores a este cambio.

### TD-490 · El nivel 2 certificaba fuera del entorno de referencia, y nada lo comprobaba

**Qué pasó.** Las 24 fallas del nivel 2 —5, 14 y 5 en tres fragmentos, repetidas en cuatro corridas sobre tres
candidatos distintos— quedaron **nombradas** por fin con el campo `pruebas_fallidas` de `TD-485`, sobre la corrida
`51441634182` (candidato `5584f44`). Son **todas** de la misma clase: reproducción exacta de un registro sellado
(`test_the_record_comes_from_the_frozen_package_and_is_reproduced_live`, `test_the_readiness`,
`test_the_*_record_is_reproduced_on_its_tree`, `test_the_predecessor_*`) en siete archivos
(`closure_guard`, `distributive_tone`, `opioid_migration`, `oxygenation_link`, `tone_domain`, `systemic_stress`,
`asthma_distress_migration`).

**La causa ya estaba medida y escrita en el propio flujo**, el 2026-12-22, en el comentario del trabajo `focalizada`:
glibc 2.43 difiere de glibc 2.39 en `atanh` —2 de 160 evaluaciones de la huella numérica, 1 ULP cada una—, que es la
función de la que sale la magnitud `y` del registro del asma, y por eso «una certificación exacta sobre una imagen más
nueva NO PUEDE cumplir la condición de reproducción histórica». La decisión que se tomó entonces —pedir la imagen por
su **nombre**— se aplicó a `nivel3` y a `focalizada`. **A `nivel2` no**, porque el proceso independiente de
equivalencia multiplataforma vivía dentro de ese trabajo y necesita, justamente, una plataforma distinta de la
referencia. Las cuatro corridas del nivel 2 usaron `ubuntu-26.04` (medido en los logs de los siete trabajos), y su
propio paso de equivalencia lo dijo en la misma corrida: `misma_plataforma: false`, 2.39 contra 2.43,
`SOLO_MAGNITUDES_DIFIEREN`.

**Lo que NO era la causa**, y conviene que conste porque se midió antes: el reparto en cuatro obreros. El fragmento 2
completo, reproducido en el entorno de referencia con el mismo ejecutor, el mismo reparto y la misma huella del
candidato, dio **955 pruebas, 0 fallas** —el mismo número de pruebas que CI y cinco fallas menos—.

**Por qué pudo pasar inadvertido:** de los 90 archivos de la lista fija, **21** traen la prueba de reproducción
exacta, y sólo fallan los 7 cuya ruta numérica llega a `atanh`; los otros 14 pasan en la imagen nueva. Y, sobre todo,
**nada en el repositorio leía `.github/workflows/verificacion.yml`**: cuando `ubuntu-latest` dejó de ser la imagen de
referencia, el nivel 2 siguió midiendo en silencio y entregó fallas que ninguna lectura del código explicaba.

**Reparado en tres piezas.** Ninguna es una excepción, una tolerancia ni una omisión:

1. `nivel2` pide `ubuntu-24.04` **por su nombre** y CPython `3.11.18` **exacto**, igual que los otros dos.
2. `nivel2` trae la **misma** compuerta de huella numérica que `nivel3`, con el mismo cuerpo y antes de correr una
   sola prueba: si GitHub retira esa imagen, el trabajo **se detiene** en vez de medir en otra plataforma. Pedir la
   imagen por su nombre arregla el hoy; la compuerta arregla el mañana, que es la causa raíz.
3. El proceso de equivalencia multiplataforma se muda a un trabajo propio, `equivalencia`, que **conserva**
   `ubuntu-latest` —lo necesita para tener algo que medir—, su `continue-on-error` y su artefacto. Así no se pierde
   ninguno de los dos procesos que el mandato del 2026-12-22 pidió mantener separados.

Fijado por la serie **Q** de `test_verificacion_executor.py` (`test_q1` a `test_q4`), con sus cuatro controles
negativos comprobados uno por uno sobre el flujo real: devolver el nivel 2 a `ubuntu-latest`, quitarle la compuerta,
devolver la equivalencia a su interior o aflojar la versión de CPython hacen fallar la prueba que les corresponde. La
serie **no usa PyYAML**: no está en `requirements-dev.txt` ni en el lock, así que pedirlo habría convertido la serie en
cuatro omisiones silenciosas dentro del mismo CI que pretende proteger, y añadirlo al lock sería tocar el entorno de
referencia fijado por un asunto de herramienta.

**Lo que esta reparación NO resuelve, y es una limitación, no un pendiente de implementación:** los registros sellados
del núcleo **no son reproducibles bit a bit sobre otra biblioteca matemática**. Fijar el runner devuelve la
comparabilidad con la referencia; no vuelve portable la fisiología. La magnitud está medida —1 ULP, relativa ~2e-16— y
**sin límite aprobado**, porque fijar un límite por tipo de magnitud es una decisión docente que el mecanismo de
equivalencia dice expresamente que no toma. Queda donde estaba: declarada y con su cifra.

**Confirmado sobre el candidato reparado.** Corrida `51471230944`, candidato `698945cbe34bd87dcb07ced2aa7e758a7b7aa0a0`,
con `inputs[nivel2]=si`. Los cuatro fragmentos cerraron en `success`, los cuatro en `ubuntu-24.04`, los cuatro con la
compuerta nueva informando `es_la_referencia: true` y `cuantas_difieren: 0` antes de correr una sola prueba:

| fragmento | archivos | pruebas | fallas | errores | omitidas | manifiesto |
|---|---|---|---|---|---|---|
| 0 | 30 | 1132 | 0 | 0 | 1 | 1132 / 1132 |
| 1 | 30 | 843 | 0 | 0 | 0 | 843 / 843 |
| 2 | 29 | 955 | 0 | 0 | 0 | 955 / 955 |
| 3 | 2 | 57 | 0 | 0 | 0 | 57 / 57 |
| **total** | **91** | **2987** | **0** | **0** | **1** | **cerrado** |

`ok: true` en los cuatro, `candidato_inmutable: true`, misma `huella_fin`
(`9e9ef2e604d24a4300cde83c3ad3214899ce8348d33d7a6c387c62c9a6c53005`), `omisiones_por_configuracion: 0`,
`obreros_caidos: 0`, `archivos_sin_terminar: []`, `pruebas_fallidas.identificadores: []`, PostgreSQL `NO_HACE_FALTA`.
La única omisión es la de siempre (`no such case pe_70m`, 1), que el propio ejecutor **no** clasifica como de
configuración. El trabajo `equivalencia` separado cerró en `success` en 29 s, en `ubuntu-26.04`, con la medición
intacta: `misma_plataforma: false`, 2.39 contra 2.43, 160 hojas, `SOLO_MAGNITUDES_DIFIEREN`. Separarlo no le quitó
nada, que era la condición de la tercera pieza.

**La comparación no es de igual a igual en el conteo, y conviene decirlo:** el rojo (`51441634182`, `ubuntu-26.04`)
llevaba 90 archivos y 2946 pruebas; el verde lleva 91 y 2987. La diferencia es **un** archivo y **41** pruebas, y es
exactamente `test_phase3_dormant_guards.py`, que entró a la lista fija el mismo día por el asunto de la compuerta del
lector (ver el comentario de la lista en `verificacion.py`) y no aparece en los logs del rojo. Lo que sí es de igual a
igual es lo que importaba: los **siete** archivos que fallaban son los mismos y los siete están verdes, con la
demostración previa de la focalizada `51465788523` —mismo SHA `5584f44`, mismos siete archivos, `ubuntu-24.04`, 455
pruebas, 0 fallas— aislando la imagen como única variable.

`test_gi_reader_guards.py` sigue siendo el único archivo del nivel que recoge **cero** pruebas, y eso ya está resuelto
y escrito donde corresponde: es un módulo de análisis que importan otros siete archivos de prueba, y la compuerta
ejecutable que se creía suya es `test_phase3_dormant_guards.py` —la que acaba de entrar, con sus 41 pruebas—.
## El taller docente de casos en una pantalla real (2026-12-23) — `phase-5-case-workshop`

### TD-482 · El circuito de casos existía sólo en las pruebas, y la rama arrastraba tres huecos

**Qué faltaba.** `case_workshop.py` (`TD-473`) tenía los cuatro verbos —generar, revisar, modificar y probar— y
ninguna pantalla. Un circuito que sólo existe en las pruebas no es un circuito docente: es una biblioteca.
`case_workshop_screen.py` es el sitio donde una persona docente lo recorre, dentro del portal docente, **apagado por
omisión** (`MRS_CASE_WORKSHOP`) y sin escribir nada: el borrador vive en la sesión del navegador, y dos pruebas
comprueban que no aparece ni en el banco de casos ni como intento. Ningún estado del taller habilita el uso con
residentes, y la pantalla lo dice en su propio texto.

**Qué se decidió no hacer.** La pantalla **no** filtra los marcos provisionales. El taller no lee la evidencia de
ningún encuentro —construye una especificación y un esqueleto—, así que un marco sin documento verificado puede
proponer un caso; lo que no puede es esconder que es provisional, y la pantalla lo dice al elegirlo.

**Tres huecos anteriores a esta línea, que el censo destapó.** No los produce este trabajo; los encontró:

- **El censo de idioma eximía una forma de frase.** `\.\*` estaba en el filtro de «parece una expresión regular»,
  de modo que cualquier texto que cerrara una negrita con punto —`**1 · Generated.** The ...`— quedaba fuera del
  censo y podía quedarse en inglés. Medido **antes** de quitarlo: ninguna cadena de ninguna pantalla dependía de esa
  exención salvo las de esta pantalla, así que el censo queda **más estricto** y no se afloja nada.
- **El mensaje de la barrera del intento activo único no tenía español.** Es el mismo hueco que `TD-479` registra en
  la otra línea: existe en las dos, lo que dice que viene de la base compartida y que la integración lo cierra una
  sola vez.
- **El conteo de módulos raíz seguía fijado en 351.** `case_workshop.py` lo movió a 352 sin repinchar —el ciclo
  anterior de esta rama dejó cinco guardas en rojo— y la pantalla lo lleva a 353. Siete guardas repinchadas con su
  motivo declarado; lo que cada una protege, que **su** paquete no añada un módulo raíz, se comprueba igual, porque
  el número es compartido y lo mueve cualquier línea que añada uno.

**Y un cuarto, del ejecutor.** El ejecutor escalonado decide si levanta un PostgreSQL desechable **leyendo el texto
de cada archivo** en busca de `MRS_TEST_POSTGRES_URL`. Un archivo que necesita PostgreSQL a través de un arnés
importado es invisible para esa heurística: la primera corrida de las pruebas de esta pantalla omitió **cinco**
variantes de PostgreSQL «por configuración», y el informe decía `NO_HACE_FALTA`. Nombrar la variable en el módulo es
la declaración que el ejecutor lee, y con ella las 17 pruebas corren (`LEVANTADO`, 0 omisiones). Lo mismo le pasa a
`test_phase5_demo_route_feedback.py` en la otra línea, con seis. Queda **abierto**: si el ejecutor debe seguir un
nivel de importación en vez de leer sólo el texto del archivo es una decisión de diseño del ejecutor, y hacerlo
pondría a pedir cluster a muchos más archivos, con lo que eso cuesta en cada corrida.

**Lo que NO se pudo mirar, y por qué.** Esta sección **no tiene captura visual**. Lo verificado es su conducta sobre
la aplicación real con `AppTest` —que el título aparece en el portal docente, que un residente no la ve aunque el
interruptor esté encendido, que los cuatro verbos se dibujan sin excepción y que no se escribe nada—, pero eso no
dice si algo se recorta o se parte. Las dos cosas que faltan para capturarla con la skill `ux-antes-despues`, que es
la que aísla el navegador sin red ni credenciales, están nombradas:

1. su `entorno.py iniciar` arma el entorno del servidor desde una lista fija (`MRS_AUTH_MODE`, `MRS_DATABASE_URL`,
   `MRS_OFFLINE_CASES`, …) y **no tiene manera de pasar una bandera del operador**, así que no puede levantar un
   servidor con `MRS_CASE_WORKSHOP` encendido. Haría falta una opción acotada, del tipo `--extra MRS_X=Y`, que sólo
   admita nombres `MRS_*` y por omisión no cambie nada;
2. los dos perfiles de captura (`perfil_encuentro_clinico.json`, `perfil_hemorragia_digestiva.json`) son del
   **encuentro del residente**: ninguno entra al portal docente, y la skill dice expresamente que no se le exigen a
   una pantalla pasos que no tiene. Haría falta un perfil docente.

No es una comparación ANTES/DESPUÉS pendiente: la sección es nueva y no hay ANTES con que compararla. Es una captura
de un solo lado que hoy no se puede tomar con el aislamiento que la skill garantiza, y tomarla sin ese aislamiento
sería peor que no tomarla. Lo mismo vale para la sección de la ruta de demostración (`TD-477`).

**Sin:** fisiología nueva, parámetro elegido o calibrado, cambios en `clinical_core/`, el lector, los baselines ni
ningún registro sellado; sin ampliar ninguna autoridad; sin IA en ninguna ruta del taller ni de la pantalla; sin
puntaje; sin iniciar el piloto.

**Cerrado el hueco de captura visual, y los dos defectos que la captura destapó (2026-12-23).** El hueco que esta
entrada dejaba abierto era que la skill `ux-antes-despues` **no podía capturar ninguna sección del portal docente**:
`entorno.py iniciar` armaba el entorno del servidor desde una lista permitida sin forma de añadir un interruptor de
la aplicación, y la base sintética sólo creaba cuentas de **residente**. Dicho de otro modo: toda pantalla docente
que este proyecto añadiera era inverificable visualmente, por construcción.

Lo que se hizo, en la skill y no en la aplicación: `--extra MRS_X=Y` en `iniciar`, que **no** toca la lista
permitida —esa lista impide que una clave, un token o un proxy del proceso que lanza llegue a la aplicación, y eso
no cambia— sino que añade un interruptor escrito a mano, limitado a nombres `MRS_*`, rechazando cualquiera que
parezca una credencial o un proxy, sin reemplazar lo que la corrida ya fija y quedando escrito en el manifiesto con
su valor; una cuenta **docente** sintética por tamaño y uso en la base de la corrida; un campo `rol` en el perfil,
que sin declararlo sigue entrando como residente; cuatro acciones nuevas del vocabulario de pasos (`expandir`,
`elegir`, `escribir`, `desplazar`); y el perfil `perfil_taller_docente.json`. La corrida real: cinco capturas,
cero problemas, cero destinos no locales en el net log de Chromium y cero peticiones externas abortadas.

Y entonces la captura hizo lo que la captura sirve para hacer: **encontró dos defectos que ninguna prueba veía.**

1. **Los pasos 3 y 4 del taller eran inalcanzables en la página real.** El borrador colgaba de la pulsación de
   «Build the draft», y escribir un valor es un rerun de Streamlit, donde un `st.button` vuelve a valer `False`: la
   sección se truncaba justo antes de modificar, así que nadie podía ver nunca una modificación ni su prueba. Lo
   que se recuerda ahora en la sesión es la **pregunta** —que se pidió un borrador—, no el borrador: el borrador se
   vuelve a derivar, determinista, de lo que los desplegables digan en cada rerun. Comprobado recorriendo la página
   con `AppTest`, no leyendo el código (`test_d5`).
2. **La tabla de lo heredado salía vacía en todas sus filas.** Cruzaba `inherited_values_to_confirm` —que son
   secciones del caso: `engine`, `observable`, `patient`— contra `observable_values` —indexado por observable:
   `sbp`, `hr`…—, y su encabezado prometía un valor que nunca estaba. Ahora dice, por sección, cuántos valores
   trajo del molde (7, 15 y 5); el detalle sigue arriba, en el esqueleto del paso 1. Guarda y español en `test_c5`
   y `test_c6`.

**Sigue abierto.** La redacción en español del taller y de la barrera del intento activo no la ha revisado ninguna
persona docente. Y el ejecutor escalonado sigue decidiendo si levanta PostgreSQL leyendo el texto de cada archivo:
un archivo que lo necesita por un arnés importado sigue siendo invisible para esa heurística.

### TD-488 · El circuito docente de casos se probaba con una familia, y con la plantilla equivocada en otra

El taller de casos —generar, revisar, modificar, probar— se ejercitaba **sólo** con `gi_bleed`, así que de sus
pruebas no se podía saber si servía para el banco o sólo para esa familia. Medido el 2026-12-23 sobre las **doce**
familias y sus **31** variantes:

- el circuito **corre entero en las doce**, con sus cuatro estados, sin campos declarativos faltantes y con los
  cuatro huecos narrativos declarados en todas;
- de las 31 variantes, **29 se anclan y 2 no**: `bradycardia_avb3_78f`, que declara bloqueo AV completo, y
  `anaphylaxis_63m_betablocked`, que declara fibrilación auricular. Las dos por la **misma** causa, y la dice la
  regla certificada del arribo con sus propias palabras: *only a sinus arrival is anchored*.

Esas dos **no son un defecto** del taller ni de la familia: son el alcance de la regla, y el taller ya lo informaba
por su nombre en vez de fallar en silencio. El defecto era otro, y estaba escondido detrás de la única familia que
se probaba: **la plantilla por omisión es la primera variante por orden de identificador**, y en `bradycardia` ésa
es justamente la que no ancla, de modo que la familia entera parecía inservible. En `anaphylaxis` el mismo problema
no se veía, porque allí la primera sí ancla.

**Lo que se hizo.** `templates_of(family)` enumera las plantillas de la familia con si se anclan y por qué no,
**leído** de `arrival.refusals` y sin recalcular nada; `generate` y `circuit` aceptan `template_id` y **fallan
cerrado** —diciendo cuáles tiene la familia— si se pide uno que no existe; y la revisión ofrece las anclables y las
no anclables con su motivo. La elección **por omisión no cambió**: pedir una plantilla es una capacidad nueva, no un
cambio de la anterior, porque si cambiara, los esqueletos generados antes dejarían de ser reproducibles
(`test_f5` lo mide familia por familia).

**Lo que no se hizo, a propósito.** El taller **no elige** por nadie: el inventario enumera y no recomienda
(`test_f7` comprueba que no trae ningún campo de recomendación). Ampliar la regla del arribo a un arribo no sinusal
sería tocar fisiología certificada y es una decisión clínica, no de código. Y ningún estado del taller autoriza nada:
la validación clínica y la aprobación educativa siguen siendo pasos independientes que no ocurren aquí.

**Y en la pantalla, que es donde el defecto se veía.** El taller podía saberlo todo y la persona docente seguir
atascada: la pantalla generaba con la plantilla por omisión y no había forma de cambiarla. Ahora hay un desplegable
de plantilla cuya **primera opción sigue siendo la declarada**, que rotula «no se ancla» las que la regla rechaza y
que avisa, cuando la elegida es una de ésas, que otra plantilla de la misma familia puede anclarse. La pantalla
tampoco elige: ofrece con el motivo a la vista. Comprobado **por la página real** con `AppTest`, no leyendo el
código: en `bradycardia`, la plantilla por omisión deja el paso 4 en «no se puede anclar», y eligiendo
`bradycardia_bb_54f` el mismo paso pasa a «se puede anclar».

**Medido:** `test_phase5_case_workshop.py` pasa de 13 a **20** pruebas (serie F, siete nuevas) y
`test_phase5_case_workshop_screen.py` gana tres (serie e); los cuatro archivos que tocan el taller y el censo de
idioma dan **73 aprobadas y 8 omitidas**.

**Pendiente.** La redacción en español de los tres textos nuevos de la pantalla no la ha revisado ninguna persona
docente, y las capturas ANTES/DESPUÉS de este desplegable **no se tomaron**.

### TD-489 · La pantalla del taller decía que el único programa verificado era provisional

Encontrado **mirando una captura**, no leyendo el código: en la sección del taller, bajo
`EMERGENCY_MEDICINE_REFERENCE` —el único marco cuyo documento oficial está verificado— aparecía el aviso «This
programme is provisional: its official document has not been verified, so it may not read the evidence of any real
encounter».

La causa: la pantalla leía `program["official_document"]["verified"]`, y **ningún** programa tiene esa clave. La
condición era, por tanto, siempre falsa, y el aviso salía en los tres marcos. La clave real es `document_state`
—`VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT` para Urgencia y `PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM` para
Interna y Hospital Medicine— y quien decide si un estado permite leer evidencia es `may_read_evidence`, que falla
cerrado.

Por qué importa más que un rótulo: el aviso habla de la **verificación documental**, que es el paso que la
metodología mantiene independiente de todo lo demás, y decía de un marco verificado lo contrario de lo que el
registro declara. Una pantalla que se equivoca al decir qué está verificado es peor que una que no lo diga.

Reparado leyendo `document_state` y llamando a `may_read_evidence` en vez de volver a escribir la regla en la
pantalla. Medido **por la página real** con `AppTest` (`test_e4`): con el programa de Urgencia el aviso **no**
aparece, y al cambiar a un marco provisional aparece.

### TD-491 · El cuarto verbo del taller decía «anclable» de esqueletos que la regla no habría anclado

*(En esta rama falta `TD-490`, que vive en `phase-5-promotion-repair`: el nivel 2 certificaba fuera del entorno de
referencia. No es un número saltado.)*

**Qué pasó.** `case_workshop.probe` --el cuarto verbo del taller docente de casos, «probar»-- medía el anclaje de la
**plantilla** de la que venía el esqueleto, nunca el del esqueleto. Y la plantilla sí ancla. Con eso informaba
`the_skeleton_is_anchorable: true` de borradores que la regla certificada del arribo **no** habría anclado, porque les
faltaban seis de los quince valores que esa regla lee.

**La causa, y es de diseño.** `NARRATIVE_FIELDS` trata `investigations` como un hueco narrativo entero, de los que el
taller declara y no rellena. Pero ese bloque es **mixto**: ahí viven los informes que sí escribe una persona --la
radiografía, el ecógrafo, el sedimento-- y también `lactate_mmol_l`, `hb_g_dl`, `potassium_mmol_l`, `abg_paco2`,
`abg_hco3` y `abg_fio2_percent`, que son valores autorizados y los lee `arrival.AUTHORED_ITEMS` por las rutas que el
núcleo publica en `opioid_reference.TRUTH_PATHS`. Al dejar el bloque entero como hueco, el esqueleto salía sin lactato,
sin hemoglobina, sin potasio y sin gasometría.

**Medido, no supuesto.** Sobre las doce familias del banco, con la plantilla por omisión de cada una:

| | esqueletos que la regla ancla de verdad | lo que el verbo anterior informaba |
|---|---|---|
| antes | **0 de 12** | **11 de 12** |
| después | **11 de 12** | 11 de 12 |

La doceava es `bradycardia`, cuya plantilla por omisión es `bradycardia_avb3_78f`: la regla certificada sólo ancla un
arribo **sinusal** y ese caso declara bloqueo AV completo. Se rechaza **por nombre**, con las palabras de la regla, y
eso ya estaba declarado en `templates_of`. No es un defecto: es el alcance de la regla.

**Reparado en dos mitades, porque el defecto tenía dos.**

1. **El esqueleto declara lo que la regla lee.** `generate` hereda de la plantilla **declarada** los valores
   autorizados que caen en un bloque narrativo, por las rutas por las que el núcleo los lee, y los registra uno por uno
   en `inherited_authored_values`. Ninguna magnitud se inventa: cada una es, exactamente, la de la plantilla que se
   nombró, y una prueba lo compara valor por valor. Con el estudio se hereda su `duration_min`, porque un resultado sin
   duración existiría sin poder pedirse en la sala. La prosa que `TRUTH_PATHS` también nombra **no** se hereda.
2. **Probar corre.** `probe` lee ahora el arribo **propio** del borrador con la misma regla certificada, y lo
   **integra** por los mecanismos comunes del núcleo (`phase5_families/draft_course.py`, 10 minutos por omisión),
   informando lo que la sala leería minuto a minuto.

**Qué NO corre, que es la otra mitad del resultado:** ningún escritor de enfermedad. Están indexados por el
identificador del caso **en el banco**, y un borrador no está en él, así que dárselos sería inventarle fisiología. De
modo que el verbo prueba dos cosas y no una tercera: que el arribo del borrador **se ancla** y que el núcleo lo
**integra sin inventar un curso**. El curso de la enfermedad llega cuando el caso entra al banco de su familia y se le
miden sus escritores. Por eso la corrida sale **plana** y eso es el resultado correcto: `nothing_moved_without_writers`
se afirma, no se disculpa.

**Un hallazgo que la corrida deja a la vista.** El pulso es la única lectura que el núcleo **no copia** del caso: al
arribo vale la frecuencia sinusal intrínseca de la regla compartida (a lo sumo la observada), no la frecuencia que el
caso declara --80 contra 112 en `hypoglycemia_28m`--. La taquicardia la escribe la enfermedad, no el arribo. Es el
mismo límite que la revisión preliminar de E4 midió por otro camino: la frecuencia cardíaca no es promovible por
declaración.

**Dónde vive cada cosa, y por qué.** El curso está en `phase5_families/`, que es la capa que alcanza el núcleo por sus
cruces declarados; el taller **no** importa `clinical_core`. Esa frontera la fija `test_e3` del propio taller, y fue
esa prueba la que rechazó el primer intento, que metía el núcleo dentro del taller. Se movió el código, no la guarda.

**Verificado** con la serie **G** (ocho pruebas) y la serie **H** (dos, la identidad de la extracción del arribo sobre
las 31 variantes del banco), y con dos controles negativos comprobados: quitar la herencia deja 11 pruebas en rojo
--entre ellas las cuatro del curso--, y devolver el veredicto al criterio de la plantilla deja en rojo exactamente la
que mide el defecto. `test_a2` se **adaptó**: `investigations` aparece ahora en el caso, así que la prueba fija clave
por clave que de ese bloque no hay nada más que los valores autorizados y la duración del estudio que los trae. Lo que
protegía --que el taller no escriba narrativa-- sigue protegido y de forma más estrecha, y su propio control negativo
(escribir un informe de radiografía) la pone en rojo.

**Lo que esto NO hace.** No valida clínicamente ningún caso, no lo aprueba, no lo mete en el banco y no habilita su uso
con residentes: los cuatro estados del taller siguen sin conceder nada, y la validación clínica y la aprobación
educativa siguen siendo pasos independientes. El piloto sigue pospuesto.

**Pendiente, y es una decisión docente:** correr un borrador con los escritores de su familia exige que el caso entre al
banco, o que los escritores dejen de estar indexados por el identificador del caso. Lo segundo toca cómo cada familia
declara sus escritores y no se hizo.

**Lo que la reparación destapó, y lo que costó.** Extraer la lectura de la regla del arribo **movió** dos sitios del
inventario de lectores de P3-201: `anchors` y `refusals` dejaron de nombrar la clave --ahora sólo delegan-- y la lectura
vive en `anchors_of_truth` y `refusals_of_truth`. Tres guardas lo encontraron solas, que es para lo que están. El
inventario se puso al día **expresando el movimiento, no una incorporación**: se renombraron las dos filas con la misma
clase, el mismo alcance, la misma consecuencia y el mismo estado de lector, palabra por palabra, porque es la misma
lectura de la llegada autorizada. El conteo de lectores vivos sigue en **32**.

Y un error propio, que conviene que conste porque es instructivo: la primera versión de la nota que declara lo que
`draft_course` lee de la consciencia **escribía la clave en prosa**, y el escaneo la encuentra también ahí, así que la
nota misma convirtió al módulo en un sitio del inventario y puso las tres guardas en rojo otra vez. La nota se reescribió
sin la clave --y lo dice--. El primer intento de este mismo cambio metía el núcleo dentro del taller, y `test_e3` lo
rechazó: se movió el código a la capa de familias, no la guarda.

**La pantalla, y lo que sólo se vio mirándola.** La sección docente del taller quedaba desfasada con la reparación:
el paso 4 decía «si la **forma** del esqueleto permite anclarlo» y, cuando no anclaba, enumeraba los motivos de la
**plantilla** --que sí ancla--, de modo que la tabla de «por qué no» salía vacía justo cuando hacía falta. Ahora el
paso 4 dice lo que hace --«el arribo propio del esqueleto, anclado y corrido por el núcleo común certificado»--, da
los motivos del borrador y muestra la corrida: por lectura, lo que el caso declara, lo que el núcleo deriva y si
coinciden, con el pie que dice que nada se movió y **por qué eso es correcto**.

Las capturas reales ANTES/DESPUÉS (12, 0 problemas, comparación visual controlada, 0 destinos no locales, 0
peticiones externas abortadas) encontraron un defecto que ninguna prueba veía: la fila de la PAM decía «mismo valor:
**sí**» cuando el caso **no declara** ninguna PAM --el núcleo la deriva siempre--, es decir afirmaba una coincidencia
que no existe. Ahora esa celda va con una raya. Es la segunda vez en esta rama que mirar la pantalla encuentra algo
que las pruebas no: conviene que conste.

Y un límite del arnés, declarado en la propia prueba: `text_of` lee títulos, markdown, pies y avisos, pero **no** las
cabeceras de un `st.dataframe`. La prueba afirma la corrida por lo que la página dice en palabras, no por la tabla,
porque afirmar la tabla sería afirmar lo que el arnés no ve; que la tabla se dibuja sin excepción lo cubre el
`assert not at.exception`.
## Ciclo `phase-5-congestion` · `C-D9` y `C-D10` medidas como un solo estudio (2026-12-23)

### TD-471 · La respuesta de la congestión a la precarga, la rodilla derivada y las dos salidas fáciles — **ABIERTA (2026-12-23), medida; la decisión clínica sigue pendiente**

**La respuesta, medida.** Es **lineal en el exceso** sobre la posición de partida y está multiplicada por cuánto le
falta a la bomba para su reserva normal, así que tiene techo: en esta paciente, **0,025 unidades de agua pulmonar por
minuto**. La llegada es punto fijo y lo impone el propio núcleo, que lee la partida como
`max(rodilla, llenado de llegada sin volumen)`: por eso la rodilla **no puede bajar** por debajo de 0,50 en esta
paciente, y hacerlo no cambiaría nada.

**Lo que abarata la decisión, y no se había medido.** A quién alcanza el mecanismo no lo decide la curva sino el
**déficit de reserva de la bomba**: de los diez casos anclables, **nueve tienen déficit cero** porque su reserva es
plena, y una bomba con reserva plena nunca congestiona por precarga sola, cualquiera que sea la rodilla. Así que
`C-D9` es, por construcción y medido, una **decisión de un solo paciente**: `acs_70f_left_main`.

**La rodilla, derivada de un ancla clínica y no elegida a ojo.** El ancla es «un litro de cristaloide en un corazón
con media reserva empieza a mojar el pulmón; dos litros dejan un agua pulmonar comparable a la que la propia
enfermedad escribe». Medido, sin el escritor de la enfermedad:

| Rodilla | 500 mL | 1 000 | 1 500 | 2 000 | 3 000 |
|---|---|---|---|---|---|
| **0,85** (vigente) | 0 | 0 | 0 | 0 | 0 |
| 0,65 | 0 | 0 | 0 | 0 | 0,010 |
| **0,55** (derivada) | 0,003 | 0,046 | 0,096 | 0,146 | 0,242 |

**Las dos salidas fáciles, y por qué ninguna sirve** (con la rodilla 0,55, sobre la misma paciente):

| mL | la enfermedad escribe | el volumen solo escribiría | `REPLACES` (hoy) | `ADDS` | `UNCOVERED` |
|---|---|---|---|---|---|
| 500 | 0,136 | 0,003 | 0,136 | 0,140 | 0,136 |
| 1 000 | 0,136 | 0,046 | 0,136 | 0,182 | 0,136 |
| 1 500 | 0,136 | 0,096 | 0,136 | 0,232 | 0,136 |
| 2 000 | 0,136 | 0,146 | 0,136 | **0,282** | **0,146** |
| 3 000 | 0,136 | 0,242 | 0,136 | **0,379** | **0,242** |

- **`REPLACES`** es la regla vigente: el aporte del volumen **desaparece** a todo volumen. Medido.
- **`ADDS`** moja el mismo pulmón dos veces: con dos litros da más del **doble** de lo que la enfermedad sola
  justifica. Es la **doble contabilización** que el encargo prohíbe.
- **`UNCOVERED`** —el común aporta sólo lo que excede a lo que la familia ya escribió, que es tomar el mayor de los
  dos— **ni duplica ni borra**, y deja una sola autoridad por canal. Su lectura clínica es legible: **hasta 1 500 mL
  manda la enfermedad y desde 2 000 manda el volumen**.

**Un matiz honesto de `UNCOVERED`, que conviene que conste:** hasta 1 500 mL el aporte del volumen tampoco se ve, pero
no por una regla de exclusión sino porque su magnitud es menor que la que la enfermedad ya escribe. Eso es
enmascaramiento, no desaparición.

**Qué está medido y qué está compuesto.** Sólo `REPLACES` **está medido**: es la regla que el núcleo ejecuta hoy.
`ADDS` y `UNCOVERED` se **componen fuera del núcleo**, y cada fila lo dice de sí misma. Ejecutar cualquiera de las
dos exigiría cambiar `integration.step`, que es `clinical_core/` y una enmienda, no una configuración.

**Fronteras:** `clinical_core/` no se tocó, ningún perfil del repositorio cambió —los perfiles se **copian** con
`dataclasses.replace`, nunca se mutan—, nada se persiste y ninguna capa ejecutable lee este módulo. `C-D9` y `C-D10`
siguen **pendientes de decisión clínica**.

Expediente: `phase5_families/congestion_study.py`. Pruebas: `test_phase5_congestion_study.py`, **11 aprobadas**.
## Ciclo `phase-5-demo-route` · la ruta de demostración docente, recorrida (2026-12-23)

### TD-472 · Nueve de los diez pasos están cableados, y sólo la presión dice qué motor la produjo — **ABIERTA (2026-12-23), medida**

**Qué se construyó.** `demo_route.py` declara los **diez** pasos del encargo con el **sitio real** de cada uno —qué
pantalla, qué estado, qué fila de la tienda—, qué evidencia deja y si está cableado; y
`test_phase5_demo_route.py` **los recorre por las pantallas** con `AppTest`, comprobando la evidencia que cada paso
promete. La tabla no se cree a sí misma: `test_c1` exige que **todo** paso declarado cableado esté recorrido por una
prueba de este archivo, así que un paso declarado y no recorrido falla.

| Paso | Dónde ocurre | Estado |
|---|---|---|
| 1 · selección del caso y objetivo curricular | `curriculum.assign_challenge`, y el reto en la fila del intento | cableado |
| 2 · presentación clínica inicial | la sala, con el caso que el reto admite | cableado |
| 3 · razonamiento del usuario | la página **retiene** la orden sola y pide su razonamiento | cableado |
| 4 · intervención y respuesta fisiológica | el turno mueve el reloj y los observables | cableado |
| 5 · expectativas prospectivas | su propia casilla, distinta de la comparación | cableado |
| 6 · reevaluación | los puntos de revisión del cierre | cableado |
| 7 · comparación expectativa/observación | la comparación con el experto, tras el bloqueo | cableado |
| 8 · adaptación del plan | la sección del plan de adaptación | cableado |
| 9 · Management Trace | `clinical_trace_view`, en las dos pantallas | cableado |
| **10 · retroalimentación formativa vinculada al currículo** | **ninguno**: la infraestructura existe y no está en ninguna pantalla, porque ningún marco está aprobado como marco de lectura (`E-C1`) | **NO cableado** |

**La condición del encargo, respetada y escrita.** «No presentar como integración aquello que sólo constituye una
trayectoria offline»: el módulo define *ruta* como «el paso ocurre en la aplicación real y una prueba lo recorre por
esa misma pantalla» y *offline* como «se calcula fuera y su resultado se publica», y dice por qué importa —contar el
décimo como integración porque su infraestructura existe sería exactamente lo prohibido—. `test_b1` lo comprueba en
el sentido contrario: **ninguna** competencia del marco de referencia aparece en la pantalla del residente, con los
nombres leídos del registro y con un control positivo de que la búsqueda sí encuentra lo que la página contiene.

**El límite que acota lo que una demostración puede afirmar.** De los **doce** observables de cabecera, sólo **tres**
—`sbp`, `dbp`, `map`— dicen qué motor los produjo, por la vista que el segundo lote del enrutado dejó
(`physiology_view`, con sus tres motores y su interruptor apagado por omisión). Los otros **nueve** —frecuencia
cardíaca, frecuencia del monitor, frecuencia respiratoria, saturación, relleno capilar, lactato, consciencia, ritmo y
pulso— **no tienen atribución de motor**, así que una demostración no puede decir de dónde vienen sin inventarla.

**Fronteras:** `demo_route.py` no importa `clinical_core`, no escribe nada, no concede autoridad y no cambia lo que un
residente ve; la ruta corre sobre cuentas sintéticas, sin red ni credenciales, con la guardia de modelo del propio
arnés, y **no es el piloto con residentes**, que sigue pospuesto.

Pruebas: `test_phase5_demo_route.py`, **12 aprobadas** en 21 s.

**La contribución de cada componente, medida quitándolo.** El encargo pide comprobar la contribución **real**, y una
tabla que diga qué aporta cada pieza es una declaración; quitarla y ver qué deja de ocurrir es una medida. Dos
ablaciones, sobre la aplicación:

- **sin el razonamiento**: se da la misma orden sola, no se completan sus casillas, y **la orden no se ejecuta ni el
  reloj avanza**. La retención es una **barrera**, no un trámite.
- **sin contestar la revisión**: el encuentro **sí** se cierra, pero la revisión no queda completa y el plan de
  adaptación no se guarda. Los puntos existen; lo que falta es la respuesta.

`curriculum`, `room`, `engine` y `trace` no se ablacionan: sin ellos no hay encuentro que recorrer, así que la
ablación mediría que la aplicación no arranca y no diría nada de su contribución. Eso va **dicho** en el módulo, no
omitido.

Pruebas: **15 aprobadas** en 30 s (nueve pasos recorridos, el décimo ausente, la atribución de motor, el amarre de la
tabla y las tres de ablación).

### TD-477 · El décimo paso de la ruta de demostración, cableado en una pantalla real — **CERRADA (2026-12-23)**

**Qué faltaba.** `demo_route` declaraba nueve pasos cableados y uno no: la retroalimentación formativa vinculada al
currículo. Su infraestructura existía (`curricular_registry`, `curricular_view`) y no estaba en ninguna pantalla,
así que el recorrido completo que el encargo pide no se podía hacer.

**Con qué autorización, y con cuál no.** Corre bajo **FD-CURR4-01** (2026-12-22), que concede al marco de Medicina
de Urgencia el alcance `AUTHORIZED_FOR_DEVELOPMENT_FORMATIVE_USE_SYNTHETIC_CASES_AND_FACULTY_DEMONSTRATIONS` y dice,
con sus palabras, lo que no concede: *«It is not an approval to read a resident's encounter with it»*. Por eso
`demo_route_feedback` **no** consulta `may_be_read_formatively` —que sigue respondiendo que no— y **no** la suple:
pregunta por el alcance de uso, que es otra cosa, y rechaza por su cuenta todo encuentro que no sea de desarrollo.
Las dos aprobaciones pendientes (lectura formativa, instrumento de evaluación) siguen sin conceder, y la salida de
`evaluate` las lleva en `False` para que no se puedan dar por abiertas leyendo sólo la documentación.

**Dónde ocurre.** `demo_route_screen` pone una sección propia en el portal docente, **apagada por omisión**
(`MRS_DEMO_ROUTE_CURRICULAR_READING`). Cinco condiciones, todas necesarias, y la lista de rechazos se devuelve
entera para que la demostración no se arregle a ciegas de a una condición por vez: el interruptor, que el encuentro
sea de desarrollo, el alcance declarado, el documento verificado y que haya Management Trace.

**La garantía que lo sostiene, y que no es una etiqueta de esta capa.** El almacén marca `is_sandbox` a todo intento
de una cuenta que no es de residente, y rechaza que un residente abra uno: por **construcción**, un encuentro de
desarrollo no es el de un residente. La pantalla de evaluación, además, ya los excluía antes de llegar al registro.

**Qué no hace.** No evalúa, no puntúa, no decide competencia, no ordena por mérito y no llama a ningún modelo. Una
ausencia de evidencia se muestra como ausencia, y un criterio que el registro no puede llevar se lista aparte.

Pruebas: **9 aprobadas** (`test_phase5_demo_route_feedback.py`, serie G) y **34 aprobadas** con el arnés de punta a
punta y la tabla de la ruta, en 6 min 45 s, 0 fallas. `test_g2` recorre el paso por la pantalla real; `test_g9` fija
que, **con el interruptor encendido**, la pantalla donde el residente lee su registro sigue sin lectura curricular.

**Prueba adaptada, y por qué.** `test_b1` afirmaba que la retroalimentación curricular no estaba en *ninguna*
pantalla. Lo que protegía —que no llega a la del residente— se mide exactamente igual que antes; lo que cambió es su
última aserción, de `NOT_WIRED` a `WIRED`, y la comprobación que esa prueba no podía hacer la hace `test_g9`.

### TD-478 · La atribución de motor son DOS cuentas distintas, y una de ellas estaba mal medida — **CERRADA (2026-12-23)**

**Lo que decía.** `engine_attribution` leía sólo `physiology_view.FIELDS` y concluía «3 de 12: sólo la presión dice
qué motor la produjo». Cierto para la pantalla, e incompleto: la capa de trayectorias de desarrollo
(`development_trajectory.VARIABLES`) ya declara, variable por variable, dónde pone cada observable el núcleo común y
dónde el motor heredado.

**El error que se cometió al ampliarla, y que queda fijado como control.** El primer intento cruzó por nombre los
observables de cabecera con esa tabla y dio «7 de 12». El número era falso: el núcleo llama `monitor_rate_bpm` a lo
que el motor heredado llama `hr`, así que el cruce sólo acierta donde las dos convenciones ya coincidían —contaba
coincidencias de palabra, no motores—. `test_b2c` fija que ese cruce da **menos** que lo declarado, para que no se
reintroduzca.

**Lo medido, sobre una sola tabla.** En la **pantalla**: 3 de 12, y de los otros nueve no se puede decir. En la capa
de **desarrollo**: las doce variables tienen declarado dónde las pone el núcleo, y **diez** tienen además dónde las
pone el heredado; `lactate` y `hb` no, porque el motor heredado no las muestra. Las dos cuentas son distintas y el
texto obliga a decir de cuál se habla.

Pruebas: **17 aprobadas** en 31 s (`test_phase5_demo_route.py`), con `test_b2`, `test_b2b` y `test_b2c`.

### TD-479 · Los mensajes de `AccountError` no pasan por el catálogo: el residente los lee en inglés — **CERRADA (2026-12-23)**

**Cómo apareció.** El censo de idioma (`test_screens_speak_the_readers_language.py`) halló una cadena sin español en
`curriculum_runtime.py`: la de la barrera del intento activo único (`TD-440`, de ayer). Se tradujo.

**Lo que la traducción NO arregla, y por eso esto queda abierto.** La aplicación muestra esos errores con
`st.error(str(exc))`, sin pasar por el catálogo, así que traducir la cadena no hace por sí solo que el residente la
lea en español. Y sus hermanas —«Faculty sandbox access requires a faculty account.», «This challenge has not been
assigned to your training stage.», «The assigned challenge is invalid.»— **no están en el catálogo** y no fallan el
censo sólo porque viven en `account_store.py`, que el censo no mira.

**Lo que no se hizo, a propósito.** Cambiar `st.error(str(exc))` por `st.error(_t(str(exc)))` es inocuo —traduce lo
que esté y deja igual lo demás— pero toca la presentación de **toda** esa clase de errores y merece su propia
verificación: no entra en este paquete. Qué mensajes de cuenta deben hablar español, y si el censo debe mirar
también `account_store.py`, es decisión de alcance.

**Cómo se cerró, el mismo día.** Lo que la dejaba abierta era una pregunta de alcance —«qué mensajes de cuenta deben
hablar español»— y esa pregunta se contestó **midiendo** en vez de decidiendo a ojo. `account_store.py` levanta **36
mensajes únicos**, de los que **35 no tenían español**. Separados por lo único que de verdad los distingue:

- **26 son alcanzables por una persona en operación normal**: la contraseña corta, el nombre de usuario, «vuelve a
  iniciar sesión», el reto que no está asignado a tu nivel, el encuentro cerrado que es de sólo lectura, el que
  cambió en otra sesión, la invitación caducada, el nombre ya registrado. Traducidos los 26.
- **10 sólo aparecen si el despliegue está mal montado** —PostgreSQL, la base de cuentas, la vida de la sesión, el
  hash del administrador, la ruta del archivo local—. **Exentos, declarados uno por uno con su motivo** en
  `test_account_messages_speak_the_readers_language.py`, no traducidos en silencio.
- **Uno más queda fuera y se dice por qué**: «Too many sign-in attempts. Try again in N minute(s)» lleva un número
  interpolado, así que no puede casar con una clave del catálogo sin que la tienda transporte una **plantilla**, y
  eso es contrato de la tienda, no presentación.

**Y la parte que esta entrada declaraba fuera de alcance, hecha.** `st.error(str(exc))` pasó a
`st.error(_t(str(exc)))` en los **34 sitios** de **13 módulos** que mostraban la excepción cruda. `_t` devuelve el
texto tal cual cuando no está en el catálogo o cuando quien lee no lee español, así que **no cambia nada para nadie**
salvo el mensaje que se tradujo, y una prueba lo comprueba sobre los 36.

**La guarda nueva mide dos cosas por separado**, con sus controles: que cada mensaje tenga español o esté declarado
—una exención huérfana falla, y una exención que además está traducida falla—, y que **ninguna pantalla muestre ya
una excepción de cuenta sin pasarla por el catálogo**, contando los sitios traducidos para que la primera aserción no
pase por vacío. El censo lee el código **sin sus comentarios**: un comentario que habla de `st.error(str(exc))` no lo
hace, y sin eso `report_language.py` daba un falso positivo por el comentario que explica este mismo hueco.

**Lo que NO se hizo, y se dice.** La redacción en español la propone esta línea y **no la ha revisado una persona
docente**: el mecanismo está verificado, el texto queda a su revisión. Y las UI de revisión docente muestran un aviso
guardado en la sesión (`st.warning(str(notice))`), que no es una excepción de cuenta: queda **fuera y declarado**, no
omitido.

**Verificado:** 387 pruebas, 0 fallas, 0 errores, 0 omisiones sobre los seis archivos de cuenta; y antes, 458
pruebas, 0 fallas, con el arnés de punta a punta y los dos censos de idioma. Candidato inmutable en las dos.

### TD-480b · Las seis variantes de PostgreSQL de este paquete se omitían «por configuración»

**Qué pasaba.** El ejecutor escalonado decide si levanta un PostgreSQL desechable **leyendo el texto de cada
archivo** en busca de `MRS_TEST_POSTGRES_URL`. `test_phase5_demo_route_feedback.py` lo necesita a través del arnés
que importa, no por su propio texto, así que para esa heurística era invisible: el informe decía `NO_HACE_FALTA` y
las seis variantes de PostgreSQL quedaban omitidas, lo que por regla del propio ejecutor hace que la corrida **no sea
satisfactoria**.

**Qué se hizo.** Nombrar la variable en el docstring del módulo, con el motivo escrito. Medido después: 16 pruebas,
0 fallas, **0 omisiones**, con el cluster `LEVANTADO` y `pedido_por` nombrando el archivo.

**Abierto.** Si el ejecutor debe seguir un nivel de importación en vez de leer sólo el texto del archivo es una
decisión de diseño del ejecutor: hacerlo pondría a pedir cluster a muchos más archivos, con lo que eso cuesta en
cada corrida. El mismo hueco apareció en `phase-5-case-workshop` (`TD-482`), lo que dice que viene del ejecutor y no
de una línea.

### TD-483 — La atribución de motor llegaba al alcance y no a la ruta (2026-12-23)

**Qué se pedía.** El encargo de la demostración docente pide «distinguir claramente qué motor genera cada
observable». Lo que había medía el **alcance**: `demo_route.engine_attribution` lee el dominio que la vista de
procedencia declara y responde «3 de 12». Eso dice a cuántos observables llega una atribución declarada, y no dice
de dónde sale ningún valor: un observable «sin atribución» podía estar saliendo de cualquier parte.

**Qué se midió.** `demo_route_attribution.watch()` envuelve al pintor de la cabecera
(`resuscitation_room.monitor_html`) y a la vista (`physiology_view.pressure_from`), y
`test_phase5_demo_route_attribution.py` abre un encuentro real y explica cada valor por lo que la medición recogió.
La cabecera pinta **cuatro** valores:

| valor | por dónde sale | estado medido |
|---|---|---|
| NIBP (`sbp`/`dbp`) | la vista, pedida por el nombre de este lector | `ROUTED_THROUGH_THE_PROVENANCE_VIEW` |
| HR (`hr`) | el observable, directo | `FROM_THE_LEGACY_OBSERVABLE` |
| SpO₂ (`spo2`) | el observable, directo | `FROM_THE_LEGACY_OBSERVABLE` |
| RR (`respiratory_rate`) | el observable, directo | `FROM_THE_LEGACY_OBSERVABLE` |

Los tres directos se comprueban **texto por texto** contra el observable que el motor heredado dejó escrito, no por
suposición. Un valor que no cuadre con ninguna de las dos fuentes sale `UNEXPLAINED` y no se atribuye: lo fija el
control `test_b1`, que fabrica un HTML con un número que el observable no trae.

**Lo que la medición destapó, y que no se sabía.** La presión está **enrutada pero no rotulada**: la vista la
atiende y, en un encuentro sin un minuto comprometido por la autoridad, devuelve el valor del motor heredado **sin
marca de motor**, porque la vista no reescribe la procedencia del heredado y el adaptador sólo marca con su propio
interruptor encendido. Medido en el encuentro de la demostración: `engine_of` responde `None` en las dos llamadas,
y ninguno de los tres nombres de motor aparece en el HTML de la cabecera. De modo que, hoy, **la distinción de motor
es comprobable en la ruta y la pantalla no la comunica** — y la demostración dice eso y no otra cosa.

**Las dos cuentas no se confunden.** La del dominio (3 de 12) y la de la cabecera (4 valores) miden cosas distintas:
`map` tiene atribución en el dominio y **no** se pinta en la cabecera. `test_c1` lo fija, igual que `test_b2c` ya
fijaba por qué la cuenta de desarrollo no se obtiene cruzando tablas por nombre.

**Dónde se lee.** En la misma sección de demostración docente del portal, bajo el interruptor que ya tenía y
apagado por omisión, con su encabezado, su advertencia y sus cuatro filas en español. No depende de que haya un
encuentro que demostrar, porque es una propiedad de la aplicación y no de un intento (`test_g10`). La tabla de la
pantalla es una declaración y está **amarrada**: `test_c2` la compara fila por fila con lo medido y `test_c3` es el
control de que el amarre muerde.

**Lo que no cambió.** No se amplió el dominio de la autoridad, no se encendió ninguna bandera, no se tocó
`clinical_core/`, el lector ni el motor heredado, y lo que ve el residente es exactamente lo de antes: la envoltura
de medición devuelve el mismo HTML que el pintor sin envolver (`test_b3`) y se deshace al salir.

**Abierto, a decisión docente.** Si la cabecera debe **mostrar** el motor de cada valor —y no sólo permitir
comprobarlo— es un cambio de lo que ve la persona que usa el simulador, y eso no está autorizado aquí.
## TD-178 · Lo que este ciclo deja abierto (2026-12-20)

Decisiones: `FD-VERIF-08`, `FD-A4-06`, `FD-A4-07`, `FD-ARRIVAL-01` a `FD-ARRIVAL-05`, `FD-D6-01` a `FD-D6-04`,
`FD-CURR-01` a `FD-CURR-03`, `FD-P3-320`.

1. **Las fallas de la certificación externa están clasificadas, y la causa raíz es una propiedad que el proyecto
   nunca estableció: la reproducibilidad ENTRE MÁQUINAS.** Las fallas nombradas por la segunda corrida son, todas,
   de la misma clase: `test_the_record_comes_from_the_frozen_package_and_is_reproduced_live`,
   `test_the_predecessor_record_reproduces_on_its_own_tree`, `test_the_p2u1_record_is_reproduced_on_its_tree`,
   `test_the_predecessor_and_every_prior_family_are_exact` y los dos que dependen del mismo registro
   (`test_the_readiness`, `test_the_non_regression`), en `test_clinical_core_closure_guard.py`,
   `test_clinical_core_systemic_stress.py`, `test_clinical_core_tone_domain.py` y
   `test_clinical_core_oxygenation_link.py`. **Todas pasan localmente sobre el mismo commit** —medido: los cuatro
   archivos sospechosos corridos aquí dieron 0 fallas en 528, 625, 685 y 783 s—. La evidencia de la causa: esos
   registros congelados guardan **flotantes de doble precisión completa** (36 valores con 12 o más decimales, del
   tipo `17.121471164029693`) y la prueba exige que la recomputación viva sea **igual byte a byte**. Una diferencia
   de un ULP en cualquier llamada de la biblioteca matemática de otra máquina rompe la comparación. Clasificación:
   **diferencia ambiental, no regresión**. Lo que falta para cerrarla del todo es el mensaje exacto de la
   aserción, que la corrida en curso ya imprime (se añadieron las últimas 60 líneas del log de cada archivo roto).
   **Qué decidir, y es decisión docente y arquitectónica:** o los registros guardan valores redondeados, o la
   comparación admite una tolerancia, o la certificación declara su máquina. Ninguna se toca desde aquí: esos
   digestos son parte de la evidencia del cierre de la Fase 2.
1b. **Los cinco guardias que no terminaban eran configuración, y está corregida.** Con 2 400 s por archivo cinco
   guardias de `clinical_core` morían a medio camino; con 5 400 s el fragmento 3 de 4 de la segunda corrida quedó
   **verde**. Terminar y pasar se informaban mezclados —pytest sale 1 cuando terminó y hubo fallas— y ya no.
2. **La Enmienda 4 sigue `CANDIDATE`.** Sus dos límites declarados están cerrados y su conjunto afectado está en
   verde (430 pruebas), pero certificarla exige la suite completa con la vista previa, que es la corrida externa.
3. **La instantánea de llegada no está cableada.** Nada registrado la lee, y las veinte pantallas de revisión no se
   regeneraron. Cablearla a la autoridad viva es un paso aparte y una decisión docente aparte.
4. **La frecuencia respiratoria del paciente de GI con severidad declarada llega a 33–40 /min** contra los 17 de la
   sala. Es D2 con número: la magnitud del acoplamiento lactato → ventilación. No se tocó ningún coeficiente.
5. **La reserva cronotrópica individual no resuelve D1 como se esperaba.** Mueve 1,08 y 1,24 /min a las dos horas.
   Un techo por edad no representa al paciente añoso que no monta la taquicardia; o la reserva baja mucho más
   —y con ella la lectura de llegada— o lo que falta es una **ganancia** reducida. Decisión docente.
6. **D6 no está cableado.** La serie de multiplicadores es lo que el núcleo ya consume como `bleed`, y conectarla
   es un paso aparte. La fracción de la hemostasia parcial y el minuto del resangrado son candidatos.
7. **D4 y D5 no se abrieron.** La fuente única y mecanística de consciencia y la respuesta del gasto cardíaco a
   precarga, poscarga, contractilidad y tono siguen sin candidato.
8. **El documento oficial de Interna / Hospital Medicine sigue sin obtener ni verificar.** Es el único paso que
   separa a ese programa de poder leer evidencia y de poder proponer casos, y no se puede resolver desde aquí.

## TD-179 · Lo que D0, D1, D2 y la regeneración integral dejan declarado (2026-12-20)

Rama `phase-3-gi-arrival-development-snapshot`, commit `50acc96`. Nada de esto está aprobado, calibrado ni
validado clínicamente; nada está cableado a una pantalla.

1. **El déficit de volumen no está declarado en absoluto.** `preload_fraction` y `reference_preload_fraction`
   existen en el núcleo y los dos casos de hemorragia digestiva las dejan vacías: «cuánta sangre falta» entra hoy
   sólo por la razón de entrega de oxígeno. Declararlas exige un ancla docente y es la primera decisión de D0.
2. **La llegada es frágil de forma asimétrica en la razón de entrega.** Hacia el extremo bajo de su banda la
   frecuencia cardíaca se mueve +20,86 /min y el lactato +3,278 mmol/L; hacia el alto, ≤3 /min. Si alguna vez se
   calibra esta llegada, es la variable a acotar primero.
3. **El relleno capilar no responde al estado de llegada.** Las diez perturbaciones de severidad lo mueven 0,000 s.
   Sólo responde a lo que pasa después del arribo. No es un defecto demostrado: es una propiedad del modelo que
   nadie ha revisado.
4. **Adoptar los dos fenotipos de D1 obliga a decidir sobre la frecuencia escrita.** El fenotipo de respuesta
   apagada llega 19,05 /min por debajo de los 123,8 /min que el caso tiene escritos, porque un paciente con la
   respuesta apagada no puede llegar a esa frecuencia. O se cambia la frecuencia escrita, o se acepta la
   diferencia como parte del fenotipo. No se puede pedir las dos cosas a la vez.
5. **La vía respiratoria ácido-base sigue apagada y su encendido arrastra una cadena.** El cociente respiratorio
   exige la mecánica respiratoria (P2T-5) y la mecánica exige la física ácido-base y la eficiencia de ventilación.
   Mientras tanto el impulso respiratorio es función del lactato y no de la acidemia, y dos pacientes con lactatos
   muy distintos respiran casi igual (≤2,4 /min de diferencia por 2,7 mmol/L).
6. **El techo metabólico respiratorio comprime la diferencia entre pacientes.** Es la palanca real del nivel de la
   FR (10 → 27,01; 30 → 36,47) y hoy satura al 96 % en el curso no tratado. Cambiarlo es recalibrar.
7. **La ganancia respiratoria no es monótona y el umbral se comporta al revés.** No es un error de medición: lo
   produce el reparto entre el término ventilatorio y el metabólico cuando el piso lo topa. Cualquier calibración
   futura de estos tres parámetros tiene que tratarlos juntos, nunca de a uno.
8. **El vasopresor le resta a la transfusión.** En la clase combinada la deuda final es 12,1 puntos peor que con
   transfusión sola, y el relleno capilar 0,44 s peor. Dirección plausible —el vasopresor cambia perfusión por
   presión—, magnitud sin revisar.
9. **Un litro de cristaloide no cambia casi nada a las dos horas.** PAM +1,0 mmHg y −0,8 de 165 puntos de deuda.
   La dirección es correcta y la magnitud, prácticamente nula; clínicamente se esperaría más mejoría transitoria.
10. **La consciencia vale 0 bajo intervención.** Las 84 filas de la regeneración, en las seis clases y en los dos
    pacientes, dan 0. El hallazgo de E4 sobre el canal neurológico compartido queda confirmado y agravado: la
    consciencia no distingue ninguna clase de intervención.
11. **Controlar la fuente no cambia el curso.** En el varón la endoscopia del minuto 60 deja la deuda, la
    hemoglobina, la frecuencia respiratoria y el lactato exactamente iguales a los 120 minutos, y mueve sólo
    +1,9 mmHg, −1,11 /min y −0,148 s de relleno. Es `TD-148` —la escala absoluta de la tasa de sangrado— visto
    desde la intervención que más debería importar.
12. **Con las mismas órdenes, en la mujer de 72 años la endoscopia no ocurre.** El motor heredado no produce
    contribuidor de hemostasia: su condición (el paciente reanimado) no se cumple en el horizonte, y nada en la
    regeneración lo decía hasta ahora. Es del **motor heredado**, no del núcleo, y es la primera vez que se mide.
    Revisar esa condición es una decisión docente: concuerda con lo que E4 dejó abierto, que el control de la
    fuente es alcanzable en la página viva y nunca fue revisado.
13. **D6 no se puede cablear con un parámetro.** `GIHaemorrhage` lleva una tasa constante y una fracción
    post-hemostasia, sin calendario por minuto, de modo que el control parcial, el fallido y el resangrado de
    `clinical_source_control.py` **no tienen dónde expresarse**. Cablearlos exige darle al contribuidor una serie
    por minuto, lo que es una **enmienda del núcleo**.
14. **Las veinte pantallas de revisión no se regeneraron.** Salen de la autoridad viva, que no toma su llegada de
    esta instantánea. Regenerarlas exige una decisión docente sobre cablear el estado de llegada.
15. **Todo corre bajo la vista previa de certificación.** La Enmienda 4 sigue `CANDIDATE`; estos 62 resultados no
    son evidencia de que el linaje real la acepte. Certificarla exige el nivel 3 completo sobre un candidato
    inmutable.

## TD-180 · Un módulo raíz nuevo rompe el conteo del registro sellado del tono (2026-12-20)

`test_phase3_tone_review_records.py::test_c2_…` compara el **número** de módulos de aplicación con el que el
registro sellado `PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET.json` guardó en su procedencia (316). Cada módulo
raíz añadido después de sellarlo tiene que declararse en la tupla `newer` del propio archivo de prueba, con su
motivo, o la prueba falla.

1. **Falló sin que nadie lo notara.** `curricular_case_draft.py` entró en `f1713df` (ciclo del 2026-12-19) y no se
   declaró: la prueba quedó roja desde entonces. Está **reproducido en un árbol separado sobre ese commit**, así que
   es un fallo **previo**, no de la entrada curricular del 2026-12-20. Hoy quedan declarados los dos —el borrador
   determinista de caso y la puerta de entrada— y la prueba vuelve a pasar.
2. **El mecanismo invita a repetirlo.** La declaración vive en una tupla dentro del archivo de prueba, con los
   motivos apilados en comentarios al final de líneas muy largas. Cada módulo raíz nuevo volverá a romperlo, y nada
   avisa al añadirlo salvo correr esa prueba. Dos salidas posibles, ninguna tomada: que el nivel 2 de la verificación
   escalonada incluya siempre esta prueba —que es lo barato—, o que la lista de adaptaciones declaradas viva en el
   registro histórico y no en la prueba. **Decisión pendiente.**

## TD-181 · Lo que el cierre de defectos D0–D7 deja abierto (2026-12-20)

Rama `phase-3-defect-closure`. Registro completo con los seis campos por defecto:
`docs/REGISTRO_DEFECTOS_D0_D7.md`. Nada está `CERTIFICADO`: la Enmienda 4 sigue `CANDIDATE`.

1. **La maldistribución regional es lo que falta para que el daño del vasopresor tenga el signo correcto.** Medido:
   el vasopresor solo cuesta 11,31 puntos de deuda en el punto bajo de precarga y 16,35 en el alto, es decir
   **menos cuanto más hipovolémico está el paciente**, al revés de la enseñanza clínica. El mecanismo del modelo es
   defendible —con poca precarga el tono casi no se traduce en presión— pero el daño real viene de la isquemia
   regional, que este modelo no tiene. Ya está declarada como `FUTURE_RESEARCH_DEBT` en FD-P2X-6.
2. **La regla logística de la endoscopia se traba a sí misma.** La mujer de 72 años queda 0,04 g/dL por debajo del
   umbral de hemoglobina justo cuando la sangre termina de pasar, y como el sangrado sigue nunca vuelve a cumplir.
   Tres salidas posibles, **ninguna autorizada**: bajar el umbral, darle histéresis, o contar la sangre ordenada
   como reanimación durante una ventana. `family_engine` es la autoridad viva y esto es un parámetro clínico.
3. **La carga ácida y el lactato están desacoplados.** Con la vía ácido-base encendida un paciente puede mostrar una
   acidosis metabólica que se aclara mientras su lactato sigue subiendo. Son dos pozos independientes: la carga se
   produce desde el déficit efectivo y el lactato tiene su propia cinética.
4. **La paciente de 72 años no mueve la consciencia en ninguna condición.** Su deuda de llegada declarada es la
   mitad de la del varón y su curso de 120 minutos nunca llega a la gravedad que el mecanismo necesita. Si se quiere
   que el mecanismo se vea en los dos casos, lo que hay que revisar es la deuda de llegada, no el mecanismo.
5. **Las variantes de fenotipo no son casos del banco.** `gi_bleed_57m_blunted_development_variant` y su par existen
   sólo en la capa de desarrollo. Promover una a caso del banco cambiaría lo que ve el residente y es decisión
   docente; adoptarla sobre el caso original exigiría cambiar su frecuencia escrita.
6. **Los cinco desenlaces de `clinical_source_control.py` siguen sin cablear.** `GIHaemorrhage` lleva una tasa
   constante y una fracción post-hemostasia, sin calendario por minuto: el control parcial, el fallido y el
   resangrado no tienen dónde expresarse, y cablearlos es una **enmienda del núcleo**, no un parámetro.
7. **Seis huecos curriculares esperan una entrada de diccionario que nadie ha verificado.** La clasificación los
   separa de los dos de mecanismo, pero no los cierra: aplicar una entrada sin que alguien la verifique contra el
   documento cambiaría los conteos de comportamientos ligados sin evidencia.
8. **Las dos capacidades que al simulador le faltan de verdad** son la entrega de turno y el contexto de casos
   recientes. No las cierra ninguna palabra.

## TD-182 · Lo que el mandato de desarrollo continuo deja abierto (2026-12-20)

Informe comparativo: `docs/INFORME_COMPARATIVO_2026_12_20.md`. Ramas `phase-3-defect-closure` (líneas 1 y 2) y
`clinical-encounter-v0.13` (línea 3).

1. **Certificar la Enmienda 4 es lo único que bloquea la promoción del candidato clínico.** La certificación de
   nivel 3 falla por una sola condición de la compuerta, `active_core_certified`, porque la enmienda sigue
   `CANDIDATE`. Las otras tres condiciones pasan. No hay nada que arreglar en el código: hay una decisión que tomar.
2. **La consciencia común no se recupera.** Lo encontró la segunda familia: un paciente con la ventilación y la
   saturación restauradas del todo sigue en el nivel con el que llegó. Para un opioide revertido con naloxona eso es
   incorrecto, y revisar el compuesto de la Enmienda 2 es una decisión de modelado y clínica.
3. **La tardanza de un antídoto no cuesta nada.** Naloxona cuarenta minutos más tarde llega al mismo punto final: la
   deuda se acumula demasiado despacio a esta escala para que el retraso tenga consecuencia.
4. **La saturación no tiene piso.** El enlace alveolar relativo la lleva a 0,0 sin que nada en el núcleo decida qué
   pasa ahí.
5. **El oxígeno suplementario no tiene representación.** La trampa clásica de la intoxicación por opioides —una
   saturación que mejora mientras la ventilación falla— no se puede mostrar: cambiar la FiO₂ no mueve la saturación.
6. **La regla logística de la endoscopia sigue sin resolverse en la autoridad viva.** El rediseño de seis etapas
   corre **al lado** de `family_engine`, que no se modificó. Cuál de las tres salidas se adopta —umbral, histéresis o
   ventana de la sangre ordenada— es decisión docente.
7. **La deuda y el lactato no distinguen los resultados del procedimiento.** En un paciente ya reanimado la entrega
   queda por encima de la demanda en los cuatro desenlaces, así que la deuda se aclara a su propia constante. La
   presión y el relleno capilar sí los distinguen. Es una propiedad declarada, no un fallo.
8. **Ocho de las veinte trayectorias perdieron su paso de vasopresor.** Sobre el candidato común el paciente sí se
   reanima y la hipotensión no vuelve, así que los caminos condicionales que la esperaban no se alcanzan. Queda
   declarado por trayectoria; si la revisión docente quiere esos caminos, hay que reescribir sus disparadores.
9. **El documento de Interna no se pudo obtener desde esta sesión.** `connect_rejected`, HTTP 403 del proxy, en los
   dos sitios oficiales. Hace falta permitir los hosts o que una persona entregue el PDF; la vía de entrega ya existe
   (`curricular_intake`).
10. **Seis competencias de Interna no tienen código ni página oficiales.** Están a propósito vacías: inventarlas
    sería peor que no tener marco. Las rellena quien verifique.
11. **Las dos capacidades nuevas no están cableadas a ninguna pantalla.** La entrega de turno y el contexto de casos
    recientes existen como declaraciones y como vinculación; ningún encuentro las declara todavía, así que los dos
    comportamientos que las necesitan siguen `NOT_ASSESSABLE` en cualquier encuentro real.

## TD-183 · El contexto del encuentro se repite en cada paso del registro

El bloque `context` del Management Trace lleva la entrega de turno y los casos recientes **en cada paso**, porque esa
información estaba disponible en cada decisión y el registro se lee paso a paso. Es la representación honesta y es la
que la capa de lectura ya sabe recorrer sin cambiar su maquinaria (`_paths_of_a_step`), pero **duplica** datos
idénticos tantas veces como turnos tenga el encuentro. Una representación a nivel de encuentro, con los pasos
apuntando a ella, sería más compacta y exigiría que `curricular_view._at` supiera leer fuera del paso. No se hizo:
cambiar la forma del registro es generar una **sucesora** de cada representación publicada, y la compacidad no es
razón suficiente. Queda anotado para cuando otra razón lo pida.

## TD-184 · Una versión de concesión escrita por su nombre fuera de su módulo

`runtime_faculty_review` fijaba `GRANT_ID_V3` y `runtime_faculty_bundle` resolvía a `GRANT_V3` por una cadena de
`elif`. Al re-ligar el linaje a la Enmienda 4 eso apagó el entorno de revisión docente entero y dejó a un artefacto
sin concesión nombrada resolviendo a una versión superada. Reparado, y las dos vías son ahora agnósticas de la
versión. **Lo que queda de deuda** es que la frontera que impide a esos módulos decidir —sólo leen constantes de
sólo lectura— se comprueba por una lista escrita a mano en `test_g13`: una constante nueva hay que añadirla ahí, y
olvidarlo es un fallo ruidoso pero por la razón equivocada. Un invariante que derivara la lista del módulo de
concesiones sería mejor.

---

## Consolidación de las cinco líneas y despliegue de la demostración (2026-12-27)

### TD-492 · Lo que la consolidación destapó: tres colisiones entre líneas paralelas

Unir `phase-5-promotion-repair` (el candidato certificado, `bb78690`), `phase-5-case-workshop`,
`phase-5-congestion`, `phase-5-demo-route` y `clinical-encounter-v0.13` dejó el árbol que hoy se despliega. La mayoría
de los conflictos eran aditivos y se resolvieron **conservando los dos lados**: las dos pantallas nuevas se dibujan las
dos, los bloques del registro de deuda se concatenan, la lista de pantallas que hablan español es la unión. Tres no
eran aditivos, y ninguna de las tres se resolvió en silencio.

**1 · Dos representaciones selladas con el mismo nombre.** `clinical-encounter-v0.13` y la línea phase-5 acuñaron en
paralelo dos `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3` distintas: la primera el 2026-12-20 («el registro ganó el
contexto que trajo el encuentro»), la segunda el 2026-12-21 («el sellador y la capa curricular cambiaron»). Las dos
declaran el mismo `events_digest` y el mismo predecesor, y difieren en el código generador, luego en el digesto.
**Ninguna se reescribió.** La de v0.13 conserva el nombre y la cadena —llegó primero y además siguió hasta
`SUCCESSOR_4`—; la de phase-5 se conserva byte a byte como
`CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3_PHASE5_PARALLEL.json`, indexada con sus propios bytes y fuera de la
cadena. **Cuál de las dos historias vale es una decisión docente.** Entretanto el árbol fusionado tiene el código de
las dos líneas, de modo que su representación viva no es ninguna de las dos: cuando se regenere, el contrato pedirá un
sucesor nuevo, no una corrección.

**2 · Once identificadores de decisión tomados dos veces.** `FD-A4-06`, `FD-A4-07`, `FD-CURR-01` a `FD-CURR-08` y
`FD-P3-320` aparecen con dos cuerpos distintos en el Decision File fusionado, y `test_decision_file_ids::test_a1` lo
dice. **Es anterior a esta consolidación** —se comprobó con los cambios guardados aparte— y es de la misma clase que
el punto 1: dos ciclos paralelos tomaron el mismo número. Renumerar a ciegas reescribiría la historia de uno de los
dos, así que **queda declarado y abierto a decisión docente**: cuál de los dos cuerpos conserva cada identificador, y
cuál se renumera.

**3 · Tres frases del léxico curricular ligadas a dos ranuras.** El léxico de comportamientos de Urgencia recibió
cuatro entradas en la línea phase-5 (2026-12-21) y seis en v0.13 (2026-12-20). Tres chocan: «unresolved» (las dos la
leen igual, así que la de v0.13 sobra), «integrates several» (phase-5 además hace viajar el contexto de la decisión) y
**«protects …», que v0.13 lee como prioridad y orden y phase-5 como objetivo de preservación**. Entraron las cuatro de
phase-5 y las **tres** de v0.13 que no chocan; ninguna palabra queda ligada dos veces. Cuál de las dos lecturas de
«protects …» vale es una decisión docente, declarada en el propio archivo y aquí.

**Una medición que quedó provisional.** `docs/PHASE3_INTEGRATION_COST.md` publica el censo del grafo de llamadas con
su huella, y cada línea lo midió sobre su propio árbol (2699 y 2704 nodos). El árbol fusionado tiene los módulos de
las dos, así que **ninguno de los dos números vale** y la huella del documento no cuadra hasta volver a medir sobre el
árbol consolidado. Se tomó el de la rama del taller como provisional y queda **pendiente de re-medir**, que es trabajo,
no decisión.

### TD-493 · Por el taller docente, la aplicación alcanzaba el núcleo común

**Qué midió la guarda.** `test_shadow_core_isolation.py` cayó con tres fallas en el nivel 2 del candidato
consolidado. El camino, hallado recorriendo el grafo con la propia función de la prueba:

```
app → curriculum_runtime → case_workshop_screen → case_workshop → phase5_families → clinical_core
```

Dos invariantes rotos a la vez: la aplicación llegaba a `clinical_core` por un camino que **no** es uno de sus dos
cruces declarados, y `phase5_families` —paquete de **sólo desarrollo**— quedaba cableado a producción. La prueba lo
dice con todas sus letras: «si alguien lo cablea a la aplicación… cae ANTES de que el paquete se vuelva un camino del
tiempo de ejecución hacia el núcleo».

**Un segundo camino, de la misma clase que `TD-446`.** Al cortar el primero apareció otro:
`app → curriculum_runtime → demo_route_screen → demo_route → test_mechanism_matrix_analysis → clinical_core`. Un
módulo de producción importaba un módulo de **análisis de prueba** que lee el núcleo, por una lista de nombres.

**Reparado cortando, no declarando un cruce nuevo.**

1. `case_workshop` ya **no importa nada** de `phase5_families`: recibe un **lector inyectado** (`use_physiology`) que
   por omisión **no existe**. Sin lector, los tres verbos declarativos funcionan igual y lo que necesita el núcleo se
   **declara ausente**: la pantalla no dice «se ancla» ni «no se ancla», dice que la regla no se leyó desde ahí.
   Afirmar cualquiera de las dos habría sido inventar un resultado que nadie midió. El arnés de desarrollo sí entrega
   el lector (`phase5_families/workshop_reader.py`), así que **todo lo que `TD-491` probó sigue probado**.
2. `demo_route` **declara** su lista de observables en vez de importarla, y `test_phase5_demo_route::test_d7` fija
   que es la misma que la de la matriz: si una se mueve, la prueba cae.

**Verificado:** las 9 pruebas de aislamiento en verde; 32 del taller (las series G y H con el lector inyectado, y una
serie **I** nueva que fija el estado **sin** lector); 21 de la ruta; 33 de idioma de pantallas. `test_e2` de la
pantalla se **adaptó** y pide ahora algo **más difícil**: que la página no afirme ninguna de las dos cosas que no midió.

**Lo que esto cuesta, dicho:** la pantalla del taller, tal como la ve una persona docente en la aplicación, **no**
ancla ni corre el borrador contra la fisiología certificada. Eso vive en el arnés de desarrollo. Devolvérselo a la
página exigiría un cruce declarado nuevo, que es una **decisión de arquitectura** y no se toma de paso.

### TD-494 · La reconstrucción del linaje re-derivaba lo mismo setecientas mil veces

**Qué pasó.** El fragmento 1 del nivel 2 excedió su tiempo en `test_clinical_core_consciousness_audit.py` y dejó
**23 pruebas sin ejecutar**. Reproducido aquí: el archivo no termina en 580 s, y una sola prueba,
`test_the_package_is_frozen`, se lleva todo.

**La causa, medida con `cProfile` y no supuesta:** 57 millones de llamadas, **774 486** lecturas de disco,
**2 016 322** `str.replace` y **774 514** digestos SHA-256, y a los 121 s seguía corriendo. Cada etapa del linaje
reconstruye la anterior, y cada reconstrucción vuelve a leer, revertir y digerir las mismas fuentes: un árbol de
diecisiete etapas evaluado una y otra vez.

**Reparado memoizando, sin tocar `clinical_core/`.** La reconstrucción de una etapa es una **función pura de los
archivos que hay en disco**: calcularla una vez da exactamente lo mismo que calcularla setecientas mil. Se memoiza el
`_live` **ya compuesto** de cada etapa —por eso se instala *después* de encadenarlas todas—, con llave
`(relativo, tamaño, mtime_ns)` del archivo real: si alguien **escribe** el archivo, la llave cambia y se vuelve a
derivar, y `test_a_changed_closed_file_stops_before_any_probe` sigue viendo el cambio. Una sonda que reemplace `_live`
después reemplaza la envoltura entera, así que sigue mandando. Todo desde el arnés, dentro del contexto que ya
revierte sus parches: `clinical_core/` está cubierto por el digesto del núcleo certificado y **no se editó**.

**Medido en el entorno de referencia (CPython 3.11.18):** de **no terminar en 580 s** a **23 pruebas en 282 s, todas
en verde**.

### TD-495 · La compuerta del entorno de referencia decía que sí con otro intérprete

**Qué pasó.** Este contenedor dio `es_la_referencia: true` corriendo **CPython 3.13.18** en vez de 3.11.18. Misma
glibc, mismos números —el digesto numérico coincide, porque el intérprete no cambia `atanh`—, y con ese «sí» **siete**
reproducciones exactas de texto fuente fallaron aquí y pasaron en la referencia. El intérprete no cambia la aritmética,
pero sí cambia lo que produce al leer y serializar su propio código, que es de lo que viven esas reproducciones.

**La compuerta ya medía la plataforma y no la miraba:** `plataforma_que_difiere` nombraba la diferencia y
`es_la_referencia` sólo comparaba el digesto. Ahora lo que la plataforma declara distinto **cuenta**, y el digesto
numérico se informa aparte (`el_digesto_numerico_coincide`). Es la misma clase de hueco que `TD-490`: un portón que
decía que sí sin comprobar la máquina.

**Consecuencia para esta jornada, dicha sin adornos:** todo lo que se corrió localmente hoy se corrió en **3.13**, que
no es la referencia. Lo que pasó, pasó; lo que falló por el intérprete está nombrado aquí; y la verificación exacta
sigue perteneciendo a CI.

### TD-496 · Nueve identificadores tomados dos veces, reconciliados sin reescribir ninguno

**Qué pasó.** Al unir `clinical-encounter-v0.13` con la línea phase-5, nueve identificadores del Decision File
quedaron tomados **dos veces** (`FD-A4-06`, `FD-A4-07`, `FD-CURR-01` a `FD-CURR-08`, `FD-P3-320`): dos ciclos
paralelos, cada uno con su decisión, ninguno enterado del otro. Son decisiones **distintas**, no una continuación.

**Por qué no se renumera.** Renumerar reescribe la historia de uno de los dos ciclos, que es exactamente lo que este
registro existe para impedir. El mandato vigente lo dice: «resuelve la duplicación de identificadores mediante un
mecanismo trazable que **preserve la historia de ambas ramas**».

**El mecanismo: una declaración con nombre propio.** `COLISIONES_RECONCILIADAS` nombra cada colisión con **los
títulos reales de sus dos filas**, en el orden en que el documento las trae, y deriva un nombre inequívoco por línea
(`FD-CURR-01#1`, `FD-CURR-01#2`) para quien necesite citar una. Las dos filas se quedan donde están, con su texto
intacto: no se tocó una sola letra del Decision File.

**Lo que NO se afloja, y está comprobado con dos controles negativos:**

| Control | Qué se inyectó | Resultado |
|---|---|---|
| A | se quita la declaración de una colisión real | **falla** |
| B | un título declarado que el documento no dice | **falla** |
| — | el árbol tal cual | 18 pruebas en verde |

Es decir: la única forma de «arreglar» una colisión nueva es mirarla y escribirla. El informe sigue publicando
`repetidas_todas` para que el número crudo nunca se pierda de vista.

**Residuo:** el lector de filas tuvo que aprender la forma `| **FD-X** |` —una de las dos líneas escribió el
identificador en negrita—, y eso se declara aquí en vez de normalizar el documento.

### TD-497 · «Protects …», resuelto por contexto, y tres ligaduras que habrían inventado evidencia

**La ambigüedad.** Las dos líneas leían la misma palabra en ranuras distintas del registro: phase-5 ligaba el
prefijo ancho `protect` a `reasoning.preservation_goal`; v0.13 ligaba la frase entera a `priority` y `action.orders`.

**Resuelto por contexto y por comportamiento observable.** Hay **un solo** comportamiento en los 33 del currículo de
Urgencia que contiene la palabra: `R2-04·b3 · "Protects immediate patient needs while working through uncertainty."`
Leído como lo que pide, el residente **actúa** sobre lo que está en juego **mientras** el diagnóstico sigue abierto.
Eso se ve en la **prioridad** que fija y en lo que **ordena**. `preservation_goal` es otra cosa: una restricción que
el residente enuncia («sin comprometer X»), y aquí no enuncia ninguna. Dejarlo ahí daba por observado el
comportamiento desde una casilla vacía —**inferir evidencia donde no la hay**—, así que la lectura de v0.13 es la
correcta y el prefijo ancho se retira. `preservation_goal` queda ligado por sus propias palabras, que **hoy ningún
comportamiento usa**: eso se dice en vez de taparlo.

**Y al medir las demás entradas de v0.13, tres se caen por el mismo motivo, al revés.** El hueco declarado de cada
comportamiento ya había analizado y **descartado por escrito** justo esa ligadura:

- «immediate response» / «resolution of the patient» → `R1-06·b1` a `reassessment.resident`, cuando su hueco pide
  «una casilla donde el residente diga qué resolvió la respuesta y qué no».
- «remaining abnormalities» / «could recur» → `R1-06·b2` a la reevaluación, que su hueco prohíbe literalmente:
  «ligarlo a la reevaluación que el residente ya nombra lo volvería **indistinguible del tercer comportamiento de
  R1-06**, que es la lectura gruesa que esta capa existe para reemplazar».
- «alternatives» → añadía `reasoning.problem_representation` a `R2-04·b2`, ya ligado a `reasoning.rationale` por sus
  propias palabras: ensanchar de dónde se lee la evidencia sin que nadie lo decidiera.

**Estado medido:** 29 comportamientos ligados de 33, con los **cuatro** huecos declarados de siempre
(`R1-06·b1`, `R1-06·b2`, `R1-07·b1`, `R2-03·b2`), cada uno con su clase y con lo que lo cerraría —decisión docente—.
`R2-04·b3` lee ahora `priority` + `action.orders`. La guarda `test_b7` se **adaptó** en la ranura fijada, no en la
regla: sigue exigiendo que cada frase añadida alcance **exactamente un** comportamiento de los 33.

**Pendiente, previo y declarado:** `test_clinical_trace::test_e1` —el ejemplo publicado reproducido byte a byte—
falla en el árbol fusionado, y falla **igual** con este cambio guardado aparte. Es la tercera colisión de `TD-492`: la
representación viva no es ninguna de las dos gemelas selladas. Emitir su registro sucesor sigue siendo lo que
corresponde, y este cambio del léxico es un motivo **más** para que esa representación cambie.

### TD-498 · Los censos compartidos que la consolidación movió, repinchados con su motivo

**Qué pasó.** Varias guardas fijan un número que es **compartido a propósito**: el censo de módulos raíz, el grafo de
llamadas, la lista de registros sellados. La consolidación de las dos líneas es justamente el caso que tenía que
moverlos —trajo los módulos raíz de la otra línea al mismo árbol— y los dejó en rojo, apuntando a árboles que ya no
existen.

| medida | antes | ahora | por qué |
|---|---|---|---|
| módulos raíz de la aplicación | 353 | **364** | la otra línea trajo los suyos, la ruta de demostración y su pantalla entre ellos |
| nodos del grafo de llamadas | 2704 | **2746** | lo mismo: plomería de las pantallas nuevas, no un cambio del motor |
| aristas resueltas | 7461 | **7571** | ídem |
| módulos de aplicación medidos | — | **363** | se publica ahora, porque el número de nodos no se entiende sin él |

Siete guardas repinchadas, cada una con el motivo escrito al lado y **sin tocar lo que protege**: que *su* paquete no
añada un módulo raíz se comprueba igual; el número es compartido y lo mueve cualquier línea que añada uno.

**Dos documentos generados, regenerados y no editados a mano.** `docs/PHASE3_INTEGRATION_COST.md` y
`docs/PHASE3_PHYSIOLOGY_PROVENANCE.md` los produce el código, y una guarda exige que el publicado sea byte a byte lo
que `render_all()` da. El primer intento fue editar el texto, y la guarda lo rechazó con razón: la explicación va en
el **generador**, y el documento se regenera. Así quedó.

**Un defecto real que la consolidación destapó, no sólo un número que moverle.** La lista de registros sellados de
otras líneas se comprobaba con **dos filtros distintos**: `"PHASE5" in name` contra el índice y `glob("PHASE5*")`
contra el disco. La consolidación trajo `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_3_PHASE5_PARALLEL.json` —el
gemelo de `TD-492`, cuyo nombre **menciona** la línea sin ser un registro `PHASE5*`— y el índice lo contaba mientras
el disco no. Los dos filtros son ahora el mismo prefijo, que es lo que la lista siempre quiso decir, y la guarda
sigue poniéndose en rojo ante un `PHASE5*` nuevo. La alternativa —meter el gemelo en la lista— habría declarado como
registro de la etapa uno que no lo es.

### TD-499 · La quinta representación del ejemplo publicado, y por qué nació sin cambiar una palabra

**Qué pasó.** `test_clinical_trace::test_e1` —«el ejemplo publicado se reproduce byte a byte»— fallaba en el árbol
fusionado con un mensaje que dice exactamente qué hacer: «publish a SUCCESSOR record».

**Lo primero fue medir la diferencia, no publicarla a ciegas.** De todas las claves del registro, cambiaron **tres**:

| clave | qué es |
|---|---|
| `provenance.generating_code.clinical_trace_example.py` | el digesto de ESE archivo |
| `provenance.generating_code_fingerprint` | la huella del conjunto del código generador |
| `record_digest` | el digesto del registro, que depende de las dos de arriba |

**Ni una palabra de lo que el registro dice cambió**: el trazo, las dos lecturas curriculares, el texto legible y los
eventos leídos son idénticos. La causa es que la consolidación añadió a `clinical_trace_example.py` la nota de cinco
líneas que registra la colisión gemela de `TD-492`, y ese archivo **entra en la huella del código generador**. Es
justo el caso para el que se escribió el contrato: una representación se liga a **su** código, así que un código
nuevo produce una **sucesora** y no una corrección.

**Publicada como una línea.** `CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_5` (2026-12-27), sellada, indexada
—151 entradas— y sucediendo a la cuarta con su digesto de archivo. Ninguna representación anterior se tocó, y la
gemela de phase-5 sigue byte a byte donde estaba. El índice subió su digesto en **un** sitio, con el motivo escrito.

**Tres guardas que pinchaban a mano el digesto vivo, hechas auto-sostenidas.** Dos decían «esta línea no toca un
registro sellado» comparando contra una constante copiada: ahora comparan `reproduce()` contra el **archivo
publicado**, que detecta lo mismo —un contenido cambiado sin sellar un sucesor— y no cuesta una edición por archivo
cada vez que la cadena avanza legítimamente. El disparador de «cambió algo» vive en `ALL_ENTRIES_DIGEST`, en un solo
sitio.

**Y una que pedía algo imposible de sostener.** `test_case_specification_coverage::test_v8` exigía que un documento
**fechado el 2026-12-21** citara el digesto de la representación **vigente**. Ese documento se escribió en la línea
phase-5 y cita `c7a69e65`, que —medido— es la **gemela** `..._SUCCESSOR_3_PHASE5_PARALLEL`: una representación real
y conservada, no un número inventado. Pedirle el digesto vigente obligaría a reescribir un documento fechado cada vez
que nace un sucesor, que es lo contrario del contrato. Ahora la prueba comprueba que el documento cite **alguna** de
las representaciones que este repositorio conserva —la cadena más la gemela— y nombra cuál: sigue atada a una
medición real y deja de romperse por avanzar.

**Lo que esto confirma del mandato:** «conserva íntegramente las dos representaciones históricas conflictivas y su
procedencia; no sobrescribas ninguna». Las dos siguen enteras, las dos siguen indexadas, y ahora hay una prueba que
**falla** si un documento cita un digesto que no pertenece a ninguna de ellas.

### TD-500 · «No se ancla» dicho de una plantilla que nadie midió

**Qué pasó.** `TD-493` cortó el camino de la aplicación al núcleo común, y por eso `case_workshop.templates_of()`
devuelve `anchors: None` cuando no hay lector. `None` no es `False`: significa **que la regla no se leyó desde ahí**.
La pantalla, en cambio, tenía dos sitios que trataban cualquier valor falso como «no se ancla»:

| sitio | lo que la persona docente leía | lo que era verdad |
|---|---|---|
| el desplegable | `acs_48m_wellens · does not anchor`, en **todas** las plantillas | la regla no se leyó |
| el pie bajo el desplegable | «This template does not anchor, and step 4 says why» | ídem |

Es exactamente el error que `TD-493` quiso evitar —afirmar un resultado que nadie midió— colado por los dos sitios
que no se adaptaron con el corte. **Lo encontró una captura real del navegador, no una prueba**: el paso 4 sí decía
la verdad, y `test_e2` sólo miraba ahí.

**Reparado distinguiendo los tres valores.** `True` y `False` son lo que la regla certificada dice; `None` tiene su
propio texto, en los dos sitios y en español: «el anclaje no se leyó» y «Si esta plantilla se ancla no se leyó desde
aquí: esta pantalla no alcanza el núcleo común. Lo lee el arnés de desarrollo.»

**Y ahora lo encuentra una prueba.** `test_e2` comprueba además que la frase «does not anchor» **no** aparezca en la
página y que **todas** las opciones del desplegable lleven «anchoring not read» —leídas del widget, porque
`E.text_of` no ve las etiquetas de un `selectbox`, que es justo por donde se coló—.

**Verificado en navegador real** sobre PostgreSQL local, con cuenta docente sintética: el desplegable dice
`acs_48m_wellens · anchoring not read` y el pie dice que no se leyó. Captura tomada.

### TD-501 · El anclaje vuelve al taller como lectura sellada, sin deshacer el corte

**El hueco que dejó `TD-493`.** Cortar el camino de la aplicación al núcleo común era correcto —la pantalla
alcanzaba `clinical_core` fuera de sus dos cruces declarados y cableaba un paquete de sólo desarrollo a
producción—, pero se llevó algo que la persona docente sí leía: **si la regla certificada del arribo ancla esa
plantilla, y si no, por qué no**. `TD-500` hizo que la pantalla dejara de mentir sobre eso; no devolvió el dato.

**Cómo vuelve sin deshacer el corte.** El veredicto de una plantilla es función de **datos fijos** —el arribo que
el caso declara en el banco y la regla— y no del borrador que la persona docente componga. Así que se calcula una
vez en el arnés de desarrollo, que sí puede leer el núcleo, y se **sella** como un registro más:

| pieza | qué hace | dónde vive |
|---|---|---|
| `phase5_families/workshop_anchoring.py` | lee la regla sobre las 31 variantes y sella el registro | sólo desarrollo |
| `docs/revision/CASE_WORKSHOP_ANCHORING.json` | la lectura fechada, sellada e indexada | el repositorio |
| `case_workshop_anchoring.py` | **sólo lee el JSON**; no nombra el núcleo ni el paquete de desarrollo | la aplicación |

Medido: **31 variantes en 12 familias, 29 se anclan y 2 no** —`anaphylaxis_63m_betablocked` y
`bradycardia_avb3_78f`, las dos porque la regla sólo ancla un arribo sinusal—, exactamente lo que la lectura viva
daba antes del corte. `test_d2` lo comprueba emparejando las dos lecturas.

**Lo que la pantalla dice ahora**, verificado en navegador real: «The certified arrival rule anchored this
template when it was read on 2026-12-27. It is a dated reading of a sealed record, not a live one.» Nunca se
presenta como una lectura viva, y si el registro faltara vuelve a decir que el anclaje no se leyó desde ahí
(`test_e2b`, `test_i2`).

**Lo que no es.** No es una autoridad ni una compuerta. No concede nada, no cambia la fisiología, no cambia lo que
ve un residente y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. Si la regla cambiara, `test_a1` se pondría
roja al recalcular el registro: es lo que debe pasar.

**Censos y registros que movió:** módulos raíz 364 → **365** en las siete guardas; índice histórico 151 → **152**
entradas, con `ALL_ENTRIES_DIGEST` repinchado y `LEGACY_ENTRIES_DIGEST` intacto; `docs/PHASE3_INTEGRATION_COST.md`
y `docs/PHASE3_PHYSIOLOGY_PROVENANCE.md` regenerados por su propio generador.

**Pruebas adaptadas, con lo que protegían intacto.** `test_f7` (el inventario no recomienda) ahora exige por su
nombre que los tres campos nuevos sean procedencia y no preferencia. `test_i1` y `test_e2` pasan a exigir la
procedencia; la garantía original de las dos —sin nada que leer, no se afirma ningún veredicto— se conserva
**entera** en `test_i2` y `test_e2b`, que quitan el registro de en medio.

### TD-502 · La adaptación curricular, por fin en una pantalla

**El hueco.** El quinto punto del traspaso —que una persona docente **comprenda el potencial de adaptación
curricular**— no tenía pantalla desde que `TD-446` retiró la página de candidatos. Y `TD-446` sigue abierta en lo
suyo: devolverla exige sacar el generador de los módulos de análisis de prueba a un módulo de producción.

**Lo que se midió primero.** Los **diez** módulos curriculares de producción —`curricular_registry`,
`curricular_sources`, `curricular_behaviors`, `curricular_program`, `curricular_view`, `competency_mapping`,
`observation_opportunities`, `curricular_capabilities`, `curricular_linkage`, `curricular_gap_kind`— **no alcanzan
el núcleo común**: comprobado importando cada uno en un intérprete limpio. El camino que `TD-446` cortó pasaba
**sólo** por el generador de candidatos. Así que la **lectura del marco** sí se podía dibujar hoy.

**Qué hay ahora** (`curricular_framework_screen.py`, interruptor `MRS_CURRICULAR_FRAMEWORK`, apagado por
omisión): el programa, sus documentos oficiales con organización, versión y fecha de verificación, el estado del
documento, las cuatro cifras contadas **de la propia declaración** —hoy 11 competencias, 33 comportamientos, 29
con campo y 4 huecos en Urgencia—, la aprobación y el uso declarado con sus palabras, y los comportamientos de la
competencia elegida con el campo donde iría su evidencia o su hueco.

**Lo que no hace, y lo mide una prueba:** no lee la evidencia de ningún encuentro, no juzga, no puntúa, no aprueba
nada, no escribe nada, no llama a ningún modelo y **no alcanza el núcleo** (`test_c1`, en un intérprete limpio).
Un marco provisional dice **en la pantalla** que no puede leer la evidencia de un encuentro real.

### TD-503 · La pantalla escribía el diccionario de documentos tal cual — hallado en una captura

Con la sección ya dibujada, la primera captura mostró `**? · ?**` como título y la línea del documento como
`Official document: {'organization': 'ACGME', 'document': ...}`. Dos causas: el programa no tiene clave
`specialty`, y guarda sus documentos de **dos** formas —`documents`, un diccionario de entradas con nombre, y
`document`, una entrada suelta—. Ahora `documents_of()` lee las dos y cada documento sale por sus campos, en una
tabla; el nombre legible sale del identificador cuando no hay `specialty`, y el desplegable lleva ese nombre en
vez del código. `test_e5` y `test_e6` lo fijan, incluido el programa sin ningún documento.

**Vale la pena decirlo:** las dos cosas las encontró **una captura real**, no una prueba, igual que `TD-500`.

### TD-504 · La memoización de `TD-494` pedía la etapa más nueva por su nombre — lo encontró el nivel 2

**Qué pasó.** La memoización que hizo terminar `test_clinical_core_consciousness_audit.py` parcheaba el `_live` de
**cinco enmiendas escritas a mano**, entre ellas `clinical_core.amendment_5`. Eso rompió la guarda del linaje
(`test_phase2_amendment_3_lineage.py::test_la_etapa_mas_nueva_se_pide_por_la_indireccion_salvo_motivo_declarado`),
que existe exactamente para esto: un archivo que fija la etapa más nueva por su nombre **deja de seguirla** cuando
se certifica la siguiente, y nadie se entera.

**Dónde se vio.** En el **fragmento 2** del nivel 2 `52112448474`: 955 pruebas, **1 falla**, 0 errores. Una sola, y
era mía.

**Reparado como la guarda pide, y queda mejor que antes.** Las etapas salen ahora de `test_core_stage.stages()`,
que las da en orden desde el linaje y **crece sola**: cuando se certifique una Enmienda 6, la memoización la
cubrirá sin que nadie se acuerde de añadirla. Verificado: la guarda del linaje da **35 aprobadas** y el archivo
memoizado sigue dando **23 aprobadas en 291 s** en el intérprete de referencia.

### TD-505 — `TD-446` cerrada: la cadena curricular pedía sus candidatos a módulos de prueba

**Qué pasaba.** `TD-446` midió el 2026-12-22 que, con la página de revisión de candidatos curriculares cableada,
la aplicación alcanzaba `clinical_core` **por un camino que no es ninguno de los dos cruces declarados**:
`app.py` → `curricular_chain` → `test_synthetic_case_generation_analysis` →
`test_case_opportunity_blueprint_analysis` → `test_mechanism_matrix_analysis` → `clinical_core`. La página se
descableó y el propio registro escribió la condición para devolverla: **sacar el generador a un módulo de
producción e invertir la dependencia**. Esa condición quedó pendiente cinco días.

**Qué se hizo.** La inversión, medida antes de moverla: el cierre de las ocho funciones que la cadena pedía son
**17 funciones y 461 líneas** de las 1030 del módulo de análisis, y su única dependencia de otro módulo de prueba
es `observation_plan`, cuyo cierre es **una** función y **una** constante. Tres módulos de producción nuevos:

| módulo | qué se llevó | de dónde |
|---|---|---|
| `case_opportunity_blueprint.py` | `observation_plan`, `NEEDS_A_SECOND_TURN`, `BlueprintError` | `test_case_opportunity_blueprint_analysis` |
| `synthetic_case_generator.py` | las 17 funciones del cierre, sus 25 constantes, las 5 excepciones y `CANDIDATE_CONFIGURATION` | `test_synthetic_case_generation_analysis` |
| `curricular_source_verification.py` | `candidates`, `VERIFICATION_STEPS`, `_traps_for` y sus auxiliares | los dos módulos de Interna / Hospital Medicine |

Los módulos de análisis **importan de ellos** y siguen exportando los mismos nombres, de modo que nada de lo que ya
los llamaba cambió. Son los **mismos objetos**, no copias: lo fijó una prueba que ya existía, al primer intento de
mudanza, cuando `BlueprintError` quedó definida dos veces y un `except` de un lado dejó de atrapar el del otro.

**Medido, no declarado.** Con los dos cruces declarados cortados, desde las cinco raíces de la aplicación:

| | antes de `TD-446` | hoy |
|---|---|---|
| módulos del núcleo alcanzables | `clinical_core` y los suyos | **ninguno** |
| módulos `test_*` alcanzables | 5 | **ninguno** |

Las once líneas del cableado **vuelven a `app.py`** y `test_shadow_core_isolation.py` pasa sus 9 pruebas con la
página puesta. La página se abrió además **en un navegador real** con una cuenta docente sintética: los tres
candidatos, su clase, su competencia, su caso ancla, su digesto y el aviso rojo de que no están autorizados.

**Lo que no cambió.** Ni la fisiología, ni el generador (es el mismo código, movido), ni los candidatos, ni las 207
pruebas del paquete, ni ninguna autoridad. Sigue en pie lo que la fila `U-5` del registro único dice: la **primera**
revisión docente de un candidato debería hacerse fuera del simulador, sobre el informe. Y siguen abiertas `TD-365`
(ninguna pantalla puede abrir el caso candidato) y `TD-366` (sus trayectorias están corridas y no revisadas).

### TD-506 — dos guardas del mapeo curricular que la consolidación dejó atrás

El mapeo de Interna / Hospital Medicine exige que lo disponible en un paso del registro determinista sean **32**
rutas. Hoy son **39**: la consolidación trajo al registro el bloque del **contexto clínico** —`context`,
`context.handover` con sus cuatro campos y `context.recent_cases`—, y 32 + 7 = 39. Las dos guardas llevaban rojas
desde entonces, antes del primer commit de hoy, y se comprobó corriéndolas sobre `bb78690`, el candidato
certificado, donde pasan. Repinchadas con el motivo medido, aquí y en `docs/PHASE4_CURRICULUM_SPECIALTY_SEPARATION.md`.
Lo publicado por el léxico compartido (7 campos en la tabla y 11 ligados) **no se movió**: lo que crece es lo
disponible, no lo ligado.

### TD-507 — en el portal en español, una docente leía «Faculty»

**Qué pasaba.** La barra lateral imprime la palabra del rol bajo el nombre de usuario, y lo hace bien:
`_t(str(user["role"]).capitalize())`. Lo que faltaba era la palabra. De los **tres** roles que el sistema declara
(`account_store.ROLES`, el mismo conjunto de la restricción `CHECK` de la tabla), sólo `Resident` tenía español, así
que en la **misma** barra una residente leía «Residente» y una docente leía «Faculty». Junto a ella, el aviso de qué
interpreta el idioma —que sólo ven las cuentas docentes— iba literal en inglés: «Local language interpretation is
active.», sin pasar siquiera por el traductor.

**Por qué ninguna prueba lo cazó, y qué se hizo con eso.** `test_screens_speak_the_readers_language.py` censa las
cadenas de **más de 12 caracteres y con un espacio**, para no exigirle español a lo que no es texto —claves, rutas,
identificadores—. La exención es correcta y **no se tocó**. Pero una palabra de rol es exactamente una cadena de una
sola palabra, así que estaba estructuralmente fuera del censo. Y `app.py` no está en la lista de pantallas, porque
tiene miles de literales y la mayoría no se leen.

Dos pruebas nuevas cierran la **clase**, no el caso:

* la palabra del rol se dice en español **cualquiera que sea el rol**, leyendo los roles de `account_store.ROLES` y
  no de una lista escrita aquí: un rol nuevo llega solo a la prueba;
* los dos avisos de interpretación tienen español **y** pasan por el traductor, comprobado sobre la fuente de
  `app.py`.

**Control positivo**: quitando la entrada `'Faculty'` del catálogo, la primera prueba falla; con ella, pasa.

**Limitación declarada**: el resto de `app.py` sigue sin censar. Un literal nuevo suyo que llegue a la pantalla no
lo caza ninguna prueba, y meterlo entero en el censo pediría español para cadenas que nadie lee.

**Lo vio una captura, no una prueba.** Es la tercera vez hoy: la pantalla del taller decía «no se ancla» de algo
que nadie había medido (`TD-500`), la del marco curricular mostraba `**? · ?**` (`TD-502`) y ésta. Las tres salieron
de mirar la pantalla en un navegador real, y ninguna de las tres la habría encontrado la suite.

### TD-508 — los tres rótulos de desarrollo que quedaban en inglés sobre una sala en español

Con el idioma en español la sala del encuentro está **entera** en español: «MONITOR DE CABECERA», «FC /min»,
«PANI mmHg», «Tiempo simulado», las pestañas «ECG · Evolución · Historia y examen · Resultados · Indicaciones»,
«PRESENTACIÓN INICIAL», la narrativa clínica del caso y los modos «Manejo · Conversar · Examinar · Exámenes ·
Tratar». Quedaban tres rótulos en inglés, los tres **controles de desarrollo que sólo ve el personal** y que la UX
del 2026-10-02 §10 declara fuera del encuentro: el botón «Image issue details» de la sala y los dos desplegables
«Developer: …» de la aplicación.

Traducidos, sin cambiar lo que hacen ni quién los ve: «Detalles del problema de imagen», «Desarrollo · Management
Trace» y «Desarrollo · última interpretación estructurada». *Management Trace* se conserva como nombre propio,
que es como el proyecto lo nombra también en español.

**Prueba adaptada, y qué sigue protegido.** `regression_v06021_management_trace_ui.py` --regresión **activa**--
fijaba la línea fuente literal del desplegable. Lo que protege es que la **vista de desarrollo del Management
Trace exista** en `app.py` y vuelque el registro, y eso sigue protegido: se comprueba el mismo desplegable con el
mismo literal inglés dentro, y la línea siguiente sigue exigiendo el volcado. **56/56** regresiones activas en
verde tras el cambio.

Verificado en el navegador, con el idioma en español y una cuenta docente sintética.

### TD-509 — la página de candidatos mostraba la forma, no el curso

Hasta aquí la revisión de un candidato sintético se podía hacer sólo sobre **cómo está escrito**: su narrativa, la
procedencia de cada frase, su fisiología de llegada, sus compuertas de coherencia y la oportunidad que propone.
Eso no basta para revisarlo. Lo que una persona docente necesita ver es **qué le pasa al paciente cuando alguien
lo maneja**.

**Movido a producción, medido antes.** El cierre de las trayectorias son 8 funciones y 2 constantes
(`TRAJECTORIES`, `COURSE_FIELDS`, `SyntheticEncounter`, `_anchor_state`, `_substitute`, `run_trajectory`,
`substitution_is_faithful`, `not_a_single_sequence`, `deterministic_and_free`, `generated_candidate`), 279 líneas,
y **ninguna** alcanza el núcleo común ni ningún módulo de prueba: el `test_curriculum_trajectories` que el módulo
de análisis importaba no lo usa ninguna de ellas. Corren sobre el **motor heredado y el lector congelado**, que son
los que corren el encuentro real. `test_shadow_core_isolation.py` sigue en verde con la página cableada.

**En la pantalla.** Una sección nueva, «What happens when somebody manages it», con un botón: los tres manejos
corren **a pedido**, porque tres encuentros no pueden correr en cada redibujo. Por cada manejo se muestran su
categoría **propuesta por quien lo escribió** --nunca un juicio docente, del residente ni un puntaje--, lo que
esperaba antes de correr, el curso minuto a minuto y, por turno, el texto y **las clases de orden que el lector
real leyó de ese texto**. Nada se persiste. Verificado en navegador con cuenta docente sintética.

**Lo que la medición encontró, y que la prueba fija.** La SpO₂ **no** separa los tres manejos: los tres dan
oxígeno y los tres llegan a 94. Lo que separa es la **perfusión** --el manejo incompleto queda en 91 mmHg de
sistólica y 4,2 s de relleno frente a 100/3,5 y 103/3,2 de los dos razonables--, que es justo la afirmación que la
página hace del caso. La primera versión de la prueba miraba la SpO₂ y por eso falló: era un defecto de la prueba.

**Prueba adaptada, y qué sigue protegido.** `test_the_page_renders_in_a_REAL_streamlit_without_an_exception`
contaba los botones (`len(at.button) == 1`). Ahora los comprueba **por su rótulo**, lo que es más fuerte: antes un
botón distinto del de la minuta habría pasado igual.

**Pendiente, declarado:** los títulos y las expectativas de los tres manejos están escritos en español y la página
está en inglés. Es dato declarado del material, no de la presentación: traducirlo cambiaría lo que lee quien
revisa, y es decisión docente.

### TD-510 — con los tres interruptores puestos sólo se ve uno, y la causa es el orden

Medido en el navegador, con cuenta docente y los tres interruptores de desarrollo puestos: se ve **sólo** la
revisión de candidatos curriculares. No se ven el taller de casos, la lectura del marco curricular ni el tablero
docente (ni «Residents» ni «Faculty sandbox»).

**No es un permiso.** Con los tres puestos, los tres dicen que sí: `decide(...)` devuelve `GRANTED` para la
revisión de candidatos y `switch_is_on` devuelve `True` para los otros dos. Las únicas exclusiones que la página
declara son contra `MRS_FACULTY_DEVELOPMENT_REVIEW` y `MRS_PHASE3_GI_PILOT`, y con cualquiera de ésas sí responde
`REFUSED` nombrando la condición `no_other_environment`.

**Es el orden.** La revisión de candidatos se cablea antes del tablero y lo detiene con `st.stop()`; el taller, el
marco y el décimo paso de la ruta de demostración se dibujan **dentro** del tablero, así que nunca llegan.

**Decisión docente, no tomada.** Podría ser una sección más del tablero, como las otras tres, con las seis
condiciones de acceso intactas --que son las que la protegen--; lo que cambiaría es que dejaría de presentarse como
un entorno aparte, y eso lo declara su propio rótulo. Queda en el paquete de regreso, no resuelto aquí.

### TD-511 — los dos interruptores de la demostración, comprobados desde el panel de Secrets

Las dos secciones de desarrollo que la demostración necesita --el taller docente de casos y la lectura del marco
curricular-- leen `os.environ`, no `st.secrets`. El paquete de regreso le pedía a quien opera que las pusiera en el
panel de Secrets de Streamlit, y eso **sólo** funciona si Streamlit exporta los secretos al entorno del proceso: una
instrucción escrita y no probada, en el camino crítico de la demostración.

Probado: con los dos interruptores **únicamente** en `secrets.toml` y **nada** en el entorno del proceso, en el
navegador y con cuenta docente se ven las dos secciones y el tablero docente completo. La instrucción del paquete
queda verificada tal como está escrita.

Durante la comprobación, la primera sonda buscaba «Case workshop» y el rótulo real es «Faculty case workshop ·
development drafts»: era un defecto de la sonda, no de la aplicación, y por eso la primera lectura dijo que el
taller no aparecía. La medición de `TD-510` se repitió con los rótulos corregidos y su conclusión no cambió.

### TD-512 — el grafo de lectores de la consciencia, con el generador ya en producción

**La falla.** `test_phase3_dormant_guards.py::test_the_reader_graph_is_reproduced_from_the_source` falló en el nivel
2 de `538ddc2` con tres sitios sin clasificar: `synthetic_case_generator.py::<module>`, `::build_case` y
`::coherence`. **Es mía, y es de ayer.** El módulo no se añadió ni cambió de conducta: `TD-505` y `TD-509` lo
llevaron de un módulo `test_`, que el escaneo no abre, a un módulo de **producción**, que sí abre. El mismo código
pasó a estar censado.

**Clasificación, leyendo el código.** El contrato de esa tabla dice que la clase la decide una lectura a mano, no el
papel que el escaneo le dio. Las tres:

| sitio | qué hace, leído del código | clase | dónde |
|---|---|---|---|
| `<module>` | `ARRIVAL_CATEGORIES`, la lista de campos, y `CANDIDATE_CONFIGURATION`, que **autoriza** un valor en un diccionario literal | `WRITER` | `OFFLINE` |
| `build_case` | pasa el valor de la configuración al **mismo** constructor `clinical_cases._observable` que usa el banco | `WRITER` | `OFFLINE` |
| `coherence` | rechaza un candidato cuya frase neurológica reusada contradice la consciencia que su llegada declara | `BRANCHING` | `ARRIVAL` |

Cada una tiene un gemelo exacto ya clasificado así en la tabla: `curricular_chain/candidates.py::<module>`,
`clinical_cases.py::*` y `phase5_families/arrival.py::refusals`.

**La garantía no se tocó.** Lo que esta prueba existe para proteger son **los lectores vivos**, y siguen en **32**,
los mismos 32, con el veredicto `CONSCIOUSNESS_AUTHORITY_ISOLATED` intacto. Lo recontado es el censo: 56 → 57
módulos y 123 → 126 filas, con el motivo escrito al lado. Un sitio que aparezca o desaparezca sigue fallando ahí.

**Medido, no declarado.** `test_synthetic_generator_reads_no_live_word.py` (5 pruebas) comprueba por AST que **de
dónde** sale cada valor de la consciencia en ese módulo es una llegada autorizada --la configuración del candidato,
su llegada, o un caso del banco por su identificador--, que ninguna línea nombra el estado de un encuentro, y que
`COURSE_FIELDS` no incluye la consciencia: las trayectorias no la miran en absoluto. Lleva **control positivo**, y
el control hizo su trabajo: la primera versión aceptaba la palabra `observable` como origen autorizado, y un estado
vivo también tiene un `observable`, así que habría dejado pasar `state["observable"]["mental_status"]`. El origen se
estrechó a tres nombres.

**Dos documentos generados, al día.** `docs/PHASE3_INTEGRATION_COST.md` y `docs/PHASE3_PHYSIOLOGY_PROVENANCE.md` se
regeneraron con su propio generador: `TD-509` había añadido un sitio, `synthetic_case_generator.py::_substitute`,
con sus dos lecturas (113 → 114 sitios, 411 → 413 lecturas, `N0_SIN_BLOQUEO_MEDIDO` 17 → 18) y se publicó sin
regenerarlos. En la tabla del costo, topada en 20 filas, el sitio nuevo entró arriba y
`clinical_physiology.py::cardioversion_transition` salió por abajo: **comprobado que sigue en el apéndice, sin
cambiar, y que su clasificación `N1_PANTALLA` no se tocó**.

### `TD-513` · El enlace hipoventilación → oxigenación no lo declara ninguna familia migrada

**Qué.** `ventilated_oxygenation` (P2T-5) está implementado, con su estructura decidida por docentes y exacto en el
arribo, y **ninguna de las diez corridas certificadas lo declara**: `respiratory_quotient is None` en los diez perfiles.
Cuatro de ellas ya tienen el prerrequisito (la mecánica respiratoria común) y ninguna tiene el conflicto que lo
bloquearía (el drive hipoxémico está apagado en las diez).

**Consecuencia medida.** La hipoventilación no llega al observable: `opioid_35m` baja su frecuencia respiratoria de 6,00
a 4,57 /min en una hora con la SpO₂ **exactamente** en 80,0; `asthma_49m` empeora su eficiencia mecánica de 0,418 a
0,378 con la SpO₂ **exactamente** en 89,0. En las cuatro, el lactato **baja**.

**Por qué importa más de lo que parece.** Con el enlace declarado (sonda `R = 0.8`, el único valor que el registro
congelado autoriza y que no aprueba clínicamente), la disponibilidad cerebral de `opioid_35m` cae de 1,366 a 0,517,
cruza el límite normal de la Enmienda 2 y la **extremidad convectiva de la carga cerebral llega a 0,932 en 13 minutos**.
Es decir: el hallazgo de `PHASE4_PHYSIOLOGY_MECHANISM_CHOICES.md` §5 —«la extremidad convectiva está muda en las diez
corridas»— tiene **esta** causa. Estaba muda por falta de entrada, no de mecanismo. Y con las dos extremidades vivas las
reglas de composición **se separan en el nivel observable** (minuto 50: `WORST_OF_BOTH` da «Sin respuesta» y
`BOTH_REQUIRED` da «Somnoliento»), que es la evidencia que esa decisión no tenía.

**Qué NO se hizo, y por qué.** No se declaró el enlace en ningún adaptador registrado, no se eligió `R` ni la fracción de
transmisión, y no se corrigió la magnitud del opioide, que con la sonda llega a SpO₂ 25 % **con pulso, consciencia nivel
2 y relleno capilar 2,13 s**. Dónde para esa desaturación es juicio clínico y puede estar en `R`, en la transmisión, en
el ritmo de profundización del módulo (0,005 /min, sin piso) o en una **frontera de paro por hipoxemia que no existe**.

**Dónde.** `test_hypoventilation_link_coverage.py` (15 pruebas, sólo lectura) y
`docs/PHASE5_HYPOVENTILATION_LINK_COVERAGE.md`. **Abierta a decisión docente.**

### `TD-514` · Los dos huecos del encuadre no tienen la misma razón, y la declarada es inexacta en una mitad

**Qué dice hoy el registro.** `curricular_behaviors.DECLARED_GAPS` declara `R1-07·b1` (separar la interpretación de la
entrega de sus observaciones) y `R2-03·b2` (comparar con el contexto de turno simulado) con la clase
`GAP_AUTHORED_FRAMING` y, los dos, con la misma razón: «**the record carries no field for it**».

**Qué se midió.** Esa razón es inexacta en su primera mitad y los dos huecos **no cuestan lo mismo**:

1. **El campo existe.** `clinical_trace._context` reserva `context.handover.interpretation`, `.observations`,
   `.from_whom`, `.minutes_before_arrival` y `context.recent_cases` desde FD-CT-01, y `clinical_trace.read` acepta
   `context=`. No falta dónde ponerlo: falta que alguien se lo pase. `clinical_trace_view.trace_of` —el **único** lector
   de las dos pantallas reales— llama a `read` sin `context`, de modo que las dos leen con el campo vacío.
2. **La interpretación de la entrega es recuperable hoy, sin retener nada.** El banco la indexa por identificador de
   caso (**6** casos) y el intento guardado ya registra el suyo, que `identifiers_of` devuelve. Medido de extremo a
   extremo: las 6 se recuperan desde lo que hoy se persiste.
3. **El contexto de turno simulado NO es recuperable**, y por una razón deliberada: `encounter_spec` y
   `teaching_context` están en la lista de claves que `app._strip_private_review_data` quita del intento guardado.
   Retenerlo es una decisión de privacidad y de separación con el motor, no un defecto. Además su fuente se indexa por
   **sesgo**, no por caso, así que ni con el identificador se alcanza.

Por eso `R2-03·b2` dice «the same record version as `R1-07·b1`, and nothing less» y medido es **más**: también la
retención.

**Qué se intentó y se retiró.** El cableado (que la vista recupere la interpretación desde el identificador y se la pase
al lector) se escribió, funcionaba y se **revirtió**. El motivo está en el propio registro:
`DECLARED_GAPS["R1-07·b1"]["what_would_close_it"]` declara que llenar ese campo «is a NEW VERSION of the record
(`clinical_trace.VERSION`) and a successor of the published example: both are **faculty and architecture decisions**».
Una representación distinta bajo la misma versión del lector rompería el contrato del almacén, donde una representación
está ligada a su evidencia y a su versión y **una versión nueva no sobrescribe**. El cambio es de una línea; la decisión
no es técnica, y no se tomó.

**Dónde.** `test_handover_framing_recoverability.py` (12 pruebas, sólo lectura), con un disparador que falla si alguien
cablea el contexto sin actualizar la declaración. **Abierta a decisión docente y arquitectónica**, ahora con el costo
real de cada mitad a la vista.

### `TD-515` · Dos familias migradas declaran el lactato de llegada con convenciones opuestas

**Qué se midió.** De las diez corridas certificadas, **ocho** declaran su lactato de llegada como **exceso que aclara**
(`arrival_lactate_excess > 0`, con basal 1,00 en las ocho) y **dos** —las dos de hemorragia digestiva— lo declaran como
**basal** (exceso 0, basal 4,40 y 3,40). Es el mismo campo con dos reglas contrarias.

**Consecuencia, aritmética.** En las ocho, el exceso cae con τ = 120 min (~0,0133 mmol/L por minuto) mientras la
producción máxima que la deuda puede generar en una hora es ~0,0029: la caída es **4,5 veces más rápida**, así que **el
lactato baja la primera hora pase lo que pase**. El candidato comparable lo aísla sobre el mismo paciente y la misma
fisiología, con trayectoria de deuda **idéntica**: `opioid_35m` va de 2,600 a **1,970** como está, y de 2,600 a **2,601**
con el exceso declarado 0.

**Lo que esto NO es.** No es un enlace que falte —el lactato sí lee la entrega por la deuda, y la hemorragia digestiva lo
demuestra subiendo— ni un fallo de la reserva de extracción, que absorbe la caída hasta una entrega de 0,4000 exacta
porque `F-1` y `F-2` así lo decidieron.

**Por qué no se resuelve aquí.** Elegir una de las dos convenciones **cambia la trayectoria de ocho corridas
certificadas**. `CLAUDE.md` manda señalar la contradicción y pedir decisión, no elegir en silencio ni crear una tercera
versión.

**Dónde.** `test_lactate_oxygen_decoupling.py` y `docs/PHASE5_LACTATE_OXYGEN_DECOUPLING.md`. **Abierta a decisión
docente.**

### `TD-516` · No hay frontera de paro por hipoxemia extrema

**Qué se midió.** Con el enlace de hipoventilación declarado como sonda y noventa minutos de reloj, `opioid_35m` llega a
**SpO₂ 21,1 %** con **ritmo sinusal**, **pulso presente**, entrega relativa 0,250 y **consciencia 2**, que es donde
estaba desde mucho antes. La saturación baja de forma monótona y **sin piso**; nada detiene al paciente.

**Qué queda a decisión docente.** Si hace falta una frontera de paro por hipoxemia —fisiología nueva, no un número más
pequeño— y si la consciencia debe progresar por debajo de cierta saturación. También si lo que sobra es la magnitud de la
sonda, en lugar de faltar la frontera: las dos lecturas son compatibles con lo medido.

**Dónde.** `test_lactate_oxygen_decoupling.py` §5 y `docs/PHASE5_LACTATE_OXYGEN_DECOUPLING.md` §5. **Abierta.**

### `TD-517` · La versión `CT-2` cerró la mitad material del encuadre, no la de conducta

**Qué se implementó.** La impresión de la entrega que seis casos del banco anexan a la presentación llega al registro
con procedencia `AUTHORED`, recuperada del banco por el caso que el intento ya guarda —**sin que el encuentro retenga
nada**, medido con el intento ya despojado de su contexto docente— y se muestra en pantalla rotulada como de otra
persona, antes de lo que la persona dijo. Las seis representaciones anteriores siguen **byte por byte** bajo `CT-1`, la
nueva es un **sucesor** sellado e indexado (índice en 153 entradas, 0 problemas) y el almacén abre fila nueva en vez de
corregir la que había.

**Qué NO se cerró.** `R1-07·b1` pide que el residente **separe** la interpretación de las observaciones. El traspaso
entra como **contexto**, no como evidencia (`bound: False`, `reads: []`), porque ligarlo como evidencia daría por
observado un comportamiento desde una casilla donde la persona no dijo nada. Falta **una casilla donde diga qué hizo con
el traspaso**: un campo nuevo del encuentro, no otra versión del registro.

**Y el otro hueco sigue abierto por otra razón.** `R2-03·b2` se indexa por sesgo cognitivo, no por caso, así que leerlo
después exigiría que el encuentro **retuviera** algo que hoy no retiene. Su declaración decía «la misma versión que
`R1-07·b1`, y nada menos»; quedó corregida: la versión llegó y lo dejó abierto.

**Dónde.** `clinical_trace.py` (`CT-2`), `clinical_trace_view.py`, `encounter_framing.py`,
`curricular_behaviors.py`, `test_trace_version_succession.py`, `docs/PHASE3_TRACE_FRAMING_VERSION_CT2.md`.
**Abierta a decisión docente** en sus dos puntos.

### `TD-518` · Una prueba afirmaba que ningún campo de un paso es una ruta de encuadre, y era falso

**Qué se midió.** `test_curricular_gap_closure.py::test_h2` aseguraba que ninguna ruta de un paso contiene «arrival»,
«framing», «handover» ni «prime». Es falso: `context.handover.*` y `context.recent_cases` han sido **siempre** campos de
un paso —la ranura existía, vacía—, así que la prueba **fallaba antes de este cambio**. Comprobado sobre árboles
exportados de `fc4160e` y de `538ddc2` con el intérprete de referencia: **falla igual en los dos**.

**Qué se hizo.** La prueba quedó reescrita para decir lo que es cierto, protegiendo lo mismo que protegía: que un
criterio no pueda nombrar lo que el registro no lleva, que el material del encuentro nunca se cuente como conducta de la
persona, que una ausencia no se lea como desempeño y que una representación almacenada no se reescriba.

**Lo que no se sabe.** Si la certificación de `fc4160e` la ve o no: el fragmento que la contendría seguía corriendo, y
el artefacto JUnit de la corrida anterior no se pudo leer porque su almacenamiento no está en la lista de hosts
permitidos de esta sesión. **Dónde.** `test_curricular_gap_closure.py`. **Cerrada.**

### `TD-519` · Ninguna corrida puede alcanzar el nivel 3 de consciencia, y los dos opioides están clavados en 2

**Qué se midió.** Con la Enmienda 2 apagada —que es como están las **diez** corridas certificadas— el nivel de
consciencia es `max(nivel de llegada, escalera de presión, escalera de oxígeno)`: tres declaraciones y un máximo, sin
mecanismo. Las dos escaleras son **idénticas en las diez** (presión `<80→1, <65→2`; oxígeno `<87→1, <80→2`) y las dos
**topan en 2**, así que el techo alcanzable es **2 (`OBTUNDED`) en las diez** y **el nivel 3 (`UNRESPONSIVE`) es
inalcanzable** por mucho que el paciente empeore. `opioid_35m` y `opioid_67f` **llegan** ya en 2: en noventa minutos se
ve **un solo** valor de consciencia mientras la saturación recorre casi sesenta puntos (80,0 → 21,1).

**Dónde está el nivel que falta.** El mecanismo común sí tiene el cuarto nivel, con cortes `(0,25 · 0,50 · 0,80)` sobre
el máximo de tres contribuyentes, y **está apagado por omisión**: pedirle que lea una corrida publicada falla, lo que es
la prueba de que el techo viene de que el mecanismo no corre. Explica con una causa medida lo que la revisión de E4 ya
había observado: que la sala nunca pasa de «Somnoliento».

**Qué queda a decisión docente.** Si la escalera declarada debe llegar a 3 o si ese nivel sólo debe venir del mecanismo
común; si la Enmienda 2 debe declararse donde hoy está apagada (decisión de autoridad, no un número); y si un paciente
que llega en 2 debe poder empeorar, que hoy no puede.

**Dónde.** `test_consciousness_ceiling.py`, `docs/PHASE5_CONSCIOUSNESS_CEILING.md`. **Abierta.**

### `TD-520` · Con el mecanismo común declarado el opioide sí progresa, y los tres testigos coinciden

**Qué se midió** (candidato comparable de `TD-519`, sobre copias del perfil y **sin elegir ninguna magnitud**).
Declarando la Enmienda 2 con los testigos que ya existen y están ratificados sólo para desarrollo, `opioid_35m` **sí**
pasa de 2 a **3 (`UNRESPONSIVE`)**: cruza en el minuto **41** con `HIGH`, **44** con `CENTER_REFERENCE` y **47** con
`LOW` —seis minutos de punta a punta, así que **el veredicto no depende de elegir un testigo**, sólo el cuándo—.

**Quién lo empuja.** El estado neurológico primario es **plano** (0,500, la declaración de llegada del caso) y lo que
sube es la **carga sistémica** (0,000 → 1,000), que lleva el máximo por encima del corte de 0,80: la consciencia
progresa por la **vía común**, no por la escalera del caso.

**Y no infla a las demás.** Con `CENTER_REFERENCE` declarado en las diez corridas **sólo se mueven las dos del
opioide**; las otras ocho se quedan en 0 o en 1. Es la medición de seguridad que haría falta antes de cualquier
decisión: encenderlo mueve **dos de diez**, y sólo donde la sonda de hipoventilación lo empuja.

**Lo que esto NO es.** Ni una decisión de encenderlo, ni una elección de testigo, ni validación clínica: `LOW`, `HIGH` y
`CENTER_REFERENCE` siguen siendo testigos, `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y nadie ha revisado estas
trayectorias.

**Dónde.** `test_consciousness_ceiling.py` §5 y `docs/PHASE5_CONSCIOUSNESS_CEILING.md` §5. **Abierta a decisión
docente**, ahora con la evidencia que la decisión necesitaba.

### `TD-521` · La transición al paro circulatorio existe, es alcanzable, y el estado que alcanza no significa nada

**Qué se midió** (`test_circulatory_arrest_transition.py`, 11 pruebas; sólo lectura, sin elegir ninguna magnitud).
Corrige una lectura anterior: `TD-468` registra la regla del colapso apagada con **0 de 10** casos que la declaren, y
eso es cierto **del encuentro** —en los 60 minutos de las diez corridas la señal es 0 en las diez—, pero la razón es el
**tiempo**, no un mecanismo que falte. La hemorragia digestiva sin tratar recorre la transición completa: el canal de
**entrega** abre en el minuto **85**, el de **perfusión** en el **160**, `IMPENDING` en el **190** y `ESTABLISHED` en el
**209**. Los tres testigos llegan al mismo veredicto y separan sólo el cuándo.

**Por qué tarda.** La conjunción es `min(perfusión, entrega)` —A2-FD-018, la regla que se eligió frente al máximo—, así
que abre con el **segundo** canal, 75 minutos después del primero. Consecuencia medida: los dos opioides llevan su
entrega al fallo **total** (1,0000) con la perfusión intacta (0,0000) y **no pueden colapsar**. La hemorragia es el
único caso que mueve las dos coordenadas.

**El hueco.** `ESTABLISHED` dura **140 minutos** —del 209 al 348— con el pulso presente y la presión cayendo de 29 a 0
mmHg, y **no tiene consecuencia**: no hay transición terminal ni paro. En el minuto **349** la salida llega a cero con
pulso y el núcleo **detiene la corrida** con `UnresolvedBoundary`, diciendo que el umbral y la permanencia están por
decidir, en vez de mostrar un pulso y una presión sin gasto. Es una frontera declarada, y nombra con precisión lo que
falta. La **ruta dura** no tiene escritor: la única línea que asigna `pulse_present=False` en todo `clinical_core/` es
el lector de `derived.py:1994`.

**Lo que esto NO es.** Ni una decisión de encender la regla, ni una elección de testigo, ni una propuesta de umbral o
permanencia, ni validación clínica.

**Dónde.** `docs/PHASE5_CIRCULATORY_ARREST_TRANSITION.md`. **Abierta a decisión docente**, con cuatro preguntas
nombradas: qué debe hacer `ESTABLISHED`, si la ruta dura debe tener escritor, si la conjunción debe seguir siendo el
mínimo viendo el caso del opioide, y si un encuentro debe poder llegar a esto —que es una decisión de escala temporal,
no de mecanismo—.

### `TD-540` · La extremidad de la entrega no liga la conjunción del colapso ni un solo minuto — **MEDIDA (2026-12-28)**

**Qué faltaba.** De las cuatro preguntas abiertas de `TD-521`, la de si la conjunción debe seguir siendo el **mínimo**
se había medido por sus **cruces** (entrega en el 85, perfusión en el 160, `IMPENDING` en el 190, `ESTABLISHED` en el
209). Cuál de las dos extremidades **liga** la conjunción en cada minuto es otra pregunta, y no estaba medida: con el
mínimo, la que liga es la **menos** fallada —el freno—, no la que falla antes.

**Qué se midió** (`test_collapse_binding_limb.py`, 49 pruebas; sólo lectura, pura sensibilidad sobre lo ya certificado,
sin elegir ninguna magnitud). Los 349 minutos del curso sin tratar, en los **dos** casos de hemorragia digestiva y los
**tres** testigos: seis combinaciones.

- **La extremidad de la entrega liga CERO minutos**, en las seis. Falla antes y llega a 1 primero —comprobado—, y con el
  mínimo eso es justamente lo que la saca de la cuenta.
- **La perfusión liga exactamente 146 minutos**, el mismo número en las seis, y en **un solo tramo continuo**. El testigo
  mueve **dónde** empieza la ventana —`LOW` en el 103, `CENTER_REFERENCE` en el 85, `HIGH` en el 68— y **no** cambia su
  largo: el ancho en que la conjunción hace trabajo **no es un parámetro que el testigo gradúe**.
- El resto son **empates**: en 0 antes de que nada falle y en 1 con las dos saturadas. **Ningún** empate intermedio.
- Los dos casos dan las seis cifras idénticas, que es lo que `FD-3B` ya había medido por otra vía —sin tratar la presión
  es una sola fuente y los dos cursos coinciden—. **No es un hallazgo nuevo de este arnés.**

**Qué significa para la pregunta abierta.** La conjunción **no es decorativa**: hace trabajo 146 minutos. Pero **todo**
ese trabajo lo hace **una sola** de sus dos extremidades, y el máximo que las personas docentes rechazaron habría dejado
la señal en manos de la entrega durante **todo** el curso. Si el mínimo debe seguir siendo la regla sigue siendo
**decisión docente**: aquí sólo se midió quién liga.

**Lo que esto NO es.** Ni una decisión sobre la regla, ni una elección de testigo, ni un umbral propuesto, ni un cambio
de `clinical_core/` —el arnés comprueba que quedó intacto— ni nada encendido.

### `TD-541` · La entrega no liga el colapso en ninguna familia, y no puede: es la disposición de los umbrales — **MEDIDA (2026-12-28)**

**De dónde viene.** `TD-540` midió que en la hemorragia digestiva sin tratar la entrega no liga `min(perfusión, entrega)`
ni un minuto, y que la ventana de la perfusión dura **146** minutos en las seis combinaciones. Faltaba **por qué**.

**Qué se midió** (`test_collapse_limb_dominance.py`, 28 pruebas; sólo lectura, sin elegir ninguna magnitud). La
respuesta resultó **más general que GI**:

- **La entrega no liga en NINGUNA de las diez corridas publicadas**: las **seis** familias migradas dan cero minutos, en
  los tres testigos. No es un rasgo de la hemorragia.
- **Y no puede ligar, por aritmética.** Los umbrales de la entrega están **por encima** de los de la perfusión
  (`CENTER_REFERENCE`: 0,75 / 0,50 contra 0,55 / 0,35), de modo que para que su falla fuese la **menor** la entrega
  relativa tendría que correr entre **0,15 y 0,25 por encima** de la perfusión relativa, según el punto y el testigo.
- **Nunca corre por encima.** En las diez corridas `entrega − perfusión` tiene máximo **exactamente 0,00000** —el
  arranque compartido en 1,0— y mínimo negativo; en los 349 minutos del curso sin tratar, igual. Las **dos** condiciones
  juntas son el motivo, y ninguna sola basta: con la entrada bastante por encima la entrega **sí** ligaría, y con las dos
  entradas iguales **nunca** (comprobado en seis valores).
- **El 146 invariante, en cambio, sí es de GI.** Depende de que en esta familia las dos entradas casi coincidan
  —difieren a lo sumo **0,0033** en los sesenta minutos y **0,0149** en los 349—, de modo que el testigo, que traslada
  los **cuatro** umbrales por el mismo +0,05, mueve los **dos** extremos de la ventana los mismos minutos (−18 y luego
  −17). En el opioide las dos entradas llegan a diferir **0,77**: la coincidencia no es general y el 146 no se declara
  como tal.

**Qué significa para la pregunta abierta de `TD-521`.** Lo que `min` conjuga hoy, en **todo** el árbol migrado, es **una
sola** extremidad: la conjunción es una lectura de perfusión con otro nombre. El máximo que las personas docentes
rechazaron habría dado el resultado contrario y simétrico —la entrega siempre—. Si la regla debe seguir siendo el
mínimo, si los umbrales de la entrega deben bajar para que pueda ligar, o si la conjunción sobra, es **decisión
docente**.

**Lo que esto NO es.** Ni una decisión sobre la regla, ni una propuesta de umbral, ni un testigo elegido, ni un cambio de
`clinical_core/` —el arnés lo comprueba— ni nada encendido.

### `TD-542` · Los pares que la coherencia no comprueba, medidos sobre el candidato real — **MEDIDA (2026-12-28)**

**Qué faltaba.** `TD-364` dice que la capa de coherencia comprueba **un solo** par hallazgo↔llegada —examen neurológico
contra estado mental— y no los demás, y dice expresamente: «**No es una afirmación de que el candidato generado sea
incoherente en esos pares**». Nadie lo había comprobado.

**Qué se midió** (`test_synthetic_coherence_pairs.py`, 15 pruebas; sólo lectura, sin declarar ningún par). El candidato
publicado `synthetic_pneumonia_61f_candidate_v1` es de la familia `pneumonia`, y sus cuatro secciones de examen se
reusaron **literalmente** de los **dos** casos revisados de esa familia. La dimensión de cada par la da el **nombre de la
sección**, no un juicio clínico mío.

- **En los pares que la capa no comprueba, el candidato no es incoherente.** Los numéricos difieren poco de su caso de
  origen y **ninguno sale** de la banda que los dos casos revisados ya muestran: FC **114** (origen 108, banda 108–118),
  FR **29** (origen 30, banda 28–30), SpO₂ **90** (origen 89, banda 89–91). Los categóricos **coinciden exactamente**
  con su origen (`work_of_breathing` «Increased», `mental_status` «Alert»). La sección del abdomen no tiene dimensión de
  llegada que le corresponda: no es un par que falte, es un hallazgo sin valor que contradecir.
- **Y se ve en el material por qué el par comprobado es ése**: de los **14** campos observables, `mental_status` es el
  **único** en que los dos casos revisados **discrepan categóricamente** («Alert» contra «Drowsy»). En los demás campos
  categóricos los dos dicen lo mismo —`extremities` «Cool», `peripheral_perfusion` «impaired», `rhythm` «Sinus
  tachycardia», `work_of_breathing` «Increased»—, de modo que una frase reusada **no puede** contradecir la llegada en
  ellos: el material no ofrece con qué.

**Lo que esto NO resuelve, y hay que decirlo.** No dice que el par general sobre. Dice que **en esta familia y para este
candidato** el riesgo que `TD-364` nombra no se materializa, y por una razón que **no se generaliza**: otra familia cuyos
casos revisados discrepen en otro campo **sí** necesitaría su par, y una familia con **un solo** caso revisado no ofrece
discrepancia alguna, que es un hueco distinto y peor. Declarar un par por dimensión observable sigue siendo **decisión
docente**, y el flujo de seis etapas sigue previendo que lo cubra la revisión clínica del candidato.

**Lo que esto NO es.** Ni un par declarado, ni un cambio de la capa de coherencia, ni el candidato registrado en ninguna
parte —el arnés comprueba que `registered_anywhere` sigue en `false` y que `variant_by_id` lo sigue rechazando—, ni un
cambio de `clinical_core/` ni de `clinical_cases.py`, comprobado por `git status`.

### `TD-543` · La cola de familias excluye por tener adaptador, y así no puede ver la que traería mecanismo nuevo — **MEDIDA (2026-12-28)**

**Qué faltaba.** `TD-353` concluyó que «**ninguna familia candidata pasa a la vez las dos medidas publicadas**»: la cola
deja al síndrome coronario agudo (6 vías, **0** cursos distinguibles) y a la embolia pulmonar (5 vías, **1**), y la
compuerta medida de la secuencia única pide un mínimo de **2**. No se había medido **qué deja fuera esa cola antes de
ordenar nada**.

**Qué se midió** (`test_family_queue_scope.py`, 15 pruebas; sólo lectura, sin elegir familia ni abrir ninguna):

- **Cinco familias pasan la compuerta y están fuera de la cola**: `anaphylaxis` (3 cursos), `asthma` (3), `trauma` (3),
  `bradycardia` (2) y `pneumonia` (2). Cuatro quedan fuera por `NO_TIENE_ADAPTADOR_DE_SOMBRA`; la quinta, `asthma`, por
  `NINGUNA_VIA_COMUN_MUEVEN_SUS_ORDENES` (0 vías).
- **La condición de entrada a la cola es tener adaptador de sombra**, y el criterio de orden —cuántas vías comunes mueven
  sus propias órdenes— **sólo tiene valor donde ya hay adaptador**: en las cuatro excluidas, `shared_pathways` es `None`,
  no cero. La cola premia a las familias cuyos mecanismos **ya están migrados**, así que **estructuralmente no puede
  proponer** una familia que **añadiría** un mecanismo —que es lo que el encargo pide al ampliar «sin duplicar
  mecanismos fisiológicos»—.
- **Y `bradycardia`, la familia que `TD-537` identificó como la única de la cola con mecanismo propio nuevo** —ritmo como
  máquina de estados, reserva cronotrópica bajo bloqueo farmacológico y potasio, con **ninguna** de sus seis acciones
  mapeada—, **pasa la compuerta** con 2 cursos distinguibles. `TD-353` no la vio porque la excluyó **antes** de medir.
- Cruce con `TD-532`, que midió tres adaptadores **escritos y no registrados** (anafilaxia, hipoglucemia e infección
  respiratoria): **dos de ellos** —`anaphylaxis` y `pneumonia`— están entre las cinco que pasan la compuerta y quedan
  fuera, así que su exclusión depende de una **decisión de registro pendiente**, no de que falte el trabajo.
  `bradycardia` y `trauma` no tienen adaptador escrito en absoluto.

**Qué significa.** La frase de `TD-353` es cierta **de la cola**, no del banco: dentro de la cola, cero candidatas pasan
la compuerta; fuera, **cinco**. No es un error de aquella medición —declaró su criterio— sino el alcance que nadie había
mirado.

**Qué queda por decidir.** Las dos de `TD-353` siguen abiertas —qué se hace con las familias que la compuerta rechaza
(`FD-CASES-06`, `TD-226`) y cuál de las dos compuertas es la de registro (`FD-CASES-05`)— y ahora hay una **tercera**: si
la cola debe ordenarse por un criterio que **sólo pueden cumplir las familias ya migradas**.

**Lo que esto NO es.** Ni una familia elegida, ni una abierta a la sombra, ni un adaptador registrado —el arnés comprueba
que siguen siendo **seis** y que `bradycardia` no está—, ni una oportunidad declarada, ni un cambio de `clinical_core/`.

### `TD-544` · `TD-367` se cumplió hoy, y la guarda estuvo roja doce commits sin que nadie lo viera — **REPARADA (2026-12-28)**

**Qué pasó, y es mío.** `TD-367` advirtió que `docs/PHASE3_INTEGRATION_COST.md` «se invalida con **cualquier** módulo
raíz nuevo, incluso un arnés de prueba que la aplicación no ejecuta». Hoy añadí **doce** arneses de sólo lectura y
`test_integration_cost.py::test_k1` quedó **rojo desde el primero**, porque el documento se regeneró por última vez en
`fc4160e` —antes de la jornada— y **no lo volví a correr**. `run_regressions.py` no lo cubre, y mis verificaciones
fueron focalizadas sobre los archivos tocados, así que **doce commits salieron con esa guarda en rojo**.

**Clasificación honesta: regresión del cambio, mía, de hoy.** No es previa, no es ambiental y no es de orden.

**Qué cambió de verdad: nada del coste de integración.** El diff de la regeneración son **dos líneas**, las dos de
tamaño del grafo: de **2780 nodos y 7677 aristas** a **2783 y 7687**, y de **234 módulos** a **237**. Las nueve
compuertas siguen cerradas y las otras 45 pruebas del archivo pasaban antes y pasan ahora (**46 aprobadas** tras
regenerar).

**Qué se hizo, y con qué precedente.** Se **regeneró** con `test_integration_cost_analysis.render_all()`, la misma
función que lo produce, que es lo que `TD-367` registra haberse hecho la vez anterior («Esta línea regeneró y no cambió
la prueba»). **No se tocó la prueba**, no se añadió ninguna excepción y no se relajó ninguna garantía.

**Lo que esto añade a `TD-367`.** La vez anterior el delta fue de 4 módulos y se vio enseguida. Esta vez fueron 12 y la
guarda **no avisó durante toda la jornada**, porque sólo se dispara en la suite completa. Eso convierte la pregunta
abierta de `TD-367` en una más concreta: además de decidir si el documento se regenera en cada cambio, si los conteos
salen a un anexo o si la prueba compara sólo lo que no depende del tamaño del árbol, hay que decidir **si esta guarda
entra en `run_regressions.py`** —cuesta unos 80 s por corrida, y las regresiones corren antes de cada commit— o si queda
como responsabilidad de quien añade un módulo raíz. **Ninguna de las dos se decidió aquí.**

**Mientras tanto.** Corro `test_integration_cost.py` cada vez que añada un módulo raíz, que es lo que hoy faltó.

**Barrido de la misma clase, hecho el mismo día.** La pregunta siguiente era si otras guardas de censo habían quedado
igual de obsoletas. La respuesta, medida en segundos en vez de correr suites de diez minutos: **no**. El censo que
cuenta los módulos raíz **que la aplicación alcanza** —`test_physiology_provenance.reader_census()`, fijado en **369**
por `test_phase5_provenance_adapter.py`— **sigue en 369**, porque la aplicación no alcanza **ningún** módulo `test_*`
desde la inversión de dependencia de `TD-505`. Los doce arneses de hoy son todos `test_*`, así que el único conteo que
movieron es el del **grafo del árbol entero**, que es justamente el que `TD-367` nombra.

**Lo que de este barrido NO se hizo.** `test_phase2_closure.py` y las otras guardas pesadas de linaje **no se
ejecutaron**: dos intentos murieron por el tiempo de espera que yo mismo les puse (código 143 a los 1750 s y a los
580 s). No es un resultado sobre ellas; es que no se corrieron. Quedan para una corrida de suite completa.

### `TD-545` · El lactato que se ve es, en cinco de diez corridas, el de la llegada aclarándose — **MEDIDA (2026-12-28)**

**Qué se midió** (`test_lactate_production_clearance.py`, 22 pruebas; sólo lectura, sobre las diez corridas migradas
y el curso **sin intervención**). El mecanismo del núcleo es una línea (`derived.py::lactate_after_minute`, `KD-S1`):

    X' = X + k · D − X / tau_L

La producción **no lee el déficit del minuto**: lee la **deuda acumulada** `D`, que se salda sólo en un minuto sin
faltante. Comprobado minuto a minuto contra el propio paso del núcleo, sin reimplementarlo.

| régimen | corridas | deuda | lactato |
|---|---|---|---|
| **sólo aclaramiento** | `asthma_49m`, `asthma_24f`, `opioid_35m`, `opioid_67f`, `pulmonary_edema_58m` | **exactamente 0 en los 350 minutos** | **0 subidas, 349 bajadas**: de 1,0–1,8 a <0,1 |
| **produce y no alcanza** | `pulmonary_embolism_33f` | sube a 1,79 en una ventana, 0 en 299 de 350 | 0 subidas: su producción nunca supera a su propio aclaramiento |
| **deuda de llegada** | `acs_70f_left_main`, `pulmonary_embolism_61m` | llega en **20,000000 exacto** y nunca vuelve a 0 | sube 231 y 194 minutos |
| **todo producido** | `gi_bleed_57m`, `gi_bleed_72f` | llega en 0 y sube a 129,9 | llega en **0,000** y sube casi todos los minutos |

**Tres hallazgos materiales.**

1. **En cinco de las diez corridas la producción es idénticamente cero**, porque la deuda vale cero en **todos** los
   minutos. Ahí «producción y aclaramiento» es, de hecho, **sólo aclaramiento**: lo que la pantalla muestra es el
   valor que el caso declaró al llegar, decayendo. Es la misma causa aguas arriba que `FD-REP5` midió en la carga
   cerebral —quien compensa no acumula deuda—, ahora visible en una segunda variable.
2. **Las dos constantes no son comunes**: la hemorragia digestiva corre con `tau_L` **60** y ganancia **0,000556**,
   y las otras ocho corridas con **120** y **0,000245** —aclaramiento al doble de velocidad y 2,3 veces la ganancia
   de producción—. Y **coincide** que la hemorragia digestiva es la única familia cuyo lactato es **todo** producido
   (llega en 0), así que no se puede leer una cosa sin la otra.
3. **La asimetría de la llegada se ve también aquí**: ACS y una embolia llegan con una deuda declarada de **20**, y
   las dos de la hemorragia digestiva con **0**. Es `D0` —que esos dos casos no declaran severidad de llegada— en
   una variable distinta de las que ya lo mostraban.

**Dos precisiones, contra lo que yo había supuesto.** Los dos casos de GI **no** son idénticos en esta variable: son
iguales hasta **polvo de coma flotante** (<1e-15 en el exceso, <1e-13 en la deuda), y la prueba fija la cota en vez
de afirmar identidad. Y **tres** familias producen lactato, no una: lo que distingue a la hemorragia digestiva es
que es la única en que **todo** lo visible es producido.

**Lo que esto NO es.** Ninguna magnitud elegida ni propuesta —las dos constantes se leen del perfil comprometido de
cada familia—, ninguna fisiología cambiada, `clinical_core/` intacto (comprobado por la propia prueba), ningún
registro sellado tocado y ninguna autoridad ampliada. **Y no se midió ningún curso tratado**: qué hace una
transfusión con el lactato ya producido es la pregunta siguiente, y no está medida.

**Qué queda por decidir.** Si las dos constantes deben ser comunes al núcleo o propias de cada familia —hoy difieren
sin que ninguna decisión docente lo haya resuelto—, y si los casos que no declaran deuda de llegada deben
declararla, que es la misma pregunta de `D0` por otra puerta. Ninguna se toma aquí.

### `TD-546` · En las veinte trayectorias certificadas la transfusión **detiene** el lactato y nunca lo aclara — **MEDIDA (2026-12-28)**

**Qué se midió** (`test_lactate_in_the_reviewed_set.py`, 15 pruebas; sólo lectura del registro **sellado**
`PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json`, sin recalcular ninguna trayectoria y sin tocar el registro). Las
veinte series de lactato de los diez caminos sobre los dos casos, 25 lecturas cada una, del minuto 1 al 120.

| grupo | caminos | lactato |
|---|---|---|
| **transfunde en el minuto 0** | 10 | **completamente plano**: exactamente el valor de llegada (4,40 y 3,40) en las 25 lecturas |
| **transfunde en el minuto 30** | 2 (`3B-M-C`, `3B-F-C`) | sube 11–12 pasos y luego se detiene |
| **nunca transfunde** | 8 | sube de 16 a 20 de los 24 pasos |

**El hallazgo, en una línea: en los 480 pasos de las veinte trayectorias el lactato baja exactamente UNA vez**, y es
en `3B-M-C`. Transfundir no lo aclara: lo **congela**. Un residente que transfunde en el minuto 0 ve el lactato
quieto en 4,40 durante dos horas, ni peor ni mejor.

**Dos precisiones.**

- **Plano equivale a transfundir en el minuto 0**, comprobado como equivalencia en los dos sentidos. Y los cinco
  planos que además dan norepinefrina —uno, dos o tres cambios de tasa después de transfundir— tienen, punto por
  punto, **la misma serie** que `3B-M-A`, que no da vasopresor ninguno: el vasopresor no mueve el lactato.
- **Cuatro de los planos del caso femenino repiten el mismo curso**: `SUCCESSOR_2` ya declara que `3B-F-B`,
  `3B-F-D`, `3B-F-E` y `3B-F-J` no alcanzan su paso de vasopresor y registran el curso de `3B-F-A`. Contarlos como
  cuatro observaciones sería contar cuatro veces la misma. Descontados, quedan **16 cursos distintos**, 6 de ellos
  planos, y el hallazgo se sostiene en todos.

**Procedencia, que aquí importa más que de costumbre.** Este lactato es el que **la sala muestra** —el motor
heredado— y llega en 4,40 y 3,40. **No** es el exceso del núcleo común, que en los mismos dos casos llega en
**0,000** y sube (`TD-545`). Son dos cantidades de dos motores distintos; esta línea no las suma ni las compara.

**Lo que esto NO dice.** Que el lactato deba bajar tras la transfusión, a qué ritmo y desde qué momento es una
decisión clínica y docente que **nadie ha tomado**, y esta línea no la toma. No se eligió ninguna magnitud, no se
cambió ninguna fisiología, no se tocó `clinical_core/`, el lector, el registro sellado ni ninguna concesión, y
**ninguna persona docente ha revisado todavía estas trayectorias**, de modo que el hallazgo no tiene lectura clínica.

**Qué queda por decidir.** Si el aclaramiento del lactato tras la reanimación debe ser observable dentro del
encuentro —hoy no lo es en ninguno de los 16 cursos distintos— y, de serlo, si eso toca al motor heredado, al núcleo
común (que sí tiene aclaramiento de primer orden, `TD-545`) o al acoplamiento entre ambos.

### `TD-547` · Runbook de despliegue de `demo-estable`, con la huella conciliada — **ENTREGADO (2026-12-28)**

**Qué se entregó.** `docs/revision/RUNBOOK_DESPLIEGUE_DEMO_ESTABLE.md`: un runbook autosuficiente de PostgreSQL,
autenticación, inicialización administrativa, interruptores docentes y verificación de la huella, con todo
**verificado sobre una copia limpia de `b3c9c58`** y no recordado.

**La huella, conciliada.** El mandato pedía resolver «la discrepancia entre la huella informada y la que figura en el
paquete de entrega certificado». **Entre esas dos no hay discrepancia**: el paquete dice que tras el reinicio debe
servir `c2a10836f0e8`, y al calcularla en un `git worktree` nuevo de `b3c9c58` —sin nada del árbol de trabajo—
`build_identity.fingerprint()` devuelve exactamente `c2a10836f0e8`. Lo que convive en los documentos son **cuatro**
huellas y el runbook las separa: `7ff2ff44522b` (lo que servía antes), `2cefbc7f68a9` (la cabeza del 2026-12-27, ya
superada), **`c2a10836f0e8`** (la que debe servir) y `65f376afe3f6`, que es de `fc4160e` y **no pertenece a esta
rama**: si aparece en la portada, el despliegue está apuntando a desarrollo.

**Lo que el runbook fija, verificado contra el código** (`test_deployment_runbook.py`, 20 pruebas):

- PostgreSQL **no es opcional**: SQLite se rechaza en la nube aunque se declare, porque el código detecta Streamlit
  Cloud por la ruta del checkout; los controladores ya están en `requirements.txt`; el esquema se crea solo.
- `MRS_AUTH_MODE` desconocido **falla cerrado** y no cae a compartido ni a anónimo.
- Las dos variables de administración van **las dos o ninguna**, el hash es `pbkdf2_sha256$600000$sal$digesto` —un
  `md5$…` se rechaza con su propia queja— y el *bootstrap* **nunca reemplaza** una administradora existente.
- Los rótulos de la pantalla de invitaciones que el runbook manda pulsar —«Invite role», «Create invitation»,
  «Hide invitation»— **existen**, comprobado en `account_portal.py`.
- La portada escribe el rótulo de build **antes** del acceso, y ese rótulo no lleva rama ni commit.

**Por qué la prueba vale aunque corra en desarrollo.** Los cinco archivos que el runbook cita —`account_portal.py`,
`account_store.py`, `app.py`, `build_identity.py`, `requirements.txt`— son **byte a byte los mismos** en `b3c9c58` y
en la cabeza de desarrollo, y la prueba lo comprueba con `git diff`: si alguna vez divergen, se pone roja y avisa de
que el runbook puede haber dejado de describir lo que la demostración sirve.

**Lo que NO se hizo.** No se desplegó nada —es proceso de quien administra—, no se leyó la huella servida
(`data.streamlit.io` está fuera de la lista de hosts permitidos), no se publicó ninguna etiqueta (HTTP 403 en este
entorno), **no se enviaron invitaciones** y no se tocaron base de datos, credenciales ni permisos de ningún
despliegue. `demo-estable` sigue en `b3c9c58` y no recibió ningún desarrollo experimental.

### `TD-548` — el lactato del núcleo no puede bajar porque el caso declara que nada de él es aclarable

**Qué se midió.** El candidato `test_lactate_candidate_analysis.py` (capa de desarrollo, fuera de `clinical_core/`, que **sólo
lee**) nombra las ocho cantidades que pide el mandato del 2026-12-28 y las mide sobre nueve escenarios de
`gi_bleed_57m`: sin tratamiento, cristaloide precoz, cristaloide insuficiente, transfusión precoz, tardía y muy
tardía, hemostasia sola, y las dos combinaciones. Arnés: `test_lactate_candidate.py`, **30 pruebas, verdes**.

**El mecanismo del núcleo ya hace lo que el mandato pide, y sin constante nueva.** De tres reglas ya certificadas
—la producción lee la **deuda** y no el déficit del minuto (`KD-S1`), la deuda se salda de primer orden sólo en un
minuto **sin** déficit (`P2I-2AC`/`P2I-2AD`), y el aclaramiento es de primer orden— se **sigue**, medido:

| escenario | recuperación hemodinámica | recuperación metabólica | desacople | pico del exceso |
|---|---|---|---|---|
| sin tratamiento | nunca | nunca | — | 1,736 y subiendo |
| cristaloide 2000 mL min 10 | **nunca** (toca cero y lo pierde) | nunca | — | 1,028 |
| hemostasia sola | **nunca** | nunca | — | 0,398 |
| cristaloide + hemostasia | nunca | nunca | — | 0,015 |
| sangre 2 U min 10 | 13 | 68 | **55 min** | 0,002 |
| sangre 4 U min 60 | 72 | 111 | **39 min** | 0,112 |
| sangre 4 U min 120 | 142 | 169 | **27 min** | 0,531 |

Es decir: el volumen sin contenido **no** recupera y detener la pérdida **no** repone lo perdido —las dos
conductas son clínicamente defendibles y ninguna se programó—; el **pico de lactato llega después** de la
recuperación hemodinámica; tratar más tarde deja un pico más alto y retrasa ambas recuperaciones. El desacople
**se acorta** al tratar más tarde (55, 39, 27 min), que es lo contrario de lo esperable: queda declarado como
medición, abierto a lectura clínica, no como propiedad deseada.

**Dónde está la limitación: en la declaración del caso, no en el mecanismo.** `anchors.lactate_baseline` es
`anchors.lactate − anchors.arrival_lactate_excess`, y es el valor **al que tiende el aclaramiento**. Los **dos**
casos de hemorragia digestiva declaran `arrival_lactate_excess = 0,0`, es decir «ninguna parte de este lactato es
reversible». Consecuencia medida: **un paciente completamente reanimado conserva su lactato de llegada —4,40 o
3,40— durante las cuatro horas**. El número sólo puede subir.

**Región medida de la fracción aclarable** (barrido de los dos casos, con y sin transfusión precoz):

| exceso declarado | sin tratar | transfundido al minuto 10 |
|---|---|---|
| 0,0 (lo que declaran hoy) | sube | **no baja nunca** |
| **0,4 – 1,6** | **sube** | **baja** |
| ≥ 2,0 | **baja sin tratamiento** | baja |

La frontera cae entre 1,6 y 2,0 **en los dos casos por igual**, pese a que llegan con 4,40 y 3,40: la pone el
mecanismo común, no el paciente. `REGION_FRACCION_ACLARABLE = (0,4 ; 1,6)` con los tres testigos de costumbre
(`LOW` 0,4, `CENTER_REFERENCE` 1,0, `HIGH` 1,6), estado
`CANDIDATE_MEASURED_NOT_CHOSEN_PENDING_FACULTY_DECISION`: **ninguno elegido, calibrado ni aprobado**. Cambiar la
fracción **no** cambia con qué lactato llega el paciente: lo que se declararía es qué parte de ese número es
reversible, no el número.

**Corrección a `TD-545` y `TD-546`.** Las dos entradas contrastan «el exceso del núcleo vale 0,000» con «la sala
llega con 4,40» y las leen como dos cifras de dos motores distintos. Es una comparación mal planteada: 0,000 es el
**exceso** y 4,40 es la **concentración**. Con la basal incluida, la concentración del núcleo al minuto 0 es
**exactamente 4,40**, la misma de la sala: **los dos motores coinciden en la llegada** y difieren en la evolución.
Las mediciones de ambas entradas siguen siendo válidas; su interpretación de esa diferencia, no. Se corrige aquí y
no se reescriben.

**Qué es común y qué es del paciente.** De las ocho cantidades, **siete** son mecanismo común —basal, producción,
aclaramiento, déficit de entrega, deuda, y las dos recuperaciones, que son lecturas del mismo estado y no física
nueva— y **una sola** es del paciente: el exceso de lactato al inicio del encuentro, que ya existe como campo por
caso y que el núcleo **rechaza** si no nombra su fuente. Las constantes siguen siendo el punto de partida: aquí no
se declara ninguna.

**Lo que el candidato no hace.** No introduce ninguna regla «transfusión → el lactato baja»; no elige ninguna
magnitud; no cambia ninguna constante; no propone que las constantes difieran por familia —hoy difieren, `TD-545`,
y eso sigue siendo decisión docente abierta—; no calibra el núcleo contra el motor heredado; no toca
`clinical_core/`, el lector, los baselines ni ningún registro sellado; y **ninguna pantalla lo importa**
(comprobado por prueba). El congelamiento del lactato de la **sala** (`TD-546`) sigue abierto y es un defecto del
motor heredado, no del núcleo.

**La otra mitad del mandato: dónde está la limitación de la sala.** En el motor heredado el lactato **no es una
variable de estado**: se calcula al pedirlo, en `family_engine.py:2815`, como
`max(0,8 ; baseline_lactate + (circulation − 1) × 2)`, redondeado a un decimal. No hay producción, ni aclaramiento,
ni deuda, ni tiempo: es una **función instantánea de la circulación**. Y `baseline_lactate` es el resultado de la
propia investigación de lactato del caso (`clinical_cases.py:375`), es decir **la cifra de llegada**. De ahí se
sigue, sin medir nada más, lo que `TD-546` midió: al transfundir, la circulación vuelve hacia 1, el término
`(circulation − 1) × 2` se anula y el valor **se pega a la cifra de llegada**, donde se queda. Por construcción la
sala no puede mostrar un retraso, una deuda ni un desacople.

Las dos limitaciones tienen **la misma forma** —un piso igual a la cifra de llegada— y **origen distinto**: en el
núcleo es una declaración del caso que se puede cambiar dentro del mecanismo existente; en la sala es la ausencia
del mecanismo. Por eso la solución candidata se desarrolla en el núcleo y la de la sala es una decisión: darle al
lactato del motor heredado una variable de estado cambiaría lo que el residente ve en producción y está **fuera**
de lo autorizado.

**Estado.** Candidato medido. Pendiente: la decisión clínica sobre la fracción aclarable del lactato de llegada,
registrada en `docs/REGISTRO_UNICO_DECISIONES_PENDIENTES.md`.

### `TD-549` — los tres adaptadores, registrados; y por qué no pueden entrar donde están los seis

**Qué se hizo.** La autorización del 2026-12-28 pedía registrar los adaptadores existentes de anafilaxia,
hipoglucemia y neumonía manteniendo la autoridad de ejecución desactivada, y revisar la lógica de la cola de
familias. Las dos cosas están hechas, con `test_family_registration.py` (16 pruebas) y la sección 6 nueva de
`test_family_queue_scope.py` (20 pruebas en total). Los tres adaptadores existían en `phase5_families/` y nadie los
registraba.

**Dos registros, por una razón medida.** `runtime_shadow_families` tiene ahora:

- `ADAPTERS`: los **seis** cuya fisiología está **dentro** del núcleo certificado. Todo lo que enumera familias para
  correrlas, repetirlas o digerirlas lee éste, y sigue dando seis.
- `REGISTERED_ADAPTERS`: los **nueve**. `adapter_for` responde desde aquí, de modo que «¿esta familia tiene
  adaptador?» tiene una sola respuesta.

La separación **no** es de nomenclatura. Al poner los tres en `ADAPTERS` la suite dio **92 fallas y 20 errores**, y
la causa es una sola, medida: sus tipos de contribuyente están registrados en la capa de la Fase 5 y no en la del
núcleo, así que `clinical_core.integration.from_spec` no puede reconstruirlos —`ProvenanceError: no contributor type
'p5_anaphylactic_reaction'`— y una corrida suya no se repite desde su especificación. La misma frontera aparece en la
procedencia: las instantáneas de los seis citan valores **dentro** de `clinical_core/`
(`clinical_core.acs_migration.LOSS_PER_MIN[1] = …`) y las de los tres citan `phase5_families`, las magnitudes
aprobadas de la sala y documentos, es decir **fuera del digesto del núcleo**. Por eso registrar **no** es certificar,
y certificarlos exige mover o citar esas magnitudes desde el núcleo: decisión de fisiología y de gobernanza, no de
registro.

**Lo que no se movió.** Los tres declaran `live = False`; las familias vivas de la sombra siguen siendo `gi_bleed` y
`opioid`; `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`; la matriz de mecanismos sigue cubriendo exactamente las
seis; ninguna garantía se debilitó. Tres pruebas de `test_runtime_shadow_families.py` se **precisaron** diciendo de
qué conjunto hablan, sin cambiar lo que exigen, y la familia sin adaptador de una de ellas pasó de `pneumonia`
—que ya lo tiene— a `trauma`, que sigue sin tenerlo.

**La revisión de la cola.** El mandato pedía que tener adaptador no impidiera identificar qué mecanismos siguen
faltando. Medido tras el registro: `anaphylaxis` y `pneumonia` **no entraron** en la cola; sólo cambiaron de razón
de exclusión, de `NO_TIENE_ADAPTADOR_DE_SOMBRA` a `LA_MATRIZ_DE_MECANISMOS_NO_LA_MIDIO`. Por eso se añadió
`missing_mechanisms()`, una lectura **independiente de la elegibilidad** que recorre las **doce** familias y dice,
para cada una, cuántas de sus acciones declaradas no llegan a ningún contribuyente del núcleo y si sus magnitudes
están dentro del digesto:

| familia | ¿adaptador? | acciones declaradas | sin contribuyente del núcleo | ¿dentro del digesto? |
|---|---|---|---|---|
| `bradycardia` | no | 6 | **6** | — |
| `renal_colic` | no | 6 | **6** | — |
| `trauma` | no | 5 | **5** | — |
| `acs` | sí | 3 | **3** | sí |
| `pulmonary_edema` | sí | 3 | **3** | sí |
| `asthma` | sí | 3 | 2 | sí |
| `hypoglycemia` | sí | 3 | 2 | **no** |
| `opioid` | sí | 3 | 2 | sí |
| `pulmonary_embolism` | sí | 3 | 2 | sí |
| `anaphylaxis` | sí | 4 | 1 | **no** |
| `gi_bleed` | sí | 3 | 1 | sí |
| `pneumonia` | sí | 3 | 1 | **no** |

**Hallazgo material.** `acs` **encabeza** la cola —seis vías comunes mueven sus órdenes— y **ninguna** de sus tres
acciones definitivas llega a un contribuyente del núcleo. Lo mismo `pulmonary_edema`. Tener adaptador estaba
ocultando exactamente eso, que es lo que el mandato pedía dejar de ocultar. Y la familia más consolidada,
`gi_bleed`, es la que menos huecos tiene (1 de 3): la cola mide consolidación, no oportunidad.

**Defecto propio, reparado.** `test_phase4_family_priorities.py::test_a1` comparaba el documento publicado byte a
byte con su generador, y el 2026-12-28 se le anexó texto **a mano**: la prueba quedó **roja desde `6b51c69`** y no
se detectó porque no se corrió ese archivo. El anexo se movió **al generador** (`render_scope`), sin perder nada de
lo que decía, y el documento vuelve a ser exactamente lo que la medición produce. La huella fijada pasó de
`4254e4fa…1fbc` a `41a1879e…04fa` porque la medición cambió, no porque se relajara nada.

**Estado.** Registrado, con la autoridad apagada. Pendiente: la decisión sobre si las magnitudes de las tres
familias se mueven al núcleo —única vía para que pasen de registradas a certificadas— y la decisión, ya abierta en
`TD-353` y `TD-543`, sobre el criterio de orden de la cola, que ahora tiene al lado una lectura de huecos que no
depende de él.

### `TD-550` — deriva previa del censo de registros sellados que mencionan la hemorragia digestiva

**Qué se halló.** `test_coord_d1.py::test_e4` fijaba en **97** los registros sellados que mencionan `gi_bleed` y en
**23** los que además llevan una frecuencia respiratoria. La medición da **103** y **28**. **Falla igual en
`bbf10ca`**, comprobado con el árbol de trabajo guardado: es deriva **previa a este encargo**, de ciclos que
sellaron registros nuevos sobre la familia y no repuntaron el censo.

**Lo que no se movió, verificado.** Las dos cifras que la propia prueba declara importantes siguen exactas: los
registros que de verdad **guardan** la frecuencia del núcleo siguen siendo **3** —`PHASE3_GI_STAGE_3B_REVIEW_SET.json`,
su sucesor y su segundo sucesor, comprobados por nombre— y los valores en riesgo siguen siendo **480**. Lo que creció
es cuántos registros **mencionan** la familia, que crece con cada registro nuevo y no pone nada en riesgo.

**Qué se hizo.** Se repuntaron los dos censos de mención, en `test_coord_d1.py` y en
`test_single_source_rules_analysis.MEASURED`, con la razón escrita al lado. Ningún registro sellado se tocó y
ninguna garantía se debilitó: las aserciones de los 3 registros y los 480 valores quedaron como estaban y pasan.

**Estado.** Cerrada.

### `TD-551` — las cinco fuentes de la consciencia y la regla del colapso, medidas

**Qué se hizo.** El punto 3 del mandato del 2026-12-28 pedía una representación mecanística candidata que
distinguiera **flujo**, **contenido de oxígeno**, **disponibilidad de sustrato**, **depresión farmacológica** y
**lesión neurológica estructural**, sin doble contabilización y conservando la reversibilidad; decidir **qué canales
necesitan escritor propio** sin presuponer que toda alteración entra por `N`; conservar provisionalmente la regla del
mínimo y comparar alternativas; e **investigar por qué la entrega no determina la conjunción**. Todo eso está medido
en `test_consciousness_channels_analysis.py` y `test_consciousness_channels.py` (**22 pruebas**, verdes), que sólo
**leen** lo que el núcleo calcula. `clinical_core/` no se editó, comprobado por prueba.

**Los dos canales que hay, leídos del propio núcleo.** `F` (`aux.systemic_encephalopathy_burden`) se mueve con la
**entrega relativa sola** —su docstring lo dice: «no pressure, SpO2 or lactate is read here»— y `N`
(`primary_neurologic`) es «leído como sí mismo, nunca escrito por una causa sistémica, **estático en el encuentro**».
Dos canales para cinco fuentes.

| fuente | canal de hoy | ¿escritor propio? | ¿reversible en el encuentro? |
|---|---|---|---|
| flujo | `F` | no: comparte | sí |
| contenido de oxígeno | `F` | no: comparte | sí |
| disponibilidad de sustrato | **ninguno** | **no existe** | — |
| depresión farmacológica | `N` | no: comparte | **no: `N` es estático** |
| lesión neurológica estructural | `N` | no: comparte | no (y así debe ser) |

**Hallazgo 1 — la causa más reversible vive en el canal que no puede revertir.** Las dos corridas de opioide llevan
su alteración en `N = 0,500` y `F = 0,000`: el nivel de consciencia **no baja en ningún minuto** de ninguna de las
dos, medido. La depresión por opioide es, de las cinco, la que una intervención deshace más rápido, y es la única
que el encuentro no puede deshacer. Esto responde «no presupongas que toda alteración debe ingresar por `N`» con
evidencia y no con preferencia.

**Hallazgo 2 — el flujo y el contenido no se distinguen**, porque la entrega es su producto. Las cinco corridas con
`F = 1,000` son todas de flujo; el **edema pulmonar, cuyo insulto es la oxigenación, tiene `F = 0,000` y nivel 0**.

**Hallazgo 3 — el sustrato no tiene canal**: ningún campo de `AuxiliaryState` lleva glucosa.

**Dónde está la doble contabilización, localizada.** `systemic_burden_after` y `collapse_burden_after` leen **la
misma** `delivery_failure`. Un candidato de contenido que entrara por `F` movería la consciencia y la señal de
colapso desde una sola causa. Por eso tres de las cinco fuentes se declaran **necesitadas de escritor propio** y una
—la estructural— se declara **correctamente servida por `N`**, porque ahí el estatismo es lo que corresponde.

**Por qué la entrega no determina la conjunción, respondido.** Con el mínimo, lo que **topa** la señal es el
componente menor, y en las diez corridas migradas ese componente es **siempre la perfusión**: la entrega no manda ni
un minuto, **0 de todos**. Y no es que la entrega no falle:

| corrida | fallo de entrega | fallo de perfusión | mín (hoy) | máx |
|---|---|---|---|---|
| `acs_70f_left_main` | **1,000** | 0,000 | **0,000** | 1,000 |
| `pulmonary_embolism_61m` | **1,000** | 0,000 | **0,000** | 1,000 |
| `pulmonary_embolism_33f` | **1,000** | 0,244 | 0,244 | 1,000 |
| `gi_bleed_57m` / `72f` | 1,000 | 1,000 | 1,000 | 1,000 |
| asma ×2, opioide ×2, edema | 0,000 | 0,000 | 0,000 | 0,000 |

Un paciente cuya entrega de oxígeno ha fallado **por completo** aporta **nada** a la señal de colapso si la perfusión
no falla también. Las cuatro reglas (mínimo, producto, máximo, media) se comparan en el arnés y **`REGLA_VIGENTE`
sigue siendo el mínimo**: el máximo llamaría colapso a un fallo de entrega aislado, que es precisamente la razón de
no sustituir una regla por otra sin decisión clínica.

**La frontera del minuto 349, resuelta.** Era la pregunta abierta de si esa frontera es la regla de colapso apagada o
algo distinto. **Es la regla de colapso**, con su mensaje exacto: el gasto efectivo llega a cero con pulso presente,
ninguna transición terminal declarada aplica —los dos parámetros del colapso valen `None` en el perfil
comprometido—, «so the run stops instead of showing a pulse and a blood pressure without output». La corrida llega a
348 y se detiene en 349. **La conducta es la correcta**: el núcleo se niega a mostrar un pulso y una presión sin
gasto en vez de inventar una transición. La transición extrema que falta es la decisión clínica que el mandato
anticipa, no un defecto que tapar.

**Lo que no se hizo.** No se escribió ningún canal, no se eligió ninguna regla, no se tocó `clinical_core/` ni el
lector, no se encendió nada y ningún parámetro pasó a aprobado. `ESTADO` =
`CANDIDATE_MEASURED_NOT_CHOSEN_PENDING_FACULTY_DECISION`.

**Estado.** Medido y abierto a decisión clínica.

### `TD-552` — la línea de bradicardia, abierta: dos piezas existen, dos exigen enmienda

**Qué se hizo.** El punto 4 del mandato del 2026-12-28 autoriza abrir la línea experimental de bradicardia «incluyendo
el canal del potasio, la conducción, los estados del ritmo y la reserva cronotrópica bajo efectos farmacológicos», y
añade que no se construyan motores independientes por enfermedad: «si una familia necesita una capacidad ausente,
incorpórala como mecanismo común candidato». Para saber qué mecanismo común falta hay que medir cuál existe, y eso es
lo que hacen `test_bradycardia_line_analysis.py` y `test_bradycardia_line.py` (**16 pruebas**, verdes), que sólo leen.

| pieza | ¿existe? | estado medido | ¿exige enmienda? |
|---|---|---|---|
| estados del ritmo | **sí, el vocabulario** | 11 códigos, con `complete_av_block` y `paced`; el código **no cambia en ninguna corrida** | **no** |
| canal del potasio | **no, sólo el dato** | se transporta a tres sitios y **ningún mecanismo lo lee** | **sí** |
| conducción | **no existe** | **cero** apariciones en `clinical_core/` | **sí** |
| reserva cronotrópica | **sí, Enmienda 4** | `chronotropic_reserve_bpm`, `None` en los diez casos | **no** |

**El potasio, medido y no grepeado.** Declarando `k` de **2,0 a 9,0 mmol/L** —de hipokalemia grave a hiperkalemia
letal— la trayectoria es **idéntica**, canal por canal y minuto a minuto, en `gi_bleed_57m` y en `acs_70f_left_main`.
No se concluye de una búsqueda de texto: se concluye de que la fisiología no se entera. Y sin embargo el dato viaja:
está en las capas de llegada (`anchors.k`), en el estado (`k=anchors.k`) y en la tabla de comparación (`c.k`). Es un
valor de laboratorio transportado, no un canal.

**El ritmo, medido por conducta.** Varios módulos del núcleo construyen un `RhythmState` cada minuto para llevar la
frecuencia adelante, y eso **no es conducir el ritmo**: la primera versión de esta medición confundió las dos cosas y
se corrigió. Medido como corresponde, el **código** del ritmo no llega a ser otro en ninguna de las diez corridas
—`('sinus',)` en todas—; el único camino que lo cambiaría es el terminal del colapso, apagado (`TD-551`).

**La lectura de la línea.** La bradicardia **no necesita un motor propio**, que es justo lo que el mandato prohíbe.
Necesita dos mecanismos comunes que hoy no existen —la **conducción**, que no aparece ni una vez, y el **potasio como
canal** y no como cifra— y que el vocabulario de ritmo ya escrito tenga por fin quién lo conduzca. La reserva
cronotrópica, que el cuadro bajo betabloqueo necesitaría, **ya existe** desde la Enmienda 4 y está declarada en
**ningún** caso.

**Lo que no se hizo.** No se propuso ninguna fisiología, no se declaró la familia, no se escribió ningún canal, no se
tocó `clinical_core/` —comprobado por prueba— y no se abrió ninguna enmienda: incorporar la conducción o el potasio al
núcleo es decisión clínica y de gobernanza. `ESTADO` = `LINE_OPENED_STARTING_POINT_MEASURED_NO_MECHANISM_PROPOSED`.

**Estado.** Línea abierta, punto de partida medido.

### `TD-553` — los bloques obligatorios de verificación, con un selector que falla cerrado

**Qué se hizo.** El punto 7 del mandato del 2026-12-28 autoriza incorporar la guarda de `TD-544` al proceso
obligatorio «cuando un cambio afecte el censo de módulos o el grafo de integración», permite no correr una guarda
cara en cada edición «si puedes determinar de manera fiable cuándo resulta afectada», exige correrla «antes de
publicar un cambio que pueda invalidarla» y pide además «un bloque obligatorio de verificación curricular y
Management Trace, complementario al nivel 2 fisiológico». Está hecho en
`test_verification_blocks_analysis.py` y `test_verification_blocks.py` (**24 pruebas**, verdes), y **incorporado al
proceso**: la skill `verificar-y-entregar` lleva una sección 5bis nueva que nombra los tres bloques y da el comando.

**Los tres bloques.**

| bloque | qué corre | cuándo es obligatorio |
|---|---|---|
| censo y grafo | `test_integration_cost.py` | añade o borra un módulo raíz; toca un **documento generado**; toca el núcleo o el lector; toca cualquier módulo raíz de la aplicación |
| curricular y Management Trace | 7 archivos de `clinical_trace*` y `curricular_*` | toca la cadena curricular o el registro |
| regresiones | `run_regressions.py` | **siempre**, sin excepción |

**La parte que importa: falla cerrado.** La pregunta que el selector contesta no es «¿creo que esto afecta la
guarda?» sino «¿puedo demostrar que **no** la afecta?». Una ruta que no sabe clasificar exige **todos** los bloques,
comprobado por prueba. No pedir nada por no saber es exactamente el modo en que una guarda se queda sin correr.

**Su fiabilidad, medida sobre material real y no inventado.** Cinco cambios de esta misma jornada, de los que se sabe
cuáles rompieron una guarda de verdad:

| cambio | ¿pide el bloque caro? | ¿rompió la guarda? |
|---|---|---|
| `TD-548`: añade un módulo raíz nuevo | sí | **sí** |
| `TD-549`: anexa texto a mano a un documento generado | sí | **sí** |
| `TD-549`: cambia el registro de adaptadores | sí | **sí** |
| `TD-550`: sólo repunta un censo en dos pruebas | no | no |
| `TD-551`: sólo arneses `test_` y la deuda | no | no |

**5 de 5.** Y la economía es real y está acotada: añadir un arnés con prefijo `test_` **no** pide los 80 segundos del
bloque caro, porque medido en `TD-551` y `TD-552` no mueve el censo.

**Una distinción que el selector hace y la lección no tenía.** El censo lo mueve **añadir o borrar** un módulo raíz,
no **editarlo**. Una edición sí puede mover el grafo, así que el bloque se pide igual, pero con **otra razón**. La
honestidad del motivo importa: con un motivo correcto el selector se puede afinar más adelante; con un motivo
genérico, no.

**Por qué esta deuda existe.** La lección se pagó **dos veces en una jornada**: el documento del coste de integración
estuvo rojo **doce commits** (`TD-544`) y el de prioridades de familias **tres** (`TD-549`). En los dos casos la
guarda existía y nadie la corrió, porque nada decía cuándo había que correrla. Los dos documentos quedan ahora
nombrados en `GENERADOS`, con su generador comprobado por prueba, y **ninguno** puede entrar en la lista de rutas
inocuas: también eso se comprueba.

**Lo que no se hizo.** No se tocó el nivel 2 fisiológico ni la certificación asíncrona, que siguen como están; este
bloque es **complementario**, no los sustituye. No se tocó `clinical_core/` ni el lector.

**Estado.** Cerrada e incorporada al proceso.

### `TD-554` — `phase6_mechanisms/`: lactato, consciencia y colapso, ya ejecutables

**Qué se hizo.** El mandato del 2026-12-28 pidió pasar de medir a **implementar**. `phase6_mechanisms/` es ese carril:
código que corre, apagado por omisión, **sin editar `clinical_core/`** (comprobado por prueba en los tres módulos).
Un paquete y no módulos raíz, para no mover el censo sellado, igual que `phase5_families/`.

#### 1 · Lactato (`phase6_mechanisms/lactate.py`, 23 pruebas)

**El diseño cambió por una medición, antes de escribirlo.** El plan era derivar el exceso reversible de llegada del
déficit de oxígeno de la llegada; medido, ese déficit vale **0,0000 en ocho de diez** casos migrados, así que el
mecanismo habría puesto el exceso en cero para casi todos. Se descartó.

Lo que la misma medición mostró es el defecto real: **ocho de diez familias ya declaran `exceso = lactato − 1,00`**
—la misma basal común, caso por caso— y **los dos de la hemorragia digestiva declaran 0,00**. El ajuste por familia
estaba **en GI**, no fuera. El candidato no añade una convención: **quita la excepción**.

    exceso_de_llegada = max(0, lactato_de_llegada − basal_comun)

Una sola constante común, provisional, con tres testigos; la evolución la integra el **núcleo certificado tal cual**.
Cursos comparados en `gi_bleed_57m`, 240 min:

| escenario | HOY (apagado) | `CONVENTION` (1,00) | `GI_REGION_LOW` (2,80) |
|---|---|---|---|
| sin tratamiento | 4,40 → **6,14** | 4,40 → **2,80** | 4,40 → **4,56** |
| cristaloide 2000 mL | 4,40 → 5,43 | 4,40 → 2,09 | 4,40 → 3,86 |
| sangre 2 U precoz | 4,40 → **4,40** | 4,40 → **1,06** | 4,40 → **2,83** |
| sangre 4 U tardía | 4,40 → 4,44 | 4,40 → 1,10 | 4,40 → 2,87 |
| cristaloide + sangre | 4,40 → **4,40** | 4,40 → 1,06 | 4,40 → 2,83 |

**Hoy, una reanimación completa termina exactamente en la cifra de llegada** —4,40— y 4 unidades tardías terminan
**más alto** (4,44). El lactato no lleva información. Con el testigo de la región de GI, sube sin tratar y **baja al
transfundir**, que es lo que se buscaba.

**La tensión que el candidato destapa, y no resuelve por decreto.** Con la basal 1,00 que las otras ocho implican, el
lactato de una hemorragia **no controlada baja solo**, lo que clínicamente no corresponde. Para que suba sin tratar y
baje al transfundir, la basal de GI tendría que estar en **[2,80; 4,00]**, incompatible con el 1,00 de las demás.
**Las dos restricciones no se satisfacen con una sola basal común.** El hallazgo es que el problema no está en la
basal, sino en que el lactato de llegada de GI (4,40) es incompatible con su propia fisiología bajo el mecanismo
común: o la cifra de llegada es alta, o la producción y el aclaramiento de esa familia no son los comunes.

**Limitación medida y declarada:** el candidato distingue **si** se trató, no **cuánto** ni **cuándo** — 1 U precoz,
2 U precoces y 4 U tardías terminan dentro de **0,06 mmol/L**.

#### 2 · Consciencia (`phase6_mechanisms/consciousness.py`)

**Las dos piezas ya estaban declaradas en el núcleo, en estados distintos**, y eso cambió el diseño: `hypoglycaemia`
es una de las **seis señales agudas** con su tubería completa y el mapeo `UNSET` —el sustrato no necesita canal, sino
que se **declare** su mapeo, que es un valor de perfil—; `pharmacologic_cns_depression` está en `FUTURE_MODIFIERS`,
declarado y **no** implementado, y ése sí recibe escritor en esta capa.

**La doble contabilización, resuelta donde el núcleo ya la había resuelto y donde no.** El núcleo compone con el
**máximo** y lo justifica: «never a sum: correlated insults of one shock are not independent additive injuries». Eso
es correcto para los insultos de un mismo shock y **se conserva intacto**. Pero el fármaco y el sustrato **no son del
shock**: un opioide deprime con la presión perfecta. Bajo un máximo puro, un paciente opioide **y** en shock mostraría
sólo el mayor — el defecto espejo de contar dos veces. El candidato compone las causas **independientes** con
`1 − Π(1−b)`: acotada en [0, 1], se reduce a la otra cuando una vale 0, y **no suma el mismo déficit** porque lo que
lee cada canal es **disjunto**, comprobado por prueba y no declarado.

**La reversibilidad viene de la primitiva ya certificada**, `encephalopathy.burden_after`, no de una regla nueva.
Medido: con el efecto opioide pleno 40 min y naloxona después, la carga va de **0,993** a **0,262** (20 min), **0,069**
(40 min) y **0,005** (80 min); **sin** naloxona se queda en 1,000 y no revierte nunca. La naloxona no «cura» nada:
deja de haber fármaco. La **lesión estructural** queda en `N`, estática y **fuera** de toda composición reversible,
que es la única de las cinco donde el estatismo corresponde. La lectura devuelve **de qué** está hecha la alteración,
que es la diferencia entre «obnubilado» y «obnubilado por el opioide».

#### 3 · Colapso (`phase6_mechanisms/collapse.py`)

La **regla certificada se conserva**, marcada, y una prueba comprueba que sigue dando lo mismo que
`collapse_signal` del núcleo sobre los mismos pares: comparar no es sustituir. Las cuatro reglas separan el caso que
`TD-551` señaló —entrega en fallo completo con perfusión intacta: mínimo **0,000**, máximo **1,000**—.

**La transición terminal explícita** resuelve la contradicción del minuto 349 sin inventar un umbral. El estado
imposible es *pulso y presión con gasto nulo*, y la resolución coherente no es elegir un corte: es **nombrar lo que
eso ya es**, una actividad eléctrica sin pulso, que el vocabulario del núcleo ya tiene. Apagada no devuelve nunca una
transición; encendida dispara **sólo** en esa condición exacta (con gasto, no; sin pulso, tampoco), hay **un solo**
destino declarado, y el ritmo resultante lo construye el **tipo del núcleo** con sus propias invariantes, de modo que
un estado incoherente lo rechazaría `RhythmState` y no una comprobación de esta capa.

**Lo que no se hizo.** Nada encendido, ninguna magnitud elegida, ninguna autoridad ampliada, `clinical_core/` sin
editar, ningún registro sellado tocado, ninguna pantalla lee nada de aquí y ninguna persona docente ha revisado
ninguna trayectoria. La calibración, la selección y la validación clínica van agrupadas aparte.

**Estado.** Implementado, apagado por omisión, con invariancia y sensibilidad probadas.

### `TD-555` — La bradicardia: potasio, conducción, transición de ritmo y la reserva integrada

**Qué se hizo.** `phase6_mechanisms/bradycardia.py` (33 pruebas) implementa como **mecanismos comunes** las dos piezas
que `TD-552` midió como ausentes. Nada del módulo sabe qué familia lo usa, comprobado por prueba sobre su propio
código: el mandato prohíbe motores independientes por enfermedad.

**La cadena, y por qué no es más corta.**

    potasio ─┐
             ├─→ conducción ─→ ritmo ─→ frecuencia ─→ (el núcleo hace el resto)
    fármaco ─┘

El potasio y el betabloqueo **no** actúan sobre la frecuencia: actúan sobre la **conducción**, y es el estado de
conducción el que determina qué ritmo es posible y qué frecuencia se sostiene. Una hiperkalemia que bajara la
frecuencia «directamente» no podría explicar por qué un marcapasos corrige un bloqueo completo y el calcio no, ni por
qué un bloqueo completo no responde a la atropina. Medido con el testigo central y frecuencia sinusal 75:

| K (mmol/L) | deterioro | estado | frecuencia |
|---|---|---|---|
| 4,0 | 0,000 | `intact` | 75,0 |
| 6,0 | 0,200 | `intact` | 75,0 |
| 7,0 | 0,600 | `high_grade` | 37,5 |
| 8,0 | 1,000 | `complete_block` | 38,0 (escape) |

**El potasio tiene dos lados.** Un mecanismo de un solo lado habría sido más simple y habría estado mal: la
hipokalemia **no** enlentece la conducción, aumenta la excitabilidad. Son dos señales con un rango normal entre ellas,
y sólo la de arriba alimenta la conducción — medido, a K 2,0 el lado alto vale 0 y el deterioro es 0.

**El fármaco entra por la misma puerta y no se cuenta dos veces.** Con el potasio normal, un betabloqueo de 0,8 lleva
la conducción a alto grado por sí solo. Las dos causas se componen con la **misma** función de causas independientes
del módulo de consciencia, no una segunda: medido, una sola causa saturada basta para el bloqueo y añadir la otra no
lo supera.

**La reserva cronotrópica se integra, no se duplica.** `available_reserve_bpm` **llama** a
`chronotropic_reserve.reserve_bpm` de la Enmienda 4 —incluida su precedencia, la reserva declarada por el caso sobre
el techo de la familia— y añade la pieza que faltaba: si el paciente **puede usarla**. Medido con base 75 y techo 160:
intacta **85,0 bpm**, bajo betabloqueo 0,8 **17,0**, en bloqueo completo **0,0** por grande que sea la reserva
declarada. Ésa es la diferencia entre no subir la frecuencia por no tener reserva y no subirla por no poder usarla, que
es exactamente lo que el mandato pedía representar.

**El escape no es una fracción.** En el bloqueo completo la frecuencia es el escape en bpm absolutos y **no escala**
con la sinusal del paciente —comprobado a 50, 75 y 130—: tratarlo como fracción habría dado un bloqueo completo más
rápido en un paciente taquicárdico.

**Propiedad medida y declarada, no callada:** con sinusal 75 y el testigo central, el alto grado sostiene **37,5** y el
escape **38,0**, así que la frecuencia **no es monótona en el estado**. Es defendible —un bloqueo de alto grado con
conducción lenta puede ir por debajo de un escape de la unión— y a sinusal 110 el orden se invierte, que es lo que lo
hace una propiedad y no un defecto. Queda abierta a lectura clínica; el módulo **no** promete esa monotonía.

**La transición es reversible por construcción.** La vuelta sale de la **misma** función, sin un camino de retorno
aparte que pudiera no ser simétrico. Medido sobre una hiperkalemia progresiva que se corrige: **dos** transiciones
—a `complete_av_block` y de vuelta a `sinus`—, la frecuencia cae por debajo de 50 y vuelve a 75. Apagado, el curso es
idéntico al de hoy: un solo estado, una sola frecuencia, cero transiciones.

**El marcapasos no lo pone la conducción.** `paced` está en el vocabulario del núcleo y **no** en el mapa de estados:
lo pone una intervención. Confundirlos habría hecho que un bloqueo se «marcapase» solo.

**Sensibilidad.** Los tres testigos llegan al bloqueo en momentos distintos de una misma rampa de potasio y el
**orden** entre ellos se conserva.

**Lo que no se hizo.** Nada encendido, ninguna magnitud elegida (nueve constantes provisionales en tres testigos),
`clinical_core/` sin editar, ninguna autoridad ampliada, ninguna familia nueva en la sombra, ninguna pantalla lo lee y
ninguna persona docente ha revisado nada. La atropina, el calcio, el marcapasos transcutáneo y el isoproterenol **no**
están implementados: la cadena los admitiría como escritores, y declararlos es decisión clínica.

**Estado.** Implementado, apagado por omisión, con invariancia y sensibilidad probadas.

### `TD-558` — Trauma y cólico renal: el déficit declarado que nadie leía, y lo que el cólico no necesita

**Qué se hizo (2026-12-28).** El punto 5 del mandato pide avanzar con trauma y cólico renal. Se midió primero, y las
dos familias resultaron necesitar cosas distintas: sólo una admite código hoy. Expediente:
`docs/PHASE6_TRAUMA_RENAL_COLIC.md`.

**1 · El hallazgo que abrió el trabajo.** El núcleo tiene desde `P2F-1` la casilla del déficit de volumen de llegada
(`Anchors.reference_preload_fraction`) y su propia documentación dice, literalmente, que **ningún mecanismo la lee
todavía**. `TD-176` había medido que los dos casos de hemorragia digestiva **no declaran** severidad de llegada, así
que los mecanismos se quedaban sin entrada. **Trauma es la excepción medida**: sus dos casos declaran el déficit con
número —0,14 el muslo, 0,16 el hemotórax—, en el propio caso.

**2 · El lector candidato** (`phase6_mechanisms/haemorrhage.py`, interruptor `haemorrhage_declared_deficit`, apagado
por omisión). No inventa fisiología: `reference_preload_fraction()` es la **inversa exacta** de la cuenta que el
núcleo ya hace (`derived.arrival_volume_deficit`), despejada sobre **su** curva de precarga. Medido: la ida y vuelta
devuelve el número del caso con `rel=1e-9`, el euvolémico queda siempre **por encima** de la llegada, apagado devuelve
**el mismo objeto** y encendido no cambia nada más de las anclas. Un caso que no declara el déficit **no recibe uno
inventado**: `None` es `None` y el curso falla cerrado.

**3 · El único parámetro de esta capa**, `ML_EQ_PER_ML_LOST` (el cambio entre mL de sangre perdida y mL-equivalentes
de precarga), vale 1 **provisionalmente y no está elegido**. `sensitivity()` lo mide con 0,7, 1,0 y 1,3: **no cambia
el signo de ninguna respuesta clínica**. Todo lo demás se **lee** del motor heredado con su procedencia escrita, y el
techo de la pérdida se **deriva** del diccionario del motor en vez de copiarse, para que no pueda desviarse.

**4 · Un defecto que el candidato halló en sí mismo.** Sin frontera, el déficit sin tratar llegaba a **1,88**: 9 400 mL
perdidos de un volumen de 5 000, un estado fisiológicamente contradictorio. Se reparó con la misma regla que la
transición terminal del colapso: una **frontera explícita** que detiene la serie en el primer minuto que alcanza la
fracción de arresto del motor y la **nombra** (`arrest_at`). Medido sobre ocho combinaciones.

**5 · Lo que cambia el desenlace, medido y no declarado.** En la hemorragia externa, **sólo el control de la fuente**
evita el arresto: sin tratar arresta en el minuto 13, la sangre sola compra 4 minutos (17), el cristaloide 2 (15) y el
ácido tranexámico 1 (14); el control al minuto 5 no arresta, y con dos unidades termina **por debajo** del déficit de
llegada. El punto docente que el propio caso escribe —«cada minuto gastado en otra cosa se mide en sangre»— **sale de
los números**, no de una regla escrita para producirlo.

**Hallazgo material 1, abierto a decisión docente.** En el hemotórax, con el residual de 0,55 que el motor declara
(«un drenaje vacía el tórax; no cierra el vaso»), **ningún manejo de la hora evita el arresto**: sin tratar 25,
control 41, control con sangre 57. O es correcto —el caso dice que termina en un quirófano— o la magnitud necesita
revisión. `test_d2` lo deja medido; no lo arregla. Es, además, una **lección clínica distinta desde el mismo
mecanismo**: en una familia el control resuelve, en la otra sólo compra tiempo.

**6 · Cólico renal: lo que falta no es fisiología.** El cólico no complicado **no se deteriora, y es a propósito**: su
rama del motor no tiene paso. La pielonefritis obstructiva es una **sepsis con fuente**, y la vía febril/distributiva
**ya está migrada** (`pneumonia` registrada). El caso declara dos cosas y nada más: el lado y que está infectada.

**Hallazgo material 2, la misma forma que `TD-352`.** En la hora modelada el antibiótico **no hace nada**: el motor lo
hace empezar **a los 60 minutos** de darlo, y un encuentro de 60 minutos no alcanza ese umbral **ni dándolo en el
minuto 0**; y aun en su máximo —la exposición está topada en 1— el efecto es 0,0022 contra un empeoramiento de 0,0032,
de modo que **frena el curso y no lo da vuelta**. Lo que esta familia necesita es un **desenlace del control de la
fuente que el motor nunca produce** («a referral is recorded, never its result»). Por eso el cólico renal **no abre
una familia nueva** y **no recibe código hoy**: recibe una decisión clínica planteada con sus números.

**Lo que esto NO es.** Ninguna magnitud elegida ni calibrada; ningún adaptador registrado (`trauma` y `renal_colic`
siguen fuera de `ADAPTERS` y de `PHASE5_REGISTERED_FAMILIES`); ninguna pantalla lo lee (`app.py` no importa
`phase6_mechanisms`, medido por AST); `clinical_core/`, el lector, las concesiones y las instantáneas sin tocar. **La
fórmula heredada no es la referencia fisiológica**: es el contraste, y el candidato **no se calibró** para
reproducirla. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y el piloto sigue pospuesto.

**Decisiones pendientes.** (a) El residual torácico de 0,55. (b) El cambio de unidades `ML_EQ_PER_ML_LOST`. (c) Si el
lector del déficit declarado se enciende, y si entonces GI recibe también una severidad de llegada declarada. (d) El
desenlace del control de la fuente del cólico renal infectado. (e) El retraso de 60 minutos del antibiótico frente a
un encuentro de 60 minutos.

### `TD-557` — Los bloques obligatorios los exige el proceso, no un párrafo de la skill

**El defecto.** `TD-553` dejó los tres bloques obligatorios declarados en la §5bis de `verificar-y-entregar` y medidos
por un selector (`test_verification_blocks_analysis`), pero **nada los exigía**: eran una instrucción escrita, que se
puede leer o no leer, y el verificador real —`suite_particionada.py`— no sabía de su existencia. El mandato del
2026-12-28 lo nombró directamente: «deben quedar exigidos y comprobados por el proceso de verificación
correspondiente».

**La reparación (2026-12-28).** El verificador lo hace él mismo, en cuatro pasos:

1. lee las rutas del candidato de `git status --short`, contando **las dos** rutas de un renombrado;
2. le pregunta al selector del repositorio qué bloques exige ese candidato;
3. **corre `run_regressions.py` él mismo** —el bloque que la §5bis declara «siempre, sin excepción»—;
4. comprueba qué bloque exigido cubrió de verdad la corrida: escribe `bloques_obligatorios` en el `resumen.json`,
   imprime `INCOMPLETO` nombrando los que faltan, y **sale distinto de cero**.

**Falla cerrado dos veces.** El selector ya exigía los tres ante una ruta que no sabe clasificar; ahora, además, si el
selector **no se puede importar**, el verificador exige los tres igual en vez de dejar pasar la corrida. Medido en
`test_verification_blocks.py` §G (5 pruebas): que el proceso calcula los bloques y no los lee de un texto, que los
tres nombres son **los mismos** que los del selector y no una copia que pueda desviarse, que faltar un bloque cambia
el **resultado** y no sólo una línea del informe, que unas regresiones con código distinto de cero **no** cubren su
bloque, y que `--omitir-regresiones` deja marca visible en vez de aprobar sin ellas.

**Lo que esto NO es.** No sustituye el juicio de la §6 sobre clasificar cada fallo con evidencia, ni convierte un
verde en una validación clínica. El verificador sigue sin correr el nivel 2 fisiológico, que es de CI.

### `TD-556` — La reconstrucción de las familias de la Fase 5, las casillas de encuadre y `R1-06`

**Qué se hizo (2026-12-28).** Tres cosas del punto 5 y del punto 6 del mandato, y cuatro reparaciones de guardas que
llevaban rojas sin que nadie lo hubiera medido.

**1 · Reconstrucción y serialización de las tres familias, sin arquitectura paralela.** El núcleo ya publicaba su
punto de extensión —`clinical_core.integration.register`, el decorador público, con el precedente sancionado de
`runtime_tone_support.NorepinephrineRateHistory`, que lo usa desde el 2026-11-18 desde la capa de la Fase 3—. Las
ocho clases de contribuyente de `phase5_families/` declaraban su `type_name` y **nunca llamaban al decorador**, de
modo que `from_spec` no sabía reconstruirlas. La reparación es **una línea por clase**: ningún deserializador
paralelo, ningún registro propio, `clinical_core/` sin tocar. `phase5_families/reconstruction.py` sólo declara los
ocho tipos, los inscribe de forma idempotente y rinde cuentas (`reconstruction_report()`: 8 inscritos, 0 faltan, 0
sobran). Medido: ida y vuelta de los ocho tipos, estable en dos vueltas, `None` preservado, y una trayectoria
reconstruida **idéntica estado por estado** a 60 minutos en `hypoglycemia`. Registrar **no concede autoridad**: los
adaptadores siguen sin `live`, la materialización sigue perezosa y `app.py` no importa ni `runtime_shadow_families`
ni `phase5_families` (medido por AST).

**2 · Las dos casillas de encuadre** (`framing_capture/`, versión `FC-1`, compuerta `MRS_FRAMING_CAPTURE` apagada por
omisión y con la **misma** semántica de la compuerta ya aprobada de la captura retrospectiva). No son un
cuestionario: cada casilla se ofrece **sólo** donde el encuentro entregó de verdad el elemento —la impresión de
entrega o el contexto de un caso reciente—, y pregunta por **la conducta del residente**, no por el material que
recibió. Medido: `acs_54m_inferior` ofrece la casilla y `acs_66f_nonst` no; en el banco son **6 de 31** los casos que
traen impresión de entrega. Con la compuerta cerrada no se ofrece ni se escribe nada; no sobrescribe lo escrito; y el
texto del material **nunca** aparece bajo la conducta. Cierra la mitad de `R1-07·b1` y la de `R2-03·b2` que el
simulador sí podía producir; la otra mitad sigue siendo hueco de mecanismo.

**3 · `R1-06`, con una vinculación específica y defendible.** El hallazgo que acotó el trabajo: **las preguntas del
catálogo no son las que la revisión pregunta**. De las cuatro respuestas de la revisión posterior, sólo
`priority_trigger` —«qué hallazgo o umbral debería influir en tu próxima prioridad»— pide lo que `R1-06·b2` describe,
así que **`R1-06·b2` recibe esa única vinculación y `R1-06·b1` no recibe ninguna**, con la razón escrita. La
evidencia de reflexión se cuenta **aparte** (`reflection_evidence`): el estado no cambia —los dos siguen
`NOT_ASSESSABLE_IN_THIS_ENCOUNTER`—, el conteo de `OBSERVED` no sube y la reflexión no se mezcla con la conducta. Es
lo que el mandato pedía: «no confundas contexto, conducta, reflexión y evidencia de comprensión».

**4 · Cuatro guardas rojas, clasificadas con evidencia y reparadas.**

| guarda | desde | causa | qué se hizo |
|---|---|---|---|
| `test_phase3_competency_cases.py::test_k6` | un cambio anterior del registro | en el encuentro **sin razonamiento registrado**, `R2-04·b3` pasó a `OBSERVED` | cifras repuntadas de 14 · 1 · 3 · 3 a **15 · 1 · 3 · 2** y `test_k6c` **nueva**, que mide el defecto en vez de taparlo |
| `test_phase3_competency_cases.py::test_k13` | lo mismo | el documento citaba la cifra vieja | documento y fila del Decision File repuntados, con la razón |
| `test_case_pipeline_integrity.py::test_q1` | `TD-529` | `SAMPLE-HM1` dejó de existir al devolver la declaración superada a sus seis competencias candidatas | usa `IM-CANDIDATE-1`, un código **real**, de modo que la negativa venga de `document_state` |
| `test_case_specification_coverage.py::test_v6` | `TD-529` | lo mismo, más 1 × 12 combinaciones donde hoy son 6 × 12 | 72 combinaciones y un código real; lo que protege no cambia |
| `test_curricular_capabilities.py` (6 pruebas) | `TD-497` (2026-12-27) | el retiro de las dos entradas de léxico de `R1-06` | repuntadas a 29 ligados de 33, 4 huecos (2 de mecanismo + 2 de vocabulario), y `test_a4` **nueva** |

**Hallazgo material 1, abierto a decisión docente.** En un encuentro que **no registró razonamiento ninguno**,
`R2-04·b3` se lee `OBSERVED` porque lee `priority` y `action.orders`, que existen aunque el residente no haya
expresado nada. Es **exactamente** la degeneración que `TD-250` midió el 2026-12-22 —«tres comportamientos quedan
observados por `action.orders` con nada expresado»— y cuya regla conjuntiva quedó **medida y no adoptada**. Adoptarla
aquí sería elegirla en silencio, así que `test_k6c` la deja medida y visible.

**Hallazgo material 2, la contradicción de `TD-531` está viva en código.** Dos módulos dicen lo contrario del mismo
comportamiento: `curricular_gap_kind` clasifica los dos de `R1-06` como **hueco de vocabulario** —dice que el
registro **sí** tiene campo para ellos, porque sus frases casan con `reassessment.resident`— y
`curricular_behaviors.DECLARED_GAPS` los clasifica como `GAP_REFLECTION` y dice con todas las letras que ligarlos a
esa reevaluación sería la lectura gruesa que esa capa existe para reemplazar. Las dos no pueden ser ciertas.
`test_a4` fija las dos lecturas y falla el día que alguien cambie una sin la otra. **`CLAUDE.md` manda señalar la
contradicción y pedir decisión**: aquí queda señalada.

**Lo que esto NO es.** Ninguna casilla está cableada a la pantalla del encuentro (la compuerta está apagada y
`app.py` no importa `framing_capture`); ningún marco curricular está aprobado; ninguna lectura curricular llega a una
pantalla; registrar los ocho tipos **no** da autoridad a ninguna familia de la Fase 5; `clinical_core/`, el lector,
las concesiones, las instantáneas, `validation/` y los baselines no se tocaron; `COMMON_CORE_RUNTIME_AUTHORITY`
sigue en `False`; el piloto con residentes sigue pospuesto.

**Decisiones pendientes.** (a) La regla conjuntiva de `TD-250` —si un comportamiento puede quedar observado sólo por
las órdenes—. (b) La contradicción de `TD-531` entre los dos clasificadores de hueco. (c) Si las dos casillas de
encuadre se ofrecen de verdad en el encuentro, y con qué texto aprobado. (d) Si `R1-06·b1` merece una pregunta
nueva o se queda sin vinculación.

### `TD-522` · `CT-3`: el segundo hueco del encuadre también era recuperable, y su razón declarada era falsa

**Qué se hizo.** La frase de turno simulado que `R2-03` antepone a la presentación llega ahora al registro con
procedencia `AUTHORED`, recuperada del catálogo por el `challenge_id` que el intento **ya guarda**
(`challenge_id` → `bias_id` → texto de cebado), y la pantalla la muestra al lado del traspaso. **Sin retener nada.**

**Lo que se corrigió.** `R2-03·b2` declaraba que el contexto «se indexa por sesgo cognitivo» y que leerlo después
«exigiría que el encuentro **RETUVIERA** algo». Medido, falso: el sesgo lo declara el **desafío**, que es justo lo que
el intento guarda. Es la **misma forma** que el traspaso, no un hueco distinto, y es el **segundo** motivo declarado que
se cae al medirlo. Catálogo medido: `BIAS_CONTEXTS` tiene **1** entrada, **1** desafío tiene texto de cebado —`R2-03`,
el del propio comportamiento— y **7** tienen sesgo sin texto.

**Lo que NO cerró.** La mitad de conducta: la ruta es **contexto** y el comportamiento pregunta si el residente lo
sopesó. `R2-03·b2` queda `bound: False`, `reads: []`, `context: ['context.recent_cases']`. Las palabras del léxico son
las del propio currículo (`ELEMENT_WORDS`), y alcanzan **exactamente un** comportamiento: con palabras sueltas
(«recent», «shift») habría ligado medio currículo, porque `_match` casa por **cualquiera** de las palabras.

**Versionado.** Versión nueva y registro **sucesor**, nunca una corrección: las siete representaciones anteriores siguen
byte por byte diciendo la versión con la que nacieron (seis `CT-1`, una `CT-2`); índice 153 → **154**, `index_problems()
== []`.

**Dónde.** `docs/PHASE3_TRACE_FRAMING_VERSION_CT3.md`. **Abierto a decisión docente**: las dos mitades de conducta, que
ahora cuestan lo mismo y son un campo cada una.

### `TD-523` · `classify` leía el contexto como un vínculo, y habría borrado del censo los dos huecos reales

**Defecto, reparado.** `curricular_gap_kind.classify` usaba `cb.match()` crudo, así que trataba **toda** ruta casada
como un vínculo, incluidas las de **contexto**. Desde `CT-2` el registro lleva material que el encuentro entrega, y ese
material no es evidencia de conducta: `bindings_of` ya lo separa (`reads` contra `context`, y `bound` mira sólo
`reads`), y `classify` no. La consecuencia era que un comportamiento cuya única coincidencia es una ruta de contexto
dejaba de poder clasificarse como hueco — es decir, `CT-2` y `CT-3` habrían hecho **desaparecer del censo** los dos
huecos reales del simulador, que es lo contrario de lo que buscaban.

**Reparado** leyendo lo mismo que `bindings_of`: el contexto no liga. **Evidencia de que la reparación es exacta:** el
censo vuelve a dar **4 / 2 / 2**, los mismos números que el árbol anterior a `CT-2`, y los dos huecos de mecanismo
vuelven a ser `handover` y `recent-case`.

### `TD-524` · Dieciséis pruebas curriculares rojas que son anteriores al trabajo del encuadre

**Medido, no supuesto.** Al correr los 27 archivos de registro y currículo con `python3.11` aparecen **16** fallas que
**ya estaban rojas en el árbol anterior a `CT-2`** (`7fa46d0`): se comparó la lista completa de fallas de ese árbol con
la de hoy y las nuevas son **cero**; de paso, tres de las previas quedaron verdes
(`test_curricular_circuit.py::test_a4`, `test_curricular_gap_closure.py::test_h2` y
`test_curricular_gap_kind.py::test_a1`).

**Dónde están.** `test_curricular_capabilities.py` (6), `test_curricular_case_draft.py` (4),
`test_curricular_circuit.py` (3), `test_curricular_intake.py` (3).

**Una pista concreta.** Dos comportamientos siguen siendo huecos de vocabulario —«Distinguishes an immediate response
from resolution…» y «Checks remaining abnormalities and states what could recur.»— cuando el registro da por aplicada
su palabra de léxico el 2026-12-20. Varias de las 16 pinan «33 de 33 vinculados» y «sólo dos huecos», que es justo lo
que ese censo contradice.

**Resuelta en parte el mismo día.** De las 16, **10 se repararon** (`TD-526` a `TD-530`) y **0 fallas nuevas**
aparecieron; las **6 que quedan** son todas del mismo archivo y de la misma causa: una **contradicción entre dos
fuentes**, abierta a decisión docente en `TD-531`. Las dos de `test_phase3_competency_cases.py` que la lectura de hoy
también encontró ya estaban rojas en la misma cabeza y siguen abiertas.

### `TD-525` · Tres entradas de léxico aprobadas que la integración dejó fuera

**Medido.** El 2026-12-20, el ciclo «Línea 3: huecos de vocabulario resueltos» (`a6511f2`) dejó el léxico en **12**
entradas; la integración posterior lo dejó en **11**, y hoy se halló que **tres** entradas de aquel ciclo no están en el
árbol. Se restauró **una**, verbatim: la de las alternativas consecuentes. Medido, no cambia ningún comportamiento de
Urgencia —su efecto es sobre el comportamiento candidato de Interna y sobre el censo de capacidades— y **ninguna fuente
la contradice**. Las otras dos **no se restauraron**, y por qué está en `TD-531`.

### `TD-526` · El registro curricular perdió su puerta de entrada: una especialidad nueva no podía entrar por su archivo

**Defecto, reparado.** La reescritura de `curricular_registry.py` del 2026-12-22 lo llevó de 273 a 496 líneas y en el
camino perdió `IN_CODE`, `intake()` y la lectura del directorio de entrada dentro de `programs()`. `curricular_intake.py`
siguió existiendo, con su compuerta y sus pruebas, pero **nada lo leía**: agregar una especialidad por su archivo —que es
lo único que debería costar— no funcionaba, y una entrada podía declarar un programa que el módulo declara en código sin
que nada la marcara como ignorada. Restaurado con el conjunto **al día**: `IN_CODE` nombra los cuatro identificadores que
el módulo declara, el combinado superado incluido, para que una entrada no pueda resucitarlo.

### `TD-527` · La puerta del camino de casos leía el estado del documento donde ya no vive

**Defecto, reparado.** `curricular_case_draft.specification_into_the_pipeline` leía `document_state` en la **raíz** de la
especificación, y la separación del 2026-12-22 lo puso **dentro** del bloque `document`, para que un marco copiado no
llegue sin su estado. Consecuencia medida: **ninguna** especificación podía entrar al camino, ni siquiera la de Urgencia
con su documento verificado. Se lee donde el estado vive, mirando primero el bloque y luego la raíz, de modo que una
especificación que lo traiga suelto siga fallando cerrado.

### `TD-528` · El circuito caminaba una declaración que ya no se sirve

**Defecto, reparado.** `curricular_circuit.both_specialties` nombraba la declaración **combinada** de Interna y Hospital
Medicine, que la separación del 2026-12-22 dejó superada y fuera de `programs()`: la función reventaba con `KeyError` y
**ninguna** especialidad recorría el circuito. Ahora sigue al registro en vez de nombrar un identificador
(`every_specialty`, con el nombre anterior conservado como alias), así que agregar una especialidad no cuesta tocarla.

### `TD-529` · La declaración superada se leía como algo que nunca fue

**Defecto, reparado.** `internal_hospital_medicine()` se construía desde `_HM_SAMPLE`, la muestra de **una** competencia
de Hospital Medicine, de modo que la declaración superada se leía con una competencia ajena en lugar de las **seis**
candidatas que llevaba. La decisión del 2026-12-22 dice que queda **legible**, y legible quiere decir *como era*.
Reconstruida desde `curricular_internal_medicine.framework()`, con sus códigos `IM-CANDIDATE-n`. Sigue sin poder decidir
nada: provisional, sin leer evidencia y fuera de `programs()`.

### `TD-530` · El marco de Interna contaba el contexto como conducta, igual que `classify`

**Defecto, reparado.** `curricular_internal_medicine.framework()` calculaba `bound` con `cb.match()` crudo, así que
contaba como ligada **toda** ruta casada, contexto incluido —el mismo defecto que `curricular_gap_kind.classify` tenía—.
Consecuencia medida: el marco pasó a decir **11 de 11 ligados** justo cuando `CT-2` y `CT-3` trajeron el encuadre al
registro, y los dos que desaparecían eran precisamente los dos huecos reales. Reparado leyendo lo mismo que
`bindings_of`: el contexto se reporta aparte (`context_only`) y no liga. Medido hoy: **7 de 11**.

### `TD-531` · Contradicción abierta: ¿los dos comportamientos de `R1-06` ligan a la reevaluación, o siguen siendo huecos de reflexión?

**Dos fuentes del propio repositorio se contradicen, y no se elige aquí.**

- **2026-12-20** (`a6511f2`, «huecos de vocabulario resueltos»): dos entradas de léxico ligan
  «Distinguishes an immediate response from resolution of the patient's…» a `reassessment.resident` y
  «Checks remaining abnormalities and states what could recur.» a `reassessment.resident` y `reassessment.timing`.
  Seis pruebas de `test_curricular_capabilities.py` afirman ese estado, con los números en sus propios nombres:
  «quedan treinta y uno de treinta y tres ligados y sólo dos huecos», «ninguno de vocabulario».
- **2026-12-21** (`cb76a47`): `DECLARED_GAPS` declara esos mismos dos comportamientos como huecos de clase
  `ITS_EVIDENCE_WOULD_BE_IN_THE_POST_ENCOUNTER_REFLECTION`, y el motivo de `R1-06·b2` dice **exactamente** que esa
  ligadura no debe hacerse: «Binding it to the reassessment the resident already names would make it indistinguishable
  from R1-06's third behavior, which is the coarse reading this layer exists to replace.» Cuatro pruebas
  (`test_curricular_registry.py`, `test_curricular_gap_closure.py`, `test_curricular_behaviors.py`,
  `test_curricular_internal_medicine.py`) afirman **29 ligados y 4 huecos**.

**Medido, para que la decisión se tome sobre datos y no sobre recuerdos:** las dos entradas cambian **exactamente dos**
comportamientos de Urgencia, los dos de `R1-06`, y **ninguno** más; el censo de Urgencia es **29/4** sin ellas y
**31/2** con ellas; el marco candidato de Interna es **7 de 11** sin ellas y **9 de 11** con ellas.

**Estado del árbol:** rige la fuente **posterior** (`DECLARED_GAPS`, 2026-12-21), que es la que el código ya traía, así
que las dos entradas **no** se restauraron y las **seis** pruebas de `test_curricular_capabilities.py` quedan rojas,
señaladas, no adaptadas y no silenciadas. Adaptarlas sería elegir en silencio una de las dos fuentes.

**La decisión docente es una sola pregunta:** ¿la reevaluación que el residente ya nombra sirve de evidencia para
distinguir «respondió» de «se resolvió», o esa distinción sólo puede venir de una casilla propia del encuentro? Es la
misma familia de preguntas que las dos mitades de conducta del encuadre (`TD-517`), y conviene decidirlas juntas.

### `TD-532` · Tres familias tienen adaptador escrito y el registro no lo lleva; la tabla publicada dice que no lo tienen

**Medido, sólo lectura** (`test_unregistered_adapters_analysis.py`, 19 pruebas, nada registrado). Hay **cuatro**
adaptadores escritos fuera de `runtime_shadow_families`: `anaphylaxis/P5-1D`, `hypoglycemia/P5-1D`, `pneumonia/P5-1F`
y `pulmonary_edema/P5-1D`. Los **tres primeros** son de familias que `ADAPTERS` no lleva y que la tabla publicada
`docs/PHASE4_FAMILY_PRIORITIES.md` §1 marca «¿adaptador? **no**» — y los tres **cubren su familia entera**: ni un caso
del banco queda fuera.

**Qué cambiaría registrarlos, exactamente.** Sólo **dos** módulos leen `ADAPTERS` en todo el árbol, y ninguno de los
dos recorre el registro: `runtime_tone_support` cuenta quién declara el lector del soporte de tono, y **hoy no lo
declara nadie** —ni los 6 registrados ni los 4 escritos—, y `runtime_shadow_evidence` indexa `ADAPTERS["gi_bleed"]`
**por nombre**. **Ninguna pantalla** lee el registro. Y ninguno podría conceder autoridad: los cuatro declaran
`live = False`, los únicos vivos siguen siendo `gi_bleed` y `opioid`, y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en
`False`.

**El del edema pulmonar es distinto de los otros tres.** `ADAPTERS` se indexa por familia y el edema **ya tiene** uno
registrado, de otra clase y otra versión: registrar el escrito no lo añadiría, lo **sustituiría**, y el sustituto
certifica **un** caso donde el registrado abarca la familia. Son dos decisiones, no una.

**Mecanismo común:** la única vía que los cuatro comparten es el **oxígeno**; las demás son propias de cada familia y
llegan al núcleo por contribuyentes que ya existen. Para estas tres familias **no hay fisiología que escribir**.

**Abierto a decisión docente** (`docs/PHASE5_UNREGISTERED_ADAPTERS.md`): si el registro las lleva; qué hacer con el
segundo adaptador del edema; y qué debe decir la columna «¿adaptador?» de la tabla —hoy dice lo que el registro lleva
y se lee como lo que el árbol tiene escrito—. La cola real de familias **sin nada escrito** son **tres**: bradicardia,
cólico renal y trauma.

### `TD-533` · La consciencia que el núcleo reporta no es un mecanismo neurológico: son dos umbrales

**Medido, sólo lectura** (`test_cerebral_oxygenation_channels.py`, 17 pruebas, diez corridas × sesenta minutos). Con el
perfil comprometido el nivel de consciencia es **exactamente** `max(llegada, escalera de presión, escalera de
saturación)` —`((80, 1), (65, 2))` para la sistólica y `((87, 1), (80, 2))` para la saturación—, recomputado minuto a
minuto desde el propio perfil. El núcleo llama a esas escaleras **«duplicativas»** en su propio comentario.

**Son dos razones por las que el mecanismo está mudo, no una.** `TD-519` y `TD-520` midieron que con la Enmienda 2
declarada el opioide progresa por la carga **sistémica**. Lo que faltaba medir: el deterioro **primario** (`N`) vale
**0,00 en las diez corridas y en los sesenta minutos**, porque **ninguna familia migrada lo escribe**. Así que la
mitad primaria de la Enmienda 2 estaría muda **aunque la enmienda se declarara**. Es la misma forma que la ruta dura
del paro circulatorio (`TD-521`): un canal que existe, se lee y no tiene escritor. Con `N` en cero,
`primary_neurologic` se reduce al piso del nivel de llegada (0,00 · 0,25 · 0,50) y es estático en el encuentro.

**Cuál escalera mueve a cuál:** **una** por presión (`gi_bleed_57m`), **cinco** por saturación (edema pulmonar, que
sube **dos** peldaños; las dos embolias; y los dos opioides, cuyo peldaño queda **tapado** porque su llegada ya es 2 y
el nivel es un máximo), y **cuatro** sin movimiento alguno.

**`cerebral_glucose_gain`**, el único término del perfil que nombra lo cerebral, vale `None` en las diez: hoy no hay
**ninguna entrada cerebral propia**.

**Abierto a decisión clínica y docente** (`docs/PHASE5_CEREBRAL_OXYGENATION_CHANNELS.md`): si la consciencia debe venir
de un mecanismo o pueden quedarse los dos umbrales; si `N` debe tener escritor y cuál; y si debe existir una entrada
cerebral propia. Las tres son una sola pregunta: **qué significa aquí que un cerebro esté mal perfundido** — hoy el
código responde «que la presión bajó de 80 o la saturación de 87».

### `TD-534` · Quién podría escribir `N`, y dónde la entrada cerebral que sí existe se cruza con `TD-532`

**Leído, no supuesto** (`test_cerebral_oxygenation_channels.py` §7, seis pruebas). La pregunta de si algún
contribuyente *podría* escribir `N` no hizo falta medirla: **el núcleo ya la declara**, y lo declarado coincide con lo
medido en `TD-533`. `consciousness_audit.py` fija la regla verbatim —«only the arrival constructors (anchored_state,
N=0.0); no contributor, integrator step or case writes N»— y llama al canal «the unused placeholder: no writer, no
reader, no dynamics»; `integration.py` repite «guard only; no module writes N yet». De modo que la medición de
`TD-533` **no contradice al núcleo: lo confirma**, y lo que agrega es la consecuencia observable.

**El cruce con `TD-532`.** La Enmienda 5 **sí** abrió una entrada cerebral —`cerebral_substrate.py`, glucosa → carga
sistémica **reversible**—, pero **no apunta a `N`**: apunta a la carga sistémica. Y está plomada en **un solo** sitio,
`phase5_families/hypoglycaemia.py`, que es **uno de los cuatro adaptadores que el registro no lleva**. Ese módulo
además **se niega a elegir la magnitud** («Los valores los trae el llamador; este módulo no elige ninguno») y con los
tres campos `UNSET` —lo que declara todo adaptador registrado— el sustrato aporta `0,0`.

**Consecuencia para la decisión pendiente de `TD-532`:** registrar la hipoglucemia no sería sólo sumar una familia en
la sombra; sería **el único sitio del árbol donde una entrada cerebral está plomada**. Eso no la vuelve más urgente ni
menos: lo vuelve una decisión con más contenido del que la tabla de prioridades deja ver. Sigue sin registrarse.

### `TD-535` · Cuatro canales declarados sin escritor, y uno de los cuatro sí se escribe

**Medido, sólo lectura** (`test_unwritten_channels_census.py`, 15 pruebas). De los **doce** canales del núcleo,
**cuatro** llevan en su guarda la frase «no module writes … yet»: **C6 `G`** (intercambio gaseoso), **C7 `W`**
(ventilación relativa a la necesidad), **C9 `N`** (depresión del SNC) y **C12 `K`** (potasio); los cuatro
`PROVISIONAL` y «guard only». Un quinto, **C5 `L`** (agua pulmonar), lo escriben sólo la congestión y el aclaramiento
del núcleo, nunca una enfermedad. Así que lo de `TD-521` y `TD-533` **no eran dos casos: es un patrón declarado**.

**Hallazgo material: la nota de `G` está desactualizada.** Medido, **tres de las diez corridas escriben `G`** —el
edema pulmonar hasta 0,266 y las dos embolias hasta 0,75—, mientras su guarda sigue diciendo que nadie lo escribe. **No
se corrigió ni se puede desde aquí:** la nota vive en `clinical_core/integration.py`, que el digesto del núcleo
certificado cubre y que ningún paquete de la Fase 3 edita; corregir un comentario exigiría una enmienda y su
certificación. El arnés comprueba que `clinical_core/` quedó intacto.

**Refina `TD-533`, no sólo lo amplía.** Las tres corridas que escriben `G` son exactamente tres de las cinco que la
escalera de saturación mueve: ahí **sí hay mecanismo** detrás del umbral, y lo que falta es que ese mecanismo llegue a
la consciencia por otra vía. Los dos opioides suben por saturación **sin** escribir `G`: ahí el umbral está solo. De
modo que la pregunta se parte en dos —(1) donde hay mecanismo, ¿debe la consciencia leerlo en vez del umbral?; (2)
donde no lo hay, ¿debe alguien escribirlo y con qué entrada?— y conviene decidirlas por separado.

**Abierto a decisión clínica y docente** (`docs/PHASE5_UNWRITTEN_CHANNELS.md`): cuáles de los tres canales
efectivamente vacíos deben tener escritor; qué hacer con la nota de `G`; y si la consciencia debe leer `G` donde `G`
existe.

### `TD-536` · Una cifra del censo curricular que dos entradas deliberadas movieron y nadie repuntó

**Hallada barriendo la cadena curricular completa** —los archivos que el nivel 2 **no** cubre, porque ningún patrón
curricular está en `NIVEL2_FIJO`—. `test_curriculum_specialty_separation.py` afirmaba que el léxico compartido vincula
**11** de los 39 campos del Management Trace; medido, son **13**.

**Clasificada con evidencia:** falla **idéntica** en `895c124`, exportado con `git archive` y corrido aparte. Es
**previa**, no una regresión de este ciclo.

**La causa, medida.** Las dos entradas que faltaban en la cuenta son `context.handover.interpretation` (añadida por
CT-2) y `context.recent_cases` (añadida por CT-3): **las dos mitades materiales del encuadre**, que se añadieron a
propósito y cuyo efecto sobre este censo nadie repuntó. 13 − 2 = 11.

**Lo que NO es.** No es la confusión de contexto y conducta de `TD-523` y `TD-530`. Comprobado: las dos nociones de
contexto —`is_context_not_conduct` del módulo y `cb._is_context`— **coinciden en los trece**, y este contador cuenta
**todo** campo ligado, contexto incluido, desde siempre; la distinción viaja aparte, en `conduct_fields` (22) y
`context_fields` (17). De los trece ligados, **cinco son de contexto y ocho de conducta**, y eso quedó como dos
aserciones nuevas para que la cifra no vuelva a ocultar la distinción.

**Prueba adaptada, y por qué se puede.** La cifra se repuntó con el motivo escrito en el código. Lo que la prueba
protege sigue protegido: que cada capa contenga a la anterior (`published < bound < STEP_PATHS`, estructural, intacta)
y que ninguna celda de competencia se rellene. El propio archivo ya llevaba un repunte anterior por la misma causa y
con el mismo mecanismo (`TD-506`: «eran 32 hasta que la consolidación trajo las siete rutas del contexto clínico»), de
modo que repuntar es la convención del archivo, no un debilitamiento.

**Barrido completo del resto de la cadena:** `test_clinical_trace*`, `test_phase3_curric*`, `test_phase5_curric*`,
`test_curricular_program*` y `test_reasoning_*` —once archivos, **215 pruebas, todas verdes**—. No hay más defectos de
la forma de `TD-526` a `TD-530` en esta cadena.

### `TD-537` · La cola de familias tiene un orden, y abrir la bradicardia es abrir un canal

**Medido, sólo lectura** (`test_family_queue_requirements.py`, 15 pruebas). Cierra la segunda mitad de la cuarta línea
del mandato: **la cola no son tres familias equivalentes**.

- **`trauma`** (2 casos): las dos piden `blood`, que la sombra **ya mapea**, y son **pérdida de sangre** —la vía que
  `gi_bleed` ya certifica—. **Ningún mecanismo común nuevo.**
- **`renal_colic`** (2 casos): la pielonefritis obstructiva pide `fluid`, que la sombra **ya mapea**, y es la **misma
  vía infecciosa** que la sexta familia. **Ningún mecanismo común nuevo.**
- **`bradycardia`** (4 casos): la **única** que sí. De sus **seis** acciones definitivas —`calcium`, `glucagon`,
  `atropine`, `transcutaneous_pacing`, `bronchodilator`, `consult`— **ninguna** está mapeada, y sus cuatro causas piden
  **tres** mecanismos: el ritmo como máquina de estados (`avb3`, el único con `block: true`), la reserva cronotrópica
  bajo bloqueo farmacológico (`bb` y `ccb`) y el **potasio** (`hyperk`).

La sombra mapea hoy **cinco** órdenes y sólo cinco: `blood`, `fluid`, `naloxone`, `oxygen`, `ppi`.

**El cruce que lo vuelve decidible.** `bradycardia_hyperk_63m` **declara su potasio en el banco** —7,6 mmol/L— y es el
**único caso de las doce familias** que trae un valor de potasio. `K` es uno de los tres canales que el núcleo declara
y nadie escribe (`TD-535`). Así que **abrir la bradicardia no es migrar una familia: es abrir un canal.**

**Abierto a decisión clínica y docente** (`docs/PHASE5_FAMILY_QUEUE_REQUIREMENTS.md`): en qué orden se abre la cola, y
si la bradicardia va antes o después de que `K` tenga escritor. Nada se registró, se escribió ni se mapeó.

### `TD-538` · La cadena de sucesión del registro, recorrida como cadena y no registro por registro

**Medido, sólo lectura** (`test_trace_succession_chain.py`, 13 pruebas). Cierra un hueco de verificación, no un defecto:
`test_phase3_historical_record_versioning.py` comprueba mucho de **cada** registro por separado —procedencia completa
(`v2`), cada defecto rechazado por su nombre (`v3`), el sello como digesto de su contenido (`v5`), nunca sobrescrito
(`v7`), **todos** indexados y byte por byte lo que el índice fija (`v8`), el sucesor deja al antecesor donde estaba
(`v10`)—, pero **ningún arnés recorría los enlaces entre ellos**. `v8` fija cada archivo; nadie seguía la cadena.

**Lo medido sobre los nueve registros publicados del ejemplo:** una **sola raíz**; cada eslabón nombra un archivo que
existe; desde cualquier registro se llega a la raíz **sin ciclos**; la cadena principal tiene **ocho** eslabones desde
el séptimo sucesor; y **ninguno es byte por byte otro** —cinco comparten el mismo largo de 69 223 bytes, de modo que el
largo no distinguía y la huella sí—.

**La evidencia es la misma en los nueve** (un solo `source_data_digest`) y **el código generador no**: es exactamente
lo que el contrato de versionado dice —lo que cambia entre un registro y su sucesor es el código que lee los eventos,
no los eventos—.

**La única colisión de identidad del árbol, comprobada como única.** `SUCCESSOR_3` y
`SUCCESSOR_3_PHASE5_PARALLEL` llevan el **mismo** `record_id` y dicen suceder al **mismo** antecesor, con contenido
distinto. **No es un hallazgo nuevo ni se resolvió:** es el par cuya conservación íntegra se ordenó expresamente, está
declarado en el registro de deuda y en el índice histórico, y el arnés comprueba que **siguen las dos, con su
procedencia**, en vez de elegir una.

**Nada generado, nada reescrito:** el arnés comprueba que `docs/revision/` quedó intacto.

### `TD-559` · Seis clases de observación: una orden no demuestra comprensión (`TD-250` resuelta)

**Qué pasaba.** `TD-250` midió el 2026-12-22 que tres comportamientos del currículo quedaban `OBSERVED` por
`action.orders` con nada expresado, y dejó la regla conjuntiva **medida y no adoptada**. `TD-556` volvió a tropezar
con lo mismo en el encuentro histórico sin razonamiento. La decisión docente del 2026-12-28 lo resolvió: «Una orden
puede constituir evidencia de que una acción fue indicada, pero no demuestra necesariamente que el residente
comprendió su indicación, sus consecuencias o su relación con el problema clínico.»

**Qué se implementó.** Seis clases de observación —ejecución de una acción, priorización, razonamiento causal,
anticipación de consecuencias, reevaluación, adaptación—, cada campo del registro sirviendo a **una sola** clase y
la adaptación **sin ninguno** (`TD-280` a `TD-284` ya habían establecido que es una relación entre pasos). La clase
sale de la frase del comportamiento por un léxico de la **intención**, separado del léxico de los campos, y
`WEAK_FOR_REASONING = ("priority", "action.orders")` son los dos únicos campos que no bastan, literalmente los que
la decisión nombra. Generalizable y **sin excepción por desafío**: una prueba comprueba que ninguna entrada del
léxico nombra un reto.

**Qué cambió, medido.** La cobertura **bajó de 29 a 23** de 33. Seis comportamientos cuya única evidencia era una
orden o una prioridad —`R1-05·b3`, `R1-07·b3`, `R2-01·b2`, `R2-01·b3`, `R2-02·b3`, `R2-05·b2`— pasaron a hueco de
una **cuarta clase**, `GAP_EVIDENCE_CLASS`, que **no se escribe a mano**: se deriva de la relación entre lo que el
comportamiento pretende observar y los campos que tiene. Los estados del conjunto de competencia pasaron de
`15 · 1 · 3 · 2` a `13 · 1 · 5 · 2`.

**Un caso que NO cayó en la regla, y por qué se declara en vez de resolverse en silencio.** `R2-04·b3` («Protects
immediate patient needs while working through uncertainty») sigue vinculado a `priority` y `action.orders`: lo que
esa frase pide observar es que las necesidades inmediatas se protegieran, y eso una orden sí lo muestra. Añadir
«uncertainty» al léxico lo habría movido, pero esa palabra alcanza **un solo** comportamiento de los 33 —medido—, y
sería la excepción por desafío que la decisión prohíbe.

**Qué queda.** Si los seis huecos se cierran ligando esos comportamientos también a un campo de razonamiento, o
dando al encuentro una casilla donde el residente lo exprese, es **decisión docente**. Cada hueco dice cuál de las
dos cosas lo cerraría.

Arnés: `test_observation_kinds.py` (22 pruebas). Dieciséis guardas anteriores reconciliadas.

### `TD-560` · Una sola fuente de vinculación entre comportamiento y evidencia (`TD-531` resuelta)

**La contradicción.** `curricular_gap_kind` clasificaba los dos comportamientos de `R1-06` como **hueco de
vocabulario** —el registro sí tiene campo, porque sus frases casan con `reassessment.resident`— mientras
`curricular_behaviors.DECLARED_GAPS` los clasificaba `GAP_REFLECTION` y decía, con todas las letras, que ligarlos
ahí sería la lectura gruesa que esa capa existe para reemplazar. No podían ser ciertas las dos, y `test_a4` las
fijaba a las dos a propósito, para que nadie eligiera en silencio.

**La causa, que era más grande que `R1-06`.** Había **tres** derivaciones independientes de la misma vinculación:
`curricular_behaviors.bindings_of`, `curricular_program._bind` —que releía la frase por su cuenta— y este
clasificador. Por eso los conteos del programa y los de la lectura no coincidían.

**La resolución no elige bando: quita las derivaciones de más.** `curricular_behaviors` es la fuente;
`curricular_gap_kind.classify_binding` **lee** la vinculación, `curricular_program._bind` aplica la misma regla de
clases y `curricular_linkage` cuenta la evidencia **exigida** y no toda ruta casada. Un hueco declarado gobierna, y
un candidato de vocabulario sólo se ofrece donde no hay nada declarado. El detalle que la lectura por la frase sabía
calcular —qué capacidad del simulador falta, si está cableada, qué queda abierto— se **conserva** bajo la clase
declarada, porque eso no es una segunda clasificación sino el mismo hueco dicho con más precisión.

**Medido.** Las tres capas dan hoy **23**. La clasificación pasó de «2 de vocabulario y 2 de mecanismo» a **0 de
vocabulario y 10 de mecanismo**, cada uno con su clase declarada. `R1-06·b1` sigue **sin vincular**, `R1-06·b2`
conserva su evidencia de reflexión **contada aparte y sin cambiar el estado** (`TD-556`), y la cobertura **no
subió**: bajó.

### `TD-561` · Las casillas de encuadre, activadas y medidas sobre encuentros completos

**Qué autorizó la decisión docente del 2026-12-28 (punto 3).** Activación experimental en la rama de desarrollo,
«dentro del flujo existente, únicamente cuando el encuentro haya proporcionado ese contexto», con el propósito de
«identificar si el residente utilizó, cuestionó o reinterpretó la información recibida, no obligarlo a justificar
retrospectivamente cada acción», y con la carga cognitiva, la duplicación y la utilidad educativa evaluadas
**mediante encuentros completos**.

**Qué se implementó.** Las dos casillas de `framing_capture` se cablearon en la página real del encuentro, con la
misma forma que la captura retrospectiva ya había probado, detrás de `MRS_FRAMING_CAPTURE` y **apagadas por
omisión**. Se ofrecen **una vez por elemento y no por acción**, y sólo donde `encounter_framing.supplied_for` mide
que el caso entregó de verdad ese elemento. El texto candidato viaja en los dos idiomas (`question_text`) y no pasa
por el catálogo de la aplicación, porque cambiarlo es decisión docente y no una traducción.

**Las tres cosas que pidió evaluar, medidas sobre encuentros completos de punta a punta:**

| | medido |
|---|---|
| carga cognitiva | **una** casilla en el encuentro entero de `acs_54m_inferior`, y sigue siendo una tras tres decisiones; **ninguna** en `gi_bleed_57m` |
| en el banco congelado | **6 de 31** casos ofrecen la primera casilla; **0 de 31** ofrecen la segunda |
| duplicación | ninguna de las dos repite el texto ni el campo de las seis ranuras del razonamiento, las cuatro preguntas de la revisión ni la captura retrospectiva; ninguna usa «por qué» ni «justif» |
| utilidad educativa | lo escrito queda bajo la procedencia del residente, con su minuto; el texto del material **no se copia** dentro de la conducta; se guarda **a qué responde**, no lo que responde |

**Hallazgo material.** `RECENT_CASE_CONTEXT` no puede aparecer en **ningún** caso del banco de hoy: 0 de 31 lo
entregan. La casilla existe, está probada y **nunca se ofrece**. Declararlo en un caso es decisión docente.

**Lo que no cambió.** Con la compuerta cerrada la aplicación es la de siempre. El encuentro se cierra igual con la
casilla respondida, ninguna de las tres decisiones lleva la respuesta dentro de su razonamiento, no retiene ninguna
orden y ningún puntaje la contiene. La mitad de `R1-07·b1` y `R2-03·b2` que queda abierta —que el currículo lo
lea— **sigue abierta y se dice**.

Arnés: `test_framing_capture_in_the_encounter.py` (13 pruebas, 1 omitida por configuración de PostgreSQL).

### `TD-562` · El déficit de volumen de llegada es un mecanismo común, no una regla de trauma

**Qué pidió la decisión del 2026-12-28 (punto 6).** «Activa experimentalmente el lector del déficit de volumen
declarado. Debe ser un mecanismo común, no una regla específica de trauma. Investiga su aplicación a GI mediante
estados de llegada candidatos explícitos, conservando los casos originales y sin adoptar magnitudes definitivas.»

**Qué estaba mal en `TD-558`.** El lector leía `engine.trauma.arrival_deficit`, que es una ruta de **una** familia:
una regla de trauma con nombre de mecanismo.

**La forma de hoy** (`phase6_mechanisms/arrival_deficit.py`) separa tres cosas: el **mecanismo** —la inversa exacta
de la curva de precarga del propio núcleo, y una prueba comprueba que su código **no contiene el nombre de ninguna
familia**—, la **declaración** —una fracción con su fuente, de las tres que el núcleo acepta— y los **adaptadores**,
una función por familia y lo único que sabe de familias. Añadir una familia es añadir una función.

**Medido.** Cuatro casos declaran hoy: los dos de trauma con `explicit_case` desde `engine.trauma.arrival_deficit`
(0,14 y 0,16) y los dos de GI con `synthetic_probe` desde la tabla de esta capa (0,18 y 0,20 en el testigo central).
La distinción de fuente viaja hasta dentro de las anclas: `declared["reference_preload_fraction"]` guarda cuál fue.
Una sonda de desarrollo no se puede confundir con un caso que lo escribe.

**Los casos originales no se tocaron**, como la decisión pidió: `clinical_cases.py` no se editó y una prueba
comprueba que ninguna clave del motor de los casos de GI contiene «deficit». Tres testigos por caso, ninguno elegido.
Una fuente que el núcleo no acepta y una fracción que no es una fracción fallan cerrado.

### `TD-563` · Trauma y hemotórax: el 0,55 separado en cinco cantidades

**Qué pidió la decisión (punto 4).** No adoptar el residual torácico de 0,55 como definitivo, y diferenciar
explícitamente la pérdida sanguínea, el efecto del drenaje, el control de la fuente, la reposición de volumen **y**
de contenido de oxígeno, y la evolución posterior de la perfusión.

**Por qué el 0,55 no se puede discutir.** Carga tres afirmaciones clínicas a la vez —que un tubo drena, que un tubo
no cierra el vaso, y que algunos hemotórax se detienen al reexpandir— y no hay dónde tocarlo.

**La medición que prueba que están separadas.** `blood_loss_ml_per_min` **acepta** el argumento `drained` y no lo
usa: que esté y no aparezca en la cuenta es comprobable por prueba. Consecuencia medida sobre 60 minutos: **sólo
tubo pierde exactamente lo mismo que no hacer nada** (4200 mL), y sin embargo drena 4200 mL y reexpande el 47 % del
pulmón. El tubo hace algo, y ese algo no es cerrar el vaso.

**Tres candidatos, tres fronteras de arresto** de la misma trayectoria: 0,55 → minuto 57; 1,00 → minuto 36; 0,35 →
nunca. Esa es la comparación que un número solo no deja hacer. Las fronteras llevan
`EXPERIMENTAL_RESULT_NOT_CLINICALLY_VALIDATED` **dentro del resultado**, para que no se puedan citar sin el rótulo.

**Volumen y contenido de oxígeno.** Medido contra los propios números del motor heredado: **dos reposiciones del
mismo volumen dan contenidos de oxígeno de signo opuesto**. El motor heredado sólo tiene el volumen.

### `TD-564` · Cólico renal infectado: el control de la fuente, y un horizonte que se representa

**Qué pidió la decisión (punto 5).** Separar la logística de la intervención, el efecto antimicrobiano, el control
de la fuente y la respuesta fisiológica posterior; **no** forzar una recuperación inmediata dentro de los 60
minutos; y estudiar cómo representar coherentemente lo que no cabe en ese horizonte.

**Lo que el motor heredado dice de sí mismo**, verbatim: «*a referral is recorded, never its result*». Medido:
dentro del encuentro `elapsed_abx < 60` siempre, así que el antibiótico **no hace nada**; pasados los 60, su efecto
máximo (0,0022) es **menor** que el deterioro (0,0032), así que frena y no da vuelta.

**Las cuatro separadas.** La logística lleva su marca `is_physiology: False` —es el tiempo del hospital, no del
paciente— y tiene cuatro etapas nombradas. El efecto antimicrobiano pasa de constante a **condición**: el número
heredado 0,0022 queda sin tocar para el sistema obstruido, y `ABX_EFFECT_DRAINED = 0.0070`, `PROVISIONAL`, es el
mismo antibiótico en un sistema abierto. Medido: el obstruido **no** vence al deterioro; el drenado sí.

**La recuperación no se forzó.** Con la vía de referencia, **nada da vuelta dentro de la hora**: descompresión al
minuto 75, antibiótico útil al 75, giro del curso al 75, mitad recuperado al 138. Y no es que nada quepa: la vía
decide —radiología intervencionista en casa descomprime al minuto 55, dentro del encuentro; urología desde su casa
de noche, al 115—.

**Cómo se representa el horizonte.** `horizon_report` dice, para cada hito, si se alcanza a ver **y cuándo ocurriría
si no**: lo que no cabe queda `BEYOND_THE_ENCOUNTER_HORIZON` **con su minuto**. El encuentro termina, el curso no.
Una prueba comprueba que la recuperación supera el 50 % fuera del encuentro: se representa, no se recorta.

### `TD-565` · La fórmula heredada del lactato no es la referencia fisiológica

**Qué pidió el mandato del 2026-12-27 (punto 1).** «La fórmula heredada no debe constituir la referencia
fisiológica.»

**La fórmula, verbatim**: `f["lactate"] + (f["circulation"] - 1) * 2`. Una recta sobre un índice adimensional: sin
producción, sin aclaramiento, sin deuda y **sin tiempo**. **No se cambió**: es lo que el residente ve, y cambiarla
es decisión docente.

**La diferencia, medida.** Para un índice dado la heredada da **un** valor; el núcleo, a lo largo del mismo
encuentro y con la misma enfermedad, da una serie de **más de tres** valores distintos. Eso distingue una recta de
una integración.

**Hallazgo material: la convención produce una trayectoria al revés.** Con `CONVENTION` (basal 1,00) el exceso de
llegada sale enorme —3,40 y 2,40 mmol/L— y el núcleo lo trata como exceso **reversible**: su aclaramiento le gana a
la producción y la concentración **cae** aunque el paciente siga sangrando. A los 60 minutos, 4,40 → **2,29** y
3,40 → **1,92**. Es la medición que dice cuál testigo **no** puede elegirse. Las dos de la región que `TD-548` midió
—2,80 y 4,00— no invierten la trayectoria. La elección sigue siendo docente.

**Un testigo que coincide exactamente con hoy, dicho en vez de confundido.** `GI_REGION_HIGH` deja a `gi_bleed_72f`
**idéntico** a lo de hoy, porque su lactato (3,40) no llega a esa basal y el exceso se topa en cero. Para el varón de
57 el mismo testigo **sí** corrige. Medirlo impide confundir «el candidato no hace nada» con «no hay nada que
corregir».

**Guarda previa reparada, no debilitada.** `test_lactate_candidate.test_f4_ninguna_pantalla_lo_lee` comparaba contra
una lista literal de dos nombres y se rompía al nombrarlo otros dos **arneses**. Falla igual en la base: no es una
regresión. Lo que protege no es que sean dos archivos sino que **ninguno sea la aplicación**, y ahora comprueba eso,
más que el módulo siga existiendo, para que no se vuelva verde por desaparición.
