# FD-A5-04 · las seis direcciones resueltas, construidas y medidas sobre las seis familias

**Estado: candidato de desarrollo medido. Ninguna magnitud elegida, ninguna regla adoptada, ningún corte del núcleo
movido.** `test_core_cerebral_resolution.py` · `test_phase3_cerebral_resolution.py` (46 pruebas, 46 en verde con la
vista previa de certificación). No se editó `clinical_core/`, ni el lector, ni ningún registro sellado.
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. Sin validación clínica y sin despliegue a residentes.

Encargo: mandato docente del 2026-12-21, que resolvió **seis** de las ocho decisiones de
`PHASE3_CEREBRAL_OXYGEN_SEPARATION.md` §12 como **direcciones experimentales**: 1 (referencia), 2 (composición),
3 (mecanismo difusivo), 4 (oxígeno disuelto), 5 (saturación y medición) y 7 (reserva vasodilatadora). Las decisiones
6 y 8 no entran en este encargo. Predecesor leído y **no tocado**: `CEREBRAL_OXYGEN_CANDIDATE_V1`.

## 0. Cómo se verifica, y por qué antes no se verificaba

La Enmienda 5 está abierta y la compuerta de linaje rechaza el núcleo activo (`PHASE2_AMENDMENT_5`, estado
`CANDIDATE`), que es su estado declarado y no un defecto. Las pruebas de este trabajo corren con

```
MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5 python3 -m pytest -q -p no:cacheprovider \
    -p test_core_certification_preview test_phase3_cerebral_resolution.py test_phase3_cerebral_oxygen.py
```

y se **saltan** sin la vista previa. Para que eso fuera cierto hubo que cambiar el portón: **un `pytestmark =
skipif(not core_lineage_ok())` de módulo se evalúa antes de que la vista previa instale su parche de sesión**, de modo
que esos archivos se saltaban **también con la vista previa puesta**. Medido: `test_phase3_cerebral_oxygen.py`
reportaba `20 skipped` con la vista previa activa. Con el portón como *fixture* —el único cambio hecho a ese
archivo— sus **20 mediciones pasan** por primera vez.

El mismo patrón deja hoy **98 mediciones más sin comprobar** en siete archivos de otras líneas
(`test_phase3_multifactor_consciousness.py`, `test_phase3_regional_perfusion.py`,
`test_phase3_bidirectional_consciousness.py`, `test_phase3_arrival_state_layers.py`,
`test_phase3_supplemental_oxygen.py`, `test_phase3_chronotropic_capacity.py`,
`test_phase3_hypoglycemia_family.py`): `98 skipped` con la vista previa activa. **No se tocaron**: son de otras
líneas y la reparación es la misma de una línea.

## 1. Alcance: en qué corrió y en qué no

| | |
|---|---|
| familias del banco de casos | **12** |
| familias migradas al núcleo común (`runtime_shadow_families.ADAPTERS`) | **6** |
| casos comprometidos recorridos | **8** (`acs`, `asthma`, `gi_bleed_57m`, `gi_bleed_72f`, `opioid_35m`, `opioid_67f`, `pulmonary_edema`, `pulmonary_embolism`) |
| trayectorias largas recorridas | **2** (rescate tardío de las **dos** hemorragias, 301 minutos cada una) |
| arribo sintético | 1 (el paciente de FD-A5-04, FiO2 1,0) |
| **no se pudo correr** | `anaphylaxis`, `bradycardia`, `hypoglycemia`, `pneumonia`, `renal_colic`, `trauma` |

Las seis que faltan **no tienen fisiología común que recorrer**: no hay anclas, ni perfil, ni curso del núcleo que
pedirles (`hypoglycemia` es un candidato declarado de otra línea y su propia prueba afirma que **no** está migrada).
Pedirlas falla cerrado.

## 2. Decisión 1 · la referencia, y el basal que nadie declara

Las tres referencias quedan separadas por la pregunta que contesta cada una, y ninguna es «la buena»:

| referencia | contesta | **no** puede contestar |
|---|---|---|
| basal fisiológico | cuánto le falta a **este** paciente respecto de su propio normal → la **magnitud** | nada de lo que pasó desde que llegó |
| arribo | qué cambió desde que el residente lo recibió y qué hizo la intervención → **evolución** y **respuesta** | vale 1 por definición al llegar: no expresa un déficit previo |
| curso | qué pasa en este minuto | no es una referencia: es lo que se mide contra las otras dos |

**Ningún caso comprometido declara su basal desde el caso.** Medido sobre los ocho: cero campos con procedencia
`explicit_case`; entre 2 y 6 campos con procedencia `synthetic_probe`; el resto en su valor neutro. El arribo
sintético no declara **ninguno** de los diez. Un valor neutro **no es evidencia de un basal sano**: significa «el caso
no lo declaró».

Qué parte del basal es calculable, medido y no opinado:

| componente | estado |
|---|---|
| índice de entrega basal | **calculable** (`arrival_delivery_ratio` lo declara entero) |
| demanda metabólica basal | **calculable** (`metabolic_demand_baseline`) |
| posición de precarga de referencia | calculable **cuando se declara**: `None` en 6 de 8 casos |
| **saturación habitual** | **NO DECLARADA**: `Anchors` no tiene el campo; `spo2` es la observación del arribo (P2F-1) |
| **hemoglobina habitual** | **NO DECLARADA** |
| **PAM habitual** | **NO DECLARADA**: la autorregulación se recorre con el rango clásico absoluto |

Consecuencia operativa, implementada como **fallo cerrado** y no como suposición: la lectura difusiva anclada al
basal **no se calcula** sin una saturación habitual declarada. Con un testigo (95 / 97 / 98) se calcula y queda
marcada `ASSUMED_FOR_SENSITIVITY_ONLY`.

### 2.1 Dos parametrizaciones del mismo paciente: el producto está identificado, el reparto no

| | montaje del núcleo (`blood_anchors.setup`) | candidato integrado de GI (`test_gi_common_candidate`) |
|---|---|---|
| `arrival_delivery_ratio` | **0,34** | **0,85** |
| `oxygen_extraction_reserve` del perfil | **2,5** | **1,0** |
| **producto reserva × índice** | **0,85** | **0,85** |
| **demanda no cubierta al llegar** | **0,15** | **0,15** |
| **múltiplo de extracción que el tejido necesita** | **2,94 ×** | **1,18 ×** |
| `arrival_oxygen_debt` | 20 | 120 (57m) / 60 (72f) |
| `reference_preload_fraction` | `None` | 0,7 |

Parecían dos basales distintos. **No lo son**: `blood_anchors.setup` divide la razón de llegada por la reserva
(`case_values["arrival_delivery_ratio"] /= values["reserve"]`) y el propio núcleo escribe el motivo: «con la banda de
entrega de llegada re-anclada, **sólo reserva × `arrival_delivery_ratio` llega a D y al déficit**». Medido: 2,5 × 0,34
= 0,85 = 1,0 × 0,85, y el déficit al llegar es 0,15 en las dos.

**Lo que no coincide es el reparto**, y de él depende lo nuevo: la extracción que el tejido necesita es
demanda / índice —2,94 veces la normal con una parametrización, 1,18 con la otra— y la PO2 del extremo capilar
depende de **ese múltiplo**, no del producto. Es decir: **una lectura de gradiente capilar lee algo que el núcleo no
identifica**, y para identificarlo habría que declarar la extracción normal y la máxima por separado. Las dos
parametrizaciones se declaran `synthetic_probe` y ninguna viene del caso.

### 2.2 Magnitud, evolución y respuesta, sobre el rescate tardío de `gi_bleed_57m`

| lectura | minuto 0 | minuto 120 | minuto 150 |
|---|---|---|---|
| **magnitud** (índice basal) | 0,850000 | 0,561565 | 1,031398 |
| **magnitud** (fracción de la demanda no cubierta) | **0,150000** | **0,438435** | 0,000000 |
| **evolución** (relativa al arribo) | 1,000000 (por construcción) | 0,660665 | 1,213410 |

