"""Fase 14 · `D0`: la severidad fisiológica de llegada de los dos casos de hemorragia digestiva, caracterizada por paciente.

QUÉ RESUELVE, Y POR QUÉ ES UNA SOLA COSA. El apartado 6 del mandato del 2026-12-31 manda resolver `C-D0`, `C-D1`,
`C-D22`, `C-D24`, `TD-594`, `TD-603` y `TD-863` «mediante una caracterización individual de los pacientes», y el
apartado 12 fija el orden: «Resuelve primero la entrega de llegada y después la reserva de extracción». Dos líneas
independientes llegaron al mismo hueco: el déficit de entrega de llegada vale **exactamente 0** en el adaptador
registrado, y de ese cero cuelgan el ancla de la terna ácido-base que no reproduce, la dirección invertida del gas en
el horizonte del encuentro, el lactato que no se mueve y el control de la fuente invisible.

LA PROHIBICIÓN CENTRAL, Y DÓNDE MUERDE. «Los valores de llegada descritos por el caso no deben convertirse
automáticamente en valores fisiológicos basales.» No es una advertencia abstracta: el **propio núcleo** declara que
hace esa conversión cuando el caso no declara nada (`derived.case_parameter_provenance`), y `arrival_is_not_basal()`
la mide campo por campo. Con los nueve parámetros de caso sin declarar, el varón que llega con FC 124 **tiene** una
frecuencia sinusal basal de 124, y su lactato de llegada **es** su línea de base de aclaramiento.

QUÉ ES ESTA CAPA. **Sólo lectura**, prefijo `test_` a propósito para quedar fuera del censo de módulos raíz (370).
No escribe ninguna magnitud en ningún adaptador registrado, no toca `clinical_core/`, el lector, `clinical_cases.py`,
`validation/`, los baselines, las concesiones, las instantáneas ni ningún registro sellado, no abre ninguna enmienda,
no enciende ninguna bandera y no amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`). Toda la
fisiología sale de `clinical_core.integration.run` por la primitiva única, y la llegada se declara sobre la **copia de
desarrollo no registrada** que `runtime_shadow_families.with_acid_base` ya construye.

QUÉ REUTILIZA EN VEZ DE REHACER. La medición de la terna ácido-base ya está hecha
(`test_gi_acid_base_mechanism_analysis`, `docs/PHASE14_GI_ACID_BASE_RESOLUTION.md`): esta capa **importa sus
ayudantes** —`_plan`, `_shape`, `_gas`, `_deficit`, `GAS`, `HORIZONS`— y vuelve a correr sus ocho invariantes, sus
ocho trayectorias, sus tres horizontes y su sonda del ancla **con el mismo código**, cambiando sólo la llegada. El
puente de identidad (`identity_bridge()`) comprueba que, en la llegada **sin declarar**, esta capa reproduce sus
números publicados dígito a dígito: sin ese puente, «ahora se deteriora» no sería comparable con «antes mejoraba».

LO QUE ESTA CAPA NO ES. No es una calibración clínica, no es una validación, no es una revisión docente, no es un
parámetro aprobado y no es visible para ningún residente: es una **configuración provisional de desarrollo** con su
procedencia, su incertidumbre y su reversibilidad declaradas. **Nadie ha revisado nada de esto.**
"""
from __future__ import annotations

import dataclasses
import hashlib
import json

import test_gi_acid_base_mechanism_analysis as mech

RESOLUTION_ID = "GI_D0_ARRIVAL_SEVERITY_DEVELOPMENT_CHARACTERIZATION_V1"
STATUS = "PROVISIONAL_DEVELOPMENT_CONFIGURATION_NOT_CLINICALLY_VALIDATED"
FAMILY, HORIZON = mech.FAMILY, mech.HORIZON
#: Los tres horizontes que el apartado 14 obliga a comprobar; se leen de la capa anterior, no se redeclaran.
HORIZONS = mech.HORIZONS
CASES = ("gi_bleed_57m", "gi_bleed_72f")

#: Lo que una medición de esta capa **no** es, dentro del propio dato.
IS_NOT = mech.IS_NOT

#: La selección provisional, por paciente, en los términos del propio núcleo: un **nivel de la banda del propio
#: caso**, nunca un número nuevo. `arrival_severity.pair_values` la convierte en valores.
SELECTED_PAIR = {"gi_bleed_57m": ("upper", "lower"), "gi_bleed_72f": ("midpoint", "midpoint")}
#: El nivel de la banda del exceso de lactato de llegada, por paciente. Mismo contrato: un nivel, no un número.
SELECTED_LACTATE_LEVEL = {"gi_bleed_57m": "lower", "gi_bleed_72f": "lower"}
#: La frecuencia sinusal **basal** que se declara por paciente: el punto medio de la banda que el propio núcleo
#: explora por caso (60 / 80 / 100). No se ajusta para reproducir la FC de llegada: hacerlo sería presentar un ajuste
#: como una medición, que el apartado 7 prohíbe expresamente.
SELECTED_INTRINSIC_SINUS_RATE = {"gi_bleed_57m": 80.0, "gi_bleed_72f": 80.0}
#: La reserva de extracción: se **conserva** en su valor neutro. Ver `reserve_second()`, que mide por qué.
SELECTED_EXTRACTION_RESERVE = 1.0

#: Las quince cantidades que el apartado 6 manda separar, en su orden, con la capa de `runtime_arrival_state` a la que
#: pertenece cada una. `fifteen_quantities()` las publica con su valor, su unidad y su procedencia por paciente.
FIFTEEN = (
    "baseline_physiological_state", "observed_arrival_values", "intravascular_volume_deficit", "red_cell_mass",
    "arterial_oxygen_content", "cardiac_output", "oxygen_delivery", "oxygen_demand", "extraction_reserve",
    "accrued_oxygen_debt", "compensatory_capacity", "acid_burden", "reversible_lactate_fraction",
    "intrinsic_heart_rate", "observed_heart_rate_and_chronotropic_increment")

#: Las reservas de extracción que `reserve_second()` recorre para medir la identificabilidad. 1,0 es el valor vivo;
#: 2,5 es la que el propio `clinical_core.arrival_severity` usa para re-anclar y la que las otras familias traen.
RESERVES = (1.0, 1.25, 1.5, 2.0, 2.5)


def _mods():
    import runtime_shadow_families as fam
    from clinical_core import arrival_severity, derived, gi_reference, integration
    return fam, arrival_severity, derived, gi_reference, integration


def _pair():
    """El adaptador registrado y la copia de desarrollo con la vía ácido-base. La copia NUNCA se registra."""
    return mech._pair()


def declared_anchors(case: str, *, pair=None, debt=None, ratio=None, lactate=None, intrinsic=None,
                     declare: bool = True):
    """Las anclas del caso con la severidad de llegada declarada como sonda sintética.

    `declare=False` devuelve exactamente las que la capa anterior midió: es el extremo del puente de identidad.
    Cada campo que se declara entra en `declared` con la procedencia `synthetic_probe`, que es la que el núcleo exige
    para un parámetro de caso fuera de su valor neutro; **ningún adaptador registrado se modifica**.
    """
    _, arrival_severity, _, gi_reference, _ = _mods()
    _, adapter, point = _pair()
    base = adapter.anchors(case, point)
    if not declare and debt is None and ratio is None and lactate is None and intrinsic is None:
        return base
    fields = {}
    if declare:
        values = arrival_severity.pair_values(case, tuple(pair or SELECTED_PAIR[case]))
        fields["arrival_oxygen_debt"] = float(values["D0"]) if debt is None else float(debt)
        fields["arrival_delivery_ratio"] = float(values["delivery"]) if ratio is None else float(ratio)
        band = gi_reference.case_bands(case)["arrival_lactate_excess"]
        level = SELECTED_LACTATE_LEVEL[case] if lactate is None else lactate
        fields["arrival_lactate_excess"] = float(getattr(band, level)) if isinstance(level, str) else float(level)
        fields["intrinsic_sinus_rate"] = float(SELECTED_INTRINSIC_SINUS_RATE[case]) if intrinsic is None \
            else float(intrinsic)
    else:
        for name, value in (("arrival_oxygen_debt", debt), ("arrival_delivery_ratio", ratio),
                            ("arrival_lactate_excess", lactate), ("intrinsic_sinus_rate", intrinsic)):
            if value is not None:
                fields[name] = float(value)
    sources = dict(base.declared or {})
    for name in fields:
        sources[name] = "synthetic_probe"
    return dataclasses.replace(base, **fields, declared=sources)


