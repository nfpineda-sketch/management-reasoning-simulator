# Enmienda 8 del núcleo común — la cascada de entrega de oxígeno hasta el lactato

**Estado: `CANDIDATE`. No certificada, no validada clínicamente, no validada educativamente.**
Registro: `docs/revision/PHASE2_AMENDMENT_8.json`.
Digesto del núcleo: `ddb546186e49dccb7dc151c05d7e74e8cfae4b372fb32d94e7e82ca24ddfaf5b` sobre **156** fuentes.
Predecesora: `PHASE2_AMENDMENT_7` (también `CANDIDATE`), digesto
`b941a298bba50b817a307f6ec4eebb98c2778dee30a3523c45aa30a29e882e08` sobre 154 fuentes.

Autorización: mandato docente del 2026-12-31 — «La fisiología de GI debe incorporar **efectivamente** la entrega de
oxígeno a la cadena causal que determina el metabolismo y la evolución del lactato. **Autorizo construir la enmienda
necesaria.**» — junto con su regla expresa: «Antes de añadir campos al estado, comprueba cuáles son cantidades
fundamentales que deben conservarse e integrarse y cuáles pueden derivarse del estado existente. **No dupliques una
cantidad que ya puede calcularse de forma canónica.**»

---

## 1. Lo primero que hay que decir: la cadena ya existía

El mandato contemplaba este desenlace y pedía decirlo si ocurría. **Ocurrió, en parte.**

La cadena causal **entrega → metabolismo → lactato está en el núcleo certificado y se ejecuta sobre el perfil de
GI** desde antes de esta etapa. Medido (`test_gi_oxygen_cascade_analysis.py::test_b1`), sobre `gi_bleed_57m`,
escritor de la hemorragia, sin tratar, con el perfil comprometido:

| minuto | `output_rel` | `delivery_rel` | déficit efectivo | `D` (deuda) | lactato | MAP |
|---|---|---|---|---|---|---|
| 0  | 1,0000 | 1,0000 | 0,0000 | 0,0000 | 4,4000 | 65,33 |
| 10 | 0,9701 | 0,9700 | 0,0300 | 0,1351 | 4,4002 | 63,38 |
| 30 | 0,9113 | 0,9103 | 0,0897 | 1,3027 | 4,4061 | 59,54 |
| 60 | 0,8252 | 0,8219 | 0,1781 | 5,2787 | 4,4455 | 53,91 |

Las siete cantidades se mueven en cada uno de los sesenta minutos. La premisa de que «ninguna sonda crea el canal del
oxígeno» resultó **falsa al medirla**: el canal es `D`, un campo conservado de `CoreState`, y `delivery_rel`, una
derivada de `Derived`. **Ninguno de los dos es un campo de `AuxiliaryState`**, que es exactamente por qué un censo de
los 12 campos de `aux` los perdió. La contradicción entre las dos fuentes se resuelve así, y las dos eran ciertas.

Lo que **sí** faltaba son tres cosas, y son lo único que esta etapa hace. Ver §3.

## 2. Qué es fundamental y qué es derivable

El mandato pide comprobarlo antes de añadir nada. Medido
(`test_gi_oxygen_cascade_analysis.py::test_a1`, `::test_a2`; tabla `oxygen_cascade.CASCADE_QUANTITIES`):

| cantidad | clase | dónde se lee hoy |
|---|---|---|
| flujo (gasto relativo) | derivada | `Derived.output_rel` |
| **contenido arterial** | derivada | *no tenía lectura*: multiplicado dentro de `relative_delivery` |
| entrega | derivada | `derived.relative_delivery`, `Derived.delivery_rel` |
| entrega efectiva (índice) | derivada | `derived.effective_delivery` |
| demanda | derivada + campo auxiliar | `derived.oxygen_demand`, `AuxiliaryState.oxygen_demand` |
| reserva de extracción | parámetro del perfil | `CoreProfile.oxygen_extraction_reserve` |
| extracción requerida | derivada | `derived.oxygen_balance().required_extraction` |
| entrega crítica | derivada | `derived.oxygen_balance().critical_delivery` |
| déficit efectivo | derivada | `derived.effective_oxygen_deficit` |
| **deuda acumulada** | **CONSERVADA** | `CoreState.D`, integrada en `integration._oxygen_debt` |
| exceso de lactato | derivada | `derived.lactate_excess` |
| **producción de lactato** | derivada | *no tenía lectura*: sumada dentro de `lactate_after_minute` |
| **aclaramiento de lactato** | derivada | *no tenía lectura*: sumado dentro de `lactate_after_minute` |

