"""La medición de la Fase 8: pacientes respiratorios completos, candidatos reversibles y el agotamiento.

Punto 4 del mandato del 2026-12-29 (`TD-605`, `TD-606`, `FD-RESP-05`). Este arnés **sólo lee**: aplica cada
candidato sobre copias de los anclajes y del perfil, no edita `clinical_core/`, no abre ninguna enmienda, no elige
ningún testigo, no persiste nada y ninguna pantalla lo importa.
"""
from __future__ import annotations

import ast
import functools
from pathlib import Path

import clinical_core.derived as dv
import clinical_core.integration as integration
import phase8_respiratory.distress as ds
import phase8_respiratory.exhaustion as ex
import phase8_respiratory.patients as P
import runtime_shadow_families as fam

ROOT = Path(__file__).resolve().parent


# ---------------------------------------------------------------- TD-605, comprobada y no supuesta

@functools.lru_cache(maxsize=None)
def published_observables() -> dict:
    """Lo que el DERIVADO publica de verdad, que es lo que una pantalla leería."""
    rows = {}
    for case in P.CASES:
        anchors, profile, writers = P.base(case)
        state = integration.run(anchors, writers, 2, profile).states[0]
        rows[case] = sorted(dv.derive(state, anchors, profile).to_dict())
    return rows


@functools.lru_cache(maxsize=None)
def td605_state() -> dict:
    """El estado real de `TD-605`, medido: ¿la PaCO2 llega al derivado?"""
    import runtime_respiratory_view as view
    keys = published_observables()["asthma_49m"]
    callers = []
    for path in ROOT.rglob("*.py"):
        if path.relative_to(ROOT).parts[0] in {".venv", ".claude"} or path == ROOT / "runtime_respiratory_view.py":
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import) and any(a.name == "runtime_respiratory_view" for a in node.names) \
                    or isinstance(node, ast.ImportFrom) and node.module == "runtime_respiratory_view":
                callers.append(path.relative_to(ROOT).as_posix())
                break
    return {
        "the_layer_function_publishes_the_ten": list(view.PUBLISHED),
        "the_derived_view_keys": keys,
        "paco2_reaches_the_derived_view": "paco2" in keys,
        "ph_reaches_the_derived_view": "ph" in keys,
        "who_imports_the_layer": sorted(set(callers)),
        "every_importer_is_test_code": all(Path(name).name.startswith("test_") for name in set(callers)),
        "verdict": ("TD-605 NO ESTÁ CERRADA EN EL SENTIDO QUE SU CIERRE PROMETE. La función de capa publica las diez "
                    "cantidades si alguien le entrega una `Respiration`, pero el DERIVADO —las 16 claves que una "
                    "pantalla lee— no lleva ni `paco2` ni `ph`, y NINGÚN módulo que no sea de prueba importa la "
                    "capa. La cantidad es calculable y la función existe; el camino desde un paciente hasta un "
                    "observable publicado, no"),
    }


# ---------------------------------------------------------------- el paciente declarado contra el que corre

@functools.lru_cache(maxsize=None)
def arrival_gaps() -> dict:
    """La distancia entre el paciente que el banco declara y el que el núcleo expresa, al llegar."""
    return {case: P.arrival_gap(case) for case in P.CASES}


@functools.lru_cache(maxsize=None)
def the_paco2_is_the_rate_gap() -> dict:
    """El hallazgo: la PaCO2 publicada está equivocada EXACTAMENTE por el factor del impulso que falta.

    La eficiencia mecánica de llegada se construyó para reproducir la PaCO2 autorizada **a la frecuencia
    autorizada** (`clinical_core.asthma_reference`: «E = PaCO2_reference x demand x intrinsic RR / (PaCO2 x RR)»).
    El núcleo expresa otra frecuencia, así que publica la PaCO2 escalada por el cociente de las dos.
    """
    rows = {}
    for case in P.CASES:
        anchors, profile, writers = P.base(case)
        state = integration.run(anchors, writers, 2, profile).states[0]
        core_rate = dv.derive(state, anchors, profile).respiratory_rate
        core_paco2 = dv.respiration(state, anchors, profile).paco2
        rows[case] = {
            "authored_paco2": anchors.arrival_paco2,
            "authored_rate": anchors.respiratory_rate,
            "core_rate": round(core_rate, 4),
            "core_paco2": round(core_paco2, 4),
            "paco2_ratio": round(core_paco2 / anchors.arrival_paco2, 6),
            "rate_ratio": round(anchors.respiratory_rate / core_rate, 6),
            "the_two_ratios_are_the_same": abs(core_paco2 / anchors.arrival_paco2
                                               - anchors.respiratory_rate / core_rate) < 1e-9,
            "error_mmhg": round(core_paco2 - anchors.arrival_paco2, 2),
        }
    return rows


