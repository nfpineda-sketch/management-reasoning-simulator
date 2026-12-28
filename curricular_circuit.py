"""El circuito completo, de punta a punta y funcionando: del documento curricular al feedback formativo.

    1 · documento curricular   →  2 · competencia       →  3 · comportamiento observable
    4 · propuesta de caso      →  5 · mecanismos físicos →  6 · encuentro simulado
    7 · Management Trace       →  8 · feedback formativo

QUÉ ES. Una **demostración funcional**: cada paso llama al módulo que ya lo hace y entrega lo que el siguiente
necesita. No reimplementa ninguno y no inventa ninguno. Lo que el circuito aporta es la cadena: que los ocho pasos
se puedan recorrer de una vez, para las dos especialidades, y que donde se detiene se vea por qué.

DÓNDE SE DETIENE, y es a propósito:

  * el paso 4 **se detiene antes de escribir el caso**: generar uno usa un modelo de lenguaje y no está autorizado;
  * el paso 6 usa un encuentro **ya registrado** (el ejemplo sellado), no uno nuevo: crear encuentros para
    residentes no está autorizado y el piloto sigue pospuesto;
  * el paso 8 **nunca es un juicio ni un puntaje**: devuelve evidencia, y una ausencia no se lee como fracaso;
  * para Medicina Interna el circuito **se detiene en el paso 8**, porque su documento no está verificado y la capa
    de lectura rechaza —correctamente— leer la evidencia de un encuentro real con un currículo sin verificar.

LO QUE NO HACE. No habilita nada para residentes, no aprueba ninguna competencia como criterio de evaluación y no
escribe ningún caso.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping

import curricular_behaviors as cb
import curricular_linkage as cl
import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs

MODULE_VERSION = "CURRICULAR_CIRCUIT_V1"
APPROVAL = cb.PROPOSED
STEPS = ("document", "competency", "observable_behavior", "case_proposal", "physiological_mechanisms",
         "simulated_encounter", "management_trace", "formative_feedback")
#: Dónde se detiene cada especialidad y por qué. Se declara antes de recorrer el circuito, no después.
STOPS = MappingProxyType({
    "case_proposal": "generating the case itself uses a language model and is not authorized: the proposal is a "
                     "specification and it stops there",
    "simulated_encounter": "the encounter is one already recorded (the sealed example), not a new one: creating "
                           "encounters for residents is not authorized and the pilot stays postponed",
    "formative_feedback": "a reading, never a judgement or a score, and an absence is never read as failure",
})


class CircuitError(ValueError):
    """Un circuito que no se puede recorrer como está pedido. Falla cerrado; nunca salta un paso."""


def _trace():
    import clinical_trace_example
    return clinical_trace_example


def walk(program_id: str, competency_code: str, *, family: str = "gi_bleed", training_level: int = 2) -> dict:
    """El circuito entero para una competencia. Cada paso trae lo que entrega y de dónde salió."""
    programs = cr.programs()
    if program_id not in programs:
        raise CircuitError(f"{program_id!r} is not a declared programme: {sorted(programs)}")
    program = programs[program_id]
    competency = next((item for item in program["competencies"] if item["code"] == competency_code), None)
    if competency is None:
        raise CircuitError(f"{competency_code!r} is not a competency of {program_id}")
    out: dict = {"module_version": MODULE_VERSION, "program_id": program_id, "steps": {}, "approval": APPROVAL}

    # 1 · el documento curricular
    document = dict(program["document"])
    out["steps"]["document"] = {
        "organization": document.get("organization"), "document": document.get("document"),
        "version": document.get("version"), "document_state": program["document_state"],
        "may_read_evidence": cr.may_read_evidence(program)}

    # 2 · la competencia
    out["steps"]["competency"] = {"code": competency["code"], "label": competency["label"],
                                 "locator": competency.get("locator"),
                                 "training_year": competency.get("training_year")}

    # 3 · el comportamiento observable, con dónde se registra
    linked = cl.link(program)
    rows = [row for row in linked["rows"] if row["competency"] == competency_code]
    if not rows:
        raise CircuitError(f"{competency_code} declares no observable behaviour")
    out["steps"]["observable_behavior"] = [
        {"behavior_id": row["behavior_id"], "behavior": row["behavior"],
         "record_fields": row["record_fields"], "trace_fields": row["trace_fields"],
         "needs_capability": row["needs_capability"]} for row in rows]

    # 4 · la propuesta de caso, que se detiene antes de escribirlo
    proposal = cp.propose(program, competency_code, training_level=training_level, family=family)
    out["steps"]["case_proposal"] = {
        "schema": proposal["schema"], "family": family, "training_level": training_level,
        "behaviors_to_observe": [item["behavior"] for item in proposal["behaviors_to_observe"]],
        "behaviors_that_cannot_be_observed_yet": [item["behavior"] for item in
                                                  proposal["behaviors_that_cannot_be_observed_yet"]],
        "stops_here": STOPS["case_proposal"]}

    # 5 · los mecanismos fisiológicos que ese contexto clínico aporta
    import clinical_cases
    entry = clinical_cases.FAMILIES.get(family)
    if entry is None:
        raise CircuitError(f"{family!r} is not a clinical context this simulator models")
    out["steps"]["physiological_mechanisms"] = {
        "family": family, "label": str(entry.get("label") or family),
        "variants": [variant["id"] for variant in entry.get("variants") or []],
        "definitive_actions_modelled": proposal.get("definitive_actions_modelled"),
        "says": "the mechanisms the family already models; which of them serves this competency is a faculty decision"}

    # 6 · el encuentro simulado: uno ya registrado
    example = _trace()
    events = example.events()
    out["steps"]["simulated_encounter"] = {"events": len(events), "source": "the sealed example encounter",
                                           "stops_here": STOPS["simulated_encounter"]}

    # 7 · el Management Trace
    import clinical_trace as ct
    trace = ct.read(events, profile=example.profile()) if "profile" in ct.read.__code__.co_varnames \
        else ct.read(events)
    out["steps"]["management_trace"] = {"steps": len(trace.get("steps") or []),
                                       "representation": ct.representation(trace).get("representation_id")
                                       if hasattr(ct, "representation") else None}

    # 8 · el feedback formativo, que es una lectura y nunca un juicio
    try:
        # La compuerta puede cerrarse ya al construir el marco de lectura: un programa provisional ni siquiera
        # llega a tener uno, y eso también es el paso 8 diciendo que no.
        framework = cr.framework_for(program, level=competency.get("training_year"))
        import curricular_view as cv
        found = cv.interpret(trace, framework)
        out["steps"]["formative_feedback"] = {
            "read": True, "behaviors_read": len(found.get("behaviors") or found.get("criteria") or []),
            "is_a_judgement": False, "stops_here": STOPS["formative_feedback"]}
    except Exception as error:                                    # noqa: BLE001 - se informa, no se oculta
        out["steps"]["formative_feedback"] = {
            "read": False, "refused_because": str(error),
            "says": ("the reading layer refused, and that is the gate working: a framework whose document was never "
                     "verified may not read a real encounter's evidence")}
    out["completed_steps"] = [name for name in STEPS if name in out["steps"]]
    out["reached_the_end"] = bool(out["steps"]["formative_feedback"].get("read"))
    return out


def every_specialty() -> dict:
    """El circuito para CADA especialidad que el registro sirve, con la misma llamada y el mismo contexto clínico.

    2026-12-28 (`TD-528`): esto se llamaba `both_specialties` y caminaba la declaración **combinada** de Interna y
    Hospital Medicine, que la separación del 2026-12-22 dejó superada: `programs()` ya no la sirve, así que la función
    reventaba con `KeyError` y ninguna especialidad recorría el circuito. Ahora sigue al registro en vez de nombrar un
    identificador, que es lo que la hacía frágil: agregar una especialidad no cuesta tocar esta función.
    """
    salida = {}
    for program_id, program in cr.programs().items():
        competencias = program.get("competencies") or []
        if not competencias:
            continue
        salida[program_id] = walk(program_id, competencias[0]["code"], family="gi_bleed", training_level=2)
    return salida


#: El nombre anterior, conservado porque otros módulos y registros lo nombran. Es la MISMA lectura.
both_specialties = every_specialty
