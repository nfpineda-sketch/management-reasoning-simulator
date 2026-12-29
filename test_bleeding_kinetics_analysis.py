"""La CINÉTICA del sangrado y la reposición, medida sobre los dos pacientes de hemorragia digestiva.

Herramienta, no archivo de pruebas: alcanza el núcleo común y el adaptador heredado. Sus aserciones viven en
``test_phase10_bleeding_kinetics.py`` y la capa en ``intravascular/`` (`kinetics`, `scenarios`, `deliberate`).

QUÉ MIDE, en el orden de las tres decisiones que el mandato del 2026-12-29 resolvió:

  `C-D12` · **la cinética de distribución, retención y eliminación**
    1. que la recurrencia de la capa reproduce **al mililitro** el libro del cristaloide del núcleo, que es lo que
       permite comparar candidatos sin tocar `clinical_core/`;
    2. que los **tres parámetros no son identificables** desde la retención: triples con el mismo asíntota que
       difieren sólo en la retención temprana;
    3. **cuántos núcleos de retención corren hoy**, que resultaron ser más de uno;
    4. la **consecuencia clínica** de cada candidato, corriendo el núcleo con su triple por `dataclasses.replace`;
    5. que la **pérdida hemorrágica no se cuenta dos veces**, con su control positivo.

  `C-D13` · **el deterioro pese a la transfusión**
    6. la rejilla de los tres ejes —llegada, ritmo de pérdida y tiempo de control— con el desenlace **leído de la
       serie**, nunca del escenario;
    7. que el balance es el **mismo** en las tres posiciones de llegada y que lo que cambia es su consecuencia;
    8. **la escala**: por qué un horizonte largo demuestra el mecanismo y **no** arregla el ritmo.

  `C-D14` · **las diferencias deliberadas**
    9. el residual real de `V_ml_eq` y de `spo2` sobre las diez trayectorias publicadas;
   10. que el segundo sucesor, con el registro concedido **vacío**, devuelve lo mismo que el primero y que el
       histórico, en las quince variables del censo;
   11. que la clase **no tapa** una regresión estructural ni una crítica de seguridad, con el control positivo
       donde sí las detecta.

LA CONFIGURACIÓN. La misma del estudio del balance intravascular, importada de él y **no declarada otra vez**:
declararla dos veces sería tener dos llegadas. El punto del perfil se pide siempre por su **constante**
(`rsf.COMMITTED`), nunca por la cadena ``"committed"`` (`TD-660` / `TD-680`, contradicción abierta que este encargo
no resuelve).

LO QUE NO HACE. No elige ninguna magnitud, no toca `clinical_core/`, el lector, `validation/`, los baselines,
`clinical_cases.py`, las concesiones, las instantáneas ni ningún registro sellado; no escribe nada, no llama a
ninguna IA, no toca la red, no cambia lo que el residente ve y no inicia el piloto.
"""
from __future__ import annotations

import dataclasses
import math
import re
from typing import Any, Mapping, Sequence

import runtime_shadow_families as rsf
import test_gi_acid_base_candidate as acid
import test_gi_volume_deficit as d0
import test_intravascular_balance_analysis as balance_study
from intravascular import deliberate as ivdl
from intravascular import divergence as ivd
from intravascular import kinetics as ivk
from intravascular import scenarios as ivs

STUDY_ID = "GI_BLEEDING_KINETICS_V1"
LAYER_VERSION = "P10-KINETICS-1"
CLINICALLY_APPROVED = False
FACULTY_REVIEWED_TRAJECTORIES = 0
READ_BY_ANY_SCREEN = False
MAGNITUDES_CHOSEN_HERE = 0
DECISION_REFERENCE = "mandato del 2026-12-29: C-D12, C-D13 y C-D14"

CASES = balance_study.CASES
#: El horizonte largo y el publicado, los mismos del estudio del balance. Mirar más allá del publicado no cambia
#: ninguna magnitud: es lo que el encargo autoriza como experimento.
HORIZON_MIN = balance_study.HORIZON_MIN
PUBLISHED_HORIZON_MIN = balance_study.PUBLISHED_HORIZON_MIN


class NotPartOfThisStudy(Exception):
    """Un caso, un escenario o un candidato que este estudio no corre. Falla cerrado; nunca sustituye otro."""


def _core():
    return balance_study._core()


def profile(point: str = rsf.COMMITTED):
    """El perfil de la configuración conjunta, por su CONSTANTE. Se delega al estudio del balance."""
    return balance_study.profile(point)


def anchors_for(case_id: str, position: str = "midpoint"):
    """Las anclas del caso con la llegada en la posición pedida de la banda que la familia publica."""
    if case_id not in CASES:
        raise NotPartOfThisStudy(f"{case_id!r} no es uno de los dos casos de hemorragia digestiva")
    if position not in ivs.ARRIVAL_POSITIONS:
        raise NotPartOfThisStudy(f"{position!r} no es una posición de llegada declarada")
    return acid.with_respiratory_inputs(d0.anchors_for(case_id, position), case_id)


# == 1 · la corrida de un escenario, con sus tres ejes ===========================================================
_RUNS: dict = {}