def _course(case: str, *, minutes: int = HORIZON, built=(), reserve: float | None = None, **kwargs):
    """Una trayectoria bajo una llegada. Pasa por la **primitiva única** del núcleo, como todo el repositorio."""
    _, _, _, _, integration = _mods()
    _, adapter, point = _pair()
    anchors = declared_anchors(case, **kwargs)
    profile = adapter.profile(point)
    if reserve is not None:
        profile = dataclasses.replace(profile, oxygen_extraction_reserve=float(reserve))
    trajectory = integration.run(anchors, tuple(adapter.writers(case, point)) + tuple(built), minutes, profile)
    return trajectory, anchors, profile


def _deficits(trajectory, anchors, profile) -> list:
    return [mech._deficit(state, anchors, profile) for state in trajectory.states]


# -- 1. vigencia de los candidatos existentes, que es lo primero que el mandato manda comprobar --------------------

def candidates_currency() -> dict:
    """«Utiliza los candidatos existentes de GI como punto de partida, **comprueba su vigencia**.»

    Los candidatos existen y son los cinco pares de llegada de `clinical_core.arrival_severity`, con la regla ordinal
    que la decisión docente del 2026-10-29 congeló **antes de cualquier conteo**. Uno de ellos no reproduce: la deuda
    de llegada que la encuesta publicada nombra como reproductora de la FC escrita está **por encima del techo de
    alcanzabilidad** del perfil comprometido, porque se derivó contra otro punto del perfil.
    """
    fam, arrival_severity, _, gi_reference, _ = _mods()
    registered, _, point = _pair()
    profile = registered.profile(point)
    ceiling = profile.debt_per_delivery_deficit * 1.0 * profile.debt_clearance_tau_min
    import test_gi_arrival_severity_survey as survey
    published = dict(survey.REPRODUCING_DEBT)
    pairs = []
    for item in arrival_severity.case_pairs():
        if item["status"] != arrival_severity.ADMISSIBLE:
            continue
        a = arrival_severity.pair_values(CASES[0], tuple(item["57m"]))
        b = arrival_severity.pair_values(CASES[1], tuple(item["72f"]))
        pairs.append({"57m": list(item["57m"]), "72f": list(item["72f"]),
                      "arrival_delivery_deficit": {CASES[0]: a["x0"], CASES[1]: b["x0"]},
                      "both_patients_carry_a_delivery_deficit": a["x0"] > 0.0 and b["x0"] > 0.0,
                      "debt_inequality_is_strict": a["D0"] > b["D0"],
                      "delivery_inequality_is_strict": a["delivery"] < b["delivery"]})
    survivors = [row for row in pairs if row["both_patients_carry_a_delivery_deficit"]
                 and row["debt_inequality_is_strict"] and row["delivery_inequality_is_strict"]]
    return {"record_type": "GI_D0_CANDIDATES_CURRENCY", "resolution": RESOLUTION_ID,
            "read_from": "clinical_core.arrival_severity (P2I-2AI, faculty decision 2026-10-29) and "
                         "clinical_core.gi_reference.case_bands",
            "existing_pairs": [list(pair) for pair in arrival_severity.PAIRS],
            "ordering_rule": arrival_severity.ORDERING_RULE,
            "admissible_case_pairs": pairs,
            "admissible_count": len(pairs),
            "reachability_ceiling_of_the_debt": ceiling,
            "published_reproducing_debt": published,
            "published_debt_above_the_ceiling": {case: value > ceiling for case, value in published.items()},
            "the_published_reproducing_debt_still_reproduces": not any(
                value > ceiling for value in published.values()),
            "why_it_does_not": "survey.REPRODUCING_DEBT was measured against runtime_shadow_families "
                               "ADAPTERS['gi_bleed'].profile('upper'), not the committed point (TD-680): under the "
                               "committed profile the debt a sustained deficit can accrue is capped at "
                               "debt_per_delivery_deficit x demand x debt_clearance_tau_min = 60, and 120 is above it",
            "unique_survivor_of_the_two_criteria": survivors[0] if len(survivors) == 1 else None,
            "survivor_count": len(survivors),
            "selected_pair": {case: list(SELECTED_PAIR[case]) for case in CASES},
            "selection_is_the_unique_survivor": len(survivors) == 1 and survivors[0]["57m"] == list(
                SELECTED_PAIR[CASES[0]]) and survivors[0]["72f"] == list(SELECTED_PAIR[CASES[1]]),
            "is_not": IS_NOT}


# -- 2. la prohibición central, medida campo por campo -------------------------------------------------------------

def arrival_is_not_basal() -> dict:
    """«Los valores de llegada descritos por el caso no deben convertirse automáticamente en valores basales.»

    Medido contra el propio núcleo, que declara la conversión de sí mismo. Con los parámetros de caso sin declarar,
    `intrinsic_sinus_rate` **vale la FC de llegada** y el lactato de llegada **es** la línea de aclaramiento: dos
    observaciones de un paciente enfermo convertidas en su fisiología basal, por omisión y no por decisión.
    """
    _, _, derived, _, _ = _mods()
    _, adapter, point = _pair()
    rows = {}
    for case in CASES:
        before = derived.case_parameter_provenance(adapter.anchors(case, point), adapter.profile(point))
        after = derived.case_parameter_provenance(declared_anchors(case), adapter.profile(point))
        converted = {name: entry for name, entry in before.items()
                     if entry["source"] == "default_unmapped" and (
                         "read as intrinsic" in entry["note"] or "clearance baseline" in entry["note"])}
        rows[case] = {
            "authored_arrival_hr": adapter.anchors(case, point).hr,
            "authored_arrival_lactate": adapter.anchors(case, point).lactate,
            "undeclared": {name: {"value": entry["value"], "source": entry["source"], "note": entry["note"]}
                           for name, entry in before.items()},
            "undeclared_count": sum(1 for entry in before.values() if entry["source"] == "default_unmapped"),
            "arrival_values_read_as_basal": {name: entry["value"] for name, entry in converted.items()},
            "the_arrival_hr_is_read_as_the_basal_sinus_rate":
                before["intrinsic_sinus_rate"]["value"] == adapter.anchors(case, point).hr,
            "the_arrival_lactate_is_read_as_the_clearance_baseline":
                before["arrival_lactate_excess"]["value"] == 0.0,
            "declared_count": sum(1 for entry in after.values() if entry["source"] == "synthetic_probe"),
            "after_declaring_the_basal_rate": after["intrinsic_sinus_rate"]["value"],
            "no_case_parameter_is_calibrated": not any(entry["calibrated"] for entry in after.values()),
        }
    return {"record_type": "GI_D0_ARRIVAL_IS_NOT_BASAL", "cases": rows,
            "read_from": "clinical_core.derived.case_parameter_provenance, which states the conversion of itself",
            "finding": "the prohibition is not hypothetical: with the nine case parameters undeclared the core reads "
                       "the arrival HR as the basal sinus rate and the arrival lactate as the clearance baseline. A "
                       "57-year-old who arrives at 124 bpm BECAUSE he is bleeding is given a resting rate of 124.",
            "is_not": IS_NOT}


# -- 3. las quince cantidades separadas, por paciente ---------------------------------------------------------------

