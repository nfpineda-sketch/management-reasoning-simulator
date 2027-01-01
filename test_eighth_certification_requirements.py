"""P14-08: las pruebas de la medición de los requisitos de certificación de la octava.

Cada una comprueba algo que el informe AFIRMA, para que el informe no pueda decir más de lo medido. Ninguna promueve
nada, ninguna escribe en `clinical_core/`, ninguna edita un registro del linaje y ninguna despacha una corrida.

Las pruebas que leen el estado REAL del linaje van marcadas `real_core_lineage`: bajo la vista previa de certificación
un `CANDIDATE` se lee como `CERTIFIED`, y lo que varias de estas pruebas afirman es justamente que HOY la octava no
está certificada. Marcarlas es lo que las hace pasar en las dos direcciones, que es la forma que el precedente llama
«adaptación declarada».
"""
from __future__ import annotations

import json
import pathlib

import pytest

import historical_records as hr
import runtime_shadow as rs
import runtime_shadow_evidence as ev
import test_eighth_certification_requirements_analysis as a
import test_eighth_marker_probe as probe

ROOT = pathlib.Path(__file__).resolve().parent


# == A · los requisitos se leen del código, no de una lista escrita a mano ========================================

def test_a1_las_condiciones_del_registro_se_extraen_de_la_funcion_que_las_aplica():
    """Cuatro: la enmienda, el digesto, el digesto del cierre y la cabeza del cierre."""
    conditions = a.record_binding_conditions()
    assert len(conditions) == 4, conditions
    assert any("record.get(\"amendment\")" in part for part in conditions)
    assert any("core_digest" in part for part in conditions)
    assert any("PHASE2_DIGEST" in part for part in conditions)
    assert any("PHASE2_CLOSURE_HEAD" in part for part in conditions)


def test_a2_las_condiciones_de_la_evidencia_se_extraen_de_la_funcion_que_las_aplica():
    """Las seis piezas, aplanadas en nueve operandos: una palabra no es una promoción."""
    conditions = a.evidence_conditions()
    assert len(conditions) == 9, conditions
    for wanted in ("certified_core_digest", "len(head) == 40", "tests", "failures", "errors", "passed", "failed"):
        assert any(wanted in part for part in conditions), wanted


def test_a3_las_condiciones_de_la_corrida_se_extraen_del_verificador():
    conditions = a.run_conditions()
    assert len(conditions["fragment"]) == 9, conditions["fragment"]
    assert len(conditions["consolidated"]) == 7, conditions["consolidated"]
    for wanted in ("candidato_inmutable", "fallas", "errores", "faltan", "duplicadas", "inesperadas",
                   "omitidas_por_configuracion", "caidas"):
        assert any(wanted in part for part in conditions["fragment"]), wanted


def test_a4_leer_los_requisitos_no_importa_el_verificador_ni_lo_ejecuta():
    """Se leen por AST de la fuente: un módulo del verificador importado podría hacer cualquier cosa."""
    import sys
    assert "verificacion" not in sys.modules
    a.run_conditions()
    assert "verificacion" not in sys.modules


# == B · el sujeto: qué cumple el árbol de hoy ====================================================================

@pytest.mark.real_core_lineage
def test_b1_la_compuerta_falla_en_UNA_condicion_y_las_otras_tres_ya_valen():
    """*[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* Era exacto --fallaba UNA y las otras tres ya valían-- y
    el apartado 4 del mandato cerró esa una. Lo que esta prueba protege es lo mismo: que las **cuatro** condiciones
    se midan una por una y que el veredicto no se dé por bueno en bloque. Queda más estricta, porque ahora se exige
    el valor de las cuatro y no sólo de tres."""
    gate = a.gate_conditions()
    assert gate["active_core"] == a.SUBJECT
    assert gate["status"] == rs.CERTIFIED
    assert gate["failed"] == (), gate["failed"]
    assert gate["measured"]["historical_closure_verifies"] is True
    assert gate["measured"]["active_core_in_lineage"] is True
    assert gate["measured"]["active_core_certified"] is True
    assert gate["measured"]["active_core_recomputes"] is True
    assert gate["ok"] is True


