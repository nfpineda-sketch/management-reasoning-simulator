# Pacientes experimentales con mecanismos concurrentes

*2026-12-29. Punto 5 del mandato nocturno: «Construye también pacientes experimentales con mecanismos
concurrentes.»*

**Un paciente experimental de esta capa no es un caso.** No está en el banco (`clinical_cases.py` no se tocó), no
es candidato de revisión, **ninguna pantalla puede abrirlo**, y existe sólo para medir si los mecanismos comunes
componen. **Ninguna magnitud se inventa**: cada valor se copia de un caso del banco que ya lo declara.

## 1. La pregunta y el control

Si de verdad hay **un solo** núcleo fisiológico, dos mecanismos que llegan por vías distintas deben poder convivir
en el mismo paciente sin pisarse. Convivir **no** significa sumarse: puede haber interacción, y la hay o no según
la fisiología. Lo que no puede pasar es que uno anule al otro sin decirlo.

Cada combinación se mide junto a sus **ablaciones**: el base solo, cada mecanismo solo, y los dos juntos. Sin la
ablación, «el conjunto se mueve» no dice nada.

Paciente base: `gi_bleed_57m`. Mecanismos añadidos, con su procedencia:

| mecanismo | campos | copiado de | qué es |
|---|---|---|---|
| `obstruction` | `preload_fraction = 0,35` | `pulmonary_embolism_61m` | obstrucción al llenado |
| `reduced_pump` | `pump_reserve = 0,5` | `acs_70f_left_main` | reserva de bomba reducida (el único caso que la declara) |
| `acid_base_declared` | `arrival_bicarbonate = 18`, `arrival_paco2 = 33` | `opioid_35m` | los dos anclajes que GI deja en `None` |

## 2. Sin el mecanismo de la enfermedad no hay experimento

**El hallazgo que obligó a rehacer dos mediciones.** Corrido con `run(anchors, (), ...)` —sin los escritores del
adaptador— el paciente de la hemorragia digestiva **no mueve un solo observable en 61 minutos**: sistólica 88,
pulso 124, relleno 5,0, lactato 4,4, todo clavado. Con el escritor de su adaptador mueve **13** y la sistólica baja
de 88 a **72,4**.

Añadirle mecanismos concurrentes a un paciente congelado mide exactamente nada, y la primera versión de esta capa
lo hacía. También lo hacía la primera medición del agotamiento respiratorio, que por eso está **corregida** en
`docs/PHASE7_RESPIRATORY_EXHAUSTION.md`.

## 3. Lo medido: un mecanismo actúa y dos son inertes

Al minuto 60, con el sangrado corriendo:

| mecanismo | observables que mueve | efecto |
|---|---:|---|
| `obstruction` | **7** | sbp **−13,40** · map −9,95 · pulso **+4,65** · FR +0,14 · relleno **+0,61** · lactato +0,04 · **consciencia +1** |
| `reduced_pump` | **0** | inerte |
| `acid_base_declared` | **0** | inerte |

La obstrucción concurrente **cambia el nivel de consciencia** del paciente, que es el efecto más fuerte y el que
más importa clínicamente: una hemorragia con obstrucción al llenado no es una hemorragia más grave en grado, es un
paciente que además se deteriora neurológicamente.

**`pump_reserve = 0,5` no mueve nada.** Que un mecanismo sea inerte en un paciente no es por fuerza un defecto
—puede que esta familia no tenga por dónde leerlo—, pero **sí** es un defecto declararlo compuesto. Cuál de las dos
cosas es exige mirar el adaptador: queda como decisión de quien lo mantiene (`TD-613`).

## 4. Un defecto del propio clasificador, reparado

La primera versión devolvía **`ADDS_UP`** cuando uno de los dos deltas era cero, porque `0 + x == x`. Eso
**declaraba composición donde sólo actúa un mecanismo**, que es justo lo que esta medición existe para distinguir.
Ahora un mecanismo inerte se nombra inerte: `ONLY_ONE_ACTS_THE_OTHER_IS_INERT:<cuál>`.

**Consecuencia honesta: esta capa todavía no ha medido ninguna composición real**, porque de los tres mecanismos
disponibles sólo uno actúa sobre este paciente. Medir composición exige dos mecanismos activos a la vez, y eso
pide resolver antes el `TD-613`.

## 5. Lo que a GI le falta de verdad, y la hipótesis que la medición refutó

**Hipótesis de partida:** a la hemorragia digestiva le faltan los dos anclajes de llegada
(`arrival_bicarbonate`, `arrival_paco2`) que la embolia y el opioide sí traen, y por eso no puede medir su
respiración.

**Falso, medido.** Con los dos copiados el núcleo **sigue rehusando**. Lo que falta está en el **perfil de la
familia**, no en el paciente: `acid_base_active(profile)` exige las tres ganancias P2K-2, y en GI las tres son
`None`:

- `deficit_to_acid_gain` (opioide: 0,1617)
- `acid_clearance_tau_min` (opioide: 120)
- `acid_to_drive_gain` (opioide: 2,0)

Eso **cambia la naturaleza de la decisión**: no es un dato del caso que alguien olvidó poner, son **tres
magnitudes de la familia que nadie ha elegido**, y elegirlas es decisión clínica. Copiadas del opioide como sonda
reversible, GI deriva PaCO₂ **33,00 → 36,35** en 61 minutos. **Copiarlas no las elige** y no sería defendible como
elección: son ganancias de otra familia, con otra fisiología de llegada. La sonda enseña qué saldría, **no qué debe
salir**.

## 6. El núcleo valida la procedencia, y no se le falsea

El núcleo sólo admite declarar procedencia para **nueve** parámetros y desde **tres** fuentes
(`approved_family_default`, `explicit_case`, `synthetic_probe`). `arrival_bicarbonate` y `arrival_paco2` **no están
entre los nueve**: los casos que los traen los fijan por otra vía, sin registrar de dónde salen. En vez de
inventarles una fuente para que pasen la guarda, esta capa **declara que no se puede** — falsear la fuente sería
justo lo que la guarda existe para impedir.

## 7. Lo que esta línea NO hizo

- No inventó ninguna magnitud ni eligió ningún parámetro, testigo o ganancia.
- No declaró ningún caso en el banco ni en los candidatos de revisión.
- No tocó `clinical_core/`, el lector, `clinical_cases.py`, los baselines, `validation/` ni ningún registro sellado.
- No amplió ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
- No declaró equivalencia por el tamaño de una diferencia: informa el tamaño y no concluye de él.
- **Ninguna persona docente ha revisado nada de esto.** No está validado clínica ni educativamente.