def _with_candidate_kernel(given: Sequence, triple: Mapping | None) -> tuple:
    """El mismo conjunto de contribuyentes con otro núcleo de retención del cristaloide.

    `dataclasses.replace` sobre el contribuyente, que es donde esos tres parámetros viven como parámetros de la
    ORDEN: no edita `clinical_core/` y no inventa ningún mecanismo. Es la misma técnica que el estudio del balance
    usa para la tasa de pérdida, y es exactamente lo que la prohibición 3 del encargo pide —un candidato
    independiente— en vez de tocar la instantánea.
    """
    if triple is None:
        return tuple(given)
    from clinical_core.interventions.fluids import Crystalloid
    return tuple(dataclasses.replace(item, effective_ml_per_ml=float(triple["effective_ml_per_ml"]),
                                     transient_share=float(triple["transient_share"]),
                                     leak_tau_min=float(triple["leak_tau_min"]))
                 if isinstance(item, Crystalloid) else item for item in given)


def run(case_id: str, scenario: ivs.Scenario, *, point: str = rsf.COMMITTED, horizon: int = HORIZON_MIN,
        crystalloid_triple: Mapping | None = None) -> dict:
    """La corrida del núcleo para un escenario, con el minuto en que se DETIENE si llega a una frontera.

    Una frontera no se disimula y no se trata como una falla: el núcleo se niega a mostrar un pulso y una presión
    sin gasto, y ese minuto es un dato del escenario.
    """
    if case_id not in CASES:
        raise NotPartOfThisStudy(f"{case_id!r} no es uno de los dos casos de hemorragia digestiva")
    key = (case_id, scenario.key, point, int(horizon),
           None if crystalloid_triple is None else tuple(sorted(dict(crystalloid_triple).items())))
    if key in _RUNS:
        return _RUNS[key]
    from clinical_core.logistics import EndoscopicHemostasis
    from clinical_core.state import UnresolvedBoundary
    core, _, _, _ = _core()
    given = list(balance_study.contributors(case_id, scenario.dose, int(horizon),
                                            loss_rate_ml_per_min=scenario.loss_rate_ml_per_min))
    if scenario.source_control_minute is not None:
        given.append(EndoscopicHemostasis(id="kinetics_endoscopy",
                                          completes_at_minute=int(scenario.source_control_minute)))
    given = _with_candidate_kernel(given, crystalloid_triple)
    anchors, made = anchors_for(case_id, scenario.arrival_position), profile(point)
    stop = None
    try:
        trajectory = core.run(anchors, given, int(horizon), made)
    except UnresolvedBoundary as error:
        found = re.search(r"minute (\d+)", str(error))
        stop = int(found.group(1)) if found else 0
        trajectory = core.run(anchors, given, max(stop - 1, 0), made)
    _RUNS[key] = {"trajectory": trajectory, "stopped_at": stop, "last_minute": len(trajectory.states) - 1,
                  "why_it_stopped": (None if stop is None else
                                     "el gasto efectivo llegó a cero con pulso presente y sin transición terminal "
                                     "declarada: el núcleo se detiene en vez de mostrar un pulso sin gasto")}
    return _RUNS[key]


def series_of(case_id: str, scenario: ivs.Scenario, channel: str, **kwargs) -> dict:
    """La serie de un canal, desde la llegada, con el minuto en que el escenario se detuvo si se detuvo."""
    found = run(case_id, scenario, **kwargs)
    rows = {int(row.minute): row for row in found["trajectory"].derived()}
    out = []
    for minute in range(0, found["last_minute"] + 1):
        if channel == "net_ml":
            value = float(found["trajectory"].states[minute].blood.volume_ml)
        elif channel == "map":
            value = float(rows[minute].map)
        else:
            raise NotPartOfThisStudy(f"{channel!r} no es un canal que este estudio lea")
        out.append({"minute": minute, "value": value})
    return {"series": out, "stopped": found["stopped_at"] is not None, "stopped_at": found["stopped_at"],
            "last_minute": found["last_minute"]}


# == 2 · C-D12 · la recurrencia de la capa contra el libro del núcleo ============================================
def delivered_and_book(case_id: str, scenario: ivs.Scenario, **kwargs) -> dict:
    """Lo entregado por minuto y el libro del cristaloide del núcleo, para contrastarlos."""
    found = run(case_id, scenario, **kwargs)
    delivered, entered, left, previous = [], [], [], 0.0
    for minute in range(0, found["last_minute"] + 1):
        state = found["trajectory"].states[minute]
        total = 0.0
        for name, record in dict(getattr(state, "internal", {}) or {}).items():
            if str(name).startswith("intervention:"):
                total = math.fsum((total, float(dict(record).get("delivered_ml") or 0.0)))
        delivered.append(math.fsum((total, -previous)))
        previous = total
        entered.append(float(state.blood.crystalloid_in_ml))
        left.append(float(state.blood.crystalloid_out_ml))
    return {"delivered_per_minute": delivered, "crystalloid_in_ml": entered, "crystalloid_out_ml": left,
            "minutes": found["last_minute"] + 1}


