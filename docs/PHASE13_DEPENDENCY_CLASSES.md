# Fase 13 · las dependencias del motor heredado, clasificadas en las cinco clases del mandato

**Alcance.** El apartado 8 del mandato nocturno del 2026-12-30 pide «clasificar las dependencias en
fisiología común, fisiología específica, intervenciones, orquestación y presentación», **medida y no
declarada**. Cierra la parte medible de `TD-830`. No cubre la hemorragia digestiva ni `candidate_lab/`.

**Lo que este ciclo NO hace.** No retira ninguna dependencia, no edita ningún módulo del motor, no toca
`clinical_core/`, el lector, el banco, `validation/`, los baselines ni ningún registro sellado, no abre
ninguna enmienda, no amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`) y no
cambia lo que ve el residente. **Clasificar una dependencia no la retira.**

**Dónde está la medición.** `test_family_dependency_classes_analysis.py` (capa de **sólo lectura**, prefijo
`test_` a propósito para quedar fuera del censo de módulos raíz) y su arnés
`test_family_dependency_classes.py`. Huella de `measured()`: `f7fc66045e24f486de1fac72bf06625856933f9b4f2dca6f5ab58566c2fa2ff0`.

---

## 1 · Por qué esta clasificación no se puede escribir a mano

Los nombres de los módulos sugieren su clase con fuerza: `acs_reperfusion` suena a fisiología de una
enfermedad y `language` a presentación. Precisamente por eso **leerlos no mide nada**: una clasificación que
coincide con los nombres no demuestra haber medido. Aquí cada módulo recibe sus señales del árbol y la clase
sale de una regla escrita que se aplica en un orden declarado.

### 1.1 · Dos señales se midieron y NO se usan, y decirlo es parte del resultado

Una primera versión de esta capa clasificó con el alcance de pantalla y con la escritura de observables, y
dio un resultado absurdo: `language` como intervención, `clinical_time` como presentación y `trauma_hemorrhage` como orquestación: el absurdo que obligó a medir la fase. Medido:

| señal | cifra | por qué no entra en la regla |
|---|---|---|
| `alcanzado_por_pantalla` | **True en 33 de 33** | alguna pantalla importa `family_engine`, que importa a todos: el cierre de imports no puede separar presentación de fisiología dentro del motor |
| `escribe_un_observable` | 7 escritores, de los cuales **5 no los ejecuta ningún encuentro** (0,7143) | los que asignan claves visibles son sobre todo el motor de casos generados y los informes: declaran la FORMA del estado visible, no lo calculan |

Las dos siguen medidas y publicadas, para que se vea por qué no están en la regla. **Arreglar la regla a mano
hasta que coincidiera con lo que los nombres sugieren habría sido clasificar por el nombre.**

## 2 · La señal que sí tiene mordida: bajo qué fase del motor corre cada módulo

Cuando una función del módulo se llama, se sube por la pila hasta el primer marco de `family_engine.py` y se
anota el nombre de esa función. Eso no es una opinión sobre el módulo: es **la estructura que el propio motor
le da**. La fase de fisiología es `_minute`; las de orden, presentación y preparación van
declaradas por su nombre en la capa.

## 3 · La regla, en su orden de aplicación

| # | clase | condición |
|---|---|---|
| 1 | `NO_EJECUTADO` | ningún encuentro de espera ni de acción definitiva de las doce familias ejecuta una función suya. NO es código muerto: el repertorio de planes no pide exámenes, imágenes ni ajustes de ventilador |
| 2 | `FISIOLOGIA_ESPECIFICA` | corre bajo `_minute` y lo ejecuta una sola familia |
| 3 | `FISIOLOGIA_COMUN` | corre bajo `_minute` y lo ejecutan varias familias |
| 4 | `INTERVENCIONES` | corre bajo alguna fase de orden y nunca bajo `_minute` |
| 5 | `PRESENTACION` | corre sólo bajo fases que arman lo que el residente lee |
| 6 | `ORQUESTACION` | corre bajo la preparación o fuera del motor, y nunca bajo `_minute` ni bajo una fase de orden |
| 7 | `SIN_CLASIFICAR` | ninguna de las anteriores: la regla no alcanza y decirlo es la medición |

**Los controles de que la regla tiene mordida** son filas de señales construidas a propósito, no módulos del
árbol: las **7** clases son alcanzables, una sola señal mueve la clase (`FISIOLOGIA_COMUN` → `FISIOLOGIA_ESPECIFICA`), el minuto gana a una fase de orden (sí) y el alcance de pantalla no mueve ninguna (sí).

## 4 · El resultado

| clase | módulos |
|---|---|
| **fisiología común** (`FISIOLOGIA_COMUN`) | **9** |
| **fisiología específica** (`FISIOLOGIA_ESPECIFICA`) | **7** |
| **intervenciones** (`INTERVENCIONES`) | **4** |
| **orquestación** (`ORQUESTACION`) | **2** |
| **presentación** (`PRESENTACION`) | **1** |
| **ningún encuentro de espera ni de acción definitiva lo ejecuta** (`NO_EJECUTADO`) | **10** |
| **sin clasificar** (`SIN_CLASIFICAR`) | **0** |

### 4.1 · Módulo por módulo, con la evidencia al lado

| módulo | clase | familias | fases del motor |
|---|---|---|---|
| `acs_reperfusion` | fisiología común | 3 | `_minute`, `_order`, `_surface` |
| `airway_pharmacology` | fisiología común | 12 | `_minute`, `_surface` |
| `analgesia` | fisiología común | 12 | `_minute`, `_surface` |
| `glucose_rescue` | fisiología común | 12 | `_glucose_consciousness`, `_line_for`, `_medicine_effect`, `_minute`, `_order`, `_surface` |
| `inotrope_support` | fisiología común | 12 | `_minute`, `_surface` |
| `patient_body` | fisiología común | 12 | `<fuera del motor>`, `_minute`, `_surface`, `weight_rules_apply` |
| `urine_output` | fisiología común | 12 | `_minute`, `_order` |
| `weight_based_doses` | fisiología común | 12 | `<fuera del motor>`, `_minute`, `_surface` |
| `work_of_breathing` | fisiología común | 12 | `_minute`, `_surface` |
| `anaphylaxis_reaction` | fisiología específica | 1 | `_minute`, `_order`, `_surface` |
| `asthma_complications` | fisiología específica | 1 | `_minute`, `_surface` |
| `bradycardia_toxicology` | fisiología específica | 1 | `_minute`, `_surface` |
| `opioid_reversal` | fisiología específica | 1 | `_minute`, `_surface` |
| `pe_obstruction` | fisiología específica | 1 | `_initialize`, `_minute`, `_pe_attributable`, `_surface` |
| `preload_response` | fisiología específica ·fina | 1 | `_minute` |
| `trauma_hemorrhage` | fisiología específica | 1 | `_haemorrhage_active`, `_minute`, `_order`, `_surface`, `execute_family_bundle` |
| `active_order_context` | intervenciones ·fina | 12 | `_validate` |
| `antipyretics` | intervenciones | 12 | `_order`, `_surface` |
| `bradycardia_support` | intervenciones | 2 | `_order`, `_surface` |
| `event_provenance` | intervenciones | 12 | `<fuera del motor>`, `execute_family_bundle` |
| `asthma_ventilation` | ningún encuentro de espera ni de acción definitiva lo ejecuta | 0 | `<nunca>` |
| `clinical_time` | ningún encuentro de espera ni de acción definitiva lo ejecuta | 0 | `<nunca>` |
| `coupled_encounter` | ningún encuentro de espera ni de acción definitiva lo ejecuta | 0 | `<nunca>` |
| `ecg12` | ningún encuentro de espera ni de acción definitiva lo ejecuta | 0 | `<nunca>` |
| `efast_report` | ningún encuentro de espera ni de acción definitiva lo ejecuta | 0 | `<nunca>` |
| `family_reports` | ningún encuentro de espera ni de acción definitiva lo ejecuta | 0 | `<nunca>` |
| `generated_airway` | ningún encuentro de espera ni de acción definitiva lo ejecuta | 0 | `<nunca>` |
| `generated_engine` | ningún encuentro de espera ni de acción definitiva lo ejecuta | 0 | `<nunca>` |
| `generated_pe` | ningún encuentro de espera ni de acción definitiva lo ejecuta | 0 | `<nunca>` |
| `patient_appearance` | ningún encuentro de espera ni de acción definitiva lo ejecuta | 0 | `<nunca>` |
| `observation_consistency` | orquestación ·fina | 12 | `<fuera del motor>` |
| `unexecuted_items` | orquestación ·fina | 12 | `<fuera del motor>` |
| `language` | presentación ·fina | 1 | `_class_label` |

**Clases que se apoyan en una sola fase** (evidencia fina, nombrada y no escondida): `active_order_context`, `language`, `observation_consistency`, `preload_response`, `unexecuted_items`.

**`SIN_CLASIFICAR` queda en 0.** La salida existe igual: forzar los 33
módulos dentro de cinco cajas sería inventar la medición, y si la fase no alcanzara, la capa lo diría.

### 4.2 · La frontera de `NO_EJECUTADO`: no es código muerto

Los **10** módulos de esa clase caen ahí **por construcción del repertorio**:
los planes con que se trazó sólo esperan o dan una acción definitiva del banco. El repertorio nunca pide:

* examinar una región del cuerpo;
* pedir un ECG de 12 derivaciones;
* pedir una imagen o un eFAST;
* ajustar un ventilador;
* abrir un caso generado;

así que un módulo de examen, de imagen o del motor de casos generados cae en esa clase sin que eso diga nada
sobre si alguien lo ejecuta en otro camino.

## 5 · La corrección medida de `TD-830`

`TD-830` dejó dicho que C6 «mide ejecución y no fisiología, lo que sobreestima en **dos** familias». Con las
clases, la cifra se puede comprobar: de los módulos exclusivos que C6 cuenta, cuáles escriben fisiología.

| familia | C6 | módulo exclusivo | ¿es fisiología? |
|---|---|---|---|
| `acs` | 1 | `preload_response` | **sí** |
| `anaphylaxis` | 1 | `anaphylaxis_reaction` | **sí** |
| `asthma` | 1 | `asthma_complications` | **sí** |
| `bradycardia` | 1 | `bradycardia_toxicology` | **sí** |
| `hypoglycemia` | 1 | `language` | **no** |
| `opioid` | 1 | `opioid_reversal` | **sí** |
| `pulmonary_embolism` | 1 | `pe_obstruction` | **sí** |
| `trauma` | 1 | `trauma_hemorrhage` | **sí** |

**Sobreestima en una familia, no en dos**: sólo `hypoglycemia`, cuyo
único módulo exclusivo es `language`, que la clasificación pone en presentación. Las demás retiran fisiología
de verdad.

## 6 · Planes de retiro, con la cifra que cambiaría

El mandato pide el plan de retiro «una vez que una pieza sea integrada correctamente al núcleo». **La
condición se mide, no se supone**: hoy ninguna pieza del motor está integrada —
`COMMON_CORE_RUNTIME_AUTHORITY` = `False` y
`observable_view.COMMON_VIEW_READERS` tiene 0 lectores—.

| pieza | ¿retirable hoy? | qué cifra cambiaría |
|---|---|---|
| los módulos de fisiología del motor heredado | **no** | todas las de su familia: el observable dejaría de tener autor |
| la atribución de C6 de `hypoglycemia` | **sí** | **C6 de `hypoglycemia`, de 1 a 0** |
| la capa de medición de esta fase | **sí** | ninguna · es el mejor resultado posible de un plan de retiro |

**El resumen honesto:** de las tres piezas, dos se retiran sin que cambie ninguna cifra de ningún paciente y una corrige una cifra de la cola; **ningún módulo de fisiología del motor es retirable hoy**, y la condición para que lo sea está nombrada.

## 7 · Estado, sin mezclar las categorías

| categoría | qué cae aquí |
|---|---|
| **implementado** | la capa de clasificación, sus controles sintéticos y su arnés |
| **ejecutado experimentalmente** | la traza con atribución de fase de los 33 módulos sobre las doce familias; la clasificación; la corrección de C6 |
| **integrado efectivamente** | **nada** · ninguna dependencia se retiró y nada cambió en el motor |
| **certificado técnicamente** | **nada de este ciclo** |
| **validado clínicamente** | **nada** · ninguna persona docente revisó esta clasificación |
| **disponible para usuarios** | **nada** · lo que ve el residente no cambió |

## 8 · Decisiones pendientes

1. **Si la amplitud de familias es el criterio de «común»**: la capa mide amplitud **en el motor**, y que un
   módulo que doce familias ejecutan sea un mecanismo clínicamente común es una afirmación que no hace.
2. **Qué hacer con las clases de evidencia fina**: las que se apoyan en una sola fase del motor están
   nombradas y no se refuerzan con nada.
3. **Si C6 debe corregirse en la cola publicada** para `hypoglycemia`, de 1 a 0. El documento de la cola
   **no se reescribe**: es el registro de su etapa.
4. **Qué repertorio de encuentros debería trazar la clasificación**: con exámenes, imágenes y ajustes de
   ventilador, la clase `NO_EJECUTADO` cambiaría, y elegir el repertorio es una decisión de medición.

