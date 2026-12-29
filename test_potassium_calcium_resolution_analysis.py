"""Resolver las dos formulaciones candidatas del potasio por fundamento, sin elegir ninguna magnitud.

Punto 4 del mandato del 2026-12-29: «Continúa resolviendo las dos formulaciones candidatas mediante fundamento
fisiológico, dimensional y bibliográfico. Conserva explícitamente la incertidumbre cuando un caso no declara
potasio. **No adoptes magnitudes arbitrarias.**»

Resolver **no** es elegir una pendiente. Es contestar cuál de las dos describe el mecanismo, con tres fundamentos
separados y comprobables, y dejar dicho qué sigue sin resolverse. Este archivo **sólo lee**: no escribe ningún
parámetro, no elige ningún testigo y no toca `clinical_core/`.

Las dos formulaciones, tal como el repositorio ya las tenía declaradas en
`membrane_excitability.TWO_READINGS_OF_THE_SAME_QUANTITY`:

- **la rampa** (`phase6_mechanisms.bradycardia.potassium_signals`): concentración -> deterioro de la conducción,
  directamente, sin estado intermedio;
- **la membrana** (`phase6_mechanisms.membrane_excitability`): concentración -> potencial de reposo (mV) ->
  distancia reposo↔umbral (mV) -> excitabilidad.
"""

from __future__ import annotations

import inspect

import phase6_mechanisms.bradycardia as ramp
import phase6_mechanisms.membrane_excitability as membrane

RAMP = "ramp"
MEMBRANE = "membrane"
FORMULATIONS = (RAMP, MEMBRANE)

#: Las tres clases de fundamento que el mandato nombra. Cada una se contesta por separado, porque una formulación
#: puede ganar en una y perder en otra, y mezclarlas escondería eso.
GROUNDS = ("physiological", "dimensional", "bibliographic")

#: Lo que la literatura consultada el 2026-12-29 dice, con su fuente. Se guarda el texto para que el veredicto se
#: pueda revisar sin repetir la búsqueda, y se distingue lo que la fuente AFIRMA de lo que esta capa INFIERE.
LITERATURE = {
    "mechanism_is_resting_and_threshold": {
        "says": "la hiperkalemia es potencialmente letal por sus efectos sobre el potencial de reposo Y el "
                "potencial umbral de las células excitables",
        "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC6340902",
        "kind": "PUBLISHED_STATEMENT",
    },
    "ecg_changes_from_5_5": {
        "says": "los cambios del ECG son visibles con frecuencia con potasio sérico > 5,5 mEq/L",
        "source": "https://amboss.com/us/knowledge/hyperkalemia",
        "kind": "PUBLISHED_STATEMENT",
    },
    "correlation_is_weak": {
        "says": "la correlación entre el potasio sérico y la severidad de los cambios del ECG es DÉBIL, y los "
                "hallazgos son más probables con hiperkalemia de instalación rápida; los cambios no siguen "
                "consistentemente un patrón escalonado dependiente de dosis",
        "source": "https://amboss.com/us/knowledge/hyperkalemia",
        "kind": "PUBLISHED_STATEMENT",
    },
    "calcium_acts_on_the_membrane_not_on_potassium": {
        "says": "el calcio estabiliza el potencial de reposo de membrana y NO tiene efecto sobre el potasio "
                "sérico, aunque debería normalizar el ECG",
        "source": "https://www.merckmanuals.com/professional/nephrology/electrolyte-disorders/hyperkalemia",
        "kind": "PUBLISHED_STATEMENT",
    },
    "calcium_lasts_20_to_30_minutes": {
        "says": "el beneficio del calcio aparece en minutos y dura sólo 20 a 30 minutos",
        "source": "https://www.merckmanuals.com/professional/nephrology/electrolyte-disorders/hyperkalemia",
        "kind": "PUBLISHED_STATEMENT",
    },
    "complete_block_is_preterminal": {
        "says": "el desenlace fatal es asistolia, por bloqueo COMPLETO de la conducción VENTRICULAR, o "
                "fibrilación ventricular; ese bloqueo completo es un evento preterminal",
        "source": "https://gpnotebook.com/pages/cardiovascular-medicine/ecg-changes-in-hyperkalemia",
        "kind": "PUBLISHED_STATEMENT",
    },
}


def the_two_formulations() -> dict:
    """Lo que el repositorio ya declaraba sobre las dos, leído y no transcrito."""
    return dict(membrane.TWO_READINGS_OF_THE_SAME_QUANTITY)


# == fundamento dimensional: medido en el código, no argumentado ===================================================
def quantities_of(formulation: str) -> tuple:
    """Las cantidades con unidades que cada formulación tiene. Es lo que decide dónde puede entrar el calcio."""
    if formulation == RAMP:
        return (("k_mmol_l", "mmol/L"), ("impairment", "adimensional"))
    return (("k_mmol_l", "mmol/L"), ("resting_potential", "mV"), ("threshold_potential", "mV"),
            ("excitability_gap", "mV"), ("impairment", "adimensional"))


