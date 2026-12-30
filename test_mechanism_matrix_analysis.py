"""La matriz de los mecanismos fisiológicos comunes: disponible, activado, con contribución DEMOSTRADA, la orden que
lo mueve, y quién todavía no lo ejerce.

EL ENCARGO, EN UNA FRASE. «No confundas activación de una vía con demostración de su contribución fisiológica.» Este
arnés separa las dos cosas con dos restas distintas y las mide; no las declara.

LAS CINCO COLUMNAS, Y DE DÓNDE SALE CADA UNA.

1. **DISPONIBLE** -- el núcleo declara el mecanismo. Se lee de las propias constantes ``Source`` de clase
   ``CORE_COUPLING`` del núcleo (``clinical_core.derived`` y ``clinical_core.integration``) y de los campos de
   ``AuxiliaryState`` que **no** tienen ``Source`` propio, que son las coordenadas reversibles que las enmiendas
   añadieron. No es una lista escrita a mano: es introspección del paquete.

2. **ACTIVADO** -- la vía dispara en la corrida de esa familia. Se **reutiliza** la medición ya publicada
   (``test_family_consolidation_analysis.coupling_matrix``), que además trae la primera resta: el **control negativo
   por familia** (la misma llegada y el mismo perfil **sin** los escritores de la familia) distingue «lo dispara el
   mecanismo de la familia» de «se mueve sólo porque la llegada del caso trae una carga que decae». No se vuelve a
   construir ese arnés.

3. **CONTRIBUCIÓN CAUSAL DEMOSTRADA** -- es la columna nueva, y la segunda resta: **la ablación de la vía**. Para cada
   vía y cada familia se buscan, campo por campo del perfil común, las **compuertas** de esa vía -- los campos cuya
   neutralización cambia *lo que la vía escribe* -- y se mide si neutralizarlas cambia la **trayectoria observable**
   (lo que una pantalla clínica podría mostrar). Una vía que dispara y cuya ablación deja la trayectoria idéntica bit a
   bit **no ha demostrado ninguna contribución fisiológica**: escribe en un sitio que nadie lee. La distinción que el
   encargo pedía es exactamente ésta, y aquí es una medición.

   Por qué hacen falta compuertas ESPECÍFICAS. ``deficit_to_tone_gain`` mueve la trayectoria y mueve lo que escriben
   casi todas las vías, porque está aguas arriba de todas: con ella sola no se demuestra nada de ninguna vía en
   particular. Por eso la demostración limpia exige una compuerta que cambie lo que escribe **esa** vía y **ninguna
   otra**; donde no existe, se declara que la ablación no es aislable en esa familia y no se afirma más.

4. **LA INTERVENCIÓN QUE LA MUEVE** -- medida sobre las órdenes que los adaptadores **registrados construyen de
   verdad**, no sobre lo que su documentación dice que mapean. Para cada clase de orden se arma el evento espejado que
   la sombra entrega, se le pide al adaptador el contribuidor, y se corre el caso **con** y **sin** él. Una clase que el
   adaptador declara hueco no construye nada y por tanto no mueve ninguna vía: eso también queda medido.

5. **QUIÉN TODAVÍA NO LA EJERCE** -- el complemento de la columna 3 sobre las seis familias.

Y LA SEXTA LECTURA, que es la otra mitad del encargo: la **coordenada compartida** entre la rampa difusiva (L3b) y la
reserva de extracción (L4). La identidad ``E_puntos = AV x required_extraction x (s/b)`` **no se vuelve a derivar**: se
cita de la investigación previa. Lo que se añade es una **compuerta ejecutable**: cuántos caminos independientes
llevan hoy esa misma razón ``demanda / entrega`` hasta algo que el residente puede ver. Hoy es uno; la compuerta falla
el día que sean dos, y **discrimina**: admite una segunda fuente genuinamente independiente (el sustrato de glucosa de
la Enmienda 5) y rechaza la que comparte la coordenada (la rampa difusiva).

LO QUE ESTE MÓDULO NO HACE. No edita ``clinical_core/``, no toca el lector, no escribe, no persiste, no llama a
ninguna IA, ninguna pantalla lo importa, no elige ni calibra ninguna magnitud y no amplía ninguna autoridad
(``COMMON_CORE_RUNTIME_AUTHORITY`` sigue en ``False``). Las copias de perfil de la ablación son **copias locales de
prueba** por ``dataclasses.replace``: controles, nunca candidatos.

POR QUÉ SE LLAMA ASÍ. Igual que ``test_family_consolidation_analysis.py`` y ``test_tone_pathway_analysis.py``: alcanza
``clinical_core`` y el invariante de aislamiento de la Fase 3 sólo exime de eso a la capa de sombra declarada y al
código de prueba. No define ninguna función ``test_*``: pytest no recoge nada de aquí.

CADA CIFRA DE ``MEASURED`` SE RECALCULA EN ``test_mechanism_matrix.py``.
"""
from __future__ import annotations

import dataclasses
import functools
import math
from types import MappingProxyType
from typing import Any, Callable, Mapping, Sequence

import runtime_shadow_families as rsf
import runtime_shadow as rs
import test_family_consolidation_analysis as fca

MODULE_VERSION = "P3-MECH-MATRIX-1"

#: Nada de esto está elegido, calibrado ni aprobado. Se declara para que una prueba lo fije.
CHOSEN_SHARED_COORDINATE_OWNER = None
CHOSEN_REVERSIBLE_RULE = None
APPROVED_MAGNITUDE = None
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False

#: El horizonte: el mismo que la consolidación y las baterías de aceptación de la sombra. No se elige por su resultado.
HORIZON_MIN = fca.HORIZON_MIN

#: Lo que una pantalla clínica podría mostrar de la capa derivada. Separado a propósito de los índices internos
#: (``delivery_rel``, ``output_rel``, ``pressure_rel``), que no son observables de cabecera: una vía que sólo mueve un
#: índice interno no ha demostrado que alcance al residente.
OBSERVABLE = ("sbp", "dbp", "map", "pulse_rate_bpm", "monitor_rate_bpm", "respiratory_rate", "spo2", "crt_s",
              "lactate", "consciousness_level", "rhythm", "pulse_present")
INTERNAL_INDEX = ("delivery_rel", "output_rel", "pressure_rel")


class NotPartOfThisMatrix(Exception):
    """Una vía, una familia o una clase de orden que esta matriz no representa. Falla cerrado: nada se supone."""


# -- 1 · DISPONIBLE: lo que el núcleo declara, leído del propio paquete -----------------------------------------

@functools.lru_cache(maxsize=None)
def declared_mechanisms() -> dict:
    """Todo mecanismo común que el núcleo declara, por introspección y no por una lista escrita a mano.

    Dos clases, y la diferencia importa:

    * ``coupling`` -- tiene una constante ``Source`` de clase ``CORE_COUPLING`` en el núcleo, así que cada minuto que
      escribe queda con su procedencia y es **medible** en la corrida;
    * ``reversible_coordinate`` -- es un campo de ``AuxiliaryState`` **sin** ``Source`` propio, que es exactamente lo
      que son las coordenadas que las enmiendas añadieron: nada las escribe salvo un perfil que las declare, y por eso
      no aparecen nunca en una procedencia mientras el perfil no las encienda.
    """
    from clinical_core import derived as dv, integration as ig, state as cs
    from clinical_core.provenance import Source, SourceKind

    couplings = {}
    for module in (dv, ig):
        for name, value in vars(module).items():
            if isinstance(value, Source) and value.kind is SourceKind.CORE_COUPLING:
                couplings.setdefault(value.id, []).append(f"{module.__name__}.{name}")
    reversible = tuple(field.name for field in dataclasses.fields(cs.AuxiliaryState)
                       if field.name not in dv.AUXILIARY_SOURCES)
    return {
        "coupling": {key: tuple(sorted(where)) for key, where in sorted(couplings.items())},
        "reversible_coordinate": reversible,
        "auxiliary_with_a_source": tuple(sorted(dv.AUXILIARY_SOURCES)),
    }


