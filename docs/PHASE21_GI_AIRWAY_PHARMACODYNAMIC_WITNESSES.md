# GI — efectos farmacológicos explícitos y recuperación respiratoria
Base: phase-19-gi-assisted-ventilation-core-candidate, 36d52c28. Candidato
de desarrollo, no autoridad ordinaria general ni recomendación clínica.
La Enmienda 9 permanece CANDIDATE. No se cambian fuentes del núcleo,
lector congelado, concesiones, baselines ni demostración estable.

## Camino ejecutable

La ruta ordinaria experimental, con su configuración de servidor aislada,
acepta un bolo IV explícito de sedación o bloqueo neuromuscular con
ventilación invasiva ya entregada y reevaluación temporal. No usa la
función heredada de orden farmacológica ni su reloj. La administración
se registra separada de la orden y el testigo se liga a un recibo concreto
y a la identidad exacta del agente, dosis, vía y clase. No se calcula un
efecto desde la dosis. El identificador real del ledger sigue presente.
El mismo contribuidor reconstruye el curso tras recargar el encuentro.

El testigo contiene, por minuto desde su administración efectiva:
pérdida fraccional de disponibilidad central, carga vasodilatadora
adimensional (coordenada k*b), hipnosis observada, bloqueo motor observado,
analgesia observada. Se reutilizan AvailabilityChange y VasodilationChange
del núcleo para las diferencias de las dos primeras coordenadas. La unidad
de la segunda se define de modo que la ganancia k=1; esto no estima una
potencia farmacológica. Sin recibo, activar el perfil no cambia estado ni
derivados de los dos pacientes. La respuesta vascular usa la relación
y la relajación del núcleo (el estado nuevo de carga entra al lector de tono
en el minuto siguiente). No se modifica la presión por fuera del núcleo.

Los tres estados de observación son independientes. No se deriva hipnosis
de inmovilidad, ni analgesia de hipnosis. El estado neurológico sistémico
sigue preservado como lectura distinta; la interfaz informa cuando
la respuesta conductual no es interpretable. No se presenta una puntuación
de dolor inventada. La ruta explícita rechaza el opioide heredado y su
carga, efecto analgésico o efecto sobre precarga residuales, incluso sin
sedación categórica. Su reloj tampoco corre en la ruta representada:
no se declara retirada global del opioide ni se sustituye su efecto venoso
por uno arterial. La frecuencia ventilatoria impuesta no es impulso
espontáneo. El bloqueo motor activo sin respiración entregada, o la
retirada con bloqueo o hipnosis observados activos, se rechaza
transaccionalmente. Eso **no** es una regla suficiente de aptitud para
extubación. Puede quedar depresión central tras desaparecer los otros
estados; tras una retirada explícita, el núcleo produce la ventilación
espontánea con esa depresión y su recuperación observada.

## Controles y límites

Ensayos sintéticos: testigos completos frente a incompletos, recibo
equivocado o ausente, dosis distinta, ejes cruzados, efectos simultáneos
sin regla de composición, horizonte no observado, ausencia de recibo,
replay tras retirar el registro local del tipo, orden en página real con
id aleatorio y retirada con efecto residual. Los valores temporales de
prueba no son posología, farmacocinética ni estimación clínica. Si termina
un testigo sin resolución demostrada, se rehúsa el minuto siguiente.
No hay implícita ni desaparición de efecto ni recuperación por reloj.

Quedan fuera: infusiones y sus modificaciones/paradas, inducción y
parálisis antes de entregar ventilación, ventilación con bolsa-mascarilla,
iniciación espontánea durante bloqueo, dosis con peso o administración
diferida, composición farmacológica concurrente en un mismo canal,
morfinas y otros analgésicos heredados, efecto de movimiento sobre trabajo
respiratorio, dolor cuantitativo, diuresis, temperatura, otros estudios,
frontera terminal y autoridad general. En estas regiones no se afirma
retiro del heredado. Los ensayos no constituyen una validación clínica,
educativa ni certificación técnica, y no activan el piloto.