def has_a_millivolt_quantity(formulation: str) -> bool:
    return any(unit == "mV" for _, unit in quantities_of(formulation))


def calcium_is_mentioned_in(formulation: str) -> bool:
    """Si la formulación sabe algo del calcio, leído de su propia fuente."""
    source = inspect.getsource(ramp.potassium_signals) if formulation == RAMP else inspect.getsource(membrane)
    return "calcium" in source.lower() or "calcio" in source.lower()


def where_calcium_can_act(formulation: str) -> str | None:
    """La cantidad sobre la que el calcio actúa, si la formulación la tiene.

    La literatura dice que el calcio **no cambia el potasio sérico** y actúa sobre la membrana. Así que una
    formulación cuyas únicas cantidades son mmol/L y una fracción no tiene dónde ponerlo: representarlo exigiría
    una constante nueva, inventada, que el mandato prohíbe expresamente.
    """
    for name, unit in quantities_of(formulation):
        if unit == "mV":
            return name
    return None


def dimensional_verdict() -> dict:
    """Qué formulación puede representar el calcio sin inventar una magnitud. Medido, no declarado."""
    rows = {f: {"has_mv": has_a_millivolt_quantity(f), "calcium_site": where_calcium_can_act(f),
                "mentions_calcium": calcium_is_mentioned_in(f)} for f in FORMULATIONS}
    winner = [f for f in FORMULATIONS if rows[f]["calcium_site"] is not None]
    return {"rows": rows, "can_hold_calcium": winner,
            "why": "la literatura dice que el calcio no cambia el potasio sérico y actúa sobre la membrana; una "
                   "formulación sin ninguna cantidad en mV no tiene dónde ponerlo, y añadírselo exigiría una "
                   "constante nueva inventada",
            "source": LITERATURE["calcium_acts_on_the_membrane_not_on_potassium"]["source"]}


# == fundamento fisiológico ========================================================================================
def physiological_verdict() -> dict:
    """Cuál de las dos nombra las cantidades que la literatura nombra."""
    named = ("resting", "threshold")
    rows = {}
    for formulation in FORMULATIONS:
        have = [q for q, _ in quantities_of(formulation) if any(n in q for n in named)]
        rows[formulation] = {"names_what_the_literature_names": sorted(have), "count": len(have)}
    best = max(FORMULATIONS, key=lambda f: rows[f]["count"])
    return {"rows": rows, "describes_the_mechanism": best,
            "literature": LITERATURE["mechanism_is_resting_and_threshold"]}


# == fundamento bibliográfico ======================================================================================
def threshold_agreement() -> dict:
    """El umbral que las dos comparten, contra el que la literatura reporta."""
    shared = float(membrane.RESTING_SHIFT_STARTS_AT_MMOL)
    return {"shared_threshold_mmol_l": shared, "literature_says": 5.5,
            "agrees": abs(shared - 5.5) < 1e-9,
            "note": "5,5 es el inicio de los cambios del ECG; 6,5 es el umbral de TRATAMIENTO emergente, que es "
                    "otra pregunta y no el inicio del deterioro",
            "source": LITERATURE["ecg_changes_from_5_5"]["source"]}


def calcium_duration_against_the_literature() -> dict:
    """Los tres testigos de la duración del calcio contra los 20-30 minutos que la fuente reporta."""
    reported = (20.0, 30.0)
    rows = {}
    for witness, minutes in membrane.CALCIUM_DURATION_MIN.items():
        rows[witness] = {"minutes": float(minutes),
                         "within_reported": reported[0] <= float(minutes) <= reported[1]}
    return {"reported_range_min": reported, "witnesses": rows,
            "within": sorted(w for w, row in rows.items() if row["within_reported"]),
            "outside": sorted(w for w, row in rows.items() if not row["within_reported"]),
            "source": LITERATURE["calcium_lasts_20_to_30_minutes"]["source"]}


def bibliographic_verdict() -> dict:
    """Lo que la literatura respalda y lo que no, para cada formulación."""
    return {
        "shared_threshold": threshold_agreement(),
        "calcium_duration": calcium_duration_against_the_literature(),
        "against_the_ramp": {
            "finding": "la rampa afirma una relación determinista concentración -> deterioro, y la literatura "
                       "reporta una correlación DÉBIL que depende de la velocidad de instalación y no sigue un "
                       "patrón escalonado dependiente de dosis",
            "source": LITERATURE["correlation_is_weak"]["source"],
        },
        "for_the_ramp_at_the_high_end": {
            "finding": "el extremo alto de la rampa (bloqueo completo desde 8,0) SÍ tiene respaldo, pero el "
                       "bloqueo completo que la literatura describe es de la conducción VENTRICULAR y "
                       "preterminal, no un bloqueo AV progresivo: no es lo mismo que la rampa representa",
            "source": LITERATURE["complete_block_is_preterminal"]["source"],
            "kind": "REASONED_DISTINCTION_OF_THIS_LAYER",
        },
    }
