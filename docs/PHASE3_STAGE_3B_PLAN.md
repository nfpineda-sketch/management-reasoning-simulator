# Fase 3 · Etapa 3B — Hemorragia digestiva coherente bajo el núcleo común

**Mandato docente del 2026-12-16 (FD-MANDATE-01 a FD-MANDATE-13).** Plan operativo. Este documento no cambia
fisiología, autoridad ni parámetros: fija el alcance, las dependencias, los entregables y los criterios de cierre
de la etapa 3B, y lista las decisiones clínicas que se presentarán en un solo paquete.

Rama autorizada: `phase-3-runtime-integration`. Punto de partida: `ade3dc1`.

## 1. Qué cambia respecto del método anterior

| Antes (P3-203 a P3-556) | Desde la etapa 3B |
|---|---|
| La unidad de trabajo era **una variable** (la presión de GI) | La unidad es **una familia clínica completa y coherente** |
| Un ciclo, una revisión docente, un punto de control por parámetro | **Un** paquete de revisión por familia, sobre trayectorias completas |
| La «detención dura» cerraba todo el desarrollo | El punto de control es **trazabilidad y aceptación**, no un alto del proyecto (FD-MANDATE-09) |
| El piloto con residentes era la condición de avance | El piloto queda **pospuesto, no cancelado**; el desarrollo no depende de él (FD-MANDATE-01) |

**Lo que no cambia:** la autoridad no se amplía sin aprobación docente; el piloto no se inicia; no se despliega
nada para residentes; los registros históricos sellados no se tocan; el lector sigue congelado; la validación
externa sigue en espera.

## 2. Alcance de la etapa 3B

**Dentro:** `gi_bleed_57m` y `gi_bleed_72f`, en el entorno de desarrollo, con el núcleo común como fuente
**inequívoca** de cada variable visible tras el primer minuto comprometido.

**Fuera:** otras familias (son las etapas 3C y siguientes), el despliegue a residentes, la validación clínica, la
calibración clínica de magnitudes y cualquier ampliación de autoridad que no apruebe la docencia en el paquete
del §6.

## 3. Inventario de las catorce variables del mandato

Estado al 2026-12-16, verificado en el código (`clinical_core/`, `runtime_authority.py`, `family_engine.py`).

**A · Ya se calculan con el núcleo existente y sólo requieren integración y revisión**

| Variable | Dónde está hoy | Qué falta |
|---|---|---|
| Presión arterial (PAS, PAD, PAM) | Núcleo **con autoridad viva de desarrollo** (`GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1`) | Nada: es la referencia de la etapa |
| Hemoglobina | Canal `hb` del núcleo: pérdida, dilución por cristaloide y transfusión | Exponerla como variable de la autoridad |
| Lactato | Canal `D` (deuda de oxígeno) → `lactate_after_minute` | Exponerla; su punto comprometido queda en un borde de la región (declarar) |
| Respuesta a cristaloides | `interventions/fluids.Crystalloid` | Ya está en la trayectoria; se revisa en conjunto |
| Respuesta a transfusión | `interventions/fluids.PackedRedCells` | Igual; sigue la limitación monitoreada del extremo bajo |
| Respuesta a norepinefrina | Enmienda 3 + escritor, **con autoridad viva de desarrollo** | Nada |
| Deterioro sin tratamiento | `modules/gi_haemorrhage` (tasa no tratada) | Nada |
| Recuperación tras intervenciones | Mismo módulo, con IBP y hemostasia | Revisarla junto a la hemostasia (§5) |

**B · El núcleo las calcula, pero su uso en GI exige integración y una decisión docente de magnitud**

