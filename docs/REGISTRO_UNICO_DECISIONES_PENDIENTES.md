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

### C-D0 · La severidad de llegada de los dos casos

| Campo | |
|---|---|
| **Problema** | Los dos casos no declaran severidad de llegada: deuda 0, exceso de lactato 0, entrega = demanda, frecuencia intrínseca sin declarar. Cuatro hallazgos que leen esa deuda quedan clavados en su valor de llegada. **[MEDIDO]** |
| **Alternativas** | (a) declarar una de las parejas que `clinical_core.arrival_severity` ya certifica como clínicamente admisibles; (b) dejarlo sin declarar y declarar la limitación; (c) abrir una Enmienda del núcleo. |
| **Recomendada** | **(a)**: no inventa ningún número, usa el andamiaje que el propio núcleo construyó para esto, y la selección ya estaba identificada como decisión docente abierta desde 2026-10-29. **(c) no hace falta.** |
| **Efecto** | Afecta a **20/20** trayectorias. Con la pareja del punto medio e intrínseca 80, camino A del varón: FC 84 → 80, FR 26,0 → 24,0, lactato 4,40 → 3,97, relleno 5,0 → 4,55; sin reanimar, las tres empeoran. **[MEDIDO]** |
| **Sin resolverla** | Todo lo demás: la presión es coherente y no se reabre, el enrutado, el Trace, el currículo y las familias siguen. Lo único que bloquea es que cuatro variables del cuadro clínico de GI dejen de estar inertes. |
| **Requisito** | Tu elección de la pareja, con dos límites duros ya medidos: ninguna de las 42 combinaciones admisibles reproduce los 124 /min de llegada del varón (máximo 112,4), y con el exceso de lactato en el punto medio la mujer tratada cae a 14,9 /min de FR. Los dos acotan la región desde lados opuestos. |

### C-D1 · Frecuencia cardíaca

| Campo | |
|---|---|
| **Problema** | La FC no tiene camino por debajo de su valor de llegada: sube cuando la presión cae y no baja nunca. **[MEDIDO]** |
| **Alternativas** | (a) resolver C-D0 y nada más; (b) C-D0 **más** reabrir la ganancia cronotrópica, que es recertificación de Fase 2 (una Enmienda); (c) dejarla, declarado. |
| **Recomendada** | **(b)**, sabiendo que es la más cara. (a) sola no alcanza: ninguna severidad admisible llega a 124 /min, y aceptar 112 en un caso cuya historia dice 124 cambia al paciente. **[PUBLICADO]** hasta ~28–30 % de los pacientes con hemorragia no taquicardizan: una FC perfectamente calibrada no es el objetivo. |
| **Efecto** | **20/20** mueven la FC hoy; **19/20** sólo hacia arriba. Con (b), reanimar bien la bajaría. |
| **Sin resolverla** | Todo menos el realismo de la FC. La familia sigue coherente en presión, perfusión y hemoglobina. |
| **Requisito** | Es la única de las ocho que exige tocar una ganancia certificada del núcleo: Enmienda con su certificación integral, no un parámetro de la capa de Fase 3. |

### C-D2 · Frecuencia respiratoria

| Campo | |
|---|---|
| **Problema** | Inerte en 10/20 y casi inerte en el resto: en dos horas de deterioro grave sube 1,7 /min. **[MEDIDO]** |
| **Alternativas** | (a) resolver C-D0 y la FR se mueve sola en los dos sentidos; (b) ajustar `rr_per_lactate` o el piso ventilatorio; (c) dejarla, declarado. |
| **Recomendada** | **(a)**, y **no** tocar sus coeficientes. El mecanismo es correcto y ya trae su protección contra la bradipnea; lo que no tiene es entrada. **[PUBLICADO]** la validación de ATLS encontró que la FR sube **menos** de lo que ATLS supone: una FR muy reactiva sería el error contrario. |
| **Efecto** | Con C-D0 en el punto medio, varón tratado 26,0 → 24,0. **[MEDIDO]** |
| **Sin resolverla** | Todo; es dependiente de C-D0. |
| **Requisito** | **Tu decisión de la fracción de la taquipnea de llegada atribuible a la acidemia**: parte de ese 24 es dolor, anemia y ansiedad. Es lo que acota la región por arriba. |

### C-D3 · Saturación

| Campo | |
|---|---|
| **Problema** | Plana en 20/20: en hemorragia digestiva no hay agua pulmonar, así que el intercambio gaseoso no tiene de qué moverse. **[MEDIDO]** |
| **Alternativas** | (a) dejar el mecanismo y **declarar** la limitación; (b) hacer que responda a la entrega o a la hemoglobina. |
| **Recomendada** | **(a)**, sin reservas. **[PUBLICADO]** `CaO₂ = 1,34 · Hb · SaO₂ + 0,003 · PaO₂`: la saturación no describe el contenido, y una saturación normal no excluye hipoxia tisular en anemia grave. **(b) introduciría un error clínico** y borraría la enseñanza de que en este paciente la SpO₂ no informa. |
| **Efecto** | Ninguno sobre la fisiología: nada cambia en 20/20. Lo único que cambia es que la pantalla de revisión lo diga. |
| **Sin resolverla** | Todo. |
| **Requisito** | Sólo tu confirmación. **Es la decisión más barata y más clara de las ocho.** |

