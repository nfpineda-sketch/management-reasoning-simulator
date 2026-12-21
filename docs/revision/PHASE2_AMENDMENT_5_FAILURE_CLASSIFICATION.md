# Las 35 fallas de la certificación, clasificadas

**2026-12-21.** El usuario pidió distinguir explícitamente **regresión real**, **prueba incompleta por tiempo de
espera** y **defecto del ejecutor**. Esto es esa clasificación, con la evidencia de cada clase y **sin cerrar
ninguna clase por haber corregido una causa probable**.

## La medición

Certificación de `7f5063c` en GitHub Actions, diez fragmentos, con la vista previa: **15 742 pruebas, 35 fallas,
0 errores**. Un fragmento limpio con pruebas ejecutadas.

## Clase 1 · Prueba incompleta por tiempo de espera

**Los CINCO archivos rojos aparecen en `archivos_sin_terminar`.** El ejecutor mata un archivo al expirar su
tiempo de espera, y un archivo matado a mitad informa **fallas parciales**: el rojo lo fabricaba el límite.

| Archivo | Fallas informadas | ¿No terminó? | Fragmento |
|---|---|---|---|
| `test_clinical_core_tone_domain.py` | 8 | **sí** | 8 |
| `test_clinical_core_systemic_stress.py` | 4 | **sí** | 5 |
| `test_clinical_core_distributive_tone.py` | 3 | **sí** | 8 |
| `test_clinical_core_opioid_migration.py` | 3 | **sí** | 8 |
| `test_clinical_core_oxygenation_link.py` | 3 | **sí** | 7 |

Y el caso que no deja lugar a duda: el **fragmento 0** corrió **cero pruebas**, informó **cero fallas** y aun
así salió fallido, porque `test_clinical_core_closure_guard.py` no terminó. Diez archivos del núcleo no
terminaron en toda la corrida.

**Confirmado por medición directa, no por inferencia:** las seis pruebas de reconstrucción de
`oxygenation_link` y `opioid_migration` corridas en local sobre la cabeza integrada dan **6 pasan, 0 fallas en
2182 s (36 min)** — más de lo que el límite de 2400 s por archivo permitía a archivos que compartían fragmento.

**Reparación:** el tiempo de espera por archivo pasó de 2400 a 5400 s en el modo integral, y el modo
**focalizado** nuevo corre con 20 000 s por archivo, que es donde estos archivos sí terminan.

**Lo que NO está confirmado todavía:** `tone_domain`, `systemic_stress` y `distributive_tone`. Que aparezcan
como no terminados explica el rojo, pero **no demuestra** que sus pruebas pasen. La corrida focalizada lo
resolverá. Hasta entonces esta clase está **identificada, no cerrada**.

## Clase 2 · Defecto del ejecutor

Tres, los tres reparados y con prueba:

1. **`TD-192`** — el revisor de salida marcaba identificadores de prueba como credenciales, y un paso fallido
   hace fallar el trabajo: **una certificación en verde quedaba informada como fallida por el nombre de tres
   pruebas**. Cerrada. (Y su primera reparación tenía a su vez un defecto —los corchetes del parámetro tratados
   como separador— que la segunda corrida destapó: también cerrado.)
2. **`TD-197`** — `PG_BIN` fijado a `/usr/lib/postgresql/16/bin`. El ejecutor de GitHub trae otra versión, así
   que `initdb` no existía y las pruebas que piden PostgreSQL se omitían **por configuración**, lo que basta
   para que una corrida no sea satisfactoria. Ahora los binarios se buscan. Cerrada.
3. **El informe mudo** — un fragmento en rojo decía cuántas pruebas fallaron y no cuáles, porque el desglose
   por archivo vive en el artefacto. El flujo lo imprime ahora. Sin esto, nada de esta clasificación habría
   sido posible.

## Clase 3 · Regresión real

**Dos, ambas reparadas y medidas en los dos modos:**

- **`TD-193`** — dos guardas de aislamiento confundían una **mención** con una **lectura**: la entrada de
  corrección de este ciclo nombra el módulo que corrigió. No era una brecha —el registro no importa nada—,
  pero dejaba dos pruebas en rojo. Regla hecha precisa por AST, con control negativo en las dos direcciones.
- **Las pruebas de la ventana del candidato** — ocho pruebas de plomería y aislamiento del sitio afirmaban un
  conjunto exacto de fallas y no contemplaban que, con el núcleo CANDIDATE, el ensamble añade su negativa de
  linaje. Resueltas como las 17 anteriores, y medidas **en los dos modos**: 29/29 con y sin vista previa.

## Lo que esta clasificación NO dice

No dice que las 35 fallas fueran todas del tiempo de espera. Dice que **los cinco archivos rojos no
terminaron**, que de ellos **dos están confirmados en verde** por medición directa, y que **los otros tres
siguen sin confirmar**. Tampoco dice que la certificación vaya a salir limpia: lo dirá la corrida.
