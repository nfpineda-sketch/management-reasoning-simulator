# Informe del ciclo de consolidación — 2026-12-20

El encargo pidió distinguir **lo implementado, lo verificado, lo certificado, lo integrado y lo validado
clínicamente**. Las cinco columnas significan cosas distintas y aquí no se mezclan:

| Estado | Qué significa en este repositorio |
|---|---|
| **Implementado** | el código existe y corre |
| **Verificado** | pruebas focalizadas sobre un candidato estable, con cifras |
| **Certificado** | la certificación integral de nivel 3 pasó con 0 fallas, 0 errores y manifiesto completo |
| **Integrado** | está en la rama que la autoridad viva lee, y la compuerta de linaje lo acepta |
| **Validado clínicamente** | una persona clínica lo aceptó contra evidencia, con su decisión registrada |

---

## Frente 1 · Consolidación del núcleo

| Entregable | Impl. | Verif. | Cert. | Integr. | Valid. clínica |
|---|---|---|---|---|---|
| Reparación de la reconstrucción del linaje (`a2_text`/`a2_bytes`/`a1_text` compuestos) | sí | 26 guardias reapuntados; cierre histórico y los cuatro ancestros recomputan | **corriendo** | no: el candidato sigue `CANDIDATE` | n/a (no es fisiología) |
| `EXECUTABLE_ADDITIONS`: la enmienda declara el módulo que añade al núcleo ejecutable | sí | `test_phase2_closure` 5/5 | **corriendo** | no | n/a |
| Reparación del entorno de revisión docente (`registered_grant` agnóstico de versión) | sí | **139 pruebas, 0 fallas** en los cinco archivos de página | **corriendo** | no | n/a |
| Concesión de presión **V5** y de norepinefrina **V3** | sí | el guardián de inmutabilidad acepta; las anteriores intactas | **corriendo** | no | n/a |
| Clasificación de las 409 fallas | sí | **281 = linaje, 76 = la concesión fijada por nombre, resto = consecuencias** | — | — | n/a |

**Diagnóstico, con números.** La corrida detenida dio **37 archivos con problemas, 207 fallas y 198 errores** sobre
**131 archivos terminados** de un plan mayor. Agrupadas por mensaje, son **dos causas**:

1. **281 de 409** — `clinical_core/decision_pack.py is not the second amendment's file plus PHASE2_AMENDMENT_3's
   insertions`, en 26 archivos. La Enmienda 4 tenía los *fixtures* de reconstrucción completos y **ningún accesor de
   texto hacia abajo**, así que un guardia que pide **un archivo** de un ancestro leía los bytes vivos. Reparado en el
   archivo propio de la etapa. **No se editó `amendment_3.py`**: habría roto la reconstrucción de un ancestro
   certificado, porque su digesto recomputado cubre ese archivo.
2. **76 de 409** — `runtime_faculty_review` exigía `LIVE_GRANT_ID == GRANT_ID_V3`. Al re-ligar a la Enmienda 4 la
   viva pasó a ser la V4 y la página respondía **FACULTY DEVELOPMENT REVIEW UNAVAILABLE** a toda cuenta docente.
   Reparado sin romper la frontera declarada de que esos módulos **sólo leen constantes**.

**Lo que la corrida detenida no vio.** `test_gi_pilot.py` estaba en el plan y no llegó a correr, y escondía un fallo
**previo** del re-ligado anterior. Por eso la condición es la certificación **completa**, no una parcial.

**Estado de la certificación integral:** lanzada sobre el commit `eb1611e` de `phase-3-defect-closure`, árbol limpio,
manifiesto de **15 283 pruebas**, cuatro particiones, con la vista previa activa. **Corriendo al cierre de este
informe.** Nada se promueve antes de 0 fallas, 0 errores y manifiesto completo.

## Frente 2 · Desarrollo fisiológico

| Entregable | Impl. | Verif. | Cert. | Integr. | Valid. clínica |
|---|---|---|---|---|---|
| **D9** · etiología del efecto respiratorio del oxígeno en el opioide | medición, sin cambio de fisiología | 14 pruebas, 0 fallas | no | no | **no** |
| **W4** · maldistribución regional (fracción nutritiva) | candidato fuera de `clinical_core/` | 16 pruebas, 0 fallas | no | no | **no** |
| **W5** · quién hizo qué en el control de la fuente | sí | 21 pruebas, 0 fallas | no | no | **no** |

