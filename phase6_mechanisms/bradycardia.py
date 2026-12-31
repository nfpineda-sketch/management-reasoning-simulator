"""Candidatos ejecutables de la bradicardia: potasio, conducción, transición de ritmo y la reserva ya existente.

Punto 4 del mandato del 2026-12-28. `TD-552` midió el punto de partida: de las cuatro piezas, dos existen
—el **vocabulario** de ritmo, con `complete_av_block` y `paced`, y la **reserva cronotrópica** de la Enmienda 4— y dos
**no**: el potasio es un dato transportado que ningún mecanismo lee (de 2,0 a 9,0 mmol/L la trayectoria es idéntica) y
la conducción no aparece ni una vez en el núcleo.

Este módulo implementa las dos que faltan **como mecanismos comunes**, no como un motor de la bradicardia: el mandato
es explícito en que no se construyan motores independientes por enfermedad. Nada de lo que hay aquí sabe qué familia
lo usa.

LA CADENA, Y POR QUÉ ESE ORDEN
------------------------------
    potasio  ─┐
              ├─→  conducción  ─→  ritmo  ─→  frecuencia  ─→  (el núcleo hace el resto)
    fármaco  ─┘

El potasio y el bloqueo farmacológico **no** actúan sobre la frecuencia: actúan sobre la **conducción**, y es el
estado de conducción el que determina qué ritmo es posible y qué frecuencia puede sostener. Por eso la cadena tiene
ese orden y no uno más corto: una hiperkalemia que bajara la frecuencia «directamente» no podría explicar por qué un
marcapasos la corrige y el calcio no, ni por qué un bloqueo completo no responde a la atropina.

LA RESERVA SE INTEGRA, NO SE DUPLICA
-------------------------------------
La Enmienda 4 ya calcula la reserva que una frecuencia basal tiene (`chronotropic_reserve.reserve_bpm`), y este módulo
la **llama**. Lo que añade es la parte que faltaba: bajo un bloqueo de conducción o un betabloqueo, esa reserva **no
está disponible**, aunque exista. Ésa es la diferencia entre un paciente que no sube la frecuencia porque no le queda
reserva y uno que no la sube porque no puede usarla, y es exactamente lo que el mandato pide representar.

EL POTASIO TIENE DOS LADOS
--------------------------
La hiperkalemia enlentece la conducción; la hipokalemia **no** la enlentece, aumenta la excitabilidad. Un mecanismo de
un solo lado habría sido más simple y habría estado mal, así que la señal de potasio es **dos** señales con un rango
normal entre ellas, y la que alimenta la conducción es sólo la de arriba.
"""
from __future__ import annotations

import dataclasses

SWITCH_POTASSIUM = "potassium_channel"
SWITCH_CONDUCTION = "conduction"
SWITCH_RHYTHM = "rhythm_transition"

#: Los estados de conducción, en orden. No son categorías inventadas: son los que el vocabulario de ritmo del núcleo
#: ya distingue (`sinus` frente a `complete_av_block`) más los intermedios que hacen falta para que la transición sea
#: gradual y reversible en vez de un salto.
CONDUCTION_STATES = ("intact", "slowed", "high_grade", "complete_block")

#: A qué ritmo del núcleo corresponde cada estado. `paced` no está aquí: lo pone una intervención, no la conducción.
RHYTHM_OF_STATE = {"intact": "sinus", "slowed": "sinus", "high_grade": "sinus", "complete_block": "complete_av_block"}

#: Cuánto de la frecuencia intrínseca sostiene cada estado, **provisional**, con tres testigos. Ninguno elegido.
#: En el bloqueo completo la frecuencia no es una fracción de la sinusal: es el escape, y por eso va en bpm absolutos.
CONDUCTION_WITNESSES = {
    "LOW": {"intact": 1.00, "slowed": 0.85, "high_grade": 0.60, "escape_bpm": 45.0},
    "CENTER_REFERENCE": {"intact": 1.00, "slowed": 0.80, "high_grade": 0.50, "escape_bpm": 38.0},
    "HIGH": {"intact": 1.00, "slowed": 0.75, "high_grade": 0.40, "escape_bpm": 30.0},
}

#: El potasio, en mmol/L, **provisional**, con tres testigos. Dos lados y un rango normal entre ellos.
POTASSIUM_WITNESSES = {
    "LOW": {"high_normal": 5.0, "high_severe": 7.5, "low_normal": 3.5, "low_severe": 2.5},
    "CENTER_REFERENCE": {"high_normal": 5.5, "high_severe": 8.0, "low_normal": 3.2, "low_severe": 2.2},
    "HIGH": {"high_normal": 6.0, "high_severe": 8.5, "low_normal": 3.0, "low_severe": 2.0},
}

