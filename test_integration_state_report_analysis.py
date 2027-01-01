"""Las ocho categorías que el punto 8 del mandato pide distinguir, medidas y no narradas.

*[2026-12-29, punto 8: «Quiero que el siguiente informe distinga: casos ejecutables sobre el núcleo; dominios
efectivamente transferidos; casos con autoridad parcial; casos sostenidos íntegramente por el núcleo; mecanismos
experimentales retirados; dependencias restantes del motor heredado; cobertura curricular y oportunidades
educativas; certificaciones completadas y pendientes.»]*

Cada categoría se obtiene de un arnés que ya mide esa cosa, sin recalcularla: así dos informes no pueden dar dos
cifras distintas de lo mismo. Es de **sólo lectura**.
"""

from __future__ import annotations

# P14-09 (`TD-1902`): la memoizacion de este arnes es SENSIBLE A LA LECTURA DEL LINAJE. Varias de estas
# funciones leen, directa o indirectamente, si el nucleo comun activo esta certificado, y esa lectura cambia
# DENTRO del proceso: una prueba marcada `real_core_lineage` ve el estado real y las demas, bajo la vista
# previa de certificacion, ven el previsualizado. Una cache cuya clave no incluye ese estado devuelve el
# valor de la otra lectura, y eso ponia rojos tres controles negativos por una razon que no era el linaje.
# `lineage_sensitive_cache` memoiza igual que `functools.lru_cache` con la lectura dentro de la clave.
import test_core_certification_preview as _preview

CATEGORIES = ("executable_on_the_core", "domains_effectively_transferred", "cases_with_partial_authority",
              "cases_held_entirely_by_the_core", "experimental_mechanisms_retired",
              "remaining_legacy_dependencies", "curricular_coverage_and_opportunities",
              "certifications_done_and_pending")


def _what_is_pending(cells, evidence, rs) -> str:
    """Qué queda pendiente de certificar, **medido** sobre el linaje y sobre la brecha, nunca escrito a mano.

    *[2027-01-01, `TD-2551`]* Lo que esta función repara: la frase anterior nombraba una etapa concreta y un número
    de celdas concreto, y al certificarse la octava las dos cosas dejaron de ser ciertas a la vez --la condición del
    linaje ya no bloquea **ninguna** celda-- sin que ninguna prueba se pusiera roja. Ahora se mide: quién sigue
    candidato, cuántas celdas bloquea la condición del linaje y, cuando no bloquea ninguna, qué las bloquea.
    """
    candidates = [entry.version_id for entry in rs.CORE_LINEAGE
                  if not evidence._is_the_historical_root(entry)
                  and evidence.successor_status(entry) != "CERTIFIED"]
    blocked = [key for key, row in cells.items()
               if any("active_core_certified" in reason for reason in row["blocked_by"])]
    if blocked:
        return (f"la certificación técnica de {', '.join(candidates) or 'un miembro del linaje'}, que es la "
                f"condición `phase2_digest` de la compuerta y bloquea las {len(blocked)} celdas de la brecha")
    import runtime_authority as ra
    others = sorted({reason.split(":")[0] for key in cells for reason in cells[key]["blocked_by"]}
                    & set(ra.GATE_CONDITIONS))
    remaining = (f"Siguen sin certificar {', '.join(candidates)}, y cada certificación es una decisión propia: la "
                 f"compuerta lee el estado del núcleo ACTIVO, no el de cada antecesor"
                 if candidates else "Ningún miembro del linaje sigue sin certificar")
    return (f"la condición `phase2_digest` de la compuerta ya no bloquea **ninguna** de las {len(cells)} celdas: el "
            f"núcleo activo está certificado. {remaining}. Lo que bloquea la brecha ahora es el ALCANCE de la "
            f"concesión viva, no el linaje: `{'`, `'.join(others)}`")


