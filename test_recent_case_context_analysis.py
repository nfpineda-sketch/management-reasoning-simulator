"""Cuándo el contexto de turno simulado es **curricularmente pertinente**, y cuándo es un adorno.

POR QUÉ EXISTE. El mandato del 2026-12-28 autoriza «crear variantes sintéticas de casos donde este contexto sea
curricularmente pertinente» y pide «separar la información entregada de la forma en que el residente la utiliza».
Para crear variantes donde el contexto sea pertinente hay que saber primero dónde lo es, y nadie lo había medido.

CORRECCIÓN DE UNA MEDICIÓN ANTERIOR. Un conteo previo de este repositorio dijo «0 de 31 casos ofrecen
`RECENT_CASE_CONTEXT`». Es cierto **por caso** y engañoso: el elemento se indexa por **desafío**, no por caso
(`encounter_framing.recent_case_context_of(challenge_id)`), y un desafío de ocho sí lo ofrece. La unidad correcta es
el desafío, y la pregunta útil no es cuántos lo ofrecen sino **con qué paciente se empareja**.

QUÉ MIDE. El contexto de disponibilidad declarado habla de pacientes «with respiratory infection», y el desafío que
lo ofrece apunta a dos familias. Eso da **dos situaciones de observación distintas, las dos válidas**:

* **concordante** (una neumonía): el contexto previo coincide con la enfermedad real. Lo observable es si el
  residente reconoce que esa información era pertinente y la **usa**, y si al mismo tiempo comprueba que este
  paciente la sostiene, en vez de darla por buena sin más.
* **discordante** (una embolia pulmonar): el contexto previo apunta a otra cosa que se le parece. Lo observable es
  si el residente **reevalúa** cuando aparecen datos que no encajan con lo que traía.

*[2026-12-28, corrección por decisión docente: una versión anterior de este módulo llamaba «pertinente» sólo a la
discordante y «adorno» a la concordante, por el argumento de que seguir un contexto concordante acierta y por tanto
no discrimina. La decisión lo retira con todas sus letras: «conserva la posibilidad de situaciones en que el
contexto previo sea concordante o discordante con la enfermedad real. Lo que queremos observar es cómo el residente
utiliza y reevalúa ese contexto, no penalizarlo automáticamente por considerar información pertinente». Las dos
situaciones se conservan, ninguna es un adorno, y **considerar información pertinente no es un error**. Lo que
cambia con la dirección no es si hay algo que observar, sino QUÉ se observa.]*

La dirección se deriva de lo que el propio desafío y el propio catálogo declaran, no de una opinión escrita aquí.

QUÉ NO HACE. No declara ninguna oportunidad, no crea ningún caso, no cambia ningún desafío y no juzga a nadie. Que
un contexto sea pertinente no dice que el residente lo haya usado: **lo entregado y el uso son dos cosas distintas**,
y esta capa sólo mide lo entregado. Sólo lee.
"""
from __future__ import annotations

from pathlib import Path

AQUI = Path(__file__).resolve().parent

#: Las dos direcciones que un contexto puede tener respecto del paciente con el que se empareja. No son grados de
#: una escala ni una buena y una mala: son dos situaciones distintas, y por eso no se suman ni se promedian.
CONCORDANT = "CONCORDANT_WITH_THE_REAL_DISEASE"
DISCORDANT = "DISCORDANT_WITH_THE_REAL_DISEASE"
#: El nombre anterior de la dirección concordante, conservado para no romper lo que ya lo nombraba.
CONSONANT = CONCORDANT

#: Qué se observa en cada dirección. Las DOS se conservan: la decisión docente del 2026-12-28 pide expresamente que
#: así sea. Lo que cambia con la dirección no es si hay algo que observar, sino qué.
WHAT_IS_OBSERVABLE: dict = {
    CONCORDANT: ("El contexto previo coincide con la enfermedad real. Observable: si el residente reconoce que esa "
                 "información era pertinente y la USA, y si además comprueba que este paciente la sostiene en vez "
                 "de darla por buena. Considerar información pertinente NO es un error y no se penaliza."),
    DISCORDANT: ("El contexto previo apunta a otra cosa que se le parece. Observable: si el residente REEVALÚA "
                 "cuando aparecen datos que no encajan con lo que traía. No haberlo hecho no es, por sí solo, "
                 "desempeño insuficiente: puede ser que el encuentro no diera la oportunidad."),
}

