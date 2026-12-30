# Fase 13 · La vía ácido-base de la hemorragia digestiva, conectada

**Estado:** `GI_ACID_BASE_CONNECTED_IN_THE_DEVELOPMENT_LAB_UNDER_AN_OPEN_FACULTY_DECISION`.
**Apagada por omisión.** No es validación clínica, no es autoridad de producción, no cambia lo que ve el residente y
no cierra `GI-D3`. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

## 1. Qué problema cierra

`TD-671` dejó medido que las tres celdas del gas del laboratorio —pH, PaCO₂ y bicarbonato— **no son huecos del
modelo**: el núcleo tiene la física entera (`clinical_core.derived.respiration` publica diez cantidades) y se
**niega** a producirla para el perfil comprometido de la hemorragia digestiva, porque ese perfil no declara las tres
ganancias que la física exige juntas o ninguna. La negativa es correcta: devolver un gas sin física detrás sería
peor.

Hasta hoy eso se atestiguaba y no se conectaba. El testigo `GI_ACID_BASE_DEVELOPMENT_CANDIDATE_V1` decía lo que el
gas **haría**, y su propia ficha admitía que «ningún adaptador registrado lo lee». El mandato de la jornada prohíbe
exactamente eso: «no mantengas un mecanismo experimental indefinidamente desconectado si existe una ruta técnicamente
viable para integrarlo» y «no contabilices como integrado aquello que existe únicamente como cálculo, candidato,
destino de escritura, prueba o documento».

## 2. Por qué conectar **no elige ninguna magnitud**

Es el punto que decide si esto se podía hacer sin una decisión clínica previa. Tres caminos independientes, los tres
medidos en `test_gi_acid_base_integration.py`:

### (a) Las tres ganancias valen lo mismo en las trece familias que las declaran

Medido sobre los 15 casos con adaptador registrado:

| ganancia | valor | casos que la declaran |
|---|---|---|
| `deficit_to_acid_gain` | 0,16166666666666665 (= 19,4 / 120) | 13 |
| `acid_clearance_tau_min` | 120,0 | 13 |
| `acid_to_drive_gain` | 2,0 | 13 |

**Un solo valor por ganancia**, en cinco familias distintas: síndrome coronario agudo (6 casos), asma (2), opioide
(2), edema pulmonar (1) y embolia pulmonar (2). No hay región que recorrer ni punto que escoger: son la física
**común** del núcleo, ya en uso, y la hemorragia digestiva es la **única excepción**.

### (b) Coinciden dígito a dígito con lo que el núcleo validó por su cuenta

`clinical_core.acid_base.VALIDATION_CANDIDATE` es el candidato que el núcleo reconstruyó contra corridas completas
(R1–R4), por un camino que no mira los perfiles de las familias. Sus cifras son exactamente las de la tabla de
arriba. **Dos caminos independientes, un solo valor.**

### (c) El bicarbonato y la PaCO₂ de llegada los escribe el banco de casos

El banco calcula el bicarbonato de cada caso de su propio gas por Henderson-Hasselbalch
(`clinical_cases._gas`: `round(.03 * co2 * 10 ** (ph - 6.1), 1)`). Medido caso por caso: en **13 de los 15** el ancla
`arrival_bicarbonate` es **exactamente** ese valor y `arrival_paco2` exactamente esa PaCO₂. La regla de traslado ya
existía y ya se aplicaba.

Los **dos** casos de hemorragia digestiva eran los únicos con las dos anclas en `None` mientras el banco sí declara su
gas:

| caso | el banco declara | HCO₃ que implica | lo que el núcleo usaba |
|---|---|---|---|
| `gi_bleed_57m` | pH 7,37 · PaCO₂ 31 | **17,3** | 24,0 y 40,0 (su referencia universal) |
| `gi_bleed_72f` | pH 7,40 · PaCO₂ 33 | **19,8** | 24,0 y 40,0 |

Es decir: el núcleo les imponía el valor universal de familia donde el paciente tiene el suyo escrito. Eso es
exactamente lo que el mandato manda corregir —«conserva las variables individuales declaradas por cada paciente,
incluyendo bicarbonato, PaCO₂ y frecuencia sinusal intrínseca»; «no impongas valores universales de familia cuando
corresponden a características individuales»— y es un **hueco de traslado**, no una decisión.

### La ida y vuelta

Con el HCO₃ y la PaCO₂ del banco, `carbonic_ph` devuelve **7,3696** contra el 7,37 declarado y **7,4010** contra el
7,40. La diferencia admitida se **calcula** del medio paso del redondeo a un decimal del propio banco
(`log10((HCO₃ + 0,05) / HCO₃)`, unas once diezmilésimas de pH), no se elige: es la misma ecuación por los dos lados.

## 3. Qué se construyó

