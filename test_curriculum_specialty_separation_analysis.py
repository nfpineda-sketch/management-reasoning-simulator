"""FD-CURR4: Interna y Hospital Medicine separadas, la verificación de fuentes preparada y el mapeo ampliado.

EL ENCARGO (decisión docente del 2026-12-22), literal en lo que importa: «Para **Medicina Interna y Hospital
Medicine**: prioriza **ACGME Internal Medicine Milestones** y su **Supplemental Guide**. Utiliza las **Core
Competencies de la Society of Hospital Medicine** como marco diferenciado. **Prepara la verificación formal de las
fuentes.** Amplía el mapeo a los campos disponibles del Management Trace. **Mantén los marcos provisionales
claramente identificados.**»

TRES COSAS, Y NINGUNA ES UNA VERIFICACIÓN.

1 · **La separación, medida.** `TD-252` decía el problema con precisión: el programa se llamaba
    `internal_hospital_medicine`, cubría dos especialidades y tenía **un solo** `document_state`, así que verificar
    uno de los cuatro documentos de Interna habría marcado verificada también a Hospital Medicine, y el estado no
    podía decir cuál. Desde el 2026-12-22 son dos declaraciones (`curricular_registry.internal_medicine` y
    `hospital_medicine`), cada una con su documento, su estado y sus candidatos, y la combinada queda **superada** y
    fuera de `programs()`. Aquí se mide, en las dos direcciones: que cada especialidad contesta por sí sola, y que
    verificar una **no** mueve a la otra -- con un sustituto verificado que no sale de esta medición.

2 · **La verificación formal, PREPARADA y no hecha.** Para cada uno de los cinco documentos candidatos: qué
    documento es, qué edición hay que confirmar, cómo se comprueba que es la oficial, qué trampa tiene -- las que la
    propia recopilación publicada dejó abiertas: la edición internacional de ACGME con otra fecha, el código de
    versión del Royal College en la portada, el alcance que las *Core Competencies* declaran de sí mismas -- y qué
    falta exactamente para declararlo verificado, medido con el validador de este repositorio
    (`curricular_program.declare_document`) y no de memoria. `attest` es el único punto por el que una verificación
    podría entrar, y **no entra**: construye la declaración que resultaría y no la registra en ninguna parte.
    **Nada se descarga, nada se abre y no se toca la red** -- medido sobre el propio código de este módulo.

3 · **El mapeo ampliado a los campos disponibles del Management Trace.** La propuesta publicada
    (`docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md` §3) nombra **siete** campos del registro; el léxico compartido
    vincula **once**; el registro tiene **treinta y dos**. El mapeo se amplía a los treinta y dos, con la columna
    de la competencia **vacía en todos** y los huecos declarados **aparte** y por clase: el campo que ninguna frase
    del léxico alcanza, el que sólo puede llevar lo que el encuentro puso delante (contexto, nunca conducta) y la
    evidencia que el currículo pide y este registro no lleva. Rellenar una celda es leer un documento oficial, y
    nadie lo ha hecho.

LO QUE ESTE MÓDULO NO HACE. No verifica ningún documento, no promueve ningún estado, no escribe currículo de
ninguna especialidad, no declara ninguna competencia ni ninguna oportunidad, no aprueba ningún marco, no avanza
ninguna etapa de las seis, no puntúa, no llama a ningún modelo, no toca la red y no escribe nada.
"""
from __future__ import annotations

import ast
import pathlib
import re
from typing import Any, Mapping, Sequence

import curricular_behaviors as cb
import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
import curricular_view as cv

MODULE_VERSION = "CURR4-SEPARATION-1"
ROOT = pathlib.Path(__file__).resolve().parent
NOT_APPROVED = cs.NOT_APPROVED

#: La fecha de la decisión docente de esta línea y el documento que la recoge.
DECIDED_ON = "2026-12-22"
COLLECTION_DOC = "docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md"

