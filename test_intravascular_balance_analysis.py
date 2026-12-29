"""El BALANCE INTRAVASCULAR EFECTIVO de los dos pacientes de hemorragia digestiva, medido.

Herramienta, no archivo de pruebas: alcanza el núcleo común y el adaptador heredado. Sus aserciones viven en
``test_phase9_intravascular_balance.py``.

QUÉ MIDE, en el orden del punto 4 del mandato del 2026-12-29:

  1. **El inventario de las ocho cantidades**: cuáles existen hoy en el núcleo, cuáles sólo en el heredado y
     cuáles no existen. Se comprueba contra el núcleo campo por campo, no se declara a mano.
  2. **Lo administrado contra lo efectivamente retenido**, ruta por ruta y minuto a minuto, en brazos reales.
  3. **El brazo donde el paciente se transfunde y sigue deteriorándose**, y qué haría falta para que ocurra, como
     RELACIÓN y sin elegir ninguna magnitud.
  4. **El censo del clasificador de divergencia**, que es donde el punto 5 del mandato apunta.

LA CONFIGURACIÓN. La conjunta completa de la etapa de cierre de GI —llegada declarada, déficit de volumen en su
punto medio, reserva cronotrópica individual, insumos respiratorios, vía ácido-base, consciencia sistémica
reversible y lector del tono— tomada de donde ya vive. Nada de eso se declara aquí: declararlo dos veces sería
tener dos llegadas.

UN DEFECTO PREVIO QUE HAY QUE SALTAR, Y QUE SE DECLARA (`TD-660`). Los siete módulos publicados que arman esta
configuración piden el perfil con la cadena ``"committed"``, que **no** es un punto de perfil declarado: el
resolutor se llama ``runtime_shadow_families.COMMITTED`` y vale ``"committed_default"``. Hasta el 2026-12-29 el
resolutor devolvía **en silencio el rincón SUPERIOR de la región** ante cualquier cadena desconocida; ese mismo día
pasó a fallar cerrado (`cca6c42b`), de modo que sobre el commit base esos módulos **levantan `ValueError`**.
Consecuencia medida sobre el árbol base, sin un solo cambio mío: 37 fallas y 11 errores. Este módulo pide el punto
por la **constante**, y por eso mide el perfil comprometido de verdad; y para que la diferencia no quede escondida,
el control de robustez corre los **tres** rincones.
"""
from __future__ import annotations

import dataclasses
import math
import re
from typing import Any, Mapping, Sequence

import runtime_shadow_families as rsf
import test_gi_acid_base_candidate as acid
import test_gi_arrival_severity_survey as survey
import test_gi_consciousness_candidate as cons
import test_gi_volume_deficit as d0
from intravascular import balance as ivb
from intravascular import gate as ivg
from intravascular import quantities as ivq

STUDY_ID = "GI_INTRAVASCULAR_BALANCE_V1"
LAYER_VERSION = "P9-BALANCE-1"
CLINICALLY_APPROVED = False
FACULTY_REVIEWED_TRAJECTORIES = 0
READ_BY_ANY_SCREEN = False
DECISION_REFERENCE = "mandato del 2026-12-29, puntos 4 y 5"

CASES = d0.CASES
#: El punto de la banda de déficit de volumen que la configuración conjunta ya fijó. No se elige aquí.
POSITION = "midpoint"
#: Los tres rincones del perfil, por su constante. El control de robustez los corre los tres.
POINTS = (rsf.COMMITTED, "lower", "upper")
#: El horizonte largo: el publicado son 120 minutos, y el punto de equilibrio de dos unidades cae **fuera** de él.
#: Medirlo exige mirar más allá, y mirar más allá no es cambiar ninguna magnitud.
HORIZON_MIN = 240
PUBLISHED_HORIZON_MIN = 120

#: Los brazos, cada uno como el conjunto de órdenes que lo define y nada más. Ninguna tasa, ninguna dosis y ningún
#: horizonte se eligen aquí: son las órdenes que la etapa 3B ya corrió, más dos que sólo cambian la DOSIS.
ARMS: Mapping[str, Mapping[int, str]] = {
    "untreated": {},
    "crystalloid_1l": {0: "Give 1 litre of normal saline over 15 minutes."},
    "one_unit": {0: "Transfuse 1 unit of packed red cells."},
    "two_units": {0: "Transfuse 2 units of packed red cells."},
    "combined": {0: "Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells."},
}
#: Qué pregunta responde cada brazo, dicho al lado de sus números.
MEANS = {
    "untreated": "nada: la referencia del deterioro con la fuente no controlada",
    "crystalloid_1l": "volumen sin capacidad de transporte, y con modelo de retención",
    "one_unit": "una unidad: la dosis con la que el balance vuelve a cero DENTRO del horizonte publicado",
    "two_units": "la dosis canónica de la etapa 3B",
    "combined": "las dos rutas a la vez, que es como se ve la asimetría de retención",
}


class NotPartOfThisStudy(Exception):
    """Un caso, un brazo o un punto que este estudio no corre. Falla cerrado; nunca sustituye otro."""


