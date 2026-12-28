"""La estabilidad eléctrica de la membrana: por qué el calcio cambia la conducción sin cambiar el potasio.

POR QUÉ EXISTE. El mandato del 2026-12-28, punto 3, pide «investigar el mecanismo por el cual el calcio modifica la
conducción y la estabilidad eléctrica, distinguiéndolo de las intervenciones que modifican la concentración de
potasio», con «candidatos con respaldo fisiológico y bibliográfico». Hasta hoy el calcio estaba declarado como hueco
(`MEMBRANE_STABILISER_WITHOUT_A_CHOSEN_CONDUCTION_EFFECT`) justamente porque mapearlo como si bajara el potasio
habría dado un paciente que mejora por la razón equivocada.

EL MECANISMO. La excitabilidad de una célula cardíaca no la fija el potasio ni el calcio por separado: la fija la
**distancia entre el potencial de reposo y el potencial umbral**. Dos intervenciones actúan sobre esa distancia por
extremos distintos:

* el **potasio** extracelular fija el potencial de **reposo** (relación de Nernst para el K+, que es el ion al que la
  membrana en reposo es más permeable). Al subir el potasio, el reposo se hace **menos negativo** y se acerca al
  umbral. Un reposo menos negativo mantiene **inactivados** los canales rápidos de sodio, y un canal de sodio
  inactivado no participa del ascenso rápido: la conducción se enlentece y el QRS se ensancha. Bajar el potasio
  devuelve el reposo a su sitio, y con él la disponibilidad de los canales de sodio.
* el **calcio** extracelular no cambia el potasio ni el potencial de reposo: desplaza el **umbral** hacia valores
  **menos negativos**. La distancia reposo↔umbral se restablece sin que la concentración de potasio se mueva, y la
  excitabilidad y la velocidad de conducción se recuperan **con el potasio todavía alto**.

Ésa es la distinción que el mandato pide, y es también la razón clínica de que las dos cosas se den a la vez y no
una en lugar de la otra: el calcio compra tiempo sobre la membrana en minutos, y no corrige la causa; lo que baja el
potasio (insulina con glucosa, salbutamol, bicarbonato) tarda más y sí mueve la concentración; y lo que lo saca del
cuerpo (diálisis) es lo único que lo elimina.

QUÉ ES EVIDENCIA Y QUÉ ES DECISIÓN DE MODELADO. Se separan, porque mezclarlas sería presentar una elección como un
hecho:

* **mecanismo establecido** (electrofisiología clásica de libro de texto, no un hallazgo de este proyecto): que el
  potasio extracelular fija el potencial de reposo por la relación de Nernst; que un reposo menos negativo inactiva
  los canales rápidos de sodio y enlentece la conducción; que el calcio desplaza el umbral y restablece la distancia
  reposo↔umbral **sin** cambiar la concentración de potasio; que el efecto del calcio es rápido y transitorio y el
  de los que mueven potasio es más lento y duradero.
* **inferencia razonada**: que la conducción de este simulador se deje describir por una sola cantidad —la distancia
  reposo↔umbral normalizada— en vez de por el curso temporal del potencial de acción.
* **decisión de modelado, NO evidencia**: toda magnitud de abajo. El tamaño del desplazamiento del umbral por dosis,
  la duración del efecto y la forma de la caída son **candidatos de esta capa**, con tres testigos y **ninguno
  elegido**. Que el mecanismo esté establecido no elige ninguno de esos números.

QUÉ NO HACE. No baja el potasio —una prueba lo exige—, no elige ninguna magnitud, no escribe ningún canal, no toca
`clinical_core/` y no está validado clínicamente. Sólo calcula.
"""
from __future__ import annotations

import dataclasses

