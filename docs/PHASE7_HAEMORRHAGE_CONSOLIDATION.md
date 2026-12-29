# Hemorragia: la cuenta del volumen intravascular, con las cinco piezas juntas

**Fecha:** 2026-12-29 · **Rama:** `clinical-encounter-v0.13` · **Mandato:** punto 3 del 2026-12-29
**Estado:** candidato experimental, apagado por omisión. **No** certificado técnicamente, **no** validado
clínicamente, **no** validado educativamente. Ninguna magnitud nueva, ningún parámetro elegido.

---

## 1. Qué pedía el punto 3

> «**3. Hemorragia.** Desarrolla esta línea en paralelo mediante un candidato independiente. Consolida el déficit de
> llegada, el balance intravascular, la pérdida persistente, la reposición y el control de la fuente. **No calibres
> el núcleo para reproducir el motor heredado.**»

Cinco piezas y una prohibición. Antes de construir nada se midió **dónde vive cada pieza hoy**, porque consolidar
cinco cosas que ya existen no es escribirlas de nuevo.

## 2. El mapa, medido (`test_haemorrhage_consolidation_analysis.py`)

`map_problems()` devuelve `[]`: el mapa cuadra con el árbol.

| pieza | dónde vive hoy | ¿el banco la declara? |
|---|---|---|
| déficit de llegada | `phase6_mechanisms/haemorrhage.py` — capa transitoria | **no** |
| balance intravascular | `clinical_core/blood_constraints.py`, `blood_extension.py` — **núcleo** | sí |
| pérdida persistente | capa transitoria + `clinical_core/modules/gi_haemorrhage.py` | sí |
| reposición | `clinical_core/blood_fluid_calibration.py`, `blood_fluid_tau_closure.py` — **núcleo** | sí |
| control de la fuente | capa transitoria + `clinical_core/logistics.py` | **no** |

**Tres de las cinco siguen fuera del núcleo común**, y las tres están bloqueadas por una magnitud provisional:
`ML_EQ_PER_ML_LOST` (= 1,0) en el déficit de llegada y en la pérdida persistente, y `ABX_EFFECT_DRAINED` (= 0,007)
en el control de la fuente. **Ninguna se resuelve aquí**: resolverlas es decisión clínica, y el punto 4 del mandato
dice expresamente que no se adopten magnitudes arbitrarias.

## 3. Lo que el candidato hace: cerrar la cuenta

`phase6_mechanisms/intravascular_balance.py`. No introduce ninguna magnitud y no cambia ninguna cantidad que el
núcleo ya calcula. Lo que hace es **comprobar una identidad** que nadie había escrito:

```
lo que falta  =  lo que faltaba al llegar  +  lo perdido  −  lo retenido de lo dado  −  el relleno transcapilar
```

El núcleo ya lleva las seis cantidades **por separado** en `BloodState` (`shed_ml`, `crystalloid_in_ml`,
`crystalloid_out_ml`, `transfused_ml`, `refill_ml`, `shed_red_cells`). Convivían sin que nada las sumara en una
cuenta **que pudiera fallar**. Ésa es la diferencia entre cinco piezas que coexisten y cinco piezas consolidadas.

**No es la identidad que el núcleo ya tiene.** `integration.check_blood_identity` liga `V` y `Hb` al estado de
sangre bajo el perfil (`V = kappa × C + outside_v`): comprueba que **un estado** es coherente consigo mismo. Ésta
descompone **el curso** en sus términos. Las dos valen a la vez y ninguna implica la otra; se comprobó que el núcleo
acepta cada estado de un curso cuya cuenta dice otra cosa (`test_c4`).

## 4. Lo medido, sobre los dos pacientes reales

Familia `gi_bleed`, testigo `CENTER_REFERENCE`, 60 minutos, fisiología publicada, `python3.11`.

**La identidad cierra en los 61 minutos de los dos casos**, y también con cada intervención:

| curso | perdido | retenido | relleno | falta | ¿cierra? |
|---|---:|---:|---:|---:|---|
| sin intervención | 150,00 | 0,00 | 15,73 | **134,27** | sí |
| hemostasia al minuto 20 | 57,75 | 0,00 | 8,84 | **48,91** | sí |
| 1 unidad de glóbulos al minuto 10 | 150,00 | 300,00 | 0,91 | **−150,91** | sí |
| ambas | 57,75 | 300,00 | 0,91 | **−243,16** | sí |

### Hallazgo 1 · el control de la fuente corta la pérdida y no añade volumen

Medido término por término: lo perdido cae de 150 a 57,75 mL, y lo retenido queda **idéntico** en 0,00. Es la
afirmación central del candidato sobre la quinta pieza, y es la que un control de fuente mal implementado rompería
transfundiendo por la puerta de atrás.

### Hallazgo 2 · los términos **no** son independientes

El relleno transcapilar **depende de la reposición**: 15,73 mL sin intervención, 0,91 mL con una unidad de glóbulos.
Es coherente —se rellena desde el intersticio el déficit que no se ha repuesto—, y es un acoplamiento que la cuenta
expone. Quien lea las cinco piezas como cinco sumandos independientes se equivocará.

### Hallazgo 3 · una unidad deja el volumen **positivo**, y eso no es un error

300 mL dados contra 150 perdidos dejan el balance en **−150,91** (le sobra volumen). No es un defecto: se transfunde
por **contenido de oxígeno** y no sólo por volumen. Separar las dos cosas es para lo que la cuenta sirve. Por eso
`missing_ml` es un volumen y **no una gravedad**, y leerlo como gravedad exigiría una escala que este candidato no
tiene y no inventa.

### Hallazgo 4 · el déficit de llegada es cero **porque el caso no lo dice**

Los dos casos de GI no declaran `engine.trauma.arrival_deficit` — comprobado contra el banco real, no supuesto
(`test_b3`). Cero **no** significa «llegó bien»: significa no declarado, que es lo que `TD-176` ya había medido.
La diferencia se conserva en vez de taparse con un valor por omisión que nadie escribió.

## 5. La prohibición del mandato, cumplida

«No calibres el núcleo para reproducir el motor heredado.» Este candidato **no puede** calibrar nada: no escribe
ningún parámetro, no elige ningún número y no compara con el motor heredado en ningún punto. Del heredado sólo lee
el volumen intravascular del paciente (5000 mL), que es una propiedad del paciente y el mismo dato que la capa del
déficit de llegada ya leía.

## 6. Itinerario (punto 6 del mandato)

Etapa: `EXPERIMENTAL_CANDIDATE`. Lo que mueve a este candidato a la siguiente etapa es que la identidad **cierre en
las cinco piezas a la vez sobre pacientes reales** —una medición, no una negociación de magnitud—. Hoy cierra con
cuatro: el déficit de llegada vale cero en los dos casos porque ninguno lo declara, así que **ese término no está
ejercitado por ningún paciente del banco**. Su retiro es el retiro de la capa `phase6_mechanisms` entera.

## 7. Verificación

| verificación | resultado |
|---|---|
| `test_haemorrhage_consolidation.py` | **15 aprobadas**, 0 fallas (`python3.11`) |
| `map_problems()` | `[]` |
| identidad en los dos pacientes, 61 minutos cada uno | cierra en los 122 minutos |
| identidad con hemostasia, con glóbulos y con ambas | cierra |
| lo perdido nunca disminuye, en los cuatro cursos | `monotonic_problems() == []` |
| ningún adaptador registrado declara esta capa | comprobado por inspección del código de los 10 |

## 8. Lo que esto **no** hace

- no certifica nada técnicamente ni valida nada clínica o educativamente;
- no resuelve `ML_EQ_PER_ML_LOST` ni `ABX_EFFECT_DRAINED`, que siguen `PROVISIONAL`;
- no mueve ninguna de las tres piezas al núcleo común: eso espera a que sus magnitudes se resuelvan;
- no toca `clinical_core/`, el lector, `clinical_cases.py`, `validation/`, los baselines, las concesiones, las
  instantáneas ni ningún registro sellado;
- no amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`;
- no cambia lo que ve el residente, no toca `demo-estable` ni su despliegue, y el piloto sigue **pospuesto**.
