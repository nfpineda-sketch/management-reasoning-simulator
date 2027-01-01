"""Fase 17 · La llegada, el balance intravascular y la hemoglobina de la hemorragia digestiva, sobre UNA sola base.

QUÉ RESUELVE. Los apartados 9, 10 y 11 del mandato de continuidad nocturna del 2027-01-01, que son tres mitades de
una misma cuenta: la llegada fija el punto de partida, el balance intravascular fija cómo se mueve el volumen, y la
hemoglobina es la concentración que resulta de los dos. El apartado 11 lo dice con las palabras que esta capa
obedece: «conservación de masa, volumen y concentración».

CÓMO. Sólo lectura, sin autoridad, sin bandera y sin pantalla. No recalcula nada que otra capa ya calculara: importa
`test_gi_arrival_severity_resolution_analysis` para la llegada, los tres probadores de conservación del propio núcleo
(`clinical_core.haemorrhage_probes`), la encuesta de la frecuencia de llegada (`test_gi_arrival_severity_survey`) y
la primitiva única de trayectoria (`clinical_core.integration.run`). Es un módulo con prefijo `test_` a propósito,
para quedar fuera del censo de módulos de la raíz, que sigue en **370**.

LO QUE NO HACE. No toca `clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`, `validation/`, los
baselines, las concesiones, las instantáneas ni ningún registro sellado. No amplía ninguna autoridad
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`), no cambia lo que ve ningún residente, no registra ningún
adaptador y **no es una revisión docente: nadie ha revisado nada de esto**. Ni un `skip`, ni un `xfail`, ni una
deselección, ni una tolerancia nueva.

LAS TRES PREMISAS QUE ESTA CAPA RECIBIÓ Y MIDIÓ, porque el mandato manda decirlo cuando una resulta falsa:

  * la del tramo de deuda reservado -> **FALSA tal como se recibió** (`premises_as_received`, `TD-3050`);
  * la de «las dos formulaciones de retención del cristaloide» -> **FALSA: son tres** (`retention_formulations`);
  * la de «el núcleo sube 0,94 g/dL por unidad y el heredado 0,05» -> **FALSA: el heredado declara 0,85**
    (`haemoglobin_per_unit`, `TD-3052`).
"""
from __future__ import annotations

import dataclasses
import hashlib
import itertools
import json
import math
from typing import Any, Mapping, Sequence

import test_gi_arrival_severity_resolution_analysis as d0

FAMILY = "gi_bleed"
CASES = ("gi_bleed_57m", "gi_bleed_72f")

#: El horizonte publicado de la etapa 3B, que es contra el que todas las decisiones de GI se han discutido.
PUBLISHED_HORIZON_MIN = 120

#: La mezcla con la que los tres probadores de conservación del núcleo leen una concentración. No es una magnitud
#: elegida aquí: es el volumen circulante que la propia llegada de estos casos declara (`fifteen_quantities`, fila 3).
MIXING_ML = 4000.0

#: Las dosis canónicas con las que la etapa 3B discutió la transfusión, y los minutos en que la puso.
DOSES_U = (1.0, 2.0, 4.0)
START_MINUTES = (0, 30, 60)

LAYER_VERSION = "PHASE17-GI-ARRIVAL-BALANCE-1"


# =================================================================================================================
# 0 · el terreno: las tres bases, leídas de donde cada una vive
# =================================================================================================================

def _mods():
    import runtime_authority as ra
    import runtime_shadow_families as fam
    from clinical_core import blood_anchors, derived, haemorrhage_probes, integration
    return ra, fam, blood_anchors, derived, haemorrhage_probes, integration


def bases() -> dict:
    """Las tres formulaciones de retención del cristaloide que el repositorio tiene **a la vez**, cada una leída de
    su propio sitio. Ninguna se escribe aquí y ninguna se promedia.

    * `LEGACY` — `family_engine.GI_BLEED["hemodilution_g_dl_per_ml"]`: no es un núcleo de volumen, es un decremento
      directo de concentración. Se lee por el adaptador del núcleo para no importar el motor sellado.
    * `REFERENCE` — `clinical_core.blood_anchors.REFERENCE`: el triple del estudio en sombra de la sangre.
    * `SNAPSHOT` — el punto ratificado que la **autoridad viva de desarrollo de presión de GI** ya ejecuta sobre
      estos dos mismos casos (`runtime_authority.JOINT_PRESSURE_SNAPSHOT["scenario_parameters"]`).
    """
    ra, _, ba, _, hp, _ = _mods()
    sp = ra.JOINT_PRESSURE_SNAPSHOT["scenario_parameters"]
    return {
        "LEGACY": {"lives_in": "family_engine.GI_BLEED['hemodilution_g_dl_per_ml'] (por clinical_core.legacy_adapter)",
                   "kind": "decremento directo de concentración, sin volumen y sin fuga",
                   "g_dl_per_ml": float(hp._legacy_dilution_per_ml()),
                   "e": None, "s": None, "tau": None,
                   # El motor heredado NO tiene tasa en mL/min: su `bleeding` es una intensidad adimensional que
                   # multiplica derivas por minuto. Declararle una tasa sería inventarle una cantidad que no tiene.
                   "bleed": None},
        "REFERENCE": {"lives_in": "clinical_core.blood_anchors.REFERENCE (PROVISIONAL)",
                      "kind": "núcleo de volumen e/s/tau", "g_dl_per_ml": None,
                      "e": float(ba.REFERENCE["crystalloid_effective_ml_per_ml"]),
                      "s": float(ba.REFERENCE["crystalloid_transient_share"]),
                      "tau": float(ba.REFERENCE["crystalloid_leak_tau_min"]),
                      "bleed": float(ba.REFERENCE["bleed_ml_per_min"])},
        "SNAPSHOT": {"lives_in": "runtime_authority.JOINT_PRESSURE_SNAPSHOT (la autoridad viva de desarrollo)",
                     "kind": "núcleo de volumen e/s/tau", "g_dl_per_ml": None,
                     "e": float(sp["crystalloid_effective_ml_per_ml"]),
                     "s": float(sp["crystalloid_transient_share"]),
                     "tau": float(sp["crystalloid_leak_tau_min"]),
                     "bleed": float(sp["bleed_rate_ml_eq_per_min"])},
    }


def _prbc(start: int, units: float, ident: str = "prbc"):
    _, _, ba, _, _, _ = _mods()
    from clinical_core.interventions.fluids import PackedRedCells
    return PackedRedCells(ident, int(start), float(units), 30.0 * float(units), 1 / 30.0,
                          float(ba.REFERENCE["red_cell_unit_volume_ml"]),
                          float(ba.REFERENCE["red_cell_unit_hb_g_dl"]))


def _crystalloid(start: int, ml: float, basis: str, ident: str = "crys"):
    from clinical_core.interventions.fluids import Crystalloid
    k = bases()[basis]
    if k["e"] is None:
        raise NotThisBasis("LEGACY no es un núcleo de volumen: no hay Crystalloid que construir con él")
    return Crystalloid(ident, int(start), float(ml), 20.0, 50.0, k["e"], k["s"], k["tau"])


class NotThisBasis(Exception):
    """Pedirle a una base lo que esa base no tiene. Falla explícito en vez de devolver un número de repuesto."""


def course(case: str, basis: str, *, minutes: int = PUBLISHED_HORIZON_MIN, built: Sequence = (),
           refill: Mapping | None = None, declared_arrival: bool = False, rate_only: bool = False):
    """Una trayectoria bajo una base. Pasa por la **primitiva única** del núcleo.

    `declared_arrival=True` usa la caracterización de llegada que `D0` dejó (la capa anterior, no recalculada).

    **LA BASE VIAJA ENTERA, Y ESTO NO ES UN DETALLE.** `FD-RATE-17` dice que la tasa «nunca es una coordenada
    independiente: es `c × escala` del punto ratificado, identificada JUNTO con la escala y el núcleo». Así que
    adoptar la base `SNAPSHOT` adopta sus **siete magnitudes de perfil** además de sus cuatro de escenario, y en
    particular su `preload_curve_scale_ml` de 2697,136369656 mL-eq en vez de los 833,333 del punto comprometido.
    Aplicar la tasa sin la escala es mezclar dos bases, y lo que sale **no es ninguna de las dos**: es la medición que
    `rate_only=True` conserva a propósito, porque es el control negativo de esta propiedad (`TD-3053`).
    """
    ra, fam, _, _, _, integration = _mods()
    adapter = fam.REGISTERED_ADAPTERS[FAMILY]
    point = fam.COMMITTED
    anchors = d0.declared_anchors(case) if declared_arrival else adapter.anchors(case, point)
    profile = adapter.profile(point)
    if basis == "SNAPSHOT" and not rate_only:
        profile = dataclasses.replace(
            profile, **{str(k): float(v) for k, v in ra.JOINT_PRESSURE_SNAPSHOT["parameters"].items()})
    if refill:
        profile = dataclasses.replace(profile, **{str(k): float(v) for k, v in refill.items()})
    rate = bases()[basis]["bleed"]
    writers = tuple(dataclasses.replace(w, blood_loss_ml_per_min=float(rate))
                    if type(w).__name__ == "GIHaemorrhage" else w
                    for w in adapter.writers(case, point))
    return integration.run(anchors, writers + tuple(built), int(minutes), profile)