**Sólo `D` es fundamental.** Y no es una afirmación: dos cursos distintos llegan a la misma entrega con deudas
distintas (medido con `untreated_60` contra `aggressive_volume`), así que ninguna función del estado final la
recupera. Todo lo demás es función del estado y **esta etapa no lo duplica**: añade **cero** campos de estado,
comprobado sobre `CoreState` y `AuxiliaryState` (`test_phase2_amendment_8_lineage.py::test_a5`).

## 3. Lo que esta etapa sí añade

### 3.1 El contenido arterial gana lectura canónica

Estaba multiplicado dentro de `relative_delivery`, y `gas_exchange_architecture.CHANNELS` lo declaraba así:
`oxygen_content` → «*none as a state: Hb x SpO2 inside relative_delivery*». La consecuencia práctica es que el núcleo
no podía decir **si una entrega que cayó lo hizo porque la bomba movió menos sangre o porque la sangre llevaba menos
oxígeno**, que es justo lo que distingue una transfusión de un vasopresor. Medido al separarlos (minuto final de cada
escenario, `gi_bleed_57m`):

| escenario | flujo | contenido | lactato |
|---|---|---|---|
| sin tratar (60 min) | ×0,8252 | ×0,9960 | 4,4455 |
| 2 U de glóbulos en 60 min | ×1,3624 | ×1,2631 | 4,4000 |
| 2 L de cristaloide en 20 min | ×0,9777 | ×0,9682 | 4,4008 |
| manejo definitivo (120 min) | — | — | 4,4000 |

El cristaloide **baja** el contenido mientras sube el flujo: la anemia dilucional ya estaba en el núcleo y ahora se
puede leer. **No introduce ninguna magnitud**: es el mismo producto, factorizado.

### 3.2 Producción y aclaramiento se leen por separado

`lactate_after_minute` devolvía los dos términos sumados. `oxygen_cascade.lactate_terms` los devuelve aparte:
producción `= debt_to_lactate_gain × D`, aclaramiento `= exceso / lactate_clearance_tau_min`. **Son los mismos
números que la función ya escribía**, probados contra su propio resultado.

### 3.3 La regla de adecuación del aclaramiento — el único defecto estructural

`excess / tau` se resta cada minuto **sea cual sea el estado de oxígeno**: un paciente con la extracción agotada
aclara lactato exactamente al mismo ritmo que uno con entrega adecuada. Medido
(`test_gi_oxygen_cascade_analysis.py::test_c3`), con la severidad de llegada candidata de la propia familia
declarada como sonda sintética (razón de entrega 0,34, reserva 2,5, deuda 20,0, exceso reversible 3,4, tau 120):

| | minuto 0 | minuto 60 |
|---|---|---|
| índice de entrega | 0,340 | 0,229 |
| déficit efectivo | 0,150 | 0,428 |
| deuda acumulada | 20,0 | 37,3 |
| **lactato** | **4,400** | **3,790** |

**El paciente empeora por todas las cantidades de la cascada y su lactato mejora**, porque el aclaramiento
(3,4 / 120 = 0,0283 /min) supera a la producción (0,000556 × 20 = 0,0111 /min). Esto es exactamente lo que
`FD-LAC-06` prohíbe —«*active bleeding + persistent/worsening inadequate oxygen delivery must NOT produce a sustained
declining lactate trajectory*»— y hoy esa prohibición vive **fuera** del núcleo, como regla de aceptación de
candidatos: nada dentro del núcleo la hace cierta.

La regla `LACTATE_CLEARANCE_SUSPENDED_WHILE_EXTRACTION_IS_EXHAUSTED` la hace cierta **desde dentro**, con un factor
binario (`0,0` con déficit positivo, `1,0` sin él) sobre un término que ya existía: **ninguna magnitud nueva**.
Medido (`::test_c4`), con la regla el lactato de esa misma trayectoria **sube**.

**La regla está definida y NO elegida.** `CoreProfile.lactate_clearance_adequacy_rule` es `None` por omisión y
**ningún adaptador registrado la declara** (comprobado sobre los seis). Qué familia la declara es una **decisión
docente pendiente**.

## 4. La segunda decisión delegada: la demanda metabólica de llegada

El mandato autorizó una referencia neutra como control, candidatos explícitos sustentados en las características del
paciente, y prohibió expresamente adoptar 1,6 porque una sonda produjera más respuesta del lactato.

