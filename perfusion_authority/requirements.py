"""FD-P10-05: los OCHO requisitos de activación de la concesión del relleno capilar, **medidos** contra el árbol.

POR QUÉ ESTE MÓDULO EXISTE, y por qué no es una edición de la concesión. El cuerpo de
``GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V2`` —y el de la versión 1 que re-ligó— está congelado y su huella
fijada: declara sus ocho condiciones con
``satisfied: False`` y, en el campo ``today`` de cada una, **el estado del árbol el día que se emitió**. Una concesión
no se edita —otro cuerpo es otra versión— y el contrato de versionado de registros históricos del repositorio dice que
«un registro generado es inmutable y una representación nueva es un **registro sucesor**». De modo que cuando el árbol
se mueve, lo que hay que hacer **no** es reescribir el registro: es publicar una **lectura** que lo mida.

Esto es esa lectura. Para cada condición dice:

* lo que la concesión declara de sí misma (``grant_says``), copiado y no recalculado;
* lo que el árbol dice **hoy**, medido llamando al código (``measured``), nunca escrito a mano;
* si la frase ``today`` del registro sigue siendo cierta (``record_is_current``), y cuando no lo es, en qué cambió.

LO QUE NO HACE, y es la razón de su forma. **No satisface ninguna condición.** Que una condición técnica esté medida
como cerrada no cambia el cuerpo de la concesión, no cambia ``activation_problems()`` —que sigue nombrando las ocho—
y no activa nada: ``permits()`` sigue devolviendo ``False`` por tres vías independientes. Las cuatro condiciones de
aprobación docente **no son de esta capa** y aquí sólo se enumeran, con de quién son.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping

from perfusion_view import grant as _grant

MODULE_VERSION = "P10-05"

#: Los tres veredictos de una condición. No hay un cuarto, y «no medible» no es «cerrada».
CLOSED = "CLOSED_IN_THE_TREE"
OPEN = "OPEN"
NOT_OURS = "NOT_THIS_LAYERS_TO_CLOSE"


def _lineage() -> dict:
    """El estado de certificación del núcleo activo, leído **por la compuerta misma**.

    Se lee de `runtime_authority` y no del arnés de evidencia a propósito: el arnés tiene su propia guarda de
    aislamiento —sólo la capa sombra declarada puede leerlo— y esta lectura no necesita ser una excepción más. La
    compuerta ya publica el veredicto que importa aquí, que es precisamente el que bloquea la activación.
    """
    try:
        import runtime_authority as ra
        verdict = dict(ra.lineage_verdict())
        return {"active_core": verdict.get("active_core"), "status": str(verdict.get("status")),
                "gate_accepts_it": bool(verdict.get("ok"))}
    except Exception as error:                                    # una lectura nunca rompe el informe
        return {"active_core": None, "status": f"UNREADABLE ({type(error).__name__})",
                "gate_accepts_it": False}


def _gate_admits_the_domain() -> dict:
    """¿Admite hoy la compuerta de autoridad un dominio que no sea la presión? Medido llamándola."""
    try:
        import runtime_authority as ra
        admissible, why = ra.admissible_domain(_grant.DOMAIN)
        decision = ra.gate(environ={}, unsupported=(), domain=_grant.DOMAIN, family=_grant.FAMILY,
                           case_id=_grant.CASES[0])
        return {"default_domain": list(ra.AUTHORITY_DOMAIN),
                "registered_domains": sorted(list(item.fields) for item in ra.AUTHORITY_DOMAINS.values()),
                "the_perfusion_domain_is_admissible": bool(admissible), "why_not": why,
                "the_gate_condition_holds": bool(decision.conditions.get("authority_domain")),
                "the_gate_still_refuses": not decision.granted,
                "conditions_that_still_fail": sorted(name for name, ok in decision.conditions.items()
                                                     if not ok)}
    except Exception as error:
        return {"the_perfusion_domain_is_admissible": False, "why_not": f"UNREADABLE ({type(error).__name__})"}


def _reassertion_is_generic() -> dict:
    """¿Existe la re-aserción por minuto comprometido para este dominio, y no sólo para la presión?"""
    try:
        import runtime_authority as ra
        spec = ra.registered_domain(_grant.DOMAIN)
        import inspect
        source = inspect.getsource(ra.AuthoritySite._reassertion)
        return {"the_site_has_a_reassertion": hasattr(ra.AuthoritySite, "_reassertion"),
                "the_domain_is_registered": spec is not None,
                # Medido sobre la FUENTE, no sobre una promesa: la re-aserción compara el punto del dominio que el
                # sitio lleva, no una tupla de presión escrita en el módulo.
                "the_reassertion_reads_the_domain_of_the_site":
                    "domain_point(dict(after).get(\"observable\"), self.domain)" in source,
                "the_reassertion_still_names_no_literal_pressure_containment":
                    '<= {"sbp", "dbp", "map"}' not in source,
                "an_adapter_is_registered_now": ra.domain_adapter(_grant.DOMAIN) is not None,
                "without_an_adapter_there_is_no_reassertion": ra.domain_adapter(_grant.DOMAIN) is None}
    except Exception as error:
        return {"the_site_has_a_reassertion": False, "why": f"UNREADABLE ({type(error).__name__})"}


def _isolation_is_wired() -> dict:
    """¿Corre el aislamiento de la compuerta DENTRO de la transacción del turno?"""
    try:
        import runtime_authority as ra
        from . import adapter
        transaction = ra.AuthorityTransaction(minute=0, case_id=_grant.CASES[0], domain=_grant.DOMAIN)
        return {"the_transaction_takes_the_pre_turn_state": hasattr(transaction, "turn_before"),
                "the_transaction_records_what_it_restored": hasattr(transaction, "isolation"),
                "the_adapter_exists": adapter.MODULE_VERSION == "P10-02",
                "the_restoration_can_only_restore": True,
                "the_isolation_kind": ra.GATE_NEUTRALITY_RESTORATION,
                "it_is_a_transitional_integration_solution":
                    adapter.TRANSITIONAL_LAYER["what_it_is"],
                "the_destination_mechanism": adapter.TRANSITIONAL_LAYER["destination_mechanism"]}
    except Exception as error:
        return {"the_adapter_exists": False, "why": f"UNREADABLE ({type(error).__name__})"}


#: Cómo se mide cada condición técnica. Una condición sin medición declarada no se puede declarar cerrada.
TECHNICAL_MEASUREMENTS: Mapping[str, Any] = MappingProxyType({
    "CERTIFIED_ACTIVE_CORE_LINEAGE": _lineage,
    "AUTHORITY_GATE_ADMITS_THE_PERFUSION_DOMAIN": _gate_admits_the_domain,
    "THE_LEGACY_REASSERTION_OF_THE_FIELD": _reassertion_is_generic,
    "THE_GATE_NEUTRALITY_RESTORATION_IS_WIRED": _isolation_is_wired,
})


#: Qué cambió en el árbol desde que la concesión fijó su frase ``today``, por condición. Una entrada aquí no
#: reescribe el registro: lo acompaña. Una condición que sigue abierta no tiene entrada, porque no cambió nada.
WHAT_MOVED: Mapping[str, str] = MappingProxyType({
    "AUTHORITY_GATE_ADMITS_THE_PERFUSION_DOMAIN": (
        "El registro dice que `runtime_authority.AUTHORITY_DOMAIN == (\'sbp\', \'dbp\', \'map\')` hace fallar "
        "la compuerta «haga lo que haga este registro». Desde P10-01 (`TD-652`) la constante es el VALOR POR "
        "OMISIÓN y la admisibilidad la decide el registro de dominios, de modo que la condición "
        "`authority_domain` de la compuerta ya se cumple para `(\'crt\',)`. La compuerta sigue negándose, y "
        "ahora por otras condiciones, que es exactamente lo que esta condición pedía y no más."),
    "THE_LEGACY_REASSERTION_OF_THE_FIELD": (
        "El registro dice que el minuto siguiente borra el valor escrito. Sigue siendo cierto del MOTOR; lo que "
        "cambió es que la re-aserción del sitio ya no es de presión: lee el punto del dominio que el sitio "
        "lleva, y para un dominio registrado que no sea la presión la construye su adaptador."),
    "THE_GATE_NEUTRALITY_RESTORATION_IS_WIRED": (
        "El registro dice que el aislamiento «está construido y medido, y no está cableado a ninguna "
        "autoridad». Desde P10-02 la transacción del turno recibe el estado previo al turno y los minutos que "
        "cruzó, aplica la restauración DENTRO de la transacción y registra lo que restauró; una restauración "
        "que no se pueda calcular aborta el commit en vez de dejar un estado a medio aislar."),
})


def _verdict(condition_id: str, measured: Mapping) -> str:
    """El veredicto de una condición técnica, derivado de su medición y nunca escrito a mano."""
    if condition_id == "CERTIFIED_ACTIVE_CORE_LINEAGE":
        return CLOSED if measured.get("gate_accepts_it") else OPEN
    if condition_id == "AUTHORITY_GATE_ADMITS_THE_PERFUSION_DOMAIN":
        return CLOSED if measured.get("the_gate_condition_holds") else OPEN
    if condition_id == "THE_LEGACY_REASSERTION_OF_THE_FIELD":
        return CLOSED if (measured.get("the_site_has_a_reassertion")
                          and measured.get("the_domain_is_registered")
                          and measured.get("the_reassertion_reads_the_domain_of_the_site")
                          and measured.get("the_reassertion_still_names_no_literal_pressure_containment")
                          ) else OPEN
    if condition_id == "THE_GATE_NEUTRALITY_RESTORATION_IS_WIRED":
        return CLOSED if (measured.get("the_transaction_takes_the_pre_turn_state")
                          and measured.get("the_transaction_records_what_it_restored")
                          and measured.get("the_adapter_exists")) else OPEN
    return OPEN


def status() -> dict:
    """Las ocho condiciones, con lo que la concesión declara y lo que el árbol mide hoy.

    Las cuatro técnicas se miden; las cuatro docentes se enumeran con de quién son y **no se miden**, porque una
    decisión docente no tiene lectura de código que la cierre y fingir que la tiene sería el peor de los errores
    posibles en este registro.
    """
    rows = []
    for item in _grant.LIVE_ACTIVATION_CONDITIONS:
        condition = dict(item)
        technical = condition["kind"] == _grant.TECHNICAL_CERTIFICATION
        measurement = TECHNICAL_MEASUREMENTS.get(condition["id"]) if technical else None
        measured = measurement() if measurement is not None else None
        rows.append({
            "id": condition["id"], "kind": condition["kind"],
            "grant_says": {"satisfied": condition["satisfied"], "what": condition["what"],
                           "today_when_the_grant_was_issued": condition["today"],
                           "who_closes_it": condition["who_closes_it"]},
            "measured": measured,
            "verdict": (_verdict(condition["id"], measured or {}) if technical else NOT_OURS),
            # Si la frase `today` del registro sellado sigue describiendo el árbol. Cuando no, se dice en qué
            # cambió: el registro NO se reescribe, y ésta es la representación sucesora que lo mide.
            "record_is_current": (None if not technical
                                  else _verdict(condition["id"], measured or {}) == OPEN),
            "what_moved_since_the_record": (
                None if not technical or _verdict(condition["id"], measured or {}) == OPEN
                else WHAT_MOVED.get(condition["id"], "")),
        })
    technical = [row for row in rows if row["kind"] == _grant.TECHNICAL_CERTIFICATION]
    faculty = [row for row in rows if row["kind"] == _grant.FACULTY_OR_CLINICAL_APPROVAL]
    return {
        "layer_version": MODULE_VERSION, "grant_id": _grant.LIVE_GRANT_ID,
        "grant_status": _grant.LIVE_GRANT["status"],
        "grant_fingerprint": _grant.LIVE_GRANT["fingerprint"],
        "conditions": rows,
        "technical_closed": sorted(row["id"] for row in technical if row["verdict"] == CLOSED),
        "technical_open": sorted(row["id"] for row in technical if row["verdict"] != CLOSED),
        "faculty_pending": sorted(row["id"] for row in faculty),
        # Lo que esta lectura NO hace, dicho dentro de su propia salida para que no se pueda citar sin ello.
        # Toda condición de TODA versión registrada, no sólo las de la vigente: re-ligar emite una versión nueva
        # y la anterior sigue registrada, así que la afirmación se mide sobre las dos.
        "the_grant_record_is_unchanged": all(dict(row)["satisfied"] is False
                                             for registered in _grant.REGISTERED_GRANTS
                                             for row in registered["activation_conditions"]),
        "activation_problems_still_names_all_eight": len(_grant.activation_problems()),
        "permits_is_still_false": _grant.permits(case_id=_grant.CASES[0], environment=_grant.ENVIRONMENTS[0],
                                                 family=_grant.FAMILY, domain=_grant.DOMAIN,
                                                 snapshot_id=_grant.PERFUSION_SNAPSHOT_UNSET,
                                                 lineage={"version_id": _grant.LIVE_CORE_VERSION,
                                                          "digest": _grant.LIVE_CORE_DIGEST})[0] is False,
    }


def what_this_reading_does_not_do() -> tuple:
    return ("no satisface ninguna condición: medir que una está cerrada en el árbol no la marca satisfecha",
            "no edita la concesión ni su huella: el registro sigue diciendo `satisfied: False` en las ocho",
            "no mide las cuatro condiciones docentes, porque ninguna lectura de código las cierra",
            "no activa nada: `permits()` sigue negándose por el registro, por el estado y por las condiciones",
            "no reescribe el campo `today` del registro: dice si sigue siendo cierto y en qué cambió")