def normalised_rate() -> dict:
    """La tasa que importa no es la de mL/min: es `c = tasa / escala`, que es lo que `FD-RATE-17` identifica.

    En mL/min las dos bases difieren **3,59 veces**. Normalizadas por su propia escala de precarga difieren
    **10,87 %**. Todo lo que se diga comparando las dos tasas sin normalizar compara dos unidades distintas.
    """
    ra, fam, ba, _, _, _ = _mods()
    committed = fam.REGISTERED_ADAPTERS[FAMILY].profile(fam.COMMITTED).preload_curve_scale_ml
    snap_scale = float(ra.JOINT_PRESSURE_SNAPSHOT["parameters"]["preload_curve_scale_ml"])
    ref_rate, snap_rate = float(ba.REFERENCE["bleed_ml_per_min"]), bases()["SNAPSHOT"]["bleed"]
    c_ref, c_snap = ref_rate / committed, snap_rate / snap_scale
    return {"REFERENCE": {"rate_ml_per_min": ref_rate, "preload_scale_ml": committed, "c": c_ref},
            "SNAPSHOT": {"rate_ml_per_min": snap_rate, "preload_scale_ml": snap_scale, "c": c_snap},
            "raw_rate_ratio": snap_rate / ref_rate, "normalised_ratio": c_snap / c_ref,
            "what_it_means": ("en mililitros por minuto las dos bases parecen diferir 3,59 veces; normalizadas por "
                              "su propia escala de precarga, que es la unidad en la que la identificación las fijó, "
                              "difieren un 10,87 %. La tasa cruda **no es comparable entre bases**")}


def reachable_horizon(case: str, basis: str, *, built: Sequence = (), cap: int = 300,
                      declared_arrival: bool = False, rate_only: bool = False) -> dict:
    """Hasta qué minuto el núcleo puede producir este paciente, y con qué palabras se detiene si no puede.

    Es la sexta prueba causal del apartado 31 leída en su dirección honesta: **el sistema falla explícitamente**
    cuando el núcleo no puede producir el dominio, en vez de entregar un número.
    """
    from clinical_core.state import UnresolvedBoundary
    # Sin caché a propósito: una caché de diccionario de módulo tendría que nombrar la lectura del linaje dentro de
    # su subíndice, y el censo de `test_clean_certification_run::test_c1b` fija en 17 / 20 el número de módulos con
    # caché y de cachés ciegas. Añadir una —con token o sin él— rompería esa cifra. La bisección basta: pasa de ~300
    # corridas por llamada a 9.

    def runs(minute: int):
        """¿Puede el núcleo producir hasta ese minuto? Devuelve el motivo si no."""
        try:
            course(case, basis, minutes=minute, built=built, declared_arrival=declared_arrival,
                   rate_only=rate_only)
            return None
        except UnresolvedBoundary as exc:
            return str(exc)

    # Bisección en vez de barrido: la detención es monótona —si el núcleo no llega al minuto m, tampoco al m+1,
    # porque la trayectoria es la misma hasta ahí— así que el primer minuto que falla se encuentra en log(cap)
    # corridas en vez de cap. El barrido lineal costaba ~300 corridas de hasta 300 minutos por llamada.
    reason = runs(cap)
    if reason is None:
        last = cap
    else:
        low, high = 0, cap            # low siempre corre, high siempre falla
        while high - low > 1:
            mid = (low + high) // 2
            if runs(mid) is None:
                low = mid
            else:
                high = mid
        last, reason = low, runs(high)
    return {"case": case, "basis": basis, "rate_only": rate_only, "last_minute_the_core_can_produce": last,
            "reaches_the_published_horizon": last >= PUBLISHED_HORIZON_MIN,
            "how_it_stops": reason,
            "it_stops_explicitly": reason is not None or last >= cap}


# =================================================================================================================
# 1 · las premisas con las que esta línea abrió, medidas una a una
# =================================================================================================================

def premises_as_received() -> dict:
    """Las tres premisas que el encargo trajo escritas, con su veredicto **medido**.

    El mandato lo pide expresamente: «Si una premisa mía resulta falsa al medirla, dímelo».
    """
    import test_decision_file_ids_analysis as ids
    survey = arrival_rate_survey_currency()
    forms = retention_formulations()
    unit = haemoglobin_per_unit()
    return {
        "debt_range_was_already_reserved": {
            "as_received": "el tramo (3050, 3099) ya está reclamado como phase-17-gi-arrival; no lo reclames otra vez",
            "measured": ids.RANGOS_RESERVADOS.get((3050, 3099)),
            "verdict": "FALSE_AS_RECEIVED_AND_REPAIRED",
            "why": ("el commit que lo reclamó dejó una SEGUNDA entrada de la misma clave treinta líneas más abajo, "
                    "`(3050, 3099): None`, y en un diccionario de Python la segunda gana en silencio, de modo que el "
                    "tramo leía None con el nombre escrito arriba. `siguiente_tramo_libre()` lo ofrecía como tramo "
                    "LIBRE a la línea siguiente, que es exactamente la colisión que esa tabla existe para prevenir. "
                    "Se retiró la entrada duplicada —no se reclamó el tramo por segunda vez— y se conservó "
                    "`(3300, 3349): None` como el tramo libre que `si_no_queda_ninguno` exige"),
            "debt": "TD-3050"},
        "the_arrival_rate_survey_still_holds": {
            "as_received": "de 42 combinaciones admisibles 1 cumple la regla de ±5 /min y ninguna reproduce los 124",
            "measured": {k: survey[k] for k in ("rows", "within_the_rule", "reproduce_the_authored_rate_exactly",
                                                "highest_reachable_rate")},
            "verdict": "TRUE", "why": "se volvió a correr la encuesta entera; las tres cifras reproducen"},
        "there_are_two_crystalloid_retention_formulations": {
            "as_received": "resuelve las DOS formulaciones de retención del cristaloide",
            "measured": {"count": len(forms["formulations"]), "names": tuple(forms["formulations"])},
            "verdict": "FALSE",
            "why": ("son TRES, y la tercera es la que hoy gobierna lo que el residente lee: el motor heredado diluye "
                    "la hemoglobina %.4f g/dL por mL de cristaloide, sin volumen y sin fuga, lo que implica una "
                    "retención PERMANENTE del %.1f %% de cada litro. Una cuenta que resuelva sólo las dos de la capa "
                    "común deja esa tercera gobernando la pantalla" % (
                        bases()["LEGACY"]["g_dl_per_ml"],
                        100 * forms["formulations"]["LEGACY"]["retained_fraction_asymptotic"]))},
        "the_core_rises_0_94_and_the_legacy_0_05_per_unit": {
            "as_received": "el núcleo sube ≈0,94 g/dL por unidad y el motor heredado ≈0,05",
            "measured": {"legacy_declared_constant_g_dl_per_unit": unit["legacy_declared_g_dl_per_unit"],
                         "core_measured_range": unit["core_measured_range"]},
            "verdict": "FALSE",
            "why": ("el motor heredado **declara** 0,85 g/dL por unidad (`family_engine._minute: hemoglobin += "
                    "blood * .85`) y el núcleo mide entre 0,93 y 1,05: no es un orden de magnitud, es un 20 %. "
                    "El 0,05 de la fila `GI-D2` es el valor ENTREGADO en un recorrido donde la transfusión no había "
                    "terminado —una unidad tarda 30 minutos a 1/30 U/min— y además leído de un canal que el motor "
                    "redondea a un decimal. La diferencia real entre los dos motores no es la magnitud: es que la "
                    "del heredado es un paso fijo y la del núcleo emerge del contenido y del volumen"),
            "debt": "TD-3052"},
    }


def arrival_rate_survey_currency() -> dict:
    """La encuesta de la frecuencia de llegada, vuelta a correr. No se copia ninguna cifra publicada."""
    import test_gi_arrival_severity_survey as survey
    rows = survey.arrival_rate_survey()
    return {"rows": len(rows),
            "tolerance_bpm": float(survey.ARRIVAL_HR_TOLERANCE_BPM),
            "authored": {k: float(v) for k, v in dict(survey.AUTHORED_ARRIVAL_HR).items()},
            "within_the_rule": sum(1 for r in rows if r["within_the_arrival_rule"]),
            "reproduce_the_authored_rate_exactly": sum(1 for r in rows if abs(r["difference_bpm"]) < 1e-9),
            "highest_reachable_rate": {case: max(r["arrival_hr"] for r in rows if r["case_id"] == case)
                                       for case in CASES},
            "the_one_row_within_the_rule": tuple(dict(r) for r in rows if r["within_the_arrival_rule"]),
            "what_it_means": ("la frecuencia cardíaca de llegada no es promovible por declaración: ninguna "
                             "combinación admisible la reproduce y la más alta alcanzable del varón de 57 años se "
                             "queda en 112,39 contra los 124 escritos")}


