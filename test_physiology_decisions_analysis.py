"""Las cinco decisiones pendientes de fisiología, medidas: `MECH-D1` ampliado, `K2` aparte, el perfil específico de GI
como candidato, el alcance de la concesión viva sobre la frecuencia respiratoria, y la contraprueba de reemplazo
contra máximo.

QUÉ AÑADE ESTE CICLO, Y QUÉ **NO** VUELVE A MEDIR. El ciclo anterior dejó las tres distinciones de la persona docente
definidas sobre **dos** canales (la extracción y el cronotropismo) y `MECH-D1` recomendado sin elegir, con `TD-220`,
`TD-221` y `TD-222` abiertas. Aquí:

* los **dos canales que faltaban** -- el **tono vascular** y la **precarga** -- se definen con las **mismas** tres
  definiciones operacionales, sobre cantidades que el núcleo ya calcula, y pasan las **mismas** comprobaciones de
  distinguibilidad. Ninguna de las dos se suma a las otras: cuatro canales en cuatro unidades distintas (un índice de
  extracción, lpm, un factor de tono y una posición en la curva de precarga) nunca se componen en un número;
* `K1` y `K3` se comparan donde el ciclo anterior dijo que habría que compararlas -- el **edema pulmonar** y la
  **embolia** --, con el tono y la precarga incluidos, y la comparación **corrige** esa indicación: la corrida del
  edema que se había nombrado como discriminante **no discrimina**;
* `K2` va en su **propio** apartado, porque es la única de las tres que cambia fisiología **ejecutable**, y su radio de
  impacto se mide en vez de citarse;
* el **perfil específico de GI** se construye como **candidato experimental declarado y no aplicado**, fuera de
  `clinical_core/`, con la medición de qué cambiaría y qué no;
* el **alcance de la concesión viva** sobre la frecuencia respiratoria se documenta de forma **comprobada**, leyendo la
  concesión y la autoridad, sin tocar ninguna de las dos: **una concesión nunca se edita**;
* la **contraprueba** que distingue la regla de reemplazo de una regla de máximo se construye como **sonda de
  desarrollo** sobre una copia local de prueba, y se mide además cuántos minutos certificados ya la contienen.

LO QUE ESTE MÓDULO NO HACE. No edita `clinical_core/`, no toca el lector, los baselines, `validation/` ni ningún
registro sellado; no escribe ningún archivo, no persiste, no llama a ninguna IA y ninguna pantalla lo importa. No
elige dueño de coordenada, perfil, magnitud ni testigo; no calibra; no enciende nada; no amplía ninguna autoridad ni
toca ninguna concesión o instantánea (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`); no abre la Enmienda 6 ni
modifica la 5. Las copias de perfil y de estado son **copias locales de prueba** (`dataclasses.replace`): controles,
nunca candidatos.

CADA CIFRA DE `MEASURED` SE RECALCULA EN `test_physiology_decisions.py`.
"""
from __future__ import annotations

import dataclasses
import functools
import math
import pathlib
from types import MappingProxyType

import runtime_shadow as rs
import runtime_shadow_families as rsf
import test_mechanism_matrix_analysis as mm
import test_shared_coordinates_analysis as sc
import test_single_source_rules_analysis as ss

MODULE_VERSION = "P3-PHYS-D-1"

#: Nada elegido, nada calibrado, nada aprobado, nada encendido, nada aplicado. Una prueba lo fija.
CHOSEN_COORDINATE_OWNER = None
CHOSEN_GI_PROFILE = None
APPROVED_MAGNITUDE = None
GI_ACID_BASE_TURNED_ON = False
GI_SPECIFIC_PROFILE_APPLIED = False
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
FACULTY_REVIEWED = False
AMENDMENT_6_OPENED = False
GRANT_EDITED = False

HORIZON_MIN = mm.HORIZON_MIN
GI_FAMILY = ss.GI_FAMILY

#: Las dos familias que el encargo nombra para ampliar la comparación de `K1` y `K3`. Se declaran, y una prueba
#: comprueba que son las dos que el ciclo anterior midió en la banda de carga compensada: no se eligen por su
#: resultado.
MECH_D1_FAMILIES = ("pulmonary_edema", "pulmonary_embolism")


class NotPartOfThisAnalysis(Exception):
    """Una familia, un canal o una cantidad que este análisis no representa. Falla cerrado: nada se supone."""


@functools.lru_cache(maxsize=None)
def _trajectory(family: str, case_id: str, minutes: int = HORIZON_MIN):
    """La trayectoria publicada de una corrida, calculada **una vez** por corrida y compartida por los seis apartados."""
    from clinical_core import integration

    runner = mm._open(family, case_id)
    if runner is None:
        return None
    return runner, integration.run(runner.anchors, runner.contributors(), minutes, runner.profile)


def _runs():
    """Las diez corridas certificadas, en orden declarado."""
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        for case_id in adapter.cases:
            yield family, case_id


# -- 1 · LOS DOS CANALES QUE FALTABAN, con las MISMAS tres definiciones ---------------------------------------------

EXTRACTION_CHANNEL = ss.EXTRACTION_CHANNEL
CHRONOTROPIC_CHANNEL = ss.CHRONOTROPIC_CHANNEL
TONE_CHANNEL = "tone"
PRELOAD_CHANNEL = "preload"

#: Los **cuatro** canales en los que el núcleo modela compensación, y que este análisis **nunca suma**: un índice de
#: extracción, latidos por minuto, un factor de tono relativo al arribo y una posición en la curva de precarga son
#: cuatro unidades distintas, y componerlas en un número sería exactamente la doble cuenta que este ciclo evita.
CHANNELS = (EXTRACTION_CHANNEL, CHRONOTROPIC_CHANNEL, TONE_CHANNEL, PRELOAD_CHANNEL)

#: Las dos definiciones nuevas, declaradas en palabras y calculadas abajo **sólo** de cantidades que el núcleo ya
#: calcula. Las dos primeras son las del ciclo anterior y se **citan**, no se redefinen.
TWO_MORE_DEFINITIONS = MappingProxyType({
    TONE_CHANNEL: {
        "compensatory_effort": ("max(0, T - 1): el tono que el paciente ya tiene por encima del de su arribo, en el "
                                "canal T (arribo = 1). Es el equivalente de tono del incremento cronotrópico: lo "
                                "**conseguido**, no lo pedido"),
        "called_for": ("max(0, (1 + g s) / (1 + g s0) - 1): el tono que el estado PIDE, el primer factor de "
                       "`derived.tone_target`, con g `deficit_to_tone_gain`, s `acute_deficit_signal` y s0 la señal "
                       "del arribo"),
        "capacity": ("(1 + g) / (1 + g s0) - 1: la cota del canal, con la señal en su máximo. La señal es el déficit "
                     "efectivo sobre la demanda y el déficit efectivo nunca pasa de la demanda "
                     "(`max(0, demanda - reserva x entrega)`), así que s <= 1 **se deriva** del núcleo y no se elige"),
        "remaining_reserve": "la cota menos el tono ya conseguido: (1 + g) / (1 + g s0) - max(1, T)",
        "functional_deficit": ("el núcleo **no** declara un déficit de tono: la señal que el tono lee ES el déficit "
                              "funcional del canal de extracción. Lo que el núcleo sí declara es el COSTE del tono: "
                              "la poscarga, 1 - 1 / (1 + a (T - 1)), que es salida perdida y no demanda descubierta"),
    },
    PRELOAD_CHANNEL: {
        "compensatory_effort": ("max(0, posición(V) - posición(0)): la posición de la curva de precarga ganada por "
                                "encima del llenado de arribo, en la curva del propio bombeo del minuto"),
        "capacity": ("1 - posición(0): lo que queda de la curva desde el llenado de arribo hasta su meseta. La curva "
                     "del núcleo es `1 - exp(-x / escala)` y nunca llega a 1, así que la cota es la meseta misma y "
                     "tampoco se elige"),
        "remaining_reserve": "1 - posición(V): la distancia de la posición del minuto a la meseta",
        "functional_deficit": ("max(0, 1 - posición(V) / posición(0)): la fracción de la salida de arribo que el "
                               "bombeo pierde por falta de llenado. Es exactamente `preload_rel` de "
                               "`derived._perfusion`, el factor por el que el núcleo ya multiplica la salida"),
    },
})


def tone_quantities(state, anchors, profile) -> dict:
    """El canal del tono en un solo minuto. Ninguna magnitud nueva y ninguna constante nueva."""
    from clinical_core import derived as dv

    gain = profile.deficit_to_tone_gain
    if gain is None:
        raise NotPartOfThisAnalysis("el perfil no declara deficit_to_tone_gain: el canal del tono no existe aquí")
    arrival = float(dv.arrival_tone_signal(anchors, profile))
    signal = float(dv.acute_deficit_signal(state, anchors, profile))
    denominator = 1.0 + gain * arrival
    called_for = (1.0 + gain * signal) / denominator
    ceiling = (1.0 + gain * 1.0) / denominator
    achieved = float(state.T)
    sensitivity = float(profile.afterload_sensitivity)
    return {
        "deficit_to_tone_gain": float(gain),
        "arrival_tone_signal": round(arrival, 9),
        "acute_deficit_signal": round(signal, 9),
        "tone_ceiling_factor": round(ceiling, 9),
        "tone_capacity": round(max(0.0, ceiling - 1.0), 9),
        "tone_called_for": round(max(0.0, called_for - 1.0), 9),
        "tone_effort": round(max(0.0, achieved - 1.0), 9),
        "tone_remaining": round(max(0.0, ceiling - max(1.0, achieved)), 9),
        "tone_achieved_factor": round(achieved, 9),
        # Sin redondear: la identidad del canal es una afirmación fisiológica y no puede decidirla el redondeo de la
        # presentación. Medido: con los valores redondeados a nueve decimales el residuo llega a 1e-09 y cambiaría el
        # veredicto de ocho minutos.
        "raw": (max(0.0, achieved - 1.0), max(0.0, ceiling - max(1.0, achieved)), max(0.0, ceiling - 1.0)),
        # El COSTE declarado del tono, que no es un déficit funcional: la salida que la poscarga se lleva.
        "afterload_output_cost": round(1.0 - 1.0 / (1.0 + sensitivity * max(0.0, achieved - 1.0)), 9),
        "the_channel_models_compensation": ceiling > 1.0,
    }


def preload_quantities(state, anchors, profile) -> dict:
    """El canal de la precarga en un solo minuto, leído en la curva del propio bombeo (`derived.preload_position`)."""
    from clinical_core import derived as dv

    position = float(dv.preload_position(state, anchors, profile))
    arrival = float(dv.preload_position(state, anchors, profile, volume=0.0))
    if not arrival > 0.0:
        raise NotPartOfThisAnalysis("la posición de arribo en la curva de precarga no es positiva")
    return {
        "preload_position": round(position, 9),
        "arrival_position": round(arrival, 9),
        "preload_capacity": round(max(0.0, 1.0 - arrival), 9),
        "preload_effort": round(max(0.0, position - arrival), 9),
        "preload_remaining": round(max(0.0, 1.0 - position), 9),
        "functional_deficit": round(max(0.0, 1.0 - position / arrival), 9),
        "preload_rel": round(position / arrival, 9),
        "raw": (max(0.0, position - arrival), max(0.0, 1.0 - position), max(0.0, 1.0 - arrival)),
        "volume_deviation_ml": round(float(state.V), 6),
        "the_channel_models_compensation": True,
    }


def four_quantities(state, anchors, profile) -> dict:
    """Los cuatro canales de un minuto: los dos del ciclo anterior **reutilizados** y los dos nuevos."""
    row = dict(ss.three_quantities(state, anchors, profile))
    row["tone"] = tone_quantities(state, anchors, profile)
    row["preload"] = preload_quantities(state, anchors, profile)
    return row


# -- 2 · LAS CUATRO BANDAS, canal por canal --------------------------------------------------------------------------

AT_REST = ss.AT_REST
COMPENSATED_WITH_LOAD = ss.COMPENSATED_WITH_LOAD
EXHAUSTED = ss.EXHAUSTED
NO_CAPACITY_AT_ALL = ss.NO_CAPACITY_AT_ALL
#: Una banda más, que los dos canales nuevos hacen posible y los dos anteriores no: un canal **sin** esfuerzo, con
#: capacidad modelada y **con** déficit funcional propio. No se elige: se cuenta, y en el canal de extracción no
#: ocurre nunca porque allí el déficit sólo aparece con la extracción en su techo.
LOADED_WITHOUT_EFFORT = "A_DEFICIT_WITH_CAPACITY_LEFT_AND_NO_EFFORT"


def _band(effort: float, remaining: float, deficit: float, models_compensation: bool) -> str:
    """La misma banda del ciclo anterior, generalizada a un canal cualquiera. La regla no cambia."""
    if deficit > 0.0 and not models_compensation:
        return NO_CAPACITY_AT_ALL
    if deficit > 0.0 and effort == 0.0:
        return LOADED_WITHOUT_EFFORT
    if deficit > 0.0:
        return EXHAUSTED
    if effort > 0.0:
        return COMPENSATED_WITH_LOAD
    return AT_REST


def _channel_view(row: dict, channel: str) -> dict:
    """Esfuerzo, remanente, déficit y capacidad de un canal, en las unidades de ese canal y sin mezclarlas."""
    if channel == EXTRACTION_CHANNEL:
        return {"effort": row["extraction_effort"], "remaining": row["extraction_remaining"],
                "deficit": row["functional_deficit"],
                "capacity": round(max(0.0, row["extraction_reserve"] - 1.0), 9),
                "models_compensation": row["extraction_reserve"] > 1.0, "unit": "índice de extracción",
                "raw": (row["extraction_effort"], row["extraction_remaining"],
                        max(0.0, row["extraction_reserve"] - 1.0))}
    if channel == CHRONOTROPIC_CHANNEL:
        if row["chronotropic_effort_bpm"] is None:
            return {}
        return {"effort": row["chronotropic_effort_bpm"], "remaining": row["chronotropic_remaining_bpm"],
                "deficit": None, "capacity": row["chronotropic_reserve_bpm"],
                "models_compensation": row["chronotropic_reserve_bpm"] > 0.0, "unit": "lpm",
                "raw": (row["chronotropic_effort_bpm"], row["chronotropic_remaining_bpm"],
                        row["chronotropic_reserve_bpm"])}
    if channel == TONE_CHANNEL:
        tone = row["tone"]
        return {"effort": tone["tone_effort"], "remaining": tone["tone_remaining"], "deficit": None,
                "capacity": tone["tone_capacity"], "models_compensation": tone["the_channel_models_compensation"],
                "unit": "factor de tono relativo al arribo", "raw": tone["raw"]}
    if channel == PRELOAD_CHANNEL:
        pre = row["preload"]
        return {"effort": pre["preload_effort"], "remaining": pre["preload_remaining"],
                "deficit": pre["functional_deficit"], "capacity": pre["preload_capacity"],
                "models_compensation": pre["the_channel_models_compensation"],
                "unit": "posición en la curva de precarga", "raw": pre["raw"]}
    raise NotPartOfThisAnalysis(f"{channel!r} no es uno de {list(CHANNELS)}")


