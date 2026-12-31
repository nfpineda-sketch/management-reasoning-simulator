"""La SEXTA familia: la infección con compromiso respiratorio sobre el MISMO núcleo común.

POR QUÉ ÉSTA, con la medición al lado y no por preferencia clínica. `phase5_families.sixth_census.the_sixth()` mide
las doce familias del banco contra los cinco acoplamientos comunes que, medido, no dispara ninguna familia, y la
neumonía gana por una distancia que no necesita interpretación: **estrena tres** (`systemic_stress`, `oxygen_demand`
y `respiratory_distress`) frente a **uno** de las otras dos candidatas que la compuerta de la secuencia única
admite, y es la **única** candidata cuyo banco escribe una fiebre (39,1 °C y 37,8 °C). El cólico renal —la familia
que además declara el antipirético y la analgesia como acciones definitivas— queda **descartado por la compuerta**,
no por preferencia: su mejor arribo ofrece **un** curso que la sala distingue de esperar y el mínimo es dos.

QUÉ ESTRENA, que es el valor de esta familia y no su interés clínico aislado. Un solo valor autorizado del banco —la
temperatura— alimenta **dos** acoplamientos comunes que nunca habían disparado, y los dos por interfaces que el
núcleo ya certifica:

* `aux.systemic_stress` (P2V-1), cuyo propio núcleo dice de sí mismo «no family writer exists, so no rate of rise or
  resolution is declared» y nombra `temperature_to_stress` entre sus entradas candidatas, «UNSET and not approved»;
* `aux.oxygen_demand` (P2E-2), cuya interfaz de escritura dice de sí misma: *«The factors themselves (sepsis,
  **fever**, seizure) are TBD»*. La fiebre no es una analogía de esta capa: es el ejemplo que el núcleo escribe donde
  declara el hueco.

Y el trabajo respiratorio autorizado alimenta el tercero, `aux.respiratory_distress` (P2T-1), **sin elegir ninguna
magnitud**: el núcleo ya publica la región ordinal del trabajo respiratorio (`CANDIDATE_REGIONS`) y esta capa toma un
punto **dentro de esa región del núcleo**, no un número propio.

LA ARQUITECTURA ES LA CERTIFICADA. El par «escritor de la enfermedad + señal del tratamiento» es el del edema y el de
la anafilaxia (P2P-1): la infección **posee** su fiebre y escribe sus dos consecuencias comunes; el antipirético
**publica una señal y no escribe nada**, y la infección la oye por la interfaz de señales del núcleo
(`responds_to` / `heard`). La caída de la fiebre la calcula **la propia función de la sala**
(`antipyretics.temperature`, decisión docente 14 del 2026-09-21), no una reimplementación.

LO QUE EL NÚCLEO NO DEBE REPRODUCIR. La sala mueve la SpO₂ y la frecuencia respiratoria directamente desde su propio
índice de pulmón (`family_engine`, rama `pneumonia`). Aquí la fiebre produce una **causa** —estrés y demanda— y lo
observable lo produce la vía certificada. Que las dos trayectorias no coincidan es el contrato, no un defecto.

LO QUE NO HACE. No edita `clinical_core/`. No registra la familia: `runtime_shadow_families.ADAPTERS` no la contiene
y `runtime_shadow.LIVE_FAMILIES` no la nombra. No elige ninguna magnitud. No toca ninguna pantalla ni autoridad.
"""
from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass
from typing import Mapping, Sequence

from clinical_core import acs_reference as ar
from clinical_core import respiratory_distress as rd
from clinical_core import systemic_stress as ss
from clinical_core.integration import Contribution, Contributor, Signal, register
from clinical_core.provenance import CoreEvent, DemandModifier, SourceKind, SystemicStressChange
from clinical_core.state import CoreInvariantError

import runtime_shadow_families as fam
from . import arrival

FAMILY = "pneumonia"
#: Los dos casos autorizados del banco. Los dos se anclan: `arrival.refusals` devuelve vacío para ambos.
CASES = ("pneumonia_46f", "pneumonia_83m")
#: La señal de familia: una dosis de referencia de antipirético ha empezado a absorberse.
ANTIPYRETIC_GIVEN = "pneumonia_antipyretic"
PROVISIONAL = "PROVISIONAL_EXPERIMENTAL_CANDIDATE_WITHOUT_AUTHORITY_AND_NOT_CLINICALLY_VALIDATED"


def _room():
    """El modelo de antipiréticos de la sala, ya aprobado. Esta capa lo **usa**, no lo copia."""
    import antipyretics as antipyretics_module
    return antipyretics_module


#: El agente de referencia de la señal y su dosis, los de la propia sala. La señal no lleva carga útil, de modo que
#: **cada señal es una dosis de referencia**, exactamente como la reversión certificada del opioide y como la
#: adrenalina intramuscular del ciclo anterior. Va declarado en `NOT_READ`, nunca en silencio.
REFERENCE_AGENT = "paracetamol"
REFERENCE_ROUTE = "IV"


def reference_dose_mg() -> float:
    return float(_room().AGENTS[REFERENCE_AGENT]["reference_mg"])


def fever_threshold_c() -> float:
    """El umbral de fiebre de la sala. No es una magnitud de esta capa: es `antipyretics.NO_FEVER_BELOW_C`."""
    return float(_room().NO_FEVER_BELOW_C)


#: Lo que la sala ya tiene aprobado y esta capa reutiliza sin cambiar, con su ruta.
ROOM_APPROVED = {
    "no_fever_below_c": "antipyretics.NO_FEVER_BELOW_C: below this an antipyretic has nothing to bring down "
                        "(faculty decision 14 of 2026-09-21)",
    "max_drop_c": "antipyretics.AGENTS[agent]['max_drop_c']: the largest fall one reference dose buys",
    "onset_min": "antipyretics.AGENTS[agent]['onset_min'] (+ ORAL_EXTRA_ONSET_MIN for the oral route): when it works",
    "duration_min": "antipyretics.DURATION_MIN: the effect fades over about four hours, so the fever comes back",
    "temperature": "antipyretics.temperature(f, baseline): the temperature now. This layer CALLS it with a synthetic "
                   "state and does not reimplement it",
    "antibiotic_latency_min": "family_engine, branch `pneumonia`: the antibiotic has no effect until 60 minutes after "
                              "it is given, and then it acts on the room's lung and circulation indices",
}
#: Y lo que el núcleo **no debe** reproducir, citado de donde está escrito.
WHAT_THE_CORE_MUST_NOT_REPRODUCE = (
    "family_engine, branch `pneumonia`: `spo2 -= (effective_lung - 1) * 18` and `rr += (effective_lung - 1) * 18` -- "
    "the legacy family moves the saturation and the respiratory rate directly from its own lung index. The common "
    "core adds CAUSES (the systemic stress, the oxygen demand and the respiratory distress) and lets the certified "
    "paths produce the observable")


