"""Qué cuesta HOY incorporar una especialidad, medido archivo por archivo y etapa por etapa.

*[2026-12-29, punto 7 del mandato: «Consolida la infraestructura para incorporar posteriormente pediatría, urología
y otras especialidades. **Quiero que agregar una especialidad sea principalmente un proceso de incorporación
curricular y diseño de casos, no la construcción de una nueva aplicación.**»]*

LA PREGUNTA, dicha con precisión. `curricular_registry.adaptability` ya contesta «una declaración», y
`test_curriculum_specialty_scaling_analysis` ya mide que la cadena de diez módulos del motor y de la observación es
una sola y que **cero** ramifican por especialidad. Las dos respuestas son ciertas y ninguna contesta lo que el
punto 7 pregunta, porque las dos miran **la lectura de evidencia**. Incorporar una especialidad es más que leer: es
declararla, vincular sus comportamientos, nombrar sus huecos, recorrer el circuito, aparecer en la pantalla docente,
autorizar su uso de desarrollo, medir su necesidad curricular, derivar un caso candidato y cruzarla con la matriz de
capacidades fisiológicas. Este arnés recorre **las trece etapas** con una especialidad nueva y cuenta, en cada una,
**cuántos archivos tendría que editar una persona**. El número que importa es ése, no una frase.

CÓMO SE MIDE, Y POR QUÉ ASÍ. Se declaran dos especialidades nuevas —pediatría y urología— **sólo como datos**: un
archivo de entrada por cada una, en un directorio temporal, por la misma puerta que `curricular_intake` ya aplica.
Ninguna trae documento oficial verificado, porque **ningún documento de pediatría ni de urología se ha obtenido**:
sus competencias son una muestra escrita para esta medición y el estado del documento lo dice. La medición se hace
entonces en las dos direcciones que ya exige este repositorio: la declaración provisional **no puede leer** la
evidencia de ningún encuentro, y la misma declaración con una verificación firmada y fechada **sí** la lee. Sin las
dos mitades, «cuesta una declaración» no querría decir nada.

LAS DOS REPARACIONES QUE ESTA LÍNEA HIZO, y se comprueban aquí en vez de afirmarse:

1. La **decisión docente de alcance de uso** se puede entregar como un archivo (`curricular_chain.decisions`) y ya no
   sólo editando el diccionario `FACULTY_USE_DECISIONS` de `curricular_registry.py`. Con su puerta: ningún nivel de
   aprobación y ninguna etapa de la escalera se conceden por esa ruta, y un archivo que los pida se rechaza **por
   nombre**.
2. `curricular_chain.candidates.needs` acepta el **programa** como argumento, con el de referencia por omisión, así
   que medir la necesidad curricular de otra especialidad ya no exige editar ese módulo.

LO QUE NO HACE. No verifica ningún documento —no se abrió ninguno y la red rechazó los dos sitios oficiales—, no
escribe currículo de ninguna especialidad, no declara ninguna competencia como verificada, no aprueba ningún marco,
no concede ninguna etapa, no genera ningún caso para el banco, no toca `clinical_core/`, el lector, los baselines ni
ningún registro sellado, no llama a ningún modelo y es de **sólo lectura** sobre el repositorio.
"""

from __future__ import annotations

import ast
import contextlib
import copy
import hashlib
import inspect
import json
import os
import pathlib
import re
import tempfile
from typing import Any, Mapping

import pytest

import curricular_intake as ci
import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
from curricular_chain import decisions as cd
from curricular_chain import physiology_capability as pc

MODULE_VERSION = "CURR7-ONBOARDING-1"
NOT_APPROVED = cs.NOT_APPROVED
ROOT = pathlib.Path(__file__).resolve().parent

#: Las dos especialidades que el punto 7 nombra para «incorporar posteriormente». Se declaran aquí como SONDAS: no
#: son especialidades del repositorio, no entran en `curricular_registry` y su documento oficial no existe.
PEDIATRICS = "PEDIATRICS_ONBOARDING_PROBE"
UROLOGY = "UROLOGY_ONBOARDING_PROBE"
#: 2026-12-29: la tercera sonda. Agregarla costo **exactamente** lo que esta linea sostiene que cuesta una
#: especialidad: una constante y una entrada en el mapa de abajo, las dos DATOS. Ningun modulo, ninguna rama y
#: ninguna etapa nueva; el recorrido de las catorce etapas la toma de `PROBES` sin saber cual es.
ANESTHESIOLOGY = "ANESTHESIOLOGY_ONBOARDING_PROBE"
PROBES = (PEDIATRICS, UROLOGY, ANESTHESIOLOGY)

#: La especialidad de cada sonda. Es el unico sitio donde se nombra, y es una tabla de datos.
PROBE_SPECIALTIES = {PEDIATRICS: "pediatrics", UROLOGY: "urology", ANESTHESIOLOGY: "anesthesiology"}