#: Los cortes del estado de conducción sobre el deterioro total, **provisionales**. Ninguno elegido.
CONDUCTION_CUTS = {"LOW": (0.20, 0.55, 0.85), "CENTER_REFERENCE": (0.25, 0.60, 0.90), "HIGH": (0.30, 0.70, 0.95)}

DEFAULT_WITNESS = "CENTER_REFERENCE"

PROVENANCE = {
    "potassium_mapping": "PROVISIONAL_COMMON_MAPPING_NOT_CHOSEN",
    "conduction_fractions": "PROVISIONAL_COMMON_MAPPING_NOT_CHOSEN",
    "conduction_cuts": "PROVISIONAL_COMMON_CUTS_NOT_CHOSEN",
    "chronotropic_reserve": "THE_CERTIFIED_AMENDMENT_4_FUNCTION_IS_CALLED_NOT_REIMPLEMENTED",
    "rhythm_vocabulary": "THE_CORES_OWN_RhythmCode_UNCHANGED",
}


def _core_conduction():
    """El módulo de conducción del núcleo común. Se lee; no se reimplementa y no se copia su número."""
    from clinical_core import conduction
    return conduction


def _ramp(value: float, normal: float, severe: float, side: str) -> float:
    """La rampa del núcleo, con su propio tipo de mapeo. No se reimplementa."""
    from clinical_core.encephalopathy import HIGH, LOW, SignalMapping, ramp
    return ramp(float(value), SignalMapping(normal, severe), HIGH if side == "high" else LOW)


def potassium_signals(k_mmol_l: float, witness: str = DEFAULT_WITNESS) -> dict:
    """Los **dos** lados del potasio. Sólo el de arriba alimenta la conducción; el de abajo existe y se declara.

    Devolver los dos por separado es el punto: un mecanismo de un solo lado habría estado mal y habría parecido bien.
    """
    if witness not in POTASSIUM_WITNESSES:
        raise ValueError(f"testigo desconocido: {witness!r}; los que hay son {sorted(POTASSIUM_WITNESSES)}")
    w = POTASSIUM_WITNESSES[witness]
    return {
        "hyperkalaemia": _ramp(k_mmol_l, w["high_normal"], w["high_severe"], "high"),
        "hypokalaemia": _ramp(k_mmol_l, w["low_normal"], w["low_severe"], "low"),
    }


#: 2026-12-28. La tercera entrada, hallada **al hacer el mecanismo ejecutable sobre pacientes reales** y no al
#: razonarlo: con sólo potasio y bloqueo farmacológico, un paciente cuyo caso declara un bloqueo AV de tercer grado
#: —con su bloqueo estructural y su escape explícitos— salía con **conducción intacta y ritmo sinusal**. No es que el
#: mecanismo compusiera mal: es que la vía estructural no tenía entrada. Un bloqueo anatómico no es ni una
#: concentración ni un fármaco, y por eso entra aparte y no se suma a ninguno. Este módulo sigue sin nombrar ningún
#: caso: quién declara el bloqueo lo dice la capa de la familia, que es la que lee el banco.
#:
#: RETIRO DE LA RESTATEMENT, 2026-12-31. Estos dos valores los declaraba ESTA capa cuando la vía estructural no
#: existía en ninguna otra parte. Desde la Enmienda 6 el núcleo común los **posee** —`clinical_core/conduction.py`
#: declara `STRUCTURAL_BLOCK_DECLARED = 1.0` y `STRUCTURAL_BLOCK_NOT_DECLARED = 0.0`, y una prueba de AST comprueba
#: sobre su fuente que son las dos ÚNICAS constantes numéricas que ese módulo declara—, así que mantener aquí una
#: segunda declaración del mismo número es andamiaje: dos copias de una definición que, si alguna vez divergieran,
#: harían que la capa y el núcleo dijeran cosas distintas de lo mismo sin que nada lo delatara.
#:
#: Lo que se retira es la DECLARACIÓN, no la vía: los nombres siguen existiendo con el mismo valor y la vía
#: estructural sigue entera en esta capa. Sacarla de aquí es el paso 4 de `CONDUCTION_RETIREMENT`, que sigue
#: bloqueado por la certificación y por una decisión docente, y NO es lo que este retiro hace.
#:
#: Que no mueve ninguna cifra no se promete: se mide por identidad —son el mismo objeto que el del núcleo— y por la
#: fotografía de las cifras de los cuatro pacientes del banco, en `test_transitional_retirement.py`.
STRUCTURAL_BLOCK_NONE = _core_conduction().STRUCTURAL_BLOCK_NOT_DECLARED
#: Lo que un bloqueo estructural DECLARADO aporta al deterioro. No es un candidato con tres testigos porque no es una
#: magnitud a calibrar: el caso dice `block: True` o no lo dice, y cuando lo dice la conducción está interrumpida por
#: definición. Que el valor sea 1,0 no es una elección de escala: es lo que «interrumpida» significa en esta escala.
#: LEÍDO del núcleo desde el 2026-12-31: ver el párrafo de arriba.
STRUCTURAL_BLOCK_DECLARED = _core_conduction().STRUCTURAL_BLOCK_DECLARED


