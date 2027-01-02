# Ventilación asistida: propuesta de sucesor no sellado

Base exacta certificada de trabajo: 903a01229c7de149d345e8ca7aa53f2592ff6052.
Esta rama no abre ni certifica una enmienda y no modifica ningún registro histórico.
No se mezcla con el candidato GI ordinario ni se permite la autoridad viva aquí.

El escritor registra el soporte efectivamente entregado (no la prescripción de
un dispositivo): frecuencia total, volumen tidal entregado, espacio muerto,
ventilación alveolar de referencia y dos gradientes de retorno venoso, todos
explícitos. Es un testigo de respiración controlada, no un mapa NIV/intubación.
Se reutiliza la vía ácido-base, con la ventilación efectiva relativa y la demanda
del núcleo. La respuesta hemodinámica es un testigo de gradiente a resistencia
venosa fija, no una conversión de PEEP a presión auricular ni pérdida de sangre.
Se registra el cambio de estado por la fuente de la intervención; el retiro
requiere la misma fuente y FiO2 explícita. Rechaza eventos incompletos, ambiguos,
sin vía ácido-base o con gradiente no positivo. El soporte no escribe volumen,
masa de Hb, tono o bomba. El curso respeta el reloj común.

## Evidencia focalizada

- Cinco pruebas pasan sobre ambos casos GI y controles negativos.
- Sin soporte, se reconstruyeron dos cursos de la ruta GI ligada al núcleo
  certificado (transfusión, 20 min): 21 estados por caso y todos sus derivados
  iguales, incluido el digesto completo de cada trayectoria.
- Testigo sintético sobre la configuración común no ligada, no calibración:
  en el varón, minuto 6, control MAP 64.159, PaCO2 31.454, SpO2 97%;
  con soporte MAP 32.079, PaCO2 51.097, SpO2 100%.
  En la mujer el contraste es 72.670/33.413/96% frente a
  36.335/47.715/100%. La mitad de gradiente produce exactamente la mitad
  del flujo en ese minuto. Estas cifras no estiman el efecto clínico de
  una orden; son controles experimentales de las dos vías del mecanismo.
  Tras retirar soporte, la deuda acumulada persiste.
- Reconstrucción de escenario, registro de cambios y estado reproducible.

## Pendiente, no sustituido ni validado

La relación temporal de CO2 es estacionaria, sin almacenamiento ni constante
de relajación. No se modelan reclutamiento, interacción VD/VI, sedación,
esfuerzo espontáneo durante NIV, resistencia venosa variable, ni parada con
gradiente cero. La respuesta de un dispositivo no se deduce de sus ajustes.
Falta anclar entradas identificables en casos del banco, sucesión formal y
reversión de etapa, re-ligado y certificación, y cableado de los recibos
ejecutados con datos suficientes. Sin eso, la aplicación conserva el rechazo
explícito de ventilación asistida. No aprobación clínica/educativa.

### Recibos reales, puente de prueba fuera de la aplicación

El arnés ejecuta el lector/ordenador real de GI para una orden de NIV y su
retiro. El puente offline exige una única orden realmente ejecutada, con
identificador de ledger y recibo coincidentes, y FiO2 no asumida. Los datos
entregados del testigo sintético deben indicar exactamente el identificador
de la orden; no se deducen de IPAP/EPAP. La retirada es otro recibo ejecutado
con identidad de destino explícita y FiO2 posterior explícita. En el curso
común el soporte aparece al minuto 1 (orden ejecutada al minuto 0) y cesa al
6 (retiro al 5), con las fuentes registradas. Los controles rechazan una
mera prescripción, FiO2 asumida, orden no ejecutada y retiro sin destino
correcto. Seis pruebas focalizadas pasan. En esa medición la ruta ordinaria no llamaba este
puente: el núcleo aún no tenía sucesión formal/certificación y faltan entradas
fisiológicas de soporte del banco. No se activa el tratamiento por defecto.

## Consolidación y sucesión formal (2027-01-02)

Se reunió la rama de laboratorio/encuentro ordinario de A8 con esta propuesta.
`PHASE2_AMENDMENT_9` entra al linaje como **CANDIDATE**: cinco reversiones
locales comprobadas, 159 fuentes, reconstrucción del cierre y de A8
`ddb546186e49dccb7dc151c05d7e74e8cfae4b372fb32d94e7e82ca24ddfaf5b`.
El índice abre su único registro nuevo; no se reescribió un registro anterior.
Presión V15, norepinefrina V13 y el par llevan el mismo digesto, sin ampliar el
dominio ni las políticas. La compuerta real falla sólo por
`active_core_certified`. La rama A8 certificada y demo-estable se conservan.

