"""La hipoglucemia, consolidada sobre el MISMO núcleo: el sustrato cerebral de la Enmienda 5, ejercitado por fin.

POR QUÉ ESTA FAMILIA Y POR QUÉ AHORA. `clinical_core/cerebral_substrate.py` —la Enmienda 5— escribe de sí mismo para
qué existe: *«el núcleo lee la entrega de oxígeno … no lee SUSTRATO. Un cerebro privado de glucosa con presión,
saturación, hemoglobina y lactato normales es un cuadro que el núcleo no puede producir hoy, y la tercera familia
clínica (hipoglucemia) está construida exactamente sobre ese cuadro»*. Los tres campos que la enmienda añade siguen
`UNSET` y, medido en el ciclo anterior, **el canal de glucosa no se mueve en ninguna de las diez corridas publicadas**:
el lector existe y su entrada es estructuralmente inmóvil. Esta familia es la que la mueve.

DE DÓNDE SALEN LAS MAGNITUDES, que es la pregunta que decide si esto es fisiología o invención. De la **tabla ya
aprobada por docencia** para la sala (`docs/HYPOGLYCEMIA_MAGNITUDES.md`, decisión docente del 2026-09-20): la caída
espontánea, la caída con sulfonilurea, el rendimiento de la dextrosa por gramo y su tasa máxima de administración. Lo
**provisional** aquí no son los números —ya están aprobados para la sala— sino **reutilizarlos dentro del núcleo
común**, que es una decisión de modelado distinta y se marca como tal.

QUÉ ES NUEVO Y QUÉ NO:

* **el canal es del núcleo** (`Channel.GLUCOSE`, C11, con sus propios límites `(15, 350)` ya ADOPTADOS). Ningún módulo
  del núcleo lo escribe hoy; estos escritores viven **fuera** del núcleo y usan su interfaz de provenance
  (`ChannelDelta`), igual que `runtime_tone_support` usa la del soporte vasoconstrictor;
* **el lector es del núcleo** (`cerebral_substrate.substrate_burden` y `combine_reversible`), y lo nombra el perfil;
* **la escala observable es del núcleo** (`systemic_consciousness.category_index`): ningún corte se mueve.

LO QUE **NO** HACE. No edita `clinical_core/`. No elige mapeo, ganancia ni regla: declara **candidatos** y mide cuáles
son distinguibles sobre estos pacientes. No registra la familia en la sombra. No toca ninguna pantalla ni autoridad.
"""
from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass
from typing import Mapping, Sequence

from clinical_core import acs_reference as ar
from clinical_core import cerebral_substrate as cs
from clinical_core.integration import Contribution, Contributor, register
from clinical_core.provenance import ChannelDelta, SourceKind
from clinical_core.state import Channel, CoreInvariantError

import runtime_shadow_families as fam
from . import arrival

FAMILY = "hypoglycemia"
#: Los tres casos del banco. Los tres se anclan: ninguno es rechazado por el arribo.
CASES = ("hypoglycemia_28m", "hypoglycemia_76f", "hypoglycemia_54m_thiamine")

# -- Las magnitudes, con su procedencia ----------------------------------------------------------------------------

