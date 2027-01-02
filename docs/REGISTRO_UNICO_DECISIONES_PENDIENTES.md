# Registro único de decisiones pendientes

**Qué es.** El apartado 9 del mandato del 2026-12-22 pide «un único registro consolidado de decisiones pendientes»,
cada una con seis campos, agrupadas en paquetes de revisión clínica y docente. Esto es ese registro, y es **el punto
de entrada**: el repositorio tiene veintiséis documentos cuyo nombre contiene «decisiones», y la dispersión es el
problema que este archivo resuelve.

**Qué no es.** No es un análisis nuevo ni una copia de los existentes. Cada decisión trae sus seis campos en una
línea y **un enlace a su fuente**, donde vive el detalle: las magnitudes medidas, la literatura citada y las
trayectorias afectadas. Si una fila y su fuente se contradicen, **rige la fuente** y la contradicción se señala.

**Los seis campos**, con el nombre que el mandato les da:

| # | Campo | Qué responde |
|---|---|---|
| 1 | **Problema** | qué problema resuelve |
| 2 | **Alternativas** | qué alternativas existen |
| 3 | **Recomendada** | cuál se recomienda y por qué |
| 4 | **Efecto** | qué efecto tiene sobre el paciente o la experiencia educativa |
| 5 | **Sin resolverla** | qué desarrollo sigue siendo posible sin resolverla |
| 6 | **Requisito** | qué requisito condiciona su promoción |

**La regla que ordena el registro,** y que el mandato fija: «Una decisión pendiente debe bloquear únicamente la
acción específica que la requiere, nunca todo el desarrollo». Por eso el campo 5 existe en todas las filas: ninguna
de estas decisiones detiene el desarrollo entero, y el registro dice de cada una qué detiene exactamente.

---

## 0a. El filtro: qué de todo esto es **tuyo**

El apartado 9 del mandato del 2026-12-22 nombra **seis** clases de decisión que requieren intervención humana, y
dice además: «no vuelvas a plantearme decisiones de implementación, arquitectura reversible o selección experimental
que ya están autorizadas». Este registro contiene las dos cosas, porque se fue escribiendo antes de ese filtro. Esta
sección lo aplica, sobre las filas con identificador propio; las secciones temáticas de más abajo quedan ordenadas
por el mismo criterio dentro de cada una.

| Clase del apartado 9 | Filas | Qué se te pide exactamente |
|---|---|---|
| 1 · **validación clínica definitiva** | `C-D0`, `C-D1`, `C-D2`, `C-D3`, `C-D4`, `C-D5`, `C-D7`, `C-L1`, `F-1b`, `F-1c`, `F-2`, `F-4`, `F-5`, `S-1` | la **posición** dentro de una región ya medida, o el **ancla clínica** de una señal que hoy no tiene ninguna. En casi todas la implementación está hecha y probada |
| 2 · **ampliación efectiva de la autoridad fisiológica** | `C-D6` (cablear el control de la fuente), la unificación de consciencia de `C-D4` si ha de escribir el `mental_status` vivo, el enrutado `N1` con autoridad | que un valor del núcleo común **sustituya** al del motor heredado en lo que el residente ve |
| 3 · **aprobación educativa formal** | `E-C1`, `E-C2` | que el marco de Urgencia pase a ser un **marco de lectura**; y, por separado, el **instrumento de evaluación de competencia**, que no se sigue de lo anterior |
| 4 · **políticas institucionales de datos** | `R-1`, `R-2` | cuánto se conserva una representación y una interpretación, y si un encuentro histórico recibe la suya |
| 5 · **uso con residentes** | `P-1` | iniciar el piloto, hoy pospuesto |
| 6 · **garantías históricas o gasto** | `T-1`, `P-2` | sólo si decides tocar un baseline congelado o autorizar el paso de generación de casos |

**Lo que NO está aquí, a propósito.** `S-2`, `S-3`, `S-4`, `Q-1` a `Q-5`, `X-1` a `X-3`, `F-3` y las filas de
implementación de las secciones temáticas son **implementación, arquitectura reversible o selección experimental**:
el mandato ya las autoriza y no te las vuelvo a plantear. Siguen escritas en su sección porque el registro no se
reescribe hacia atrás, y porque cuando una de ellas se ejecute, su fila dirá con qué resultado.

**La asimetría que conviene ver.** De las seis clases, la **1** concentra casi todo, y en casi todas sus filas lo
pendiente **no es trabajo**: la implementación está hecha, probada y medida, y lo que falta es tu posición dentro de
una región que ya está acotada por los dos lados. Las clases 2 a 6 son, en cambio, autorizaciones que **nada de lo
construido puede sustituir**.

---

## 0. Lo primero, si vas a resolver una sola cosa

**C-D0, la severidad de llegada de los dos casos de hemorragia digestiva.** Cuatro de las ocho decisiones clínicas
(C-D1, C-D2, el lactato y buena parte de C-D4) **son una sola decisión aguas arriba**: si la llegada de un paciente
que sangra lleva la deuda de oxígeno que su propio lactato implica. Medido: la deuda compartida vale cero en las
veinte trayectorias, y cuatro de las cinco variables que no se mueven leen esa deuda. Resolverla mueve cuatro filas
solas.

Y **C-D3** es la más barata: la saturación se queda como está, declarada, y la literatura la respalda sin reservas.
Cuesta nada y cierra una fila.

---

## 1. Paquete de revisión **clínica**

Fuente común de las ocho: `docs/PHASE3_GI_E4_AI_PRELIMINARY_REVIEW.md` §3, que trae de cada una el mecanismo, las
magnitudes medidas, la literatura y la incertidumbre. **Esa revisión es de IA y no es una revisión docente**: la
lectura humana de las veinte trayectorias sigue en cero.

**Reconciliación del 2026-12-22 (apartado 8 del mandato).** Las ocho filas se escribieron **antes** del ciclo
`phase-5-gi`, que las midió una por una. Cada fila lleva ahora al final una línea de reconciliación con su estado
real —**implementación** pendiente o **aprobación** pendiente, que no son lo mismo— y una referencia a
`docs/PHASE5_GI_CLOSURE.md`, donde está la medición: no se repite aquí. **Una de las filas cambió de recomendación
porque su premisa resultó falsa al medirla** (C-D1). La reconciliación añade además una **novena** fila, `C-D8`:
un invariante heredado que compara dos unidades y que la propia resolución de C-D0 destapó. Donde el texto de una
fila dice «de las ocho», habla de las ocho de su momento y se deja como está: el registro no se reescribe hacia
atrás. El cuadro de estados vive en código
(`test_gi_full_regeneration.STATUS`) y una prueba comprueba que sólo una fila está en `RESUELTO_EFECTIVAMENTE`.

### C-D0 · La severidad de llegada de los dos casos

| Campo | |
|---|---|
| **Problema** | Los dos casos no declaran severidad de llegada: deuda 0, exceso de lactato 0, entrega = demanda, frecuencia intrínseca sin declarar. Cuatro hallazgos que leen esa deuda quedan clavados en su valor de llegada. **[MEDIDO]** |
| **Alternativas** | (a) declarar una de las parejas que `clinical_core.arrival_severity` ya certifica como clínicamente admisibles; (b) dejarlo sin declarar y declarar la limitación; (c) abrir una Enmienda del núcleo. |
| **Recomendada** | **(a)**: no inventa ningún número, usa el andamiaje que el propio núcleo construyó para esto, y la selección ya estaba identificada como decisión docente abierta desde 2026-10-29. **(c) no hace falta.** |
| **Efecto** | Afecta a **20/20** trayectorias. Con la pareja del punto medio e intrínseca 80, camino A del varón: FC 84 → 80, FR 26,0 → 24,0, lactato 4,40 → 3,97, relleno 5,0 → 4,55; sin reanimar, las tres empeoran. **[MEDIDO]** |
| **Sin resolverla** | Todo lo demás: la presión es coherente y no se reabre, el enrutado, el Trace, el currículo y las familias siguen. Lo único que bloquea es que cuatro variables del cuadro clínico de GI dejen de estar inertes. |
| **Requisito** | Tu elección de la pareja, con dos límites duros ya medidos: ninguna de las 42 combinaciones admisibles reproduce los 124 /min de llegada del varón (máximo 112,4), y con el exceso de lactato en el punto medio la mujer tratada cae a 14,9 /min de FR. Los dos acotan la región desde lados opuestos. |
| **Reconciliación 2026-12-22** | **`RESUELTO_EXPERIMENTALMENTE`** (`phase-5-gi`, `docs/PHASE5_GI_CLOSURE.md` §2). La **implementación** está hecha y probada: la llegada se declara por paciente contra la cinética comprometida. Lo que queda es **tu aprobación de la posición**, porque toda la región es banda candidata. Hallazgo nuevo: resolverla **invirtió el signo** del desajuste —en 108 de 117 minutos el mecanismo se queda **corto**, no largo—, de modo que la dirección del ajuste que faltaba no era la que esta fila suponía. |

### C-D1 · Frecuencia cardíaca

| Campo | |
|---|---|
| **Problema** | La FC no tiene camino por debajo de su valor de llegada: sube cuando la presión cae y no baja nunca. **[MEDIDO]** |
| **Alternativas** | (a) resolver C-D0 y nada más; (b) C-D0 **más** reabrir la ganancia cronotrópica, que es recertificación de Fase 2 (una Enmienda); (c) dejarla, declarado. |
| **Recomendada** | **(b)**, sabiendo que es la más cara. (a) sola no alcanza: ninguna severidad admisible llega a 124 /min, y aceptar 112 en un caso cuya historia dice 124 cambia al paciente. **[PUBLICADO]** hasta ~28–30 % de los pacientes con hemorragia no taquicardizan: una FC perfectamente calibrada no es el objetivo. |
| **Efecto** | **20/20** mueven la FC hoy; **19/20** sólo hacia arriba. Con (b), reanimar bien la bajaría. |
| **Sin resolverla** | Todo menos el realismo de la FC. La familia sigue coherente en presión, perfusión y hemoglobina. |
| **Requisito** | Es la única de las ocho que exige tocar una ganancia certificada del núcleo: Enmienda con su certificación integral, no un parámetro de la capa de Fase 3. |
| **Reconciliación 2026-12-22** | **Premisa falsa, medida (`docs/PHASE5_GI_CLOSURE.md` §2.1): la recomendación cambia de (b) a (a).** El techo de 112,4 /min se derivó dentro de la banda de deuda de llegada que usaba una constante de repago de 60 minutos que el perfil comprometido **ya no usa** (`TD-378`); con la cinética comprometida el techo es **240** y la llegada escrita se reproduce con **−0,23 /min** (varón) y **+0,22** (mujer), dentro de la regla de ±5 del propio repositorio y **sin tocar ninguna ganancia certificada**. Por lo tanto **no exige una Enmienda** ni una variante del caso, y deja de ser la fila más cara de las ocho. Estado `RESUELTO_EXPERIMENTALMENTE`; falta **tu aprobación de la deuda de llegada**, por encima de la banda declarada de la familia. La variante sí hace falta donde ya existe: el fenotipo apagado llega a 104,95 /min y corre sobre una variante de desarrollo declarada, con el caso del banco intacto. |

### C-D2 · Frecuencia respiratoria

| Campo | |
|---|---|
| **Problema** | Inerte en 10/20 y casi inerte en el resto: en dos horas de deterioro grave sube 1,7 /min. **[MEDIDO]** |
| **Alternativas** | (a) resolver C-D0 y la FR se mueve sola en los dos sentidos; (b) ajustar `rr_per_lactate` o el piso ventilatorio; (c) dejarla, declarado. |
| **Recomendada** | **(a)**, y **no** tocar sus coeficientes. El mecanismo es correcto y ya trae su protección contra la bradipnea; lo que no tiene es entrada. **[PUBLICADO]** la validación de ATLS encontró que la FR sube **menos** de lo que ATLS supone: una FR muy reactiva sería el error contrario. |
| **Efecto** | Con C-D0 en el punto medio, varón tratado 26,0 → 24,0. **[MEDIDO]** |
| **Sin resolverla** | Todo; es dependiente de C-D0. |
| **Requisito** | **Tu decisión de la fracción de la taquipnea de llegada atribuible a la acidemia**: parte de ese 24 es dolor, anemia y ansiedad. Es lo que acota la región por arriba. |
| **Reconciliación 2026-12-22** | **`RESUELTO_EXPERIMENTALMENTE`** (§2). Se confirma lo que esta fila recomendaba: el mecanismo no se tocó y la FR se mueve en los dos sentidos al declarar la llegada. Falta **tu aprobación** del candidato y de la fracción de la taquipnea atribuible a la acidemia. |

### C-D3 · Saturación

| Campo | |
|---|---|
| **Problema** | Plana en 20/20: en hemorragia digestiva no hay agua pulmonar, así que el intercambio gaseoso no tiene de qué moverse. **[MEDIDO]** |
| **Alternativas** | (a) dejar el mecanismo y **declarar** la limitación; (b) hacer que responda a la entrega o a la hemoglobina. |
| **Recomendada** | **(a)**, sin reservas. **[PUBLICADO]** `CaO₂ = 1,34 · Hb · SaO₂ + 0,003 · PaO₂`: la saturación no describe el contenido, y una saturación normal no excluye hipoxia tisular en anemia grave. **(b) introduciría un error clínico** y borraría la enseñanza de que en este paciente la SpO₂ no informa. |
| **Efecto** | Ninguno sobre la fisiología: nada cambia en 20/20. Lo único que cambia es que la pantalla de revisión lo diga. |
| **Sin resolverla** | Todo. |
| **Requisito** | Sólo tu confirmación. **Es la decisión más barata y más clara de las ocho.** |
| **Reconciliación 2026-12-22** | **`RESUELTO_EFECTIVAMENTE`** (§1): la **única** de las ocho que no depende de ninguna magnitud provisional ni de ninguna aprobación. Las tres cantidades están separadas y medidas —saturación 0,00 %, contenido −1,42 %, entrega −33,93 %, con 95,9 % del efecto por flujo y 4,1 % por contenido—, la SpO₂ **no se tocó** y un invariante lo comprueba en cada trayectoria. Ya no requiere decisión: queda como confirmación. |

### C-D4 · Consciencia

