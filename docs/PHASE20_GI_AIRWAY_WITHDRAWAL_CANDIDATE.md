# GI — successor experimental de retirada y límites farmacológicos

Base: `ae894646`, Enmienda 9 CANDIDATE. No se modifica el núcleo, el lector
sellado ni las concesiones. No se modifica la demostración ni se abre el
piloto. Esto no es una certificación ni una recomendación clínica.

## Retirada invasiva

La ruta ordinaria local experimental acepta una retirada explícita a aire
ambiente con reevaluación temporal, por una extensión estrecha del lector
en la frontera de esa ruta. Las demás frases vuelven al lector anterior.
La orden conserva el razonamiento previo, el ledger, el recibo y la
transacción; no se acepta una intención condicional, varios tratamientos
mezclados, o una decisión de retirada sin reevaluación. El testigo debe
identificar la entrega invasiva activa y la FiO2 posterior; el contribuidor
A9 termina en el mismo minuto de ejecución de la orden y el estado siguiente
utiliza la respiración espontánea del núcleo. No se calcula una curva
de destete, una prueba de respiración espontánea ni una decisión de
aptitud para extubar. No se representa todavía retirada a otro dispositivo.

La recepción y el replay conservan identidad, prefijo previo y configuración
exacta. No se reintroduce la fisiología anterior sobre el valor del núcleo.
El reloj heredado de apnea no se ejecuta en esta ruta con entrega explícita y
sin fármacos que lo requieran. Tras la retirada no se resucita el reloj
heredado de fatiga: su papel no está representado en A9 y el esfuerzo visible
posterior se informa como no modelado. No se equipara eso con recuperación.

## Sedación, bloqueo y analgesia

La lectura candidata `airway_effect_observation` liga cada observación
a un recibo ejecutado con agente coincidente, y exige inicio y resolución observados (resolución
desconocida permanece abierta). Hipnosis, bloqueo motor y analgesia son
coordenadas independientes; acabar una infusión no demuestra recuperación.
No se interpreta inmovilidad como hipnosis ni como ausencia de dolor. Los
testigos del ensayo son sintéticos; no se infieren efectos de una dosis o de
un agente. La observación no tiene autoridad de escritura y no declara efectos
hemodinámicos ni ventilación espontánea. La lectura de asistencia debe proceder del estado entregado del núcleo; el mero
contribuidor de prescripción no es testigo. No se promueve el modelo de fármacos
a A9: hace falta una representación de los efectos sobre impulso, movimiento
y circulación, además de las condiciones de retirada. La ruta transaccional
rechaza explícitamente las órdenes aún no representadas antes de llamar al
escritor heredado; tampoco acepta fármacos activos heredados al continuar.
No existe una rama silenciosa de «administrado sin efecto».

## Estado del cierre

Se retira una dependencia del reloj de apnea en la región representada y
otra de la recuperación tras retirada. Siguen sin cierre: farmacología y
recuperación espontánea bajo fármacos, soporte con bolsa-mascarilla,
desconexión, reclutamiento, desenlace terminal, dolor, temperatura, diuresis,
otros estudios y la autoridad no experimental. No se validan magnitudes.
Ni la prueba focalizada con vista previa ni un episodio local equivalen
a aceptación real del linaje, a cierre GI o a validación docente.