### C-D4 · Consciencia

| Campo | |
|---|---|
| **Problema** | Conviven **tres** lecturas que se contradicen; la que el residente ve es una escalera de presión que nunca pasa de «Somnoliento»; el estado neurológico compartido vale cero en las veinte. **[MEDIDO]** |
| **Alternativas** | (a) declarar **una sola** lectura —la de mecanismo— como la del encuentro y retirar la escalera heredada (es **E6**); (b) además, acoplar `F` a la entrega, que es una Enmienda del núcleo; (c) dejar las tres, declarado. |
| **Recomendada** | **(a) primero y (b) después, como dos decisiones separadas.** Hoy el daño no es que falte mecanismo: es que el residente ve la lectura menos defendible. Unificar no requiere fisiología nueva y cierra «PAM 45 y alerta». **[PUBLICADO]** el límite inferior de autorregulación va de 40 a 90 mmHg y se desplaza con la hipertensión crónica: una escalera por presión será siempre arbitraria. |
| **Efecto** | Unificar afecta a las **8** trayectorias que llegan a hipotensión grave y a **25 de 160** puntos de decisión; en 4 la sala dice «Alerta» donde el mecanismo dice «Arreactivo». Las otras 12 no cambian. **[MEDIDO]** |
| **Sin resolverla** | Todo menos la coherencia de lo que el residente lee del estado mental. El piloto ya la acota: tras la norepinefrina omite el estado mental del modelo anterior. |
| **Requisito** | (a) es capa de lectura y basta tu decisión. (b) exige fisiología nueva **y** resolver `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`, que sigue abierta: bajo soporte vasoconstrictor nadie ha decidido qué debe pasar. |

### C-D5 · Perfusión (relleno capilar)

| Campo | |
|---|---|
| **Problema** | El mecanismo es el correcto y la magnitud no: 1 L + 2 U mueven −0,30 s y 5–10 mcg/min de noradrenalina mueven +0,20 a +0,30 s. **[MEDIDO]** |
| **Alternativas** | (a) subir la ganancia del relleno; (b) revisar la respuesta del **gasto** a precarga frente a poscarga (+6,8 % por 1 L + 2 U, −6,9 % por 5 mcg/min), que es fisiología de la bomba; (c) dejarlo, declarado. |
| **Recomendada** | **(b), no (a).** (a) escala las dos ramas por igual y deja intacto el desbalance, que es el problema real. **Protege el signo:** que el relleno empeore con noradrenalina y mejore al suspenderla es correcto y es lo mejor del conjunto. |
| **Efecto** | Afecta a las que transfunden y a todas las que usan vasopresor. El relleno es la única variable que hoy diverge de la sala **en el sentido correcto**. |
| **Sin resolverla** | Todo; la dirección ya es correcta y sólo la magnitud está en duda. |
| **Requisito** | No hay ancla publicada por litro: la magnitud sería una decisión de modelado tuya, y la ganancia sigue `CANDIDATE`. |

### C-D6 · Control definitivo de la fuente

| Campo | |
|---|---|
| **Problema** | **20/20** terminan en la frontera con el sangrado activo; el inventario existe y el resangrado y la hemostasia incompleta no están implementados. **[MEDIDO]** |
| **Alternativas** | (a) no implementarlo y mantener la frontera; (b) hemostasia **completa** solamente; (c) hemostasia con **fracción residual y resangrado**. |
| **Recomendada** | **(c)**, pero **después** de C-D0 y C-D4. **[PUBLICADO]** hay anclas utilizables: resangrado ~12 % a tres días en úlceras de alto riesgo, < 10 % global con inhibidor de bomba, agrupada 8,94 %. **(b) sola sería peor que nada**: enseñaría que la endoscopia resuelve. |
| **Efecto** | Hoy 20/20 terminan igual. Con (c), aparecería la reevaluación tras el control, que es donde vive la mitad del razonamiento de manejo. |
| **Sin resolverla** | Todo lo demás, con la frontera de desarrollo declarada en su sitio. |
| **Requisito** | **Advertencia material:** la solicitud de control definitivo **es alcanzable hoy en la página viva** por la interconsulta de gastroenterología y **nunca fue revisada**. Si se implementa (c), esa puerta deja de ser frontera y pasa a ser fisiología: hay que revisarla antes. |

### C-D7 · La pérdida de sangre no depende de la presión

| Campo | |
|---|---|
| **Problema** | F (sistólica 99,7) y H (sistólica 83,6) pierden 134,6 mL idénticos al minuto 15. Es una **decisión de modelado**, no un defecto. **[MEDIDO]** |
| **Alternativas** | (a) declararlo como limitación vigente; (b) acoplar la pérdida a la presión. |
| **Recomendada** | **(a)** ahora, **(b)** sólo junto con C-D6. El acoplamiento cambia el significado de todas las trayectorias con vasopresor a la vez. **[PUBLICADO]** la guía europea de 2023 pone la hipotensión permisiva como estrategia por omisión hasta el control de la hemorragia, y la evidencia de daño del vasopresor es mecanicista, no de ensayos. |
| **Efecto** | Afecta al significado de las **8** trayectorias con vasopresor y volumen insuficiente. |
| **Sin resolverla** | Todo. |
| **Requisito** | No tiene magnitud publicada; depende de C-D6. |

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
