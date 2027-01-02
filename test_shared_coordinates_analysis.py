"""La compuerta general de fuente única: para CADA mecanismo común, cuántos caminos independientes llegan a lo
observable, con sus controles; la participación causal de cada vía por intervención Y contraprueba; y las cuatro
decisiones de coordenada preparadas para que una persona docente pueda decidirlas.

QUÉ GENERALIZA, Y POR QUÉ HACÍA FALTA. La compuerta publicada en ``test_mechanism_matrix_analysis`` mide una sola
coordenada --la razón ``demanda / entrega`` que comparten la reserva de extracción (L4) y la rampa difusiva (L3b)--
y cuenta sus caminos a mano, porque conoce de antemano los dos pretendientes. El encargo pide lo otro: que **cada**
mecanismo común tenga una fuente de verdad única **comprobada**. Eso exige una compuerta que no sepa de antemano
quién escribe qué, y por eso aquí no hay ninguna lista de vías: hay dos mediciones encadenadas.

LA PRIMERA MEDICIÓN: QUIÉN LEE QUÉ, DENTRO DEL MINUTO (``readership``). Se toma un estado real de una corrida
certificada, se mueve **una sola** cantidad del estado y se vuelve a integrar **ese mismo minuto** con
``integration.step``. Toda escritura de acoplamiento cuyo importe cambie es un **lector directo** de esa cantidad,
con su procedencia. Dentro del minuto, y no a lo largo del horizonte, es lo que separa dos caminos **paralelos** de
una misma cadena en serie: el lactato se produce del débito D del minuto anterior y por eso no aparece al mover D en
el mismo minuto, mientras que la carga ácida y el débito sí aparecen juntos al mover la entrega, porque los dos leen
el déficit del mismo minuto.

LA SEGUNDA MEDICIÓN: QUÉ COORDENADA ALCANZA LO OBSERVABLE (``observable_reach``). Dos lecturas distintas y las dos se
declaran, porque una sola mentiría:

* **dentro del minuto** -- se mueve la coordenada y se vuelve a derivar: es la lectura directa de la capa derivada;
* **a lo largo del horizonte** -- se mueve la coordenada en un minuto y se integra el resto del horizonte desde ahí.
  Es la que hace falta: ``D`` no mueve **ningún** campo observable dentro de su minuto y sin embargo llega al
  residente por el lactato del minuto siguiente. Contar sólo lo inmediato declararía inerte media fisiología.

LA COMPUERTA (``single_source_gate``). Para cada par (cantidad Q, coordenada C) cuenta las **fuentes distintas** que
escriben C y responden a mover sólo Q. El límite es **uno**: una cantidad que llega dos veces a la misma coordenada
está contada dos veces. Dos tramos, y el segundo es el que el encargo nombra: el duplicado que además **alcanza lo
observable**.

Y LOS TRES CONTROLES, porque una compuerta que sólo se prueba en verde no es una compuerta:

* **control negativo** -- un escritor de prueba, definido aquí y nunca en el núcleo, que escribe una coordenada que
  el núcleo ya escribe **a partir de la misma cantidad**. La compuerta tiene que contar 2 y **fallar**;
* **control de discriminación sintético** -- el mismo escritor de prueba, pero a partir de una cantidad **distinta**
  que ningún escritor del núcleo de esa coordenada lee. La coordenada pasa a tener dos escritores y la compuerta
  tiene que seguir contando 1 por cantidad y **pasar**: una segunda fuente genuinamente independiente se admite;
* **control de discriminación sobre datos publicados** -- tres coordenadas **ya** tienen dos escritores en las
  corridas certificadas (``L`` en ACS y en el edema, ``V`` en la hemorragia digestiva). La compuerta no puede
  condenarlas, y tiene que decir **medido** por qué: cada escritor responde a una cantidad distinta, o --el caso de
  ``V``-- que esta sonda **no puede separarlos** y la limitación queda declarada.

LA PARTICIPACIÓN CAUSAL (``causal_participation``). El encargo distingue activación de contribución y pide, para cada
vía que dispara, **dos mediciones emparejadas**: la intervención que la mueve y la **contraprueba**. La intervención
se **reutiliza** de la columna 4 ya publicada y la ablación de la columna 3; lo nuevo es el cruce 2x2, que es la
contraprueba propiamente dicha: con la vía ablacionada, ¿**desaparece** el efecto observable de la orden? Una orden
cuyo efecto sobrevive a la ablación no actúa (sólo) por esa vía, y eso es un resultado.

LO QUE ESTE MÓDULO NO HACE. No edita ``clinical_core/``, no toca el lector, no escribe ningún archivo, no persiste,
no llama a ninguna IA, ninguna pantalla lo importa, no elige dueño de coordenada, magnitud ni testigo, y no amplía
ninguna autoridad (``COMMON_CORE_RUNTIME_AUTHORITY`` sigue en ``False``). Las copias de perfil y de estado son
**copias locales de prueba** por ``dataclasses.replace``: controles, nunca candidatos. Los escritores de prueba se
definen en este archivo, que empieza por ``test_`` a propósito, y el propio núcleo los clasifica como no clínicos por
el módulo que los define (``_is_a_probe``), no por la clase que declaran.

CADA CIFRA DE ``MEASURED`` SE RECALCULA EN ``test_shared_coordinates.py``.
"""
from __future__ import annotations

import dataclasses
import functools
import pathlib
from types import MappingProxyType
from typing import Mapping, Sequence

import runtime_shadow as rs
import runtime_shadow_families as rsf
import test_mechanism_matrix_analysis as mm

MODULE_VERSION = "P3-COORD-GATE-1"

#: Nada elegido, nada calibrado, nada aprobado. Una prueba lo fija.
CHOSEN_SHARED_COORDINATE_OWNER = None
CHOSEN_COORDINATE_OWNER = None
APPROVED_MAGNITUDE = None
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
FACULTY_REVIEWED = False

#: El mismo horizonte y la misma lista de observables que la matriz: no se eligen por su resultado, se reutilizan.
HORIZON_MIN = mm.HORIZON_MIN
OBSERVABLE = mm.OBSERVABLE


class NotPartOfThisGate(Exception):
    """Una cantidad, una coordenada o una familia que esta compuerta no representa. Falla cerrado."""


# -- 1 · LAS CANTIDADES PERTURBABLES: por introspección, no por una lista escrita a mano -------------------------

#: Los canales de ``CoreState`` que son un número. ``R`` (el ritmo) es un estado compuesto y ``minute`` no es
#: fisiología: ninguno de los dos es una cantidad que se pueda mover en una unidad.
# Assisted support is a compound setting receipt, not a scalar channel.
# Its independent rate/gradient and withdrawal controls are exercised by
# test_gi_assisted_ventilation_candidate.py.
NON_NUMERIC_STATE_FIELDS = ("minute", "R", "terminal_since", "internal", "aux", "blood", "assisted_support")

#: Los dos canales que el núcleo **no** deja mover solos: su identidad de sangre (P2I-2T) los liga al libro de la
#: sangre, y un estado que no la cumple no existe. El propio núcleo publica el canal de sonda para moverlos
#: (``outside_v`` / ``outside_hb``: «V movida por sondas y cotas declaradas, fuera del estado de sangre»), así que la
#: perturbación de V y de Hb se hace por ahí y la identidad se conserva. Que haga falta es **parte del hallazgo**:
#: V y Hb no son cantidades independientes, son una coordenada con su libro.
BLOOD_IDENTITY_FIELDS = MappingProxyType({"V": "outside_v", "hb": "outside_hb"})

#: La escalera de perturbaciones, declarada y en orden; vale la primera que el núcleo acepta y que cambia el estado.
#: Multiplicativa sobre un valor no nulo, aditiva sobre un cero (donde multiplicar no perturba nada), y en los dos
#: sentidos porque muchas coordenadas comunes están acotadas en [0, 1] y subirlas un 50 % las saca del dominio.
#: Una cantidad que el núcleo rechaza en **todos** sus valores queda registrada como rechazada, nunca como «no se
#: mueve»: es la misma disciplina que ``NO_ABLATION_THE_CORE_ACCEPTS`` de la matriz.
RELATIVE_PROBES = (1.5, 1.0 / 1.5)
ABSOLUTE_PROBES = (1.0, 0.5, 0.1, -0.1)
NO_PERTURBATION = "NO_PERTURBATION_THE_CORE_ACCEPTS"
NOT_DECLARED = "NOT_DECLARED_BY_THIS_PROFILE"