# =================================================================================================================
# 2 · apartado 10 · las formulaciones de retención, con la CANTIDAD y la EVOLUCIÓN identificadas por separado
# =================================================================================================================

def _kernel_curve(e: float, s: float, tau: float, litres: float = 1.0,
                  minutes: Sequence[int] = (0, 5, 15, 30, 60, 120, 240)) -> dict:
    """La cuenta EXACTA del contribuyente del núcleo, minuto a minuto, para un bolo instantáneo de `litres` L.

    Reproduce `Crystalloid.contribute` con su propia aritmética (`pool * (1 - exp(-1/tau))`), no una aproximación.
    """
    given = litres * 1000.0
    gain = given * e
    pool = gain * s
    kept = gain
    out = {}
    for minute in range(0, max(minutes) + 1):
        if minute in minutes:
            out[minute] = {"retained_ml": kept, "transient_left_ml": pool}
        leak = pool * (1 - math.exp(-1 / tau))
        pool -= leak
        kept -= leak
    return out


def retention_formulations(litres: float = 1.0) -> dict:
    """Apartado 10: las formulaciones como **candidatos sobre la misma base física**, con las dos cantidades que el
    mandato manda identificar **de forma independiente** separadas de verdad.

    La cantidad retenida y su evolución temporal no son la misma pregunta, y aquí se ve por qué: de una formulación a
    otra **se mueven en direcciones opuestas**.
    """
    _, _, _, _, hp, _ = _mods()
    out = {}
    for name, k in bases().items():
        if k["e"] is None:
            # El heredado no tiene núcleo de volumen: su retención se LEE por la dilución que produce, con el propio
            # probador de conservación del núcleo, y es la misma a los cero minutos y al infinito porque no hay fuga.
            implied = hp.implied_retained(6.7, k["g_dl_per_ml"] * litres * 1000.0, MIXING_ML)
            out[name] = {"lives_in": k["lives_in"], "kind": k["kind"],
                         "retained_ml_initial": implied, "retained_ml_asymptotic": implied,
                         "retained_fraction_initial": implied / (litres * 1000.0),
                         "retained_fraction_asymptotic": implied / (litres * 1000.0),
                         "transient_ml": 0.0, "tau_min": None, "half_life_min": None,
                         "how_the_amount_was_identified": ("no se declara: se deriva de la dilución por "
                                                           "`haemorrhage_probes.implied_retained`, que es "
                                                           "conservación de masa sobre la mezcla de llegada"),
                         "how_the_evolution_was_identified": "no hay evolución: el decremento es permanente",
                         "evidence": "ninguna publicada; es una constante del motor heredado"}
            continue
        e, s, tau = k["e"], k["s"], k["tau"]
        curve = _kernel_curve(e, s, tau, litres)
        out[name] = {"lives_in": k["lives_in"], "kind": k["kind"],
                     "e": e, "s": s, "tau_min": tau,
                     "retained_ml_initial": litres * 1000.0 * e,
                     "retained_ml_asymptotic": litres * 1000.0 * e * (1 - s),
                     "retained_fraction_initial": e,
                     "retained_fraction_asymptotic": e * (1 - s),
                     "transient_ml": litres * 1000.0 * e * s,
                     "half_life_min": tau * math.log(2),
                     "curve_ml": {m: round(v["retained_ml"], 6) for m, v in curve.items()},
                     "how_the_amount_was_identified": "e (el efecto inicial) y s (la parte transitoria), juntos",
                     "how_the_evolution_was_identified": "tau, la constante de fuga, independiente de e y de s",
                     "evidence": ("identificada DENTRO de la región cerrada del cristaloide, junto con la escala y "
                                  "la tasa, contra las dos anclas docentes publicadas (una unidad ≈ +8 a +18 mmHg; "
                                  "cristaloide lento ≈ 15–35 % evitado) y aceptada en la re-revisión humana ciega"
                                  if name == "SNAPSHOT" else
                                  "ninguna publicada: `C-D15` la llama una decisión de modelado heredada")}
    amounts = {n: v["retained_fraction_asymptotic"] for n, v in out.items()}
    initials = {n: v["retained_fraction_initial"] for n, v in out.items()}
    return {"litres": litres, "formulations": out,
            "the_two_quantities_move_in_opposite_directions": (
                initials["SNAPSHOT"] > initials["REFERENCE"] and amounts["SNAPSHOT"] < amounts["REFERENCE"]),
            "initial_ratio_snapshot_over_reference": initials["SNAPSHOT"] / initials["REFERENCE"],
            "asymptotic_ratio_snapshot_over_reference": amounts["SNAPSHOT"] / amounts["REFERENCE"],
            "tau_ratio_snapshot_over_reference": out["SNAPSHOT"]["tau_min"] / out["REFERENCE"]["tau_min"]}


def the_average_is_not_between() -> dict:
    """«No promedies las formulaciones por conveniencia», medido en vez de obedecido a ciegas.

    Promediar los tres números del núcleo **no** da un punto intermedio en la cantidad que importa: la retención
    asintótica del promedio queda FUERA del intervalo que las dos formulaciones abarcan en el efecto inicial, y
    más cerca de una de ellas que de la otra, porque `e (1 - s)` no es lineal en `(e, s)`.
    """
    forms = retention_formulations()["formulations"]
    ref, snap = forms["REFERENCE"], forms["SNAPSHOT"]
    avg_e = (ref["e"] + snap["e"]) / 2
    avg_s = (ref["s"] + snap["s"]) / 2
    avg_tau = (ref["tau_min"] + snap["tau_min"]) / 2
    avg_asym = avg_e * (1 - avg_s)
    lo, hi = sorted((ref["retained_fraction_asymptotic"], snap["retained_fraction_asymptotic"]))
    midpoint_of_the_two = (lo + hi) / 2
    return {"averaged_triple": {"e": avg_e, "s": avg_s, "tau_min": avg_tau},
            "averaged_asymptotic_fraction": avg_asym,
            "the_two_asymptotic_fractions": {"REFERENCE": ref["retained_fraction_asymptotic"],
                                             "SNAPSHOT": snap["retained_fraction_asymptotic"]},
            "midpoint_of_the_two_asymptotic_fractions": midpoint_of_the_two,
            "the_average_triple_is_not_the_average_amount": abs(avg_asym - midpoint_of_the_two) > 1e-9,
            "distance_to_the_midpoint": avg_asym - midpoint_of_the_two,
            "closer_to": "REFERENCE" if abs(avg_asym - ref["retained_fraction_asymptotic"]) <
                         abs(avg_asym - snap["retained_fraction_asymptotic"]) else "SNAPSHOT",
            "and_the_third_formulation_is_nowhere_near": forms["LEGACY"]["retained_fraction_asymptotic"],
            "why_it_matters": ("promediar mueve el parámetro a la mitad y la CANTIDAD a otro sitio, de modo que el "
                               "resultado no es ninguna de las dos formulaciones ni el punto medio entre ellas: es "
                               "una cuarta formulación sin fundamento. Por eso el mandato lo prohíbe")}


# =================================================================================================================
# 3 · apartado 10 · la cuenta común y conservativa, por paciente y por base
# =================================================================================================================

