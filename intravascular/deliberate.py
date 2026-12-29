"""Las ENTRADAS de `V_ml_eq` y `spo2`, preparadas, y las dos mordidas que impiden que la clase tape una regresión.

QUÉ AUTORIZA EL ENCARGO (`C-D14`, resuelta el 2026-12-29), literal: aprobado «el lector sucesor que incorpora
`DELIBERATE_PHYSIOLOGICAL_DIFFERENCE`», y lo que falta: «**Prepara las entradas específicas para `V_ml_eq` y
`spo2`**, con dirección previamente declarada, fundamento y evidencia.» Con dos límites, también literales:

  * «**No reclasifiques automáticamente una divergencia como aceptada simplemente porque su causa matemática esté
    explicada.**»
  * «no permitas que esta categoría **oculte regresiones estructurales o críticas**.»

LA SUCESIÓN, QUE AQUÍ TIENE TRES NIVELES Y CONSERVA LOS TRES
-----------------------------------------------------------
  1. `runtime_shadow._classify` — **la garantía histórica**. No se importa, no se edita, no se envuelve en el sitio.
  2. `intravascular.divergence.classify` — **el primer sucesor** (Fase 9): añade la clase y sus cuatro condiciones.
     Este módulo **no lo edita**: lo llama, le entrega el registro y le deja hacer sus propias comprobaciones.
  3. este módulo — **el segundo sucesor**: trae las dos entradas preparadas y **dos mordidas más**, las que los dos
     límites del encargo exigen. Todo lo que no se concede cae al primer sucesor, que a su vez cae al histórico.

POR QUÉ LAS ENTRADAS ESTÁN **PREPARADAS Y NO CONCEDIDAS**. La cuarta condición del primer sucesor es la referencia
de una **revisión docente** de una trayectoria que lleve la diferencia, y hoy ese número es **cero**: ninguna persona
docente ha revisado ninguna de las diez trayectorias del paquete del balance. Así que las dos entradas se declaran
completas en todo lo que una medición puede dar —dirección comprometida de antemano, fundamento, evidencia, el
mecanismo que explica la brecha y el piso por debajo del cual el residual es ruido— y les falta **exactamente una**
cosa, que es la que no se puede fabricar. Eso **se mide**, no se promete: `problems` sobre cada entrada devuelve
exactamente `no_faculty_review_of_a_trajectory_carrying_this_difference`.

LAS DOS MORDIDAS NUEVAS, Y POR QUÉ CADA UNA ES UNO DE LOS DOS LÍMITES
--------------------------------------------------------------------
  * **Una divergencia crítica de seguridad nunca es deliberada.** Aunque las cinco condiciones anteriores se
    cumplieran, si la garantía histórica dice `SAFETY_CRITICAL_DIVERGENCE` esta capa **no concede**. Es el segundo
    límite, literal, hecho estructura.
  * **El residual que el mecanismo declarado no explica deja la clase sin conceder.** Una entrada no dice «esta
    variable puede diferir»: dice «esta variable difiere **por este mecanismo**, y lo que el mecanismo no explique
    no está declarado». La capa **mide** el residual y, si supera el piso declarado, cae al clasificador anterior.
    Es el primer límite: que la aritmética explique la brecha **no basta**, y además deja de bastar en cuanto
    aparece un mililitro que el mecanismo no explica — que es exactamente la forma que tendría una regresión.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Callable, Sequence

from . import divergence as ivd

LAYER_VERSION = "P10-DELIBERATE-SUCCESSOR-2"
#: La clase no se vuelve a declarar: es la del primer sucesor. Dos nombres serían dos verdades.
DELIBERATE = ivd.DELIBERATE

#: Los predecesores, los dos **conservados**. La cadena se declara entera para que una prueba la recorra.
PREDECESSORS = (
    {"layer": "runtime_shadow._classify / classify", "role": "la garantía histórica", "modified": False,
     "how": "no se importa, no se edita y no se envuelve en el sitio: llega como `fallback` del llamador"},
    {"layer": "intravascular.divergence.classify", "role": "el primer sucesor (Fase 9)", "modified": False,
     "how": "se llama con el registro que esta capa construye; sus cuatro condiciones siguen mordiendo solas"},
)

#: Las clases del clasificador histórico que esta capa **nunca** reclasifica, pase lo que pase.
NEVER_RECLASSIFIED = ("SAFETY_CRITICAL_DIVERGENCE",)

#: Las mordidas que este segundo sucesor añade. Cada una basta por sí sola, probado una a una.
SAFETY_CRITICAL_IS_NEVER_DELIBERATE = "a_safety_critical_divergence_is_never_a_deliberate_difference"
RESIDUAL_BEYOND_THE_MECHANISM = "a_residual_the_declared_mechanism_does_not_explain_remains"
ARITHMETIC_ALONE_IS_NOT_A_GROUND = "the_only_ground_offered_is_that_the_arithmetic_explains_the_gap"
NO_MECHANISM_DECLARED = "the_entry_declares_no_mechanism_that_explains_the_gap"
NO_RESIDUAL_MEASURED = "no_residual_was_measured_against_the_declared_mechanism"
EXTRA_CONDITIONS = (NO_MECHANISM_DECLARED, ARITHMETIC_ALONE_IS_NOT_A_GROUND, NO_RESIDUAL_MEASURED,
                    RESIDUAL_BEYOND_THE_MECHANISM, SAFETY_CRITICAL_IS_NEVER_DELIBERATE)

#: Lo que una entrada NO puede ofrecer como único fundamento. Es el primer límite del encargo, dicho como lista.
ARITHMETIC_ONLY_PHRASES = ("la aritmética lo explica", "the arithmetic explains it", "explained_by_arithmetic",
                           "its mathematical cause is explained", "su causa matemática está explicada")


class NotPartOfThisPreparation(ValueError):
    """Lo que esta preparación no representa falla cerrado; nunca se sustituye por otra cosa."""


@dataclass(frozen=True)
class PreparedEntry:
    """Una entrada **preparada**: todo lo que una medición puede dar, y el hueco de lo que no.

    `review` vacío no es un descuido: es el estado real. Se guarda como texto vacío, y no como una referencia
    inventada, para que `problems` lo cuente como lo que falta.
    """

    family: str
    variable: str
    direction: str                 # comprometida ANTES de medirla; vocabulario del primer sucesor
    ground: str                    # PUBLISHED o DECLARED_MODELLING; no hay un tercero
    ground_text: str
    evidence: str                  # lo medido que la sostiene, con su clase
    mechanism: str                 # QUÉ mecanismo explica la brecha; sin él la entrada no se prepara
    residual_floor: float          # por debajo de esto el residual es ruido, con su justificación
    floor_justification: str
    decision: str                  # la decisión que declara la diferencia
    review: str = ""               # la referencia de una revisión docente de trayectoria: hoy, ninguna

    def __post_init__(self):
        if self.direction not in ivd.DIRECTIONS:
            raise NotPartOfThisPreparation(f"{self.direction!r} no es una dirección declarable: {ivd.DIRECTIONS}")
        if self.ground not in ivd.GROUNDS:
            raise NotPartOfThisPreparation(f"{self.ground!r} no es un fundamento declarable: {ivd.GROUNDS}")
        for name in ("family", "variable", "decision", "ground_text", "evidence", "mechanism", "floor_justification"):
            if not str(getattr(self, name) or "").strip():
                raise NotPartOfThisPreparation(f"una entrada preparada trae su {name}")
        floor = self.residual_floor
        if isinstance(floor, bool) or not isinstance(floor, (int, float)) or not math.isfinite(float(floor)) \
                or float(floor) < 0:
            raise NotPartOfThisPreparation("el piso del residual es un número finito no negativo")

    def as_register_row(self) -> dict:
        """La forma que el PRIMER sucesor lee. Nada se añade ni se rellena: el hueco viaja tal cual."""
        return {"family": self.family, "variable": self.variable, "decision": self.decision,
                "direction": self.direction, "ground": self.ground, "ground_text": self.ground_text,
                "review": self.review}

    def to_dict(self) -> dict:
        row = self.as_register_row()
        row.update({"evidence": self.evidence, "mechanism": self.mechanism,
                    "residual_floor": float(self.residual_floor),
                    "floor_justification": self.floor_justification,
                    "review_is_pending": not str(self.review or "").strip(),
                    "layer_version": LAYER_VERSION})
        return row


#: LA DECISIÓN que declara las dos diferencias, nombrada. Declara el MECANISMO; no sustituye a la revisión docente
#: de una trayectoria, que es otra cosa y hoy no existe.
DECISION = "C-D14 · mandato del 2026-12-29: el lector sucesor y sus entradas específicas"

#: LAS DOS ENTRADAS PREPARADAS. Son exactamente las dos que el encargo nombra, y ninguna más.
PREPARED = (
    PreparedEntry(
        family="gi_bleed", variable="V_ml_eq",
        direction=ivd.HIGHER,
        ground=ivd.DECLARED_MODELLING,
        ground_text=(
            "el núcleo común tiene relleno transcapilar (`PLASMA_REFILL`) y el motor heredado **no lo tiene en "
            "absoluto**: plasma que vuelve del intersticio mientras la circulación está por debajo de la llegada. "
            "Por eso, y sólo por eso, el volumen circulante del núcleo queda POR ENCIMA del que el motor heredado "
            "deduce de su variable `circulation`, y sólo cuando el neto está por debajo de la llegada"),
        evidence=(
            "[MEDIDO] sobre las diez trayectorias y 2 345 minutos: donde el neto nunca baja de la llegada los dos "
            "libros coinciden con una brecha peor de 9,4 × 10⁻¹³ mL-eq; donde baja, la brecha llega a 169,8 mL-eq "
            "y, **restado el relleno, el residual es 2,2 × 10⁻¹¹ mL-eq**. [PUBLICADO] el relleno transcapilar tras "
            "una hemorragia es un fenómeno descrito y es parte del cuadro que esta familia enseña; lo que no tiene "
            "magnitud publicada transferible es su constante de tiempo, que en el núcleo es provisional"),
        mechanism="blood.refill_ml (PLASMA_REFILL): el llamador lo resta antes de medir el residual",
        residual_floor=1e-6,
        floor_justification=(
            "el libro se lleva en mililitros, así que un millonésimo de mililitro es ruido por construcción. El "
            "piso queda **cinco órdenes de magnitud por encima** del residual medido (2,2 × 10⁻¹¹) y seis por "
            "debajo del mililitro: no puede absorber un mililitro de regresión y no se ajustó a la medición"),
        decision=DECISION),
    PreparedEntry(
        family="gi_bleed", variable="spo2",
        direction=ivd.UNMOVED,
        ground=ivd.DECLARED_MODELLING,
        ground_text=(
            "`C-D3`, reafirmada por el punto D3 del mandato: «En GI aislada **no debe existir una caída de "
            "saturación simplemente porque disminuya la hemoglobina**». La inmovilidad de la saturación en esta "
            "familia es **deliberada**: saturación, contenido arterial de oxígeno y entrega tisular están "
            "separados, y la anemia baja el contenido sin tocar la saturación"),
        evidence=(
            "[PUBLICADO] el contenido arterial es `CaO₂ = 1,34 · Hb · SaO₂ + 0,003 · PaO₂`: la saturación no "
            "describe el contenido, y una saturación normal no excluye hipoxia tisular en anemia grave. [MEDIDO] "
            "en las diez trayectorias y 2 345 minutos la brecha de `spo2` entre los dos motores es **exactamente "
            "0,0**: los dos la mantienen en el valor de llegada (97 % y 96 %). De modo que esta entrada **no "
            "desbloquea una divergencia que exista hoy**: protege una inmovilidad que es correcta, y deja de "
            "aplicarse en cuanto alguno de los dos la mueva"),
        mechanism=("ninguno que mueva el valor: la inmovilidad es el mecanismo declarado, y el residual que se mide "
                   "es la distancia del valor del núcleo a su propia llegada"),
        residual_floor=1e-9,
        floor_justification=(
            "la saturación se muestra en enteros, así que cualquier piso por debajo de un punto porcentual es "
            "ruido. Se declara nueve órdenes de magnitud por debajo del punto mostrado para que ni una milésima "
            "de deriva pase inadvertida: si el núcleo empieza a mover la saturación, la entrada deja de conceder"),
        decision=DECISION),
)
PREPARED_BY_KEY = {(row.family, row.variable): row for row in PREPARED}

#: EL REGISTRO CONCEDIDO. **Vacío**, y por una razón medida y no por pudor: a las dos entradas les falta la
#: referencia de una revisión docente de trayectoria, y la lectura humana del paquete del balance está en cero.
GRANTED: tuple = ()


def problems(entry: Any, *, predecessor_status: str | None = None,
             residual: float | None = None) -> tuple:
    """Por qué esta entrada NO concede la clase. Cada motivo basta por sí solo, y los nueve son acumulables.

    Las **cuatro** primeras son las del primer sucesor, que se le delegan y no se reescriben; las demás son las que
    los dos límites del encargo añaden.
    """
    if entry is None:
        return tuple(ivd.problems(None)) + (NO_MECHANISM_DECLARED, NO_RESIDUAL_MEASURED)
    row = entry.to_dict() if isinstance(entry, PreparedEntry) else dict(entry)
    found = list(ivd.problems(entry.as_register_row() if isinstance(entry, PreparedEntry) else row))
    mechanism = str(row.get("mechanism") or "").strip()
    if not mechanism:
        found.append(NO_MECHANISM_DECLARED)
    # El primer límite del encargo, estructural: el MECANISMO no puede ser la aritmética. Se mira el mecanismo
    # declarado —no la longitud del texto— porque es el campo que dice POR QUÉ difieren, y una identidad algebraica
    # no es un porqué. Sin mecanismo, la frase prohibida se busca en el fundamento.
    looked_at = (mechanism or " ".join(str(row.get(name) or "") for name in ("ground_text", "evidence"))).lower()
    if any(phrase in looked_at for phrase in ARITHMETIC_ONLY_PHRASES):
        found.append(ARITHMETIC_ALONE_IS_NOT_A_GROUND)
    if residual is None:
        found.append(NO_RESIDUAL_MEASURED)
    else:
        value = float(residual)
        if not math.isfinite(value) or abs(value) > float(row.get("residual_floor") or 0.0):
            found.append(RESIDUAL_BEYOND_THE_MECHANISM)
    if str(predecessor_status or "") in NEVER_RECLASSIFIED:
        found.append(SAFETY_CRITICAL_IS_NEVER_DELIBERATE)
    return tuple(dict.fromkeys(found))


def classify(variable_name: str, core_value: Any, family: str, *, fallback: Callable,
             entries: Sequence = GRANTED, residual: float | None = None,
             legacy_value: Any = None, arrival_value: Any = None) -> dict:
    """La lectura del SEGUNDO sucesor. Lo que no se concede cae al primero, que cae al histórico.

    `fallback` es el clasificador histórico, que el llamador entrega. `entries` son las entradas **concedidas**: con
    la tupla por omisión —vacía— esta función devuelve, para toda entrada, exactamente lo que devolvería el primer
    sucesor, que a su vez devuelve lo que devuelve el histórico.
    """
    if not callable(fallback):
        raise NotPartOfThisPreparation("el segundo sucesor necesita el clasificador original como respaldo")
    base = fallback(variable_name, core_value, family)
    predecessor_status, _ = (base if isinstance(base, tuple) else (base, ()))
    entry = next((row for row in entries or ()
                  if str(getattr(row, "family", "")) == str(family)
                  and str(getattr(row, "variable", "")) == str(variable_name)), None)
    found = problems(entry, predecessor_status=predecessor_status, residual=residual)
    if found or entry is None:
        first = ivd.classify(variable_name, core_value, family, fallback=fallback,
                             register=(), legacy_value=legacy_value, arrival_value=arrival_value)
        return {"status": first["status"], "reasons": list(first["reasons"]), "successor_applied": False,
                "why_not": list(found) or list(first["why_not"]),
                "predecessor_status": predecessor_status,
                "first_successor_status": first["status"], "layer_version": LAYER_VERSION}
    # Todas las mordidas de esta capa libres: se le entrega la entrada al PRIMER sucesor, que vuelve a comprobar
    # sus cuatro condiciones y su mordida de dirección. Dos capas, no una, y ninguna confía en la otra.
    declared = ivd.DeclaredDifference(
        family=entry.family, variable=entry.variable, decision=entry.decision, direction=entry.direction,
        ground=entry.ground, ground_text=entry.ground_text, review=entry.review)
    first = ivd.classify(variable_name, core_value, family, fallback=fallback, register=(declared,),
                         legacy_value=legacy_value, arrival_value=arrival_value)
    return {"status": first["status"], "reasons": list(first["reasons"]),
            "successor_applied": bool(first["successor_applied"]),
            "why_not": list(first["why_not"]), "predecessor_status": predecessor_status,
            "first_successor_status": first["status"],
            "residual": None if residual is None else float(residual),
            "residual_floor": float(entry.residual_floor), "layer_version": LAYER_VERSION}


def preparation() -> dict:
    """El estado de la preparación: qué trae cada entrada y qué le falta exactamente."""
    rows = {}
    for entry in PREPARED:
        missing = problems(entry, predecessor_status=None, residual=0.0)
        rows[f"{entry.family}:{entry.variable}"] = {
            "entry": entry.to_dict(), "problems_with_a_clean_residual": list(missing),
            "only_the_faculty_review_is_missing": list(missing) == [ivd.NO_REVIEW],
        }
    return {
        "layer_version": LAYER_VERSION,
        "predecessors": [dict(row) for row in PREDECESSORS],
        "adds_no_new_class": DELIBERATE == ivd.DELIBERATE,
        "extra_conditions": list(EXTRA_CONDITIONS),
        "never_reclassified": list(NEVER_RECLASSIFIED),
        "prepared": rows, "prepared_count": len(PREPARED),
        "granted_count": len(GRANTED), "granted_is_empty": not GRANTED,
        "why_nothing_is_granted": ("a las dos entradas les falta la referencia de una revisión docente de una "
                                   "trayectoria que lleve la diferencia, y la lectura humana del paquete del "
                                   "balance está en cero. Es la única condición que una medición no puede dar"),
        "what_granting_would_change": ("que `V_ml_eq` y `spo2` dejen de BLOQUEAR la preparación de la integración, "
                                       "sin cambiar ninguna clase histórica, ningún valor y ninguna fisiología"),
        "what_it_would_not_change": ("nada ejecutable: ningún módulo del repositorio consume este lector, y "
                                     "`COMMON_CORE_RUNTIME_AUTHORITY` no se toca"),
    }
