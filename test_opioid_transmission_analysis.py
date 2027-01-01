"""`TD-983`: por qué la naloxona devuelve la ventilación y no la saturación, medido hasta el fondo.

La deuda declaraba el hecho y lo dejaba como decisión docente: «la naloxona **sí** revierte la depresión
respiratoria y la saturación se queda clavada en 80,0». Esta capa **sólo lee** —ningún perfil comprometido se
toca, `clinical_core/` no se edita y nada ejecutable cambia— y contesta tres preguntas con números:

1. **dónde está el interruptor.** No es la fracción de la Enmienda 1. `ventilated_oxygenation` lee
   `respiratory_quotient` (P2T-5) para existir y
   `hypoventilation_oxygenation_transmission_fraction` (`PHASE2_AMENDMENT_1`) sólo para **escalarse**; el
   invariante del núcleo rechaza la fracción sin el cociente («scales the hypoventilation -> oxygenation link,
   so it is declared only with it»). Los **dos** están en `None` en los once perfiles comprometidos, así que
   declarar la fracción cuesta **dos** campos, no uno. `docs/PHASE3_MECHANISM_MATRIX.md` §3 ya lo midió y lo
   dijo con esas palabras; aquí se reproduce en vez de citarse;
2. **qué recupera la naloxona cuando el enlace está declarado**, por caso, por fracción y a 60 **y** 120
   minutos;
3. **si alguna fracción sirve.** Hay dos objetivos docentes sobre el **mismo** coeficiente y tiran en
   sentidos opuestos: el de FD-P3-129 acota la caída sin tratar y el que `TD-983` pide implícitamente exige
   que la reversión restituya la saturación. `targets()` deriva los dos por bisección de la simulación y mide
   si sus intervalos se cortan.

Lo que esta capa **no** hace: no declara ninguna fracción en ningún perfil, no toca `clinical_core/`, el
lector, `validation/`, los baselines, las concesiones, las instantáneas ni ningún registro sellado, no amplía
ninguna autoridad, no cambia lo que ve un residente y no sustituye revisión docente de nada.
"""
from __future__ import annotations

import dataclasses
import functools

#: El campo de la Enmienda 1 y la compuerta de P2T-5 que lo hace existir. Son **dos**.
FIELD = "hypoventilation_oxygenation_transmission_fraction"
GATE = "respiratory_quotient"

#: El cociente respiratorio con el que FD-P3-129 declaró la región. Es el `SYNTHETIC_PHYSIOLOGIC_REFERENCE` que
#: el propio registro de parámetros nombra: se **lee** de la capa de la Fase 3 que ya lo declara, no se retipea.
#: Sólo se identifica el cociente fracción / R, así que R no es un grado de libertad aparte de la fracción.
def declared_r() -> float:
    import runtime_shadow_families as fam
    return fam.TRANSMISSION_DECLARED_R


#: Los valores que la Enmienda 1 define por sí misma, en sus propias palabras: `None` es UNSCALED (la
#: transmisión completa certificada), 0 no expresa nada en ningún estado y 1 es esa transmisión completa.
AMENDMENT_VALUES = (None, 0.0, 1.0)
#: El punto de partida: el perfil comprometido, donde la compuerta está UNSET y la fracción es inalcanzable.
COMMITTED_PROFILE = "COMMITTED"
#: Minuto de la orden y horizontes. Parámetros de **observación**: no entran en ningún perfil ni en ningún caso.
#: El minuto 10 y el horizonte de 60 son los de `TD-983`, que es lo que hay que reproducir antes de cambiar nada.
ORDER_MINUTE = 10
HORIZONS = (60, 120)
#: Los minutos que se publican de cada curso. El 40 es el que la tabla de `TD-983` fija.
REPORTED_MINUTES = (10, 40, 60, 120)
#: Ruido de coma flotante. Un cambio menor que esto no es un cambio.
EPS = 1e-9


def _mods():
    import runtime_shadow_families as fam
    import runtime_shadow as rs
    from clinical_core import derived as dv, integration as ig
    return fam, rs, dv, ig


def _adapter():
    fam, _, _, _ = _mods()
    return fam.REGISTERED_ADAPTERS["opioid"], fam.COMMITTED


def _profile(share):
    """El perfil comprometido, o ese mismo perfil con el enlace declarado y **una** fracción.

    Nunca se muta el comprometido: `dataclasses.replace` devuelve otro objeto, igual que hace el adaptador de
    testigo que la propia capa de la Fase 3 ya usa (`OpioidAdapter.profile`).
    """
    adapter, point = _adapter()
    committed = adapter.profile(point)
    if share == COMMITTED_PROFILE:
        return committed
    return dataclasses.replace(committed, **{GATE: declared_r(), FIELD: share})