def reproduction(case_id: str) -> dict:
    """¿La recurrencia de la capa da EXACTAMENTE el libro del núcleo, con los parámetros del núcleo?

    Es el ancla de toda la comparación de candidatos: si la forma no fuera la misma, comparar candidatos con ella
    no diría nada del núcleo. Se mide sobre el brazo de un litro y sobre el combinado, en los dos casos.
    """
    parameters = balance_study.crystalloid_parameters(case_id)
    rows = {}
    for dose in ("crystalloid_1l", "combined"):
        scenario = ivs.Scenario("midpoint", balance_study.loss_rate_ml_per_min(case_id), None, dose)
        book = delivered_and_book(case_id, scenario)
        simulated = ivk.simulate(delivered_per_minute=book["delivered_per_minute"],
                                 effective_ml_per_ml=parameters["effective_ml_per_ml"],
                                 transient_share=parameters["transient_share"],
                                 leak_tau_min=parameters["leak_tau_min"])
        worst_in = max(abs(simulated[minute][ivk.DISTRIBUTED] - book["crystalloid_in_ml"][minute])
                       for minute in range(book["minutes"]))
        worst_out = max(abs(simulated[minute][ivk.REDISTRIBUTED] - book["crystalloid_out_ml"][minute])
                        for minute in range(book["minutes"]))
        rows[dose] = {"minutes": book["minutes"], "worst_distributed_gap_ml": worst_in,
                      "worst_redistributed_gap_ml": worst_out,
                      "exact": max(worst_in, worst_out) == 0.0,
                      "administered_ml": simulated[-1][ivk.ADMINISTERED],
                      "retained_ml_at_the_end": simulated[-1][ivk.RETAINED]}
    return {"case_id": case_id, "parameters": parameters, "arms": rows,
            "exact_in_every_arm": all(row["exact"] for row in rows.values()),
            "why_it_matters": ("la capa reproduce la forma del integrador del núcleo, así que comparar candidatos "
                               "con ella es comparar lo que el núcleo haría, sin editar `clinical_core/`")}


def identifiability(case_id: str) -> dict:
    """Los triples que comparten asíntota y difieren sólo en la retención temprana. Medido, no argumentado."""
    parameters = balance_study.crystalloid_parameters(case_id)
    share = ivk.asymptotic_share(effective_ml_per_ml=parameters["effective_ml_per_ml"],
                                 transient_share=parameters["transient_share"])
    triples = ivk.triples_for(share, leak_tau_min=parameters["leak_tau_min"])
    scenario = ivs.Scenario("midpoint", balance_study.loss_rate_ml_per_min(case_id), None, "crystalloid_1l")
    book = delivered_and_book(case_id, scenario)
    rows = {}
    for triple in triples:
        simulated = ivk.simulate(delivered_per_minute=book["delivered_per_minute"],
                                 effective_ml_per_ml=triple["effective_ml_per_ml"],
                                 transient_share=triple["transient_share"],
                                 leak_tau_min=triple["leak_tau_min"])
        at = {minute: simulated[minute][ivk.RETAINED] for minute in (5, 15, 30, 60, 120, 240)
              if minute < len(simulated)}
        rows[f"e={triple['effective_ml_per_ml']:.4f}|s={triple['transient_share']}"] = {
            "triple": dict(triple), "retained_ml_at": at}
    early = [row["retained_ml_at"].get(15) for row in rows.values() if 15 in row["retained_ml_at"]]
    late = [row["retained_ml_at"].get(240) for row in rows.values() if 240 in row["retained_ml_at"]]
    return {"case_id": case_id, "shared_asymptotic_share": share, "triples": rows, "triple_count": len(rows),
            "early_spread_ml": (max(early) - min(early)) if len(early) > 1 else 0.0,
            "late_spread_ml": (max(late) - min(late)) if len(late) > 1 else 0.0,
            "the_asymptote_does_not_fix_the_triple": len(rows) > 1,
            "declaration": ivk.identifiability()}


def kernels_in_the_repository() -> dict:
    """Cuántos núcleos de retención del cristaloide corren hoy, leídos de donde viven."""
    import runtime_authority_pair as pair
    import runtime_pressure_snapshot as snapshot
    older = dict(pair.OLDER_POINT)
    ratified = dict(snapshot.BINDING["crystalloid_kernel"])
    found = ivk.compare_kernels({
        "shadow_older_point": {"effective_ml_per_ml": older["kernel_e"], "transient_share": older["kernel_s"],
                               "leak_tau_min": older["kernel_tau_min"]},
        "ratified_snapshot": {"effective_ml_per_ml": ratified["e"], "transient_share": ratified["s"],
                              "leak_tau_min": ratified["tau_min"]},
    })
    found.update({
        "snapshot_id": snapshot.SNAPSHOT_ID, "snapshot_status": snapshot.STATUS,
        "linked_bleed_coordinate": {
            "ratified": float(snapshot.BINDING["bleed_rate_ml_eq_per_min"])
            / float(snapshot.BINDING["preload_scale_ml_eq"]),
            "older": float(older["bleed_rate_ml_eq_per_min"]) / float(older["preload_scale_ml_eq"]),
            "why_this_and_not_the_absolute_rate": (
                "la tasa absoluta de los dos puntos vive en escalas de precarga distintas y no es comparable; la "
                "coordenada enlazada tasa/escala sí lo es, y es la que la región conjunta declara"),
        },
        "what_the_published_document_says": ("`docs/PHASE9_INTRAVASCULAR_BALANCE.md` §2 mide 5,00 % asintótico, y "
                                             "es correcto: ése es el punto que el estudio en sombra corre. El que "
                                             "la autoridad viva de desarrollo ejecuta es otro"),
    })
    return found


