"""La familia de la bradicardia sobre el núcleo común: el primer escritor del canal de potasio.

QUÉ RESUELVE. `TD-552` midió que en el motor heredado variar el potasio de 2,0 a 9,0 mmol/L deja una trayectoria
**idéntica**, que la conducción vale cero en todos los casos y que el ritmo es siempre sinusal. La causa no era que
faltara el canal: `clinical_core/integration.py` declara `Channel.K` con sus límites `(1.5, 9.0)` y la nota, textual,
«*guard only; no module writes K yet*». Faltaba el escritor. Esta capa lo pone, **fuera** del núcleo, con su interfaz
de provenance (`ChannelDelta`), igual que `runtime_tone_support` hizo con el soporte vasoconstrictor.

QUÉ ES NUEVO Y QUÉ NO:

* **el canal es del núcleo** (`Channel.K`, C12, mmol/L, límites ya declarados). Ningún módulo del núcleo lo escribe:
  estos escritores viven fuera y son los **primeros** que lo escriben en el proyecto;
* **los mecanismos son los candidatos ya publicados** de `phase6_mechanisms.bradycardia`: las señales del potasio, el
  deterioro de la conducción, su estado, el ritmo que de él se sigue, la tasa sostenida y la reserva cronotrópica
  disponible. Esta capa **no inventa ninguno**: los hace ejecutables sobre los cuatro pacientes reales del banco;
* **la reserva cronotrópica es la de la Enmienda 4** (`chronotropic_reserve_bpm`, una entrada candidata per-paciente),
  y aquí por fin la declara alguien: hasta hoy ningún caso del banco la declaraba.

LO QUE **NO** HACE. No edita `clinical_core/`. No elige testigo, magnitud ni mapeo: declara **candidatos** y mide
cuáles son distinguibles sobre estos pacientes. `live = False` y la autoridad de ejecución sigue apagada. No toca
ninguna pantalla, ni la puntuación, ni el lector de órdenes, ni ninguna concesión. Registrar no es certificar y
certificar no sería validar clínicamente.

LO QUE EL BANCO DECLARA, Y LO QUE NO. De los cuatro casos, **uno solo** (`bradycardia_hyperk_63m`) declara un potasio
(7,6 mmol/L). Los otros tres no declaran ninguno, así que su canal queda en el valor neutro y el mecanismo del
potasio queda **mudo** en ellos, por falta de entrada y no por falta de mecanismo. Eso se mide y se declara en vez de
inventarles una cifra: una familia cuya física depende de una entrada que el caso no da es un hueco del caso.
"""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from typing import Mapping, Sequence

from clinical_core.integration import Contribution, Contributor, register
from clinical_core.provenance import ChannelDelta, SourceKind
from clinical_core.state import Channel, CoreInvariantError

from clinical_core import acs_reference as ar
from clinical_core import conduction

import runtime_shadow_families as fam
import phase5_families.arrival as arrival
import phase6_mechanisms.bradycardia as mech
import phase6_mechanisms.membrane_excitability as mem

FAMILY = "bradycardia"
#: Los cuatro casos del banco, con la causa que cada uno declara.
CASES = ("bradycardia_ccb_68m", "bradycardia_avb3_78f", "bradycardia_bb_54f", "bradycardia_hyperk_63m")
CAUSE_OF = {"bradycardia_ccb_68m": "ccb", "bradycardia_avb3_78f": "avb3",
            "bradycardia_bb_54f": "bb", "bradycardia_hyperk_63m": "hyperk"}

#: El valor neutro del canal. No es una magnitud clínica elegida: es el punto en que el mecanismo del potasio no
#: aporta nada, y está puesto ahí para que un caso que NO declara potasio quede mudo en vez de recibir una cifra
#: inventada. `phase6_mechanisms.bradycardia.potassium_signals` ya trata este valor como su centro.
#: El punto en que el mecanismo del potasio no aporta nada. **NO** es lo que se usa cuando el caso no declara
#: potasio: el mandato del 2026-12-28 lo prohíbe —«la ausencia de un valor de potasio en un caso no equivale a un
#: potasio normal»—. Sirve para dos cosas y sólo dos: el delta que el escritor emite sobre el canal, y la referencia
#: desde la que se mide un exceso declarado. Con el potasio desconocido, la vía del potasio queda `K_UNKNOWN` y no
#: se lee: ver `potassium_state`.
NEUTRAL_K_MMOL_L = 4.2
#: Los límites que el propio núcleo declara para el canal. Se copian aquí para fallar cerrado antes de escribir.
K_BOUNDS = (1.5, 9.0)