| Campo | |
|---|---|
| **Problema** | Conviven **tres** lecturas que se contradicen; la que el residente ve es una escalera de presión que nunca pasa de «Somnoliento»; el estado neurológico compartido vale cero en las veinte. **[MEDIDO]** |
| **Alternativas** | (a) declarar **una sola** lectura —la de mecanismo— como la del encuentro y retirar la escalera heredada (es **E6**); (b) además, acoplar `F` a la entrega, que es una Enmienda del núcleo; (c) dejar las tres, declarado. |
| **Recomendada** | **(a) primero y (b) después, como dos decisiones separadas.** Hoy el daño no es que falte mecanismo: es que el residente ve la lectura menos defendible. Unificar no requiere fisiología nueva y cierra «PAM 45 y alerta». **[PUBLICADO]** el límite inferior de autorregulación va de 40 a 90 mmHg y se desplaza con la hipertensión crónica: una escalera por presión será siempre arbitraria. |
| **Efecto** | Unificar afecta a las **8** trayectorias que llegan a hipotensión grave y a **25 de 160** puntos de decisión; en 4 la sala dice «Alerta» donde el mecanismo dice «Arreactivo». Las otras 12 no cambian. **[MEDIDO]** |
| **Sin resolverla** | Todo menos la coherencia de lo que el residente lee del estado mental. El piloto ya la acota: tras la norepinefrina omite el estado mental del modelo anterior. |
| **Requisito** | (a) es capa de lectura y basta tu decisión. (b) exige fisiología nueva **y** resolver `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`, que sigue abierta: bajo soporte vasoconstrictor nadie ha decidido qué debe pasar. |
| **Reconciliación 2026-12-22** | **`RESUELTO_EXPERIMENTALMENTE`** (§3): la unificación experimental de la lectura está implementada y probada. Falta **tu elección** de qué lectura lee el encuentro, y `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta. Limitación medida y nueva: **la paciente de 72 años no mueve la consciencia en ninguna condición** —su deuda de llegada declarada es la mitad y su curso de 120 minutos nunca alcanza la gravedad que el mecanismo necesita—, así que la unificación no se puede juzgar sobre ese caso. |

### C-D5 · Perfusión (relleno capilar)

| Campo | |
|---|---|
| **Problema** | El mecanismo es el correcto y la magnitud no: 1 L + 2 U mueven −0,30 s y 5–10 mcg/min de noradrenalina mueven +0,20 a +0,30 s. **[MEDIDO]** |
| **Alternativas** | (a) subir la ganancia del relleno; (b) revisar la respuesta del **gasto** a precarga frente a poscarga (+6,8 % por 1 L + 2 U, −6,9 % por 5 mcg/min), que es fisiología de la bomba; (c) dejarlo, declarado. |
| **Recomendada** | **(b), no (a).** (a) escala las dos ramas por igual y deja intacto el desbalance, que es el problema real. **Protege el signo:** que el relleno empeore con noradrenalina y mejore al suspenderla es correcto y es lo mejor del conjunto. |
| **Efecto** | Afecta a las que transfunden y a todas las que usan vasopresor. El relleno es la única variable que hoy diverge de la sala **en el sentido correcto**. |
| **Sin resolverla** | Todo; la dirección ya es correcta y sólo la magnitud está en duda. |
| **Requisito** | No hay ancla publicada por litro: la magnitud sería una decisión de modelado tuya, y la ganancia sigue `CANDIDATE`. |
| **Reconciliación 2026-12-22** | **`RESUELTO_EXPERIMENTALMENTE`** (§5). Sin cambio de recomendación: el signo se protegió y la magnitud sigue sin ancla publicada por litro, de modo que es **modelado tuyo**, no implementación pendiente. |

### C-D6 · Control definitivo de la fuente

| Campo | |
|---|---|
| **Problema** | **20/20** terminan en la frontera con el sangrado activo; el inventario existe y el resangrado y la hemostasia incompleta no están implementados. **[MEDIDO]** |
| **Alternativas** | (a) no implementarlo y mantener la frontera; (b) hemostasia **completa** solamente; (c) hemostasia con **fracción residual y resangrado**. |
| **Recomendada** | **(c)**, pero **después** de C-D0 y C-D4. **[PUBLICADO]** hay anclas utilizables: resangrado ~12 % a tres días en úlceras de alto riesgo, < 10 % global con inhibidor de bomba, agrupada 8,94 %. **(b) sola sería peor que nada**: enseñaría que la endoscopia resuelve. |
| **Efecto** | Hoy 20/20 terminan igual. Con (c), aparecería la reevaluación tras el control, que es donde vive la mitad del razonamiento de manejo. |
| **Sin resolverla** | Todo lo demás, con la frontera de desarrollo declarada en su sitio. |
| **Requisito** | **Advertencia material:** la solicitud de control definitivo **es alcanzable hoy en la página viva** por la interconsulta de gastroenterología y **nunca fue revisada**. Si se implementa (c), esa puerta deja de ser frontera y pasa a ser fisiología: hay que revisarla antes. |
| **Reconciliación 2026-12-22** | **`RESUELTO_EXPERIMENTALMENTE`** (§4), y es la fila que más se movió: la alternativa (c) está **implementada y probada** —cinco desenlaces desde **un** calendario por minuto, fallido 0,0 < resangrado 101,25 < parcial 309,0 < repetición 418,5 < exitoso 463,5 mL— **sin ajustar ningún número**, y las cuatro series ya publicadas salen idénticas al mililitro. El resangrado **dejó de ser terminal**. La logística se resolvió **sin tocar un umbral**: la regla heredada se traba sola en la mujer de 72 años y la vía de seis etapas realiza el procedimiento en los dos pacientes. Todo ello detrás de `MRS_PHASE5_GI_SOURCE_CONTROL`, **apagada por omisión**. Lo que queda es **tu aprobación**, y antes de cablearlo, la **revisión de la puerta de gastroenterología** que esta misma fila advertía: sigue alcanzable en la página viva y sigue sin revisar (`TD-377`). Cablear el rediseño en la autoridad viva es decisión docente: hoy la autoridad viva sigue con la regla heredada. |

### C-D8 · El invariante heredado que compara dos unidades distintas (`TD-371`)

| Campo | |
|---|---|
| **Problema** | El invariante heredado `debt_follows_delivery` compara `delivery_rel` —la entrega **respecto de la de llegada**— con la demanda, que está **respecto de la normal en reposo**: son dos unidades. Con la llegada declarada del varón, `delivery_rel` 1,005 **es** un índice de entrega de 0,854, por debajo de la demanda 1,000, así que la deuda crece correctamente y el invariante igual reporta violación: **10 en 10 de las 16 trayectorias**, todas en el minuto 2 de los cursos que reaniman. **La física no las cometió. [MEDIDO]** |
| **Alternativas** | (a) dejarlo, con el invariante propio que protege la misma relación en la misma unidad corriendo al lado; (b) corregir el lector heredado en su sitio, lo que exige una **sucesión declarada** del conjunto de la etapa 3B. |
| **Recomendada** | **(a) por ahora.** El defecto es **previo y estaba latente**: la llegada certificada de los dos casos declara la razón de entrega neutra (1,0), y con ella las dos unidades coinciden numéricamente, así que nunca había aparecido en ningún registro generado. **C-D0 lo destapó, no lo causó.** Corregirlo en el sitio tocaría `development_trajectory.py`, cuyo digesto fija el conjunto de revisión de la etapa 3B, e invalidaría la procedencia de un registro sellado. |
| **Efecto** | Hoy, ninguno sobre la fisiología: el invariante nuevo `debt_follows_the_delivery_index` da **0 violaciones en las dieciséis**, y el registro reporta **las dos cuentas**, la correcta y la que el lector heredado contaría tal como cuenta él. |
| **Sin resolverla** | Todo. La relación causal está protegida, en la unidad correcta, por el invariante nuevo. |
| **Requisito** | Si eliges (b): una sucesión declarada del conjunto de la etapa 3B, **no** una edición en el sitio. Eso es lo caro, y por eso (a) no es una concesión sino el camino que el propio contrato prevé. |

### C-D7 · La pérdida de sangre no depende de la presión

| Campo | |
|---|---|
| **Problema** | F (sistólica 99,7) y H (sistólica 83,6) pierden 134,6 mL idénticos al minuto 15. Es una **decisión de modelado**, no un defecto. **[MEDIDO]** |
| **Alternativas** | (a) declararlo como limitación vigente; (b) acoplar la pérdida a la presión. |
| **Recomendada** | **(a)** ahora, **(b)** sólo junto con C-D6. El acoplamiento cambia el significado de todas las trayectorias con vasopresor a la vez. **[PUBLICADO]** la guía europea de 2023 pone la hipotensión permisiva como estrategia por omisión hasta el control de la hemorragia, y la evidencia de daño del vasopresor es mecanicista, no de ensayos. |
| **Efecto** | Afecta al significado de las **8** trayectorias con vasopresor y volumen insuficiente. |
| **Sin resolverla** | Todo. |
| **Requisito** | No tiene magnitud publicada; depende de C-D6. |
| **Reconciliación 2026-12-22** | **`ABIERTO` a propósito** (§7), sin cambio: depende de la escala absoluta de la tasa, que sólo se identifica junto con la de presión. La recomendación (a) ahora y (b) con C-D6 se mantiene. |

### C-L1 · Las tres limitaciones clínicas abiertas

| Campo | |
|---|---|
| **Problema** | Tres limitaciones declaradas sin resolver: `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` (**abierta**: qué debe pasar con la consciencia bajo soporte vasoconstrictor), `COMMON_TONE_PUMP_DEPENDENCE_NOT_YET_VALIDATED` (**monitoreada**) y `GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE` (**monitoreada**, sin recalibración). |
| **Alternativas** | Resolverlas por separado, en el orden de su acoplamiento con C-D4 y C-D5; o mantenerlas monitoreadas y declaradas. |
| **Recomendada** | Mantener las dos monitoreadas y resolver `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` **con C-D4-b**, no antes: es la misma pregunta. |
| **Efecto** | Hoy ninguno visible: las tres están declaradas y ninguna autoridad depende de ellas. |
| **Sin resolverla** | Todo el desarrollo actual, que ya corre con las tres declaradas. |
| **Requisito** | La de consciencia bajo tono condiciona **C-D4-b** y cualquier ampliación de la autoridad de consciencia. |

---

## 2. Paquete de revisión **docente y curricular**

### E-C1 · Aprobar el marco de Medicina de Urgencia como marco de lectura

| Campo | |
|---|---|
| **Problema** | El marco está ensamblado de tres documentos que el repositorio ya verificó (11 competencias, 33 comportamientos, 25 vinculados, 8 huecos), y **ningún marco está aprobado**: sin aprobación no hay lectura curricular de ningún encuentro. |
| **Alternativas** | (a) aprobarlo como marco de **lectura formativa**; (b) aprobarlo además como **instrumento de evaluación de competencia**; (c) no aprobarlo. |
| **Recomendada** | **(a) sola.** El mandato ya lo separa: «Esto no constituye aprobación como instrumento de evaluación sumativa». Son **dos decisiones distintas y la segunda no se sigue de la primera**. |
| **Efecto** | Educativo: la lectura devuelve **evidencia, nunca un juicio ni un puntaje**, y una ausencia no se lee como fracaso. Sobre el paciente, ninguno. |
| **Sin resolverla** | Toda la infraestructura curricular, el registro determinista, los casos sintéticos y las demostraciones docentes. Lo único que bloquea es **mostrar** una lectura curricular. |
| **Requisito** | Tu aprobación, y la decisión separada de **a quién y en qué momento** se muestra en pantalla, si es que se muestra. |

### E-C2 · La vinculación comportamiento ↔ campo del registro

| Campo | |
|---|---|
| **Problema** | Cuatro de los ocho huecos se vincularon el 2026-12-21; los **cuatro restantes** necesitan una decisión, no una frase. Fuente: `docs/PHASE3_CURRICULAR_INFRASTRUCTURE.md` §6. |
| **Alternativas** | Tres sub-decisiones, cada una con su deuda: la **regla de combinación** de un vínculo con varios campos (`TD-250`, alternativa **medida y no adoptada**); reconciliar el campo `approval` con la escalera de seis etapas (`TD-251`); **separar Medicina Interna de Hospital Medicine** o declarar que la verificación de un documento vale sólo para su especialidad (`TD-252`). |
| **Recomendada** | Resolver `TD-250` primero: es la que decide si un comportamiento puede quedar vinculado **sólo** al libro de órdenes, y de ella dependen los conteos sucesores. |
| **Efecto** | Educativo: de qué evidencia se considera que un comportamiento fue observado. Ninguno sobre el paciente. |
| **Sin resolverla** | Los 25 comportamientos ya vinculados se leen; los 8 huecos quedan **declarados como huecos**, que es lo correcto mientras no se decidan. |
| **Requisito** | `TD-250` no exige dato nuevo: la alternativa está medida. `TD-252` exige decidir si Interna y Hospital Medicine son un programa o dos. |

### E-C3 · La verificación de las fuentes de la segunda especialidad

| Campo | |
|---|---|
| **Problema** | El marco de Interna / Hospital Medicine es **provisional** porque su documento oficial no se ha obtenido ni verificado, y por eso **no puede leer la evidencia de ningún encuentro real**: lo rechazan el registro y la capa de lectura, porque el estado del documento viaja dentro del marco. |
| **Alternativas** | (a) priorizar los **ACGME Internal Medicine Milestones** y su Supplemental Guide, con las **Core Competencies de la Society of Hospital Medicine** como marco diferenciado —que es lo que el mandato indica—; (b) mantenerlo provisional. |
| **Recomendada** | **(a)**, que ya es la instrucción del mandato. Lo que falta es **quién verifica** el documento y lo registra como fuente. |
| **Efecto** | Educativo: habilita la segunda especialidad. Ninguno sobre el paciente. |
| **Sin resolverla** | La prueba de adaptabilidad ya está hecha y medida: agregar una segunda especialidad costó **una declaración**, sin cambiar un módulo. Y el marco provisional sigue siendo útil como prueba. |
| **Requisito** | La obtención y verificación formal de los documentos, que es trabajo acotado y no una decisión clínica. |

---

## 3. Paquete de **datos y registros**

### R-1 · Política de retención de representaciones e interpretaciones

| Campo | |
|---|---|
| **Problema** | Las tres capas se persisten y **la retención no se implementó**, porque es política institucional y no una decisión técnica. |
| **Alternativas** | Plazos por capa; retención indefinida; retención ligada al intento. Con ella se decide además si se guardan interpretaciones de marcos **no aprobados** y cómo se exportan estas capas. |
| **Recomendada** | Ninguna: es tuya, y el mandato la reserva expresamente («políticas institucionales de datos»). |
| **Efecto** | Educativo e institucional. Ninguno sobre el paciente. |
| **Sin resolverla** | Todo: la persistencia funciona, es idempotente, una versión nueva no sobrescribe y los registros son legibles. |
| **Requisito** | **Pendiente por indicación expresa tuya.** No la retomo hasta que la retomes. |

### R-2 · Relleno retroactivo de representaciones

| Campo | |
|---|---|
| **Problema** | Los encuentros cerrados antes del contrato no tienen representación. El mecanismo existe: un encuentro histórico recibe la suya **sin cambiar el intento**. |
| **Alternativas** | (a) rellenar bajo demanda, al abrir el encuentro; (b) rellenar en lote; (c) no rellenar. |
| **Recomendada** | **(a)**, que es lo ya implementado y lo que no escribe nada que nadie haya pedido. |
| **Efecto** | Educativo: qué encuentros antiguos tienen Trace legible. Ninguno sobre el paciente. |
| **Sin resolverla** | Todo. |
| **Requisito** | Depende de **R-1**: rellenar en lote escribe filas que la política de retención aún no gobierna. |

---

## 4. Paquete del **piloto**

### P-1 · Iniciar el piloto con residentes

| Campo | |
|---|---|
| **Problema** | El punto de control `GI_FINAL_PILOT_CONVERGENCE_CHECKPOINT_V1` dio **A · listo para un piloto pequeño y controlado**, y el piloto real **no se inició**. |
| **Alternativas** | Iniciarlo; mantenerlo pospuesto. |
| **Recomendada** | Ninguna: el mandato lo mantiene **pospuesto, no cancelado**, con sus dos candidatos preservados por SHA. |
| **Efecto** | Directo sobre residentes reales. |
| **Sin resolverla** | Todo el desarrollo: es la única fila cuyo bloqueo es total **sobre sí misma** y nulo sobre lo demás. |
| **Requisito** | Tu decisión, **más** `TD-168`: la rama `pilot-residents-v1` no es utilizable con residentes hasta resolverla. |

### P-2 · Autorizar el paso de generación de casos

| Campo | |
|---|---|
| **Problema** | El flujo de una especialidad nueva tiene seis etapas y **se detiene antes de generar** un caso; la propuesta de caso es una especificación determinista que se detiene antes de escribirlo. **Ningún estado habilita el uso con residentes.** |
| **Alternativas** | (a) autorizar la generación de **candidatos sintéticos** para desarrollo y demostración docente —que el mandato ya autoriza—; (b) autorizar además su validación clínica para uso con residentes. |
| **Recomendada** | **(a)** ya está concedida y en curso. **(b)** es otra decisión, y requiere la validación clínica previa de cada caso. |
| **Efecto** | Educativo. Sobre el paciente, ninguno mientras los casos no lleguen a residentes. |
| **Sin resolverla** | La generación de candidatos sintéticos, su narrativa, su fisiología inicial, sus oportunidades clínicas y sus trayectorias alternativas, que el mandato autoriza expresamente. |
| **Requisito** | Para (b): validación clínica caso por caso y la aprobación educativa, que son dos de las siete reservas del mandato. |

---

## 4b. Lo que el ciclo del 2026-12-22 añadió

Cuatro líneas de desarrollo cerraron ese día y dejaron decisiones nuevas. Van aquí, en la misma estructura y con
los seis campos condensados en columnas, porque el detalle —alternativas medidas, magnitudes, literatura— vive en
el documento que cada fila cita y repetirlo aquí sería duplicar el análisis. Ninguna de estas filas bloquea otra
cosa que su propia acción.

### Fisiología (`docs/PHASE4_PHYSIOLOGY_MECHANISM_CHOICES.md`)

| Fila | Problema | Alternativas | Recomendada | Efecto | Sin resolverla | Requisito |
|---|---|---|---|---|---|---|
| `F-1` · regla de composición de la carga cerebral (`TD-341`) | la extremidad difusiva **satura** con el uso completo de la reserva y pondría al ACS de tronco y a una embolia en la categoría más profunda desde el minuto 1 | `WORST_OF_BOTH`, `BOTH_REQUIRED`, `CONVECTIVE_ONLY` | ninguna hasta leer las trayectorias de `pulmonary_embolism_61m` y del ACS | decide si un paciente que compensa al límite se ve como deteriorado | todo lo demás del ciclo | tu lectura de esas dos trayectorias; «extraer al límite es compensación, no fallo» es la pregunta |
| `F-2` · reserva de extracción del perfil de GI | hoy hereda el neutro de 1,0, del que el propio núcleo dice que «no es un valor fisiológico», y deja inertes dos de los cuatro canales de compensación **en la familia con autoridad viva** | declararla, dejarla neutra | resolverla **junto con** `F-1`, no por separado | es previa a `MECH-D1` | `MECH-D1` ya está elegida y medida | lo decide un perfil de familia, no una rampa |
| `F-3` · abrir una familia distributiva (anafilaxia, sepsis) | la segunda entrada del cortocircuito **no tiene dónde ejercitarse** (`TD-344`): vale 0,0 en las diez corridas | abrirla, dejarla declarada sin valor | la familia **antes** que la magnitud | ninguno hoy | todo | decisión docente de abrir familia |
| `F-4` · mapear las tres señales agudas sin ancla (`TD-342`) | cinco de las seis señales de consciencia no se pueden mapear; tres no tienen ancla clínica | mapearlas, declararlas | ninguna: cada una es calibración clínica | la de hipoperfusión tocaría de lado la región del límite inferior de autorregulación | la señal que sí se mapeó ya mide | ancla clínica por señal |

### Fisiología · lo que el ciclo `phase-5-mech` del mismo día midió sobre esas cuatro filas (`docs/PHASE4_PHYSIOLOGY_COMMON_MECHANISMS.md`)

`F-1` y `F-2` se resolvieron **juntas**, como el encargo pidió, y lo que queda de cada una **cambió de forma**: las
filas de arriba **no se reescriben**, y estas cinco dicen en qué estado quedan hoy. El detalle vive en el documento
que cada fila cita; los pacientes, en `docs/PHASE4_PHYSIOLOGY_COMMON_TRAJECTORIES.md`.

| Fila | Problema | Alternativas | Recomendada | Efecto | Sin resolverla | Requisito |
|---|---|---|---|---|---|---|
| `F-1a` · ¿compensar es deteriorarse? **RESUELTA en su dirección** (`FD-MECH3-04`) | la lectura publicada pone carga cerebral en **120** de los **366** minutos en que el paciente cubre su demanda y le sobra reserva | `H0` la publicada, `H1` suelo compensado, `H2` agrava-nunca-inicia, `H3` control negativo | **`H2`**, provisional: la difusiva agrava y nunca inicia; `H1` **no es representable** en 488 de 610 minutos | los 120 minutos pasan a 0 sin inventar ninguna magnitud, y el número publicado se re-enruta al margen difusivo gastado | nada: es una elección de dirección y está hecha | confirmarla sobre la embolia de 33 años, §1 de las trayectorias |
| `F-1b` · la **magnitud** del tramo saturado (`TD-341`, estrechada) | con el consumo **no** cubierto la lectura sigue en 1,000000 desde el minuto 1 mientras el núcleo lee 0 y 1 | mover el límite severo, dejarlo, declarar el tramo no representado | ninguna: es calibración clínica | alcanza **sólo** a los 122 minutos del ACS de tronco y la embolia de 61 años, ya no a quien compensa | el resto de `F-1`, que está resuelto | contra qué PO2 de extremo capilar se mide una extracción máxima |
| `F-1c` · la regla de composición depende de la de reserva (`TD-383`, **reemplaza a `TD-340`**) | la extremidad convectiva habla en **29** de **2700** puntos, todos bajo una sola de las tres reglas de reserva vasodilatadora | elegir primero la reserva, elegir primero la composición | **primero la reserva vasodilatadora**: elegir la composición antes sería elegirla sobre una extremidad que la otra regla apaga | fija el orden de dos decisiones clínicas, no su contenido | ninguna de las dos se puede tomar | cuánta reserva vasodilatadora queda cuando la presión ya se la ha gastado |
| `F-2` · la reserva de GI, **reformulada** (`TD-384`) | las dos salidas son **excluyentes**: ninguna reserva deja vivos los dos canales de compensación | reserva 1,0 + ganancia 0,5 (tono vivo, extracción muerta, PAM +3,64 mmHg y déficit **peor**) · reserva ≥ 1,25 (extracción viva, **déficit, deuda y señal a cero en los 61 minutos**) | **ninguna de las dos**: la palanca es la **entrega de llegada** (`D0`), porque un déficit residual con reserva 2,5 exigiría entrega < 0,40 y el curso no baja de 0,821859 | con el perfil publicado, dar a esta familia la reserva de las otras cinco dejaría a una persona con PAM 54, lactato 4,4 y relleno 5,7 s sin un solo déficit de oxígeno | la familia con autoridad viva sigue con dos de cuatro canales inertes | resolver `D0` **antes**, no la reserva. Mientras tanto hay un par de desarrollo que **sí** se puede encender sin apagar nada y sin inventar un número: `F-2b` |
| `F-2b` · el par de desarrollo del canal del tono (`TD-387`) | el canal del tono de GI está muerto por su **ganancia** (0,0), no por su señal: con la reserva neutra la señal aguda sí es positiva | dejar la reserva en 1,0 y poner la ganancia en **0,5** —el valor que las otras cinco familias ya llevan— · dejarlo todo como está | **encenderlo**, marcado provisional, en copias locales de prueba y sin que nada lo lea: no cambia ningún perfil y no resuelve `F-2` | al minuto 60: PAM **+3,64/+4,12** mmHg, relleno **+0,10 s**, lactato **+0,007**, déficit **+0,023788**, deuda **+0,756659** (un 14 %), consciencia sin cambio — y la **FC BAJA 1,22 lpm** | la familia con autoridad viva sigue sin mover un solo punto de tono | leer el costo entero, y tomar esta decisión **junto** con `C-D1`: mejor presión es menos empuje barorreflejo, así que el par mueve la FC en la dirección contraria |
| `F-5` · ¿el costo de distribución es un costo que el simulador afirme? (`TD-385`, `TD-386`) | en esta familia el tono **sólo** sube porque un fármaco lo escribe (`deficit_to_tone_gain = 0,0`), así que todo el costo de `W4` es costo de una intervención; y con el tono quieto **tres de las cuatro** cantidades son el mismo número escalado | afirmarlo, declararlo sin afirmarlo | ninguna hasta leer §6 de las trayectorias | al llenado alto el vasopresor sube la PAM de 53,73 a 58,61 y baja la entrega regional de 0,8107 a 0,6888; en los 90 minutos de tono asentado `flujo/regional = 1,07` constante | `W4` sigue siendo una medición y no fisiología | tu lectura de ese paciente con y sin vasopresor, y si la perfusión regional merece ser una cantidad aparte en régimen estacionario |

### Familias (`docs/PHASE4_R2_01_OPPORTUNITY.md`, `…_OPIOID_CONSOLIDATION.md`, `…_EDEMA_R1_04.md`, `…_FAMILY_PRIORITIES.md`)

| Fila | Problema | Alternativas | Recomendada | Efecto | Sin resolverla | Requisito |
|---|---|---|---|---|---|---|
| `M-1` · declarar `R2-01` en el banco (`FD-FAM2-01`) | la declaración lleva los tres campos que el repositorio exige y el verificador real deja **exactamente 1** problema: el campo `reviewed` | firmar, cambiar, no declarar | ninguna: es firma docente | educativo: hay o no oportunidad declarada de observación | la medición ya está hecha y publicada | tu firma; es lo único que le falta |
| `M-2` · alcance de esa oportunidad (`TD-350`) | la consciencia de la sala acompaña a la presión **desde el minuto 75 y sólo en el varón de 57** (0/8 en la mujer) | primera hora, las dos con la diferencia dicha, por caso | declararla con la diferencia dicha | educativo | `M-1` puede esperar a esto | la misma firma |
| `M-3` · qué motor acierta en el relleno bajo transfusión (`TD-291`) | la secuencia «presión sube, relleno no mejora» aparece en **un solo grupo** (24 pasos con cristaloide + glóbulos + vasopresor); con vasopresor solo, 0 en ambos motores | núcleo, heredado, no decidir | ninguna: es juicio clínico | la oportunidad **con transfusión** sigue condicionada | la oportunidad **con vasopresor solo** ya está medida y no depende de esto | juicio clínico; `TD-292` (presión, flujo y perfusión son dos cantidades con tres nombres) está debajo |
| `M-4` · revisar las 18 trayectorias del opioide y cablear el paquete (`FD-FAM2-04`, `FD-FAM2-06`) | están **listas, no revisadas**: registro sellado, lector propio, 0 violaciones tras requalificar | revisar por lotes, revisar fuera del simulador, no revisar | por lotes, como pide el mandato | cablearlo cambia lo que se ve al iniciar sesión | todo | coste medido: 503 + 406 líneas y 3 puntos de contacto en `app.py` |
| `M-5` · control más allá del minuto 20 del opioide (`TD-302`) | el desvanecimiento de la reversión **no es medible** contra esperar: minutos 25–60 sin con qué compararse | alargar el curso sin tratar, otro control, ninguno | ninguna | la limitación está declarada dentro del registro | las 18 trayectorias se revisan igual | decisión de modelado |
| `M-6` · blancos en el núcleo para VNI y descongestión (`FD-FAM2-07`, `FD-FAM2-08`) | **la intersección entre lo que la sala muestra y lo que el núcleo mapea es vacía**: la VNI es hueco en los dos adaptadores | encender el reclutamiento, elegir una tasa de descongestión, dejarlo | ninguna: las dos son fisiología nueva | `R1-04` no puede migrar al núcleo sin esto | `R1-04` está medida como está | encender reclutamiento; elegir tasa; además el núcleo no lee el trabajo respiratorio ni mueve la sistólica en esta familia |
| `M-7` · cuál compuerta es la de registro (`TD-353`) | **ninguna familia candidata pasa a la vez las dos medidas**: ACS y embolia encabezan la cola por vías comunes y son justo las que la compuerta de secuencia única rechaza | la de vías comunes, la de secuencia única, las dos | ninguna | decide si se abre una tercera familia a la sombra | las dos familias vivas siguen | decisión metodológica |

### Razonamiento (`docs/PHASE3_REASONING_CONSOLIDATION.md`)

| Fila | Problema | Alternativas | Recomendada | Efecto | Sin resolverla | Requisito |
|---|---|---|---|---|---|---|
| `N-1` · la casilla que mire hacia atrás (`TD-280`) | el encuentro **no tiene dónde** decir qué vio: toda captura de la comparación se lee dentro de una casilla ajena (`TD-332`) | abrirla en el formulario, dejarlo como está | **dejarlo por ahora**: abrir una casilla toca la pantalla del encuentro | con la casilla, la comparación quedaría registrada donde se pide en vez de deducirse | la captura por texto ya mide lo que había | cambio de pantalla del encuentro |
| `N-2` · la marca `retrospective` del bloque (`TD-281`) | el intento marca el bloque entero retrospectivo y **dos de sus cuatro preguntas miran adelante** | corregir sólo lo nuevo, leer campo por campo, reescribir intentos | **no tocar los intentos**; leer campo por campo, que es lo que ya se hace | ninguno hoy | nada ejecutable depende de ella | ninguno |
| `N-3` · si el conteo estructural decide la celda (`TD-282`) | hoy decide él y la lectura por texto viaja al lado sin corregirlo | que decida el conteo, que decida el lenguaje | ninguna: es metodológica | cambiaría qué cuenta como adaptación demostrada | la lectura por texto ya acompaña | decisión metodológica |
| `N-4` · ampliar el material (`TD-284`) | **un solo par** lo escribió una persona; 52 frases declaradas y 7 ejercitadas | esperar encuentros reales, aceptar la cota | esperar, con la cota dicha | ninguna afirmación general se sostiene sobre un par | toda la capa de lectura ya está | encuentros reales, y el piloto sigue pospuesto |

### Currículo y casos (`docs/PHASE4_CURRICULUM_SPECIALTY_SEPARATION.md`, `…_SYNTHETIC_CASE_GENERATION.md`)

| Fila | Problema | Alternativas | Recomendada | Efecto | Sin resolverla | Requisito |
|---|---|---|---|---|---|---|
| `U-1` · ¿el alcance de uso de hoy **es** la etapa 4? (`TD-362`) | Urgencia tiene un alcance de uso formativo de desarrollo, y **las seis etapas siguen `NOT_GRANTED`** | concederla como etapa 4, dejarlo como alcance | **dejarlo como alcance** y abrir la 2 y la 3 por separado | educativo | los casos sintéticos y las demostraciones ya están permitidos | la etapa 2 no tiene evidencia (ningún caso del banco declara oportunidad para ese programa) y la 3 no se ha hecho |
| `U-2` · persistir y firmar las decisiones curriculares (`TD-361`) | una decisión de aprobación viaja **dentro de un diccionario**: la garantía es «una decisión con la forma de una decisión» | persistirlas y firmarlas, dejarlas | condición razonable **antes** de que una lectura curricular llegue a pantalla | institucional | todo lo demás | va con **R-1**, pendiente por indicación expresa |
| `U-3` · verificación de las fuentes (`V1`–`V5`) | **0 campos suministrables por máquina y 0 candidatos declarables hoy**; Interna y Hospital Medicine no pueden leer evidencia de ningún encuentro real | verificar, dejar provisional | verificar, empezando por `V1`: qué documento es **el** documento | educativo | la prueba de adaptabilidad ya está hecha | `V1` es decisión docente; `V2`–`V5` exigen que una persona abra el PDF |
| `U-4` · escribir frases clínicas nuevas para una familia (`TD-363`) | la composición del caso está acotada por el material ya revisado: el candidato difiere en paciente y llegada, **no en historia** | autorizar frases nuevas con su revisión, variar sólo paciente y llegada | ninguna: es juicio clínico | decide cuánto puede variar un caso generado | la infraestructura genera igual | revisión clínica de lo escrito |
| `U-5` · por dónde entra el candidato sintético (`TD-365`) | el caso no llega a ninguna pantalla, así que **ninguna persona docente puede verlo en el simulador** | la ruta de «composiciones a la espera de revisión» (cambio de pantalla), revisar fuera sobre el informe | **fuera del simulador** para la primera revisión | educativo | el caso ya está generado y marcado como no autorizado | la primera opción toca `clinical_cases.py` y la pantalla |
| `U-6` · el documento generado de coste de integración (`TD-367`) | cualquier módulo raíz nuevo lo invalida | regenerarlo siempre, fijarlo, dejar de publicarlo | regenerarlo con su propia función, que es lo que se hizo | ninguno | todo | decisión de mantenimiento |

### Enrutado (`docs/PHASE4_PRESSURE_ROUTING.md`)

| Fila | Problema | Alternativas | Recomendada | Efecto | Sin resolverla | Requisito |
|---|---|---|---|---|---|---|
| `E-1` · de qué sale el **segundo** lote (`FD-ROUTE-10`) | **hallazgo material**: de los 67 sitios de pantalla, un encuentro completo ejecuta **dos**; los primeros puestos del orden publicado por coste casi no se ejecutan, y uno de ellos es código que la aplicación no llama | seguir bajando por el orden de coste, cruzar coste × ejecución, otro orden | **cruzar los dos**: que la ejecución sea una columna más de la medición de coste | sin un lector ejecutado, comprobar que la pantalla no cambió no comprueba nada | se puede seguir enrutando por el orden actual: no bloquea | la medición de ejecución ya está hecha sobre dos encuentros completos |
| `E-2` · ¿un lector de pantalla debe recibir el **estado** y no el observable? (`FD-ROUTE-09`, `TD-321`) | `monitor_html` recibe el observable, así que la vista **no puede decirle** qué motor escribió el valor y responde heredado | cambiar la firma, dejarlo declarado en `READERS_WITHOUT_THE_STATE` | ninguna: es arquitectónica y no se toma enrutando | la procedencia no llegaría al lector más visible del encuentro | el enrutado funciona igual y está declarado | cambio de firma en el encuentro |
| `E-3` · qué hacer con el **código muerto** que el orden pone primero | `app.py::_perfusion_response_direction` no lo llama nadie: enrutarlo fue barato y correcto según el criterio, y **no acerca nada a ninguna pantalla** | retirarlo, dejarlo enrutado, dejarlo sin enrutar | ninguna | ninguno | todo | decisión de mantenimiento |
| `E-4` · cuándo deja de ser cierto `UNROUTED_DOMAIN_READERS_REMAIN` | es la condición **estructural** por la que hoy ningún lector puede ver el valor del núcleo común | — | no tomarla todavía: quedan **110** sitios sin enrutar (eran 116 antes del segundo lote) | es la última barrera antes de que un lector vea el valor del núcleo | todo el enrutado experimental | que el enrutado esté completo, que es lejos |

### Enrutado · segundo lote (`docs/PHASE5_ROUTING_SECOND_BATCH.md`)

`E-1` y `E-2` quedaron **resueltas** por la decisión docente del 2026-12-22: el criterio es el cruce de las cinco
columnas (`FD-ROUTE2-01`, implementado y medido) y la firma de los dos lectores de la pantalla cambió de forma
reversible (`FD-ROUTE2-09`). Lo que ese ciclo deja nuevo:

| Fila | Problema | Alternativas | Recomendada | Efecto | Sin resolverla | Requisito |
|---|---|---|---|---|---|---|
| `E-5` · de dónde sale el **tercer** lote (`FD-ROUTE2-12`, `TD-400`) | el segundo lote **agotó** el prefijo elegible: no queda ningún sitio que un encuentro ejecute, fuera de la persistencia y del sello, sin enrutar | `N3_PERSISTENCIA`, `N4_SELLADO`, no seguir | **`N3` antes que `N4`**: la sucesión del sello es irreversible y la persistencia es una migración con versión | decide si el enrutado sigue o se detiene aquí | el enrutado se detiene: no hay nada elegible | decisión docente; `N4` exige además una sucesión declarada |
| `E-6` · si la columna honesta es «alcanza la vista» (`FD-ROUTE2-11`, `TD-401`) | la frecuencia cuenta llamadas a la **función**: de los 11 enrutados, 4 alcanzan la vista, 3 ejecutan la función sin llegar a la lectura y 4 no se ejecutan | cambiar la columna, usarla sólo para ordenar dentro de un lote, dejarla | **ordenar dentro** de un lote ya elegido: como columna que decide sería circular, porque sólo se mide después de enrutar | método, no clínica | el cruce sigue sirviendo: lo ordena, no lo invalida | decisión de método |
| `E-7` · si la marca de procedencia debe verse, y con qué texto (`FD-ROUTE2-13`, `TD-403`) | el adaptador escribe «autoridad de presión de desarrollo» detrás de la cifra, y **nadie lo ha revisado** | revisarlo y aprobarlo, dejarlo sólo para desarrollo, no mostrarlo nunca | ninguna: es educativa | educativo: es lo primero que distinguiría, en la sala, quién escribió una cifra | el interruptor está apagado por omisión y el texto visible es el del base | revisión docente del texto |
| `E-8` · si la procedencia debe viajar **dentro** del evento almacenado (`FD-ROUTE2-10`, `TD-402`) | el panel de la **respuesta** del paciente dibuja una instantánea guardada dentro de un evento: ahí no hay estado y ninguna firma lo arregla | escribirla en el evento, dejarlo declarado | ninguna: es tocar la persistencia, que es `N3` | la procedencia no llega al panel más leído después del monitor | queda declarada en `PRESENTATIONS_WITHOUT_A_STATE` | va con `E-5`, si `N3` se abre |

## 4c. Lo que el ciclo curricular del 2026-12-22 añadió

### Currículo, candidatos e interfaz docente (`docs/PHASE5_CURRICULAR_CHAIN.md`)

| Fila | Problema | Alternativas | Recomendada | Efecto | Sin resolverla | Requisito |
|---|---|---|---|---|---|---|
| `U-7` · la retroalimentación formativa existe y **no se le puede mostrar a nadie** (`TD-420`, `FD-CURR5-04`) | la cadena sale completa, la retroalimentación se compone y pasa su guarda de 31 términos prohibidos, y `may_be_shown` es **falso** para los tres programas porque ninguno está aprobado | es `E-C1`, más la decisión separada de **a quién** y **en qué momento** | resolver `E-C1` y, por separado, la audiencia y el momento | educativo: es lo único que separa la cadena de ser útil | todo lo demás funciona y sólo se puede inspeccionar | tu aprobación; no hace falta dato nuevo |
| `U-8` · el **nivel que describe el documento** sólo está donde ningún residente llega (`TD-422`, `FD-CURR5-10`) | sólo **3** de **11** competencias lo registran, y son exactamente las tres que la asignación automática retira; las otras **8**, ninguna | registrarlo para las ocho, dejarlo como está, retirar el eje | ninguna: antes hay que decidir si ese eje sirve para algo que el año de formación no sirva ya | educativo: una lectura por nivel del documento hoy no se podría construir para ninguna competencia alcanzable | el eje del año de formación funciona y es el que se usa | trabajo de mapeo con el PDF delante, no una inferencia |
| `U-9` · la **compuerta de antecedentes** rechaza la lista del propio caso del que se copia (`TD-421`, `FD-CURR5-14`) | compara cadenas literales, y en esta familia la historia son las palabras del paciente («a stomach ulcer years ago») y no la etiqueta codificada («previous peptic ulcer») | vocabulario de sinónimos declarado por la familia, heredar la lista del caso del que se copia toda la narrativa, dejarlo | heredar la lista cuando la narrativa viene **entera** de un solo caso: es el caso de una variante | decide si un candidato puede declarar los antecedentes que su propia familia declara | los dos candidatos nuevos los declaran vacíos **y lo dicen** en lo que requiere revisión | juicio clínico sobre qué cuenta como «nombrar» un antecedente |
| `U-10` · hacer **alcanzable** una de las tres competencias sin contexto (`TD-424`, `FD-CURR5-13`) | el candidato está escrito; un caso no cierra la necesidad | declarar esa familia contexto clínico de la competencia y decidir qué pasa con el motor heredado, o dejar las tres como están | ninguna: son dos decisiones docentes, y la segunda toca el motor que `curriculum.py` conserva «para la migración» | educativo: tres competencias que ningún residente puede recibir | las otras ocho se asignan igual | tu decisión sobre el contexto y sobre el motor heredado |
| `U-11` · la **revisión docente de un candidato** no deja rastro (`TD-425`, `FD-CURR5-18`) | la página no persiste nada: las notas viven en la sesión y el acta se copia | persistir y firmar, dejarlo | va con `U-2` y `R-1`, **pendientes por indicación expresa** | institucional | la revisión se puede hacer y lo que quede es lo que esa persona copie | la política de retención |
| `U-12` · la página **encendida** no se comprobó en un navegador (`TD-426`, `FD-CURR5-19`) | apagada, el texto visible es idéntico carácter por carácter a `86ba95f`; encendida, se midió dibujándola entera (100 elementos) y no se vio | añadir un parámetro de entorno a los servidores de la skill, capturar de otro modo, dejarlo | decisión de mantenimiento, no clínica | de la página encendida se sabe qué dice y no cómo se ve | nada bloquea: la compuerta está apagada | tocar los scripts de la skill, que este encargo no autorizaba |

## 4d. Lo que el ciclo del razonamiento de manejo del 2026-12-22 añadió

### La comparación retrospectiva (`docs/PHASE3_RETROSPECTIVE_CAPTURE.md`)

Contexto medido, para no volver a discutirlo: de las **cinco** preguntas que el encuentro pone en pantalla,
**ninguna** pregunta por lo que ya pasó; de las **diez** frases del material real escritas en una entrada posterior,
**dos** enuncian lo observado, **dos** se refieren a haberlo visto y **una** compara, y las cinco cayeron en casillas
que pedían otra cosa. Por eso la captura es **una** pregunta que **sustituye** una lectura ajena, y no un
cuestionario nuevo. Está detrás de `MRS_RETROSPECTIVE_COMPARISON`, apagada por omisión.

| Fila | Problema | Alternativas | Recomendada | Efecto | Sin resolverla | Requisito |
|---|---|---|---|---|---|---|
| `Q-1` · la captura de la **última** decisión no tiene tramo (`TD-412`) | un tramo necesita una decisión posterior para su paso 8, así que lo capturado tras la última orden queda reportado al lado en vez de dentro de un tramo | darle un «tramo abierto» cuyo paso 8 sea la celda `THE_ENCOUNTER_OFFERED_NO_LATER_DECISION` que ya existe, dejarlo reportado aparte | **el tramo abierto**: los pasos 6 y 7 no necesitan un paso 8 para ser lo que son, y hoy la evidencia más tardía del encuentro es la que peor se lee | afecta a la última decisión de **todo** encuentro | la captura se registra igual y se reporta entera y citada | sólo tu decisión: es capa de lectura |
| `Q-2` · si una decisión intermedia sin contestar vuelve a ofrecerse (`TD-413`) | hoy la casilla se ofrece una a la vez y la ocasión se pierde | volver a ofrecerla, no volver a ofrecerla | **no volver a ofrecerla**, y es una decisión de significado, no de comodidad: volver a ofrecerla cambia «lo que vio justo después» por «lo que recuerda haber visto», y entonces deja de ser evidencia de reevaluación | cambia qué significa cada captura registrada | se pierden ocasiones, y eso queda dicho | sólo tu decisión |
| `Q-3` · abrir la compuerta en desarrollo y conceder la lectura formativa (`TD-418`) | `formative_sequence(offer=True)` **falla cerrado** mientras ningún marco tenga la decisión docente | abrir la compuerta sin lectura formativa, abrir las dos, ninguna | **abrir la compuerta en desarrollo y dejar la lectura formativa para después**: son dos decisiones y la segunda no se sigue de la primera | sin abrirla, nadie ha usado nunca la casilla y todo lo que se afirma de su contenido descansa en sondas declaradas | la secuencia de ocho pasos existe y está probada, y no se le ofrece a nadie | va con `E-C1`: **el mismo** tipo de concesión |
| `Q-4` · si la lectura de los ocho pasos es una capa del almacén o una vista (`TD-419`) | la captura **no** se persiste como representación ligada a su evidencia | tercera capa del almacén, vista de la primera | ninguna hoy | decide si una lectura posterior puede reconstruirse | nada se persiste, que es el estado declarado | va con **R-1**, pendiente por indicación expresa |
| `Q-5` · ampliar el marcador del clasificador y el léxico del movimiento (`TD-411`, `TD-416`) | la pregunta **evita** un marcador ciego al tiempo verbal en vez de arreglarlo, y el léxico del movimiento es corto: 42 declaradas, **3** ejercitadas, sólo en inglés | ampliarlos, dejarlos | ninguna hoy: ampliarlos **reabre mediciones ya reportadas**, y eso se decide midiendo frase por frase, no de una vez | cambiaría cifras ya publicadas de este mismo ciclo | la captura funciona porque **no** depende del léxico: con casilla propia el léxico dejó de sostener nada | decisión de mantenimiento, con la remedición al lado |

---

## 4e. Lo que el ciclo del encuentro completo del 2026-12-22 añadió

### El recorrido de punta a punta por las pantallas reales (`docs/PHASE5_E2E_ENCOUNTER_THROUGH_THE_SCREENS.md`)

Este ciclo **no añadió una línea de código de producción**: su único archivo nuevo es un arnés de pruebas que
conduce `app.py` con `AppTest` de principio a fin —entrada, apertura, reanudación, tres decisiones con su
razonamiento, cierre con la revisión completa y el Management Trace leído en las dos pantallas—, sobre SQLite y
PostgreSQL, sin red, sin credenciales y sin IA. Lo que trae son **tres hallazgos medidos** y una **corrección**.

**Corrección de un informe anterior de hoy.** Dije que la reparación de `create_attempt` era la segunda barrera de
la elección del intento activo. **Medido, es más estrecho que eso:** la página reanuda por
`render_dashboard`/`start_encounter` → `restore_attempt` y **no llama a `create_attempt`**, de modo que quitar esa
rama **no hace fallar ninguna** de las nueve pruebas del recorrido. Sigue siendo barrera real de **concurrencia** —la
ventana que incluye la generación del encuentro—, no del camino de reanudación diaria. La primera barrera, el índice
único parcial, resultó **no ser opcional**: quitarla no es siquiera una mutación aplicable, porque la tienda deja de
abrir.

| Fila | Problema | Alternativas | Recomendada | Efecto | Sin resolverla | Requisito |
|---|---|---|---|---|---|---|
| `X-1` · con dos encuentros abiertos, la página reanuda uno en silencio (`TD-440`) | la página elige por `updated_at DESC, id` y la tienda, llamada en el mismo momento, **rehúsa** por `created_at, id`: dos criterios de desempate distintos para el mismo estado | alinear el criterio de la página con el de la tienda y dejar que la negativa llegue a la pantalla, dejarlo como está | **alinearlo**, pero es **tu** decisión porque cambia lo que ve el residente en un estado que no debería existir | sólo alcanza a un estado que las dos barreras hacen muy improbable; medido, la página reanuda el más reciente | el recorrido funciona y la concurrencia sigue protegida | decisión docente: toca la pantalla del residente |
| `X-2` · el registro aparece tras la **reflexión**, no tras el encuentro (`TD-442`) | `_finalized` exige `completed` **y** `review_completed`, que son 18 campos en cuatro pasos: un encuentro jugado y cerrado con la reflexión a medias **no deja registro** en «My encounters» | aceptarlo para el piloto, dejar el registro de todo encuentro cerrado | ninguna: es decisión docente sobre qué significa «encuentro cerrado» | afecta a todo encuentro que se termine sin completar la revisión | el recorrido completo sí deja su registro | decisión docente |
| `X-3` · una representación que no se guardó al cerrar no se anuncia (`TD-443`) | si la escritura falla, la pantalla **sigue mostrando** el registro —leído en vivo— y la única señal es la **ausencia** de la frase «This is the record kept with the encounter when it closed» | distinguirlo en pantalla, volver bloqueante la escritura, dejarlo | ninguna hoy; la segunda cambia el cierre del encuentro y la primera, la pantalla | medido con la escritura anulada: la pantalla del residente pasa igual y fallan sólo las tres pruebas del almacén | nada se pierde: el registro se puede releer | va con **R-1**, pendiente por indicación expresa |

---

## 4f. Lo que el ciclo de la sexta familia del 2026-12-22 añadió

### La infección con compromiso respiratorio (`docs/PHASE5_SIXTH_FAMILY.md`)

La sexta familia se **eligió midiendo**, no por juicio clínico: el censo cruza, por familia, lo que el banco tiene,
lo que la sala distingue y **qué acoplamiento común estrenaría**. Gana la **infección con compromiso respiratorio**
con **tres** estrenos (`systemic_stress`, `oxygen_demand`, `respiratory_distress`) frente a **uno** de las otras dos
candidatas admisibles. Corre sobre el **mismo** núcleo, con el par escritor-más-señal ya certificado, y llama a la
función de antipiréticos de la sala en vez de copiarla. De las cinco coordenadas de su región **sólo una es nueva**.

| Fila | Problema | Alternativas | Recomendada | Efecto | Sin resolverla | Requisito |
|---|---|---|---|---|---|---|
| `S-1` · la **reserva de extracción** decide si una fiebre cuesta algo, y los perfiles comprometidos no están de acuerdo (`TD-452`) | con reserva **2,5** —cinco de los seis perfiles— la misma fiebre deja la deuda en 0,0 y las cinco variables observables en **0**: el núcleo firma la coordenada y el residente no vería nada. Con **1,0** —el de la hemorragia digestiva— la deuda llega a 26,64 y la FC sube **12,16 /min**. **[MEDIDO]** | elegir una, dejar las dos y declarar que el estreno depende del perfil | ninguna: es una decisión **del núcleo**, no de la familia, y por eso no la tomó la línea que la midió | decide si el estreno de la demanda alcanza algo observable en cualquier familia, no sólo en ésta | la familia corre y mide igual; lo que queda sin decidir es qué significa su resultado | tu decisión, y afecta a más de una familia a la vez |
| `S-2` · si la **compuerta de la secuencia única** aplica a una familia que se abre sólo para desarrollo en sombra (`TD-454`) | `renal_colic` estrena **dos** acoplamientos, es la otra familia con fiebre (38,9 °C) y la **única** que declara antipirético y analgesia opioide entre sus acciones definitivas —órdenes sobre dos de las tres entradas candidatas del estrés—, y la compuerta la rechaza con **1** curso | mantener la compuerta para todas, eximir a las familias de sólo desarrollo | ninguna hoy; se resolvió **por la compuerta** y no por preferencia, que es lo correcto mientras no decidas | si no aplica, `renal_colic` es la séptima y su primer estreno ya está medido | la sexta familia está elegida y migrada igual | tu decisión |
| `S-3` · el **escritor de la evolución del distrés** respiratorio (`TD-453`) | hoy el distrés se estrena **sólo en la llegada**: no hay escritor de su evolución | escribirlo con su magnitud y su región, dejarlo declarado | ninguna: exige una magnitud que nadie ha escrito y su revisión | el tercer estreno de la familia es de llegada y no evoluciona | los otros dos estrenos funcionan y están medidos | magnitud nueva, con región y revisión |
| `S-4` · `collapse` y `preload_congestion` | de los cinco acoplamientos sin estreno, estos dos **no tienen entrada que ninguna familia pueda alimentar**: el primero es una consecuencia terminal, el segundo el cruce de un volumen con una bomba sin reserva | — | ninguna, y conviene que conste: **si han de dispararse alguna vez, no será migrando una familia** | ninguno hoy | todo | decisión de diseño del núcleo |

**Dos hallazgos que no son decisiones, y conviene que consten.** El **antibiótico**, acción definitiva de la
familia, **no hace nada dentro del encuentro en ninguno de los dos motores** —su latencia es de 60 minutos—; y de las
tres entradas candidatas del estrés que el núcleo nombra, el banco escribe un número para dos (glucosa y
temperatura) y para el **dolor ninguno**: no hay dolor numerado en ningún caso.

---

## 4g. Lo que el ciclo de la séptima familia del 2026-12-23 añadió

### No hay séptima familia, y los dos acoplamientos que quedan tienen nombre y cifra (`docs/PHASE5_SEVENTH_FAMILY.md`)

La fila `S-4` de arriba lo anticipó —«si han de dispararse alguna vez, no será migrando una familia»— y este ciclo
lo **midió**. Aplicada la regla de la sexta familia con las seis ya migradas, **no queda candidata**: `asthma` y
`trauma`, las dos que seguían en pie, alimentaban sólo `respiratory_distress`, que la sexta ya estrenó. El control
negativo de la regla está medido: con las cinco de entonces **sí** elegía, y eligió `pneumonia`.

Lo que queda, entonces, no son familias sino **dos decisiones clínicas sobre el núcleo común**, cada una con su
paciente concreto y sus trayectorias comparativas.

| Fila | Problema | Alternativas | Recomendada | Efecto | Sin resolverla | Requisito |
|---|---|---|---|---|---|---|
| `C-D9` · la **escala** de la congestión por precarga (`TD-467`) | **Paciente:** `acs_70f_left_main`, la mujer de 70 años con oclusión del tronco izquierdo, **único** de los diez casos anclables cuya reserva de bomba no es plena (0,5; los otros nueve, 1,0). *[2026-12-31, `TD-1500` sobre lo que midió `TD-883`: **esa premisa ya no es cierta y la fila se deja como está para no alterar la historia**. Ese 0,5 no era del paciente: venía de la referencia fija de la Fase 2 que el adaptador de ACS devolvía en lugar del arribo, y desde `TD-597` (`1e74fed4`) los casos anclan el arribo que declaran. Medido hoy sobre **25** casos anclables, la reserva vale **1,0 en todos** y el déficit es exactamente 0, así que la congestión por precarga **no alcanza a ningún paciente del banco**: la opción (a) ya no tiene paciente sobre el que medirse y la (d) pasa a describir lo medido. Esto **no elige** ninguna de las cuatro ni ninguna magnitud; sólo dice que el problema de esta fila se midió sobre una lectura que el repositorio ya corrigió. `phase5_families.seventh_census.pump_reserve_census()`]* **Trayectorias:** sin el dueño del agua pulmonar, congestiona desde **12 000 mL** (10 000 en rejilla fina, `L = 0,0031`); la sonda sintética del propio núcleo, que parte de un llenado más alto, desde **6 000 mL**; la rodilla está en **0,85** y con 8 litros el llenado sólo llega a 0,8184. **[MEDIDO]** Clínicamente, uno o dos litros bastarían en esa paciente. | (a) bajar la rodilla; (b) subir la ganancia; (c) ambas; (d) dejar la escala como está y declarar que la congestión por precarga no es observable en el banco | **(a)**, y sola: la rodilla es la que decide *a partir de cuándo*, y la ganancia sólo *cuánto*; tocar las dos a la vez haría indistinguible cuál movió el resultado. Pedirla **antes** de cualquier promoción, nunca junto con ella | clínico y formativo: hoy un residente puede sobrecargar de volumen a esta paciente y no ver ninguna consecuencia | el acoplamiento sigue sin estreno, y la familia que más cerca está —el edema— no lo ejerce porque posee el agua pulmonar | **decisión clínica**: es elegir una magnitud fisiológica |
| `C-D10` · si el volumen administrado debe sumar agua pulmonar **cuando la enfermedad ya la escribe** (`TD-467`) | **Paciente:** el mismo. Su escritor de enfermedad, `disease_module:acs-congestion`, declara `lung_water_authority = True`, y por la regla P2O-3 del núcleo —nunca los dos— el acoplamiento común queda **reemplazado para toda la corrida**: **veinte litros de cristaloide dejan su agua pulmonar exactamente igual que cero** (`L = 0,136314` invariable). **[MEDIDO]** Hasta 4 000 mL los dos escenarios son indistinguibles, así que el control hay que llevarlo alto para que diga cuál barrera manda | (a) dejar P2O-3 como está; (b) permitir que el acoplamiento común **sume** sobre lo que la familia escribe; (c) que el escritor de familia reciba el volumen y decida él | **(b) no**, y conviene decirlo: sumar dos fuentes sobre el mismo canal es justo lo que P2O-3 evita. **(c)**, si se abre: deja una sola autoridad por canal y hace que el volumen llegue. Pero es **tocar el núcleo**, así que va con una enmienda, no con un interruptor | clínico: es la diferencia entre que la sobrecarga de volumen tenga consecuencia o no en los pacientes que ya tienen agua pulmonar escrita | la regla sigue siendo coherente y el cortocircuito sigue ahí, declarado y medido | **decisión clínica y de arquitectura del núcleo**: exigiría una enmienda |
| `C-D11` · las **dos magnitudes** de la regla del colapso (`TD-468`) | De los **10** casos anclables, **0** declaran la regla; el perfil por omisión la tiene apagada (`None`/`None`). El núcleo exige las dos a la vez —umbral de gasto y límite de carga— o falla cerrado, y dice expresamente que **no fija ningún umbral clínico** (P2E-3). **[MEDIDO]**, con su control positivo: con una sola, `CoreInvariantError`; con las dos, lo acepta | (a) declararlas para una familia; (b) declararlas en el perfil común; (c) dejarla apagada | **(c) por ahora**: no hay ningún uso que la pida y encenderla añade un estado terminal que nadie ha revisado. Si se enciende, **(a)** antes que **(b)**: una familia acota a quién alcanza | ninguno hoy: nada la lee | el acoplamiento sigue sin estreno, que es exactamente lo que está medido | **decisión clínica**: son dos umbrales fisiológicos |

**Un defecto de medición que no es una decisión tuya, y conviene que conste** (`TD-466`): la clave
`congestion_visible` de la sonda de volumen del núcleo compara `L_con >= L_sin` con **los dos en 0,0**, así que se
cumple **por empate** y dice «congestión visible: sí» de una congestión que no ocurrió. Está en `clinical_core/` y en
un registro sellado, de modo que repararla exige una enmienda o un registro sucesor; queda declarada con su cifra.

---

## 5. Paquete **técnico**: lo que ya no requiere tu decisión

El apartado 8 del mandato da autorización permanente para resolver defectos técnicos, reparar la persistencia,
construir adaptadores, desarrollar integraciones experimentales, ejecutar certificaciones y publicar avances. Esta
sección existe para que **no vuelvas a leer estas filas como pendientes tuyas**:

| Ya autorizado, sin consultarte | Qué sigue siendo tuyo |
|---|---|
| Resolver defectos técnicos equivalentes a los ya reparados | Un cambio incompatible con un registro histórico o una garantía certificada |
| Reparar la persistencia y verificarla en PostgreSQL | La política institucional de retención (**R-1**) |
| Elegir mecanismos y magnitudes **provisionales** para candidatos experimentales | Aprobar una magnitud como calibración clínica |
| Seleccionar familias clínicas experimentales | Ampliar una autoridad fisiológica real en tiempo de ejecución |
| Construir, conectar y verificar experimentalmente el enrutado N1 | **Activar** el enrutado, que sigue sujeto a las compuertas |
| Ampliar el currículo y generar casos candidatos sintéticos | La aprobación educativa y la evaluación formal de competencias |
| Ejecutar pruebas y certificaciones, y detener corridas superadas | El despliegue para residentes (**P-1**) y cualquier gasto no autorizado |

**La única decisión técnica que queda abierta** y que no cae en esa tabla:

### T-1 · Equivalencia numérica multiplataforma

| Campo | |
|---|---|
| **Problema** | Los registros congelados sólo se reproducen byte a byte en el entorno de referencia (Ubuntu 24.04, glibc 2.39, CPython 3.11.18, x86_64). Medido: `atanh` difiere entre glibc 2.39 y 2.43 en **2 de 160** evaluaciones, 1 ULP cada una, y es la única función de biblioteca de la cadena que llega a los cinco campos categóricos del registro del asma. |
| **Alternativas** | (a) mantener **separadas** la certificación exacta —sólo en el entorno de referencia— y una equivalencia numérica multiplataforma con **límites por magnitud**; (b) introducir una tolerancia global; (c) no certificar fuera de la referencia. |
| **Recomendada** | **(a)**, que es lo que el mandato ordena. **(b) está excluida por el mandato**: «sin modificar registros sellados ni introducir tolerancias globales». |
| **Efecto** | Ninguno clínico: es reproducibilidad, no fisiología. |
| **Sin resolverla** | La certificación exacta, que ya tiene su entorno: **medido el 2026-12-22, el contenedor `ubuntu:24.04` ES el entorno de referencia** (huella idéntica, 0 de 160 evaluaciones distintas). |
| **Requisito** | Que los límites por magnitud se declaren **por campo** y no como una tolerancia global, y que no se use la magnitud de una diferencia numérica para declarar equivalencia clínica. |

---

## 6. Lo que no cambia mientras nada de esto se resuelva

- `COMMON_CORE_RUNTIME_AUTHORITY = False`; la autoridad viva sigue acotada a la presión de GI y al control manual de
  norepinefrina, sólo en desarrollo y sólo en los dos casos de hemorragia digestiva.
- El lector, `clinical_core/`, los baselines, las concesiones y los registros sellados no se tocan.
- Ningún marco curricular está aprobado y ninguna lectura curricular se muestra en pantalla.
- El piloto con residentes sigue **pospuesto**, y nada se despliega para residentes.
- La IA no asigna: sin puntaje global, ranking ni tabla de posiciones.

---

## 7. Fuentes

| Fila | Fuente del detalle |
|---|---|
| C-D0 a C-D7 | `docs/PHASE3_GI_E4_AI_PRELIMINARY_REVIEW.md` §3; `docs/PHASE3_GI_STAGE_3B_DECISIONS.md` |
| C-L1 | `docs/PHASE3_COMMON_TONE_RATIFICATION.md`; `docs/PHASE3_GI_JOINT_REGION_RATIFICATION.md` |
| E-C1 a E-C3 | `docs/PHASE3_CURRICULAR_INFRASTRUCTURE.md`; `curricular_registry.py`; `TD-250`, `TD-251`, `TD-252` |
| R-1, R-2 | `docs/PHASE3_CLINICAL_TRACE_PERSISTENCE.md` |
| P-1, P-2 | `docs/PHASE3_GI_PILOT_PROTOCOL.md`; `docs/PHASE3_PILOT_PRESERVATION.md`; `TD-168` |
| T-1 | `docs/revision/PHASE2_AMENDMENT_5_CONTROLLED_DIAGNOSIS.md` §4h; `test_numeric_reference_analysis.py` |
| Autorizaciones | Mandato del 2026-12-22, apartados 8 y 9 |

**Lo que este registro no sustituye.** El Decision File (`docs/COLA_DECISIONES_AI_ADVISOR.md`) sigue siendo donde se
asienta una decisión **tomada**. Este archivo lista las que **no** lo están.

---

## Paquete de revisión docente · `R1-06` y las dos mitades de conducta del encuadre (2026-12-28)

**Una sola pregunta, tres sitios donde aparece.** No se decidió nada en el código: el árbol conserva la fuente
posterior y las pruebas que afirman la otra quedan **rojas y señaladas**.

| campo | contenido |
|---|---|
| **Qué se decide** | Si la reevaluación que el residente ya nombra sirve de **evidencia** para distinguir «el paciente respondió» de «el problema se resolvió», o si esa distinción sólo puede venir de una casilla propia del encuentro. |
| **Por qué está pendiente** | Dos fuentes del repositorio se contradicen: el cierre de vocabulario del **2026-12-20** liga esos dos comportamientos de `R1-06` a `reassessment.resident` y `reassessment.timing`; el `DECLARED_GAPS` del **2026-12-21** declara que esa ligadura es «la lectura gruesa que esta capa existe para reemplazar». Elegir en silencio no corresponde. |
| **Qué está medido** | Las dos entradas cambian **exactamente dos** comportamientos de Urgencia y ninguno más. Censo de Urgencia: **29 ligados / 4 huecos** sin ellas, **31 / 2** con ellas. Marco candidato de Interna: **7 de 11** sin ellas, **9 de 11** con ellas. |
| **Qué NO se hizo** | No se restauraron las dos entradas, no se adaptaron las seis pruebas que las afirman, no se tocó `DECLARED_GAPS` y no se inventó ninguna palabra de léxico. |
| **Qué desbloquea** | El censo curricular de Urgencia queda con un solo número, y las seis pruebas vuelven a verde por una decisión y no por un ajuste. |
| **Referencia** | `TD-531`; junto a `TD-517`, las dos mitades de **conducta** del encuadre (traspaso y contexto de caso reciente), que son la misma familia de preguntas. |

**Las tres juntas, en una frase:** el registro ya lleva *lo que el encuentro entregó* y *lo que el residente ordenó*;
lo que no tiene es un lugar donde el residente diga **qué hizo con ello** —con el traspaso, con la exposición reciente,
y con la diferencia entre responder y resolver—. Son tres campos, no tres sistemas, y el precedente de cómo añadirlos
sin construir un cuestionario paralelo ya existe: `retrospective_capture/`, apagado por omisión.

---

## Paquete de revisión clínica · Qué significa aquí que un cerebro esté mal perfundido (2026-12-28)

**Cuatro preguntas que son una sola cadena**, medidas en el mismo ciclo y todas sin tocar `clinical_core/`.

| campo | contenido |
|---|---|
| **Qué se decide** | (1) Si la consciencia debe venir de un **mecanismo** o pueden quedarse los dos umbrales que hoy la producen. (2) Cuáles de los tres canales efectivamente vacíos deben tener escritor —`W` ventilación, `N` depresión del SNC, `K` potasio— y con qué entrada. (3) Si la consciencia debe leer `G` **donde `G` ya existe**, en vez de leer el umbral de saturación. (4) Qué hacer con la nota de la guarda de `G`, que dice lo contrario de lo que la corrida hace. |
| **Por qué está pendiente** | Las cuatro exigen elegir una **magnitud fisiológica** o escribir dentro del núcleo certificado, y ninguna de las dos cosas se hace sin decisión clínica. La (4) además cuesta una enmienda y su certificación **por un comentario**. |
| **Qué está medido** | Con el perfil comprometido, el nivel de consciencia es **exactamente** `max(llegada, escalera de presión, escalera de saturación)` —`((80,1),(65,2))` y `((87,1),(80,2))`— recomputado minuto a minuto en las diez corridas. **Una** corrida se mueve por presión, **cinco** por saturación (dos con el peldaño tapado por la llegada), **cuatro** no se mueven. El deterioro primario `N` vale **0,00** en las diez y en los sesenta minutos, y el núcleo **ya declara** por qué: «no contributor, integrator step or case writes N». De los **doce** canales, **cuatro** declaran no tener escritor (`G`, `W`, `N`, `K`); medido, **`G` sí se escribe** en tres corridas (edema 0,266; embolias 0,75), de modo que **esas tres sí tienen mecanismo** detrás del umbral y los dos opioides no. La única entrada cerebral que existe (`cerebral_substrate`, glucosa → carga reversible) **no apunta a `N`**, está plomada **sólo** en un adaptador **no registrado** y **se niega a elegir su magnitud**. |
| **Qué NO se hizo** | No se declaró ninguna enmienda, no se eligió ni calibró ninguna magnitud, no se escribió ningún canal, no se corrigió la nota de `G`, no se editó `clinical_core/` —comprobado por el propio arnés—, no se tocó el lector, los baselines ni ningún registro sellado, y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. |
| **Qué desbloquea** | Que la consciencia que ve el residente deje de ser un umbral de presión y saturación y pase a ser una lectura de perfusión. Es la condición previa de cualquier consecuencia neurológica del retraso, y por tanto de las cuatro preguntas abiertas de `TD-521` sobre el paro. |
| **Referencia** | `TD-533`, `TD-534`, `TD-535`; `docs/PHASE5_CEREBRAL_OXYGENATION_CHANNELS.md`, `docs/PHASE5_UNWRITTEN_CHANNELS.md`. Se cruza con `TD-532`: la hipoglucemia es el único sitio del árbol donde una entrada cerebral está plomada, **y no está registrada**. |

**En una frase:** hoy el código responde que un cerebro está mal perfundido **cuando la presión baja de 80 o la
saturación de 87**. Decidir si eso basta es la pregunta; las tres capas de canal que harían otra respuesta posible
están medidas, nombradas y vacías.

**Añadido el 2026-12-28 (`TD-540`), sobre la primera de las cuatro preguntas de `TD-521`** —si la conjunción del colapso
debe seguir siendo el mínimo—. Medido en los 349 minutos del curso sin tratar, los dos casos de GI y los tres testigos:
la **extremidad de la entrega no liga la conjunción ni un solo minuto** (cero en las seis combinaciones, aunque falla
antes y satura primero), la **perfusión liga exactamente 146 minutos** en un solo tramo continuo, y el testigo mueve
**dónde** empieza la ventana (103 · 85 · 68) sin cambiar su **largo**. Así que la conjunción **no es decorativa** —hace
trabajo 146 minutos— pero **todo** ese trabajo lo hace **una sola** de sus dos extremidades, y el ancho de la ventana
**no es graduable por el testigo**. La decisión sigue siendo docente; lo que faltaba era saber quién liga.

**Y el 2026-12-28, más tarde (`TD-541`), el porqué, que resultó más general**: la entrega **no liga en ninguna de las
diez corridas publicadas** —las **seis** familias migradas, no sólo GI— y **no puede**, porque sus umbrales están **por
encima** de los de la perfusión (0,75 / 0,50 contra 0,55 / 0,35) y tendría que correr **0,15 a 0,25 por encima** de la
perfusión relativa para que su falla fuese la menor. **Nunca corre por encima**: el máximo de `entrega − perfusión` es
**exactamente 0,00000** en las diez corridas y en los 349 minutos del curso sin tratar. De modo que **lo que `min`
conjuga hoy, en todo el árbol migrado, es una sola extremidad**: la conjunción es una lectura de perfusión con otro
nombre. (En cambio los **146 minutos sí son de GI**: dependen de que aquí las dos entradas casi coincidan; en el opioide
difieren hasta 0,77.) **Tres opciones, todas docentes**: dejar el mínimo como está, bajar los umbrales de la entrega
para que pueda ligar, o quitar la conjunción. Ninguna se tomó aquí.

---

## Contradicción entre fuentes, señalada y no resuelta (2026-12-28)

`CLAUDE.md` manda: «Si dos fuentes se contradicen, señalar la contradicción y pedir decisión: no elegir en silencio ni
crear una tercera versión.» Ésta es una.

| campo | contenido |
|---|---|
| **Qué se pide** | El mandato vigente dice, en su punto 3: «**Management Trace**: desarrolla las dos capacidades restantes del encuadre, respetando el versionado y distinguiendo contexto de evidencia de conducta.» |
| **Qué lo impide** | Las dos capacidades están **medidas** y las dos exigen tocar el encuentro, no el registro. `R1-07·b1` —que el residente **separe** la interpretación del traspaso de sus observaciones— necesita «**una casilla donde diga qué hizo con el traspaso**: un campo nuevo del encuentro, no otra versión del registro» (`TD-517`), y la propia clase del hueco lo dice: «no slot of the record carries the resident **saying** they set the handover aside». `R2-03·b2` se indexa por sesgo cognitivo y no por caso, así que leerlo después exigiría que el encuentro **retuviera** algo que hoy no retiene. |
| **Con qué choca** | Varias decisiones docentes vigentes cierran exactamente esa puerta: `FD-REAS2` y `FD-ADAPT` se cerraron «**sin añadir ninguna casilla ni pregunta al encuentro**», `TD-413` registra que ofrecer más casillas «convertiría el encuentro en un cuestionario, **que es lo que el encargo prohíbe**», y el mandato de continuidad ordenó «**no construyas un sistema educativo paralelo ni añadas cuestionarios redundantes**». |
| **Por qué no la resolví** | Cumplir el punto 3 **requiere** añadir al encuentro lo que las otras fuentes prohíben añadir. No hay una tercera versión honesta: o se añade la casilla, o la capacidad queda abierta. Elegir en silencio es justamente lo que `CLAUDE.md` prohíbe. |
| **Qué sí está hecho** | La **mitad material** del encuadre está cerrada y en pantalla: la impresión del traspaso llega al registro con procedencia `AUTHORED` bajo `CT-2`, y los casos recientes llegan bajo `CT-3`. Lo que falta es **sólo** la mitad de conducta, y está nombrada campo por campo. |
| **Qué decidir** | (1) Si se autoriza **una** casilla nueva en el encuentro para el traspaso —y, si sí, si va durante el encuentro o en la revisión posterior, que son dos significados distintos de lo que se registra—. (2) Si `R2-03·b2` justifica que el encuentro **retenga** el índice por sesgo. (3) O si las dos capacidades quedan declaradas como huecos permanentes, que es una respuesta legítima y hoy es la de hecho. |
| **Referencia** | `TD-514`, `TD-517`, `TD-413`; `docs/PHASE3_TRACE_FRAMING_VERSION_CT2.md`, `curricular_behaviors.DECLARED_GAPS`. |

**En una frase:** la mitad del encuadre que se podía cerrar leyendo lo que ya existe **está cerrada**; la otra mitad no
se cierra leyendo, sólo preguntando, y preguntar es lo que está prohibido sin tu decisión.

---

## Qué familia se abre a continuación, y con qué criterio (2026-12-28)

| campo | contenido |
|---|---|
| **Qué se decide** | (1) Si la cola de familias debe ordenarse por un criterio que **sólo pueden cumplir las familias ya migradas**. (2) Si se registran los adaptadores **escritos y no registrados** de anafilaxia, hipoglucemia e infección respiratoria (`TD-532`). (3) Qué se hace con las familias que la compuerta medida rechaza (`FD-CASES-06`, `TD-226`) y cuál de las dos compuertas es la de registro (`FD-CASES-05`), las dos de `TD-353`. |
| **Por qué está pendiente** | Abrir una familia a la sombra, registrar un adaptador y cambiar el criterio de la cola son decisiones de alcance, no mediciones. Ninguna se tomó. |
| **Qué está medido** | La cola publicada deja **dos** candidatas —síndrome coronario agudo (6 vías, **0** cursos distinguibles) y embolia pulmonar (5 vías, **1**)— y la compuerta pide **2**, así que dentro de la cola **cero** pasan. Fuera de ella pasan **cinco**: `anaphylaxis` (3), `trauma` (3), `asthma` (3), `bradycardia` (2) y `pneumonia` (2). Cuatro están fuera por `NO_TIENE_ADAPTADOR_DE_SOMBRA` y una por no mover ninguna vía común. **Entrar en la cola exige adaptador**, y su criterio de orden sólo tiene valor donde lo hay (`shared_pathways` es `None`, no cero, en las cuatro). Y **`bradycardia` pasa la compuerta**: es la familia que `TD-537` midió como la única de la cola con mecanismo propio nuevo —ritmo como máquina de estados, reserva cronotrópica bajo bloqueo y **potasio**— con **ninguna** de sus seis acciones mapeada. |
| **Qué NO se hizo** | No se eligió ninguna familia, no se abrió ninguna a la sombra, no se registró ningún adaptador —siguen **seis** y `bradycardia` no está—, no se declaró ninguna oportunidad, no se escribió ningún canal (`K` incluido) y no se tocó `clinical_core/`. |
| **Qué desbloquea** | Ampliar el banco **sin duplicar mecanismos**, que es la línea 4 del mandato. Hoy el criterio publicado apunta a las familias que menos añaden, y la que más añadiría está fuera de la medición por no haber migrado todavía lo que la haría valiosa. |
| **Referencia** | `TD-543`, `TD-537`, `TD-353`, `TD-532`; `docs/PHASE4_FAMILY_PRIORITIES.md` (anexo del 2026-12-28), `docs/PHASE4_R2_01_OPPORTUNITY.md`. |

**En una frase:** la cola ordena por mecanismos **ya migrados**, de modo que la familia que traería uno nuevo —la
bradicardia, que **sí** pasa la compuerta de los dos cursos— no aparece en ella; abrirla significa además abrir el canal
del potasio, y eso es decisión tuya.

---

## El aclaramiento del lactato no es observable dentro del encuentro (2026-12-28)

| campo | contenido |
|---|---|
| **Qué se decide** | (1) Si el aclaramiento del lactato tras la reanimación debe **verse** dentro de los 120 minutos del encuentro. (2) De ser así, si eso toca al motor heredado, al núcleo común o al acoplamiento entre los dos. (3) Si las dos constantes del lactato del núcleo deben ser comunes o propias de cada familia. |
| **Por qué está pendiente** | Las tres son decisiones clínicas y de modelado. Ninguna se puede resolver midiendo, y ninguna se tomó. |
| **Qué está medido** | **En la sala** (motor heredado, lo que el residente ve): en los **480** pasos de las veinte trayectorias certificadas el lactato baja **una sola vez**. Transfundir en el minuto 0 lo deja **exactamente** en su valor de llegada —4,40 y 3,40— durante las 25 lecturas, y los cambios de tasa de norepinefrina posteriores no lo mueven ni un punto; transfundir en el minuto 30 sólo lo detiene desde ahí; sin transfusión sube de 16 a 20 de 24 pasos. Descontados los cuatro cursos repetidos que el registro ya declara, son **16 cursos distintos** y el hallazgo se sostiene en todos. **En el núcleo común** (sin autoridad): el mecanismo sí tiene aclaramiento de primer orden, pero su producción lee la **deuda acumulada**, no el déficit del minuto; en **cinco de las diez** corridas migradas la deuda vale **cero en todos los minutos**, así que la producción es idénticamente nula y lo visible es el valor de llegada decayendo; y las dos constantes **no son comunes** —la hemorragia digestiva aclara al doble de velocidad y produce con 2,3 veces la ganancia de las otras ocho—. |
| **Qué NO se hizo** | Ninguna magnitud elegida ni propuesta, ninguna fisiología cambiada, ningún registro sellado tocado, `clinical_core/` y el lector intactos, ninguna autoridad ampliada y **ninguna revisión docente**: nadie ha leído estas veinte trayectorias con esta pregunta. |
| **Qué desbloquea** | La línea 1 del mandato —producción y aclaramiento del lactato— más allá de medir. Y, si la respuesta a (1) es que sí, una oportunidad formativa que hoy no existe: el lactato es el indicador con que se juzga una reanimación, y en el simulador no responde a ella. |
| **Referencia** | `TD-545`, `TD-546`; `test_lactate_production_clearance.py`, `test_lactate_in_the_reviewed_set.py`. |

**En una frase:** el núcleo sabe aclarar lactato y casi nunca lo produce; la sala lo produce y no lo aclara nunca —y
la transfusión, que es lo que debería aclararlo, lo que hace es congelarlo.


---

## Qué parte del lactato de llegada es reversible

**Quién decide.** Clínica.

**Qué se decide.** El valor de `arrival_lactate_excess` para los dos casos de hemorragia digestiva: qué parte del
lactato con el que llega el paciente (4,40 en el varón de 57 años, 3,40 en la mujer de 72) corresponde a un déficit
de entrega **en curso**, que la reanimación revierte, y qué parte refleja lo ya ocurrido y no vuelve dentro del
encuentro.

**Por qué hace falta decidirlo.** Hoy los dos casos declaran **0,0**, es decir «nada es reversible». Medido
(`TD-548`): con esa declaración, **un paciente completamente reanimado conserva su lactato de llegada durante las
cuatro horas** y el número sólo puede subir. El mecanismo del núcleo es correcto y no necesita regla nueva: lo que
falta es esta declaración.

**Qué está medido, y qué no.** La región en la que las dos conductas son correctas a la vez —sin tratar sube,
transfundido baja— es **`[0,4 ; 1,6]`**, idéntica en los dos casos pese a sus cifras de llegada distintas. Por
debajo (0,0) el lactato de un paciente reanimado no baja nunca; por encima (≥ 2,0) **baja aunque no se trate**.
Dentro de la región **no hay ningún punto elegido, calibrado ni aprobado**: `LOW` 0,4, `CENTER_REFERENCE` 1,0 y
`HIGH` 1,6 son testigos de prueba, estado `CANDIDATE_MEASURED_NOT_CHOSEN_PENDING_FACULTY_DECISION`.

**Qué no se pide.** No se pide una magnitud aislada: se pide leer las trayectorias de concentración de los tres
testigos, con y sin tratamiento, y decir cuál es clínicamente reconocible. Tampoco se pide decidir el aclaramiento
del motor heredado, que es un defecto aparte (`TD-546`).

**Consecuencia de no decidir.** El lactato queda como está: visible, inmóvil tras la transfusión en la sala y
monótonamente creciente en el núcleo, de modo que **no aporta información a la reevaluación**.

**Evidencia.** `TD-548`, `test_lactate_candidate_analysis.py`, `test_lactate_candidate.py` (30 pruebas, sección G).

**Añadido el 2026-12-29 por el punto 7 del mandato** (`docs/PHASE9_LACTATE_AND_PACO2.md`; `test_phase9_observables.py`,
58 pruebas). **No cambia lo que se decide: cambia qué hay que decir al decidirlo.**

- **La región `[0,4 ; 1,6]` es la de 240 minutos, no la del encuentro.** Medido por bisección sobre el propio
  núcleo, la ventana en la que sin tratar sube y transfundido baja es `(0,0005 ; 1,7668)` a 240 minutos —lo que
  **confirma** la región publicada y su frontera «entre 1,6 y 2,0»—, `(0,0022 ; 0,3490)` al horizonte del encuentro
  (120 min) y `(0,0038 ; 0,0716)` a los 60. **Los tres testigos publicados quedan fuera de las dos ventanas cortas**:
  con `LOW`, `CENTER_REFERENCE` o `HIGH`, un paciente con hemorragia no controlada **y sin tratamiento** muestra un
  lactato que **baja** durante el encuentro, con el mínimo en el minuto 63, 86 y 100 respectivamente y la vuelta a su
  cifra de llegada en el 128, 189 y 231. Elegir un punto sin decir el horizonte elegiría una conducta distinta de la
  que el residente vería.
- **La frontera del encuentro es idéntica en los dos pacientes** (0,349040 en ambos, con llegadas de 4,40 y 3,40):
  la pone el mecanismo común, igual que la de 240 minutos.
- **Los casos que no pueden bajar no son dos, son ocho de quince.** Medido sobre los quince casos de los seis
  adaptadores registrados, las **seis** de síndrome coronario agudo declaran hoy también `arrival_lactate_excess =
  0,0`, de modo que la decisión no es de una familia: es de dos. Ver `TD-700`, que mide cómo pasó.
- **Con la declaración de hoy el lactato no baja nunca**, y eso ya no es una extrapolación: en 240 minutos, en los
  **cuatro** brazos —sin tratamiento, sangre al minuto 10, hemostasia al 20, y las dos juntas— y en los dos
  pacientes, **no queda por debajo de su valor de llegada en ningún minuto**. El único descenso es del minuto 69 de
  los brazos transfundidos y es de milésimas (4,401 contra 4,400 a las cuatro horas).
- **Controlar la fuente sola no lo revierte**: la hemostasia frena la subida (4,798 contra 6,136 a las cuatro horas)
  y no la invierte. Y una vez dada la sangre, la hemostasia no añade nada al lactato: los dos brazos dan la misma
  serie punto por punto.

---

## Si las magnitudes de anafilaxia, hipoglucemia y neumonía se mueven al núcleo común

**Quién decide.** Clínica y arquitectura.

**Qué se decide.** Si los parámetros de esas tres familias —hoy en `phase5_families/`, en las magnitudes aprobadas de
la sala y en documentos— pasan a vivir dentro de `clinical_core/`, que es lo único que las llevaría de **registradas**
a **certificadas**.

**Por qué hace falta decidirlo.** Desde el 2026-12-28 las tres están registradas (`TD-549`), con la autoridad de
ejecución apagada, y `adapter_for` las encuentra. Pero no pueden entrar donde están las seis, y la razón está medida,
no supuesta: al ponerlas ahí la suite dio **92 fallas y 20 errores**, todas por una sola causa —sus tipos de
contribuyente están registrados en la capa de la Fase 5 y no en la del núcleo, así que
`clinical_core.integration.from_spec` no puede reconstruirlas y una corrida suya no se repite desde su
especificación—. La misma frontera se ve en la procedencia: las instantáneas de los seis citan valores dentro de
`clinical_core/`; las de estas tres, no.

**Qué no se pide.** No se pide elegir ninguna magnitud. Se pide decidir **dónde vive** la fisiología de estas tres
familias, sabiendo que mover un parámetro al núcleo lo mete bajo el digesto certificado y exige una enmienda, y que
dejarlo fuera las mantiene como adaptadores registrados que ninguna medición sellada cubre.

**Consecuencia de no decidir.** Las tres quedan como están: registradas, apagadas, fuera de la matriz de mecanismos y
fuera de toda certificación. No es un bloqueo: es un techo.

**Evidencia.** `TD-549`, `test_family_registration.py` (16 pruebas), `runtime_shadow_families.ADAPTERS` frente a
`runtime_shadow_families.REGISTERED_ADAPTERS`.

---

## El criterio de orden de la cola de familias

**Quién decide.** Clínica.

**Qué se decide.** Si la cola de familias debe seguir ordenándose por «cuántas vías comunes mueven sus propias
órdenes», que es una medida de **consolidación** y no de **oportunidad**.

**Por qué hace falta decidirlo.** Medido tras el registro de los tres adaptadores (`TD-549`): `acs` **encabeza** la
cola con seis vías comunes y **ninguna** de sus tres acciones definitivas llega a un contribuyente del núcleo; lo
mismo `pulmonary_edema`, con 3 de 3. La familia más consolidada, `gi_bleed`, es la que menos huecos tiene (1 de 3).
Es decir: la cola premia a quien ya migró. `bradycardia`, la única con mecanismo propio nuevo según `TD-537` y con
**6 de 6** acciones sin contribuyente, sigue fuera por no tener adaptador.

**Qué ya no depende de esta decisión.** La lectura de huecos (`missing_mechanisms`) recorre las **doce** familias con
independencia de si pueden entrar en la cola, así que tener adaptador ya **no oculta** qué mecanismo falta y no
tenerlo ya no lo borra. Lo que queda por decidir es sólo el **orden**.

**Evidencia.** `TD-543`, `TD-549`, `test_family_queue_scope.py` sección 6, anexos A y B de
`docs/PHASE4_FAMILY_PRIORITIES.md`.

---

## Qué canales de consciencia reciben escritor propio

**Quién decide.** Clínica.

**Qué se decide.** Cuáles de las tres fuentes que hoy no tienen canal adecuado lo reciben, y en qué orden:
**contenido de oxígeno** (hoy indistinguible del flujo, porque la entrega es su producto), **disponibilidad de
sustrato** (hoy sin ningún canal) y **depresión farmacológica** (hoy en `N`, que es estático). La **lesión
estructural** no entra en esta decisión: `N` es exactamente su canal y su estatismo es correcto ahí.

**Por qué hace falta decidirlo.** Medido en `TD-551` sobre las diez corridas migradas: el opioide lleva su alteración
en `N = 0,500` con `F = 0,000`, y su nivel de consciencia **no baja en ningún minuto** —la causa que una intervención
deshace más rápido es la única que el encuentro no puede deshacer—; el edema pulmonar, cuyo insulto es la
oxigenación, tiene `F = 0,000` y nivel 0; y ningún campo del núcleo lleva glucosa.

**Qué no se pide.** No se pide elegir ninguna magnitud ni ningún tiempo de relajación. Se pide decidir **cuántos
canales hay**, porque de eso depende si una intervención puede revertir lo que causó y si una sola causa mueve dos
lecturas. `systemic_burden_after` y `collapse_burden_after` leen hoy **la misma** `delivery_failure`: meter el
contenido por `F` contaría dos veces.

**Consecuencia de no decidir.** La consciencia sigue siendo flujo o nada: las familias de contenido no la mueven y la
depresión farmacológica no revierte.

**Evidencia.** `TD-551`, `test_consciousness_channels.py` (22 pruebas).

---

## La regla del colapso: si el mínimo sigue, y qué pasa con la entrega aislada

**Quién decide.** Clínica.

**Qué se decide.** Si la conjunción del colapso sigue siendo el **mínimo** de los dos fallos, y qué debe ocurrir
cuando la entrega falla por completo sin que la perfusión falle.

**Por qué hace falta decidirlo.** Medido en `TD-551`: con el mínimo, lo que topa la señal es siempre el componente
menor, y en las diez corridas ese componente es **siempre la perfusión** —la entrega no manda **ni un minuto**—. La
entrega llega a **fallo completo (1,000)** en cuatro corridas y en dos de ellas la conjunción se queda en **0,000**:
el ACS de tronco izquierdo y una embolia pulmonar, que son justamente los cuadros donde una entrega colapsada sí
importa. El máximo daría 1,000 en esos dos casos, pero llamaría colapso a un fallo de entrega aislado.

**Qué no se pide.** No se pide sustituir la regla. El mínimo sigue siendo el vigente y las cuatro alternativas están
medidas una al lado de otra, sin elegir, precisamente porque una trayectoria más convincente no es razón para cambiar
una regla.

**Decisión adjunta: la transición extrema que falta.** La frontera del minuto 349 **es** esta misma regla: el gasto
efectivo llega a cero con pulso presente y, sin transición terminal declarada, el núcleo **se detiene** en vez de
mostrar un pulso y una presión sin gasto. Declarar esa transición —qué debe verse cuando el gasto se anula— es parte
de esta decisión.

**Evidencia.** `TD-551`, `TD-521`, `TD-540`, `TD-541`.

---

## La conducción y el potasio como mecanismos comunes candidatos

**Quién decide.** Clínica y arquitectura (abre una enmienda del núcleo).

**Qué se decide.** Si la **conducción** y el **potasio como canal** entran al núcleo común como mecanismos
candidatos. Son las dos piezas que la línea de bradicardia necesita y que hoy no existen.

**Por qué hace falta decidirlo.** Medido en `TD-552`: la conducción no aparece **ni una vez** en `clinical_core/`, y
el potasio se transporta a tres sitios sin que ningún mecanismo lo lea —declarado de **2,0 a 9,0 mmol/L**, la
trayectoria es **idéntica**—. El vocabulario de ritmo ya incluye `complete_av_block` y `paced`, pero el código del
ritmo no cambia en ninguna de las diez corridas migradas. La reserva cronotrópica, que el cuadro bajo betabloqueo
necesitaría, **ya existe** desde la Enmienda 4 y está declarada en ningún caso.

**Qué no se pide.** No se pide ninguna magnitud, ningún umbral de potasio y ninguna familia declarada. Se pide
decidir si estas dos capacidades son **comunes** —como el mandato indica, «si una familia necesita una capacidad
ausente, incorpórala como mecanismo común candidato»— o si la bradicardia espera.

**Consecuencia de no decidir.** La bradicardia no puede abrirse sin construirle un motor propio, que es
exactamente lo que el mandato prohíbe.

**Evidencia.** `TD-552`, `test_bradycardia_line.py` (16 pruebas), `TD-537`, `TD-549`.

## Si un comportamiento puede quedar observado sólo por las órdenes (`TD-250`, medido de nuevo el 2026-12-28)

**Qué se decide.** Si la lectura curricular puede marcar `OBSERVED` un comportamiento cuya **única** evidencia son
`priority` y `action.orders`, sin que el residente haya expresado nada, o si hace falta la regla conjuntiva que
`TD-250` midió el 2026-12-22 y dejó explícitamente **sin adoptar**.

**Por qué vuelve.** Se midió otra vez, y esta vez sobre un caso que no deja lugar a dudas: en el encuentro histórico
del conjunto de casos candidatos, uno que **no registró razonamiento ninguno**, `R2-04·b3` se lee `OBSERVED`. Los
otros dos comportamientos de la misma competencia quedan `INSUFFICIENT_INFORMATION`, y la diferencia es exactamente
qué campo lee cada uno: `R2-04·b1` lee `expected_by_resident`, `R2-04·b2` lee las casillas de razonamiento, y
`R2-04·b3` lee `priority` y `action.orders`, que un encuentro produce aunque el residente calle.

**Lo que esta sesión hizo y no hizo.** `test_k6c` deja el defecto **medido y visible**, y las cifras publicadas se
repuntaron de 14 · 1 · 3 · 3 a 15 · 1 · 3 · 2 **con la razón escrita en el documento y en el Decision File**. No se
adoptó la regla conjuntiva: adoptarla sería elegir en silencio entre dos fuentes.

**Lo que cambia según la respuesta.** Si la regla se adopta, el conteo de `OBSERVED` baja en todo el repositorio y
varias guardas de cifras se repuntan; si no, hay que decir en el producto que `OBSERVED` por órdenes significa «hizo
algo compatible», no «razonó».

**Quién decide.** Docente (metodología de observación). **Estado:** abierta.

## La contradicción entre los dos clasificadores de hueco (`TD-531`, viva en código el 2026-12-28)

**Qué se decide.** Cuál de las dos clasificaciones de los dos comportamientos de `R1-06` es la correcta:

| fuente | dice | consecuencia |
|---|---|---|
| `curricular_gap_kind` | **hueco de vocabulario**: el registro **sí** tiene campo —sus frases casan con `reassessment.resident`— | bastaría devolver las dos entradas de léxico que `TD-497` retiró |
| `curricular_behaviors.DECLARED_GAPS` | **`GAP_REFLECTION`**: ligarlos a esa reevaluación sería la lectura gruesa que esa capa existe para reemplazar | hay que dejarlos sin vincular, o darles una pregunta propia |

**Por qué importa.** Las dos no pueden ser ciertas a la vez, y hoy conviven en el árbol. `test_a4` fija las dos
lecturas, de modo que cambiar una sin la otra pone la prueba roja: la contradicción queda **señalada** y no resuelta
por decreto, como manda `CLAUDE.md`.

**Lo que esta sesión hizo.** `R1-06·b2` recibió **una** vinculación de reflexión, específica y defendible
(`priority_trigger`), que **no cambia su estado** y se cuenta aparte; `R1-06·b1` no recibió ninguna, con la razón
escrita: **ninguna** de las cuatro preguntas de la revisión pregunta lo que describe.

**Quién decide.** Docente (currículo). **Estado:** abierta.

## Si las dos casillas de encuadre se ofrecen de verdad en el encuentro (2026-12-28)

**Qué se decide.** Si `framing_capture` deja de estar apagada por omisión, y con qué texto aprobado.

**Lo que ya está construido y medido.** Dos casillas, cada una ofrecida **sólo** donde el encuentro entregó de verdad
el elemento (impresión de entrega: **6 de 31** casos del banco; contexto de un caso reciente: ninguno del banco, sólo
un encuentro generado), que preguntan por **la conducta del residente** y no por el material que recibió. Con la
compuerta cerrada no se ofrece ni se escribe nada; no sobrescriben; y el texto del material nunca aparece bajo la
conducta. `app.py` no importa el paquete.

**Lo que falta y no lo da una máquina.** El texto en español aprobado por docentes, y la decisión de que dos casillas
más en el encuentro no son un cuestionario paralelo.

**Quién decide.** Docente (experiencia del residente y metodología). **Estado:** abierta.

## El residual torácico de 0,55 y el hemotórax que arresta igual (2026-12-28, `TD-558`)

**Qué se decide.** Si es clínicamente correcto que, dentro de la hora modelada, un hemotórax masivo **arreste con
cualquier manejo** —sin tratar en el minuto 25, con el tórax drenado al minuto 5 en el 41, y con drenaje más dos
unidades de sangre en el 57—, o si el residual de 0,55 que el motor heredado declara para el tórax necesita revisión.

**De dónde sale.** De los números que el propio motor y el propio caso declaran: el déficit de llegada 0,16, la pérdida
torácica de 70 mL/min, el residual 0,55 tras el control («un drenaje vacía el tórax; no cierra el vaso») y la fracción
de arresto 0,50. No hay ninguna magnitud nueva.

**Los dos lados.** A favor de dejarlo: el caso dice por escrito que este paciente termina en un quirófano, y su nota
docente pide exactamente que el residente vea que el drenaje no bastó. En contra: una familia en la que **ningún
manejo del encuentro evita el arresto** enseña que no hay nada que hacer, que no es el punto.

**Lo que esta sesión hizo.** `test_d2` lo deja medido y nombra el número que lo produce. No se tocó.

**Quién decide.** Docente (clínica). **Estado:** abierta.

## El desenlace del control de la fuente del cólico renal infectado (2026-12-28, `TD-558`)

**Qué se decide.** Si la pielonefritis obstructiva recibe un **desenlace** del control de la fuente —hoy el motor
registra la interconsulta y **nunca su resultado**, según su propio comentario— y, por separado, si el retraso de 60
minutos del antibiótico es correcto frente a un encuentro que dura 60 minutos.

**Lo medido.** En la hora del encuentro el antibiótico **no hace nada**, ni dándolo en el minuto 0: el umbral de inicio
es `elapsed_abx < 60`. Y aun en su máximo —la exposición está topada en 1— su efecto es 0,0022 contra un empeoramiento
de 0,0032, así que **frena el curso y no lo da vuelta**. Es la misma forma que `TD-352` en el edema pulmonar: el
tratamiento no es observable dentro del encuentro.

**Por qué no se construyó nada.** Lo que falta no es fisiología —la vía febril/distributiva ya está migrada al núcleo—
sino una **decisión clínica** sobre qué pasa cuando se descomprime la vía urinaria. Construirlo sin esa decisión sería
inventarla.

**Quién decide.** Docente (clínica). **Estado:** abierta.

## Si el lector del déficit de volumen declarado se enciende (2026-12-28, `TD-558`)

**Qué se decide.** Si `phase6_mechanisms/haemorrhage.py` deja de estar apagado, y con qué valor de `ML_EQ_PER_ML_LOST`
—hoy 1,0, **provisional y no elegido**, con la sensibilidad medida en 0,7, 1,0 y 1,3 y sin cambio de signo en ninguna
respuesta clínica—.

**Lo que arrastra.** El núcleo tiene la casilla del déficit de llegada desde `P2F-1` y **nadie la lee**. Trauma es hoy
la única familia cuyos casos la declaran con número. Si el lector se enciende, queda abierta la pregunta de si la
hemorragia digestiva —que `TD-176` midió sin severidad de llegada declarada— recibe también la suya, o se queda sin
ella por decisión.

**Quién decide.** Docente (metodología) y arquitectura. **Estado:** abierta.

---

## Transferencia efectiva del relleno capilar (2026-12-29)

Tres decisiones del punto 7 del mandato del 2026-12-29, con los seis campos. Evidencia:
`docs/PHASE8_OBSERVABLE_TRANSFER.md`, rama `phase-8-observable-transfer`. **Ninguna transferencia ocurrió**:
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, `may_write` devuelve `False` y no se tocó ninguna concesión ni
instantánea.

### TR-1 · ¿Se abre una sucesión declarada del cierre de la Fase 2 para enrutar los cinco lectores ejecutados, o se renuncia a enrutarlos?

1. **Problema.** Los cinco sitios de lectura del relleno que un encuentro real ejecuta están en `family_engine.py` y
   `cognitive_generator.py`, ambos fuentes de `INPUT_PATH_SOURCES`: enrutarlos mueve los digestos del cierre.
2. **Alternativas.** (a) Una sucesión declarada, como las dos que ya tuvo el lector de órdenes. (b) Renunciar y
   dejarlos declarados como bloqueadores, como hizo la presión con sus tres.
3. **Recomendada: (b).** No por economía: porque el **beneficio medido es cero** para que el valor llegue a la
   pantalla. Por la ruta de escritura esos lectores reciben el número sin que haya que editar nada. Abrir una
   sucesión para un beneficio que la medición dice nulo no se justifica.
4. **Efecto.** Ninguno sobre el paciente ni sobre lo que el residente ve: hoy el texto visible es idéntico carácter
   por carácter con la vista encendida y apagada.
5. **Sin resolverla.** Todo el resto del itinerario sigue siendo posible; la plomería y la medición ya están.
6. **Requisito.** Si se elige (a), la sucesión debe declararse antes de cualquier concesión, con el cierre
   reconstruible byte a byte.

### TR-2 · ¿La compuerta de recuperación del estado mental se mueve cuando el relleno pasa al núcleo, o se aísla?

1. **Problema.** `family_engine::_perfusion_is_recovered` compara `observable["crt"]` contra
   `MENTAL_RECOVERY["crt_s"]` y alimenta el contador que sube **el estado mental** un peldaño. El estado mental no
   es el dominio de la perfusión, y el relleno del núcleo corre hasta **0,56 s** del heredado y cruza los cortes.
2. **Alternativas.** (a) Dejar que la compuerta siga al valor nuevo. (b) Aislarla antes de cualquier concesión.
   (c) Conceder sin decir nada de ella.
3. **Recomendada: (b).** Transferir un observable no debería mover otro de contrabando, y la consciencia ya tiene su
   propia limitación abierta (`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`). Como mínimo, que la concesión diga
   explícitamente qué hace con esta compuerta; (c) no es aceptable.
4. **Efecto.** Directo sobre el paciente: el estado mental visible podría subir un peldaño por un número que nadie
   aprobó para ese fin.
5. **Sin resolverla.** Se puede medir y revisar todo lo demás; lo que no se puede es conceder.
6. **Requisito.** Resolverla **antes** de cualquier concesión que nombre el relleno.

### TR-3 · ¿Se concede el relleno capilar como dominio de autoridad de desarrollo en hemorragia digestiva?

1. **Problema.** El relleno es el mejor candidato medido —iguala a la presión en las dos mitades del criterio: 15/15
   de arribo exacto, salto 0,00 y movimiento por el mecanismo de la propia enfermedad en tres familias— pero el paso
   6 no se cumple (`TD-649`).
2. **Alternativas.** (a) Conceder ahora. (b) Certificar el linaje → decidir D5 por lotes → revisión docente de
   trayectorias con el relleno al mando → concesión.
3. **Recomendada: (b), es decir, todavía no.** Conceder antes sería exactamente «forzar resultados para aumentar los
   porcentajes de integración», que el mandato prohíbe. Y hay **cero** trayectorias revisadas con este observable
   como fuente.
4. **Efecto.** La escritura no mueve un campo sino **tres** —el número y sus dos etiquetas derivadas— y una
   diferencia de centésimas junto a un corte duro cambia la palabra que el residente lee.
5. **Sin resolverla.** El resto del itinerario y las demás familias siguen abiertos.
6. **Requisito.** Las cuatro condiciones docentes de `TD-649`, más la certificación técnica del linaje, que no es una
   decisión sino una certificación sobre candidato inmutable.

**Quién decide.** Docente (TR-2, TR-3) y arquitectura (TR-1). **Estado:** las tres abiertas.

---

## La concesión del relleno capilar: lo que el ciclo del 2026-12-29 midió sobre TR-1, TR-2 y TR-3

Evidencia: `docs/PHASE9_PERFUSION_GRANT.md`, rama `phase-9-perfusion-grant`. **Ninguna activación ocurrió**: la
concesión `GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V1` está emitida con estado `PREPARED_NOT_ACTIVE`, `permits()`
devuelve `False` por tres vías independientes, `may_write()` sigue devolviendo `False` y
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

### Reconciliación de las tres filas anteriores

| fila | qué dice ahora la medición |
|---|---|
| **TR-1** | **Su premisa era parcialmente falsa y se corrige con el número.** Decía que «por la ruta de escritura esos lectores reciben el número sin que haya que editar nada». Medido llamando a cada uno tal como está: **reciben 4 de 6** (`clinical_update`, `current_findings`, `examination_finding` y —justamente— `_perfusion_is_recovered`); **no reciben 2**: `_surface` **sobreescribe** el valor al minuto siguiente y `generate_cognitive_encounter` **no lee** el campo vivo de ningún encuentro en curso. La recomendación (b) **se sostiene para tres** y queda **improcedente para tres**, cada uno por su razón: ver TR-5. |
| **TR-2** | **Construida y medida, no resuelta.** La alternativa (b) —aislar— está implementada como `GATE_NEUTRALITY_RESTORATION` y verificada sobre los 27 minutos en que la compuerta cambiaría de veredicto. El acoplamiento está cuantificado: **1 de 8 brazos**, **27 de 60 minutos**, mayor diferencia del contador **46 minutos**, y en ese brazo la recuperación que el motor fija en el minuto 94 **nunca ocurriría**. Lo que queda es la pregunta clínica, no la plomería: ver TR-4. |
| **TR-3** | **Sin cambio de recomendación: todavía no.** Lo que cambia es que ahora la lista de lo que falta es exacta y está separada: **cuatro certificaciones técnicas** y **cuatro aprobaciones docentes** (`docs/PHASE9_PERFUSION_GRANT.md` §5). Y hay una razón estructural nueva: la compuerta de autoridad exige hoy el dominio de presión exacto, así que esta concesión **no se puede activar por configuración** por completa que esté. |

### TR-4 · ¿Es la neutralidad de la compuerta del estado mental lo clínicamente correcto?

1. **Problema.** El aislamiento está construido: la escritura del relleno deja el estado de la compuerta donde la
   trayectoria heredada lo habría dejado, y sólo puede restaurar, nunca elegir. Pero **que la neutralidad sea lo
   clínicamente correcto no está decidido**. Medido: en el brazo de dos unidades del paciente de 57 años el relleno
   del núcleo cruza los 3,5 s (3,5046 en el minuto 84) mientras el heredado se queda en 3,1, de modo que el motor
   heredado declara la perfusión recuperada y el núcleo no. **[MEDIDO]**
2. **Alternativas.** (a) Neutralidad: la compuerta sigue leyendo la trayectoria heredada, construido y probado.
   (b) Dejar que el relleno común mueva la compuerta, con una concesión que **sí** nombre la consciencia.
   (c) Mover la compuerta a la relación del propio núcleo (presión → flujo → entrega → carga), que ya existe y no lee
   el relleno.
3. **Recomendada: (a) por ahora, con (c) como destino.** (a) es lo único que no concede autoridad implícita hoy.
   (c) es donde la fisiología pone la relación, y resolvería el problema en el origen en vez de restaurarlo al final;
   pero exige una concesión de consciencia que no existe y la limitación
   `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta. (b) **no** sin una concesión que nombre la consciencia.