#: Qué fracción transitoria se usa para llevar un candidato al núcleo. Se prefiere la del propio núcleo, para que
#: el único cambio sea el asíntota; cuando con ella el candidato exigiría que entre más de lo administrado, se
#: declara y se usa la menor admisible. No es una elección: es una restricción, y se dice en cada fila.
def triple_for_candidate(case_id: str, candidate_key: str, position: str) -> dict:
    """El triple con que un candidato del cristaloide se lleva al núcleo, y bajo qué restricción."""
    parameters = balance_study.crystalloid_parameters(case_id)
    found = ivk.candidate("crystalloid", candidate_key)
    share = found.retained_share.at(position)
    native = parameters["transient_share"]
    tau = (parameters["leak_tau_min"] if found.half_time_min is None
           else found.half_time_min.at(position) / math.log(2.0))
    admissible = ivk.triples_for(share, transient_shares=(native, 0.2, 0.0), leak_tau_min=tau)
    at_native = next((row for row in admissible if abs(row["transient_share"] - native) <= ivk.EPS), None)
    chosen = at_native or admissible[0]
    return {"candidate": candidate_key, "position": position, "retained_share": share,
            "triple": dict(chosen), "leak_tau_min": tau,
            "admissible_at_the_core_transient_share": at_native is not None,
            "why_not": (None if at_native is not None else
                        "con la fracción transitoria del núcleo ese asíntota exigiría que entre más de lo "
                        "administrado: el extremo de la banda no es alcanzable sin mover también la fracción "
                        "transitoria, y eso es un dato del candidato y no un ajuste"),
            "half_time_min": tau * math.log(2.0)}


#: Los minutos en que se lee la consecuencia clínica de un candidato.
CANDIDATE_MINUTES = (30, 60, 120, 240)


def candidate_consequence(case_id: str, candidate_key: str, position: str = ivk.MIDPOINT) -> dict:
    """La consecuencia CLÍNICA de un candidato de retención, corriendo el núcleo con su triple.

    Es lo que una decisión docente necesita y una tabla de mililitros retenidos no da: qué presión, qué relleno
    capilar y qué balance produce cada candidato en el mismo paciente y con las mismas órdenes.
    """
    made = triple_for_candidate(case_id, candidate_key, position)
    scenario = ivs.Scenario("midpoint", balance_study.loss_rate_ml_per_min(case_id), None, "crystalloid_1l")
    found = run(case_id, scenario, crystalloid_triple=made["triple"])
    rows = {int(row.minute): row for row in found["trajectory"].derived()}
    at = {}
    for minute in CANDIDATE_MINUTES:
        if minute > found["last_minute"]:
            continue
        state = found["trajectory"].states[minute]
        at[minute] = {"map": round(float(rows[minute].map), 2), "crt_s": round(float(rows[minute].crt_s), 3),
                      "net_ml": round(float(state.blood.volume_ml), 3),
                      "crystalloid_retained_ml": round(float(state.blood.crystalloid_in_ml)
                                                       - float(state.blood.crystalloid_out_ml), 3)}
    return {"case_id": case_id, "candidate": candidate_key, "position": position, "triple": made,
            "stopped_at": found["stopped_at"], "last_minute": found["last_minute"], "at": at,
            "ground": ivk.candidate("crystalloid", candidate_key).ground,
            "independence": ivk.independence("crystalloid", candidate_key)}


def candidate_table() -> dict:
    """Los cuatro candidatos del cristaloide, en sus tres posiciones, con su consecuencia clínica."""
    rows = {}
    for case_id in CASES:
        for found in ivk.CRYSTALLOID_CANDIDATES:
            for position in ivk.POSITIONS:
                if found.retained_share.is_a_single_value and position != ivk.MIDPOINT:
                    continue                   # una banda de ancho cero no tiene tres posiciones que leer
                rows[f"{case_id}:{found.key}:{position}"] = candidate_consequence(case_id, found.key, position)
    boundaries = sorted(key for key, row in rows.items() if row["stopped_at"] is not None)
    return {"rows": rows, "row_count": len(rows), "reached_a_boundary": boundaries,
            "magnitudes_chosen_here": 0,
            "note": ("ninguno de los cuatro está elegido: el primero es el que el núcleo corre hoy y los otros "
                     "tres son alternativas transparentes con su procedencia por clase")}


# == 3 · C-D12 · la pérdida hemorrágica NO se cuenta dos veces ===================================================
def book_of(case_id: str, scenario: ivs.Scenario, minute: int, **kwargs) -> dict:
    """El libro de un minuto en la forma que la guarda de doble contabilidad lee: rutas aparte, pool aparte."""
    found = run(case_id, scenario, **kwargs)
    if minute > found["last_minute"]:
        raise NotPartOfThisStudy(f"el escenario {scenario.key!r} de {case_id!r} no llega al minuto {minute}")
    state = found["trajectory"].states[minute]
    ledger = state.blood
    administered = 0.0
    units = 0.0
    for name, record in dict(getattr(state, "internal", {}) or {}).items():
        if str(name).startswith("intervention:"):
            row = dict(record)
            administered = math.fsum((administered, float(row.get("delivered_ml") or 0.0)))
            units = math.fsum((units, float(row.get("delivered_units") or 0.0)))
    per_unit = balance_study.red_cell_unit_ml(case_id)
    return {
        "routes": {
            "crystalloid": {ivk.ADMINISTERED: administered,
                            ivk.DISTRIBUTED: float(ledger.crystalloid_in_ml),
                            ivk.REDISTRIBUTED: float(ledger.crystalloid_out_ml),
                            ivk.RETAINED: float(ledger.crystalloid_in_ml) - float(ledger.crystalloid_out_ml)},
            "red_cells": {ivk.ADMINISTERED: units * per_unit, ivk.DISTRIBUTED: float(ledger.transfused_ml),
                          ivk.REDISTRIBUTED: 0.0, ivk.RETAINED: float(ledger.transfused_ml)},
            "plasma_refill": {ivk.ADMINISTERED: 0.0, ivk.DISTRIBUTED: float(ledger.refill_ml),
                              ivk.REDISTRIBUTED: 0.0, ivk.RETAINED: 0.0},
        },
        "pool": {ivk.ACTIVE_LOSS: float(ledger.shed_ml), ivk.TRANSCAPILLARY_REFILL: float(ledger.refill_ml)},
        "net_ml": float(ledger.volume_ml),
        "bleeding_happened": float(ledger.shed_ml) > 0.0,
        "minute": minute, "case_id": case_id, "scenario": scenario.to_dict(),
    }


