# Preparación de la Enmienda 5 del núcleo común

**Estado: preparación. La Enmienda 5 NO está abierta.** Este documento ordena lo que ya está medido en la rama
`phase-2-amendment-5-common-mechanisms` y dice en qué orden podría integrarse, qué costaría cada pieza y qué queda
fuera. No elige ningún parámetro, no toca `clinical_core/` y no concede ninguna autoridad.

**La condición de apertura ya se cumple (2026-12-20).** Abrir la etapa exigía que la **Enmienda 4 estuviera
certificada** —mientras fuera `CANDIDATE`, una etapa encima rompería la reconstrucción del linaje, porque cada etapa
reconstruye a su predecesora y una predecesora no certificada no es un punto de partida válido—. La Enmienda 4 quedó
`CERTIFIED` el 2026-12-20 (FD-A4-17) y esta rama ya parte de ese núcleo: `core_lineage_verdict()` da `ok: true`,
`status: CERTIFIED`, `failed: []` sobre `PHASE2_AMENDMENT_4`. Que la condición se cumpla **no abre la etapa**: abrirla
sigue siendo una decisión de etapa, y la secuencia de la §2 sigue siendo el orden que el riesgo sugiere, no uno
aprobado.

## 1. Lo que hay medido, y lo que cada pieza exige

| Pieza | Qué es hoy | Qué exigiría integrarla | Riesgo sobre lo certificado |
|---|---|---|---|
| **W1 · consciencia bidireccional** | un solo mecanismo para todas las familias, medido fuera del núcleo | un estado común que suba y baje con la causa, con su reversión declarada | toca el canal neurológico compartido, que hoy vale cero en las veinte trayectorias de 3B |
| **W2 · oxígeno suplementario** | la atribución respiratoria verificada (D9): el efecto en el opioide **no** es un artefacto, porque el impulso hipóxico está **estructuralmente no disponible** y el efecto que queda es el de la saturación | nada nuevo en el núcleo: lo verificado es que el mecanismo existente basta | ninguno: es una verificación, no una física nueva |
| **W4 · fracción nutritiva** | `REGIONAL_PERFUSION_CANDIDATE_V1`, con la medición de que **no** cierra la inversión de D5 | la fracción en el núcleo, la integración leyendo entrega **regional** y no global, dos parámetros `PROVISIONAL`, y el relleno capilar leyendo esa perfusión | el relleno capilar es un valor **ADOPTADO** del motor heredado: cambiar lo que lee lo toca |
| **W6 · familia de hipoglucemia** | `HYPOGLYCEMIA_DEVELOPMENT_FAMILY_V1`, ya **corrida por el motor** (X6): la glucemia cae a 26 mg/dL en tres horas y el paciente termina despierto, con el relleno capilar, el lactato y la entrega quietos y once latidos más | **una** capacidad del núcleo: un mapeo glucosa → carga sistémica reversible, `UNSET` por omisión, con la misma forma que el mapeo hipoxémico ya tiene. Más los **dos escritores propios** de la familia, que no son del núcleo | el menor de los cuatro: una entrada apagada por omisión |

## 1.1 · La pieza de W6, con su forma exacta (medida el 2026-12-20, ciclo de consolidación)

Es la pieza que el orden pone primero, así que su contrato de inserción se escribe antes y no durante.

**Lo que entraría en `CoreProfile`,** con la misma forma que el par hipoxémico ya tiene y `UNSET` por omisión:

| campo | forma | por omisión |
|---|---|---|
| `hypoglycaemic_cerebral_mapping` | puntos (mg/dL → señal 0..1), lineal entre ellos y sostenido fuera | `None` |
| `hypoglycaemic_to_burden_gain` | la ganancia sobre esa señal | `None` |

