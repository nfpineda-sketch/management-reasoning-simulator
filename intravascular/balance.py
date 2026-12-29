"""El balance intravascular EFECTIVO: lo administrado contra lo retenido, y qué haría falta para que no mejore.

EL PRINCIPIO APROBADO, literal (mandato del 2026-12-29, punto 4): «No fuerces una mejoría por transfusión si el
sangrado y el estado fisiológico explican que el paciente continúe deteriorándose. Este principio queda aprobado.
**Las magnitudes no fundamentadas permanecen como candidatas.**»

LO QUE ESTE MÓDULO HACE. Tres cosas, y ninguna es elegir un número:

  1. **La retención por ruta**: lo administrado contra lo que entró y sigue dentro, con su cociente. Medido, no
     supuesto: el cristaloide tiene modelo de retención (`effective_ml_per_ml`, `transient_share`, `leak_tau_min`)
     y los glóbulos **no tienen ninguno** —cada mL transfundido se retiene por construcción—. La asimetría está
     declarada, no corregida: corregirla sería elegir una magnitud.
  2. **El punto de equilibrio, como RELACIÓN y no como cifra**: el volumen retenible administrado contra la
     pérdida acumulada. `break_even` devuelve el minuto en que se cruzan **cuando la relación lo determina**, y
     dice de qué términos depende. Ninguno de esos términos se elige aquí.
  3. **La lectura del deterioro**, por ramas separadas. Medido: con el balance de vuelta en cero, la presión, el
     gasto y el relleno vuelven EXACTAMENTE a la llegada, y la entrega, el lactato, la frecuencia y la
     hemoglobina **no**. Así que el deterioro no es una sola cosa, y esta lectura no lo resume en un número.

LO QUE NO HACE. No elige la tasa de sangrado, ni el volumen por unidad, ni el horizonte, ni la efectividad del
cristaloide. No escribe nada, no toca ninguna autoridad y no importa nada del repositorio.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

LAYER_VERSION = "P9-BALANCE-1"
#: Ruido de coma flotante. Una diferencia menor que esto no es una diferencia.
EPS = 1e-9

#: Estado de toda magnitud que esta capa necesita y que nadie aprobó. El mandato lo fija: «Las magnitudes no
#: fundamentadas permanecen como candidatas».
CANDIDATE = "CANDIDATE"

#: Las dos ramas en que el deterioro se separa, MEDIDAS y no declaradas (ver el módulo de análisis):
#:   * `BALANCE_BRANCH` vuelve exactamente a la llegada cuando el balance vuelve a cero;
#:   * `HISTORY_BRANCH` no vuelve: arrastra lo que pasó.
BALANCE_BRANCH = ("sbp", "dbp", "map", "output_rel", "crt_s")
HISTORY_BRANCH = ("delivery_rel", "lactate", "monitor_rate_bpm", "respiratory_rate", "hb", "debt")

IMPROVED, UNCHANGED, DETERIORATED, NOT_READ = "IMPROVED", "UNCHANGED", "DETERIORATED", "NOT_READ"
#: Hacia dónde va «mejor» en cada variable. Es convención de lectura, no fisiología: `crt_s` mejora bajando.
BETTER_IS_LOWER = frozenset({"crt_s", "lactate", "monitor_rate_bpm", "respiratory_rate", "debt"})


class NotPartOfThisBalance(ValueError):
    """Lo que este balance no representa falla cerrado."""


@dataclass(frozen=True)
class Route:
    """Una ruta de administración, con su modelo de retención tal como el núcleo lo declara.

    `retention_model` dice si la ruta TIENE modelo. `None` no es cero: es «el núcleo no modela una pérdida de esta
    ruta», que es el caso de los glóbulos, y decirlo así es el punto.
    """

    key: str
    label: str
    ml_per_order_unit: float          # mL por unidad de orden (1 mL de cristaloide = 1; 1 unidad de glóbulos = N)
    retention_model: tuple | None     # los nombres de los parámetros del modelo, o None si no hay modelo
    provenance: str

    def to_dict(self) -> dict:
        return {"key": self.key, "label": self.label, "ml_per_order_unit": self.ml_per_order_unit,
                "retention_model": list(self.retention_model) if self.retention_model else None,
                "has_a_retention_model": self.retention_model is not None, "provenance": self.provenance,
                "status": CANDIDATE}


def routes(*, ml_per_red_cell_unit: float, crystalloid_model: Sequence[str]) -> dict:
    """Las dos rutas, con el volumen por unidad que el LLAMADOR lee del núcleo. Aquí no hay ninguna constante."""
    if not math.isfinite(float(ml_per_red_cell_unit)) or float(ml_per_red_cell_unit) <= 0:
        raise NotPartOfThisBalance("el volumen por unidad de glóbulos es un número positivo del núcleo")
    return {
        "crystalloid": Route("crystalloid", "cristaloide", 1.0, tuple(crystalloid_model),
                             "clinical_core.interventions.fluids.Crystalloid, con los literales que el adaptador "
                             "heredado traduce del motor de familias"),
        "red_cells": Route("red_cells", "glóbulos rojos", float(ml_per_red_cell_unit), None,
                           "clinical_core.interventions.fluids.PackedRedCells: declara volumen por unidad y "
                           "concentración de la unidad, y NINGÚN parámetro de retención"),
    }


def route_retention(*, administered: Mapping, retained: Mapping, routes_by_key: Mapping) -> dict:
    """Lo administrado contra lo retenido, ruta por ruta, con el cociente y lo que el cociente NO dice."""
    out = {}
    pairs = (("crystalloid", float(administered.get("crystalloid_ml") or 0.0), retained.get("crystalloid_ml")),
             ("red_cells", float(administered.get("red_cell_units") or 0.0)
              * float(routes_by_key["red_cells"].ml_per_order_unit), retained.get("red_cells_ml")))
    for key, given_ml, kept in pairs:
        kept_ml = None if kept is None else float(kept)
        out[key] = {
            "administered_ml": given_ml,
            "retained_ml": kept_ml,
            "retained_share": (None if not given_ml or kept_ml is None
                               else round(kept_ml / given_ml, 6)),
            "not_retained_ml": (None if not given_ml or kept_ml is None else round(given_ml - kept_ml, 6)),
            "has_a_retention_model": routes_by_key[key].retention_model is not None,
        }
    out["what_the_share_does_not_say"] = (
        "el cociente es la CONTRIBUCIÓN de la ruta al volumen circulante, no «cuánto queda de este litro»: la "
        "pérdida activa sale del volumen común y no se atribuye a una ruta")
    return out


def effective_balance(*, retained: Mapping, prior_deficit_ml: float | None) -> dict:
    """El balance efectivo: la desviación respecto de la llegada y, si hay referencia, la distancia a euvolemia.

    Las dos cosas son distintas y conviene no mezclarlas: el núcleo integra la desviación respecto de la LLEGADA, y
    el déficit previo es lo que separa esa llegada de la referencia euvolémica del caso.
    """
    net = retained.get("net_ml")
    net = None if net is None else float(net)
    deficit = None if prior_deficit_ml is None else float(prior_deficit_ml)
    return {
        "net_vs_arrival_ml": net,
        "prior_deficit_ml": deficit,
        "net_vs_euvolaemia_ml": (None if net is None or deficit is None else round(net - deficit, 6)),
        "at_arrival": net is not None and abs(net) <= EPS,
        "below_arrival": net is not None and net < -EPS,
        "above_arrival": net is not None and net > EPS,
        "note": ("`net_vs_arrival_ml` es lo que el núcleo integra; `net_vs_euvolaemia_ml` sólo existe cuando el "
                 "caso declara su referencia euvolémica, y sin ella el déficit existe y no se puede expresar"),
    }


def break_even(*, administered: Mapping, routes_by_key: Mapping, loss_rate_ml_per_min: float | None,
               elapsed_min: int | None) -> dict:
    """El punto de equilibrio como RELACIÓN, nunca como cifra elegida.

    La relación es: `volumen retenible administrado` contra `tasa de pérdida × minutos`. Devuelve el minuto en que
    se cruzan **cuando los términos lo determinan**, y dice de qué términos depende para que se vea que ninguno se
    elige aquí. Cuál de ellos mover —la tasa, la dosis, el volumen por unidad o el horizonte— es la decisión
    clínica, y esta función no la toma.
    """
    units = float(administered.get("red_cell_units") or 0.0)
    per_unit = float(routes_by_key["red_cells"].ml_per_order_unit)
    retainable = units * per_unit                       # los glóbulos, cuya retención el núcleo no modela
    rate = None if loss_rate_ml_per_min is None else float(loss_rate_ml_per_min)
    minutes = None
    if rate is not None and rate > EPS and retainable > EPS:
        minutes = retainable / rate
    return {
        "retainable_administered_ml": round(retainable, 6),
        "loss_rate_ml_per_min": rate,
        "loss_at_elapsed_ml": (None if rate is None or elapsed_min is None else round(rate * int(elapsed_min), 6)),
        "break_even_minute": None if minutes is None else round(minutes, 6),
        "already_past_it": (None if minutes is None or elapsed_min is None else bool(int(elapsed_min) > minutes)),
        "depends_on": ("the ordered dose", "the volume per unit", "the active loss rate and its residual fraction",
                       "the elapsed time"),
        "none_of_them_is_chosen_here": True,
        "status": CANDIDATE,
        "why_candidate": ("ninguno de los cuatro términos está aprobado clínicamente: el volumen por unidad y la "
                          "concentración de la unidad son provisionales en el propio núcleo, y la escala absoluta "
                          "de la tasa es C-D7, abierta a propósito"),
    }


def _direction(key: str, arrival: float, now: float) -> str:
    delta = now - arrival
    if abs(delta) <= EPS:
        return UNCHANGED
    worse = delta > 0 if key in BETTER_IS_LOWER else delta < 0
    return DETERIORATED if worse else IMPROVED


def deterioration(*, arrival: Mapping, now: Mapping) -> dict:
    """Si el paciente está mejor, igual o peor que a su llegada, POR RAMAS y nunca en un número.

    Las dos ramas no se promedian: el mandato pide que la respuesta dependa del estado fisiológico **y** del
    balance, y están medidas como dos cosas distintas. Un resumen único las escondería.
    """
    rows, branches = {}, {"balance": BALANCE_BRANCH, "history": HISTORY_BRANCH}
    verdicts: dict = {}
    for branch, keys in branches.items():
        found = {}
        for key in keys:
            a, b = arrival.get(key), now.get(key)
            if not isinstance(a, (int, float)) or not isinstance(b, (int, float)) \
                    or isinstance(a, bool) or isinstance(b, bool):
                found[key] = NOT_READ
                continue
            found[key] = _direction(key, float(a), float(b))
            rows[key] = {"arrival": float(a), "now": float(b), "delta": round(float(b) - float(a), 6),
                         "reading": found[key]}
        states = {value for value in found.values() if value != NOT_READ}
        verdicts[branch] = {
            "per_variable": found,
            "every_variable_read": not any(value == NOT_READ for value in found.values()),
            "verdict": (NOT_READ if not states else
                        (DETERIORATED if DETERIORATED in states and IMPROVED not in states else
                         (IMPROVED if IMPROVED in states and DETERIORATED not in states else
                          (UNCHANGED if states == {UNCHANGED} else "MIXED")))),
        }
    return {"branches": verdicts, "variables": rows,
            "no_single_number": "las dos ramas no se promedian: el promedio escondería la que importa"}


def measured(*, quantities: Mapping, routes_by_key: Mapping, loss_rate_ml_per_min: float | None,
             elapsed_min: int | None, arrival: Mapping, now: Mapping) -> dict:
    """Todo el balance de un minuto, con las ocho cantidades ya leídas por `quantities.reading`."""
    return {
        "layer_version": LAYER_VERSION,
        "routes": {key: route.to_dict() for key, route in routes_by_key.items()},
        "retention": route_retention(administered=quantities["administered"], retained=quantities["retained"],
                                     routes_by_key=routes_by_key),
        "balance": effective_balance(retained=quantities["retained"],
                                     prior_deficit_ml=quantities["prior_deficit"]["arrival_volume_deficit_ml"]),
        "break_even": break_even(administered=quantities["administered"], routes_by_key=routes_by_key,
                                 loss_rate_ml_per_min=loss_rate_ml_per_min, elapsed_min=elapsed_min),
        "deterioration": deterioration(arrival=arrival, now=now),
    }