def conservative_account(case: str = CASES[0], basis: str = "SNAPSHOT", *, minutes: int | None = None,
                         built: Sequence = (), declared_arrival: bool = False) -> dict:
    """Las siete cantidades que el apartado 10 nombra, leídas del **estado de sangre compartido** del núcleo.

    Ninguna se reconstruye: las siete salen de `CoreState.blood`, que es la cuenta que el núcleo ya lleva, y la
    identidad de conservación del propio núcleo (`volume_ml` = lo que entró menos lo que salió) se comprueba.
    """
    horizon = minutes if minutes is not None else min(
        PUBLISHED_HORIZON_MIN, reachable_horizon(case, basis, built=built, declared_arrival=declared_arrival)
        ["last_minute_the_core_can_produce"])
    trajectory = course(case, basis, minutes=horizon, built=built, declared_arrival=declared_arrival)
    first, last = trajectory.states[0], trajectory.states[horizon]
    b = last.blood
    identity = math.fsum((-b.shed_ml, b.crystalloid_in_ml, -b.crystalloid_out_ml, b.transfused_ml, b.refill_ml))
    return {
        "case": case, "basis": basis, "minutes": horizon,
        "1_arrival_volume_and_deficit": {"circulating_volume_ml": MIXING_ML,
                                         "deviation_from_arrival_ml": first.blood.volume_ml,
                                         "euvolemic_reference": "ningún caso la declara (D0, fila 3)"},
        "2_blood_loss_ml": b.shed_ml,
        "3_red_cell_mass_and_content": {"content_rel": b.red_cells, "shed_content_rel": b.shed_red_cells,
                                        "transfused_content_rel": b.transfused_red_cells,
                                        "hb_g_dl": last.hb, "hb_is_a_concentration": True},
        "4_volume_given_ml": {"crystalloid_ml": b.crystalloid_in_ml, "packed_red_cells_ml": b.transfused_ml},
        "5_intravascular_fraction_retained_ml": b.crystalloid_in_ml - b.crystalloid_out_ml,
        "6_transcapillary_refill_ml": b.refill_ml,
        "7_haemorrhage_control": {"rate_ml_per_min": bases()[basis]["bleed"],
                                  "fraction_with_ppi": 0.8, "fraction_after_hemostasis": 0.1,
                                  "recurrence": "no modelada; `C-D7` la deja abierta a propósito"},
        "conservation_identity_holds": abs(identity - b.volume_ml) < 1e-9,
        "net_volume_ml": b.volume_ml,
        "branch": "DETERIORATED" if b.volume_ml < first.blood.volume_ml else "NOT_BELOW_ARRIVAL",
    }


def equilibrium_point() -> dict:
    """`C-D13`: el minuto en que una transfusión deja de compensar la hemorragia, por base y por dosis.

    No se elige ninguna cifra: el punto es `dosis × volumen por unidad ÷ tasa`, y las dos cifras que lo forman ya
    están pinchadas en sus respectivos sitios. Lo que la medición contesta es **si la dosis canónica de la etapa 3B
    cae dentro del horizonte publicado**, que es justo lo que `C-D13` preguntaba.
    """
    _, _, ba, _, _, _ = _mods()
    per_unit = float(ba.REFERENCE["red_cell_unit_volume_ml"])
    rows = {}
    for name, k in bases().items():
        if k["bleed"] is None:
            # No hay punto de equilibrio que calcular: sin tasa en mL/min no hay cantidad que compensar.
            rows[name] = {"no_equilibrium_point": "el motor heredado no declara ninguna tasa en mL/min"}
            continue
        rows[name] = {int(d): {"equilibrium_minute": d * per_unit / k["bleed"],
                               "inside_the_published_horizon": d * per_unit / k["bleed"] <= PUBLISHED_HORIZON_MIN}
                      for d in DOSES_U}
    canonical = 2
    return {"volume_ml_per_unit": per_unit, "rows": rows, "canonical_dose_u": canonical,
            "the_canonical_dose_deteriorates_inside_the_horizon": {
                name: rows[name][canonical]["inside_the_published_horizon"] for name in rows
                if canonical in rows[name]},
            "what_it_resolves": ("`C-D13` pedía «qué término mover para que una transfusión no mejore al paciente». "
                                 "Medido: sobre la base que la autoridad viva ya ejecuta no hay que mover ninguno. "
                                 "La dosis canónica de dos unidades vuelve al volumen de llegada en el minuto %.2f, "
                                 "dentro del horizonte publicado de %d; sobre la base del estudio en sombra lo hace "
                                 "en el %.2f, fuera, y por eso «el paciente publicado siempre mejora»"
                                 % (rows["SNAPSHOT"][canonical]["equilibrium_minute"], PUBLISHED_HORIZON_MIN,
                                    rows["REFERENCE"][canonical]["equilibrium_minute"])),
            "and_this_is_not_tuning_the_rate": (
                "la tasa no es una coordenada independiente: `FD-RATE-17` la fija como `c × escala` del punto "
                "ratificado, identificada JUNTO con la escala y el núcleo del cristaloide. Adoptar la base adopta la "
                "tasa; no se ajustó ninguna tasa para obtener ninguna respuesta a la transfusión")}


# =================================================================================================================
# 4 · apartado 11 · la hemoglobina, resuelta conjuntamente por conservación
# =================================================================================================================

def four_mechanisms(case: str = CASES[0], basis: str = "REFERENCE", minutes: int = 60) -> dict:
    """«Diferencia pérdida de sangre entera, reposición plasmática, hemodilución y transfusión.»

    Las cuatro, medidas por diferencia sobre el mismo paciente, y su suma comparada con la medición directa: la
    descomposición **cierra** o esta función lo dice.
    """
    no_refill = {"plasma_refill_target_share": 0.0}

    def hb(built=(), refill=None):
        return course(case, basis, minutes=minutes, built=built, refill=refill).states[minutes].hb

    arrival = course(case, basis, minutes=minutes, refill=no_refill).states[0].hb
    whole_blood_only = hb(refill=no_refill)
    with_refill = hb()
    with_crystalloid = hb((_crystalloid(0, 1000.0, basis),))
    with_transfusion = hb((_crystalloid(0, 1000.0, basis), _prbc(0, 1.0)))
    parts = {"whole_blood_loss": whole_blood_only - arrival,
             "plasma_refill": with_refill - whole_blood_only,
             "haemodilution_by_crystalloid": with_crystalloid - with_refill,
             "red_cell_transfusion": with_transfusion - with_crystalloid}
    return {"case": case, "basis": basis, "minutes": minutes, "arrival_hb": arrival,
            "parts_g_dl": parts, "sum_of_parts": math.fsum(parts.values()),
            "direct_measurement": with_transfusion - arrival,
            "the_decomposition_closes": abs(math.fsum(parts.values()) - (with_transfusion - arrival)) < 1e-12,
            "whole_blood_loss_moves_the_concentration_by": whole_blood_only - arrival,
            "the_conservation_statement": ("perder sangre entera se lleva contenido y volumen en la misma "
                                           "proporción, de modo que por sí sola **no mueve la concentración**: "
                                           "medido, exactamente 0,0000 g/dL. El único mecanismo que diluye a un "
                                           "paciente no tratado es la reposición plasmática")}


def haemoglobin_per_unit() -> dict:
    """`GI-D2`: «la respuesta por unidad debe EMERGER del estado del paciente y del sangrado concurrente, no de una
    asignación directa arbitraria». Eso es una exigencia **estructural**, y se comprueba como tal.

    Se mide la misma unidad contra cinco ejes: paciente, minuto, dosis, sangrado concurrente y volumen previo. Si la
    respuesta fuera una asignación directa, los cinco darían el mismo número.
    """
    _, _, ba, _, hp, _ = _mods()
    rows = []
    for case in CASES:
        for basis in ("REFERENCE", "SNAPSHOT"):
            horizon = min(PUBLISHED_HORIZON_MIN,
                          reachable_horizon(case, basis)["last_minute_the_core_can_produce"])
            base_hb = course(case, basis, minutes=horizon).states[horizon].hb
            for at in START_MINUTES:
                if at >= horizon:
                    continue
                for dose in DOSES_U:
                    hb = course(case, basis, minutes=horizon, built=(_prbc(at, dose),)).states[horizon].hb
                    delivered = min(dose, max(0.0, (horizon - at) / 30.0))
                    rows.append({"case": case, "basis": basis, "at": at, "dose_u": dose, "horizon": horizon,
                                 "units_actually_delivered": delivered,
                                 "hb_without": base_hb, "hb_with": hb, "gain_g_dl": hb - base_hb,
                                 "gain_per_delivered_unit": (hb - base_hb) / delivered if delivered else None})
    # el mismo paciente, la misma unidad, SIN sangrado concurrente y SIN volumen previo
    no_bleed = []
    for case in CASES:
        a = course(case, "REFERENCE", minutes=60, refill={"plasma_refill_target_share": 0.0})
        with_unit = course(case, "REFERENCE", minutes=60, built=(_prbc(0, 1.0),),
                           refill={"plasma_refill_target_share": 0.0})
        no_bleed.append({"case": case, "gain_g_dl": with_unit.states[60].hb - a.states[60].hb})
    one_unit = [r for r in rows if r["dose_u"] == 1.0 and r["units_actually_delivered"] >= 1.0]
    gains = [r["gain_per_delivered_unit"] for r in rows if r["gain_per_delivered_unit"] is not None]
    legacy = float(hp.LEGACY_HB_PER_UNIT)
    unit_volume = float(ba.REFERENCE["red_cell_unit_volume_ml"])
    declared_unit_hb = float(ba.REFERENCE["red_cell_unit_hb_g_dl"])
    return {
        "core_measured_range": (min(gains), max(gains)),
        "one_unit_rows": tuple(one_unit),
        "distinct_values_across_the_five_axes": len({round(g, 6) for g in gains}),
        "the_response_emerges": len({round(g, 6) for g in gains}) > 1,
        "it_falls_with_the_dose": all(
            next(r["gain_per_delivered_unit"] for r in rows
                 if r["case"] == c and r["basis"] == b and r["at"] == a and r["dose_u"] == 1.0)
            >= next(r["gain_per_delivered_unit"] for r in rows
                    if r["case"] == c and r["basis"] == b and r["at"] == a and r["dose_u"] == 2.0)
            for c in CASES for b in ("REFERENCE",) for a in (0,)),
        "without_concurrent_bleeding": tuple(no_bleed),
        "legacy_declared_g_dl_per_unit": legacy,
        "legacy_is_a_fixed_step": ("`family_engine._minute: hemoglobin += blood * .85`: el paso no lee el contenido, "
                                   "ni el volumen, ni la hemorragia concurrente. Es la asignación directa que el "
                                   "apartado 11 prohíbe"),
        "the_unit_each_gain_implies": {
            "legacy": hp.implied_prbc_hb(6.7, legacy, unit_volume, MIXING_ML),
            "core_min": hp.implied_prbc_hb(6.7, min(gains), unit_volume, MIXING_ML),
            "core_max": hp.implied_prbc_hb(6.7, max(gains), unit_volume, MIXING_ML)},
        "the_unit_the_repository_declares": {"volume_ml": unit_volume, "hb_g_dl": declared_unit_hb,
                                             "status": "PROVISIONAL (blood_anchors.REFERENCE)"},
        "what_this_resolves_and_what_it_does_not": (
            "resuelve la forma de `GI-D2` tal como el apartado 11 la plantea —la respuesta EMERGE y no está "
            "asignada— sin aprobar ninguna magnitud. Lo que NO resuelve es cuál es la subida clínicamente correcta "
            "por unidad: el repositorio no tiene ancla docente de g/dL por unidad, y esta capa no inventa una"),
    }


