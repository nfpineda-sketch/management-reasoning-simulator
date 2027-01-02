# Cierre del mandato de continuidad nocturna del 2027-01-01

**Qué es.** El informe final que pide el **punto 36**. No repite el informe consolidado de la jornada
(`docs/JORNADA_2027-01-01_INFORME_CONSOLIDADO.md`, apartados A–G): lo **cita** y añade lo que esta noche midió
después de él. La regla de eficiencia prohíbe duplicar el mismo análisis extenso en dos documentos.

**La advertencia que gobierna todo lo demás.** El punto 36 dice que el informe debe describir «el último estado
realmente comprobado, no resultados esperados». Lo que sigue son cifras medidas sobre el árbol publicado, con su
procedencia; donde no medí, lo digo.

---

## 1 · La condición de cierre del punto 35: **no alcanzada**

El objetivo mínimo era «la primera familia clínica íntegramente gobernada por el núcleo fisiológico común, con
sustitución demostrada y encuentros completos». **Familias íntegramente gobernadas: 0.**

La más cercana es la hemorragia digestiva, con **3 / 24**
campos gobernados por el núcleo y 21 campos los gobierna el motor heredado.

Esto no es una estimación: es la cifra 8 de las ocho métricas, derivada de la cifra 2. Mientras valga 0, la
certificación verde no cierra nada — que es exactamente lo que el mandato dijo al abrir.

**Y ahora la condición es decidible, no una impresión** (punto 19, `TD-3450`). Cinco requisitos, cada uno medido:
**0 de 5 cumplidos**. De las siete situaciones que el punto 19 enumera, el conjunto sellado de las veinte
trayectorias cubre **5**: no contiene **ninguna** que pida control definitivo de la fuente —las veinte ejecutan 12
acciones distintas en total y ninguna lo nombra con ningún vocabulario— ni **ninguna** cuyo primer tratamiento
llegue tarde. El requisito que ata no es ése, sino que el núcleo gobierne los campos del encuentro, porque exige
campos que hoy ni siquiera viajan desde la sala. `docs/PHASE17_GI_CLOSURE_CONDITION.md`.

## 2 · El denominador, resuelto (punto 6)

Ocho métricas separadas, medidas por `test_integration_metrics_analysis` y fijadas por 11 pruebas que exigen la
procedencia de cada una y prohíben que vuelva a existir un campo que las sume.

| # | métrica | hoy |
|---|---|---|
| 1 | campos de la **sala** gobernados | **0 / 17** (techo hipotético 7 / 17) |
| 2 | campos del **encuentro** gobernados | **3 / 24** con la capa puesta |
| 3 | mecanismos **efectivamente sustituidos** | **1** |
| 4 | mecanismos **heredados retirados** | **1** |
| 5 | adaptadores **registrados** | **11** |
| 6 | adaptadores **certificados** | **6** |
| 7 | familias **ejecutables** sobre el núcleo | **6** |
| 8 | familias **íntegramente gobernadas** | **0** |

Detalle y lo que cada cifra **no** es: `docs/PHASE17_INTEGRATION_DENOMINATOR.md`.

## 3 · Las seis pruebas causales, con una sola definición (punto 31)

Tres líneas informaron 4/6, 3/6 y 2/6 **con tres criterios distintos**, porque no existía en el árbol ninguna
enumeración de las seis. Ahora existe.

| dominio | pasa | qué le falta |
|---|---|---|
| `gi_pressure` | **6 / 6** | — |
| `gi_laboratory` | **2 / 6** | ITS_INPUTS_ARE_CORRECT, ITS_READERS_USE_THAT_VALUE, THE_LEGACY_STOPPED_GOVERNING_IT, THE_SYSTEM_FAILS_EXPLICITLY |
| `gi_intravascular_volume` | **4 / 6** | ITS_READERS_USE_THAT_VALUE, THE_LEGACY_STOPPED_GOVERNING_IT |
| `gi_acid_base` | **3 / 6** | ITS_READERS_USE_THAT_VALUE, THE_LEGACY_STOPPED_GOVERNING_IT, THE_SYSTEM_FAILS_EXPLICITLY |

**Hallazgo material:** a los **3** dominios que no son sustitución les
faltan siempre **las mismas dos** pruebas — «que sus lectores usan ese valor» y
«que el heredado dejó de gobernarlo» —. Derivado, no afirmado: **9 celdas en rojo,
2 problemas distintos**. Las dos son la misma cosa vista desde dos lados, que es lo
que una concesión concede. **No** significa que conceder baste: resuelve dos de las seis.

**Segundo hallazgo:** la sexta prueba es **ambigua** — «falla explícitamente» admite que falle la capa o que falle el
encuentro — y ésa es la razón medida de que las cifras no coincidieran. Se adoptó la lectura estricta.
`docs/PHASE17_CAUSAL_SUBSTITUTION.md`.

## 4 · El modo degradado (punto 7, `TD-3004`)