def fifteen_quantities() -> dict:
    """Las quince del apartado 6, separadas y con su procedencia, bajo la configuración seleccionada.

    La separación es el encargo, no un adorno: antes de ella «el estado de llegada» era una lista plana de números y
    no se podía decir qué parte de la presentación venía de la pérdida de sangre, qué parte de la deuda acumulada y
    qué parte de las compensaciones ya en marcha.
    """
    import runtime_arrival_state as layers
    _, _, derived, _, _ = _mods()
    rows = {}
    for case in CASES:
        trajectory, anchors, profile = _course(case, minutes=1)
        state = trajectory.states[0]
        reading = derived.derive(state, anchors, profile)
        gas = derived.respiration(state, anchors, profile)
        balance = derived.oxygen_balance(
            derived.effective_delivery(reading.delivery_rel, anchors), state.aux.oxygen_demand,
            profile.oxygen_extraction_reserve)
        composition = derived.heart_rate_decomposition(anchors, profile)
        rows[case] = {
            "baseline_physiological_state": {
                "intrinsic_sinus_rate_bpm": anchors.intrinsic_sinus_rate,
                "intrinsic_respiratory_rate_per_min": anchors.intrinsic_respiratory_rate,
                "metabolic_demand_baseline": anchors.metabolic_demand_baseline,
                "provenance": "DECLARED: each patient's own band position, never the arrival observation"},
            "observed_arrival_values": {
                "hr_bpm": anchors.hr, "respiratory_rate_per_min": anchors.respiratory_rate, "map_mm_hg": reading.map,
                "lactate_mmol_l": anchors.lactate, "crt_s": anchors.crt_s, "hb_g_dl": anchors.hb,
                "spo2_pct": anchors.spo2, "bicarbonate_mmol_l": anchors.arrival_bicarbonate,
                "paco2_mm_hg": anchors.arrival_paco2,
                "provenance": "THE BANK: what the case authors; never a basal value"},
            "intravascular_volume_deficit": {
                "circulating_volume_ml": derived.circulating_volume(state.blood, profile),
                "change_from_the_euvolemic_reference_ml": state.blood.volume_ml,
                "shed_ml": state.blood.shed_ml,
                "preload_fraction": anchors.preload_fraction,
                "reference_preload_fraction": anchors.reference_preload_fraction,
                "provenance": "clinical_core.state.BloodState (P2I-2T), derived from the shared blood terms; the "
                              "euvolemic reference is NOT declared by either case"},
            "red_cell_mass": {"shed_red_cells": state.blood.shed_red_cells,
                              "transfused_red_cells": state.blood.transfused_red_cells,
                              "red_cells": state.blood.red_cells,
                              "haemoglobin_g_dl": derived.blood_haemoglobin(state.blood, anchors, profile),
                              "provenance": "derived: red-cell content over circulating volume, a CONCENTRATION"},
            "arterial_oxygen_content": {"spo2_pct": reading.spo2,
                                        "haemoglobin_g_dl": derived.blood_haemoglobin(state.blood, anchors, profile),
                                        "fio2": state.fio2,
                                        "provenance": "derived: saturation x carrying capacity, dissolved O2 ignored"},
            "cardiac_output": {"output_rel": reading.output_rel,
                               "provenance": "derived from preload, tone and pump reserve"},
            "oxygen_delivery": {"delivery_rel": reading.delivery_rel, "delivery_index": balance.delivery,
                                "arrival_delivery_ratio": anchors.arrival_delivery_ratio,
                                "provenance": "DECLARED: the patient's own band level, read from the perfusion "
                                              "phenotype the case documents"},
            "oxygen_demand": {"demand_index": balance.demand, "supply_ratio": balance.supply_ratio,
                              "provenance": "derived: VO2 demand over normal resting consumption"},
            "extraction_reserve": {"reserve": profile.oxygen_extraction_reserve,
                                   "required_extraction": balance.required_extraction,
                                   "critical_delivery": balance.critical_delivery,
                                   "provenance": "CONSERVED at its neutral value; see reserve_second(), which "
                                                 "measures that it is not identifiable from this family"},
            "accrued_oxygen_debt": {"debt": state.D, "arrival_oxygen_debt": anchors.arrival_oxygen_debt,
                                    "provenance": "DECLARED: the band level of the selected admissible pair; it is "
                                                  "history, and neither case states a pre-arrival duration"},
            "compensatory_capacity": {"chronotropic_reserve_bpm": anchors.chronotropic_reserve_bpm,
                                      "pump_reserve": anchors.pump_reserve, "beta_blockade": anchors.beta_blockade,
                                      "oxygen_state": balance.state,
                                      "the_state_label_is_degenerate_at_reserve_1":
                                          profile.oxygen_extraction_reserve == 1.0
                                          and balance.critical_delivery == balance.demand,
                                      "provenance": "NOT DECLARED by either case; never assigned on age alone"},
            "acid_burden": {"acid_burden_meq_l": gas.acid_burden, "bicarbonate_mmol_l": gas.bicarbonate,
                            "ph": gas.ph, "paco2_mm_hg": gas.paco2,
                            "provenance": "derived from the bank's own arrival gas through the mandate's triple"},
            "reversible_lactate_fraction": {"arrival_lactate_excess_mmol_l": anchors.arrival_lactate_excess,
                                            "lactate_mmol_l": reading.lactate,
                                            "irreversible_baseline_mmol_l":
                                                anchors.lactate - anchors.arrival_lactate_excess,
                                            "provenance": "DECLARED: the band level; the baseline is NOT stated by "
                                                          "the case, which is why the band exists"},
            "intrinsic_heart_rate": {"intrinsic_sinus_rate_bpm": composition["intrinsic_sinus_rate"],
                                     "source": composition["source"],
                                     "provenance": "DECLARED as a provisional INFERRED candidate, never a "
                                                   "measurement; see chronotropic_decomposition()"},
            "observed_heart_rate_and_chronotropic_increment": {
                "authored_arrival_hr_bpm": composition["observed_arrival_hr"],
                "model_arrival_hr_bpm": composition["predicted_arrival_hr"],
                "increment_the_arrival_observation_implies_bpm": composition["arrival_sympathetic_bpm"],
                "increment_the_cores_gains_produce_bpm": composition["saturated_bpm"],
                "acute_component_bpm": composition["acute_bpm"], "debt_component_bpm": composition["debt_bpm"],
                "mismatch_bpm": composition["mismatch_bpm"],
                "provenance": "derived: the increment the core's own gains produce from this arrival severity"},
        }
    return {"record_type": "GI_D0_FIFTEEN_QUANTITIES", "quantities": list(FIFTEEN), "cases": rows,
            "layers": {name: dict(layer) for name, layer in layers.LAYERS.items()},
            "every_quantity_is_present": all(name in row for row in rows.values() for name in FIFTEEN),
            "finding": "basal and arrival-observed are two columns, not one: the patient's resting sinus rate and "
                       "the rate he arrived with are different quantities, and so are the lactate he is clearing "
                       "from and the lactate he arrived with.",
            "is_not": IS_NOT}


# -- 4. apartado 12, primer paso: la entrega de llegada ---------------------------------------------------------

#: El fenotipo de perfusión que cada caso documenta, tal como la decisión docente del 2026-10-29 lo citó. Es lo que
#: elige el nivel de la banda de cada paciente, y es lo **único** que lo elige: la FC de llegada no entra.
PERFUSION_PHENOTYPE = {
    "gi_bleed_57m": "BP 88/54, lactate 4.4, CRT 5 s, IVC 0.9 cm near-complete collapse, near-obliterated LV, HCO3 "
                    "17.3: the band's own words for its lower end, 'a severe ongoing deficit'",
    "gi_bleed_72f": "BP 98/62, lactate 3.4, CRT 4 s, IVC 1.1 cm > 50 %, hyperdynamic LV, HCO3 19.8: perfusion "
                    "impaired but not at the band's severe end, so the band's midpoint",
}


def delivery_first() -> dict:
    """El primer paso del apartado 12: la entrega de llegada, por paciente, antes de tocar la reserva.

    La selección **no es una elección entre iguales**: de los siete pares admisibles hay exactamente **uno** en el que
    los dos pacientes llevan un déficit de entrega y las dos desigualdades de la regla ordinal son estrictas. La regla
    ordinal la congeló la decisión docente antes de cualquier conteo y **no lee la FC**; el segundo criterio es que un
    paciente que se desangra tenga un déficit de entrega. Ninguno de los dos es «reproduce al heredado».
    """
    _, arrival_severity, _, gi_reference, _ = _mods()
    rows = {}
    for case in CASES:
        band = gi_reference.case_bands(case)["arrival_delivery_ratio"]
        values = arrival_severity.pair_values(case, SELECTED_PAIR[case])
        rows[case] = {
            "selected_pair": list(SELECTED_PAIR[case]),
            "arrival_delivery_ratio": values["delivery"],
            "band": {"lower": band.lower, "midpoint": band.midpoint, "upper": band.upper, "units": band.units,
                     "status": band.status, "rationale": band.rationale},
            "value_is_a_band_level": values["delivery"] in (band.lower, band.midpoint, band.upper),
            "arrival_delivery_deficit": values["x0"],
            "perfusion_phenotype": PERFUSION_PHENOTYPE[case],
            "chosen_by_the_arrival_hr": False,
        }
    return {"record_type": "GI_D0_DELIVERY_FIRST", "cases": rows,
            "order": "apartado 12: resolve the arrival delivery FIRST, the extraction reserve after",
            "no_new_number": all(row["value_is_a_band_level"] for row in rows.values()),
            "the_deficit_is_the_complement_of_the_ratio":
                "with the reserve at 1 the arrival deficit is max(0, demand - reserve x ratio) = 1 - ratio exactly, "
                "which is why resolving the ratio resolves the deficit and nothing else has to be invented",
            "is_not": IS_NOT}


