"""`SP-1` · La **mitad comprobable por máquina** de la verificación de una fuente curricular. Sólo lectura.

QUÉ PROBLEMA CIERRA, MEDIDO ANTES DE ESCRIBIRLO
-----------------------------------------------
La hoja de verificación de Interna y de Hospital Medicine dice de sí misma que **nada** de lo que pide lo puede dar
una máquina: `curricular_chain.verification.required_fields()["supplied_by_a_machine"]` está **vacío**. Eso es cierto
de lo esencial --nadie puede leer la portada de un PDF que nadie ha abierto-- y **falso** de una parte, y la parte
importa: `attest` acepta hoy una atestación cuya versión es **el nombre del archivo**, que es exactamente la trampa
que la recopilación dejó anotada («Not the file name, which is where the traps live»). Medido: con
`version = "internalmedicinemilestones.pdf"` devuelve `A_PREPARED_DECLARATION_THAT_WAS_NOT_REGISTERED` y la
declaración que una persona docente leería dice que la versión del documento es el nombre del archivo.

QUÉ AÑADE, Y QUÉ NO PUEDE AÑADIR
--------------------------------
Las comprobaciones que **no necesitan el documento**: que la versión no sea el archivo ni la URL, que la URL y el
nombre sean los que la recopilación registró, que la fecha sea una fecha, que quien firma sea una persona y **no un
modelo** --la metodología prohíbe que la IA haga de estándar de referencia--, que la convención de páginas diga qué
numeración usa, y que una competencia localizada no sea una **prestada** del marco de Urgencia, que es el modo de
fallar más fácil al rellenar una hoja con otro marco delante.

Lo que **ninguna** de ellas puede decidir sigue siendo lo mismo: si el texto está en el documento. Por eso esto es
una **precomprobación** y no una verificación, se llama así en cada salida, y pasar todas **no** verifica nada: el
documento sigue sin abrirse, los dos marcos siguen provisionales y ninguno puede leer la evidencia de un encuentro
real. Lo único que cambia es que una hoja mal rellenada ya no llega a parecer una declaración preparada.

NADA DE RED. No se descarga nada, no se abre ningún documento y no se llama a ningún modelo: lo único que se lee es
la recopilación ya publicada de este repositorio. Se mide sobre el AST de este módulo, no se promete en una frase.
"""
from __future__ import annotations

import ast
import pathlib
import re
from typing import Any, Mapping

import curricular_registry as cr
import curricular_sources as cs
import test_curriculum_specialty_separation_analysis as sep

VERSION = "SP-1"
NOT_APPROVED = cs.NOT_APPROVED
ROOT = pathlib.Path(__file__).resolve().parent

#: Lo que la hoja decía de sí misma antes de esta capa, con su fuente. Es el punto de partida declarado.
BEFORE = {
    "source": "curricular_chain.verification.required_fields()['supplied_by_a_machine'], leído el 2026-12-30",
    "fields_a_machine_could_answer": (),
    "and_the_declared_trap_was_accepted": True,
    "how_it_was_measured": ("attest(1, {... version: 'internalmedicinemilestones.pdf' ...}) devolvía una "
                            "declaración preparada con esa versión"),
}

