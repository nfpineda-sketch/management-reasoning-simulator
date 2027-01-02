"""`TD-2251` · Las guardas de los dos registros SUCESORES de la vía común del tono.

El tercer sucesor de esta línea, el del opioide, tiene su propio archivo —`test_phase14_opioid_successor_record.py`—
porque **no** puede llevar el portón del linaje: la condición que su antecesor declara es justamente la de la
compuerta negándose, de modo que su comprobación corre **sin** la vista previa de certificación.

QUÉ PRUEBAN, y en los dos sentidos:

* los dos sucesores están **sellados, indexados y bien formados**, y cada uno nombra a su antecesor por su digesto de
  archivo;
* los dos **antecesores siguen donde estaban, byte a byte**, con los bytes que el índice fija y con su contenido
  intacto: un sucesor no toca lo que sucede;
* el contenido de cada sucesor es **exactamente** el que el código de hoy produce, y bajo el mismo código generador
  también el registro sellado entero;
* las diferencias que el sucesor declara son las que se miden de verdad, acotadas a **un** escenario y **una**
  familia, con las demás reproduciendo sin una sola diferencia;
* **la revisión humana no viaja.** El conjunto sucesor declara que su alcance de certificación no incluye la
  ratificación multiescenario del 2026-11-18, su `set_id` es el del sucesor, el cargador de la pantalla docente lo
  **rechaza**, y sus bitácoras no se leen como las del conjunto revisado. Cada una de esas cuatro cosas se comprueba
  con su control positivo, para que ninguna pase por vacía;
* no se fabrica ninguna aprobación: en los dos registros no hay ningún juicio, veredicto ni firma humana.
"""
import json
from pathlib import Path

import pytest

from test_lineage_gate import lineage_gate  # noqa: F401  (el portón del linaje, evaluado en la corrida)

import faculty_tone_review as ftm
import historical_records as hr
import test_tone_pathway_analysis as ta
import test_tone_review_analysis as build
import test_tone_successor_analysis as sr

ROOT = Path(__file__).resolve().parent
#: Un juicio humano tiene FORMA, no sólo palabras: las cuatro etiquetas de veredicto de la revisión de trayectorias,
#: y las claves con las que un juicio, una firma o una ratificación se escribirían. Se buscan por estructura --claves y
#: valores escalares exactos-- y no por subcadena, porque los dos antecesores contienen prosa con esas palabras que no
#: es un juicio ninguno: un falsificador que dice «a faculty reviewer finds that 10 mcg/min…», una limitación que dice
#: «acceptable for development» y un motivo de exclusión que dice «would ask the reviewer about…». Esa prosa reproduce
#: palabra por palabra y buscar subcadenas la confundiría con una aprobación.
VERDICT_TOKENS = ("ACCEPT", "ACCEPT_WITH_LIMITATION", "RECALIBRATE", "REJECT")
JUDGMENT_KEYS = ("verdict", "verdicts", "overall", "human_evidence", "reviewer_ref", "signature", "signed_by",
                 "judgment", "judgement", "approval", "approved_by", "ratification", "ratified_by", "first_pass")


def _content(record: dict) -> dict:
    return {key: value for key, value in record.items() if key not in ("provenance", "record_digest", "succession")}


# -- A · los dos registros son registros ---------------------------------------------------------------------
@pytest.mark.parametrize("name", ["probes", "set"])
def test_a1_cada_sucesor_esta_sellado_indexado_y_nombra_a_su_antecesor_por_digesto(name):
    path, predecessor_path, record_id = {
        "probes": (sr.PROBES_SUCCESSOR_PATH, ta.PROBES_PATH, sr.PROBES_SUCCESSOR_ID),
        "set": (sr.SET_SUCCESSOR_PATH, ftm.SET_PATH, sr.SET_SUCCESSOR_ID)}[name]
    record = json.loads(path.read_text(encoding="utf-8"))
    assert hr.record_problems(record) == []
    block = record["provenance"]
    assert block["contract"] == hr.CONTRACT and block["record_id"] == record_id and block["generated_on"] == sr.GENERATED_ON
    assert block["supersedes"] == {"record": predecessor_path.name, "file_sha256": hr.file_sha256(predecessor_path)}
    entry = hr.load_index(ROOT)["records"][path.name]
    assert entry["class"] == hr.VERSIONED and entry["record_id"] == record_id
    assert entry["record_digest"] == record["record_digest"] and entry["file_sha256"] == hr.file_sha256(path)
    assert hr.index_problems(ROOT) == []