def the_family_number_objection() -> dict:
    """La objeción que `C-D24` levanta contra situar un punto dentro de la banda, contestada por medición.

    La fila dice que la alternativa (a) —«situar el punto dentro de la banda publicada, **igual para la familia**»—
    «publicaría un número de familia como si fuera de paciente, que es exactamente lo que `TD-790` mide», y que sólo
    reconstruir la banda **por caso** (alternativa (b), que toca `clinical_core/gi_reference.py`) haría que la
    evidencia del caso llegue al paciente.

    La objeción es correcta y **no se aplica a esta selección**, porque esta selección no es (a): los dos pacientes
    reciben **posiciones distintas** de la misma banda publicada, leídas de su propio fenotipo de perfusión. Medido
    contra el número que `TD-790` publica.
    """
    rows = {}
    for label, pair in (("the midpoint in both patients", ("midpoint", "midpoint")), ("this selection", None)):
        entries = {}
        for case in CASES:
            chosen = SELECTED_PAIR[case] if pair is None else pair
            trajectory, anchors, profile = _course(case, minutes=HORIZON, pair=chosen)
            entries[case] = {"hb": anchors.hb, "arrival_delivery_ratio": anchors.arrival_delivery_ratio,
                             "arrival_debt": trajectory.states[0].D, "debt_at_60": trajectory.states[HORIZON].D,
                             "accrued_debt": trajectory.states[HORIZON].D - trajectory.states[0].D}
        rows[label] = {
            "cases": entries,
            "the_two_patients_get_the_same_delivery": len({entry["arrival_delivery_ratio"]
                                                           for entry in entries.values()}) == 1,
            "their_debt_at_60_is_identical": abs(entries[CASES[0]]["debt_at_60"]
                                                 - entries[CASES[1]]["debt_at_60"]) < 1e-9,
            "their_haemoglobin_differs": entries[CASES[0]]["hb"] != entries[CASES[1]]["hb"],
        }
    published = 13.486880445
    accrued = rows["the midpoint in both patients"]["cases"][CASES[0]]["accrued_debt"]
    return {"record_type": "GI_D0_FAMILY_NUMBER_OBJECTION", "rows": rows,
            "td_790_published_accrued_debt": published,
            "td_790_reproduces": abs(accrued - published) < 1e-6,
            "this_selection_is_not_alternative_a":
                not rows["this selection"]["the_two_patients_get_the_same_delivery"]
                and not rows["this selection"]["their_debt_at_60_is_identical"],
            "finding": "declaring the midpoint in BOTH patients leaves their oxygen debt identical at 60 minutes "
                       "despite different haemoglobins, which is TD-790's measured defect and reproduces its "
                       "published figure exactly. This selection gives them different positions of the same "
                       "published band, so their debts separate. It is neither C-D24's (a) --one family number-- nor "
                       "its (b) --rebuilding the band per case, which would edit clinical_core/gi_reference.py and "
                       "is out of this line's scope.",
            "what_it_does_not_answer": "whether the band itself should be built per case from each patient's own four "
                                       "observations. That is C-D24 alternative (b) and it stays open: this layer "
                                       "reads the published band and does not rebuild it.",
            "is_not": IS_NOT}


# -- 5. apartado 12, segundo paso: la reserva de extracción ------------------------------------------------------

def reserve_second() -> dict:
    """El segundo paso, y el hallazgo que justifica el orden: la reserva **no es identificable** en esta familia.

    «No impongas a GI una reserva tomada de otras familias si elimina artificialmente el déficit de entrega.» Las dos
    mitades se miden:

    1. Con `reserva x razón` constante, la serie **entera** de sesenta minutos del déficit es idéntica a 1e-16. No es
       que la reserva sea difícil de identificar desde la llegada: es que **no entra** en el déficit más que por ese
       producto, de modo que resolver la entrega de llegada primero no es una preferencia de orden sino lo único que
       se puede hacer.
    2. Con la reserva de las otras familias (2,5) y la razón de la banda **sin re-anclar**, el déficit vale
       **exactamente cero los sesenta minutos**: la prohibición, medida.
    """
    rows = {}
    for case in CASES:
        _, arrival_severity, _, _, _ = _mods()
        values = arrival_severity.pair_values(case, SELECTED_PAIR[case])
        base_ratio = float(values["delivery"])
        reference, entries = None, {}
        for reserve in RESERVES:
            ratio = base_ratio / reserve
            trajectory, anchors, profile = _course(case, ratio=ratio, reserve=reserve)
            series = _deficits(trajectory, anchors, profile)
            if reference is None:
                reference = series
            entries[f"reserve {reserve:g}"] = {
                "reserve": reserve, "re_anchored_ratio": ratio, "arrival_deficit": series[0],
                "final_deficit": series[-1],
                "max_difference_against_reserve_1": max(abs(a - b) for a, b in zip(reference, series))}
        trajectory, anchors, profile = _course(case, ratio=base_ratio, reserve=2.5)
        imposed = _deficits(trajectory, anchors, profile)
        rows[case] = {
            "band_ratio": base_ratio, "re_anchored": entries,
            "the_reserve_is_identifiable_from_the_deficit":
                any(entry["max_difference_against_reserve_1"] > 1e-9 for entry in entries.values()),
            "imposed_reserve_without_re_anchoring": {
                "reserve": 2.5, "ratio": base_ratio, "arrival_deficit": imposed[0],
                "max_deficit_over_the_encounter": max(imposed),
                "minutes_with_any_deficit": sum(1 for value in imposed if value > 0.0),
                "the_delivery_deficit_is_artificially_eliminated": max(imposed) == 0.0},
            "selected_reserve": SELECTED_EXTRACTION_RESERVE,
        }
    return {"record_type": "GI_D0_RESERVE_SECOND", "cases": rows, "reserves": list(RESERVES),
            "read_from": "clinical_core.derived.effective_oxygen_deficit: max(0, demand - reserve x delivery), and "
                         "effective_delivery: arrival_delivery_ratio x delivery_rel",
            "finding": "only the PRODUCT reserve x arrival_delivery_ratio reaches the deficit, exactly: with the "
                       "product held, the whole 60-minute series is identical to 1e-16. The reserve is therefore "
                       "redundant once the arrival delivery index is fixed, and imposing 2.5 on the band ratio "
                       "without re-anchoring zeroes the deficit for the whole encounter.",
            "what_would_identify_it": "not the deficit: only a reader of the oxygen state's own labels (required "
                                      "extraction, critical delivery, ADEQUATE / COMPENSATED / CRITICAL), which this "
                                      "family's observables do not read. Identifying it needs a clinical anchor for "
                                      "the critical delivery, which is a faculty decision and is not taken here.",
            "is_not": IS_NOT}


# -- 6. la deuda: tres reglas que no coinciden, declaradas --------------------------------------------------------

def debt_readings() -> dict:
    """La deuda de llegada, con las **tres** reglas que el repositorio tiene para derivarla y que no coinciden.

    Esta función no esconde el desacuerdo en un residual. La regla que el núcleo usa para la carga ácida (`B = A0/d0`,
    el estado estacionario del déficit de llegada) aplicada a la deuda da un valor; aplicada al lactato de llegada da
    otro; y el nivel de la banda da un tercero. La banda **dice de sí misma** que la llegada no tiene por qué estar en
    estado estacionario, y por eso el nivel de la banda es el que se selecciona: es el candidato existente, no exige
    ningún número nuevo, y es el único coherente con que el curso previo al arribo fuera peor que el arribo.
    """
    _, arrival_severity, _, gi_reference, _ = _mods()
    registered, _, point = _pair()
    profile = registered.profile(point)
    rows = {}
    for case in CASES:
        band = gi_reference.case_bands(case)["arrival_oxygen_debt"]
        values = arrival_severity.pair_values(case, SELECTED_PAIR[case])
        steady_with_deficit = profile.debt_per_delivery_deficit * values["x0"] * profile.debt_clearance_tau_min
        lactate_band = gi_reference.case_bands(case)["arrival_lactate_excess"]
        steady_with_lactate = {
            level: getattr(lactate_band, level) / (profile.debt_to_lactate_gain * profile.lactate_clearance_tau_min)
            for level in ("lower", "midpoint", "upper")}
        rows[case] = {
            "selected_debt": values["D0"],
            "selected_is_a_band_level": values["D0"] in (band.lower, band.midpoint, band.upper),
            "band": {"lower": band.lower, "midpoint": band.midpoint, "upper": band.upper, "units": band.units},
            "reachability_ceiling": profile.debt_per_delivery_deficit * 1.0 * profile.debt_clearance_tau_min,
            "steady_state_with_its_own_arrival_deficit": steady_with_deficit,
            "steady_state_with_its_own_arrival_lactate": steady_with_lactate,
            "the_three_rules_agree": False,
            "the_selected_debt_is_reachable_from_its_own_arrival_deficit":
                values["D0"] <= steady_with_deficit + 1e-9,
            "why_that_is_not_a_defect": "the band states of itself that 'arrival need not be in steady state', and a "
                                        "GI bleed that has been bleeding at home arrives having accrued its debt at "
                                        "a WORSE delivery than the one measured on arrival. Neither case states a "
                                        "pre-arrival duration, so the debt is the one quantity here that no "
                                        "measurement of the arrival can pin down.",
        }
    return {"record_type": "GI_D0_DEBT_READINGS", "cases": rows,
            "lactate_is_not_the_debt": "the mandate forbids determining the debt from the lactate alone, and it is "
                                       "not: the selected debt is a band level chosen with the delivery, and the "
                                       "lactate-derived reading is published here only to show the disagreement",
            "open_to_faculty": "whether to add a reachability limit to the band is named as a faculty decision by "
                               "the band's own rationale, and it is not taken here",
            "is_not": IS_NOT}


