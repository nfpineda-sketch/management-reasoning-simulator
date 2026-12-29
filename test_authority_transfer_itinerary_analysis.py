"""El itinerario para que lo que el núcleo ya calcula pase a ser la fuente de lo que la aplicación muestra.

*[2026-12-29, punto 1 del mandato, la prioridad principal: «tenemos 64,5 % de cobertura de ejecución, pero
solamente 6,5 % de sustitución efectiva. **Debemos comenzar a cerrar esa brecha.** … Identifica, para cada familia
y cada observable: qué calcula actualmente el núcleo; qué lee efectivamente la aplicación; qué sigue produciendo el
motor heredado; qué impide transferir la autoridad; qué certificaciones, validaciones o decisiones necesita esa
transferencia; cómo se retira posteriormente la implementación heredada. … **No impongas como requisito previo
resolver toda la fisiología del paciente para avanzar con un dominio que ya tenga condiciones suficientes de
aceptación.**»]*

Tras resolver `TD-597` la brecha es mayor: **80,6 % de ejecución contra 6,5 % de sustitución**. Esta capa **sólo
lee**: no transfiere nada, no abre ninguna concesión y no toca ninguna bandera.

LAS DIEZ CONDICIONES DE LA COMPUERTA, leídas de ``runtime_authority.gate``: ``authority_flag``,
``approved_snapshot``, ``family_and_case``, ``environment``, ``authority_domain``, ``no_pilot``,
``no_unsupported_action``, ``layer_version``, ``explicit_development_grant`` y ``phase2_digest`` --cuyo motivo, cuando el núcleo activo
no está certificado, es ``active_core_certified``--. Una transferencia no es una bandera: es cumplir las diez.
"""

from __future__ import annotations

import functools

#: Las diez claves que ``runtime_authority.gate`` devuelve de verdad. ``active_core_certified`` **no** es una de
#: ellas: es el texto del motivo con que ``phase2_digest`` se niega cuando el núcleo activo no está certificado.
#: Confundir el motivo con la clave haría que nadie pudiera verificar la condición por su nombre.
GATE_CONDITIONS = ("authority_flag", "approved_snapshot", "family_and_case", "environment", "authority_domain",
                   "no_pilot", "no_unsupported_action", "layer_version", "explicit_development_grant",
                   "phase2_digest")
#: El motivo que `phase2_digest` da cuando el linaje activo es candidato.
LINEAGE_REFUSAL = "active_core_certified"

#: Los estados de una celda del itinerario.
TRANSFERRED = "THE_APP_ALREADY_READS_THE_CORE"
READY = "READY_TO_TRANSFER_PENDING_ONLY_A_DECISION"
NEEDS_PHYSICS = "THE_CORE_DOES_NOT_PRODUCE_IT_YET"
NEEDS_READING = "THE_CORE_PRODUCES_IT_AND_NOTHING_READS_IT"

#: Los observables del núcleo que la aplicación muestra, y el nombre con que la concesión los nombra.
DOMAIN = ("sbp", "dbp", "map", "pulse_rate_bpm", "respiratory_rate", "spo2", "crt_s", "lactate",
          "consciousness_level")


@functools.lru_cache(maxsize=1)
def _produced() -> dict:
    """Qué observable produce el núcleo en cada familia, medido con y sin los escritores de la familia."""
    import test_concurrent_mechanisms_analysis as concurrent
    out = {}
    for key, row in concurrent.writers_that_are_silent_in_the_observables().items():
        if "error" in row:
            continue
        family = key.split(":", 1)[0]
        out.setdefault(family, set()).update(row["observables_it_moves"])
    return {family: frozenset(names) for family, names in out.items()}


@functools.lru_cache(maxsize=1)
def _live_grant() -> dict:
    import runtime_pressure_grant as grant
    live = dict(grant.LIVE_GRANT)
    return {"grant_id": live.get("grant_id"), "cases": frozenset(live.get("cases", ()) or ()),
            "domain": frozenset(live.get("domain", ()) or ()),
            "environments": frozenset(live.get("environments", ()) or ())}


def _lineage_is_certified() -> bool:
    import runtime_shadow as rs
    import runtime_shadow_evidence as evidence
    return evidence.successor_status(rs.CORE_LINEAGE[-1]) == "CERTIFIED"