#: El bloqueo beta/cálcico que cada causa implica, como **candidato**: ninguno elegido ni calibrado. La escala es la
#: de `anchors.beta_blockade` del núcleo (0 ninguno, 1 completo) y estos son los tres puntos que la familia propone
#: para medir, no para adoptar. Un caso de bloqueo AV de tercer grado no lleva bloqueo farmacológico: su problema es
#: estructural, y eso es lo que lo distingue.
BLOCKADE_CANDIDATES = {
    "ccb": {"LOW": 0.35, "CENTER_REFERENCE": 0.55, "HIGH": 0.75},
    "bb": {"LOW": 0.40, "CENTER_REFERENCE": 0.60, "HIGH": 0.80},
    "hyperk": {"LOW": 0.00, "CENTER_REFERENCE": 0.00, "HIGH": 0.00},
    "avb3": {"LOW": 0.00, "CENTER_REFERENCE": 0.00, "HIGH": 0.00},
}
PROVISIONAL = "PROVISIONAL_CANDIDATE_OF_THIS_LAYER_NOT_A_CHOSEN_MAGNITUDE"
#: Cuánto por encima de su frecuencia de base podría llegar un paciente de esta familia si su conducción lo dejara.
#: Es un CANDIDATO de esta capa y no una magnitud elegida: ningún caso del banco declara `chronotropic_reserve_bpm`,
#: así que sin este margen la reserva disponible no tendría de dónde salir y la pregunta «¿puede usarla?» no se
#: podría ni plantear. Que exista el margen no significa que el paciente tenga esa reserva.
CEILING_MARGIN_BPM = 40.0
WITNESS_NAMES = ("LOW", "CENTER_REFERENCE", "HIGH")
DEFAULT_WITNESS = "CENTER_REFERENCE"

#: De dónde sale cada número que esta capa usa. Un valor sin fila aquí no se escribe.
PROVENANCE = {
    "potassium": "clinical_cases: engine.bradycardia.potassium, declarado por el caso (hoy sólo uno lo declara)",
    "escape_rate": "clinical_cases: engine.bradycardia.escape_rate, declarado por el caso",
    "target_rate": "clinical_cases: engine.bradycardia.target_rate, declarado por el caso",
    "well_rate": "clinical_cases: engine.bradycardia.well_rate, declarado por el caso cuando existe",
    "block": "clinical_cases: engine.bradycardia.block, declarado por el caso; entra como STRUCTURAL_BLOCK_DECLARED",
    "beta_blockade": f"{PROVISIONAL}: phase5_families.bradycardia.BLOCKADE_CANDIDATES, tres testigos, ninguno elegido",
    "neutral_k": ("phase5_families.bradycardia.NEUTRAL_K_MMOL_L: el punto en que el mecanismo del potasio no aporta "
                  "nada. Fuera del digesto del núcleo, como toda magnitud de esta capa"),
    "ceiling_margin": f"{PROVISIONAL}: phase5_families.bradycardia.CEILING_MARGIN_BPM, candidato de esta capa",
    "conduction": "phase6_mechanisms.bradycardia: mecanismo candidato ya publicado, no reescrito aquí",
}


