"""Cuándo el contexto de turno simulado es **curricularmente pertinente**, y cuándo es un adorno.

POR QUÉ EXISTE. El mandato del 2026-12-28 autoriza «crear variantes sintéticas de casos donde este contexto sea
curricularmente pertinente» y pide «separar la información entregada de la forma en que el residente la utiliza».
Para crear variantes donde el contexto sea pertinente hay que saber primero dónde lo es, y nadie lo había medido.

CORRECCIÓN DE UNA MEDICIÓN ANTERIOR. Un conteo previo de este repositorio dijo «0 de 31 casos ofrecen
`RECENT_CASE_CONTEXT`». Es cierto **por caso** y engañoso: el elemento se indexa por **desafío**, no por caso
(`encounter_framing.recent_case_context_of(challenge_id)`), y un desafío de ocho sí lo ofrece. La unidad correcta es
el desafío, y la pregunta útil no es cuántos lo ofrecen sino **con qué paciente se empareja**.

QUÉ MIDE. El contexto de disponibilidad declarado habla de pacientes «with respiratory infection», y el desafío que
lo ofrece apunta a dos familias. Eso hace que sus parejas sean dos cosas opuestas:

* con una **neumonía**, el contexto apunta HACIA la respuesta correcta: el paciente es una infección respiratoria, y
  dejarse llevar por el turno anterior acierta. No discrimina nada.
* con una **embolia pulmonar**, el contexto apunta EN CONTRA: el paciente se parece a una infección y no lo es, y
  dejarse llevar por el turno anterior falla. Ahí sí hay algo que observar.

La pertinencia es esa diferencia, y se deriva de lo que el propio desafío y el propio catálogo declaran, no de una
opinión escrita aquí.

QUÉ NO HACE. No declara ninguna oportunidad, no crea ningún caso, no cambia ningún desafío y no juzga a nadie. Que
un contexto sea pertinente no dice que el residente lo haya usado: **lo entregado y el uso son dos cosas distintas**,
y esta capa sólo mide lo entregado. Sólo lee.
"""
from __future__ import annotations

from pathlib import Path

AQUI = Path(__file__).resolve().parent

#: Las dos direcciones que un contexto puede tener respecto del paciente con el que se empareja. No son grados de
#: una escala: son dos cosas distintas, y por eso no se suman ni se promedian.
CONSONANT = "CONSONANT_WITH_THE_CORRECT_ANSWER"
DISCORDANT = "DISCORDANT_WITH_THE_CORRECT_ANSWER"

#: Qué hace de una pareja algo que vale la pena observar. Se declara aquí porque es un criterio, y un criterio que no
#: se escribe se aplica a ojo. No es una aprobación: es la regla con la que esta medición responde.
PERTINENCE_RULE = (
    "Una pareja contexto × paciente es curricularmente pertinente cuando el contexto apunta EN CONTRA de la "
    "respuesta correcta. Si apunta a favor, seguir el contexto acierta, y entonces la pareja no distingue a quien "
    "compara de quien no compara: no hay nada que observar. Esto es una regla de qué OBSERVAR, nunca un juicio "
    "sobre el residente ni un puntaje."
)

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
            direccion = CONSONANT if familia in apunta else DISCORDANT
            filas.append({
                "challenge_id": challenge_id,
                "bias_id": bias_id,
                "context_text": texto,
                "family": familia,
                "family_label": clc.FAMILIES.get(familia, {}).get("label"),
                "variants": tuple(variantes),
                "direction": direccion,
                "pertinent": direccion == DISCORDANT,
                "why": ("el contexto apunta a esta misma familia, así que seguirlo acierta"
                        if direccion == CONSONANT else
                        "el contexto apunta a otra familia que se le parece, así que seguirlo falla"),
                "approval": PROPOSED,
            })
    return filas


def pertinent_pairings() -> list:
    return [f for f in pairings() if f["pertinent"]]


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
    """Dónde falta una pareja pertinente: un contexto declarado sin ninguna familia discordante a la que apuntar.

    Un hueco aquí es lo que el mandato autoriza a llenar con una variante sintética. Un hueco NO es un defecto: es
    el sitio donde una variante tendría sentido curricular, que es cosa distinta.
    """
    huecos = []
    for challenge_id in offering_challenges():
        pertinentes = [f for f in pairings()
                       if f["challenge_id"] == challenge_id and f["pertinent"] and f["variants"]]
        if not pertinentes:
            huecos.append({"challenge_id": challenge_id,
                           "what_is_missing": "ninguna familia discordante con variantes en el banco",
                           "a_synthetic_variant_would": "dar un paciente que se parezca al contexto y no lo sea"})
    return huecos


def summary() -> dict:
    return {
        "unit": "challenge, not case",
        "corrects": ("un conteo anterior dijo «0 de 31 casos», cierto por caso y engañoso: "
                     "el elemento se indexa por desafío y 1 de 8 lo ofrece"),
        "offering_challenges": offering_challenges(),
        "pertinence_rule": PERTINENCE_RULE,
        "pairings": pairings(),
        "pertinent": [(f["challenge_id"], f["family"]) for f in pertinent_pairings()],
        "delivered_versus_used": what_is_delivered_versus_what_is_used(),
        "gaps": gaps(),
        "this_is_not": ("una oportunidad declarada", "un caso creado", "un juicio sobre el residente",
                        "un puntaje", "evidencia de que el residente usó el contexto"),
    }