def double_counting(case_id: str) -> dict:
    """La guarda sobre libros REALES, y su control positivo: una cinética que sí resta la pérdida en la ruta."""
    rows = {}
    for dose in ivs.DOSES:
        scenario = ivs.Scenario("midpoint", balance_study.loss_rate_ml_per_min(case_id), None, dose)
        found = run(case_id, scenario)
        for minute in (0, 60, min(120, found["last_minute"])):
            if minute > found["last_minute"]:
                continue
            book = book_of(case_id, scenario, minute)
            rows[f"{dose}@{minute}"] = {"problems": list(ivk.double_counting_problems(book)),
                                        "net_ml": book["net_ml"], "shed_ml": book["pool"][ivk.ACTIVE_LOSS]}
    # EL CONTROL POSITIVO: el mismo libro con la pérdida metida DENTRO de una ruta, que es la forma exacta que
    # tendría contarla dos veces. Tiene que morder.
    scenario = ivs.Scenario("midpoint", balance_study.loss_rate_ml_per_min(case_id), None, "two_units")
    clean = book_of(case_id, scenario, 120)
    wrong = {"routes": {name: dict(terms) for name, terms in clean["routes"].items()},
             "pool": dict(clean["pool"]), "net_ml": clean["net_ml"],
             "bleeding_happened": clean["bleeding_happened"]}
    wrong["routes"]["red_cells"][ivk.ACTIVE_LOSS] = clean["pool"][ivk.ACTIVE_LOSS]
    wrong["routes"]["red_cells"][ivk.RETAINED] = (clean["routes"]["red_cells"][ivk.RETAINED]
                                                 - clean["pool"][ivk.ACTIVE_LOSS])
    return {"case_id": case_id, "real_books": rows,
            "every_real_book_is_clean": all(not row["problems"] for row in rows.values()),
            "positive_control": {"problems": list(ivk.double_counting_problems(wrong)),
                                 "what_it_does": ("mete la pérdida del pool dentro de la ruta de los glóbulos y le "
                                                  "resta su retención, que es la forma exacta de contarla dos "
                                                  "veces")},
            "separation": ivk.separation()}


# == 4 · C-D13 · la rejilla de los tres ejes =====================================================================
def scenario_reading(case_id: str, scenario: ivs.Scenario) -> dict:
    """El desenlace de un escenario, en los DOS canales, leído de la serie y nunca del escenario."""
    out = {"scenario": scenario.to_dict(), "case_id": case_id}
    for channel, better_is_lower in (("net_ml", False), ("map", False)):
        found = series_of(case_id, scenario, channel)
        out[channel] = ivs.classify(found["series"], channel=channel, stopped=found["stopped"],
                                    better_is_lower=better_is_lower)
        out[channel]["stopped_at"] = found["stopped_at"]
        out[channel]["last_minute"] = found["last_minute"]
    out["outcome"] = out["net_ml"]["outcome"]
    return out


_GRID: dict = {}


def grid_readings(case_id: str) -> dict:
    """La rejilla ENTERA de un caso. Ningún escenario se incluye ni se excluye por lo que produzca."""
    if case_id not in _GRID:
        _GRID[case_id] = {scenario.key: scenario_reading(case_id, scenario) for scenario in ivs.grid()}
    return _GRID[case_id]