def _finite(value, what: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise CoreInvariantError(f"{what} debe ser un número")
    if number != number or number in (float("inf"), float("-inf")):
        raise CoreInvariantError(f"{what} debe ser finito")
    return number


#: Los tres estados del potasio de un paciente. Se reusan del mecanismo de membrana en vez de redefinirse: dos
#: vocabularios para lo mismo se desincronizan.
K_UNKNOWN = mem.K_UNKNOWN
K_DECLARED = mem.K_DECLARED
K_CANDIDATE = mem.K_CANDIDATE


def potassium_state(case_id: str) -> dict:
    """En cuál de los tres estados está el potasio de este caso, y con qué consecuencia para la lectura.

    La distinción es la que el mandato del 2026-12-28 exige conservar, y tiene consecuencia ejecutable: con
    `K_UNKNOWN`, la vía del potasio **no se lee** —no se sustituye por el valor neutro, que sería leer lo desconocido
    como normal—, y la conducción se deriva únicamente de las vías que sí tienen entrada, diciendo cuál falta.

    *[2026-12-29, punto 1 del mandato: `TD-590` RESUELTO, y la **fuente contradictoria eliminada**. Esta función
    miraba sólo `engine.bradycardia.potassium`, que son los PARÁMETROS DEL MOTOR, y por eso llamaba «desconocido» a
    un potasio que el caso sí declara en `investigations.basic_labs.result.potassium_mmol_l`, que es un DATO DEL
    PACIENTE y lo que `arrival.truth` ya leía. No eran dos verdades en conflicto: era esta fuente mirando en el sitio
    equivocado. Ahora las dos rutas se resuelven en un solo sitio, `knowledge_state.resolve`, con su clase y su
    procedencia, y el dato del paciente manda sobre el parámetro del motor porque es lo que el paciente tiene.
    «Que el residente desconozca el potasio no significa que el paciente carezca de una concentración de potasio»:
    el valor es `PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED`, el núcleo puede usarlo y **no** se le revela al residente
    por usarlo.]*
    """
    import clinical_cases as cc
    import phase5_families.knowledge_state as ks
    variante = next((v for v in cc.FAMILIES[FAMILY]["variants"] if v["id"] == case_id), None)
    if variante is None:
        raise CoreInvariantError(f"{case_id!r} no es un caso de {FAMILY}")
    # La resolución ÚNICA: el dato del paciente primero, porque es lo que el paciente tiene.
    resolucion = ks.resolve(variante, "potassium_mmol_l")
    if resolucion["usable_by_the_core"]:
        return {"state": K_DECLARED, "k_mmol_l": _finite(resolucion["value"], "el potasio del caso"),
                "readable": True, "source": f"clinical_cases: {resolucion['source']}",
                "knowledge_class": resolucion["class"],
                "known_to_the_resident": resolucion["known_to_the_resident"],
                "why": resolucion["why"]}
    # Y sólo si el paciente no lo tiene por ninguna ruta de dato, el parámetro del motor, que algunos casos usan
    # para fijarlo sin pasar por el laboratorio.
    dicho = declared_potassium(variante.get("engine"))
    if dicho is not None:
        return {"state": K_DECLARED, "k_mmol_l": dicho, "readable": True,
                "source": PROVENANCE["potassium"],
                "knowledge_class": ks.PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED,
                "known_to_the_resident": False,
                "why": "el caso declara el valor, y es un dato del paciente"}
    return {"state": K_UNKNOWN, "k_mmol_l": None, "readable": False,
            "source": resolucion["source"],
            "knowledge_class": ks.UNDECLARED,
            "known_to_the_resident": False,
            "why": ("un dato desconocido NO es un dato normal: la vía del potasio no se lee y no se sustituye por "
                    "el valor neutro"),
            "what_would_make_it_readable": ("que el caso lo declare (dato), o que una decisión docente apruebe un "
                                            "estado fisiológico candidato para esta familia (candidato, no dato)")}


def declared_potassium(engine: Mapping | None) -> float | None:
    """El potasio que el caso declara, o `None`. Nunca un valor por omisión.

    Un caso que no lo declara deja el mecanismo mudo, y eso es la respuesta correcta: la familia no le inventa una
    cifra para que su física tenga algo que leer.
    """
    brady = dict(dict(engine or {}).get("bradycardia") or {})
    if "potassium" not in brady:
        return None
    value = _finite(brady["potassium"], "el potasio declarado")
    low, high = K_BOUNDS
    if not low <= value <= high:
        raise CoreInvariantError(f"el potasio declarado {value} está fuera de los límites del canal {K_BOUNDS}")
    return value


def declared_block(case_id: str) -> bool:
    """Si el caso declara un bloqueo ESTRUCTURAL (`engine.bradycardia.block`). Leído del banco, nunca supuesto."""
    import clinical_cases as cc
    variante = next((v for v in cc.FAMILIES[FAMILY]["variants"] if v["id"] == case_id), None)
    if variante is None:
        raise CoreInvariantError(f"{case_id!r} no es un caso de {FAMILY}")
    return bool(dict(dict(variante.get("engine") or {}).get("bradycardia") or {}).get("block"))


def cases_that_declare_potassium() -> tuple:
    """Los casos del banco que declaran potasio. Medido, no supuesto."""
    import clinical_cases as cc
    found = []
    for variant in cc.FAMILIES[FAMILY]["variants"]:
        if declared_potassium(variant.get("engine")) is not None:
            found.append(variant["id"])
    return tuple(found)


@register
@dataclass(frozen=True)
class DeclaredPotassium(Contributor):
    """El primer escritor del canal de potasio del núcleo: lleva al canal el potasio que el CASO declara.

    Escribe **una** cosa, un `ChannelDelta` sobre `Channel.K`, y nada más: ni la frecuencia cardíaca, ni el ritmo, ni
    la conducción, que son lectura y no escritura. El delta es la diferencia contra el valor neutro, de modo que un
    caso que declara 7,6 escribe +3,4 una sola vez y después nada: esto es una concentración de llegada, no una
    producción por minuto, y confundirlas sería inventar una cinética que nadie midió.
    """

    kind = SourceKind.DISEASE_MODULE
    type_name = "p5_declared_potassium"

    id: str
    k_mmol_l: float
    neutral: float = NEUTRAL_K_MMOL_L

    def __post_init__(self):
        _finite(self.k_mmol_l, "el potasio declarado")
        low, high = K_BOUNDS
        if not low <= float(self.k_mmol_l) <= high:
            raise CoreInvariantError(f"el potasio {self.k_mmol_l} está fuera de los límites del canal {K_BOUNDS}")

    def acts_in(self, minute: int) -> bool:
        # una sola vez, en el primer minuto: es la concentración con la que el paciente llega
        return int(minute) == 1

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        if not self.acts_in(minute):
            return Contribution()
        delta = float(self.k_mmol_l) - float(self.neutral)
        if delta == 0.0:
            return Contribution()
        return Contribution(deltas=(ChannelDelta(Channel.K, delta, self.source, minute,
                                                 "the arrival potassium the case declares"),))


@register
@dataclass(frozen=True)
class PotassiumCorrection(Contributor):
    """La corrección del potasio por una intervención: calcio, insulina con glucosa, bicarbonato o diálisis.

    Escribe sobre el MISMO canal y nada más. El calcio es el caso que importa distinguir: **estabiliza la membrana y
    no baja el potasio**, así que su `mmol_per_min` es cero y lo que cambia es la conducción, por una vía que esta
    capa declara aparte (`MEMBRANE_STABILISERS`) y no mezcla con la concentración. Confundir las dos cosas —que es lo
    que haría un escritor que bajara el potasio al dar calcio— produciría un paciente que mejora por la razón
    equivocada.
    """

    kind = SourceKind.INTERVENTION
    type_name = "p5_potassium_correction"

    id: str
    start_minute: int
    mmol_per_min: float
    duration_min: int

    def __post_init__(self):
        _finite(self.mmol_per_min, "la tasa de corrección del potasio")
        if self.start_minute < 0:
            raise CoreInvariantError("una corrección empieza en un minuto no negativo")
        if int(self.duration_min) <= 0:
            raise CoreInvariantError("una corrección dura un número positivo de minutos")

    def acts_in(self, minute: int) -> bool:
        elapsed = int(minute) - int(self.start_minute)
        return 0 < elapsed <= int(self.duration_min)

    def contribute(self, state, minute, signals, anchors, profile) -> Contribution:
        if not self.acts_in(minute) or self.mmol_per_min == 0.0:
            return Contribution()
        return Contribution(deltas=(ChannelDelta(Channel.K, -abs(float(self.mmol_per_min)), self.source, minute,
                                                 "an intervention moving potassium out of the plasma"),))


#: Las intervenciones que estabilizan la membrana SIN mover el potasio. Se declaran aparte para que nadie las lea
#: como una corrección de la concentración. Su efecto sobre la conducción es una decisión clínica **no tomada**.
MEMBRANE_STABILISERS = ("calcium_chloride", "calcium_gluconate")
#: Las que sí mueven el potasio, con la tasa como CANDIDATO de esta capa y ninguna elegida.
POTASSIUM_MOVERS = {
    "insulin_with_glucose": {"mmol_per_min": 0.012, "duration_min": 60, "approval": PROVISIONAL},
    "sodium_bicarbonate": {"mmol_per_min": 0.008, "duration_min": 45, "approval": PROVISIONAL},
    "salbutamol_nebulised": {"mmol_per_min": 0.010, "duration_min": 40, "approval": PROVISIONAL},
    "haemodialysis": {"mmol_per_min": 0.040, "duration_min": 120, "approval": PROVISIONAL},
}
#: Lo que esta familia reconoce y lo que declara como hueco. Marcapasos y cronotrópicos son huecos a propósito: su
#: efecto es sobre la tasa sostenida, y mapearlo exigiría elegir una magnitud que nadie eligió.
ORDER_KINDS = tuple(MEMBRANE_STABILISERS) + tuple(POTASSIUM_MOVERS)
DECLARED_GAPS = ("transcutaneous_pacing", "transvenous_pacing", "atropine", "isoprenaline",
                 "adrenaline_infusion", "glucagon", "lipid_emulsion")


def conduction_reading(case_id: str, *, k_mmol_l: float | None = None,
                       calcium_given_at: int | None = None, minute: int = 1,
                       witness: str = DEFAULT_WITNESS) -> dict:
    """La lectura de la conducción de un caso: potasio, bloqueo, deterioro, estado, ritmo y tasa sostenida.

    SÓLO LEE. No escribe en ningún canal y no decide nada: pasa a los mecanismos candidatos ya publicados lo que el
    caso declara y devuelve lo que esos mecanismos dicen.

    *[2026-12-28, mandato punto 3: un caso que NO declara potasio ya no entra con el valor neutro. «La ausencia de un
    valor de potasio en un caso no equivale a un potasio normal»: con `K_UNKNOWN` la vía del potasio **no se lee**, la
    conducción se deriva sólo de las vías que sí tienen entrada, y `potassium_pathway_not_read` lo dice. Antes se
    sustituía por 4,2, que era exactamente leer lo desconocido como normal.]*

    `calcium_given_at` entra por el **umbral**, no por la concentración: ver `membrane_excitability`.
    """
    if case_id not in CASES:
        raise CoreInvariantError(f"{case_id!r} no es un caso de {FAMILY}")
    if witness not in WITNESS_NAMES:
        raise CoreInvariantError(f"{witness!r} no es un testigo de esta región")
    causa = CAUSE_OF[case_id]
    if k_mmol_l is not None:
        estado_k = {"state": K_DECLARED, "k_mmol_l": _finite(k_mmol_l, "el potasio pedido"), "readable": True,
                    "source": "pedido explícitamente a esta lectura", "why": "valor dado por quien llama"}
    else:
        estado_k = potassium_state(case_id)
    legible = bool(estado_k["readable"])
    k = float(estado_k["k_mmol_l"]) if legible else None
    bloqueo = BLOCKADE_CANDIDATES[causa][witness]
    # el bloqueo ESTRUCTURAL que el caso declara, aparte de los otros dos. Sin esto, el bloqueo AV de tercer grado
    # salía con conducción intacta: ver `phase6_mechanisms.bradycardia.STRUCTURAL_BLOCK_DECLARED`.
    estructural = mech.STRUCTURAL_BLOCK_DECLARED if declared_block(case_id) else mech.STRUCTURAL_BLOCK_NONE
    # el calcio desplaza el UMBRAL y no la concentración: con el potasio desconocido tampoco hay umbral que leer,
    # porque la distancia reposo↔umbral necesita los dos extremos.
    efecto_calcio = mem.calcium_effect_at(calcium_given_at, int(minute), witness)
    if legible:
        # la vía del potasio se lee por la membrana, que es donde el calcio puede interactuar con ella
        de_la_membrana = mem.conduction_impairment_from_membrane(k, efecto_calcio, witness)
        deterioro = mech.conduction_impairment(NEUTRAL_K_MMOL_L, bloqueo, witness, estructural)
        from phase6_mechanisms.consciousness import independent_composition
        deterioro = independent_composition(deterioro, de_la_membrana)
        membrana = mem.excitability_gap(k, efecto_calcio, witness)
    else:
        # sin potasio no se lee la vía del potasio NI la de la membrana: sólo las que tienen entrada
        de_la_membrana = None
        membrana = None
        deterioro = mech.conduction_impairment(NEUTRAL_K_MMOL_L, bloqueo, witness, estructural)
    estado = mech.conduction_state(deterioro, witness)
    return {"case": case_id, "cause": causa, "witness": witness,
            "potassium_mmol_l": k, "potassium_is_declared": estado_k["state"] == K_DECLARED,
            "potassium_state": estado_k["state"], "potassium_why": estado_k["why"],
            "potassium_pathway_not_read": not legible,
            "pathways_read": tuple(p for p, hay in (("potassium_membrane", legible),
                                                    ("pharmacological_blockade", bloqueo > 0.0),
                                                    ("structural_block", estructural > 0.0)) if hay),
            "membrane": membrana,
            "membrane_impairment": de_la_membrana,
            "calcium_effect": efecto_calcio,
            "calcium_changes_potassium": False,
            "minute": int(minute),
            "beta_blockade": bloqueo, "beta_blockade_approval": PROVISIONAL,
            "structural_block": estructural, "structural_block_is_declared": bool(declared_block(case_id)),
            "potassium_signals": mech.potassium_signals(k, witness) if legible else None,
            "conduction_impairment": deterioro, "conduction_state": estado,
            # el PAR que hay que leer junto, para que un 0,000 no se lea como «resuelto»: ver
            # `membrane_excitability.WHAT_THE_CONDUCTION_VARIABLE_IS`. El deterioro es del minuto; el sustrato
            # persiste. Con calcio pleno sobre un potasio alto valen 0,000 y varios mV: conducción restablecida,
            # sustrato NO corregido. Ninguna magnitud nueva: las dos salen de lo que ya se calculaba.
            "conduction_impairment_is": "DEFICIT_OF_THE_MINUTE_NOT_A_RECOVERY_AND_NOT_AN_ACCUMULATED_BURDEN",
            "substrate_deviation_mv": (membrana["resting_deviation_mv"] if membrana else None),
            "substrate_is_corrected": (membrana["substrate_is_corrected"] if membrana else None),
            "conduction_restored_but_substrate_not_corrected": bool(
                membrana is not None and deterioro <= 1e-9 and not membrana["substrate_is_corrected"]),
            "rhythm": mech.RHYTHM_OF_STATE[estado],
            "what_this_is_not": ("una lectura, no una escritura: nada de esto llega al paciente del encuentro. "
                                 "`live = False` y la autoridad de ejecución sigue apagada")}


def sustained_reading(case_id: str, *, witness: str = DEFAULT_WITNESS) -> dict:
    """La frecuencia que el caso sostiene y la reserva cronotrópica que PUEDE usar, con la procedencia de cada una.

    SÓLO LEE. El escape y la frecuencia de base salen del banco; la fracción de cada estado, del mecanismo candidato.
    La reserva es la de la Enmienda 4 menos lo que la conducción y el fármaco le quitan: un bloqueo completo la anula
    entera aunque la reserva declarada sea grande, que es la pieza que ningún caso del banco ejercitaba.
    """
    import clinical_cases as cc
    lectura = conduction_reading(case_id, witness=witness)
    variante = next(v for v in cc.FAMILIES[FAMILY]["variants"] if v["id"] == case_id)
    motor = dict(dict(variante.get("engine") or {}).get("bradycardia") or {})
    base = _finite(motor.get("well_rate") or motor["target_rate"], "la frecuencia de base del caso")
    escape = _finite(motor["escape_rate"], "el escape declarado del caso")
    sostenida = mech.sustained_rate_bpm(base, lectura["conduction_state"], witness, declared_escape_bpm=escape)
    reserva = mech.available_reserve_bpm(base, base + CEILING_MARGIN_BPM, None, lectura["conduction_state"],
                                         lectura["beta_blockade"], witness)
    return {**lectura, "base_rate_bpm": base, "base_rate_source": PROVENANCE["well_rate"] if motor.get("well_rate")
            else PROVENANCE["target_rate"], "declared_escape_bpm": escape,
            "sustained_rate_bpm": sostenida, "available_reserve_bpm": reserva,
            "reserve_is_declared_by_the_case": False,
            "ceiling_margin_approval": PROVISIONAL}


def writers_for(case_id: str, *, witness: str = DEFAULT_WITNESS) -> tuple:
    """Los escritores de un caso. Un caso sin potasio declarado **no recibe ninguno**, y eso es lo correcto."""
    lectura = conduction_reading(case_id, witness=witness)
    if not lectura["potassium_is_declared"]:
        return ()
    return (DeclaredPotassium(id=f"{case_id}:k", k_mmol_l=lectura["potassium_mmol_l"]),)


def _campo(item, nombre: str, por_omision=None):
    """Un campo de una orden espejada, leído como la frontera la entrega.

    *[2026-12-31, `TD-982`]* Esta familia era la **única** de las diez registradas que leía cada evento con
    `dict(item or {}).get(...)`. La frontera entrega `runtime_shadow.MirroredAction`, que es un dataclass y **no** es
    iterable como mapeo, así que cualquier orden espejada que llegara aquí moría con
    `TypeError: 'MirroredAction' object is not iterable`. Reproducido antes de tocar nada, con la clase real de la
    frontera y el adaptador real, y afectaba a los cuatro casos de la familia.

    Se lee por atributo, que es lo que hacen las otras nueve, y se acepta el mapeo **en este único sitio** por si un
    llamador de prueba pasa un diccionario: la deuda proponía exactamente esta forma o declararlo en la frontera, y la
    frontera es el frente de otra línea. No se inventa ningún valor: lo que no está devuelve `por_omision`, y un
    evento sin `kind` sigue cayendo en el `elif clase:` que ya existía, es decir, no se mapea y tampoco se declara
    hueco, igual que antes.
    """
    if hasattr(item, nombre):
        return getattr(item, nombre)
    try:
        return dict(item or {}).get(nombre, por_omision)
    except (TypeError, ValueError):
        return por_omision


class BradycardiaAdapter(fam.RuntimeFamilyAdapter):
    """La familia de la bradicardia, en sombra y sin autoridad.

    Registrar no es certificar: los contribuidores de esta capa están en el registro de la Fase 5 y **no** en el del
    núcleo, así que `integration.from_spec` no puede reconstruirlos y esta familia **no** entra en `ADAPTERS`, por la
    misma razón medida que las otras tres de `phase5_families`.
    """

    family = FAMILY
    #: *[`TD-960`]* Si el punto de desarrollo **elige un valor** en cada llamada. Medido, no afirmado:
    #: `test_adapter_point_contract.py` lo vuelve a derivar llamando con los cuatro nombres declarados.
    reads_point = {"anchors": True, "writers": False, "profile": False}
    cases = CASES
    live = False
    order_kinds = ORDER_KINDS
    declared_gaps = DECLARED_GAPS

    def snapshot(self, point: str = fam.COMMITTED) -> fam.ShadowParameterSnapshot:
        point = fam.require_point(point, family=self.family, call="snapshot")
        return fam.ShadowParameterSnapshot(
            id=f"{FAMILY}:{point}", family=FAMILY, point=str(point),
            provenance=tuple(sorted(PROVENANCE.items())))

    #: La regla de la Enmienda 6 que esta familia declara **experimentalmente**, autorizada por el punto 1 del
    #: mandato del 2026-12-29: «utilizando el bloqueo estructural ya declarado por cada paciente, sin introducir
    #: magnitudes nuevas». Declararla no inventa nada: el deterioro de un bloqueo declarado es 1,0 por definición, el
    #: factor de gasto se lee de `collapse_architecture.AVB` y el escape es el del propio paciente. `None` la apaga y
    #: devuelve exactamente la conducta comprometida.
    conduction_block_rule = conduction.DECLARED_BLOCK_GOVERNS

    def profile(self, point: str):
        """El perfil común con la regla de conducción de esta familia, y **nada más**.

        No cambia ninguna otra entrada del perfil: la única diferencia con el perfil común es el nombre de la regla,
        que sin declarar deja al lector sin consultar y al ritmo viniendo del anclaje, igual que antes.
        """
        point = fam.require_point(point, family=self.family, call="profile")
        return dataclasses.replace(ar.common_profile(),
                                   conduction_block_rule=self.conduction_block_rule)

    def declared_block(self, case_id: str) -> dict:
        """Lo que el caso declara sobre el bloqueo, leído del banco y nunca supuesto.

        `block` es el hecho estructural que el propio paciente declara. `escape_bpm` es su frecuencia de escape
        cuando el caso la da; cuando no, el lector usa la referencia ya declarada y **lo dice**, en vez de que esta
        capa invente una.
        """
        case = arrival.bank_case(FAMILY, case_id)
        declared = ((case.get("engine") or {}).get("bradycardia") or {})
        escape = declared.get("av_block_escape_bpm", declared.get("escape_bpm"))
        return {"block": bool(declared.get("block", False)),
                "escape_bpm": None if escape is None else float(escape),
                "cause": str(declared.get("cause") or "")}

    def anchors(self, case_id: str, point: str, state: Mapping | None = None):
        """El arribo del caso, con el ritmo de un bloqueo declarado **derivado** y no anclado.

        Por qué el ritmo no viene del anclaje en un bloqueo declarado: la regla certificada del arribo
        (`arrival.refusals_of_truth`) ancla **sólo** un arribo sinusal y escribe `RhythmCode.SINUS`, que es
        justamente lo que la Enmienda 6 existe para arreglar —«the rhythm came from the arrival anchors ... and the
        block was a label rather than a cause»—. Para un caso que declara el bloqueo, el ritmo lo **deriva** el
        lector del núcleo y el anclaje no tiene que opinar sobre él.

        Esto **no debilita** la regla del arribo, y se mide en las dos direcciones:

        * un ritmo no sinusal que **no** sea un bloqueo que el caso declare sigue siendo rechazado, con el mismo
          motivo escrito (la fibrilación auricular de otra familia, por ejemplo, sigue sin anclar);
        * con la regla sin declarar (`conduction_block_rule = None`) este camino no se toma en absoluto y el caso
          vuelve a ser inanclable, exactamente como antes de esta etapa.

        Ninguna magnitud nueva: el escape es el que el paciente declara, o la referencia que el núcleo ya declaraba.
        """
        point = fam.require_point(point, family=self.family, call="anchors")
        truth = dict(arrival.truth(FAMILY, case_id))
        declared = self.declared_block(case_id)
        reading = conduction.rhythm_under_block(block_is_declared=declared["block"],
                                                declared_escape_bpm=declared["escape_bpm"],
                                                rule=self.conduction_block_rule)
        if not reading.get("consulted") or reading.get("rhythm") is None:
            # Sin bloqueo declarado, o con la regla apagada: el arribo manda, tal cual, con su regla intacta.
            return arrival.anchors(FAMILY, case_id, fam.arrival_point(point, family=self.family, call="anchors"))
        # Con el bloqueo declarado el ritmo lo pone el lector. El resto del arribo sigue siendo el autorizado, así
        # que se le pide al anclaje con el ritmo puesto en el sinusal de su propia frecuencia -- que es lo que el
        # anclaje escribiría -- y se reemplaza DESPUÉS por el derivado, sin tocar ningún otro valor.
        truth["rhythm"] = "Sinus bradycardia"
        anchored = arrival.anchors_of_truth(case_id, truth, fam.arrival_point(point, family=self.family, call="anchors"))
        # Y la frecuencia sinusal intrínseca deja de declararse, porque en este paciente NO es una cantidad
        # observada: el núcleo ya exige que una frecuencia sinusal intrínseca venga con un arribo sinusal a la
        # frecuencia observada (`state.py`, «an intrinsic sinus rate needs a sinus arrival at the observed HR»), y
        # en un bloqueo completo la frecuencia que se ve ES EL ESCAPE, no el nodo sinusal. La invariante no se toca
        # ni se afloja: lo que se deja de afirmar es un valor que en este paciente no aplica.
        declared = tuple(name for name in anchored.declared if name != "intrinsic_sinus_rate")
        return dataclasses.replace(anchored, rhythm=reading["rhythm"], intrinsic_sinus_rate=None,
                                   declared=type(anchored.declared)(declared))

    def cause_of(self, case_id: str) -> str:
        if case_id not in CAUSE_OF:
            raise CoreInvariantError(f"{case_id!r} no es un caso de {FAMILY}")
        return CAUSE_OF[case_id]

    def writers(self, case_id: str, point: str, state: Mapping | None = None) -> tuple:
        point = fam.require_point(point, family=self.family, call="writers")
        return writers_for(case_id)

    def interventions(self, mirrored: Sequence, state: Mapping | None = None) -> tuple:
        """Las intervenciones que esta familia mapea. Lo que no mapea queda declarado como hueco, nunca silenciado."""
        hechas, huecos = [], []
        for item in mirrored or ():
            clase = str(_campo(item, "kind") or "")
            if clase in MEMBRANE_STABILISERS:
                # estabiliza la membrana y NO baja el potasio: su efecto sobre la conducción es decisión no tomada
                huecos.append((clase, "MEMBRANE_STABILISER_WITHOUT_A_CHOSEN_CONDUCTION_EFFECT"))
            elif clase in POTASSIUM_MOVERS:
                dicho = POTASSIUM_MOVERS[clase]
                hechas.append(PotassiumCorrection(id=f"{clase}:{_campo(item, 'minute', 0)}",
                                                  start_minute=int(_campo(item, "minute", 0) or 0),
                                                  mmol_per_min=dicho["mmol_per_min"],
                                                  duration_min=dicho["duration_min"]))
            elif clase:
                huecos.append((clase, "NOT_MAPPED_BY_THIS_FAMILY"))
        return tuple(hechas), tuple(huecos)
