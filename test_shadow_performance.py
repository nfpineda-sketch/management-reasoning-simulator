"""`TD-821` · Las seis cantidades del rendimiento, separadas, y garantías que detectan una regresión real.

POR QUÉ EXISTE. La única guarda de rendimiento del doble recorrido medía **un cociente**:
`legacy_and_shadow_s / legacy_s < 4`, con su propio comentario diciendo que no hay umbral elegido y que sólo falla
un orden de magnitud patológico. `TD-820` quitó del camino de cada `Encounter` el re-parseo de `app.py`, que era
una **constante grande sumada a los dos lados** del cociente: lo empujaba hacia 1 y enmascaraba la sobrecarga real
de la sombra. Quitada la constante, el recorrido heredado bajó de ~4,4 s a ~0,24 s, el doble recorrido de ~6 s a
~1,3 s, **lo que la sombra añade casi no cambió**, y el cociente que apareció —5,38— es el primero que no está
diluido. Un cociente cuyo denominador son décimas de segundo no mide coste: mide ruido.

QUÉ HACE. Mide por separado las seis cantidades que el mandato del 2026-12-30 nombra —tiempo absoluto del motor
heredado, tiempo absoluto con el núcleo, costo incremental de la sombra, latencia percibida por turno, costo de
arranque y carga, y variabilidad entre ejecuciones— y pone las garantías sobre las cantidades que una regresión
real mueve, no sobre el cociente.

QUÉ **NO** HACE. No adopta 5,38 como límite nuevo, no restaura ninguna operación innecesaria para que el 4 vuelva
a cumplirse, y no relaja nada: la medición histórica (`legacy_s`, `legacy_and_shadow_s`, `ratio`) se sigue
calculando y publicando igual, en `runtime_shadow_evidence.battery_evidence`. Tampoco toca fisiología, autoridad,
puntuación ni lo que ve el residente: sólo mide tiempos y cuenta el trabajo hecho.

CÓMO SE DEFIENDE DEL RUIDO. Tres cosas, y se dicen las tres:
  1. **La unidad no es la corrida, es el trabajo**: milisegundos por minuto simulado y por minuto espejado, que no
     cambian porque la batería crezca o se acorte.
  2. **Se toma el MÍNIMO de varias corridas**, no la media: en una máquina compartida el ruido sólo SUMA tiempo, de
     modo que el mínimo es la estimación menos contaminada del coste verdadero. La media y el máximo se informan
     para que la dispersión se vea.
  3. **Los techos tienen holgura declarada** frente a lo medido, y cada uno dice qué regresión concreta cazaría.
     No son magnitudes clínicas ni parámetros: son techos de ingeniería sobre tiempo de máquina.
"""
from __future__ import annotations

import ast
import pathlib
import statistics
import time

import pytest

import runtime_shadow as rs
import runtime_shadow_evidence as ev

ROOT = pathlib.Path(__file__).resolve().parent
#: El caso cuyo cociente quedó por encima de 4 al quitar la constante. Se mide éste y no los dos para no pagar la
#: batería cuatro veces: lo que se defiende es el coste por unidad de trabajo, que no depende del caso.
CASE = "gi_bleed_72f"
#: Los dos turnos del encuentro canónico de este arnés, los mismos que `test_runtime_shadow_evidence` juega.
TURNS = ("Give 1 litre of normal saline over 15 minutes. Reassess in 10 minutes.",
         "Transfuse 2 units of packed red cells. Start pantoprazole 80 mg IV. Reassess in 20 minutes.")
#: Cuántas veces se repite cada medición. Tres es lo mínimo que permite ver dispersión sin pagar la batería diez
#: veces; el presupuesto de esta guarda es del orden de diez segundos.
REPEATS = 3