def _orders(kind: str):
    _, rs, _, _ = _mods()
    if kind == "none":
        return ()
    if kind == "naloxone":
        return (rs.MirroredAction("td983-naloxone", ORDER_MINUTE, "naloxone", {"dose_mg": 0.4}, {}, None),)
    if kind == "oxygen":
        return (rs.MirroredAction("td983-oxygen", ORDER_MINUTE, "oxygen", {"fio2": 1.0}, {}, 1.0),)
    raise ValueError(f"orden no declarada: {kind!r}")


ORDER_KINDS = ("none", "naloxone", "oxygen")


@functools.lru_cache(maxsize=None)
def course(case: str, share, kind: str, horizon: int) -> tuple:
    """Un curso del núcleo: las filas de cada minuto, con la fracción que se le pase. Sólo lectura."""
    _, _, dv, ig = _mods()
    adapter, point = _adapter()
    profile = _profile(share)
    anchors = adapter.anchors(case, point)
    built, gaps = adapter.interventions(_orders(kind)) if kind != "none" else ((), [])
    assert not gaps, f"{case}/{kind}: el adaptador declaró un hueco donde no debía haberlo: {gaps}"
    trajectory = ig.run(anchors, tuple(adapter.writers(case, point)) + tuple(built), horizon, profile)
    rows = []
    for state in trajectory.states:
        derived = dv.derive(state, anchors, profile)
        respiration = dv.respiration(state, anchors, profile)
        rows.append({
            "minute": state.minute,
            "rr": respiration.respiratory_rate,
            "paco2": respiration.paco2,
            "spo2": derived.spo2,
            "pao2": dv.pao2_from_oxygen_saturation(derived.spo2),
            "acute_deficit": dv.acute_deficit_signal(state, anchors, profile),
            "compensated": _compensated(anchors, profile, state, derived),
            "consciousness_level": derived.consciousness_level,
            "central_availability": state.aux.central_availability,
        })
    return tuple(rows)


def _compensated(anchors, profile, state, derived) -> float:
    """La **compensada** de `TD-983`: la parte de la frecuencia que el impulso simpático añade.

    Se reutiliza la descomposición que la propia línea de las tres frecuencias ya publicó, sin rehacerla: es el
    número que la deuda cita y no una medida nueva.
    """
    import test_heart_rate_three_rates_analysis as hr3
    return hr3.three_rates(anchors, profile, state, derived)[hr3.COMPENSATED]


def _cases() -> tuple:
    adapter, _ = _adapter()
    return tuple(adapter.cases)


# == 1 · dónde está el interruptor ==============================================================================

def field_census() -> dict:
    """El campo, su valor por omisión, su estado en el registro de parámetros y lo que **cada** perfil
    comprometido declara. Derivado del árbol, no de una afirmación."""
    fam, _, dv, _ = _mods()
    fields = {f.name: f for f in dataclasses.fields(dv.CoreProfile)}
    committed = {}
    for family, adapter in sorted(fam.REGISTERED_ADAPTERS.items()):
        profile = adapter.profile(fam.COMMITTED)
        committed[family] = {FIELD: getattr(profile, FIELD), GATE: getattr(profile, GATE),
                             "respiratory_mechanics": bool(profile.respiratory_mechanics),
                             "hypoxaemic_drive_mapping": profile.hypoxaemic_drive_mapping is not None}
    declares_the_fraction = sorted(f for f, v in committed.items() if v[FIELD] is not None)
    declares_the_gate = sorted(f for f, v in committed.items() if v[GATE] is not None)
    return {
        "field_present": FIELD in fields,
        "default": fields[FIELD].default if FIELD in fields else "NO_EXISTE",
        "registry_status": dv.PARAMETERS[FIELD][0],
        "gate_registry_status": dv.PARAMETERS[GATE][0],
        "committed_profiles": committed,
        "committed_profiles_that_declare_the_fraction": declares_the_fraction,
        "committed_profiles_that_declare_the_gate": declares_the_gate,
        "no_committed_profile_declares_it": not declares_the_fraction,
        # La precondición estructural del enlace: sin la candidata de mecánica respiratoria el núcleo lo rechaza.
        "committed_profiles_with_the_mechanics_candidate": sorted(
            f for f, v in committed.items() if v["respiratory_mechanics"]),
        "the_switch_is_not_the_fraction": (
            "`ventilated_oxygenation` necesita `%s` para existir y lee `%s` sólo para escalarse; el invariante "
            "del núcleo rechaza la fracción sin el cociente. Declararla cuesta **dos** campos" % (GATE, FIELD)),
    }


