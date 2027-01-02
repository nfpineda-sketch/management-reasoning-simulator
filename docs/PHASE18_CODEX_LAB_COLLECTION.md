# Continuidad de GI — costura de toma de muestra (candidato de desarrollo)

Base de Claude: `9e0cc3a972c7c29ef0f15c3b2dc07ea651969c2f`, rama `phase-13-integration`.
Este trabajo se publica en `phase-18-codex-lab-substitution`, sin tocar la rama de demostración.

## Qué se implementó

`laboratory_route.collection.collect` es la costura ejecutable propuesta para la sucesión del colector. Consume la sesión sombra de **ese intento**, no una curva prefabricada. Pide su reproducción existente, exige coincidencia con el digesto y los derivados del minuto registrado (el arribo se reconstruye como minuto cero), y toma Hb y lactato del núcleo. No llama primero al colector heredado para corregir su número después. `basic_labs` comparte la Hb y conserva los demás campos de su fuente anterior, sin atribuirlos al núcleo. Paridad de los formatos de informe y decimales; no se eligió ninguna magnitud.

El resultado mantiene los relojes del motor: el número pertenece a la extracción y la cola del turno publica a su vencimiento. La procedencia de la muestra (intento, digesto, campo, minuto, fuente y dato crudo) queda en el resumen candidato, separado del resultado visible. Conocimiento permanece sin afirmar. Las pruebas usan la cola, el lector y las intervenciones reales mediante inyección **sólo durante el turno de prueba**; el colector de comparación de la sombra se mantiene original. La inyección global permanente sería incorrecta: alcanzaría también `legacy_adapter.snapshot`, confundiendo la medición del heredado con una segunda lectura del núcleo. La solución de producción debe pasar por una sucesión declarada con un punto de inserción explícito en la toma del examen, no un parche global.

Si falta el minuto, la sesión, la identidad del intento, hay huecos o el digesto discrepa, el colector candidato se niega sin escribir ni recuperar la cifra anterior. Un turno real rechazado por muestra obsoleta conserva el estado anterior completo. La gasometría permanece fuera de la transferencia: la PaCO2 sola no puede convertirse en autoridad sin los restantes componentes del panel ácido-base. Nunca se reclama como transferida.

## Evidencia focalizada

`test_gi_laboratory_collection.py`: 12 pruebas verdes en CPython 3.12.16. Ambos casos, minuto 0 y 20; centinelas en las variables heredadas; muestra pendiente durante una transfusión, publicación de la muestra original y nueva muestra distinta; intento ajeno, sesión ausente, minuto obsoleto, discrepancia del digesto y rechazo atómico del turno; gasometría no transferida. Se corrigió además un control negativo antiguo de `test_laboratory_write_site.py` que comparaba `None == None` al leer la clave en el resumen en vez del resultado.

## Límites y siguiente tarea

- No se realizó una sustitución en el encuentro servido. El módulo es sólo desarrollo y no concede autoridad. `COMMON_CORE_RUNTIME_AUTHORITY` sigue apagado. R2/R3/R4/R5 no se declaran cerrados ni se cambian los denominadores.
- No se modificó `family_engine.py`, `family_parser.py`, `clinical_core/`, datos de casos, concesiones, baselines, ni registros sellados. No se abrieron cuentas, ni se cambió el piloto o el despliegue.
- Para integrar: diseñar y probar sucesión del punto de toma del motor sellado; separar esa entrada del muestreo de comparación; conservar procedencia al publicar y en el Trace; probar sin vista previa y con la concesión explícita de desarrollo y salida degradada segura. Una transferencia requiere demostrar causalmente que los lectores reales y sus consecuencias usan el núcleo y el heredado ha dejado de gobernar el campo. No basta este ensayo focalizado.
- La revisión clínica/docente real sigue pendiente; no puede sustituirse por CI. Completar R4 y R5 sólo en desarrollo, manteniendo la frontera del piloto original y los conjuntos históricos. Antes de promover nada, contrastar las ramas de los otros agentes y las últimas cabezas remotas.

### Estado de verificación al guardar el checkpoint

12/12 focalizadas repetidas con Streamlit 1.66.0. La tanda anterior conjunta (ruta, sitio, aislamiento y 10 pruebas del candidato antes de añadir los dos controles negativos) dio 81/81. `run_regressions.py`: 56/56 activas, 10 retiradas. El selector pide los seis bloques, todos despachados; quedan por cerrar los bloques ampliados de censo, curricular, documentos/lectores. La referencia de CI es CPython 3.11.18; esta ejecución local usó 3.12.16. Se guarda este checkpoint **sólo en la rama experimental para continuidad**, no como candidato de integración verificado. Los resultados pendientes deben repetirse sobre el SHA publicado si el entorno se pierde; no promover ni fusionar hasta cerrarlos. Se programaron puntos de continuidad en la nube hasta el domingo.

## Segundo avance: encuentro transaccional de desarrollo

`laboratory_route.encounter.DevelopmentEncounter` abre una sesión de sombra de GI
con identidad propia y ejecuta el pipeline real de órdenes del encuentro sin
Streamlit. El punto opcional en `pilot_acceptance.Encounter._execute` no tiene
llamador en la aplicación; el camino ordinario continúa usando el ejecutor
sellado. En la sala de pruebas, se liga el mismo objeto de código del ejecutor
a un espacio de nombres privado con sólo la función de toma de muestra
sustituida. No hay monkeypatch global ni una segunda fórmula fisiológica. Se
exige el SHA-256 de la fuente sellada; cualquier cambio obliga a reconsiderar
este punto de extensión. Es **un adaptador de prueba transitorio**, no una
sucesión certificada del motor sellado.

Cada turno ocurre sobre una copia del encuentro, de su sesión de sombra y del
diario de especímenes. Se concilian identidad, valor, digest y tiempos de
extracción y entrega contra la cola real, el resultado publicado y su
historial; sólo entonces se acepta la copia. Ante una negativa se conserva el
encuentro previo y se detiene ese intento (sin fallback). El diario separa
resultados previamente publicados, la última lectura de cada estudio y lo que
el residente efectivamente conoce (no inferido). No se persiste el diario en
la aplicación ni se conecta aún al Management Trace.

### Medición sobre ambos pacientes: dos brazos, mismas órdenes

Orden: reevaluar a 20 min; hemoglobina y lactato más la transfusión ya declarada
de 2 U, reevaluar en 1 min; reevaluar en 35 min; volver a pedir ambos estudios,
reevaluar en 10 min. Ambas rutas llegan al minuto 66, con cuatro especímenes
del núcleo por paciente y sin huecos de sombra. La muestra y la entrega siguen
separadas por cinco minutos, aun cuando el tratamiento cambie al paciente.

| caso | toma → entrega | Hb núcleo / heredado (g/dL) | lactato núcleo / heredado (mmol/L) |
|---|---|---:|---:|
| GI 57m | 20 → 25 | 6,7 / 6,5 | 4,4 / 4,5 |
| GI 57m | 56 → 61 | 7,8 / 7,2 | 4,4 / 3,9 |
| GI 72f | 20 → 25 | 6,4 / 6,2 | 3,4 / 3,5 |
| GI 72f | 56 → 61 | 7,5 / 6,9 | 3,4 / 2,9 |

Las observaciones fuera del laboratorio son idénticas en los dos brazos.
La falta de movimiento del lactato del núcleo durante este curso es un
resultado, **no** una aprobación clínica ni una calibración, y no se
corrigió a mano. Tampoco se transfirió el gas (requiere coherencia del panel
completo). El alcance permanece experimental: no aumenta el numerador de
autoridad de la aplicación, no cierra R2/R3, no cierra R4 ni R5 y no cambia
`COMMON_CORE_RUNTIME_AUTHORITY` ni `demo-estable`. El siguiente paso es la
sucesión explícita de la frontera de extracción del motor (con sus lectores,
concesión, persistencia, y verificación de la aplicación), conservando los
controles de este experimento; no promover el mecanismo de enlace privado.

## Tercer avance: R4, dos encuentros reales hasta 240 minutos

