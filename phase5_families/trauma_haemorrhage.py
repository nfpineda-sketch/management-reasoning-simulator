"""La familia del trauma con shock sobre el núcleo común: el primer déficit de volumen EXPLÍCITO del proyecto.

QUÉ RESUELVE. De las doce familias del banco, `trauma` y `renal_colic` eran las dos sin adaptador. Medido, la que
puede migrar es ésta, y por cuatro razones que no son una preferencia:

1. **la compuerta de la secuencia única la acepta.** `trauma_limb_hemorrhage_27m` ofrece **3** manejos que la sala
   distingue de esperar sin intervenir --el máximo del banco, por encima de los 2 de la hemorragia digestiva--, y
   `renal_colic` ofrece **1** en sus dos arribos, así que la compuerta la **rechaza**
   (`test_remaining_families_analysis.py`, serie A);
2. **la cadena del núcleo ya existe entera.** Es la misma migración que la hemorragia digestiva ya hizo: sangre
   entera que sale de la circulación (`BloodProcess.WHOLE_BLOOD_LOSS`), y de ahí la presión, la frecuencia, el
   relleno capilar, el lactato y la hemoglobina siguen **en el núcleo**. Esta capa no reproduce la ecuación de la
   sala, que mueve la PAS, la FC y el relleno **directamente** desde una fracción de déficit;
3. **ninguna magnitud se inventa.** La tasa por fuente, el residual tras el control, cuánto controla cada medida, la
   reducción del ácido tranexámico y el volumen circulante son **magnitudes ya autorizadas de la sala**
   (`trauma_hemorrhage.py`, decisiones docentes del 2026-09-23 y 2026-09-29), reutilizadas sin tocarlas, igual que
   `phase5_families.distributive` reutiliza las de `anaphylaxis_reaction.py`;
4. **estrena un mecanismo del núcleo que nadie estrenaba.** `trauma.arrival_deficit` (0,14 y 0,16) es el **único**
   déficit de volumen de llegada que el banco escribe como número en las doce familias. Con él, esta familia es la
   primera que declara la referencia euvolémica del núcleo (`Anchors.reference_preload_fraction`), de modo que
   `clinical_core.derived.arrival_volume_deficit` deja de devolver `None` por primera vez en el proyecto: hasta hoy
   el propio núcleo anotaba «not declared: no euvolemic reference, so no explicit volume deficit» para **todos** los
   casos del banco.

LO QUE **NO** HACE. No edita `clinical_core/`. No elige testigo, magnitud ni mapeo. `live = False` y la autoridad de
ejecución sigue apagada (`COMMON_CORE_RUNTIME_AUTHORITY = False`). No toca ninguna pantalla, ni la puntuación, ni el
lector de órdenes, ni ninguna concesión, ni ninguna instantánea. Registrar no es certificar, y certificar no sería
validar clínicamente. Ninguna persona docente ha revisado ninguna trayectoria de esta familia.

LA MAGNITUD QUE **NO** ESTÁ IDENTIFICADA, y por qué se deja con región y testigos en vez de elegirla. La sala no tiene
curva de precarga: mueve los observables desde una fracción del volumen circulante de 5 000 mL y declara la parada
en el 50 %. El núcleo sí la tiene, y **dónde se sienta un arribo hipovolémico en ella** es exactamente el valor que el
propio núcleo marca `PROVISIONAL` y «TBD» (`derived.PARAMETERS['arrival_preload_fraction']`). Con el valor
comprometido --0,50 para todo paciente-- el llenado de llegada es de unos 577 mL-eq, y una herida arterial de
miembro, a los 145 mL/min que la sala autoriza, lo vacía en cuatro minutos. Esta capa **no elige** el valor: declara
la región `TRAUMA_ARRIVAL_PRELOAD_REGION`, con tres testigos transparentes que son esquinas **derivadas de números ya
autorizados** y no valores nuevos, y mide qué hace cada uno. Ninguno está elegido, ninguno es preferido y ninguno es
verdad clínica.

LO QUE EL BANCO DECLARA, Y LO QUE NO. Los dos casos declaran su déficit de llegada y sus fuentes. Ninguno declara una
reserva de bomba, un potasio ni una gravedad de llegada de la **entrega de oxígeno**: por eso el hueco de la
frecuencia cardíaca de llegada --el núcleo predice 86 bpm contra los 132 autorizados-- **sigue abierto en esta
familia igual que en las demás**, y declarar el déficit de volumen **no** lo cierra: la señal aguda que mueve la
frecuencia lee la entrega de oxígeno (`derived.acute_deficit_signal`), no el volumen. Medirlo y decirlo es la
diferencia entre migrar una familia y afirmar que se migró.
"""
from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass
from typing import Mapping, Sequence

from clinical_core.integration import Contribution, Contributor, Signal, register
from clinical_core.provenance import BloodFlow, BloodProcess, CoreEvent, SourceKind
from clinical_core.state import CoreInvariantError

from clinical_core import acs_reference as ar

import runtime_shadow_families as fam
import phase5_families.arrival as arrival

