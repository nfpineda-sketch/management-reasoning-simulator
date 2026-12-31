"""FD-P10-02: el ADAPTADOR de autoridad del relleno capilar — la re-aserción por minuto comprometido y el
aislamiento de la compuerta de consciencia **dentro de la transacción del turno**.

QUÉ AUTORIZA ESTO. El mandato del 2026-12-29 resolvió TR-3 con estas palabras: «queda autorizada **toda la
implementación necesaria** para la concesión de autoridad de perfusión en desarrollo. La activación de la concesión
real seguirá condicionada a sus cuatro requisitos técnicos y cuatro requisitos docentes». Y aprobó **TR-4** —la
neutralidad transitoria de la compuerta de consciencia durante la transferencia del relleno capilar—, la
**re-aserción del observable por minuto comprometido**, el **aislamiento de autoridades dentro de la transacción** y
la **coherencia entre valores numéricos, etiquetas, pantalla y registros**.

LA FRASE QUE ESTA CAPA DEBE LLEVAR ESCRITA, porque es el mecanismo de destino que el punto 7 del mandato anterior
exige declarar para toda capa transitoria:

    «La neutralidad de la compuerta de consciencia es una **solución transitoria de integración, no una afirmación
    fisiológica definitiva**. El destino es que perfusión y consciencia **emerjan del estado fisiológico común**
    mediante sus respectivos mecanismos.»

Está en ``TRANSITIONAL_LAYER`` como dato, con su criterio verificable de retiro, y una prueba la lee de ahí.

CÓMO SE ENCAJA SIN QUE NINGÚN MÓDULO RAÍZ NOMBRE ESTA CAPA. ``test_perfusion_grant.py::test_e1`` prohíbe que un
módulo raíz de la aplicación nombre ``perfusion_view.grant`` o ``perfusion_view.wiring``, y esa guarda **no se
relaja**: la capa de autoridad declara una **ranura** (``runtime_authority.register_domain_adapter``) y nunca el
import. Por omisión la ranura está **vacía**, de modo que la compuerta se niega por
``NO_DOMAIN_ADAPTER_IS_REGISTERED_FOR_THIS_AUTHORITY_DOMAIN`` y por
``NO_GRANT_MODULE_IS_ROUTED_FOR_THIS_AUTHORITY_DOMAIN``, cada uno por su nombre. Quien registra este adaptador es un
arnés ``test_*``, y una prueba comprueba por AST que **ningún módulo raíz** llama a esa función.

QUÉ NO HACE. No activa la concesión —``grant_permits`` devuelve ``False`` siempre, por las tres vías independientes
de la propia concesión—, no elige ningún parámetro, no toca ``clinical_core/``, el lector, ``family_engine.py`` ni
ningún registro sellado, no cambia lo que ve el residente, no llama a ninguna IA y no toca la red.
"""
from __future__ import annotations

from copy import deepcopy
from types import MappingProxyType
from typing import Any, Mapping

from perfusion_view import grant as _grant
from perfusion_view import wiring as _wiring

MODULE_VERSION = "P10-02"

#: El dominio que este adaptador sirve, con el identificador que el registro de la capa de autoridad declara.
DOMAIN_ID = "perfusion"
#: La concesión que tendría que autorizarlo: la **vigente**, resuelta por la indirección del módulo de la concesión y
#: nunca por una constante de versión. El registro de la capa de autoridad fija este mismo identificador y se niega a
#: registrar un adaptador que nombre otro, de modo que una re-ligación que no mueva el pin del registro **falla
#: ruidosamente** en vez de dejar el adaptador atado a una versión superada.
GRANT_ID = _grant.LIVE_GRANT_ID
#: El campo que la autoridad escribiría, y los dos que la pantalla deriva de él.
FIELDS = _grant.DOMAIN
DERIVED_LABELS = _grant.DERIVED_LABELS
#: Las dos derivaciones ocultas del mismo número y los dos campos de la compuerta que el aislamiento restaura.
HIDDEN_DERIVATIONS = _wiring.HIDDEN_DERIVATIONS
GATE_STATE_FIELDS = _wiring.GATE_STATE_FIELDS

