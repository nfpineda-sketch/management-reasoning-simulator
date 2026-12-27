# Informe comparativo: tres líneas, mecanismos reutilizados, limitaciones y decisiones pendientes

**Fecha:** 2026-12-20 · **Mandato:** desarrollo continuo (tres líneas simultáneas) ·
**Ramas:** `phase-3-defect-closure` (líneas 1 y 2) y `clinical-encounter-v0.13` (línea 3).

Este informe no repite los registros: remite a ellos. Lo que aporta es la **comparación** entre lo que cada línea
consiguió, qué mecanismos se reutilizaron en vez de duplicarse, qué quedó limitado y qué decisión falta.

---

## 1. Qué consiguió cada línea

| | Línea 1 · hemorragia digestiva | Línea 2 · segunda familia | Línea 3 · currículo |
|---|---|---|---|
| **Entregable** | control definitivo de la fuente integrado, con seis etapas y cinco resultados, y el candidato común D0–D7 | **intoxicación por opioides funcional** sobre el mismo núcleo, diez trayectorias | seis huecos de vocabulario resueltos, dos capacidades nuevas, marco candidato de Interna y circuito de ocho pasos |
| **Pruebas** | 17 (etapas) + 11 (candidato común) | 14 | 129 curriculares |
| **Estado** | resuelto experimentalmente | **familia experimental funcional** | resuelto; Interna queda candidata |
| **Qué lo bloquea** | la certificación de la Enmienda 4 | la misma | la verificación del documento de Interna |

## 2. Mecanismos reutilizados, que es la medida de si el núcleo sirve

La segunda familia **no añadió ninguna física**. Lo compartido con la hemorragia digestiva, pieza por pieza:

| Mecanismo | Hemorragia digestiva | Intoxicación por opioides |
|---|---|---|
| integrador y reloj (`integration.step`) | sí | **el mismo** |
| entrega y demanda de oxígeno, deuda y su aclaramiento | sí | **el mismo** |
| cinética del lactato | sí | **la misma** |
| vía ácido-base (P2K-2) | encendida por **D2** | **la misma**, encendida igual |
| consciencia sistémica (Enmienda 2) | encendida por **D4** | **la misma**, con el mismo testigo |
| soporte vasoconstrictor (Enmienda 3) y reserva cronotrópica (Enmienda 4) | sí | **los mismos** |
| relleno capilar y derivación de la presión | sí | **los mismos** |
| **específico de la enfermedad** | `GIHaemorrhage` + `EndoscopicHemostasis` | `OpioidCentralDepression` + `NaloxoneReversal` |
| **mecánica respiratoria y enlace de intercambio gaseoso** | **FUERA** por D3 | **dentro: son el mecanismo** |

La última fila es el argumento: la segunda familia necesita justo la cadena que D3 cerró para la primera, y la
cadena estaba ahí. **El núcleo no tiene forma de hemorragia.**

Y la reutilización se midió, no se afirmó: la trayectoria de la hemorragia es **idéntica byte por byte** antes y
después de construir y correr la familia entera, y **ningún adaptador registrado** declara las piezas de desarrollo.

## 3. Lo que la segunda familia encontró en el núcleo común

Para esto sirve migrar una segunda familia: los cuatro hallazgos son del **núcleo**, no del opioide, y la
hemorragia digestiva no podía encontrarlos porque nunca llega a esos extremos.

1. **La consciencia común empeora pero no se recupera.** Un paciente cuya ventilación y saturación se restauran del
   todo (FR 6 → 15,2; SpO₂ 80 → 97,5) **sigue en el nivel con el que llegó**. Para un opioide revertido con
   naloxona eso es incorrecto. La hemorragia no lo veía porque nunca empieza obnubilada.
2. **La tardanza no cuesta nada todavía.** Naloxona cuarenta minutos más tarde llega al **mismo** punto final: la
   depresión es completamente reversible y la deuda se acumula demasiado despacio a esta escala.
3. **La saturación no tiene piso.** En la resedación llega a 0,0 por el enlace alveolar relativo; es un límite del
   enlace, no una afirmación clínica, y nada en el núcleo decide qué pasa ahí.
4. **El oxígeno suplementario no tiene representación.** Cambiar la FiO₂ deja la saturación **exactamente igual**,
   así que la trampa clásica del opioide —una saturación que mejora mientras la ventilación sigue fallando— no se
   puede mostrar.

## 4. Lo que la línea 1 cambió, y lo que eso costó

El candidato común cambia **qué caminos son alcanzables**: en **ocho de las veinte** trayectorias el paso del
vasopresor ya no ocurre, porque con el déficit de volumen declarado un litro de salino y dos unidades sí reaniman al
paciente y la hipotensión no vuelve. Cada paso que no ocurre queda declarado con su disparador.