FAMILY = "trauma"
#: Los dos casos del banco, en el orden en que el banco los tiene.
CASES = ("trauma_limb_hemorrhage_27m", "trauma_hemothorax_41m")

PROVISIONAL = "PROVISIONAL_CANDIDATE_OF_THIS_LAYER_NOT_A_CHOSEN_MAGNITUDE"
WITNESS_NAMES = fam.WITNESS_NAMES
DEFAULT_WITNESS = "CENTER_REFERENCE"

#: El prefijo de la señal del control de una fuente. El **nombre** lleva la anatomía y la medida, porque
#: `clinical_core.integration.Signal` no transporta carga útil: lleva nombre, fuente y minuto. Las dos listas de las
#: que sale el nombre son **cerradas** y de la sala (`trauma_hemorrhage.BLEED_ML_PER_MIN` y `MEASURE_CONTROL`), así
#: que el producto es finito y esta capa no inventa ningún nombre.
CONTROL_SIGNAL = "p5_haemorrhage_control"
#: La señal del ácido tranexámico. Una sola: la sala le da una reducción de todo el paciente, no de una fuente.
TXA_SIGNAL = "p5_tranexamic_acid"


def _room():
    import trauma_hemorrhage
    return trauma_hemorrhage


def control_signal_name(source: str, measure: str) -> str:
    """El nombre de la señal de una medida sobre una fuente. Falla cerrado ante una fuente o una medida que la sala
    no declara: una medida nueva es una decisión docente, no un nombre que esta capa pueda escribir."""
    room = _room()
    if source not in room.BLEED_ML_PER_MIN:
        raise CoreInvariantError(f"{source!r} no es una fuente que la sala declare: {sorted(room.BLEED_ML_PER_MIN)}")
    if measure not in room.MEASURE_CONTROL:
        raise CoreInvariantError(f"{measure!r} no es una medida que la sala declare: {sorted(room.MEASURE_CONTROL)}")
    return f"{CONTROL_SIGNAL}:{source}:{measure}"


def control_signal_names() -> frozenset:
    """El producto cerrado de las fuentes por las medidas, más la vía de la fuente torácica y la pélvica, que la
    sala controla por un procedimiento y no por una medida de la herida."""
    room = _room()
    names = {f"{CONTROL_SIGNAL}:{source}:{measure}"
             for source in room.BLEED_ML_PER_MIN for measure in room.MEASURE_CONTROL}
    names |= {f"{CONTROL_SIGNAL}:{source}:{PROCEDURE}" for source in room.BLEED_ML_PER_MIN}
    return frozenset(names)


#: La "medida" de un procedimiento: el control que la sala le da a un drenaje torácico o a una faja pélvica es 1,0 de
#: la fuente, y lo que queda es el residual de la propia fuente. No es una magnitud nueva: es `control(f, "thoracic",
#: 1.0)` y `control(f, "pelvic", 1.0)` tal como `family_engine` ya las llama.
PROCEDURE = "procedure"


