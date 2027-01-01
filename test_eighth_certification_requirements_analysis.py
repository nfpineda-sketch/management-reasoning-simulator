"""P14-08: QUÉ EXIGE certificar un miembro del linaje, leído del código, y cuánto de eso cumple el árbol de hoy.

POR QUÉ EXISTE. Mientras `PHASE2_AMENDMENT_8` sea `CANDIDATE`, la compuerta de linaje falla en su condición
`active_core_certified`, la sala del residente queda sin observables por razón estructural y ninguna transferencia de
autoridad autorizada puede darse. La pregunta que destraba el resto no es «¿cuándo llega la certificación a cero
fallas?» sino **«¿qué exigen exactamente los requisitos, y cuáles cumple ya el árbol?»**. Este módulo la contesta
midiendo, y **no promueve nada**: no cambia el estado de ningún miembro, no edita ningún `docs/revision/
PHASE2_AMENDMENT_*.json` y no despacha ninguna corrida.

CÓMO SE LEEN LOS REQUISITOS. No de la memoria de nadie y no de una lista escrita a mano:

  * los del **registro** y los de la **evidencia** se extraen por AST de `runtime_shadow_evidence.successor_status` y
    `_carries_its_evidence`, que son las dos funciones que deciden si un miembro cuenta como `CERTIFIED`;
  * los de la **compuerta** se leen llamando a `core_lineage_verdict()`, que informa sus cuatro condiciones;
  * los de la **corrida** se extraen por AST de la expresión `informe["ok"]` del verificador
    (`.claude/skills/verificar-y-entregar/scripts/verificacion.py`), que es quien decide si una certificación integral
    está completa;
  * la **forma de la evidencia** se lee de los dos precedentes completos: los registros de la cuarta (2026-12-20) y la
    quinta (2026-12-22), que son los únicos sucesores certificados con su corrida escrita.

Si una de esas funciones cambia de condiciones, la lista cambia con ella y las pruebas lo dicen: ése es el punto de
leerlas en vez de copiarlas.

LO QUE ESTE MÓDULO NO HACE. No promueve la séptima ni la octava, no afloja ninguna guarda, no toca `clinical_core/`,
el lector, los baselines, las concesiones ni las instantáneas, no declara cumplido ningún requisito que exija una
firma humana, y no escribe nada fuera de su propio registro sellado.

*[2027-01-01, `TD-2550`]* **El primer párrafo describe el árbol de entonces.** La pregunta que este módulo planteó se
contestó: el apartado 4 del mandato del 2026-12-31 autorizó la certificación técnica de la octava enmienda, que salió
verde (corrida `53053992665` sobre el candidato `27cb445e`), y el integrador escribió su bloque `certification`. Hoy
la compuerta de linaje **no falla en ninguna** de sus cuatro condiciones. Este módulo sigue midiendo lo mismo y sigue
sin promover nada; lo que cambió es el estado del sujeto, y por eso su registro sellado ganó un **tercer sucesor** en
vez de regenerarse. La sexta y la séptima siguen `CANDIDATE`: el apartado 4 resolvió expresamente certificar la
octava **sin** exigir sus certificaciones y **sin** marcarlas retrospectivamente (`TD-1900`).
"""
from __future__ import annotations

import ast
import json
import pathlib
from typing import Any

import historical_records as hr
import runtime_shadow as rs
import runtime_shadow_evidence as ev

ROOT = pathlib.Path(__file__).resolve().parent
#: *[2026-12-31, integración]* La primera representación se selló sobre una base que todavía no tenía los dos
#: campos respiratorios, así que al integrarse en la cabeza de la línea su `generating_code` dejó de coincidir
#: en una pieza: `runtime_shadow.py`. Lo medido **no cambió** —el veredicto de la compuerta sigue dando las
#: mismas cuatro condiciones, con `active_core_certified` como la única que falla—, así que esto no es una
#: corrección sino una **sucesión**: la primera queda donde está, byte a byte, y el sucesor la nombra.
FIRST_RECORD_PATH = ROOT / "docs" / "revision" / "PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS.json"
#: *[2026-12-31, integración]* **Segundo** sucesor. La línea de registros sucesores lo midió y me lo dejó dicho:
#: su reparación de la carrera cambió `tree_probe_race()`, que vive dentro de `measured()`, y la línea de la corrida
#: limpia CERRÓ cuatro de las fallas que este registro cuenta. Las dos cosas envejecen la medición a la vez. El
#: antecesor y su propio antecesor siguen donde están, byte por byte, y la cadena se declara entera en `supersedes`.
#: *[2027-01-01, `TD-2550`]* **Tercer** sucesor. El apartado 4 del mandato autorizó certificar la octava y el
#: integrador escribió su bloque `certification`, así que el SUJETO de esta medición cambió de estado: el registro
#: anterior midió los requisitos con la octava `CANDIDATE` y éste los mide con la octava `CERTIFIED`. Es el caso
#: exacto que el contrato llama sucesión y no corrección: los tres antecesores siguen donde están, byte por byte, y
#: la cadena entera se declara en `supersedes`. El código generador también cambió, que por sí solo ya lo exigiría.
RECORD_PATH = ROOT / "docs" / "revision" / "PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS_SUCCESSOR_3.json"
#: El sucesor lleva su propio identificador: dos representaciones con el mismo id no se distinguirían en el índice.
#: `ANCESTOR_*` nombra siempre al antecesor DIRECTO, que con el tercer sucesor es el segundo; el primero y el
#: segundo sucesor se conservan en `CHAIN_PATHS`, que es la cadena entera y la que las pruebas recorren.
ANCESTOR_RECORD_PATH = ROOT / "docs" / "revision" / "PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS_SUCCESSOR_2.json"
SECOND_RECORD_PATH = ROOT / "docs" / "revision" / "PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS_SUCCESSOR_1.json"
ANCESTOR_RECORD_ID = "EIGHTH_CERTIFICATION_REQUIREMENTS_MEASURED_V3"
SECOND_RECORD_ID = "EIGHTH_CERTIFICATION_REQUIREMENTS_MEASURED_V2"
FIRST_RECORD_ID = "EIGHTH_CERTIFICATION_REQUIREMENTS_MEASURED_V1"
RECORD_ID = "EIGHTH_CERTIFICATION_REQUIREMENTS_MEASURED_V4"
#: La cadena entera, de la primera representación a la viva. Ningún eslabón se regenera ni se borra.
CHAIN_PATHS = (FIRST_RECORD_PATH, SECOND_RECORD_PATH, ANCESTOR_RECORD_PATH, RECORD_PATH)
CHAIN_IDS = (FIRST_RECORD_ID, SECOND_RECORD_ID, ANCESTOR_RECORD_ID, RECORD_ID)
DOCUMENT = "docs/PHASE14_EIGHTH_CERTIFICATION_REQUIREMENTS.md"
GENERATED_ON = "2026-12-31"
BRANCH = "phase-14-eighth-requirements"
VERIFIER = pathlib.Path(".claude/skills/verificar-y-entregar/scripts/verificacion.py")

#: El miembro que se mide. No se escribe en ningún sitio: se comprueba que es el último del linaje.
SUBJECT = "PHASE2_AMENDMENT_8"

#: Las dos clases de requisito que importan al decidir qué sigue. Ninguna tercera: o lo cierra una corrida, o lo
#: cierra una persona. «Ya cumplido» no es una clase de requisito, es un estado.
CLOSED_BY_A_RUN = "CLOSED_BY_A_CI_RUN"
CLOSED_BY_A_HUMAN = "CLOSED_BY_A_HUMAN_DECISION"


# == Los requisitos, leídos del código ===========================================================================

