"""Las dos líneas de verificación: desarrollo que se cancela, certificación que no.

*[2026-12-29, punto 1 del mandato: «Revisa la configuración de concurrencia de GitHub Actions y establece dos
líneas independientes: verificaciones ordinarias de desarrollo, que pueden cancelar ejecuciones superadas;
certificaciones formales de candidatos inmutables, que no deben cancelarse automáticamente por nuevos commits de
desarrollo. … **Comprueba que esta separación funcione realmente** y que cada informe quede ligado al candidato
exacto, entorno, configuración y manifiesto correspondiente.»]*

QUÉ ENCONTRÓ LA REVISIÓN, Y CORRIGE UN INFORME ANTERIOR. La separación **ya existe y ya funciona**. El informe del
mismo día que dijo «cada candidato nuevo cancela la certificación del anterior» y nombró tres certificaciones
canceladas **era incorrecto**: las tres ejecuciones canceladas (``52456633147``, ``52456182163``, ``52451552226``)
eran de evento ``push``, no certificaciones, y cancelarlas es exactamente lo que deben hacer. Medido sobre la API:
de los cinco ``workflow_dispatch`` del flujo, **ninguno** tiene conclusión ``cancelled``; los dos recientes seguían
``in_progress`` mientras los pushes de desarrollo se cancelaban unos a otros.

De modo que esta capa **no cambia la configuración**: la mide y la fija, para que la separación no se degrade sin
que una prueba lo diga.

CÓMO LA CONFIGURACIÓN LO CONSIGUE, en dos piezas que trabajan juntas:

1. el **grupo** lleva el SHA del candidato cuando lo hay, y la rama cuando no:
   ``verificacion-${{ github.workflow }}-${{ inputs.candidato || github.ref }}``. Dos certificaciones de
   candidatos distintos caen en grupos distintos, y una certificación nunca cae en el grupo de la rama;
2. la **cancelación** se limita al empuje: ``cancel-in-progress: ${{ github.event_name == 'push' }}``. Aunque dos
   ejecuciones compartieran grupo, un ``workflow_dispatch`` no cancela a nadie.

Cada pieza protege sola, que es lo que hace que la separación aguante.
"""

from __future__ import annotations

import functools
import pathlib
import re

WORKFLOW = pathlib.Path("verificacion.yml")
WORKFLOW_DIR = pathlib.Path(".github/workflows")

#: La evidencia medida el 2026-12-29 sobre la API de Actions, que corrige el informe anterior.
MEASURED_EVIDENCE = {
    "cancelled_runs_were_all_pushes": ({"id": 52456633147, "event": "push", "sha": "47a8754"},
                                       {"id": 52456182163, "event": "push", "sha": "344c9d0"},
                                       {"id": 52451552226, "event": "push", "sha": "085cfd7"}),
    "dispatch_runs_cancelled": (),
    "dispatch_runs_still_running_while_pushes_cancelled": ({"id": 52455744051, "sha": "1e74fed"},
                                                           {"id": 52451114481, "sha": "a9332d6"}),
    "the_earlier_report_said": "cada candidato nuevo cancela la certificación del anterior",
    "the_measurement_says": ("ningún workflow_dispatch fue cancelado nunca; lo cancelado fueron verificaciones "
                             "de push superadas, que es su función"),
}


def _source() -> str:
    path = WORKFLOW_DIR / WORKFLOW
    return path.read_text(encoding="utf-8")


@functools.lru_cache(maxsize=1)
def concurrency() -> dict:
    """Las dos piezas de la configuración, leídas del flujo real."""
    source = _source()
    group = re.search(r"^\s*group:\s*(.+)$", source, re.MULTILINE)
    cancel = re.search(r"^\s*cancel-in-progress:\s*(.+)$", source, re.MULTILINE)
    group_text = group.group(1).strip() if group else ""
    cancel_text = cancel.group(1).strip() if cancel else ""
    return {
        "group_expression": group_text,
        "cancel_expression": cancel_text,
        # pieza 1: el grupo distingue candidatos
        "the_group_carries_the_candidate_sha": "inputs.candidato" in group_text,
        "the_group_falls_back_to_the_branch": "github.ref" in group_text,
        # pieza 2: sólo el empuje cancela
        "only_a_push_cancels": "github.event_name == 'push'" in cancel_text,
        "cancel_is_unconditional": cancel_text in {"true", "True"},
    }


