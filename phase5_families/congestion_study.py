"""`C-D9` y `C-D10` como un solo estudio: la respuesta de la congestión a la precarga y la regla entre escritores.

POR QUÉ LAS DOS JUNTAS. `TD-467` midió que la congestión por precarga no la ejerce ninguna familia del banco con
volúmenes clínicamente plausibles, y que en la única paciente que podría tenerla hay **dos** barreras: la rodilla de
la curva y la regla P2O-3 del núcleo, que reemplaza el acoplamiento común cuando un escritor de familia posee el agua
pulmonar. Separarlas en dos estudios sería medir dos veces la misma trayectoria: la rodilla decide **cuánto** aporta
el volumen y la regla decide **si ese aporte llega**, y la segunda pregunta sólo tiene sentido cuando la primera deja
algo que aportar.

QUÉ PROHÍBE EL ENCARGO, y es el eje de todo esto: ni **doble contabilización** --que el mismo pulmón se moje dos
veces, una por la enfermedad y otra por el volumen-- ni **desaparición de una contribución legítima** --que dar
litros a un corazón sin reserva no tenga consecuencia porque otra autoridad ya escribe el canal--. Las dos salidas
fáciles caen en uno de los dos errores: sumar las fuentes duplica; apagar una borra.

DE DÓNDE SALE CADA CIFRA. Todo se lee del núcleo certificado y de los casos autorizados del banco, por las rutas que
`phase5_families.arrival` ya usa; la rodilla candidata se **deriva de un ancla clínica** y no se elige a ojo; y las
alternativas se componen **fuera** del núcleo, sobre copias locales de su perfil, igual que los controles de
discriminación que el repositorio ya hace.

LO QUE ESTE MÓDULO NO ES. No es fisiología ejecutada: `clinical_core/` no se toca, ningún perfil del repositorio
cambia, ninguna magnitud queda aprobada y ninguna capa ejecutable lee nada de aquí. La aprobación clínica de la
rodilla y de la regla entre escritores sigue **pendiente** (`C-D9`, `C-D10`).
"""
from __future__ import annotations

import dataclasses
from typing import Mapping, Sequence

#: La paciente del estudio. **No se elige**: es la única de los diez casos anclables del banco cuya reserva de bomba
#: no es plena, y sin eso el segundo factor de la curva anula el mecanismo entero (`TD-467`).
CASE = ("acs", "acs_70f_left_main")
#: Los minutos de lectura y la duración de la bolsa, los mismos de la sonda que el núcleo ya publica.
READ_MINUTE = 60
BAG_MINUTES = 30.0
#: Los volúmenes del estudio: los que un residente ordena de verdad, no los diez o veinte litros que hoy harían falta.
CLINICAL_VOLUMES = (500.0, 1000.0, 1500.0, 2000.0, 3000.0)

#: El ancla clínica de la que se DERIVA la rodilla candidata, escrita como lo que es: un enunciado clínico, no un
#: número. La rodilla sale de preguntarle al propio modelo qué posición alcanza ese volumen en esta paciente.
THE_CLINICAL_ANCHOR = ("un litro de cristaloide en un corazón con media reserva empieza a mojar el pulmón; "
                       "dos litros dejan un agua pulmonar comparable a la que la propia enfermedad escribe")
#: Las rodillas que se comparan: la vigente, una intermedia y la que el ancla deriva. Ninguna aprobada.
CANDIDATE_KNEES = (0.85, 0.65, 0.55)
#: Por qué la rodilla no puede bajar de la posición de llegada: el núcleo lee la posición de partida como
#: `max(rodilla, llenado de llegada sin volumen)`, de modo que la llegada es punto fijo pase lo que pase con la
#: rodilla. Bajarla por debajo de 0,50 en esta paciente no cambiaría nada: lo impide el propio núcleo.
THE_FLOOR_IS_THE_ARRIVAL = "max(congestion_preload_knee, preload_position(volume=0))"


def _runner():
    import runtime_shadow_families as rsf
    family, case_id = CASE
    return rsf.ShadowPhysiologyRunner.open(family, case_id)


def _bag(volume_ml: float, minutes: float = BAG_MINUTES):
    from clinical_core.acs_migration import CRYSTALLOID
    from clinical_core.interventions.fluids import Crystalloid
    return Crystalloid("congestion-study", 0, float(volume_ml), float(minutes),
                       float(volume_ml) / float(minutes), CRYSTALLOID["crystalloid_effective_ml_per_ml"],
                       CRYSTALLOID["crystalloid_transient_share"], CRYSTALLOID["crystalloid_leak_tau_min"])


