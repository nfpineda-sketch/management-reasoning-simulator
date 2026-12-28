"""El ENCUADRE que un encuentro entrega antes de que el residente decida nada, leído de donde ya vive.

QUÉ PROBLEMA RESUELVE. Dos comportamientos del currículo de Urgencia hablan de material que el encuentro **sí**
entrega y que nadie puede señalar:

* «Separates the handover interpretation from the underlying observations» (R1-07·b1) — la **impresión de entrega**
  que seis casos catalogados añaden a la presentación;
* «Compares the current presentation with the simulated recent-case context» (R2-03·b2) — el **contexto de casos
  recientes**, una frase de un turno explícitamente simulado que se antepone a la presentación de un encuentro
  generado para ese desafío.

Las dos existen como **texto concatenado en la presentación**: nadie puede decir qué parte de lo que el residente
leyó era una interpretación de otra persona y qué parte era una observación. Este módulo lo dice, de forma
determinista, sin IA y sin copiar una sola frase del banco.

QUÉ LEE, Y DE DÓNDE. Nada de esto se escribe aquí:

* la **entrega de turno** es ``arrival_brief.brief`` — la queja y el comienzo, con quién cuenta la historia y qué
  retiene el caso (``withheld``), que es justamente lo que el residente tiene que ir a buscar;
* la **impresión de entrega** es la tabla del propio banco de casos; este módulo la consulta y **comprueba** que la
  frase esté de verdad en la presentación que el residente leyó, en vez de afirmarlo;
* el **contexto de casos recientes** es ``cognitive_catalog.BIAS_CONTEXTS``, tal como el generador lo antepone.

QUÉ NO HACE, NUNCA.

* No juzga: no dice que el residente se dejara encuadrar, ni que debiera haberlo hecho de otro modo.
* No declara una oportunidad de observación. Que un caso entregue la impresión **no** significa que el desafío sea
  observable en ese encuentro: eso lo decide la declaración congelada con el encuentro
  (``observation_opportunities``), y declararla es una decisión docente que este módulo no toma.
* No escribe el registro del encuentro, y **no** lo modifica: hoy el Management Trace no lleva ningún campo de
  encuadre, y que lo lleve es una versión nueva del registro (``clinical_trace.VERSION``) y un registro sucesor del
  ejemplo publicado. Mientras tanto, esto es una lectura que se pone **al lado**, nunca dentro.
* No cuenta nada como puntaje.
"""
from __future__ import annotations

from typing import Any, Mapping

#: Lo que un encuentro puede entregar antes de la primera decisión. Tres cosas distintas, nunca sumadas.
HANDOVER = "HANDOVER_AT_THE_DOOR"
HANDOVER_IMPRESSION = "HANDOVER_IMPRESSION"
RECENT_CASE_CONTEXT = "RECENT_CASE_CONTEXT"
ELEMENTS = (HANDOVER, HANDOVER_IMPRESSION, RECENT_CASE_CONTEXT)

#: Qué es cada uno, dicho siempre junto al elemento.
ELEMENT_MEANING = {
    HANDOVER: ("Lo que se le cuenta en la puerta: la queja, cómo empezó y quién lo cuenta. Es historia, no una "
               "interpretación."),
    HANDOVER_IMPRESSION: ("Una interpretación que llega con el paciente y que nadie ha confirmado: una nota de "
                          "triaje, una derivación, lo que la familia supone. Es de otra persona, no del paciente "
                          "ni del monitor."),
    RECENT_CASE_CONTEXT: ("Una frase de un turno explícitamente simulado, sobre pacientes que el residente habría "
                          "visto antes en este turno. Es una exposición que ofrece esta simulación, nunca una "
                          "afirmación sobre su experiencia real."),
}

