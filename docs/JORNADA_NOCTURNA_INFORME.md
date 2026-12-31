# Informe de la ejecución nocturna · integración efectiva del motor fisiológico común

Rama de consolidación **`phase-13-integration`**, cabeza **`52dce8d8`**, local == remoto. `demo-estable` intacta en
`b3c9c58a`: no se tocó, no se recreó y no se publicó nada experimental como si fuera la estable.

Este informe separa, en cada línea, lo **implementado**, lo **ejecutado**, lo **integrado**, lo **certificado** y lo
**validado**. Al término de la noche **no hay nada nuevo certificado y nada validado clínica ni educativamente**.

## 1. Los indicadores del mandato, con su ANTES y su DESPUÉS

| indicador | ANTES | DESPUÉS | cómo se midió |
|---|---:|---:|---|
| observables gobernados por el núcleo en el laboratorio | **9 / 17** | **12 / 17** | panel de una **sesión real**, `gi_bleed_57m`, minuto 0 |
| ídem contando las etiquetas de regla fijada | 9 / 17 | **15 / 17** | la misma sesión, cifra informada **aparte** |
| campos que el núcleo no produce en absoluto | 4 | **2** | `respiratory_support`, `work_of_breathing` |
| intervenciones conectadas | **4 / 6** | **5 / 6** | el control de la fuente **sí llega** al mecanismo |
| Enmienda 7 | `CANDIDATE` | **`CANDIDATE`** | el nivel 3 **no pasó**: 226 fallas reales |
| autoridades previamente concedidas | restablecidas | **sin cambio** | ninguna se amplió ni se retiró |
| `COMMON_CORE_RUNTIME_AUTHORITY` | `False` | **`False`** | sin tocar |
| piloto con residentes | pospuesto | **pospuesto** | sin tocar |

**La cifra de observables se informa en dos números a propósito.** `12 / 17` cuenta lo que el núcleo produce entero.
Los tres campos que llevan la cuenta a `15 / 17` tienen el **número** del núcleo y la **palabra** del motor heredado,
copiada y fijada contra su fuente: contarlos juntos sería presentar una regla prestada como física migrada.

## 2. Lo que no se consiguió, dicho primero

**La Enmienda 7 no se certificó, y no se promovió.** El nivel 2 pasó limpio sobre el candidato `93d0a100`
(corrida `52839983511`: cuatro fragmentos, 0 fallas, 0 errores, 0 omisiones por configuración), pero **el nivel 3
quedó saltado en esa corrida** y, despachado aparte, salió **rojo**: 20 777 pruebas, **226 fallas** en 79 archivos.

El triaje independiente estableció que **no es circularidad de la vista previa** —`test_runtime_authority_e2e.py` y
`test_runtime_shadow_evidence.py` salen verdes bajo ella— y que **el rojo no habla de la enmienda**: la Enmienda 7
se abrió 180 commits antes del candidato. Su lectura, con la mitad del barrido cerrado, es que **no son 226
problemas sino un puñado de causas raíz**: sólo una función eliminada en una reescritura explica 24 fallas en cuatro
archivos, y «el conjunto publicado era de diez corridas y hoy son quince» explica 6 más.

Decisión tomada y sostenida: **no se declara certificada una etapa que no completó sus requisitos**, que es
literalmente lo que el mandato ordena. La promoción, la confirmación sin vista previa y la reconciliación de
concesiones quedan **preparadas y no hechas**.

## 3. El hallazgo que vale más que las cifras: tres «decisiones de magnitud» que eran traslados

Tres piezas que parecían exigir elegir un número **ya tenían la respuesta escrita en el repositorio**. Ninguna
magnitud nueva se eligió, se calibró ni se aprobó.

**(a) La vía ácido-base de GI (`GI-D3`).** Las tres ganancias de P2K-2 valen **lo mismo en las 13 familias que las
declaran** y coinciden dígito a dígito con el candidato que el núcleo ya validó; el gas de llegada **lo escribe el
banco** (`gi_bleed_57m`: HCO₃ 17,3 y PaCO₂ 31,0; `gi_bleed_72f`: 19,8 y 33,0), con la regla de traslado ya aplicada
en 13 de 15 casos, y la ida y vuelta cierra (7,3696 contra 7,37; 7,40103 contra 7,40). Lo que queda **no es un
número**: es la pregunta clínica de si una hemorragia digestiva produce ácido por el mismo acoplamiento
déficit → ácido que un infarto.