@functools.lru_cache(maxsize=None)
def probeable_quantities() -> dict:
    """Las cantidades comunes que se pueden mover una por una, leídas del propio paquete."""
    from clinical_core import state as cs

    channels = tuple(field.name for field in dataclasses.fields(cs.CoreState)
                     if field.name not in NON_NUMERIC_STATE_FIELDS)
    auxiliary = tuple(field.name for field in dataclasses.fields(cs.AuxiliaryState))
    return {"channels": channels, "auxiliary": auxiliary, "all": channels + auxiliary,
            "joined_to_the_blood_ledger": tuple(BLOOD_IDENTITY_FIELDS)}


def _perturbations(state, quantity: str) -> tuple:
    """Los valores candidatos para mover ``quantity``, en el orden de la escalera declarada."""
    quantities = probeable_quantities()
    if quantity in quantities["channels"]:
        value = getattr(state, quantity)
    elif quantity in quantities["auxiliary"]:
        value = getattr(state.aux, quantity)
    else:
        raise NotPartOfThisGate(f"{quantity!r} no es una cantidad común del estado")
    if value is None:
        return ()
    value = float(value)
    if value != 0.0:
        return tuple(value * factor for factor in RELATIVE_PROBES)
    return tuple(value + step for step in ABSOLUTE_PROBES)


def _with(state, quantity: str, value: float):
    """Una copia local del estado con SÓLO esa cantidad movida; V y Hb, por el canal de sonda del propio núcleo."""
    quantities = probeable_quantities()
    if quantity in quantities["auxiliary"]:
        return dataclasses.replace(state, aux=dataclasses.replace(state.aux, **{quantity: value}))
    ledger = BLOOD_IDENTITY_FIELDS.get(quantity)
    if ledger is None:
        return dataclasses.replace(state, **{quantity: value})
    outside = float(getattr(state.blood, ledger)) + (value - float(getattr(state, quantity)))
    return dataclasses.replace(state, **{quantity: value,
                                         "blood": dataclasses.replace(state.blood, **{ledger: outside})})


def _writes(record) -> dict:
    """``(coordenada, fuente) -> importe`` de un solo minuto, de la propia procedencia del núcleo."""
    out = {}
    for delta in record.deltas:
        out[(delta.channel.value, delta.source.id)] = round(float(delta.amount), 12)
    for change in record.auxiliary:
        out[(f"aux.{change.quantity}", change.source.id)] = round(float(change.after) - float(change.before), 12)
    return out


# -- 2 · LOS ESCRITORES DE PRUEBA: los dos controles de la compuerta, definidos aquí y nunca en el núcleo ---------

#: El canal sobre el que corren los dos controles. ``D`` es el débito de oxígeno: lo escribe **un solo** acoplamiento
#: del núcleo (``oxygen_debt``), de modo que cualquier segundo escritor que aparezca es el del control y no un
#: artefacto. No se usa ``T`` porque su dueño único es una invariante del núcleo (P2X-1A) y no se toca.
CONTROL_CHANNEL = "D"
#: La cantidad que el escritor del núcleo de ``D`` **sí** lee (medido, no supuesto: ver ``readership``).
#: El control negativo lee ésta; el de discriminación lee ``CONTROL_INDEPENDENT_QUANTITY``, que ningún escritor del
#: núcleo de ``D`` lee.
CONTROL_SHARED_QUANTITY = "P"
CONTROL_INDEPENDENT_QUANTITY = "glucose"
CONTROL_GAIN = 0.001


@functools.lru_cache(maxsize=None)
def _control_writer_class():
    """La clase del escritor de control, construida una sola vez y **dentro de una función**.

    Se define aquí y no en el núcleo a propósito: ``integration._is_a_probe`` clasifica un escritor como no clínico
    por el **módulo que lo define**, que es la regla publicada en P2J-1, y el módulo de esta clase es este archivo de
    pruebas. No se registra para repetición, ninguna familia la declara y nada del runtime la construye: es un
    control, nunca un candidato.
    """
    from clinical_core.integration import Contribution, Contributor
    from clinical_core.provenance import Channel, ChannelDelta, SourceKind

    @dataclasses.dataclass(frozen=True)
    class SecondWriterOfACoordinate(Contributor):
        """Un segundo escritor de una coordenada que el núcleo ya escribe, con la cantidad que lee declarada."""

        id: str
        reads: str
        kind = SourceKind.SCRIPTED_EVENT
        type_name = "test-second-writer-of-a-coordinate"

        def contribute(self, state, minute, signals, anchors, profile):
            amount = CONTROL_GAIN * float(getattr(state, self.reads))
            return Contribution(deltas=(ChannelDelta(Channel[CONTROL_CHANNEL], amount, self.source, minute,
                                                     "control: a second writer of a coordinate the core writes"),))

    return SecondWriterOfACoordinate


def control_writer(identifier: str, reads: str):
    """Un escritor de control que escribe ``CONTROL_CHANNEL`` a partir de la cantidad ``reads``."""
    if reads not in probeable_quantities()["channels"]:
        raise NotPartOfThisGate(f"{reads!r} no es un canal del estado común")
    return _control_writer_class()(id=identifier, reads=reads)


# -- 3 · QUIÉN LEE QUÉ, DENTRO DEL MINUTO ------------------------------------------------------------------------

@functools.lru_cache(maxsize=None)
def readership(family: str, case_id: str, minutes: int = HORIZON_MIN, extra: tuple = ()) -> dict | None:
    """``cantidad -> coordenada -> las fuentes que la escriben y responden a mover SÓLO esa cantidad``.

    ``extra`` son escritores de control añadidos a la corrida; vacío en la medición publicada. Cada minuto se vuelve
    a integrar con ``step`` desde el estado movido, de modo que lo que se ve es la lectura **directa** de esa
    cantidad dentro del minuto, no la consecuencia encadenada del minuto siguiente.
    """
    from clinical_core import integration

    runner = mm._open(family, case_id)
    if runner is None:
        return None
    contributors = tuple(runner.contributors()) + tuple(extra)
    trajectory = integration.run(runner.anchors, contributors, minutes, runner.profile)
    names = probeable_quantities()["all"]
    routes: dict = {}
    status: dict = {name: set() for name in names}
    for state in trajectory.states[:-1]:
        try:
            _, baseline = integration.step(state, contributors, runner.anchors, runner.profile)
        except Exception as error:       # un minuto que el núcleo no integra es un dato, no un fallo del arnés
            status.setdefault("_base", set()).add(type(error).__name__)
            continue
        before = _writes(baseline)
        for name in names:
            moved = None
            for value in _perturbations(state, name):
                try:
                    probe = _with(state, name, value)
                except Exception:
                    continue
                if probe == state:
                    continue
                try:
                    _, record = integration.step(probe, contributors, runner.anchors, runner.profile)
                except Exception:
                    continue
                moved = _writes(record)
                break
            if moved is None:
                status[name].add(NO_PERTURBATION if _perturbations(state, name) else NOT_DECLARED)
                continue
            status[name].add("PROBED")
            for key in set(moved) | set(before):
                if moved.get(key) != before.get(key):
                    routes.setdefault(name, {}).setdefault(key[0], set()).add(key[1])
    return {
        "family": family, "case_id": case_id, "minutes_probed": len(trajectory.states) - 1,
        "routes": {quantity: {coordinate: tuple(sorted(sources)) for coordinate, sources in sorted(targets.items())}
                   for quantity, targets in sorted(routes.items())},
        "never_probed": tuple(sorted(name for name, marks in status.items() if "PROBED" not in marks)),
        "status": {name: tuple(sorted(marks)) for name, marks in sorted(status.items())},
    }


# -- 4 · QUÉ COORDENADA ALCANZA LO OBSERVABLE, en las dos lecturas que hacen falta --------------------------------

