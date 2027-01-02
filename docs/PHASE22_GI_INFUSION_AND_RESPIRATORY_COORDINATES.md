# GI — infusiones, analgesia y coordenadas respiratorias

Sucesor de PHASE21, sobre la rama de desarrollo aislada de GI.
La Enmienda 9 sigue CANDIDATE. No se modifican el núcleo, el lector
congelado, las concesiones ni el despliegue estable.

## Transferencia ejecutable, limitada a testigos explícitos

* Inicio, ajuste y parada de infusión IV de masa por tiempo con
  ventilación invasiva entregada y reevaluación temporal. Se exige un
  testigo explícito de la misma orden, no se calcula farmacocinética ni
  farmacodinamia a partir de la dosis. La transición se liga al recibo
  realmente ejecutado y al identificador de la transición anterior.
  Inicio, ajuste y parada conservan la identidad del episodio. El
  registro de infusiones activas de la aplicación se concilia con el
  replay del núcleo. Una infusión activa nunca extrapola un segmento
  agotado. La parada no implica resolución farmacológica; sólo se
  admite cola neutra tras una parada y resolución observada. No se
  extrapolan reportes de dolor.
* Los cambios de disponibilidad central y carga vasodilatadora se
  aportan por las primitivas ya existentes del núcleo. Hipnosis,
  bloqueo motor y analgesia observados son distintos. No se permite
  inferir un reporte de dolor cuando no es interpretable o reutilizar
  una puntuación antigua como si fuese actual. La analgesia explícita
  con reporte fresco se muestra con su propia procedencia y no se
  ejecuta el reloj de analgesia heredado. Los efectos venosos sobre
  precarga no están representados; no se los convierte en volumen
  perdido ni en un efecto arterial artificial.
* La ruta asistida suprime el contador y la descripción heredada de
  trabajo respiratorio. La lectura común separa la frecuencia
  intrínseca, estímulos ácido, hipóxico y por distrés, disponibilidad
  central, frecuencia espontánea equivalente, frecuencia entregada,
  ventilación alveolar relativa a necesidad y PaCO2. Trabajo muscular
  mecánico, esfuerzo visible y fatiga permanecen desconocidos:
  ninguno se deduce de la frecuencia impuesta. El dato de dolor queda
  no observado si no hay reporte fresco.
* El checkpoint experimental cambia a V5 para impedir reutilizar una
  evidencia de superficie V4 con semántica distinta. No se cambia el
  contrato del encuentro no asistido.

## Alcance de verificación y pendientes

Los testigos y las tasas introducidos en los ensayos son sintéticos,
no recomendaciones terapéuticas ni magnitudes clínicas aprobadas.
Se comprueba el vínculo entre orden canónica, recibo, episodio,
transición, efecto residual y replay, tanto para ambos casos de GI
como para una ruta real de ingreso de órdenes de la aplicación.
El modelo no tiene aún un mecanismo de infusión dosis-efecto general,
una ley de trabajo/fatiga muscular o un modelo venoso del analgésico.
No se habilita autoridad global, no se promueve A9 y no se declara
cerrada GI. Queda pendiente validación clínica y educativa independiente.
