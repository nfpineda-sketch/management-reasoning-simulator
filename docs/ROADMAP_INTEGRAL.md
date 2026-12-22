# Roadmap integral: línea clínica y línea curricular

**Fecha:** 2026-12-22 (actualizado; cuerpo del 2026-12-20) · **Rama de desarrollo:** `phase-3-runtime-integration`
(y `clinical-encounter-v0.13` para la app de desarrollo; `phase-3-defect-closure` para el cierre de defectos D0–D7;
`phase-3-curriculum-generation` para el currículo multiespecialidad y la generación de oportunidades) ·
**Decisiones:** FD-MANDATE-01 a 13, FD-3B-01 a 07, FD-CT-01 a FD-CT-23, FD-ARRCOMP-01 a 09, FD-DEFECT-01 a 09,
FD-CURR3-01 a 19 · **Deuda viva:** `TD-168` a `TD-181` y `TD-250` a `TD-253`.

> **Enfoque vigente desde el 2026-12-20 (encargo docente).** La prioridad es **identificar, resolver y cerrar
> problemas** mientras se amplían las capacidades del simulador. Cada problema lleva los seis campos del encargo —
> defecto, solución, criterio de aceptación, evidencia, limitaciones residuales y estado— y vive en
> `docs/REGISTRO_DEFECTOS_D0_D7.md`. Dos reglas nuevas que se suman a las dos de abajo:
>
> 3. **Un análisis de sensibilidad tiene que conducir a una decisión concreta.** Un estudio que no cambia ninguna
>    decisión no se repite. (Ejemplo ya aplicado: el techo metabólico respiratorio quedó **cerrado** —no hay nada
>    que calibrar— en vez de volver a medirse.)
> 4. **Las certificaciones son obligatorias para promover un candidato, y corren de forma asíncrona:** no detienen
>    las tareas independientes.

Qué es este documento: el mapa de **las dos líneas** y de lo que cada una espera de la otra. No autoriza nada; las
autorizaciones vivas están en el Decision File y en `CLAUDE.md`.

**Las dos reglas que gobiernan el mapa** (FD-MANDATE-12 y 13, reafirmadas por el encargo del 2026-12-19):

1. Las dos líneas avanzan **en paralelo**. El desarrollo curricular **no desplaza** al clínico, y el clínico no
   espera al curricular.
2. Un punto de control es **trazabilidad y aceptación**, no un alto del desarrollo. Se detiene lo que depende de
   una decisión docente concreta; lo demás sigue.

---

## 1. Estado de las dos líneas, de un vistazo

| | Línea clínica (integración fisiológica) | Línea curricular (competencias y evidencia) |
|---|---|---|
| **Dónde está** | Etapa **3B**: E1, E2 y E3 **entregados**; **E4 ABIERTA el 2026-12-19** y esperando la revisión humana (`docs/PHASE3_GI_E4_REVIEW_RUNBOOK.md`). Desde el 2026-12-20, **siete de los ocho defectos D0–D7 resueltos experimentalmente** en `phase-3-defect-closure` (118 pruebas focalizadas, 0 fallas) | Marco de Urgencia **con su paquete de revisión**; Interna/Hospital con sus documentos recopilados sin verificar y, desde el 2026-12-20, **la entrada de verificación como datos** (`curricular_intake.py`), que desbloquea la forma de entrega; proceso de generación de casos **diseñado** |
| **Qué la bloquea** | La revisión humana de las veinte trayectorias sigue en cero. De los defectos: la **maldistribución regional** (D5) y la **regla logística heredada de la endoscopia** (D6) son lo único que queda abierto por falta de decisión, no de trabajo | Nada bloquea el desarrollo. Lo que espera decisión: las dos aprobaciones del marco, **cuál** de los cinco documentos de la segunda especialidad se verifica y quién, la política de retención |
| **Quién la desbloquea** | Personas docentes, en la *Faculty Trajectory Review* | Personas docentes, en el grupo de decisiones de la §4 |
| **Qué avanza mientras tanto** | El **cierre de defectos** (`docs/REGISTRO_DEFECTOS_D0_D7.md`): déficit de volumen declarado, vía ácido-base encendida, consciencia común respondiendo, control de la fuente demostrado y fenotipos con variante explícita. La **revisión preliminar de IA** está hecha (`docs/PHASE3_GI_E4_AI_PRELIMINARY_REVIEW.md`, que **no** sustituye la humana), el conjunto quedó **reparado** antes de la revisión (FD-E4-05) y E5/E6/E7 están **preparados** sin adelantarse (`docs/PHASE3_STAGE_3B_E5_E6_E7_PREPARATION.md`) | El flujo de especialidades, el marco de adaptabilidad, las propuestas de casos |

