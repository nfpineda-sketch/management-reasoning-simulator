# Por qué la consciencia común no se recupera

Punto 2 del mandato del 2026-12-28: «Comprueba deterioro, recuperación, recaída y respuesta a intervenciones en todas
las familias pertinentes». Este expediente es el resultado de esa comprobación, medida sobre pacientes completos con
el núcleo real y los escritores reales de cada adaptador. **Ninguna magnitud se eligió, ningún corte se movió y
`clinical_core/` no se tocó.**

Arneses: `test_consciousness_recovery_analysis.py` (la lectura) y `test_consciousness_recovery.py` (11 pruebas que la
fijan). Los dos son `test_*` y sólo lectura.

## 1. La cadena presión → flujo → entrega → carga está intacta

La matriz de promoción (`docs/PHASE6_PROMOTION_MATRIX.md` §3.1) decía que el canal neurológico común «vale cero en las
veinte trayectorias» y recomendaba promover la consciencia **primero**. Esa medición se hizo sobre la hemorragia
digestiva. Medir las seis familias dice algo más preciso:

| familia | caso | entrega relativa al min 60 | F al min 60 | cruza el umbral de fallo (0,750) |
|---|---|---|---|---|
| `gi_bleed` | `gi_bleed_57m` | 0,9560 | 0,0000 | minuto **331** |
| `acs` | `acs_70f_left_main` | 0,7800 | 0,0000 | minuto **69** |
| `pulmonary_edema` | `pulmonary_edema_58m` | 0,9672 | 0,0000 | nunca |
| `pulmonary_embolism` | `pulmonary_embolism_61m` | 0,7437 | **0,0043** | minuto **59** |
| `opioid` | `opioid_35m` | 1,0000 | 0,0000 | nunca |
| `asthma` | `asthma_49m` | 1,0000 | 0,0000 | nunca |

**El canal no está muerto.** La embolia pulmonar lo enciende **dentro** del encuentro de 60 minutos y su carga
sistémica ya no es cero al minuto 60. El ACS lo cruza justo al salir, en el 69.

**La hemorragia digestiva es la más lenta de las seis**, y es justamente la familia sobre la que se concluyó que el
canal estaba muerto. Su entrega cae un 4,4 % en una hora y el umbral de fallo exige un 25 %: tarda 331 minutos en
llegar, y el encuentro dura 60. El cero de GI no es un defecto del canal — es un insulto que no alcanza.

Esto **acota la recomendación de la matriz**: promover la consciencia no movería ninguna cifra de la hemorragia
digestiva mientras el insulto tarde 331 minutos. Lo que gobierna ese cero está **aguas arriba** — la tasa de sangrado
(punto 3 del mandato) y la severidad de llegada (`D0`, propuesta y pendiente) — y no en el mecanismo de consciencia.
Este expediente **no elige** ninguna de las dos.

## 2. El defecto real es la irreversibilidad, no la magnitud

`systemic_consciousness.primary_neurologic` es `max(N, ARRIVAL_FLOOR[nivel de llegada])`, y `readout` compone las tres
contribuciones con `max`. De ahí sale la consecuencia medida:

**Dos familias llegan deterioradas con la entrega intacta** y arrastran el borde inferior de su categoría como piso
constante durante los 61 minutos:

| familia | nivel de llegada | piso | deterioro observable | valores distintos en 61 min |
|---|---|---|---|---|
| `opioid` | 2 (`OBTUNDED`) | 0,50 | 0,5000 | **1** |
| `asthma` | 1 (`SOMNOLENT`) | 0,25 | 0,2500 | **1** |

En el opioide, `N = 0,0000` en todos los estados: el deterioro **no viene de la fisiología**, viene del piso.

### El control decisivo

El paciente opioide recibe `clinical_core.opioid_migration.naloxone` — el contribuyente certificado que el adaptador
construye cuando el residente ordena naloxona en la página real — al minuto 10:

| | min 0 | min 30 | min 60 | valores distintos |
|---|---|---|---|---|
| sin naloxona | 0,5000 | 0,5000 | 0,5000 | 1 |
| con naloxona al min 10 | 0,5000 | 0,5000 | 0,5000 | 1 |

**El antídoto específico no mueve la consciencia ni una milésima.** `TD-551` ya lo había declarado en palabras — «la
causa más reversible de las cinco es la única que no puede revertir» —; aquí está medido sobre un paciente completo con
su intervención real.

### Por qué es estructura y no magnitud

El piso de llegada es **correcto como condición inicial**: el paciente llegó obnubilado, y eso es un dato del caso. Es
**incorrecto como suelo permanente**, porque confunde «llegó así» con «está así para siempre». La corrección no pide
ningún número: pide **declarar cuál de las causas de llegada es reversible y cuál no**, y dejar que la reversible
descargue por la primitiva de relajación que el núcleo ya tiene certificada. Hoy nada lo declara, y por eso la lesión
estructural —que debe ser estática— y la depresión farmacológica —que debe revertir— comparten el mismo canal estático.

## 3. Lo que este expediente NO dice

- No dice que los cortes de categoría estén mal. `CATEGORY_CUTS` y `ARRIVAL_FLOOR` se leyeron y **no se movieron**.
- No elige una tasa de sangrado ni una severidad de llegada.
- No propone ninguna magnitud, ni una constante de relajación.
- No dice que la hemorragia digestiva y el opioide tengan la misma causa: GI llega en nivel 0 con piso 0,0, así que el
  piso **no** la explica. Son dos causas distintas del mismo cero observable, y el arnés las separa con una prueba.
- No promueve nada: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y ningún adaptador cambió.

## 4. Lo que queda a decisión docente

1. **La regla de composición de las contribuciones.** Hoy es `max`; `producto` (`1 − Π(1−b)`, ya escrita en la capa
   como `phase6_mechanisms.consciousness.independent_composition`), `max` y `media` son las candidatas registradas.
   Ninguna está elegida.
2. **La constante con que una carga de llegada reversible descarga**, si se decide que descargue.
3. **Si la depresión farmacológica debe separarse del canal estructural**, que es la corrección que esta medición
   fundamenta y la única de las tres que no exige un número.