@pytest.mark.real_core_lineage
def test_b2_el_registro_esta_LIGADO_y_su_bloque_de_certificacion_esta_vacio():
    """*[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* El bloque ya no está vacío: el apartado 4 del mandato
    autorizó escribirlo y el integrador lo escribió con la evidencia de la corrida real.

    Lo que esta prueba protege --que el registro esté LIGADO a su entrada del linaje, y que la evidencia se cuente
    pieza por pieza en vez de darse por hecha con una palabra-- queda igual de exigido, y ahora en el extremo
    contrario: las seis piezas, **todas**, y cada una nombrada."""
    subject = a.subject_measured()
    assert subject["record_binding_all_met"] is True, subject["record_binding"]
    assert subject["certification_evidence_met"] == 6, subject["certification_evidence"]
    assert subject["certification_evidence_of"] == 6
    assert all(subject["certification_evidence"].values()), subject["certification_evidence"]
    assert subject["status_in_the_record"] == rs.CERTIFIED
    assert subject["status_now"] == rs.CERTIFIED
    # La nota que explicaba el `CANDIDATE` se conserva, bajo el nombre con que el registro guarda lo superado.
    assert subject["the_reason_field_it_came_from"] == "note_superseded", subject["the_reason_field_it_came_from"]
    assert "CANDIDATE es el estado declarado" in str(subject["the_record_says_why"])


def test_b3_el_cierre_y_los_siete_miembros_anteriores_recomputan_desde_el_arbol_vivo():
    """La tercera de las cuatro cosas que la quinta dijo que certificar exigió, medida sobre la etapa viva."""
    rebuilt = a.ancestors_recompute()
    assert rebuilt["all"] is True, rebuilt
    assert rebuilt["historical_closure"] is True
    for number in range(1, 8):
        assert rebuilt[f"PHASE2_AMENDMENT_{number}"] is True, number


def test_b4_la_primera_enmienda_recomputa_pero_por_otro_nombre_y_eso_TENIA_consecuencia():
    """*[2026-12-31, integración]* Esta prueba medía un **defecto**: la primera enmienda recomputaba sólo por el
    nombre secundario, así que una reconstrucción histórica declarada no podía abrir una concesión ligada a ella, y
    `offered` daba 7 de 8 con la primera ausente. **`TD-1901` está cerrada**: `rebuilt_predecessors()` acepta ahora la
    segunda forma declarada, `amendment_N_verifies`, que pide MÁS que la primaria --recomputo, reversión probada byte
    a byte y que el digesto medido sea el de la entrada del linaje--, de modo que las ocho se ofrecen.

    Así que esta prueba se **invierte**, no se borra, y queda más estricta que antes: la forma primaria sigue sin
    existir (eso no cambió y se sigue exigiendo), la secundaria sigue recomputando, y lo que antes era una ausencia
    medida es ahora una cobertura completa y exigida. El nombre guarda el pasado en imperfecto: TENÍA consecuencia.
    """
    import importlib
    stage = importlib.import_module(a.subject_entry().reversal)
    assert not hasattr(stage, "amendment_1_digest_now"), "la forma primaria sigue sin existir: eso no se reparó"
    assert stage.amendment_1_verifies()["digest_recomputes"] is True
    offered = a.offered_to_a_historical_reconstruction()
    assert offered["missing"] == (), offered          # antes: ("PHASE2_AMENDMENT_1",)
    assert len(offered["offered"]) == offered["of"] == 8, offered
    assert "PHASE2_AMENDMENT_1" in offered["offered"], offered


# == C · el precedente, leído de los dos registros certificados ===================================================

def test_c1_los_dos_precedentes_traen_la_misma_forma_de_evidencia():
    shape = a.precedent_shape()
    assert sorted(shape) == sorted(a.PRECEDENTS)
    for name, item in shape.items():
        assert item["status"] == rs.CERTIFIED, name
        assert len(str(item["candidate_head"])) == 40, name
        assert item["full_suite"]["failures"] == 0 and item["full_suite"]["errors"] == 0, name
        assert item["full_suite"]["tests"] > 0 and item["full_suite"]["valid"] is True, name
        assert item["manifest"]["missing"] == 0 and item["manifest"]["unexpected"] == 0, name
        assert item["regressions"] == {"active": 56, "failed": 0, "passed": 56, "retired": 10}, name
        assert item["focused_evidence_first"] is True, name


def test_c2_la_quinta_dejo_escrito_que_exigio_certificar_y_son_cuatro_cosas():
    required = a.precedent_shape()["PHASE2_AMENDMENT_5"]["what_certifying_required"]
    assert len(required) == 4, required
    assert any("immutable candidate" in item and "0 failures" in item for item in required)
    assert any("regression" in item for item in required)
    assert any("recomputing" in item for item in required)
    assert any("omission by configuration" in item for item in required)


