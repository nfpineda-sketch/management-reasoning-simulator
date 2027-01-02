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

## Sucesor de verificación: R2/R3 y certificación de A9 (2 de enero)

Sin cambiar los 24 campos ni los cuatro dominios. El recibo de superficie ahora
contrasta también las ocho proyecciones/observaciones (pulso, etiquetas de
perfusión, soporte, apariencia, dolor, incomodidad y esfuerzo) y la temperatura.
Se separan los **recibos directos** de los **límites de procedencia verificados**:
24 límites verificables no son 24 valores fisiológicos. Un campo alterado o una
observación desconocida sustituida por un valor falso pierde su verificación.
El esfuerzo visible no se infiere de la circulación en la ruta explícita.
La apariencia parcial conserva sólo la proyección de palidez ya declarada;
no conserva un override de un minuto anterior. Replay V8 no interpreta como
propios los checkpoints de V7.

La prueba de los dos pacientes liga cada entrega de sangre y cristaloide a
su contribuidor y a su minuto de ejecución; contrasta ambos extremos de cada
minuto de Hb y volumen con el curso asentado; comprueba PAM, Hb de muestra,
lactato, las tres cantidades del panel venoso y su relación ácido-base,
la conservación de los resultados al avanzar y la negativa a cuatro
mutaciones externas. Los nueve controles de corrupción de los límites de
procedencia ejercitan tanto el informe como la reconciliación transaccional.
Estos son controles de desarrollo, no una validación de las magnitudes ni una
autorización de piloto. El test de linaje real verifica la negativa sin vista
previa mientras A9 está CANDIDATE, y exige un turno real cuando el registro
esté CERTIFIED.

### Certificación técnica

Se despachó la corrida GitHub Actions 53332683162, candidato inmutable
`4a08b5408fe8e26dc5c0d675a077c52b0c98914e`, diez fragmentos con vista
previa A9. Su fragmento 0 terminó con 5 fallas en
`test_clinical_core_closure_guard.py`, 86 pruebas y manifiesto 86/86.
No se sellará ese candidato. Dos causas medidas: el nuevo campo
`assisted_support` alteraba el repr de estados históricos aun cuando estaba
UNSET; el scan del registro histórico contaba escritores de aplicación
posteriores a su propia publicación. La vista A9 ahora restaura la forma y
representación del estado de A8 mientras dura la reconstrucción; el probe
A21 recuperó los 9/9 digestos. La prueba de reproducción lee las fuentes raíz
del commit cuyos bytes contienen exactamente el registro congelado, más las
fuentes del núcleo reconstruidas. El scan íntegro de los escritores vigentes
sigue exigido por la prueba, sin excepción por fichero ni por escritor;
9 escritores, 0 infractores y coincidencia exacta de los 3 históricos.

Nuevo digesto A9: `6bf12b26c3ef88536d9191005c70fc6cd07be8c1d2be5d0b0753bd982fc971c7`.
Presión V16, norepinefrina V14 y perfusión preparada V4 conservan los cuerpos
de las concesiones publicadas y re-ligan sin ampliar su autoridad; el par
reconoce el nuevo candidato. La compuerta real sigue fallando
exclusivamente por `active_core_certified`. No se cambia el estado CANDIDATE
hasta obtener evidencia integral del candidato reparado en el entorno de
referencia y confirmar sin vista previa. La corrida anterior no se transfiere
a otro SHA. `demo-estable` queda intacta.

El trabajo restante está circunscrito a los requisitos originales: completar
la certificación del candidato reparado, confirmar los cuatro dominios de
R3 y la ruta ordinaria sobre el linaje real, y declarar la autoridad sólo
por la compuerta vigente. No añadir fatiga, diuresis, farmacología o temperatura
como una sexta condición de cierre ni inferir mediciones.

### Segundo lote: negativa explícita por dominio y compatibilidad del linaje

La corrida reparada 53335058786 sobre `ffb1ceda33d30978710a641f52e96677adf55103`
cerró su fragmento 0 en verde, que era el que tenía cinco fallas de reconstrucción.
No es una certificación: al leerla después también había dos fragmentos rojos
(1 y 2), con fallas de censos/historia y de documentación de la sucesión
de concesiones. No clasificamos todos los demás rojos como ambientales o
benignos sin verificar sus causas. Los informes pertenecen a sus respectivos
SHA, no al árbol posterior.

Para el sexto requisito causal original, además del control de adulteración
del estado, se inyectó la **ausencia del dato en la fuente** por cada uno de
los cuatro dominios: presión, volumen, Hb y ácido-base. Antes de reparar, tres
pasaron y el cuarto falló: la ruta aceptaba un VBG sin bicarbonato. La
colección ahora rechaza el panel incompleto o inválido antes de escribir una
muestra, con motivo que nombra el campo. No hay magnitud clínica nueva: son
las cantidades ya exigidas por el panel venoso existente; el exceso de bases
sigue explícitamente sin modelar. Los seis controles adversos (incluidas
ausencia de pH y pCO2 no finita) y los dos controles positivos causales de
ambos pacientes pasan (8/8). En cada negativa se comprueba la conservación
exacta del estado de la aplicación y del conjunto de muestras.

