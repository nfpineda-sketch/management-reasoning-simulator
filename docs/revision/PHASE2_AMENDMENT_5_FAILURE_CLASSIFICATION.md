# Las 35 fallas de la certificación, clasificadas

> ## CORRECCIÓN (2026-12-21, el mismo día): la clase 1 de este documento estaba MAL
>
> Lo que sigue decía que los cinco archivos rojos «no habían terminado» y que el tiempo de espera fabricaba el
> rojo. **Es falso, y el error es mío.** `archivos_sin_terminar` **no** significa «no terminó»: el ejecutor lo
> define como «pytest salió con un código distinto de 0 y de 5», y **el código 1 significa «hubo fallas»**. Un
> archivo que termina perfectamente con una falla cae en esa lista. Leí el nombre del campo en vez de su
> definición.
>
> **La corrida focalizada lo zanjó.** Con 20 000 s por archivo, los cinco **terminaron sus pruebas** —65, 80,
> 72, 65 y 53 pruebas en 2354, 1809, 1446, 1112 y 893 segundos, todos holgadamente dentro del límite— y aun así
> dieron **21 fallas**. Son **fallas reales**, no artefactos del tiempo de espera:
>
> | Archivo | Pruebas | Fallas | Segundos |
> |---|---|---|---|
> | `test_clinical_core_tone_domain.py` | 65 | **8** | 2354 |
> | `test_clinical_core_systemic_stress.py` | 80 | **4** | 1809 |
> | `test_clinical_core_distributive_tone.py` | 72 | **3** | 1446 |
> | `test_clinical_core_opioid_migration.py` | 65 | **3** | 1112 |
> | `test_clinical_core_oxygenation_link.py` | 53 | **3** | 893 |
>
> **Lo que sí sigue en pie** de la clase 1: el fragmento 0 corrió cero pruebas y salió fallido, y el límite de
> 2400 s **sí** era insuficiente —subirlo era necesario—. Lo que no sigue en pie es la conclusión: subirlo **no**
> explica las 21 fallas.
>
> **Y lo que mi propia medición local no demostraba:** las seis pruebas de reconstrucción de `oxygenation_link`
> y `opioid_migration` pasan (6/6 en 2182 s), pero esos dos archivos tienen **3 fallas cada uno en OTRAS
> pruebas**. Medir seis pruebas de un archivo de 53 y 65 no dice nada del resto. Ése fue el segundo error.
>
> Es exactamente contra lo que advertía el encargo: **no dar por cerrada una clase por haber corregido una causa
> probable**. Queda como aviso y no se borra.
>
> Reparado además lo que lo hizo posible: el campo está documentado donde vive, el informe lo etiqueta como
> «salida distinta de cero (fallas o interrupción)» y ahora imprime **los nombres de las pruebas rojas** desde el
> JUnit XML, que es lo que faltaba desde el principio.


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
