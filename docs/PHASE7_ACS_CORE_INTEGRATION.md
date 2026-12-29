# ACS sobre el núcleo común: los seis corren, y uno solo está declarado

**Decisión que lo autoriza:** punto 3 del mandato del 2026-12-29 — «Avanza con los cinco casos restantes de ACS…
**No fuerces el porcentaje mediante adaptadores incompletos, valores inventados o mecanismos apagados que se
contabilicen como funcionales.**»

## 1. Por qué sólo uno corría

El adaptador declaraba un único caso, `acs_70f_left_main`, y su propio comentario ya decía la razón:

> *`anchors` below ignores `state` and returns a fixed Phase-2 reference… Live, this family would model a reference
> patient and not the one being treated.*

La referencia fija lleva una presión sistólica de **104**, que resulta ser **exactamente** la de
`acs_70f_left_main`. Por eso ese caso parecía correcto y los otros cinco nunca se declararon: la coincidencia
tapaba el defecto.

## 2. La reparación: el arribo del propio paciente

El mismo camino que GI y la bradicardia ya usan — `arrival.anchors(family, case_id, point)`, la regla certificada
leyendo lo que el caso declara. **Ninguna magnitud nueva**: cada número viene del banco.

| caso | sbp declarada | sbp anclada | FC declarada | FC derivada |
|---|---:|---:|---:|---:|
| `acs_54m_inferior` | 100 | **100** | 58 | 62 |
| `acs_66f_nonst` | 146 | **146** | 102 | 80 |
| `acs_61m_posterior` | 132 | **132** | 88 | 80 |
| `acs_52m_de_winter` | 128 | **128** | 96 | 80 |
| `acs_48m_wellens` | 138 | **138** | 76 | **76** |
| `acs_70f_left_main` | 104 | **104** | 112 | 83 |

## 3. Hallazgo material: la presión sí, la frecuencia no

La presión de llegada se reproduce **exactamente en los seis**. La frecuencia cardíaca **no**, y las diferencias
llegan a **−29 /min**. Es el hallazgo que la revisión preliminar de E4 ya había dejado dicho —«la frecuencia
cardíaca no es promovible por declaración»— confirmado ahora en una **segunda** familia.

**Consecuencia, dicha y no escondida:** la integración de **ejecución** es defendible, porque los seis corren con
su propio arribo de presión y eso es estrictamente mejor que una referencia fija. **Promover esta familia a
autoridad no lo sería** sin resolver la frecuencia. Por eso `live` sigue en `False`, y una prueba lo comprueba.

## 4. Trayectorias contrastadas (30 minutos, `CENTER_REFERENCE`)

| caso | llegada sbp/FC/FR/SpO₂ | minuto 30 | lactato |
|---|---|---|---:|
| `acs_54m_inferior` | 100/62/25,0/96 | 90/64/24,4/96 | 2,10 |
| `acs_66f_nonst` | 146/80/27,0/95 | 131/80/26,4/95 | 1,60 |
| `acs_61m_posterior` | 132/80/21,4/96 | 119/81/21,1/96 | 1,90 |
| `acs_52m_de_winter` | 128/80/29,2/95 | 115/81/28,1/95 | 2,20 |
| `acs_48m_wellens` | 138/76/18,0/97 | 124/76/18,0/97 | 1,40 |
| `acs_70f_left_main` | 104/83/35,5/94 | 94/85/33,8/94 | 3,10 |

Los seis se comportan **distinto**, y el orden es clínicamente esperable: el **tronco izquierdo** sale como el más
grave de los seis (FR 35,5 · lactato 3,1) y **Wellens** como el más benigno (FR 18,0 · lactato 1,4), que es lo
correcto —Wellens es un patrón de alto riesgo **sin** infarto en curso—. La presión cae en los seis por la pérdida
progresiva de la bomba isquémica, sin desplomarse.

## 5. Por qué el adaptador sigue declarando un caso

La primera reparación hizo que el adaptador registrado anclara los seis, y **la guarda de aislamiento la rechazó**:
`runtime_shadow_families.py` es un módulo raíz de la aplicación y no puede leer `phase5_families`, el paquete de
sólo desarrollo. La guarda tiene razón, y el núcleo lo confirma por su cuenta: su propio camino de anclaje rechaza
la familia de plano —`legacy_adapter.anchors_from_legacy` lanza `UnsupportedScenario`: «family 'acs' has no case
mapping or approved default rule for its case parameters (P2D-8)»—, que es justo lo que el encabezado del módulo ya
declaraba como **decisión metodológica, no un cambio de cableado**.

Cruzar esa frontera para subir una cifra de cobertura es exactamente el forzamiento que el punto 3 prohíbe, así que
la reparación **se revirtió**. Lo que queda, medido y verdadero:

- los seis pacientes **anclan y corren un curso completo**, comprobado paciente por paciente desde el arnés, que es
  donde leer ese paquete está permitido;
- el adaptador **registrado** sigue declarando `acs_70f_left_main`, con su referencia fija;
- la diferencia es una **decisión metodológica docente**, y está en la matriz como los dos denominadores del nivel 2
  (21 declarados contra 25 alcanzables).

## 6. Lo que NO se hizo

- **No se forzó la cifra:** los seis arribos los ancla la regla certificada, sin valor inventado;
- no se mapeó ninguna orden nueva: sigue siendo `oxygen` más la reperfusión que el motor ya cronometra, y los siete
  huecos (`aspirin`, `p2y12`, `anticoagulation`, `nitroglycerin`, `fluid`, `opioid_analgesia`…) siguen **declarados
  por nombre**;
- **no se amplió ninguna autoridad**: `live = False`;
- la cobertura de ejecución por adaptador registrado **no subió**: sigue en 20 de 31, y los 25 existen por la
  regla de desarrollo; la sustitución efectiva **no se movió**, sigue en 2.
