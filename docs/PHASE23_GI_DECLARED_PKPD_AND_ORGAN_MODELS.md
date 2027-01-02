# GI — PK/PD y modelos de órganos declarados (candidatos)

Sucesor de PHASE22 en phase-19-gi-assisted-ventilation-core-candidate.
Todos los coeficientes de estas nuevas vías se declaran explícitamente
por caso en configuración experimental del servidor. Ningún coeficiente
se elige por defecto, ni se interpreta como estimación clínica aprobada.
No se modifica clinical_core/, el lector sellado, las concesiones,
los baselines ni demo-estable.

## Infusión: de la tasa entregada al efecto

La declaración exacta de cada orden puede contener `kinetics` en vez de
`rows`. El modelo de un compartimento (concentración inicial cero) resuelve
exactamente dC/dt = tasa/V - Cl*C/V por cada tramo de tasa constante, con V
en L, Cl en L/min, tasa en mg/min, C en mg/L. La transición start/adjust/stop
es la del recibo efectivamente ejecutado, con una identidad de episodio.
Se respeta la tasa canónica y no se ajustan parámetros al cambiarla.
Dos curvas Emax explícitas entregan pérdida de disponibilidad central y
carga vasodilatadora a los canales comunes. No hay efecto por encender
el modelo sin recibo. La concentración y la carga persisten al parar;
no hay truncado temporal ni serie de efectos dibujada. No se permite
combinar este modelo con otro episodio sin regla de composición.
Los parámetros ensayados son sintéticos, no describen al fármaco nombrado
en la orden ni constituyen dosificación. No se infiere hipnosis, bloqueo,
analgesia, dolor ni aptitud de extubación de una concentración. La
observación conductual se marca desconocida y la retirada sin valoración
farmacológica se rehúsa. No se declara equivalencia con los opioides del
motor anterior ni un efecto de opioide sobre precarga venosa.

## Modelos de órganos en el estado interno del núcleo

Un contribuidor registrado por la extensión existente del runner conserva
el estado de los tres modelos, calculado a partir del mismo estado de
inicio de cada minuto, no con un segundo reloj en la página. Su
especificación y estado son serializables y reconstruibles. Los tres
subdominios se declaran independientemente:

* **Renal**: producción basal explícita multiplicada por el flujo
  sistémico relativo al arribo, bajo el supuesto declarado de fracción
  renal, filtración y reabsorción constantes. No es una predicción de
  perfusión renal medida ni de función renal real. La suma de producción
  en el estado interno del núcleo se lee en la aplicación. La colección
  con sonda se distingue de producción y conserva el protocolo de aviso
  logístico existente; su colocación no escribe fisiología. La diuresis
  no cambia el libro de sangre: el núcleo sólo define salida de sangre
  entera y redistribución de cristaloide, ninguna es orina. Acoplar la
  eliminación al líquido corporal requiere un compartimento con su
  propio balance y proceso explícito. Diuréticos sin efecto nuevo
  declarado se rehúsan, en lugar de calcularlos por el heredado.
* **Térmico**: de Cth*dT/dt = P - K*(T-Tamb) se obtiene una integración
  analítica por minuto; Cth en J/K, P en W, K en W/K. Temperatura inicial
  coincide con el caso y la sala al inicio. Se devuelve el cambio de
  energía almacenada y la temperatura; la pantalla redondea una vez.
  No se representa temperatura de transfusión, calor de infección ni
  acción de antitérmicos. Éstos se rehúsan cuando se ha optado por el
  modelo térmico. No se introduce un acoplamiento con demanda metabólica.
* **Trabajo y reserva respiratoria**: modelo lineal con volumen corriente,
  elastancia, resistencia y fracción inspiratoria explícitos. Con flujo
  inspiratorio constante, trabajo elástico por respiración = E*Vt²/2,
  resistivo = R*Vt²/Ti. Se multiplican por la tasa espontánea calculada
  por el núcleo y la conversión dimensional cmH2O·L a J. En ventilación
  asistida se usa una cantidad de trabajo muscular explícita e independiente
  del trabajo entregado por el ventilador. La reserva energética disminuye
  con el trabajo y se repone con una tasa de recuperación explícita; el
  gasto no cubierto queda registrado por separado. No es un signo
  observado de agotamiento ni una medición de fuerza muscular. No se
  altera PaCO2 con una segunda fórmula: el acoplamiento de la fatiga
  a la eficiencia mecánica P2S-2 permanece no declarado (activarlo
  requiere preservar el gas de arribo y el perfil ácido-base). No se
  infiere esfuerzo visible de RR ni de un valor de reserva.

## Frontera real

La ruta ordinaria experimental concilia producción, temperatura,
trabajo/reserva y entrega farmacológica con los estados y recibos del
replay final, y retira los lectores heredados de producción urinaria y
temperatura en los dominios declarados. La captura se incluye en la
evidencia de superficie; no se presenta trabajo calculado como signo
clínico directamente observado. Se eleva la versión del checkpoint
asistido a V6 (incompatibilidad explícita con una prueba antigua).

No equivale a cierre de GI: no se representa el doble balance de líquidos
y orina, la respuesta a diuréticos/antitérmicos, la precarga venosa
farmacológica, la interacción de medicamentos, la fatiga con efecto en
ventilación o la validación clínica. La Enmienda 9 sigue CANDIDATE;
COMMON_CORE_RUNTIME_AUTHORITY sigue False. No se amplía la autoridad
general ni el despliegue. Los casos, perfiles y órdenes de pruebas
constituyen controles sintéticos y no guías de tratamiento.
