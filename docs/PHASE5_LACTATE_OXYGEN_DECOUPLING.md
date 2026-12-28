# El lactato, la entrega de oxígeno y la frontera que no existe

**Fecha:** 2026-12-28 · **Arnés:** `test_lactate_oxygen_decoupling.py` (11 pruebas, sólo lectura) ·
**Estado:** medido. **Ninguna magnitud elegida, ninguna aprobada, nada encendido.**

`TD-513` dejó dos residuos declarados: que el lactato **baja** mientras el paciente empeora, y que con el enlace de
hipoventilación declarado el opioide llega a SpO₂ 25 % con pulso y consciencia 2. El encargo pidió estudiarlos con
candidatos comparables, sensibilidad, trayectorias y evidencia. Al hacerlo, «desacople» resultó ser **tres cosas
distintas**, y sólo una es un hueco.

---

## 1 · No falta ningún enlace

El lactato **sí** lee la entrega, y la cadena está entera:

> entrega → déficit → deuda `D` → producción `debt_to_lactate_gain × D` → lactato

El control positivo lo demuestra: la hemorragia digestiva acumula deuda (0 → 5,28 en una hora) y su lactato **sube**
(4,400 → 4,445). Pequeño, pero monótono y en la dirección correcta.

## 2 · La reserva de extracción absorbe la caída, y eso es correcto

`deficit = max(0, demanda − reserva × entrega)`, con **reserva 2,5** y **demanda 1,0**. Medido, el umbral es exacto:

| entrega | 1,00 | 0,60 | 0,45 | **0,40** | 0,39 | 0,30 | 0,20 |
|---|---|---|---|---|---|---|---|
| déficit | 0 | 0 | 0 | **0** | 0,023 | 0,250 | 0,500 |

El opioide pasa de entrega 1,00 a 0,57 **con la deuda en cero**. No es un defecto: es exactamente lo que `F-1` y `F-2`
decidieron —usar una reserva compensatoria **no** es deterioro—, y el déficit es sólo lo que queda sin cubrir.

## 3 · Lo que de verdad hace bajar el lactato es una convención de autoría

**Ocho de las diez corridas declaran su lactato de llegada como exceso que aclara; las dos de hemorragia digestiva lo
declaran como basal.** Dos familias migradas usan convenciones **opuestas** para el mismo campo:

| convención | corridas | basal de aclaramiento |
|---|---|---|
| `arrival_lactate_excess > 0` · **exceso que aclara** | **8** (ACS, asma ×2, opioide ×2, edema, embolia ×2) | 1,00 en las ocho |
| `arrival_lactate_excess = 0` · **basal** | **2** (`gi_bleed_57m`, `gi_bleed_72f`) | 4,40 y 3,40 |

La consecuencia es aritmética y no admite discusión: en las ocho, el exceso declarado cae con τ = 120 min, o sea
**~0,0133 mmol/L por minuto**, mientras la producción máxima que la deuda puede generar en esa hora es **~0,0029**. La
caída es **4,5 veces más rápida** que la subida, así que **el lactato baja la primera hora pase lo que pase**.

El candidato comparable lo aísla: el **mismo** paciente, la **misma** fisiología, cambiando sólo cómo se declara su
llegada —y la trayectoria de deuda sale **idéntica** en los dos—:

| `opioid_35m` | lactato al minuto 0 | al minuto 60 |
|---|---|---|
| como está (exceso 1,6) | 2,600 | **1,970** (baja) |
| declarado basal, como GI (exceso 0) | 2,600 | **2,601** (no baja) |

## 4 · La sensibilidad de la ganancia, medida y no elegida

Sobre la **misma** trayectoria de deuda, con el exceso en 0 para que la caída no tape la producción:

| × la ganancia publicada | ganancia | subida del lactato en 60 min |
|---|---|---|
| 1 (publicada) | 0,000245 | **0,001** |
| 10 | 0,002453 | 0,012 |
| 100 | 0,024533 | 0,123 |
| 300 | 0,073598 | **0,369** |
| 1000 | 0,245327 | **1,229** |

Con la ganancia publicada la subida es **clínicamente invisible**. Haría falta alrededor de **300×** para que un clínico
la viera. Es un mapeo para que alguien decida, **no una elección**.

## 5 · La frontera de hipoxemia extrema: no existe

Con el enlace declarado como sonda y noventa minutos de reloj:

| minuto | SpO₂ | pulso | ritmo | consciencia | entrega |
|---|---|---|---|---|---|
| 60 | 25,2 % | **presente** | sinusal | 2 | 0,305 |
| 70 | 23,7 % | **presente** | sinusal | 2 | 0,284 |
| 80 | 22,4 % | **presente** | sinusal | 2 | 0,267 |
| 90 | **21,1 %** | **presente** | sinusal | **2** | 0,250 |

**Nada detiene al paciente.** La saturación baja de forma monótona y sin piso, el ritmo sigue sinusal, el pulso sigue
presente y la consciencia **no progresa**: se queda en 2 desde mucho antes. El núcleo común no tiene una frontera de paro
por hipoxemia, y eso es fisiología nueva, no un número más pequeño.

---

## Lo que queda a decisión docente

1. **La convención del lactato de llegada.** Dos familias migradas usan reglas opuestas para el mismo campo. Se
   **señala** y no se resuelve aquí: elegir una cambia la trayectoria de ocho corridas certificadas.
2. **La ganancia `debt_to_lactate_gain`**, con el mapeo de arriba a la vista.
3. **Si hace falta una frontera de paro por hipoxemia**, que es lo que el punto 5 nombra, y si la consciencia debe
   progresar por debajo de cierta saturación.

## Límites

Sólo medición, con copias de los perfiles y las anclas: **nada publicado se mutó**. No se tocó `clinical_core/`, el
lector, los baselines, `validation/`, las concesiones, las instantáneas ni ningún registro sellado. Ninguna autoridad se
amplió, `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, **ninguna persona docente ha revisado estas trayectorias**, no
hay validación clínica, nada llega a una pantalla y el piloto sigue pospuesto.
