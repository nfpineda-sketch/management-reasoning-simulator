# Los diez niveles de integración: ejecutar no es sustituir

**Decisión que lo autoriza:** punto 4 del mandato del 2026-12-29 — «Reporta estos niveles por separado. **No quiero
confundir una cobertura de ejecución del 80 % con una sustitución efectiva del motor heredado del 80 %.**»

La frase resultó literal: la cobertura de ejecución es **64,5 %** por lo que un adaptador registrado declara, y la
sustitución efectiva es **6,5 %**. Medir los dos denominadores de esa cobertura fue, además, lo que impidió inflarla
(§5).

## 1. Los diez niveles, medidos

| # | nivel | hoy |
|---:|---|---:|
| 1 | caso declarado por el banco | **31** |
| 2 | caso anclable por un adaptador registrado | **20** |
| 3 | curso ejecutable sobre el núcleo | **20** |
| 4 | familias con mecanismos específicos activos | **10** |
| 5 | familias con intervenciones mapeadas | **9** |
| 6 | casos con observables producidos por el núcleo | **21** |
| 7 | **casos con observables leídos por la aplicación** | **2** |
| 8 | casos que siguen dependiendo del motor heredado | **31** |
| 9 | familias con adaptador certificado | **6** de 10 |
| 10 | casos validados clínica o educativamente | **0** |

## 2. La comparación que el punto 4 exige

| | casos | de 31 | significa |
|---|---:|---:|---|
| **cobertura de ejecución** | 20 | **64,5 %** | el núcleo corre un curso completo del caso, en sombra |
| **sustitución efectiva** | 2 | **6,5 %** | la aplicación **lee** del núcleo al menos un observable de ese caso |

La diferencia son los 18 pacientes cuyo curso el núcleo calcula y **nadie lee**.

**El nivel 7 es el que decide.** `COMMON_VIEW_READERS` está vacío en los dos módulos de vista, así que por la vía
ordinaria la cifra es cero. Lo que la levanta a dos es la autoridad de desarrollo de presión de GI
(`GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V11`), **sólo** en el entorno de desarrollo y **sólo** `sbp`, `dbp` y
`map`. La fila lo dice en vez de dejar un dos sin condición.

El **nivel 8 sigue en 31**: tener la presión del núcleo no libera del heredado, porque todo lo demás que el
residente ve —frecuencias, saturación, relleno, consciencia— sigue viniendo del motor de familias.

## 3. Dos defectos de la medición, hallados y corregidos

Ninguno era del sistema; los dos habrían falseado el informe:

1. **`LIVE_GRANT` es un diccionario, no un objeto.** Leerlo con `getattr` devolvía `None` en silencio y daba un
   **cero falso** en el nivel 7 que parecía una medición. Un cero por no saber leer no es un cero medido.
2. **`sorted()` sobre los escritores lanza `TypeError`** y el `except` se lo tragaba devolviendo una tupla vacía.
   El nivel 6 decía 18 cuando eran 21, y producía tres «casos que corren sin producir observables» inexistentes.
   Leídos por su `id`, esos tres no existen.

## 4. Lo que estos niveles NO dicen

- no dicen que un caso que corre esté bien: correr es ejecutar, no ser clínicamente correcto;
- no dicen que un mecanismo activo esté calibrado ni aprobado;
- no miden la calidad de las trayectorias, que es lo que una revisión docente mira;
- el nivel 10 es **cero** y lo dice: ninguna trayectoria del núcleo está validada clínica ni educativamente. Lo que
  existe son ratificaciones **para desarrollo**.

## 5. Los DOS denominadores del nivel 2

Añadido el 2026-12-29, cuando la guarda de aislamiento rechazó que el adaptador registrado de ACS leyera la regla
de desarrollo. Hay dos preguntas distintas y confundirlas sobreestima la integración:

| pregunta | cifra | significa |
|---|---:|---|
| ¿qué declara un adaptador registrado? | **21** | lo que la aplicación podría correr hoy sin cruzar ninguna frontera |
| ¿qué alcanza la regla de desarrollo? | **25** | lo que ancla y corre cuando se mide desde un arnés |

Los **seis** de la diferencia son los cinco casos de ACS que su adaptador certificado no declara, más
`pulmonary_edema_75f`, que el suyo tampoco. Y **dos** casos no anclan por ninguna vía:
`anaphylaxis_63m_betablocked` y `bradycardia_avb3_78f`, los dos con `ArrivalNotAnchorable`, nombrados en vez de
desaparecer del denominador.

Mover esos seis del segundo denominador al primero **no es un cambio de cableado**: el núcleo rechaza por su propio
camino las familias sin mapeo de arribo certificado (`UnsupportedScenario`, P2D-8), y un módulo raíz de la
aplicación no puede leer el paquete de sólo desarrollo. Es una **decisión metodológica docente**.