# -- 2 · ACTIVADO: se reutiliza la medición ya publicada, no se rehace ------------------------------------------

#: Las tres clases de la consolidación, reutilizadas sin redefinirlas.
CAUSAL = fca.CAUSAL
ARRIVAL = fca.ARRIVAL
UNTOUCHED = fca.UNTOUCHED


@functools.lru_cache(maxsize=None)
def activation(minutes: int = HORIZON_MIN) -> dict:
    """``coupling_matrix`` tal cual: qué vía dispara en qué familia y quién la dispara.

    Se **reutiliza**. El control negativo por familia que distingue (2) de (3) en la lectura de la consolidación ya
    está ahí y volver a construirlo sería gastar el doble por el mismo número.
    """
    return fca.coupling_matrix(minutes)


def _source_of(pathway: str) -> str:
    """El identificador del acoplamiento del núcleo dentro del nombre ``canal <- fuente`` de la consolidación."""
    if " <- " not in pathway:
        raise NotPartOfThisMatrix(f"{pathway!r} no tiene la forma 'coordenada <- fuente' de la consolidación")
    return pathway.split(" <- ", 1)[1]


@functools.lru_cache(maxsize=None)
def availability_versus_activation(minutes: int = HORIZON_MIN) -> dict:
    """La primera lectura de la matriz: cuántos mecanismos DISPONIBLES llega a disparar alguna familia.

    Es la columna 1 contra la columna 2, que hasta ahora nadie había cruzado: la consolidación contó las once vías
    «que llegan a disparar» y no contó el denominador.
    """
    declared = declared_mechanisms()
    fired_sources = {_source_of(name) for name in activation(minutes)}
    coupling = set(declared["coupling"])
    return {
        "declared_couplings": tuple(sorted(coupling)),
        "declared_reversible_coordinates": declared["reversible_coordinate"],
        "fire_in_at_least_one_family": tuple(sorted(coupling & fired_sources)),
        "never_fire_in_any_family": tuple(sorted(coupling - fired_sources)),
        "fire_but_are_not_declared_couplings": tuple(sorted(fired_sources - coupling)),
    }


# -- 3 · CONTRIBUCIÓN DEMOSTRADA: la ablación de la vía --------------------------------------------------------

NOT_ACTIVATED = "NOT_ACTIVATED_IN_THIS_FAMILY"
ACTIVATED_NOT_DEMONSTRATED = "ACTIVATED_WITH_NO_DEMONSTRATED_CONTRIBUTION"
DEMONSTRATED_SPECIFIC = "CONTRIBUTION_DEMONSTRATED_BY_A_SPECIFIC_GATE"
DEMONSTRATED_BY_WRITER = "CONTRIBUTION_DEMONSTRATED_BY_REMOVING_ITS_OWN_WRITER"
DEMONSTRATED_SHARED = "CONTRIBUTION_DEMONSTRATED_ONLY_THROUGH_A_SHARED_GATE"
NOT_ABLATABLE = "NO_ABLATION_THE_CORE_ACCEPTS"

CONTRIBUTION_CLASSES = (NOT_ACTIVATED, ACTIVATED_NOT_DEMONSTRATED, DEMONSTRATED_SPECIFIC, DEMONSTRATED_BY_WRITER,
                        DEMONSTRATED_SHARED, NOT_ABLATABLE)
#: Las tres clases que cuentan como contribución demostrada. Una sola lista, para que ninguna lectura invente otra.
DEMONSTRATED = (DEMONSTRATED_SPECIFIC, DEMONSTRATED_BY_WRITER, DEMONSTRATED_SHARED)

#: La escalera de valores neutros que se le prueba a un campo del perfil, en orden; vale el primero que el núcleo
#: acepta. ``0.0`` apaga una ganancia; ``None`` retira un lector opcional. El valor grande es **sólo** para un campo
#: cuyo nombre termina en ``_tau_min``, porque ahí «apagado» no es 0 (que es una división por cero que el núcleo
#: rechaza) sino un tiempo de aclaramiento infinito. La regla va por nombre, se declara aquí, y una prueba comprueba
#: que no se le aplica a ningún otro campo.
NEUTRAL_LADDER = (0.0, None)
TAU_SUFFIX = "_tau_min"
TAU_NEUTRAL = 1e12
#: Un interruptor estructural booleano se apaga con ``False``, no con 0,0: el núcleo exige el tipo y rechaza el
#: número. Es el caso del candidato común de mecánica respiratoria (``respiratory_mechanics``).
BOOL_NEUTRAL = (False,)


def _neutral_values(field_name: str, value: Any) -> tuple:
    if isinstance(value, bool):
        return BOOL_NEUTRAL
    if field_name.endswith(TAU_SUFFIX):
        return NEUTRAL_LADDER + (TAU_NEUTRAL,)
    return NEUTRAL_LADDER


def _is_ablatable(value: Any) -> bool:
    """Un campo que ya está neutro no se ablaciona: no hay nada que quitar.

    Se excluyen además las cadenas y las tuplas (mapeos y niveles): su neutro no es un número y neutralizarlos sería
    otra pregunta -- la de retirar un lector entero, que es la decisión FAM-D2/FAM-D4 y no se toma aquí.
    """
    if value is None or value is False or isinstance(value, (str, tuple)):
        return False
    return not (isinstance(value, (int, float)) and float(value) == 0.0)


def pathway_writes(trajectory) -> dict:
    """Vía común -> el total absoluto que escribió en la corrida, de la propia procedencia del núcleo.

    Es la magnitud, no el disparo: ``coupling_matrix`` ya mide el disparo. Lo que la ablación necesita es si **cambia
    lo que la vía escribe**, y para eso hace falta el total.
    """
    out: dict = {}
    for record in trajectory.records:
        for delta in record.deltas:
            if delta.source.kind.value == "core_coupling" and delta.amount != 0.0:
                key = f"{delta.channel.value} <- {delta.source.id}"
                out[key] = out.get(key, 0.0) + abs(float(delta.amount))
        for change in record.auxiliary:
            if change.before != change.after:
                key = f"aux.{change.quantity} <- {change.source.id}"
                out[key] = out.get(key, 0.0) + abs(float(change.after) - float(change.before))
    return {key: round(value, 12) for key, value in out.items()}


def observable_series(trajectory) -> tuple:
    """La trayectoria observable: lo que una pantalla clínica podría mostrar, minuto a minuto."""
    return tuple(tuple(reading.to_dict().get(name) for name in OBSERVABLE) for reading in trajectory.derived())


def internal_series(trajectory) -> tuple:
    return tuple(tuple(reading.to_dict().get(name) for name in INTERNAL_INDEX) for reading in trajectory.derived())


def _open(family: str, case_id: str):
    runner = rsf.ShadowPhysiologyRunner.open(family, case_id)
    if runner is None or runner.anchors is None:
        return None
    return runner


