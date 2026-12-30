"""Las pruebas de ``test_curriculum_specialty_separation_analysis``: la separación, la verificación y el mapeo.

Cada regla con su medición y, donde haría falta, con el control que demuestra que la medición discrimina.
"""
from __future__ import annotations

import json

import pytest

import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
import curricular_view as cv
import test_curriculum_specialty_separation_analysis as sep


# == 1 · la separación =============================================================================================
def test_the_two_specialties_are_two_declarations_with_two_document_states():
    found = sep.separation()
    assert sorted(found["programs"]) == sorted([cr.INTERNAL_MEDICINE, cr.HOSPITAL_MEDICINE])
    assert found["separated_on"] == cr.SPLIT_ON == "2026-12-22"
    assert found["candidates_by_specialty"] == {"hospital_medicine": [5], "internal_medicine": [1, 2, 3, 4]}
    assert found["programs"][cr.INTERNAL_MEDICINE]["candidate_documents"] == [1, 2]
    assert found["programs"][cr.HOSPITAL_MEDICINE]["candidate_documents"] == [5]
    # las dos siguen provisionales, y eso es lo que las mantiene fuera de la evidencia de cualquier encuentro
    assert found["both_are_provisional"] and found["neither_may_read_evidence"]
    for item in found["programs"].values():
        assert item["document_state"] == cr.PROVISIONAL
        assert item["counts_are_of"] == cr.COUNTS_OF_A_SAMPLE
        assert "may not be used to read any real encounter" in item["provisional_note"]
        assert item["approval"] == cr.NOT_APPROVED
        assert item["use_scope"] == cr.NO_DECLARED_USE


def test_the_combined_declaration_is_superseded_and_out_of_the_live_set():
    found = sep.separation()
    said = found["superseded"][cr.INTERNAL_HOSPITAL_MEDICINE]
    assert said["superseded_by"] == list(cr.SUPERSEDED_BY_THE_SPLIT)
    assert said["still_in_programs"] is False
    # y sigue legible, con su propio estado, para quien busque de dónde viene
    combined = cr.internal_hospital_medicine()
    assert combined["document_state"] == cr.PROVISIONAL and combined["superseded_on"] == cr.SPLIT_ON


def test_hospital_medicine_is_differentiated_by_its_document_and_not_by_a_sample_this_repository_wrote():
    found = sep.separation()
    assert found["what_differs"]["scope_the_document_declares"] == {cr.INTERNAL_MEDICINE: False,
                                                                    cr.HOSPITAL_MEDICINE: True}
    said = found["programs"][cr.HOSPITAL_MEDICINE]["scope_the_document_declares_of_itself"]
    assert "not practice guidelines" in said and "paediatric" in said
    assert "Society of Hospital Medicine" in found["programs"][cr.HOSPITAL_MEDICINE]["organization"]
    assert "ACGME" in found["programs"][cr.INTERNAL_MEDICINE]["organization"]
    # control: lo que NO los diferencia son las frases de la muestra, y el resultado lo dice donde se puede leer
    assert found["what_does_not_differ"]["sample_behaviors"]
    assert "de esta prueba" in found["what_does_not_differ"]["why"]


def test_verifying_one_specialty_does_not_verify_the_other_and_the_control_holds_both_ways():
    found = sep.verifying_one_does_not_verify_the_other()
    assert found["it_did_not_spill"] is True
    # la otra mitad: el sustituto SÍ cambia de estado, o esto sólo diría que nada cambia nunca
    assert found["and_the_stand_in_did_change"] is True
    assert found["the_other_specialty"]["document_state_after"] == cr.PROVISIONAL
    assert found["the_other_specialty"]["may_read_evidence"] is False
    # y el sustituto no se registró en ninguna parte
    assert cr.may_read_evidence(cr.internal_medicine()) is False


def test_neither_provisional_programme_can_read_a_real_encounter_by_any_route():
    for program in (cr.internal_medicine(), cr.hospital_medicine()):
        with pytest.raises(cp.ProgramError):
            cr.framework_for(program)
        framework = cp.framework_of(program)
        assert framework.source["may_read_evidence"] is False
        assert cs.may_read_evidence(framework) is False
        assert "was not verified" in cs.why_it_may_not_read(framework)


