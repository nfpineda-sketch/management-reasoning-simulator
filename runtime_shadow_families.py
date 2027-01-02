"""P3-4: the generic shadow orchestration layer and one adapter per certified Phase-2 family.

Observation only, as in P3-1: the legacy engine is the only runtime authority
(``runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY`` is False) and nothing here writes to a patient state, a
ledger, a score or a trace. This module adds what P3-1 left family-specific, without touching it:

- ``RuntimeFamilyAdapter``: what an adapter may do -- name its certified cases, map the arrival, build the
  family's certified writers, map treatments the engine already decided, and name its parameter snapshot --
  and what it may not: invent a latent value from a future trajectory, write a channel the family does not
  own, read the score, decide an order's fate, or touch runtime state. Each adapter delegates to the
  package Phase 2 certified for its family (``*_reference`` for the arrival, ``*_migration`` for the writers),
  so no mapping is re-derived here.
- ``ShadowParameterSnapshot``: a named, immutable parameter choice with its provenance. Every span it reads is
  a committed Phase-2 tuple (``acs_migration.LOSS_PER_MIN``, ``edema_migration.PROGRESSION``, ...) or a
  reference band's point, all declared ``synthetic_probe`` so the migration gate keeps blocking them: naming a
  witness is reading a region, never approving a value.
- ``ShadowReplayInput`` and ``replay_shadow_encounter``: the immutable input of one shadow run, and its
  deterministic replay. No wall clock, no UI state, no randomness, no provider call.
- ``ShadowDivergenceRecord``: the structured classification by domain.

Live shadow stays gated per family by ``runtime_shadow`` (P3-1 enables GI only); offline replay is available
for every family whose adapter maps its arrival deterministically.

P3-11 made ``ShadowPhysiologyRunner.advance`` the ONE execution primitive: the live session of
``runtime_shadow`` captures the authoritative inputs, builds the immutable mirrored events and calls this
runner, and the offline replay loads those same events and calls the same runner. There is no second
minute-advance, no second classifier and no second replay artifact, so live and replay are equal BY
CONSTRUCTION and the tests only have to confirm it (``LIVE_REPLAY_SINGLE_EXECUTION_PATH``).
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping as _ABCMapping
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Sequence

import runtime_shadow as rs

#: **El punto de extensión del arribo (TD-597).** Qué familias tienen un mapeo de arribo que lee el **caso que se
#: está atendiendo**, en vez de una referencia fija de la Fase 2.
#:
#: Separa las tres cosas que el punto 2 del mandato del 2026-12-29 pide separar, y que antes venían mezcladas:
#:
#: - **infraestructura de desarrollo** -- variantes, testigos y sondas -- sigue en `phase5_families`, fuera de
#:   cualquier camino del tiempo de ejecución; un módulo raíz no la lee y la guarda de aislamiento lo comprueba;
#: - **anclaje certificado** -- la regla que lee los valores que el caso declara -- vive AQUÍ, en la capa de sombra
#:   declarada, que ya es un cruce declarado hacia el núcleo: no añade ni un paquete ni un cruce;
#: - **mecanismos de enfermedad** -- los escritores -- siguen en cada adaptador, sin tocar.
#:
#: Añadir una familia es añadir una fila: la regla no es específica de ACS. Declarar una fila **no** concede
#: autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` y la concesión viva deciden eso, y ninguna las mira.
CERTIFIED_ARRIVAL_MAPPINGS = {
    "acs": {
        "reads": "los valores que el propio caso declara, por las rutas que el núcleo publica",
        "approved_for": "sombra y repetición fuera de línea; NO es una concesión de autoridad",
        "does_not_cover": ("la reserva cronotrópica, que la regla deriva y el caso no declara (TD-594)",
                           "un arribo que no sea sinusal, que la regla certificada se niega a anclar",
                           # TD-804: la severidad de llegada. Antes de que la reparación de TD-597 hiciera que el
                           # adaptador leyera el `case_id`, ACS recibía una referencia fija de la Fase 2 que SÍ
                           # llevaba reserva de bomba, deuda de oxígeno, exceso de lactato y razón de entrega; la
                           # coincidencia de su `sbp` 104 con la de `acs_70f_left_main` tapaba que no venían del
                           # caso. Ningún caso del banco declara ninguna de las cuatro, así que hoy un ACS de
                           # tronco izquierdo llega, a ojos del núcleo, con la bomba normal y sin deuda. Declararlo
                           # NO elige ninguna magnitud: qué debe declarar cada caso de ACS es decisión clínica
                           # pendiente, la misma pregunta que C-D0 abre para la hemorragia digestiva.
                           "la severidad de llegada --reserva de bomba, deuda de oxígeno, exceso de lactato y "
                           "razón de entrega--, que ningún caso del banco declara (TD-804)"),
        "decision": "punto 2 del mandato del 2026-12-29 (TD-597)",
    },
}

#: Los valores que el mapeo lee del caso, y los puntos de la banda. **Una sola declaración para las dos reglas**:
#: `phase5_families.arrival` las importa de aquí en vez de tener las suyas.
ARRIVAL_AUTHORED_ITEMS = ("sbp", "dbp", "hr", "rhythm", "spo2", "respiratory_rate", "crt_s", "mental_status",
                          "glucose_mg_dl", "lactate_mmol_l", "hb_g_dl", "potassium_mmol_l", "abg_paco2",
                          "abg_hco3", "abg_fio2_percent")
ARRIVAL_POINTS = ("lower", "midpoint", "upper")


def arrival_truth(family: str, case_id: str) -> dict:
    """Los valores que el caso declara, por las rutas que el núcleo publica. Lo no declarado vale ``None``."""
    import clinical_cases
    from clinical_core import opioid_reference
    variants = clinical_cases.FAMILIES[str(family)]["variants"]
    case = next((item for item in variants if item["id"] == case_id), None)
    if case is None:
        raise ValueError(f"{case_id!r} no es un caso de la familia {family!r}")
    out = {}
    for item, path in opioid_reference.TRUTH_PATHS.items():
        value = case
        for key in path:
            try:
                value = value[key]
            except (KeyError, TypeError):
                value = None
                break
        out[item] = value if path else None
    return out


def arrival_refusals(truth: "Mapping", authored_items: "Sequence[str]" = ARRIVAL_AUTHORED_ITEMS) -> list:
    """Por qué un arribo ya leído no se puede anclar, por nombre. Vacío significa que sí."""
    from clinical_core import acs_reference
    problems = []
    rhythm = str(truth["rhythm"] or "")
    if not rhythm.lower().startswith("sinus"):
        problems.append(f"only a sinus arrival is anchored: the case declares rhythm {rhythm!r}")
    missing = [name for name in authored_items if truth[name] is None]
    if missing:
        problems.append("the case does not state authored values the mapping reads: " + ", ".join(missing))
    if truth["mental_status"] is not None and truth["mental_status"] not in acs_reference.LEVEL_OF:
        problems.append(f"the consciousness scale of the core has no level {truth['mental_status']!r}")
    return problems


def intrinsic_sinus_rate(truth: "Mapping", point: str = "midpoint") -> float:
    """La regla compartida del núcleo: la frecuencia sinusal de reposo del adulto, a lo sumo la FC observada.

    **TD-594.** La frecuencia que el caso declara es la **observada** al ingreso y no es el estado basal del
    paciente: la intrínseca viaja en su propio campo (`Anchors.intrinsic_sinus_rate`), y la diferencia entre las
    dos queda conservada en vez de tapada.
    """
    from clinical_core import gi_reference
    low, mid, high = gi_reference.RESTING_HR
    hr = float(truth["hr"])
    return {"lower": float(low), "midpoint": min(float(mid), hr), "upper": min(float(high), hr)}[point]


def anchors_from_truth(case_id: str, truth: "Mapping", point: str = "midpoint", *,
                       authored_items: "Sequence[str]" = ARRIVAL_AUTHORED_ITEMS,
                       points: "Sequence[str]" = ARRIVAL_POINTS, on_refusal=ValueError, **changes):
    """**La ÚNICA construcción de anclas de arribo desde un caso del banco.**

    Vive aquí, en la capa de sombra declarada, y no en el paquete de sólo desarrollo, porque es el anclaje
    certificado y no infraestructura de desarrollo: `phase5_families.arrival` la **llama** en vez de tener la suya,
    así que no hay dos reglas que puedan separarse. Que la de desarrollo siga dando exactamente lo mismo que antes
    está medido caso por caso, sobre los 31 casos del banco.
    """
    from clinical_core.acs_reference import LEVEL_OF
    from clinical_core.derived import Anchors
    from clinical_core.state import CASE_PARAMETERS, RhythmCode, RhythmState
    problems = arrival_refusals(truth, authored_items)
    if problems:
        raise on_refusal("; ".join(problems))
    intrinsic = changes.pop("intrinsic_sinus_rate",
                            intrinsic_sinus_rate(truth, arrival_point(point, call="anchors_from_truth",
                                                                       points=points)))
    declared = {name: "synthetic_probe" for name in ("intrinsic_sinus_rate", *changes) if name in CASE_PARAMETERS}
    return Anchors(case_id=case_id, sbp=float(truth["sbp"]), dbp=float(truth["dbp"]), hr=float(truth["hr"]),
                   spo2=float(truth["spo2"]), respiratory_rate=float(truth["respiratory_rate"]),
                   crt_s=float(truth["crt_s"]), lactate=float(truth["lactate_mmol_l"]),
                   hb=float(truth["hb_g_dl"]), glucose=float(truth["glucose_mg_dl"]),
                   k=float(truth["potassium_mmol_l"]), fio2=float(truth["abg_fio2_percent"]) / 100.0,
                   rhythm=RhythmState(RhythmCode.SINUS, float(truth["hr"]), 1.0, True),
                   consciousness_level=LEVEL_OF[truth["mental_status"]], intrinsic_sinus_rate=intrinsic,
                   arrival_bicarbonate=float(truth["abg_hco3"]), arrival_paco2=float(truth["abg_paco2"]),
                   declared=declared, **changes)


def bank_arrival(family: str, case_id: str, point: str = "midpoint", **changes):
    """Las anclas del arribo que **el caso declara**, para una familia con mapeo certificado."""
    if family not in CERTIFIED_ARRIVAL_MAPPINGS:
        raise ValueError(f"la familia {family!r} no declara un mapeo de arribo certificado: añadir una fila a "
                         "CERTIFIED_ARRIVAL_MAPPINGS es una decisión metodológica, no un cableado")
    return anchors_from_truth(case_id, arrival_truth(family, case_id), point, **changes)

MODULE_VERSION = "P3-4"

#: The domains a divergence is reported in (P3-4O).
DOMAINS = ("HEMODYNAMICS", "RESPIRATION", "OXYGENATION", "ACID_BASE", "METABOLIC", "HR_RHYTHM",
           "CONSCIOUSNESS", "COLLAPSE", "INTERVENTIONS")
#: Which domain each comparison variable belongs to. Anything unlisted is reported as NOT_COMPARABLE.
DOMAIN_OF = {
    "V_ml_eq": "HEMODYNAMICS", "sbp": "HEMODYNAMICS", "dbp": "HEMODYNAMICS", "map": "HEMODYNAMICS",
    "crt_s": "HEMODYNAMICS", "delivery_rel": "HEMODYNAMICS",
    "hr": "HR_RHYTHM", "rhythm": "HR_RHYTHM", "pulse_present": "COLLAPSE",
    "spo2": "OXYGENATION", "fio2": "OXYGENATION",
    "respiratory_rate": "RESPIRATION",
    "lactate_mmol_l": "METABOLIC", "D": "METABOLIC", "glucose_mg_dl": "METABOLIC", "k_mmol_l": "METABOLIC",
    "hb_g_dl": "INTERVENTIONS", "fluid_delivered_ml": "INTERVENTIONS",
    "blood_delivered_units": "INTERVENTIONS", "hemostasis_relief": "INTERVENTIONS",
    "transfusion_overload_units": "INTERVENTIONS",
    "consciousness_level": "CONSCIOUSNESS",
}
#: Statuses a divergence record carries (P3-4O). No numeric safety threshold anywhere.
EXPECTED_ARCHITECTURAL = rs.EXPECTED
PARAMETER_DISABLED = rs.PARAMETER_DISABLED
REGION_DIVERGENCE = "REGION_DIVERGENCE"
MAPPING_GAP = rs.MAPPING_GAP
TREATMENT_GAP = "TREATMENT_GAP"
#: Un solo texto para el hueco de soporte ventilatorio, que tres familias declaran igual.
NIV_GAP = "NIV, bag-mask and intubation have no core target (P2K-3 recruitment is off)"

#: P3-122: why ACS is not in the live-family list yet. Not a treatment gap: an ARRIVAL MAPPING gap.
ACS_LIVE_GAP = (
    "ACS_LIVE_MANAGEMENT_SHADOW_BLOCKED_BY_ARRIVAL_MAPPING: the ACS adapter's treatment semantics are "
    "ready for a live encounter -- oxygen is mapped, and reperfusion is built from the engine's own "
    "reperfusion_at, never from the referral's minute -- but its anchors() ignores the encounter state "
    "and returns a fixed Phase-2 reference arrival, where the GI adapter maps the arrival it is given. "
    "Live, this family would compute a reference patient's trajectory and label it this patient's, and "
    "the engine authors more ACS variants than the single case this adapter declares. Closing this needs "
    "a certified ACS arrival mapping, which is a methodological decision and not a wiring change."
)
BOUNDARY = rs.BOUNDARY
UNEXPECTED = rs.UNEXPECTED
NOT_COMPARABLE = rs.NOT_COMPARABLE

#: The three points a region witness may take -- the names the reference modules' own ``Band`` uses -- and
#: the committed default, which reads no band at all.
POINTS = ("lower", "midpoint", "upper")
COMMITTED = "committed_default"
#: Los CUATRO nombres de punto que este repositorio declara, y los únicos que `_point_index` admite (`TD-862`).
POINT_NAMES = (COMMITTED,) + POINTS


@dataclass(frozen=True)
class ShadowParameterSnapshot:
    """A named parameter choice with its provenance. Immutable; never a claim of clinical approval."""

    id: str
    family: str
    point: str
    #: Where each value comes from: the module and the committed tuple or band it was read from.
    provenance: tuple
    approved: bool = False

    def __post_init__(self):
        if self.approved:
            raise ValueError("a shadow snapshot never carries an approved clinical value")
        if self.point not in POINTS + (COMMITTED,):
            raise ValueError(f"unknown snapshot point {self.point!r}")

    def to_dict(self) -> dict:
        return {"id": self.id, "family": self.family, "point": self.point,
                "provenance": list(self.provenance), "approved": False}


@dataclass(frozen=True)
class RegionDeclaration:
    """What a family's live development region IS, said once (P3-174).

    Before this, the one live region (the opioid transmission fraction, P3-140) was written into the ensemble, the trace
    store and the replay checks as constants. A second family declares its own region here instead: the profile field its
    witnesses set, the declared value of each witness, what the trace says about the region, the readings the derived view
    spans, and the core versions in which that field exists. The opioid declaration reproduces the old constants exactly,
    so every opioid record and digest is unchanged. A declaration approves nothing: a witness is a reading of a region.
    """

    parameter: str
    classification: str
    #: witness name -> the declared value of its parameter, plain (numbers, or the dict of a profile object).
    witnesses: Mapping[str, Any]
    #: What a trace and a record say about the region beyond its parameter and classification.
    region: Mapping[str, Any]
    #: The readings the ensemble's derived view spans (min and max per minute; never a trajectory).
    view: tuple
    #: Core versions in which the parameter exists; None means any certified member of the lineage.
    requires_core: tuple | None = None
    #: Per-run facts read from the profile the run used (the opioid run also names its declared respiratory quotient).
    extras: Callable[[Any], Mapping[str, Any]] | None = None


def declared_value_of(profile: Any, parameter: str) -> Any:
    """The value of a witness parameter on the profile a run used, plain: a profile object is read as its dict."""
    if profile is None:
        return None
    value = getattr(profile, parameter)
    return value.to_dict() if hasattr(value, "to_dict") else value


@dataclass(frozen=True)
class ShadowMinuteResult:
    minute: int
    state_digest: str
    derived: Mapping[str, Any]


@dataclass(frozen=True)
class ShadowDivergenceRecord:
    minute: int
    domain: str
    variable: str
    legacy: Any
    core: Any
    status: str
    reasons: tuple = ()


@dataclass(frozen=True)
class ShadowReplayInput:
    """Everything a shadow run needs, and nothing else: no UI state, no clock, no randomness."""

    case_id: str
    family: str
    adapter_version: str
    snapshot: Mapping[str, Any]
    minutes: int
    #: The resident actions as the engine decided them, in order, with their fate already settled.
    actions: tuple
    #: ``integration.scenario_to_dict``: anchors, contributors and profile, all serializable.
    scenario: Mapping[str, Any]
    versions: Mapping[str, Any] = field(default_factory=dict)
    #: The acceptance scenario this run belongs to, when a harness named one (P3-11-11).
    scenario_id: str | None = None

    def to_dict(self) -> dict:
        return {"case_id": self.case_id, "family": self.family, "adapter_version": self.adapter_version,
                "snapshot": dict(self.snapshot), "minutes": self.minutes,
                "actions": [dict(action) for action in self.actions], "scenario": dict(self.scenario),
                "versions": dict(self.versions), "scenario_id": self.scenario_id}

    def digest(self) -> str:
        return hashlib.sha256(json.dumps(self.to_dict(), sort_keys=True, default=str)
                              .encode("utf-8")).hexdigest()


class RuntimeFamilyAdapter:
    """What a family must supply to be shadowed. Read-only by contract; see the module docstring."""

    family = ""
    version = ""
    cases: tuple = ()
    #: Whether this adapter may run inside a live encounter (P3-7 decides; P3-1 enabled GI only).
    live = False
    #: Runtime action types this family maps to a core contributor, and the ones it declares as gaps.
    maps: tuple = ()
    gaps_declared: Mapping[str, str] = {}
    #: P3-396: the witness of the common vasoconstrictor support (PHASE2_AMENDMENT_3) a DEVELOPMENT copy of this adapter declares
    #: (``runtime_tone_support.with_tone_support``), or None -- which is every registered adapter: no family declares the reader by registration.
    tone_support_witness: str | None = None
    #: The witness of the PHASE2_AMENDMENT_2 consciousness region a development adapter carries, or None -- every adapter but the GI witnesses of P3-174.
    #: Declared here so that a reader of any family's adapter asks for it by name (P3-396: tone support is not declared on such a witness).
    amendment_2_witness: str | None = None

    #: *[2026-12-31, `TD-960`]* **La razón declarada que el mandato exige**, por llamada: si el punto de desarrollo
    #: ELIGE un valor en `anchors`, `writers` y `profile`. `False` dice «este adaptador no lee el punto en esta
    #: llamada», que es la segunda salida que `TD-922` plantea. No sustituye a la validación: la frontera valida en
    #: las diez igualmente, porque una declaración no se mantiene sola. `test_adapter_point_contract.py` la **mide**
    #: llamando con los cuatro nombres declarados, y una declaración que no coincida con lo medido es una falla.
    reads_point: Mapping[str, bool] = {"anchors": False, "writers": False, "profile": False}

    def supports(self, case_id: str) -> str | None:
        """None when the case is one this adapter certifies, else the reason it is refused."""
        return None if case_id in self.cases else f"{case_id!r} is not a certified {self.family} case"

    def snapshot(self, point: str = COMMITTED) -> ShadowParameterSnapshot:
        raise NotImplementedError

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        raise NotImplementedError

    def profile(self, point: str):
        raise NotImplementedError

    def writers(self, case_id: str, point: str, state: Mapping | None = None) -> tuple:
        raise NotImplementedError

    def arrival_identity(self, anchors, state: Mapping) -> list:
        """The family's OWN certified arrival identity requirements, beyond the shared ARRIVAL_ELIGIBLE rule
        (``runtime_shadow.arrival_eligibility``): [(name, live, certified)] for each difference. None by
        default: a family whose certified mapping reads the live state (GI) needs nothing more than the
        shared rule. A family whose mapping reads the authored case must prove the live case is that one."""
        return []

    def region_witnesses(self) -> dict:
        """Name -> a development adapter for each witness of a declared DEVELOPMENT TEST REGION this family
        runs LIVE as an ensemble (P3-140). Empty for a family that declares none, which is every family but
        the opioid one and (P3-174) the GI one: the registered adapter itself never carries a witness."""
        return {}

    def region_declaration(self) -> "RegionDeclaration | None":
        """What the region those witnesses sample is (P3-174); None for a family that declares no region."""
        return None

    def interventions(self, mirrored: Sequence, state: Mapping | None = None) -> tuple:
        """(contributors, gaps): only actions the engine already executed, each mapped once or declared.

        P3-141 corrected a silent drop here. An adapter that lists ``oxygen`` in ``maps`` and inherits this
        method used to get NO contributor for it: the order was neither applied nor declared as a gap, so
        three families (oedema, embolism, asthma) said oxygen was mapped while their shadow ignored it.
        Oxygen is the one intervention every family maps the same way, through the common oxygenation path,
        so it is built here; a kind in ``maps`` this method cannot build is declared, never dropped.
        """
        from clinical_core.interventions.oxygen import Oxygen
        built, gaps = [], []
        for event in mirrored:
            if event.kind == "oxygen" and "oxygen" in self.maps:
                built.append(Oxygen(event.order_id, event.minute, event.fio2_after))
            elif event.kind in self.maps:
                gaps.append({"kind": event.kind, "order_id": event.order_id,
                             "why": f"{event.kind} is listed as mapped but this adapter builds no contributor "
                                    "for it"})
            else:
                gaps.append({"kind": event.kind, "order_id": event.order_id,
                             "why": self.gaps_declared.get(event.kind,
                                                           "no core intervention for this order type")})
        return tuple(built), gaps


# -- the six certified families ------------------------------------------------------------------------------

def registry_region() -> dict:
    """The profile magnitudes whose Phase-2 region is a region, from the frozen calibration registry.

    Three rules, all of them refusals:

    - a magnitude the registry holds (``lower == upper``) is not a region and is never moved;
    - a magnitude the committed profile leaves unset is a mechanism Phase 2 left OFF: a witness never
      turns one on, so it is excluded even when the registry carries a span for it;
    - nothing here is approved. ``REGISTRY`` says 0 magnitudes are faculty-approved and a witness is a
      reading of the declared region, never a selection.
    """
    from clinical_core import calibration
    from clinical_core.derived import DEFAULT_PROFILE
    import dataclasses
    fields = {field.name for field in dataclasses.fields(DEFAULT_PROFILE)}
    out = {}
    for name, entry in calibration.REGISTRY.items():
        if entry.target != "profile" or name not in fields:
            continue
        if entry.lower is None or entry.upper is None or float(entry.upper) <= float(entry.lower):
            continue
        if getattr(DEFAULT_PROFILE, name) is None:
            # The committed profile leaves this mechanism OFF; a witness never turns one on.
            continue
        out[name] = entry
    return out


def _bundle_profile(point: str):
    """The committed profile, or the lower/upper corner of the declared region as a named bundle.

    It is a CORNER of the region, not a distribution and not a correlation claim: every magnitude is read
    at the same named edge of its own certified span. ``POINTS``' midpoint is the committed profile, which
    is not the registry midpoint for every magnitude -- ``region_notes`` says exactly where they differ.
    """
    import dataclasses
    from clinical_core.derived import DEFAULT_PROFILE
    # FALLA CERRADO. Antes esta linea era `edge = "lower" if point == "lower" else "upper"`, de modo que
    # CUALQUIER cadena desconocida -- una errata, o un nombre de testigo como "CENTER_REFERENCE", que no es un
    # punto de perfil -- devolvia en silencio el rincon SUPERIOR de la region. Quien la pasara media el rincon
    # upper creyendo medir otra cosa, y lo hacia sin ningun aviso. Medido: `esto_no_existe`, `CENTER_REFERENCE`
    # y `MIDDLE` devolvian los mismos campos que `upper`, y ninguno los del perfil comprometido.
    # *[2026-12-31, `TD-960`: la comprobacion ya no se reimplementa aqui. Delega en `require_point`, la UNICA
    # validacion de la frontera, que ademas nombra la categoria que recibio. El valor devuelto no cambia para
    # ninguno de los cuatro nombres declarados, medido byte a byte.]*
    point = require_point(point, call="_bundle_profile")
    if point in (COMMITTED, "midpoint"):
        return DEFAULT_PROFILE
    edge = point
    return dataclasses.replace(DEFAULT_PROFILE,
                               **{name: float(getattr(entry, edge))
                                  for name, entry in registry_region().items()})


def region_notes() -> dict:
    """Where the committed profile sits inside each declared region: the honest reading of the bundle."""
    from clinical_core.derived import DEFAULT_PROFILE
    notes = {}
    for name, entry in registry_region().items():
        committed = float(getattr(DEFAULT_PROFILE, name))
        where = "midpoint" if committed == float(entry.midpoint) else (
            "lower edge" if committed == float(entry.lower) else
            "upper edge" if committed == float(entry.upper) else "inside, off the midpoint")
        notes[name] = {"committed": committed, "lower": float(entry.lower),
                       "midpoint": float(entry.midpoint), "upper": float(entry.upper), "where": where}
    return notes


def _point_index(point: str, span: Sequence) -> int:
    """low / midpoint / high as the first, middle and last point of a committed Phase-2 span.

    *[2026-12-30, `TD-862`]* **Falla cerrado ante un nombre que nadie declaró.** La última línea era
    ``return 0 if point == "lower" else len(span) - 1``: cualquier nombre que no fuera ``lower`` —uno mal escrito, uno
    de otra nomenclatura, o un nombre de testigo de una región como ``CENTER_REFERENCE``— devolvía **el último índice
    del tramo**, es decir el extremo **superior** de una región de desarrollo que nadie ha elegido, y lo devolvía en
    silencio y como si fuera una medición.

    Lo que eso costó, medido: la tabla publicada de qué observable mueve cada escritor certificado corría en
    ``POINT = "CENTER_REFERENCE"`` y afirmaba que el edema pulmonar **mueve la consciencia**. No la mueve en el punto
    comprometido; la movía porque ese nombre caía al extremo superior, donde su escritor progresa al doble (0,01
    frente a 0,005). Una afirmación publicada sobre un punto que no existe.

    Un nombre no declarado es ahora un error, no una elección. Los cuatro que el repositorio declara son
    ``COMMITTED`` y los tres de ``POINTS``; es la misma lista que el perfil comprometido de la hemorragia digestiva ya
    exigía por su cuenta, y la única familia que la exigía.
    """
    # *[2026-12-31, `TD-960`: delega en `require_point`, la ÚNICA validación de la frontera. El mensaje ahora
    # nombra además la CATEGORÍA del valor recibido, de modo que el error dice qué se confundió con qué.]*
    point = require_point(point, call="_point_index")
    if point in (COMMITTED, "midpoint"):
        return len(span) // 2
    return 0 if point == "lower" else len(span) - 1


# == La frontera común de los adaptadores: las CINCO categorías ===============================================
#
# *[2026-12-31, `TD-960`. Mandato: «centralizar la validación de los puntos de desarrollo en la frontera común de
# los adaptadores», distinguiendo **adaptador registrado · adaptador experimental · punto de región · testigo
# experimental · configuración comprometida**, de modo que «un adaptador no debe poder recibir otro adaptador donde
# corresponde un punto» y «un punto desconocido nunca debe caer silenciosamente en el extremo superior ni ser
# ignorado sin una razón declarada».]*
#
# **Por qué existe esto, medido y no supuesto.** `TD-862` midió que el resolvedor de índices devolvía el extremo
# SUPERIOR ante cualquier nombre no declarado, y eso publicó tres cifras falsas y corrió la mitad cuantitativa de un
# expediente en un punto que nadie eligió. `TD-865` midió la cara que faltaba: `GiHaemorrhageAdapter.witness(nombre)`
# **devuelve otro adaptador**, no un punto, y de las tres llamadas que lo recibían **sólo `profile()` validaba**.
# `TD-922` midió el residuo: en 5 de los 10 adaptadores registrados las tres llamadas aceptaban cualquier nombre.
#
# **Las cinco categorías, en el código y no sólo en la prosa.** Cada una tiene un tipo y una prueba de pertenencia, y
# `categorise` devuelve exactamente una. Un valor de una categoría **no puede pasar por otra**: ésa es la propiedad
# que `require_point` hace cumplir y que el control negativo del mandato ejercita en las diez familias.
REGISTERED_ADAPTER = "REGISTERED_ADAPTER"
EXPERIMENTAL_ADAPTER = "EXPERIMENTAL_ADAPTER"
REGION_POINT = "REGION_POINT"
EXPERIMENTAL_WITNESS = "EXPERIMENTAL_WITNESS"
COMMITTED_CONFIGURATION = "COMMITTED_CONFIGURATION"
#: Las cinco, en el orden en que el mandato las nombra.
CATEGORIES = (REGISTERED_ADAPTER, EXPERIMENTAL_ADAPTER, REGION_POINT, EXPERIMENTAL_WITNESS,
              COMMITTED_CONFIGURATION)
#: Lo que no es ninguna de las cinco. No es una sexta categoría: es la ausencia de categoría, y nunca se acepta.
UNCLASSIFIED = "UNCLASSIFIED"

#: Qué ES cada categoría, dicho una vez, para que un mensaje de error y un informe lean la misma frase.
CATEGORY_MEANING = {
    REGISTERED_ADAPTER: ("uno de los adaptadores que `REGISTERED_ADAPTERS` tiene por su familia, por IDENTIDAD: "
                         "registrar no es certificar ni conceder autoridad"),
    EXPERIMENTAL_ADAPTER: ("una copia de desarrollo de un adaptador --`witness()`, `configured()`, "
                           "`development()`--, que el registro NUNCA tiene y que lleva sus propias magnitudes"),
    REGION_POINT: (f"uno de los nombres de punto que este repositorio declara: {', '.join(repr(n) for n in POINTS)}; "
                   "un borde o el medio de una región ya comprometida de la Fase 2"),
    EXPERIMENTAL_WITNESS: ("el NOMBRE de un testigo de una región de desarrollo (`LOW`, `CENTER_REFERENCE`, "
                           "`HIGH`): se parece a un punto y no lo es, y ninguno está elegido ni aprobado"),
    COMMITTED_CONFIGURATION: (f"la configuración comprometida: el punto {COMMITTED!r}, que no lee ninguna banda, o "
                              "un objeto de configuración fijado (`runtime_pressure_snapshot.PressureConfiguration`)"),
}

#: Los tres nombres de testigo que TODA región declarada de este repositorio usa. No se teclea una cuarta lista: una
#: prueba comprueba que ésta es exactamente la unión de los testigos que declaran los diez adaptadores registrados y
#: las tablas de `phase5_families`. Un nombre de aquí NUNCA es un punto.
WITNESS_NAMES = ("LOW", "CENTER_REFERENCE", "HIGH")


class AdapterContractError(ValueError):
    """Un valor cruzó la frontera del adaptador por la categoría equivocada.

    `ValueError` a propósito: los tres sitios que ya fallaban cerrado ante un punto no declarado
    (`_point_index`, `_bundle_profile`, `ShadowParameterSnapshot.__post_init__`) levantaban `ValueError`, y
    `test_phase9_intravascular_balance.py` ya lo pincha. Centralizar no cambia el tipo que un llamador espera.
    """

    def __init__(self, message: str, *, got: str = UNCLASSIFIED, expected: str = REGION_POINT,
                 family: str | None = None, call: str | None = None):
        super().__init__(message)
        self.got, self.expected, self.family, self.call = got, expected, family, call


def _is_adapter(value: Any) -> bool:
    """Un adaptador, su clase, o la FÁBRICA de uno. Las tres se han pasado donde va un punto.

    `witness` y `configured` son `classmethod`s: pasar `adaptador.witness` **sin llamarla** entrega un objeto de
    método ligado cuyo `__self__` es la CLASE del adaptador. No es ni un adaptador ni un punto. Medido: cinco sitios
    del árbol lo hacían (`test_phase6_haemorrhage_obstruction.py`, `test_phase6_arrival_and_source_control.py`), y
    como `anchors()` no leía el punto, corrían en verde. La frontera los trata por lo que son: no un punto.
    """
    if isinstance(value, RuntimeFamilyAdapter):
        return True
    if isinstance(value, type) and issubclass(value, RuntimeFamilyAdapter):
        return True
    bound = getattr(value, "__self__", None)          # un método o `classmethod` ya ligado
    if isinstance(bound, RuntimeFamilyAdapter):
        return True
    return isinstance(bound, type) and issubclass(bound, RuntimeFamilyAdapter)


def _is_registered(adapter: Any) -> bool:
    """Por IDENTIDAD, nunca por igualdad: `REGISTERED_ADAPTERS` tiene los MISMOS objetos que `ADAPTERS`, y la
    plomería del tono y la sombra viva del opioide ya comparan adaptadores por identidad."""
    try:
        return any(adapter is held for held in REGISTERED_ADAPTERS.values())
    except Exception:
        return False


def _is_committed_configuration(value: Any) -> bool:
    """Un objeto de configuración comprometida y fijado. Se reconoce por su forma declarada, sin importar el módulo
    de la Fase 3 (importarlo aquí sería un ciclo: `runtime_pressure_snapshot` importa esta capa)."""
    return (not isinstance(value, str)
            and hasattr(value, "snapshot_id") and hasattr(value, "configuration_digest"))


def categorise(value: Any) -> str:
    """La categoría de un valor, exactamente una de las cinco, o `UNCLASSIFIED`.

    El orden importa y es el que impide que una categoría se confunda con otra: primero los objetos (un adaptador
    nunca es una cadena), luego la configuración comprometida, y sólo al final las cadenas. `'midpoint'` se declara
    `REGION_POINT` aunque el perfil comprometido de `_bundle_profile` coincida con él: son dos declaraciones
    distintas que hoy dan el mismo perfil, y `region_notes()` dice exactamente dónde se separan.
    """
    if _is_adapter(value):
        return REGISTERED_ADAPTER if _is_registered(value) else EXPERIMENTAL_ADAPTER
    if _is_committed_configuration(value):
        return COMMITTED_CONFIGURATION
    if isinstance(value, str):
        if value == COMMITTED:
            return COMMITTED_CONFIGURATION
        if value in POINTS:
            return REGION_POINT
        if value in WITNESS_NAMES:
            return EXPERIMENTAL_WITNESS
    return UNCLASSIFIED


def _where(family: str | None, call: str | None) -> str:
    place = f"{family}.{call}()" if family and call else (call or family or "la frontera del adaptador")
    return place


def require_point(value: Any, *, family: str | None = None, call: str | None = None,
                  names: "Sequence[str]" = POINT_NAMES) -> str:
    """**La única validación de un punto de desarrollo.** Devuelve un nombre declarado, o falla cerrado.

    Las dos direcciones que el mandato pide demostrar:

    - **muerde** ante un adaptador (registrado o experimental), ante un nombre de testigo, ante una configuración
      comprometida pasada donde va un nombre, ante `None` y ante cualquier cadena que nadie declaró. El mensaje
      **nombra la categoría que recibió**, de modo que el error dice qué se confundió con qué;
    - **no muerde** ante los cuatro nombres que el repositorio declara (`POINT_NAMES`), que devuelve tal cual. Un
      punto válido pasa por aquí sin cambiar de valor, así que centralizar no mueve ninguna medición.

    Deliberadamente NO acepta la configuración comprometida como objeto: una configuración se entrega por su propio
    parámetro (`GiHaemorrhageAdapter.configured`), nunca por el del punto.
    """
    if isinstance(value, str) and value in tuple(names):
        return value
    got = categorise(value)
    shown = value if isinstance(value, str) else f"{type(value).__name__}"
    raise AdapterContractError(
        # La frase «no es un punto de perfil declarado» se conserva **literal** de los dos mensajes que esta
        # frontera sustituye: hay controles negativos que la pinchan con `pytest.raises(..., match=...)`
        # (`test_consciousness_recovery_measurement.py`), y conservar compatibilidad incluye el texto por el que un
        # control pregunta. Lo nuevo --la categoría recibida-- se añade detrás, no en lugar de ella.
        f"{_where(family, call)}: {shown!r} no es un punto de perfil declarado. Recibido: {got} "
        f"({CATEGORY_MEANING.get(got, 'ninguna de las cinco categorías de la frontera')}). "
        f"Se esperaba uno de {', '.join(repr(name) for name in tuple(names))}. "
        "Un nombre no declarado NO cae al extremo superior del tramo y NO se ignora en silencio.",
        got=got, expected=REGION_POINT, family=family, call=call)


def arrival_point(value: Any, *, family: str | None = None, call: str | None = None,
                  points: "Sequence[str]" = POINTS) -> str:
    """El punto que la regla de arribo lee: `COMMITTED` **se traduce a `'midpoint'`**, declarado y no por descarte.

    Sustituye a `point if point in POINTS else 'midpoint'`, que era la MISMA puerta de `TD-862` con el pestillo a
    medio echar: hacía bien su trabajo con los cuatro nombres declarados y además tragaba cualquier otro. Para los
    cuatro declarados devuelve exactamente lo mismo que esa expresión; para todo lo demás falla cerrado.
    """
    point = require_point(value, family=family, call=call, names=(COMMITTED,) + tuple(points))
    return "midpoint" if point == COMMITTED else point


def point_reading(adapter: Any) -> dict:
    """Qué dice un adaptador de sí mismo sobre el punto, y qué hace: la «razón declarada» que el mandato exige.

    `reads_point` es una DECLARACIÓN del adaptador. No se cree sola: `test_adapter_point_contract.py` la mide
    llamando a las tres con los cuatro nombres declarados y comparando los resultados, y una declaración que no
    coincida con lo medido es una falla. Por eso la frontera valida en las DIEZ en vez de confiar en la frase.
    """
    return {"family": adapter.family, "reads_point": dict(getattr(adapter, "reads_point", {})),
            "registered": _is_registered(adapter),
            "category": categorise(adapter),
            # *[`TD-878`]* La elección del paciente representante se hace **visible** aquí y NO se decide: la frontera
            # devuelve los casos certificados en su orden declarado y dice que `cases[0]` es una elección silenciosa
            # de quien mide, no una decisión clínica. Elegirla es criterio clínico y este módulo no lo tiene.
            "cases": tuple(adapter.cases),
            "representative_not_chosen": (
                "`cases[0]` es el paciente que un arnés mide cuando pide «la familia»; hacer crecer el censo de casos "
                "cambia a quién se mide. Esta frontera no elige representante: es criterio clínico (`TD-878`)")}


#: P3-174, PHASE2_AMENDMENT_2 (reversible systemic encephalopathy F, the composite consciousness level and the soft circulatory
#: collapse) as the faculty accepted it for GI DEVELOPMENT SHADOW on 2026-11-11. Three named witnesses of one region (every
#: magnitude at the low, middle and high end of its development behavioural region). They exist only to run a development
#: ensemble and to test with: no committed profile declares any of them, CENTER_REFERENCE is not a preferred value, and nothing
#: here is clinical truth. The amendment is supported for GI ONLY (FD 2026-11-11): the adapter of no other family carries it.
GI_AMENDMENT_2_FIELD = "amendment_2"
GI_AMENDMENT_2_WITNESS_NAMES = ("LOW", "CENTER_REFERENCE", "HIGH")
GI_AMENDMENT_2_CLASSIFICATION = "FACULTY_DEFINED_DEVELOPMENT_BEHAVIORAL_REGION"
#: Which magnitude of the profile each part of the amendment is (P3-174A): the provenance a reader of a witness is shown.
GI_AMENDMENT_2_PROVENANCE = {
    "F rise witness": ("burden_rise_tau",),
    "F fall witness": ("burden_clear_tau",),
    "relative-delivery thresholds": ("delivery_normal", "delivery_severe"),
    "perfusion thresholds": ("perfusion_normal", "perfusion_severe"),
    "collapse persistence and recovery": ("collapse_rise_tau", "collapse_clear_tau", "impending_burden",
                                          "established_burden"),
}
GI_AMENDMENT_2_RECOVERY = ("faculty interpretation 2026-11-11: from an impairment of about 0.80, the observable level crosses "
                           "below 0.50 in about 3 to 5 simulated minutes once the upstream physiology has recovered enough; "
                           "it does NOT require normalisation below 0.25 in that interval")
GI_AMENDMENT_2_NOT_SUPPORTED = ("opioid", "acs", "pulmonary_edema", "pulmonary_embolism", "asthma")


def _gi_amendment_2_extras(profile: Any) -> dict:
    """What a witness run says about the parameter it ran with, group by group, each one a development region's point."""
    if profile is None or getattr(profile, GI_AMENDMENT_2_FIELD) is None:
        return {"provenance": None}
    from clinical_core import systemic_consciousness as sc
    values = getattr(profile, GI_AMENDMENT_2_FIELD).to_dict()
    return {"provenance": {group: {name: {"value": values[name], "origin": sc.IDENTIFIABILITY[name],
                                          "status": "DEVELOPMENT_BEHAVIORAL_REGION"} for name in names}
                           for group, names in GI_AMENDMENT_2_PROVENANCE.items()}}