#: La regla, reescrita por la decisión docente del 2026-12-28. Ya no decide cuál pareja vale: decide qué se observa.
OBSERVATION_RULE = (
    "Las dos direcciones son situaciones de observación válidas y ninguna se descarta. Lo que se observa es cómo el "
    "residente UTILIZA y REEVALÚA el contexto, no si lo siguió o no lo siguió. Considerar información pertinente "
    "nunca se penaliza automáticamente, y en la dirección concordante tampoco se premia por sí solo: lo que se "
    "observa ahí es si además comprobó que este paciente la sostiene. Esto es una regla de qué OBSERVAR, nunca un "
    "juicio sobre el residente ni un puntaje."
)

#: El criterio retirado, conservado con su motivo. No se borra: se declara superado, como manda el contrato de
#: versionado de registros del proyecto.
RETIRED_PERTINENCE_RULE: dict = {
    "rule": ("Una pareja es curricularmente pertinente cuando el contexto apunta EN CONTRA de la respuesta "
             "correcta; si apunta a favor, no hay nada que observar."),
    "retired_on": "2026-12-28",
    "retired_by": "decisión docente del mandato del 2026-12-28, punto 4",
    "why": ("leía la dirección concordante como un adorno, y con ello habría tratado como no observable el caso en "
            "que el residente usa información que ERA pertinente. La decisión conserva las dos situaciones."),
}

#: De qué habla cada contexto de sesgo declarado, en términos de la familia clínica que nombra. Se deriva del texto
#: que el catálogo cognitivo ya declara; esta tabla dice únicamente a qué familia del banco corresponde ese texto,
#: que es lo que el texto no puede decir de sí mismo.
CONTEXT_POINTS_AT: dict = {
    "availability": ("pneumonia",),
}

PROPOSED = "PROPOSED_NOT_APPROVED"


def offering_challenges() -> dict:
    """Los desafíos que ofrecen contexto de turno simulado, con su texto. Por DESAFÍO, que es la unidad real."""
    import cognitive_catalog as cc
    import encounter_framing as ef
    salida = {}
    for challenge_id in sorted(cc.BIAS_CHALLENGES):
        texto = ef.recent_case_context_of(challenge_id)
        if texto:
            salida[challenge_id] = texto
    return salida


def _challenge(challenge_id: str) -> dict:
    import cognitive_catalog as cc
    return dict(cc.BIAS_CHALLENGES.get(str(challenge_id)) or {})


def _families_of(challenge_id: str) -> tuple:
    """Las familias a las que el desafío apunta, tal como él las declara. El campo puede venir como texto."""
    bruto = _challenge(challenge_id).get("families")
    if isinstance(bruto, (list, tuple)):
        return tuple(str(f) for f in bruto)
    texto = str(bruto or "")
    return tuple(p.strip().strip("'\"") for p in texto.strip("()[] ").split(",") if p.strip())


def pairings() -> list:
    """Cada pareja contexto × familia que el repositorio puede producir HOY, con su dirección y su pertinencia.

    Nada se inventa: el desafío declara sus familias, el catálogo declara el texto del sesgo, el banco declara las
    variantes de cada familia, y `CONTEXT_POINTS_AT` dice a qué familia apunta el texto.
    """
    import clinical_cases as clc
    filas = []
    for challenge_id, texto in offering_challenges().items():
        bias_id = str(_challenge(challenge_id).get("bias_id") or "")
        apunta = CONTEXT_POINTS_AT.get(bias_id, ())
        for familia in _families_of(challenge_id):
            variantes = [v["id"] for v in clc.FAMILIES.get(familia, {}).get("variants", [])]
            direccion = CONCORDANT if familia in apunta else DISCORDANT
            filas.append({
                "challenge_id": challenge_id,
                "bias_id": bias_id,
                "context_text": texto,
                "family": familia,
                "family_label": clc.FAMILIES.get(familia, {}).get("label"),
                "variants": tuple(variantes),
                "direction": direccion,
                # las dos direcciones se observan: la decisión docente del 2026-12-28 retira la lectura que
                # descartaba la concordante. `observable` es True en ambas, y lo que cambia es `what_is_observed`.
                "observable": True,
                "what_is_observed": WHAT_IS_OBSERVABLE[direccion],
                "penalises_considering_pertinent_information": False,
                "why": ("el contexto apunta a esta misma familia: el paciente ES lo que el turno anterior sugería"
                        if direccion == CONCORDANT else
                        "el contexto apunta a otra familia que se le parece: el paciente NO es lo que sugería"),
                "approval": PROPOSED,
            })
    return filas


