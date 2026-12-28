"""El edema pulmonar cardiogénico con **ventilación no invasiva y descongestión**, sobre el mismo núcleo.

EL HUECO QUE CIERRA, con la cifra que lo definía. `docs/PHASE4_EDEMA_R1_04.md` midió que **la intersección entre lo
que la sala muestra y lo que el núcleo mapea es vacía**: la sala se juega el ciclo con ventilación no invasiva,
nitroglicerina y cristaloide, y el núcleo sólo mapea oxígeno suplementario. La VNI era hueco declarado en los dos
adaptadores («NIV, bag-mask and intubation have no core target (P2K-3 recruitment is off)») y la descongestión sólo
mapeaba en un adaptador de desarrollo fuera de línea. Esta capa le da **blanco en el núcleo** a las dos.

CUÁL ES EL BLANCO DE LA VNI, y por qué no es el reclutamiento. El reclutamiento (P2K-3) está apagado y encenderlo es
fisiología nueva del núcleo. Pero el núcleo **ya tiene** una coordenada común para lo que la VNI hace y que ninguna
familia escribe: la **eficiencia de la mecánica respiratoria** (`aux.mechanics_efficiency`, P2S-2), que es
literalmente `VA / VA_ref` —la ventilación alveolar efectiva a la misma frecuencia— con su interfaz de escritura ya
publicada (`Contribution.mechanics`, `provenance.MechanicsChange`) y, dice el propio núcleo, **sin un solo escritor de
familia**: «no asthma obstruction, oedema mechanics or opioid writer». La VNI de esta familia es ese escritor.

Eso **no** es decir que la VNI sea sólo mecánica. Es decir que de todo lo que la VNI hace, el núcleo de hoy tiene una
coordenada para **una** parte, y que esa parte es suficiente para que el ciclo de anticipación y reevaluación tenga
algo que leer. Lo que el núcleo sigue sin tener va declarado abajo (`NOT_READ_BY_THE_CORE`).

DOS CAMPOS DECLARADOS, y los dos se nombran en cada corrida. El perfil comprometido del edema deja
`respiratory_mechanics` en `False` —y el núcleo **rechaza** un cambio de mecánica mientras lo esté, lo que se mide y
no se supone— y `respiratory_quotient` en `None`, de modo que la saturación no responde a la ventilación. Una copia de
desarrollo declara los dos: el candidato de mecánica (ya certificado, P2S-2, el mismo que los perfiles de asma y
opioide llevan) y el cociente respiratorio sintético del propio núcleo (`oxygenation_link.SYNTHETIC_R`, su
`SYNTHETIC_PHYSIOLOGIC_REFERENCE`). Ninguno es una calibración.

LO QUE NO HACE. No edita `clinical_core/`. No enciende el reclutamiento. No elige testigo de descongestión ni de VNI.
No registra nada: el adaptador registrado `pulmonary_edema/P3-141` queda **igual**, con la VNI como hueco.
"""
from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass
from typing import Mapping, Sequence

from clinical_core import oxygenation_link as ol
from clinical_core.integration import Contribution, Contributor, register
from clinical_core.provenance import MechanicsChange, SourceKind
from clinical_core.state import CoreInvariantError

import runtime_shadow_families as fam

FAMILY = "pulmonary_edema"
#: El caso que el adaptador registrado certifica. Esta capa no añade ninguno.
CASES = fam.PulmonaryEdemaAdapter.cases

# -- La región de desarrollo de la VNI ------------------------------------------------------------------------------

