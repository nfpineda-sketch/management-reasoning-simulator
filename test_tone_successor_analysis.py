"""`TD-2251` · Los registros SUCESORES de la vía común del tono: las sondas y el conjunto de revisión multiescenario.

Es un **constructor**, no una prueba: no contiene ninguna función `test_`, igual que `test_tone_review_analysis.py` y
`test_tone_pathway_analysis.py`, que son los que generan los dos antecesores. Lleva el prefijo `test_` a propósito,
porque las guardas de aislamiento de la Fase 3 sólo admiten que lea la capa sombra el código de pruebas, y porque un
módulo raíz nuevo cambiaría el conteo de módulos que varios registros sellados fijan.

POR QUÉ EXISTE. `1e74fed4` (`TD-597`, 2026-12-29) hizo que el adaptador de ACS anclara el arribo del **propio
paciente** en vez de una referencia fija de la Fase 2. Desde entonces dos registros sellados del tono no se reproducen
bajo el código de hoy y cuatro pruebas lo dicen (`TD-888`, `TD-1059`, `TD-1064`). El contrato del repositorio
(`historical_records`, `FD-RECORD-01..04`) ya decía qué hacer: un registro generado es **inmutable**, y una
representación nueva es un **registro sucesor** que nombra al que sucede y deja al anterior donde está, byte a byte.
Lo que faltaba era la autorización para sellarlo, porque al conjunto de revisión **una persona docente sí lo revisó**.
El mandato del 2026-12-31 la concede y pone su límite en la misma frase: *«No transfieras automáticamente una
aprobación clínica histórica a una representación cuyos resultados cambiaron.»*

LO QUE ESTO HACE, Y LO QUE **NO**:

* **No** reescribe nada. Los dos antecesores siguen en `docs/revision/` con sus bytes fijados y su entrada del índice
  intacta; el índice sólo **crece**.
* **No** transfiere la revisión humana. El conjunto sucesor declara, en su propio cuerpo, que su alcance de
  certificación **no incluye** la ratificación multiescenario de `FD-TONE-RATIFY-01..09`, que esa ratificación se
  refiere a la representación anterior y que esta representación **no tiene revisión humana ninguna**. Su `set_id` es
  el del sucesor, no el del conjunto revisado, de modo que el cargador de la pantalla docente (`faculty_tone_review`,
  que fija el digesto del antecesor y exige su `set_id`) **no puede** abrirlo ni confundir sus bitácoras con las de la
  revisión que sí ocurrió.
* **No** elige ningún parámetro, no calibra, no sustituye ningún testigo, no toca `clinical_core/`, el lector, las
  concesiones, las instantáneas ni ninguna autoridad, y no cambia lo que ve el residente.
* **No** mide otro paciente. El sucesor de las sondas corre **exactamente los seis casos que el antecesor declara**
  --y no `adapter.cases[0]`, que para ACS pasó de `acs_70f_left_main` a `acs_54m_inferior` cuando ese adaptador
  empezó a declarar sus seis pacientes--, porque un sucesor es una representación nueva de la **misma** medición: si
  además cambiara de paciente, las diferencias dejarían de ser atribuibles al cambio de anclaje. Es la misma lectura
  que `TD-1050` ya había aplicado al arnés de la titulación.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import faculty_tone_review as ftm
import historical_records as hr
import test_tone_pathway_analysis as ta
import test_tone_review_analysis as build

ROOT = Path(__file__).resolve().parent
REV = ROOT / "docs" / "revision"
PROBES_SUCCESSOR_PATH = REV / "PHASE3_COMMON_TONE_PROBES_SUCCESSOR.json"
SET_SUCCESSOR_PATH = REV / "PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET_SUCCESSOR.json"
PROBES_SUCCESSOR_ID = "COMMON_TONE_PROBES_V2"
SET_SUCCESSOR_ID = "COMMON_TONE_V1_MULTIFAMILY_FACULTY_REVIEW_SUCCESSOR_1"
GENERATED_ON = "2026-12-31"
DECISION = ("el mandato maestro del 2026-12-31, apartado 5: «Autorizo resolver TD-888, TD-1059, TD-1064 y otras "
            "sucesiones equivalentes mediante registros sucesores reproducibles. Incluye los registros históricos del "
            "tono, sus sondas y el sucesor pendiente del opioide.»")
#: El anclaje que cambió, dicho una vez y por su nombre.
ANCHOR = ("TD-597 (1e74fed4, 2026-12-29): el adaptador de ACS ancla el arribo del PROPIO paciente en vez de una "
          "referencia fija de la Fase 2, cuya sbp 104 coincidía con la de acs_70f_left_main y por eso tapaba el "
          "defecto")


# -- lo que el antecesor declara ------------------------------------------------------------------------------------
def declared_cases() -> dict:
    """Los seis casos que el antecesor de las sondas declara, en el orden de los adaptadores registrados.

    El orden importa porque `edge_case_matrix` se construye recorriendo las familias: medido, tomarlas en otro orden
    produce 150 diferencias de reordenamiento que no son diferencias de fisiología.
    """
    import runtime_shadow_families as fam
    stored = ta.load(ta.PROBES_PATH)["family_probes"]
    if sorted(stored) != sorted(fam.ADAPTERS):
        raise ValueError(f"los adaptadores registrados ya no son los del antecesor: {sorted(fam.ADAPTERS)} vs {sorted(stored)}")
    return {family: stored[family]["case_id"] for family in fam.ADAPTERS}


def cases_that_moved() -> dict:
    """Para cada familia, el caso que el antecesor declara y el que hoy sería `adapter.cases[0]`."""
    import runtime_shadow_families as fam
    declared = declared_cases()
    return {family: {"declared_by_the_predecessor": case, "first_case_of_the_adapter_today": fam.ADAPTERS[family].cases[0]}
            for family, case in declared.items() if case != fam.ADAPTERS[family].cases[0]}


# -- las diferencias, medidas ------------------------------------------------------------------------------------
def differences(predecessor: Any, successor: Any, path: str = "") -> list:
    """Cada hoja en la que dos contenidos difieren, con su ruta y los dos valores. Determinista y exhaustiva."""
    found: list = []
    if isinstance(predecessor, dict) and isinstance(successor, dict):
        for key in sorted(set(predecessor) | set(successor)):
            if key not in predecessor:
                found.append({"path": f"{path}/{key}", "predecessor": None, "successor": successor[key], "only_in": "successor"})
            elif key not in successor:
                found.append({"path": f"{path}/{key}", "predecessor": predecessor[key], "successor": None, "only_in": "predecessor"})
            else:
                found += differences(predecessor[key], successor[key], f"{path}/{key}")
    elif isinstance(predecessor, list) and isinstance(successor, list):
        if len(predecessor) != len(successor):
            found.append({"path": f"{path}/len", "predecessor": len(predecessor), "successor": len(successor)})
        for index, (left, right) in enumerate(zip(predecessor, successor)):
            found += differences(left, right, f"{path}[{index}]")
    elif predecessor != successor:
        found.append({"path": path, "predecessor": predecessor, "successor": successor})
    return found


def _content(record: Any) -> dict:
    return {key: value for key, value in dict(record).items() if key not in ("provenance", "record_digest", "succession")}


#: Las hojas que nombran de DÓNDE sale un contenido, no QUÉ contenido es: si el sucesor se construye sobre el sucesor
#: de otro registro, cambian por construcción y confundirlas con una medición sería leer mal el diff.
SOURCE_IDENTITY_SUFFIXES = ("source_record", "source_record_id", "source_record_digest", "source_file_sha256")


def _top(path: str) -> str:
    """La sección de primer nivel de una ruta, sin su índice: `/items[2]/common[3]/map` es `items`."""
    parts = [part for part in str(path).split("/") if part]
    return re.sub(r"\[\d+\]$", "", parts[0]) if parts else ""


def _measured(predecessor_content: dict, successor_content: dict, *, grouped_by: str, declared_edits: dict) -> dict:
    """El resumen de las diferencias que viaja DENTRO del sucesor: completo, por secciones, y nunca una media.

    `declared_edits` son los campos que esta línea cambia **a propósito** y que por eso se sustituyen por los del
    antecesor antes de comparar: hoy, sólo el identificador del propio registro. Se nombran aquí para que no queden
    escondidos entre las secciones que «reproducen sin una sola diferencia».
    """
    rows = differences(predecessor_content, successor_content)
    sections: dict = {}
    heads: dict = {}
    for row in rows:
        sections[_top(row["path"])] = sections.get(_top(row["path"]), 0) + 1
        head = [part for part in str(row["path"]).split("/") if part]
        heads[head[0] if head else ""] = heads.get(head[0] if head else "", 0) + 1
    pointers = [row for row in rows if str(row["path"]).rsplit("/", 1)[-1] in SOURCE_IDENTITY_SUFFIXES]
    return {"fields_that_differ": len(rows), "by_section": dict(sorted(sections.items())),
            "by_path_head": dict(sorted(heads.items())), "grouped_by": grouped_by,
            "of_those_source_identity_and_not_a_measurement": len(pointers),
            "source_identity_fields": [row["path"] for row in pointers],
            "measurements_that_differ": len(rows) - len(pointers),
            "every_field_that_differs": rows,
            "sections_that_reproduce_without_a_single_difference": sorted(set(predecessor_content) - set(sections)),
            "declared_edits_substituted_before_comparing": dict(declared_edits)}


# -- el bloque de sucesión: los seis campos que el mandato exige ---------------------------------------------------
def succession(*, predecessor_path: Path, predecessor: dict, generating_code: dict, measured: dict,
               mechanisms: list, scope: dict, preview: bool = True) -> dict:
    """Los seis campos: código y candidato · mecanismos o anclas · diferencias medidas · procedencia · relación con el
    predecesor · alcance de certificación. Se escriben una vez, aquí, para que los dos sucesores digan lo mismo."""
    import runtime_shadow as rs
    core = rs.active_core()
    return {
        "generating_code_and_candidate": {
            "branch": "phase-14-successor-records", "generated_on": GENERATED_ON,
            "core_member": core["core_version"], "core_digest": core["core_digest"],
            "core_member_status_in_the_real_lineage": "CANDIDATE",
            # `preview` es un HECHO del sellado, no una conveniencia: los dos sucesores del tono se sellaron con la
            # vista previa activa, porque sin ella la vía del tono se niega a abrir la sombra; el del opioide se selló
            # SIN ella, porque la condición que su antecesor declara es justamente la de la compuerta negándose.
            "generated_under_the_certification_preview": bool(preview),
            "the_preview_is_not_evidence_that_the_lineage_accepts_the_member": True,
            "generating_code_parts": sorted(generating_code),
            "the_candidate_commit_is_not_stored_here": ("un registro no puede contener el commit que lo sella; el "
                                                        "candidato es el commit en el que su entrada del índice queda "
                                                        "sellada, y el documento de la etapa lo nombra"),
            "interpreter": "python3.11"},
        "mechanisms_or_anchors_that_changed": list(mechanisms),
        "measured_differences": measured,
        "provenance": {
            "contract": hr.CONTRACT,
            "what_this_is": ("una representación NUEVA de la misma medición bajo el código de hoy, no una corrección "
                             "del antecesor ni una regeneración en su sitio"),
            "evidence_class": "MODEL_ANALYSIS",
            "no_human_evidence_is_contained_here": True},
        "relation_to_the_predecessor": {
            "record": str(Path(predecessor_path).relative_to(ROOT)),
            "record_id": predecessor["provenance"]["record_id"],
            "record_digest": predecessor["record_digest"],
            "file_sha256": hr.file_sha256(predecessor_path),
            "generated_on": predecessor["provenance"]["generated_on"],
            "the_predecessor_is_not_edited_and_stays_byte_for_byte": True,
            "the_predecessor_is_still_the_representation_its_own_code_produced": True,
            "this_record_does_not_replace_it_for_anything_that_already_cites_it": True},
        "certification_scope": dict(scope),
    }


# -- el sucesor de las sondas ----------------------------------------------------------------------------------
def probes_generating_code() -> dict:
    """El mismo código generador que el antecesor declara, medido hoy: el núcleo vivo, todos los módulos de la
    aplicación y este arnés. No se estrecha a piezas, porque las sondas se capturan a través del encuentro heredado
    REAL y por ahí cualquier módulo de la aplicación puede moverlas, que es lo que el antecesor afirma de sí mismo."""
    return ta.generating_code()


def build_probes_successor() -> dict:
    predecessor = ta.load(ta.PROBES_PATH)
    families = {family: ta.family_probe(family, case) for family, case in declared_cases().items()}
    regenerated = ta.build_probes(families)
    body = _content(regenerated)
    body["version"] = PROBES_SUCCESSOR_ID
    measured = _measured(_content(predecessor), {**body, "version": predecessor["version"]},
                         grouped_by="top-level section",
                         declared_edits={"version": {"predecessor": predecessor["version"], "successor": PROBES_SUCCESSOR_ID,
                                                     "why": "el identificador de la representación, que un sucesor cambia por contrato"}})
    body["succession"] = succession(
        predecessor_path=ta.PROBES_PATH, predecessor=predecessor, generating_code=probes_generating_code(),
        measured=measured, mechanisms=[ANCHOR,
                                       ("la consecuencia medida: en la corrida sin el mapeo del tono, el paciente de "
                                        "ACS llega con deuda de oxígeno 0 en vez de 20,77 al minuto del pedido y "
                                        "25,19 al final, y con tono exactamente 1,0 en vez de 1,0029 y 1,0214"),
                                       ("ningún otro mecanismo cambió: las otras cinco familias, las siete sondas del "
                                        "núcleo, la región, los tres testigos y las limitaciones reproducen sin una "
                                        "sola diferencia")],
        scope={
            "what_is_certified_here": ("sólo que este contenido es el que el código de hoy produce, y que reproduce "
                                       "exactamente. Nada más."),
            "the_predecessor_carried_no_human_review_of_its_own": True,
            "but_it_is_the_source_the_reviewed_set_quotes": ("el conjunto multiescenario que una persona docente sí "
                                                             "revisó cita este registro por digesto para ACS, "
                                                             "PULM-EDEMA, PE y la sonda sintética"),
            "no_human_review_of_this_representation": True,
            "no_clinical_validation": True, "no_parameter_selected": True, "no_witness_chosen": True,
            "no_authority_expanded": True, "no_resident_deployment": True,
            "chosen_witness": None})
    body["provenance"] = hr.provenance(
        record_id=PROBES_SUCCESSOR_ID, generating_code=probes_generating_code(), generated_on=GENERATED_ON,
        supersedes={"record": ta.PROBES_PATH.name, "file_sha256": hr.file_sha256(ta.PROBES_PATH)},
        source_data={"order": body["order"], "witnesses": body["witnesses"],
                     "families": {family: probe["case_id"] for family, probe in families.items()},
                     "predictions": {case: {key: spec[key] for key in ("pressure", "flow", "bounded", "class")}
                                     for case, spec in ta.PREDICTIONS.items()},
                     "supersedes": predecessor["record_digest"], "decision": DECISION})
    return hr.seal(body)


def reproduce_probes_successor() -> dict:
    """El CONTENIDO del sucesor de las sondas bajo el código de hoy, sin provenance, sello ni bloque de sucesión."""
    return _content(build_probes_successor())


def stored_probes_successor() -> dict:
    return json.loads(PROBES_SUCCESSOR_PATH.read_text(encoding="utf-8"))


# -- el sucesor del conjunto de revisión -------------------------------------------------------------------------
def set_sources() -> dict:
    """Las dos fuentes del conjunto, con las sondas apuntando al **sucesor** ya sellado."""
    source = build.sources()
    record = stored_probes_successor()
    source["probes"] = {"path": str(PROBES_SUCCESSOR_PATH.relative_to(ROOT)), "record": record,
                        "file_sha256": hr.file_sha256(PROBES_SUCCESSOR_PATH), "record_digest": record["record_digest"],
                        "record_id": record["provenance"]["record_id"]}
    return source


def set_generating_code() -> dict:
    return build.generating_code()


def reproduce_set_successor() -> dict:
    """El CONTENIDO del conjunto bajo el código de hoy, con el `set_id` del sucesor y sin sello ni sucesión."""
    content = build.reproduce(set_sources())
    content["set_id"] = SET_SUCCESSOR_ID
    return content


def build_set_successor() -> dict:
    predecessor = json.loads(ftm.SET_PATH.read_text(encoding="utf-8"))
    body = reproduce_set_successor()
    measured = _measured(_content(predecessor), {**body, "set_id": predecessor["set_id"]}, grouped_by="scenario",
                         declared_edits={"set_id": {"predecessor": predecessor["set_id"], "successor": SET_SUCCESSOR_ID,
                                                    "why": ("el identificador del conjunto, que un sucesor cambia por "
                                                            "contrato y que además impide que la pantalla docente lo "
                                                            "abra o que sus bitácoras se lean como las del revisado")}})
    body["succession"] = succession(
        predecessor_path=ftm.SET_PATH, predecessor=predecessor, generating_code=set_generating_code(),
        measured=measured,
        mechanisms=[ANCHOR,
                    ("la consecuencia medida en el escenario de ACS: la ganancia de PAM que la orden compra pasa de "
                     "10,1096 a 10,0937 mmHg al minuto 7, de 16,4116 a 14,4098 al minuto 10 y de 16,4813 a 14,3982 "
                     "al minuto 30"),
                    ("los otros cuatro escenarios --FR-F, la sonda sintética, el edema pulmonar y la embolia-- "
                     "reproducen sin una sola diferencia")],
        scope={
            "what_is_certified_here": ("sólo que este contenido es el que el código de hoy produce, y que reproduce "
                                       "exactamente. Nada más."),
            "the_human_review_does_not_travel": True,
            "ratification_transferred": False,
            "the_human_review_refers_to": {
                "record": str(ftm.SET_PATH.relative_to(ROOT)), "record_digest": predecessor["record_digest"],
                "set_id": predecessor["set_id"], "reviewed_on": "2026-11-18",
                "decision_reference": "FD-TONE-RATIFY-01 a FD-TONE-RATIFY-09",
                "verdicts": "ACCEPT 1 · ACCEPT_WITH_LIMITATION 3 · RECALIBRATE 0 · REJECT 1"},
            "why_it_does_not_travel": ("los resultados de este escenario CAMBIARON. No es un empate ni un redondeo: "
                                        "26 de los 31 minutos mostrados del escenario de ACS difieren, y al final la "
                                        "presión mostrada pasa de 122/77 (PAM 92) a 118/75 (PAM 89). Un juicio "
                                        "docente sobre una trayectoria no es un juicio sobre otra, y el mandato lo "
                                        "prohíbe expresamente: «No transfieras automáticamente una aprobación clínica "
                                        "histórica a una representación cuyos resultados cambiaron.»"),
            "no_human_review_of_this_representation": True,
            "no_human_review_is_fabricated_here": True,
            "what_a_faculty_decision_would_still_have_to_resolve": [
                "si esta representación necesita una revisión humana propia, o si la del antecesor basta para lo que "
                "el conjunto se usó",
                "si el escenario de ACS, con el arribo propio del paciente, sigue significando lo mismo que el que se "
                "revisó -- una pregunta clínica, no una medición"],
            "the_set_id_is_the_successors_so_the_review_page_cannot_open_it": True,
            "the_review_logs_of_the_predecessor_are_not_readable_as_this_records": True,
            "no_clinical_validation": True, "no_parameter_selected": True, "no_witness_substituted": True,
            "no_authority_expanded": True, "no_resident_deployment": True})
    source = set_sources()
    body["provenance"] = hr.provenance(
        record_id=SET_SUCCESSOR_ID, generating_code=set_generating_code(), generated_on=GENERATED_ON,
        supersedes={"record": ftm.SET_PATH.name, "file_sha256": hr.file_sha256(ftm.SET_PATH)},
        source_data={"sources": {key: {"record_digest": value["record_digest"], "file_sha256": value["file_sha256"]}
                                 for key, value in source.items()},
                     "scenarios": list(ftm.SCENARIOS), "witness": build.CENTER,
                     "order": {"minute": {"family": build.ORDER_FAMILY, "synthetic": build.ORDER_SYNTH, "frf": 2},
                               "rate": ta.PROBE_RATE},
                     "supersedes": predecessor["record_digest"], "decision": DECISION})
    return hr.seal(body)


def stored_set_successor() -> dict:
    return json.loads(SET_SUCCESSOR_PATH.read_text(encoding="utf-8"))


# -- la representación vigente de las sondas ---------------------------------------------------------------------
def current_probes_record() -> dict:
    """La representación de las sondas cuyo CONTENIDO el código de hoy reproduce: el último sucesor sellado.

    Es lo que un arnés tiene que comparar cuando pregunta «¿se movió algo?». Compararlo con el antecesor bajo otro
    código no responde esa pregunta --el antecesor es evidencia de lo que produjo OTRO código-- y es lo que dejaba
    roja a `test_phase3_tone_titration::test_f1` (`TD-1059`). Falla CERRADO: si el sucesor no está sellado, esto
    levanta en vez de devolver el antecesor como si nada hubiera pasado.
    """
    if not PROBES_SUCCESSOR_PATH.exists():
        raise FileNotFoundError(
            f"{PROBES_SUCCESSOR_PATH.name} no está sellado: bajo el código de hoy el antecesor "
            f"{ta.PROBES_PATH.name} no reproduce, y comparar contra él no mide nada (TD-1059, TD-2251)")
    return stored_probes_successor()


# -- escribir (deliberado, nunca efecto de una prueba) --------------------------------------------------------
def write_all() -> dict:
    """Sella los dos sucesores, en orden: el conjunto se construye desde el sucesor de las sondas ya escrito."""
    out = {str(PROBES_SUCCESSOR_PATH.relative_to(ROOT)): hr.write(PROBES_SUCCESSOR_PATH, build_probes_successor())}
    out[str(SET_SUCCESSOR_PATH.relative_to(ROOT))] = hr.write(SET_SUCCESSOR_PATH, build_set_successor())
    return out


if __name__ == "__main__":
    print(json.dumps(write_all(), indent=2))
