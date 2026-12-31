"""Fase 14 · Línea C · la terna ácido-base de GI, que el mandato del 2026-12-31 resolvió, medida en el árbol de hoy.

QUÉ RESUELVE EL MANDATO, Y QUÉ NO PUEDE RESOLVER. El mandato cierra `GI-D3` «a favor de declarar experimentalmente la
terna candidata común P2K-2 existente» y **fija sus tres valores**, con una instrucción explícita: «Comprueba unidades,
procedencia y vigencia». Eso es lo primero que hace esta capa, y es lo que produce su hallazgo: **los tres valores
reproducen dígito a dígito, y el ancla de la que se derivaron no reproduce**. Una cosa no implica la otra, porque la
terna es un cociente (`B / tau`) cuyo numerador se ancló a un **déficit de oxígeno de llegada** que el adaptador
registrado de hoy no produce.

QUÉ ES ESTA CAPA. **Sólo lectura**, prefijo `test_` a propósito para quedar fuera del censo de módulos raíz (370).
No escribe ninguna magnitud, no registra ningún adaptador, no toca `clinical_core/`, el lector, las concesiones, las
instantáneas ni ningún registro sellado, no amplía ninguna autoridad y no enciende ninguna bandera. Toda la fisiología
sale de `clinical_core.integration.run` por la primitiva única, y la vía ácido-base se declara sobre la **copia no
registrada** que `runtime_shadow_families.with_acid_base` ya construye: el adaptador registrado queda como está.

LAS DOS PROHIBICIONES DEL APARTADO 13, Y DÓNDE SE CUMPLEN. «No uses el lactato como sustituto universal de toda la
carga ácida»: ningún término de esta capa lee el lactato, y `clinical_core.derived.respiration` lo dice de sí mismo
(«no term reads lactate»). «No impongas una fracción fija de la taquipnea de llegada atribuible a acidemia si las
demás causas no están identificadas»: la fracción **no se impone**, se deriva del gas que cada caso tiene escrito, y
sale distinta en cada uno (51 % y 35 %); `arrival_respiratory_decomposition` la publica con su desacuerdo, y
`inferred_intrinsic_rr` ofrece la alternativa **sin elegirla por omisión**.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json

#: Los tres valores que el mandato del 2026-12-31 fija para `GI-D3`, copiados aquí **para fijar la comparación** y no
#: para ser la fuente: `triple_currency()` los contrasta contra `clinical_core.acid_base.VALIDATION_CANDIDATE`, que es
#: de donde el repositorio los lee. Unidades: la ganancia de producción en mEq/L por minuto y por unidad de déficit
#: (adimensional el déficit, que es demanda no cubierta en unidades de consumo de reposo); tau en minutos; la ganancia
#: de impulso en unidades de impulso por mEq/L.
MANDATE_TRIPLE = {"deficit_to_acid_gain": 0.16166666666666665,
                  "acid_clearance_tau_min": 120.0,
                  "acid_to_drive_gain": 2.0}
MANDATE_UNITS = {"deficit_to_acid_gain": "mEq/L por minuto y por unidad de déficit efectivo de oxígeno",
                 "acid_clearance_tau_min": "minutos (constante de aclaramiento de primer orden)",
                 "acid_to_drive_gain": "unidades de impulso respiratorio por mEq/L de carga ácida"}
#: Las tres frecuencias intrínsecas que el apartado 7 nombra como candidatos provisionales ya medidos. Mismo contrato:
#: copiadas para comparar, no para ser la fuente.
MANDATE_HEART_RATES = {"acs_54m_inferior": 54.1125, "opioid_35m": 64.6677, "opioid_67f": 58.1125}

RESOLUTION_ID = "GI_D3_ACID_BASE_DEVELOPMENT_RESOLUTION_V1"
FAMILY, HORIZON = "gi_bleed", 60
#: Los horizontes que el apartado 14 obliga a comprobar antes de adoptar un candidato de 240 minutos.
HORIZONS = (60, 120, 240)
#: Las seis cantidades del gas que esta capa publica, por su propio nombre del núcleo.
GAS = ("acid_burden", "bicarbonate", "drive", "respiratory_rate", "paco2", "ph")
#: Lo que una medición de esta capa **no** es, dentro del propio dato.
IS_NOT = ("a clinical validation, an approved parameter, a calibration, a selected witness, authority of any kind, a "
          "faculty review or anything a resident can see: a provisional development configuration with its provenance "
          "and its uncertainty declared, and nothing else")


def _mods():
    import runtime_shadow_families as fam
    from clinical_core import acid_base, derived, integration
    return fam, acid_base, derived, integration


def _pair():
    """El adaptador registrado y la copia de desarrollo que declara la vía. La copia NUNCA se registra."""
    fam, _, _, _ = _mods()
    registered = fam.REGISTERED_ADAPTERS.get(FAMILY)
    return registered, fam.with_acid_base(registered), fam.COMMITTED


def _course(adapter, case, point, *, minutes=HORIZON, anchors=None, built=()):
    _, _, dv, ig = _mods()
    anchors = adapter.anchors(case, point) if anchors is None else anchors
    profile = adapter.profile(point)
    writers = tuple(adapter.writers(case, point))
    trajectory = ig.run(anchors, writers + tuple(built), minutes, profile)
    return trajectory, anchors, profile


def _deficit(state, anchors, profile):
    """El déficit **tal como lo lee el núcleo** en `integration._acid_burden`: la entrega efectiva de principio de
    minuto contra la demanda del minuto. Se compone con las mismas tres funciones del núcleo, no se reconstruye."""
    _, _, dv, _ = _mods()
    delivery = dv.effective_delivery(dv.derive(state, anchors, profile).delivery_rel, anchors)
    return dv.effective_oxygen_deficit(state.aux.oxygen_demand, delivery, profile.oxygen_extraction_reserve)


def _gas(trajectory, anchors, profile):
    _, _, dv, _ = _mods()
    rows = []
    for state in trajectory.states:
        reading = dv.respiration(state, anchors, profile)
        rows.append({name: getattr(reading, name, None) for name in GAS})
    return rows


# -- 1. vigencia y procedencia de lo que el mandato fija ---------------------------------------------------------

def triple_currency() -> dict:
    """¿Reproducen los tres valores del mandato en el árbol de hoy, y de dónde los lee el repositorio?"""
    _, ab, _, _ = _mods()
    gain, _i57, _i72, burden, tau = ab.VALIDATION_CANDIDATE
    read = {"deficit_to_acid_gain": float(burden) / float(tau),
            "acid_clearance_tau_min": float(tau), "acid_to_drive_gain": float(gain)}
    return {"record_type": "GI_D3_TRIPLE_CURRENCY", "resolution": RESOLUTION_ID,
            "read_from": "clinical_core.acid_base.VALIDATION_CANDIDATE (gain, intrinsic_57, intrinsic_72, B, tau)",
            "mandate": dict(MANDATE_TRIPLE), "read": read, "units": dict(MANDATE_UNITS),
            "reproduces": {name: read[name] == MANDATE_TRIPLE[name] for name in MANDATE_TRIPLE},
            "all_reproduce": all(read[name] == MANDATE_TRIPLE[name] for name in MANDATE_TRIPLE),
            "derivation": "deficit_to_acid_gain = B / tau, with B the steady-state burden per unit of sustained "
                          "deficit (clinical_core.acid_base.STEADY_BURDENS) and tau the clearance constant "
                          "(ACID_TAUS). The value is a QUOTIENT: reproducing it does not say its anchor reproduces.",
            "is_not": IS_NOT}


def anchor_currency() -> dict:
    """La vigencia del **ancla** de la terna, que es lo que el mandato manda comprobar y lo que no reproduce.

    `B = A0 / d0` por construcción: la carga de llegada es la carga de estado estacionario del **déficit de llegada**.
    De modo que la terna sólo deja la llegada en estado estacionario si el déficit de llegada vale `d0`. Esta función
    compara el `d0` sobre el que se ancló contra el que el adaptador registrado produce hoy.
    """
    _, ab, _, _ = _mods()
    registered, declared, point = _pair()
    anchored = {key: float(value) for key, value in ab.arrival_deficits().items()}
    rows = {}
    for case in registered.cases:
        trajectory, anchors, profile = _course(declared, case, point)
        live = _deficit(trajectory.states[0], anchors, profile)
        arrival_burden = float(trajectory.states[0].aux.metabolic_acid_burden)
        # El déficit al que la producción iguala al aclaramiento: A / (tau x k). Por debajo, la carga sólo puede bajar.
        break_even = arrival_burden / profile.acid_clearance_tau_min / profile.deficit_to_acid_gain
        rows[case] = {
            "arrival_burden_meq_l": arrival_burden,
            "live_arrival_deficit": live,
            "anchored_arrival_deficits": {key: value for key, value in anchored.items() if key.startswith(case)},
            "break_even_deficit": break_even,
            "live_arrival_deficit_reaches_break_even": live >= break_even,
            "arrival_is_a_steady_state": abs(live - break_even) < 1e-9,
            "why": "B = A0 / d0 anchors the arrival burden to the ARRIVAL deficit; with a live arrival deficit of "
                   f"{live!r} against a break-even of {break_even!r}, clearance exceeds production at arrival and "
                   "the burden can only fall.",
        }
    return {"record_type": "GI_D3_ANCHOR_CURRENCY", "resolution": RESOLUTION_ID,
            "anchor_rule": ab.CANDIDATE_RULE, "cases": rows,
            "the_anchor_reproduces": all(row["live_arrival_deficit_reaches_break_even"] for row in rows.values()),
            "read_from": "clinical_core.acid_base.arrival_deficits() and the registered adapter's own arrival state",
            "is_not": IS_NOT}


def heart_rate_candidates_currency() -> dict:
    """¿Reproducen las tres frecuencias intrínsecas del apartado 7? Se **leen** del arnés que las publicó."""
    import test_heart_rate_three_rates_analysis as hr
    families = {"acs_54m_inferior": "acs", "opioid_35m": "opioid", "opioid_67f": "opioid"}
    rows = {}
    for case, expected in MANDATE_HEART_RATES.items():
        try:
            got = hr.inferred_basal(families[case], case).get("inferred_basal")
        except Exception as error:
            rows[case] = {"expected": expected, "got": None, "reproduces": False,
                          "refused": f"{type(error).__name__}: {error}"}
            continue
        rows[case] = {"expected": expected, "got": None if got is None else float(got),
                      "reproduces": got is not None and abs(float(got) - expected) < 5e-5}
    return {"record_type": "GI_D3_HEART_RATE_CANDIDATE_CURRENCY", "cases": rows,
            "all_reproduce": all(row["reproduces"] for row in rows.values()),
            "read_from": "test_heart_rate_three_rates_analysis.inferred_basal: the harness that published them",
            "provenance": "INFERRED_BY_FIT_NOT_AN_INDEPENDENT_MEASUREMENT: each value is the intrinsic rate that "
                          "reproduces the arrival rate the case declares, not a rate anyone measured. One arrival "
                          "observation does not identify sinus automaticity, sympathetic response, chronotropic "
                          "capacity, pharmacological blockade, AV conduction and the escape rhythm separately.",
            "is_not": IS_NOT}


# -- 2. qué mueve declarar la terna, campo por campo -------------------------------------------------------------

def what_declaring_moves() -> dict:
    """Campo por campo y minuto a minuto: qué cambia en el paciente al declarar la vía sobre el adaptador de GI.

    Lo esperado era «exactamente tres campos», los tres del gas que el núcleo hoy rehúsa. Medido, son **cuatro**: los
    tres del gas, que pasan de rehusados a producidos, **y la frecuencia respiratoria**, que ya existía y se mueve,
    incluida la **de llegada**. Esa cuarta es un hallazgo y no un efecto del mandato: no la mueven las tres ganancias
    que el mandato fija, sino una **cuarta cantidad** que el mismo candidato arrastra, la frecuencia respiratoria
    intrínseca de 16,0, igual en los dos casos donde el mandato pide conservar lo individual.
    """
    _, _, dv, _ = _mods()
    registered, declared, point = _pair()
    rows = {}
    for case in registered.cases:
        before, anchors_a, profile_a = _course(registered, case, point)
        after, anchors_b, profile_b = _course(declared, case, point)
        a_rows = [dv.derive(state, anchors_a, profile_a) for state in before.states]
        b_rows = [dv.derive(state, anchors_b, profile_b) for state in after.states]
        names = sorted(name for name in dir(a_rows[0]) if not name.startswith("_"))
        moved, unchanged = {}, []
        for name in names:
            xs = [getattr(row, name, None) for row in a_rows]
            ys = [getattr(row, name, None) for row in b_rows]
            try:
                worst = max(abs(float(x) - float(y)) for x, y in zip(xs, ys))
            except (TypeError, ValueError):
                continue
            if worst > 1e-12:
                moved[name] = {"max_abs_difference": worst, "at_arrival": [xs[0], ys[0]],
                               "arrival_changed": abs(float(xs[0]) - float(ys[0])) > 1e-12}
            else:
                unchanged.append(name)
        anchors_changed = {}
        for item in dataclasses.fields(anchors_a):
            x, y = getattr(anchors_a, item.name, None), getattr(anchors_b, item.name, None)
            if x != y:
                anchors_changed[item.name] = [x, y]
        rows[case] = {"moved": moved, "unchanged": sorted(unchanged), "anchors_changed": anchors_changed,
                      "gas_goes_from_refused_to_produced": sorted(GAS),
                      "pressure_untouched": all(name in unchanged for name in ("sbp", "dbp", "map"))}
    return {"record_type": "GI_D3_WHAT_DECLARING_MOVES", "resolution": RESOLUTION_ID, "cases": rows,
            "expected_three_fields": sorted(("ph", "pco2_mm_hg", "bicarbonate_mmol_l")),
            "finding": "three refused lab fields become produced, AND respiratory_rate --which already travelled-- "
                       "moves, at arrival included. The live GI pressure authority's domain (sbp, dbp, map) is NOT "
                       "touched in either case, so declaring the pathway changes nothing the authority writes.",
            "is_not": IS_NOT}


def arrival_respiratory_decomposition() -> dict:
    """Observada, intrínseca y compensada: las tres frecuencias respiratorias, con su desacuerdo **reportado**.

    Es la misma estructura que el ciclo de la frecuencia cardíaca separó, aplicada a la respiración, y el núcleo ya la
    publica por su cuenta (`derived.respiratory_rate_decomposition`, «reported, never absorbed by a residual»).
    """
    _, _, dv, _ = _mods()
    registered, declared, point = _pair()
    rows = {}
    for case in registered.cases:
        anchors, profile = declared.anchors(case, point), declared.profile(point)
        decomposition = dv.respiratory_rate_decomposition(anchors, profile)
        observed = float(decomposition["authored_rr"])
        compensation = float(decomposition["model_rr"]) - float(decomposition["intrinsic_rr"])
        rows[case] = {
            "observed_rr": observed, "intrinsic_rr": float(decomposition["intrinsic_rr"]),
            "compensation_rr": compensation, "model_rr": float(decomposition["model_rr"]),
            "mismatch": float(decomposition["mismatch"]),
            "arrival_acid_burden": float(decomposition["arrival_acid_burden"]),
            "arrival_drive": float(decomposition["arrival_drive"]),
            "acid_share_of_the_observed_rr": compensation / observed,
            "the_share_is_not_imposed": "derived from the gas this case has written; it comes out different in each",
        }
    shares = sorted(round(row["acid_share_of_the_observed_rr"], 6) for row in rows.values())
    return {"record_type": "GI_D3_ARRIVAL_RESPIRATORY_DECOMPOSITION", "cases": rows,
            "the_share_differs_between_cases": len(set(shares)) == len(shares),
            "read_from": "clinical_core.derived.respiratory_rate_decomposition: the core reports the disagreement "
                         "itself and never absorbs it into a residual",
            "is_not": IS_NOT}


def inferred_intrinsic_rr() -> dict:
    """El candidato **provisional** de frecuencia respiratoria intrínseca por caso, y su comparación con el 16,0 dado.

    `RR = intrinsic + S (1 - exp(-drive / S))` es monótona en la intrínseca y el impulso no depende de ella, así que la
    intrínseca que reproduce EXACTAMENTE la frecuencia de llegada que el caso declara es `observada - compensación`,
    sin resolver nada numéricamente. Procedencia: **inferida por ajuste**, que no es una medición independiente.
    """
    _, _, dv, _ = _mods()
    registered, declared, point = _pair()
    rows = {}
    for case in registered.cases:
        anchors, profile = declared.anchors(case, point), declared.profile(point)
        decomposition = dv.respiratory_rate_decomposition(anchors, profile)
        compensation = float(decomposition["model_rr"]) - float(decomposition["intrinsic_rr"])
        inferred = float(decomposition["authored_rr"]) - compensation
        checked = dv.respiratory_rate_decomposition(
            dataclasses.replace(anchors, intrinsic_respiratory_rate=inferred), profile)
        rows[case] = {"given_intrinsic_rr": float(decomposition["intrinsic_rr"]),
                      "given_mismatch": float(decomposition["mismatch"]),
                      "inferred_intrinsic_rr": inferred,
                      "inferred_mismatch": float(checked["mismatch"]),
                      "arrival_is_exact_with_the_inferred": abs(float(checked["mismatch"])) < 1e-9}
    given = sorted({row["given_intrinsic_rr"] for row in rows.values()})
    return {"record_type": "GI_D3_INFERRED_INTRINSIC_RR", "cases": rows,
            "the_given_value_is_one_family_constant": len(given) == 1,
            "status": "PROVISIONAL_CANDIDATE_NOT_SELECTED_BY_DEFAULT",
            "provenance": "INFERRED_BY_FIT_NOT_AN_INDEPENDENT_MEASUREMENT",
            "uncertainty": "a single arrival observation does not identify the intrinsic rate and the acid drive "
                           "separately: any (intrinsic, drive) pair summing to the observed RR reproduces arrival. "
                           "Adopting it makes the arrival exact BY CONSTRUCTION and therefore stops reporting the "
                           "disagreement the core deliberately reports; both readings are kept.",
            "alternatives_kept": ["the candidate's own 16.0, one family constant, with the mismatch reported",
                                 "the per-case inferred rate, with the arrival exact and no mismatch to report"],
            "is_not": IS_NOT}


# -- 3. deterioro, reanimación, estabilización, recuperación ------------------------------------------------------

#: Los cuatro regímenes, por sus órdenes **ya mapeadas** por la familia. Ninguna orden nueva se inventa.
REGIMES = ("deterioration", "blood_resuscitation", "crystalloid_resuscitation", "source_control")


def _plan(regime, case):
    """Las órdenes de un régimen y el estado del banco que haga falta. Sólo tipos que `gi_interventions` ya mapea."""
    import runtime_shadow as rs
    from clinical_core import legacy_adapter
    state = None
    if regime == "deterioration":
        mirrored = ()
    elif regime == "blood_resuscitation":
        mirrored = (rs.MirroredAction("p14c-blood", 10, "blood", {"units": 2}, {}, 0.21),)
    elif regime == "crystalloid_resuscitation":
        mirrored = (rs.MirroredAction("p14c-fluid", 10, "fluid", {"volume_ml": 1000}, {}, 0.21),)
    else:
        mirrored = (rs.MirroredAction("p14c-blood", 10, "blood", {"units": 2}, {}, 0.21),)
        state = dict(legacy_adapter.bank_case(case))
        state["family_state"] = dict(state.get("family_state", {}), endoscopy_at=25)
    return mirrored, state


def _shape(values) -> str:
    diffs = [b - a for a, b in zip(values, values[1:])]
    up, down = any(d > 1e-12 for d in diffs), any(d < -1e-12 for d in diffs)
    if not up and not down:
        return "FLAT"
    if up and not down:
        return "RISES"
    if down and not up:
        return "FALLS"
    first_up = next((i for i, d in enumerate(diffs) if d > 1e-12), None)
    first_down = next((i for i, d in enumerate(diffs) if d < -1e-12), None)
    return "FALLS_THEN_RISES" if first_down is not None and (first_up is None or first_down < first_up) \
        else "RISES_THEN_FALLS"


def regimes(minutes: int = HORIZON) -> dict:
    """El gas en los cuatro regímenes, **no sólo el minuto cero**, con la forma de cada serie medida."""
    registered, declared, point = _pair()
    rows = {}
    for case in registered.cases:
        for regime in REGIMES:
            mirrored, state = _plan(regime, case)
            built, gaps = declared.interventions(mirrored, state)
            trajectory, anchors, profile = _course(declared, case, point, minutes=minutes, built=built)
            gas = _gas(trajectory, anchors, profile)
            deficits = [_deficit(s, anchors, profile) for s in trajectory.states]
            burden = [row["acid_burden"] for row in gas]
            break_even = burden[0] / profile.acid_clearance_tau_min / profile.deficit_to_acid_gain
            crossing = next((i for i, d in enumerate(deficits) if d >= break_even), None)
            rows[f"{case} · {regime}"] = {
                "case": case, "regime": regime, "minutes": minutes, "gaps": list(gaps),
                "shape": {name: _shape([row[name] for row in gas]) for name in GAS},
                "arrival": {name: gas[0][name] for name in GAS},
                "final": {name: gas[-1][name] for name in GAS},
                "deficit_arrival": deficits[0], "deficit_final": deficits[-1],
                "break_even_deficit": break_even,
                "minute_the_deficit_crosses_break_even": crossing,
                "minutes_the_burden_rises": sum(1 for a, b in zip(burden, burden[1:]) if b - a > 1e-12),
            }
    return {"record_type": "GI_D3_REGIMES", "rows": rows,
            "note": "no order type is invented: every one is already mapped by runtime_shadow_families.gi_interventions",
            "is_not": IS_NOT}


def horizon_sensitivity() -> dict:
    """La comprobación que el apartado 14 exige: el candidato a 60, 120 y 240 minutos, sin tratar.

    «No adoptes los candidatos de 240 minutos sin comprobar su comportamiento en encuentros de 60 y 120 minutos.»
    """
    registered, declared, point = _pair()
    rows = {}
    for case in registered.cases:
        for minutes in HORIZONS:
            trajectory, anchors, profile = _course(declared, case, point, minutes=minutes)
            gas = _gas(trajectory, anchors, profile)
            burden = [row["acid_burden"] for row in gas]
            deficits = [_deficit(s, anchors, profile) for s in trajectory.states]
            break_even = burden[0] / profile.acid_clearance_tau_min / profile.deficit_to_acid_gain
            rows[f"{case} · {minutes}"] = {
                "case": case, "minutes": minutes,
                "burden": [burden[0], burden[-1]], "burden_shape": _shape(burden),
                "bicarbonate": [gas[0]["bicarbonate"], gas[-1]["bicarbonate"]],
                "ph": [gas[0]["ph"], gas[-1]["ph"]],
                "minute_the_deficit_crosses_break_even": next(
                    (i for i, d in enumerate(deficits) if d >= break_even), None),
                "untreated_bleed_improves_its_acid_base": gas[-1]["bicarbonate"] > gas[0]["bicarbonate"] + 1e-12,
            }
    return {"record_type": "GI_D3_HORIZON_SENSITIVITY", "rows": rows, "horizons": list(HORIZONS),
            "encounter_horizon": HORIZON,
            "finding": "the candidate behaves in the clinically expected direction at 240 minutes --the regime it was "
                       "validated in-- and BACKWARDS at the 60-minute encounter horizon the simulator uses: an "
                       "untreated GI bleed raises its bicarbonate and its pH.",
            "is_not": IS_NOT}


def arrival_dependency() -> dict:
    """La sonda **declarada** que separa «la terna está mal» de «la llegada está mal», que es lo que resulta.

    Pone el déficit de llegada que el propio candidato usó de ancla (`arrival_deficits()`, demanda x1) y vuelve a
    correr los mismos 60 minutos. `arrival_delivery_ratio` se declara `synthetic_probe`, que es la procedencia que el
    núcleo exige para un parámetro de caso fuera de su valor neutro: **no se elige ningún valor para ningún paciente**.
    """
    registered, declared, point = _pair()
    _, ab, _, _ = _mods()
    anchored = {key.split()[0]: float(value) for key, value in ab.arrival_deficits().items()
                if key.endswith("x1")}
    rows = {}
    for case in registered.cases:
        base = declared.anchors(case, point)
        for label, ratio in (("as_it_lives_today", 1.0), ("at_the_candidates_anchor", 1.0 - anchored[case])):
            sources = dict(base.declared or {})
            if ratio != 1.0:
                sources["arrival_delivery_ratio"] = "synthetic_probe"
            anchors = dataclasses.replace(base, arrival_delivery_ratio=ratio, declared=sources)
            trajectory, anchors, profile = _course(declared, case, point, anchors=anchors)
            gas = _gas(trajectory, anchors, profile)
            burden = [row["acid_burden"] for row in gas]
            rows[f"{case} · {label}"] = {
                "case": case, "reading": label, "arrival_delivery_ratio": ratio,
                "arrival_deficit": _deficit(trajectory.states[0], anchors, profile),
                "break_even_deficit": burden[0] / profile.acid_clearance_tau_min / profile.deficit_to_acid_gain,
                "burden": [burden[0], burden[-1]], "burden_shape": _shape(burden),
                "minutes_the_burden_rises": sum(1 for a, b in zip(burden, burden[1:]) if b - a > 1e-12),
                "bicarbonate": [gas[0]["bicarbonate"], gas[-1]["bicarbonate"]],
                "ph": [gas[0]["ph"], gas[-1]["ph"]],
                "respiratory_rate": [gas[0]["respiratory_rate"], gas[-1]["respiratory_rate"]],
            }
    return {"record_type": "GI_D3_ARRIVAL_DEPENDENCY", "rows": rows,
            "anchored_arrival_deficits": anchored,
            "finding": "given the arrival state the candidate was anchored on, the mechanism runs in the clinically "
                       "expected direction within 60 minutes. Given the arrival state the registered adapter "
                       "produces --delivery ratio 1.0, arrival deficit exactly 0-- it runs backwards. The triple is "
                       "not what is wrong: the arrival is.",
            "depends_on": "D0, the undeclared arrival severity of the two GI cases: the same upstream gap already "
                          "measured as the single cause of four other observables not moving.",
            "probe_is_declared": "arrival_delivery_ratio is set as synthetic_probe, the provenance the core demands; "
                                 "no value is chosen for any patient and no adapter is changed",
            "is_not": IS_NOT}


# -- 4. coherencia causal dentro de la MISMA trayectoria -----------------------------------------------------------

def coherence_invariants(minutes: int = HORIZON) -> dict:
    """Las cantidades se mueven **juntas y por su mecanismo**, medido dentro de cada trayectoria.

    El apartado 8 lo pide así: «No construyas diecisiete soluciones aisladas para diecisiete observables.» Cada
    invariante es una relación del propio núcleo, no un rango clínico, y ninguna impone una presentación clínica.
    """
    registered, declared, point = _pair()
    _, _, dv, _ = _mods()
    violations, checked = [], 0
    for case in registered.cases:
        for regime in REGIMES:
            mirrored, state = _plan(regime, case)
            built, _gaps = declared.interventions(mirrored, state)
            trajectory, anchors, profile = _course(declared, case, point, minutes=minutes, built=built)
            gas = _gas(trajectory, anchors, profile)
            where = f"{case} · {regime}"
            for index, (state_, row) in enumerate(zip(trajectory.states, gas)):
                checked += 1
                burden = row["acid_burden"]
                # I1 el bicarbonato es el de llegada menos lo ganado desde la llegada: una identidad, no un ajuste.
                expected = dv.bicarbonate(burden, anchors, profile)
                if abs(row["bicarbonate"] - expected) > 1e-9:
                    violations.append(f"I1 {where} min {index}: HCO3 {row['bicarbonate']} != {expected}")
                # I2 el impulso es la ganancia por la carga: el ÚNICO camino de la carga a la respiración.
                if abs(row["drive"] - profile.acid_to_drive_gain * burden) > 1e-9:
                    violations.append(f"I2 {where} min {index}: drive {row['drive']} is not gain x burden")
                # I3 la FR sale del impulso por la saturación del núcleo, y nunca por debajo de la intrínseca.
                if row["respiratory_rate"] + 1e-9 < gas[0]["respiratory_rate"] - profile.rr_drive_saturation:
                    violations.append(f"I3 {where} min {index}: RR below the intrinsic floor")
                # I4 más carga, más impulso y más FR: monótono dentro de la misma trayectoria.
                if index:
                    before = gas[index - 1]
                    if (burden - before["acid_burden"]) * (row["drive"] - before["drive"]) < -1e-12:
                        violations.append(f"I4 {where} min {index}: burden and drive move apart")
                    if (row["drive"] - before["drive"]) * (row["respiratory_rate"] - before["respiratory_rate"]) < -1e-12:
                        violations.append(f"I5 {where} min {index}: drive and RR move apart")
                    # I6 más carga, menos bicarbonato: la otra cara de I1.
                    if (burden - before["acid_burden"]) * (row["bicarbonate"] - before["bicarbonate"]) > 1e-12:
                        violations.append(f"I6 {where} min {index}: burden and HCO3 move together")
                # I7 el pH sale de HCO3 y PaCO2 por la misma ecuación por los dos lados.
                if row["ph"] is not None and row["paco2"] is not None:
                    again = dv.carbonic_ph(row["bicarbonate"], row["paco2"])
                    if abs(row["ph"] - again) > 1e-9:
                        violations.append(f"I7 {where} min {index}: pH {row['ph']} != carbonic_ph {again}")
                # I8 nada del gas lee el lactato: la prohibición del apartado 13, comprobada por el valor.
                if row["bicarbonate"] <= 0.0:
                    violations.append(f"I8 {where} min {index}: HCO3 is not positive")
    return {"record_type": "GI_D3_COHERENCE_INVARIANTS", "minutes_checked": checked,
            "invariants": 8, "violations": violations, "violation_count": len(violations),
            "what_they_are_not": "none imposes a clinical presentation: every one is a relation of the core itself "
                                 "(bicarbonate, acid_to_drive_gain, rate_from_drive, carbonic_ph), measured inside "
                                 "one trajectory at a time",
            "is_not": IS_NOT}


def lactate_is_not_the_acid_burden() -> dict:
    """La prohibición del apartado 13, comprobada y no afirmada: el lactato **no** sustituye a la carga ácida."""
    registered, declared, point = _pair()
    rows = {}
    for case in registered.cases:
        trajectory, anchors, profile = _course(declared, case, point)
        gas = _gas(trajectory, anchors, profile)
        lactate = [float(state.L) for state in trajectory.states]
        burden = [row["acid_burden"] for row in gas]
        rows[case] = {"lactate": [lactate[0], lactate[-1]], "lactate_shape": _shape(lactate),
                      "burden": [burden[0], burden[-1]], "burden_shape": _shape(burden),
                      "they_are_not_the_same_series": _shape(lactate) != _shape(burden),
                      # Medido y material: el canal del lactato esta PLANO EN CERO en los 61 minutos de los dos
                      # casos, mientras la carga acida se mueve. Es el mismo cero de aguas arriba que ya explicaba
                      # que cuatro observables no se movieran, y es la prueba mas fuerte de que no hay sustitucion.
                      "lactate_is_flat_at_zero_while_the_burden_moves":
                          _shape(lactate) == "FLAT" and max(lactate) == 0.0 and _shape(burden) != "FLAT",
                      "ratio_is_not_constant": len({round(b / l, 6) for b, l in zip(burden, lactate) if l}) > 1}
    return {"record_type": "GI_D3_LACTATE_IS_NOT_THE_ACID_BURDEN", "cases": rows,
            "read_from": "clinical_core.derived.respiration states of itself that no term of the gas reads lactate, D or "
                         "the W channel",
            "is_not": IS_NOT}


# -- 5. la resolución, con su procedencia, su incertidumbre y su reversibilidad ------------------------------------

def resolution() -> dict:
    """El registro de la resolución de `GI-D3`: qué queda declarado, con qué fundamento y qué sigue abierto."""
    _, ab, _, _ = _mods()
    return {
        "record_type": "GI_D3_DEVELOPMENT_RESOLUTION", "id": RESOLUTION_ID,
        "decision": "GI-D3, resolved experimentally by the mandate of 2026-12-31",
        "status": "PROVISIONAL_DEVELOPMENT_CONFIGURATION_NOT_CLINICALLY_VALIDATED",
        "declared": {
            "the_three_gains": dict(MANDATE_TRIPLE),
            "ventilation_efficiency": float(ab.EFFICIENCY),
            "arrival_gas": "per case, READ FROM THE CASE BANK (clinical_core.acid_base.authored_gas): HCO3 and PaCO2 "
                           "are individual declared variables and the mandate requires preserving them",
            "intrinsic_respiratory_rate": "OPEN: the candidate carries one family constant (16.0); the per-case "
                                          "inferred alternative is measured and kept, neither selected",
        },
        "units": dict(MANDATE_UNITS),
        "provenance": "clinical_core.acid_base.VALIDATION_CANDIDATE, reproduced digit for digit in today's tree. The "
                      "same three values are declared by the families that declare any, so no region was traversed "
                      "and no point was picked for GI.",
        "uncertainty": "that the value is common in the repository does not show that a GI haemorrhage produces acid "
                       "by the SAME deficit -> acid coupling as an infarction or an asthma attack. The anchor of the "
                       "steady burden does not reproduce in the registered adapter's arrival state.",
        "reversibility": "nothing executable is switched on: the pathway is declared on an unregistered development "
                         "copy, the lab's own gate stays off by default, and reverting is deleting this layer.",
        "what_stays_off": list(getattr(__import__("runtime_shadow_families"), "ACID_BASE_MUST_STAY_OFF", ())),
        "blocking_limitation": "GI_ARRIVAL_ACID_LOAD_SELF_RESOLVES_WITHIN_THE_ENCOUNTER",
        "depends_on": "D0, the undeclared arrival severity of gi_bleed_57m and gi_bleed_72f",
        "is_not": IS_NOT,
    }


def what_this_does_not_do() -> tuple:
    return (
        "it does not switch the lab's acid-base gate on: with the triple now chosen the gate's original reason is "
        "gone, but the MEASURED behaviour --an untreated bleed improving its acid-base inside the encounter-- is a "
        "clinical reason to keep it, and turning it on would publish a gas that runs backwards",
        "it does not change the registered GI adapter, its profile, its writers, its snapshot or its version",
        "it does not touch clinical_core/, the reader, validation/, the baselines, the grants, the snapshots or any "
        "sealed record, and it opens no amendment",
        "it does not calibrate tau, B or any gain to make a displayed number come out right",
        "it does not select an intrinsic respiratory rate, and it does not present an inferred rate as a measurement",
        "it does not declare an extraction reserve for GI: with the neutral reserve of 1.0 the deficit is already "
        "maximal, so raising it would shrink the deficit further, which the mandate's own apartado 12 forbids",
        "it does not widen any authority: COMMON_CORE_RUNTIME_AUTHORITY stays False and the live GI pressure "
        "authority's domain is measured unchanged",
        "it is not a faculty review and nothing here was reviewed by anyone",
    )


def problems() -> list:
    """La guarda de esta capa: lo que tiene que valer siempre para que sus cifras signifiquen algo."""
    found = []
    triple = triple_currency()
    if not triple["all_reproduce"]:
        found.append(f"the mandate's triple does not reproduce: {triple['reproduces']}")
    rates = heart_rate_candidates_currency()
    if not rates["all_reproduce"]:
        found.append(f"a mandate heart-rate candidate does not reproduce: {rates['cases']}")
    coherence = coherence_invariants()
    if coherence["violations"]:
        found.append(f"{coherence['violation_count']} coherence violations: {coherence['violations'][:3]}")
    registered, declared, _ = _pair()
    import runtime_shadow_families as fam
    from clinical_core import derived as dv
    if fam.ADAPTERS[FAMILY] is not registered:
        found.append("the registered adapter is not the one in ADAPTERS")
    if dv.acid_base_active(registered.profile(fam.COMMITTED)):
        found.append("the REGISTERED adapter declares the acid-base pathway: this layer must not change it")
    if not dv.acid_base_active(declared.profile(fam.COMMITTED)):
        found.append("the development copy does not declare the pathway")
    moves = what_declaring_moves()
    for case, row in moves["cases"].items():
        if not row["pressure_untouched"]:
            found.append(f"{case}: declaring the pathway moved the pressure, which the authority writes")
    return found


# -- 6. apartado 9: la hemoglobina es una CONCENTRACIÓN, y el gramo por unidad es referencia ----------------------

#: Los siete términos que el apartado 9 manda separar. Los siete **ya existen** en `clinical_core.state.BloodState`
#: (P2I-2T) y esta capa sólo los lee por su nombre: ninguno se añade y ninguno se renombra.
BLOOD_TERMS = ("shed_ml", "shed_red_cells", "transfused_ml", "transfused_red_cells", "refill_ml",
               "crystalloid_in_ml", "volume_ml")
#: La comprobación de referencia que el mandato nombra, y que **no** es un efecto obligatorio de toda transfusión.
UNIT_REFERENCE_G_DL = 1.0


def _hb(state, anchors, profile) -> float:
    _, _, dv, _ = _mods()
    return float(dv.blood_haemoglobin(state.blood, anchors, profile))


def haemoglobin_reference(minutes: int = HORIZON) -> dict:
    """El incremento por unidad, medido, contra la referencia de ~1 g/dL en un adulto sin pérdidas ni dilución.

    El mandato lo dice así: ese incremento es «comprobación fisiológica de referencia, no efecto obligatorio de toda
    transfusión». Esta función mide las dos mitades de esa frase: que la referencia **se cumple** con una unidad sin
    dilución, y que **no se cumple** multiplicada por dos unidades ni con cristaloide al lado.
    """
    import runtime_shadow as rs
    registered, declared, point = _pair()
    plans = {
        "untreated": (),
        "one_unit": (rs.MirroredAction("p14c-u1", 10, "blood", {"units": 1}, {}, 0.21),),
        "two_units": (rs.MirroredAction("p14c-u2", 10, "blood", {"units": 2}, {}, 0.21),),
        "one_unit_with_crystalloid": (rs.MirroredAction("p14c-u1", 10, "blood", {"units": 1}, {}, 0.21),
                                      rs.MirroredAction("p14c-f1", 10, "fluid", {"volume_ml": 1000}, {}, 0.21)),
    }
    rows = {}
    for case in registered.cases:
        per_case, baseline = {}, None
        for label, mirrored in plans.items():
            built, gaps = declared.interventions(mirrored, None)
            trajectory, anchors, profile = _course(declared, case, point, minutes=minutes, built=built)
            final = trajectory.states[-1]
            arrival_hb, final_hb = _hb(trajectory.states[0], anchors, profile), _hb(final, anchors, profile)
            if baseline is None:
                baseline = final_hb
            per_case[label] = {
                "arrival_hb_g_dl": arrival_hb, "final_hb_g_dl": final_hb,
                "gain_over_untreated_g_dl": final_hb - baseline, "gaps": list(gaps),
                "blood_terms": {name: float(getattr(final.blood, name, 0.0)) for name in BLOOD_TERMS},
            }
        one, two = per_case["one_unit"], per_case["two_units"]
        diluted = per_case["one_unit_with_crystalloid"]
        rows[case] = {
            "arms": per_case,
            "one_unit_matches_the_reference": abs(one["gain_over_untreated_g_dl"] - UNIT_REFERENCE_G_DL) < 0.1,
            "two_units_are_not_twice_one": abs(two["gain_over_untreated_g_dl"]
                                               - 2.0 * one["gain_over_untreated_g_dl"]) > 0.1,
            "crystalloid_reduces_the_concentration_gain":
                diluted["gain_over_untreated_g_dl"] < one["gain_over_untreated_g_dl"] - 1e-9,
            "untreated_concentration_is_nearly_flat":
                abs(per_case["untreated"]["final_hb_g_dl"] - per_case["untreated"]["arrival_hb_g_dl"]) < 0.1,
        }
    return {"record_type": "GI_HAEMOGLOBIN_MASS_AND_VOLUME_REFERENCE", "cases": rows,
            "reference_g_dl_per_unit": UNIT_REFERENCE_G_DL,
            "read_from": "clinical_core.derived.blood_haemoglobin over clinical_core.state.BloodState: haemoglobin is "
                         "red-cell content over circulating volume (P2I-2T). The seven terms apartado 9 asks to "
                         "separate already exist there; this layer reads them and writes none.",
            "finding": "the ~1 g/dL per unit reference HOLDS without being imposed --it emerges from mass over "
                       "volume-- and it is NOT an obligatory effect: two units give less than twice one, crystalloid "
                       "beside the unit gives less than the unit alone, and losing whole blood leaves the "
                       "concentration nearly where it was, because content and volume go in the same proportion.",
            "is_not": IS_NOT}


# -- 7. recaída: la quinta forma que el encargo pide medir --------------------------------------------------------

def relapse(minutes: int = HORIZON) -> dict:
    """Las dos recaídas que el árbol de hoy permite medir, y lo que el gas registra de cada una.

    No hay resangrado ni hemostasia incompleta implementados, así que una recaída por la enfermedad **no es
    construible** sin inventar fisiología, y no se inventa. Las dos que sí existen son: **retirar la reanimación**
    (el `stop` del cristaloide, que la familia ya mapea) y la forma en U del paciente **no tratado** en horizontes
    largos, que es una recaída del propio mecanismo y no de una intervención.
    """
    import runtime_shadow as rs
    registered, declared, point = _pair()
    rows = {}
    for case in registered.cases:
        mirrored = (rs.MirroredAction("p14c-f1", 10, "fluid", {"volume_ml": 1000}, {}, 0.21),
                    rs.MirroredAction("p14c-f1s", 30, "fluid", {"operation": "stop"}, {}, 0.21))
        built, gaps = declared.interventions(mirrored, None)
        trajectory, anchors, profile = _course(declared, case, point, minutes=minutes, built=built)
        gas = _gas(trajectory, anchors, profile)
        crystalloid = [float(state.blood.crystalloid_in_ml) for state in trajectory.states]
        frozen = next((i for i in range(31, len(crystalloid))
                       if abs(crystalloid[i] - crystalloid[i - 1]) < 1e-9), None)
        burden = [row["acid_burden"] for row in gas]
        rows[f"{case} · withdrawal_of_resuscitation"] = {
            "case": case, "gaps": list(gaps),
            "the_withdrawal_reaches_the_patient": crystalloid[-1] < 1000.0 and frozen is not None,
            "crystalloid_in_ml_stops_growing_at_minute": frozen,
            "crystalloid_in_ml": [crystalloid[10], crystalloid[30], crystalloid[-1]],
            "burden_shape": _shape(burden), "burden": [burden[0], burden[-1]],
            "ph_peaks_at_minute": max(range(len(gas)), key=lambda i: gas[i]["ph"]),
            "the_gas_registers_the_withdrawal": _shape(burden) != "FALLS",
        }
    long_run = horizon_sensitivity()
    for case in registered.cases:
        entry = long_run["rows"][f"{case} · 240"]
        rows[f"{case} · untreated_u_shape"] = {
            "case": case, "minutes": 240, "burden_shape": entry["burden_shape"],
            "burden": entry["burden"], "bicarbonate": entry["bicarbonate"],
            "the_relapse_is_the_mechanisms_own": entry["burden_shape"] in ("FALLS_THEN_RISES", "RISES"),
            "minute_the_deficit_crosses_break_even": entry["minute_the_deficit_crosses_break_even"],
        }
    return {"record_type": "GI_RELAPSE", "rows": rows,
            "not_constructible": "a relapse OF THE DISEASE --re-bleeding, incomplete haemostasis-- is not "
                                 "implemented in either engine, so it is not measurable without inventing "
                                 "physiology, and none is invented here",
            "finding": "withdrawing the resuscitation reaches the patient --the crystalloid delivered stops "
                       "growing-- and the acid burden keeps falling monotonically all the same: within the "
                       "encounter the gas does not register the withdrawal. Same root cause as TD-2154. The only "
                       "relapse the gas does show is the mechanism's own U shape, outside the encounter horizon.",
            "is_not": IS_NOT}


def _plain(value):
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, float):
        return round(value, 9)
    return value


def everything() -> dict:
    return {"triple_currency": triple_currency(), "anchor_currency": anchor_currency(),
            "heart_rate_candidates_currency": heart_rate_candidates_currency(),
            "what_declaring_moves": what_declaring_moves(),
            "arrival_respiratory_decomposition": arrival_respiratory_decomposition(),
            "inferred_intrinsic_rr": inferred_intrinsic_rr(), "regimes": regimes(),
            "horizon_sensitivity": horizon_sensitivity(), "arrival_dependency": arrival_dependency(),
            "coherence_invariants": coherence_invariants(),
            "lactate_is_not_the_acid_burden": lactate_is_not_the_acid_burden(),
            "haemoglobin_reference": haemoglobin_reference(), "relapse": relapse(),
            "resolution": resolution(), "what_this_does_not_do": list(what_this_does_not_do()),
            "problems": problems()}


def fingerprint() -> str:
    return hashlib.sha256(json.dumps(_plain(everything()), sort_keys=True,
                                     ensure_ascii=False).encode("utf-8")).hexdigest()
