# GI: alcance congelado de R1–R5 y medición sucesora de la ruta ordinaria

Mandato del 2 de enero de 2027: cerrar los cinco requisitos originales, sin incorporar nuevos
requisitos, y transferir la autoridad a la aplicación. El antecedente es
`docs/PHASE17_GI_CLOSURE_CONDITION.md`; no se modifica su evidencia histórica.
Este documento describe la ruta ordinaria experimental, no una concesión, certificación,
validación clínica ni autorización de piloto.

## Contrato fijo

- R1: las siete situaciones originales de `SITUATION_KEYS`, sin sumar situaciones nuevas.
- R2: los 24 campos originales del encuentro (19 de superficie y 5 del laboratorio).
  Los 17 de la sala son otro denominador; no se intercambian.
- R3: los cuatro dominios originales (presión, volumen intravascular, hemoglobina de
  laboratorio y ácido-base), sometidos a las seis comprobaciones originales de
  `test_causal_substitution_analysis.THE_SIX`. No se añaden dominios.
- R4: un encuentro con decisiones, control de fuente, continuación y cierre/revisión,
  no un calendario fisiológico sin residente.
- R5: los diez caminos por paciente producen cursos numéricos distintos, no
  diferencias de título, etiquetas o identificadores.

Los 19 campos son `sbp`, `dbp`, `map`, `hr`, `spo2`,
`respiratory_rate`, `crt`, `temperature_c`, `glucose_mg_dl`, `pain_score`,
`respiratory_support`, `work_of_breathing`, `extremities`, `mental_status`,
`peripheral_perfusion`, `rhythm`, `discomfort`, `pulse_present`, `visual`.
Los otros cinco: hemoglobina, lactato, pH venoso, pCO2 venosa y bicarbonato venoso.
El arnés verifica los conjuntos contra las dos fuentes originales, no contra una
lista inventada ahora. Toda ampliación (otro órgano, nueva constante, nueva
indicación, etc.) queda fuera de este hito. Un refinamiento posterior puede entrar
en otro ciclo, no convertirse en una sexta condición de cierre de GI.

## Qué se ejecuta hoy

La misma ruta del residente, con `MRS_GI_ORDINARY_DEVELOPMENT=on`,
en desarrollo offline, usa el anclaje y el adaptador de entrega asistida ya existentes.
Cuando no hay declaración asistida, se le pasa una declaración vacía, sin parámetros
clínicos nuevos. Se retiran los cuatro cálculos heredados que todavía podían
asignar un valor a una observación no modelada: diuresis, temperatura, dolor y
esfuerzo respiratorio. No se crea una fisiología alternativa. Se conserva la
observación de llegada como tal; sin modelo térmico vigente, una medición
posterior devuelve explícitamente que no está modelada. No se equipara la ausencia
de un cálculo a cero diuresis, ni se deduce un dolor nuevo de la presión.
Una orden térmica o renal sin efecto declarado se rechaza atómicamente.
Las rutas con parámetros ya declarados conservan su cálculo del núcleo.
El replay V7 distingue la nueva semántica de los checkpoints anteriores: los
anteriores no se reinterpretan silenciosamente.

El registro de cada turno expone `frozen_scope` con los 24 campos,
su procedencia y los recibos verificables. Los resultados venosos son una
aproximación experimental ya declarada; un recibo exacto no los convierte
en verdad clínica ni en una medición arterial.

## Evidencia experimental

`test_gi_frozen_scope.py` usa la ruta `ordinary.execute`, los casos originales
y las órdenes ya construidas para los caminos. Los centinelas prohíben las
superficies/minutos antiguos y los cálculos heredados de laboratorio, dolor,
temperatura, diuresis y esfuerzo. La comparación de R5 usa series numéricas
de Hb, volumen, presión, gasto, saturación, FR y lactato, no digestos de rótulos.