Se reutiliza el horizonte de los desenlaces del control de la fuente. El
nuevo arnés `test_gi_development_source_control.py` corre órdenes de texto,
reanimación, consulta, espera, resultados y nuevas decisiones por el mismo
encuentro transaccional, sin romper la frontera del piloto en la aplicación.
No programa una hemostasia para obtener la figura: la contribución del núcleo
sólo aparece cuando el motor registra el procedimiento realizado. La paciente
de 72 años recibe después de la negativa logística otra orden de sangre
ya escrita en los caminos históricos, como intervención explícita de este
curso sintético, no una regla de rescate automatizada ni recomendación clínica.

| caso | consulta | control real | turnos hasta 240 min | pérdida final núcleo / contrafactual sin control (mL) |
|---|---:|---:|---:|---:|
| GI 57m | 15 | 75 | 10 | 226,50 / 600,00 |
| GI 72f | 15 | 120 | 11 | 327,75 / 600,00 |

Los dos llegan a 240 min con cuatro resultados entregados y cero huecos de
sombra. Las trayectorias de los contrafactuales son idénticas minuto a minuto
hasta el control (comparación de los digestos del estado); sólo se retira
el contribuidor de hemostasia en la reproducción de control. No se retocaron
los parámetros ni el archivo de casos. Esto demuestra una ruta de encuentro
más allá de la solicitud, en desarrollo; no constituye una alta, una
certificación de R4 en la aplicación, ni una revisión humana.

**Dependencia material de R2/R3.** En la mujer, la muestra del minuto 60
publica Hb 8,1 al minuto 65; la Hb del núcleo en el minuto 75 es 8,10.
El procedimiento se aplaza aun así con la Hb heredada de aproximadamente
6,8 y ausencia de sangre en curso. Son dos fuentes en la misma decisión
logística. El arnés compara el valor contemporáneo de cada motor contra
el umbral existente, además del valor de la muestra anterior. No deduce
la seguridad de sedar a partir de una Hb. Una futura sucesión de la frontera
logística debe consumir el estado del núcleo del minuto en que evalúa, no
un resultado antiguo ni el campo oculto de otro motor; no se puede hacer
eligiendo otro umbral para que los dos cursos cuadren. La ruta actual aún
no sustituye esa decisión ni el panel gasométrico. No se cambia el veredicto
de cierre de GI.

## Cuarto avance: dependencia de un resultado nuevo, no del nombre del estudio

Al repetir un estudio apareció otro defecto causal del heredado, no meramente
de representación. Secuencia reproducida en ambos pacientes de GI:

1. Hemoglobina extraída al 0, publicada al 5.
2. Lactato extraído al 5, publicado al 10.
3. Segunda hemoglobina al 6, entrega prevista al 11. Orden de sangre
   explícitamente retenida hasta ese resultado.
4. El heredado inicia la sangre al 7, aunque el resultado nuevo sigue
   pendiente. La sombra anterior reproduce esa ejecución sin registrar huecos,
   pese a que el resultado nuevo no había vuelto.

Se corrigió la ruta experimental sin modificar `family_engine.py`: el
adaptador privado filtra la lista de órdenes retenidas antes de invocar al
liberador original; exige la identidad de la muestra esperada, su entrega y
la coincidencia exacta del resultado con el historial. No borra el valor
previo de la pantalla, no adelanta ninguna extracción ni ejecución, y
**el tratamiento lo ejecuta el mismo código original**. El resto de las
esperas conserva su ruta. La unión al contribuidor del núcleo exige ahora el
recibo explícito del instante de ejecución cuando existe; `runtime_shadow`
lo verifica contra el historial y la ventana del turno. Un recibo inválido
no puede caer de vuelta en la inferencia basada en el nombre del estudio.

Resultado: la entrega del lactato al 10 no libera la orden; al 11 aparece
una sola orden ejecutada y un solo contribuidor del núcleo con comienzo al
11. Control de primera muestra: comienza al 5, que es su entrega. Los
controles negativos cambian la identidad, el estudio, los minutos y el
historial. El ámbito completo es el encuentro de desarrollo, **no**
una reparación activada del motor heredado sellado ni un nuevo aval clínico.
`runtime_shadow` retiene exactamente el camino anterior para recibos sin la
prueba explícita. La sucesión futura deberá declarar ambos puntos de
extensión (extracción y liberación condicionada) en lugar de publicar
el adaptador privado como motor de producción.

## Quinto avance: coordinador sucesor explícito y caminos R5

`laboratory_route/successor.py` reemplaza el enlace privado de funciones
por dos puertos declarados (toma de muestra y liberación condicionada). El
cuerpo sigue el coordinador sellado, con despacho exclusivo de GI. Una
prueba de AST comprueba que, dejando aparte el despacho y esos dos puertos,
no hay otra diferencia de instrucciones; con los lectores originales, dos
encuentros completos tienen resultados, estado y libro de órdenes iguales.
No se modificó el motor sellado.

R5: se ejecutaron diez caminos por cada uno de los dos pacientes, hasta el
minuto 120, con las instantáneas de desarrollo de presión y tono ya
declaradas. **10/10 series fisiológicas diferentes por paciente**, en
cada paciente con un mismo estado de llegada; comparación de los estados
por minuto, no de títulos, identificadores de órdenes o perfiles. B, D,
E y J son comparaciones contrafactuales de tiempo explícito: se reutilizan
exactamente las órdenes, dosis e intervalos existentes, pero no se afirma
que la hipotensión haya ocurrido ni que el vasopresor esté indicado en ese
momento. Los otros caminos conservan su condición original. Se emplea la
presión visible del encuentro de desarrollo (aún heredada), no la del
núcleo con autoridad. El paquete histórico permanece intacto; no se
declara R5 cerrado hasta que el sucesor de revisión sea auténtico y esté
ligado a la autoridad efectiva.

Verificación: 14 de encuentro y fuente, 4 de sucesión y 3 de independencia,
todas verdes. El primer intento de R5 sin las instantáneas del tono rehusó
el curso, como corresponde; se configuró explícitamente la combinación
existente, no se ocultó el hueco. Ninguna magnitud elegida ni cambio a la
demostración estable.

## Sexto avance: la logística del control de la fuente consume el núcleo

Un tercer puerto explícito (antes del paso de minuto) evalúa sólo un chequeo
de endoscopia que ya corresponde según el calendario existente. El paciente
de decisión está al minuto 74; el procedimiento, si la regla lo acepta,
termina al 75. Se usa el estado **contemporáneo del núcleo**, no el resultado
de laboratorio del minuto 60 ni un valor futuro. Se llama a la regla
logística existente sobre una vista privada de la Hb y PAS del núcleo.
Sólo salen de la vista los campos logísticos del procedimiento; el estado
fisiológico heredado no se reemplaza ni se recalcula en la vista. La regla
mantiene sus umbrales y su criterio de sangre pendiente, que sigue siendo un
hecho logístico. El minuto de decisión y el de completar se distinguen.

El replay parcial utiliza los recibos efectivamente generados hasta ese
momento y una copia de la sesión. **Cada digesto del minuto de decisión se
concilia con el replay definitivo del turno**; una discrepancia revierte
el turno entero. No se añade ninguna magnitud. La hemostasia en el núcleo
sigue derivando del procedimiento efectivamente completado.

| caso | PAS núcleo / heredada al 74 | Hb núcleo / heredada al 74 | control |
|---|---:|---:|---:|
| GI 57m | 126,12 / 114 | 8,358 / 7,134 | 75 |
| GI 72f | 140,45 / 124 | 8,101 / 6,834 | 75 |

Con el puerto anterior apagado la mujer era diferida; con él encendido
completa el procedimiento sin la transfusión adicional de rescate del
experimento previo. No es evidencia de que el procedimiento sea seguro:
el criterio de elegibilidad es el mismo criterio heredado, no una
recomendación clínica. Los controles de envenenamiento de las dos entradas
heredadas y del digesto provisional demuestran independencia y atomicidad.
Los dos encuentros llegan al minuto 240; quitar exclusivamente la
hemostasia reproduce los estados previos y cambia los posteriores.