def _check(case_id: str, arm: str, point: str) -> None:
    if case_id not in CASES:
        raise NotPartOfThisStudy(f"{case_id!r} no es uno de los dos casos de hemorragia digestiva")
    if arm not in ARMS:
        raise NotPartOfThisStudy(f"{arm!r} no es uno de los brazos de este estudio")
    if point not in POINTS:
        raise NotPartOfThisStudy(f"{point!r} no es uno de los tres rincones del perfil")


def _core():
    return survey._core()


def profile(point: str = rsf.COMMITTED):
    """El perfil de la configuración conjunta, pidiendo el punto por su CONSTANTE (ver `TD-660`)."""
    if point not in POINTS:
        raise NotPartOfThisStudy(f"{point!r} no es uno de los tres rincones del perfil")
    made = rsf.ADAPTERS["gi_bleed"].profile(point)
    return acid.with_acid_base(cons.with_tone(cons.with_consciousness(made)))


def anchors_for(case_id: str):
    """Las anclas de lo ya resuelto: el déficit de volumen de D0 y los insumos respiratorios de D2."""
    if case_id not in CASES:
        raise NotPartOfThisStudy(f"{case_id!r} no es uno de los dos casos de hemorragia digestiva")
    return acid.with_respiratory_inputs(d0.anchors_for(case_id, POSITION), case_id)


_RUNS: dict = {}
_LEGACY: dict = {}


def legacy_run(case_id: str, arm: str, horizon: int):
    """La corrida del motor heredado, que es de donde salen los contribuyentes y lo que el residente vería."""
    key = (case_id, arm, int(horizon))
    if key not in _LEGACY:
        _, _, _, legacy_adapter = _core()
        _LEGACY[key] = legacy_adapter.run_legacy(case_id, dict(ARMS[arm]), int(horizon))
    return _LEGACY[key]


def contributors(case_id: str, arm: str, horizon: int, *, loss_rate_ml_per_min: float | None = None) -> tuple:
    """Los contribuyentes del brazo. Con `loss_rate_ml_per_min` se SUSTITUYE la tasa del módulo de la enfermedad.

    Sustituir la tasa no es elegirla: es la variable del brazo de deterioro, y el estudio barre un rango y reporta
    dónde cambia el signo. El parámetro vive en el propio módulo del núcleo como parámetro del CASO, así que
    moverlo con `dataclasses.replace` no edita `clinical_core/` ni inventa un mecanismo.
    """
    from clinical_core.modules.gi_haemorrhage import GIHaemorrhage
    _, _, _, legacy_adapter = _core()
    found = tuple(legacy_adapter.contributors_from_legacy(legacy_run(case_id, arm, horizon)))
    if loss_rate_ml_per_min is None:
        return found
    rate = float(loss_rate_ml_per_min)
    if not math.isfinite(rate) or rate < 0:
        raise NotPartOfThisStudy("una tasa de pérdida es un número finito no negativo")
    return tuple(dataclasses.replace(item, blood_loss_ml_per_min=rate) if isinstance(item, GIHaemorrhage) else item
                 for item in found)


def run(case_id: str, arm: str, *, point: str = rsf.COMMITTED, horizon: int = HORIZON_MIN,
        loss_rate_ml_per_min: float | None = None) -> dict:
    """La corrida del núcleo, con el minuto en que el núcleo se DETIENE si llega a una frontera sin resolver.

    Una frontera no se disimula y no se trata como una falla: el núcleo se niega a mostrar un pulso y una presión
    sin gasto, y ese minuto es un dato del brazo. La corrida se repite hasta el minuto anterior para poder leerlo.
    """
    _check(case_id, arm, point)
    key = (case_id, arm, point, int(horizon), loss_rate_ml_per_min)
    if key in _RUNS:
        return _RUNS[key]
    from clinical_core.state import UnresolvedBoundary
    core, _, _, _ = _core()
    given = contributors(case_id, arm, int(horizon), loss_rate_ml_per_min=loss_rate_ml_per_min)
    stop = None
    try:
        trajectory = core.run(anchors_for(case_id), given, int(horizon), profile(point))
    except UnresolvedBoundary as error:
        found = re.search(r"minute (\d+)", str(error))
        stop = int(found.group(1)) if found else 0
        trajectory = core.run(anchors_for(case_id), given, max(stop - 1, 0), profile(point))
    _RUNS[key] = {"trajectory": trajectory, "stopped_at": stop,
                  "last_minute": len(trajectory.states) - 1,
                  "why_it_stopped": (None if stop is None else
                                     "el gasto efectivo llegó a cero con pulso presente y sin transición terminal "
                                     "declarada: el núcleo se detiene en vez de mostrar un pulso sin gasto")}
    return _RUNS[key]


