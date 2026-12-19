# Demostración medida: ejecutor anterior frente a verificación escalonada

Todo lo que sigue está **medido**, no estimado. Mismo commit, mismo subconjunto, misma máquina, 4 particiones,
corridas **consecutivas y nunca simultáneas** (dos ejecutores compitiendo por 4 núcleos no se pueden comparar).

- **Candidato:** `cb222d2` (rama `clinical-encounter-v0.13`), en un **worktree separado** y limpio, para que el
  desarrollo en el árbol principal no invalide ninguna corrida.
- **Máquina:** contenedor de desarrollo, 4 núcleos, 16 GB, Python 3.11.18.
- **Ejecutor anterior:** `.claude/skills/verificar-y-entregar/scripts/suite_particionada.py` (reparto por tamaño
  de archivo, una partición = un proceso de pytest con muchos archivos).
- **Ejecutor nuevo:** `.claude/skills/verificar-y-entregar/scripts/verificacion.py` (reparto por tiempo medido,
  cola compartida, un proceso por archivo, manifiesto conciliado).

---

## 1. Lo que ya se sabía antes de medir

Cuatro corridas consecutivas de la suite completa con el ejecutor anterior terminaron **sin resultado
utilizable** (una invalidada por edición concurrente, una cancelada, una que agotó el tiempo de espera y contó
**cero** pruebas pese a haber ejecutado miles, y una que murió sin dejar resumen y dejó dos huérfanos). El
proyecto **nunca** ha tenido una certificación integral completa con ese ejecutor en este ciclo. Esa es la
línea de base real, y no se puede expresar como un porcentaje.

---

## 2. Subconjunto A · `test_phase2_*.py` (11 archivos, 363 pruebas)

| | Ejecutor anterior | Ejecutor nuevo | Diferencia |
|---|---:|---:|---:|
| reloj de pared | **53 s** | **43 s** | −10 s (**−19 %**) |
| pruebas ejecutadas | 363 | 363 | = |
| fallas / errores | 0 / 0 | 0 / 0 | = |
| **conciliación contra el manifiesto** | **no la hace** | 363 esperadas / 363 vistas / 0 faltan / 0 duplicadas | — |
| tiempos por archivo | no los deja | los deja (`tiempos_medidos.json`) | — |

Reparto del ejecutor anterior, por tamaño (tiempo real de cada partición, del propio JUnit XML):

| Partición | Archivos | Pruebas | Segundos |
|---|---:|---:|---:|
| 0 | 2 | 52 | 4,0 |
| 1 | 3 | 94 | **51,7** |
| 2 | 3 | 60 | 32,6 |
| 3 | 3 | 157 | 10,5 |

**Desequilibrio: 47,7 s entre la partición más lenta y la más rápida.** La partición 3 hizo **tres veces** las
pruebas de la 1 en **un quinto** del tiempo: el tamaño del archivo y el número de pruebas no dicen nada del
costo.

Lo que midió el ejecutor nuevo, archivo por archivo (de ahí sale la base de tiempos):

| Segundos | Pruebas | Archivo |
|---:|---:|---|
| 40,2 | 18 | `test_phase2_amendment_2_mutants.py` |
| 28,9 | 5 | `test_phase2_closure.py` |
| 6,3 | 59 | `test_phase2_amendment.py` |
| 5,5 | 27 | `test_phase2_amendment_artifacts.py` |
| 4,9 | 49 | `test_phase2_amendment_3_lineage.py` |
| 4,2 | 32 | `test_phase2_amendment_2_families.py` |
| 3,6 | 21 | `test_phase2_amendment_lineage.py` |
| 2,7 | 34 | `test_phase2_amendment_2_gi_matrix.py` |
| 2,4 | 39 | `test_phase2_amendment_3_physiology.py` |
| 2,0 | 66 | `test_phase2_amendment_2_physiology.py` |
| 1,6 | 13 | `test_phase2_amendment_2_lineage.py` |