**Resultado: la demanda está IDENTIFICADA, y no hace falta región.** `gi_reference.demand_band` es **degenerada**
—inferior = medio = superior = **1,0**— para **los dos** casos, y lo está por cuatro hechos citados a su línea del
repositorio: temperatura 36,5 / 36,6 (afebril, `clinical_cases.py:882`), «*Awake and oriented*» / «*Alert,
oriented*» (`:899`), dolor 2/10 por omisión de la familia (`analgesia.py:22`), leucocitos 11,1 / 10,3 sin sepsis
declarada (`:900`). Ningún modificador aplica, así que la demanda vale 1 **por la definición de la referencia** — y
el valor identificado **es el valor neutro**, de modo que identificarlo no cambia nada.

**1,6 queda refutada:** exigiría un modificador declarado (fiebre, agitación, convulsión, sepsis) que **ninguno de
los dos casos enuncia**. Que una sonda a 1,6 mueva más el lactato no es evidencia de su valor.

### Lo que sigue sin identificar, con su región y sus testigos

| cantidad | neutro | región | testigos | elegido |
|---|---|---|---|---|
| `arrival_delivery_ratio` | 1,0 | 0,60 / 0,85 / 1,00 | `LOW_0_60`, `CENTER_0_85`, `HIGH_1_00` | **ninguno** |
| `arrival_oxygen_debt` | 0,0 | 0,0 / 20,0 / 60,0 | `LOW_0`, `CENTER_20`, `HIGH_60` | **ninguno** |
| `arrival_lactate_excess` | 0,0 | 57m 2,4 / 3,4 / 3,6 · 72f 1,4 / 2,4 / 2,6 | `LOW`, `CENTER`, `HIGH` | **ninguno** |

Y una quinta, declarada como **no identificable**, que es una respuesta distinta de «no identificada»:
`oxygen_extraction_reserve` **se cancela** con la razón de entrega de llegada re-anclada —subir la reserva y bajar la
razón dejan la misma adecuación—, así que ninguna medición de esta familia las distingue. Es el punto 5 de
`lactate_adequacy`, leído y no reenunciado. **No se le ofrece una región**, porque una banda aparentaría una
precisión que no existe.

## 5. Invariancia, medida sobre pacientes

Los dos pacientes de GI se corren sesenta minutos sobre el árbol **vivo** y sobre el árbol tal como lo dejó la
séptima enmienda —reconstruido desde el vivo, donde este campo no existe— y las dos series son la misma fila por
fila: **61 derivadas y 61 estados idénticos en cada caso**
(`test_phase2_amendment_8_lineage.py::test_c1`).

**Lo que sí cambia, declarado en vez de escondido:** el digesto de la trayectoria, porque cubre el **perfil** y el
perfil ganó un campo. La prueba exige las **dos** cosas —que el curso no cambie y que el digesto sí—, por la razón
que dejó escrita la sexta: un digesto que no se moviera significaría que no cubre la forma del perfil, y entonces no
protegería lo que dice proteger.

La etapa es además **inerte**: ningún módulo de `clinical_core/` importa `oxygen_cascade`, comprobado sobre la fuente
con `ast` y sin importar los módulos (`::test_c2`).

**Las identidades** de las tres separaciones se comprueban **sin tolerancia** sobre 2 casos × 10 escenarios × cada
minuto (**1530 estados**): **0 problemas** (`::test_b1`), con su control negativo (`::test_b2`).

### Dos divergencias de un ulp, declaradas y no toleradas

Al construirlas aparecieron dos re-asociaciones de punto flotante, y se resolvieron **sin introducir ninguna
tolerancia**, que el mandato prohíbe:

1. `excess + (production − clearance) ≠ lactate_after_minute` en **108 de 1530** estados. La identidad que se
   comprueba es la del núcleo, `(excess + production) − clearance`, y `LactateTerms.net` queda como una comodidad
   documentada que **no** forma parte de la identidad.
2. `flow × content ≠ delivery_rel` en **18 de 1530**, porque `output × (hb/hb_a) × (spo2/spo2_a)` asocia por la
   izquierda y el núcleo **nunca forma** el factor del contenido. `delivery_from_factors` reconstruye la entrega en
   **el orden del núcleo**, y `arterial_content_rel` queda como la cantidad clínicamente significativa.

## 6. Reconstrucción histórica

Las dos inserciones declaradas (`clinical_core/derived.py`, `clinical_core/decision_pack.py`) se revierten **byte a
byte** y vuelven a su texto vivo (`::test_d3`), con control negativo (`::test_d4`), y verificar el linaje **no
escribe nada** en el núcleo (`::test_d5`). Desde esta etapa recomputan sus digestos sellados:

