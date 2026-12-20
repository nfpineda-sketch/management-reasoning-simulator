# Enmienda 4 · Reserva cronotrópica per-paciente · registro (2026-12-19)

**Estado: CERTIFICADA el 2026-12-20 sobre el candidato `38090a2` (el estado vigente es siempre el de
`PHASE2_AMENDMENT_4.json`).** Sucesor formal de `PHASE2_AMENDMENT_3`. **Ningún paciente declara todavía una reserva
cronotrópica:** la enmienda crea el ancla, no la rellena, y un paciente que no la declara se comporta **exactamente**
como antes. **No hay afirmación de validación clínica:** la aprobación de FD-E4-24 es *sólo para desarrollo* y trae una
condición expresa —que la frecuencia cardíaca **no** se ajuste aisladamente para reproducir el motor heredado—.

Digesto del núcleo enmendado: `a7bdd4ada7c2056a737ef7f1c39ae51b890c637ecd43b260c65aa37035b69cf0` (148 fuentes).
Predecesores, reconstruidos exactos desde los archivos vivos: Enmienda 3
`867bac09e09bb5c04629e73fbbdec0f7e1f100da17ef8966f580ba91067a7c9c` (146), Enmienda 2
`a0af7d08fec3aaf93606b5635cad9f26980428a5ab8d8f66afb1317bb4586ce2` (144), Enmienda 1
`10b45ce2967ea55afccb35291afb5bb1f7f1b01eb4a253e6a0736c02a5878635` (142) y cierre de la Fase 2
`22b90a6f7f38929cc5c18aa2000579155b4d9109198e35e29ad3991e81d6ce6a` (141). Registro ligado:
`PHASE2_AMENDMENT_4.json`. Autorización: FD-E4-24 (2026-12-19). Rama de la enmienda:
`phase-2-amendment-4-chronotropic-reserve`; certificada desde `phase-3-defect-closure`.

## 1 · Qué agrega

Un ancla **opcional** de paciente en la capa de referencia fisiológica: `chronotropic_reserve_bpm`, cuántos latidos por
minuto de aceleración sinusal le quedan a **este** paciente por encima de su frecuencia de reposo.

| Qué no es | Por qué importa |
|---|---|
| No es la edad | La edad no es un mecanismo; el ancla describe la reserva, venga de donde venga. |
| No es bloqueo farmacológico | `beta_blockade` sigue siendo lo que era: un efecto de fármaco, otra cosa. |
| No es un mecanismo de enfermedad, ni una condición inicial, ni una palanca de familia | Es un eje **per-paciente**. |

Hasta ahora la reserva era `CoreProfile.sinus_rate_ceiling_bpm` menos la frecuencia de reposo, **comprometida en 175
para toda la familia**. La reserva reducida de un paciente mayor —la razón clásica por la que un anciano que sangra no
monta la taquicardia y parece engañosamente estable— no tenía representación salvo etiquetarla mal como betabloqueo.

**Medido sin escribir nada**, sondeando techos de 140/150/175/200: la reserva mueve el **deterioro** (frecuencia no
tratada a las dos horas, de 129,7 a 136,4 /min; separación tratado/no tratado, de 21,3 a 27,9) y **apenas** mueve la
lectura de llegada (2,3 /min en todo el rango). Es un eje per-paciente **casi separable** del vector de llegada.

## 2 · Inserciones declaradas (reversibles y probadas)

| Archivo común | Inserciones |
|---|---|
| `clinical_core/derived.py` | 6 |
| `clinical_core/state.py` | 4 |
| `clinical_core/decision_pack.py` | 2 |

Archivos nuevos: `clinical_core/chronotropic_reserve.py` y `clinical_core/amendment_4.py` (la etapa formal: reversión
declarada, pruebas de la reversión y vistas del árbol de cada predecesor para sus propias pruebas).

## 3 · Invariancia