El laboratorio docente reutiliza su página con una fábrica explícita de
encuentro y un lector de evidencia, sólo en el lanzamiento independiente
`laboratory_route/launch.py`; la fábrica normal no cambia. La compuerta del
laboratorio sigue siendo obligatoria. Los resultados pendientes no se
muestran, la disponibilidad no equivale a conocimiento, y el expediente
conserva las decisiones logísticas. No es la aplicación de residentes,
una nueva concesión, ni la transferencia de los campos restantes de GI.

## Séptimo avance: paquete de revisión reproducible, con lectura del núcleo

La comparación inicial de R5 usaba la presión del encuentro heredado para
evaluar las condiciones restantes. Se volvió a ejecutar los veinte caminos
leyendo exclusivamente la presión exacta del núcleo y **la misma función de
presentación/redondeo del laboratorio docente**. En el minuto cero la
pantalla todavía no presenta un panel integrado: las órdenes prescritas por
el guion son temporales y no se atribuye una lectura a la persona. Los demás
puntos guardan presión mostrada, minuto de decisión, minuto de respuesta,
digestos del estado y órdenes/recibos reales. El resultado permanece
**10/10 cursos distintos para cada paciente** (3 pruebas verdes).
El artefacto se genera desde una cabeza limpia:

```bash
python test_gi_paths_independent_candidate.py /ruta/nueva/review.json
```

El generador incorpora las veinte comparaciones R5 y dos encuentros R4 a
240 min, con escenario de replay, decisiones y resultados observados,
identidad del núcleo, árbol y plataforma. Rehúsa reescribir evidencia
existente o atribuir una ejecución a un árbol sucio. Es un conjunto de
candidatos para revisión, **no** el tercer sucesor sellado y aprobado de 3B.
La aplicación del piloto y la autoridad global continúan intactas.

La corrida final de este bloque dio 25 aprobadas (encuentro, sucesión,
control de fuente y caminos), dos aprobadas con la sesión docente y
AppTest de la página interactiva, y dos guardas del laboratorio existentes
verdes. La primera ejecución de la página detectó una clave de muestra
incorrecta; se corrigió para usar la constante del propio esquema y la
segunda ejecución pasó.

## Octavo avance: el paquete retiene resultados desfavorables

La primera generación del expediente falló porque **supuso** que la
endoscopia de los dos pacientes había ocurrido también con las instantáneas
ratificadas de presión y tono. La configuración del sexto avance no era la
misma. Con la configuración de la página docente, al minuto 74:

* el varón tiene PAS del núcleo 88,9863 frente a 114 del heredado;
  la endoscopia se difiere; se reevalúa con los intervalos ya declarados;
* la mujer tiene PAS del núcleo 99,0984 y Hb 8,1243 frente a Hb 6,834
  del heredado; completa al 75;
* dos unidades adicionales explícitamente ordenadas al varón luego de la
  negativa aumentan contenido pero no cruzan el umbral de presión antes de
  240; **no** se encubre la ausencia con una intervención ficticia;
* una trayectoria contrafactual separada usa el soporte de norepinefrina de
  5 mcg/min ya escrito en el camino B, después de la negativa. La PAS del
  núcleo al minuto 89 es 96,4520 y la regla actual acepta al 90. Esto
  demuestra una dependencia causal de la regla, no que esa intervención ni
  una presión aislada garanticen perfusión o seguridad para sedar.

Se conserva la misma regla logística sin ajustar su umbral. La revisión
contiene **24 recorridos**: veinte comparaciones independientes más cuatro
encuentros hasta 240 (dos hemostasias reales y dos aplazamientos al
horizonte). Cada desenlace declara su estado; en los aplazamientos queda
`completed_at: null` y no aparece el contribuidor de hemostasia. Ninguno
se etiqueta como manejo clínicamente correcto ni como validación.

Siguiente trabajo: llevar esta frontera sucesora al recorrido de desarrollo
de la aplicación bajo el registro real de concesiones, sin duplicarlo.
La autorización de desarrollo no equivale a revisión clínica. Debe
resolverse además el gas completo con el mecanismo común; encender P2K-2
tal cual no cierra la coherencia de aclaramiento. Los lectores restantes y
las dependencias ocultas del motor heredado siguen abiertos, en lugar de
aumentar el numerador oficial por este experimento. La demostración estable
se preserva.

## Evidencia archivada y punto de reanudación

El expediente se generó sobre el candidato limpio
`3ef71c1e0ae93dc8359154aaf2fd3250dec9aa5e`, árbol
`38d4462e00c67505f446a6000f15a57c595893cb`, con Python 3.12.16 y
glibc 2.41 (no el intérprete ni la imagen de referencia de CI). El
expediente lee la Enmienda 8 como `CERTIFIED`, digesto
`ddb546186e49dccb7dc151c05d7e74e8cfae4b372fb32d94e7e82ca24ddfaf5b`.
Es evidencia de desarrollo de ese candidato, no una nueva certificación
integral ni una medición histórica sellada reescrita.

Archivo: [PHASE18_GI_REVIEW_3ef71c1.json.gz](development_evidence/PHASE18_GI_REVIEW_3ef71c1.json.gz).
SHA-256 del JSON descomprimido:
`01da104e5191576ca14f2d9e9157b99d25704046740e468f649d0030d5a944ae`.
SHA-256 del archivo comprimido:
`60f5dc590a5a3c42d2e22765bb2773fd76972b1c74e834c1638df949e5c5d564`.
Reproducción desde el commit consignado, sin sobrescribir este expediente.

Verificación adicional: siete pruebas del R5 y los desenlaces R4 con
las instantáneas ratificadas, todas verdes; 56/56 regresiones activas en
el bloque del coordinador y el laboratorio. El numerador oficial de R2/R3
no se cambia: aún es necesario integrar la ruta en la autoridad de la
aplicación, no dar por sustituidos los otros dominios por estos recorridos.

## Noveno avance: el coordinador de GI llega a `app.py`

La sucesión deja de depender de un lanzador aparte. La entrada docente
existente de la aplicación admite un segundo modo explícito:
`MRS_CANDIDATE_LAB=gi-core`. El modo anterior (`on`) sigue siendo la
comparación original. Se conservan las trece condiciones de acceso: cuenta
individual con rol docente, proceso local, sin Secrets, sin piloto, sin
vista previa, sin autoridad viva ni entornos de revisión concurrentes,
casos del banco sin generación y un almacén fuera del repositorio. No es
un modo para Streamlit Cloud ni se activa en `demo-estable`.

Preparación local, además de la configuración de cuentas ya existente:

```sh
export MRS_CANDIDATE_LAB=gi-core
export MRS_PHASE3_SHADOW=shadow_compare
export MRS_OFFLINE_CASES=1
export MRS_CANDIDATE_LAB_STORE=/ruta/privada/fuera/del/repositorio
python -m streamlit run app.py
```

La ruta se abre exclusivamente por el puente de sombra declarado de
`pilot_acceptance`. Se comprueba el linaje **real** certificado al abrir y
antes de cada orden; un cambio de identidad o una negativa técnica no
publica un turno, no reinicia el caso en el motor anterior y no se interpreta
como desenlace clínico. Se conserva el último estado válido para inspección
pero se impide continuar y marcarlo como trayecto completo. El cambio de
modo tampoco migra silenciosamente un encuentro existente.

En esta ruta concreta, las muestras de laboratorio soportadas se leen del
núcleo en el momento de extracción y su identidad se conserva hasta la
publicación; los tratamientos retenidos se liberan sólo por su muestra
específica. El criterio existente de endoscopia lee la presión y la
hemoglobina del núcleo, sin modificar el umbral ni la duración. La tabla
clínica de laboratorio muestra resultados disponibles por muestra, no la
verdad fisiológica continuamente actualizada. La información que estaba
disponible al decidir queda en el expediente, sin inferir comprensión.
La tabla de comprobación de la hemostasia es evidencia para el docente,
no una nueva recomendación de manejo. El gas acoplado sigue explícitamente
fuera de la transferencia.

