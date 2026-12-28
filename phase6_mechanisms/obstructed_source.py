"""CÓLICO RENAL INFECTADO: EL CONTROL DE LA FUENTE TRAS UNA OBSTRUCCIÓN (decisión docente del 2026-12-28, punto 5).

QUÉ AUTORIZÓ. «Autorizo desarrollar la representación candidata del control de la fuente. Separa la logística de la
intervención, el efecto antimicrobiano, el control de la fuente y la respuesta fisiológica posterior. No fuerces una
recuperación inmediata para que ocurra dentro de los 60 minutos del encuentro. Si el horizonte temporal resulta
insuficiente para observar determinados efectos, estudia cómo representar esa evolución de manera coherente.»

LO QUE EL MOTOR HEREDADO HACE HOY, Y LO QUE DICE DE SÍ MISMO
------------------------------------------------------------
`family_engine.py` tiene, para la obstrucción infectada, dos líneas y un comentario que se explica solo:

    antibiotic_effect = 0 if elapsed_abx < 60 else .0022 * f["antibiotic_exposure"]
    # An antibiotic reaches an obstructed collecting system poorly, and this engine does not decompress anything:
    # a referral is recorded, never its result. So treatment slows the course and cannot turn it.
    f["circulation"] += .0032 - antibiotic_effect

Tres consecuencias, **medidas** y no supuestas:
  * dentro de los 60 minutos del encuentro, `elapsed_abx < 60` siempre, así que el antibiótico **no hace nada**;
  * aun pasados los 60, su efecto máximo (0,0022) es **menor** que el deterioro (0,0032): frena y no da vuelta;
  * la interconsulta se **registra** y su resultado no existe: no hay control de la fuente en ninguna parte.

LAS CUATRO COSAS SEPARADAS, QUE EL MOTOR HEREDADO TIENE EN UNA
---------------------------------------------------------------
  1 `logistics`                 cuánto tarda la intervención en ocurrir: aceptar la interconsulta, quirófano o sala,
                                traslado. En minutos, con sus etapas, y **ninguna** de ellas es fisiología.
  2 `antimicrobial_effect`      el efecto del antibiótico, que depende de si el sistema está drenado o no. Es la
                                frase del motor heredado («reaches an obstructed collecting system poorly») leída
                                como una **condición** y no como una constante.
  3 `source_control`            lo que la descompresión hace: la obstrucción deja de serlo. Es lo que el motor
                                heredado no tiene.
  4 `physiological_response`    la respuesta posterior, que **no es inmediata** y tiene su propia constante de
                                tiempo. La decisión lo pidió con esas palabras.

EL HORIZONTE DE 60 MINUTOS: SE REPRESENTA, NO SE FUERZA
--------------------------------------------------------
La decisión prohibió forzar la recuperación dentro de la hora. Aquí la respuesta fisiológica tiene su constante y
**cae donde cae**: `horizon_report` dice, para cada efecto, si se alcanza a ver dentro del encuentro, y cuándo
ocurriría si no. Un efecto que el encuentro no alcanza a mostrar queda `BEYOND_THE_ENCOUNTER_HORIZON` con su minuto,
y eso es una representación coherente de la evolución —no un recorte—: el encuentro termina, el curso no.

LO QUE NO HACE. No edita `clinical_core/` ni `family_engine.py`, no enciende nada por omisión, no alcanza ninguna
pantalla, no concede autoridad y no valida nada clínicamente. Ninguna magnitud está elegida.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

STATUS = "EXPERIMENTAL_CANDIDATE_OFF_BY_DEFAULT_NOT_CLINICALLY_VALIDATED"
BEYOND = "BEYOND_THE_ENCOUNTER_HORIZON"
ENCOUNTER_MINUTES = 60

#: 1 · LOGÍSTICA. Las etapas entre pedir la intervención y que ocurra. Minutos, **candidatos**, y ninguno es
#: fisiología: son el tiempo del hospital, y por eso viven aparte.
LOGISTICS_STAGES: tuple = (
    ("consult_accepted", 10),
    ("suite_or_or_available", 20),
    ("patient_transferred", 10),
    ("decompression_performed", 15),
)
LOGISTICS_CANDIDATES: dict = {
    "URGENT_INTERVENTIONAL_RADIOLOGY_IN_HOUSE": 35,
    "CENTER_REFERENCE": sum(minutos for _etapa, minutos in LOGISTICS_STAGES),   # 55
    "UROLOGY_FROM_HOME_AT_NIGHT": 95,
}

#: 2 · EFECTO ANTIMICROBIANO. Lo mismo que el motor heredado, pero **condicionado al drenaje**: la frase del motor
#: dice que un antibiótico llega mal a un sistema obstruido, y aquí esa frase es la condición.
ABX_EFFECT_OBSTRUCTED = 0.0022          # el número del motor heredado, por litro de exposición
ABX_EFFECT_DRAINED = 0.0070            # PROVISIONAL de esta capa: el mismo antibiótico, en un sistema abierto
ABX_ONSET_MIN = 60                     # el umbral del motor heredado, conservado

#: 3 · CONTROL DE LA FUENTE. Lo que la descompresión deja de obstrucción.
SOURCE_CONTROL_CANDIDATES: dict = {
    "nephrostomy": 0.05,
    "ureteral_stent": 0.15,
    "spontaneous_passage": 0.40,
    "none": 1.00,
}

#: 4 · RESPUESTA FISIOLÓGICA. La constante de tiempo de la recuperación una vez drenado. **No es inmediata**, y la
#: decisión prohibió expresamente forzarla dentro de la hora.
RECOVERY_TAU_MIN_CANDIDATES: dict = {"FAST": 45.0, "CENTER_REFERENCE": 90.0, "SLOW": 180.0}

#: El deterioro por minuto de la obstrucción infectada sin tratar, tal como el motor heredado lo publica.
UNTREATED_DECLINE_PER_MIN = 0.0032

PROVENANCE = {
    "the_four": ("logistics", "antimicrobial_effect", "source_control", "physiological_response"),
    "legacy_sentence": "family_engine.py: 'a referral is recorded, never its result'",
    "abx_effect_obstructed": "THE_LEGACY_NUMBER_0_0022_UNCHANGED",
    "abx_effect_drained": "PROVISIONAL_FROM_THIS_LAYER_NOT_CHOSEN",
    "recovery_tau": "THREE_CANDIDATES_NONE_CHOSEN_RECOVERY_IS_NOT_FORCED_INTO_THE_HOUR",
    "legacy_engine_edited": "NO",
    "core_edited": "NO",
}


# -- 1 · la logística: el tiempo del hospital, que no es fisiología ------------------------------------------------

def logistics(requested_at: int, *, pathway: str = "CENTER_REFERENCE") -> dict:
    """Cuándo ocurre de verdad la descompresión que se pidió en el minuto `requested_at`.

    Devuelve las etapas una por una: que el residente pida la interconsulta **no** es que la fuente se controle, y
    separar las etapas es lo que permite decir en qué etapa se quedó el encuentro.
    """
    if str(pathway) not in LOGISTICS_CANDIDATES:
        raise ValueError(f"{pathway!r} no es una vía logística: {sorted(LOGISTICS_CANDIDATES)}")
    total = int(LOGISTICS_CANDIDATES[str(pathway)])
    escala = total / float(sum(m for _e, m in LOGISTICS_STAGES))
    reloj = int(requested_at)
    etapas = []
    for etapa, minutos in LOGISTICS_STAGES:
        reloj += int(round(minutos * escala))
        etapas.append({"stage": etapa, "at_minute": reloj})
    return {"pathway": str(pathway), "requested_at": int(requested_at), "stages": tuple(etapas),
            "decompressed_at": reloj, "is_physiology": False,
            "within_the_encounter": reloj <= ENCOUNTER_MINUTES}


# -- 2 · el efecto antimicrobiano: condicionado al drenaje ---------------------------------------------------------

def antimicrobial_effect(exposure: float, *, minutes_since_first_dose: int, drained: bool) -> dict:
    """El efecto del antibiótico, con la condición que la frase del motor heredado describe y él no aplica."""
    if int(minutes_since_first_dose) < ABX_ONSET_MIN:
        return {"effect_per_min": 0.0, "why": "antes del umbral de inicio que el motor heredado ya publica",
                "drained": bool(drained), "beats_the_decline": False}
    por_litro = ABX_EFFECT_DRAINED if drained else ABX_EFFECT_OBSTRUCTED
    efecto = float(por_litro) * float(exposure)
    return {"effect_per_min": efecto, "per_litre": por_litro, "drained": bool(drained),
            "beats_the_decline": efecto > UNTREATED_DECLINE_PER_MIN,
            "why": ("un sistema drenado recibe el antibiótico" if drained
                    else "un antibiótico llega mal a un sistema obstruido: la frase del motor heredado, aplicada")}


# -- 3 · el control de la fuente -----------------------------------------------------------------------------------

def source_control(measure: str) -> dict:
    clave = str(measure)
    if clave not in SOURCE_CONTROL_CANDIDATES:
        raise ValueError(f"{measure!r} no es una medida: {sorted(SOURCE_CONTROL_CANDIDATES)}")
    residual = float(SOURCE_CONTROL_CANDIDATES[clave])
    return {"measure": clave, "residual_obstruction": residual, "drains_the_system": residual < 0.5,
            "status": "CANDIDATE_NOT_ADOPTED"}


# -- 4 · la respuesta fisiológica: su propia constante, sin forzarla -------------------------------------------------

def physiological_response(minutes_since_decompression: int, *, tau: str = "CENTER_REFERENCE") -> float:
    """La fracción de la recuperación alcanzada. Exponencial con su constante: **no** salta a 1 al drenar."""
    if str(tau) not in RECOVERY_TAU_MIN_CANDIDATES:
        raise ValueError(f"{tau!r} no es una constante candidata: {sorted(RECOVERY_TAU_MIN_CANDIDATES)}")
    transcurrido = max(int(minutes_since_decompression), 0)
    return 1.0 - math.exp(-transcurrido / float(RECOVERY_TAU_MIN_CANDIDATES[str(tau)]))


@dataclass(frozen=True)
class Minute:
    minute: int
    obstruction_residual: float
    abx_effect_per_min: float
    net_per_min: float
    recovered_fraction: float
    decompressed: bool


def course(*, antibiotic_at: int | None = None, exposure: float = 1.0, requested_at: int | None = None,
           measure: str = "none", pathway: str = "CENTER_REFERENCE", tau: str = "CENTER_REFERENCE",
           minutes: int = 240) -> tuple:
    """El curso con las cuatro cosas separadas dentro de cada minuto. El horizonte **por omisión pasa de la hora**:
    ver el curso entero es lo que permite decir qué parte de él el encuentro no alcanza."""
    plan = logistics(requested_at, pathway=pathway) if requested_at is not None else None
    drenaje = plan["decompressed_at"] if plan else None
    residual_tras = float(SOURCE_CONTROL_CANDIDATES[str(measure)])
    curso = []
    for minuto in range(int(minutes) + 1):
        drenado = drenaje is not None and minuto >= int(drenaje) and residual_tras < 0.5
        residual = residual_tras if (drenaje is not None and minuto >= int(drenaje)) else 1.0
        desde_abx = -1 if antibiotic_at is None else minuto - int(antibiotic_at)
        abx = antimicrobial_effect(exposure, minutes_since_first_dose=desde_abx,
                                   drained=drenado)["effect_per_min"] if desde_abx >= 0 else 0.0
        recuperado = (physiological_response(minuto - int(drenaje), tau=tau)
                      if drenado else 0.0)
        neto = UNTREATED_DECLINE_PER_MIN * residual - abx
        curso.append(Minute(minute=minuto, obstruction_residual=residual, abx_effect_per_min=abx,
                            net_per_min=neto, recovered_fraction=recuperado, decompressed=drenado))
    return tuple(curso)


def horizon_report(course_, *, horizon: int = ENCOUNTER_MINUTES) -> dict:
    """Qué efectos caben en el encuentro y cuáles no, **con su minuto** en vez de recortados.

    Esto es lo que la decisión pidió: «si el horizonte temporal resulta insuficiente para observar determinados
    efectos, estudia cómo representar esa evolución de manera coherente».
    """
    def _primero(predicado):
        return next((m.minute for m in course_ if predicado(m)), None)

    hitos = {
        "decompression": _primero(lambda m: m.decompressed),
        "antibiotic_effective": _primero(lambda m: m.abx_effect_per_min > 0.0),
        "net_course_turns": _primero(lambda m: m.net_per_min <= 0.0),
        "half_recovered": _primero(lambda m: m.recovered_fraction >= 0.5),
    }
    return {"horizon": int(horizon),
            "milestones": {nombre: {"minute": minuto,
                                    "visible_in_the_encounter": minuto is not None and minuto <= int(horizon),
                                    "label": None if (minuto is not None and minuto <= int(horizon)) else BEYOND}
                           for nombre, minuto in hitos.items()},
            "the_encounter_ends_the_course_does_not": True,
            "recovery_was_not_forced_into_the_hour": True}


def compare(**kwargs) -> dict:
    """Las cuatro trayectorias de esta familia, con el mismo horizonte y la misma exposición."""
    caminos = {
        "analgesia_only": {},
        "antibiotic_only": {"antibiotic_at": 15},
        "antibiotic_and_referral_not_reached": {"antibiotic_at": 15, "requested_at": 20, "measure": "none"},
        "antibiotic_and_decompression": {"antibiotic_at": 15, "requested_at": 20, "measure": "nephrostomy"},
    }
    salida = {}
    for nombre, extra in caminos.items():
        curso = course(**{**kwargs, **extra})
        salida[nombre] = {"course": curso, "final": curso[-1], "horizon": horizon_report(curso)}
    return salida