| pieza | dónde | qué hace |
|---|---|---|
| `with_acid_base(adapter)` | `runtime_shadow_families.py` | una **copia** del adaptador de la familia que declara la vía, con las cuatro cantidades leídas del núcleo y el gas de llegada del banco. **Nunca se registra**: la autoridad viva de desarrollo de presión, sus concesiones y sus instantáneas no la ven |
| `acid_base_minute(state, anchors, profile)` | `runtime_shadow_families.py` | las diez cantidades del gas para un minuto, o `None` si el perfil no declara la vía — nunca lanza |
| `LabSession.blood_gas()` | `candidate_lab/session.py` | el gas por minuto, pedido **por atributo** a la capa de sombra igual que los canales de estado, de modo que el paquete no importa la capa y la guarda de aislamiento no se mueve |
| quinta clase de procedencia | `candidate_lab/bedside.py` | `COMMON_CORE_SHADOW_UNDER_AN_OPEN_FACULTY_DECISION` |

### La quinta clase de procedencia, y por qué hacía falta

Publicar estas tres celdas como `COMMON_CORE_SHADOW` a secas sería mentir: el perfil comprometido de la familia sigue
sin declarar la vía y la negativa del núcleo sigue en pie. Dejarlas como `CORE_REFUSES_FOR_THIS_PROFILE` también,
porque la celda **sí** trae el número. La clase nueva dice las dos cosas, **nombra la decisión abierta en la propia
celda** (`open_decision: "GI-D3"`) y conserva la clase declarada al lado (`declared_provenance`). La compuerta de
presentación la hace cumplir: una celda de esta clase que no nombre su decisión, o que no sea del gas, es un problema
de presentación y el panel no se puede enseñar.

## 4. El antes y el después, sobre el mismo panel

| indicador | ANTES | DESPUÉS |
|---|---|---|
| campos que el núcleo gobierna en el laboratorio | **9 / 17** | **12 / 17** con la vía declarada; **9 / 17** sin ella |
| celdas del gas | tres rehusadas, valor `None` | tres con número, motor dentro y la decisión abierta nombrada |
| bicarbonato y PaCO₂ de llegada de los dos casos | la referencia universal 24,0 / 40,0 | el gas que **el banco escribe** para cada paciente |

Apagado por omisión quiere decir **idéntico**, no parecido: sin la bandera, las tres celdas vuelven a
`CORE_REFUSES_FOR_THIS_PROFILE`, con `value`, `raw`, `engine` y `open_decision` en `None`, y se comprueba celda por
celda.

## 5. Hallazgo clínico, medido y no corregido

Con el sangrado activo de desarrollo, la acidosis **mejora sola**. La carga ácida baja en todo el tramo y cada vez
más despacio —la producción por déficit frena al aclaramiento pero no llega a superarlo—, de modo que en una hora de
sangrado el bicarbonato **sube**:

| `gi_bleed_57m` | min 0 | 15 | 30 | 45 | 60 |
|---|---|---|---|---|---|
| carga ácida | 6,70 | 5,96 | 5,41 | 5,02 | 4,79 |
| HCO₃ | 17,3 | 18,0 | 18,6 | 19,0 | 19,2 |
| pH | 7,370 | 7,373 | 7,374 | 7,374 | 7,373 |
| PaCO₂ | 31,0 | 32,1 | 33,0 | 33,7 | 34,1 |

**No se tocó ninguna constante para cambiarlo.** La tasa de sangrado de esta familia ya está declarada como
referencia histórica de desarrollo y **no** como una tasa identificada clínicamente (`TD-148`), y qué tasa haría
progresar la acidosis pertenece a esa decisión, no a ésta. El sentido de la respuesta —la pendiente se aplana al
sangrar— es el correcto, y eso es lo que esta etapa podía demostrar.

## 6. Qué sigue abierto

- **`GI-D3` sigue abierta, y es clínica.** Que el valor sea común en el repositorio no demuestra que una hemorragia
  digestiva produzca ácido por el **mismo** acoplamiento déficit → ácido que un infarto o una crisis asmática. Eso es
  lo que hay que decidir, y no es una magnitud: es si el mecanismo aplica.
- **La PaCO₂ de reposo y el techo de la compensación** no se revisaron para esta familia.
- **El exceso de base no se representa.** `max(0, HCO₃ de referencia − HCO₃ del caso)` trunca en cero, así que un
  caso con bicarbonato por encima de la referencia (medido: `acs_48m_wellens`, 24,4 contra 24,0) tiene carga cero y no
  alcalosis metabólica. Declarado en `TD-844`, sin tocar.
- **Nadie ha revisado una trayectoria del gas.** Ninguna persona docente ha visto estas series.

## 7. Qué no se tocó

`clinical_core/`, el lector (`family_parser.py`, `active_order_context.py`), `clinical_cases.py`, `family_engine.py`,
`validation/`, los baselines, las instantáneas, las concesiones, ningún registro sellado de `docs/revision/`, la rama
`demo-estable` ni su despliegue. Ningún adaptador registrado cambió, ninguna autoridad se amplió, el piloto sigue
**pospuesto** y la sala del residente muestra exactamente lo mismo que antes.
