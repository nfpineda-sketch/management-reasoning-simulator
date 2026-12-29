"""La SÉPTIMA familia, medida: por qué no la hay, y qué ocupa su lugar.

POR QUÉ ESTE MÓDULO EXISTE. El mandato pone la prioridad de las cinco primeras familias por nombre y deja las
siguientes «según dependencias». `sixth_census` midió esa dependencia y eligió la sexta por **cuántos acoplamientos
comunes estrena**. Este módulo aplica **la misma regla** con las seis ya migradas, y la respuesta que sale de la
medición es que **no hay séptima familia** por ese criterio: los dos acoplamientos que siguen sin estreno no son
entradas de ninguna familia. Lo que queda en su lugar es una pregunta distinta y medible -- **hasta dónde alcanza la
congestión por precarga con los pacientes que el banco sí autoriza** -- y este módulo la contesta con cifras.

LO QUE MIDE, en tres planos que no se mezclan:

1. **la regla de la séptima**, reutilizada de `sixth_census` y no reescrita, con las seis migradas en vez de cinco;
2. **el alcance de `preload_congestion`** en tres escenarios: el paciente real con sus escritores, el mismo paciente
   sin el dueño del agua pulmonar (el control negativo que separa la regla «nunca los dos» de la rodilla), y la
   sonda sintética que el propio núcleo ya publica (`clinical_core.acs_migration.fluid`);
3. **un defecto de medición declarado**: la clave `congestion_visible` de ese informe publicado es `L_con >= L_sin`
   con ambos en cero, de modo que vale `True` exactamente igual cuando nunca hay congestión.

LO QUE NO HACE. No abre ninguna familia, no escribe ningún adaptador, no toca `clinical_core/`, no elige ninguna
magnitud y no corrige ningún registro sellado. La rodilla, la ganancia de la congestión y el volumen que la sala
permite ordenar son **decisiones clínicas**, y este módulo sólo dice dónde están hoy y qué se alcanza con ellas.
"""
from __future__ import annotations

from typing import Mapping, Sequence

from . import sixth_census as sc

#: Las SEIS familias que los ciclos anteriores consolidaron sobre el núcleo común, en el orden del mandato. Es
#: `sixth_census.MIGRATED` más la que ese censo eligió: se **deriva** de allí, para que no puedan discrepar.
MIGRATED = sc.MIGRATED + (sc.CHOSEN,)
#: Por qué la sexta ya está hecha. Las cinco anteriores traen su motivo de `sixth_census.MIGRATED_BECAUSE`.
MIGRATED_BECAUSE = {**sc.MIGRATED_BECAUSE,
                    sc.CHOSEN: "prioridad 6, elegida midiendo: estrena tres acoplamientos comunes frente a uno de "
                               "las otras candidatas (phase5_families/febrile_infection.py)"}

#: Los tres acoplamientos que la sexta familia estrenó, **medidos** por su propia prueba de estreno y no supuestos
#: aquí: el estreno es que el núcleo nombre la fuente en el registro del minuto, y eso lo comprueba
#: `test_phase5_sixth_family.py` serie B sobre `febrile_infection.the_premiere`.
PREMIERED_BY_THE_SIXTH = ("oxygen_demand", "respiratory_distress", "systemic_stress")
#: De dónde sale esa medición, citada con su ruta como exige la regla de eficiencia: repetirla es correr la familia.
PREMIERED_BY_THE_SIXTH_SOURCE = ("test_phase5_sixth_family.py::test_b1_el_estreno_lo_firma_el_nucleo "
                                 "(phase5_families.febrile_infection.the_premiere)")