def _function_source(module_path: pathlib.Path, name: str) -> tuple:
    """(nodo, texto) de una función del módulo, por AST. No importa el módulo: lee su fuente."""
    text = module_path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return node, text
    raise LookupError(f"{module_path.name} no define {name}")


def _operands(expression: ast.AST, text: str) -> tuple:
    """Los operandos de un `and` encadenado, como texto fuente, aplanando los `and` anidados."""
    if isinstance(expression, ast.BoolOp) and isinstance(expression.op, ast.And):
        out: list = []
        for value in expression.values:
            out.extend(_operands(value, text))
        return tuple(out)
    segment = ast.get_source_segment(text, expression) or ""
    return (" ".join(segment.split()),)


def record_binding_conditions() -> tuple:
    """Las condiciones con que `successor_status` LIGA un registro a su entrada del linaje, por AST."""
    node, text = _function_source(ROOT / "runtime_shadow_evidence.py", "successor_status")
    for statement in ast.walk(node):
        if (isinstance(statement, ast.Assign) and len(statement.targets) == 1
                and isinstance(statement.targets[0], ast.Name) and statement.targets[0].id == "bound"):
            return _operands(statement.value, text)
    raise LookupError("successor_status ya no liga el registro con un `bound = (...)`")


def evidence_conditions() -> tuple:
    """Las condiciones con que `_carries_its_evidence` exige que un `CERTIFIED` traiga su certificación, por AST."""
    node, text = _function_source(ROOT / "runtime_shadow_evidence.py", "_carries_its_evidence")
    for statement in ast.walk(node):
        if isinstance(statement, ast.Return) and statement.value is not None:
            return _operands(statement.value, text)
    raise LookupError("_carries_its_evidence ya no devuelve una conjunción")


def run_conditions() -> dict:
    """Las condiciones con que el verificador declara COMPLETA una certificación integral, por AST.

    Dos expresiones: la del fragmento (`correr`) y la de la conciliación (`consolidar`). Se distinguen porque la
    segunda es la única que habla de `problemas` y de `fragmentos`.
    """
    path = ROOT / VERIFIER
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    found: list = []
    for node in ast.walk(tree):
        if (isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Subscript)
                and isinstance(node.targets[0].value, ast.Name) and node.targets[0].value.id == "informe"
                and isinstance(node.targets[0].slice, ast.Constant) and node.targets[0].slice.value == "ok"
                and isinstance(node.value, ast.Call)):
            found.append(_operands(node.value.args[0], text))
    fragment = [item for item in found if any("candidato_inmutable" in part for part in item)]
    consolidated = [item for item in found if any("problemas" in part for part in item)]
    if not fragment or not consolidated:
        raise LookupError("el verificador ya no decide `informe[\"ok\"]` con esas dos expresiones")
    return {"fragment": fragment[0], "consolidated": consolidated[0]}


def gate_conditions() -> dict:
    """Las cuatro condiciones de la compuerta de linaje, medidas sobre el árbol de HOY."""
    verdict = ev.core_lineage_verdict()
    names = ("historical_closure_verifies", "active_core_in_lineage", "active_core_certified",
             "active_core_recomputes")
    return {"measured": {name: bool(verdict[name]) for name in names},
            "ok": bool(verdict["ok"]), "status": str(verdict["status"]),
            "active_core": verdict["active_core"], "failed": tuple(verdict["failed"]),
            "reason": ev.core_lineage_reason()}


# == El precedente: qué forma tiene la evidencia que hace falta ===================================================

#: Los dos únicos sucesores certificados con su corrida escrita. De ellos se LEE la forma, no se inventa.
PRECEDENTS = ("PHASE2_AMENDMENT_4", "PHASE2_AMENDMENT_5")


def _record(name: str) -> dict:
    return json.loads((ROOT / "docs" / "revision" / f"{name}.json").read_text(encoding="utf-8"))


def precedent_shape() -> dict:
    """Qué campos trae la certificación de cada precedente, y qué dijo cada uno que certificar exigió."""
    out: dict = {}
    for name in PRECEDENTS:
        certification = dict(_record(name).get("certification") or {})
        suite = dict(certification.get("full_suite") or {})
        out[name] = {
            "status": certification.get("status"),
            "blocks": tuple(sorted(certification)),
            "candidate_head": certification.get("candidate_head"),
            "full_suite": {key: suite.get(key) for key in ("tests", "failures", "errors", "files", "valid",
                                                           "candidate_unchanged", "ci_run", "skipped")},
            "manifest": dict(suite.get("manifest") or {}),
            "regressions": dict(certification.get("regressions") or {}),
            "earlier_runs": len(certification.get("earlier_runs") or ()),
            "focused_evidence_first": "focused_evidence_before_the_suite" in certification,
            "what_certifying_required": tuple(_record(name).get("certification", {}).get(
                "what_certifying_required") or ()),
        }
    return out


# == El sujeto: el registro de la octava, medido ==================================================================

def subject_entry():
    entry = next((version for version in rs.CORE_LINEAGE if version.version_id == SUBJECT), None)
    if entry is None or entry is not rs.CORE_LINEAGE[-1]:
        raise LookupError(f"{SUBJECT} ya no es el último miembro del linaje")
    return entry


def subject_record() -> dict:
    return json.loads((ROOT / subject_entry().record).read_text(encoding="utf-8"))


def subject_measured() -> dict:
    """Cada requisito del registro y de la evidencia, medido contra el registro REAL de la octava."""
    entry, record = subject_entry(), subject_record()
    closure = dict(record.get("historical_closure") or {})
    certification = dict(record.get("certification") or {})
    suite = dict(certification.get("full_suite") or {})
    regressions = dict(certification.get("regressions") or {})
    head = certification.get("candidate_head")
    binding = {
        "the record names this amendment": record.get("amendment") == entry.version_id,
        "the record names this digest": dict(record.get("amended") or {}).get("core_digest") == entry.digest,
        "the record names the Phase-2 closure digest": closure.get("phase2_digest") == rs.PHASE2_DIGEST,
        "the record names the Phase-2 closure head": closure.get("head") == rs.PHASE2_CLOSURE_HEAD,
    }
    evidence = {
        "the certification names this digest": certification.get("certified_core_digest") == entry.digest,
        "the certification names a 40-hex candidate commit": (
            isinstance(head, str) and len(head) == 40 and all(c in "0123456789abcdef" for c in head)),
        "the full suite ran at least one test": (ev._count(suite.get("tests")) or 0) > 0,
        "the full suite had zero failures": ev._count(suite.get("failures")) == 0,
        "the full suite had zero errors": ev._count(suite.get("errors")) == 0,
        "the regressions passed and none failed": ((ev._count(regressions.get("passed")) or 0) > 0
                                                   and ev._count(regressions.get("failed")) == 0),
    }
    return {"version_id": entry.version_id, "digest": entry.digest, "record": entry.record,
            "status_now": ev.successor_status(entry), "status_in_the_record": certification.get("status"),
            "record_binding": binding, "record_binding_all_met": all(binding.values()),
            "certification_evidence": evidence, "certification_evidence_met": sum(evidence.values()),
            "certification_evidence_of": len(evidence),
            # *[2027-01-01, `TD-2550`]* Al escribirse la certificación, la nota que explicaba el estado `CANDIDATE`
            # pasó a `note_superseded`, que es como este repositorio conserva una declaración que dejó de valer sin
            # reescribirla. Se leen las dos, y la que haya se declara por su nombre: una medición que sólo mirara
            # `note` diría «el registro no dice nada» justo cuando el registro dice más que antes.
            "the_record_says_why": certification.get("note") or certification.get("note_superseded"),
            "the_reason_field_it_came_from": ("note" if certification.get("note") is not None
                                              else "note_superseded" if certification.get("note_superseded") is not None
                                              else None)}


