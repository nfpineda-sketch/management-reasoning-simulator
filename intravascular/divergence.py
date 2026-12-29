"""La REVISIÓN VERSIONADA de la garantía que confunde equivalencia técnica con reproducir al motor heredado.

LO QUE EL ENCARGO PIDE, literal (mandato del 2026-12-29, punto 5): «El motor heredado **no es la verdad
fisiológica**. No calibres el núcleo para imitar un resultado heredado incorrecto.» Y: «Cuando una garantía de
integración existente confunda equivalencia técnica con reproducción de una trayectoria fisiológica heredada,
**prepara su revisión explícita y versionada, conservando las garantías históricas**.»

LA GARANTÍA QUE LA HACE, NOMBRADA. `runtime_shadow._classify` y, encima de ella,
`runtime_shadow_evidence.readiness`, que **bloquea** la preparación de la integración mientras exista una
divergencia entre el núcleo y el motor heredado que el *golden* no declare. Medido (`classify` sobre el `gi_bleed`
real, `test_intravascular_balance_analysis.measured`):

    sbp · dbp · map · hb_g_dl · lactate_mmol_l · respiratory_rate  -> EXPECTED_ARCHITECTURAL_DIVERGENCE   (no bloquea)
    crt_s · hr · V_ml_eq · consciousness_level                     -> PARTIALLY_EXPLAINED_DIVERGENCE      (BLOQUEA)
    spo2 · D · cualquier nombre nuevo                              -> UNEXPECTED_STRUCTURAL_DIVERGENCE    (BLOQUEA)
    pulse_present · rhythm                                         -> SAFETY_CRITICAL_DIVERGENCE          (BLOQUEA)

DÓNDE ESTÁ LA CONFUSIÓN, EXACTAMENTE. Las cuatro categorías que el punto 5 manda distinguir son: invariancia de
casos no afectados · equivalencia técnica entre lectores de una misma fuente · **diferencias fisiológicas
deliberadas y fundamentadas** · regresiones verdaderas. La tercera **no tiene clase**. Los únicos fundamentos que
`_classify` acepta para no bloquear son: que el *golden* ya declarara la diferencia, que la ganancia del mecanismo
valga cero (`PARAMETER_DISABLED`) o que no haya valor (`BOUNDARY`). **Ninguno de ellos es «una persona docente
decidió que esta diferencia es la correcta»**, y el nombre de la clase que no bloquea lo dice: «arquitectónica»,
no «fisiológica». Las dos cantidades centrales de esta línea lo sufren: `V_ml_eq` —el volumen efectivamente
retenido, el corazón del principio aprobado— bloquea, y `spo2` —que C-D3 mantiene deliberadamente inmóvil— bloquea.

QUÉ ES ESTA REVISIÓN, Y QUÉ CONSERVA. Un **lector sucesor**, no un parche. No toca `runtime_shadow`, no lo importa
y no cambia una sola de sus clases: el llamador entrega el clasificador original y todo lo que esta capa no
reclasifica **cae a él literalmente**. Añade **una** clase, `DELIBERATE_PHYSIOLOGICAL_DIFFERENCE`, y la concede
sólo con las **cuatro** condiciones de abajo cumplidas a la vez; cada una muerde sola, probado una a una.

EL REGISTRO ESTÁ VACÍO, Y ES LO HONESTO. Declarar una diferencia es una **decisión docente**: esta capa construye
el mecanismo y no declara ninguna. Con el registro vacío el sucesor devuelve, para toda entrada, exactamente lo
mismo que el clasificador original, y eso se comprueba sobre las catorce variables reales.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Callable, Mapping, Sequence

LAYER_VERSION = "P9-DIVERGENCE-SUCCESSOR-1"
#: El nombre del estado que esta revisión añade, y el único que añade.
DELIBERATE = "DELIBERATE_PHYSIOLOGICAL_DIFFERENCE"

#: La garantía histórica que esta revisión sucede, nombrada y **no modificada**.
PREDECESSOR = {
    "module": "runtime_shadow",
    "function": "_classify / classify",
    "consumer": "runtime_shadow_evidence.readiness",
    "preserved": True,
    "how": ("este módulo no la importa, no la edita y no la envuelve en el sitio: el llamador entrega el "
            "clasificador original y lo que esta capa no reclasifica cae a él literalmente"),
}

#: Las CUATRO categorías del punto 5 del mandato, y qué clase las representa hoy en la garantía histórica.
CATEGORIES = {
    "invariance_of_unaffected_cases": "fuera de este clasificador: lo miden las guardas de invariancia por paciente",
    "technical_equivalence_between_readers_of_one_source": "EXPECTED_ARCHITECTURAL_DIVERGENCE, cuando el golden la declara",
    "deliberate_grounded_physiological_difference": None,          # <- la que no tiene clase
    "true_regression": "UNEXPECTED_STRUCTURAL_DIVERGENCE",
}

#: Qué lee la garantía histórica para decidir. Es la prueba de que una decisión docente no puede alcanzarla: no hay
#: ningún camino por el que entre. Se comprueba contra la fuente real, no se promete aquí.
WHAT_THE_PREDECESSOR_READS = ("the variable name", "the core value (only to detect None)", "the family",
                              "the family's committed golden file", "the profile's gain fields")

#: Los fundamentos que una diferencia declarada puede tener. No hay un tercero: o está publicado, o es una decisión
#: de modelado declarada como tal.
PUBLISHED, DECLARED_MODELLING = "PUBLISHED", "DECLARED_MODELLING"
GROUNDS = (PUBLISHED, DECLARED_MODELLING)

#: Las direcciones que una diferencia declarada puede comprometerse a tener, antes de medirla.
HIGHER, LOWER, UNMOVED = "HIGHER_THAN_LEGACY", "LOWER_THAN_LEGACY", "UNMOVED_WHILE_LEGACY_MOVES"
DIRECTIONS = (HIGHER, LOWER, UNMOVED)

#: Las cuatro condiciones, con el motivo por el que cada una se niega. Cada una muerde sola.
NO_DECISION = "no_faculty_decision_declares_this_difference"
NO_DIRECTION_IN_ADVANCE = "the_direction_was_not_declared_in_advance"
NO_GROUND = "the_difference_has_no_published_or_declared_ground"
NO_REVIEW = "no_faculty_review_of_a_trajectory_carrying_this_difference"
DIRECTION_CONTRADICTED = "the_measured_direction_contradicts_the_declared_one"
CONDITIONS = (NO_DECISION, NO_DIRECTION_IN_ADVANCE, NO_GROUND, NO_REVIEW)


class NotPartOfThisRevision(ValueError):
    """Lo que esta revisión no representa falla cerrado."""


@dataclass(frozen=True)
class DeclaredDifference:
    """Una diferencia fisiológica **deliberada y fundamentada**, con las cuatro cosas que la hacen declarable."""

    family: str
    variable: str
    decision: str          # el identificador de la decisión docente que la declara
    direction: str         # la dirección, comprometida ANTES de medirla
    ground: str            # PUBLISHED o DECLARED_MODELLING
    ground_text: str       # qué dice la publicación, o qué decisión de modelado es
    review: str            # la referencia de la revisión docente de una trayectoria que la lleva

    def __post_init__(self):
        if self.direction not in DIRECTIONS:
            raise NotPartOfThisRevision(f"{self.direction!r} no es una dirección declarable: {DIRECTIONS}")
        if self.ground not in GROUNDS:
            raise NotPartOfThisRevision(f"{self.ground!r} no es un fundamento declarable: {GROUNDS}")
        for name in ("family", "variable", "decision", "ground_text", "review"):
            if not str(getattr(self, name) or "").strip():
                raise NotPartOfThisRevision(f"una diferencia declarada trae su {name}")

    def to_dict(self) -> dict:
        return {"family": self.family, "variable": self.variable, "decision": self.decision,
                "direction": self.direction, "ground": self.ground, "ground_text": self.ground_text,
                "review": self.review}


#: EL REGISTRO. **Vacío**, y así se queda hasta que una decisión docente declare una diferencia. Que el mecanismo
#: funcione se demuestra con un control positivo, no poblándolo.
REGISTER: tuple = ()


def problems(entry: Any) -> tuple:
    """Por qué una entrada NO declara una diferencia. Cada motivo basta por sí solo."""
    if entry is None:
        return (NO_DECISION, NO_DIRECTION_IN_ADVANCE, NO_GROUND, NO_REVIEW)
    row = entry.to_dict() if isinstance(entry, DeclaredDifference) else dict(entry)
    found = []
    if not str(row.get("decision") or "").strip():
        found.append(NO_DECISION)
    if str(row.get("direction") or "") not in DIRECTIONS:
        found.append(NO_DIRECTION_IN_ADVANCE)
    if str(row.get("ground") or "") not in GROUNDS or not str(row.get("ground_text") or "").strip():
        found.append(NO_GROUND)
    if not str(row.get("review") or "").strip():
        found.append(NO_REVIEW)
    return tuple(found)


def measured_direction(core_value: Any, legacy_value: Any, *, tolerance: float = 1e-9) -> str | None:
    """La dirección que los dos números tienen de hecho, para contrastarla con la declarada."""
    for value in (core_value, legacy_value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            return None
    delta = float(core_value) - float(legacy_value)
    if abs(delta) <= tolerance:
        return UNMOVED
    return HIGHER if delta > 0 else LOWER


def classify(variable_name: str, core_value: Any, family: str, *, fallback: Callable,
             register: Sequence = REGISTER, legacy_value: Any = None, arrival_value: Any = None) -> dict:
    """La lectura SUCESORA. Todo lo que no se reclasifica cae al clasificador original, literalmente.

    `fallback` es el clasificador histórico, que el llamador entrega: así este módulo no importa `runtime_shadow`,
    no es un cruce nuevo y la garantía histórica queda exactamente donde está.
    """
    if not callable(fallback):
        raise NotPartOfThisRevision("la revisión sucesora necesita el clasificador original como respaldo")
    entry = next((row for row in register or ()
                  if str(getattr(row, "family", "")) == str(family)
                  and str(getattr(row, "variable", "")) == str(variable_name)), None)
    found = problems(entry)
    contradiction = None
    if not found and entry is not None and legacy_value is not None:
        seen = measured_direction(core_value, legacy_value)
        declared = entry.direction
        if declared == UNMOVED and arrival_value is not None:
            # «no se mueve mientras el heredado sí» se comprueba contra la LLEGADA, que es lo que la frase dice.
            seen = UNMOVED if measured_direction(core_value, arrival_value) == UNMOVED else seen
        if seen is not None and seen != declared:
            contradiction = DIRECTION_CONTRADICTED
    base = fallback(variable_name, core_value, family)
    status, reasons = (base if isinstance(base, tuple) else (base, ()))
    if found or contradiction:
        return {"status": status, "reasons": list(reasons), "successor_applied": False,
                "why_not": list(found) + ([contradiction] if contradiction else []),
                "predecessor_status": status, "layer_version": LAYER_VERSION}
    return {"status": DELIBERATE, "reasons": [entry.decision, entry.ground, entry.review],
            "successor_applied": True, "why_not": [], "predecessor_status": status,
            "declared": entry.to_dict(), "layer_version": LAYER_VERSION}


def succession(*, predecessor_digest: str, predecessor_path: str) -> dict:
    """La sucesión declarada: qué garantía sucede, con su huella, y qué conserva."""
    return {"layer_version": LAYER_VERSION, "successor_of": dict(PREDECESSOR),
            "predecessor_path": predecessor_path, "predecessor_digest": predecessor_digest,
            "predecessor_modified": False,
            "adds_exactly_one_class": DELIBERATE,
            "conditions": list(CONDITIONS), "register_entries": len(REGISTER),
            "register_is_empty": not REGISTER,
            "why_empty": "declarar una diferencia es una decisión docente; esta capa construye el mecanismo",
            "categories": dict(CATEGORIES),
            "what_the_predecessor_reads": list(WHAT_THE_PREDECESSOR_READS)}