**Dónde se lee.** En la señal que alimenta `encephalopathy.burden_after`, al lado de `delivery_failure`. Nada más:
ni el canal simpático (que **ya** lee la glucosa, con `sympathetic_per_hypoglycaemia_mg_dl`), ni la escala de
categorías, ni las constantes de tiempo, ni el relleno capilar, ni el lactato, ni ninguna pantalla.

**La decisión que la inserción obliga a tomar, y que esta preparación NO toma:** cómo se combinan dos señales sobre
la misma coordenada reversible cuando un paciente tiene las dos cosas —hipoglucemia e hipoperfusión—. El máximo, la
suma acotada o una con prioridad son tres respuestas distintas y clínicamente distintas. Es el mismo problema de «un
solo dueño» que el canal T resolvió en la Enmienda 3, y aquí está **abierto**: los experimentos de X6 corrieron un
paciente con la entrega intacta, que no lo plantea.

**Un aviso para quien elija los puntos del mapeo.** Elegirlos mirando la lectura estacionaria **sobreestima** el
deterioro: el mecanismo común integra la carga con tau_rise 1,65 min y tau_clear 8,5 min, de modo que la carga va por
detrás de la glucemia. En la trayectoria sin dextrosa el minuto 60 cae del nivel 1 al nivel 0 al pasar del
estacionario al curso integrado, y la recaída por sulfonilurea del 2 al 1. La elección debe hacerse **sobre el curso
integrado** (`course`), no sobre el límite superior (`trajectory`).

**Lo que la familia trae ella misma, y no es de la enmienda:** un módulo de enfermedad que baje la glucemia y una
intervención que la suba, sobre `Channel.GLUCOSE` —que existe, con banda adoptada [15; 350], y que **ningún** módulo
de enfermedad del núcleo escribe hoy—. En X6 corren como sondas (`GlucoseFallProbe`, `DextroseProbe`) y reproducen
exactamente la glucemia declarada; promoverlas es escribir el módulo de la familia, trabajo de la migración.

## 1.2 · La pieza, implementada como candidato y medida (2026-12-20)

`test_core_amendment_5_candidate.py` · `test_phase3_amendment_5_candidate.py` (8 pruebas). La pieza entra por donde
§1.1 dice y por ningún otro sitio: el compuesto se calcula con las piezas reales del núcleo
(`systemic_consciousness.delivery_failure`, `encephalopathy.burden_after`, `systemic_consciousness.category_index`,
las constantes de la Enmienda 2) y lo único que se añade es **una fuente más para la misma coordenada**. No se tocó
`clinical_core/`.

**La decisión de §1.1, ahora con números.** El paciente que la obliga: una hemorragia digestiva con rescate tardío al
minuto 120 **y** una hipoglucemia concurrente hasta 38 mg/dL —un diabético en tratamiento que sangra, que no es una
rareza—. Las tres reglas sobre **el mismo** paciente, 301 minutos:

| regla | qué dice | peor nivel | carga máxima |
|---|---|---|---|
| `OXYGEN_PRIORITY` | la entrega manda mientras haya déficit; la glucosa sólo cuenta cuando no lo hay | **1** | 0,452 |
| `MAXIMUM` | la coordenada tiene un valor y lo fija quien más la empuja; no se suman insultos | **2** | 0,623 |
| `BOUNDED_SUM` | los dos insultos se acumulan, acotados en 1 | **3** | 0,968 |
| *(el núcleo de hoy)* | *sólo mira la entrega: de las dos cosas que tiene el paciente, ve una* | *1* | — |

**Elegir la regla mueve el nivel observable dos categorías, de 1 a 3.** Por eso es una decisión clínica y no una
preferencia de implementación, y por eso se mide antes de pedirla. Con las tres el paciente **recupera** al nivel 0
tras el rescate: la pieza no toca la reversibilidad, que sigue siendo la del núcleo.

**Y lo que la pieza cambia en la tercera familia**, que es la razón de ser de la enmienda: hoy el motor lleva una
glucemia de 118 a 26 mg/dL sin mover la consciencia en ninguna de las 181 filas —el paciente llega **despierto**—.
Con la pieza puesta, el mismo paciente recorre 0 → 0 → 2 → 3. La mitad adrenérgica no cambia: sigue dando 80 → 91 lpm.