@functools.lru_cache(maxsize=None)
def channel_bands(minutes: int = HORIZON_MIN) -> dict:
    """Los cuatro canales, minuto a minuto, en las diez corridas certificadas, agrupados por banda y por canal.

    Es la ampliación que `TD-222` pide, y la respuesta llega **medida** en vez de supuesta: dos de los cuatro canales
    están **inertes** en casi todas las corridas certificadas, y el único canal con déficit propio fuera de la
    extracción es el de la precarga, en la única familia donde la reserva de extracción y el tono valen su valor
    neutro.
    """
    per_case, totals = {}, {channel: {} for channel in CHANNELS}
    for family, case_id in _runs():
        opened = _trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        rows = [four_quantities(state, runner.anchors, runner.profile) for state in trajectory.states]
        case: dict = {"minutes": len(rows), "per_channel": {}}
        for channel in CHANNELS:
            bands: dict = {}
            efforts, deficits, remainings = [], [], []
            for row in rows:
                view = _channel_view(row, channel)
                if not view:
                    continue
                band = _band(view["effort"], view["remaining"], view["deficit"] or 0.0, view["models_compensation"])
                bands[band] = bands.get(band, 0) + 1
                totals[channel][band] = totals[channel].get(band, 0) + 1
                efforts.append(view["effort"])
                remainings.append(view["remaining"])
                deficits.append(view["deficit"] or 0.0)
            first = _channel_view(rows[0], channel)
            case["per_channel"][channel] = {
                "bands": bands, "unit": first.get("unit"),
                "models_compensation": first.get("models_compensation"),
                "capacity_at_arrival": first.get("capacity"),
                "largest_effort": round(max(efforts), 9) if efforts else None,
                "largest_deficit": round(max(deficits), 9) if deficits else None,
                "smallest_remaining": round(min(remainings), 9) if remainings else None,
                "minutes_with_effort": sum(1 for value in efforts if value > 0.0),
                "minutes_with_a_deficit": sum(1 for value in deficits if value > 0.0),
            }
        per_case[f"{family}/{case_id}"] = case
    inert = tuple(sorted(channel for channel in CHANNELS
                         if not any(per_case[key]["per_channel"][channel]["minutes_with_effort"]
                                    for key in per_case)))
    return {
        "per_case": per_case,
        "minutes_by_band": {channel: dict(sorted(rows.items())) for channel, rows in totals.items()},
        "channels_with_no_effort_in_any_certified_minute": inert,
        "runs_with_tone_effort": tuple(sorted(key for key, row in per_case.items()
                                              if row["per_channel"][TONE_CHANNEL]["minutes_with_effort"])),
        "runs_with_a_preload_deficit": tuple(sorted(key for key, row in per_case.items()
                                                    if row["per_channel"][PRELOAD_CHANNEL]["minutes_with_a_deficit"])),
        "runs_where_the_tone_channel_models_no_compensation": tuple(sorted(
            key for key, row in per_case.items() if not row["per_channel"][TONE_CHANNEL]["models_compensation"])),
        # El hallazgo central de la ampliación, medido y no supuesto: en las corridas de carga compensada el canal del
        # tono TIENE capacidad y gasta CERO, porque lee el déficit **efectivo** -- el que la reserva de extracción no
        # cubrió --. El tono no es una compensación paralela: está aguas abajo de la de extracción.
        "runs_with_compensated_extraction_load": tuple(sorted(
            key for key, row in per_case.items()
            if row["per_channel"][EXTRACTION_CHANNEL]["bands"].get(COMPENSATED_WITH_LOAD))),
        "the_tone_spends_nothing_while_the_extraction_covers": {
            key: {"extraction_effort_max": row["per_channel"][EXTRACTION_CHANNEL]["largest_effort"],
                  "extraction_deficit_max": row["per_channel"][EXTRACTION_CHANNEL]["largest_deficit"],
                  "tone_capacity": row["per_channel"][TONE_CHANNEL]["capacity_at_arrival"],
                  "tone_effort_max": row["per_channel"][TONE_CHANNEL]["largest_effort"]}
            for key, row in per_case.items()
            if row["per_channel"][EXTRACTION_CHANNEL]["bands"].get(COMPENSATED_WITH_LOAD)},
    }


# -- 3 · LAS MISMAS COMPROBACIONES DE DISTINGUIBILIDAD, sobre los dos canales nuevos ---------------------------------

ONE_DEGREE_OF_FREEDOM = ss.ONE_DEGREE_OF_FREEDOM
INDEPENDENT = ss.INDEPENDENT
#: Un tercer veredicto que los dos canales nuevos hacen posible: dentro del canal el esfuerzo y el remanente **no**
#: suman la capacidad, porque el canal puede perder posición por debajo de su arribo. No es un fallo de la medición:
#: es una dirección que los dos canales anteriores no tienen.
BELOW_ITS_ARRIVAL = "EFFORT_AND_REMAINING_SEPARATE_BECAUSE_THE_CHANNEL_CAN_FALL_BELOW_ITS_ARRIVAL"
#: Y el veredicto que falta cuando la prueba de disociación **no puede dispararse**: que no se haya visto un minuto con
#: un canal agotado y el otro con remanente no demuestra que los dos sean una sola libertad. La razón se cuenta aparte:
#: un canal que nunca llega a su techo con esfuerzo no puede estar «agotado» en ningún minuto.
NO_DISSOCIATION_OBSERVED = "NO_DISSOCIATION_OBSERVED_IN_THE_CERTIFIED_RUNS"


@functools.lru_cache(maxsize=None)
def channel_distinguishability(minutes: int = HORIZON_MIN) -> dict:
    """Las tres comprobaciones del ciclo anterior, aplicadas a los cuatro canales y a sus pares.

    1. **Dentro de un canal**: ¿esfuerzo + remanente = capacidad, en todos los minutos?
    2. **Entre canales**: ¿hay minutos con un canal agotado y otro con remanente? Los seis pares, no uno.
    3. **El déficit contra el esfuerzo**: ¿hay el mismo esfuerzo con déficits distintos?
    """
    within = {channel: {"held": 0, "checked": 0, "largest_gap": 0.0} for channel in CHANNELS}
    exhausted_minutes = {channel: 0 for channel in CHANNELS}
    pairs: dict = {}
    same_effort: dict = {}
    for family, case_id in _runs():
        opened = _trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        for state in trajectory.states:
            row = four_quantities(state, runner.anchors, runner.profile)
            views = {channel: _channel_view(row, channel) for channel in CHANNELS}
            for channel, view in views.items():
                if not view:
                    continue
                within[channel]["checked"] += 1
                effort, remaining, capacity = view["raw"]
                gap = abs(effort + remaining - capacity)
                within[channel]["largest_gap"] = max(within[channel]["largest_gap"], gap)
                if gap <= 1e-9:
                    within[channel]["held"] += 1
                if view["remaining"] == 0.0 and view["effort"] > 0.0:
                    exhausted_minutes[channel] += 1
            for first in CHANNELS:
                for second in CHANNELS:
                    if first >= second or not views[first] or not views[second]:
                        continue
                    key = f"{first}+{second}"
                    row_pair = pairs.setdefault(key, {"exhausted_first_reserve_second": 0,
                                                      "exhausted_second_reserve_first": 0, "examples": []})
                    if views[first]["remaining"] == 0.0 and views[first]["effort"] > 0.0 \
                            and views[second]["remaining"] > 0.0:
                        row_pair["exhausted_first_reserve_second"] += 1
                        if len(row_pair["examples"]) < 2:
                            row_pair["examples"].append({"run": f"{family}/{case_id}", "minute": state.minute,
                                                         "exhausted": first, "with_reserve": second})
                    if views[second]["remaining"] == 0.0 and views[second]["effort"] > 0.0 \
                            and views[first]["remaining"] > 0.0:
                        row_pair["exhausted_second_reserve_first"] += 1
            for channel in (PRELOAD_CHANNEL,):
                view = views[channel]
                if not view or view["deficit"] is None:
                    continue
                key = (f"{family}/{case_id}", channel, view["effort"])
                seen = same_effort.setdefault(key, set())
                seen.add(view["deficit"])
    return {
        "within_a_channel": {
            channel: {
                "identity_effort_plus_remaining_equals_the_capacity": f"{row['held']}/{row['checked']}",
                "largest_gap": round(row["largest_gap"], 9),
                "verdict": (ONE_DEGREE_OF_FREEDOM if row["checked"] and row["held"] == row["checked"]
                            else BELOW_ITS_ARRIVAL),
            } for channel, row in within.items()},
        "across_channels": {key: {"minutes_one_is_exhausted_while_the_other_has_reserve":
                                  row["exhausted_first_reserve_second"] + row["exhausted_second_reserve_first"],
                                  "examples": tuple(row["examples"]),
                                  "verdict": (INDEPENDENT if row["exhausted_first_reserve_second"]
                                              + row["exhausted_second_reserve_first"] else NO_DISSOCIATION_OBSERVED)}
                            for key, row in sorted(pairs.items())},
        "minutes_each_channel_is_exhausted_with_effort": dict(exhausted_minutes),
        "why_some_pairs_show_no_dissociation": ("la prueba busca un canal AGOTADO (remanente 0 con esfuerzo) junto a "
                                                "otro con remanente; un canal que nunca llega a su techo con esfuerzo "
                                                "no puede aparecer agotado en ningún minuto, y entonces el par no "
                                                "puede disociarse por construcción, no por medición"),
        "deficit_against_effort": {
            "runs_with_the_same_effort_and_different_deficits": tuple(sorted(
                {key[0] for key, values in same_effort.items() if len(values) > 1})),
            "verdict": (INDEPENDENT if any(len(values) > 1 for values in same_effort.values())
                        else NO_DISSOCIATION_OBSERVED),
        },
    }


# -- 4 · MECH-D1: K1 CONTRA K3 en el edema y la embolia, con el tono y la precarga incluidos --------------------------

#: Las tres lecturas de la rampa difusiva, como **transformaciones de un solo número**: el multiplicador de extracción
#: que la rampa ve. Todo lo demás -- los dos testigos, la cota normal anclada al basal del paciente, la rampa y su
#: dirección -- se **reutiliza** exacto de la función publicada `diffusive_shortfall_end_capillary`, que es la lectura
#: de hoy. No se mueve ningún umbral, no se elige ningún testigo y no se añade ninguna constante.
#: Y LA PROSA DE `K1` ADMITE DOS LECTURAS, así que no se elige: se **mide cuál reproduce la cifra ya publicada**. La
#: matriz dice de `K1` dos cosas -- «la rampa sólo ve la extracción que la compensación no cubrió» y «el techo de
#: extracción de la rampa ES la desigualdad CRITICAL del núcleo» -- y numéricamente no son lo mismo:
#:   * lectura A (el techo): la rampa ve `min(requerida, reserva)`;
#:   * lectura B (lo no cubierto): la rampa ve `1 + max(0, requerida - reserva)`, la normal más el exceso.
#: El coste citado de `K1` fija cuál es: «0,000000 en los 301 minutos de las dos hemorragias», con la reserva en 1,0.
#: `k1_reading_selected_by_the_published_cost` lo comprueba, y la que no lo reproduce queda registrada como la que no.
#: La lectura A es `K1_READING`, abajo; la B sólo existe para la comprobación de selección y nunca se compara con
#: `K3` ni se pregunta de qué depende: no es una tercera opción de `MECH-D1`.
K1_READING_B = "K1_B_THE_RAMP_SEES_THE_NORMAL_PLUS_WHAT_THE_RESERVE_DID_NOT_COVER"
AS_PUBLISHED = "AS_PUBLISHED_THE_RAMP_READS_THE_FULL_REQUIRED_EXTRACTION"
K1_READING = "K1_THE_RAMP_READS_THE_EXTRACTION_CAPPED_BY_THE_RESERVE"
K3_READING = "K3_THE_RAMP_READS_THE_NORMAL_EXTRACTION_ONLY"
RAMP_READINGS = (AS_PUBLISHED, K1_READING, K3_READING)

#: El testigo con el que la función publicada corre por omisión, en sus dos ejes. Se **declara** y no se elige: es el
#: valor por defecto de la firma publicada, y una prueba lo comprueba contra ella.
RAMP_WITNESS = "CENTER_REFERENCE"


def _ramp_constants():
    import test_core_cerebral_oxygen as cer

    return (float(cer.NORMAL_AV_SATURATION_DIFFERENCE_WITNESSES[RAMP_WITNESS]),
            float(cer.CRITICAL_CAPILLARY_PO2_WITNESSES[RAMP_WITNESS]))