# == 0 · la unidad de trabajo ====================================================================================
#: POR QUÉ UNA UNIDAD. Un total en segundos sube cuando la batería crece, así que no distingue «el código se volvió
#: caro» de «el código hace más». Lo que una regresión real mueve es el coste POR UNIDAD de trabajo, y la batería
#: ofrece dos unidades que la sombra no cambia: los minutos simulados (los dos lados juegan los mismos escenarios)
#: y los minutos que la sombra espeja.
#: DÓNDE VIVE. Aquí, y no en `runtime_shadow_evidence`, a propósito: ese módulo es de la aplicación y entra en el
#: censo que mide `test_integration_cost_analysis`, de modo que agregarle una función movería un documento generado
#: cuyo desajuste es un defecto PREVIO y ajeno a este encargo. Este arnés lleva prefijo `test_` y no mueve el censo.


def work_of(runs) -> dict:
    """El trabajo que una corrida de la batería hizo: escenarios, turnos y minutos simulados."""
    return {"scenarios": len(runs),
            "turns": sum(len(turns) for _, _, turns in runs),
            "simulated_minutes": sum(int(encounter.state.get("sim_time") or 0) for _, encounter, _ in runs)}


def mirrored_minutes_of(runs) -> int:
    """Los minutos que la sombra espejó: la unidad de trabajo de lo que la sombra AÑADE."""
    total = 0
    for _, encounter, _ in runs:
        session = getattr(encounter, "shadow", None)
        if session is not None:
            total += len(session.minutes)
    return total


# == 1 · las seis cantidades, cada una por su lado ===============================================================
def _spread(values) -> dict:
    """Una cantidad medida varias veces: el mínimo, la mediana, el máximo y la dispersión, todo dicho."""
    ordered = sorted(float(value) for value in values)
    low = ordered[0]
    return {"runs": len(ordered), "min_s": round(low, 4), "median_s": round(statistics.median(ordered), 4),
            "max_s": round(ordered[-1], 4),
            "spread_ratio": round(ordered[-1] / low, 3) if low > 0 else None,
            "why_the_minimum": "en una máquina compartida el ruido sólo suma tiempo: el mínimo es la estimación "
                               "menos contaminada del coste verdadero, y la dispersión queda dicha al lado"}


def source_load_seconds() -> float:
    """**Costo de arranque y carga**: leer el estado inicial desde la fuente de la aplicación.

    Es exactamente el trabajo que `catalog_trajectories.initial_state()` hace la PRIMERA vez —`ast.parse` de
    `app.py` más `literal_eval` de `INITIAL_STATE`— y que `TD-820` sacó del camino de cada `Encounter`. Se repite
    aquí, sin tocar la caché de aquel módulo, para medirlo sin mutar nada.
    """
    started = time.perf_counter()
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(target, "id", None) == "INITIAL_STATE"
                                                for target in node.targets):
            ast.literal_eval(node.value)
            break
    else:                                                      # pragma: no cover - app.py siempre lo define
        raise AssertionError("app.py ya no define INITIAL_STATE como literal")
    return time.perf_counter() - started


def encounter_build_seconds(case: str = CASE) -> float:
    """Lo que cuesta construir UN encuentro: la parte del arranque que sí se paga por encuentro."""
    import pilot_acceptance as acceptance
    with ev.shadow(None):
        started = time.perf_counter()
        acceptance.Encounter(case)
        return time.perf_counter() - started


def turn_seconds(case: str = CASE, mode: str | None = None, turns=TURNS) -> list:
    """**Latencia percibida**: lo que un residente espera por cada orden que envía, turno a turno."""
    import pilot_acceptance as acceptance
    with ev.shadow(mode):
        encounter = acceptance.Encounter(case)
        per_turn = []
        for text in turns:
            started = time.perf_counter()
            encounter.order(text)
            per_turn.append(time.perf_counter() - started)
    return per_turn