Esto constituye una **ruta ejecutable de desarrollo en la aplicación**,
no la concesión oficial de todos los dominios del encuentro del residente.
El motor heredado todavía integra otros campos y parte de las consecuencias
indirectas; `COMMON_CORE_RUNTIME_AUTHORITY` continúa en `False`. Los
requisitos históricos de cierre y el denominador oficial no se reescriben
para contar esta ruta como si fuera la autoridad del piloto. No se modifican
las fuentes del núcleo, el lector, las concesiones ni los registros sellados.
No hay validación clínica ni educativa ni se crea ninguna cuenta real en las
pruebas de la aplicación: sólo se sustituye el proveedor de cuenta por una
cuenta sintética que prueba el portón real de acceso.

### Siguiente corte de sustitución, sin esperar otra certificación

La lectura del coordinador muestra el punto que falta para que este
recorrido sea una sustitución integral y no coexistencia de motores:
`successor.execute` todavía llama `family_engine._minute` y `_surface`.
En el primero, el estado heredado de circulación se mueve con fluidos y
sangre; al inicio de la iteración también se lee la perfusión para contabilizar
recuperación. En el segundo, la presión local y la saturación preceden a la
escalera mental, y el relleno local precede a sus etiquetas y a la entrega
oculta. Escribir únicamente la presión publicada después de `_surface` no
retiraría esas dependencias. La exploración _POCUS_ usa asimismo
`_gi_bleed_pocus` con el índice heredado de circulación y la recuperación
hemostática, que no es una lectura directa de volumen intravascular.

El próximo corte debe separar el avance logístico y sus recibos del cálculo
fisiológico a cada minuto, entregar el estado del núcleo al lector **antes**
de toda consecuencia dependiente y conciliar los recibos del minuto con
los del curso final. No se asigna una nueva equivalencia a `circulation`,
ni se activa un panel de gases incompleto para obtener un numerador mayor.
Las trayectorias docentes y los controles falsadores de esta rama se pueden
seguir usando mientras se construye ese corte; no dependen de repetir la
certificación del núcleo activo para cada cambio de aplicación.

## Décimo avance: reloj causal de tratamiento y retiro de una dependencia

La ruta de la aplicación reveló dos defectos adicionales. No eran parámetros
ni cambios de certificación:

1. Con la orden compuesta `Reassess in 20 minutes. Order a hemoglobin and
   wait for the result, then transfuse 2 units of packed red cells.`, la
   muestra estaba publicada al minuto **5**, pero la cola registraba el
   tratamiento recién al minuto **20**. El sucesor conserva el lector y el
   ejecutor de tratamientos, y registra las esperas de las muestras bajo su
   propiedad antes de avanzar el reloj. La liberación usa el recibo de esa
   muestra y su historia, incluso si viene dentro de un turno largo. En
   ambos pacientes el contribuidor de sangre empieza ahora al minuto **5**;
   al minuto 20 hay sangre efectivamente entregada, en contraste con cero
   de la ruta heredada bajo esa misma orden. Las esperas de otros estudios
   siguen en el puerto original; la equivalencia estructural del sucesor
   sin los puertos opcionales permanece exigida. La pantalla muestra por
   separado la espera, la identidad de muestra y la ejecución real.
2. Al envenenar el colector heredado en la aplicación, la orden se negaba
   aun cuando el colector de la muestra ya no lo usaba: `legacy_snapshot`
   recalcula **lactato** como parte de la comparación. En la ruta GI docente
   certificada se retira esa dependencia de comparación, no se oculta su
   error: se declara `NOT_PERFORMED_GI_APPLICATION_ROUTE`, y no se inventa
   ningún valor de coincidencia. Los modos de comparación y las sesiones
   cabeza de investigación conservan la instantánea heredada y su negativa
   si falla. El control negativo de la pantalla prohíbe llamar al colector
   heredado para las muestras de su propiedad; ahora transcurre, conserva el
   resultado anterior, espera la muestra exacta y ejecuta una sola vez.

Los dos cambios son de logística y responsabilidad de lectura, no de la
magnitud fisiológica. No eliminan `family_engine._minute` ni `_surface`,
no conceden gases, ni sustituyen el resto de los lectores del encuentro.
Los resultados de revisión viejos siguen identificados por su árbol: no se
modifican sus bytes para que parezcan producidos con este reloj sucesor.

Verificación del noveno avance (`aa4198d`): los dos AppTest de `app.py`
hasta 240 min verdes, 116 pruebas del bloque de censo y entorno, 56/56
regresiones y los controles de aislamiento focalizados. En el décimo avance,
19 pruebas del coordinador y del encuentro después de preservar también los
identificadores de orden del `Watch`; las dos pruebas adicionales de la
aplicación pasan, incluida la negativa del colector antiguo. Esta evidencia
es focalizada y se ejecutó con CPython 3.12.16, no es certificación de CI en
el entorno de referencia. El barrido completo del nuevo recorrido sigue
siendo una comprobación distinta del candidato anterior.

El corte siguiente incluye además `family_engine.advance_clinical_time`:
`app.py` lo llama para actividades clínicas que consumen tiempo, y su bucle
invoca el liberador heredado directamente. No se ha sustituido esa ruta
normal. Debe compartir los mismos puertos transaccionales del espécimen y
los recibos del reloj, sin inventar una orden de reevaluación del residente
para representar una actividad de la interfaz. Esto es trabajo ejecutable
de integración, no una nueva decisión de magnitud clínica.

## Undécimo avance: reloj de actividad clínica no prescriptiva

El laboratorio docente GI dentro de `app.py` dispone ahora de una ruta
transaccional para el tiempo dedicado a revisar información. No envía el
nombre de la actividad al lector de órdenes. El intervalo consume tiempo
fisiológico, entrega las muestras y ejecuta las órdenes efectivamente
pendientes mediante el mismo puerto de espécimen de los turnos de órdenes.
Una actividad no se añade a la lista de decisiones ni incrementa su contador;
se registra en una lista separada. El registro no inventa exploraciones,
respuestas del paciente o razonamiento del residente. Los datos siguen siendo
de un laboratorio docente, no el Management Trace del piloto.

La misma comprobación de elegibilidad de hemostasia, incluida la conciliación
del digesto del estado anticipado contra el curso final, se aplica cuando
la espera ocurre en una actividad no prescriptiva. En ambos pacientes,
solicitar hemoglobina y retener sangre hasta que llegue conserva la muestra
pendiente al minuto 4 y empieza el único contribuidor de sangre al minuto 5,
aunque la siguiente actividad sea revisar la historia. En la mujer, la
hemostasia al minuto 75 también se alcanza con el nuevo reloj de actividad.
Se rechaza y descarta el intervalo entero si falla el puerto tras avanzar
la copia privada. La ruta ordinaria sellada y la demostración no se editan.

Límite: se completa un cruce logístico real de la aplicación docente; no se
afirma que `_minute` y `_surface` hayan dejado de calcular fisiología heredada.
Tampoco se cambia el reloj de los residentes, se concede un dominio adicional
en producción, se completa el acoplamiento de gases, ni se cierra GI. El
siguiente corte sigue siendo separar minuto logístico y evolución intravascular
y neuronal, con el estado del núcleo antes de los lectores dependientes.

Evidencia del undécimo avance en CPython 3.12.16: 30/30 pruebas del
coordinador, el encuentro y el control de fuente; 2/2 controles de
equivalencia entre actividad y reevaluación en igualdad de duración
y recibos; una prueba de la pantalla real de `app.py` en verde con el
punto de entrada antiguo del reloj deliberadamente envenenado. El
barrido amplio, las regresiones y los documentos derivados se lanzaron
por separado: no se contabilizan como terminados hasta leer sus resultados.

El ejecutor de regresiones cerró **56/56 activas**, 10 retiradas. Se conserva
la exigencia de comprobación de derivados; este checkpoint no es promoción.

El barrido ampliado del laboratorio cerró con **78 aprobadas, 3
deseleccionadas** (los recorridos largos ya se habían comprobado en el
candidato anterior; no se emplea este conteo como certificación). El
control de pantalla de la actividad también guarda y vuelve a leer el
archivo de evidencia: sobreviven los recibos exactos y la actividad sin
sumarse a las decisiones. El resultado del generador global de derivados
sigue pendiente; no se declara una comprobación integral nueva.

### Duodécimo avance: sucesión del minuto de hemoglobina

