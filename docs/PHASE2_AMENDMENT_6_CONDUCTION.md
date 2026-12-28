# Enmienda 6 del núcleo común · el bloqueo AV estructural

**Estado: implementada y verificada experimentalmente. `CANDIDATE`, NO certificada.** La regla está **definida y no
elegida**. No valida fisiología, no elige parámetros, no amplía ninguna autoridad y no cambia lo que ve el residente.

Autorización: mandato del 2026-12-28, punto 1 («Autorizo abrir y desarrollar las tres enmiendas recomendadas en
`PHASE6_PROMOTION_MATRIX.md`… Conducción cardíaca y bloqueo AV estructural») y punto 4 («Autorizo avanzar con la
promoción del bloqueo estructural, **independientemente** de las decisiones pendientes sobre la membrana»).

## 1. Qué añade, y por qué no necesita una magnitud

`clinical_core/conduction.py`. Un bloqueo **declarado** interrumpe la conducción: eso no es una cantidad que haya que
calibrar, es la definición del estado. De ahí que la etapa no introduzca **ninguna magnitud nueva**:

| cantidad | de dónde sale |
|---|---|
| deterioro de la conducción | **1,0 por definición** cuando el bloqueo está declarado; 0,0 cuando no |
| código de ritmo | `clinical_core/state.py`, que ya declaraba `COMPLETE_AV_BLOCK` |
| factor de gasto | **leído** de `collapse_architecture.AVB` (0,50), nunca reescrito |
| frecuencia de escape | **la del propio paciente** cuando el caso la declara; si no, la referencia ya declarada, y la lectura dice cuál de las dos usó |

Una prueba de AST comprueba sobre la fuente que el módulo no declara ninguna constante numérica propia salvo `1.0` y
`0.0` (`test_e3`). Que el escape sea del paciente y el factor de gasto leído se mide, no se afirma (`test_e2`).

## 2. La regla está definida y no elegida

`CoreProfile.conduction_block_rule` entra **UNSET por omisión** (`None`). Ningún perfil del árbol la declara, así que
el lector **no se consulta** y la etapa es inerte: `rhythm_under_block(...)` con la regla en `None` devuelve
`consulted: False` y ritmo `None`. Una regla desconocida y un escape imposible **fallan cerrado**.

Elegir la regla —es decir, que un adaptador registrado la declare— es una **decisión docente pendiente**.

## 3. La invariancia, medida sobre pacientes y no declarada

El árbol tal como lo dejó la quinta enmienda se reconstruye byte a byte desde el vivo, y los **dos pacientes de la
familia migrada** corren sesenta minutos por los dos árboles:

| paciente | derivadas | estados | iguales | digesto de la trayectoria |
|---|---|---|---|---|
| `gi_bleed_57m` | 61 | 61 | **sí, fila por fila** | **distinto** |
| `gi_bleed_72f` | 61 | 61 | **sí, fila por fila** | **distinto** |

El digesto **sí** cambia, y se declara en vez de esconderse: cubre el **perfil**, y el perfil ganó un campo. La prueba
exige las dos cosas —que el curso no cambie **y** que el digesto sí—, porque un digesto que no se moviera significaría
que no cubre la forma del perfil y entonces no protegería lo que dice proteger (`test_b3`).

## 4. Linaje, reversión y reconstrucción

Séptimo miembro de `runtime_shadow.CORE_LINEAGE`, digesto
`ca1481c80956d0c977effa8e225109770692803f80b4d7fd852b74c8eb2f91bd` sobre 152 fuentes, registro
`docs/revision/PHASE2_AMENDMENT_6.json` (`CANDIDATE`, indexado como `LINEAGE_RECORD_OPEN_UNTIL_CERTIFIED`).

* `a6.proofs()` devuelve `True` para las dos inserciones declaradas (`derived.py`, `decision_pack.py`): la reversión se
  **prueba** byte a byte contra los SHA de la quinta, no se promete;
