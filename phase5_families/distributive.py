"""La familia **distributiva**: anafilaxia sobre el núcleo común, y la segunda entrada del cortocircuito ejercitada.

POR QUÉ ESTA FAMILIA, con la medición al lado y no por preferencia. El encargo da el criterio —«sepsis o anafilaxia
según su capacidad para ejercitar los mecanismos comunes»— y la medición está en `the_choice()`. En resumen: la
anafilaxia existe en el banco con **dos** casos autorizados, **tres** cursos que la sala distingue de esperar en su
mejor arribo (el mínimo de la compuerta de la secuencia única es dos, y **ninguna familia candidata lo había pasado
junto con la medida de vías comunes**), y el núcleo ya tiene **escritas** sus anclas autorizadas y la ranura de su
magnitud (`clinical_core/distributive_tone.py`: `anaphylaxis_tone_loss: UNSET and not approved (no family writer
exists)`). La sepsis **no es una familia del banco**: cero casos, cero acciones definitivas, cero órdenes. Abrirla no
es desarrollo experimental de una familia, es **escribir contenido clínico nuevo**, que es una decisión docente.

QUÉ DESBLOQUEA. `TD-344` midió que la segunda entrada del cortocircuito —`AuxiliaryState.vasodilatory_burden`— vale
**0,0 en las diez corridas** y su lector está **UNSET en los seis perfiles**, y concluyó: «la familia distributiva
viene antes que su magnitud». Ésta es esa familia. Con ella, la coordenada se mueve y el lector llega a algo.

LA ARQUITECTURA ES LA CERTIFICADA, no una nueva. El par «escritor de la enfermedad + señal del tratamiento» es
exactamente el del edema (`EdemaCongestion` + `DecongestiveTreatment`, P2P-1): la reacción **posee** su gravedad y
escribe la carga; la adrenalina intramuscular **publica una señal y no escribe nada**. La reacción la oye por la
interfaz de señales del núcleo (`responds_to` / `heard`), que es la que el núcleo ya certifica.

DE DÓNDE SALEN LAS MAGNITUDES. Casi todas de la sala, ya aprobadas: la progresión de la reacción, la cinética del
depósito intramuscular, el efecto por dosis, la tasa de alivio, el aclaramiento y la respuesta beta-bloqueada
(`anaphylaxis_reaction.py`, decisiones docentes del 2026-09-20). **Una sola es nueva**: cuánta carga vasodilatadora
común es una unidad de la gravedad propia de la familia, y su punto central es la **identidad** —la ausencia de una
escala elegida—, con región y sensibilidad medidas.

LO QUE NO HACE. No edita `clinical_core/`. No reproduce la ecuación de la sala: la sala mueve la PAS y la FC
directamente desde su gravedad, que es «exactamente lo que el núcleo común no debe reproducir» (P2W-1); aquí la
gravedad produce una **causa** y la presión la produce la vía certificada. No registra la familia. No elige magnitud.
"""
from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass
from typing import Mapping, Sequence

from clinical_core import acs_reference as ar
from clinical_core import distributive_tone as dt
from clinical_core.integration import Contribution, Contributor, Signal, register
from clinical_core.provenance import CoreEvent, SourceKind, VasoconstrictionChange, VasodilationChange
from clinical_core.state import CoreInvariantError

import runtime_shadow_families as fam
from . import arrival

FAMILY = "anaphylaxis"
#: Los dos casos autorizados del banco. **Uno solo se ancla**: ver `arrival_refusals`.
CASES = ("anaphylaxis_29f", "anaphylaxis_63m_betablocked")
#: La señal de familia: una dosis de adrenalina intramuscular ha empezado a absorberse.
ADRENALINE_GIVEN = "anaphylaxis_adrenaline"

# -- Las magnitudes de la sala, citadas con su ruta -----------------------------------------------------------------

def _room():
    import anaphylaxis_reaction as reaction
    return reaction


#: Lo que la sala ya tiene aprobado y esta capa **reutiliza sin cambiar**. La ruta va con cada una.
ROOM_APPROVED = {
    "progression_per_min": "anaphylaxis_reaction.PROGRESSION_PER_MIN: how fast an untreated reaction still worsens, "
                           "per simulated minute (faculty decision 2026-09-20)",
    "im_uptake_per_min": "anaphylaxis_reaction.IM_UPTAKE_PER_MIN: the fraction of what is left in the muscle taken up "
                         "each minute, which puts the effect at roughly four minutes",
    "effect_per_dose": "anaphylaxis_reaction.EFFECT_PER_DOSE: how much of the reaction one absorbed reference dose "
                       "removes each minute at full effect",
    "relief_per_min": "anaphylaxis_reaction.RELIEF_PER_MIN, the same table",
    "clearance_per_min": "anaphylaxis_reaction.CLEARANCE_PER_MIN: a single dose wears off in about twenty minutes",
    "beta_blocked_response": "anaphylaxis_reaction.BETA_BLOCKED_RESPONSE: a beta-blocked receptor answers about a "
                             "third as well",
    "resolved": "anaphylaxis_reaction.RESOLVED: below this the reaction is no longer driving the physiology",
}
#: Y lo que la sala hace y el núcleo **no debe** reproducir, citado del propio núcleo.
WHAT_THE_CORE_MUST_NOT_REPRODUCE = (
    "clinical_core.distributive_tone.LEGACY_ENGINE_BEHAVIOR: DISEASE_SPECIFIC_BP_AND_HR_EQUATION -- «the legacy "
    "family moves SBP and HR directly from its own severity, which is exactly what the common core must not "
    "reproduce; P2W-1 adds a cause (the burden) and lets the certified pressure path produce the pressure»")

PROVISIONAL = "PROVISIONAL_EXPERIMENTAL_CANDIDATE_WITHOUT_AUTHORITY_AND_NOT_CLINICALLY_VALIDATED"