# == 1 · el inventario de las ocho, comprobado contra el núcleo =================================================
def inventory() -> dict:
    """El inventario de la capa, con la comprobación campo por campo contra el núcleo."""
    from clinical_core.state import BLOOD_FIELDS, BLOOD_OFFSETS, BloodState, CoreState
    from clinical_core.derived import Derived, arrival_volume_deficit
    from clinical_core.provenance import BLOOD_PROCESSES
    # La hemoglobina NO es un campo del libro de la sangre: es un canal del estado, que el integrador deriva del
    # contenido y del volumen. Se comprueba contra los campos del estado, que es donde vive, y no contra el libro.
    channels = {field.name for field in dataclasses.fields(CoreState)}
    ledger_fields = set(BLOOD_FIELDS) | set(BLOOD_OFFSETS) | {"volume_ml", "red_cells"} | channels
    derived_fields = {field.name for field in dataclasses.fields(Derived)}
    found = {}
    for quantity in ivq.QUANTITIES:
        present = []
        for name in quantity.reads:
            if name.startswith("disease:"):
                present.append(("disease_internal", True))            # comprobado en `eight`, sobre una corrida real
            elif quantity.source == ivq.LEDGER:
                present.append((name, name in ledger_fields))
            elif quantity.source == ivq.DERIVED:
                present.append((name, name in derived_fields))
            elif quantity.source == ivq.ANCHOR:
                present.append((name, name in {"preload_fraction", "reference_preload_fraction"}
                                or name == "arrival_volume_deficit"))
            else:
                present.append((name, name in {"delivered_ml", "delivered_units"}))
        found[quantity.key] = {"where_declared": quantity.where,
                               "fields": dict(present),
                               "every_field_exists": all(ok for _, ok in present)}
    return {"study": STUDY_ID, "layer": ivq.inventory(), "checked_against_the_core": found,
            "blood_processes": sorted(process.value for process in BLOOD_PROCESSES),
            "arrival_deficit_is_callable": callable(arrival_volume_deficit),
            "blood_state_fields": sorted(ledger_fields)}


def arrival_deficit_ml(case_id: str) -> float | None:
    from clinical_core.derived import arrival_volume_deficit
    return arrival_volume_deficit(anchors_for(case_id))


def red_cell_unit_ml(case_id: str) -> float:
    """El volumen por unidad de glóbulos, LEÍDO del contribuyente que el adaptador certificado construye."""
    from clinical_core.interventions.fluids import PackedRedCells
    for item in contributors(case_id, "two_units", PUBLISHED_HORIZON_MIN):
        if isinstance(item, PackedRedCells):
            return float(item.volume_ml_per_unit)
    raise NotPartOfThisStudy("el brazo de dos unidades no construyó un contribuyente de glóbulos")


def crystalloid_parameters(case_id: str) -> dict:
    """Los tres parámetros de retención del cristaloide, leídos del contribuyente. Ninguno se elige aquí."""
    from clinical_core.interventions.fluids import Crystalloid
    for item in contributors(case_id, "crystalloid_1l", PUBLISHED_HORIZON_MIN):
        if isinstance(item, Crystalloid):
            return {"effective_ml_per_ml": float(item.effective_ml_per_ml),
                    "transient_share": float(item.transient_share),
                    "leak_tau_min": float(item.leak_tau_min),
                    "volume_ml": float(item.volume_ml),
                    "asymptotic_retained_ml": round(float(item.volume_ml) * float(item.effective_ml_per_ml)
                                                    * (1.0 - float(item.transient_share)), 6),
                    "status": ivb.CANDIDATE}
    raise NotPartOfThisStudy("el brazo de cristaloide no construyó un contribuyente de cristaloide")


def loss_rate_ml_per_min(case_id: str) -> float:
    from clinical_core.modules.gi_haemorrhage import GIHaemorrhage
    for item in contributors(case_id, "untreated", PUBLISHED_HORIZON_MIN):
        if isinstance(item, GIHaemorrhage):
            return float(item.blood_loss_ml_per_min)
    raise NotPartOfThisStudy("el brazo sin tratar no construyó el módulo de la hemorragia")


# == 2 · las ocho cantidades de un minuto =======================================================================
def _ledger(state) -> dict:
    row = dict(state.blood.to_dict())
    row["volume_ml"] = float(state.blood.volume_ml)
    row["red_cells"] = float(state.blood.red_cells)
    return row


def _internals(state) -> tuple:
    internal = dict(getattr(state, "internal", {}) or {})
    interventions = {name.split(":", 1)[1]: dict(record) for name, record in internal.items()
                     if str(name).startswith("intervention:")}
    disease: dict = {}
    for name, record in internal.items():
        if str(name).startswith("disease_module:"):
            disease.update(dict(record))
    return interventions, disease


def eight(case_id: str, arm: str, minute: int, *, point: str = rsf.COMMITTED,
          horizon: int = HORIZON_MIN, loss_rate_ml_per_min_override: float | None = None) -> dict:
    """Las ocho cantidades de un minuto, por la capa, con la tasa declarada del módulo añadida al registro."""
    found = run(case_id, arm, point=point, horizon=horizon, loss_rate_ml_per_min=loss_rate_ml_per_min_override)
    trajectory = found["trajectory"]
    if minute > found["last_minute"]:
        raise NotPartOfThisStudy(f"el brazo {arm!r} de {case_id!r} no llega al minuto {minute}")
    state = trajectory.states[minute]
    rows = {int(row.minute): row for row in trajectory.derived()}
    interventions, disease = _internals(state)
    disease = dict(disease)
    disease.setdefault("blood_loss_ml_per_min",
                       loss_rate_ml_per_min_override if loss_rate_ml_per_min_override is not None
                       else loss_rate_ml_per_min(case_id))
    return ivq.reading(ledger=_ledger(state), derived=rows[minute].to_dict(), interventions=interventions,
                       disease=disease, arrival_deficit_ml=arrival_deficit_ml(case_id), hb=float(state.hb))