@functools.lru_cache(maxsize=None)
def the_sign_is_inverted() -> dict:
    """En el caso compensado el signo clínico está invertido: autorizado hipocápnico, publicado hipercápnico."""
    rows = {}
    for case in P.CASES:
        measured = the_paco2_is_the_rate_gap()[case]
        course = P.course(case)
        rows[case] = {
            "authored_paco2": measured["authored_paco2"],
            "authored_is_hypocapnic": measured["authored_paco2"] < 40.0,
            "core_paco2_span": P.span(course, "paco2"),
            "core_is_hypercapnic_throughout": min(row["paco2"] for row in course) > 40.0,
            "sign_is_inverted": measured["authored_paco2"] < 40.0 < min(row["paco2"] for row in course),
        }
    return rows


@functools.lru_cache(maxsize=None)
def the_falling_rate_is_acid_washout() -> dict:
    """Por qué la frecuencia del caso compensado cae: NO es agotamiento, es el lavado de la carga ácida.

    El expediente publicado lo lee como «el paciente se cansa, su frecuencia baja y su CO2 sube». Medido con y sin
    el escritor de la enfermedad, el curso de la frecuencia y el de la carga son **idénticos**, de modo que la
    obstrucción no interviene y el núcleo no tiene ningún mecanismo de fatiga.
    """
    rows = {}
    for case in P.CASES:
        anchors, profile, writers = P.base(case)
        with_writer = integration.run(anchors, writers, P.MINUTES, profile)
        without = integration.run(anchors, [], P.MINUTES, profile)
        def read(result):
            return ([round(dv.derive(s, anchors, profile).respiratory_rate, 6) for s in result.states],
                    [round(s.aux.metabolic_acid_burden, 6) for s in result.states])
        a_rate, a_burden = read(with_writer)
        b_rate, b_burden = read(without)
        rows[case] = {
            "rate_span": (a_rate[0], a_rate[-1]),
            "rate_falls": a_rate[-1] < a_rate[0] - 1e-9,
            "burden_span": (a_burden[0], a_burden[-1]),
            "rate_identical_without_the_disease_writer": a_rate == b_rate,
            "burden_identical_without_the_disease_writer": a_burden == b_burden,
        }
    return rows


# ---------------------------------------------------------------- los candidatos, sobre pacientes completos

@functools.lru_cache(maxsize=None)
def candidate_courses() -> dict:
    """Cada candidato de distress, medido sobre los seis observables de los dos pacientes."""
    rows = {}
    for candidate in ds.CANDIDATES:
        for case in P.CASES:
            course = P.course(case, candidate)
            rows[(candidate.name, case)] = {
                "arrival": course[0], "final": course[-1],
                "respiratory_rate": P.span(course, "respiratory_rate"),
                "paco2": P.span(course, "paco2"),
                "ph": P.span(course, "ph"),
                "spo2": P.span(course, "spo2"),
                "heart_rate": P.span(course, "heart_rate"),
                "consciousness": P.span(course, "consciousness"),
                "arrival_distress": course[0]["distress"],
            }
    return rows


@functools.lru_cache(maxsize=None)
def the_yardstick() -> dict:
    """El impulso que la llegada declarada implicaría, y cuánto cubre cada candidato. NO es una calibración."""
    rows = {}
    for case in P.CASES:
        anchors, profile, _writers = P.base(case)
        acid = P.arrival_acid_drive(case)
        respiratory = ds.implied_arrival_drive(anchors, profile)
        sympathetic = ds.implied_arrival_sympathetic_drive(anchors, profile)
        covered = {}
        for candidate in ds.CANDIDATES:
            arrival = candidate_courses()[(candidate.name, case)]["arrival"]
            covered[candidate.name] = {
                "rate_reached": arrival["respiratory_rate"],
                "rate_share": round((arrival["respiratory_rate"] - anchors.intrinsic_respiratory_rate)
                                    / (anchors.respiratory_rate - anchors.intrinsic_respiratory_rate), 4),
                "hr_reached": arrival["heart_rate"],
                "hr_share": round((arrival["heart_rate"] - anchors.intrinsic_sinus_rate)
                                  / (anchors.hr - anchors.intrinsic_sinus_rate), 4),
            }
        rows[case] = {"acid_drive": round(acid, 4), "respiratory_drive_needed": round(respiratory, 4),
                      "distress_share_needed": round(respiratory - acid, 4),
                      "sympathetic_drive_needed": round(sympathetic, 4), "covered": covered}
    return rows


# ---------------------------------------------------------------- lo que no se mueve, y por qué

