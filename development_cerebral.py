"""Enmienda 5 · los mecanismos cerebrales, LEÍDOS sobre las corridas publicadas de las familias ya migradas.

POR QUÉ EXISTE ESTE MÓDULO, y qué hueco cierra exactamente. La Enmienda 5 declara tres campos de perfil —el mapeo de
glucosa a carga reversible, su ganancia y la regla con la que dos cargas se juntan sobre la MISMA coordenada— y los
deja `UNSET` por omisión. Están declarados en `clinical_core/cerebral_substrate.py` y el propio módulo escribe de sí
mismo que «la capa de desarrollo de la Fase 3 los lee, en la sombra». Medido el 2026-12-21 sobre la cabeza publicada:
**no los leía nadie**. Ninguna capa de desarrollo importaba `cerebral_substrate`; los únicos importadores eran el
propio núcleo y las dos pruebas de linaje e invariancia. Y los mecanismos cerebrales de FD-A5-04 se habían medido
siempre sobre cursos RECONSTRUIDOS dentro de módulos de prueba, nunca sobre la corrida que la capa publicada produce
para una familia migrada.

Este módulo es esa lectura y nada más:

* **lee**, no calcula una segunda fisiología. Recibe los estados que la corrida publicada ya produjo —el llamador se
  los entrega, replicados por la ÚNICA primitiva de repetición de su capa, que este módulo no importa— junto con las
  anclas y el perfil de esa misma corrida;
* **compone con las piezas certificadas del núcleo**: la rampa de la Enmienda 2 (`delivery_failure`), su integración
  (`encephalopathy.burden_after`) con sus propias constantes de tiempo, su escala observable (`category_index`) y su
  piso neurológico (`primary_neurologic`). Ningún corte se mueve y ninguna constante se reescribe aquí;
* **lee el sustrato por el módulo de verdad**: `clinical_core.cerebral_substrate`, con los tres campos tal como el
  perfil de la corrida los declara. Con los tres `UNSET` —que es lo que todo adaptador registrado declara— el
  sustrato aporta `0.0` y la composición devuelve la carga de entrega sin tocarla: la lectura es, minuto a minuto,
  exactamente la del núcleo de hoy. Eso no se afirma: se mide, y el control negativo está en la prueba;
* **deja fuera de omisión todo lo que exige una decisión clínica**. Las dos coordenadas cerebrales de FD-A5-04 —la
  convectiva (L3a) y la difusiva (L3b)— entran sólo si el llamador entrega su función: `availability=None` y
  `diffusive=None` por omisión significan que esa coordenada NO se lee. No hay regla de composición elegida, ni
  testigo elegido, ni magnitud aprobada.

LA COORDENADA COMPARTIDA, QUE NO SE VUELVE A MEDIR. Una investigación anterior ya midió que la rampa difusiva de
extremo capilar y la reserva de extracción del núcleo comparten EXACTAMENTE una coordenada
(`E_puntos(L3b) = AV x extracción_requerida(L4) x (s/b)`) y que el techo de extracción de la rampa ES la desigualdad
`CRITICAL` del núcleo. Aquí se parte de eso y no se vuelve a derivar: la consecuencia operativa es que **componer la
difusiva al lado del déficit de demanda del núcleo cuenta la compensación dos veces**, así que este módulo NO las
compone por omisión y ofrece, en su lugar, la medición de DÓNDE mordería el doble conteo en las corridas publicadas
—en qué minutos de qué familia las dos coordenadas están vivas a la vez—. Quién es el dueño de esa coordenada es una
decisión clínica (la decisión 6) y no se toma aquí.

LO QUE NO HACE. No edita `clinical_core/`. No escribe el `consciousness_level` de nadie, ni el estado mental visible,
ni la puntuación, ni ninguna pantalla. No amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.
No elige ni calibra ninguna magnitud. No importa la capa de ejecución ni abre ningún artefacto de autoridad: lo que
necesita de allí se lo entrega el llamador. Sin validación clínica y sin despliegue a residentes.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Callable, Mapping, Sequence

LAYER_ID = "CEREBRAL_SHADOW_READING_V1"
LAYER_VERSION = "A5-CEREB-1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
WRITES_ANY_CONSCIOUSNESS = False
READ_BY_ANY_SCREEN = False
MOVES_ANY_CORE_THRESHOLD = False
DECISION_REFERENCE = ("encargo del 2026-12-21: los mecanismos cerebrales de la Enmienda 5 corriendo sobre las "
                      "familias ya migradas, en sombra, con los tres campos UNSET por omisión")

#: Nada elegido. Están aquí para que una prueba pueda afirmarlo y para que elegir algo sea un cambio visible.
CHOSEN_REVERSIBLE_RULE = None
CHOSEN_GLUCOSE_MAPPING = None
CHOSEN_GLUCOSE_GAIN = None
CHOSEN_CEREBRAL_COORDINATE = None
CHOSEN_AMENDMENT_2_WITNESS = None
APPROVED_MAGNITUDE = None

#: El testigo de la Enmienda 2 con el que se LEE la rampa. No es una elección: los adaptadores registrados declaran
#: `amendment_2 = None` (apagada por omisión), de modo que una lectura de la rampa tiene que nombrar un testigo o no
#: hay rampa que leer. Se nombra el central porque es el que las mediciones anteriores de esta línea usaron, y la
#: lectura devuelve el nombre del testigo con cada fila para que nadie lo confunda con un valor aprobado.
READING_WITNESS = "CENTER_REFERENCE"

#: El canal del que el lector de sustrato toma su señal. Es el canal que el núcleo ya tiene, con su banda adoptada, y
#: que NINGÚN módulo de enfermedad del núcleo escribe hoy.
SUBSTRATE_CHANNEL = "glucose"

#: Las dos coordenadas cerebrales de FD-A5-04, nombradas para poder decir cuál se leyó y cuál no.
CONVECTIVE = "L3a_CONVECTIVE_CEREBRAL_AVAILABILITY"
DIFFUSIVE = "L3b_DIFFUSIVE_DRIVING_PRESSURE"
DELIVERY = "L1_SYSTEMIC_DELIVERY_ARRIVAL_REFERENCED"
SUBSTRATE = "A5_CEREBRAL_SUBSTRATE"
COORDINATES = (DELIVERY, CONVECTIVE, DIFFUSIVE, SUBSTRATE)

#: La coordenada que L3b y L4 comparten, tal como la investigación anterior la midió. Se CITA, no se vuelve a medir.
SHARED_COORDINATE = MappingProxyType({
    "identity": "E_points(L3b) = AV x required_extraction(L4) x (s/b)",
    "measured_by": "la investigación previa de rampa difusiva contra reserva de extracción",
    "max_error": 4.93e-05,
    "minutes_agreeing": 729,
    "minutes_measured": 848,
    "ceiling_is": "la desigualdad CRITICAL del núcleo (demanda / reserva), con 0 desacuerdos en 848 minutos",
    "consequence": ("componer la rampa difusiva al lado del déficit de demanda del núcleo cuenta la compensación dos "
                    "veces: la coordenada tiene un solo dueño y cuál sea es la decisión 6, no tomada"),
    "re_measured_here": False,
})


class NotPartOfThisReading(Exception):
    """Una coordenada, un testigo o un canal que esta lectura no representa. Falla cerrado: nada se supone."""


#: Las cuatro piezas certificadas del núcleo que esta lectura compone. Las entrega el LLAMADOR: este módulo **no**
#: importa `clinical_core`. El aislamiento de la Fase 3 reserva ese derecho a la capa sombra declarada, y los dos
#: módulos hermanos de desarrollo (`development_trajectory`, `development_management_trace`) ya siguen la regla sin
#: importar nada del paquete. Declarar este módulo en la capa sería la otra salida, pero mueve el digesto de la capa
#: que llevan los artefactos ya publicados (TD-194), así que la dependencia se inyecta y, sin ella, falla cerrado.
_PIECES = None


def use_core(pieces) -> None:
    """El llamador entrega `(systemic_consciousness, encephalopathy, derived, cerebral_substrate)`."""
    global _PIECES
    if len(tuple(pieces)) != 4:
        raise NotPartOfThisReading("esta lectura compone exactamente cuatro piezas del núcleo")
    _PIECES = tuple(pieces)


def _core():
    if _PIECES is None:
        raise NotPartOfThisReading(
            "esta lectura no importa `clinical_core`: el llamador entrega las cuatro piezas con `use_core(...)`")
    return _PIECES


def _number(value: Any) -> Any:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else value


# -- lo que el perfil de la corrida declara ---------------------------------------------------------------------

def declared_fields(profile: Any) -> dict:
    """Los tres campos de la Enmienda 5 tal como el perfil de ESTA corrida los declara, y si el lector está vivo.

    No se normaliza nada: si el perfil trae `None`, la fila dice `None`. Lo único derivado es `reader_active`, que es
    el propio núcleo quien lo responde (`cerebral_substrate.reader_active`), porque media declaración —un mapeo sin
    ganancia, o al revés— no es un lector.
    """
    _, _, _, substrate = _core()
    mapping = getattr(profile, "cerebral_glucose_mapping", None)
    return {
        "cerebral_glucose_mapping": None if mapping is None else [[float(a), float(b)] for a, b in mapping],
        "cerebral_glucose_gain": _number(getattr(profile, "cerebral_glucose_gain", None)),
        "reversible_load_rule": getattr(profile, "reversible_load_rule", None),
        "reader_active": bool(substrate.reader_active(profile)),
        "fields": list(substrate.NEW_PROFILE_FIELDS),
        "unset_contract": substrate.CONTRACT,
    }


def substrate_signal(state: Any, profile: Any) -> dict:
    """La carga que el sustrato aporta en este estado, por el módulo del núcleo y con los campos del perfil.

    Con los tres campos `UNSET` el módulo devuelve `0.0` ANTES de mirar la glucemia, así que un canal que el caso no
    declara (`None`) no es un problema mientras no haya lector. Declarado el lector, una glucemia ausente **falla
    cerrado**: no se inventa una glucemia normal para que la lectura salga.
    """
    _, _, _, substrate = _core()
    value = getattr(state, SUBSTRATE_CHANNEL, None)
    active = bool(substrate.reader_active(profile))
    if active and value is None:
        raise substrate.SubstrateError(
            f"the profile declares the cerebral substrate reader and this state has no {SUBSTRATE_CHANNEL} channel: "
            "a missing substrate is not a normal one")
    burden = substrate.substrate_burden(0.0 if value is None else float(value),
                                        getattr(profile, "cerebral_glucose_mapping", None),
                                        getattr(profile, "cerebral_glucose_gain", None))
    return {"channel": SUBSTRATE_CHANNEL, "value": _number(value), "reader_active": active,
            "substrate_burden": float(burden)}


# -- la lectura de un minuto ------------------------------------------------------------------------------------

def _witness(name: str):
    sc, _, _, _ = _core()
    if name not in sc.WITNESSES:
        raise NotPartOfThisReading(f"{name!r} is not one of the Amendment 2 witnesses: {sorted(sc.WITNESSES)}")
    return sc.WITNESSES[name]


def minute_reading(state: Any, anchors: Any, profile: Any, *, previous: float = 0.0,
                   witness: str = READING_WITNESS,
                   availability: Callable[[Any, Any, Any], float] | None = None,
                   diffusive: Callable[[Any, Any, Any], float] | None = None) -> dict:
    """Un minuto: la señal instantánea de cada coordenada, su composición y la carga integrada que sale de ella.

    ``previous`` es la carga que este mismo lector llevaba al empezar el minuto —la corrida publicada no escribe F
    porque la Enmienda 2 está apagada en todo adaptador registrado, así que la lectura integra la SUYA y lo dice—.
    ``availability`` y ``diffusive`` son las dos coordenadas de FD-A5-04: entregadas por el llamador o no leídas.
    """
    sc, en, _, substrate = _core()
    amendment = _witness(witness)
    # `_coordinates` ya devuelve la coordenada relativa al arribo que la Enmienda 2 lee: no se recalcula aquí.
    coordinate = float(sc._coordinates(state, anchors, profile)[0])
    delivery = 1.0 if not state.R.pulse_present else float(sc.delivery_failure(coordinate, amendment))
    parts = {DELIVERY: delivery}
    if availability is not None:
        parts[CONVECTIVE] = float(sc.delivery_failure(float(availability(state, anchors, profile)), amendment))
    if diffusive is not None:
        parts[DIFFUSIVE] = float(diffusive(state, anchors, profile))
    reading = substrate_signal(state, profile)
    parts[SUBSTRATE] = float(reading["substrate_burden"])
    rule = getattr(profile, "reversible_load_rule", None)
    composed = float(substrate.combine_reversible(delivery, parts[SUBSTRATE], rule))
    memory = en.EncephalopathyProfile(burden_rise_tau=amendment.burden_rise_tau,
                                      burden_clear_tau=amendment.burden_clear_tau)
    burden = float(en.burden_after(float(previous), composed, 1.0, memory))
    floor = float(sc.primary_neurologic(state, anchors))
    return {
        "witness": witness,
        "relative_delivery": round(coordinate, 10),
        "parts": {name: round(value, 10) for name, value in parts.items()},
        "reversible_load_rule": rule,
        "composed_signal": round(composed, 10),
        "burden_before": round(float(previous), 10),
        "burden_after": round(burden, 10),
        "neurologic_floor": round(floor, 10),
        "level": int(sc.category_index(max(floor, burden))),
        "substrate": {key: reading[key] for key in ("channel", "value", "reader_active", "substrate_burden")},
        "pulse_present": bool(state.R.pulse_present),
    }


def series(states: Sequence[Any], anchors: Any, profile: Any, *, witness: str = READING_WITNESS,
           availability: Callable[[Any, Any, Any], float] | None = None,
           diffusive: Callable[[Any, Any, Any], float] | None = None) -> list:
    """La serie entera de una corrida publicada: una fila por minuto, con la carga integrada desde 0 en el arribo.

    La integración va como la del núcleo: la señal del estado que EMPIEZA el minuto mueve la carga del minuto
    siguiente (`systemic_burden_after` lee el estado de inicio), así que la fila del minuto n lleva la señal de n y la
    carga que de ella sale.
    """
    rows, carried = [], 0.0
    for index, state in enumerate(states):
        row = minute_reading(state, anchors, profile, previous=carried, witness=witness,
                             availability=availability, diffusive=diffusive)
        row["minute"] = int(index)
        carried = float(row["burden_after"])
        rows.append(row)
    return rows


def core_delivery_series(states: Sequence[Any], anchors: Any, profile: Any, *,
                         witness: str = READING_WITNESS) -> list:
    """Lo que el núcleo de HOY produciría sobre estos mismos estados: la vía de entrega sola, sin sustrato ni cerebro.

    Es el control negativo de la lectura, construido aparte y no derivado de ella: se llama a las piezas del núcleo
    directamente, sin pasar por `combine_reversible` ni por el lector de sustrato. Si la lectura con los tres campos
    `UNSET` no coincide con esto minuto a minuto, el contrato de omisión está roto.
    """
    sc, en, _, _ = _core()
    amendment = _witness(witness)
    memory = en.EncephalopathyProfile(burden_rise_tau=amendment.burden_rise_tau,
                                      burden_clear_tau=amendment.burden_clear_tau)
    rows, carried = [], 0.0
    for index, state in enumerate(states):
        signal = 1.0 if not state.R.pulse_present else float(
            sc.delivery_failure(float(sc._coordinates(state, anchors, profile)[0]), amendment))
        carried = float(en.burden_after(carried, signal, 1.0, memory))
        floor = float(sc.primary_neurologic(state, anchors))
        rows.append({"minute": int(index), "signal": round(signal, 10), "burden_after": round(carried, 10),
                     "level": int(sc.category_index(max(floor, carried)))})
    return rows


def integrate(states: Sequence[Any], anchors: Any, profile: Any, signal: Callable[[Any, Any, Any], float], *,
              witness: str = READING_WITNESS) -> dict:
    """Integra CUALQUIER señal en [0, 1] con la memoria del núcleo y devuelve su pico y la peor categoría.

    Existe para que una pregunta del tipo «¿qué pasaría si esta coordenada se compusiera así?» se conteste con la
    MISMA integración y la MISMA escala que el núcleo usa, y no con una aritmética inventada para la ocasión. No
    elige ninguna composición: la composición es la función que el llamador entrega.
    """
    sc, en, _, _ = _core()
    amendment = _witness(witness)
    memory = en.EncephalopathyProfile(burden_rise_tau=amendment.burden_rise_tau,
                                      burden_clear_tau=amendment.burden_clear_tau)
    carried, peak, worst, rows = 0.0, 0.0, 0, []
    for index, state in enumerate(states):
        value = float(signal(state, anchors, profile))
        if not 0.0 <= value <= 1.0:
            raise NotPartOfThisReading(f"an integrated signal is a share in [0, 1], not {value!r}")
        carried = float(en.burden_after(carried, value, 1.0, memory))
        peak = max(peak, carried)
        floor = float(sc.primary_neurologic(state, anchors))
        level = int(sc.category_index(max(floor, carried)))
        worst = max(worst, level)
        rows.append({"minute": int(index), "signal": round(value, 10), "burden_after": round(carried, 10),
                     "level": level})
    return {"witness": witness, "minutes": rows, "peak_burden": round(peak, 10), "worst_level": worst}


# -- el alcance del lector de sustrato en las familias migradas ---------------------------------------------------

def substrate_reach(states: Sequence[Any], anchors: Any, profile: Any) -> dict:
    """Si la señal del sustrato se MUEVE en esta corrida, que es lo que decide si el lector puede llegar a algo.

    Un lector declarado sobre un canal que nadie escribe es un lector vivo con la entrada estructuralmente no
    disponible: corre todos los minutos, se evalúa, y aporta siempre lo mismo. Distinguir eso de «el lector no corre»
    es la diferencia entre una medición y una suposición, y por eso se mide el canal y no el resultado.
    """
    values = [_number(getattr(state, SUBSTRATE_CHANNEL, None)) for state in states]
    present = [value for value in values if isinstance(value, float)]
    moved = bool(present) and (max(present) - min(present)) > 0.0
    return {"channel": SUBSTRATE_CHANNEL, "minutes": len(values), "declared_every_minute": len(present) == len(values),
            "first": values[0] if values else None, "last": values[-1] if values else None,
            "min": min(present) if present else None, "max": max(present) if present else None,
            "moved": moved,
            "span": round(max(present) - min(present), 10) if present else None,
            "says": ("the substrate channel does not move in this run, so a declared reader is reached every minute "
                     "and its input is structurally unavailable" if not moved else
                     "the substrate channel moves in this run, so a declared reader would change the reading")}


def with_candidate_reader(profile: Any, mapping, gain, rule):
    """Una COPIA de desarrollo del perfil con los tres campos declarados. Nada elegido: el llamador trae los valores.

    Se devuelve una copia por `dataclasses.replace`, de modo que el perfil de la corrida publicada no se toca y la
    propia prueba puede afirmar que sigue `UNSET` después.
    """
    import dataclasses
    _, _, _, substrate = _core()
    substrate.check_mapping(mapping)
    substrate.check_gain(gain)
    substrate.check_rule(rule)
    return dataclasses.replace(profile, cerebral_glucose_mapping=None if mapping is None else tuple(
        (float(a), float(b)) for a, b in mapping), cerebral_glucose_gain=gain, reversible_load_rule=rule)


# -- dónde mordería el doble conteo que la investigación previa localizó -------------------------------------------

def shared_coordinate_sites(states: Sequence[Any], anchors: Any, profile: Any, *,
                            diffusive: Callable[[Any, Any, Any], float] | None = None) -> dict:
    """En qué minutos de ESTA corrida están vivas a la vez la rampa difusiva (L3b) y el déficit de demanda (L4).

    No vuelve a medir la identidad: la cita (`SHARED_COORDINATE`). Lo que mide es **dónde mordería** en las corridas
    publicadas, que es población distinta de la que la midió. Un minuto en el que las dos valen más que cero es un
    minuto en el que componerlas sumaría la misma compensación dos veces.
    """
    _, _, dv, _ = _core()
    reserve = float(getattr(profile, "oxygen_extraction_reserve", 1.0))
    rows, both = [], []
    for index, state in enumerate(states):
        demand = float(state.aux.oxygen_demand)
        delivery_index = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
        deficit = float(dv.effective_oxygen_deficit(demand, delivery_index, reserve))
        shortfall = None if diffusive is None else float(diffusive(state, anchors, profile))
        live = bool(deficit > 0.0 and shortfall is not None and shortfall > 0.0)
        if live:
            both.append(int(index))
        rows.append({"minute": int(index), "demand_index": round(demand, 6),
                     "delivery_index": round(delivery_index, 6), "l4_unmet_demand": round(deficit, 6),
                     "l3b_diffusive_shortfall": None if shortfall is None else round(shortfall, 6),
                     "both_live": live})
    return {"extraction_reserve": reserve, "critical_delivery_is": "demand / reserve",
            "minutes": rows, "minutes_both_live": both,
            "diffusive_was_read": diffusive is not None,
            "shared_coordinate": dict(SHARED_COORDINATE),
            "composed_here": False,
            "says": ("these are the minutes where composing L3b beside the core's L4 deficit would double count the "
                     "SAME compensation; which layer owns the coordinate is decision 6 and is not taken here")}


def statement() -> dict:
    _, _, _, substrate = _core()
    return {"layer": LAYER_ID, "version": LAYER_VERSION, "decision_reference": DECISION_REFERENCE,
            "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "writes_any_consciousness": WRITES_ANY_CONSCIOUSNESS, "read_by_any_screen": READ_BY_ANY_SCREEN,
            "moves_any_core_threshold": MOVES_ANY_CORE_THRESHOLD,
            "coordinates": list(COORDINATES), "reading_witness": READING_WITNESS,
            "substrate_channel": SUBSTRATE_CHANNEL,
            "substrate_module": substrate.statement(),
            "chosen": {"reversible_rule": CHOSEN_REVERSIBLE_RULE, "glucose_mapping": CHOSEN_GLUCOSE_MAPPING,
                       "glucose_gain": CHOSEN_GLUCOSE_GAIN, "cerebral_coordinate": CHOSEN_CEREBRAL_COORDINATE,
                       "amendment_2_witness": CHOSEN_AMENDMENT_2_WITNESS, "magnitude": APPROVED_MAGNITUDE},
            "shared_coordinate": dict(SHARED_COORDINATE)}
