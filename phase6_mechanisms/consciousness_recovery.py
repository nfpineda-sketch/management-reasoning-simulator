"""Recuperación y recaída de la consciencia: qué haría falta para descargar, medido y sin elegir ninguna constante.

**Autoriza esta capa** el punto 2 del mandato del 2026-12-29 —«Continúa con la Enmienda 7 y desarrolla la
recuperación y recaída de manera dinámica. Distingue entre: corrección de la causa, recuperación fisiológica,
recuperación de la función observable, persistencia de lesión estructural»— con el método del punto 4 —«Investiga las
constantes de tiempo mediante bibliografía, análisis dimensional y sensibilidad. Si existen alternativas plausibles,
mantenlas como candidatos comparables y selecciona una recomendación fundamentada»— y el límite del punto 2 del
mandato anterior: «No reduzcas la consciencia a una lectura automática de presión arterial, saturación o glucemia».

QUÉ RESUELVE, Y POR QUÉ NO ELIGE UN NÚMERO. La Enmienda 7 dejó el piso de llegada con su procedencia declarada y
**nada descarga**, porque «*letting a reversible arrival burden relax would need a time constant this stage does not
have and does not invent*». Esta capa no inventa esa constante: mide **qué haría falta** para tenerla, declara las
alternativas plausibles que la bibliografía sostiene, y nombra la que no sostiene ninguna.

EL HALLAZGO CENTRAL, de la revisión bibliográfica del 2026-12-29: la constante de la **pérdida** está publicada —la
consciencia empieza a irse unos 8 s después del último latido, y en una asistolia súbita el proceso puede tomar unos
7 s— y la de la **recuperación no lo está para ninguna de las cinco causas**. Las fuentes dicen cuánto dura un
síncope (menos de un minuto), cuánto tarda la naloxona en hacer efecto (2 min intravenosa, 5 intramuscular, 10
nasal) y cuánto dura (30 a 90 min, con recurrencia documentada hasta 187 min), pero **ninguna mide el curso del
retorno de la consciencia en sí**. La asimetría es del estado del conocimiento, no del modelo.

LAS CUATRO COSAS QUE EL PUNTO 2 PIDE DISTINGUIR son cuatro momentos distintos y esta capa los mantiene separados,
porque colapsarlos es justamente lo que haría de la consciencia «una lectura automática»:

1. **corrección de la causa** — el antagonista llega al receptor, el azúcar entra, la presión sube: es un suceso del
   tratamiento y se puede fechar;
2. **recuperación fisiológica** — la cantidad que estaba mal deja de estarlo: es un estado, y el núcleo ya lo sabe;
3. **recuperación de la función observable** — la persona despierta: es lo que se ve, llega DESPUÉS, y es
   precisamente lo que ninguna fuente cuantifica;
4. **persistencia de lesión estructural** — lo que no se recupera porque no es reversible, y que por eso **no** debe
   descargarse nunca, por mucho que la causa se corrija.

LO QUE ESTA CAPA NO HACE. No descarga nada. No escribe en el núcleo, no edita `clinical_core/`, no elige constante,
no toca ninguna pantalla ni ninguna autoridad, y no convierte una mejoría de la presión en una recuperación de la
consciencia. `STATUS` lo dice y las pruebas lo comprueban.
"""

from __future__ import annotations

STATUS = "EXPERIMENTAL_CANDIDATE_NOTHING_DISCHARGES_NO_TIME_CONSTANT_CHOSEN"
ITINERARY_STAGE = "EXPERIMENTAL_CANDIDATE"
DESTINATION = "PHASE2_AMENDMENT_9_CONSCIOUSNESS_RECOVERY"

#: Los cuatro momentos del punto 2, en orden y con lo que cada uno es. Separarlos es la aportación de esta capa: un
#: modelo que sólo tuviera el segundo haría de la consciencia una lectura automática de la cantidad corregida.
MOMENTS = (
    ("CAUSE_CORRECTED", "el tratamiento actúa sobre la causa: un suceso que se puede fechar"),
    ("PHYSIOLOGY_RECOVERED", "la cantidad que estaba mal deja de estarlo: un estado que el núcleo ya conoce"),
    ("OBSERVABLE_FUNCTION_RECOVERED", "la persona despierta: llega después, y es lo que nadie ha cuantificado"),
    ("STRUCTURAL_INJURY_PERSISTS", "lo que no se recupera porque no es reversible, y nunca debe descargarse"),
)

#: Lo que la bibliografía consultada el 2026-12-29 **dice**, separado de lo que se infiere. Cada fila lleva su fuente
#: y qué clase de afirmación es, para que una inferencia nuestra no se pueda leer como un dato publicado.
PUBLISHED = "PUBLISHED_STATEMENT"
NOT_PUBLISHED = "NO_SOURCE_FOUND_THAT_MEASURES_THIS"