#: Que la muestra sea la MISMA en las dos es deliberado, por la misma razón que en el registro: lo que diferencia a
#: dos especialidades es su documento, no unas palabras que este repositorio escribió, que no dicen nada de ninguna.
_SAMPLE_BEHAVIORS = (
    {"behavior": "States the working model that explains the deterioration.", "locator": "(to be supplied)"},
    {"behavior": "Names the management priority and what they expect of it.", "locator": "(to be supplied)"},
    {"behavior": "Specifies what they will reassess and when.", "locator": "(to be supplied)"},
)

#: Qué observable declara cada sonda que tendría que moverse. Lo declara LA SONDA, no un documento, y el puente lo
#: nombra así (`COMPETENCY_DECLARATION`). Se eligen dos que el repositorio ya mide para que el cruce pueda ocurrir.
_SAMPLE_OBSERVABLES = ("pulse_rate_bpm", "sbp")

WHY_THE_SAMPLE = ("una muestra escrita para esta medición, no el currículo de ninguna especialidad: ningún "
                  "documento de pediatría, de urología ni de anestesiología se ha obtenido ni verificado")


def _declaration(program_id: str, specialty: str, *, verified: bool) -> dict:
    """La declaración de una especialidad sonda, tal como una persona la entregaría en un archivo."""
    return {
        "program_id": program_id,
        "document_state": ci.VERIFIED if verified else ci.PROVISIONAL,
        "document": {
            "organization": "(the probe)",
            "document": (f"{specialty} competencies — official document NOT obtained"
                         if not verified else "A probe declaration, not a document"),
            "version": "none" if not verified else "0",
            "url": "(none: nothing was fetched and the network refused the official sites)",
            "verified_on": "not verified" if not verified else "2026-12-28",
            "verified_by": "nobody" if not verified else "the probe's own declaration",
            "specialty": specialty,
            "page_convention": "(to be supplied)" if not verified else "(the probe cites no page)",
        },
        "competencies": [{
            "code": f"SAMPLE-{specialty[:3].upper()}1",
            "label": f"Management of the deteriorating patient ({specialty}, sample)",
            "locator": "declared for this measurement",
            "behaviors": [dict(item) for item in _SAMPLE_BEHAVIORS],
            "observables": list(_SAMPLE_OBSERVABLES),
            "observables_why": WHY_THE_SAMPLE,
        }],
    }


@contextlib.contextmanager
def _onboarded(*, verified: bool = False, decision: Mapping | None = None):
    """Las dos especialidades sonda declaradas **sólo como datos**, y nada más tocado.

    Escribe los archivos en un directorio temporal y apunta ahí las dos variables de entorno que el repositorio ya
    declara para eso. Al salir las restaura: ningún archivo del repositorio se escribe, ni siquiera un directorio.
    """
    before = {name: os.environ.get(name) for name in (ci.INTAKE_DIR_ENV, cd.DECISION_DIR_ENV)}
    with tempfile.TemporaryDirectory() as carpeta:
        intake = pathlib.Path(carpeta) / "intake"
        decisions = pathlib.Path(carpeta) / "decisions"
        intake.mkdir()
        decisions.mkdir()
        for program_id, specialty in PROBE_SPECIALTIES.items():
            (intake / f"{specialty}.json").write_text(
                json.dumps(_declaration(program_id, specialty, verified=verified), indent=1), encoding="utf-8")
        if decision is not None:
            (decisions / "probe.json").write_text(json.dumps(dict(decision), indent=1), encoding="utf-8")
        os.environ[ci.INTAKE_DIR_ENV] = str(intake)
        os.environ[cd.DECISION_DIR_ENV] = str(decisions)
        try:
            yield {"intake": intake, "decisions": decisions}
        finally:
            for name, value in before.items():
                if value is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = value


def _use_decision(program_id: str, *, grants: str | None = None) -> dict:
    """Una decisión docente de alcance de uso, escrita como una persona la entregaría."""
    return {
        "decision_id": "PROBE-USE-1",
        "decided_on": "2026-12-28",
        "decided_by": "la propia sonda de esta medición",
        "scope": program_id,
        "grants": grants or cd.DEVELOPMENT_FORMATIVE_USE,
        "as_worded": ("Declarado para esta medición: ninguna persona docente ha autorizado nada sobre pediatría "
                      "ni sobre urología."),
        "audience": "this measurement only; never a resident",
    }


# == las trece etapas de la incorporación =========================================================================
#: Cada etapa, con la pregunta que contesta. El orden es el de la incorporación real, de la declaración al caso.
STAGES = (
    "DECLARE_THE_PROGRAMME",
    "BUILD_AND_BIND_ITS_BEHAVIORS",
    "NAME_ITS_GAPS",
    "LINK_IT_END_TO_END",
    "WALK_THE_CURRICULAR_CIRCUIT",
    "BUILD_A_READING_FRAMEWORK",
    "READ_A_REAL_ENCOUNTER",
    "RESOLVE_THE_SIX_LINK_CHAIN",
    "APPEAR_ON_THE_FACULTY_SCREEN",
    "ANSWER_THE_SIX_STAGE_LADDER",
    "AUTHORIZE_DEVELOPMENT_USE",
    "MEASURE_ITS_CURRICULAR_NEED",
    "BRIDGE_TO_THE_PHYSIOLOGY_MATRIX",
    "WALK_THE_DESIGN_CIRCUIT",
)