**Respuesta a la intervención** (transfusión del minuto 120, ventana de 30 minutos): la entrega relativa al arribo
sube **+0,552744**. En `gi_bleed_72f`: **+0,416367**.

### 2.3 Lo que el segundo caso de GI contradice

V1 midió «47 minutos de retraso» del inicio del deterioro por normalizar al arribo, sobre `gi_bleed_57m`. Sobre
`gi_bleed_72f`, que **nunca se había recorrido**:

| | referida al arribo | referida al basal |
|---|---|---|
| primer minuto con carga > 0 | **nunca** (301 minutos) | **60** |

Su peor minuto referido al arribo es **0,771825**, que queda **0,021825 por encima** del corte central. **La
normalización al arribo no retrasa el inicio en este paciente: lo suprime.** La magnitud, en cambio, sí lo ve: al
minuto 120 le falta el **34,4 %** de su demanda.

## 3. Decisión 2 · la composición, comprobada por las dos vías que el docente pidió

**(a) ¿Son comparables?** Cuatro comprobaciones, verdes en los ocho casos: las dos cargas viven en [0, 1], salen de
la misma rampa monótona saturante del núcleo (`encephalopathy.ramp`), **valen cero al llegar en la referencia del
propio paciente** y las consume la misma escala observable (`systemic_consciousness.category_index`).

Y una quinta lectura, informada aparte porque **no** es de escala: si las dos se mueven en el mismo sentido al
desaturar. En `gi_bleed_72f` (minuto 120) la parte convectiva **baja** de 0,169096 a 0,054618 mientras la difusiva
sube de 0,545114 a 0,882606. Es el resultado de V1 §7 apareciendo dentro de la comparación, y es exactamente la razón
de tomar el **máximo** y no un promedio.

**(b) ¿Cuenta dos veces?** El criterio no es nuestro: `encephalopathy.systemic_acute_brain_stress` ya escribe «el
máximo de las señales disponibles; **nunca** una suma: los insultos correlacionados de un mismo shock no son lesiones
aditivas independientes». Las dos lecturas comparten saturación, hemoglobina y flujo. Medido sobre el único caso
donde las dos partes son distintas de cero a la vez (`gi_bleed_72f`, minuto 120):

| | valor | nivel |
|---|---|---|
| `WORST_OF_BOTH` | **0,545114** | 2 |
| suma acotada en 1 | 0,714210 | 2 |
| **inflación de la suma** | **+0,169096** | — |

La suma infla exactamente la parte convectiva, que es la alteración ya contada. Aquí no cruza una categoría; eso no
la hace inocua, y la lectura lo dice con el número. `SUM_OF_BOTH` queda declarada **rechazada** y no es una de las
tres reglas; `BOTH_REQUIRED` y `CONVECTIVE_ONLY` se conservan para comparación.

## 4. Decisión 3 · la variante de extremo capilar, priorizada y acotada

Queda declarada por lo que es: **una aproximación de la disponibilidad tisular**. No hay bulbo yugular, ni NIRS, ni
diferencia arterio-venosa cerebral, ni PO2 tisular: el lecho que modela es el del cuerpo entero y se le aplica al
cerebro (`NO_CEREBRAL_OXIMETRY_IS_MODELLED`). Ningún corte movido: las ocho regiones de V1 y los tres testigos de
entrega de la Enmienda 2 se comparan campo a campo y no se movió ninguno.

### 4.1 La lectura de V1 mezcla dos referencias, y al llegar se ve

V1 toma el límite normal de la **SpO2 del arribo** y la extracción del **índice basal**. Con
`arrival_delivery_ratio` = 1 las dos coinciden y no se nota. Medido al minuto 0 de los ocho casos:

| lectura difusiva de V1 al llegar | casos | `arrival_delivery_ratio` | nivel de consciencia al llegar |
|---|---|---|---|
| **1,0 (máximo)** | `acs`, `gi_bleed_57m`, `gi_bleed_72f`, `pulmonary_embolism` | 0,34 | **0, 0, 0, 0** |
| **0,0 (nada)** | `asthma`, `opioid_35m`, `opioid_67f`, `pulmonary_edema` | 1,00 | 1, **2**, **2**, 0 |