En la ruta estricta docente `gi-core`, cada minuto obtiene la Hb de sus
dos fronteras temporales del núcleo común certificado, por el mismo replay
de recibos que genera las muestras. No se llama a `family_engine._minute`
ni se aplica hemodilución por litro, incremento fijo por unidad, pérdida por
minuto ni el recorte de Hb del heredado. El campo compatible de Hb queda
escrito **antes** de que los lectores de la superficie lo consuman.
Se mantienen las reglas existentes de sobrecarga y recuperación: la primera
lee la Hb del principio del minuto, la segunda del final. Es una elección de
orden temporal explícita del candidato, no una nueva magnitud ni garantía
de equivalencia clínica con el valor intermedio artificial retirado.

El coordinador del turno y el de actividad comparten el mismo puerto. Un
prefijo se reutiliza sólo cuando sus recibos y ajustes no cambian; la
disponibilidad real de una muestra invalida el prefijo si libera tratamiento.
La hemostasia sigue naciendo exclusivamente de la ejecución de la logística.
El puerto reconcilia cada frontera consumida con el curso final, incluida
la identidad del estado y la Hb exacta. Ante una diferencia, no se publica
ningún cambio del encuentro. El archivo docente guarda los recibos de los
minutos; no son muestras nuevas ni información disponible al residente.

La sucesión estática conserva la proyección GI de las demás operaciones
del minuto sellado. Una prueba compara los árboles sintácticos retirando
sólo los siete cambios enumerados de la Hb y el puerto de control de fuente.
No constituye un nuevo motor fisiológico común: es una transición de la ruta
de desarrollo; circulación, recuperación mental, superficie, arresto y
otros lectores todavía conservan dependencias del heredado. Ningún
parámetro nuevo, registro certificado, bandera de autoridad global,
encuentro ordinario ni demostración estable se modifica.

### Decimotercer avance: lector causal de perfusión para recuperación

El reloj de recuperación del heredado ya no lee sus tres signos calculados
del monitor: en la ruta docente estricta recibe la presión sistólica, la
SpO₂ y el tiempo de relleno capilar de la frontera inicial del minuto del
núcleo. Se reutiliza la función de elegibilidad publicada, con sus
desigualdades y demora intactas; no se añade una constante ni se equipara
al mecanismo común de consciencia. Sin pulso no se acumula recuperación;
con pulso y un dato necesario ausente se rechaza la transacción, en vez de
inventar un valor normal. Esta transferencia es de insumos causales a un
lector todavía heredado, no una promoción de la autoridad neuronal.

Cada recibo de Hb conserva además las tres lecturas, el pulso y el veredicto
de elegibilidad. El contador y el estado de recuperación inicial y final se
concilian al avanzar el minuto; los insumos se verifican otra vez contra el
curso asentado. La prueba negativa altera el contador y demuestra que el
encuentro no avanza. Otra prueba mantiene fijo el monitor heredado y cambia
sólo la elegibilidad suministrada: el reloj toma los dos caminos respectivos.
Las fronteras de recuperación dependen de cifras sin redondear: el cambio
de criterio temporal respecto del monitor redondeado se deja explícito y
es exclusivo de desarrollo. No es validación clínica o educativa.

Testigos de 105 minutos por la ruta de órdenes real (volumen, consulta,
espera, laboratorio y otra espera): 105/105 recibos por paciente; Hb final
8,25152 y 8,13242 g/dL; el primero difiere la hemostasia y el segundo la
ejecuta en el minuto 75. En ambos hay **cero** minutos que satisfagan la
conjunción de recuperación y el contador final sigue en cero. Esto demuestra
el cableado y su procedencia, no demuestra recuperación positiva en estos
dos cursos. El control positivo independiente modifica sólo la entrada
del predicado para comprobar que el lector no es vacuo.

### Decimocuarto avance: sustitución efectiva de presión y relleno en el encuentro

El modo docente explícito usa ahora una proyección GI de `_surface` que
recibe del núcleo las cuatro cantidades `sbp`, `dbp`, `map` y
`crt_s`. No ejecuta la superficie sellada para después sobreescribirla,
no calcula la presión a partir de circulación, vasopresores o sedación
heredados, no recalcula PAM desde sistólica y diastólica redondeadas y
no recorta el relleno. Los valores reales del núcleo quedan disponibles
para los lectores del encuentro antes de que el reloj compruebe los
eventos y el retorno; el panel docente sigue formateando su propio
lector. Los otros mecanismos, incluido el cálculo heredado de FC, FR,
carga respiratoria, SpO₂, palabras de consciencia y entrega oculta,
mantienen sus lectores anteriores. Las etiquetas de perfusión se derivan
del relleno exacto por la regla existente, no son una adopción clínica
nueva. No se retiran todavía esos mecanismos.

La regla de alcance es explícita: una ausencia de lectura o conflicto
pulso/arresto rehúsa la operación, sin pintar un valor ni inventar
una muerte. Cada minuto, incluida una actualización de superficie sin
tiempo transcurrido, guarda el digesto y las cuatro lecturas. El final
asentado debe reproducirlos exactamente; el estado del encuentro no
puede alterarlos tras esa lectura. Los controles negativos sustituyen
una PAM y comprueban que el turno completo no se publica. La comparación
sintáctica mantiene la proyección GI de la superficie fuera de los
puntos de sustitución explícitos. La prueba de ambos pacientes envenena
tanto el minuto como la superficie anteriores: el camino estricto
sigue funcionando por los puertos de desarrollo.

Evidencia de la sucesión anterior: la verificación de pantalla ampliada,
sobre el candidato decimotercero, cerró 3/3 pruebas, incluidos los dos
encuentros de 240 min con archivo. Los archivos del candidato de Hb
previo también contienen 480/480 coincidencias de digestos; el primer
test del archivo había desplazado la enumeración una posición suponiendo
incorrectamente que las filas visibles empezaban en cero. Corregida la
comparación por identidad de minuto, no por posición.

El código del núcleo y la demostración estable no se modifican. Las
pruebas largas del nuevo candidato se contabilizan sólo al terminar.
Una orden ordinaria de monitorización aún rehúsa por el hueco de mapeo
`monitoring`; queda registrado aunque el código sellado declara que
el monitor observa y no trata. No se elimina esa guarda para simular
una integración completa.

El recorrido largo del decimocuarto avance cerró **3/3** en CPython
3.12.16: ambos encuentros de 240 minutos desde `app.py` y la actividad
no prescriptiva. Cada archivo reconcilia 240 límites de Hb y 240
superficies con las filas de su propio replay; quedan verificados los
valores finales del estado del encuentro, no sólo los del monitor.
La versión sellada del minuto y de la superficie se envenenó
deliberadamente durante ambos recorridos. Los 44 tests focalizados
cerraron verdes antes de ese recorrido.

### Decimoquinto avance: monitorización como logística, no tratamiento

El código sellado declara que el monitor observa y no trata; aun así el
replay deja un hueco de mapeo por esa orden. En el modo docente, el
clasificador conserva **los dos registros de huecos** (sesión y corredor)
y permite avanzar exclusivamente cuando el hueco exacto se ata a un
recibo real de monitorización cuyo tipo, operación, duración y texto
coinciden con el contrato sellado. El prefijo temporal puede reconocer
provisionalmente el mismo recibo, porque el ejecutor retira las etiquetas
del libro de órdenes antes de ejecutarlo: la transacción final exige el
identificador verdadero del libro. No se clasifica como fisiología, no
se borra el hueco, no se aceptan órdenes fisiológicas no representadas.
Se comprueban también las repeticiones que el censo de huecos deduplica.

Dos controles con las llegadas del banco: colocar el monitor consume dos
minutos y queda registrado; frente a una espera de dos minutos, los dos
replays fisiológicos son idénticos. La recogida de sangre posterior
funciona sin retirar el hueco. Un recibo ausente y un hueco de ventilación
añadido se rehúsan. La pantalla real permite monitorizar y solicitar
la muestra; muestra expresamente que observar no es tratar.
Pruebas de estas tres rutas: **3/3**. Sin nueva magnitud, interfaz de
paciente ordinario, concesión global, modificación de núcleo ni piloto.