def test_the_use_decision_is_keyed_by_the_reference_programmes_own_id():
    """La clave de la decisión de uso se escribe literal en el registro: si la constante se renombrara, esta
    decisión apuntaría a un programa que no existe y nadie se enteraría."""
    assert set(cr.FACULTY_USE_DECISIONS) == {cr.EMERGENCY_MEDICINE}
    assert cr.FACULTY_USE_DECISIONS[cr.EMERGENCY_MEDICINE]["scope"] == cr.EMERGENCY_MEDICINE
    assert cr.use_scope_of(cr.emergency_medicine()) == cr.DEVELOPMENT_FORMATIVE_USE
    # y ningún otro programa tiene alcance declarado
    for program in cr.programs().values():
        if program["program_id"] != cr.EMERGENCY_MEDICINE:
            assert cr.use_scope_of(program) == cr.NO_DECLARED_USE


def test_the_use_decision_says_in_its_own_words_what_it_does_not_grant():
    said = cr.use_decision_of(cr.emergency_medicine())
    assert said["decision_id"] == "FD-CURR4-01" and said["decided_on"] == "2026-12-22"
    assert "casos sintéticos y demostraciones docentes" in said["as_worded"]
    assert "no constituye aprobación como instrumento de evaluación sumativa" in said["as_worded"]
    assert set(said["does_not_grant"]) == {cr.APPROVED_FOR_FORMATIVE_READING, cr.APPROVED_AS_ASSESSMENT_INSTRUMENT}
    assert "never a resident" in said["audience"]
    assert cr.may_be_used_with_residents(cr.emergency_medicine()) is False


# == 2 · la verificación formal, preparada =========================================================================
def test_the_protocol_names_every_step_who_can_take_it_and_how_the_official_edition_is_checked():
    found = sep.verification_protocol()
    assert [step["id"] for step in found["steps"]] == [step["id"] for step in sep.VERIFICATION_STEPS]
    assert len(found["steps"]) == 6
    for step in found["steps"]:
        assert step["what"] and step["how_it_is_checked"]
        assert step["who"] in (sep.BY_A_MACHINE, sep.BY_A_PERSON_WITH_THE_DOCUMENT, sep.BY_A_FACULTY_DECISION)
    # ningún paso lo puede dar una máquina: por eso esta línea para donde para
    assert [step["id"] for step in found["steps"] if step["who"] == sep.BY_A_MACHINE] == []


def test_every_candidate_carries_its_specialty_its_programme_its_traps_and_what_is_missing():
    found = sep.verification_protocol()
    assert [item["n"] for item in found["candidates"]] == [1, 2, 3, 4, 5]
    for item in found["candidates"]:
        assert item["program_id"] in (cr.INTERNAL_MEDICINE, cr.HOSPITAL_MEDICINE)
        assert item["nobody_opened_it"] is True
        assert item["edition_from_the_cover_page"] is None
        assert item["may_read_evidence"] is False
        # lo que falta lo dice el validador, no una lista escrita a mano
        assert item["missing_for_a_declaration"] == ["verified_on", "verified_by", "page_convention"]
        assert item["a_machine_could_supply"] == []
        # y cada candidato trae su propia trampa, leída de la recopilación publicada
        assert len(item["traps_the_collection_leaves_open"]) >= 2
    assert found["candidates_verified_here"] == []
    assert found["candidates_that_could_be_declared_today"] == []
    assert found["fields_a_machine_could_supply"] == []


def test_each_candidates_trap_is_the_one_the_collection_records_for_it():
    rows = {item["n"]: " ".join(item["traps_the_collection_leaves_open"])
            for item in sep.verification_protocol()["candidates"]}
    assert "ACGME-I" in rows[1] and "ACGME-I" in rows[2]
    assert "Royal College" in rows[3] and "Royal College" in rows[4]
    assert "Core Competencies" in rows[5]
    # la convención de páginas falta en los cinco, y la nota lo dice de los cinco
    for number in rows:
        assert "convención de páginas" in rows[number]
    # control negativo: la trampa de uno no es la del otro
    assert "Royal College" not in rows[1] and "ACGME-I" not in rows[5]


