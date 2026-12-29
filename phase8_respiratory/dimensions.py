"""El análisis dimensional de la cadena respiratoria, leído del núcleo y no de la memoria.

Por qué este módulo existe aparte: el encargo pide que el análisis dimensional pese tanto como la cita, y el
documento publicado `docs/PHASE7_DISTRESS_GAIN.md` afirma que **las dos ganancias del distress son
«adimensional[es]»**. Medido contra las cadenas de procedencia del propio núcleo, eso es **falso para la primera y
flojo para la segunda**, y de ahí salen dos consecuencias que no son cosméticas.
"""
from __future__ import annotations

#: Las unidades de cada eslabón, con la frase del núcleo que las fija. Nada aquí se recuerda: todo se cita.
CHAIN = (
    ("metabolic_acid_burden", "mEq/L",
     "clinical_core.derived.bicarbonate: «HCO3 (mEq/L) = the arrival HCO3 less the burden gained since arrival»"),
    ("acid_to_drive_gain", "(respiraciones/min) / (mEq/L)",
     "PARAMETER_PROVENANCE: «respiratory drive (breaths/min-equivalent) per mEq/L of metabolic acid burden»"),
    ("respiratory drive", "respiraciones/min-equivalente",
     "clinical_core.derived.respiratory_drive: «The central respiratory drive (breaths/min-equivalent)»"),
    ("rr_drive_saturation", "respiraciones/min",
     "PARAMETER_PROVENANCE: «the most the respiratory drive adds to the intrinsic RR»; "
     "`rate_from_drive` lo usa como exp(-drive / S), y un exponente es adimensional, de modo que `drive` y `S` "
     "comparten unidad por construcción"),
    ("aux.respiratory_distress", "SIN UNIDAD DECLARADA (activación, 0 ninguna, sin cota superior)",
     "clinical_core.respiratory_distress: «one common auxiliary input ... (non-chemical respiratory afferent / "
     "distress activation, 0 none, no upper bound)»"),
    ("sympathetic drive", "unidades de impulso (activación adimensional)",
     "clinical_core.derived.unconstrained_increment: «25 bpm per unit (ADOPTED)», o sea que el impulso es el "
     "denominador de una tasa en bpm y no lleva unidad propia"),
    ("hr_per_sympathetic_drive", "bpm / unidad de impulso", "la misma frase, ADOPTED"),
)

#: La corrección: la dimensión real de cada lector del distress.
READER_DIMENSIONS = {
    "distress_to_respiratory_drive_gain": {
        "published_claim": "adimensional (docs/PHASE7_DISTRESS_GAIN.md §2)",
        "measured": "(respiraciones/min) / (unidad de distress)",
        "citation": "PARAMETER_PROVENANCE del núcleo: «respiratory drive (breaths/min-equivalent) per unit of the "
                    "common respiratory distress»",
        "verdict": "LA AFIRMACIÓN PUBLICADA ES FALSA: el impulso respiratorio NO es adimensional; el núcleo lo "
                   "declara en respiraciones/min-equivalente, y `rate_from_drive` lo divide por una saturación en "
                   "respiraciones/min para formar el exponente. La ganancia lleva, por tanto, respiraciones/min "
                   "por unidad de distress",
    },
    "distress_to_sympathetic_gain": {
        "published_claim": "adimensional (docs/PHASE7_DISTRESS_GAIN.md §2)",
        "measured": "(unidad de impulso simpático) / (unidad de distress)",
        "citation": "PARAMETER_PROVENANCE del núcleo: «sympathetic drive per unit of the common respiratory "
                    "distress»; el impulso se vuelve bpm sólo al pasar por `hr_per_sympathetic_drive`",
        "verdict": "ADIMENSIONAL SÓLO POR ACCIDENTE: lo es porque el distress tampoco tiene unidad declarada, no "
                   "porque la ganancia no transporte dimensión. Es un cociente entre dos activaciones sin escala",
    },
}

#: La consecuencia que importa, y es de identificabilidad, no de estilo.
IDENTIFIABILITY = (
    "el aferente no tiene escala declarada («0 none, no upper bound»), de modo que SÓLO EL PRODUCTO "
    "ganancia x distress es identificable: duplicar la ganancia y partir el aferente a la mitad da exactamente el "
    "mismo paciente. Elegir una ganancia sin fijar antes la escala del aferente no es elegir una constante de más: "
    "es elegir una constante que no significa nada por separado",
    "por eso ninguna de las dos ganancias puede fijarse 'por la literatura': la literatura mide escalas de disnea "
    "(Borg CR10, 0-10) contra ventilación o carga, no contra el aferente sin escala de este núcleo",
    "la salida correcta es fijar primero la ESCALA del aferente por convención declarada, y después la ganancia "
    "pasa a ser una pendiente con significado; mientras la escala no se fije, los dos números son uno solo",
)

#: Lo que el análisis dimensional NO resuelve, dicho para que no se lea de más.
WHAT_DIMENSIONS_DO_NOT_SETTLE = (
    "que las unidades cuadren no hace clínicamente correcta ninguna magnitud: cuadran igual para 1 y para 25",
    "el análisis dimensional no elige entre los candidatos; descarta los mal planteados y ordena lo que queda",
)


def dimensional_problems() -> list:
    """Defectos del propio análisis dimensional. Vacío si la cadena es consistente."""
    problems = []
    names = [name for name, _unit, _cite in CHAIN]
    if len(names) != len(set(names)):
        problems.append("la cadena nombra dos veces el mismo eslabón")
    for name, row in READER_DIMENSIONS.items():
        if not set(row) >= {"published_claim", "measured", "citation", "verdict"}:
            problems.append(f"{name}: a la fila le falta un campo")
        if row["measured"] == row["published_claim"]:
            problems.append(f"{name}: lo medido y lo publicado no pueden coincidir y estar en disputa")
    return problems
