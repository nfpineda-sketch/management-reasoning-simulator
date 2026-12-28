# Los dos bloqueos estructurales, resueltos por mecanismo

**Fecha:** 2026-12-28 · **Mandato:** punto 2 · **Alcance:** sólo lectura, sólo desarrollo

El mandato pide resolverlos «mediante mecanismos fisiológicos y trayectorias completas, **no** mediante ajustes destinados a reproducir el motor heredado». Ninguna línea de fisiología cambió: lo que sigue es medición sobre lo que ya está certificado.

## 1 · `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`

### El hallazgo

**No era un ajuste pendiente: el núcleo ya hace lo correcto, y por el mecanismo correcto.** Bajo vasopresor solo, la presión sube y la entrega de oxígeno **baja** — en los **6 de 6** minutos comparados de **cada uno** de los dos pacientes— y la consciencia sigue a la entrega, no a la presión.

### El paciente completo

`gi_bleed_57m`, vasopresor solo contra no hacer nada:

| Minuto | PAM sin tratar | PAM vasopresor | Entrega sin tratar | Entrega vasopresor | Nivel sin tratar | Nivel vasopresor |
|---|---|---|---|---|---|---|
| 0 | 65 | **65** | 1.00 | **1.00** | 0 | **0** |
| 15 | 62 | **68** | 0.95 | **0.87** | 0 | **0** |
| 30 | 60 | **65** | 0.91 | **0.83** | 0 | **0** |
| 45 | 57 | **62** | 0.87 | **0.79** | 0 | **0** |
| 60 | 54 | **59** | 0.82 | **0.75** | 0 | **0** |
| 90 | 49 | **53** | 0.74 | **0.67** | 0 | **1** |
| 120 | 44 | **48** | 0.66 | **0.60** | 1 | **2** |

Al minuto 120 el vasopresor ha ganado **+4.0 mmHg** de PAM y ha perdido **-0.0601** de entrega, y el nivel de consciencia es **1 peor**. El paciente se ve mejor en el monitor y está peor en el cerebro.

### Por qué, sin un solo número ajustado

la PAM es el sustituto de presión de perfusión cerebral que el núcleo declara, pero el grupo del shock se compone por el MÁXIMO y también lee el déficit de entrega. Al vasoconstreñir, la poscarga sube, el gasto del paciente hipovolémico BAJA y la entrega cae: el término de entrega domina al de presión, y la consciencia lo sigue. No hay nada que ajustar.

**Fundamento publicado:** la vasoconstricción aumenta la poscarga y reduce el gasto en el paciente hipovolémico; la perfusión cerebral depende de la entrega de oxígeno, que es flujo por contenido, y un vasopresor no añade ni volumen ni hemoglobina.

**Punto de enseñanza:** el paciente se ve MEJOR en el monitor y está PEOR en el cerebro: es exactamente la confusión que el simulador existe para enseñar, y el motor la produce sola.

### La limitación, dicha entera

el MECANISMO se sostiene en los 2 de 2 pacientes —la presión sube y la entrega baja en los 6 minutos comparados de cada uno—, pero el NIVEL de consciencia lo paga sólo en 1 de 2: en el otro ni el curso sin tratar ni el del vasopresor lo mueven, así que la consecuencia visible es inobservable en él. Depende del estado de llegada, que ningún caso del banco declara (AMENDMENT_6_ARRIVAL_STATE). Distinguirlo importa: un mecanismo correcto cuya consecuencia no se ve no es un mecanismo dudoso, es un paciente sin margen donde mostrarla.

### Lo que sigue sin concederse

- ninguna autoridad de consciencia
- ninguna semántica terminal
- ningún cambio visible al residente
- ninguna validación clínica

## 2 · La divergencia de transfusión de la etapa 3B

### El hallazgo

**Tampoco era un desacuerdo sobre la respuesta a transfundir.** El núcleo **sí** responde, y mucho. Lo que cambia entre las dos corridas no es el motor ni la intervención —las dos dan las mismas **600 mL** de glóbulos— sino la **pérdida contra la que se mide**: 8.97 mL/min en la autoridad viva frente a 2.50 mL/min en la referencia histórica de desarrollo.