LITERATURE = {
    "loss_after_circulatory_arrest": {
        "says": "la consciencia empieza a perderse unos 8 s después del último latido, y en una asistolia súbita el "
                "proceso puede tomar unos 7 s",
        "kind": PUBLISHED,
        "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7082775",
    },
    "syncope_total_duration": {
        "says": "un síncope dura habitualmente menos de un minuto, con recuperación espontánea",
        "kind": PUBLISHED,
        "source": "https://www.merckmanuals.com/professional/cardiovascular-disorders/"
                  "symptoms-of-cardiovascular-disorders/syncope",
    },
    "naloxone_onset": {
        "says": "el efecto empieza en unos 2 min por vía intravenosa, 5 min intramuscular y 10 min nasal",
        "kind": PUBLISHED,
        "source": "https://www.ncbi.nlm.nih.gov/books/NBK441910",
    },
    "naloxone_duration": {
        "says": "el efecto dura del orden de 30 a 90 min, menos que muchos opioides",
        "kind": PUBLISHED,
        "source": "https://nida.nih.gov/publications/drugfacts/Naloxone",
    },
    "naloxone_relapse": {
        "says": "la toxicidad opioide puede recurrir y exigir una reversión nueva hasta 187 min después de la "
                "primera dosis de naloxona",
        "kind": PUBLISHED,
        "source": "https://www.ncbi.nlm.nih.gov/books/NBK441910",
    },
    "recovery_of_consciousness_itself": {
        "says": "ninguna de las fuentes consultadas mide cuánto tarda la consciencia en volver una vez corregida la "
                "causa, para ninguna de las cinco causas",
        "kind": NOT_PUBLISHED,
        "source": None,
    },
}

#: Las alternativas plausibles para la constante de recuperación, como **candidatos comparables** y ninguno elegido.
#: `grounded_in` dice de dónde saldría cada una; `inference` dice qué habría que aceptar para usarla, que es
#: exactamente la decisión que esta capa no toma.
CANDIDATES = {
    "CAUSE_SPECIFIC": {
        "what": "una constante por causa, tomada de la farmacología de cada tratamiento cuando la tiene",
        "grounded_in": ("naloxone_onset", "naloxone_duration"),
        "inference": "que el curso del retorno de la consciencia siga al del fármaco que corrige la causa",
        "covers_how_many_of_the_five_causes": 1,
    },
    "SYNCOPE_SCALE": {
        "what": "una constante única del orden del minuto, tomada de la duración total de un síncope",
        "grounded_in": ("syncope_total_duration",),
        "inference": "que una pérdida breve y una profunda y prolongada se recuperen con la misma constante",
        "covers_how_many_of_the_five_causes": 5,
    },
    "SYMMETRIC_WITH_THE_LOSS": {
        "what": "la misma constante de la pérdida, unos 8 s, aplicada a la recuperación",
        "grounded_in": ("loss_after_circulatory_arrest",),
        "inference": "que perder la consciencia y recuperarla sean procesos simétricos, que es justamente lo que "
                     "ninguna fuente afirma y lo que la práctica clínica contradice",
        "covers_how_many_of_the_five_causes": 5,
    },
}

#: La causa que, con cualquier candidato, **no** debe descargarse. No es una excepción: es el cuarto momento.
NEVER_DISCHARGES = "STRUCTURAL"


def moments() -> tuple:
    return tuple(name for name, _ in MOMENTS)


def published_statements() -> dict:
    return {name: row for name, row in LITERATURE.items() if row["kind"] == PUBLISHED}


def what_is_not_published() -> tuple:
    return tuple(sorted(name for name, row in LITERATURE.items() if row["kind"] == NOT_PUBLISHED))


def dimensional_check() -> dict:
    """Qué unidad tendría la constante y sobre qué cantidad actuaría. Es la comprobación del punto 4.

    Una constante de relajación es un tiempo, y lo que relajaría es una carga adimensional —la fracción del piso que
    es reversible—. Que la unidad cierre no dice nada sobre el valor: dice que la pregunta está bien planteada, que
    es lo único que una comprobación dimensional puede decir.
    """
    return {
        "constant_unit": "minutos",
        "acts_on": "la fracción reversible del piso de llegada, adimensional entre 0 y 1",
        "result_unit": "la misma fracción, adimensional: una constante de tiempo no cambia la unidad de lo que relaja",
        "dimensionally_sound": True,
        "and_therefore": "la unidad cierra con cualquier valor, así que el análisis dimensional NO elige ninguno",
    }


