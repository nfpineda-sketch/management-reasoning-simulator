"""El sucesor de la cifra del censo de familias: **11**, y por qué NO es la corrección de una medición defectuosa.

POR QUÉ EXISTE. `docs/revision/PHASE14_INTEGRATION_LEVEL_FIGURES_SUCCESSOR.json` publicó tres cifras recomprobadas
--53 mecanismos activos de `gi_bleed`, **10** familias con mecanismos activos y 25 llegadas alcanzables--. Al registrar
el adaptador del trauma (`TD-1100`) la segunda pasa a **11**, de modo que el registro sellado quedaría envejeciendo
callado: `test_b7` de aquel módulo existe exactamente para decirlo. El contrato de
`docs/PHASE3_HISTORICAL_RECORD_VERSIONING.md` dice qué hacer, y es lo que este módulo hace: un **registro sucesor** que
nombra al anterior por el digesto que el índice le fija, sin reescribir un solo byte de él.

LA DISTINCIÓN QUE ESTE REGISTRO EXISTE PARA CONSERVAR, y que sería fácil perder. El registro anterior corrige una
**medición defectuosa**: la fisiología no había cambiado, lo que cambiaba era que la medición dejó de correr sobre un
punto que nadie declaró. Éste es lo contrario: la medición es la misma y lo que cambió es **el árbol** --hay una
familia más con adaptador registrado--. Por eso `corrects_a_defective_measurement` es `False` y
`is_a_new_integration` es `True`, y por eso el valor anterior **no** se marca como falso: era cierto cuando se midió.

LO QUE NO HACE. No certifica nada, no promueve ninguna enmienda, no elige ninguna magnitud, no amplía ninguna
autoridad y no reescribe ningún registro. `docs/revision/` sólo crece.
"""
from __future__ import annotations

import json
import pathlib

import historical_records as hr
import runtime_shadow as rs
import runtime_shadow_families as fam
import test_integration_level_figures_successor as previous

ROOT = pathlib.Path(__file__).resolve().parent
RECORD_PATH = ROOT / "docs" / "revision" / "PHASE14_FAMILY_CENSUS_FIGURE_SUCCESSOR.json"
RECORD_ID = "FAMILY_CENSUS_FIGURE_MEASURED_V3"
GENERATED_ON = "2026-12-31"
#: La rama y el motivo. El candidato no se fija aquí: la cifra se recomputa en cada verificación.
BRANCH = "phase-14-next-family"
DEBT = "TD-1100"


def measured_now() -> dict:
    """La cifra, recomputada llamando a la **misma** medición que el registro anterior usó."""
    import test_integration_levels_analysis as il
    levels = il.the_ten_levels()
    return {"families_with_active_mechanisms": int(levels["4_families_with_active_mechanisms"]),
             "registered_adapters": len(fam.REGISTERED_ADAPTERS),
             "families_of_the_bank_without_an_adapter": tuple(sorted(
                 family for family in __import__("clinical_cases").FAMILIES
                 if family not in fam.REGISTERED_ADAPTERS)),
             "live_families": tuple(sorted(f for f, a in fam.REGISTERED_ADAPTERS.items() if a.live))}


def build() -> dict:
    now = measured_now()
    stored_previous = json.loads(previous.RECORD_PATH.read_text(encoding="utf-8"))
    body = {
        "record_type": "MEASUREMENT_SUCCESSION",
        "statement": ("La cifra «familias con mecanismos activos» pasa de 10 a 11 porque el trauma con shock entró "
                      "al registro de adaptadores (TD-1100), sin autoridad de ejecución. El valor anterior NO era "
                      "falso: era el del árbol en que se midió."),
        "corrects_a_defective_measurement": False,
        "is_a_new_integration": True,
        "what_it_is_not": ("no es una corrección del registro anterior y no lo contradice: aquél corrigió una "
                           "medición que corría sobre un punto no declarado; aquí la medición es la misma y lo que "
                           "cambió es el árbol. Tampoco es una certificación: el adaptador nuevo vive en "
                           "`phase5_families`, sus magnitudes están FUERA del digesto del núcleo y `live` es False"),
        "cause": {
            "debt": DEBT,
            "branch": BRANCH,
            "what": ("`phase5_families.trauma_haemorrhage.TraumaAdapter` se registró como undécimo adaptador: es la "
                     "familia del trauma con shock, una de las DOS del banco que no tenían adaptador"),
            "why_this_family": ("medido y no elegido: de las dos sin adaptador, la compuerta de la secuencia única "
                                "acepta al trauma (3 manejos distinguibles en `trauma_limb_hemorrhage_27m`, el "
                                "máximo del banco) y RECHAZA al cólico renal (1 en sus dos arribos)"),
            "what_it_premieres": ("el déficit de volumen de llegada EXPLÍCITO del núcleo: es la primera familia que "
                                  "declara `Anchors.reference_preload_fraction`, de modo que "
                                  "`derived.arrival_volume_deficit` deja de devolver `None` para un caso del banco"),
            "what_it_does_not_premiere": ("el hueco de la frecuencia cardíaca de llegada: la señal aguda lee la "
                                          "entrega de oxígeno y no el volumen, así que sigue exactamente igual"),
        },
        "figure": {
            "the_ten_levels()::4_families_with_active_mechanisms": {
                "class": "MEASURED_ON_A_DIFFERENT_TREE",
                "was": 10, "is_now": now["families_with_active_mechanisms"],
                "reason": "una familia más tiene adaptador registrado; la medición no cambió",
            },
        },
        "the_other_two_figures_are_untouched": {
            "rule": "este sucesor nombra UNA cifra; las otras dos del registro anterior siguen vigentes tal cual",
            "gi_bleed_active_mechanisms": stored_previous["rechecked"]["measured_now"]["gi_bleed_active_mechanisms"],
            "reachable_by_the_development_rule":
                stored_previous["rechecked"]["measured_now"]["reachable_by_the_development_rule"],
        },
        "measured_now": now,
        "measured_on": {
            "core_version": rs.active_core()["core_version"],
            "core_digest": rs.active_core()["core_digest"],
            "lineage_status": "PHASE2_AMENDMENT_8 sigue CANDIDATE: este registro no la certifica ni la promueve",
            "runtime_authority": rs.COMMON_CORE_RUNTIME_AUTHORITY,
            "environment": "python3.11, sin red",
        },
        "nothing_here_is_clinically_validated": True,
        "no_human_review_has_occurred": True,
    }
    body["provenance"] = hr.provenance(
        record_id=RECORD_ID, generated_on=GENERATED_ON,
        generating_code={
            "clinical_core": rs.active_core()["core_digest"],
            "runtime_shadow_families.py": hr.file_sha256(ROOT / "runtime_shadow_families.py"),
            "phase5_families/trauma_haemorrhage.py": hr.file_sha256(
                ROOT / "phase5_families" / "trauma_haemorrhage.py"),
            "test_integration_levels_analysis.py": hr.file_sha256(ROOT / "test_integration_levels_analysis.py"),
            "test_family_census_figure_successor.py::declarations": hr.digest_of(
                {"record_id": RECORD_ID, "debt": DEBT, "branch": BRANCH}),
        },
        supersedes={"record": f"{hr.RECORD_DIR}/{previous.RECORD_PATH.name}",
                    "file_sha256": hr.file_sha256(previous.RECORD_PATH)},
        source_data={"measured_now": now})
    return hr.seal(body)