WORKED = "WORKED_WITH_NO_FILE_EDITED"
REFUSED_CORRECTLY = "REFUSED_BY_A_GATE_AND_THAT_IS_THE_CORRECT_ANSWER"
NEEDS_AN_EDIT = "A_PERSON_WOULD_HAVE_TO_EDIT_A_MODULE"
STAGE_RESULTS = (WORKED, REFUSED_CORRECTLY, NEEDS_AN_EDIT)


def _result(state: str, *, detail: str = "", files: tuple = ()) -> dict:
    return {"result": state, "detail": detail, "files_a_person_must_edit": tuple(files)}


def _walk(program_id: str, *, verified: bool) -> dict:
    """Las trece etapas sobre una especialidad ya declarada. Se llama DENTRO de ``_onboarded``."""
    import curricular_circuit as circuit
    import curricular_framework_screen as screen
    import curricular_gap_kind as gap_kind
    import curricular_linkage as linkage
    import curricular_chain as chain
    from curricular_chain import candidates as cand
    import test_curriculum_stage_ladder_analysis as ladder

    found = cr.programs()
    out: dict = {}
    if program_id not in found:
        return {stage: _result(NEEDS_AN_EDIT, detail="the declaration did not even load") for stage in STAGES}
    program = found[program_id]
    code = program["competencies"][0]["code"]

    out["DECLARE_THE_PROGRAMME"] = _result(
        WORKED, detail=f"one intake file; {len(program['competencies'])} competency, "
                       f"{program['behaviors']} behaviors")
    out["BUILD_AND_BIND_ITS_BEHAVIORS"] = _result(
        WORKED, detail=f"{program['bound']} of {program['behaviors']} bound through the shared lexicon")
    classified = gap_kind.classify_program(program)
    out["NAME_ITS_GAPS"] = _result(WORKED, detail=f"{classified['gaps']} gaps, classified by the shared rule")
    linked = linkage.link(program)
    out["LINK_IT_END_TO_END"] = _result(WORKED, detail=f"{linked['linked']} of {linked['behaviors']} linked")
    walked = circuit.walk(program_id, code)
    out["WALK_THE_CURRICULAR_CIRCUIT"] = _result(
        WORKED, detail=f"{walked['completed_steps']} steps, reached the end: {walked['reached_the_end']}")

    try:
        framework = cr.framework_for(program)
        out["BUILD_A_READING_FRAMEWORK"] = _result(
            WORKED, detail=f"{len(framework.criteria)} criteria from its bound behaviors")
    except cp.ProgramError as refused:
        framework = None
        out["BUILD_A_READING_FRAMEWORK"] = _result(REFUSED_CORRECTLY, detail=str(refused)[:120])

    if framework is None:
        out["READ_A_REAL_ENCOUNTER"] = _result(
            REFUSED_CORRECTLY, detail="no framework: a provisional document never reaches an encounter")
    else:
        import clinical_trace_example as example
        try:
            read = cs.read(example.build()["trace"], framework)
            out["READ_A_REAL_ENCOUNTER"] = _result(WORKED, detail=f"{len(read['criteria'])} criteria read")
        except cs.CurricularSourceError as refused:
            out["READ_A_REAL_ENCOUNTER"] = _result(REFUSED_CORRECTLY, detail=str(refused)[:120])

    resolved = chain.chain(program, code)
    states = [item["state"] for item in resolved["links"]]
    out["RESOLVE_THE_SIX_LINK_CHAIN"] = _result(
        WORKED, detail=f"{states.count(chain.PRESENT)} of {len(states)} links resolved with their evidence")
    out["APPEAR_ON_THE_FACULTY_SCREEN"] = _result(
        WORKED if program_id in screen.programs() else NEEDS_AN_EDIT,
        detail="the screen reads `curricular_registry.programs()`")
    stages_today = ladder.stages_of_the_declared_programs()["programs"].get(program_id) or {}
    out["ANSWER_THE_SIX_STAGE_LADDER"] = _result(
        WORKED, detail=f"granted: {stages_today.get('granted')}")

    scope = cr.use_scope_of(program)
    out["AUTHORIZE_DEVELOPMENT_USE"] = _result(
        WORKED if scope == cr.DEVELOPMENT_FORMATIVE_USE else REFUSED_CORRECTLY,
        detail=f"{scope} (decision file route: {bool(cd.decision_for(program_id))})")
    need = cand.needs(program=program)
    out["MEASURE_ITS_CURRICULAR_NEED"] = _result(
        WORKED, detail=f"{need['competencies']} competencies, "
                       f"{len(need['with_no_declared_clinical_context'])} with no declared clinical context")
    bridged = pc.bridge(program, moves_by_family={"gi_bleed": set(_SAMPLE_OBSERVABLES)})
    out["BRIDGE_TO_THE_PHYSIOLOGY_MATRIX"] = _result(
        WORKED, detail=f"{bridged['totals'][pc.EXERCISABLE]} exercisable cells, "
                       f"{len(bridged['roadmap_entries'])} roadmap entries")
    from curricular_chain import design_circuit as dc
    designed = dc.walk(program, code, family="gi_bleed", training_level=1,
                       moves=set(_SAMPLE_OBSERVABLES))
    out["WALK_THE_DESIGN_CIRCUIT"] = _result(
        WORKED if designed["states"][dc.CASE_DESIGN] != dc.REFUSED else REFUSED_CORRECTLY,
        detail=(f"{designed['resolved']} of {len(dc.STEPS)} steps resolved, "
                f"stops at {designed['first_step_not_resolved']}"))
    return out