@functools.lru_cache(maxsize=None)
def the_inert_observables() -> dict:
    """La saturación y la consciencia no se mueven en NINGÚN candidato, y la causa es una cadena apagada."""
    _anchors, profile, _writers = P.base("asthma_49m")
    moved = {"spo2": set(), "consciousness": set()}
    for (name, case), row in candidate_courses().items():
        for observable in moved:
            if row[observable][0] != row[observable][1]:
                moved[observable].add((name, case))
    return {
        "spo2_moved_in": sorted(moved["spo2"]),
        "consciousness_moved_in": sorted(moved["consciousness"]),
        "transmission_field": fam.TRANSMISSION_FIELD,
        "transmission_in_the_asthma_profile": getattr(profile, fam.TRANSMISSION_FIELD),
        "transmission_witnesses": dict(fam.TRANSMISSION_WITNESSES),
        "transmission_classification": fam.TRANSMISSION_CLASSIFICATION,
        "why": ("la transmisión hipoventilación -> oxigenación de la Enmienda 1 está UNSET en el perfil del asma, "
                "de modo que una PaCO2 de 105 mmHg no tiene ninguna consecuencia sobre la saturación; y el impulso "
                "hipoxémico (`hypoxaemic_drive_mapping`) también está UNSET, de modo que una saturación de 89 no "
                "produce ningún impulso respiratorio"),
        "and_it_does_not_transfer": ("la región de la transmisión está clasificada CONDITIONAL_DEVELOPMENT_REGION: "
                                     "su borde se midió con la profundización del OPIOIDE a una tasa sintética "
                                     "comprometida y «is valid only there». Encenderla en el asma usaría la región "
                                     "fuera de la condición bajo la que se midió, de modo que NO se adopta aquí"),
    }


# ---------------------------------------------------------------- el agotamiento

@functools.lru_cache(maxsize=None)
def witness_band() -> dict:
    """La banda del agotamiento, re-derivada de su regla y comparada con lo guardado."""
    efficiency_at = P.efficiency_at_for_rule()
    return {"stored": dict(ex.WITNESSES),
            "derived": {name: round(value, 6) for name, value in ex.derive_witnesses(efficiency_at).items()},
            "problems": ex.witness_problems(efficiency_at)}


@functools.lru_cache(maxsize=None)
def exhaustion_courses() -> dict:
    """El agotamiento sobre pacientes completos: cada testigo, cada forma, bajo el control y bajo C1."""
    rows = {}
    for candidate in (ds.C0, ds.C1):
        for case in P.CASES:
            for witness in ("LOW", "CENTER_REFERENCE", "HIGH"):
                for form in ex.FORMS:
                    key = (candidate.name, case, witness, form)
                    try:
                        course = P.exhausted_course(case, candidate, witness, form)
                    except Exception as error:                      # la frontera se mide, no se esconde
                        rows[key] = {"refused": True, "error": f"{type(error).__name__}: {error}"}
                        continue
                    rows[key] = {"refused": False,
                                 "paco2": P.span(course, "paco2"), "ph": P.span(course, "ph"),
                                 "efficiency": P.span(course, "efficiency"),
                                 "respiratory_rate": P.span(course, "respiratory_rate"),
                                 "spo2": P.span(course, "spo2"),
                                 "consciousness": P.span(course, "consciousness")}
    return rows


@functools.lru_cache(maxsize=None)
def compensation_to_failure() -> dict:
    """La relación entre compensación y fracaso ventilatorio, sin elegir ningún corte.

    «Compensación» es `ventilación > eficiencia`: la taquipnea mueve más aire del que la mecánica daría. «Fracaso»
    es la PaCO2 subiendo respecto del minuto 0 del MISMO paciente. Ninguno es un umbral elegido.
    """
    rows = {}
    for candidate in (ds.C0, ds.C1):
        for case in P.CASES:
            for witness in (None, "CENTER_REFERENCE"):
                course = P.course(case, candidate) if witness is None \
                    else P.exhausted_course(case, candidate, witness)
                margins = [round(row["ventilation"] - row["efficiency"], 6) for row in course]
                paco2 = [row["paco2"] for row in course]
                rising = [index for index in range(1, len(paco2)) if paco2[index] > paco2[index - 1] + 1e-9]
                rows[(candidate.name, case, witness or "ninguno")] = {
                    "compensating_at_arrival": margins[0] > 1e-9,
                    "margin_span": (margins[0], margins[-1]),
                    "margin_is_consumed": margins[0] > margins[-1] + 1e-9,
                    "margin_reaches_zero": any(abs(value) <= 1e-9 for value in margins),
                    "first_rising_minute": rising[0] if rising else None,
                    "paco2_span": (paco2[0], paco2[-1]),
                }
    return rows


# ---------------------------------------------------------------- defectos de la propia medición

def analysis_problems() -> list:
    problems = list(P.measurement_problems())
    import phase8_respiratory.dimensions as dim
    problems.extend(dim.dimensional_problems())
    problems.extend(witness_band()["problems"])
    names = [candidate.name for candidate in ds.CANDIDATES]
    if len(names) != len(set(names)):
        problems.append("dos candidatos comparten nombre")
    for candidate in ds.CANDIDATES:
        if not candidate.basis or not candidate.uncertainty:
            problems.append(f"{candidate.name}: sin fundamento o sin incertidumbre declarada")
        for kind, _text in candidate.basis:
            if kind not in (ds.EVIDENCE, ds.INFERENCE, ds.MODELLING):
                problems.append(f"{candidate.name}: clase de fundamento no declarada: {kind!r}")
    return problems