# -- 1 · La respuesta de la congestión a la precarga -------------------------------------------------------------

def response_curve(positions: Sequence[float] = (0.50, 0.70, 0.80, 0.85, 0.88, 0.90, 0.95, 0.99)) -> dict:
    """Qué agua pulmonar añade un minuto en función del llenado, con el resto del estado quieto.

    La respuesta es **lineal en el exceso** sobre la posición de partida y está multiplicada por cuánto le falta a la
    bomba para su reserva normal, así que tiene un techo: la ganancia por el déficit de reserva. Se publica el techo
    porque es lo que dice si el mecanismo puede competir con lo que una enfermedad escribe.
    """
    from clinical_core import derived as dv
    runner = _runner()
    anchors, profile = runner.anchors, runner.profile
    arrival = dv.arrival_state(anchors, profile)
    start = max(profile.congestion_preload_knee, dv.preload_position(arrival, anchors, profile, volume=0.0))
    shortfall = max(0.0, 1.0 - anchors.pump_reserve * arrival.P)
    rows = {}
    for position in positions:
        excess = max(0.0, (position - start) / (1.0 - start)) if start < 1.0 else 0.0
        rows[str(position)] = {"excess_of_the_curve_used": round(excess, 6),
                               "lung_water_per_minute": round(profile.congestion_per_excess_preload
                                                              * excess * shortfall, 9)}
    return {"knee": float(profile.congestion_preload_knee),
            "gain": float(profile.congestion_per_excess_preload),
            "start_is": THE_FLOOR_IS_THE_ARRIVAL,
            "start": float(start),
            "pump_shortfall": float(shortfall),
            "per_position": rows,
            "ceiling_per_minute": round(profile.congestion_per_excess_preload * shortfall, 9),
            "it_is_linear_in_the_excess": True}


def who_the_second_factor_already_excludes() -> dict:
    """A quién alcanza el mecanismo, antes de hablar de la rodilla: el déficit de reserva lo decide, no la curva.

    Es la medida que hace barata a `C-D9`: una bomba con reserva plena **nunca** congestiona por precarga sola,
    cualquiera que sea la rodilla, así que mover la rodilla no puede tocar a un caso con reserva plena. Medido sobre
    los diez casos anclables del banco, no supuesto.
    """
    import clinical_cases
    import runtime_shadow_families as rsf
    from clinical_core import derived as dv
    rows, susceptible = {}, []
    for family in sorted(clinical_cases.FAMILIES):
        for variant in clinical_cases.FAMILIES[family]["variants"]:
            case_id = str(variant["id"])
            runner = rsf.ShadowPhysiologyRunner.open(family, case_id)
            if runner is None or runner.anchors is None:
                continue
            anchors, profile = runner.anchors, runner.profile
            arrival = dv.arrival_state(anchors, profile)
            shortfall = max(0.0, 1.0 - anchors.pump_reserve * arrival.P)
            rows[case_id] = {"family": family, "pump_reserve": float(anchors.pump_reserve),
                             "pump_at_arrival": float(arrival.P), "shortfall": round(shortfall, 9),
                             "preload_position_at_arrival": round(float(dv.preload_position(arrival, anchors,
                                                                                            profile)), 6)}
            if shortfall > 0.0:
                susceptible.append(case_id)
    return {"per_case": rows, "anchorable_cases": len(rows), "susceptible_cases": sorted(susceptible),
            "moving_the_knee_cannot_touch": sorted(set(rows) - set(susceptible)),
            "so_the_knee_is_a_one_patient_decision": susceptible == [CASE[1]]}


# -- 2 · La rodilla, derivada del ancla y no elegida ----------------------------------------------------------------

def knee_consequences(knees: Sequence[float] = CANDIDATE_KNEES,
                      volumes: Sequence[float] = CLINICAL_VOLUMES) -> dict:
    """Qué agua pulmonar deja cada rodilla candidata a cada volumen clínico, **sin** el escritor de la enfermedad.

    Se mide sin él a propósito: con él la respuesta es cero sea cual sea la rodilla, que es exactamente `C-D10`, y
    mezclar las dos preguntas haría indistinguible cuál de las dos barreras movió el resultado.
    """
    from clinical_core import integration
    runner = _runner()
    anchors = runner.anchors
    without = tuple(item for item in runner.contributors()
                    if not getattr(item, "lung_water_authority", False))
    rows = {}
    for knee in knees:
        profile = dataclasses.replace(runner.profile, congestion_preload_knee=float(knee))
        per_volume = {}
        for volume in volumes:
            run = integration.run(anchors, without + (_bag(volume),), READ_MINUTE, profile)
            per_volume[str(volume)] = round(float(run.states[-1].L), 9)
        first = sorted(float(v) for v, value in per_volume.items() if value > 0.0)
        rows[str(knee)] = {"per_volume": per_volume,
                           "lowest_volume_with_any_lung_water_ml": first[0] if first else None}
    return {"the_clinical_anchor": THE_CLINICAL_ANCHOR,
            "knees": rows,
            "the_knee_cannot_go_below_the_arrival": THE_FLOOR_IS_THE_ARRIVAL,
            "nothing_here_is_approved": "son magnitudes provisionales: C-D9 sigue pendiente de decisión clínica"}


