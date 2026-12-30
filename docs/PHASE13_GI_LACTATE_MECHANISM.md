# Fase 13 · Qué mueve el lactato de la hemorragia digestiva, medido

**Estado:** diagnóstico. **No se tocó ninguna constante, no se eligió ninguna magnitud y no se declaró ninguna
severidad de llegada** —el núcleo lo impide, y esa guarda se comprueba—. Arnés `test_gi_lactate_mechanism.py`
(11 pruebas, sólo lectura).

## 1. La cifra

El mandato pide producción y aclaramiento simultáneos dependientes del estado, y prohíbe aceptar el lactato
congelado. Medido sobre el adaptador registrado y el perfil comprometido, con el escritor de hemorragia activo:

| | minuto 0 | minuto 60 |
|---|---|---|
| lactato | 4,400 | **4,445** mmol/L |
| hemoglobina | 6,70 | 6,67 g/dL |
| PAM | 65,3 | 53,9 mmHg |
| sangre perdida | 0 | 150 mL |

**El lactato no está congelado: sube 0,045 mmol/L en una hora.** El paciente sí se está deteriorando por otros
canales —la presión cae 11,4 mmHg y pierde 150 mL—, así que no es que no pase nada: es que el lactato casi no lo
nota.

## 2. Por qué: de doce cantidades auxiliares, **dos** se mueven

| cantidad del estado auxiliar | min 0 → min 60 |
|---|---|
| `lactate_excess_mmol_l` | 0 → **0,0455** |
| `sympathetic_drive` | 0 → **0,2188** |
| `oxygen_demand` | 1,0 → 1,0 |
| `collapse_burden`, `metabolic_acid_burden`, `mechanics_efficiency`, `respiratory_distress`, `central_availability`, `systemic_stress`, `vasodilatory_burden`, `systemic_encephalopathy_burden`, `vasoconstrictor_support` | **sin moverse** |

## 3. El hallazgo que cambia el diagnóstico

De las **siete** cantidades que la jornada del 2026-12-22 separó —demanda, entrega, extracción usada, reserva
disponible, agotamiento, déficit efectivo y carga reversible—, **sólo la demanda es un campo del estado auxiliar**.
`oxygen_delivery`, `oxygen_debt`, `extraction_used`, `extraction_reserve`, `effective_deficit` y `reversible_burden`
**no lo son**, y hay una prueba que lo fija.

Es decir: **el lactato de esta familia no sigue a la entrega de oxígeno, porque esa cadena no está en su estado.** Lo
que lo mueve es el déficit de gasto, por `lactate_per_output_deficit = 2,0`. Un paciente con la hemoglobina en
6,7 g/dL no produce deuda de oxígeno en este modelo, no porque la deuda valga cero, sino porque **no existe como
estado** para este perfil.

Esto corrige una lectura que parecía razonable: no es «el lactato está congelado» ni «falta declarar la severidad de
llegada». Es que el canal del oxígeno **no llega al estado** de esta familia, y ninguna entrada de llegada lo crea
—probado con tres sondas distintas—.

## 4. La guarda del núcleo, que es la razón por la que esto no se arregla con un número

```
CoreInvariantError: case parameter arrival_oxygen_debt = 0.5 is not the neutral value
and names no source (explicit_case, approved_family_default or synthetic_probe)
```

**El núcleo se niega** a aceptar una severidad de llegada que no nombre su procedencia. Es la disciplina del proyecto
funcionando: no se puede inventar cuánta deuda trae un paciente. Las tres fuentes que admite son el caso explícito, un
valor de familia aprobado o una **sonda sintética** —que es lo que este diagnóstico usa, porque es un experimento y no
una calibración—.

## 5. Las dos puertas, medidas y ninguna elegida

Con la fuente declarada, el lactato al minuto 60 responde así:

| sonda | lactato al minuto 60 | contra la base |
|---|---|---|
| ninguna (hoy) | 4,445 | — |
| deuda de llegada 0,5 | 4,456 | +0,011 |
| deuda de llegada 2,0 | 4,488 | +0,043 |
| deuda de llegada 4,0 | 4,530 | +0,085 |
| **demanda basal 1,3** | 4,664 | **+0,219** |
| **demanda basal 1,6** | 4,883 | **+0,438** |

**La demanda metabólica de llegada pesa varias veces más que la deuda**, a sondas comparables, y hay una prueba que lo
exige. Ninguna de las dos está elegida.

## 6. La decisión clínica, enunciada como debe estarlo

La pregunta útil para `D0` **no** es «cuánta deuda de oxígeno trae este paciente». Medido, es:

> **¿Cuál es la demanda metabólica de llegada de alguien que está sangrando?**

Y, por detrás, una pregunta de modelado que es anterior a cualquier número:

> **¿Debe la entrega de oxígeno ser parte del estado de esta familia?** Hoy no lo es, y por eso una hemoglobina de
> 6,7 g/dL no produce deuda. Si la respuesta es que sí, es una enmienda del núcleo —no un parámetro—.

## 7. Lo que sí está declarado y no está apagado

El aclaramiento existe y tiene margen: `lactate_clearance_tau_min` = 60,0, `lactate_per_output_deficit` = 2,0,
`lactate_floor` = 0,8 y `debt_clearance_tau_min` = 60,0, con el lactato de llegada (4,4) muy por encima del suelo. La
producción y el aclaramiento **son simultáneos**, como el mandato pide; lo que falta no es la cinética, es la entrada.

## 8. Qué no se tocó

Ninguna constante, ningún parámetro, `clinical_core/`, el lector, `clinical_cases.py`, `validation/`, los baselines,
las instantáneas, las concesiones, ningún registro sellado, ningún adaptador registrado, `demo-estable`. Ninguna
autoridad se amplió y **ninguna persona docente ha revisado una trayectoria de lactato**.