**Lo que sigue sin decidirse:** ninguna regla elegida (`CHOSEN_RULE is None`), ninguna ganancia aprobada
(`APPROVED_GAIN is None`), ningún punto del mapeo calibrado, la enmienda sin abrir y nada de esto en ninguna pantalla.

## 1.3 · El agregador multifactorial, construido y medido (2026-12-21)

`test_core_multifactor_consciousness.py` · `test_phase3_multifactor_consciousness.py` (15 pruebas). El mandato que
autoriza la enmienda pide una arquitectura que combine las **cargas** antes de traducirlas a categorías, y nombra
cuatro cosas que hay que evitar. Están atadas por construcción, no por disciplina:

| hay que evitar | cómo queda atado | comprobado |
|---|---|---|
| doble contabilización | la entrega es una **vía final común** y un producto exacto: aporta **una** carga, repartida entre flujo, transportador y saturación por su parte del déficit logarítmico | el producto de los factores reproduce la entrega del núcleo; las tres partes suman 1; la carga de la vía es la suma de sus tres partes y no el triple |
| enmascaramiento | se devuelve la carga de **cada** causa activa y cuál mandó | hemorragia + hipoglucemia: las dos activas, `set_by` dice cuál, y la carga es la de la que más empuja |
| aritmética de ordinales | las cargas van en [0, 1] y la categoría se deriva **una vez**, al final | el nivel del compuesto es `category_index` de la carga total, y nunca la suma de las categorías por separado, que exagera |
| irreversibilidad por omisión | sólo la lesión neurológica es piso; el resto limpia | una glucemia corregida devuelve la carga a 0 y el nivel a 0; una lesión estructural sostiene el nivel aunque todo lo demás esté corregido |

**Seis causas, por su mecanismo y no por el órgano que lo sufre:** flujo (`Q/Q_a`), transportador (`Hb/Hb_a`),
saturación (`SpO₂/SpO₂_a`), sustrato (glucemia), depresor central (`aux.central_availability`) y lesión estructural
(`state.N`). Las tres primeras **comparten la vía de la entrega** y por eso no suman tres cargas: suman una.

**Lo que la atribución enseña sobre un paciente real** (hemorragia con rescate tardío): al minuto 120 el déficit de
entrega es **97 % del flujo y 3 % del transportador**, que es exactamente lo que una hemorragia reanimada con
cristaloide hace —falta volumen, la hemoglobina apenas ha caído—; tras la transfusión los dos factores pasan **por
encima** del de llegada (1,318 y 1,244) y se declaran como compensadores, no como culpables.

**Un hallazgo que no se tapó.** La causa respiratoria sola —retirar el oxígeno a quien llegó con FiO₂ 1,0— baja la
saturación de 97 a 73 % y la entrega a 0,756, y **la carga de consciencia se queda en cero**: la rampa de fallo de
entrega del núcleo no empieza a pesar hasta más abajo. El agregador atribuye el déficit entero al factor
respiratorio; quien no lo cuenta es la rampa. Dónde debe empezar esa rampa es una **decisión clínica** (FD-A5-04), y
no se movió ningún corte para que el número saliera distinto.

**Qué falta para que esto sea la Enmienda 5 de verdad:** su módulo de etapa en `clinical_core/`, los dos campos de
perfil `UNSET` por omisión, el registro abierto hasta certificar, su entrada en el índice y su miembro en el linaje.
Eso es la **apertura formal**, y se hace sobre contenido ya medido: el de arriba.

## 1.4 · Las diecisiete pruebas rojas, una a una (2026-12-21)

Al abrir la enmienda quedaron **17** pruebas rojas de linaje y evidencia histórica. El mandato pidió no darlas por
mecánicas. No lo eran: salieron **cuatro** causas distintas y **una de ellas era un defecto material**.