def test_c3_ninguno_de_los_dos_precedentes_pidio_una_firma_humana():
    """Importa decirlo: la certificación es TÉCNICA. Ninguna de las cuatro cosas que la quinta enumeró la pide, y
    ninguna de las diez condiciones del linaje tampoco. Lo que sí es humano queda nombrado en el informe, aparte."""
    required = " ".join(a.precedent_shape()["PHASE2_AMENDMENT_5"]["what_certifying_required"]).lower()
    for human in ("faculty", "docente", "signature", "firma", "review", "approval"):
        assert human not in required, human
    conditions = " ".join(a.record_binding_conditions() + a.evidence_conditions()).lower()
    for human in ("faculty", "docente", "signature", "firma", "approved"):
        assert human not in conditions, human


# == D · el predicado de la evidencia muerde en las dos direcciones ===============================================

def test_d1_con_la_certificacion_completa_dice_certified_y_sin_cualquier_pieza_no():
    bites = a.evidence_predicate_bites()
    assert bites["answers"]["complete"] == rs.CERTIFIED
    assert bites["the_word_alone_is_not_enough"] is True, bites["answers"]
    assert len(bites["answers"]) == 11


@pytest.mark.real_core_lineage
def test_d2_el_predicado_no_toco_el_registro_real():
    """La medición de D1 pasa un registro sintético EN MEMORIA. El del disco sigue diciendo CANDIDATE."""
    before = json.loads((ROOT / a.subject_entry().record).read_text(encoding="utf-8"))
    a.evidence_predicate_bites()
    after = json.loads((ROOT / a.subject_entry().record).read_text(encoding="utf-8"))
    # *[2027-01-01, `TD-2550`: **INVERTIDA**.]* El registro del disco ya no dice `CANDIDATE`, porque el apartado 4
    # del mandato autorizó certificarlo. Lo que esta prueba protege --que pasar un registro SINTÉTICO en memoria no
    # toque el del disco-- queda más estricto: antes se apoyaba en que el estado siguiera siendo el de antes, y
    # ahora se comparan los bytes del registro antes y después de la medición, sea cual sea su estado.
    assert after == before, "la medición tocó el registro real"
    assert ev.successor_status(a.subject_entry()) == rs.CERTIFIED
    assert after["certification"]["status"] == rs.CERTIFIED


@pytest.mark.real_core_lineage
def test_d3_el_codigo_NO_exige_una_predecesora_certificada_aunque_el_registro_lo_declare():
    """Medido, no leído: con la certificación completa el código dice CERTIFIED mientras la sexta y la séptima siguen
    CANDIDATE. Que no se haga es entonces una decisión, no una consecuencia (`TD-1900`)."""
    rule = a.predecessor_rule()
    assert rule["with_a_complete_certification_the_code_says"] == rs.CERTIFIED
    assert rule["the_code_requires_a_certified_predecessor"] is False
    assert rule["predecessors_still_candidate"] == ("PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7")
    # *[2027-01-01, `TD-2550`: **INVERTIDA** en una aserción.]* La nota que declaraba que la octava «no puede
    # certificarse antes» que su predecesora pasó a `note_superseded` al escribirse la certificación, y el registro
    # declara ahora lo contrario: que la sexta y la séptima siguen CANDIDATE y NO se marcan retrospectivamente. Lo
    # que se midió --que el código no lo exige, y que por tanto no hacerlo fue una decisión-- se confirmó haciéndola.
    assert rule["the_record_declares_it_anyway"] is True, "la declaración anterior se conserva en el registro"
    assert rule["the_record_now_states_predecessors_remain_candidate"] is True, rule
    assert rule["and_that_they_are_not_marked_retrospectively"] is True, rule


# == E · la cola larga: 17, en tres clases, y todas bloquean ======================================================