def measurement(case: str = CASE, repeats: int = REPEATS) -> dict:
    """Las seis cantidades del mandato, medidas `repeats` veces, con su unidad de trabajo."""
    legacy, both, latency_off, latency_on = [], [], [], []
    load, build, work, mirrored = [], [], None, None
    for _ in range(repeats):
        _, off_runs, off_elapsed = ev._play_battery(case, None)
        _, on_runs, on_elapsed = ev._play_battery(case, rs.MODE_SHADOW_COMPARE)
        legacy.append(off_elapsed)
        both.append(on_elapsed)
        work = work_of(off_runs)
        assert work_of(on_runs) == work, "las dos corridas no jugaron el mismo trabajo"
        mirrored = mirrored_minutes_of(on_runs)
        load.append(source_load_seconds())
        build.append(encounter_build_seconds(case))
        latency_off.append(max(turn_seconds(case, None)))
        latency_on.append(max(turn_seconds(case, rs.MODE_SHADOW_COMPARE)))
    increment = [on - off for off, on in zip(legacy, both)]
    minutes = max(1, work["simulated_minutes"])
    espejados = max(1, mirrored)
    return {
        "case": case, "work": {**work, "mirrored_minutes": mirrored},
        # 1 · tiempo absoluto del motor heredado
        "legacy_absolute": _spread(legacy),
        # 2 · tiempo absoluto de ejecución con el núcleo
        "core_absolute": _spread(both),
        # 3 · costo incremental de la sombra
        "shadow_increment": _spread(increment),
        # 4 · latencia percibida por el usuario, por turno
        "perceived_latency_legacy": _spread(latency_off),
        "perceived_latency_with_core": _spread(latency_on),
        # 5 · costo de arranque y carga
        "startup_source_load": _spread(load),
        "startup_encounter_build": _spread(build),
        # por unidad de trabajo: lo que una regresión real mueve y el tamaño de la batería no
        "per_unit": {
            "legacy_ms_per_simulated_minute": round(min(legacy) * 1000 / minutes, 4),
            "shadow_increment_ms_per_mirrored_minute": round(min(increment) * 1000 / espejados, 4),
            "core_ms_per_simulated_minute": round(min(both) * 1000 / minutes, 4),
        },
        # 6 · la variabilidad va dentro de cada cantidad (`spread_ratio`), medida y dicha
        "historical_ratio": round(min(both) / min(legacy), 3) if min(legacy) else None,
        "what_the_ratio_is": "la medición histórica, que se conserva y se publica; ya no es la garantía, porque su "
                             "denominador son décimas de segundo desde que TD-820 quitó el re-parseo de app.py",
    }


# == 2 · los techos, con la regresión concreta que cada uno caza ==================================================
#: CÓMO SE ELIGIERON. Cada techo tiene holgura declarada frente a lo medido el 2026-12-30 en esta máquina y nombra
#: la regresión que cazaría. Son techos de **ingeniería sobre tiempo de máquina**: ni magnitudes clínicas, ni
#: parámetros fisiológicos, ni nada que una decisión docente tenga que aprobar. Ninguno es el cociente 5,38, que el
#: mandato prohíbe adoptar, y ninguno se cumple restaurando trabajo desperdiciado: al revés, G1 **falla** si el
#: trabajo desperdiciado vuelve.

#: G1. El arranque se paga UNA vez y no por encuentro. Es un cociente entre dos costes medidos en el MISMO proceso
#: y en la misma máquina, así que no depende de lo rápida que sea: leer `app.py` y evaluar su `INITIAL_STATE` cuesta
#: ~253 ms, y construir un encuentro ~0,9 ms. Caza exactamente la regresión que `TD-820` quitó —volver a leer y
#: ejecutar `app.py` en cada `Encounter`—, que subiría el segundo a ~254 ms. Holgura hoy: 28 veces.
BUILD_SHARE_OF_STARTUP = 10