| etapa | digesto | recomputa |
|---|---|---|
| `PHASE2_AMENDMENT_7` | `b941a298…` | sí |
| `PHASE2_AMENDMENT_6` | `ca1481c8…` | sí |
| `PHASE2_AMENDMENT_5` | `4cf26c7d…` | sí |
| `PHASE2_AMENDMENT_4` | `a7bdd4ad…` | sí |
| `PHASE2_AMENDMENT_3` | `867bac09…` | sí |
| `PHASE2_AMENDMENT_2` | `a0af7d08…` | sí |
| `PHASE2_AMENDMENT_1` | `10b45ce2…` | sí |
| cierre histórico de la Fase 2 | `22b90a6f…` | sí |

## 7. Las tres concesiones, re-ligadas por linaje puro

Abrir la enmienda **detuvo la autoridad viva de desarrollo de presión de GI**, porque la compuerta de linaje exige
que el núcleo activo sea un miembro **certificado**. Re-ligar es crear una **versión nueva** —los cuerpos de las
concesiones nunca se editan—:

- presión: `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V14` (supera a la V13, misma instantánea, mismos dos casos, sólo
  presión, `new_authority: false`, `new_calibration: false`);
- norepinefrina: `GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V12` (`PURE_LINEAGE_REBIND`,
  `widens_what_is_granted: false`);
- el par: `SIXTH_REBOUND_CORE_VERSION` / `SIXTH_REBOUND_CORE_DIGEST` en `runtime_authority_pair.REBOUND_CORES`.

Ninguna versión anterior se mutó y **la condición `certified` de la compuerta no se tocó**: mientras el registro diga
`CANDIDATE`, una corrida ordinaria de desarrollo **no abre nada** (`::test_e3`, `::test_a3`, esta última marcada
`real_core_lineage` a propósito, para que la vista previa no la conteste).

## 8. Plan de retiro de la pieza transitoria

La pieza transitoria de esta etapa es **`clinical_core/oxygen_cascade.py` entero**, porque es una **lectura**: nada
del paquete la llama.

**Qué pasaría si se retirara hoy, medido:** ninguna cifra de ningún paciente del banco cambiaría, porque las tres
separaciones son factorizaciones del mismo número y el factor de la regla es `1,0` mientras la regla esté `UNSET`.
Lo único que se perdería es la **legibilidad**: volver a no poder decir si una entrega cayó por flujo o por
contenido, y volver a no poder leer producción y aclaramiento por separado.

**Cuándo se retira, y en qué orden:**

1. **Si una persona docente declara la regla** en un adaptador, la pieza deja de ser transitoria: pasa a ser física
   del núcleo y su retiro ya no es una opción, sino una Enmienda que la revierta.
2. **Si nadie la declara**, la separación del contenido arterial y la de los términos del lactato merecen subir a
   `clinical_core/derived.py` como funciones del núcleo —serían tres funciones de tres líneas— y el archivo entero
   desaparece. Eso **sí** mueve el digesto, así que sería otra Enmienda, y conviene hacerlo **junto** con la decisión
   de la regla y no antes.
3. Mientras tanto, lo que **no** se hace es dejarla a medio camino: ni declarar la regla por iniciativa propia, ni
   encender el aclaramiento parcial, ni elegir una severidad de llegada.

## 9. Lo que esta etapa NO hace

- **No certifica nada.** `CANDIDATE`, y además se apoya en una predecesora `CANDIDATE`: no puede certificarse antes
  que ella.
- **No valida nada clínica ni educativamente.** Ninguna magnitud aprobada.
- **No elige ninguna severidad de llegada** para ninguno de los dos casos de GI.
- **No implementa el aclaramiento parcial bajo déficit**, que probablemente es la fisiología más verdadera y necesita
  una constante que nadie ha identificado: se **nombra** y no se inventa.
- **No amplía ninguna autoridad.** `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
- **No cambia lo que ve el residente.**
- **No toca** el lector, `clinical_cases.py`, `validation/`, los baselines, las instantáneas, las concesiones
  anteriores ni ningún registro sellado previo.
- **No corrige** la envolvente docente de 120 minutos de `FD-LAC-05`, que sigue siendo inalcanzable por construcción
  mientras `arrival_lactate_excess` valga 0 (ver `TD-900`).

## 10. Decisiones docentes pendientes que esta etapa deja planteadas

1. **Qué familia declara `lactate_clearance_adequacy_rule`**, y si la forma binaria basta o hace falta un
   aclaramiento parcial con su constante.
2. **La severidad de llegada de los dos casos de GI**: tres cantidades con su región y sus testigos, ninguna elegida.
3. **Qué hacer con la envolvente de 120 minutos de `FD-LAC-05`**, hoy inalcanzable: o se elige un exceso reversible de
   llegada, o la envolvente se revisa. Las dos son decisiones clínicas.