#: La tabla aprobada de la sala, citada con la ruta de donde sale. Ninguna de estas cifras se elige aquí.
ROOM_APPROVED = {
    "spontaneous_fall_mg_dl_per_min": (0.08, "docs/HYPOGLYCEMIA_MAGNITUDES.md, decisión docente 2026-09-20: "
                                             "«Caída espontánea: −0.08 mg/dL por minuto»"),
    "sulfonylurea_fall_mg_dl_per_min": (0.6, "la misma tabla: «−0.6 con sulfonilurea»; la causa la decide "
                                             "`glucose_rescue._own`: `bool(case[\"recurrence_risk\"])`"),
    "dextrose_mg_dl_per_gram": (4.0, "la misma tabla: «Dextrosa IV: +4 mg/dL por gramo»"),
    "dextrose_grams_per_min": (10.0, "la misma tabla: «hasta 10 g por minuto»"),
    "room_alert_threshold_mg_dl": (70.0, "la misma tabla: «Estado mental por glucosa: ≥ 70 alerta»"),
    "room_drowsy_threshold_mg_dl": (45.0, "la misma tabla: «≥ 45 somnoliento»"),
    "room_obtunded_threshold_mg_dl": (25.0, "la misma tabla: «≥ 25 obnubilado, bajo eso sin respuesta»"),
}
#: Lo provisional NO son los números: es reutilizarlos dentro del núcleo común.
PROVISIONAL = "PROVISIONAL_REUSE_OF_A_ROOM_APPROVED_MAGNITUDE_INSIDE_THE_COMMON_CORE"
PROVISIONAL_GROUNDING = {
    "what_is_approved": "the magnitudes themselves, for the ROOM, by the faculty decision of 2026-09-20",
    "what_is_provisional": "reusing them as the magnitudes of a COMMON-CORE writer. The room applies them to its own "
                           "glucose variable with its own step-function reading of consciousness; the core applies "
                           "them to Channel.GLUCOSE and reads consciousness as a burden that integrates over time. "
                           "Same numbers, different readers: that the first is approved does not approve the second",
    "alternative_considered": "deriving a core-specific fall and yield from the cases' authored arrivals, which would "
                              "invent two magnitudes where the repository already holds two approved ones and would "
                              "make the two engines disagree for a reason nobody chose",
    "sensitivity": "measured over three witnesses of each magnitude (see WITNESSES), which the harness reports",
    "falsifier": "a faculty reviewer finds that the glucose course of a case in the core differs materially from the "
                 "course the room shows for the same orders",
}
#: Testigos de sensibilidad: la mitad, la aprobada y el doble de cada magnitud. Ninguno elegido; el central ES la
#: aprobada, de modo que el testigo central reproduce exactamente la tabla de la sala.
WITNESS_NAMES = ("LOW", "CENTER_REFERENCE", "HIGH")


def witnesses(name: str) -> dict:
    if name not in WITNESS_NAMES:
        raise CoreInvariantError(f"los testigos son {list(WITNESS_NAMES)}, no {name!r}")
    scale = {"LOW": 0.5, "CENTER_REFERENCE": 1.0, "HIGH": 2.0}[name]
    return {"fall_scale": scale, "yield_scale": scale,
            "spontaneous_fall_mg_dl_per_min": ROOM_APPROVED["spontaneous_fall_mg_dl_per_min"][0] * scale,
            "sulfonylurea_fall_mg_dl_per_min": ROOM_APPROVED["sulfonylurea_fall_mg_dl_per_min"][0] * scale,
            "dextrose_mg_dl_per_gram": ROOM_APPROVED["dextrose_mg_dl_per_gram"][0] * scale}


# -- Los dos escritores, fuera del núcleo y por su interfaz ---------------------------------------------------------

