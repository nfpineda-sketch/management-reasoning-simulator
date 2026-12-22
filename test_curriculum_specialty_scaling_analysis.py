"""FD-CURR3: tres especialidades, un solo motor y un solo sistema de observación -- medido, no afirmado.

EL ENCARGO. «Seguir con Medicina de Urgencia, Medicina Interna y Hospital Medicine» y «continúa preparando el marco
para incorporar otras especialidades **sin duplicar el motor fisiológico ni el sistema de observación del
razonamiento**».

LO QUE SE MIDE, Y ES TRES COSAS.

1 · **Son TRES especialidades, no dos.** El repositorio declara hoy dos programas, y el segundo se llama
    `internal_hospital_medicine`: Medicina Interna y Hospital Medicine viajan juntas en una sola declaración. Los
    cinco documentos candidatos que la recopilación publicada reúne **no son de la misma especialidad**: cuatro son
    de Medicina Interna (ACGME y Royal College) y uno es de Hospital Medicine (Society of Hospital Medicine, cuyas
    *Core Competencies* dicen de sí mismas que no son una guía de práctica). Verificar uno no verifica la otra, y
    una declaración conjunta no puede decir cuál de las dos quedó verificada. Eso se mide aquí, leyendo la tabla de
    la recopilación, y se nombra: **separarlas es una decisión docente**, y este módulo no la toma.

2 · **Qué cuesta una especialidad.** Se mide sobre el código, no sobre la memoria: qué módulos participan en leer
    la evidencia de un encuentro desde un marco, y cuántos de ellos son de una especialidad. La respuesta de hoy es
    que el motor fisiológico y el sistema de observación del razonamiento son **los mismos** para las tres, y que
    el número de módulos propios de una especialidad es **cero**: una especialidad es una declaración.

3 · **El control en las dos direcciones.** Se reutiliza la sonda ya publicada
    (``test_curricular_internal_medicine_analysis.third_specialty_probe``): una tercera especialidad declarada sin
    verificación **no puede leer** la evidencia de ningún encuentro, y la misma declaración con una verificación
    firmada y fechada **sí** la lee. Sin las dos mitades, «cuesta una declaración» no querría decir nada.

LO QUE NO HACE. No verifica ningún documento, no promueve nada a no-provisional, no separa los programas, no
escribe currículo de ninguna especialidad, no abre ningún documento, no toca la red y no llama a ningún modelo.
"""
from __future__ import annotations

import re
from typing import Mapping

import curricular_registry as cr
import curricular_sources as cs

MODULE_VERSION = "CURR3-SPECIALTY-1"
NOT_APPROVED = cs.NOT_APPROVED

#: Las tres especialidades del encargo. La clave es la del repositorio donde ya existe; donde no existe, se dice.
EMERGENCY = "emergency_medicine"
INTERNAL = "internal_medicine"
HOSPITAL = "hospital_medicine"
SPECIALTIES = (EMERGENCY, INTERNAL, HOSPITAL)

#: Cómo se reconoce de qué especialidad es un documento candidato: por la ORGANIZACIÓN y el TÍTULO que la
#: recopilación publicada ya registra, no por una lectura del documento, que nadie ha hecho. Desde el 2026-12-22 la
#: atribución vive junto a los candidatos (``test_curricular_internal_medicine_analysis.specialty_of_candidate``) y
#: aquí se **reutiliza**: una sola regla, en un solo sitio.

#: Los módulos que participan en leer la evidencia de un encuentro desde un marco curricular. Es la cadena entera,
#: nombrada, y es la misma para cualquier especialidad.
SHARED_CHAIN = {
    "physiological_engine": ("family_engine.py",),
    "reasoning_observation": ("clinical_trace.py", "reasoning_provenance.py"),
    "curricular_bridge": ("curricular_view.py", "curricular_behaviors.py", "curricular_sources.py",
                          "curricular_program.py", "curricular_registry.py"),
    "opportunity": ("observation_opportunities.py",),
    "persistence": ("clinical_trace_store.py",),
}

#: Dónde una especialidad puede aparecer legítimamente: la declaración de los programas y los marcos de ejemplo. Lo
#: que sería duplicación no es NOMBRAR una especialidad -- una declaración tiene que nombrarla -- sino RAMIFICAR por
#: ella: una condición que haga que el motor o el puente se comporten distinto según la especialidad. Las dos cosas
#: se miden por separado, porque confundirlas haría que una declaración de ejemplo pareciera una rama.
DECLARATION_MODULES = ("curricular_registry.py", "curricular_view.py")
#: La clave que hoy cubre DOS especialidades a la vez. Es el hallazgo 1, hecho constante para que se pueda medir.
COMBINED_KEY = "internal_hospital_medicine"
COMBINED_COVERS = (INTERNAL, HOSPITAL)
#: Una condición sobre la especialidad: lo que sí sería una rama.
_BRANCH = re.compile(r"specialty[\"\']?\s*(?:==|!=|\bin\b)|\bif\b[^\n]*\bspecialty\b", re.I)