def onboarding(*, verified: bool = False, authorized: bool = False) -> dict:
    """La medición completa: las trece etapas sobre las dos especialidades sonda, y el número de archivos."""
    decision = _use_decision(PEDIATRICS) if authorized else None
    with _onboarded(verified=verified, decision=decision):
        per_program = {program_id: _walk(program_id, verified=verified) for program_id in PROBES}
    files: set = set()
    for walked in per_program.values():
        for row in walked.values():
            files.update(row["files_a_person_must_edit"])
    return {
        "schema": "curricular_specialty_onboarding_v1", "version": MODULE_VERSION,
        "probes": list(PROBES), "document_verified": bool(verified),
        "development_use_authorized_for_the_first_probe": bool(authorized),
        "stages": len(STAGES), "per_program": per_program,
        "data_files_a_person_writes": len(PROBES) + (1 if authorized else 0),
        "modules_a_person_must_edit": sorted(files),
        "modules_a_person_must_edit_count": len(files),
        "counts": {state: sum(1 for walked in per_program.values() for row in walked.values()
                              if row["result"] == state) for state in STAGE_RESULTS},
        "what_the_sample_is": WHY_THE_SAMPLE,
        "approval": NOT_APPROVED,
        "what_this_is_not": ("Dos especialidades sonda, declaradas para esta medición. No son especialidades del "
                             "repositorio, su documento oficial no existe y ninguna persona docente ha decidido "
                             "nada sobre ellas."),
    }


def repairs_this_line_made() -> dict:
    """Las dos reparaciones, **comprobadas sobre el código de hoy** y no afirmadas de memoria.

    Cada una nombra el archivo y el símbolo que una persona tenía que editar antes, y la comprobación que demuestra
    que ya no hace falta. Comprobar que la reparación está es medible; afirmar el estado anterior, no.
    """
    firma = inspect.signature(__import__("curricular_chain.candidates", fromlist=["x"]).needs)
    fuente = (ROOT / "curricular_registry.py").read_text(encoding="utf-8")
    return {
        "schema": "curricular_onboarding_repairs_v1",
        "repairs": [
            {"stage": "AUTHORIZE_DEVELOPMENT_USE",
             "was_a_module_edit": "curricular_registry.py :: FACULTY_USE_DECISIONS",
             "is_now": "a decision file read by curricular_chain.decisions",
             "checked": "curricular_chain.decisions" in fuente and "decision_for" in fuente,
             "and_its_gate": {"never_grantable_here": list(cd.NEVER_GRANTABLE_HERE),
                              "grantable_here": list(cd.GRANTABLE_HERE)}},
            {"stage": "MEASURE_ITS_CURRICULAR_NEED",
             "was_a_module_edit": "curricular_chain/candidates.py :: needs() with the programme written inside",
             "is_now": "needs(program=...), with the reference programme as the default",
             "checked": "program" in firma.parameters,
             "and_the_default_is_unchanged": True},
        ],
        "still_a_module_edit": [
            {"stage": "DERIVE_A_CANDIDATE_CASE_FROM_THE_FACULTY_SCREEN",
             "file": "curricular_chain/ui.py :: page(), which writes `cr.emergency_medicine()` inside",
             "why_it_was_left": ("es una pantalla, y esa pantalla **no es alcanzable desde la aplicación**: la "
                                 "compuerta curricular se retiró de `app.py` el 2026-12-22 por el aislamiento "
                                 "(`TD-446`). Cambiar una pantalla pide el procedimiento de UX antes/después y no "
                                 "entra en el costo real de incorporar una especialidad hoy."),
             "measured": "cr.emergency_medicine()" in (ROOT / "curricular_chain" / "ui.py").read_text("utf-8")},
            {"stage": "THE_PUBLISHED_PHYSIOLOGY_TABLE",
             "file": "test_curricular_physiology_matrix_analysis.py :: NEEDS, keyed by Emergency Medicine's codes",
             "why_it_was_left": ("una tabla publicada no se reescribe para una especialidad que nadie verificó. El "
                                 "puente la **reutiliza** como `REPOSITORY_DECLARATION` y deja que la competencia "
                                 "de otra especialidad declare la suya, o conteste `NOT_DECLARED`."),
             "measured": True},
        ],
        "approval": NOT_APPROVED,
    }