class GiHaemorrhageAdapter(RuntimeFamilyAdapter):
    """GI haemorrhage: the reference adapter. Its mapping is the one Phase 2 pinned with a golden.

    Since P3-174 this adapter runs, beside the session's own committed-profile run, the three development witnesses of
    PHASE2_AMENDMENT_2 (``region_witnesses``), each its own trajectory, none selected and none averaged. The registered
    adapter keeps the committed profile, where the amendment is OFF: the session's own run is the legacy-compatible one.
    """

    family = "gi_bleed"
    version = "gi_haemorrhage/P3-4"
    #: *[`TD-960`]* Si el punto de desarrollo **elige un valor** en cada llamada. Medido, no afirmado:
    #: `test_adapter_point_contract.py` lo vuelve a derivar llamando con los cuatro nombres declarados.
    reads_point = {"anchors": False, "writers": False, "profile": True}
    cases = ("gi_bleed_57m", "gi_bleed_72f")
    live = True
    maps = ("fluid", "blood", "oxygen", "ppi")
    #: The witness this adapter was built with (None: the registered adapter, the committed profile).
    amendment_2_witness: str | None = None
    #: P3-378: the ratified GI pressure configuration this adapter runs (``runtime_pressure_snapshot.PressureConfiguration``), or None for the older committed point
    #: (``gi_pressure_committed``). It is carried by a DEVELOPMENT adapter that is never registered, and it is re-checked every time it is used.
    pressure_configuration: Any = None

    @classmethod
    def witness(cls, name: str, pressure_configuration: Any = None) -> "GiHaemorrhageAdapter":
        """A development adapter carrying ONE witness of the Amendment-2 region. Never registered. With a pressure configuration the witness runs the SAME hemodynamics as the
        session's own run (the consciousness witnesses are never compared under another point's pressure)."""
        if name not in GI_AMENDMENT_2_WITNESS_NAMES:
            raise ValueError(f"unknown Amendment-2 witness {name!r}: {list(GI_AMENDMENT_2_WITNESS_NAMES)}")
        adapter = cls()
        adapter.amendment_2_witness = name
        adapter.version = f"{cls.version}+amendment_2/P3-174"
        if pressure_configuration is not None:
            adapter._with_pressure(pressure_configuration)
        return adapter

    @classmethod
    def configured(cls, pressure_configuration: Any) -> "GiHaemorrhageAdapter":
        """P3-378: the GI adapter running the ratified ``GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1`` (the profile's scale and arrival position, the haemorrhage's rate and every
        crystalloid's kernel), the committed profile otherwise. A development adapter: never in ``ADAPTERS``, and it refuses a configuration that is not the pinned one."""
        adapter = cls()
        adapter._with_pressure(pressure_configuration)
        return adapter

    def _with_pressure(self, pressure_configuration: Any) -> None:
        import runtime_pressure_snapshot as pressure
        if not pressure.configuration_is_pinned(pressure_configuration):
            raise pressure.PressureBindingError([pressure.MODIFIED_PARAMETER])
        self.pressure_configuration = pressure_configuration
        self.version = f"{self.version}+pressure/{pressure_configuration.snapshot_id}"

    def region_witnesses(self) -> dict:
        """The live ensemble of the registered adapter: every witness, in declared order. A witness adapter declares
        none of its own, so an ensemble never nests."""
        if self.amendment_2_witness is not None:
            return {}
        return {name: type(self).witness(name, self.pressure_configuration) for name in GI_AMENDMENT_2_WITNESS_NAMES}

    def region_declaration(self) -> RegionDeclaration:
        from clinical_core import systemic_consciousness as sc
        return RegionDeclaration(
            GI_AMENDMENT_2_FIELD, GI_AMENDMENT_2_CLASSIFICATION,
            {name: sc.WITNESSES[name].to_dict() for name in GI_AMENDMENT_2_WITNESS_NAMES},
            {"status": sc.STATUS,
             "regions": {name: {"lower": lo, "upper": hi, "reading": why, "origin": sc.IDENTIFIABILITY[name]}
                         for name, (lo, hi, why) in sc.REGIONS.items()},
             "provenance_groups": {group: list(names) for group, names in GI_AMENDMENT_2_PROVENANCE.items()},
             "observable_categories": list(sc.CATEGORIES), "category_cuts": list(sc.CATEGORY_CUTS),
             "recovery_interpretation": GI_AMENDMENT_2_RECOVERY,
             "supported_family": self.family, "not_supported": list(GI_AMENDMENT_2_NOT_SUPPORTED),
             "state_only": "the collapse and consciousness states are physiological state: none terminates an encounter"},
            ("consciousness_level", "delivery_rel", "pressure_rel", "output_rel"),
            ("PHASE2_AMENDMENT_2",), _gi_amendment_2_extras)

    def profile(self, point: str):
        point = require_point(point, family=self.family, call="profile")
        base = _bundle_profile(point)
        if self.pressure_configuration is not None:
            import runtime_pressure_snapshot as pressure
            base = pressure.apply_profile(base, self.pressure_configuration)
        if self.amendment_2_witness is None:
            return base
        import dataclasses
        from clinical_core import systemic_consciousness as sc
        return dataclasses.replace(base, **{GI_AMENDMENT_2_FIELD: sc.development_profile(self.amendment_2_witness)})

    def snapshot(self, point: str = COMMITTED) -> ShadowParameterSnapshot:
        point = require_point(point, family=self.family, call="snapshot")
        from clinical_core import calibration
        arrival = ("clinical_core.legacy_adapter: the arrival and the haemorrhage module are read from "
                   "the case",)
        if self.pressure_configuration is not None:
            import runtime_pressure_snapshot as pressure
            cfg = self.pressure_configuration
            run = arrival + (
                f"runtime_pressure_snapshot: {cfg.snapshot_id} (record {cfg.record_digest}, configuration {cfg.configuration_digest}): the profile's preload scale and arrival position, "
                "the haemorrhage's rate and every crystalloid's kernel, as ratified for development experiments; every other magnitude is the committed default profile's",
                "a development configuration: not a clinical calibration, not production, not resident-approved")
            if self.amendment_2_witness is not None:
                from clinical_core import systemic_consciousness as sc
                run = run + (f"clinical_core.systemic_consciousness.WITNESSES[{self.amendment_2_witness!r}]: {sc.STATUS}, a development witness, not a selection and not clinical truth",)
                return ShadowParameterSnapshot(f"gi_amendment_2_{self.amendment_2_witness.lower()}+{pressure.RUNTIME_SNAPSHOT_ID}", self.family, point, run)
            return ShadowParameterSnapshot(pressure.RUNTIME_SNAPSHOT_ID, self.family, point, run)
        if self.amendment_2_witness is not None:
            from clinical_core import systemic_consciousness as sc
            name = self.amendment_2_witness
            values = sc.WITNESSES[name].to_dict()
            return ShadowParameterSnapshot(
                f"gi_amendment_2_{name.lower()}", self.family, point,
                arrival + ("clinical_core.derived.DEFAULT_PROFILE: the committed default profile, plus ONE declared "
                           "field, amendment_2 (the committed profile leaves it OFF)",
                           f"clinical_core.systemic_consciousness.WITNESSES[{name!r}]: {sc.STATUS}, a development "
                           "witness, not a selection and not clinical truth") + tuple(
                    f"{group}: " + ", ".join(f"{field} = {values[field]} ({sc.IDENTIFIABILITY[field]})"
                                             for field in fields) + " [DEVELOPMENT_BEHAVIORAL_REGION]"
                    for group, fields in GI_AMENDMENT_2_PROVENANCE.items()) + (
                    GI_AMENDMENT_2_RECOVERY, "supported for GI only: no other family's adapter carries the amendment"))
        if point in (COMMITTED, "midpoint"):
            return ShadowParameterSnapshot(
                "gi_committed_default", self.family, point,
                arrival + ("clinical_core.derived.DEFAULT_PROFILE: the committed default profile, read "
                           "as a point (no band, no witness)",))
        edge = "lower" if point == "lower" else "upper"
        region = registry_region()
        return ShadowParameterSnapshot(
            f"gi_region_{edge}", self.family, point,
            arrival + (f"clinical_core.calibration.REGISTRY: the {edge} edge of the declared region of "
                       f"{len(region)} profile magnitudes, a named corner and not a distribution",
                       f"clinical_core.calibration.frozen_digest() = {calibration.frozen_digest()}",
                       "clinical_core.calibration.REGISTRY: 0 magnitudes are faculty-approved, so a "
                       "witness reads the region and does not select a value"))

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        point = require_point(point, family=self.family, call="anchors")
        from clinical_core import legacy_adapter
        if state is None:
            state = legacy_adapter.bank_case(case_id)
        return legacy_adapter.anchors_from_legacy(state)

    def writers(self, case_id: str, point: str, state: Mapping | None = None) -> tuple:
        point = require_point(point, family=self.family, call="writers")
        from clinical_core import legacy_adapter
        if state is None:
            state = legacy_adapter.bank_case(case_id)
        written = (legacy_adapter.haemorrhage_from_legacy(state),)
        if self.pressure_configuration is not None:
            import runtime_pressure_snapshot as pressure
            written = pressure.apply_writers(written, self.pressure_configuration)
        return written

    def interventions(self, mirrored: Sequence, state: Mapping | None = None) -> tuple:
        endoscopy = (state or {}).get("family_state", {}).get("endoscopy_at") if state else None
        built, gaps = gi_interventions(mirrored, None if endoscopy is None else int(endoscopy))
        if self.pressure_configuration is not None:
            import runtime_pressure_snapshot as pressure
            built = pressure.apply_interventions(built, self.pressure_configuration)
        return built, gaps


class AcsIschaemiaAdapter(RuntimeFamilyAdapter):
    """ACS: the pump and congestion writers of P2N-2, with its own committed spans."""

    family = "acs"
    version = "acs_ischaemia/P3-122"
    #: *[`TD-960`]* Si el punto de desarrollo **elige un valor** en cada llamada. Medido, no afirmado:
    #: `test_adapter_point_contract.py` lo vuelve a derivar llamando con los cuatro nombres declarados.
    reads_point = {"anchors": True, "writers": True, "profile": False}
    #: *[2026-12-29, punto 3 del mandato: los SEIS casos de la familia, no uno. El adaptador declaraba sólo
    #: `acs_70f_left_main` porque ``anchors`` devolvía una referencia fija de la Fase 2 cuya presión sistólica, 104,
    #: resulta ser **exactamente** la de ese paciente: por eso era el único que parecía funcionar. Medido, los seis
    #: arribos los ancla la regla certificada con los valores propios de cada paciente (sbp 100 · 146 · 132 · 128 ·
    #: 138 · 104), así que declararlos no fuerza nada ni inventa ningún valor.]*
    cases = ("acs_54m_inferior", "acs_66f_nonst", "acs_61m_posterior", "acs_52m_de_winter",
             "acs_48m_wellens", "acs_70f_left_main")
    #: P3-122 AUDITED AND REFUSED. The action semantics suffice (oxygen is mapped; reperfusion is mapped
    #: off the engine's own door-to-balloon clock), and since 2026-12-29 the ARRIVAL is the case's own, read by
    #: the certified rule instead of a fixed Phase-2 reference, so this family no longer models a reference
    #: patient in place of the one being treated. ``live`` stays False: granting runtime authority is a separate
    #: faculty decision that this mandate does not give. See ACS_LIVE_GAP.
    live = False
    maps = ("oxygen",)
    #: The order that asks for reperfusion: represented, but on the engine's clock, not the order's minute.
    REPERFUSION_ORDER = "reperfusion_referral"
    gaps_declared = {"fluid": "no certified ACS fluid mapping in the shadow adapter",
                     "aspirin": "antiplatelet has no ACS core target",
                     "p2y12": "antiplatelet has no ACS core target",
                     "anticoagulation": "anticoagulation has no ACS core target",
                     "nitroglycerin": "nitrate has no ACS core target",
                     "nitroglycerin_bolus": "nitrate has no ACS core target",
                     "opioid_analgesia": "opiate analgesia has no ACS core target"}

    def snapshot(self, point: str = COMMITTED) -> ShadowParameterSnapshot:
        point = require_point(point, family=self.family, call="snapshot")
        from clinical_core import acs_migration as am
        loss = am.LOSS_PER_MIN[_point_index(point, am.LOSS_PER_MIN)]
        share = am.CONGESTION_SHARES[_point_index(point, am.CONGESTION_SHARES)]
        return ShadowParameterSnapshot(
            f"acs_{point}", self.family, point,
            (f"clinical_core.acs_migration.LOSS_PER_MIN[{_point_index(point, am.LOSS_PER_MIN)}] = {loss}",
             f"clinical_core.acs_migration.CONGESTION_SHARES[{_point_index(point, am.CONGESTION_SHARES)}] "
             f"= {share}",
             f"clinical_core.acs_reference.anchors(point={arrival_point(point, family=self.family, call='anchors')!r})"))

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        """El arribo que **el caso declara**, por el punto de extensión del anclaje certificado.

        *[2026-12-29, TD-597, punto 2 del mandato: hasta hoy esto devolvía una referencia fija de la Fase 2 que no
        leía al paciente que se está atendiendo, y el adaptador declaraba un solo caso. La referencia lleva
        sbp = 104, que es exactamente la de `acs_70f_left_main`, de modo que la coincidencia tapaba el defecto.

        Ahora los seis anclan desde ``bank_arrival``, que vive en esta misma capa: ningún módulo raíz lee el
        paquete de sólo desarrollo, la guarda de aislamiento sigue intacta y no hay un segundo motor, porque la
        regla de desarrollo **llama** a la misma construcción. Un caso que no fuera anclable falla con el motivo
        escrito, en vez de devolver un arribo que no es el del paciente.]*
        """
        point = require_point(point, family=self.family, call="anchors")
        del state  # el arribo es lo que el caso declara, no lo que el motor lleva andado
        return bank_arrival("acs", case_id, arrival_point(point, family=self.family, call="anchors"))

    def profile(self, point: str):
        point = require_point(point, family=self.family, call="profile")
        from clinical_core import acs_reference
        return acs_reference.common_profile()

    def writers(self, case_id: str, point: str, state: Mapping | None = None) -> tuple:
        point = require_point(point, family=self.family, call="writers")
        from clinical_core import acs_migration as am
        return am.writers(loss=am.LOSS_PER_MIN[_point_index(point, am.LOSS_PER_MIN)],
                          share=am.CONGESTION_SHARES[_point_index(point, am.CONGESTION_SHARES)],
                          recovery=am.RECOVERY_SHARES[_point_index(point, am.RECOVERY_SHARES)])

    def interventions(self, mirrored: Sequence, state: Mapping | None = None) -> tuple:
        """Oxygen, plus the reperfusion the engine already timed. Everything else stays a declared gap.

        The minute the artery opens is NOT read from the order. The engine owns the door-to-balloon clock
        in `family_state` (`acs_reperfusion.py`), so this mirrors the engine's own bookkeeping, exactly as
        the GI adapter mirrors `endoscopy_at`, and the latency is the engine's, never one invented here.

        P3-122 corrected a false gap here. `reperfusion_referral` is NOT in `NOT_PHYSIOLOGICAL` (that set
        is reassessment, consult and diagnostic): the order HAS a physiological consequence, it simply
        arrives on the engine's clock rather than at the order's minute. Recording it as a gap would claim
        the cath lab reached nothing. So it is a gap only when the engine timed no reperfusion for it.
        """
        from clinical_core.interventions.oxygen import Oxygen
        from clinical_core.modules.acs_ischaemia import CoronaryReperfusion
        from clinical_core import legacy_adapter
        built, gaps = [], []
        opens_at = (state or {}).get("family_state", {}).get("reperfusion_at") if state else None
        for event in mirrored:
            if event.kind == "oxygen":
                built.append(Oxygen(event.order_id, event.minute, event.fio2_after))
            elif event.kind in legacy_adapter.NOT_PHYSIOLOGICAL:
                continue
            elif event.kind == self.REPERFUSION_ORDER:
                if opens_at is None:
                    gaps.append({"order_id": event.order_id, "kind": event.kind,
                                 "why": "the engine timed no reperfusion for this referral, so the core "
                                        "has no minute at which the artery opens"})
            else:
                gaps.append({"order_id": event.order_id, "kind": event.kind,
                             "why": self.gaps_declared.get(event.kind,
                                                           "no core intervention for this order type")})
        if opens_at is not None:
            built.append(CoronaryReperfusion("acs-pci", int(opens_at)))
        return tuple(built), gaps


#: P3-141, DEVELOPMENT TEST REGION for the oedema family's decongestion rate (lung water removed per simulated
#: minute once a decongestive treatment has begun). It is the family's OWN declared lung-water rate span
#: (``edema_migration.PROGRESSION``), whose midpoint is the only decongestion rate the repository states
#: (``edema_migration.DECONGESTION``, SYNTHETIC_ONLY). It is a software test region: not a dose, not a drug
#: effect size, not approved, and not clinical truth. The three witnesses exist only to test with, and
#: CENTER_REFERENCE is not a preferred value. See management_generalization_record.DECONGESTION_DECISION.
EDEMA_DECONGESTION_WITNESSES = {"LOW": 0.0025, "CENTER_REFERENCE": 0.005, "HIGH": 0.01}
EDEMA_DECONGESTION_REGION = (EDEMA_DECONGESTION_WITNESSES["LOW"], EDEMA_DECONGESTION_WITNESSES["HIGH"])


class PulmonaryEdemaAdapter(RuntimeFamilyAdapter):
    """Pulmonary oedema: the lung-water owner of P2P-1.

    The REGISTERED adapter (``ADAPTERS``) is built with no decongestion rate: nitrate and diuresis stay
    declared treatment gaps, exactly as before, because no rate is authored and the committed point invents
    none. ``development(witness)`` returns a separate, offline adapter built with one witness of the
    declared DEVELOPMENT TEST REGION; only that one maps the decongestive orders to the certified
    ``DecongestiveTreatment``. NIV stays a gap in both.
    """

    family = "pulmonary_edema"
    version = "pulmonary_edema/P3-141"
    #: *[`TD-960`]* Si el punto de desarrollo **elige un valor** en cada llamada. Medido, no afirmado:
    #: `test_adapter_point_contract.py` lo vuelve a derivar llamando con los cuatro nombres declarados.
    reads_point = {"anchors": True, "writers": True, "profile": False}
    cases = ("pulmonary_edema_58m",)
    live = False
    maps = ("oxygen",)
    #: The engine's action kinds that are a decongestive therapy.
    DECONGESTIVE_ORDERS = ("diuretic", "nitroglycerin", "nitroglycerin_bolus")
    #: The witness this adapter was built with (None: the registered adapter, no decongestion rate).
    decongestion_witness: str | None = None

    @classmethod
    def development(cls, witness: str) -> "PulmonaryEdemaAdapter":
        """An offline adapter carrying one witness of the decongestion DEVELOPMENT TEST REGION."""
        if witness not in EDEMA_DECONGESTION_WITNESSES:
            raise ValueError(f"unknown decongestion witness {witness!r}: {sorted(EDEMA_DECONGESTION_WITNESSES)}")
        adapter = cls()
        adapter.decongestion_witness = witness
        adapter.maps = ("oxygen",) + cls.DECONGESTIVE_ORDERS
        adapter.live = False
        return adapter

    @property
    def decongestion_per_min(self) -> float:
        return 0.0 if self.decongestion_witness is None else EDEMA_DECONGESTION_WITNESSES[self.decongestion_witness]
    #: Re-keyed in P3-108 to the engine's own action kinds: a gap declared under a key no event carries
    #: can never fire, so its declared reason never reached the record (the generic default did).
    gaps_declared = {"diuretic": "the decongestive writer is a construction parameter of EdemaCongestion, "
                                 "not a mapped runtime action",
                     "nitroglycerin": "the decongestive writer is a construction parameter of "
                                      "EdemaCongestion, not a mapped runtime action",
                     "nitroglycerin_bolus": "the decongestive writer is a construction parameter of "
                                            "EdemaCongestion, not a mapped runtime action",
                     "niv": NIV_GAP, "bag_mask": NIV_GAP, "intubation": NIV_GAP}

    def snapshot(self, point: str = COMMITTED) -> ShadowParameterSnapshot:
        point = require_point(point, family=self.family, call="snapshot")
        from clinical_core import edema_migration as em
        index = _point_index(point, em.PROGRESSION)
        provenance = (f"clinical_core.edema_migration.PROGRESSION[{index}] = {em.PROGRESSION[index]}",
                      f"clinical_core.edema_reference.anchors(point={arrival_point(point, family=self.family, call='anchors')!r})")
        if self.decongestion_witness is None:
            return ShadowParameterSnapshot(f"edema_{point}", self.family,
                                           point, provenance)
        return ShadowParameterSnapshot(
            f"edema_{point}_decongestion_{self.decongestion_witness.lower()}", self.family,
            point,
            provenance + (f"runtime_shadow_families.EDEMA_DECONGESTION_WITNESSES[{self.decongestion_witness!r}] = "
                          f"{self.decongestion_per_min} per minute: DEVELOPMENT_TEST_REGION "
                          f"{EDEMA_DECONGESTION_REGION}, a test witness, not a selection and not approved",))

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        point = require_point(point, family=self.family, call="anchors")
        from clinical_core import edema_reference
        return edema_reference.anchors(arrival_point(point, family=self.family, call="anchors"))

    def profile(self, point: str):
        point = require_point(point, family=self.family, call="profile")
        from clinical_core import edema_migration
        return edema_migration.profile()

    def writers(self, case_id: str, point: str, state: Mapping | None = None) -> tuple:
        point = require_point(point, family=self.family, call="writers")
        from clinical_core import edema_migration as em
        return (em.writer(em.PROGRESSION[_point_index(point, em.PROGRESSION)], self.decongestion_per_min),)

    def interventions(self, mirrored: Sequence, state: Mapping | None = None) -> tuple:
        """Oxygen always; the decongestive treatment only on a development adapter.

        ``DecongestiveTreatment`` is P2P-1's certified contributor: it publishes the moment the therapy begins
        and writes NOTHING. The family writer hears it, stops progressing and removes lung water at its rate,
        never below the arrival congestion; gas exchange, SpO2 and the rest follow in the common core. So
        there is no write to SpO2 here, and oxygen never touches L. One therapy begins once: a second
        decongestive order is the same treatment already running, recorded as such and not built twice.
        """
        from clinical_core.interventions.oxygen import Oxygen
        from clinical_core.modules.pulmonary_edema import DecongestiveTreatment
        built, gaps, begun = [], [], None
        for event in sorted(mirrored, key=lambda item: (item.minute, item.order_id)):
            if event.kind == "oxygen":
                built.append(Oxygen(event.order_id, event.minute, event.fio2_after))
            elif event.kind in self.DECONGESTIVE_ORDERS and self.decongestion_witness is not None:
                if begun is None:
                    begun = event
                    # P3-152: an order the engine executed at minute m is first present in the state of
                    # minute m + 1 -- the layer's one timing rule, the same as oxygen above and as the live
                    # opioid path. The treatment acts in the minute it begins, so it begins one minute after
                    # the order. (Until P3-152 this adapter dated it at the order's own minute, one minute
                    # earlier than every other mapped order; the magnitude region is untouched.)
                    built.append(DecongestiveTreatment(event.order_id, int(event.minute) + 1))
                else:
                    gaps.append({"kind": event.kind, "order_id": event.order_id,
                                 "why": f"decongestion already begun by {begun.order_id} at minute "
                                        f"{begun.minute}: the family writer has one rate, so a second "
                                        "decongestive order adds nothing in this model"})
            else:
                gaps.append({"kind": event.kind, "order_id": event.order_id,
                             "why": self.gaps_declared.get(event.kind,
                                                           "no core intervention for this order type")})
        return tuple(built), gaps


class PulmonaryEmbolismAdapter(RuntimeFamilyAdapter):
    """PE: obstruction on P, direct G and the zero-lung-water owner of P2Q-2. No treatment is modelled."""

    family = "pulmonary_embolism"
    version = "pulmonary_embolism/P3-141"
    #: *[`TD-960`]* Si el punto de desarrollo **elige un valor** en cada llamada. Medido, no afirmado:
    #: `test_adapter_point_contract.py` lo vuelve a derivar llamando con los cuatro nombres declarados.
    reads_point = {"anchors": True, "writers": True, "profile": False}
    cases = ("pulmonary_embolism_61m", "pulmonary_embolism_33f")
    live = False
    maps = ("oxygen",)
    gaps_declared = {"anticoagulation": "anticoagulation is not modelled (P2Q-2 declares it): the PE "
                                        "writer takes no treatment parameter",
                     "thrombolysis": "thrombolysis is not modelled (P2Q-2 declares it): the PE writer "
                                     "takes no treatment parameter",
                     "fluid": "no certified PE fluid mapping in the shadow adapter"}

    def snapshot(self, point: str = COMMITTED) -> ShadowParameterSnapshot:
        point = require_point(point, family=self.family, call="snapshot")
        from clinical_core import embolism_migration as pm
        span = tuple(pm.LOSS_PER_MIN)
        index = _point_index(point, span)
        return ShadowParameterSnapshot(
            f"pe_{point}", self.family, point,
            (f"clinical_core.embolism_migration.LOSS_PER_MIN[{index}] = {span[index]}",
             f"clinical_core.embolism_reference.anchors(point={arrival_point(point, family=self.family, call='anchors')!r})"))

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        point = require_point(point, family=self.family, call="anchors")
        from clinical_core import embolism_reference
        return embolism_reference.anchors(case_id, arrival_point(point, family=self.family, call="anchors"))

    def profile(self, point: str):
        point = require_point(point, family=self.family, call="profile")
        from clinical_core import embolism_migration
        return embolism_migration.profile()

    def writers(self, case_id: str, point: str, state: Mapping | None = None) -> tuple:
        point = require_point(point, family=self.family, call="writers")
        from clinical_core import embolism_migration as pm
        span = tuple(pm.LOSS_PER_MIN)
        return pm.writers(loss=span[_point_index(point, span)], name=case_id)


class AsthmaAdapter(RuntimeFamilyAdapter):
    """Asthma: the airway-obstruction writer of P2S-3. The bronchodilator is declared deferred upstream."""

    family = "asthma"
    version = "asthma/P3-141"
    #: *[`TD-960`]* Si el punto de desarrollo **elige un valor** en cada llamada. Medido, no afirmado:
    #: `test_adapter_point_contract.py` lo vuelve a derivar llamando con los cuatro nombres declarados.
    reads_point = {"anchors": True, "writers": True, "profile": False}
    cases = ("asthma_49m", "asthma_24f")
    live = False
    maps = ("oxygen",)
    gaps_declared = {"bronchodilator": "BRONCHODILATOR_WRITER_DEFERRED "
                                       "(clinical_core.modules.asthma declares it)",
                     "continuous_bronchodilator": "BRONCHODILATOR_WRITER_DEFERRED "
                                                  "(clinical_core.modules.asthma declares it)",
                     "steroid": "STEROID_ACUTE_PHYSIOLOGY_DEFERRED "
                                "(clinical_core.modules.asthma declares it)",
                     "niv": NIV_GAP, "bag_mask": NIV_GAP, "intubation": NIV_GAP}

    @staticmethod
    def _span():
        """P2S-3's tuple starts with 0.0, the 'no worsening' sentinel, not the span's lower edge."""
        from clinical_core import asthma_migration as sm
        return tuple(sm.WORSENING_PER_MIN[1:])

    def snapshot(self, point: str = COMMITTED) -> ShadowParameterSnapshot:
        point = require_point(point, family=self.family, call="snapshot")
        span = self._span()
        index = _point_index(point, span)
        return ShadowParameterSnapshot(
            f"asthma_{point}", self.family, point,
            (f"clinical_core.asthma_migration.WORSENING_PER_MIN[{index + 1}] = {span[index]} "
             "(index 0 of that tuple is the 'no worsening' sentinel, not a witness)",
             f"clinical_core.asthma_reference.anchors(point={arrival_point(point, family=self.family, call='anchors')!r})"))

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        point = require_point(point, family=self.family, call="anchors")
        from clinical_core import asthma_reference
        return asthma_reference.anchors(case_id, arrival_point(point, family=self.family, call="anchors"))

    def profile(self, point: str):
        point = require_point(point, family=self.family, call="profile")
        from clinical_core import asthma_migration
        return asthma_migration.profile()

    def writers(self, case_id: str, point: str, state: Mapping | None = None) -> tuple:
        point = require_point(point, family=self.family, call="writers")
        from clinical_core.modules.asthma import AirwayObstruction
        span = self._span()
        return (AirwayObstruction("p3-asthma-obstruction", span[_point_index(point, span)]),)


#: P3-140, the hypoventilation -> oxygenation transmission of PHASE2_AMENDMENT_1, as the faculty approved it
#: for DEVELOPMENT on 2026-11-10 (FD-P3-129). Two regions, and they are not the same statement:
#:
#: - the MATHEMATICAL region is closed, [0, 0.060621]: every fraction the development target admits, with the
#:   respiratory quotient DECLARED at 0.8 for this analysis (only fraction / quotient is identified);
#: - the ACTIVE CAUSAL region is open below, (0, 0.060621]: a fraction of 0 is the negative control. It
#:   belongs to the representable region and it expresses nothing downstream of PaCO2, so it cannot show
#:   the chain ventilation -> PaCO2 -> oxygenation and is never an ensemble witness.
#:
#: The three witnesses exist ONLY to run a development ensemble and to test with. CENTER_REFERENCE is not a
#: preferred value, no committed profile adopts any of them, and nothing here is clinical truth.
TRANSMISSION_FIELD = "hypoventilation_oxygenation_transmission_fraction"
TRANSMISSION_DECLARED_R = 0.8
TRANSMISSION_MATHEMATICAL_REGION = (0.0, 0.060621)
TRANSMISSION_ACTIVE_REGION = {"above": 0.0, "up_to": 0.060621, "zero_is": "NEGATIVE_CONTROL_NOT_A_WITNESS"}
TRANSMISSION_WITNESSES = {"LOW": 0.015, "CENTER_REFERENCE": 0.03, "HIGH": 0.06}
#: Faculty decision FD-151 (2026-11-10): the region is CONDITIONAL. Its upper edge was measured with the opioid
#: depression deepening at ONE committed synthetic rate and it is valid only there: a faster deepening admits
#: a smaller fraction (``shadow_resolution_record``). It is not robust to uncertainty in that rate, no
#: interval of the rate is declared, and the two exploratory rates of the migration probes are not evidence.
TRANSMISSION_CLASSIFICATION = "CONDITIONAL_DEVELOPMENT_REGION"
TRANSMISSION_CONDITION = {
    "parameter": "deepening_per_min",
    "source": "clinical_core.opioid_migration.DEEPENING_PER_MIN",
    "status": "SYNTHETIC_REFERENCE",
    "reading": "the region holds only at this committed synthetic rate; it is not robust to its uncertainty",
}


def transmission_condition() -> dict:
    """The condition the transmission region holds under, with the committed rate read where it lives."""
    from clinical_core import opioid_migration
    return dict(TRANSMISSION_CONDITION, value=opioid_migration.DEEPENING_PER_MIN)


class ArrivalIdentityError(ValueError):
    """The live arrival is not the authored case the certified reference mapping was built for."""


