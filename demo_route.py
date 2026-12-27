"""La ruta experimental de **demostración docente**: los diez pasos, dónde ocurre cada uno y qué motor da cada valor.

QUÉ ES Y QUÉ NO ES. El encargo del 2026-12-23 pide una ruta que permita recorrer diez pasos, comprobar la
contribución real de cada componente y **distinguir qué motor genera cada observable**, y añade una condición que es
el eje de este módulo: *no presentar como integración aquello que sólo constituye una trayectoria offline*. Por eso
cada paso declara **dónde ocurre en la aplicación real** --qué pantalla, qué estado, qué fila-- y si está
**cableado** o no; y la prueba que lo acompaña recorre esos pasos por las pantallas, no por una simulación de ellas.
Un paso sin sitio en la aplicación se declara `NOT_WIRED`, y eso **no** cuenta como integración.

AISLADA DEL PILOTO. Esto no es el piloto con residentes, que sigue pospuesto: es una ruta de demostración para
personas docentes, sobre cuentas sintéticas, sin red y sin credenciales. No concede autoridad, no cambia lo que un
residente ve y no persiste nada propio.

LO QUE NO HACE. No toca `clinical_core/`, el lector, las concesiones, las instantáneas ni ningún registro sellado; no
aprueba ningún marco curricular; y no inventa procedencia donde el repositorio no la tiene --que es, medido, la mayor
parte de los observables--.
"""
from __future__ import annotations

from types import MappingProxyType

#: Un paso cableado ocurre en la aplicación real y deja evidencia comprobable; uno no cableado no tiene sitio en
#: ella todavía, y decirlo es parte del entregable.
WIRED = "WIRED"
NOT_WIRED = "NOT_WIRED"

#: Los diez pasos, en el orden del encargo. `where` nombra el sitio real; `evidence` lo que queda y se puede
#: comprobar; `component` qué pieza lo aporta, para poder preguntar por su contribución una por una.
STEPS = (
    MappingProxyType({
        "step": "1 · selección del caso y objetivo curricular",
        "component": "curriculum",
        "where": "curriculum.assign_challenge, y el reto queda en la fila del intento (mrs_attempts.challenge_id)",
        "evidence": "challenge_id del intento, y el motivo y el desempate que la propia elección publica",
        "status": WIRED,
        "measured_at": "test_e2e_encounter_through_the_screens.py::test_e10 (TD-441)",
    }),
    MappingProxyType({
        "step": "2 · presentación clínica inicial",
        "component": "room",
        "where": "resuscitation_room, con el caso del banco que el reto admite",
        "evidence": "state.encounter_spec.variant_id y los observables de cabecera en la página",
        "status": WIRED,
        "measured_at": "test_e2e_every_family.py::test_f2 (las doce familias)",
    }),
    MappingProxyType({
        "step": "3 · formulación del razonamiento del usuario",
        "component": "reasoning_capture",
        "where": "la página RETIENE una orden sola y pide su razonamiento antes de ejecutarla (pending_reasoning)",
        "evidence": "las casillas del razonamiento, guardadas con el paso del Trace",
        "status": WIRED,
        "measured_at": "test_e2e_encounter_through_the_screens.py::three_decisions",
    }),
    MappingProxyType({
        "step": "4 · intervención y respuesta fisiológica",
        "component": "engine",
        "where": "el turno mueve el reloj y los observables cambian",
        "evidence": "state.sim_time > 0 y los observables después del turno",
        "status": WIRED,
        "measured_at": "test_e2e_every_family.py::test_f1 y test_f2",
    }),
    MappingProxyType({
        "step": "5 · expectativas prospectivas",
        "component": "reasoning_capture",
        "where": "la casilla «What do you expect to happen, or what are you trying to clarify?» del paso 3",
        "evidence": "el campo de expectativa del paso, distinto del de la expectativa del modelo",
        "status": WIRED,
        "measured_at": "test_e2e_encounter_through_the_screens.py::test_e6 (las palabras del residente en pantalla)",
    }),
    MappingProxyType({
        "step": "6 · reevaluación",
        "component": "review",
        "where": "los puntos de revisión de decisión del cierre (review_prompts)",
        "evidence": "una respuesta guardada por cada punto de revisión",
        "status": WIRED,
        "measured_at": "test_e2e_encounter_through_the_screens.py::close_and_review",
    }),
    MappingProxyType({
        "step": "7 · comparación entre expectativa y observación",
        "component": "review",
        "where": "la comparación con el experto, tras el bloqueo irreversible de la primera impresión",
        "evidence": "expert_comparison por cada punto, y la pregunta retrospectiva que sustituye una lectura ajena",
        "status": WIRED,
        "measured_at": "test_reasoning_consolidation.py y close_and_review",
    }),
    MappingProxyType({
        "step": "8 · adaptación del plan",
        "component": "review",
        "where": "la sección «3 · Adaptation Plan» del cierre",
        "evidence": "adaptation_plan guardado y review_completed en verdadero",
        "status": WIRED,
        "measured_at": "test_e2e_encounter_through_the_screens.py::close_and_review",
    }),
    MappingProxyType({
        "step": "9 · Management Trace",
        "component": "trace",
        "where": "clinical_trace_view, en «My encounters» del residente y en la pantalla docente del intento",
        "evidence": "el aviso del registro y una entrada por decisión, sin ningún valor del modelo",
        "status": WIRED,
        "measured_at": "test_e2e_encounter_through_the_screens.py::test_e6 y test_e7; por familia, test_f2",
    }),
    MappingProxyType({
        "step": "10 · retroalimentación formativa vinculada al currículo",
        "component": "curricular_reading",
        "where": "demo_route_screen, en el portal docente: una sección propia, apagada por omisión "
                 "(MRS_DEMO_ROUTE_CURRICULAR_READING) y SÓLO sobre encuentros de desarrollo, nunca sobre el de un "
                 "residente; la lectura la hace demo_route_feedback con el marco de Urgencia",
        "evidence": "la lectura curricular del registro de ese encuentro, en pantalla, con su marco y su alcance de "
                    "uso declarados y sin puntaje alguno",
        "status": WIRED,
        "measured_at": "test_phase5_demo_route_feedback.py::test_g2 (la pantalla) y ::test_g1, g3, g4, g6, g7 (lo "
                       "que no hace); la aprobación como marco de lectura formativa sigue SIN conceder (E-C1)",
    }),
)