@functools.lru_cache(maxsize=None)
def ablation_sweep(family: str, case_id: str, minutes: int = HORIZON_MIN) -> dict | None:
    """Campo por campo del perfil común: qué vía cambia lo que escribe, y si la trayectoria observable se mueve.

    La corrida base lleva los escritores de la familia, como la sombra. Cada ablación es **una copia local de prueba**
    del perfil (``dataclasses.replace``) con un solo campo neutralizado; el perfil de la familia no se toca y una
    prueba lo comprueba después. Un campo que el núcleo rechaza en todos sus valores neutros queda registrado como
    rechazado, nunca como «sin efecto».
    """
    from clinical_core import integration

    runner = _open(family, case_id)
    if runner is None:
        return None
    base = integration.run(runner.anchors, runner.contributors(), minutes, runner.profile)
    base_writes, base_obs, base_idx = pathway_writes(base), observable_series(base), internal_series(base)

    fields_seen, refused = {}, {}
    for field in dataclasses.fields(runner.profile):
        value = getattr(runner.profile, field.name)
        if not _is_ablatable(value):
            continue
        errors = []
        for neutral in _neutral_values(field.name, value):
            try:
                copy = dataclasses.replace(runner.profile, **{field.name: neutral})
                trajectory = integration.run(runner.anchors, runner.contributors(), minutes, copy)
            except Exception as error:   # el núcleo rechaza ese neutro: es un dato, no un fallo del arnés
                errors.append(f"{neutral!r}: {type(error).__name__}")
                continue
            writes = pathway_writes(trajectory)
            fields_seen[field.name] = {
                "neutral": neutral,
                "writes_changed": tuple(sorted(key for key in set(base_writes) | set(writes)
                                               if base_writes.get(key) != writes.get(key))),
                "observable_moved": observable_series(trajectory) != base_obs,
                "internal_moved": internal_series(trajectory) != base_idx,
            }
            break
        else:
            refused[field.name] = tuple(errors)
    # La segunda ablación, y la que el encargo nombra literalmente: QUITARLE EL ESCRITOR. Un contribuidor de la
    # familia fuera, uno por vez, con la misma llegada y el mismo perfil. Es la única ablación posible de una
    # coordenada auxiliar que el núcleo compone de los cambios que las familias declaran (la eficiencia mecánica, la
    # disponibilidad central): no hay campo del perfil que la apague, porque no es una ganancia sino una suma.
    writers_seen = {}
    contributors = tuple(runner.contributors())
    for index, writer in enumerate(contributors):
        kept = contributors[:index] + contributors[index + 1:]
        key = getattr(getattr(writer, "source", None), "key", None) or f"{type(writer).__name__}#{index}"
        try:
            trajectory = integration.run(runner.anchors, kept, minutes, runner.profile)
        except Exception as error:
            writers_seen[key] = {"refused": f"{type(error).__name__}"}
            continue
        writes = pathway_writes(trajectory)
        writers_seen[key] = {
            "writes_changed": tuple(sorted(name for name in set(base_writes) | set(writes)
                                           if base_writes.get(name) != writes.get(name))),
            "observable_moved": observable_series(trajectory) != base_obs,
            "internal_moved": internal_series(trajectory) != base_idx,
        }
    return {"family": family, "case_id": case_id, "minutes": minutes,
            "pathways": tuple(sorted(base_writes)), "fields": fields_seen, "refused": refused,
            "writers": writers_seen,
            "profile_untouched": all(getattr(runner.profile, name) == getattr(rsf.ADAPTERS[family].profile(rsf.COMMITTED),
                                                                              name)
                                     for name in (field.name for field in dataclasses.fields(runner.profile)))}


@functools.lru_cache(maxsize=None)
def contribution(minutes: int = HORIZON_MIN) -> dict:
    """Vía -> familia -> si su contribución a la trayectoria observable está DEMOSTRADA, y con qué compuerta.

    La clasificación, que es el corazón del encargo:

    * ``NOT_ACTIVATED_IN_THIS_FAMILY`` -- la vía no escribe nada en esa familia;
    * ``ACTIVATED_WITH_NO_DEMONSTRATED_CONTRIBUTION`` -- escribe, y **ninguna** ablación que cambie lo que escribe
      mueve la trayectoria observable: su escritura no se lee;
    * ``CONTRIBUTION_DEMONSTRATED_BY_A_SPECIFIC_GATE`` -- existe un campo que cambia lo que escribe **esa** vía y
      ninguna otra, y neutralizarlo mueve la trayectoria: la contribución está demostrada y aislada;
    * ``CONTRIBUTION_DEMONSTRATED_ONLY_THROUGH_A_SHARED_GATE`` -- se mueve, pero toda compuerta que la mueve mueve
      también otras vías: la ablación no es aislable y no se afirma más de lo medido;
    * ``NO_PROFILE_GATE_THE_CORE_ACCEPTS`` -- escribe y ningún campo del perfil, en ningún valor neutro que el núcleo
      acepte, cambia lo que escribe: no hay ablación posible por esta vía de medida.
    """
    sweeps = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        for case_id in adapter.cases:
            sweep = ablation_sweep(family, case_id, minutes)
            if sweep is not None:
                sweeps[f"{family}/{case_id}"] = sweep
    names = sorted({name for sweep in sweeps.values() for name in sweep["pathways"]}
                   | set(activation(minutes)))
    matrix: dict = {}
    for name in names:
        row = {}
        for family, adapter in sorted(rsf.ADAPTERS.items()):
            verdicts = []
            for case_id in adapter.cases:
                sweep = sweeps.get(f"{family}/{case_id}")
                if sweep is None:
                    continue
                verdicts.append(_verdict_for(name, sweep))
            row[family] = _strongest(verdicts)
        matrix[name] = {
            "per_family": row,
            "demonstrated_in": tuple(sorted(f for f, v in row.items()
                                            if v["verdict"] in DEMONSTRATED)),
            "activated_without_demonstration_in": tuple(sorted(f for f, v in row.items()
                                                               if v["verdict"] == ACTIVATED_NOT_DEMONSTRATED)),
        }
    return matrix


def _verdict_for(pathway: str, sweep: Mapping) -> dict:
    if pathway not in sweep["pathways"]:
        return {"verdict": NOT_ACTIVATED, "gates": (), "specific_gates": (), "writers": (),
                "case_id": sweep["case_id"]}
    gates = tuple(sorted(name for name, row in sweep["fields"].items() if pathway in row["writes_changed"]))
    specific = tuple(name for name in gates if sweep["fields"][name]["writes_changed"] == (pathway,))
    specific_moving = tuple(name for name in specific if sweep["fields"][name]["observable_moved"])
    moving = tuple(name for name in gates if sweep["fields"][name]["observable_moved"])
    writers = tuple(sorted(name for name, row in sweep.get("writers", {}).items()
                           if pathway in row.get("writes_changed", ())))
    writers_specific = tuple(name for name in writers
                             if sweep["writers"][name]["writes_changed"] == (pathway,))
    writers_moving = tuple(name for name in writers_specific if sweep["writers"][name]["observable_moved"])
    if specific_moving:
        verdict = DEMONSTRATED_SPECIFIC
    elif writers_moving:
        verdict = DEMONSTRATED_BY_WRITER
    elif moving:
        verdict = DEMONSTRATED_SHARED
    elif gates or writers:
        verdict = ACTIVATED_NOT_DEMONSTRATED
    else:
        verdict = NOT_ABLATABLE
    return {"verdict": verdict, "gates": gates, "specific_gates": specific,
            "specific_gates_that_move_the_observable": specific_moving,
            "writers": writers, "specific_writers_that_move_the_observable": writers_moving,
            "case_id": sweep["case_id"]}