def test_the_commission_priority_travels_with_the_protocol():
    said = sep.verification_protocol()["priority_the_commission_sets"]
    assert "Supplemental Guide" in said["internal_medicine"]
    assert "Society of Hospital Medicine" in said["hospital_medicine"]
    assert "marco diferenciado" in said["hospital_medicine"]


def test_one_specialty_at_a_time_and_an_unknown_one_is_refused():
    only = sep.verification_protocol("hospital_medicine")
    assert [item["n"] for item in only["candidates"]] == [5]
    with pytest.raises(sep.SeparationError):
        sep.verification_protocol("cardiology")


def test_an_incomplete_attestation_is_refused_and_names_what_is_missing():
    refused = sep.attest(1, {"organization": "ACGME", "document": "x"})
    assert refused["state"] == sep.REFUSED
    assert refused["registered"] is False
    assert set(refused["missing"]) == {"version", "url", "page_convention", "verified_on", "verified_by"}
    assert "no hay nada que declarar" in refused["why"]


def test_a_complete_attestation_builds_a_declaration_and_registers_nothing():
    """El control en la otra dirección, con una atestación obviamente de prueba: construye lo que resultaría, y el
    estado del repositorio no se mueve. Sin esta mitad, «no registra nada» podría ser que nunca construye nada."""
    before = {key: item["document_state"] for key, item in cr.programs().items()}
    # 2026-12-30 (`SP-1`): la atestación de marcadores ya no pasa --la rechazan las precomprobaciones, y hay una
    # prueba aparte que lo exige--, así que lo que se atesta aquí es coherente con lo recopilado. Lo que esta prueba
    # protege no cambió: que una atestación completa construya la declaración y **no registre nada**.
    import test_curriculum_source_prechecks_analysis as prechecks
    prepared = sep.attest(5, dict(prechecks.coherent_attestation(5), verified_by="una persona docente"))
    assert prepared["state"] == sep.PREPARED
    assert prepared["prepared_declaration"]["document_state"] == cp.VERIFIED
    assert prepared["prepared_declaration"]["may_read_evidence"] is True
    assert prepared["registered"] is False
    assert prepared["specialty"] == "hospital_medicine"
    assert "Al menos una competencia localizada" in prepared["what_would_still_be_needed"]
    # el repositorio no cambió, ni en esta llamada ni después
    assert {key: item["document_state"] for key, item in cr.programs().items()} == before
    assert cr.may_read_evidence(cr.hospital_medicine()) is False
    with pytest.raises(sep.SeparationError):
        sep.attest(99, {name: "x" for name in sep.ATTESTATION_FIELDS})


def test_nothing_in_this_line_touches_the_network():
    found = sep.network_free()
    assert found["network_free"] is True and found["network_imports"] == []
    assert sep.COLLECTION_DOC in found["reads_from_disk"]
    # control negativo: el detector reconoce un nombre de red cuando lo hay
    assert set(sep.FORBIDDEN_NETWORK) & {"urllib", "requests", "socket"}