def gate_refusal() -> dict:
    """Lo que el núcleo contesta si se declara la fracción **sin** la compuerta. Se provoca, no se supone."""
    _, _, dv, _ = _mods()
    adapter, point = _adapter()
    committed = adapter.profile(point)
    try:
        dataclasses.replace(committed, **{FIELD: 1.0})
    except Exception as exc:                                                # noqa: BLE001
        return {"refused": True, "error": type(exc).__name__, "message": str(exc)}
    return {"refused": False, "error": None, "message": None}


def identity() -> dict:
    """Las dos identidades bit a bit que la Enmienda 1 afirma de sí misma, comprobadas sobre pacientes.

    - `None` (UNSCALED) y `1` dan el **mismo** curso, con el enlace declarado: es la transmisión completa;
    - fracción `0` con el enlace declarado da el **mismo** curso que el perfil comprometido, donde el enlace no
      está declarado: por eso el comportamiento comprometido de hoy es, en conducta, «fracción 0» y **no**
      «fracción 1». Las dos frases de la cabecera de la enmienda son ciertas y hablan de bases distintas;
      confundirlas es lo que hace creer que la fracción está «apagada» cuando lo que está apagado es el enlace.
    """
    out = {}
    for case in _cases():
        per_kind = {}
        for kind in ORDER_KINDS:
            unscaled = course(case, None, kind, max(HORIZONS))
            full = course(case, 1.0, kind, max(HORIZONS))
            zero = course(case, 0.0, kind, max(HORIZONS))
            committed = course(case, COMMITTED_PROFILE, kind, max(HORIZONS))
            per_kind[kind] = {"none_is_one_bit_for_bit": unscaled == full,
                              "zero_is_the_committed_profile_bit_for_bit": zero == committed,
                              "committed_is_not_full_transmission": committed != full}
        out[case] = per_kind
    return out


# == 2 · la tabla de la deuda, reproducida antes de tocar nada ==================================================

def td983_table() -> dict:
    """Las dos filas de `TD-983` sobre los **dos** casos de opioide, con el perfil comprometido.

    La deuda se midió sobre `opioid_35m` y afirmó que los dos se comportan igual. Aquí se mide el segundo.
    """
    out = {}
    for case in _cases():
        rows = {}
        for kind in ("naloxone", "oxygen"):
            series = course(case, COMMITTED_PROFILE, kind, 60)
            at10, at40 = series[10], series[40]
            rows[kind] = {"rr_at_the_order": at10["rr"], "rr_at_40": at40["rr"],
                          "spo2_at_the_order": at10["spo2"], "spo2_at_40": at40["spo2"],
                          "compensated_at_the_order": at10["compensated"],
                          "compensated_at_40": at40["compensated"],
                          "the_saturation_moved": abs(at40["spo2"] - at10["spo2"]) > EPS,
                          "the_compensated_moved": abs(at40["compensated"] - at10["compensated"]) > EPS}
        out[case] = rows
        out[case]["the_two_orders_differ"] = (
            rows["naloxone"]["the_saturation_moved"] != rows["oxygen"]["the_saturation_moved"])
    out["both_cases_behave_alike"] = all(
        out[case]["naloxone"]["the_saturation_moved"] is False
        and out[case]["oxygen"]["the_saturation_moved"] is True for case in _cases())
    return out


# == 3 · qué recupera la naloxona cuando el enlace está declarado ===============================================

#: Las fracciones que se miden: las tres que la Enmienda 1 define de sí misma, el perfil comprometido como
#: punto de partida y los tres testigos que FD-P3-129 aprobó **sólo para prueba** (ninguno elegido, el central
#: no preferido). Se **leen** de donde la Fase 3 los declara; no se retipean aquí.
def measured_shares() -> tuple:
    fam, _, _, _ = _mods()
    witnesses = tuple(fam.TRANSMISSION_WITNESSES[name] for name in ("LOW", "CENTER_REFERENCE", "HIGH"))
    return (COMMITTED_PROFILE, None, 0.0) + witnesses + (1.0,)


def grid() -> dict:
    """Cada fracción x cada orden x cada caso x los minutos publicados, a 120 minutos de horizonte."""
    out = {}
    for case in _cases():
        per_share = {}
        for share in measured_shares():
            per_kind = {}
            for kind in ORDER_KINDS:
                series = course(case, share, kind, max(HORIZONS))
                per_kind[kind] = {f"minute_{m}": dict(series[m]) for m in REPORTED_MINUTES}
            per_share[str(share)] = per_kind
        out[case] = per_share
    return out