def test_a2_el_indice_solo_crecio_y_los_dos_antecesores_siguen_fijados_con_sus_bytes():
    records = hr.load_index(ROOT)["records"]
    for predecessor, digest in ((ta.PROBES_PATH, "0503574262a9786be20325f24a5f76f6190fe1a42fc08edba36920ed51d17004"),
                                (ftm.SET_PATH, "22ed59069e441aca96939ccf359ceec00a8bd55ddc0b182ff7bbcfcdd6e91487")):
        stored = json.loads(predecessor.read_text(encoding="utf-8"))
        entry = records[predecessor.name]
        assert entry["file_sha256"] == hr.file_sha256(predecessor), f"{predecessor.name} ya no tiene los bytes fijados"
        assert entry["record_digest"] == stored["record_digest"] == digest, predecessor.name
        assert hr.record_problems(stored) == [] and stored["provenance"]["supersedes"] is None
    on_disk = {path.name for path in (ROOT / hr.RECORD_DIR).glob("*.json")} - {"HISTORICAL_RECORD_INDEX.json"}
    assert on_disk <= set(records) and sr.PROBES_SUCCESSOR_PATH.name in records and sr.SET_SUCCESSOR_PATH.name in records


# -- B · el contenido es el que el código de hoy produce -----------------------------------------------------
def test_b1_el_sucesor_de_las_sondas_reproduce_exactamente():
    stored = sr.stored_probes_successor()
    assert sr.reproduce_probes_successor() == _content(stored)
    if hr.same_generating_code(stored, sr.probes_generating_code()):
        assert sr.build_probes_successor() == stored, "con el mismo código generador reproduce el registro ENTERO"


def test_b2_el_sucesor_del_conjunto_reproduce_exactamente():
    stored = sr.stored_set_successor()
    assert sr.reproduce_set_successor() == _content(stored)
    if hr.same_generating_code(stored, sr.set_generating_code()):
        assert sr.build_set_successor() == stored, "con el mismo código generador reproduce el registro ENTERO"


def test_b3_el_sucesor_mide_los_mismos_casos_que_el_antecesor_declara_y_no_otro_paciente():
    """Un sucesor es una representación nueva de la MISMA medición: si además cambiara de paciente, las diferencias
    dejarían de ser atribuibles al anclaje. Medido, el caso que hoy devolvería `adapter.cases[0]` difiere en ACS."""
    declared = sr.declared_cases()
    stored = sr.stored_probes_successor()["family_probes"]
    assert {family: probe["case_id"] for family, probe in stored.items()} == declared
    assert declared["acs"] == "acs_70f_left_main"
    moved = sr.cases_that_moved()
    assert set(moved) == {"acs"} and moved["acs"]["first_case_of_the_adapter_today"] == "acs_54m_inferior"


# -- C · las diferencias declaradas son las medidas -----------------------------------------------------------
def test_c1_las_diferencias_del_sucesor_de_las_sondas_estan_acotadas_a_una_familia():
    measured = sr.stored_probes_successor()["succession"]["measured_differences"]
    assert measured["fields_that_differ"] == 78 and measured["measurements_that_differ"] == 78
    assert measured["by_section"] == {"across_families": 1, "edge_case_matrix": 4, "family_probes": 73}
    families = {row["path"].split("/")[2] for row in measured["every_field_that_differs"]
                if row["path"].startswith("/family_probes/")}
    assert families == {"acs"}, families
    for section in ("core_probes", "region", "witnesses", "limitations", "order"):
        assert section in measured["sections_that_reproduce_without_a_single_difference"], section
    debt = {row["path"]: (row["predecessor"], row["successor"]) for row in measured["every_field_that_differs"]}
    assert debt["/family_probes/acs/without_the_mapping/at_the_end/D"] == (25.189734139, 0.0)
    assert debt["/family_probes/acs/without_the_mapping/at_the_order/T"] == (1.002887782, 1.0)


