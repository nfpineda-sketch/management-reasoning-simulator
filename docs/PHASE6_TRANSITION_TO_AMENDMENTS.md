# Fase 6 · `phase6_mechanisms` es transitoria, y ahora está comprobado

**Fecha:** 2026-12-28 · **Mandato:** punto 3 («integración del motor fisiológico») · **Estado:** medido, sin
promover nada · **Deuda:** `TD-568`

## 1. El requisito, y por qué medirlo

El punto 3 del mandato dice con todas sus letras:

> «El paquete `phase6_mechanisms` debe ser una infraestructura experimental transitoria, no un segundo motor
> permanente.»

Un requisito que nadie mide se incumple sin que se note. Y un paquete de mecanismos candidatos **no se convierte en
un segundo motor por decisión**: se convierte por acumulación. Basta que crezca, que la aplicación empiece a leerlo
y que nadie sepa qué condición lo retiraría. Por eso esto no es un documento que declare la transitoriedad: es una
**guarda ejecutable** (`test_phase6_transition.py`, 18 pruebas) que se pone roja el mismo día en que se rompa.

## 2. Los cinco modos de volverse un motor, cada uno con su guarda

| Qué lo convertiría en un motor | Cómo se mide | Medido hoy |
|---|---|---|
| Que una pantalla lo alcance por importaciones | el **mismo** cierre de importaciones de `test_integration_distance_analysis`, reutilizado | **ninguna pantalla** |
| Que escriba estado (`ChannelDelta`) | por AST, el constructor, no la mención | **ningún módulo** |
| Que un mecanismo no tenga enmienda de destino | contra los módulos **del árbol**, no una lista escrita a mano | **0 sin destino** |
| Que un mecanismo no tenga criterio de retiro | campo obligatorio por módulo | **0 sin criterio** |
| Que recalcule física que el núcleo ya calcula | imports reales, por AST | **6 de 8 leen el núcleo**; los 2 restantes no tocan canales |

Las guardas **muerden**: dos controles positivos comprueban que quitar un destino y añadir una fila huérfana ponen
roja la medición, y ambos restauran el estado.

La medición reutiliza el grafo de importaciones que ya existía en vez de construir un segundo medidor: dos
medidores del mismo grafo se contradirían, y la regla del proyecto es señalar una contradicción, no crear una
tercera versión. Una prueba comprueba que es el mismo grafo.

## 3. Lo que el paquete es, medido

Ocho módulos, 1 658 líneas. **Ninguno escribe un canal.** Son cantidades candidatas calculadas **sobre** las
primitivas del núcleo: seis lo importan y calculan con lo que ya hay; dos (`obstructed_source`,
`thoracic_haemorrhage`) no lo importan porque la logística hospitalaria y el hemotórax están fuera de la física del
núcleo. Fuera de las pruebas, el único consumidor es `phase5_families/bradycardia.py`, que es a su vez capa de
sombra, no aplicación.

Es decir: **no es un segundo motor, es una capa de lectura.** Eso no se declara aquí por primera vez: se mide.

## 4. Las ocho enmiendas independientes

El mandato pide preparar «la integración progresiva de los mecanismos candidatos al núcleo común mediante enmiendas
**independientes**, con invariancia, versionado y certificación». Cada módulo declara la suya, con sus canales y lo
que lo retiraría. Ninguna mezcla dos mecanismos y ningún módulo aparece en dos (comprobado).

| Enmienda | Mecanismo | Canales | ¿Exige elegir una magnitud? | Qué lo retira |
|---|---|---|---|---|
| `AMENDMENT_6_ARRIVAL_STATE` | `arrival_deficit` | V, L | **sí** | el núcleo lee el déficit declarado y el banco lo declara |
| `AMENDMENT_6_CONDUCTION` | `bradycardia` + `membrane_excitability` | K, N | **sí** | un módulo del núcleo escribe `Channel.K` con la membrana como sustrato |
| `AMENDMENT_6_CIRCULATORY_COLLAPSE` | `collapse` | V, P | **sí** | la regla del colapso se enciende con casos que la declaren |
| `AMENDMENT_6_CONSCIOUSNESS` | `consciousness` | N | no | el núcleo compone las causas y las tres lecturas se unifican |
| `AMENDMENT_6_HAEMORRHAGE` | `haemorrhage` | V, HB | no | el núcleo deriva la pérdida y los motores convergen |
| `AMENDMENT_6_LACTATE` | `lactate` | L | **sí** | el núcleo integra la concentración completa |
| `AMENDMENT_6_SOURCE_CONTROL` | `obstructed_source` | — | **sí** | hay caracterización institucional verificada |
| `AMENDMENT_6_THORACIC` | `thoracic_haemorrhage` | V, W | **sí** | una decisión docente elige el residual |

## 5. El hallazgo material

**Ninguna de las ocho es promovible hoy, y seis de las ocho no esperan código: esperan una decisión clínica.**

Los bloqueos están nombrados uno por uno y ninguno los reabre. Los dos que el mandato del 2026-12-28 zanjó quedan
registrados tal cual:

- el **residual torácico** no se adopta —ninguna de las tres magnitudes—;
- la **basal común elevada del lactato** no se fija, y la fórmula heredada no es la referencia fisiológica.

Las dos únicas sin magnitud pendiente, `consciousness` y `haemorrhage`, están bloqueadas por cosas distintas:
`CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` y la convivencia de tres lecturas de consciencia, en la primera; la
divergencia de transfusión entre motores de la etapa 3B, en la segunda.

Esto encaja con lo que el mandato pide: «Mantén las decisiones de calibración definitiva y validación clínica
agrupadas para revisión posterior, sin convertirlas en bloqueos del desarrollo». Están agrupadas y nombradas, y el
desarrollo siguió: los mecanismos corren.

## 6. Lo que esto NO es

No es una promoción, no abre ninguna enmienda, no edita `clinical_core/` (comprobado contra el diff) y no declara
ningún mecanismo validado. **Promovible técnicamente, magnitud elegida y validado clínicamente son tres cosas
distintas**, se informan por separado y ninguna implica la siguiente; `clinically_validated` sale `False` en los
ocho. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y el piloto sigue pospuesto.

## 7. Verificación

CPython 3.11.18. `test_phase6_transition.py`: **18 aprobadas** (la guarda y sus dos controles positivos, destino y
criterio de retiro por módulo, independencia de las enmiendas, los tres estados separados, y que esta capa no edita
el núcleo ni el lector). El analizador se llama `test_phase6_transition_analysis.py` siguiendo la convención del
repositorio, para no mover el censo de módulos raíz.