**Honestidad sobre este 19 %:** en este subconjunto el **piso** es 40,2 s —el archivo más caro, que ningún
reparto puede partir—, y el ejecutor nuevo terminó en 41,8 s de cómputo: 1,6 s por encima del piso teórico.
El 19 % no es la mejora del reparto: es **casi todo** lo que este subconjunto permitía mejorar. En un
subconjunto donde ningún archivo domine, la mejora esperable es otra; por eso está el subconjunto B.

---

## 3. Subconjunto B · `test_phase3_t*.py` (24 archivos, 5 de ellos de página real)

Este subconjunto es el interesante: 24 archivos, de los cuales **cinco levantan la página real** con `AppTest`.
Aquí ningún reparto por tamaño puede acertar.

| | Ejecutor anterior | Nuevo, **sin** base de tiempos | Nuevo, **con** base de tiempos |
|---|---:|---:|---:|
| reloj de pared | **1 022 s** | **743 s** | **642 s** |
| pruebas | 1 107 | 1 107 | 1 107 |
| fallas / errores | 0 / 0 | 0 / 0 | 0 / 0 |
| omitidas | 3 | 3 | 3 |
| conciliación | **no la hace** | 1 107 / 1 107, 0 faltan | 1 107 / 1 107, 0 faltan |

Reparto del ejecutor anterior, por tamaño (seis archivos cada partición, tiempo real del JUnit XML):

| Partición | Archivos | Pruebas | Segundos |
|---|---:|---:|---:|
| 0 | 6 | 154 | 21,8 |
| 1 | 6 | 212 | **1 021,2** |
| 2 | 6 | 299 | 369,8 |
| 3 | 6 | 442 | 189,3 |

**La partición más lenta tardó 47 veces lo que la más rápida.** Tres de las cuatro terminaron en los primeros
seis minutos y dejaron tres núcleos ociosos mientras la cuarta trabajaba sola **once minutos más**. Las seis
tareas de la partición 1 no comparten nada salvo haber caído en el mismo montón por el tamaño de sus archivos.

Lo que el ejecutor nuevo midió, archivo por archivo (los seis más caros de los 24):

| Segundos | Pruebas | Archivo |
|---:|---:|---|
| **563,8** | 52 | `test_phase3_turn_page.py` |
| 245,1 | 46 | `test_phase3_tone_review_page.py` |
| 221,1 | 38 | `test_phase3_titration_review_page.py` |
| 158,0 | 30 | `test_phase3_trajectory_rereview_page.py` |
| 121,4 | 14 | `test_phase3_trajectory_review_page.py` |
| 118,8 | 12 | `test_phase3_turn_review.py` |

Suma de los 24 archivos: **1 533 s** de cómputo. Con cuatro trabajadores, el piso teórico no es 1 533 / 4 = 383 s,
sino **563,8 s**: el archivo más caro **no se puede partir** y vale el 37 % de todo el subconjunto. Ése es el
límite real de cualquier reparto, y el dato más accionable de toda la demostración.

### Lo que añade la base de tiempos, medido aparte

La columna «sin base de tiempos» es el ejecutor nuevo **la primera vez** que ve estos archivos: no sabe cuánto
cuesta ninguno, los reparte por la mediana y aun así gana 279 s (−27 %) sólo por usar una cola compartida en vez
de montones fijos. La columna «con base de tiempos» es la **segunda** corrida, ya con los tiempos de la primera:
gana otros 101 s (−13,6 % sobre la anterior, **−37,2 % sobre el ejecutor anterior**).

Con la base caliente, el reparto previsto fue: `test_phase3_turn_page.py` **solo** en su partición (563,8 s
previstos) y las otras tres con 315, 340 y 314 s. El reloj final fue de **637,9 s, exactamente el tiempo de ese
archivo**: la corrida ya está limitada **sólo** por su archivo más caro, que es el óptimo de un esquema de un
proceso por archivo. El propio archivo tardó 637,9 s con la base caliente y 563,8 s con la fría, porque al
arrancar primero compite con los otros tres trabajadores; el reloj total baja igual, porque lo que antes
esperaba al final ahora corre en paralelo.