Está **invertida**: lee el déficit difusivo máximo en cuatro pacientes que llegan alerta y cero en dos que llegan en
el nivel 2, uno de ellos con SpO2 80. Y como lee 1,0 al minuto 0 **y** al minuto 120 en esos cuatro, no gradúa nada
en todo el encuentro.

### 4.2 La lectura coherente con una sola referencia

`end_capillary(reference=ENCOUNTER_ARRIVAL)`: índice relativo al arribo y límite de la saturación del arribo. Vale
**0,0 exacto al llegar en los ocho** (extracción 25,0 puntos, la diferencia AV normal) y gradúa después:

| caso | difusiva al final del curso |
|---|---|
| `gi_bleed_57m` | **1,000000** |
| `gi_bleed_72f` | 0,545114 |
| `pulmonary_embolism` | 0,517351 |
| `acs` | 0,240392 |
| `pulmonary_edema` | 0,109050 |
| `asthma`, `opioid_35m`, `opioid_67f` | 0,000000 |

Los tres ceros no dicen «paciente sano»: dicen que en esas familias **la saturación no se mueve durante el curso**
(la hipoxemia es la del arribo y el enlace hipoventilación → oxigenación está apagado por omisión). Es la prueba de
que la referencia del arribo mide evolución y **no** magnitud.

Sobre el rescate tardío de `gi_bleed_57m` la misma lectura da una trayectoria graduada y reversible: 0,000000 (m0) →
0,183639 (m60) → 0,395924 (m120, nivel 1) → 0,000000 (m150, tras la transfusión).

### 4.3 La extracción que esta lectura exige supera el techo que el núcleo declara

`oxygen_extraction_reserve` es E_max / E_normal (P2I-2P), así que el techo de extracción del paciente es la
diferencia AV normal **por** su reserva. Medido al minuto 120 del rescate tardío de `gi_bleed_57m`:

| | valor |
|---|---|
| extracción que la lectura exige | **37,84 puntos** |
| techo que el perfil declara (reserva 1,0) | **25,00 puntos** |
| difusiva sin techo | 0,395924 |
| difusiva **con** techo | **0,000000** |
| demanda no cubierta en la referencia basal | 0,438435 |

Con el techo puesto la lectura difusiva se apaga del todo y el déficit queda íntegro en la capa de la demanda. Las
cinco familias que declaran reserva 2,5 tienen techo 62,5. **Es una tensión real entre la capa L3b y la L4, no un
error de cálculo**, y toca la decisión 6, que este encargo no resuelve: queda agrupada abajo.

Y se junta con el §2.1: como el núcleo identifica sólo el **producto** reserva × índice, el múltiplo de extracción
—2,94 × o 1,18 × para el mismo déficit— no está identificado, y la PO2 del extremo capilar depende de él. **La
lectura difusiva de extremo capilar no es identificable con lo que el núcleo declara hoy**, por mucho que sea la
variante que mejor distingue a dos pacientes con la misma SpO2.

## 5. Decisión 4 · el oxígeno disuelto, con la gasometría escrita y no con la FiO2

**Los ocho casos comprometidos escriben su PaO2 de llegada** en el banco, y el núcleo nunca la lee (no existe un
campo `arrival_pao2`). La PaO2 que la curva del propio núcleo devuelve para la SpO2 escrita reproduce la escrita
dentro de **2,10 mmHg** en los ocho (peor caso: `gi_bleed_72f`, 84 escrita contra 81,90 latente), y las ocho caen
dentro del intervalo. **Donde el caso escribe la gasometría, la PaO2 del arribo no hay que suponerla.**

Y el efecto del término disuelto en los ocho, que llegan todos en **aire ambiente**:

| | valor |
|---|---|
| parte disuelta del contenido arterial al llegar | 0,89 % a 3,14 % |
| mayor cambio del cociente de entrega | **0,001235** (`pulmonary_embolism`) |
| categorías observables que cambian | **ninguna** |