def lactate_excess_levels() -> dict:
    """El nivel del exceso de lactato de llegada, con **los tres** medidos y el fundamento de la selección dicho entero.

    Es la coordenada peor fundamentada de la caracterización y eso va escrito, no insinuado. La banda es «el lactato de
    llegada menos una línea de aclaramiento de no-choque de 0,8 a 2,0 mmol/L, que el caso no declara», de modo que el
    nivel `lower` del exceso corresponde al extremo **superior** de esa línea: es la atribución **más conservadora** al
    mecanismo que se está estudiando, la que menos afirma. Ése es el fundamento independiente.

    Y hay una segunda razón que **no se oculta**: `lower` es también el único nivel con el que el lactato del varón no
    tratado termina por encima del de llegada dentro del encuentro. Decirlo es obligatorio: elegir un parámetro
    «exclusivamente porque mejora una métrica» está prohibido, y la forma de no hacerlo es publicar las dos razones y
    el nivel de incertidumbre, no quedarse con la que suena mejor.
    """
    _, _, derived, gi_reference, _ = _mods()
    rows = {}
    for case in CASES:
        band = gi_reference.case_bands(case)["arrival_lactate_excess"]
        entries = {}
        for level in ("lower", "midpoint", "upper"):
            trajectory, anchors, profile = _course(case, minutes=HORIZON, lactate=level)
            series = [derived.derive(state, anchors, profile).lactate for state in trajectory.states]
            entries[level] = {
                "arrival_lactate_excess": getattr(band, level),
                "implied_clearance_baseline": anchors.lactate - getattr(band, level),
                "lactate": [series[0], series[-1]], "shape": mech._shape(series),
                "ends_above_its_arrival_value": series[-1] > series[0] + 1e-9,
                "minute_it_crosses_its_arrival_value": next(
                    (i for i, value in enumerate(series) if value > series[0] + 1e-9), None)}
        rows[case] = {
            "band": {"lower": band.lower, "midpoint": band.midpoint, "upper": band.upper, "units": band.units,
                     "status": band.status, "rationale": band.rationale},
            "levels": entries, "selected": SELECTED_LACTATE_LEVEL[case],
            "levels_that_end_above_arrival": [level for level, entry in entries.items()
                                              if entry["ends_above_its_arrival_value"]],
        }
    return {"record_type": "GI_D0_LACTATE_EXCESS_LEVELS", "cases": rows,
            "independent_ground": "the lower level of the excess is the upper end of the clearance baseline the band "
                                  "declares, so it is the most conservative attribution to the mechanism under study: "
                                  "it claims the least about how much of the arrival lactate is shock",
            "the_other_reason_said_openly": "lower is also the only level at which the untreated 57-year-old's "
                                           "lactate ends above its arrival value inside the encounter. That alone "
                                           "would not be a ground --choosing a parameter because it improves a "
                                           "metric is forbidden-- and it is published instead of hidden",
            "how_weak_it_is": "this is the weakest-grounded coordinate of the characterization. A basal lactate at "
                              "exactly the upper limit of normal in BOTH patients is itself an assumption, and for a "
                              "man with MAP 65 and a refill of 5 s it probably understates how much of his 4.4 is "
                              "shock. No level of the 72-year-old's band ends above her arrival value within 60 "
                              "minutes, so the selection does not rescue her: TD-2303 states that and stays open.",
            "is_not": IS_NOT}


# -- 7. la frecuencia: intrínseca, observada e incremento -----------------------------------------------------------

def chronotropic_decomposition() -> dict:
    """Las tres cantidades de frecuencia del apartado 7, separadas, y la que resulta ser la que ata.

    «Una sola observación de frecuencia no identifica todas estas características.» Medido: bajo la severidad de
    llegada seleccionada, el **incremento** que las ganancias del núcleo producen es de unos 12 /min, de modo que
    ninguna frecuencia basal plausible llega a los 124 escritos. Reproducirlos exige o una deuda por encima del techo
    de alcanzabilidad o una frecuencia basal por encima de la banda. Las dos cuestan algo, y **ninguna se toma aquí**:
    la regla congelada dice que la FC de llegada no elige la severidad.
    """
    _, _, derived, _, _ = _mods()
    _, adapter, point = _pair()
    rows = {}
    for case in CASES:
        authored = adapter.anchors(case, point).hr
        readings = {}
        for label, intrinsic in (("undeclared (the arrival HR read as basal)", None), ("60", 60.0), ("80", 80.0),
                                 ("100", 100.0)):
            trajectory, anchors, profile = _course(case, minutes=1, intrinsic=intrinsic)
            if intrinsic is None:
                trajectory, anchors, profile = _course(
                    case, minutes=1, intrinsic=adapter.anchors(case, point).hr)
                anchors = dataclasses.replace(anchors, intrinsic_sinus_rate=None,
                                              declared={k: v for k, v in dict(anchors.declared).items()
                                                        if k != "intrinsic_sinus_rate"})
                from clinical_core import integration as ig
                trajectory = ig.run(anchors, tuple(adapter.writers(case, point)), 1, profile)
            composition = derived.heart_rate_decomposition(anchors, profile)
            readings[label] = {
                "intrinsic_bpm": composition["intrinsic_sinus_rate"], "source": composition["source"],
                "increment_the_arrival_observation_implies_bpm": composition["arrival_sympathetic_bpm"],
                "chronotropic_increment_bpm": composition["saturated_bpm"],
                "acute_component_bpm": composition["acute_bpm"], "debt_component_bpm": composition["debt_bpm"],
                "model_arrival_hr_bpm": composition["predicted_arrival_hr"],
                "mismatch_bpm": composition["mismatch_bpm"],
                "within_the_repositorys_five_bpm_rule": abs(composition["mismatch_bpm"]) <= 5.0}
        selected = readings[f"{SELECTED_INTRINSIC_SINUS_RATE[case]:g}"]
        rows[case] = {
            "authored_arrival_hr_bpm": authored, "readings": readings,
            "selected_intrinsic_sinus_rate_bpm": SELECTED_INTRINSIC_SINUS_RATE[case],
            "selected_mismatch_bpm": selected["mismatch_bpm"],
            "any_explored_intrinsic_reproduces_the_authored_hr": any(
                entry["within_the_repositorys_five_bpm_rule"] for label, entry in readings.items()
                if not label.startswith("undeclared")),
            "the_undeclared_reading_is_closer_only_by_smuggling_the_tachycardia_into_the_basal_rate":
                abs(readings["undeclared (the arrival HR read as basal)"]["mismatch_bpm"]) < abs(
                    selected["mismatch_bpm"]),
            "the_binding_quantity_is_the_increment": selected["chronotropic_increment_bpm"],
            "increment_needed_from_the_selected_basal_rate":
                authored - SELECTED_INTRINSIC_SINUS_RATE[case],
        }
    return {"record_type": "GI_D0_CHRONOTROPIC_DECOMPOSITION", "cases": rows,
            "what_is_not_done": "no intrinsic rate is fitted to reproduce the authored arrival HR. Apartado 7 forbids "
                                "presenting a rate inferred by fit as an independent measurement, forbids lowering "
                                "the sympathetic drive artificially, forbids fictitious beta blockade and forbids "
                                "assigning a reduced reserve on age alone. None of the four is used here.",
            "finding": "the arrival HR cannot adjudicate the arrival severity, and the frozen faculty rule already "
                       "said so. Under the selected severity the core's chronotropic increment is about 12 bpm, so "
                       "reproducing 124 bpm from a plausible resting rate is beyond what the certified gains give. "
                       "This is C-D1's open row, and resolving D0 does not close it.",
            "is_not": IS_NOT}