### Decimosexto avance: pulso, ventilación y oxigenación numéricas

A las cuatro cifras anteriores se suman FC del monitor, FR y SpO₂. Esa
superficie no calcula la respuesta cronotrópica del heredado ni el
incremento respiratorio por circulación, ni el aumento aritmético de
SpO₂ por oxígeno; los tres valores exactos proceden del núcleo. Se
conserva separado el pulso y la frecuencia de monitor en el recibo;
si difieren, esta ruta GI no presume cuál debe gobernar los lectores
heredados y rehúsa el estado. La nueva frontera de respiración no
simula los efectos aún ausentes de ventilación asistida, sobrecarga
transfusional activa ni depresión respiratoria por analgesia. Si
aparecen se pausa el encuentro, nombrando la causa; no se pierde un
mecanismo ni se inventa una equivalencia. El trabajo respiratorio
cualitativo, la palabra de consciencia y la lectura de POCUS siguen
siendo mecanismos/lectores pendientes; la recuperación de la
hemostasia aún contribuye al POCUS, por lo que no se retira de allí.

El mismo control de procedencia de presión/relleno ahora reconcilia
siete campos del encuentro y ambos canales de frecuencia. Se actualiza
la comprobación sintáctica de la proyección, no se quitan las
protecciones. En un curso real de órdenes sobre el varón, monitor,
oxígeno por cánula, norepinefrina y sangre: 24 minutos asentados,
frecuencia 124,0061/min, FR 26,00395/min y SpO₂ 99,4 % al final. Son
magnitudes del candidato, no prescripciones ni aprobación clínica.

### Decimoséptimo avance: R4/R5 vuelven a ejecutar la sustitución

Los veinte candidatos R5 (diez por paciente) alcanzan de nuevo el horizonte
y cada paciente tiene diez series de estado distintas, ahora también bajo
`require_certified`, `core_source_control` y `core_hb_minute`. La prueba
envenena el minuto y la superficie heredados, exige un recibo del núcleo
por minuto de Hb, cobertura de todas las superficies y coincidencia del
estado final; no basta el digest de un curso en sombra. Los umbrales y
órdenes de cada camino se conservan. En las decisiones condicionales, las
cifras internas del encuentro deben coincidir exactamente con el derivado;
la comparación con el panel normaliza solamente mediante su propia función
de presentación, como lo hacía el camino existente. No se tolera una
diferencia física.

R4: **tres de cuatro** recorridos alcanzan los 240 minutos con el mismo
ejecutor: varón sin apoyo adicional (diferido), varón con apoyo de presión
(procedimiento minuto 90) y mujer (minuto 75). El camino del varón con
sangre adicional ahora se **rehúsa** por
`GI_CORE_SURFACE_TRANSFUSION_OVERLOAD_UNRESOLVED`: esa complicación aún no
está representada por la superficie del núcleo y no se la borra del
denominador ni se retoca el tratamiento. Se prueba que la transacción
rehusada deja intactos el estado y las decisiones ya comprometidas. El
generador del paquete candidato informa la frontera real, el motivo y la
orden rehusada y conserva el curso parcial. No se afirma que las cuatro
trayectorias se completaron.

En el candidato anterior `f068b83a`, las cuatro pruebas que recorren
`app.py` (ambos encuentros de 240 minutos, actividad no prescriptiva y
monitorización) pasan en 229,36 s. Las pruebas nuevas son evidencia de
desarrollo, no revisión clínica ni sucesión sellada del conjunto histórico
de 3B. R2/R3 completos todavía requieren los otros dominios y R4 el
mecanismo de sobrecarga; R5 se demuestra sobre el paquete candidato, no
se muta el histórico.

### Decimoctavo avance: categoría de consciencia gobernada por el núcleo

El núcleo ya publica `consciousness_level` en las dos llegadas GI. En una
sonda de cuatro tiempos por paciente y por condición (sin manejo / con
volumen y solicitud de control de fuente), las 16 palabras del encuentro
coincidieron con las 16 categorías traducidas del núcleo. Esto no
demuestra equivalencia clínica. La ruta estrictamente docente adopta
**la traducción candidata ya declarada** en `consciousness_reading`,
junto con el índice, la categoría y la decisión abierta `C-D4`; no
introduce corte ni término nuevo. Una categoría ausente o inválida
rehúsa el turno. También se rehúsa sedación que cambie la palabra o FR,
mientras no haya una representación equivalente en el núcleo.

El antiguo contador de recuperación y la escalera por presión/SpO₂
dejan de ejecutarse en esta ruta. Un control sintético mantiene la
misma presión, relleno y SpO₂ y aplica las categorías 0,2,3,0,1:
el encuentro debe seguir al núcleo, incluida la recuperación y la
recaída, no a la escalera anterior. La guarda de sucesión exige que
los campos del contador no se modifiquen; la reconciliación verifica
la palabra al igual que los siete signos numéricos, contra el replay
asentado. Una palabra corrupta o modificación del reloj retirado
impide comprometer estado y decisiones. El recibo conserva explícito
`legacy_recovery_clock_calculated: False`. Ninguna afirmación de
equivalencia clínica ni concesión global se deriva de la prueba.

Pruebas focalizadas: **40/40** con CPython 3.12.16. La proyección de
fuentes selladas conserva todas las ramas restantes y comprueba
explícitamente la retirada de la aritmética/lectores de consciencia.

Reejecución estricta de R4/R5: **6/6 pruebas**, 104,37 s. Conserva las
20 series independientes, los tres encuentros completos y el rehúso de
sobrecarga, también tras transferir la consciencia.

### Decimonoveno avance: volumen intravascular gobierna la carga circulatoria

Después de `dcb1b495`: 4/4 pruebas desde la aplicación (264,70 s),
56/56 regresiones activas y 46/46 del censo/grafo (219,15 s), sin vista
previa. Ésa es evidencia del candidato de consciencia, no de este cambio.

El sucesor retira de la ruta docente el cálculo hereditario de circulación
por cristaloide, sangre, fuga, sangrado y el recorte del indicador. En cada
límite de minuto usa `legacy_load_from_core_volume`, la inversa ya
declarada de `LEGACY_ML_PER_CIRCULATION_UNIT`, sobre `CoreState.V`.
La carga circulatoria se obtiene del mismo replay que Hb, no de una
simulación adicional. Antes y después del minuto se verifica la igualdad
exacta con el estado del encuentro. También la verifica la superficie
y la reconciliación final del turno. El recibo lleva ambos volúmenes y
cargas, junto con `legacy_circulation_calculated: False`.
No se recorta la carga a [.25, 1.9]: por ejemplo el varón no tratado
a 240 min da 2,858 en el candidato del núcleo frente a 1,72 en el
heredado. No se impone que una lectura produzca la cifra de la otra.

Dos lectores reales del encuentro: POCUS (IVC) recibe esa carga al
solicitar la ecografía, y trabajo respiratorio conserva su descriptor
y reloj de agotamiento ya declarados, pero su carga procede de V.
Comparación paciente a paciente en la sonda de 35 min, usando sólo
órdenes ya existentes: carga sin intervención 1,35247 y con sangre
0,65678, con IVC menos colapsable en los dos casos; los descriptores
respiratorios se separan. No es nueva validación clínica ni se eligieron
constantes. La palabra del esfuerzo sigue siendo un lector cualitativo
con la interpretación circulatoria provisional `S-3/TD-453`; la
contracción LV del POCUS aún depende de la recuperación de hemostasia
heredada y el agotamiento respiratorio aún no es un mecanismo del núcleo.
La sobrecarga transfusional y ventilación asistida siguen rehusadas.

Verificación focalizada: **41/41**, más **2/2** de POCUS/carga
respiratoria en las dos llegadas. Las guardas conservan la proyección
sellada restante, demuestran que no se lee el valor de circulación
heredado y ejercen una corrupción del volumen que impide comprometer
el turno. Ningún despliegue ni cambio de autoridad global.

R4/R5 reejecutados: **6/6** pruebas (104,89 s), los mismos 20
cursos independientes y tres de cuatro recorridos completos; la
complicación sin representación sigue siendo un rehúso real.