#: Qué es cada magnitud, qué cotas puede tomar en un experimento de desarrollo y por qué. Misma estructura que la
#: región del soporte vasoconstrictor del núcleo: `confidence` es la confianza en que el valor clínico verdadero esté
#: DENTRO de las cotas, nunca en un punto de ellas. Ninguna está aprobada y ninguna está elegida.
REGION: Mapping[str, Mapping[str, object]] = {
    "efficiency_target_multiplier": {
        "bounds": (1.10, 1.60), "unit": "multiple of the arrival mechanics efficiency",
        "what": "the steady multiplier of the common alveolar-ventilation efficiency (VA / VA_ref) that non-invasive "
                "ventilation reaches while it runs",
        "evidence": "NIV unloads the respiratory pump and holds alveoli open in acute cardiogenic pulmonary oedema; "
                    "no source in this repository gives a magnitude and the faculty supplied none. NEITHER end is a "
                    "detection limit, and that is measured and not assumed: a multiplier of only 1.02 already "
                    "separates at the resolution the room shows (`observability_is_not_the_bound`), so the lower "
                    "bound of 1.10 is a judgement about what a clinically useful NIV does and NOT the smallest "
                    "effect this layer can see. The upper bound of 1.60 is where the mask alone would be doing more "
                    "for the effective alveolar ventilation than the patient's own 38 breaths a minute of effort, "
                    "which is a claim this stage cannot defend",
        "assumption": "the gain saturates and composes multiplicatively with the efficiency the state already has, "
                      "which is how the core composes every mechanics change",
        "uncertainty": "wide: the real effect depends on the pressures set, the leak and the patient's effort, none "
                       "of which is modelled",
        "confidence": 0.5,
        "falsifier": "a faculty reviewer finds the saturation and the PaCO2 at 30 minutes of NIV implausible for this "
                     "patient",
    },
    "onset_tau_min": {
        "bounds": (1.0, 5.0), "unit": "min",
        "what": "the first-order time constant with which a started NIV approaches its steady multiplier",
        "evidence": "the clinical effect of NIV is seen within minutes and is at its plateau within several",
        "assumption": "one first-order process stands for the pressure ramp, the patient's adaptation and the "
                      "redistribution of the lung water it does not remove",
        "uncertainty": "moderate: the CLASS (minutes, not seconds and not tens of minutes) is firmer than any value",
        "confidence": 0.7,
        "falsifier": "a reviewer finds the first reassessment arrives before or long after the effect",
    },
    "offset_tau_min": {
        "bounds": (1.0, 5.0), "unit": "min",
        "what": "the first-order time constant with which the efficiency returns to its arrival value once NIV stops",
        "evidence": "the support is mechanical and ends with it; the lung water it never removed is still there",
        "assumption": "the offset is first order and independent of how long NIV ran",
        "uncertainty": "moderate; not exercised by any authored order of this family, which never stops NIV",
        "confidence": 0.6,
        "falsifier": "a patient who keeps the benefit for tens of minutes after the mask comes off",
    },
}
WITNESS_NAMES = ("LOW", "CENTER_REFERENCE", "HIGH")
#: Tres testigos de esa región: el más débil y lento que las cotas admiten, el más fuerte y rápido, y un punto entre
#: ellos. NINGUNO está elegido, aprobado ni calibrado.
WITNESSES: Mapping[str, Mapping[str, float]] = {
    "LOW": {"efficiency_target_multiplier": 1.10, "onset_tau_min": 5.0, "offset_tau_min": 1.0},
    "CENTER_REFERENCE": {"efficiency_target_multiplier": 1.30, "onset_tau_min": 2.5, "offset_tau_min": 2.5},
    "HIGH": {"efficiency_target_multiplier": 1.60, "onset_tau_min": 1.0, "offset_tau_min": 5.0},
}
PROVISIONAL = "PROVISIONAL_EXPERIMENTAL_CANDIDATE_WITHOUT_AUTHORITY_AND_NOT_CLINICALLY_VALIDATED"
#: Las alternativas que se consideraron para la forma del escritor, con la razón de la descartada.
SHAPE_ALTERNATIVES = {
    "FIRST_ORDER_APPROACH": "chosen for the harness: the writer emits, every minute, the RATIO that takes the "
                            "efficiency from where it is to where a first-order approach says it should be, so the "
                            "effect is bounded by the declared target and a stop is representable for free",
    "ONE_STEP_AT_THE_START": "the simplest alternative: one factor, once. It is bounded too, but it makes the whole "
                             "effect arrive in the first minute after the order, which removes exactly the thing the "
                             "anticipation-and-reassessment cycle is about -- that a reassessment happens before the "
                             "effect is complete",
    "A_CONSTANT_FACTOR_EVERY_MINUTE": "refused: the core composes mechanics changes multiplicatively with no "
                                      "kinetics, so a constant factor per minute compounds without a ceiling (1.01 "
                                      "per minute reaches 1.73 in 60 minutes). An unbounded mechanics is not a "
                                      "magnitude that needed choosing, it is a form that needed rejecting",
}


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
        raise CoreInvariantError(f"los testigos de la VNI son {list(WITNESS_NAMES)}, no {name!r}")
    point = dict(WITNESSES[name])
    if region_problems(point):
        raise CoreInvariantError(f"el testigo {name} no está dentro de la región de desarrollo")
    return point


