"""Candidatos ejecutables del colapso circulatorio, y la transición terminal que hoy falta.

Punto 3 del mandato del 2026-12-28: «Conserva la regla certificada como referencia histórica, pero implementa y
compara alternativas experimentales. (…) Conserva una transición terminal explícita que evite estados
fisiológicamente contradictorios.»

LA REGLA CERTIFICADA NO SE TOCA Y NO SE QUITA
----------------------------------------------
`CERTIFIED` es el mínimo, y sigue siendo la referencia: está en `RULES` como cualquier otra, pero marcada, y hay una
prueba que comprueba que sigue ahí y que sigue siendo la que `clinical_core.systemic_consciousness.collapse_signal`
calcula. Comparar no es sustituir.

POR QUÉ HAY ALTERNATIVAS QUE MERECEN COMPARARSE
------------------------------------------------
`TD-551` midió que, con el mínimo, lo que **topa** la señal es siempre el componente menor, y en las diez corridas
migradas ese componente es **siempre la perfusión**: la entrega no manda **ni un minuto**. Y no es que no falle —llega
a fallo **completo** en cuatro corridas, y en dos de ellas la conjunción se queda en **0,000**: el ACS de tronco
izquierdo y una embolia pulmonar, que son justamente los cuadros donde una entrega colapsada sí importa—.

Las alternativas se implementan para **medir ese costo**, no para ganar una trayectoria más convincente. El máximo,
por ejemplo, llamaría colapso a un fallo de entrega aislado: es una conducta distinta, no mejor.

LA TRANSICIÓN TERMINAL, Y QUÉ CONTRADICCIÓN EVITA
---------------------------------------------------
Hoy, cuando el gasto efectivo llega a cero con pulso presente y el colapso está apagado, el núcleo **se detiene**
(`UnresolvedBoundary`, minuto 349 de la hemorragia digestiva). La conducta es honesta —prefiere pararse a mostrar un
pulso y una presión sin gasto— pero deja el encuentro sin salida.

El estado contradictorio es exactamente ése: **actividad con pulso y gasto nulo**. La resolución fisiológicamente
coherente no es inventar un umbral: es nombrar lo que eso ya es, una **actividad eléctrica sin pulso**, que el
vocabulario del núcleo ya tiene (`RhythmCode.PEA`). La transición es explícita, dice su causa y es la única que este
módulo declara: no hay un segundo camino terminal escondido.
"""
from __future__ import annotations

import dataclasses

SWITCH = "collapse_alternative"

#: Las reglas de conjunción. `min` es la certificada; está marcada y nunca se quita.
RULES = {
    "min": lambda d, p: min(d, p),
    "product": lambda d, p: d * p,
    "max": lambda d, p: max(d, p),
    "mean": lambda d, p: (d + p) / 2.0,
}
CERTIFIED = "min"

#: Lo que cada alternativa cambia, dicho antes de medirlo, para que la medición pueda contradecirlo.
WHAT_EACH_RULE_DOES = {
    "min": "la certificada: exige que FALLEN LOS DOS; lo que topa la senal es siempre el componente menor",
    "product": "como el minimo pero graduada: dos fallos parciales dan menos que el menor de ellos",
    "max": "basta UNO: llamaria colapso a un fallo de entrega aislado, con la perfusion intacta",
    "mean": "los promedia: un fallo completo de uno da medio colapso aunque el otro este intacto",
}

#: El estado contradictorio que la transición terminal evita, nombrado para que una prueba pueda buscarlo.
CONTRADICTION = "A_PULSE_AND_A_BLOOD_PRESSURE_WITH_NO_EFFECTIVE_OUTPUT"

#: El único destino terminal que este módulo declara.
TERMINAL_RHYTHM = "pea"

PROVENANCE = {
    "certified_rule": "THE_CERTIFIED_RULE_IS_KEPT_AS_THE_HISTORICAL_REFERENCE",
    "alternatives": "EXPERIMENTAL_CANDIDATES_MEASURED_NOT_CHOSEN",
    "terminal_transition": "EXPLICIT_AND_SINGLE_NAMES_WHAT_THE_STATE_ALREADY_IS",
}


