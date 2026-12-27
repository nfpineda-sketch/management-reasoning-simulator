"""Las fuentes curriculares recopiladas y los pasos de su verificación, en un módulo de producción (`TD-505`).

POR QUÉ EXISTE. La misma inversión de `case_opportunity_blueprint` y `synthetic_case_generator`, para la tercera
pieza que la cadena curricular le pedía a un módulo de análisis de prueba: la recopilación de documentos candidatos
de Medicina Interna y de Hospital Medicine, la trampa declarada de cada candidato y los seis pasos de la
verificación formal. La aplicación alcanzaba dos módulos `test_*` por este camino --hoy sin llegar al núcleo, pero
a un import de distancia de volver a llegar--, y `TD-446` existió exactamente por eso.

QUÉ NO HACE. No descarga nada, no toca la red, no verifica ningún documento y no registra ninguna declaración:
los seis pasos de la verificación son para una persona, y **ninguno puede darlo una máquina**. Los dos programas
siguen provisionales y fuera de la evidencia de cualquier encuentro real.
"""
from __future__ import annotations

import pathlib
import re

import curricular_program as cp

ROOT = pathlib.Path(__file__).resolve().parent

COLLECTION_DOC = "docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md"

SPECIALTY = "internal_hospital_medicine"
INTERNAL_MEDICINE_SPECIALTY = "internal_medicine"
HOSPITAL_MEDICINE_SPECIALTY = "hospital_medicine"

#: How a candidate document is attributed to one of the two specialties: by the ORGANIZATION and the TITLE the
#: published collection already records, never by reading the document, which nobody has done. Declared here,
#: beside the candidates, and reused by whoever needs the partition.
HOSPITAL_MEDICINE_MARKERS = ("hospital medicine", "society of hospital medicine")
INTERNAL_MEDICINE_MARKERS = ("internal medicine",)
UNATTRIBUTED = "unattributed"

def specialty_of_candidate(candidate) -> str:
    """Which of the two specialties this candidate belongs to, from its organization and its title alone."""
    said = f"{dict(candidate).get('organization') or ''} {dict(candidate).get('document') or ''}".lower()
    if any(marker in said for marker in HOSPITAL_MEDICINE_MARKERS):
        return HOSPITAL_MEDICINE_SPECIALTY
    if any(marker in said for marker in INTERNAL_MEDICINE_MARKERS):
        return INTERNAL_MEDICINE_SPECIALTY
    return UNATTRIBUTED


def _collection_text() -> str:
    path = ROOT / COLLECTION_DOC
    if not path.is_file():
        raise InternalMedicineError(f"{COLLECTION_DOC} is the one place the candidate documents live, and it is "
                                    f"not there")
    return path.read_text(encoding="utf-8")


def _cells(line: str) -> list | None:
    """The cells of a numbered row of the collection's candidate table, or None for any other line."""
    found = re.match(r"^\|\s*(\d+)\s*\|(.+)\|\s*$", line)
    if not found:
        return None
    return [found.group(1)] + [cell.strip() for cell in found.group(2).split("|")]


def _plain(cell: str) -> str:
    """One cell as a declaration would carry it: without the document's own emphasis or code ticks."""
    return re.sub(r"\s+", " ", str(cell).replace("**", "").replace("`", "").replace("*", "")).strip()

def candidates() -> list:
    """The five candidate documents, read from the published collection. None of them is a source.

    What is carried is what the collection carries: the organization, the document's title, the version **as the
    public source states it** and the link. Every one of them is ``NOT_VERIFIED`` and may not read a real
    encounter's evidence, and that is not a property of this list -- it is what the document state means.
    """
    found = []
    for line in _collection_text().splitlines():
        cells = _cells(line)
        if cells is None or len(cells) < 5:
            continue
        found.append({
            "n": int(cells[0]),
            "organization": _plain(cells[1]),
            "document": _plain(cells[2]),
            "version_as_the_public_source_states_it": _plain(cells[3]),
            # and the one a declaration would need, which is NOT the same thing: the Royal College's policy puts
            # the version code and the date ON THE COVER PAGE, and ACGME's international edition carries a
            # different date. Nobody has read a cover page, so this is None -- declared, not absent by omission.
            "version_from_the_cover_page": None,
            "url": _plain(cells[4]),
            # 2026-12-22: the specialty of the candidate's OWN programme, attributed from its organization and
            # title (FD-CURR4-02). Until the split every candidate carried the combined key, so the state of one
            # verification would have applied to both specialties at once.
            "specialty": specialty_of_candidate({"organization": _plain(cells[1]), "document": _plain(cells[2])}),
            "specialty_key_before_the_split": SPECIALTY,
            "document_state": cp.NOT_VERIFIED,
            "may_read_evidence": cp.may_read_evidence(cp.NOT_VERIFIED),
            "nobody_opened_it": True,
            "what_this_is_not": ("A source. It was collected from the organizations' public pages; nobody has "
                                 "opened it for this project, so it locates no competency and carries no page "
                                 "convention."),
        })
    if not found:
        raise InternalMedicineError(f"{COLLECTION_DOC} no longer presents its candidate documents as a numbered "
                                    f"table: the candidates cannot be read, and they are not guessed")
    return found


BY_A_MACHINE = "A_MACHINE_CAN_DO_IT_FROM_WHAT_THIS_REPOSITORY_ALREADY_HOLDS"
BY_A_PERSON_WITH_THE_DOCUMENT = "ONLY_A_PERSON_HOLDING_THE_DOCUMENT_CAN_DO_IT"
BY_A_FACULTY_DECISION = "ONLY_A_FACULTY_OR_PROGRAMME_DECISION_CAN_DO_IT"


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
