> ## ⚠ CORRECCIÓN DEL 2026-12-29: **NO HAY NINGÚN CÍRCULO. ESTE DOCUMENTO SE EQUIVOCABA.**
>
> Lo que sigue se conserva **entero y sin reescribir**, porque es la procedencia del error, pero su tesis central es
> **falsa** y queda retirada. Los hechos, medidos después:
>
> | corrida | resultado |
> |---|---|
> | las tres archivos **sin** vista previa | 50 fallas + 26 errores |
> | los mismos **con** `MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_7` y `-p test_core_certification_preview` | **227 aprobadas, 1 omitida, 0 fallas** |
>
> **La arquitectura de tres etapas que el mandato pide YA EXISTÍA** (`test_core_certification_preview.py`, un plugin
> de pytest explícito, y el input `vista_previa` del workflow). No «dejó de resolver la circularidad»: **yo lancé la
> certificación sin pasarla**. Las 78 mediciones **no hay que tocarlas**, y la salida A que recomendé habría sido un
> trabajo inútil sobre pruebas que funcionan.
>
> Lo que sí era real: **dos defectos** de la apertura de la séptima enmienda, ya reparados, y
> **la regla de operación** de que una certificación de un candidato se lanza SIEMPRE con `vista_previa`.
>
> El detalle está en `docs/PHASE7_CERTIFICATION_THREE_STAGES.md`.

# El círculo: certificar exige que la autoridad abra, y la autoridad no abre sin certificar

*2026-12-29. Hallazgo central de la jornada, medido sobre el run `52474889545` y **reproducido localmente con
cifras idénticas**.*

## 1. Lo que pasó, con las cifras de los cuatro fragmentos

| fragmento | segundos | archivos | pruebas corridas | fallas | errores |
|---|---:|---:|---:|---:|---:|
| 0 | 11 692 | 29 | 745 | **3** | 0 |
| 1 | 12 010 | 31 | 637 | **4** | 0 |
| 2 | 10 957 | 30 | 909 | **52** | **26** |
| 3 | 5 400 | 2 | 0 | 0 | 0 |

Manifiesto completo: **3012** pruebas; corridas **2291**. **Los cuatro** fragmentos fallaron y **los cuatro**
dejaron archivos sin terminar.

**Corrección de lo que escribí en 15.7-bis y 15.7-ter.** Dije «falló por tiempo, no por fisiología». Eso es cierto
**sólo del fragmento 3**, y **falso del run entero**: los otros tres corrieron unas tres horas cada uno y
acumularon **59 fallas y 26 errores** reales.

## 2. La causa, medida y no supuesta

Reproducido en esta máquina con CPython 3.11.18 sobre los tres archivos que el fragmento 2 nombra:

```
52 failed, 143 passed, 26 errors in 26.38s
```

**Las mismas 52 y los mismos 26.** No es la plataforma, no es el runner, no es el tiempo.

La cadena causal, verificada paso a paso:

1. `PHASE2_AMENDMENT_7` es **`CANDIDATE`**;
2. la compuerta exige `active_core_certified` y **no concede** (`FD-HALT-01`);
3. sin concesión **no se crea el sitio de autoridad**, así que `self.site` queda en `None`;
4. `test_phase3_ne_authority.py:128` hace `self.site.halted` → **`AttributeError: 'NoneType' object has no
   attribute 'halted'`**, y con él caen 52 pruebas y 26 errores.

## 3. Por qué es un círculo y no una lista de defectos

- **Certificar** exige que el nivel 2 pase, y el verificador **cuenta esas 52 fallas y 26 errores como fallas**.
- **Que pasen** exige que la compuerta conceda.
- **Que la compuerta conceda** exige que el núcleo activo esté **certificado**.

Es decir: **la séptima enmienda no puede certificarse mientras no esté certificada.** No es una paradoja retórica:
es el estado real del árbol, y explica por qué **cuatro** certificaciones seguidas han fallado esta jornada sin que
ninguna fuera por fisiología.

Que antes no se notara tiene explicación: con la Enmienda 5 **promovida**, la compuerta concedía y estas pruebas
pasaban. `test_l5` lo documenta en su propio comentario (`FD-A5-PROMO-01`). Abrir la sexta y la séptima devolvió el
linaje a `CANDIDATE` y con él estas 78 mediciones a rojo.

## 4. Lo que NO es

- **No es un fallo del trabajo delegado.** Su barrido cubrió los archivos de su encargo y los dejó verdes; estos
  —`test_phase3_ne_authority.py`, `test_phase2_amendment_3_lineage.py`, `test_phase2_amendment_4_lineage.py`— no
  estaban en él. Su «queda una sola roja» era cierto **de su alcance**, no del árbol.
- **No es un defecto de la fisiología.** Ninguna de las 78 habla de fisiología: todas hablan de la compuerta.
- **No se arregla con tiempo ni con reparto.** El fragmento 3 sí es tiempo (`TD-615`), pero es **otro** problema, y
  resolverlo no mueve estas 78.

## 5. La decisión, que no tomo

Hay al menos tres salidas, y elegir entre ellas es **decisión arquitectónica del propietario**:

| salida | qué implica | riesgo |
|---|---|---|
| **A. Las pruebas de autoridad leen el estado del linaje** y, con un núcleo candidato, afirman que la compuerta **no** concede en vez de ejercitar el sitio | ninguna garantía se pierde: siguen midiendo la compuerta, pero en la dirección que corresponde al estado real | hay que revisar 78 mediciones una a una; es trabajo, no riesgo |
| **B. Promoción provisional durante la certificación**: el candidato se promueve, se certifica y se revierte si falla | la certificación mide lo que será el estado final | una promoción reversible **toca** la condición que protege la compuerta; habría que probar la reversión byte a byte |
| **C. La certificación acepta esas 78 como esperadas** mientras el linaje sea candidato | es lo más barato | **lo descarto**: es exactamente «relajar pruebas para obtener verde», y el mandato lo prohíbe |

**Recomiendo A.** Es la única que no toca ni la compuerta ni el contrato de certificación, y además corrige de raíz
el acoplamiento que `TD-614` ya había detectado en una sola prueba: hoy **78 mediciones** oscilan con cada
enmienda que se abre, y eso es deuda estructural, no una incidencia de esta jornada.

## 6. Lo que esta línea NO hizo

No tocó ninguna de las 78 pruebas, ni la compuerta, ni la concesión, ni `clinical_core/`, ni el lector, ni ningún
registro sellado. No relajó nada. No certificó nada. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