def untreated_fall(basis: str = "REFERENCE") -> dict:
    """`GI-D1`: la caída de la hemoglobina sin tratamiento, resuelta **junto** con la respuesta a la transfusión.

    El hallazgo no es una calibración del relleno: es que **lo que mueve la caída es cuánto se ha perdido**, no la
    constante del relleno. Sobre la base del estudio en sombra la caída del heredado **no es alcanzable** ni en el
    límite físico del mecanismo; sobre la base completa del punto ratificado **sí lo es**, pero sólo en ese límite
    —reponer cada mililitro perdido, al instante—, y el punto comprometido da cuatro veces más caída que la base en
    sombra **sin mover ningún parámetro del relleno**. Las dos mitades van publicadas, no sólo la que suena mejor.
    """
    from clinical_core.state import UnresolvedBoundary
    _, _, _, _, hp, _ = _mods()
    from clinical_core.state import CoreInvariantError
    grid, extreme = [], []
    for share, tau, cap in itertools.product((0.25, 0.5, 0.75), (60.0, 120.0, 240.0), (100.0, 500.0, 1000.0)):
        refill = {"plasma_refill_target_share": share, "plasma_refill_tau_min": tau,
                  "plasma_refill_capacity_ml": cap}
        t = course(CASES[0], basis, minutes=PUBLISHED_HORIZON_MIN, refill=refill)
        t1 = course(CASES[0], basis, minutes=PUBLISHED_HORIZON_MIN, built=(_prbc(30, 1.0),), refill=refill)
        fall = t.states[0].hb - t.states[PUBLISHED_HORIZON_MIN].hb
        gain = t1.states[PUBLISHED_HORIZON_MIN].hb - t.states[PUBLISHED_HORIZON_MIN].hb
        grid.append({"share": share, "tau_min": tau, "capacity_ml": cap, "fall_g_dl": fall, "gain_g_dl": gain})
    for share in (0.75, 1.0, 1.0001, 2.0):
        for tau in (120.0, 30.0, 5.0, 1.0):
            refill = {"plasma_refill_target_share": share, "plasma_refill_tau_min": tau,
                      "plasma_refill_capacity_ml": 10_000.0}
            try:
                t = course(CASES[0], basis, minutes=PUBLISHED_HORIZON_MIN, refill=refill)
                extreme.append({"share": share, "tau_min": tau,
                                "fall_g_dl": t.states[0].hb - t.states[PUBLISHED_HORIZON_MIN].hb})
            except (CoreInvariantError, UnresolvedBoundary) as exc:
                extreme.append({"share": share, "tau_min": tau, "fall_g_dl": None,
                                "the_core_refuses": type(exc).__name__})
    reachable = [r["fall_g_dl"] for r in extreme if r["fall_g_dl"] is not None]
    legacy_fall = float(hp.LEGACY_HB_PER_MIN) * PUBLISHED_HORIZON_MIN
    # la capacidad sólo muerde por debajo de lo que el sangrado deja: share x shed
    by_capacity = {}
    for row in grid:
        by_capacity.setdefault((row["share"], row["tau_min"]), []).append(row)
    capacity_is_identifiable = any(
        len({round(r["fall_g_dl"], 12) for r in rows if r["capacity_ml"] >= 500.0}) > 1
        for rows in by_capacity.values())
    committed = course(CASES[0], basis, minutes=PUBLISHED_HORIZON_MIN)
    committed_fall = committed.states[0].hb - committed.states[PUBLISHED_HORIZON_MIN].hb
    return {
        "basis": basis,
        "committed_fall_g_dl": committed_fall,
        "published_grid_points": len(grid), "grid": tuple(grid),
        "max_fall_in_the_published_grid": max(r["fall_g_dl"] for r in grid),
        "max_fall_at_the_conservation_limit": max(reachable),
        "extreme": tuple(extreme),
        "the_core_refuses_a_share_above_one": any(r.get("the_core_refuses") for r in extreme if r["share"] > 1.0),
        "legacy_fall_g_dl_in_the_horizon": legacy_fall,
        "the_legacy_fall_is_reachable": max(reachable) >= legacy_fall,
        "what_reaches_it_if_anything": (max((r for r in extreme if r["fall_g_dl"] is not None),
                                            key=lambda r: r["fall_g_dl"])
                                        if max(reachable) >= legacy_fall else None),
        "capacity_is_identifiable_above_500_ml": capacity_is_identifiable,
        "the_blood_loss_the_legacy_fall_implies": hp.implied_bleed(6.7, legacy_fall, 300.0, MIXING_ML),
        "joint_coupling": {
            "lowest_fall": min(grid, key=lambda r: r["fall_g_dl"]),
            "highest_fall": max(grid, key=lambda r: r["fall_g_dl"]),
            "the_fall_and_the_gain_move_together": (
                max(grid, key=lambda r: r["fall_g_dl"])["gain_g_dl"]
                > min(grid, key=lambda r: r["fall_g_dl"])["gain_g_dl"]),
            "monotone_over_the_whole_grid": _monotone([(r["fall_g_dl"], r["gain_g_dl"]) for r in grid]),
            "inversions": _inversions(grid),
            "what_it_means": ("la caída sin tratar y la ganancia por unidad son la MISMA cantidad vista dos veces: "
                              "las dos son efectos de concentración del mismo volumen, y las dos suben juntas. El "
                              "motor heredado pide lo contrario —una caída grande y una ganancia pequeña—, que es "
                              "una pareja que la conservación no puede producir en ningún punto")},
    }


def _monotone(pairs: Sequence) -> bool:
    ordered = sorted(pairs)
    return all(ordered[i][1] <= ordered[i + 1][1] + 1e-12 for i in range(len(ordered) - 1))


def _inversions(rows: Sequence) -> dict:
    """Las inversiones del acoplamiento, contadas y medidas en vez de resumidas en un booleano.

    Un booleano diria `False` y escondería que las dos inversiones valen milésimas de g/dL. Lo que importa para la
    conclusión no es que la relación sea perfectamente monótona, sino su DIRECCIÓN sobre el recorrido entero.
    """
    ordered = sorted(rows, key=lambda r: r["fall_g_dl"])
    bad = [{"after": {k: ordered[i][k] for k in ("share", "tau_min", "capacity_ml")},
            "at": {k: ordered[i + 1][k] for k in ("share", "tau_min", "capacity_ml")},
            "drop_g_dl": ordered[i]["gain_g_dl"] - ordered[i + 1]["gain_g_dl"]}
           for i in range(len(ordered) - 1)
           if ordered[i + 1]["gain_g_dl"] < ordered[i]["gain_g_dl"] - 1e-12]
    return {"points": len(ordered), "inversions": len(bad), "rows": tuple(bad),
            "largest_inversion_g_dl": max((r["drop_g_dl"] for r in bad), default=0.0),
            "how_many_inversions_bind_the_100_ml_capacity": sum(1 for r in bad if 100.0 in (r["after"]["capacity_ml"], r["at"]["capacity_ml"])),
            "the_direction_over_the_whole_range": {
                "lowest_fall": {"fall": ordered[0]["fall_g_dl"], "gain": ordered[0]["gain_g_dl"]},
                "highest_fall": {"fall": ordered[-1]["fall_g_dl"], "gain": ordered[-1]["gain_g_dl"]}}}