def grid_outcomes() -> dict:
    """Qué salió, sin curar nada, en los dos canales y en los dos pacientes."""
    rows = {}
    for case_id in CASES:
        readings = grid_readings(case_id)
        for channel in ("net_ml", "map"):
            rows[f"{case_id}:{channel}"] = ivs.outcome_distribution(
                {key: row[channel] for key, row in readings.items()})
    examples = {}
    for case_id in CASES:
        for key, row in grid_readings(case_id).items():
            examples.setdefault(row["net_ml"]["outcome"], []).append(f"{case_id}:{key}")
    # LA PREGUNTA DE LA ESTABILIZACIÓN, contestada con datos y no con una etiqueta: la clase `STABILISATION` exige
    # terminar dentro del grano de la LLEGADA, y eso es otra cosa que «se deterioró y luego se quedó quieto». Lo
    # segundo se cuenta aparte, por el rasgo de la cola plana, en sus tres ventanas.
    settled: dict = {}
    for case_id in CASES:
        for channel in ("net_ml", "map"):
            found = {window: 0 for window in ivs.FLAT_TAIL_WINDOWS_MIN}
            worse = 0
            for row in grid_readings(case_id).values():
                reading = row[channel]
                if reading["outcome"] == ivs.BOUNDARY_STOP or not reading["features"]["ends_worse_than_arrival"]:
                    continue
                worse += 1
                for window, flat in reading["features"]["flat_tail_at_the_grain"].items():
                    if flat:
                        found[int(window)] += 1
            settled[f"{case_id}:{channel}"] = {"ends_worse_than_arrival": worse,
                                               "of_those_with_a_flat_tail": found}
    return {"distribution": rows, "declaration": ivs.grid_declaration(),
            "one_example_per_outcome": {name: sorted(keys)[0] for name, keys in sorted(examples.items())},
            "outcomes_that_emerged": sorted(examples),
            "deteriorated_then_settled": settled,
            "why_stabilisation_did_not_emerge": (
                "la clase exige terminar dentro del grano de la llegada, y con la fracción residual que el propio "
                "caso declara tras la hemostasia (0,1 de la tasa) la pérdida **nunca se detiene**: el libro sigue "
                "derivando para siempre, de modo que ningún curso vuelve a su llegada y se queda ahí. Lo que sí "
                "emerge es deterioro con cola plana, y se cuenta aparte en vez de renombrarlo"),
            "nothing_was_forced": ("los ejes son barridos declarados, la rejilla es el producto cartesiano "
                                   "completo y el clasificador no recibe el escenario")}


def arrival_position_finding() -> dict:
    """¿Cambia la posición de llegada el BALANCE, o sólo su consecuencia? Medido sobre la rejilla.

    Es la mitad del principio que el encargo aprueba —«el balance efectivo **y** el estado del paciente»— y resultó
    ser más nítida de lo esperado: el libro de la sangre es el **mismo** en las tres posiciones, y lo que la
    posición cambia es lo que ese mismo libro produce.
    """
    rows = {}
    for case_id in CASES:
        readings = grid_readings(case_id)
        groups: dict = {}
        for scenario in ivs.grid():
            row = readings[scenario.key]
            axis = (scenario.loss_rate_ml_per_min, scenario.source_control_minute, scenario.dose)
            groups.setdefault(axis, {})[scenario.arrival_position] = row
        for group, byposition in groups.items():
            reached = {name: row for name, row in byposition.items()
                       if row["net_ml"]["features"]["minutes"] == HORIZON_MIN}
            if len(reached) < 2:
                continue
            nets = [row["net_ml"]["features"]["end"] for row in reached.values()]
            maps = [row["map"]["features"]["end"] for row in reached.values()]
            rows[f"{case_id}:{group[0]}|{group[1]}|{group[2]}"] = {
                "positions_that_reached_the_horizon": sorted(reached),
                "net_spread_ml": max(nets) - min(nets), "map_spread_mmhg": max(maps) - min(maps),
                "same_ledger": max(nets) - min(nets) <= 1e-6,
            }
    return {"groups": rows, "group_count": len(rows),
            "every_group_has_the_same_ledger": all(row["same_ledger"] for row in rows.values()),
            "worst_net_spread_ml": max((row["net_spread_ml"] for row in rows.values()), default=0.0),
            "worst_map_spread_mmhg": max((row["map_spread_mmhg"] for row in rows.values()), default=0.0),
            "finding": ("la posición de llegada no cambia un solo mililitro del libro de la sangre y sí cambia la "
                        "presión que ese libro produce y el minuto en que el núcleo se queda sin gasto: el balance "
                        "es común y la consecuencia es del paciente"),
            "the_two_faces_of_the_band": {
                case_id: {position: {"preload_fraction": d0.anchors_for(case_id, position).preload_fraction,
                                     "reference_preload_fraction":
                                         d0.anchors_for(case_id, position).reference_preload_fraction,
                                     "deficit_ml": d0.millilitres_of_deficit(case_id, position)}
                          for position in ivs.ARRIVAL_POSITIONS} for case_id in CASES},
            "why_more_severe_is_not_one_number": (
                "la banda mueve a la vez la posición en la curva de precarga y la referencia euvolémica, y la "
                "conversión a mililitros es logarítmica: el punto MÁS comprometido en la dinámica (`lower`, "
                "precarga 0,2) es el que expresa MENOS mililitros de déficit. Las dos caras son ciertas y no "
                "apuntan al mismo sitio")}