#### Autoridad viva (8.97 mL/min, fuente NO controlada)

| Minuto | Glóbulos | Cristaloide entra | Cristaloide sale | Perdido | Balance total | **Balance intravascular** | Relleno |
|---|---|---|---|---|---|---|---|
| 15 | 150 | 213 | 22 | 135 | +229 | **+207** | 4.70 s |
| 30 | 300 | 213 | 56 | 269 | +244 | **+188** | 4.73 s |
| 45 | 450 | 213 | 83 | 404 | +259 | **+177** | 4.75 s |
| 60 | 600 | 213 | 104 | 538 | +275 | **+171** | 4.75 s |
| 90 | 600 | 213 | 133 | 807 | +6 | **-127** | 5.14 s |
| 120 | 600 | 213 | 150 | 1077 | -263 | **-414** | 5.44 s |

#### Referencia histórica (2.50 mL/min)

| Minuto | Glóbulos | Cristaloide entra | Cristaloide sale | Perdido | Balance total | **Balance intravascular** | Relleno |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | +0 | **+0** | 5.00 s |
| 15 | 150 | 0 | 0 | 38 | +112 | **+112** | 4.33 s |
| 30 | 300 | 0 | 0 | 75 | +225 | **+225** | 3.71 s |
| 45 | 450 | 0 | 0 | 112 | +338 | **+338** | 3.13 s |
| 60 | 600 | 0 | 0 | 150 | +450 | **+450** | 2.59 s |
| 90 | 600 | 0 | 0 | 225 | +375 | **+375** | 2.95 s |
| 120 | 600 | 0 | 0 | 300 | +300 | **+300** | 3.32 s |

### El mecanismo, comprobado paso a paso

el núcleo deriva la perfusión periférica del volumen que SIGUE DENTRO DEL VASO, no de lo que se infundió. El balance total engaña: al minuto 60 la autoridad viva lo tiene positivo y el relleno peor que al llegar. El balance intravascular no engaña, porque descuenta el cristaloide que redistribuyó fuera y la sangre que ya salió: contra la tasa de la autoridad viva las dos unidades apenas compensan la pérdida, y contra la tasa de referencia histórica la superan con holgura. Es el MISMO motor y la MISMA transfusión: lo que cambia es la pérdida contra la que se mide.

La correspondencia se comprueba por **paso**, no por extremos: el relleno mejora exactamente cuando el balance intravascular **sube**, y no mejora cuando no sube. **5 de 5 pasos** en la autoridad viva y **6 de 6** en la referencia, **0 discrepancias**.

**Que la cantidad elegida sea la correcta también se comprueba.** Al minuto 60 el balance **total** de la autoridad viva es **+275 mL**, positivo, y el relleno no ha mejorado: el balance total no habría explicado nada. El intravascular es **+171 mL**, y cae paso a paso mientras el total sube.

### Qué hace la sala

la sala mejora el relleno bajo transfusión sin que el balance de volumen lo sostenga: acredita la transfusión sin pesar la pérdida en curso.

### Cuál de los dos es defendible

el núcleo. Dos unidades en un paciente que pierde al ritmo de la autoridad viva y SIN control de la fuente no normalizan la perfusión periférica; que la sala muestre una mejoría sostenida es lo que no se sostiene. La recomendación es del modelado, no una decisión clínica tomada.

**Punto de enseñanza:** transfundir sin controlar la fuente compra tiempo y después lo pierde: el relleno del núcleo empeora cuando las unidades se acaban y la pérdida sigue sola.

### La pregunta abierta no es la que creíamos

la pregunta publicada era «cuál de los dos motores acierta en el relleno bajo transfusión». La medición la reformula: el núcleo acierta en los DOS casos: responde cuando la reposición supera la pérdida y no responde cuando la iguala. Lo que queda por decidir no es su respuesta, sino a qué tasa de sangrado debe correr la comparación, y eso es una decisión clínica que esta capa NO toma.

## 3 · Lo que esto no es

- un ajuste para reproducir el motor heredado
- una calibración
- una elección de magnitud
- una validación clínica
- una ampliación de autoridad: nada ejecutable cambió

`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, el piloto con residentes sigue pospuesto y ninguna persona docente ha revisado todavía estas dos lecturas.