Esto **corrige** el veredicto «MATERIAL» de V1: la omisión del oxígeno disuelto es material **donde la FiO2 es
alta**, y en los ocho casos reales no lo es.

Para el paciente de FD-A5-04 (FiO2 1,0, el único sin gasometría escrita porque es sintético) la PaO2 **no se
deduce**: el núcleo declara que no usa la ecuación de gas alveolar absoluta («Patm, PH2O y la ecuación absoluta no se
usan, se cancelan en la forma relativa»). Lo que sí se puede decir es el intervalo, con las constantes de libro que
el propio núcleo ya usa como diagnóstico (`asthma_migration.DIAGNOSTIC_GAS`: 760 / 47 / 0,8):

| | valor |
|---|---|
| suelo (la curva del núcleo sobre SpO2 97) | **90,5731 mmHg** |
| techo (PO2 alveolar ideal, gradiente A-a cero) | **663,0 mmHg** |
| ancho (la deuda de la meseta, medida) | **572,4269 mmHg** |
| entrega relativa en ese intervalo | **[0,680069; 0,750321]** |
| entrega sin el término disuelto | 0,755670 |

Las PaO2 de 300, 500 y 600 de V1 **están dentro** del intervalo y ninguna se asigna por usar FiO2 1,0. Todo el
intervalo cae por debajo del corte central **salvo su extremo**, que lo pasa por **0,000321**.

## 6. Decisión 5 · la medición no es la fisiología

SaO2 (fisiológica) y SpO2 (observada) quedan separadas como dos funciones inversas, y el sesgo **no entra en ningún
estado ni en ninguna derivada**: comprobado leyendo `derive()` antes y después de recorrer los tres testigos y
comparando el diccionario entero. Hoy el núcleo las confunde: `derive().spo2` es a la vez lo que el residente ve y lo
que alimenta el contenido arterial.

Cuánta información le falta al residente, con el testigo central (3 puntos), al final del curso de cada caso:

| caso | SpO2 mostrada | SaO2 implicada | carga subestimada en | nivel |
|---|---|---|---|---|
| `opioid_35m` | 80,0 | 77,0 | **+0,142152** | 0 → 0 |
| `pulmonary_edema` | 78,6 | 75,6 | +0,132917 | 0 → 0 |
| `opioid_67f` | 84,0 | 81,0 | +0,126533 | 0 → 0 |
| `asthma` | 89,0 | 86,0 | +0,114373 | 0 → 0 |
| `acs`, `gi_bleed_57m`, `gi_bleed_72f`, `pulmonary_embolism` | — | — | 0,000000 | 3 → 3 |

Los cuatro ceros **no** son «sin sesgo»: son la lectura ya saturada en 1,0, que no puede subir más. Y en ninguno de
los ocho el sesgo central cruza una categoría observable: la diferencia es continua, no de nivel. Sin sesgo universal
fijo: región con testigos 0 / 3 / 6 y `CHOSEN_MEASUREMENT_BIAS = None`.

## 7. Decisión 7 · la reserva vasodilatadora, por varios criterios y no por la monotonía

**Lo primero, que cambia cómo se puede elegir:** las tres reglas son **idénticas por construcción** mientras la PAM
esté en el plató de la autorregulación (`available_hypoxic_gain(1.0, g, rule) == g` en las tres) y sólo se separan
por debajo del límite (con flujo 0,5 y ganancia 1,49462: `PRODUCT` 1,49462 · `GRADED_SHARED_RESERVE` 1,24731 ·
`EXHAUSTED_BELOW_LIMIT` 1,0). **Ninguna medición hecha por encima del límite puede elegir entre ellas**, y al llegar
los ocho casos están en el plató o a menos de 6 mmHg de él.

**Los cinco insultos, en los ocho casos y en las tres reglas.** Sólo la **hipoxemia aislada** rompe el sentido
(subidas de +0,0042 a +0,1434, idénticas en las tres reglas porque la PAM está en el plató). Anemia, hipovolemia,
hipotensión vasodilatadora e hipotensión de bomba son **monótonas en los ocho y en las tres**, sin un solo punto
rechazado por el núcleo. Es decir: el resultado de V1 §7 **no era del paciente neutro**, y la no monotonía es de la
hipoxemia, no de las reglas.