def conduction_impairment(k_mmol_l: float, beta_blockade: float = 0.0, witness: str = DEFAULT_WITNESS,
                          structural_block: float = STRUCTURAL_BLOCK_NONE) -> float:
    """El deterioro de la conducción: hiperkalemia, bloqueo farmacológico y bloqueo estructural, como causas
    independientes.

    Se reutiliza la **misma** composición de `consciousness.independent_composition`, no una segunda: causas que
    enlentecen la conducción por vías distintas no se suman, y una sola de ellas basta para llegar al bloqueo. El
    bloqueo estructural entra con el valor por omisión 0, así que una llamada de dos argumentos da **exactamente** lo
    que daba antes: esta entrada añade una vía, no cambia ninguna.
    """
    from .consciousness import independent_composition
    farmacologico = independent_composition(potassium_signals(k_mmol_l, witness)["hyperkalaemia"],
                                            max(0.0, min(1.0, float(beta_blockade))))
    estructural = max(0.0, min(1.0, float(structural_block)))
    if estructural == 0.0:
        return farmacologico
    return independent_composition(farmacologico, estructural)


def conduction_state(impairment: float, witness: str = DEFAULT_WITNESS) -> str:
    """El estado de conducción que corresponde a un deterioro. Monótono por construcción."""
    cortes = CONDUCTION_CUTS[witness]
    return CONDUCTION_STATES[sum(1 for c in cortes if float(impairment) >= c)]


def available_reserve_bpm(base_rate: float, ceiling_bpm: float, declared, state: str,
                          beta_blockade: float = 0.0, witness: str = DEFAULT_WITNESS) -> float:
    """La reserva **disponible**: la que la Enmienda 4 calcula, menos lo que la conducción y el fármaco le quitan.

    Ésta es la pieza que faltaba. La reserva existe o no existe —eso ya lo dice el núcleo—; lo que no decía nadie es
    si el paciente **puede usarla**. Un bloqueo completo la anula entera, aunque la reserva sea grande.
    """
    from clinical_core import chronotropic_reserve as x4
    reserva = x4.reserve_bpm(float(base_rate), float(ceiling_bpm), declared)
    if state == "complete_block":
        return 0.0
    fraccion = CONDUCTION_WITNESSES[witness][state] if state in CONDUCTION_WITNESSES[witness] else 1.0
    return max(0.0, reserva * fraccion * (1.0 - max(0.0, min(1.0, float(beta_blockade)))))


