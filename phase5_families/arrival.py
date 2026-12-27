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

    Misma regla y mismos mensajes que ``refusals``: ésta es la que decide, y aquélla la llama sobre el banco.
    """
    problems = []
    rhythm = str(t["rhythm"] or "")
    if not rhythm.lower().startswith("sinus"):
        problems.append(f"only a sinus arrival is anchored: the case declares rhythm {rhythm!r}")
    missing = [name for name in AUTHORED_ITEMS if t[name] is None]
    if missing:
        problems.append("the case does not state authored values the mapping reads: " + ", ".join(missing))
    if t["mental_status"] is not None and t["mental_status"] not in LEVEL_OF:
        problems.append(f"the consciousness scale of the core has no level {t['mental_status']!r}")
    return problems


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
    """La regla compartida del núcleo: la frecuencia sinusal de reposo del adulto, a lo sumo la FC observada."""
    low, mid, high = gr.RESTING_HR
    hr = float(t["hr"])
    return {"lower": float(low), "midpoint": min(float(mid), hr), "upper": min(float(high), hr)}[point]


def anchors_of_truth(case_id: str, t: Mapping, point: str = "midpoint", **changes) -> Anchors:
    """Las anclas de arribo de un arribo ya leído: los valores autorizados tal como están.

    Un arribo que la regla certificada no ancla levanta ``ArrivalNotAnchorable`` con el motivo escrito. Es la misma
    construcción que ``anchors``, con el arribo como dato en vez de como consulta al banco.
    """
    problems = refusals_of_truth(t)
    if problems:
        raise ArrivalNotAnchorable("; ".join(problems))
    intrinsic = changes.pop("intrinsic_sinus_rate", intrinsic_rate(t, point if point in POINTS else "midpoint"))
    # Sólo los parámetros de caso del núcleo se declaran: una entrada CANDIDATA (la carga vasodilatadora
    # de arribo, por ejemplo) no es un parámetro de caso y el núcleo la rechaza si se declara como tal.
    declared = {name: "synthetic_probe" for name in ("intrinsic_sinus_rate", *changes)
                if name in CASE_PARAMETERS}
    return Anchors(case_id=case_id, sbp=float(t["sbp"]), dbp=float(t["dbp"]), hr=float(t["hr"]),
                   spo2=float(t["spo2"]), respiratory_rate=float(t["respiratory_rate"]),
                   crt_s=float(t["crt_s"]), lactate=float(t["lactate_mmol_l"]), hb=float(t["hb_g_dl"]),
                   glucose=float(t["glucose_mg_dl"]), k=float(t["potassium_mmol_l"]),
                   fio2=float(t["abg_fio2_percent"]) / 100.0,
                   rhythm=RhythmState(RhythmCode.SINUS, float(t["hr"]), 1.0, True),
                   consciousness_level=LEVEL_OF[t["mental_status"]],
                   intrinsic_sinus_rate=intrinsic,
                   arrival_bicarbonate=float(t["abg_hco3"]), arrival_paco2=float(t["abg_paco2"]),
                   declared=declared, **changes)


def anchors(family: str, case_id: str, point: str = "midpoint", **changes) -> Anchors:
    """Las anclas de arribo de un caso del banco: los valores autorizados tal como están.

    Un arribo que la regla certificada no ancla levanta ``ArrivalNotAnchorable`` con el motivo escrito.
    """
    return anchors_of_truth(case_id, truth(family, case_id), point, **changes)