def naloxone_recovery() -> dict:
    """La pregunta de la deuda, contestada por fracción: ¿cuánta saturación devuelve la naloxona?

    Se mide como la diferencia entre el minuto de la orden y el minuto 40 de la **misma** trayectoria, que es
    como la tabla de `TD-983` está escrita, y se acompaña del horizonte largo para que no se lea un transitorio.
    """
    out = {}
    for case in _cases():
        per_share = {}
        for share in measured_shares():
            series = course(case, share, "naloxone", max(HORIZONS))
            at10, at40, at60, at120 = series[10], series[40], series[60], series[120]
            per_share[str(share)] = {
                "spo2_at_the_order": at10["spo2"], "spo2_at_40": at40["spo2"],
                "spo2_at_60": at60["spo2"], "spo2_at_120": at120["spo2"],
                "spo2_gained_by_40": at40["spo2"] - at10["spo2"],
                "rr_at_the_order": at10["rr"], "rr_at_40": at40["rr"],
                "paco2_at_the_order": at10["paco2"], "paco2_at_40": at40["paco2"],
                "compensated_at_the_order": at10["compensated"], "compensated_at_40": at40["compensated"],
                "compensated_at_120": at120["compensated"],
                "the_saturation_recovers": at40["spo2"] > at10["spo2"] + EPS,
                # La compensada decae de forma asintótica, así que no se declara «resuelta» contra ningún
                # umbral: se publica **la fracción que queda** respecto del minuto de la orden, que es una
                # medida y no un criterio. Con la transmisión completa queda del orden de 1e-10 de la inicial;
                # con los testigos de la región queda entre el 79 y el 94 %.
                "compensated_fraction_remaining_at_120": (at120["compensated"] / at10["compensated"]
                                                          if at10["compensated"] else None),
            }
        out[case] = per_share
    return out


# == 4 · los dos objetivos sobre el mismo coeficiente ===========================================================

#: El objetivo docente que FD-P3-129 fijó y del que la región [0; 0,060621] es la **preimagen**: en `opioid_35m`,
#: sin tratar, SpO2(60) dentro de esta banda. Se cita del documento de la generalización del manejo, que lo
#: declara así, y se vuelve a derivar aquí por bisección en vez de copiarse.
UNTREATED_TARGET = {"case": "opioid_35m", "minute": 60, "band": (78.0, 88.0),
                    "source": "FD-P3-129 (2026-11-10); docs/PHASE3_MANAGEMENT_GENERALIZATION.md §2"}
#: Lo que `TD-983` pide implícitamente: que la reversión restituya la saturación. La deuda **no** fija un
#: número, así que se miden varios umbrales y se publica la fracción que cada uno exige. Ninguno es un objetivo
#: aprobado: son lecturas de la misma ecuación, y nombrarlos es lo que deja ver si los intervalos se cortan.
RECOVERY_THRESHOLDS = (85.0, 90.0, 92.0, 94.0)
RECOVERY_MINUTE = 40


def _spo2(case: str, share: float, minute: int, kind: str) -> float:
    return course(case, share, kind, max(HORIZONS))[minute]["spo2"]


def _bisect(case: str, minute: int, target: float, kind: str, *, rising: bool) -> float:
    """La fracción en la que la saturación de ese minuto cruza el objetivo. La saturación es monótona en la
    fracción en los dos regímenes (más transmisión baja la de la depresión y sube la de la reversión), así que
    la bisección está bien puesta; `monotone_in_the_fraction()` lo mide en vez de suponerlo."""
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2.0
        if (_spo2(case, mid, minute, kind) >= target) == rising:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2.0


def monotone_in_the_fraction() -> dict:
    """Que la saturación sea monótona en la fracción, medido sobre una rejilla, no afirmado."""
    probes = tuple(i / 20.0 for i in range(21))
    out = {}
    for case in _cases():
        per_kind = {}
        for kind, expected in (("none", "NEVER_RISES"), ("naloxone", "NEVER_FALLS")):
            values = [_spo2(case, f, RECOVERY_MINUTE if kind == "naloxone" else 60, kind) for f in probes]
            diffs = [b - a for a, b in zip(values, values[1:])]
            per_kind[kind] = {"expected": expected, "probes": len(probes),
                              "never_rises": all(d <= EPS for d in diffs),
                              "never_falls": all(d >= -EPS for d in diffs),
                              "first": values[0], "last": values[-1]}
        out[case] = per_kind
    return out