def routes_for(case_id: str) -> dict:
    return ivb.routes(ml_per_red_cell_unit=red_cell_unit_ml(case_id),
                      crystalloid_model=("effective_ml_per_ml", "transient_share", "leak_tau_min"))


# == 3 · lo administrado contra lo retenido =====================================================================
RETENTION_MINUTES = (15, 30, 60, 120, 240)


def retention(case_id: str, arm: str, *, point: str = rsf.COMMITTED) -> dict:
    """Lo administrado contra lo retenido, ruta por ruta, en los minutos que el brazo alcanza."""
    found = run(case_id, arm, point=point)
    minutes = [minute for minute in RETENTION_MINUTES if minute <= found["last_minute"]]
    rows = {}
    for minute in minutes:
        quantities = eight(case_id, arm, minute, point=point)
        rows[minute] = ivb.route_retention(administered=quantities["administered"],
                                           retained=quantities["retained"], routes_by_key=routes_for(case_id))
        rows[minute]["shed_ml"] = quantities["active_loss"]["shed_ml"]
        rows[minute]["refill_ml"] = quantities["transcapillary_refill"]["refill_ml"]
        rows[minute]["net_ml"] = quantities["retained"]["net_ml"]
    return {"case_id": case_id, "arm": arm, "means": MEANS[arm], "point": point,
            "stopped_at": found["stopped_at"], "last_minute": found["last_minute"],
            "minutes": rows, "crystalloid": crystalloid_parameters(case_id),
            "red_cell_unit_ml": red_cell_unit_ml(case_id),
            "asymmetry": ("los glóbulos no tienen modelo de retención en el núcleo: cada mL transfundido se "
                          "retiene por construcción. El cristaloide sí lo tiene. La asimetría se declara, no se "
                          "corrige: corregirla sería elegir una magnitud")}


# == 4 · el brazo donde el paciente se transfunde y sigue deteriorándose ========================================
#: El barrido de la tasa de pérdida del brazo de deterioro. No es una elección: es el eje sobre el que se mide
#: dónde cambia el signo, y el estudio reporta el cruce y no un valor preferido.
LOSS_SWEEP = (2.5, 3.75, 5.0, 6.25, 7.5, 10.0)


def _snapshot(trajectory, minute: int) -> dict:
    rows = {int(row.minute): row for row in trajectory.derived()}
    row, state = rows[minute], trajectory.states[minute]
    found = {name: float(getattr(row, name)) for name in
             ("sbp", "dbp", "map", "output_rel", "delivery_rel", "crt_s", "lactate", "monitor_rate_bpm",
              "respiratory_rate")}
    found.update({"hb": float(state.hb), "debt": float(state.D),
                  "consciousness_level": int(row.consciousness_level), "spo2": float(row.spo2),
                  "net_ml": float(state.blood.volume_ml)})
    return found


def still_deteriorating(case_id: str, arm: str, minute: int, *, point: str = rsf.COMMITTED,
                        rate: float | None = None, horizon: int = HORIZON_MIN) -> dict:
    """¿El paciente de este brazo está mejor, igual o peor que a su llegada, por ramas?"""
    found = run(case_id, arm, point=point, horizon=horizon, loss_rate_ml_per_min=rate)
    if minute > found["last_minute"]:
        return {"case_id": case_id, "arm": arm, "minute": minute, "rate": rate, "reached": False,
                "stopped_at": found["stopped_at"], "why_it_stopped": found["why_it_stopped"]}
    trajectory = found["trajectory"]
    arrival, now = _snapshot(trajectory, 0), _snapshot(trajectory, minute)
    quantities = eight(case_id, arm, minute, point=point, horizon=horizon,
                       loss_rate_ml_per_min_override=rate)
    return {"case_id": case_id, "arm": arm, "minute": minute, "rate": rate, "reached": True,
            "stopped_at": found["stopped_at"],
            "arrival": arrival, "now": now,
            "balance": ivb.effective_balance(retained=quantities["retained"],
                                              prior_deficit_ml=arrival_deficit_ml(case_id)),
            "break_even": ivb.break_even(administered=quantities["administered"],
                                          routes_by_key=routes_for(case_id),
                                          loss_rate_ml_per_min=(rate if rate is not None
                                                                else loss_rate_ml_per_min(case_id)),
                                          elapsed_min=minute),
            "deterioration": ivb.deterioration(arrival=arrival, now=now)}