# == 3 · el mapeo ampliado =========================================================================================
def test_the_mapping_covers_every_available_field_of_the_record_and_fills_in_no_competency():
    found = sep.expanded_mapping(cr.internal_medicine())
    # `TD-506`, 2026-12-27: de 32 a **39**. Lo movió la consolidación, no este ciclo: trajo al registro
    # determinista el bloque del CONTEXTO clínico --`context`, `context.handover` con sus cuatro campos y
    # `context.recent_cases`--, que son siete rutas nuevas de un paso. 32 + 7 = 39, medido contra el
    # candidato certificado `bb78690`, donde estas dos guardas pasaban. Lo publicado por el léxico
    # compartido (7 y 11) **no se movió**: lo que crece es lo disponible, no lo ligado.
    # 2026-12-29 (`FD-GREEN-11`), conteo actualizado: de 39 a **48**. Lo movió el trabajo del encuadre (AJ6/AI3,
    # versión `CT-4`, `9147db22`): `curricular_view.READABLE` ganó `framing_use`, y esa ranura trae nueve rutas de un
    # paso --ella misma, sus dos elementos y los tres campos de cada uno--. 39 + 9 = 48. La identidad que esta línea
    # protege es la que importa y no se tocó: el mapeo cubre **exactamente** `cv.STEP_PATHS`, sin inventar ninguna
    # ruta ni dejarse ninguna, y eso lo exige la línea siguiente en las dos direcciones.
    # 2026-12-30 (`TD-837`), conteo actualizado: de 48 a **59**. Lo movió `CT-5`: `READABLE` ganó las otras dos
    # capturas --`observed_by_resident` y `non_intervention`, nueve rutas-- y `framing_use` ganó dos campos
    # (`written_after_this_decision` en cada mitad). 48 + 9 + 2 = 59. Cuatro rutas de las capturas quedaron
    # FUERA a propósito, por `curricular_view.NOT_EVIDENCE_OF_ANYONE`: son texto de pregunta o leyenda fija.
    # Lo ligado por el léxico **no se movió**: lo que crece es lo disponible.
    assert found["fields_total"] == len(cv.STEP_PATHS) == 59
    assert {item["records_in"] for item in found["fields"]} == set(cv.STEP_PATHS)
    assert found["competencies_filled_in"] == 0
    for item in found["fields"]:
        assert item["competency"] is None and item["locator"] is None
        assert item["state"] == sep.AWAITING
        assert "no obtenido ni verificado" in item["pending_source"]
    assert found["may_read_evidence"] is False


def test_the_mapping_is_an_expansion_of_the_published_proposal_and_says_by_how_much():
    found = sep.expanded_mapping(cr.internal_medicine())
    # siete campos en la tabla publicada, trece que el léxico compartido vincula, treinta y nueve disponibles
    # (`TD-506`: eran 32 hasta que la consolidación trajo las siete rutas del contexto clínico)
    # 2026-12-28 (`TD-536`): la cifra de ligados pasó de 11 a 13 por DOS entradas de léxico que se añadieron a
    # propósito y que nadie repuntó aquí -- `context.handover.interpretation` (CT-2) y `context.recent_cases` (CT-3),
    # las dos mitades materiales del encuadre. No es la confusión de contexto y conducta de `TD-523` y `TD-530`: este
    # contador cuenta TODO campo ligado, contexto incluido, desde siempre --de los 13, cinco son de contexto y ocho de
    # conducta-- y la distinción viaja aparte, en `conduct_fields` y `context_fields`. Lo que la prueba protege sigue
    # protegido: que cada capa contenga a la anterior, y que ninguna celda de competencia se rellene.
    # 2026-12-29 (`FD-GREEN-11`), conteo actualizado: ligados 13 -> **15**, disponibles 39 -> **48**. Las dos entradas
    # de léxico nuevas son `framing_use.handover_impression.words` y `framing_use.recent_case_context.words`, que
    # `CT-4` añadió, y son de CONDUCTA: la respuesta del residente, no el material. Por eso el reparto pasa de 5 de
    # contexto + 8 de conducta a 5 + **10**: el contexto **no se movió ni en una ruta**, que es exactamente la
    # separación que esta prueba vigila. Lo publicado por la tabla (7) tampoco se tocó: es un registro fechado.
    # 2026-12-30 (`TD-837`), conteo actualizado: disponibles 48 -> **59**, por las otras dos capturas y los dos
    # campos nuevos del encuadre (`CT-5`). Los **ligados siguen en 15** y el reparto en 5 de contexto + 10 de
    # conducta: llevar una captura al registro la hace DISPONIBLE y no la liga a nada. Declarar una entrada del
    # léxico para «lo que dijo que vio» o para «un turno sin órdenes» es una decisión docente pendiente, y hacerlo
    # aquí habría subido la cobertura sin que nadie lo decidiera.
    assert found["fields_in_the_published_proposal"] == 7
    assert found["fields_bound_by_the_shared_lexicon"] == 15
    assert found["fields_total"] == 59
    # y la distinción que esta cifra NO hace, hecha explícita: de los quince, cinco son contexto y diez conducta
    ligados = [item for item in found["fields"] if item["bound_by_the_shared_lexicon"]]
    assert len([item for item in ligados if item["is_context_not_conduct"]]) == 5
    assert len([item for item in ligados if not item["is_context_not_conduct"]]) == 10
    published = {item["records_in"] for item in found["fields"] if item["in_the_published_proposal"]}
    bound = {item["records_in"] for item in found["fields"] if item["bound_by_the_shared_lexicon"]}
    assert published < bound < set(cv.STEP_PATHS), "cada capa contiene a la anterior"