**(b) Las dos etiquetas de perfusión.** Los cortes están en el motor heredado y el relleno capilar ya lo gobierna el
núcleo: se copiaron y se **fijaron por AST contra su fuente**, conservando la banda de histéresis de 0,75 s.

**(c) La palabra del estado mental (`C-D4`).** El mapeo nivel → palabra ya está declarado uno a uno en el motor, y
el rango y el orden coinciden con los del núcleo, con **dos coincidencias literales**. `C-D4` **se estrecha, no se
cierra**: la pregunta pasa a ser si el índice del núcleo y el nivel del motor son **el mismo nivel clínico**.

## 4. Lo que la noche destapó y no estaba buscado

**El lactato de GI no está congelado: está desacoplado de la entrega de oxígeno.** En una hora de hemorragia activa,
con la hemoglobina en 6,7 g/dL, la PAM cayendo 11,4 mmHg y 150 mL perdidos, el lactato sube **0,045 mmol/L**. De las
siete cantidades del oxígeno que la jornada del 2026-12-22 separó, **sólo la demanda es un campo del estado
auxiliar**; las otras seis no lo son, y **ninguna entrada de llegada crea el canal** (probado con tres sondas). El
núcleo **se niega** a aceptar una severidad de llegada que no nombre su procedencia, que es la disciplina
funcionando. Las dos decisiones quedan enunciadas: **cuál es la demanda metabólica de llegada de alguien que
sangra** —que pesa varias veces más que la deuda, medido— y, antes que cualquier número, **si la entrega de oxígeno
debe ser parte del estado de esta familia**, que sería una enmienda y no un parámetro.

**Dos piezas pasaban sus pruebas y no llegaban a la pantalla.** Las etiquetas y la palabra devolvían cero lecturas en
una sesión real por dos defectos de plomería: los lectores no existían en la sesión de sombra, y buscaban `crt_s`
entre los canales de estado, donde no está porque es un **derivado**. Es el caso exacto que el mandato prohíbe
contar como integrado. Reparado y medido **abriendo la sesión**, no en un arnés.

**Una medición publicada del punto 4 decía «cero» donde hay 53.** El triaje halló que el resolvedor del punto de
región devuelve **el extremo superior** ante cualquier nombre no declarado, sin validar, en cinco de seis
adaptadores. La única familia que **sí** validaba —`gi_bleed`, la única con autoridad viva— fue la única que lanzó, y
el arnés se tragó la excepción: la tabla publicada dice que tiene **0** mecanismos específicos activos y tiene **53**.
La guarda que falla cerrado está escrita y **deliberadamente fuera** del SHA integrado, porque ponerla y repuntar los
cinco sitios que pasan un punto inválido es **un solo cambio** que vuelve a medir cifras publicadas, no una
reparación.

**El arribo que el mandato ordenó adoptar rompe la coherencia cronotrópica de su propio caso.** Con el adaptador
registrado y el perfil comprometido, `acs_54m_inferior` declara una intrínseca de 58,0 y, con el estímulo simpático
de 0,156, la descomposición predice **61,89 /min** contra los **58,0** autorizados: **+3,89 /min**. El caso era
exacto y deja de serlo. Es una **contradicción entre dos fuentes** —la adopción ordenada y la coherencia que el mismo
mandato pide verificar—, y por eso **no se resolvió en silencio**: queda con sus tres salidas posibles (bajar el
impulso, declarar otra intrínseca, o que el canal no lea ese caso) y una guarda que congela las excepciones de hoy
una a una con su magnitud, de modo que un caso nuevo rompe la construcción.

## 5. Lo publicado, línea por línea

| línea | rama | cabeza | estado |
|---|---|---|---|
| GI: gas, control de la fuente, etiquetas, palabra, lactato, alcance | `phase-13-gi-acid-base` | `493b1c26` | 6 commits |
| Triaje del nivel 3 | `phase-13-cert-triage` | `27a42820` | 4 defectos reparados; barrido a medias |
| Familias y brecha simpática | `phase-13-families` | `dbacedba` | guarda escrita, defecto abierto |
| Currículo, Trace y taller | `phase-13-curriculum` | `a6300f3b` | capturas **0/3 → 3/3** |
| Paquete de revisión y demostración | `phase-13-review-package` | `e2ed1b4f` | **50 trayectorias** preparadas |
| **Consolidación** | **`phase-13-integration`** | **`52dce8d8`** | 56/56, censo 370, índice sano |