#: G2. El recorrido heredado no se vuelve caro. Medido hoy: 0,39 ms por minuto simulado. Antes de `TD-820` la misma
#: batería del mismo caso costaba 4,738 s sobre los mismos 802 minutos, o sea **5,9 ms por minuto**: este techo
#: habría puesto rojo aquel desperdicio el día que entró, y hoy pasa con 6 veces de holgura.
LEGACY_MS_PER_SIMULATED_MINUTE = 2.5

#: G3. Lo que la sombra AÑADE no crece. Medido hoy: 1,56 ms por minuto espejado sobre la batería y 1,28 ms sobre un
#: encuentro suelto. `TD-821` midió que esto es lo que casi no cambió (1,86 s → 1,20 s en un caso, 0,92 s → 1,01 s
#: en el otro): es la cantidad honesta, y el cociente sólo parecía estable porque se le sumaba una constante grande
#: a los dos lados. Holgura hoy: 5 veces.
SHADOW_INCREMENT_MS_PER_MIRRORED_MINUTE = 8.0

#: LA VELOCIDAD DE LA MÁQUINA, medida en el mismo proceso, para que G3 sea un techo del TRABAJO y no de la máquina.
#:
#: *[`TD-1304`, 2026-12-31: G3 se puso roja en la certificación del nivel 3 (corrida `52903338329`, 9,4327 contra
#: 8,0) y **no** porque la sombra hiciera más trabajo. Medido en las dos direcciones: (1) en una batería espejada
#: completa hay **cero** llamadas a cualquier función de la octava enmienda —la etapa que entró entre las dos
#: corridas—, así que no pudo añadir ni un microsegundo por minuto espejado; (2) este mismo árbol, sin cambiar una
#: línea, mide entre 1,45 y 3,02 ms/min en seis repeticiones en la máquina de desarrollo, y el ejecutor de la
#: certificación recorre el motor heredado a ~1,95 ms/min contra los 0,39 sobre los que el techo se calibró: es
#: **cinco veces más lento**. Un techo en milisegundos absolutos es, por tanto, un pin a la máquina, igual que
#: `TD-1000` midió para los pines al miembro más nuevo del linaje. La forma que no envejece es la que G1 ya usa y
#: declara en su propio comentario: **un cociente entre dos costes medidos en el MISMO proceso y en la misma
#: máquina**, «así que no depende de lo rápida que sea». El denominador es el recorrido heredado, que es el mismo
#: trabajo sin sombra. No afloja la guarda por dos razones medidas: nunca escala hacia ABAJO (piso 1,0), de modo que
#: en una máquina a la velocidad de calibración el techo es exactamente el de antes; y no puede dispararse, porque
#: **G2 acota el denominador** a 2,5 ms/min, así que el factor no pasa de 2,5/0,39 ≈ 6,4 sin que G2 se ponga roja
#: primero. El control adversarial `test_c2` inyecta su coste escalado por el MISMO factor, de modo que sigue
#: mordiendo en las dos máquinas; comprobado bajo carga artificial.]*
LEGACY_MS_AT_CALIBRATION = 0.39


def machine_factor(legacy_ms_per_simulated_minute: float) -> float:
    """Cuántas veces más lento es el recorrido heredado de ESTA máquina que el de la calibración. Nunca baja de 1."""
    return max(1.0, legacy_ms_per_simulated_minute / LEGACY_MS_AT_CALIBRATION)

#: G4. La latencia percibida por turno. Medido hoy: 25 ms con el núcleo corriendo, 9 ms sin él. El techo está donde
#: una espera dejaría de ser invisible para quien escribe una orden. Holgura hoy: 10 veces.
PERCEIVED_LATENCY_S = 0.25


@pytest.fixture(scope="module")
def measured():
    """Las seis cantidades, medidas una vez para este módulo."""
    return measurement()


