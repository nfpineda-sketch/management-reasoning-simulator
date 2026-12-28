"""TRAUMA Y HEMOTÓRAX: CINCO CANTIDADES SEPARADAS (decisión docente del 2026-12-28, punto 4).

QUÉ AUTORIZÓ. «Continúa desarrollando los mecanismos candidatos. No adoptes el residual torácico de 0,55 como
definitivo. Diferencia explícitamente: la pérdida sanguínea · el efecto del drenaje · el control de la fuente
hemorrágica · la reposición de volumen y contenido de oxígeno · la evolución posterior de la perfusión. Compara
trayectorias y sensibilidad. Las fronteras de arresto observadas son resultados experimentales, no resultados
clínicamente validados.»

POR QUÉ CINCO Y NO UNA
----------------------
`trauma_hemorrhage.py`, el motor heredado, tiene **un** número por medida: `RESIDUAL_AFTER_CONTROL["thoracic"] =
0.55`. Ese 0,55 carga a la vez tres cosas distintas —que un tubo drena lo acumulado, que un tubo **no** cierra el
vaso que sangra, y que algunos hemotórax sí se detienen al reexpandir el pulmón— y por eso no se puede ni discutir
ni calibrar: no hay dónde tocarlo. Aquí las cinco cantidades que la decisión nombra son **cinco funciones
separadas**, cada una con su propia unidad y su propia procedencia:

  1 `blood_loss_ml_per_min`     la pérdida, en mL/min, del vaso que sangra. **No** la cambia el tubo.
  2 `drainage_effect`           lo que el tubo hace: saca lo acumulado y reexpande. En mL drenados y en fracción
                                de pulmón recuperada. **No** toca la pérdida.
  3 `source_control`            lo que cierra el vaso: toracotomía, embolización, o la reexpansión misma cuando el
                                sangrado era del parénquima o de un vaso pequeño. En fracción de pérdida residual.
  4 `replacement`               dos cosas que el motor heredado mezcla en una: los mL de volumen que entran y el
                                **contenido de oxígeno** que entra con ellos. Un litro de cristaloide repone lo
                                primero y **baja** lo segundo.
  5 `perfusion_course`          la evolución posterior: lo que las cuatro anteriores dejan, minuto a minuto.

Separarlas tiene una consecuencia medible y no decorativa: con el tubo puesto y **sin** control de la fuente, la
pérdida sigue igual, y eso es exactamente lo que el 0,55 del motor heredado **no** puede representar.

EL 0,55 NO SE ADOPTA
--------------------
`THORACIC_RESIDUAL_CANDIDATES` tiene **tres** candidatos con su razonamiento, y el 0,55 heredado queda como uno de
ellos, marcado `LEGACY_REFERENCE_NOT_ADOPTED`. Las trayectorias se comparan bajo los tres. Ninguno elegido.

LAS FRONTERAS DE ARRESTO SON EXPERIMENTALES
-------------------------------------------
`arrest_boundary` devuelve el minuto en que el déficit acumulado cruza `ARREST_DEFICIT_FRACTION`, y lo devuelve
**rotulado** `EXPERIMENTAL_RESULT_NOT_CLINICALLY_VALIDATED`. Es una consecuencia aritmética de las cinco cantidades,
no un hallazgo clínico, y el rótulo viaja dentro del resultado para que no se pueda citar sin él.

LO QUE NO HACE. No edita `clinical_core/` ni el motor heredado, no enciende nada por omisión, no alcanza ninguna
pantalla, no concede autoridad y no valida nada clínicamente.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

STATUS = "EXPERIMENTAL_CANDIDATE_OFF_BY_DEFAULT_NOT_CLINICALLY_VALIDATED"
ARREST_LABEL = "EXPERIMENTAL_RESULT_NOT_CLINICALLY_VALIDATED"

#: Los tres candidatos del residual torácico tras poner un tubo **sin** control quirúrgico de la fuente. El 0,55
#: heredado queda entre ellos y **no se adopta**: la decisión del 2026-12-28 lo dijo con esas palabras.
THORACIC_RESIDUAL_CANDIDATES: dict = {
    "LEGACY_REFERENCE_NOT_ADOPTED": {
        "residual": 0.55,
        "why": "el número que `trauma_hemorrhage.RESIDUAL_AFTER_CONTROL['thoracic']` trae desde `P2F-1`; mezcla "
               "drenaje, no-cierre del vaso y reexpansión en un solo valor",
        "separates_the_five": False,
    },
    "DRAINAGE_DOES_NOT_CLOSE_THE_VESSEL": {
        "residual": 1.00,
        "why": "un tubo saca lo acumulado y reexpande; no cierra el vaso que sangra. Con la pérdida y el drenaje "
               "separados, el drenaje solo deja la pérdida **intacta** y es el control de la fuente el que la baja",
        "separates_the_five": True,
    },
    "REEXPANSION_TAMPONADES_A_PARENCHYMAL_SOURCE": {
        "residual": 0.35,
        "why": "cuando la fuente es parénquima o un vaso pequeño, reexpandir el pulmón sí reduce la pérdida; es un "
               "efecto de la reexpansión, no del drenaje, y por eso vive en el control de la fuente",
        "separates_the_five": True,
    },
}

#: Lo que cada medida de control de la fuente deja de pérdida. **Candidatos**, y la decisión de cuál rige es docente.
SOURCE_CONTROL_CANDIDATES: dict = {
    "thoracotomy": 0.05,
    "embolization": 0.15,
    "reexpansion_only": 0.35,            # el mismo de `REEXPANSION_TAMPONADES_A_PARENCHYMAL_SOURCE`
    "none": 1.00,
}

#: Contenido de oxígeno. Un gramo de hemoglobina lleva 1,34 mL de O2 por gramo saturado: es física, no una elección.
ML_O2_PER_G_HB = 1.34
#: Hemoglobina que trae una unidad de glóbulos. PROVISIONAL de esta capa.
G_HB_PER_UNIT = 50.0
#: Lo que un litro de cristaloide diluye. PROVISIONAL de esta capa.
HB_DILUTION_G_PER_L_CRYSTALLOID = 4.0

PROVENANCE = {
    "the_five": ("blood_loss", "drainage_effect", "source_control", "replacement", "perfusion_course"),
    "thoracic_residual": "THREE_CANDIDATES_THE_LEGACY_0_55_AMONG_THEM_NONE_ADOPTED",
    "arrest_boundary": ARREST_LABEL,
    "ml_o2_per_g_hb": "PHYSICS_1_34_ML_PER_GRAM_NOT_A_CHOICE",
    "g_hb_per_unit": "PROVISIONAL_FROM_THIS_LAYER",
    "legacy_engine_edited": "NO",
    "core_edited": "NO",
}


def _legacy():
    import trauma_hemorrhage
    return trauma_hemorrhage


# -- 1 · la pérdida sanguínea: lo que el vaso pierde, y lo que NO la cambia ----------------------------------------

def blood_loss_ml_per_min(sources, *, source_controlled_by: str = "none", txa_at: int | None = None,
                          minute: int = 0, drained: bool = False) -> float:
    """La pérdida en mL/min. **`drained` no aparece en la cuenta**, y eso es el punto de separar las cinco.

    `drained` se acepta como argumento a propósito: que esté y no se use es lo que una prueba puede comprobar, y es
    más fuerte que decirlo en un comentario.
    """
    legado = _legacy()
    bruta = sum(float(legado.BLEED_ML_PER_MIN[str(fuente)]) for fuente in sources)
    residual = float(SOURCE_CONTROL_CANDIDATES[str(source_controlled_by)])
    perdida = bruta * residual
    if txa_at is not None and int(txa_at) <= int(minute) < int(txa_at) + int(legado.TXA_WINDOW_MIN):
        perdida *= 1.0 - float(legado.TXA_REDUCTION)
    return perdida


# -- 2 · el efecto del drenaje: lo que el tubo sí hace -------------------------------------------------------------

@dataclass(frozen=True)
class Drainage:
    """Lo que un tubo torácico hace, en sus propias unidades."""
    drained_ml: float                    # lo acumulado que sale
    lung_recovered_fraction: float       # el pulmón que se reexpande
    changes_the_loss: bool               # SIEMPRE False: un tubo no cierra un vaso


def drainage_effect(accumulated_ml: float, *, placed: bool = False) -> Drainage:
    """Sin tubo no hay drenaje. Con tubo sale lo acumulado y el pulmón se reexpande en proporción a lo que salió.

    La fracción de pulmón recuperada usa el mismo hemotórax de 1500 mL que el motor heredado llama masivo: no es un
    número nuevo, es el umbral que ya existe leído como escala.
    """
    if not placed:
        return Drainage(drained_ml=0.0, lung_recovered_fraction=0.0, changes_the_loss=False)
    acumulado = max(float(accumulated_ml), 0.0)
    return Drainage(drained_ml=acumulado,
                    lung_recovered_fraction=min(acumulado / 1500.0, 1.0),
                    changes_the_loss=False)


# -- 3 · el control de la fuente: lo único que baja la pérdida -----------------------------------------------------

def source_control(measure: str) -> dict:
    """Qué fracción de la pérdida queda tras una medida. Separado del drenaje y del residual heredado."""
    clave = str(measure)
    if clave not in SOURCE_CONTROL_CANDIDATES:
        raise ValueError(f"{measure!r} no es una medida de control de la fuente: {sorted(SOURCE_CONTROL_CANDIDATES)}")
    return {"measure": clave, "residual_loss_fraction": float(SOURCE_CONTROL_CANDIDATES[clave]),
            "closes_the_vessel": SOURCE_CONTROL_CANDIDATES[clave] < 1.0, "status": "CANDIDATE_NOT_ADOPTED"}


# -- 4 · la reposición: volumen y contenido de oxígeno, que no son lo mismo ----------------------------------------

@dataclass(frozen=True)
class Replacement:
    volume_ml: float                     # el volumen que entra
    hb_delta_g: float                    # la hemoglobina que entra (o que se diluye)
    o2_content_delta_ml: float           # el contenido de oxígeno que entra (o que se pierde)


def replacement(blood_units: float = 0.0, crystalloid_ml: float = 0.0) -> Replacement:
    """Las dos cantidades que el motor heredado suma en una sola.

    Un litro de cristaloide **repone volumen y baja contenido de oxígeno**. El motor heredado sólo tiene lo primero
    (`CRYSTALLOID_REPLACEMENT_FRACTION`), y por eso no puede representar la dilución.
    """
    legado = _legacy()
    volumen = (float(blood_units) * float(legado.BLOOD_REPLACEMENT_ML_PER_UNIT)
               + float(crystalloid_ml) * float(legado.CRYSTALLOID_REPLACEMENT_FRACTION))
    hb = (float(blood_units) * G_HB_PER_UNIT
          - (float(crystalloid_ml) / 1000.0) * HB_DILUTION_G_PER_L_CRYSTALLOID)
    return Replacement(volume_ml=volumen, hb_delta_g=hb, o2_content_delta_ml=hb * ML_O2_PER_G_HB)


# -- 5 · la evolución posterior de la perfusión --------------------------------------------------------------------

@dataclass(frozen=True)
class Minute:
    minute: int
    lost_ml: float
    deficit_ml: float
    deficit_fraction: float
    drained_ml: float
    lung_recovered_fraction: float
    hb_delta_g: float
    o2_content_delta_ml: float


def perfusion_course(sources, *, minutes: int = 60, tube_at: int | None = None,
                     source_controlled_at: int | None = None, measure: str = "none",
                     blood_units_at=(), crystalloid_at=(), txa_at: int | None = None,
                     accumulates_in_chest: bool = True) -> tuple:
    """Minuto a minuto, con las cuatro cantidades anteriores **por separado** dentro de cada minuto.

    `accumulates_in_chest` es lo que hace del hemotórax un hemotórax: la sangre perdida se queda en el tórax hasta
    que un tubo la saca, y mientras tanto el pulmón está comprimido. En una hemorragia externa es `False`.
    """
    legado = _legacy()
    perdido = 0.0
    repuesto_ml = 0.0
    hb = 0.0
    en_el_torax = 0.0
    drenado_total = 0.0
    pulmon = 0.0
    curso = []
    unidades = dict(blood_units_at or ())
    cristaloide = dict(crystalloid_at or ())
    for minuto in range(int(minutes) + 1):
        if minuto:
            controlada = (measure if source_controlled_at is not None and minuto > int(source_controlled_at)
                          else "none")
            por_minuto = blood_loss_ml_per_min(sources, source_controlled_by=controlada, txa_at=txa_at,
                                               minute=minuto, drained=tube_at is not None and minuto > tube_at)
            perdido += por_minuto
            if accumulates_in_chest:
                en_el_torax += por_minuto
        if tube_at is not None and minuto == int(tube_at):
            efecto = drainage_effect(en_el_torax, placed=True)
            drenado_total += efecto.drained_ml
            pulmon = max(pulmon, efecto.lung_recovered_fraction)
            en_el_torax = 0.0
        elif tube_at is not None and minuto > int(tube_at) and accumulates_in_chest:
            drenado_total += en_el_torax                  # el tubo sigue puesto: lo nuevo también sale
            en_el_torax = 0.0
        if minuto in unidades or minuto in cristaloide:
            puesto = replacement(blood_units=float(unidades.get(minuto, 0.0)),
                                 crystalloid_ml=float(cristaloide.get(minuto, 0.0)))
            repuesto_ml += puesto.volume_ml
            hb += puesto.hb_delta_g
        deficit = max(perdido - repuesto_ml, 0.0)
        curso.append(Minute(minute=minuto, lost_ml=perdido, deficit_ml=deficit,
                            deficit_fraction=deficit / float(legado.BLOOD_VOLUME_ML),
                            drained_ml=drenado_total, lung_recovered_fraction=pulmon,
                            hb_delta_g=hb, o2_content_delta_ml=hb * ML_O2_PER_G_HB))
    return tuple(curso)


def arrest_boundary(course) -> dict:
    """El minuto en que el déficit cruza la fracción de arresto del motor heredado.

    **Resultado experimental**, y el rótulo viaja dentro para que no se pueda citar sin él.
    """
    legado = _legacy()
    umbral = float(legado.ARREST_DEFICIT_FRACTION)
    cruce = next((m.minute for m in course if m.deficit_fraction >= umbral), None)
    return {"minute": cruce, "threshold_fraction": umbral, "label": ARREST_LABEL,
            "is_clinically_validated": False,
            "what_it_is": "an arithmetic consequence of the five quantities, not a clinical finding"}


# -- comparación de trayectorias y sensibilidad --------------------------------------------------------------------

def compare_trajectories(sources, **kwargs) -> dict:
    """Las cuatro trayectorias que la decisión pide comparar, con las mismas fuentes y el mismo horizonte."""
    comun = {"sources": sources, **kwargs}
    caminos = {
        "nothing": {},
        "tube_only": {"tube_at": 10},
        "tube_and_blood": {"tube_at": 10, "blood_units_at": {12: 2.0}},
        "tube_blood_and_source_control": {"tube_at": 10, "blood_units_at": {12: 2.0},
                                          "source_controlled_at": 25, "measure": "thoracotomy"},
    }
    salida = {}
    for nombre, extra in caminos.items():
        curso = perfusion_course(**{**comun, **extra})
        salida[nombre] = {"course": curso, "final": curso[-1], "arrest": arrest_boundary(curso)}
    return salida


def residual_sensitivity(sources, **kwargs) -> dict:
    """La misma trayectoria «tubo sin control de la fuente» bajo los **tres** candidatos del residual torácico.

    Es la comparación que el 0,55 heredado no deja hacer, porque es un número y no una cantidad separada.
    """
    salida = {}
    for nombre, candidato in THORACIC_RESIDUAL_CANDIDATES.items():
        anterior = SOURCE_CONTROL_CANDIDATES["reexpansion_only"]
        try:
            SOURCE_CONTROL_CANDIDATES["reexpansion_only"] = float(candidato["residual"])
            curso = perfusion_course(sources, tube_at=10, source_controlled_at=10,
                                     measure="reexpansion_only", **kwargs)
        finally:
            SOURCE_CONTROL_CANDIDATES["reexpansion_only"] = anterior
        salida[nombre] = {"residual": float(candidato["residual"]), "final": curso[-1],
                          "arrest": arrest_boundary(curso), "separates_the_five": candidato["separates_the_five"]}
    return salida