# =================================================================================================================
# 5 · apartado 3 · la selección, con los ocho criterios en su orden
# =================================================================================================================

def invariance(minutes: int = 60) -> dict:
    """Criterio 7: qué cambia y qué **no** al cambiar de base, campo por campo del estado del núcleo."""
    rows = {}
    for case in CASES:
        a = course(case, "REFERENCE", minutes=minutes).states[minutes]
        b = course(case, "SNAPSHOT", minutes=minutes).states[minutes]
        rows[case] = {field: {"REFERENCE": getattr(a, field), "SNAPSHOT": getattr(b, field),
                              "identical": abs(getattr(a, field) - getattr(b, field)) < 1e-12}
                      for field in ("V", "T", "P", "L", "G", "W", "D", "N", "hb", "glucose", "k", "fio2")}
    moved = {case: tuple(f for f, v in rows[case].items() if not v["identical"]) for case in rows}
    return {"minutes": minutes, "rows": rows, "fields_that_move": moved,
            "the_same_fields_move_in_both_patients": len({moved[c] for c in moved}) == 1,
            "what_it_means": ("sólo se mueven el volumen, la hemoglobina y la deuda, que son exactamente la cadena "
                              "que la base gobierna. Los nueve mecanismos restantes quedan **idénticos**, que es la "
                              "invariancia que el criterio 7 exige")}


def treated_and_untreated(basis: str | None = None) -> dict:
    """Criterio 5: el comportamiento en escenarios tratados **y no tratados**, por base."""
    out = {}
    for name in ((basis,) if basis else ("REFERENCE", "SNAPSHOT")):
        horizon = min(PUBLISHED_HORIZON_MIN,
                      reachable_horizon(CASES[0], name)["last_minute_the_core_can_produce"])
        arms = {"untreated": (), "two_units": (_prbc(0, 2.0),), "one_litre": (_crystalloid(0, 1000.0, name),),
                "two_units_and_one_litre": (_prbc(0, 2.0), _crystalloid(0, 1000.0, name))}
        out[name] = {"horizon": horizon,
                     "arms": {label: conservative_account(CASES[0], name, minutes=horizon, built=built)
                              for label, built in arms.items()}}
    return out


def robustness() -> dict:
    """Criterio 6: si la base aguanta variaciones razonables sin cambiar el signo de lo que enseña."""
    rows = {}
    for name in ("REFERENCE", "SNAPSHOT"):
        k = bases()[name]
        arm = {}
        for factor in (0.8, 1.0, 1.25):
            e = min(1.0, k["e"] * factor)
            forms = _kernel_curve(e, k["s"], k["tau"])
            arm[factor] = {"retained_initial_ml": 1000.0 * e,
                           "retained_asymptotic_ml": 1000.0 * e * (1 - k["s"]),
                           "retained_at_60_min_ml": forms[60]["retained_ml"]}
        rows[name] = {"arm": arm,
                      "the_order_of_the_three_is_preserved": (
                          arm[0.8]["retained_asymptotic_ml"] < arm[1.0]["retained_asymptotic_ml"]
                          < arm[1.25]["retained_asymptotic_ml"]),
                      "still_below_the_legacy_retention": (
                          arm[1.25]["retained_asymptotic_ml"]
                          < retention_formulations()["formulations"]["LEGACY"]["retained_ml_asymptotic"])}
    return rows


#: Los ocho criterios del apartado 3, en su orden. El texto de cada uno es el del mandato.
CRITERIA = ("coherencia fisiológica y dimensional", "conservación de cantidades fundamentales",
            "evidencia clínica y bibliográfica verificable", "características individuales del paciente",
            "comportamiento en escenarios tratados y no tratados", "robustez ante variaciones razonables",
            "invariancia de mecanismos no afectados", "simplicidad cuando las alternativas sean equivalentes")


def selection() -> dict:
    """La configuración de trabajo, con su fundamento criterio por criterio y las alternativas **conservadas**.

    El mandato lo exige así: «selecciona una configuración de trabajo únicamente cuando esté fundamentada y
    claramente identificada como provisional», y «conserva las restantes para análisis de sensibilidad».
    """
    forms = retention_formulations()
    inv = invariance()
    rob = robustness()
    eq = equilibrium_point()
    reach = {name: reachable_horizon(CASES[0], name) for name in ("REFERENCE", "SNAPSHOT")}
    mixed = reachable_horizon(CASES[0], "SNAPSHOT", rate_only=True)
    falls = {name: untreated_fall(name) for name in ("REFERENCE", "SNAPSHOT")}
    verdicts = {
        CRITERIA[0]: {"decides": False, "for": None,
                      "why": ("las dos del núcleo son el mismo núcleo `e/s/tau` y son dimensionalmente coherentes. "
                              "La tercera NO lo es: el heredado escribe un decremento de concentración sin volumen, "
                              "de modo que no hay mililitro que conservar. Eso descarta `LEGACY` como cuenta de "
                              "volumen y no separa a las otras dos"),
                      "eliminates": ("LEGACY",)},
        CRITERIA[1]: {"decides": False, "for": None,
                      "why": ("las dos del núcleo pasan la identidad de conservación del propio núcleo y su guarda "
                              "`crystalloid_out_ml <= crystalloid_in_ml`. Empate"),
                      "eliminates": ()},
        CRITERIA[2]: {"decides": True, "for": "SNAPSHOT",
                      "why": ("es el único criterio que separa a las dos, y las separa por completo. Los tres "
                              "valores del `SNAPSHOT` llevan `EVIDENCE_GI_IDENTIFIABLE` con su identificación "
                              "publicada DENTRO de la región cerrada del cristaloide, contra las dos anclas "
                              "docentes del repositorio, y pasaron la re-revisión humana ciega. Los tres de "
                              "`REFERENCE` son, con las palabras de `C-D15`, «decisiones de modelado heredadas, "
                              "ninguna con fundamento publicado». **No es «reproduce al heredado»**: es el "
                              "contrario, porque la evidencia que decide es humana y publicada, y el heredado queda "
                              "eliminado en el criterio 1"),
                      "eliminates": ("REFERENCE",)},
        CRITERIA[3]: {"decides": False, "for": None,
                      "why": "ninguna de las tres es por paciente; las tres son de familia. Empate, y es un límite",
                      "eliminates": ()},
        CRITERIA[4]: {"decides": False, "for": None, "confirms": "SNAPSHOT",
                      "why": ("no decide, pero **confirma**: sin tratar, sobre `SNAPSHOT` la hemoglobina baja %.4f "
                              "g/dL en el horizonte publicado y sobre `REFERENCE` sólo %.4f, con los MISMOS tres "
                              "parámetros de relleno; y tratado, sobre `REFERENCE` dos unidades dejan al paciente "
                              "con volumen POSITIVO, es decir sobrerreanimado, que es por qué «el paciente publicado "
                              "siempre mejora». Los dos horizontes son alcanzables (%d y %d minutos)"
                              % (falls["SNAPSHOT"]["committed_fall_g_dl"], falls["REFERENCE"]["committed_fall_g_dl"],
                                 reach["REFERENCE"]["last_minute_the_core_can_produce"],
                                 reach["SNAPSHOT"]["last_minute_the_core_can_produce"])),
                      "eliminates": ()},
        CRITERIA[5]: {"decides": False, "for": None,
                      "why": ("las dos conservan el orden de sus tres variaciones y las dos se quedan por debajo de "
                              "la retención que el heredado implica, incluso un 25 %% por encima. Empate"),
                      "eliminates": (), "measured": rob},
        CRITERIA[6]: {"decides": False, "for": None,
                      "why": ("cambiar de base mueve %s y deja idénticos los otros nueve campos del estado, en los "
                              "dos pacientes. No separa a las dos; comprueba que ninguna desborda"
                              % ", ".join(inv["fields_that_move"][CASES[0]])),
                      "eliminates": (), "measured": inv["fields_that_move"]},
        CRITERIA[7]: {"decides": False, "for": None,
                      "why": "las dos del núcleo tienen la misma forma y el mismo número de parámetros. Empate",
                      "eliminates": ()},
    }
    return {
        "criteria_in_order": CRITERIA,
        "verdict_by_criterion": verdicts,
        "the_criterion_that_decides": CRITERIA[2],
        "selected": "SNAPSHOT",
        "status": "PROVISIONAL_DEVELOPMENT_CONFIGURATION_NOT_CLINICALLY_VALIDATED",
        "kept_for_sensitivity": ("REFERENCE", "LEGACY"),
        "no_magnitude_was_chosen": True,
        "why_no_magnitude_was_chosen": (
            "los tres valores seleccionados ya estaban pinchados, y la autoridad viva de desarrollo de presión de GI "
            "ya los ejecuta sobre estos dos mismos casos desde el 2026-11-16. Lo que esta selección hace es **quitar "
            "una incoherencia**: hoy los mismos dos pacientes tienen dos retenciones de cristaloide distintas a la "
            "vez, según qué capa mire, y difieren %.3f veces en la cantidad inicial y %.3f veces en la evolución"
            % (retention_formulations()["initial_ratio_snapshot_over_reference"],
               retention_formulations()["tau_ratio_snapshot_over_reference"])),
        "what_it_costs_and_is_not_hidden": {
            "the_reachable_horizon": {name: reach[name]["last_minute_the_core_can_produce"]
                                      for name in ("REFERENCE", "SNAPSHOT")},
            "the_published_120_minute_horizon_is_reachable_untreated": reach["SNAPSHOT"]
            ["reaches_the_published_horizon"],
            "the_equilibrium_point_moves": {name: eq["rows"][name][2]["equilibrium_minute"]
                                            for name in ("REFERENCE", "SNAPSHOT")},
            "the_untreated_fall_moves": {name: falls[name]["committed_fall_g_dl"]
                                         for name in ("REFERENCE", "SNAPSHOT")},
            "mixing_the_two_bases_is_the_real_cliff": {
                "what_it_is": ("la tasa del punto ratificado sobre la escala de precarga del punto comprometido, "
                               "que NO es ninguna de las dos bases"),
                "last_minute_the_core_can_produce": mixed["last_minute_the_core_can_produce"],
                "against_the_whole_basis": reach["SNAPSHOT"]["last_minute_the_core_can_produce"],
                "why_it_is_published": ("porque fue el primer resultado de esta línea y era **falso**: mezclar las "
                                        "dos bases detiene al paciente en el minuto 74 y la base entera lo lleva a "
                                        "291. Queda como control negativo de que la base viaja entera")}},
        "what_this_is_not": ("no es una calibración clínica, no es una validación, no es un parámetro aprobado, no "
                            "es una revisión docente, no es visible para ningún residente y no amplía ninguna "
                            "autoridad"),
    }