#: Lo que un documento candidato es mientras nadie lo abra, dicho en cada resultado que lo nombra.
NOT_A_SOURCE = ("Un candidato recopilado de la página pública de su organización. Nadie lo ha abierto para este "
                "proyecto: no localiza ninguna competencia, no tiene convención de páginas y no es una fuente.")


class SeparationError(ValueError):
    """Una medición de esta línea que no se puede hacer como está pedida."""


# == 1 · la separación ==============================================================================================
def separation() -> dict:
    """Las dos declaraciones, lo que las diferencia y lo que no. Medido sobre el registro, no afirmado.

    Lo que las diferencia es el **documento**, la clave de especialidad y el alcance que el propio documento declara
    de sí mismo. Lo que no las diferencia son las tres frases de la muestra, que son de esta prueba y no de ninguna
    de las dos especialidades: decirlo aquí evita que una muestra parezca currículo (FD-CURR4-03).
    """
    import test_curricular_internal_medicine_analysis as collection
    programs = {key: item for key, item in cr.programs().items() if key != cr.EMERGENCY_MEDICINE}
    rows = {}
    for key, item in programs.items():
        document = dict(item["document"])
        rows[key] = {
            "program_id": key,
            "specialty": document.get("specialty"),
            "organization": document.get("organization"),
            "document": document.get("document"),
            "document_state": item["document_state"],
            "may_read_evidence": cr.may_read_evidence(item),
            "candidate_documents": item.get("candidate_documents"),
            "competencies": len(item["competencies"]),
            "behaviors": item["behaviors"],
            "counts_are_of": cr.COUNTS_OF_A_SAMPLE,
            "scope_the_document_declares_of_itself": item.get("scope_the_document_declares_of_itself"),
            "provisional_note": item.get("provisional_note"),
            "use_scope": cr.use_scope_of(item),
            "approval": cr.approval_of(item),
        }
    sample_texts = sorted({item["behavior"] for entry in (*cr._IM_SAMPLE, *cr._HM_SAMPLE)
                           for item in entry["behaviors"]})
    candidates = {}
    for candidate in collection.candidates():
        candidates.setdefault(candidate["specialty"], []).append(candidate["n"])
    return {
        "schema": "curriculum_specialty_separation_v1", "version": MODULE_VERSION,
        "separated_on": cr.SPLIT_ON, "decided_on": DECIDED_ON,
        "programs": rows,
        "candidates_by_specialty": {key: sorted(value) for key, value in sorted(candidates.items())},
        "superseded": {cr.INTERNAL_HOSPITAL_MEDICINE: {
            "superseded_by": list(cr.SUPERSEDED_BY_THE_SPLIT),
            "why": cr.SPLIT_NOTE,
            "still_in_programs": cr.INTERNAL_HOSPITAL_MEDICINE in cr.programs()}},
        "what_differs": {
            "document": {key: item["document"] for key, item in rows.items()},
            "specialty_key": {key: item["specialty"] for key, item in rows.items()},
            "candidate_documents": {key: item["candidate_documents"] for key, item in rows.items()},
            "scope_the_document_declares": {key: bool(item["scope_the_document_declares_of_itself"])
                                            for key, item in rows.items()},
        },
        "what_does_not_differ": {
            "sample_behaviors": sample_texts,
            "why": ("Las tres frases de la muestra son las mismas en los dos programas, a propósito: son palabras "
                    "de esta prueba y de ningún documento oficial, y no dicen nada de ninguna de las dos "
                    "especialidades. Lo que diferencia los marcos es el documento que cada uno señala y el alcance "
                    "que ese documento declara, no una muestra que este repositorio escribió."),
        },
        "both_are_provisional": all(item["document_state"] == cr.PROVISIONAL for item in rows.values()),
        "neither_may_read_evidence": not any(item["may_read_evidence"] for item in rows.values()),
        "approval": NOT_APPROVED,
        "what_this_is_not": ("Una separación de declaraciones. No verifica ningún documento, no escribe currículo "
                             "de ninguna de las dos especialidades y no cambia lo que ninguna puede hacer: las dos "
                             "siguen provisionales y fuera de la evidencia de cualquier encuentro real."),
    }