4. **Efecto.** Sobre el paciente: en estos dos casos **ninguno visible**, porque los dos llegan «Alert» y
   `_mental_after_recovery` devuelve el estado sin tocar. **Eso es una propiedad del caso, no del mecanismo**, y por
   eso no cuenta como garantía: un caso de la misma familia que llegara por debajo de «Alert» haría visible el
   peldaño.
5. **Sin resolverla.** Todo lo demás: la concesión está emitida, el cableado está construido y medido, y la
   restauración impide hoy cualquier movimiento de la compuerta.
6. **Requisito.** Resolverla **antes** de activar la concesión. No hay ancla publicada para el umbral de 3,5 s del
   motor heredado, de modo que (b) sería una decisión de modelado tuya.

### TR-5 · ¿A qué lectores sellados se renuncia a enrutar, ahora que se sabe cuáles reciben el valor?

1. **Problema.** El mandato aprueba renunciar «cuando se demuestre que reciben correctamente el valor común». Está
   demostrado, y el resultado se parte en dos: **tres reciben** el valor por la ruta de escritura
   (`clinical_update`, `current_findings`, `examination_finding`) y **tres no admiten la renuncia**, cada uno por una
   razón distinta. **[MEDIDO]**
2. **Alternativas.** (a) Renunciar a los tres que reciben y tratar los otros tres por su propia vía.
   (b) Renunciar a los seis, que para `_perfusion_is_recovered` significaría conceder la consciencia de contrabando.
   (c) Abrir una sucesión declarada del cierre de la Fase 2 para los seis.