#: Las palabras con las que el PROPIO currículo nombra cada elemento en su declaración de oportunidad. El vínculo
#: desafío → elemento se deriva de ahí y no se escribe a mano: si mañana un desafío nombra el mismo material, lo
#: nombra con estas palabras o no lo nombra.
ELEMENT_WORDS = {
    # el currículo lo nombra de dos maneras y las dos son lo mismo: la oportunidad de R1-07 dice «handover
    # impression» y su comportamiento dice «handover interpretation». Ambas son la interpretación que llega con el
    # paciente, y ninguna es la historia de la puerta
    HANDOVER_IMPRESSION: ("handover impression", "handover interpretation"),
    RECENT_CASE_CONTEXT: ("recent-case context", "recent case context"),
    HANDOVER: ("handover",),
}

#: Hasta que una decisión docente diga otra cosa.
PROPOSED = "PROPOSED_NOT_APPROVED"

#: De dónde sale cada valor: lo escribió alguien antes del encuentro. Ningún valor de aquí es del residente.
AUTHORED = "AUTHORED"


class FramingError(ValueError):
    """Un encuadre que no se puede leer como está declarado."""


def _case(state: Mapping | None) -> dict:
    spec = dict((state or {}).get("encounter_spec") or {})
    case = spec.get("clinical_case")
    return dict(case) if isinstance(case, Mapping) else {}


def _bank_impressions() -> dict:
    """La tabla del propio banco. Se consulta, no se copia: una segunda copia de estas frases sería una segunda
    fuente que se desincroniza, que es exactamente lo que esta capa no puede permitirse. Una prueba exige que
    ninguna de esas frases esté escrita en este archivo."""
    import clinical_cases
    found = getattr(clinical_cases, "HANDOVER_CONTEXT", None)
    if found is None:                       # el nombre público aún no existe en el banco; TD: una línea allí
        found = getattr(clinical_cases, "_HANDOVER_CONTEXT", {})
    return {str(key): str(value) for key, value in dict(found or {}).items()}


def handover_impression_of(case_id: str | None) -> str | None:
    """The authored handover sentence this case appends to the presentation, or None (CT-2, closes R1-07.b1).

    Indexed by case, which is why it is RECOVERABLE after the encounter: the attempt keeps the case, so nothing has
    to be retained during the encounter to read this later. It is the bank's own authored text and it is returned
    verbatim, never composed. Six catalogued cases have one; every other case has none, and none is not an absence
    of performance. Reading it changes no state.
    """
    if not case_id:
        return None
    text = (_bank_impressions().get(str(case_id)) or "").strip()
    return text or None


def recent_case_context_of(challenge_id: str | None) -> str | None:
    """La frase de turno simulado que este desafio antepone a la presentacion, o None.

    Recuperable DESPUES del encuentro sin que este retenga nada: el intento ya guarda el `challenge_id`, el desafio
    declara su sesgo y el sesgo declara su texto. Es material que el encuentro OFRECIO, nunca una afirmacion sobre la
    experiencia real del residente ni evidencia de que lo haya tenido en cuenta.
    """
    if not challenge_id:
        return None
    try:
        import cognitive_catalog as cc
    except Exception:
        return None
    bias_id = (cc.BIAS_CHALLENGES.get(str(challenge_id)) or {}).get("bias_id")
    if not bias_id:
        return None
    text = ((cc.BIAS_CONTEXTS.get(bias_id) or {}).get("prime_text") or "").strip()
    return text or None


def _prime_texts() -> dict:
    """El contexto de turno simulado, tal como el catálogo cognitivo lo declara: sesgo → frase."""
    import cognitive_catalog
    return {str(key): str(dict(value or {}).get("prime_text") or "")
            for key, value in dict(getattr(cognitive_catalog, "BIAS_CONTEXTS", {}) or {}).items()
            if dict(value or {}).get("prime_text")}


def _element(name: str, text: str | None, source: str, *, shown: str = "",
             extra: Mapping | None = None) -> dict:
    """Un elemento del encuadre, con su procedencia y la comprobación de que llegó a la pantalla."""
    said = str(text or "").strip()
    found = {"element": name, "meaning": ELEMENT_MEANING[name], "supplied": bool(said),
             "text": said or None, "provenance": AUTHORED, "source": source,
             # no se afirma que el residente lo leyera: se COMPRUEBA contra el texto que el encuentro le muestra
             # antes de su primera decisión (la presentación más el bloque de entrega que la aplicación le añade)
             "in_what_the_resident_read": bool(said) and said in str(shown or ""),
             "approval": PROPOSED}
    return {**found, **dict(extra or {})}


