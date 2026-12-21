# Ciclo de certificación de la Enmienda 5 — informe consolidado

**Estado al 2026-12-21.** La Enmienda 5 sigue **CANDIDATE**. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
El piloto con residentes sigue **pospuesto**. Este documento se actualiza mientras el ciclo avanza; lo que
dice *medido* se midió, y lo que no, lo dice.

## 1. Qué destapó la certificación

La certificación de nivel 3 de `966d50a` (con la vista previa `PHASE2_AMENDMENT_5`) llegó a **151 de 658
archivos** antes de que un reinicio del contenedor la detuviera: **6111 pruebas, 81 fallas, 15 errores en 15
archivos**. Esos 15 estaban en **verde con 0 fallas** en la certificación de la Enmienda 4 (627 archivos,
15 558 pruebas, 0 fallas, 102 omitidas), de modo que eran **regresiones de este ciclo**, no fallos previos.

Sus cifras están selladas en `docs/revision/CERTIFICATION_RUN_966D50A_SUPERSEDED.json` (clase `VERSIONED`,
indexado), como evidencia de **ese** candidato y no como una certificación: quedó incompleta a propósito y
**no se relanza**.

## 2. Las seis causas, todas medidas

| # | Causa | Cómo se vio | Reparada en |
|---|---|---|---|
| 1 | La quinta enmienda ocultaba sus tres campos de perfil pero **no** sus tres entradas del registro de parámetros, así que toda reconstrucción de un árbol anterior las filtraba | Sobre el árbol de la primera enmienda el golden daba **74 entradas frente a las 70 históricas**; tras la reparación, **71 y una sola añadida**, la suya | `acf088d` |
| 2 | `_stages()` era la lista escrita `[a1, a2, a3, newest]` y **perdió la cuarta enmienda en silencio** al llegar la quinta, con su adición ejecutable declarada | La prueba del paso de integración esperaba cinco módulos y el proceso cargaba seis | `acf088d` |
| 3 | Dos llamadores escribían `newest._hide_the_anchor_field`, nombre que pertenece a la **cuarta** enmienda | La quinta añade campos de perfil y no tiene esa función: `AttributeError` | `acf088d` |
| 4 | `test_phase3_reader_succession` importaba `amendment_4 as newest`: el nombre decía «la más nueva» y el módulo era uno fijo | `newest.closure_view()` abría la vista de la cuarta y **cuatro pruebas leían el árbol vivo creyendo leer el del cierre** | `acf088d` |
| 5 | Un doble de prueba con la firma vieja **mataba al obrero** y anulaba la garantía del candidato inmutable | `ejecutar_archivo` ganó `url_postgres`; el obrero moría con TypeError, no se ejecutaba ningún archivo y la prueba informaba el candidato como inmutable | `094ed14` |
| 6 | Las concesiones vivas ligaban la cuarta enmienda mientras el núcleo activo era la quinta | La autoridad de desarrollo no armaba: `site is None`, 60 mediciones rojas | `281098f` |

Las causas 2, 3 y 4 son **el mismo defecto que nombra TD-185**: un literal que dice «la etapa más nueva».
Se resolvieron con una indirección por el linaje (`test_core_stage.stages()` y
`anchor_fields_as_before()`), de **alcance explícito** —sólo las etapas que declaran `NEW_ANCHOR_FIELD`,
cada una con su propia función y exactamente una— y con cuatro controles negativos: sin ocultador falla
cerrado, con dos también, sin ninguna etapa de anclas también, y ocultar un ancla no puede ocultar de paso
un campo del perfil.

## 3. Dos guardas existentes atraparon errores propios

Ninguna de las dos se tocó para que pasara:

- **`test_phase3_grant_supersession`** rechazó la primera redacción de la concesión V8. Un re-ligado que
  **no cruza de miembro** es una reparación del mismo candidato y no puede declarar fisiología nueva: su
  `successor_physiology` debe empezar por `"none:"`, que es la forma que ya usaban las dos reparaciones
  anteriores.
- **`test_every_import_time_copy_of_a_live_listing_is_declared_by_the_stage`** halló que recortar el
  registro **por nombre de atributo** dejaba fuera los alias. `PARAMETERS` en varios módulos del paquete y
  `_PARAMETERS` en el de la primera enmienda son el **mismo objeto**, de modo que el listado decía dos cosas
  según por dónde se lo pidiera. Ahora se recorta una vez y se reapunta **por identidad**.

## 4. El digesto y las concesiones

Reparar la etapa movió el digesto del núcleo sobre las **mismas 150 fuentes**. Se re-sincronizó en los cinco
sitios que lo nombran —`runtime_shadow.py`, `runtime_authority_pair.py`, `runtime_pressure_grant.py`,
`runtime_ne_grant.py` y `docs/revision/PHASE2_AMENDMENT_5.json`— y las dos concesiones vivas pasaron a una
**versión nueva**: `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V8` y
`GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V6`.

Una concesión **no se edita**: otro cuerpo es otra versión. No es una regla nueva de este ciclo —la V5 y la
V6 de presión, y la V2 y la V3 de norepinefrina, se emitieron exactamente por esto durante la Enmienda 4
(FD-A4-05 y FD-A4-12)—, y la V7 y la V5 publicadas **no se tocaron**.

Ambas son re-ligados de linaje puros: misma instantánea, mismos dos casos, mismo dominio de sólo presión,
misma ventana y mismas políticas. Siguen sin soportarse mcg/kg/min, los objetivos de PAM, la aritmética
relativa y cualquier otro vasopresor.