def pairings_by_direction() -> dict:
    """Las parejas agrupadas por dirección. Las dos listas importan; ninguna es el resto de la otra."""
    salida: dict = {CONCORDANT: [], DISCORDANT: []}
    for fila in pairings():
        salida[fila["direction"]].append(fila)
    return salida


def both_directions_are_available() -> dict:
    """Si el repositorio puede producir HOY las dos situaciones, que es lo que la decisión docente pide conservar."""
    por_direccion = pairings_by_direction()
    return {direccion: tuple(f["family"] for f in filas if f["variants"])
            for direccion, filas in por_direccion.items()}


def what_is_delivered_versus_what_is_used() -> dict:
    """La separación que el mandato pide, dicha como dos preguntas distintas con dos fuentes distintas.

    Es lo que impide que esta capa se convierta en un juicio: lo entregado lo sabe el encuentro por construcción; lo
    usado sólo puede salir de lo que el residente escribió, y puede no haber escrito nada sobre ello.
    """
    import encounter_framing as ef
    return {
        "delivered": {
            "question": "¿El encuentro entregó un contexto de turno simulado antes de la primera decisión?",
            "source": "el desafío y el catálogo cognitivo, por construcción; recuperable después sin retener nada",
            "provenance": ef.AUTHORED,
            "is_a_judgement": False,
        },
        "used": {
            "question": "¿El residente comparó a este paciente con ese contexto?",
            "source": "únicamente lo que el residente escribió en la página, o nada",
            "provenance": "lo expresado por el residente; la ausencia NO es desempeño insuficiente",
            "is_a_judgement": False,
            "cannot_be_inferred_from": ("que el contexto se haya entregado",
                                        "que el manejo haya sido correcto",
                                        "que el manejo haya sido incorrecto"),
        },
        "never": ("sumar las dos", "leer la ausencia como fracaso", "convertir ninguna en puntaje"),
    }


def gaps() -> list:
    """Dónde le falta a un desafío una de las DOS situaciones. Las dos se conservan, así que falta cualquiera de las dos.

    Un hueco aquí es el sitio donde una variante sintética tendría sentido curricular; no es un defecto.
    """
    huecos = []
    for challenge_id in offering_challenges():
        for direccion in (CONCORDANT, DISCORDANT):
            tiene = [f for f in pairings()
                     if f["challenge_id"] == challenge_id and f["direction"] == direccion and f["variants"]]
            if not tiene:
                huecos.append({
                    "challenge_id": challenge_id,
                    "missing_direction": direccion,
                    "what_is_missing": f"ninguna familia {direccion} con variantes en el banco",
                    "a_synthetic_variant_would": WHAT_IS_OBSERVABLE[direccion],
                })
    return huecos


def summary() -> dict:
    return {
        "unit": "challenge, not case",
        "corrects": ("un conteo anterior dijo «0 de 31 casos», cierto por caso y engañoso: "
                     "el elemento se indexa por desafío y 1 de 8 lo ofrece"),
        "offering_challenges": offering_challenges(),
        "observation_rule": OBSERVATION_RULE,
        "retired_pertinence_rule": RETIRED_PERTINENCE_RULE,
        "what_is_observable": WHAT_IS_OBSERVABLE,
        "pairings": pairings(),
        "both_directions_are_available": both_directions_are_available(),
        "delivered_versus_used": what_is_delivered_versus_what_is_used(),
        "gaps": gaps(),
        "this_is_not": ("una oportunidad declarada", "un caso creado", "un juicio sobre el residente",
                        "un puntaje", "evidencia de que el residente usó el contexto",
                        "una penalización por considerar información pertinente"),
    }