def test_e1_son_veintiuna_y_suman_13_mas_3_mas_1_mas_4():
    """La lectura de 17 es la de `d20bc296`. La corrida completada más reciente, sobre el PADRE de esta base, da 21."""
    assert len(a.LONG_TAIL) == 21
    by_class = a.long_tail_by_class()
    assert len(by_class[a.NEGATIVE_CONTROL]) == 13
    assert len(by_class[a.STALE_SEALED_RECORD]) == 3
    assert len(by_class[a.DEPLOYMENT_DIVERGENCE]) == 1
    assert len(by_class[a.STALE_GENERATED_DOCUMENT]) == 3
    assert len(by_class[a.AGED_PIN]) == 1
    assert sum(len(nodes) for nodes in by_class.values()) == 21
    assert a.LAST_RUN_MEASURED["failures"] == 17 and a.NEWER_RUN_MEASURED["failures"] == 21


def test_e2_los_trece_controles_negativos_pasan_sin_la_vista_previa_y_fallan_con_ella():
    controls = [item for item in a.LONG_TAIL if item["class"] == a.NEGATIVE_CONTROL]
    assert len(controls) == 13
    assert all(item["without_preview"] == "PASSED" for item in controls), controls
    assert all(item["with_preview"] == "FAILED" for item in controls), controls


def test_e3_las_otras_ocho_NO_son_controles_negativos_y_cada_una_lo_es_de_otra_forma():
    others = {item["node"].split("::")[0]: item for item in a.LONG_TAIL
              if item["class"] != a.NEGATIVE_CONTROL}
    assert len(others) == 6
    assert others["test_phase3_tone_review_records.py"]["without_preview"] == "SKIPPED"
    assert others["test_phase3_tone_titration.py"]["without_preview"] == "ERROR"
    assert others["test_deployment_runbook.py"]["without_preview"] == "FAILED"
    for name in ("test_phase5_routing_priority.py", "test_integration_cost.py", "test_phase4_pressure_view.py"):
        assert others[name]["without_preview"] == "FAILED", name
        assert others[name]["pre_existing_at_the_base"] is True, name


def test_e4_todas_bloquean_y_deseleccionar_no_es_una_salida():
    block = a.blocking()
    assert block["every_failure_blocks"] is True
    assert block["how_many_block"] == 21
    assert block["deselecting_is_not_an_option"] == ("not faltan",)
    assert any("fallas" in part for part in block["why_the_run"])
    assert any("failures" in part for part in block["why_the_record"])


def test_e5_el_reparto_de_las_veintiuna_suma_exacto():
    answer = a.the_answer()["of_those_failures"]
    assert answer["how_many"] == 21
    assert answer["a_run_can_close"] == 9
    assert answer["a_human_decision_has_to_close"] == 4
    assert answer["need_more_than_the_marker_a_reversible_repair"] == 4
    assert answer["repaired_here_by_regenerating_a_generated_document"] == 3
    assert answer["needs_the_line_that_wrote_the_pin"] == 1
    assert sum(value for key, value in answer.items() if key != "how_many") == 21


# == F · la sonda de la marca: lo que la adaptación declarada arregla y lo que no ==================================

def test_f1_la_sonda_falla_cerrado_y_hay_que_pedirla_dos_veces(monkeypatch):
    monkeypatch.delenv(probe.PROBE_FLAG, raising=False)
    monkeypatch.delenv(probe.PREVIEW_FLAG, raising=False)
    assert probe.wanted() == () and probe.active() is False
    monkeypatch.setenv(probe.PROBE_FLAG, "a.py::b, c.py::d")
    assert probe.wanted() == ("a.py::b", "c.py::d")
    assert probe.active() is False, "sin la vista previa la sonda se niega"
    assert "REFUSED" in probe._banner()
    monkeypatch.setenv(probe.PREVIEW_FLAG, a.SUBJECT)
    assert probe.active() is True and "ACTIVE" in probe._banner()


def test_f2_la_sonda_solo_anade_la_marca_y_nunca_quita_ninguna():
    """Por AST: el único efecto sobre un item es `add_marker`. Una sonda que pudiera quitar marcas sería una
    compuerta aflojada, no una medición."""
    import ast
    tree = ast.parse((ROOT / "test_eighth_marker_probe.py").read_text(encoding="utf-8"))
    hook = next(node for node in ast.walk(tree)
                if isinstance(node, ast.FunctionDef) and node.name == "pytest_collection_modifyitems")
    calls = {node.func.attr for node in ast.walk(hook)
             if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)}
    assert calls == {"add_marker"}, calls
    assert "real_core_lineage" in ast.get_source_segment(
        (ROOT / "test_eighth_marker_probe.py").read_text(encoding="utf-8"), hook)