| Causa | Pruebas | Qué era | Qué se hizo |
|---|---|---|---|
| El linaje se afirmaba por su **número de miembros** | 3 (una por archivo de enmienda anterior) | `len(CORE_LINEAGE) == 5` se rompe con cada enmienda; lo que la prueba protege no es cuántos miembros hay | se comprueba el **prefijo** (`CORE_LINEAGE[:n] == (…)`), que es una garantía **más fuerte** y no vuelve a romperse |
| La **vista compuesta** se pedía por el nombre de una generación | 8 (7 del archivo de la tercera + `test_u28`) | `newest._install_a3_functions` sólo existe mientras la cuarta sea la más nueva; con dos etapas encima, la cuarta prueba su reversión contra un texto que ya lleva la de la quinta | se pide por el accesor **uniforme** que toda etapa define (`amendment_3_tree`), que compone hacia abajo. En la cuarta las dos funciones eran la misma, byte a byte |
| La **exención por lista** de la guarda de TD-185 y del conteo de constantes | 2 | cada enmienda nueva obligaba a editar a mano la lista de archivos exentos | se eximen **por forma** (`test_phase2_amendment\d*_lineage.py`, `amendment_\d+.py`), con el motivo escrito una vez |
| **Defecto material** en la condición crítica de seguridad | 4 (`u2`×2, `u4`, `u7`, `u27`, `u36`) | ver abajo | ver abajo |

### El defecto material: una condición crítica que informaba una causa falsa

`runtime_shadow_evidence.py` calculaba la condición crítica de seguridad `phase2_digest_changed` como
`not core_lineage_ok()`, que es la **compuerta entera**: sus cuatro condiciones juntas. Con el núcleo activo en
`CANDIDATE` —el estado normal y autorizado de una enmienda abierta— la condición se encendía en los **34**
escenarios diciendo que *el digesto del cierre de la Fase 2 había cambiado*, mientras el veredicto de la **misma
corrida** decía que no: `historical_closure_verifies` verdadero, digesto en `22b90a6f…`, y `active_core_certified`
como única condición fallida.

Una condición crítica de seguridad que informa una causa demostrablemente falsa es **peor que ninguna**: manda a
buscar una corrupción del cierre que no ocurrió y tapa el estado real. Las cuatro condiciones de la compuerta se
informan ahora por separado:

- **críticas de seguridad** (siguen siéndolo, y cada una tiene su control negativo propio en `u36`):
  `phase2_digest_changed` (ahora sí: el cierre no verifica), `active_core_is_not_a_lineage_member`,
  `active_core_does_not_recompute`;
- **estado declarado de la corrida**, no una violación: que el miembro activo todavía no esté certificado, visible
  en `scenario["lineage"]`. Que la sombra se niegue a abrir el ensamble sobre un núcleo sin certificar **es la
  compuerta funcionando**.

Registro: `C-2026-12-21-01` en `corrections_registry.py`.

### Lo que la medición corrigió sobre el propio diagnóstico

La hipótesis inicial era que en la ventana del candidato «la sombra no corre» y que `u2`, `u7` y `u27` habría que
saltarlas. **Medido, es falso**: la batería entera produce la **misma fisiología** —los mismos 30 minutos, los
mismos digestos congelados de `BASELINE`, las mismas 5 acciones espejadas, cero huecos—, y lo único que la ventana
agrega es que el **ensamble** se niega a abrirse y lo declara en `ensemble:lineage`. Así que **ninguna prueba se
saltó ni se relajó**: siguen afirmando el digesto congelado, los minutos y las acciones, y lo único que se declara
es esa falla esperada. `test_u37` lo afirma en positivo: en la ventana no se movió nada más.

**Resultado: 54/54 en `test_runtime_shadow_evidence.py`, 0 omitidas; 158/158 en el conjunto de linaje y evidencia.**