def ancestors_recompute() -> dict:
    """Si el cierre y cada miembro anterior se reconstruyen desde el árbol vivo a través de esta etapa.

    Es la tercera de las cuatro cosas que la quinta dijo que certificar exigió, y se mide llamando a la propia etapa.
    """
    import importlib
    entry = subject_entry()
    stage = importlib.import_module(entry.reversal)
    standing = stage.historical_closure_verifies()
    out = {"historical_closure": bool(standing["reversal_proven"] and standing["common_untouched"]
                                     and standing["closure_digest_recomputes"]
                                     and stage.historical_closure_digest_now() == rs.PHASE2_DIGEST)}
    for version in rs.CORE_LINEAGE[1:-1]:
        number = version.version_id.rsplit("_", 1)[-1]
        digest_now = getattr(stage, f"amendment_{number}_digest_now", None)
        verifies = getattr(stage, f"amendment_{number}_verifies", None)
        if callable(digest_now):
            out[version.version_id] = digest_now() == version.digest
        elif callable(verifies):          # la primera se comprueba por `amendment_1_verifies`, no por un digesto suelto
            out[version.version_id] = bool(verifies().get("digest_recomputes"))
        else:
            out[version.version_id] = False
    out["all"] = all(value for key, value in out.items() if key != "all")
    return out


def offered_to_a_historical_reconstruction() -> dict:
    """Qué ancestros ofrecería `rebuilt_predecessors()` si la octava estuviera certificada, y cuáles NO.

    Se mide bajo la vista previa que el propio repositorio define, porque sin ella el veredicto no es `ok` y la
    función devuelve `()` por diseño. Es una medición, no una promoción.
    """
    real = ev.successor_status
    try:
        ev.successor_status = (lambda version, _r=real: rs.CERTIFIED
                               if version.version_id == SUBJECT and _r(version) == rs.CANDIDATE else _r(version))
        offered = tuple(item["version_id"] for item in ev.rebuilt_predecessors())
    finally:
        ev.successor_status = real
    every = tuple(version.version_id for version in rs.CORE_LINEAGE[:-1])
    return {"offered": offered, "missing": tuple(sorted(set(every) - set(offered))),
             "of": len(every),
             "why": ("`rebuilds_of` deriva el nombre de la recomputación de cada ancestro (`amendment_N_digest_now`) "
                     "y `rebuilt_predecessors` sólo ofrece el que la etapa viva implementa con ese nombre")}


def stands_on_declared() -> dict:
    """Lo que cada etapa viva DECLARA que la sostiene, contra lo que el linaje fija. Declarativo, no de reconstrucción."""
    import importlib
    by_id = {version.version_id: version.digest for version in rs.CORE_LINEAGE}
    out: dict = {}
    for version in rs.CORE_LINEAGE[1:]:
        try:
            declared = dict(importlib.import_module(version.reversal).statement().get("stands_on") or {})
        except Exception:
            out[version.version_id] = {"readable": False}
            continue
        wrong = {name: value for name, value in declared.items() if by_id.get(name) != value}
        out[version.version_id] = {"readable": True, "declared": len(declared), "wrong": tuple(sorted(wrong)),
                                   "absent": tuple(sorted(set(list(by_id)[:list(by_id).index(version.version_id)])
                                                          - set(declared)))}
    return out


# == La cola larga: las 17 fallas de la última certificación leída, medidas en las dos direcciones ================
#
# La corrida leída es la 52964842784 sobre el candidato `d20bc296`: 21 645 pruebas, **17 fallas**, 0 errores,
# manifiesto cerrado (21 370 esperadas = 21 370 vistas, 0 faltan, 0 duplicadas, 0 inesperadas), `candidato_inmutable`
# verdadero en los cuatro fragmentos, `omitidas_por_configuracion` 0 en los cuatro, 0 obreros caídos y `problemas: []`
# en la conciliación. Las 17 se midieron aquí, en este árbol, en las DOS direcciones, un archivo por proceso, que es
# como el verificador las corre.

#: Un control negativo del linaje REAL: afirma que la compuerta rechaza al núcleo activo, así que bajo la vista previa
#: falla por la razón contraria a un defecto. El precedente de las Enmiendas 3, 4 y 5 llama a su arreglo «adaptación
#: declarada de esas pruebas, no una compuerta aflojada», y el mecanismo es la marca `real_core_lineage`.
NEGATIVE_CONTROL = "NEGATIVE_CONTROL_OF_THE_REAL_LINEAGE"
#: Un registro sellado anterior al código que hoy lo regeneraría: el contenido medido es correcto y lo que envejeció
#: es el registro. Cerrarlo exige sellar un registro SUCESOR de un conjunto que una persona docente ya revisó.
STALE_SEALED_RECORD = "SEALED_RECORD_OLDER_THAN_ITS_GENERATING_CODE"
#: La demostración y el desarrollo se separaron. Cerrarlo es un despliegue o una decisión docente sobre qué cabeza
#: describe el runbook.
DEPLOYMENT_DIVERGENCE = "DEMONSTRATION_AND_DEVELOPMENT_HAVE_SEPARATED"
#: Un documento GENERADO que ya no es byte a byte lo que su generador produce. El propio mensaje de la prueba dice el
#: remedio: regenerarlo con su función, nunca a mano. Es mecánico y reversible, y aquí se hizo.
STALE_GENERATED_DOCUMENT = "GENERATED_DOCUMENT_OLDER_THAN_ITS_GENERATOR"
#: Un pin contra un commit base que la medición movió. Cambiar un pin es cambiar lo que una prueba afirma, así que
#: es de la línea que lo escribió.
AGED_PIN = "PIN_AGAINST_A_BASE_COMMIT_THAT_THE_MEASUREMENT_MOVED"

CI_RUN_READ = "52964842784"
CI_CANDIDATE_READ = "d20bc296edac842f9490c2e7d3edca235ad3182b"