| Variable | Situación verificada | Decisión que se pedirá |
|---|---|---|
| Frecuencia cardíaca | El núcleo la compone (deuda, déficit agudo, hipoxemia, barorreflejo, distrés, estrés), pero el **perfil de GI corre con compensación de tono 0 y barorreflejo 0**, y la ganancia simpática proviene de un literal del motor heredado | La trayectoria de FC de los diez caminos, no la ganancia suelta |
| Frecuencia respiratoria | Composición del núcleo disponible; la región de GI **nunca cae dentro** con los valores actuales | La trayectoria de FR |
| Saturación | Cadena agua pulmonar → intercambio → SpO₂; **ganancias nulas por omisión** en GI | Si la SpO₂ de GI se deriva o se declara constante |
| Estado mental | El núcleo tiene `N` y la consciencia `F` de la Enmienda 2 (ratificada **sólo para comparación**); **no hay mapeo a las categorías** que ve el residente | El mapeo a categorías y sus umbrales |

**C · No existen en el núcleo: requieren diseño y decisión clínica**

| Variable | Situación |
|---|---|
| Perfusión: relleno capilar y temperatura de extremidades | **No son canales del núcleo** (`capillary` no aparece en `clinical_core/derived.py`). Hoy las calcula el motor heredado. Hay que decidir si se derivan de presión, volumen y deuda, o si se declaran heredadas con su limitación |
| Control definitivo del sangrado | Ver §5 |

## 4. Dependencias