def intrinsic_respiratory_rate_choice() -> dict:
    """La cuarta cantidad que la línea anterior midió y dejó **abierta**: la frecuencia respiratoria intrínseca.

    Las dos lecturas están medidas y conservadas. Se selecciona la **posición de banda** —el punto medio de la banda
    12 / 16 / 20 que la regla del candidato explora *por paciente*— y no el valor inferido por caso, por una razón que
    el propio mandato da: el único fundamento del valor inferido es que reproduce exactamente la llegada escrita, y
    «no elijas un parámetro exclusivamente porque reproduce al heredado». Que la posición sea la misma en los dos
    pacientes no es imponer una constante de familia: es que **ningún dato de ninguno de los dos casos distingue sus
    frecuencias respiratorias basales**, y la única forma de distinguirlas sería inferirlas de la llegada, que es la
    conversión prohibida.
    """
    row = mech.inferred_intrinsic_rr()
    decomposition = mech.arrival_respiratory_decomposition()
    cases = {}
    for case in CASES:
        entry = decomposition["cases"][case]
        inferred = row["cases"][case]
        cases[case] = {
            "authored_arrival_rr": entry["observed_rr"],
            "candidate_family_constant": entry["intrinsic_rr"],
            "inferred_per_case": inferred["inferred_intrinsic_rr"],
            "mismatch_with_the_family_constant": entry["mismatch"],
            "acid_fraction_of_the_arrival_tachypnoea": entry["acid_share_of_the_observed_rr"],
            "selected": entry["intrinsic_rr"],
            "selected_is_the_band_midpoint": entry["intrinsic_rr"] == 16.0,
            "the_inferred_value_is_a_fit": True,
        }
    return {"record_type": "GI_D0_INTRINSIC_RESPIRATORY_RATE_CHOICE", "cases": cases,
            "band": "the candidate rule's own 12 / 16 / 20, explored PER PATIENT (clinical_core.acid_base."
                    "CANDIDATE_RULE)",
            "reused_from": "test_gi_acid_base_mechanism_analysis.inferred_intrinsic_rr and "
                           "arrival_respiratory_decomposition: not recomputed",
            "unchanged_by_d0": "the arrival acid burden is read from the bank's own gas, which the arrival severity "
                               "does not touch, so both readings are exactly what the previous line measured",
            "why_not_the_inferred_value": "its only ground is that it reproduces the authored arrival exactly, by "
                                          "construction, and adopting it would silence a mismatch the core reports on "
                                          "purpose. The mismatch it leaves is +0.37 and -0.87 /min, below the "
                                          "observer variability of a counted respiratory rate.",
            "uncertainty": "neither case states a basal respiratory rate, and a single arrival observation does not "
                           "separate the intrinsic rate from the drive: any pair that sums to the observed rate "
                           "reproduces the arrival.",
            "is_not": IS_NOT}


# -- 8. el criterio de éxito: ¿se deteriora ahora el que no recibe nada? -------------------------------------------

def acid_base_direction() -> dict:
    """El criterio de éxito del encargo, medido: «si una hemorragia digestiva no tratada ahora se deteriora».

    Se mide **en los tres horizontes** que el apartado 14 obliga a comprobar, contra la misma llegada sin declarar que
    la línea anterior publicó. El déficit de equilibrio (`A0 / (tau k)`) es el umbral que la carga tiene que cruzar
    para producir más de lo que aclara: con la llegada sin declarar el déficit arranca en cero y no lo cruza dentro
    del encuentro; con la llegada declarada arranca **por encima** en el varón y lo cruza en la mujer.
    """
    rows = {}
    for case in CASES:
        for declare in (False, True):
            for minutes in HORIZONS:
                trajectory, anchors, profile = _course(case, minutes=minutes, declare=declare)
                gas = mech._gas(trajectory, anchors, profile)
                burden = [entry["acid_burden"] for entry in gas]
                deficits = _deficits(trajectory, anchors, profile)
                break_even = burden[0] / profile.acid_clearance_tau_min / profile.deficit_to_acid_gain
                label = "declared" if declare else "undeclared"
                rows[f"{case} · {label} · {minutes}"] = {
                    "case": case, "arrival": label, "minutes": minutes,
                    "arrival_deficit": deficits[0], "final_deficit": deficits[-1],
                    "break_even_deficit": break_even,
                    "burden": [burden[0], burden[-1]], "burden_shape": mech._shape(burden),
                    "bicarbonate": [gas[0]["bicarbonate"], gas[-1]["bicarbonate"]],
                    "ph": [gas[0]["ph"], gas[-1]["ph"]],
                    "respiratory_rate": [gas[0]["respiratory_rate"], gas[-1]["respiratory_rate"]],
                    "minutes_the_burden_rises": sum(1 for a, b in zip(burden, burden[1:]) if b - a > 1e-12),
                    "minute_the_deficit_crosses_break_even": next(
                        (i for i, value in enumerate(deficits) if value >= break_even), None),
                    "untreated_bleed_improves_its_acid_base":
                        gas[-1]["bicarbonate"] > gas[0]["bicarbonate"] + 1e-12,
                }
    improves = {key: row["untreated_bleed_improves_its_acid_base"] for key, row in rows.items()}
    return {"record_type": "GI_D0_ACID_BASE_DIRECTION", "rows": rows, "horizons": list(HORIZONS),
            "encounter_horizon": HORIZON,
            "improves_undeclared": {k: v for k, v in improves.items() if "undeclared" in k},
            "improves_declared": {k: v for k, v in improves.items() if " declared " in f" {k} "},
            "no_declared_reading_improves": not any(v for k, v in improves.items() if "· declared ·" in k),
            "finding": "with the arrival severity declared, an untreated GI bleed deteriorates at 60, 120 and 240 "
                       "minutes in BOTH patients: the bicarbonate falls, the acid burden rises and the respiratory "
                       "rate rises. The previous line's inversion at 60 and 120 minutes was the arrival, exactly as "
                       "it concluded.",
            "is_not": IS_NOT}


# -- 9. el puente de identidad y las mediciones de la línea anterior, vueltas a correr ------------------------------

def identity_bridge() -> dict:
    """Que esta capa mide **lo mismo** que la anterior: en la llegada sin declarar, dígito a dígito.

    Sin este puente, «ahora se deteriora» no sería comparable con «antes mejoraba»: podrían ser dos mediciones
    distintas de dos cosas distintas. Se comprueba contra la salida de la propia capa anterior, no contra una copia de
    sus números.
    """
    published = mech.horizon_sensitivity()["rows"]
    mine = acid_base_direction()["rows"]
    rows, exact = {}, True
    for case in CASES:
        for minutes in HORIZONS:
            theirs = published[f"{case} · {minutes}"]
            ours = mine[f"{case} · undeclared · {minutes}"]
            same = (theirs["burden"] == ours["burden"]
                    and theirs["bicarbonate"] == ours["bicarbonate"]
                    and theirs["ph"] == ours["ph"]
                    and theirs["burden_shape"] == ours["burden_shape"]
                    and theirs["minute_the_deficit_crosses_break_even"]
                    == ours["minute_the_deficit_crosses_break_even"]
                    and theirs["untreated_bleed_improves_its_acid_base"]
                    == ours["untreated_bleed_improves_its_acid_base"])
            exact = exact and same
            rows[f"{case} · {minutes}"] = {
                "published": {"burden": theirs["burden"], "bicarbonate": theirs["bicarbonate"],
                              "improves": theirs["untreated_bleed_improves_its_acid_base"]},
                "this_layer_undeclared": {"burden": ours["burden"], "bicarbonate": ours["bicarbonate"],
                                          "improves": ours["untreated_bleed_improves_its_acid_base"]},
                "identical": same}
    return {"record_type": "GI_D0_IDENTITY_BRIDGE", "rows": rows, "identical_everywhere": exact,
            "read_from": "test_gi_acid_base_mechanism_analysis.horizon_sensitivity(), called, not copied",
            "is_not": IS_NOT}


