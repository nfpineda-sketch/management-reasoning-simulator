"""Candidato ejecutable: la concentración completa de lactato y su evolución, desde el mecanismo común.

Punto 1 del mandato del 2026-12-28. Implementa, no describe: el resolutor de abajo produce un `Anchors` candidato que
el **propio núcleo** integra, de modo que la evolución temporal sale de `lactate_after_minute` sin una sola línea de
física nueva y sin tocar `clinical_core/`.

LO QUE LA MEDICIÓN DIJO, Y CÓMO CAMBIÓ EL DISEÑO
------------------------------------------------
El plan inicial era derivar el exceso reversible de llegada del **déficit de oxígeno de la llegada**. Medido sobre los
diez casos migrados, ese déficit vale **0,0000 en ocho de diez** (sólo 0,15 en `acs_70f_left_main` y
`pulmonary_embolism_61m`), así que el mecanismo habría puesto el exceso en cero para casi todos: habría **empeorado**
lo que funciona. Se descartó por medición, antes de escribirlo.

Lo que la misma medición mostró es otra cosa, y es el defecto de verdad:

| caso | lactato | exceso declarado | lactato − exceso |
|---|---|---|---|
| `acs_70f_left_main` | 3,10 | 2,10 | **1,00** |
| `asthma_49m` | 2,60 | 1,60 | **1,00** |
| `asthma_24f` | 2,10 | 1,10 | **1,00** |
| `opioid_35m` | 2,60 | 1,60 | **1,00** |
| `opioid_67f` | 2,20 | 1,20 | **1,00** |
| `pulmonary_edema_58m` | 2,80 | 1,80 | **1,00** |
| `pulmonary_embolism_61m` | 4,80 | 3,80 | **1,00** |
| `pulmonary_embolism_33f` | 2,00 | 1,00 | **1,00** |
| **`gi_bleed_57m`** | 4,40 | **0,00** | **4,40** |
| **`gi_bleed_72f`** | 3,40 | **0,00** | **3,40** |

Ocho de diez familias ya usan **la misma basal común, 1,00 mmol/L**, declarada caso por caso. Los **dos de la
hemorragia digestiva son la excepción**: declaran que **nada** de su lactato es reversible, y por eso `TD-548` midió
que un paciente completamente reanimado conserva 4,40 durante cuatro horas. **El ajuste por familia estaba en GI**, no
fuera de ella. El candidato no añade una convención: **quita** la excepción.

EL MECANISMO
------------
Una sola cantidad común y ninguna por familia:

    exceso_de_llegada = max(0, lactato_de_llegada − basal_comun)

`basal_comun` es **provisional**, con tres testigos y su sensibilidad medida. No es verdad clínica y no se elige aquí.

LA TENSIÓN QUE EL CANDIDATO DESTAPA, y que no se resuelve por decreto
--------------------------------------------------------------------
Con `basal_comun = 1,00` —el valor que las otras ocho familias ya implican— la hemorragia digestiva recibe un exceso
de 3,40, y `TD-548` midió que un exceso ≥ 2,0 **baja solo, sin tratamiento**. Con un exceso dentro de la región que
`TD-548` midió como correcta para GI —`[0,4; 1,6]`, donde sube sin tratar y baja al transfundir— la basal tendría que
estar en **[2,80; 4,00]**, incompatible con el 1,00 de las otras ocho.

**Las dos restricciones no se pueden satisfacer con una sola basal común.** Eso no es un fallo del candidato: es el
hallazgo. Dice que el problema no está en la basal sino en que el lactato de llegada de GI (4,40) es incompatible con
su propia fisiología bajo el mecanismo común — o la cifra de llegada es alta, o la producción y el aclaramiento de esa
familia no son los comunes. Cuál de las dos es una **decisión de calibración**, agrupada y no tomada aquí.

LA FÓRMULA HEREDADA NO ES LA REFERENCIA
---------------------------------------
Nada de este módulo lee `family_engine`. La sala calcula el lactato como función **instantánea** de la circulación con
piso en la cifra de llegada (`TD-546`), así que no puede mostrar retraso, deuda ni desacople, y por tanto no sirve
como referencia de nada. Donde los dos motores difieran, se mide; no se calibra el núcleo para reproducirla.
"""
from __future__ import annotations

import dataclasses

from . import LAYER_VERSION, STATUS  # noqa: F401  (identidad de la capa, para los registros)

#: El interruptor. Apagado, `resolve` devuelve los anclajes **tal cual**.
SWITCH = "lactate_arrival_excess"

#: La basal común, provisional. `CONVENTION` es la que las otras ocho familias ya implican; las otras dos acotan la
#: región que `TD-548` midió como correcta para la hemorragia digestiva. **Ninguna elegida.**
WITNESSES = {"CONVENTION": 1.00, "GI_REGION_LOW": 2.80, "GI_REGION_HIGH": 4.00}
DEFAULT_WITNESS = "CONVENTION"