WITHIN_THE_MINUTE = "REACHES_THE_OBSERVABLE_WITHIN_THE_MINUTE"
ACROSS_THE_HORIZON = "REACHES_THE_OBSERVABLE_ACROSS_THE_HORIZON"
REACHES_NOTHING = "REACHES_NO_OBSERVABLE_FIELD"
#: Ninguna perturbación de la escalera sobrevive a la lectura del núcleo: queda **rechazada**, nunca como «no
#: alcanza nada». Es la misma disciplina que ``NO_ABLATION_THE_CORE_ACCEPTS`` de la matriz.
REFUSED_REACH = "NO_PERTURBATION_THE_CORE_ACCEPTS_FOR_THIS_COORDINATE"

#: El minuto desde el que se mide el alcance a lo largo del horizonte. Se declara, y una prueba comprueba que el
#: veredicto de alcance no cambia midiéndolo desde otro: no se elige por su resultado.
REACH_MINUTE = 30
REACH_CONTROL_MINUTE = 10


@functools.lru_cache(maxsize=None)
def observable_reach(family: str, case_id: str, minutes: int = HORIZON_MIN, start: int = REACH_MINUTE) -> dict | None:
    """Coordenada -> los campos observables que se mueven al moverla, dentro del minuto y a lo largo del horizonte.

    La segunda lectura es la que hace falta y la primera por sí sola mentiría: ``D`` no mueve **ningún** campo
    observable dentro de su minuto --el lactato que el residente ve se produce del D del minuto **anterior**-- y sin
    embargo llega a la pantalla. Las dos se declaran para que nadie lea la inmediata como «la coordenada es inerte».
    """
    from clinical_core import derived as dv, integration

    runner = mm._open(family, case_id)
    if runner is None:
        return None
    contributors = tuple(runner.contributors())
    trajectory = integration.run(runner.anchors, contributors, minutes, runner.profile)
    if start >= len(trajectory.states):
        raise NotPartOfThisGate(f"el minuto {start} no existe en una corrida de {minutes}")
    state = trajectory.states[start]
    base_now = dv.derive(state, runner.anchors, runner.profile).to_dict()
    base_rest = mm.observable_series(integration.run(runner.anchors, contributors, minutes - start, runner.profile,
                                                     initial=state))
    rows: dict = {}
    for name in probeable_quantities()["all"]:
        coordinate = name if name in probeable_quantities()["channels"] else f"aux.{name}"
        row = {"within_the_minute": (), "across_the_horizon": (), "status": NOT_DECLARED}
        refusals = []
        for value in _perturbations(state, name):
            try:
                probe = _with(state, name, value)
            except Exception as error:
                refusals.append(f"{value!r}:{type(error).__name__}")
                continue
            if probe == state:
                continue
            # El núcleo puede aceptar el estado y rechazar su lectura (una coordenada acotada que se sale del
            # dominio al derivarla). Entonces se sigue bajando la escalera: un rechazo NO se registra como «no
            # alcanza nada», que es la trampa que esta medición tiene que evitar.
            within, across, refused = (), (), []
            try:
                now = dv.derive(probe, runner.anchors, runner.profile).to_dict()
                within = tuple(field for field in OBSERVABLE if base_now.get(field) != now.get(field))
            except Exception as error:
                refused.append(f"derive:{type(error).__name__}")
            try:
                rest = integration.run(runner.anchors, contributors, minutes - start, runner.profile, initial=probe)
                across = OBSERVABLE if mm.observable_series(rest) != base_rest else ()
            except Exception as error:
                refused.append(f"run:{type(error).__name__}")
            if len(refused) == 2:
                refusals.append(f"{value!r}:{'+'.join(refused)}")
                continue
            row.update({"status": "PROBED", "within_the_minute": within, "across_the_horizon": across,
                        "perturbation_used": value})
            if refused:
                row["partially_refused"] = tuple(refused)
            break
        else:
            if _perturbations(state, name):
                row.update({"status": NO_PERTURBATION, "refusals": tuple(refusals)})
        row["verdict"] = (WITHIN_THE_MINUTE if row["within_the_minute"] else
                          ACROSS_THE_HORIZON if row["across_the_horizon"] else
                          REFUSED_REACH if row["status"] == NO_PERTURBATION else REACHES_NOTHING)
        rows[coordinate] = row
    return {"family": family, "case_id": case_id, "start_minute": start, "coordinates": rows,
            "reach_the_observable": tuple(sorted(name for name, row in rows.items()
                                                 if row["verdict"] != REACHES_NOTHING))}


# -- 5 · EL CENSO DE ESCRITORES: cuántas fuentes escriben cada coordenada ----------------------------------------

@functools.lru_cache(maxsize=None)
def writer_census(minutes: int = HORIZON_MIN) -> dict:
    """Coordenada -> las fuentes que la escriben, por familia y sobre las diez corridas certificadas.

    Es la lectura más simple de «una única fuente de verdad» y por sí sola no decide nada: dos escritores de una
    coordenada pueden ser dos cantidades distintas (un término de generación y uno de aclaramiento) o la misma
    contada dos veces. Lo que lo decide es la compuerta, que mira **a qué cantidad responde cada uno**.

    Cuenta **toda** fuente, no sólo los acoplamientos comunes. ``mm.pathway_writes`` se restringe a procedencias de
    clase ``core_coupling`` a propósito --es la columna de los mecanismos comunes-- y por eso no sirve aquí: las tres
    coordenadas que hoy tienen dos escritores los tienen porque el segundo es un **módulo de enfermedad**, y una
    lectura que los filtre declararía que no hay ninguna.
    """
    from clinical_core import integration

    per_family: dict = {}
    overall: dict = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        seen: dict = {}
        for case_id in adapter.cases:
            runner = mm._open(family, case_id)
            if runner is None:
                continue
            trajectory = integration.run(runner.anchors, runner.contributors(), minutes, runner.profile)
            for record in trajectory.records:
                for coordinate, source in _writes(record):
                    seen.setdefault(coordinate, set()).add(source)
                    overall.setdefault(coordinate, set()).add(source)
        per_family[family] = {coordinate: tuple(sorted(sources)) for coordinate, sources in sorted(seen.items())}
    return {
        "per_family": per_family,
        "over_the_ten_runs": {coordinate: tuple(sorted(sources)) for coordinate, sources in sorted(overall.items())},
        "coordinates_with_more_than_one_writer_in_one_run": {
            family: {coordinate: sources for coordinate, sources in rows.items() if len(sources) > 1}
            for family, rows in per_family.items()
            if any(len(sources) > 1 for sources in rows.values())},
        "coordinates_with_more_than_one_writer_over_the_ten_runs": {
            coordinate: tuple(sorted(sources)) for coordinate, sources in sorted(overall.items())
            if len(sources) > 1},
    }


# -- 6 · LA COMPUERTA GENERAL -------------------------------------------------------------------------------------

ONE_SOURCE = "EVERY_COMMON_MECHANISM_REACHES_THE_OBSERVABLE_THROUGH_ONE_SOURCE_OF_TRUTH"
MORE_THAN_ONE_SOURCE = "A_COMMON_MECHANISM_REACHES_THE_OBSERVABLE_THROUGH_MORE_THAN_ONE_SOURCE_OF_TRUTH"
#: El límite, y es **uno, no cero**, igual que en la compuerta de la coordenada compartida: que una cantidad llegue
#: al residente por un camino es la fuente de verdad; dos es la doble cuenta.
MAX_ROUTES_PER_MECHANISM = 1


def gate_from(readership_row: Mapping, reach_row: Mapping) -> dict:
    """La cuenta, sobre una gráfica de lectura y un mapa de alcance cualesquiera. **Un solo camino de código.**

    Que los controles pasen por aquí es lo que los hace controles de la compuerta y no de otra cosa.
    """
    reach = reach_row["coordinates"]
    duplicates, duplicates_observable, counted, widest = {}, {}, 0, 0
    for quantity, targets in readership_row["routes"].items():
        for coordinate, sources in targets.items():
            counted += 1
            widest = max(widest, len(sources))
            if len(sources) > MAX_ROUTES_PER_MECHANISM:
                key = f"{quantity} -> {coordinate}"
                duplicates[key] = tuple(sorted(sources))
                if reach.get(coordinate, {}).get("verdict", REACHES_NOTHING) != REACHES_NOTHING:
                    duplicates_observable[key] = tuple(sorted(sources))
    return {
        "routes_counted": counted,
        "widest_route_count": widest,
        "limit": MAX_ROUTES_PER_MECHANISM,
        "duplicate_routes_to_a_coordinate": duplicates,
        "duplicate_routes_that_reach_the_observable": duplicates_observable,
        "verdict": ONE_SOURCE if not duplicates_observable else MORE_THAN_ONE_SOURCE,
    }