# -- La región de desarrollo ----------------------------------------------------------------------------------------

def _core_demand_probes() -> tuple:
    """Los factores de demanda que el **propio núcleo** ya sondea, reunidos y ordenados."""
    from clinical_core import distributive_tone as dt
    from clinical_core import lactate_adequacy as la
    return tuple(sorted({float(value) for value in tuple(dt.DEMANDS) + tuple(la.DEMAND_FACTORS) if value > 1.0}))


def highest_authored_fever_excess_c() -> float:
    """El mayor exceso de fiebre que el banco escribe para esta familia. Se **lee**, no se declara."""
    threshold = fever_threshold_c()
    excess = []
    for case_id in CASES:
        temperature = (arrival.bank_case(FAMILY, case_id).get("observable") or {}).get("temperature_c")
        excess.append(0.0 if temperature is None else max(0.0, float(temperature) - threshold))
    return max(excess)


def _demand_bounds() -> tuple:
    """La región del factor de demanda, **invertida de la rejilla del núcleo** y no escrita a mano.

    Los extremos son los factores de demanda que el núcleo ya sondea (el menor y el mayor por encima de 1), puestos
    sobre el **mayor exceso de fiebre que el banco escribe**: el extremo bajo es el factor por grado que lleva al
    paciente más febril del banco al menor sondeo del núcleo, y el alto, al mayor.
    """
    probes, excess = _core_demand_probes(), highest_authored_fever_excess_c()
    return (probes[0] - 1.0) / excess, (probes[-1] - 1.0) / excess


