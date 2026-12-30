# Fase 13 · El control de la fuente sí llega al mecanismo, y la medición publicada lo subcontaba

**Estado:** medición corregida. **No se cambió ninguna física, ningún parámetro y ningún adaptador.** Lo que cambia
es un indicador del mandato: las intervenciones que llegan al mecanismo del núcleo pasan de **4 / 6** a **5 / 6**.

## 1. Las dos direcciones de la misma regla

El mandato prohíbe contar como integrado lo que sólo existe como cálculo, candidato, destino de escritura, prueba o
documento. Esta pieza aplica **el recíproco**, que es igual de necesario para que el indicador signifique algo: no
contar como desconectado lo que sí está conectado por otro camino.

`docs/PHASE12_GI_EFFECTIVE_MATRIX.md` publica «4 de las 6 órdenes probadas llegan al mecanismo» y pone la hemostasia
endoscópica entre las que el adaptador registrado **no representa**. Medido por los dos caminos, eso es cierto del
camino de la **orden** y falso del **mecanismo**.

## 2. El camino real, probado

```
interconsulta de gastroenterología → regla del motor heredado → family_state.endoscopy_at
        → gi_interventions(...) → clinical_core.logistics.EndoscopicHemostasis → el libro de sangre del núcleo
```

Cada eslabón está medido en `test_gi_source_control_reach.py` (8 pruebas, sólo lectura):

| comprobación | resultado |
|---|---|
| el mapeo compartido construye la intervención cuando `endoscopy_at` está puesto, y **nada** cuando no | `['EndoscopicHemostasis']` / `[]` |
| mueve cantidades reales en los dos casos | sangre perdida **150,0 → 80,2 mL**, déficit de volumen **−134,3 → −68,5** (`gi_bleed_57m`, procedimiento al minuto 30) |
| hasta el minuto del procedimiento las dos corridas son la misma | idénticas al minuto 29 |
| el sangrado **no se corta en seco** | sigue subiendo tras el procedimiento, mucho más despacio: hay residual |

## 3. Por qué el camino de la orden está vacío **a propósito**

El procedimiento no lo realiza quien lo pide. La regla del motor heredado lo ejecuta sólo una vez que
gastroenterología ha sido consultada, y la latencia es la del motor, no una inventada en la capa. Mapear además la
orden de tipo `procedure` a la intervención del núcleo sería exactamente lo que el mandato prohíbe: «no equipares
solicitar una intervención con haberla realizado ni con haber conseguido su efecto». **El hueco es la representación
correcta**, y por eso esta pieza no lo tapa: lo fija con una prueba para que nadie lo lea como un defecto.

## 4. Un procedimiento que nunca ocurrió no es un procedimiento que falló

Sin procedimiento y con un procedimiento fallido **la sangre perdida coincide** —la fracción residual se queda en
1,0—, de modo que el libro de sangre **no puede distinguirlos por sí solo**: la diferencia está en que el registro
dice que el procedimiento ocurrió. Fijado con una prueba, para que la igualdad de la cifra no se lea nunca como «da
igual».

## 5. Los cinco desenlaces: existen, corren y están clínicamente ordenados

Medido con la compuerta `MRS_PHASE5_GI_SOURCE_CONTROL` puesta, sobre `gi_bleed_57m`:

| desenlace | calendario (minuto desde la hemostasia → fracción residual) | sangre **no** perdida |
|---|---|---|
| hemostasia fallida | (0 → 1,0) | 0,0 mL |
| resangrado tras hemostasia | (0 → 0,1), (45 → 1,0) | 101,25 mL |
| hemostasia parcial | (0 → 0,4) | 309,0 mL |
| resangrado y repetición | (0 → 0,1), (45 → 1,0), (65 → 0,1) | 418,5 mL |
| hemostasia exitosa | (0 → 0,1) | 463,5 mL |

**El orden es la comprobación clínica**, y sale correcto: fallida < resangrado < parcial < resangrado con repetición
< exitosa.

### El hallazgo que esto corrige

`candidate_lab/source_effect.py` declara que los otros cuatro desenlaces no tienen observable en el laboratorio
porque «necesitan una fracción residual distinta de la que el caso declara» y «elegir otra fracción es elegir una
magnitud, que este laboratorio no hace». Medido, **la magnitud ya está elegida y declarada** en el calendario del
propio cierre: 0,1, 0,4 y 1,0, con sus minutos. Lo que separa los cuatro desenlaces del laboratorio **no es la
física ni una magnitud por elegir: es la ubicación.** El cierre vive en un arnés `test_*` y el paquete del
laboratorio no puede importarlo.

## 6. El siguiente entregable ejecutable de esta línea

Mover el calendario de los cinco desenlaces del arnés a una capa importable (fuera de `clinical_core/`, como
`runtime_tone_support.py` o la vía ácido-base de P13-01), para que el laboratorio lo lea por atributo con su
bandera y su clase de procedencia. Es la misma forma que ya funcionó con el gas y **no requiere ninguna decisión
clínica**: las fracciones están declaradas.

**No se hizo ahora, y el motivo es explícito**: ese cierre está dentro del candidato inmutable `93d0a100` que se
está certificando, y el mandato prohíbe introducir modificaciones en un candidato en certificación. Se hace sobre la
cabeza siguiente.

## 7. La sexta intervención

La norepinefrina no llega por **ningún** camino hoy, y el motivo está fijado en la prueba: `availability()` devuelve
«the live common core PHASE2_AMENDMENT_7 is not a certified member of the core lineage: CANDIDATE
(active_core_certified)». No es un hueco de mapeo: es la compuerta de linaje haciendo su trabajo. **Esa cuenta se
mueve sola cuando la Enmienda 7 se certifique y se promueva**, sin tocar una línea de física.

## 8. Qué no se tocó

`clinical_core/`, el lector, `clinical_cases.py`, `family_engine.py`, `validation/`, los baselines, las
instantáneas, las concesiones, ningún registro sellado, ningún adaptador registrado, `demo-estable`. **Tampoco
`test_phase12_gi_matrix_analysis.py` ni su documento generado**, por estar dentro del candidato en certificación: la
corrección de lectura queda fijada por el arnés nuevo y declarada en `TD-846`.