# -- las negativas, cada una con su nombre ------------------------------------------------------------------------
NO_VALUE = "THE_PERFUSION_WRITE_HAS_NO_USABLE_NUMBER"
NO_ARRIVAL = "THE_PERFUSION_WRITE_HAS_NO_ARRIVAL_ANCHOR_SO_THE_HYSTERESIS_BAND_CANNOT_BE_REPRODUCED"
NO_TURN_BEFORE = "THE_GATE_RESTORATION_HAS_NO_PRE_TURN_STATE"
NO_LEGACY_REFILL = "THE_GATE_RESTORATION_HAS_NO_PER_MINUTE_LEGACY_REFILL"
MULTI_MINUTE_TURN = "THE_GATE_RESTORATION_IS_NOT_DEFINED_FOR_A_TURN_THAT_CROSSED_MORE_THAN_ONE_MINUTE"
GATE_NOT_RESTORED = "THE_WRITE_LEFT_THE_MENTAL_STATUS_GATE_SOMEWHERE_THE_LEGACY_TRAJECTORY_WOULD_NOT"
REFUSALS = (NO_VALUE, NO_ARRIVAL, NO_TURN_BEFORE, NO_LEGACY_REFILL, MULTI_MINUTE_TURN, GATE_NOT_RESTORED)


class PerfusionWriteRefused(Exception):
    """Una escritura de este dominio que no se puede construir con lo que se le dio. Falla cerrado."""


def grant_permits(**run) -> tuple:
    """``(ok, reasons)`` de la concesión **de este dominio**, y de ninguna otra. Hoy siempre ``False``.

    La capa de autoridad no consulta aquí la concesión de presión ni la de norepinefrina: caer en la concesión de
    otro dominio es exactamente el ``silent_fallback_to_the_pressure_grant`` que la política de fallo de esta
    concesión prohíbe por su nombre.
    """
    ok, reasons = _grant.permits(case_id=run.get("case_id"), environment=run.get("environment"),
                                 family=run.get("family"), domain=tuple(run.get("domain") or FIELDS),
                                 snapshot_id=run.get("snapshot_id") or _grant.PERFUSION_SNAPSHOT_UNSET,
                                 lineage=run.get("lineage"))
    return bool(ok), [str(item) for item in reasons]


# == el aislamiento: un paso de la aritmética del propio motor, leída de él ========================================
#: PROCEDENCIA DECLARADA. La aritmética de la compuerta es de `family_engine._minute`, verbatim:
#:     f["perfusion_recovered_min"] = max(0, f.get("perfusion_recovered_min", 0) + (1 if _perfusion_is_recovered(state) else -1))
#:     if f["perfusion_recovered_min"] >= MENTAL_RECOVERY["delay_min"]: f["mental_recovered"] = True
#: No es una regla de esta capa, no se eligió aquí y no está validada clínicamente: se reproduce para poder calcular
#: **el valor que la trayectoria heredada habría dejado**, que es el único que la restauración puede poner.
GATE_ARITHMETIC_PROVENANCE = (
    "El contador y su umbral vienen de `family_engine._minute` y de `family_engine.MENTAL_RECOVERY`: un minuto que "
    "cumple la conjunción suma, uno que no la cumple resta, el contador no baja de cero y al llegar al retraso "
    "declarado fija la recuperación. No es una magnitud del núcleo común, no se eligió en esta etapa y no está "
    "validada clínicamente.")


def legacy_gate_step(before_gate: Mapping | None, *, recovered: bool) -> dict:
    """Un paso de la aritmética de la compuerta, desde el estado que tenía antes del minuto.

    Devuelve los dos campos que el motor habría dejado si el minuto hubiera leído el relleno **heredado**. El
    retraso se lee de ``family_engine.MENTAL_RECOVERY``; aquí no hay ningún número propio.
    """
    import family_engine
    delay = int(dict(family_engine.MENTAL_RECOVERY).get("delay_min"))
    data = dict(before_gate or {})
    counter = max(0, int(data.get("perfusion_recovered_min") or 0) + (1 if recovered else -1))
    # El motor **sólo** fija la recuperación a `True`, y nunca la escribe de vuelta: un caso que llega con el campo
    # sin poner lo conserva sin poner. Convertirlo en `False` sería escribir algo que el motor no escribe, y la
    # restauración dejaría el estado en un sitio donde la trayectoria heredada no lo habría dejado.
    step = {"perfusion_recovered_min": counter}
    # ...y un caso que llega SIN el campo lo conserva sin el campo: crear una clave que el motor no crea dejaría el
    # estado en un sitio donde la trayectoria heredada no lo habría dejado, que es justo lo que se mide.
    if counter >= delay:
        step["mental_recovered"] = True
    elif "mental_recovered" in data:
        step["mental_recovered"] = data.get("mental_recovered")
    return step


