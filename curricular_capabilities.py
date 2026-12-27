"""Las dos capacidades que al simulador le faltaban de verdad: la entrega de turno y el contexto de casos recientes.

DE DÓNDE SALEN. La clasificación de huecos (`curricular_gap_kind`) separó los ocho comportamientos no ligados del
marco de Medicina de Urgencia en **seis de vocabulario** —el simulador sí registra dónde estaría la evidencia— y
**dos de mecanismo**: el simulador no produce **entrega de turno** ni **contexto de casos recientes**. Ninguna
palabra de diccionario los cierra; hacen falta las capacidades.

QUÉ SON, con el comportamiento del currículo delante:

    ENTREGA DE TURNO        «Separates the handover interpretation from the underlying observations»
                            Hace falta que el encuentro traiga la interpretación de otra persona clínica, por
                            separado de las observaciones en que se apoya, para que separar una de otra sea
                            observable. Si el encuentro no trae la interpretación, no hay nada que separar.

    CASOS RECIENTES         «Compares the current presentation with the simulated recent-case context»
                            Hace falta que el encuentro declare qué vio esta persona antes, para que comparar la
                            presentación actual con ese contexto sea observable. Es el sustrato del anclaje.

CÓMO ESTÁN HECHAS. Las dos son **declaraciones de datos**: el encuentro las trae, el registro las conserva y la
capa curricular puede leerlas. Ninguna de las dos genera texto, ninguna llama a un modelo y ninguna decide nada.
La interpretación de la entrega y las observaciones en que se apoya viajan **separadas por construcción**: no hay
una forma de guardarlas juntas, porque guardarlas juntas es exactamente el defecto que el comportamiento busca.

LO QUE NO HACEN. No están cableadas a ninguna pantalla: lo que ve el residente no cambia. No aprueban ninguna
competencia como criterio de evaluación. No producen un juicio, y una ausencia no se lee como fracaso.
"""
from __future__ import annotations

import dataclasses
from types import MappingProxyType
from typing import Any, Mapping, Sequence

import curricular_behaviors as cb

MODULE_VERSION = "CURRICULAR_CAPABILITIES_V1"
APPROVAL = cb.PROPOSED
DECISION_REFERENCE = "encargo del 2026-12-20 (mandato de desarrollo continuo), línea 3 punto 1"

HANDOVER = "HANDOVER_AT_ARRIVAL"
RECENT_CASES = "RECENT_CASE_CONTEXT"
CAPABILITIES = (HANDOVER, RECENT_CASES)
#: Qué comportamiento del currículo abre cada capacidad, en las palabras del documento.
OPENS = MappingProxyType({
    HANDOVER: "Separates the handover interpretation from the underlying observations.",
    RECENT_CASES: "Compares the current presentation with the simulated recent-case context.",
})


class CapabilityError(ValueError):
    """Una declaración que esta capacidad no acepta. Falla cerrado; nunca completa un campo."""


@dataclasses.dataclass(frozen=True)
class Handover:
    """Lo que otra persona clínica dijo al entregar el turno, y las observaciones en que se apoyó.

    Los dos van en campos distintos **a propósito**: la interpretación es un juicio ajeno y las observaciones son
    lo que se midió. Un comportamiento que pide separarlas sólo es observable si llegan separadas.
    """

    from_whom: str
    interpretation: str
    observations: tuple
    minutes_before_arrival: int = 0

    def __post_init__(self):
        if not str(self.from_whom or "").strip():
            raise CapabilityError("a handover names who gave it")
        if not str(self.interpretation or "").strip():
            raise CapabilityError("a handover carries the interpretation the other clinician stated")
        observations = tuple(str(item).strip() for item in (self.observations or ()) if str(item).strip())
        if not observations:
            raise CapabilityError("a handover carries the observations the interpretation rests on: an "
                                  "interpretation with nothing under it is not a handover, it is an opinion")
        object.__setattr__(self, "observations", observations)
        if isinstance(self.minutes_before_arrival, bool) or not isinstance(self.minutes_before_arrival, int) \
                or self.minutes_before_arrival < 0:
            raise CapabilityError("the handover happened a whole number of minutes before arrival, or at arrival")

    def as_record(self) -> dict:
        """Lo que el registro conserva. La interpretación NUNCA se mezcla con las observaciones."""
        return {"capability": HANDOVER, "from_whom": self.from_whom,
                "interpretation": self.interpretation, "observations": list(self.observations),
                "minutes_before_arrival": self.minutes_before_arrival,
                "what_this_is_not": ("the interpretation is another clinician's judgement, not an observation, and "
                                     "this record never merges the two"),
                "approval": APPROVAL}


@dataclasses.dataclass(frozen=True)
class RecentCase:
    """Un caso que esta persona vio antes de este encuentro. Es contexto, nunca una conducta suya."""

    case_id: str
    presentation: str
    diagnosis: str
    minutes_before_arrival: int

    def __post_init__(self):
        for name in ("case_id", "presentation", "diagnosis"):
            if not str(getattr(self, name) or "").strip():
                raise CapabilityError(f"a recent case needs its {name}")
        if isinstance(self.minutes_before_arrival, bool) or not isinstance(self.minutes_before_arrival, int) \
                or self.minutes_before_arrival <= 0:
            raise CapabilityError("a recent case happened a whole number of minutes BEFORE this encounter")