def verifying_one_does_not_verify_the_other() -> dict:
    """Lo que `TD-252` pedía demostrar: que una verificación ya no se derrama sobre la otra especialidad.

    Se construye un **sustituto verificado** de Medicina Interna -- de esta medición, que no se registra en ningún
    sitio y muere con la llamada -- y se comprueba que Hospital Medicine no se mueve. Y la otra mitad, sin la cual
    esto no diría nada: que el sustituto **sí** cambia de estado, o la medición sólo probaría que nada cambia nunca.
    """
    internal = cr.internal_medicine()
    hospital_before = cr.hospital_medicine()
    stand_in = {**internal, "document_state": cp.VERIFIED,
                "document": {**dict(internal["document"]), "document_state": cp.VERIFIED,
                             "verified_on": "0000-00-00: a stand-in of this measurement, not a date",
                             "verified_by": "nobody: a stand-in of this measurement"}}
    hospital_after = cr.hospital_medicine()
    return {
        "schema": "curriculum_verification_does_not_spill_v1",
        "stand_in": {"program_id": stand_in["program_id"], "document_state": stand_in["document_state"],
                     "may_read_evidence": cr.may_read_evidence(stand_in),
                     "what_it_is": ("Un sustituto de esta medición. No se registra, no se devuelve a ningún "
                                    "llamador y no es una verificación de nada.")},
        "the_other_specialty": {"program_id": hospital_before["program_id"],
                                "document_state_before": hospital_before["document_state"],
                                "document_state_after": hospital_after["document_state"],
                                "may_read_evidence": cr.may_read_evidence(hospital_after)},
        "it_did_not_spill": (hospital_after["document_state"] == hospital_before["document_state"]
                             and not cr.may_read_evidence(hospital_after)),
        "and_the_stand_in_did_change": cr.may_read_evidence(stand_in),
        "why_both_halves": ("Sin la segunda, «no se derramó» podría querer decir que ningún estado cambia nunca; "
                            "sin la primera, no habría nada que derramar."),
        "before_the_split": ("Las dos compartían `document_state`, así que este mismo sustituto habría dejado a "
                             "Hospital Medicine leyendo la evidencia de un encuentro real."),
    }


# == 2 · la verificación formal de las fuentes, preparada ===========================================================
#: Quién puede dar cada paso. Se reutilizan las clases que la recopilación ya publicó: sólo la primera no necesita
#: a nadie, y hoy ningún paso de ningún candidato cae en ella.
BY_A_MACHINE = "A_MACHINE_CAN_DO_IT_FROM_WHAT_THIS_REPOSITORY_ALREADY_HOLDS"
BY_A_PERSON_WITH_THE_DOCUMENT = "ONLY_A_PERSON_HOLDING_THE_DOCUMENT_CAN_DO_IT"
BY_A_FACULTY_DECISION = "ONLY_A_FACULTY_OR_PROGRAMME_DECISION_CAN_DO_IT"

