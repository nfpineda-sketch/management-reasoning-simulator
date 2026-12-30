# Fase 13 · La palabra del estado mental, y cómo `C-D4` se estrecha

**Estado:** conectada en el laboratorio de desarrollo, **apagada por omisión**
(`MRS_CANDIDATE_LAB_CONSCIOUSNESS_WORD`). `C-D4` **sigue abierta** —se estrecha, no se cierra—, no es autoridad, no
cambia la sala del residente y no declara equivalencia clínica de nada.

## 1. Lo que `C-D4` decía, y lo que la medición dice

`C-D4` se venía enunciando como «qué palabra corresponde a qué nivel», y el laboratorio hacía bien en no inventarla:
publicaba el campo como `CORE_PRODUCES_ANOTHER_QUANTITY` con el motivo «el núcleo publica un entero 0–3; qué palabra
corresponde a qué nivel es la decisión docente abierta y este laboratorio no la inventa».

Medido, **la palabra nunca fue lo que había que inventar**. El motor heredado declara el mapeo de forma explícita y
uno a uno, y el núcleo publica un índice de categoría en el **mismo rango y el mismo orden**:

| índice | núcleo (`systemic_consciousness.CATEGORIES`) | sala (`family_engine._NAME_OF`) | |
|---|---|---|---|
| 0 | `NO_MATERIAL_OBSERVABLE_IMPAIRMENT` | `Alert` | |
| 1 | `SOMNOLENT` | `Drowsy` | |
| 2 | `OBTUNDED` | `Obtunded` | **coincide literalmente** |
| 3 | `UNRESPONSIVE` | `Unresponsive` | **coincide literalmente** |

Cuatro escalones a cada lado, los mismos índices, y **dos de los cuatro coinciden palabra por palabra**. Los otros dos
son el mismo escalón dicho de dos maneras. Las dos constantes se copian a la capa y **se fijan contra su fuente por el
AST**, en los dos sentidos: `_NAME_OF` y su inverso `_LEVEL_OF` tienen que ser consistentes, de modo que la copia no
puede ser una tabla con huecos.

## 2. La pregunta que sí queda abierta

> **¿El índice que el núcleo deriva de la carga de consciencia (cortes 0,25 / 0,50 / 0,80) y el nivel que el motor
> heredado deriva de sus escaleras de presión, saturación y glucosa son el mismo nivel clínico?**

Que los dos sean ordinales de cuatro escalones **no demuestra** que el escalón 2 de uno sea el escalón 2 del otro, y
esta capa **no lo declara**: publica la palabra diciendo de dónde sale cada mitad y deja la pregunta con su nombre
—`C-D4`— viajando dentro de la propia celda. El mandato prohíbe declarar equivalencia clínica por la magnitud de una
diferencia numérica; aquí ni siquiera se compara una magnitud, y por eso la afirmación que **no** se hace es
precisamente ésa.

La pregunta nueva es más estrecha y mucho más contestable para una persona docente que la anterior: no pide escoger
vocabulario, pide juzgar si dos escalas miden lo mismo. Y está escrita **en el código**, no sólo en este documento
(`CONSCIOUSNESS_OPEN_QUESTION`, con una prueba que lo exige).

## 3. Lo que no se infla, y lo que no se pierde

- `governed_now` **no** suma la palabra: su número es del núcleo y su regla no, igual que las dos etiquetas del
  relleno. La cuenta va aparte.
- **Sin su bandera, la celda vuelve a `CORE_PRODUCES_ANOTHER_QUANTITY` y no a `NOT_PRODUCED_BY_THE_CORE`.** El núcleo
  **sí** produce el entero, así que decir «no producido» ahí perdería la información que la clase anterior daba. Cada
  campo vuelve a lo que era, no a un valor común —las dos etiquetas del relleno sí vuelven a «no producido», porque de
  ellas el núcleo no produce nada—.
- La palabra **sólo** acepta los cuatro índices exactos. Un 1,5 no es una categoría a medio camino y truncarlo a 1
  sería inventar un nivel que el núcleo no publicó; un `True` no es el nivel 1 aunque Python los sume igual. Los dos
  devuelven nada, y hay prueba.
- Control positivo: una etiqueta con otro nombre **no puede entrar por esta puerta**, de modo que la celda nunca se
  rellena con el estado mental del motor heredado.

## 4. El panel, al cierre de esta línea

| clase | campos |
|---|---|
| el núcleo lo produce entero (`COMMON_CORE_SHADOW`) | 9 |
| el núcleo tiene la física y **se niega** para este perfil (gas, `GI-D3`) | 3 |
| **número del núcleo + regla del motor fijada** (relleno ×2, palabra ×1) | **3** |
| el núcleo no produce nada (`respiratory_support`, `work_of_breathing`) | 2 |

**12 gobernados** —9 enteros más los 3 del gas, cuando su bandera está puesta— y **3 por regla fijada**. Quedan **2**
campos sin ninguna ruta: el soporte respiratorio y el trabajo respiratorio, que el núcleo no publica y no son
derivables de ningún número que ya gobierne.

## 5. Qué no se tocó

`clinical_core/` —`systemic_consciousness.py` se **lee**, no se edita—, el lector, `family_engine.py` —igual: se lee
su fuente—, `clinical_cases.py`, `validation/`, los baselines, las instantáneas, las concesiones, ningún registro
sellado, ningún adaptador registrado, `demo-estable`. Ninguna autoridad se amplió, `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED`
sigue abierta y el piloto sigue **pospuesto**.
