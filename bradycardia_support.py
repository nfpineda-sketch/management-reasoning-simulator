"""Atropine and transcutaneous pacing for the block an inferior infarct makes.

Faculty decision 5 of 2026-09-21, from the full bank review. The complete
atrioventricular block appeared on its own at forty-five minutes and the
resident had nothing to offer: neither drug existed. The decision was explicit
about what the case must teach, so the model keeps three things apart:

  * **where the block is.** A nodal block, which is what an inferior infarct
    makes, may respond to atropine, and may not. An infranodal block does not:
    the atrial rate rises and the ventricle ignores it. And a case that
    declares no structural block has no such place to read at all, which is a
    third state and not a third location (C-D20, 2026-12-30).
  * **electrical capture and mechanical capture.** Choosing a rate is not
    pacing. The output current has to reach this patient's threshold, and the
    resident still has to confirm a pulse and a pressure, not a monitor trace.
  * **the rate is not the whole shock.** Restoring the rate gives back the
    output the bradycardia was costing, and nothing else. The infarcting
    ventricle, the right ventricle and the owed reperfusion all remain.
"""

ATROPINE_DOSE_MG = 1.0
ATROPINE_MAX_MG = 3.0             # beyond this the drug is not the answer
ATROPINE_MIN_INTERVAL_MIN = 3     # the interval the guideline repeats it at
NODAL_FIRST_DOSE_BEATS = 18.0     # what a first dose buys in a nodal block
NODAL_DOSE_DECAY = .55            # each further dose buys less than the last
ATROPINE_TAU_MIN = 12.0           # and what it bought fades

PACING_DEFAULT_THRESHOLD_MA = 70  # this patient's capture threshold
PACING_MIN_RATE = 30
PACING_MAX_RATE = 100
PACING_MAX_MA = 200
# Fraction of the lost rate that pacing gives back as forward flow. Pacing an
# ischaemic ventricle is not the same as its own organized beat.
PACING_OUTPUT_EFFICIENCY = .85
# Pressure the block costs, at the full loss of rate, and gives back when the
# rate returns. It is the bradycardia's share of the low output, not the shock.
SBP_PER_LOST_RATE = 34.0


#: The three states a spec can be in about a STRUCTURAL block, and the difference between the last two is
#: material: a case that declares ``block: False`` is not a case that says nothing. Decision C-D20 of
#: 2026-12-30 -- "do not use a structural-block location as if a block existed when the case declares there
#: is none" -- turns on exactly that distinction, and reading a missing key as a denial would strip the
#: inferior infarct of the block it earns through its own course (``av_block_at``), which is the one case
#: that must keep it.
BLOCK_DECLARED = "STRUCTURAL_BLOCK_DECLARED"
BLOCK_DECLARED_ABSENT = "STRUCTURAL_BLOCK_DECLARED_ABSENT"
BLOCK_NOT_DECLARED = "STRUCTURAL_BLOCK_NOT_DECLARED"
#: What ``location`` answers where the case declares there is no structural block. It is not a place: it
#: says that there is no structural block whose place could be read. Nothing downstream treats it as nodal,
#: so the rate and the pressure of such a case do not move -- what moves is the reason they do not.
NO_STRUCTURAL_BLOCK = "no_structural_block_declared"


def structural_block_declaration(spec):
    """What THIS spec declares about a structural block: declared, declared absent, or not declared at all.

    The absence of a declaration is not a denial (the same rule the potassium already follows: an undeclared
    value is not a normal value). A coronary spec carries no ``block`` key at all -- its block arrives
    through the course, at ``av_block_at`` -- so it reads as not declared and keeps its behaviour exactly.
    """
    spec = spec or {}
    if "block" not in spec:
        return BLOCK_NOT_DECLARED
    return BLOCK_DECLARED if bool(spec.get("block")) else BLOCK_DECLARED_ABSENT


def location(spec):
    """Where the block sits, from the case's own coronary declaration.

    Where the case declares there is NO structural block, the declared location is not read: a location
    describes where a structural block sits, and a case that declares none has no such location (C-D20).
    """
    if structural_block_declaration(spec) == BLOCK_DECLARED_ABSENT:
        return NO_STRUCTURAL_BLOCK
    declared = str((spec or {}).get("av_block_location") or "").strip().lower()
    if declared in {"nodal", "infranodal"}:
        return declared
    # An inferior occlusion takes the AV node; anything else that blocks is
    # below it until a case says otherwise.
    return "nodal" if (spec or {}).get("territory") == "inferior" else "infranodal"


def atropine_reason(f, spec):
    """Why the atropine contributes what it contributes, as a reason and never as a number.

    Three answers, and the third is new: a bradycardia that declares no structural block contributes
    nothing because this module has no magnitude for what atropine does to it -- NODAL_FIRST_DOSE_BEATS was
    decided for the nodal block an inferior infarct makes (faculty decision 5 of 2026-09-21) and carries no
    warrant outside it. What atropine buys in a drug-induced or metabolic bradycardia is an OPEN clinical
    decision, not a zero this module measured.
    """
    state = structural_block_declaration(spec)
    if state == BLOCK_DECLARED_ABSENT:
        return "NO_MAGNITUDE_FOR_A_BRADYCARDIA_WITHOUT_A_DECLARED_STRUCTURAL_BLOCK"
    if location(spec) == "nodal":
        return "NODAL_BLOCK_ANSWERS_ATROPINE"
    return "INFRANODAL_BLOCK_DOES_NOT_ANSWER_ATROPINE"


def atropine_gain(f, spec):
    """Beats the atropine still contributes, after its decay."""
    if location(spec) != "nodal":
        return 0.0
    gain = 0.0
    for given in f.get("atropine_doses", ()):
        beats = NODAL_FIRST_DOSE_BEATS * (NODAL_DOSE_DECAY ** given["index"])
        elapsed = max(0.0, f["elapsed"] - given["at"])
        gain += beats * (ATROPINE_TAU_MIN / (ATROPINE_TAU_MIN + elapsed))
    return gain


def atropine_total_mg(f):
    return sum(given["dose_mg"] for given in f.get("atropine_doses", ()))


def capturing(f):
    """True when the pacer's output reaches this patient's threshold."""
    return bool(f.get("pacing_rate")) and float(f.get("pacing_ma") or 0) >= float(
        f.get("pacing_threshold_ma") or PACING_DEFAULT_THRESHOLD_MA)


def effective_rate(f, spec, escape_rate):
    """The ventricular rate the monitor shows under the block."""
    if capturing(f):
        return float(f["pacing_rate"])
    return escape_rate + atropine_gain(f, spec)


def rhythm(f):
    if not f.get("pacing_rate"):
        return "Complete AV block"
    return ("Paced rhythm, capture confirmed" if capturing(f)
            else "Pacing spikes without capture, underlying complete AV block")


def pressure_penalty(f, spec, escape_rate, baseline_rate):
    """How much systolic pressure the lost rate is still costing."""
    rate = effective_rate(f, spec, escape_rate)
    if capturing(f):
        rate = escape_rate + (rate - escape_rate) * PACING_OUTPUT_EFFICIENCY
    baseline = max(1.0, float(baseline_rate or 60))
    shortfall = max(0.0, min(1.0, (baseline - rate) / baseline))
    return SBP_PER_LOST_RATE * shortfall