#: La distinción que el encargo exige, escrita una vez y como dato.
WHAT_COUNTS_AS_INTEGRATION = MappingProxyType({
    "a_route": "el paso ocurre en la aplicación real: una pantalla lo ofrece, el estado de la sesión o la tienda "
               "guardan su evidencia, y una prueba lo recorre con AppTest por esa misma pantalla",
    "offline_only": "el paso se calcula fuera de la aplicación y su resultado se publica en un documento o en un "
                    "registro: puede ser correcto y útil, pero NO es integración y aquí no cuenta como tal",
    "why_it_matters": "los diez pasos están cableados; el décimo quedó cableado al ponerlo en una pantalla "
                      "real, no al declararlo: contarlo como integración porque su infraestructura existía "
                      "habría sido exactamente lo que el encargo prohíbe, y por eso corre sobre encuentros de "
                      "desarrollo y bajo el único alcance que una decisión docente concedió",
})


def steps() -> dict:
    """Los diez pasos con su estado, y el recuento que separa lo cableado de lo que no lo está."""
    wired = [row["step"] for row in STEPS if row["status"] == WIRED]
    not_wired = [row["step"] for row in STEPS if row["status"] == NOT_WIRED]
    return {"steps": [dict(row) for row in STEPS],
            "wired": wired, "not_wired": not_wired,
            "wired_count": len(wired), "total": len(STEPS),
            "what_counts_as_integration": dict(WHAT_COUNTS_AS_INTEGRATION)}


def components() -> dict:
    """Qué pieza aporta qué pasos, para poder preguntar por la contribución de cada una por separado."""
    found = {}
    for row in STEPS:
        found.setdefault(row["component"], []).append(row["step"])
    return {"per_component": found,
            "components": sorted(found),
            "the_one_without_a_screen": [name for name, pasos in found.items()
                                         if all(r["status"] == NOT_WIRED for r in STEPS
                                                if r["component"] == name)]}


# -- Qué motor genera cada observable -------------------------------------------------------------------------

#: Los observables de cabecera de la capa derivada, **declarados aquí** y no importados (`TD-493`).
#:
#: Esta lista es, palabra por palabra, `test_mechanism_matrix_analysis.OBSERVABLE`, y `test_phase5_demo_route.py`
#: comprueba que siguen siendo la misma: si una se mueve, la prueba cae. Está copiada por una razón de aislamiento,
#: no de comodidad: a este módulo lo importa una pantalla que la aplicación importa, y aquél es un módulo de
#: **análisis de prueba** que lee `clinical_core`. Importarlo hacía que la aplicación alcanzara el núcleo fuera de
#: sus dos cruces declarados --el mismo defecto que `TD-446` midió por otra ruta-- y `test_shadow_core_isolation.py`
#: lo volvió a medir en el candidato consolidado. Separada a propósito de los índices internos (`delivery_rel`,
#: `output_rel`, `pressure_rel`), que no son observables de cabecera.
OBSERVABLE = ("sbp", "dbp", "map", "pulse_rate_bpm", "monitor_rate_bpm", "respiratory_rate", "spo2", "crt_s",
              "lactate", "consciousness_level", "rhythm", "pulse_present")