def legacy_gate_after_the_turn(turn_before: Mapping | None, *, legacy_refill: Any,
                               advanced_minutes: int) -> dict:
    """El estado de la compuerta que la trayectoria HEREDADA habría dejado al final de este turno.

    * ``advanced_minutes == 0`` (un turno que no movió el reloj, que es donde corre la re-aserción): la compuerta
      no se movió, así que lo que la trayectoria heredada habría dejado es lo que ya hay.
    * ``advanced_minutes == 1``: un paso de la aritmética del motor sobre la conjunción que el minuto **habría**
      evaluado, con el relleno heredado de ese minuto en lugar del que la autoridad escribió.
    * más de un minuto: **falla cerrado**. La restauración necesita el relleno heredado de cada minuto que el turno
      cruzó, y sin él no se puede afirmar qué habría dejado la trayectoria heredada. Inventarlo sería elegir.
    """
    state = dict(turn_before or {})
    if not state:
        raise PerfusionWriteRefused(NO_TURN_BEFORE)
    data = dict(state.get("family_state") or {})
    # Sólo los campos que el estado previo TIENE: materializar una clave ausente la crearía, y el motor no la crea.
    gate = {name: deepcopy(data[name]) for name in GATE_STATE_FIELDS if name in data}
    if int(advanced_minutes or 0) == 0:
        return gate
    if int(advanced_minutes) != 1:
        raise PerfusionWriteRefused(f"{MULTI_MINUTE_TURN}: {int(advanced_minutes)}")
    number = _wiring._number(legacy_refill)
    if number is None:
        raise PerfusionWriteRefused(NO_LEGACY_REFILL)
    recovered = _wiring.gate_verdict(dict(state.get("observable") or {}), refill=number)
    return legacy_gate_step(dict(state.get("family_state") or {}), recovered=recovered)


def gate_restoration_problems(prepared: Mapping | None, expected: Mapping | None) -> list:
    """Que el estado de la compuerta tras la escritura es **exactamente** el que se esperaba, campo por campo."""
    found = dict(dict(prepared or {}).get("family_state") or {})
    wanted = dict(expected or {})
    moved = [name for name in GATE_STATE_FIELDS if found.get(name) != wanted.get(name)]
    return [] if not moved else [f"{GATE_NOT_RESTORED}: {sorted(moved)} "
                                 f"({ {name: found.get(name) for name in moved} } frente a "
                                 f"{ {name: wanted.get(name) for name in moved} })"]


# == la escritura completa, que es lo que la transacción del turno aplica ==========================================
def restoration_problems(written: Mapping | None, *, turn_before: Mapping | None, legacy_refill: Any,
                         advanced_minutes: int = 0) -> list:
    """Toda razón por la que lo escrito dejó la compuerta **donde la trayectoria heredada no la habría dejado**.

    Es la comprobación que hace que «el aislamiento sólo puede restaurar» sea una medición y no una promesa: se
    recalcula el paso heredado desde el estado previo al turno y se compara campo por campo con lo que quedó
    escrito. Quien escribe no es quien juzga: la transacción llama a esto **después** de la escritura y **aborta**
    si devuelve algo.
    """
    expected = legacy_gate_after_the_turn(turn_before, legacy_refill=legacy_refill,
                                          advanced_minutes=advanced_minutes)
    return gate_restoration_problems(written, expected)