1. **Enmienda 2 (consciencia F).** Está certificada y apagada por omisión. Darle autoridad exige una decisión
   docente; `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta y es la que bloquea hoy el estado mental bajo
   norepinefrina.
2. **Fase 1, deuda pendiente** (FD-MANDATE-09). Dos criterios quedaron incumplidos:
   - `order_pipeline.py` decide todavía un destino leyendo el **texto** de una excepción;
   - `app.py` ejecuta el paquete de órdenes llamando directamente al motor heredado.

   **Lectura para la 3B:** ninguno de los dos bloquea esta etapa, porque la autoridad ya intercepta el minuto
   después del motor. El segundo **sí** es requisito para retirar el motor heredado de una familia (Fase 4), así
   que se aborda cuando la 3B demuestre que una familia entera puede sostenerse sola, no antes y no al final.
3. **Compuerta de autoridad.** Hoy fija por código el dominio exacto `sbp`, `dbp`, `map`. Ampliarlo a las demás
   variables es trabajo de la 3B y necesita una concesión nueva, que sólo se activa con la aprobación del §6.
4. **Acoplamiento parcial heredado.** El motor lee la presión ya comprometida en tres lugares (elegibilidad de
   endoscopia, contador de recuperación y analgesia). Mientras haya dos fisiologías vivas, eso es una fuente de
   incoherencia y se retira al cerrar la etapa.

## 5. Control definitivo de la fuente: lo que ya existe y lo que falta

**Existe (verificado):**
- `clinical_core/logistics.EndoscopicHemostasis`: un proceso logístico que emite su señal al minuto en que
  termina.
- `clinical_core/modules/gi_haemorrhage`: responde a esa señal y al IBP reduciendo la tasa de sangrado a una
  **fracción de la tasa no tratada**.
- Los parámetros `gi_fraction_after_hemostasis` (0,1) y `gi_fraction_with_ppi` (0,8) existen en el registro de
  calibración como **candidatos**, heredados, sin aprobación docente.
- En el motor heredado viven las **reglas de elegibilidad**: la endoscopia ocurre 60 minutos después de llamar a
  gastroenterología, y sólo si la PAS alcanza un umbral y la hemoglobina otro, o hay sangre corriendo; si no, se
  reintenta cada 15 minutos.

**Falta:**
1. **Resangrado.** El texto del motor dice que «sigue siendo posible», pero no está representado en ninguno de los
   dos motores.
2. **Dónde viven las reglas de elegibilidad.** Hoy son del motor heredado; si la familia pasa al núcleo, hay que
   decidir si se trasladan tal cual o si la disponibilidad del servicio se modela como logística.
3. **Revisión docente.** Ninguna persona docente ha revisado nunca una trayectoria posterior a la hemostasia: es
   el hallazgo H1 del ciclo de la traza de manejo.
4. **Consecuencias fisiológicas completas:** la recuperación de hemoglobina, lactato, FC y perfusión después del
   control de la fuente.

**No invento nada de esto.** La etapa 3B lo presenta como trayectorias construidas con los mecanismos que ya
existen y con los valores candidatos que ya están en el registro, para que la decisión sea sobre consecuencias
clínicas visibles y no sobre números sueltos (FD-MANDATE-04).

## 6. Entregables

| # | Entregable | Naturaleza |
|---|---|---|
| E1 | Este plan, el mandato registrado y los candidatos preservados | Documental (hecho en este ciclo) |
| E2 | Trayectorias multivariable de GI sobre **los diez caminos ya revisados**, con todas las variables del §3 derivadas del núcleo | Técnico, sin autoridad (**hecho**: FD-3B-01, 20 trayectorias, los dos casos) |
| E3 | Invariantes de coherencia: ninguna contradicción entre presión, FC, perfusión, estado mental, examen y apariencia | Técnico (**hecho**: FD-3B-02, once invariantes, 0 violaciones) |
| E4 | **Un** paquete de revisión docente en la *Faculty Trajectory Review*, con las trayectorias completas y las preguntas agrupadas | Revisión humana (**construido y verificado**: FD-3B-06; la revisión humana **no se hizo**) |
| E5 | Promoción a autoridad de desarrollo de las variables que la revisión acepte, con concesión nueva, artefacto y repetición | Técnico, **tras** E4 |
| E6 | Retirada del ocultamiento por expresiones regulares del estado mental y del acoplamiento parcial heredado | Técnico, tras E5 |
| E7 | Punto de control de la etapa y declaración explícita de las limitaciones que queden | Documental |

El Management Trace determinista sin IA (FD-MANDATE-06) avanza **en paralelo** y no depende de E4.

**Estado al 2026-12-16 (FD-3B-01 a FD-3B-06, FD-P3-313).** E2 y E3 están entregados y E4 está construido y
verificado a la espera de la revisión humana. Las decisiones clínicas que la etapa necesita están agrupadas en
`docs/PHASE3_GI_STAGE_3B_DECISIONS.md`, con su consecuencia clínica y sin pedir magnitudes aisladas. E5 no se
inicia hasta que esa revisión ocurra.

## 7. El paquete de revisión docente (E4)

- **Una pantalla por camino**, sobre los diez caminos de manejo ya revisados y certificados, sin recalibrar nada.
- Cada pantalla muestra la **trayectoria completa**: presión, FC, FR, SpO₂, perfusión, estado mental, hemoglobina
  y lactato, con las intervenciones marcadas en el tiempo.
- Las preguntas se agrupan por **coherencia clínica del conjunto**, no por parámetro.
- La sensibilidad por testigos queda opcional y sólo después de los juicios, como en las revisiones anteriores.
- Las decisiones clínicas del §3B y del §5 se presentan **dentro** de ese paquete, cada una con la consecuencia
  clínica que produce.

## 8. Criterios de cierre de la etapa 3B

1. En `gi_bleed_57m` y `gi_bleed_72f`, **ninguna variable visible** proviene del motor heredado después del primer
   minuto comprometido, salvo las que la docencia declare explícitamente heredadas con su limitación.
2. Cada variable tiene **una sola fuente de autoridad**, registrada en el artefacto.
3. Los invariantes de coherencia pasan: no hay contradicción entre presión, FC, perfusión, estado mental, examen
   y apariencia.
4. La traza de manejo se re-deriva y la repetición coincide.
5. El paquete de revisión docente está respondido y sus veredictos, registrados.
6. Las limitaciones que queden están **declaradas** en el punto de control.
7. Suite completa y regresiones en verde sobre una huella congelada.

Cumplido esto, se pasa a la familia siguiente. **No se perfecciona GI indefinidamente** (FD-MANDATE-12).

## 9. Lo que esta etapa no hace

- No inicia el piloto ni despliega nada para residentes.
- No amplía la autoridad sin la aprobación del §6.
- No recalibra la presión ni el tono ya ratificados.
- No toca el lector congelado, `clinical_core/` fuera de lo que la etapa autorice, ni ningún registro sellado.
- No sustituye la validación humana por participantes sintéticos.
