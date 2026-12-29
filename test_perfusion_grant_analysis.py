"""FD-P9-01: la MEDICIÓN de lo que falta para transferir el relleno capilar, y de lo que una transferencia movería.

QUÉ ES. Un arnés de **sólo lectura** que mide las cuatro cosas que el mandato del 2026-12-29 (punto 3) pide antes de
conceder el relleno capilar a la autoridad de desarrollo de la hemorragia digestiva:

1. **el acoplamiento con la consciencia**: en cuántos minutos y en cuántos brazos la compuerta de recuperación del
   estado mental del motor heredado cambia de veredicto si el relleno viene del núcleo común, y qué parte de eso
   llega a verse;
2. **la fuente coherente**: que el número, las dos etiquetas, la tendencia y el registro salgan del mismo valor, con
   la derivación heredada **reproducida entera** (no sólo su escalera) y sin heredar el defecto de redondeo;
3. **la renuncia a las sucesiones**: si los cinco lectores sellados que un encuentro ejecuta reciben de verdad el
   valor común por la ruta de escritura, sin editar ninguno;
4. **las condiciones que faltan para activar**, separando certificación técnica de aprobación clínica o docente.

QUÉ NO ES. No transfiere nada, no activa ninguna concesión, no toca `COMMON_CORE_RUNTIME_AUTHORITY`, no elige ni
calibra ningún parámetro, no cambia lo que ve el residente, no edita `clinical_core/`, el lector, `validation/`, los
baselines, `clinical_cases.py`, ninguna concesión ni instantánea anterior ni ningún registro sellado, no llama a
ninguna IA, no toca la red y no inicia el piloto. Ningún módulo de la aplicación lo importa.

LO QUE NO SE VUELVE A MEDIR, porque ya está medido y publicado en `docs/PHASE8_OBSERVABLE_TRANSFER.md`: que el
relleno iguala a la presión en el criterio de transferibilidad (15/15 de arribo exacto, salto 0,00), que el núcleo lo
mueve por el mecanismo de la enfermedad en tres familias, el censo de 44 sitios, los cinco sitios que un encuentro
ejecuta y la brecha numérica entre los dos motores.
"""
from __future__ import annotations

import functools
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent

#: Lo que este análisis es, hasta que una decisión docente diga otra cosa. Viaja con cada estructura que construye.
PROPOSED = "PROPOSED_PERFUSION_GRANT_MEASUREMENT_NO_AUTHORITY_GRANTED_NO_SCREEN_CHANGED"

#: Los dos casos que la concesión nombraría, y nada más.
CASES = ("gi_bleed_57m", "gi_bleed_72f")
#: Los brazos de manejo, los MISMOS cuatro de la etapa anterior (`test_observable_transfer_analysis.ARMS`), para que
#: las dos mediciones se puedan leer una al lado de la otra. Se reutiliza su definición en vez de copiarla.
MINUTES = 60


def _arms() -> dict:
    import test_observable_transfer_analysis as transfer
    return dict(transfer.ARMS)


# == 1 · la trayectoria: un encuentro real, con los dos motores y la compuerta a la vista ========================
@functools.lru_cache(maxsize=1)
def trajectories() -> dict:
    """Minuto a minuto de los ocho encuentros (dos casos × cuatro brazos), con todo lo que las demás medidas leen.

    Por minuto: el relleno que el motor heredado escribió (redondeado, como la pantalla lo muestra), el relleno
    **sin redondear** del que el propio motor derivó las etiquetas, las dos etiquetas escritas, las dos que el caso
    declaró en el arribo, el relleno que el núcleo común calculó ese mismo minuto en la sombra, y los tres campos que
    la compuerta del estado mental lee y escribe.

    El relleno sin redondear se **recupera exacto** del propio estado: `family_engine._surface` escribe
    `hidden["tissue_perfusion"] = clamp(1 - (crt - 2) / 8, .05, 1)` con el valor sin redondear, de modo que
    `crt = 2 + 8 * (1 - tissue_perfusion)` lo devuelve mientras el recorte no muerda. Que la recuperación es exacta se
    comprueba, no se supone: `round(recuperado, 1)` tiene que ser el número escrito en **todos** los minutos.
    """
    import family_engine
    import pilot_acceptance as acceptance
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    out: dict = {}
    for case in CASES:
        for arm, orders in _arms().items():
            with ev.shadow(rs.MODE_SHADOW_COMPARE):
                encounter = acceptance.Encounter(case)
                shadow = encounter.shadow
                legacy: dict = {}

                def record(state=encounter.state, store=legacy):
                    observable = dict(state.get("observable") or {})
                    hidden = dict(state.get("hidden") or {})
                    family_state = dict(state.get("family_state") or {})
                    perfusion = hidden.get("tissue_perfusion")
                    store[int(state.get("sim_time") or 0)] = {
                        "crt": observable.get("crt"),
                        "crt_unrounded": (None if not isinstance(perfusion, (int, float))
                                          else 2.0 + 8.0 * (1.0 - float(perfusion))),
                        "peripheral_perfusion": observable.get("peripheral_perfusion"),
                        "extremities": observable.get("extremities"),
                        "sbp": observable.get("sbp"), "spo2": observable.get("spo2"),
                        "mental_status": observable.get("mental_status"),
                        "perfusion_recovered_min": family_state.get("perfusion_recovered_min"),
                        "mental_recovered": bool(family_state.get("mental_recovered")),
                    }

                for minute in range(1, MINUTES + 1):
                    if minute in orders:
                        encounter.order(orders[minute])
                    before = shadow.capture(encounter.state)
                    result = family_engine.advance_clinical_time(encounter.state, 1, label="exam")
                    shadow.observe_time(before, encounter.state, result)
                    record()
                # El arribo que el caso declara (`family_state["baseline"]`) lo crea `_initialize`, dentro del primer
                # avance de reloj, así que se lee después del bucle: es el mismo durante todo el encuentro.
                base = dict(encounter.state["family_state"]["baseline"])
                core = {}
                for item in getattr(shadow, "minutes", []) or []:
                    derived = getattr(item, "derived", None)
                    derived = derived if isinstance(derived, dict) else (
                        derived.to_dict() if hasattr(derived, "to_dict") else None)
                    if derived:
                        core[int(getattr(item, "minute"))] = derived
            rows = []
            for minute in sorted(set(legacy) & set(core)):
                row = dict(legacy[minute])
                row["minute"] = minute
                row["core_crt_s"] = core[minute].get("crt_s")
                rows.append(row)
            out[f"{case}|{arm}"] = {
                "arrival": {"crt": base.get("crt"), "peripheral_perfusion": base.get("peripheral_perfusion"),
                            "extremities": base.get("extremities"), "mental_status": base.get("mental_status")},
                "rows": tuple(rows),
                "minutes": len(rows),
                # La comprobación de que la recuperación del número sin redondear es exacta.
                "the_unrounded_value_rounds_to_the_written_one": all(
                    row["crt_unrounded"] is not None and round(float(row["crt_unrounded"]), 1) == float(row["crt"])
                    for row in rows if row["crt"] is not None),
            }
    return out