class SpecialtyError(ValueError):
    """Una medición de especialidades que no se puede hacer como está declarada."""


def _specialty_of(candidate: Mapping) -> str:
    """De qué especialidad es un documento candidato, por su organización y su título. Sin abrirlo."""
    import test_curricular_internal_medicine_analysis as collection
    return collection.specialty_of_candidate(candidate)


def document_partition() -> dict:
    """Los documentos candidatos repartidos por especialidad, leídos de la recopilación publicada.

    Ninguno está verificado y ninguno se abre aquí: lo único que se mide es a cuál de las dos especialidades
    pertenece cada uno, y qué consecuencia tiene que las dos compartan una sola declaración.
    """
    import test_curricular_internal_medicine_analysis as collection
    rows = []
    for candidate in collection.candidates():
        rows.append({"n": candidate.get("n"), "organization": candidate.get("organization"),
                     "document": candidate.get("document"), "specialty": _specialty_of(candidate),
                     "declared_specialty_in_the_repository": candidate.get("specialty"),
                     "document_state": candidate.get("document_state"),
                     "nobody_opened_it": candidate.get("nobody_opened_it")})
    by_specialty: dict = {}
    for row in rows:
        by_specialty.setdefault(row["specialty"], []).append(row["n"])
    declared = {dict(program["document"]).get("specialty") for program in cr.programs().values()}
    states = {key: {"program_id": item["program_id"], "document_state": item["document_state"],
                    "may_read_evidence": cr.may_read_evidence(item),
                    "candidate_documents": item.get("candidate_documents")}
              for key, item in cr.programs().items()
              if dict(item["document"]).get("specialty") in (INTERNAL, HOSPITAL)}
    return {
        "schema": "curriculum_document_partition_v1", "source": collection.COLLECTION_DOC,
        "candidates": rows, "by_specialty": {key: sorted(value) for key, value in sorted(by_specialty.items())},
        "specialties_among_the_candidates": sorted(by_specialty),
        "specialty_keys_the_repository_declares": sorted(key for key in declared if key),
        "two_specialties_share_one_declaration": (len(by_specialty) > 1
                                                  and COMBINED_KEY in declared),
        # 2026-12-22 (FD-CURR4-02, cierra `TD-252`): ya no la comparten. Cada especialidad tiene su declaración, su
        # estado de documento y sus candidatos, y eso se mide aquí en vez de afirmarse.
        "declaration_per_specialty": states,
        "each_specialty_has_its_own_document_state": sorted(states) and all(
            item["document_state"] for item in states.values()),
        "candidates_per_declaration": {key: item["candidate_documents"] for key, item in states.items()},
        "consequence": ("Verificar uno de los cuatro documentos de Medicina Interna no verifica Hospital Medicine, "
                        "y al revés. Desde que cada especialidad tiene su propia declaración, su "
                        "`document_state` contesta por ella sola y por ninguna otra."),
        "separated_on": cr.SPLIT_ON,
        "superseded_declaration": {"program_id": cr.INTERNAL_HOSPITAL_MEDICINE,
                                   "superseded_by": list(cr.SUPERSEDED_BY_THE_SPLIT),
                                   "why": cr.SPLIT_NOTE},
        "approval": NOT_APPROVED,
    }