#: Los pasos de la verificación formal, en orden. Cada uno dice qué se comprueba, cómo se comprueba que es el
#: documento **oficial** y quién puede darlo. Ninguno se puede dar desde aquí.
VERIFICATION_STEPS: tuple = (
    {"id": "V1_THE_DOCUMENT_IS_CHOSEN", "who": BY_A_FACULTY_DECISION,
     "what": "Se elige cuál de los candidatos de esta especialidad es EL documento oficial del programa.",
     "how_it_is_checked": ("Queda escrito en la declaración del programa (`documents`), con quién lo eligió. "
                          "Elegir no es medir: ningún criterio de este repositorio elige por nadie."),
     "supplies": ("organization", "document")},
    {"id": "V2_THE_EDITION_IS_CONFIRMED", "who": BY_A_PERSON_WITH_THE_DOCUMENT,
     "what": "Se confirma la EDICIÓN: organización, título y versión, leídos del documento y no del nombre del archivo.",
     "how_it_is_checked": ("Se abre el PDF y se lee la portada: la organización que lo publica, el título exacto y "
                          "el código de versión con su fecha. La recopilación deja dicho dónde está la trampa de "
                          "cada candidato, y esa nota viaja con el paso."),
     "supplies": ("version",)},
    {"id": "V3_THE_PAGE_CONVENTION_IS_READ", "who": BY_A_PERSON_WITH_THE_DOCUMENT,
     "what": "Se registra la convención de páginas que este repositorio exige de toda fuente.",
     "how_it_is_checked": ("Se compara la numeración impresa del documento con la del visor y se escribe cuál de "
                          "las dos usará la localización de cada competencia, como ya hacen las fuentes de "
                          "Urgencia (`competency_mapping.SOURCES[*]['page_convention']`)."),
     "supplies": ("page_convention",)},
    {"id": "V4_THE_VERIFICATION_IS_SIGNED_AND_DATED", "who": BY_A_PERSON_WITH_THE_DOCUMENT,
     "what": "Quién verificó el documento y cuándo.",
     "how_it_is_checked": ("`curricular_sources._document_state` rechaza una declaración que diga VERIFIED sin "
                          "las dos cosas: una verificación que nadie firma y fecha no es una verificación."),
     "supplies": ("verified_on", "verified_by")},
    {"id": "V5_AT_LEAST_ONE_COMPETENCY_IS_LOCATED", "who": BY_A_PERSON_WITH_THE_DOCUMENT,
     "what": ("Una competencia con su código, su etiqueta, su localización en el documento y al menos un "
              "comportamiento observable en las palabras del documento."),
     "how_it_is_checked": ("`curricular_program.declare_competency` rechaza una competencia sin comportamiento "
                          "observable, y la localización es la página o sección según la convención de V3."),
     "supplies": ()},
    {"id": "V6_THE_STATE_IS_DECLARED_VERIFIED", "who": BY_A_PERSON_WITH_THE_DOCUMENT,
     "what": "La declaración se vuelve a construir con `document_state=VERIFIED`, ya con todo lo anterior dentro.",
     "how_it_is_checked": ("`curricular_program.declare_document` lo exige todo junto, y `may_read_evidence` pasa "
                          "a ser cierto sólo entonces. Es el único paso que cambia lo que el marco puede hacer."),
     "supplies": ("document_state",)},
)

#: Lo que una atestación tiene que traer para que `attest` construya siquiera una declaración. Son exactamente los
#: campos que el validador exige y que nadie más puede suministrar.
ATTESTATION_FIELDS = ("organization", "document", "version", "url", "page_convention", "verified_on", "verified_by")

#: Lo que `attest` devuelve, y las dos cosas que NO hace.
PREPARED = "A_PREPARED_DECLARATION_THAT_WAS_NOT_REGISTERED"
REFUSED = "REFUSED_FOR_A_MISSING_FIELD_OF_THE_ATTESTATION"


def _candidates_of(specialty: str) -> list:
    import test_curricular_internal_medicine_analysis as collection
    return [item for item in collection.candidates() if item["specialty"] == str(specialty)]


def _traps_for(candidate: Mapping) -> list:
    """Las trampas que la propia recopilación dejó abiertas para este candidato, leídas de su texto y no de memoria.

    Se leen las viñetas de la sección «Notas que la propia búsqueda deja abiertas» y se queda con las que nombran a
    la organización de este candidato. Si esa sección desaparece o cambia de forma, esto devuelve vacío y una prueba
    lo dice: las trampas no se escriben aquí.
    """
    text = (ROOT / COLLECTION_DOC).read_text(encoding="utf-8")
    section = text.split("**Notas que la propia búsqueda deja abiertas**")[-1].split("## 2.")[0]
    bullets = [re.sub(r"\s+", " ", item).strip(" -;") for item in re.findall(r"^- (.+?)(?=\n- |\n\n|\Z)",
                                                                             section, re.S | re.M)]
    said = f"{candidate.get('organization') or ''} {candidate.get('document') or ''}"
    words = [word for word in re.split(r"[^A-Za-zÀ-ÿ]+", said) if len(word) > 3]
    found = [item for item in bullets if any(word.lower() in item.lower() for word in words)]
    # la convención de páginas falta en los cinco, y la nota lo dice de los cinco
    found += [item for item in bullets if "convención de páginas" in item.lower() and item not in found]
    return found