#: Los tres estados en que esta capa puede estar respecto del potasio de un paciente. Son TRES, y la diferencia es
#: material: el mandato del 2026-12-28 lo dice —«la ausencia de un valor de potasio en un caso no equivale a un
#: potasio normal»—. Un dato desconocido no es un dato normal, y un estado candidato no es un dato.
K_UNKNOWN = "UNKNOWN_NOT_A_NORMAL_VALUE"
K_DECLARED = "DECLARED_BY_THE_CASE"
K_CANDIDATE = "CANDIDATE_PHYSIOLOGICAL_STATE_OF_THIS_LAYER"
K_STATES = (K_UNKNOWN, K_DECLARED, K_CANDIDATE)

#: El potencial de reposo (mV) en el extremo normal del potasio, y el umbral en ausencia de desplazamiento. Son la
#: referencia desde la que se mide la DISTANCIA, que es lo único que esta capa usa; no son una predicción del
#: potencial de un paciente.
REFERENCE_RESTING_MV = -90.0
REFERENCE_THRESHOLD_MV = -70.0
#: La distancia de referencia: 20 mV. Todo lo demás se expresa como fracción de ésta, para que la lectura no dependa
#: de que estos dos números sean los correctos para un paciente concreto.
REFERENCE_GAP_MV = REFERENCE_THRESHOLD_MV - REFERENCE_RESTING_MV

PROVISIONAL = "PROVISIONAL_CANDIDATE_OF_THIS_LAYER_NOT_A_CHOSEN_MAGNITUDE"
ESTABLISHED = "ESTABLISHED_MECHANISM_CLASSIC_ELECTROPHYSIOLOGY"
REASONED = "REASONED_INFERENCE_OF_THIS_LAYER"

#: Cuánto sube el potencial de reposo por cada mmol/L de potasio por encima del extremo normal, en mV. La DIRECCIÓN
#: y el que exista son mecanismo establecido; la pendiente es decisión de modelado, con tres testigos.
RESTING_SHIFT_MV_PER_MMOL = {"LOW": 2.0, "CENTER_REFERENCE": 3.0, "HIGH": 4.5}
#: El potasio por encima del cual el reposo empieza a moverse. Decisión de modelado.
RESTING_SHIFT_STARTS_AT_MMOL = 5.5

#: Cuánto desplaza el calcio el umbral, en mV, por dosis estándar. Que lo desplace hacia valores menos negativos es
#: mecanismo establecido; cuánto, es decisión de modelado.
THRESHOLD_SHIFT_MV = {"LOW": 4.0, "CENTER_REFERENCE": 7.0, "HIGH": 10.0}
#: Minutos hasta el efecto pleno y minutos de duración. Que sea rápido y transitorio es mecanismo establecido; estos
#: dos números son decisión de modelado.
CALCIUM_ONSET_MIN = 2
CALCIUM_DURATION_MIN = {"LOW": 20, "CENTER_REFERENCE": 35, "HIGH": 60}

WITNESS_NAMES = ("LOW", "CENTER_REFERENCE", "HIGH")
DEFAULT_WITNESS = "CENTER_REFERENCE"

#: Qué es cada cosa, dicho junto a cada cosa. Una fila por cantidad; una cantidad sin fila no se usa.
GROUNDING: dict = {
    "resting_potential_follows_potassium": ESTABLISHED,
    "less_negative_resting_inactivates_fast_sodium": ESTABLISHED,
    "calcium_shifts_threshold_not_potassium": ESTABLISHED,
    "calcium_is_fast_and_transient": ESTABLISHED,
    "excitability_reduces_to_the_resting_threshold_gap": REASONED,
    "resting_shift_slope": PROVISIONAL,
    "resting_shift_starts_at": PROVISIONAL,
    "threshold_shift_size": PROVISIONAL,
    "calcium_onset_and_duration": PROVISIONAL,
}


class MembraneError(ValueError):
    """Una lectura de membrana que no se puede hacer como está pedida."""