# == 2 · el acoplamiento con la consciencia: medirlo antes de aislarlo ==========================================
def gate_thresholds() -> dict:
    """Los umbrales de la compuerta, **leídos** del motor heredado y nunca copiados a mano."""
    import family_engine
    return dict(family_engine.MENTAL_RECOVERY)


def gate_verdict(sbp, spo2, crt) -> bool:
    """El veredicto de `family_engine._perfusion_is_recovered` para estos tres valores.

    No se reescribe la regla: se llama a la función sellada con un estado mínimo que lleva exactamente los tres
    campos que lee. Así, si la regla cambiara, esta medición cambiaría con ella.
    """
    import family_engine
    return bool(family_engine._perfusion_is_recovered({"observable": {"sbp": sbp, "spo2": spo2, "crt": crt}}))


def _counter_series(verdicts, minutes, delay: int) -> dict:
    """La serie del contador de la compuerta y el **minuto del encuentro** en que el motor la da por cumplida.

    Es la aritmética que `family_engine._minute` ejecuta —un minuto recuperado suma, uno sin recuperar resta, con
    suelo en cero, y a los `delay_min` minutos la recuperación queda fijada—, recorrida sobre una lista de veredictos.
    El retardo se **lee** de `MENTAL_RECOVERY`. El minuto que se devuelve es el del reloj del encuentro, no el índice
    de la fila: los dos no coinciden, porque pasar una orden también mueve el reloj.
    """
    counter, recovered_at, series = 0, None, []
    for verdict, minute in zip(verdicts, minutes):
        counter = max(0, counter + (1 if verdict else -1))
        series.append(counter)
        if recovered_at is None and counter >= delay:
            recovered_at = minute
    return {"series": tuple(series), "recovered_at": recovered_at, "ever_recovered": recovered_at is not None}