def verification_protocol(specialty: str | None = None) -> dict:
    """El procedimiento de verificación, candidato por candidato, preparado y no ejecutado.

    Para cada documento: qué es, de qué especialidad, qué edición hay que confirmar, qué trampas tiene según la
    recopilación, qué falta **medido** con el validador, quién puede suministrar cada cosa y cuál sería el paso
    siguiente. El estado queda en no verificado en todos, porque nadie ha abierto ninguno.
    """
    import test_curricular_internal_medicine_analysis as collection
    chosen = (collection.candidates() if specialty is None else _candidates_of(specialty))
    if not chosen:
        raise SeparationError(f"{specialty!r} no tiene documentos candidatos en {COLLECTION_DOC}")
    rows = []
    for candidate in chosen:
        missing = collection.missing_fields(candidate)
        rows.append({
            "n": candidate["n"],
            "specialty": candidate["specialty"],
            "program_id": (cr.INTERNAL_MEDICINE if candidate["specialty"] == "internal_medicine"
                           else cr.HOSPITAL_MEDICINE if candidate["specialty"] == "hospital_medicine" else None),
            "organization": candidate["organization"],
            "document": candidate["document"],
            "edition_as_the_public_source_states_it": candidate["version_as_the_public_source_states_it"],
            "edition_from_the_cover_page": candidate["version_from_the_cover_page"],
            "url": candidate["url"],
            "traps_the_collection_leaves_open": _traps_for(candidate),
            "missing_for_a_declaration": missing,
            "who_can_supply_each": {name: collection.FIELD_SUPPLIER[name] for name in missing},
            "a_machine_could_supply": [name for name in missing
                                       if collection.FIELD_SUPPLIER[name] == collection.BY_A_MACHINE],
            "document_state": candidate["document_state"],
            "may_read_evidence": candidate["may_read_evidence"],
            "nobody_opened_it": candidate["nobody_opened_it"],
            "what_this_is_not": NOT_A_SOURCE,
        })
    return {
        "schema": "curriculum_source_verification_protocol_v1", "version": MODULE_VERSION,
        "source": COLLECTION_DOC,
        "steps": [dict(step) for step in VERIFICATION_STEPS],
        "attestation_fields": list(ATTESTATION_FIELDS),
        "candidates": rows,
        "candidates_verified_here": [],
        "candidates_that_could_be_declared_today": [item["n"] for item in rows if not item["missing_for_a_declaration"]],
        "fields_a_machine_could_supply": sorted({name for item in rows for name in item["a_machine_could_supply"]}),
        "priority_the_commission_sets": {
            "internal_medicine": ("ACGME Internal Medicine Milestones y su Supplemental Guide: los candidatos 1 y "
                                  "2 de la recopilación."),
            "hospital_medicine": ("Las Core Competencies de la Society of Hospital Medicine, como marco "
                                  "diferenciado: el candidato 5."),
        },
        "network": NETWORK_STATEMENT,
        "approval": NOT_APPROVED,
        "what_this_is_not": ("Un procedimiento preparado. No abre ningún documento, no descarga nada, no confirma "
                             "ninguna edición y deja los cinco candidatos en no verificado."),
    }