# == 5 · C-D13 · la escala, que un reloj largo no arregla ========================================================
def scale() -> dict:
    """Si el ritmo de pérdida tiene la escala de la enfermedad, contrastado con los umbrales publicados."""
    rows = {}
    for case_id in CASES:
        rate = balance_study.loss_rate_ml_per_min(case_id)
        deficit = balance_study.arrival_deficit_ml(case_id)
        scenario = ivs.Scenario("midpoint", rate, None, "untreated")
        found = run(case_id, scenario)
        shed = {minute: float(found["trajectory"].states[minute].blood.shed_ml)
                for minute in (PUBLISHED_HORIZON_MIN, HORIZON_MIN) if minute <= found["last_minute"]}
        rows[case_id] = ivs.scale_reading(
            loss_rate_ml_per_min=rate, published_horizon_min=PUBLISHED_HORIZON_MIN, long_horizon_min=HORIZON_MIN,
            arrival_deficit_ml=deficit,
            shed_at_published_horizon_ml=shed.get(PUBLISHED_HORIZON_MIN))
        rows[case_id]["measured_shed_ml"] = shed
        rows[case_id]["stopped_at"] = found["stopped_at"]
    # Y la pregunta que de verdad importa: con el control de la fuente en un minuto clínicamente plausible, ¿cuánta
    # sangre ha perdido el paciente? Es el contraste que convierte «se deteriora a las cuatro horas» en una
    # afirmación sobre el MECANISMO y no sobre la escala.
    controlled = {}
    for case_id in CASES:
        rate = balance_study.loss_rate_ml_per_min(case_id)
        for at in (30, 60):
            scenario = ivs.Scenario("midpoint", rate, at, "untreated")
            found = run(case_id, scenario)
            controlled[f"{case_id}@{at}"] = {
                "shed_at_control_ml": float(found["trajectory"].states[at].blood.shed_ml),
                "shed_at_the_long_horizon_ml": float(
                    found["trajectory"].states[min(HORIZON_MIN, found["last_minute"])].blood.shed_ml),
                "residual_fraction": next(
                    (dict(record).get("bleeding_fraction")
                     for name, record in dict(getattr(found["trajectory"].states[at + 1], "internal", {})
                                              or {}).items() if str(name).startswith("disease_module:")), None),
            }
    return {"per_case": rows, "with_source_control": controlled,
            "verdicts": sorted({row["verdict"] for row in rows.values()}),
            "what_a_long_horizon_proves": rows[CASES[0]]["what_a_long_horizon_does_prove"],
            "what_it_does_not_prove": rows[CASES[0]]["what_it_does_not_prove"]}


# == 6 · C-D14 · el residual real de las dos variables ===========================================================
class _Named:
    """Lo único que el clasificador histórico lee de una variable es su nombre."""

    __slots__ = ("name",)

    def __init__(self, name):
        self.name = name


def residuals() -> dict:
    """El residual de `V_ml_eq` y de `spo2` sobre las diez trayectorias del paquete publicado.

    El de `V_ml_eq` se reutiliza del estudio del balance, que ya lo mide sobre los 2 345 minutos: no se vuelve a
    calcular. El de `spo2` se mide aquí, y resultó ser **exactamente cero**.
    """
    equivalence = balance_study.ledger_equivalence()
    rows = {}
    worst = 0.0
    for case_id in CASES:
        for arm in balance_study.ARMS:
            found = balance_study.run(case_id, arm)
            legacy = balance_study.legacy_run(case_id, arm, HORIZON_MIN)
            derived = {int(row.minute): row for row in found["trajectory"].derived()}
            gap, values = 0.0, set()
            for minute in range(0, found["last_minute"] + 1):
                theirs = legacy.snapshots[minute].get("spo2")
                ours = float(derived[minute].spo2)
                values.add(round(ours, 6))
                if theirs is not None:
                    gap = max(gap, abs(ours - float(theirs)))
            rows[f"{case_id}:{arm}"] = {"worst_spo2_gap": gap, "core_values": sorted(values),
                                        "minutes": found["last_minute"] + 1}
            worst = max(worst, gap)
    return {
        "V_ml_eq": {"minutes_compared": equivalence["minutes_compared"],
                    "worst_residual_after_the_refill_ml": equivalence["worst_residual_ml"],
                    "every_arm_the_gap_is_the_refill": equivalence["every_arm_the_gap_is_the_refill"],
                    "declared_floor": ivdl.PREPARED_BY_KEY[("gi_bleed", "V_ml_eq")].residual_floor,
                    "inside_the_floor": equivalence["worst_residual_ml"]
                    <= ivdl.PREPARED_BY_KEY[("gi_bleed", "V_ml_eq")].residual_floor},
        "spo2": {"arms": rows, "worst_gap": worst,
                 "declared_floor": ivdl.PREPARED_BY_KEY[("gi_bleed", "spo2")].residual_floor,
                 "inside_the_floor": worst <= ivdl.PREPARED_BY_KEY[("gi_bleed", "spo2")].residual_floor,
                 "finding": ("la divergencia de `spo2` en esta familia es EXACTAMENTE cero en las diez "
                             "trayectorias: los dos motores la mantienen en el valor de llegada. De modo que la "
                             "garantía histórica la bloquea sin que exista ninguna brecha, porque clasifica por el "
                             "nombre y por el golden y **nunca lee el tamaño** de la diferencia")},
    }


def successor_census() -> dict:
    """El censo de las quince variables con los TRES niveles de la sucesión, y el registro concedido vacío."""
    import runtime_shadow as rs

    def fallback(name, value, family):
        return rs.classify(_Named(name), value, family)

    rows, same = {}, True
    for name in balance_study.CENSUS_VARIABLES:
        original = rs.classify(_Named(name), 1.0, "gi_bleed")[0]
        first = ivd.classify(name, 1.0, "gi_bleed", fallback=fallback)
        second = ivdl.classify(name, 1.0, "gi_bleed", fallback=fallback)
        rows[name] = {"historical": original, "first_successor": first["status"],
                      "second_successor": second["status"],
                      "successor_applied": second["successor_applied"], "why_not": second["why_not"]}
        same = same and original == first["status"] == second["status"] and not second["successor_applied"]
    return {"variables": rows, "identical_at_all_three_levels": same,
            "granted_entries": len(ivdl.GRANTED), "prepared_entries": len(ivdl.PREPARED),
            "predecessors": [dict(row) for row in ivdl.PREDECESSORS],
            "what_the_historical_classifier_reads": list(ivd.WHAT_THE_PREDECESSOR_READS),
            "it_never_reads_the_size_of_the_difference": True}