def test_f3_la_sonda_no_la_carga_nadie_por_omision():
    conftest = (ROOT / "conftest.py").read_text(encoding="utf-8")
    assert "test_eighth_marker_probe" not in conftest
    for name in ("pytest.ini", "setup.cfg", "pyproject.toml", "tox.ini"):
        path = ROOT / name
        if path.exists():
            assert "test_eighth_marker_probe" not in path.read_text(encoding="utf-8"), name


def test_f4_la_marca_arregla_nueve_de_trece_y_cada_residual_tiene_su_causa_medida():
    measured = a.marker_probe()
    assert measured["with_the_preview_and_the_marker_one_file_per_process"] == {"passed": 9, "failed": 4, "of": 13}
    assert measured["with_the_preview_and_the_marker_alone_in_its_process"] == {"passed": 12, "failed": 1, "of": 13}
    assert len(measured["residuals"]) == 4
    assert measured["every_residual_has_a_measured_cause"] is True
    assert all(measured["residual_cause"][node] for node in measured["residuals"])


def test_f5_la_granularidad_que_vale_es_un_archivo_por_proceso_y_eso_es_del_verificador():
    """No es una elección del informe: el verificador corre un proceso de pytest por archivo."""
    import ast
    text = (ROOT / a.VERIFIER).read_text(encoding="utf-8")
    tree = ast.parse(text)
    runner = next(node for node in ast.walk(tree)
                  if isinstance(node, ast.FunctionDef) and node.name == "ejecutar_archivo")
    segment = ast.get_source_segment(text, runner) or ""
    assert "subprocess" in segment and "-m" in segment and "pytest" in segment
    assert "un archivo por proceso" in a.marker_probe()["the_granularity_is_not_a_choice"]


# == G · los registros sellados que envejecieron, medidos por el propio contrato ===================================

def test_g1_el_codigo_que_los_regeneraria_NO_es_el_que_los_genero():
    """`same_generating_code` es False en los dos, y el contrato dice en su propia docstring que sólo entonces puede
    compararse una regeneración con el registro. El contenido medido es correcto; lo que envejeció es el registro."""
    stale = a.stale_records_measured()
    assert len(stale) == 2
    for name, item in stale.items():
        assert item["same_generating_code"] is False, name
        assert "clinical_core" in item["parts_that_differ"], name
        assert item["pins_a_lineage_member"] == "PHASE2_AMENDMENT_3", name
        assert item["the_live_core"] == a.subject_entry().digest, name


def test_g2_los_dos_registros_siguen_intactos_y_el_indice_no_tiene_problemas():
    """Medirlos no los toca: `docs/revision/` sólo crece."""
    index = hr.load_index(ROOT)
    for name, _module in a.STALE_RECORDS:
        assert name in index["records"], name
        assert hr.file_sha256(ROOT / "docs" / "revision" / name) == index["records"][name]["file_sha256"], name
    assert hr.index_problems(ROOT) == []


# == H · lo que este informe NO hace ==============================================================================

@pytest.mark.real_core_lineage
def test_h1_nada_de_esto_promueve_ningun_miembro_del_linaje():
    """*[2027-01-01, `TD-2550`: **INVERTIDA** para la octava, intacta para las demás.]* Lo que esta prueba protegía
    --que MEDIR los requisitos no promueve-- sigue protegido y es más fuerte que antes: lo que promovió a la octava
    fue una **promoción explícita**, con su corrida y su bloque de certificación, y nada más. Se exige por tanto que
    el estado de cada miembro sea exactamente el que su propio registro declara, que la sexta y la séptima sigan
    `CANDIDATE` --la prohibición literal del mandato-- y que la autoridad en tiempo de ejecución siga apagada.
    """
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    for version in rs.CORE_LINEAGE:
        status = rs.CERTIFIED if ev._is_the_historical_root(version) else ev.successor_status(version)
        if version.version_id in ("PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7"):
            assert status == rs.CANDIDATE, version.version_id
        else:
            assert status == rs.CERTIFIED, version.version_id
    # El estado viene del registro de cada miembro y de ninguna otra parte: medir no lo escribe.
    for name in ("PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7"):
        other = json.loads((ROOT / "docs" / "revision" / f"{name}.json").read_text(encoding="utf-8"))
        assert (other.get("certification") or {}).get("status") == rs.CANDIDATE, name
    assert ev.core_lineage_ok() is True