Implementado y medido, con las cuatro semánticas que el mandato fijó. El hallazgo fue que pausar en **todo**
`STOPPED` violaba la otra mitad del mismo punto: en el brazo del centinela conservaba la llegada (88/54/65) durante
45 minutos, que es «congelar un valor y presentarlo como estabilidad clínica». Se separó `STOPPED` de
`NEVER_GOVERNED`, con el control medido de que donde la autoridad gobernó el dominio queda con lo que ella gobernó
y las 3 escrituras heredadas se retiran nombradas. `docs/PHASE17_DEGRADED_SEMANTICS.md`.

## 5 · La enumeración del Trace, adoptada (punto 25, `TD-2900`)

Ocho piezas y siete dimensiones, leídas de sus fuentes y no copiadas, con la adopción citando la decisión que la
concede y un control que comprueba que nadie «completó» la cifra inventando cuatro nombres.

## 6 · Lo que las cuatro líneas de GI midieron

Integradas en `phase-13-integration`: modo degradado, laboratorio y control de la fuente, llegada y balance
intravascular, lactato y vía ácido-base. La quinta, consciencia y perfusión, **seguía corriendo al cerrar este
documento**.

Cifras suyas que conviene no perder: la respuesta por unidad de transfusión **emerge** del estado (0,8122 a 1,1419
g/dL) contra el 0,85 fijo del heredado; la cuenta de conservación cierra exacto; el ardor ácido **cae 82 minutos
mientras el paciente empeora**; recuperarse **se lee como hipoventilación** (PaCO₂ de reposo implícita 51,10 mmHg);
los dos pacientes de GI tienen la **misma cascada** sin tratar; los ocho finales del colapso son **artefactos** al
horizonte publicado.

## 7 · Premisas mías que la medición falsificó

* **`GI-D3` no está «resuelta a favor de P2K-2»** en el código. Las tres magnitudes existen, pero el adaptador
  registrado deja las tres en `None` y el núcleo rehúsa el gas. El mandato la da por decidida; el árbol no la
  declara. Y declararla hoy, medido, **arregla una prohibición del punto 13 y rompe una o dos**.
* **Las dos corridas de certificación de la Enmienda 8 no se contradicen.** Comprobado en CI: `53053992665`
  (31-dic, `27cb445e`, con vista previa, 22 046 pruebas) es la **certificación** que el registro sella;
  `53150065735` (1-ene, `04cf63b7`, 22 295) es la **confirmación posterior sin vista previa**. Las dos verdes, y
  son pasos distintos del mismo cierre.
* **El tramo duplicado lo introdujo mi propio commit** `bcf5922c`, que existía para evitarlos: insertó el reclamo
  **encima** de un hueco con la misma clave. Lo halló otra línea midiendo la fuente por AST, no el verificador.
* **Publiqué `03a59f80` con una guarda de aislamiento en rojo**, porque compuse su bloque de verificación de memoria
  en vez de preguntárselo al selector. La causa de fondo era del selector y quedó reparada.

## 8 · Qué NO es integración fisiológica, y no se contó como tal

Punto 33, literal: aumentar el número de pruebas, reparar el ejecutor, regenerar documentos, registrar adaptadores,
calcular cantidades que nadie lee, mostrar etiquetas sin gobernar su fuente, **sobrescribir resultados del
heredado**, retirar dependencias transitorias que no sustituyen fisiología. Las ocho métricas están construidas para
que ninguna de esas cosas suba una cifra, y hay pruebas que lo comprueban sobre la salida.

## 9 · Estado de las barreras

`COMMON_CORE_RUNTIME_AUTHORITY` sigue en **`False`**. El lector, `clinical_core/`, `clinical_cases.py`,
`validation/`, los baselines, las concesiones y las instantáneas **no se tocaron**. Ningún registro sellado se
reescribió. `demo-estable` intacta en `b3c9c58a`. Sin PR, sin merge a otra rama, sin despliegue.

## 10 · Lo que nadie ha revisado

**Ninguna persona docente ha revisado nada de esta jornada.** Ni las trayectorias, ni las magnitudes provisionales,
ni los candidatos. Nada de lo medido aquí es validación clínica ni educativa, y ninguna cifra de este informe lo
sugiere.

## 11 · Magnitudes provisionales que esperan revisión humana

El punto del cristaloide (`e` 0,213115961 · `s` 0,835 · `τ` 60,624); la tasa 8,970853509 con su escala
2697,136369656; los tres del relleno de plasma (0,5 · 120 · 1000); las tres ganancias del candidato ácido-base; la
PaCO₂ de reposo implícita de 51,10 / 47,71 mmHg; y el HCO₃ de 3,86 mEq/L a 240 minutos que la compuerta produciría.

## 12 · El punto exacto de reanudación

Lo que desbloquea más, medido: **las dos pruebas causales que faltan en los tres dominios**. Las dos las concede una
concesión docente de desarrollo que dé al núcleo lectores reales y retire al heredado de ese dominio. Después, y en
este orden: `TD-3102` (cuál de las cuatro cifras del arribo cede, que es la única conducta que no se arregla con
una regla sin magnitud), `C-D36` (que las once magnitudes de un punto de desarrollo viajen juntas; barata y sin
efecto clínico), `GI-D5` (b), y sólo entonces `GI-D3` tiene sentido clínico.