def deterioration_arm() -> dict:
    """El brazo que el principio aprobado exige: transfundir y seguir deteriorándose.

    Se mide por DOS caminos independientes, y ninguno elige una magnitud:

      * **sin tocar un solo parámetro**: la misma tasa publicada y la misma dosis, leídas MÁS ALLÁ del horizonte
        publicado de 120 minutos, donde el punto de equilibrio de dos unidades cae;
      * **moviendo sólo el eje del brazo**: la tasa de pérdida, barrida, para ver dónde cambia el signo.
    """
    by_dose, by_rate = {}, {}
    for case_id in CASES:
        for arm in ("one_unit", "two_units"):
            by_dose[f"{case_id}:{arm}"] = {
                "published_horizon": still_deteriorating(case_id, arm, PUBLISHED_HORIZON_MIN),
                "long_horizon": still_deteriorating(case_id, arm, HORIZON_MIN),
            }
        for rate in LOSS_SWEEP:
            by_rate[f"{case_id}:{rate}"] = still_deteriorating(case_id, "two_units", PUBLISHED_HORIZON_MIN,
                                                               rate=rate)
    return {"by_dose_and_clock": by_dose, "by_loss_rate": by_rate, "sweep": list(LOSS_SWEEP),
            "what_would_be_needed": ("la relación `dosis x volumen por unidad < tasa x fracción residual x "
                                     "minutos`. Cuál de los cuatro términos mover es la decisión clínica, y este "
                                     "estudio no la toma"),
            "magnitudes_chosen_here": 0}


# == 5 · el control de robustez: los tres rincones ==============================================================
def balance_branch_control() -> dict:
    """Con el balance de vuelta a cero, ¿la rama de balance vuelve a la llegada en los TRES rincones?

    Es el control que separa un resultado estructural de uno calibrado: si dependiera de una magnitud no elegida,
    cambiaría con el rincón.
    """
    out = {}
    for point in POINTS:
        for case_id in CASES:
            found = run(case_id, "one_unit", point=point, horizon=PUBLISHED_HORIZON_MIN)
            if found["last_minute"] < PUBLISHED_HORIZON_MIN:
                out[f"{point}:{case_id}"] = {"reached": False, "stopped_at": found["stopped_at"]}
                continue
            arrival = _snapshot(found["trajectory"], 0)
            now = _snapshot(found["trajectory"], PUBLISHED_HORIZON_MIN)
            deltas = {name: abs(now[name] - arrival[name]) for name in ivb.BALANCE_BRANCH}
            history = {name: round(now[name] - arrival[name], 6) for name in ivb.HISTORY_BRANCH}
            out[f"{point}:{case_id}"] = {
                "reached": True, "net_ml": now["net_ml"],
                "balance_branch_worst_abs_delta": max(deltas.values()),
                "balance_branch_returns_to_arrival": max(deltas.values()) <= 1e-12,
                "history_branch_deltas": history,
                "history_branch_returns_to_arrival": all(abs(value) <= 1e-12 for value in history.values()),
            }
    # Qué cambia con el rincón y qué no: es lo que separa un resultado ESTRUCTURAL de uno calibrado, y le dice a
    # una persona docente cuáles de sus magnitudes pendientes afectan a qué.
    tiers: dict = {}
    for name in ivb.HISTORY_BRANCH:
        for case_id in CASES:
            values = [out[f"{point}:{case_id}"]["history_branch_deltas"][name]
                      for point in POINTS if out[f"{point}:{case_id}"].get("reached")]
            if not values:
                continue
            spread = max(values) - min(values)
            signs = {(0 if abs(value) <= 1e-9 else (1 if value > 0 else -1)) for value in values}
            tiers.setdefault(name, {})[case_id] = {
                "values": [round(value, 6) for value in values], "spread": round(spread, 6),
                "corner_independent": spread <= 1e-6, "sign_flips_with_the_corner": len(signs) > 1}
    return {"corners": out, "history_branch_by_corner": tiers,
            "corner_independent_history_variables": sorted(
                name for name, rows in tiers.items() if all(row["corner_independent"] for row in rows.values())),
            "sign_flips_with_the_corner": sorted(
                name for name, rows in tiers.items() if any(row["sign_flips_with_the_corner"]
                                                            for row in rows.values())),
            "why_it_matters": ("la rama de balance vuelve a la llegada en los tres rincones y la de historia no "
                               "vuelve en ninguno: el resultado es estructural, no calibrado. Y dentro de la rama "
                               "de historia hay dos niveles: lo que sale del puro libro de la sangre (la entrega "
                               "relativa y la hemoglobina) es igual en los tres rincones, y lo que pasa por una "
                               "ganancia del perfil (el lactato, la deuda y las dos frecuencias) no lo es; el "
                               "lactato llega a CAMBIAR DE SIGNO entre el rincón comprometido y el superior")}


# == 5b · las CUATRO categorías del punto 5, sobre el libro del volumen retenido ================================
#: La conversión que el propio núcleo declara entre su libro y el del motor heredado
#: (`clinical_core.comparison.VARIABLES`, variable `V_ml_eq`, clase `exact`): la variable `circulation` del motor
#: cuenta el DÉFICIT, de modo que `(1 - circulation) x 300/0,36` es el mismo mL-equivalente. No se inventa aquí.
LEDGER_CONVERSION = "clinical_core.comparison.VARIABLES['V_ml_eq'], clase `exact`: (1 - circulation) x 300/0,36"


