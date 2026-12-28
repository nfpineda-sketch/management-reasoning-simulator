# Fase 6 · La bradicardia sobre el núcleo común: el primer escritor del canal de potasio

**Fecha:** 2026-12-28 · **Mandato:** punto 1 («prioridad fisiológica») · **Estado:** candidato experimental, sin
autoridad, sin validación clínica · **Deuda:** `TD-567`

## 1. Qué resuelve

`TD-552` había medido que, en el motor heredado, variar el potasio de 2,0 a 9,0 mmol/L deja una trayectoria
**idéntica**; que la conducción vale cero en los cuatro casos; que el ritmo es siempre sinusal; y que ningún caso del
banco declara reserva cronotrópica. El mandato pide no quedarse en el diagnóstico: «construye mecanismos ejecutables,
intégralos experimentalmente y mide sus consecuencias».

La causa no era que faltara el canal. `clinical_core/integration.py` declara `Channel.K` (C12, mmol/L, límites
`(1.5, 9.0)`) con una nota textual del propio núcleo:

> «guard only; no module writes K yet»

**Faltaba el escritor.** `phase5_families/bradycardia.py` lo pone, fuera del núcleo, con la interfaz de provenance del
núcleo (`ChannelDelta`), igual que `runtime_tone_support` hizo con el soporte vasoconstrictor. Medido: ningún módulo
de `clinical_core/` escribe ese canal, y éste es el **primero** del proyecto que lo hace.

## 2. Los dos defectos que aparecieron al hacerlo ejecutable

Ninguno de los dos se encontró razonando: los dos aparecieron al correr los mecanismos candidatos sobre los cuatro
pacientes reales del banco.

**Primero: el bloqueo AV completo salía con conducción intacta.** `conduction_impairment` componía dos causas
—hiperkalemia y bloqueo farmacológico— y nada más. El paciente cuyo caso declara un bloqueo AV de tercer grado, con
`block: True` y escape explícito, no tiene ninguna de las dos: su potasio es normal y no lleva fármaco. Resultado:
deterioro 0,000, estado `intact`, ritmo `sinus`. El caso cuya **definición** es un bloqueo completo salía sin bloqueo.
No es que el mecanismo compusiera mal: la vía estructural no tenía entrada. Se añade como tercera causa independiente
(`STRUCTURAL_BLOCK_DECLARED`), que no se suma a las otras dos; un bloqueo anatómico no es ni una concentración ni un
fármaco. Con omisión 0, una llamada de dos argumentos da **exactamente** lo que daba: comprobado sobre 20 pares
`(potasio, bloqueo)`.

**Segundo: el escape del testigo pisaba el del paciente.** En bloqueo completo, `sustained_rate_bpm` devolvía el
`escape_bpm` del testigo (38 /min) aunque el banco declarara el de ese paciente (32 /min). Un escape declarado es un
dato del paciente y manda siempre; el del testigo es el que se usa cuando no hay ninguno. Un testigo nunca sobrescribe
lo que el caso dice de sí mismo.

## 3. Lo medido, caso por caso

| Caso | Causa | K (mmol/L) | K declarado | Bloqueo farmac. | Bloqueo estruct. | Deterioro | Estado | Ritmo | Escape | Sostenida | Reserva disponible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `bradycardia_ccb_68m` | ccb | 4,2 | **no** | 0,55 | 0,0 | 0,550 | `slowed` | sinus | 38 | 60,0 | 14,4 |
| `bradycardia_avb3_78f` | avb3 | 4,2 | **no** | 0,00 | **1,0** | 1,000 | `complete_block` | `complete_av_block` | **32** | **32,0** | **0,0** |
| `bradycardia_bb_54f` | bb | 4,2 | **no** | 0,60 | 0,0 | 0,600 | `high_grade` | sinus | 40 | 36,0 | 8,0 |
| `bradycardia_hyperk_63m` | hyperk | **7,6** | **sí** | 0,00 | 0,0 | 0,840 | `high_grade` | sinus | 38 | 36,0 | 20,0 |

