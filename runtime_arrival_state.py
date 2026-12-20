"""D0: el estado fisiológico de llegada, descompuesto en las siete capas que la decisión docente pidió distinguir.

QUÉ ES. Una lectura, no una física. Toma las anclas que el núcleo ya construye para cada caso y las reparte en las
siete capas que D0 nombra, diciendo de cada campo si está DECLARADO, si está en su valor neutro, o si el núcleo lo
tiene y este caso lo deja sin declarar. Esa última categoría es la interesante: es lo que el simulador podría
representar y hoy no representa.

POR QUÉ IMPORTA LA SEPARACIÓN. Antes de este reparto, «el estado de llegada» era una lista plana de números y no se
podía decir qué parte de la presentación venía de la pérdida de sangre, qué parte de la deuda acumulada y qué parte
de las compensaciones ya en marcha. Sin esa separación, cualquier ajuste de un número es un ajuste a ciegas.

LO QUE NO HACE. No elige valores, no calibra, no toca `clinical_core/`, y ningún adaptador registrado la lee.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping

MODULE_VERSION = "D0-ARRIVAL-STATE-LAYERS-1"
DECISION_REFERENCE = "docs/COLA_DECISIONES_AI_ADVISOR.md FD-E4-23 (D0)"

#: Las siete capas, en el orden en que la decisión las nombró, y los campos de las anclas que pertenecen a cada una.
#: Los nombres son campos reales de ``clinical_core.state.Anchors``: si uno dejara de existir, esto falla al leerlo.
LAYERS: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    "1_basal_physiological_state": MappingProxyType({
        "means": "what this patient is like when nothing is wrong",
        "fields": ("intrinsic_sinus_rate", "intrinsic_respiratory_rate", "metabolic_demand_baseline",
                   "reference_preload_fraction")}),
    "2_blood_loss_and_volume_deficit": MappingProxyType({
        "means": "how much blood is gone and how much of the circulating volume is missing",
        "fields": ("hb", "preload_fraction")}),
    "3_oxygen_delivery_and_demand": MappingProxyType({
        "means": "what reaches the tissues against what they are asking for",
        "fields": ("arrival_delivery_ratio", "spo2", "fio2", "metabolic_demand_baseline")}),
    "4_accumulated_debt": MappingProxyType({
        "means": "what the tissues are already owed when the patient arrives",
        "fields": ("arrival_oxygen_debt",)}),
    "5_lactate_production_and_clearance": MappingProxyType({
        "means": "the lactate that is there and the part of it the arrival state explains",
        "fields": ("lactate", "arrival_lactate_excess", "arrival_bicarbonate", "arrival_paco2")}),
    "6_compensatory_mechanisms_already_active": MappingProxyType({
        "means": "what the patient is ALREADY doing about it at the moment of arrival",
        "fields": ("hr", "respiratory_rate", "crt_s", "pump_reserve", "arrival_respiratory_distress")}),
    "7_individual_patient_characteristics": MappingProxyType({
        "means": "what makes this patient respond differently from another with the same insult",
        "fields": ("chronotropic_reserve_bpm", "beta_blockade", "arrival_mechanics_efficiency")}),
})

#: El valor neutro de cada campo que tiene uno: declararlo igual al neutro no es declararlo.
NEUTRAL = MappingProxyType({"beta_blockade": 0.0, "pump_reserve": 1.0, "metabolic_demand_baseline": 1.0,
                            "arrival_delivery_ratio": 1.0, "arrival_oxygen_debt": 0.0,
                            "arrival_lactate_excess": 0.0, "arrival_respiratory_distress": 0.0,
                            "arrival_mechanics_efficiency": 1.0, "fio2": 0.21})


def _status(name: str, value: Any, declared: Mapping) -> str:
    if value is None:
        return "NOT_DECLARED_BY_THIS_CASE_AND_THE_CORE_HAS_THE_FIELD"
    if name in declared:
        return f"DECLARED ({declared[name]})"
    if name in NEUTRAL and value == NEUTRAL[name]:
        return "AT_ITS_NEUTRAL_VALUE"
    return "FROM_THE_AUTHORED_CASE"


def layered(anchors: Any) -> dict:
    """Las anclas repartidas en las siete capas, con el estado de cada campo."""
    declared = dict(getattr(anchors, "declared", {}) or {})
    out: dict = {"module_version": MODULE_VERSION, "case_id": getattr(anchors, "case_id", None), "layers": {}}
    for layer, row in LAYERS.items():
        campos = {}
        for name in row["fields"]:
            value = getattr(anchors, name)
            campos[name] = {"value": value, "status": _status(name, value, declared)}
        out["layers"][layer] = {"means": row["means"], "fields": campos}
    out["not_declared"] = sorted({name for layer in out["layers"].values() for name, item in layer["fields"].items()
                                  if item["status"].startswith("NOT_DECLARED")})
    out["declared"] = sorted({name for layer in out["layers"].values() for name, item in layer["fields"].items()
                              if item["status"].startswith("DECLARED")})
    return out


def what_the_core_could_represent_and_this_case_does_not(anchors: Any) -> dict:
    """Los campos que el núcleo tiene y este caso deja sin declarar, con lo que cada uno representaría.

    No es una lista de deseos: cada uno es un campo que existe, con su física detrás, y dejarlo sin declarar es una
    decisión tan real como declararlo. Lo que no se puede hacer es ajustar otro número para suplirlo.
    """
    significados = {
        "intrinsic_respiratory_rate": "the patient's BASAL ventilatory drive. Undeclared, the ventilatory term is "
                                      "whatever is left of the arrival rate after the lactate share is taken out",
        "arrival_bicarbonate": "the buffering that stands between the lactate and the ventilation",
        "arrival_paco2": "the arrival carbon dioxide: the other half of the acid-base picture",
        "preload_fraction": "the volume deficit as a fraction of the reference preload",
        "reference_preload_fraction": "what this patient's preload is when nothing is wrong",
    }
    faltan = layered(anchors)["not_declared"]
    return {name: significados.get(name, "a field of the core this case leaves unset") for name in faltan}