def _positive(value, what: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0.0:
        raise CoreInvariantError(f"{what} es un número finito positivo, declarado por la corrida")
    return float(value)


@register
@dataclass(frozen=True)
class GlycaemicFall(Contributor):
    """La enfermedad: la glucemia cae a una tasa declarada mientras la causa actúa.

    Escribe **una** cosa, un `ChannelDelta` sobre el canal de glucosa del núcleo, y **nada** más: ni el estado mental,
    ni la frecuencia cardíaca, ni el lactato, que llegan a la lectura sólo como consecuencia del núcleo. La tasa es la
    aprobada de la sala para la causa del caso (insulina o sulfonilurea) y este escritor no la elige.
    """

    kind = SourceKind.DISEASE_MODULE
    type_name = "p5_glycaemic_fall"

    id: str
    mg_dl_per_min: float
    start_minute: int = 0
    stop_minute: int | None = None

    def __post_init__(self):
        _positive(self.mg_dl_per_min, "la tasa de caída de la glucemia (mg/dL por minuto)")
        if self.stop_minute is not None and self.stop_minute <= self.start_minute:
            raise CoreInvariantError("una causa que se detiene lo hace después de empezar")

    def acts_in(self, minute: int) -> bool:
        return self.start_minute < int(minute) and (self.stop_minute is None or int(minute) <= self.stop_minute)

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        if not self.acts_in(minute):
            return Contribution()
        return Contribution(deltas=(ChannelDelta(Channel.GLUCOSE, -self.mg_dl_per_min, self.source, minute,
                                                 "hypoglycaemia: the glucose falls while its cause acts"),))


@register
@dataclass(frozen=True)
class DextroseBolus(Contributor):
    """La dextrosa intravenosa: una cantidad de gramos administrada a la tasa máxima declarada.

    Escribe **una** cosa, un `ChannelDelta` positivo sobre el mismo canal. El rendimiento por gramo y la tasa máxima
    son los aprobados de la sala. La **vía** no se lee: un acceso fallido o una vía intraósea son logística que el
    núcleo no modela, y eso se declara como hueco en vez de convertirse en un rendimiento distinto.
    """

    kind = SourceKind.INTERVENTION
    type_name = "p5_dextrose_bolus"

    id: str
    start_minute: int
    grams: float
    mg_dl_per_gram: float
    grams_per_min: float

    def __post_init__(self):
        for name in ("grams", "mg_dl_per_gram", "grams_per_min"):
            _positive(getattr(self, name), name)
        if self.start_minute < 0:
            raise CoreInvariantError("un bolo empieza en un minuto no negativo")

    def grams_in(self, minute: int) -> float:
        """Los gramos que entran en (minute - 1, minute]. Un bolo empieza a actuar en `start_minute + 1`, como toda
        intervención de esta capa: el estado del minuto en que se ordenó ya existía y ya se mostró."""
        elapsed = int(minute) - int(self.start_minute)
        if elapsed <= 0:
            return 0.0
        given_before = min(self.grams, self.grams_per_min * (elapsed - 1))
        return max(0.0, min(self.grams, self.grams_per_min * elapsed) - given_before)

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        grams = self.grams_in(minute)
        if grams == 0.0:
            return Contribution()
        return Contribution(deltas=(ChannelDelta(Channel.GLUCOSE, grams * self.mg_dl_per_gram, self.source, minute,
                                                 "intravenous dextrose entering the circulation"),))


# -- Los candidatos del lector de sustrato ---------------------------------------------------------------------------

#: Dos mapeos candidatos de glucemia a carga reversible. Ninguno elegido. Los dos están anclados en los MISMOS tres
#: umbrales ya aprobados de la sala: lo que los distingue es qué forma se les da entre ellos.
LINEAR_BETWEEN_THE_ROOM_THRESHOLDS = "LINEAR_BETWEEN_THE_ROOM_THRESHOLDS"
KNOTTED_AT_THE_ROOM_THRESHOLDS = "KNOTTED_AT_THE_ROOM_THRESHOLDS"
MAPPING_CANDIDATES = {
    LINEAR_BETWEEN_THE_ROOM_THRESHOLDS: {
        "points": ((70.0, 0.0), (25.0, 1.0)),
        "what_it_says": "the room's own alert threshold is no burden and its unresponsive threshold is a full one, "
                        "linear between them: the SAME shape the hypoxaemic drive mapping already has",
        "invents": "nothing: both ends are faculty-approved thresholds of the same family",
    },
    KNOTTED_AT_THE_ROOM_THRESHOLDS: {
        "points": ((70.0, 0.0), (45.0, 0.50), (25.0, 0.80)),
        "what_it_says": "the room's three thresholds are knotted to the core's own three category cuts, so that a "
                        "glucose AT a room threshold sits exactly ON the core's cut for that category",
        "invents": "nothing numeric, but it does assume that the room's categories and the core's cuts are the same "
                   "scale, which is a modelling claim and not a measurement",
    },
}
#: La ganancia: la identidad. No es una magnitud elegida, es la ausencia de una -- el mapeo ya entrega una fracción
#: en [0, 1], así que 1.0 es el único peso que la conserva. Es el mismo argumento con el que el ciclo anterior mapeó
#: la única señal aguda que no exigía elegir nada.
IDENTITY_GAIN = 1.0
#: Las tres reglas son del núcleo y no se amplían: una corrida declara una, o ninguna.
RULES = cs.REVERSIBLE_RULES


def candidate_profile(mapping: str, *, gain: float = IDENTITY_GAIN, rule: str | None = None,
                      base=None):
    """Una COPIA de desarrollo del perfil común con los tres campos de la Enmienda 5 declarados.

    El perfil de la corrida no se toca: se devuelve una copia, y el arnés comprueba después que el original sigue
    `UNSET`. Los valores los trae el llamador; este módulo no elige ninguno.
    """
    if mapping not in MAPPING_CANDIDATES:
        raise CoreInvariantError(f"los mapeos candidatos son {sorted(MAPPING_CANDIDATES)}, no {mapping!r}")
    points = MAPPING_CANDIDATES[mapping]["points"]
    cs.check_mapping(points)
    cs.check_gain(gain)
    cs.check_rule(rule)
    return dataclasses.replace(base if base is not None else common_profile(),
                               cerebral_glucose_mapping=tuple(points), cerebral_glucose_gain=float(gain),
                               reversible_load_rule=rule)


def common_profile(**changes):
    """El punto de referencia común, sin ningún campo de la Enmienda 5 declarado: el perfil comprometido."""
    return ar.common_profile(**changes)


# -- El adaptador de desarrollo ---------------------------------------------------------------------------------------

#: Las clases de orden que esta familia puede recibir, leídas de los guiones de preservación ya existentes.
ORDER_KINDS = ("dextrose", "glucagon", "octreotide", "thiamine", "oral_carbohydrate", "dextrose_infusion",
               "vascular_access", "oxygen", "fluid")
#: La dosis de referencia del banco cuando una orden no la trae. Es la del guión de preservación, no una elección.
REFERENCE_DEXTROSE_GRAMS = 25.0


class HypoglycaemiaAdapter(fam.RuntimeFamilyAdapter):
    """La hipoglucemia sobre el núcleo común: una caída de glucemia, un bolo de dextrosa y el sustrato cerebral.

    **No está registrada.** `runtime_shadow_families.ADAPTERS` no la contiene y `runtime_shadow.LIVE_FAMILIES` no la
    nombra: corre fuera de línea, por el mismo corredor de sombra que la capa de desarrollo ya usa.

    Declara sus huecos en vez de rellenarlos. De las nueve clases de orden que la sala tiene para esta familia, el
    núcleo tiene blanco para **dos** (la dextrosa y el oxígeno) y las otras siete van declaradas, cada una con la
    razón por la que el núcleo no las lee.
    """

    family = FAMILY
    version = "hypoglycemia/P5-1D"
    #: *[`TD-960`]* Si el punto de desarrollo **elige un valor** en cada llamada. Medido, no afirmado:
    #: `test_adapter_point_contract.py` lo vuelve a derivar llamando con los cuatro nombres declarados.
    reads_point = {"anchors": True, "writers": False, "profile": False}
    cases = CASES
    live = False
    maps = ("dextrose", "oxygen")
    gaps_declared = {
        "glucagon": "glucagon has no core contributor: its approved room magnitude is a second glucose writer with a "
                    "different onset and a dose-dependent exhaustion, and declaring one here would be a magnitude "
                    "this stage did not measure",
        "octreotide": "octreotide acts on the CAUSE (it returns the sulfonylurea fall to the spontaneous one); the "
                      "core has no interface for a writer that changes another writer's rate",
        "thiamine": "thiamine has no core target: Wernicke encephalopathy is a structural neurological consequence "
                    "and the core's primary neurologic channel is not written by a systemic cause",
        "oral_carbohydrate": "oral carbohydrate has no core contributor, and its room rule depends on the patient "
                             "being alert, which is a gate on the reading and not a physiological rate",
        "dextrose_infusion": "a continuous dextrose infusion has no core contributor: the certified bolus is an "
                             "amount at a declared rate, not a rate held open",
        "vascular_access": "vascular access is logistics: the core reads no route, so a failed line and an "
                           "intraosseous one are the same order to it",
        "fluid": "crystalloid carries no glucose in this model: the common fluid path writes volume and haemoglobin, "
                 "and the room authors no glucose effect for it",
    }
    #: Lo que una orden mapeada lleva y el contribuyente NO lee. Declarado, nunca en silencio.
    NOT_READ = {"dextrose": ("route", "concentration_percent")}
    #: El testigo de sensibilidad con el que se construyó (CENTER_REFERENCE ES la tabla aprobada).
    witness: str = "CENTER_REFERENCE"
    #: El mapeo y la regla del sustrato que declara, o None en ninguno (que es el perfil comprometido).
    mapping: str | None = None
    rule: str | None = None

    @classmethod
    def development(cls, *, witness: str = "CENTER_REFERENCE", mapping: str | None = None,
                    rule: str | None = None) -> "HypoglycaemiaAdapter":
        adapter = cls()
        adapter.witness = witness
        adapter.mapping = mapping
        adapter.rule = rule
        witnesses(witness)                      # refusa por nombre un testigo que no existe
        if mapping is not None and mapping not in MAPPING_CANDIDATES:
            raise CoreInvariantError(f"los mapeos candidatos son {sorted(MAPPING_CANDIDATES)}, no {mapping!r}")
        cs.check_rule(rule)
        return adapter

    def snapshot(self, point: str = fam.COMMITTED) -> fam.ShadowParameterSnapshot:
        point = fam.require_point(point, family=self.family, call="snapshot")
        values = witnesses(self.witness)
        provenance = tuple(f"{name}: {value} ({source})" for name, (value, source) in ROOM_APPROVED.items()) + (
            f"phase5_families.hypoglycaemia.witnesses({self.witness!r}) = {values}: a sensitivity witness of the "
            f"ROOM-APPROVED magnitudes, scaled by {values['fall_scale']}; CENTER_REFERENCE IS the approved table and "
            "no witness is a selection",
            f"status: {PROVISIONAL}")
        if self.mapping is not None:
            provenance += (f"clinical_core.cerebral_substrate (PHASE2_AMENDMENT_5): mapping {self.mapping} = "
                           f"{MAPPING_CANDIDATES[self.mapping]['points']}, gain {IDENTITY_GAIN} (the identity, not a "
                           f"chosen magnitude), rule {self.rule!r}: a CANDIDATE, not a selection and not approved",)
        return fam.ShadowParameterSnapshot(
            f"hypoglycaemia_{self.witness.lower()}" + (f"_{self.mapping.lower()}" if self.mapping else ""),
            self.family, fam.COMMITTED, provenance)

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        point = fam.require_point(point, family=self.family, call="anchors")
        return arrival.anchors(self.family, case_id, fam.arrival_point(point, family=self.family, call="anchors"))

    def profile(self, point: str):
        point = fam.require_point(point, family=self.family, call="profile")
        if self.mapping is None:
            return common_profile()
        return candidate_profile(self.mapping, rule=self.rule)

    def writers(self, case_id: str, point: str, state: Mapping | None = None) -> tuple:
        """La causa del caso, a la tasa aprobada que le corresponde: el banco dice cuál es cada una."""
        point = fam.require_point(point, family=self.family, call="writers")
        case = arrival.bank_case(self.family, case_id)
        engine = case.get("engine") or {}
        values = witnesses(self.witness)
        # La regla es la del motor, citada y no reinventada: `glucose_rescue._own` decide la causa con
        # `bool(case.get("recurrence_risk"))`, y `_minute` aplica -0.6 a esa causa y -0.08 a la otra.
        sulfonylurea = bool(engine.get("recurrence_risk"))
        rate = values["sulfonylurea_fall_mg_dl_per_min"] if sulfonylurea else values["spontaneous_fall_mg_dl_per_min"]
        return (GlycaemicFall(f"p5-hypo-{case_id}", rate),)

    def cause_of(self, case_id: str) -> str:
        case = arrival.bank_case(self.family, case_id)
        engine = case.get("engine") or {}
        return "sulfonylurea" if bool(engine.get("recurrence_risk")) else "insulin_or_fasting"

    def interventions(self, mirrored: Sequence, state: Mapping | None = None) -> tuple:
        from clinical_core import legacy_adapter
        from clinical_core.interventions.oxygen import Oxygen
        values = witnesses(self.witness)
        built, gaps = [], []
        for event in sorted(mirrored, key=lambda item: (item.minute, item.order_id)):
            if event.kind == "oxygen":
                built.append(Oxygen(event.order_id, event.minute, event.fio2_after))
            elif event.kind == "dextrose":
                grams = float((event.action or {}).get("dose_g") or REFERENCE_DEXTROSE_GRAMS)
                built.append(DextroseBolus(event.order_id, int(event.minute), grams,
                                           values["dextrose_mg_dl_per_gram"],
                                           ROOM_APPROVED["dextrose_grams_per_min"][0]))
            elif event.kind in legacy_adapter.NOT_PHYSIOLOGICAL:
                continue
            else:
                gaps.append({"order_id": event.order_id, "kind": event.kind,
                             "why": self.gaps_declared.get(event.kind,
                                                           "no core intervention for this order type")})
        return tuple(built), gaps


# -- La lectura: la familia corriendo, y lo que el sustrato hace con ella ---------------------------------------------

#: El guión de referencia: la dosis del guión de preservación ya existente, en el minuto 5.
REFERENCE_DEXTROSE_MINUTE = 5
#: Los minutos del encuentro, los mismos que el alcance publicado de una familia.
COURSE_MINUTES = 60


def _core_pieces():
    from clinical_core import derived as dv
    from clinical_core import encephalopathy as en
    from clinical_core import systemic_consciousness as sc
    return (sc, en, dv, cs)


def dextrose_order(minute: int = REFERENCE_DEXTROSE_MINUTE, grams: float = REFERENCE_DEXTROSE_GRAMS,
                   order_id: str = "p5-dextrose", route: str = "IV"):
    import runtime_shadow as rs
    return rs.MirroredAction(order_id, int(minute), "dextrose",
                             {"type": "dextrose", "dose_g": float(grams), "route": route}, {}, 0.21)


def order_of(kind: str, minute: int = 5, order_id: str | None = None, **payload):
    import runtime_shadow as rs
    return rs.MirroredAction(order_id or f"p5-{kind}", int(minute), kind, {"type": kind, **payload}, {}, 0.21)


def course(case_id: str, events: Sequence = (), *, witness: str = "CENTER_REFERENCE", mapping: str | None = None,
           rule: str | None = None, minutes: int = COURSE_MINUTES) -> dict:
    """Una corrida de la familia por el núcleo común, con la lectura cerebral al lado.

    La lectura la hace `development_cerebral`, que es la capa de lectura de la Enmienda 5 que ya existe: este módulo no
    reimplementa la rampa, ni la integración, ni la escala observable, ni el piso neurológico.
    """
    from clinical_core.integration import run as core_run
    import development_cerebral as dc
    dc.use_core(_core_pieces())
    adapter = HypoglycaemiaAdapter.development(witness=witness, mapping=mapping, rule=rule)
    anchors = adapter.anchors(case_id, fam.COMMITTED)
    profile = adapter.profile(fam.COMMITTED)
    built, gaps = adapter.interventions(list(events))
    items = tuple(adapter.writers(case_id, fam.COMMITTED)) + tuple(built)
    trajectory = core_run(anchors, items, minutes, profile)
    readings = dc.series(trajectory.states, anchors, profile)
    rows = []
    for index, state in enumerate(trajectory.states):
        reading = readings[index]
        rows.append({"minute": index, "glucose": float(state.glucose),
                     "substrate_burden": float(reading["parts"][dc.SUBSTRATE]),
                     "delivery_burden": float(reading["parts"][dc.DELIVERY]),
                     "composed_signal": float(reading["composed_signal"]),
                     "integrated_burden": float(reading["burden_after"]),
                     "neurologic_floor": float(reading["neurologic_floor"]),
                     "core_level": int(reading["level"]),
                     "room_level": room_level(float(state.glucose))})
    return {"case_id": case_id, "witness": witness, "mapping": mapping, "rule": rule, "minutes": minutes,
            "cause": adapter.cause_of(case_id), "gaps": gaps, "rows": rows,
            "arrival_level": int(anchors.consciousness_level),
            "status": PROVISIONAL}


# -- La sala, como regla y no como corrida ------------------------------------------------------------------------

def room_level(glucose_mg_dl: float) -> int:
    """La categoría que la tabla APROBADA de la sala da a una glucemia: una función escalón del valor instantáneo.

    Se cita, no se vuelve a medir: «≥ 70 alerta, ≥ 45 somnoliento, ≥ 25 obnubilado, bajo eso sin respuesta».
    """
    value = float(glucose_mg_dl)
    if value >= ROOM_APPROVED["room_alert_threshold_mg_dl"][0]:
        return 0
    if value >= ROOM_APPROVED["room_drowsy_threshold_mg_dl"][0]:
        return 1
    if value >= ROOM_APPROVED["room_obtunded_threshold_mg_dl"][0]:
        return 2
    return 3


def mapping_against_the_room(mapping: str, *, gain: float = IDENTITY_GAIN,
                             glucoses: Sequence[float] | None = None) -> dict:
    """Qué categoría da cada candidato frente a la de la sala, como FUNCIÓN del valor instantáneo.

    Se compara la carga instantánea, **sin** integrar y **sin** el piso del arribo, porque lo que esta medición
    pregunta es si las dos escalas coinciden; el efecto del tiempo y el del piso se miden aparte y no se mezclan con
    éste.
    """
    from clinical_core import systemic_consciousness as sc
    points = MAPPING_CANDIDATES[mapping]["points"]
    grid = tuple(glucoses) if glucoses is not None else tuple(float(value) for value in range(15, 121))
    rows, disagreements = [], []
    for value in grid:
        burden = cs.substrate_burden(value, points, gain)
        core = int(sc.category_index(burden))
        room = room_level(value)
        rows.append({"glucose": value, "burden": round(burden, 10), "core_level": core, "room_level": room})
        if core != room:
            disagreements.append(value)
    return {"mapping": mapping, "gain": gain, "points": [list(point) for point in points],
            "measured_at": len(grid), "agree": len(grid) - len(disagreements),
            "disagree": len(disagreements),
            "disagreement_span": [min(disagreements), max(disagreements)] if disagreements else None,
            "worst_gap": max((abs(row["core_level"] - row["room_level"]) for row in rows), default=0),
            "rows": rows}


# -- La regla de composición: medida, no elegida ---------------------------------------------------------------------

def rule_separation(case_id: str, *, witness: str = "CENTER_REFERENCE",
                    mapping: str = LINEAR_BETWEEN_THE_ROOM_THRESHOLDS,
                    events: Sequence | None = None, minutes: int = COURSE_MINUTES) -> dict:
    """Si las tres reglas de la Enmienda 5 se distinguen **en este paciente**, y por qué no.

    La enmienda dice que las tres son medidamente distintas «en el mismo paciente». Lo que esta medición añade es
    **dónde** hace falta ese paciente: las tres coinciden en todo minuto en que una de las dos cargas vale cero, y en
    esta familia la carga de ENTREGA vale cero en todos los minutos.
    """
    given = list(events) if events is not None else [dextrose_order()]
    runs = {rule: course(case_id, given, witness=witness, mapping=mapping, rule=rule, minutes=minutes)["rows"]
            for rule in RULES}
    reference = runs[RULES[0]]
    both_positive = [row["minute"] for row in reference
                     if row["substrate_burden"] > 0.0 and row["delivery_burden"] > 0.0]
    distinct = {}
    for rule, rows in runs.items():
        distinct[rule] = tuple(round(row["composed_signal"], 12) for row in rows)
    return {"case_id": case_id, "mapping": mapping, "witness": witness,
            "rules": list(RULES), "distinct_readings": len(set(distinct.values())),
            "minutes_with_both_burdens_positive": len(both_positive),
            "minutes_with_a_positive_substrate": sum(1 for row in reference if row["substrate_burden"] > 0.0),
            "minutes_with_a_positive_delivery_burden": sum(1 for row in reference
                                                           if row["delivery_burden"] > 0.0),
            "says": ("the three rules give one reading in this patient: they can only differ where BOTH burdens are "
                     "positive, and the delivery burden is zero in every minute of this family"
                     if len(set(distinct.values())) == 1 else
                     "the three rules give different readings in this patient")}


def rules_as_functions(delivery: float = 0.40, substrate: float = 0.80) -> dict:
    """Que las tres reglas SÍ son distintas como funciones, con una pareja sintética y dicho que lo es.

    No es un paciente: es la comprobación de que el 'una sola lectura' de arriba viene de que una carga vale cero y
    no de que las reglas sean la misma función.
    """
    return {"synthetic_pair": {"delivery": delivery, "substrate": substrate},
            "it_is_not_a_patient": "a declared pair of burdens, not a case: no bank arrival produces it",
            "by_rule": {rule: float(cs.combine_reversible(delivery, substrate, rule)) for rule in RULES},
            "distinct": len({round(cs.combine_reversible(delivery, substrate, rule), 12) for rule in RULES})}


# -- El piso del arribo, que es el hallazgo material de esta familia ----------------------------------------------

def floor_blocks_recovery(case_id: str, *, witness: str = "CENTER_REFERENCE",
                          mapping: str = LINEAR_BETWEEN_THE_ROOM_THRESHOLDS,
                          rule: str | None = None, minutes: int = COURSE_MINUTES) -> dict:
    """Si la lectura del núcleo puede volver a «Alerta» cuando la glucemia se corrige, y por qué no.

    El núcleo compone la consciencia por un máximo y uno de sus términos es `primary_neurologic`, que incluye el
    **piso del nivel de consciencia del arribo** (`ARRIVAL_FLOOR[anchors.consciousness_level]`). Ese piso es
    **estático en el encuentro**. En una familia cuyo sentido educativo es que el deterioro es reversible, eso
    significa que la recuperación no es representable en la lectura aunque el mecanismo se corrija del todo.
    """
    found = course(case_id, [dextrose_order()], witness=witness, mapping=mapping, rule=rule, minutes=minutes)
    rows = found["rows"]
    corrected = [row for row in rows
                 if row["glucose"] >= ROOM_APPROVED["room_alert_threshold_mg_dl"][0]]
    return {"case_id": case_id, "arrival_level": found["arrival_level"],
            "neurologic_floor": rows[0]["neurologic_floor"],
            "minutes_with_the_glucose_at_or_above_the_room_alert_threshold": len(corrected),
            "room_reads_alert_in": sum(1 for row in rows if row["room_level"] == 0),
            "core_reads_alert_in": sum(1 for row in rows if row["core_level"] == 0),
            "lowest_core_level_after_correction": min((row["core_level"] for row in corrected), default=None),
            "the_substrate_burden_returns_to_zero": all(row["substrate_burden"] == 0.0 for row in corrected),
            "says": ("the mechanism recovers completely and the READING does not: the arrival floor of the core's "
                     "consciousness is a static term of a maximum, so a patient who arrived impaired can never read "
                     "alert again however well the cause is corrected"
                     if corrected and min(row["core_level"] for row in corrected) > 0 else
                     "the core's reading returns to alert after the correction")}


#: Lo que la sala muestra de esta familia y el núcleo NO lee en ningún canal. Declarado, no inferido.
NOT_READ_BY_THE_CORE = {
    "heart_rate_recovery": "the room drops the heart rate by 18 beats from baseline once the glucose passes 70 "
                           "(approved table); the core has no glucose-to-heart-rate path, and its HR follows the "
                           "common sympathetic physiology alone",
    "seizure": "the room declares a seizure below 40 mg/dL for 20 minutes with a post-ictal period; the core has no "
               "seizure and no post-ictal state",
    "overcorrection_rebound": "the room makes a working pancreas pull the glucose back down above 200 mg/dL; the "
                              "core has no second, state-dependent glucose writer",
    "wernicke": "the room produces Wernicke encephalopathy when glucose is given without thiamine to a depleted "
                "patient; the core's primary neurologic channel is not written by a systemic cause",
    "line_failure": "the room holds the grams of a line that is not in the vein; the core reads no route",
}


# -- La sensibilidad a los testigos, que es lo que la marca de provisional promete ----------------------------------

#: La resolución con la que la sala muestra una glucemia capilar: enteros de mg/dL.
GLUCOSE_RESOLUTION = 1.0


def witness_separation(case_id: str, *, events: Sequence | None = None,
                       mapping: str = LINEAR_BETWEEN_THE_ROOM_THRESHOLDS, rule: str | None = None,
                       minutes: int = COURSE_MINUTES) -> dict:
    """Cuánto cambia el curso si la magnitud reutilizada fuera la mitad o el doble de la aprobada.

    Es la sensibilidad que la marca de provisional promete, y se mide sobre lo que la sala muestra —la glucemia en
    enteros y la categoría de consciencia— y no sobre un coma flotante. El testigo central **es** la tabla aprobada, de
    modo que el testigo central reproduce exactamente el curso publicado y los otros dos dicen cuánto dependería de
    esa magnitud lo que una persona ve.
    """
    given = list(events) if events is not None else [dextrose_order()]
    glucose, levels, finals, firsts = {}, {}, {}, {}
    for name in WITNESS_NAMES:
        rows = course(case_id, given, witness=name, mapping=mapping, rule=rule, minutes=minutes)["rows"]
        glucose[name] = tuple(round(row["glucose"] / GLUCOSE_RESOLUTION) for row in rows)
        levels[name] = tuple(row["core_level"] for row in rows)
        finals[name] = round(rows[-1]["glucose"], 3)
        firsts[name] = next((row["minute"] for row in rows
                             if row["glucose"] >= ROOM_APPROVED["room_alert_threshold_mg_dl"][0]), None)
    return {"case_id": case_id, "witnesses": list(WITNESS_NAMES), "mapping": mapping, "rule": rule,
            "scales": {name: witnesses(name)["fall_scale"] for name in WITNESS_NAMES},
            "distinct_glucose_readings_on_the_screen": len(set(glucose.values())),
            "distinct_consciousness_readings": len(set(levels.values())),
            "final_glucose_by_witness": finals,
            "first_minute_at_or_above_the_room_alert_threshold": firsts,
            "span_of_the_final_glucose": round(max(finals.values()) - min(finals.values()), 3),
            "the_centre_is_the_approved_table": witnesses("CENTER_REFERENCE")["fall_scale"] == 1.0,
            "says": "the centre witness IS the approved table, so it reproduces the published course exactly; the "
                    "other two say how much of what a person sees would depend on that magnitude"}