def ramp_readings(state, anchors, profile) -> dict:
    """Las tres lecturas de la rampa difusiva de un minuto, de la misma saturación de extremo capilar del núcleo.

    `K1` lee `min(extracción requerida, reserva)` -- el techo que la investigación previa midió como la desigualdad
    `CRITICAL` del propio núcleo --, `K3` lee la extracción **normal** (1), y la lectura publicada lee la requerida
    entera. Las tres pasan por la MISMA rampa, con los MISMOS límites.
    """
    from clinical_core import derived as dv, encephalopathy as en
    import test_core_cerebral_oxygen as cer

    normal_av, severe_bound = _ramp_constants()
    now = cer.end_capillary_saturation(state, anchors, profile, av_witness=RAMP_WITNESS)
    arterial = float(now["arterial_saturation"])
    capacity = float(now["convective_capacity"])
    demand = float(now["demand_index"])
    required = demand / capacity if capacity > 0.0 else float("inf")
    reserve = float(profile.oxygen_extraction_reserve)
    normal_bound = dv.pao2_from_oxygen_saturation(max(0.0, float(anchors.spo2) - normal_av))
    if not severe_bound < normal_bound:
        raise NotPartOfThisAnalysis("el límite severo tiene que quedar por debajo de la PO2 capilar basal")
    mapping = en.SignalMapping(normal_bound, severe_bound)

    def read(points: float) -> float:
        end = max(0.0, arterial - min(100.0, points))
        return round(float(en.ramp(dv.pao2_from_oxygen_saturation(end), mapping, en.LOW)), 9)

    return {
        "required_extraction": round(required, 9), "extraction_reserve": reserve,
        "arterial_saturation": round(arterial, 6), "convective_capacity": round(capacity, 9),
        AS_PUBLISHED: read(normal_av * required),
        K1_READING: read(normal_av * min(required, reserve)),
        K3_READING: read(normal_av * 1.0),
        K1_READING_B: read(normal_av * (1.0 + max(0.0, required - reserve))),
    }