def test_conduct_and_context_are_separated_in_every_field():
    found = sep.expanded_mapping(cr.hospital_medicine())
    assert "available_information.visible_at_the_decision" in found["context_fields"]
    assert "reasoning.problem_representation" in found["conduct_fields"]
    assert not set(found["conduct_fields"]) & set(found["context_fields"])
    assert len(found["conduct_fields"]) + len(found["context_fields"]) == found["fields_total"]


def test_the_gaps_are_declared_apart_by_class_and_never_as_an_empty_cell():
    gaps = sep.mapping_gaps()
    classes = {item["gap"] for item in gaps}
    assert classes == set(sep.MAPPING_GAP_CLASSES)
    for item in gaps:
        assert item["why"]
        assert ("records_in" in item) != ("evidence_field" in item)
    # la tercera clase es la del currículo, leída de donde ya estaba declarada y no reescrita
    reflection = [item for item in gaps if item["gap"] == sep.GAP_NO_FIELD_AT_ALL]
    assert [item["evidence_field"] for item in reflection] == sorted(cs.KNOWN_GAPS)
    assert reflection[0]["why"] == cs.KNOWN_GAPS[reflection[0]["evidence_field"]]
    # y ningún hueco es una celda del mapeo: los campos siguen todos con su competencia vacía
    assert sep.expanded_mapping(cr.internal_medicine())["competencies_filled_in"] == 0


def test_the_mapping_refuses_to_be_written_over_a_verified_programme():
    with pytest.raises(sep.SeparationError):
        sep.expanded_mapping(cr.emergency_medicine())


# == el informe ====================================================================================================
def test_the_report_is_deterministic_and_verifies_approves_and_writes_nothing():
    first = json.dumps(sep.report(), sort_keys=True, default=str)
    assert first == json.dumps(sep.report(), sort_keys=True, default=str)
    found = sep.report()
    assert found["verified_here"] == [] and found["promoted_here"] == []
    assert found["competencies_written_here"] == 0 and found["stages_granted_here"] == []
    assert found["usable_with_residents"] is False and found["approval"] == cs.NOT_APPROVED
    assert found["deterministic"] == {"model_calls": 0, "random": False, "clock": False, "network_calls": 0}
    assert sorted(found["expanded_mapping"]) == sorted([cr.INTERNAL_MEDICINE, cr.HOSPITAL_MEDICINE])


def test_an_attestation_that_fails_a_precheck_is_refused_and_names_the_check():
    """El defecto medido el 2026-12-30: la versión que era el nombre del archivo salía como «preparada».

    La trampa está escrita en la recopilación («Not the file name, which is where the traps live»), así que
    aceptarla era aceptar exactamente lo que la hoja existe para evitar. Ahora se rechaza nombrando la
    comprobación, y sigue sin registrarse nada: el documento no se ha abierto y el marco sigue provisional.
    """
    import test_curriculum_source_prechecks_analysis as prechecks
    atestacion = dict(prechecks.coherent_attestation(1), verified_by="una persona docente",
                      version="internalmedicinemilestones.pdf")
    refused = sep.attest(1, atestacion)
    assert refused["state"] == sep.REFUSED
    assert refused["registered"] is False
    assert "VERSION_IS_NOT_THE_FILE_NAME" in refused["why"]
    assert refused["prechecks"]["it_passes_the_prechecks"] is False
    # y los marcadores de prueba tampoco pasan: quien firma no puede ser un sistema ni un «probe::»
    de_prueba = sep.attest(5, {name: f"probe::{name}" for name in sep.ATTESTATION_FIELDS})
    assert de_prueba["state"] == sep.REFUSED and de_prueba["registered"] is False