def test_c2_las_diferencias_del_conjunto_estan_acotadas_al_escenario_de_acs():
    measured = sr.stored_set_successor()["succession"]["measured_differences"]
    assert measured["fields_that_differ"] == 233 and measured["measurements_that_differ"] == 217
    assert measured["of_those_source_identity_and_not_a_measurement"] == 16
    assert measured["by_section"] == {"audit": 16, "items": 73, "sensitivity": 144}
    scenarios = {row["path"].split("/")[1] for row in measured["every_field_that_differs"]
                 if row["path"].startswith("/items[")}
    assert scenarios == {"items[2]"}, "sólo el tercer escenario del orden, que es ACS"
    assert list(ftm.SCENARIOS)[2] == "ACS"
    assert all(row["path"].startswith("/audit/sources/") for row in measured["every_field_that_differs"]
               if row["path"].rsplit("/", 1)[-1] in sr.SOURCE_IDENTITY_SUFFIXES)


def test_c3_la_magnitud_de_lo_que_cambio_no_es_un_milimetro_de_mercurio():
    """`TD-888` lo midió como «al minuto 3, 1 mmHg». Medido entero: difieren **26** de los 31 minutos mostrados del
    escenario de ACS, y al final la presión mostrada pasa de 122/77 (PAM 92) a 118/75 (PAM 89). Importa porque 1 mmHg
    suena inmaterial y una PAM 3 mmHg más baja en toda la meseta posterior a la orden es exactamente lo que la
    revisión docente miraba."""
    stored = sr.stored_set_successor()
    predecessor = json.loads(ftm.SET_PATH.read_text(encoding="utf-8"))
    before = {point["minute"]: point for point in
              [item for item in predecessor["items"] if item["scenario_id"] == "ACS"][0]["common"]}
    after = {point["minute"]: point for point in
             [item for item in stored["items"] if item["scenario_id"] == "ACS"][0]["common"]}
    moved = sorted(minute for minute in before if before[minute] != after[minute])
    assert len(moved) == 26 and moved[0] == 3 and moved[-1] == 30, moved
    assert (before[30]["sbp"], before[30]["dbp"], before[30]["map"]) == (122, 77, 92)
    assert (after[30]["sbp"], after[30]["dbp"], after[30]["map"]) == (118, 75, 89)
    assert any("26 de los 31 minutos" in str(value) for value in stored["succession"]["certification_scope"].values())


# -- D · la revisión humana NO viaja --------------------------------------------------------------------------
def test_d1_el_conjunto_sucesor_declara_que_la_ratificacion_no_se_transfiere():
    scope = sr.stored_set_successor()["succession"]["certification_scope"]
    assert scope["the_human_review_does_not_travel"] is True and scope["ratification_transferred"] is False
    assert scope["no_human_review_of_this_representation"] is True and scope["no_human_review_is_fabricated_here"] is True
    refers = scope["the_human_review_refers_to"]
    predecessor = json.loads(ftm.SET_PATH.read_text(encoding="utf-8"))
    assert refers["record"] == str(ftm.SET_PATH.relative_to(ROOT)) and refers["record_digest"] == predecessor["record_digest"]
    assert refers["set_id"] == predecessor["set_id"] == ftm.SET_ID and refers["reviewed_on"] == "2026-11-18"
    assert refers["decision_reference"] == "FD-TONE-RATIFY-01 a FD-TONE-RATIFY-09"
    assert len(scope["what_a_faculty_decision_would_still_have_to_resolve"]) >= 2


def test_d2_el_cargador_de_la_pantalla_docente_rechaza_el_sucesor_y_acepta_el_antecesor():
    """El control positivo de la frase anterior: que el sucesor NO se pueda abrir como el conjunto revisado no es una
    promesa del documento, es lo que hace el cargador. Y el control del control: con el antecesor sí carga."""
    successor = sr.stored_set_successor()
    assert successor["set_id"] == sr.SET_SUCCESSOR_ID != ftm.SET_ID
    refused = ftm.load_set(sr.SET_SUCCESSOR_PATH, expected_digest=successor["record_digest"])
    assert refused.get("problems"), "el cargador tiene que rechazarlo: su set_id no es el del conjunto revisado"
    accepted = ftm.load_set()
    assert not accepted.get("problems") and accepted["digest"] == ftm.PINNED_SET_DIGEST