### Vigésimo avance: glucosa del encuentro y lectura capilar

Sobre `ccbe44e9`, la prueba de la aplicación completó **4/4** (225,07 s)
incluyendo ambos encuentros largos. Esa verificación corresponde al
candidato de volumen.

La glucemia de llegada y a 61 minutos ya coincide con el estado común:
118 mg/dL y 130 mg/dL, respectivamente. El sucesor ahora toma los
límites de `CoreState.glucose` y retira la aritmética/clamp de glucosa
heredada; mantiene el redondeo del lector. El recibo de minuto identifica
ambos límites con el mismo digest de estado, e impide una alteración
de la carga antes o después de comprometer la transacción. El resultado
capilar no existe antes de pedirlo: solicitado al minuto 10, se recoge
al 10 y está disponible al 11, y su valor coincide con la lectura
del núcleo en ambas llegadas. El aporte de glucosa no mapeado se
rehúsa con `CORE_SESSION_HAS_UNRESOLVED_GAPS` y no cambia el estado
ni decisiones previas. No se presupone que el tratamiento se hubiera
aplicado por el solo hecho de que el lector lo entendió.

**44 + 3 pruebas focalizadas** (incluidas las dos lecturas capilares
y la negativa de tratamiento no soportado). Sigue pendiente representar
el tratamiento de glucosa en GI, no se usa el heredado de contrabando.
El panel de gas sigue íntegramente diferenciado: existe
`with_acid_base` como adaptador candidato y una sonda del gas, pero el
perfil efectivamente usado por esta ruta aún no declara esa vía, y
la PaO2 y la diferencia arterial/venosa deben reconciliarse como panel,
no sólo reemplazar una cifra. Estos campos no cuentan como transferidos.

La nueva sustitución conserva las **6/6** pruebas R4/R5 (85,44 s).
No se transfiere la autoridad por una suma de tests: el denominador
conserva la trayectoria de sobrecarga rehusada.

### Phase 19 — actual arterial panel (candidate, January 2)