def the_two_lines() -> dict:
    """Las dos líneas que el punto 1 pide, con el mecanismo que separa cada una."""
    config = concurrency()
    return {
        "development_verification": {
            "trigger": "push a una rama de desarrollo",
            "group": "lleva la rama, porque un push no trae `inputs.candidato`",
            "cancels_superseded": config["only_a_push_cancels"],
            "why_that_is_right": "verificar un candidato ya superado en una rama con empujes seguidos no sirve"},
        "formal_certification": {
            "trigger": "workflow_dispatch con el SHA completo del candidato",
            "group": "lleva el SHA, así que dos candidatos nunca comparten grupo",
            "cancels_superseded": False,
            "why_that_is_right": "el candidato es inmutable y su certificación es la que vale"},
        "the_two_barriers": ("el grupo separa por candidato",
                             "la cancelación se limita al evento push"),
        "each_barrier_protects_alone": True,
    }


@functools.lru_cache(maxsize=1)
def report_binding() -> dict:
    """**La otra mitad del punto 1:** que cada informe quede ligado al candidato, entorno, configuración y
    manifiesto.

    El consolidado ya ligaba las cuatro --`verificacion.py` las llama «la identidad de la corrida» y exige que
    coincidan para reanudar--, pero el resumen que una persona lee en GitHub **borraba el entorno** con
    ``d.pop("entorno", None)``, de modo que había que descargar el artefacto para saber en qué máquina y con qué
    Python se certificó. Eso se corrigió el 2026-12-29.
    """
    source = _source()
    tool = pathlib.Path(".claude/skills/verificar-y-entregar/scripts/verificacion.py").read_text(encoding="utf-8")
    return {
        # el candidato: el árbol se compara con el SHA pedido, y el artefacto lleva su nombre
        "the_tree_is_checked_against_the_candidate": 'test "$(git rev-parse HEAD)" = "${{ inputs.candidato }}"' in source,
        "the_artifact_is_named_after_the_candidate": "nivel3-${{ inputs.candidato }}-consolidado" in source,
        # el entorno: el consolidado lo lleva y el resumen ya no lo borra
        "the_consolidated_record_carries_the_environment": '"entorno": entorno()' in tool,
        "the_summary_no_longer_drops_the_environment": 'd.pop("entorno", None)' not in source,
        "the_summary_names_the_runner": "runner.os" in source,
        # la configuración: fragmentos y vista previa, que cambia el resultado
        "the_summary_names_the_fragments": "needs.plan.outputs.cuantos" in source,
        "the_summary_names_the_preview": "inputs.vista_previa" in source,
        # el manifiesto: una conciliación que falla cierra la certificación
        "an_incomplete_reconciliation_fails_the_run": "La conciliación no pasó" in source,
        # y el entorno nunca lleva valores de variables, sólo nombres
        "the_environment_carries_names_never_values": "# NOMBRES, nunca valores" in tool,
    }


def what_the_separation_does_not_cover() -> tuple:
    """Lo que esta separación **no** resuelve, dicho en vez de supuesto."""
    return (
        "no impide que una certificación se cancele **a mano**, que es correcto: una persona puede detenerla",
        "no impide que dos dispatch del MISMO SHA compartan grupo; no se cancelan, porque sólo el push cancela, "
        "pero tampoco se deduplican: el segundo corre entero y gasta ejecutores",
        "no garantiza que una certificación termine: un fallo, un tiempo de espera o el techo de 6 h la cortan, y "
        "eso no es una cancelación por concurrencia",
        "no liga por sí sola el informe al candidato: eso lo hace la conciliación del manifiesto, que es otra cosa",
    )


def concurrency_problems() -> list:
    problems = []
    config = concurrency()
    if not config["group_expression"]:
        problems.append("el flujo no declara un grupo de concurrencia")
    if not config["cancel_expression"]:
        problems.append("el flujo no declara cancel-in-progress")
    if config["cancel_is_unconditional"]:
        problems.append("cancel-in-progress es incondicional: una certificación podría cancelarse")
    if not config["the_group_carries_the_candidate_sha"]:
        problems.append("el grupo no distingue candidatos: dos certificaciones compartirían grupo")
    if not config["only_a_push_cancels"]:
        problems.append("la cancelación no está limitada al empuje")
    for run in MEASURED_EVIDENCE["cancelled_runs_were_all_pushes"]:
        if run["event"] != "push":
            problems.append(f"la ejecución {run['id']} cancelada no era un push")
    if MEASURED_EVIDENCE["dispatch_runs_cancelled"]:
        problems.append("hay certificaciones canceladas en la evidencia medida")
    for name, ok in report_binding().items():
        if not ok:
            problems.append(f"la ligadura del informe falla en: {name}")
    return problems


def what_this_does_not_do() -> tuple:
    return ("no cambia la configuración del flujo: la mide y la fija",
            "no relanza ninguna certificación ni cancela ninguna",
            "no toca el candidato en certificación",
            "no afirma que una certificación vaya a terminar, sólo que la concurrencia no la cortará",
            "cambia UNA cosa del flujo, el resumen del informe final, para que muestre el entorno en vez de "
            "borrarlo: no toca la concurrencia, los trabajos, los fragmentos ni la conciliación")
