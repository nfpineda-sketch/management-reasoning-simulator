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

## 8. `CAUSE_SPECIFIC` adoptada (2026-12-29, punto 2 del mandato)

> «Autorizo adoptar `CAUSE_SPECIFIC` como arquitectura preferente… Esto **no** equivale a aprobar constantes para
> las cinco causas… La recuperación y la recaída deben **emerger de la interacción de mecanismos y de su evolución
> temporal, no de un resultado preprogramado**.»

### 8.1 Cómo emerge, sin una constante de recuperación

La pieza que la bibliografía no da —«cuánto tarda la consciencia en volver»— no se inventa **ni se necesita**,
porque la capa no modela el retorno como un proceso con constante propia. Modela **qué parte del piso de llegada
está siendo tratada en cada minuto**. La Enmienda 7 ya partió ese piso por procedencia y los pedazos suman exacto;
aquí un pedazo pesa sólo si **su causa sigue ahí Y la corrección no está actuando**. Las dos condiciones son
independientes, y de sus cuatro combinaciones emergen los desenlaces:

| causa | corrección | qué se observa |
|---|---|---|
| sigue | no actúa | el piso pesa: **deterioro** |
| sigue | actúa | el pedazo se levanta: **recuperación** |
| sigue | ya cesó | el pedazo vuelve: **recaída** |
| agotada | cualquiera | el pedazo no vuelve: **recuperación definitiva** |

Y la **recuperación parcial** y la **lesión persistente** salen de que otros pedazos del piso no los trata nadie.

### 8.2 Medido, no declarado

Con naloxona intravenosa al minuto 10 y un opioide que dura 300:

- la recuperación empieza en el **minuto 12** = 10 de la administración + **2** del inicio publicado;
- la recaída empieza en el **minuto 42** = 12 + **30** de la duración mínima publicada.

Ninguna de las dos cifras está escrita en el código: son la **suma de dos duraciones publicadas**. Cambiando la vía,
la recuperación empieza en 2 / 5 / 10 según sea intravenosa, intramuscular o nasal, que es exactamente lo que la
bibliografía dice que cambia con la vía. Con una causa que dura 20 minutos **no hay recaída**, porque no queda nada
que vuelva: el mismo código da recaída o no según las duraciones, que es la prueba de que no está preprogramada.

### 8.3 Las otras cuatro causas: se niegan, no se extrapolan

| procedencia | por qué no se trata aquí |
|---|---|
| `STRUCTURAL_NEUROLOGIC_INJURY` | no es reversible: es el cuarto momento |
| `METABOLIC_SUBSTRATE_DEFICIT` | la corrección existe (glucosa, tiamina) y su **duración** no está publicada como intervalo utilizable |
| `UNDETERMINED_BY_THE_CASE` | no se puede tratar lo que no se sabe de qué es |

Pedirle a la capa que levante una de ellas **lanza un error con la razón**, en vez de aplicar la cifra de la
naloxona a otra causa, que es lo que el mandato prohíbe expresamente.

### 8.4 Un defecto de diseño propio, hallado por su prueba

La primera versión exigía **las dos** condiciones a la vez para levantar un pedazo, de modo que al agotarse la causa
el piso **volvía** — justo al revés de lo que ocurre, porque un paciente sin opioide no está deprimido por el
opioide. Lo destapó el control de «sin recaída cuando la causa termina antes que la corrección». Corregida la
condición, un segundo control comprueba que agotarse la causa **no** levanta la lesión estructural.

### 8.5 Lo que sigue sin existir

- la capa **no toca el núcleo ni ninguna pantalla**: corre un curso y nadie lo lee;
- **ningún caso del banco declara la procedencia de su piso de llegada**, así que la partición que esta capa consume
  no tiene entrada en ningún paciente real;
- las cuatro causas restantes siguen sin recuperación, y eso es un **resultado**, no una omisión.