def targets() -> dict:
    """Los dos objetivos derivados sobre el **mismo** coeficiente, y si sus intervalos se cortan.

    La fracción escala el enlace en los dos sentidos a la vez: la misma que modera la caída sin tratar modera la
    recuperación de la reversión. No son dos parámetros, es **uno**, y por eso los dos objetivos compiten.
    """
    out = {}
    for case in _cases():
        ceiling = _bisect(case, UNTREATED_TARGET["minute"], UNTREATED_TARGET["band"][0], "none", rising=False)
        floors = {}
        for threshold in RECOVERY_THRESHOLDS:
            floor = _bisect(case, RECOVERY_MINUTE, threshold, "naloxone", rising=True)
            floors[threshold] = {
                "fraction_required": floor,
                "untreated_spo2_at_60_there": _spo2(case, floor, UNTREATED_TARGET["minute"], "none"),
                "inside_the_untreated_target": floor <= ceiling + EPS,
                "times_the_ceiling": floor / ceiling if ceiling > 0 else None,
            }
        out[case] = {
            "untreated_ceiling": ceiling,
            "untreated_spo2_at_60_at_the_ceiling": _spo2(case, ceiling, UNTREATED_TARGET["minute"], "none"),
            "naloxone_spo2_at_40_at_the_ceiling": _spo2(case, ceiling, RECOVERY_MINUTE, "naloxone"),
            "naloxone_spo2_at_the_order_at_the_ceiling": _spo2(case, ceiling, ORDER_MINUTE, "naloxone"),
            "recovery_floors": floors,
        }
    binding = min(out, key=lambda case: out[case]["untreated_ceiling"])
    common = out[binding]["untreated_ceiling"]
    out["the_common_region"] = {
        "binding_case": binding, "ceiling": common,
        "reproduces_the_faculty_region": _reproduces(common),
        "faculty_region": _faculty_region(),
    }
    out["the_two_targets_are_disjoint"] = {
        threshold: all(not out[case]["recovery_floors"][threshold]["inside_the_untreated_target"]
                       for case in _cases())
        for threshold in RECOVERY_THRESHOLDS}
    out["the_reading"] = (
        "un solo coeficiente lleva dos restricciones de signo contrario. La fracción que respeta la banda de "
        "FD-P3-129 para el curso sin tratar deja la reversión **no restitutiva**, y la que la restituye saca al "
        "paciente sin tratar de esa banda. No es un valor que falte: es que el enlace certificado es RELATIVO y "
        "SIMÉTRICO, así que la caída y la recuperación comparten magnitud")
    return out


def _faculty_region() -> dict:
    fam, _, _, _ = _mods()
    return {"mathematical_region": fam.TRANSMISSION_MATHEMATICAL_REGION,
            "active_region": dict(fam.TRANSMISSION_ACTIVE_REGION),
            "witnesses": dict(fam.TRANSMISSION_WITNESSES),
            "classification": fam.TRANSMISSION_CLASSIFICATION,
            "condition": fam.transmission_condition()}


def _reproduces(ceiling: float) -> bool:
    fam, _, _, _ = _mods()
    return abs(ceiling - fam.TRANSMISSION_MATHEMATICAL_REGION[1]) < 1e-6


# == 5 · el radio ===============================================================================================

def radius() -> dict:
    """Caso por caso del banco: a quién movería declarar el enlace **en el perfil del opioide**.

    No es un argumento («el perfil es por familia»), es una medición: se corre cada caso con adaptador
    registrado dos veces —con su perfil comprometido y con el perfil que tendría si la declaración se hiciera
    sólo en el del opioide— y se comparan las filas. Un caso que el núcleo no sabe anclar se **declara** con su
    negativa, y se comprueba que la negativa es la **misma** antes y después: una excepción no es un cambio.
    """
    fam, _, _, _ = _mods()
    changed, unchanged, refused = [], [], []
    for family, adapter in sorted(fam.REGISTERED_ADAPTERS.items()):
        for case in adapter.cases:
            before = _rows_of(adapter, family, case, declared=False)
            after = _rows_of(adapter, family, case, declared=True)
            if isinstance(before, str) or isinstance(after, str):
                refused.append({"family": family, "case": case, "before": before, "after": after,
                                "the_refusal_is_the_same": before == after})
            elif before == after:
                unchanged.append({"family": family, "case": case})
            else:
                changed.append({"family": family, "case": case})
    return {
        "changed": tuple(changed), "unchanged": tuple(unchanged), "refused": tuple(refused),
        "changed_cases": tuple(sorted(item["case"] for item in changed)),
        "only_the_opioid_pair_changes": sorted(item["case"] for item in changed) == sorted(_cases()),
        "every_refusal_is_unchanged": all(item["the_refusal_is_the_same"] for item in refused),
        "counts": {"changed": len(changed), "unchanged": len(unchanged), "refused": len(refused)},
    }