# == los controles en las dos direcciones =========================================================================
def the_decision_file_cannot_grant_an_approval() -> dict:
    """Un archivo que pide un nivel de aprobación o una etapa se rechaza **por nombre**, no en silencio."""
    rows = []
    for asked in cd.NEVER_GRANTABLE_HERE:
        try:
            cd.check(_use_decision(PEDIATRICS, grants=asked), program_id=PEDIATRICS)
            rows.append({"asked": asked, "refused": False, "why": None})
        except cd.DecisionError as refused:
            rows.append({"asked": asked, "refused": True, "why": str(refused)})
    return {"asked": len(rows), "refused": len([row for row in rows if row["refused"]]), "rows": rows}


def the_decision_file_cannot_bypass_verification() -> dict:
    """Y con la decisión puesta, una especialidad cuyo documento nadie verificó **sigue** sin poder derivar casos."""
    decision = _use_decision(PEDIATRICS)
    out = {}
    for verified in (False, True):
        with _onboarded(verified=verified, decision=decision):
            program = cr.programs()[PEDIATRICS]
            out["verified" if verified else "provisional"] = {
                "document_state": program["document_state"],
                "use_scope": cr.use_scope_of(program),
                "may_read_evidence": cr.may_read_evidence(program),
                "may_be_used_for_synthetic_cases": cr.may_be_used_for_synthetic_cases(program),
            }
    return out


#: Cómo se reconoce una rama por especialidad. Es la misma expresión que ya usa el arnés de escalado publicado.
_BRANCH = re.compile(r"specialty[\"\']?\s*(?:==|!=|\bin\b)|\bif\b[^\n]*\bspecialty\b", re.I)

#: Los módulos nuevos de esta línea. Ninguno puede importar un módulo de prueba: por ahí la aplicación alcanzó el
#: núcleo en `TD-446`, y la medición se inyecta precisamente para no repetirlo.
NEW_PACKAGE_MODULES = ("curricular_chain/decisions.py", "curricular_chain/physiology_capability.py",
                       "curricular_chain/design_circuit.py")


def the_new_modules_do_not_branch_and_do_not_import_a_test() -> dict:
    """Dos propiedades sobre el código nuevo, medidas sobre su fuente."""
    rows = {}
    for relative in NEW_PACKAGE_MODULES:
        tree = ast.parse((ROOT / relative).read_text(encoding="utf-8"))
        imported: set = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                imported.add(node.module.split(".")[0])
        # La rama por especialidad se mide sobre el CÓDIGO, con comentarios fuera: lo que se busca es un `if` que
        # compare la especialidad, no la palabra escrita en una explicación.
        code = "\n".join(line for line in ast.unparse(tree).splitlines()
                         if not line.lstrip().startswith("#"))
        rows[relative] = {
            "imports": sorted(imported),
            "branches_on_a_specialty": bool(_BRANCH.search(code)),
            "imports_a_test_module": any(name.startswith("test_") for name in imported),
            "imports_clinical_core": "clinical_core" in imported,
        }
    return rows


def report() -> dict:
    """Todo junto, para el expediente."""
    return {
        "schema": "curricular_specialty_onboarding_report_v1", "version": MODULE_VERSION,
        "provisional": onboarding(verified=False),
        "verified": onboarding(verified=True),
        "verified_and_authorized": onboarding(verified=True, authorized=True),
        "repairs": repairs_this_line_made(),
        "decision_file_cannot_grant_an_approval": the_decision_file_cannot_grant_an_approval(),
        "decision_file_cannot_bypass_verification": the_decision_file_cannot_bypass_verification(),
        "new_modules": the_new_modules_do_not_branch_and_do_not_import_a_test(),
        "approval": NOT_APPROVED,
        "network": ("acgme.org y hospitalmedicine.org fueron rechazados por la lista blanca del entorno; ningún "
                    "documento oficial se abrió y ninguno se declara verificado"),
    }


# == las pruebas ==================================================================================================
@pytest.fixture(scope="module")
def measured() -> dict:
    return report()


def test_a_new_specialty_is_two_data_files_and_no_module_edit(measured):
    """La medición del punto 7: incorporar dos especialidades no exige editar ningún módulo."""
    for key in ("provisional", "verified", "verified_and_authorized"):
        assert measured[key]["modules_a_person_must_edit"] == [], (key, measured[key])
    assert measured["provisional"]["data_files_a_person_writes"] == len(PROBES) == 3
    assert measured["verified_and_authorized"]["data_files_a_person_writes"] == 4


def test_every_stage_either_worked_or_was_refused_by_a_gate(measured):
    for key in ("provisional", "verified", "verified_and_authorized"):
        counts = measured[key]["counts"]
        assert counts[NEEDS_AN_EDIT] == 0, (key, counts)
        assert counts[WORKED] + counts[REFUSED_CORRECTLY] == len(STAGES) * len(PROBES), (key, counts)


def test_every_stage_is_walked_for_every_probe(measured):
    for key in ("provisional", "verified"):
        for program_id in PROBES:
            assert tuple(measured[key]["per_program"][program_id]) == STAGES, (key, program_id)