def test_d3_una_bitacora_del_conjunto_revisado_no_se_lee_como_una_del_sucesor():
    """Las bitácoras de la revisión se nombran por `set_id` y por el digesto del conjunto, así que una del antecesor
    no puede confundirse con una de esta representación. Se comprueba sobre los dos identificadores, no sobre el texto."""
    successor = sr.stored_set_successor()
    predecessor = json.loads(ftm.SET_PATH.read_text(encoding="utf-8"))
    assert successor["record_digest"] != predecessor["record_digest"]
    assert successor["set_id"] != predecessor["set_id"]
    assert successor["succession"]["certification_scope"]["the_review_logs_of_the_predecessor_are_not_readable_as_this_records"] is True
    assert successor["succession"]["certification_scope"]["the_set_id_is_the_successors_so_the_review_page_cannot_open_it"] is True


@pytest.mark.parametrize("name", ["probes", "set"])
def test_d4_ningun_sucesor_contiene_un_juicio_una_firma_ni_una_aprobacion_humana(name):
    """Ni fabricada ni copiada. Se mide por ESTRUCTURA (claves y valores escalares exactos), no por subcadena: los dos
    antecesores contienen prosa con la palabra «reviewer» o «acceptable» que no es un juicio, y esa prosa reproduce
    palabra por palabra. Lo único que un sucesor puede decir de la revisión humana es DÓNDE está y que no es suya, y
    eso vive en un solo sitio nombrado: `certification_scope.the_human_review_refers_to`.

    Control positivo al lado, sobre el mismo recorrido, para que la comprobación no pase por vacía.
    """
    path = {"probes": sr.PROBES_SUCCESSOR_PATH, "set": sr.SET_SUCCESSOR_PATH}[name]
    record = json.loads(path.read_text(encoding="utf-8"))
    scope = record["succession"]["certification_scope"]
    assert scope["no_human_review_of_this_representation"] is True and scope["no_clinical_validation"] is True
    assert _judgment_shapes(_content(record)) == [], _judgment_shapes(_content(record))
    outside = {key: value for key, value in record["succession"].items() if key != "certification_scope"}
    assert _judgment_shapes(outside) == [], _judgment_shapes(outside)
    # Dentro del alcance hay UN solo sitio con forma de juicio, y es el puntero que dice a qué registro se refiere la
    # revisión que sí ocurrió. Se exige que sea exactamente ése y ninguno más: si apareciera otro, esto lo dice.
    allowed = ["/the_human_review_refers_to/verdicts (key)"] if name == "set" else []
    assert _judgment_shapes(scope) == allowed, _judgment_shapes(scope)
    assert record["succession"]["provenance"]["no_human_evidence_is_contained_here"] is True
    assert record["succession"]["provenance"]["evidence_class"] == "MODEL_ANALYSIS"
    # el control positivo del recorrido, con las dos formas que buscaría
    assert _judgment_shapes({"a": {"verdict": "B"}}) == ["/a/verdict (key)"]
    assert _judgment_shapes({"a": ["ACCEPT_WITH_LIMITATION"]}) == ["/a[0] (value ACCEPT_WITH_LIMITATION)"]


def test_d5_la_ratificacion_del_antecesor_se_cita_como_puntero_y_no_como_propiedad_del_sucesor():
    """Las cifras de la ratificación del 2026-11-18 aparecen en UN solo sitio del conjunto sucesor, y ese sitio dice
    de sí mismo a qué registro se refieren. En ningún otro lugar del registro se nombran."""
    record = sr.stored_set_successor()
    refers = record["succession"]["certification_scope"]["the_human_review_refers_to"]
    assert "ACCEPT 1" in refers["verdicts"] and "REJECT 1" in refers["verdicts"]
    everywhere = json.dumps({key: value for key, value in record.items() if key != "succession"}, ensure_ascii=False)
    assert refers["verdicts"] not in everywhere and "FD-TONE-RATIFY" not in everywhere
    rest = json.dumps({key: value for key, value in record["succession"].items() if key != "certification_scope"},
                      ensure_ascii=False)
    assert refers["verdicts"] not in rest and "FD-TONE-RATIFY" not in rest
    scope = json.dumps({key: value for key, value in record["succession"]["certification_scope"].items()
                        if key != "the_human_review_refers_to"}, ensure_ascii=False)
    assert refers["verdicts"] not in scope