#: LA ÚNICA magnitud nueva de esta familia, con su fundamento, su alternativa y su falsador.
REGION: Mapping[str, Mapping[str, object]] = {
    "burden_per_severity": {
        "bounds": (0.5, 2.0), "unit": "units of the common vasodilatory burden per unit of the family's own severity",
        "what": "how much of the COMMON primary loss of vascular tone one unit of the family's own authored severity "
                "is. It is the only quantity this family has to add: the severity, its arrival value and its "
                "progression are authored, and the drug's kinetics are the room's approved ones",
        "evidence": "nothing in the repository relates the family's severity to the common burden, because the "
                    "common burden had no writer at all (P2W-1: «anaphylaxis_tone_loss: UNSET and not approved»). "
                    "The CENTRE of the region is the IDENTITY -- one unit of severity is one unit of burden -- which "
                    "is not a chosen magnitude but the absence of one, the same argument with which the previous "
                    "cycle mapped the only acute signal that required choosing nothing",
        "assumption": "the relation is linear and has no offset, so a resolved reaction (severity 0) is no burden",
        "uncertainty": "wide: the burden has no clinical unit, only the shape of the tone composition it feeds",
        "confidence": 0.5,
        "falsifier": "a faculty reviewer finds the 25-minute untreated pressure course implausible for this arrival",
    },
    "burden_to_tone_gain": {
        "bounds": (0.4, 1.0), "unit": "fractional tone loss per unit of burden",
        "what": "k, the reader the common profile leaves UNSET: the tone target is multiplied by "
                "(1 + k b0) / (1 + k b)",
        "evidence": "the two ends are the core's OWN declared probe gains, not new numbers: "
                    "`distributive_tone.OTHER_TONE_GAIN` = 0.4 and `distributive_tone.TONE_GAIN` = 1.0, both "
                    "SYNTHETIC_ONLY. No committed profile declares any value",
        "assumption": "the composition is the published one, multiplicative and normalised at arrival, so the "
                      "arrival pressure stays the scale of the accepted mapping",
        "uncertainty": "wide; it is a reader of the core and not of this family, and promoting it is a core decision",
        "confidence": 0.5,
        "falsifier": "a reviewer finds that the same burden gives an implausibly small or large pressure change",
    },
}
WITNESS_NAMES = ("LOW", "CENTER_REFERENCE", "HIGH")
WITNESSES: Mapping[str, Mapping[str, float]] = {
    "LOW": {"burden_per_severity": 0.5, "burden_to_tone_gain": 0.4},
    "CENTER_REFERENCE": {"burden_per_severity": 1.0, "burden_to_tone_gain": 0.7},
    "HIGH": {"burden_per_severity": 2.0, "burden_to_tone_gain": 1.0},
}
#: La alternativa de modelado que se consideró para el fármaco, con su razón.
DRUG_PATH_ALTERNATIVES = {
    "RELIEVES_THE_BURDEN": "chosen for the harness: adrenaline relieves the reaction, which is what the room's "
                           "approved model does, and the reaction owns the burden. It needs no magnitude of its own "
                           "-- the uptake, the effect per dose, the relief rate, the clearance and the beta-blocked "
                           "response are all approved already -- and it uses the certified writer-plus-signal "
                           "architecture of the oedema family",
    "ADDS_VASOCONSTRICTOR_SUPPORT": "the alternative, implemented here too and MEASURED beside it "
                                    "(`AdrenalineVasoconstrictorSupport`): adrenaline writes the common "
                                    "vasoconstrictor support of PHASE2_AMENDMENT_3 instead, the same path "
                                    "norepinephrine writes. It is physiologically defensible -- the drug does "
                                    "vasoconstrict -- and it needs ONE magnitude the room does not have (the peak "
                                    "support of a reference intramuscular dose), so it is not the default. Neither "
                                    "is chosen",
    "BOTH_AT_ONCE": "not implemented: adding a support while relieving the burden would make one order write two "
                    "coordinates, and the previous cycle's rule is explicit that the two are one coordinate with two "
                    "consequences and are never summed. Writing both from one order is a decision nobody has taken",
}
#: La magnitud que sólo la alternativa necesita, declarada aparte para que no se confunda con las de la región.
ALTERNATIVE_PEAK_SUPPORT = 1.0
ALTERNATIVE_PEAK_SUPPORT_NOTE = ("units of the common vasoconstrictor support reached by one fully absorbed reference "
                                 "intramuscular dose; 1.0 is the support whose saturation is one half of the largest "
                                 "tone effect (`vascular_support.saturation`), a declared probe value and not a "
                                 "selection")