def protection_controls() -> dict:
    """Que la clase NO tapa una regresión, con el control positivo donde sí la detecta. Lo medular del límite 2.

    Tres controles, cada uno con su pareja:

      * **concede** cuando todo está: una entrada con su revisión docente rellenada concede la clase;
      * **no concede** cuando el residual supera el piso: es la forma exacta que tendría una regresión estructural,
        y la entrada concedida deja de aplicarse y vuelve la clase bloqueante del histórico;
      * **no concede nunca** una divergencia crítica de seguridad, aunque todo lo demás esté.
    """
    import runtime_shadow as rs

    def fallback(name, value, family):
        return rs.classify(_Named(name), value, family)

    base = ivdl.PREPARED_BY_KEY[("gi_bleed", "V_ml_eq")]
    granted = dataclasses.replace(base, review="CONTROL_POSITIVO: una revisión docente ficticia, sólo del control")
    clean = ivdl.classify("V_ml_eq", 1.0, "gi_bleed", fallback=fallback, entries=(granted,), residual=0.0,
                          legacy_value=0.5)
    regression = ivdl.classify("V_ml_eq", 1.0, "gi_bleed", fallback=fallback, entries=(granted,),
                               residual=1.0, legacy_value=0.5)
    safety = dataclasses.replace(granted, variable="pulse_present")
    critical = ivdl.classify("pulse_present", 1.0, "gi_bleed", fallback=fallback, entries=(safety,),
                             residual=0.0, legacy_value=0.5)
    spo2_base = ivdl.PREPARED_BY_KEY[("gi_bleed", "spo2")]
    spo2_granted = dataclasses.replace(spo2_base, review="CONTROL_POSITIVO: una revisión docente ficticia")
    spo2_still = ivdl.classify("spo2", 96.0, "gi_bleed", fallback=fallback, entries=(spo2_granted,),
                               residual=0.0, legacy_value=96.0, arrival_value=96.0)
    spo2_moved = ivdl.classify("spo2", 91.0, "gi_bleed", fallback=fallback, entries=(spo2_granted,),
                               residual=0.0, legacy_value=96.0, arrival_value=96.0)
    return {
        "grants_when_everything_is_there": {"status": clean["status"], "applied": clean["successor_applied"]},
        "refuses_a_residual_beyond_the_floor": {
            "status": regression["status"], "applied": regression["successor_applied"],
            "why_not": regression["why_not"],
            "what_it_simulates": ("un mililitro de brecha que el relleno transcapilar no explica, que es la forma "
                                  "exacta que tendría una regresión estructural del libro del volumen")},
        "never_a_safety_critical_divergence": {
            "status": critical["status"], "applied": critical["successor_applied"], "why_not": critical["why_not"]},
        "spo2_granted_while_it_does_not_move": {"status": spo2_still["status"],
                                                "applied": spo2_still["successor_applied"]},
        "spo2_refused_as_soon_as_it_moves": {
            "status": spo2_moved["status"], "applied": spo2_moved["successor_applied"],
            "why_not": spo2_moved["why_not"],
            "what_it_simulates": ("que el núcleo empiece a bajar la saturación con la hemoglobina, que es "
                                  "exactamente lo que `C-D3` y el punto D3 del mandato prohíben")},
        "the_granted_register_is_still_empty": not ivdl.GRANTED,
        "these_are_controls_and_not_declarations": ("las entradas de estos controles se construyen aquí dentro con "
                                                    "`dataclasses.replace` y una revisión FICTICIA; el registro "
                                                    "concedido del módulo sigue vacío"),
    }


# == 7 · todo lo medido ==========================================================================================
def measured() -> dict:
    """Todo lo que este módulo mide. Nada se teclea: sale del núcleo, del adaptador o de las fuentes."""
    return {
        "study": STUDY_ID, "layer_version": LAYER_VERSION, "decision_reference": DECISION_REFERENCE,
        "clinically_approved": CLINICALLY_APPROVED,
        "faculty_reviewed_trajectories": FACULTY_REVIEWED_TRAJECTORIES,
        "read_by_any_screen": READ_BY_ANY_SCREEN,
        "magnitudes_chosen_here": MAGNITUDES_CHOSEN_HERE,
        "kinetics": {"declared": ivk.declared(),
                     "reproduction": {case_id: reproduction(case_id) for case_id in CASES},
                     "identifiability": {case_id: identifiability(case_id) for case_id in CASES},
                     "kernels": kernels_in_the_repository(),
                     "candidates": candidate_table(),
                     "double_counting": {case_id: double_counting(case_id) for case_id in CASES}},
        "scenarios": {"declared": ivs.declared(), "outcomes": grid_outcomes(),
                      "arrival_position": arrival_position_finding(), "scale": scale()},
        "deliberate": {"preparation": ivdl.preparation(), "residuals": residuals(),
                       "census": successor_census(), "protection": protection_controls()},
        "deterministic": {"model_calls": 0, "random": False, "clock": False, "network": False},
    }
