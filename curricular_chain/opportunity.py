"""La declaración estructurada de una oportunidad educativa, con sus seis campos.

*[2026-12-29, punto 6 del mandato (`TD-602`): «Autorizo incorporar una declaración estructurada de oportunidades
educativas al diseño del caso y a su vinculación curricular. Debe permitir diferenciar: qué competencia pretende
ejercitar el caso; qué situación crea la oportunidad; qué alternativas de manejo son posibles; qué evidencia sería
observable; qué capacidades fisiológicas necesita el caso; qué limitaciones tiene la observación. La oportunidad
puede ser dinámica y aparecer, mantenerse o desaparecer dependiendo del curso del encuentro y de las decisiones del
residente. **No debe depender necesariamente de un deterioro fisiológico.** Prevenir una complicación, mantener
estabilidad, decidir no intervenir y planificar una reevaluación son oportunidades legítimas de razonamiento
clínico. **La declaración curricular tampoco debe convertirse en un guion que fuerce una única trayectoria o una
única respuesta correcta.**»]*

Vive **dentro** de `curricular_chain/`, que es un paquete, para no mover el censo de módulos raíz, y porque la
declaración es parte de la cadena curricular y no de la aplicación.

TRES COSAS QUE ESTA CAPA HACE CUMPLIR, Y NO SÓLO DESCRIBE:

1. **Los seis campos son obligatorios y ninguno admite un relleno vacío.** Una declaración a la que le falte uno,
   o que lo deje en blanco, es un error, no una declaración incompleta que ya sirva.
2. **El estado es dinámico y se calcula, no se escribe.** `ABSENT → AVAILABLE → SUSTAINED → CLOSED` sale del curso
   del encuentro y de lo que el residente decidió, de modo que una oportunidad pueda aparecer, mantenerse o
   desaparecer. **Ningún estado es un juicio ni un puntaje.**
3. **La guarda contra el guion.** Una declaración con **una sola** alternativa de manejo, o que acepte **una sola**
   forma de evidencia, se **rechaza**: eso es exactamente el guion que el mandato prohíbe. Exige al menos dos
   alternativas reales y declara que ninguna es la respuesta correcta.

Y UNA QUE NO HACE: **no declara ninguna oportunidad para ningún caso del banco.** Declararla es una decisión
docente, y hacerlo aquí convertiría una estructura en un currículo escrito.
"""

from __future__ import annotations

import dataclasses
from typing import Mapping, Sequence

VERSION = "CURR6-OPPORTUNITY-1"

#: Los seis campos que el punto 6 pide diferenciar, en su orden.
FIELDS = ("competency", "situation", "management_alternatives", "observable_evidence",
          "physiological_capabilities", "observation_limitations")

#: Los cuatro estados dinámicos. Ninguno es un juicio sobre el residente.
ABSENT = "ABSENT_THE_ENCOUNTER_HAS_NOT_CREATED_IT"
AVAILABLE = "AVAILABLE_THE_SITUATION_EXISTS_AND_THE_RESIDENT_CAN_STILL_ACT"
SUSTAINED = "SUSTAINED_IT_REMAINS_OPEN_ACROSS_MORE_THAN_ONE_STEP"
CLOSED = "CLOSED_THE_COURSE_OR_A_DECISION_ENDED_IT"
STATES = (ABSENT, AVAILABLE, SUSTAINED, CLOSED)

#: Las formas de razonamiento que **no** necesitan un deterioro fisiológico, nombradas por el propio mandato.
WITHOUT_DETERIORATION = ("preventing_a_complication", "maintaining_stability", "deciding_not_to_intervene",
                         "planning_a_reassessment")

NOT_A_SCRIPT = ("ninguna de las alternativas declaradas es la respuesta correcta: la declaración dice qué manejos "
                "son posibles, y el registro guarda cuál eligió el residente y por qué")

NOT_A_SCORE = "ningún estado de la oportunidad es un juicio, una calificación ni un puntaje"


class OpportunityError(ValueError):
    """Una declaración que no cumple los requisitos del punto 6."""


@dataclasses.dataclass(frozen=True)
class OpportunityDeclaration:
    """Los seis campos, más la dinámica. Inmutable: una declaración nueva es otra declaración."""

    competency: str
    situation: str
    management_alternatives: tuple
    observable_evidence: tuple
    physiological_capabilities: tuple
    observation_limitations: tuple
    requires_deterioration: bool = False
    appears_when: str = ""
    closes_when: str = ""

    def __post_init__(self) -> None:
        for field in ("competency", "situation"):
            if not str(getattr(self, field) or "").strip():
                raise OpportunityError(f"el campo `{field}` es obligatorio y no admite un relleno vacío")
        for field in ("management_alternatives", "observable_evidence", "physiological_capabilities",
                      "observation_limitations"):
            value = getattr(self, field)
            if not isinstance(value, tuple) or not value or not all(str(v).strip() for v in value):
                raise OpportunityError(f"el campo `{field}` es obligatorio y no admite entradas vacías")
        # La guarda contra el guion, que es la prohibición explícita del punto 6.
        if len(self.management_alternatives) < 2:
            raise OpportunityError("una sola alternativa de manejo es un guion que fuerza una única trayectoria: "
                                   "el punto 6 lo prohíbe expresamente")
        if len(self.observable_evidence) < 2:
            raise OpportunityError("una sola forma de evidencia observable es un guion que fuerza una única "
                                   "respuesta correcta: el punto 6 lo prohíbe expresamente")

    def state(self, *, situation_present: bool, steps_open: int = 0, closed_by: str = "") -> str:
        """El estado **se calcula** del curso del encuentro: no se escribe en la declaración."""
        if closed_by:
            return CLOSED
        if not situation_present:
            return ABSENT
        return SUSTAINED if steps_open > 1 else AVAILABLE

    def to_dict(self) -> dict:
        data = {field: getattr(self, field) for field in FIELDS}
        data.update({"requires_deterioration": self.requires_deterioration, "appears_when": self.appears_when,
                     "closes_when": self.closes_when, "not_a_script": NOT_A_SCRIPT, "not_a_score": NOT_A_SCORE,
                     "version": VERSION})
        return data


def declare(**fields) -> OpportunityDeclaration:
    """Construye una declaración, comprobando que los seis campos estén."""
    missing = [name for name in FIELDS if name not in fields]
    if missing:
        raise OpportunityError(f"faltan campos obligatorios del punto 6: {', '.join(missing)}")
    return OpportunityDeclaration(**fields)


def declared_for_the_bank() -> dict:
    """**Ninguna.** Declarar una oportunidad para un caso real es una decisión docente."""
    return {"count": 0,
            "why": ("declarar una oportunidad para un caso del banco convertiría esta estructura en un currículo "
                    "escrito, y eso es una decisión docente que nadie ha tomado"),
            "what_exists": "la estructura, su guarda contra el guion y su estado dinámico"}


def what_this_does_not_do() -> tuple:
    return ("no declara ninguna oportunidad para ningún caso del banco",
            "no juzga, no califica y no puntúa: los cuatro estados son del encuentro, no del residente",
            "no elige una respuesta correcta entre las alternativas declaradas",
            "no exige un deterioro fisiológico: prevenir, mantener, no intervenir y reevaluar son legítimas",
            "no toca `clinical_core/`, el lector, la puntuación ni lo que ve el residente")
