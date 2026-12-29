"""La compuerta de ESCRITURA del balance intravascular: apagada por omisión y fallando cerrado.

QUÉ GUARDA. Que un valor derivado del balance intravascular efectivo **no** pueda escribirse en el campo vivo de
ningún observable mientras la doble autoridad siga siendo posible. Es el mismo patrón que
`perfusion_view.write_problems()`: una lista de motivos en la que **cada uno basta por sí solo**, y que hoy nunca
está vacía, de modo que `may_write()` es **siempre `False`**.

QUÉ NO GUARDA. Nada de lo que esta capa LEE: leer es gratis y no cambia nada. La compuerta es del lado de la
escritura, que es el único sitio donde un segundo motor podría hablar del mismo tejido en la misma pantalla.

EL INTERRUPTOR. `MRS_PHASE9_INTRAVASCULAR_BALANCE`; sólo `on` lo enciende, cualquier otra cosa —ausente, vacío, mal
escrito— es `off`. Encenderlo **no** concede nada: los motivos permanentes siguen ahí.
"""
from __future__ import annotations

import math
import os
from typing import Any, Mapping, Sequence

LAYER_VERSION = "P9-BALANCE-1"
SWITCH = "MRS_PHASE9_INTRAVASCULAR_BALANCE"
MODE_ON, MODE_OFF = "on", "off"

#: Las ocho cantidades que una escritura del balance podría tocar y ninguna más. Se importa del módulo que las
#: declara, no se vuelve a escribir: dos listas de ocho serían dos verdades.
from .quantities import KEYS as EIGHT_KEYS                                                  # noqa: E402

#: Los motivos PERMANENTES hoy. Cada uno basta por sí solo y ninguna configuración los quita.
NO_GRANT = "no_grant_names_the_intravascular_balance_domain"
LINEAGE_NOT_CERTIFIED = "the_active_core_lineage_is_not_certified"
NO_APPROVED_RETENTION_MAGNITUDE = "no_clinically_approved_magnitude_for_the_retention_of_each_route"
NO_REVIEWED_TRAJECTORY = "no_faculty_reviewed_trajectory_with_the_balance_in_command"
PERMANENT = (NO_GRANT, LINEAGE_NOT_CERTIFIED, NO_APPROVED_RETENTION_MAGNITUDE, NO_REVIEWED_TRAJECTORY)

#: Los motivos ESTRUCTURALES: muerden según lo que la escritura traiga, y se demuestran uno a uno con un control
#: positivo que quita los permanentes.
OUTSIDE_THE_EIGHT = "the_write_moved_a_quantity_outside_the_eight"
LEDGER_DOES_NOT_RECONCILE = "the_eight_do_not_reconcile_with_the_net"
NOT_A_NUMBER = "the_written_value_is_not_a_number"
STRUCTURAL = (OUTSIDE_THE_EIGHT, LEDGER_DOES_NOT_RECONCILE, NOT_A_NUMBER)

REASONS = {
    NO_GRANT: "ninguna concesión versionada nombra el dominio del balance intravascular",
    LINEAGE_NOT_CERTIFIED: "el linaje activo del núcleo común no está certificado técnicamente",
    NO_APPROVED_RETENTION_MAGNITUDE: ("la efectividad del cristaloide, su fracción transitoria, su constante de "
                                      "redistribución y el volumen por unidad de glóbulos son provisionales"),
    NO_REVIEWED_TRAJECTORY: "ninguna persona docente ha revisado una trayectoria con el balance al mando",
    OUTSIDE_THE_EIGHT: "una escritura que toca cualquier cosa fuera de las ocho cantidades",
    LEDGER_DOES_NOT_RECONCILE: "un libro cuyas entradas y salidas no dan la desviación neta que declara",
    NOT_A_NUMBER: "lo que no es un número finito no se escribe",
}
#: Tolerancia de reconciliación: ruido de coma flotante del integrador, no una tolerancia clínica.
RECONCILE_TOLERANCE = 1e-6


def mode(environ: Mapping[str, str] | None = None) -> str:
    """`on` sólo con el valor exacto; cualquier otra cosa es `off`. Falla cerrado."""
    raw = (environ if environ is not None else os.environ).get(SWITCH)
    return MODE_ON if str(raw or "").strip().lower() == MODE_ON else MODE_OFF


def on(environ: Mapping[str, str] | None = None) -> bool:
    return mode(environ) == MODE_ON


def write_problems(write: Mapping | None = None, *, environ: Mapping[str, str] | None = None,
                   skip_permanent: Sequence[str] = ()) -> tuple:
    """Por qué este valor del balance NO puede escribirse en el campo vivo. Cada motivo basta por sí solo.

    `skip_permanent` existe SÓLO para el control positivo que demuestra que los motivos estructurales muerden: se
    le pasan los permanentes a saltar, y saltar uno que no es permanente es un error. Ningún camino de ejecución lo
    usa, y una prueba lo comprueba recorriendo las fuentes.
    """
    for name in skip_permanent:
        if name not in PERMANENT:
            raise ValueError(f"{name!r} no es un motivo permanente: el control positivo sólo quita permanentes")
    problems = [name for name in PERMANENT if name not in set(skip_permanent)]
    row = dict(write or {})
    touched = tuple(str(key) for key in row.get("writes", ()) or ())
    if not touched or any(key not in EIGHT_KEYS for key in touched):
        problems.append(OUTSIDE_THE_EIGHT)
    value = row.get("value")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value or 0.0)):
        problems.append(NOT_A_NUMBER)
    ledger = dict(row.get("ledger") or {})
    if not _reconciles(ledger):
        problems.append(LEDGER_DOES_NOT_RECONCILE)
    return tuple(dict.fromkeys(problems))


def _reconciles(ledger: Mapping) -> bool:
    """La desviación neta declarada tiene que ser lo que entró menos lo que salió. Sin libro, no reconcilia."""
    names = ("shed_ml", "crystalloid_in_ml", "crystalloid_out_ml", "transfused_ml", "refill_ml", "volume_ml")
    if any(name not in ledger for name in names):
        return False
    try:
        values = {name: float(ledger[name]) for name in names}
    except (TypeError, ValueError):
        return False
    if any(not math.isfinite(value) for value in values.values()):
        return False
    computed = math.fsum((-values["shed_ml"], values["crystalloid_in_ml"], -values["crystalloid_out_ml"],
                          values["transfused_ml"], values["refill_ml"]))
    return abs(computed - values["volume_ml"]) <= RECONCILE_TOLERANCE * max(1.0, abs(values["volume_ml"]))


def may_write(write: Mapping | None = None, *, environ: Mapping[str, str] | None = None) -> bool:
    """Hoy, **siempre** `False`: los cuatro motivos permanentes no los quita ninguna configuración."""
    return not write_problems(write, environ=environ)


def state(environ: Mapping[str, str] | None = None) -> dict:
    return {"layer_version": LAYER_VERSION, "switch": SWITCH, "mode": mode(environ), "on": on(environ),
            "may_write": may_write(environ=environ),
            "permanent_problems": list(PERMANENT), "structural_problems": list(STRUCTURAL),
            "reasons": dict(REASONS),
            "what_turning_it_on_grants": "nada: los motivos permanentes siguen ahí con el interruptor encendido"}