**Medido:** el digesto vivo coincide con el del linaje (150 fuentes), las dos concesiones vivas apuntan al
mismo, el par lo acepta, y el veredicto del linaje falla **sólo** por `active_core_certified` — que es el
estado correcto de una enmienda CANDIDATE, no un defecto.

**Hallazgo de proceso:** la concesión se emitió antes de que el digesto del candidato se asentara, y este
ciclo lo pagó dos veces. El orden correcto es cerrar las reparaciones del núcleo primero y emitir la
concesión **una sola vez** al final.

## 5. Verificación

| Conjunto | Resultado |
|---|---|
| Linaje, concesión, autoridad, evidencia, aislamiento, invariancia y arnés (19 archivos), con vista previa | **534 pasan, 2 omitidas** |
| `test_phase3_management_trace` + `_page` (las 63 mediciones), `tone_support`, `turn_review`, `turn_page` | **174 pasan, 0 fallas** |
| `test_phase3_historical_record_versioning` + `test_phase3_reader_succession` | **45 pasan** |
| `test_verificacion_executor` | **34 pasan** |
| `test_core_stage` (con los cuatro controles negativos nuevos) | **12 pasan** |
| `historical_records.index_problems` | **ninguno** |

La clase de autoridad —las 60 mediciones rojas de `turn_page`, `turn_review` y `tone_support`— está
**entera en verde** sobre el candidato reparado.

## 6. Resiliencia

El contenedor se reinició **dos veces** en esta jornada. Lo que se aprendió, ya aplicado:

- **La certificación integral corre en GitHub Actions**, no aquí: `workflow_dispatch` sobre el SHA del
  candidato, repartida en **10 fragmentos paralelos**, con los artefactos retenidos 90 días (y 365 el
  consolidado) y `revisar_salida.py` comprobando que no expongan credenciales ni datos personales. Sobrevive
  a cualquier reinicio del contenedor y no consume sus núcleos.
- **El nivel 2 local se detuvo a propósito**: el nivel 3 lo contiene, y correrlo en paralelo sólo ahogaba
  las otras líneas.
- **Los avances se publican en commits incrementales** en la rama autorizada, no al final.
- **Los resultados parciales se sellan como registro**, no como archivos de un directorio temporal.
- El ejecutor **reanuda** contra `progreso.jsonl` comprobando la huella del candidato, el entorno y el
  manifiesto: una corrida interrumpida no se repite entera.

## 7. Lo que NO cambió

Ninguna autoridad se amplió. El lector (`family_parser.py`, `active_order_context.py`) no se tocó. Los
baselines, el corpus de validación y los registros sellados no se tocaron. No hay fisiología nueva ni
parámetro elegido. Lo que ve el residente no cambió. El piloto con residentes sigue pospuesto.

## 8. Un defecto previo que la certificación habría encontrado

La línea de perfusión regional halló, y esta sesión reprodujo, un fallo **previo** en `281098f`:
`test_phase3_tone_review_records::test_c2` daba `316 == 317` porque `case_specification.py` —módulo raíz que
la línea curricular añadió el mismo día— no estaba nombrado en la tupla `newer` de esa prueba.

Ese conteo mide el código que generó un registro **sellado** del 2026-11-18, así que un módulo raíz posterior
se **declara** ahí y el registro nunca se cambia. Es el patrón que `TD-180` ya registró. Declarado con su
motivo en `0a18aa5`; medido: 17/17 en ese archivo y las tres guardas que recorren `application_modules()` en
verde.

Importaba repararlo ahora: la certificación integral de `281098f` lo habría encontrado, y queda como un
fallo **conocido y ya reparado** de esa corrida.

## 9. Líneas de desarrollo en paralelo

Cinco, cada una en su rama desde `281098f`, con la certificación integral corriendo en CI y sin tocar
`clinical_core/` salvo donde se declara.

### Perfusión regional y W4 — cerrada e integrada (`4746bc9`)

Medido sobre el código, no sobre los documentos: la fracción nutritiva **no está** en `clinical_core/` (0
apariciones; `peripheral_perfusion` sí aparece, pero siempre como el observable que el caso escribe, no como
cantidad derivada), y la maldistribución sigue clasificada `FUTURE_RESEARCH_DEBT` por la decisión 6 del cierre
de la Fase 2, de modo que **promover W4 reabre una clasificación docente**, no añade un parámetro.

El candidato nuevo `REGIONAL_DISTRIBUTION_REACH_SURVEY_V1` recorre los **nueve cursos de referencia** que el
núcleo publica y clasifica cada uno por la condición que le falta. Tres hallazgos materiales:

1. **La hemorragia digestiva queda fuera en su propio curso**, y no por falta de llenado —su déficit es el
   **mayor** de los nueve— sino porque nada vasoconstriñe. Lo que se midió antes es una propiedad **de la
   orden**, no de la familia.
2. **La única familia migrada que el término alcanza es la embolia pulmonar**, por **+1,20 %**.
3. **El suelo de la fracción no se acerca en ninguna**: en siete de los nueve vale exactamente 0,75, es decir
   un recorte plano del 25 % que por construcción no distingue familias.

Los ocho ceros son **igualdad exacta minuto a minuto**, no aproximación. Y aparece una pregunta que nadie
había formulado: **¿el llenado leído contra qué referencia?** Con lectura absoluta el término alcanza a la
embolia; con lectura relativa a la llegada del propio caso queda **inerte en las nueve, bit a bit**. El
resultado anterior es robusto a la referencia; **el alcance sobre las familias no lo es**.

Verificado: 23 pruebas sin vista previa, 3 con ella (y 3 que se saltan sin ella, que es el portón del linaje
funcionando), 50 con los cuatro archivos juntos. `clinical_core/` no se tocó y el digesto no se movió.