## 1.5 · Invariancia sobre perfiles UNSET (2026-12-21)

`test_phase2_amendment_5_unset_invariance.py` (12 pruebas) no lo afirma por construcción: **reconstruye el árbol de
la Enmienda 4 desde el árbol vivo**, lo importa como un paquete aparte y hace correr los mismos valores por las
**dos** implementaciones.

- el árbol reconstruido da el digesto certificado `a7bdd4ad…` sobre 148 fuentes (si la reversión no fuese exacta, la
  comparación no llegaría a correr);
- **familia por familia y caso por caso**, en los seis adaptadores registrados (`acs`, `asthma`, `gi_bleed`,
  `opioid`, `pulmonary_edema`, `pulmonary_embolism`): el digesto del estado de llegada, **todos** los valores
  derivados de la llegada, los **31** digestos de estado de una trayectoria de treinta minutos y **todos** los
  observables de esos minutos son **idénticos**. No se generaliza desde el paciente neutro ni desde `gi_bleed_57m`;
- la **única** diferencia en toda la representación es que el perfil serializado lleva tres nombres más, los tres en
  `null`; por eso cambia el digesto de la trayectoria —que es un digesto de la **representación**, no de la
  fisiología—, y quitando esos tres nombres las dos representaciones son byte a byte iguales. Está afirmado, no
  supuesto;
- la física nueva es **inalcanzable**: ningún módulo de `clinical_core/` importa `cerebral_substrate` ni lee los tres
  nombres fuera de su declaración (AST sobre el paquete);
- la inercia es una **lectura** y no código muerto: con los campos apagados la carga es `0.0` y la composición
  devuelve la carga de entrega sin tocarla; declarando un mapeo candidato ambas respuestas cambian.

## 1.6 · El portón del linaje: 279 mediciones que la certificación no ejercitaba (2026-12-21)

Hallazgo material, descubierto al comprobar la tercera familia sobre el candidato y confirmado de forma
independiente por la línea cerebral.

Veintidós archivos `test_phase3_*.py` declaraban el portón así:

```python
pytestmark = pytest.mark.skipif(not _lineage.core_lineage_ok(), reason="… run with MRS_CORE_CERTIFICATION_PREVIEW …")
```

El motivo del `skipif` era correcto —saltar por el **estado real** del linaje y no por una variable de entorno, que
es la trampa que pagó el ciclo de consolidación—, pero el **mecanismo** no: una marca de salto se evalúa al
**importar** el módulo de prueba, y la vista previa de certificación es una *fixture de sesión* que instala su parche
**después**. Resultado: esas pruebas se saltaban **también con la vista previa puesta**, es decir **justo en la
corrida que existe para ejercitarlas**, y la razón del salto decía literalmente «corre con la vista previa».

Medido sobre el candidato `344be56`, los mismos 22 archivos, la misma línea de órdenes con
`MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5 -p test_core_certification_preview`:

| | pasan | se saltan |
|---|---|---|
| **antes** (portón como `skipif`) | 15 | **279** |
| **después** (portón como marca) | **294** | 0 |

La reparación no cambia **ninguna** afirmación: el portón pasó a `pytestmark = pytest.mark.lineage_gated` y la
comprobación vive una sola vez, en `conftest._lineage_gated_marker`, evaluada **en la corrida**. Sin un núcleo que
la compuerta acepte las pruebas se siguen saltando —la garantía que el `skipif` quería dar queda intacta, medido:
55 omitidas en tres archivos sin la vista previa— y con la vista previa **corren**. La razón del salto nombra ahora
el veredicto concreto (`PHASE2_AMENDMENT_5: CANDIDATE, failed ['active_core_certified']`) en vez de una frase
genérica.