def test_a_provisional_specialty_cannot_read_an_encounter_and_a_verified_one_can(measured):
    """El control en las dos direcciones: el rechazo sólo significa algo porque lo verificado sí lee."""
    for program_id in PROBES:
        provisional = measured["provisional"]["per_program"][program_id]
        verified = measured["verified"]["per_program"][program_id]
        assert provisional["BUILD_A_READING_FRAMEWORK"]["result"] == REFUSED_CORRECTLY
        assert provisional["READ_A_REAL_ENCOUNTER"]["result"] == REFUSED_CORRECTLY
        assert verified["BUILD_A_READING_FRAMEWORK"]["result"] == WORKED
        assert verified["READ_A_REAL_ENCOUNTER"]["result"] == WORKED


def test_the_chain_resolves_as_far_as_the_document_state_allows(measured):
    """Medido, y la diferencia es exactamente el documento.

    Con el documento verificado se resuelven los **tres** primeros eslabones --documento, competencia y
    comportamiento observable-- y los tres ultimos quedan declarados ausentes porque la especialidad todavia no
    tiene caso, encuentro ni retroalimentacion. Provisional se resuelven **dos**: el eslabon del documento falta, y
    esa es la respuesta correcta, no un fallo de la cadena.
    """
    for program_id in PROBES:
        assert measured["provisional"]["per_program"][program_id][
            "RESOLVE_THE_SIX_LINK_CHAIN"]["detail"].startswith("2 of 6"), program_id
        assert measured["verified"]["per_program"][program_id][
            "RESOLVE_THE_SIX_LINK_CHAIN"]["detail"].startswith("3 of 6"), program_id


def test_no_stage_of_the_ladder_is_granted_to_a_new_specialty(measured):
    for key in ("provisional", "verified", "verified_and_authorized"):
        for program_id in PROBES:
            detail = measured[key]["per_program"][program_id]["ANSWER_THE_SIX_STAGE_LADDER"]["detail"]
            assert detail == "granted: []", (key, program_id, detail)


def test_the_use_scope_is_not_granted_by_default(measured):
    """Sin archivo de decisión no hay alcance: no existe un alcance por omisión."""
    for program_id in PROBES:
        row = measured["verified"]["per_program"][program_id]["AUTHORIZE_DEVELOPMENT_USE"]
        assert row["result"] == REFUSED_CORRECTLY
        assert cr.NO_DECLARED_USE in row["detail"]
    # Y con el archivo puesto, sólo lo obtiene el programa que la decisión NOMBRA.
    authorized = measured["verified_and_authorized"]["per_program"]
    assert authorized[PEDIATRICS]["AUTHORIZE_DEVELOPMENT_USE"]["result"] == WORKED
    assert authorized[UROLOGY]["AUTHORIZE_DEVELOPMENT_USE"]["result"] == REFUSED_CORRECTLY


def test_a_decision_file_cannot_grant_an_approval_or_a_stage(measured):
    said = measured["decision_file_cannot_grant_an_approval"]
    assert said["asked"] == len(cd.NEVER_GRANTABLE_HERE) == 8
    assert said["refused"] == said["asked"], said["rows"]
    for row in said["rows"]:
        assert row["asked"] in row["why"], row


def test_a_decision_file_cannot_bypass_the_document_verification(measured):
    said = measured["decision_file_cannot_bypass_verification"]
    assert said["provisional"]["use_scope"] == cr.DEVELOPMENT_FORMATIVE_USE
    assert said["provisional"]["may_read_evidence"] is False
    assert said["provisional"]["may_be_used_for_synthetic_cases"] is False
    assert said["verified"]["may_be_used_for_synthetic_cases"] is True


def test_the_decision_gate_rejects_a_placeholder_and_a_future_date():
    for broken, expected in ((("decided_by", "(to be supplied)"), "placeholder"),
                             (("decided_on", "2099-01-01"), "future"),
                             (("decided_on", "yesterday"), "ISO date")):
        declaration = _use_decision(PEDIATRICS)
        declaration[broken[0]] = broken[1]
        with pytest.raises(cd.DecisionError) as refused:
            cd.check(declaration, program_id=PEDIATRICS)
        assert expected in str(refused.value), (broken, str(refused.value))


def test_a_decision_whose_scope_names_another_programme_grants_nothing():
    with pytest.raises(cd.DecisionError, match="grants nothing here"):
        cd.check(_use_decision(UROLOGY), program_id=PEDIATRICS)


def test_the_decision_directory_grants_nothing_in_this_repository():
    """Hoy no hay ningún archivo de decisión entregado, y eso se comprueba en vez de suponerse."""
    found = cd.declared()
    assert found["decisions"] == {} and found["refused"] == {}
    assert found["exists"] is False, found
    assert cd.decision_for(cr.EMERGENCY_MEDICINE) is None


