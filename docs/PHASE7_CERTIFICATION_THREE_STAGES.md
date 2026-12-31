# TD-616 resuelto: la arquitectura de tres etapas ya existía, y la certificación se lanzó sin usarla

*2026-12-29. Cierra `TD-616` y retira la tesis del «círculo» de `docs/PHASE7_CERTIFICATION_DEADLOCK.md`.*

## 1. La pregunta exacta

¿Por qué la certificación de la Enmienda 7 falla con 52 fallas y 26 errores en las pruebas de autoridad, si el
candidato es correcto?

## 2. La respuesta, medida

**No hay circularidad.** La infraestructura que el mandato pide —tres etapas: proteger al candidato, verificarlo
funcionalmente bajo una vista previa explícita, confirmarlo después sin ella— **ya estaba construida**:

| pieza | dónde |
|---|---|
| el plugin explícito de pytest | `test_core_certification_preview.py` |
| la bandera | `MRS_CORE_CERTIFICATION_PREVIEW=<versión>` |
| el input del workflow | `vista_previa` → `.github/workflows/verificacion.yml:382` |
| el control negativo por prueba | el marcador `real_core_lineage` |

Está bien diseñada, y conviene decir por qué: la vista previa **sólo** hace que un estado `CANDIDATE` **de la única
versión nombrada** se lea `CERTIFIED`; no inventa una entrada del linaje, no liga un registro a un digesto que no
declara, no repara un cierre roto, y **las otras nueve condiciones de la compuerta se evalúan igual**. Hay que
pedirla **dos veces** (la bandera y el plugin en la línea de órdenes), ningún módulo del runtime la lee, y
`conftest.py` no la carga: nada fuera de una corrida de pruebas que la nombre puede previsualizarse.

**La causa real del fallo es de operación: la certificación `52474889545` se lanzó sin `inputs[vista_previa]`.**
Fue mi error, no un defecto del proyecto.

## 3. Las tres etapas, medidas hoy

| etapa | corrida | resultado |
|---|---|---|
| **A · protección del candidato** | las tres archivos **sin** vista previa | **50 fallas + 26 errores**: el candidato **es rechazado** |
| **B · verificación funcional** | los mismos **con** vista previa de `PHASE2_AMENDMENT_7` | **227 aprobadas, 1 omitida, 0 fallas** |
| **C · confirmación posterior** | pendiente: se corre **tras** promover, sin vista previa | no ejecutada todavía |

**El rechazo de la etapa A es por la condición correcta**, comprobado leyendo la compuerta y no suponiéndolo:

```
condiciones rotas: ['authority_flag', 'phase2_digest']
  the live common core PHASE2_AMENDMENT_7 is not a certified member of the core lineage: CANDIDATE
```

`phase2_digest` es la condición del linaje; `authority_flag` es de configuración del proceso. **Ninguna** es un
defecto fisiológico, de reconstrucción o de linaje, que es lo que el mandato pedía descartar.

## 4. Las dos fallas que SÍ eran reales, clasificadas una a una

El mandato pedía no presuponer una causa común. No la tenían: con la vista previa puesta quedaron **2** fallas, y
son **dos defectos distintos de la apertura de la séptima enmienda**.

### 4.1 `test_no_runtime_module_enters_the_closure_view` — enumeración escrita a mano

La guarda prohíbe que un módulo del runtime nombre `closure_view`, y exime a los módulos de enmienda, que la usan
legítimamente para reconstruir el cierre. La exención era una **tupla literal** de `amendment_1.py` a
`amendment_6.py`: al abrir la séptima, la guarda cayó sobre `clinical_core/amendment_7.py`, que no es un módulo del
runtime sino otro miembro del linaje.

**Reparado derivando la exención del linaje**, no añadiendo el nombre a la lista —que es lo que el mandato prohíbe
expresamente—. La propiedad protegida se comprobó intacta con un control: `amendment_7.py` queda exento porque está
en `CORE_LINEAGE`; un `amendment_99.py` que **nadie declare** en el linaje **sigue cayendo** bajo la guarda.
La Enmienda 8 ya no romperá esta prueba.