def still_without_a_premiere() -> dict:
    """Qué acoplamientos comunes siguen sin estrenar HOY, tras la quinta familia y tras la sexta.

    Parte de `sixth_census.never_fired`, que ya descuenta el que estrenó la quinta, y le descuenta los tres de la
    sexta. Se comprueba en los dos sentidos: un nombre que el núcleo ya no declare, y un nombre de
    `PREMIERED_BY_THE_SIXTH` que no estuviera en la lista de la que se descuenta, se **dicen** en vez de arrastrarse.
    """
    before = sc.never_fired()
    pending = tuple(name for name in before["without_a_premiere_today"]
                    if name not in PREMIERED_BY_THE_SIXTH)
    not_in_the_list = tuple(name for name in PREMIERED_BY_THE_SIXTH
                            if name not in before["without_a_premiere_today"])
    return {"before_the_sixth": tuple(before["without_a_premiere_today"]),
            "premiered_by_the_fifth": before["premiered_by_the_fifth_family"],
            "premiered_by_the_sixth": PREMIERED_BY_THE_SIXTH,
            "premiered_by_the_sixth_measured_at": PREMIERED_BY_THE_SIXTH_SOURCE,
            "without_a_premiere_today": pending,
            "names_the_core_no_longer_declares": before["cited_names_the_core_no_longer_declares"],
            "names_claimed_premiered_that_were_not_pending": not_in_the_list}


def the_seventh() -> dict:
    """La regla de `sixth_census.RULE` aplicada con las SEIS migradas, y el descarte de cada familia con su cifra.

    Es la misma regla, en el mismo orden y leyendo las mismas filas del banco: lo único que cambia es qué cuenta
    como ya migrada y qué acoplamientos siguen sin estreno. Por eso el resultado es comparable con el de la sexta.
    """
    import clinical_cases
    pending = set(still_without_a_premiere()["without_a_premiere_today"])
    candidates, rejected = [], {}
    for family in sorted(clinical_cases.FAMILIES):
        if family in MIGRATED:
            rejected[family] = {"why": "YA_MIGRADA", "detail": MIGRATED_BECAUSE.get(family)}
            continue
        row = sc.bank_row(family)
        if not row["anchorable_cases"]:
            rejected[family] = {"why": "NINGUN_ARRIBO_SE_ANCLA",
                                "detail": "la regla certificada no ancla ningún caso de esta familia"}
            continue
        gate = sc.gate_row(family)
        if not gate["passes"]:
            rejected[family] = {"why": "LA_COMPUERTA_DE_LA_SECUENCIA_UNICA_LA_RECHAZA",
                                "detail": f"su mejor arribo ofrece {gate['distinct_courses']} curso(s) que la sala "
                                          f"distingue de esperar, y el mínimo es {gate['minimum']}"}
            continue
        can_feed = sorted(set(sc.premieres(family, row)["premieres"]) & pending)
        if not can_feed:
            rejected[family] = {"why": "NO_ESTRENA_NINGUN_MECANISMO_COMUN",
                                "detail": "las entradas candidatas que esta familia escribe ya fueron estrenadas por "
                                          "una familia migrada; no queda ninguna sin estrenar que ella alimente"}
            continue
        candidates.append(family)
    return {"rule": list(sc.RULE),
            "still_without_a_premiere": sorted(pending),
            "candidates_in_order": candidates,
            "chosen": candidates[0] if candidates else None,
            "there_is_no_seventh_by_this_rule": not candidates,
            "rejected": rejected,
            "and_what_takes_its_place": "no una familia: el alcance de los dos acoplamientos que quedan, que no son "
                                        "entradas de ninguna familia (`preload_reach`, y el colapso, que es una "
                                        "consecuencia terminal y no una entrada)"}


# -- El alcance de la congestión por precarga, que es lo que queda en lugar de una familia --------------------------