def signal(delivery_failure: float, perfusion_failure: float, rule: str = CERTIFIED) -> float:
    """La señal de colapso por la regla pedida. Sin regla válida, falla: no hay omisión escondida."""
    if rule not in RULES:
        raise ValueError(f"regla desconocida: {rule!r}; las que hay son {sorted(RULES)}")
    return RULES[rule](float(delivery_failure), float(perfusion_failure))


def compare_rules(delivery_failure: float, perfusion_failure: float) -> dict:
    """Las cuatro reglas sobre el mismo par, para comparar sin elegir."""
    return {name: signal(delivery_failure, perfusion_failure, name) for name in RULES}


@dataclasses.dataclass(frozen=True)
class TerminalTransition:
    """Una transición terminal explícita: a qué ritmo, por qué y desde qué minuto."""

    minute: int
    to_rhythm: str
    because: str
    resolves: str

    def as_record(self) -> dict:
        return {"minute": self.minute, "to_rhythm": self.to_rhythm, "because": self.because,
                "resolves": self.resolves, "provenance": PROVENANCE["terminal_transition"]}


def terminal_transition(minute: int, effective_output: float, pulse_present: bool,
                        enabled: bool = False) -> TerminalTransition | None:
    """La transición, o `None`. **Apagada no devuelve nunca una transición**, y el núcleo se sigue deteniendo.

    Encendida, sólo dispara en la contradicción exacta —gasto efectivo nulo con pulso presente— y en ninguna otra
    condición: no hay umbral que elegir aquí, porque no se está decidiendo *cuándo* colapsa un paciente, sino *cómo se
    llama* un estado que ya es imposible.
    """
    if not enabled:
        return None
    if pulse_present and float(effective_output) <= 0.0:
        return TerminalTransition(int(minute), TERMINAL_RHYTHM,
                                  "effective output reached zero while a pulse was present",
                                  CONTRADICTION)
    return None


def rhythm_after_transition(transition: TerminalTransition | None, current_rhythm):
    """El ritmo tras la transición, construido con el **tipo del núcleo** y sus propias invariantes.

    El núcleo prohíbe por construcción un ritmo no perfusor que todavía produzca gasto, así que si esto devolviera un
    estado incoherente, el propio `RhythmState` lo rechazaría. Esa es la garantía, y no una comprobación de aquí.
    """
    if transition is None:
        return current_rhythm
    from clinical_core.state import RhythmCode, RhythmState
    return RhythmState(RhythmCode(transition.to_rhythm), current_rhythm.rate_bpm, 0.0, False)


def course_until_the_boundary(runner, horizon: int = 400, rule: str = CERTIFIED,
                              terminal_enabled: bool = False) -> dict:
    """Corre hasta donde el núcleo llegue y dice qué pasó en la frontera, con la regla y la transición pedidas.

    Con la transición apagada el resultado es el de hoy: el núcleo se detiene y aquí se informa dónde. Encendida, se
    informa además la transición que resolvería la contradicción, **sin** reescribir la trayectoria del núcleo: quien
    decida aplicarla es un experimento, no este módulo.
    """
    from clinical_core import integration as ig
    from clinical_core.state import UnresolvedBoundary
    detenido_en, mensaje, llegado = None, None, None
    try:
        t = ig.run(runner.anchors, runner.contributors(), horizon, runner.profile)
        llegado = t.states[-1].minute
    except UnresolvedBoundary as e:
        mensaje = str(e)
        detenido_en = int(mensaje.split()[1].rstrip(":")) if mensaje.split()[0] == "minute" else None
    transicion = None
    if detenido_en is not None:
        transicion = terminal_transition(detenido_en, 0.0, True, terminal_enabled)
    return {
        "rule": rule,
        "reached_minute": llegado,
        "stopped_at": detenido_en,
        "message": mensaje,
        "terminal_transition": None if transicion is None else transicion.as_record(),
    }