def test_h2_este_modulo_no_escribe_en_el_nucleo_ni_en_ningun_registro_del_linaje():
    import ast
    for name in ("test_eighth_certification_requirements_analysis.py", "test_eighth_marker_probe.py",
                 "test_eighth_certification_requirements.py"):
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                assert node.func.attr not in ("write_text", "write_bytes", "unlink", "rmtree"), name
    source = (ROOT / "test_eighth_certification_requirements_analysis.py").read_text(encoding="utf-8")
    assert "PHASE2_AMENDMENT_8.json" not in source.split("def write_record")[-1]
    # *[2026-12-31, integración]* El registro ganó un SUCESOR, así que fijar el nombre exacto dejaría de valer. Lo
    # que esta guarda protege --que el módulo no escriba en el núcleo ni en un registro del linaje-- se conserva, y
    # queda más estricta: la ruta tiene que vivir en `docs/revision/`, llamarse como este registro o un sucesor suyo,
    # y el propio contrato de registros tiene que negar que ese nombre sea de linaje.
    import historical_records as _hr
    assert a.RECORD_PATH.parent.name == "revision" and a.RECORD_PATH.parent.parent.name == "docs", a.RECORD_PATH
    assert a.RECORD_PATH.name.startswith("PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS"), a.RECORD_PATH.name
    assert a.RECORD_PATH.name.endswith(".json"), a.RECORD_PATH.name
    assert not _hr.is_lineage_record_name(a.RECORD_PATH.name), a.RECORD_PATH.name
    # *[2026-12-31, integración]* Esta guarda fijaba el nombre del PRIMER registro como antecesor, y al sellarse el
    # segundo sucesor el antecesor pasó a ser el primero de los sucesores. Lo que hay que proteger no es un nombre
    # suelto: es que **la cadena entera siga en disco**, que es lo que el contrato pide. Así queda más estricta, no
    # menos, porque ahora se exige cada eslabón y que ninguno sea el mismo archivo que otro.
    # *[2027-01-01, `TD-2550`]* La cadena creció a cuatro con el tercer sucesor, y se lee de `CHAIN_PATHS` en vez de
    # armarse aquí, para que un eslabón nuevo no pueda quedarse fuera de esta guarda sin que se vea.
    cadena = a.CHAIN_PATHS
    assert a.FIRST_RECORD_PATH.name == "PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS.json"
    assert len(cadena) == len(a.CHAIN_IDS) == 4, cadena
    assert len({p.name for p in cadena}) == len(cadena), cadena
    assert len(set(a.CHAIN_IDS)) == len(a.CHAIN_IDS), a.CHAIN_IDS
    assert cadena[-1] == a.RECORD_PATH and cadena[-2] == a.ANCESTOR_RECORD_PATH
    for eslabon in cadena[:-1]:
        assert eslabon.exists(), f"el antecesor {eslabon.name} se conserva byte a byte"
    assert a.RECORD_PATH not in cadena[:-1]


def test_h3_la_respuesta_no_declara_cumplido_nada_que_exija_una_firma_humana():
    answer = a.the_answer()
    assert "firma humana" in " ".join(answer["what_is_NOT_missing"])
    assert set(answer["the_human_decisions_named"]) == {"TD-1064 / TD-1059", "TD-1065"}
    assert answer["the_only_number_that_is_not_there_yet"]["failures"] == 17
    assert answer["the_only_number_that_is_not_there_yet"]["the_newer_completed_run_gives"] == 21


# == I · el registro sellado ======================================================================================

def _stored() -> dict:
    return json.loads(a.RECORD_PATH.read_text(encoding="utf-8"))


def test_i1_el_registro_esta_sellado_y_no_tiene_problemas():
    stored = _stored()
    assert hr.record_problems(stored) == []
    assert stored["provenance"]["record_id"] == a.RECORD_ID
    # *[2027-01-01, `TD-2550`: **INVERTIDA**.]* El sujeto de esta medición cambió de estado, que es justo la razón
    # de que el registro tenga un sucesor y no una corrección. Lo que la prueba protege --que el registro diga el
    # estado del sujeto y que declare que no promueve nada-- no cambia.
    assert stored["subject_status_now"] == rs.CERTIFIED
    assert stored["nothing_here_promotes_anything"] is True


