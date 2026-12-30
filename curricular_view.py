"""FD-MANDATE-06: the CURRICULAR layer that reads a Management Trace and never writes one.

WHY IT IS SEPARATE. A trace says what happened in an encounter: the state, what could be seen, what the resident
expressed, what was ordered, what followed, when. A curriculum says what is worth looking at: a competency, a
milestone, an objective, a training stage, a rotation. The two change for different reasons and at different
speeds, and one encounter is read by several curricula at once -- Emergency Medicine and Internal Medicine, a
residency framework and a rotation's own goals. So the trace carries no criterion, and this layer adds none to it:

    the SAME trace, read from TWO frameworks, is the same record both times. Nothing here edits it.

WHAT A READING IS. For each criterion of a framework, the steps of the trace whose declared fields carry evidence,
with the evidence itself and where it came from. Nothing else:

* it does NOT say the criterion was met or missed. That is a judgment, and a person makes it;
* it does NOT score, rank, total or weight anything;
* it does NOT read an absence as a failure: ``NOT_EXPRESSED`` is what the resident did not say, ``UNKNOWN`` is what
  the runtime did not record, and a step the SIMULATOR decided carries a limitation and is reported as unreadable.

WHAT A FRAMEWORK IS. A declaration: an id, a label, and the criteria, each naming the trace fields it reads. Adding
a specialty is adding one of these -- no change to the trace, to the encounter, or to this module.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field as _frozen_field
from typing import Any, Mapping, Sequence

import clinical_trace as ct

VERSION = "CV-1"
SCHEMA = "curricular_view_v1"

#: What a reading says about a criterion. There is no third value and no judgment among them.
EVIDENCE_PRESENT = "EVIDENCE_IN_THIS_RECORD"
NO_EVIDENCE = "NO_EVIDENCE_IN_THIS_RECORD"
#: Reported apart: here the simulator, not the resident, decided what happened.
UNREADABLE = "THE_SIMULATOR_DECIDED_THIS_STEP"

#: The step fields a criterion may name. A path is read with dots; a list is read through.
#: 2026-12-28 (`CT-4`): `framing_use` entra como leíble y va **aparte** de `context`. Es lo que el residente hizo con
#: el material, no el material: un criterio que nombre `context.handover.interpretation` lee lo que otro clínico
#: concluyó, y uno que nombre `framing_use.handover_impression.words` lee lo que esta persona dijo de ello.
#: 2026-12-30 (`CT-5`): entran `observed_by_resident` y `non_intervention`, las otras dos capturas del encuentro, por
#: la misma razon que entro `framing_use`: son palabras del residente y van APARTE de lo que el encuentro produjo. Un
#: criterio que nombre `observed.changes` lee lo que el simulador midio; uno que nombre
#: `observed_by_resident.words` lee lo que esta persona dijo que vio. Que esten disponibles no declara ninguna
#: oportunidad ni cierra ningun hueco: eso lo decide una declaracion docente, no esta lista.
READABLE = ("state_before", "state_after", "available_information", "context", "framing_use", "observed_by_resident",
            "non_intervention", "priority", "reasoning",
            "action", "expected_by_resident", "expected_by_model", "observed", "reassessment", "links")


#: 2026-12-30: las rutas de una captura que **no** son evidencia de nadie, excluidas por su nombre y con su razón.
#: No son campos vacíos ni ausencias: son texto fijo del módulo o metadatos de la propia captura, y un criterio que
#: los nombrara quedaría `OBSERVED` por una constante que siempre está. Lo que se excluye es esto y nada más: las
#: palabras del residente, el minuto en que las escribió y a qué decisión se refieren siguen disponibles.
NOT_EVIDENCE_OF_ANYONE = {
    "observed_by_resident.answers": "es el texto de la pregunta, no la respuesta",
    "non_intervention.answers": "es el texto de la pregunta, no la respuesta",
    "non_intervention.is_not": "es la leyenda fija de lo que esa casilla no significa",
    "observed_by_resident.stands_in_place_of": "dice qué lectura ajena sustituye la casilla, no qué dijo nadie",
}
#: Asimetría declarada, no un olvido: `framing_use.handover_impression.answers` y su pareja son también el texto de
#: una pregunta, y **siguen disponibles** porque entraron con `CT-4` y retirarlas cambiaría un conteo ya publicado por
#: una razón que es un criterio y no un defecto. Ninguna entrada del léxico las nombra. Unificarlo es una decisión
#: docente pendiente, y se deja a la vista en vez de resolverla en silencio.
THE_FRAMING_QUESTION_TEXT_STAYS = ("framing_use.handover_impression.answers", "framing_use.recent_case_context.answers")


def _paths_of_a_step() -> frozenset:
    """Every path a criterion may name, taken from a REAL step of this version of the record -- not from a list
    kept by hand, which would drift. A typo in a declaration must fail when the framework is declared, not read as
    "no evidence in this record", which is indistinguishable from a real absence."""
    import clinical_trace as trace
    sample = trace.read([{"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 1,
                          "learner_input": "x", "reasoning": {}, "state_before": {"observable": {"sbp": 1}},
                          "state_after": {"observable": {"sbp": 1}}}])["steps"][0]
    found = set()

    def walk(value, path=""):
        if isinstance(value, Mapping):
            if path:
                found.add(path)
            if set(value) >= {"value", "provenance"}:
                return                                   # a leaf field: its own keys are not paths
            for key, item in value.items():
                walk(item, f"{path}.{key}" if path else str(key))

    walk(sample)
    return frozenset(path for path in found
                     if path.split(".")[0] in READABLE and path not in NOT_EVIDENCE_OF_ANYONE)


#: Computed once, from the record itself.
STEP_PATHS = _paths_of_a_step()


class CurricularViewError(ValueError):
    """A framework or a trace that cannot be read as declared."""


@dataclass(frozen=True)
class Criterion:
    """One thing a curriculum looks at, and the trace fields where its evidence can be."""

    id: str
    label: str
    question: str
    reads: Sequence[str]

    def __post_init__(self):
        for path in self.reads:
            if str(path) not in STEP_PATHS:
                raise CurricularViewError(f"{self.id}: {path!r} is not a field of a trace step")


@dataclass(frozen=True)
class Framework:
    """A curriculum's declaration. It owns its criteria; the trace owns the facts.

    ``source`` is where the criteria come from -- the official document, its version, the training stage, the
    rotation -- recorded as given and never inferred. ``not_yet_readable`` is what that curriculum asks for and
    this record cannot carry: it is listed apart from the criteria on purpose, because a behavior nothing can
    observe is NOT a behavior that was absent (FD-CT-14).
    """

    id: str
    label: str
    criteria: Sequence[Criterion]
    specialty: str = "unspecified"
    note: str = ""
    source: Mapping[str, Any] = _frozen_field(default_factory=dict)
    not_yet_readable: Sequence[Mapping] = ()


def _at(step: Mapping, path: str) -> Any:
    value: Any = step
    for part in str(path).split("."):
        if not isinstance(value, Mapping) or part not in value:
            return None
        value = value[part]
    return value


#: Why a declared field carries no evidence. The record keeps these apart and so does this layer: collapsing them
#: into one empty cell is how "the runtime did not record it" becomes "the resident did not do it".
NOT_EXPRESSED = "THE_RESIDENT_DID_NOT_EXPRESS_IT"
NOT_RECORDED = "THE_RUNTIME_DID_NOT_RECORD_IT"
OBSERVED_AND_EMPTY = "THE_ENCOUNTER_RECORDED_IT_AND_IT_IS_EMPTY"
NO_SUCH_FIELD = "THIS_RECORD_HAS_NO_SUCH_FIELD"


def _nothing(value: Any) -> bool:
    return value in (None, ct.NOT_EXPRESSED, ct.NOT_RECORDED, [], {}, "")


def _absence(item: Mapping) -> str:
    """Which absence this is, from the field's own provenance -- never a conduct."""
    if item.get("value") == ct.NOT_EXPRESSED:
        return NOT_EXPRESSED
    if item.get("provenance") == ct.UNKNOWN or item.get("value") == ct.NOT_RECORDED:
        return NOT_RECORDED
    return OBSERVED_AND_EMPTY


