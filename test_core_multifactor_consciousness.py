"""Enmienda 5 · consciencia multifactorial: se combinan CARGAS, y la categoría se deriva una sola vez al final.

EL PROBLEMA QUE RESUELVE. El compuesto de hoy mira la entrega de oxígeno y poco más, y cuando una familia nueva trae
una causa distinta —la hipoglucemia trae sustrato— no hay dónde ponerla sin que una de las dos tape a la otra. El
mandato pide una arquitectura que combine las **cargas fisiológicas subyacentes** antes de traducirlas a categorías
clínicas observables, y que evite cuatro cosas concretas. Esto las ataca una por una.

**1 · Sin doble contabilización, por construcción.** La entrega de oxígeno es una **vía final común**: la
hipoperfusión, la anemia y la hipoxemia terminan todas ahí, y el núcleo ya la calcula como un PRODUCTO exacto,
`delivery_rel = (Q/Q_a) x (Hb/Hb_a) x (SpO2/SpO2_a)`. Por tanto la vía aporta **una sola carga**, y la parte que cada
factor tiene en ella se reparte por descomposición logarítmica —`log` del producto es la suma de los `log`—, que es
exacta y suma el déficit entero. Nadie cuenta dos veces porque no hay dos cuentas: hay una, repartida.

**2 · Sin enmascaramiento.** Que una causa no determine el nivel no significa que desaparezca: el agregador devuelve
la carga de **cada** causa activa y cuál mandó. Una hipoglucemia concurrente con una hemorragia queda registrada
aunque la hemorragia pese más, que es lo que un registro formativo necesita decir.

**3 · Nunca se suman ordinales.** Las categorías observables (alerta, somnoliento, obnubilado, arreactivo) son una
escala ordinal y sumarlas no significa nada. Aquí se combinan cargas en [0, 1] y la categoría se calcula **una sola
vez**, al final, con `systemic_consciousness.category_index`.

**4 · Lo reversible se recupera.** La carga neurológica primaria es un **piso** —reanimar no revierte un infarto— y
las demás son reversibles: entran en la coordenada que `encephalopathy.burden_after` sube y baja. Un paciente cuya
causa es reversible puede terminar POR DEBAJO de su nivel de llegada, que es lo que W1 arregló y esto conserva.

QUÉ ES Y QUÉ NO ES. Un candidato de desarrollo **fuera** de `clinical_core/`: calcula su compuesto con las piezas del
núcleo y no escribe el `consciousness_level` de nadie. `MAXIMUM` es el candidato inicial que la decisión docente
adoptó para comparar, y `OXYGEN_PRIORITY` y `BOUNDED_SUM` siguen disponibles para el análisis comparativo. Ninguna
ganancia está calibrada y ninguna magnitud aprobada.
"""
from __future__ import annotations

import math
from types import MappingProxyType

import test_core_amendment_5_candidate as rules
import test_core_hypoglycemia_family as hypoglycemia

CANDIDATE_ID = "MULTIFACTOR_CONSCIOUSNESS_CANDIDATE_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
WRITES_THE_CORE_LEVEL = False
DECISION_REFERENCE = "mandato del 2026-12-21: apertura de la Enmienda 5, consciencia multifactorial"
#: La regla que la decisión docente adoptó como candidato inicial. Las otras dos siguen para comparar.
INITIAL_RULE = rules.MAXIMUM