3. **Recomendada: (a).** Para los tres que reciben, enrutarlos sería una sucesión del lector sin beneficio medido.
   Los otros tres no son casos de renuncia: `_perfusion_is_recovered` es de **otro dominio** y lo que necesita es el
   aislamiento de TR-4; `_surface` **no lee** el campo vivo y lo que necesita es una **re-aserción** por minuto
   comprometido, que es certificación técnica y no decisión; `generate_cognitive_encounter` corre **al generar** el
   caso y no lee ningún campo vivo, de modo que decir «recibe bien el valor» sería falso.
4. **Efecto.** Ninguno sobre lo que el residente ve: nada se enruta ni se edita, y los seis módulos están byte a byte
   como estaban.
5. **Sin resolverla.** Todo: la medición está hecha y ningún módulo sellado se tocó.
6. **Requisito.** Si se elige (c), la sucesión debe declararse antes de cualquier activación, con el cierre de la
   Fase 2 reconstruible byte a byte.

**Quién decide.** Docente (TR-4, TR-5, y las cuatro aprobaciones docentes del §5 de
`docs/PHASE9_PERFUSION_GRANT.md`). Las cuatro certificaciones técnicas del mismo §5 **no son decisiones**.
**Estado:** TR-4 y TR-5 abiertas; TR-1 reconciliada y repartida en TR-5; TR-2 construida y pendiente en TR-4; TR-3
sin cambio.
## El balance intravascular efectivo (2026-12-29, `docs/PHASE9_INTRAVASCULAR_BALANCE.md`)