El otro trabajo corrige pruebas que seguían tratando la octava como etapa
activa, o usaban la lectura real de la compuerta al correr una ruta
explícitamente previsualizada para certificación. La vista de pruebas de A8
se compone desde la novena; sus concesiones V14/V12 se leen por su versión
histórica. La prueba de linaje real sigue leyendo exclusivamente el
registro. El censo declara cuatro nuevos sitios individualmente; los 32
lectores vivos no cambian. La referencia de supersesión de presión V15→V16
ahora nombra la decisión existente FD-A9-01 (no se cambia ningún cuerpo
publicado ni ninguna huella). El registro CANDIDATE de A9 explicita las cinco
no-aprobaciones que su propia página de identidad debe poder informar.

Medición local: 128 aprobadas y una omisión por interruptor histórico
(`MRS_PHASE5_GI_SOURCE_CONTROL`); ese mismo control pasa al encenderlo en
una corrida separada. Nueve controles de A8 y cinco del censo pasan.
Los siete controles de estado del linaje/identidad/censo de sitio pasan en
sus reintentos (seis pasaron en la primera corrida, el de identidad
encontró el campo faltante del registro abierto y pasó después de corregirlo).
La prueba de sucesión de presión también pasa. No se acumulan estas cifras
como una certificación integral; son focos parcialmente solapados.

Pendientes de nueva evidencia integral: además de los archivos reparados
en estos dos lotes, la corrida original listó fallas en los expedientes
`test_phase12_families.py`, `test_real_session_integration.py`,
`test_clinical_core_ventilation_surface.py`, `test_eighth_certification_requirements.py`,
`test_observable_reach.py`, `test_phase12_gi_matrix.py`,
`test_phase3_pair_routes.py`, `test_phase3_site_review.py`,
`test_decision_reconciliation_successor.py`, `test_phase2_amendment_4_invariance.py`,
`test_shared_coordinates.py`, `test_next_family_opportunity.py`,
`test_family_census_figure_successor.py`, `test_phase14_generating_code_coupling.py`,
`test_phase3_clock_routes.py`, `test_transitional_retirement.py`,
`test_phase3_case_trajectories.py` y `test_phase5_gi_closure_record.py`.
La lista es una cola de comprobación técnica, no una lista de requisitos
clínicos de GI: varios son expedientes históricos, otros necesitan todavía
diagnóstico sobre el candidato actualizado. No se han reescrito los
registros sellados ni se han permitido fallas en la certificación.

El barrido reforzado de R2 terminó: 7 pruebas, 0 fallas (145,05 s),
20 cursos originales, 4 de control de fuente y 1 de tratamiento tardío.
En todo turno que consume tiempo, los 19 límites de superficie tienen
procedencia comprobada; los cinco campos de muestra siguen en el
denominador y no se atribuyen antes de la liberación. Los dos recorridos
causales con la solicitud de las tres muestras verifican 24/24 límites y
15/24 recibos directos, con el control adverso de los nueve restantes.
Todo se midió con la vista previa explícita. El núcleo y las 24 cantidades
siguen siendo los mismos; queda pendiente medirlo tras la certificación
real, que no se suplanta por esta evidencia.

Veredicto real en el árbol reparado: cierre histórico, pertenencia y
recomputación verdaderos; únicamente `active_core_certified` falso.
Índice sellado sin problemas, problemas de presión y norepinefrina vacíos,
autoridad global false. El piloto sigue desactivado. La comprobación
siguiente debe usar el SHA efectivamente publicado y su propia evidencia,
no transferir el resultado de una corrida anterior.

### Reconciliación técnica posterior (2027-01-02)

La corrida focalizada de referencia `53342624649`, sobre `24b5f14e`,
terminó con 209/210 aprobadas, sin errores ni omisiones. La única falla
fue un escaneo histórico de ventilación que miraba fuentes vivas
posteriores al período de su propia afirmación. La corrección usa la
vista histórica compuesta; su resultado en la imagen de referencia
queda pendiente. Se reconciliaron además las cuatro decisiones del
registro dinámico (92 pruebas aprobadas), las lecturas históricas de
las concesiones y sus controles de identidad (12 aprobadas), la
reproducción de registros históricos (2 aprobadas), la prueba de
retiro puro de la concesión (1 aprobada) y los tres controles de
lectura candidata que descubrían una falsificación de ancestros
(3 aprobados). Se corrigió el indicador de familias con su huella
recalculada, sin editar un registro sellado.

La ruta ordinaria y el alcance congelado pasaron 23 pruebas locales
bajo vista previa explícita (322,63 s); las regresiones activas,
56/56. La prueba de ruta ordinaria ya no sustituye la compuerta en
una ejecución con linaje realmente certificado. No se añaden
requisitos, parámetros, campos ni casos al alcance. Esta evidencia
no promueve A9, no cierra R2/R3 fuera de vista previa y no autoriza
el piloto; la certificación integral del nuevo árbol es necesaria.
