"""FD-CURR3: las SEIS etapas del uso de un currículo, separadas por el código y no sólo por el documento.

EL ENCARGO. «Mantén diferenciadas seis etapas, que hoy están mezcladas en la práctica y deben quedar separadas y
comprobadas: 1 vinculación técnica de competencias · 2 declaración docente de oportunidades clínicas · 3 revisión
curricular · 4 uso formativo · 5 validación educativa · 6 eventual utilización como instrumento de evaluación.
Ninguna se sigue de la anterior por construcción, y ninguna está concedida. Que el código lo haga imposible, no
sólo el documento.»

CÓMO SE HACE IMPOSIBLE, y son cuatro reglas, no una frase:

1. **Nada está concedido por omisión.** Una escalera recién creada responde «no» a las seis. No hay valor por
   defecto que abra ninguna, y el estado de una etapa no se deriva de nada: se consulta.
2. **Conceder una etapa exige una DECISIÓN que la nombre.** No basta un campo, una bandera ni un estado de
   documento: hace falta un registro con identificador, fecha, quién decide, alcance y la evidencia que esa etapa
   exige. Una decisión que nombra la etapa 4 no abre la 5, aunque la traiga la misma persona el mismo día.
3. **No se salta ninguna.** Conceder la etapa N exige que 1..N-1 estén concedidas. Es lo único que una etapa hereda
   de las anteriores: el permiso para ser considerada, nunca el permiso.
4. **Tener todas las anteriores no concede la siguiente.** Es la regla que el encargo subraya y la que un
   documento no puede garantizar: con 1 a 5 concedidas, la 6 sigue cerrada, y ninguna función de este módulo puede
   abrirla sin su propia decisión.

LA ETAPA 6 NO ES EL FINAL DE UNA ESCALA. Las seis no son grados de una misma cosa: la 4 pregunta si un marco puede
LEERSE junto a un encuentro, y la 6 si puede intervenir en decidir que una competencia se demostró. Son preguntas
distintas y las contesta gente distinta; por eso la 6 no se sigue de la 5 ni de las cinco juntas.

LO QUE ESTE MÓDULO NO HACE. No concede ninguna etapa, no firma nada, no aprueba ningún marco, no declara ninguna
oportunidad, no puntúa y no escribe nada. Las escaleras que construye viven en memoria y mueren con el proceso.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field as _field
from typing import Any, Mapping

import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs

MODULE_VERSION = "CURR3-STAGES-1"

#: Las seis etapas, en su orden. El identificador dice lo que la etapa ES, no un número suelto.
TECHNICAL_BINDING = "S1_TECHNICAL_BINDING_OF_COMPETENCIES"
FACULTY_OPPORTUNITY = "S2_FACULTY_DECLARATION_OF_CLINICAL_OPPORTUNITIES"
CURRICULAR_REVIEW = "S3_CURRICULAR_REVIEW"
FORMATIVE_USE = "S4_FORMATIVE_USE"
EDUCATIONAL_VALIDATION = "S5_EDUCATIONAL_VALIDATION"
ASSESSMENT_INSTRUMENT = "S6_USE_AS_AN_INSTRUMENT_OF_COMPETENCE_ASSESSMENT"
STAGES = (TECHNICAL_BINDING, FACULTY_OPPORTUNITY, CURRICULAR_REVIEW, FORMATIVE_USE, EDUCATIONAL_VALIDATION,
          ASSESSMENT_INSTRUMENT)

#: El estado de una etapa que nadie concedió. Es el único estado que este módulo produce por sí mismo.
NOT_GRANTED = "NOT_GRANTED"
GRANTED = "GRANTED_BY_A_NAMED_DECISION"

#: Qué pregunta cada etapa, quién la contesta, qué evidencia exige su decisión, y qué NO se sigue de ella.
STAGE_MEANING: dict = {
    TECHNICAL_BINDING: {
        "label": "vinculación técnica de competencias",
        "question": "¿Qué campo del registro puede llevar la evidencia de cada comportamiento declarado?",
        "who_answers": "quien construye el puente entre el currículo y el registro; es una pregunta técnica",
        "evidence_required": ("program_id", "behaviors_bound", "behaviors_declared", "gaps_declared"),
        "does_not_imply": ("Que la vinculación sea correcta clínicamente, que el encuentro ofrezca la "
                            "oportunidad, ni que el marco pueda leerse junto a un encuentro."),
        "already_done_by": "curricular_behaviors.bindings_of / curricular_program.build",
    },
    FACULTY_OPPORTUNITY: {
        "label": "declaración docente de oportunidades clínicas",
        "question": "¿Qué encuentro ofrece de verdad la oportunidad de observar esta competencia?",
        "who_answers": "personas docentes, caso por caso",
        "evidence_required": ("program_id", "competency", "case_id", "opportunity"),
        "does_not_imply": ("Que la oportunidad se haya revisado curricularmente, ni que la lectura pueda "
                            "mostrarse a nadie. Una oportunidad declarada no es desempeño observado."),
        "already_done_by": "observation_opportunities.resolve, sobre lo que el caso declaró y se congeló con el encuentro",
    },
    CURRICULAR_REVIEW: {
        "label": "revisión curricular",
        "question": "¿La vinculación y las oportunidades representan lo que el documento oficial pide?",
        "who_answers": "quien responde del programa curricular",
        "evidence_required": ("program_id", "document_state", "reviewed_on", "reviewers"),
        "does_not_imply": ("Que el marco pueda usarse con residentes. Una revisión dice que la lectura "
                            "representa el documento, no qué hacer con ella."),
        "already_done_by": "docs/PHASE3_EM_FRAMEWORK_REVIEW_PACKAGE.md (paquete preparado; revisión no hecha)",
    },
    FORMATIVE_USE: {
        "label": "uso formativo",
        "question": "¿Puede esta lectura mostrarse junto a un encuentro, como evidencia que una persona interpreta?",
        "who_answers": "personas docentes, como decisión del programa",
        "evidence_required": ("program_id", "audience", "when_it_is_shown", "decided_on"),
        "does_not_imply": ("Que la lectura evalúe nada. Es la decisión que el registro ya nombra "
                            "APPROVED_AS_A_FORMATIVE_READING_FRAMEWORK, y no dice si el residente puede ser "
                            "evaluado con ella."),
        "already_done_by": "ninguna: hoy no se muestra ninguna lectura curricular en pantalla",
    },
    EDUCATIONAL_VALIDATION: {
        "label": "validación educativa",
        "question": "¿La lectura mejora de verdad el aprendizaje, medido con residentes reales?",
        "who_answers": "quien conduce el estudio educativo; no es una decisión de producto",
        "evidence_required": ("program_id", "study_design", "cohort", "outcome", "decided_on"),
        "does_not_imply": ("Que la lectura pueda decidir que una competencia se demostró. Que algo enseñe no lo "
                            "convierte en instrumento de medida."),
        "already_done_by": "ninguna: el piloto con residentes está pospuesto",
    },
    ASSESSMENT_INSTRUMENT: {
        "label": "utilización como instrumento de evaluación de competencia",
        "question": "¿Puede esta lectura intervenir en decidir que una competencia se demostró o no?",
        "who_answers": "la institución, con su propia metodología de evaluación",
        "evidence_required": ("program_id", "instrument_properties", "appeal_process", "decided_on", "decided_by"),
        "does_not_imply": ("Nada: es la última, y de ella no se sigue ninguna otra. No se sigue de la 5 ni de "
                            "las cinco anteriores juntas."),
        "already_done_by": "ninguna, y no está prevista",
    },
}

#: Lo que toda decisión necesita, sea de la etapa que sea, además de la evidencia propia de su etapa.
DECISION_FIELDS = ("decision_id", "decided_on", "decided_by", "stage", "scope")

#: La correspondencia con los tres niveles que el registro curricular ya usa. Es una correspondencia, no una
#: equivalencia: los tres niveles no cubren las seis etapas, y eso se nombra.
REGISTRY_CORRESPONDENCE = {
    FORMATIVE_USE: cr.APPROVED_FOR_FORMATIVE_READING,
    ASSESSMENT_INSTRUMENT: cr.APPROVED_AS_ASSESSMENT_INSTRUMENT,
}


class StageError(ValueError):
    """Una concesión que no se puede hacer como está declarada."""


@dataclass(frozen=True)
class Decision:
    """La decisión que nombra UNA etapa. Sin ella no se concede nada, y con ella se concede sólo ésa."""

    stage: str
    decision_id: str
    decided_on: str
    decided_by: str
    scope: str
    evidence: Mapping[str, Any] = _field(default_factory=dict)

    def __post_init__(self):
        if self.stage not in STAGES:
            raise StageError(f"{self.stage!r} no es una de las seis etapas: {STAGES}")
        missing = [name for name in DECISION_FIELDS
                   if name != "stage" and not str(getattr(self, name, "") or "").strip()]
        if missing:
            raise StageError(f"una decisión necesita {', '.join(missing)}")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(self.decided_on)):
            raise StageError("la fecha de una decisión se escribe AAAA-MM-DD")
        needed = STAGE_MEANING[self.stage]["evidence_required"]
        absent = [name for name in needed if not str(dict(self.evidence or {}).get(name) or "").strip()]
        if absent:
            raise StageError(f"{self.stage}: su decisión exige {', '.join(absent)}")


@dataclass(frozen=True)
class Ladder:
    """Qué etapas están concedidas para un programa. Inmutable: conceder devuelve otra escalera.

    Recién creada, responde «no» a las seis. No hay forma de construir una con etapas abiertas sin pasar por una
    decisión que nombre cada una.
    """

    program_id: str = ""
    decisions: tuple = ()

    def granted(self) -> tuple:
        return tuple(stage for stage in STAGES if any(item.stage == stage for item in self.decisions))

    def open(self, stage: str) -> bool:
        """Si esta etapa está concedida. Sólo lo está si una decisión la NOMBRA: nada se deriva de otra etapa."""
        if str(stage) not in STAGES:
            raise StageError(f"{stage!r} no es una de las seis etapas")
        return str(stage) in self.granted()

    def state(self, stage: str) -> str:
        return GRANTED if self.open(stage) else NOT_GRANTED

    def decision_for(self, stage: str) -> Decision | None:
        return next((item for item in self.decisions if item.stage == str(stage)), None)

    def as_dict(self) -> dict:
        return {"schema": "curriculum_stage_ladder_v1", "version": MODULE_VERSION,
                "program_id": self.program_id,
                "stages": {stage: {"state": self.state(stage), "label": STAGE_MEANING[stage]["label"],
                                   "question": STAGE_MEANING[stage]["question"],
                                   "who_answers": STAGE_MEANING[stage]["who_answers"],
                                   "does_not_imply": STAGE_MEANING[stage]["does_not_imply"],
                                   "decision": (None if not self.open(stage)
                                                else {"decision_id": self.decision_for(stage).decision_id,
                                                      "decided_on": self.decision_for(stage).decided_on,
                                                      "decided_by": self.decision_for(stage).decided_by})}
                           for stage in STAGES},
                "granted": list(self.granted()),
                "what_it_is_not": ("Seis preguntas distintas, no seis grados de una. Ninguna se sigue de la "
                                   "anterior, y este módulo no concede ninguna."),
                "approval": cs.NOT_APPROVED}


def ladder_for(program: Mapping | str) -> Ladder:
    """La escalera de un programa, SIEMPRE vacía.

    Es el punto entero de este módulo: la escalera no se lee del programa. Un diccionario de programa con un campo
    ``approval`` puesto a mano -- que es lo que ``curricular_registry.approval_of`` sí lee -- no abre aquí ninguna
    etapa, porque aquí una etapa sólo se abre con una decisión que la nombre.
    """
    program_id = program if isinstance(program, str) else str(dict(program or {}).get("program_id") or "")
    return Ladder(program_id=program_id)


def grant(ladder: Ladder, decision: Decision) -> Ladder:
    """Concede UNA etapa, la que la decisión nombra. Devuelve otra escalera; la de entrada no cambia.

    Se rechaza: una etapa ya concedida, una decisión cuyo alcance no es este programa, y una etapa cuyas
    anteriores no estén concedidas. Tener las anteriores **no** concede ésta: hace falta esta decisión.
    """
    if not isinstance(ladder, Ladder) or not isinstance(decision, Decision):
        raise StageError("se concede una etapa de una escalera con una decisión")
    if ladder.open(decision.stage):
        raise StageError(f"{decision.stage} ya está concedida por {ladder.decision_for(decision.stage).decision_id}")
    if ladder.program_id and str(dict(decision.evidence or {}).get("program_id")) != ladder.program_id:
        raise StageError(f"la decisión nombra el programa {dict(decision.evidence).get('program_id')!r} y la "
                         f"escalera es de {ladder.program_id!r}")
    index = STAGES.index(decision.stage)
    missing = [stage for stage in STAGES[:index] if not ladder.open(stage)]
    if missing:
        raise StageError(f"{decision.stage} no se puede conceder mientras falten {', '.join(missing)}")
    return Ladder(program_id=ladder.program_id, decisions=(*ladder.decisions, decision))


def may_read_formatively(ladder: Ladder) -> bool:
    """Si este marco puede leerse junto a un encuentro. Es la etapa 4, y nada más que la etapa 4."""
    return ladder.open(FORMATIVE_USE)


def may_assess_competence(ladder: Ladder) -> bool:
    """Si puede intervenir en decidir que una competencia se demostró. Es la etapa 6, y sólo la 6: ninguna
    cantidad de etapas anteriores la sustituye."""
    return ladder.open(ASSESSMENT_INSTRUMENT)


# -- lo que se mide ---------------------------------------------------------------------------------------------
def stages_of_the_declared_programs() -> dict:
    """El estado de las seis etapas para cada programa que el repositorio declara hoy. Todas cerradas."""
    found = {}
    for program_id, program in cr.programs().items():
        ladder = ladder_for(program)
        found[program_id] = {
            "document_state": program.get("document_state"),
            "registry_approval": cr.approval_of(program),
            "may_read_evidence": cr.may_read_evidence(program),
            "stages": {stage: ladder.state(stage) for stage in STAGES},
            "granted": list(ladder.granted()),
        }
    return {"schema": "curriculum_stages_today_v1", "programs": found,
            "stages_granted_anywhere": sorted({stage for item in found.values() for stage in item["granted"]}),
            "verdict": ("NO_STAGE_IS_GRANTED_FOR_ANY_DECLARED_PROGRAM"
                        if not any(item["granted"] for item in found.values())
                        else "AT_LEAST_ONE_STAGE_IS_GRANTED")}


def _probe_decision(stage: str, program_id: str = "PROBE") -> Decision:
    """Una decisión de prueba para esa etapa, con exactamente la evidencia que la etapa exige y nada más."""
    evidence = {name: (program_id if name == "program_id" else f"probe::{name}")
                for name in STAGE_MEANING[stage]["evidence_required"]}
    return Decision(stage=stage, decision_id=f"PROBE-{STAGES.index(stage) + 1}", decided_on="2026-12-22",
                    decided_by="probe", scope=program_id, evidence=evidence)


def no_stage_follows_from_the_previous() -> dict:
    """La regla 4, medida: con 1..N-1 concedidas, ¿la N sigue cerrada?

    Para cada etapa a partir de la segunda se concede todo lo anterior y se comprueba que ella no se abrió. Y el
    control de la otra dirección: con su propia decisión, se abre -- si no se abriera nunca, la medición no diría
    nada sobre la implicación.
    """
    rows = []
    for index, stage in enumerate(STAGES):
        ladder = ladder_for("PROBE")
        for earlier in STAGES[:index]:
            ladder = grant(ladder, _probe_decision(earlier))
        before = ladder.open(stage)
        after = grant(ladder, _probe_decision(stage)).open(stage)
        rows.append({"stage": stage, "previous_stages_granted": list(STAGES[:index]),
                     "open_with_only_the_previous_ones": before,
                     "open_with_its_own_decision": after})
    return {"schema": "curriculum_stage_implication_v1", "stages": rows,
            "no_stage_opened_without_its_decision": not any(item["open_with_only_the_previous_ones"] for item in rows),
            "every_stage_opens_with_its_own_decision": all(item["open_with_its_own_decision"] for item in rows),
            "what_it_proves": ("Que la escalera no infiere: tener todo lo anterior deja la etapa cerrada, y sólo "
                               "su propia decisión la abre. Las dos mitades hacen falta.")}


def skipping_is_refused() -> dict:
    """La regla 3, medida: conceder una etapa sin las anteriores se rechaza, y se dice cuáles faltan."""
    rows = []
    for index, stage in enumerate(STAGES):
        if not index:
            continue
        try:
            grant(ladder_for("PROBE"), _probe_decision(stage))
            rows.append({"stage": stage, "refused": False, "reason": None})
        except StageError as refused:
            rows.append({"stage": stage, "refused": True, "reason": str(refused)})
    return {"schema": "curriculum_stage_skipping_v1", "attempts": rows,
            "every_skip_refused": all(item["refused"] for item in rows)}


def a_declaration_cannot_buy_a_stage() -> dict:
    """La regla 2, medida en el sitio donde más dolía: un diccionario de programa con la aprobación puesta a mano.

    **Reconciliado el 2026-12-22 (FD-CURR4-05, cierra `TD-251`).** Hasta entonces había dos respuestas a una sola
    pregunta: la ESCALERA dejaba las seis etapas en `NOT_GRANTED` -- no se lee del programa -- y
    ``curricular_registry.approval_of`` leía el campo ``approval`` del propio diccionario y **sí** devolvía la
    aprobación. Hoy el registro exige la DECISIÓN que concede el nivel, con los mismos cinco campos que esta
    escalera exige de una y la evidencia que su etapa pide, de modo que el mismo diccionario falsificado obtiene
    `NOT_APPROVED_FOR_ASSESSMENT` por las dos rutas.

    Se miden las dos mitades, porque sin la segunda «las dos rutas coinciden» podría querer decir que el registro
    no concede nunca nada: con una decisión **bien formada** para ese mismo programa, el registro sí la honra, y la
    escalera sigue sin abrir ninguna etapa, que es su propio punto.
    """
    forged = {"program_id": "FORGED", "document_state": cp.VERIFIED,
              "approval": cr.APPROVED_AS_ASSESSMENT_INSTRUMENT, "competencies": [], "behaviors": 0, "bound": 0}
    ladder = ladder_for(forged)
    # El control en la otra dirección: la misma reclamación, con su decisión completa.
    decided = {**forged, "approval_decision": {
        "decision_id": "PROBE-REGISTRY", "decided_on": "2026-12-22", "decided_by": "probe", "scope": "FORGED",
        "grants": cr.APPROVED_AS_ASSESSMENT_INSTRUMENT,
        "evidence": {name: f"probe::{name}" if name != "program_id" else "FORGED"
                     for name in cr.APPROVAL_DECISION_EVIDENCE[cr.APPROVED_AS_ASSESSMENT_INSTRUMENT]}}}
    decided_ladder = ladder_for(decided)
    return {
        "schema": "curriculum_stage_forgery_v1",
        "forged_program": {key: forged[key] for key in ("program_id", "document_state", "approval")},
        "ladder_stages": {stage: ladder.state(stage) for stage in STAGES},
        "ladder_opens_nothing": not ladder.granted(),
        "registry_approval_of_the_forged_dict": cr.approval_of(forged),
        "registry_may_assess_competence": cr.may_assess_competence(forged),
        "registry_refusal": cr.why_not_approved(forged),
        "with_a_well_formed_decision": {
            "registry_approval": cr.approval_of(decided),
            "registry_may_assess_competence": cr.may_assess_competence(decided),
            "ladder_opens_nothing": not decided_ladder.granted(),
            "what_it_proves": ("Que la coincidencia no es que el registro no conceda nunca: con la decisión "
                                "completa la honra, y la escalera sigue exigiendo la suya."),
        },
        "finding": ("LADDER_REFUSES_A_FORGED_DECLARATION_AND_THE_REGISTRY_FIELD_DOES_NOT"
                    if not ladder.granted() and cr.may_assess_competence(forged)
                    else "BOTH_ROUTES_AGREE"),
        "what_it_means": ("Las dos rutas exigen hoy lo mismo: una decisión que nombre lo que concede, con fecha, "
                           "quién, alcance y la evidencia propia. Un diccionario con un campo puesto no compra ni "
                           "una etapa ni un nivel."),
    }


def the_development_scope_is_not_a_stage() -> dict:
    """La autorización de uso formativo de desarrollo del 2026-12-22, medida contra las seis etapas.

    Es la pregunta que el encargo obliga a contestar sin inflar nada: la decisión docente autoriza el marco de
    Urgencia para **desarrollo formativo, casos sintéticos y demostraciones docentes**, y dice de sí misma que no
    es aprobación como instrumento de evaluación sumativa. Eso **no** es la etapa 4 de esta escalera, que pregunta
    si una lectura puede mostrarse junto a un encuentro, y por eso no abre ninguna: las seis siguen `NOT_GRANTED`.

    Se dice además qué le faltaría a la etapa 4 si alguien quisiera concederla, leído de la escalera y no inventado.
    """
    program = cr.emergency_medicine()
    ladder = ladder_for(program)
    index = STAGES.index(FORMATIVE_USE)
    return {
        "schema": "curriculum_development_scope_v1",
        "program_id": program["program_id"],
        "use_scope": cr.use_scope_of(program),
        "use_decision": cr.use_decision_of(program),
        "stages": {stage: ladder.state(stage) for stage in STAGES},
        "stages_granted": list(ladder.granted()),
        "it_is_not_stage_four_because": (
            "La etapa 4 pregunta si esta lectura puede mostrarse junto a un encuentro como evidencia que una "
            "persona interpreta. La decisión de hoy autoriza trabajo de desarrollo con el marco -- derivar casos "
            "sintéticos y demostrarlos a personas docentes -- y su público excluye a los residentes. Son dos "
            "preguntas, y conceder la segunda con la primera sería justamente lo que la regla 4 prohíbe."),
        "what_stage_four_would_still_need": {
            "stages_missing_before_it": list(STAGES[:index]),
            "its_own_evidence": list(STAGE_MEANING[FORMATIVE_USE]["evidence_required"]),
            "today": {stage: {"state": ladder.state(stage),
                              "already_done_by": STAGE_MEANING[stage]["already_done_by"]}
                      for stage in STAGES[:index + 1]},
        },
        "assessment_instrument": {"state": ladder.state(ASSESSMENT_INSTRUMENT),
                                  "refused_in_the_decisions_own_words": (
                                      dict(cr.use_decision_of(program) or {}).get("as_worded")),
                                  "registry_level": cr.approval_of(program),
                                  "may_assess_competence": cr.may_assess_competence(program)},
        "granted_by_this_module": [],
    }


def registry_evidence_matches_the_ladder() -> dict:
    """Que los dos vocabularios piden la MISMA evidencia donde se corresponden, medido y no afirmado.

    El registro exige, para cada uno de sus dos niveles, la evidencia de la etapa correspondiente menos los campos
    que allí ya son campos de la decisión (``decided_on``, ``decided_by``). Si una de las dos listas cambiara sin la
    otra, esto deja de cuadrar y una prueba lo dice.
    """
    rows = {}
    for stage, level in REGISTRY_CORRESPONDENCE.items():
        expected = tuple(name for name in STAGE_MEANING[stage]["evidence_required"]
                         if name not in DECISION_FIELDS)
        rows[stage] = {"registry_level": level,
                       "ladder_evidence": list(STAGE_MEANING[stage]["evidence_required"]),
                       "registry_evidence": list(cr.APPROVAL_DECISION_EVIDENCE[level]),
                       "expected_from_the_ladder": list(expected),
                       "agree": tuple(cr.APPROVAL_DECISION_EVIDENCE[level]) == expected}
    return {"schema": "curriculum_stage_registry_evidence_v1", "stages": rows,
            "every_correspondence_agrees": all(item["agree"] for item in rows.values()),
            "decision_fields": {"ladder": list(DECISION_FIELDS),
                                "registry": list(cr.APPROVAL_DECISION_FIELDS)}}


def stage_two_today() -> dict:
    """La etapa 2, medida sobre lo que el banco de casos declara hoy. Se reutiliza la medición ya publicada."""
    import case_specification as spec
    program = cr.emergency_medicine()
    found = spec._declared_opportunities(program)
    return {"schema": "curriculum_stage_two_today_v1", "program_id": program["program_id"],
            "declared_opportunities": found,
            "stage_two_state": NOT_GRANTED,
            "note": ("La etapa 2 no es sólo una decisión: necesita que algún caso declare la oportunidad de alguna "
                      "competencia del programa. Hoy los dos vocabularios no se encuentran en ningún código.")}


def report() -> dict:
    """Las cuatro reglas y el estado de hoy, en una llamada, sin modelo, aleatoriedad ni reloj."""
    return {
        "schema": "curriculum_stage_ladder_report_v1", "version": MODULE_VERSION,
        "stages": {stage: STAGE_MEANING[stage] for stage in STAGES},
        "today": stages_of_the_declared_programs(),
        "rule_2_a_declaration_cannot_buy_a_stage": a_declaration_cannot_buy_a_stage(),
        "rule_3_no_skipping": skipping_is_refused(),
        "rule_4_no_stage_follows_from_the_previous": no_stage_follows_from_the_previous(),
        "stage_two_today": stage_two_today(),
        # 2026-12-22: la autorización de uso de desarrollo, y los dos vocabularios reconciliados
        "development_scope": the_development_scope_is_not_a_stage(),
        "registry_evidence": registry_evidence_matches_the_ladder(),
        "registry_correspondence": {
            "mapping": REGISTRY_CORRESPONDENCE,
            "stages_the_registry_has_no_level_for": [stage for stage in STAGES
                                                     if stage not in REGISTRY_CORRESPONDENCE],
            "note": ("Los tres niveles del registro cubren dos de las seis etapas. Las otras cuatro no tienen "
                      "nivel propio allí, y por eso la escalera no es un renombre del registro."),
        },
        "deterministic": {"model_calls": 0, "random": False, "clock": False},
        "granted_by_this_module": [],
        "usable_with_residents": False,
        "approval": cs.NOT_APPROVED,
    }