#: El paciente del banco con el que **midió el ciclo publicado**. Cuando se declaró, era el único de los diez casos
#: anclables cuya reserva de bomba no era plena, y la congestión por precarga necesita exactamente eso
#: (`clinical_core.derived.congestion_rate`: una bomba con reserva plena nunca congestiona por precarga sola).
#:
#: *[2026-12-29, `FD-GREEN-21`: esa reserva reducida **no era del paciente**. Hasta `TD-597` el adaptador de ACS
#: devolvía una referencia fija de la Fase 2 para sus seis casos, y esa referencia lleva `pump_reserve = 0.5`
#: (`clinical_core.acs_reference.anchors()`); la coincidencia de que su `sbp = 104` es justo la de
#: `acs_70f_left_main` tapaba el defecto. Desde que el adaptador ancla desde el banco (`bank_arrival`), los seis
#: anclan el arribo que **declara su caso**, y `clinical_cases.py` no declara ninguna reserva reducida para ninguno:
#: el neutro de `runtime_arrival_state.NEUTRAL` es 1,0. El alcance de la congestión por precarga pasa de **un**
#: paciente a **ninguno**, lo cual **refuerza** la conclusión «no hay séptima familia» en vez de contradecirla.
#: Esto no se arregla eligiendo una reserva: declararla para un caso es una decisión clínica que nadie ha tomado.]*
THE_ONLY_CASE_WITH_A_REDUCED_PUMP = ("acs", "acs_70f_left_main")
#: Los minutos y la duración de la bolsa, los mismos que la sonda que el núcleo ya publica (`acs_migration.FLUID`),
#: para que las dos lecturas sean comparables. Ninguna cifra nueva.
READ_MINUTE = 60
BAG_MINUTES = 30.0


def pump_reserve_census() -> dict:
    """La reserva de bomba de cada caso anclable del banco: de dónde sale que haya un solo paciente posible."""
    import clinical_cases
    import runtime_shadow_families as rsf
    rows, unanchorable = {}, []
    for family in sorted(clinical_cases.FAMILIES):
        for variant in clinical_cases.FAMILIES[family]["variants"]:
            case_id = str(variant["id"])
            runner = rsf.ShadowPhysiologyRunner.open(family, case_id)
            if runner is None or runner.anchors is None:
                unanchorable.append((family, case_id))
                continue
            rows[case_id] = {"family": family, "pump_reserve": float(runner.anchors.pump_reserve)}
    reduced = sorted(case for case, row in rows.items() if row["pump_reserve"] < 1.0)
    # 2026-12-29 (`FD-GREEN-21`): de dónde salía la reserva reducida, MEDIDO y no supuesto. Se lee la referencia fija
    # de la Fase 2 que el adaptador de ACS devolvía antes de `TD-597` y se compara con lo que el caso ancla hoy: si la
    # referencia la trae y el caso no, la reserva era de la referencia. No se elige ninguna reserva aquí.
    from clinical_core import acs_reference
    referencia = float(acs_reference.anchors().pump_reserve)
    declarado = rows.get(THE_ONLY_CASE_WITH_A_REDUCED_PUMP[1], {})
    hoy = None if not declarado else float(declarado["pump_reserve"])
    return {"anchorable": rows, "anchorable_cases": len(rows), "unanchorable_cases": len(unanchorable),
            "with_a_reduced_pump": reduced,
            "the_declared_case_is_the_only_one": reduced == [THE_ONLY_CASE_WITH_A_REDUCED_PUMP[1]],
            "the_published_cycle_measured_with": THE_ONLY_CASE_WITH_A_REDUCED_PUMP[1],
            "its_reserve_today": hoy,
            "the_phase_2_reference_reserve": referencia,
            "the_reduced_reserve_came_from_the_reference_and_not_from_the_case": bool(
                hoy is not None and hoy >= 1.0 and referencia < 1.0),
            "preload_congestion_reaches_this_many_patients": len(reduced)}