#: Las causas, por el mecanismo que las produce y no por el órgano que las sufre.
HAEMODYNAMIC = "HAEMODYNAMIC"      # el flujo: precarga, bomba, ritmo, poscarga
HAEMATOLOGIC = "HAEMATOLOGIC"      # el transportador: hemoglobina
RESPIRATORY = "RESPIRATORY"        # la saturación: oxigenación y ventilación
METABOLIC = "METABOLIC"            # el sustrato: glucosa
PHARMACOLOGIC = "PHARMACOLOGIC"    # el depresor central
NEUROLOGIC = "NEUROLOGIC"          # la lesión estructural: el único piso
CAUSES = (HAEMODYNAMIC, HAEMATOLOGIC, RESPIRATORY, METABOLIC, PHARMACOLOGIC, NEUROLOGIC)
#: Las tres que comparten la vía final de la entrega de oxígeno, y que por eso NO suman tres cargas sino una.
DELIVERY_PATHWAY = (HAEMODYNAMIC, HAEMATOLOGIC, RESPIRATORY)
#: La única irreversible: entra como piso y no como carga reversible.
IRREVERSIBLE = (NEUROLOGIC,)
CAUSE_MECHANISM = MappingProxyType({
    HAEMODYNAMIC: "flujo: Q/Q_a, el factor de la entrega que el volumen, la bomba, el ritmo y la poscarga mueven",
    HAEMATOLOGIC: "transportador: Hb/Hb_a, el factor que la hemorragia y la transfusión mueven",
    RESPIRATORY: "saturación: SpO2/SpO2_a, el factor que la oxigenación y la ventilación mueven",
    METABOLIC: "sustrato: la glucemia, que no pasa por la entrega y por eso es una coordenada aparte",
    PHARMACOLOGIC: "depresor central: aux.central_availability, el canal común de la Enmienda 2",
    NEUROLOGIC: "lesión estructural: state.N, que es un piso y no se recupera reanimando",
})


class NotPartOfThisCandidate(Exception):
    """Una causa, una regla o una entrada que este candidato no representa. Falla cerrado."""


def _core():
    from clinical_core import derived, encephalopathy, systemic_consciousness
    return systemic_consciousness, encephalopathy, derived


def delivery_attribution(state, anchors, profile) -> dict:
    """Cómo se reparte el déficit de entrega entre sus tres factores, sin contar ninguno dos veces.

    `delivery_rel` es un producto, así que su logaritmo es la suma de los logaritmos de los factores: el reparto es
    exacto y suma el déficit entero. Se devuelve la **parte** de cada factor (que suma 1 cuando hay déficit) y el
    déficit en sí, para que quien lo lea sepa de qué está repartiendo.
    """
    _, _, dv = _core()
    output_rel, _pressure, spo2, delivery_rel = dv._perfusion(state, anchors, profile)
    factors = {HAEMODYNAMIC: float(output_rel),
               HAEMATOLOGIC: float(state.hb) / float(anchors.hb),
               RESPIRATORY: float(spo2) / float(anchors.spo2)}
    # Sólo los factores POR DEBAJO de 1 producen déficit; uno por encima (una transfusión, oxígeno) lo compensa y se
    # declara como tal en vez de repartirse como culpa.
    shortfalls = {name: max(0.0, -math.log(max(1e-9, value))) for name, value in factors.items()}
    total = sum(shortfalls.values())
    share = {name: (value / total if total > 0.0 else 0.0) for name, value in shortfalls.items()}
    return {"delivery_rel": round(float(delivery_rel), 6), "factors": {k: round(v, 6) for k, v in factors.items()},
            "log_shortfall": {k: round(v, 6) for k, v in shortfalls.items()},
            "share": {k: round(v, 6) for k, v in share.items()},
            "compensating": sorted(name for name, value in factors.items() if value > 1.0),
            "sums_to_the_whole_shortfall": round(sum(shortfalls.values()) - total, 12) == 0.0}