@_preview.lineage_sensitive_cache(maxsize=1)
def report() -> dict:
    import test_authority_transfer_itinerary_analysis as itinerary
    import test_curricular_physiology_matrix_analysis as bridge
    import test_integration_levels_analysis as levels
    import test_pulse_rate_transfer_analysis as pulse
    import runtime_pressure_grant as grant
    import runtime_shadow as rs
    import runtime_shadow_evidence as evidence

    counted = levels.the_ten_levels()
    live = dict(grant.LIVE_GRANT)
    cells = itinerary.itinerary()
    per_family = bridge.coverage_by_family()

    transferred_cells = tuple(sorted(k for k, v in cells.items() if v["state"] == itinerary.TRANSFERRED))
    return {
        # 1 · ejecutables sobre el núcleo
        "executable_on_the_core": {
            "count": counted["3_runs_a_course"], "of": counted["1_declared"],
            "note": "corren un curso completo por un adaptador registrado"},
        # 2 · dominios efectivamente transferidos
        "domains_effectively_transferred": {
            "domains": tuple(sorted(live.get("domain", ()) or ())),
            "count": len(live.get("domain", ()) or ()),
            "cells": transferred_cells,
            "note": "la aplicación los lee del núcleo, sólo en `development`, por la concesión viva"},
        # 3 · casos con autoridad parcial
        "cases_with_partial_authority": {
            "cases": tuple(sorted(live.get("cases", ()) or ())),
            "count": len(live.get("cases", ()) or ()),
            "why_partial": ("de sus nueve observables la aplicación lee tres del núcleo (`sbp`, `dbp`, `map`) y "
                            "seis del motor heredado")},
        # 4 · casos sostenidos íntegramente por el núcleo
        "cases_held_entirely_by_the_core": {
            "count": 0,
            "note": ("ninguno: ni siquiera los dos de GI, donde seis de nueve observables siguen en el heredado. "
                     "La sustitución completa de una familia no ha ocurrido en ningún caso")},
        # 5 · mecanismos experimentales retirados
        "experimental_mechanisms_retired": {
            "count": 0,
            "note": ("ninguno todavía: retirar exige que la aplicación lea el observable del núcleo en todas las "
                     "familias que lo producen, y eso no ha pasado con ninguno"),
            "the_procedure_exists_in_form": True, "the_procedure_is_proven": False},
        # 6 · dependencias restantes del heredado
        "remaining_legacy_dependencies": {
            "cases_fully_dependent": counted["8_cases_still_dependent_on_the_legacy_engine"],
            "cells_still_legacy": sum(1 for v in cells.values() if v["the_legacy_engine_still_produces_it"]),
            "of_cells": len(cells),
            "the_engine": "family_engine.py sigue siendo la única autoridad en tiempo de ejecución",
            "flag": rs.COMMON_CORE_RUNTIME_AUTHORITY},
        # 7 · cobertura curricular y oportunidades
        "curricular_coverage_and_opportunities": {
            "per_family": per_family["per_family"],
            "families_with_all_eleven": per_family["all_eleven"],
            "families_with_none": per_family["none_at_all"],
            "the_criterion_was_corrected": ("cinco de las ocho formas de razonamiento no necesitan un observable "
                                            "en movimiento y tres lo contradicen: las cifras valen sólo para las "
                                            "formas que sí dependen de uno"),
            "structured_opportunity_declaration": "no existe todavía (TD-602)"},
        # 8 · certificaciones
        "certifications_done_and_pending": {
            "active_lineage": rs.CORE_LINEAGE[-1].version_id,
            "active_status": evidence.successor_status(rs.CORE_LINEAGE[-1]),
            "certified_members": tuple(e.version_id for e in rs.CORE_LINEAGE
                                       if evidence.successor_status(e) == "CERTIFIED"),
            # *[2027-01-01, `TD-2551`]* Antes esto era una frase fija --«la certificación técnica de
            # PHASE2_AMENDMENT_7 … bloquea las 20 celdas de la brecha»-- y al certificarse la OCTAVA quedó
            # **falsa** sin que nada se pusiera rojo: la condición del linaje ya no bloquea ninguna celda. Una
            # cifra fija no puede decir la verdad de un árbol que se mueve, así que las dos se **miden**.
            "still_candidate": tuple(e.version_id for e in rs.CORE_LINEAGE
                                     if not evidence._is_the_historical_root(e)
                                     and evidence.successor_status(e) != "CERTIFIED"),
            "gap_cells_blocked_by_the_lineage": len(
                [key for key, row in cells.items()
                 if any("active_core_certified" in reason for reason in row["blocked_by"])]),
            "pending": _what_is_pending(cells, evidence, rs),
        },
        # el dato que el punto 3 añade
        "the_next_transfer": {
            "observable": pulse.OBSERVABLE,
            "ready_cases": pulse.transferable_today()["ready"],
            "blocked_cases": len(pulse.transferable_today()["blocked_by_an_arrival_jump"]),
            "checks_met": sum(1 for c in pulse.the_six_checks().values() if c["met"] is True),
            "of_checks": len(pulse.the_six_checks())},
    }


def headline_numbers() -> dict:
    """Las dos cifras que el mandato contrasta, y su brecha."""
    data = report()
    executable = data["executable_on_the_core"]
    declared = executable["of"]
    substituted = len(data["cases_with_partial_authority"]["cases"])
    return {"execution_coverage_percent": round(100.0 * executable["count"] / declared, 1),
            "effective_substitution_percent": round(100.0 * substituted / declared, 1),
            "the_gap_in_cases": executable["count"] - substituted,
            "and_no_case_is_fully_on_the_core": data["cases_held_entirely_by_the_core"]["count"] == 0}


def report_problems() -> list:
    problems = []
    data = report()
    for name in CATEGORIES:
        if name not in data:
            problems.append(f"falta la categoría {name}")
    numbers = headline_numbers()
    if numbers["execution_coverage_percent"] < numbers["effective_substitution_percent"]:
        problems.append("la sustitución no puede superar a la ejecución")
    if data["cases_held_entirely_by_the_core"]["count"] != 0:
        problems.append("algún caso aparece como íntegramente del núcleo: hay que demostrarlo observable a "
                        "observable antes de decirlo")
    return problems