Y dos de los diez invariantes de coherencia **nacieron demasiado estrictos y la fisiología los corrigió**: el del
relleno capilar fallaba en los cuatro caminos que empiezan por vasopresor —donde la presión sube y el relleno
empeora a la vez, que es el hallazgo de D4 y D5— y el de la hemoglobina en el del cristaloide lento, donde la
hemoglobina se reconcentra. Los dos llevan ahora su excepción mecánica declarada, no una tolerancia.
Resultado: **28 de 28 trayectorias coherentes**.

## 5. El control de la fuente: qué resolvió el rediseño

| | Regla heredada | Seis etapas |
|---|---|---|
| decisión | **una** condición instantánea: PAS ≥ 90 y Hb ≥ 7,0 | seis etapas, cada una con su pregunta |
| indicación y condición | mezcladas | **separadas**: se puede estar indicado y no ser seguro de sedar |
| recursos y paciente | mezclados | **separados**: esperar por el equipo no es esperar por el paciente |
| histéresis | ninguna | sí, en quien ya fue seguro |
| salida | **ninguna: se traba a sí misma** | a los cuatro reintentos pasa a protección de vía aérea |
| resultados | uno | cuatro, con el control y la recuperación **leídos por separado** |

La mujer de 72 años fallaba por **0,04 g/dL** y, como el sangrado seguía, no podía volver a cumplir nunca.
El rediseño no baja el umbral: le da una salida. **`family_engine` se leyó y no se modificó.**

## 6. Limitaciones residuales, todas declaradas

| Limitación | Dónde | Qué haría falta |
|---|---|---|
| maldistribución regional ausente → el daño del vasopresor en hipovolemia está subrepresentado | D5, `TD-181` | `FUTURE_RESEARCH_DEBT` de FD-P2X-6 |
| la regla logística de la endoscopia se traba | D6 | decisión docente sobre el umbral, la histéresis o la ventana |
| la pérdida de sangre apenas mueve la hemoglobina | D7 | la escala absoluta de la tasa (`TD-148`) |
| carga ácida y lactato desacoplados | D2 | decisión de modelado |
| la consciencia no se recupera | línea 2 | revisar el compuesto de la Enmienda 2 |
| la tardanza del antídoto no cuesta | línea 2 | la escala temporal de la deuda |
| la saturación no tiene piso | línea 2 | decidir el límite del enlace |
| el oxígeno suplementario no se representa | línea 2 | capacidad nueva |
| el documento de Interna no se pudo obtener | línea 3 | permitir los sitios, o que una persona entregue el PDF |
| seis competencias de Interna sin código ni página oficiales | línea 3 | la verificación documental |

## 7. Certificación: por qué el candidato no puede promoverse todavía

La certificación de nivel 3 sobre `b451135` devolvió **1164 fallas y 693 errores**, y la causa está **medida**:
sin la vista previa, el núcleo activo de la rama es `PHASE2_AMENDMENT_4`, que sigue `CANDIDATE`, y la compuerta de
linaje lo rechaza. De sus cuatro condiciones pasan tres —el cierre histórico verifica, el digesto vivo es miembro y
recalcula por su propia definición— y falla una sola: `active_core_certified`.

**No es un defecto: es el estado declarado de la enmienda.** La rama no puede pasar una certificación de nivel 3
hasta que una decisión docente certifique la Enmienda 4. Es exactamente el caso que el mandato describe: una
certificación pendiente bloquea la promoción del candidato dependiente y **no** el resto del desarrollo. Las trece
familias de pruebas de este candidato ahora se **saltan** sin la vista previa, para no sumar ruido a una
certificación ajena.

## 8. Decisiones clínicas pendientes

1. **Certificar la Enmienda 4** — es lo único que bloquea la promoción de todo lo demás.
2. **La regla logística de la endoscopia**: bajar el umbral, darle histéresis o contar la sangre ordenada como
   reanimación durante una ventana. Tres opciones, ninguna autorizada.
3. **La maldistribución regional**, sin la cual el daño del vasopresor en hipovolemia tiene el signo contrario.
4. **El compuesto de consciencia**, que no permite recuperarse por debajo del nivel de llegada.
5. **Aprobación clínica** de las posiciones de llegada, del candidato ácido-base y del enlace del tono.
6. **Promover una variante de fenotipo** a caso del banco, o cambiar la frecuencia escrita del caso.
7. **Quién verifica cuál documento de Interna**, y cómo llega el PDF a esta sesión.
8. **Las dos aprobaciones del marco de Urgencia**: lectura formativa e instrumento de evaluación, que son dos
   decisiones distintas y ninguna está concedida.

**Nada de esto está validado clínicamente.** La validación técnica no es validación docente, el piloto con
residentes sigue **pospuesto** y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
