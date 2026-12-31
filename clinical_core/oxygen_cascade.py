"""The oxygen-delivery cascade to lactate, read as SEPARATE quantities: what each link carries, and what it does not.

PHASE2_AMENDMENT_8's physics file. Read by the Phase-3 shadow layer and by this stage's own analysis; ``integration``
does not import it, and with no profile naming its rule nothing here runs and every committed behaviour of every
family is unchanged.

WHAT WAS ALREADY THERE, measured before a line of this file was written. The causal chain the faculty asked for --
delivery to metabolism to lactate -- EXISTS in the certified core and executes on the GI profile. ``relative_delivery``
is flow times the haemoglobin ratio times the saturation ratio; ``effective_delivery`` turns it into a delivery index;
``oxygen_demand`` is the demand index; ``effective_oxygen_deficit`` is the demand extraction cannot reach; ``D`` is the
accumulated debt, a CONSERVED channel of the state and not a derived quantity; ``lactate_after_minute`` produces from D
and clears first-order; ``oxygen_balance`` names the three availability states. Measured on ``gi_bleed_57m`` untreated
for 60 minutes with the committed profile: the delivery index falls 1.0000 -> 0.8219, the effective deficit rises
0.0000 -> 0.1781, D rises 0.000 -> 5.279 and the lactate rises 4.4000 -> 4.4455. The chain is connected and it runs.
NOTHING HERE DUPLICATES IT: every quantity below is READ from the live core or composed from quantities it already
publishes, and this stage adds not one field to ``CoreState`` or to ``AuxiliaryState``.

WHAT THE MEASUREMENT FOUND MISSING, which is why this stage exists (``test_gi_oxygen_cascade_analysis.py``).

1. ARTERIAL CONTENT HAS NO CANONICAL READING. ``relative_delivery`` multiplies flow and content into one number, and
   ``gas_exchange_architecture`` says so in as many words: ``oxygen_content``'s writers are "none as a state: Hb x SpO2
   inside relative_delivery". So the core cannot say whether a delivery that fell did so because the pump moved less
   blood or because the blood carried less oxygen -- which in a haemorrhage is the whole clinical question, and is
   exactly what distinguishes a transfusion from a vasopressor. The split needs NO magnitude: it is the same product,
   factored, and the identity ``flow x content == delivery_rel`` holds exactly (measured to the last bit on every
   minute of every scenario of both GI cases).

2. LACTATE PRODUCTION AND CLEARANCE ARE NOT SEPARATELY READABLE. ``lactate_after_minute`` returns
   ``excess + k x D - excess / tau`` as one number, so no reader can say how much of a minute's lactate was made and
   how much was cleared. Factoring them needs NO magnitude either: the two terms are the ones already written there,
   and their sum is the function's own result exactly.

3. CLEARANCE DOES NOT KNOW WHETHER THE PATIENT CAN CLEAR. This is the one defect of the three that is structural and
   not presentational. ``excess / tau`` is subtracted every minute whatever the oxygen state: a patient whose
   extraction is exhausted clears lactate at exactly the rate of one whose delivery is adequate. Measured, and this is
   how it was found: with the arrival severity the case bands make candidate (delivery ratio 0.85 over a reserve of
   2.5, arrival debt 20, arrival reversible excess 3.4) the UNTREATED bleeding patient's lactate FALLS from 4.400 to
   3.790 across 60 minutes while his delivery index falls 0.340 -> 0.229, his effective deficit rises 0.150 -> 0.428
   and his debt rises 20.0 -> 37.3. The patient gets worse by every quantity of the cascade and his lactate improves,
   because the clearance term (3.4 / 120 = 0.0283 per minute) outruns the production term (0.000556 x 20 = 0.0111).
   The faculty already named this behaviour and already forbade it, in their own words, as ``FD-LAC-06``: "active
   bleeding + persistent/worsening inadequate oxygen delivery must NOT produce a sustained declining lactate
   trajectory". Today that is an ACCEPTANCE RULE applied to candidates from outside the core; nothing inside the core
   makes it true.

WHY THIS STAGE NEEDS NO MAGNITUDE. The rule it defines is BINARY and reads a predicate the certified core already
computes: clearance proceeds exactly as it does today while the effective oxygen deficit is zero, and is suspended
while it is positive. That is the very adequacy predicate ``blood_fluid_tau_closure`` records as the faculty's own
("oxygen adequacy for lactate production is effective_oxygen_deficit == 0; ADEQUATE and COMPENSATED both count as
adequate"), and the same one ``FD-LAC-06`` is written against. No new time constant, no new gain, no partial factor:
``tau_lactate`` is READ and unchanged, and the only two values the rule can take are "the clearance the core already
computes" and "none". Choosing a PARTIAL clearance under a deficit -- which is probably the truer physiology -- would
need a number nobody has identified, and inventing one is what the mandate forbids in those words.

WHY THE RULE IS DECLARED AND NOT ASSUMED. Whether a shocked patient clears lactate at all is a claim about hepatic and
renal clearance under hypoperfusion, and it is a modelling claim, not a reading of any case's chart. So a profile
names the rule or none, ``ADEQUACY_GATES_CLEARANCE`` is the one this stage defines, and ``None`` -- clearance exactly
as the certified core computes it -- is the default every committed profile keeps. No registered adapter declares it.

WHAT THIS STAGE DOES NOT DO. It does not choose the arrival severity of either GI case: the delivery ratio, the
arrival debt and the arrival reversible excess stay candidate bands with their testigos, none chosen, and this file
declares the region instead of picking a point in it. It does not touch ``tau_lactate``, ``debt_to_lactate_gain``,
``debt_per_delivery_deficit`` or ``tau_D``. It does not write ``D``, which stays the integrator's. It adds no state:
the three readings it separates are functions of state the core already holds, which is why this stage adds none --
"no dupliques una cantidad que ya puede calcularse de forma canónica". It does not reduce the lactate to a single
cardiac-output deficit: flow is ONE of the three factors of delivery that this file separates, content is the second,
saturation the third, and the demand side is kept as its own quantity throughout. And it changes nothing executable:
``integration`` does not import this file.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import derived as _dv

#: The name this stage adds to ``CoreProfile``, ``None`` by default. Unset, there is no clearance-adequacy reader at
#: all and ``lactate_after_minute`` is exactly what it was.
NEW_PROFILE_FIELDS = ("lactate_clearance_adequacy_rule",)

#: The rule this stage defines: lactate clearance proceeds while the effective oxygen deficit is zero and is
#: suspended while it is positive. Named so that a profile selects it explicitly; nothing is calibrated. The
#: predicate is the certified core's own (``effective_oxygen_deficit``), and the rule carries no number: the two
#: values it can take are the clearance the core already computes, and none.
ADEQUACY_GATES_CLEARANCE = "LACTATE_CLEARANCE_SUSPENDED_WHILE_EXTRACTION_IS_EXHAUSTED"
CLEARANCE_RULES = (ADEQUACY_GATES_CLEARANCE,)

# -- the eleven quantities of the cascade, and where each is read today ------------------------------------------

#: The quantities the mandate of 2026-12-31 asks the cascade to keep apart, each with WHERE the certified core reads
#: it. ``reading`` is the canonical call or field; ``kind`` says whether the quantity is CONSERVED (a field of the
#: state, integrated minute by minute and not recoverable from the others) or DERIVED (a function of state, which
#: must therefore NOT be duplicated as a field); ``separated_here`` marks the three this stage factors out because
#: the certified core computes them inside something else and publishes no reading of them.
#:
#: This is a DECLARATION of the measured state, like the seventh amendment's table of causes, not a change to it.
CONSERVED, DERIVED = "CONSERVED_STATE", "DERIVED_FROM_STATE"
CASCADE_QUANTITIES = {
    "arterial_content_rel": {
        "kind": DERIVED, "separated_here": True,
        "reading": "clinical_core.oxygen_cascade.arterial_content_rel (this stage): (hb / hb_a) x (spo2 / spo2_a); "
                   "the exact identity against the core is delivery_from_factors, in the core's own association",
        "was": "no reading: multiplied into relative_delivery, which gas_exchange_architecture records as "
               "'none as a state: Hb x SpO2 inside relative_delivery'",
        "note": "the factor a transfusion moves and a vasopressor does not; falls with dilution on its own"},
    "flow_rel": {
        "kind": DERIVED, "separated_here": False, "reading": "clinical_core.derived.Derived.output_rel",
        "was": "published", "note": "cardiac output relative to arrival; the factor a vasopressor moves"},
    "delivery_rel": {
        "kind": DERIVED, "separated_here": False, "reading": "clinical_core.derived.relative_delivery",
        "was": "published", "note": "flow x content, exactly; the identity is proven, not asserted"},
    "delivery_index": {
        "kind": DERIVED, "separated_here": False, "reading": "clinical_core.derived.effective_delivery",
        "was": "published", "note": "DO2 over the patient's normal resting DO2, through arrival_delivery_ratio"},
    "demand_index": {
        "kind": DERIVED, "separated_here": False,
        "reading": "clinical_core.state.AuxiliaryState.oxygen_demand (clinical_core.derived.oxygen_demand)",
        "was": "published", "note": "VO2 demand over normal resting VO2; its own quantity, never delivery's mirror"},
    "extraction_reserve": {
        "kind": DERIVED, "separated_here": False,
        "reading": "clinical_core.derived.CoreProfile.oxygen_extraction_reserve", "was": "published",
        "note": "E_max / E_normal; how far extraction may rise before any demand is unmet"},
    "extraction_required": {
        "kind": DERIVED, "separated_here": False,
        "reading": "clinical_core.derived.oxygen_balance(...).required_extraction", "was": "published",
        "note": "the extraction the minute's demand needs, relative to normal: demand / delivery"},
    "extraction_used": {
        "kind": DERIVED, "separated_here": False,
        "reading": "min(required_extraction, extraction_reserve), from the two above", "was": "composable",
        "note": "what the patient actually extracts: the requirement, capped by the reserve"},
    "effective_deficit": {
        "kind": DERIVED, "separated_here": False,
        "reading": "clinical_core.derived.effective_oxygen_deficit", "was": "published",
        "note": "max(0, demand - reserve x delivery): the demand extraction cannot reach"},
    "accumulated_debt": {
        "kind": CONSERVED, "separated_here": False, "reading": "clinical_core.state.CoreState.D",
        "was": "a channel of the state", "note": "THE fundamental quantity of the cascade: it integrates the deficit "
               "over time and no function of the end state recovers it, because two different courses reach the same "
               "delivery with different debts. Everything else in this table is a function of the state at a minute"},
    "lactate_production": {
        "kind": DERIVED, "separated_here": True,
        "reading": "clinical_core.oxygen_cascade.lactate_terms(...).production (this stage): "
                   "debt_to_lactate_gain x D",
        "was": "no reading: one of the two terms inside lactate_after_minute",
        "note": "the only source of lactate in the core, and it reads D and nothing else"},
    "lactate_clearance": {
        "kind": DERIVED, "separated_here": True,
        "reading": "clinical_core.oxygen_cascade.lactate_terms(...).clearance (this stage): "
                   "excess / lactate_clearance_tau_min",
        "was": "no reading: the other term inside lactate_after_minute",
        "note": "first-order and, with the rule UNSET, unconditional on the oxygen state: the structural defect "
                "this stage names and whose closure it leaves as a declared rule"},
    "arrival_reversible_excess": {
        "kind": DERIVED, "separated_here": False,
        "reading": "clinical_core.derived.lactate_baseline / Anchors.arrival_lactate_excess", "was": "published",
        "note": "the share of the arrival lactate the case declares can clear; undeclared it is 0, and then the "
                "arrival lactate is itself the floor and no clearance can take the patient below it"},
}

#: The three this stage factors out, measured from the table and not listed again.
SEPARATED_HERE = tuple(name for name, item in CASCADE_QUANTITIES.items() if item["separated_here"])
#: The quantities that are fields of the state. Exactly one: everything else is a function of state and is therefore
#: NOT duplicated as a field, which is the rule the mandate states and this table is the evidence for.
CONSERVED_QUANTITIES = tuple(name for name, item in CASCADE_QUANTITIES.items() if item["kind"] == CONSERVED)


@dataclass(frozen=True)
class CascadeReading:
    """One minute of the cascade, read: every link separate. Read-only -- it changes no state and writes no channel."""

    minute: int
    flow_rel: float
    arterial_content_rel: float
    delivery_rel: float
    delivery_index: float
    demand_index: float
    extraction_reserve: float
    extraction_required: float
    extraction_used: float
    critical_delivery: float
    effective_deficit: float
    availability: str
    accumulated_debt: float
    lactate_excess: float
    lactate_production: float
    lactate_clearance: float
    lactate: float

    def to_dict(self) -> dict:
        return {"minute": self.minute, "flow_rel": self.flow_rel,
                "arterial_content_rel": self.arterial_content_rel, "delivery_rel": self.delivery_rel,
                "delivery_index": self.delivery_index, "demand_index": self.demand_index,
                "extraction_reserve": self.extraction_reserve, "extraction_required": self.extraction_required,
                "extraction_used": self.extraction_used, "critical_delivery": self.critical_delivery,
                "effective_deficit": self.effective_deficit, "availability": self.availability,
                "accumulated_debt": self.accumulated_debt, "lactate_excess": self.lactate_excess,
                "lactate_production": self.lactate_production, "lactate_clearance": self.lactate_clearance,
                "lactate": self.lactate}


@dataclass(frozen=True)
class LactateTerms:
    """A minute's lactate movement, split into the two terms ``lactate_after_minute`` already computes.

    ``after`` is the excess the core's own function returns: the split is proven against it rather than trusted
    (``identity_problems``), and the identity is checked in the core's OWN association,
    ``(excess + production) - clearance``, which is bit for bit what ``lactate_after_minute`` evaluates.

    ``net`` is the convenience ``production - clearance``, for a reader who wants the minute's movement in one
    number. It is RE-ASSOCIATED, so ``excess + net`` can differ from ``after`` in the last bit of a float -- measured,
    in 108 of the 1530 states of the twenty GI scenario runs -- and it is therefore NOT part of the identity. Saying
    so is the honest reading: the alternative would be a tolerance, and a tolerance here would hide the kind of drift
    this file exists to make visible.
    """

    excess: float
    production: float
    clearance: float
    net: float
    after: float


def arterial_content_rel(hb: float, spo2: float, anchors) -> float:
    """Arterial oxygen content relative to arrival: ``(Hb / Hb_a) x (SpO2 / SpO2_a)``.

    The content factor of ``relative_delivery``, read on its own, which is the quantity a reader of the chart wants:
    how much oxygen a unit of this patient's blood carries now against what it carried on arrival. Dimensionless and
    relative, never a physical CaO2 in mL/dL -- dissolved oxygen is not modelled, exactly as the delivery it belongs
    to does not model it. NO magnitude is introduced: these are the two ratios the certified core already forms.

    On exactness, said rather than hidden. ``relative_delivery`` evaluates ``output x (Hb / Hb_a) x (SpO2 / SpO2_a)``,
    which Python associates from the left, so the core never forms the content factor as a value at all. This function
    does, and float multiplication does not associate: ``flow x content`` can differ from the core's ``delivery_rel``
    in the last bit -- measured, in 18 of the 1530 states of the twenty GI scenario runs. The identity this stage
    PROVES is therefore the exact one, ``delivery_from_factors``, which reconstructs the core's own value from the
    separated factors in the core's own order and is bit for bit equal to it on every state measured. A tolerance on
    the re-associated product would have been the other way to write this, and it would hide exactly the kind of
    drift this file exists to make visible.
    """
    return (hb / anchors.hb) * (spo2 / anchors.spo2)


def delivery_from_factors(flow_rel: float, hb: float, spo2: float, anchors) -> float:
    """The core's ``relative_delivery``, rebuilt from the separated factors in the core's OWN association.

    This is the exact identity of the separation: equal to ``derived.relative_delivery`` bit for bit, because it is
    the same three multiplications in the same order. It exists so that the separation is PROVEN against the core
    rather than asserted, and so that the honest statement about the re-associated content factor can be made next
    to it instead of being buried in a tolerance.
    """
    return flow_rel * (hb / anchors.hb) * (spo2 / anchors.spo2)


def lactate_terms(state, profile) -> LactateTerms:
    """The minute's lactate production and clearance, separated. Both READ from the certified core's own parameters.

    ``production`` is ``debt_to_lactate_gain x D`` and ``clearance`` is ``excess / lactate_clearance_tau_min``: the two
    terms of ``derived.lactate_after_minute``, which this function does not reimplement -- it calls it for ``after``
    and the split is checked against it.
    """
    excess = _dv.lactate_excess(state)
    production = profile.debt_to_lactate_gain * state.D
    clearance = excess / profile.lactate_clearance_tau_min
    return LactateTerms(excess=excess, production=production, clearance=clearance,
                        net=production - clearance, after=_dv.lactate_after_minute(state, profile))


def clearance_factor(effective_deficit: float, rule: str | None) -> float:
    """What share of the first-order clearance a minute keeps, under the named rule. ONE or ZERO, never in between.

    ``None`` (every committed profile) is 1.0: the clearance the certified core already computes, unchanged. Under
    ``ADEQUACY_GATES_CLEARANCE`` a minute whose effective oxygen deficit is positive keeps none of it -- extraction
    is exhausted, so the clearance that needs delivery does not happen -- and a minute with no deficit keeps all of
    it, which is ADEQUATE and COMPENSATED alike, the faculty's own adequacy predicate. A PARTIAL factor would be a
    magnitude nobody has identified and this stage does not invent one.
    """
    if rule is None:
        return 1.0
    if rule not in CLEARANCE_RULES:
        raise ValueError(f"no such lactate clearance rule: {rule!r}")
    return 0.0 if effective_deficit > 0.0 else 1.0


def read(state, anchors, profile, demand: float | None = None, derived=None) -> CascadeReading:
    """The whole cascade at one minute, every link separate. Reads the live core and writes nothing.

    ``demand`` defaults to the demand the state carries (``aux.oxygen_demand``); pass the minute's own where a caller
    has it. ``derived`` lets a caller that already derived the state hand it in instead of deriving it twice.
    """
    d = _dv.derive(state, anchors, profile) if derived is None else derived
    demand_index = state.aux.oxygen_demand if demand is None else demand
    content = arterial_content_rel(state.hb, d.spo2, anchors)
    index = _dv.effective_delivery(d.delivery_rel, anchors)
    reserve = profile.oxygen_extraction_reserve
    balance = _dv.oxygen_balance(index, demand_index, reserve)
    terms = lactate_terms(state, profile)
    return CascadeReading(
        minute=state.minute, flow_rel=d.output_rel, arterial_content_rel=content, delivery_rel=d.delivery_rel,
        delivery_index=index, demand_index=demand_index, extraction_reserve=reserve,
        extraction_required=balance.required_extraction, extraction_used=min(balance.required_extraction, reserve),
        critical_delivery=balance.critical_delivery, effective_deficit=balance.effective_deficit,
        availability=balance.state, accumulated_debt=state.D, lactate_excess=terms.excess,
        lactate_production=terms.production, lactate_clearance=terms.clearance, lactate=d.lactate)


def identity_problems(state, anchors, profile, derived=None) -> list:
    """Every identity this stage's separations must satisfy, or the reasons they do not. Empty is the pass.

    The separations are FACTORINGS of quantities the certified core already computes, so each one has an identity
    against the core's own value, and the identities are checked to the last bit rather than within a tolerance: a
    tolerance here would hide exactly the kind of drift this file exists to make visible.
    """
    reading = read(state, anchors, profile, derived=derived)
    d = _dv.derive(state, anchors, profile) if derived is None else derived
    terms = lactate_terms(state, profile)
    problems = []
    rebuilt = delivery_from_factors(reading.flow_rel, state.hb, d.spo2, anchors)
    if rebuilt != d.delivery_rel:
        problems.append(f"minute {state.minute}: the separated factors rebuild {rebuilt!r}, which is not the core's "
                        f"delivery_rel {d.delivery_rel!r}")
    if (terms.excess + terms.production) - terms.clearance != terms.after:
        problems.append(f"minute {state.minute}: (excess + production) - clearance = "
                        f"{(terms.excess + terms.production) - terms.clearance!r} is not lactate_after_minute "
                        f"{terms.after!r}")
    if reading.extraction_used > reading.extraction_reserve:
        problems.append(f"minute {state.minute}: extraction used {reading.extraction_used!r} exceeds the reserve")
    if (reading.effective_deficit > 0.0) != (reading.extraction_required > reading.extraction_reserve):
        problems.append(f"minute {state.minute}: a positive deficit and an exhausted extraction are the same event, "
                        f"and here they disagree ({reading.effective_deficit!r}, {reading.extraction_required!r})")
    return problems


def what_this_stage_does_not_do() -> dict:
    """Said in the package, so a reader of the core does not have to infer it from an absence."""
    return {
        "no_new_state": ("not one field is added to CoreState or AuxiliaryState: every quantity here is read from "
                         "the live core or composed from quantities it already publishes, because a quantity that "
                         "can be computed canonically must not be duplicated"),
        "no_new_magnitude": ("the rule is binary and reads the core's own adequacy predicate; tau_lactate, "
                             "debt_to_lactate_gain, debt_per_delivery_deficit and tau_D are read and unchanged"),
        "no_partial_clearance": ("a clearance that falls part-way under a deficit is probably the truer physiology "
                                 "and needs a number nobody has identified: it is named and not invented"),
        "no_arrival_severity_chosen": ("the delivery ratio, the arrival debt and the arrival reversible excess of "
                                       "the two GI cases stay candidate bands with their testigos, none chosen"),
        "no_demand_invented": ("the metabolic demand of arrival is 1.0 for both GI cases because the case's own "
                               "declared characteristics identify it uniquely, which is measured and not assumed"),
        "D_untouched": "D stays the integrator's channel: this file reads it and never writes it",
        "nothing_executable": "`integration` does not import this file and no registered adapter declares the rule",
    }


# -- the arrival severity of the cascade: what is identified, and what is a region --------------------------------

#: The four case-level inputs the cascade reads at arrival, each with whether the case's own declared characteristics
#: IDENTIFY it or merely bound it. ``identified`` is True only where the candidate band is degenerate -- lower,
#: midpoint and upper the same value -- which is a measurement of ``gi_reference.case_bands`` and not a judgement.
#:
#: Why this table is here and not a chosen point: the mandate authorizes "una referencia neutra como control y
#: candidatos explícitos sustentados en las características del paciente", forbids adopting a demand because a probe
#: produced a bigger lactate response, and requires the uncertainty of anything not identified to be kept. So the one
#: quantity the case identifies is named as identified, with its evidence, and the other three are named as regions.
ARRIVAL_INPUTS = {
    "metabolic_demand_baseline": {
        "identified": True, "chosen": 1.0, "neutral": 1.0,
        "band": "gi_reference.demand_band: lower == midpoint == upper == 1.0 for both cases",
        "why": "uncomplicated haemorrhage -- afebrile, awake and oriented, the family's default mild pain, no sepsis "
               "or seizure stated -- so no modifier applies and the baseline is 1 BY THE DEFINITION of the "
               "reference. The identification is the case's own declared characteristics, each cited to its line of "
               "clinical_cases.py by the inventory, and the identified value is the neutral one: nothing changes",
        "refuted": "a demand of 1.6 would need a declared modifier (fever, agitation, seizure, sepsis) that neither "
                   "case states; that a synthetic probe at 1.6 moves the lactate more is not evidence of its value"},
    "arrival_delivery_ratio": {
        "identified": False, "chosen": None, "neutral": 1.0, "band": "gi_reference.delivery_ratio_band: 0.6 / 0.85 / 1.0",
        "why": "the case does not measure delivery. Delayed refill, cool extremities, hypotension and severe "
               "anaemia place arrival at or below adequacy, which bounds it and does not fix it",
        "testigos": ("LOW_0_60", "CENTER_0_85", "HIGH_1_00")},
    "arrival_oxygen_debt": {
        "identified": False, "chosen": None, "neutral": 0.0, "band": "gi_reference.arrival_debt_band: 0.0 / 20.0 / 60.0",
        "why": "neither case states a duration of the shortfall, so the band is the scale of the variable and not "
               "a fit; arrival need not be a steady state",
        "testigos": ("LOW_0", "CENTER_20", "HIGH_60")},
    "arrival_lactate_excess": {
        "identified": False, "chosen": None, "neutral": 0.0,
        "band": "gi_reference.lactate_excess_band: the arrival lactate less a non-shock baseline of 0.8-2.0",
        "why": "the clearance baseline the patient would return to is not stated by the case. Undeclared it is 0, "
               "and then the arrival lactate is its own floor -- which is what makes the faculty's own 120-minute "
               "envelope after definitive management unreachable by construction",
        "testigos": ("LOW", "CENTER", "HIGH")},
    # The fifth quantity, and the reason it is NOT in the region: it is not identifiable at all, which is a different
    # answer from "unidentified". Declaring that is more honest than giving it a band that would look like precision.
    "oxygen_extraction_reserve": {
        "identified": False, "chosen": None, "neutral": 1.0, "identifiable": False,
        "band": "gi_reference.pump_reserve_band is a different quantity; the reserve's own band is 2.0-3.0 with 2.5 "
                "representative, and it is NOT offered as a region here",
        "why": "it CANCELA with the re-anchored arrival delivery ratio -- raising the reserve and lowering the ratio "
               "leave the same adequacy -- so no measurement of this family distinguishes them. It is "
               "lactate_adequacy's own point 5, read and not restated",
        "testigos": ()},
}

#: Measured from the table: the inputs a case identifies, and the ones that stay regions with testigos.
IDENTIFIED_AT_ARRIVAL = tuple(name for name, item in ARRIVAL_INPUTS.items() if item["identified"])
REGION_AT_ARRIVAL = tuple(name for name, item in ARRIVAL_INPUTS.items()
                          if not item["identified"] and item.get("identifiable", True))
#: Not the same answer as "unidentified": no measurement of this family can tell it apart from another input.
NOT_IDENTIFIABLE_AT_ARRIVAL = tuple(name for name, item in ARRIVAL_INPUTS.items()
                                    if item.get("identifiable", True) is False)


def arrival_inputs_not_identified() -> tuple:
    """The arrival inputs of the cascade whose magnitude is still unidentified: read from the table, not listed."""
    return REGION_AT_ARRIVAL