Las tres salen de medir las ocho cantidades del punto 4 del mandato del 2026-12-29 sobre los dos pacientes de
hemorragia digestiva. **Van agrupadas y con su consecuencia clínica**, y **ninguna pide una magnitud aislada**: el
paquete `GI_INTRAVASCULAR_BALANCE_TRAJECTORIES_V1` lleva las diez trayectorias enteras que cada una afecta.
**Ninguna persona docente ha revisado ninguna de las diez.**

### C-D12 · Los glóbulos no tienen ninguna pérdida de retención y el cristaloide sí

| Campo | |
|---|---|
| **Problema** | `fluids.Crystalloid` declara `effective_ml_per_ml` 0,125, `transient_share` 0,6 y `leak_tau_min` 30, de modo que de un litro quedan **50,0 mL asintóticos — el 5 %**; `fluids.PackedRedCells` declara volumen y concentración por unidad y **ningún parámetro de retención**, así que **cada mililitro transfundido se retiene por construcción**. La asimetría es de **20 a 1 por mililitro**. **[MEDIDO]** sobre los dos casos y los cinco brazos, idéntico al mililitro en los dos. |
| **Alternativas** | (a) declararla como limitación vigente, que es lo que esta etapa hace; (b) dar a los glóbulos un modelo de retención propio; (c) revisar las tres magnitudes del cristaloide. |
| **Recomendada** | **(a)** hasta que haya revisión docente de Q3 del paquete. **(b)** y **(c)** son **elegir magnitudes**, que el mandato deja como candidatas, y las dos cambiarían a la vez el significado de las diez trayectorias. **[DECISIÓN DE MODELADO]**: la retención real de los glóbulos no es del 100 %, pero el núcleo hereda estas magnitudes del motor de familias por el adaptador certificado y no hay cifra aprobada. |
| **Efecto** | Es la razón por la que **un litro de salino sólo aplaza 33 minutos** el momento en que el varón de 57 años deja de tener gasto (minuto 192 sin tratar, 225 con el litro) y **no cambia nada** al horizonte. Afecta a las 4 trayectorias de Q3 y al contraste de las 6 restantes. |
| **Sin resolverla** | Todo el desarrollo actual: las magnitudes ya están en el adaptador certificado y nada nuevo depende de la decisión. |
| **Requisito** | Revisión docente de Q3. Tocar (b) o (c) exige además reabrir la calibración de presión de GI, hoy cerrada para desarrollo. |

### C-D13 · Qué término mover para que una transfusión no mejore al paciente

| Campo | |
|---|---|
| **Problema** | El principio aprobado exige que un paciente transfundido pueda seguir deteriorándose. **Pasa hoy y sin ninguna magnitud nueva**: el punto de equilibrio es `dosis × volumen por unidad ÷ tasa`, y con una unidad a la tasa publicada el paciente vuelve **exactamente** a su llegada al minuto 120 y está **peor** que su llegada al 240 (neto −150,86 mL, rama de balance `DETERIORATED`). Pero la dosis canónica de la etapa 3B son **dos** unidades y el horizonte publicado son **120 minutos**, o sea **la mitad del punto de equilibrio**: por eso el paciente publicado siempre mejora. **[MEDIDO]**, los dos pacientes coinciden al mililitro. |
| **Alternativas** | (a) dejar la relación como está y enseñar el deterioro **alargando el reloj**, que es lo que el brazo medido hace; (b) subir la tasa de sangrado; (c) bajar el volumen efectivo por unidad; (d) acoplar la pérdida a la presión (es `C-D7`). |
| **Recomendada** | **(a)**. Es la única que **no elige ninguna cifra** y la única que no reabre `C-D7` ni la calibración de presión. **[PUBLICADO]** una unidad de concentrado repone del orden de 300 mL y la hemorragia digestiva alta grave sangra mucho más rápido que 2,5 mL/min, así que la relación es la correcta y lo que está mal escalado es la **tasa**, que `C-D7` ya deja abierta a propósito. |
| **Efecto** | Afecta a las **10** trayectorias. Si se resuelve por (a), cambia qué horizonte se enseña, no la fisiología. Si se resuelve por (b) o (c), cambia el significado de todas las trayectorias publicadas de GI a la vez. |
| **Sin resolverla** | Todo, menos decidir qué horizonte muestra el paquete docente. |
| **Requisito** | Revisión docente de Q1 y Q2. (b) depende de `C-D7` y de la escala conjunta tasa × presión. |

### C-D14 · A la diferencia fisiológica deliberada le falta una clase