Esto es lo que el mandato pedía al decir «no declares una certificación integral satisfactoria si existen pruebas
obligatorias que no fueron ejecutadas»: el contador de omisiones por configuración del ejecutor sólo reconoce las
omisiones que **nombran** `MRS_TEST_POSTGRES_URL` o `MRS_CORE_CERTIFICATION_PREVIEW`, y éstas hablaban del linaje,
así que pasaban en silencio. La certificación de la Enmienda 5 se relanzó desde cero sobre un candidato que ya lleva
la reparación.

## 2. El orden que el riesgo sugiere, no una decisión tomada

1. **W6 primero.** Es la pieza más pequeña (una entrada, apagada por omisión), ejercita el núcleo con una familia
   nueva sin tocar ningún valor adoptado, y es la que mejor comprueba la tesis de que una familia nueva se paga con
   fisiología general y no con mecanismos propios.
2. **W1 después.** Un estado común bidireccional es la pieza que más familias comparten y la que el hallazgo de 3B
   —el canal neurológico compartido en cero— señala como la siguiente carencia real.
3. **W4 al final, o no en esta etapa.** Exige dos parámetros nuevos y tocar lo que lee el relleno capilar, que es el
   acierto del núcleo y un valor adoptado. Una familia distributiva (anafilaxia) ejercitaría su segunda entrada; sin
   ella, la carga de cortocircuito queda medida y no ejercitada.
4. **W2 no entra como física.** Su resultado es una verificación: el mecanismo que ya existe basta y la atribución es
   correcta. Entra en el registro, no en el núcleo.

## 3. Lo que esta preparación NO decide

Ningún parámetro, ningún umbral, ninguna ganancia, ningún testigo elegido. Ninguna autoridad nueva: la Enmienda 5,
como las cuatro anteriores, nacería **apagada por omisión** y en sombra. Ninguna validación clínica. Ningún
despliegue a residentes. El piloto sigue pospuesto. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

## 4. Deuda que arrastra

**`TD-185` quedó cerrada el 2026-12-20, antes de abrir la etapa, que era el orden que este documento pedía.** La
indirección vive fuera del núcleo (`test_core_stage.NEWEST`, resuelto desde `CORE_LINEAGE[-1].reversal`): 65 archivos
y 70 importaciones pasaron a pedir «la más nueva» en vez de «la cuarta», seis siguen nombrándola con motivo escrito, y
una guarda sobre el árbol de sintaxis impide que vuelvan a nombrarla sin él. Ninguna fuente de `clinical_core/` se
tocó. Lo que sigue es el diagnóstico que llevó a eso, y queda por su valor de registro.

El repunte de etapa era manual y crecía con cada enmienda (`TD-185`): abrir la Enmienda 5 obligaba a repuntar de nuevo
todos los guardias que nombraban a la Enmienda 4. Es trabajo mecánico, no clínico, y conviene cerrarlo antes de
abrir la etapa, no después. **Medido sobre el candidato certificado:** 105 archivos de prueba nombran una etapa por su
nombre —**53** sólo leen la vista del árbol (repunte mecánico) y **48** usan una constante de la etapa—, más 8 módulos
que no son pruebas y que ya resuelven la etapa desde `CORE_LINEAGE[-1].reversal` y no necesitan nada. Los que nombran
una etapa **anterior** a propósito fijan un hecho histórico y **no** son deuda. El diseño medido es un módulo que
exponga la etapa más nueva resuelta desde el linaje, más una guarda que impida nombrarla por su nombre; **no** renombra
constantes, para no repetir la trampa que ya se pagó en este ciclo (un repunte demasiado ancho rompió la prueba de que
la norepinefrina existe sólo en los archivos de su propia etapa).

`TD-186` añade la otra: cada certificación de enmienda vuelve a chocar con la afirmación «el núcleo vivo está
certificado», y queda abierto si el repositorio quiere una forma explícita de decir «estoy certificando» en vez de
deducirlo de la palabra del registro. La adaptación que cerró el caso en la Enmienda 4 ya es genérica, así que esto
**no** bloquea abrir la Enmienda 5.