def _mark(path: str, item: Mapping) -> dict:
    """One field as evidence, with everything that decides how to read it: its provenance and, for the resident's
    own slots, HOW the words reached the record (`composed` is the application's phrasing, not theirs)."""
    found = {"path": path, "value": copy.deepcopy(item.get("value")), "provenance": item.get("provenance")}
    for key in ("how", "how_label", "own_words"):
        if item.get(key) is not None:
            found[key] = item[key]
    return found


def _evidence(step: Mapping, path: str) -> tuple:
    """(evidence, absence) for that path of this step. Exactly one of the two is ever set."""
    value = _at(step, path)
    if not isinstance(value, Mapping):
        return None, {"path": path, "absence": NO_SUCH_FIELD}
    if set(value) >= {"value", "provenance"}:
        if _nothing(value.get("value")):
            return None, {"path": path, "absence": _absence(value)}
        return _mark(path, value), None
    # a group of fields (``reasoning``, ``available_information``, ...): read each one that carries something, and
    # say of each one that carries nothing WHICH absence it is
    carried, missing = {}, []
    for name, item in value.items():
        if not (isinstance(item, Mapping) and set(item) >= {"value", "provenance"}):
            continue
        if _nothing(item.get("value")):
            missing.append({"path": f"{path}.{name}", "absence": _absence(item)})
        else:
            carried[name] = _mark(f"{path}.{name}", item)
    if carried:
        return {"path": path, "value": carried, "provenance": "MIXED"}, None
    return None, {"path": path, "absence": NOT_RECORDED if not missing else missing[0]["absence"],
                  "fields": missing}