**El criterio que sí separa:** cuánto le cuesta al cerebro una hipoxemia nueva cuando la presión **ya gastó** la
reserva (insulto de bomba profundo y después desaturación hasta 55 %):

| caso | PAM | flujo | `PRODUCT` | `GRADED_SHARED_RESERVE` | `EXHAUSTED_BELOW_LIMIT` |
|---|---|---|---|---|---|
| `acs` | 31,5 | 0,52 | **−0,005009** | −0,106723 | −0,218894 |
| `gi_bleed_72f` | 29,6 | 0,49 | −0,018353 | −0,117447 | −0,213933 |
| `gi_bleed_57m` | 26,1 | 0,44 | −0,021438 | −0,117687 | −0,191957 |
| `asthma` | 41,9 | 0,70 | −0,022174 | −0,096264 | −0,267325 |
| `pulmonary_embolism` | 25,9 | 0,43 | −0,027527 | −0,104124 | −0,162170 |
| `opioid_67f` | 30,4 | 0,51 | −0,076776 | −0,125356 | −0,175249 |
| `opioid_35m` | 31,2 | 0,52 | −0,102974 | −0,131621 | −0,162655 |
| `pulmonary_edema` | 60,0 | **1,00** | −0,189277 | −0,189277 | −0,189277 |

`PRODUCT` llega a decir que desaturar de 94 a 55 a un paciente con PAM 31 le cuesta al cerebro **0,005**: la reserva
contada dos veces, ahora medida en una familia real. `GRADED_SHARED_RESERVE` queda entre 0,096 y 0,132 en los siete
casos por debajo del límite —el comportamiento más estable de los tres— y `EXHAUSTED_BELOW_LIMIT` entre 0,162 y
0,267. El edema pulmonar, con la PAM **exactamente** en el límite, da el mismo número en las tres: la confirmación
empírica de la coincidencia estructural. **Ninguna elegida**: `CHOSEN_RESERVE_RULE is None`.

**Hipercapnia.** La PaCO2 está disponible en los ocho casos a través del propio núcleo (`derived.respiration`): 33
(`acs`), 40 (las dos hemorragias, que **no** declaran PaCO2 de llegada y reciben la referencia común), 69 y 61
(opioide), 49 (edema), 28 (embolia) y 95,6 (`asthma`). Ese último valor es el de la referencia de mecánicas P2S-2 de
**este montaje** (`arrival_paco2_reference` da el mismo 95,625 con su eficiencia de 0,418), frente a los 51 que el
caso escribe; queda anotado como observación de este recorrido y **no** se interpreta aquí. P2L-2 la mapea como
señal de **impairment**; **no existe acoplamiento PaCO2 → flujo cerebral en el núcleo**. La reactividad al CO2 sería
el **tercer pretendiente de la misma reserva vasodilatadora** —bajo `PRODUCT` las tres ganancias se multiplicarían—,
así que queda **declarada con sus testigos (1,5 / 2,5 / 3,5 % por mmHg) y no aplicada**: ninguna función la usa, y la
prueba lo comprueba contando sus apariciones en el código.

**Las dos limitaciones que el mandato pide documentar.**
- **Presión intracraneal:** no existe en el núcleo. `derive().map` es la aproximación de presión de perfusión que el
  propio núcleo ya usa y declara («no se modela PIC; la autorregulación entra por los límites»). Con PIC elevada la
  presión de perfusión es PAM − PIC, así que **todo lo medido aquí sobreestima el flujo cerebral** de un paciente con
  hipertensión intracraneal, y el error **no se puede acotar**: el dato no existe.
- **Autorregulación individual:** el límite inferior es individual y se desplaza a la derecha en el hipertenso
  crónico. **Ningún caso comprometido declara hipertensión crónica ni una PAM habitual**, así que la región se
  recorre con el rango clásico (50 / 60 / 70) y el paciente real con el límite desplazado **no está medido**. Es el
  mismo hueco de la decisión 1.

