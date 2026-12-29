# Recuperación y recaída de la consciencia: qué haría falta para descargar

**Decisión que lo autoriza:** punto 2 del mandato del 2026-12-29 («Continúa con la Enmienda 7 y desarrolla la
recuperación y recaída de manera dinámica»), con el método del punto 4 («Investiga las constantes de tiempo mediante
bibliografía, análisis dimensional y sensibilidad») y el límite del mandato anterior («No reduzcas la consciencia a
una lectura automática de presión arterial, saturación o glucemia»).

**Estado:** candidato experimental. **Nada descarga.** Ninguna constante elegida. Sin certificación técnica, sin
validación clínica ni educativa.

## 1. El hallazgo central

La Enmienda 7 dejó el piso de llegada con su procedencia declarada y **nada que lo relaje**, porque «*letting a
reversible arrival burden relax would need a time constant this stage does not have and does not invent*». La
pregunta de este tramo era si esa constante existe. La respuesta, de la revisión bibliográfica del 2026-12-29:

> La constante de la **pérdida** está publicada. La de la **recuperación no lo está para ninguna de las cinco
> causas**.

Las fuentes dicen cuánto se tarda en perder la consciencia (unos **8 s** tras el último latido; unos **7 s** en una
asistolia súbita), cuánto dura un síncope (menos de un minuto), cuánto tarda la naloxona en actuar (2 min IV, 5 IM,
10 nasal) y cuánto dura su efecto (30–90 min). **Ninguna mide el curso del retorno de la consciencia en sí.**

La asimetría es del **estado del conocimiento**, no del modelo. Que el núcleo no descargue no era una omisión.

## 2. Los cuatro momentos que el punto 2 pide distinguir

| momento | qué es |
|---|---|
| `CAUSE_CORRECTED` | el tratamiento actúa sobre la causa: un suceso que se puede fechar |
| `PHYSIOLOGY_RECOVERED` | la cantidad que estaba mal deja de estarlo: un estado que el núcleo ya conoce |
| `OBSERVABLE_FUNCTION_RECOVERED` | la persona despierta: llega **después**, y es lo que nadie ha cuantificado |
| `STRUCTURAL_INJURY_PERSISTS` | lo que no se recupera porque no es reversible, y **nunca** debe descargarse |

Separarlos es la aportación de esta capa. Si el segundo y el tercero fueran el mismo momento, corregir la cantidad
equivaldría a que la persona despierte, que es exactamente la lectura automática que el mandato prohíbe.

## 3. Los tres candidatos comparables, ninguno elegido

| candidato | de dónde saldría | qué habría que aceptar | causas que cubre |
|---|---|---|---:|
| `CAUSE_SPECIFIC` | la farmacología del tratamiento | que el retorno siga al fármaco que corrige la causa | **1** de 5 |
| `SYNCOPE_SCALE` | la duración total de un síncope | que una pérdida breve y una profunda se recuperen igual | 5 de 5 |
| `SYMMETRIC_WITH_THE_LOSS` | los 8 s de la pérdida | que perder y recuperar sean simétricos | 5 de 5 |

**Sensibilidad:** entre los 8 s del simétrico y los 30–90 min del específico hay casi **dos órdenes de magnitud**. La
elección no es un detalle de calibración: cambia de qué habla el modelo, y no se zanja con una tolerancia.

**Dimensional:** la constante es un tiempo (minutos) y actúa sobre una fracción adimensional del piso. La unidad
cierra con **cualquier** valor, así que el análisis dimensional confirma que la pregunta está bien planteada y **no
elige** ninguno.

## 4. La recomendación fundamentada

**`CAUSE_SPECIFIC`**, porque es el único cuya constante sale de una cantidad publicada y no de una inferencia sobre
la simetría del proceso ni sobre la equivalencia entre una pérdida breve y una profunda.

**Con su límite en el mismo sitio:** cubre **1 de las 5 causas**. Sólo la depresión farmacológica tiene hoy una
duración publicada de su corrección; las otras cuatro quedarían sin descargar, y eso es un resultado, no una
omisión. La lesión estructural no se descarga con **ningún** candidato.

Elegir una constante que nadie publicó no es una decisión técnica: es **decisión docente**.

## 5. La recaída: la parte con mejor respaldo, y no necesita constante nueva

Una recaída no pide una constante propia: pide que **la corrección termine antes que la causa**, que es el mecanismo
publicado de la re-sedación por naloxona. Con dos duraciones conocidas —la del antagonista y la del agonista— la
recaída se sigue de la comparación, **sin elegir nada**. La recurrencia está documentada hasta **187 min** después de
la primera dosis.

Para las otras cuatro causas no hay duración publicada de su corrección, así que su recaída no se puede derivar y
queda **declarada fuera**, en lugar de heredar la cifra de la naloxona.

## 6. Lo que este candidato NO hace

- no descarga ninguna carga: el núcleo sigue sin relajar el piso de llegada;
- no elige ninguna constante, y declara que elegirla es decisión docente;
- no edita `clinical_core/` ni escribe en ningún canal — comprobado leyendo sus propios `import`;
- no convierte una mejoría de la presión, la saturación o la glucemia en una recuperación de la consciencia;
- no modela la recuperación de las cuatro causas sin duración publicada de su corrección;
- no toca ninguna pantalla, ninguna puntuación ni ninguna autoridad.

## 7. Fuentes

- [PMC7082775 — fisiología del síncope](https://pmc.ncbi.nlm.nih.gov/articles/PMC7082775)
- [Merck Manuals — síncope](https://www.merckmanuals.com/professional/cardiovascular-disorders/symptoms-of-cardiovascular-disorders/syncope)
- [NCBI Bookshelf NBK441910 — naloxona](https://www.ncbi.nlm.nih.gov/books/NBK441910)
- [NIDA — Naloxone DrugFacts](https://nida.nih.gov/publications/drugfacts/Naloxone)