De la línea curricular, dos resultados que merecen leerse: las tres capturas del Management Trace **llegan al
registro determinista** (0/3 → 3/3) y la regla «registrar una reevaluación no demuestra comprensión» se aplicó por
la raíz, con el efecto de que **los huecos suben** (Urgencia 30/3 → 29/4) y de que `R3-01` **deja de demostrar
equifinalidad**. Está dicho sin adornarlo, que es como debe estar.

## 6. La revisión clínica humana, preparada y no pedida

`docs/PAQUETE_REVISION_CLINICA_HUMANA.md`: **1 451 líneas generadas**, un solo texto, tres expedientes, **50
trayectorias**, las ocho piezas del mandato en el mismo orden para cada una, y un orden de desbloqueo por **regla
lexicográfica declarada** sobre cinco cantidades medidas —sin suma y sin ponderación, con una prueba que lo
demuestra—. **38 trayectorias son abribles hoy.** Ninguna persona docente ha revisado ninguna, no hay firma, veredicto
ni fecha inventada, y **no se interrumpió a nadie para pedirlo**.

## 7. Qué no se tocó, en toda la noche

`clinical_core/`, el lector (`family_parser.py`, `active_order_context.py`), `family_engine.py`,
`clinical_cases.py`, `cognitive_generator.py`, `validation/`, los baselines, las instantáneas, las concesiones,
`app.py`, `CLAUDE.md`, `demo-estable`. **Ningún registro sellado se reescribió**: el índice histórico sólo creció.
Ninguna autoridad se amplió, lo que ve un residente no cambió en nada, no se envió ninguna comunicación externa y no
se simuló ninguna revisión humana.

---

## 8. Cierre: las siete líneas integradas y el reparto final de las 226

Añadido tras el informe anterior, con los dos últimos agentes ya entregados.

**`phase-13-integration` = `49093494`**, con **siete** ramas: las cinco del informe más
`phase-13-families-ff` (`9b664efd`, cuatro commits que la rama publicada antes no tenía) y
`phase-13-point-guard` (`6755a5df`). Esta última **sustituye** a `phase-13-cert-triage`, que ya estaba integrada:
renumera a 855–862 once citas de deuda que apuntaban a `TD-845`–`TD-849`, que son de la línea de GI y dicen otra
cosa. El defecto lo introduje yo al integrar la rama equivocada, y queda reparado.

**Integrar dejó dos pruebas rojas, y las dos se repararon por su vía legítima:** el documento sucesor se regeneró con
su propio escritor, y el pin del índice histórico se movió **declarando qué entró** —de 161 a 165 registros, cinco
sucesores nuevos, ninguna entrada anterior reescrita, con el valor previo escrito al lado—. Lo que esa constante
protege no cambia: cualquier movimiento posterior vuelve a romperla.

### El reparto final de las 226, que cambia la decisión de promoción

**208 son defectos reales, y ninguna de las 226 se resuelve certificando.** La clase circular es **0 por
construcción**: la vista previa ya la había resuelto antes de la corrida, y los cuatro archivos de linaje salieron
verdes. Las causas, con cuántas explica cada una:

| nº | causa |
|---:|---|
| 27 | la matriz nombra una `AMENDMENT_8_INTRAVASCULAR_BALANCE` que el linaje no tiene — **un** archivo, **una** clave |
| 24 | una función eliminada en una reescritura sin avisar a sus tres consumidores — **reparada** |
| 12 | se pasa el **adaptador** donde va el nombre del punto — **un** archivo, y lo cazó la guarda que `gi_bleed` ya tenía |
| 11 | el conjunto publicado era de diez corridas y hoy son quince |
| 6 | documento publicado desincronizado de su código |
| 5 + 3 | `a1_text` y el lector del registro de deuda — **reparadas** |
| 61 | cifras, conjuntos y nombres de enmienda fijados contra un árbol que después creció |
| 59 | pendientes de leer una por una, en ~40 archivos (32 con **una** sola) |

**Qué pasó en esos 180 commits, medido y no supuesto:** se reescribieron arneses sin actualizar a sus consumidores, y
se fijaron cifras y conjuntos contra un banco y un linaje que después crecieron. **No es física rota: es acoplamiento
no comprobado entre capas de prueba.** Entre 10 y 15 reparaciones cubren del orden de 150 de las 208.