### El siguiente cuello de botella ya tiene nombre

Con 1 638 s de cómputo repartidos en 638 s de reloj sobre cuatro núcleos, la eficiencia es 2,57×, no 4×: las
otras tres particiones terminaron hacia el minuto seis y dejaron tres núcleos ociosos **cinco minutos**
esperando a `test_phase3_turn_page.py`. **Ningún reparto puede arreglar eso.** Las únicas palancas que quedan
son partir ese archivo en dos, o paralelizar dentro de él. Ninguna de las dos se hace aquí: tocar un archivo de
pruebas para que corra más rápido es un cambio de pruebas, y éste es un cambio de ejecutor.

---

## 4. Lo que el número no dice

El reloj es la parte menos importante de esta comparación.

1. **El ejecutor anterior no puede detectar que le faltan pruebas.** No tiene manifiesto: suma lo que los XML
   digan y declara `valida: true` si la huella no cambió. Una partición que expira aporta cero y el total
   queda silenciosamente menor. El ejecutor nuevo concilia **identificador por identificador** y se pone rojo
   si falta uno, sobra uno o se repite uno.
2. **El ejecutor anterior no deja nada si muere.** Escribe el resumen al final. El nuevo escribe cada archivo
   terminado con `fsync`: una corrida que muere a la hora deja esa hora de trabajo utilizable y reanudable.
3. **Reanudar estaba prohibido, no resuelto.** El anterior exige un directorio nuevo. El nuevo reanuda, pero
   **sólo** si el candidato, el manifiesto, el entorno y la configuración son los mismos; si una difiere, se
   niega y dice cuál.
4. **El tiempo de espera estaba en el lugar equivocado.** Era por partición (una hora para veinte archivos), de
   modo que un archivo colgado se llevaba por delante a los diecinueve que compartían su proceso. Ahora es por
   archivo.
5. **Los huérfanos.** El anterior mataba el envoltorio `timeout` y dejaba vivo al pytest de abajo; limpiar
   exigía `pkill -f`, que en una ocasión mató una corrida válida. El nuevo abre un **grupo de procesos** por
   archivo y lo mata entero, por identificador, nunca por patrón.

---

## 5. Resumen de lo medido

| Subconjunto | Archivos | Pruebas | Anterior | Nuevo (frío) | Nuevo (tibio) | Ahorro real |
|---|---:|---:|---:|---:|---:|---:|
| A · `test_phase2_*.py` | 11 | 363 | 53 s | 43 s | — | **−19 %** (piso: 40 s) |
| B · `test_phase3_t*.py` | 24 | 1 107 | 1 022 s | 743 s | 642 s | **−37 %** (piso: 564 s) |

En los dos subconjuntos el ejecutor nuevo ejecutó **exactamente las mismas pruebas** con **los mismos
resultados**, y además las concilió una por una contra el manifiesto, cosa que el anterior no hace.

## 6. Lo que esta demostración **no** mide

1. **La suite completa.** No se ha corrido entera con ninguno de los dos ejecutores en este ciclo: con el
   anterior se intentó cuatro veces sin resultado utilizable, y con el nuevo todavía no se ha intentado. El
   ahorro sobre las 15 094 pruebas **no está medido** y no se declara. Por la estructura que sí se midió
   —cuatro archivos de página real valen la mitad de un subconjunto de veinticuatro— es razonable esperar que
   el ahorro se parezca más al del subconjunto B que al del A, pero eso es una **expectativa, no una medición**.
2. **El tiempo de recolección del manifiesto**, 73 s, es un costo **nuevo** que el ejecutor anterior no pagaba.
   Está incluido en los relojes de arriba. Es lo que cuesta poder afirmar que no falta ninguna prueba.
3. **Otra máquina.** Todo está medido en un contenedor de 4 núcleos. La base de tiempos de `tiempos.json` es de
   esta máquina; en otra, el reparto será peor hasta que se vuelva a medir allí.
4. **La integración continua.** El flujo está escrito y nunca se ejecutó.