* el cierre histórico de la Fase 2 y las enmiendas 1 a 5 **recomputan a través** de la sexta;
* la compuerta del linaje **rechaza** el núcleo activo nombrando la condición exacta: `CANDIDATE`,
  `active_core_certified`. Es el estado declarado de una etapa recién abierta, no un defecto.

## 5. Lo que la apertura detuvo, y cómo se resolvió

Abrir la enmienda **detiene la autoridad viva de desarrollo de presión de GI**. La causa quedó nombrada por la propia
compuerta: `NOREPINEPHRINE_GRANT_NAMES_ANOTHER_CORE_LINEAGE`. Se re-ligó lo que cada apertura anterior exigió:

| pieza | versión nueva | qué cambia |
|---|---|---|
| concesión de presión | `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V10` | **sólo** el linaje: misma instantánea, mismos dos casos, mismo dominio de presión, misma ventana y políticas |
| concesión de norepinefrina | `GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V8` | re-ligado puro: ni mcg/kg/min, ni objetivo de PAM, ni aritmética relativa, ni otro vasopresor, ni conducción, ni ritmo |
| par presión + consciencia | cuarta re-ligación en `runtime_authority_pair.py` | la instantánea **no se edita**: su registro sigue nombrando `PHASE2_AMENDMENT_2` |

Ninguna versión anterior se mutó y todas siguen registradas y reproducibles. Mientras el registro diga `CANDIDATE`, una
corrida ordinaria de desarrollo **sigue sin abrir nada**: la condición `certified` de la compuerta no se tocó.

## 6. El plan concreto de retiro de la capa transitoria

El punto 1 del mandato lo exige para cada mecanismo integrado. No es una promesa: es la sustitución **medida**
(`test_phase6_transition_analysis.CONDUCTION_RETIREMENT`, fijada por `test_f1`).

Medido el 2026-12-28 sobre los cuatro casos del banco: los cuatro declaran su propio escape (**38, 32, 40, 38** /min) y
sólo `bradycardia_avb3_78f` está en bloqueo completo. En **ese** caso —el único donde el estado se aplica— la capa y el
núcleo dan exactamente la misma frecuencia sostenida, **32,0 /min**, y **ninguno de los dos** usa el 38 del testigo.
Retirar esta pieza no cambiaría ninguna cifra de ningún paciente del banco.

**Lo que el núcleo ya cubre:** el deterioro de un bloqueo declarado, el código de ritmo, el factor de gasto leído y el
escape del paciente.

**Lo que NO cubre, y sigue entero en la capa:** la vía del potasio y la excitabilidad de membrana; el bloqueo
**farmacológico**, que es un candidato de la capa y no un dato del banco; el efecto del calcio sobre la conducción, que
es una **decisión clínica no tomada**; y la reserva cronotrópica utilizable, que vive en la Enmienda 4.

**Orden del retiro**, y nada de esto ocurre hoy:

1. certificar `PHASE2_AMENDMENT_6` — mientras el registro diga `CANDIDATE` no se retira nada;
2. que un adaptador registrado declare `conduction_block_rule`, por **decisión docente**;
3. recién entonces `phase5_families/bradycardia.py` lee el ritmo del núcleo en vez de `mech.sustained_rate_bpm`;
4. y la pieza estructural sale de `phase6_mechanisms/bradycardia.py`, que conserva potasio, membrana y fármaco.

`phase6_mechanisms` sigue siendo **transitoria** y **no es alcanzable** desde la aplicación: se declaró como paquete de
sólo desarrollo y la guarda de aislamiento lo **mide** por cierre transitivo desde las raíces del tiempo de ejecución.

## 7. Lo que esta etapa NO afirma

Ninguna validación clínica. Ninguna validación educativa. Ninguna certificación técnica. Ninguna magnitud aprobada.
Ninguna regla elegida. Ninguna autoridad nueva: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. El lector,
`clinical_cases.py`, los baselines, `validation/` y la rama `demo-estable` no se tocaron. El piloto con residentes sigue
**pospuesto**.