#: Qué es cada cosa, para que un registro no tenga que adivinarlo.
PROVENANCE = {
    "basal_comun": "PROVISIONAL_COMMON_CONSTANT_NOT_CHOSEN",
    "exceso_de_llegada": "DERIVED_FROM_THE_COMMON_CONSTANT_AND_THE_CASES_OWN_ARRIVAL_LACTATE",
    "evolucion": "THE_CERTIFIED_CORE_INTEGRATES_IT_UNCHANGED",
}

#: La fuente que se declara en los anclajes candidatos. El núcleo sólo acepta tres —`approved_family_default`,
#: `explicit_case` y `synthetic_probe`— y la honesta para un candidato experimental es la tercera: dice que el valor
#: es una sonda, no un valor aprobado de la familia ni una cifra que el caso haya escrito. Declararlo como cualquiera
#: de las otras dos sería mentirle al núcleo sobre su propia procedencia.
DECLARED_SOURCE = "synthetic_probe"
#: Quién produjo el valor, para que el registro no pierda el origen real detrás de la palabra `synthetic_probe`.
RESOLVER_ID = "phase6_mechanisms.lactate.resolve"

#: Las dos familias cuya declaración el candidato corrige, y por qué. No es una lista de excepciones: es el
#: **alcance medido** del defecto, y cualquier familia que declare un exceso consistente con la basal no se toca.
INCONSISTENT_TODAY = ("gi_bleed_57m", "gi_bleed_72f")


def common_baseline(witness: str = DEFAULT_WITNESS) -> float:
    """La basal común del testigo. Sin testigo válido, falla: no hay valor por omisión escondido."""
    if witness not in WITNESSES:
        raise ValueError(f"testigo desconocido: {witness!r}; los que hay son {sorted(WITNESSES)}")
    return WITNESSES[witness]


def arrival_excess(arrival_lactate: float, witness: str = DEFAULT_WITNESS) -> float:
    """El exceso reversible de llegada: lo que sobra por encima de la basal común, nunca negativo."""
    return max(0.0, float(arrival_lactate) - common_baseline(witness))


def declares_a_consistent_excess(anchors, witness: str = DEFAULT_WITNESS, tol: float = 1e-9) -> bool:
    """Si el caso ya declara un exceso coherente con la basal común, el candidato no tiene nada que corregir."""
    return abs(anchors.arrival_lactate_excess - arrival_excess(anchors.lactate, witness)) <= tol


def resolve(anchors, witness: str = DEFAULT_WITNESS, enabled: bool = False):
    """Los anclajes candidatos. **Apagado devuelve los mismos anclajes**, sin copia y sin cambio.

    Encendido, reemplaza `arrival_lactate_excess` por el que la basal común implica y **declara la fuente**, que es lo
    que el núcleo exige para un exceso no neutro. No toca ningún otro anclaje: la concentración, su evolución, la
    producción, el aclaramiento y la deuda los sigue integrando el núcleo certificado tal cual.
    """
    if not enabled:
        return anchors
    objetivo = arrival_excess(anchors.lactate, witness)
    if abs(anchors.arrival_lactate_excess - objetivo) <= 1e-9:
        return anchors
    declared = dict(anchors.declared)
    declared["arrival_lactate_excess"] = DECLARED_SOURCE
    from clinical_core.state import FrozenRecord
    return dataclasses.replace(anchors, arrival_lactate_excess=objetivo, declared=FrozenRecord(declared))


def concentration(state, anchors) -> float:
    """La concentración completa, que es lo que una persona ve: basal más exceso, las dos del núcleo."""
    from clinical_core import derived as dv
    return dv.lactate_baseline(anchors) + dv.lactate_excess(state)


def course(runner, minutes: int = 240, witness: str = DEFAULT_WITNESS, enabled: bool = False):
    """La serie de la concentración completa minuto a minuto, integrada por el núcleo con los anclajes candidatos.

    Devuelve los minutos, la concentración y el exceso, para que una comparación no tenga que volver a correr nada.
    """
    from clinical_core import integration as ig
    anchors = resolve(runner.anchors, witness, enabled)
    trajectory = ig.run(anchors, runner.contributors(), minutes, runner.profile)
    from clinical_core import derived as dv
    return {
        "resolver": RESOLVER_ID if enabled else None,
        "witness": witness if enabled else None,
        "enabled": enabled,
        "arrival_excess": anchors.arrival_lactate_excess,
        "baseline": dv.lactate_baseline(anchors),
        "minutes": tuple(s.minute for s in trajectory.states),
        "concentration": tuple(concentration(s, anchors) for s in trajectory.states),
        "excess": tuple(dv.lactate_excess(s) for s in trajectory.states),
    }