def _judgment_shapes(value, path: str = "") -> list:
    """Cada sitio donde un juicio humano tendría forma de tal: una clave de juicio, o un valor escalar que es
    exactamente una etiqueta de veredicto. Nunca una subcadena de prosa."""
    found: list = []
    if isinstance(value, dict):
        for key, inner in sorted(value.items()):
            if str(key).lower() in JUDGMENT_KEYS:
                found.append(f"{path}/{key} (key)")
            found += _judgment_shapes(inner, f"{path}/{key}")
    elif isinstance(value, list):
        for index, inner in enumerate(value):
            found += _judgment_shapes(inner, f"{path}[{index}]")
    elif isinstance(value, str) and value.strip().upper() in VERDICT_TOKENS:
        found.append(f"{path} (value {value.strip().upper()})")
    return found


# -- E · el candidato, el código y lo que no cambió -----------------------------------------------------------
@pytest.mark.parametrize("name", ["probes", "set"])
def test_e1_cada_sucesor_declara_el_codigo_el_candidato_y_que_la_vista_previa_no_prueba_nada(name):
    import runtime_shadow as rs
    record = json.loads({"probes": sr.PROBES_SUCCESSOR_PATH, "set": sr.SET_SUCCESSOR_PATH}[name].read_text(encoding="utf-8"))
    code = record["succession"]["generating_code_and_candidate"]
    assert code["core_member"] == "PHASE2_AMENDMENT_8"
    member = next(m for m in rs.CORE_LINEAGE if m.version_id == code["core_member"])
    assert code["core_digest"] == member.digest
    assert rs.core_is_or_descends_from(rs.active_core()["core_version"], (member.version_id,))
    assert code["core_member_status_in_the_real_lineage"] == "CANDIDATE"
    assert code["generated_under_the_certification_preview"] is True
    assert code["the_preview_is_not_evidence_that_the_lineage_accepts_the_member"] is True
    assert code["generating_code_parts"] == sorted(record["provenance"]["generating_code"])
    assert code["branch"] == "phase-14-successor-records" and code["interpreter"] == "python3.11"
    mechanisms = record["succession"]["mechanisms_or_anchors_that_changed"]
    assert mechanisms and all(isinstance(text, str) and text for text in mechanisms)
    assert any("TD-597" in text for text in mechanisms)


def test_e2_ninguna_autoridad_concesion_ni_instantanea_cambio():
    import runtime_pressure_grant as grants
    import runtime_shadow
    import runtime_tone_support as ts
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert grants.GRANT_ID_V3 == "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V3"
    assert ts.STATUS == "DEVELOPMENT_SHADOW_ONLY"
    for path in (sr.PROBES_SUCCESSOR_PATH, sr.SET_SUCCESSOR_PATH):
        scope = json.loads(path.read_text(encoding="utf-8"))["succession"]["certification_scope"]
        assert scope["no_authority_expanded"] is True and scope["no_resident_deployment"] is True
        assert scope["no_parameter_selected"] is True


def test_e3_la_representacion_vigente_de_las_sondas_falla_cerrado_si_el_sucesor_no_esta(tmp_path, monkeypatch):
    """`current_probes_record()` es lo que un arnés compara cuando pregunta «¿se movió algo?». Si el sucesor no está
    sellado tiene que LEVANTAR, no devolver el antecesor como si bajo el código de hoy reprodujera."""
    assert sr.current_probes_record() == sr.stored_probes_successor()
    monkeypatch.setattr(sr, "PROBES_SUCCESSOR_PATH", tmp_path / "no-existe.json")
    with pytest.raises(FileNotFoundError):
        sr.current_probes_record()


def test_e4_ningun_sucesor_lleva_secreto_dato_real_ni_identidad_de_modelo():
    for path in (sr.PROBES_SUCCESSOR_PATH, sr.SET_SUCCESSOR_PATH, Path(sr.__file__)):
        text = path.read_text(encoding="utf-8").lower()
        for token in ("password", "secret", "api_key", "claude", "sonnet", "opus", "fable", "anthropic"):
            assert token not in text, (path.name, token)