### 4.2 `por_forma == esperados` — faltaba el archivo de linaje de la séptima

Esa guarda ya estaba bien hecha: **deriva del linaje** un archivo de linaje por miembro. La séptima entró en
`CORE_LINEAGE` y su archivo no se escribió, así que la guarda cayó, **correctamente**, sobre su propia ausencia.

**Reparado escribiendo `test_phase2_amendment_7_lineage.py`** (8 pruebas), con el patrón de la sexta: resuelve su
entrada **por nombre** y no por posición, lee el estado de **su registro** y no de una constante, recomputa el
digesto vivo, reconstruye las seis anteriores y el cierre histórico, y comprueba que el campo nuevo está `None` por
omisión y que la etapa **no introduce ninguna magnitud**. No es un archivo que calle la guarda: afirma el linaje.

## 5. La regla de operación que faltaba

**Una certificación de un candidato se lanza SIEMPRE con `vista_previa`**, nombrando la versión que se certifica:

```
-f "inputs[vista_previa]=PHASE2_AMENDMENT_7"
```

Sin ella, la corrida mide la **etapa A** (que el candidato se rechaza) y cuenta como fallas las pruebas funcionales
que no pueden correr: es decir, informa rojo por diseño. Con ella, mide la **etapa B**. Las dos son necesarias y
**no son la misma corrida**.

## 5bis. La etapa C, escrita: qué hay que regenerar al promover

*[2026-12-31, `TD-868`. El mandato lo pide expreso: «Incluye expresamente la actualización de
`docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md` cuando se promueva la Enmienda 7». Va **aquí**, en el runbook, y no en la
memoria de nadie, porque la etapa C es la corrida que se hace **después** de promover y es el único momento en que
esto se puede comprobar.]*

**Por qué hace falta, medido y no supuesto.** `docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md` es un **indicador dinámico**
cuya fuente es **el linaje del núcleo**: su generador consulta el soporte de tono común y hoy publica, literalmente,
`ShadowFailure(… 'the live common core PHASE2_AMENDMENT_7 is not a certified member of the core lineage: CANDIDATE …')`.
En el momento en que la Enmienda 7 deje de ser `CANDIDATE`, esa frase deja de ser cierta y el documento queda
desincronizado de su generador **sin que nada lo toque**. No es una posibilidad teórica: la comprobación byte a byte
que lo guarda (`test_phase3_next_family_opportunity.py`) se pondría roja en la etapa C.

**El paso.** Tras promover, y **antes** de dar la etapa C por buena:

```
python3.11 -c "import test_derived_documents_analysis as d; print(d.al_promover())"   # dice qué regenerar y por qué
python3.11 -c "import test_derived_documents_analysis as d; print(d.regenerar_todos())"
```

La lista no está escrita a mano: `al_promover()` la deriva del censo de documentos derivados, de modo que si algún día
otro documento pasa a depender del linaje, aparece solo. `regenerar_todos()` **conserva** las mediciones selladas y
**no** las reescribe, que es lo que separa este paso de una reescritura retrospectiva.

**Lo que este paso NO es.** No promueve nada, no certifica nada y no autoriza la promoción: es lo que hay que hacer
**si** una decisión docente la autoriza. Regenerar un indicador dinámico no es tocar un registro sellado, y la
distinción está medida en `docs/PHASE14_VERIFICATION_BLOCKS.md` §3.

## 6. Lo que esta línea NO hizo

No tocó ninguna de las 78 mediciones de autoridad; no tocó la compuerta, las concesiones, las instantáneas,
`clinical_core/`, el lector, `validation/`, los baselines ni ningún registro sellado. No relajó ninguna prueba: las
dos reparaciones **conservan** lo que cada guarda protegía, y una de ellas lo refuerza. No certificó nada:
`PHASE2_AMENDMENT_7` sigue `CANDIDATE` y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