def _finite(value, what: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise CoreInvariantError(f"{what} debe ser un número")
    if not math.isfinite(number):
        raise CoreInvariantError(f"{what} debe ser finito")
    return number


def _fraction(value, what: str) -> float:
    number = _finite(value, what)
    if not 0.0 <= number <= 1.0:
        raise CoreInvariantError(f"{what} es una fracción entre 0 y 1")
    return number


# == El escritor de la familia: una sola cosa, la sangre que sale =================================================

@register
@dataclass(frozen=True)
class TraumaHaemorrhage(Contributor):
    """La hemorragia del trauma: posee sus fuentes y escribe **una** cosa, sangre entera que sale de la circulación.

    Es la misma salida que `clinical_core.modules.gi_haemorrhage.GIHaemorrhage` --un flujo de sangre entera, de modo
    que el estado compartido saca volumen y glóbulos **juntos**, a la composición del momento-- y por eso la presión,
    la frecuencia, el relleno capilar, el lactato y la hemoglobina llegan **por el núcleo** y no de aquí.

    Lo que esta clase **no** hace, y es el cambio frente al motor heredado: no escribe ningún observable. La sala
    resta la PAS, suma la FC y sube el relleno desde su propia fracción de déficit (`trauma_hemorrhage.observables`);
    el núcleo no reproduce esa ecuación.

    Las tres entradas que modulan la tasa son de la sala y se le pasan construidas, nunca se leen aquí de un módulo
    global: la tasa por fuente, el residual tras el control de esa fuente y la reducción del ácido tranexámico.
    """

    kind = SourceKind.DISEASE_MODULE
    type_name = "p5_trauma_haemorrhage"

    id: str
    #: {fuente: mL/min a severidad plena x la severidad que el caso declara}. De `BLEED_ML_PER_MIN` x `sources`.
    rates_ml_per_min: Mapping[str, float]
    #: {fuente: fracción que sigue sangrando con la fuente totalmente controlada}. De `RESIDUAL_AFTER_CONTROL`.
    residual_after_control: Mapping[str, float]
    #: {medida: cuánto de la fuente controla}. De `MEASURE_CONTROL`, más el procedimiento, que controla 1,0.
    control_of_measure: Mapping[str, float]
    #: La reducción de todo el paciente del ácido tranexámico y su ventana, de la sala.
    txa_reduction: float
    txa_window_min: int

    def __post_init__(self):
        if not self.rates_ml_per_min:
            raise CoreInvariantError("una hemorragia de trauma declara al menos una fuente")
        for source, rate in self.rates_ml_per_min.items():
            if _finite(rate, f"la tasa de {source!r}") < 0.0:
                raise CoreInvariantError("una tasa de sangrado no es negativa")
            if source not in self.residual_after_control:
                raise CoreInvariantError(f"la fuente {source!r} no declara su residual tras el control")
        for source, residual in self.residual_after_control.items():
            _fraction(residual, f"el residual de {source!r}")
        for measure, share in self.control_of_measure.items():
            _fraction(share, f"el control de {measure!r}")
        _fraction(self.txa_reduction, "la reducción del ácido tranexámico")
        if isinstance(self.txa_window_min, bool) or not isinstance(self.txa_window_min, int) \
                or self.txa_window_min < 1:
            raise CoreInvariantError("la ventana del ácido tranexámico es un número de minutos >= 1")

    @property
    def responds_to(self) -> frozenset:                       # type: ignore[override]
        return frozenset({TXA_SIGNAL}) | frozenset(
            f"{CONTROL_SIGNAL}:{source}:{measure}"
            for source in self.rates_ml_per_min for measure in self.control_of_measure)

    def controlled(self, source: str, signals: Sequence, minute: int) -> float:
        """Cuánto de una fuente está controlado al final de `minute`: **la mejor** medida aplicada, nunca una suma.

        Es la regla `TD-31` de la sala, textual: «a source holds the best control applied to it, so repeating,
        maintaining or rewording pressure, or packing with pressure, never adds up to a tourniquet».
        """
        best = 0.0
        for measure, share in self.control_of_measure.items():
            name = f"{CONTROL_SIGNAL}:{source}:{measure}"
            if name not in self.responds_to:
                continue
            for signal in self.heard(signals, name):
                if signal.since_minute <= minute:
                    best = max(best, float(share))
        return min(1.0, best)

    def txa_active(self, signals: Sequence, minute: int) -> bool:
        return any(signal.since_minute <= minute <= signal.since_minute + self.txa_window_min
                   for signal in self.heard(signals, TXA_SIGNAL))

    def bleeding_ml_per_min(self, signals: Sequence, minute: int) -> float:
        """Lo que se pierde este minuto, de cada fuente que sigue abierta. La misma fórmula de la sala
        (`trauma_hemorrhage.bleeding_ml_per_min`), con sus mismas magnitudes."""
        total = 0.0
        for source, rate in self.rates_ml_per_min.items():
            residual = 1.0 - self.controlled(source, signals, minute) * (
                1.0 - float(self.residual_after_control[source]))
            total += float(rate) * residual
        if self.txa_active(signals, minute):
            total *= (1.0 - float(self.txa_reduction))
        return total

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        own = self.own(state)
        lost = self.bleeding_ml_per_min(signals, int(minute))
        controlled = {source: self.controlled(source, signals, int(minute)) for source in self.rates_ml_per_min}
        stopped = tuple(sorted(source for source, share in controlled.items()
                               if share >= 1.0 and float(self.residual_after_control[source]) == 0.0))
        events = ()
        announced = tuple(own.get("sources_stopped") or ())
        fresh = tuple(source for source in stopped if source not in announced)
        if fresh:
            events = tuple(CoreEvent("source_controlled", self.source, minute, "significant", "intervention",
                                     "not applicable",
                                     f"the {source} bleeding is stopped") for source in fresh)
        blood = ()
        if lost > 0:
            why = "untreated" if not any(controlled.values()) else "reduced by the control applied"
            blood = (BloodFlow(BloodProcess.WHOLE_BLOOD_LOSS, lost, self.source, minute,
                               f"whole blood lost from the trauma source(s) ({why})", ()),)
        return Contribution(blood=blood, events=events,
                            internal=own.updated(sources_stopped=stopped,
                                                 bleeding_ml_per_min=lost))


@register
@dataclass(frozen=True)
class HaemorrhageControl(Contributor):
    """Una medida de control sobre una fuente: **publica la señal y no escribe nada**.

    Lo que la medida hace lo decide quien la oye, que es el escritor de la familia --la misma separación que la
    adrenalina intramuscular de la familia distributiva y el tratamiento del edema.
    """

    kind = SourceKind.INTERVENTION
    type_name = "p5_haemorrhage_control"

    id: str
    begins_at_minute: int
    anatomical_source: str
    measure: str

    def __post_init__(self):
        if isinstance(self.begins_at_minute, bool) or not isinstance(self.begins_at_minute, int) \
                or self.begins_at_minute < 1:
            raise CoreInvariantError("una medida de control se aplica en un minuto >= 1")
        control_signal_name(self.anatomical_source,
                            self.measure if self.measure != PROCEDURE else next(iter(_room().MEASURE_CONTROL)))

    @property
    def signal_name(self) -> str:
        return f"{CONTROL_SIGNAL}:{self.anatomical_source}:{self.measure}"

    def signals(self, minute):
        if minute < self.begins_at_minute:
            return ()
        return (Signal(self.signal_name, self.source, self.begins_at_minute),)

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        if minute != self.begins_at_minute:
            return Contribution()
        return Contribution(events=(CoreEvent(
            "treatment_started", self.source, minute, "info", "intervention", "not applicable",
            f"{self.measure} applied to the {self.anatomical_source} source"),))


@register
@dataclass(frozen=True)
class TranexamicAcid(Contributor):
    """El ácido tranexámico: **publica la señal y no escribe nada**. No es un hemostático y nunca cierra una fuente;
    la sala le da una reducción modesta de todo el paciente dentro de una ventana, y ésa es la que el escritor lee."""

    kind = SourceKind.INTERVENTION
    type_name = "p5_tranexamic_acid"

    id: str
    begins_at_minute: int

    def __post_init__(self):
        if isinstance(self.begins_at_minute, bool) or not isinstance(self.begins_at_minute, int) \
                or self.begins_at_minute < 1:
            raise CoreInvariantError("una dosis de ácido tranexámico empieza en un minuto >= 1")

    def signals(self, minute):
        if minute < self.begins_at_minute:
            return ()
        return (Signal(TXA_SIGNAL, self.source, self.begins_at_minute),)

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        if minute != self.begins_at_minute:
            return Contribution()
        return Contribution(events=(CoreEvent("treatment_started", self.source, minute, "info", "intervention",
                                              "not applicable", "tranexamic acid given"),))


# == La región del arribo hipovolémico: tres esquinas, ninguna elegida ===========================================

#: La única cantidad de esta familia que **no está identificada**: dónde se sienta un arribo hipovolémico en la curva
#: de precarga del núcleo. El propio núcleo la marca `PROVISIONAL` y «TBD»; la sala no tiene curva, así que la
#: pregunta no se le puede hacer. Las tres esquinas son **derivadas** de números ya autorizados y ninguna es un valor
#: nuevo. Ninguna está elegida, ninguna es preferida y ninguna es verdad clínica.
TRAUMA_ARRIVAL_PRELOAD_REGION = {
    "LOW": ("el valor comprometido del perfil (`arrival_preload_fraction`), que es el que hoy recibe TODO paciente "
            "del banco: el arribo tiene el llenado más pequeño de las tres esquinas y, por tanto, la menor reserva "
            "antes de que el gasto efectivo llegue a cero"),
    "CENTER_REFERENCE": ("el llenado que deja exactamente la reserva que la sala declara entre el déficit de llegada "
                         "del caso y su propia parada circulatoria (`ARREST_DEFICIT_FRACTION` x `BLOOD_VOLUME_ML`). "
                         "Iguala «gasto efectivo cero en el núcleo» con «parada por hemorragia en la sala», que es "
                         "una DECISIÓN DE MODELADO que nadie tomó y por eso es un testigo y no una elección"),
    "HIGH": ("el llenado que deja todo el volumen circulante que la sala declara menos el déficit de llegada: la "
             "esquina superior, donde el núcleo sale de los límites de su propio estado de sangre antes que por el "
             "gasto. Es una esquina declarada, no un valor plausible"),
}
REGION_STATUS = ("DEVELOPMENT_REGION_OF_THIS_LAYER: ningún testigo elegido, ninguno aprobado, ninguno validado "
                 "clínicamente y ninguna persona docente ha revisado ninguna trayectoria de esta familia")


def _filling_of(fraction: float, profile) -> float:
    """El llenado efectivo (mL-eq) de una posición de la curva. La misma expresión del núcleo
    (`clinical_core.derived.arrival_filling`), leída y no reescrita."""
    return -float(profile.preload_curve_scale_ml) * math.log1p(-float(fraction))


def _fraction_of(filling_ml: float, profile) -> float:
    """La inversa: la posición de la curva cuyo llenado es `filling_ml`. Álgebra de la expresión del núcleo, no una
    magnitud: `filling = -S log(1 - p)`, luego `p = 1 - exp(-filling / S)`."""
    return 1.0 - math.exp(-float(filling_ml) / float(profile.preload_curve_scale_ml))


def authored_deficit(case_id: str) -> float:
    """El déficit de volumen de llegada que el caso escribe. Falla cerrado si el caso no lo escribe: inventarle uno
    sería exactamente lo que esta capa no hace."""
    case = arrival.bank_case(FAMILY, case_id)
    block = (case.get("engine") or {}).get("trauma") or {}
    if "arrival_deficit" not in block:
        raise CoreInvariantError(f"{case_id!r} no declara `arrival_deficit`: esta capa no le inventa uno")
    return _fraction(block["arrival_deficit"], "el déficit de volumen de llegada")


def authored_sources(case_id: str) -> dict:
    """Las fuentes que el caso declara, con su severidad, filtradas por las que la sala sabe sangrar."""
    room = _room()
    case = arrival.bank_case(FAMILY, case_id)
    declared = ((case.get("engine") or {}).get("trauma") or {}).get("sources") or {}
    found = {str(name): float(weight) for name, weight in declared.items()
             if str(name) in room.BLEED_ML_PER_MIN and float(weight) > 0}
    if not found:
        raise CoreInvariantError(f"{case_id!r} no declara ninguna fuente que la sala sepa sangrar")
    return found


def witness(name: str, case_id: str, profile=None) -> dict:
    """Las dos posiciones de la curva de un testigo: dónde se sienta el arribo y dónde está la euvolemia.

    La **referencia euvolémica** no es una magnitud de esta capa: sale por álgebra de la posición del arribo y del
    déficit que el caso escribe, de modo que `clinical_core.derived.arrival_volume_deficit` devuelve exactamente los
    mL que el banco autorizó. Se comprueba redondeando el viaje de ida y vuelta.
    """
    if name not in WITNESS_NAMES:
        raise CoreInvariantError(f"{name!r} no es un testigo de la región: {list(WITNESS_NAMES)}")
    room = _room()
    profile = ar.common_profile() if profile is None else profile
    deficit = authored_deficit(case_id)
    deficit_ml = deficit * float(room.BLOOD_VOLUME_ML)
    if name == "LOW":
        preload = float(profile.arrival_preload_fraction)
    elif name == "CENTER_REFERENCE":
        preload = _fraction_of((float(room.ARREST_DEFICIT_FRACTION) - deficit) * float(room.BLOOD_VOLUME_ML), profile)
    else:
        preload = _fraction_of((1.0 - deficit) * float(room.BLOOD_VOLUME_ML), profile)
    reference = _fraction_of(_filling_of(preload, profile) + deficit_ml, profile)
    return {"witness": name, "case_id": case_id, "preload_fraction": preload,
            "reference_preload_fraction": reference,
            "authored_deficit": deficit, "authored_deficit_ml": deficit_ml,
            "arrival_filling_ml": _filling_of(preload, profile),
            "what_it_is": TRAUMA_ARRIVAL_PRELOAD_REGION[name], "status": REGION_STATUS}


#: De dónde sale cada número que esta capa usa. Un valor sin fila aquí no se escribe.
PROVENANCE = {
    "arrival_deficit": "clinical_cases: engine.trauma.arrival_deficit, declarado por el caso (0,14 y 0,16); el ÚNICO "
                       "déficit de volumen de llegada que el banco escribe como número en las doce familias",
    "sources": "clinical_cases: engine.trauma.sources, declarado por el caso",
    "bleed_ml_per_min": "trauma_hemorrhage.BLEED_ML_PER_MIN: magnitud docente ya autorizada de la sala, reutilizada "
                        "sin cambiarla (decisión del 2026-09-23, la x de xABCDE)",
    "residual_after_control": "trauma_hemorrhage.RESIDUAL_AFTER_CONTROL: la misma, reutilizada; el 0,55 de la fuente "
                              "torácica es la razón medida por la que un drenaje no deja correr una hora",
    "measure_control": "trauma_hemorrhage.MEASURE_CONTROL: la misma (C7-06, docentes 2026-09-29), con la regla TD-31 "
                       "de la mejor medida y nunca una suma",
    "txa": "trauma_hemorrhage.TXA_REDUCTION y TXA_WINDOW_MIN: las mismas",
    "blood_volume_ml": "trauma_hemorrhage.BLOOD_VOLUME_ML = 5000: la misma",
    "arrest_fraction": "trauma_hemorrhage.ARREST_DEFICIT_FRACTION = 0,50: la misma, leída SÓLO para derivar una "
                       "esquina de la región y nunca para terminar un encuentro",
    "preload_curve_scale_ml": "clinical_core.derived.CoreProfile.preload_curve_scale_ml, el perfil comprometido",
    "arrival_preload_fraction": f"{PROVISIONAL}: `clinical_core.derived.PARAMETERS` lo marca PROVISIONAL y «TBD»; "
                                "esta capa NO lo elige y declara la región y sus tres testigos",
    "reference_preload_fraction": "derivada por álgebra de la posición del arribo y del déficit autorizado: no es "
                                  "una magnitud de esta capa y el viaje de ida y vuelta se comprueba",
}

#: Lo que el núcleo **no** debe reproducir de la sala, dicho una vez.
WHAT_THE_CORE_MUST_NOT_REPRODUCE = (
    "la sala resta la PAS, suma la FC y sube el relleno DIRECTAMENTE desde su fracción de déficit "
    "(`trauma_hemorrhage.observables`: SHOCK_SBP_AT_FULL, SHOCK_HR_AT_FULL, SHOCK_CRT_AT_FULL). El núcleo no "
    "reproduce esa ecuación: saca sangre entera de la circulación y deja que la presión, la frecuencia, el relleno, "
    "el lactato y la hemoglobina sigan por sus propias vías. Que las dos cifras no coincidan NO es un defecto de "
    "esta capa: es la diferencia que una migración hace visible")


# == El adaptador registrado =====================================================================================

class TraumaAdapter(fam.RuntimeFamilyAdapter):
    """El trauma con shock sobre el núcleo común. Registrado con la autoridad de ejecución **apagada**.

    Mapea al núcleo la sangre y el cristaloide por la **misma** implementación común que la hemorragia digestiva, el
    oxígeno por la vía común de oxigenación, y el control de la hemorragia, el ácido tranexámico, la descompresión
    torácica y la faja pélvica por los escritores de esta capa. Declara los demás.
    """

    family = FAMILY
    version = "trauma_haemorrhage/P14-1"
    #: *[`TD-960`]* Si el punto de desarrollo **elige un valor** en cada llamada. Medido, no afirmado:
    #: `test_adapter_point_contract.py` lo vuelve a derivar llamando con los cuatro nombres declarados.
    reads_point = {"anchors": True, "writers": False, "profile": False}
    cases = CASES
    live = False
    maps = ("blood", "fluid", "oxygen", "hemorrhage_control", "tranexamic_acid", "chest_decompression",
            "pelvic_binder")
    gaps_declared = {
        "intubation": fam.NIV_GAP,
        "niv": fam.NIV_GAP,
        "bag_mask": fam.NIV_GAP,
        "procedural_sedation": "sedation has no core target in this family: the room drops the pressure by a dose "
                               "rule of its own (family_engine.SEDATION_BP_DROP_PER_MG) and the core has no writer "
                               "for a drug that lowers pressure without a tone coordinate",
        "opioid_analgesia": "analgesia has no core target: pain is not a core quantity, and the systemic stress its "
                            "candidate input would feed (`pain_to_stress`) is UNSET and not approved",
        "vascular_access": "not a physiological order",
        "disposition": "not a physiological order",
    }
    #: Una acción DEFINITIVA de esta familia que el núcleo no recibe, con el motivo. `consult` no está en
    #: `gaps_declared` porque la capa compartida ya la clasifica como no fisiológica
    #: (`clinical_core.legacy_adapter.NOT_PHYSIOLOGICAL`) y entonces no llega a la rama del hueco: declararla ahí
    #: sería una fila muerta. El motivo se dice igual, que es lo que una revisión necesita leer.
    DEFINITIVE_ACTIONS_WITHOUT_A_CORE_CONTRIBUTOR = {
        "consult": ("the core receives the COMPLETION of a logistic process, and the definitive treatment this "
                    "family's consult leads to is a theatre the engine does not have (trauma_hemorrhage: \"the "
                    "treatment is a theatre this engine does not have\"); the order itself is classified "
                    "non-physiological by the shared layer, so it never reaches the gap branch"),
    }
    #: Lo que una orden mapeada lleva y el contribuyente NO lee. Declarado, nunca en silencio.
    NOT_READ = {
        "hemorrhage_control": ("the site described in the order text: the source is the anatomical one the CASE "
                               "declares, never one parsed from the order",),
        "tranexamic_acid": ("dose_mg", "route"),
        "blood": ("the haemorrhagic deficit rule of the room (TD-33): the core derives the haemoglobin from the "
                  "shared blood state and reads no replacement fraction",),
        "fluid": ("CRYSTALLOID_REPLACEMENT_FRACTION: the crystalloid kernel is the common one",),
    }
    #: El testigo de la región del arribo hipovolémico con el que se construyó. Ninguno elegido: el registrado lleva
    #: el **comprometido** (`LOW`), que es lo que hoy recibe todo paciente del banco, para que registrar no cambie
    #: ninguna cifra de nadie.
    preload_witness: str = "LOW"

    @classmethod
    def development(cls, *, witness_name: str = DEFAULT_WITNESS) -> "TraumaAdapter":
        """Un adaptador de desarrollo con UN testigo de la región. Nunca registrado."""
        if witness_name not in WITNESS_NAMES:
            raise CoreInvariantError(f"{witness_name!r} no es un testigo de la región: {list(WITNESS_NAMES)}")
        adapter = cls()
        adapter.preload_witness = witness_name
        adapter.version = f"{cls.version}+preload/{witness_name}"
        return adapter

    # -- el arribo, con su negativa declarada --------------------------------------------------------------------

    def arrival_refusals(self, case_id: str) -> list:
        return arrival.refusals(self.family, case_id)

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        """El arribo autorizado, con el déficit de volumen EXPLÍCITO que esta familia es la primera en declarar.

        La posición del arribo y la referencia euvolémica salen del testigo; los observables autorizados se copian
        tal como están. Que declarar las dos **no** cambia lo que el residente ve en el minuto 0 no se afirma: lo
        comprueba el propio núcleo (`check_arrival_reconstruction`) y una invariante de esta familia.
        """
        point = fam.require_point(point, family=self.family, call="anchors")
        values = witness(self.preload_witness, case_id)
        return arrival.anchors(self.family, case_id,
                               fam.arrival_point(point, family=self.family, call="anchors"),
                               preload_fraction=values["preload_fraction"],
                               reference_preload_fraction=values["reference_preload_fraction"])

    # -- el perfil ------------------------------------------------------------------------------------------------

    def profile(self, point: str):
        """El punto de referencia común, sin cambiar ninguna ganancia: esta familia no declara ningún lector nuevo."""
        fam.require_point(point, family=self.family, call="profile")
        return ar.common_profile()

    def snapshot(self, point: str = fam.COMMITTED) -> fam.ShadowParameterSnapshot:
        point = fam.require_point(point, family=self.family, call="snapshot")
        room = _room()
        values = witness(self.preload_witness, self.cases[0])
        return fam.ShadowParameterSnapshot(
            f"trauma_preload_{self.preload_witness.lower()}", self.family, point,
            (f"trauma_hemorrhage.BLEED_ML_PER_MIN = {dict(room.BLEED_ML_PER_MIN)}, RESIDUAL_AFTER_CONTROL = "
             f"{dict(room.RESIDUAL_AFTER_CONTROL)}, MEASURE_CONTROL = {dict(room.MEASURE_CONTROL)}, "
             f"TXA_REDUCTION = {room.TXA_REDUCTION}, BLOOD_VOLUME_ML = {room.BLOOD_VOLUME_ML}: the room's own "
             "authored teaching magnitudes, reused unchanged (faculty 2026-09-23 and 2026-09-29)",
             f"phase5_families.trauma_haemorrhage.TRAUMA_ARRIVAL_PRELOAD_REGION[{self.preload_witness!r}]: "
             f"preload {values['preload_fraction']}, euvolemic reference {values['reference_preload_fraction']} -- "
             f"{REGION_STATUS} ({PROVISIONAL})",
             "clinical_core.acs_reference.common_profile(): the common committed reference point, with NO gain "
             "changed: this family declares no new reader",
             WHAT_THE_CORE_MUST_NOT_REPRODUCE))

    # -- los escritores y el mapeo de órdenes --------------------------------------------------------------------

    def writers(self, case_id: str, point: str, state: Mapping | None = None) -> tuple:
        fam.require_point(point, family=self.family, call="writers")
        room = _room()
        sources = authored_sources(case_id)
        rates = {source: float(room.BLEED_ML_PER_MIN[source]) * severity
                 for source, severity in sources.items()}
        control = dict(room.MEASURE_CONTROL)
        control[PROCEDURE] = 1.0
        return (TraumaHaemorrhage(
            f"p5-trauma-{case_id}", rates,
            {source: float(room.RESIDUAL_AFTER_CONTROL[source]) for source in sources},
            control, float(room.TXA_REDUCTION), int(room.TXA_WINDOW_MIN)),)

    def interventions(self, mirrored: Sequence, state: Mapping | None = None) -> tuple:
        from clinical_core import legacy_adapter
        from clinical_core.interventions.oxygen import Oxygen
        import family_engine
        built, deliveries, stops, gaps = [], [], [], []
        case_sources = tuple(authored_sources(state["id"]) if state and state.get("id") else ())
        for event in sorted(mirrored, key=lambda item: (item.minute, item.order_id)):
            kind = event.kind
            if kind == "oxygen":
                built.append(Oxygen(event.order_id, event.minute, event.fio2_after))
            elif kind in ("fluid", "blood"):
                operation = (event.action or {}).get("operation")
                if kind == "fluid" and operation == "stop":
                    stops.append(((event.minute, 0), event.order_id))
                    continue
                if operation is not None:
                    gaps.append({"order_id": event.order_id, "kind": kind,
                                 "why": f"{kind} operation {operation!r} has no core equivalent"})
                    continue
                begins = (event.receipt or {}).get("delivery_starts_at_min")
                deliveries.append(legacy_adapter.Delivery(
                    (event.minute, 0), kind, event.order_id, event.minute, event.action,
                    event.minute if begins is None else float(begins)))
            elif kind in ("hemorrhage_control", "chest_decompression", "pelvic_binder"):
                made = self._control_contributor(event, case_sources)
                if made is None:
                    gaps.append({"order_id": event.order_id, "kind": kind,
                                 "why": "the order names no source this case declares, so there is nothing to "
                                        "control: the source is the case's, never one parsed from the order text"})
                else:
                    built.append(made)
            elif kind == "tranexamic_acid":
                built.append(TranexamicAcid(event.order_id, int(event.minute) + 1))
            elif kind in legacy_adapter.NOT_PHYSIOLOGICAL:
                continue
            else:
                gaps.append({"order_id": event.order_id, "kind": kind,
                             "why": self.gaps_declared.get(kind, "no core intervention for this order type")})
        built.extend(legacy_adapter.delivery_contributors(deliveries, stops, family_engine.GI_BLEED))
        return tuple(built), gaps

    @staticmethod
    def _control_contributor(event, case_sources: Sequence[str]):
        """La medida que una orden ejecutada aplica, a la fuente que el CASO declara.

        Las tres órdenes van a sitios distintos y los tres los nombra la sala, no esta capa: la descompresión
        torácica controla la fuente torácica, la faja pélvica la pélvica, y el control de hemorragia la externa con
        la medida que la orden ejecutó. Una orden cuyo sitio el caso no declara es un **hueco declarado**, no una
        fuente inventada.
        """
        room = _room()
        action = event.action or {}
        if event.kind == "chest_decompression":
            target, measure = "thoracic", PROCEDURE
        elif event.kind == "pelvic_binder":
            target, measure = "pelvic", PROCEDURE
        else:
            target = "external"
            measure = str(action.get("measure") or action.get("technique") or "direct pressure")
            if measure not in room.MEASURE_CONTROL:
                return None
        if target not in case_sources:
            return None
        return HaemorrhageControl(event.order_id, int(event.minute) + 1, target, measure)


# == Una corrida de la familia por el núcleo común ================================================================

#: Los minutos de una corrida de desarrollo. El mismo horizonte con que se midieron las demás familias.
COURSE_MINUTES = 60


def order_of(kind: str, minute: int, order_id: str | None = None, fio2: float = 0.21, **payload):
    import runtime_shadow as rs
    return rs.MirroredAction(order_id or f"p5-{kind}", int(minute), kind, {"type": kind, **payload}, {}, fio2)


def tourniquet(minute: int = 4, order_id: str = "p5-tq"):
    return order_of("hemorrhage_control", minute, order_id, measure="tourniquet")


def direct_pressure(minute: int = 4, order_id: str = "p5-dp"):
    return order_of("hemorrhage_control", minute, order_id, measure="direct pressure")


def chest_drain(minute: int = 8, order_id: str = "p5-drain"):
    return order_of("chest_decompression", minute, order_id)


def txa(minute: int = 6, order_id: str = "p5-txa"):
    return order_of("tranexamic_acid", minute, order_id, dose_mg=1000.0)


def packed_cells(minute: int = 5, order_id: str = "p5-blood", units: float = 2.0,
                 administration_duration_min: float = 20.0):
    return order_of("blood", minute, order_id, units=units,
                    administration_duration_min=administration_duration_min)


def crystalloid(minute: int = 5, order_id: str = "p5-fluid", volume_ml: float = 500.0,
                administration_duration_min: float = 15.0):
    return order_of("fluid", minute, order_id, volume_ml=volume_ml,
                    administration_duration_min=administration_duration_min)


def course(case_id: str = CASES[0], events: Sequence = (), *, witness_name: str = "LOW",
           minutes: int = COURSE_MINUTES) -> dict:
    """Una corrida de la familia del trauma por el núcleo común, o la **negativa** del núcleo con su minuto.

    Devuelve siempre un diccionario: una corrida que el núcleo detiene es un **resultado medido** de esta familia y
    no un error del arnés. Que una hemorragia sin controlar llegue a gasto cero es lo que esta familia enseña; el
    núcleo se niega a dibujar un pulso y una presión sin gasto, y aquí eso se registra en vez de esconderse.
    """
    from clinical_core import derived as dv
    from clinical_core.integration import run as core_run
    adapter = TraumaAdapter.development(witness_name=witness_name)
    anchors = adapter.anchors(case_id, fam.COMMITTED)
    profile = adapter.profile(fam.COMMITTED)
    state = {"id": case_id}
    built, gaps = adapter.interventions(list(events), state)
    items = tuple(adapter.writers(case_id, fam.COMMITTED)) + tuple(built)
    head = {"case_id": case_id, "witness": witness_name, "minutes": minutes,
            "gaps": gaps, "snapshot": adapter.snapshot().to_dict(),
            "authored_deficit_ml": witness(witness_name, case_id)["authored_deficit_ml"],
            "arrival_volume_deficit_ml": dv.arrival_volume_deficit(anchors, profile)}
    try:
        trajectory = core_run(anchors, items, minutes, profile)
    except Exception as error:                                  # la negativa del núcleo ES el resultado
        return {**head, "stopped": True, "stopped_because": str(error), "rows": []}
    rows = []
    for index, core_state in enumerate(trajectory.states):
        derived = dv.derive(core_state, anchors, profile)
        rows.append({"minute": index, "sbp": float(derived.sbp), "dbp": float(derived.dbp),
                     "map": float(derived.map), "monitor_rate_bpm": float(derived.monitor_rate_bpm),
                     "spo2": float(derived.spo2), "respiratory_rate": float(derived.respiratory_rate),
                     "crt_s": float(derived.crt_s), "lactate": float(derived.lactate),
                     "hemoglobin_g_dl": float(dv.blood_haemoglobin(core_state.blood, anchors, profile)),
                     "consciousness_level": int(derived.consciousness_level),
                     "V": float(core_state.V), "T": float(core_state.T), "D": float(core_state.D)})
    return {**head, "stopped": False, "stopped_because": None, "rows": rows}