def resting_potential_mv(k_mmol_l: float, witness: str = DEFAULT_WITNESS) -> float:
    """El potencial de reposo que corresponde a un potasio. Menos negativo cuanto más alto el potasio."""
    if witness not in RESTING_SHIFT_MV_PER_MMOL:
        raise MembraneError(f"testigo desconocido: {witness!r}")
    exceso = max(0.0, float(k_mmol_l) - RESTING_SHIFT_STARTS_AT_MMOL)
    return REFERENCE_RESTING_MV + exceso * RESTING_SHIFT_MV_PER_MMOL[witness]


def threshold_potential_mv(calcium_effect: float = 0.0, witness: str = DEFAULT_WITNESS) -> float:
    """El potencial umbral, desplazado por el calcio. `calcium_effect` va de 0 (nada) a 1 (efecto pleno)."""
    if witness not in THRESHOLD_SHIFT_MV:
        raise MembraneError(f"testigo desconocido: {witness!r}")
    fraccion = max(0.0, min(1.0, float(calcium_effect)))
    return REFERENCE_THRESHOLD_MV + fraccion * THRESHOLD_SHIFT_MV[witness]


def calcium_effect_at(minute_given: int | None, minute_now: int, witness: str = DEFAULT_WITNESS) -> float:
    """La fracción del efecto del calcio en un minuto dado: sube al inicio, se sostiene y cae. 0 si no se dio.

    Que suba rápido y se agote es mecanismo establecido. El cuándo exacto es decisión de modelado.
    """
    if minute_given is None:
        return 0.0
    if witness not in CALCIUM_DURATION_MIN:
        raise MembraneError(f"testigo desconocido: {witness!r}")
    transcurrido = int(minute_now) - int(minute_given)
    if transcurrido < 0:
        return 0.0
    duracion = CALCIUM_DURATION_MIN[witness]
    if transcurrido >= duracion:
        return 0.0
    if transcurrido < CALCIUM_ONSET_MIN:
        return transcurrido / float(CALCIUM_ONSET_MIN)
    return 1.0


def excitability_gap(k_mmol_l: float, calcium_effect: float = 0.0, witness: str = DEFAULT_WITNESS) -> dict:
    """La distancia reposo↔umbral, que es lo que determina la excitabilidad, con sus dos extremos por separado.

    `normalised` es 1,0 cuando la distancia es la de referencia y baja hacia 0 cuando el reposo alcanza el umbral.
    Devolver los dos potenciales aparte es lo que permite ver que el calcio mueve UNO y el potasio el OTRO.

    LA DISTANCIA NO PASA DE LA DE REFERENCIA, y la razón es fisiológica, no un parámetro. El calcio **restablece** la
    excitabilidad hacia lo normal; no crea una conducción mejor que la normal. Sin el tope, con calcio pleno sobre un
    potasio de 7,6 la distancia salía 20,7 mV contra los 20,0 de referencia, y una lectura de 20,7 dice algo que no
    ocurre. El tope reutiliza `REFERENCE_GAP_MV`, que ya estaba declarada: no se introduce ninguna magnitud nueva, y
    `gap_mv_uncapped` conserva el valor sin topar para que el tope sea visible y no silencioso.

    EL SUSTRATO QUE PERSISTE se devuelve aparte, y es la pieza que el tope deja ver. `resting_deviation_mv` es cuánto
    sigue el reposo lejos del de un potasio normal, y el calcio **no la mueve**: a potasio 7,6 vale 6,3 mV con calcio
    y sin él. Es lo que impide leer un deterioro de 0,000 como «el problema está resuelto»: la conducción está
    restablecida y el sustrato no está corregido. Tampoco es una magnitud nueva: sale de `resting_potential_mv`, que
    ya se calculaba, contra `REFERENCE_RESTING_MV`, que ya estaba declarada.
    """
    reposo = resting_potential_mv(k_mmol_l, witness)
    umbral = threshold_potential_mv(calcium_effect, witness)
    sin_topar = umbral - reposo
    distancia = min(sin_topar, REFERENCE_GAP_MV)
    return {
        "potassium_mmol_l": float(k_mmol_l),
        "resting_mv": reposo,
        "threshold_mv": umbral,
        "gap_mv": distancia,
        "gap_mv_uncapped": sin_topar,
        "gap_was_capped": sin_topar > REFERENCE_GAP_MV + 1e-9,
        # el sustrato: cuánto sigue el reposo lejos de lo normal. El calcio NO lo mueve.
        "resting_deviation_mv": round(reposo - REFERENCE_RESTING_MV, 6),
        "substrate_is_corrected": abs(reposo - REFERENCE_RESTING_MV) <= 1e-9,
        "normalised": max(0.0, min(1.0, distancia / REFERENCE_GAP_MV)),
        "resting_moved_by": "potassium",
        "threshold_moved_by": "calcium",
        "witness": witness,
    }