LONG_TAIL = (
    {"node": "test_arrival_heart_rate_decomposition.py::test_e1_nada_de_esto_toca_el_nucleo_ni_la_autoridad",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": True, "debt": None},
    {"node": "test_authority_halted_by_candidate_lineage.py::test_a1_la_compuerta_no_concede_y_una_de_las_razones_es_el_linaje_candidato",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": True, "debt": None},
    {"node": "test_authority_halted_by_candidate_lineage.py::test_b1_la_condicion_del_linaje_no_se_arregla_con_configuracion",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": True, "debt": None},
    {"node": "test_authority_halted_by_candidate_lineage.py::test_b2_el_punto_1_es_precondicion_del_punto_2",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": True, "debt": None},
    {"node": "test_candidate_lab.py::test_f4_the_shadow_findings_are_shown_and_never_hidden",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": False, "marker_makes_it_green_alone": False, "debt": "TD-1902"},
    {"node": "test_phase12_gi_matrix.py::test_d1_la_compuerta_de_autoridad_no_se_abre_hoy",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": True, "debt": None},
    {"node": "test_phase12_gi_matrix.py::test_d2_y_lo_unico_que_la_cierra_es_el_linaje",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": True, "debt": None},
    {"node": "test_phase12_gi_matrix.py::test_d4_la_cifra_de_la_sala_sigue_a_la_compuerta_y_no_a_la_concesion",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": False, "marker_makes_it_green_alone": True, "debt": "TD-1902"},
    {"node": "test_phase12_gi_matrix.py::test_h1_el_documento_publicado_es_exactamente_el_generado",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": False, "marker_makes_it_green_alone": True, "debt": "TD-1902"},
    {"node": "test_authority_transfer_itinerary.py::test_b2_ninguna_celda_esta_lista_porque_el_linaje_es_CANDIDATE",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": True, "debt": None},
    {"node": "test_integration_levels.py::test_c3_el_noveno_nivel_separa_certificado_de_registrado",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": True, "debt": None},
    {"node": "test_candidate_failure_classification.py::test_a2_la_compuerta_nombra_su_condicion_fallida_y_no_hay_que_interpretarla",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": True, "debt": None},
    {"node": "test_integration_state_report.py::test_c2_la_certificacion_pendiente_es_la_que_bloquea_la_brecha",
     "without_preview": "PASSED", "with_preview": "FAILED", "class": NEGATIVE_CONTROL,
     "marker_makes_it_green": False, "marker_makes_it_green_alone": True, "debt": "TD-1902"},
    {"node": "test_phase3_tone_review_records.py::test_c3_the_content_regenerated_with_the_certified_calls_equals_the_stored_content_whatever_code_generated_its_provenance",
     "without_preview": "SKIPPED", "with_preview": "FAILED", "class": STALE_SEALED_RECORD,
     "marker_makes_it_green": False, "debt": "TD-1064"},
    {"node": "test_phase3_tone_review_records.py::test_c3b_a_regeneration_is_refused_in_place_a_new_representation_is_a_successor",
     "without_preview": "SKIPPED", "with_preview": "FAILED", "class": STALE_SEALED_RECORD,
     "marker_makes_it_green": False, "debt": "TD-1064"},
    {"node": "test_phase3_tone_titration.py::test_f1_the_same_orders_give_the_same_support_in_every_family_and_nothing_certified_moved",
     "without_preview": "ERROR", "with_preview": "FAILED", "class": STALE_SEALED_RECORD,
     "marker_makes_it_green": False, "debt": "TD-1059"},
    {"node": "test_deployment_runbook.py::test_g1_los_archivos_que_el_runbook_cita_son_identicos_en_las_dos_ramas",
     "without_preview": "FAILED", "with_preview": "FAILED", "class": DEPLOYMENT_DIVERGENCE,
     "marker_makes_it_green": False, "debt": "TD-1065"},
    # Las CUATRO que la lectura de 17 no contenía y que la corrida 52972980227 sobre `aeee4918` --el padre de la base
    # de esta rama-- sí trae: 21 fallas, no 17. Las cuatro fallan TAMBIÉN sin la vista previa y se comprobaron
    # idénticas sobre un árbol limpio en `7acd9ec7`, así que son previas y no de esta línea.
    {"node": "test_phase5_routing_priority.py::test_d1_el_documento_publicado_es_el_que_su_funcion_genera",
     "without_preview": "FAILED", "with_preview": "FAILED", "class": STALE_GENERATED_DOCUMENT,
     "marker_makes_it_green": False, "pre_existing_at_the_base": True, "repaired_here": True, "debt": "TD-1905"},
    {"node": "test_phase5_routing_priority.py::test_d3_la_huella_cubre_lo_que_la_tabla_ensena_y_no_la_version_del_codigo",
     "without_preview": "FAILED", "with_preview": "FAILED", "class": STALE_GENERATED_DOCUMENT,
     "marker_makes_it_green": False, "pre_existing_at_the_base": True, "repaired_here": True, "debt": "TD-1905"},
    {"node": "test_integration_cost.py::test_k1_el_documento_es_byte_por_byte_lo_que_la_medida_produce",
     "without_preview": "FAILED", "with_preview": "FAILED", "class": STALE_GENERATED_DOCUMENT,
     "marker_makes_it_green": False, "pre_existing_at_the_base": True, "repaired_here": True, "debt": "TD-1905"},
    {"node": "test_phase4_pressure_view.py::test_b1_el_lote_es_el_subconjunto_de_menor_riesgo_del_orden_publicado",
     "without_preview": "FAILED", "with_preview": "FAILED", "class": AGED_PIN,
     "marker_makes_it_green": False, "pre_existing_at_the_base": True, "repaired_here": False, "debt": "TD-1905"},
)

#: Cómo se vuelve a medir la cola larga, para que nadie tenga que creerse la tabla. Un archivo por proceso, que es
#: como el verificador corre el nivel 3 (`ejecutar_archivo`), y las dos direcciones.
HOW_IT_WAS_MEASURED = (
    "python3.11 -m pytest -q -p no:cacheprovider -rs <archivo>",
    "MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_8 python3.11 -m pytest -q -p no:cacheprovider "
    "-p test_core_certification_preview <archivo>",
    "MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_8 MRS_EIGHTH_MARKER_PROBE=<ids> python3.11 -m pytest -q "
    "-p no:cacheprovider -p test_core_certification_preview -p test_eighth_marker_probe <archivo>",
)


def long_tail_by_class() -> dict:
    out: dict = {}
    for item in LONG_TAIL:
        out.setdefault(item["class"], []).append(item["node"])
    return {name: tuple(sorted(nodes)) for name, nodes in sorted(out.items())}


def blocking() -> dict:
    """Si cada falla bloquea la certificación, y por qué. La respuesta no es una opinión: es la expresión del
    verificador, que exige `cifras["fallas"] == 0`, y el predicado del linaje, que exige `full_suite.failures == 0`.

    No hay forma de dejar una fuera: el manifiesto exige que TODA prueba recolectada se vea (`faltan` == 0), así que
    deseleccionarla la convertiría en una prueba que falta y la corrida tampoco pasaría.
    """
    conditions = run_conditions()
    counts_failures = any("fallas" in part for part in conditions["fragment"])
    evidence = evidence_conditions()
    record_wants_zero = any("failures" in part for part in evidence)
    return {
        "every_failure_blocks": bool(counts_failures and record_wants_zero),
        "why_the_run": tuple(part for part in conditions["fragment"] if "fallas" in part or "faltan" in part),
        "why_the_record": tuple(part for part in evidence if "failures" in part or "errors" in part),
        "deselecting_is_not_an_option": tuple(part for part in conditions["fragment"] if "faltan" in part),
        "how_many_block": len(LONG_TAIL),
        "closed_by_a_run": tuple(item["node"] for item in LONG_TAIL if item["class"] == NEGATIVE_CONTROL
                                 and item["marker_makes_it_green"]),
        "closed_by_a_human_decision": tuple(item["node"] for item in LONG_TAIL
                                            if item["class"] in (STALE_SEALED_RECORD, DEPLOYMENT_DIVERGENCE)),
        "needs_more_than_the_marker": tuple(item["node"] for item in LONG_TAIL
                                            if item["class"] == NEGATIVE_CONTROL
                                            and not item["marker_makes_it_green"]),
        "repaired_here": tuple(item["node"] for item in LONG_TAIL if item.get("repaired_here")),
        "needs_the_line_that_wrote_the_pin": tuple(item["node"] for item in LONG_TAIL
                                                   if item["class"] == AGED_PIN),
    }


# == Los registros sellados que envejecieron: medido por el propio contrato =======================================

#: Los dos registros sellados cuyas comparaciones fallan, con el módulo que los genera.
STALE_RECORDS = (("PHASE3_COMMON_TONE_PROBES.json", "test_tone_pathway_analysis"),
                 ("PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET.json", "test_tone_review_analysis"))


def stale_records_measured() -> dict:
    """Si el código que hoy regeneraría cada registro es el MISMO que lo generó, por `same_generating_code`.

    El contrato lo dice en su propia docstring: sólo entonces puede compararse una regeneración con el registro, porque
    bajo otro código el registro almacenado es evidencia de lo que produjo el OTRO código y una diferencia no es un
    defecto de ninguno de los dos. Medirlo es lo que distingue «el árbol tiene un defecto» de «el registro es anterior».
    """
    import importlib
    out: dict = {}
    for name, module_name in STALE_RECORDS:
        stored = json.loads((ROOT / "docs" / "revision" / name).read_text(encoding="utf-8"))
        pinned = dict(dict(stored.get("provenance") or {}).get("generating_code") or {})
        live = dict(importlib.import_module(module_name).generating_code())
        differ = tuple(sorted(key for key in set(pinned) | set(live)
                             if str(pinned.get(key)) != str(live.get(key))))
        out[name] = {
            "same_generating_code": hr.same_generating_code(stored, live),
            "parts_that_differ": differ,
            "pins_the_core": pinned.get("clinical_core"),
            "the_live_core": live.get("clinical_core"),
            "pins_a_lineage_member": next((version.version_id for version in rs.CORE_LINEAGE
                                           if version.digest == pinned.get("clinical_core")), None),
        }
    return out


# == La evidencia que la corrida certificadora necesitaría =========================================================
#
# Construida, no lanzada: las corridas las despacha quien integra. Lo que sigue es lo que el precedente exige que el
# bloque `certification` del registro traiga, con lo que YA está medido y lo que sólo una corrida puede dar.

#: El manifiesto completo de este árbol, medido con la MISMA función del verificador (`manifiesto(repo, "test_*.py")`),
#: que recolecta sin ejecutar. Se declara porque recolectar 800 archivos cuesta minutos y una prueba no debe pagarlos;
#: el comando queda escrito para que cualquiera lo recompute.
MANIFEST_COMMAND = ("python3.11 -c \"import sys,pathlib; "
                    "sys.path.insert(0,'.claude/skills/verificar-y-entregar/scripts'); import verificacion as v; "
                    "print(v.manifiesto(pathlib.Path('.'), 'test_*.py'))\"")
MANIFEST_MEASURED = {"on_branch": BRANCH, "tests": 21430, "files": 820,
                     "digest": "8f8b6b63308a44d2bd75cf058ef704f03ebdce79f01629461ef188e17da10829",
                     "note": ("recolección, no ejecución: es la lista contra la que se cuenta al final. 820 archivos y "
                              "no 822 porque `test_eighth_marker_probe.py` y el propio arnés de análisis no declaran "
                              "ninguna prueba, y el manifiesto cuenta los archivos que aportan identificadores")}

#: Las regresiones activas, corridas en este árbol el día del informe.
REGRESSIONS_MEASURED = {"passed": 56, "active": 56, "failed": 0, "retired": 10,
                        "command": "python3.11 run_regressions.py"}

#: Lo que la corrida 52964842784 dejó demostrado de todo lo que NO es el conteo de fallas. Leído de los registros de
#: los cuatro fragmentos y de la conciliación, no supuesto.
LAST_RUN_MEASURED = {
    "ci_run": CI_RUN_READ, "candidate": CI_CANDIDATE_READ, "fragments": 4,
    "tests": 21645, "failures": 17, "errors": 0, "skipped": 67,
    "manifest": {"expected": 21370, "seen": 21370, "missing": 0, "duplicated": 0, "unexpected": 0},
    "candidate_immutable_in_every_fragment": True,
    "configuration_omissions_in_every_fragment": 0,
    "fallen_workers": 0, "consolidation_problems": 0,
    "preview": "PHASE2_AMENDMENT_8",
    "runner": "ubuntu-24.04, CPython 3.11.18 (el entorno de referencia)",
}


#: La corrida COMPLETADA más reciente del momento de este informe, sobre `aeee4918`, que es el PADRE de la base de
#: esta rama. Da 21, no 17: las cuatro de más fallan también sin la vista previa y se comprobaron idénticas sobre un
#: árbol limpio en `7acd9ec7`.
NEWER_RUN_MEASURED = {
    "ci_run": "52972980227", "candidate": "aeee4918", "fragments": 4,
    "tests": 21669, "failures": 21, "errors": 0, "skipped": 67,
    "manifest": {"expected": 21394, "seen": 21394, "missing": 0, "duplicated": 0, "unexpected": 0},
    "the_four_the_earlier_reading_did_not_have": ("test_phase5_routing_priority.py", "test_integration_cost.py",
                                                  "test_phase4_pressure_view.py"),
    "all_four_fail_without_the_preview_too": True,
    "verified_on_a_clean_base_tree": "7acd9ec7",
}


def evidence_the_run_would_need() -> dict:
    """Campo por campo: qué pondría el bloque `certification` de la octava, de dónde sale y si ya se tiene.

    `candidate_head`, `tests`, `failures` y `errors` sólo pueden venir de una corrida sobre un candidato inmutable:
    aquí se dice qué forma tienen y de dónde, nunca con qué valor se rellenarían.
    """
    measured_now = {
        "certified_core_digest": {"value": subject_entry().digest, "from": "la entrada del linaje", "have_it": True},
        "regressions": {"value": dict(REGRESSIONS_MEASURED), "from": "run_regressions.py en este árbol",
                        "have_it": True},
        "historical_closure_and_every_ancestor_recompute": {"value": ancestors_recompute(),
                                                            "from": "la propia etapa viva", "have_it": True},
        "manifest": {"value": dict(MANIFEST_MEASURED), "from": "la recolección del verificador", "have_it": True},
    }
    only_a_run = {
        "candidate_head": "el SHA de 40 hex del candidato inmutable sobre el que corra la certificación",
        "full_suite.tests": "el conteo de la corrida consolidada",
        "full_suite.failures": "tiene que ser 0, y hoy la corrida leída da 17",
        "full_suite.errors": "tiene que ser 0, y hoy la corrida leída ya da 0",
        "full_suite.candidate_unchanged": "la huella del candidato al final igual a la del principio",
        "full_suite.valid": "la conciliación contra el manifiesto completo, sin problemas",
    }
    return {"measured_now": measured_now, "only_a_run_can_give": only_a_run,
            "the_last_run_already_gave": {key: value for key, value in LAST_RUN_MEASURED.items()
                                          if key != "failures"},
            "what_the_last_run_lacked": {"failures": LAST_RUN_MEASURED["failures"], "has_to_be": 0}}


# == La respuesta ==================================================================================================

def requirements() -> tuple:
    """Todos los requisitos en una tabla, con su fuente, su medida y quién los cierra. Ésta es la respuesta."""
    gate, subject = gate_conditions(), subject_measured()
    conditions = run_conditions()
    rows: list = []
    for name, met in gate["measured"].items():
        rows.append({"requirement": name, "source": "runtime_shadow_evidence.core_lineage_verdict",
                     "met": bool(met),
                     "closed_by": None if met else (CLOSED_BY_A_RUN if name == "active_core_certified" else
                                                    CLOSED_BY_A_HUMAN)})
    for name, met in subject["record_binding"].items():
        rows.append({"requirement": name, "source": "runtime_shadow_evidence.successor_status (bound)",
                     "met": bool(met), "closed_by": None if met else CLOSED_BY_A_HUMAN})
    for name, met in subject["certification_evidence"].items():
        rows.append({"requirement": name, "source": "runtime_shadow_evidence._carries_its_evidence",
                     "met": bool(met), "closed_by": None if met else CLOSED_BY_A_RUN})
    for part in conditions["fragment"]:
        rows.append({"requirement": part, "source": f"{VERIFIER.name} informe['ok'] (fragmento)",
                     "met": None, "closed_by": CLOSED_BY_A_RUN})
    for part in conditions["consolidated"]:
        rows.append({"requirement": part, "source": f"{VERIFIER.name} informe['ok'] (conciliación)",
                     "met": None, "closed_by": CLOSED_BY_A_RUN})
    return tuple(rows)


def the_answer() -> dict:
    """Qué falta EXACTAMENTE para que la octava pueda certificarse, con la cifra de cada cosa."""
    gate, subject = gate_conditions(), subject_measured()
    block = blocking()
    return {
        "subject": SUBJECT,
        "the_gate_fails_in": gate["failed"],
        "the_gate_already_holds": tuple(sorted(name for name, met in gate["measured"].items() if met)),
        "the_record_is_bound": subject["record_binding_all_met"],
        "the_certification_block_is_empty": subject["certification_evidence_met"] == 0,
        "what_is_missing": ("UNA corrida de nivel 3 con la vista previa, sobre un candidato inmutable, con 0 fallas "
                            "y 0 errores y el manifiesto cerrado; y luego escribir ese resultado en el bloque "
                            "`certification` del registro. Todo lo demás que el precedente exige ya está medido."),
        "the_only_number_that_is_not_there_yet": {"failures": LAST_RUN_MEASURED["failures"], "has_to_be": 0,
                                                  "the_newer_completed_run_gives": NEWER_RUN_MEASURED["failures"],
                                                  "and_that_is_the_number_to_beat": True},
        "of_those_failures": {
            "how_many": len(LONG_TAIL),
            "a_run_can_close": len(block["closed_by_a_run"]),
            "a_human_decision_has_to_close": len(block["closed_by_a_human_decision"]),
            "need_more_than_the_marker_a_reversible_repair": len(block["needs_more_than_the_marker"]),
            "repaired_here_by_regenerating_a_generated_document": len(block["repaired_here"]),
            "needs_the_line_that_wrote_the_pin": len(block["needs_the_line_that_wrote_the_pin"]),
        },
        "the_human_decisions_named": ({
            "TD-1064 / TD-1059": ("sellar un registro SUCESOR de PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET.json y "
                                  "de PHASE3_COMMON_TONE_PROBES.json, cuyo escenario de ACS ya no reproduce. Es dueño "
                                  "de ese registro quien lo revisó: una persona docente lo revisó, así que sellar su "
                                  "sucesor no es una reparación de código."),
            "TD-1065": ("actualizar `demo-estable` y la huella que el runbook nombra --un despliegue-- o decidir que "
                        "el runbook describa otra cabeza."),
        }),
        "what_is_NOT_missing": (
            "una decisión clínica: la octava no introduce ninguna magnitud y su regla está UNSET",
            "una validación clínica o educativa: el registro declara expresamente que no las reclama",
            "certificar antes la sexta y la séptima: el código NO lo exige (medido), aunque el registro lo declare",
            "una firma humana sobre la certificación TÉCNICA: ninguno de los diez requisitos del linaje la pide",
        ),
        "what_this_line_did_not_do": ("promover la séptima o la octava", "editar un registro del linaje",
                                      "despachar una corrida", "tocar un control negativo",
                                      "sellar un registro sucesor de un conjunto revisado por docentes"),
    }


def predecessor_rule() -> dict:
    """Si el CÓDIGO exige que la predecesora esté certificada, o sólo lo declara el registro. Medido, no leído.

    Se le pasa a `successor_status` un registro sintético EN MEMORIA, con la certificación completa que el precedente
    exige, y se mira qué contesta mientras la sexta y la séptima siguen `CANDIDATE`. No se escribe ningún archivo.
    """
    entry = subject_entry()
    record = dict(subject_record())
    record["certification"] = {"status": rs.CERTIFIED, "certified_core_digest": entry.digest,
                               "candidate_head": "0" * 40,
                               "full_suite": {"tests": 1, "failures": 0, "errors": 0},
                               "regressions": {"passed": 1, "failed": 0}}
    real = ev._record_of
    try:
        ev._record_of = lambda version, _r=record, _o=real: _r if version is entry else _o(version)
        answer = ev.successor_status(entry)
    finally:
        ev._record_of = real
    candidates = tuple(version.version_id for version in rs.CORE_LINEAGE[:-1]
                       if ev.successor_status(version) == rs.CANDIDATE)
    stored = dict(subject_record().get("certification") or {})
    # *[2027-01-01, `TD-2550`]* La declaración del registro se mide en los DOS sitios donde puede estar: la nota que
    # decía que la octava «no puede certificarse antes» que su predecesora quedó en `note_superseded` al escribirse
    # la certificación, y lo que el registro declara ahora es lo contrario --que la sexta y la séptima siguen
    # `CANDIDATE` y no se marcan retrospectivamente--. Las dos cosas importan y van por separado.
    declared_before = "no puede certificarse antes" in str(stored.get("note") or stored.get("note_superseded") or "")
    remain = str(stored.get("predecessors_remain_candidate") or "")
    return {"with_a_complete_certification_the_code_says": answer,
            "predecessors_still_candidate": candidates,
            "the_code_requires_a_certified_predecessor": answer != rs.CERTIFIED,
            "the_record_declares_it_anyway": declared_before,
            "the_record_now_states_predecessors_remain_candidate": bool(remain) and "CANDIDATE" in remain,
            "and_that_they_are_not_marked_retrospectively": "retrospectivamente" in remain,
            "why_it_matters": ("si el código no lo exige, certificar la octava con la sexta y la séptima "
                              "CANDIDATE abriría la compuerta: que no se haga es entonces una decisión, no una "
                              "consecuencia, y conviene que esté dicha.")}


def evidence_predicate_bites() -> dict:
    """Las dos direcciones del predicado de la evidencia: con la certificación completa dice CERTIFIED, y quitando
    o torciendo CUALQUIERA de sus seis piezas dice CERTIFIED_WITHOUT_EVIDENCE. Una palabra no es una promoción."""
    entry = subject_entry()
    base = dict(subject_record())
    full = {"status": rs.CERTIFIED, "certified_core_digest": entry.digest, "candidate_head": "0" * 40,
            "full_suite": {"tests": 1, "failures": 0, "errors": 0}, "regressions": {"passed": 1, "failed": 0}}

    def answer(certification: dict) -> str:
        record = {**base, "certification": certification}
        real = ev._record_of
        try:
            ev._record_of = lambda version, _r=record, _o=real: _r if version is entry else _o(version)
            return ev.successor_status(entry)
        finally:
            ev._record_of = real

    bites = {
        "complete": answer(full),
        "without certified_core_digest": answer({k: v for k, v in full.items() if k != "certified_core_digest"}),
        "without candidate_head": answer({k: v for k, v in full.items() if k != "candidate_head"}),
        "without full_suite": answer({k: v for k, v in full.items() if k != "full_suite"}),
        "without regressions": answer({k: v for k, v in full.items() if k != "regressions"}),
        "with one failure": answer({**full, "full_suite": {"tests": 1, "failures": 1, "errors": 0}}),
        "with one error": answer({**full, "full_suite": {"tests": 1, "failures": 0, "errors": 1}}),
        "with zero tests": answer({**full, "full_suite": {"tests": 0, "failures": 0, "errors": 0}}),
        "with a failed regression": answer({**full, "regressions": {"passed": 1, "failed": 1}}),
        "with a short candidate head": answer({**full, "candidate_head": "abc"}),
        "with another digest": answer({**full, "certified_core_digest": "f" * 64}),
    }
    return {"answers": bites,
            "the_word_alone_is_not_enough": all(value == "CERTIFIED_WITHOUT_EVIDENCE"
                                                for key, value in bites.items() if key != "complete")}


# == La sonda de la marca: lo que la adaptación declarada del precedente arregla, y lo que no ======================
#
# Medido con `test_eighth_marker_probe`, que pone `real_core_lineage` a los trece SIN editarlos, **un archivo por
# proceso**, que es como `ejecutar_archivo` corre el nivel 3. Los tres números que importan y que no coinciden:
#
#   * 13 de 13 pasan **sin** la vista previa y fallan **con** ella: su rojo es su trabajo;
#   * con la marca y un archivo por proceso pasan **9 de 13**;
#   * con la marca y la prueba **sola** en su proceso pasan **12 de 13**.
#
# La diferencia entre 9 y 12 no es la marca: son tres pruebas que leen un valor que una prueba ANTERIOR del mismo
# archivo, sin marcar, ya calculó bajo la vista previa y dejó en una caché de proceso. La cuarta, `test_f4`, es roja en
# las tres formas y su propio archivo ya declara por qué.

#: Por qué queda roja cada residual, medido sobre el código y no supuesto.
RESIDUAL_CAUSE = {
    "test_candidate_lab.py::test_f4_the_shadow_findings_are_shown_and_never_hidden":
        ("el arnés `played` es un fixture de ámbito de MÓDULO: la sesión del laboratorio se construye antes de que el "
         "fixture `_real_core_lineage`, de ámbito de función, pueda aplicar la marca. El propio archivo lo declara "
         "medido en `d10a4249`."),
    "test_phase12_gi_matrix.py::test_d4_la_cifra_de_la_sala_sigue_a_la_compuerta_y_no_a_la_concesion":
        ("`test_phase12_gi_matrix_analysis` memoiza su medición con `functools.lru_cache`: una prueba anterior del "
         "mismo archivo, sin marcar, la calculó bajo la vista previa y la dejó en la caché del proceso. Sola en su "
         "proceso, con la marca, pasa."),
    "test_phase12_gi_matrix.py::test_h1_el_documento_publicado_es_exactamente_el_generado":
        ("la misma caché de proceso de `test_phase12_gi_matrix_analysis`. Sola en su proceso, con la marca, pasa."),
    "test_integration_state_report.py::test_c2_la_certificacion_pendiente_es_la_que_bloquea_la_brecha":
        ("`test_integration_state_report_analysis.report()` está decorada con `functools.lru_cache(maxsize=1)` y "
         "`test_a1`, sin marcar, la llama primero bajo la vista previa. Sola en su proceso, con la marca, pasa."),
}

MARKER_PROBE_MEASURED = {
    "without_the_preview": {"passed": 13, "failed": 0, "of": 13},
    "with_the_preview": {"passed": 0, "failed": 13, "of": 13},
    "with_the_preview_and_the_marker_one_file_per_process": {"passed": 9, "failed": 4, "of": 13},
    "with_the_preview_and_the_marker_alone_in_its_process": {"passed": 12, "failed": 1, "of": 13},
    "the_granularity_is_not_a_choice": ("`verificacion.ejecutar_archivo` corre UN proceso de pytest POR ARCHIVO, así "
                                        "que la cifra que vale para una certificación es la de un archivo por "
                                        "proceso: 9 de 13."),
    "the_residual_is_one_cause": ("una caché de proceso --`functools.lru_cache` de un módulo de análisis, o un fixture "
                                  "de ámbito de módulo-- poblada por una llamada ANTERIOR sin marcar bajo la vista "
                                  "previa. La marca es de ámbito de función y llega tarde."),
}


def marker_probe() -> dict:
    """Lo medido con la sonda, con su causa por residual. No aplica ninguna marca: sólo informa lo medido."""
    residuals = tuple(item["node"] for item in LONG_TAIL
                      if item["class"] == NEGATIVE_CONTROL and not item["marker_makes_it_green"])
    return {**MARKER_PROBE_MEASURED, "residuals": residuals,
            "residual_cause": {node: RESIDUAL_CAUSE[node] for node in residuals},
            "every_residual_has_a_measured_cause": set(residuals) == set(RESIDUAL_CAUSE),
            "how": HOW_IT_WAS_MEASURED[2]}


# == El registro sellado ==========================================================================================

def generating_code() -> dict:
    """El código que genera este registro. Si cambia, una representación nueva es un SUCESOR, no una corrección."""
    return {
        "clinical_core": rs.active_core()["core_digest"],
        "runtime_shadow.py": hr.file_sha256(ROOT / "runtime_shadow.py"),
        "runtime_shadow_evidence.py": hr.file_sha256(ROOT / "runtime_shadow_evidence.py"),
        "verificacion.py": hr.file_sha256(ROOT / VERIFIER),
        "test_eighth_certification_requirements_analysis.py": hr.file_sha256(pathlib.Path(__file__)),
        "test_eighth_marker_probe.py": hr.file_sha256(ROOT / "test_eighth_marker_probe.py"),
        "declarations": hr.digest_of({"record_id": RECORD_ID, "branch": BRANCH, "subject": SUBJECT,
                                      "ci_run_read": CI_RUN_READ}),
    }


def measured() -> dict:
    """Todo lo medido, en un solo objeto. Es lo que el registro sella y lo que el documento redacta."""
    return {
        "subject": subject_measured(),
        "gate": gate_conditions(),
        "requirements_read_from_the_code": {
            "record_binding": list(record_binding_conditions()),
            "certification_evidence": list(evidence_conditions()),
            "the_run": {key: list(value) for key, value in run_conditions().items()},
        },
        "precedent": precedent_shape(),
        "ancestors_recompute": ancestors_recompute(),
        "offered_to_a_historical_reconstruction": offered_to_a_historical_reconstruction(),
        "stands_on_declared": stands_on_declared(),
        "predecessor_rule": predecessor_rule(),
        "evidence_predicate_bites": evidence_predicate_bites(),
        "long_tail": {"items": [dict(item) for item in LONG_TAIL], "by_class": long_tail_by_class(),
                      "how_it_was_measured": list(HOW_IT_WAS_MEASURED)},
        "marker_probe": marker_probe(),
        "stale_sealed_records": stale_records_measured(),
        "tree_probe_race": tree_probe_race(),
        "blocking": blocking(),
        "evidence_the_run_would_need": evidence_the_run_would_need(),
        "the_answer": the_answer(),
    }


def build() -> dict:
    """El registro sellado. Nada aquí promueve, certifica ni aprueba: es una MEDICIÓN de los requisitos."""
    data = measured()
    body: dict = {
        "record_id": RECORD_ID,
        "supersedes": {
            "record": ANCESTOR_RECORD_PATH.name,
            "record_id": ANCESTOR_RECORD_ID,
            "relation": "registro sucesor: el SUJETO medido cambió de estado, y el código generador con él",
            "the_chain": [path.name for path in CHAIN_PATHS],
            "the_chain_ids": list(CHAIN_IDS),
            "what_changed_in_the_code": ("`test_eighth_certification_requirements_analysis.py` (la cadena de "
                                        "registros, la lectura de la nota del registro en `note_superseded` y la "
                                        "regla de la predecesora) y `test_clean_certification_run_analysis.py` con "
                                        "`test_phase12_gi_matrix_analysis.py`, que `measured()` lee. Los dos "
                                        "antecesores anteriores nacieron de cambios de `runtime_shadow.py` y de "
                                        "`tree_probe_race()`."),
            "what_changed_in_the_measurement": ("el SUJETO: la octava enmienda pasó de `CANDIDATE` a `CERTIFIED` "
                                               "(apartado 4 del mandato del 2026-12-31; corrida 53053992665 sobre el "
                                               "candidato 27cb445e). La compuerta de linaje ya no falla en ninguna "
                                               "de sus cuatro condiciones y su bloque de certificación trae las seis "
                                               "piezas de evidencia. Lo que NO cambió: la sexta y la séptima siguen "
                                               "`CANDIDATE`, sin marca retrospectiva, y "
                                               "`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`."),
            "the_ancestor_is_kept": "sí, los tres, byte a byte, y ninguno se regenera",
            "no_approval_travels": ("ninguna aprobación clínica ni humana viaja a esta representación: no hubo "
                                    "ninguna que transferir, porque una medición de requisitos no se aprueba"),
            "certification_scope": ("ninguno: este registro MIDE los requisitos y no certifica nada. La "
                                    "certificación técnica de la octava vive en su propio registro de linaje, y es "
                                    "técnica: no valida nada clínica ni educativamente"),
        },
        "what_this_is": ("la medición de los requisitos de certificación de un miembro del linaje del núcleo común, "
                         "leídos del código, contra el árbol de esta rama. NO es una certificación, NO promueve "
                         "ningún miembro y NO cambia el estado de ninguno."),
        "subject": SUBJECT,
        "subject_status_now": data["subject"]["status_now"],
        "measured": data,
        "nothing_here_promotes_anything": True,
        "no_human_review_has_occurred": True,
        "nothing_here_is_clinically_validated": True,
        "authority": {"COMMON_CORE_RUNTIME_AUTHORITY": rs.COMMON_CORE_RUNTIME_AUTHORITY,
                      "the_gate": data["gate"]["status"],
                      "lineage_untouched": "ningún docs/revision/PHASE2_AMENDMENT_*.json se editó"},
        "environment": "python3.11, sin red",
        "document": DOCUMENT,
    }
    body["provenance"] = hr.provenance(record_id=RECORD_ID, generated_on=GENERATED_ON,
                                       generating_code=generating_code(), source_data=data)
    return hr.seal(body)


def write_record() -> str:
    """Herramienta. Ninguna prueba la llama, y un registro con otros bytes NO se sobrescribe."""
    return hr.write(RECORD_PATH, build())


# == Una carrera que puede poner roja una certificación sin que haya un defecto ====================================
#
# Hallada al verificar esta propia línea: `test_shadow_core_isolation::test_cutting_the_shadow_bridge_restores_the_
# phase2_isolation_exactly` falló con un `SyntaxError` sobre `value = json.dumps({'a': 1}` --que no es texto de ningún
# archivo del árbol-- mientras `test_tree_syntax_sweep.py` corría en otro proceso. Sola, la prueba pasa. La causa no es
# una hipótesis: es estática y se mide por AST.

def census_files() -> tuple:
    """Los archivos de prueba que recorren el árbol, derivados con los MISMOS patrones que el verificador declara.

    Los patrones se leen por AST de su fuente (`PATRONES_DE_CENSO`), nunca importándola: un módulo del verificador
    importado podría hacer cualquier cosa, y `test_a4` comprueba que no se importa.
    """
    runner = (ROOT / VERIFIER).read_text(encoding="utf-8")
    for node in ast.walk(ast.parse(runner)):
        if (isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id == "PATRONES_DE_CENSO"):
            patterns = tuple(ast.literal_eval(node.value))
            break
    else:
        raise LookupError("el verificador ya no declara PATRONES_DE_CENSO")
    return tuple(sorted(path.name for path in ROOT.glob("test_*.py")
                        if any(pattern in path.read_text(encoding="utf-8", errors="ignore")
                               for pattern in patterns)))


def tree_probe_race() -> dict:
    """Si un control positivo escribe un `.py` ROTO en la raíz del repositorio mientras otros censos la recorren.

    Dos hechos del verificador, los dos leídos del código, que **no** cambian: `correr` reparte una sola cola entre
    `particiones` hilos sobre el MISMO checkout, y el nivel 3 del flujo de trabajo pide `--particiones 4`. Con un
    `.py` roto en la raíz, cualquiera de los censos que la recorren en ese instante ve un archivo que no compila.

    *[2026-12-31, `TD-2250`: la carrera quedó **cerrada**, y esta función pasó de describirla a medir que no está.]*
    `TD-1904` la dejó escrita y sin reparar. Se reprodujo primero --una corrida del propio verificador con
    `--particiones 4` sobre cuatro archivos puso roja
    `test_shadow_core_isolation::test_the_development_only_packages_are_reachable_only_from_test_code` con
    `SyntaxError: '(' was never closed`-- y después se reparó aislando el archivo sintético: el control positivo de
    `test_tree_syntax_sweep` sigue escribiendo en la raíz de verdad, pero un archivo que **sí compila**, y la
    detección del archivo roto se prueba sobre un espejo de enlaces simbólicos cuya lista se comprueba idéntica a la
    del alcance real. Lo que esta función devuelve es eso, medido sobre la fuente y no afirmado: **ninguna** función
    de prueba de ese archivo escribe en la raíz un literal que no compile, y el espejo existe y se comprueba igual.
    """
    text = (ROOT / "test_tree_syntax_sweep.py").read_text(encoding="utf-8")
    tree = ast.parse(text)
    probes = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name.startswith("test_b1")]
    segments = {node.name: ast.get_source_segment(text, node) or "" for node in probes}
    into_the_root = [name for name, segment in segments.items()
                     if "probe = ROOT /" in segment and "probe.write_text(" in segment]
    broken = [name for name, segment in segments.items()
              if "json.dumps({'a': 1}" in segment and "ROOT" in segment and "mirror" not in segment]
    runner = (ROOT / VERIFIER).read_text(encoding="utf-8")
    runner_tree = ast.parse(runner)
    spread = next((node for node in ast.walk(runner_tree)
                   if isinstance(node, ast.FunctionDef) and node.name == "correr"), None)
    spread_source = ast.get_source_segment(runner, spread) if spread is not None else ""
    workflow = (ROOT / ".github" / "workflows" / "verificacion.yml").read_text(encoding="utf-8")
    return {
        "the_verifier_runs_several_files_at_once_on_the_same_checkout": (
            "threading.Thread(target=obrero" in (spread_source or "") and "range(max(1, particiones))" in
            (spread_source or "")),
        "the_level_3_job_asks_for_four": "--particiones 4" in workflow,
        "census_files_that_walk_the_tree": len(census_files()),
        "a_probe_is_still_written_into_the_repository_root": bool(into_the_root),
        "the_probe_written_into_the_root_compiles": not broken,
        "no_test_writes_bytes_that_do_not_compile_into_the_root": not broken,
        # El literal del nombre del recorrido va PARTIDO a propósito: ese nombre, con su paréntesis, es uno de los
        # `PATRONES_DE_CENSO`, y escribirlo entero aquí haría que `census_files()` contara a este arnés entre los
        # censos --que es justo lo que `test_j2` niega-- sin que este arnés recorra nada.
        "the_broken_file_is_measured_on_a_mirror_of_the_real_scope": "def mirror_of_the_scope(" in text
        and ("mirrored == python_" + "files()") in text,
        "the_repair_has_its_own_guard": "def test_b1c_" in text and "_writes_broken_bytes_into_the_root" in text,
        "what_follows": ("mientras un control positivo escriba bytes rotos en la raíz, cualquier otro censo que la "
                         "recorra en el mismo checkout ve un `.py` que no compila. Es un rojo intermitente que no es "
                         "un defecto de nada de lo que se certifica, y por eso se cerró en vez de declararse."),
        "observed_before_the_repair": ("test_shadow_core_isolation::test_the_development_only_packages_are_reachable_"
                                       "only_from_test_code, rojo con `test_tree_syntax_sweep.py` en otro proceso y "
                                       "verde sola; reproducido a propósito con el verificador a --particiones 4"),
        "closed_by": "TD-2250",
    }