def write_record() -> str:
    """Herramienta. Ninguna prueba la llama, y un registro con otros bytes NO se sobrescribe."""
    return hr.write(RECORD_PATH, build())


# == Las pruebas =================================================================================================

def _stored() -> dict:
    return json.loads(RECORD_PATH.read_text(encoding="utf-8"))


def test_a1_la_cifra_es_once_y_se_recomputa_aqui():
    now = measured_now()
    assert now["families_with_active_mechanisms"] == 11, now
    assert now["registered_adapters"] == 11, now
    assert now["families_of_the_bank_without_an_adapter"] == ("renal_colic",), now
    assert now["live_families"] == ("gi_bleed", "opioid"), now


def test_a2_el_registro_anterior_no_se_tocó_y_este_lo_nombra_por_su_digesto():
    stored = _stored()
    succeeded = stored["provenance"]["supersedes"]
    assert succeeded["record"].endswith(previous.RECORD_PATH.name)
    assert succeeded["file_sha256"] == hr.file_sha256(previous.RECORD_PATH)
    index = hr.load_index(ROOT)
    assert index["records"][previous.RECORD_PATH.name]["file_sha256"] == succeeded["file_sha256"]
    assert hr.index_problems(ROOT) == []


def test_a3_este_registro_no_presenta_un_crecimiento_como_una_correccion():
    """La distinción que el registro existe para conservar, exigida y no sólo escrita."""
    stored = _stored()
    assert stored["corrects_a_defective_measurement"] is False
    assert stored["is_a_new_integration"] is True
    figure = stored["figure"]["the_ten_levels()::4_families_with_active_mechanisms"]
    assert figure["class"] == "MEASURED_ON_A_DIFFERENT_TREE"
    assert figure["was"] == 10 and figure["is_now"] == 11
    # y el registro anterior sí dice lo contrario de sí mismo, que es lo que separa los dos casos
    older = json.loads(previous.RECORD_PATH.read_text(encoding="utf-8"))
    assert older["corrects_a_defective_measurement"] is True
    assert older["is_a_new_integration"] is False


def test_a4_el_registro_esta_sellado_y_su_digesto_recomputa():
    stored = _stored()
    assert hr.record_problems(stored) == []
    assert stored["record_digest"] == hr.seal({k: v for k, v in stored.items()
                                               if k != "record_digest"})["record_digest"]
    assert stored["provenance"]["record_id"] == RECORD_ID


def test_a5_lo_escrito_es_lo_que_el_generador_produce_hoy():
    rebuilt = build()
    stored = _stored()
    assert hr.same_generating_code(stored, rebuilt["provenance"]["generating_code"]), (
        "el registro se generó con otro código: hace falta un sucesor nuevo, no una regeneración en el sitio")
    assert rebuilt["record_digest"] == stored["record_digest"]


def test_a6_no_certifica_ni_amplia_ninguna_autoridad():
    stored = _stored()
    assert stored["measured_on"]["runtime_authority"] is False
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert "CANDIDATE" in stored["measured_on"]["lineage_status"]
    assert stored["nothing_here_is_clinically_validated"] is True
    assert stored["no_human_review_has_occurred"] is True