# == 3 · las seis cantidades están, separadas y con su unidad ====================================================
def test_p1_las_seis_cantidades_del_mandato_estan_separadas_y_cada_una_dice_su_dispersion(measured):
    seis = ("legacy_absolute", "core_absolute", "shadow_increment", "perceived_latency_with_core",
            "startup_source_load", "startup_encounter_build")
    for name in seis:
        spread = measured[name]
        assert spread["runs"] == REPEATS, (name, spread)
        assert 0 < spread["min_s"] <= spread["median_s"] <= spread["max_s"], (name, spread)
        assert spread["spread_ratio"] >= 1.0, (name, spread)
    # y la latencia sin el núcleo también, para que las dos se puedan comparar
    assert measured["perceived_latency_legacy"]["min_s"] > 0
    # el trabajo es el mismo de los dos lados: por eso sirve de unidad
    work = measured["work"]
    assert work["scenarios"] > 1 and work["turns"] >= work["scenarios"]
    assert work["simulated_minutes"] > 0 and work["mirrored_minutes"] > 0


def test_p2_el_incremento_de_la_sombra_es_la_diferencia_y_no_un_cociente(measured):
    """La cantidad que `TD-821` midió como casi inmóvil: `core - legacy`, en segundos y por minuto espejado."""
    assert measured["shadow_increment"]["min_s"] == pytest.approx(
        measured["core_absolute"]["min_s"] - measured["legacy_absolute"]["min_s"], abs=0.15), measured
    assert measured["per_unit"]["shadow_increment_ms_per_mirrored_minute"] > 0


def test_p3_la_medicion_historica_se_conserva_y_no_es_la_garantia(measured):
    """El cociente se sigue midiendo y publicando. No se le pone techo: ni el 4 viejo ni el 5,38 nuevo."""
    assert measured["historical_ratio"] is not None and measured["historical_ratio"] > 1
    assert "no es la garantía" in measured["what_the_ratio_is"]
    # y sigue estando donde siempre estuvo, calculado igual
    import inspect
    fuente = inspect.getsource(ev.battery_evidence)
    assert '"ratio": round(on_elapsed / off_elapsed, 3) if off_elapsed else None' in fuente
    assert '"legacy_s": round(off_elapsed, 3), "legacy_and_shadow_s": round(on_elapsed, 3)' in fuente


# == 4 · las garantías ===========================================================================================
def test_g1_el_arranque_se_paga_una_vez_y_no_por_encuentro(measured):
    """Construir un encuentro cuesta una fracción de lo que cuesta cargar la aplicación desde su fuente."""
    build = measured["startup_encounter_build"]["min_s"]
    load = measured["startup_source_load"]["min_s"]
    assert build * BUILD_SHARE_OF_STARTUP < load, {"encounter_build_s": build, "source_load_s": load}


def test_g2_el_recorrido_heredado_no_se_vuelve_caro(measured):
    valor = measured["per_unit"]["legacy_ms_per_simulated_minute"]
    assert valor <= LEGACY_MS_PER_SIMULATED_MINUTE, {"medido": valor, "techo": LEGACY_MS_PER_SIMULATED_MINUTE}


def test_g3_lo_que_la_sombra_anade_no_crece(measured):
    """*[`TD-1304`]* El techo se escala por la velocidad de la máquina medida en el mismo proceso, nunca hacia abajo."""
    valor = measured["per_unit"]["shadow_increment_ms_per_mirrored_minute"]
    factor = machine_factor(measured["per_unit"]["legacy_ms_per_simulated_minute"])
    assert valor <= SHADOW_INCREMENT_MS_PER_MIRRORED_MINUTE * factor, {
        "medido": valor, "techo_base": SHADOW_INCREMENT_MS_PER_MIRRORED_MINUTE, "factor_de_maquina": round(factor, 3),
        "techo": round(SHADOW_INCREMENT_MS_PER_MIRRORED_MINUTE * factor, 3),
        "heredado_ms_por_minuto": measured["per_unit"]["legacy_ms_per_simulated_minute"]}