#: De más a menos demostrado. Con dos casos de una misma familia vale el más fuerte: una contribución demostrada en un
#: caso certificado está demostrada en esa familia, y lo contrario (exigir los dos) castigaría a la familia por tener
#: un caso donde la vía no se activa.
_STRENGTH = (DEMONSTRATED_SPECIFIC, DEMONSTRATED_BY_WRITER, DEMONSTRATED_SHARED, NOT_ABLATABLE,
             ACTIVATED_NOT_DEMONSTRATED, NOT_ACTIVATED)


def _strongest(verdicts: Sequence[Mapping]) -> dict:
    if not verdicts:
        return {"verdict": NOT_ACTIVATED, "gates": (), "specific_gates": (), "case_id": None}
    return min(verdicts, key=lambda item: _STRENGTH.index(item["verdict"]))


ACTIVATION_IS_NOT_DEMONSTRATION = "ACTIVATED_PATHWAYS_WHOSE_PHYSIOLOGICAL_CONTRIBUTION_IS_NOT_DEMONSTRATED"


@functools.lru_cache(maxsize=None)
def activation_versus_contribution(minutes: int = HORIZON_MIN) -> dict:
    """El cruce que el encargo pedía: dónde activación y contribución NO coinciden.

    Dos asimetrías, y son distintas:

    * una vía **activada** cuya contribución no está demostrada: escribe y no se lee;
    * una vía cuya contribución **sí** está demostrada en una familia donde la activa la llegada del caso y no el
      mecanismo de la familia: la vía alcanza al residente, pero no por la enfermedad que se está tratando.
    """
    acts, contribs = activation(minutes), contribution(minutes)
    written_not_read, reached_but_not_by_the_family = {}, {}
    for name, row in contribs.items():
        for family, verdict in row["per_family"].items():
            if verdict["verdict"] == ACTIVATED_NOT_DEMONSTRATED:
                written_not_read.setdefault(name, []).append(family)
            if (verdict["verdict"] in DEMONSTRATED
                    and family in acts.get(name, {}).get("arrival_only_in", ())):
                reached_but_not_by_the_family.setdefault(name, []).append(family)
    return {
        "written_and_not_read": {name: tuple(sorted(value)) for name, value in sorted(written_not_read.items())},
        "reaches_the_observable_but_the_arrival_activates_it":
            {name: tuple(sorted(value)) for name, value in sorted(reached_but_not_by_the_family.items())},
    }


# -- 4 · LA INTERVENCIÓN QUE MUEVE CADA VÍA ---------------------------------------------------------------------

#: El evento espejado que la sombra entrega para cada clase de orden, con el contenido mínimo que el adaptador lee.
#: Se arma aquí porque la medición es sobre **lo que el adaptador construye**, y para eso hay que pedírselo. Ningún
#: valor de aquí es una dosis aprobada: son sondas de medición, declaradas.
ORDER_PROBES = MappingProxyType({
    "oxygen": {"fio2_after": 0.60},
    "fluid": {"action": {"volume_ml": 1000.0}},
    "blood": {"action": {"units": 2}},
    "ppi": {"action": {}},
    "naloxone": {"action": {"dose_mg": 0.4, "route": "iv"}},
})
PROBE_MINUTE = 5

#: Las dos órdenes cuyo contribuidor NO se arma del evento sino del reloj del propio motor heredado, que el adaptador
#: lee de ``family_state``. Se miden igual, por la misma puerta, con la clave que cada adaptador lee.
ENGINE_CLOCK_PROBES = MappingProxyType({
    "gi_bleed": ("endoscopy_at", "EndoscopicHemostasis"),
    "acs": ("reperfusion_at", "CoronaryReperfusion"),
})
ENGINE_CLOCK_MINUTE = 20

BUILDS_NOTHING = "BUILDS_NO_CONTRIBUTOR"
MOVES_NO_PATHWAY = "BUILDS_A_CONTRIBUTOR_AND_MOVES_NO_COMMON_PATHWAY"


def _probe_event(kind: str):
    probe = ORDER_PROBES.get(kind, {})
    return rs.MirroredAction(f"m{PROBE_MINUTE:03d}-0-{kind}", PROBE_MINUTE, kind,
                             dict(probe.get("action", {})), {}, float(probe.get("fio2_after", 0.21)))


@functools.lru_cache(maxsize=None)
def intervention_reach(minutes: int = HORIZON_MIN) -> dict:
    """Familia -> clase de orden -> qué vía común mueve el contribuidor que el adaptador construye de verdad.

    La corrida de comparación lleva **sólo** los escritores de la familia; la otra, esos más el contribuidor que el
    adaptador devolvió. La diferencia de ``pathway_writes`` es la vía que la orden mueve, y la de la serie observable
    es si el residente lo vería.
    """
    from clinical_core import integration

    out: dict = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        case_id = adapter.cases[0]
        runner = _open(family, case_id)
        if runner is None:
            continue
        base = integration.run(runner.anchors, runner.family_writers, minutes, runner.profile)
        base_writes, base_obs = pathway_writes(base), observable_series(base)
        rows = {}
        kinds = sorted(set(adapter.maps) | set(adapter.gaps_declared))
        for kind in kinds:
            built, gaps = adapter.interventions([_probe_event(kind)], None)
            rows[kind] = _reach_row(runner, built, gaps, base_writes, base_obs, minutes,
                                    mapped=kind in adapter.maps)
        clock = ENGINE_CLOCK_PROBES.get(family)
        if clock is not None:
            key, expected = clock
            built, gaps = adapter.interventions([], {"family_state": {key: ENGINE_CLOCK_MINUTE}})
            rows[f"({key})"] = _reach_row(runner, built, gaps, base_writes, base_obs, minutes, mapped=True,
                                          expected_contributor=expected)
        out[family] = {"case_id": case_id, "orders": rows}
    return out


def _reach_row(runner, built: Sequence, gaps: Sequence, base_writes: Mapping, base_obs: tuple, minutes: int,
               *, mapped: bool, expected_contributor: str | None = None) -> dict:
    from clinical_core import integration

    row = {"mapped_by_the_adapter": bool(mapped),
           "contributors": tuple(type(item).__name__ for item in built),
           "gaps": tuple(gap.get("kind", "") for gap in gaps)}
    if expected_contributor is not None:
        row["expected_contributor"] = expected_contributor
    if not built:
        row.update({"status": BUILDS_NOTHING, "moves": (), "observable_moved": False})
        return row
    try:
        trajectory = integration.run(runner.anchors, tuple(runner.family_writers) + tuple(built), minutes,
                                     runner.profile)
    except Exception as error:
        row.update({"status": f"REFUSED_BY_THE_CORE:{type(error).__name__}", "moves": (),
                    "observable_moved": False})
        return row
    writes = pathway_writes(trajectory)
    moves = tuple(sorted(key for key in set(base_writes) | set(writes) if base_writes.get(key) != writes.get(key)))
    row.update({"status": MOVES_NO_PATHWAY if not moves else "MOVES_A_COMMON_PATHWAY", "moves": moves,
                "observable_moved": observable_series(trajectory) != base_obs})
    return row