---

## 2. Línea clínica: dónde está y qué sigue

Fuente: `docs/PHASE3_STAGE_3B_PLAN.md` §6.

| Entregable | Estado |
|---|---|
| E1 · plan, mandato y candidatos preservados | **Hecho** (FD-P3-312) |
| E2 · trayectorias multivariable de los diez caminos sobre los dos casos | **Hecho** (FD-3B-01: 20 trayectorias) |
| E3 · once invariantes de coherencia | **Hecho** (FD-3B-02: 0 violaciones) |
| E4 · paquete único de revisión docente | **ABIERTA** (FD-E4-01 a 04): el lanzador aterriza en ella con las cuatro retenciones anteriores liberadas; la comparación entre motores pasó a **después** del bloqueo, y las seis decisiones van en un paquete único con las trayectorias que afecta cada una. **La revisión humana no se hizo** |
| **D0–D7 · cierre de defectos** | **2026-12-20:** D0, D1, D2, D4 y la parte de volumen de D5 **resueltos experimentalmente**; D2 bis (techo metabólico) y D3 (intercambio gaseoso) **cerrados**; D6 demostrado con su regla heredada **abierta**; D7 **conservado a propósito**. 118 pruebas focalizadas, 0 fallas, sin tocar `clinical_core/`, el lector ni la autoridad. Registro: `docs/REGISTRO_DEFECTOS_D0_D7.md` |
| D0+D1+D2 · estado de llegada conjunto | **Hecho, nada elegido** (FD-E4-33 a 36): región no vacía y estrecha —6 y 12 vectores de 162—, el lactato **no** determina la deuda, y la reserva cronotrópica identificada como la palanca por paciente que falta |
| D4 · fuente única y mecanística de consciencia | **En cola** (FD-E4-27): exige decidir cuál lectura, y la actual del mecanismo compartido **no se da por correcta** |
| D5 · respuesta del gasto a precarga, poscarga, contractilidad y tono | **En cola** (FD-E4-28): sin establecer que el vasopresor baje el gasto, y sin usar el motor heredado como referencia |
| D6 · control de la fuente: hemostasia exitosa, parcial, fallida, resangrado y recuperación | **En cola** (FD-E4-29): con literatura específica de hemorragia digestiva y separando logística de fisiopatología |
| D7 · pérdida de sangre dependiente de la presión | **Pendiente, limitación declarada** (FD-E4-30) |
| E5 · promoción a autoridad de desarrollo de lo que la revisión acepte | **No iniciado**: depende de E4. **Preparado** (FD-E4-19): las seis exigencias de una promoción y el orden por variable; medido que la **frecuencia cardíaca no es promovible por declaración** (FD-E4-17) |
| E6 · retirada del ocultamiento por expresiones regulares y del acoplamiento heredado | **No iniciado**: depende de D4, no sólo de E5. **Preparado**: inventario exacto de las cinco superficies de `gi_pilot.py` y constatación de que `test_gi_pilot.py` ya las cubre en los dos estados |
| E7 · punto de control de la etapa | **No iniciado**: depende de E5 y E6. **Preparado**: borrador de las trece limitaciones que quedarían, con su estado propuesto |

**Hallazgo que reordena la etapa** (FD-E4-11 a FD-E4-17, de la revisión preliminar): la divergencia de transfusión
tiene **una sola causa aguas arriba** —los dos casos no declaran severidad de llegada, así que la deuda de oxígeno
compartida vale cero y cuatro hallazgos quedan clavados en su valor de llegada— y **la sala no es la referencia**: el
motor heredado muestra FR 17 y relleno 2,5 s con el sangrado no controlado. Se propone una decisión **D0** aguas
arriba de D1, D2 y el lactato, y una **D7** por la pérdida de sangre independiente de la presión.

**Hallazgo vivo de la etapa** (FD-3B-03): la divergencia entre motores **es una divergencia de transfusión**. Sin
tratar, los dos motores casi coinciden; al transfundir se separan en FC, FR y relleno capilar. Las seis decisiones
clínicas que la etapa necesita están agrupadas en `docs/PHASE3_GI_STAGE_3B_DECISIONS.md`, cada una con su
consecuencia clínica.

**Lo que esta línea no hace hoy:** no inicia el piloto, no despliega para residentes, no amplía autoridad fuera de
la excepción acotada de GI, y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

