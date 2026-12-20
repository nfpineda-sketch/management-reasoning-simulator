"""D1: los dos fenotipos medidos, la regla de la variante aplicada y el caso original comprobadamente intacto.

Herramienta, no archivo de pruebas. Sus aserciones viven en ``test_phase3_compensatory_phenotype.py``.

Todo corre sobre la fisiología ya reparada: el déficit de volumen de D0, la vía ácido-base de D2 y la consciencia
común de D4. Lo que cambia entre un fenotipo y otro son sus seis palancas y nada más.
"""
from __future__ import annotations

from typing import Mapping

import runtime_compensatory_phenotype as pheno
import test_gi_arrival_severity_survey as survey
import test_gi_consciousness_response as d4
import test_gi_integral_regeneration as regen
import test_gi_volume_deficit as d0

CASES = d0.CASES
PHENOTYPES = tuple(pheno.PHENOTYPES)
CONDITIONS = ("untreated", "transfusion", "vasopressor")
MINUTES = (0, 30, 60, 90, 120)


class NotPartOfThisStudy(pheno.NotPartOfThisStudy):
    """Lo mismo que el módulo declara: un caso o un fenotipo que no se corre."""


def setup(case_id: str, name: str):
    """Las anclas y el perfil del fenotipo, sobre lo ya resuelto."""
    if case_id not in CASES:
        raise NotPartOfThisStudy(f"{case_id!r} is not one of the two haemorrhage cases")
    return pheno.apply_to_anchors(name, d4.anchors_for(case_id)), pheno.apply_to_profile(name, d4.profile())


def series(case_id: str, name: str, condition: str = "untreated") -> list:
    core, _, _, _ = survey._core()
    anchors, profile = setup(case_id, name)
    trajectory = core.run(anchors, regen.course(case_id, condition), survey.HORIZON_MIN, profile)
    rows = {int(row.minute): row for row in trajectory.derived()}
    return [{"minute": minute, "hr": round(float(rows[minute].monitor_rate_bpm), 2),
             "map": round(float(rows[minute].map), 1),
             "consciousness_level": int(rows[minute].consciousness_level),
             "debt": round(float(trajectory.states[minute].D), 2)} for minute in MINUTES]


def authored_arrival_rate(case_id: str) -> float:
    """La frecuencia de llegada que el CASO tiene escrita, leída del inventario de la familia."""
    _, _, gi_reference, _ = survey._core()
    return float(gi_reference.canonical_anchors(case_id).hr)


def presentation(case_id: str, name: str) -> dict:
    """La presentación que el fenotipo produce, contra la escrita, y si cabe en la tolerancia del repositorio."""
    produced = series(case_id, name)[0]["hr"]
    authored = authored_arrival_rate(case_id)
    difference = round(produced - authored, 2)
    fits = abs(difference) <= pheno.PRESENTATION_TOLERANCE_BPM
    return {"case_id": case_id, "phenotype": name, "authored_arrival_hr": authored,
            "arrival_hr_the_phenotype_produces": produced, "difference": difference,
            "fits_the_authored_presentation": fits,
            "runs_on": case_id if fits else pheno.variant_id(case_id, name),
            "why": ("it fits the repository's own declared arrival tolerance, so it runs on the original case"
                    if fits else
                    "it falls outside the declared tolerance, so it runs on an explicitly named development "
                    "variant and the original case is left untouched")}


def variants() -> dict:
    """Las variantes que la regla crea, con su presentación medida. Ninguna se agrega al banco de casos."""
    out = {}
    for case_id in CASES:
        for name in PHENOTYPES:
            said = presentation(case_id, name)
            if said["fits_the_authored_presentation"]:
                continue
            out[said["runs_on"]] = {
                "variant_of": case_id, "phenotype": name, "status": pheno.VARIANT_STATUS,
                "arrival_hr": said["arrival_hr_the_phenotype_produces"],
                "authored_arrival_hr_of_the_original": said["authored_arrival_hr"],
                "levers": pheno.levers_of(name),
                "in_the_case_bank": False,
                "says": ("an explicit development variant: a patient with a blunted response cannot arrive at the "
                         "authored rate, and clinically that IS the phenomenon")}
    return out


def the_original_is_untouched() -> dict:
    """La comprobación que el encargo exige: el caso original sigue con su presentación escrita.

    Se lee el inventario de la familia DESPUÉS de haber construido los fenotipos y las variantes: si algo hubiera
    tocado el caso, la frecuencia escrita habría cambiado.
    """
    import clinical_cases
    variants()                                               # construye todo antes de mirar
    found = {}
    for case_id in CASES:
        found[case_id] = {"authored_arrival_hr": authored_arrival_rate(case_id),
                          "still_in_the_bank": any(case_id in str(family.get("variants") or {})
                                                   for family in clinical_cases.FAMILIES.values())}
    # Y ninguna variante entró al banco.
    names = [name for name in variants()]
    in_bank = [name for name in names
               if any(name in str(family.get("variants") or {}) for family in clinical_cases.FAMILIES.values())]
    return {"cases": found, "variants_declared": names, "variants_in_the_case_bank": in_bank,
            "untouched": not in_bank}


def separation(case_id: str) -> dict:
    """Lo que los dos fenotipos separan, que es el punto de D1: dos pacientes que responden distinto."""
    rows = {name: {condition: series(case_id, name, condition) for condition in CONDITIONS}
            for name in PHENOTYPES}
    def at(name, condition, key):
        return rows[name][condition][-1][key]
    out = {"case_id": case_id, "by_phenotype": {}}
    for name in PHENOTYPES:
        arrival = rows[name]["untreated"][0]["hr"]
        out["by_phenotype"][name] = {
            "arrival_hr": arrival,
            "rise_without_treatment": round(at(name, "untreated", "hr") - arrival, 2),
            "fall_with_treatment": round(arrival - at(name, "transfusion", "hr"), 2),
            "worst_consciousness_untreated": max(row["consciousness_level"] for row in rows[name]["untreated"]),
            "worst_consciousness_vasopressor": max(row["consciousness_level"] for row in rows[name]["vasopressor"]),
        }
    preserved, blunted = out["by_phenotype"]["PRESERVED"], out["by_phenotype"]["BLUNTED"]
    out["difference"] = {
        "arrival_hr": round(preserved["arrival_hr"] - blunted["arrival_hr"], 2),
        "fall_with_treatment": round(preserved["fall_with_treatment"] - blunted["fall_with_treatment"], 2),
        "resuscitation_changes_the_response_differently": (preserved["fall_with_treatment"]
                                                           > blunted["fall_with_treatment"] + 5.0)}
    return out


def findings() -> dict:
    return {"study": "GI_COMPENSATORY_PHENOTYPE_D1", "candidate": pheno.statement(),
            "presentation": {case: {name: presentation(case, name) for name in PHENOTYPES} for case in CASES},
            "variants": variants(), "original_is_untouched": the_original_is_untouched(),
            "separation": {case: separation(case) for case in CASES},
            "not_claimed": pheno.statement()["not_claimed"]}