def _demand_centre() -> float:
    """Y el centro es el sondeo INTERMEDIO del núcleo sobre el mismo exceso, no el punto medio del intervalo."""
    probes, excess = _core_demand_probes(), highest_authored_fever_excess_c()
    middle = probes[len(probes) // 2] if len(probes) % 2 else probes[len(probes) // 2 - 1]
    return (middle - 1.0) / excess


#: Las cinco coordenadas de la región, cada una con su fundamento, su supuesto, su incertidumbre y su falsador.
#: **Sólo la primera no tiene los extremos derivados del propio núcleo**, y eso va dicho en su fila.
def region() -> dict:
    low_demand, high_demand = _demand_bounds()
    return {
        "stress_per_degree_c": {
            "bounds": (0.5, 2.0), "centre": 1.0,
            "unit": "units of the common systemic stress per °C of fever above the room's own fever threshold",
            "what": "how much COMMON systemic stress one degree of authored fever is. It is the only quantity of "
                    "this family whose ends are NOT derived from the core's own probes",
            "evidence": "nothing in the repository relates a temperature to the common stress, because the common "
                        "stress had no writer at all (P2V-1: `temperature_to_stress: UNSET and not approved (no "
                        "mapping)`). The CENTRE is the IDENTITY -- one degree of fever is one unit of stress -- "
                        "which is not a chosen magnitude but the absence of one, and the bounds are the same "
                        "declared halving and doubling of the identity with which the previous cycle bounded the "
                        "only new magnitude of the distributive family "
                        "(phase5_families.distributive.REGION['burden_per_severity'], bounds (0.5, 2.0))",
            "assumption": "the relation is linear and has no offset, so a patient at the room's fever threshold "
                          "carries no stress",
            "uncertainty": "wide: the stress has no clinical unit, only the shape of the sympathetic target it feeds",
            "confidence": 0.5,
            "falsifier": "a faculty reviewer finds the heart-rate course of an untreated fever implausible for this "
                         "arrival, or finds that bringing the fever down should move the rate more or less than it "
                         "does here",
        },
        "stress_to_sympathetic_gain": {
            "bounds": (ss.SYMPATHETIC_GAIN, ss.OTHER_GAIN), "centre": (ss.SYMPATHETIC_GAIN + ss.OTHER_GAIN) / 2.0,
            "unit": "sympathetic drive per unit of common systemic stress",
            "what": "the reader the committed profiles leave UNSET: it adds its gain times the absolute stress to "
                    "the sympathetic HR target, upstream of the common saturation and of the beta blockade",
            "evidence": "the two ends are the core's OWN declared probe gains, not new numbers: "
                        "`systemic_stress.SYMPATHETIC_GAIN` and `systemic_stress.OTHER_GAIN`, both SYNTHETIC_ONLY. "
                        "No committed profile declares any value",
            "assumption": "the composition is the published one and nothing respiratory reads the stress",
            "uncertainty": "wide; it is a reader of the core and not of this family, and promoting it is a core "
                           "decision",
            "confidence": 0.5,
            "falsifier": "a reviewer finds that the same fever gives an implausibly small or large rate change",
        },
        "wob_region_position": {
            "bounds": (0.0, 1.0), "centre": 0.5,
            "unit": "dimensionless position inside the core's OWN published candidate region for the authored label",
            "what": "which point of the core's ordinal region for the authored work of breathing the arrival distress "
                    "takes. It is not a magnitude of this family: the region is the core's",
            "evidence": "`respiratory_distress.CANDIDATE_REGIONS` publishes the region of each authored label and "
                        "`wob_ordering()` reports `ORDINAL_EVIDENCE_ONLY; WOB_NUMERIC_MAPPING_UNSET`. The CENTRE, "
                        "0.5, is the midpoint of that region, which for the label both cases of this family author "
                        "('Increased', region (0.0, 1.0)) is exactly the core's own representative point, 0.5",
            "assumption": "the position is the same for every case of the family: the authored label is what differs "
                          "between patients, not where inside its region they sit",
            "uncertainty": "wide, and ordinal by the core's own decision: only the order is evidence",
            "confidence": 0.5,
            "falsifier": "a reviewer finds the arrival respiratory rate of a patient with this authored work of "
                         "breathing implausible",
        },
        "distress_to_respiratory_drive_gain": {
            "bounds": (rd.RESPIRATORY_GAIN, rd.OTHER_GAINS[0]),
            "centre": (rd.RESPIRATORY_GAIN + rd.OTHER_GAINS[0]) / 2.0,
            "unit": "breaths/min-equivalent of excitatory respiratory drive per unit of distress",
            "what": "the distress reader of the respiratory drive, UNSET in every committed profile",
            "evidence": "the two ends are the core's OWN declared probe gains: `respiratory_distress."
                        "RESPIRATORY_GAIN` and the first of `respiratory_distress.OTHER_GAINS`, both SYNTHETIC_ONLY",
            "assumption": "the distress reaches the respiratory drive ONLY: `distress_to_sympathetic_gain` stays "
                          "UNSET on purpose, so the distress and the stress never write the same target",
            "uncertainty": "wide; it is a reader of the core",
            "confidence": 0.5,
            "falsifier": "a reviewer finds the arrival respiratory rate implausible for this arrival",
        },
        "demand_factor_per_degree_c": {
            "bounds": (low_demand, high_demand), "centre": _demand_centre(),
            "unit": "additional multiplier on metabolic oxygen demand per °C of fever above the room's threshold",
            "what": "the declared factor on the common oxygen demand that the fever is. The core leaves the factors "
                    "TBD and names fever among them",
            "evidence": f"the ends are NOT written by hand: they are the demand factors the core itself already "
                        f"probes above 1 ({_core_demand_probes()}, from `distributive_tone.DEMANDS` and "
                        f"`lactate_adequacy.DEMAND_FACTORS`) inverted over the highest fever excess the bank authors "
                        f"for this family ({highest_authored_fever_excess_c()} °C), and the centre is the core's "
                        f"intermediate probe over the same excess. No clinical figure is taken from anywhere",
            "assumption": "one factor, of kind `disease`, declared every minute while the fever lasts; a fever that "
                          "comes down lowers the factor, and the demand is the baseline times it",
            "uncertainty": "wide, and the region is a construction of the core's probes, not of clinical evidence",
            "confidence": 0.4,
            "falsifier": "a faculty reviewer finds the oxygen demand of a 39.1 °C fever implausible, or finds that "
                         "the demand should not be the path by which a fever costs a patient anything",
        },
    }


WITNESS_NAMES = ("LOW", "CENTER_REFERENCE", "HIGH")


def witness(name: str = "CENTER_REFERENCE") -> dict:
    """Un testigo de prueba de la región. **Ninguno está elegido, calibrado ni aprobado.**"""
    if name not in WITNESS_NAMES:
        raise CoreInvariantError(f"los testigos de esta familia son {list(WITNESS_NAMES)}, no {name!r}")
    key = {"LOW": 0, "CENTER_REFERENCE": None, "HIGH": 1}[name]
    point = {coordinate: (spec["centre"] if key is None else float(spec["bounds"][key]))
             for coordinate, spec in region().items()}
    problems = region_problems(point)
    if problems:
        raise CoreInvariantError(f"el testigo {name} no está dentro de la región de desarrollo: {problems}")
    return point


def distress_in_region(label: str, position: float) -> float:
    """Un punto dentro de la región que el **núcleo** publica para un rótulo de trabajo respiratorio autorizado.

    Dos negativas, por nombre y no por redondeo:

    * un rótulo que el orden del núcleo no tiene **no se traduce**;
    * una región **abierta por arriba** —la del rótulo más grave— no recibe un techo inventado. Ningún caso de esta
      familia la usa, y el día que una familia la use es una decisión, no un redondeo.
    """
    if label not in rd.CANDIDATE_REGIONS:
        raise CoreInvariantError(f"el orden de trabajo respiratorio del núcleo no tiene el rótulo {label!r}")
    if isinstance(position, bool) or not isinstance(position, (int, float)) or not math.isfinite(position) \
            or not 0.0 <= position <= 1.0:
        raise CoreInvariantError(f"la posición dentro de la región es una fracción en [0, 1], no {position!r}")
    low, high = rd.CANDIDATE_REGIONS[label]
    if high is None:
        raise CoreInvariantError(
            f"la región del núcleo para {label!r} es abierta por arriba ({low}, None): esta capa no le pone techo")
    return float(low) + (float(high) - float(low)) * float(position)


def region_problems(point: Mapping[str, float]) -> list:
    """Un punto que no nombra exactamente las coordenadas de la región, o que se sale, se rechaza por nombre."""
    spec_of = region()
    if set(point) != set(spec_of):
        return [f"a point names exactly {sorted(spec_of)}, not {sorted(point)}"]
    problems = []
    for name, spec in spec_of.items():
        value, (low, high) = point[name], spec["bounds"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                or not low <= value <= high:
            problems.append(f"{name} = {value!r} is outside the development region [{low}, {high}]")
    return problems


# -- Lo que la sala calcula, llamado y no copiado ---------------------------------------------------------------------

def room_temperature(baseline_c: float, dose_minutes: Sequence[int], minute: int) -> float:
    """La temperatura de este minuto, **por la propia función de la sala**, con un estado sintético.

    Cada minuto de dosis es una dosis de referencia del agente de referencia: la señal del núcleo no lleva carga útil
    y la dosis, el agente y la vía **no se leen**, lo mismo que en la reversión certificada del opioide.
    """
    room = _room()
    spec = room.AGENTS[REFERENCE_AGENT]
    onset = spec["onset_min"] + (room.ORAL_EXTRA_ONSET_MIN if REFERENCE_ROUTE == "PO" else 0)
    state = {"elapsed": max(0, int(minute)),
             "antipyretic_doses": [{"agent": REFERENCE_AGENT, "mg": reference_dose_mg(), "route": REFERENCE_ROUTE,
                                    "at": int(at), "onset": onset, "share": 1.0}
                                   for at in sorted(dose_minutes)]}
    return float(room.temperature(state, float(baseline_c)))


# -- Los escritores ----------------------------------------------------------------------------------------------

@register
@dataclass(frozen=True)
class FebrileInfection(Contributor):
    """La infección febril: posee su fiebre y escribe sus **dos** consecuencias comunes.

    Escribe el estrés sistémico común y declara un factor sobre la demanda de oxígeno común. **No** escribe la
    frecuencia cardíaca, ni la respiratoria, ni la presión, ni la saturación, ni el lactato: todos llegan por las vías
    certificadas del núcleo desde esas dos causas. Y no reproduce la ecuación de la sala, que mueve la saturación y la
    frecuencia respiratoria desde su propio índice de pulmón.

    Dos consecuencias de **una** causa no son un doble conteo: son dos coordenadas distintas, cada una con su
    procedencia, y `coordinates_written` las nombra para que una prueba pueda medir cada una por separado.
    """

    kind = SourceKind.DISEASE_MODULE
    type_name = "p5_febrile_infection"
    responds_to = frozenset({ANTIPYRETIC_GIVEN})
    #: Las coordenadas comunes que este escritor toca, por nombre. Ninguna pantalla las lee.
    coordinates_written = ("aux.systemic_stress", "aux.oxygen_demand")

    id: str
    arrival_temperature_c: float
    fever_threshold_c: float
    stress_per_degree_c: float
    demand_factor_per_degree_c: float
    #: Si este escritor declara el factor de demanda. Apagarlo es cómo se mide el estrés **solo**.
    writes_demand: bool = True
    #: Y si escribe el estrés. Apagarlo es cómo se mide la demanda **sola**.
    writes_stress: bool = True

    def __post_init__(self):
        for name in ("arrival_temperature_c", "fever_threshold_c"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise CoreInvariantError(f"{name} es un número finito que declara la corrida")
        for name in ("stress_per_degree_c", "demand_factor_per_degree_c"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                    or value <= 0.0:
                raise CoreInvariantError(f"{name} es un número finito positivo que declara la corrida")

    def fever_excess_at(self, minute: int, dose_minutes: Sequence[int]) -> float:
        """El exceso de fiebre al final de ``minute``: la temperatura de la sala menos su propio umbral."""
        temperature = room_temperature(self.arrival_temperature_c, dose_minutes, max(0, int(minute)))
        return max(0.0, temperature - float(self.fever_threshold_c))

    def stress_at(self, minute: int, dose_minutes: Sequence[int]) -> float:
        return self.fever_excess_at(minute, dose_minutes) * float(self.stress_per_degree_c)

    def demand_factor_at(self, minute: int, dose_minutes: Sequence[int]) -> float:
        return 1.0 + self.fever_excess_at(minute, dose_minutes) * float(self.demand_factor_per_degree_c)

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        if not state.R.pulse_present:
            return Contribution()
        doses = sorted(signal.since_minute for signal in self.heard(signals, ANTIPYRETIC_GIVEN)
                       if signal.since_minute <= minute)
        stress, demand = (), ()
        if self.writes_stress:
            change = self.stress_at(int(minute), doses) - self.stress_at(int(minute) - 1, doses)
            if change != 0.0:
                stress = (SystemicStressChange(
                    change, self.source, minute,
                    "febrile infection: the non-respiratory sympathetic activation of the fever"),)
        if self.writes_demand:
            factor = self.demand_factor_at(int(minute), doses)
            if factor != 1.0:
                demand = (DemandModifier(factor, "disease", self.source, minute,
                                         "febrile infection: the metabolic cost of the fever"),)
        return Contribution(systemic_stress=stress, demand=demand)


@register
@dataclass(frozen=True)
class Antipyretic(Contributor):
    """Antipirético: **publica la señal y no escribe nada**, como el tratamiento del edema y la adrenalina IM.

    Lo que su dosis hace lo decide quien la oye, que es el escritor de la familia. Esta clase no escribe ningún canal
    ni ninguna coordenada: su única salida es la señal y un evento.
    """

    kind = SourceKind.INTERVENTION
    type_name = "p5_antipyretic"

    id: str
    begins_at_minute: int

    def __post_init__(self):
        if isinstance(self.begins_at_minute, bool) or not isinstance(self.begins_at_minute, int) \
                or self.begins_at_minute < 1:
            raise CoreInvariantError("una dosis de antipirético empieza en un minuto >= 1")

    def signals(self, minute):
        if minute < self.begins_at_minute:
            return ()
        return (Signal(ANTIPYRETIC_GIVEN, self.source, self.begins_at_minute),)

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        if minute != self.begins_at_minute:
            return Contribution()
        return Contribution(events=(CoreEvent("treatment_started", self.source, minute, "info", "intervention",
                                              "not applicable", "antipyretic given"),))


# -- El adaptador de desarrollo ----------------------------------------------------------------------------------

#: Los minutos del encuentro de esta familia, el mismo alcance publicado que el resto.
COURSE_MINUTES = 60
#: Lo que la lectura devuelve de cada minuto.
READING = ("sbp", "dbp", "map", "pulse_rate_bpm", "respiratory_rate", "spo2", "crt_s", "lactate", "delivery_rel",
           "systemic_stress", "respiratory_distress", "oxygen_demand", "debt")
#: Las clases de orden que la sala tiene para esta familia, más el antipirético, que la sala acepta en cualquier
#: familia y es la única orden que toca la fiebre.
ORDER_KINDS = ("antibiotics", "oxygen", "fluid", "antipyretic", "niv", "intubation", "bag_mask")


class FebrileInfectionAdapter(fam.RuntimeFamilyAdapter):
    """La infección con compromiso respiratorio sobre el núcleo común. **No registrada.**

    Mapea tres órdenes —el antipirético por la señal de familia, el oxígeno por la vía común de oxigenación y el
    cristaloide por la **misma** implementación común que usa la hemorragia digestiva— y declara las otras cuatro,
    cada una con la razón por la que el núcleo no las lee. La acción definitiva de la familia, el antibiótico, es
    una de las declaradas, y su razón está **medida**.
    """

    family = FAMILY
    version = "pneumonia/P5-1F"
    #: *[`TD-960`]* Si el punto de desarrollo **elige un valor** en cada llamada. Medido, no afirmado:
    #: `test_adapter_point_contract.py` lo vuelve a derivar llamando con los cuatro nombres declarados.
    reads_point = {"anchors": True, "writers": False, "profile": False}
    cases = CASES
    live = False
    maps = ("antipyretic", "oxygen", "fluid")
    gaps_declared = {
        "antibiotics": "the antibiotic has no core target AND, measured, nothing to reach inside the encounter: the "
                       "room gives it no effect until 60 minutes after it is given and then acts on its own lung and "
                       "circulation indices, for which this family has no common writer. The room itself does not "
                       "distinguish it from waiting in either arrival "
                       "(sixth_census.gate_row('pneumonia')), so mapping it would be mapping a no-op",
        "niv": fam.NIV_GAP,
        "intubation": fam.NIV_GAP,
        "bag_mask": fam.NIV_GAP,
    }
    #: Lo que una orden mapeada lleva y el contribuyente NO lee. Declarado, nunca en silencio.
    NOT_READ = {"antipyretic": ("agent", "dose_mg", "route"),
                "fluid": ("the pneumonia circulation kernel of the room: the crystalloid kernel used here is the "
                          "common one, the same the GI family uses",)}
    witness: str = "CENTER_REFERENCE"
    #: La reserva de extracción del núcleo que el perfil declara, o ``None`` para la del punto común de referencia.
    #: **No es una coordenada de la región**: es un lector del núcleo que los perfiles comprometidos no acuerdan.
    extraction_reserve: float | None = None
    #: Qué consecuencia escribe la infección. Las tres combinaciones existen para poder **medir** cada vía sola.
    writes_demand: bool = True
    writes_stress: bool = True

    @classmethod
    def development(cls, *, witness_name: str = "CENTER_REFERENCE", extraction_reserve: float | None = None,
                    writes_demand: bool | None = None,
                    writes_stress: bool | None = None) -> "FebrileInfectionAdapter":
        """``None`` en las dos banderas significa **el valor por omisión de la clase**, que es el único sitio donde
        está escrito: un segundo literal aquí sería un segundo valor por omisión que nadie puede cambiar."""
        witness(witness_name)
        if extraction_reserve is not None:
            if isinstance(extraction_reserve, bool) or not isinstance(extraction_reserve, (int, float)) \
                    or not math.isfinite(extraction_reserve) or extraction_reserve <= 0.0:
                raise CoreInvariantError("la reserva de extracción es un número finito positivo")
        adapter = cls()
        adapter.witness = witness_name
        adapter.extraction_reserve = None if extraction_reserve is None else float(extraction_reserve)
        adapter.writes_demand = cls.writes_demand if writes_demand is None else bool(writes_demand)
        adapter.writes_stress = cls.writes_stress if writes_stress is None else bool(writes_stress)
        return adapter

    # -- el arribo, con su negativa declarada --------------------------------------------------------------------

    def arrival_refusals(self, case_id: str) -> list:
        return arrival.refusals(self.family, case_id)

    def authored_temperature(self, case_id: str) -> float:
        value = (arrival.bank_case(self.family, case_id).get("observable") or {}).get("temperature_c")
        if value is None:
            raise CoreInvariantError(f"{case_id!r} no escribe una temperatura autorizada: esta familia la lee")
        return float(value)

    def authored_work_of_breathing(self, case_id: str) -> str:
        value = (arrival.bank_case(self.family, case_id).get("observable") or {}).get("work_of_breathing")
        label = rd.WOB_LABELS.get(value)
        if label is None:
            raise CoreInvariantError(f"el trabajo respiratorio autorizado {value!r} no está en el orden del núcleo")
        return label

    def arrival_distress(self, case_id: str) -> float:
        """El distrés de llegada: un punto **dentro de la región que el núcleo publica** para el rótulo autorizado."""
        return distress_in_region(self.authored_work_of_breathing(case_id),
                                  float(witness(self.witness)["wob_region_position"]))

    def arrival_stress(self, case_id: str) -> float:
        excess = max(0.0, self.authored_temperature(case_id) - fever_threshold_c())
        return excess * float(witness(self.witness)["stress_per_degree_c"])

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        """El arribo autorizado, con las dos entradas candidatas **derivadas de valores autorizados**.

        Ni la temperatura ni el trabajo respiratorio son números de esta capa: los escribe el banco. Lo que esta capa
        pone es la escala, y va en la región.
        """
        point = fam.require_point(point, family=self.family, call="anchors")
        return arrival.anchors(self.family, case_id, fam.arrival_point(point, family=self.family, call="anchors"),
                               arrival_systemic_stress=self.arrival_stress(case_id),
                               arrival_respiratory_distress=self.arrival_distress(case_id))

    # -- el perfil -------------------------------------------------------------------------------------------------

    def profile(self, point: str):
        """El punto de referencia común con los dos lectores declarados, y nada más.

        `distress_to_sympathetic_gain` se deja **UNSET a propósito**: el distrés llega al impulso respiratorio y el
        estrés al simpático, de modo que las dos señales nunca escriben el mismo blanco. El núcleo exige además el
        candidato común de mecánica para que un distrés de llegada lea el impulso respiratorio (P2T-1A, M1), y eso
        **no cambia nada por sí solo**: una prueba lo mide.
        """
        point = fam.require_point(point, family=self.family, call="profile")
        values = witness(self.witness)
        changes = {"systemic_stress_to_sympathetic_gain": values["stress_to_sympathetic_gain"],
                   "distress_to_respiratory_drive_gain": values["distress_to_respiratory_drive_gain"],
                   "respiratory_mechanics": True}
        if self.extraction_reserve is not None:
            changes["oxygen_extraction_reserve"] = float(self.extraction_reserve)
        return dataclasses.replace(ar.common_profile(), **changes)

    def snapshot(self, point: str = fam.COMMITTED) -> fam.ShadowParameterSnapshot:
        point = fam.require_point(point, family=self.family, call="snapshot")
        values = witness(self.witness)
        provenance = (
            f"phase5_families.febrile_infection.witness({self.witness!r}) = {values}: a test witness of the "
            f"DEVELOPMENT REGION { {name: spec['bounds'] for name, spec in region().items()} }, not a selection, "
            f"not approved and not clinical truth ({PROVISIONAL})",
            "the room's approved magnitudes, reused unchanged: " + "; ".join(
                f"{name} -- {where}" for name, where in ROOM_APPROVED.items()),
            f"the reference antipyretic dose of the signal: {REFERENCE_AGENT} {reference_dose_mg()} mg "
            f"{REFERENCE_ROUTE}, the room's own reference dose; the agent, the dose and the route are NOT read from "
            "the order and that is declared in NOT_READ",
            f"writes_stress={self.writes_stress} writes_demand={self.writes_demand}: the two consequences can be "
            "measured one at a time, which is how this stage proves that neither is the other",
            f"oxygen_extraction_reserve={self.extraction_reserve!r}: None means the common reference point's value; "
            "the committed profiles do NOT agree about this reader and nothing here chooses between them",
            WHAT_THE_CORE_MUST_NOT_REPRODUCE)
        return fam.ShadowParameterSnapshot(f"pneumonia_{self.witness.lower()}", self.family, fam.COMMITTED, provenance)

    # -- los escritores y el mapeo de órdenes ----------------------------------------------------------------------

    def writers(self, case_id: str, point: str, state: Mapping | None = None) -> tuple:
        point = fam.require_point(point, family=self.family, call="writers")
        values = witness(self.witness)
        return (FebrileInfection(f"p5-pneumonia-{case_id}", self.authored_temperature(case_id), fever_threshold_c(),
                                 values["stress_per_degree_c"], values["demand_factor_per_degree_c"],
                                 writes_demand=self.writes_demand, writes_stress=self.writes_stress),)

    def interventions(self, mirrored: Sequence, state: Mapping | None = None) -> tuple:
        from clinical_core import legacy_adapter
        from clinical_core.interventions.oxygen import Oxygen
        import family_engine
        built, deliveries, stops, gaps = [], [], [], []
        for event in sorted(mirrored, key=lambda item: (item.minute, item.order_id)):
            kind = event.kind
            if kind == "oxygen":
                built.append(Oxygen(event.order_id, event.minute, event.fio2_after))
            elif kind == "antipyretic":
                built.append(Antipyretic(event.order_id, int(event.minute) + 1))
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


def antipyretic(minute: int = 5, order_id: str = "p5-apap"):
    return order_of("antipyretic", minute, order_id, agent=REFERENCE_AGENT, dose_mg=reference_dose_mg(),
                    route=REFERENCE_ROUTE)


def antibiotics(minute: int = 5, order_id: str = "p5-abx"):
    return order_of("antibiotics", minute, order_id)


def crystalloid(minute: int = 5, order_id: str = "p5-fluid", volume_ml: float = 500.0,
                administration_duration_min: float = 15.0):
    return order_of("fluid", minute, order_id, volume_ml=volume_ml,
                    administration_duration_min=administration_duration_min)


def oxygen(minute: int = 5, order_id: str = "p5-oxygen", fio2: float = 0.40):
    return order_of("oxygen", minute, order_id, fio2=fio2)


def course(case_id: str = CASES[0], events: Sequence = (), *, witness_name: str = "CENTER_REFERENCE",
           extraction_reserve: float | None = None, writes_demand: bool | None = None,
           writes_stress: bool | None = None, minutes: int = COURSE_MINUTES) -> dict:
    """Una corrida de esta familia por el núcleo común, con las tres coordenadas estrenadas al lado."""
    from clinical_core import derived as dv
    from clinical_core.integration import run as core_run
    adapter = FebrileInfectionAdapter.development(witness_name=witness_name, extraction_reserve=extraction_reserve,
                                                  writes_demand=writes_demand, writes_stress=writes_stress)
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
                     "respiratory_rate": float(derived.respiratory_rate), "spo2": float(derived.spo2),
                     "crt_s": float(derived.crt_s), "lactate": float(derived.lactate),
                     "delivery_rel": float(dv.delivery_rel_of(state, anchors, profile)),
                     "systemic_stress": float(state.aux.systemic_stress),
                     "respiratory_distress": float(state.aux.respiratory_distress),
                     "oxygen_demand": float(state.aux.oxygen_demand), "debt": float(state.D)})
    return {"case_id": case_id, "witness": witness_name, "minutes": minutes,
            "extraction_reserve": adapter.extraction_reserve,
            "writes_stress": adapter.writes_stress, "writes_demand": adapter.writes_demand,
            "arrival_stress": float(anchors.arrival_systemic_stress),
            "arrival_distress": float(anchors.arrival_respiratory_distress),
            "authored_temperature_c": adapter.authored_temperature(case_id),
            "authored_work_of_breathing": adapter.authored_work_of_breathing(case_id),
            "gaps": gaps, "rows": rows, "status": PROVISIONAL}


# -- Las mediciones ---------------------------------------------------------------------------------------------

def trajectory_of(case_id: str = CASES[0], events: Sequence = (), *, minutes: int = COURSE_MINUTES, **options):
    """La trayectoria del núcleo con sus registros por minuto, que es donde vive la procedencia."""
    from clinical_core.integration import run as core_run
    adapter = FebrileInfectionAdapter.development(**{k: v for k, v in options.items()
                                                     if k in ("witness_name", "extraction_reserve",
                                                              "writes_demand", "writes_stress")})
    anchors = adapter.anchors(case_id, fam.COMMITTED)
    profile = adapter.profile(fam.COMMITTED)
    built, _ = adapter.interventions(list(events))
    items = tuple(adapter.writers(case_id, fam.COMMITTED)) + tuple(built)
    return core_run(anchors, items, minutes, profile), anchors, profile


def the_premiere(case_id: str = CASES[0], *, minutes: int = COURSE_MINUTES, **options) -> dict:
    """Qué acoplamiento común dispara en esta corrida y **con qué procedencia**, que es lo que lo hace un estreno.

    Un valor que se mueve no basta: el acoplamiento está estrenado cuando el núcleo **nombra su fuente** en el
    registro del minuto. La lectura de la procedencia es la **misma función** con la que la matriz de mecanismos mide
    las diez corridas publicadas (`test_mechanism_matrix_analysis.pathway_writes`), reutilizada y no reescrita.

    Se mide con y sin antipirético a propósito: lo único del banco que mueve una fiebre es el antipirético, así que
    sin él el estrés es de **llegada** y con él es **causal**. Las dos cifras se publican.
    """
    import test_mechanism_matrix_analysis as mm
    rows = {}
    for label, events in (("untreated", ()), ("with_an_antipyretic", (antipyretic(5),))):
        trajectory, anchors, _ = trajectory_of(case_id, events, minutes=minutes, **options)
        writes = mm.pathway_writes(trajectory)
        series = {name: [float(getattr(state.aux, name)) for state in trajectory.states]
                  for name in ("systemic_stress", "respiratory_distress", "oxygen_demand")}
        rows[label] = {
            "pathway_writes": {key: value for key, value in writes.items()
                               if any(name in key for name in ("systemic_stress", "oxygen_demand",
                                                               "respiratory_distress"))},
            "span": {name: round(max(values) - min(values), 9) for name, values in series.items()},
            "arrival": {name: values[0] for name, values in series.items()},
            "above_zero_in_every_minute": {name: all(value > 0.0 for value in series[name])
                                           for name in ("systemic_stress", "respiratory_distress")},
            "sources_named": sorted({change.source.id for record in trajectory.records
                                     for change in record.auxiliary}),
        }
    # La procedencia del cambio auxiliar la firma el **acoplamiento** del núcleo, no el escritor de la familia: así
    # está certificado. El estreno se comprueba, por tanto, sobre los nombres de los acoplamientos.
    premiered = sorted({key.split(" <- ")[-1] for label in rows for key in rows[label]["pathway_writes"]})
    return {"case_id": case_id, "runs": rows,
            "couplings_the_core_names_in_the_provenance": premiered,
            "stress_is_causal_only_when_the_fever_moves": (
                rows["untreated"]["span"]["systemic_stress"] == 0.0
                and rows["with_an_antipyretic"]["span"]["systemic_stress"] > 0.0),
            "says": "the oxygen demand is CAUSAL in every run (the factor is declared every minute); the systemic "
                    "stress is ARRIVAL-ONLY until something moves the fever, and the only thing in the bank that "
                    "moves a fever is the antipyretic; the respiratory distress is ARRIVAL-ONLY always, because no "
                    "writer of its evolution is declared and that is a gap, not an omission"}


#: La reserva de extracción bajo la que el estreno de la demanda **alcanza** la trayectoria observable, medida por
#: `demand_reach` y no elegida: es la que el perfil comprometido de la hemorragia digestiva declara.
def reaching_reserve() -> float:
    return float(getattr(fam.ADAPTERS["gi_bleed"].profile(fam.COMMITTED), "oxygen_extraction_reserve"))


def each_consequence_alone(case_id: str = CASES[0], *, minutes: int = COURSE_MINUTES,
                           extraction_reserve: float | None = None, **options) -> dict:
    """Que las dos consecuencias de la fiebre no son la misma, medido **ablación a ablación**.

    Se mide **con antipirético**, porque sin nada que mueva la fiebre el estrés sólo está en el arribo y ninguna
    ablación del escritor lo tocaría: el arribo lo pone el ancla, no el escritor. Y bajo la reserva de extracción que
    `demand_reach` midió como la que **alcanza** la trayectoria, porque bajo la otra la demanda no llega a nada y la
    ablación no podría distinguir «no escribe» de «escribe y no se lee».

    Si quitar una no cambiara nada que la otra sí cambia, las dos serían la misma escritura con dos nombres.
    """
    reserve = reaching_reserve() if extraction_reserve is None else float(extraction_reserve)
    runs = {}
    for label, flags in (("both", {}), ("stress_only", {"writes_demand": False}),
                         ("demand_only", {"writes_stress": False}),
                         ("neither", {"writes_demand": False, "writes_stress": False})):
        runs[label] = course(case_id, (antipyretic(5),), minutes=minutes, extraction_reserve=reserve,
                             **{**options, **flags})["rows"]
    fields = ("pulse_rate_bpm", "respiratory_rate", "lactate", "crt_s", "debt", "systemic_stress", "oxygen_demand")
    found = {}
    for label, rows in runs.items():
        if label == "both":
            continue
        found[label] = {field: round(max(abs(a[field] - b[field]) for a, b in zip(rows, runs["both"])), 6)
                        for field in fields}
    return {"case_id": case_id, "extraction_reserve": reserve,
            "largest_difference_from_writing_both": found,
            "removing_the_demand_changes_the_demand": found["stress_only"]["oxygen_demand"] > 0.0,
            "removing_the_stress_changes_the_stress": found["demand_only"]["systemic_stress"] > 0.0,
            "removing_the_demand_leaves_the_stress_alone": found["stress_only"]["systemic_stress"] == 0.0,
            "removing_the_stress_leaves_the_demand_alone": found["demand_only"]["oxygen_demand"] == 0.0,
            "the_two_are_separable": (found["stress_only"]["oxygen_demand"] > 0.0
                                      and found["stress_only"]["systemic_stress"] == 0.0
                                      and found["demand_only"]["systemic_stress"] > 0.0
                                      and found["demand_only"]["oxygen_demand"] == 0.0),
            "both_reach_the_heart_rate_by_different_paths": (found["stress_only"]["pulse_rate_bpm"] > 0.0
                                                             and found["demand_only"]["pulse_rate_bpm"] > 0.0),
            "says": "each ablation moves its own coordinate and leaves the other one untouched: the fever has two "
                    "consequences in the common core, not one written twice"}


def demand_reach(case_id: str = CASES[0], *, minutes: int = COURSE_MINUTES, **options) -> dict:
    """Hasta dónde llega el estreno de la demanda, bajo las **dos** reservas de extracción que los perfiles
    comprometidos declaran: ninguna de las dos la elige esta capa.

    Es la misma pregunta que la factibilidad conjunta de la hemorragia digestiva: la región se declara por fisiología
    y **el núcleo decide qué parte de ella alcanza algo**. Lo que se publica no es un punto elegido, es la frontera.
    """
    reserves = {}
    for name, adapter in sorted(fam.ADAPTERS.items()):
        value = getattr(adapter.profile(fam.COMMITTED), "oxygen_extraction_reserve", None)
        if value is not None:
            reserves.setdefault(float(value), []).append(name)
    rows = {}
    for value, families in sorted(reserves.items()):
        with_demand = course(case_id, (), minutes=minutes, extraction_reserve=value,
                             **{k: v for k, v in options.items() if k == "witness_name"})["rows"]
        without = course(case_id, (), minutes=minutes, extraction_reserve=value, writes_demand=False,
                         **{k: v for k, v in options.items() if k == "witness_name"})["rows"]
        rows[str(value)] = {
            "committed_profiles_that_declare_it": families,
            "demand_at_the_end": with_demand[-1]["oxygen_demand"],
            "debt_at_the_end": with_demand[-1]["debt"],
            "largest_observable_difference": {
                field: round(max(abs(a[field] - b[field]) for a, b in zip(with_demand, without)), 6)
                for field in ("pulse_rate_bpm", "respiratory_rate", "lactate", "crt_s", "spo2")},
        }
        rows[str(value)]["the_demand_reaches_the_observable"] = any(
            value_ > 0.0 for value_ in rows[str(value)]["largest_observable_difference"].values())
    return {"case_id": case_id, "per_committed_reserve": rows,
            "the_reader": "CoreProfile.oxygen_extraction_reserve: the effective deficit is "
                          "max(0, demand - delivery x reserve), so the reserve decides whether a declared demand "
                          "factor becomes a deficit at all",
            "the_committed_profiles_disagree": len(rows) > 1,
            "chosen": None,
            "says": "this layer declares the fever's demand factor and does NOT choose the reserve: under the value "
                    "five committed profiles declare the premiere writes a coordinate that reaches nothing, and "
                    "under the value the sixth declares the same fever reaches the debt, the lactate, the rate and "
                    "the capillary refill. Which one is right is a core decision nobody has taken"}


def comfort_is_not_cure(case_id: str = CASES[0], *, dose_minute: int = 5, minutes: int = COURSE_MINUTES,
                        **options) -> dict:
    """La afirmación clínica de la sala —«comfort is not cure»— producida por el núcleo común y no por su ecuación.

    El antipirético baja la fiebre por el modelo aprobado de la sala, el estrés común baja con ella y la frecuencia
    cardíaca lo sigue; después el efecto se desvanece y la fiebre **vuelve**, porque nada aquí trata la infección.
    """
    treated = course(case_id, (antipyretic(dose_minute),), minutes=minutes, **options)["rows"]
    untreated = course(case_id, (), minutes=minutes, **options)["rows"]
    stress = [row["systemic_stress"] for row in treated]
    trough = min(range(len(stress)), key=lambda index: (stress[index], index))
    # Cuándo vuelve la fiebre se mide con la **propia función de la sala**, sobre su propia duración, y no se
    # extrapola: en un caso poco febril la dosis de referencia cubre el encuentro entero y eso es un resultado.
    authored = float((arrival.bank_case(FAMILY, case_id).get("observable") or {}).get("temperature_c"))
    horizon = int(_room().DURATION_MIN) + int(dose_minute) + 60
    floor_minute = min((minute for minute in range(horizon)
                        if room_temperature(authored, [dose_minute], minute)
                        <= min(room_temperature(authored, [dose_minute], other) for other in range(horizon))),
                       default=None)
    returns_at = next((minute for minute in range(int(floor_minute or 0) + 1, horizon)
                       if room_temperature(authored, [dose_minute], minute)
                       > room_temperature(authored, [dose_minute], int(floor_minute or 0))), None)
    return {"case_id": case_id, "dose_minute": dose_minute,
            "authored_temperature_c": authored,
            "the_dose_covers_the_whole_published_encounter": returns_at is not None and returns_at > minutes,
            "the_fever_returns_at_minute": returns_at,
            "measured_over_minutes": horizon,
            "untreated_stress_is_flat": len({round(row["systemic_stress"], 9) for row in untreated}) == 1,
            "stress_at_arrival": stress[0], "lowest_stress": stress[trough], "at_minute": trough,
            "stress_at_the_end": stress[-1],
            "the_fever_comes_back": stress[-1] > stress[trough],
            "it_never_returns_above_the_arrival": max(stress) <= stress[0],
            "heart_rate_against_waiting": {
                "at_the_trough_minute": round(treated[trough]["pulse_rate_bpm"]
                                              - untreated[trough]["pulse_rate_bpm"], 6),
                "at_the_end": round(treated[-1]["pulse_rate_bpm"] - untreated[-1]["pulse_rate_bpm"], 6),
                "largest_fall": round(min(a["pulse_rate_bpm"] - b["pulse_rate_bpm"]
                                          for a, b in zip(treated, untreated)), 6)},
            "what_the_antipyretic_moves": {
                field: round(max(abs(a[field] - b[field]) for a, b in zip(treated, untreated)), 9)
                for field in ("systemic_stress", "oxygen_demand", "pulse_rate_bpm", "respiratory_distress",
                              "respiratory_rate", "spo2", "sbp")},
            "the_room_rule": "antipyretics.py: «Comfort is not cure: the fever comes back while the infection is "
                             "unresolved, and nothing here treats the infection»",
            "says": "the antipyretic touches the FEVER, and therefore BOTH of the fever's consequences -- the common "
                    "stress and the common demand -- because both are read from the same temperature. What it does "
                    "not touch is the respiratory distress, the saturation and the pressure: it has no path to them"}


def the_antibiotic_inside_the_encounter(case_id: str = CASES[0], *, minutes: int = COURSE_MINUTES,
                                        **options) -> dict:
    """Qué hace la acción definitiva de esta familia dentro del encuentro: medido, nada, y en los dos motores.

    En el núcleo, porque el antibiótico es un hueco declarado y la corrida con la orden es idéntica a la corrida sin
    ella. En la sala, porque su propia latencia es de 60 minutos y la compuerta no lo distingue de esperar en
    ninguno de los dos arribos.
    """
    with_order = course(case_id, (antibiotics(5),), minutes=minutes, **options)
    without = course(case_id, (), minutes=minutes, **options)
    identical = all(a == b for a, b in zip(with_order["rows"], without["rows"]))
    gaps = {item["kind"]: item["why"] for item in with_order["gaps"]}
    from . import sixth_census as census
    gate = census.gate_row(FAMILY)
    return {"case_id": case_id, "the_core_run_is_identical": identical,
            "the_order_is_a_declared_gap": "antibiotics" in gaps,
            "why": gaps.get("antibiotics"),
            "the_room_does_not_distinguish_it_either": {
                arrival_id: "antibiotics" not in distinguished
                for arrival_id, distinguished in gate["distinguished_per_arrival"].items()},
            "the_room_latency_min": 60,
            "says": "this is not a hole this stage left: it is a hole the room has, measured in the room, and "
                    "filling it needs a magnitude nobody has authored"}


def witness_separation(case_id: str = CASES[0], *, field: str = "pulse_rate_bpm", minutes: int = COURSE_MINUTES,
                       **options) -> dict:
    """Si los tres testigos de la región se distinguen sobre este paciente, y por cuánto. Ninguno está elegido."""
    rows = {}
    for name in WITNESS_NAMES:
        series = course(case_id, (antipyretic(5),), witness_name=name, minutes=minutes, **options)["rows"]
        rows[name] = {"arrival": series[0][field], "end": series[-1][field],
                      "lowest": min(row[field] for row in series), "highest": max(row[field] for row in series),
                      "arrival_stress": series[0]["systemic_stress"],
                      "arrival_distress": series[0]["respiratory_distress"]}
    values = [rows[name]["arrival"] for name in WITNESS_NAMES]
    return {"case_id": case_id, "field": field, "per_witness": rows,
            "arrival_span": round(max(values) - min(values), 6),
            "the_three_are_distinguishable": len({round(value, 6) for value in values}) == len(WITNESS_NAMES),
            "the_low_witness_premieres_no_distress": rows["LOW"]["arrival_distress"] == 0.0,
            "chosen": None, "status": PROVISIONAL}


def the_heart_rate_is_not_fitted(case_id: str = CASES[0], *, minutes: int = COURSE_MINUTES, **options) -> dict:
    """El residuo de frecuencia cardíaca, medido y **no cerrado**, que es la prohibición literal del núcleo.

    `systemic_stress.DECISIONS['residuals']`: «a common causal signal, never an observable residual fit: no
    family-specific bpm term closes an HR residual here». Esta medición existe para que la cifra esté publicada y se
    vea que ningún testigo la cierra.
    """
    authored = float((arrival.bank_case(FAMILY, case_id).get("observable") or {}).get("hr"))
    rows = {}
    for name in WITNESS_NAMES:
        series = course(case_id, (), witness_name=name, minutes=minutes, **options)["rows"]
        rows[name] = {"core_arrival_hr": series[0]["pulse_rate_bpm"],
                      "residual_bpm": round(authored - series[0]["pulse_rate_bpm"], 4)}
    without = course(case_id, (), writes_stress=False, minutes=minutes, **options)["rows"]
    return {"case_id": case_id, "authored_hr": authored, "per_witness": rows,
            "hr_without_the_stress": without[0]["pulse_rate_bpm"],
            "the_stress_closes_at_most": round(max(rows[name]["core_arrival_hr"] for name in WITNESS_NAMES)
                                               - without[0]["pulse_rate_bpm"], 4),
            "the_residual_is_closed_by_no_witness": all(row["residual_bpm"] != 0.0 for row in rows.values()),
            "the_rule": ss.DECISIONS["residuals"],
            "says": "the fever is a measured contributor to the authored tachycardia and does not account for it; "
                    "no gain here is fitted to close the gap, and choosing one that did would be the exact thing the "
                    "core forbids"}


def pathways_moved(case_id: str = CASES[0], *, minutes: int = COURSE_MINUTES, **options) -> dict:
    """Cuántas vías comunes mueven las propias órdenes de esta familia, medido orden por orden."""
    payloads = {"antipyretic": antipyretic, "fluid": crystalloid, "oxygen": oxygen, "antibiotics": antibiotics}
    base = course(case_id, (), minutes=minutes, **options)["rows"]
    found = {}
    for kind, make in payloads.items():
        treated = course(case_id, (make(),), minutes=minutes, **options)["rows"]
        moved = sorted(field for field in READING
                       if any(abs(a[field] - b[field]) > 1e-9 for a, b in zip(treated, base)))
        found[kind] = {"channels": moved, "count": len(moved)}
    union = sorted({channel for row in found.values() for channel in row["channels"]})
    return {"case_id": case_id, "by_order": found, "union": union, "common_pathways_moved": len(union)}


def the_core_is_untouched() -> dict:
    """Que esta familia no está registrada ni tiene autoridad, leído del runtime y no afirmado aquí."""
    import runtime_shadow as rs
    #: Los dos lectores que esta familia declara, leídos en cada perfil comprometido por su nombre.
    readers = ("systemic_stress_to_sympathetic_gain", "distress_to_respiratory_drive_gain")
    committed = {name: {field: getattr(adapter.profile(fam.COMMITTED), field, None) for field in readers}
                 for name, adapter in sorted(fam.ADAPTERS.items())}
    return {"family_is_registered": FAMILY in fam.ADAPTERS,
            "family_is_live": FAMILY in rs.LIVE_FAMILIES,
            "live_families": tuple(rs.LIVE_FAMILIES),
            "runtime_authority": rs.COMMON_CORE_RUNTIME_AUTHORITY,
            "committed_readers": committed,
            "the_committed_profiles_still_leave_the_stress_reader_unset": all(
                row[readers[0]] is None for row in committed.values()),
            "the_committed_profiles_still_leave_the_distress_reader_unset": all(
                row[readers[1]] is None for row in committed.values())}