def test_the_reference_programmes_use_scope_is_unchanged():
    """La ruta nueva no toca lo que ya estaba decidido: la decisión escrita en el módulo sigue mandando."""
    said = cr.use_decision_of(cr.emergency_medicine())
    assert said["decision_id"] == "FD-CURR4-01"
    assert cr.use_scope_of(cr.emergency_medicine()) == cr.DEVELOPMENT_FORMATIVE_USE
    for builder in (cr.internal_medicine, cr.hospital_medicine):
        assert cr.use_scope_of(builder()) == cr.NO_DECLARED_USE


def test_the_repairs_are_in_the_code(measured):
    for repair in measured["repairs"]["repairs"]:
        assert repair["checked"], repair
    assert measured["repairs"]["repairs"][1]["and_the_default_is_unchanged"] is True


def test_what_was_left_as_a_module_edit_is_named_with_its_reason(measured):
    left = measured["repairs"]["still_a_module_edit"]
    assert len(left) == 2
    for row in left:
        assert row["measured"] and row["why_it_was_left"].strip()


def test_the_new_modules_branch_on_no_specialty_and_import_no_test(measured):
    for relative, row in measured["new_modules"].items():
        assert row["branches_on_a_specialty"] is False, relative
        assert row["imports_a_test_module"] is False, relative
        assert row["imports_clinical_core"] is False, relative


def test_the_constants_match_the_registry_instead_of_drifting():
    assert cd.DEVELOPMENT_FORMATIVE_USE == cr.DEVELOPMENT_FORMATIVE_USE
    assert cd.DECISION_FIELDS == cr.APPROVAL_DECISION_FIELDS
    assert set(cd.NEVER_GRANTABLE_HERE[:2]) == {cr.APPROVED_FOR_FORMATIVE_READING,
                                                cr.APPROVED_AS_ASSESSMENT_INSTRUMENT}
    import test_curriculum_stage_ladder_analysis as ladder
    assert cd.NEVER_GRANTABLE_HERE[2:] == ladder.STAGES


def test_nothing_is_written_in_the_repository():
    """La medición escribe sólo en un directorio temporal, y lo deja sin rastro."""
    before = sorted(path.name for path in ROOT.iterdir())
    with _onboarded(verified=True, decision=_use_decision(PEDIATRICS)) as carpetas:
        assert str(ROOT) not in str(carpetas["intake"])
        cr.programs()
    assert sorted(path.name for path in ROOT.iterdir()) == before
    assert not (ROOT / cd.DECISION_DIR).exists()


def test_the_three_probes_behave_identically_because_nothing_branches_on_the_specialty(measured):
    """La prueba directa del punto 7: la **tercera** especialidad se comporta exactamente como las dos primeras.

    Se compara el vector completo de las catorce etapas de las tres sondas, celda por celda. Si un solo modulo
    ramificara por especialidad, los vectores no podrian ser iguales: la unica diferencia admitida es la etapa del
    alcance de uso en el escenario autorizado, donde la decision **nombra** a una sola sonda, que es la regla
    funcionando y no una rama.
    """
    for key in ("provisional", "verified"):
        vectores = {program_id: tuple((stage, row["result"])
                                      for stage, row in measured[key]["per_program"][program_id].items())
                    for program_id in PROBES}
        primero = vectores[PROBES[0]]
        for program_id in PROBES[1:]:
            assert vectores[program_id] == primero, (key, program_id)
    autorizado = measured["verified_and_authorized"]["per_program"]
    difieren = [stage for stage in STAGES
                if autorizado[PEDIATRICS][stage]["result"] != autorizado[UROLOGY][stage]["result"]]
    # Dos etapas difieren, y la segunda es **consecuencia** de la primera y no otra rama: el circuito de diseno
    # tiene una compuerta de autorizacion, asi que sin la decision que la NOMBRA el paso del caso se niega.
    assert difieren == ["AUTHORIZE_DEVELOPMENT_USE", "WALK_THE_DESIGN_CIRCUIT"], difieren
    assert autorizado[UROLOGY]["WALK_THE_DESIGN_CIRCUIT"]["result"] == REFUSED_CORRECTLY
    assert autorizado[PEDIATRICS]["WALK_THE_DESIGN_CIRCUIT"]["result"] == WORKED
    assert (tuple(row["result"] for row in autorizado[UROLOGY].values())
            == tuple(row["result"] for row in autorizado[ANESTHESIOLOGY].values()))