def region_problems(point: Mapping[str, float]) -> list:
    problems = []
    if set(point) != set(REGION):
        return [f"a point names exactly {sorted(REGION)}, not {sorted(point)}"]
    for name, spec in REGION.items():
        value, (low, high) = point[name], spec["bounds"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                or not low <= value <= high:
            problems.append(f"{name} = {value!r} is outside the development region [{low}, {high}]")
    return problems


def witness(name: str = "CENTER_REFERENCE") -> dict:
    if name not in WITNESSES:
        raise CoreInvariantError(f"los testigos distributivos son {list(WITNESS_NAMES)}, no {name!r}")
    point = dict(WITNESSES[name])
    if region_problems(point):
        raise CoreInvariantError(f"el testigo {name} no está dentro de la región de desarrollo")
    return point


# -- Los escritores ---------------------------------------------------------------------------------------------

def _fraction(value, what: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
            or not 0.0 <= value <= 1.0:
        raise CoreInvariantError(f"{what} es una fracción finita en [0, 1]")
    return float(value)


@register
@dataclass(frozen=True)
class AnaphylacticReaction(Contributor):
    """La reacción: posee su propia gravedad y escribe **una** cosa, la carga vasodilatadora común.

    Oye la señal de la adrenalina por la interfaz de señales del núcleo y aplica, desde el minuto de cada señal, la
    **cinética aprobada de la sala**: el depósito intramuscular se absorbe, lo absorbido se aclara, y lo que está
    actuando retira reacción. La **dosis no se lee**: cada señal es una dosis de referencia, exactamente como la
    reversión certificada del opioide, y eso va declarado.

    No escribe la presión, ni la frecuencia cardíaca, ni el relleno capilar, ni el lactato: todos llegan por la vía
    certificada del núcleo desde la carga. Y no reproduce la ecuación de la sala, que mueve la PAS y la FC desde su
    propia gravedad.
    """

    kind = SourceKind.DISEASE_MODULE
    type_name = "p5_anaphylactic_reaction"
    responds_to = frozenset({ADRENALINE_GIVEN})

    id: str
    arrival_severity: float
    burden_per_severity: float
    progression_per_min: float
    effect_per_dose: float
    relief_per_min: float
    im_uptake_per_min: float
    clearance_per_min: float
    responsiveness: float = 1.0
    resolved_below: float = 0.0

    def __post_init__(self):
        for name in ("arrival_severity", "burden_per_severity", "effect_per_dose", "relief_per_min"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                    or value <= 0.0:
                raise CoreInvariantError(f"{name} es un número finito positivo que declara la corrida")
        _fraction(self.im_uptake_per_min, "la fracción de absorción por minuto")
        _fraction(self.clearance_per_min, "el aclaramiento por minuto")
        _fraction(self.responsiveness, "la respuesta del receptor")
        if self.progression_per_min < 0.0 or not math.isfinite(self.progression_per_min):
            raise CoreInvariantError("la progresión es finita y no negativa")

    def working_at(self, minute: int, doses: Sequence[int]) -> float:
        """Lo que está actuando al final de ``minute``: la cinética de la sala, dosis a dosis y sumada.

        Cerrada en el minuto y en los minutos de las dosis, y en nada más: no lee presión, tono, flujo ni estado.
        """
        total = 0.0
        for started in doses:
            elapsed = int(minute) - int(started)
            if elapsed < 0:
                continue
            depot, active = 1.0, 0.0
            for _ in range(elapsed + 1):
                absorbed = depot * self.im_uptake_per_min
                depot -= absorbed
                active = active * self.clearance_per_min + absorbed
            total += active
        return total * self.responsiveness

    def severity_at(self, minute: int, doses: Sequence[int]) -> float:
        """La gravedad al final de ``minute``: el arribo, más la progresión, menos lo que el fármaco retira."""
        severity = float(self.arrival_severity)
        for step in range(1, int(minute) + 1):
            relief = self.effect_per_dose * self.relief_per_min * min(2.0, self.working_at(step, doses))
            severity = max(0.0, severity + self.progression_per_min - relief)
        return severity

    def burden_at(self, minute: int, doses: Sequence[int]) -> float:
        severity = self.severity_at(minute, doses)
        if severity < self.resolved_below:
            severity = 0.0
        return severity * self.burden_per_severity

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        if not state.R.pulse_present:
            return Contribution()
        doses = sorted(signal.since_minute for signal in self.heard(signals, ADRENALINE_GIVEN)
                       if signal.since_minute <= minute)
        change = self.burden_at(int(minute), doses) - self.burden_at(int(minute) - 1, doses)
        if change == 0.0:
            return Contribution()
        return Contribution(vasodilation=(VasodilationChange(
            change, self.source, minute,
            "anaphylaxis: the primary loss of vascular tone the reaction causes"),))


@register
@dataclass(frozen=True)
class IntramuscularAdrenaline(Contributor):
    """Adrenalina intramuscular: **publica la señal y no escribe nada**, igual que el tratamiento del edema.

    Lo que su dosis hace lo decide quien la oye, que es el escritor de la familia. Esta clase no escribe ningún canal
    ni ninguna coordenada: su única salida es la señal y un evento.
    """

    kind = SourceKind.INTERVENTION
    type_name = "p5_intramuscular_adrenaline"

    id: str
    begins_at_minute: int

    def __post_init__(self):
        if isinstance(self.begins_at_minute, bool) or not isinstance(self.begins_at_minute, int) \
                or self.begins_at_minute < 1:
            raise CoreInvariantError("una dosis intramuscular empieza en un minuto >= 1")

    def signals(self, minute):
        if minute < self.begins_at_minute:
            return ()
        return (Signal(ADRENALINE_GIVEN, self.source, self.begins_at_minute),)

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        if minute != self.begins_at_minute:
            return Contribution()
        return Contribution(events=(CoreEvent("treatment_started", self.source, minute, "info", "intervention",
                                              "not applicable", "intramuscular adrenaline given"),))


@register
@dataclass(frozen=True)
class AdrenalineVasoconstrictorSupport(Contributor):
    """La ALTERNATIVA, implementada para poder medirla: la adrenalina escribe el soporte vasoconstrictor común.

    Es la misma coordenada que la norepinefrina escribe (PHASE2_AMENDMENT_3) y la misma cinética de depósito de la
    sala; lo que añade es **una** magnitud que la sala no tiene, el soporte máximo de una dosis de referencia.
    Ninguna de las dos vías está elegida.
    """

    kind = SourceKind.INTERVENTION
    type_name = "p5_adrenaline_vasoconstrictor_support"

    id: str
    start_minute: int
    peak_support: float
    im_uptake_per_min: float
    clearance_per_min: float
    responsiveness: float = 1.0

    def __post_init__(self):
        if isinstance(self.peak_support, bool) or not isinstance(self.peak_support, (int, float)) \
                or not math.isfinite(self.peak_support) or self.peak_support <= 0.0:
            raise CoreInvariantError("el soporte máximo es un número finito positivo que declara la corrida")
        _fraction(self.im_uptake_per_min, "la fracción de absorción por minuto")
        _fraction(self.clearance_per_min, "el aclaramiento por minuto")
        _fraction(self.responsiveness, "la respuesta del receptor")
        if self.start_minute < 1:
            raise CoreInvariantError("una dosis intramuscular empieza en un minuto >= 1")

    def support_at(self, minute: int) -> float:
        elapsed = int(minute) - int(self.start_minute)
        if elapsed < 0:
            return 0.0
        depot, active = 1.0, 0.0
        for _ in range(elapsed + 1):
            absorbed = depot * self.im_uptake_per_min
            depot -= absorbed
            active = active * self.clearance_per_min + absorbed
        return active * self.peak_support * self.responsiveness

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        change = self.support_at(int(minute)) - self.support_at(int(minute) - 1)
        if change == 0.0:
            return Contribution()
        return Contribution(vasoconstriction=(VasoconstrictionChange(
            change, self.source, minute, "intramuscular adrenaline: the common vasoconstrictor support"),))


# -- El adaptador de desarrollo ---------------------------------------------------------------------------------------

#: Los minutos del encuentro de esta familia, el mismo alcance publicado que el resto.
COURSE_MINUTES = 60
#: Lo que la lectura devuelve de cada minuto.
READING = ("sbp", "dbp", "map", "pulse_rate_bpm", "spo2", "crt_s", "lactate", "delivery_rel",
           "vasodilatory_burden", "vasoconstrictor_support", "tone")
#: Las clases de orden que la sala tiene para esta familia.
ORDER_KINDS = ("epinephrine_im", "fluid", "oxygen", "glucagon", "steroid", "bronchodilator", "niv", "intubation")


class DistributiveAdapter(fam.RuntimeFamilyAdapter):
    """La anafilaxia sobre el núcleo común. **No registrada**: `ADAPTERS` no la contiene y no hay familia viva nueva.

    Mapea tres órdenes al núcleo —la adrenalina intramuscular por la señal de familia, el cristaloide por la **misma**
    implementación común que usa la hemorragia digestiva, y el oxígeno por la vía común de oxigenación— y declara las
    otras cinco.
    """

    family = FAMILY
    version = "anaphylaxis/P5-1D"
    #: *[`TD-960`]* Si el punto de desarrollo **elige un valor** en cada llamada. Medido, no afirmado:
    #: `test_adapter_point_contract.py` lo vuelve a derivar llamando con los cuatro nombres declarados.
    reads_point = {"anchors": True, "writers": False, "profile": False}
    cases = CASES
    live = False
    maps = ("epinephrine_im", "fluid", "oxygen")
    gaps_declared = {
        "glucagon": "glucagon has no core contributor: the room restores with it what the beta blockade took, which "
                    "is a writer that changes another writer's RESPONSIVENESS, and the core has no interface for one",
        "steroid": "a steroid has no core target: the room gives it no acute physiological effect either, and the "
                   "biphasic recurrence it is given for is not represented here",
        "bronchodilator": "bronchospasm has no core target in THIS family: the airway obstruction writer belongs to "
                          "the asthma family, and lending one family's writer to another is a decision nobody took",
        "niv": fam.NIV_GAP,
        "intubation": fam.NIV_GAP,
        "bag_mask": fam.NIV_GAP,
    }
    #: Lo que una orden mapeada lleva y el contribuyente NO lee. Declarado, nunca en silencio.
    NOT_READ = {"epinephrine_im": ("dose_mg", "route", "site"),
                "fluid": ("the capillary leak of a distributive reaction: the crystalloid kernel is the common one",)}
    witness: str = "CENTER_REFERENCE"
    #: Si la adrenalina se mapea por la vía ALTERNATIVA (el soporte vasoconstrictor) en vez de por el alivio.
    drug_path: str = "RELIEVES_THE_BURDEN"
    #: El caso con el que se construyó. La vía alternativa lo NECESITA —su escritor lleva la respuesta del receptor
    #: en su construcción, y ésa es del caso—, así que un adaptador de esa vía sin caso falla cerrado en vez de
    #: tomar el primero de la lista.
    case_id: str | None = None

    @classmethod
    def development(cls, *, witness_name: str = "CENTER_REFERENCE",
                    drug_path: str = "RELIEVES_THE_BURDEN",
                    case_id: str | None = None) -> "DistributiveAdapter":
        witness(witness_name)
        if drug_path not in ("RELIEVES_THE_BURDEN", "ADDS_VASOCONSTRICTOR_SUPPORT"):
            raise CoreInvariantError(f"las dos vías del fármaco son RELIEVES_THE_BURDEN y "
                                     f"ADDS_VASOCONSTRICTOR_SUPPORT, no {drug_path!r}")
        if case_id is not None and case_id not in cls.cases:
            raise CoreInvariantError(f"{case_id!r} no es un caso certificado de {cls.family}")
        adapter = cls()
        adapter.witness = witness_name
        adapter.drug_path = drug_path
        adapter.case_id = case_id
        return adapter

    # -- el arribo, con su negativa declarada --------------------------------------------------------------------

    def arrival_refusals(self, case_id: str) -> list:
        return arrival.refusals(self.family, case_id)

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        """El arribo autorizado, con la carga vasodilatadora de llegada **derivada de la gravedad autorizada**.

        No es un número por caso: es la gravedad que el banco escribe, por la única magnitud nueva de la familia. Y
        como la composición del núcleo está normalizada en el arribo, declararla **no cambia** la presión de llegada:
        la presión autorizada sigue siendo la escala del mapeo aceptado.
        """
        point = fam.require_point(point, family=self.family, call="anchors")
        values = witness(self.witness)
        severity = self.authored_severity(case_id)
        return arrival.anchors(self.family, case_id, fam.arrival_point(point, family=self.family, call="anchors"),
                               arrival_vasodilatory_burden=severity * values["burden_per_severity"])

    def authored_severity(self, case_id: str) -> float:
        case = arrival.bank_case(self.family, case_id)
        return float(((case.get("engine") or {}).get("anaphylaxis") or {}).get("severity", 1.0))

    def beta_blocked(self, case_id: str) -> bool:
        case = arrival.bank_case(self.family, case_id)
        return bool(((case.get("engine") or {}).get("anaphylaxis") or {}).get("beta_blocked", False))

    def responsiveness(self, case_id: str) -> float:
        """La respuesta del receptor: la aprobada de la sala para un paciente beta-bloqueado, o 1."""
        return float(_room().BETA_BLOCKED_RESPONSE) if self.beta_blocked(case_id) else 1.0

    # -- el perfil ------------------------------------------------------------------------------------------------

    def profile(self, point: str):
        """El punto de referencia común con el lector de la carga declarado, y el del soporte si la vía lo pide."""
        point = fam.require_point(point, family=self.family, call="profile")
        values = witness(self.witness)
        changes = {"vasodilatory_burden_to_tone_gain": values["burden_to_tone_gain"]}
        if self.drug_path == "ADDS_VASOCONSTRICTOR_SUPPORT":
            import runtime_tone_support as tone
            from clinical_core import vascular_support as vs
            changes[tone.PROFILE_FIELD] = float(vs.witness("CENTER_REFERENCE")["tone_gain"])
        return dataclasses.replace(ar.common_profile(), **changes)

    def snapshot(self, point: str = fam.COMMITTED) -> fam.ShadowParameterSnapshot:
        point = fam.require_point(point, family=self.family, call="snapshot")
        values, room = witness(self.witness), _room()
        provenance = (
            f"phase5_families.distributive.WITNESSES[{self.witness!r}] = {values}: a test witness of the "
            f"DEVELOPMENT REGION {{name: bounds}} = { {name: spec['bounds'] for name, spec in REGION.items()} }, "
            f"not a selection, not approved and not clinical truth ({PROVISIONAL})",
            f"the room's approved magnitudes, reused unchanged: progression {room.PROGRESSION_PER_MIN}, uptake "
            f"{room.IM_UPTAKE_PER_MIN}, effect per dose {room.EFFECT_PER_DOSE}, relief {room.RELIEF_PER_MIN}, "
            f"clearance {room.CLEARANCE_PER_MIN}, beta-blocked response {room.BETA_BLOCKED_RESPONSE} "
            "(anaphylaxis_reaction.py, faculty decisions 2026-09-20)",
            f"drug path: {self.drug_path} -- {DRUG_PATH_ALTERNATIVES[self.drug_path][:120]}",
            WHAT_THE_CORE_MUST_NOT_REPRODUCE)
        if self.drug_path == "ADDS_VASOCONSTRICTOR_SUPPORT":
            provenance += (f"phase5_families.distributive.ALTERNATIVE_PEAK_SUPPORT = {ALTERNATIVE_PEAK_SUPPORT}: "
                           f"{ALTERNATIVE_PEAK_SUPPORT_NOTE}",)
        return fam.ShadowParameterSnapshot(f"anaphylaxis_{self.witness.lower()}_{self.drug_path.lower()}",
                                           self.family, fam.COMMITTED, provenance)

    # -- los escritores y el mapeo de órdenes --------------------------------------------------------------------

    def writers(self, case_id: str, point: str, state: Mapping | None = None) -> tuple:
        point = fam.require_point(point, family=self.family, call="writers")
        values, room = witness(self.witness), _room()
        responsiveness = 1.0 if self.drug_path == "ADDS_VASOCONSTRICTOR_SUPPORT" \
            else self.responsiveness(case_id)
        return (AnaphylacticReaction(
            f"p5-anaphylaxis-{case_id}", self.authored_severity(case_id), values["burden_per_severity"],
            room.PROGRESSION_PER_MIN, room.EFFECT_PER_DOSE, room.RELIEF_PER_MIN, room.IM_UPTAKE_PER_MIN,
            room.CLEARANCE_PER_MIN, responsiveness, room.RESOLVED),)

    def interventions(self, mirrored: Sequence, state: Mapping | None = None) -> tuple:
        from clinical_core import legacy_adapter
        from clinical_core.interventions.oxygen import Oxygen
        import family_engine
        room = _room()
        built, deliveries, stops, gaps = [], [], [], []
        for event in sorted(mirrored, key=lambda item: (item.minute, item.order_id)):
            kind = event.kind
            if kind == "oxygen":
                built.append(Oxygen(event.order_id, event.minute, event.fio2_after))
            elif kind == "fluid":
                operation = (event.action or {}).get("operation")
                if operation == "stop":
                    stops.append(((event.minute, 0), event.order_id))
                    continue
                if operation is not None:
                    gaps.append({"order_id": event.order_id, "kind": kind,
                                 "why": f"fluid operation {operation!r} has no core equivalent"})
                    continue
                begins = (event.receipt or {}).get("delivery_starts_at_min")
                deliveries.append(legacy_adapter.Delivery(
                    (event.minute, 0), kind, event.order_id, event.minute, event.action,
                    event.minute if begins is None else float(begins)))
            elif kind == "epinephrine_im":
                if self.drug_path == "ADDS_VASOCONSTRICTOR_SUPPORT":
                    if self.case_id is None:
                        raise CoreInvariantError(
                            "la vía del soporte vasoconstrictor lleva la respuesta del receptor en la construcción "
                            "de su escritor, y ésa es del caso: este adaptador no declara ninguno")
                    built.append(AdrenalineVasoconstrictorSupport(
                        event.order_id, int(event.minute) + 1, ALTERNATIVE_PEAK_SUPPORT, room.IM_UPTAKE_PER_MIN,
                        room.CLEARANCE_PER_MIN, self.responsiveness(self.case_id)))
                else:
                    built.append(IntramuscularAdrenaline(event.order_id, int(event.minute) + 1))
            elif kind in legacy_adapter.NOT_PHYSIOLOGICAL:
                continue
            else:
                gaps.append({"order_id": event.order_id, "kind": kind,
                             "why": self.gaps_declared.get(kind, "no core intervention for this order type")})
        built.extend(legacy_adapter.delivery_contributors(deliveries, stops, family_engine.GI_BLEED))
        return tuple(built), gaps


# -- La lectura -----------------------------------------------------------------------------------------------------

def order_of(kind: str, minute: int, order_id: str | None = None, fio2: float = 0.21, **payload):
    import runtime_shadow as rs
    return rs.MirroredAction(order_id or f"p5-{kind}", int(minute), kind, {"type": kind, **payload}, {}, fio2)


def adrenaline(minute: int = 5, order_id: str = "p5-epi", dose_mg: float = 0.5):
    return order_of("epinephrine_im", minute, order_id, dose_mg=dose_mg, route="IM")


def crystalloid(minute: int = 5, order_id: str = "p5-fluid", volume_ml: float = 500.0,
                administration_duration_min: float = 15.0):
    return order_of("fluid", minute, order_id, volume_ml=volume_ml,
                    administration_duration_min=administration_duration_min)


def course(case_id: str = CASES[0], events: Sequence = (), *, witness_name: str = "CENTER_REFERENCE",
           drug_path: str = "RELIEVES_THE_BURDEN", minutes: int = COURSE_MINUTES) -> dict:
    """Una corrida de la familia distributiva por el núcleo común."""
    from clinical_core import derived as dv
    from clinical_core.integration import run as core_run
    adapter = DistributiveAdapter.development(witness_name=witness_name, drug_path=drug_path, case_id=case_id)
    anchors = adapter.anchors(case_id, fam.COMMITTED)
    profile = adapter.profile(fam.COMMITTED)
    built, gaps = adapter.interventions(list(events))
    items = tuple(adapter.writers(case_id, fam.COMMITTED)) + tuple(built)
    trajectory = core_run(anchors, items, minutes, profile)
    rows = []
    for index, state in enumerate(trajectory.states):
        derived = dv.derive(state, anchors, profile)
        rows.append({"minute": index, "sbp": float(derived.sbp), "dbp": float(derived.dbp),
                     "map": float(derived.map), "pulse_rate_bpm": float(derived.pulse_rate_bpm),
                     "spo2": float(derived.spo2), "crt_s": float(derived.crt_s),
                     "lactate": float(derived.lactate),
                     "delivery_rel": float(dv.delivery_rel_of(state, anchors, profile)),
                     "vasodilatory_burden": float(state.aux.vasodilatory_burden),
                     "vasoconstrictor_support": float(state.aux.vasoconstrictor_support or 0.0),
                     "tone": float(state.T)})
    return {"case_id": case_id, "witness": witness_name, "drug_path": drug_path, "minutes": minutes,
            "arrival_burden": float(anchors.arrival_vasodilatory_burden), "gaps": gaps, "rows": rows,
            "status": PROVISIONAL}


def pathways_moved(case_id: str = CASES[0], *, minutes: int = COURSE_MINUTES, **options) -> dict:
    """Cuántas vías comunes mueven las propias órdenes de esta familia, medido orden por orden.

    Es la medida con la que la cola de familias se ordenó, hecha aquí sobre la corrida y no citada: un canal cuenta
    cuando la corrida con la orden difiere de la corrida sin ella en algún minuto del encuentro.
    """
    payloads = {"epinephrine_im": adrenaline, "fluid": crystalloid,
                "oxygen": lambda minute=5: order_of("oxygen", minute, "p5-oxygen", fio2=0.40)}
    base = course(case_id, [], minutes=minutes, **options)["rows"]
    found = {}
    for kind, make in payloads.items():
        treated = course(case_id, [make()], minutes=minutes, **options)["rows"]
        moved = sorted(field for field in READING
                       if any(abs(a[field] - b[field]) > 1e-9 for a, b in zip(treated, base)))
        found[kind] = {"channels": moved, "count": len(moved)}
    union = sorted({channel for row in found.values() for channel in row["channels"]})
    return {"case_id": case_id, "by_order": found, "union": union, "common_pathways_moved": len(union)}


def the_untreated_course(case_id: str = CASES[0], *, minutes: int = 25, **options) -> dict:
    """Los veinticinco minutos sin tratar, que es la ventana con la que la sala describe su propia progresión.

    La comparación con la sala se publica como **diferencia**, no como objetivo: el núcleo no reproduce la ecuación de
    la sala a propósito, así que que las dos presiones no coincidan es el contrato y no un defecto.
    """
    room = _room()
    rows = course(case_id, [], minutes=minutes, **options)["rows"]
    authored = arrival.truth(FAMILY, case_id)
    adapter = DistributiveAdapter.development(**{k: v for k, v in options.items()
                                                 if k in ("witness_name", "drug_path")})
    severity = adapter.authored_severity(case_id)
    room_drop = room.SBP_PER_SEVERITY * room.PROGRESSION_PER_MIN * minutes
    return {"case_id": case_id, "minutes": minutes,
            "arrival_sbp": rows[0]["sbp"], "final_sbp": rows[-1]["sbp"],
            "core_sbp_drop": round(rows[0]["sbp"] - rows[-1]["sbp"], 4),
            "the_room_would_drop": round(room_drop, 4),
            "the_room_rule": f"anaphylaxis_reaction.SBP_PER_SEVERITY = {room.SBP_PER_SEVERITY} mmHg per unit of "
                             f"severity from the arrival severity, with the severity rising "
                             f"{room.PROGRESSION_PER_MIN} per minute",
            "arrival_severity": severity,
            "burden_at_arrival": rows[0]["vasodilatory_burden"],
            "burden_at_the_end": rows[-1]["vasodilatory_burden"],
            "flow_is_preserved_or_raised": rows[-1]["delivery_rel"] >= rows[0]["delivery_rel"] or
                                           rows[-1]["crt_s"] <= rows[0]["crt_s"],
            "authored_arrival_sbp": float(authored["sbp"]),
            "the_arrival_pressure_is_unchanged": rows[0]["sbp"] == float(authored["sbp"]),
            "says": "the core produces its pressure from a CAUSE through the certified path and the room produces it "
                    "from its own severity equation: the two drops are published side by side as a difference, never "
                    "as a target this stage fitted"}


#: El único testigo en el que el núcleo ejecuta las DOS vías del fármaco, medido por `guard_feasibility` y no elegido:
#: en el central y en el alto, la guarda del tono refusa la vía del soporte vasoconstrictor antes de ejecutar.
COMPARABLE_WITNESS = "LOW"


def drug_path_comparison(case_id: str = CASES[0], *, minute: int = 5, minutes: int = COURSE_MINUTES,
                         witness_name: str = COMPARABLE_WITNESS) -> dict:
    """Las dos vías del fármaco, medidas una al lado de la otra. **Ninguna elegida.**

    La comparación se hace en el **único** testigo en el que el núcleo ejecuta las dos: en los otros dos, la guarda
    del tono refusa la vía del soporte vasoconstrictor antes de ejecutar nada. Que la comparación sólo sea posible en
    un rincón de la región **es parte del resultado** y no una elección de testigo.
    """
    found = {}
    for path in ("RELIEVES_THE_BURDEN", "ADDS_VASOCONSTRICTOR_SUPPORT"):
        rows = course(case_id, [adrenaline(minute)], witness_name=witness_name, drug_path=path,
                      minutes=minutes)["rows"]
        base = course(case_id, [], witness_name=witness_name, drug_path=path, minutes=minutes)["rows"]
        first = next((row["minute"] for row, other in zip(rows, base)
                      if abs(row["map"] - other["map"]) > 1e-9), None)
        found[path] = {
            "first_difference_in_the_map": first,
            "map_at_arrival": round(rows[0]["map"], 3),
            "best_map": round(max(row["map"] for row in rows), 3),
            "minute_of_the_best_map": max(rows, key=lambda row: row["map"])["minute"],
            "map_at_the_end": round(rows[-1]["map"], 3),
            "the_coordinate_it_writes": ("vasodilatory_burden" if path == "RELIEVES_THE_BURDEN"
                                         else "vasoconstrictor_support"),
            "burden_at_the_end": round(rows[-1]["vasodilatory_burden"], 6),
            "support_at_the_end": round(rows[-1]["vasoconstrictor_support"], 6),
        }
    return {"case_id": case_id, "ordered_at": minute, "minutes": minutes, "witness": witness_name,
            "by_path": found, "chosen": None, "alternatives": dict(DRUG_PATH_ALTERNATIVES),
            "comparable_only_at": COMPARABLE_WITNESS,
            "why_only_there": "the tone guard of the core refuses the vasoconstrictor path at the centre and high "
                              "witnesses before executing anything (see guard_feasibility)",
            "both_are_seen": all(row["first_difference_in_the_map"] is not None for row in found.values())}


def witness_separation(case_id: str = CASES[0], *, field: str = "map", minutes: int = COURSE_MINUTES,
                       events: Sequence | None = None, resolution: float = 1.0, **options) -> dict:
    """La sensibilidad: cuántas lecturas distintas dan los testigos **que el núcleo ejecuta**, en coma flotante y en
    la pantalla. Un testigo que la guarda del tono refusa no se mide: se declara refusado, con el motivo del núcleo."""
    given = list(events) if events is not None else [adrenaline()]
    floats, screens, finals, peaks, refused = {}, {}, {}, {}, {}
    for name in WITNESS_NAMES:
        try:
            rows = course(case_id, given, witness_name=name, minutes=minutes, **options)["rows"]
        except CoreInvariantError as error:
            refused[name] = str(error)
            continue
        floats[name] = tuple(round(row[field], 9) for row in rows)
        screens[name] = tuple(round(row[field] / resolution) for row in rows)
        finals[name] = round(rows[-1][field], 3)
        peaks[name] = round(max(row[field] for row in rows), 3)
    return {"case_id": case_id, "field": field, "resolution": resolution, "witnesses": list(WITNESS_NAMES),
            "measured_witnesses": sorted(finals), "refused_by_the_core": refused,
            "distinct_readings": len(set(floats.values())),
            "distinct_observable_readings": len(set(screens.values())),
            "final_by_witness": finals, "peak_by_witness": peaks,
            "span": round(max(finals.values()) - min(finals.values()), 3) if finals else None,
            "peak_span": round(max(peaks.values()) - min(peaks.values()), 3) if peaks else None,
            "says": ("the witnesses converge at the end of the encounter and separate at the PEAK: by minute "
                     f"{minutes} the reaction has climbed back to about its arrival severity in every witness, so "
                     "the reading that distinguishes them is the best the treatment reached, not the last one")}


# -- La elección entre sepsis y anafilaxia, MEDIDA ---------------------------------------------------------------

CHOSEN = "anaphylaxis"
NOT_CHOSEN = "sepsis"


def the_choice() -> dict:
    """El criterio del encargo —«su capacidad para ejercitar los mecanismos comunes»— medido en las dos candidatas.

    Lo que se mide de cada una: si existe en el banco, cuántos casos y acciones definitivas declara, cuántos cursos
    distingue la sala en su mejor arribo (la compuerta de la secuencia única, mínimo dos), cuántas vías comunes mueven
    sus órdenes y qué coordenadas comunes `UNSET` ejercitaría. Lo de la sepsis no es una cifra baja: es que **no hay
    nada que medir**, y eso es el resultado.
    """
    import clinical_cases
    import test_next_family_analysis as nfa
    families = clinical_cases.FAMILIES
    found = {}
    for name in (CHOSEN, NOT_CHOSEN):
        if name not in families:
            found[name] = {"in_the_bank": False, "cases": 0, "definitive_actions": [],
                           "best_arrival_distinct_courses": None, "common_pathways_moved": None,
                           "unset_coordinates_it_would_exercise": [],
                           "what_opening_it_would_take": "authoring new clinical content -- cases, an arrival, a "
                                                         "faculty diagnosis and a set of definitive actions -- which "
                                                         "is a faculty decision and not the experimental development "
                                                         "of a family"}
            continue
        variants = families[name]["variants"]
        actions = sorted({action for variant in variants
                          for action in (variant.get("engine") or {}).get("definitive_actions", ())})
        arrivals = nfa.arrivals_of(name)
        found[name] = {
            "in_the_bank": True, "cases": len(variants), "definitive_actions": actions,
            "best_arrival_distinct_courses": arrivals["best_arrival_distinct_courses"],
            "passes_the_single_sequence_gate":
                arrivals["best_arrival_distinct_courses"] >= nfa.MINIMUM_DISTINGUISHABLE_MANAGEMENTS,
            "common_pathways_moved": pathways_moved(CASES[0])["common_pathways_moved"],
            "unset_coordinates_it_would_exercise": ["AuxiliaryState.vasodilatory_burden",
                                                    "CoreProfile.vasodilatory_burden_to_tone_gain"],
            "what_opening_it_would_take": "a development adapter and one new magnitude; the core already holds its "
                                          "authored arrivals and the slot of that magnitude "
                                          "(distributive_tone.UNSET_MAGNITUDES['anaphylaxis_tone_loss'])",
        }
    return {"criterion": "the capacity to exercise the common mechanisms (encargo docente del 2026-12-22)",
            "candidates": found, "chosen": CHOSEN, "not_chosen": NOT_CHOSEN,
            "why": "anaphylaxis is a bank family with two authored cases and the only candidate measured so far that "
                   "passes the single-sequence gate AND exercises a common coordinate no migrated family touches; "
                   "sepsis is not a bank family at all, so there is nothing of it to measure",
            "and_only_one_is_opened": "the encargo says to open ONE, and one is opened"}


def unset_coordinate_now_exercised(case_id: str = CASES[0], **options) -> dict:
    """`TD-344`, medida otra vez: la coordenada que ninguna familia migrada ejercitaba."""
    rows = course(case_id, [adrenaline()], **options)["rows"]
    values = [row["vasodilatory_burden"] for row in rows]
    return {"coordinate": "AuxiliaryState.vasodilatory_burden",
            "reader": "CoreProfile.vasodilatory_burden_to_tone_gain",
            "what_td_344_measured": "0.0 in the ten published runs, and the reader UNSET in the six profiles",
            "min": round(min(values), 6), "max": round(max(values), 6),
            "span": round(max(values) - min(values), 6), "moved": (max(values) - min(values)) > 0.0,
            "the_reader_is_declared_in_this_run": True,
            "the_committed_profiles_are_untouched": all(
                getattr(adapter.profile(fam.COMMITTED), "vasodilatory_burden_to_tone_gain", None) is None
                for adapter in fam.ADAPTERS.values())}


# -- La frontera que el propio núcleo pone: su guarda del tono --------------------------------------------------

#: Lo que el núcleo refusa **antes de ejecutar** cuando el objetivo de tono alcanzable pasa de su guarda. No es una
#: preferencia de esta capa: es `P2X-1`, «strict and unconditional».
GUARD_REFUSAL = "the tone target's largest reachable value"


def _runs(case_id: str, *, witness_name: str, drug_path: str, minutes: int = 30) -> tuple:
    """(corre, motivo): si el núcleo ejecuta esa combinación, y si no, el motivo que él mismo da."""
    try:
        course(case_id, [adrenaline()], witness_name=witness_name, drug_path=drug_path, minutes=minutes)
    except CoreInvariantError as error:
        return False, str(error)
    return True, None


def guard_feasibility(case_id: str = CASES[0], *, minutes: int = 30) -> dict:
    """Qué combinaciones de testigo y de vía **el núcleo ejecuta**, y cuáles refusa por su propia guarda del tono.

    Es la misma pregunta que la factibilidad conjunta de la hemorragia digestiva, en esta familia: la región se
    declara por fisiología y **el núcleo decide qué parte de ella es ejecutable**. Lo que esta medición publica no es
    un punto elegido, es la frontera.
    """
    from clinical_core import vascular_support as vs
    rows = {}
    for name in WITNESS_NAMES:
        for path in ("RELIEVES_THE_BURDEN", "ADDS_VASOCONSTRICTOR_SUPPORT"):
            runs, why = _runs(case_id, witness_name=name, drug_path=path, minutes=minutes)
            rows[f"{name}/{path}"] = {"runs": runs, "refused_because": why,
                                      "refused_by_the_tone_guard": bool(why and GUARD_REFUSAL in why)}
    admissible = sorted(key for key, row in rows.items() if row["runs"])
    return {"case_id": case_id, "crosses": rows, "admissible": admissible,
            "admissible_count": len(admissible), "of": len(rows),
            "the_guard": "clinical_core.integration._vascular_tone (P2X-1): T's guard is 3.0 and the check is strict "
                         "and unconditional, so a combination whose largest reachable tone target reaches it is "
                         "refused BEFORE execution and never shaped by a clamp",
            "the_vasoconstrictor_witness_used": vs.witness("CENTER_REFERENCE")["tone_gain"],
            "says": "the declared region is bounded by the core's own guard and not by a preference of this layer: "
                    "the high corner is not executable, and which part is admissible is measured, never chosen"}


#: La parte de la región que el núcleo ejecuta, MEDIDA (`guard_feasibility`) y no declarada a mano.
ADMISSIBLE_NOTE = ("the HIGH witness of this region is NOT executable: at burden_per_severity 2.0 and "
                   "burden_to_tone_gain 1.0 the largest reachable tone target is 4.5 against T's guard of 3.0, and "
                   "the core refuses it before executing. The region keeps its declared bounds -- they are the "
                   "core's own probe gains and the identity -- and the executable part of it is published beside "
                   "them")
