# Punto de control durable — 2026-12-29, mandato extendido

*Para retomar el trabajo si el entorno se reinicia. Sólo estado verificado: nada que no haya comprobado.*

## 1. Qué candidato se está certificando

| campo | valor |
|---|---|
| run | **`52558065155`** |
| candidato inmutable | **`13059bf905f2ea30a24456aa12b7d57ccc4af00e`** |
| rama | `clinical-encounter-v0.13` |
| vista previa | **`PHASE2_AMENDMENT_7`** ← lo que faltaba en todas las corridas anteriores |
| fragmentos | 4, los cuatro `in_progress` al escribir esto |
| «Equivalencia multiplataforma» | `completed/success` |

Para leer su estado:
```bash
gh api "repos/nfpineda-sketch/management-reasoning-simulator/actions/runs/52558065155" --jq '.status, .conclusion'
gh api "repos/nfpineda-sketch/management-reasoning-simulator/actions/runs/52558065155/jobs?per_page=100" \
  --jq '.jobs[]|"\(.name) :: \(.status)/\(.conclusion)"'
```

**Cómo se relanza, con la lección aprendida incluida:**
```bash
gh api -X POST repos/nfpineda-sketch/management-reasoning-simulator/actions/workflows/460785709/dispatches \
  -f ref=clinical-encounter-v0.13 -f "inputs[candidato]=<SHA40>" -f "inputs[nivel2]=si" \
  -f "inputs[fragmentos]=4" -f "inputs[vista_previa]=PHASE2_AMENDMENT_7"
```

## 2. Qué se terminó en este tramo

- **`TD-616` CERRADO.** No había circularidad: la arquitectura de tres etapas ya existía y la certificación se lanzó
  sin ella. Con vista previa: **227 aprobadas, 1 omitida, 0 fallas**, donde sin ella hay 50 fallas + 26 errores (que
  son la protección del candidato funcionando, por la condición `phase2_digest`, la correcta).
  `docs/PHASE7_CERTIFICATION_THREE_STAGES.md`.
- **Dos defectos reales reparados**, de causas distintas: la exención de `closure_view`, ahora **derivada del
  linaje** en vez de una lista escrita a mano (con control negativo: un `amendment_*.py` no declarado **sigue
  cayendo**), y **`test_phase2_amendment_7_lineage.py`** escrito (8 pruebas que afirman el linaje de la séptima).
- **Punto 5 respondido**: enmiendas 1–5 `CERTIFIED`, 6 y 7 `CANDIDATE`, **ninguna de las dos con certificación
  ligada a un candidato inmutable**; la sexta no declara evidencia. La sexta candidata **no bloquea** la
  certificación de la séptima (medido). `docs/PHASE7_AMENDMENT_6_AND_7_STATE.md`.
- Bloque obligatorio de aislamiento: **55 aprobadas, 5 omitidas**.

## 3. Qué sigue ejecutándose de verdad

| línea | dónde | estado |
|---|---|---|
| certificación con vista previa | run `52558065155` | **corriendo** |
| `TD-615`, cuello de botella de la verificación | agente, sólo medición | corriendo |
| currículo de Interna y Hospital Medicine | rama `phase-8-curriculum-specialties` | corriendo |
| Enmienda 8 y la FC de llegada | rama `phase-8-chronotropic-architecture` | corriendo |
| fisiología respiratoria (`TD-606`, agotamiento) | rama `phase-8-respiratory-exhaustion` | corriendo |
| punto de control programado | `trig_014Gk2H1ypDfr2LYdhGvcUXk`, 16:54Z | armado |

## 4. Qué está abierto, con lo que hace falta para cerrarlo

- **`TD-615`**: la causa del tiempo **NO está identificada**. Cuatro hipótesis mías medidas y caídas. La pista viva:
  la misma prueba cambia de duración según cómo se invoque, lo que apunta a recolección o importación. **No tocar el
  reparto ni los tiempos de espera hasta establecer la causa.**
- **Decisión de registro abierta**: si la promoción de la séptima debe o no marcar la sexta como certificada.
  Recomendación: **no**, y decirlo en su registro, porque la sexta nunca tuvo su propia corrida.
- **Punto 7, la prioridad funcional**: la autoridad viva de desarrollo de presión de GI **está detenida** y sólo la
  certificación la devuelve. La brecha real no es «2 de 31» sino **0 de 31** mientras el linaje sea candidato.

## 5. Límites que siguen intactos

`COMMON_CORE_RUNTIME_AUTHORITY = False`. Piloto con residentes **pospuesto**. `demo-estable` **intacta**. Ningún
registro sellado reescrito. Ninguna prueba relajada. Nada validado clínica ni educativamente.