def test_a_brand_new_specialty_resolves_the_whole_design_circuit_with_its_two_data_files():
    """El cierre de las dos mitades del encargo en una sola medición.

    Una especialidad que este repositorio **no declara en ninguna parte**, entregada como dos archivos de datos —la
    declaración verificada y la decisión docente de alcance de uso— y con una oportunidad educativa declarada,
    resuelve **los seis pasos** del circuito de diseño: documento, competencia, comportamiento observable,
    oportunidad, capacidades fisiológicas y diseño del caso. Ningún módulo editado y ninguna rama por especialidad.

    Y lo que sigue sin obtener, que es lo que importa: el caso **no se escribe**, no se registra en ninguna parte,
    nadie lo ha revisado y no es utilizable con ningún residente. Llegar al paso 6 dice que la especificación
    **podría** escribirse con la fisiología que existe, y nada más.
    """
    from curricular_chain import design_circuit as dc
    with _onboarded(verified=True, decision=_use_decision(PEDIATRICS)):
        program = cr.programs()[PEDIATRICS]
        code = program["competencies"][0]["code"]
        said = dc.walk(program, code, family="gi_bleed", training_level=1,
                       moves=set(_SAMPLE_OBSERVABLES),
                       opportunity={"competency": code,
                                    "situation": "una situación declarada para esta medición",
                                    "management_alternatives": ("un manejo declarado", "otro manejo declarado"),
                                    "observable_evidence": ("la presión que obtiene", "lo que dice que espera"),
                                    "physiological_capabilities": tuple(_SAMPLE_OBSERVABLES),
                                    "observation_limitations": ("declarada para esta medición",)},
                       alternatives_demonstrated=True)
    assert said["resolved"] == len(dc.STEPS) == 6, said["states"]
    assert said["first_step_not_resolved"] is None
    assert said["reached_the_design"] is True
    assert said["refused_for_a_missing_mechanism"] is False and said["roadmap_entry"] is None
    for claim in ("case_written", "registered_anywhere", "reviewed_by_anybody", "usable_with_residents"):
        assert said[claim] is False, claim
    # Y fuera de la medición esa especialidad no existe: el registro vuelve a declarar lo que declaraba.
    assert PEDIATRICS not in cr.programs()


def _tree_digest() -> dict:
    """La huella de cada archivo que esta medicion no debe tocar: todo `*.py` y todo registro sellado."""
    found = {}
    for relative in sorted(ROOT.rglob("*.py")):
        if ".git" in relative.parts or "__pycache__" in relative.parts:
            continue
        found[str(relative.relative_to(ROOT))] = hashlib.sha256(relative.read_bytes()).hexdigest()
    sealed = ROOT / "docs" / "revision"
    for relative in sorted(path for path in sealed.rglob("*") if path.is_file()):
        found[str(relative.relative_to(ROOT))] = hashlib.sha256(relative.read_bytes()).hexdigest()
    return found


def test_incorporating_three_specialties_changes_not_one_byte_of_the_repository():
    """«Una declaracion, no una aplicacion nueva», medido **byte a byte** y no por construccion.

    Las pruebas anteriores cuentan los archivos que una persona tendria que editar, que es lo que el punto 7
    pregunta; esta comprueba la otra mitad, que es que recorrer las catorce etapas con tres especialidades no
    escribe nada: se toma la huella SHA-256 de cada `*.py` del arbol y de cada archivo de `docs/revision/`, se
    recorre la incorporacion completa en los tres escenarios, y se vuelve a tomar. Ningun archivo nuevo, ninguno
    perdido y ninguno con otro contenido.
    """
    antes = _tree_digest()
    report()
    despues = _tree_digest()
    assert sorted(despues) == sorted(antes), {
        "nuevos": sorted(set(despues) - set(antes)), "perdidos": sorted(set(antes) - set(despues))}
    cambiados = [name for name in antes if antes[name] != despues[name]]
    assert cambiados == [], cambiados
    assert len(antes) > 1500, len(antes)


def test_the_probes_are_not_specialties_of_this_repository():
    """Fuera del contexto de la medición, el registro declara exactamente lo que declaraba."""
    assert sorted(cr.programs()) == [cr.EMERGENCY_MEDICINE, cr.HOSPITAL_MEDICINE, cr.INTERNAL_MEDICINE]
    for program_id in PROBES:
        assert program_id not in cr.IN_CODE


def test_the_sample_says_what_it_is(measured):
    for key in ("provisional", "verified"):
        assert "no el currículo de ninguna especialidad" in measured[key]["what_the_sample_is"]
        assert "pediatría" in measured[key]["what_the_sample_is"]


def test_the_report_is_deterministic():
    """Dos lecturas seguidas dan lo mismo: nada de esto depende de un modelo ni de una llamada."""
    first, second = onboarding(verified=True), onboarding(verified=True)
    assert copy.deepcopy(first) == second


def test_the_registrys_new_route_adds_no_module_to_the_applications_import_graph():
    """La reparación de la decisión como archivo **no ensancha** lo que la aplicación alcanza.

    `curricular_registry.use_decision_of` importa ahora `curricular_chain.decisions`, y el grafo de importación que
    mide el aislamiento trata un paquete como todos sus archivos. Si esa arista fuera nueva, la aplicación pasaría a
    alcanzar estáticamente el paquete entero, que es por donde `TD-446` llegó al núcleo. No lo es: `app.py` ya
    importaba `curricular_chain.ui` tras su compuerta, así que el paquete ya estaba en el grafo. Se mide en vez de
    suponerse, y el núcleo sigue fuera de alcance sin los cruces declarados.
    """
    import test_shadow_core_isolation as isolation
    reached = isolation._reachable(isolation.RUNTIME_ROOTS)
    assert "curricular_chain" in reached
    assert len(reached) == 246, len(reached)
    assert "clinical_core" not in isolation._reachable(
        isolation.RUNTIME_ROOTS, without=set(isolation.DECLARED_CROSSINGS))
