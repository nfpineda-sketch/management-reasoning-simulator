# Punto 5: el estado técnico real de las Enmiendas 6 y 7

*2026-12-29. Medido sobre el árbol vivo de `clinical-encounter-v0.13`, no leído de un informe.*

## 1. El linaje, con el estado que cada miembro declara

| # | miembro | estado |
|---|---|---|
| 0 | `PHASE2_CLOSURE` | `RECORD_NOT_BOUND_TO_THE_LINEAGE` (el cierre no es una enmienda) |
| 1–5 | `PHASE2_AMENDMENT_1` … `_5` | **`CERTIFIED`** |
| 6 | `PHASE2_AMENDMENT_6` | **`CANDIDATE`** |
| 7 | `PHASE2_AMENDMENT_7` | **`CANDIDATE`** (núcleo activo) |

## 2. Qué evidencia corresponde exactamente a cada candidato

- **Enmienda 7**: su registro declara evidencia —la medición `docs/PHASE7_CONSCIOUSNESS_RECOVERY_FINDING.md` y sus
  arneses— pero **ningún candidato inmutable**: nadie la ha certificado sobre un commit fijo.
- **Enmienda 6**: su registro **no declara evidencia en absoluto** (`evidence: None`) ni candidato. Es la más
  desatendida de las dos.

**Ninguna de las dos tiene, hoy, una certificación ligada a un candidato inmutable.** Ésa es la respuesta exacta al
punto 5: no hay verificaciones «superadas» que recuperar, porque no hubo ninguna que completara su ciclo.

## 3. La pregunta estructural que esto abre, medida antes de suponerla

¿Puede la séptima certificarse mientras la sexta sigue candidata? **Sí.** El veredicto del linaje mira **sólo el
núcleo activo**:

```
{'historical_closure_verifies': True, 'active_core_in_lineage': True,
 'active_core_certified': False, 'active_core_recomputes': True, 'ok': False,
 'active_core': 'PHASE2_AMENDMENT_7', 'status': 'CANDIDATE'}
```

No existe ninguna condición que exija que **todos** los miembros estén certificados, y la sexta candidata **no
bloquea** la certificación de la séptima. Lo comprobé antes de que la corrida terminase, para no atribuirle después
una causa que no tiene.

## 4. La ambigüedad que quedará, y mi recomendación

Cuando la séptima se certifique, la sexta quedará marcada `CANDIDATE` **para siempre**, aunque su contenido esté
dentro del árbol certificado y se reconstruya desde él en cada verificación.

**Recomiendo dejarla `CANDIDATE`, y decirlo en su registro.** Razón: certificar significa «este candidato inmutable
pasó la verificación completa», y la sexta **nunca tuvo esa corrida**. Marcarla certificada afirmaría una corrida
que no existió, que es justo lo que el proyecto prohíbe. Lo que sí está probado de ella —su contenido, su reversión
byte a byte, su reconstrucción— lo garantiza la séptima, y conviene que su registro lo diga con esas palabras, para
que dentro de seis meses nadie lea su `CANDIDATE` como un olvido.

Es una decisión de **registro**, no de fisiología, y queda **abierta**: no la he aplicado.

## 5. Lo que esta línea NO hizo

No tocó ningún registro, ni `clinical_core/`, ni la compuerta, ni las concesiones. No certificó ni promovió nada.