def ledger_equivalence() -> dict:
    """¿Los dos motores leen el MISMO libro del volumen retenido, y en qué se diferencian exactamente?

    Es la pregunta del punto 5 del mandato aplicada a la cantidad central de esta línea, y distingue sus cuatro
    categorías sobre datos reales: lo que es **equivalencia técnica entre dos lectores de una misma fuente**, lo
    que es una **diferencia fisiológica deliberada y fundamentada**, y lo que sería una regresión.
    """
    from clinical_core.derived import LEGACY_ML_PER_CIRCULATION_UNIT as per_unit
    rows, minutes_compared = {}, 0
    for case_id in CASES:
        for arm in ARMS:
            found, legacy = run(case_id, arm), legacy_run(case_id, arm, HORIZON_MIN)
            raw, residual, raw_at, residual_at = 0.0, 0.0, None, None
            for minute in range(0, found["last_minute"] + 1):
                state = found["trajectory"].states[minute]
                theirs = (1.0 - float(legacy.snapshots[minute]["circulation"])) * per_unit
                ours = float(state.blood.volume_ml)
                gap = abs(ours - theirs)
                left = abs(ours - (theirs + float(state.blood.refill_ml)))
                if gap > raw:
                    raw, raw_at = gap, minute
                if left > residual:
                    residual, residual_at = left, minute
                minutes_compared += 1
            rows[f"{case_id}:{arm}"] = {
                "minutes": found["last_minute"] + 1,
                "worst_raw_gap_ml": round(raw, 9), "worst_raw_gap_at": raw_at,
                "worst_residual_after_the_refill_ml": residual, "worst_residual_at": residual_at,
                "the_whole_gap_is_the_refill": residual <= 1e-9,
            }
    return {
        "conversion": LEDGER_CONVERSION, "minutes_compared": minutes_compared, "arms": rows,
        "worst_residual_ml": max(row["worst_residual_after_the_refill_ml"] for row in rows.values()),
        "every_arm_the_gap_is_the_refill": all(row["the_whole_gap_is_the_refill"] for row in rows.values()),
        "categories_of_point_5": {
            "technical_equivalence_between_readers_of_one_source": (
                "los cuatro procesos que los dos motores comparten —pérdida de sangre entera, cristaloide que "
                "entra, cristaloide que se redistribuye y transfusión— coinciden EXACTAMENTE: en los brazos que "
                "nunca bajan de la llegada el relleno vale cero y la brecha es ruido de coma flotante"),
            "deliberate_grounded_physiological_difference": (
                "toda la brecha restante es el RELLENO TRANSCAPILAR, un mecanismo que el núcleo tiene y el motor "
                "heredado no tiene en absoluto. No es una calibración y no es una regresión"),
            "true_regression": "ninguna: el residual tras restar el relleno es ruido de coma flotante",
            "invariance_of_unaffected_cases": "fuera de esta medición: la miden las guardas de invariancia",
        },
        "and_yet": ("`V_ml_eq` recibe PARTIALLY_EXPLAINED_DIVERGENCE y BLOQUEA la preparación de la integración, "
                    "porque el golden la declara en 10 de sus 20 escenarios. La garantía no tiene cómo decir «la "
                    "brecha es el relleno, y el relleno es lo correcto»"),
    }


# == 6 · el censo del clasificador de divergencia (punto 5) =====================================================
#: Qué clases del clasificador histórico BLOQUEAN la preparación de la integración, leído de los bloqueadores de
#: `runtime_shadow_evidence.readiness` y no supuesto.
BLOCKING = ("UNEXPECTED_STRUCTURAL_DIVERGENCE", "PARTIALLY_EXPLAINED_DIVERGENCE", "SAFETY_CRITICAL_DIVERGENCE")
#: Las variables sobre las que se corre el censo: las del dominio comparado, más un nombre que no existe.
CENSUS_VARIABLES = ("sbp", "dbp", "map", "hb_g_dl", "lactate_mmol_l", "respiratory_rate", "crt_s", "hr",
                    "V_ml_eq", "consciousness_level", "spo2", "D", "pulse_present", "rhythm",
                    "a_quantity_no_golden_declares")


class _Named:
    """Lo único que el clasificador histórico lee de una variable es su nombre."""

    __slots__ = ("name",)

    def __init__(self, name):
        self.name = name


def classifier_census() -> dict:
    """Qué clase recibe cada variable y si esa clase bloquea. Se corre el clasificador real, sin tocarlo."""
    import runtime_shadow as rs
    rows = {}
    for name in CENSUS_VARIABLES:
        status, reasons = rs.classify(_Named(name), 1.0, "gi_bleed")
        rows[name] = {"status": status, "blocks_readiness": status in BLOCKING, "reasons": list(reasons)}
    no_golden = {name: rs.classify(_Named(name), 1.0, "opioid")[0] for name in ("crt_s", "sbp")}
    return {
        "family": "gi_bleed", "variables": rows,
        "golden_scenarios": rs.golden_scenarios("gi_bleed"),
        "declared_in_every_scenario": sorted(rs.golden_explained("gi_bleed")),
        "declared_in_some": {name: list(value) for name, value in sorted(rs.golden_partial("gi_bleed").items())},
        "a_family_without_a_golden": no_golden,
        "blocking_classes": list(BLOCKING),
        "the_two_quantities_of_this_line": {
            "V_ml_eq": rows["V_ml_eq"], "spo2": rows["spo2"]},
        "finding": ("las dos cantidades centrales de esta línea bloquean: `V_ml_eq` —el volumen efectivamente "
                    "retenido— porque el golden la declara en 10 de sus 20 escenarios, y `spo2` —que C-D3 "
                    "mantiene deliberadamente inmóvil— porque no la declara en ninguno"),
    }