El corredor existente acepta una copia no registrada del adaptador con testigos
de entrega asociados al identificador del ledger. No deduce las cantidades
de IPAP/EPAP, ni concede autoridad por un testigo. Cada evento requiere recibo
ejecutado, inicio y retirada distintos y FiO2 explícitamente vinculada. La ruta
por minuto conserva los tags del ledger exclusivamente para ese caso.
En soporte explícito deja de ejecutar el reloj heredado del esfuerzo respiratorio
y publica la frecuencia entregada y las coordenadas comunes; no inventa el
esfuerzo espontáneo (se declara no modelado). Los minutos consumidos se concilian
con el replay final. La prueba de la ruta estricta simula **sólo en pytest**
la aceptación del candidato; la aplicación real conserva la compuerta.
Una espera puede interrumpirse por deterioro antes del tiempo solicitado: el
retiro se fecha con el minuto real del recibo.

La ruta ordinaria no declara por defecto ningún testigo asistido; A9 aún no
acepta autoridad real. La etapa no representa ventilación invasiva, bolsa,
cambios de FiO2 durante soporte sin nueva entrada, interacción espontánea NIV,
sedación ni reclutamiento. No se ha transferido la autoridad ordinaria completa,
ni certificado A9, ni revisado clínicamente las magnitudes.

El barrido específico de concesiones posterior a la fusión detectó que el
registro de dominios aún nombraba presión V14, y el permiso de perfusión
preparado todavía nombraba A8 y los dos predecesores. Se emite perfusión V3,
con el mismo estado PREPARED_NOT_ACTIVE, las ocho condiciones y el snapshot
UNSET; no se transfiere esa autoridad. Los pines del registro ahora nombran
presión V15 y perfusión V3. Se registra FD-A9-01 como el mandato auténtico de
este tramo (sin atribuir aprobación clínica). La última prueba de sucesión
recorre todos los predecesores en vez de detenerse en la versión 1.

## Integración de las dos ramas y ventilación invasiva (2027-01-02)

Se incorpora la rama de sustitución de laboratorio `04dbe12d` como segundo
padre. El indicador heredado `pulmonary_congestion` deja de escribirse y se
publican L y G por sus nombres; asimismo se retira la fórmula CRT→
`tissue_perfusion`, que no era una cantidad del núcleo. La lectura de salida
relativa y la entrega relativa ya existen en la misma reconciliación. El
trabajo respiratorio bajo soporte no se inventa y su reloj heredado permanece
retirado durante soporte. Los cálculos no GI inalcanzables dejan la superficie.

La intubación y el ajuste posterior se conectan con el mismo contribuidor
de A9, con recibo ejecutado, identidad y FiO2 comprobados. La sustitución
de un evento completo no envía la retirada de otro en el mismo minuto.
La selección de entregas requiere valores explícitos por identidad de orden;
la prescripción de VT, frecuencia y PEEP nunca se usa como testigo.
La regla sellada no admitía ajuste del ventilador fuera de asma: el sucesor
acotado existe sólo en la ruta asistida de GI, exige ventilación invasiva activa
y rechaza mezclas con otros tratamientos. El lector y el motor sellados
permanecen intactos. No se reemplaza la agrupación de las demás órdenes.

La ruta ordinaria de desarrollo obtiene la declaración de un mapa JSON del
servidor local, `MRS_GI_ASSISTED_DELIVERY`, indexado por variante, y no de
los datos escritos por el residente. El mapa conserva entregas/retiradas por
identidad de ledger, no es un catálogo de magnitudes aprobadas. Para la
interacción real, la entrega también puede estar declarada por una huella
exacta de los ajustes completados: se busca un testigo escrito de antemano,
no se calcula a partir de esos ajustes. El recibo real conserva su identidad
aleatoria; si los testigos por recibo e identidad contradicen, se rechaza. El encuentro
usa un checkpoint V4 (también para la retirada del proxy de perfusión);
con testigo fija esa declaración completa: el replay
rechaza modificación o pérdida de la configuración. Sin testigo no se
habilita ningún soporte. La ruta mantiene el rechazo de piloto, nube y vista
previa; la prueba sustituye únicamente la aceptación certificada mediante una
fixture local. El caso de prueba es sintético, no un protocolo de ventilación.
Sin parámetros verificables el turno no se compromete. El motor se niega a
publicar consciencia cuando hay sedación/parálisis no representada.

**Alcance:** dos casos GI con intubación y reajuste, y replay por la entrada
ordinaria experimental; no se validó clínicamente ninguna magnitud. No
representa extubación, desconexión, bolsa-mascarilla, sedación/parálisis,
reclutamiento ni respiración espontánea acoplada. Persisten los dominios
heredados no transferidos (dolor, temperatura, diuresis, esfuerzo espontáneo,
otros estudios y desenlaces terminales). A9 sigue CANDIDATE, la compuerta real
rechaza la autoridad y demo-estable/piloto quedan intactos. No se declara
GI cerrada ni autoridad ordinaria general transferida.