def _bag(volume_ml: float, minutes: float = BAG_MINUTES):
    """Una bolsa de cristaloide con los parámetros del propio núcleo. Sólo el volumen cambia entre corridas."""
    from clinical_core.acs_migration import CRYSTALLOID
    from clinical_core.interventions.fluids import Crystalloid
    return Crystalloid("seventh-census-probe", 0, float(volume_ml), float(minutes),
                       float(volume_ml) / float(minutes), CRYSTALLOID["crystalloid_effective_ml_per_ml"],
                       CRYSTALLOID["crystalloid_transient_share"], CRYSTALLOID["crystalloid_leak_tau_min"])


def _run(anchors, items, profile, minutes: int = READ_MINUTE):
    """Una corrida del núcleo y lo que de ella se lee: el agua pulmonar, el llenado y la procedencia del minuto."""
    import test_mechanism_matrix_analysis as mm
    from clinical_core import derived as dv
    from clinical_core import integration
    run = integration.run(anchors, tuple(items), minutes, profile)
    writes = mm.pathway_writes(run)
    return {
        "lung_water_at_the_end": float(run.states[-1].L),
        "highest_preload_position": max(float(dv.preload_position(state, anchors, profile))
                                        for state in run.states),
        "congestion_writes": {key: round(value, 9) for key, value in writes.items()
                              if "preload_congestion" in key},
    }


def preload_reach(volumes: Sequence[float] = (500.0, 1000.0, 2000.0, 4000.0, 8000.0, 12000.0, 20000.0)) -> dict:
    """Hasta dónde llega la congestión por precarga en el único paciente del banco que puede tenerla.

    Tres escenarios, y los tres hacen falta para que la respuesta signifique algo:

    * ``with_its_writers``: el paciente tal como corre hoy. Su escritor de la enfermedad **posee** el agua pulmonar,
      así que por la regla P2O-3 del núcleo el acoplamiento común se reemplaza para toda la corrida.
    * ``without_the_lung_water_owner``: **el control negativo**, los mismos escritores menos ése. Separa «no
      congestiona porque la regla lo apaga» de «no congestiona porque no llega a la rodilla». Hace falta llevarlo a
      volúmenes altos para que distinga: hasta 8 L los dos escenarios dan lo mismo y parecería que la causa es la
      rodilla, pero quitado el dueño la congestión **sí** aparece, mientras que con él no aparece a ningún volumen.
      Las dos barreras son reales e independientes; la que manda en este paciente es el dueño del agua pulmonar.
    * ``the_core_s_own_synthetic_probe``: la sonda que el núcleo publica (`acs_migration.fluid`), con la bomba
      deprimida a mano y un llenado de partida más alto. Ahí la congestión aparece antes, y dice a qué volumen.

    `guard_stops_the_sweep` registra el punto en que el núcleo **falla cerrado**, si lo alcanza: por encima de su
    guarda de volumen circulante no hay regla decidida y el barrido no puede seguir subiendo. Con este paciente no se
    alcanza en el rango medido; la sonda sintética, que parte de un llenado más alto, sí la alcanza. Que quede vacío
    es por eso una lectura y no un olvido.
    """
    import runtime_shadow_families as rsf
    from clinical_core import derived as dv
    from clinical_core.state import UnresolvedBoundary
    family, case_id = THE_ONLY_CASE_WITH_A_REDUCED_PUMP
    runner = rsf.ShadowPhysiologyRunner.open(family, case_id)
    anchors, profile = runner.anchors, runner.profile
    writers = tuple(runner.contributors())
    owners = tuple(item for item in writers if getattr(item, "lung_water_authority", False))
    without = tuple(item for item in writers if not getattr(item, "lung_water_authority", False))
    arrival = dv.arrival_state(anchors, profile)

    scenarios, guard = {}, {}
    for label, items in (("with_its_writers", writers), ("without_the_lung_water_owner", without)):
        rows = {}
        for volume in volumes:
            try:
                rows[str(volume)] = _run(anchors, items + (_bag(volume),), profile)
            except UnresolvedBoundary as exc:
                guard[label] = {"volume_ml": float(volume), "the_core_says": str(exc)}
                break
        baseline = _run(anchors, items, profile)
        adds = sorted(float(volume) for volume, row in rows.items()
                      if row["lung_water_at_the_end"] > baseline["lung_water_at_the_end"])
        scenarios[label] = {
            "baseline_without_any_fluid": baseline,
            "per_volume": rows,
            "congests_at_any_volume": any(row["congestion_writes"] for row in rows.values()),
            "lowest_volume_that_adds_lung_water_ml": adds[0] if adds else None,
            "highest_volume_measured_ml": max((float(volume) for volume in rows), default=None),
            "lung_water_is_the_same_at_every_volume": len({round(row["lung_water_at_the_end"], 9)
                                                           for row in rows.values()}) == 1,
        }
    return {
        "case": {"family": family, "case_id": case_id, "pump_reserve": float(anchors.pump_reserve),
                 "pump_at_arrival": float(arrival.P),
                 "preload_position_at_arrival": float(dv.preload_position(arrival, anchors, profile))},
        "the_knee": float(profile.congestion_preload_knee),
        "the_gain": float(profile.congestion_per_excess_preload),
        "lung_water_owners": [item.source.key for item in owners],
        "scenarios": scenarios,
        "guard_stops_the_sweep": guard,
        "the_core_s_own_synthetic_probe": _synthetic_probe(),
    }