def sustained_rate_bpm(intrinsic_sinus_bpm: float, state: str, witness: str = DEFAULT_WITNESS,
                       declared_escape_bpm: float | None = None) -> float:
    """La frecuencia que un estado de conducción sostiene. En el bloqueo completo es el **escape**, no una fracción.

    La distinción importa: un escape no escala con la frecuencia sinusal del paciente, porque no viene del nodo
    sinusal. Tratarlo como una fracción habría dado un bloqueo completo más rápido en un paciente taquicárdico.

    `declared_escape_bpm` es el escape que el propio caso declara y, cuando existe, **manda** sobre el del testigo.
    Omitirlo da exactamente lo que esta función daba antes, así que la precedencia añade una entrada y no cambia
    ninguna llamada anterior.
    """
    w = CONDUCTION_WITNESSES[witness]
    if state == "complete_block":
        # 2026-12-28, hallado al correrlo sobre pacientes reales: el escape del TESTIGO es el de un paciente sin
        # nombre, y el banco declara el del paciente concreto (32 /min donde el testigo decía 38). Un escape
        # declarado es un dato del paciente y gana siempre: el del testigo es el que se usa cuando no hay ninguno.
        # Un testigo nunca sobrescribe lo que el caso dice de sí mismo.
        #
        # RETIRO DE LA RESTATEMENT, 2026-12-31. Esa precedencia —«el escape del paciente manda»— la posee desde la
        # Enmienda 6 el núcleo común, en `conduction.escape_rate_bpm`, que además DICE de dónde salió el número.
        # Reescribirla aquí era andamiaje: la misma regla en dos sitios. Se LEE, y la rama declarada devuelve el
        # mismo valor que devolvía —medido, no prometido—. De paso la lectura del núcleo es más estricta que la de
        # aquí, porque un escape declarado no positivo falla cerrado; ninguna llamada del árbol pasa uno.
        #
        # Lo que NO se retira: el respaldo del testigo. El núcleo cae en su bloqueo de referencia ya declarado
        # (30 /min) y esta capa cae en el testigo (45 / 38 / 30), que son dos cosas distintas y sólo una de ellas
        # es del núcleo. Delegar también el respaldo movería la cifra de los testigos LOW y CENTER_REFERENCE, así
        # que no se delega: lo que mueve una cifra no es un retiro.
        if declared_escape_bpm is None:
            return w["escape_bpm"]
        return float(_core_conduction().escape_rate_bpm(declared_escape_bpm)["rate_bpm"])
    return float(intrinsic_sinus_bpm) * w[state]


@dataclasses.dataclass(frozen=True)
class RhythmTransition:
    """Una transición de ritmo explícita: desde dónde, hacia dónde, por qué y en qué minuto."""

    minute: int
    from_rhythm: str
    to_rhythm: str
    conduction_state: str
    because: str

    def as_record(self) -> dict:
        return dataclasses.asdict(self) | {"provenance": PROVENANCE["rhythm_vocabulary"]}


def rhythm_transition(minute: int, current_rhythm_code: str, state: str, enabled: bool = False):
    """La transición, o `None`. **Apagada no devuelve nunca una transición** y el ritmo se queda como está.

    Reversible por construcción: si la conducción mejora, el estado vuelve y la transición de vuelta sale de la misma
    función, sin un camino de retorno aparte que pudiera no ser simétrico.
    """
    if not enabled:
        return None
    destino = RHYTHM_OF_STATE[state]
    if destino == current_rhythm_code:
        return None
    return RhythmTransition(int(minute), current_rhythm_code, destino, state,
                            f"conduction state became {state!r}")


def rhythm_after(transition, current_rhythm, intrinsic_sinus_bpm: float, witness: str = DEFAULT_WITNESS):
    """El `RhythmState` resultante, construido con el **tipo del núcleo** y sus invariantes.

    El núcleo prohíbe por construcción las combinaciones imposibles, así que un resultado incoherente lo rechazaría
    `RhythmState` y no una comprobación de esta capa.
    """
    if transition is None:
        return current_rhythm
    from clinical_core.state import RhythmCode, RhythmState
    frecuencia = sustained_rate_bpm(intrinsic_sinus_bpm, transition.conduction_state, witness)
    return RhythmState(RhythmCode(transition.to_rhythm), frecuencia, current_rhythm.output_factor, True)


def course(k_series, beta_blockade: float = 0.0, intrinsic_sinus_bpm: float = 75.0,
           witness: str = DEFAULT_WITNESS, enabled: bool = False) -> dict:
    """La cadena completa minuto a minuto para una serie de potasio. Apagada devuelve el curso **sin cambios**."""
    estados, frecuencias, deterioros, transiciones = [], [], [], []
    ritmo = "sinus"
    for minuto, k in enumerate(k_series):
        d = conduction_impairment(k, beta_blockade, witness) if enabled else 0.0
        e = conduction_state(d, witness)
        t = rhythm_transition(minuto, ritmo, e, enabled)
        if t is not None:
            ritmo = t.to_rhythm
            transiciones.append(t.as_record())
        deterioros.append(d)
        estados.append(e)
        frecuencias.append(sustained_rate_bpm(intrinsic_sinus_bpm, e, witness) if enabled else intrinsic_sinus_bpm)
    return {"enabled": enabled, "witness": witness if enabled else None, "impairment": tuple(deterioros),
            "state": tuple(estados), "rate_bpm": tuple(frecuencias), "transitions": tuple(transiciones),
            "final_rhythm": ritmo}