### Los 13 controles negativos: la lista de verificación de la promoción

Trece pruebas **pasan sin la vista previa y fallan con ella**, y sus nombres lo dicen solos: afirman que el linaje
**no** está certificado y que la compuerta sigue cerrada. Tras la promoción real **fallan igual, pero de verdad**. O
llevan el marcador `real_core_lineage` —que el propio proyecto creó para esto, ya en 19 archivos— o hay que
invertirlas. No son defectos: son el contrato de la promoción, y están nombradas una a una en el informe del triaje.

### Las tres cifras publicadas que eran falsas

El resolvedor del punto de región devolvía **el extremo superior** ante cualquier nombre no declarado, sin validar, en
cinco de seis adaptadores. Las tres cifras afectadas **subestiman a la misma familia**, la única con autoridad viva:

| medición | publicado | real |
|---|---:|---:|
| mecanismos específicos activos de `gi_bleed` | **0** | **53** |
| familias con mecanismos activos | 9 | 10 |
| alcanzables por la regla de desarrollo | 23 | 25 |

La guarda que falla cerrado y la migración de los seis sitios **están integradas**: el efecto neto en los cuatro
archivos afectados es **de 6 fallas a 1**, y la que queda es la trampa del `certified`, anterior y ajena. **Corregir
las tres cifras en los documentos ya publicados es decisión docente**, no reparación, y no se hizo.

### El hallazgo de familias que reordena la cola

De las siete familias de la cola, **seis fallan el mismo observable** (`pulse_rate_bpm`) y la séptima lo reproduce por
una razón medible: **no son once problemas, es uno**. El núcleo acierta la frecuencia exacta en 7 de 29 casos, y en
los 7 porque la observada **es** la intrínseca —no hay taquicardia que explicar—; en los otros 22 la brecha **es
exactamente el incremento declarado**. La ruta viable está demostrada sin tocar `clinical_core/` ni abrir enmienda: la
infección febril declara el par y el canal se enciende, cerrando un 28,2 % y un 21,2 % de la brecha. Lo que falta son
**diez declaraciones de dos campos que el núcleo ya tiene**, no once fisiologías nuevas.

---

## 9. El nivel 2, verde sobre la cabeza integrada

**Corrida `52864463214`, candidato `f5a78764`, rama `phase-13-integration`, los cuatro fragmentos en `success`:**

| fragmento | pruebas | fallas | errores | omisiones por configuración | candidato |
|---|---:|---:|---:|---:|---|
| 0 | 981 | **0** | 0 | 0 | inmutable |
| 1 | 1023 | **0** | 0 | 0 | inmutable |
| 2 | 981 | **0** | 0 | 0 | inmutable |
| 3 | 57 | **0** | 0 | 0 | inmutable |

Son **3042 pruebas** del manifiesto del nivel 2, con **0 fallas, 0 errores y 0 omisiones silenciosas por configuración**
sobre un candidato inmutable. Las siete líneas integradas no rompieron nada que ese nivel cubra.

**Cómo se llegó, en tres pasos y ninguno aflojando una garantía:**

1. La corrida sobre `9bde0e18` (cinco líneas) dio **3 fallas**.
2. La corrida sobre `49093494` (siete líneas) dio **2**: habían caído el pin del índice histórico y el documento
   sucesor, reparados por su vía —el pin movido **declarando los cinco registros que entraron**, el documento
   regenerado con **su propio escritor**—.
3. La corrida sobre `f5a78764` dio **0**: las dos que quedaban eran del **censo de sitios de lectura**, que cazó por
   su nombre los tres sitios que la línea de GI había añadido sin declarar. Clasificados leyendo su código, con los
   pines adaptados (59 → 60 módulos, 130 → 133 filas) y **los lectores vivos quietos en 32**, que es lo que esa
   guarda existe para proteger.

**Lo que esto NO dice**, y conviene no confundirlo: el nivel 2 no es la certificación. El **nivel 3** sigue con sus
**208 defectos reales** sobre `93d0a100`, ninguno de los cuales se resuelve certificando, y la **Enmienda 7 sigue
`CANDIDATE`**. Un nivel 2 verde dice que la integración está sana, no que la etapa esté lista.