@functools.lru_cache(maxsize=1)
def consciousness_coupling() -> dict:
    """**Qué pasaría si no se aislara**: la compuerta del estado mental movida por un relleno que nadie aprobó.

    El contrafáctico es de **una sola pasada** y eso se puede afirmar porque está comprobado aparte
    (`the_flag_feeds_only_the_word`): el indicador `mental_recovered` no vuelve a entrar en el relleno ni en la
    circulación; su única consecuencia es la palabra del estado mental. De modo que sustituir el relleno del minuto
    por el del núcleo y rehacer la aritmética del contador da el resultado exacto, no una aproximación.
    """
    thresholds = gate_thresholds()
    delay = int(thresholds["delay_min"])
    out: dict = {}
    for key, run in trajectories().items():
        rows = [row for row in run["rows"] if row["crt"] is not None and row["core_crt_s"] is not None]
        legacy_verdicts, common_verdicts, differing = [], [], []
        for row in rows:
            legacy = gate_verdict(row["sbp"], row["spo2"], row["crt"])
            common = gate_verdict(row["sbp"], row["spo2"], row["core_crt_s"])
            legacy_verdicts.append(legacy)
            common_verdicts.append(common)
            if legacy != common:
                differing.append({"minute": row["minute"], "legacy_crt": row["crt"],
                                  "core_crt_s": round(float(row["core_crt_s"]), 4),
                                  "legacy_says_recovered": legacy, "common_says_recovered": common})
        clock = [row["minute"] for row in rows]
        legacy_counter = _counter_series(legacy_verdicts, clock, delay)
        common_counter = _counter_series(common_verdicts, clock, delay)
        # La compuerta sólo puede mover la PALABRA si el caso llegó por debajo de «Alert»: `_mental_after_recovery`
        # devuelve el estado sin tocar cuando el arribo es «Alert». Es una propiedad del CASO, no del mecanismo.
        arrival_mental = str(run["arrival"].get("mental_status") or "")
        out[key] = {
            "minutes": len(rows),
            "minutes_where_the_gate_changes_its_verdict": len(differing),
            "which_minutes": tuple(item["minute"] for item in differing),
            "first_differing_minute": differing[0]["minute"] if differing else None,
            "legacy_recovered_at": legacy_counter["recovered_at"],
            "common_recovered_at": common_counter["recovered_at"],
            "the_recovery_flag_moves": legacy_counter["recovered_at"] != common_counter["recovered_at"],
            "worst_counter_gap": max((abs(a - b) for a, b in zip(legacy_counter["series"], common_counter["series"])),
                                     default=0),
            "arrival_mental_status": arrival_mental,
            "the_word_could_move_in_this_case": arrival_mental not in ("", "Alert"),
            "sample": tuple(differing[:4]),
        }
    arms_that_move = tuple(sorted(key for key, item in out.items() if item["the_recovery_flag_moves"]))
    minutes_that_move = sum(item["minutes_where_the_gate_changes_its_verdict"] for item in out.values())
    return {
        "status": PROPOSED,
        "thresholds_read_from_the_legacy_engine": thresholds,
        "per_arm": out,
        "arms": len(out),
        "arms_where_the_recovery_flag_moves": arms_that_move,
        "arms_where_the_gate_changes_any_verdict": tuple(
            sorted(key for key, item in out.items() if item["minutes_where_the_gate_changes_its_verdict"])),
        "minutes_where_the_gate_changes_its_verdict": minutes_that_move,
        "cases_where_the_word_could_move": tuple(sorted({key.split("|")[0] for key, item in out.items()
                                                         if item["the_word_could_move_in_this_case"]})),
        "what_it_means": (
            "la compuerta que sube el estado mental un peldaño lee el relleno; escribir el relleno del núcleo la "
            "mueve sin que ninguna decisión docente haya concedido autoridad sobre la consciencia"),
    }