def conduction_impairment_from_membrane(k_mmol_l: float, calcium_effect: float = 0.0,
                                        witness: str = DEFAULT_WITNESS) -> float:
    """El deterioro de la conducción que la membrana explica: lo que la distancia reposo↔umbral ha perdido.

    Es la MISMA escala 0–1 que `bradycardia.conduction_impairment` usa para sus otras vías, para que puedan componerse
    como causas independientes en vez de sumarse. No la reemplaza: le da a la vía del potasio un sustrato con el que
    el calcio pueda interactuar, que es lo que antes no existía.
    """
    return 1.0 - excitability_gap(k_mmol_l, calcium_effect, witness)["normalised"]


@dataclasses.dataclass(frozen=True)
class CalciumDose:
    """Una dosis de calcio dada en un minuto. No cambia el potasio: una prueba lo exige."""

    minute: int
    agent: str = "calcium_chloride"
    #: Lo que esta dosis NO hace, dicho en el objeto para que no se pierda al leerlo.
    changes_potassium: bool = False

    def __post_init__(self):
        if self.changes_potassium:
            raise MembraneError("el calcio no cambia la concentración de potasio: ésa es la distinción del mecanismo")

    def effect_at(self, minute_now: int, witness: str = DEFAULT_WITNESS) -> float:
        return calcium_effect_at(self.minute, minute_now, witness)


#: **Decisión clínica abierta, hallada al medir y no al razonar.** Esta capa y la rampa de potasio ya publicada
#: (`bradycardia.potassium_signals`) son DOS lecturas de la misma cantidad —cuánto deteriora el potasio la
#: conducción— y **no coinciden**. Coinciden en el umbral (5,5 mmol/L, cero las dos) y divergen cada vez más:
#:
#:     K      rampa previa   membrana LOW  CENTER  HIGH
#:     6,5    0,400          0,100         0,150   0,225
#:     7,6    0,840          0,210         0,315   0,473
#:     8,5    1,000          0,300         0,450   0,675
#:     9,0    1,000          0,350         0,525   0,787
#:
#: La rampa previa **satura** en bloqueo completo desde 8,0 mmol/L; **ningún testigo de la membrana** llega a bloqueo
#: completo ni siquiera en el límite superior del canal (9,0 mmol/L): el más agresivo se queda en grado alto. Un
#: potasio de 9,0 sí puede producir bloqueo completo y paro, así que es probable que la membrana sea demasiado suave
#: en el extremo alto —pero corregirla exige **elegir** la pendiente, el inicio o la referencia, y eso es una decisión
#: clínica que esta capa no toma—. Las dos lecturas se conservan, medibles lado a lado, y **ninguna se elige aquí**.
TWO_READINGS_OF_THE_SAME_QUANTITY: dict = {
    "what": "cuánto deteriora el potasio la conducción",
    "readings": ("phase6_mechanisms.bradycardia.potassium_signals (rampa, ya publicada)",
                 "phase6_mechanisms.membrane_excitability (distancia reposo↔umbral, esta capa)"),
    "they_agree_on": "el umbral: las dos valen cero hasta 5,5 mmol/L",
    "they_disagree_on": ("la magnitud por encima del umbral y, sobre todo, el extremo alto: la rampa satura en "
                         "bloqueo completo desde 8,0 y ningún testigo de la membrana llega a bloqueo completo a 9,0"),
    "why_the_membrane_exists_anyway": ("la rampa no tiene dónde poner el calcio: el calcio desplaza el umbral, y una "
                                       "rampa de concentración no tiene umbral que desplazar"),
    "decision_needed": ("cuál de las dos describe la conducción bajo hiperkalemia, o si la membrana necesita otra "
                        "pendiente. Exige elegir una magnitud: es una decisión clínica, no técnica"),
    "chosen": None,
    "this_layer_does_not_choose": True,
}


