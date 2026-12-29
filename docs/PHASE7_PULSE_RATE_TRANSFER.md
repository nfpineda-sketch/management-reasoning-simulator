# La primera transferencia de un observable: `pulse_rate_bpm`

**Decisión que lo autoriza:** punto 3 del mandato del 2026-12-29 — «Las 20 celdas donde el núcleo produce
información que la aplicación no lee constituyen ahora una prioridad central … **Prioriza `pulse_rate_bpm`** …
**No confundas la transferencia de un observable con la sustitución completa del motor de una familia.**»

## 1. El núcleo sí calcula el pulso — pero arranca en otro valor

| caso | declara | núcleo min 0 | salto | se mueve en 60 min |
|---|---:|---:|---:|---:|
| `gi_bleed_57m` | 124,0 | 124,00 | **0,00** | +5,45 |
| `gi_bleed_72f` | 112,0 | 112,00 | **0,00** | +5,46 |
| `acs_54m_inferior` | 58,0 | 61,89 | +3,89 | — |
| `opioid_35m` | 68,0 | 71,33 | +3,33 | — |
| `bradycardia_avb3_78f` | 32,0 | 30,00 | −2,00 | 0,00 |
| `acs_70f_left_main` | 112,0 | 83,15 | **−28,85** | +2,14 |
| `pulmonary_embolism_61m` | 132,0 | 95,64 | **−36,36** | +9,06 |
| `asthma_49m` | 132,0 | 80,00 | **−52,00** | 0,00 |

**Transferir el pulso hoy haría que el asma saltara de 132 a 80 en el minuto cero**, delante del residente. La
causa es exactamente `TD-603`: el núcleo deriva el pulso desde la frecuencia intrínseca, y la compensación
simpática de llegada **no tiene campo**, así que no sabe reproducir el 132 que el caso declara.

### Procedencia del defecto, verificada
Sobre el árbol anterior (`085cfd78`), el salto del asma (−52,00) y el de la embolia (−36,36) son **idénticos**: el
defecto es **preexistente y general**. En el ACS ya existía, de −20,16, y el punto 2 lo movió a −28,85 al pasar de
una referencia fija al arribo real del caso: **no lo creó, lo hizo más visible**, igual que destapó el `sbp`.

## 2. Pero la hemorragia digestiva sí está lista, y eso es lo útil

Los **dos** casos de GI dan salto exactamente **0,00**, y son justamente los dos que ya tienen autoridad viva de
presión. El mandato dice expresamente que no se bloquee «un dominio que ya tenga condiciones suficientes de
aceptación» esperando a resolver toda la fisiología: **GI es ese dominio**.

## 3. Las seis comprobaciones

| # | comprobación | ¿se cumple? | cómo |
|---|---|:-:|---|
| 1 | una única fuente autorizada | **sí** | la concesión versionada es la única puerta, y ninguna nombra el pulso: `GRANT_V11` cubre sólo `sbp`/`dbp`/`map` |
| 2 | usa su mecanismo | **sí** | sale del ritmo y de la carga, y se mueve: +5,45 /min en GI, +9,06 en la embolia |
| 3 | responde a las intervenciones | **sí** | 1 U de sangre **−5,45** /min, 1 L de cristaloide **−2,84**, oxígeno al 40 % **−0,30**: el orden clínicamente esperable |
| 4 | la aplicación muestra su resultado | **no** | `COMMON_VIEW_READERS` está vacío: ningún lector ve la palabra común |
| 5 | sin doble actualización ni contradicción | **no** (sí en GI) | hasta 52 /min de contradicción en el arranque; **0,00 en los dos casos de GI** |
| 6 | procedimiento verificable de retirada | **no probado** | existe en forma —retirar por observable, no por familia— y nada se ha ejecutado aún |

**Tres de seis se cumplen.** Las otras tres no se disfrazan: la 4 y la 5 son `False` medidas, y la 6 queda como «no
probado» en vez de declararse verificable sin haberlo verificado.

### Lo que hace creíble la comprobación 3
Los **dos** pacientes de GI dan efectos que concuerdan dentro de **0,1 /min** (−5,45 y −5,46; −2,84 y −2,85). Un
mecanismo común da el mismo efecto a dos pacientes distintos de la misma familia; **un ajuste por caso no**.

## 4. Esto no es sustituir el motor de GI

Transferir el pulso de GI dejaría la frecuencia respiratoria, la saturación, el relleno capilar y la consciencia
**todavía en el motor heredado** en los mismos dos pacientes. Es **un** observable de nueve.

## 5. Lo que esto NO hace

- no transfiere `pulse_rate_bpm` en ninguna familia: no abre concesión ni toca `COMMON_VIEW_READERS`;
- no sustituye el motor de ninguna familia;
- no cambia lo que ve el residente;
- no declara cumplidas las comprobaciones 4, 5 (fuera de GI) ni 6;
- no edita `clinical_core/` ni abre la Enmienda 8.