EXERCISED_WITH_NO_ORDER_THAT_MOVES_IT = "A_FAMILY_EXERCISES_A_PATHWAY_NO_ORDER_IT_MAPS_CAN_MOVE"
ORDER_REACHES_THE_SCREEN_THROUGH_NO_COMMON_PATHWAY = "AN_ORDER_MOVES_THE_OBSERVABLE_THROUGH_NO_COMMON_PATHWAY"


@functools.lru_cache(maxsize=None)
def intervention_versus_exercise(minutes: int = HORIZON_MIN) -> dict:
    """El cruce de las columnas 3 y 4: ¿puede el residente actuar sobre el mecanismo que la familia ejerce?

    Y la pregunta inversa: ¿hay órdenes que mueven lo que el residente ve **sin pasar por ninguna vía común**?
    """
    reach, contribs = intervention_reach(minutes), contribution(minutes)
    acts = activation(minutes)
    moved_by_order: dict = {}
    for family, entry in reach.items():
        for kind, row in entry["orders"].items():
            for pathway in row["moves"]:
                moved_by_order.setdefault(family, {}).setdefault(pathway, []).append(kind)
    no_order: dict = {}
    for family in sorted(rsf.ADAPTERS):
        exercised = tuple(sorted(name for name, row in acts.items() if family in row["exercised_by"]))
        unreachable = tuple(name for name in exercised if name not in moved_by_order.get(family, {}))
        if unreachable:
            no_order[family] = unreachable
    bypass = {}
    for family, entry in reach.items():
        for kind, row in entry["orders"].items():
            if row["observable_moved"] and not row["moves"]:
                bypass.setdefault(family, []).append(kind)
    return {
        "pathways_an_order_moves": {family: {p: tuple(sorted(k)) for p, k in sorted(rows.items())}
                                    for family, rows in sorted(moved_by_order.items())},
        "exercised_with_no_order_that_moves_it": no_order,
        "orders_that_move_the_observable_through_no_common_pathway":
            {family: tuple(sorted(kinds)) for family, kinds in sorted(bypass.items())},
        "contribution_classes_present": tuple(sorted({row["per_family"][family]["verdict"]
                                                      for row in contribs.values()
                                                      for family in row["per_family"]})),
    }


# -- 5 · LA MATRIZ, las cinco columnas juntas -------------------------------------------------------------------

@functools.lru_cache(maxsize=None)
def matrix(minutes: int = HORIZON_MIN) -> dict:
    """Vía -> las cinco columnas, por familia. Es el entregable: la matriz medida, no escrita."""
    declared = declared_mechanisms()
    acts, contribs, reach = activation(minutes), contribution(minutes), intervention_reach(minutes)
    moved_by_order: dict = {}
    for family, entry in reach.items():
        for kind, row in entry["orders"].items():
            for pathway in row["moves"]:
                moved_by_order.setdefault(pathway, {}).setdefault(family, []).append(kind)
    families = tuple(sorted(rsf.ADAPTERS))
    rows = {}
    for name in sorted(set(acts) | set(contribs)):
        source = _source_of(name)
        per_family = {}
        for family in families:
            per_family[family] = {
                "activated": acts.get(name, {}).get("per_family", {}).get(family, UNTOUCHED),
                "contribution": contribs[name]["per_family"][family]["verdict"],
                "gates": contribs[name]["per_family"][family].get("specific_gates", ()),
                "orders_that_move_it": tuple(sorted(moved_by_order.get(name, {}).get(family, ()))),
            }
        rows[name] = {
            "available": source in declared["coupling"],
            "declared_at": declared["coupling"].get(source, ()),
            "per_family": per_family,
            "exercised_by": acts.get(name, {}).get("exercised_by", ()),
            "demonstrated_in": contribs[name]["demonstrated_in"],
            "no_family_exercises_it": tuple(f for f in families
                                            if f not in acts.get(name, {}).get("exercised_by", ())),
            "no_family_demonstrates_it": tuple(f for f in families if f not in contribs[name]["demonstrated_in"]),
        }
    unfired = availability_versus_activation(minutes)["never_fire_in_any_family"]
    for source in unfired:
        rows[f"(no escribe) <- {source}"] = {
            "available": True, "declared_at": declared["coupling"][source],
            "per_family": {family: {"activated": UNTOUCHED, "contribution": NOT_ACTIVATED, "gates": (),
                                    "orders_that_move_it": ()} for family in families},
            "exercised_by": (), "demonstrated_in": (), "no_family_exercises_it": families,
            "no_family_demonstrates_it": families,
        }
    return rows


# -- 6 · LA COORDENADA COMPARTIDA: una sola fuente de verdad, y la compuerta ejecutable --------------------------

#: La identidad ya medida. Se **cita**: no se vuelve a derivar aquí (encargo expreso, y repetirla costaría otras 848
#: corridas de minuto por el mismo número).
SHARED_COORDINATE = MappingProxyType({
    "name": "required_extraction = oxygen_demand / effective_delivery",
    "identity": "E_points(L3b) = AV x required_extraction(L4) x (s/b)",
    "measured_by": "la investigación previa de la rampa difusiva contra la reserva de extracción",
    "max_error": 4.92789e-05,
    "minutes_agreeing": 729,
    "minutes_measured": 848,
    "ceiling_is": "la desigualdad CRITICAL del núcleo (required_extraction > reserva), 0 desacuerdos en 848 minutos",
    "re_measured_here": False,
})

#: Las tres composiciones candidatas y lo que cuesta cada una, citadas de la misma investigación. **Ninguna elegida**:
#: elegir dueño es un juicio clínico y este arnés no lo toma.
OWNER_OPTIONS = MappingProxyType({
    "K1_RESERVE_OWNS_IT": {
        "says": "la reserva (L4) posee la coordenada; la rampa sólo ve la extracción que la compensación no cubrió",
        "costs": ("con la reserva neutra de 1,0 -- que es exactamente la del perfil GI-común -- el techo ES la "
                  "extracción normal y la rampa difusiva se apaga del todo: 0,000000 en los 301 minutos de las dos "
                  "hemorragias"),
        "what_it_keeps": "una sola fuente de verdad, la que ya escribe la deuda D, el lactato y la carga ácida",
    },
    "K2_GRADIENT_OWNS_IT": {
        "says": "la rampa (L3b) posee la coordenada y la reserva pasa a ser función del gradiente (R2 DIFFUSION_FLOOR)",
        "costs": ("la reserva deja de ser una propiedad del paciente y pasa a depender de su saturación del minuto; "
                  "R2 y la rampa leen la MISMA constante (la PO2 capilar crítica), así que componerlas es el "
                  "gradiente dos veces"),
        "what_it_keeps": "la no linealidad de la curva de disociación como señal propia",
    },
    "K3_DISJOINT": {
        "says": "ninguna la posee: cada capa se queda sólo con su coordenada propia y la rampa lee la extracción normal",
        "costs": ("la rampa pierde exactamente lo que la distinguía de la variante arterial -- deja de leer el flujo, "
                  "la hemoglobina y la demanda -- y cae a 0,000000 en ACS y en las dos hemorragias"),
        "what_it_keeps": "dos lecturas que no pueden contar lo mismo, por construcción",
    },
})

#: La cuarta, que no es una opción: es la doble cuenta.
REJECTED_OPTION = "K0_BOTH_AS_INDEPENDENT_LOADS"

