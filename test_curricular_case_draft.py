"""El esqueleto determinista de un caso, y la puerta que separa un currículo verificado de uno provisional."""
from __future__ import annotations

import pytest

import case_pipeline
import clinical_cases
import curricular_case_draft as draft
import curricular_program as program
import curricular_registry as registry

EM = registry.emergency_medicine()
IM = registry.internal_hospital_medicine()
COMPETENCY = EM["competencies"][0]["code"]


def _spec(prog=EM, code=COMPETENCY, *, level=2, family="gi_bleed"):
    return program.propose(prog, code, training_level=level, family=family)


# -- A. el esqueleto no inventa nada -------------------------------------------------------------------------------
def test_a1_los_campos_son_los_del_catalogo_y_no_una_lista_escrita_aqui():
    campos = draft.catalogue_fields("gi_bleed")
    variantes = clinical_cases.FAMILIES["gi_bleed"]["variants"]
    assert set(campos) <= set(variantes[0]) and set(campos) <= set(variantes[1])
    assert "engine" in campos and "examination" in campos
    with pytest.raises(draft.SkeletonError):
        draft.catalogue_fields("no_such_family")


def test_a2_solo_se_llena_lo_que_el_repositorio_sabe_y_el_resto_queda_pendiente():
    sk = draft.assemble(_spec(), case_id="EM-R1-05-gi_bleed-L2")
    assert sk["filled_fields"] == ["engine", "id", "observable"]
    assert sk["pending_fields"] == ["ecg_profile", "examination", "faculty", "history", "history_source",
                                    "investigations", "patient", "presentation", "visual_profile"]
    for name in sk["pending_fields"]:
        assert sk["fields"][name]["value"] == draft.PENDING
        assert "a clinician writes this" in sk["fields"][name]["source"]


def test_a3_cada_campo_lleno_dice_de_donde_sale():
    sk = draft.assemble(_spec(), case_id="x")
    assert sk["fields"]["id"]["value"] == "x"
    motor = sk["fields"]["engine"]["value"]
    familia = clinical_cases.FAMILIES["gi_bleed"]["variants"]
    esperadas = sorted({a for v in familia for a in (dict(v.get("engine") or {}).get("definitive_actions") or ())})
    assert motor["family"] == "gi_bleed" and motor["definitive_actions_already_modelled"] == esperadas
    assert motor["variant_count_today"] == len(familia)
    assert motor["physiology"] == draft.PENDING          # qué curso sigue este paciente es decisión clínica


def test_a4_las_conductas_vienen_de_la_competencia_con_el_campo_del_registro_en_que_aparecen():
    spec = _spec()
    sk = draft.assemble(spec, case_id="x")
    observables = sk["fields"]["observable"]["value"]
    assert [row["code"] for row in observables] == [b["behavior_id"] for b in spec["behaviors_to_observe"]]
    assert all(row["appears_in"] for row in observables)
    assert all(row["observable_in_this_case"] == draft.PENDING for row in observables)
    assert sk["behaviors_that_cannot_be_observed"] == spec["behaviors_that_cannot_be_observed_yet"]


def test_a5_dice_lo_que_no_es_y_no_avanza_ningun_estado():
    sk = draft.assemble(_spec(), case_id="x")
    assert "not a case" in sk["is_not"] and "not the model-written draft" in sk["is_not"]
    assert "not a pipeline state: assembling a skeleton advances nothing" in sk["is_not"]
    assert "state" not in sk and sk["schema"] == draft.SCHEMA


def test_a6_falla_cerrado_ante_lo_que_no_es_una_especificacion():
    with pytest.raises(draft.SkeletonError):
        draft.assemble({"schema": "otra_cosa"}, case_id="x")
    with pytest.raises(draft.SkeletonError):
        draft.assemble(_spec(), case_id="  ")
    with pytest.raises(draft.SkeletonError):
        draft.assemble({**_spec(), "clinical_context": None}, case_id="x")


# -- B. la puerta del documento verificado --------------------------------------------------------------------------
def test_b1_el_estado_del_documento_viaja_dentro_de_la_especificacion():
    """Sin este campo, una propuesta de un currículo provisional es indistinguible de una verificada."""
    # 2026-12-28: el estado viaja DENTRO del bloque `document` de la especificacion, que es justo lo que el nombre de
    # esta prueba dice y lo que la separacion del 2026-12-22 decidio: el estado del documento viaja dentro del marco,
    # para que un marco copiado no llegue sin el. La prueba lo leia en la raiz; se lee donde esta.
    assert _spec()["document"]["document_state"] == registry.VERIFIED
    assert _spec(IM, IM["competencies"][0]["code"])["document"]["document_state"] == registry.PROVISIONAL
    assert _spec()["program_id"] == EM["program_id"]


def test_b2_urgencia_entra_al_camino_en_el_primer_estado_y_no_mas_alla():
    entrada = draft.specification_into_the_pipeline(_spec())
    assert entrada["state"] == case_pipeline.SPECIFIED
    assert case_pipeline.usable_with_residents(entrada) is False
    assert case_pipeline.blocked_by(entrada)


def test_b3_un_curriculo_provisional_no_entra_por_ninguna_ruta():
    spec = _spec(IM, IM["competencies"][0]["code"])
    with pytest.raises(draft.SkeletonError) as fallo:
        draft.specification_into_the_pipeline(spec)
    assert registry.PROVISIONAL in str(fallo.value) and registry.VERIFIED in str(fallo.value)
    # y tampoco cambiándole el estado por fuera: lo que se comprueba es lo que la especificación lleva dentro
    with pytest.raises(draft.SkeletonError):
        draft.specification_into_the_pipeline({**spec, "document": {**spec["document"], "state": registry.VERIFIED}})
    # el esqueleto SÍ se puede armar, porque un esqueleto no es un caso ni avanza nada
    assert draft.assemble(spec, case_id="IM-x")["pending_fields"]


def test_b4_el_camino_completo_queda_bloqueado_donde_debe():
    entrada = draft.specification_into_the_pipeline(_spec())
    with pytest.raises(case_pipeline.PipelineError):
        case_pipeline.advance(entrada, case_pipeline.CURRICULAR_REVIEWED, {"reviewer": "x"})
    with pytest.raises(case_pipeline.PipelineError):
        case_pipeline.advance(entrada, case_pipeline.DRAFTED, {"origin": "ai_proposal"})