def previous_line_reruns(minutes: int = HORIZON) -> dict:
    """Las ocho invariantes y las ocho trayectorias de la línea anterior, con **su** código y la llegada declarada.

    El encargo lo dejó preparado a propósito: «con `D0` resuelta vuelven a correr sin cambiar una línea». Se reutilizan
    sus ayudantes (`_plan`, `_gas`, `_deficit`, `_shape`) y sus cuatro regímenes; lo único que cambia es la llegada.
    """
    _, adapter, point = _pair()
    regimes, violations = {}, []
    for case in CASES:
        for regime in mech.REGIMES:
            mirrored, state = mech._plan(regime, case)
            built, gaps = adapter.interventions(mirrored, state)
            trajectory, anchors, profile = _course(case, minutes=minutes, built=built)
            gas = mech._gas(trajectory, anchors, profile)
            burden = [entry["acid_burden"] for entry in gas]
            deficits = _deficits(trajectory, anchors, profile)
            break_even = burden[0] / profile.acid_clearance_tau_min / profile.deficit_to_acid_gain
            regimes[f"{case} · {regime}"] = {
                "case": case, "regime": regime, "gaps": list(gaps),
                "shape": {name: mech._shape([entry[name] for entry in gas]) for name in mech.GAS},
                "arrival": {name: gas[0][name] for name in mech.GAS},
                "final": {name: gas[-1][name] for name in mech.GAS},
                "deficit_arrival": deficits[0], "deficit_final": deficits[-1],
                "break_even_deficit": break_even,
                "minutes_the_burden_rises": sum(1 for a, b in zip(burden, burden[1:]) if b - a > 1e-12),
            }
            # Las ocho invariantes de coherencia de la capa anterior, sobre esta trayectoria.
            for index, entry in enumerate(gas):
                expected = anchors.arrival_bicarbonate - (entry["acid_burden"] - gas[0]["acid_burden"])
                if abs(entry["bicarbonate"] - expected) > 1e-9:
                    violations.append({"invariant": 1, "key": f"{case} · {regime}", "minute": index})
                if abs(entry["drive"] - profile.acid_to_drive_gain * entry["acid_burden"]) > 1e-9:
                    violations.append({"invariant": 2, "key": f"{case} · {regime}", "minute": index})
                if entry["respiratory_rate"] < anchors.intrinsic_respiratory_rate - 1e-9:
                    violations.append({"invariant": 3, "key": f"{case} · {regime}", "minute": index})
                if entry["bicarbonate"] <= 0.0:
                    violations.append({"invariant": 8, "key": f"{case} · {regime}", "minute": index})
            for a, b in zip(gas, gas[1:]):
                if (b["acid_burden"] - a["acid_burden"]) * (b["drive"] - a["drive"]) < -1e-18:
                    violations.append({"invariant": 4, "key": f"{case} · {regime}"})
                if (b["drive"] - a["drive"]) * (b["respiratory_rate"] - a["respiratory_rate"]) < -1e-18:
                    violations.append({"invariant": 5, "key": f"{case} · {regime}"})
                if (b["acid_burden"] - a["acid_burden"]) * (b["bicarbonate"] - a["bicarbonate"]) > 1e-18:
                    violations.append({"invariant": 6, "key": f"{case} · {regime}"})
    return {"record_type": "GI_D0_PREVIOUS_LINE_RERUNS", "regimes": regimes, "minutes": minutes,
            "invariant_violations": violations, "violation_count": len(violations),
            "minutes_measured": len(CASES) * len(mech.REGIMES) * (minutes + 1),
            "no_order_type_is_invented": all(row["gaps"] == [] for row in regimes.values()),
            "reused": "test_gi_acid_base_mechanism_analysis._plan, ._gas, ._deficit, ._shape, .REGIMES, .GAS",
            "is_not": IS_NOT}


# -- 10. las dos deudas abiertas: ¿se mueven solas? -----------------------------------------------------------------

def open_debts(minutes: int = HORIZON) -> dict:
    """`TD-2153` (el lactato plano) y `TD-2154` (el control de la fuente invisible), medidos con `D0` resuelta.

    El encargo pide exactamente esto: «comprueba si se mueven solos al resolverse `D0`, o si siguen abiertos». La
    respuesta es **una de cada**, y la mitad que no se mueve tiene una causa estructural nombrada.
    """
    import runtime_shadow as rs
    from clinical_core import legacy_adapter
    _, adapter, point = _pair()
    lactate, source = {}, {}
    for case in CASES:
        row = {}
        for label, declare in (("undeclared", False), ("declared", True)):
            trajectory, anchors, profile = _course(case, minutes=minutes, declare=declare)
            displayed = [mech._mods()[2].derive(state, anchors, profile).lactate for state in trajectory.states]
            channel = [float(state.L) for state in trajectory.states]
            gas = mech._gas(trajectory, anchors, profile)
            burden = [entry["acid_burden"] for entry in gas]
            row[label] = {
                "displayed_lactate": [displayed[0], displayed[-1]],
                "displayed_shape": mech._shape(displayed),
                "displayed_moves": max(displayed) - min(displayed) > 1e-9,
                "displayed_minimum": min(displayed),
                "minute_it_crosses_its_arrival_value": next(
                    (i for i, value in enumerate(displayed) if value > displayed[0] + 1e-9), None),
                "ends_above_its_arrival_value": displayed[-1] > displayed[0] + 1e-9,
                "common_core_channel_L": [channel[0], channel[-1]],
                "channel_shape": mech._shape(channel),
                "channel_is_flat_at_zero": mech._shape(channel) == "FLAT" and max(channel) == 0.0,
                "burden_shape": mech._shape(burden),
                "the_two_series_are_not_the_same": mech._shape(displayed) != mech._shape(burden)}
        lactate[case] = row
        plans = {"untreated": ((), None),
                 "endoscopy only": ((), "endoscopy"),
                 "blood only": ((rs.MirroredAction("p14d-blood", 10, "blood", {"units": 2}, {}, 0.21),), None),
                 "blood and endoscopy": ((rs.MirroredAction("p14d-blood", 10, "blood", {"units": 2}, {}, 0.21),),
                                         "endoscopy")}
        readings = {}
        for label, (mirrored, endoscopy) in plans.items():
            state = None
            if endoscopy:
                state = dict(legacy_adapter.bank_case(case))
                state["family_state"] = dict(state.get("family_state", {}), endoscopy_at=25)
            built, gaps = adapter.interventions(mirrored, state)
            trajectory, anchors, profile = _course(case, minutes=minutes, built=built)
            gas = mech._gas(trajectory, anchors, profile)
            deficits = _deficits(trajectory, anchors, profile)
            readings[label] = {"bicarbonate": gas[-1]["bicarbonate"], "acid_burden": gas[-1]["acid_burden"],
                               "final_deficit": deficits[-1], "shed_ml": trajectory.states[-1].blood.shed_ml,
                               "gaps": list(gaps)}
        transfused = abs(readings["blood only"]["bicarbonate"] - readings["blood and endoscopy"]["bicarbonate"])
        alone = abs(readings["untreated"]["bicarbonate"] - readings["endoscopy only"]["bicarbonate"])
        source[case] = {
            "readings": readings,
            "difference_when_transfused": transfused,
            "difference_without_transfusion": alone,
            "visible_when_transfused": transfused > 1e-9,
            "visible_without_transfusion": alone > 1e-9,
            "why_not_when_transfused": "the deficit after two units clips to exactly 0 through max(0, ...), and a "
                                       "clipped deficit absorbs every difference of delivery",
            "deficit_after_transfusion_alone": readings["blood only"]["final_deficit"],
            "deficit_after_transfusion_and_source_control": readings["blood and endoscopy"]["final_deficit"],
        }
    return {"record_type": "GI_D0_OPEN_DEBTS", "lactate": lactate, "source_control": source,
            "td_2153": {"moves": all(row["declared"]["displayed_moves"] for row in lactate.values()),
                        "what_moves": "the DISPLAYED lactate: it was almost flat (+0.045 over 60 minutes) and now "
                                      "follows the deficit",
                        "what_does_not": "the common core's own lactate channel L, which stays flat at zero in both "
                                         "cases whether or not the arrival is declared, because nothing in this "
                                         "family's mapping writes it",
                        "direction_inside_the_encounter": "the displayed lactate dips before it rises, because the "
                                                          "declared arrival excess starts above what the declared "
                                                          "arrival debt sustains. It crosses its arrival value at "
                                                          "minute 50 in the 57-year-old --inside the encounter-- and "
                                                          "only at minute 125 in the 72-year-old, whose arrival "
                                                          "deficit is the smaller of the two. It is the SAME shape "
                                                          "her acid burden has, from the same cause, so this is one "
                                                          "mechanism and not two.",
                        "status": "PARTIALLY_RESOLVED"},
            "td_2154": {"status": "PARTIALLY_RESOLVED",
                        "what_moves": "source control is now visible without transfusion in both patients, and "
                                      "visible even when transfused in the patient whose deficit does not clip",
                        "what_does_not": "in the patient whose deficit clips to zero after two units, the gas still "
                                         "cannot tell haemostasis from ongoing bleeding"},
            "is_not": IS_NOT}