| Campo | |
|---|---|
| **Problema** | El punto 5 del mandato distingue cuatro cosas, y la garantía de divergencia del repositorio sólo sabe decir tres. Medido sobre el libro del volumen retenido en **2 345 minutos** y diez trayectorias: donde el neto no baja de la llegada los dos motores coinciden con una brecha de **9,4 × 10⁻¹³ mL-eq** (equivalencia técnica), y donde baja la brecha llega a **169,8 mL-eq** que, **restado el relleno transcapilar, deja un residual de 2,2 × 10⁻¹¹**: **toda** la divergencia es un mecanismo que el núcleo tiene y el motor heredado no tiene. Y aun así `V_ml_eq` recibe `PARTIALLY_EXPLAINED_DIVERGENCE` y **bloquea** la preparación de la integración, igual que `spo2`, que `C-D3` mantiene **deliberadamente** inmóvil. **[MEDIDO]**: la firma de `runtime_shadow._classify` es `(variable, core_value, family)` y sus únicas llamadas son `_disabled`, `golden_explained`, `golden_partial` y `golden_scenarios` — **no hay parámetro por donde una decisión docente pueda entrar**, y el único fundamento que concede la clase no bloqueante es un *golden* sellado anterior a toda revisión humana. |
| **Alternativas** | (a) dejar que `V_ml_eq` y `spo2` sigan bloqueando y declararlo; (b) adoptar el lector **sucesor** ya preparado (`intravascular/divergence.py`), que añade `DELIBERATE_PHYSIOLOGICAL_DIFFERENCE` con cuatro condiciones y una quinta mordida de medición, **sin tocar la garantía histórica**; (c) editar el *golden* o el clasificador. |
| **Recomendada** | **(b)**, y declarar en su registro **exactamente dos** entradas: `V_ml_eq` con el relleno como fundamento y `spo2` con `C-D3`. El registro del sucesor está **vacío** a propósito, porque declarar una diferencia es una decisión docente; con el registro vacío devuelve en las **15** variables del censo exactamente lo mismo que el histórico. **(c)** está descartada: el *golden* es un artefacto sellado del cierre de la Fase 2. |
| **Efecto** | Hoy ninguno ejecutable: nada consume el sucesor. Resuelto por (b), desbloquea la preparación de la integración de la cantidad central del punto 4 **sin** cambiar ninguna clase histórica ni ningún valor. |
| **Sin resolverla** | Todo el desarrollo en sombra. Lo que queda bloqueado es declarar **lista** la preparación de la integración del volumen retenido, que es el paso siguiente del punto 4. |
| **Requisito** | Una decisión docente por diferencia declarada, con su dirección comprometida de antemano, su fundamento y la referencia de una revisión de trayectoria que la lleve. Las cuatro condiciones muerden solas, probado una a una. |
## Las cinco decisiones que abre la secuencia de los nueve dominios de GI (2026-12-29)

**Fuente:** `docs/PHASE9_GI_DOMAIN_SEQUENCE.md`; deudas `TD-670` a `TD-675`. Las cinco salen de medir los nueve
dominios del punto 6 del mandato del 2026-12-29 contra los ocho pasos del itinerario, y van **agrupadas** en el
paquete docente único de ese documento con las trayectorias que cada una necesita. **Ninguna persona docente ha
revisado ninguna de esas trayectorias**, y el paquete **no está cableado a ninguna pantalla**.

### `GI-D1` — la caída de la hemoglobina en las dos primeras horas

1. **Problema.** Los dos motores difieren en un **orden de magnitud**: sin tratar, el heredado baja la hemoglobina
   **1,0 g/dL** en dos horas y el núcleo **0,10**, idéntico en los dos pacientes. Mientras no se decida, transferir
   este dominio cambiaría la gravedad que el residente lee del laboratorio.
2. **Alternativas.** (a) Acelerar el relleno de plasma del núcleo hasta reproducir la caída de la sala. (b) Declarar
   que la caída de la sala es demasiado rápida y conservar la del núcleo. (c) Una posición intermedia dentro de la
   región que la familia ya tiene medida.
3. **Recomendada: ninguna todavía, y la razón es que la pregunta está mal planteada si se hace por separado.** La
   hemoglobina del núcleo es una **concentración**: perder sangre entera se lleva contenido y volumen en la misma
   proporción y deja la concentración donde estaba, de modo que la caída depende **enteramente** de la constante del
   relleno de plasma, que es provisional. Se recomienda decidirla **junto con `GI-D2`**, que mide la misma constante
   en el otro sentido, sobre el grupo A del paquete docente.
4. **Efecto.** Es la cifra por la que un residente decide transfundir. Una hemoglobina que baja 0,1 g/dL en dos
   horas de hemorragia activa no enseña a reconocer una hemorragia activa.
5. **Sin resolverla.** Todo lo demás: el dominio está bloqueado antes por `GI-D5` —no hay dónde escribirlo—, así que
   esta decisión no detiene ninguna transferencia que hoy sea posible.
6. **Requisito.** Un ancla clínica de g/dL por hora de hemorragia no controlada. **El repositorio no tiene ninguna**,
   y ponerla sin decisión docente sería escribir fisiología.

### `GI-D2` — la ganancia de hemoglobina por unidad de glóbulos

1. **Problema.** El núcleo sube la hemoglobina **≈ 0,94 g/dL por unidad** y el motor heredado **≈ 0,05** (0,1 g/dL
   por dos unidades, 1,3 por cuatro). Los dos no pueden ser correctos.
2. **Alternativas.** (a) El núcleo. (b) La sala. (c) Una posición intermedia.
3. **Recomendada: medir no basta y la recomendación es explícita en los dos sentidos.** La ganancia del núcleo es
   **internamente coherente** —sale de la misma ecuación de concentración que `GI-D1`— y la de la sala **no es
   lineal** en el número de unidades, lo que no tiene mecanismo declarado. Se recomienda someter las dos al grupo A
   del paquete docente **en la misma sesión que `GI-D1`**, porque una decisión sobre una fija la otra.
4. **Efecto.** Es la respuesta esperada a la intervención central de esta familia: decide si el residente aprende
   que una unidad hace algo.
5. **Sin resolverla.** Igual que `GI-D1`: el dominio ya está bloqueado antes por `GI-D5`.
6. **Requisito.** El mismo ancla clínica, que fija las dos.

### `GI-D3` — si la hemorragia digestiva declara ganancias ácido-base, o declara la limitación

1. **Problema.** El pH, la PaCO₂ y el bicarbonato **no existen** en esta familia: el motor heredado devuelve el gas
   que el caso declara, con **un solo valor distinto en 117 lecturas** de cada una de las ocho corridas, y el núcleo
   **se niega** a calcularlos (`acid_base_active = False`). Un paciente cuyo lactato sube de 4,4 a 5,3 mmol/L tiene
   un pH inmóvil en 7,33 durante dos horas.
2. **Alternativas.** (a) Declarar las ganancias ácido-base del perfil de esta familia, con lo que el pH se movería
   con el lactato. (b) Declarar la limitación: esta familia no enseña gasometría y el gas se retira de su panel de
   laboratorio. (c) Dejarlo como está, que es (b) **sin decirlo**.
3. **Recomendada: (a) o (b), y en todo caso no (c).** La opción (c) es la de hoy y es la peor de las tres, porque el
   residente recibe un gas con la apariencia de una medición y la conducta de una constante. Entre (a) y (b) la
   recomendación es **(a)**, porque la acidosis metabólica con taquipnea compensadora es parte del cuadro que esta
   familia enseña, y porque la vía ya está implementada y probada en una configuración de estudio.
4. **Efecto.** Decide si el déficit de base y la compensación respiratoria son enseñables en la familia donde más
   naturalmente aparecen.
5. **Sin resolverla.** Los otros ocho dominios. Y la **frecuencia respiratoria** —que el núcleo sí calcula y sí tiene
   dónde escribirse— podría transferirse sin esta decisión, si se acepta partir el dominio del mandato en dos.
6. **Requisito.** Declarar las ganancias es declarar magnitudes: exige la posición dentro de la región candidata y
   una revisión docente de trayectorias con el gas moviéndose, que hoy es **cero**.

### `GI-D4` — si el lactato del núcleo es demasiado lento o el de la sala demasiado rápido

1. **Problema.** A los 60 minutos el lactato del núcleo se mueve **+0,0455 mmol/L**: redondeado al decimal que el
   laboratorio muestra, **4,4 → 4,4**, y **cero** de los sesenta minutos cambian el número que el residente lee. La
   sala, en el mismo encuentro, lo lleva de 4,4 a 5,1.
2. **Alternativas.** (a) Acelerar la producción del núcleo. (b) Declarar que la del núcleo es la correcta y que un
   encuentro de 60 minutos simplemente no muestra el cambio. (c) Alargar el horizonte del encuentro.
3. **Recomendada: (b), con la consecuencia dicha.** La producción del núcleo responde al déficit de entrega y es el
   mecanismo común que las demás familias comparten; acelerarla para que se vea en una hora sería calibrar contra la
   duración del encuentro y no contra el paciente. La consecuencia que hay que aceptar es explícita: **en esta
   familia el lactato del núcleo es un valor que el residente ve inmóvil**, y a los 120 minutos sí se mueve.
4. **Efecto.** El lactato es el único marcador de perfusión tisular del panel. Uno inmóvil enseña a ignorarlo.
5. **Sin resolverla.** Todo: el dominio está bloqueado antes por `GI-D5`.
6. **Requisito.** Un ancla clínica de mmol/L por hora de hipoperfusión, que el repositorio tampoco tiene.

### `GI-D5` — dónde aterriza un valor de laboratorio del núcleo

1. **Problema.** El único mecanismo de escritura que existe escribe `state["observable"]`, y **el laboratorio no
   está ahí**: `family_engine::_diagnostic` recalcula la hemoglobina, el lactato y el gas **a pedido**, desde el
   estado oculto de la familia. **Cinco de los nueve dominios no tienen dónde escribirse** (`TD-670`), y entre ellos
   están los **dos más baratos** de enrutar de todo el censo: la hemoglobina (7 sitios) y el lactato (10).
2. **Alternativas.** (a) Un sitio de escritura para los valores de laboratorio, paralelo al de `observable`. (b)
   Llevar los valores de laboratorio a `observable`, que toca el motor sellado y exige una sucesión declarada. (c)
   Declarar los tres dominios de laboratorio **no transferibles en esta etapa** y decirlo.
3. **Recomendada: (a).** Es reversible, no toca ningún módulo sellado, no exige sucesión y resuelve los tres dominios
   a la vez. La (b) mueve los digestos del cierre de la Fase 2 por una razón que no es de seguridad. La (c) es
   honesta pero deja el techo de integración de esta familia en 8 de 17 campos, y lo deja ahí **por arquitectura**.
4. **Efecto.** Ninguno directo sobre el paciente: es arquitectura. Indirecto, condiciona a `GI-D1`, `GI-D2`, `GI-D3`
   y `GI-D4` a la vez, porque las cuatro son clínicas sobre valores que hoy no tienen destino.
5. **Sin resolverla.** El orden recomendado completo —frecuencia cardíaca, relleno capilar y consciencia— no la
   necesita: los cuatro dominios con sitio de escritura son exactamente los de ese orden más la presión.
6. **Requisito.** Es **arquitectura reversible** y por tanto, según el filtro del apartado 9, podría estar ya
   autorizada. Se registra igualmente porque fija el techo de integración de la familia y porque decide si cuatro
   decisiones clínicas valen la pena de plantearse.

**Quién decide.** Clínico/docente: `GI-D1`, `GI-D2`, `GI-D3`, `GI-D4`. Arquitectura: `GI-D5`.
**Estado:** las cinco abiertas. **Revisión docente: cero trayectorias.**

---

## Lo que el punto 7 del 2026-12-29 añade a `GI-D3` y a `GI-D4` — **sin abrir ninguna decisión nueva**

**Fuente:** `docs/PHASE9_LACTATE_AND_PACO2.md`; arnés `test_phase9_observables.py` (58 pruebas, verdes); deudas
`TD-700` a `TD-702`.

Esta entrada **no es una decisión**. Es la medición del punto 7 del mandato del 2026-12-29 —«Publicación de PaCO₂ y
otros observables fundamentados» y «Lactato, producción y aclaramiento»— colocada bajo las decisiones que **ya
existen**: `GI-D3` y `GI-D4` de `docs/PHASE9_GI_DOMAIN_SEQUENCE.md`, y «qué parte del lactato de llegada es
reversible», que esta misma jornada amplió más arriba. No se abre una sexta `GI-D*` ni una `C-D15`.

### Para `GI-D4` — si el lactato del núcleo es demasiado lento

**La premisa de su recomendación está medida y es falsa, y eso cambia la decisión.** `GI-D4` recomienda (b) —aceptar
el lactato del núcleo como correcto— con el argumento de que «la producción del núcleo **responde al déficit de
entrega** y es el mecanismo común que las demás familias comparten». Medido contra el propio paso del núcleo, sin
reimplementarlo (`clinical_core.derived.lactate_after_minute`, regla `KD-S1`):

    X' = X + k · D − X / τ_L

La producción lee `D`, la **deuda acumulada** —un *stock*—, **no** el déficit de entrega del minuto. La carga ácida
del **mismo** agotamiento sí lee el flujo. Son dos términos separados con dos parámetros propios: duplicar `k`
duplica sólo la producción y duplicar `τ_L` reduce a la mitad sólo el aclaramiento, comprobado a 1 × 10⁻¹⁵.

Tres mediciones más que la decisión necesita:

1. **La señal terapéutica es 0,043 mmol/L a los 60 minutos**, y es **independiente del exceso de llegada** (medido
   con cuatro excesos: no se mueve ni en la novena cifra, porque la diferencia entre dos cursos *es* la integral del
   término de producción). Sigue por debajo de **una décima** —la resolución con la que el banco escribe la cifra— en
   **los tres rincones**: 0,0670 en `lower`, 0,0431 en el comprometido, 0,0243 en `upper`. Es decir: `GI-D4` midió que
   el lactato del paciente sin tratar no se mueve; esto mide que **tampoco distingue a un paciente transfundido de
   uno que sigue sangrando**, que es la pregunta formativa. Control que lo atribuye: con `debt_to_lactate_gain = 0`
   la separación es **exactamente 0**.
2. **El signo de la respuesta lo decide `τ_L`, que no tiene valor elegido.** Reproducido el cambio de signo entre
   rincones de `docs/PHASE9_INTRAVASCULAR_BALANCE.md` §3.1 (−1,686 / −2,792 / **+2,982** en el varón) y aislada su
   causa: fijado el rincón y movida **sólo** `τ_L` por su banda declarada (45 / 120 / 240), el signo cambia en **5 de
   los 6** pares rincón × paciente. `τ_L` está `PROVISIONAL` y el punto comprometido corre en **60**, que no es
   ninguna de las tres posiciones de su banda (`TD-701`).
3. **La alternativa de `TD-372` no es adoptable hoy, por dos razones medidas.** (i) Ningún valor de
   `debt_clearance_tau_min` convierte el *stock* en el flujo: con `τ_D` de 1 a 10 000 la deuda vale **5,2787** en los
   seis, porque mientras dura un déficit la deuda no se salda, y vale **29,63 veces** el déficit del minuto; adoptarla
   es una **enmienda del núcleo**. (ii) Su ganancia «que no hay que inventar» exige un déficit de llegada positivo, y
   el déficit de llegada es positivo en **1 de los 15 casos** del banco (`TD-702`).

**Consecuencia para la decisión:** (b) sigue siendo defendible, pero **no por la razón que `GI-D4` da**. Si se elige
(b), lo que hay que aceptar es que el lactato del núcleo responde a un *stock* que tarda una hora en construirse, no
que responda al déficit de entrega. Y si se elige (a), lo que hay que decidir primero no es una constante sino **de
qué se produce el lactato**, que es una enmienda.

### Para `GI-D3` — si la hemorragia digestiva declara ganancias ácido-base

`GI-D3` midió que el ácido-base **no existe** en esta familia en ninguno de los dos motores. Esto añade **la otra
mitad**, que es la de la publicación:

- **La PaCO₂ no hay que construirla: ya existe entera y ya está publicada.** El núcleo la calcula junto con otras
  nueve cantidades (`clinical_core.derived.respiration`) y `runtime_respiratory_view` la publica desde el 2026-12-29
  (`TD-605`). La mitad de PaCO₂ del punto 7 estaba cerrada antes de empezar.
- **Su cobertura, medida sobre los quince casos: legible en 13, negada en 2 — y los 2 son los de esta familia.**
  Es decir, el observable recién publicado no se puede leer en **el único sitio donde los observables del núcleo
  llegan hoy a alguien**, que es la autoridad viva de desarrollo de GI.
- **La negativa es correcta y se registra como tal**: `respiration` lanza `CoreInvariantError` en vez de devolver un
  número sin física detrás. Y la causa está aislada con su control: declarados los tres parámetros de P2K-2,
  `respiration` responde; declarados **dos**, el núcleo **ni siquiera construye el perfil**, porque los exige juntos
  o ninguno. La sonda no deja residuo.
- **La hemorragia digestiva difiere de las otras cinco familias en los SEIS parámetros** medidos a la vez
  —`debt_to_lactate_gain` 0,000556 contra 0,000245, `lactate_clearance_tau_min` 60 contra 120,
  `oxygen_extraction_reserve` 1,0 contra 2,5 y los tres del ácido-base sin declarar contra declarados—, y las otras
  cinco coinciden entre sí en los seis. `TD-545` lo había medido como «dos constantes»; son seis, y las seis forman
  dos grupos.

**Consecuencia para la decisión:** la recomendación (a) de `GI-D3` —declarar las ganancias— se abarata, porque los
valores que haría falta declarar **ya corren en las otras cinco familias** y no habría que inventarlos. Lo que sigue
siendo una decisión docente es si esa posición es la correcta para esta familia, y declarar las ganancias es
declarar magnitudes.

### Y dónde se detiene esto

**El lactato no se puede cerrar hasta que `GI-D5` se resuelva**, y esta medición añade que **resolver `GI-D5` es
necesario pero no suficiente**: aunque el lactato tuviera dónde aterrizar, a los 60 minutos el número que el
residente leería sería **el mismo** para un paciente transfundido y para uno que sigue sangrando, y con la
declaración de hoy **nunca** bajaría. De modo que cerrar el lactato exige las **tres** decisiones —`GI-D5` (dónde
aterriza), `GI-D4` replanteada sobre la premisa correcta (de qué se produce) y la fracción reversible (desde dónde
puede bajar)—, y **ninguna de las tres se toma aquí**.
## La cinética del sangrado y de la reposición (2026-12-29, `docs/PHASE10_BLEEDING_KINETICS.md`)

Las cuatro salen de llevar a término `C-D12`, `C-D13` y `C-D14` según el mandato del 2026-12-29. **Van agrupadas y
con su consecuencia clínica**, y **ninguna pide una magnitud aislada**: las dos primeras piden una posición dentro de
una banda o la forma de la pregunta, no un número. Las 16 filas de consecuencia clínica y las 288 corridas de la
rejilla son lo que cada una afecta. **Ninguna persona docente ha revisado ninguna trayectoria de esta etapa.**
Deudas: `TD-730` a `TD-736`.

### C-D15 · Cuál de los dos núcleos de retención del cristaloide es el de esta familia

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** el repositorio corre **dos** triples de retención para la misma intervención: el punto anterior del par (`runtime_authority_pair.OLDER_POINT`: 5,000 % asintótico, 50,0 mL por litro, semivida 20,8 min) y la instantánea ratificada que **la autoridad viva de desarrollo de presión de GI ejecuta** (`runtime_pressure_snapshot.BINDING`: **3,516 %**, 35,2 mL, semivida 42,0 min). No coinciden: 42 % de diferencia en lo retenido y el doble en la semivida. Lo publicado en `docs/PHASE9_INTRAVASCULAR_BALANCE.md` §2 —«5,00 % asintótico»— mide **el que la autoridad no corre**, de modo que la prohibición del mandato («no adoptes el 5 %…») queda sostenida por medición: ni siquiera es **un** número del repositorio. `TD-730`. |
| **Alternativas** | (a) declarar la coexistencia como limitación vigente y exigir que todo estudio diga de cuál de los dos habla, que es lo que esta etapa hace; (b) alinear el estudio en sombra con el núcleo ratificado; (c) elegir una posición dentro de la banda de candidatos (`C-D16`). |
| **Recomendada** | **(a)** hasta que haya revisión docente. **(b)** parece inocua y **no lo es**: movería el 5,00 % publicado de todos los informes de la Fase 9 sin ninguna revisión humana de por medio. **(c)** es elegir una magnitud y exige las dos cosas de `C-D16`. **[DECISIÓN DE MODELADO]**: los dos triples son decisiones de modelado heredadas, ninguna con fundamento publicado. |
| **Efecto** | Clínico y grande: con el 5 % el varón de 57 años llega a PAM **33** a las dos horas tras un litro de salino y **pierde el gasto al minuto 225**; con el ancla de enseñanza 3:1 llega a PAM **72** y no lo pierde. **La misma orden deja al mismo paciente con PAM 33 o con PAM 72 según una decisión que nadie tomó.** Afecta a las 16 filas de consecuencia y, por el canal de la presión, a las 288 corridas. |
| **Sin resolverla** | Todo el desarrollo actual: las dos magnitudes ya están donde están y nada nuevo depende de la decisión. Lo que queda bloqueado es **publicar una cifra de retención como la de la familia**. |
| **Requisito** | Revisión docente de al menos una trayectoria que lleve el contraste entre candidatos. **(b)** o **(c)** exigen además reabrir la calibración de presión de GI, hoy cerrada para desarrollo, porque el núcleo del cristaloide está dentro de la instantánea ratificada. |

### C-D16 · Qué hecho puede fijar una decisión de retención, y cuál no

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** la retención asintótica fija sólo el producto `effective × (1 − transient)`: tres triples con el **mismo** 5,00 % asintótico difieren en **338,6 mL** en el minuto 15 sobre el mismo litro y convergen a los 240. Es decir, **los tres parámetros no son identificables** desde la retención observada, y toda la discusión se ha llevado como si fueran un número. `TD-731`. |
| **Alternativas** | (a) pedir a quien decida **dos** hechos independientes —cuánto queda al final y en cuánto tiempo se llega— y derivar el tercero; (b) pedir los tres números; (c) fijar uno por convención y pedir los otros dos. |
| **Recomendada** | **(a)**. Es la única que no introduce precisión artificial: son exactamente los dos grados de libertad que la retención observada determina, y los dos son clínicamente nombrables («de un litro queda tanto» y «tarda tanto»). **(b)** pide una cifra que ninguna observación sostiene. **(c)** esconde la convención dentro de un número que parecerá medido. |
| **Efecto** | No cambia ninguna cifra hoy: cambia **la forma de la pregunta** que se le hace a una persona docente, y por tanto qué se puede responder sin inventar. Los siete candidatos ya están construidos como **bandas con dos extremos y un punto medio**, nunca como un punto. |
| **Sin resolverla** | Todo, menos formular la pregunta de retención en un paquete de revisión. |
| **Requisito** | Ninguno técnico: está implementado y probado. Es una decisión **metodológica** sobre qué se pregunta. |

### C-D17 · Si la fracción residual tras la hemostasia debe permitir una estabilización verdadera

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** sobre 288 corridas de la rejilla de tres ejes: de las seis clases de desenlace emergen **cuatro** —deterioro, recuperación, recaída y la frontera del núcleo— y `STABILISATION` sale **0 veces** en los dos pacientes y los dos canales. La razón no es del clasificador: tras la hemostasia el adaptador certificado deja `fraction_after_hemostasis = 0,1`, así que la pérdida **nunca se detiene** y ningún curso vuelve a su llegada y se queda ahí. Lo que sí emerge es **deterioro con cola plana**: 9 de 50 cursos del varón y 15 de 64 de la mujer llevan **una hora sin mover un mmHg** mientras el libro de la sangre no se aplana en ninguno. `TD-732`. |
| **Alternativas** | (a) declararlo y enseñar el contraste —lo que se ve quieto sigue drenando—, que es lo que esta etapa hace; (b) permitir que la fracción residual llegue a cero cuando la hemostasia es completa; (c) añadir resangrado y hemostasia incompleta como estados declarados (ya hay una compuerta propia en `test_gi_source_control_closure.py`). |
| **Recomendada** | **(a)** para esta etapa, porque es la única que no elige ninguna cifra, y **el contraste es la enseñanza más fuerte que salió de las 288 corridas y no se forzó**. **(b)** es clínicamente defendible —una úlcera coagulada deja de sangrar— pero es tocar un parámetro del adaptador certificado. **(c)** es la pregunta de verdad y ya está medio construida. |
| **Efecto** | Decide si «el paciente se estabilizó», una de las cuatro evoluciones que el principio aprobado nombra, es **producible** por el mecanismo. Hoy no lo es. Por (b), afecta a las 288 corridas y al significado del control de la fuente en las diez trayectorias ya publicadas. |
| **Sin resolverla** | Todo el desarrollo actual. Lo que queda bloqueado es enseñar la estabilización como desenlace. |
| **Requisito** | Decisión clínica sobre qué consigue el procedimiento, con revisión docente de las trayectorias de control de la fuente. (b) toca el adaptador certificado y exige un candidato independiente. |

### C-D18 · Conceder o no las dos entradas de diferencia deliberada

| Campo | |
|---|---|
| **Problema** | `C-D14` quedó aprobada y las dos entradas que el mandato nombra están **preparadas y no concedidas** (`intravascular/deliberate.py`, segundo sucesor; la garantía histórica y el primer sucesor están byte a byte como estaban). **[MEDIDO]** a cada una le falta **exactamente una** condición, y es la única que una medición no puede fabricar: `no_faculty_review_of_a_trajectory_carrying_this_difference`. El registro concedido sigue **vacío**, y con él los tres niveles de la sucesión devuelven lo mismo en las 15 variables del censo. |
| **Alternativas** | (a) conceder las dos; (b) conceder sólo `V_ml_eq`; (c) no conceder ninguna y declararlo. |
| **Recomendada** | **(b) o (c)**, y conviene saber por qué antes de decidir: **[MEDIDO]** la brecha de `spo2` entre los dos motores es **exactamente 0,0** en las diez trayectorias, y la garantía histórica la bloquea igualmente porque clasifica por nombre y *golden* y **nunca lee el tamaño de la diferencia** (`TD-734`). Conceder `spo2` **no desbloquearía ninguna divergencia que exista hoy**: protegería una inmovilidad que es correcta. La de `V_ml_eq` sí describe una divergencia real —169,8 mL-eq que el relleno transcapilar explica con un residual de 2,2 × 10⁻¹¹—. |
| **Efecto** | Hoy ninguno ejecutable: nada consume el sucesor y ningún adaptador registrado lo declara. Concedida `V_ml_eq`, la preparación de la integración de la cantidad central del punto 4 deja de estar bloqueada por una clase que el propio mecanismo explica. |
| **Sin resolverla** | Todo el desarrollo en sombra. |
| **Requisito** | Una decisión docente **por entrada**, con la referencia de una revisión de trayectoria que la lleve. Las dos direcciones están comprometidas de antemano y las protecciones están probadas con su pareja positiva: un residual de 1 mL que el mecanismo no explica **deja de conceder** y vuelve la clase bloqueante; una divergencia crítica de seguridad **nunca** se concede; y `spo2` deja de concederse en cuanto se mueve. |

