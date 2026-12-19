# Paquete único de decisiones de E4: las seis, con las trayectorias a las que afectan

**Fecha:** 2026-12-19 · **Decisiones:** FD-E4-02 · **Léelo DESPUÉS de las veinte pantallas**
(`docs/PHASE3_GI_E4_REVIEW_RUNBOOK.md`) · **Detalle clínico y de dónde salen los números:**
`docs/PHASE3_GI_STAGE_3B_DECISIONS.md`.

Qué es: las seis decisiones de la etapa 3B **agrupadas**, cada una con su consecuencia clínica y, lo que este
documento agrega, **a qué trayectorias afecta**, contadas sobre las veinte del conjunto certificado. No se te pide
aprobar ningún parámetro suelto: se te pide decidir **qué debe hacer el mecanismo**, y la magnitud se deriva
después, se revisa y se vuelve a traer.

Las cifras de abajo están **medidas sobre el conjunto que revisaste**, no estimadas: salen de su propia auditoría
(`coherence_summary`), con 0 violaciones de los once invariantes.

---

## El hallazgo que ordena las seis

**La divergencia es una divergencia de transfusión.** La presión es una sola fuente (brecha ≤ 0,5 mmHg: es
redondeo). Sin tratar, los dos motores casi coinciden. Al transfundir se separan: FC 13–15 /min, FR 8,4–9 /min y
relleno capilar 2,2–2,6 s. Las seis decisiones son, en el fondo, **qué debe responder a la sangre y al volumen**.

---

## D1 · Frecuencia cardíaca — *mecanismo común*

| | |
|---|---|
| **Qué se decide** | si la FC del núcleo debe responder a la transfusión como responde la de la sala, y por qué mecanismo |
| **Consecuencia clínica** | hoy el núcleo sostiene la taquicardia mientras la sala la baja: con sangre, el núcleo muestra hasta **15 /min más** en los mismos minutos |
| **Trayectorias afectadas** | **19 de 20** mueven la FC del núcleo; **1 de 20** la mantiene inerte (`gi_bleed_57m B`). La divergencia con la sala aparece en las que transfunden |
| **Lo que NO se pide** | un número de latidos por minuto |

## D2 · Frecuencia respiratoria — *mecanismo común*

| | |
|---|---|
| **Qué se decide** | si la FR debe moverse con la deuda de oxígeno y la entrega, o quedarse como está |
| **Consecuencia clínica** | el núcleo sostiene la taquipnea de llegada; la sala la baja al transfundir (hasta **9 /min** de diferencia) |
| **Trayectorias afectadas** | **inerte en 10 de 20**: `A, B, D, E, J` de **ambos** casos. En las otras diez se mueve |
| **Lo que NO se pide** | un coeficiente |

## D3 · Saturación — *mecanismo común*

| | |
|---|---|
| **Qué se decide** | si la SpO₂ debe permanecer normal en una hemorragia digestiva sin agua pulmonar, o si debe responder a algo |
| **Consecuencia clínica** | hoy es **plana en las veinte**: el cuadro dice, correctamente, que la saturación no describe la entrega de oxígeno en este paciente |
| **Trayectorias afectadas** | **20 de 20**, inerte |
| **Lo que NO se pide** | un umbral de saturación |

## D4 · Consciencia — *mecanismo común, hoy no mecánico*

| | |
|---|---|
| **Qué se decide** | si la consciencia del núcleo debe seguir un **mecanismo** (entrega, deuda, presión de perfusión) en lugar de una escalera de presión y saturación |
| **Consecuencia clínica** | hoy el nivel mostrado puede cambiar **sin que cambie** el estado neurológico compartido: el invariante lo reporta como **divergencia**, no como violación, porque no hay mecanismo que proteger. Y en los casos extremos las dos lecturas se contradicen de frente: el mecanismo compartido dice «Unresponsive» donde la sala dice «Alert» |
| **Trayectorias afectadas** | **3 trayectorias** con cambio de nivel sin cambio del estado compartido (`57m A` min 113, `57m E` min 115, `57m G` min 43) y **7 divergencias de consciencia** entre sala y mecanismo en los puntos de decisión |
| **Lo que NO se pide** | una tabla de niveles |

## D5 · Perfusión (relleno capilar) — *mecanismo común ya correcto, magnitud por decidir*

| | |
|---|---|
| **Qué se decide** | si el relleno del núcleo debe responder al volumen y a la sangre; el mecanismo (déficit de gasto, no umbral de presión) **ya es el correcto** |
| **Consecuencia clínica** | el núcleo corre **2,2–2,6 s por encima** del de la sala en las trayectorias que transfunden: el mismo paciente se ve peor perfundido en un motor que en el otro |
| **Trayectorias afectadas** | las que transfunden; el coeficiente de respuesta al volumen sigue `CANDIDATE` |
| **Lo que NO se pide** | el coeficiente |

## D6 · Control definitivo de la fuente — *mecanismo propio de la enfermedad*

| | |
|---|---|
| **Qué se decide** | si el modelo debe representar hemostasia **incompleta** y **resangrado**, hoy inexistentes |
| **Consecuencia clínica** | **ninguna de las veinte** controla la fuente: todas terminan en la frontera de desarrollo a las dos horas, con el sangrado activo. El inventario existe (`EndoscopicHemostasis`, la fracción tras hemostasia, el inhibidor de bomba), pero resangrado y hemostasia incompleta **no se implementaron** |
| **Trayectorias afectadas** | **20 de 20** terminan en la frontera |
| **Lo que NO se pide** | una fracción de resangrado |

---

## Cómo se decide

Para cada una, la decisión que se te pide es de **una** de estas formas:

1. **El mecanismo debe responder** → se deriva la magnitud desde la fisiología que ya existe, se vuelve a generar
   la trayectoria y **vuelve a esta misma revisión** antes de cualquier autoridad.
2. **El mecanismo se queda como está** → la diferencia con la sala queda **declarada** como limitación vigente en
   el punto de control de la etapa, visible para quien lea esas trayectorias.
3. **No se decide todavía** → la variable sigue sin autoridad de desarrollo y el motor heredado sigue siendo su
   fuente, declarado como tal.

Nada de esto amplía autoridad por sí solo: E5 (promoción de lo que aceptes) es un ciclo aparte, con su concesión,
su artefacto y su repetición.

## Lo que este paquete no hace

- No evalúa las trayectorias por IA: tu lectura es la evidencia.
- No elige magnitudes ni abre la Enmienda 3.
- No inicia el piloto, no despliega para residentes y no cambia la puntuación.