---

## 3. Línea curricular: dónde está y qué sigue

| Capa | Estado |
|---|---|
| Registro determinista del encuentro, sin IA (`clinical_trace.py`) | **Hecho** (FD-CT-01 a 11) |
| Observable en el simulador: residente y docente, sin IA (`clinical_trace_view.py`) | **Hecho** (FD-CT-12) |
| Persistencia de las tres capas, escritura única e idempotente (`clinical_trace_store.py`) | **Hecho** (FD-CT-17) |
| Puente currículo ↔ registro, con sus huecos (`curricular_sources.py`) | **Hecho** (FD-CT-14) |
| Comportamiento por comportamiento y los cuatro estados (`curricular_behaviors.py`) | **Hecho** (FD-CT-18) |
| Flujo de seis etapas para un documento oficial (`curricular_program.py`) | **Hecho** (FD-CT-19) |
| **Marco de referencia: Medicina de Urgencia** (`curricular_registry.py`) | **Hecho** (FD-CT-21): 11 competencias, 33 comportamientos, niveles 1–3. Consolidado el 2026-12-21: **29 vinculados y 4 huecos**, cada hueco con su motivo declarado |
| **Prueba de adaptabilidad: Medicina Interna / Hospital Medicine** | **Hecha como prueba** (FD-CT-21): declarada **provisional**, su documento oficial **no se ha obtenido ni verificado**, y por eso **no puede leer la evidencia de ningún encuentro real** |
| Propuesta de caso determinista, sin IA (`propose`) | **Hecho** (FD-CT-22): especificación, no caso |
| **Paquete de revisión del marco de Urgencia**, con las dos aprobaciones separadas | **Hecho** (FD-EM-01 a 03): `docs/PHASE3_EM_FRAMEWORK_REVIEW_PACKAGE.md` |
| **Documentos de Interna / Hospital Medicine recopilados**, ninguno verificado | **Hecho** (FD-IM-01 a 03): cinco documentos con versión y enlace, **sin** localización de competencias; propuesta de mapeo con las columnas vacías a propósito |
| **Proceso de generación de casos** como máquina de estados con sus validaciones | **Hecho** (FD-CASE-01): `case_pipeline.py`; la **generación** sigue sin autorizar |
| **El currículo orienta y no coteja**, comprobado en las dos direcciones | **Hecho** (FD-CURR3-01 a 06): cuatro manejos razonables distintos dan 3/3 comportamientos en tres competencias con 4 secuencias de órdenes, y el mismo manejo sin razonamiento expresado cambia dos de los tres. 0 de 4 signos de cotejo (4 de 4 en el control positivo). Hallazgo: la degeneración real es la **contraria** (`TD-250`) |
| **Las seis etapas, separadas por el código** | **Hecho** (FD-CURR3-07 a 10): nada por omisión, una decisión que nombre la etapa, sin saltos, y tener las anteriores **no** concede la siguiente. **Ninguna concedida** para ningún programa; hallazgo `TD-251` |
| **Tres especialidades con un solo motor y una sola observación** | **Hecho** (FD-CURR3-17 a 19): 10 módulos compartidos, **0** ramifican por especialidad; hallazgo: Interna y Hospital Medicine comparten declaración y sus documentos no (`TD-252`) |
| **Plano de oportunidad: de una competencia a un encuentro** | **Hecho** (FD-CURR3-11 a 16): las dos prohibiciones son excepciones; 132 planos, 11 completos, 121 incompletos por una sola razón (`TD-253`). Se detiene **antes de escribir el caso** |
| Huella de build legible sin autenticación | **Hecho** (FD-CT-20) |
| Generación de la narrativa del caso | **No iniciada**: usa un modelo de lenguaje y es un paso aparte, no autorizado |
| Validación clínica de un caso propuesto | **No iniciada**: va antes de que cualquier caso llegue a un residente |

### 3.1 Qué falta para «cualquier programa»

El objetivo es incorporar el documento curricular oficial de **cualquier** programa, elegir competencias y niveles,
y generar propuestas de casos. Lo que queda, en orden:

1. **Obtener y verificar** el documento oficial de la segunda especialidad (hoy la de Interna / Hospital Medicine
   es una muestra declarada, no un currículo). Verificarlo es trabajo humano: alguien lee el documento y registra
   organización, versión, URL, fecha y convención de páginas.
2. **Afinar la vinculación** de los 8 comportamientos de Urgencia que ningún campo del registro alcanza, y decidir
   qué mecanismo clínico haría falta para cada uno.