**Quién decide.** Clínico/docente: `C-D15`, `C-D17`, `C-D18`. Metodológica: `C-D16`.
**Estado:** las cuatro abiertas. **Revisión docente: cero trayectorias.**

## Las demás familias: la cadena de la conducción y las dos precedencias (2026-12-29, `docs/PHASE10_OTHER_FAMILIES.md`)

Las cinco salen del punto 6 del mandato del 2026-12-29, que autoriza **medir y construir alternativas comparables, no
elegir**. **Van agrupadas y con su consecuencia clínica**, y **ninguna pide una magnitud aislada**: piden una posición
dentro de una región, una representación, o la forma de la pregunta. Deudas: `TD-750` a `TD-754`.
**Ninguna persona docente ha revisado ninguna trayectoria de esta etapa.**

### C-D19 · El punto de la conducción por potasio, dicho en dos potasios y no en mV por mmol

| Campo | |
|---|---|
| **Problema** | `clinical_core/conduction.py` declara que «the two live readings of how hyperkalaemia impairs conduction are still unreconciled» y por eso no promueve la membrana. **[MEDIDO]** las dos lecturas **no son dos mecanismos**: sobre una rejilla de 76 puntos coinciden con la **misma** forma de dos parámetros, `deterioro = pendiente × (K − inicio)`, con error por debajo de 4 × 10⁻¹⁶. La rampa mueve sólo el inicio (5,0 / 5,5 / 6,0 con pendiente 0,400) y la membrana sólo la pendiente (0,100 / 0,150 / 0,225 con inicio 5,5): **cada una explora el eje que la otra deja quieto**. Y los «tres botones» que la nota publicada pide elegir son **dos**, porque la pendiente y la brecha de referencia entran sólo por su cociente (`TD-754`). |
| **Alternativas** | (a) pedir a quien decida **dos potasios** —a partir de cuál empieza a deteriorarse la conducción, y a cuál se detiene— y derivar la pendiente, que es lo que esta etapa prepara; (b) pedir mV por mmol y una brecha de referencia; (c) adoptar uno de los seis testigos publicados. |
| **Recomendada** | **(a)**. Es la única que no introduce precisión artificial: son exactamente los dos grados de libertad que la forma tiene, los dos son **clínicamente nombrables**, y la correspondencia es exacta (`pendiente = 1 / (potasio de bloqueo − inicio)`). **(b)** pide una cifra que ninguna observación del simulador sostiene **y** una de sus dos partes no es identificable. **(c)** escondería la convención dentro de un número que parecerá medido. **[DECISIÓN DE MODELADO]** los seis testigos son decisiones de modelado heredadas, ninguna con fundamento publicado. |
| **Efecto** | Clínico y grande, y sólo se ve al traducirlo: la rampa dice que **la conducción se detiene a 8,0 mmol/L** y la membrana, en su testigo más agresivo, a **9,9**; en el más suave, a **15,5**, un potasio incompatible con la vida. Dicho en mV por mmol las seis cifras parecían una dispersión razonable. Afecta a `bradycardia_hyperk_63m` (potasio declarado 7,6) y a cualquier caso futuro que declare un potasio. |
| **Sin resolverla** | Todo el desarrollo actual: las dos lecturas ya están donde están y nada ejecutable depende de la decisión —la membrana **no está promovida** y `conduction_block_rule` sigue `UNSET`—. Lo que queda bloqueado es **promover la conducción por potasio** y publicar una cifra como la de la familia. |
| **Requisito** | Decisión clínica sobre los dos potasios, con revisión docente de al menos una trayectoria que lleve el contraste. La región está construida y probada: dado un inicio, la pendiente mínima para llegar a bloqueo dentro del canal que el núcleo declara (≤ 9,0) es 0,2222 a inicio 4,5 y 0,2857 a inicio 5,5. **Los tres testigos de la rampa caen dentro de la región y los tres de la membrana, fuera**, por el alcance y no por el inicio. |

### C-D20 · La localización del bloqueo AV declarada donde no hay bloqueo

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** los cuatro casos de bradicardia declaran `av_block_location: 'infranodal'`, y **tres** declaran a la vez `block: False`. `bradycardia_support.location` lee el campo igual, y de ahí depende si la atropina contribuye algo (`atropine_gain` devuelve 0,0 salvo localización `nodal`). Una bradicardia por bloqueante beta o de canal de calcio es de mecanismo **nodal** y el banco la declara infranodal. `TD-750`. |
| **Alternativas** | (a) que cada caso declare la localización que su causa implica; (b) que el campo sólo se lea cuando hay un bloqueo declarado; (c) declararlo como limitación vigente. |
| **Recomendada** | **(a) o (b)**, y conviene saber la diferencia: **(a)** cambia `clinical_cases.py`, que es el banco, y con él lo que la atropina hace en tres casos; **(b)** cambia `bradycardia_support`, que es la capa, y deja el banco intacto. **(c)** es lo que esta etapa hace, y no es sostenible como estado final porque el campo **ya decide una conducta**. |
| **Efecto** | Clínico y enseñable: hoy la atropina no contribuye nada en los tres casos sin bloqueo, incluidas las dos intoxicaciones por fármaco, en las que la atropina **es** un primer paso razonable. Afecta a los cuatro casos de la familia. |
| **Sin resolverla** | Todo el desarrollo actual. Lo que queda bloqueado es **separar el efecto farmacológico del bloqueo estructural**, que es la mitad de la dirección del punto 6. |
| **Requisito** | Decisión clínica sobre qué localización implica cada causa. **(a)** toca el banco y exige el bloque de verificación correspondiente. *(Que la atropina no mueva nada en el bloqueo AV completo ya está medido por `test_case_trajectories.av_block_contrast`: eso no se reabre.)* |

### C-D21 · Dos causas farmacológicas por un canal, el glucagón sin canal y el calcio con tres mecanismos

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** `BLOCKADE_CANDIDATES` mapea **`bb` y `ccb` al mismo campo del núcleo** (`anchors.beta_blockade`): un bloqueante de canal de calcio se escribe como «bloqueo beta 0,55». Lo único que distingue hoy las dos causas es el valor del testigo (0,60 y 0,55, ninguno elegido). El **glucagón**, acción definitiva declarada de las dos, no existe en ninguno de los dos motores; el **calcio** es acción definitiva de **tres** causas con **tres** mecanismos y la capa de membrana modela **uno**. `TD-751`. |
| **Alternativas** | (a) declarar la coexistencia como limitación y exigir que todo estudio diga de qué causa habla; (b) dar canal propio a la causa farmacológica, separando bloqueo beta de bloqueo de canal de calcio; (c) mantener un canal con testigos por causa como representación aceptada y declararlo. |
| **Recomendada** | **(c) o (a)** para esta etapa. **(b)** es una **Enmienda del núcleo** y este expediente **no la abre**: lo dice y se detiene, como el punto 6 exige. Conviene además saber que **(b)** sola no resolvería el glucagón, que no tiene canal, ni el calcio, que necesita tres. |
| **Efecto** | Hoy ninguno ejecutable: ningún adaptador registrado distingue las dos causas y el núcleo común no tiene autoridad. Lo que decide es si el simulador puede enseñar **por qué el antídoto es distinto**, que es la enseñanza de la familia. |
| **Sin resolverla** | Todo el desarrollo en sombra. |
| **Requisito** | Decisión clínica y, para **(b)**, una Enmienda del núcleo con su candidato, su certificación y su plan de retiro. |

### C-D22 · Cuál de las dos mitades del producto de GI se resuelve primero

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** lo único que llega al déficit es el producto `reserva de extracción × entrega de llegada`: con el producto fijo, mover la reserva de 1,0 a 3,0 deja el déficit, la deuda y la PAM **idénticos en los 61 minutos** y cambia **una etiqueta en un minuto**. Y los dos casos del adaptador registrado corren con la entrega de llegada en su **neutro** y `declared` **vacío**: la mitad que el mandato manda resolver primero **no está declarada donde el código corre**. `TD-752`. |
| **Alternativas** | (a) declarar la **entrega de llegada** desde la evidencia del caso y dejar que la reserva quede determinada por el producto; (b) declarar la **reserva** por coherencia con las otras cinco familias migradas (2,5) y dejar que la entrega de llegada quede determinada; (c) declarar la coexistencia como limitación y exigir que todo informe diga de qué mitad habla. |
| **Recomendada** | **(a)**, y la razón está **contada y no razonada**: la tabla de evidencia de la propia familia (`gi_reference.INVENTORY`, 58 filas, 17 parámetros) ancla la entrega de llegada con **8** filas —relleno capilar, extremidades, perfusión periférica y hemoglobina, en los dos pacientes— y la reserva con **0**; la reserva **no está ni entre los 17 parámetros que la tabla restringe**, y el núcleo la declara `PROVISIONAL` con «the value above 1 is TBD». **Ésa es la razón medida del orden que el mandato fija.** |
| **Efecto** | Ninguno sobre los números de hoy —**ésa es la medición**—, y grande sobre lo que se puede publicar: cualquier informe que diga «la reserva de extracción vale X» publica **media cantidad**. Las dos parametrizaciones que se registraron como discrepantes por un factor 2,5 (0,85 y 0,34) **son el mismo producto**. |
| **Sin resolverla** | Todo el desarrollo actual. Lo que queda bloqueado es **publicar una cifra de reserva de extracción como la de la familia** y promover la cascada de extracción. |
| **Requisito** | Ninguno técnico: las tres alternativas están construidas y probadas, cada una con su clase de fundamento y con «números que mueve: **ninguno**». Es una decisión **clínica sobre la entrega de llegada**, no sobre la reserva. |

### C-D23 · El límite inferior de autorregulación, que está delante de la regla de reserva

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** las tres reglas de reserva vasodilatadora son indistinguibles en **14 de los 15** casos registrados a los 60 minutos con el testigo central, y en **15 de 15** con el testigo bajo. La razón es estructural: un paciente en el plató de la autorregulación tiene el flujo de presión en 1 y las tres reglas devuelven la misma ganancia **por construcción**. Cuántos pacientes caen por debajo lo decide el **límite**, que el propio candidato declara `WEAKLY_IDENTIFIED`. `TD-753`. |
| **Alternativas** | (a) declarar el límite con una decisión clínica (tres testigos: 50 / 60 / 70 mmHg) y sólo después comparar las reglas de reserva; (b) declarar que la regla de reserva **no es decidible** con el banco actual y dejar las tres como alternativas experimentales; (c) elegir la regla con el testigo alto, que es el único en que varios pacientes la distinguen. |
| **Recomendada** | **(a) o (b)**. **(c)** es elegir una regla **por la sonda que la hace visible**, que es exactamente lo que el repositorio ya aprendió a no hacer. Y conviene saber que **ninguna** regla queda monótona en los dos pacientes del veredicto publicado, así que la comparación no tiene hoy un ganador. |
| **Efecto** | Decide si la **regla de composición cerebral** —el tercer eslabón, que el mandato pone detrás de la reserva— se puede siquiera comparar. Y en la única lectura del banco en que las reglas se separan (`pulmonary_embolism_61m`, minuto 120, PAM 55,75) la separación es **0,289563**, con dos de las tres poniendo a un paciente hipoxémico e hipotenso **por encima de su propio basal**. |
| **Sin resolverla** | Todo el desarrollo actual: `CHOSEN_RESERVE_RULE` y `CHOSEN_COMPOSITION_RULE` siguen en `None` y nada ejecutable las lee. Lo que queda bloqueado es **cerrar la composición cerebral**, que es la segunda precedencia del mandato. |
| **Requisito** | Decisión clínica sobre el límite, con revisión docente de al menos una trayectoria que lleve el contraste entre testigos. **El límite es el eslabón que la precedencia del mandato no nombra y que va delante de los dos que sí nombra.** |

**Quién decide.** Clínico/docente: `C-D19`, `C-D20`, `C-D21`, `C-D22`, `C-D23`. Ninguna metodológica.
**Estado:** las cinco abiertas. **Revisión docente: cero trayectorias.**

---

## Las cinco direcciones clínicas del 2026-12-30 · lo que cerraron y lo que abrieron (`docs/PHASE11_CLINICAL_DIRECTIONS.md`)

El usuario resolvió el 2026-12-30 las cinco decisiones que la etapa anterior le planteó. **Las cinco quedan
contestadas y dos cerradas por medición**; las cuatro que siguen son **más estrechas** que las que reemplazan, y
**ninguna pide una magnitud aislada**: piden una posición dentro de una región, un tramo, o la forma de la pregunta.
Deudas: `TD-790` a `TD-794`. **Ninguna persona docente ha revisado ninguna trayectoria de esta etapa.**

**Los cinco bloques de `C-D19` a `C-D23` no se reescriben**: siguen donde están, con su redacción del 2026-12-29.
La tabla de abajo dice **en qué estado quedan** tras la dirección que el usuario fijó para cada una, y las cuatro
decisiones nuevas son las que esa dirección deja abiertas; donde una dirección **acotó** la recomendación publicada,
se dice aquí y la recomendación anterior queda tal cual, para que se pueda leer la diferencia.

**Estado de las cinco anteriores:**

| decisión | dirección del usuario | estado |
|---|---|---|
| `C-D19` | «estudia la progresión … sin establecer un umbral universal de bloqueo completo» | **contestada**: la progresión está medida sobre siete lecturas y ningún umbral se fija. Abre `TD-793` |
| `C-D20` | «no utilices una localización de bloqueo estructural como si existiera bloqueo» | **CERRADA**: corregida en la capa, con el control en sus dos direcciones y sin mover ninguna cifra. Abre `C-D26` |
| `C-D21` | «mecanismos farmacológicos diferenciados, reutilizando las primitivas comunes del núcleo» | **contestada**: la primitiva ya existe y es identificable; la enmienda del glucagón queda declarada y **no abierta**. Abre `C-D27` |
| `C-D22` | «resuelve primero la entrega de llegada» | **CERRADA en lo que preguntaba** (cuál mitad va primero): la entrega, por 8 filas de evidencia contra 0. Abre `C-D24` |
| `C-D23` | «el límite … como primer eslabón; sensibilidad y variantes de pacientes» | **contestada**: el límite es el primer eslabón y su sensibilidad es exacta. Abre `C-D25` |

**Una contradicción señalada y NO resuelta.** La recomendación publicada de `C-D19` era pedir **dos potasios**, el
segundo de los cuales es exactamente un umbral de bloqueo completo, y la dirección del usuario prohíbe fijarlo como
universal. La dirección **acota** la recomendación publicada: el entregable pasa a ser la progresión y el potasio de
bloqueo se reporta sólo como consecuencia aritmética. **No se eligió en silencio** — queda para decisión docente si
la recomendación publicada se retira o se reformula.

### C-D24 · El punto dentro de la banda de entrega de llegada de GI

| Campo | |
|---|---|
| **Problema** | La decisión `C-D22` está contestada: la mitad que se resuelve primero es la entrega de llegada, por las 8 filas de evidencia contra 0 de la reserva. **[MEDIDO]** lo que el árbol tiene de esa mitad es una **banda** y no un punto: `[0,6; 1,0]`, punto medio 0,85, estado `CANDIDATE`, con el propio núcleo escribiendo «the case does not measure delivery». El punto que el código corre es **1,0**, el **borde superior**, con `declared` **vacío**; y la banda es **idéntica para los dos pacientes** aunque sus ocho filas difieran, de modo que declarar su punto medio en los dos deja la deuda de oxígeno **idéntica** (13,486880445) con hemoglobinas distintas. `TD-790`. |
| **Alternativas** | (a) situar el punto dentro de la banda publicada, igual para la familia; (b) construir la banda **por caso** desde las cuatro observaciones que cada paciente declara, y sólo después situar el punto; (c) declarar que el punto no es decidible con la evidencia del caso y dejar la banda como alternativa transparente. |
| **Recomendada** | **(b) o (c)**. **(b)** es la única que hace que la evidencia del caso llegue al paciente: hoy las ocho filas anclan una banda que no distingue a los dos pacientes que las producen. **(a)** publicaría un número de familia como si fuera de paciente, que es exactamente lo que `TD-790` mide. **[DECISIÓN DE MODELADO]** el punto medio 0,85 no tiene fundamento publicado: es el centro de una banda. |
| **Efecto** | Clínico y medido: moverse de un borde al otro multiplica por **5,1** la deuda de oxígeno (5,278683 → 27,167210 al minuto 60) y mueve **4,45 lpm** la frecuencia; **no mueve la PAM**. Afecta a los dos casos de GI del adaptador registrado y a la reserva de extracción, que queda determinada por el producto. |
| **Sin resolverla** | Todo el desarrollo actual: el adaptador corre con el neutro y nada ejecutable depende del punto. Lo que queda bloqueado es **publicar una cifra de entrega de llegada** y, con ella, cualquier cifra de reserva de extracción. |
| **Requisito** | Decisión clínica sobre la entrega de llegada. Para **(b)**, además, que la banda se construya por caso, lo cual toca `clinical_core/gi_reference.py` y exige su bloque de verificación. |

### C-D25 · El tramo del límite inferior de autorregulación, y si se lee por paciente

| Campo | |
|---|---|
| **Problema** | La decisión `C-D23` está contestada y su sensibilidad es **exacta**: `cerebral_flow_fraction` es `min(1, PAM / L)`, de modo que un paciente distingue las tres reglas de reserva **exactamente cuando su propia PAM está por debajo de `L`**. **[MEDIDO]** los seis conteos publicados se reproducen contando PAM por debajo del límite —0/1/4 a los 60 min y 2/3/6 a los 120, los seis pares coinciden—, así que el eslabón 2 estaba decidido por el eslabón 1 y por nada más. Y la respuesta es **constante dentro de cada tramo** entre dos PAM consecutivas: los tres testigos caen en tramos de **53,91 / 6,68 / 2,40 mmHg** de ancho a los 60 minutos. `TD-791`. |
| **Alternativas** | (a) declarar el **tramo** en que cae el límite, y no un número; (b) leer el límite **por paciente**, desplazándolo donde el banco declara hipertensión crónica; (c) declarar que la regla de reserva no es decidible con el banco actual y dejar las tres como alternativas experimentales. |
| **Recomendada** | **(a) + (b)**, y en ese orden. **(a)** porque elegir un número dentro de un tramo **no elige nada** y elegir el tramo sí; además el testigo alto está en el tramo más estrecho de los tres (2,40 mmHg), de modo que su «4 de 15» es el más frágil: 71 mmHg daría 5. **(b)** porque **[MEDIDO]** la hipertensión crónica está declarada como comorbilidad en **5 de los 15** casos y **nada la lee**, y de esos cinco hay uno (a los 60 min) y dos (a los 120) **dentro** de la ventana de 50–70 mmHg en que los testigos discrepan: un límite por paciente no es una cifra universal, es la lectura de un dato que el banco ya tiene. |
| **Efecto** | Decide si la **regla de composición cerebral** —el tercer eslabón— se puede siquiera comparar, y en qué pacientes. La dirección del error de un límite de población está **declarada antes de medirla**: para un hipertenso crónico **subestima** cuánto ha caído por debajo del suyo, nunca lo exagera. |
| **Sin resolverla** | Todo el desarrollo actual: `CHOSEN_RESERVE_RULE` y `CHOSEN_COMPOSITION_RULE` siguen en `None` y nada ejecutable las lee. |
| **Requisito** | Decisión clínica sobre el tramo y, para **(b)**, sobre cuánto desplaza el límite una hipertensión crónica — magnitud que **no está en el árbol y no se inventa**. Revisión docente de al menos una trayectoria que lleve el contraste entre tramos. |

### C-D26 · Qué compra la atropina en una bradicardia sin bloqueo estructural declarado

| Campo | |
|---|---|
| **Problema** | La decisión `C-D20` está **cerrada**: `bradycardia_support` ya no lee una localización donde el caso declara que no hay bloqueo, con tres estados y no dos —un `spec` que **no declara** la clave, como el coronario de un infarto inferior, conserva su lectura nodal entera—. **[MEDIDO]** ninguna cifra de ningún paciente se movió: los cuatro casos siguen en su frecuencia de escape declarada y la atropina sigue en 0,0, pero ahora por un motivo nombrado y no por una premisa que el caso niega. La única magnitud del módulo es `NODAL_FIRST_DOSE_BEATS` = 18,0, decidida para el bloqueo nodal de un infarto inferior y **sin fundamento fuera de él**. `TD-792`. |
| **Alternativas** | (a) declarar que la atropina no contribuye nada en una bradicardia sin bloqueo estructural, como **conducta elegida** y no como ausencia de magnitud; (b) darle una contribución con su propia magnitud y su propio fundamento, distinta de la del bloqueo nodal; (c) dejarla como hueco declarado. |
| **Recomendada** | **(a) o (b)**, y conviene saber la diferencia: **(a)** no cambia ningún número y sí cambia lo que el simulador afirma —pasa de «no lo sabemos» a «no contribuye»—; **(b)** exige una magnitud que el árbol no tiene, y reutilizar los 18 latidos del bloqueo nodal sería precisión artificial. **(c)** es lo que esta etapa hace y es sostenible mientras nadie lo lea como un cero medido. |
| **Efecto** | Clínico y enseñable: en las dos intoxicaciones por fármaco la atropina **es** un primer paso razonable y hoy no contribuye nada, y ninguno de los tres casos sin bloqueo la lleva entre sus acciones definitivas. Afecta a `bradycardia_ccb_68m`, `bradycardia_bb_54f` y `bradycardia_hyperk_63m`. |
| **Sin resolverla** | Nada ejecutable: la conducta de hoy es la de siempre. Lo que queda bloqueado es **afirmar** por qué la atropina no mueve nada en esos tres casos. |
| **Requisito** | Decisión clínica. Para **(b)**, una magnitud con fundamento publicado, que hoy no existe. |

### C-D27 · El reparto de cada causa farmacológica entre las dos primitivas del eje cronotrópico

| Campo | |
|---|---|
| **Problema** | La decisión `C-D21` está contestada: **[MEDIDO]** el núcleo ya tiene **dos** primitivas distintas —`beta_blockade`, que escala la respuesta simpática, e `intrinsic_sinus_rate`, que fija la base— y son **identificables**: igualadas en el impulso de llegada del propio paciente divergen hasta **17,13 lpm** (`bb`) y **19,61 lpm** (`ccb`) al triplicar el impulso, y con impulso cero el bloqueo beta es **invisible** mientras la base se ve entera. No son una degeneración como el producto de GI, de modo que diferenciar las dos causas **no exige ninguna enmienda**. Lo que falta es el **reparto**. Y al mirar las dos primitivas a la vez aparece un residuo: **ningún** testigo publicado reproduce la frecuencia de llegada que el caso declara. `TD-794`. |
| **Alternativas** | (a) declarar, por causa, cuánto va a cada primitiva; (b) mantener un solo canal con testigos por causa y declararlo como representación aceptada; (c) declarar la coexistencia como limitación y exigir que todo estudio diga de qué causa habla. |
| **Recomendada** | **(a)**, y es la que el usuario pidió al decir «mecanismos farmacológicos diferenciados, reutilizando las primitivas comunes del núcleo»: las primitivas existen y están medidas como separables. Conviene saber dos cosas: que un bloqueante **no dihidropiridínico** de canal de calcio hace **las dos cosas** —la corriente lenta de calcio es la vía final del efecto simpático sobre el nodo—, así que el reparto no es «uno para cada causa»; y que **(a)** sola **no** resuelve el glucagón, que no tiene primitiva, ni el calcio, que necesita tres mecanismos y tiene uno. |
| **Efecto** | Decide si el simulador puede enseñar **por qué el antídoto es distinto**, que es la enseñanza de la familia, y decide la conducta de un paciente impulsado: la ruta de la respuesta embotada deja la frecuencia clavada haga lo que haga el paciente, y la de la base bajada le deja subir. Hoy ninguno ejecutable: ningún adaptador registrado distingue las dos causas y el núcleo común no tiene autoridad. |
| **Sin resolverla** | Todo el desarrollo en sombra, y el residuo medido queda en pie: los testigos publicados y el anclaje de la frecuencia intrínseca son **conjuntamente** inconsistentes con el arribo declarado. |
| **Requisito** | Decisión clínica sobre el reparto por causa. Para el **glucagón**, una **Enmienda del núcleo** con su candidato, su certificación y su plan de retiro: esta etapa la **declara y no la abre**. |

**Quién decide.** Clínico/docente: `C-D24`, `C-D25`, `C-D26`, `C-D27`. Ninguna metodológica.
**Estado:** las cuatro abiertas. **Revisión docente: cero trayectorias.**

---

## La cola de las demás familias y la PaCO₂ publicada (2026-12-30, `docs/PHASE12_FAMILY_QUEUE_AND_PACO2.md`)

Las seis cifras de las once familias están **medidas**; la PaCO₂ quedó **publicada** en el sitio de escritura del
laboratorio **sin elegir ninguna magnitud**, y la compuerta de fidelidad **rechaza** los casos cuyo arribo no es el del
paciente que el banco autoriza. Nada de esto elige una familia, calibra un parámetro ni amplía ninguna autoridad.

