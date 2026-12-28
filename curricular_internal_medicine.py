"""Marco CANDIDATO de Medicina Interna / Hospital Medicine, con la preparación separada de la verificación.

TRES COSAS DISTINTAS, y el encargo pidió no mezclarlas:

    1 · PREPARACIÓN DEL MARCO      lo que este módulo hace: estructurar competencias, niveles, comportamientos
                                   observables, contextos clínicos y capacidades requeridas, **en las palabras de
                                   este repositorio**, para que haya algo concreto sobre lo que mapear;
    2 · VERIFICACIÓN DOCUMENTAL    abrir el documento oficial y escribir enfrente el código, la etiqueta exacta y
                                   la página de cada competencia. **No está hecha**, y no se puede hacer desde
                                   aquí: los dos sitios oficiales están bloqueados por la política de red de esta
                                   sesión (HTTP 403 del proxy, `connect_rejected`, comprobado el 2026-12-20);
    3 · APROBACIÓN DOCENTE         decidir que estas competencias son criterio de lectura formativa o de
                                   evaluación. **No está concedida**, y son dos decisiones distintas.

POR QUÉ NO SE CITA NINGÚN DOCUMENTO. Porque no se pudo abrir ninguno. Cada competencia de abajo lleva **la palabra
de este repositorio** y un hueco explícito para el código y la localización oficiales. Lo que NO se hace es inventar
una cita: un marco que dijera «PC-2, página 7» sin haber abierto el PDF sería peor que no tener marco.

CÓMO SE ENTREGA CUANDO EL DOCUMENTO ESTÉ. Por `curricular_intake`: este módulo emite la plantilla ya rellena con
todo lo que el simulador aporta, y a la persona que verifique le quedan los tres campos de la verificación y las
localizaciones. El marco sigue siendo `PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM` hasta entonces, y por tanto
**no puede leer la evidencia de ningún encuentro real**.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping

import curricular_behaviors as cb
import curricular_capabilities as caps
import curricular_intake as ci

MODULE_VERSION = "CURRICULAR_INTERNAL_MEDICINE_CANDIDATE_V1"
PROGRAM_ID = "INTERNAL_HOSPITAL_MEDICINE"
APPROVAL = cb.PROPOSED
DOCUMENT_STATE = ci.PROVISIONAL
#: El estado de la obtención, con la evidencia de por qué.
DOCUMENT_ACCESS = MappingProxyType({
    "attempted_on": "2026-12-20",
    "hosts": ("www.acgme.org", "www.royalcollege.ca"),
    "result": "connect_rejected, HTTP 403 from this session's network proxy",
    "means": "the official documents cannot be obtained from this session. A person with the PDF, or an allowed "
             "host that officially serves the same file, is what unblocks it",
    "delivery_path": "curricular_intake: a JSON declaration a person fills in after opening the document",
})
#: Niveles de formación. Interna usa cinco, a diferencia de los tres que este repositorio ya tiene para Urgencia;
#: el número se declara como estructura a verificar, no como cita.
TRAINING_LEVELS = (1, 2, 3, 4, 5)
LEVELS_NEED_VERIFICATION = ("how many levels the official document declares and what each one says: this "
                            "repository assumes five by structure and has verified none")

#: El marco candidato. Cada competencia lleva:
#:   * `our_wording`: la palabra de ESTE repositorio, nunca una cita;
#:   * `official_code` y `locator`: vacíos a propósito, para quien verifique;
#:   * `behaviors`: lo que el simulador puede registrar hoy, con el campo donde lo registra;
#:   * `needs_capability`: la capacidad del simulador que hace falta, si hace falta alguna.
COMPETENCIES: tuple = (
    MappingProxyType({
        "our_wording": "Builds and revises a problem representation for an undifferentiated medical admission",
        "official_code": "", "locator": "", "training_year": 1,
        "behaviors": (
            "States the working model before acting, and what it leaves unresolved.",
            "Keeps consequential alternatives in consideration using clinical evidence."),
        "needs_capability": None}),
    MappingProxyType({
        "our_wording": "Manages a patient whose condition changes over an admission",
        "official_code": "", "locator": "", "training_year": 2,
        "behaviors": (
            "Names the management priority when the patient's state changes.",
            "States what they expect of the action before the response is known.",
            "Specifies what will be reassessed and when."),
        "needs_capability": None}),
    MappingProxyType({
        "our_wording": "Integrates several observations rather than a single number",
        "official_code": "", "locator": "", "training_year": 2,
        "behaviors": (
            "Integrates several circulatory observations rather than the pressure alone.",
            "Compares the observed response with the explanation that was given."),
        "needs_capability": None}),
    MappingProxyType({
        "our_wording": "Takes over the care of a patient from another clinician",
        "official_code": "", "locator": "", "training_year": 1,
        "behaviors": (
            "Separates the handover interpretation from the underlying observations.",),
        "needs_capability": caps.HANDOVER}),
    MappingProxyType({
        "our_wording": "Recognises when a recent case is shaping the current one",
        "official_code": "", "locator": "", "training_year": 3,
        "behaviors": (
            "Compares the current presentation with the simulated recent-case context.",),
        "needs_capability": caps.RECENT_CASES}),
    MappingProxyType({
        "our_wording": "Distinguishes stabilising a patient from resolving their problem",
        "official_code": "", "locator": "", "training_year": 3,
        "behaviors": (
            "Distinguishes an immediate response from resolution of the patient's needs.",
            "Checks remaining abnormalities and states what could recur."),
        "needs_capability": None}),
)


class InternalMedicineError(ValueError):
    """Algo que este marco candidato no puede declarar. Falla cerrado."""


def clinical_contexts() -> list:
    """Los contextos que el simulador modela y que una admisión médica podría usar. Cuál sirve es decisión docente."""
    import clinical_cases
    return sorted(clinical_cases.FAMILIES)


def framework() -> dict:
    """El marco candidato entero, con lo que aporta el simulador y lo que falta por verificar."""
    rows = []
    for competency in COMPETENCIES:
        behaviors = []
        for text in competency["behaviors"]:
            paths, phrases = cb.match(text)
            # 2026-12-28 (`TD-530`): `bound` leia TODA ruta casada, contexto incluido, el mismo defecto que
            # `curricular_gap_kind.classify` tenia. Desde `CT-2` el registro lleva material que el encuentro entrega
            # --el traspaso, el contexto de caso reciente-- y ese material no es evidencia de CONDUCTA: `bindings_of`
            # ya lo separa y esto no. La consecuencia, medida: este marco pasaba a decir 11 de 11 ligados donde el
            # censo declara 2 huecos, y los dos huecos que desaparecian eran justo esos. Se lee lo mismo que
            # `bindings_of`: el contexto se reporta aparte y no liga.
            evidencia = [path for path in paths if not cb._is_context(path)]
            contexto = [path for path in paths if cb._is_context(path)]
            behaviors.append({"behavior": text, "records_in": list(evidencia), "matched_phrases": list(phrases),
                              "context_only": list(contexto),
                              "bound": bool(evidencia),
                              "needs_capability": competency["needs_capability"]})
        rows.append({**{key: competency[key] for key in ("our_wording", "official_code", "locator",
                                                         "training_year")},
                     "behaviors": behaviors,
                     "needs_capability": competency["needs_capability"],
                     "verification_pending": ["official_code", "locator", "the document's own wording"]})
    behaviors = [item for row in rows for item in row["behaviors"]]
    return {
        "module_version": MODULE_VERSION, "program_id": PROGRAM_ID, "document_state": DOCUMENT_STATE,
        "document_access": dict(DOCUMENT_ACCESS), "training_levels": list(TRAINING_LEVELS),
        "levels_need_verification": LEVELS_NEED_VERIFICATION,
        "competencies": rows, "behaviors": len(behaviors),
        "bound": len([item for item in behaviors if item["bound"]]),
        "need_a_capability": sorted({item["needs_capability"] for item in behaviors if item["needs_capability"]}),
        "clinical_contexts": clinical_contexts(),
        "required_simulator_capabilities": {name: caps.OPENS[name] for name in caps.CAPABILITIES},
        "can_read_real_evidence": False,
        "what_is_separated": {
            "1_preparation": "done here: structure, behaviours, contexts and capabilities, in this repository's words",
            "2_documentary_verification": "NOT done: the official hosts are blocked from this session",
            "3_faculty_approval": "NOT granted, and formative reading and assessment are two distinct decisions"},
        "approval": APPROVAL,
    }


def intake_template() -> dict:
    """La plantilla de `curricular_intake`, rellena con todo salvo lo que una persona tiene que verificar.

    Se devuelve con `document_state` provisional a propósito: tal como está, la puerta la acepta y el marco sigue
    sin poder leer evidencia. Cuando la persona rellene los tres campos de la verificación y lo declare
    `VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT`, la misma puerta lo aceptará como fuente.
    """
    said = framework()
    return {
        "program_id": PROGRAM_ID,
        "document_state": ci.PROVISIONAL,
        "document": {
            "organization": "(to be supplied: the organization whose document was opened)",
            "document": "(to be supplied: the document's title)",
            "version": "(to be supplied: the version on the COVER, not the file name)",
            "url": "(to be supplied)",
            "verified_on": "(to be supplied: YYYY-MM-DD)",
            "verified_by": "(to be supplied: who opened it)",
            "specialty": "internal_hospital_medicine",
            "page_convention": "(to be supplied: e.g. the PDF's printed numbering, 1-based)"},
        "competencies": [
            {"code": row["official_code"] or f"(to be supplied for: {row['our_wording']})",
             "label": row["our_wording"],
             "locator": row["locator"] or "(to be supplied: page / section)",
             "training_year": row["training_year"],
             "behaviors": [{"behavior": item["behavior"], "locator": "(to be supplied: page / section)"}
                           for item in row["behaviors"]]}
            for row in said["competencies"]],
        "what_is_left_to_a_person": ["the three verification fields", "every competency's official code",
                                     "every locator", "the document's own wording for each behaviour"],
    }