@dataclasses.dataclass(frozen=True)
class RecentCaseContext:
    """Lo que esta persona vio antes, en orden. El sustrato del anclaje, y nada más que el sustrato."""

    cases: tuple

    def __post_init__(self):
        cases = tuple(self.cases or ())
        if not cases:
            raise CapabilityError("a recent-case context with no cases is not a context")
        for item in cases:
            if not isinstance(item, RecentCase):
                raise CapabilityError("every item of a recent-case context is a RecentCase")
        object.__setattr__(self, "cases", tuple(sorted(cases, key=lambda item: -item.minutes_before_arrival)))

    def as_record(self) -> dict:
        return {"capability": RECENT_CASES,
                "cases": [dataclasses.asdict(item) for item in self.cases],
                "what_this_is_not": ("what the resident saw before is context the simulator declared. It is never "
                                     "evidence of their conduct, and comparing against it is what the behaviour "
                                     "asks: the comparison is theirs, the context is not"),
                "approval": APPROVAL}


def declared(*, handover: Handover | None = None, recent_cases: RecentCaseContext | None = None) -> dict:
    """Lo que un encuentro declara de estas dos capacidades. Un encuentro puede declarar una, las dos o ninguna."""
    found = {}
    if handover is not None:
        if not isinstance(handover, Handover):
            raise CapabilityError("the handover is a Handover")
        found[HANDOVER] = handover.as_record()
    if recent_cases is not None:
        if not isinstance(recent_cases, RecentCaseContext):
            raise CapabilityError("the recent-case context is a RecentCaseContext")
        found[RECENT_CASES] = recent_cases.as_record()
    return {"module_version": MODULE_VERSION, "declared": found,
            "not_declared": [name for name in CAPABILITIES if name not in found],
            "says": ("a capability an encounter does not declare is NOT a failure of the resident: the behaviour "
                     "that needs it is simply not assessable in that encounter"),
            "approval": APPROVAL}


def for_the_trace(*, handover: Handover | None = None, recent_cases: RecentCaseContext | None = None) -> dict:
    """Las dos capacidades en la forma que el Management Trace consume, y el **cableado funcional** entre las capas.

    POR QUÉ EXISTE ESTA FUNCIÓN. El registro determinista es independiente de especialidad y de currículo
    (FD-MANDATE-06): no puede conocer el nombre de una capacidad curricular. Y estas dos capacidades son, antes que
    nada, **hechos clínicos del encuentro** —alguien entregó el turno; esta persona vio otros casos antes—, así que
    el registro las conserva como contexto y la capa curricular las lee como evidencia. La traducción vive aquí, del
    lado de la capacidad, y no al revés.

    LA SEPARACIÓN SE CONSERVA. La interpretación y las observaciones viajan en claves distintas hasta el registro, y
    `clinical_trace._context` no tiene ningún camino que las junte.

    Un encuentro que no declara una capacidad deja su clave fuera, y el registro la marca `UNKNOWN`: no declarada
    **no** es conducta ausente.
    """
    out: dict = {}
    if handover is not None:
        if not isinstance(handover, Handover):
            raise CapabilityError("the handover is a Handover")
        out["handover"] = {"interpretation": handover.interpretation, "observations": list(handover.observations),
                           "from_whom": handover.from_whom,
                           "minutes_before_arrival": handover.minutes_before_arrival}
    if recent_cases is not None:
        if not isinstance(recent_cases, RecentCaseContext):
            raise CapabilityError("the recent-case context is a RecentCaseContext")
        out["recent_cases"] = [dataclasses.asdict(item) for item in recent_cases.cases]
    return out


#: El camino del registro que sostiene cada capacidad, una vez cableada. Es la vinculación TÉCNICA: que el campo
#: exista y lo lleve el registro. No es aprobación curricular ni validación educativa, que son otras dos decisiones.
TRACE_PATHS = MappingProxyType({
    HANDOVER: ("context.handover.interpretation", "context.handover.observations"),
    RECENT_CASES: ("context.recent_cases",),
})


def opportunity(encounter_capabilities: Mapping, capability: str) -> dict:
    """Si un encuentro ofreció la oportunidad de mostrar el comportamiento que esta capacidad abre.

    Es la pregunta que la capa curricular ya hace para todo lo demás, y la respuesta tiene las mismas cuatro
    salidas: aquí decide sólo entre «hubo oportunidad» y «no evaluable en este encuentro».
    """
    if capability not in CAPABILITIES:
        raise CapabilityError(f"{capability!r} is not one of the two capabilities: {list(CAPABILITIES)}")
    declared_here = dict(dict(encounter_capabilities or {}).get("declared") or {})
    offered = capability in declared_here
    return {"capability": capability, "behavior": OPENS[capability], "offered": offered,
            "state": cb.NOT_ASSESSABLE if not offered else None,
            "says": ("the encounter declared it, so the behaviour is observable in it" if offered else
                     "the encounter declared nothing of the kind, so the behaviour is NOT ASSESSABLE in it, which "
                     "says nothing about the resident"),
            "approval": APPROVAL}