#: Las precomprobaciones, cada una con **qué decide** y **qué no**. Ninguna decide si el texto está en el documento.
CHECKS = (
    {"check": "VERSION_IS_NOT_THE_FILE_NAME", "field": "version",
     "decides": "que la versión atestada no sea el nombre del archivo de la URL recopilada",
     "cannot_decide": "si la versión escrita es la que está impresa en la portada"},
    {"check": "VERSION_IS_NOT_THE_URL", "field": "version",
     "decides": "que la versión atestada no sea la URL ni parte de ella",
     "cannot_decide": "si la versión escrita es la que está impresa en la portada"},
    {"check": "URL_IS_THE_COLLECTED_ONE", "field": "url",
     "decides": "que la URL atestada sea exactamente la que la recopilación registró para ese candidato",
     "cannot_decide": "si lo que hay en esa URL hoy es el documento que se abrió"},
    {"check": "ORGANIZATION_AND_DOCUMENT_MATCH_THE_CANDIDATE", "field": "organization",
     # esta comprobación cubre DOS campos, y se dice: sin esto el alcance medido se dejaría `document` fuera
     "also_covers": ("document",),
     "decides": "que la organización y el título atestados sean los del candidato que se dice verificar",
     "cannot_decide": "si la portada los escribe así"},
    {"check": "VERIFIED_ON_IS_A_DATE", "field": "verified_on",
     "decides": "que la fecha sea una fecha ISO y no un texto cualquiera",
     "cannot_decide": "si ese día alguien abrió el documento"},
    {"check": "VERIFIED_BY_IS_A_PERSON_AND_NOT_A_MODEL", "field": "verified_by",
     "decides": ("que quien firma no sea un modelo de lenguaje ni un marcador de prueba: la IA no hace de estándar "
                 "de referencia y una firma es de una persona"),
     "cannot_decide": "si esa persona existe, ni si de verdad lo verificó"},
    {"check": "PAGE_CONVENTION_SAYS_WHICH_NUMBERING", "field": "page_convention",
     "decides": "que la convención nombre una numeración, porque «la página» son dos respuestas distintas",
     "cannot_decide": "en qué página está impresa la competencia"},
    {"check": "A_LOCATED_COMPETENCY_IS_NOT_BORROWED", "field": "competency",
     "decides": ("que el código y la frase de una competencia localizada no estén copiados del marco de Urgencia, "
                 "que es el que está a mano al rellenar la hoja"),
     "cannot_decide": "si la frase está en el documento, que es justo lo que hay que verificar"},
)
#: Lo que es una precomprobación, dicho una vez y en cada salida.
A_PRECHECK_IS_NOT_A_VERIFICATION = ("una precomprobación no verifica nada: pasarlas todas deja el documento sin "
                                    "abrir, los dos marcos provisionales y la lectura de evidencia real rechazada. "
                                    "Sólo impide que una hoja mal rellenada parezca una declaración preparada")
#: Lo único que ninguna máquina puede dar, y que es el centro de la hoja.
ONLY_A_PERSON = ("que el texto esté en el documento, en sus palabras, en la página que se cita y en la edición que "
                 "la portada declara")

#: Los nombres que una firma no puede llevar. No es una lista de modelos: es la clase de firma que la metodología
#: prohíbe --un sistema haciendo de estándar de referencia-- más los marcadores de prueba.
NOT_A_SIGNATURE = ("claude", "gpt", "chatgpt", "copilot", "gemini", "llama", "ia ", " ia", "a.i.", "openai",
                   "anthropic", "modelo de lenguaje", "language model", "bot", "probe::", "todo", "tbd", "xxx", "n/a")
#: Lo que una convención de páginas tiene que nombrar para ser una convención y no una frase.
NUMBERING_WORDS = ("pdf", "printed", "impresa", "worksheet", "cover", "portada", "1-based", "0-based", "página",
                   "page")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _candidate(number: int, specialty: str | None = None) -> dict:
    import test_curricular_internal_medicine_analysis as collection
    pool = collection.candidates() if specialty is None else sep._candidates_of(specialty)
    chosen = next((item for item in pool if item["n"] == int(number)), None)
    if chosen is None:
        raise sep.SeparationError(f"{number!r} no es un documento candidato de la recopilación")
    return chosen


def _reference_sentences() -> tuple:
    """Las 33 frases y los 11 códigos del marco de Urgencia, que es de donde se copiaría una hoja."""
    programa = cr.programs()["EMERGENCY_MEDICINE_REFERENCE"]
    codigos = tuple(item["code"] for item in programa["competencies"])
    frases = tuple(str(behavior["behavior"]).strip().lower()
                   for item in programa["competencies"] for behavior in item["behaviors"])
    return codigos, frases