# -- 11. la caracterización, con su procedencia, su incertidumbre y su reversibilidad -------------------------------

def characterization() -> dict:
    """El registro de la caracterización de `D0`: qué queda declarado por paciente, con qué fundamento."""
    _, arrival_severity, _, gi_reference, _ = _mods()
    per_case = {}
    for case in CASES:
        values = arrival_severity.pair_values(case, SELECTED_PAIR[case])
        band = gi_reference.case_bands(case)["arrival_lactate_excess"]
        per_case[case] = {
            "arrival_delivery_ratio": {"value": values["delivery"], "level": SELECTED_PAIR[case][1],
                                       "provenance": "the patient's own band level, read from the perfusion "
                                                     "phenotype the case documents; no new number"},
            "arrival_oxygen_debt": {"value": values["D0"], "level": SELECTED_PAIR[case][0],
                                    "provenance": "the band level of the selected admissible pair; history, not a "
                                                  "steady state"},
            "arrival_lactate_excess": {"value": getattr(band, SELECTED_LACTATE_LEVEL[case]),
                                       "level": SELECTED_LACTATE_LEVEL[case],
                                       "provenance": "the patient's own band level; the clearance baseline is not "
                                                     "stated by the case"},
            "intrinsic_sinus_rate": {"value": SELECTED_INTRINSIC_SINUS_RATE[case], "level": "midpoint of 60/80/100",
                                     "provenance": "a provisional INFERRED candidate, never a measurement, and never "
                                                   "fitted to the authored arrival rate"},
            "intrinsic_respiratory_rate": {"value": 16.0, "level": "midpoint of 12/16/20",
                                           "provenance": "the candidate rule's own band, explored per patient"},
            "arrival_gas": {"bicarbonate": float(__import__("clinical_core.acid_base", fromlist=["x"])
                                                 .authored_gas(case)["hco3"]),
                            "paco2": float(__import__("clinical_core.acid_base", fromlist=["x"])
                                           .authored_gas(case)["paco2"]),
                            "provenance": "THE BANK: individual variables the mandate orders preserved"},
        }
    return {"record_type": "GI_D0_CHARACTERIZATION", "id": RESOLUTION_ID, "status": STATUS,
            "cases": per_case,
            "extraction_reserve": {"value": SELECTED_EXTRACTION_RESERVE,
                                   "provenance": "CONSERVED at its neutral value, measured not identifiable"},
            "order_followed": "apartado 12: the arrival delivery was resolved first, the reserve after",
            "uncertainty": [
                "every value is a level of a band whose status is CANDIDATE: the band is the uncertainty, and no "
                "position inside it is clinically approved",
                "the arrival debt is history and neither case states a pre-arrival duration: three rules in the "
                "repository derive it and they disagree",
                "a single arrival observation does not separate an intrinsic rate from the drive that is already on "
                "top of it, for either the heart rate or the respiratory rate",
                "the authored arrival heart rate is NOT reproduced under this characterization, and that is C-D1's "
                "open row, not something this one closes",
            ],
            "reversibility": "nothing executable was switched on: the arrival is declared on the UNREGISTERED "
                             "development copy, every declared field carries the provenance synthetic_probe, and "
                             "reverting is deleting this layer",
            "what_it_is_not": "not a clinical calibration, not a validation, not an approved parameter, not a faculty "
                              "review, not visible to any resident, and not an extension of any authority",
            "is_not": IS_NOT}


def what_this_does_not_do() -> tuple:
    return (
        "does not touch clinical_core/, the reader, family_parser.py, active_order_context.py, family_engine.py, "
        "clinical_cases.py, cognitive_generator.py, validation/, the baselines, the grants, the snapshots, "
        "runtime_authority.py or docs/PHASE14_FOTO_ANTES_GI.json",
        "does not change the registered GI adapter, its profile, its writers, its snapshot or its version",
        "does not promote any amendment and does not change any lineage status",
        "does not switch on any authority: COMMON_CORE_RUNTIME_AUTHORITY stays False",
        "does not loosen any guard: the two that fix the non-declaration in the registered adapter "
        "(test_gi_acid_base_integration::test_b1 and ::test_c2) stay exactly as they are",
        "does not add a skip, an xfail, a deselection or a tolerance",
        "does not rewrite any sealed record",
        "does not calibrate, approve or clinically validate any magnitude",
        "does not change what any resident sees",
        "is not a faculty review: nobody has reviewed any of this",
    )


def problems() -> list:
    """Lo que esta capa exige de sí misma. Lista vacía = todo en su sitio."""
    found = []
    fam, _, derived, _, _ = _mods()
    registered, declared, point = _pair()
    # 1. El adaptador registrado sigue sin declarar la vía ni la llegada.
    if derived.acid_base_active(registered.profile(point)):
        found.append({"what": "THE_REGISTERED_ADAPTER_DECLARES_THE_ACID_BASE_PATH"})
    for case in CASES:
        anchors = registered.anchors(case, point)
        if anchors.arrival_delivery_ratio != 1.0 or anchors.arrival_oxygen_debt != 0.0:
            found.append({"what": "THE_REGISTERED_ADAPTER_DECLARES_AN_ARRIVAL_SEVERITY", "case": case})
        if dict(declared_anchors(case).declared).get("arrival_delivery_ratio") != "synthetic_probe":
            found.append({"what": "A_DECLARED_FIELD_WITHOUT_ITS_PROVENANCE", "case": case})
    # 2. La copia de desarrollo nunca se registra.
    if any(getattr(adapter, "acid_base_declared", False) for adapter in fam.REGISTERED_ADAPTERS.values()):
        found.append({"what": "A_DEVELOPMENT_COPY_IS_REGISTERED"})
    # 3. La autoridad no se amplía.
    import runtime_shadow
    if getattr(runtime_shadow, "COMMON_CORE_RUNTIME_AUTHORITY", True):
        found.append({"what": "COMMON_CORE_RUNTIME_AUTHORITY_IS_TRUE"})
    # 4. La selección es el superviviente único de los dos criterios.
    currency = candidates_currency()
    if not currency["selection_is_the_unique_survivor"]:
        found.append({"what": "THE_SELECTION_IS_NOT_THE_UNIQUE_SURVIVOR"})
    # 5. Ningún valor seleccionado es un número nuevo.
    if not delivery_first()["no_new_number"]:
        found.append({"what": "A_SELECTED_DELIVERY_IS_NOT_A_BAND_LEVEL"})
    # 5b. La selección no publica un número de familia como si fuera de paciente.
    if not the_family_number_objection()["this_selection_is_not_alternative_a"]:
        found.append({"what": "THE_SELECTION_PUBLISHES_ONE_FAMILY_NUMBER_FOR_BOTH_PATIENTS"})
    # 6. El criterio de éxito.
    if not acid_base_direction()["no_declared_reading_improves"]:
        found.append({"what": "AN_UNTREATED_BLEED_STILL_IMPROVES_ITS_ACID_BASE"})
    # 7. El puente de identidad.
    if not identity_bridge()["identical_everywhere"]:
        found.append({"what": "THIS_LAYER_DOES_NOT_REPRODUCE_THE_PREVIOUS_LINES_NUMBERS"})
    return found


def _plain(value):
    if isinstance(value, dict):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    if isinstance(value, float):
        return round(value, 10)
    if isinstance(value, (str, int, bool)) or value is None:
        return value
    return str(value)


def everything() -> dict:
    return _plain({
        "id": RESOLUTION_ID, "status": STATUS,
        "candidates_currency": candidates_currency(), "arrival_is_not_basal": arrival_is_not_basal(),
        "fifteen_quantities": fifteen_quantities(), "delivery_first": delivery_first(),
        "the_family_number_objection": the_family_number_objection(),
        "lactate_excess_levels": lactate_excess_levels(),
        "reserve_second": reserve_second(), "debt_readings": debt_readings(),
        "chronotropic_decomposition": chronotropic_decomposition(),
        "intrinsic_respiratory_rate_choice": intrinsic_respiratory_rate_choice(),
        "acid_base_direction": acid_base_direction(), "identity_bridge": identity_bridge(),
        "previous_line_reruns": previous_line_reruns(), "open_debts": open_debts(),
        "characterization": characterization(), "what_this_does_not_do": list(what_this_does_not_do()),
        "problems": problems(),
    })


def fingerprint() -> str:
    return hashlib.sha256(json.dumps(everything(), sort_keys=True, ensure_ascii=False).encode()).hexdigest()
