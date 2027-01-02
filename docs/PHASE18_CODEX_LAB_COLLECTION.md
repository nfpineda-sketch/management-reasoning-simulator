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