def _rows_of(adapter, family: str, case: str, *, declared: bool):
    """Las filas observables de un caso, o la cadena de la negativa que el núcleo dio. Nunca se traga nada."""
    fam, _, dv, ig = _mods()
    point = fam.COMMITTED
    try:
        profile = adapter.profile(point)
        if declared and family == "opioid":
            profile = dataclasses.replace(profile, **{GATE: declared_r(),
                                                      FIELD: fam.TRANSMISSION_WITNESSES["CENTER_REFERENCE"]})
        anchors = adapter.anchors(case, point)
        built, _gaps = adapter.interventions(_orders("oxygen"))
        trajectory = ig.run(anchors, tuple(adapter.writers(case, point)) + tuple(built), 60, profile)
        rows = []
        for state in trajectory.states:
            derived = dv.derive(state, anchors, profile)
            rows.append((state.minute, derived.spo2, derived.pulse_rate_bpm, derived.consciousness_level,
                         derived.lactate, state.D))
        return tuple(rows)
    except Exception as exc:                                                # noqa: BLE001
        return f"{type(exc).__name__}"


def oxygen_is_not_worse() -> dict:
    """La fila de «sólo oxígeno» de `TD-983`, en cada fracción: no debe empeorar.

    Se mide la saturación, que es lo que la fila afirma, y se publica **también** la compensada residual, que
    sube un poco con el enlace declarado. Eso no es el oxígeno portándose peor: es que antes de la orden el
    paciente estuvo realmente hipoxémico, así que llega al minuto 40 con algo más de deuda. Se dice en vez de
    taparse.
    """
    out = {}
    for case in _cases():
        baseline = course(case, COMMITTED_PROFILE, "oxygen", max(HORIZONS))
        per_share = {}
        for share in measured_shares():
            if share == COMMITTED_PROFILE:
                continue
            series = course(case, share, "oxygen", max(HORIZONS))
            per_share[str(share)] = {
                "spo2_at_40": series[40]["spo2"], "spo2_at_60": series[60]["spo2"],
                "spo2_never_worse": all(series[m]["spo2"] >= baseline[m]["spo2"] - EPS
                                        for m in range(ORDER_MINUTE + 1, 61)),
                "compensated_at_40": series[40]["compensated"],
                "compensated_at_40_baseline": baseline[40]["compensated"],
                "compensated_at_120": series[120]["compensated"],
            }
        out[case] = per_share
        out[case]["every_share_keeps_the_oxygen_row"] = all(
            entry["spo2_never_worse"] for key, entry in per_share.items())
    return out


# == 6 · la decisión, y lo que NO es =============================================================================

#: El veredicto de esta línea sobre `TD-983`, con su procedencia y reversible por construcción: **nada
#: ejecutable cambió**. No es ratificación clínica, no es revisión docente y no es validación educativa.
DECISION = {
    "id": "OPIOID_TRANSMISSION_NOT_SELECTABLE_UNDER_TWO_TARGETS",
    "status": "PROVISIONAL_DEVELOPMENT_FINDING",
    "decided": "2026-12-31",
    "what_was_decided": (
        "NO se declara ninguna fracción en el perfil comprometido del opioide, y la razón es medida, no "
        "prudencial: los dos objetivos docentes que recaen sobre ese único coeficiente son incompatibles. La "
        "fracción que respeta la banda sin tratar de FD-P3-129 deja la reversión no restitutiva; la que la "
        "restituye saca al paciente sin tratar de esa banda. `TD-983` no se cierra eligiendo un número"),
    "why_the_mandate_does_not_delegate_it": (
        "el apartado 25 prohíbe dejar un mecanismo apagado por falta de una decisión provisional que el "
        "mandato delega. Aquí la decisión NO falta y NO está delegada: FD-P3-129 (2026-11-10) la tomó, aprobó "
        "la región de desarrollo, nombró tres testigos y decidió en su punto (4) que no se incrustaran como "
        "valores por omisión del adaptador del opioide, sino que corrieran como conjunto. Lo que bloquea una "
        "reversión restitutiva no es una magnitud sin elegir: es la forma RELATIVA y SIMÉTRICA del enlace "
        "certificado, y cambiarla es fisiología nueva"),
    "what_would_close_it": (
        "separar la caída de la recuperación exige un término que el enlace certificado rechaza por su nombre: "
        "o una transmisión ASIMÉTRICA (P2T-5 se declara SYMMETRIC_RELATIVE_ALVEOLAR_LINK), o un componente no "
        "ventilatorio de la hipoxemia de llegada, que es la ecuación ABSOLUTA del gas alveolar con su propia "
        "fracción de cortocircuito (P2T-5 la excluye: «Patm, PH2O and the absolute alveolar gas equation are "
        "not used»). Las dos son fisiología nueva y decisión de una persona"),
    "reversible": "nada ejecutable cambió: ningún perfil, ningún adaptador, ningún registro sellado",
    "provenance": ("clinical_core/amendment_1.py (la fracción y sus tres valores), clinical_core/derived.py "
                   "(ventilated_oxygenation, el invariante y el registro de parámetros), "
                   "runtime_shadow_families.TRANSMISSION_* (la región de FD-P3-129), "
                   "docs/PHASE3_MANAGEMENT_GENERALIZATION.md §2 (el objetivo del que la región es preimagen), "
                   "docs/PHASE3_MECHANISM_MATRIX.md §3 (que la compuerta es el cociente, no la fracción)"),
}


