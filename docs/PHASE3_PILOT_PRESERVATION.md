# Preservación de los candidatos de piloto

**Mandato docente del 2026-12-16, FD-MANDATE-01 y FD-MANDATE-08.** El piloto con residentes queda **pospuesto,
no cancelado**. Este documento fija por SHA lo que hay que poder retomar, y la condición que pesa sobre una de
las dos compilaciones.

## 1. Candidatos preservados

| Candidato | Commit | Qué es | Condición |
|---|---|---|---|
| Piloto controlado de desarrollo de GI | `ade3dc1f3f28db1a678da29c610cc13805870c7d` | El árbol que certificó el punto de control A `GI_FINAL_PILOT_CONVERGENCE_CHECKPOINT_V1` (P3-555, huella `4eecc208…`), más la fotografía de llegada (P3-556). Está en la historia de `phase-3-runtime-integration` | El piloto real **no se inició**; iniciarlo es una decisión docente |
| Primer piloto formativo | `49ee2267c40550ef263fd8a99724eb991d29c5a6` | Cabeza congelada de la rama `pilot-residents-v1`, sobre el motor heredado | **No utilizable con residentes** hasta resolver el defecto de `TD-168` |

Ambas referencias viven hoy en el repositorio remoto: la primera dentro de la historia de la rama autorizada y la
segunda como cabeza de su propia rama congelada. Ninguna de las dos se modifica.

## 2. Etiquetas: pendiente del operador

Las etiquetas anotadas se crearon en el entorno de trabajo pero **no se pudieron publicar**: el proxy de red de
esta sesión rechaza el envío de etiquetas con `HTTP 403` y sólo admite ramas. Quedan como tarea del operador,
desde un clon propio:

```bash
git tag -a gi-dev-pilot-candidate-v1 ade3dc1 -m "Candidato del piloto de desarrollo de GI (punto de control A, P3-555/P3-556)"
git tag -a pilot-residents-v1-frozen 49ee226 -m "Primer piloto formativo congelado; no utilizable con residentes hasta resolver TD-168"
git push origin gi-dev-pilot-candidate-v1 pilot-residents-v1-frozen
```

Mientras no existan, la preservación se sostiene en este documento, en la fila `FD-P3-312` del Decision File y en
la rama congelada.

## 3. La condición sobre el primer piloto formativo

El defecto y su alcance están en `TD-168`. En una frase: en esa compilación, una orden de infusión con un número
y **sin unidades** podía ejecutarse como si fuera una tasa. La barrera que lo impide se añadió después, el
2026-11-20, y **no se ha portado** a esa rama.

Por eso, antes de cualquier uso con residentes de esa compilación hay que, o bien portar la barrera y
recertificar, o bien declararla superada por el candidato que salga de la Fase 3. **Es una decisión docente y no
se toma aquí.**