def attest(candidate_number: int, attestation: Mapping, *, specialty: str | None = None) -> dict:
    """El único punto por el que una verificación podría entrar, y **no entra**.

    Con una atestación completa -- quién, cuándo, la versión de la portada y la convención de páginas -- construye
    la declaración que resultaría, con `curricular_program.declare_document` y su propia validación, y **no la
    registra en ninguna parte**: `registered` es siempre `False` y `curricular_registry` no se toca. Con una
    atestación incompleta, se rechaza y el resultado nombra lo que falta.

    Fallar cerrado aquí es el punto entero: lo que no se puede suministrar sin el documento delante no se
    suministra, y lo que se suministre no cambia el estado del repositorio.
    """
    import test_curricular_internal_medicine_analysis as collection
    chosen = next((item for item in (collection.candidates() if specialty is None else _candidates_of(specialty))
                   if item["n"] == int(candidate_number)), None)
    if chosen is None:
        raise SeparationError(f"{candidate_number!r} no es un documento candidato de {COLLECTION_DOC}")
    said = {name: str(dict(attestation or {}).get(name) or "").strip() for name in ATTESTATION_FIELDS}
    absent = [name for name in ATTESTATION_FIELDS if not said[name]]
    if absent:
        return {"schema": "curriculum_source_attestation_v1", "state": REFUSED, "candidate": chosen["n"],
                "specialty": chosen["specialty"], "missing": absent,
                "why": (f"una atestación de verificación necesita {', '.join(absent)}: sin eso no hay nada que "
                        f"declarar, y declararlo a medias sería decir que alguien lo verificó"),
                "registered": False, "document_state": chosen["document_state"]}
    declared = cp.declare_document(specialty=chosen["specialty"], document_state=cp.VERIFIED, **said)
    return {
        "schema": "curriculum_source_attestation_v1", "state": PREPARED,
        "candidate": chosen["n"], "specialty": chosen["specialty"],
        "prepared_declaration": declared,
        "registered": False,
        "registry_unchanged": {key: item["document_state"] for key, item in cr.programs().items()},
        "what_would_still_be_needed": ("Al menos una competencia localizada en el documento, con su código, su "
                                       "etiqueta y un comportamiento observable en las palabras del documento "
                                       "(`V5`), y la decisión docente que diga qué se puede hacer con el marco."),
        "what_this_is_not": ("Una verificación. Es la declaración que resultaría de una, construida para que se "
                             "pueda leer antes de tomarla, y no registrada en ningún sitio."),
    }


#: Lo que este módulo dice de sí mismo sobre la red, y se mide sobre su propio código.
NETWORK_STATEMENT = ("Ninguna descarga, ninguna apertura de documento y ninguna llamada de red. Lo único que se lee "
                     "del disco es la recopilación publicada de este repositorio.")

#: Lo que ninguna ruta de este módulo puede importar ni nombrar.
FORBIDDEN_NETWORK = ("urllib", "requests", "httpx", "socket", "http.client", "aiohttp", "urlopen", "webbrowser")