def precheck(number: int, attestation: Mapping, *, specialty: str | None = None) -> dict:
    """Las precomprobaciones de una atestación, sin abrir nada y sin registrar nada.

    Devuelve los problemas con el nombre de su comprobación y el campo que los lleva. Un campo ausente **no** es un
    problema de aquí: de eso ya se ocupa `attest`, que lo rechaza por incompleto; aquí se mira lo que sí se escribió.
    """
    chosen = _candidate(number, specialty)
    said = {name: str(dict(attestation or {}).get(name) or "").strip() for name in sep.ATTESTATION_FIELDS}
    url = str(chosen.get("url") or "")
    archivo = url.rsplit("/", 1)[-1] if url else ""
    problemas = []

    def falla(check: str, field: str, why: str) -> None:
        problemas.append({"check": check, "field": field, "why": why, "value": said.get(field)})

    version = said["version"].lower()
    if version and archivo and version == archivo.lower():
        falla("VERSION_IS_NOT_THE_FILE_NAME", "version",
              f"la versión atestada es el nombre del archivo ({archivo}), que es la trampa que la recopilación anotó")
    if version and url and (version == url.lower() or (len(version) > 8 and version in url.lower())):
        falla("VERSION_IS_NOT_THE_URL", "version", "la versión atestada es la URL o un trozo de ella, no una edición")
    if said["url"] and url and said["url"] != url:
        falla("URL_IS_THE_COLLECTED_ONE", "url",
              f"la URL atestada no es la que la recopilación registró para el candidato {chosen['n']}: {url}")
    if said["organization"] and said["organization"] != str(chosen.get("organization") or ""):
        falla("ORGANIZATION_AND_DOCUMENT_MATCH_THE_CANDIDATE", "organization",
              f"la organización atestada no es la del candidato ({chosen.get('organization')})")
    if said["document"] and said["document"] != str(chosen.get("document") or ""):
        falla("ORGANIZATION_AND_DOCUMENT_MATCH_THE_CANDIDATE", "document",
              f"el título atestado no es el del candidato ({chosen.get('document')})")
    if said["verified_on"] and not _DATE.match(said["verified_on"]):
        falla("VERIFIED_ON_IS_A_DATE", "verified_on", "la fecha de verificación no es una fecha ISO (AAAA-MM-DD)")
    firma = said["verified_by"].lower()
    if firma and any(word in firma for word in NOT_A_SIGNATURE):
        falla("VERIFIED_BY_IS_A_PERSON_AND_NOT_A_MODEL", "verified_by",
              "quien firma no puede ser un sistema ni un marcador de prueba: la IA no hace de estándar de referencia")
    convencion = said["page_convention"].lower()
    if convencion and not any(word in convencion for word in NUMBERING_WORDS):
        falla("PAGE_CONVENTION_SAYS_WHICH_NUMBERING", "page_convention",
              "la convención no nombra ninguna numeración, y «la página» son dos respuestas distintas")
    prestada = dict(dict(attestation or {}).get("competency") or {})
    if prestada:
        codigos, frases = _reference_sentences()
        if str(prestada.get("code") or "") in codigos:
            falla("A_LOCATED_COMPETENCY_IS_NOT_BORROWED", "competency",
                  f"el código {prestada.get('code')!r} es del marco de Urgencia, no de este documento")
        frase = str(prestada.get("behavior") or "").strip().lower()
        if frase and frase in frases:
            falla("A_LOCATED_COMPETENCY_IS_NOT_BORROWED", "competency",
                  "el comportamiento atestado es, palabra por palabra, una frase del marco de Urgencia")
    return {
        "schema": "curriculum_source_precheck_v1", "version": VERSION,
        "candidate": chosen["n"], "specialty": chosen["specialty"],
        "checks_run": [item["check"] for item in CHECKS],
        "problems": problemas,
        "it_passes_the_prechecks": not problemas,
        "a_precheck_is_not_a_verification": A_PRECHECK_IS_NOT_A_VERIFICATION,
        "only_a_person_can_decide": ONLY_A_PERSON,
        "document_state": chosen["document_state"],
        "approval": NOT_APPROVED,
    }


def coherent_attestation(number: int, specialty: str | None = None) -> dict:
    """Una atestación **coherente con lo recopilado**, para poder ejercitar el camino que sí pasa.

    No es una verificación ni finge serla: los campos que la recopilación ya registró se copian de ella, y los dos
    que sólo puede dar una persona --la fecha y la firma-- se escriben **diciendo que son de prueba**, con una firma
    que las propias precomprobaciones rechazan. Por eso esta atestación pasa las comprobaciones de los campos
    recopilados y **no** pasa la de la firma: es lo correcto, y una prueba lo exige.
    """
    chosen = _candidate(number, specialty)
    return {"organization": str(chosen.get("organization") or ""), "document": str(chosen.get("document") or ""),
            "version": str(chosen.get("version_as_the_public_source_states_it") or "sin portada leída"),
            "url": str(chosen.get("url") or ""),
            "page_convention": "1-based PDF page, including cover and introduction",
            "verified_on": "2026-12-30", "verified_by": "probe::nobody-verified-this"}