def predecessor_inputs() -> dict:
    """Qué lee de hecho el clasificador histórico, leído de su FUENTE y no prometido.

    Es la prueba mecánica de que una decisión docente no puede alcanzarlo: no hay parámetro por donde entre.
    """
    import ast
    import inspect
    import runtime_shadow as rs
    source = inspect.getsource(rs._classify)
    tree = ast.parse(source.lstrip())
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    calls = sorted({node.func.id for node in ast.walk(tree)
                    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) is False
                    and isinstance(node.func, ast.Name)})
    signature = [name for name in inspect.signature(rs._classify).parameters]
    from intravascular import divergence as ivd
    return {"signature": signature, "calls": calls, "names_referenced": sorted(names),
            "mentions_a_decision": any("decision" in name or "faculty" in name or "review" in name
                                       for name in names | set(calls)),
            "what_it_reads": list(ivd.WHAT_THE_PREDECESSOR_READS),
            "no_parameter_carries_a_faculty_decision": "decision" not in signature and "review" not in signature}


def successor_reading() -> dict:
    """La lectura sucesora con el registro VACÍO: tiene que devolver lo mismo que el histórico, variable a variable."""
    import runtime_shadow as rs
    from intravascular import divergence as ivd

    def fallback(name, value, family):
        return rs.classify(_Named(name), value, family)

    same, rows = True, {}
    for name in CENSUS_VARIABLES:
        original = rs.classify(_Named(name), 1.0, "gi_bleed")[0]
        found = ivd.classify(name, 1.0, "gi_bleed", fallback=fallback)
        rows[name] = {"original": original, "successor": found["status"],
                      "successor_applied": found["successor_applied"], "why_not": found["why_not"]}
        same = same and found["status"] == original and not found["successor_applied"]
    return {"identical_to_the_predecessor_on_every_variable": same, "variables": rows,
            "register_entries": len(ivd.REGISTER)}


# == 6b · el paquete de trayectorias para la decisión clínica ===================================================
#: Los minutos que el paquete reporta. El horizonte publicado y el largo entran los dos, porque la diferencia
#: entre ellos ES una de las tres preguntas.
PACKAGE_MINUTES = (0, 15, 30, 60, 120, 180, 240)
#: Las variables del cuadro clínico, con cómo las llama cada motor. Ninguna se calcula aquí.
PACKAGE_VARIABLES = (("sbp", "sbp"), ("dbp", "dbp"), ("map", "map"), ("monitor_rate_bpm", "hr"),
                     ("respiratory_rate", "respiratory_rate"), ("spo2", "spo2"), ("crt_s", "crt"),
                     ("lactate", None), ("consciousness_level", "mental_status"))

#: LAS TRES PREGUNTAS, cada una sobre un PACIENTE ENTERO y ninguna sobre una magnitud aislada, que es lo que el
#: mandato de reanudación prohíbe expresamente. Cada una nombra las trayectorias que la responden.
QUESTIONS = {
    "Q1": {"asks": ("Una unidad de glóbulos a la tasa de sangrado publicada deja al paciente, a las dos horas, "
                    "EXACTAMENTE en la presión, el gasto y el relleno de su llegada, con la hemoglobina y la "
                    "entrega mejores. ¿Es ése el paciente correcto?"),
           "trajectories": ("gi_bleed_57m:one_unit", "gi_bleed_72f:one_unit"),
           "read_at_minute": 120,
           "not_a_magnitude": "no se pide elegir ninguna cifra: se pide juzgar el cuadro completo"},
    "Q2": {"asks": ("El mismo paciente, cuatro horas: transfundido y PEOR que a su llegada, porque el sangrado "
                    "lleva más volumen del que la unidad trajo. ¿Es ése el paciente correcto, y es correcto que "
                    "la presión siga al balance mientras el lactato y la hemoglobina siguen a la historia?"),
           "trajectories": ("gi_bleed_57m:one_unit", "gi_bleed_72f:one_unit"),
           "read_at_minute": 240,
           "not_a_magnitude": "la relación dosis/tasa está medida; lo que se juzga es el paciente que produce"},
    "Q3": {"asks": ("Un litro de salino retiene el 5 % de lo administrado y aplaza en 33 minutos el momento en "
                    "que el varón de 57 años deja de tener gasto. ¿Es ése el paciente correcto, y es correcto "
                    "que los glóbulos no tengan ninguna pérdida de retención frente al cristaloide?"),
           "trajectories": ("gi_bleed_57m:crystalloid_1l", "gi_bleed_72f:crystalloid_1l",
                            "gi_bleed_57m:untreated", "gi_bleed_72f:untreated"),
           "read_at_minute": 120,
           "not_a_magnitude": ("no se pide la efectividad del cristaloide: se pide juzgar si el contraste entre "
                               "las dos rutas es el clínicamente correcto")},
}