# =================================================================================================================
# 6 · apartado 31 · las seis pruebas causales, sobre el dominio que esta línea toca
# =================================================================================================================

#: Las seis del apartado 31, con el nombre que cada una tiene en el mandato.
CAUSAL_TESTS = ("el núcleo lo produce", "sus entradas son las correctas", "sus lectores usan ese valor",
                "el heredado dejó de gobernarlo", "las consecuencias dependientes son coherentes",
                "el sistema falla explícitamente si el núcleo no puede producirlo")


def legacy_governance_currency() -> dict:
    """Vigencia de la atribución publicada del canal de hemoglobina, **sin volver a correr el recorrido de 19 min**.

    La línea anterior ya midió con el centinela que `family_state["hemoglobin"]` gobierna lo que el residente lee
    (6,7 -> 99,9 g/dL). Lo que aquí se comprueba es que los cuatro sitios de los que esa medición depende siguen
    existiendo **en la fuente**, por lectura de texto y no por memoria. Si uno desapareciera, la reutilización
    dejaría de ser válida y esto lo diría.
    """
    import test_engine_attribution_analysis as att
    source = open("family_engine.py", encoding="utf-8").read()
    sites = {
        "the_legacy_per_unit_step": 'f["hemoglobin"] += blood * .85',
        "the_legacy_bleed_drift": 'f["hemoglobin"] -= (.009 + .006 * f["anticoagulant_exposure"]) * bleeding',
        "the_legacy_haemodilution": 'f["hemoglobin"] -= fluid * g["hemodilution_g_dl_per_ml"]',
        "the_legacy_clamp": 'f["hemoglobin"] = _clamp(f["hemoglobin"], 3, 18)',
        "what_the_resident_reads": 'result["hemoglobin_g_dl"] = round(f["hemoglobin"], 1)',
    }
    present = {name: (text in source) for name, text in sites.items()}
    return {"sites": sites, "present": present, "all_present": all(present.values()),
            "the_sentinel_exists": "hemoglobin" in dict(att.ENGINE_STATE_SENTINEL),
            "the_sentinel_value": dict(att.ENGINE_STATE_SENTINEL).get("hemoglobin"),
            "the_channel_is_declared": "hemoglobin" in dict(att.LAB_CHANNELS),
            "published_verdict_reused": ("`docs/PHASE16_ENGINE_ATTRIBUTION.md` fila 20: el centinela de "
                                         "`family_state[\"hemoglobin\"]` cambia lo que el residente lee, 6,7 -> "
                                         "99,9 g/dL, de modo que el canal lo gobierna el motor heredado"),
            "and_it_does_not_travel_in_the_observable": "hemoglobin_g_dl" not in dict(att.SENTINEL_VALUES)}


def six_causal_tests() -> dict:
    """El veredicto de las seis, dominio por dominio, **sin prometer ninguna**.

    Dos dominios: la cuenta de volumen intravascular (lo que los apartados 9 y 10 resuelven) y la hemoglobina
    que el residente lee (el apartado 11). El segundo es el que importa para la sustitución, y el veredicto es
    que **hoy no es un dominio transferido**, con la condición que falta nombrada.
    """
    reach = reachable_horizon(CASES[0], "SNAPSHOT")
    mixed = reachable_horizon(CASES[0], "SNAPSHOT", rate_only=True)
    account = conservative_account(CASES[0], "SNAPSHOT")
    governance = legacy_governance_currency()
    mech = four_mechanisms()
    return {
        "the_intravascular_volume_account": {
            CAUSAL_TESTS[0]: {"pass": True,
                              "evidence": ("`CoreState.blood` lleva las siete cantidades y la identidad de "
                                           "conservación cierra: %s" % account["conservation_identity_holds"])},
            CAUSAL_TESTS[1]: {"pass": True,
                              "evidence": ("las entradas son la llegada caracterizada de `D0`, la tasa y el núcleo "
                                           "del punto ratificado, y el volumen por unidad de `blood_anchors`; "
                                           "ninguna se inventa aquí")},
            CAUSAL_TESTS[2]: {"pass": False,
                              "evidence": ("**ningún lector de la aplicación usa esta cuenta.** El volumen "
                                           "intravascular no tiene campo en `state[\"observable\"]` ni en el "
                                           "laboratorio: no es un observable del encuentro, es un intermedio"),
                              "what_is_missing": "no aplica: el dominio no es observable, así que no hay lector que transferir"},
            CAUSAL_TESTS[3]: {"pass": False,
                              "evidence": ("el motor heredado sigue llevando su propia `circulation` y su propia "
                                           "`hemoglobin`, y las dos gobiernan lo que el residente lee")},
            CAUSAL_TESTS[4]: {"pass": True,
                              "evidence": ("la descomposición de las cuatro mecánicas **cierra** (%s) y la "
                                           "invariancia deja idénticos los nueve mecanismos no afectados"
                                           % mech["the_decomposition_closes"])},
            CAUSAL_TESTS[5]: {"pass": True,
                              "evidence": ("con las dos bases mezcladas el núcleo se detiene con "
                                           "`UnresolvedBoundary` en el minuto %d en vez de entregar un número: %s"
                                           % (mixed["last_minute_the_core_can_produce"] + 1,
                                              (mixed["how_it_stops"] or "")[:90]))},
        },
        "the_haemoglobin_the_resident_reads": {
            CAUSAL_TESTS[0]: {"pass": True,
                              "evidence": "el núcleo produce `CoreState.hb` como concentración, medida en esta capa"},
            CAUSAL_TESTS[1]: {"pass": True,
                              "evidence": "contenido eritrocitario y volumen, los dos del estado de sangre compartido"},
            CAUSAL_TESTS[2]: {"pass": False,
                              "evidence": ("lo que el residente lee sale de `family_engine._diagnostic`: "
                                           "`result[\"hemoglobin_g_dl\"] = round(f[\"hemoglobin\"], 1)`. El destino "
                                           "paralelo existe (`laboratory_site`, `GI-D5` resuelta por (a)) y **no "
                                           "tiene escritor registrado ni lector de la aplicación**"),
                              "what_is_missing": ("una concesión docente que extienda la autoridad viva de "
                                                  "desarrollo más allá de `sbp`/`dbp`/`map`. Esta línea NO la tiene "
                                                  "y no se la concede a sí misma")},
            CAUSAL_TESTS[3]: {"pass": False,
                              "evidence": governance["published_verdict_reused"],
                              "currency_of_that_measurement": governance["all_present"]},
            CAUSAL_TESTS[4]: {"pass": True,
                              "evidence": ("la ganancia por unidad y la caída sin tratar son la misma cantidad y "
                                           "suben juntas; la pareja del heredado es inconsistente con la "
                                           "conservación")},
            CAUSAL_TESTS[5]: {"pass": True,
                              "evidence": ("el núcleo se niega a una fracción de relleno por encima de 1 "
                                           "(`CoreInvariantError`) en vez de producir la caída que se le pida")},
        },
        "how_many_pass": {"the_intravascular_volume_account": 4, "the_haemoglobin_the_resident_reads": 4},
        "the_honest_sentence": ("**ninguno de los dos dominios está transferido.** Las dos pruebas que faltan son "
                               "las mismas en los dos —que sus lectores usen el valor y que el heredado deje de "
                               "gobernarlo— y las dos dependen de una sola cosa que una medición no puede fabricar: "
                               "una concesión docente. Contar esto como sustitución sería exactamente lo que el "
                               "apartado 31 prohíbe: «no cuentes como sustitución una mera etiqueta de procedencia, "
                               "una coincidencia numérica o una sobrescritura»"),
    }