class OpioidAdapter(RuntimeFamilyAdapter):
    """Opioid: central depression and its reversal (P2U-1), each a committed point, not a span.

    Since P3-141 (second live-shadow family, FD-P3-131) this adapter may run inside a live encounter, with
    no authority. Three things make that honest, and each is checked rather than assumed:

    - the ARRIVAL. The engine authors two opioid variants and this adapter certifies exactly those two. Its
      anchors are P2U-1's certified reference mapping of the AUTHORED case, so a live run is only this
      patient's if the live arrival IS that authored case: ``arrival_identity`` compares every authored
      input the mapping reads with the live state, and a single difference refuses the run, visibly. No
      value is derived from the live state by a new rule;
    - the TIME. An order the engine executed at minute m is first present in the state of minute m + 1
      (the state of minute m existed, and was shown, before the order). Oxygen already behaved so; the
      reversal is now mapped the same way, which is also what keeps a late order from rewriting minutes the
      shadow had already recorded;
    - the PARAMETER. The registered adapter keeps the committed profile, where the transmission link is
      not declared. The development witnesses of the transmission region run beside it as an ENSEMBLE
      (``region_witnesses``), each kept apart, none selected.
    """

    family = "opioid"
    version = "opioid/P3-141L"
    #: *[`TD-960`]* Si el punto de desarrollo **elige un valor** en cada llamada. Medido, no afirmado:
    #: `test_adapter_point_contract.py` lo vuelve a derivar llamando con los cuatro nombres declarados.
    reads_point = {"anchors": True, "writers": False, "profile": False}
    cases = ("opioid_35m", "opioid_67f")
    live = True
    maps = ("oxygen", "naloxone")
    gaps_declared = {"bag_mask": "bag-mask has no core target (P2K-3 recruitment is off)",
                     "niv": "NIV has no core target (P2K-3 recruitment is off)",
                     "intubation": "intubation has no core target (P2K-3 recruitment is off)",
                     "opioid_analgesia": "more opioid has no runtime-mapped deepening writer",
                     "naloxone_infusion": "a naloxone infusion has no core contributor: the certified reversal "
                                          "is one signal with one committed rate"}
    #: What a mapped action carries that the core contributor does not read. Declared, never silent.
    NOT_READ = {"naloxone": ("dose_mg", "route")}
    #: The witness this adapter was built with (None: the registered adapter, the committed profile).
    transmission_witness: str | None = None

    @classmethod
    def witness(cls, name: str) -> "OpioidAdapter":
        """A development adapter carrying ONE witness of the transmission region. Never registered."""
        if name not in TRANSMISSION_WITNESSES:
            raise ValueError(f"unknown transmission witness {name!r}: {sorted(TRANSMISSION_WITNESSES)}")
        adapter = cls()
        adapter.transmission_witness = name
        return adapter

    def region_witnesses(self) -> dict:
        """The live ensemble of the registered adapter: every witness, in declared order. A witness adapter
        declares none of its own, so an ensemble never nests."""
        if self.transmission_witness is not None:
            return {}
        return {name: type(self).witness(name) for name in TRANSMISSION_WITNESSES}

    def region_declaration(self) -> RegionDeclaration:
        """The transmission region, exactly as the ensemble and the trace store always said it (P3-174 only moved it)."""
        return RegionDeclaration(
            TRANSMISSION_FIELD, TRANSMISSION_CLASSIFICATION, dict(TRANSMISSION_WITNESSES),
            {"conditional_on": transmission_condition(),
             "mathematical_region": list(TRANSMISSION_MATHEMATICAL_REGION),
             "active_causal_region": dict(TRANSMISSION_ACTIVE_REGION),
             "declared_respiratory_quotient": TRANSMISSION_DECLARED_R},
            ENSEMBLE_VIEW, None,
            lambda profile: {"declared_respiratory_quotient": None if profile is None else profile.respiratory_quotient})

    def snapshot(self, point: str = COMMITTED) -> ShadowParameterSnapshot:
        point = require_point(point, family=self.family, call="snapshot")
        from clinical_core import opioid_migration as om
        provenance = (f"clinical_core.opioid_migration.DEEPENING_PER_MIN = {om.DEEPENING_PER_MIN} "
                      "(a committed point, no span is declared)",
                      f"clinical_core.opioid_reference.anchors(point='midpoint')")
        if self.transmission_witness is None:
            return ShadowParameterSnapshot(f"opioid_{point}", self.family, COMMITTED, provenance)
        name = self.transmission_witness
        return ShadowParameterSnapshot(
            f"opioid_{point}_transmission_{name.lower()}", self.family, COMMITTED,
            provenance + (
                f"runtime_shadow_families.TRANSMISSION_WITNESSES[{name!r}] = {TRANSMISSION_WITNESSES[name]}: "
                f"{TRANSMISSION_CLASSIFICATION}, active region ({TRANSMISSION_ACTIVE_REGION['above']}, "
                f"{TRANSMISSION_ACTIVE_REGION['up_to']}], valid only at the committed synthetic deepening rate "
                f"({TRANSMISSION_CONDITION['source']}), a development witness, not a selection and not "
                "clinical truth",
                f"respiratory_quotient = {TRANSMISSION_DECLARED_R}, DECLARED for this development analysis "
                "(only fraction / quotient is identified)",
                f"clinical_core.opioid_migration.NALOXONE['recovery_per_min'] = "
                f"{om.NALOXONE['recovery_per_min']} (SYNTHETIC_ONLY: the order's dose and route are not read)"))

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        """P2U-1's certified reference arrival; with a live arrival, only after its identity is checked."""
        point = require_point(point, family=self.family, call="anchors")
        from clinical_core import opioid_reference
        anchors = opioid_reference.anchors(case_id, arrival_point(point, family=self.family, call="anchors"))
        if state is not None:
            try:
                differences = self.arrival_identity(anchors, state)
            except Exception as error:
                # A state the check cannot even read is not the authored arrival either: refused, by name.
                raise ArrivalIdentityError("the live arrival could not be compared with the authored case: "
                                           f"{type(error).__name__}: {str(error)[:160]}") from error
            if differences:
                raise ArrivalIdentityError(
                    "the live arrival is not the authored case the certified opioid mapping reads: "
                    + "; ".join(f"{name} live {live!r} / certified {certified!r}"
                                for name, live, certified in differences[:8])
                    + (f"; and {len(differences) - 8} more" if len(differences) > 8 else ""))
        return anchors

    #: The authored items ``opioid_reference.anchors`` reads from the case, by their name in its truth table.
    AUTHORED_ITEMS = ("sbp", "dbp", "hr", "rhythm", "spo2", "respiratory_rate", "crt_s", "mental_status",
                      "glucose_mg_dl", "lactate_mmol_l", "hb_g_dl", "potassium_mmol_l", "abg_paco2", "abg_hco3",
                      "abg_fio2_percent")
    #: The same arrival as the monitor shows it: authored item -> key of the live ``observable``.
    SHOWN_ITEMS = {"sbp": "sbp", "dbp": "dbp", "hr": "hr", "rhythm": "rhythm", "spo2": "spo2",
                   "respiratory_rate": "respiratory_rate", "crt_s": "crt", "mental_status": "mental_status",
                   "glucose_mg_dl": "glucose_mg_dl"}

    @staticmethod
    def arrival_identity(anchors, state: Mapping) -> list:
        """Whether the live state IS the untouched authored arrival the certified mapping reads:
        [(name, live, certified)] for every difference, empty when it is.

        Classified by the faculty (2026-11-10) as a LIVE_SHADOW_ELIGIBILITY_GUARD, not as new clinical
        mapping semantics: it transforms and infers nothing, and only permits the existing certified P2U-1
        mapping while the runtime state still is the authored arrival. Two layers:

        - the SHARED rule, the same for every live family (``runtime_shadow.arrival_eligibility``, P3-147):
          the clock at 0, the engine's state a fresh arrival's field by field, the monitor showing the
          authored arrival, nothing administered, nothing on the diagnostic record;
        - this family's OWN requirement: its mapping reads the BANK case, so every authored value it reads
          must be the same in the live state's own case, and what it takes from the engine's state must
          equal the anchors.

        A comparison and nothing else. Everything is read on copies, through the engine's own initializer.
        """
        from clinical_core import legacy_adapter, opioid_reference
        import family_engine
        differences = []

        def compare(name, live, certified):
            try:
                same = live is not None and (live == certified if isinstance(certified, (str, bool, list, dict))
                                             or certified is None else float(live) == float(certified))
            except (TypeError, ValueError):
                same = False
            if not same and not (live is None and certified is None):
                differences.append((name, live, certified))

        source = legacy_adapter._initialized(state)
        case_id = str(legacy_adapter.engine_case_id(source))
        compare("case_id", case_id, str(anchors.case_id))
        if case_id != str(anchors.case_id):
            return differences
        # the shared rule first: one implementation, the one the session itself applies to every family
        differences.extend(rs.arrival_eligibility(state)["differences"])
        # the case: the live state's own copy of it against the bank case the certified mapping read
        live_case, certified = family_engine._case(source), opioid_reference.truth(case_id)
        for item in OpioidAdapter.AUTHORED_ITEMS:
            value = live_case
            try:
                for key in opioid_reference.TRUTH_PATHS[item]:
                    value = value[key]
            except (KeyError, TypeError):
                value = None
            compare(f"case.{item}", value, certified[item])
        # and what the mapping takes from the engine's state, against the anchors themselves
        live_state = source.get("family_state") or {}
        compare("lactate", live_state.get("lactate"), anchors.lactate)
        compare("hb", live_state.get("hemoglobin"), anchors.hb)
        compare("fio2", live_state.get("oxygen_fio2"), anchors.fio2)
        return differences

    def profile(self, point: str):
        """The committed opioid profile; on a witness adapter, that profile with the link declared and ONE
        fraction. Nothing else differs between two witnesses, and the committed profile is never changed."""
        point = require_point(point, family=self.family, call="profile")
        from clinical_core import opioid_migration
        committed = opioid_migration.profile()
        if self.transmission_witness is None:
            return committed
        import dataclasses
        return dataclasses.replace(committed, respiratory_quotient=TRANSMISSION_DECLARED_R,
                                   **{TRANSMISSION_FIELD: TRANSMISSION_WITNESSES[self.transmission_witness]})

    def writers(self, case_id: str, point: str, state: Mapping | None = None) -> tuple:
        point = require_point(point, family=self.family, call="writers")
        from clinical_core import opioid_migration as om
        return (om.depression(),)

    def interventions(self, mirrored: Sequence, state: Mapping | None = None) -> tuple:
        """Oxygen and naloxone. Naloxone is already a certified core contributor (P2U-1).

        Naloxone restores the CENTRAL AVAILABILITY and nothing else: it never writes RR, PaCO2, SpO2 or
        mental status, which reach the reading only as downstream consequences. Its rate is the committed
        one of `opioid_migration.NALOXONE`, declared SYNTHETIC_ONLY there; this mapping does not choose it.
        Oxygen acts only through the oxygenation path, so it CANNOT correct central hypoventilation -- the
        educational distinction this family exists to teach.

        P3-141, the time of the reversal. ``event.minute`` is the engine's minute when it executed the
        order, and the state of that minute already existed. The certified contributor acts IN its start
        minute, so it starts at ``event.minute + 1``: the first state that can carry the effect, exactly
        where oxygen's lands. Mapped at ``event.minute`` it changed a minute the shadow had already
        recorded, and a late order made the live run and its own replay disagree.

        One reversal begins once. The certified contributor is one signal with one committed rate, so a
        repeat dose is the same reversal already running: it is declared as such and never built twice
        (two would share a source and the core refuses the run). The order's dose and route are not read.
        """
        from clinical_core.interventions.oxygen import Oxygen
        from clinical_core import opioid_migration as om
        from clinical_core import legacy_adapter
        built, gaps, begun = [], [], None
        # A stable sort by minute: the first reversal is the EARLIEST one, and the order inside a turn is kept.
        for event in sorted(mirrored, key=lambda item: item.minute):
            if event.kind == "oxygen":
                built.append(Oxygen(event.order_id, event.minute, event.fio2_after))
            elif event.kind == "naloxone":
                if begun is None:
                    begun = event
                    built.append(om.naloxone(start=int(event.minute) + 1))
                else:
                    gaps.append({"order_id": event.order_id, "kind": event.kind,
                                 "why": f"the reversal already began with {begun.order_id} at minute "
                                        f"{begun.minute}: the certified contributor has one committed rate, "
                                        "so a repeat dose adds nothing in this model"})
            elif event.kind in legacy_adapter.NOT_PHYSIOLOGICAL:
                continue
            else:
                gaps.append({"order_id": event.order_id, "kind": event.kind,
                             "why": self.gaps_declared.get(event.kind,
                                                           "no core intervention for this order type")})
        return tuple(built), gaps


#: The three adapters that live in ``phase5_families`` and are registered here by the mandate of 2026-12-28
#: (`TD-549`), execution authority OFF: each declares ``live = False`` and registering changes none of that.
#: They are loaded on first access and not at import, because each of those modules imports THIS one: a
#: module-level import here would be a cycle. Same resolution as ``runtime_shadow.versions``.
_PHASE5_ADAPTERS = (("phase5_families.distributive", "DistributiveAdapter"),
                    ("phase5_families.hypoglycaemia", "HypoglycaemiaAdapter"),
                    ("phase5_families.febrile_infection", "FebrileInfectionAdapter"),
                    # 2026-12-28 (mandato, punto 1): la bradicardia. `TD-552` habia medido que el potasio no movia
                    # nada; la causa era que `Channel.K` del nucleo no tenia escritor, y este adaptador es el primero
                    # del proyecto que lo escribe. Registrar no cambia nada de lo de arriba: `live = False`.
                    ("phase5_families.bradycardia", "BradycardiaAdapter"),
                    # 2026-12-31 (`TD-1100`): el trauma con shock. Medido, era una de las DOS familias del banco sin
                    # adaptador (`renal_colic` es la otra, y la compuerta de la secuencia unica la rechaza con 1 curso
                    # distinguible frente a los 3 de esta). Es el PRIMER deficit de volumen explicito del proyecto:
                    # declara `reference_preload_fraction`, de modo que `derived.arrival_volume_deficit` deja de
                    # devolver `None`. Registrar no cambia nada de lo de arriba: `live = False`.
                    ("phase5_families.trauma_haemorrhage", "TraumaAdapter"))


class _AdapterRegistry(_ABCMapping):
    """The eleven registered adapters, by engine family: the six built here plus the five of ``phase5_families``.

    A mapping and not a dict so the three can be resolved at first access instead of at import. It
    materialises atomically: a partial import raises and nothing is cached, so a later access tries again
    rather than serving an incomplete registry. Registration is **not** authority: live enablement is still
    the adapter's own ``live`` flag plus ``runtime_shadow``'s, and ``COMMON_CORE_RUNTIME_AUTHORITY`` stays
    ``False``.
    """

    def __init__(self, built):
        self._built = {adapter.family: adapter for adapter in built}
        self._all = None

    def _resolve(self):
        if self._all is None:
            import importlib
            made = dict(self._built)
            for module_name, class_name in _PHASE5_ADAPTERS:
                adapter = getattr(importlib.import_module(module_name), class_name)()
                if adapter.family in made:
                    raise RuntimeError(f"two adapters claim family {adapter.family!r}")
                made[adapter.family] = adapter
            self._all = made           # cached only once every one of them resolved
        return self._all

    def __getitem__(self, key):
        return self._resolve()[key]

    def __iter__(self):
        return iter(self._resolve())

    def __len__(self):
        return len(self._resolve())


#: The adapters whose physiology is INSIDE the certified core: every contributor type they build is in the
#: core's own registry (``integration.from_spec``), so a run of theirs replays from its spec. Everything that
#: enumerates families to run, replay or digest them reads this one.
ADAPTERS = {adapter.family: adapter for adapter in (
    GiHaemorrhageAdapter(), AcsIschaemiaAdapter(), PulmonaryEdemaAdapter(),
    PulmonaryEmbolismAdapter(), AsthmaAdapter(), OpioidAdapter())}

#: Every adapter the project has, registered: the six above plus the five of ``phase5_families`` (`TD-549`,
#: bradycardia on 2026-12-28 and trauma on 2026-12-31),
#: execution authority OFF. They are NOT in ``ADAPTERS`` for a measured reason, not a bureaucratic one: their
#: contributors are registered in the Phase-5 layer and not in the core's, so ``integration.from_spec`` cannot
#: rebuild them (`ProvenanceError: no contributor type 'p5_anaphylactic_reaction'`) and their witnesses cite
#: magnitudes that live outside the core's digest. Registering is not certifying, and ``adapter_for`` answers
#: from here so that "does this family have an adapter?" has one answer.
#: Built from the SAME objects as ``ADAPTERS``, never copies: ``adapter_for(f) is ADAPTERS[f]`` for the six, and
#: the tone-support plumbing and the live opioid shadow compare adapters by identity.
REGISTERED_ADAPTERS = _AdapterRegistry(tuple(ADAPTERS.values()))

#: The six families this module itself builds: the ones the published mechanism matrix covers and whose
#: witnesses cite a committed Phase-2 span. Registration (`TD-549`) did NOT add anyone here.
CERTIFIED_FAMILIES = ("acs", "asthma", "gi_bleed", "opioid", "pulmonary_edema", "pulmonary_embolism")

#: The four registered by the mandate of 2026-12-28, execution authority OFF: in ``REGISTERED_ADAPTERS`` and
#: found by ``adapter_for``, and deliberately NOT in ``ADAPTERS``. None of the four meets the
#: committed-span citation rule and none replays from its spec through the core, because their physiology
#: lives in the Phase-5 layer: measured in ``test_family_registration.py``, open to a faculty decision.
#: ``bradycardia`` joined on 2026-12-28 (mandate, point 1): it is the project's FIRST writer of the core's
#: potassium channel, which the core itself annotates as "guard only; no module writes K yet".
PHASE5_REGISTERED_FAMILIES = ("anaphylaxis", "bradycardia", "hypoglycemia", "pneumonia", "trauma")


def adapter_for(family: str) -> RuntimeFamilyAdapter | None:
    """Any registered adapter, the three of ``phase5_families`` included (`TD-549`). ``.live`` still decides
    whether it may run, and the three are off."""
    return REGISTERED_ADAPTERS.get(str(family or ""))


def gi_interventions(mirrored: Sequence, endoscopy_at: int | None) -> tuple:
    """The GI intervention mapping, shared by the P3-1 session and the P3-4 adapter (one implementation)."""
    from clinical_core import legacy_adapter
    from clinical_core.interventions.modifiers import ProtonPumpInhibitor
    from clinical_core.interventions.oxygen import Oxygen
    from clinical_core.logistics import EndoscopicHemostasis
    import family_engine
    built, deliveries, stops, gaps = [], [], [], []
    for event in mirrored:
        kind = event.kind
        if kind in ("fluid", "blood"):
            operation = event.action.get("operation")
            if kind == "fluid" and operation == "stop":
                stops.append(((event.minute, 0), event.order_id))
                continue
            if operation is not None:
                gaps.append({"order_id": event.order_id, "kind": kind,
                             "why": f"{kind} operation {operation!r} has no core equivalent"})
                continue
            begins = event.receipt.get("delivery_starts_at_min")
            deliveries.append(legacy_adapter.Delivery(
                (event.minute, 0), kind, event.order_id, event.minute, event.action,
                event.minute if begins is None else float(begins)))
        elif kind == "oxygen":
            built.append(Oxygen(event.order_id, event.minute, event.fio2_after))
        elif kind == "ppi":
            built.append(ProtonPumpInhibitor(event.order_id, event.minute))
        elif kind in legacy_adapter.NOT_PHYSIOLOGICAL:
            continue
        else:
            gaps.append({"order_id": event.order_id, "kind": kind,
                         "why": "no core intervention for this order type yet"})
    if endoscopy_at is not None:
        built.append(EndoscopicHemostasis("gastroenterology_endoscopy", int(endoscopy_at)))
    built.extend(legacy_adapter.delivery_contributors(deliveries, stops, family_engine.GI_BLEED))
    return tuple(built), gaps


# -- the generic runner --------------------------------------------------------------------------------------

def _runs_its_own_parameters(adapter: RuntimeFamilyAdapter) -> bool:
    """A development adapter whose magnitudes are not its family's committed ones: the ratified GI pressure configuration
    (P3-380) or a declared witness of the common vasoconstrictor support (P3-396). Its run names its own snapshot."""
    return ((isinstance(adapter, GiHaemorrhageAdapter) and adapter.pressure_configuration is not None)
            or adapter.tone_support_witness is not None)


@dataclass
class ShadowPhysiologyRunner:
    """One shadow run of one encounter: open it, mirror what the engine executed, advance, read the result.

    It owns no runtime state. ``advance`` recomputes the trajectory from arrival with the contributors
    mirrored so far, which is what makes the live run and the offline replay the same function of the same
    immutable input.
    """

    adapter: RuntimeFamilyAdapter
    case_id: str
    point: str = COMMITTED
    scenario_id: str | None = None
    anchors: Any = None
    profile: Any = None
    family_writers: tuple = ()
    snapshot_: Any = None
    mirrored: list = field(default_factory=list)
    seen: set = field(default_factory=set)
    results: list = field(default_factory=list)
    divergences: list = field(default_factory=list)
    #: The minutes a legacy truth was supplied for, so a reader can tell "equal" from "not compared".
    compared: list = field(default_factory=list)
    failures: list = field(default_factory=list)
    gaps: list = field(default_factory=list)
    endoscopy_at: int | None = None
    minutes_done: int = 0
    #: The last runtime mapping state this run was advanced with. The replay artifact must be built from
    #: the SAME state, or a contributor the live run had (GI haemostasis, read from ``family_state``) would
    #: be missing from the artifact and the replay would diverge from the live run. The full acceptance
    #: battery found exactly that: two turns never ordered endoscopy, so P3-1's evidence could not see it.
    mapping_state: Mapping | None = None

    @classmethod
    def open(cls, family: str, case_id: str, *, point: str = COMMITTED, state: Mapping | None = None,
             scenario_id: str | None = None, adapter: RuntimeFamilyAdapter | None = None):
        """Build a runner, or None when no adapter certifies this family and case.

        ``adapter`` is given only for a region witness (P3-140): a development adapter of the SAME family,
        which the registry never holds. Anything else is refused, so a caller cannot run one family's
        arrival through another family's mapping.
        """
        if adapter is None:
            adapter = adapter_for(family)
        elif adapter.family != str(family or ""):
            return None
        if adapter is None or adapter.supports(case_id) is not None:
            return None
        runner = cls(adapter, case_id, point, scenario_id)
        try:
            runner.snapshot_ = adapter.snapshot(point)
            runner.anchors = adapter.anchors(case_id, point, deepcopy(dict(state)) if state else None)
            runner.profile = adapter.profile(point)
            runner.family_writers = tuple(adapter.writers(case_id, point,
                                                          deepcopy(dict(state)) if state else None))
        except Exception as error:
            runner.failures.append(rs._failure(0, "open", error, MAPPING_GAP))
            runner.anchors = None
        return runner

    def mirror(self, events: Sequence) -> None:
        """Add the actions the engine already executed. The same order id is never mirrored twice."""
        for event in events:
            if event.order_id in self.seen:
                continue
            self.seen.add(event.order_id)
            self.mirrored.append(event)

    def contributors(self, state: Mapping | None = None) -> tuple:
        if state is not None:
            self.mapping_state = deepcopy(dict(state))
        built, gaps = self.adapter.interventions(self.mirrored, self.mapping_state)
        for gap in gaps:
            if gap not in self.gaps:
                self.gaps.append(gap)
        return tuple(self.family_writers) + tuple(built)

    def advance(self, minute: int, *, state: Mapping | None = None, legacy: Mapping | None = None) -> bool:
        """Advance the shadow to ``minute``. Returns False when it could not run; never raises."""
        if self.anchors is None or minute < self.minutes_done:
            if minute < self.minutes_done:
                self.failures.append(rs.ShadowFailure(minute, "advance", "TimeOrder",
                                                      "the engine's clock went backwards", UNEXPECTED))
            return False
        from clinical_core import integration
        try:
            trajectory = integration.run(self.anchors, self.contributors(state), minute, self.profile)
        except Exception as error:
            self.failures.append(rs._failure(minute, "core", error, rs._class_of(error)))
            return False
        recorded = next((item for item in reversed(self.results) if item.minute == self.minutes_done), None)
        if recorded is not None and rs._digest_of(trajectory.states[self.minutes_done]) != recorded.state_digest:
            # P3-141: every advance recomputes from arrival, so a contributor that acts at or before a minute
            # this run already recorded REWRITES it: the record would keep the old minute, a replay would
            # compute the new one, and the two would silently disagree. That is a mapping fault (an order's
            # effect dated before the state it was ordered from). It is refused here, loudly, and the run
            # stops where its record is still true.
            self.failures.append(rs.ShadowFailure(
                minute, "history", "HistoryRewritten",
                f"the contributors mirrored by minute {minute} change minute {self.minutes_done}, which this "
                "run had already recorded; nothing after it is recorded", UNEXPECTED))
            return False
        derived = trajectory.derived()
        fresh = [ShadowMinuteResult(index, rs._digest_of(trajectory.states[index]), derived[index].to_dict())
                 for index in range(self.minutes_done + 1, minute + 1)]
        # The minutes and the clock move together (the independent review of P3-141 found them apart: a
        # comparison that raised left minutes recorded and the clock behind, so the next advance recorded
        # them twice -- or, with the history guard, refused a run nothing had rewritten).
        self.results.extend(fresh)
        self.minutes_done = minute
        if legacy is not None and minute > 0:
            # A turn that advanced no minute still has a legacy truth for it: the comparison of that minute
            # is REPLACED, so the record keeps one comparison per minute -- the latest -- and never two.
            try:
                compared = divergence_records(minute, legacy, trajectory.states[minute], derived[minute],
                                              self.adapter.family)
            except Exception as error:
                # The minute ran; only its comparison could not be built. It stays recorded as NOT compared.
                self.failures.append(rs._failure(minute, "compare", error, MAPPING_GAP))
                return True
            self.divergences = [item for item in self.divergences if item.minute != minute]
            self.divergences.extend(compared)
            if minute not in self.compared:
                self.compared.append(minute)
        return True

    def replay_input(self) -> ShadowReplayInput | None:
        """The immutable input of this run, or None when the adapter could not map the arrival."""
        if self.anchors is None:
            return None
        from clinical_core import integration
        # ``contributors()`` with no argument replays the remembered mapping state, so the artifact holds
        # every contributor the live run had -- nothing is read from the runtime a second time.
        scenario = integration.scenario_to_dict(self.anchors, self.contributors(), self.minutes_done,
                                                self.profile)
        return ShadowReplayInput(
            self.case_id, self.adapter.family, self.adapter.version,
            self.snapshot_.to_dict() if self.snapshot_ else {}, self.minutes_done,
            tuple(_event_identity(event) for event in self.mirrored),
            # P3-380 (adversarial review, finding 4): a run that carries the ratified pressure configuration says so in its OWN provenance too -- the parameter snapshot it names is the one whose values
            # the scenario holds, never the committed default profile's label. A run on the older point keeps the label it always had.
            # P3-396: the same holds for a development copy that declares the common vasoconstrictor reader, in any family.
            scenario, {**rs.family_versions(self.adapter.family, self.snapshot_.id if (self.snapshot_ and _runs_its_own_parameters(self.adapter)) else None),
                       "families_module": MODULE_VERSION},
            self.scenario_id)

    def digests(self) -> tuple:
        return tuple(item.state_digest for item in self.results)

    def record(self) -> dict:
        return {
            "runtime_authority": "legacy",
            "common_core_runtime_authority": rs.COMMON_CORE_RUNTIME_AUTHORITY,
            "case_id": self.case_id, "family": self.adapter.family,
            "adapter": self.adapter.version, "live": self.adapter.live,
            "snapshot": self.snapshot_.to_dict() if self.snapshot_ else {},
            "minutes": [{"minute": item.minute, "state_digest": item.state_digest} for item in self.results],
            "divergences": [vars(item) for item in self.divergences],
            "failures": [vars(item) for item in self.failures],
            "gaps": list(self.gaps),
            "replay_digest": (None if self.anchors is None else self.replay_input().digest()),
            "point": self.point,
        }


def reading_digest(derived: Mapping) -> str:
    """The digest of one minute's derived readings. Two runs whose STATES coincide can still read differently
    (a profile field that only a reading uses), and then only this tells them apart."""
    return hashlib.sha256(json.dumps(dict(derived), sort_keys=True, default=str).encode("utf-8")).hexdigest()


def divergence_records(minute: int, legacy: Mapping, state, values, family: str) -> list:
    """The certified variable table, classified by domain. No numeric threshold is introduced."""
    from clinical_core import comparison
    projected = comparison._display(values)
    out = []
    for variable in comparison.VARIABLES:
        if variable.kind in ("core_only", "legacy_only"):
            continue
        left = variable.legacy(legacy) if variable.legacy else None
        right = variable.core(state, values, projected) if variable.core else None
        match = comparison._matches(variable.kind, left, right)
        if match:
            continue
        domain = DOMAIN_OF.get(variable.name, "NOT_COMPARABLE")
        if match is None:
            status, reasons = NOT_COMPARABLE, ()
        else:
            # ONE classifier for both paths (P3-11): safety first, then the golden's own declaration, then
            # a disabled parameter, then loud. No numeric threshold is introduced here or there.
            status, reasons = rs.classify(variable, right, family)
        out.append(ShadowDivergenceRecord(minute, domain, variable.name, left, right, status, tuple(reasons)))
    return out


def _event_identity(event) -> dict:
    """What a replay artifact says about one mirrored action: its identity, never the resident's text."""
    receipt = dict(event.receipt or {})
    return {"order_id": event.order_id, "minute": event.minute, "kind": event.kind,
            "ledger_order_id": event.ledger_order_id, "submission_id": event.submission_id,
            "delivery_starts_at_min": receipt.get("delivery_starts_at_min"),
            "receipt_digest": (hashlib.sha256(json.dumps(receipt, sort_keys=True, default=str)
                                              .encode("utf-8")).hexdigest() if receipt else None)}


def _replay_trajectory(scenario: Mapping, minutes: int | None = None):
    """Deserialize an artifact's scenario and run it. The ONE place a captured input is replayed.

    ``ShadowPhysiologyRunner.advance`` is the live/incremental primitive; this is the from-artifact one,
    and nothing else in the layer calls ``integration.run``. Both readers of an artifact -- the replay and
    the non-authoritative diagnostics -- come through here, so there is no third way to advance a minute.
    """
    from clinical_core import integration
    if any(item.get("type") == GI_AIRWAY_DRUG_TYPE for item in scenario.get("contributors", ())):
        airway_drug_contributor_type()
    if any(item.get("type") == GI_AIRWAY_INFUSION_TYPE for item in scenario.get("contributors", ())):
        airway_infusion_contributor_type()
    if any(item.get("type") == GI_KINETIC_INFUSION_TYPE for item in scenario.get("contributors", ())):
        airway_kinetic_infusion_type()
    if any(item.get("type") == GI_ORGAN_MODEL_TYPE for item in scenario.get("contributors", ())):
        gi_organ_contributor_type()
    anchors, contributors, captured_minutes, profile = integration.scenario_from_dict(scenario)
    return integration.run(anchors, contributors,
                           captured_minutes if minutes is None else minutes, profile), anchors, profile


def replay_trajectory(scenario: Mapping, minutes: int | None = None):
    """El nombre público de la ÚNICA primitiva de repetición, para un lector de fuera de la capa.

    No es una segunda primitiva ni un segundo camino: es `_replay_trajectory`, y nada más. Existe para que
    `ShadowSession.replay_primitive()` pueda entregarla sin que quien la recibe tenga que nombrar un privado, y
    para que siga habiendo **un** sitio donde un insumo capturado se repite.
    """
    return _replay_trajectory(scenario, minutes)


def replay_shadow_encounter(data: Mapping | ShadowReplayInput) -> dict:
    """Deterministically replay a captured immutable input. Same input, same digests, always.

    ``results`` starts at minute 0, the arrival: a reader comparing it with a live record, which starts at
    minute 1, drops that first entry (``ShadowSession.replay`` does it for the live path).
    """
    payload = data.to_dict() if isinstance(data, ShadowReplayInput) else dict(data)
    trajectory, _anchors, _profile = _replay_trajectory(payload["scenario"])
    minutes = payload.get("minutes")
    derived = trajectory.derived()
    return {
        "case_id": payload.get("case_id"), "family": payload.get("family"),
        "snapshot": payload.get("snapshot"), "minutes": minutes,
        "results": [{"minute": index, "state_digest": rs._digest_of(state),
                     "derived": derived[index].to_dict()}
                    for index, state in enumerate(trajectory.states)],
        "final_digest": rs._digest_of(trajectory.states[-1]),
        "versions": payload.get("versions", {}),
    }


def replay_from_runner(runner: ShadowPhysiologyRunner) -> dict:
    captured = runner.replay_input()
    if captured is None:
        return {"results": [], "why": "the adapter could not map this arrival"}
    return replay_shadow_encounter(captured)


# == P11-01: los CANALES DE ESTADO por minuto, publicados por la capa declarada ==================================
#
# QUÉ CIERRA. `TD-710`: el laboratorio del candidato (`candidate_lab/`) muestra los observables DERIVADOS que el
# núcleo publica por minuto, y no sus CANALES DE ESTADO -- la hemoglobina entre ellos--, porque los canales se leen
# repitiendo el insumo capturado y la primitiva que lo repite vive **aquí**, detrás del cruce declarado, que ese
# paquete no importa y no debe importar (la guarda de aislamiento fija por nombre quién puede). Consecuencia medida y
# publicada en `docs/PHASE10_CANDIDATE_LAB.md` §4 y Apéndice B: la hemoglobina no se podía mostrar y **seis de los
# once invariantes de coherencia no protegían nada**.
#
# CÓMO LO CIERRA, Y POR QUÉ ASÍ. La capa declarada **publica la lectura**, y quien está fuera de ella la pide por
# atributo a la sesión de sombra (`ShadowSession.state_channels()`), igual que ya pide `minutes`. No se abre ningún
# cruce nuevo, no se añade ningún importador de la capa y no se toca `clinical_core/`.
#
# QUÉ **NO** ES. No es una segunda forma de avanzar un minuto: usa `_replay_trajectory`, la ÚNICA primitiva de
# repetición desde un artefacto, sin reimplementar nada. No calcula fisiología, no escribe en ningún estado, no
# concede autoridad sobre ningún canal y no cambia lo que ve el residente: es una **lectura**.

#: Los canales de estado del núcleo, por nombre y leídos de `clinical_core.state.CoreState`. La lista se **declara**
#: aquí y se **comprueba** contra el dataclass (`test_candidate_lab.py`), para que un canal nuevo del núcleo no quede
#: fuera en silencio. `R` (el ritmo) no está: es un estado compuesto, no un canal numérico, y ya viaja derivado.
STATE_CHANNELS = ("V", "T", "P", "D", "N", "G", "L", "W", "hb", "glucose", "k", "fio2")
#: El libro de sangre compartido (`clinical_core.state.BloodState`): cualquier familia que sangre o reciba volumen
#: lo usa. Es lo que hace comprobable «el efecto no precede a su causa» y «lo perdido no se deshace».
#: `outside_v` y `outside_hb` son los desplazamientos de `BLOOD_OFFSETS`: lo que sondas y cotas declaradas movieron
#: FUERA del libro. Van aquí para que las identidades que el núcleo mantiene comprobables —`V = kappa x C +
#: outside_v` y `Hb = composición + outside_hb`— se puedan comprobar también desde fuera. Sin sonda ni cota, 0.
BLOOD_LEDGER_FIELDS = ("shed_ml", "shed_red_cells", "crystalloid_in_ml", "crystalloid_out_ml", "transfused_ml",
                       "transfused_red_cells", "refill_ml", "outside_v", "outside_hb")
#: El estado auxiliar dinámico (`clinical_core.state.AuxiliaryState`): la deuda de oxígeno vive en `D`, pero el
#: exceso de lactato, el impulso simpático, la demanda, la carga del colapso y la carga ácida viven aquí.
AUXILIARY_FIELDS = ("lactate_excess_mmol_l", "sympathetic_drive", "oxygen_demand", "collapse_burden",
                    "metabolic_acid_burden")
#: Cómo cada módulo de enfermedad se registra a sí mismo dentro de `state.internal`. Se lee genéricamente: lo que el
#: núcleo haya corrido, sea el que sea. Para la hemorragia digestiva es donde vive el CONTROL DE LA FUENTE
#: (`controlled_at`, `bleeding_fraction`), que ningún observable derivado publica.
DISEASE_RECORD_PREFIX = "disease_module:"