3. **Aprobar un marco** para que su lectura pueda mostrarse en pantalla (hoy no se muestra ninguna).
4. **Autorizar el paso de generación** de casos, con su validación clínica previa al uso.

---

## 4. Dependencias entre las dos líneas

| Dependencia | De qué depende | Consecuencia |
|---|---|---|
| **Mecanismos clínicos que faltan** para observar un comportamiento | de la línea clínica: la fisiología que el núcleo común modele | los **4** huecos que quedan en Urgencia son la **entrada** del análisis de mecanismos, y ninguno de los cuatro espera fisiología: dos esperan una decisión sobre la reflexión posterior y dos, que el encuadre entregado llegue al registro; no bloquean nada de lo demás |
| **Propuestas de casos** en una familia | de la familia que la línea clínica ya modela (`clinical_cases.FAMILIES`) | hoy hay doce contextos clínicos; cada familia que 3B complete amplía el catálogo de contextos |
| **Lectura curricular de un encuentro** | del registro determinista, que ya existe | **ninguna**: la línea curricular no espera a 3B para leer encuentros |
| **E5 y E6 de la línea clínica** | de la revisión docente humana de E4 | la línea curricular **no** espera a E4 |
| **Piloto con residentes** | de `TD-168`, de la decisión docente de iniciarlo y de la política de retención | pospuesto, no cancelado; sus dos candidatos están preservados por SHA |
| **Mostrar una lectura curricular en pantalla** | de aprobar un marco | la pantalla docente muestra hoy el **registro**, no una interpretación |
| **Que un contexto clínico ofrezca oportunidades auténticas demostradas** | de que la línea clínica corra y revise **trayectorias alternativas** en esa familia | hoy sólo la hemorragia digestiva: **121 de 132** planos de oportunidad quedan incompletos por eso y por nada más (`TD-253`). Es la palanca más barata que la medición encontró, y **no** exige fisiología nueva |

---

## 5. Decisiones agrupadas que esperan aprobación docente

**A · Currículo** (lo que desbloquea la línea curricular)

1. **Aprobar el marco de Medicina de Urgencia** como marco de lectura, sabiendo que su lectura no puntúa ni evalúa.
2. **Si la lectura curricular se muestra en pantalla**, a quién y en qué momento.
3. **Quién verifica** el documento oficial de la segunda especialidad y lo registra como fuente.
4. **Afinar la vinculación** comportamiento ↔ campo del registro: hecho para cuatro de los ocho huecos el 2026-12-21; los **4** restantes necesitan una decisión, no una frase (`docs/PHASE3_CURRICULAR_INFRASTRUCTURE.md` §6).
   - **La regla de combinación de un vínculo con varios campos** (`TD-250`): si exige evidencia en todos los
     campos vinculados, si un comportamiento puede quedar vinculado **sólo** al libro de órdenes, y cómo se emiten
     los conteos sucesores. La alternativa está **medida y no adoptada**.
   - **Reconciliar el campo `approval` con la escalera de las seis etapas** (`TD-251`).
   - **Separar Medicina Interna de Hospital Medicine**, o declarar que la verificación de un documento vale sólo
     para su especialidad (`TD-252`).

**B · Datos y registros**

5. **Política definitiva de retención** de representaciones e interpretaciones (**pendiente por indicación
   expresa**); con ella, si se guardan interpretaciones de marcos no aprobados y la exportación de estas capas.
6. **Relleno retroactivo** de representaciones para encuentros cerrados antes del contrato.

**C · Clínica**

7. **La revisión humana de E4** (veinte trayectorias de GI): es lo único que desbloquea E5, E6 y E7.
8. Las **seis decisiones clínicas** de `docs/PHASE3_GI_STAGE_3B_DECISIONS.md`, agrupadas con su consecuencia.

**D · Piloto**

9. **Iniciar el piloto con residentes** (**pendiente por indicación expresa**), que además exige `TD-168`.
10. **Autorizar el paso de generación** de casos y su validación clínica previa.

---

## 6. Lo que no cambia mientras tanto

- `COMMON_CORE_RUNTIME_AUTHORITY = False`; la autoridad viva sigue acotada a la presión de GI y al control manual
  de norepinefrina en desarrollo.
- El lector, `clinical_core/`, los baselines y los registros sellados no se tocan.
- Ningún marco curricular está aprobado y ninguna lectura curricular se muestra.
- El piloto con residentes sigue pospuesto y nada se despliega para residentes.