@functools.lru_cache(maxsize=None)
def single_source_gate(minutes: int = HORIZON_MIN) -> dict:
    """La compuerta general sobre los perfiles comprometidos, tal como están publicados.

    Para **cada** mecanismo común, no sólo para la coordenada compartida: ninguna vía está nombrada en el código de
    esta función, porque la gráfica de lectura se mide y no se declara.
    """
    rows = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        for case_id in adapter.cases:
            read = readership(family, case_id, minutes)
            reach = observable_reach(family, case_id, minutes)
            if read is None or reach is None:
                continue
            row = gate_from(read, reach)
            row.update({"case_id": case_id, "never_probed": read["never_probed"],
                        "coordinates_that_reach_the_observable": reach["reach_the_observable"]})
            rows[f"{family}/{case_id}"] = row
    duplicates = {key: row["duplicate_routes_that_reach_the_observable"] for key, row in rows.items()
                  if row["duplicate_routes_that_reach_the_observable"]}
    return {
        "per_case": rows,
        "runs_measured": len(rows),
        "routes_counted": sum(row["routes_counted"] for row in rows.values()),
        "mechanisms_with_more_than_one_source_of_truth": duplicates,
        "limit": MAX_ROUTES_PER_MECHANISM,
        "verdict": ONE_SOURCE if not duplicates else MORE_THAN_ONE_SOURCE,
    }


#: La familia y el caso sobre los que corren los dos controles sintéticos. Se declara: es la familia de la que cuelga
#: la autoridad viva, de modo que el control se prueba donde el riesgo está, y no donde es más cómodo.
CONTROL_FAMILY = "gi_bleed"
CONTROL_CASE = "gi_bleed_57m"


@functools.lru_cache(maxsize=None)
def gate_controls(minutes: int = HORIZON_MIN) -> dict:
    """Los tres controles. Una compuerta que sólo se prueba en verde no es una compuerta.

    El negativo y el de discriminación sintético corren por **el mismo** ``gate_from`` que la medición publicada, con
    el mismo mapa de alcance: lo único que cambia entre los dos es **qué cantidad lee** el escritor de control.
    """
    reach = observable_reach(CONTROL_FAMILY, CONTROL_CASE, minutes)
    negative = readership(CONTROL_FAMILY, CONTROL_CASE, minutes,
                          (control_writer("control-negative-second-reader", CONTROL_SHARED_QUANTITY),))
    discriminating = readership(CONTROL_FAMILY, CONTROL_CASE, minutes,
                                (control_writer("control-independent-second-source", CONTROL_INDEPENDENT_QUANTITY),))
    negative_gate = gate_from(negative, reach)
    discriminating_gate = gate_from(discriminating, reach)
    census = writer_census(minutes)
    published_two_writers = census["coordinates_with_more_than_one_writer_in_one_run"]
    published = {}
    for family, coordinates in sorted(published_two_writers.items()):
        read = readership(family, rsf.ADAPTERS[family].cases[0], minutes)
        if read is None:
            continue
        for coordinate, sources in sorted(coordinates.items()):
            responds = {source: tuple(sorted(quantity for quantity, targets in read["routes"].items()
                                             if source in targets.get(coordinate, ())))
                        for source in sources}
            shared = sorted(set.intersection(*[set(value) for value in responds.values()]) if responds else [])
            published[f"{family}/{coordinate}"] = {
                "writers": tuple(sorted(sources)),
                "quantities_each_writer_responds_to": responds,
                "quantities_that_move_more_than_one_writer": tuple(shared),
                "writers_no_probeable_quantity_moves": tuple(sorted(name for name, value in responds.items()
                                                                   if not value)),
                "condemned_by_the_gate": bool(shared),
                "discriminated_by_a_measured_difference": (not shared) and all(responds.values()),
            }
    return {
        "negative_control": {
            "what_it_injects": (f"un segundo escritor de {CONTROL_CHANNEL} que lee {CONTROL_SHARED_QUANTITY}, la "
                                f"misma cantidad que el acoplamiento del núcleo de {CONTROL_CHANNEL} lee"),
            "writers_of_the_control_channel": negative["routes"].get(CONTROL_SHARED_QUANTITY, {}).get(
                CONTROL_CHANNEL, ()),
            "gate": negative_gate,
            "fails_as_it_must": negative_gate["verdict"] == MORE_THAN_ONE_SOURCE,
        },
        "synthetic_discrimination_control": {
            "what_it_injects": (f"un segundo escritor de {CONTROL_CHANNEL} que lee {CONTROL_INDEPENDENT_QUANTITY}, "
                                f"que ningún escritor del núcleo de {CONTROL_CHANNEL} lee"),
            "writers_of_the_control_channel_by_the_shared_quantity": discriminating["routes"].get(
                CONTROL_SHARED_QUANTITY, {}).get(CONTROL_CHANNEL, ()),
            "writers_of_the_control_channel_by_the_independent_quantity": discriminating["routes"].get(
                CONTROL_INDEPENDENT_QUANTITY, {}).get(CONTROL_CHANNEL, ()),
            "gate": discriminating_gate,
            "passes_as_it_must": discriminating_gate["verdict"] == ONE_SOURCE,
            "says": ("la coordenada pasa a tener DOS escritores y la compuerta sigue pasando: no cuenta escritores, "
                     "cuenta cantidades que llegan dos veces"),
        },
        "published_discrimination_control": published,
    }


# -- 7 · LA MISMA COMPUERTA, LEÍDA EN EL OTRO EXTREMO: la cuenta metabólica de la frecuencia respiratoria ---------

ONE_METABOLIC_ACCOUNT = "THE_RESPIRATORY_RATE_HAS_EXACTLY_ONE_METABOLIC_SOURCE_OF_TRUTH"
TWO_METABOLIC_ACCOUNTS = "THE_RESPIRATORY_RATE_HAS_TWO_METABOLIC_SOURCES_OF_TRUTH"
NO_METABOLIC_ACCOUNT = "NO_METABOLIC_QUANTITY_REACHES_THE_RESPIRATORY_RATE"

LACTATE_ACCOUNT = "aux.lactate_excess_mmol_l"
ACID_ACCOUNT = "aux.metabolic_acid_burden"