| Requisito | Resultado y límite |
|---|---|
| R1 | Las siete situaciones ya tenían evidencia en las fuentes originales. Se ejecutan además los 20 caminos originales, cuatro recorridos de fuente y un recorrido de tratamiento tardío por la ruta ordinaria. |
| R2 | 15/24 recibos directos verificables en los dos pacientes tras solicitar las tres muestras originales: diez campos de superficie y cinco de muestra. El resto se conserva en el denominador. |
| R3 | Verificación de cuatro dominios en la ruta: lectura del núcleo, contador de entregas, recibos de minuto, muestra exacta, contraste tratado/no tratado y rechazo de mutación externa. No se declara 6/6 por dominio sin reconciliar individualmente las seis garantías de la ruta sin vista previa. |
| R4 | Los cuatro caminos de fuente alcanzan 240 min; dos realizan el control (minutos 75 y 90) y dos lo difieren con razón explícita. Un recorrido de la página real completa control, cierre y revisión, con el registro de decisiones. |
| R5 | 10/10 cursos numéricamente distintos por paciente (20 recorridos, 120 min cada uno). Sigue intacto el conjunto histórico; estos son resultados sucesores. |

Desglose de R2, sobre la configuración sin magnitudes nuevas:

- 10 de superficie y 5 de laboratorio tienen recibo exacto. Las muestras son
  históricas, del minuto en que fueron obtenidas, no una lectura posterior.
- Pulso: guarda de presencia; el caso no prueba ausencia de pulso.
- Extremidades y perfusión periférica: proyección de relleno con ancla de llegada.
- Soporte respiratorio: hecho logístico de la intervención, no un nuevo estado
  de fisiología. No se confunde la ejecución del soporte con ventilar.
- Visual: observación authored o proyección parcial, no recibo fisiológico completo.
- Temperatura, dolor, incomodidad y esfuerzo: sin nueva observación/modelo
  declarado en estos recorridos; se informa como tal en vez de simularla
  con el heredado. No se cuentan como recibos directos.

Los nueve campos de la última lista no son nueve requisitos nuevos. Para los
campos logísticos o de observación, la semántica puede ser un hecho de ejecución
o ausencia explícita de observación; no se deduce un número fisiológico
injustificado para aumentar la métrica.

## Activación y cierre

La Enmienda 9 sigue CANDIDATE. Las pruebas anteriores corren con la vista
previa de certificación **sólo en un fixture de pruebas**; la ruta ordinaria
de ejecución real conserva su compuerta y no se activa con dicho linaje real.
No se modifica la autoridad global, el núcleo sellado, ni la rama demo-estable.
No se da por cerrado GI: R2 y R3 y la autoridad efectiva sin vista previa
requieren evidencia aún no obtenida. R1, R4 y R5 disponen de evidencia
experimental, no de aprobación clínica. No se espera a CI para desarrollar
el alcance fijado ni se añade un criterio al hito porque una prueba revele
un refinamiento opcional.

### Reproducibilidad de la medición

Se utiliza el plugin explícito de certificación y una fixture circunscrita a
los módulos GI (no se instala en el runtime). No se sustituye la lectura
real en las pruebas marcadas `real_core_lineage`.

```sh
MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_9 python -m pytest \
  -p test_core_certification_preview \
  test_gi_frozen_scope.py test_gi_ordinary_development.py \
  test_gi_assisted_ventilation_candidate.py test_gi_development_arterial_panel.py
```

Medición inicial: 59 pruebas aprobadas con el plugin y una fixture local de
pruebas; un error de configuración de esa fixture en el control negativo de
linaje real. El control se repitió **sin** vista previa y pasó (1/1).
Los cuatro controles independientes de corrupción y las muestras del minuto
exacto pasaron para ambos pacientes (2/2). Las 56 regresiones activas pasan;
el generador del coste de integración conserva el documento byte por byte.
Los resultados no se contabilizan como 60/60 de una sola corrida ni sustituyen
la certificación integral.