#: La decisión, nombrada y NO tomada. Es juicio clínico: las tres opciones son tres afirmaciones fisiológicas
#: distintas sobre el mismo paciente, no tres implementaciones del mismo modelo.
OWNER_DECISION = MappingProxyType({
    "id": "MECH-D1",
    "question": "¿Qué capa posee la coordenada compartida demanda / entrega: la reserva de extracción (L4) o la "
                "rampa difusiva (L3b)?",
    "options": tuple(OWNER_OPTIONS),
    "rejected": REJECTED_OPTION,
    "why_it_is_not_taken_here": ("las tres opciones no difieren en implementación sino en qué se afirma del paciente: "
                                 "si la compensación por extracción protege o no la presión parcial tisular. Es un "
                                 "juicio clínico y exige decisión docente"),
    "chosen": CHOSEN_SHARED_COORDINATE_OWNER,
})

#: Los lectores candidatos de la coordenada reversible, y si cada uno lleva la coordenada compartida. No se declara:
#: se MIDE por sensibilidad a la demanda (abajo).
DELIVERY_READER = "L1_DELIVERY_REVERSIBLE_READER"
DIFFUSIVE_READER = "L3b_DIFFUSIVE_RAMP"
SUBSTRATE_READER = "A5_CEREBRAL_GLUCOSE_SUBSTRATE"
L4_DEBT_CHAIN = "L4_EXTRACTION_RESERVE_THROUGH_THE_DEBT"

DEMAND_PROBE_FACTOR = 1.5


def _demand_perturbed(state, factor: float = DEMAND_PROBE_FACTOR):
    """Una copia del estado con SÓLO el numerador de la coordenada compartida multiplicado.

    Perturbar la demanda y no la entrega es lo que separa un lector de la coordenada compartida (``demanda/entrega``)
    de un lector de la entrega sola: la consciencia de la Enmienda 2 lee ``relative_delivery`` y no se mueve con la
    demanda; la reserva de extracción y la rampa difusiva sí.
    """
    aux = dataclasses.replace(state.aux, oxygen_demand=float(state.aux.oxygen_demand) * float(factor))
    return dataclasses.replace(state, aux=aux)


@functools.lru_cache(maxsize=None)
def demand_sensitivity(family: str, case_id: str, minutes: int = HORIZON_MIN) -> dict | None:
    """Qué lector candidato se mueve cuando se mueve SÓLO la demanda, medido sobre los estados de la corrida publicada.

    Es la prueba de si un lector lleva la coordenada compartida. No lee una declaración: mueve el numerador y mira.
    """
    from clinical_core import integration, derived as dv, cerebral_substrate as cschem
    import test_core_cerebral_oxygen as cerebral

    runner = _open(family, case_id)
    if runner is None:
        return None
    trajectory = integration.run(runner.anchors, runner.contributors(), minutes, runner.profile)
    anchors, profile = runner.anchors, runner.profile
    reserve = float(getattr(profile, "oxygen_extraction_reserve", 1.0))

    def l4_deficit(state) -> float:
        index = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
        return float(dv.effective_oxygen_deficit(float(state.aux.oxygen_demand), index, reserve))

    def l3b(state) -> float:
        return float(cerebral.diffusive_shortfall_end_capillary(state, anchors, profile)["diffusive_shortfall"])

    def delivery_reader(state) -> float:
        index = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
        return round(index / max(float(getattr(anchors, "arrival_delivery_ratio", 1.0) or 1.0), 1e-9), 9)

    def substrate(state) -> float:
        return float(cschem.substrate_burden(float(state.glucose), ((70.0, 0.0), (40.0, 1.0)), 1.0))

    readers = {L4_DEBT_CHAIN: l4_deficit, DIFFUSIVE_READER: l3b, DELIVERY_READER: delivery_reader,
               SUBSTRATE_READER: substrate}
    moved = {}
    for name, reader in readers.items():
        changed = 0
        for state in trajectory.states:
            try:
                before, after = reader(state), reader(_demand_perturbed(state))
            except Exception:
                continue
            if not math.isclose(before, after, rel_tol=0.0, abs_tol=1e-12):
                changed += 1
        moved[name] = changed
    # Por qué un lector NO se mueve: las dos razones son distintas y se miden, no se suponen. O el déficit de L4 está
    # pegado a 0 (el paciente compensa: ``max(0, ...)`` no sube al perturbar la demanda), o la rampa está pegada a su
    # techo de 1,0 (saturada: ya descuenta todo lo que puede).
    deficits = [l4_deficit(state) for state in trajectory.states]
    try:
        ramps = [l3b(state) for state in trajectory.states]
    except Exception:
        ramps = []
    return {"family": family, "case_id": case_id, "minutes_measured": len(trajectory.states),
            "minutes_the_reader_moves_with_the_demand": moved,
            "l4_deficit_is_zero_in_every_minute": bool(deficits) and all(value == 0.0 for value in deficits),
            "l3b_is_at_its_ceiling_in_every_minute": bool(ramps) and all(value >= 1.0 for value in ramps),
            "l3b_is_zero_in_every_minute": bool(ramps) and all(value == 0.0 for value in ramps),
            "carries_the_shared_coordinate": tuple(sorted(name for name, count in moved.items() if count > 0))}


NO_EXECUTABLE_DOUBLE_COUNTING = "THE_SHARED_COORDINATE_REACHES_THE_OBSERVABLE_THROUGH_ONE_PATH"
EXECUTABLE_DOUBLE_COUNTING = "THE_SHARED_COORDINATE_REACHES_THE_OBSERVABLE_THROUGH_MORE_THAN_ONE_PATH"
#: El límite. Uno, no cero: la cadena de la deuda ya lleva la coordenada hasta la pantalla hoy, y eso es correcto --
#: es la única fuente de verdad. Dos es la doble cuenta.
MAX_PATHS_TO_THE_OBSERVABLE = 1


def executable_paths_to_the_observable(profile: Any, *, reversible_readers: Sequence[str] = (),
                                       carriers: Sequence[str] = ()) -> dict:
    """Cuántos caminos INDEPENDIENTES llevan la coordenada compartida hasta algo que el residente puede ver.

    Dos clases de camino, y la compuerta las suma:

    * la **cadena de la deuda** (L4 -> D -> lactato / carga ácida / FR / FC): cuenta 1 siempre que el perfil declare
      la producción de deuda, que es todo perfil comprometido. Es la fuente de verdad de hoy;
    * cada **lector de la coordenada reversible** que el perfil o el llamador declare Y que ``carriers`` -- el
      conjunto **medido** por ``demand_sensitivity`` -- diga que lleva la coordenada compartida.

    La compuerta **discrimina**, que es lo que la hace útil, y lo hace con una medición y no con una lista: un
    segundo lector genuinamente independiente -- el sustrato de glucosa de la Enmienda 5 -- no suma, porque mover
    sólo la demanda no lo mueve; la rampa difusiva sí suma, porque la mueve en todos los minutos medidos.
    """
    debt_chain = bool(getattr(profile, "debt_per_delivery_deficit", 0.0))
    reversible_declared = getattr(profile, "systemic_encephalopathy_burden", None) is not None or bool(
        getattr(profile, "cerebral_glucose_mapping", None))
    carrying = tuple(name for name in reversible_readers if name in tuple(carriers))
    paths = (1 if debt_chain else 0) + len(carrying)
    return {
        "debt_chain_declared": debt_chain,
        "reversible_reader_declared_by_the_profile": reversible_declared,
        "reversible_readers_offered": tuple(reversible_readers),
        "measured_carriers_of_the_shared_coordinate": tuple(carriers),
        "reversible_readers_that_carry_the_shared_coordinate": carrying,
        "paths": paths,
        "limit": MAX_PATHS_TO_THE_OBSERVABLE,
        "verdict": NO_EXECUTABLE_DOUBLE_COUNTING if paths <= MAX_PATHS_TO_THE_OBSERVABLE
        else EXECUTABLE_DOUBLE_COUNTING,
    }