def sensitivity() -> dict:
    """Cuánto cambia la respuesta según el candidato, sin aplicar ninguno: el rango que la decisión abriría.

    Se expresa como los minutos en que la carga reversible habría caído a la mitad bajo cada candidato. No se
    multiplica por ninguna carga de ningún paciente: eso sería aplicar el candidato.
    """
    return {
        "CAUSE_SPECIFIC": {"half_of_the_burden_gone_at_minute": "entre 2 y 10 según la vía, con el efecto "
                                                               "terminando entre los 30 y los 90"},
        "SYNCOPE_SCALE": {"half_of_the_burden_gone_at_minute": "del orden de 1"},
        "SYMMETRIC_WITH_THE_LOSS": {"half_of_the_burden_gone_at_minute": "del orden de 0,13, es decir 8 s"},
        "spread": "los tres candidatos difieren entre sí por casi dos órdenes de magnitud, así que la elección "
                  "NO es un detalle de calibración: cambia de qué habla el modelo",
    }


def relapse() -> dict:
    """La recaída, que es la parte con mejor respaldo de todo el punto 2, y por qué no necesita constante nueva.

    Una recaída no pide una constante propia: pide que la corrección **termine antes que la causa**, que es un hecho
    publicado de la naloxona y el mecanismo de la re-sedación. Con dos duraciones conocidas —la del antagonista y la
    del agonista— la recaída se sigue de la comparación, sin elegir nada.
    """
    return {
        "mechanism": "la corrección termina antes que la causa, así que lo que estaba suprimido vuelve",
        "needs_a_new_constant": False,
        "needs_instead": ("la duración de la corrección", "la duración de la causa"),
        "published_for": ("naloxone_duration", "naloxone_relapse"),
        "latest_documented_recurrence_min": 187,
        "and_the_other_four_causes": "sin duración publicada de su corrección, la recaída no se puede derivar y "
                                     "queda fuera: declararlo es preferible a extender la de la naloxona",
    }


def the_recommendation() -> dict:
    """La recomendación fundamentada que el punto 4 pide, con lo que la sostiene y lo que la limita.

    No es «elijamos `CAUSE_SPECIFIC`»: es que la recuperación **no es una constante única**, y que hoy sólo una de
    las cinco causas tiene con qué derivarla. Recomendar una constante global sería elegir `SYNCOPE_SCALE` o
    `SYMMETRIC_WITH_THE_LOSS`, y las dos exigen aceptar una inferencia que ninguna fuente sostiene.
    """
    return {
        "recommended": "CAUSE_SPECIFIC",
        "because": ("es el único candidato cuya constante sale de una cantidad publicada y no de una inferencia "
                    "sobre la simetría del proceso o sobre la equivalencia entre una pérdida breve y una profunda"),
        "but": ("cubre 1 de las 5 causas: sólo la depresión farmacológica tiene hoy una duración publicada de su "
                "corrección. Las otras cuatro quedarían sin descargar, y eso es un resultado, no una omisión"),
        "and_never": f"la causa {NEVER_DISCHARGES} no se descarga con ningún candidato: es el cuarto momento",
        "decision_is": "FACULTY: elegir una constante que nadie publicó no es una decisión técnica",
    }


def nothing_discharges_here() -> dict:
    """Lo que esta capa ejecuta sobre la fisiología: nada. Se declara para que las pruebas puedan comprobarlo."""
    return {"writes_to_the_core": False, "chooses_a_constant": False, "discharges_any_burden": False,
            "reads_the_pressure_to_decide_consciousness": False}


def recovery_problems() -> list:
    """Lo que haría inválida esta capa. Vacío significa que lo que afirma se sostiene en lo declarado."""
    problems = []
    for name, row in LITERATURE.items():
        if row["kind"] == PUBLISHED and not row.get("source"):
            problems.append(f"{name}: se declara publicado y no nombra fuente")
        if row["kind"] == NOT_PUBLISHED and row.get("source"):
            problems.append(f"{name}: se declara no publicado y nombra una fuente")
    for name, row in CANDIDATES.items():
        missing = [key for key in row["grounded_in"] if key not in LITERATURE]
        if missing:
            problems.append(f"{name}: se funda en filas que no existen: {missing}")
        if not str(row.get("inference") or "").strip():
            problems.append(f"{name}: no dice qué inferencia habría que aceptar para usarlo")
    if the_recommendation()["recommended"] not in CANDIDATES:
        problems.append("la recomendación no es uno de los candidatos")
    if any(nothing_discharges_here().values()):
        problems.append("esta capa dice hacer algo que no debe hacer")
    return problems


def what_this_candidate_does_not_do() -> tuple:
    return (
        "no descarga ninguna carga: el núcleo sigue sin relajar el piso de llegada",
        "no elige ninguna constante de tiempo, y declara que elegirla es una decisión docente",
        "no edita `clinical_core/` ni escribe en ningún canal",
        "no convierte una mejoría de la presión, la saturación o la glucemia en una recuperación de la consciencia",
        "no modela la recuperación de las cuatro causas sin duración publicada de su corrección",
        "no descarga nunca la lesión estructural, con ningún candidato",
        "no toca ninguna pantalla, ninguna puntuación ni ninguna autoridad",
    )