def engine_attribution() -> dict:
    """De los observables de cabecera, cuáles dicen qué motor los produjo y cuáles no. Medido, no declarado.

    El repositorio ya tiene la vista que comunica el valor **y su motor** (`physiology_view`), con sus tres motores
    nombrados y su interruptor apagado por omisión. Lo que esta lectura añade es el **alcance**: a cuántos de los
    observables llega. La respuesta, medida, es que llega a la presión y a nada más, y eso acota lo que una
    demostración puede afirmar.
    """
    import development_trajectory as dt
    import physiology_view as pv
    con = [name for name in OBSERVABLE if name in pv.FIELDS]
    sin = [name for name in OBSERVABLE if name not in pv.FIELDS]
    # La segunda fuente de atribución, que la primera lectura de esta función no miraba: la capa de trayectorias de
    # desarrollo declara, variable por variable, dónde pone cada observable el núcleo común (`core`) y dónde el
    # motor heredado (`legacy`). Se mide SOBRE ESA TABLA y no cruzándola con la de los observables de cabecera: las
    # dos usan convenciones de nombre distintas --el núcleo llama `monitor_rate_bpm` a lo que el heredado llama
    # `hr`-- y sólo coinciden donde ya coincidían, así que un cruce por nombre contaría coincidencias, no motores.
    dos_motores = [v.key for v in dt.VARIABLES if v.core and v.legacy]
    un_solo_motor = [v.key for v in dt.VARIABLES if v.core and not v.legacy]
    sin_contraparte = [v.key for v in dt.VARIABLES if not v.core]
    return {
        "observables": list(OBSERVABLE),
        "with_engine_attribution": con,
        "without_engine_attribution": sin,
        "engines": list(pv.ENGINES),
        "switch": pv.SWITCH,
        "switch_is_off_by_default": pv.MODE_OFF in pv.MODES,
        "coverage": f"{len(con)} de {len(OBSERVABLE)}",
        # Dónde pone cada variable cada motor, leído de la capa de desarrollo y no cruzado con nada.
        "development_variables": [v.key for v in dt.VARIABLES],
        "both_engines_declare_it": dos_motores,
        "the_legacy_engine_does_not_show_it": un_solo_motor,
        "the_core_does_not_declare_it": sin_contraparte,
        "development_coverage": f"{len(dos_motores)} de {len(dt.VARIABLES)}",
        "what_a_demonstration_may_claim": (
            "hay que decir de QUÉ capa se habla, porque las dos cuentas son distintas y ninguna es la otra. En la "
            "PANTALLA: sólo la presión dice qué motor la produjo, y de los otros nueve observables de cabecera no "
            "se puede decir, así que afirmarlo sería inventar procedencia. En la capa de DESARROLLO: las doce "
            "variables tienen declarado dónde las pone el núcleo común, y de ellas diez tienen además dónde las "
            "pone el motor heredado; el lactato y la hemoglobina no, porque el motor heredado no las muestra"),
    }


# -- La RUTA de cada valor de la cabecera, no sólo el alcance ---------------------------------------------------

#: La segunda lectura que el encargo pide. `engine_attribution` dice a CUÁNTOS observables llega la atribución; ésta
#: dice, de los valores que la cabecera pinta, POR DÓNDE sale cada uno. Las dos cuentas son distintas y confundirlas
#: es el error que `test_b2c` ya fija para las otras dos tablas.
#:
#: Esta tabla es una DECLARACIÓN y está amarrada: `test_phase5_demo_route_attribution.py` abre un encuentro real,
#: envuelve al pintor y a la vista, y comprueba cada fila contra lo que la medición recogió. Una fila que dejara de
#: ser cierta hace fallar esa serie, igual que `STEPS` la hace fallar por un paso que no se pueda recorrer.
SCREEN_ROUTE = MappingProxyType({
    "NIBP": {"fields": ("sbp", "dbp"),
             "through": "physiology_view.pressure_from, asked for by this reader's name",
             "what_the_screen_says": "the number, with no engine mark: the view does not rewrite the legacy "
                                     "engine's provenance, and the adapter only marks with its switch on"},
    "HR": {"fields": ("hr",), "through": "the observable, directly",
           "what_the_screen_says": "the number the legacy engine left written"},
    "SpO₂": {"fields": ("spo2",), "through": "the observable, directly",
             "what_the_screen_says": "the number the legacy engine left written"},
    "RR": {"fields": ("respiratory_rate",), "through": "the observable, directly",
           "what_the_screen_says": "the number the legacy engine left written"},
})