def declared_reversible_readers(profile: Any) -> tuple:
    """Los lectores de la coordenada reversible que ESTE perfil declara. Hoy, en los seis, ninguno.

    ``systemic_encephalopathy_burden`` es ``None`` en los seis perfiles comprometidos (la Enmienda 2 está apagada por
    omisión) y los tres campos del sustrato de la Enmienda 5 también. Por eso el conteo de hoy vale 1 y no 2: el
    único camino es la cadena de la deuda.
    """
    readers = []
    if getattr(profile, "systemic_encephalopathy_burden", None) is not None:
        readers.append(DELIVERY_READER)
    if getattr(profile, "cerebral_glucose_mapping", None) and getattr(profile, "cerebral_glucose_gain", None):
        readers.append(SUBSTRATE_READER)
    return tuple(readers)


@functools.lru_cache(maxsize=None)
def no_executable_double_counting(minutes: int = HORIZON_MIN) -> dict:
    """La compuerta, corrida sobre los seis perfiles comprometidos tal como están publicados.

    Falla cerrado y **falla el día que haya doble conteo**: si un perfil (o una capa de desarrollo) declara un segundo
    lector de la coordenada reversible que la medición de sensibilidad a la demanda señale como portador de
    ``demanda / entrega``, la suma pasa a 2 y el veredicto cambia.
    """
    rows = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        profile = adapter.profile(rsf.COMMITTED)
        sensitivity = demand_sensitivity(family, adapter.cases[0], minutes)
        carriers = () if sensitivity is None else sensitivity["carries_the_shared_coordinate"]
        rows[family] = executable_paths_to_the_observable(
            profile, reversible_readers=declared_reversible_readers(profile), carriers=carriers)
        rows[family]["minutes_each_reader_moves_with_the_demand"] = (
            {} if sensitivity is None else sensitivity["minutes_the_reader_moves_with_the_demand"])
    both_live = tuple(sorted(family for family, row in rows.items()
                             if {DIFFUSIVE_READER, L4_DEBT_CHAIN}.issubset(
                                 set(row["measured_carriers_of_the_shared_coordinate"]))))
    return {"per_family": rows,
            "verdict": (NO_EXECUTABLE_DOUBLE_COUNTING
                        if all(row["paths"] <= MAX_PATHS_TO_THE_OBSERVABLE for row in rows.values())
                        else EXECUTABLE_DOUBLE_COUNTING),
            "families_where_both_layers_carry_it_at_once": both_live,
            "shared_coordinate": dict(SHARED_COORDINATE),
            "owner_decision": dict(OWNER_DECISION)}


def superadditivity(delivery: float, second: float, rule: str) -> dict:
    """Si componer dos cargas en la MISMA coordenada reversible suma la misma compensación dos veces, en magnitud.

    Es la mitad cuantitativa de la doble cuenta y no la cualitativa: con ``MAXIMUM`` el resultado no pasa del mayor de
    los dos, así que la magnitud **no** se duplica, pero quién fija la coordenada lo sigue decidiendo una cantidad
    contada dos veces. Las dos lecturas van juntas porque separarlas es lo que haría pasar la regla por una garantía.
    """
    from clinical_core import cerebral_substrate as cs

    combined = float(cs.combine_reversible(float(delivery), float(second), rule))
    largest = max(float(delivery), float(second))
    return {"rule": rule, "delivery": float(delivery), "second": float(second), "combined": combined,
            "largest_alone": largest,
            "adds_magnitude": combined > largest + 1e-12,
            "the_event_is_still_decided_by_both": combined != float(delivery)}


#: El nombre de la función del núcleo que ES la coordenada compartida, y el del campo que la expone.
SHARED_COORDINATE_FUNCTION = "effective_oxygen_deficit"
SHARED_COORDINATE_FIELD = "required_extraction"