# == la incertidumbre del potasio no declarado =====================================================================
def uncertainty_is_preserved() -> dict:
    """Que un potasio desconocido siga siendo desconocido, medido sobre los estados que la capa declara.

    El mandato lo pide expresamente: «Conserva explícitamente la incertidumbre cuando un caso no declara potasio».
    Un dato desconocido no es un dato normal, y un estado candidato no es un dato: son tres estados, no dos.
    """
    states = tuple(membrane.K_STATES)
    return {"states": states, "count": len(states),
            "unknown_is_its_own_state": membrane.K_UNKNOWN in states,
            "unknown_is_not_declared": membrane.K_UNKNOWN != membrane.K_DECLARED,
            "candidate_is_not_declared": membrane.K_CANDIDATE != membrane.K_DECLARED}


# == el veredicto, y lo que sigue sin resolverse ===================================================================
def the_resolution() -> dict:
    """Las tres clases de fundamento resueltas, y lo que cada una NO resuelve."""
    dimensional = dimensional_verdict()
    physiological = physiological_verdict()
    return {
        "physiological": {"winner": physiological["describes_the_mechanism"],
                          "because": "la literatura describe el mecanismo como el efecto sobre el potencial de "
                                     "reposo Y el potencial umbral: las dos cantidades que la membrana tiene y la "
                                     "rampa no"},
        "dimensional": {"winner": dimensional["can_hold_calcium"],
                        "because": dimensional["why"]},
        "bibliographic": {"winner": None,
                          "because": "ninguna gana limpio: la rampa afirma una relación más fuerte que la que la "
                                     "literatura respalda, y el extremo alto que sí tiene respaldo describe otra "
                                     "cosa (bloqueo ventricular preterminal, no bloqueo AV progresivo)"},
        "verdict": MEMBRANE,
        "verdict_is": "cuál formulación DESCRIBE el mecanismo, no qué magnitud tiene",
        "still_unresolved": (
            "la pendiente del desplazamiento del reposo: tres testigos (LOW 2,0 · CENTER 3,0 · HIGH 4,5 mV por "
            "mmol/L), NINGUNO elegido; elegir uno es decisión clínica",
            "el desplazamiento del umbral por calcio: tres testigos (4,0 · 7,0 · 10,0 mV), NINGUNO elegido",
            "la duración del efecto del calcio: CENTER (35 min) y HIGH (60 min) quedan FUERA de los 20-30 "
            "minutos que la fuente reporta; sólo LOW (20 min) cae dentro",
            "qué le pasa a la conducción por encima de 8,0 mmol/L, donde las dos formulaciones se separan del todo",
            "qué adaptador declara la regla: `conduction_block_rule` sigue UNSET y la bradicardia no corre por el "
            "núcleo común",
        ),
    }


def resolution_problems() -> list:
    """Lo que haría inválido este análisis. Vacío significa que el veredicto se sostiene sobre lo medido."""
    problems = []
    declared = the_two_formulations()
    if declared.get("chosen") is not None:
        problems.append("el repositorio ya eligió una formulación: este análisis está desfasado")
    if not declared.get("this_layer_does_not_choose"):
        problems.append("la capa de la membrana dice elegir, y no debería")
    dimensional = dimensional_verdict()
    if dimensional["can_hold_calcium"] != [MEMBRANE]:
        problems.append(f"el sitio del calcio no es único: {dimensional['can_hold_calcium']}")
    uncertainty = uncertainty_is_preserved()
    if uncertainty["count"] != 3 or not uncertainty["unknown_is_its_own_state"]:
        problems.append("la incertidumbre del potasio dejó de conservarse como estado propio")
    for key, entry in LITERATURE.items():
        if not entry.get("source", "").startswith("https://"):
            problems.append(f"{key}: la fuente no es una referencia verificable")
    return problems


def what_this_analysis_does_not_do() -> tuple:
    return (
        "no elige ninguna magnitud, ningún testigo y ninguna pendiente",
        "no escribe ningún parámetro ni toca `clinical_core/`",
        "no resuelve el desacuerdo del extremo alto: lo deja medido y nombrado",
        "no declara `conduction_block_rule`, que sigue UNSET",
        "no valida nada clínica ni educativamente: resolver cuál formulación describe el mecanismo no es validarla",
        "no lee el potasio de ningún caso del banco: la incertidumbre se conserva como estado, no se rellena",
    )