def framing_of(state: Mapping | None) -> dict:
    """El encuadre de UN encuentro, elemento por elemento, con lo que no se entregó dicho como tal.

    Determinista y sin IA: lee el caso del encuentro y las dos tablas declaradas, y comprueba cada frase contra la
    presentación. Nunca juzga, nunca declara una oportunidad y nunca toca el registro.
    """
    import arrival_brief
    case = _case(state)
    spec = dict((state or {}).get("encounter_spec") or {})
    presentation = str(spec.get("presentation") or case.get("presentation") or "")
    brief = arrival_brief.brief(state if isinstance(state, Mapping) else {})
    handed = " ".join(text for text in (brief.get("complaint"), brief.get("course")) if text).strip()
    # lo que el encuentro le pone delante antes de su primera decisión: la presentación y el bloque de entrega que
    # la aplicación le añade (``arrival_brief.handover``), que es donde viven la queja, el comienzo y quién cuenta
    shown = presentation + arrival_brief.handover(state if isinstance(state, Mapping) else {}, prefix=" ")
    elements = [
        _element(HANDOVER, handed, "arrival_brief.brief (history.chief_complaint, history.onset)",
                 shown=shown,
                 extra={"told_by": brief.get("source") or None,
                        # lo que el caso tiene y NO entrega: es lo que hay que ir a buscar, no una omisión de nadie
                        "withheld_until_asked": list(brief.get("withheld") or ()),
                        "handed_over_fields": list(arrival_brief.HANDED_OVER)}),
        _element(HANDOVER_IMPRESSION, _bank_impressions().get(str(case.get("id") or "")),
                 "the case bank's own handover table", shown=shown),
        _element(RECENT_CASE_CONTEXT, dict(spec.get("teaching_context") or {}).get("prime_text"),
                 "encounter_spec.teaching_context.prime_text (cognitive_catalog.BIAS_CONTEXTS)", shown=shown),
    ]
    supplied = [item["element"] for item in elements if item["supplied"]]
    return {
        "schema": "encounter_framing_v1",
        "case_id": case.get("id") or None,
        "elements": elements,
        "supplied": supplied,
        "not_supplied": [{"element": item["element"],
                          "why": "Este encuentro no lo entrega: ningún texto suyo lo declara."}
                         for item in elements if not item["supplied"]],
        "approval": PROPOSED,
        "what_this_is_not": ("Una lectura del encuadre que el encuentro entregó. No dice nada de la conducta del "
                            "residente, no declara ninguna oportunidad de observación y no forma parte del "
                            "registro del encuentro."),
    }


def challenges_naming(element: str) -> list:
    """Qué desafíos nombran ese elemento **en sus propias palabras**, en su declaración de oportunidad.

    Derivado, no escrito: la frase que lo nombra es la del currículo (``CHALLENGE_MAPPINGS[...]["opportunity"]``).
    """
    import competency_mapping
    words = ELEMENT_WORDS.get(str(element)) or ()
    found = []
    for challenge_id, mapping in competency_mapping.CHALLENGE_MAPPINGS.items():
        said = str(mapping.get("opportunity") or "").lower()
        matched = [word for word in words if word in said]
        if matched:
            found.append({"challenge_id": challenge_id, "matched_words": matched,
                          "opportunity": mapping.get("opportunity")})
    return found


def element_named_in(text: str) -> str | None:
    """Qué elemento del encuadre nombra esta frase, con las palabras del propio currículo. None si ninguno.

    El orden importa: «handover impression» nombra la impresión, no la entrega de la puerta, y por eso la entrega
    se mira al final.
    """
    said = str(text or "").lower()
    for element in (HANDOVER_IMPRESSION, RECENT_CASE_CONTEXT, HANDOVER):
        if any(word in said for word in ELEMENT_WORDS.get(element) or ()):
            return element
    return None