@functools.lru_cache(maxsize=None)
def metabolic_account_of_the_respiratory_rate(minutes: int = HORIZON_MIN) -> dict:
    """¿Llega el déficit de oxígeno a la frecuencia respiratoria por UNA cuenta metabólica o por dos?

    El núcleo tiene **dos** producciones metabólicas a partir del mismo déficit del mismo minuto -- el débito ``D``
    (que llega a la FR por el lactato del minuto siguiente) y la carga ácida (que llega por el impulso respiratorio) --
    y una regla de reemplazo explícita en ``derive``: *«la fisiología candidata reemplaza la FR de P2K-1: el impulso
    lee sólo la carga ácida (sin lactato y sin W)»*. Esto lo **mide** en vez de leerlo: mueve cada cuenta por separado
    y mira si la FR se mueve. Es la compuerta general leída desde el observable en vez de desde la coordenada, y es
    la lectura que descubre que la carga ácida **no** cuelga de ``D``.
    """
    rows = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        case_id = adapter.cases[0]
        runner = mm._open(family, case_id)
        reach = observable_reach(family, case_id, minutes)
        read = readership(family, case_id, minutes)
        if runner is None or reach is None or read is None:
            continue
        from clinical_core import derived as dv

        lactate_moves = "respiratory_rate" in reach["coordinates"].get(LACTATE_ACCOUNT, {}).get("within_the_minute", ())
        acid_moves = "respiratory_rate" in reach["coordinates"].get(ACID_ACCOUNT, {}).get("within_the_minute", ())
        count = int(lactate_moves) + int(acid_moves)
        rows[family] = {
            "case_id": case_id,
            "acid_base_physiology_declared": bool(dv.acid_base_active(runner.profile)),
            "the_lactate_account_moves_the_respiratory_rate": lactate_moves,
            "the_acid_account_moves_the_respiratory_rate": acid_moves,
            "accounts_that_reach_the_respiratory_rate": count,
            "moving_the_debt_moves_the_acid_account": ACID_ACCOUNT in read["routes"].get("D", {}),
            "moving_the_debt_moves_the_lactate_account": LACTATE_ACCOUNT in read["routes"].get("D", {}),
            "verdict": (ONE_METABOLIC_ACCOUNT if count == 1 else
                        TWO_METABOLIC_ACCOUNTS if count > 1 else NO_METABOLIC_ACCOUNT),
        }
    return {
        "per_family": rows,
        "families_on_the_acid_account": tuple(sorted(f for f, r in rows.items()
                                                     if r["the_acid_account_moves_the_respiratory_rate"])),
        "families_on_the_lactate_account": tuple(sorted(f for f, r in rows.items()
                                                        if r["the_lactate_account_moves_the_respiratory_rate"])),
        "families_where_the_acid_account_hangs_off_the_debt": tuple(sorted(
            f for f, r in rows.items() if r["moving_the_debt_moves_the_acid_account"])),
        "verdict": (ONE_METABOLIC_ACCOUNT if all(r["verdict"] == ONE_METABOLIC_ACCOUNT for r in rows.values())
                    else TWO_METABOLIC_ACCOUNTS),
    }


# -- 8 · PARTICIPACIÓN CAUSAL: la intervención (col. 4, reutilizada) Y la contraprueba (nueva) --------------------

WHOLE_EFFECT_REMOVED = "THE_ABLATION_REMOVES_THE_WHOLE_OBSERVABLE_EFFECT_OF_THE_ORDER"
EFFECT_CHANGED = "THE_ABLATION_CHANGES_THE_OBSERVABLE_EFFECT_OF_THE_ORDER"
EFFECT_IDENTICAL = "THE_ABLATION_LEAVES_THE_OBSERVABLE_EFFECT_OF_THE_ORDER_IDENTICAL"
NO_ORDER_MOVES_IT = "NO_ORDER_OF_THE_FAMILY_MOVES_THIS_PATHWAY"
ORDER_MOVES_NOTHING_OBSERVABLE = "THE_ORDER_MOVES_THE_PATHWAY_AND_NOTHING_OBSERVABLE"
NO_ABLATION = "NO_ABLATION_THE_CORE_ACCEPTS_FOR_THIS_PATHWAY"
ABLATION_CHANGES_NOTHING = "THE_ABLATION_OF_THE_PATHWAY_CHANGES_NOTHING_OBSERVABLE"
#: Las dos clases que cuentan como participación causal demostrada por el par intervención + contraprueba. Una sola
#: lista, para que ninguna lectura invente otra.
PARTICIPATION_DEMONSTRATED = (WHOLE_EFFECT_REMOVED, EFFECT_CHANGED)
#: La contraprueba por una compuerta que mueve también otras vías: se mide y se **marca**, y no se afirma aislada.
ONLY_THROUGH_A_SHARED_GATE = "_THROUGH_A_SHARED_GATE"


def effect_signature(with_order: Sequence, without_order: Sequence) -> tuple:
    """La **diferencia** que una orden hace sobre la trayectoria observable, minuto a minuto y campo a campo.

    Es lo que la contraprueba tiene que comparar, y no la trayectoria entera: una orden de la hemorragia digestiva
    mueve cinco vías comunes a la vez, de modo que exigir que la trayectoria con la orden vuelva a ser la de sin la
    orden al ablacionar **una** de las cinco es una prueba que ninguna vía podría pasar. Lo que sí distingue es si la
    diferencia que la orden hace **cambia** cuando la vía no está.
    """
    rows = []
    for after, before in zip(with_order, without_order):
        row = []
        for new, old in zip(after, before):
            if isinstance(new, (int, float)) and isinstance(old, (int, float)) \
                    and not isinstance(new, bool) and not isinstance(old, bool):
                row.append(round(float(new) - float(old), 9))
            else:
                row.append(None if new == old else (old, new))
        rows.append(tuple(row))
    return tuple(rows)


def _is_null(signature: Sequence) -> bool:
    return all(value == 0.0 or value is None for row in signature for value in row)


