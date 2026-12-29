# Informe consolidado de la jornada nocturna del 2026-12-29

Responde a los trece apartados que pide el punto 11 del mandato. **Nada de lo que sigue es validación clínica ni
educativa.**

## 1. Estado inicial y final

| | inicio | final |
|---|---|---|
| linaje del núcleo | `PHASE2_AMENDMENT_7` (`CANDIDATE`) | **igual**: no se abrió ninguna enmienda |
| `COMMON_CORE_RUNTIME_AUTHORITY` | `False` | **`False`** |
| módulos raíz | 369 | **370** (`runtime_respiratory_view.py`) |
| casos que corren sobre el núcleo | 25 / 31 | **25 / 31** |
| observables que llegan a la app | `sbp`, `dbp`, `map` (2 casos de GI) | **iguales** |
| `COMMON_VIEW_READERS` | vacío | **vacío** |
| concesión viva | `GI_PRESSURE_..._GRANT_V11` | **igual** |
| `demo-estable` | `b3c9c58a` | **`b3c9c58a`**, intacta |

**La brecha de autoridad no se redujo**, y el informe no la presenta como reducida. Lo que sí se hizo fue
**medir exactamente por qué** no se reduce, que es el apartado 4.

## 2. Mecanismos fisiológicos integrados

**Ninguno nuevo dentro del núcleo.** La PaCO₂ y el pH **ya los calculaba** `clinical_core.derived.respiration`
(diez cantidades); lo que faltaba era publicarlos, y eso se hizo **fuera** de `clinical_core/`, en una capa que
**no lo importa siquiera**. Es publicación, no fisiología nueva.

## 3. Casos ejecutables sobre el núcleo

**25 de 31, y los seis restantes tienen tres causas distintas** (medido):

- **sin adaptador (4):** `renal_colic_34m`, `obstructive_pyelonephritis_58f`, `trauma_limb_hemorrhage_27m`, `trauma_hemothorax_41m`;
- **fuera del adaptador (1):** `pulmonary_edema_75f`;
- **rechazado por la regla de llegada (1):** `anaphylaxis_63m_betablocked`, que declara ritmo `AF` — **su bloqueo
  es correcto**, y anclarlo exige la arquitectura de ritmo, no un adaptador.

**No se añadió ningún adaptador**, porque el punto 5 dice que sumarlos no basta.

## 4. Observables y dominios efectivamente transferidos

**Ninguno nuevo.** Lo medido, que es el valor de la noche:

- `pulse_rate_bpm` **no se transfirió**: faltan la condición de que la app lo lea (`COMMON_VIEW_READERS` vacío) y un
  procedimiento de retiro verificable, y **no existe ninguna aprobación clínica** de la trayectoria del pulso, que
  el propio mandato exige;
- **la discrepancia de frecuencia de llegada quedó explicada:** `intrinsic_sinus_rate` existe y vale 80 porque es
  el **punto medio de una banda candidata de incertidumbre** que el núcleo declara «never identified», topada por
  la observada. Cuatro casos la cumplen por banda topada; **seis están bloqueados por incertidumbre declarada**, y
  ese bloqueo **es correcto**;
- **corrección de un diagnóstico mío anterior:** el canal simpático **sí existe y está conectado**
  (`sympathetic_drive` + `sympathetic_increment` + `chronotropic_reserve_bpm`), y varía entre pacientes (embolia
  0,6315; bradicardia CCB 0,4000; ACS inferior 0,1556; **asma 0,0000**). Lo que falta es **su entrada**.

## 5. Familias clínicas incorporadas

**Ninguna nueva.** Las nueve dimensiones del punto 5, medidas sobre diez familias: **cinco medidas, cuatro no
existen en ninguna familia** (interacciones entre tratamientos, complicaciones, recuperación, recaída), cada una
por una razón estructural. Dos buenas noticias: **ninguna familia se queda quieta en 60 minutos** y **la respuesta
al oxígeno es graduada en seis**.

## 6. Dependencias del motor heredado eliminadas