def _synthetic_probe(volumes: Sequence[float] = (1000.0, 2000.0, 4000.0, 6000.0, 8000.0, 12000.0)) -> dict:
    """La misma lectura sobre la sonda sintética del núcleo, donde la congestión aparece con menos volumen.

    No es otro paciente del banco: son las anclas sintéticas de `acs_migration` con la bomba deprimida a mano, que
    el propio núcleo declara como sonda (`preload_deficiency_fraction` va marcada `synthetic_probe` en sus anclas).
    Se mide aquí para poder decir **a qué volumen** se cruza la rodilla cuando nada más la bloquea.
    """
    from clinical_core import acs_migration as am
    from clinical_core import derived as dv
    from clinical_core.state import UnresolvedBoundary
    profile = am.ar.common_profile()
    anchors = am.ar.anchors()
    start = dv.arrival_state(anchors, profile).evolve(P=am.FLUID["pump_failure_P"])
    rows, guard = {}, {}
    for volume in volumes:
        try:
            states, _ = am.course((_bag(volume),), READ_MINUTE, anchors, profile, start)
        except UnresolvedBoundary as exc:
            guard = {"volume_ml": float(volume), "the_core_says": str(exc)}
            break
        rows[str(volume)] = {
            "lung_water_at_the_end": float(states[-1].L),
            "highest_preload_position": max(float(dv.preload_position(state, anchors, profile))
                                            for state in states),
        }
    lowest = sorted((float(volume) for volume, row in rows.items() if row["lung_water_at_the_end"] > 0.0))
    return {"pump_depressed_to": float(am.FLUID["pump_failure_P"]),
            "pump_reserve": float(anchors.pump_reserve),
            "per_volume": rows,
            "lowest_volume_that_adds_lung_water_ml": lowest[0] if lowest else None,
            "guard_stops_the_sweep": guard}


# -- El defecto de medición del informe publicado, declarado y no corregido -----------------------------------------

#: Dónde está escrita la clave y dónde se publica, para que la declaración sea verificable y no una opinión.
CONGESTION_VISIBLE_SITE = "clinical_core/acs_migration.py::fluid (publicada por acs_migration_report y en "
CONGESTION_VISIBLE_RECORD = "docs/revision/P2N2_acs_migration.json"