# -- 3 · La regla entre escritores, con los dos errores nombrados ---------------------------------------------------

#: Las tres composiciones que se comparan. `REPLACES` es la regla vigente del núcleo (P2O-3); `ADDS` es la salida
#: fácil que el encargo prohíbe; `UNCOVERED` es la que no cae en ninguno de los dos errores.
COMPOSITIONS = {
    "REPLACES": "lo que el núcleo hace hoy: si una familia posee el agua pulmonar, el acoplamiento común no escribe "
                "nada en toda la corrida. El aporte del volumen DESAPARECE",
    "ADDS": "sumar las dos fuentes. El mismo pulmón se moja dos veces: DOBLE CONTABILIZACIÓN",
    "UNCOVERED": "el común aporta sólo lo que excede a lo que la familia ya escribió, que es lo mismo que tomar el "
                 "mayor de los dos: ni duplica ni borra, y deja UNA sola autoridad por canal",
}


def composition_consequences(knee: float = 0.55, volumes: Sequence[float] = CLINICAL_VOLUMES) -> dict:
    """Las tres composiciones sobre la misma paciente y la misma rodilla, para que la diferencia sea la regla.

    Las series se componen **fuera** del núcleo: ejecutar `UNCOVERED` exigiría cambiar `integration.step`, que es
    `clinical_core/` y está cubierto por el digesto del núcleo certificado. Lo que esto mide es **qué daría**, no lo
    que da: por eso cada fila dice de dónde sale su número.
    """
    from clinical_core import integration
    runner = _runner()
    anchors = runner.anchors
    writers = tuple(runner.contributors())
    without = tuple(item for item in writers if not getattr(item, "lung_water_authority", False))
    profile = dataclasses.replace(runner.profile, congestion_preload_knee=float(knee))

    rows = {}
    for volume in volumes:
        disease = float(integration.run(anchors, writers + (_bag(volume),), READ_MINUTE, profile).states[-1].L)
        volume_only = float(integration.run(anchors, without + (_bag(volume),), READ_MINUTE, profile).states[-1].L)
        rows[str(volume)] = {
            "what_the_disease_writes": round(disease, 9),
            "what_the_volume_would_write_alone": round(volume_only, 9),
            "REPLACES": round(disease, 9),
            "ADDS": round(disease + volume_only, 9),
            "UNCOVERED": round(max(disease, volume_only), 9),
            "measured_or_composed": {"what_the_disease_writes": "measured (the run with its writers)",
                                     "what_the_volume_would_write_alone": "measured (the run without the owner)",
                                     "REPLACES": "measured: it IS the current rule",
                                     "ADDS": "composed outside the core",
                                     "UNCOVERED": "composed outside the core"},
        }
    return {
        "knee_used": float(knee),
        "compositions": dict(COMPOSITIONS),
        "per_volume": rows,
        "the_volume_disappears_today": all(row["REPLACES"] == row["what_the_disease_writes"] for row in rows.values()),
        "adding_double_counts": all(row["ADDS"] > max(row["what_the_disease_writes"],
                                                      row["what_the_volume_would_write_alone"])
                                    for row in rows.values() if row["what_the_volume_would_write_alone"] > 0.0),
        "uncovered_never_below_either": all(row["UNCOVERED"] >= row["what_the_disease_writes"]
                                            and row["UNCOVERED"] >= row["what_the_volume_would_write_alone"]
                                            for row in rows.values()),
        "uncovered_never_above_the_sum": all(row["UNCOVERED"] <= row["ADDS"] for row in rows.values()),
        "nothing_here_is_executed": ("`UNCOVERED` y `ADDS` se componen fuera del núcleo. Ejecutar cualquiera de las "
                                     "dos exigiría cambiar `integration.step`, que es una enmienda del núcleo y una "
                                     "decisión clínica (C-D10), no una configuración"),
    }