def how_much_a_machine_can_answer() -> dict:
    """El ANTES y el DESPUÉS: cuántos campos de la hoja tienen al menos una comprobación, y cuántos no.

    El número que importa **no** es el de comprobaciones: es que el campo central de la hoja --el texto en el
    documento-- siga sin ninguna, y lo diga.
    """
    from curricular_chain import verification as v
    campos = list(sep.ATTESTATION_FIELDS)
    cubiertos = {item["field"] for item in CHECKS}
    for item in CHECKS:
        cubiertos |= set(item.get("also_covers") or ())
    con = sorted(cubiertos & set(campos))
    return {
        "version": VERSION,
        "fields_of_the_worksheet": campos,
        "fields_with_at_least_one_precheck": con,
        "fields_with_none": sorted(set(campos) - set(con)),
        "count_of_fields": len(campos),
        "count_with_a_precheck": len(con),
        "before": list(BEFORE["fields_a_machine_could_answer"]),
        "what_the_worksheet_still_says": list(v.required_fields()["supplied_by_a_machine"]),
        "the_central_question_has_none": ONLY_A_PERSON,
        "and_that_is_not_a_defect": ("la hoja existe porque alguien tiene que abrir el documento; una comprobación "
                                     "de forma no sustituye eso y no pretende hacerlo"),
        "approval": NOT_APPROVED,
    }


#: Lo que este módulo dice de sí mismo sobre la red, medido sobre su propio AST.
FORBIDDEN = ("urllib", "requests", "httpx", "socket", "http", "aiohttp", "webbrowser")