# -- El escritor de la VNI: la mecánica común, por la interfaz del núcleo -------------------------------------------

@register
@dataclass(frozen=True)
class NonInvasiveVentilation(Contributor):
    """Ventilación no invasiva: el primer escritor de familia de la eficiencia mecánica común.

    Escribe **una** cosa, un `MechanicsChange` por minuto: la **razón** que lleva la eficiencia de donde está a donde
    una aproximación de primer orden dice que debe estar. Así el efecto está **topado** por el multiplicador declarado
    —el núcleo compone las mecánicas multiplicativamente y sin cinética, de modo que un factor constante por minuto
    compondría sin techo— y una retirada se representa con la misma forma.

    No escribe la frecuencia respiratoria, ni la PaCO2, ni la saturación, ni el agua pulmonar: todas llegan a la
    lectura como consecuencia del núcleo. No lee ninguna presión ni ninguna entrega: no puede cerrar ningún lazo.
    Las tres magnitudes son `UNSET` por omisión y una corrida las declara desde la región (`witness`).
    """

    kind = SourceKind.INTERVENTION
    type_name = "p5_non_invasive_ventilation"

    id: str
    start_minute: int
    efficiency_target_multiplier: float | None = None
    onset_tau_min: float | None = None
    offset_tau_min: float | None = None
    stop_minute: int | None = None

    def __post_init__(self):
        for name in ("efficiency_target_multiplier", "onset_tau_min", "offset_tau_min"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                    or value <= 0.0:
                raise CoreInvariantError(f"{name} es un número finito positivo que declara la corrida "
                                         "(ningún valor está aprobado)")
        if self.efficiency_target_multiplier < 1.0:
            raise CoreInvariantError("la ventilación no invasiva no empeora la eficiencia mecánica en este modelo")
        if self.start_minute < 0:
            raise CoreInvariantError("una ventilación no invasiva empieza en un minuto no negativo")
        if self.stop_minute is not None and self.stop_minute <= self.start_minute:
            raise CoreInvariantError("una ventilación no invasiva se retira después de empezar")

    def level_at(self, minute: float) -> float:
        """El multiplicador acumulado al final de ``minute``: 1 antes de empezar, una aproximación de primer orden al
        objetivo mientras corre, y una vuelta de primer orden a 1 desde donde estaba al retirarse."""
        target = float(self.efficiency_target_multiplier)
        elapsed = float(minute) - float(self.start_minute)
        if elapsed <= 0.0:
            return 1.0
        if self.stop_minute is None or minute <= self.stop_minute:
            return 1.0 + (target - 1.0) * (1.0 - math.exp(-elapsed / float(self.onset_tau_min)))
        running = float(self.stop_minute) - float(self.start_minute)
        at_stop = 1.0 + (target - 1.0) * (1.0 - math.exp(-running / float(self.onset_tau_min)))
        since = float(minute) - float(self.stop_minute)
        return 1.0 + (at_stop - 1.0) * math.exp(-since / float(self.offset_tau_min))

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        before, now = self.level_at(int(minute) - 1), self.level_at(int(minute))
        if before == now:
            return Contribution()
        return Contribution(mechanics=(MechanicsChange(now / before, self.source, minute,
                                                       "non-invasive ventilation: the declared approach of the "
                                                       "common alveolar-ventilation efficiency"),))


#: Lo que la VNI hace y el núcleo **no** lee en ningún canal, declarado y no inferido.
NOT_READ_BY_THE_CORE = {
    "recruitment": "alveolar recruitment (P2K-3) is off in the core and turning it on is new core physiology, not a "
                   "mapping: this writer reaches the efficiency, never the shunt",
    "work_of_breathing": "the room shows a work of breathing and the core reads it in no channel. What the core now "
                         "has is an efficiency this order moves; whether the room's work of breathing is an "
                         "OBSERVATION of that efficiency is a faculty decision and is not asserted here",
    "preload_unloading": "positive intrathoracic pressure reduces venous return, which is a pressure effect of NIV "
                         "the core has a channel for (preload) and this writer does not touch: writing two channels "
                         "from one order would need its own decision",
    "intolerance": "a patient who does not tolerate the mask is a course the room can show and the core cannot",
}


# -- El adaptador de desarrollo ---------------------------------------------------------------------------------------

class PulmonaryEdemaSupportAdapter(fam.PulmonaryEdemaAdapter):
    """El adaptador registrado del edema, **extendido** con la VNI y con la descongestión ya mapeada.

    Es una SUBCLASE del adaptador registrado a propósito: el arribo, el perfil base, el escritor de familia y el mapeo
    de la descongestión son **los mismos**, de modo que lo único que esta capa añade es la VNI y los dos campos de
    perfil que la hacen legible. **No está registrado**: `ADAPTERS` sigue con `pulmonary_edema/P3-141`, cuya VNI
    sigue siendo un hueco declarado.
    """

    version = "pulmonary_edema/P5-1D"
    #: El testigo de la VNI con el que se construyó, y el de la descongestión que hereda.
    niv_witness: str = "CENTER_REFERENCE"
    #: Si la copia de desarrollo declara el cociente respiratorio sintético del núcleo (sin él la saturación no
    #: responde a la ventilación y la VNI sólo se ve en la PaCO2).
    declares_the_oxygenation_link: bool = True

    @classmethod
    def development(cls, *, niv_witness: str = "CENTER_REFERENCE",
                    decongestion_witness: str = "CENTER_REFERENCE",
                    declares_the_oxygenation_link: bool = True) -> "PulmonaryEdemaSupportAdapter":
        witness(niv_witness)
        if decongestion_witness not in fam.EDEMA_DECONGESTION_WITNESSES:
            raise CoreInvariantError(f"los testigos de descongestión son "
                                     f"{sorted(fam.EDEMA_DECONGESTION_WITNESSES)}, no {decongestion_witness!r}")
        adapter = cls()
        adapter.decongestion_witness = decongestion_witness
        adapter.niv_witness = niv_witness
        adapter.declares_the_oxygenation_link = declares_the_oxygenation_link
        adapter.maps = ("oxygen", "niv") + cls.DECONGESTIVE_ORDERS
        adapter.live = False
        adapter.gaps_declared = {key: value for key, value in fam.PulmonaryEdemaAdapter.gaps_declared.items()
                                 if key not in adapter.maps}
        return adapter

    def profile(self, point: str):
        """El perfil del edema con los dos campos declarados. El comprometido no se toca: esto es una copia."""
        base = super().profile(point)
        changes = {"respiratory_mechanics": True}
        if self.declares_the_oxygenation_link:
            changes["respiratory_quotient"] = ol.SYNTHETIC_R
        return dataclasses.replace(base, **changes)

    def snapshot(self, point: str = fam.COMMITTED) -> fam.ShadowParameterSnapshot:
        base = super().snapshot(point)
        values = witness(self.niv_witness)
        extra = (f"phase5_families.edema_support.WITNESSES[{self.niv_witness!r}] = {values}: a test witness of the "
                 f"NIV DEVELOPMENT REGION {{name: bounds}} = "
                 f"{ {name: spec['bounds'] for name, spec in REGION.items()} }, not a selection, not approved and "
                 f"not clinical truth ({PROVISIONAL})",
                 "clinical_core.derived.CoreProfile.respiratory_mechanics = True, DECLARED by this development copy "
                 "(the committed oedema profile leaves it False and the core REFUSES a mechanics change while it is)")
        if self.declares_the_oxygenation_link:
            extra += (f"clinical_core.oxygenation_link.SYNTHETIC_R = {ol.SYNTHETIC_R}, DECLARED by this development "
                      "copy as the core's own SYNTHETIC_PHYSIOLOGIC_REFERENCE (the committed profile leaves the "
                      "respiratory quotient UNSET, so the saturation does not respond to ventilation at all)",)
        return fam.ShadowParameterSnapshot(f"{base.id}_niv_{self.niv_witness.lower()}", self.family,
                                           base.point, tuple(base.provenance) + extra)

    def interventions(self, mirrored: Sequence, state: Mapping | None = None) -> tuple:
        """Lo del adaptador registrado, más la VNI. Una VNI empieza una vez; una segunda orden se declara."""
        values = witness(self.niv_witness)
        niv = [event for event in sorted(mirrored, key=lambda item: (item.minute, item.order_id))
               if event.kind == "niv"]
        rest = [event for event in mirrored if event.kind != "niv"]
        built, gaps = super().interventions(rest, state)
        built = list(built)
        for index, event in enumerate(niv):
            if index == 0:
                built.append(NonInvasiveVentilation(
                    event.order_id, int(event.minute),
                    efficiency_target_multiplier=values["efficiency_target_multiplier"],
                    onset_tau_min=values["onset_tau_min"], offset_tau_min=values["offset_tau_min"]))
            else:
                gaps.append({"order_id": event.order_id, "kind": event.kind,
                             "why": f"non-invasive ventilation already began with {niv[0].order_id} at minute "
                                    f"{niv[0].minute}: this writer is one declared approach to one target, so a "
                                    "second order adds nothing in this model"})
        return tuple(built), gaps


# -- La lectura: qué se ve, cuándo y con qué reevaluarlo -------------------------------------------------------------

#: Los minutos del encuentro de esta familia. No se alarga para que algo se vea.
COURSE_MINUTES = 60
#: Lo que la lectura devuelve de cada minuto. `mechanics_efficiency` es la coordenada que la VNI escribe; el resto
#: baja de ella por el núcleo.
READING = ("spo2", "respiratory_rate", "paco2", "sbp", "map", "lung_water", "mechanics_efficiency", "delivery_rel")
#: Las órdenes con las que el ciclo `R1-04` se juega de verdad, CITADAS de la medición ya publicada
#: (`docs/PHASE4_EDEMA_R1_04.md` §3: «Lo que la sala muestra con lectura posterior»). No se vuelven a medir.
ROOM_SHOWS_WITH_LATER_READING = ("niv", "nitroglycerin", "fluid")
ROOM_SOURCE = "docs/PHASE4_EDEMA_R1_04.md §3, citado y no recalculado"


def order_of(kind: str, minute: int, order_id: str | None = None, fio2: float = 0.21, **payload):
    import runtime_shadow as rs
    return rs.MirroredAction(order_id or f"p5-{kind}", int(minute), kind, {"type": kind, **payload}, {}, fio2)


def course(case_id: str = CASES[0], events: Sequence = (), *, niv_witness: str = "CENTER_REFERENCE",
           decongestion_witness: str = "CENTER_REFERENCE", declares_the_oxygenation_link: bool = True,
           minutes: int = COURSE_MINUTES) -> dict:
    """Una corrida de la familia por el núcleo común con la VNI y la descongestión mapeadas."""
    from clinical_core import derived as dv
    from clinical_core.integration import run as core_run
    adapter = PulmonaryEdemaSupportAdapter.development(
        niv_witness=niv_witness, decongestion_witness=decongestion_witness,
        declares_the_oxygenation_link=declares_the_oxygenation_link)
    anchors = adapter.anchors(case_id, fam.COMMITTED)
    profile = adapter.profile(fam.COMMITTED)
    built, gaps = adapter.interventions(list(events))
    items = tuple(adapter.writers(case_id, fam.COMMITTED)) + tuple(built)
    trajectory = core_run(anchors, items, minutes, profile)
    rows = []
    for index, state in enumerate(trajectory.states):
        derived = dv.derive(state, anchors, profile)
        breathing = dv.respiration(state, anchors, profile)
        rows.append({"minute": index, "spo2": float(derived.spo2),
                     "respiratory_rate": float(breathing.respiratory_rate), "paco2": float(breathing.paco2),
                     "sbp": float(derived.sbp), "map": float(derived.map), "lung_water": float(state.L),
                     "mechanics_efficiency": float(state.aux.mechanics_efficiency),
                     "delivery_rel": float(dv.delivery_rel_of(state, anchors, profile))})
    return {"case_id": case_id, "niv_witness": niv_witness, "decongestion_witness": decongestion_witness,
            "declares_the_oxygenation_link": declares_the_oxygenation_link, "minutes": minutes,
            "gaps": gaps, "rows": rows, "status": PROVISIONAL}


def _first_difference(treated: list, base: list, field: str, *, eps: float = 1e-9) -> int | None:
    for index, (a, b) in enumerate(zip(treated, base)):
        if abs(float(a[field]) - float(b[field])) > eps:
            return index
    return None


def horizon(kind: str, *, case_id: str = CASES[0], minute: int = 5, minutes: int = COURSE_MINUTES,
            **options) -> dict:
    """Si una orden **se ve** dentro del alcance del encuentro y si **queda lectura posterior** con qué reevaluarla.

    Son las dos columnas que `R1-04` necesita, no una: una intervención que sólo se viera en el último minuto medido
    no se podría reevaluar. El horizonte de un canal es el primer minuto en que la corrida con la orden y la corrida
    sin ella difieren; el único umbral es el de coma flotante.
    """
    payload = {"fio2": 0.40} if kind == "oxygen" else {}
    base = course(case_id, [], minutes=minutes, **options)["rows"]
    treated = course(case_id, [order_of(kind, minute, **payload)], minutes=minutes, **options)["rows"]
    firsts = {field: _first_difference(treated, base, field) for field in READING}
    seen = {field: value for field, value in firsts.items() if value is not None}
    first = min(seen.values()) if seen else None
    return {"order": kind, "ordered_at": minute, "minutes": minutes,
            "first_difference_by_channel": seen,
            "first_difference": first,
            "channels_that_moved": sorted(seen),
            "later_reading_remains": None if first is None else first < minutes,
            "verdict": ("the core has no target for this order" if first is None else
                        "it is seen and later reading remains" if first < minutes else
                        "it is seen only in the last measured minute")}


def intersection(*, case_id: str = CASES[0], **options) -> dict:
    """La intersección que `R1-04` midió **vacía**, recalculada con esta capa.

    Lo que la sala muestra se **cita** de la medición publicada; lo que el núcleo mapea se **mide** aquí, orden por
    orden y con su horizonte, porque es lo único que esta capa cambió.
    """
    adapter = PulmonaryEdemaSupportAdapter.development(**{key: value for key, value in options.items()
                                                          if key in ("niv_witness", "decongestion_witness",
                                                                     "declares_the_oxygenation_link")})
    registered = fam.ADAPTERS[FAMILY]
    measured = {kind: horizon(kind, case_id=case_id, **options) for kind in sorted(set(adapter.maps))}
    reaches = {kind for kind, row in measured.items() if row["later_reading_remains"]}
    room = set(ROOM_SHOWS_WITH_LATER_READING)
    return {"room_shows_with_later_reading": sorted(room), "room_source": ROOM_SOURCE,
            "the_registered_adapter_maps": sorted(registered.maps),
            "this_development_adapter_maps": sorted(adapter.maps),
            "and_the_core_reaches_with_later_reading": sorted(reaches),
            "intersection_with_the_registered_adapter": sorted(room & set(registered.maps)),
            "intersection": sorted(room & reaches),
            "horizons": measured,
            "says": ("the intersection is still empty" if not (room & reaches) else
                     "the intersection is no longer empty: the cycle has a target in the core")}


def witness_separation(kind: str = "niv", *, case_id: str = CASES[0], minute: int = 5,
                       field: str = "spo2", minutes: int = COURSE_MINUTES,
                       names: Sequence[str] = WITNESS_NAMES, **options) -> dict:
    """La sensibilidad: cuántas lecturas distintas dan los tres testigos dentro del encuentro.

    Es la pregunta de `TD-352` aplicada a cada región: un testigo que no se distingue de otro dentro de los 60 minutos
    no es observable en este encuentro, y entonces elegirlo no cambiaría nada de lo que una persona docente ve.
    """
    payload = {"fio2": 0.40} if kind == "oxygen" else {}
    key = "niv_witness" if kind == "niv" else "decongestion_witness"
    readings, finals = {}, {}
    for name in names:
        settings = dict(options)
        settings[key] = name
        rows = course(case_id, [order_of(kind, minute, **payload)], minutes=minutes, **settings)["rows"]
        readings[name] = tuple(round(row[field], 9) for row in rows)
        finals[name] = round(rows[-1][field], 4)
    return {"order": kind, "field": field, "ordered_at": minute, "minutes": minutes,
            "witnesses": list(names), "distinct_readings": len(set(readings.values())),
            "final_by_witness": finals,
            "ordered_by_witness": sorted(finals, key=lambda name: finals[name]),
            "span": round(max(finals.values()) - min(finals.values()), 4)}


def the_systolic(*, case_id: str = CASES[0], minutes: int = COURSE_MINUTES, **options) -> dict:
    """Si la sistólica del núcleo se mueve en esta familia, con la VNI y la descongestión ya mapeadas.

    `FD-FAM2-03` la midió constante con lo único que el núcleo mapeaba entonces. Lo que esta medición pregunta es si
    los blancos nuevos la mueven, porque dos expectativas del ciclo declaran que la sistólica BAJE.
    """
    arms = {"untreated": [], "niv": [order_of("niv", 5)],
            "nitroglycerin": [order_of("nitroglycerin", 5)],
            "niv_and_nitroglycerin": [order_of("niv", 5), order_of("nitroglycerin", 5, order_id="p5-ntg")]}
    found = {}
    for name, events in arms.items():
        rows = course(case_id, events, minutes=minutes, **options)["rows"]
        found[name] = {"arrival": round(rows[0]["sbp"], 6), "final": round(rows[-1]["sbp"], 6),
                       "moved": abs(rows[-1]["sbp"] - rows[0]["sbp"]) > 1e-9,
                       "span": round(max(row["sbp"] for row in rows) - min(row["sbp"] for row in rows), 6)}
    return {"case_id": case_id, "minutes": minutes, "by_arm": found,
            "any_arm_moves_the_systolic": any(row["moved"] for row in found.values()),
            "says": ("the systolic of this family does not move in the core, with or without the new targets: the "
                     "cycle's two expectations that it falls have no reader"
                     if not any(row["moved"] for row in found.values()) else
                     "the systolic moves in at least one arm")}


# -- La observabilidad: lo que una persona VE, no lo que el flotante distingue ----------------------------------------

#: La resolución con la que la sala muestra cada lectura. Dos testigos que sólo se distinguen por debajo de esto no se
#: distinguen en el encuentro, y elegir entre ellos no cambiaría nada de lo que alguien ve. `None` es una coordenada
#: interna que ninguna pantalla muestra.
OBSERVABLE_RESOLUTION = {"spo2": 1.0, "respiratory_rate": 1.0, "paco2": 1.0, "sbp": 1.0, "map": 1.0,
                         "lung_water": None, "mechanics_efficiency": None, "delivery_rel": None}


def observable_separation(kind: str, *, field: str = "spo2", **options) -> dict:
    """Cuántas lecturas distintas dan los testigos **a la resolución con la que la sala muestra el campo**.

    Es la pregunta que `TD-352` dejó abierta, hecha del lado del observador: la medición en coma flotante puede dar
    tres lecturas distintas y la pantalla una sola.
    """
    resolution = OBSERVABLE_RESOLUTION.get(field)
    if resolution is None:
        raise CoreInvariantError(f"{field!r} no es una lectura que la sala muestre: no tiene resolución observable")
    found = witness_separation(kind, field=field, **options)
    payload = {"fio2": 0.40} if kind == "oxygen" else {}
    key = "niv_witness" if kind == "niv" else "decongestion_witness"
    minute = options.get("minute", 5)
    minutes = options.get("minutes", COURSE_MINUTES)
    rest = {name: value for name, value in options.items() if name not in ("minute", "minutes", "field", "names")}
    seen = {}
    for name in found["witnesses"]:
        settings = dict(rest)
        settings[key] = name
        rows = course(events=[order_of(kind, minute, **payload)], minutes=minutes, **settings)["rows"]
        seen[name] = tuple(round(row[field] / resolution) for row in rows)
    return {**found, "resolution": resolution, "distinct_observable_readings": len(set(seen.values())),
            "says": ("the three witnesses show ONE reading at the resolution the room shows: choosing between them "
                     "would change nothing anybody sees in this encounter"
                     if len(set(seen.values())) == 1 else
                     f"{len(set(seen.values()))} of {len(seen)} witnesses are distinguishable on the screen")}


def the_respiratory_rate(*, case_id: str = CASES[0], **options) -> dict:
    """Que la frecuencia respiratoria que el núcleo expresa en esta familia **no** es la autorizada del caso.

    No es un defecto de esta capa y no se corrige aquí: es una propiedad del impulso respiratorio común sobre este
    arribo, y hace falta decirla porque diez de las veinticuatro expectativas del ciclo nombran la frecuencia
    respiratoria y la lectura que el núcleo les daría no empieza donde la sala empieza.
    """
    from phase5_families import arrival as arr
    authored = float(arr.truth(FAMILY, case_id)["respiratory_rate"])
    rows = course(case_id, [], **options)["rows"]
    return {"case_id": case_id, "authored_by_the_case": authored,
            "the_core_expresses_at_arrival": round(rows[0]["respiratory_rate"], 4),
            "difference": round(rows[0]["respiratory_rate"] - authored, 4),
            "says": "the authored arrival respiratory rate is not the rate the common respiratory drive expresses "
                    "for this arrival: the two readings start apart, and this stage neither closes the gap nor hides "
                    "it"}


#: Los multiplicadores por debajo de la cota inferior de la región con los que se comprueba que la cota **no** es un
#: límite de detección. Son sondas de la propia medición, no puntos de la región ni candidatos a nada.
BELOW_THE_REGION = (1.02, 1.04, 1.06, 1.08)


def observability_is_not_the_bound(*, case_id: str = CASES[0], field: str = "spo2",
                                   minute: int = 5, minutes: int = COURSE_MINUTES,
                                   probes: Sequence[float] = BELOW_THE_REGION) -> dict:
    """Que la cota inferior de la región **no** es el límite de lo que se puede ver, medido con sondas por debajo.

    Hace falta porque es fácil justificar una cota diciendo que por debajo no se vería nada, y aquí sí se ve: un
    multiplicador de 1,02 ya separa a la resolución con que la sala muestra la saturación. La cota inferior es, por
    tanto, un juicio sobre lo que una ventilación no invasiva útil hace, y así va escrito en la región.
    """
    from clinical_core import derived as dv
    from clinical_core.integration import run as core_run
    resolution = OBSERVABLE_RESOLUTION[field]
    adapter = PulmonaryEdemaSupportAdapter.development()
    anchors, profile = adapter.anchors(case_id, fam.COMMITTED), adapter.profile(fam.COMMITTED)
    writers = tuple(adapter.writers(case_id, fam.COMMITTED))
    values = witness("CENTER_REFERENCE")

    def reading(extra: tuple) -> float:
        trajectory = core_run(anchors, writers + extra, minutes, profile)
        state = trajectory.states[minutes]
        return float(getattr(dv.derive(state, anchors, profile), field))

    base = reading(())
    rows = {}
    for multiplier in probes:
        niv = NonInvasiveVentilation("p5-niv-probe", minute, float(multiplier), values["onset_tau_min"],
                                     values["offset_tau_min"])
        value = reading((niv,))
        rows[str(multiplier)] = {"reading": round(value, 4), "difference": round(value - base, 4),
                                 "separates_on_the_screen": round(value / resolution) != round(base / resolution)}
    separating = [name for name, row in rows.items() if row["separates_on_the_screen"]]
    return {"case_id": case_id, "field": field, "resolution": resolution,
            "untreated_reading": round(base, 4), "region_lower_bound": REGION[
                "efficiency_target_multiplier"]["bounds"][0],
            "probes_below_the_region": rows,
            "probes_that_separate": separating,
            "the_lower_bound_is_a_detection_limit": not separating,
            "says": ("every probe below the declared lower bound still separates on the screen, so the bound is a "
                     "judgement about what a clinically useful NIV does and NOT the smallest effect this layer can "
                     "see" if len(separating) == len(rows) else
                     "some probes below the lower bound do not separate on the screen")}