def itinerary() -> dict:
    """Una celda por familia y observable, con las seis columnas que el punto 1 pide."""
    import runtime_shadow_families as fam
    produced = _produced()
    grant = _live_grant()
    certified = _lineage_is_certified()
    rows = {}
    for family in sorted(fam.ADAPTERS.keys()):
        makes = produced.get(family, frozenset())
        cases = frozenset(fam.ADAPTERS[family].cases)
        for observable in DOMAIN:
            core_makes_it = observable in makes
            app_reads_it = bool(observable in grant["domain"] and cases & grant["cases"])
            if app_reads_it:
                state, blocked_by = TRANSFERRED, ()
            elif not core_makes_it:
                state = NEEDS_PHYSICS
                blocked_by = ("el núcleo no produce este observable en esta familia",)
            else:
                blocked = []
                if observable not in grant["domain"]:
                    blocked.append(f"authority_domain: la concesión viva cubre {sorted(grant['domain'])}")
                if not (cases & grant["cases"]):
                    blocked.append(f"family_and_case: la concesión viva nombra {sorted(grant['cases'])}")
                if not certified:
                    blocked.append("phase2_digest (motivo active_core_certified): el núcleo activo es CANDIDATE")
                state = READY if not blocked else NEEDS_READING
                blocked_by = tuple(blocked)
            rows[f"{family}:{observable}"] = {
                "family": family, "observable": observable,
                # 1 · qué calcula el núcleo
                "the_core_computes_it": core_makes_it,
                # 2 · qué lee la aplicación
                "the_app_reads_it_from_the_core": app_reads_it,
                # 3 · qué sigue produciendo el heredado
                "the_legacy_engine_still_produces_it": not app_reads_it,
                # 4 · qué impide transferir
                "blocked_by": blocked_by,
                # 5 · qué necesita la transferencia
                "the_transfer_needs": _what_the_transfer_needs(observable, family, core_makes_it, certified),
                # 6 · cómo se retira el heredado
                "how_the_legacy_is_retired": ("no se retira por familia: se retira por observable, cuando la "
                                              "aplicación lee ese observable del núcleo en TODAS las familias que "
                                              "lo producen y ninguna pantalla conserva la ruta heredada"),
                "state": state}
    return rows


def _what_the_transfer_needs(observable: str, family: str, core_makes_it: bool, certified: bool) -> tuple:
    needs = []
    if not core_makes_it:
        needs.append("fisiología: que algún escritor de la familia mueva este observable (entrada del roadmap)")
        return tuple(needs)
    if not certified:
        needs.append("certificación técnica del linaje activo: hoy es CANDIDATE y `phase2_digest` se niega")
    needs.append("una concesión versionada que nombre esta familia, este caso y este observable")
    needs.append("una instantánea de parámetros aprobada para desarrollo en esta familia")
    needs.append("una revisión docente de trayectorias de esta familia con este observable al mando")
    return tuple(needs)


def the_next_domain_ready() -> dict:
    """**La pregunta del mandato: qué dominio ya tiene condiciones suficientes, sin resolver toda la fisiología.**"""
    rows = itinerary()
    by_observable = {}
    for row in rows.values():
        slot = by_observable.setdefault(row["observable"], {"produced_in": [], "read_in": []})
        if row["the_core_computes_it"]:
            slot["produced_in"].append(row["family"])
        if row["the_app_reads_it_from_the_core"]:
            slot["read_in"].append(row["family"])
    ranked = sorted(((name, len(slot["produced_in"]), len(slot["read_in"]))
                     for name, slot in by_observable.items()), key=lambda item: (-item[1], item[0]))
    return {"by_observable": {name: {"produced_in_families": sorted(set(slot["produced_in"])),
                                     "read_in_families": sorted(set(slot["read_in"]))}
                              for name, slot in sorted(by_observable.items())},
            "ranked_by_how_many_families_produce_it": ranked,
            "the_recommendation": ranked[0][0] if ranked else None,
            "why": "el observable que más familias ya producen es el que menos fisiología nueva necesita para "
                   "transferirse, y transferirlo no exige resolver el resto del paciente"}


def counts() -> dict:
    rows = itinerary()
    return {"cells": len(rows),
            **{state: sum(1 for r in rows.values() if r["state"] == state)
               for state in (TRANSFERRED, READY, NEEDS_PHYSICS, NEEDS_READING)}}


def itinerary_problems() -> list:
    problems = []
    rows = itinerary()
    for key, row in rows.items():
        if row["state"] != TRANSFERRED and not row["blocked_by"]:
            problems.append(f"{key}: no transferido y sin bloqueo nombrado")
        if row["the_app_reads_it_from_the_core"] and row["the_legacy_engine_still_produces_it"]:
            problems.append(f"{key}: no puede leerse del núcleo y del heredado a la vez")
        if not row["the_transfer_needs"]:
            problems.append(f"{key}: sin requisitos de transferencia")
    return problems


def what_this_itinerary_does_not_do() -> tuple:
    return ("no transfiere ninguna autoridad: sólo lee el estado actual",
            "no abre ninguna concesión ni toca ninguna bandera",
            "no elige ningún parámetro ni aprueba ninguna instantánea",
            "no dice que un observable esté clínicamente bien, sólo que el núcleo lo produce",
            "no reemplaza la revisión docente de trayectorias que cada transferencia necesita")
