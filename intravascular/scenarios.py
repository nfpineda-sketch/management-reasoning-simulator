"""Los ESCENARIOS del balance efectivo, y el desenlace que **emerge** del mecanismo (`C-D13`, resuelta el 2026-12-29).

QUÉ APRUEBA EL ENCARGO, literal: «la evolución depende del **balance efectivo y del estado del paciente**». Y qué
pide, también literal: «Construye escenarios de **distintas severidades, ritmos de pérdida y tiempos de control**. El
deterioro, la estabilización, la recuperación o la recaída deben **emerger del mecanismo**. **No fuerces ningún
desenlace para producir una enseñanza predeterminada.**»

Y LA ADVERTENCIA QUE ES EL CORAZÓN DEL ENCARGO, literal: «Autoriza horizontes prolongados como experimentos, pero
**no consideres resuelto el problema de escala del sangrado únicamente porque el paciente se deteriore después de
varias horas**.»

CÓMO SE CUMPLE QUE EL DESENLACE **EMERJA**, Y NO SE FUERCE
---------------------------------------------------------
Tres propiedades estructurales, cada una comprobable sobre las fuentes y no prometida:

  1. **Un escenario no tiene campo de desenlace.** `Scenario` declara sus tres ejes y la dosis, y nada más: una
     prueba recorre sus campos y comprueba que ninguno nombra un desenlace. No se puede pedir «un escenario que se
     deteriore» porque no hay dónde escribirlo.
  2. **La rejilla es el producto cartesiano completo.** `grid()` devuelve todas las combinaciones, incluidas las
     aburridas, y `selected_by_outcome` es `False`: ningún escenario se incluye ni se excluye por lo que produzca.
  3. **El clasificador es una función pura de la serie.** `classify` recibe una serie de minutos y valores y no
     recibe el escenario: no puede saber qué «debería» pasar. Su grano no es una tolerancia inventada —es la
     resolución con la que el valor se muestra o se contabiliza— y se declara por canal.

LO QUE ESTA CAPA NO HACE. No elige ninguna tasa, ninguna posición de llegada ni ningún tiempo de control: los tres
ejes son **barridos declarados**, y el estudio reporta lo que sale en cada celda. No toca `clinical_core/`, no
escribe nada, no tiene autoridad y no importa nada del repositorio.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, fields
from typing import Mapping, Sequence

LAYER_VERSION = "P10-SCENARIOS-1"
CANDIDATE = "CANDIDATE"

# == 0 · los tres ejes del encargo, declarados como barridos y no como elecciones ================================
#: EJE 1 · la llegada. Son las tres posiciones de la banda que **la propia familia publica** para el déficit de
#: volumen: no se inventa ninguna. Y conviene decir desde el principio que «más grave» no es un solo número en
#: ellas: la banda mueve a la vez la posición en la curva de precarga y la referencia euvolémica, de modo que el
#: punto más comprometido en la dinámica es el que expresa MENOS mililitros de déficit. Está medido.
ARRIVAL_POSITIONS = ("lower", "midpoint", "upper")
#: EJE 2 · el ritmo de pérdida, en mL/min. El primero es la tasa publicada; los demás son el barrido con que se
#: mide dónde cambia el signo. Ninguno está elegido y la escala absoluta sigue abierta a propósito (`C-D7`).
LOSS_RATES = (2.5, 5.0, 10.0)
#: EJE 3 · el minuto del control definitivo de la fuente. `None` es «nunca dentro del horizonte». Es un eje
#: LOGÍSTICO, no una magnitud fisiológica: dice cuándo ocurre el procedimiento, no qué consigue. Lo que consigue
#: —la fracción residual— es un parámetro que el propio caso declara y que esta capa no toca.
CONTROL_TIMES = (None, 30, 60, 120)
#: La dosis, como el conjunto de órdenes que ya corre la etapa publicada. No es un eje nuevo: es el brazo.
DOSES = ("untreated", "crystalloid_1l", "one_unit", "two_units")
#: Las dosis que un escenario puede nombrar. Es el eje más el brazo combinado, que **no** entra en la rejilla
#: porque no añade ninguna pregunta de `C-D13` y sí multiplica las corridas: se usa sólo como segundo anclaje de la
#: reproducción del libro del cristaloide. Que la rejilla sea el eje y no esta tupla se comprueba por prueba.
ALL_DOSES = DOSES + ("combined",)

AXES = {"arrival_position": ARRIVAL_POSITIONS, "loss_rate_ml_per_min": LOSS_RATES,
        "source_control_minute": CONTROL_TIMES, "dose": DOSES}


class NotPartOfThisGrid(ValueError):
    """Un eje, un escenario o una serie que esta rejilla no representa. Falla cerrado."""


@dataclass(frozen=True)
class Scenario:
    """Un escenario: sus tres ejes y la dosis. **No tiene campo de desenlace, y ésa es la garantía.**"""

    arrival_position: str
    loss_rate_ml_per_min: float
    source_control_minute: int | None
    dose: str

    def __post_init__(self):
        if self.arrival_position not in ARRIVAL_POSITIONS:
            raise NotPartOfThisGrid(f"{self.arrival_position!r} no es una posición de llegada declarada")
        if self.dose not in ALL_DOSES:
            raise NotPartOfThisGrid(f"{self.dose!r} no es una de las dosis declaradas")
        rate = self.loss_rate_ml_per_min
        if isinstance(rate, bool) or not isinstance(rate, (int, float)) or not math.isfinite(float(rate)) \
                or float(rate) < 0:
            raise NotPartOfThisGrid("un ritmo de pérdida es un número finito no negativo")
        at = self.source_control_minute
        if at is not None and (isinstance(at, bool) or not isinstance(at, int) or at < 1):
            raise NotPartOfThisGrid("el minuto del control definitivo es un minuto del encuentro, o None")

    @property
    def key(self) -> str:
        return (f"{self.arrival_position}|{self.loss_rate_ml_per_min}|"
                f"{'none' if self.source_control_minute is None else self.source_control_minute}|{self.dose}")

    def to_dict(self) -> dict:
        return {"arrival_position": self.arrival_position, "loss_rate_ml_per_min": float(self.loss_rate_ml_per_min),
                "source_control_minute": self.source_control_minute, "dose": self.dose, "key": self.key}


#: Los nombres de desenlace, para comprobar que NINGUNO es un campo de `Scenario`.
SCENARIO_FIELD_NAMES = tuple(field.name for field in fields(Scenario))


def grid(*, arrival_positions: Sequence[str] = ARRIVAL_POSITIONS, loss_rates: Sequence[float] = LOSS_RATES,
         control_times: Sequence = CONTROL_TIMES, doses: Sequence[str] = DOSES) -> tuple:
    """El producto cartesiano COMPLETO. Ningún escenario se incluye ni se excluye por lo que produzca."""
    out = []
    for position in arrival_positions:
        for rate in loss_rates:
            for at in control_times:
                for dose in doses:
                    out.append(Scenario(position, float(rate), at, dose))
    return tuple(out)


def grid_declaration() -> dict:
    """Cómo está construida la rejilla, dicho donde una prueba lo pueda leer."""
    made = grid()
    expected = 1
    for values in AXES.values():
        expected *= len(values)
    return {"layer_version": LAYER_VERSION, "axes": {name: list(values) for name, values in AXES.items()},
            "scenario_count": len(made), "cartesian_product_size": expected,
            "every_combination_is_present": len(made) == expected,
            "selected_by_outcome": False,
            "scenario_has_an_outcome_field": any(name in OUTCOMES for name in SCENARIO_FIELD_NAMES),
            "scenario_fields": list(SCENARIO_FIELD_NAMES),
            "nothing_is_chosen_here": True,
            "why_the_axes_are_not_choices": (
                "la posición de llegada son las tres de la banda que la familia ya publica; el ritmo es el barrido "
                "con el que se mide dónde cambia el signo, con la tasa publicada como primer punto; y el minuto del "
                "control es logístico, no fisiológico. Lo que el control CONSIGUE lo declara el propio caso")}


# == 1 · los desenlaces, clasificados desde la SERIE y nunca desde el escenario ==================================
BOUNDARY_STOP = "BOUNDARY_STOP"                      # el núcleo se detuvo en vez de mostrar un pulso sin gasto
NO_DEPARTURE = "NO_DEPARTURE_FROM_ARRIVAL"           # nunca se alejó de la llegada más que el grano
DETERIORATION = "MONOTONE_DETERIORATION"
STABILISATION = "STABILISATION"
RECOVERY = "RECOVERY"
RELAPSE = "RELAPSE_AFTER_IMPROVEMENT"
OUTCOMES = (BOUNDARY_STOP, NO_DEPARTURE, DETERIORATION, STABILISATION, RECOVERY, RELAPSE)

#: EL GRANO POR CANAL, y por qué no es una tolerancia inventada. En los dos casos es la resolución con la que el
#: valor EXISTE para quien lo mira: la presión arterial media se muestra en mmHg enteros en la sala, y el libro de
#: la sangre se lleva en mililitros. Un cambio menor que eso no es un cambio que nadie pueda ver ni contabilizar.
GRAINS = {
    "map": {"grain": 1.0, "units": "mmHg", "why": "la sala muestra la presión arterial media en enteros"},
    "net_ml": {"grain": 1.0, "units": "mL-eq", "why": "el libro de la sangre se lleva en mililitros"},
}


#: Las ventanas con las que se mira si el curso se quedó quieto al final. Son **tres a la vez** a propósito: elegir
#: una sola sería una precisión que nada fundamenta, y el encargo pide alternativas transparentes.
FLAT_TAIL_WINDOWS_MIN = (30, 60, 120)


def grain_for(channel: str) -> float:
    if channel not in GRAINS:
        raise NotPartOfThisGrid(f"{channel!r} no es un canal con grano declarado: {sorted(GRAINS)}")
    return float(GRAINS[channel]["grain"])


def classify(series: Sequence[Mapping], *, channel: str, stopped: bool = False,
             better_is_lower: bool = False) -> dict:
    """El desenlace de UNA serie, leído sólo de la serie. No recibe el escenario y no puede saber qué «debería» pasar.

    `series` son filas `{"minute": int, "value": float}` desde la llegada. El grano del canal decide qué cuenta
    como un cambio; nada más decide. Devuelve la clase **y los rasgos**, porque una etiqueta sola escondería el
    curso: una recuperación que vuelve a girar al final es una recuperación con un giro, y decirlo es más honesto
    que inventarle una sexta clase.
    """
    rows = [{"minute": int(row["minute"]), "value": float(row["value"])} for row in series]
    if not rows:
        raise NotPartOfThisGrid("una serie vacía no tiene desenlace")
    grain = grain_for(channel)
    sign = -1.0 if better_is_lower else 1.0            # «mejor» en unidades orientadas
    arrival = rows[0]["value"] * sign
    oriented = [{"minute": row["minute"], "value": row["value"] * sign} for row in rows]
    best = max(oriented, key=lambda row: row["value"])
    worst = min(oriented, key=lambda row: row["value"])
    end = oriented[-1]
    improved_above_arrival = best["value"] - arrival > grain
    fell_below_arrival = arrival - worst["value"] > grain
    departed = improved_above_arrival or fell_below_arrival
    fell_back_from_best = best["value"] - end["value"] > grain and best["minute"] < end["minute"]
    rose_from_worst = end["value"] - worst["value"] > grain and worst["minute"] < end["minute"]
    # Los giros se cuentan sobre la serie CUANTIZADA al grano del canal, no sobre la serie cruda: así no hace falta
    # ninguna tolerancia distinta de la ya declarada, y el ruido por debajo del grano no inventa giros.
    steps = [math.floor(row["value"] / grain) for row in oriented]
    direction, turning_points = 0, 0
    for before, after in zip(steps, steps[1:]):
        if after == before:
            continue
        moving = 1 if after > before else -1
        if direction and moving != direction:
            turning_points += 1
        direction = moving
    # LA COLA PLANA, como **sensibilidad y no como elección**: si los últimos N minutos no mueven el valor
    # cuantizado al grano. Se reporta para tres ventanas a la vez, porque elegir una sola sería introducir una
    # precisión que nada fundamenta. Es un RASGO, no una clase: un paciente que se deterioró y luego se quedó
    # quieto no es lo mismo que uno que volvió a su llegada, y meterlos en la misma etiqueta los confundiría.
    flat_tail = {}
    for window in FLAT_TAIL_WINDOWS_MIN:
        tail = [step for step, row in zip(steps, oriented) if row["minute"] >= rows[-1]["minute"] - window]
        flat_tail[window] = len(tail) > 1 and len(set(tail)) == 1
    features = {
        "arrival": rows[0]["value"], "end": rows[-1]["value"], "minutes": rows[-1]["minute"],
        "flat_tail_at_the_grain": flat_tail,
        "best": {"minute": best["minute"], "value": best["value"] * sign},
        "worst": {"minute": worst["minute"], "value": worst["value"] * sign},
        "improved_above_arrival": improved_above_arrival, "fell_below_arrival": fell_below_arrival,
        "fell_back_from_its_best": fell_back_from_best, "rose_from_its_worst": rose_from_worst,
        "ends_worse_than_arrival": arrival - end["value"] > grain,
        "ends_better_than_arrival": end["value"] - arrival > grain,
        "turning_points": turning_points, "grain": grain, "channel": channel,
    }
    if stopped:
        outcome = BOUNDARY_STOP
    elif not departed:
        outcome = NO_DEPARTURE
    elif improved_above_arrival and fell_back_from_best:
        outcome = RELAPSE
    elif fell_below_arrival and rose_from_worst:
        outcome = RECOVERY
    elif features["ends_worse_than_arrival"]:
        outcome = DETERIORATION
    else:
        outcome = STABILISATION
    return {"outcome": outcome, "features": features, "layer_version": LAYER_VERSION,
            "read_from": "la serie y nada más: esta función no recibe el escenario"}


def outcome_distribution(readings: Mapping) -> dict:
    """Qué salió en la rejilla, sin curar nada: la cuenta de cada clase, incluidas las que no salieron."""
    counts = {name: 0 for name in OUTCOMES}
    for row in readings.values():
        name = str(dict(row).get("outcome"))
        if name not in counts:
            raise NotPartOfThisGrid(f"{name!r} no es un desenlace declarado")
        counts[name] += 1
    return {"counts": counts, "total": sum(counts.values()),
            "classes_that_did_not_appear": sorted(name for name, value in counts.items() if not value),
            "nothing_was_curated": "la rejilla entera se reporta, incluidas las celdas sin interés docente"}


# == 2 · la advertencia: un horizonte largo NO resuelve la escala ================================================
#: Los umbrales publicados de pérdida sanguínea con los que se contrasta la escala, en mL. Son los de la enseñanza
#: clásica del trauma, con su clase dicha, y traen la inferencia que exigen: **los casos de esta familia no declaran
#: peso**, así que el porcentaje de volemia NO se puede calcular y aquí sólo se usan los mililitros.
PUBLISHED_CLASS_THRESHOLDS_ML = {
    "class_II_onset": {"ml": 750.0, "says": "[PUBLICADO] la clase II de la enseñanza clásica del trauma empieza "
                                            "alrededor del 15 % de la volemia, del orden de 750 mL en un adulto",
                       "inference": "el adulto de referencia de esa tabla es de unos 70 kg y 5 L de volemia; los "
                                    "casos de esta familia NO declaran peso, de modo que el porcentaje de volemia "
                                    "no es calculable y sólo se usa la cifra en mililitros"},
    "class_III_onset": {"ml": 1500.0, "says": "[PUBLICADO] la clase III empieza alrededor del 30 % de la volemia, "
                                              "del orden de 1 500 mL en ese mismo adulto",
                        "inference": "la misma: los casos de esta familia NO declaran peso, así que el porcentaje "
                                     "de volemia no es calculable. Y además la tabla está publicada como "
                                     "orientación, y su validación muestra que los signos no siguen sus escalones "
                                     "con fidelidad"},
}

SCALE_UNRESOLVED = "THE_SCALE_IS_NOT_RESOLVED_BY_A_LONGER_HORIZON"
SCALE_RESOLVED = "THE_ACTIVE_LOSS_REACHES_A_PUBLISHED_THRESHOLD_INSIDE_THE_HORIZON"


def scale_reading(*, loss_rate_ml_per_min: float, published_horizon_min: int, long_horizon_min: int,
                  arrival_deficit_ml: float | None, shed_at_published_horizon_ml: float | None = None) -> dict:
    """Si el ritmo de pérdida tiene la escala de la enfermedad, contrastado con los umbrales publicados.

    Es la respuesta a la advertencia del encargo, y está construida para que no se pueda confundir con ella: un
    paciente que se deteriora al cabo de cuatro horas demuestra que **el mecanismo del balance funciona**; no
    demuestra que el **ritmo** sea el de una hemorragia digestiva alta grave. Las dos cosas son separables y aquí
    se separan.
    """
    rate = float(loss_rate_ml_per_min)
    if not math.isfinite(rate) or rate <= 0:
        raise NotPartOfThisGrid("un ritmo de pérdida con el que medir la escala es positivo")
    shed_published = (rate * int(published_horizon_min) if shed_at_published_horizon_ml is None
                      else float(shed_at_published_horizon_ml))
    thresholds = {}
    for name, row in PUBLISHED_CLASS_THRESHOLDS_ML.items():
        minutes = float(row["ml"]) / rate
        thresholds[name] = {
            "threshold_ml": float(row["ml"]), "minutes_to_reach_it": minutes,
            "inside_the_published_horizon": minutes <= int(published_horizon_min),
            "inside_the_long_horizon": minutes <= int(long_horizon_min),
            "hours_to_reach_it": minutes / 60.0,
            "implied_rate_to_reach_it_inside_the_published_horizon":
                float(row["ml"]) / float(int(published_horizon_min)),
            "says": row["says"], "inference": row["inference"],
        }
    verdict = (SCALE_RESOLVED if any(row["inside_the_published_horizon"] for row in thresholds.values())
               else SCALE_UNRESOLVED)
    return {
        "layer_version": LAYER_VERSION, "loss_rate_ml_per_min": rate,
        "published_horizon_min": int(published_horizon_min), "long_horizon_min": int(long_horizon_min),
        "shed_at_the_published_horizon_ml": shed_published,
        "shed_at_the_long_horizon_ml": rate * int(long_horizon_min),
        "arrival_deficit_ml": None if arrival_deficit_ml is None else float(arrival_deficit_ml),
        "minutes_for_the_loss_to_equal_the_arrival_deficit":
            None if not arrival_deficit_ml else float(arrival_deficit_ml) / rate,
        "share_of_the_arrival_deficit_added_by_the_published_horizon":
            None if not arrival_deficit_ml else shed_published / float(arrival_deficit_ml),
        "published_thresholds": thresholds,
        "verdict": verdict,
        "what_a_long_horizon_does_prove": ("que el mecanismo del balance efectivo produce deterioro cuando la "
                                           "pérdida supera a lo retenido: eso queda demostrado y no se discute"),
        "what_it_does_not_prove": ("que el ritmo sea el de la enfermedad. Son dos cosas distintas y la segunda "
                                   "sigue abierta en `C-D7`: alargar el reloj no cambia una tasa"),
        "status": CANDIDATE,
    }


def declared() -> dict:
    """Todo lo que esta capa declara, sin correr nada del núcleo."""
    return {"layer_version": LAYER_VERSION, "grid": grid_declaration(), "outcomes": list(OUTCOMES),
            "grains": {name: dict(row) for name, row in GRAINS.items()},
            "published_thresholds": {name: dict(row) for name, row in PUBLISHED_CLASS_THRESHOLDS_ML.items()},
            "the_outcome_is_never_an_input": True,
            "what_this_is_not": ("ni calibración clínica, ni parámetro aprobado, ni autoridad, ni pantalla, ni "
                                 "revisión docente: los ejes son barridos y el desenlace se lee de la serie")}