## 8. Lo que esto NO hace

Ninguna magnitud elegida ni calibrada: `CHOSEN_MAGNITUDE_REFERENCE`, `CHOSEN_COMPOSITION_RULE`,
`CHOSEN_DIFFUSIVE_VARIANT`, `CHOSEN_RESERVE_RULE`, `CHOSEN_BASELINE_SATURATION`, `CHOSEN_MEASUREMENT_BIAS` y
`APPROVED_MAGNITUDE` son todos `None`. Ningún corte del núcleo movido. Ninguna autoridad ampliada. No se editó
`clinical_core/`, ni el lector, ni ningún registro sellado, ni `runtime_shadow*.py`. Nada de esto escribe el
`consciousness_level` de nadie ni aparece en ninguna pantalla. Sin validación clínica, sin despliegue a residentes y
con `COMMON_CORE_RUNTIME_AUTHORITY = False`. Las decisiones **6** y **8** del documento anterior no se tocan aquí.

## 9. Lo que queda para validación clínica, agrupado

1. **El basal del paciente, por caso.** Hoy ningún caso declara el suyo desde el caso. Hace falta decidir, por caso:
   entrega basal, saturación habitual, hemoglobina habitual y PAM habitual. Sin eso, la lectura difusiva anclada al
   basal **no se calcula** y la del convectivo no se puede descomponer.
2. **La frontera entre el gradiente difusivo y la demanda no cubierta** (toca la decisión 6). Con el techo de
   extracción que el núcleo declara, la lectura difusiva se apaga en los perfiles con reserva 1,0; sin el techo,
   representa una extracción que el paciente no tiene. Hay que decidir cuál de las dos capas carga el déficit, y con
   qué reserva.
3. **La extracción normal y la máxima, por separado.** El núcleo identifica sólo su producto (reserva × índice), y la
   PO2 del extremo capilar depende del reparto: el mismo déficit de 0,15 sale de pedirle al tejido 2,94 × o 1,18 ×
   su extracción normal. Mientras el reparto no se declare, **la lectura difusiva de extremo capilar no es
   identificable**.
4. **Qué referencia lee la consciencia observable**, sabiendo ya que en `gi_bleed_72f` la del arribo no se dispara
   nunca y la del basal se dispara al minuto 60.
5. **Si la lectura difusiva entra en la composición**, con `WORST_OF_BOTH` como candidato inicial comprobado:
   comparable en escala, cero y consumidor, y sin doble cuenta frente a la suma (+0,169096 de inflación medida).
6. **Qué sesgo de medición se representa**, si alguno, sabiendo que con 3 puntos la carga se subestima hasta
   0,142 sin cruzar ninguna categoría en los ocho casos.
7. **Cómo se reparte la reserva vasodilatadora**, sabiendo que las tres reglas son indistinguibles por encima del
   límite y que por debajo `PRODUCT` deja la hipoxemia casi sin costo (0,005 en `acs`).
8. **Si la reactividad cerebral al CO2 entra**, que sería fisiología nueva y el tercer pretendiente de la misma
   reserva.
9. **Las dos limitaciones no acotables**: PIC y límite de autorregulación individual.

## 10. Lo que NO se midió

- Las **seis familias sin migrar** (`anaphylaxis`, `bradycardia`, `hypoglycemia`, `pneumonia`, `renal_colic`,
  `trauma`): no hay fisiología común que recorrer.
- El efecto de estas capas sobre la **deuda D**, el **lactato** o el **relleno capilar**: todas siguen leyendo la
  entrega global del núcleo, que no se tocó.
- Las **decisiones 6 y 8** del documento anterior (reserva de extracción y demanda variables; déficits previos y
  deuda acumulada al estado inicial), que este encargo no incluye.
- La **región de hipovolemia más allá de 300 mL** por debajo del arribo: con 400–600 mL el núcleo declina resolver el
  estado (`UnresolvedBoundary`: gasto efectivo cero con pulso) y el candidato **no inventa** el estado que el núcleo
  se niega a describir.
- Cualquier **validación humana**: ninguna persona docente ha revisado nada de esto.