@functools.lru_cache(maxsize=None)
def causal_participation(minutes: int = HORIZON_MIN) -> dict:
    """Vía -> familia -> su participación causal, con las dos mediciones EMPAREJADAS que el encargo pide.

    * **la intervención** -- se reutiliza la columna 4 ya publicada (``mm.intervention_reach``): qué orden construye
      un contribuidor que mueve esa vía, y si el residente lo vería;
    * **la ablación** -- se reutiliza la columna 3 ya publicada (``mm.contribution`` y la barrida memorizada), con el
      **mismo** valor neutro que esa columna aceptó: la compuerta del perfil que cambia lo que escribe esa vía;
    * **la contraprueba**, que es lo nuevo: cuatro corridas por par (base sin orden, base con orden, ablacionada sin
      orden, ablacionada con orden) y la comparación de las dos **diferencias**. Si la diferencia que la orden hace
      desaparece del todo al quitar la vía, la orden actúa **sólo** por ahí; si cambia, la vía lleva **parte** de su
      efecto; si queda idéntica, el efecto de la orden **no pasa** por esa vía, y eso es un resultado.
    """
    from clinical_core import integration

    reach = mm.intervention_reach(minutes)
    contribution = mm.contribution(minutes)
    rows: dict = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        case_id = reach.get(family, {}).get("case_id")
        runner = mm._open(family, case_id) if case_id else None
        if runner is None:
            continue
        sweep = mm.ablation_sweep(family, case_id, minutes) or {"fields": {}}
        family_writers = tuple(runner.family_writers)
        base_plain = mm.observable_series(integration.run(runner.anchors, family_writers, minutes, runner.profile))
        for pathway, row in sorted(contribution.items()):
            verdict = row["per_family"].get(family, {})
            if verdict.get("verdict") == mm.NOT_ACTIVATED:
                continue
            orders = tuple(sorted(kind for kind, order in reach[family]["orders"].items()
                                  if pathway in order.get("moves", ())))
            specific = verdict.get("specific_gates_that_move_the_observable", ())
            shared = tuple(name for name in verdict.get("gates", ())
                           if sweep["fields"].get(name, {}).get("observable_moved"))
            writers = verdict.get("specific_writers_that_move_the_observable", ())
            gate = specific[0] if specific else (shared[0] if shared else None)
            cell = {
                "case_id": case_id,
                "ablation_verdict": verdict.get("verdict"),
                "specific_gates_that_move_the_observable": specific,
                "shared_gates_that_move_the_observable": shared,
                "specific_writers_that_move_the_observable": writers,
                "orders_that_move_the_pathway": orders,
                "orders_whose_effect_the_ablation_removes_entirely": (),
                "orders_whose_effect_the_ablation_changes": (),
                "orders_whose_effect_the_ablation_leaves_identical": (),
            }
            if not orders:
                cell["participation"] = NO_ORDER_MOVES_IT
            elif verdict.get("verdict") == mm.ACTIVATED_NOT_DEMONSTRATED:
                cell["participation"] = ABLATION_CHANGES_NOTHING
            elif gate is None and not writers:
                cell["participation"] = NO_ABLATION
            else:
                # Dos ablaciones posibles, en el orden que la columna 3 publicada ya fijó: la compuerta del perfil
                # cuando la hay, y si no, **retirarle su propio escritor**, que es la ablación que el encargo nombra
                # literalmente y la única que una coordenada auxiliar compuesta de sumas admite.
                isolated = bool(specific)
                ablated_profile, ablated_writers = runner.profile, family_writers
                if gate is not None:
                    neutral = sweep["fields"].get(gate, {}).get(
                        "neutral", mm._neutral_values(gate, getattr(runner.profile, gate))[0])
                    cell.update({"ablation_gate_used": gate, "the_gate_is_specific_to_this_pathway": isolated,
                                 "neutral_value_the_published_sweep_used": neutral})
                    ablated_profile = dataclasses.replace(runner.profile, **{gate: neutral})
                else:
                    isolated = True
                    cell.update({"ablation_writer_removed": writers[0],
                                 "the_gate_is_specific_to_this_pathway": True})
                    ablated_writers = tuple(item for item in family_writers
                                            if getattr(getattr(item, "source", None), "key", None) != writers[0])
                    if ablated_writers == family_writers:
                        cell["participation"] = NO_ABLATION
                        rows.setdefault(pathway, {})[family] = cell
                        continue
                try:
                    base_ablated = mm.observable_series(
                        integration.run(runner.anchors, ablated_writers, minutes, ablated_profile))
                except Exception as error:
                    cell["participation"] = f"REFUSED_BY_THE_CORE:{type(error).__name__}"
                    rows.setdefault(pathway, {})[family] = cell
                    continue
                removed, changed, identical = [], [], []
                for kind in orders:
                    built, _ = (adapter.interventions([], {"family_state": {kind.strip("()"):
                                                                           mm.ENGINE_CLOCK_MINUTE}})
                                if kind.startswith("(") else adapter.interventions([mm._probe_event(kind)], None))
                    if not built:
                        continue
                    try:
                        plain = mm.observable_series(
                            integration.run(runner.anchors, family_writers + tuple(built), minutes, runner.profile))
                        ablated = mm.observable_series(
                            integration.run(runner.anchors, ablated_writers + tuple(built), minutes, ablated_profile))
                    except Exception as error:
                        identical.append(f"{kind}:REFUSED_BY_THE_CORE:{type(error).__name__}")
                        continue
                    base_effect = effect_signature(plain, base_plain)
                    ablated_effect = effect_signature(ablated, base_ablated)
                    if _is_null(base_effect):
                        continue                       # la orden no mueve nada observable: nada que contraprobar
                    if _is_null(ablated_effect):
                        removed.append(kind)
                    elif ablated_effect != base_effect:
                        changed.append(kind)
                    else:
                        identical.append(kind)
                cell.update({"orders_whose_effect_the_ablation_removes_entirely": tuple(removed),
                             "orders_whose_effect_the_ablation_changes": tuple(changed),
                             "orders_whose_effect_the_ablation_leaves_identical": tuple(identical)})
                participation = (WHOLE_EFFECT_REMOVED if removed else EFFECT_CHANGED if changed else
                                 EFFECT_IDENTICAL if identical else ORDER_MOVES_NOTHING_OBSERVABLE)
                cell["participation"] = participation if isolated else participation + ONLY_THROUGH_A_SHARED_GATE
            rows.setdefault(pathway, {})[family] = cell
    pairs = [(pathway, family, cell) for pathway, families in rows.items() for family, cell in families.items()]

    def _which(*classes) -> tuple:
        return tuple(sorted(f"{pathway}@{family}" for pathway, family, cell in pairs
                            if cell["participation"] in classes
                            or cell["participation"] in tuple(name + ONLY_THROUGH_A_SHARED_GATE
                                                              for name in classes)))

    return {
        "per_pathway": rows,
        "pairs_measured": len(pairs),
        "demonstrated_by_intervention_and_counterproof": _which(*PARTICIPATION_DEMONSTRATED),
        "whole_effect_removed_by_the_ablation": _which(WHOLE_EFFECT_REMOVED),
        "effect_changed_by_the_ablation": _which(EFFECT_CHANGED),
        "effect_identical_under_the_ablation": _which(EFFECT_IDENTICAL),
        "only_through_a_shared_gate": tuple(sorted(f"{pathway}@{family}" for pathway, family, cell in pairs
                                                   if str(cell["participation"]).endswith(
                                                       ONLY_THROUGH_A_SHARED_GATE))),
        "demonstrated_with_an_isolated_ablation": tuple(sorted(
            f"{pathway}@{family}" for pathway, family, cell in pairs
            if cell["participation"] in PARTICIPATION_DEMONSTRATED)),
        "ablated_by_removing_its_own_writer": tuple(sorted(
            f"{pathway}@{family}" for pathway, family, cell in pairs if "ablation_writer_removed" in cell)),
        "fires_with_no_order_that_moves_it": _which(NO_ORDER_MOVES_IT),
        "fires_and_the_ablation_changes_nothing": _which(ABLATION_CHANGES_NOTHING),
        "no_ablation_the_core_accepts": _which(NO_ABLATION),
    }


# -- 9 · LAS CUATRO DECISIONES, PREPARADAS PARA DECIDIR Y **NO** DECIDIDAS ----------------------------------------

#: Lo que falta para que una persona docente pueda decidir `MECH-D1`, y que el registro anterior no traía: qué afirma
#: cada opción **sobre el paciente**, qué se vería distinto en una trayectoria real, y qué queda afectado. Los costes
#: se **citan** de la investigación previa (`docs/PHASE3_DIFFUSIVE_VS_RESERVE.md` §6 y la matriz §6.6): no se vuelven
#: a derivar, porque repetirlos costaría otras 848 corridas de minuto por el mismo número.
MECH_D1_OPTIONS = MappingProxyType({
    "K1_RESERVE_OWNS_IT": {
        "claims_about_the_patient": ("la compensación por extracción **sí** protege la presión parcial tisular: "
                                     "mientras la reserva alcance, el gradiente de difusión no es una carga, y la "
                                     "rampa sólo ve la extracción que la compensación no cubrió"),
        "what_a_real_trajectory_would_show": ("en una reanimación de hemorragia digestiva la carga cerebral "
                                              "candidata sería 0 mientras la reserva alcance, y sólo aparecería "
                                              "cuando la extracción pase el techo; con la reserva neutra de 1,0 del "
                                              "perfil GI-común eso es **nunca**"),
        "cited_cost": ("0,000000 en los 301 minutos de las dos hemorragias con la reserva neutra de 1,0: la rampa "
                       "difusiva se apaga del todo"),
        "the_band_it_decides": "COMPENSATED: un paciente compensado NO tiene carga cerebral",
    },
    "K2_GRADIENT_OWNS_IT": {
        "claims_about_the_patient": ("la reserva de extracción **no** es una propiedad del paciente sino una función "
                                     "de su saturación del minuto: lo que el paciente puede extraer depende del "
                                     "gradiente, no al revés"),
        "what_a_real_trajectory_would_show": ("la reserva --y con ella el umbral del déficit, la deuda D, el lactato "
                                              "y la frecuencia respiratoria-- se movería dentro del encuentro al "
                                              "desaturar y al volver a subir, en toda familia migrada, no sólo en "
                                              "la cerebral"),
        "cited_cost": ("R2 `DIFFUSION_FLOOR` y la rampa leen la MISMA constante (la PO2 capilar crítica), así que "
                       "componerlas es el gradiente dos veces; hereda testigos no elegidos"),
        "the_band_it_decides": "las cuatro familias CRITICAL pasan de 1,000000 al déficit del núcleo",
    },
    "K3_DISJOINT": {
        "claims_about_the_patient": ("la presión parcial tisular y la deuda de entrega son dos cosas **sin** relación "
                                     "declarada: el gradiente no sabe nada del flujo, de la hemoglobina ni de la "
                                     "demanda"),
        "what_a_real_trajectory_would_show": ("en los cuatro pacientes CRITICAL la carga cerebral candidata caería "
                                              "de 1,000000 a 0,000000: la lectura desaparecería justo en los "
                                              "pacientes más graves, y quedaría sólo en el compensado"),
        "cited_cost": ("la rampa pierde exactamente lo que la distinguía de la variante arterial y cae a 0,000000 en "
                       "ACS y en las dos hemorragias; una demanda mayor ya no la mueve (control negativo medido)"),
        "the_band_it_decides": "COMPENSATED: la carga cerebral del compensado es lo ÚNICO que quedaría",
    },
})

REJECTED_OPTION = "K0_BOTH_AS_INDEPENDENT_LOADS"