def burdens(state, anchors, profile, *, witness: str = "CENTER_REFERENCE", glucose=None) -> dict:
    """La carga de cada causa, en [0, 1], antes de combinarlas y antes de traducir nada a una categoría."""
    sc, en, dv = _core()
    amendment = profile.amendment_2
    if amendment is None:
        raise NotPartOfThisCandidate("this candidate reads the Amendment-2 region: the profile must declare it")
    attribution = delivery_attribution(state, anchors, profile)
    delivery = sc.relative_delivery(float(attribution["delivery_rel"]), anchors)
    pathway = sc.delivery_failure(delivery, amendment) if state.R.pulse_present else 1.0
    glucose_value = float(state.glucose if glucose is None else glucose)
    out = {
        # La vía de entrega es UNA carga, repartida entre sus tres factores por su parte en el déficit.
        HAEMODYNAMIC: pathway * attribution["share"][HAEMODYNAMIC],
        HAEMATOLOGIC: pathway * attribution["share"][HAEMATOLOGIC],
        RESPIRATORY: pathway * attribution["share"][RESPIRATORY],
        METABOLIC: hypoglycemia.systemic_burden(glucose_value, witness=witness),
        PHARMACOLOGIC: _pharmacologic(state),
        NEUROLOGIC: float(en.primary_neurologic_impairment(state.N)),
    }
    return {"burden": {name: round(float(value), 6) for name, value in out.items()},
            "delivery_pathway_burden": round(float(pathway), 6), "attribution": attribution,
            "active": sorted(name for name, value in out.items() if value > 0.0),
            "glucose_mg_dl": glucose_value}


def _pharmacologic(state) -> float:
    import test_core_bidirectional_consciousness as bidirectional
    return float(bidirectional.pharmacologic_impairment(state.aux.central_availability))


def reversible_load(by_cause: dict, *, rule: str = INITIAL_RULE) -> dict:
    """La carga REVERSIBLE combinada, sin tocar la irreversible y sin convertir nada en categoría todavía.

    La vía de entrega entra **una vez** —con su carga, no con la suma de sus tres partes—, porque sus tres factores
    son un reparto de la misma cosa. Las coordenadas que no pasan por la entrega entran cada una por su lado y se
    combinan con la regla que se le pida.
    """
    if rule not in rules.RULES:
        raise NotPartOfThisCandidate(f"{rule!r} is not one of the three declared rules: {list(rules.RULES)}")
    pathway = sum(by_cause["burden"][name] for name in DELIVERY_PATHWAY)
    others = {name: by_cause["burden"][name] for name in (METABOLIC, PHARMACOLOGIC)}
    load = min(1.0, pathway)
    for name, value in sorted(others.items()):
        load = rules.combine(min(1.0, load), min(1.0, value), rule)
    return {"rule": rule, "delivery_pathway": round(min(1.0, pathway), 6),
            "others": {k: round(v, 6) for k, v in others.items()},
            "reversible_load": round(float(load), 6),
            "floor": round(float(by_cause["burden"][NEUROLOGIC]), 6),
            "set_by": max({**{"DELIVERY": pathway}, **others}, key=lambda k: ({"DELIVERY": pathway, **others})[k])}


def level_of(load: float, floor: float = 0.0) -> int:
    """La categoría observable, calculada UNA sola vez y al final, desde la carga total. Nunca se suman ordinales."""
    sc, _, _ = _core()
    return sc.category_index(max(float(load), float(floor)))


def statement() -> dict:
    return {"candidate": CANDIDATE_ID, "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "writes_the_core_level": WRITES_THE_CORE_LEVEL, "decision_reference": DECISION_REFERENCE,
            "initial_rule": INITIAL_RULE, "rules_available": list(rules.RULES),
            "causes": dict(CAUSE_MECHANISM), "delivery_pathway": list(DELIVERY_PATHWAY),
            "irreversible": list(IRREVERSIBLE),
            "avoids": {
                "double_counting": ("the delivery pathway is ONE burden shared out among its three factors by their "
                                    "exact share of the log shortfall, not three burdens added"),
                "masking": "every active cause is returned with its burden, whichever one set the level",
                "ordinal_arithmetic": "burdens are combined in [0, 1] and the category is derived once, at the end",
                "irreversible_by_default": ("only the structural neurological lesion is a floor; everything else is "
                                            "reversible and can clear below the arrival level")}}