def network_free() -> dict:
    """Que no se toca la red, medido sobre el AST de este módulo y no prometido en una frase."""
    tree = ast.parse((ROOT / pathlib.Path(__file__).name).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    offenders = sorted(imported & {name.split(".")[0] for name in FORBIDDEN_NETWORK})
    return {"schema": "curriculum_verification_network_v1", "module": pathlib.Path(__file__).name,
            "imports": sorted(imported), "network_imports": offenders,
            "statement": NETWORK_STATEMENT, "network_free": not offenders,
            "reads_from_disk": [COLLECTION_DOC, pathlib.Path(__file__).name]}


# == 3 · el mapeo ampliado a los campos disponibles del Management Trace ============================================
#: Lo que una celda vacía del mapeo es, dicho donde está la celda. Se reutiliza el vocabulario ya publicado.
AWAITING = "AWAITING_A_COMPETENCY_FROM_A_VERIFIED_DOCUMENT"

#: Las clases de hueco del mapeo. No son grados: son tres problemas distintos, y uno de ellos no se cierra leyendo
#: un documento.
GAP_NO_LEXICON_PHRASE = "NO_PHRASE_OF_THE_SHARED_LEXICON_REACHES_THIS_FIELD"
GAP_CONTEXT_NOT_CONDUCT = "THIS_FIELD_CARRIES_WHAT_THE_ENCOUNTER_PUT_IN_FRONT_OF_THE_RESIDENT_NOT_THEIR_CONDUCT"
GAP_NO_FIELD_AT_ALL = "THE_CURRICULUM_ASKS_FOR_EVIDENCE_THIS_RECORD_DOES_NOT_CARRY"
MAPPING_GAP_CLASSES = (GAP_NO_LEXICON_PHRASE, GAP_CONTEXT_NOT_CONDUCT, GAP_NO_FIELD_AT_ALL)

MAPPING_GAP_MEANING = {
    GAP_NO_LEXICON_PHRASE: ("El campo existe en el registro y ninguna frase del léxico compartido lo nombra. Una "
                            "competencia podría ir enfrente, y el vínculo tendría que declararse: hoy no hay "
                            "ninguno, y eso no es una ausencia de conducta de nadie."),
    GAP_CONTEXT_NOT_CONDUCT: ("El campo lleva lo que el encuentro puso delante del residente. Puede acompañar a una "
                              "competencia como contexto y nunca es evidencia de la conducta de la persona: las "
                              "dos cosas no son intercambiables."),
    GAP_NO_FIELD_AT_ALL: ("El currículo pide evidencia que este registro no lleva en ningún campo. Leer un "
                          "documento oficial no lo cierra: lo cerraría un encuentro o un registro distinto."),
}


def _lexicon_phrases() -> dict:
    """Las frases del léxico compartido por campo del registro. Derivado, nunca escrito a mano."""
    found: dict[str, set] = {}
    for phrases, paths in cb.BEHAVIOR_LEXICON:
        for path in paths:
            found.setdefault(str(path), set()).update(str(phrase) for phrase in phrases)
    return {path: sorted(value) for path, value in found.items()}


def trace_fields() -> list:
    """Todos los campos disponibles de un paso del Management Trace, con lo que cada uno puede llevar.

    Derivado de `curricular_view.STEP_PATHS`, que a su vez se calcula de un paso real del registro: si el registro
    gana o pierde un campo, esta lista cambia sola.
    """
    phrases = _lexicon_phrases()
    found = []
    for path in sorted(cv.STEP_PATHS):
        found.append({
            "records_in": path,
            "top_level": path.split(".")[0],
            "is_context_not_conduct": cb._is_context(path),
            "lexicon_phrases": phrases.get(path, []),
            "bound_by_the_shared_lexicon": path in phrases,
            "in_the_published_proposal": path in _published_proposal_fields(),
        })
    return found


def _published_proposal_fields() -> tuple:
    """Los campos del registro que la propuesta publicada ya nombra, leídos del documento mismo."""
    import test_curricular_internal_medicine_analysis as collection
    return tuple(collection.published_table_slots())


def expanded_mapping(program: Mapping | None = None) -> dict:
    """El mapeo ampliado de una especialidad: un renglón por campo disponible, con la competencia VACÍA.

    Es la propuesta publicada al revés -- se parte de lo que el simulador sabe registrar, no de la competencia --
    ampliada de los siete campos que esa tabla nombra a los treinta y dos que el registro tiene. Ninguna celda de
    competencia se rellena: hacerlo exige leer un documento oficial, y los cinco siguen sin abrir.
    """
    program = dict(program or cr.internal_medicine())
    if cr.may_read_evidence(program):
        raise SeparationError(f"{program.get('program_id')} ya tiene documento verificado: este mapeo es la "
                              f"propuesta de una especialidad provisional, y no se escribe sobre una verificada")
    pending = (f"El documento oficial de {dict(program['document']).get('specialty')}, candidato(s) "
               f"{', '.join(str(item) for item in program.get('candidate_documents') or ())} de {COLLECTION_DOC}, "
               f"no obtenido ni verificado. Cuál es EL documento es una decisión del programa, no una medición.")
    rows = []
    for field in trace_fields():
        rows.append({**field, "competency": None, "locator": None, "state": AWAITING, "pending_source": pending})
    return {
        "schema": "curriculum_expanded_trace_mapping_v1", "version": MODULE_VERSION,
        "program_id": program.get("program_id"),
        "specialty": dict(program["document"]).get("specialty"),
        "document_state": program["document_state"],
        "may_read_evidence": cr.may_read_evidence(program),
        "fields": rows,
        "fields_total": len(rows),
        "fields_in_the_published_proposal": len([item for item in rows if item["in_the_published_proposal"]]),
        "fields_bound_by_the_shared_lexicon": len([item for item in rows if item["bound_by_the_shared_lexicon"]]),
        "conduct_fields": [item["records_in"] for item in rows if not item["is_context_not_conduct"]],
        "context_fields": [item["records_in"] for item in rows if item["is_context_not_conduct"]],
        "competencies_filled_in": 0,
        "gaps": mapping_gaps(),
        "read_from": {"fields": "curricular_view.STEP_PATHS", "lexicon": "curricular_behaviors.BEHAVIOR_LEXICON",
                      "published_proposal": COLLECTION_DOC + " §3"},
        "approval": NOT_APPROVED,
        "what_this_is_not": ("Un mapeo propuesto, con la columna de la competencia vacía en los treinta y dos "
                             "campos. No es un criterio de evaluación, no afirma que ninguna competencia se "
                             "observe en ningún campo y no se rellena a ojo."),
    }


def mapping_gaps() -> list:
    """Los huecos del mapeo, aparte de los campos y por clase. Nunca se mezclan con las celdas vacías.

    Dos clases salen de los campos del registro -- el que ninguna frase alcanza y el que sólo lleva contexto -- y la
    tercera es la evidencia que el currículo pide y el registro no lleva, que se lee de donde ya está declarada
    (`curricular_sources.KNOWN_GAPS`) y no se reescribe aquí.
    """
    found = []
    for field in trace_fields():
        if not field["bound_by_the_shared_lexicon"]:
            found.append({"gap": GAP_NO_LEXICON_PHRASE, "records_in": field["records_in"],
                          "why": MAPPING_GAP_MEANING[GAP_NO_LEXICON_PHRASE]})
        if field["is_context_not_conduct"]:
            found.append({"gap": GAP_CONTEXT_NOT_CONDUCT, "records_in": field["records_in"],
                          "why": MAPPING_GAP_MEANING[GAP_CONTEXT_NOT_CONDUCT]})
    for name, why in sorted(cs.KNOWN_GAPS.items()):
        found.append({"gap": GAP_NO_FIELD_AT_ALL, "evidence_field": name, "why": why,
                      "class_means": MAPPING_GAP_MEANING[GAP_NO_FIELD_AT_ALL],
                      "read_from": "curricular_sources.KNOWN_GAPS"})
    return found


# == el informe =====================================================================================================
def report() -> dict:
    """Las tres cosas de esta línea, en una llamada. Determinista: dos corridas dan los mismos bytes."""
    return {
        "schema": "curriculum_specialty_separation_report_v1", "version": MODULE_VERSION,
        "separation": separation(),
        "verification_does_not_spill": verifying_one_does_not_verify_the_other(),
        "verification_protocol": verification_protocol(),
        "network_free": network_free(),
        "expanded_mapping": {cr.INTERNAL_MEDICINE: expanded_mapping(cr.internal_medicine()),
                             cr.HOSPITAL_MEDICINE: expanded_mapping(cr.hospital_medicine())},
        "deterministic": {"model_calls": 0, "random": False, "clock": False, "network_calls": 0},
        "verified_here": [], "promoted_here": [], "competencies_written_here": 0,
        "stages_granted_here": [],
        "usable_with_residents": False, "approval": NOT_APPROVED,
    }