def single_source_of_truth() -> dict:
    """¿La coordenada compartida se calcula en UN solo sitio del núcleo? Censado por AST, no por subcadenas.

    Es la otra mitad de «una única fuente fisiológica de verdad»: la compuerta de §6.4 mide los **caminos de salida**
    (cuántas veces llega al residente); esto mide la **entrada** (cuántas veces se calcula). Que haya una sola
    definición y muchos llamadores es exactamente lo que debe ocurrir: los llamadores no son fuentes.

    ``computed_by_the_diffusive_candidate`` queda nombrado aparte, porque la rampa difusiva **sí** reconstruye la
    razón en sus propias unidades: eso es la identidad que la investigación previa midió, y es la razón por la que la
    decisión de dueño existe.
    """
    import ast
    import pathlib

    root = pathlib.Path(__file__).resolve().parent / "clinical_core"
    definitions, callers = [], []
    for path in sorted(root.rglob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:   # pragma: no cover - el núcleo compila; queda por si un archivo nuevo no lo hiciera
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == SHARED_COORDINATE_FUNCTION:
                definitions.append(f"{path.relative_to(root.parent)}:{node.lineno}")
            if isinstance(node, ast.Call):
                name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
                if name == SHARED_COORDINATE_FUNCTION:
                    callers.append(str(path.relative_to(root.parent)))
    return {
        "function": SHARED_COORDINATE_FUNCTION,
        "definitions": tuple(definitions),
        "definition_count": len(definitions),
        "modules_that_call_it": tuple(sorted(set(callers))),
        "computed_by_the_diffusive_candidate": ("la rampa difusiva de extremo capilar reconstruye la razón en puntos "
                                                "de saturación (la identidad de SHARED_COORDINATE), que es por qué "
                                                "MECH-D1 existe"),
        "says": ("una sola definición y muchos llamadores es lo correcto: un llamador no es una fuente. Dos "
                 "definiciones serían dos fuentes de verdad y esta lectura lo vería"),
    }


# -- 6b · Las decisiones que la matriz abre, NOMBRADAS y no tomadas ----------------------------------------------

#: Cada una con sus opciones y lo que cuesta cada opción, medido. Ninguna se decide aquí: las cuatro exigen juicio
#: clínico o un cambio de alcance, y este arnés mide.
OPEN_DECISIONS = MappingProxyType({
    "MECH-D1": dict(OWNER_DECISION),
    "MECH-D2": {
        "question": "El módulo de enfermedad del asma no cambia NADA observable en el núcleo común, en sus dos casos "
                    "certificados. ¿Su mecánica transmite, o la eficiencia mecánica es allí una observación "
                    "declarada?",
        "options": ("A declarar el enlace hipoventilación -> oxigenación (son DOS campos, no uno: el cociente "
                    "respiratorio, que es la compuerta maestra, y la fracción de transmisión, que la escala; los dos "
                    "están en None en los seis perfiles)",
                    "B declarar que en el asma la eficiencia mecánica es una observación y no una vía",
                    "C exponer la PaCO2 en la capa derivada, que hoy no tiene campo para ella"),
        "measured_cost": ("A son dos magnitudes clínicas y ninguna evidencia del repositorio las identifica; además "
                          "enciende la misma cadena en el opioide, que ya la recorre entera. B no cuesta nada "
                          "ejecutable y deja una familia migrada sin ninguna consecuencia. C cambia el contrato de "
                          "lectura del núcleo y mueve su digesto"),
        "chosen": None,
    },
    "MECH-D3": {
        "question": "Seis de los diecisiete acoplamientos comunes que el núcleo declara no disparan en ninguna de las "
                    "diez corridas certificadas. ¿Se conservan declarados sin ejercicio, o se retiran de la "
                    "superficie declarada?",
        "options": ("A conservarlos y declararlo", "B retirarlos de la superficie declarada del núcleo"),
        "measured_cost": ("A no cuesta nada ejecutable y deja seis mecanismos comunes que ninguna familia prueba. B "
                          "edita `clinical_core/` y mueve su digesto, lo que obliga a re-certificar el linaje y a "
                          "re-sincronizar las concesiones vivas"),
        "chosen": None,
    },
    "MECH-D4": {
        "question": "Dos familias ejercen una vía común que NINGUNA de las órdenes que sus adaptadores mapean puede "
                    "mover. ¿Es un mecanismo de sólo observación, o un hueco de entrega que certificar?",
        "options": ("A declarar que esas vías son de observación y no de manejo",
                    "B certificar el mapeo de entrega de broncodilatador / esteroide (asma) y de diurético / nitrato "
                    "/ VNI (edema)"),
        "measured_cost": ("A no cuesta nada ejecutable y deja al residente observando un mecanismo sobre el que no "
                          "puede actuar. B es trabajo de ingeniería sobre fisiología común que en parte ya existe "
                          "(el edema tiene su `DecongestiveTreatment` certificado y una región de desarrollo con tres "
                          "testigos, ninguno elegido), pero amplía lo que la sombra de esas familias ejerce y, en el "
                          "asma, no hay escritor de la obstrucción al que la orden pueda llegar"),
        "chosen": None,
    },
})


# -- 7 · Lo medido, para que una prueba lo recalcule -------------------------------------------------------------

MEASURED = {
    "module_version": MODULE_VERSION,
    "minutes": HORIZON_MIN,
    "families": 6,
    "cases": 10,
    #: Columna 1 contra columna 2. Lo que nadie había contado: el denominador.
    "declared_couplings": 17,
    "declared_reversible_coordinates": 2,
    "couplings_that_fire_in_at_least_one_family": 11,
    "couplings_that_never_fire_in_any_family": ("collapse", "oxygen_demand", "preload_congestion",
                                                "respiratory_distress", "systemic_stress", "vasodilatory_burden"),
    #: Columna 3. Se recalcula en la prueba; aquí va la forma, no una tabla a mano.
    "contribution_classes": CONTRIBUTION_CLASSES,
    #: La compuerta de la coordenada compartida.
    "paths_to_the_observable_today": 1,
    "double_counting_verdict": NO_EXECUTABLE_DOUBLE_COUNTING,
    "chosen_owner": None,
}

#: **Versión sucesora (`TD-803`, mandato docente del 2026-12-30).** `MEASURED` de arriba **no se toca**: son los valores
#: originales, medidos cuando el adaptador de ACS devolvía una referencia fija de la Fase 2 en vez del caso. La
#: reparación de `TD-597` (`1e74fed4`) declaró los seis pacientes de ACS del banco y les dio su propio arribo; el núcleo
#: no cambió. De las cifras de `MEASURED` **sólo se mueve el censo**, y las otras nueve se vuelven a medir igual.
#:
#: Lo que esto NO es: ni una certificación, ni una magnitud aprobada, ni una autoridad ampliada, ni una validación
#: clínica. El motivo exacto de cada diferencia, con su clase, está en
#: `docs/revision/PHASE12_MECHANISM_MATRIX_SUCCESSOR.json`.
MEASURED_SUCCESSOR_1 = {
    **MEASURED,
    "cases": 15,
    "supersedes": "MEASURED",
    "superseded_figures": ("cases",),
}


def measure(minutes: int = HORIZON_MIN) -> dict:
    """Todo lo medido, en una sola lectura reproducible."""
    return {
        "module_version": MODULE_VERSION,
        "minutes": minutes,
        "declared": declared_mechanisms(),
        "availability_versus_activation": availability_versus_activation(minutes),
        "activation": {name: {"exercised_by": row["exercised_by"], "arrival_only_in": row["arrival_only_in"]}
                       for name, row in activation(minutes).items()},
        "contribution": {name: {"demonstrated_in": row["demonstrated_in"],
                                "activated_without_demonstration_in": row["activated_without_demonstration_in"]}
                         for name, row in contribution(minutes).items()},
        "activation_versus_contribution": activation_versus_contribution(minutes),
        "intervention_reach": intervention_reach(minutes),
        "intervention_versus_exercise": intervention_versus_exercise(minutes),
        "double_counting": no_executable_double_counting(minutes),
    }


def report(minutes: int = HORIZON_MIN) -> str:
    """La matriz, en texto, para una lectura humana. No decide nada."""
    rows = matrix(minutes)
    families = tuple(sorted(rsf.ADAPTERS))
    avail = availability_versus_activation(minutes)
    lines = [f"Matriz de mecanismos comunes · {MODULE_VERSION} · horizonte {minutes} min",
             f"declarados {len(avail['declared_couplings'])} acoplamientos + "
             f"{len(avail['declared_reversible_coordinates'])} coordenadas reversibles · "
             f"disparan {len(avail['fire_in_at_least_one_family'])} · "
             f"nunca disparan {len(avail['never_fire_in_any_family'])}", ""]
    lines.append("POR VÍA: activada (A=por la familia, ll=sólo por la llegada) / contribución demostrada")
    for name, row in rows.items():
        lines.append(f"  {name}")
        lines.append(f"      ejercen={list(row['exercised_by'])} demuestran={list(row['demonstrated_in'])}")
        for family in families:
            cell = row["per_family"][family]
            if cell["activated"] == UNTOUCHED and cell["contribution"] == NOT_ACTIVATED:
                continue
            lines.append(f"      {family:20} {cell['activated']:30} {cell['contribution']:46} "
                         f"órdenes={list(cell['orders_that_move_it'])}")
    lines += ["", "CRUCE ACTIVACIÓN / CONTRIBUCIÓN"]
    for key, value in activation_versus_contribution(minutes).items():
        lines.append(f"  {key}: {value}")
    lines += ["", "CRUCE INTERVENCIÓN / EJERCICIO"]
    cross = intervention_versus_exercise(minutes)
    for key in ("exercised_with_no_order_that_moves_it",
                "orders_that_move_the_observable_through_no_common_pathway"):
        lines.append(f"  {key}: {cross[key]}")
    lines += ["", "COORDENADA COMPARTIDA"]
    gate = no_executable_double_counting(minutes)
    lines.append(f"  veredicto: {gate['verdict']}")
    for family, row in gate["per_family"].items():
        lines.append(f"      {family:20} caminos={row['paths']} límite={row['limit']}")
    lines += ["", "DECISIONES QUE LA MATRIZ ABRE (ninguna tomada aquí)"]
    for key, item in sorted(OPEN_DECISIONS.items()):
        lines.append(f"  {key}: {item['question']}")
    return "\n".join(lines)


if __name__ == "__main__":  # pragma: no cover - lectura manual
    print(report())