The opt-in strict encounter `core_gas_panel=True` opens the same bound pressure/tone adapter with the already declared `with_acid_base` copy. It is the actual evolving replay (not the laboratory's independent acid-base witness). At collection, the replay digest, pH, bicarbonate, PaCO2, saturation and oxygen setting belong to one minute; PaO2 and P/F are explicitly the common curve inverse, not separately measured tensions. On the saturation plateau both are unavailable. The existing specimen journal freezes the entire raw/display panel and keeps draw, release and knowledge separate. The VBG is refused in this mode: no arterial-to-venous conversion has been declared. The old configuration remains unchanged.

Measured on the two real case templates: arrival ABG 7.37/31/17.3 and 7.40/33/19.8; saturation 97/96, FiO2 21%; the inverse gives PaO2 91/82 (rounded), not a claim that the authored PaO2 is reproduced. Two draws per case, with transfusion between draws, reconcile against the settled replay. Controls prevent calls to the legacy gas collector, freeze the specimen across treatment, check acid-base relation, and prove the VBG refusal and saturation-plateau behavior. 13 focal tests passed (arterial panel and successor). No clinical approval, no runtime grant, no change to the stable demonstration.

### Phase 19 — ordinary application handoff, recovery-clock retirement and support boundaries

**Ordinary application development:** `MRS_GI_ORDINARY_DEVELOPMENT=on` routes GI's actual generated patient, attempt identity and the application's existing parsed, reasoned and split orders to the same exact-minute transaction. The ordinary learner page keeps its own reader, reasoning gate, order ledger, information activities, result scheduling, and Management Trace. The port consumes the actual state, not a newly generated patient or re-parsed command; it rejects any external mutation of the engine regions. A successful turn is marked as a separately named development attempt, and `common_core_development_v1` extends its trace with exact state digests/receipts and the actual arrival model. It refuses a missing/mismatched generation, loss of the in-memory replay, disabling the flag on a marked attempt, other authority/pilot configurations, certification preview or Streamlit Cloud. The switch is local/offline/account-only, off by default. It does not change the public demonstration or set `COMMON_CORE_RUNTIME_AUTHORITY`.

The real ordinary Streamlit page was exercised with a synthetic resident account: requested an arterial gas, examined the patient, supplied normal reasoning and gave crystalloid. The old minute and surface functions in both the original engine and the successor were deliberately made to throw if called. The case proceeded, the actual fluid receipt linked to the ordinary page's order identifier, and the versioned evidence survived persistence in a real synthetic-account SQLite attempt. A second actual ordinary resident-page test on 72f performed the source-control route and reached minute 240; it verified that a source-control receipt was recorded in the normal trace. These are real Streamlit app tests, not a browser deployment. The acid-base model's arrival RR differs from the authored observation (57m: 26 vs 26.372902; 72f: 24 vs 23.134422). The authored arrival stays as written, the difference is retained in the candidate provenance; no residual or recalibration was invented.

**R4/R5 under this exact profile:** 6 tests passed, including 10 distinct paths for each of the two cases. Three actual source-control/order paths reach 240 minutes; the fourth continues to refuse the unresolved overload instead of running the inherited physiology. The result is experimental and not the conclusion that GI's five closure requirements are now met.

**Retirement:** `hemostasis_relief` no longer advances on the strict route. The common-core volume drives the existing declared IVC/cavity scale; the old POCUS recovery reader does not run. The arrival's authored contraction can be preserved as authored, but later LV contractility is explicitly not determined by this core (no approved core-to-ultrasound mapping). The original AST projection test enumerates the three removed assignments; the course test now makes the legacy POCUS reader throw and checks actual collection provenance, in both cases. Other qualitative/organ-specific legacy mechanisms have not been retired wholesale.

**Overload and assisted ventilation:** read-only support coordinates accompany each common-core surface receipt (V/L/G/P, pump reserve and coupling declaration). On the actual extra-blood R4 route the old overload risk witness is positive, but the core has pump reserve 1, L=G=0 and no L-to-G gain. The committed state remains untouched; the refusal carries the coordinates of the private uncommitted minute. The existing common-core synthetic positive control for preload congestion produces both L and G, so this is a missing declaration/phenotype, not proof that the common mechanism is absent. No clinical mapping from the legacy risk signal to L was invented. An NIV order at FiO2 60%, IPAP/EPAP 12/6 (synthetic test order) retains its requested settings separately from effective ventilation and pressure effects and refuses before any commit. The purely dimensional controlled-ventilation candidate requires explicit delivered tidal volume, rate, dead space, reference alveolar ventilation and reference PaCO2; it has no defaults and does not write core physiology. It is not a substitute for the missing assisted-ventilation/positive-pressure mechanism. Both refusals retain their evidence in the development attempt: an uncommitted order is not a performed intervention.

Verification: 56 focused tests passed after adding the support coordinates and persistence proof; the two ordinary-page tests/controls passed again with the original legacy functions disabled and a matching ledger identifier; the third ordinary-page source-control test passed separately; 6 additional R4/R5 tests on the gas-enabled profile passed; 56/56 active regression scripts; 46/46 integration-cost guards; the generated cost document matched a second render byte-for-byte; historical index problems [] and real lineage PHASE2_AMENDMENT_8 CERTIFIED. No integral certification of this development commit is claimed.

Remaining clinical-model work: venous gas and identifiable arterial tension beyond the saturation curve; GI overload susceptibility and lung-to-gas coupling; controlled/assisted ventilation including pressure effects on circulation and sedation; residual qualitative respiratory/organ-specific mechanisms; restart-safe replay and clinical/educational review. None is declared clinically validated. The public demonstration is not updated.

Follow-up review edge case: the actual ordinary resident page delivered non-rebreather oxygen then collected an arterial gas on the model's 100% saturation plateau. Both PaO2 and P/F were unidentifiable, and the old review formatter would have tried to format their null values as numbers. Both English and Spanish trace renderers now explicitly say they are not identifiable, while leaving numeric reports unchanged. The new real-page test passed, including the two renderers and a finite-value control.

### Common overload route (development witnesses, not clinical calibration)

The ordinary local route now declares the GI reserve reference (1.0, from P2F's own 0.7–1.0 band) and the common synthetic gas-exchange reference. The optional local `MRS_GI_CONGESTION_WITNESS` selects `REFERENCE`, `LOW_RESERVE` (0.7), or `LOW_RESERVE_EARLY_KNEE` (0.7, registry lower knee 0.75). They are explicit synthetic witnesses, never statements about the two original patients, and changing the selection within an attempt is refused. No core source or previous sealed evidence changes. In particular, age is not a reserve measurement.

The reference knee 0.85 is not reachable on the actual bound GI pressure curve at P=1 within the V guard of 3000 mL-eq. Algebraic inversion using the same curve gives a necessary volume larger than the guard. The alternative knee comes from the already declared candidate registry (not a new number). The prior heuristic (blood after high Hb without active bleeding) is retired only in this new route; no target saturation is imposed. The actual 72f source-control course, followed by two deliberately excessive synthetic transfusion stress orders, reaches 2378.94 mL-eq at minute 105. Reference and low-reserve/old-knee have L=G=0; low-reserve/early-knee reaches L=G=0.066151 at minute 130, SpO2 95.669 rather than 96. The blood/volume timeline is shared; the common core itself couples L→G→SpO2. This is a weak signal, not established clinical TACO severity. The same mechanism works on the ordinary resident page with the old minute and surface made to throw. Dynamic auscultation, POCUS lung words and radiograph findings remain explicitly unavailable at positive L, rather than claiming clear lungs or inventing B-lines. The literature supports separating volume overload and reserve (https://pmc.ncbi.nlm.nih.gov/articles/PMC7123538/), not the numerical witness. The candidate is not deployed or clinically approved.

Verification: 7 support tests, 16 previous successor/support/ordinary tests, 1 actual ordinary-page overload test. Both the previous refused profile and the new named experimental witnesses remain distinguishable.

### Restart-safe ordinary encounter and assisted-support decomposition

The ordinary application development route now saves a versioned JSON replay checkpoint with the exact arrival, attempt identity, lineage, adapter, congestion witness, and the committed parsed/tagged bundles and activities. It reconstructs only committed events through the same transaction without re-parsing or asking the case generator to regenerate the patient. Each event is checked against the state, receipt, specimen, and minute digests, followed by the persisted engine state (including the encounter specification). A missing, changed, or incompatible checkpoint or lineage is refused; nothing is installed before the replay agrees. This is a consistency check, not a cryptographic authentication of untrusted databases. Existing attempts without the checkpoint are still refused. This does not turn on public authority.

The previously refused 57m extra-blood source route reaches minute 240 under the new reference congestion profile with the old minute, surface and overload functions made to throw. The source-control policy and the retained old-profile refusal are unchanged; this closes that specific transactional boundary without declaring GI clinically closed.

Assisted support is decomposed without inferring delivered breaths or venous pressure from the device prescription. For an explicit FiO2 on an actual NIV receipt, the exact committed scenario is replayed privately through the existing common Oxygen contributor for one minute. The unchanged-prefix digest guards against rewriting the patient's history. In the test, FiO2 0.21 -> 0.60 increases saturation; no effect of applied pressure or imposed ventilation is asserted. An assumed device FiO2 is excluded. This is a contrast, not a committed partial order. The complete unsupported order still refuses atomically.

A separate executable steady-state projection at the exact current core state takes explicit delivered rate, tidal volume, dead space, reference alveolar ventilation and reference PaCO2; it uses the common core's current metabolic demand, bicarbonate and gas relations. The independently supplied systemic filling pressure, right atrial pressure and venous resistance give a reference venous return, without any invented PEEP-to-atrial-pressure or venous-return-to-MAP map. Doubling delivered breath rate halves PaCO2 and raises pH without changing the reference return; increasing right atrial pressure in the synthetic fixture halves the reference return with unchanged gas and blood volume. This establishes independent inputs, not dynamic ventilation or a clinical calibration. Remaining: a common imposed-ventilation/pressure/airway mechanism, CO2 time response, recruitment, sedation, venous specimen transport, qualitative findings and clinical review. No second live physiology or fabricated treatment receipt is used.

Verification of this block: 64 focused tests plus the independent 240-minute source test passed, with the cost generator matching the existing document and active lineage PHASE2_AMENDMENT_8 CERTIFIED / historical index []. No integral certification of this commit is asserted.

### GI venous specimen candidate (2027-01-02)

The local ordinary development route now declares `AUTHORED_PAIR_LINEAR` explicitly in the encounter and replay checkpoint. The old strict profile without the witness still refuses VBG. The specimen-only field is venous `pco2_mm_hg`, not the sealed arterial laboratory field. No old field or historical record is changed. The authored arterial and venous pH and PCO2 define the reference pressure/bicarbonate gaps. The common core's output and metabolic demand define the relative ratio of CO2 production to flow, under fixed regional blood-flow fraction, respiratory quotient and local linear CO2 content-to-pressure/buffering assumptions. HCO3 and pH are mutually consistent by the existing carbonic relation. The same minute's lactate is read from the core. PvO2, SvO2, actual sampling site, base excess, Haldane effect and CO2 storage are not identified. This is a deliberately limited approximation, not a clinical or peripheral-to-mixed-venous equivalence; the assumptions and origin travel with each sample. See https://pmc.ncbi.nlm.nih.gov/articles/PMC10219326/ for the content-gap relationship and limitations of the pressure surrogate. No new patient magnitude was selected.

Both cases acquire, defer availability and freeze the samples before treatment, with exact replay digests. The prior sample is unchanged after later blood delivery; the relative gradient widens with lower flow and narrows when the flow recovers. The actual Streamlit learner page acquired both arterial and venous gas and recovered the serialized attempt. Eight focused tests passed, with the old arterial tests and the previous VBG refusal included. Earlier development checkpoints lacking the new witness do not silently change profiles on restoration. Optional unavailable gas fields are explicitly rendered rather than formatted as numeric values. No treatment or general application configuration is activated, and the certified core is unchanged.

### Declared bridge and retirement of legacy rhythm authority

The ordinary application integration had left three isolation assertions red:
the lab reached the common core through a direct family-shadow import and an
older guard counted only the faculty entrance. The five required read-only
functions now use the existing pilot-acceptance/shadow crossing, with a
closed list of permitted operations. The isolation guard still cuts the
declared crossings and requires the common core to be unreachable through any
other route; the two actual guarded entrants are named.

The ordinary GI development surface now consumes the common core rhythm and
rate, not the authored or mutable legacy rhythm. The existing sinus rate
labels are only presentation. A non-sinus code or incompatible legacy
override refuses rather than fabricating a normal sinus rhythm; the
published surface is reconciled against the same minute's replay. The sealed
family engine, historical records and clinical approval are unchanged.

The old hidden oxygen-delivery heuristic (refill × saturation × hemoglobin
with a clamp) is now retired in the GI minute/surface successor. The actual
core's delivery and output, both relative to arrival, are stored under new
unambiguous names and reconciled at each surface and at final replay. The
old key is absent; the developer panel labels the units correctly. Neither
ratio is an absolute cardiac output or indexed oxygen delivery. The remaining
compatibility refill-to-perfusion label is not thereby a common-core
measurement. The replay checkpoint version advances to V2 because the
serialized physiological representation changed; older attempts refuse
rather than silently replaying a different engine. Controls for both cases
compare the actual replay against the old proxy and the on-page result.

### Retiro del indicador oculto de congestión (2027-01-02)

La ruta GI experimental ya no escribe `pulmonary_congestion` del heredado,
que en GI devolvía cero aunque el núcleo llevara agua pulmonar y deterioro
del intercambio. Escribe las dos coordenadas **sin convertirlas en unidades
clínicas** (`core_lung_water_coordinate`, `core_gas_exchange_impairment`), con
igualdad exacta al estado consumido. El panel de desarrollo nombra ambas, y
no muestra un cero de otro motor. El checkpoint pasa a V3 porque el estado
persistido cambió de representación; V2 se rechaza explícitamente, no se
reinterpreta. No se cambió el núcleo A8 ni la demostración estable. Cuatro
pruebas focalizadas sobre ruta ordinaria, dos casos y congestión pasan.