def congestion_visible_is_a_tautology() -> dict:
    """La clave `congestion_visible` de la sonda del núcleo vale `True` también cuando nunca hay congestión.

    Es `L_con >= L_sin`. En la sonda tal como está publicada los dos valen 0,0, así que la comparación se cumple por
    empate y la clave dice «visible» de una congestión que no ocurrió. Esto **no se corrige aquí**: `clinical_core/`
    está cubierto por el digesto del núcleo certificado y el registro es sellado. Se declara, con la cifra que lo
    demuestra, y la reparación es una decisión que no es de esta capa.
    """
    from clinical_core import acs_migration as am
    found = am.fluid()
    arm = found["pump_failure"]
    return {"site": CONGESTION_VISIBLE_SITE, "published_in": CONGESTION_VISIBLE_RECORD,
            "the_claim": "congestion_visible",
            "what_it_compares": "L_with >= L_without",
            "lung_water_without_fluid": float(arm["L_without"]),
            "lung_water_with_fluid": float(arm["L_with"]),
            "it_is_true": bool(found["congestion_visible"]),
            "and_there_was_no_congestion": arm["L_with"] == 0.0 and arm["L_without"] == 0.0,
            "so_it_holds_by_a_tie": (found["congestion_visible"]
                                     and arm["L_with"] == arm["L_without"] == 0.0),
            "not_repaired_here": "clinical_core/ lo cubre el digesto del núcleo certificado y el registro es "
                                 "sellado: se declara y la reparación es una decisión fuera de esta capa"}

# -- El otro acoplamiento sin estreno: por qué el colapso tampoco es una familia ------------------------------------

def collapse_reach() -> dict:
    """Por qué `collapse` no dispara: su regla está **apagada** y ningún perfil del banco la declara.

    No hace falta correr una trayectoria para contestarlo, y ésa es la respuesta: P2E-3 deja la regla del colapso en
    `None` salvo que un perfil la declare, y el núcleo exige que quien la declare declare **las dos** magnitudes a la
    vez -- el umbral de gasto y el límite de carga-- o falla cerrado. Medido sobre los diez casos anclables del banco,
    ninguno la declara, así que no hay paciente al que se pueda llevar hasta ahí sin elegir antes esas dos cifras.

    Elegirlas es una **decisión clínica**: el núcleo dice expresamente que no fija ningún umbral clínico. Por eso
    este ciclo lo mide y lo declara, y no lo enciende.
    """
    import clinical_cases
    import runtime_shadow_families as rsf
    from clinical_core.derived import DEFAULT_PROFILE
    rows, declared = {}, []
    for family in sorted(clinical_cases.FAMILIES):
        for variant in clinical_cases.FAMILIES[family]["variants"]:
            case_id = str(variant["id"])
            runner = rsf.ShadowPhysiologyRunner.open(family, case_id)
            if runner is None or runner.anchors is None:
                continue
            threshold = runner.profile.collapse_output_threshold
            limit = runner.profile.collapse_burden_limit
            rows[case_id] = {"family": family, "collapse_output_threshold": threshold,
                             "collapse_burden_limit": limit}
            if threshold is not None or limit is not None:
                declared.append(case_id)
    return {
        "the_default_profile": {"collapse_output_threshold": DEFAULT_PROFILE.collapse_output_threshold,
                                "collapse_burden_limit": DEFAULT_PROFILE.collapse_burden_limit},
        "the_rule_is_off_by_default": (DEFAULT_PROFILE.collapse_output_threshold is None
                                       and DEFAULT_PROFILE.collapse_burden_limit is None),
        "anchorable_cases": len(rows),
        "per_case": rows,
        "cases_that_declare_the_rule": declared,
        "nobody_declares_it": declared == [],
        "what_turning_it_on_would_take": ("declarar a la vez el umbral de gasto y el límite de carga: el núcleo falla "
                                          "cerrado si sólo se declara uno, y dice expresamente que no fija ningún "
                                          "umbral clínico (P2E-3). Son dos magnitudes clínicas, no una configuración"),
        "and_it_would_not_end_an_encounter": ("el estado de colapso del núcleo común es sólo estado fisiológico y no "
                                              "termina un encuentro: lo fija el charter, no esta capa"),
    }