def _link_decisions() -> dict:
    """Las decisiones declaradas de P2T-5, leídas del propio núcleo. Sólo lectura: no se retipea ninguna."""
    from clinical_core import oxygenation_link as link
    return dict(link.DECISIONS)


def the_residual_gap_is_not_ventilatory() -> dict:
    """Por qué NINGÚN valor de este coeficiente cierra la brecha: al techo, la ventilación ya está de más.

    *[`TD-2450`, 2027-01-01]* `targets()` dice que los dos objetivos no se cortan, que es un hecho sobre una región.
    Esto dice el mecanismo, que es más fuerte y no depende del borde: en el techo aprobado, con naloxona, el PaCO2 del
    minuto 40 está **por debajo** del de llegada y por debajo de lo normal --la hipoventilación está revertida y de
    más-- y la saturación sigue hipoxémica. Una brecha que persiste cuando su supuesto motor ya desapareció no es una
    brecha ventilatoria, así que escalar el enlace hipoventilación -> oxigenación no puede cerrarla: sólo puede mover
    la saturación **relativa** al PaCO2 de llegada, en los dos sentidos a la vez, porque el enlace es relativo y
    simétrico por declaración.

    Y la otra mitad, medida igual: con la fracción 0 --que es el perfil comprometido bit a bit-- la saturación vale
    **exactamente** la de llegada en cada minuto y en los dos regímenes. La hipoxemia de llegada no tiene mecanismo en
    el modelo: es un valor declarado del caso. Un enlace anclado a ese PaCO2 puede apartarse de ella y volver; no puede
    explicarla. Eso es lo que haría falta para separar la caída de la recuperación, y es la ecuación **absoluta** del
    gas alveolar con su fracción de cortocircuito, que P2T-5 excluye por su nombre.

    **Ninguna magnitud nueva, ningún parámetro declarado.** Sólo se leen cursos que esta capa ya corría.
    """
    #: Lo normal alto del PaCO2 arterial, que aquí sólo sirve para decir «la ventilación ya no es el motor». No es un
    #: parámetro del modelo, no entra en ningún perfil ni en ningún caso, y ninguna decisión depende de su valor
    #: exacto: el resultado se sostiene con el PaCO2 DE LLEGADA del propio caso, que se reporta al lado.
    upper_normal_paco2 = 45.0
    out = {"upper_normal_paco2_only_as_a_reading_reference": upper_normal_paco2, "cases": {}}
    for case in _cases():
        ceiling = targets()[case]["untreated_ceiling"]
        at_ceiling = course(case, ceiling, "naloxone", 60)
        off = {kind: course(case, COMMITTED_PROFILE, kind, 60) for kind in ("none", "naloxone")}
        arrival_paco2 = float(at_ceiling[ORDER_MINUTE]["paco2"])
        arrival_spo2 = float(off["none"][ORDER_MINUTE]["spo2"])
        out["cases"][case] = {
            "ceiling": ceiling,
            "arrival_paco2": arrival_paco2,
            "paco2_after_naloxone_at_40": float(at_ceiling[40]["paco2"]),
            "spo2_after_naloxone_at_40": float(at_ceiling[40]["spo2"]),
            "ventilation_is_more_than_restored": bool(float(at_ceiling[40]["paco2"]) < min(arrival_paco2,
                                                                                          upper_normal_paco2)),
            "and_the_saturation_is_still_hypoxaemic": bool(float(at_ceiling[40]["spo2"]) < 90.0),
            # la hipoxemia de llegada, sin atribuir: con el enlace apagado la saturación no se mueve ni una milésima
            "arrival_spo2": arrival_spo2,
            "with_the_link_off_the_saturation_never_leaves_the_arrival_value": all(
                abs(float(off[kind][minute]["spo2"]) - arrival_spo2) <= EPS
                for kind in off for minute in (ORDER_MINUTE, 40, 60)),
            # y la forma del enlace, leída de donde se declara y no afirmada aquí
            # leída de donde el núcleo la declara (`P2T-5`), no afirmada aquí
            "the_link_is_relative_and_symmetric_by_declaration": _link_decisions()["link"],
            "the_arrival_paco2_is_the_reference": _link_decisions()["reference"],
        }
    return out