def _limited(step: Mapping) -> list:
    """Dónde decidió el SIMULADOR, en este paso. Nada se descarta en silencio.

    Antes esto leía sólo los elementos con forma de registro y su clave ``kind``, de modo que una limitación anotada
    como texto —que es como la vía del control de la fuente las nombra— quedaba **invisible**: el paso se leía como
    si nada automático hubiera pasado en él, que es justo la confusión que esta capa existe para impedir. Ahora
    acepta las dos formas y, ante cualquier otra, la conserva tal cual: una limitación que no se entiende se muestra,
    nunca se traga.
    """
    value = (step.get("limitations") or {}).get("value")
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    found = []
    for item in value:
        if isinstance(item, Mapping):
            found.append(item.get("kind") if item.get("kind") is not None else str(dict(item)))
        elif isinstance(item, str):
            found.append(item)
        else:
            found.append(repr(item))
    return found


def interpret(trace: Mapping, framework: Framework) -> dict:
    """Read one trace from one framework. The trace is not modified, copied into the result, or judged.

    A framework whose own source says its document was never verified is REFUSED here, not only where it was
    declared: a reading of a real encounter against an unverified curriculum is the one thing a declaration must
    not be able to buy by taking another route (FD-CT-21).
    """
    if dict(framework.source or {}).get("may_read_evidence") is False:
        raise CurricularViewError(
            f"{framework.id}: its curricular document was not verified, so it may not read an encounter's evidence")
    problems = ct.problems(trace)
    if problems:
        raise CurricularViewError("; ".join(problems))
    steps = list(trace.get("steps") or ())
    criteria = []
    for criterion in framework.criteria:
        found, absent = [], []
        for step in steps:
            read = [_evidence(step, path) for path in criterion.reads]
            items = [item for item, _ in read if item]
            gaps = [gap for _, gap in read if gap]
            minute = (step.get("decision_minute") or {}).get("value")
            if items:
                found.append({"step": step["n"], "minute": minute, "evidence": items,
                              "limitations": _limited(step)})
            if gaps:
                absent.append({"step": step["n"], "minute": minute, "absences": gaps,
                               "limitations": _limited(step)})
        criteria.append({
            "criterion_id": criterion.id, "label": criterion.label, "question": criterion.question,
            "reads": list(criterion.reads),
            "status": EVIDENCE_PRESENT if found else NO_EVIDENCE,
            "steps": found,
            # WHY a field carried nothing, step by step: the three absences of the record stay apart here too
            "absences": absent,
            "steps_where_the_simulator_decided": [step["n"] for step in steps if _limited(step)],
        })
    body = {
        "schema": SCHEMA, "version": VERSION,
        "framework": {"id": framework.id, "label": framework.label, "specialty": framework.specialty,
                      "note": framework.note, "criteria": [item.id for item in framework.criteria],
                      # where the criteria come from, and what this curriculum asks for that no record can carry
                      "source": copy.deepcopy(dict(framework.source or {})),
                      "not_yet_readable": [dict(item) for item in framework.not_yet_readable or ()]},
        "trace": {"schema": trace.get("schema"), "version": trace.get("version"),
                  "trace_digest": trace.get("trace_digest"), "turns": len(steps)},
        "criteria": criteria,
        "what_this_is_not": ("A reading, never a judgment: no criterion here is met or missed, nothing is scored, "
                             "and an absence is not a failure. A person judges, with this evidence in front of them."),
    }
    body["view_digest"] = ct.digest(body)
    return body