@functools.lru_cache(maxsize=None)
def sealed_records_that_name(*families: str) -> dict:
    """Cuántos registros sellados de ``docs/revision/`` nombran cada familia. Sólo lectura, y sólo el nombre.

    Es la mitad medible de «qué registros sellados quedarían afectados»: un registro que no nombra la familia no
    puede depender de su fisiología, y uno que la nombra **puede**. No se abre ninguno para cambiarlo y la cuenta no
    afirma que todos dependan de ella: afirma dónde habría que mirar.
    """
    root = pathlib.Path(__file__).resolve().parent / "docs" / "revision"
    rows = {family: [] for family in families}
    for path in sorted(root.glob("*.json")):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:                                    # pragma: no cover - un registro ilegible es un dato
            continue
        for family in families:
            if family in text:
                rows[family].append(path.name)
    return {"root": str(root.relative_to(root.parent.parent)),
            "sealed_records_scanned": len(tuple(root.glob("*.json"))),
            "per_family": {family: {"count": len(names), "records": tuple(names)} for family, names in rows.items()}}


@functools.lru_cache(maxsize=None)
def decisions(minutes: int = HORIZON_MIN) -> dict:
    """Las cuatro decisiones de coordenada, cada una con lo medido que una persona docente necesita, y **sin elegir**.

    ``MECH-D2``, ``MECH-D3`` y ``MECH-D4`` se **solapan** con ``FAM-D2`` y ``FAM-D4`` de la consolidación y con las
    filas ``FD-MECH-02``, ``FD-MECH-03`` y ``FD-MECH-05``: el solape se **señala** y no se resuelve aquí.
    """
    gate = single_source_gate(minutes)
    accounts = metabolic_account_of_the_respiratory_rate(minutes)
    carriers = mm.no_executable_double_counting(minutes)
    sealed = sealed_records_that_name("gi_bleed", "asthma", "pulmonary_edema")
    return {
        "MECH-D1": {
            "question": dict(mm.OWNER_DECISION)["question"],
            "options": {name: dict(row) for name, row in MECH_D1_OPTIONS.items()},
            "rejected": REJECTED_OPTION,
            "what_the_three_share": ("ninguna cambia hoy una sola cifra de la trayectoria observable, porque la rampa "
                                     "difusiva es una lectura candidata que **nada ejecutable lee**; lo que cambian "
                                     "es qué se afirmaría del paciente el día que se enchufe"),
            "families_where_both_layers_carry_it": carriers["families_where_both_layers_carry_it_at_once"],
            "sealed_records_that_name_the_family_at_risk": sealed["per_family"]["gi_bleed"]["count"],
            "blocks": ("el resto de la línea cerebral: la composición de la carga cerebral con el sustrato de la "
                       "Enmienda 5 y la entrada de R2 DIFFUSION_FLOOR"),
            "chosen": CHOSEN_SHARED_COORDINATE_OWNER,
            "state": "OPEN_FOR_FACULTY_DECISION",
        },
        "MECH-D2": {
            "question": ("El módulo de enfermedad del asma no cambia nada observable en el núcleo común. ¿Su mecánica "
                         "transmite, o la eficiencia mecánica es allí una observación declarada?"),
            "measured_here": ("la eficiencia mecánica no alcanza **ningún** campo observable en ninguna de las dos "
                              "lecturas de alcance, ni dentro del minuto ni a lo largo del horizonte, en la familia "
                              "donde se puede probar (el asma); en ACS, edema y embolia el núcleo no acepta "
                              "**ninguna** perturbación de ella, porque esos perfiles no declaran el candidato de "
                              "mecánica, y ahí la medición no dice nada"),
            "overlaps": ("FAM-D2 y FD-MECH-03; el coste nuevo que la matriz ya publicó -- son DOS campos y no uno -- "
                         "no se vuelve a derivar"),
            "sealed_records_that_name_the_family": sealed["per_family"]["asthma"]["count"],
            "chosen": None, "state": "OPEN_FOR_FACULTY_DECISION",
        },
        "MECH-D3": {
            "question": ("Seis de los diecisiete acoplamientos no disparan en ninguna corrida certificada. "
                         "¿Se conservan declarados sin ejercicio o se retiran?"),
            "measured_here": ("la compuerta general los cuenta como 0 caminos, no como 1: un acoplamiento que no "
                              "dispara no es una fuente de verdad de nada, y retirarlo no quita ningún camino"),
            "overlaps": "FD-MECH-02",
            "chosen": None, "state": "OPEN_FOR_FACULTY_DECISION",
        },
        "MECH-D4": {
            "question": ("Dos familias ejercen una vía que ninguna orden suya puede mover. ¿Observación, o hueco de "
                         "entrega que certificar?"),
            "measured_here": ("la participación causal las clasifica como "
                              f"{NO_ORDER_MOVES_IT}: la contraprueba no se puede ni plantear, porque no hay "
                              "intervención que emparejar con la ablación"),
            "overlaps": "FAM-D4 y FD-MECH-05",
            "sealed_records_that_name_the_family": sealed["per_family"]["pulmonary_edema"]["count"],
            "chosen": None, "state": "OPEN_FOR_FACULTY_DECISION",
        },
        "COORD-D1": {
            "question": ("La carga ácida metabólica **no** cuelga del débito D: es un segundo lector directo del "
                         "mismo déficit del mismo minuto, y la §6.4 publicada la describe dentro de «la cadena de la "
                         "deuda». Hoy no hay doble cuenta porque ``derive`` **reemplaza** la FR del lactato por la "
                         "del ácido donde la fisiología ácido-base está declarada. ¿Se declara esa regla de "
                         "reemplazo como la garantía de fuente única que de hecho es, o se la deja como un detalle "
                         "de implementación?"),
            "measured_here": {
                "families_on_the_acid_account": accounts["families_on_the_acid_account"],
                "families_on_the_lactate_account": accounts["families_on_the_lactate_account"],
                "families_where_the_acid_account_hangs_off_the_debt":
                    accounts["families_where_the_acid_account_hangs_off_the_debt"],
                "verdict": accounts["verdict"],
            },
            "why_it_matters": ("encender la fisiología ácido-base en la hemorragia digestiva (FAM-D3, opción A) "
                               "**cambia de cuenta** la frecuencia respiratoria de la única familia con autoridad "
                               "viva de desarrollo: hoy su FR la mueve el lactato y pasaría a moverla la carga "
                               "ácida. Eso no estaba en el coste publicado de FAM-D3"),
            "chosen": None, "state": "OPEN_FOR_FACULTY_DECISION",
        },
        "gate_verdict": gate["verdict"],
    }


# -- 10 · EL RESUMEN DE ALCANCE, y las cifras que la página de pruebas recalcula ----------------------------------

@functools.lru_cache(maxsize=None)
def reach_summary(minutes: int = HORIZON_MIN) -> dict:
    """Qué coordenadas alcanzan lo observable, y cuáles **sólo** a lo largo del horizonte.

    La segunda lista es la razón de que las dos lecturas existan: medida sólo dentro del minuto, esa coordenada se
    declararía inerte.
    """
    within, across, nothing, refused, declared = set(), set(), set(), set(), set()
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        for case_id in adapter.cases:
            reach = observable_reach(family, case_id, minutes)
            if reach is None:
                continue
            for coordinate, row in reach["coordinates"].items():
                if row["status"] != NOT_DECLARED:
                    declared.add(coordinate)
                {WITHIN_THE_MINUTE: within, ACROSS_THE_HORIZON: across, REACHES_NOTHING: nothing,
                 REFUSED_REACH: refused}[row["verdict"]].add(coordinate)
    reaches_nothing = nothing - within - across
    return {
        "reach_within_the_minute": tuple(sorted(within)),
        "reach_only_across_the_horizon": tuple(sorted(across - within)),
        "declared_and_reach_no_observable_field": tuple(sorted(reaches_nothing & declared)),
        "not_declared_by_any_committed_profile": tuple(sorted(reaches_nothing - declared)),
        "the_core_accepts_no_perturbation_of_them_in_some_family": tuple(sorted(refused)),
    }