def complete_write(prepared: Mapping, *, point: Mapping, turn_before: Mapping | None = None,
                   legacy_refill: Any = None, advanced_minutes: int = 0) -> dict:
    """El estado que una escritura de este dominio deja: el número, sus dos palabras, sus dos derivaciones ocultas y
    la compuerta de consciencia **restaurada** a donde la trayectoria heredada la habría dejado.

    No muta lo que recibe: construye un estado nuevo. Cualquier cosa que no pueda construir con lo que se le dio
    levanta ``PerfusionWriteRefused`` y la transacción aborta sin escribir nada.
    """
    source = dict(deepcopy(dict(prepared)))
    number = _wiring.displayed(dict(point or {}).get(FIELDS[0]))
    if number is None:
        raise PerfusionWriteRefused(f"{NO_VALUE}: {dict(point or {}).get(FIELDS[0])!r}")
    family_state = dict(source.get("family_state") or {})
    arrival = dict(family_state.get("baseline") or {})
    if _wiring._number(arrival.get("crt")) is None:
        raise PerfusionWriteRefused(NO_ARRIVAL)
    observable = dict(source.get("observable") or {})
    labels = _wiring.coherent_labels(number, arrival) or {}
    observable[FIELDS[0]] = number
    for name in DERIVED_LABELS:
        if name in labels:
            observable[name] = labels[name]
    source["observable"] = observable
    hidden = dict(source.get("hidden") or {})
    if hidden:
        derived = _wiring.hidden_derivations(number, spo2=observable.get("spo2"),
                                             hemoglobin=family_state.get("hemoglobin"))
        for name in HIDDEN_DERIVATIONS:
            if name in derived:
                hidden[name] = derived[name]
        source["hidden"] = hidden
    expected = legacy_gate_after_the_turn(turn_before, legacy_refill=legacy_refill,
                                          advanced_minutes=advanced_minutes)
    # Sólo los campos que el paso heredado TIENE: un campo que la trayectoria heredada no habría puesto tampoco lo
    # pone la restauración, ni siquiera con valor nulo.
    source["family_state"] = {**family_state, **{name: deepcopy(expected[name])
                                                 for name in GATE_STATE_FIELDS if name in expected}}
    problems = gate_restoration_problems(source, expected)
    if problems:
        raise PerfusionWriteRefused("; ".join(problems))
    return source


# == lo que esta capa declara de sí misma ==========================================================================
#: La capa transitoria, con el mecanismo de destino que el punto 7 del mandato exige y su criterio de retiro.
TRANSITIONAL_LAYER: Mapping[str, str] = MappingProxyType({
    "layer": "la neutralidad de la compuerta de consciencia bajo autoridad del relleno capilar",
    "approved_by": "TR-4, mandato docente del 2026-12-29",
    "what_it_is": ("La neutralidad de la compuerta de consciencia es una solución transitoria de integración, no "
                   "una afirmación fisiológica definitiva."),
    "destination_mechanism": ("El destino es que perfusión y consciencia emerjan del estado fisiológico común "
                              "mediante sus respectivos mecanismos: el relleno sale del déficit de gasto y la "
                              "consciencia de su propio canal, y ninguno de los dos lee al otro."),
    "retirement_criterion": ("se retira cuando la consciencia que el encuentro muestra la produzca un mecanismo "
                             "del núcleo común y no la compuerta heredada: `observable_view."
                             "live_field_mapping_blockers()` vacío, una sola lectura declarada como la del "
                             "encuentro, y entonces `GATE_STATE_FIELDS` deja de tener lectores en el motor de "
                             "familias, comprobable por AST sobre `family_engine.py`"),
    "what_it_is_not": ("no es una decisión clínica sobre qué debe pasar con la compuerta: ésa es la condición de "
                       "activación FACULTY_DECISION_ON_THE_MENTAL_STATUS_GATE, y sigue sin tomarse"),
})


def what_this_adapter_does_not_do() -> tuple:
    return ("no activa la concesión: `grant_permits` devuelve `False` siempre, por las tres vías de la concesión",
            "no se registra solo: la ranura de la capa de autoridad está vacía por omisión",
            "no concede autoridad sobre la consciencia: restaura la compuerta a un paso de la aritmética del "
            "propio motor, y si no puede calcularlo falla cerrado",
            "no inventa el relleno heredado de un turno de más de un minuto: se niega por su nombre",
            "no edita `family_engine.py`, el lector, `clinical_core/` ni ningún registro sellado",
            "no elige ningún parámetro: el retraso, los cortes, la banda y las dos fórmulas ocultas vienen "
            "declarados del motor heredado")