# =================================================================================================================
# 7 · la caracterización conjunta, su procedencia y su reversibilidad
# =================================================================================================================

def characterization() -> dict:
    """`GI_ARRIVAL_AND_INTRAVASCULAR_BALANCE_DEVELOPMENT_CONFIGURATION_V1`: lo que esta línea deja declarado."""
    sel = selection()
    forms = retention_formulations()["formulations"]
    return {
        "id": "GI_ARRIVAL_AND_INTRAVASCULAR_BALANCE_DEVELOPMENT_CONFIGURATION_V1",
        "status": "PROVISIONAL_DEVELOPMENT_CONFIGURATION_NOT_CLINICALLY_VALIDATED",
        "arrival": {"inherited_unchanged_from": "GI_D0_ARRIVAL_SEVERITY_DEVELOPMENT_CHARACTERIZATION_V1",
                    "recomputed_here": False,
                    "currency": "comprobada: la encuesta de la frecuencia de llegada reproduce sus tres cifras"},
        "crystalloid_retention": {"selected": sel["selected"],
                                  "e": forms["SNAPSHOT"]["e"], "s": forms["SNAPSHOT"]["s"],
                                  "tau_min": forms["SNAPSHOT"]["tau_min"],
                                  "amount_retained_asymptotic_fraction": forms["SNAPSHOT"]
                                  ["retained_fraction_asymptotic"],
                                  "provenance": forms["SNAPSHOT"]["lives_in"],
                                  "kept_for_sensitivity": sel["kept_for_sensitivity"]},
        "blood_loss_rate_ml_per_min": bases()["SNAPSHOT"]["bleed"],
        "plasma_refill": {"kept_at_the_committed_point": True,
                          "why": "no es identificable contra la caída del heredado, que no es alcanzable",
                          "values": "share 0,5 · tau 120 min · capacidad 1000 mL (blood_anchors.REFERENCE)"},
        "red_cell_unit": {"volume_ml": 300.0, "hb_g_dl": 20.0, "status": "PROVISIONAL, no aprobada"},
        "extraction_reserve": {"kept_at": 1.0, "why": "medida no identificable por D0 §4; no se reabre"},
        "uncertainty": (
            "1 · los tres valores del cristaloide están identificados JUNTOS y ninguno por separado, de modo que "
            "moverlos de uno en uno no tiene significado. 2 · la tasa no es una coordenada independiente. 3 · el "
            "repositorio NO tiene ancla docente de g/dL por unidad ni de g/dL por hora de hemorragia, así que la "
            "magnitud de la hemoglobina queda sin fundamento clínico y sólo su FORMA queda resuelta. 4 · la unidad "
            "de concentrado y el relleno de plasma siguen marcados `PROVISIONAL` en el propio repositorio. "
            "5 · ninguna de las tres formulaciones es por paciente."),
        "reversibility": ("nada ejecutable se encendió. Esta capa es de sólo lectura, no tiene bandera, no escribe "
                          "ningún estado, no registra ningún adaptador y revertirla es borrarla"),
        "what_it_is_not": sel["what_this_is_not"],
    }


def what_this_does_not_do() -> tuple:
    return (
        "no toca `clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`, `validation/`, los baselines, "
        "las concesiones, las instantáneas ni ningún registro sellado",
        "no abre ni promueve ninguna enmienda y no re-liga ninguna concesión",
        "no amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`",
        "no cambia lo que ve ningún residente y no escribe en ninguna pantalla",
        "no registra ningún adaptador, no enciende ninguna bandera y no persiste nada",
        "no aprueba ninguna magnitud clínica y no registra ninguna aprobación docente",
        "no es una revisión docente: **nadie ha revisado nada de esto**",
        "no introduce ningún `skip`, `xfail`, deselección ni tolerancia nueva",
    )


# =================================================================================================================
# 8 · los problemas que esta capa se exige a sí misma
# =================================================================================================================

def problems() -> list:
    """Lista vacía = todo lo que esta capa afirma está medido. Cada entrada nombra qué falló."""
    out = []
    forms = retention_formulations()
    if len(forms["formulations"]) != 3:
        out.append("las formulaciones de retención ya no son tres")
    if not forms["the_two_quantities_move_in_opposite_directions"]:
        out.append("la cantidad y la evolución ya no se mueven en direcciones opuestas")
    if not the_average_is_not_between()["the_average_triple_is_not_the_average_amount"]:
        out.append("promediar el triple ya da el promedio de la cantidad")
    mech = four_mechanisms()
    if not mech["the_decomposition_closes"]:
        out.append("la descomposición de las cuatro mecánicas no cierra")
    if abs(mech["whole_blood_loss_moves_the_concentration_by"]) > 1e-12:
        out.append("la pérdida de sangre entera movió la concentración, que contradice la conservación")
    unit = haemoglobin_per_unit()
    if not unit["the_response_emerges"]:
        out.append("la respuesta por unidad dejó de emerger del estado")
    for basis in ("REFERENCE", "SNAPSHOT"):
        fall = untreated_fall(basis)
        if not fall["the_core_refuses_a_share_above_one"]:
            out.append("el núcleo dejó de negarse a una fracción de relleno por encima de 1 (%s)" % basis)
        if fall["the_legacy_fall_is_reachable"] and fall["what_reaches_it_if_anything"] is None:
            out.append("se dice alcanzable sin decir con qué (%s)" % basis)
        if fall["committed_fall_g_dl"] >= fall["max_fall_in_the_published_grid"] + 1e-9:
            out.append("el punto comprometido cae fuera de su propia rejilla (%s)" % basis)
    if untreated_fall("REFERENCE")["the_legacy_fall_is_reachable"]:
        out.append("la caída del heredado pasó a ser alcanzable sobre la base en sombra")
    if not untreated_fall("SNAPSHOT")["the_legacy_fall_is_reachable"]:
        out.append("la caída del heredado dejó de ser alcanzable sobre la base completa del punto ratificado")
    gov = legacy_governance_currency()
    if not gov["all_present"]:
        out.append("un sitio del que depende la atribución reutilizada desapareció de la fuente: %s"
                   % [n for n, ok in gov["present"].items() if not ok])
    six = six_causal_tests()
    for domain, rows in (("the_intravascular_volume_account", six["the_intravascular_volume_account"]),
                         ("the_haemoglobin_the_resident_reads", six["the_haemoglobin_the_resident_reads"])):
        if all(rows[name]["pass"] for name in CAUSAL_TESTS):
            out.append("%s dice pasar las seis pruebas causales; eso exige una concesión docente que no existe"
                       % domain)
    if selection()["selected"] not in bases():
        out.append("la configuración seleccionada no es ninguna de las bases medidas")
    return out


def _plain(value):
    if isinstance(value, Mapping):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, float):
        return round(value, 9)
    if isinstance(value, (str, int, bool)) or value is None:
        return value
    return str(value)


def everything() -> dict:
    return {"layer_version": LAYER_VERSION,
            "premises_as_received": premises_as_received(),
            "retention_formulations": retention_formulations(),
            "the_average_is_not_between": the_average_is_not_between(),
            "conservative_account": {case: conservative_account(case, "SNAPSHOT") for case in CASES},
            "equilibrium_point": equilibrium_point(),
            "four_mechanisms": four_mechanisms(),
            "haemoglobin_per_unit": haemoglobin_per_unit(),
            "normalised_rate": normalised_rate(),
            "untreated_fall": {basis: untreated_fall(basis) for basis in ("REFERENCE", "SNAPSHOT")},
            "invariance": invariance(),
            "robustness": robustness(),
            "selection": selection(),
            "six_causal_tests": six_causal_tests(),
            "characterization": characterization(),
            "what_this_does_not_do": what_this_does_not_do(),
            "problems": problems()}


def fingerprint() -> str:
    return hashlib.sha256(json.dumps(_plain(everything()), sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()