def screen_route() -> dict:
    """Por dónde sale cada valor de la cabecera y qué dice la pantalla de su motor. Amarrado a la medición viva."""
    campos = sorted({c for fila in SCREEN_ROUTE.values() for c in fila["fields"]})
    return {"cards": {name: {**row, "fields": list(row["fields"])} for name, row in SCREEN_ROUTE.items()},
            "fields_painted": campos,
            "through_the_view": sorted(c for name, row in SCREEN_ROUTE.items() for c in row["fields"]
                                       if "physiology_view" in row["through"]),
            "measured_by": "test_phase5_demo_route_attribution.py",
            "what_it_is_not": ("no es la cuenta del dominio (`engine_attribution`, 3 de 12): aquí se cuentan los "
                               "CUATRO valores que la cabecera pinta, y `map` tiene atribución en el dominio y no "
                               "se pinta"),
            "what_the_demonstration_may_claim": ("que la distinción de motor es comprobable en la RUTA y medible; "
                                                 "no que la pantalla la comunique, porque hoy no la comunica")}


# -- La contribución real de cada componente, por ablación -----------------------------------------------------

#: Lo que se le quita a la ruta en cada ablación y qué debería dejar de ocurrir si ese componente contribuye de
#: verdad. Declarar que un componente «aporta» sin esto es una opinión: la ablación es la medida.
ABLATIONS = MappingProxyType({
    "reasoning_capture": {
        "what_is_removed": "no se completan las casillas del razonamiento de la orden retenida",
        "what_should_stop": "la orden NO se ejecuta y el reloj no avanza: la retención es una barrera, no un trámite",
        "component_of_steps": ("3 · formulación del razonamiento del usuario", "5 · expectativas prospectivas"),
    },
    "review": {
        "what_is_removed": "se cierra el encuentro y no se contesta ningún punto de revisión",
        "what_should_stop": "la revisión no queda completa, y el plan de adaptación no se guarda",
        "component_of_steps": ("6 · reevaluación", "7 · comparación entre expectativa y observación",
                               "8 · adaptación del plan"),
    },
    "curriculum": {
        "what_is_removed": "la elección curricular devuelve un reto SIN identificador, es decir, un encuentro sin "
                           "objetivo curricular",
        "what_should_stop": "no hay encuentro: la aplicación RECHAZA abrirlo y falla cerrado, en lugar de abrir uno "
                            "sin objetivo. Su contribución no es opcional y ésa es la medida",
        "component_of_steps": ("1 · selección del caso y objetivo curricular",),
    },
    "trace": {
        "what_is_removed": "se cuenta cuántas veces se construye el registro MIENTRAS corre el encuentro",
        "what_should_stop": "nada del encuentro: el registro no se construye ni una vez durante él, porque es un "
                            "lector puro y no influye en el curso. Eso es lo que lo vuelve ablacionable, y lo que "
                            "desaparece al quitarlo es la evidencia de los pasos que lo leen --el registro en "
                            "pantalla y la lectura curricular que se apoya en él--, no el encuentro",
        "component_of_steps": ("9 · Management Trace",),
    },
})


def ablations() -> dict:
    """Qué se quita en cada ablación y qué debería dejar de ocurrir. La medición la hace la prueba, sobre la app."""
    return {"ablations": {name: dict(row) for name, row in ABLATIONS.items()},
            "why": ("el encargo pide comprobar la CONTRIBUCIÓN REAL de cada componente. Una tabla que diga qué aporta "
                    "cada uno es una declaración; quitarlo y ver qué deja de ocurrir es una medida"),
            "what_is_not_ablated": ("`room` y `engine` no se ablacionan: son el encuentro mismo, de modo que quitarlos "
                                    "mide que la aplicación no arranca y no dice nada de su contribución. "
                                    "`curricular_reading` tampoco, y por otra razón: está apagado por omisión, así "
                                    "que su ablación ES el estado ordinario del sistema y ya está medida en "
                                    "test_phase5_demo_route_feedback.py (g1, g3, g4, g6, g7). "
                                    "`curriculum` y `trace` SÍ se ablacionan, y por eso: este módulo sostuvo que "
                                    "tampoco se podía con ellos, y medirlo lo desmintió --uno falla cerrado y el otro "
                                    "ni siquiera se invoca durante el encuentro--, que es justo lo que una tabla "
                                    "declarada no habría contado"),
            "what_measuring_changed": ("`curriculum` se daba por no ablacionable con el mismo argumento que `room` y "
                                       "`engine`; al medirlo resultó ser un prerrequisito que RECHAZA el encuentro sin "
                                       "objetivo, y eso es una contribución, no una ausencia de medida. `trace` se "
                                       "daba por igual y resultó lo contrario: es un lector puro, no se construye ni "
                                       "una vez mientras el encuentro corre, y por eso quitarlo no lo toca")}
