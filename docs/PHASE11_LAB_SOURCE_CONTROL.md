# Fase 11 · Los efectos del control definitivo de la fuente, en el laboratorio del candidato

**Rama** `phase-11-lab-source-control`, desde la cabeza publicada de `clinical-encounter-v0.13` (`b592e04d`).
**Encargo**: la prioridad textual del mandato docente vigente — «aumentar los ocho campos disponibles del entorno
experimental de GI, incluyendo hemoglobina, consciencia, equilibrio ácido-base, lactato dinámico y **los efectos del
control de la fuente**». De esa lista, los cuatro primeros los cerró `docs/PHASE11_LAB_FIELDS.md` (bloques P11-01 a
P11-05); el **único hueco que quedaba cerrable sin una decisión docente abierta** eran los efectos del control
definitivo de la fuente, y es lo que esta etapa cierra. Bloque **P11-06**.

**Lo que esta etapa NO es.** No es una certificación técnica, no valida clínicamente ninguna cifra, no aprueba
ningún parámetro y no elige ninguna magnitud. El candidato que corre sigue siendo `PHASE2_AMENDMENT_7`, cuyo propio
registro dice `CANDIDATE`. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`, el laboratorio sigue detrás de
`MRS_CANDIDATE_LAB` —apagada por omisión— y **ninguna persona docente ha revisado ninguna trayectoria**.

---

## §0 · El problema, dicho antes de la solución

P11-03 ya había traído al laboratorio el **registro** del control de la fuente —cuándo ocurrió, qué parte de la
fuente queda, cuánto se perdía por minuto antes y después— porque **ningún observable derivado lo publica**: un
residente ve la hemoglobina y el relleno, y **nunca** ve que el sangrado se detuvo. Lo que ese registro no dice es
justamente lo que el mandato pide: **qué cambió en el paciente** cuando el control ocurrió.

Y dentro de **una** corrida eso no se puede saber. La pendiente de la presión alrededor del minuto del control lleva
dentro la reanimación que corría a la vez, y en estos dos casos eso no es un detalle: **la hemostasia sólo es
alcanzable con sangre corriendo**, porque es la regla heredada la que decide el procedimiento
(`family_engine::_endoscopy_minute`: 60 minutos tras la consulta, y sólo con SBP ≥ 90 o con hemoglobina ≥ 7 o con
sangre corriendo). Atribuirle al control lo que la pendiente hace sería inventar, así que las pendientes se publican
igual y se dicen **como pendientes**.

## §1 · Cómo se mide el efecto, sin inventar nada

La capa declarada repite **el mismo insumo capturado**, por la **misma** primitiva única de repetición
(`_replay_trajectory`), con el contribuidor de la hemostasia endoscópica **quitado** de la lista, y compara las dos
corridas minuto a minuto. Misma llegada, mismo perfil, mismas órdenes, mismos minutos; **no se construye** ningún
curso, se **quita una intervención** de un insumo que ya existía.

Es exactamente la referencia que el cierre de la etapa 5 ya había declarado para medir el control —«el desenlace
fallido en el mismo minuto, que comparte exactamente la misma reanimación» (`docs/PHASE5_GI_CLOSURE.md` §4.1)—, y es
el mismo patrón de los dos testigos que P11-01 y P11-02 ya habían puesto en esta capa.

### §1.1 · El contrafactual **no** es un modelo del curso sin control: **es** ese curso

Medido, y es lo que sostiene todo lo demás. El curso contrafactual reproduce **hasta el último dígito** —los nueve
observables derivados y los doce canales de estado, el libro de sangre y el registro de la enfermedad incluidos, en
los **160** minutos— el que produce **el mismo encuentro jugado sin la interconsulta de gastroenterología**. Y los
dos insumos capturados son, quitado el contribuidor, **el mismo**: mismas anclas, mismo perfil, mismos minutos,
mismos contribuidores. Si esto no se cumpliera, todo lo de abajo sería una comparación contra un curso inventado
(`test_candidate_lab_source_effect.py::test_a1`, `::test_a2`).

**Coste**: 118–144 ms por lectura (dos repeticiones de 161 minutos). No hizo falta caché.

## §2 · El par, y por qué la transfusión está en él

| | brazo controlado | brazo no controlado |
|---|---|---|
| primera orden | `Consult gastroenterology for urgent endoscopy. Reassess in 10 minutes.` | `Reassess in 10 minutes.` |
| el resto | `Transfuse 2 units of packed red cells.` + tres reevaluaciones | **idéntico** |

La única diferencia es la primera orden. **Control negativo del propio montaje**: con la interconsulta pero sin
sangre —un litro de cristaloide— la regla heredada **difiere el procedimiento** y `endoscopy_at` sigue nulo en los
dos casos, de modo que pedir la endoscopia no basta para controlar la fuente (`::test_c4`). Por eso la transfusión
no es un adorno del par: sin ella no hay control que medir.

## §3 · Lo que separó, campo por campo

Control al minuto **60** en los **dos** casos; los dos brazos son **idénticos al último dígito hasta el minuto 59** y
**separan por primera vez en el 60**; sangre **no derramada 227,25 mL** en los dos; la identidad del volumen
—la sangre que no se derrama se queda en el volumen circulante— **se cumple exactamente** (227,25 mL contra
227,25 mL).

De las **37** cantidades que la capa compara, separan **10** y no separan **27**. De los **17 campos del panel**, lo
que ve quien revisa:

| campo del panel | varón de 57 · con → sin | mujer de 72 · con → sin | ¿lo ve un residente? |
|---|---|---|---|
| presión sistólica | **123 → 107** (+16,504) | **137 → 119** (+18,379) | **sí** |
| presión diastólica | **76 → 66** (+10,127) | **87 → 75** (+11,628) | **sí** |
| presión arterial media | **92 → 79** (+12,253) | **104 → 90** (+13,878) | **sí** |
| relleno capilar | **3,4 → 4,1 s** (−0,750) | **2,4 → 3,1 s** (−0,750) | **sí** |
| hemoglobina | 8,5 → 8,5 (−0,000883) | 8,2 → 8,2 (−0,000903) | **no**, y el núcleo **sí** separa |
| frecuencia cardíaca | 124 → 124 (0,0) | 112 → 112 (0,0) | no, y no separa |
| frecuencia respiratoria | 26 → 26 (0,0) | 24 → 24 (0,0) | no, y no separa |
| saturación | 97 → 97 (0,0) | 96 → 96 (0,0) | no, y no separa |
| nivel de consciencia | 0 → 0 (0,0) | 0 → 0 (0,0) | no, y no separa |
| las tres del gas | — | — | el núcleo **se niega** para este perfil (`GI-D3`) |
| las cuatro etiquetas | — | — | el núcleo no las produce |

Y las cuatro filas de **la fuente**, que ninguna celda del panel publica:

| | con el control | sin él |
|---|---|---|
| sangre derramada | **172,75 mL** | **400,0 mL** |
| parte de la fuente que sigue sangrando | **0,1** | **1,0** |
| minuto del control | **60** | **ninguno**, y lo dice |
| volumen circulante | **428,163 mL** | **200,913 mL** |

**Cuatro de los diecisiete campos del panel enseñan el efecto a quien lo mira**: las tres presiones y el relleno
capilar. Es la misma pareja —presión y relleno— que el cierre de la etapa 5 había declarado como la única que
distingue un control logrado de uno fallido.

### §3.1 · Tres hallazgos materiales

**(a) La hemoglobina separa y no se ve.** El núcleo sí la separa —diferencia máxima 0,000883 g/dL al minuto 92 en el
varón, 0,000903 al minuto 70 en la mujer— y el redondeo con el que un residente la lee (una décima, copiada del
motor heredado) lo **borra**: 8,5 contra 8,5. El signo, además, es el **contrario** del que se esperaría: con el
control la hemoglobina queda una pizca **más baja**. No es un defecto y la razón ya estaba medida en P11-01: una
hemorragia se lleva volumen y glóbulos **a la vez**, de modo que no cambia una concentración, y lo que separa
—los glóbulos no derramados, 0,0717 en el varón y 0,0727 en la mujer— se reparte en un volumen que también es mayor.
Quien mire la hemoglobina buscando el efecto del control **no lo verá**, y la celda lo dice.

**(b) La deuda de oxígeno no distingue el control.** Sale **idéntica al último dígito** en los dos brazos
(0,01542506788793776 en el varón, 0,015337390413737193 en la mujer), mientras la presión y el relleno separan.
Reproduce, **de forma independiente**, la limitación que `docs/PHASE5_GI_CLOSURE.md` §4.1 ya había declarado. No se
corrige: se mide y se dice (`::test_b7`).

**(c) La frecuencia cardíaca no puede enseñar el efecto en este par, y por una razón concreta.** En el brazo
transfundido está en su suelo (124 y 112, las cifras de llegada) en los **dos** brazos, así que no le queda sitio
para separarse. Y la transfusión es lo que hace alcanzable la hemostasia. Es decir: **el único brazo en el que el
laboratorio puede controlar la fuente es también el brazo en el que la frecuencia cardíaca está callada.** Sin
transfusión no hay control que medir; con ella, la frecuencia no distingue. Esto **no se arregla** aquí: hacerlo
sería tocar la regla heredada o elegir una magnitud.

### §3.2 · La cifra de sangre no derramada es una **lectura**, no un parámetro

Se reconstruye del propio libro de sangre de la corrida controlada: antes del control la fuente pierde 2,5 mL/min y
desde el control 0,25 mL/min, y la suma de las diferencias desde el minuto del control da **227,25 mL** exactos
(2,25 × 101 minutos). La prueba lo recompone minuto a minuto desde los canales, sin usar ninguna constante
(`::test_b6`). La pendiente que el registro de P11-03 publica —**2,4625 → 0,25 mL/min**— es la misma que la lectura
del efecto publica para esa fila, y una prueba lo exige: las dos lecturas leen el mismo núcleo (`::test_c3`).

## §4 · Los cinco desenlaces: **uno** se puede mostrar, y cuatro **no tienen observable aquí**

El encargo pide decirlo y no inventarlo. El procedimiento tiene **cinco** desenlaces declarados y este laboratorio
puede mostrar **uno**:

| desenlace | ¿tiene observable en el laboratorio? | por qué |
|---|---|---|
| `SUCCESSFUL_HAEMOSTASIS` | **sí** | el módulo de enfermedad del núcleo certificado aplica la fracción residual que el caso declara, y en **los dos** casos es **0,1**, que es exactamente la del desenlace exitoso (medido, `::test_d2`) |
| `PARTIAL_HAEMOSTASIS` | **no** | necesita otra fracción (0,4) y el módulo lleva **una** constante por caso. Elegir otra es elegir una magnitud |
| `FAILED_HAEMOSTASIS` | **no** | necesita que la fracción siga en 1,0 **tras** una hemostasia que el núcleo oyó. Una corrida sin hemostasia es idéntica en el libro de sangre, y un procedimiento que no ocurrió no es un procedimiento que falló |
| `REBLEEDING_AFTER_HAEMOSTASIS` | **no** | necesita que la fracción **vuelva a subir**, y nada en el módulo certificado puede subirla: medido sobre la corrida, la parte restante sólo baja y toma exactamente **dos** valores (`::test_d4`) |
| `REBLEEDING_THEN_REPEAT_HAEMOSTASIS` | **no** | necesita **dos** cambios de la fracción, que es por lo que no cabía en la forma anterior |

Los cinco nombres **no se escriben** en el laboratorio: son los cuatro de
`test_gi_source_control_stages.OUTCOME_NAMES` más el quinto de `test_gi_source_control_closure.REPEAT`, y una prueba
del arnés **fija** la copia contra su origen para que no haya una segunda declaración que se desvíe (`::test_d1`).
El calendario por minuto que sí produce los cinco vive en una capa de **sólo desarrollo** detrás de **su propia
compuerta**, apagada por omisión, y el laboratorio **no la nombra, no la lee y no importa sus módulos**: comprobado
sobre la fuente de los ocho archivos del paquete (`::test_e1`).

**Mostrar el desenlace exitoso no autoriza nada.** No significa que el laboratorio corra los cinco, ni que el
calendario esté cableado en ningún sitio, ni que la **puerta de gastroenterología de la página viva** —alcanzable
hoy y **nunca revisada**, `TD-377`— haya sido revisada. Cablear el rediseño o los cinco desenlaces sigue exigiendo
esa revisión antes, y **no se hace aquí**.

## §5 · La frontera de desarrollo, literal y dentro del dato

Controlar la fuente **nunca** significa paciente curado, sangrado detenido, manejo completo ni alta segura. El texto
no se reescribió: se **lee** del que ya estaba publicado (`candidate_lab.session.SOURCE_CONTROL_IS_NOT`) y viaja
**dentro** de la lectura, no en un comentario. La compuerta de presentación lo exige **palabra por palabra** y se
comprobó con tres roturas inyectadas, cada una de las cuales la hace hablar (`::test_f1`, `::test_f2`).

Y se añadió lo que faltaba decir de la lectura misma: **el contrafactual no es el desenlace fallido**. En la
contabilidad de la sangre del núcleo los dos dejan la fracción en 1,0 y son indistinguibles, pero un procedimiento
que nunca ocurrió y uno que falló no son lo mismo, y la lectura **no** dice mostrar el fallido.

El propio registro de P11-03 lleva ahora, dentro, por qué **no** es el efecto
(`the_record_is_not_the_effect`), para que no se pueda leer uno como el otro.

## §6 · Dónde vive cada pieza, y qué no se movió

| pieza | dónde | qué hace |
|---|---|---|
| la comparación | `runtime_shadow_families.source_control_effect_from_runner` (bloque **P11-06**) | repite el insumo capturado sin el contribuidor de la hemostasia por la **primitiva única** y compara las dos corridas |
| la entrega | `runtime_shadow.ShadowSession.source_control_effect` | la publica para un lector de **fuera** de la capa |
| la presentación | `candidate_lab/source_effect.py` (nuevo, del paquete, no un módulo raíz) | la procedencia por campo —**reusada** de `bedside.FIELDS`, no una segunda— y el redondeo con el que un residente la leería |
| el encuentro | `candidate_lab.session.LabSession.source_control_effect` | la pide **por atributo** (`getattr(self.enc.shadow, ...)`): este paquete **no importa** la capa |
| la página | `candidate_lab/ui.py` | una sección nueva, tras la de la fuente |

**La extracción de canales se factorizó** (`_channels_of_state`) para que el efecto lea **exactamente lo mismo** que
el panel y no una segunda versión; `state_channels_from_runner` la llama y devuelve lo de siempre.

**No se tocó**: `clinical_core/`, el lector (`family_parser.py`, `active_order_context.py`), `family_engine.py`,
`clinical_cases.py`, `cognitive_generator.py`, `validation/`, los baselines, las concesiones, las instantáneas, los
registros sellados de `docs/revision/`, las guardas de aislamiento, `app.py` ni el perfil del adaptador registrado.
Ninguna magnitud clínica elegida. Ninguna autoridad ampliada. El censo de módulos raíz sigue en **370** (el módulo
nuevo del paquete no es raíz, y el arnés es `test_*`).

## §7 · Verificación

| qué | resultado |
|---|---|
| `test_candidate_lab_source_effect.py` (nuevo) | **46 pasan / 46** |
| `test_candidate_lab.py` + `test_shadow_core_isolation.py` | **79 pasan / 79** |
| `run_regressions.py` | **56 / 56** (10 retiradas, no corridas) |
| censo de módulos raíz | **370**, sin mover |
| `test_integration_cost.py` | **46 / 46** tras regenerar el documento con su propia herramienta |
| `test_phase3_site_isolation.py` | 5 saltadas (sin la vista previa de certificación) |
| `test_shadow_observability.py` | **57 rojas / 35 verdes**, idéntico en `b592e04d`: **previas** |
| `test_runtime_shadow_families.py` | 1 roja, idéntica en `b592e04d`: **previa** |
| la página se dibuja (`AppTest` sobre el propio atajo) | **sin una sola excepción**, con la sección nueva, la cifra, la frontera y los cinco desenlaces en ella |

El documento generado `docs/PHASE3_INTEGRATION_COST.md` se regeneró con su generador
(`test_integration_cost_analysis.py`): cambió **una línea**, **+5 nodos y +9 aristas**, que son exactamente las
funciones nuevas. `test_physiology_provenance.py` y `test_decision_reconciliation_analysis.render()` no produjeron
ninguna diferencia.

## §8 · Decisiones que esto deja planteadas y **no** resuelve

- **`TD-377`** — la **puerta de gastroenterología de la página viva** sigue alcanzable y sigue sin revisar. Esta
  etapa no la toca y no la necesita: el laboratorio no es la página viva. Cablear el rediseño o los cinco
  desenlaces en cualquier sitio exige esa revisión **antes**.
- **La compuerta del estudio de los cinco desenlaces y el proceso del laboratorio.** Hoy el laboratorio **no** se
  niega a correr en un proceso que nombre `MRS_PHASE5_GI_SOURCE_CONTROL`: no hace falta, porque no importa el
  estudio ni nombra la compuerta, y una prueba lo comprueba sobre la fuente. Añadirla como **decimocuarta**
  condición sería estrictamente más cerrado y movería la cuenta publicada de «trece condiciones» en seis sitios,
  uno de ellos `app.py`. **No se tomó**: es una decisión docente, y la alternativa medida es la que está puesta.
- **Que la frecuencia cardíaca no pueda enseñar el efecto** en el único brazo donde el control es alcanzable
  (§3.1 c). Resolverlo exige tocar la regla heredada de la endoscopia o elegir una magnitud: ninguna de las dos
  cosas está autorizada.
- **`GI-D3`** sigue abierta y las tres celdas del gas siguen `CORE_REFUSES_FOR_THIS_PROFILE`, también en esta
  lectura: el gas no entra como efecto porque no entra como campo.
- **`C-D4`** sigue abierta: la consciencia se compara como el **nivel entero** que el núcleo publica, y la palabra
  no se inventa aquí tampoco. En este par el nivel **no separa**.
- **Nadie ha revisado ninguna trayectoria de este laboratorio.** Lo que esta etapa entrega es una lectura con su
  procedencia, no un juicio clínico sobre ella.