def test_g4_la_latencia_percibida_por_turno_sigue_siendo_invisible(measured):
    valor = measured["perceived_latency_with_core"]["min_s"]
    assert valor <= PERCEIVED_LATENCY_S, {"medido_s": valor, "techo_s": PERCEIVED_LATENCY_S}


# == 5 · los controles adversariales =============================================================================
#: POR QUÉ. Una guarda que no ve lo que dice ver no protege nada, que es justo el defecto que `TD-821` destapó: el
#: cociente pasaba mientras se desperdiciaban cuatro segundos por corrida. Así que cada garantía se prueba en las
#: DOS direcciones: muerde ante una regresión real, introducida a propósito y retirada después, y **no** muerde
#: ante la mejora que ya ocurrió.


def _one_encounter_seconds(case, mode, turns, burn_s_per_minute: float = 0.0) -> tuple:
    """Un encuentro suelto, con un coste artificial opcional por cada minuto que la sombra espeje.

    El coste se inyecta donde la sombra hace su trabajo --`ShadowSession.observe`-- y se mide por los minutos que
    esa llamada añadió, de modo que es un coste POR MINUTO ESPEJADO y no por turno. Se retira siempre.
    """
    import pilot_acceptance as acceptance
    original = rs.ShadowSession.observe
    if burn_s_per_minute:
        def observed(self, *args, **kwargs):
            before = len(self.minutes)
            out = original(self, *args, **kwargs)
            stop = time.perf_counter() + burn_s_per_minute * max(0, len(self.minutes) - before)
            while time.perf_counter() < stop:                  # quemar, no dormir: un `sleep` no es trabajo
                pass
            return out
        rs.ShadowSession.observe = observed
    try:
        with ev.shadow(mode):
            started = time.perf_counter()
            encounter = acceptance.Encounter(case)
            for text in turns:
                encounter.order(text)
            elapsed = time.perf_counter() - started
            session = getattr(encounter, "shadow", None)
            return elapsed, (len(session.minutes) if session is not None else 0)
    finally:
        rs.ShadowSession.observe = original


def encounter_increment_per_mirrored_minute(burn_s_per_minute: float = 0.0, repeats: int = 2) -> dict:
    """El mismo cociente de G3, medido sobre UN encuentro en vez de la batería.

    Se mide así para que el control pueda inyectar un coste que cruce el techo sin pagar ochocientos minutos: la
    cantidad es por unidad de trabajo, de modo que una corrida de treinta minutos la estima igual (medido el
    2026-12-30: 1,28 ms sobre un encuentro frente a 1,56 ms sobre la batería).
    """
    off = min(_one_encounter_seconds(CASE, None, TURNS)[0] for _ in range(repeats))
    runs = [_one_encounter_seconds(CASE, rs.MODE_SHADOW_COMPARE, TURNS, burn_s_per_minute) for _ in range(repeats)]
    mirrored = max(1, runs[0][1])
    increment = min(elapsed for elapsed, _ in runs) - off
    return {"legacy_s": round(off, 4), "mirrored_minutes": mirrored,
            # *[`TD-1304`]* la velocidad de la máquina, en la misma unidad que G2 y medida en el mismo proceso, para
            # que el control pueda escalar su techo y su coste inyectado igual que lo hace G3.
            "legacy_ms_per_simulated_minute": round(off * 1000 / mirrored, 4),
            "shadow_increment_ms_per_mirrored_minute": round(increment * 1000 / mirrored, 3)}