def what_this_does_not_do() -> tuple:
    return (
        "no declara ninguna fracción ni ningún cociente respiratorio en ningún perfil comprometido",
        "no toca `clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`, `validation/`, los "
        "baselines, las concesiones, las instantáneas ni ningún registro sellado",
        "no amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`",
        "no cambia lo que ve un residente y no cablea nada a ninguna pantalla",
        "no aprueba ninguna magnitud: ni la fracción, ni R = 0,8, que el propio registro marca "
        "`SYNTHETIC_PHYSIOLOGIC_REFERENCE` y no aprobado",
        "no es ratificación clínica, revisión docente ni validación educativa, y no las transfiere de otra "
        "etapa: **nadie ha revisado** ninguna de estas trayectorias",
        "no cuenta como integración fisiológica: lo que consigue es que un mecanismo certificado pase a estar "
        "**medido** y que se sepa por qué no está declarado, no que pase a correr",
    )


def problems() -> list:
    """Lo que esta capa exige de sí misma. Lista vacía = todo en su sitio."""
    out = []
    census = field_census()
    if not census["field_present"] or census["default"] is not None:
        out.append({"que": "EL_CAMPO_NO_ES_EL_DECLARADO", "censo": census["default"]})
    if not census["no_committed_profile_declares_it"]:
        out.append({"que": "UN_PERFIL_COMPROMETIDO_YA_LA_DECLARA",
                    "perfiles": census["committed_profiles_that_declare_the_fraction"]})
    if census["committed_profiles_that_declare_the_gate"]:
        out.append({"que": "UN_PERFIL_COMPROMETIDO_YA_DECLARA_LA_COMPUERTA",
                    "perfiles": census["committed_profiles_that_declare_the_gate"]})
    if not gate_refusal()["refused"]:
        out.append({"que": "EL_NUCLEO_ACEPTO_LA_FRACCION_SIN_LA_COMPUERTA"})
    for case, per_kind in identity().items():
        for kind, entry in per_kind.items():
            if not entry["none_is_one_bit_for_bit"]:
                out.append({"que": "UNSCALED_NO_ES_LA_TRANSMISION_COMPLETA", "caso": case, "orden": kind})
            if not entry["zero_is_the_committed_profile_bit_for_bit"]:
                out.append({"que": "LA_FRACCION_CERO_NO_REPRODUCE_EL_COMPROMETIDO", "caso": case, "orden": kind})
    table = td983_table()
    if not table["both_cases_behave_alike"]:
        out.append({"que": "LOS_DOS_CASOS_NO_SE_COMPORTAN_IGUAL"})
    region = targets()["the_common_region"]
    if not region["reproduces_the_faculty_region"]:
        out.append({"que": "NO_SE_REPRODUCE_LA_REGION_DE_FD_P3_129", "techo": region["ceiling"]})
    rad = radius()
    if not rad["only_the_opioid_pair_changes"]:
        out.append({"que": "EL_RADIO_SE_DESBORDA", "casos": rad["changed_cases"]})
    if not rad["every_refusal_is_unchanged"]:
        out.append({"que": "UNA_NEGATIVA_CAMBIO_CON_LA_DECLARACION"})
    oxygen = oxygen_is_not_worse()
    for case in _cases():
        if not oxygen[case]["every_share_keeps_the_oxygen_row"]:
            out.append({"que": "EL_OXIGENO_EMPEORA_CON_EL_ENLACE_DECLARADO", "caso": case})
    return out