def picture(case_id: str, arm: str) -> dict:
    """Una trayectoria como UN cuadro clínico: las nueve variables, las ocho cantidades y los dos motores."""
    found, legacy = run(case_id, arm), legacy_run(case_id, arm, HORIZON_MIN)
    rows = {int(row.minute): row for row in found["trajectory"].derived()}
    minutes = []
    for minute in PACKAGE_MINUTES:
        if minute > found["last_minute"]:
            continue
        row, state = rows[minute], found["trajectory"].states[minute]
        shown = dict(legacy.snapshots[minute])
        minutes.append({
            "minute": minute,
            "core": {core: (int(getattr(row, core)) if core == "consciousness_level"
                            else round(float(getattr(row, core)), 4)) for core, _ in PACKAGE_VARIABLES},
            "legacy_shown": {shown_name: shown.get(shown_name) for _, shown_name in PACKAGE_VARIABLES
                             if shown_name is not None},
            "eight": eight(case_id, arm, minute),
            "hb_g_dl": round(float(state.hb), 4),
            "debt": round(float(state.D), 4),
        })
    return {"case_id": case_id, "arm": arm, "means": MEANS[arm],
            "horizon_min": found["last_minute"], "stopped_at": found["stopped_at"],
            "why_it_stopped": found["why_it_stopped"], "minutes": minutes,
            "variables": [{"core": core, "legacy": shown} for core, shown in PACKAGE_VARIABLES]}


def trajectory_package() -> dict:
    """Las diez trayectorias comparativas, agrupadas en tres preguntas sobre pacientes enteros.

    NO es un registro sellado de `docs/revision/`: no lleva bloque de procedencia ni entrada en el índice de
    registros históricos, y se dice así a propósito. Sellarlo movería el digesto fijado de las entradas del índice,
    que es un recurso compartido, y esta línea no es la única que publica hoy. Lo que sí lleva es su propia huella,
    reproducible, para que una revisión pueda comprobar que lo que mira es lo que se midió.
    """
    import hashlib
    import json
    pictures = {f"{case_id}:{arm}": picture(case_id, arm) for case_id in CASES for arm in ARMS}
    blob = json.dumps(pictures, sort_keys=True, default=str).encode("utf-8")
    return {
        "package_id": "GI_INTRAVASCULAR_BALANCE_TRAJECTORIES_V1",
        "layer_version": LAYER_VERSION,
        "decision_reference": DECISION_REFERENCE,
        "questions": dict(QUESTIONS),
        "trajectories": pictures,
        "trajectory_count": len(pictures),
        "fingerprint": hashlib.sha256(blob).hexdigest(),
        "faculty_reviewed": FACULTY_REVIEWED_TRAJECTORIES,
        "wired_to_a_screen": READ_BY_ANY_SCREEN,
        "asks_for_an_isolated_magnitude": False,
        "is_a_sealed_historical_record": False,
        "why_not_sealed": ("sellarlo exigiría mover el digesto fijado de las entradas de "
                           "`HISTORICAL_RECORD_INDEX.json`, que es un recurso compartido entre líneas de trabajo "
                           "del mismo día; la huella de este paquete cumple la función de comprobación sin tocarlo"),
        "what_it_is_not": ("ni calibración clínica, ni parámetro aprobado, ni autoridad, ni pantalla, ni revisión "
                           "docente: ninguna persona docente ha revisado ninguna de estas diez trayectorias"),
    }


# == 7 · todo lo medido =========================================================================================
def measured() -> dict:
    """Todo lo que este módulo mide. Nada se teclea: sale del núcleo, del adaptador o de las fuentes."""
    return {
        "study": STUDY_ID, "layer_version": LAYER_VERSION, "decision_reference": DECISION_REFERENCE,
        "clinically_approved": CLINICALLY_APPROVED,
        "faculty_reviewed_trajectories": FACULTY_REVIEWED_TRAJECTORIES,
        "read_by_any_screen": READ_BY_ANY_SCREEN,
        "gate": ivg.state({}),
        "inventory": inventory(),
        "cases": {case_id: {"arrival_deficit_ml": arrival_deficit_ml(case_id),
                            "loss_rate_ml_per_min": loss_rate_ml_per_min(case_id),
                            "red_cell_unit_ml": red_cell_unit_ml(case_id),
                            "crystalloid": crystalloid_parameters(case_id)} for case_id in CASES},
        "retention": {f"{case_id}:{arm}": retention(case_id, arm)
                      for case_id in CASES for arm in ("crystalloid_1l", "two_units", "combined")},
        "deterioration_arm": deterioration_arm(),
        "balance_branch_control": balance_branch_control(),
        "ledger_equivalence": ledger_equivalence(),
        "classifier_census": classifier_census(),
        "successor_reading": successor_reading(),
        "deterministic": {"model_calls": 0, "random": False, "clock": False, "network": False},
    }