**Ninguna.** Y queda medido por qué: **ninguna familia es defendible en las nueve dimensiones**, así que el
heredado no puede retirarse de ninguna — lo que el núcleo no representa, el heredado no deja de sostenerlo. Ése es
el límite real del punto 8, y es una conclusión medida, no una estimación.

## 7. Certificaciones completadas

**Ninguna.** Dos siguen `in_progress` (`1e74fed`, `a9332d6`), llevan horas y son de nivel 2.

**Diagnóstico de las cuatro que fallaron antes**, que es lo que el punto 1 pedía: **no falla ninguna prueba por
fisiología**. Falla porque cuatro archivos quedan sin terminar y el manifiesto no cierra (931 esperadas, 812
vistas, **faltan 119**). Las nueve rojas son todas de `test_phase2_amendment_5_unset_invariance.py`, y
**reproducidas localmente** dan: `clinical_core/decision_pack.py is not the fourth amendment's file plus
PHASE2_AMENDMENT_5's insertions`. **Es un arnés escrito contra un linaje de cinco cuando ya hay siete**: la
reversión tendría que encadenarse 7 → 6 → 5 para llegar a la 4. **No se tocó**, porque comprobar que la
reconstrucción encadenada da la 4 byte a byte es condición previa, y eso no se hizo esta noche.

## 8. Avances curriculares

En rama aparte, `phase-8-curriculum-specialties` (dos commits):

- **añadir una especialidad cuesta 0 módulos y 2 archivos de datos**, medido sobre 26 celdas con dos
  especialidades de sonda;
- **cruce de 132 celdas** (11 competencias × 12 familias): **7 construibles**, 8 que sólo esperan una segunda
  trayectoria, 117 que necesitan capacidad fisiológica. Todo lo construible está en **una** familia;
- **el núcleo no llega a 6 de las 12 familias** del banco;
- **los documentos oficiales no se verificaron**: la red rechazó `www.acgme.org` y `www.hospitalmedicine.org` con
  403. Interna y Hospital Medicine siguen **provisionales** y **no pueden leer la evidencia de ningún encuentro
  real**. «Investiga los documentos oficiales y verifica sus fuentes» **no se pudo hacer**, y nada lo sustituye.

## 9. Avances en generación de casos

`from_competency(...)` falla cerrado en tres sitios y nombra lo que falta en cuatro clases. Sobre `gi_bleed`: **7
`READY` / 4 `NOT_READY`**; sobre `asthma`: **0 `READY`**. **Nada escrito, nada registrado, nada revisado, nada
usable con residentes.**

## 10. Defectos cerrados y problemas encontrados

**Cerrados:** `TD-605` (PaCO₂ publicada), `TD-600` (estaba **mal diagnosticada por mí** y se corrigió en su sitio,
sin borrar sus cifras), `TD-602` (parcial).

**Problemas encontrados, todos nuevos:**

1. **El asma se deterioraba sin que se viera**: PaCO₂ 95,62 → 105,69 y pH 7,026 → **6,983** en 60 minutos con la
   **SpO₂ clavada en 89,0**. El margen de compensación ventilatoria del caso grave es **0,0000 → 0,0000**: nunca
   compensó.
2. **La SpO₂ no se mueve en ninguno de los cuatro casos** en 60 minutos sin intervención (97,0 / 89,0 / 80,0 /
   96,0): **el deterioro de la oxigenación no progresa por sí solo**.
3. **`TD-606` y la discrepancia del asma son el mismo problema**, porque el lector que los une es
   `distress_to_sympathetic_gain`.
4. **La literatura prohíbe la ganancia más cómoda**: un estudio de urgencias **no halló correlación** entre la
   frecuencia cardíaca y el grado de obstrucción, así que derivar la ganancia de la eficiencia mecánica
   construiría una correlación no respaldada. El fundamento bibliográfico se declara **DÉBIL**.
5. **Una oportunidad declarada puede no existir en el caso elegido**: `preventing_deterioration` está **0 de 61
   minutos** en `opioid_35m` porque el paciente **llega ya deteriorado** (SpO₂ 80,0). Bajar el umbral sería
   fabricarla.