def test_c1_la_garantia_del_arranque_muerde_si_vuelve_el_re_parseo_por_encuentro(monkeypatch):
    """La regresión REAL: volver a leer y evaluar `app.py` en cada `Encounter`, que es lo que `TD-820` quitó."""
    import catalog_trajectories

    def cold_every_time():
        tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(getattr(target, "id", None) == "INITIAL_STATE"
                                                    for target in node.targets):
                return ast.literal_eval(node.value)
        raise AssertionError("app.py ya no define INITIAL_STATE como literal")   # pragma: no cover

    monkeypatch.setattr(catalog_trajectories, "initial_state", cold_every_time)
    build = min(encounter_build_seconds() for _ in range(2))
    load = min(source_load_seconds() for _ in range(3))
    assert not (build * BUILD_SHARE_OF_STARTUP < load), {
        "encounter_build_s": round(build, 4), "source_load_s": round(load, 4),
        "por_que": "con el re-parseo dentro, construir un encuentro cuesta lo que cuesta cargar la aplicación"}


def test_c1b_y_sin_la_regresion_la_misma_garantia_pasa():
    """La otra dirección, sobre el árbol de hoy: retirada la regresión, el arranque vuelve a pagarse una vez."""
    build = min(encounter_build_seconds() for _ in range(2))
    load = min(source_load_seconds() for _ in range(3))
    assert build * BUILD_SHARE_OF_STARTUP < load, {"encounter_build_s": round(build, 4),
                                                   "source_load_s": round(load, 4)}


def test_c2_la_garantia_de_la_sombra_muerde_ante_un_coste_real_por_minuto_espejado():
    """Un coste artificial por minuto espejado, del orden del techo, lo cruza; retirado, el cociente vuelve a su sitio.

    *[`TD-1304`, 2026-12-31: el coste inyectado eran 10 ms fijos y el techo 8,0 ms fijos. Desde que G3 escala su techo
    por la velocidad de la máquina, el control escala el suyo y su inyección por el MISMO factor: si no lo hiciera,
    en el ejecutor de la certificación --cinco veces más lento-- 10 ms dejarían de cruzar un techo de ~40 y el control
    pasaría sin morder, que es peor que una falla. Lo que el control mide no cambia: que un coste real **por minuto
    espejado** aparece en la cantidad, es decir que la inyección llega de verdad a donde la sombra trabaja. Si no
    llegara, `sucio` saldría igual que `limpio` y esta prueba caería.]*
    """
    limpio = encounter_increment_per_mirrored_minute()
    factor = machine_factor(limpio["legacy_ms_per_simulated_minute"])
    techo = SHADOW_INCREMENT_MS_PER_MIRRORED_MINUTE * factor
    assert limpio["shadow_increment_ms_per_mirrored_minute"] <= techo, (limpio, techo)
    sucio = encounter_increment_per_mirrored_minute(burn_s_per_minute=0.010 * factor)
    assert sucio["shadow_increment_ms_per_mirrored_minute"] > techo, (sucio, techo, factor)
    # y el coste se retiró de verdad: el objeto de la sombra es el mismo de siempre
    assert rs.ShadowSession.observe.__qualname__ == "ShadowSession.observe"


def test_c3_la_mejora_que_ya_ocurrio_no_hace_fallar_ninguna_garantia(measured):
    """Lo contrario de lo que pasó con el cociente: la mejora de `TD-820` PASA todas las garantías nuevas, y el
    desperdicio que había antes habría puesto roja la del recorrido heredado.

    Las cifras de antes son las que `TD-821` midió y dejó escritas, no una medición de hoy: 4,738 s de recorrido
    heredado sobre la misma batería del mismo caso. Se dividen por los minutos que esta corrida acaba de contar.
    """
    minutos = measured["work"]["simulated_minutes"]
    antes_ms_por_minuto = 4.738 * 1000 / minutos
    assert antes_ms_por_minuto > LEGACY_MS_PER_SIMULATED_MINUTE, antes_ms_por_minuto
    assert measured["per_unit"]["legacy_ms_per_simulated_minute"] <= LEGACY_MS_PER_SIMULATED_MINUTE
    # y el cociente de hoy, que la guarda vieja rechazaba, no hace fallar nada aquí
    assert measured["historical_ratio"] > 4