def _channel_number(value: Any) -> float | None:
    """Un canal como número, o `None`. Un booleano no es un canal y un no-finito no se publica."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    return None if number != number or number in (float("inf"), float("-inf")) else number


def _plain(value: Any) -> Any:
    """Una copia llana y escribible: los registros del núcleo son mapas congelados."""
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    return value


def state_channels_from_runner(runner: ShadowPhysiologyRunner | None) -> dict:
    """Minuto -> los canales de estado del núcleo, por la ÚNICA primitiva de repetición. Nunca lanza.

    Devuelve `{}` cuando el adaptador no pudo mapear la llegada o cuando la repetición no se pudo construir: un
    lector que recibe `{}` sabe que no tiene los canales, que es justo lo que `TD-710` pedía poder distinguir de
    «los canales valen cero».
    """
    captured = None if runner is None else runner.replay_input()
    if captured is None:
        return {}
    try:
        trajectory, _anchors, _profile = _replay_trajectory(captured.to_dict()["scenario"])
    except Exception:
        return {}
    return {int(index): _channels_of_state(state) for index, state in enumerate(trajectory.states)}


def _channels_of_state(state: Any) -> dict:
    """Los canales de UN estado del núcleo, tal como esta capa los publica. **Una** sola extracción.

    Se factorizó de `state_channels_from_runner` (P11-01) para que el efecto del control de la fuente (P11-06) lea
    exactamente lo mismo que el panel, y no una segunda versión de lo mismo. No calcula nada: copia.
    """
    blood, aux = getattr(state, "blood", None), getattr(state, "aux", None)
    row = {name: _channel_number(getattr(state, name, None)) for name in STATE_CHANNELS}
    row["blood"] = {name: _channel_number(getattr(blood, name, None)) for name in BLOOD_LEDGER_FIELDS}
    row["aux"] = {name: _channel_number(getattr(aux, name, None)) for name in AUXILIARY_FIELDS}
    row["disease"] = {name[len(DISEASE_RECORD_PREFIX):]: _plain(record)
                      for name, record in dict(getattr(state, "internal", {}) or {}).items()
                      if str(name).startswith(DISEASE_RECORD_PREFIX)}
    return row


# == P11-02: el TESTIGO ÁCIDO-BASE, que NO es el gas de este paciente ============================================
#
# QUÉ PROBLEMA MIDE, Y CUÁL NO RESUELVE. `TD-671`: el equilibrio ácido-base de la hemorragia digestiva **no existe
# en ninguno de los dos motores**. El heredado devuelve el gas que el caso declara, idéntico en 117 lecturas; el
# núcleo se **niega** (`CoreInvariantError: the acid-base physiology is off in this profile`) porque el perfil
# comprometido de la familia deja sin declarar las tres ganancias de P2K-2, que el núcleo exige **juntas o
# ninguna**. Declararlas para esta familia es `GI-D3`, decisión docente **abierta**. Este testigo **no la toma**.
#
# QUÉ ES. La **misma** corrida, repetida por la **misma** primitiva, con el perfil al que se le declaran esas tres
# ganancias y las anclas a las que se les declara la gasometría que el caso **ya tiene escrita**. Lo que devuelve es
# lo que el gas **haría** si `GI-D3` declarara este candidato. No es el valor del paciente, y lo dice dentro del
# propio dato.
#
# DE DÓNDE SALEN LAS CIFRAS, Y POR QUÉ NINGUNA SE ELIGE AQUÍ. Las cinco del candidato se **leen** de
# `clinical_core.acid_base.VALIDATION_CANDIDATE`, que es el candidato que el propio núcleo validó reconstruyendo
# R1–R4 contra corridas completas; la gasometría de llegada se **lee** de `clinical_core.acid_base.authored_gas`,
# que es la del inventario del caso. Ni una magnitud se escribe en esta capa, y una prueba lo comprueba contra la
# declaración de estudio ya publicada (`test_gi_acid_base_candidate.py`), que lee exactamente las mismas dos cosas.
#
# QUÉ NO ES. No es un segundo motor —toda la fisiología sale de `clinical_core.integration.run` por la primitiva
# única—, no es una calibración, no es un parámetro aprobado, no es autoridad, no escribe en ningún estado, no toca
# el perfil del adaptador registrado (el testigo construye el suyo con `dataclasses.replace` y lo descarta) y no es
# visible para ningún residente.

#: Lo que el testigo publica por minuto. Son las diez cantidades que `clinical_core.derived.respiration` devuelve,
#: por su propio nombre: esta capa no renombra ninguna.
ACID_BASE_READINGS = ("intrinsic_rr", "acid_burden", "bicarbonate", "drive", "respiratory_rate", "efficiency",
                      "ventilation", "resting_paco2", "paco2", "ph")
ACID_BASE_WITNESS_ID = "GI_ACID_BASE_DEVELOPMENT_CANDIDATE_V1"
#: Lo que un testigo **no** es, dentro del propio dato, para que no se pueda leer la lectura sin leer esto.
ACID_BASE_WITNESS_IS_NOT = (
    "this is NOT the patient's gas and NOT the core's answer for this profile: the committed profile of this family "
    "declares none of the three P2K-2 gains and the core REFUSES the quantity, which is correct. This is what the "
    "gas WOULD do if the open faculty decision GI-D3 declared the candidate the core itself validated. Nothing is "
    "chosen here, nothing is calibrated, nothing is approved and no registered adapter reads it.")
#: Por qué un testigo se niega. Cada motivo basta por sí solo y ninguno se completa con un valor.
ACID_BASE_NO_RUN = "THE_RUN_COULD_NOT_BE_REPLAYED"
ACID_BASE_NOT_A_COVERED_CASE = "THE_CORES_ACID_BASE_REFERENCE_DOES_NOT_COVER_THIS_CASE"
ACID_BASE_ALREADY_DECLARED = "THIS_PROFILE_ALREADY_DECLARES_THE_ACID_BASE_PHYSIOLOGY_SO_THERE_IS_NOTHING_TO_WITNESS"
ACID_BASE_OUT_OF_SCOPE = "THE_CANDIDATE_WOULD_TURN_ON_SOMETHING_GI_D3_LEAVES_OUT"
#: Lo que `GI-D3` deja **fuera** y que el testigo no puede encender por descuido. Copiado de la declaración de
#: estudio ya publicada: la mecánica respiratoria común y el enlace hipoventilación -> oxigenación.
ACID_BASE_MUST_STAY_OFF = ("respiratory_mechanics", "respiratory_quotient", "distress_to_respiratory_drive_gain")


def acid_base_candidate() -> dict:
    """Las cinco cifras del candidato, **leídas del núcleo** y no escritas aquí. Nunca lanza con un valor a medias."""
    from clinical_core import acid_base
    gain, intrinsic_57, intrinsic_72, burden, tau = acid_base.VALIDATION_CANDIDATE
    return {"witness": ACID_BASE_WITNESS_ID,
            "acid_to_drive_gain": float(gain), "acid_clearance_tau_min": float(tau),
            "steady_burden_per_unit_of_deficit": float(burden),
            "deficit_to_acid_gain": float(burden) / float(tau),
            "ventilation_efficiency": float(acid_base.EFFICIENCY),
            "intrinsic_respiratory_rate": {case: float(value) for case, value
                                           in zip(acid_base.CASES, (intrinsic_57, intrinsic_72))},
            "read_from": "clinical_core.acid_base.VALIDATION_CANDIDATE and .EFFICIENCY: the candidate the core "
                         "itself validated by reconstructing R1-R4 against complete runs. Not written here.",
            "is_not": ACID_BASE_WITNESS_IS_NOT}


def acid_base_witness_from_runner(runner: ShadowPhysiologyRunner | None, case_id: str) -> dict:
    """Lo que el gas **haría** con el candidato que el núcleo ya validó. Nunca lanza; falla cerrado y dice por qué.

    No toca la corrida viva: repite su insumo capturado con un perfil y unas anclas **nuevos**, que se construyen
    aquí y se descartan aquí. El adaptador registrado y su perfil quedan exactamente como estaban.
    """
    import dataclasses
    from clinical_core import acid_base, derived as dv, integration
    out = {"record_type": "CANDIDATE_LAB_ACID_BASE_WITNESS", "case_id": str(case_id),
           "candidate": acid_base_candidate(), "readings": {}, "refused": None,
           "is_not": ACID_BASE_WITNESS_IS_NOT, "decision": "GI-D3, open", "debt": "TD-671"}
    if str(case_id) not in tuple(acid_base.CASES):
        out["refused"] = f"{ACID_BASE_NOT_A_COVERED_CASE}: {case_id!r} (covered: {list(acid_base.CASES)})"
        return out
    captured = None if runner is None else runner.replay_input()
    if captured is None:
        out["refused"] = ACID_BASE_NO_RUN
        return out
    try:
        anchors, contributors, minutes, profile = integration.scenario_from_dict(captured.to_dict()["scenario"])
    except Exception as error:
        out["refused"] = f"{ACID_BASE_NO_RUN}: {type(error).__name__}"
        return out
    if dv.acid_base_active(profile):
        out["refused"] = ACID_BASE_ALREADY_DECLARED
        return out
    values, gas = acid_base_candidate(), acid_base.authored_gas(str(case_id))
    out["arrival_gas_the_case_already_has_written"] = {"ph": float(gas["ph"]), "paco2": float(gas["paco2"]),
                                                       "hco3": float(gas["hco3"]), "source": gas["source"]}
    try:
        witness_profile = dataclasses.replace(
            profile, deficit_to_acid_gain=values["deficit_to_acid_gain"],
            acid_clearance_tau_min=values["acid_clearance_tau_min"],
            acid_to_drive_gain=values["acid_to_drive_gain"],
            ventilation_efficiency=values["ventilation_efficiency"])
    except Exception as error:
        out["refused"] = f"{ACID_BASE_NO_RUN}: the witness profile could not be built: {type(error).__name__}"
        return out
    off = sorted(name for name in ACID_BASE_MUST_STAY_OFF
                 if getattr(witness_profile, name, None) not in (None, False))
    if off:
        out["refused"] = f"{ACID_BASE_OUT_OF_SCOPE}: {off}"
        return out
    witness_anchors = dataclasses.replace(
        anchors, arrival_bicarbonate=float(gas["hco3"]), arrival_paco2=float(gas["paco2"]),
        intrinsic_respiratory_rate=values["intrinsic_respiratory_rate"][str(case_id)])
    try:
        trajectory = integration.run(witness_anchors, contributors, minutes, witness_profile)
    except Exception as error:
        out["refused"] = f"{ACID_BASE_NO_RUN}: {type(error).__name__}: {error}"
        return out
    readings = {}
    for index, state in enumerate(trajectory.states):
        try:
            reading = dv.respiration(state, witness_anchors, witness_profile)
        except Exception:
            continue
        readings[int(index)] = {name: getattr(reading, name, None) for name in ACID_BASE_READINGS}
    out["readings"] = readings
    out["minutes"] = len(readings)
    out["what_stays_off"] = list(ACID_BASE_MUST_STAY_OFF)
    return out


# == P13-01: la vía ÁCIDO-BASE de la hemorragia digestiva, CONECTADA y no sólo atestiguada =========================
#
# QUÉ PROBLEMA CIERRA. El testigo de arriba dice lo que el gas **haría**, y su propia ficha declara que «ningún
# adaptador registrado lo lee». El mandato de la jornada prohíbe exactamente eso: «no mantengas un mecanismo
# experimental indefinidamente desconectado si existe una ruta técnicamente viable para integrarlo», y «no
# contabilices como integrado aquello que existe únicamente como cálculo, candidato, destino de escritura, prueba o
# documento». Esto es la ruta: una COPIA del adaptador de la familia que declara la vía, de modo que las tres celdas
# del gas del laboratorio dejen de estar rehusadas y pasen a venir del núcleo.
#
# POR QUÉ NO ELIGE NINGUNA MAGNITUD, QUE ES LO QUE IMPORTA. Medido sobre los 15 casos con adaptador registrado:
#
#   - las tres ganancias que el núcleo exige juntas valen **lo mismo en las 13 familias que las declaran**
#     (`deficit_to_acid_gain` 0,16166666666666665 = 19,4/120, `acid_clearance_tau_min` 120,0, `acid_to_drive_gain`
#     2,0): no hay región que recorrer ni punto que escoger, son la física común y la hemorragia digestiva es la
#     ÚNICA excepción. Y las tres coinciden dígito a dígito con `clinical_core.acid_base.VALIDATION_CANDIDATE`, que
#     el núcleo reconstruyó por su cuenta contra corridas completas: dos caminos independientes, un solo valor;
#   - el bicarbonato y la PaCO2 de llegada **los escribe el banco de casos** y no esta capa. En 13 de los 15 casos
#     el ancla `arrival_bicarbonate` es EXACTAMENTE el HCO3 que el banco calcula de su propio gas por
#     Henderson-Hasselbalch, y `arrival_paco2` exactamente su PaCO2: la regla de traslado ya existe y ya se aplica.
#     Los dos casos de hemorragia digestiva son los únicos con las dos anclas en `None` mientras el banco sí declara
#     su gas (7,37/31 -> HCO3 17,3 y 7,40/33 -> HCO3 19,8), de modo que el núcleo les imponía la referencia
#     universal de 24,0 y 40,0 donde el paciente tiene la suya. Esto corrige ese hueco, que es justo lo que el
#     mandato pide: «conserva las variables individuales declaradas por cada paciente, incluyendo bicarbonato,
#     PaCO2 y frecuencia sinusal intrínseca»; «no impongas valores universales de familia cuando corresponden a
#     características individuales»;
#   - la ida y vuelta está comprobada: con el HCO3 y la PaCO2 del banco, `carbonic_ph` devuelve 7,3696 contra el
#     7,37 que el banco declara, y 7,4007 contra 7,40. La misma ecuación por los dos lados.
#
# QUÉ SIGUE SIN DECIDIRSE, Y NO LO DECIDE ESTO. Que el valor sea común en el repositorio no demuestra que una
# hemorragia digestiva produzca ácido por el MISMO acoplamiento déficit -> ácido que un infarto o una crisis
# asmática. Eso es `GI-D3` y es clínico: sigue abierto a decisión docente. Lo que esto hace es construir el
# mecanismo, conectarlo y poder probarlo, que es lo que el mandato autoriza mientras la calibración no esté cerrada.
#
# QUÉ NO TOCA. El adaptador registrado y su perfil quedan como están: la copia NUNCA se registra, de modo que la
# autoridad viva de desarrollo de presión de GI, sus concesiones y sus instantáneas no la ven. No cambia
# `clinical_core/`, ni el lector, ni ningún registro sellado, ni la sala del residente.

#: Lo que la copia declara de más, por su nombre del núcleo. Ninguno se escribe aquí: los cuatro se leen de
#: `clinical_core.acid_base`, por `acid_base_candidate()`.
ACID_BASE_DECLARED = ("deficit_to_acid_gain", "acid_clearance_tau_min", "acid_to_drive_gain", "ventilation_efficiency")
#: Por qué una copia se niega. Cada motivo basta por sí solo y ninguno se completa con un valor.
ACID_BASE_COPY_NOT_AN_ADAPTER = "ACID_BASE_IS_DECLARED_ON_A_FAMILYS_SHADOW_ADAPTER"
ACID_BASE_COPY_ALREADY = "THIS_ADAPTER_ALREADY_DECLARES_THE_ACID_BASE_PHYSIOLOGY"
ACID_BASE_COPY_UNCOVERED = "THE_CORES_ACID_BASE_REFERENCE_DOES_NOT_COVER_THIS_FAMILYS_CASES"


class AcidBaseDevelopment:
    """Mezcla que declara la vía ácido-base del núcleo sobre un adaptador de familia, en una copia no registrada.

    Sobreescribe las DOS cosas que la vía necesita y nada más: el perfil, que declara las cuatro cantidades que el
    núcleo exige juntas, y las anclas, que recuperan el gas de llegada y la frecuencia respiratoria intrínseca que
    el propio caso tiene escritos. El resto del adaptador --sus escritores, su mapeo, su instantánea, su familia y
    sus casos-- no se toca, porque lo hereda sin cambios.
    """

    #: Marca legible desde fuera sin importar nada: `getattr(adapter, "acid_base_declared", False)`.
    acid_base_declared = True

    def profile(self, point: str):
        import dataclasses
        base, values = super().profile(point), acid_base_candidate()
        return dataclasses.replace(base, **{name: values[name] for name in ACID_BASE_DECLARED})

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        import dataclasses
        from clinical_core import acid_base
        base = super().anchors(case_id, point, state)
        gas, values = acid_base.authored_gas(str(case_id)), acid_base_candidate()
        return dataclasses.replace(
            base, arrival_bicarbonate=float(gas["hco3"]), arrival_paco2=float(gas["paco2"]),
            intrinsic_respiratory_rate=values["intrinsic_respiratory_rate"][str(case_id)])


def with_acid_base(adapter: Any) -> Any:
    """Una COPIA de desarrollo de `adapter` (misma familia, mismos casos, mismo mapeo) que además declara la vía
    ácido-base del núcleo con el candidato que el núcleo mismo validó. El adaptador dado no se modifica, la copia no
    se registra nunca, y se rehúsa a un adaptador que ya declara la vía o cuyos casos el núcleo no cubre."""
    import copy as _copy
    from clinical_core import acid_base, derived as dv
    if not isinstance(adapter, RuntimeFamilyAdapter):
        raise TypeError(ACID_BASE_COPY_NOT_AN_ADAPTER)
    if dv.acid_base_active(adapter.profile(COMMITTED)) or getattr(adapter, "acid_base_declared", False):
        raise ValueError(ACID_BASE_COPY_ALREADY)
    faltan = sorted(case for case in adapter.cases if case not in tuple(acid_base.CASES))
    if faltan:
        raise ValueError(f"{ACID_BASE_COPY_UNCOVERED}: {faltan}")
    base = type(adapter)
    cls = type(f"{base.__name__}WithAcidBase", (AcidBaseDevelopment, base),
               {"__doc__": f"{base.__name__} como copia de desarrollo que declara la via acido-base del nucleo."})
    made = _copy.copy(adapter)
    made.__class__ = cls
    made.version = f"{adapter.version}+acid_base/{ACID_BASE_WITNESS_ID}"
    return made



class GiCongestionDevelopment:
    """GI-specific profile declaration; the core owns every L/G delta.

    The reserve band is the published GI candidate, not the ACS band.
    The reference gas-exchange gains are synthetic witnesses, not patient
    calibration. Neither the bank nor any registered adapter is changed.
    """
    congestion_witness = None

    def anchors(self, case_id, point, state=None):
        from dataclasses import replace
        from clinical_core.gi_reference import pump_reserve_band
        base = super().anchors(case_id, point, state)
        band = pump_reserve_band(case_id)
        value = band.midpoint if self.congestion_witness == "REFERENCE" else band.lower
        return replace(base, pump_reserve=value,
                       declared={**dict(base.declared), "pump_reserve": "synthetic_probe"})

    def profile(self, point):
        from clinical_core.gas_exchange_architecture import gas_profile
        base = gas_profile(super().profile(point))
        if self.congestion_witness != "LOW_RESERVE_EARLY_KNEE":
            return base
        from dataclasses import replace
        from clinical_core import calibration
        return replace(base, congestion_preload_knee=calibration.REGISTRY["congestion_preload_knee"].lower)


def with_gi_congestion(adapter, witness):
    import copy
    if (witness not in ("REFERENCE", "LOW_RESERVE", "LOW_RESERVE_EARLY_KNEE")
            or adapter.family != "gi_bleed" or not getattr(adapter, "acid_base_declared", False)
            or getattr(adapter, "congestion_witness", None) is not None):
        raise ValueError("GI_CONGESTION_REQUIRES_EXPLICIT_GI_ACID_BASE_WITNESS")
    made = copy.copy(adapter)
    base = type(adapter)
    made.__class__ = type(f"{base.__name__}WithCongestion", (GiCongestionDevelopment, base), {})
    made.congestion_witness = witness
    made.version = f"{adapter.version}+gi_congestion/{witness}"
    return made


def acid_base_minute(state: Any, anchors: Any, profile: Any) -> dict | None:
    """Las diez cantidades del gas para UN minuto, por su propio nombre del núcleo, o `None` si el perfil no declara
    la vía. Nunca lanza: un perfil sin la vía no es un error, es la configuración de hoy de cinco de las seis
    familias registradas, y quien llama distingue «no viajó» de «vale cero» por ese `None`."""
    from clinical_core import derived as dv
    if not dv.acid_base_active(profile):
        return None
    try:
        reading = dv.respiration(state, anchors, profile)
    except Exception:
        return None
    return {name: getattr(reading, name, None) for name in ACID_BASE_READINGS}


def arterial_gas_minute(state, anchors, profile, spo2):
    """The actual acid-base replay's arterial panel, never a second witness.

    PaO2 is the core's declared inverse of its saturation curve, NOT an
    independently measured tension. A saturated plateau is non-identifiable.
    No venous conversion, clamp or legacy panel is used.
    """
    import math
    from clinical_core import derived as dv
    respiration = dv.respiration(state, anchors, profile)
    values = {"ph": respiration.ph, "paco2_mm_hg": respiration.paco2,
              "bicarbonate_mmol_l": respiration.bicarbonate,
              "sao2_percent": spo2, "fio2_percent": state.fio2 * 100}
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
           for v in values.values()):
        raise ValueError("GI_ARTERIAL_GAS_UNAVAILABLE")
    if not 0 <= spo2 <= 100 or respiration.paco2 <= 0 or respiration.bicarbonate <= 0:
        raise ValueError("GI_ARTERIAL_GAS_INVALID")
    pao2 = dv.pao2_from_oxygen_saturation(spo2)
    values["pao2_mm_hg"] = pao2 if math.isfinite(pao2) else None
    values["pf_ratio"] = pao2 / state.fio2 if math.isfinite(pao2) else None
    return values




def venous_gas_minute(state, anchors, profile, derived, authored_pair):
    """Arrival-pair linear transport witness, not mixed/peripheral equivalence.

    Fick relates the *CO2 content* gap to production/flow. The pressure gap
    is a local linear surrogate only, and oxygen demand proxies CO2 production
    only if the respiratory quotient stays constant. Both cases already
    author a venous and an arterial gas; their gradients set the reference,
    not a new fitted constant. The regional share of cardiac output and
    buffering slope are assumed unchanged, not measured. No PvO2/SvO2 or
    base excess is invented. These assumptions live in every specimen.
    """
    import math
    from clinical_core import derived as dv
    def positive(value):
        return (not isinstance(value, bool) and isinstance(value, (int, float))
                and math.isfinite(value) and value > 0)
    arterial, venous = authored_pair["abg"], authored_pair["vbg"]
    values = (arterial.get("paco2_mm_hg"), arterial.get("ph"),
              venous.get("pco2_mm_hg"), venous.get("ph"))
    if not all(positive(v) for v in values):
        raise ValueError("GI_VENOUS_WITNESS_REQUIRES_AUTHORED_PAIR")
    pa0, pha0, pv0, phv0 = values
    delta_p0 = pv0 - pa0
    # Compute HCO3 from the authored pH and pressure rather than absorb
    # rounded bicarbonate into an inconsistent arrival offset.
    delta_h0 = .03 * (pv0 * 10 ** (phv0 - 6.1) - pa0 * 10 ** (pha0 - 6.1))
    arrival = dv.arrival_state(anchors, profile)
    arrival_q = dv.derive(arrival, anchors, profile).output_rel
    flow = derived["output_rel"]
    demand = state.aux.oxygen_demand
    if (not derived.get("pulse_present") or not all(positive(v) for v in
            (flow, arrival_q, demand, arrival.aux.oxygen_demand, delta_p0))):
        raise ValueError("GI_VENOUS_WITNESS_REQUIRES_PERFUSION_AND_POSITIVE_REFERENCE")
    multiplier = (demand / arrival.aux.oxygen_demand) / (flow / arrival_q)
    gas = dv.respiration(state, anchors, profile)
    if not positive(gas.paco2) or not positive(gas.bicarbonate):
        raise ValueError("GI_VENOUS_WITNESS_REQUIRES_ARTERIAL_GAS")
    pv = gas.paco2 + delta_p0 * multiplier
    hv = gas.bicarbonate + delta_h0 * multiplier
    if not all(positive(v) for v in (pv, hv)) or not positive(derived.get("lactate")):
        raise ValueError("GI_VENOUS_WITNESS_OUTSIDE_DEFINED_BOUNDARY")
    return {"values": {"ph": dv.carbonic_ph(hv, pv), "pco2_mm_hg": pv,
                       "bicarbonate_mmol_l": hv, "lactate_mmol_l": derived["lactate"],
                       "base_excess_mmol_l": None},
            "transport": {"baseline_gap_mmhg": delta_p0, "baseline_bicarbonate_gap_mmol_l": delta_h0,
                          "relative_flow": flow / arrival_q,
                          "relative_demand": demand / arrival.aux.oxygen_demand,
                          "gradient_multiplier": multiplier,
                          "reference": "AUTHORED_ARRIVAL_ABG_VBG_PAIR",
                          "site": "AUTHORED_VENOUS_SITE_UNSPECIFIED",
                          "assumptions": ["FIXED_REGIONAL_FLOW_FRACTION", "FIXED_RESPIRATORY_QUOTIENT",
                                          "LOCAL_LINEAR_CO2_PRESSURE_AND_BUFFER_SURROGATE"],
                          "unidentified": ["PVO2", "SVO2", "BASE_EXCESS", "REGIONAL_FLOW",
                                           "HALDANE_EFFECT", "TRANSIENT_CO2_STORAGE"],
                          "clinical_validation": False}}


def assisted_oxygen_probe(scenario, minute, fio2):
    """One exact private contrast: the oxygen setting of an assisted order.

    This is NOT execution of ventilation. The bound core has no intervention
    for imposed alveolar ventilation or pleural pressure. The probe uses the
    existing oxygen contributor, not an oxygenation formula outside the core.
    """
    from clinical_core import integration
    from clinical_core.interventions.oxygen import Oxygen
    anchors, contributors, _, profile = integration.scenario_from_dict(scenario)
    control = integration.run(anchors, contributors, minute + 1, profile)
    oxygen = Oxygen(f"gi_support_oxygen_probe_{minute}", minute, fio2)
    treated = integration.run(anchors, (*contributors, oxygen), minute + 1, profile)
    if control.states[minute].digest() != treated.states[minute].digest():
        raise ValueError("GI_SUPPORT_PROBE_REWROTE_PREFIX")
    return {
        "minute": minute + 1, "prefix_digest": control.states[minute].digest(),
        "control": {"fio2": control.states[-1].fio2, "spo2": control.derived()[-1].spo2},
        "oxygen_component_only": {"fio2": treated.states[-1].fio2, "spo2": treated.derived()[-1].spo2},
        "positive_pressure_effect": None, "imposed_ventilation_effect": None,
        "status": "PRIVATE_CORE_OXYGEN_CONTRAST_NOT_ASSISTED_VENTILATION",
    }


def assisted_ventilation_projection(state, anchors, profile, *,
                                    delivered_rate_per_min, delivered_tidal_ml, dead_space_ml,
                                    reference_alveolar_l_min, reference_paco2_mm_hg,
                                    systemic_filling_pressure_mmhg, right_atrial_pressure_mmhg,
                                    venous_resistance_mmhg_per_l_min):
    """Executable inputs for a future common assisted-ventilation channel.

    The measured (not prescribed) ventilation and venous pressure gradient are
    independent. Use the core's own demand, HCO3 and PaCO2/pH relations. No
    pressure-to-tidal-volume inference, no airway-pressure-to-RAP assumption,
    no conversion of venous return into systemic MAP, no change to blood V.
    Values are a steady-state candidate at this exact state, not a temporal
    PaCO2 equilibration model; no clinical parameter is selected here.
    """
    import math
    from clinical_core import derived as dv, ventilation as cv
    values = (delivered_rate_per_min, delivered_tidal_ml, dead_space_ml,
              reference_alveolar_l_min, reference_paco2_mm_hg,
              systemic_filling_pressure_mmhg, right_atrial_pressure_mmhg,
              venous_resistance_mmhg_per_l_min)
    if (any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in values)
            or min(delivered_rate_per_min, delivered_tidal_ml, reference_alveolar_l_min,
                   reference_paco2_mm_hg, venous_resistance_mmhg_per_l_min) <= 0
            or not 0 <= dead_space_ml < delivered_tidal_ml):
        raise ValueError("GI_ASSISTED_VENTILATION_REQUIRES_EXPLICIT_DELIVERED_AND_PRESSURE_INPUTS")
    if not state.R.pulse_present:
        raise ValueError("GI_ASSISTED_VENTILATION_PROBE_REQUIRES_PERFUSION")
    alveolar = delivered_rate_per_min * (delivered_tidal_ml - dead_space_ml) / 1000
    demand = state.aux.oxygen_demand / anchors.metabolic_demand_baseline
    capacity = alveolar / reference_alveolar_l_min
    relative = cv.effective_ventilation(capacity, demand)
    paco2 = cv.paco2_from_ventilation(relative, reference_paco2_mm_hg)
    bicarbonate = dv.respiration(state, anchors, profile).bicarbonate
    # A simple pressure-gradient reference, not a right-heart equilibrium
    # solve; a nonpositive gradient does not create negative forward return.
    gradient = systemic_filling_pressure_mmhg - right_atrial_pressure_mmhg
    return {"minute": state.minute, "state_digest": state.digest(), "blood_volume_ml_eq": state.V,
            "delivered_rate_per_min": delivered_rate_per_min, "delivered_tidal_ml": delivered_tidal_ml,
            "dead_space_ml": dead_space_ml, "effective_alveolar_l_min": alveolar,
            "relative_metabolic_demand": demand, "relative_ventilation": relative,
            "paco2_mm_hg": paco2, "bicarbonate_mmol_l": bicarbonate,
            "ph": dv.carbonic_ph(bicarbonate, paco2),
            "venous_return_pressure_gradient_mmhg": gradient,
            "venous_return_reference_l_min": max(0, gradient) / venous_resistance_mmhg_per_l_min,
            "systemic_map_effect": None, "clinical_validation": False,
            "status": "EXPLICIT_STEADY_STATE_ASSISTED_VENTILATION_CANDIDATE"}

# == P13-03: las dos etiquetas de perfusión, derivadas del relleno capilar que el núcleo YA gobierna ============
#
# QUÉ PROBLEMA CIERRA. El panel del laboratorio publica `extremities` y `peripheral_perfusion` como
# `NOT_PRODUCED_BY_THE_CORE`, con el motivo correcto: «una etiqueta que el motor heredado deriva de su propio
# relleno; el núcleo publica el número, no la etiqueta». Pero el relleno capilar **ya lo gobierna el núcleo** --es
# uno de los nueve observables medidos-- y la regla que convierte ese número en etiqueta **existe, está escrita y no
# hay que inventarla**: vive en `family_engine.py`, en el cuerpo de la función del minuto.
#
# POR QUÉ ESTO NO ELIGE NINGUNA MAGNITUD. Los cortes son los del propio repositorio, copiados y **fijados contra su
# fuente por el AST** (`test_gi_perfusion_labels.py`), de modo que una copia que se desvíe pone la prueba en rojo.
# Es el mismo contrato que `candidate_lab/source_effect.THE_FIVE_OUTCOMES` usa para los nombres de los desenlaces: se
# copia para no importar, y se fija para que la copia no sea una segunda versión que se aparta.
#
# LO QUE SE CONSERVA, Y ES LO MÁS FÁCIL DE PERDER. La regla del motor **no sigue ciegamente al número**: mientras el
# relleno no se aparte más de 0,75 s del que el caso declaró, la perfusión **conserva la etiqueta declarada por el
# caso** y las extremidades no se recalculan. Esa banda es clínica --un cambio pequeño del relleno no reclasifica a
# un paciente-- y se conserva entera. Quitarla haría que la etiqueta bailara con la tercera cifra decimal.
#
# LO QUE ESTO **NO** ES. No es autoridad: ningún adaptador registrado cambia, la sala del residente no ve nada de
# esto y el motor heredado sigue produciendo sus propias etiquetas para la sala. No es fisiología nueva: no se añade
# ni se toca una sola ecuación. Y no resuelve `C-D4`: la **palabra** del estado mental sigue siendo una decisión
# docente abierta, porque ahí sí habría que elegir qué palabra corresponde a qué nivel entero.

#: Los cortes de la perfusión, copiados de `family_engine` y fijados contra la fuente por el arnés. El orden es el
#: de la cascada del motor y se lee así: por debajo del primer corte, la primera etiqueta.
PERFUSION_CUTS = ((2.6, "preserved"), (3.5, "mildly impaired"), (5.5, "impaired"), (7.0, "severely impaired"))
PERFUSION_LAST = "critical"
#: Los cortes de las extremidades, de la misma fuente y con el mismo contrato.
EXTREMITIES_CUTS = ((3.0, "Warm"), (5.5, "Cool"))
EXTREMITIES_LAST = "Cold"
#: La banda que conserva lo que el caso declaró. **No es un umbral de presión ni una tolerancia**: es la regla del
#: motor, que no reclasifica a un paciente por un cambio pequeño del relleno.
LABEL_HYSTERESIS_S = 0.75
#: De dónde salen los tres, por su nombre, para que el arnés los busque donde están y no donde se supone.
LABELS_READ_FROM = ("family_engine, en el cuerpo de la función del minuto: las dos cascadas de etiqueta y la banda "
                    "de 0,75 s. Esta capa las copia y el arnés exige por AST que la copia coincida")
#: Y lo que publicar estas dos etiquetas **no** autoriza.
PERFUSION_LABELS_ARE_NOT = ("autoridad de ninguna clase, una etiqueta para la sala del residente, fisiología nueva, "
                            "ni una respuesta a C-D4: la palabra del estado mental sigue siendo una decisión "
                            "docente abierta y esta capa no la inventa")


def perfusion_label(crt_s: float, *, arrival_crt_s: float | None = None, declared: str | None = None) -> str:
    """La etiqueta de perfusión que corresponde a este relleno, por la regla del motor heredado.

    Con `arrival_crt_s` y `declared` se conserva la banda: mientras el relleno no se aparte más de
    `LABEL_HYSTERESIS_S` del de llegada, la etiqueta que el caso declaró **gana**. Sin ellos se aplica la cascada
    sola, que es lo que hace el motor cuando el caso no declara ninguna.
    """
    valor = float(crt_s)
    if arrival_crt_s is not None and declared and abs(valor - float(arrival_crt_s)) < LABEL_HYSTERESIS_S:
        return str(declared)
    for corte, etiqueta in PERFUSION_CUTS:
        if valor < corte:
            return etiqueta
    return PERFUSION_LAST


def extremities_label(crt_s: float, *, arrival_crt_s: float | None = None, declared: str | None = None) -> str:
    """La etiqueta de las extremidades, con la misma banda y la misma procedencia.

    En el motor, dentro de la banda las extremidades **no se recalculan**: se queda la que el caso declaró. Aquí es
    lo mismo, y por eso `declared` es lo que se devuelve.
    """
    valor = float(crt_s)
    if arrival_crt_s is not None and declared and abs(valor - float(arrival_crt_s)) < LABEL_HYSTERESIS_S:
        return str(declared)
    for corte, etiqueta in EXTREMITIES_CUTS:
        if valor < corte:
            return etiqueta
    return EXTREMITIES_LAST


def perfusion_labels(derived_minute, *, arrival_crt_s=None, declared_perfusion=None, declared_extremities=None):
    """Las dos etiquetas para un minuto ya calculado por el núcleo, o `None` si ese minuto no trae relleno.

    Lee **sólo** `crt_s`, que es un observable que el núcleo ya gobierna: no recalcula nada y nunca lanza.
    """
    try:
        crt = derived_minute.get("crt_s") if hasattr(derived_minute, "get") else getattr(derived_minute, "crt_s", None)
    except Exception:
        return None
    if crt is None:
        return None
    return {
        "peripheral_perfusion": perfusion_label(crt, arrival_crt_s=arrival_crt_s, declared=declared_perfusion),
        "extremities": extremities_label(crt, arrival_crt_s=arrival_crt_s, declared=declared_extremities),
        "crt_s": float(crt),
        "within_the_declared_band": (arrival_crt_s is not None
                                     and abs(float(crt) - float(arrival_crt_s)) < LABEL_HYSTERESIS_S),
    }


# == P13-05: la PALABRA del estado mental, por el mapeo que el motor heredado ya declara ===========================
#
# QUÉ ESTRECHA, Y QUÉ NO CIERRA. `C-D4` se venía enunciando como «qué palabra corresponde a qué nivel», y el
# laboratorio hacía bien en no inventarla. Medido, **la palabra no hay que inventarla**: el motor heredado declara el
# mapeo nivel ↔ palabra de forma explícita y uno a uno (`family_engine._NAME_OF`), y el núcleo publica un índice de
# categoría en el **mismo rango y el mismo orden**:
#
#     índice | núcleo (`systemic_consciousness.CATEGORIES`)  | sala (`family_engine._NAME_OF`)
#     ------ | -------------------------------------------- | ------------------------------
#        0   | NO_MATERIAL_OBSERVABLE_IMPAIRMENT             | Alert
#        1   | SOMNOLENT                                     | Drowsy
#        2   | OBTUNDED                                      | Obtunded      <- literal
#        3   | UNRESPONSIVE                                  | Unresponsive  <- literal
#
# Dos de los cuatro **coinciden literalmente**, y los otros dos son el mismo escalón dicho de dos maneras. Así que lo
# que queda de `C-D4` ya no es «qué palabra», sino una pregunta mucho más contestable para una persona docente:
# **¿el índice que el núcleo deriva de la carga y el nivel que el motor deriva de sus escaleras son el mismo nivel
# clínico?** El núcleo lo saca de la carga de consciencia con cortes 0,25 / 0,50 / 0,80; el motor, de escaleras de
# presión, saturación y glucosa. Que los dos sean ordinales de cuatro escalones **no demuestra** que el escalón 2 de
# uno sea el escalón 2 del otro, y esta capa **no lo declara**: publica la palabra con una procedencia que dice de
# dónde sale cada mitad y deja la pregunta abierta con su nombre.
#
# LO QUE ESTO **NO** ES. No es equivalencia clínica declarada --el mandato prohíbe declararla por la magnitud de una
# diferencia, y aquí ni siquiera se compara una magnitud--, no es autoridad, no cambia la sala del residente, y no
# mapea de vuelta: la palabra de la sala la sigue produciendo el motor con su propia escalera.

#: El mapeo índice → palabra, copiado de `family_engine._NAME_OF` y **fijado contra su fuente por el AST**.
CONSCIOUSNESS_WORD_OF = {0: "Alert", 1: "Drowsy", 2: "Obtunded", 3: "Unresponsive"}
#: Las categorías del núcleo, en el mismo orden, copiadas de `clinical_core.systemic_consciousness.CATEGORIES` y
#: fijadas igual. Se guardan para que el arnés pueda comprobar que los dos rangos son el mismo.
CONSCIOUSNESS_CATEGORIES = ("NO_MATERIAL_OBSERVABLE_IMPAIRMENT", "SOMNOLENT", "OBTUNDED", "UNRESPONSIVE")
#: Los dos índices cuya palabra coincide **literalmente** entre las dos escalas, medidos y no supuestos.
CONSCIOUSNESS_LITERAL_MATCHES = (2, 3)
#: Y lo que queda abierto, por su nombre, para que viaje con la celda.
CONSCIOUSNESS_OPEN_DECISION = "C-D4"
CONSCIOUSNESS_OPEN_QUESTION = (
    "si el índice que el núcleo deriva de la carga de consciencia (cortes 0,25 / 0,50 / 0,80) y el nivel que el "
    "motor heredado deriva de sus escaleras de presión, saturación y glucosa son el mismo nivel clínico. La PALABRA "
    "ya no está en discusión: la declara el motor, uno a uno, y dos de los cuatro escalones coinciden literalmente")


def consciousness_word(level) -> str | None:
    """La palabra del estado mental para un índice de categoría del núcleo, o `None` si no es uno de los cuatro.

    No interpola, no redondea y no inventa: un índice fuera de rango devuelve `None`, que la celda publica como
    ausente en vez de como la palabra más cercana. Tampoco acepta un valor que **no sea** uno de los cuatro índices:
    un 1,5 no es una categoría a medio camino y truncarlo a 1 sería inventar un nivel que el núcleo no publicó, y un
    `True` no es el nivel 1 aunque Python los sume igual.
    """
    if isinstance(level, bool) or not isinstance(level, int):
        return None
    return CONSCIOUSNESS_WORD_OF.get(int(level))


def consciousness_reading(derived_minute) -> dict | None:
    """La palabra para un minuto ya calculado por el núcleo, con su índice y su categoría al lado.

    Lee **sólo** `consciousness_level`, que es lo que el núcleo publica donde la enmienda está declarada. Nunca
    lanza y nunca rellena la celda con el estado mental del motor heredado.
    """
    try:
        nivel = (derived_minute.get("consciousness_level") if hasattr(derived_minute, "get")
                 else getattr(derived_minute, "consciousness_level", None))
    except Exception:
        return None
    if nivel is None:
        return None
    palabra = consciousness_word(nivel)
    if palabra is None:
        return None
    indice = int(nivel)
    return {"mental_status": palabra, "consciousness_level": indice,
            "core_category": CONSCIOUSNESS_CATEGORIES[indice],
            "word_matches_the_core_category_literally": indice in CONSCIOUSNESS_LITERAL_MATCHES,
            "open_decision": CONSCIOUSNESS_OPEN_DECISION}


# == P11-04: la SENSIBILIDAD DEL LACTATO a su propia constante, sin elegirla ======================================
#
# QUÉ PROBLEMA MIDE. `docs/PHASE9_LACTATE_AND_PACO2.md` §4 dejó medido que **el signo de la respuesta del lactato a
# una reanimación completa lo decide `τ_L`**, una constante declarada `CANDIDATE` y **sin valor elegido**, y que el
# perfil comprometido corre en **60**, que **no es ninguna de las tres posiciones de su propia banda** (`TD-701`).
# De modo que el lactato que el laboratorio enseña es el de un punto que su banda no contempla, y quien juega con el
# entorno no tiene cómo saberlo.
#
# QUÉ HACE, Y QUÉ NO. Repite **esta misma corrida** en las posiciones que la banda **declara** —el inferior, el
# medio y el superior— y en el punto **canónico** en el que el perfil corre, y devuelve la serie de lactato de cada
# una. Las cuatro posiciones se **leen** de `clinical_core.calibration.REGISTRY`: ninguna se escribe aquí. **No
# elige `τ_L`**, no propone un valor, no calibra nada y no cambia el perfil del adaptador registrado: construye uno
# por posición con `dataclasses.replace` y lo descarta. Es exactamente lo que el mandato pide cuando falta una
# magnitud fundamentada: análisis de sensibilidad y alternativas transparentes, con la dirección declarada.

#: La magnitud cuya banda se recorre. Una sola, nombrada: esta función no es un mando general de parámetros.
LACTATE_TAU = "lactate_clearance_tau_min"
LACTATE_SENSITIVITY_IS_NOT = (
    "none of these positions is chosen, proposed or approved: tau_L is declared CANDIDATE with no faculty value, and "
    "the committed profile runs at its canonical 60, which is not one of the three positions of its own declared "
    "band (TD-701). This reading says what the lactate WOULD do at each declared position, so that the number the "
    "lab shows can be read knowing that its direction is a consequence of an undecided constant, not of the patient.")


def lactate_sensitivity_from_runner(runner: ShadowPhysiologyRunner | None) -> dict:
    """La serie de lactato de esta corrida en cada posición DECLARADA de la banda de `τ_L`. Nunca lanza.

    Devuelve, por posición, el lactato de cada minuto y lo que importa clínicamente: si sube o baja respecto de la
    llegada, el primer minuto en que desciende y el primero en que queda por debajo de la cifra de llegada.
    """
    import dataclasses
    from clinical_core import calibration, integration
    out = {"record_type": "CANDIDATE_LAB_LACTATE_SENSITIVITY", "magnitude": LACTATE_TAU, "positions": {},
           "refused": None, "is_not": LACTATE_SENSITIVITY_IS_NOT, "decision": "GI-D4, open", "debt": "TD-701"}
    entry = dict(calibration.REGISTRY).get(LACTATE_TAU)
    if entry is None:
        out["refused"] = f"{LACTATE_TAU} is not declared in clinical_core.calibration.REGISTRY"
        return out
    band = {name: getattr(entry, name, None) for name in ("lower", "midpoint", "upper", "canonical")}
    out["band"] = {name: (None if value is None else float(value)) for name, value in band.items()}
    out["band_status"] = getattr(entry, "status", None)
    out["band_rationale"] = getattr(entry, "rationale", None)
    out["read_from"] = "clinical_core.calibration.REGISTRY['lactate_clearance_tau_min']: the band the repository "\
                       "already declares. No position is written here."
    captured = None if runner is None else runner.replay_input()
    if captured is None:
        out["refused"] = ACID_BASE_NO_RUN
        return out
    try:
        anchors, contributors, minutes, profile = integration.scenario_from_dict(captured.to_dict()["scenario"])
    except Exception as error:
        out["refused"] = f"{ACID_BASE_NO_RUN}: {type(error).__name__}"
        return out
    out["the_profile_runs_at"] = float(getattr(profile, LACTATE_TAU))
    out["and_that_is_in_the_band"] = out["the_profile_runs_at"] in {
        value for value in out["band"].values() if value is not None}
    for name, value in out["band"].items():
        if value is None:
            continue
        try:
            trajectory = integration.run(anchors, contributors, minutes,
                                         dataclasses.replace(profile, **{LACTATE_TAU: float(value)}))
            series = [float(item.lactate) for item in trajectory.derived()]
        except Exception as error:
            out["positions"][name] = {"tau_min": float(value), "refused": f"{type(error).__name__}: {error}"}
            continue
        arrival = series[0]
        first_fall = next((index for index in range(1, len(series)) if series[index] < series[index - 1]), None)
        first_below = next((index for index in range(1, len(series)) if series[index] < arrival), None)
        out["positions"][name] = {
            "tau_min": float(value), "series": series, "arrival": arrival, "last": series[-1],
            "change": series[-1] - arrival,
            "direction": "RISES" if series[-1] > arrival else ("FALLS" if series[-1] < arrival else "FLAT"),
            "first_minute_it_falls": first_fall, "first_minute_below_arrival": first_below,
            "distinct_values_at_one_decimal": len({round(value, 1) for value in series}),
            "is_the_position_the_profile_runs_at": float(value) == out["the_profile_runs_at"],
        }
    signs = {row.get("direction") for row in out["positions"].values() if row.get("direction")}
    out["the_sign_changes_across_the_band"] = len(signs) > 1
    out["signs"] = sorted(signs)
    out["the_number_a_resident_reads"] = {
        name: row.get("distinct_values_at_one_decimal") for name, row in out["positions"].items()}
    out["moves_at_one_decimal_in_any_position"] = any(
        (row.get("distinct_values_at_one_decimal") or 0) > 1 for row in out["positions"].values())
    out["second_axis"] = _arrival_excess_that_moves_the_lactate(anchors, contributors, minutes, profile)
    return out


#: El segundo eje, y el que de verdad decide si el campo se mueve: **cuánto del lactato de llegada declara el caso
#: que es reversible**. `lactate_baseline = lactate − arrival_lactate_excess`, y los dos casos declaran el exceso en
#: **cero**, de modo que el valor al que tiende el aclaramiento **es** la cifra de llegada y el lactato sólo puede
#: subir. Esto **no elige** un exceso: **mide** cuál sería el más pequeño que haría moverse el número que el
#: residente lee, que es la cifra que la decisión docente abierta tendría que conceder para que el campo sirva.
ARRIVAL_EXCESS_FIELD = "arrival_lactate_excess"
#: El extremo superior de la búsqueda **no es un número elegido**: es la propia cifra de llegada del caso. El núcleo
#: rechaza por encima («the clearable arrival lactate is between 0 and the arrival lactate»), que es la cota
#: estructural, y por debajo de ella no hay nada que decidir.
ARRIVAL_EXCESS_STEPS = 24
#: La fuente con la que el núcleo admite un parámetro de caso que no es el neutro. Se declara **sonda**, que es lo
#: que es: sin declararla, el núcleo la rechaza, y hace bien.
ARRIVAL_EXCESS_PROBE_SOURCE = "synthetic_probe"


def _arrival_excess_that_moves_the_lactate(anchors, contributors, minutes, profile) -> dict:
    """El exceso de llegada más pequeño con el que el lactato cambia a UN decimal dentro de este encuentro.

    Por bisección sobre el propio núcleo, sin reimplementar nada y sin proponer ningún valor. `None` cuando ni el
    extremo superior de la búsqueda lo mueve: entonces lo que falta no es este eje.
    """
    import dataclasses
    from clinical_core import integration
    # `TD-905` (2026-12-31): se LEE el campo, sin valor de reserva. Un `0.0` de reserva inventaba una magnitud donde
    # el ancla no la tuviera --justo lo que `test_runtime_shadow_ensemble` prohíbe--, y medido sobre los 15 casos de
    # los 6 adaptadores ninguno carece del campo, así que la reserva era código muerto: quitarla no cambia ninguna
    # cifra de ningún paciente y, si un ancla llegara sin el campo, ahora se nota en vez de leerse como cero.
    out = {"field": ARRIVAL_EXCESS_FIELD, "declared_by_the_case": float(getattr(anchors, ARRIVAL_EXCESS_FIELD)),
           "smallest_that_moves_the_number": None, "refused": None,
           "why_it_matters": ("the clearance tends to the arrival lactate LESS the share the case declares can "
                              "clear; with that share at zero the baseline IS the arrival figure, so the lactate "
                              "can only rise. What part of a patient's arrival lactate is reversible is an open "
                              "faculty decision, and nothing is chosen here"),
           "is_not": "not a proposal and not a calibration: a measurement of what the open decision would have to "
                     "grant for this field to move at the decimal a resident reads",
           "probe_source": ARRIVAL_EXCESS_PROBE_SOURCE,
           "the_probe_declares_itself": ("the core refuses a case parameter that is not the neutral value and names "
                                         "no source; this probe declares itself a synthetic_probe, so it can never "
                                         "be mistaken for something the case states")}

    def probe(excess: float):
        """Las mismas anclas con el exceso puesto y su fuente DECLARADA como sonda sintética.

        El núcleo rechaza un parámetro de caso que no sea el neutro y no nombre su fuente, y hace bien: una sonda
        que no se declara sonda sería indistinguible de una declaración del caso. Es el mecanismo que el propio
        núcleo publica para esto (`DECLARED_SOURCES`), no un rodeo.
        """
        from clinical_core.state import FrozenRecord
        declared = dict(getattr(anchors, "declared", {}) or {})
        declared[ARRIVAL_EXCESS_FIELD] = ARRIVAL_EXCESS_PROBE_SOURCE
        return dataclasses.replace(anchors, declared=FrozenRecord(declared),
                                   **{ARRIVAL_EXCESS_FIELD: float(excess)})

    def moves(excess: float) -> bool | None:
        try:
            trajectory = integration.run(probe(excess), contributors, minutes, profile)
        except Exception:
            return None
        return len({round(float(item.lactate), 1) for item in trajectory.derived()}) > 1

    # La cota de arriba es la cifra de llegada del caso: el núcleo no admite más, y es lo máximo que la decisión
    # podría conceder. Leída del caso, no escrita aquí.
    low, high = 0.0, float(getattr(anchors, "lactate") or 0.0)   # `TD-905`: sin valor de reserva, por lo mismo
    out["searched"] = [low, high]
    out["search_top_is"] = "the case's own arrival lactate: the core refuses a clearable share above it"
    if high <= low:
        out["refused"] = "the case declares no arrival lactate to be clearable from"
        return out
    if moves(high) is not True:
        out["refused"] = "not even the top of the search moves the number: this axis is not what is missing"
        return out
    if moves(low) is True:
        out["smallest_that_moves_the_number"] = float(low)
        return out
    for _ in range(ARRIVAL_EXCESS_STEPS):
        middle = (low + high) / 2.0
        if moves(middle) is True:
            high = middle
        else:
            low = middle
    out["smallest_that_moves_the_number"] = round(high, 4)
    out["and_the_case_declares"] = out["declared_by_the_case"]
    return out


# == P11-06: el EFECTO del CONTROL DEFINITIVO DE LA FUENTE, contra el MISMO curso sin él =========================
#
# QUÉ PROBLEMA MIDE. P11-03 llevó al laboratorio el **registro** del control de la fuente —cuándo ocurrió, qué parte
# de la fuente queda, cuánto se perdía por minuto antes y después—, porque ningún observable derivado lo publica.
# Lo que ese registro **no** dice es lo que el mandato del 2026-12-29 pide: **qué cambió en el paciente** cuando el
# control ocurrió. Dentro de una sola corrida no se puede saber: la pendiente de la presión alrededor del minuto del
# control lleva dentro la reanimación que corría a la vez, y atribuírsela al control sería inventar.
#
# QUÉ HACE. Repite **el mismo insumo capturado**, por la **misma** primitiva única, con el contribuidor de la
# hemostasia endoscópica **quitado** de la lista, y compara las dos corridas minuto a minuto. Es exactamente la
# referencia que el cierre de la etapa 5 declaró para medir el control —«el desenlace fallido en el mismo minuto,
# que comparte exactamente la misma reanimación»—, con la misma llegada, el mismo perfil, las mismas órdenes y los
# mismos minutos. No se construye ningún curso: se **quita una intervención** de un insumo ya capturado.
#
# POR QUÉ ESTO NO ES UN MODELO DEL CURSO NO CONTROLADO. Está **medido** que no lo es: el curso contrafactual
# reproduce, hasta el último dígito, el que produce el mismo encuentro jugado sin la interconsulta de
# gastroenterología (`test_candidate_lab_source_effect.py`). No es una aproximación del curso sin control: **es** ese
# curso.
#
# QUÉ NO ES. No es un segundo motor —toda la fisiología sale de `clinical_core.integration.run` por la primitiva
# única—, no elige ni calibra ninguna magnitud, no toca el perfil ni las anclas del adaptador registrado, no escribe
# en ningún estado, no concede autoridad y no es visible para ningún residente. **No** es, tampoco, ninguno de los
# cinco desenlaces del procedimiento: esos viven detrás de su propia compuerta y esta lectura no la nombra.

#: Las cantidades planas que se comparan, con su nombre tal como cada motor ya lo publica. Las de `derived` son las
#: del núcleo (`clinical_core.derived.Derived`), y las de estado son las que esta capa ya publica por minuto
#: (P11-01). Ninguna se renombra y ninguna se calcula aquí.
EFFECT_DERIVED = ("sbp", "dbp", "map", "monitor_rate_bpm", "spo2", "respiratory_rate", "crt_s", "lactate",
                  "consciousness_level")
#: Lo que un efecto **no** es, dentro del propio dato, para que no se pueda leer la lectura sin leer esto. La
#: frontera de desarrollo va copiada literalmente del registro ya publicado.
SOURCE_CONTROL_EFFECT_IS_NOT = (
    "controlling the source never means the patient is cured, the bleeding is over, the management is complete or "
    "the discharge is safe. This reading is a DIFFERENCE between two courses of the same captured input, one with "
    "the endoscopic haemostasis and one without it: it says what separated, not that anything was resolved. "
    "Nothing here is chosen, calibrated, approved or authoritative, and no resident sees it.")
#: El contrafactual **no** es el desenlace fallido de los cinco: en la contabilidad de la sangre del núcleo los dos
#: dejan la fracción en 1,0 y son indistinguibles, pero clínicamente no son lo mismo y esta capa no los confunde.
SOURCE_CONTROL_NOT_THE_FAILED_OUTCOME = (
    "the counterfactual is the same resuscitation WITHOUT the haemostasis signal. In the core's blood accounting it "
    "is indistinguishable from a haemostasis that achieved nothing -- the declared FAILED outcome leaves the share "
    "at 1.0 too -- but a procedure that never happened and a procedure that failed are not the same clinical thing, "
    "and this reading does not claim to show the FAILED outcome. The five declared outcomes live behind their own "
    "gate, which this layer neither names nor reads.")
SOURCE_CONTROL_NO_RUN = "THE_RUN_COULD_NOT_BE_REPLAYED"
SOURCE_CONTROL_NEVER_HAPPENED = "THE_SOURCE_WAS_NEVER_CONTROLLED_IN_THIS_RUN"
SOURCE_CONTROL_NOT_REMOVED = "THE_HAEMOSTASIS_COULD_NOT_BE_REMOVED_FROM_THE_CAPTURED_INPUT"


def _source_control_contributor_type() -> str:
    """El nombre del contribuidor que lleva la hemostasia. **Leído del núcleo**, nunca escrito aquí."""
    from clinical_core.logistics import EndoscopicHemostasis
    return str(EndoscopicHemostasis.type_name)


def _effect_number(value: Any) -> float | int | None:
    """Como `_channel_number`, pero un entero sigue siendo un entero: el nivel de consciencia es 0-3, no 0,0-3,0.

    El panel del laboratorio enseña ese nivel tal como el núcleo lo publica, y convertirlo a decimal aquí haría que
    la misma cantidad se leyera distinta en dos sitios del mismo laboratorio.
    """
    if isinstance(value, bool):
        return None
    return int(value) if isinstance(value, int) else _channel_number(value)


def _effect_course(trajectory) -> dict:
    """Minuto -> las cantidades planas de esa corrida, derivadas y de estado, con claves con punto."""
    derived = {int(item.minute): item for item in trajectory.derived()}
    out: dict = {}
    for index, state in enumerate(trajectory.states):
        row: dict = {}
        item = derived.get(int(index))
        for name in EFFECT_DERIVED:
            row[name] = None if item is None else _effect_number(getattr(item, name, None))
        channels = _channels_of_state(state)
        for name in STATE_CHANNELS:
            row[name] = channels.get(name)
        for name in BLOOD_LEDGER_FIELDS:
            row[f"blood.{name}"] = (channels.get("blood") or {}).get(name)
        for name in AUXILIARY_FIELDS:
            row[f"aux.{name}"] = (channels.get("aux") or {}).get(name)
        for module, record in sorted((channels.get("disease") or {}).items()):
            for field, value in sorted(dict(record or {}).items()):
                row[f"disease.{module}.{field}"] = _effect_number(value)
        out[int(index)] = row
    return out


def _slope(course: Mapping, name: str, first: int, last: int):
    """La pendiente por minuto de una cantidad entre dos minutos. Menos de dos puntos -> `None`, nunca una cifra."""
    if last - first < 1:
        return None
    start, end = (course.get(first) or {}).get(name), (course.get(last) or {}).get(name)
    if start is None or end is None:
        return None
    return round((float(end) - float(start)) / (last - first), 6)


def source_control_effect_from_runner(runner: ShadowPhysiologyRunner | None) -> dict:
    """Qué separó al paciente de su propio curso sin el control de la fuente. Nunca lanza; falla cerrado y lo dice.

    Devuelve, cantidad por cantidad, el valor con el control y el valor sin él, la diferencia en el último minuto,
    la mayor diferencia de toda la corrida y el minuto en que ocurre, y si la cantidad llega a separarse alguna vez.
    El redondeo con el que un residente la leería **no se aplica aquí**: lo pone quien presenta, que es donde está
    declarado.
    """
    from clinical_core import integration
    out = {"record_type": "CANDIDATE_LAB_SOURCE_CONTROL_EFFECT", "controlled_at": None, "quantities": {},
           "refused": None, "is_not": SOURCE_CONTROL_EFFECT_IS_NOT,
           "is_not_the_failed_outcome": SOURCE_CONTROL_NOT_THE_FAILED_OUTCOME,
           "counterfactual": ("the SAME captured input, replayed by the SAME single primitive with the "
                             "endoscopic-haemostasis contributor removed: same arrival, same profile, same orders, "
                             "same minutes. Nothing is constructed; one intervention is taken away.")}
    captured = None if runner is None else runner.replay_input()
    if captured is None:
        out["refused"] = SOURCE_CONTROL_NO_RUN
        return out
    try:
        scenario = dict(captured.to_dict()["scenario"])
        contributors = [dict(item) for item in scenario["contributors"]]
    except Exception as error:
        out["refused"] = f"{SOURCE_CONTROL_NO_RUN}: {type(error).__name__}"
        return out
    try:
        hemostasis = _source_control_contributor_type()
    except Exception as error:
        out["refused"] = f"{SOURCE_CONTROL_NOT_REMOVED}: {type(error).__name__}"
        return out
    out["the_control_contributor"] = hemostasis
    kept = [item for item in contributors if str(item.get("type")) != hemostasis]
    removed = [item for item in contributors if str(item.get("type")) == hemostasis]
    if not removed:
        out["refused"] = SOURCE_CONTROL_NEVER_HAPPENED
        out["why"] = ("no endoscopic haemostasis was mirrored into this run, so there is no control whose effect "
                      "could be read: the legacy rule performs the procedure only once gastroenterology has been "
                      "consulted and the patient is resuscitated, and the lab does not invent it")
        return out
    out["removed_from_the_counterfactual"] = removed
    out["completes_at_minute"] = sorted(int(item.get("completes_at_minute"))
                                        for item in removed if item.get("completes_at_minute") is not None) or None
    try:
        with_control, _anchors, _profile = _replay_trajectory(scenario)
        without_control, _anchors2, _profile2 = _replay_trajectory({**scenario, "contributors": kept})
    except Exception as error:
        out["refused"] = f"{SOURCE_CONTROL_NO_RUN}: {type(error).__name__}: {error}"
        return out
    treated, untreated = _effect_course(with_control), _effect_course(without_control)
    minutes = sorted(set(treated) & set(untreated))
    if not minutes:
        out["refused"] = SOURCE_CONTROL_NO_RUN
        return out
    first, last = minutes[0], minutes[-1]
    controlled = next((minute for minute in minutes
                       if any(str(name).endswith(".controlled_at") and value is not None
                              for name, value in (treated.get(minute) or {}).items())), None)
    out["controlled_at"] = controlled
    differ = [minute for minute in minutes if treated[minute] != untreated[minute]]
    out["first_minute_they_differ"] = differ[0] if differ else None
    out["identical_before_the_control"] = (controlled is None or
                                           all(treated[minute] == untreated[minute]
                                               for minute in minutes if minute < controlled))
    out["minutes"] = [first, last]
    names = sorted(set(treated[last]) | set(untreated[last]))
    for name in names:
        series = [(minute, (treated[minute] or {}).get(name), (untreated[minute] or {}).get(name))
                  for minute in minutes]
        gaps = [(minute, abs(float(a) - float(b))) for minute, a, b in series if a is not None and b is not None]
        worst = max(gaps, key=lambda item: item[1]) if gaps else None
        if worst is not None and worst[1] == 0.0:
            worst = None                       # ninguna diferencia: no hay «mayor diferencia» que nombrar
        # La separación se decide por DESIGUALDAD de los valores, no por una resta: una cantidad que en un brazo no
        # tiene valor y en el otro sí (el minuto del control, que sin control no existe) **sí** separa, y una resta
        # de `None` la habría dejado callada.
        apart = [minute for minute, a, b in series if a != b]
        a_last, b_last = treated[last].get(name), untreated[last].get(name)
        out["quantities"][name] = {
            "with_the_control_at_the_last_minute": a_last,
            "without_the_control_at_the_last_minute": b_last,
            "with_the_control_at_the_control_minute": (None if controlled is None
                                                       else (treated.get(controlled) or {}).get(name)),
            "difference_at_the_last_minute": (None if a_last is None or b_last is None
                                              else round(float(a_last) - float(b_last), 6)),
            "largest_absolute_difference": (None if worst is None else round(worst[1], 6)),
            "minute_of_the_largest_difference": (None if worst is None else worst[0]),
            "separates": bool(apart),
            "first_minute_this_quantity_separates": (apart[0] if apart else None),
            "one_side_has_no_value": any((a is None) != (b is None) for _minute, a, b in series),
            "per_minute_before_the_control": (None if controlled is None else _slope(treated, name, first, controlled)),
            "per_minute_after_the_control": (None if controlled is None else _slope(treated, name, controlled, last)),
        }
    shed_with = (treated[last] or {}).get("blood.shed_ml")
    shed_without = (untreated[last] or {}).get("blood.shed_ml")
    out["blood_not_shed_ml"] = (None if shed_with is None or shed_without is None
                                else round(float(shed_without) - float(shed_with), 6))
    volume = (out["quantities"].get("V") or {}).get("difference_at_the_last_minute")
    out["the_volume_identity"] = {
        "difference_in_the_volume_channel_ml": volume,
        "blood_not_shed_ml": out["blood_not_shed_ml"],
        "holds": (volume is not None and out["blood_not_shed_ml"] is not None
                  and abs(float(volume) - float(out["blood_not_shed_ml"])) < 1e-6),
        "why": ("the core's own blood accounting: whole blood that is not shed stays in the circulating volume, so "
                "the volume channel must separate by exactly the blood not shed. It is a check of the reading, "
                "not a quantity chosen here"),
    }
    out["quantities_that_separate"] = sorted(name for name, row in out["quantities"].items() if row["separates"])
    out["quantities_that_do_not"] = sorted(name for name, row in out["quantities"].items() if not row["separates"])
    return out


def family_matrix(point: str = COMMITTED) -> dict:
    """Which families can replay offline and which may run live, computed, never asserted."""
    from clinical_core import integration
    matrix = {}
    for family, adapter in sorted(ADAPTERS.items()):
        rows = {}
        for case in adapter.cases:
            runner = ShadowPhysiologyRunner.open(family, case, point=point)
            if runner is None:
                rows[case] = {"offline_replay": False, "why": "no adapter"}
                continue
            ok = runner.advance(10)
            rows[case] = {
                "offline_replay": bool(ok and runner.results),
                "live_shadow": bool(adapter.live),
                "failures": [item.classification for item in runner.failures],
                "treatments_mapped": list(adapter.maps),
                "treatment_gaps": sorted(adapter.gaps_declared),
                "snapshot": runner.snapshot_.id if runner.snapshot_ else None,
            }
        matrix[family] = rows
    return matrix


# -- P3-6: the region-aware ensemble -------------------------------------------------------------------------

#: The observables an envelope is built for: the ones the legacy engine also shows.
ENVELOPE_VARIABLES = ("sbp", "dbp", "map", "pulse_rate_bpm", "spo2", "respiratory_rate", "crt_s", "lactate")
WITHIN = "LEGACY_WITHIN_COMMON_REGION"
OUTSIDE = "LEGACY_OUTSIDE_COMMON_REGION"
REGION_DISABLED = "COMMON_REGION_DISABLED"


@dataclass(frozen=True)
class ShadowEnsembleResult:
    """One encounter run against several named witnesses, with the envelope they span."""

    case_id: str
    family: str
    points: tuple
    runs: Mapping[str, Any]
    envelope: Mapping[str, Any]
    snapshots: tuple

    def to_dict(self) -> dict:
        return {"case_id": self.case_id, "family": self.family, "points": list(self.points),
                "snapshots": [dict(item) for item in self.snapshots],
                "envelope": {name: {str(minute): list(values) for minute, values in rows.items()}
                             for name, rows in self.envelope.items()}}


def ensemble(family: str, case_id: str, minutes: int, *, points: Sequence[str] = POINTS,
             mirrored: Sequence = (), state: Mapping | None = None) -> ShadowEnsembleResult:
    """Run named, certified witnesses only. No cartesian product and no invented point.

    The resident actions are applied once by the legacy engine and mirrored once here: the ensemble repeats
    the *execution*, never the actions.
    """
    asked = tuple(dict.fromkeys(point for point in points if point in POINTS + (COMMITTED,)))
    if not asked:
        raise ValueError("an ensemble runs named, certified witnesses")
    if len(asked) > 4:
        raise ValueError("an ensemble runs at most four named witnesses (no parameter matrix)")
    runs, snapshots = {}, []
    for point in asked:
        runner = ShadowPhysiologyRunner.open(family, case_id, point=point, state=state)
        if runner is None:
            continue
        runner.mirror(mirrored)
        runner.advance(minutes, state=state)
        runs[point] = runner
        if runner.snapshot_ is not None:
            snapshots.append(runner.snapshot_.to_dict())
    envelope = {}
    for name in ENVELOPE_VARIABLES:
        rows = {}
        for minute in range(1, minutes + 1):
            values = [item.derived.get(name) for runner in runs.values() for item in runner.results
                      if item.minute == minute]
            numeric = [value for value in values if isinstance(value, (int, float))
                       and not isinstance(value, bool)]
            if numeric:
                rows[minute] = (min(numeric), max(numeric), _structural(runs, name, minute))
        envelope[name] = rows
    return ShadowEnsembleResult(case_id, family, asked, runs, envelope, tuple(snapshots))


def _structural(runs: Mapping[str, Any], name: str, minute: int):
    """The structural witness: the midpoint run, or the committed one where a family reads no band."""
    for point in ("midpoint", COMMITTED):
        runner = runs.get(point)
        if runner is None:
            continue
        for item in runner.results:
            if item.minute == minute:
                return item.derived.get(name)
    return None


def legacy_against_region(legacy: Mapping, result: ShadowEnsembleResult, minute: int) -> dict:
    """Where the legacy value sits with respect to the span of the NAMED witnesses of this run.

    Two cautions, and both are in the reading, not in a footnote:

    - ``LEGACY_WITHIN_COMMON_REGION`` is conservative and safe: the witnesses are corners of a declared
      region, so the true region is at least as wide and a value inside the witnesses' span is inside it.
    - ``LEGACY_OUTSIDE_COMMON_REGION`` is NOT the same statement. The span is the min/max of at most four
      named runs over a box of many magnitudes, so a value outside that span may still lie inside the
      declared region. Each reading therefore carries ``witnesses``, the number of runs it spans.

    And neither says the common core is right: the legacy engine is not clinical ground truth and no
    parameter in the region is approved.
    """
    pairs = {"sbp": "sbp", "dbp": "dbp", "map": "map", "hr": "pulse_rate_bpm", "spo2": "spo2",
             "respiratory_rate": "respiratory_rate", "crt": "crt_s"}
    out = {}
    for legacy_name, core_name in pairs.items():
        band = (result.envelope.get(core_name) or {}).get(minute)
        value = legacy.get(legacy_name)
        if band is None or value is None:
            out[legacy_name] = {"status": NOT_COMPARABLE}
            continue
        low, high, structural = band
        # A band of width zero is not a region, whatever the family or the variable: where the witnesses
        # coincide -- a held magnitude, or an observable none of them moves -- saying "the legacy value is
        # outside the common region" would dress a point as a region.
        if low == high and len(result.points) > 1:
            status = REGION_DISABLED
        elif low <= float(value) <= high:
            status = WITHIN
        else:
            status = OUTSIDE
        out[legacy_name] = {"status": status, "legacy": value, "region": [low, high],
                            "structural": structural, "witnesses": len(result.points)}
    return out


# -- P3-140: the live region ensemble ------------------------------------------------------------------------

#: The readings an ensemble's derived view spans. A view, computed from the witnesses; never a trajectory.
ENSEMBLE_VIEW = ("respiratory_rate", "spo2", "delivery_rel")
ENSEMBLE_POLICY = ("every witness is kept as its own trajectory; none is selected, preferred or averaged; "
                   "the session's own run is the committed profile, where the link is not declared")


@dataclass
class RegionEnsemble:
    """One live encounter run against EVERY witness of a declared development region, beside the session.

    Each witness is its own ``ShadowPhysiologyRunner``, opened on the same arrival, fed the same mirrored
    actions and advanced to the same minute, through the one execution primitive. Two witnesses differ in
    the single profile field the region is about and in nothing else. The witnesses are never combined into
    one patient: the only derived reading is ``view``, a per-minute minimum and maximum beside the
    individual values, and it exists only where every witness has that minute.

    Research and development only, like everything in this layer: it reads copies, owns no runtime state,
    and nothing it produces is written to the patient, the ledger, the score or the resident's trace.
    """

    family: str
    case_id: str
    parameter: str
    runners: dict
    #: The region's declaration (P3-174): what the witnesses set, what each declares, and what the record says of it.
    declaration: Any = None
    _drained: dict = field(default_factory=dict)
    #: Why no witness runs, when none does. Reported once as a failure and kept in the record.
    refused: str | None = None
    _refusal_reported: bool = False

    @classmethod
    def open(cls, family: str, case_id: str, *, state: Mapping | None = None,
             scenario_id: str | None = None, adapter: RuntimeFamilyAdapter | None = None) -> "RegionEnsemble | None":
        """The ensemble of this family's registered adapter, or None when it declares no live region.

        Fail closed on the core's lineage. The parameter a witness sets exists only in a certified
        successor of the Phase-2 closure, so the ensemble runs only while the live core IS a certified
        member of the lineage; otherwise no witness opens and the reason is recorded. A lineage that cannot
        be evaluated is a refusal too.
        """
        if adapter is None:
            adapter = adapter_for(family)
        elif adapter.family != str(family or ""):
            return None
        witnesses = {} if adapter is None else adapter.region_witnesses()
        if not witnesses:
            return None
        declaration = adapter.region_declaration()
        try:
            import runtime_shadow_evidence as evidence     # it imports this module: resolved at call time
            certified = evidence.core_lineage_ok()
            why = None if certified else (evidence.core_lineage_reason()
                                          or "the common core lineage could not be evaluated")
            if why is None and declaration.requires_core:
                active = evidence.core_lineage_verdict().get("active_core")
                if not rs.core_is_or_descends_from(active, declaration.requires_core):
                    why = (f"the parameter {declaration.parameter} exists only in {list(declaration.requires_core)} and their "
                           f"registered successors; the live core is {active}")
        except Exception as error:
            why = f"the common core lineage could not be evaluated: {type(error).__name__}"
        if why is not None:
            return cls(str(family), str(case_id), declaration.parameter, {}, declaration, refused=why)
        runners = {}
        for name, witness in witnesses.items():
            runner = ShadowPhysiologyRunner.open(family, case_id, state=state, adapter=witness,
                                                 scenario_id=(None if scenario_id is None
                                                              else f"{scenario_id}::{name}"))
            if runner is not None:
                runners[name] = runner
        return cls(str(family), str(case_id), declaration.parameter, runners, declaration)

    def advance(self, mirrored: Sequence, minute: int, state: Mapping | None = None) -> None:
        """Every witness to the same minute, on the same mirrored actions. Never raises: a witness that
        cannot run records why and stops; the others, and the encounter, go on."""
        for runner in self.runners.values():
            try:
                runner.mirror(mirrored)
                runner.advance(minute, state=state)
            except Exception as error:
                # P3-150: ``advance`` guards the core run itself; anything else that raises is THIS witness's
                # failure and nobody else's. Before this guard it left the loop, so the witnesses after it
                # did not run that turn and the failure was recorded against the session, not the witness.
                runner.failures.append(rs._failure(int(minute), "advance", error, UNEXPECTED))

    def new_failures(self) -> list:
        """The failures since the last call, each naming its witness. Nothing is repaired or replaced."""
        out = []
        if self.refused is not None and not self._refusal_reported:
            self._refusal_reported = True
            out.append(rs.ShadowFailure(0, "ensemble:lineage", "CoreLineageNotCertified", self.refused[:400],
                                        MAPPING_GAP))
        for name, runner in self.runners.items():
            seen = self._drained.get(name, 0)
            for item in runner.failures[seen:]:
                out.append(rs.ShadowFailure(item.minute, f"ensemble:{name}:{item.where}", item.exception,
                                            item.message, item.classification))
            self._drained[name] = len(runner.failures)
        return out

    def view(self) -> dict:
        """reading -> minute -> {"witnesses": {name: value}, "min": .., "max": ..}: a derived view.

        Only minutes EVERY witness has. No mean, no median and no representative value: a reader who wants
        a trajectory takes one witness, by name.
        """
        if not self.runners:
            return {}
        common = min(runner.minutes_done for runner in self.runners.values())
        out = {}
        for reading in (ENSEMBLE_VIEW if self.declaration is None else self.declaration.view):
            rows = {}
            for minute in range(1, common + 1):
                values = {}
                for name, runner in self.runners.items():
                    item = runner.results[minute - 1] if minute - 1 < len(runner.results) else None
                    value = None if item is None else item.derived.get(reading)
                    if isinstance(value, (int, float)) and not isinstance(value, bool):
                        values[name] = float(value)
                if len(values) == len(self.runners):
                    rows[minute] = {"witnesses": values, "min": min(values.values()),
                                    "max": max(values.values())}
            out[reading] = rows
        return out

    def record(self) -> dict:
        """The ensemble as an artifact: each witness whole, then the derived view. Never authority."""
        witnesses = {}
        for name, runner in self.runners.items():
            # A witness whose mapping fails outright cannot rebuild its artifact either. That is recorded as
            # what it is; it never takes the record of the other witnesses, or of the session, down with it.
            try:
                captured, artifact_error = runner.replay_input(), None
            except Exception as error:
                captured, artifact_error = None, f"{type(error).__name__}: {str(error)[:200]}"
            witnesses[name] = {
                "value": None if self.declaration is None else self.declaration.witnesses.get(name),
                "adapter": runner.adapter.version,
                "snapshot": runner.snapshot_.to_dict() if runner.snapshot_ else {},
                "minutes": self.minutes()[name],
                "failures": [vars(item) for item in runner.failures],
                "gaps": list(runner.gaps),
                "replay_input": None if captured is None else captured.to_dict(),
                "replay_digest": None if captured is None else captured.digest(),
                "artifact_error": artifact_error,
            }
        return {
            "runtime_authority": "legacy",
            "common_core_runtime_authority": rs.COMMON_CORE_RUNTIME_AUTHORITY,
            "resident_visible": False,
            "family": self.family, "case_id": self.case_id,
            "parameter": self.parameter,
            "classification": None if self.declaration is None else self.declaration.classification,
            **({} if self.declaration is None else dict(self.declaration.region)),
            "policy": ENSEMBLE_POLICY,
            "selected_witness": None,
            "refused": self.refused,
            "witnesses": witnesses,
            "complete": all(runner.anchors is not None and not runner.failures
                            for runner in self.runners.values()) and bool(self.runners),
            "view": {reading: {str(minute): row for minute, row in rows.items()}
                     for reading, rows in self.view().items()},
        }

    def minutes(self) -> dict:
        """witness -> its recorded minutes: the state digest AND the digest of the readings. With oxygen on,
        every witness reaches the same states and differs only in what it reads, so a check on states alone
        could not tell a witness from another, or from the committed run."""
        return {name: [{"minute": item.minute, "state_digest": item.state_digest,
                        "reading_digest": reading_digest(item.derived)} for item in runner.results]
                for name, runner in self.runners.items()}

    def replay(self) -> dict:
        """Each witness replayed from its OWN immutable artifact, through the one replay function; the same
        rows ``minutes`` gives, so the two are compared whole."""
        out = {}
        for name, runner in self.runners.items():
            try:
                replayed = replay_from_runner(runner)
            except Exception:
                # No artifact, no replay: an empty list, which can never be mistaken for the recorded minutes.
                out[name] = []
                continue
            out[name] = [{"minute": item["minute"], "state_digest": item["state_digest"],
                          "reading_digest": reading_digest(item["derived"])}
                         for item in replayed.get("results", []) if item["minute"] >= 1]
        return out

    def digests(self) -> dict:
        return {name: runner.digests() for name, runner in self.runners.items()}


# -- P3-148 to P3-150: what a faculty reader is shown of a shadow session --------------------------------------

#: What became of one action the engine executed, as the shadow sees it. Every mirrored action has exactly
#: one; UNACCOUNTED is the layer's own detector of a silent drop -- a supported action that produced neither
#: a contributor nor a declared gap -- and is reported as an internal error, never ignored.
BUILT = "BUILT"
SKIPPED_NO_PHYSIOLOGY = "SKIPPED_NO_PHYSIOLOGY"
DECLARED_GAP = "DECLARED_GAP"
APPLIED_AS_A_STOP = "APPLIED_AS_A_STOP"
UNACCOUNTED = "UNACCOUNTED"
#: Two rows that are not mirrored actions, kept in the same timeline so that nothing the run carries, and
#: nothing it does not, is missing from it. FROM_ENGINE_STATE: a contributor the mapping built from the
#: engine's own state and not from an order (GI haemostasis, read from when the engine performed it).
#: NOT_MIRRORED: an order the session did not mirror at all -- one the engine holds until a result and may
#: execute later, or one whose receipt could not be placed. The shadow run does NOT carry it, and says so.
FROM_ENGINE_STATE = "FROM_ENGINE_STATE"
NOT_MIRRORED = "NOT_MIRRORED"
#: P3-158: an order the engine is holding until a result arrives, or held and never ran (cancelled, or the
#: patient could no longer be treated). The ENGINE has not executed it, so the shadow carries nothing for it
#: and nothing is missing: it is in the timeline so that a reader sees it was asked for.
HELD_NOT_EXECUTED = "HELD_NOT_EXECUTED"
DISPOSITIONS = (BUILT, SKIPPED_NO_PHYSIOLOGY, DECLARED_GAP, APPLIED_AS_A_STOP, UNACCOUNTED, FROM_ENGINE_STATE,
                NOT_MIRRORED, HELD_NOT_EXECUTED)
#: The dispositions of a MIRRORED action. Every mirrored action has exactly one of these.
MIRRORED_DISPOSITIONS = DISPOSITIONS[:5]


def action_dispositions(adapter: RuntimeFamilyAdapter, mirrored: Sequence, state: Mapping | None = None) -> list:
    """One row per mirrored action: its order minute, what the mapping did with it, and when it takes effect.

    ``effective_minute`` is the first shadow minute whose state can carry the action: the minute after the
    engine executed it (or after its delivery starts, where the engine's own receipt says it starts later).
    It is None for an action that builds nothing. Nothing here decides anything: the mapping is the
    adapter's, called once, and this only reads what it returned.
    """
    from clinical_core import legacy_adapter
    try:
        built, gaps = adapter.interventions(list(mirrored), state)
    except Exception as error:
        return [{"shadow_order_id": event.order_id, "order_minute": int(event.minute), "kind": event.kind,
                 "order_id": event.ledger_order_id, "submission_id": event.submission_id,
                 "disposition": UNACCOUNTED, "effective_minute": None,
                 "why": f"the mapping could not be evaluated: {type(error).__name__}"} for event in mirrored]
    built_ids = {str(item.id) for item in built if hasattr(item, "id")}
    for item in built:
        # P3-431: ONE contributor may answer for several mirrored orders (an infusion whose rate was ordered more than once) and names
        # them itself; each of those orders is in the run, so none of them is reported as dropped.
        if hasattr(item, "carried_order_ids"):
            built_ids.update(str(order) for order in item.carried_order_ids)
    gap_of = {str(gap.get("order_id")): str(gap.get("why") or "") for gap in gaps}
    reversal = next((type(item).__name__ for item in built if type(item).__name__ == "NaloxoneReversal"), None)
    first_reversal = next((event.order_id for event in sorted(mirrored, key=lambda item: item.minute)
                           if event.kind == "naloxone"), None)
    rows = []
    for event in mirrored:
        why, disposition, effective = "", UNACCOUNTED, None
        receipt = dict(event.receipt or {})
        begins = receipt.get("delivery_starts_at_min")
        after = int(event.minute if begins is None else max(float(event.minute), float(begins))) + 1
        if event.order_id in gap_of:
            disposition, why = DECLARED_GAP, gap_of[event.order_id]
        elif event.kind in legacy_adapter.NOT_PHYSIOLOGICAL:
            disposition, why = SKIPPED_NO_PHYSIOLOGY, "this order type carries no physiology in the core"
        elif event.kind == "fluid" and dict(event.action or {}).get("operation") == "stop":
            disposition, effective = APPLIED_AS_A_STOP, int(event.minute) + 1
            why = "closes the crystalloid running before it"
        elif event.order_id in built_ids or (reversal and event.order_id == first_reversal):
            disposition, effective = BUILT, after
        else:
            why = ("a supported action produced neither a contributor nor a declared gap: reported, "
                   "never dropped in silence")
        rows.append({"shadow_order_id": event.order_id, "order_minute": int(event.minute), "kind": event.kind,
                     "order_id": event.ledger_order_id, "submission_id": event.submission_id,
                     "disposition": disposition, "effective_minute": effective, "why": why})
    mirrored_ids = {event.order_id for event in mirrored}
    for item in built:
        # A contributor that no mirrored order explains: built from the engine's own state. It is in the run,
        # so it is in the timeline.
        if hasattr(item, "id") and str(item.id) not in mirrored_ids and type(item).__name__ != reversal:
            rows.append({"shadow_order_id": str(item.id), "order_minute": None, "kind": type(item).__name__,
                         "order_id": None, "submission_id": None, "disposition": FROM_ENGINE_STATE,
                         "effective_minute": None,
                         "why": "built from the engine's own state, not from a mirrored order"})
    return rows


# -- A2-006: the terminal boundary between the two engines --------------------------------------------------------

TERMINAL_AGREEMENT = "TERMINAL_AGREEMENT"
LEGACY_TERMINAL_CORE_ACTIVE = "LEGACY_TERMINAL_CORE_ACTIVE"
CORE_TERMINAL_LEGACY_ACTIVE = "CORE_TERMINAL_LEGACY_ACTIVE"
BOTH_ACTIVE = "BOTH_ACTIVE"
TERMINAL_NOT_COMPARABLE = "TERMINAL_NOT_COMPARABLE"
TERMINAL_BOUNDARY_STATES = (TERMINAL_AGREEMENT, LEGACY_TERMINAL_CORE_ACTIVE, CORE_TERMINAL_LEGACY_ACTIVE,
                            BOTH_ACTIVE, TERMINAL_NOT_COMPARABLE)
#: A physiological predicate the core's own reading settles, or the fact that nothing declared settles it.
PREDICATE_TRUE, PREDICATE_NOT_DETERMINED = "TRUE", "NOT_DETERMINED"
TERMINAL_WHY = {
    TERMINAL_AGREEMENT: "both engines hold a terminal patient",
    LEGACY_TERMINAL_CORE_ACTIVE: "the legacy engine ended the patient by its own family rule; the common-core "
                                 "run has met no terminal rule of its own (whether a collapse rule is declared "
                                 "is stated beside this; the core has no respiratory-failure state), so it is "
                                 "still active. A declared boundary, not an agreement",
    CORE_TERMINAL_LEGACY_ACTIVE: "the common-core run lost its pulse while the legacy patient is active",
    BOTH_ACTIVE: "neither engine holds a terminal patient",
    TERMINAL_NOT_COMPARABLE: "there is no common-core minute, or no legacy reading, to compare",
}


#: P3-178: where each Amendment-2 witness stands on collapse beside the legacy engine's terminality. PHYSIOLOGICAL STATE ONLY:
#: none of these decides, ends or alters an encounter, and a witness is never selected.
COLLAPSE_ESTABLISHED_LEGACY_ACTIVE = "COLLAPSE_ESTABLISHED_LEGACY_ACTIVE"
COLLAPSE_IMPENDING_LEGACY_ACTIVE = "COLLAPSE_IMPENDING_LEGACY_ACTIVE"
NO_COLLAPSE_LEGACY_ACTIVE = "NO_COLLAPSE_LEGACY_ACTIVE"
LEGACY_TERMINAL_COLLAPSE_ESTABLISHED = "LEGACY_TERMINAL_COLLAPSE_ESTABLISHED"
LEGACY_TERMINAL_WITHOUT_ESTABLISHED_COLLAPSE = "LEGACY_TERMINAL_WITHOUT_ESTABLISHED_COLLAPSE"
WITNESS_NOT_COMPARABLE = "WITNESS_NOT_COMPARABLE"
WITNESS_COLLAPSE_STATES = (COLLAPSE_ESTABLISHED_LEGACY_ACTIVE, COLLAPSE_IMPENDING_LEGACY_ACTIVE, NO_COLLAPSE_LEGACY_ACTIVE,
                           LEGACY_TERMINAL_COLLAPSE_ESTABLISHED, LEGACY_TERMINAL_WITHOUT_ESTABLISHED_COLLAPSE,
                           WITNESS_NOT_COMPARABLE)
AMENDMENT_2_BOUNDARY_NOTE = ("PHYSIOLOGICAL STATE ONLY (faculty 2026-11-11): an established collapse in a witness does not end, "
                             "block or alter the encounter, which the legacy engine alone decides; no witness is selected")


def _amendment_2_boundary(legacy_terminal: bool | None, witnesses: Mapping) -> dict | None:
    """Per witness: its collapse and category at its last minute, and the explicit state it stands in beside the legacy engine.

    None when no witness carries the Amendment-2 channels (every family but GI): the block is then absent and a trace is what
    it always was. A witness with no reading, or a legacy record that is not a reading, is NOT_COMPARABLE and says so."""
    shown = {}
    for name, channels in sorted(dict(witnesses).items()):
        if not isinstance(channels, Mapping) or "collapse_state_index" not in channels:
            continue
        index, category = channels.get("collapse_state_index"), channels.get("category_index")
        pulse = channels.get("pulse_present") if isinstance(channels.get("pulse_present"), bool) else None
        established = (isinstance(index, int) and index >= 2) or pulse is False
        if legacy_terminal is None or not isinstance(index, int) or isinstance(index, bool):
            state = WITNESS_NOT_COMPARABLE
        elif legacy_terminal:
            state = LEGACY_TERMINAL_COLLAPSE_ESTABLISHED if established else LEGACY_TERMINAL_WITHOUT_ESTABLISHED_COLLAPSE
        elif established:
            state = COLLAPSE_ESTABLISHED_LEGACY_ACTIVE
        elif index == 1:
            state = COLLAPSE_IMPENDING_LEGACY_ACTIVE
        else:
            state = NO_COLLAPSE_LEGACY_ACTIVE
        shown[name] = {"state": state, "collapse_state_index": index, "category_index": category, "pulse_present": pulse,
                       "consciousness_source": "AMENDMENT_2_MECHANISTIC_COMPOSITE_DEVELOPMENT_WITNESS"}
    if not shown:
        return None
    return {"note": AMENDMENT_2_BOUNDARY_NOTE, "witnesses": shown}


def terminal_boundary(legacy: Mapping | None, channels: Mapping | None, collapse_rule_declared,
                      witnesses: Mapping | None = None) -> dict:
    """Where the two engines stand on terminality at the last observed minute, and why. Decides nothing.

    The legacy side is the engine's own record of an arrest or a fibrillation. The core side is the run's
    own reading: a pulse or none. The three physiological predicates say only what that reading settles
    WITHOUT a threshold -- no pulse is a circulatory arrest, a respiratory rate of exactly zero with a pulse
    is absent ventilation, the top consciousness level is severe impairment -- and ``NOT_DETERMINED`` everywhere a magnitude nobody has approved would be needed. It is
    what makes "terminal in one engine, active in the other" an explicit state of the trace instead of
    something a reader has to notice.
    """
    known = isinstance(legacy, Mapping)
    legacy_minutes = []
    for name in ("arrest_at", "vf_at"):
        value = legacy.get(name) if known else None
        if value is None:
            continue
        if isinstance(value, bool) or not isinstance(value, int):
            known, legacy_minutes = False, []           # a legacy record that is not minutes is not a reading
            break
        legacy_minutes.append(value)
    pulse = None if not isinstance(channels, Mapping) else channels.get("pulse_present")
    pulse = pulse if isinstance(pulse, bool) else None
    if not known or pulse is None:
        state = TERMINAL_NOT_COMPARABLE
    elif legacy_minutes and pulse is False:
        state = TERMINAL_AGREEMENT
    elif legacy_minutes:
        state = LEGACY_TERMINAL_CORE_ACTIVE
    elif pulse is False:
        state = CORE_TERMINAL_LEGACY_ACTIVE
    else:
        state = BOTH_ACTIVE
    rate = None if not isinstance(channels, Mapping) else channels.get("respiratory_rate")
    level = None if not isinstance(channels, Mapping) else channels.get("consciousness_level")
    no_breath = pulse is True and isinstance(rate, (int, float)) and not isinstance(rate, bool) and rate == 0
    top_level = pulse is not None and isinstance(level, int) and not isinstance(level, bool) and level == 3
    boundary = {
        "state": state, "why": TERMINAL_WHY[state],
        "legacy": {"terminal": bool(legacy_minutes) if known else None,
                   "minute": min(legacy_minutes) if legacy_minutes else None,
                   "arrest_at": (legacy or {}).get("arrest_at") if known else None,
                   "vf_at": (legacy or {}).get("vf_at") if known else None},
        "core": {"pulse_present": pulse,
                 "collapse_rule_declared": None if collapse_rule_declared is None else bool(collapse_rule_declared),
                 "predicates": {
                     "circulatory_arrest": PREDICATE_TRUE if pulse is False else PREDICATE_NOT_DETERMINED,
                     "respiratory_failure": PREDICATE_TRUE if no_breath else PREDICATE_NOT_DETERMINED,
                     "severe_consciousness_impairment": (PREDICATE_TRUE if top_level
                                                         else PREDICATE_NOT_DETERMINED)},
                 "consciousness_source": "ADOPTED_LEGACY_LADDER_NOT_A_MECHANISM"},
        "decides_the_encounter": "legacy",
    }
    beside = _amendment_2_boundary((bool(legacy_minutes) if known else None), witnesses or {})
    if beside is not None:
        boundary["amendment_2"] = beside
    return boundary


def held_rows(held: Sequence, rows: Sequence) -> list:
    """The held orders in the timeline. A held order the engine ran is already a mirrored row, dated at the
    minute it REALLY ran: that row is told when the order was placed and what it waited for. One the engine
    has not run -- still waiting, cancelled, or no longer executable -- gets a row of its own that builds
    nothing. Reads the session's own record of each held order; decides nothing."""
    by_id = {str(row.get("shadow_order_id")): row for row in rows}
    out = []
    for entry in held:
        placed, study, state = entry.get("placed_minute"), entry.get("after_result"), entry.get("state")
        waited = "any pending result" if study == rs.ANY_PENDING else f"the {study} result"
        row = by_id.get(str(entry.get("shadow_order_id"))) if entry.get("shadow_order_id") else None
        if state == rs.ORDER_EXECUTED and row is not None:
            row["placed_minute"] = placed
            row["why"] = (f"placed at minute {placed} and held for {waited}; the engine ran it at minute "
                          f"{entry.get('executed_minute')}, and that is the minute it is mirrored at"
                          + (f". {row['why']}" if row.get("why") else ""))
            continue
        why = {rs.ORDER_HELD: f"held for {waited} since minute {placed}; the engine has not run it",
               rs.ORDER_CANCELLED: f"held for {waited} since minute {placed} and cancelled: it never ran",
               rs.ORDER_TERMINAL_NOT_EXECUTABLE: f"held for {waited} since minute {placed}; the patient can no "
                                                 "longer be treated, so it will never run",
               rs.ORDER_RELEASED: str(entry.get("why") or "the engine ran it at a minute that cannot be "
                                                          "established")}.get(state, f"held order in state {state}")
        out.append({"shadow_order_id": str(entry.get("order_id")), "order_minute": None, "placed_minute": placed,
                    "kind": entry.get("kind"), "order_id": entry.get("ledger_order_id"),
                    "submission_id": entry.get("submission_id"),
                    "disposition": NOT_MIRRORED if state == rs.ORDER_RELEASED else HELD_NOT_EXECUTED,
                    "effective_minute": None, "why": why})
    return out


def unmirrored_rows(gaps: Sequence, rows: Sequence) -> list:
    """One row per declared gap that no row of the timeline accounts for: an order the session never mirrored.

    The session records these once per kind and reason (a delivery whose receipt could not be placed; a turn
    whose settled actions were not supplied; a held order the engine ran that could not be matched or dated).
    The run does not carry such an order, and the row says so.
    """
    told = {str(row.get("shadow_order_id")) for row in rows}
    out = []
    for gap in gaps:
        if gap.get("order_id") is not None and str(gap.get("order_id")) in told:
            continue
        if any(str(row.get("kind")) == str(gap.get("kind")) and row.get("why") == gap.get("why") for row in rows):
            continue                                  # the adapter's own declared gap for a mirrored action
        out.append({"shadow_order_id": None if gap.get("order_id") is None else str(gap.get("order_id")),
                    "order_minute": None, "kind": gap.get("kind"), "order_id": None, "submission_id": None,
                    "disposition": NOT_MIRRORED, "effective_minute": None,
                    "why": f"{gap.get('why')}: not mirrored, so the shadow run does not carry it"})
    return out


#: The channels a persisted trace carries per minute, where the run has them. Readings of the certified core,
#: named as the core names them; nothing is computed that the core does not already compute.
TRACE_READINGS = ("sbp", "dbp", "map", "monitor_rate_bpm", "spo2", "respiratory_rate", "delivery_rel", "lactate",
                  "crt_s", "consciousness_level", "pulse_present")
TRACE_STATE = ("V", "P", "T", "L", "G", "D", "fio2", "hb")
TRACE_AUXILIARY = ("central_availability", "mechanics_efficiency", "sympathetic_drive", "metabolic_acid_burden")
TRACE_RESPIRATION = ("ventilation", "paco2", "ph")
#: P3-174: the channels of PHASE2_AMENDMENT_2, present only on a run whose profile DECLARES it (the committed ones do not).
#: ``collapse_state_index`` is 0 none, 1 impending, 2 established; ``category_index`` is the observable category, 0 to 3.
TRACE_AMENDMENT_2 = ("systemic_encephalopathy_burden", "collapse_burden", "relative_delivery", "relative_perfusion",
                     "category_index", "collapse_state_index")


def _amendment_2_channels(state, anchors, profile, reading) -> dict:
    """The channels of the Amendment-2 composite at one minute; absent (never invented) when it cannot be read."""
    from clinical_core import systemic_consciousness as sc
    try:
        found = sc.readout(state, anchors, profile, reading.pressure_rel, reading.delivery_rel)
        instantaneous = found.get("instantaneous", {})
        return {"systemic_encephalopathy_burden": float(sc.systemic_burden(state)),
                "collapse_burden": float(state.aux.collapse_burden),
                "relative_delivery": instantaneous.get("relative_delivery"),
                "relative_perfusion": instantaneous.get("relative_perfusion"),
                "category_index": int(found["category_index"]),
                "collapse_state_index": (sc.NO_COLLAPSE, sc.IMPENDING, sc.ESTABLISHED).index(found["collapse"]["state"])}
    except Exception:
        return {}


def artifact_rows(scenario: Mapping) -> list:
    """One row per minute of a replay scenario, from minute 1: the two digests and every channel the trace
    carries. The ONE way a trace row is built -- when a run is recorded and again when a trace is replayed --
    so the replay compares a recorded row with a recomputed one, channel by channel."""
    from clinical_core import derived as dv
    trajectory, anchors, profile = _replay_trajectory(scenario)
    readings = trajectory.derived()
    rows = []
    for minute in range(1, len(trajectory.states)):
        state, derived = trajectory.states[minute], readings[minute].to_dict()
        channels = {name: derived.get(name) for name in TRACE_READINGS}
        channels.update({name: float(getattr(state, name)) for name in TRACE_STATE})
        channels.update({name: float(getattr(state.aux, name)) for name in TRACE_AUXILIARY})
        try:
            breathing = dv.respiration(state, anchors, profile)
            channels.update({"ventilation": breathing.ventilation, "paco2": breathing.paco2, "ph": breathing.ph})
        except Exception:
            pass                       # this profile has no acid-base physiology: the channels are absent
        if profile.amendment_2 is not None:
            channels.update(_amendment_2_channels(state, anchors, profile, readings[minute]))
        rows.append({"minute": minute, "state_digest": rs._digest_of(state),
                     "reading_digest": reading_digest(derived), "channels": channels})
    return rows


def run_channels(runner: "ShadowPhysiologyRunner") -> list:
    """The recorded minutes of one run with their channels, rebuilt FROM THE RUN'S OWN ARTIFACT.

    One row per recorded minute: the two digests, then every channel of ``TRACE_READINGS``, ``TRACE_STATE``,
    ``TRACE_AUXILIARY`` and -- where the profile has the acid-base physiology on -- ``TRACE_RESPIRATION``.
    A run that failed keeps the minutes it recorded and nothing after them. A minute the artifact does not
    rebuild keeps what the run recorded -- its digests and its readings -- and says its state channels are
    unavailable: nothing is claimed that was not recomputed.
    """
    rows = [{"minute": item.minute, "state_digest": item.state_digest,
             "reading_digest": reading_digest(item.derived),
             "channels": {name: item.derived.get(name) for name in TRACE_READINGS}} for item in runner.results]
    try:
        captured = runner.replay_input()
        rebuilt = {} if captured is None else {row["minute"]: row for row in artifact_rows(captured.scenario)}
    except Exception:
        rebuilt = {}
    for row in rows:
        again = rebuilt.get(row["minute"])
        if again is None or (again["state_digest"], again["reading_digest"]) != (row["state_digest"],
                                                                                row["reading_digest"]):
            row["channels_unavailable"] = "the artifact does not reproduce this minute"
            continue
        row["channels"] = again["channels"]
    return rows


#: P3-150, what a faculty or development reader is told went wrong, and never less than that.
ARRIVAL_REJECTED = "ARRIVAL_REJECTED"
UNSUPPORTED_ACTION = "UNSUPPORTED_ACTION"
WITNESS_FAILED = "WITNESS_FAILED"
REPLAY_MISMATCH = "REPLAY_MISMATCH"
LINEAGE_REJECTED = "LINEAGE_REJECTED"
TRACE_PERSISTENCE_FAILED = "TRACE_PERSISTENCE_FAILED"
INTERNAL_SHADOW_ERROR = "INTERNAL_SHADOW_ERROR"
STATUS_CODES = (ARRIVAL_REJECTED, UNSUPPORTED_ACTION, WITNESS_FAILED, REPLAY_MISMATCH, LINEAGE_REJECTED,
                TRACE_PERSISTENCE_FAILED, INTERNAL_SHADOW_ERROR)
#: The state of a shadow encounter as a whole. There is no bare "success": COMPLETE means every run reached
#: the encounter's minute and nothing at all was reported, and every other state says what is missing.
COMPLETE = "COMPLETE"
COMPLETE_WITH_UNSUPPORTED_ACTIONS = "COMPLETE_WITH_UNSUPPORTED_ACTIONS"
PARTIAL = "PARTIAL"
FAILED = "FAILED"
REJECTED = "REJECTED"
STATUS_STATES = (COMPLETE, COMPLETE_WITH_UNSUPPORTED_ACTIONS, PARTIAL, FAILED, REJECTED)
#: Where a session failure comes from decides its code. Anything not listed is an internal error.
_STOPS_THE_SESSION_RUN = ("core", "history", "observe", "artifact")


def status_code(where: str, exception: str = "") -> str:
    """The P3-150 code of one recorded failure, from where it was recorded."""
    where = str(where or "")
    if where == "ensemble:lineage":
        return LINEAGE_REJECTED
    if where.startswith("ensemble:"):
        return WITNESS_FAILED
    if where in ("start", "open"):
        return ARRIVAL_REJECTED
    if where == "persist":
        return TRACE_PERSISTENCE_FAILED
    if where == "replay":
        return REPLAY_MISMATCH
    return INTERNAL_SHADOW_ERROR


def session_status(*, failures: Sequence, gaps: Sequence, actions: Sequence, expected_witnesses: Sequence,
                   runs: Mapping, session_minutes: int, replay: Mapping | None = None) -> dict:
    """The structured status of one shadow encounter: its state, its codes and every item behind them.

    ``failures`` are the session's recorded failures (mappings with ``where``, ``exception``, ``minute``,
    ``message``); ``runs`` maps a run name to its recorded minute count and whether it failed. A witness the
    family declares and the trace does not hold is a failed witness. Nothing here is inferred from a
    trajectory: only from what was recorded.
    """
    items = []
    for failure in failures:
        failure = dict(failure)
        items.append({"code": status_code(failure.get("where"), failure.get("exception")),
                      "where": failure.get("where"), "minute": failure.get("minute"),
                      "detail": f"{failure.get('exception')}: {failure.get('message')}"})
    seen = set()
    for gap in gaps:
        key = (gap.get("kind"), gap.get("why"))
        if key in seen:
            continue
        seen.add(key)
        items.append({"code": UNSUPPORTED_ACTION, "where": "mapping", "minute": None,
                      "detail": f"{gap.get('kind')}: {gap.get('why')}"})
    for action in actions:
        if action.get("disposition") == UNACCOUNTED:
            items.append({"code": INTERNAL_SHADOW_ERROR, "where": "mapping", "minute": action.get("order_minute"),
                          "detail": f"{action.get('kind')} ({action.get('shadow_order_id')}): {action.get('why')}"})
    refused = any(item["code"] == LINEAGE_REJECTED for item in items)
    for name in expected_witnesses:
        run = runs.get(name)
        if run is None and not refused:
            items.append({"code": WITNESS_FAILED, "where": f"ensemble:{name}", "minute": None,
                          "detail": "a witness this family declares is missing from the session"})
        elif run is not None and int(run.get("minutes", 0)) < int(session_minutes) and not any(
                item["code"] == WITNESS_FAILED and str(item["where"]).startswith(f"ensemble:{name}")
                for item in items):
            items.append({"code": WITNESS_FAILED, "where": f"ensemble:{name}", "minute": run.get("minutes"),
                          "detail": f"the witness stopped at minute {run.get('minutes')} of {session_minutes}"})
    items.extend(_replay_items(replay))
    return _status_of(items)


def _replay_items(replay: Mapping | None) -> list:
    """What a replay adds to a status: one item per run that does not reproduce, or the reason it was refused."""
    if replay is None or replay.get("reproduces") is True:
        return []                      # only an explicit "it reproduces" adds nothing: anything else fails closed
    items = []
    for name, row in sorted((replay.get("runs") or {}).items()):
        if not row.get("reproduces", True):
            items.append({"code": row.get("code") or REPLAY_MISMATCH, "where": f"replay:{name}",
                          "minute": row.get("first_mismatch"),
                          "detail": row.get("why") or "the replay does not reproduce the recorded minutes"})
    if not items:
        code = LINEAGE_REJECTED if replay.get("refused") == LINEAGE_REJECTED else REPLAY_MISMATCH
        items.append({"code": code, "where": "replay", "minute": None,
                      "detail": replay.get("why") or "the trace was not replayed"})
    return items


def _status_of(items: Sequence) -> dict:
    """The state and the codes that a list of items adds up to. The one place the state is decided.

    It reads what it is given and fails closed on what it does not understand: an item that is not an item,
    or whose code this layer does not know, is an internal error, never nothing.
    """
    cleaned = []
    for item in items:
        item = dict(item) if isinstance(item, Mapping) else {"code": None, "detail": repr(item)[:120]}
        for key in ("where", "minute", "detail"):
            item.setdefault(key, None)
        if item.get("code") not in STATUS_CODES:
            item["detail"] = f"unknown status code {item.get('code')!r}: {item.get('detail')}"
            item["code"] = INTERNAL_SHADOW_ERROR
        cleaned.append(item)
    items = cleaned
    codes = [code for code in STATUS_CODES if any(item["code"] == code for item in items)]
    stopped = any(item["code"] == INTERNAL_SHADOW_ERROR and str(item["where"]) in _STOPS_THE_SESSION_RUN
                  for item in items)
    if ARRIVAL_REJECTED in codes:
        state = REJECTED
    elif stopped or REPLAY_MISMATCH in codes:
        state = FAILED
    elif any(code in codes for code in (WITNESS_FAILED, LINEAGE_REJECTED, TRACE_PERSISTENCE_FAILED,
                                        INTERNAL_SHADOW_ERROR)):
        state = PARTIAL
    elif UNSUPPORTED_ACTION in codes:
        state = COMPLETE_WITH_UNSUPPORTED_ACTIONS
    else:
        state = COMPLETE
    return {"state": state, "qualified": state != COMPLETE, "codes": codes, "items": items,
            "counts": {code: sum(1 for item in items if item["code"] == code) for code in codes}}


def status_with_replay(status: Mapping, replay: Mapping | None) -> dict:
    """A recorded status with what a later replay found folded in. The recorded status is not changed.

    A trace that does not replay, or that a replay refused, is never left reading as complete.
    """
    recorded = dict(status).get("items") if isinstance(status, Mapping) else None
    items = [item for item in (recorded if isinstance(recorded, (list, tuple)) else [])
             if replay is None or not (isinstance(item, Mapping)
                                       and str(item.get("where") or "").startswith("replay"))]
    return _status_of(items + _replay_items(replay))


# -- P3-8: non-authoritative consciousness and collapse diagnostics ------------------------------------------

NONAUTHORITATIVE = "NONAUTHORITATIVE"


def shadow_diagnostics(runner: ShadowPhysiologyRunner, minute: int) -> dict:
    """The P2L-2 and P2M-2 candidates read on one shadow minute, as a diagnostic and nothing else.

    No category is emitted for consciousness (the mapping to an observed mental status is pending faculty),
    no collapse threshold is applied (the MAP mapping and the two limits are UNSET), nothing can arrest a
    patient and the resident keeps seeing the legacy engine's mental status.
    """
    from clinical_core import collapse as co, encephalopathy as en
    captured = runner.replay_input()
    if captured is None or minute < 1 or minute > runner.minutes_done:
        return {"authority": "none", "label": NONAUTHORITATIVE, "available": False,
                "why": "no mapped arrival, or the minute is outside the run"}
    trajectory, anchors, profile = _replay_trajectory(captured.scenario, minute)
    state = trajectory.states[minute]
    reading = en.readings(state, anchors, profile)
    signals = en.acute_signals(reading, en.DEFAULT_ENCEPHALOPATHY)
    stress = en.systemic_acute_brain_stress(dict(signals.values))
    primary = en.primary_neurologic_impairment(state.N)
    impairment = en.observable_impairment(primary, stress, 0.0)
    perfusion = co.perfusion_failure(trajectory.derived()[minute].map or 0.0, co.DEFAULT_COLLAPSE)
    return {
        "authority": "none",
        "label": NONAUTHORITATIVE,
        "available": True,
        "minute": minute,
        "consciousness": {
            "primary_neurologic_impairment": primary,
            "systemic_acute_brain_stress": stress,
            "systemic_encephalopathy_burden": 0.0,
            "observable_impairment": impairment,
            "mental_status_category": None,
            "category_status": en.STATUS["category"],
            "signal_readings": {name: reading.get(source[0]) for name, source in en.SIGNALS.items()},
            "signal_values": dict(signals.values),
            "signals_mapped": bool(en.DEFAULT_ENCEPHALOPATHY.mappings),
            "limitations": (en.STATUS["signals"], en.STATUS["memory"], en.STATUS["arrival"],
                            en.STATUS["availability"]),
            "signals_available": {name: value is not None for name, value in signals.values},
            "reading_note": "S is a LOWER BOUND, not a finding: no bound is committed, and without a "
                            "respiratory closure the acidemia and hypercapnia signals are structurally "
                            "unavailable. A stress of 0.0 means 'nothing measurable here', not 'no stress'.",
        },
        "collapse": {
            "perfusion_failure_signal": perfusion,
            "perfusion_mapping_status": co.STATUS["map_mapping"],
            # Through the Phase-2 helper, so its own scale guard applies instead of publishing a raw value.
            "oxygen_delivery_failure_signal": co.delivery_failure(reading["deficit_fraction"]),
            "delivery_status": co.STATUS["delivery_failure"],
            "collapse_burden": None,
            "burden_status": co.STATUS["burden_kinetics"],
            "terminal_transition": None,
            "terminal_status": (co.STATUS["terminal_burden"], co.STATUS["current_nonviability"],
                                co.STATUS["terminal_rhythm"]),
            "rosc": co.STATUS["rosc"],
        },
        "legacy_comparison": {
            "reading": "the legacy engine keeps deciding the mental status and the arrest; these are "
                       "candidate readings beside it, never instead of it",
        },
    }


# -- P3-9: the research trace --------------------------------------------------------------------------------

#: The keys a shadow trace shares with the project's management-reasoning trace. The shadow never writes into
#: that trace: these are what a faculty or research reader joins on, afterwards.
JOIN_KEYS = ("minute", "order_id", "submission_id", "state_digest")


def research_trace(runner: ShadowPhysiologyRunner, *, verbose: bool = False) -> dict:
    """The minimum per-minute trace, or the verbose debug one. Faculty and research only."""
    by_minute = {}
    for item in runner.divergences:
        by_minute.setdefault(item.minute, []).append(item)
    rows = []
    for item in runner.results:
        row = {"minute": item.minute, "state_digest": item.state_digest,
               "divergences": [{"domain": d.domain, "variable": d.variable, "status": d.status,
                                "legacy": d.legacy, "core": d.core, "reasons": list(d.reasons)}
                               for d in by_minute.get(item.minute, ())]}
        if verbose:
            row["derived"] = dict(item.derived)
        rows.append(row)
    captured = runner.replay_input()
    return {
        "artifact": "phase3_shadow_research_trace",
        "verbose": bool(verbose),
        "runtime_authority": "legacy",
        "resident_visible": False,
        "case_id": runner.case_id,
        "family": runner.adapter.family,
        "adapter": runner.adapter.version,
        "snapshot": runner.snapshot_.to_dict() if runner.snapshot_ else {},
        "join_keys": list(JOIN_KEYS),
        "actions": [{"shadow_order_id": event.order_id, "minute": event.minute, "kind": event.kind,
                     "order_id": event.ledger_order_id, "submission_id": event.submission_id}
                    for event in runner.mirrored],
        "rows": rows,
        "failures": [vars(item) for item in runner.failures],
        "gaps": list(runner.gaps),
        "versions": dict(captured.versions) if captured else {},
        "replay_digest": captured.digest() if captured else None,
        "summary": difference_summary(runner),
    }


def difference_summary(runner: ShadowPhysiologyRunner) -> dict:
    """What a faculty reader needs in one screen. No claim that either engine is clinically right."""
    counts, domains = {}, {}
    for item in runner.divergences:
        counts[item.status] = counts.get(item.status, 0) + 1
        domains.setdefault(item.domain, set()).add(item.status)
    return {
        "minutes": len(runner.results),
        "compared_minutes": len({item.minute for item in runner.divergences}),
        "by_status": dict(sorted(counts.items())),
        "by_domain": {domain: sorted(statuses) for domain, statuses in sorted(domains.items())},
        "boundaries": [vars(item) for item in runner.failures if item.classification == BOUNDARY],
        "unsupported_actions": sorted({str(gap.get("kind")) for gap in runner.gaps}),
        "parameter_uncertainty": (list(runner.snapshot_.provenance) if runner.snapshot_ else []),
        "reading": "a divergence is a difference between two architectures, not an error of either; the "
                   "legacy engine is not clinical ground truth and no common parameter here is approved",
    }


def artifact_sizes(runner: ShadowPhysiologyRunner) -> dict:
    """What each artifact costs, so a default is chosen with evidence instead of taste."""
    minimal = research_trace(runner)
    verbose = research_trace(runner, verbose=True)
    captured = runner.replay_input()
    return {
        "minutes": len(runner.results),
        "replay_input_bytes": len(json.dumps(captured.to_dict(), default=str)) if captured else 0,
        "minimal_trace_bytes": len(json.dumps(minimal, default=str)),
        "verbose_trace_bytes": len(json.dumps(verbose, default=str)),
        "recommended_default": "minimal_trace",
        "why": "the verbose trace keeps every derived value of every minute; the minimal one keeps the "
               "digest, the divergences and the replay input, which reproduces everything else exactly",
    }


# ---------------------------------------------------------------------------------------------------------------
# P13-07: los dos lectores que faltaban para que las piezas de P13-03 y P13-05 LLEGUEN a una sesión real.
#
# QUÉ ARREGLA. `candidate_lab.session` pide `perfusion_labels_witness` y `consciousness_word_witness` **por
# atributo** a la sesión de sombra, igual que pide `minutes`, `state_channels` y `acid_base_witness`. Esos dos
# atributos **no existían**: las dos piezas estaban probadas sobre diccionarios del arnés y en una sesión real las
# celdas caían al texto de «no viajaron». Medido, no supuesto, y por eso esto se añade en vez de declararse hecho.
#
# QUÉ NO HACE. No calcula ninguna etiqueta ni ninguna palabra: las dos reglas ya están fijadas contra su fuente por
# AST en `perfusion_label`, `extremities_label` y `consciousness_word`. Esto **transporta** lo que esas funciones
# devuelven, minuto a minuto, por la misma primitiva de repetición que usa todo lo demás. Es una LECTURA: no avanza
# ningún minuto, no escribe ningún estado, no concede autoridad y no cambia lo que ve un residente.
# ---------------------------------------------------------------------------------------------------------------

#: Lo que estos dos lectores **no** son, escrito dentro del propio dato para que viaje con él.
PINNED_LABEL_WITNESS_IS_NOT = (
    "These are the LEGACY engine's label rules applied to the COMMON CORE's numbers. The number is the core's; the "
    "word that names it is the rule the legacy engine already had, copied and pinned to its source. Neither is a "
    "patient's live observable, neither is certified, neither is clinically validated and no resident sees them.")


def _derived_minutes_of(runner: ShadowPhysiologyRunner | None) -> dict | None:
    """Minuto -> los observables DERIVADOS de esta corrida, por la única primitiva de repetición. `None` si no hay.

    Las dos etiquetas y la palabra leen `crt_s` y `consciousness_level`, que son **derivados** y no canales de
    estado: `state_channels_from_runner` publica el estado crudo (`V`, `T`, `hb`, `blood`, `aux`, ...) y ahí esas
    dos claves **no están**. Medido en una sesión real del laboratorio, no supuesto: la primera versión de estos dos
    lectores buscaba `crt_s` entre los canales y devolvía cero lecturas con el dato viajando perfectamente.
    """
    captured = None if runner is None else runner.replay_input()
    if captured is None:
        return None
    try:
        trajectory, _anchors, _profile = _replay_trajectory(captured.to_dict()["scenario"])
        filas = trajectory.derived()
    except Exception:
        return None
    salida = {}
    for indice, fila in enumerate(filas):
        if isinstance(fila, dict):
            salida[int(indice)] = dict(fila)
        else:
            salida[int(indice)] = {name: getattr(fila, name, None)
                                   for name in ("crt_s", "consciousness_level", "map", "hr", "rr", "spo2")}
    return salida

def perfusion_labels_witness_from_runner(runner: ShadowPhysiologyRunner | None) -> dict:
    """Minuto -> las dos etiquetas de perfusión del número del núcleo. Nunca lanza; falla cerrado y dice por qué.

    `TD-847` / P13-03: el relleno capilar ya lo gobierna el núcleo en el laboratorio, y lo que faltaba no era física
    sino las dos palabras que lo nombran. Esta lectura las produce con la regla del motor heredado **fijada contra su
    fuente**, y declara la banda de histéresis que conserva.
    """
    out = {"record_type": "CANDIDATE_LAB_PERFUSION_LABEL_WITNESS", "by_minute": {}, "refused": None,
           "is_not": PINNED_LABEL_WITNESS_IS_NOT, "hysteresis_s": LABEL_HYSTERESIS_S, "debt": "TD-847"}
    minutos = _derived_minutes_of(runner)
    if minutos is None:
        out["refused"] = "the replay input of this run could not be rebuilt, so there is no crt_s to label"
        return out
    llegada = None
    for minuto in sorted(minutos):
        fila = minutos[minuto] or {}
        crt = fila.get("crt_s")
        if crt is None:
            continue
        if llegada is None:
            llegada = float(crt)
        etiquetas = perfusion_labels(fila, arrival_crt_s=llegada)
        if etiquetas:
            out["by_minute"][int(minuto)] = dict(etiquetas)
    if not out["by_minute"]:
        out["refused"] = "the run was rebuilt but none of its minutes published crt_s"
    return out


def consciousness_word_witness_from_runner(runner: ShadowPhysiologyRunner | None) -> dict:
    """Minuto -> la palabra del estado mental del nivel del núcleo. Nunca lanza; falla cerrado y dice por qué.

    `TD-848` / P13-05: `C-D4` se estrechó al medir que el mapeo nivel -> palabra ya está declarado uno a uno en el
    motor heredado y que el rango y el orden coinciden con los del núcleo, con dos coincidencias literales. Esta
    lectura transporta esa palabra; la pregunta que queda abierta —si el índice del núcleo y el nivel del motor son
    el mismo nivel clínico— viaja dentro del dato y **no** se responde aquí.
    """
    out = {"record_type": "CANDIDATE_LAB_CONSCIOUSNESS_WORD_WITNESS", "by_minute": {}, "refused": None,
           "is_not": PINNED_LABEL_WITNESS_IS_NOT, "open_decision": CONSCIOUSNESS_OPEN_DECISION,
           "open_question": CONSCIOUSNESS_OPEN_QUESTION, "debt": "TD-848"}
    minutos = _derived_minutes_of(runner)
    if minutos is None:
        out["refused"] = "the replay input of this run could not be rebuilt, so there is no level to name"
        return out
    for minuto in sorted(minutos):
        lectura = consciousness_reading(minutos[minuto] or {})
        if lectura:
            out["by_minute"][int(minuto)] = dict(lectura)
    if not out["by_minute"]:
        out["refused"] = "the run was rebuilt but none of its minutes published a consciousness level"
    return out


# == P14-02: la SEXTA intervención de la hemorragia digestiva, con sus TRES capas separadas ======================
#
# QUÉ PROBLEMA CIERRA. `docs/PHASE13_GI_SOURCE_CONTROL_REACH.md` §7 mide que de las seis órdenes probadas de esta
# familia la norepinefrina «no llega por **ningún** camino hoy». Eso es cierto del CAMINO DEL NÚCLEO y falso de los
# otros dos: el motor heredado la lee, la ejecuta y la asienta, y `runtime_tone_support` ya sabe convertir esa
# ejecución en **un** escritor del soporte vasoconstrictor común. Lo que faltaba no era ni la física ni el mapeo:
# era que el laboratorio pudiera **leer las tres capas por separado** en una sesión real.
#
# LAS TRES CAPAS, QUE NO SON LA MISMA COSA Y NO SALEN DE LA MISMA FUENTE:
#
#   1. **la orden solicitada** -- el texto tal como el lector congelado lo entendió (`MirroredAction.action`), con
#      su minuto, su operación, su tasa y sus unidades. Existe aunque el núcleo no la represente;
#   2. **la ejecución logística** -- qué hizo esa orden con la ÚNICA infusión del encuentro
#      (`runtime_tone_support.order_log`): llevada o no llevada, con su desenlace (START, INCREASE, DECREASE, STOP,
#      RESTART, idempotente) o su motivo de rechazo, y el intervalo sobre el que actúa por primera vez. Es la
#      ejecución del MOTOR, espejada; no es un efecto;
#   3. **el efecto fisiológico** -- lo que la presión del núcleo hace con ese escritor, leído como la DIFERENCIA
#      entre dos corridas del **mismo** insumo capturado por la **misma** primitiva única: una con el escritor y
#      otra sin él, las dos con la misma ganancia declarada. Nada se construye; se añade un escritor.
#
# Un contrafactual más, el que separa «declarar el lector» de «escribir en él»: la TERCERA corrida declara la
# ganancia y **no** añade el escritor. Si esa corrida se separa de la del perfil comprometido, el lector por sí solo
# estaría moviendo al paciente, que es justo lo que no debe pasar.
#
# POR QUÉ ESTO NO ELIGE NINGUNA MAGNITUD. Las cuatro cantidades del testigo (`tone_gain`, la tasa de medio efecto y
# las dos constantes de tiempo) se leen de `clinical_core.vascular_support.WITNESSES` por
# `runtime_tone_support.witness_values`, y la tasa la escribe el residente en su orden. Ninguna se escribe aquí y
# ningún testigo se elige: `CENTER_REFERENCE` es el que el repositorio ya usa para ESTA lectura y se nombra dentro
# del dato, con su región y su estado.
#
# LA COMPUERTA DE LINAJE, DICHA Y NO EVADIDA. `runtime_tone_support.availability()` devuelve hoy un motivo: el
# núcleo vivo es `CANDIDATE`. Esta lectura **no la desactiva para nadie**: `with_tone_support` y `ToneSupport.profile`
# siguen exactamente como estaban, de modo que ningún adaptador registrado y ninguna autoridad pasan de ahí. Lo que
# hace es lo mismo que el testigo ácido-base con la negativa de `GI-D3`: declarar la cantidad que falta **en una
# copia que se descarta**, y publicar el veredicto de la compuerta **palabra por palabra dentro del propio dato**.
# Correr un núcleo `CANDIDATE` es la razón de existir de este laboratorio y su cabecera ya lo dice; lo que sería
# deshonesto es no decir que lo es, y por eso viaja en `core_lineage`.
#
# QUÉ NO ES. No es autoridad: `runtime_authority.SUPPORTED_ACTIONS` no se toca, la concesión viva sigue sin conceder
# la norepinefrina por esta vía y ningún adaptador registrado declara el lector. No es fisiología nueva: no se añade
# ni se cambia una ecuación, una constante ni un lector del núcleo. No es una calibración, no es visible para ningún
# residente y no entra en la puntuación.

#: El campo del perfil que el soporte vasoconstrictor común necesita declarado. Se **lee** del mapeo ya publicado
#: (`runtime_tone_support.PROFILE_FIELD`) y no se escribe aquí.
TONE_SUPPORT_PROFILE_FIELD = "vasoconstrictor_support_to_tone_gain"
#: El testigo de la región de desarrollo que ESTA lectura nombra. No es una elección: es el que el repositorio ya
#: usa para la vía común de tono, y viaja dentro del dato con su estado.
TONE_SUPPORT_WITNESS_ID = "CENTER_REFERENCE"
#: Por qué una lectura se niega. Cada motivo basta por sí solo y ninguno se completa con un valor.
TONE_SUPPORT_NO_RUN = "THE_RUN_COULD_NOT_BE_REPLAYED"
TONE_SUPPORT_NO_ORDER = "THE_ENCOUNTER_ORDERED_NO_NOREPINEPHRINE"
TONE_SUPPORT_NOT_CARRIED = "NO_NOREPINEPHRINE_ORDER_OF_THIS_ENCOUNTER_WAS_CARRIED_BY_THE_INFUSION"
TONE_SUPPORT_NO_FIELD = "THE_LIVE_CORES_PROFILE_DOES_NOT_CARRY_THE_VASOCONSTRICTOR_READER"
#: Lo que esta lectura **no** es, dentro del propio dato, para que no se pueda leer sin ello.
TONE_SUPPORT_IS_NOT = (
    "this is a DIFFERENCE between two courses of the same captured input, one with the encounter's norepinephrine "
    "mirrored as ONE writer of the common vasoconstrictor support and one without it. It is not authority -- no "
    "registered adapter declares the reader, the live grant does not grant this route and nothing a resident runs "
    "reads it -- not new physiology, not a calibration, not a chosen witness, not a clinical dose-response and not "
    "an mmHg target. Unsupported orders (mcg/kg/min, a MAP target, relative arithmetic, a rate with no units, a "
    "restart with no rate) stay refused and are reported as declared gaps, never converted and never guessed.")
#: La diferencia que el mandato exige mantener separada, dicha donde se lee.
TONE_SUPPORT_THREE_LAYERS = (
    "the order AS REQUESTED (what the frozen reader understood), its LOGISTIC EXECUTION (what it did to the "
    "encounter's one infusion) and its PHYSIOLOGICAL EFFECT (what the core's pressure made of it) are three "
    "different facts from three different sources. The first two exist whether or not the core represents the "
    "drug; only the third needs the core. A request is never an execution and an execution is never an effect.")


def tone_support_witness_from_runner(runner: ShadowPhysiologyRunner | None) -> dict:
    """Las tres capas de la norepinefrina de ESTA corrida. Nunca lanza; falla cerrado y dice por qué.

    `TD-910` / P14-02. Las capas 1 y 2 --la orden como se leyó y lo que hizo con la infusión-- se publican aunque
    el núcleo no la represente, porque son hechos del motor. La capa 3 --el efecto-- se lee repitiendo el **mismo**
    insumo capturado por la **misma** primitiva única con el escritor añadido, y se compara con la misma corrida sin
    él. El veredicto de la compuerta de linaje viaja dentro del dato y no se desactiva para nadie.
    """
    import runtime_tone_support as tone
    out = {"record_type": "CANDIDATE_LAB_TONE_SUPPORT_WITNESS", "witness": TONE_SUPPORT_WITNESS_ID,
           "is_not": TONE_SUPPORT_IS_NOT, "three_layers": TONE_SUPPORT_THREE_LAYERS, "debt": "TD-910",
           "ordered": [], "executed": [], "declared_gaps": [], "effect": {}, "refused": None,
           "core_lineage": tone.availability(),
           "the_lineage_gate_is_not_disabled": (
               "runtime_tone_support.availability() is called and its verdict is published verbatim above. "
               "with_tone_support and ToneSupport.profile are untouched, so no registered adapter and no authority "
               "passes the gate. This lab runs a CANDIDATE core BY DESIGN -- that is why it exists, and its header "
               "says so -- and declaring the reader here happens in a copy of the profile that is discarded."),
           "counterfactual": ("the SAME captured input, replayed by the SAME single primitive with ONE writer of "
                             "the common vasoconstrictor support added: same arrival, same profile field, same "
                             "orders, same minutes. Nothing is constructed; one writer is added.")}
    if runner is None:
        out["refused"] = TONE_SUPPORT_NO_RUN
        return out
    mirrored = list(getattr(runner, "mirrored", ()) or ())
    try:
        values = tone.witness_values(TONE_SUPPORT_WITNESS_ID)
    except Exception as error:
        out["refused"] = f"{TONE_SUPPORT_NO_RUN}: the witness could not be read: {type(error).__name__}"
        return out
    out["witness_values"] = {name: float(value) for name, value in sorted(dict(values).items())}
    # -- capa 1: la orden SOLICITADA, tal como el lector congelado la entendió -------------------------------
    for event in mirrored:
        if event.kind not in (tone.ORDER_KIND, tone.ROLE_KIND):
            continue
        action = dict(event.action or {}) if isinstance(event.action, Mapping) else {}
        out["ordered"].append({"order_id": event.order_id, "minute": event.minute, "kind": event.kind,
                               "as_written": action.get("_span"), "operation": action.get("operation"),
                               "rate": action.get("rate"), "units": action.get("units"),
                               "type_the_reader_gave_it": action.get("type")})
    if not out["ordered"]:
        out["refused"] = TONE_SUPPORT_NO_ORDER
        return out
    # -- capa 2: la EJECUCIÓN logística, espejada del motor ---------------------------------------------------
    try:
        out["executed"] = [dict(row) for row in tone.order_log(mirrored, values)]
        built, gaps = tone.map_orders(mirrored, (), (), values)
    except Exception as error:
        out["refused"] = f"{TONE_SUPPORT_NO_RUN}: the order log could not be read: {type(error).__name__}: {error}"
        return out
    out["declared_gaps"] = [dict(gap) for gap in gaps]
    out["carried"] = [row["order_id"] for row in out["executed"] if row.get("carried")]
    out["writers"] = [{"type": type(item).__name__, "core_type_name": getattr(item, "type_name", None),
                       "start_minute": getattr(item, "start_minute", None),
                       "first_rate_mcg_min": getattr(item, "rate_mcg_min", None),
                       "later_rates": [list(change) for change in (getattr(item, "changes", ()) or ())]}
                      for item in built]
    if not built:
        out["refused"] = TONE_SUPPORT_NOT_CARRIED
        return out
    # -- capa 3: el EFECTO fisiológico, por la primitiva única -------------------------------------------------
    captured = runner.replay_input()
    if captured is None:
        out["refused"] = TONE_SUPPORT_NO_RUN
        return out
    try:
        scenario = dict(captured.to_dict()["scenario"])
        profile_data = dict(scenario["profile"])
        specs = [dict(item) for item in scenario["contributors"]]
    except Exception as error:
        out["refused"] = f"{TONE_SUPPORT_NO_RUN}: {type(error).__name__}"
        return out
    # El campo se busca en el DATACLASS vivo y no en el diccionario: un lector UNSET **no se nombra** al serializar
    # el perfil (`CoreProfile.to_dict`, PHASE2_AMENDMENT_3), justamente para que un perfil sin él viaje y dé el mismo
    # digesto que antes. Mirar el diccionario diría «el núcleo no lo lleva» de todos los perfiles que no lo declaran.
    import dataclasses
    from clinical_core.derived import CoreProfile
    if not any(item.name == TONE_SUPPORT_PROFILE_FIELD for item in dataclasses.fields(CoreProfile)):
        out["refused"] = TONE_SUPPORT_NO_FIELD
        return out
    if profile_data.get(TONE_SUPPORT_PROFILE_FIELD) is not None:
        out["refused"] = "THIS_RUNS_PROFILE_ALREADY_DECLARES_THE_VASOCONSTRICTOR_READER"
        return out
    # Todo se hace al nivel del DICCIONARIO y se repite por la primitiva única, igual que el efecto del control de
    # la fuente: esta capa no abre un segundo camino para avanzar un minuto.
    try:
        tone.ensure_registered()
        added = [item.to_spec() for item in built]
        declared = {**profile_data, TONE_SUPPORT_PROFILE_FIELD: float(values["tone_gain"])}
        treated, _a1, _p1 = _replay_trajectory({**scenario, "profile": declared,
                                                "contributors": specs + added})
        untreated, _a2, _p2 = _replay_trajectory({**scenario, "profile": declared, "contributors": specs})
        reader_only, _a3, _p3 = _replay_trajectory({**scenario, "contributors": specs})
    except Exception as error:
        out["refused"] = f"{TONE_SUPPORT_NO_RUN}: {type(error).__name__}: {error}"
        return out
    out["writer_specifications"] = added
    out["effect"] = _tone_support_effect(treated, untreated, reader_only, out["executed"])
    return out


def _tone_support_effect(treated, untreated, reader_only, executed: Sequence) -> dict:
    """Cantidad por cantidad: con el escritor, sin él, y el control de «declarar el lector no mueve al paciente»."""
    with_writer, without = _effect_course(treated), _effect_course(untreated)
    declared_only = _effect_course(reader_only)
    minutes = sorted(set(with_writer) & set(without) & set(declared_only))
    if not minutes:
        return {"refused": TONE_SUPPORT_NO_RUN}
    first_order = min((int(row["minute"]) for row in executed if row.get("carried")), default=None)
    differ = [minute for minute in minutes if with_writer[minute] != without[minute]]
    rows = {}
    for name in sorted(set(with_writer[minutes[-1]]) | set(without[minutes[-1]])):
        series = [(minute, with_writer[minute].get(name), without[minute].get(name)) for minute in minutes]
        gaps = [(minute, abs(float(a) - float(b))) for minute, a, b in series
                if isinstance(a, (int, float)) and isinstance(b, (int, float))
                and not isinstance(a, bool) and not isinstance(b, bool)]
        worst = max(gaps, key=lambda item: item[1]) if gaps else None
        rows[name] = {"with_the_writer": with_writer[minutes[-1]].get(name),
                      "without_it": without[minutes[-1]].get(name),
                      "largest_difference": None if worst is None else worst[1],
                      "at_minute": None if worst is None else worst[0],
                      "ever_separates": bool(worst is not None and worst[1] > 0.0)}
    return {
        "refused": None,
        "minutes": [minutes[0], minutes[-1]],
        "first_carried_order_at_minute": first_order,
        "first_minute_they_differ": differ[0] if differ else None,
        # El control causal: antes de la primera orden llevada las dos corridas son la MISMA corrida.
        "identical_before_the_first_carried_order": (
            first_order is None or all(with_writer[minute] == without[minute]
                                       for minute in minutes if minute <= first_order)),
        # Y el control que separa declarar el lector de escribir en él: sin escritor, la ganancia declarada no mueve
        # nada. Si esto fuera falso, el lector por sí solo estaría cambiando al paciente.
        "declaring_the_reader_alone_changes_nothing": all(without[minute] == declared_only[minute]
                                                          for minute in minutes),
        "rows": rows,
        "quantities_that_separate": sorted(name for name, row in rows.items() if row["ever_separates"]),
    }


# == P14-03: el TRABAJO RESPIRATORIO de la hemorragia digestiva, del número que el núcleo YA calcula ==============
#
# QUÉ PROBLEMA CIERRA, Y QUÉ MEDICIÓN LO ABRIÓ. `work_of_breathing` era la **única** fila de las diecisiete que salía
# como `NOT_PRODUCED_BY_THE_CORE`, con cuatro mecanismos ausentes medidos uno por uno (P14-01). Los cuatro se midieron
# sobre el **canal de distrés** del núcleo (`aux.respiratory_distress`, P2T-1), que es donde la arquitectura del
# núcleo pone la carga respiratoria, y los cuatro siguen ciertos: el canal vale 0,0 en los 101 estados de los dos
# casos, sus dos lectores siguen `None` en el perfil comprometido, el núcleo declara «no WOB mapping exists», y está
# medido que el canal vale 0,0 en **23 de los 25 casos anclables** y sólo se mueve en neumonía
# (`test_gi_observables_reach.py`). Nada de eso cambia aquí.
#
# LO QUE FALTABA MEDIR es que **la carga respiratoria de ESTA familia no es el distrés**. El motor heredado la
# declara con sus propias palabras —decisión docente 9 del 2026-09-21: «the determinants belong to each
# pathophysiology rather than to one generic variable»— y para la hemorragia digestiva el determinante es la
# **circulación**: `effort = 1 + (circulation - 1)`, una sola línea del cuerpo del minuto, que este arnés fija por
# AST contra su fuente. Y la circulación del motor **es** una cantidad del núcleo: la tabla de comparación
# certificada la declara `exact` contra `state.V` con el factor que el propio núcleo publica
# (`clinical_core.derived.LEGACY_ML_PER_CIRCULATION_UNIT`).
#
# POR QUÉ ESTO NO ELIGE NINGUNA MAGNITUD. Ninguna de las cuatro piezas se escribe aquí:
#
#   * el **número** es `state.V`, que el núcleo calcula y la capa ya publica por minuto como canal de estado;
#   * la **conversión** a la coordenada de carga es el factor que el núcleo declara y que la tabla certificada usa;
#   * la **regla** carga → palabra **no se reimplementa**: se llama a `work_of_breathing.describe`, el módulo de la
#     propia decisión docente, con su coeficiente por familia (3,0) y su escalera de cinco palabras;
#   * la **palabra de autoría** se lee del banco de casos, que es un hecho del caso, igual que la banda declarada de
#     las etiquetas de perfusión lee la del caso. Si el caso no la declara, esto **rehúsa** en vez de suponer
#     «Normal».
#
# DÓNDE SE ENCUENTRAN LAS DOS MITADES DEL MANDATO, Y POR QUÉ AHÍ SE FALLA CERRADO. El **soporte aplicado** y la
# **respuesta fisiológica** se tocan en exactamente un sitio: el **reloj de agotamiento**. `count_minute` pone el
# reloj a cero cuando hay soporte ventilatorio, y `describe` devuelve `EXHAUSTED` cuando el reloj llega a
# `EXHAUSTION_MIN`. El soporte ventilatorio del motor son `invasive`, `niv` y `bag_mask`, y está medido que **ninguno
# de los seis adaptadores registrados mapea ninguno de los tres**: el núcleo no sabe si hay soporte puesto. De modo
# que hay minutos en los que la palabra **depende de una información que el núcleo no tiene**, y esos minutos se
# **rehúsan**, nombrando el motivo, en vez de suponer que no hay soporte. Mientras la ventana del reloj no esté
# llena, la palabra es **demostrablemente** independiente del soporte: el soporte sólo pone el reloj a cero, nunca lo
# sube, así que con un solo minuto por debajo del umbral dentro de la ventana el reloj no puede estar lleno.
#
# LO QUE ESTO **NO** ES. No es autoridad: ningún adaptador registrado cambia, la sala del residente no ve nada de
# esto y el motor heredado sigue produciendo su propia palabra para la sala. No es fisiología nueva. No escribe el
# canal de distrés ni declara sus lectores —eso sigue siendo `S-3` / `TD-453`, decisión docente abierta—. Y **no
# declara** que la carga respiratoria de esta familia deba ser su carga circulatoria: eso es del motor heredado, se
# transporta con su procedencia dentro y queda nombrado como decisión docente no tomada.

#: El factor del motor que la **carga** heredada de esta familia **no** modela desde el núcleo: el alivio de carga que
#: una inotropía en marcha se lleva (`inotrope_support.burden_relief`, que lee `dobutamine_effect`). Medido sobre una
#: sesión real: una orden de dobutamina en un caso de GI **se ejecuta** en el motor, construye el alivio y separa
#: `respiratory_load` de `circulation` (1,0457 contra 1,0630 a los diez minutos), mientras el núcleo no recibe nada
#: —hueco de mapeo declarado, `kind = "dobutamine"`—. Por eso una corrida con esa orden se rehúsa entera.
WOB_LOAD_KINDS_WITHOUT_A_CORE_TARGET = ("dobutamine",)
#: El soporte ventilatorio del motor, que es lo que el reloj de agotamiento consulta y lo que el núcleo no recibe.
WOB_VENTILATORY_SUPPORT_FIELDS = ("invasive", "niv", "bag_mask")
#: De dónde sale cada pieza, por su nombre, para que el arnés la busque donde está y no donde se supone.
WOB_READ_FROM = ("family_engine, en el cuerpo de la función del minuto: `effort = 1 + (circulation - 1)` para "
                 "gi_bleed; work_of_breathing.describe para la regla carga -> palabra; "
                 "clinical_core.comparison.VARIABLES['V_ml_eq'] y clinical_core.derived."
                 "LEGACY_ML_PER_CIRCULATION_UNIT para la conversión; clinical_cases para la palabra de autoría")
#: Qué familias tienen su carga respiratoria MEDIDA como una cantidad que el núcleo calcula. Sólo una, y se dice.
WOB_LOAD_IS_THE_CIRCULATION = ("gi_bleed",)
WOB_SUPPORT_DEPENDENT_REFUSAL = (
    "the exhaustion clock's window is full at this minute, so the word depends on whether ventilatory support is "
    "applied -- invasive, NIV or bag-mask -- and the core receives none of the three: no registered adapter maps "
    "them. The cell is refused for this minute instead of assuming no support")
WOB_IS_NOT = (
    "This is the LEGACY engine's effort rule applied to the COMMON CORE's volume coordinate. The number is the "
    "core's (state.V, converted by the factor the core itself declares); the load coordinate, the per-family "
    "coefficient and the five-word ladder are the legacy engine's, called and not reimplemented; and the baseline "
    "word is the case's. It is not a patient's live observable, it is not certified, it is not clinically "
    "validated, no resident sees it, and it does NOT declare that this family's respiratory load must be its "
    "circulatory burden: that reading is the legacy engine's and stays a faculty decision that nobody has taken")
#: Lo que queda abierto, por su nombre, para que viaje con la celda. No se responde aquí.
WOB_OPEN_QUESTION = (
    "si la carga respiratoria de esta familia debe leerse como su carga circulatoria. El núcleo pone la carga "
    "respiratoria en su propio canal (`aux.respiratory_distress`), que en esta familia no tiene escritor ni lector "
    "-decisión docente abierta `S-3` / `TD-453`- y vale 0,0 en 23 de los 25 casos anclables. Que el motor heredado "
    "derive el esfuerzo de la circulación es su decisión de modelado, del 2026-09-21, y esta capa la transporta con "
    "su procedencia dentro en vez de declararla equivalente")


def legacy_load_from_core_volume(v_ml_eq) -> float | None:
    """La coordenada de carga del motor heredado a partir del volumen del núcleo, o `None` si no es un número.

    `circulation = 1 - V / LEGACY_ML_PER_CIRCULATION_UNIT`, que es exactamente la inversa de la conversión que la
    tabla de comparación **certificada** del núcleo usa para declarar las dos cantidades `exact` la una contra la
    otra. El factor se **lee** del núcleo: no se escribe aquí.
    """
    from clinical_core.derived import LEGACY_ML_PER_CIRCULATION_UNIT
    if isinstance(v_ml_eq, bool) or not isinstance(v_ml_eq, (int, float)):
        return None
    return 1.0 - float(v_ml_eq) / float(LEGACY_ML_PER_CIRCULATION_UNIT)


def authored_work_of_breathing(family: str, case_id: str) -> str | None:
    """La palabra que el CASO declara, leída del banco. `None` si el caso no la declara: nunca se supone «Normal».

    Es un hecho del caso, no una salida del motor: la misma clase de lectura que la banda declarada de las etiquetas
    de perfusión. Nunca lanza.
    """
    import clinical_cases
    try:
        variants = clinical_cases.FAMILIES[str(family)]["variants"]
        case = next((item for item in variants if item["id"] == case_id), None)
        word = (case or {}).get("observable", {}).get("work_of_breathing")
    except Exception:
        return None
    return str(word) if word else None


def work_of_breathing_reading(channel_row, *, family: str, authored_word: str) -> dict | None:
    """La palabra del esfuerzo para un minuto ya calculado por el núcleo, o `None`. Nunca lanza.

    Lee **sólo** `V`, que es el canal de estado que la capa ya publica, y lo convierte a la coordenada de carga con
    el factor que el propio núcleo declara. La firma es la de las otras dos lecturas de etiqueta
    (`perfusion_labels`, `consciousness_reading`) a propósito: así hay **una** lectura por campo y no dos versiones
    de lo mismo, y la capa que pregunta «qué número traduce esta etiqueta» lo averigua igual para las tres.

    **No reimplementa la regla**: llama a `work_of_breathing.describe` sin el estado del motor (`f = None`), de modo
    que la rama del agotamiento no entra y el reloj se decide fuera, donde se puede demostrar si el soporte importa.
    """
    import work_of_breathing as wob
    try:
        volumen = (channel_row.get("V") if hasattr(channel_row, "get")
                   else getattr(channel_row, "V", None))
    except Exception:
        return None
    load = legacy_load_from_core_volume(volumen)
    if load is None or not authored_word:
        return None
    try:
        word = wob.describe(str(family), str(authored_word), float(load))
    except Exception:
        return None
    return {"work_of_breathing": str(word), "V": float(volumen), "respiratory_load": float(load),
            "authored_word": str(authored_word), "authored_index": wob.load_index(authored_word),
            "levels_per_unit": wob.LEVELS_PER_UNIT.get(str(family)),
            "word_is_the_authored_one": str(word) == str(authored_word),
            "exhaustion_load": wob.EXHAUSTION_LOAD, "exhaustion_min": wob.EXHAUSTION_MIN}


def _clock_window_is_full(loads: "Sequence[float | None]", minute: int) -> bool:
    """Si la ventana del reloj de agotamiento está llena en este minuto, y por tanto el soporte decide la palabra.

    El reloj sube un minuto por cada minuto con carga a partir del umbral y el soporte sólo lo pone a **cero**: nunca
    lo sube. Así que con un solo minuto de la ventana por debajo del umbral —o con la ventana incompleta porque la
    corrida no es tan larga— el reloj **no puede** estar lleno, y la palabra es independiente del soporte.
    """
    import work_of_breathing as wob
    start = int(minute) - int(wob.EXHAUSTION_MIN) + 1
    if start < 0:
        return False
    window = loads[start:int(minute) + 1]
    if len(window) < int(wob.EXHAUSTION_MIN):
        return False
    return all(value is not None and float(value) >= wob.EXHAUSTION_LOAD for value in window)


def work_of_breathing_witness_from_runner(runner: "ShadowPhysiologyRunner | None", case_id: str = "",
                                          family: str = "") -> dict:
    """Minuto -> la palabra del esfuerzo del número del núcleo. Nunca lanza; falla cerrado y dice por qué.

    Rehúsa la corrida entera cuando la carga heredada de esta familia no es una cantidad que el núcleo calcule,
    cuando el caso no declara su palabra, o cuando la corrida trae una orden que mueve esa carga y que el núcleo no
    representa. Rehúsa **un minuto** cuando la ventana del reloj de agotamiento está llena ahí.
    """
    out = {"record_type": "CANDIDATE_LAB_WORK_OF_BREATHING_WITNESS", "by_minute": {}, "refused": None,
           "is_not": WOB_IS_NOT, "open_question": WOB_OPEN_QUESTION, "read_from": WOB_READ_FROM,
           "support_dependent_minutes": (), "debt": "TD-1800"}
    familia = str(family or getattr(getattr(runner, "adapter", None), "family", None) or "")
    if familia not in WOB_LOAD_IS_THE_CIRCULATION:
        out["refused"] = (f"the respiratory load of {familia!r} is not measured as a quantity the core computes: "
                          "only " + ", ".join(WOB_LOAD_IS_THE_CIRCULATION) + " is")
        return out
    palabra = authored_work_of_breathing(familia, str(case_id))
    if not palabra:
        out["refused"] = ("the case does not declare a baseline work of breathing, and this witness never assumes "
                          "one")
        return out
    kinds = {str(getattr(action, "kind", None) or "") for action in (getattr(runner, "mirrored", ()) or ())}
    blocking = sorted(kinds & set(WOB_LOAD_KINDS_WITHOUT_A_CORE_TARGET))
    if blocking:
        out["refused"] = ("this run carries an order that moves the legacy load and has no core target "
                          f"({', '.join(blocking)}): the legacy relieves the circulation burden by "
                          "inotrope_support.burden_relief and the core receives nothing, so the load coordinate "
                          "would not be the one the rule expects")
        return out
    channels = state_channels_from_runner(runner)
    if not channels:
        out["refused"] = "the replay input of this run could not be rebuilt, so there is no volume to convert"
        return out
    minutes = sorted(int(minute) for minute in channels)
    loads = [legacy_load_from_core_volume((channels.get(minute) or {}).get("V")) for minute in minutes]
    dependent = []
    for position, minute in enumerate(minutes):
        load = loads[position]
        if load is None:
            continue
        if _clock_window_is_full(loads, position):
            dependent.append(int(minute))
            continue
        reading = work_of_breathing_reading(channels.get(minute) or {}, family=familia, authored_word=palabra)
        if reading:
            out["by_minute"][int(minute)] = dict(reading)
    out["support_dependent_minutes"] = tuple(dependent)
    if dependent:
        out["support_dependent_because"] = WOB_SUPPORT_DEPENDENT_REFUSAL
    if not out["by_minute"]:
        out["refused"] = ("the run was rebuilt but no minute produced a support-independent word"
                          if dependent else "the run was rebuilt but none of its minutes published a volume")
    return out


def assisted_ventilation_from_receipts(start_entry, active_order, delivered, *, stop_entry=None,
                                       post_stop_fio2=None, stop_target_order_id=None):
    """Offline bridge probe for the unsealed support proposal, NOT a live mapper.

    Only a unique executed NIV receipt and its ledger order are admitted.
    Delivered breaths/pressure gradients are independent explicit research
    inputs, bound to that exact order. Neither IPAP nor EPAP supplies them.
    The optional withdrawal is another executed receipt linked to the start.
    """
    from clinical_core.interventions.assisted_ventilation import AssistedVentilation
    from clinical_core.ventilation_support import FIELDS

    def receipt(entry, operation):
        if entry.get("executed") is not True or entry.get("ledger_problems"):
            raise ValueError("ASSISTED_RECEIPT_NOT_EXECUTED")
        receipts = entry.get("action_summaries", ())
        if len(receipts) != 1 or receipts[0].get("type") != "niv" or receipts[0].get("operation") != operation:
            raise ValueError("ASSISTED_RECEIPT_NOT_UNIQUE_NIV")
        record = receipts[0]
        orders = [o for o in entry.get("orders", ()) if o.get("class") == "niv"]
        if (len(orders) != 1 or orders[0].get("fate") != "EXECUTED"
                or orders[0].get("reason") != record.get("label")
                or type(orders[0].get("executed_at_min")) is not int
                or not orders[0].get("order_id")):
            raise ValueError("ASSISTED_RECEIPT_LEDGER_MISMATCH")
        return record, orders[0]

    record, order = receipt(start_entry, "start")
    identity = order["order_id"]
    if (active_order.get("type") != "niv" or active_order.get("operation") != "start"
            or active_order.get("fio2_assumed") or "assumed" in str(record.get("label")).lower()
            or active_order.get("fio2_percent") != record.get("fio2_percent")
            or type(record.get("fio2_percent")) not in (int, float)):
        raise ValueError("ASSISTED_RECEIPT_REQUIRES_EXPLICIT_FIO2")
    if (set(delivered) != {"order_id", *FIELDS} or delivered["order_id"] != identity):
        raise ValueError("ASSISTED_RECEIPT_REQUIRES_BOUND_DELIVERED_WITNESS")
    if stop_entry is None:
        if stop_target_order_id is not None or post_stop_fio2 is not None:
            raise ValueError("ASSISTED_RECEIPT_WITHDRAWAL_NOT_EXECUTED")
        stop = None
    else:
        stop_record, stop_order = receipt(stop_entry, "stop")
        if (stop_target_order_id != identity or stop_order["order_id"] == identity
                or stop_record.get("mode") != record.get("mode")):
            raise ValueError("ASSISTED_RECEIPT_WITHDRAWAL_TARGET_MISMATCH")
        stop = stop_order["executed_at_min"]
    return AssistedVentilation(identity, order["executed_at_min"], record["fio2_percent"] / 100,
                               **{name: delivered[name] for name in FIELDS},
                               stop_minute=stop, post_stop_fio2=post_stop_fio2)


GI_ASSISTED_ORDERS = frozenset({"niv", "intubation", "ventilator_adjustment", "extubation"})


def gi_assisted_receipt_key(kind, action):
    """Stable exact settings key for a *declared synthetic* delivered witness.

    The key is only a lookup, not a model of device output. Actual receipts
    still carry the real ledger id; unexpected settings have no witness.
    """
    import hashlib, json
    fields = ("mode", "operation", "ventilator_mode", "fio2_percent", "peep_cmh2o",
              "ipap_cmh2o", "epap_cmh2o", "tidal_volume_ml", "tidal_ml_per_kg",
              "tidal_weight_basis", "weight_kg", "rate_per_min", "flow_l_per_min")
    if kind == "extubation":
        fields = ("post_stop_fio2", "device")
    # Normalized numeric equality is independent of 16 vs 16.0.
    values = {k: float(action[k]) if isinstance(action.get(k), (int, float))
              and not isinstance(action[k], bool) else action.get(k) for k in fields}
    payload = json.dumps({"kind": kind, "settings": values}, sort_keys=True,
                         separators=(",", ":"), allow_nan=False)
    return "receipt:" + hashlib.sha256(payload.encode()).hexdigest()


def gi_assisted_contributors(mirrored, delivered_by_order, withdrawals_by_order):
    """Map settled assisted receipts with explicit delivered witnesses.

    An invasive adjustment replaces the *whole* active setting event at its
    own boundary. The previous contributor emits no further settings. A NIV
    withdrawal belongs to its own active source. The mode is logistical;
    delivered breathing and filling use the same common-core primitive.
    """
    from clinical_core.interventions.assisted_ventilation import AssistedVentilation
    from clinical_core.ventilation_support import FIELDS
    from dataclasses import replace

    built, active = [], None
    seen = set()
    for event in mirrored:
        if event.kind in ("bag_mask", "ventilator_disconnect"):
            raise ValueError("GI_ASSISTED_MODE_NOT_REPRESENTED")
        if event.kind not in GI_ASSISTED_ORDERS:
            if active is not None and event.kind == "oxygen":
                raise ValueError("GI_ASSISTED_OXYGEN_CHANGE_REQUIRES_NEW_DELIVERED_WITNESS")
            continue
        identity = event.ledger_order_id
        receipt, action = event.receipt, event.action
        if event.kind == "extubation":
            exact = gi_assisted_receipt_key(event.kind, action)
            withdrawal = withdrawals_by_order.get(identity)
            authored = withdrawals_by_order.get(exact)
            if withdrawal is not None and authored is not None and withdrawal != authored:
                raise ValueError("GI_ASSISTED_CONFLICTING_WITHDRAWAL_WITNESSES")
            withdrawal = authored if withdrawal is None else withdrawal
            if (not identity or identity in seen or type(event.minute) is not int
                    or active is None or active[2] != "INVASIVE"
                    or event.minute <= active[0].start_minute
                    or receipt.get("type") != event.kind or not receipt.get("label")
                    or action.get("device") != "Room air" or receipt.get("device") != action["device"]
                    or receipt.get("post_stop_fio2") != action.get("post_stop_fio2")
                    or not isinstance(withdrawal, dict)
                    or set(withdrawal) != {"target_order_id", "post_stop_fio2"}
                    or withdrawal["target_order_id"] not in (active[0].id, active[3])
                    or withdrawal["post_stop_fio2"] != event.fio2_after
                    or withdrawal["post_stop_fio2"] != action.get("post_stop_fio2")
                    or event.fio2_after != .21):
                raise ValueError("GI_ASSISTED_EXPLICIT_WITHDRAWAL_REQUIRED")
            seen.add(identity)
            built.append(replace(active[0], stop_minute=event.minute,
                                 post_stop_fio2=withdrawal["post_stop_fio2"]))
            active = None
            continue
        niv = event.kind == "niv"
        operation = receipt.get("operation") if niv else "start"
        mode_key = "mode" if niv else "ventilator_mode"
        if (not identity or identity in seen or receipt.get("type") != event.kind
                or not receipt.get("label") or not receipt.get(mode_key)
                or receipt[mode_key] != action.get(mode_key)
                or (niv and operation != action.get("operation"))
                or type(event.minute) is not int):
            raise ValueError("GI_ASSISTED_SETTLED_RECEIPT_REQUIRED")
        seen.add(identity)
        if operation == "start":
            values = delivered_by_order.get(identity)
            # Server-authored exact settings witness allows a real UI order
            # whose ledger id did not exist when the case was authored.
            # Never choose between conflicting declarations.
            authored = delivered_by_order.get(gi_assisted_receipt_key(event.kind, action))
            if values is not None and authored is not None and values != authored:
                raise ValueError("GI_ASSISTED_CONFLICTING_DELIVERED_WITNESSES")
            if values is None:
                values = authored
            fio2 = receipt.get("fio2_percent")
            replacing = active is not None
            if (event.kind == "ventilator_adjustment" and
                    (not replacing or active[2] != "INVASIVE")):
                raise ValueError("GI_ASSISTED_ADJUSTMENT_REQUIRES_ACTIVE_INVASIVE_SOURCE")
            if replacing and (event.minute <= active[0].start_minute
                    or niv or (event.kind == "intubation" and active[2] != "NIV")):
                raise ValueError("GI_ASSISTED_AMBIGUOUS_REPLACEMENT")
            if (not isinstance(values, dict) or set(values) != set(FIELDS)
                    or type(fio2) not in (float, int) or action.get("fio2_percent") != fio2
                    or action.get("fio2_assumed") or "assumed" in str(receipt["label"]).lower()
                    or (not niv and receipt.get("peep_cmh2o") != action.get("peep_cmh2o"))):
                raise ValueError("GI_ASSISTED_EXPLICIT_DELIVERED_WITNESS_REQUIRED")
            if replacing:
                built.append(active[0])
            active = (AssistedVentilation(identity, event.minute, fio2 / 100, **values),
                      receipt[mode_key], "NIV" if niv else "INVASIVE", gi_assisted_receipt_key(event.kind, action))
        elif operation == "stop":
            withdrawal = withdrawals_by_order.get(identity)
            if (active is None or active[2] != "NIV" or not isinstance(withdrawal, dict)
                    or set(withdrawal) != {"target_order_id", "post_stop_fio2"}
                    or withdrawal["target_order_id"] != active[0].id
                    or receipt[mode_key] != active[1]
                    or withdrawal["post_stop_fio2"] != event.fio2_after):
                raise ValueError("GI_ASSISTED_EXPLICIT_WITHDRAWAL_REQUIRED")
            built.append(replace(active[0], stop_minute=event.minute,
                                 post_stop_fio2=withdrawal["post_stop_fio2"]))
            active = None
        else:
            raise ValueError("GI_ASSISTED_OPERATION_NOT_REPRESENTED")
    if active is not None:
        built.append(active[0])
    return tuple(built)


class GiAssistedDevelopment:
    """Unregistered, explicit witness adapter; the existing runner owns replay."""
    assisted_delivery_declared = True

    def profile(self, point):
        from dataclasses import replace
        base = super().profile(point)
        if not self.pharmacology_by_order:
            return base
        if base.vasodilatory_burden_to_tone_gain is not None:
            raise ValueError("GI_DRUG_VASCULAR_COORDINATE_ALREADY_DECLARED")
        # Define the synthetic input as dimensionless k*b, not an estimated
        # potency: choosing its unit makes k=1. No drug magnitude is chosen.
        return replace(base, vasodilatory_burden_to_tone_gain=1.0)

    def writers(self, case_id, point, state=None):
        base = super().writers(case_id, point, state)
        if not self.organ_parameters:
            return base
        return (*base, gi_organ_contributor_type()("gi_declared_organ_models", self.organ_parameters))

    def drug_witness(self, action, minute):
        if action.get("type") == GI_AIRWAY_INFUSION_KIND:
            return gi_infusion_spec(action, self.pharmacology_by_order)
        return gi_airway_drug_witness(action, self.pharmacology_by_order, start_minute=minute)

    def infusion_transition(self, action, active):
        spec = gi_infusion_spec(action, self.pharmacology_by_order)
        return spec, gi_infusion_target(spec, active), gi_airway_drug_key(action)

    def interventions(self, mirrored, state=None):
        supported = gi_assisted_contributors(mirrored, self.delivered_by_order, self.withdrawals_by_order)
        drug_kinds = (GI_AIRWAY_DRUG_KINDS | {GI_AIRWAY_INFUSION_KIND}) if self.pharmacology_by_order else frozenset()
        drugs = gi_airway_drug_contributors(mirrored, self.pharmacology_by_order) if drug_kinds else ()
        infusions = gi_infusion_contributors(mirrored, self.pharmacology_by_order) if drug_kinds else ()
        gi_check_airway_effect_overlap((*drugs, *infusions))
        built, gaps = super().interventions(tuple(event for event in mirrored
                                      if event.kind not in GI_ASSISTED_ORDERS | drug_kinds), state)
        return (*built, *supported, *drugs, *infusions), gaps


def with_gi_assisted_delivery(adapter, delivered_by_order, withdrawals_by_order, pharmacology_by_order=None, organ_parameters=None):
    from copy import deepcopy, copy
    if (adapter.family != "gi_bleed" or not getattr(adapter, "acid_base_declared", False)
            or getattr(adapter, "assisted_delivery_declared", False)):
        raise ValueError("GI_ASSISTED_REQUIRES_ACID_BASE_DEVELOPMENT_ADAPTER")
    cls = type(f"{type(adapter).__name__}WithAssistedDelivery", (GiAssistedDevelopment, type(adapter)), {})
    made = copy(adapter)
    made.__class__ = cls
    made.version = f"{adapter.version}+assisted_delivery/A9+respiratory_coordinates/V1"
    made.delivered_by_order = deepcopy(delivered_by_order)
    made.withdrawals_by_order = deepcopy(withdrawals_by_order)
    made.pharmacology_by_order = deepcopy(pharmacology_by_order or {})
    made.organ_parameters = gi_organ_parameters(organ_parameters) if organ_parameters is not None else None
    if made.organ_parameters:
        gi_organ_contributor_type()
        made.version += "+organ_models/V1"
    if any(isinstance(d, dict) and "kinetics" in d for d in made.pharmacology_by_order.values()):
        airway_kinetic_infusion_type()
        made.version += "+kinetic_infusions/V1"
    if made.pharmacology_by_order:
        made.version += "+airway_drug_witness/V1"
        airway_drug_contributor_type()
        if any(isinstance(spec, dict) and isinstance(spec.get("action"), dict)
               and spec["action"].get("type") == GI_AIRWAY_INFUSION_KIND
               for spec in made.pharmacology_by_order.values()):
            made.version += "+airway_infusions/V1"
            airway_infusion_contributor_type()
    return made


# A deliberately narrow synthetic pharmacodynamic writer: common physiological
# inputs only. It is registered lazily inside the already-declared bridge.
# No drug table, inferred dose-response, half-life, MAP feedback or second
# minute integrator.
GI_AIRWAY_DRUG_TYPE = "gi_explicit_airway_drug_witness_v1"
GI_AIRWAY_DRUG_KINDS = frozenset({"procedural_sedation", "neuromuscular_blockade"})


def gi_airway_drug_action(action):
    """The exact supported bolus identity, never a prescription suggestion."""
    fields = (("type", "agent", "operation", "rate", "units", "route")
              if action.get("type") == GI_AIRWAY_INFUSION_KIND else ("type", "agent", "dose_mg", "route"))
    return {k: action.get(k) for k in fields}


def gi_airway_drug_key(action):
    return "drug:" + hashlib.sha256(json.dumps(gi_airway_drug_action(action), sort_keys=True,
                                               separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def airway_drug_contributor_type():
    from clinical_core.integration import Contributor, Contribution, register
    from clinical_core.provenance import SourceKind, AvailabilityChange, VasodilationChange
    import math

    @register
    @dataclass(frozen=True)
    class ExplicitAirwayDrug(Contributor):
        kind = SourceKind.INTERVENTION
        type_name = GI_AIRWAY_DRUG_TYPE
        id: str
        start_minute: int
        agent: str
        action_kind: str
        rows: tuple

        def __post_init__(self):
            if (not isinstance(self.id, str) or not self.id or type(self.start_minute) is not int
                    or self.start_minute < 0 or self.action_kind not in GI_AIRWAY_DRUG_KINDS
                    or not isinstance(self.agent, str) or not self.agent or not self.rows):
                raise ValueError("GI_DRUG_WITNESS_INVALID")
            checked = []
            for row in self.rows:
                if not isinstance(row, (list, tuple)) or len(row) != 5:
                    raise ValueError("GI_DRUG_WITNESS_INCOMPLETE_ROW")
                loss, load, hypnosis, motor, analgesia = row
                if (type(loss) not in (int, float) or type(load) not in (int, float)
                        or not math.isfinite(loss) or not math.isfinite(load)
                        or not 0 <= loss <= 1 or load < 0
                        or any(type(v) is not bool for v in (hypnosis, motor, analgesia))):
                    raise ValueError("GI_DRUG_WITNESS_INVALID_COORDINATES")
                if self.action_kind == "neuromuscular_blockade" and (loss or hypnosis or analgesia):
                    raise ValueError("GI_DRUG_MOTOR_BLOCK_IS_NOT_CENTRAL_DEPRESSION_OR_ANALGESIA")
                if self.action_kind == "procedural_sedation" and motor:
                    raise ValueError("GI_DRUG_HYPNOSIS_IS_NOT_NEUROMUSCULAR_BLOCKADE")
                checked.append((float(loss), float(load), hypnosis, motor, analgesia))
            object.__setattr__(self, "rows", tuple(checked))

        def observed_at(self, minute):
            offset = minute - self.start_minute
            if offset <= 0:
                return (0.0, 0.0, False, False, False)
            if offset <= len(self.rows):
                return self.rows[offset - 1]
            if any(self.rows[-1]):
                raise ValueError("GI_DRUG_OBSERVATION_HORIZON_EXHAUSTED")
            return self.rows[-1]

        def contribute(self, state, minute, signals, anchors, profile):
            before, after = self.observed_at(minute - 1), self.observed_at(minute)
            drive = before[0] - after[0]
            tone_load = after[1] - before[1]
            return Contribution(
                availability=(AvailabilityChange(drive, self.source, minute, "explicit central drive witness"),)
                if drive else (),
                vasodilation=(VasodilationChange(tone_load, self.source, minute, "explicit vascular tone load witness"),)
                if tone_load else ())

    return ExplicitAirwayDrug


def gi_airway_drug_witness(action, by_order, *, start_minute):
    identity = action.get("_order_id")
    exact = gi_airway_drug_key(action)
    direct, authored = by_order.get(identity), by_order.get(exact)
    if direct is not None and authored is not None and direct != authored:
        raise ValueError("GI_DRUG_CONFLICTING_WITNESSES")
    declaration = authored if direct is None else direct
    spec = gi_airway_drug_action(action)
    if (not identity or spec["type"] not in GI_AIRWAY_DRUG_KINDS
            or spec["route"] != "IV" or type(spec["dose_mg"]) not in (int, float)
            or not 0 < spec["dose_mg"] < float("inf")
            or not spec["agent"] or action.get("after_result")
            or any(action.get(k) is not None for k in ("dose_mg_per_kg", "administration_duration_min",
                                                       "delivery", "weight_kg"))
            or not isinstance(declaration, dict) or set(declaration) != {"action", "rows"}
            or declaration["action"] != spec):
        raise ValueError("GI_DRUG_EXACT_BOLUS_WITNESS_REQUIRED")
    return airway_drug_contributor_type()(identity, start_minute, spec["agent"], spec["type"], declaration["rows"])


def gi_airway_drug_contributors(mirrored, by_order):
    writers = []
    seen = set()
    for event in mirrored:
        if event.kind not in GI_AIRWAY_DRUG_KINDS:
            continue
        action = {**event.action, "_order_id": event.ledger_order_id}
        receipt = event.receipt
        if (event.ledger_order_id in seen or receipt.get("type") != event.kind
                or receipt.get("source") != "COMMON_CORE_EXPLICIT_AIRWAY_WITNESS"
                or gi_airway_drug_action(receipt) != gi_airway_drug_action(action)
                or not receipt.get("label")):
            raise ValueError("GI_DRUG_SETTLED_RECEIPT_REQUIRED")
        built = gi_airway_drug_witness(action, by_order, start_minute=event.minute)
        seen.add(built.id)
        writers.append(built)
    # No unapproved composition of two effects on the same physiological
    # quantity (or of two independent observations of the same assessment).
    for i, a in enumerate(writers):
        for b in writers[i + 1:]:
            start = max(a.start_minute, b.start_minute) + 1
            stop = min(a.start_minute + len(a.rows), b.start_minute + len(b.rows))
            for minute in range(start, stop + 1):
                if any(x and y for x, y in zip(a.observed_at(minute), b.observed_at(minute))):
                    raise ValueError("GI_DRUG_OVERLAPPING_EFFECT_NOT_REPRESENTED")
            # An unresolved source has no observed continuation; do not
            # pretend that its unknown tail cannot overlap a later source.
            if ((any(a.rows[-1]) and b.start_minute >= a.start_minute + len(a.rows))
                    or (any(b.rows[-1]) and a.start_minute >= b.start_minute + len(b.rows))):
                raise ValueError("GI_DRUG_OBSERVATION_HORIZON_EXHAUSTED")
    return tuple(writers)


# A continuous infusion is an episode of actual settled transitions. Each
# segment contains observations only for its declared horizon, never inferred
# kinetics, and remains on the same core source across rate changes and stop.
GI_AIRWAY_INFUSION_TYPE = "gi_explicit_airway_infusion_witness_v1"
GI_AIRWAY_INFUSION_KIND = "sedation_infusion"


def gi_infusion_rows(rows):
    import math
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError("GI_INFUSION_OBSERVATIONS_REQUIRED")
    for row in rows:
        if not isinstance(row, (list, tuple)) or len(row) != 6:
            raise ValueError("GI_INFUSION_INCOMPLETE_OBSERVATION")
        score = row[5]
        if score is not None and (type(score) not in (int, float) or not math.isfinite(score)
                                  or not 0 <= score <= 10 or row[2] or row[3]):
            raise ValueError("GI_INFUSION_PAIN_REPORT_NOT_ASSESSABLE")
    checked = airway_drug_contributor_type()("validation", 0, "synthetic",
        "procedural_sedation", [row[:5] for row in rows]).rows
    return tuple((*coordinates, None if row[5] is None else float(row[5]))
                 for coordinates, row in zip(checked, rows))


def gi_infusion_spec(action, by_order):
    identity = action.get("_order_id")
    exact = gi_airway_drug_key(action)
    direct, authored = by_order.get(identity), by_order.get(exact)
    if direct is not None and authored is not None and direct != authored:
        raise ValueError("GI_DRUG_CONFLICTING_WITNESSES")
    declaration = authored if direct is None else direct
    spec = gi_airway_drug_action(action)
    op, rate, units = spec["operation"], spec["rate"], spec["units"]
    # Only absolute mass/time, not weight or a conversion to inferred effect.
    if (not identity or spec["type"] != GI_AIRWAY_INFUSION_KIND or not spec["agent"]
            or spec["route"] != "IV" or op not in ("start", "adjust", "stop")
            or (op == "stop" and (rate is not None or units is not None))
            or (op != "stop" and (type(rate) not in (int, float)
                                  or not 0 < rate < float("inf") or units not in ("mg/min", "mg/h")))
            or action.get("after_result") or any(action.get(k) is not None for k in
                ("weight_kg", "weight_basis", "administration_duration_min", "delivery"))
            or not isinstance(declaration, dict)
            or set(declaration) not in ({"action", "rows", "target_order_id"}, {"action", "kinetics", "target_order_id"})
            or declaration["action"] != spec
            or (op == "start" and declaration["target_order_id"] is not None)
            or (op != "start" and (not isinstance(declaration["target_order_id"], str)
                                  or not declaration["target_order_id"]))):
        raise ValueError("GI_INFUSION_EXACT_TRANSITION_WITNESS_REQUIRED")
    model = ({"kinetics": gi_kinetic_parameters(declaration["kinetics"])} if "kinetics" in declaration
             else {"rows": gi_infusion_rows(declaration["rows"])})
    return {"action": spec, **model, "target_order_id": declaration["target_order_id"]}


def airway_infusion_contributor_type():
    from clinical_core.integration import Contributor, Contribution, register
    from clinical_core.provenance import SourceKind, AvailabilityChange, VasodilationChange

    @register
    @dataclass(frozen=True)
    class ExplicitAirwayInfusion(Contributor):
        kind = SourceKind.INTERVENTION
        type_name = GI_AIRWAY_INFUSION_TYPE
        id: str
        start_minute: int
        agent: str
        segments: tuple

        def __post_init__(self):
            if (not isinstance(self.id, str) or not self.id or type(self.start_minute) is not int
                    or self.start_minute < 0 or not isinstance(self.agent, str) or not self.agent
                    or not isinstance(self.segments, (tuple, list)) or not self.segments):
                raise ValueError("GI_INFUSION_INVALID_EPISODE")
            checked = []
            for segment in self.segments:
                if not isinstance(segment, (tuple, list)) or len(segment) != 6:
                    raise ValueError("GI_INFUSION_INVALID_SEGMENT")
                identity, minute, operation, rate, units, rows = segment
                if (not isinstance(identity, str) or not identity or type(minute) is not int
                        or minute < 0 or identity in {s[0] for s in checked}
                        or (operation == "stop" and (rate is not None or units is not None))
                        or (operation != "stop" and (type(rate) not in (float, int)
                            or not 0 < rate < float("inf") or units not in ("mg/min", "mg/h")))):
                    raise ValueError("GI_INFUSION_INVALID_SEGMENT")
                if not checked:
                    if (identity, minute, operation) != (self.id, self.start_minute, "start"):
                        raise ValueError("GI_INFUSION_MISSING_START")
                else:
                    previous = checked[-1]
                    if (operation not in ("adjust", "stop") or previous[2] == "stop"
                            or not previous[1] < minute <= previous[1] + len(previous[5])):
                        raise ValueError("GI_INFUSION_TRANSITION_OUTSIDE_OBSERVED_PREFIX")
                checked.append((identity, minute, operation, rate, units, gi_infusion_rows(rows)))
            object.__setattr__(self, "segments", tuple(checked))

        def segment_at(self, minute):
            return next((segment for segment in reversed(self.segments) if segment[1] < minute), None)

        @property
        def last_observed_minute(self):
            return self.segments[-1][1] + len(self.segments[-1][5])

        def observation_at(self, minute):
            segment = self.segment_at(minute)
            if segment is None:
                return (0.0, 0.0, False, False, False, None)
            offset = minute - segment[1]
            rows = segment[5]
            if offset <= len(rows):
                return rows[offset - 1]
            # No inferred steady state while running. A stopped episode
            # with observed resolution has no remaining effect; a pain
            # report is NEVER carried forward after its own minute.
            if segment[2] == "stop" and not any(rows[-1][:5]):
                return (0.0, 0.0, False, False, False, None)
            raise ValueError("GI_INFUSION_OBSERVATION_HORIZON_EXHAUSTED")

        def observed_at(self, minute):
            return self.observation_at(minute)[:5]

        def analgesia_observed_through(self, minute):
            for index, segment in enumerate(self.segments):
                end = self.segments[index + 1][1] if index + 1 < len(self.segments) else minute
                consumed = max(0, min(minute, end) - segment[1])
                if any(row[4] for row in segment[5][:consumed]):
                    return True
            return False

        def contribute(self, state, minute, signals, anchors, profile):
            before, after = self.observed_at(minute - 1), self.observed_at(minute)
            drive, tone = before[0] - after[0], after[1] - before[1]
            # The episode source is stable even after a new transition.
            return Contribution(
                availability=(AvailabilityChange(drive, self.source, minute,
                                                  "explicit infusion central drive witness"),) if drive else (),
                vasodilation=(VasodilationChange(tone, self.source, minute,
                                                "explicit infusion vascular tone load witness"),) if tone else ())

    return ExplicitAirwayInfusion


def gi_infusion_target(spec, active):
    if spec["action"]["operation"] == "start":
        if active is not None:
            raise ValueError("GI_INFUSION_ALREADY_RUNNING")
        return None
    if active is None or spec["target_order_id"] not in (active["order_id"], active["exact_key"]):
        raise ValueError("GI_INFUSION_TRANSITION_TARGET_MISMATCH")
    return active["order_id"]


def gi_infusion_contributors(mirrored, by_order):
    episodes, active, seen = {}, {}, set()
    for event in mirrored:
        if event.kind != GI_AIRWAY_INFUSION_KIND:
            continue
        action = {**event.action, "_order_id": event.ledger_order_id}
        spec = gi_infusion_spec(action, by_order)
        identity = event.ledger_order_id
        agent = spec["action"]["agent"]
        receipt = event.receipt
        old = active.get(agent)
        target = gi_infusion_target(spec, old)
        op = spec["action"]["operation"]
        episode = identity if op == "start" else old["episode_id"]
        model_kind = "kinetics" if "kinetics" in spec else "rows"
        source = "COMMON_CORE_DECLARED_PKPD" if model_kind == "kinetics" else "COMMON_CORE_EXPLICIT_AIRWAY_WITNESS"
        if (identity in seen or receipt.get("source") != source
                or gi_airway_drug_action(receipt) != spec["action"]
                or not receipt.get("label") or "target_order_id" not in receipt
                or receipt["target_order_id"] != target or receipt.get("episode_id") != episode):
            raise ValueError("GI_INFUSION_SETTLED_RECEIPT_REQUIRED")
        seen.add(identity)
        segment = (identity, event.minute, op, spec["action"]["rate"], spec["action"]["units"], spec[model_kind])
        spec_kind, _, segments = episodes.setdefault(episode, (model_kind, agent, []))
        if spec_kind != model_kind:
            raise ValueError("GI_INFUSION_MODEL_CHANGED_DURING_EPISODE")
        segments.append(segment)
        if op == "stop":
            del active[agent]
        else:
            active[agent] = {"episode_id": episode, "order_id": identity, "exact_key": gi_airway_drug_key(action)}
    if not episodes:
        return ()
    return tuple((airway_kinetic_infusion_type() if kind == "kinetics" else airway_infusion_contributor_type())(
        identity, segments[0][1], agent, tuple(segments))
        for identity, (kind, agent, segments) in episodes.items())


def gi_check_airway_effect_overlap(writers):
    # Reject simultaneous declared effects on one coordinate. Future rows
    # are not administered actions, and an unknown tail cannot be assumed
    # zero: the contributor itself refuses any minute past that horizon.
    if len(writers) > 1 and any(w.type_name == GI_KINETIC_INFUSION_TYPE for w in writers):
        raise ValueError("GI_KINETIC_CONCURRENT_PHARMACODYNAMICS_UNDECLARED")
    def last(writer):
        return (writer.last_observed_minute if writer.type_name == GI_AIRWAY_INFUSION_TYPE
                else writer.start_minute + len(writer.rows))
    for index, a in enumerate(writers):
        for b in writers[index + 1:]:
            for minute in range(max(a.start_minute, b.start_minute) + 1, min(last(a), last(b)) + 1):
                if any(x and y for x, y in zip(a.observed_at(minute), b.observed_at(minute))):
                    raise ValueError("GI_DRUG_OVERLAPPING_EFFECT_NOT_REPRESENTED")


def gi_respiratory_coordinates(state, anchors, profile):
    """Expose the core's existing ventilation/drive, not an inferred effort scale."""
    from clinical_core.derived import respiration, respiratory_drive_composition
    gas = respiration(state, anchors, profile)
    drive = respiratory_drive_composition(state, anchors, profile)
    return {"source": "COMMON_CORE_RESPIRATORY_COMPOSITION",
            "intrinsic_rate": drive.baseline_rr, "acid_drive": drive.acid_drive,
            "hypoxaemic_drive": drive.hypoxaemic_drive, "distress_drive": drive.distress_drive,
            "central_availability": drive.availability,
            "spontaneous_rate_equivalent": drive.expressed_rr,
            "delivered_respiratory_rate": gas.respiratory_rate if state.assisted_support is not None else None,
            "effective_alveolar_ventilation_relative_to_need": gas.ventilation,
            "paco2_mm_hg": gas.paco2, "visible_effort": None, "fatigue": None,
            "mechanical_work": None}


# These optional extensions use the core's existing deterministic contributor
# state. They are deliberately uncalibrated and do not edit a sealed channel.
GI_ORGAN_MODEL_TYPE = "gi_declared_organ_models_v1"
GI_KINETIC_INFUSION_TYPE = "gi_declared_kinetic_infusion_v1"


def _gi_numeric_parameters(value, positive, nonnegative=(), bounded=None):
    import math
    bounded = bounded or {}
    if not isinstance(value, dict) or set(value) != set(positive) | set(nonnegative) | set(bounded):
        raise ValueError("GI_MODEL_INCOMPLETE_PARAMETER_DECLARATION")
    if any(type(v) not in (float, int) or not math.isfinite(v) for v in value.values()):
        raise ValueError("GI_MODEL_NONFINITE_PARAMETER")
    if (any(value[k] <= 0 for k in positive) or any(value[k] < 0 for k in nonnegative)
            or any(not lo <= value[k] <= hi for k, (lo, hi) in bounded.items())):
        raise ValueError("GI_MODEL_PARAMETER_OUTSIDE_DOMAIN")
    return {k: float(v) for k, v in value.items()}


def gi_kinetic_parameters(value):
    return _gi_numeric_parameters(value,
        ("volume_l", "clearance_l_min", "central_ec50_mg_l", "tone_ec50_mg_l"),
        ("tone_max_load",), {"central_max_loss": (0., 1.)})


def gi_organ_parameters(value):
    if not isinstance(value, dict) or not value or not set(value) <= {"renal", "thermal", "respiratory_work"}:
        raise ValueError("GI_ORGAN_MODEL_INVALID_DOMAINS")
    checked = {}
    if "renal" in value:
        # Fixed renal fraction, filtration and reabsorption are a declared
        # simplified model, NOT a measured renal perfusion or renal diagnosis.
        checked["renal"] = _gi_numeric_parameters(value["renal"], ("baseline_ml_min",))
    if "thermal" in value:
        checked["thermal"] = _gi_numeric_parameters(value["thermal"],
            ("heat_capacity_j_k", "conductance_w_k"), ("heat_input_w",),
            {"arrival_c": (-273.15, 100.), "ambient_c": (-273.15, 100.)})
    if "respiratory_work" in value:
        checked["respiratory_work"] = _gi_numeric_parameters(value["respiratory_work"],
            ("tidal_volume_l", "elastance_cm_h2o_l", "resistance_cm_h2o_s_l", "reserve_j"),
            ("recovery_j_min", "assisted_patient_work_j_min"), {"inspiratory_fraction": (.01, .99)})
    return checked


def gi_organ_contributor_type():
    from clinical_core.integration import Contributor, Contribution, register
    from clinical_core.provenance import SourceKind
    from clinical_core.state import FrozenRecord
    from clinical_core.derived import derive, respiratory_drive_composition
    import math

    @register
    @dataclass(frozen=True)
    class GiOrganModels(Contributor):
        kind = SourceKind.DISEASE_MODULE
        type_name = GI_ORGAN_MODEL_TYPE
        id: str
        parameters: dict

        def __post_init__(self):
            if self.id != "gi_declared_organ_models":
                raise ValueError("GI_ORGAN_MODEL_WRONG_SOURCE")
            object.__setattr__(self, "parameters", FrozenRecord(gi_organ_parameters(self.parameters)))

        def contribute(self, state, minute, signals, anchors, profile):
            p, prior = self.parameters, self.own(state)
            record = {}
            if "renal" in p:
                output = derive(state, anchors, profile).output_rel
                rate = p["renal"]["baseline_ml_min"] * output
                record["renal"] = {"production_ml_min": rate,
                    "produced_ml": prior.get("renal", {}).get("produced_ml", 0.) + rate,
                    "systemic_output_rel": output, "renal_flow_model": "FIXED_FRACTION_OF_SYSTEMIC_OUTPUT",
                    "circulating_volume_debit": None}
            if "thermal" in p:
                t = p["thermal"]
                before = prior.get("thermal", {}).get("temperature_c", t["arrival_c"])
                equilibrium = t["ambient_c"] + t["heat_input_w"] / t["conductance_w_k"]
                temperature = before + (equilibrium - before) * (-math.expm1(
                    -60. * t["conductance_w_k"] / t["heat_capacity_j_k"]))
                record["thermal"] = {"temperature_c": temperature,
                    "stored_heat_change_j": t["heat_capacity_j_k"] * (temperature - t["arrival_c"]),
                    "equilibrium_c": equilibrium, "temperature_model": "LUMPED_HEAT_BALANCE",
                    "drug_heat_exchange": None, "transfusion_heat_exchange": None}
            if "respiratory_work" in p:
                r = p["respiratory_work"]
                if state.assisted_support is not None:
                    # An explicit independent patient-muscle input, not
                    # imposed ventilator work or a presumption of passivity.
                    work = r["assisted_patient_work_j_min"]
                    source = "DECLARED_ASSISTED_PATIENT_MUSCLE_WORK"
                else:
                    rr = respiratory_drive_composition(state, anchors, profile).expressed_rr
                    if rr <= 0:
                        work = 0.
                    else:
                        ti_s = 60. * r["inspiratory_fraction"] / rr
                        vt = r["tidal_volume_l"]
                        # Constant inspiratory flow, linear elastance and
                        # resistance. cmH2O*L -> joules (unit conversion).
                        elastic = .5 * r["elastance_cm_h2o_l"] * vt ** 2
                        resistive = r["resistance_cm_h2o_s_l"] * vt ** 2 / ti_s
                        work = (elastic + resistive) * rr * .0980665
                    source = "SPONTANEOUS_FIXED_TIDAL_VOLUME_LINEAR_MECHANICS"
                old_reserve = prior.get("respiratory_work", {}).get("reserve_j", r["reserve_j"])
                reserve = min(r["reserve_j"], max(0., old_reserve + r["recovery_j_min"] - work))
                record["respiratory_work"] = {"work_input_j_min": work, "reserve_j": reserve,
                    "unmet_work_j_min": max(0., work - old_reserve - r["recovery_j_min"]),
                    "reserve_fraction": reserve / r["reserve_j"], "exhausted_model_reserve": reserve == 0.,
                    "work_model": source, "visible_effort": None, "ventilation_feedback": None}
            return Contribution(internal=FrozenRecord(record))

    return GiOrganModels


def gi_organ_reading(state, contributors):
    matches = [c for c in contributors if c.type_name == GI_ORGAN_MODEL_TYPE]
    if not matches:
        return None
    if len(matches) != 1:
        raise ValueError("GI_ORGAN_MODEL_DUPLICATE_SOURCE")
    model = matches[0]
    record = model.own(state).to_dict()
    if state.minute == 0:
        # Arrival has no produced urine or completed minute of work.
        if "renal" in model.parameters:
            record["renal"] = {"production_ml_min": None, "produced_ml": 0.,
                "systemic_output_rel": None, "renal_flow_model": "FIXED_FRACTION_OF_SYSTEMIC_OUTPUT",
                "circulating_volume_debit": None}
        if "thermal" in model.parameters:
            t = model.parameters["thermal"]
            record["thermal"] = {"temperature_c": t["arrival_c"], "stored_heat_change_j": 0.,
                "equilibrium_c": t["ambient_c"] + t["heat_input_w"] / t["conductance_w_k"],
                "temperature_model": "LUMPED_HEAT_BALANCE", "drug_heat_exchange": None,
                "transfusion_heat_exchange": None}
        if "respiratory_work" in model.parameters:
            record["respiratory_work"] = {"work_input_j_min": None, "unmet_work_j_min": None,
                "reserve_j": model.parameters["respiratory_work"]["reserve_j"], "reserve_fraction": 1.,
                "exhausted_model_reserve": False, "work_model": "NO_COMPLETED_MINUTE",
                "visible_effort": None, "ventilation_feedback": None}
    if set(record) != set(model.parameters):
        raise ValueError("GI_ORGAN_MODEL_MISSING_CORE_STATE")
    return {"source": model.source.key, "clinical_validation": False, **record}


def airway_kinetic_infusion_type():
    from clinical_core.integration import Contributor, Contribution, register
    from clinical_core.provenance import SourceKind, AvailabilityChange, VasodilationChange
    from clinical_core.state import FrozenRecord
    import math

    @register
    @dataclass(frozen=True)
    class DeclaredKineticInfusion(Contributor):
        kind = SourceKind.INTERVENTION
        type_name = GI_KINETIC_INFUSION_TYPE
        id: str
        start_minute: int
        agent: str
        segments: tuple

        def __post_init__(self):
            if (not isinstance(self.id, str) or not self.id or not isinstance(self.agent, str)
                    or not self.agent or type(self.start_minute) is not int or self.start_minute < 0
                    or not self.segments):
                raise ValueError("GI_KINETIC_INFUSION_BAD_EPISODE")
            checked = []
            for segment in self.segments:
                identity, minute, operation, rate, units, coefficients = segment
                p = gi_kinetic_parameters(dict(coefficients))
                if (not isinstance(identity, str) or not identity or type(minute) is not int
                        or minute < 0 or identity in {s[0] for s in checked}
                        or (operation == "stop" and (rate is not None or units is not None))
                        or (operation != "stop" and (type(rate) not in (float, int)
                            or not 0 < rate < float("inf") or units not in ("mg/min", "mg/h")))):
                    raise ValueError("GI_KINETIC_INFUSION_BAD_TRANSITION")
                if not checked:
                    if (identity, minute, operation) != (self.id, self.start_minute, "start"):
                        raise ValueError("GI_KINETIC_INFUSION_MISSING_START")
                elif (operation not in ("adjust", "stop") or checked[-1][2] == "stop"
                      or minute <= checked[-1][1] or p != dict(checked[0][5])):
                    raise ValueError("GI_KINETIC_INFUSION_AMBIGUOUS_TRANSITION")
                checked.append((identity, minute, operation, rate, units, FrozenRecord(p)))
            object.__setattr__(self, "segments", tuple(checked))

        def segment_at(self, minute):
            return next((segment for segment in reversed(self.segments) if segment[1] < minute), None)

        def concentration_at(self, minute):
            # One compartment, zero initial drug mass, exact propagation
            # for each piecewise constant input. No authored effect time series.
            concentration = 0.
            p = self.segments[0][5]
            k = p["clearance_l_min"] / p["volume_l"]
            for i, segment in enumerate(self.segments):
                end = min(minute, self.segments[i+1][1]) if i+1 < len(self.segments) else minute
                duration = end - segment[1]
                if duration <= 0:
                    break
                rate = 0. if segment[2] == "stop" else segment[3] / (60. if segment[4] == "mg/h" else 1.)
                fraction = -math.expm1(-k * duration)
                concentration = concentration * math.exp(-k * duration) + rate / p["clearance_l_min"] * fraction
            return concentration

        def observation_at(self, minute):
            c = self.concentration_at(minute)
            p = self.segments[0][5]
            # Continuous model coordinates only. No categorical hypnosis,
            # motor response, analgesia or patient-reported pain is inferred.
            return (p["central_max_loss"] * c / (p["central_ec50_mg_l"] + c),
                    p["tone_max_load"] * c / (p["tone_ec50_mg_l"] + c),
                    False, False, False, None)

        def observed_at(self, minute):
            return self.observation_at(minute)[:5]

        def analgesia_observed_through(self, minute):
            return False

        def contribute(self, state, minute, signals, anchors, profile):
            before, after = self.observed_at(minute-1), self.observed_at(minute)
            drive, tone = before[0]-after[0], after[1]-before[1]
            return Contribution(
                availability=(AvailabilityChange(drive, self.source, minute,
                    "declared one-compartment concentration-effect model"),) if drive else (),
                vasodilation=(VasodilationChange(tone, self.source, minute,
                    "declared one-compartment concentration-effect model"),) if tone else ())

    return DeclaredKineticInfusion