Los cuatro pacientes dan **tres** estados distintos donde antes daban uno. La reserva disponible es **cero** en el
bloqueo completo y positiva en los demás: ésa es la pieza que el núcleo no podía ejercitar —la reserva existe o no,
pero ¿puede el paciente **usarla**?—, y hasta hoy ningún caso del banco la planteaba.

## 4. Lo que la medición deja a decisión docente

1. **Un caso de cuatro declara potasio.** Sólo `bradycardia_hyperk_63m` (7,6). Los otros tres entran con el valor
   neutro y su mecanismo del potasio queda **mudo por falta de entrada, no de mecanismo**. No se les inventa una
   cifra: un caso sin escritor **no recibe ninguno**. Que tres pacientes de una familia cuya fisiología depende del
   potasio no lo declaren es un hueco del **caso**.
2. **El bloqueo farmacológico de dos casos es un candidato de esta capa**, no un dato del banco. Los tres testigos dan
   tres deterioros distintos en esos casos, así que la magnitud es **material**: el estado de conducción de
   `bradycardia_ccb_68m` y `bradycardia_bb_54f` lo decide hoy un número que nadie eligió.
3. **Ningún caso declara `chronotropic_reserve_bpm`**, la entrada candidata que la Enmienda 4 abrió. El margen que
   esta capa usa (`CEILING_MARGIN_BPM = 40`) es suyo y provisional: sin él la pregunta «¿puede usar su reserva?» no se
   podría ni plantear, pero que exista el margen **no** significa que el paciente tenga esa reserva.
4. **El calcio no baja el potasio.** Estabiliza la membrana, y su efecto sobre la conducción es una decisión clínica
   **no tomada**: se declara como hueco (`MEMBRANE_STABILISER_WITHOUT_A_CHOSEN_CONDUCTION_EFFECT`) en vez de mapearse
   como corrección. Confundirlos daría un paciente que mejora por la razón equivocada.
5. **Marcapasos y cronotrópicos son huecos declarados.** Transcutáneo, transvenoso, atropina, isoprenalina,
   adrenalina, glucagón y emulsión lipídica actúan sobre la tasa sostenida, y mapearlos exigiría elegir magnitudes que
   nadie eligió.
6. **Las tasas de los que sí mueven el potasio** (insulina con glucosa, bicarbonato, salbutamol, diálisis) son
   candidatos provisionales de esta capa.

## 5. Lo que NO hace

No edita `clinical_core/`, ni el lector de órdenes, ni `family_engine.py` (comprobado por prueba contra el diff).
`live = False`; `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. El adaptador entra en `REGISTERED_ADAPTERS` (ahora
**diez**) y **no** en `ADAPTERS` (siguen **seis**), por la misma razón medida que los otros tres de la Fase 5: sus
contribuidores están en el registro de la Fase 5 y no en el del núcleo, así que `integration.from_spec` no los
reconstruye y sus magnitudes quedan fuera del digesto del núcleo. **Registrar no es certificar, y certificar no sería
validar clínicamente.** Ninguna pantalla lo lee; la puntuación no cambia; el piloto sigue pospuesto.

## 6. Verificación

CPython 3.11.18. `test_phase6_bradycardia_family.py`: **23 aprobadas** (canal y primer escritor, lo que el banco
declara, los dos defectos con su reproducción y su no-regresión, los cuatro pacientes, el calcio, y que registrar no
es autoridad). Con los archivos de registro y de sombra: **70 aprobadas**. Las guardas repuntadas (`9 → 10`
adaptadores, `tres → cuatro` de la Fase 5) conservan lo que protegían; la que exige que el mecanismo **no nombre
ningún caso** se conservó intacta y lo que se cambió fue el comentario, que sí lo nombraba.
