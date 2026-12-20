# D6 · Control definitivo de la fuente: cinco desenlaces declarados

Estado: **candidato experimental de desarrollo**, en la rama `phase-3-gi-source-control`. No está cableado a
ningún motor, ninguna autoridad lo lee, y ninguna de las veinte trayectorias cambia. Decisión: `FD-E4-29` (D6,
aprobada para desarrollo experimental). Módulos: `clinical_source_control.py`,
`test_phase3_source_control.py` (17 pruebas).

---

## 1. Qué responde

La traza de manejo se detiene en una frontera: el residente **puede pedir** el control definitivo y el encuentro
termina ahí, porque nada aguas abajo de la solicitud está modelado. Este módulo modela lo que pasa después del
intento —hemostasia exitosa, parcial, fallida, resangrado y la recuperación que sigue a un sangrado que de verdad
se detuvo— **sin inventar un riesgo y sin tocar el núcleo común**.

## 2. Lo que mantiene separado, que es lo que la decisión pidió

| | Qué es | Dónde vive |
|---|---|---|
| **Proceso logístico** | cuándo ocurre el intento: sala, equipo, traslado | `PROCESSES`: 15, 45 o 90 minutos de demora, o ninguno |
| **Mecanismo fisiopatológico** | qué hace la tasa de sangrado desde el intento | `OUTCOMES`: un **multiplicador** de la tasa que el encuentro ya tenía |

La demora es **disponibilidad, no fisiología**, y se declara por escenario: nunca es consecuencia de lo enfermo que
esté el paciente. Probado: los cinco desenlaces bajo el mismo proceso intentan en el **mismo** minuto.

El mecanismo se expresa como **multiplicador**, nunca como tasa absoluta nueva: la escala absoluta de la tasa es
una pregunta abierta aparte (`FD-RATE`) y este módulo no la toca.

## 3. Los cinco desenlaces

| Desenlace | Tras el intento | Resangra | Significa |
|---|---:|---|---|
| `SUCCESSFUL_HAEMOSTASIS` | **0,0** | no | el sangrado se detiene y no vuelve dentro del encuentro |
| `PARTIAL_HAEMOSTASIS` | **0,4** | no | se enlentece pero no para: el paciente sigue perdiendo, más despacio |
| `FAILED_HAEMOSTASIS` | **1,0** | no | el intento no cambia nada |
| `REBLEEDING_AFTER_HAEMOSTASIS` | 0,0 | a los **45 min**, a 1,0 | para, y vuelve a la misma tasa |
| `REBLEEDING_SLOWER_AFTER_HAEMOSTASIS` | 0,0 | a los 45 min, a **0,5** | para y vuelve más despacio |

De estos cinco, sólo el primero está respaldado por literatura como «el desenlace común»; la fracción 0,4 de la
parcial, que la fallida deje la tasa intacta y el minuto del resangrado son **decisiones de modelado declaradas
como tales**, no números medidos.

## 4. Por qué son escenarios y no un sorteo

Las cifras publicadas de resangrado son de **escala de días**: ~12 % a los tres días tras hemostasia endoscópica,
< 10 % con inhibidor de bomba de protones, 8,94 % agrupado, y por clase de Forrest 23 % (Ia), 5 % (Ib), 11 % (IIa),
18 % (IIb). Un encuentro de dos horas ve una fracción pequeña de eso.

Y, sobre todo: **un simulador que debe ser reproducible byte a byte no puede sortear un riesgo**, porque el mismo
encuentro dejaría de ser el mismo y la traza dejaría de ser re-derivable. Por eso cada desenlace es un escenario que
**el caso declara**, con la cifra publicada al lado como la razón por la que vale la pena representarlo, **no** como
una probabilidad que este módulo aplique. Probado: cinco llamadas idénticas devuelven el mismo objeto.

## 5. Lo que falta para que esto sea fisiología y no un candidato

1. **Cablearlo.** La serie de multiplicadores es exactamente lo que el núcleo ya consume como `bleed`: el núcleo
   tiene desde hace tiempo el concepto de `haemostasis` como «el minuto en que el sangrado se detiene». Conectar la
   serie es un paso aparte, y una decisión docente aparte.
2. **La recuperación.** El módulo dice **desde qué minuto** la recuperación es posible (el primero sin sangrado);
   cómo se recupera la deuda de oxígeno y la hemoglobina una vez detenido el sangrado es física del núcleo y no se
   toca aquí.
3. **Las magnitudes.** La fracción de la hemostasia parcial y el minuto del resangrado son candidatos. Elegirlos es
   una decisión clínica posterior, como la propia autorización de D6 dice.

## 6. Verificación

17 pruebas, todas en verde. Fijan que no está cableado (ningún módulo del repositorio lo importa, comprobado
leyendo las fuentes), que la demora no depende de la gravedad, que el mecanismo es siempre un multiplicador, que
cada desenlace hace lo que dice en el minuto que dice, que un resangrado posterior al horizonte sencillamente no
ocurre, que **nada se sortea** y que falla cerrado ante un desenlace, un proceso, un minuto o un horizonte que no
reconoce.