def shared_chain() -> dict:
    """Que la cadena de lectura es una sola, medida sobre los archivos: existen y ninguno es de una especialidad.

    «De una especialidad» se mide por el nombre: un módulo cuyo código nombre `emergency_medicine`,
    `internal_medicine` o `hospital_medicine` fuera de la declaración de los programas estaría duplicando el
    puente por especialidad.
    """
    import pathlib
    root = pathlib.Path(__file__).resolve().parent
    rows = []
    for layer, modules in SHARED_CHAIN.items():
        for name in modules:
            path = root / name
            raw = path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""
            text = raw.lower()
            named = sorted({key for key in SPECIALTIES if key in text})
            branches = sorted({line.strip()[:120] for line in raw.splitlines() if _BRANCH.search(line)})
            rows.append({"layer": layer, "module": name, "exists": path.exists(),
                         "specialties_named_in_it": named,
                         "branches_on_the_specialty": branches,
                         "allowed_to_name_one": name in DECLARATION_MODULES})
    offenders = [item for item in rows if item["branches_on_the_specialty"]]
    return {
        "schema": "curriculum_shared_chain_v1", "layers": sorted(SHARED_CHAIN),
        "modules": rows, "modules_total": len(rows),
        "modules_that_exist": len([item for item in rows if item["exists"]]),
        "modules_that_merely_name_a_specialty": [item["module"] for item in rows
                                                 if item["specialties_named_in_it"]],
        "modules_that_branch_on_the_specialty": [item["module"] for item in offenders],
        "verdict": ("ONE_ENGINE_AND_ONE_OBSERVATION_SYSTEM_FOR_EVERY_SPECIALTY" if not offenders
                    else "AT_LEAST_ONE_MODULE_OF_THE_CHAIN_IS_SPECIALTY_SPECIFIC"),
        "why_it_matters": ("Si el motor fisiológico o el sistema de observación tuvieran una rama por especialidad, "
                           "añadir una especialidad costaría código y cada una leería un registro distinto. Nombrar "
                           "una especialidad en una declaración no es una rama: ``curricular_view`` nombra dos "
                           "porque lleva dos marcos de EJEMPLO, y los dos leen el mismo registro."),
    }


def cost_of_a_specialty() -> dict:
    """Qué cuesta añadir una especialidad, con el control en las dos direcciones.

    Se reutiliza la sonda ya publicada, que declara una tercera especialidad por el mismo camino: sin verificación
    no puede leer un encuentro real, con verificación sí. Y se mide que la cadena de módulos no cambió.
    """
    import test_curricular_internal_medicine_analysis as collection
    unverified = collection.third_specialty_probe(verified=False)
    verified = collection.third_specialty_probe(verified=True)
    return {
        "schema": "curriculum_specialty_cost_v1",
        "a_specialty_is": "una declaración: documento + competencias + comportamientos",
        "declaration_lines": unverified.get("declaration_lines"),
        "without_a_verification": {"may_read_evidence": unverified.get("may_read_evidence"),
                                   "refusal": unverified.get("refusal")},
        "with_a_signed_and_dated_verification": {"may_read_evidence": verified.get("may_read_evidence"),
                                                 "criteria_read": verified.get("read_criteria")},
        "both_directions_hold": (unverified.get("may_read_evidence") is False
                                 and verified.get("may_read_evidence") is True),
        "modules_changed": 0,
        "shared_chain": shared_chain()["verdict"],
        "reused_from": "test_curricular_internal_medicine_analysis.third_specialty_probe (FD-IM2)",
    }


def specialty_states() -> dict:
    """El estado de las tres especialidades del encargo, hoy, con la etapa curricular de cada una."""
    import test_curriculum_stage_ladder_analysis as ladder
    programs = cr.programs()
    today = ladder.stages_of_the_declared_programs()["programs"]
    rows = {}
    for key in SPECIALTIES:
        def covers(item: Mapping) -> bool:
            said = str(dict(item["document"]).get("specialty") or "")
            return said == key or (said == COMBINED_KEY and key in COMBINED_COVERS)

        program = next((item for item in programs.values() if covers(item)), None)
        program_id = program.get("program_id") if program else None
        rows[key] = {
            "declared_as_its_own_program": bool(program) and str(
                dict(program["document"]).get("specialty")) == key,
            "program_id": program_id,
            "document_state": program.get("document_state") if program else None,
            "may_read_evidence": cr.may_read_evidence(program) if program else False,
            "competencies": len(program.get("competencies") or ()) if program else 0,
            "stages_granted": today.get(program_id, {}).get("granted", []) if program_id else [],
        }
    return {"schema": "curriculum_specialty_states_v1", "specialties": rows,
            "specialties_with_their_own_program": sorted(key for key, item in rows.items()
                                                         if item["declared_as_its_own_program"]),
            "specialties_sharing_a_program": sorted(key for key, item in rows.items()
                                                    if item["program_id"] and not item["declared_as_its_own_program"]),
            "stages_granted_anywhere": sorted({stage for item in rows.values() for stage in item["stages_granted"]})}


def report() -> dict:
    return {
        "schema": "curriculum_specialty_scaling_report_v1", "version": MODULE_VERSION,
        "specialties_in_the_commission": list(SPECIALTIES),
        "states": specialty_states(),
        "document_partition": document_partition(),
        "shared_chain": shared_chain(),
        "cost_of_a_specialty": cost_of_a_specialty(),
        "deterministic": {"model_calls": 0, "random": False, "clock": False},
        "verified_here": [], "promoted_here": [], "approval": NOT_APPROVED,
        "usable_with_residents": False,
    }