6. **13 pruebas rojas en la rama**, por conteos publicados que el trabajo del encuadre dejó desfasados (crecimiento
   y cierre, **nunca pérdida**). **Dos de ellas no son conteos sino garantías semánticas** y podrían ser defectos
   reales. **En reparación, no cerradas.**
7. **`TD-607`:** el broncodilatador no tiene contribuyente mapeado.

## 11. Commits y ramas publicados

**Nueve commits** en `clinical-encounter-v0.13` (`92b86a5f` … `870fd3d0`) y **una rama nueva**,
`phase-8-curriculum-specialties`. Una tercera rama, `phase-8-chronotropic-architecture`, está en curso.
**`demo-estable` no se tocó** (`b3c9c58a`, comprobado dos veces).

## 12. Procesos que siguen ejecutándose

1. Dos certificaciones de nivel 2 (`1e74fed`, `a9332d6`), `in_progress`.
2. El agente de la **Enmienda 8** en `phase-8-chronotropic-architecture`; se le envió la corrección de que el canal
   simpático sí existe, que **cambia su diseño**: seis de las ocho cantidades ya tienen sitio en el núcleo.
3. El agente que **repara las 13 pruebas rojas**.

## 13. Decisiones clínicas verdaderamente pendientes, con recomendación

| # | decisión | recomendación |
|---|---|---|
| 1 | **La ganancia del distress y el distress de llegada por caso** (`TD-606`) | Declararlos como **candidato reversible con tres testigos (0,10 · 0,30 · 0,60), ninguno elegido**, en la **Enmienda 8** y en **rama independiente**. Revertirlo es no declararlo. Validarlo con una revisión docente de trayectorias, nunca con una magnitud suelta. Ancla que ofrecer: FC > 110 /min como criterio de severidad. |
| 2 | **La frecuencia intrínseca de los seis casos bloqueados** | **No igualarla a la observada**: sería inventar un basal y destruiría una incertidumbre declarada a propósito. Pedir el basal al diseño del caso. |
| 3 | **Las cuatro dimensiones que no existen en ninguna familia** | Empezar por **mapear una segunda intervención por familia**: tres de las cuatro dependen de eso. Cada una es una magnitud y necesita decisión. |
| 4 | **El caso de `preventing_deterioration`** | **Elegir otro caso** (`gi_bleed_57m` o `acs_54m_inferior`, donde existe los 61 minutos) o una versión candidata del opioide que llegue menos deteriorada. Es diseño de caso, no parámetro. |
| 5 | **`anaphylaxis_63m_betablocked`** | Dejarlo bloqueado hasta que la arquitectura de ritmo exista. Forzar su anclaje sería anclar un arribo en fibrilación con una regla que sólo sabe de ritmo sinusal. |
| 6 | **Verificar los documentos de Interna y Hospital Medicine** | **No es técnico**: hace falta habilitar `www.acgme.org` y `www.hospitalmedicine.org`, o entregar los PDF por otra vía. El procedimiento ya está listo. |
| 7 | **Las 8 celdas que sólo esperan una segunda trayectoria** | Es **el avance más barato**: las vuelve construibles **sin fisiología nueva**. |
| 8 | **El arnés de invariancia de la Enmienda 5** | Encadenar la reversión 7 → 6 → 5 y **comprobar antes** que da la 4 byte a byte. Si no la diera, sería una regresión grave y **no** se debe tocar la prueba. |
| 9 | **El broncodilatador sin contribuyente** (`TD-607`) | Mapearlo exige una magnitud de respuesta: decisión clínica. Hasta entonces, tratar la obstrucción del asma **no cambia la fisiología**. |

## Lo que esta jornada NO hizo

No abrió ninguna enmienda, no eligió ni calibró ningún parámetro, no amplió ninguna autoridad, no cambió lo que ve
el residente, no tocó el lector, `clinical_core/`, `clinical_cases.py`, `validation/`, los baselines, las
concesiones, las instantáneas ni ningún registro sellado, no inició el piloto, no usó IA para verdad clínica, y no
tocó `demo-estable` ni su despliegue.