**D9, que es lo que el encargo pidió comprobar expresamente.** El efecto **no es un artefacto accidental** —cada paso
es un mecanismo declarado y la aritmética compone exacta— **y no es correcto como fisiología de esta situación**:

- la **disponibilidad central** es idéntica bit a bit en los dos brazos: el oxígeno no despierta al paciente;
- el **impulso hipoxémico vale 0 en los dos brazos**, así que la etiología de la literatura **no es** la del modelo;
- todo el descenso (4,42 → 3,29 /min) es el **impulso ácido metabólico** que deja de producirse;
- la **PaCO₂ es consecuencia de la ventilación**, con error < 1e-6 (93,5711 × 1,345667 = 125,9156);
- y una PaCO₂ de 125,9 mmHg ejerce **cero** impulso ventilatorio: el control químico común es sólo ácido metabólico.

La etiología correcta **está postergada con nombre**: el núcleo rechaza el impulso hipoxémico junto al enlace
hipoventilación → oxigenación (`HYPOXEMIC_FEEDBACK_LOOP_DEFERRED`). **No se ajustó ningún parámetro**: hacerlo habría
sido ajustar para reproducir la literatura por una vía que el modelo no tiene.

**W4, con el hallazgo que contradice su propia hipótesis.** El término separa las cuatro cantidades y **no cierra la
inversión de D5**: el tono del vasopresor es **1,2 en las tres posiciones de volumen**, así que un multiplicador sólo
escala. La causa está **aguas arriba**: la respuesta vasoconstrictora es un incremento fijo, no una respuesta al
llenado. Y el núcleo **ya** cobra la vasoconstricción por la poscarga en el relleno capilar.

## Frente 3 · Tercera familia

| Entregable | Impl. | Verif. | Cert. | Integr. | Valid. clínica |
|---|---|---|---|---|---|
| **W6** · hipoglucemia (`HYPOGLYCEMIA_DEVELOPMENT_FAMILY_V1`) | candidato; **no migrada**, ningún adaptador la lee | 13 pruebas, 0 fallas | no | no | **no** |

Distinta de GI y de opioide **por su dimensión**: el cerebro sin sustrato con la entrega de oxígeno intacta
(arreactivo con 26 mg/dL y entrega relativa 1,0). **La capacidad nueva que exige se midió en el núcleo:** resulta que
el núcleo **ya lee la glucosa** para la respuesta adrenérgica (`sympathetic_per_hypoglycaemia_mg_dl`, umbral 70 mg/dL),
así que falta **sólo el lector cerebral** —un mapeo— y su primer punto coincide con el umbral que ya existe.

## Frente 4 · Currículo multiespecialidad

| Entregable | Impl. | Verif. | Cert. | Integr. | Valid. educativa |
|---|---|---|---|---|---|
| Cableado funcional de entrega de turno y casos recientes | sí | **33/33 con camino, 0 ligados sin camino**; 171 pruebas curriculares y de traza | no | **sí**: está en la rama que la app lee | **no** |
| El ejemplo sellado, cuarta y quinta representación | sí | la cadena se recorre entera, nombre y `sha256` por eslabón | no | sí | n/a |
| Interna / Hospital Medicine | marco provisional | el documento **no verificado** lo rechazan el registro y la lectura | no | sí | **no** |

**Las tres separaciones, intactas y dichas:** la **vinculación técnica** está hecha (33/33); la **aprobación
curricular** no está concedida; la **validación educativa** es una tercera decisión que no se sigue de las otras dos.
Y los dos huecos siguen contando **2** y siendo de **mecanismo**: lo que los cierra no es una palabra de diccionario.

---

## Resumen honesto de las cinco columnas

- **Implementado:** todo lo de arriba.
- **Verificado:** 139 + 21 + 16 + 14 + 13 + 171 pruebas focalizadas, **0 fallas**, cada una sobre un candidato estable.
- **Certificado:** **nada**. La certificación integral está corriendo sobre `eb1611e`.
- **Integrado:** sólo la línea curricular (rama `clinical-encounter-v0.13`). El núcleo sigue `CANDIDATE` y
  `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
- **Validado clínicamente:** **nada de este ciclo**. Lo que espera firma está en
  `docs/PAQUETE_APROBACIONES_2026_12_20.md`, en cuatro bloques.
