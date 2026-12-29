"""El arribo autorizado de un caso del banco, leído con las MISMAS reglas que ya usan las familias migradas.

POR QUÉ EXISTE. Cada familia migrada tiene su propio módulo de referencia en el núcleo
(`gi_reference`, `acs_reference`, `opioid_reference`, …) que convierte el caso escrito del banco en las anclas de
arribo del núcleo común. Una familia que todavía no está migrada no tiene ese módulo, y escribirlo dentro de
`clinical_core/` sería editar el núcleo. Este módulo hace lo mismo **fuera** del núcleo y con las mismas reglas:

* los valores **autorizados** del caso se copian tal como están (no se derivan, no se ajustan, no se redondean);
* el único valor que no está escrito en el caso y hace falta es la **frecuencia sinusal intrínseca**, y se toma con
  la regla compartida que el núcleo ya publica (`gi_reference.RESTING_HR`, a lo sumo la FC observada), declarada como
  sonda sintética igual que en las familias migradas;
* todo lo demás queda en el valor por omisión del núcleo, que es el neutro.

QUÉ **REFUSA**, que es la parte que importa. Un arribo que la regla certificada no sabe anclar se **rechaza por
nombre** en vez de inventarse: un ritmo que no es sinusal no se ancla (es la misma negativa que
`opioid_reference.anchors` emite), y un caso al que le falte un valor autorizado que el mapeo lee tampoco. Un rechazo
es un resultado medido de la familia, no un error del arnés.
"""
from __future__ import annotations

from typing import Mapping, Sequence

from clinical_core import gi_reference as gr
from clinical_core import opioid_reference as orf
from clinical_core.acs_reference import LEVEL_OF
from clinical_core.derived import Anchors
from clinical_core.state import CASE_PARAMETERS, RhythmCode, RhythmState

#: Los valores autorizados que el mapeo lee de un caso, con la ruta que el núcleo ya publica para leerlos.
AUTHORED_ITEMS = ("sbp", "dbp", "hr", "rhythm", "spo2", "respiratory_rate", "crt_s", "mental_status",
                  "glucose_mg_dl", "lactate_mmol_l", "hb_g_dl", "potassium_mmol_l", "abg_paco2", "abg_hco3",
                  "abg_fio2_percent")
#: Los tres puntos de la frecuencia sinusal intrínseca, como el núcleo los declara para una familia sin baseline.
POINTS = ("lower", "midpoint", "upper")


class ArrivalNotAnchorable(ValueError):
    """El arribo autorizado de este caso no lo ancla la regla certificada, y dice por qué."""


def bank_case(family: str, case_id: str) -> dict:
    """El caso exactamente como el banco lo tiene."""
    import clinical_cases
    variants = clinical_cases.FAMILIES[str(family)]["variants"]
    try:
        return next(item for item in variants if item["id"] == case_id)
    except StopIteration as error:
        raise ArrivalNotAnchorable(f"{case_id!r} no es un caso de la familia {family!r}") from error


def truth_of_case(case: Mapping) -> dict:
    """Los valores autorizados de un caso **ya escrito**, por las rutas que el núcleo publica.

    Toma el caso como dato, de modo que sirve igual para uno del banco y para un borrador que todavía no está en él.
    Lo que el caso no dice vale ``None``: no se completa, no se hereda y no se infiere aquí.
    """
    out = {}
    for item, path in orf.TRUTH_PATHS.items():
        value = case
        try:
            for key in path:
                value = value[key]
        except (KeyError, TypeError):
            value = None
        out[item] = value
    return out


def truth(family: str, case_id: str) -> dict:
    """Los valores autorizados del caso del banco, por las rutas que el núcleo publica."""
    return truth_of_case(bank_case(family, case_id))


def refusals_of_truth(t: Mapping) -> list:
    """Por qué un arribo ya leído no se puede anclar, por nombre. Vacío significa que sí.

    *[2026-12-29, TD-597: delega en `runtime_shadow_families.arrival_refusals`, que es donde vive ahora el anclaje
    certificado. La regla no se duplica: ésta la llama, y el paquete de sólo desarrollo sigue sin ser alcanzable
    desde ningún camino del tiempo de ejecución, porque la dependencia va de aquí hacia la capa y nunca al revés.]*
    """
    import runtime_shadow_families as _layer
    return _layer.arrival_refusals(t, AUTHORED_ITEMS)


def refusals(family: str, case_id: str) -> list:
    """Por qué el arribo de un caso del banco no se puede anclar, por nombre. Vacío significa que sí."""
    return refusals_of_truth(truth(family, case_id))


def authored_paths_under(blocks: Sequence[str]) -> dict:
    """Las rutas de los valores autorizados que caen dentro de ``blocks``, leídas de la regla del núcleo.

    No es una lista escrita a mano: sale de `opioid_reference.TRUTH_PATHS` --por donde la regla certificada lee cada
    valor-- acotada a `AUTHORED_ITEMS`, que es lo que esta regla lee de verdad. `TRUTH_PATHS` es más ancha e incluye
    prosa (el informe de la radiografía, la presentación, los hallazgos del examen), y ésa no es un valor autorizado.
    Si el núcleo moviera una ruta, esto la sigue sola.
    """
    wanted = tuple(blocks or ())
    return {item: tuple(path) for item, path in orf.TRUTH_PATHS.items()
            if tuple(path) and path[0] in wanted and item in AUTHORED_ITEMS}


def intrinsic_rate(t: dict, point: str = "midpoint") -> float:
    """La regla compartida del núcleo: la frecuencia sinusal de reposo del adulto, a lo sumo la FC observada.

    *[2026-12-29, TD-597: delega en `runtime_shadow_families.intrinsic_sinus_rate`.]*
    """
    import runtime_shadow_families as _layer
    return _layer.intrinsic_sinus_rate(t, point)


def anchors_of_truth(case_id: str, t: Mapping, point: str = "midpoint", **changes) -> Anchors:
    """Las anclas de arribo de un arribo ya leído: los valores autorizados tal como están.

    Un arribo que la regla certificada no ancla levanta ``ArrivalNotAnchorable`` con el motivo escrito.

    *[2026-12-29, TD-597: la construcción ya no vive aquí. Delega en
    `runtime_shadow_families.anchors_from_truth`, que es **la única** construcción de anclas desde un caso del
    banco, para que la regla de desarrollo y la que usan los adaptadores no puedan separarse. Lo que esta capa
    conserva es lo suyo: las variantes, los testigos y el error con el nombre que el resto del paquete espera.]*
    """
    import runtime_shadow_families as _layer
    return _layer.anchors_from_truth(case_id, t, point, authored_items=AUTHORED_ITEMS, points=POINTS,
                                     on_refusal=ArrivalNotAnchorable, **changes)


def anchors(family: str, case_id: str, point: str = "midpoint", **changes) -> Anchors:
    """Las anclas de arribo de un caso del banco: los valores autorizados tal como están.

    Un arribo que la regla certificada no ancla levanta ``ArrivalNotAnchorable`` con el motivo escrito.
    """
    return anchors_of_truth(case_id, truth(family, case_id), point, **changes)