### C-D28 · Cómo se lee el segundo criterio de la cola, y por tanto cuál es la cola

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** De los seis criterios del mandato, cinco tienen dirección obvia y uno **no**: «mecanismos comunes nuevos requeridos» puede leerse como **coste** (cuantos menos falten, antes se migra) o como **valor** (migrar lo que más fisiología común estrena). El mandato no lo fija, y la lectura **cambia la cola**: como coste la frontera son 7 familias y `trauma` queda fuera, dominada **sólo** por `asthma`; como valor son 8 y **`trauma` entra**, aunque no tenga adaptador. |
| **Alternativas** | (a) leerlo como coste y migrar primero lo que menos falta; (b) leerlo como valor y migrar primero lo que más mecanismo común estrena; (c) declarar que la cola se ordena por otro criterio y que éste sólo informa. |
| **Recomendada** | Ninguna por parte de esta línea: elegir la dirección **es** elegir la cola, y la cola es la prioridad de desarrollo de la Fase 3/4. Las dos lecturas están publicadas con su frontera y su orden. |
| **Efecto** | Decide por dónde sigue la migración de familias. Bajo las dos lecturas la cabeza es `anaphylaxis`; la diferencia está en si `trauma` —sin adaptador, 5 mecanismos por estrenar, tres cursos distinguibles— es la siguiente prioridad o la última. |
| **Sin resolverla** | Nada ejecutable: la cola es un registro que ninguna pantalla lee y ningún motor consulta. Lo que queda bloqueado es **afirmar** cuál es la siguiente familia. |
| **Requisito** | Decisión docente y arquitectónica. No necesita ninguna magnitud clínica. |

### C-D29 · La ganancia de distrés a pulsión respiratoria del asma

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** De las dos familias que el motor heredado trata como insuficiencia respiratoria —`asthma` y `opioid`, leído por árbol sintáctico de `family_engine::_diagnostic`—, el opioide publica su PaCO₂ de llegada **exacta** en sus dos casos y el asma publica **el paciente contrario**: el banco declara `asthma_24f` hipocápnica (31 mmHg) y el núcleo la publica hipercápnica (48,69); `asthma_49m` sale a 95,63 contra 51 declarados. La causa es que el perfil lleva la mecánica respiratoria encendida con `distress_to_respiratory_drive_gain = None`, así que el distrés no se traduce en pulsión y el núcleo expresa 21,6 /min donde el caso declara 34. `pneumonia` sí declara esa ganancia (1,5) y su error cae a ±1 mmHg. |
| **Alternativas** | (a) declarar la ganancia para el asma, con fundamento publicado; (b) declarar que el mapeo certificado **no** cubre la PaCO₂ de llegada del asma, como limitación nombrada; (c) apagar la mecánica respiratoria en el perfil del asma. |
| **Recomendada** | **(a) o (b)**, y conviene saber la diferencia: **(a)** hace publicable la PaCO₂ de la familia que el motor llama respiratoria; **(b)** deja el mecanismo donde está y lo dice. **(c)** perdería trabajo ya certificado. |
| **Efecto** | Clínico y enseñable: la hipocapnia del asma compensada y la hipercapnia del asma agotada son **el** signo de la familia, y hoy el núcleo invierte el primero. |
| **Sin resolverla** | Nada ejecutable: la compuerta **rechaza** esos dos casos en vez de publicarlos, y la pantalla sigue mostrando el gas del motor heredado. |
| **Requisito** | Decisión clínica. Es elegir una magnitud: fija cuántos /min de pulsión produce un grado de distrés, y de ahí sale toda la PaCO₂ de la familia. |

### C-D30 · Si la PaCO₂ debe llegar a una pantalla, y por qué camino

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** El núcleo la calcula en `clinical_core.derived.respiration()` desde la Fase 7, pero `Derived.to_dict()` tiene 17 campos y **ninguno es `paco2` ni `ph`**, así que el panel del laboratorio del candidato —que copia esos 17— tampoco la lleva; `runtime_respiratory_view.py` lo importan 15 módulos y **los 15 son `test_*`**; y `family_engine::_diagnostic` recalcula el gas a pedido. El campo nuevo del sitio de escritura le da **destino**, no lectores: **0 lectores de la aplicación**, ningún escritor registrado y cinco bloqueos de autoridad que nunca quedan vacíos. |
| **Alternativas** | (a) dejarla como destino sin lector, igual que la hemoglobina y el lactato; (b) añadirla al derivado, lo que exige una **Enmienda del linaje** con su candidato, su certificación y su plan de retiro; (c) que un adaptador registrado la escriba en el sitio y una pantalla la lea, lo que exige una concesión que nombre un dominio de laboratorio. |
| **Recomendada** | Ninguna por parte de esta línea. **(b)** y **(c)** cambian lo que ve el residente y exigen autorización docente que no está concedida. |
| **Efecto** | Decide si la PaCO₂ del núcleo es observable para alguien o se queda como medición de desarrollo. |
| **Sin resolverla** | Nada ejecutable: lo que ve el residente **no cambió** y el valor del núcleo **no sustituye** al del motor en ninguna pantalla. |
| **Requisito** | Decisión docente y arquitectónica. Para **(b)**, una Enmienda del núcleo, que esta etapa **no abre**. |

### C-D31 · Qué mecanismos de una familia son comunes y cuáles de la enfermedad

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** El mandato avisa: «no traslades indiscriminadamente todas las constantes específicas de una enfermedad al núcleo». La cifra `C2` cuenta **qué falta** (observables con arribo declarado que el núcleo no reproduce exacto), no **qué se debe mover**. Y la cifra `C6` —dependencias heredadas retiradas— mide **ejecución**: de los 33 módulos raíz que `family_engine.py` importa, 13 los ejecutan las doce familias, y entre los «exclusivos» aparecen `language` (la capa de textos, que **no es fisiología**) y `preload_response` (mecanismo común que el núcleo ya tiene). |
| **Alternativas** | (a) clasificar los 33 módulos en fisiología de la enfermedad, mecanismo común y presentación, y volver a contar `C6` sobre la primera clase; (b) dejar `C6` como está, declarando que mide ejecución; (c) sustituir `C6` por otro criterio. |
| **Recomendada** | **(a)**, porque es la única que hace de `C6` una cifra de fisiología; pero la clasificación es justo la frontera que el mandato reserva. |
| **Efecto** | Decide si el sexto criterio informa de verdad sobre lo que se retira. Hoy apenas discrimina: ocho de las once retiran exactamente una dependencia. |
| **Sin resolverla** | Nada ejecutable: la cifra está publicada con su limitación y **sobreestima** en dos familias, nunca subestima. |
| **Requisito** | Decisión clínica y arquitectónica, módulo a módulo. |

**Quién decide.** Docente/arquitectónica: `C-D28`, `C-D30`, `C-D31`. Clínica: `C-D29`.
**Estado:** las cuatro abiertas. **Revisión docente de esta cola: cero.**

---

## Lo que la Fase 14 añade a `C-D28` y a `GI-D3` — **sin abrir ninguna decisión nueva**

**Fuente:** `docs/PHASE14_TRAUMA_FAMILY.md`; arneses `test_trauma_family.py` (25 pruebas),
`test_remaining_families_analysis.py` (9) y `test_gi_observables_reach.py` (10), verdes; deudas `TD-1100` y `TD-1101`.

Esta entrada **no es una decisión**: es la medición de la rama `phase-14-next-family` colocada bajo las decisiones que
**ya existen**. No abre una `C-D32` por ninguna de las dos.

### Para `C-D28` — cuál es la siguiente familia

`C-D28` mide la cola por los seis criterios del mandato y deja abierta la dirección de uno de ellos: como **coste** el
trauma queda fuera de la frontera, como **valor** entra. Medido ahora por un criterio **distinto** y ya publicado —la
compuerta de la secuencia única— la pregunta se estrecha mucho: al 2026-12-31 el banco tiene **doce** familias y
**once** adaptadores, así que las candidatas eran **dos**, y de esas dos la compuerta **acepta** al trauma (3 manejos
distinguibles, el máximo del banco, por encima de los 2 de `gi_bleed`) y **rechaza** al cólico renal (1 en sus dos
arribos). El trauma se integró; **el cólico renal es la única familia del banco que sigue sin adaptador**.

Esto **no resuelve `C-D28`**: la dirección del sexto criterio sigue sin fijarse y la cola de prioridades sigue
ordenada como está. Lo que cambia es que la pregunta «cuál sigue» ya no tiene dos candidatas sino **una**, y abrirla
exige o una segunda intervención que la sala distinga en el cólico renal, o una decisión docente sobre la compuerta.

### Para `GI-D3` — si la hemorragia digestiva declara ganancias ácido-base

**La decisión no cambia de naturaleza, pero cambia de tamaño, y conviene saberlo antes de tomarla.** `GI-D3` se
plantea como declarar **tres ganancias** que el perfil comprometido de la familia deja sin declarar. Medido sobre los
**once** adaptadores registrados, llamando:

* **diez** declaran la terna de P2K-2 con **exactamente los mismos tres números** —`deficit_to_acid_gain`
  0,16166666666666665 · `acid_clearance_tau_min` 120,0 · `acid_to_drive_gain` 2,0—;
* **`gi_bleed` es la única** que los deja en `None`;
* el candidato que el **propio núcleo** validó para los dos casos de GI (`clinical_core.acid_base.VALIDATION_CANDIDATE`,
  leído y no escrito) es **bit a bit** esa misma terna;
* el gas se **lee** en **25 de los 28** casos que los adaptadores declaran y se rechaza con `CoreInvariantError` en
  **exactamente los dos de GI** (el tercer rechazo es un arribo que no ancla: otra causa, que no se promedia con éstos).

De modo que la región de `GI-D3` **no es una región**: es un **punto**, y es un punto que **ya corre en diez
familias**. Declararlo movería **tres** campos del panel y ninguno más —de 9/12/15 a **12 / 15 / 15**—.

**Sigue siendo una decisión clínica y docente, y no se tomó.** El mismo número en otra familia sigue siendo una
elección **para ésta**; la declaración de estudio ya publicada dice qué deja `GI-D3` **fuera** (mecánica respiratoria
común, enlace hipoventilación → oxigenación); y el testigo ya construido dice de sí mismo, dentro del propio dato, que
**no es el gas del paciente**.

---

## Lo que la Fase 14 sí abre: tres decisiones de la familia del trauma

**Fuente:** `docs/PHASE14_TRAUMA_FAMILY.md`; arneses `test_trauma_family.py`, `test_remaining_families_analysis.py` y
`test_gi_observables_reach.py`, verdes; deudas `TD-1100` y `TD-1101`.

Las tres son **de esta integración** y están separadas a propósito de la sección anterior, que mide sobre decisiones
que ya existían y no abre ninguna. Ninguna de las tres ha sido revisada por una persona docente.

*[Nota de medición: el preámbulo de una sección evita a propósito las palabras que `test_trajectory_package.py` busca
para armar su paquete. Medido: una frase con esas palabras, puesta aquí, cae dentro del bloque de la entrada
**anterior** --`C-D31`-- porque el selector corta por entrada y no por sección, y la admitía por un texto que no es
suyo. Cada decisión dice en su propia fila lo que le toca.]*

### C-D32 · Dónde se sienta un arribo hipovolémico de trauma en la curva de precarga

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** La familia del trauma estrena el **déficit de volumen de llegada explícito** del núcleo —es la primera del banco que declara `Anchors.reference_preload_fraction`, y lo hace desde la cifra que su sala ya tenía escrita (`arrival_deficit` 0,14 y 0,16), que cierra en **700,0** y **800,0 mL** exactos—. Lo que **no** está identificado es dónde cae ese arribo en la curva de precarga: el punto comprometido del núcleo (`arrival_preload_fraction` 0,5, que el núcleo declara `PROVISIONAL`/`TBD`) da ~577 mL-eq de llenado, y a 145 mL/min una herida arterial lo vacía en **4 minutos**, mientras la sala llega al paro con un déficit del **50 %** (2500 mL). Las escalas son inconmensurables: GI pierde **2,5 mL/min** y el trauma **145**, un factor de **58**. |
| **Alternativas** | (a) elegir uno de los tres testigos declarados de `TRAUMA_ARRIVAL_PRELOAD_REGION` (`LOW`, `CENTER_REFERENCE`, `HIGH`); (b) declarar una referencia de euvolemia **por familia** en vez de por caso; (c) dejar la región abierta y el trauma en sombra sin punto elegido, como está hoy. |
| **Recomendada** | Ninguna por parte de esta línea: elegir el testigo **es** elegir una magnitud clínica, y es exactamente lo que el encargo prohíbe. Los tres están construidos, corridos y publicados con sus cifras. |
| **Efecto** | Grande y medible. Con torniquete al minuto 4 en `trauma_limb_hemorrhage_27m` el **arribo es idéntico en los tres** (sbp 96,0 · FC 86,1 · relleno 4,0 s · lactato 4,4 · Hb 10,2) y al minuto 4 la sistólica vale **0,3 / 83,5 / 95,4**: unos **95 mmHg** de separación. Los tres completan 60 minutos. |
| **Sin resolverla** | Nada ejecutable: `live = False`, ninguna pantalla lee esta familia y la puntuación no cambia. Lo que queda bloqueado es **afirmar** qué presión ve un paciente de trauma en el núcleo común. |
| **Requisito** | Decisión clínica. Es elegir una magnitud. |

### C-D33 · La compresión pulmonar del hemotórax no tiene escritor

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** Un hemotórax pierde sangre **y** comprime el pulmón, y son dos consecuencias distintas: así lo declara la propia fila `AMENDMENT_6_THORACIC` de la matriz de promoción. El escritor de la familia emite **un solo** flujo (`BloodProcess.WHOLE_BLOOD_LOSS`) y el **agua pulmonar no tiene escritor**, de modo que la SpO₂ del núcleo **no se mueve** con el drenaje torácico. Medido sobre `trauma_hemothorax_41m`. La fila decía «no como paciente completo: la familia `trauma` no tiene adaptador»; **la razón cambió y la respuesta no**, y la fila se reescribió para decir lo que hoy es cierto. |
| **Alternativas** | (a) un escritor de agua pulmonar en la capa de la familia, con la velocidad de reexpansión como magnitud nueva; (b) declarar que el mapeo cubre **la pérdida y no la compresión**, como limitación nombrada; (c) dejarlo como está. |
| **Recomendada** | Ninguna. **(a)** exige una magnitud que nadie ha fundamentado —la velocidad de reexpansión— y el residual torácico de la sala (0,55) ya dice que el control de la fuente y la recuperación posterior son **dos momentos**; **(b)** es lo que el registro hace hoy, sin llamarlo limitación aprobada. |
| **Efecto** | Clínico y enseñable: drenar un hemotórax reexpande el pulmón **sin** controlar la fuente, y hoy el núcleo no muestra ni una cosa ni la otra. |
| **Sin resolverla** | Nada ejecutable: la saturación que ve cualquiera sigue siendo la del motor heredado. |
| **Requisito** | Decisión clínica. **(a)** elige una magnitud; **(b)** no. |

### C-D34 · Si un arribo de trauma sin tratar debe detener la corrida del núcleo

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** Sin tratar, el núcleo **detiene** la corrida con «effective output reached zero while a pulse is present and no declared terminal transition applied (the collapse rule is off or its criterion is not met; threshold and dwell are TBD)» al minuto **5 / 13 / 22** (`trauma_limb_hemorrhage_27m`) y **9 / 26 / 47** (`trauma_hemothorax_41m`), para `LOW` / `CENTER_REFERENCE` / `HIGH`. Con drenaje al minuto 8 el hemotórax **no se salva: gana tiempo** —`LOW` cae igual al minuto 9, `CENTER_REFERENCE` pasa de 26 a **42** y `HIGH` **completa los 60**—, porque `RESIDUAL_AFTER_CONTROL["thoracic"] = 0,55` de la propia sala deja la fuente abierta. Y la razón de la detención no es la misma en los tres: `LOW` y `CENTER_REFERENCE` caen por gasto efectivo en cero y `HIGH` por la guarda del volumen compartido. Consecuencia aguas abajo, medida: `anchorable_by_the_development_rule` suma **dos** rechazos `UnresolvedBoundary` y `reachable_by_the_development_rule` sigue en **25** y no en 27, porque ese sondeo corre 5 minutos **sin tratar**. |
| **Alternativas** | (a) declarar la regla de colapso para esta familia, con su umbral y su permanencia —las dos `TBD` del propio mensaje—; (b) declarar que un arribo de trauma sin tratar **no** es un escenario que el núcleo represente, como limitación nombrada; (c) cambiar el sondeo de la regla de desarrollo para que trate antes de medir. |
| **Recomendada** | **(b)** o **(c)**, no **(a)**: la detención es **la enfermedad**, no un defecto, y declarar umbral y permanencia es elegir dos magnitudes. **(c)** es de arquitectura del arnés y no toca fisiología, pero cambia una cifra publicada. |
| **Efecto** | Decide si el trauma puede correr sin tratamiento en la regla de desarrollo, y si las dos cifras del nivel 2 cuentan a esta familia. |
| **Sin resolverla** | Nada ejecutable: las trayectorias **tratadas** completan sus 60 minutos en los tres testigos, que es el caso que una revisión docente miraría. |
| **Requisito** | **(a)** y **(b)**, decisión clínica; **(c)**, arquitectónica. |

**Quién decide.** Clínica: `C-D32`, `C-D33`, `C-D34` (a) y (b). Arquitectónica: `C-D34` (c).
**Estado:** las tres abiertas. **Revisión docente de estas tres: cero.**

## La llegada, el balance intravascular y la hemoglobina sobre una sola base (2027-01-01, `docs/PHASE17_GI_ARRIVAL_AND_INTRAVASCULAR_BALANCE.md`)

Las cuatro salen de resolver los apartados 9, 10 y 11 del mandato de continuidad nocturna sobre los dos pacientes de
hemorragia digestiva, y **ninguna pide una magnitud aislada**. Tres **cierran** la forma de filas que ya existían
—`C-D13`, `GI-D1` y `GI-D2`— sin aprobar ninguna cifra, y por eso van aquí con lo que ahora está medido en vez de
reescribir aquellas filas. Deudas `TD-3050` a `TD-3056`. **Ninguna persona docente ha revisado nada de esto.**

### C-D35 · Cuál de las tres cuentas de retención del cristaloide es la de esta familia, ahora que son tres

| Campo | |
|---|---|
| **Problema** | `C-D15` preguntaba por **dos** núcleos de retención. **[MEDIDO]** son **tres**, y la tercera es la que gobierna lo que el residente lee: el motor heredado diluye la hemoglobina 0,0006 g/dL por mL sin volumen y sin fuga, lo que implica una retención **permanente** del **39,3443 %** de cada litro sobre la mezcla de llegada de estos casos —**7,87 veces** la del estudio en sombra (5,0000 % asintótico) y **11,19 veces** la del punto ratificado (3,5164 %)—. Y las dos del núcleo, con la cantidad y la evolución identificadas por separado como el apartado 10 manda, **se mueven en direcciones opuestas**: el punto ratificado retiene 1,705 veces más al principio, 0,703 veces al final, y tarda 2,021 veces más en soltarlo. |
| **Alternativas** | (a) conservar las tres y exigir que todo estudio declare cuál ejecuta, que es lo que esta etapa hace; (b) alinear el estudio en sombra con el punto ratificado, que es la (b) de `C-D15`; (c) alinear **también** el heredado, que toca `family_engine.py`, un módulo sellado; (d) promediar. |
| **Recomendada** | **(a)** hasta que haya revisión docente. **(d)** queda **descartada por medición**: promediar los tres números del núcleo da una retención asintótica de 4,7759 % contra un punto medio de 4,2582 %, es decir una **cuarta formulación** que no es ninguna de las dos ni el punto entre ellas, porque `e(1−s)` no es lineal en `(e, s)`. **(b)** sigue con la objeción que `C-D15` le puso: movería el 5,00 % publicado de todos los informes de la Fase 9 sin revisión humana. **(c)** exige una sucesión de módulo sellado. **[DECISIÓN DE MODELADO]** |
| **Efecto** | Decide con qué cuenta se describe el volumen de esta familia. Hoy los **mismos dos pacientes** tienen dos retenciones a la vez según qué capa los mire, y ningún estudio puede traducir sus cifras a las del otro. |
| **Sin resolverla** | Nada ejecutable: esta línea es de sólo lectura y el árbol sigue ejecutando las dos del núcleo donde ya las ejecutaba. |
| **Requisito** | Revisión docente. La selección de trabajo de esta línea —el punto ratificado, porque es el único de los tres con evidencia publicada e identificada contra anclas docentes— es **provisional y de desarrollo**, y las otras dos quedan conservadas para sensibilidad. |

### C-D36 · Si las once magnitudes de un punto de desarrollo deben viajar juntas o pueden aplicarse a medias

| Campo | |
|---|---|
| **Problema** | `FD-RATE-17` dice que la tasa de sangrado «nunca es una coordenada independiente: es `c × escala` del punto ratificado, identificada JUNTO con la escala y el núcleo». **Nada en el repositorio lo hace cumplir**: `runtime_pressure_snapshot` expone `apply_profile`, `apply_writers` y `apply_interventions` como **tres** funciones separadas, y llamar a una sin las otras es silencioso. **[MEDIDO]** esta misma línea lo hizo sin darse cuenta —tasa del punto ratificado sobre la escala del punto comprometido— y obtuvo un paciente que se detiene en el minuto **74**; con la base entera llega al **291** y el horizonte publicado de 120 minutos es alcanzable. En crudo las dos tasas difieren **3,5883 veces**; normalizadas por su propia escala, **1,1087**. El error quedó conservado como control negativo (`rate_only=True`) en vez de borrado. |
| **Alternativas** | (a) una guarda que exija las tres funciones o ninguna; (b) una función única que aplique el punto entero y deje las tres como privadas; (c) declararlo como disciplina y no como guarda, que es lo que hay hoy. |
| **Recomendada** | **(b)**, y es **arquitectónica, no clínica**: no elige ninguna magnitud, no toca `clinical_core/` y no cambia ningún número de ningún paciente. **(c)** es lo que ya falló al menos una vez esta misma jornada, medido. |
| **Efecto** | Ninguno sobre ningún paciente. Impide una clase entera de medición falsa: hoy cualquier estudio puede publicar cifras de «la base ratificada» habiendo aplicado media. |
| **Sin resolverla** | Todo: la autoridad viva llama a las tres, siempre, y no está en duda. Lo que queda expuesto son los **estudios**. |
| **Requisito** | Decisión arquitectónica. `TD-3053`. |

### C-D37 · Si los dos casos de hemorragia digestiva declaran su propio volumen circulante

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** de las **siete** cantidades del apartado 10, los dos pacientes difieren hoy en **una sola**: la hemoglobina, y sólo porque sus concentraciones de llegada difieren. Sangre perdida (1076,50 mL), relleno transcapilar (196,59 mL), contenido eritrocitario (0,736078) y volumen neto (−879,91 mL) salen **idénticos al mililitro**, porque la tasa y el núcleo son de familia y **ningún caso declara su propio volumen circulante** (`D0`, fila 3: «la referencia euvolémica no la declara ningún caso»). Un varón de 57 años y una mujer de 72 no tienen la misma volemia, y hoy el modelo dice que sí. |
| **Alternativas** | (a) declarar el volumen circulante de cada caso; (b) declarar expresamente que la cuenta de volumen es de familia, como limitación nombrada; (c) derivarlo de peso y sexo, que el banco no declara. |
| **Recomendada** | **(b)** por ahora. **(a)** es escribir una magnitud clínica sobre dos pacientes concretos y el repositorio no tiene ancla para ninguno; **(c)** exige dos campos que el banco no trae y una fórmula que nadie ha aprobado. Es la mitad gemela de la mitad abierta de `C-D24`. |
| **Efecto** | Es el empate del criterio 4 del apartado 3: mientras no se resuelva, ninguna cuenta de volumen de esta familia es por paciente. |
| **Sin resolverla** | Todo: la hemoglobina sí distingue a los dos, y es la cantidad que el residente lee. |
| **Requisito** | Decisión clínica para **(a)** y **(c)**; docente para **(b)**. |

### C-D38 · Extender o no la autoridad viva de desarrollo de GI al canal del laboratorio

| Campo | |
|---|---|
| **Problema** | **[MEDIDO]** sobre la hemoglobina que el residente lee, **4 de las 6** pruebas causales del apartado 31 pasan: el núcleo la produce como concentración, sus entradas son el contenido y el volumen del estado compartido, sus consecuencias dependientes son coherentes y el sistema **falla explícitamente** cuando no puede producirla. Las dos que faltan son las dos que definen la sustitución —que sus lectores usen ese valor y que el heredado deje de gobernarlo— y las dos dependen de **una sola cosa que una medición no puede fabricar**. El destino paralelo **existe** (`laboratory_site`, `GI-D5` resuelta por (a)) y sigue sin escritor registrado y sin lector de la aplicación; la concesión viva nombra `sbp`, `dbp` y `map`, y sólo esos. |
| **Alternativas** | (a) una concesión versionada que extienda la autoridad al canal del laboratorio, con su alcance explícito; (b) declarar el canal no transferible, que es la (c) de `GI-D5`; (c) dejarlo donde está y seguir midiendo en sombra. |
| **Recomendada** | Ninguna todavía, **y la razón es que esta decisión no se puede tomar antes que `GI-D1` y `GI-D2`**: extender la autoridad pondría en la pantalla la caída de 0,10 g/dL en dos horas del núcleo en vez de la 1,08 del heredado, y eso cambia la gravedad que el residente lee del laboratorio. Lo que esta línea aporta es que la **forma** de las dos ya está resuelta —la respuesta por unidad emerge, y la caída del heredado no es alcanzable por el mecanismo del núcleo ni en el límite de la conservación— así que la decisión ya no espera a un ancla de magnitud para **empezar**. |
| **Efecto** | Es la única puerta que queda para que la hemoglobina sea un dominio efectivamente transferido. Sin ella, las otras cuatro pruebas causales ya están medidas y no sirven de nada. |
| **Sin resolverla** | Todo lo demás de esta línea está hecho: la cuenta, la selección, la descomposición y los controles negativos no dependen de ella. |
| **Requisito** | Decisión docente, con el alcance explícito y la dirección comprometida de antemano. **Esta línea no se la concede a sí misma.** |

**Quién decide.** Clínico/docente: `C-D35`, `C-D37`, `C-D38`. Arquitectónica: `C-D36`.
**Estado:** las cuatro abiertas. **Revisión docente de estas cuatro: cero.**