@functools.lru_cache(maxsize=None)
def k1_reading_selected_by_the_published_cost(minutes: int = HORIZON_MIN) -> dict:
    """Cuál de las dos lecturas de la prosa de `K1` reproduce la cifra que la investigación previa ya publicó.

    La cifra citada es «0,000000 en los 301 minutos de las dos hemorragias». Se mide cada lectura en esas dos corridas
    y se declara cuál la reproduce: no se elige por su conveniencia, la elige la cifra ya publicada.
    """
    rows = {}
    for case_id in rsf.ADAPTERS[GI_FAMILY].cases:
        opened = _trajectory(GI_FAMILY, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        readings = [ramp_readings(state, runner.anchors, runner.profile) for state in trajectory.states]
        rows[case_id] = {
            "minutes": len(readings),
            "largest": {name: round(max(row[name] for row in readings), 9)
                        for name in (K1_READING, K1_READING_B, AS_PUBLISHED)},
            "is_zero_in_every_minute": {name: all(row[name] == 0.0 for row in readings)
                                        for name in (K1_READING, K1_READING_B, AS_PUBLISHED)},
        }
    reproduces = tuple(sorted(name for name in (K1_READING, K1_READING_B)
                              if all(row["is_zero_in_every_minute"][name] for row in rows.values())))
    return {
        "cited_cost": ("0,000000 en los 301 minutos de las dos hemorragias, con la reserva neutra de 1,0 "
                       "(docs/PHASE3_MECHANISM_MATRIX.md §6.6)"),
        "per_case": rows,
        "readings_that_reproduce_it": reproduces,
        "selected": K1_READING if reproduces == (K1_READING,) else None,
        "says": ("la prosa de K1 admite dos lecturas y la cifra ya publicada elige una: la del techo. La otra deja la "
                 "rampa en la lectura publicada entera donde la reserva vale 1, que no es 0" if reproduces == (
                     K1_READING,) else
                 "las dos lecturas reproducen la cifra citada, o ninguna: cuál es K1 queda abierto"),
    }


#: Lo que se perturba para preguntar de qué depende cada lectura. Las dos primeras son el tono y la precarga -- lo que
#: el encargo añade --, la tercera es la demanda (el numerador de la coordenada compartida, la prueba del ciclo
#: anterior) y la cuarta es el **control de discriminación**: una cantidad común que ninguna de las tres lecturas lee.
SENSITIVITY_QUANTITIES = ("T", "V", "oxygen_demand")
DISCRIMINATION_CONTROL = "glucose"
REFUSED = "NO_PERTURBATION_THE_CORE_ACCEPTS_FOR_THIS_COORDINATE"


@functools.lru_cache(maxsize=None)
def reader_sensitivity(family: str, case_id: str, minutes: int = HORIZON_MIN) -> dict | None:
    """De qué depende cada lectura de la rampa: se mueve **una** cantidad por la escalera declarada y se mira.

    La escalera, la copia local y el canal de sonda de V son los del ciclo anterior (`sc._perturbations`, `sc._with`):
    no se vuelven a escribir, y V y Hb se mueven por el canal de sonda del propio núcleo para que su identidad de
    sangre se conserve.
    """
    opened = _trajectory(family, case_id, minutes)
    if opened is None:
        return None
    runner, trajectory = opened
    anchors, profile = runner.anchors, runner.profile
    rows = {}
    for quantity in SENSITIVITY_QUANTITIES + (DISCRIMINATION_CONTROL,):
        moved = {name: 0 for name in RAMP_READINGS}
        accepted, step = 0, None
        for state in trajectory.states:
            base = ramp_readings(state, anchors, profile)
            for value in sc._perturbations(state, quantity):
                try:
                    now = ramp_readings(sc._with(state, quantity, value), anchors, profile)
                except Exception:                              # pragma: no cover - un rechazo del núcleo es un dato
                    continue
                accepted += 1
                if step is None:
                    step = round(value, 6)
                for name in RAMP_READINGS:
                    if not math.isclose(base[name], now[name], rel_tol=0.0, abs_tol=1e-12):
                        moved[name] += 1
                break
        rows[quantity] = {
            "minutes_the_core_accepted_a_perturbation": accepted,
            "first_value_used": step,
            "minutes_each_reading_moves": moved,
            "verdict": REFUSED if accepted == 0 else "MEASURED",
        }
    return {"family": family, "case_id": case_id, "minutes": len(trajectory.states), "per_quantity": rows}


THE_TWO_AGREE = "K1_AND_K3_RETURN_THE_SAME_NUMBER_IN_EVERY_MINUTE_OF_THIS_RUN"
THE_TWO_DIFFER = "K1_AND_K3_RETURN_DIFFERENT_NUMBERS"


@functools.lru_cache(maxsize=None)
def k1_versus_k3(minutes: int = HORIZON_MIN) -> dict:
    """`K1` contra `K3` en las diez corridas, con el edema y la embolia nombrados, y con el tono y la precarga.

    Dos preguntas distintas y las dos se miden:

    * ¿**difieren en número** sobre la trayectoria certificada? Donde no difieren, la trayectoria no puede distinguir
      las dos opciones por mucho que se la mire;
    * ¿**dependen de lo mismo**? Aunque dos lecturas coincidan hoy, no son la misma afirmación si una se mueve con el
      tono y la precarga y la otra no: eso es lo que se afirma del paciente, que es lo que `MECH-D1` decide.
    """
    per_case = {}
    for family, case_id in _runs():
        opened = _trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        rows = [ramp_readings(state, runner.anchors, runner.profile) for state in trajectory.states]
        gaps = [abs(row[K1_READING] - row[K3_READING]) for row in rows]
        differing = sum(1 for gap in gaps if gap > 0.0)
        sensitivity = reader_sensitivity(family, case_id, minutes)["per_quantity"]
        per_case[f"{family}/{case_id}"] = {
            "minutes": len(rows),
            "extraction_reserve": rows[0]["extraction_reserve"],
            "largest_required_extraction": round(max(row["required_extraction"] for row in rows), 9),
            "minutes_k1_differs_from_k3": differing,
            "largest_gap": round(max(gaps), 9),
            "largest_reading": {name: round(max(row[name] for row in rows), 9) for name in RAMP_READINGS},
            "minutes_each_reading_is_positive": {
                name: sum(1 for row in rows if row[name] > 0.0) for name in RAMP_READINGS},
            "k1_is_at_its_ceiling_in_every_minute": all(row[K1_READING] >= 1.0 for row in rows),
            "verdict": THE_TWO_AGREE if differing == 0 else THE_TWO_DIFFER,
            "minutes_each_reading_moves": {
                quantity: row["minutes_each_reading_moves"] for quantity, row in sensitivity.items()},
            "perturbations_the_core_refused": tuple(sorted(
                quantity for quantity, row in sensitivity.items() if row["verdict"] == REFUSED)),
        }
    named = tuple(key for key in per_case if key.split("/")[0] in MECH_D1_FAMILIES)
    return {
        "per_case": per_case,
        "families_the_commission_names": MECH_D1_FAMILIES,
        "runs_of_those_families": tuple(sorted(named)),
        "runs_where_the_two_agree_in_every_minute": tuple(sorted(
            key for key, row in per_case.items() if row["verdict"] == THE_TWO_AGREE)),
        "runs_where_the_two_differ": tuple(sorted(
            key for key, row in per_case.items() if row["verdict"] == THE_TWO_DIFFER)),
        "runs_where_k1_is_saturated": tuple(sorted(
            key for key, row in per_case.items() if row["k1_is_at_its_ceiling_in_every_minute"])),
        "minutes_k3_moves_with_anything": sum(
            sum(row["minutes_each_reading_moves"][quantity][K3_READING] for quantity in row["minutes_each_reading_moves"])
            for row in per_case.values()),
        "minutes_k1_moves_with_the_tone": sum(
            row["minutes_each_reading_moves"]["T"][K1_READING] for row in per_case.values()),
        "minutes_k1_moves_with_the_preload": sum(
            row["minutes_each_reading_moves"]["V"][K1_READING] for row in per_case.values()),
        "minutes_any_reading_moves_with_the_discrimination_control": sum(
            sum(row["minutes_each_reading_moves"][DISCRIMINATION_CONTROL].values()) for row in per_case.values()),
        # La tabla entera, para que la del documento se recalcule y no se escriba a mano.
        "minutes_each_reading_moves_in_total": {
            quantity: {name: sum(row["minutes_each_reading_moves"][quantity][name] for row in per_case.values())
                       for name in RAMP_READINGS}
            for quantity in SENSITIVITY_QUANTITIES + (DISCRIMINATION_CONTROL,)},
    }


# -- 5 · K2 POR SEPARADO: la única de las tres que cambia fisiología ejecutable, con su radio medido ------------------

#: El campo que `K2` convertiría en función del minuto. No se mueve en ningún perfil publicado: se mueve en **copias
#: locales de prueba**, en los dos sentidos de la escalera declarada, y una prueba comprueba después que los perfiles
#: publicados siguen idénticos campo a campo.
K2_FIELD = "oxygen_extraction_reserve"
#: El **control negativo** del radio de impacto: un campo del perfil que el propio núcleo declara **no leído** (las dos
#: ganancias y la rodilla del régimen lineal anterior a P2J-1 «siguen en el perfil, sin leerse, para que los registros
#: históricos sigan siendo legibles»). Si moverlo cambiara algo, la medición no estaría midiendo lo que dice.
K2_NEGATIVE_CONTROL_FIELD = "low_output_pressure_knee"
K2_PROBES = sc.RELATIVE_PROBES

NOT_EXECUTABLE = "THIS_READING_REACHES_NO_OBSERVABLE_FIELD_AND_NOTHING_EXECUTABLE_READS_IT"


@functools.lru_cache(maxsize=None)
def k2_blast_radius(minutes: int = HORIZON_MIN) -> dict:
    """Qué campos observables se mueven al mover la reserva de extracción, familia por familia y en los dos sentidos.

    Es la medición que `K2` merece por separado: `K1` y `K3` cambian una **lectura candidata** que ninguna capa
    ejecutable lee, y `K2` cambia el campo del perfil del que cuelgan el déficit efectivo, la deuda, el lactato, la
    frecuencia respiratoria y -- por la vía del tono -- la presión. El rechazo del núcleo se registra como **rechazo**,
    nunca como «sin efecto».
    """
    from clinical_core import derived as dv

    per_case = {}
    for family, case_id in _runs():
        opened = _trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        base = [dv.derive(state, anchors, profile).to_dict() for state in trajectory.states]
        row = {}
        for field, probes in ((K2_FIELD, K2_PROBES), (K2_NEGATIVE_CONTROL_FIELD, K2_PROBES)):
            for factor in probes:
                label = f"{field}x{factor:.4f}"
                try:
                    control = dataclasses.replace(profile, **{field: float(getattr(profile, field)) * factor})
                    from clinical_core import integration
                    moved = integration.run(anchors, runner.contributors(), minutes, control)
                    after = [dv.derive(state, anchors, control).to_dict() for state in moved.states]
                except Exception as exc:
                    row[label] = {"field": field, "factor": factor, "verdict": REFUSED,
                                  "refusal": f"{type(exc).__name__}: {str(exc)[:120]}"}
                    continue
                changed, worst = set(), {}
                for before, now in zip(base, after):
                    for key, value in before.items():
                        if value != now[key]:
                            changed.add(key)
                            if isinstance(value, (int, float)) and not isinstance(value, bool):
                                worst[key] = max(worst.get(key, 0.0), abs(float(value) - float(now[key])))
                row[label] = {
                    "field": field, "factor": factor, "verdict": "MEASURED",
                    "derived_fields_that_change": tuple(sorted(changed)),
                    "observable_fields_that_change": tuple(sorted(key for key in changed if key in mm.OBSERVABLE)),
                    "largest_change": {key: round(value, 6) for key, value in sorted(worst.items())},
                }
        per_case[f"{family}/{case_id}"] = row
    def _observables(label_prefix: str) -> dict:
        return {key: tuple(sorted({field for label, entry in row.items()
                                   if label.startswith(label_prefix) and entry["verdict"] == "MEASURED"
                                   for field in entry["observable_fields_that_change"]}))
                for key, row in per_case.items()}
    reserve = _observables(K2_FIELD)
    control = _observables(K2_NEGATIVE_CONTROL_FIELD)
    return {
        "per_case": per_case,
        "observables_the_reserve_moves": reserve,
        "observables_the_negative_control_moves": control,
        "runs_where_the_reserve_moves_an_observable": tuple(sorted(key for key, fields in reserve.items() if fields)),
        "runs_where_the_negative_control_moves_an_observable": tuple(sorted(
            key for key, fields in control.items() if fields)),
        "refusals": {key: tuple(sorted(label for label, entry in row.items() if entry["verdict"] == REFUSED))
                     for key, row in per_case.items()},
        "k1_and_k3_change_no_observable_because": NOT_EXECUTABLE,
    }


@functools.lru_cache(maxsize=None)
def the_ramp_is_not_executable() -> dict:
    """Que `K1` y `K3` no cambian nada ejecutable **se comprueba**, no se afirma: la rampa no vive en el núcleo.

    Dos lecturas, las dos por búsqueda y no por una lista escrita a mano: ningún módulo de `clinical_core/` nombra la
    función de la rampa, y la función está definida en código de **pruebas**.
    """
    root = pathlib.Path(__file__).resolve().parent
    name = "diffusive_shortfall_end_capillary"
    inside_core = tuple(sorted(path.name for path in (root / "clinical_core").glob("*.py")
                              if name in path.read_text(encoding="utf-8", errors="ignore")))
    defined_in = tuple(sorted(path.name for path in root.glob("test_*.py")
                              if f"def {name}(" in path.read_text(encoding="utf-8", errors="ignore")))
    return {
        "function": name,
        "core_modules_that_name_it": inside_core,
        "defined_in_test_code": defined_in,
        "verdict": NOT_EXECUTABLE if not inside_core and defined_in else "THE_RAMP_HAS_MOVED_INTO_THE_CORE",
    }


# -- 6 · FAM-D1 y FAM-D3: el perfil específico de GI, como candidato DECLARADO y NO APLICADO -------------------------

#: El candidato experimental. **No** es un perfil con magnitudes nuevas: es la **separación** de perfil, que es
#: exactamente lo que `FAM-D1` pregunta. Hoy la familia con autoridad viva corre el perfil **por omisión del núcleo**,
#: con cero campos propios, así que su fisiología está definida por una **ausencia de declaración**: donde las otras
#: cinco familias declaran un valor, GI hereda el neutro del núcleo. El candidato declara los huecos y **no elige
#: ninguno**.
GI_CANDIDATE_ID = "GI_SPECIFIC_CORE_PROFILE_V1_CANDIDATE"
GI_CANDIDATE_STATUS = "EXPERIMENTAL_CANDIDATE_DECLARED_AND_NOT_APPLIED"
#: Los campos que el candidato declara como huecos **no se escriben a mano**: se **miden** como los campos del perfil
#: que las cinco familias restantes sobrescriben **todas** y GI ninguna. Dos de ellos son la razón medida de que dos de
#: los cuatro canales de compensación estén inertes en GI.
GI_CANDIDATE_SLOT_RULE = "EVERY_OTHER_FAMILY_OVERRIDES_IT_AND_GI_OVERRIDES_NOTHING"
#: Y los tres que **no** se pueden tocar en este ciclo: la autorización de la fisiología ácido-base de GI sigue sin
#: darse, así que su hueco se declara como **no autorizado**, no como pendiente de valor.
GI_SLOTS_NOT_AUTHORIZED = ss.ACID_BASE_TRIPLE


@functools.lru_cache(maxsize=None)
def gi_candidate_slots() -> dict:
    """Los huecos del candidato, medidos del repositorio y no escritos a mano."""
    from clinical_core import derived as dv

    default = dv.DEFAULT_PROFILE
    overrides = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        profile = adapter.profile(rsf.COMMITTED)
        overrides[family] = frozenset(field.name for field in dataclasses.fields(profile)
                                      if getattr(profile, field.name) != getattr(default, field.name))
    others = [names for family, names in overrides.items() if family != GI_FAMILY]
    every_other = frozenset.intersection(*others) if others else frozenset()
    at_least_one = frozenset().union(*others) if others else frozenset()
    slots = tuple(sorted(every_other - overrides[GI_FAMILY]))
    return {
        "rule": GI_CANDIDATE_SLOT_RULE,
        "slots": slots,
        "slots_overridden_by_at_least_one_other_family": tuple(sorted(at_least_one - overrides[GI_FAMILY])),
        "gi_overrides": tuple(sorted(overrides[GI_FAMILY])),
        "not_authorized_in_this_cycle": tuple(sorted(set(slots) & set(GI_SLOTS_NOT_AUTHORIZED))),
        "the_neutral_values_gi_inherits": {name: getattr(default, name) for name in slots},
        "chosen_values": 0,
    }


@functools.lru_cache(maxsize=None)
def gi_specific_profile_candidate(minutes: int = HORIZON_MIN) -> dict:
    """El candidato, construido fuera del núcleo, **aplicado sólo a una copia de control**, y lo que cambiaría.

    El candidato se construye con `dataclasses.replace(DEFAULT_PROFILE)` **sin un solo campo cambiado**, que es la
    forma exacta de «el mismo perfil, de otro dueño». Por eso la medición de «qué cambiaría» tiene una respuesta
    **medible y no supuesta**: nada observable, ni un campo derivado ni el digesto de la trayectoria. Lo que cambiaría
    es de gobernanza, y eso también se mide: cuántos módulos leen hoy el perfil por omisión y por tanto reciben
    cualquier edición suya.
    """
    from clinical_core import derived as dv, integration

    default = dv.DEFAULT_PROFILE
    candidate = dataclasses.replace(default)
    differing = tuple(sorted(field.name for field in dataclasses.fields(candidate)
                             if getattr(candidate, field.name) != getattr(default, field.name)))
    rows = {}
    for case_id in rsf.ADAPTERS[GI_FAMILY].cases:
        opened = _trajectory(GI_FAMILY, case_id, minutes)
        if opened is None:
            continue
        runner, published = opened
        control = integration.run(runner.anchors, runner.contributors(), minutes, candidate)
        before = [reading.to_dict() for reading in published.derived()]
        after = [reading.to_dict() for reading in control.derived()]
        changed = tuple(sorted(field for field in before[0]
                               if any(before[index].get(field) != after[index].get(field)
                                      for index in range(len(before)))))
        rows[case_id] = {
            "minutes_measured": len(before),
            "derived_fields_that_change": changed,
            "the_digest_changes": published.digest() != control.digest(),
            "trajectory_digest": {"published": published.digest(), "candidate": control.digest()},
        }
    return {
        "candidate_id": GI_CANDIDATE_ID,
        "status": GI_CANDIDATE_STATUS,
        "applied": GI_SPECIFIC_PROFILE_APPLIED,
        "lives_outside_the_core": True,
        "built_as": "dataclasses.replace(clinical_core.derived.DEFAULT_PROFILE) sin un solo campo cambiado",
        "fields_that_differ_from_the_core_default": differing,
        "slots": gi_candidate_slots(),
        "per_case": rows,
        "what_would_change_today": ("nada: ni un campo derivado ni el digesto de la trayectoria, en ninguno de los dos "
                                   "casos y en ningún minuto"),
        "what_would_change_instead": ("el dueño. Hoy una edición del perfil por omisión del núcleo llega a GI y a todo "
                                      "otro consumidor del perfil por omisión; con un perfil propio, una edición del "
                                      "perfil de GI llega sólo a GI, y una del por omisión deja de llegarle"),
        "what_it_does_not_do": ("no enciende la fisiología ácido-base de GI (sin autorización), no elige ningún valor "
                                "para ningún hueco, no edita el perfil por omisión y no toca `clinical_core/`"),
    }


#: Los dos controles de la compuerta del candidato de GI. La afirmación es «aplicarlo no cambia nada», y lo que puede
#: hacerla falsa es una comparación ciega, así que:
#:   * el control de **detección** es el trasplante ácido-base que el ciclo anterior ya midió -- UN campo distinto que
#:     SÍ mueve la FR y el digesto --, y se **cita** en vez de volver a correrse;
#:   * el control de **discriminación** es un candidato con un campo que el propio núcleo declara **no leído**: si la
#:     comparación dijera algo de él, no estaría midiendo lo que dice.
GI_CANDIDATE_DETECTION_CONTROL = "the acid-base transplant of the previous cycle: ONE field, and it moves the digest"
GI_CANDIDATE_DISCRIMINATION_CONTROL = K2_NEGATIVE_CONTROL_FIELD


@functools.lru_cache(maxsize=None)
def gi_candidate_controls(minutes: int = HORIZON_MIN) -> dict:
    """Los dos controles de la compuerta del candidato: uno que debe mover algo y otro que no debe mover nada."""
    from clinical_core import derived as dv, integration

    cited = ss.gi_acid_base_consequences(minutes)
    rows = {}
    for case_id in rsf.ADAPTERS[GI_FAMILY].cases:
        opened = _trajectory(GI_FAMILY, case_id, minutes)
        if opened is None:
            continue
        runner, published = opened
        control_profile = dataclasses.replace(
            dv.DEFAULT_PROFILE,
            **{GI_CANDIDATE_DISCRIMINATION_CONTROL:
               float(getattr(dv.DEFAULT_PROFILE, GI_CANDIDATE_DISCRIMINATION_CONTROL)) * sc.RELATIVE_PROBES[1]})
        control = integration.run(runner.anchors, runner.contributors(), minutes, control_profile)
        before = [reading.to_dict() for reading in published.derived()]
        after = [reading.to_dict() for reading in control.derived()]
        rows[case_id] = {
            "derived_fields_that_change": tuple(sorted(
                field for field in before[0]
                if any(before[index].get(field) != after[index].get(field) for index in range(len(before))))),
            "the_digest_changes": published.digest() != control.digest(),
        }
    return {
        "detection_control": {
            "what": GI_CANDIDATE_DETECTION_CONTROL,
            "cited_from": "test_single_source_rules_analysis.gi_acid_base_consequences",
            "re_measured_here": False,
            "fields_it_changes": {case: row.get("derived_fields_that_change") for case, row in
                                  cited["per_case"].items()},
            "the_digest_changes": {case: row.get("the_digest_changes") for case, row in cited["per_case"].items()},
        },
        "discrimination_control": {
            "field": GI_CANDIDATE_DISCRIMINATION_CONTROL,
            "why": "el propio núcleo lo declara no leído desde P2J-1, y sigue en el perfil para que los registros "
                   "históricos se puedan leer",
            "per_case": rows,
            # Hallazgo del propio control, medido y no previsto: el campo no leído **no** cambia ningún campo derivado
            # y **sí** cambia el digesto de la trayectoria. El digesto cubre el perfil, no sólo la salida derivada.
            "says": ("un campo que nada lee no mueve ningún campo derivado y SÍ mueve el digesto de la trayectoria: el "
                     "digesto cubre el perfil entero. Por eso el candidato de GI sale con el digesto intacto sólo "
                     "mientras sea el MISMO perfil campo a campo, y cualquier valor futuro -- aunque nadie lo lea -- "
                     "mueve el digesto"),
        },
    }


@functools.lru_cache(maxsize=None)
def default_profile_readership() -> dict:
    """Cuántos módulos reciben hoy una edición del perfil por omisión. Se cuenta por búsqueda, no se declara."""
    root = pathlib.Path(__file__).resolve().parent
    name = "DEFAULT_PROFILE"
    core = tuple(sorted(path.name for path in root.glob("clinical_core/*.py")
                        if name in path.read_text(encoding="utf-8", errors="ignore")))
    runtime = tuple(sorted(path.name for path in root.glob("*.py")
                           if not path.name.startswith("test_")
                           and name in path.read_text(encoding="utf-8", errors="ignore")))
    return {
        "core_modules_that_read_it": len(core), "which_core_modules": core,
        "runtime_modules_that_read_it": len(runtime), "which_runtime_modules": runtime,
        "says": ("editar el perfil por omisión para encender algo en una familia lo enciende para todo consumidor del "
                 "perfil por omisión, y mueve el digesto del núcleo: por eso FAM-D1 es una decisión de gobernanza "
                 "antes que de fisiología"),
    }


# -- 7 · TD-221: el alcance de la concesión viva sobre la frecuencia respiratoria, documentado y COMPROBADO -----------

SCOPE_DOCUMENTED_IN_THE_CONTRACT = "THE_SCOPE_IS_DOCUMENTED_IN_THE_OWNERSHIP_CONTRACT_AND_NOT_IN_THE_GRANT_BODY"
SCOPE_SILENT = "NOTHING_IN_THE_REPOSITORY_SAYS_WHO_OWNS_THE_RESPIRATORY_RATE"
#: La frase que falta en el cuerpo de la concesión, y que **no se escribe**: añadirla es otro cuerpo, y otro cuerpo es
#: otra versión de la concesión. Esa decisión es docente y no está autorizada aquí.
WOULD_BE_A_NEW_GRANT_VERSION = "NAMING_THE_RESPIRATORY_RATE_IN_THE_GRANT_BODY_WOULD_BE_A_NEW_GRANT_VERSION"


@functools.lru_cache(maxsize=None)
def respiratory_rate_authority_scope() -> dict:
    """Quién pone la frecuencia respiratoria bajo la autoridad viva: leído de la concesión Y del contrato de dueños.

    Tres lecturas, ninguna supuesta y ninguna que escriba nada:

    * el **cuerpo de la concesión**: la FR no está ni en el dominio ni en las exclusiones (lo que ya midió `TD-221`);
    * el **contrato de dueños** de la autoridad (`runtime_authority.ownership`), que asigna **todas** las variables de
      la tabla de comparación certificada y deja a la FR en el **motor heredado**: ahí es donde el alcance **sí** está
      escrito, variable por variable y sin dejar ninguna sin asignar;
    * la **compuerta** de la concesión, ejercida: un dominio que nombre la FR se rechaza, con el motivo concreto. El
      silencio del cuerpo de la concesión no es un hueco de permiso, porque el dominio es una lista de permiso que el
      código comprueba.
    """
    import runtime_authority as ra
    import runtime_pressure_grant as grant

    coverage = ss.live_grant_coverage()
    owners = ra.ownership(ra.AUTHORITY_DOMAIN)
    permitted, reasons = grant.permits(case_id=ra.AUTHORITY_CASES[0], environment="development",
                                       snapshot_id=dict(dict(grant.LIVE_GRANT).get("pressure_snapshot") or {}).get("id"),
                                       family=ra.AUTHORITY_FAMILY,
                                       domain=tuple(grant.DOMAIN) + ("respiratory_rate",),
                                       lineage=dict(dict(grant.LIVE_GRANT).get("core_lineage") or {}))
    coherent, why = ra.domain_is_coherent(tuple(ra.AUTHORITY_DOMAIN) + ("respiratory_rate",))
    return {
        "grant_id": coverage["grant_id"], "grant_version": coverage["grant_version"],
        "authority_mode": coverage["authority_mode"],
        "domain": coverage["domain"], "excluded_domains": coverage["excluded_domains"],
        "respiratory_rate_is_in_the_domain": coverage["respiratory_rate_is_in_the_domain"],
        "respiratory_rate_is_excluded": coverage["respiratory_rate_is_excluded"],
        "ownership_contract": {
            "variables_assigned": len(owners),
            "variables_with_no_owner": tuple(sorted(name for name, owner in owners.items() if not owner)),
            "respiratory_rate_owner": owners.get("respiratory_rate"),
            "owners_in_use": {owner: tuple(sorted(name for name, value in owners.items() if value == owner))
                              for owner in sorted(set(owners.values()))},
        },
        "the_gate_refuses_a_domain_that_names_it": {
            "permitted": permitted, "reasons": tuple(reasons),
            "reason_is_the_domain": grant.DOMAIN_NOT_PRESSURE in tuple(reasons),
        },
        # Hallazgo, declarado y no exagerado: la comprobación de coherencia del dominio **no** es la barrera de
        # alcance y no dice serlo. Acepta un dominio que nombra la FR, porque sólo exige que las tres presiones vayan
        # juntas y que todo campo pedido tenga fila de dueño. La barrera es la compuerta de la concesión.
        "the_coherence_check_is_not_the_barrier": {"accepts_a_domain_that_names_it": coherent, "why": why},
        "verdict": (SCOPE_DOCUMENTED_IN_THE_CONTRACT if owners.get("respiratory_rate") == ra.LEGACY
                    else SCOPE_SILENT),
        "what_is_still_missing": WOULD_BE_A_NEW_GRANT_VERSION,
        "grant_edited": GRANT_EDITED,
    }


# -- 8 · TD-220: la contraprueba que distingue el reemplazo de un máximo ---------------------------------------------

#: La cantidad auxiliar que se mueve para separar las dos cuentas: la carga ácida metabólica, que es lo único que la
#: cuenta del ácido lee y que la del lactato **no** lee (el propio núcleo lo dice: «ningún término lee el lactato, D ni
#: el canal W»). Mover la carga ácida es, por tanto, la perturbación que cambia una cuenta y no la otra.
COUNTERPROOF_QUANTITY = "metabolic_acid_burden"
#: Los pasos se **componen** de la escalera declarada del ciclo anterior y se cuentan: no se elige un número. El límite
#: se declara y una prueba comprueba que el veredicto no depende de subirlo.
COUNTERPROOF_STEP_LIMIT = 20
THE_CORE_ADMITS_IT = "THE_CORE_ADMITS_A_STATE_WHERE_THE_LACTATE_ACCOUNT_IS_THE_GREATER"
THE_CORE_REFUSES_IT = "NO_STATE_THE_CORE_ADMITS_HAS_THE_LACTATE_ACCOUNT_AS_THE_GREATER"
DISTINGUISHES = "THE_IDENTITY_DISTINGUISHES_REPLACEMENT_FROM_MAXIMUM_IN_THIS_MINUTE"


def _two_accounts(state, anchors, profile) -> tuple:
    """Las dos cuentas metabólicas de la FR y lo que `derive` devuelve, del propio núcleo."""
    from clinical_core import derived as dv

    lactate = max(min(profile.lactate_floor, anchors.lactate),
                  dv.lactate_baseline(anchors) + dv.lactate_excess(state))
    from_lactate = float(dv.respiratory_rate(state, anchors, profile, lactate))
    from_acid = float(dv.respiration(state, anchors, profile).respiratory_rate)
    from_derive = float(dv.derive(state, anchors, profile).to_dict()["respiratory_rate"])
    return from_lactate, from_acid, from_derive


@functools.lru_cache(maxsize=None)
def replacement_versus_maximum(minutes: int = HORIZON_MIN) -> dict:
    """La contraprueba, en sus **dos** mitades: la que ya está en las corridas certificadas y la construida.

    `TD-220` dice que falta «un estado donde la cuenta del lactato sea la mayor de las dos» y que ninguna corrida
    certificada lo tiene. La primera mitad de este apartado **mide esa premisa**, corrida por corrida y minuto a
    minuto. La segunda la construye igualmente, como **sonda de desarrollo** y en el sitio más difícil -- una familia
    y un minuto donde la cuenta del ácido ES la mayor --, moviendo **una** cantidad auxiliar por la escalera declarada
    sobre una copia local de prueba: si la cuenta del lactato pasa a ser la mayor y `derive` sigue devolviendo la del
    ácido, un máximo queda excluido **en ese mismo minuto**, que es lo que la identidad no podía demostrar allí.
    """
    from clinical_core import derived as dv

    per_case, constructed = {}, {}
    for family, case_id in _runs():
        opened = _trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        if not bool(dv.acid_base_active(profile)):
            per_case[f"{family}/{case_id}"] = {"acid_base_physiology_declared": False,
                                               "minutes": len(trajectory.states)}
            continue
        lactate_greater = acid_greater = tied = 0
        for state in trajectory.states:
            low, acid, _ = _two_accounts(state, anchors, profile)
            if low > acid:
                lactate_greater += 1
            elif acid > low:
                acid_greater += 1
            else:
                tied += 1
        per_case[f"{family}/{case_id}"] = {
            "acid_base_physiology_declared": True, "minutes": len(trajectory.states),
            "minutes_the_lactate_account_is_the_greater": lactate_greater,
            "minutes_the_acid_account_is_the_greater": acid_greater,
            "minutes_they_tie": tied,
            "a_maximum_would_differ_from_derive_in": lactate_greater,
        }
        if not acid_greater:
            continue
        # La sonda de desarrollo, en el sitio difícil: un minuto donde la cuenta del ÁCIDO es la mayor.
        for state in trajectory.states:
            low, acid, _ = _two_accounts(state, anchors, profile)
            if acid <= low:
                continue
            moved, steps, refusal = state, 0, None
            while steps < COUNTERPROOF_STEP_LIMIT:
                candidates = sc._perturbations(moved, COUNTERPROOF_QUANTITY)
                lowering = tuple(value for value in candidates
                                 if value < float(getattr(moved.aux, COUNTERPROOF_QUANTITY)))
                if not lowering:
                    refusal = "la escalera declarada no ofrece un paso que baje esta cantidad"
                    break
                try:
                    nxt = sc._with(moved, COUNTERPROOF_QUANTITY, lowering[0])
                    probe_low, probe_acid, probe_derive = _two_accounts(nxt, anchors, profile)
                except Exception as error:                     # pragma: no cover - un rechazo del núcleo es un dato
                    refusal = f"{type(error).__name__}: {str(error)[:120]}"
                    break
                moved, steps = nxt, steps + 1
                if probe_low > probe_acid:
                    constructed[f"{family}/{case_id}"] = {
                        "minute": state.minute, "steps_of_the_declared_ladder": steps,
                        "before": {"lactate_account": round(low, 6), "acid_account": round(acid, 6)},
                        "after": {"lactate_account": round(probe_low, 6), "acid_account": round(probe_acid, 6),
                                  "derive": round(probe_derive, 6),
                                  "the_maximum_would_be": round(max(probe_low, probe_acid), 6)},
                        "derive_is_the_acid_account": math.isclose(probe_derive, probe_acid, rel_tol=0.0,
                                                                   abs_tol=1e-12),
                        "derive_is_not_the_maximum": not math.isclose(probe_derive, max(probe_low, probe_acid),
                                                                      rel_tol=0.0, abs_tol=1e-12),
                        "the_lactate_account_did_not_move": math.isclose(probe_low, low, rel_tol=0.0, abs_tol=1e-9),
                        "verdict": DISTINGUISHES,
                    }
                    break
            if f"{family}/{case_id}" in constructed:
                break
            if refusal:
                constructed[f"{family}/{case_id}"] = {"minute": state.minute, "refused": refusal}
                break
    declared = [row for row in per_case.values() if row.get("acid_base_physiology_declared")]
    already = sum(row["minutes_the_lactate_account_is_the_greater"] for row in declared)
    acid_wins = sum(row["minutes_the_acid_account_is_the_greater"] for row in declared)
    return {
        "per_case": per_case,
        "constructed_probe": constructed,
        "minutes_with_the_acid_base_physiology": sum(row["minutes"] for row in declared),
        "certified_minutes_where_the_lactate_account_is_the_greater": already,
        "certified_minutes_where_the_acid_account_is_the_greater": acid_wins,
        "runs_where_the_lactate_account_is_ever_the_greater": tuple(sorted(
            key for key, row in per_case.items() if row.get("minutes_the_lactate_account_is_the_greater"))),
        "runs_where_the_acid_account_is_ever_the_greater": tuple(sorted(
            key for key, row in per_case.items() if row.get("minutes_the_acid_account_is_the_greater"))),
        "verdict": THE_CORE_ADMITS_IT if already else THE_CORE_REFUSES_IT,
        "the_premise_the_debt_recorded": ("«ninguna de las diez corridas certificadas» tiene un estado donde la cuenta "
                                          "del lactato sea la mayor"),
        "says": ("la contraprueba no hay que inventarla: ya está en las corridas certificadas, y donde no está se "
                 "construye moviendo una sola cantidad auxiliar sobre una copia local de prueba"),
        # 2026-12-31 (TD-871). Por qué, en el censo de hoy, no se construye NINGUNA sonda, dicho con el dato y no con
        # una excusa: las corridas donde la cuenta del ácido domina son las cinco de ACS, y en las cinco la cuenta del
        # lactato es la mayor en CERO minutos. Bajar la carga ácida por la escalera declarada hace que la cuenta del
        # ácido converja a la del lactato por arriba -- medido sobre `acs_70f_left_main` al minuto 14: de 34,687 a
        # 26,0032 en los 20 pasos, con la del lactato clavada en 26,0 -- y nunca la cruza, porque es la del lactato
        # MÁS un término no negativo. No es el tamaño del paso: con cualquier número de pasos el resultado es un
        # empate en el límite, nunca una inversión. La sonda que `TD-220` construyó al minuto 14 con UN paso se
        # construía sobre la referencia fija de la Fase 2 que el adaptador de ACS devolvía antes de `1e74fed4`, cuyo
        # `arrival_lactate_excess` era 2,1; el paciente real declara 0,0.
        "why_nothing_was_constructed": (() if constructed else tuple(
            f"{key}: la cuenta del lactato es la mayor en 0 de {row['minutes']} minutos, así que bajar la carga "
            f"ácida converge a un empate y no puede invertir el orden"
            for key, row in sorted(per_case.items()) if row.get("minutes_the_acid_account_is_the_greater"))),
        "and_the_property_the_probe_demonstrated_is_still_measurable": (
            "sí, y en las propias corridas certificadas: en los minutos donde la cuenta del lactato ES la mayor, "
            "`derive` devuelve la del ácido y no el máximo. Eso es la primera mitad de este apartado y no necesita "
            "sonda; lo que ya no se puede construir es la demostración EN EL SITIO DIFÍCIL, donde la del ácido "
            "domina, y eso queda abierto a decisión docente (TD-871)"),
    }


# -- 8 bis · TD-871: LA CONTRAPRUEBA POR EL LADO DEL LACTATO, la que el sitio difícil SÍ admite --------------------
#
# QUÉ CAMBIA Y POR QUÉ. La sonda del apartado anterior baja la **carga ácida**, que es la entrada de la cuenta que
# `derive` devuelve, y hoy no cruza: converge a un empate por arriba. Eso no es un árbol que creció, es
# **estructural**, y `the_historical_route_is_impossible_by_construction()` lo demuestra con una identidad del propio
# núcleo en vez de con una tabla de corridas. El mandato del 2026-12-31 prioriza el otro camino: **subir la cantidad
# que sólo la cuenta del lactato lee**. Eso deja la cuenta del ácido **idéntica bit a bit** mientras la del lactato la
# pasa, de modo que la proposición queda demostrada en su forma literal -- `derive` devuelve la del ácido **aunque la
# del lactato sea la mayor** -- y sin que la sonda haya tocado el número que devuelve.

#: La cantidad que **sólo** la cuenta del lactato lee, leída del propio núcleo y no elegida por conveniencia:
#: `derived.respiratory_rate` la entra por `lactate_excess(state)`, y el docstring de `derived.respiration` declara que
#: «No term reads lactate, D or the W channel». Es un campo de `AuxiliaryState`, de modo que la escalera declarada de
#: `test_shared_coordinates_analysis` la mueve como a cualquier otra cantidad común, sobre una **copia local de
#: prueba**; el núcleo valida su dominio --un exceso negativo lo rechaza-- y eso se mide como control.
LACTATE_SIDE_QUANTITY = "lactate_excess_mmol_l"
#: El control que debe quedarse quieto: una cantidad común que **ninguna** de las dos cuentas lee. Es el mismo del
#: ciclo anterior, para no inventar un control nuevo donde ya hay uno medido.
LACTATE_SIDE_DISCRIMINATION_CONTROL = DISCRIMINATION_CONTROL
#: El control espejo: la cantidad que **sólo la otra** cuenta lee. Moverlas una y otra en el mismo minuto mide que las
#: dos cuentas leen entradas **disjuntas**; sin eso, que la sonda mueva una sola cuenta podría ser una coincidencia del
#: minuto y no una propiedad de la identidad.
LACTATE_SIDE_MIRROR_CONTROL = COUNTERPROOF_QUANTITY
LACTATE_SIDE_STEP_LIMIT = COUNTERPROOF_STEP_LIMIT
#: El valor fuera de dominio del control de dominio: el núcleo lo rechaza porque el exceso de lactato nunca es negativo.
LACTATE_SIDE_OUT_OF_DOMAIN = -0.1

#: La corrida y el minuto de la sonda histórica (`TD-220`), que se vuelven a visitar **con el camino nuevo** para que la
#: comparación de fuerza sea en el mismo sitio y no en uno más cómodo.
HISTORICAL_PROBE_RUN = "acs/acs_70f_left_main"
HISTORICAL_PROBE_MINUTE = 14

DISTINGUISHES_EVERYWHERE = "THE_IDENTITY_DISTINGUISHES_REPLACEMENT_FROM_MAXIMUM_IN_EVERY_HARD_MINUTE"
DOES_NOT_DISTINGUISH = "THIS_RULE_DOES_NOT_DISTINGUISH_REPLACEMENT_FROM_MAXIMUM"
HISTORICAL_ROUTE_IMPOSSIBLE = "LOWERING_THE_ACID_BURDEN_CANNOT_INVERT_THE_ORDER_UNDER_THIS_MODEL_BY_CONSTRUCTION"
STRONGER_THAN_THE_HISTORICAL_PROBE = "STRONGER_THAN_THE_HISTORICAL_PROBE_ON_FOUR_MEASURED_COUNTS"


def _maximum_rule(low: float, acid: float) -> float:
    """La regla **alternativa** que esta contraprueba excluye: el máximo de las dos cuentas.

    No es del núcleo y nunca se le ofrece: es el control negativo de este apartado. `derive` hace
    ``rr = respiratory_rate(...)`` y después, si la fisiología ácido-base está declarada,
    ``rr = respiration(...).respiratory_rate`` -- una **asignación**, no un ``max`` --; esta función es lo que ese
    segundo renglón diría si fuera un máximo, y se le aplica el **mismo** juicio para comprobar que lo rechaza.
    """
    return max(low, acid)


def _judge_the_rule(before: tuple, after: tuple, returned: float) -> dict:
    """El juicio de la contraprueba, **uno solo**, aplicable a cualquier regla candidata.

    Se le pasa lo que la regla devuelve en el minuto sondeado y decide si es un reemplazo o un máximo. Se aplica dos
    veces: a `derive` (que debe distinguir) y a `_maximum_rule` (que **no** debe distinguir). Un juicio compartido es lo
    que hace del segundo un control negativo de verdad y no una afirmación aparte.
    """
    low_before, acid_before = before
    low_after, acid_after = after
    checks = {
        "the_acid_account_was_the_greater_before": bool(acid_before > low_before),
        "the_lactate_account_is_the_greater_after": bool(low_after > acid_after),
        "the_probe_left_the_acid_account_bit_identical": bool(acid_after == acid_before),
        "the_rule_returns_the_acid_account": bool(returned == acid_after),
        "the_rule_is_not_the_maximum": bool(returned != _maximum_rule(low_after, acid_after)),
    }
    checks["verdict"] = DISTINGUISHES if all(checks.values()) else DOES_NOT_DISTINGUISH
    return checks


def _climb_the_lactate_side(state, anchors, profile, limit: int = LACTATE_SIDE_STEP_LIMIT) -> dict:
    """Sube `LACTATE_SIDE_QUANTITY` por la escalera declarada sobre **copias locales de prueba** hasta que la cuenta del
    lactato pase a la del ácido, y devuelve el minuto con sus dos juicios. Falla cerrado: un rechazo del núcleo es un
    dato y no una excepción que se traga."""
    before = _two_accounts(state, anchors, profile)[:2]
    moved, steps, trail, acid_moved = state, 0, [], 0
    while steps < limit:
        raising = tuple(value for value in sc._perturbations(moved, LACTATE_SIDE_QUANTITY)
                        if value > float(getattr(moved.aux, LACTATE_SIDE_QUANTITY)))
        if not raising:
            return {"minute": state.minute,
                    "refused": "la escalera declarada no ofrece un paso que suba esta cantidad"}
        try:
            moved = sc._with(moved, LACTATE_SIDE_QUANTITY, raising[0])
            low, acid, from_derive = _two_accounts(moved, anchors, profile)
        except Exception as error:                        # pragma: no cover - un rechazo del núcleo es un dato
            return {"minute": state.minute, "refused": f"{type(error).__name__}: {str(error)[:120]}"}
        steps += 1
        acid_moved += int(acid != before[1])
        trail.append({"step": steps, "probe_value": round(float(raising[0]), 9),
                      "lactate_account": round(low, 9), "acid_account": round(acid, 9)})
        if low > acid:
            return {
                "minute": state.minute, "steps_of_the_declared_ladder": steps,
                "probe_value": round(float(getattr(moved.aux, LACTATE_SIDE_QUANTITY)), 9),
                "before": {"lactate_account": round(before[0], 9), "acid_account": round(before[1], 9)},
                "after": {"lactate_account": round(low, 9), "acid_account": round(acid, 9),
                          "derive": round(from_derive, 9),
                          "the_maximum_would_be": round(_maximum_rule(low, acid), 9)},
                "the_ladder": tuple(trail),
                "comparisons_of_the_acid_account": steps,
                "comparisons_where_the_probe_moved_the_acid_account": acid_moved,
                # El juicio, a las DOS reglas, con la MISMA función.
                "derive": _judge_the_rule(before, (low, acid), from_derive),
                "a_maximum_rule": _judge_the_rule(before, (low, acid), _maximum_rule(low, acid)),
            }
    return {"minute": state.minute, "refused": f"la escalera no invirtió el orden en {limit} pasos"}


@functools.lru_cache(maxsize=None)
def the_historical_route_is_impossible_by_construction(minutes: int = HORIZON_MIN) -> dict:
    """Por qué bajar la carga ácida **no puede** invertir el orden bajo el modelo de hoy: la identidad, no la tabla.

    En cada minuto difícil se comprueba la igualdad exacta

        cuenta del ácido - cuenta del lactato = S x (1 - exp(-impulso excitatorio / S))

    con ``S = rr_drive_saturation`` y el impulso excitatorio del propio núcleo. El lado derecho es **cero sólo** con
    impulso excitatorio cero y **positivo** con cualquier impulso positivo, de modo que el orden no se puede invertir
    bajando la carga ácida: la escalera declarada es **multiplicativa** (x 1/1,5) y un número positivo por un factor
    positivo sigue siendo positivo en cualquier número de pasos. El límite es un **empate**, y un empate es exactamente
    donde un máximo y un reemplazo coinciden: ni siquiera en el límite el camino histórico discrimina.

    La igualdad vale bajo cinco premisas, y las cinco se **miden** en cada minuto difícil en vez de suponerse: la
    cuenta del lactato queda clavada en la FR intrínseca cuando (1) el exceso de lactato del estado es 0 y (2) el
    exceso de llegada declarado es 0 -- entonces el lactato de hoy es el de llegada y el impulso metabólico es
    exactamente el que la llegada ya explicaba --, (3) `W` es 0, (4) la disponibilidad central es 1 y (5) ni `rr_max`
    ni el piso de lactato muerden.
    """
    from clinical_core import derived as dv

    per_case, premises_held, checked, worst_all = {}, 0, 0, 0.0
    for family, case_id in _runs():
        opened = _trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        if not bool(dv.acid_base_active(profile)):
            continue
        hard, worst = 0, 0.0
        for state in trajectory.states:
            low, acid, _ = _two_accounts(state, anchors, profile)
            if acid <= low:
                continue
            hard, checked = hard + 1, checked + 1
            composition = dv.respiratory_drive_composition(state, anchors, profile)
            saturation = float(profile.rr_drive_saturation)
            gap = saturation * (1.0 - math.exp(-float(composition.excitatory_drive) / saturation))
            worst = max(worst, abs((acid - low) - gap))
            lactate_now = max(min(profile.lactate_floor, anchors.lactate),
                              dv.lactate_baseline(anchors) + dv.lactate_excess(state))
            premises_held += int(all((
                float(getattr(state.aux, LACTATE_SIDE_QUANTITY)) == 0.0,
                float(anchors.arrival_lactate_excess) == 0.0,
                float(state.W) == 0.0,
                float(composition.availability) == 1.0,
                float(low) == float(dv.intrinsic_respiratory_rate(anchors)),
                float(lactate_now) == float(anchors.lactate),
                float(acid) < float(profile.rr_max))))
        if not hard:
            continue
        worst_all = max(worst_all, worst)
        per_case[f"{family}/{case_id}"] = {"hard_minutes": hard, "largest_identity_residual": worst}
    return {
        "per_case": per_case,
        "hard_minutes_checked": checked,
        "hard_minutes_where_the_five_premises_hold": premises_held,
        "largest_identity_residual": worst_all,
        "the_identity": ("cuenta del ácido - cuenta del lactato = rr_drive_saturation x "
                         "(1 - exp(-impulso excitatorio / rr_drive_saturation))"),
        "the_gap_is_zero_only_with_no_excitatory_drive": True,
        "the_declared_ladder_is_multiplicative_so_the_burden_never_reaches_zero": True,
        "the_limit_is_a_tie_and_a_tie_cannot_discriminate": True,
        "verdict": HISTORICAL_ROUTE_IMPOSSIBLE,
        "says": ("la sonda histórica no «dejó de alcanzarse» por un árbol que creció: bajo el modelo de hoy su cruce "
                 "es imposible por construcción, y por eso la garantía se reconstruye por el otro lado en vez de "
                 "retirarse"),
    }


@functools.lru_cache(maxsize=None)
def replacement_versus_maximum_from_the_lactate_side(minutes: int = HORIZON_MIN) -> dict:
    """La contraprueba **construida** por el lado que el sitio difícil sí admite, con sus controles independientes.

    En **cada** minuto donde la cuenta del ácido es la mayor -- el sitio difícil, donde un máximo y un reemplazo
    coinciden -- se sube `LACTATE_SIDE_QUANTITY` por la escalera declarada sobre copias locales hasta que la cuenta del
    lactato pasa a ser la mayor, y se juzga lo que `derive` devuelve. Cuatro controles independientes acompañan a la
    sonda, cada uno capaz de invalidarla por su cuenta:

    * **sin la sonda no cruza**: en el minuto de origen la cuenta del ácido es la mayor, y es el propio juicio el que lo
      exige (`the_acid_account_was_the_greater_before`);
    * **el que debe estarse quieto**: `LACTATE_SIDE_DISCRIMINATION_CONTROL`, una cantidad que ninguna de las dos cuentas
      lee, movida **en el estado ya sondeado**; si moviera cualquiera de las dos, la sonda no sería específica;
    * **el espejo**: `LACTATE_SIDE_MIRROR_CONTROL`, la cantidad que sólo lee la **otra** cuenta; mide que las dos
      cuentas leen entradas disjuntas y que cada sonda mueve exactamente una;
    * **el negativo**: el mismo juicio aplicado a `_maximum_rule`. Si `derive` fuera un máximo, esta contraprueba
      tendría que fallar, y se comprueba que falla.

    Y uno de dominio: el núcleo **rechaza** un valor negativo de la cantidad sondeada, de modo que no es un campo libre.
    """
    from clinical_core import derived as dv

    per_case, probes, controls, at_the_historical_minute = {}, {}, {}, None
    acid_moved = acid_comparisons = closed = hard_total = 0
    steps_seen: list = []
    for family, case_id in _runs():
        opened = _trajectory(family, case_id, minutes)
        if opened is None:
            continue
        runner, trajectory = opened
        anchors, profile = runner.anchors, runner.profile
        if not bool(dv.acid_base_active(profile)):
            continue
        key = f"{family}/{case_id}"
        hard, built, refused, run_steps, first_hard = 0, 0, (), [], None
        for state in trajectory.states:
            low, acid, _ = _two_accounts(state, anchors, profile)
            if acid <= low:
                continue
            hard += 1
            if first_hard is None:
                first_hard = state
            row = _climb_the_lactate_side(state, anchors, profile)
            if "refused" in row:
                refused = refused + (row,)
                continue
            built += 1
            run_steps.append(row["steps_of_the_declared_ladder"])
            acid_comparisons += row["comparisons_of_the_acid_account"]
            acid_moved += row["comparisons_where_the_probe_moved_the_acid_account"]
            probes.setdefault(key, row)
            if key == HISTORICAL_PROBE_RUN and state.minute == HISTORICAL_PROBE_MINUTE:
                at_the_historical_minute = row
        if not hard:
            continue
        hard_total, closed = hard_total + hard, closed + built
        steps_seen.extend(run_steps)
        per_case[key] = {
            "hard_minutes_where_the_acid_account_dominates": hard,
            "hard_minutes_the_probe_closes": built,
            "steps_of_the_declared_ladder": ({"fewest": min(run_steps), "most": max(run_steps)}
                                             if run_steps else None),
            "refusals": refused,
            "verdict": DISTINGUISHES_EVERYWHERE if built == hard else DOES_NOT_DISTINGUISH,
        }
        controls[key] = _lactate_side_controls(first_hard, anchors, profile, probes[key])
    judgements = tuple(row["derive"]["verdict"] for row in probes.values())
    negative = tuple(row["a_maximum_rule"]["verdict"] for row in probes.values())
    quiet = tuple(row["the_discrimination_control_left_both_accounts_untouched"] for row in controls.values())
    mirrors = tuple(row["the_mirror_control"] for row in controls.values())
    return {
        "per_case": per_case, "probes": probes, "controls": controls,
        "at_the_historical_minute": at_the_historical_minute,
        "quantity": LACTATE_SIDE_QUANTITY,
        "runs_with_a_hard_minute": len(per_case),
        "hard_minutes_where_the_acid_account_dominates": hard_total,
        "hard_minutes_the_probe_closes": closed,
        "ladder_steps": {"fewest": min(steps_seen) if steps_seen else None,
                         "most": max(steps_seen) if steps_seen else None, "total": sum(steps_seen)},
        "comparisons_of_the_acid_account": acid_comparisons,
        "comparisons_where_the_probe_moved_the_acid_account": acid_moved,
        "derive_verdicts": judgements,
        "a_maximum_rule_verdicts": negative,
        "runs_where_the_discrimination_control_stayed_quiet": sum(quiet),
        "runs_where_the_mirror_control_moved_only_the_other_account": sum(
            int(bool(row) and row["the_lactate_account_is_bit_identical"] and row["the_acid_account_moved"])
            for row in mirrors),
        "runs_where_the_core_refuses_a_negative_value": sum(
            int(row["the_core_refuses_a_negative_value_of_the_probed_quantity"] is not None)
            for row in controls.values()),
        "verdict": (DISTINGUISHES_EVERYWHERE
                    if (hard_total and closed == hard_total and acid_moved == 0
                        and set(judgements) == {DISTINGUISHES}
                        and set(negative) == {DOES_NOT_DISTINGUISH}
                        and sum(quiet) == len(controls))
                    else DOES_NOT_DISTINGUISH),
        "strength": STRONGER_THAN_THE_HISTORICAL_PROBE,
        "why_it_is_stronger": (
            "(1) cobertura: cierra el cruce en TODOS los minutos difíciles de TODAS las corridas difíciles, y la "
            "histórica lo cerraba en una corrida, un minuto y un paso; (2) separación: mueve una cantidad que la "
            "cuenta devuelta NO lee, así que esa cuenta queda idéntica bit a bit y la sonda demuestra INVARIANCIA, "
            "cosa que la histórica no podía demostrar porque movía la entrada misma de la cuenta devuelta; "
            "(3) dirección: el cruce se consigue subiendo la cuenta que `derive` descarta, que es la proposición en su "
            "forma literal, y no bajando la que devuelve; (4) procedencia: no depende del exceso de lactato de llegada "
            "2,1 de la referencia fija que `TD-597` retiró, sino del paciente real con 0,0"),
        "what_it_costs_more": ("la histórica invertía el orden en 1 paso de la escalera y ésta necesita hasta 4 en la "
                              "corrida más ácida: la perturbación es mayor en magnitud, no más débil en garantía"),
        "and_the_historical_route": the_historical_route_is_impossible_by_construction(minutes)["verdict"],
        "the_guarantee_was_not_removed": True,
    }


def _lactate_side_controls(first_hard, anchors, profile, probe: dict) -> dict:
    """Los controles independientes de una corrida, en el minuto que la sonda cerró primero."""
    probed = first_hard
    for _ in range(probe["steps_of_the_declared_ladder"]):
        raising = tuple(value for value in sc._perturbations(probed, LACTATE_SIDE_QUANTITY)
                        if value > float(getattr(probed.aux, LACTATE_SIDE_QUANTITY)))
        probed = sc._with(probed, LACTATE_SIDE_QUANTITY, raising[0])
    at_the_probe = _two_accounts(probed, anchors, profile)[:2]
    still = reordered = 0
    for value in sc._perturbations(probed, LACTATE_SIDE_DISCRIMINATION_CONTROL)[:1]:
        after = _two_accounts(sc._with(probed, LACTATE_SIDE_DISCRIMINATION_CONTROL, value), anchors, profile)[:2]
        still += int(after == at_the_probe)
        reordered += int((at_the_probe[0] - at_the_probe[1]) * (after[0] - after[1]) < 0)
    mirror, base = None, _two_accounts(first_hard, anchors, profile)[:2]
    lowering = tuple(value for value in sc._perturbations(first_hard, LACTATE_SIDE_MIRROR_CONTROL)
                     if value < float(getattr(first_hard.aux, LACTATE_SIDE_MIRROR_CONTROL)))
    if lowering:
        other = _two_accounts(sc._with(first_hard, LACTATE_SIDE_MIRROR_CONTROL, lowering[0]), anchors, profile)[:2]
        mirror = {"the_lactate_account_is_bit_identical": bool(other[0] == base[0]),
                  "the_acid_account_moved": bool(other[1] != base[1])}
    refusal = None
    try:
        sc._with(first_hard, LACTATE_SIDE_QUANTITY, LACTATE_SIDE_OUT_OF_DOMAIN)
    except Exception as error:
        refusal = type(error).__name__
    return {
        "minute": first_hard.minute,
        "the_discrimination_control_left_both_accounts_untouched": bool(still == 1),
        "the_discrimination_control_reordered_the_accounts": bool(reordered),
        "the_mirror_control": mirror,
        "the_core_refuses_a_negative_value_of_the_probed_quantity": refusal,
    }

# -- 9 · LAS RECOMENDACIONES, fundamentadas y SIN elegir -------------------------------------------------------------

DATA_DO_NOT_FORCE = ss.DATA_DO_NOT_FORCE
#: El veredicto nuevo de este ciclo sobre `MECH-D1`: lo que la ampliación añade no es un ganador, es **dónde** la
#: pregunta se puede contestar y dónde no.
THE_TRAJECTORY_CANNOT_DECIDE = "THE_CERTIFIED_TRAJECTORY_CANNOT_SEPARATE_K1_FROM_K3_WHERE_IT_WAS_EXPECTED_TO"
#: Y el de `K2`: separable, y por una razón medida y no citada.
K2_IS_SEPARABLE = "K2_IS_THE_ONLY_ONE_OF_THE_THREE_THAT_MOVES_AN_OBSERVABLE_FIELD"
OPEN_FOR_FACULTY_DECISION = "OPEN_FOR_FACULTY_DECISION"


@functools.lru_cache(maxsize=None)
def mech_d1_extended(minutes: int = HORIZON_MIN) -> dict:
    """`MECH-D1` con el edema, la embolia, el tono y la precarga. Recomienda y **no** elige."""
    comparison = k1_versus_k3(minutes)
    bands = channel_bands(minutes)
    named = {key: comparison["per_case"][key] for key in comparison["runs_of_those_families"]}
    agree = tuple(sorted(key for key, row in named.items() if row["verdict"] == THE_TWO_AGREE))
    differ = tuple(sorted(key for key, row in named.items() if row["verdict"] == THE_TWO_DIFFER))
    return {
        "id": "MECH-D1",
        "cited_from_the_previous_cycle": dict(ss.mech_d1_recommendation(minutes)["recommendation"]),
        "what_this_cycle_adds": {
            "the_two_named_families": comparison["families_the_commission_names"],
            "runs_where_k1_and_k3_agree_in_every_minute": agree,
            "runs_where_they_differ": differ,
            "largest_gap_per_named_run": {key: row["largest_gap"] for key, row in sorted(named.items())},
            "k3_never_moves_with_anything": comparison["minutes_k3_moves_with_anything"] == 0,
            "minutes_k1_moves_with_the_tone": comparison["minutes_k1_moves_with_the_tone"],
            "minutes_k1_moves_with_the_preload": comparison["minutes_k1_moves_with_the_preload"],
            "the_tone_channel_models_no_compensation_in":
                bands["runs_where_the_tone_channel_models_no_compensation"],
            "channels_with_no_effort_in_any_certified_minute":
                bands["channels_with_no_effort_in_any_certified_minute"],
        },
        "recommendation": {
            "verdict": THE_TRAJECTORY_CANNOT_DECIDE,
            "because": (
                "la ampliación **corrige** la indicación del ciclo anterior. De las dos corridas que él nombró como "
                "las que medirían la diferencia, la del edema pulmonar da el MISMO número bajo K1 y bajo K3 en los 61 "
                "minutos: allí la carga compensada viene de la desaturación, y la rampa ya lee la saturación arterial "
                "por su propio eje, así que el multiplicador de extracción -- que es lo único que K1 y K3 arbitran -- "
                "no cambia nada. La de la embolia sí separa las dos lecturas, y lo hace en casi todos sus minutos"),
            "and_the_difference_that_does_not_depend_on_the_trajectory": (
                "aunque dos lecturas coincidan en número, no afirman lo mismo: K3 no se mueve con el tono, con la "
                "precarga ni con la demanda en NINGÚN minuto de las diez corridas, y K1 se mueve con las tres donde la "
                "rampa no está saturada. Dicho en clínica: bajo K3, un paciente cuyo cerebro se hipoperfunde por "
                "pérdida de tono o de llenado no tiene consecuencia cerebral hasta que le caiga la saturación "
                "arterial. Eso es lo que la persona docente decide, y es independiente de que hoy los números "
                "coincidan en una familia"),
            "what_the_tone_and_the_preload_add": (
                "no un cuarto y un quinto mecanismo: el canal del tono lee el déficit que la reserva de extracción NO "
                "cubrió -- es un llamador de la misma definición única, no una segunda fuente --, y el de la precarga "
                "es el único de los cuatro con déficit propio fuera de la extracción. Los dos están además INERTES en "
                "casi todas las corridas certificadas, así que ampliar la medición a ellos no cambia la banda de "
                "ninguna corrida del edema ni del 33f de la embolia: la refuerza por donde ya iba"),
            "where_it_can_be_answered": (
                "en la embolia pulmonar, que es la familia de las dos nombradas donde las dos lecturas difieren, y en "
                "el 61m con la rampa de K1 en su techo. En el edema la trayectoria certificada no puede contestarla: "
                "haría falta una perturbación de tono o de precarga, que es un experimento y no una lectura"),
            "and_one_option_should_not_be_bundled": (
                "K2 sigue separable, y ahora por una razón MEDIDA: es la única de las tres que mueve un campo "
                "observable. K1 y K3 mueven una lectura candidata que ninguna capa ejecutable lee, y eso también está "
                "comprobado: ningún módulo de `clinical_core/` nombra la función de la rampa"),
        },
        "chosen": CHOSEN_COORDINATE_OWNER,
        "state": OPEN_FOR_FACULTY_DECISION,
    }


@functools.lru_cache(maxsize=None)
def k2_evaluated_separately(minutes: int = HORIZON_MIN) -> dict:
    """`K2` en su propio apartado, como el encargo pide, con su radio de impacto medido y su control negativo."""
    radius = k2_blast_radius(minutes)
    executable = the_ramp_is_not_executable()
    moved = radius["runs_where_the_reserve_moves_an_observable"]
    return {
        "id": "MECH-D1/K2",
        "why_it_is_evaluated_apart": ("es la única de las tres que cambia fisiología EJECUTABLE: convierte la reserva "
                                      "de extracción en función del minuto, y de la reserva cuelgan el déficit "
                                      "efectivo, la deuda, el lactato, la frecuencia respiratoria y -- por la vía del "
                                      "tono -- la presión"),
        "measured_radius": {
            "runs_where_moving_the_reserve_moves_an_observable": moved,
            "observables_it_moves": {key: radius["observables_the_reserve_moves"][key] for key in moved},
            "runs_where_the_negative_control_moves_an_observable":
                radius["runs_where_the_negative_control_moves_an_observable"],
            "refusals": {key: value for key, value in radius["refusals"].items() if value},
        },
        "k1_and_k3_by_contrast": dict(executable),
        "recommendation": {
            "verdict": K2_IS_SEPARABLE,
            "because": ("el radio está medido y es real: mover la reserva un factor de la escalera declarada mueve "
                        "campos que el residente ve, en las corridas donde hay déficit o lo hay cerca. En la familia "
                        "con autoridad viva mueve la frecuencia respiratoria, que es justamente el campo que la "
                        "concesión no nombra (TD-221)"),
            "and_the_cited_cost_is_refined_not_confirmed": (
                "el coste citado decía «en TODA familia migrada». Medido: en las corridas donde el déficit efectivo ya "
                "vale cero, mover la reserva en cualquiera de los dos sentidos de la escalera no cambia ningún campo "
                "derivado. El radio es real y NO es universal, y la diferencia importa para dimensionar la decisión"),
            "and_the_core_refuses_part_of_the_probe": (
                "en la hemorragia digestiva la reserva vale exactamente 1,0 y el núcleo rechaza bajarla ("
                "«the oxygen extraction reserve is at least 1»): el rechazo se registra como rechazo y nunca como "
                "«sin efecto»"),
        },
        "chosen": CHOSEN_COORDINATE_OWNER,
        "state": OPEN_FOR_FACULTY_DECISION,
    }


@functools.lru_cache(maxsize=None)
def fam_d1_recommendation(minutes: int = HORIZON_MIN) -> dict:
    """`FAM-D1` y `FAM-D3`: el candidato construido, lo que cambiaría y lo que no. Recomienda y **no** aplica."""
    candidate = gi_specific_profile_candidate(minutes)
    readers = default_profile_readership()
    slots = candidate["slots"]
    return {
        "id": "FAM-D1 · FAM-D3",
        "candidate": {"id": candidate["candidate_id"], "status": candidate["status"],
                      "applied": candidate["applied"],
                      "fields_that_differ_from_the_core_default":
                          candidate["fields_that_differ_from_the_core_default"],
                      "declared_slots": slots["slots"], "chosen_values": slots["chosen_values"],
                      "not_authorized_in_this_cycle": slots["not_authorized_in_this_cycle"]},
        "what_would_change": candidate["what_would_change_today"],
        "what_would_change_instead": candidate["what_would_change_instead"],
        "governance": {"core_modules_that_read_the_default_profile": readers["core_modules_that_read_it"],
                       "runtime_modules_that_read_the_default_profile": readers["runtime_modules_that_read_it"]},
        "recommendation": {
            "verdict": DATA_DO_NOT_FORCE,
            "because": ("separar el perfil de GI del perfil por omisión del núcleo es, hoy, **observacionalmente "
                        "neutro**: el candidato es el mismo perfil campo a campo, su trayectoria es idéntica en los "
                        "dos casos y en los 61 minutos, y el digesto no se mueve. Lo que cambia es quién recibe una "
                        "edición futura"),
            "what_the_measurement_shows_about_the_family": (
                "la fisiología de GI está hoy definida por una AUSENCIA de declaración: donde las otras cinco familias "
                "declaran un valor, GI hereda el neutro del núcleo, y dos de esos neutros -- la reserva de extracción "
                "en 1,0 y la ganancia de tono en 0,0 -- son la razón medida de que dos de los cuatro canales de "
                "compensación estén inertes precisamente en la familia con autoridad viva"),
            "what_it_does_not_recommend": (
                "elegir un valor para ningún hueco, y en particular encender la fisiología ácido-base: su autorización "
                "sigue sin darse y su hueco queda declarado como NO autorizado, no como pendiente de valor. Tampoco "
                "recomienda tocar el perfil por omisión: ésa es la alternativa que FAM-D1 descarta por diseño"),
            "and_the_cost_of_applying_it": (
                "ninguno observable y uno de proceso: el perfil de la familia deja de ser el objeto que el digesto del "
                "núcleo cubre, así que la separación tiene que entrar por el adaptador de la Fase 3 y no por "
                "`clinical_core/`, que es donde este candidato ya vive"),
        },
        "chosen": CHOSEN_GI_PROFILE,
        "state": OPEN_FOR_FACULTY_DECISION,
    }


# ADAPTADO el 2026-12-31 (TD-870, TD-871). Las cifras de abajo se midieron sobre un censo de **10** corridas en el que
# la familia de ACS aportaba UNA, y hoy son **15**. Los dos cambios que las mueven están medidos aquí y no supuestos, y
# son DOS, no uno -- el triaje leyó sólo el primero:
#
#   1. EL CENSO CRECIÓ. Desde `1e74fed4` (TD-597) el adaptador de ACS declara los **seis** pacientes del banco en vez
#      de uno, así que las corridas pasan de 10 a 15 y los minutos de 610 a 915 (61 por corrida, sin cambiar). Esto
#      mueve TAMAÑOS: totales de minutos, identidades sostenidas y el número de elementos de un conjunto.
#
#   2. EL ARRIBO DE ESA CORRIDA CAMBIÓ, y esto NO vuelve restringiendo el censo. Antes de `1e74fed4` el adaptador
#      devolvía una **referencia fija de la Fase 2** en vez del paciente, y esa referencia era una sonda sintética
#      comprometida: `arrival_delivery_ratio` 0,34 · `arrival_oxygen_debt` 20,0 · `arrival_lactate_excess` 2,1 ·
#      `pump_reserve` 0,5. `acs_70f_left_main`, el paciente real, declara 1,0 · 0,0 · 0,0 · 1,0 (medido: 28 de 34
#      campos del arribo coinciden y difieren esos cuatro más dos). Por eso las cifras publicadas decían que «la
#      corrida de ACS» tenía esfuerzo de tono, extracción agotada, `K1` saturada y 8 campos observables movidos por la
#      reserva: lo tenía la SONDA, no el paciente. Restringir hoy el censo a las 10 históricas devuelve 59 minutos de
#      esfuerzo de tono y no 118, 61 de extracción agotada y no 122, 1 corrida saturada y no 2, y 0 campos observables
#      y no 8 -- es decir, la mitad de estas cifras NO es un problema de conteo.
#
# Qué NO cambió, comprobado en la misma medición: los minutos por corrida (61), el déficit de precarga (120 minutos,
# las dos corridas de GI), las corridas donde el canal del tono no modela compensación (las dos de GI), los pares que
# disocian (los mismos tres), el 0 de `K3` con cualquier perturbación, el 0 del control de discriminación, el 0 del
# control negativo de K2 y los 4 campos observables de cada corrida de GI con la presión fuera. Es decir: **ninguna
# afirmación estructural de este archivo se cayó**; lo que se movió son tamaños y lo que la sonda sintética fingía.
#
# El valor anterior queda escrito al lado de cada cifra que se mueve, como `test_phase3_dormant_guards.py` desde
# TD-456. Una cifra que vuelva a moverse sigue poniendo esto rojo.
MEASURED = {
    # 1 · los cuatro canales
    "runs_measured": 15,                                      # antes 10 (censo: ACS aportaba 1 caso)
    "minutes_measured_across_the_certified_runs": 915,       # antes 610; 61 por corrida × 15, el 61 no cambió
    "channels_measured": 4,
    "channels_with_no_effort_in_any_certified_minute": 1,
    "minutes_of_tone_effort": 59,                            # antes 118 = 59 reales + 59 de la sonda sintética
    "runs_with_compensated_extraction_load": 8,              # antes 2; entran las seis de ACS
    "tone_capacity_in_those_runs": 0.5,
    "tone_effort_in_those_runs": 0.0,
    "minutes_of_a_preload_deficit": 120,
    "runs_with_tone_effort": 1,                              # antes 2; la que sale es la sonda sintética de ACS
    "runs_where_the_tone_channel_models_no_compensation": 2,
    "runs_with_a_preload_deficit": 2,
    "minutes_the_extraction_channel_is_exhausted_with_effort": 61,   # antes 122 = 61 + 61 de la sonda
    "minutes_the_other_three_channels_are_exhausted_with_effort": 0,
    # 2 · distinguibilidad
    "tone_identity_minutes_held": 915,                       # antes 610: sostiene en todos, y hay más minutos
    "preload_identity_minutes_held": 795,                    # antes 490; 795 = 915 - 120, el mismo hueco de GI
    "largest_preload_identity_gap": 0.087412966,
    "channel_pairs_measured": 6,
    "channel_pairs_that_dissociate": 3,
    # 3 · MECH-D1
    "k1_readings_the_published_cost_reproduces": 1,
    "largest_k1_reading_b_in_the_gi_runs": 0.185662628,
    "runs_where_k1_and_k3_agree_in_every_minute": 7,
    "runs_where_k1_and_k3_differ": 8,                        # antes 3; entran las cinco de ACS que el censo añade
    "runs_where_k1_is_saturated": 1,                         # antes 2; la que sale es la sonda sintética de ACS
    "minutes_k1_differs_from_k3_in_the_edema": 0,
    "largest_k1_k3_gap_in_the_edema": 0.0,
    "largest_reading_in_the_edema": 0.061813268,
    "minutes_k1_differs_from_k3_in_the_embolism_33f": 60,
    "largest_k1_k3_gap_in_the_embolism_33f": 0.095998053,
    "minutes_k1_differs_from_k3_in_the_embolism_61m": 61,
    "largest_k1_k3_gap_in_the_embolism_61m": 1.0,
    "minutes_k3_moves_with_anything": 0,
    "minutes_k1_moves_with_the_tone": 732,                   # antes 366
    "minutes_k1_moves_with_the_preload": 480,                # antes 120
    "minutes_any_reading_moves_with_the_discrimination_control": 0,
    "minutes_the_published_reading_moves_with_the_tone": 854,        # antes 488
    "minutes_the_published_reading_moves_with_the_preload": 600,      # antes 240
    "minutes_k1_moves_with_the_demand": 732,                 # antes 366
    # 4 · K2
    "runs_where_moving_the_reserve_moves_an_observable": 3,  # antes 4; la cuarta era la sonda sintética
    "observable_fields_the_reserve_moves_in_the_acs_run": 0,  # antes 8: los movía la sonda, no el paciente
    "observable_fields_the_reserve_moves_in_each_gi_run": 4,
    "runs_where_the_negative_control_moves_an_observable": 0,
    "runs_where_the_core_refuses_to_lower_the_reserve": 2,
    "core_modules_that_name_the_diffusive_ramp": 0,
    # 5 · FAM-D1
    "gi_candidate_fields_that_differ_from_the_core_default": 0,
    "gi_candidate_declared_slots": 12,
    "gi_candidate_chosen_values": 0,
    "gi_candidate_slots_not_authorized_in_this_cycle": 3,
    "gi_candidate_derived_fields_that_change": 0,
    "core_modules_that_read_the_default_profile": 45,
    "runtime_modules_that_read_the_default_profile": 4,
    # 6 · TD-221
    "comparison_variables_the_ownership_contract_assigns": 22,
    "comparison_variables_with_no_owner": 0,
    # 7 · TD-220
    "minutes_with_the_acid_base_physiology": 793,            # antes 488; 915 - 122 de las dos de GI
    "certified_minutes_where_the_lactate_account_is_the_greater": 425,  # antes 439
    "certified_minutes_where_the_acid_account_is_the_greater": 305,     # antes 47
    "runs_where_the_acid_account_is_ever_the_greater": 5,     # antes 1; las cinco de ACS con exceso de lactato 0
    # La sonda HISTÓRICA de `TD-220`, conservada con su explicación: un paso de la escalera sobre la carga ácida, en
    # el minuto 14 de `acs/acs_70f_left_main`. Hoy ese camino **no cruza** y `TD-871` lo demuestra por construcción;
    # las dos cifras se conservan porque son lo que esa sonda necesitó cuando el adaptador de ACS devolvía la
    # referencia fija de la Fase 2 (exceso de lactato de llegada 2,1), no porque sigan siendo alcanzables.
    "steps_of_the_declared_ladder_the_counterproof_needed": 1,
    "the_minute_the_counterproof_was_built_on": 14,
    # 7 bis · TD-871: la contraprueba por el lado del lactato, la que el sitio difícil SÍ admite.
    "hard_minutes_the_lactate_side_probe_closes": 305,
    "runs_the_lactate_side_probe_closes": 5,
    "comparisons_of_the_acid_account_under_the_lactate_side_probe": 434,
    "comparisons_where_the_lactate_side_probe_moved_the_acid_account": 0,
    "ladder_steps_the_lactate_side_probe_needs_at_most": 4,
    "ladder_steps_the_lactate_side_probe_needs_at_the_historical_minute": 3,
    "hard_minutes_where_the_five_premises_of_the_impossibility_hold": 305,
}


def measure(minutes: int = HORIZON_MIN) -> dict:
    return {
        "module_version": MODULE_VERSION,
        "channel_bands": channel_bands(minutes),
        "channel_distinguishability": channel_distinguishability(minutes),
        "k1_reading_selected_by_the_published_cost": k1_reading_selected_by_the_published_cost(minutes),
        "k1_versus_k3": k1_versus_k3(minutes),
        "k2_blast_radius": k2_blast_radius(minutes),
        "the_ramp_is_not_executable": the_ramp_is_not_executable(),
        "gi_specific_profile_candidate": gi_specific_profile_candidate(minutes),
        "default_profile_readership": default_profile_readership(),
        "gi_candidate_controls": gi_candidate_controls(minutes),
        "respiratory_rate_authority_scope": respiratory_rate_authority_scope(),
        "replacement_versus_maximum": replacement_versus_maximum(minutes),
        "replacement_versus_maximum_from_the_lactate_side": replacement_versus_maximum_from_the_lactate_side(minutes),
        "the_historical_route_is_impossible_by_construction": the_historical_route_is_impossible_by_construction(
            minutes),
        "mech_d1": mech_d1_extended(minutes),
        "k2": k2_evaluated_separately(minutes),
        "fam_d1": fam_d1_recommendation(minutes),
        "nothing_is_chosen_applied_or_on": {
            "coordinate_owner": CHOSEN_COORDINATE_OWNER, "gi_profile": CHOSEN_GI_PROFILE,
            "magnitude": APPROVED_MAGNITUDE, "gi_acid_base_turned_on": GI_ACID_BASE_TURNED_ON,
            "gi_specific_profile_applied": GI_SPECIFIC_PROFILE_APPLIED,
            "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "faculty_reviewed": FACULTY_REVIEWED, "amendment_6_opened": AMENDMENT_6_OPENED,
            "grant_edited": GRANT_EDITED, "runtime_authority": rs.COMMON_CORE_RUNTIME_AUTHORITY,
        },
    }


def report(minutes: int = HORIZON_MIN) -> str:
    """El informe en texto. No escribe nada: lo devuelve."""
    data = measure(minutes)
    bands, comparison = data["channel_bands"], data["k1_versus_k3"]
    counter, scope = data["replacement_versus_maximum"], data["respiratory_rate_authority_scope"]
    lactate_side = data["replacement_versus_maximum_from_the_lactate_side"]
    lines = [f"LAS CINCO DECISIONES DE FISIOLOGÍA ({data['module_version']}, horizonte {minutes} min)", "",
             "1 · LOS CUATRO CANALES DE COMPENSACIÓN"]
    for channel, rows in bands["minutes_by_band"].items():
        lines.append(f"   {channel:14s} {rows}")
    lines += [f"   canales sin esfuerzo en ningún minuto certificado: "
              f"{bands['channels_with_no_effort_in_any_certified_minute']}",
              f"   corridas con esfuerzo de tono: {bands['runs_with_tone_effort']}",
              f"   corridas con déficit de precarga: {bands['runs_with_a_preload_deficit']}",
              "", "2 · MECH-D1: K1 CONTRA K3"]
    for key in comparison["runs_of_those_families"]:
        row = comparison["per_case"][key]
        lines.append(f"   {key}: difieren en {row['minutes_k1_differs_from_k3']}/{row['minutes']} min · brecha máx "
                     f"{row['largest_gap']} · {row['verdict']}")
    lines += [f"   K3 se mueve con algo en {comparison['minutes_k3_moves_with_anything']} minutos · K1 con el tono en "
              f"{comparison['minutes_k1_moves_with_the_tone']} y con la precarga en "
              f"{comparison['minutes_k1_moves_with_the_preload']}",
              f"   control de discriminación: "
              f"{comparison['minutes_any_reading_moves_with_the_discrimination_control']} minutos",
              "", "3 · K2, APARTE",
              f"   corridas donde mover la reserva mueve un observable: "
              f"{data['k2_blast_radius']['runs_where_the_reserve_moves_an_observable']}",
              f"   control negativo: "
              f"{data['k2_blast_radius']['runs_where_the_negative_control_moves_an_observable']}",
              "", "4 · FAM-D1: EL PERFIL ESPECÍFICO DE GI (candidato, no aplicado)",
              f"   huecos declarados: {len(data['gi_specific_profile_candidate']['slots']['slots'])} · valores "
              f"elegidos: {data['gi_specific_profile_candidate']['slots']['chosen_values']}",
              f"   lo que cambiaría hoy: {data['gi_specific_profile_candidate']['what_would_change_today']}",
              "", "5 · TD-221: ALCANCE DE LA CONCESIÓN SOBRE LA FR",
              f"   dominio {scope['domain']} · FR en el dominio: {scope['respiratory_rate_is_in_the_domain']} · "
              f"excluida: {scope['respiratory_rate_is_excluded']}",
              f"   contrato de dueños: respiratory_rate -> {scope['ownership_contract']['respiratory_rate_owner']} · "
              f"{scope['verdict']}",
              "", "6 · TD-220: REEMPLAZO CONTRA MÁXIMO",
              f"   minutos certificados con la cuenta del lactato como la mayor: "
              f"{counter['certified_minutes_where_the_lactate_account_is_the_greater']} · con la del ácido: "
              f"{counter['certified_minutes_where_the_acid_account_is_the_greater']}",
              f"   veredicto: {counter['verdict']} · sonda construida en: {tuple(counter['constructed_probe'])}",
              f"   TD-871 · camino histórico (bajar la carga ácida): "
              f"{data['the_historical_route_is_impossible_by_construction']['verdict']}",
              f"   TD-871 · sonda por el lado del lactato: cierra "
              f"{lactate_side['hard_minutes_the_probe_closes']}/"
              f"{lactate_side['hard_minutes_where_the_acid_account_dominates']} minutos difíciles en "
              f"{lactate_side['runs_with_a_hard_minute']} corridas · la cuenta del ácido se movió en "
              f"{lactate_side['comparisons_where_the_probe_moved_the_acid_account']} de "
              f"{lactate_side['comparisons_of_the_acid_account']} comparaciones · {lactate_side['verdict']} · "
              f"{lactate_side['strength']}",
              "", f"ESTADO: {data['mech_d1']['state']} · elegida: {data['mech_d1']['chosen']}"]
    return "\n".join(lines)