# ADAPTADO el 2026-12-31 (`TD-875`). Las cifras de abajo se midieron sobre un censo de **10** corridas en el que la
# familia de ACS aportaba UNA, y hoy son **15**. Lo que las mueve está medido revirtiendo EN MEMORIA las dos mitades de
# `1e74fed4` (`TD-597`) --con las dos revertidas este archivo vuelve a dar 26 / 17 / 10 / 7 / 0 / 8 / 1 / 1 exactos--,
# y son **TRES** efectos, no dos: el triaje heredado nombró los dos primeros.
#
#   1. EL CENSO CRECIÓ. El adaptador de ACS declara los **seis** pacientes del banco en vez de uno: las corridas pasan
#      de 10 a 15. Mueve TAMAÑOS (`gate_runs_measured`, y la parte de `gate_routes_counted` que es una suma por
#      corrida).
#
#   2. EL ARRIBO DE ESA CORRIDA CAMBIÓ, y esto **no** vuelve restringiendo el censo. Antes el adaptador devolvía una
#      **referencia fija de la Fase 2**, una sonda sintética comprometida: `arrival_delivery_ratio` 0,34 ·
#      `arrival_oxygen_debt` 20,0 · `arrival_lactate_excess` 2,1 · `pump_reserve` 0,5. `acs_70f_left_main`, el
#      paciente, declara 1,0 · 0,0 · 0,0 · 1,0. Por eso tres vías que la familia «ejercía» -- `D <- oxygen_debt@acs`,
#      `T <- vascular_tone@acs` y `aux.lactate_excess_mmol_l <- lactate_kinetics@acs` -- hoy salen NO ACTIVADAS (de ahí
#      26 -> 23 pares) y `aux.metabolic_acid_burden <- acid_base@acs` se queda sin ninguna orden que la mueva (de ahí
#      8 -> 9). Las ejercía la SONDA, no el paciente.
#
#   3. Y EL EFECTO QUE EL TRIAJE NO NOMBRÓ: **la corrida representante de la familia cambió de paciente**. Todo este
#      análisis toma `adapter.cases[0]` (vía `mm.intervention_reach`), que era `acs_70f_left_main` cuando el adaptador
#      declaraba un caso y hoy es `acs_54m_inferior`. No es un conteo ni es la sonda: es **otro paciente**, y es lo
#      único que mueve `L <- lung_water_clearance@acs` de categoría (medido: con el censo revertido y el arribo del
#      paciente, esa vía vuelve a `ACTIVATED_NOT_DEMONSTRATED`).
#
# El valor anterior queda escrito al lado de cada cifra que se mueve, como `test_phase3_dormant_guards.py` desde
# `TD-456`. Una cifra que vuelva a moverse sigue poniendo esto rojo.
MEASURED = {
    "probeable_quantities": 24,
    "probeable_channels": 12,
    "probeable_auxiliary_coordinates": 12,
    "gate_runs_measured": 15,                 # antes 10: ACS aportaba 1 caso y hoy aporta 6
    "gate_routes_counted": 225,               # antes 182 = 151 de las otras nueve + 31 de la sonda; hoy 151 + 74
    "mechanisms_with_more_than_one_source_of_truth": 0,
    "gate_verdict": ONE_SOURCE,
    "coordinates_with_more_than_one_writer_in_one_run": 3,
    "published_pairs_discriminated_by_a_measured_difference": 1,
    "published_pairs_the_probe_cannot_separate": 2,
    "families_on_the_acid_account_of_the_respiratory_rate": 5,
    "families_on_the_lactate_account_of_the_respiratory_rate": 1,
    "families_where_the_acid_account_hangs_off_the_debt": 0,
    "causal_pairs_measured": 23,              # antes 26; salen las tres vías de ACS que sólo la sonda activaba
    "causal_participation_demonstrated": 14,  # antes 17: -4 por el arribo, +1 por el representante
    "causal_participation_demonstrated_with_an_isolated_ablation": 9,    # antes 10: -2 arribo, +1 representante
    "causal_participation_only_through_a_shared_gate": 5,                # antes 7; las dos que salen son de ACS
    "orders_whose_whole_observable_effect_one_pathway_carries": 1,       # antes 0; LA AFIRMACIÓN CAMBIÓ, ver test_g3
    "pathways_that_fire_with_no_order_that_moves_them": 9,               # antes 8; entra la carga ácida de ACS
    "pathways_that_fire_and_whose_ablation_changes_nothing": 0,          # antes 1; era la vía de ACS del agua pulmonar
    "pathways_ablated_by_removing_their_own_writer": 2,                  # antes 1; entra esa misma vía
    "coordinates_that_reach_the_observable_only_across_the_horizon": 4,
    "coordinates_declared_that_reach_no_observable_field": 8,
    "coordinates_no_committed_profile_declares": 2,
    "coordinates_the_core_accepts_no_perturbation_of_in_some_family": 1,
}


def measure(minutes: int = HORIZON_MIN) -> dict:
    """Todo junto. Lo llama el informe; cada cifra se recalcula en ``test_shared_coordinates.py``."""
    return {
        "module_version": MODULE_VERSION,
        "quantities": probeable_quantities(),
        "writer_census": writer_census(minutes),
        "gate": single_source_gate(minutes),
        "gate_controls": gate_controls(minutes),
        "metabolic_account": metabolic_account_of_the_respiratory_rate(minutes),
        "causal_participation": causal_participation(minutes),
        "reach": reach_summary(minutes),
        "decisions": decisions(minutes),
        "nothing_is_chosen": {"owner": CHOSEN_SHARED_COORDINATE_OWNER, "coordinate_owner": CHOSEN_COORDINATE_OWNER,
                              "magnitude": APPROVED_MAGNITUDE, "clinically_approved": CLINICALLY_APPROVED,
                              "edits_the_core": EDITS_THE_CORE, "faculty_reviewed": FACULTY_REVIEWED},
    }


def report(minutes: int = HORIZON_MIN) -> str:
    """El informe en texto. No escribe nada: lo devuelve."""
    data = measure(minutes)
    lines = [f"LA COMPUERTA GENERAL DE FUENTE ÚNICA ({data['module_version']}, horizonte {minutes} min)", ""]
    gate = data["gate"]
    lines += [f"veredicto: {gate['verdict']}",
              f"corridas medidas: {gate['runs_measured']} · rutas contadas: {gate['routes_counted']} · "
              f"límite: {gate['limit']}",
              f"mecanismos con más de una fuente de verdad: {len(gate['mechanisms_with_more_than_one_source_of_truth'])}",
              ""]
    controls = data["gate_controls"]
    lines += ["CONTROLES",
              f"  negativo: escritores del canal de control = "
              f"{controls['negative_control']['writers_of_the_control_channel']} -> "
              f"{controls['negative_control']['gate']['verdict']} (falla como debe: "
              f"{controls['negative_control']['fails_as_it_must']})",
              f"  discriminación sintética: {controls['synthetic_discrimination_control']['gate']['verdict']} "
              f"(pasa como debe: {controls['synthetic_discrimination_control']['passes_as_it_must']})"]
    for key, row in controls["published_discrimination_control"].items():
        lines.append(f"  publicado {key}: {row['writers']} · condenada por la compuerta: {row['condemned_by_the_gate']}"
                     f" · discriminada por diferencia medida: {row['discriminated_by_a_measured_difference']}")
    lines += ["", "CUENTA METABÓLICA DE LA FRECUENCIA RESPIRATORIA",
              f"  {data['metabolic_account']['verdict']}",
              f"  por la carga ácida: {data['metabolic_account']['families_on_the_acid_account']}",
              f"  por el lactato: {data['metabolic_account']['families_on_the_lactate_account']}",
              "", "PARTICIPACIÓN CAUSAL (intervención + contraprueba)"]
    causal = data["causal_participation"]
    for key in ("pairs_measured", "demonstrated_by_intervention_and_counterproof",
                "demonstrated_with_an_isolated_ablation", "only_through_a_shared_gate",
                "whole_effect_removed_by_the_ablation", "effect_identical_under_the_ablation",
                "fires_with_no_order_that_moves_it", "fires_and_the_ablation_changes_nothing"):
        value = causal[key]
        lines.append(f"  {key}: {value if isinstance(value, int) else len(value)}")
    lines += ["", "DECISIONES ABIERTAS"]
    for key, row in data["decisions"].items():
        if isinstance(row, dict):
            lines.append(f"  {key}: {row.get('state')} · elegida: {row.get('chosen')}")
    return "\n".join(lines)