**Afirmación:** un paciente que **no** declara reserva cronotrópica se comporta exactamente como antes de la enmienda.
**Cómo se prueba:** `test_phase2_amendment_4_invariance.py` (14 pruebas) fija los diez digestos por caso medidos
**antes** de la enmienda (en `cc3dede`), sobre 7 familias, y los recomputa con la enmienda puesta. El digesto global
antes y después es el mismo: `da37e103384f9a1c906929c05be06d498f871acae4da95068774c0e30d5d136a`.

## 4 · Dos limitaciones que el ciclo cerró

| Limitación | Qué era | Causa | Cómo se cerró |
|---|---|---|---|
| `EARLIER_TREE_VIEWS_DO_NOT_COMPOSE_FOR_THE_FREEZE_DIGESTS` | Bajo la vista del árbol de la **primera** enmienda compuesta por **dos** etapas, ninguno de los cinco digestos de congelamiento del cierre recomputaba. | Se calculan sobre el **listado** del paquete, y el envoltorio de ruta de esta etapa no era una instancia de `Path`, así que el instalador de la etapa anterior lo saltaba y el listado quedaba filtrado por una sola de las dos vistas. | El envoltorio es ahora **subclase** de la clase concreta de `Path`, así que la etapa anterior envuelve **este** objeto y su filtro compone sobre el nuestro: cada etapa oculta exactamente sus propios archivos. Los valores registrados no se tocaron. |
| `THE_RECONSTRUCTION_CHAIN_IS_ONE_STEP_DEEP` | Una reconstrucción histórica declarada de la concesión de presión V1 o V2 —ambas ligadas a la Enmienda 2— dejaba de abrir. | `runtime_shadow_evidence` ofrecía **un** ancestro, por una tabla con una función por etapa. | La tabla nombra ahora **todos** los ancestros que una etapa puede reconstruir, del más cercano al más lejano, y la capa ofrece cada uno cuya recomputación iguale su digesto certificado. No se asume nada: el veredicto de linaje entero debe sostenerse, el ancestro debe ser miembro del linaje, y la reversión de la etapa viva debe recomputarlo. |

## 5 · Qué no se afirma

- **Ninguna** reserva cronotrópica elegida para ningún paciente: la enmienda crea el ancla, no la rellena.
- **Ninguna** severidad de llegada declarada, **ningún** parámetro calibrado ni aprobado.
- **Ninguna** ampliación de autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
- **Ningún** cambio visible para el residente, **ningún** efecto en la puntuación, **ninguna** validación clínica.
- **Ningún** registro sellado reescrito, **ninguna** rama congelada tocada; el lector **no** se tocó.

## 6 · Certificación

| | |
|---|---|
| Candidato | `38090a2aa0c82079d0e94da888081e670ce6dadd`, huella `985ceb53…`, **inmutable** (inicio = fin) |
| Suite completa | **627 archivos, 15 558 pruebas, 0 fallas, 0 errores**, 102 omitidas, 3 h 28 min, 4 particiones |
| Manifiesto | **15 283 esperadas = 15 283 vistas**, 0 faltan, 0 duplicadas, 0 inesperadas, 0 archivos sin terminar |
| Regresiones | **56/56** activas aprobadas, 0 fallidas, 10 retiradas, sin ensuciar el árbol |
| Corridas anteriores | Tres descartadas, con sus cifras reales dentro del registro (`earlier_runs`) |
| Procedencia | La corrida certificadora **atravesó un reinicio del contenedor** a las tres horas; lo que la hace válida es la igualdad de la huella, y el reinicio se registra porque ocurrió |

La certificación corrió **con** la vista previa de certificación (`MRS_CORE_CERTIFICATION_PREVIEW`) y su plugin
explícito, porque mientras un sucesor se certifica su registro todavía no dice `CERTIFIED`; las pruebas marcadas
`real_core_lineage` leyeron en todo momento el estado real. Escrito el registro, la compuerta acepta al miembro activo
**sin** vista previa: `core_lineage_ok()` es `True` con las cuatro condiciones y `failed == []`.

**Lo que certificar no dice:** que la fisiología sea clínicamente correcta, que algún parámetro esté elegido o que algo
pueda usarse con residentes. Dice que el núcleo común vigente es un miembro **certificado** del linaje y que el software
hace lo que sus pruebas declaran.