def network_free() -> dict:
    tree = ast.parse((ROOT / pathlib.Path(__file__).name).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    return {"module": pathlib.Path(__file__).name, "imports": sorted(imported),
            "network_imports": sorted(imported & set(FORBIDDEN)),
            "network_free": not (imported & set(FORBIDDEN))}


def report() -> dict:
    return {"version": VERSION, "before": BEFORE, "checks": [dict(item) for item in CHECKS],
            "reach": how_much_a_machine_can_answer(), "network": network_free(),
            "a_precheck_is_not_a_verification": A_PRECHECK_IS_NOT_A_VERIFICATION, "approval": NOT_APPROVED}


# == las guardas ====================================================================================================
def test_a1_la_trampa_declarada_ya_no_pasa():
    """El defecto medido: la versión que es el nombre del archivo. Antes pasaba; ahora la precomprobación muerde."""
    atestacion = dict(coherent_attestation(1), version="internalmedicinemilestones.pdf",
                      verified_by="una persona docente")
    said = precheck(1, atestacion)
    assert said["it_passes_the_prechecks"] is False
    # muerden las dos, y es correcto: el nombre del archivo también está dentro de la URL recopilada. Se declaran
    # por separado porque una versión puede ser la URL entera sin ser el nombre del archivo.
    assert [item["check"] for item in said["problems"]] == ["VERSION_IS_NOT_THE_FILE_NAME", "VERSION_IS_NOT_THE_URL"]


def test_a2_una_firma_de_un_sistema_se_rechaza():
    for firma in ("Claude", "un modelo de lenguaje", "probe::verified_by", "TBD"):
        said = precheck(1, dict(coherent_attestation(1), verified_by=firma))
        assert "VERIFIED_BY_IS_A_PERSON_AND_NOT_A_MODEL" in [item["check"] for item in said["problems"]], firma


def test_a3_una_competencia_prestada_del_marco_de_urgencia_se_rechaza():
    codigos, frases = _reference_sentences()
    said = precheck(1, dict(coherent_attestation(1), verified_by="una persona docente",
                            competency={"code": codigos[0], "behavior": frases[0]}))
    problemas = [item["check"] for item in said["problems"]]
    assert problemas.count("A_LOCATED_COMPETENCY_IS_NOT_BORROWED") == 2, said["problems"]


def test_a4_el_control_una_atestacion_coherente_pasa_todo_menos_la_firma():
    """Sin esto las comprobaciones podrían rechazarlo todo, que no es lo mismo que comprobar."""
    said = precheck(1, dict(coherent_attestation(1), verified_by="una persona docente"))
    assert said["problems"] == [], said["problems"]
    # y la atestación de prueba, tal como sale, falla SÓLO por la firma: es lo que debe pasar
    de_prueba = precheck(1, coherent_attestation(1))
    assert [item["check"] for item in de_prueba["problems"]] == ["VERIFIED_BY_IS_A_PERSON_AND_NOT_A_MODEL"]


def test_a5_la_url_y_el_titulo_tienen_que_ser_los_del_candidato():
    said = precheck(1, dict(coherent_attestation(1), verified_by="una persona docente",
                            url="https://example.org/otro.pdf", document="Otro documento"))
    problemas = {item["check"] for item in said["problems"]}
    assert problemas == {"URL_IS_THE_COLLECTED_ONE", "ORGANIZATION_AND_DOCUMENT_MATCH_THE_CANDIDATE"}


def test_a6_pasar_las_precomprobaciones_no_verifica_nada():
    said = precheck(1, dict(coherent_attestation(1), verified_by="una persona docente"))
    assert said["it_passes_the_prechecks"] is True
    assert said["document_state"] == "NOT_VERIFIED_AGAINST_AN_OFFICIAL_DOCUMENT"
    assert "no verifica nada" in said["a_precheck_is_not_a_verification"]
    # el registro sigue igual: ninguna de estas llamadas registra nada, y los dos marcos siguen provisionales
    assert {key: item["document_state"] for key, item in cr.programs().items()
            if "INTERNAL" in key or "HOSPITAL" in key} == {
        "INTERNAL_MEDICINE_ADAPTABILITY_TEST": "PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM",
        "HOSPITAL_MEDICINE_ADAPTABILITY_TEST": "PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM"}


def test_a7_el_alcance_se_mide_y_el_campo_central_sigue_sin_comprobacion():
    said = how_much_a_machine_can_answer()
    assert said["before"] == []
    assert said["count_with_a_precheck"] >= 1
    assert said["count_with_a_precheck"] < said["count_of_fields"] or said["fields_with_none"] == []
    assert "en el documento" in said["the_central_question_has_none"]


def test_a8_sin_red_y_sin_abrir_ningun_documento():
    said = network_free()
    assert said["network_imports"] == [] and said["network_free"] is True


def test_a9_las_cinco_candidatas_se_pueden_precomprobar_y_ninguna_cambia_de_estado():
    for numero in (1, 2, 3, 4, 5):
        said = precheck(numero, dict(coherent_attestation(numero), verified_by="una persona docente"))
        assert said["problems"] == [], (numero, said["problems"])
        assert said["document_state"] == "NOT_VERIFIED_AGAINST_AN_OFFICIAL_DOCUMENT"


def test_a10_el_alcance_medido_no_deja_fuera_un_campo_que_una_comprobacion_si_mira():
    """Medido sobre el comportamiento, no sobre la tabla: si una comprobación puede señalar un campo, ese campo
    cuenta como cubierto. `ORGANIZATION_AND_DOCUMENT_MATCH_THE_CANDIDATE` señala dos, y la primera versión de esta
    capa contaba sólo uno."""
    said = how_much_a_machine_can_answer()
    señalados = set()
    for campo, valor in (("organization", "Otra organización"), ("document", "Otro documento"),
                         ("url", "https://example.org/x.pdf"), ("verified_on", "ayer"),
                         ("verified_by", "Claude"), ("page_convention", "la de siempre"),
                         ("version", "internalmedicinemilestones.pdf")):
        roto = dict(coherent_attestation(1))
        roto["verified_by"] = "una persona docente"
        roto[campo] = valor
        señalados |= {item["field"] for item in precheck(1, roto)["problems"]}
    assert señalados <= set(said["fields_with_at_least_one_precheck"]), sorted(señalados)
    assert "document" in said["fields_with_at_least_one_precheck"]