def supplied_for(framing: Mapping | None, element: str | None) -> dict | None:
    """Qué dice un encuadre ya leído sobre ese elemento. None cuando no hay encuadre o no hay elemento."""
    if not framing or not element:
        return None
    for item in dict(framing).get("elements") or ():
        if dict(item).get("element") == element:
            found = dict(item)
            return {"element": element, "supplied": found.get("supplied"),
                    "in_what_the_resident_read": found.get("in_what_the_resident_read"),
                    "text": found.get("text"), "source": found.get("source"),
                    "what_it_is_not": ("Que el encuentro lo entregue no dice nada de lo que el residente hizo con "
                                      "ello, y no declara ninguna oportunidad de observación.")}
    return None


def survey() -> dict:
    """Qué encuadre entrega cada caso del banco congelado. Un inventario medido, nunca una declaración.

    Es la evidencia que la clase A de DF-25 pedía para R1-07 («declarar R1-07 por caso en los casos con impresión
    de entrega redactada») y para R2-03. Declarar la oportunidad sigue siendo la decisión docente.
    """
    import clinical_cases
    impressions = _bank_impressions()
    cases, families = [], {}
    for family_name, family in sorted(clinical_cases.FAMILIES.items()):
        for variant in family.get("variants") or ():
            case_id = str(variant.get("id"))
            state = {"encounter_spec": {"clinical_case": clinical_cases.variant_by_id(case_id)}}
            reading = framing_of(state)
            entry = {"case_id": case_id, "family": family_name,
                     "supplied": reading["supplied"],
                     "handover_impression": case_id in impressions}
            cases.append(entry)
            seen = families.setdefault(family_name, {"cases": 0, "with_handover_impression": 0})
            seen["cases"] += 1
            seen["with_handover_impression"] += 1 if entry["handover_impression"] else 0
    return {
        "schema": "encounter_framing_survey_v1",
        "cases": cases, "families": families,
        "totals": {"cases": len(cases),
                   "with_handover_impression": len([item for item in cases if item["handover_impression"]]),
                   # ningún caso del banco lo trae: el contexto de turno llega sólo a un encuentro generado
                   "with_recent_case_context": len([item for item in cases
                                                    if RECENT_CASE_CONTEXT in item["supplied"]])},
        "recent_case_context_reaches": ("Sólo un encuentro GENERADO para el desafío que lo declara: el generador "
                                        "antepone la frase a la presentación (cognitive_generator). Ningún caso "
                                        "del banco la trae."),
        "approval": PROPOSED,
        "what_this_is_not": ("Un inventario de lo que cada caso entrega. No declara ninguna oportunidad de "
                            "observación, no ordena los casos y no evalúa nada."),
    }


def coverage() -> dict:
    """Para cada desafío que nombra un elemento del encuadre: qué casos de sus propias familias lo entregan.

    Cruza tres cosas que ya existen y no inventa ninguna: las familias que el desafío declara
    (``curriculum.CHALLENGES[...]["families"]``), el inventario de arriba y las palabras del propio desafío.
    """
    import curriculum
    inventory = survey()
    by_case = {item["case_id"]: item for item in inventory["cases"]}
    found = []
    for element in (HANDOVER_IMPRESSION, RECENT_CASE_CONTEXT):
        for named in challenges_naming(element):
            challenge = dict(curriculum.CHALLENGES.get(named["challenge_id"]) or {})
            declared = tuple(challenge.get("families") or ())
            reachable = [item for item in inventory["cases"] if item["family"] in declared]
            supplying = [item["case_id"] for item in reachable if element in item["supplied"]]
            found.append({
                "challenge_id": named["challenge_id"], "element": element,
                "opportunity": named["opportunity"],
                "declared_families": list(declared),
                "cases_in_those_families": [item["case_id"] for item in reachable],
                "cases_that_supply_it": supplying,
                "cases_that_do_not": [item["case_id"] for item in reachable if item["case_id"] not in supplying],
            })
    return {"schema": "encounter_framing_coverage_v1", "by_challenge": found,
            "cases_read": len(by_case), "approval": PROPOSED,
            "what_this_is_not": ("Qué casos entregan el material que un desafío nombra. No es una declaración de "
                                "oportunidad, que se decide caso por caso y la confirma una persona docente.")}