def test_i2_el_registro_esta_indexado_y_el_indice_recompone():
    index = hr.load_index(ROOT)
    entry = index["records"].get(a.RECORD_PATH.name)
    assert entry is not None, "el registro tiene que estar en el índice"
    assert entry["class"] == hr.VERSIONED
    assert entry["file_sha256"] == hr.file_sha256(a.RECORD_PATH)
    assert entry["record_digest"] == _stored()["record_digest"]
    assert hr.index_problems(ROOT) == []


@pytest.mark.real_core_lineage
def test_i3_el_registro_se_regenera_identico_con_el_mismo_codigo():
    stored = _stored()
    assert hr.same_generating_code(stored, a.generating_code()) is True
    rebuilt = a.build()
    assert rebuilt["record_digest"] == stored["record_digest"], "el contenido medido tiene que reproducir"


# == J · la carrera de los censos, hallada al verificar esta línea =================================================

def test_j1_ningun_control_positivo_escribe_un_py_roto_en_la_raiz_que_los_censos_recorren():
    """Los hechos del verificador son estáticos y se leen del código: corre varios archivos a la vez sobre el mismo
    checkout y el nivel 3 pide cuatro. Lo que `TD-1904` midió es que, con eso, un `.py` roto en la raíz pone roja a
    cualquiera de los censos que pase por allí.

    *[`TD-2250`, 2026-12-31: la carrera se reprodujo y se cerró.]* Esta línea pasó de describirla a exigir que no
    esté: ninguna función de prueba de `test_tree_syntax_sweep` escribe en la raíz un literal que no compile, la
    detección del archivo roto se mide sobre un espejo del alcance real, y la reparación lleva su propia guarda.
    """
    race = a.tree_probe_race()
    assert race["the_verifier_runs_several_files_at_once_on_the_same_checkout"] is True
    assert race["the_level_3_job_asks_for_four"] is True
    assert race["census_files_that_walk_the_tree"] >= 50
    assert race["no_test_writes_bytes_that_do_not_compile_into_the_root"] is True, \
        "un control positivo volvio a escribir bytes rotos en el checkout que cuatro obreros comparten"
    assert race["the_probe_written_into_the_root_compiles"] is True
    assert race["a_probe_is_still_written_into_the_repository_root"] is True, \
        "la mitad del control que necesita la raiz de verdad no se puede perder: solo sus bytes dejaron de romperse"
    assert race["the_broken_file_is_measured_on_a_mirror_of_the_real_scope"] is True
    assert race["the_repair_has_its_own_guard"] is True
    assert race["closed_by"] == "TD-2250"


def test_j2_los_censos_se_derivan_de_los_patrones_que_el_verificador_declara():
    files = a.census_files()
    assert "test_tree_syntax_sweep.py" in files and "test_shadow_core_isolation.py" in files
    assert len(files) == len(set(files))
    assert all(name.startswith("test_") and name.endswith(".py") for name in files)
    assert "test_eighth_certification_requirements_analysis.py" not in files, \
        "este arnés no recorre el árbol de módulos: no es un censo"


# == K · los tres documentos generados que envejecieron, regenerados aquí =========================================

def test_k1_los_dos_documentos_generados_son_byte_a_byte_los_que_sus_funciones_producen():
    """Se regeneraron en esta rama con su propia función, que es el remedio que las propias pruebas nombran."""
    import test_routing_priority as priority
    import test_integration_cost_analysis as cost
    assert (ROOT / priority.DOCUMENT).read_text(encoding="utf-8") == priority.render_all()
    assert (ROOT / cost.DOCUMENT).read_text(encoding="utf-8") == cost.render_all(ROOT)


def test_k2_las_cuatro_de_mas_fallan_tambien_sin_la_vista_previa_y_son_previas():
    """No son controles negativos y no son de esta línea: se comprobaron idénticas sobre un árbol limpio en la base."""
    extras = [item for item in a.LONG_TAIL
              if item["class"] in (a.STALE_GENERATED_DOCUMENT, a.AGED_PIN)]
    assert len(extras) == 4
    assert all(item["without_preview"] == "FAILED" for item in extras), extras
    assert all(item["with_preview"] == "FAILED" for item in extras), extras
    assert all(item["pre_existing_at_the_base"] is True for item in extras), extras
    assert a.NEWER_RUN_MEASURED["verified_on_a_clean_base_tree"] == "7acd9ec7"
    assert a.NEWER_RUN_MEASURED["all_four_fail_without_the_preview_too"] is True