def readings(trace: Mapping, frameworks: Sequence[Framework]) -> dict:
    """The same trace read from several frameworks at once. Each reading stands alone; the trace is one."""
    out = {framework.id: interpret(trace, framework) for framework in frameworks}
    if len({view["trace"]["trace_digest"] for view in out.values()}) > 1:   # not an assert: -O removes those
        raise CurricularViewError("one trace cannot have two digests")
    return out


# -- two declarations, to show that the trace does not belong to either of them ------------------------------------
#: An emergency-medicine reading: what was recognised, what was decided first, and whether the course was watched.
EMERGENCY_MEDICINE = Framework(
    id="EM_RESUSCITATION_V1", label="Emergency medicine · initial resuscitation", specialty="emergency_medicine",
    note="An example declaration. Its criteria are this framework's, not the trace's.",
    criteria=(
        Criterion("EM1", "Problem representation", "Did the resident state what they were facing?",
                  ("reasoning.problem_representation",)),
        Criterion("EM2", "Priority under time pressure", "Did the resident say what had to come first?",
                  ("priority",)),
        Criterion("EM3", "Action and its execution", "What was ordered, and what became of each order?",
                  ("action.orders", "action.execution_status")),
        Criterion("EM4", "Stated expectation", "Did the resident say what they expected the action to do?",
                  ("expected_by_resident",)),
        Criterion("EM5", "Reassessment", "Did the resident name what they would reassess, and when?",
                  ("reassessment.resident", "reassessment.timing")),
        Criterion("EM6", "Response read against the plan", "What did the encounter show after the action?",
                  ("observed.changes", "observed.events")),
    ))

#: An internal-medicine reading of the SAME record: the reasoning, the information used and the continuity.
INTERNAL_MEDICINE = Framework(
    id="IM_WARD_V1", label="Internal medicine · reasoning and continuity", specialty="internal_medicine",
    note="An example declaration. It reads the same trace from its own criteria, and changes nothing in it.",
    criteria=(
        Criterion("IM1", "Clinical reasoning expressed", "What reasoning did the resident put in words?",
                  ("reasoning.problem_representation", "reasoning.rationale")),
        Criterion("IM2", "Information used", "What was available to the resident when they decided?",
                  ("available_information",)),
        Criterion("IM3", "Diagnostic and therapeutic decisions", "What was decided, and with what fate?",
                  ("action.orders",)),
        Criterion("IM4", "Expectation against observation",
                  "Did the resident state an expectation, and what did the encounter then show?",
                  ("expected_by_resident", "observed.changes")),
        Criterion("IM5", "Continuity of the plan", "What did the resident say they would preserve or hand over?",
                  ("reasoning.preservation_goal", "reassessment.resident")),
    ))

FRAMEWORKS = (EMERGENCY_MEDICINE, INTERNAL_MEDICINE)
