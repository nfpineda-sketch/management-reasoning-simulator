# Diagnóstico de la certificación de la Enmienda 4

**Fecha:** 2026-12-20 · **Candidato:** `phase-3-defect-closure`, commit `278b1286b54e324705b4924eccb52bcee71ccb4f`,
árbol limpio · **Corrida:** suite completa local, cuatro particiones, **con** la vista previa de certificación.

## 1. Qué pedía certificar la Enmienda 4

`runtime_shadow_evidence._carries_its_evidence` exige, en `docs/revision/PHASE2_AMENDMENT_4.json`: el digesto
certificado igual al del miembro del linaje, un commit candidato de 40 hex, una **suite completa con 0 fallas y 0
errores**, y **regresiones con 0 fallidas**. Una palabra no es una promoción: sin esa evidencia, `CERTIFIED` se lee
como `CERTIFIED_WITHOUT_EVIDENCE`.

## 2. Qué devolvió la corrida

131 archivos terminados antes de detenerla, **37 con problemas**: **207 fallas y
198 errores**. No es una certificación que esté cerca: es una que señala defectos.

| Grupo | Archivos | Qué son |
|---|---|---|
| guardias y migraciones del núcleo | 21 | la cadena de reconstrucción (ver §3) |
| páginas de Streamlit | 5 | `AppTest` que no encuentra el elemento esperado |
| otros | 11 | sin diagnosticar |

## 3. El defecto de la cadena, localizado y con su reparación comprobada

**El defecto.** `clinical_core/amendment_3.py` reconstruye el árbol de la Enmienda 2 invirtiendo sus propias
inserciones sobre **el archivo vivo**. En cuanto existe una etapa posterior que inserta en los **mismos** archivos
compartidos, el archivo vivo ya no es el de la Enmienda 3: lleva encima las inserciones de la Enmienda 4. Entonces
`a3.proved()` da falso y `a3.a2_text()` levanta

    AssertionError: clinical_core/decision_pack.py is not the second amendment's file plus PHASE2_AMENDMENT_3's insertions

La Enmienda 4 sí sabe reconstruir el árbol de la 3 (`a3_text`, `_install_a3_functions`), pero **sólo dentro de un
parcheador temporal** que se restaura en un `finally`. Fuera de esa llamada, cualquiera que use la Enmienda 3
directamente —y varias pruebas cerradas lo hacen— lee el árbol equivocado. **Es un defecto de la Enmienda 4**, no
de las pruebas: el principio del repositorio es que el cierre y cada enmienda se reconstruyen desde el núcleo
vigente en cada verificación, y con una etapa encima eso dejó de cumplirse.

**La reparación, comprobada.** Un reenvío perezoso en `amendment_3._live_text`: si existe una etapa posterior que
inserta en ese archivo, se lee a través de su reversión. Verificado en un árbol de trabajo: `a3.proofs()` pasa a ser
**True en los cinco archivos sin importar la Enmienda 4**, y `a2_text` vuelve a funcionar. El cuerpo del módulo de
la Enmienda 3 nunca llama a `_live_text`, así que la importación perezosa no puede reentrar durante su propia carga.

**Lo que cuesta, y por eso no se aplicó aquí.** `amendment_3.py` y `amendment_4.py` están **dentro** de las 148
fuentes que el digesto cubre, así que cualquier edición del núcleo cambia el digesto de la Enmienda 4
(`830a7186…` → `579e4434…`). Y las concesiones son **inmutables por diseño**: re-apuntarlas levanta

    RuntimeError: the pressure grant version 4 body changed: a grant is never edited; issue a new version and pin it

Así que la reparación arrastra un **ciclo de re-ligado completo**: concesión de presión V5, concesión de
norepinefrina V3, el punto de re-ligado del par de autoridad, y la re-verificación de todo lo que las fija. Es el
mismo ciclo que ya se hizo una vez (FD-TONE-09 a 11 y FD-PROMOTE-01 a 07), y es trabajo de su propio encargo.
La reparación queda **comprobada y revertida**: el árbol de esta rama no la lleva.

## 4. Lo que queda por diagnosticar

Las **5 páginas de Streamlit** fallan con `IndexError` en `element_tree`, es decir el `AppTest` no
encuentra el elemento que espera. El lanzador cambió al abrir E4 (las cuatro retenciones liberadas y el comparador
movido a después del bloqueo), así que o las pruebas quedaron desactualizadas o el cambio rompió algo. **No está
diagnosticado** y no se declara ni lo uno ni lo otro.

## 5. Estado

**La Enmienda 4 sigue `CANDIDATE`**, y ahora se sabe por qué no basta con correr la suite: hay un defecto de cadena
real que reparar y un grupo de páginas que diagnosticar. Nada de esto bloquea el desarrollo de los mecanismos, que
es la regla del mandato: una certificación pendiente bloquea la promoción del candidato dependiente y no el resto.

## 6. Archivos con problemas

| Archivo | fallas | errores |
|---|---|---|
| `test_amendment_2_scale_audit.py` | 1 | 0 |
| `test_clinical_core_acid_base.py` | 5 | 0 |
| `test_clinical_core_acs_migration.py` | 4 | 1 |
| `test_clinical_core_asthma_distress_migration.py` | 9 | 6 |
| `test_clinical_core_asthma_migration.py` | 5 | 6 |
| `test_clinical_core_baroreflex.py` | 4 | 0 |
| `test_clinical_core_blood_anchors.py` | 2 | 0 |
| `test_clinical_core_calibration_framework.py` | 1 | 0 |
| `test_clinical_core_closure_guard.py` | 10 | 29 |
| `test_clinical_core_collapse_architecture.py` | 3 | 6 |
| `test_clinical_core_collapse_audit.py` | 3 | 10 |
| `test_clinical_core_congestion_generation_audit.py` | 1 | 0 |
| `test_clinical_core_consciousness_audit.py` | 10 | 0 |
| `test_clinical_core_decision_pack.py` | 1 | 0 |
| `test_clinical_core_distress_closure.py` | 9 | 6 |
| `test_clinical_core_distributive_tone.py` | 18 | 32 |
| `test_clinical_core_edema_migration.py` | 3 | 23 |
| `test_clinical_core_embolism_migration.py` | 6 | 0 |
| `test_clinical_core_encephalopathy.py` | 3 | 8 |
| `test_clinical_core_gas_exchange_architecture.py` | 8 | 1 |
| `test_clinical_core_lactate_slice.py` | 2 | 5 |
| `test_clinical_core_lung_water_reference.py` | 7 | 16 |
| `test_phase2_amendment_2_mutants.py` | 1 | 0 |
| `test_phase2_amendment_2_physiology.py` | 1 | 0 |
| `test_phase2_amendment_artifacts.py` | 9 | 3 |
| `test_phase2_closure.py` | 3 | 0 |
| `test_phase3_arrival_joint_solve.py` | 1 | 0 |
| `test_phase3_gi_stage3b_page.py` | 1 | 9 |
| `test_phase3_target_order_boundary.py` | 1 | 0 |
| `test_phase3_titration_review_page.py` | 19 | 13 |
| `test_phase3_titration_review_records.py` | 1 | 0 |
| `test_phase3_tone_ratification.py` | 1 | 0 |
| `test_phase3_tone_review_page.py` | 26 | 14 |
| `test_phase3_tone_review_records.py` | 1 | 0 |
| `test_phase3_tone_titration.py` | 1 | 0 |
| `test_phase3_trajectory_rereview_page.py` | 14 | 10 |
| `test_phase3_trajectory_review_page.py` | 12 | 0 |
