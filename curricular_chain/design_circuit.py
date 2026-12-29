"""El circuito de DISEÑO, de punta a punta: del documento curricular al diseño del caso.

    1 · documento curricular   →  2 · competencia                        →  3 · comportamiento observable
    4 · oportunidad educativa  →  5 · capacidades fisiológicas necesarias →  6 · diseño del caso

QUÉ ES, Y POR QUÉ NO ES UNA TERCERA VERSIÓN DEL CIRCUITO. Este repositorio ya recorría la cadena curricular de dos
maneras, y las dos siguen donde están porque contestan otra pregunta:

* `curricular_chain.chain` es la cadena de **lectura**: documento, competencia, comportamiento, oportunidad,
  evidencia del Management Trace y retroalimentación, sobre un encuentro que **ya ocurrió**;
* `curricular_circuit.walk` es la **demostración funcional** de ocho pasos, que llega hasta el encuentro sellado,
  su traza y la lectura formativa.

Ésta es la cadena de **diseño**: corre **antes** de que exista ningún caso y contesta una sola pregunta, que las
otras dos no hacen —«¿se puede diseñar un caso que ejercite esta competencia con la fisiología que existe?»—. Cada
paso llama al módulo que ya lo hace y ninguno se reimplementa: los tres primeros son los enlaces de
`curricular_chain`, el cuarto es `curricular_chain.opportunity`, el quinto es
`curricular_chain.physiology_capability` y el sexto es `curricular_chain.candidates.from_competency`.

LA REGLA DURA, que es lo único que esta capa añade. Si la competencia necesita observar algo que en esa familia
**ningún escritor certificado mueve**, el paso 6 **se niega y no llega a llamarse**: no se produce especificación de
caso, ni siquiera una propuesta. En su lugar queda una **entrada del roadmap fisiológico**, que nombra la necesidad
y no elige cómo se cubre. Un caso que simule una capacidad inexistente no se diseña aquí ni a medias.

LO QUE **NO** BLOQUEA, y se dice para que nadie lo confunda con lo anterior: que **nadie haya declarado una
oportunidad educativa** es un hueco **curricular**, no uno de fisiología. Se nombra en su paso y no detiene el
diseño, porque declarar una oportunidad para un caso es una decisión docente y no una consecuencia de que el
mecanismo exista.

LO QUE NO HACE. No escribe ningún caso, no registra nada en el banco, no declara ninguna oportunidad, no aprueba
ningún marco, no concede ninguna etapa, no elige ningún parámetro y no mide: la medición de qué mueve cada familia
**se inyecta**. No importa ningún módulo `test_*` y no llega a `clinical_core`.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

import curricular_chain as cc
from curricular_chain import candidates as cand
from curricular_chain import opportunity as co
from curricular_chain import physiology_capability as pc

VERSION = "CURR8-DESIGN-CIRCUIT-1"

#: Los seis pasos, en el orden del encargo. Los cuatro primeros nombres son **los mismos** que la cadena de lectura
#: ya usa: dos vocabularios para lo mismo serían dos verdades.
DOCUMENT = cc.DOCUMENT
COMPETENCY = cc.COMPETENCY
BEHAVIOR = cc.BEHAVIOR
OPPORTUNITY = cc.OPPORTUNITY
CAPABILITY = "PHYSIOLOGICAL_CAPABILITY"
CASE_DESIGN = "CASE_DESIGN"
STEPS = (DOCUMENT, COMPETENCY, BEHAVIOR, OPPORTUNITY, CAPABILITY, CASE_DESIGN)

#: Los tres estados, importados y no redeclarados, por la misma razón.
PRESENT = cc.PRESENT
MISSING = cc.MISSING
REFUSED = cc.REFUSED
STEP_STATES = cc.LINK_STATES

#: Quién resuelve cada paso. Ninguno lo resuelve este módulo.
RESOLVED_BY = {
    DOCUMENT: "curricular_chain.document_link",
    COMPETENCY: "curricular_chain.competency_link",
    BEHAVIOR: "curricular_chain.behavior_link",
    OPPORTUNITY: "curricular_chain.opportunity.declare",
    CAPABILITY: "curricular_chain.physiology_capability.required_observables + .verdict",
    CASE_DESIGN: "curricular_chain.candidates.from_competency",
}

#: La frase exacta de la regla dura. Se guarda como constante para que la prueba la mida y no la parafrasee.
NO_CASE_ON_A_MISSING_MECHANISM = (
    "no se diseña un caso sobre una capacidad fisiológica que no existe: en esta familia ningún escritor "
    "certificado mueve lo que la competencia necesita observar, así que la necesidad entra en el roadmap "
    "fisiológico y el diseño no ocurre")

#: Por qué una oportunidad sin declarar no detiene el diseño.
OPPORTUNITY_IS_A_CURRICULAR_GAP = (
    "nadie ha declarado una oportunidad educativa para esta competencia: es un hueco curricular, lo pone una "
    "persona docente y no se deduce de que el mecanismo exista. No detiene el diseño y no es un hueco de fisiología")

NOT_A_JUDGMENT = pc.NOT_A_JUDGMENT


class DesignCircuitError(ValueError):
    """Un circuito que no se puede recorrer como está pedido. Falla cerrado; nunca salta un paso."""


def _step(name: str, state: str, *, why: str, **rest: Any) -> dict:
    if name not in STEPS:
        raise DesignCircuitError(f"{name!r} is not a step of this circuit: {list(STEPS)}")
    if state not in STEP_STATES:
        raise DesignCircuitError(f"{state!r} is not a state a step can be in: {list(STEP_STATES)}")
    return {"step": name, "state": state, "why": why, "resolved_by": RESOLVED_BY[name], **rest}


def _an_opportunity(value: Any) -> co.OpportunityDeclaration:
    if isinstance(value, co.OpportunityDeclaration):
        return value
    if isinstance(value, Mapping):
        return co.declare(**dict(value))
    raise co.OpportunityError("una oportunidad se entrega como declaración o como los seis campos; "
                              f"{type(value).__name__} no es ninguna de las dos")


def opportunity_step(competency_code: str, *, declared: Any = None,
                     observables: Sequence[str] = ()) -> dict:
    """El cuarto paso. Sin declaración contesta `MISSING`; **nunca** inventa una oportunidad."""
    if declared is None:
        return _step(OPPORTUNITY, MISSING, why=OPPORTUNITY_IS_A_CURRICULAR_GAP, declared=False,
                     blocks_the_design=False)
    try:
        declaration = _an_opportunity(declared)
    except co.OpportunityError as refused:
        return _step(OPPORTUNITY, REFUSED, why=str(refused), declared=False, blocks_the_design=False,
                     says="la guarda del punto 6 mordió: una declaración sin alternativas es un guion")
    said = declaration.to_dict()
    if str(said.get("competency")) != str(competency_code):
        return _step(OPPORTUNITY, REFUSED, declared=False, blocks_the_design=False,
                     why=(f"la oportunidad declarada es de {said.get('competency')!r} y el circuito recorre "
                          f"{competency_code!r}: una declaración ajena no habla por esta competencia"))
    named = tuple(str(item).strip() for item in said.get("physiological_capabilities") or ())
    known = {str(name) for name in observables}
    return _step(
        OPPORTUNITY, PRESENT, why="declarada con los seis campos, y su guarda contra el guion la aceptó",
        declared=True, blocks_the_design=False, fields=co.FIELDS, declaration=said,
        management_alternatives=len(said.get("management_alternatives") or ()),
        capabilities_named_in_words=named,
        named_in_words_but_not_as_an_observable=tuple(sorted(name for name in named if name not in known)),
        says=("lo que la oportunidad nombra en palabras y lo que el paso 5 mide son dos cosas distintas y se "
              "declaran por separado: el veredicto fisiológico se calcula SÓLO de los observables declarados, "
              "nunca del texto de la oportunidad"))


def capability_step(program: Mapping, competency_code: str, *, family: str, moves: Any = None,
                    published: Mapping | None = None) -> dict:
    """El quinto paso: qué necesita moverse, quién lo dijo y si en esta familia se mueve."""
    requirement = pc.required_observables(program, competency_code, published=published)
    said = pc.verdict(requirement, moves=moves, family=family)
    entry = pc.roadmap_entry(said)
    common = {"requirement": requirement, "verdict": said, "roadmap_entry": entry,
              "declared_by": said.get("declared_by"), "needs": said.get("needs")}
    if said["verdict"] == pc.EXERCISABLE:
        return _step(CAPABILITY, PRESENT, why=said["meaning"], **common)
    if said["verdict"] == pc.NEEDS_CAPABILITY:
        return _step(CAPABILITY, REFUSED, why=said["meaning"], **common)
    return _step(CAPABILITY, MISSING, why=said["meaning"], **common)


def case_design_step(program: Mapping, competency_code: str, *, family: str, capability: Mapping,
                     moves: Any = None, published: Mapping | None = None, training_level: Any = None,
                     alternatives_demonstrated: bool | None = None) -> dict:
    """El sexto paso, y el único con compuerta: **no se llama** si el mecanismo no existe.

    El orden de las negativas importa y no es casual. La **autorización** se mira primero porque es categórica: un
    marco cuyo documento nadie verificó no deriva casos, haya declarado lo que haya declarado. Contestar antes «nadie
    declaró qué necesita moverse» sería cierto y escondería la negativa más fuerte.
    """
    import curricular_registry as registry
    if not registry.may_be_used_for_synthetic_cases(dict(program)):
        return _step(CASE_DESIGN, REFUSED, designed=False, specification=None, roadmap_entry=None,
                     why=(f"{dict(program).get('program_id')}: sin documento verificado y sin decisión docente de "
                          f"alcance de uso no se deriva ningún caso "
                          f"({registry.use_scope_of(dict(program))}, {dict(program).get('document_state')})"),
                     the_route_was_not_called="curricular_chain.candidates.from_competency",
                     says="la compuerta de autorización es categórica y se mira antes que la fisiología")
    if capability["state"] == REFUSED:
        return _step(CASE_DESIGN, REFUSED, why=NO_CASE_ON_A_MISSING_MECHANISM, designed=False,
                     specification=None, roadmap_entry=capability.get("roadmap_entry"),
                     the_route_was_not_called="curricular_chain.candidates.from_competency",
                     says="no se produjo ninguna especificación, ni siquiera una propuesta")
    if capability["state"] == MISSING:
        verdict = dict(capability.get("verdict") or {}).get("verdict")
        lacks = (cand.MISSING_A_DECLARATION if verdict == pc.NOT_DECLARED else cand.MISSING_A_MEASUREMENT)
        return _step(CASE_DESIGN, MISSING, why=cand.MISSING_MEANING[lacks], designed=False, specification=None,
                     missing=(lacks,), roadmap_entry=None,
                     the_route_was_not_called="curricular_chain.candidates.from_competency")
    generator = cand._generator()
    try:
        said = cand.from_competency(program, competency_code, family=family, training_level=training_level,
                                    moves=moves, published=published,
                                    alternatives_demonstrated=alternatives_demonstrated)
    except generator.NotAuthorized as refused:
        return _step(CASE_DESIGN, REFUSED, why=str(refused), designed=False, specification=None,
                     roadmap_entry=None,
                     says="la compuerta de autorización mordió antes que nada: ningún marco sin documento "
                          "verificado y sin decisión docente de alcance de uso deriva un caso")
    state = PRESENT if said["state"] == cand.READY else MISSING
    return _step(CASE_DESIGN, state, designed=False, proposal=said, specification=said.get("specification"),
                 missing=said.get("missing"), roadmap_entry=said.get("roadmap_entry"),
                 why=("la especificación podría escribirse con lo que existe, y nada se escribió"
                      if state == PRESENT else
                      "la especificación no queda lista y lo que falta está nombrado por separado"))


def walk(program: Mapping, competency_code: str, *, family: str, moves: Any = None,
         published: Mapping | None = None, opportunity: Any = None, training_level: Any = None,
         alternatives_demonstrated: bool | None = None) -> dict:
    """El circuito entero para UNA competencia en UNA familia, con dónde se detiene y por qué."""
    program = dict(program or {})
    steps = [cc.document_link(program), cc.competency_link(program, competency_code),
             cc.behavior_link(program, competency_code)]
    for found, name in zip(steps, (DOCUMENT, COMPETENCY, BEHAVIOR)):
        found.setdefault("step", found.get("link", name))
        found["resolved_by"] = RESOLVED_BY[name]
    capability = capability_step(program, competency_code, family=family, moves=moves, published=published)
    steps.append(opportunity_step(competency_code, declared=opportunity,
                                  observables=capability["verdict"].get("needs") or ()))
    steps.append(capability)
    steps.append(case_design_step(program, competency_code, family=family, capability=capability, moves=moves,
                                  published=published, training_level=training_level,
                                  alternatives_demonstrated=alternatives_demonstrated))
    states = {found["step"]: found["state"] for found in steps}
    stopped = next((name for name in STEPS if states.get(name) != PRESENT), None)
    return {
        "schema": "curricular_design_circuit_v1", "version": VERSION,
        "program_id": program.get("program_id"), "document_state": program.get("document_state"),
        "competency": competency_code, "family": family, "training_level": training_level,
        "steps": [found for name in STEPS for found in steps if found["step"] == name],
        "states": states,
        "resolved": sum(1 for name in STEPS if states.get(name) == PRESENT),
        "first_step_not_resolved": stopped,
        "reached_the_design": states.get(CASE_DESIGN) == PRESENT,
        "refused_for_a_missing_mechanism": states.get(CAPABILITY) == REFUSED,
        "roadmap_entry": capability.get("roadmap_entry"),
        "measurement_supplied": moves is not None,
        "case_written": False, "registered_anywhere": False, "reviewed_by_anybody": False,
        "usable_with_residents": False, "approval": cand.NOT_APPROVED,
        "not_a_judgment": NOT_A_JUDGMENT,
        "what_this_is_not": ("Un circuito de diseño. Nada se escribió, nada se registró, ninguna oportunidad se "
                            "declaró para ningún caso del banco y llegar al paso 6 sólo dice que la "
                            "especificación podría escribirse con lo que existe."),
    }


def roadmap(program: Mapping, *, moves_by_family: Mapping, published: Mapping | None = None,
            competencies: Sequence[str] = ()) -> dict:
    """El **registro de las necesidades del roadmap fisiológico** de un programa, agrupadas y sin magnitudes.

    Reutiliza `physiology_capability.bridge` —que es quien cruza— y agrupa sus entradas por familia y observable,
    nombrando qué competencias esperan cada una. Nombrar la necesidad es lo único que hace: **cómo** se mueve un
    observable es una decisión clínica, y esta capa no propone mecanismo, parámetro ni magnitud.
    """
    bridged = pc.bridge(program, moves_by_family=moves_by_family, published=published, competencies=competencies)
    grouped: dict = {}
    for entry in bridged["roadmap_entries"]:
        for observable in entry["observables_no_writer_moves"]:
            key = (str(entry.get("family")), str(observable))
            grouped.setdefault(key, set()).add(str(entry.get("competency")))
    needs = [{"kind": "PHYSIOLOGY_ROADMAP_NEED", "family": family, "observable": observable,
              "competencies_waiting": tuple(sorted(waiting)), "competencies": len(waiting),
              "need": (f"en {family} ningún escritor certificado mueve {observable}, así que lo que esperan "
                       f"{len(waiting)} competencia(s) no puede ocurrir"),
              "not_a_parameter": "esto nombra la necesidad; cómo se mueve es una decisión clínica"}
             for (family, observable), waiting in sorted(grouped.items())]
    return {"schema": "curricular_physiology_roadmap_v1", "version": VERSION,
            "program_id": bridged.get("program_id"), "document_state": bridged.get("document_state"),
            "families": bridged.get("families"), "cells": len(bridged["cells"]),
            "totals": bridged["totals"], "needs": tuple(needs), "need_count": len(needs),
            "entries_before_grouping": len(bridged["roadmap_entries"]),
            "measurement_supplied": bridged.get("measurement_supplied"),
            "not_a_judgment": NOT_A_JUDGMENT,
            "what_this_is_not": ("Un registro de necesidades. No elige ningún mecanismo, no propone ninguna "
                                 "ecuación, no fija ninguna magnitud y no aprueba nada.")}


def what_this_does_not_do() -> tuple:
    return ("no escribe ningún caso y no registra nada en el banco",
            "no diseña un caso sobre una capacidad que no existe: el paso 6 ni siquiera se llama",
            "no declara ninguna oportunidad educativa, y una que falte no es un hueco de fisiología",
            "no mide qué mueve una familia: la medición se inyecta",
            "no infiere del texto de la competencia ni del de la oportunidad qué tiene que moverse",
            "no elige mecanismo, parámetro ni magnitud: nombra la necesidad",
            "no aprueba ningún marco, no concede ninguna etapa y no habilita nada para residentes")