#: QUÉ ES, EXACTAMENTE, LA VARIABLE QUE PASA DE 0,315 A 0,000 (mandato del 2026-12-28, punto 4).
#:
#: La pregunta tenía que contestarse antes de promoverla, y la respuesta es una de las cuatro que el mandato ofrecía:
#: es un **deterioro instantáneo**, no una recuperación, no un deterioro acumulado y no una carga de bloqueo.
WHAT_THE_CONDUCTION_VARIABLE_IS = {
    "name": "conduction_impairment",
    "range": "0 a 1, adimensional",
    "zero_means": "la distancia reposo↔umbral es la de referencia: la conducción NO está deteriorada en ese minuto",
    "one_means": "el reposo alcanzó el umbral: bloqueo completo",
    "quantity": ("el DÉFICIT INSTANTÁNEO de la distancia reposo↔umbral respecto de la de referencia, normalizado y "
                 "topado en 0. Es un estado del minuto, no una historia"),
    "it_is_not": {
        "recuperación": ("no mide mejoría: mide deterioro. Que baje a 0 dice que en ese minuto no hay deterioro, no "
                         "que el paciente se recuperó"),
        "deterioro acumulado": "no acumula nada; cada minuto se calcula entero desde el potasio y el calcio de ese minuto",
        "carga de bloqueo": ("no es una carga que se vaya descargando con una constante de tiempo, como sí lo son la "
                             "carga sistémica o la cerebral. Es instantánea y sin memoria"),
        "el estado del paciente": ("el paciente con potasio 7,6 y calcio pleno tiene deterioro 0,000 y sigue teniendo "
                                   "potasio 7,6. Lo que persiste se lee en `resting_deviation_mv`, no aquí"),
    },
    "why_it_returns_to_0_315_at_minute_40": ("porque el efecto del calcio se agotó y la distancia volvió a ser la "
                                             "que el potasio impone. No es una recaída modelada: es la MISMA cuenta "
                                             "con el calcio en 0"),
    "the_pair_that_must_be_read_together": ("`conduction_impairment` dice si la conducción está deteriorada AHORA; "
                                            "`resting_deviation_mv` dice si el sustrato sigue alterado. Con calcio "
                                            "pleno sobre potasio 7,6 valen 0,000 y 6,3 mV: conducción restablecida, "
                                            "sustrato NO corregido. Leer sólo la primera es la lectura peligrosa"),
}


def conduction_variable_meaning() -> dict:
    """La semántica, para que una prueba la pueda exigir en vez de que viva sólo en un documento."""
    return dict(WHAT_THE_CONDUCTION_VARIABLE_IS)


def what_this_is_not() -> tuple:
    return (
        "una elección de magnitud: las cuatro cantidades son candidatas con tres testigos y ninguno elegido",
        "una validación clínica",
        "una intervención que baje el potasio",
        "una predicción del potencial de membrana de un paciente concreto",
        "autoridad: nada de esto escribe un canal ni llega a ninguna pantalla",
    )
