# Fase 13 · Las dos etiquetas de perfusión, derivadas del relleno que el núcleo ya gobierna

**Estado:** conectadas en el laboratorio de desarrollo, **apagadas por omisión**
(`MRS_CANDIDATE_LAB_PERFUSION_LABELS`). No es autoridad, no cambia la sala del residente, no es fisiología nueva y
**no responde a `C-D4`**.

## 1. El error que esto corrige no era de medición, era de consecuencia

El panel publicaba `extremities` y `peripheral_perfusion` como `NOT_PRODUCED_BY_THE_CORE`, con un motivo **correcto**:
«una etiqueta que el motor heredado deriva de su propio relleno; el núcleo publica el número, no la etiqueta». Lo que
no se seguía de ahí es que las celdas tuvieran que quedar vacías. Dos hechos ya estaban medidos y publicados:

1. **El relleno capilar lo gobierna el núcleo.** Es uno de los nueve observables que ya sostiene, y la revisión
   preliminar de E4 lo llamó «el acierto del núcleo».
2. **La regla que convierte ese número en etiqueta ya está escrita**, en `family_engine.py`, dentro del cuerpo de la
   función del minuto:

```python
perfusion = ("preserved" if crt < 2.6 else "mildly impaired" if crt < 3.5 else "impaired"
             if crt < 5.5 else "severely impaired" if crt < 7 else "critical")
extremities = "Warm" if crt < 3 else "Cool" if crt < 5.5 else "Cold"
```

No había que inventar nada. Sólo leerlo.

## 2. Por qué esto no elige ninguna magnitud

Los cortes son los del repositorio, copiados a la capa y **fijados contra su fuente por el AST**: `test_a1` parsea
`family_engine.py`, extrae las dos cascadas de la propia sintaxis —sin importar ni ejecutar el motor— y exige que la
copia coincida exactamente. Si alguien cambia el motor y no la capa, **la prueba se pone roja**. Es el mismo contrato
que el repositorio ya usa para los nombres de los cinco desenlaces del procedimiento: se copia para no importar, y se
fija para que la copia no sea una segunda versión que se aparta.

## 3. Lo que se conserva, y es lo más fácil de perder al copiar una cascada

La regla del motor **no sigue ciegamente al número**:

```python
if abs(crt - baseline_crt) < .75:
    perfusion = str(base.get("peripheral_perfusion", perfusion))   # gana lo que el caso declaró
else:
    extremities = "Warm" if crt < 3 else ...                       # y sólo entonces se recalcula
```

Mientras el relleno no se aparte más de **0,75 s** del que el caso declaró, la etiqueta declarada **gana** y las
extremidades no se recalculan. Esa banda es clínica —un cambio pequeño del relleno no reclasifica a un paciente— y se
conserva entera, con su borde exacto: 0,75 justo **ya está fuera**, porque el motor compara con `<`. Quitarla haría
que la etiqueta bailara con la tercera cifra decimal.

## 4. La sexta clase de procedencia

| clase | qué dice |
|---|---|
| `CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE` | el **número** es del núcleo; la **regla** de la etiqueta es la del motor heredado, copiada y fijada |

Las dos mitades se nombran porque son distintas. Decir sólo «del núcleo» ocultaría que los cortes no son suyos; decir
«no producida» —que es lo que decía antes— ocultaba que el número sí lo es y que la etiqueta no hay que inventarla. A
diferencia del gas, **no hay decisión docente abierta detrás**: no se elige nada.

## 5. Lo que no se infla

| cifra | con las etiquetas | sin ellas |
|---|---|---|
| `governed_now` (lo que el núcleo produce entero) | **sin cambio** | sin cambio |
| `governed_now_including_pinned_labels` | **+2** | igual a `governed_now` |

Las etiquetas **no se suman** al indicador de campos gobernados, y hay una prueba que lo exige (`test_c2`): contarlas
como gobernadas por el núcleo inflaría la cifra. Quien revise ve las dos y decide cuál le sirve. Con la vía
ácido-base y las etiquetas, el panel pasa de los 9 campos originales a **12 gobernados** más **2 por regla fijada**.

Apagado por omisión vuelve a significar **idéntico**: sin la bandera las dos celdas regresan a
`NOT_PRODUCED_BY_THE_CORE` con `value`, `raw` y `engine` en `None`, y **nunca** se rellenan con la etiqueta del motor
heredado —que es precisamente lo que esta clase existe para impedir—. Hay control positivo de la celda vacía: si el
canal viajó y el minuto no trae etiqueta, la celda lo declara.

## 6. Lo que sigue abierto

- **`C-D4` no se tocó.** La **palabra** del estado mental sigue siendo una decisión docente abierta: el núcleo publica
  un nivel entero 0–3 y qué palabra corresponde a qué nivel **sí** exige elegir. Esta pieza no la inventa, y la
  diferencia con las etiquetas de perfusión es exactamente esa: aquí los cortes existían, allí no.
- **`work_of_breathing` sigue sin producirse.** El núcleo no publica trabajo respiratorio para esta familia, y no es
  derivable de ningún número que ya gobierne.
- **Nadie ha revisado una trayectoria de etiquetas.** Ninguna persona docente ha visto estas series.

## 7. Qué no se tocó

`clinical_core/`, el lector, `family_engine.py` —se **lee** su fuente, no se edita—, `clinical_cases.py`,
`validation/`, los baselines, las instantáneas, las concesiones, ningún registro sellado, ningún adaptador
registrado, `demo-estable`. Ninguna autoridad se amplió y el piloto sigue **pospuesto**.