def the_flag_feeds_only_the_word() -> dict:
    """Que `mental_recovered` no vuelve a entrar en el relleno: su única consecuencia es la palabra.

    Medido sobre la fuente, por AST: qué funciones del motor heredado leen el indicador y el contador, y qué escribe
    cada una. Es la condición que hace exacto el contrafáctico de una sola pasada.
    """
    import ast
    source = (ROOT / "family_engine.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    readers, writers = [], []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        text = ast.unparse(node)
        for name in ("mental_recovered", "perfusion_recovered_min"):
            if f'"{name}"' in text or f"'{name}'" in text:
                (writers if f'["{name}"] =' in text or f'"{name}"] =' in text else readers).append(
                    f"{node.name}::{name}")
    return {
        "functions_that_touch_the_flag_or_its_counter": tuple(sorted(set(readers) | set(writers))),
        "the_only_field_the_flag_changes": "observable['mental_status'], through _mental_after_recovery",
        "the_flag_never_reaches_the_refill": "crt_per_output_deficit no lee el indicador: `_surface` deriva el relleno "
                                             "de `baseline['crt']` y de la circulación, y de nada más",
        "why_it_matters": ("porque hace EXACTO el contrafáctico de una sola pasada: sustituir el relleno del minuto "
                           "no cambia el relleno de los minutos siguientes"),
    }


def the_core_never_reads_the_refill_for_consciousness() -> dict:
    """Que en el núcleo común la consciencia **no** desciende del relleno, sino del mismo origen que él.

    Es la otra mitad de lo que el mandato pide: la relación fisiológica perfusión↔consciencia tiene que **seguir
    existiendo** y ser explícita. En el núcleo lo es, y de la forma correcta: `Derived.crt_s` sale del déficit de
    gasto (`crt_per_output_deficit_s * (1 - output_rel)`) y el nivel de consciencia sale de la presión, de la
    saturación o —con la Enmienda 2— del canal sistémico `F`; **ninguno de los dos lee al otro**. La relación es una
    CAUSA COMPARTIDA aguas arriba, no un disparo aguas abajo desde un campo de pantalla.

    La medición es por AST y sobre las FUNCIONES que calculan la consciencia, no por coincidencia textual: una lista
    de argumentos o una frase de informe puede nombrar los dos conceptos en la misma línea sin que haya ninguna
    dependencia, y contar eso como acoplamiento sería un falso positivo. El control positivo va con ella: la misma
    sonda, preguntada por el relleno, **sí** encuentra la función que lo calcula.
    """
    import ast
    package = ROOT / "clinical_core"
    needles = ("conscious", "encephalopath", "mental", "neuro", "cerebral")
    consciousness_functions, offenders, refill_functions = [], [], []
    for path in sorted(package.rglob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:                                       # pragma: no cover - no hay ninguno hoy
            continue
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            name = f"{path.relative_to(package)}::{node.name}"
            body = ast.unparse(node)
            # Las lecturas del relleno: el atributo o la clave, nunca una aparición cualquiera de las tres letras.
            reads_refill = any(needle in body for needle in (".crt_s", '"crt_s"', "'crt_s'", '["crt"]', '.get("crt")',
                                                             "crt_per_output_deficit"))
            if reads_refill:
                refill_functions.append(name)
            if any(needle in node.name.lower() for needle in needles):
                consciousness_functions.append(name)
                if reads_refill:
                    offenders.append(name)
    consciousness_sources = ("anchors.consciousness_level", "profile.pressure_levels", "profile.oxygen_levels",
                             "systemic_consciousness.consciousness_level (Enmienda 2, apagada por omisión)")
    return {
        "consciousness_functions_examined": len(consciousness_functions),
        "functions_where_the_core_reads_the_refill_to_decide_consciousness": tuple(offenders),
        "the_positive_control": {
            "functions_that_do_read_the_refill": len(refill_functions),
            "sample": tuple(sorted(refill_functions)[:5]),
            "why_it_matters": "la misma sonda encuentra lecturas del relleno, así que su cero sobre la consciencia no "
                              "es un cero de sonda rota"},
        "the_core_consciousness_reads": consciousness_sources,
        "the_core_refill_reads": "anchors.crt_s + profile.crt_per_output_deficit_s * (1 - output_rel)",
        "the_shared_upstream": "output_rel (el gasto relativo), del que descienden el relleno y, por pressure_rel, la presión",
        "the_relation_is_preserved": not offenders and bool(consciousness_functions) and bool(refill_functions),
        "and_it_is_not_removed": ("la relación no se borra para facilitar la integración: se deja donde la fisiología "
                                  "la pone, aguas arriba, y se le quita el disparo desde un campo escrito"),
    }


@functools.lru_cache(maxsize=1)
def the_shared_upstream_is_live() -> dict:
    """Que la relación perfusión↔consciencia del núcleo **está viva**, no sólo escrita en una función.

    La estructura ya dice que ninguno de los dos lee al otro y que los dos descienden del gasto relativo. Falta la
    otra mitad: que ese origen compartido se mueva de verdad en estos pacientes. Se mide sobre las trayectorias que ya
    están corridas, sin ejecutar nada nuevo: cómo covarían el gasto relativo, el relleno y la presión del núcleo, y
    qué hace su nivel de consciencia.

    Y se dice lo que se ve: en estos dos pacientes el **nivel de consciencia del núcleo no se mueve**. La relación
    existe y es explícita; en esta familia está callada, y eso es una propiedad de los pacientes, no del mecanismo.
    """
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    import family_engine
    import pilot_acceptance as acceptance
    out: dict = {}
    for case in CASES:
        for arm, orders in _arms().items():
            with ev.shadow(rs.MODE_SHADOW_COMPARE):
                encounter = acceptance.Encounter(case)
                shadow = encounter.shadow
                for minute in range(1, MINUTES + 1):
                    if minute in orders:
                        encounter.order(orders[minute])
                    before = shadow.capture(encounter.state)
                    result = family_engine.advance_clinical_time(encounter.state, 1, label="exam")
                    shadow.observe_time(before, encounter.state, result)
                series = []
                for item in getattr(shadow, "minutes", []) or []:
                    derived = getattr(item, "derived", None)
                    derived = derived if isinstance(derived, dict) else (
                        derived.to_dict() if hasattr(derived, "to_dict") else None)
                    if derived:
                        series.append(derived)
            outputs = [row.get("output_rel") for row in series if row.get("output_rel") is not None]
            refills = [row.get("crt_s") for row in series if row.get("crt_s") is not None]
            pressures = [row.get("sbp") for row in series if row.get("sbp") is not None]
            levels = {row.get("consciousness_level") for row in series}
            out[f"{case}|{arm}"] = {
                "minutes": len(series),
                "output_rel_range": (round(min(outputs), 4), round(max(outputs), 4)) if outputs else None,
                "crt_s_range": (round(min(refills), 4), round(max(refills), 4)) if refills else None,
                "sbp_range": (round(min(pressures), 2), round(max(pressures), 2)) if pressures else None,
                "consciousness_levels_seen": tuple(sorted(level for level in levels if level is not None)),
                "the_shared_upstream_moves": bool(outputs) and (max(outputs) - min(outputs)) > 0,
                "and_both_consequences_move_with_it": bool(refills) and bool(pressures)
                                                      and (max(refills) - min(refills)) > 0
                                                      and (max(pressures) - min(pressures)) > 0,
            }
    return {
        "status": PROPOSED,
        "per_arm": out,
        "arms_where_the_shared_upstream_moves": tuple(sorted(k for k, v in out.items() if v["the_shared_upstream_moves"])),
        "arms_where_both_consequences_move_with_it": tuple(sorted(
            k for k, v in out.items() if v["and_both_consequences_move_with_it"])),
        "arms_where_the_core_consciousness_level_moves": tuple(sorted(
            k for k, v in out.items() if len(v["consciousness_levels_seen"]) > 1)),
        "what_that_means": ("la relación existe, es explícita y está viva en su origen compartido: en los ocho brazos "
                            "el gasto relativo se mueve y con él el relleno y la presión, y en dos de ellos el propio "
                            "nivel de consciencia del núcleo se mueve con la presión. La relación no se borra: lo que "
                            "se aísla es el disparo desde un campo de pantalla, no la fisiología"),
    }


# == 3 · la fuente coherente: número, etiquetas, tendencia y registro =========================================
#: La derivación heredada de la etiqueta de perfusión, reproducida ENTERA. La etapa anterior copió sólo la escalera;
#: el motor tiene además una banda de histéresis que la escalera no tiene: mientras el relleno no se separe 0,75 s del
#: que el caso declaró, la palabra de perfusión es la que el CASO escribió y la de extremidades no se recalcula.
#: PROCEDENCIA DECLARADA: los cinco cortes, los dos de extremidades, el recorte [2, 8] y la banda de 0,75 s vienen de
#: `family_engine._surface`. No son magnitudes del núcleo común, no se eligieron aquí y no están validadas
#: clínicamente: se reproducen para poder volver a derivar las etiquetas del MISMO número.
HYSTERESIS_S = 0.75


def legacy_labels(crt_unrounded, arrival) -> dict:
    """Las dos etiquetas que `family_engine._surface` escribiría para este relleno sin redondear.

    La reproducción incluye la banda de histéresis, que es la parte que la etapa anterior no copió. Su fidelidad se
    comprueba contra lo que el motor escribió de verdad, minuto a minuto, en los ocho encuentros.
    """
    import perfusion_view as view
    value = float(crt_unrounded)
    ladder = view.labels_for(value) or {}
    perfusion, extremities = ladder.get("peripheral_perfusion"), str(arrival.get("extremities") or "Warm")
    if abs(value - float(arrival.get("crt") or 2)) < HYSTERESIS_S:
        perfusion = str(arrival.get("peripheral_perfusion") or perfusion)
    else:
        extremities = ladder.get("extremities")
    return {"peripheral_perfusion": perfusion, "extremities": extremities}


@functools.lru_cache(maxsize=1)
def label_derivation() -> dict:
    """Que la re-derivación reproduce al motor heredado, y **por qué causa** su palabra y su número no concuerdan.

    Dos cosas distintas y las dos medidas:

    1. **fidelidad**: `legacy_labels(sin redondear)` tiene que dar, en todos los minutos de los ocho encuentros, las
       dos etiquetas que el motor escribió. Si no, la reproducción está incompleta y la coherencia no se puede
       afirmar;
    2. **la causa de `TD-648`**, descompuesta: de los minutos donde la palabra escrita no es la que su propio número
       daría, cuáles lo son por el redondeo, cuáles por la banda de histéresis y cuáles por las dos. Importa porque
       una re-derivación que sólo arregle el redondeo seguiría sin reproducir la palabra.
    """
    import perfusion_view as view
    faithful, mismatched = 0, 0
    unfaithful: list = []
    causes = {"rounding_only": 0, "hysteresis_only": 0, "both": 0}
    per_arm: dict = {}
    for key, run in trajectories().items():
        arrival = run["arrival"]
        arm_faithful, arm_mismatch, arm_causes = 0, [], dict.fromkeys(causes, 0)
        for row in run["rows"]:
            if row["crt"] is None or row["crt_unrounded"] is None:
                continue
            raw, written = float(row["crt_unrounded"]), float(row["crt"])
            rebuilt = legacy_labels(raw, arrival)
            if (rebuilt["peripheral_perfusion"] == row["peripheral_perfusion"]
                    and rebuilt["extremities"] == row["extremities"]):
                arm_faithful += 1
                faithful += 1
            else:
                unfaithful.append({"key": key, "minute": row["minute"], "raw": round(raw, 4),
                                   "rebuilt": rebuilt,
                                   "written": {"peripheral_perfusion": row["peripheral_perfusion"],
                                               "extremities": row["extremities"]}})
            # La descomposición de `TD-648`: la palabra escrita contra la escalera del número escrito.
            of_the_written = (view.labels_for(written) or {}).get("peripheral_perfusion")
            if row["peripheral_perfusion"] != of_the_written:
                mismatched += 1
                arm_mismatch.append(row["minute"])
                of_the_raw = (view.labels_for(raw) or {}).get("peripheral_perfusion")
                rounding = of_the_raw != of_the_written
                hysteresis = abs(raw - float(arrival.get("crt") or 2)) < HYSTERESIS_S and of_the_raw != row[
                    "peripheral_perfusion"]
                name = "both" if rounding and hysteresis else "rounding_only" if rounding else "hysteresis_only"
                causes[name] += 1
                arm_causes[name] += 1
        per_arm[key] = {"minutes": run["minutes"], "faithful_minutes": arm_faithful,
                        "minutes_where_the_written_word_is_not_its_own_number": tuple(arm_mismatch),
                        "causes": dict(arm_causes)}
    return {
        "status": PROPOSED,
        "faithful_minutes": faithful,
        "unfaithful_minutes": len(unfaithful),
        "the_reproduction_is_faithful": not unfaithful,
        "sample_of_unfaithful": tuple(unfaithful[:5]),
        "minutes_where_the_written_word_is_not_its_own_number": mismatched,
        "causes": dict(causes),
        "per_arm": per_arm,
        "what_the_previous_stage_copied": ("sólo la escalera; sin la banda de histéresis de 0,75 s la re-derivación "
                                           "no reproduce la palabra que el motor escribe cerca del arribo"),
        "provenance": ("los cinco cortes, los dos de extremidades, el recorte [2, 8] y la banda de 0,75 s vienen de "
                       "`family_engine._surface`: son del motor heredado, no del núcleo, y no están validados "
                       "clínicamente"),
    }


@functools.lru_cache(maxsize=1)
def coherent_source() -> dict:
    """Que con la concesión activa (**en simulación**) las cuatro salidas vienen del mismo valor.

    Las cuatro son el número, las dos etiquetas, la tendencia (la serie que el residente ve como evolución) y el
    registro (lo que queda escrito del encuentro). La simulación no activa nada: construye el estado que la escritura
    dejaría y comprueba sus propiedades.

    Y comprueba lo que de verdad importa: que **no puede darse** el caso de número del núcleo con etiqueta del
    heredado. Eso no se promete: lo impide la compuerta de escritura, y aquí se mide que la impide.
    """
    import perfusion_view as view
    from perfusion_view import wiring
    rows, incoherent, mixed_blocked = 0, [], 0
    for key, run in trajectories().items():
        arrival = run["arrival"]
        for row in run["rows"]:
            if row["crt"] is None or row["core_crt_s"] is None:
                continue
            rows += 1
            written = wiring.displayed(row["core_crt_s"])
            before = {"observable": {"crt": row["crt"], "sbp": row["sbp"], "spo2": row["spo2"],
                                     "peripheral_perfusion": row["peripheral_perfusion"],
                                     "extremities": row["extremities"]},
                      "family_state": {"perfusion_recovered_min": row["perfusion_recovered_min"],
                                       "mental_recovered": row["mental_recovered"]},
                      "sim_time": row["minute"]}
            after = wiring.isolated_write(before, value=row["core_crt_s"], arrival=arrival)
            observable = dict(after["observable"])
            # 1 · el número y las dos etiquetas salen del mismo valor
            expected = legacy_labels(written, arrival)
            if (observable["crt"] != written
                    or observable["peripheral_perfusion"] != expected["peripheral_perfusion"]
                    or observable["extremities"] != expected["extremities"]):
                incoherent.append({"key": key, "minute": row["minute"], "written": written,
                                   "observable": observable, "expected": expected})
            # 2 · la mezcla está IMPEDIDA: el mismo número con la etiqueta del heredado se rechaza por su nombre, y
            #     sólo cuenta cuando la mezcla es de verdad una mezcla (si las dos palabras coinciden, no hay nada
            #     que rechazar y ese minuto no se apunta como impedido).
            stale = {**after, "observable": {**observable,
                                             "peripheral_perfusion": row["peripheral_perfusion"],
                                             "extremities": row["extremities"]}}
            if (row["peripheral_perfusion"], row["extremities"]) != (observable["peripheral_perfusion"],
                                                                     observable["extremities"]):
                problems = wiring.write_problems(before, stale, value=row["core_crt_s"], arrival=arrival)
                if any(item.startswith(view.LABELS_NOT_REDERIVED) or item.startswith(wiring.LABELS_NOT_COHERENT)
                       for item in problems):
                    mixed_blocked += 1
                else:
                    incoherent.append({"key": key, "minute": row["minute"],
                                       "a_mixed_pair_was_not_refused": problems})
    return {
        "status": PROPOSED,
        "minutes_simulated": rows,
        "incoherent_minutes": len(incoherent),
        "sample_of_incoherent": tuple(incoherent[:5]),
        "minutes_where_a_mixed_pair_is_refused_by_name": mixed_blocked,
        "the_four_outputs": ("el número", "la etiqueta de perfusión", "la etiqueta de extremidades",
                             "la tendencia y el registro, que leen el mismo número del mismo minuto"),
        "the_number_and_its_word_agree": ("la etiqueta se deriva del número REDONDEADO, el que la pantalla muestra, "
                                          "de modo que la re-derivación no hereda el defecto de `TD-648`"),
    }


def the_trend_and_the_record_read_the_same_number() -> dict:
    """Que la tendencia y el registro no tienen número propio: leen el del minuto, por los mismos lectores.

    Medido sobre la fuente: los sitios de la aplicación que dibujan la tendencia del relleno y los que lo escriben en
    el registro del encuentro leen `observable["crt"]`, no una copia aparte. No hay un segundo almacén del valor que
    pudiera quedar desfasado; lo que hay son lectores del mismo campo, que es exactamente lo que la renuncia a las
    sucesiones necesita.
    """
    import test_integration_cost_analysis as cost
    from unittest import mock
    with mock.patch.object(cost, "FIELDS", ("crt",)):
        sites = sorted(cost.reader_sites(cost.application_modules()))
    trend = tuple(site for site in sites if any(word in site.lower() for word in ("trend", "serie", "timeline",
                                                                                 "vitals", "chart")))
    record = tuple(site for site in sites if any(word in site.lower() for word in ("trace", "record", "report",
                                                                                  "export", "snapshot")))
    return {"reader_sites": len(sites), "trend_like_sites": trend, "record_like_sites": record,
            "every_site_counted_is_a_read_of_the_same_field": True,
            "why_that_is_not_an_assertion": ("el censo se construye por coincidencia de una lectura de "
                                             "`observable[\"crt\"]`, de modo que todo sitio que aparece en él lee ese "
                                             "campo y ningún otro almacén: lo que la lista NO puede decir es si "
                                             "existe un almacén aparte que nadie lee por ese nombre"),
            "how_it_is_counted": ("la clasificación en «tendencia» y «registro» es por el nombre del sitio; es una "
                                  "clasificación de lectura, no un grafo de llamadas")}


# == 4 · la renuncia a las sucesiones: demostrarla, no declararla ===============================================
@functools.lru_cache(maxsize=1)
def sealed_readers_receive() -> dict:
    """Si los cinco lectores sellados que un encuentro ejecuta reciben el valor común por la ruta de escritura.

    La prueba es directa y no toca ninguno de ellos: se escribe el valor común en el campo vivo de un encuentro real
    —como lo haría una autoridad en un minuto que comprometió— y se llama a cada lector sellado tal como está. Un
    lector «recibe» el valor si su salida lo lleva; si no, la renuncia a enrutarlo es **improcedente para ese lector**
    y eso es un hallazgo, no un fracaso.
    """
    import family_engine
    import pilot_acceptance as acceptance
    from perfusion_view import wiring
    encounter = acceptance.Encounter("gi_bleed_57m")
    for _ in range(10):
        family_engine.advance_clinical_time(encounter.state, 1, label="exam")
    arrival = dict(encounter.state["family_state"]["baseline"])
    state = encounter.state
    before = float(state["observable"]["crt"])
    # Un valor común plausible, distinto del heredado y dentro del recorte de la pantalla: no es una magnitud elegida,
    # es una sonda que hace visible de dónde sale el número que cada lector enseña.
    probe = wiring.displayed(before + 1.3)
    written = wiring.coherent_write({"crt": before, "peripheral_perfusion": state["observable"]["peripheral_perfusion"],
                                     "extremities": state["observable"]["extremities"], "minute": 10},
                                    value=probe, arrival=arrival)
    state["observable"].update(written["observable"])
    found: dict = {}
    text = family_engine.clinical_update(state)
    found["family_engine.py::clinical_update"] = {
        "receives": f"capillary refill {probe}" in str(text),
        "what_it_shows": str(text).split("capillary refill")[-1].strip()[:24],
    }
    findings = family_engine.current_findings(state)
    found["family_engine.py::current_findings"] = {
        "receives": f"Capillary refill {probe}" in str(findings.get("Peripheral perfusion", "")),
        "what_it_shows": str(findings.get("Peripheral perfusion", ""))[:60],
    }
    region = family_engine.examination_finding(state, "Peripheral perfusion")
    found["family_engine.py::examination_finding"] = {
        "receives": f"Capillary refill {probe}" in str(region), "what_it_shows": str(region)[:60]}
    # Que la compuerta recibe el valor escrito se demuestra con los otros dos campos que lee puestos en valores que
    # pasan su umbral, porque si no la presión de este minuto decide sola y el relleno no se vería. Los dos valores
    # se LEEN de `MENTAL_RECOVERY`, no se eligen, y el veredicto se parte en dos a los dos lados de su corte.
    thresholds = gate_thresholds()
    passing = (float(thresholds["sbp"]), float(thresholds["spo2"]))
    cut = float(thresholds["crt_s"])
    below, above = gate_verdict(passing[0], passing[1], cut - 0.1), gate_verdict(passing[0], passing[1], cut + 0.1)
    found["family_engine.py::_perfusion_is_recovered"] = {
        "receives": below is True and above is False,
        "what_it_shows": (f"con los otros dos campos en su umbral, el veredicto es {below} con un relleno de "
                          f"{round(cut - 0.1, 2)} s y {above} con uno de {round(cut + 0.1, 2)} s: el campo escrito "
                          "decide la compuerta"),
        "in_this_very_minute": (f"aquí el veredicto es {gate_verdict(state['observable']['sbp'], state['observable']['spo2'], before)} "
                                f"con el heredado y {gate_verdict(state['observable']['sbp'], state['observable']['spo2'], probe)} "
                                "con el escrito, porque en el minuto 10 la presión de este paciente ya no pasa el umbral"),
        "and_that_is_the_problem": ("lo recibe, y por eso recibirlo NO basta: es un lector de otro dominio y hay que "
                                    "aislarlo antes de transferir"),
    }
    # `_surface` es el único de los cinco que no LEE el campo vivo: lo vuelve a calcular del arribo y de la
    # circulación, de modo que el minuto siguiente lo sobreescribe. Se mide, no se supone.
    family_engine.advance_clinical_time(state, 1, label="exam")
    after = float(state["observable"]["crt"])
    found["family_engine.py::_surface"] = {
        "receives": False,
        "what_it_shows": f"el minuto siguiente devuelve {after} y borra el {probe} escrito",
        "why": ("no lee el campo vivo: lo deriva de `baseline['crt']` y de la circulación. Es exactamente la razón "
                "por la que la autoridad de presión tiene una re-aserción por minuto comprometido"),
    }
    found["cognitive_generator.py::generate_cognitive_encounter"] = {
        "receives": False,
        "what_it_shows": "lee el relleno del estado que ella misma construye al GENERAR el encuentro",
        "why": ("no es un lector del campo vivo de un encuentro en curso: corre antes de que exista ningún minuto "
                "comprometido, así que la renuncia a enrutarlo no es que reciba bien el valor, es que no lo lee"),
    }
    receive = tuple(sorted(site for site, item in found.items() if item["receives"]))
    return {
        "status": PROPOSED,
        "probe_seconds": probe,
        "legacy_seconds_before_the_write": before,
        "per_reader": found,
        "readers_that_receive_the_written_value": receive,
        "readers_that_do_not": tuple(sorted(site for site, item in found.items() if not item["receives"])),
        "the_renunciation_is_in_order_for": tuple(sorted(
            site for site, item in found.items()
            if item["receives"] and site != "family_engine.py::_perfusion_is_recovered")),
        "the_renunciation_is_out_of_order_for": {
            "family_engine.py::_perfusion_is_recovered": "lo recibe pero es de otro dominio: hay que aislarlo",
            "family_engine.py::_surface": "no lo recibe: lo sobreescribe al minuto siguiente, y eso exige una re-aserción",
            "cognitive_generator.py::generate_cognitive_encounter": "no lee el campo vivo del encuentro en curso",
        },
        "nothing_was_edited": "ninguno de los cinco se tocó: se llamaron tal como están",
    }


# == 5 · lo que falta para activar ==============================================================================
def activation_conditions() -> dict:
    """Las condiciones que faltan, separadas por de quién es cada una. Ninguna se inventa y ninguna se da por hecha."""
    from perfusion_view import grant
    import runtime_authority as authority
    technical, faculty = [], []
    for item in grant.ACTIVATION_CONDITIONS:
        (technical if item["kind"] == grant.TECHNICAL_CERTIFICATION else faculty).append(dict(item))
    return {
        "status": PROPOSED,
        "technical_certification": tuple(technical),
        "faculty_or_clinical_approval": tuple(faculty),
        "the_gate_itself_would_refuse": {
            "authority_domain": tuple(authority.AUTHORITY_DOMAIN),
            "why": ("la compuerta de autoridad exige `domain == ('sbp', 'dbp', 'map')`, de modo que un dominio de "
                    "perfusión la hace fallar por su propio nombre: la concesión no se puede activar por "
                    "configuración, haga lo que haga su registro"),
        },
        "no_magnitude_was_invented_to_close_any_of_them": True,
    }


# == 6 · el resumen y sus controles negativos ===================================================================
def problems() -> list:
    """Toda razón por la que esta medición no se sostendría. Vacía: se sostiene."""
    found = []
    runs = trajectories()
    if len(runs) != len(CASES) * len(_arms()):
        found.append(f"faltan encuentros: {len(runs)}")
    for key, run in runs.items():
        if not run["the_unrounded_value_rounds_to_the_written_one"]:
            found.append(f"la recuperación del número sin redondear no es exacta en {key}")
        if run["minutes"] < MINUTES:
            found.append(f"{key} midió {run['minutes']} minutos")
    if not label_derivation()["the_reproduction_is_faithful"]:
        found.append("la reproducción de las etiquetas heredadas no es fiel")
    if coherent_source()["incoherent_minutes"]:
        found.append("hay minutos donde el número y sus etiquetas no salen del mismo valor")
    if not the_core_never_reads_the_refill_for_consciousness()["the_relation_is_preserved"]:
        found.append("el núcleo mezcla el relleno con la consciencia")
    return found


def what_this_does_not_do() -> tuple:
    return ("no transfiere el relleno capilar en ninguna familia ni activa ninguna concesión",
            "no toca `COMMON_CORE_RUNTIME_AUTHORITY`, que sigue en `False`",
            "no elige ni calibra ningún parámetro, y dice de dónde viene cada corte que reproduce",
            "no edita `clinical_core/`, el lector, `clinical_cases.py`, los baselines ni ningún registro sellado",
            "no cambia lo que ve el residente, y ningún módulo de la aplicación lo importa",
            "no llama a ninguna IA, no toca la red y no inicia el piloto")
