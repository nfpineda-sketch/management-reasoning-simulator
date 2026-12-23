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
        "where": "ninguno todavía: la infraestructura existe (curricular_view, curricular_behaviors) y NO está en "
                 "ninguna pantalla, porque ningún marco está aprobado como marco de lectura (E-C1)",
        "evidence": "ninguna: no hay lectura curricular en pantalla",
        "status": NOT_WIRED,
        "measured_at": "docs/PHASE3_CURRICULAR_INFRASTRUCTURE.md; E-C1 del registro único de decisiones",
    }),
)

#: La distinción que el encargo exige, escrita una vez y como dato.
WHAT_COUNTS_AS_INTEGRATION = MappingProxyType({
    "a_route": "el paso ocurre en la aplicación real: una pantalla lo ofrece, el estado de la sesión o la tienda "
               "guardan su evidencia, y una prueba lo recorre con AppTest por esa misma pantalla",
    "offline_only": "el paso se calcula fuera de la aplicación y su resultado se publica en un documento o en un "
                    "registro: puede ser correcto y útil, pero NO es integración y aquí no cuenta como tal",
    "why_it_matters": "nueve de los diez pasos están cableados y uno no; contar el décimo como integración porque su "
                      "infraestructura existe sería exactamente lo que el encargo prohíbe",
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

def engine_attribution() -> dict:
    """De los observables de cabecera, cuáles dicen qué motor los produjo y cuáles no. Medido, no declarado.

    El repositorio ya tiene la vista que comunica el valor **y su motor** (`physiology_view`), con sus tres motores
    nombrados y su interruptor apagado por omisión. Lo que esta lectura añade es el **alcance**: a cuántos de los
    observables llega. La respuesta, medida, es que llega a la presión y a nada más, y eso acota lo que una
    demostración puede afirmar.
    """
    import physiology_view as pv
    import test_mechanism_matrix_analysis as mm
    con = [name for name in mm.OBSERVABLE if name in pv.FIELDS]
    sin = [name for name in mm.OBSERVABLE if name not in pv.FIELDS]
    return {
        "observables": list(mm.OBSERVABLE),
        "with_engine_attribution": con,
        "without_engine_attribution": sin,
        "engines": list(pv.ENGINES),
        "switch": pv.SWITCH,
        "switch_is_off_by_default": pv.MODE_OFF in pv.MODES,
        "coverage": f"{len(con)} de {len(mm.OBSERVABLE)}",
        "what_a_demonstration_may_claim": ("que la PRESIÓN dice qué motor la produjo; de los otros nueve observables "
                                           "no puede decirlo, y afirmarlo sería inventar procedencia"),
    }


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
})


def ablations() -> dict:
    """Qué se quita en cada ablación y qué debería dejar de ocurrir. La medición la hace la prueba, sobre la app."""
    return {"ablations": {name: dict(row) for name, row in ABLATIONS.items()},
            "why": ("el encargo pide comprobar la CONTRIBUCIÓN REAL de cada componente. Una tabla que diga qué aporta "
                    "cada uno es una declaración; quitarlo y ver qué deja de ocurrir es una medida"),
            "what_is_not_ablated": ("`curriculum`, `room`, `engine` y `trace` no se ablacionan aquí: sin ellos no hay "
                                    "encuentro que recorrer, así que su ablación mediría que la aplicación no "
                                    "arranca y no diría nada de su contribución")}
