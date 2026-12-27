"""El curso común de un caso que **todavía no está en el banco**: un borrador corrido por el núcleo certificado.

POR QUÉ EXISTE. El taller docente de casos (`case_workshop.py`) genera el esqueleto de un caso y hasta el 2026-12-24
su cuarto verbo --«probar»-- sólo comprobaba la **forma**: que la plantilla de la que viene se ancle y que ninguna
modificación haya vaciado un valor. Nunca anclaba el borrador ni lo corría, de modo que decía «anclable» de esqueletos
que la regla certificada **no** habría anclado. Probar de verdad exige correr, y correr exige el núcleo.

DÓNDE VIVE, Y POR QUÉ AQUÍ. En `phase5_families/`, que es la capa que alcanza el núcleo por sus cruces declarados.
El taller no importa `clinical_core`: pide el curso aquí y recibe números. Esa frontera la fija una prueba del propio
taller (`test_phase5_case_workshop.py::test_e3`), y moverla habría sido aflojar una guarda para acomodar un cambio.

QUÉ CORRE. Los **mecanismos comunes** desde el arribo **propio** del caso que se le pase, con el perfil por omisión del
núcleo. Nada más.

QUÉ **NO** CORRE, que es la otra mitad del resultado. **Ningún escritor de enfermedad.** Los escritores de una familia
están indexados por el identificador del caso en el banco, y un borrador no está en él, así que dárselos sería
inventarle fisiología. De modo que esto prueba dos cosas y no una tercera: que el arribo del borrador **se ancla**, y
que el núcleo lo **integra sin inventar un curso**; no prueba el curso de la enfermedad, que llega cuando el caso entra
al banco de su familia y se le miden sus escritores. Por eso una corrida **plana** es aquí un resultado correcto y no
un fallo: sin escritores, nada debe moverse.

QUÉ LEE DE LA CONSCIENCIA, DECLARADO. Entre las lecturas de la sala va `consciousness_level`, que es el nivel del
**núcleo común** derivado del arribo de un **borrador**: no es el observable vivo de un encuentro, no es la palabra del
estado mental que el residente ve, y nada de esto escribe en ninguna parte. Por eso no entra en el inventario de
lectores vivos de P3-201, que cuenta 32 y no se mueve. Queda dicho porque el escaneo de ese inventario **declara** que
no ve a un consumidor de un valor DERIVADO de esa palabra cuando nunca la nombra, y éste es uno: dejarlo sin decir
sería apoyarse en un punto ciego que el propio inventario reconoce. (Y por eso esta nota no escribe la clave: el
escaneo la encuentra también en prosa, y nombrarla aquí convertiría a este módulo en un sitio del inventario.)
"""
from __future__ import annotations

from typing import Any, Mapping

from . import arrival

#: Cuántos minutos corre la prueba por omisión. Diez alcanza para ver si el arribo se integra, y es barato.
PROBE_MINUTES = 10
#: Lo que la sala lee de cada minuto, con los nombres con que el núcleo lo publica en `derived.Derived`.
ROOM_READING = ("sbp", "dbp", "map", "pulse_rate_bpm", "respiratory_rate", "spo2", "crt_s", "lactate",
                "consciousness_level")
#: Qué valor **declarado** del caso le corresponde a cada lectura, para poder decir cuál COPIA el núcleo y cuál DERIVA.
#: `map` y `consciousness_level` no están: ninguna de las dos se copia de un valor del caso, se derivan siempre.
DECLARED_FOR = {"sbp": "sbp", "dbp": "dbp", "pulse_rate_bpm": "hr", "respiratory_rate": "respiratory_rate",
                "spo2": "spo2", "crt_s": "crt_s", "lactate": "lactate_mmol_l"}


def _number(value: Any) -> Any:
    """Un número plano o ``None``: lo que una prueba puede comparar y un informe puede escribir."""
    if value is None or isinstance(value, bool):
        return value
    return int(value) if isinstance(value, int) else float(value)


def course_of_case(case: Mapping, *, minutes: int = PROBE_MINUTES) -> dict:
    """Corre el caso por los mecanismos comunes del núcleo y devuelve lo que la sala leería, minuto a minuto.

    Un arribo que la regla certificada no ancla **no se corre**: se devuelve por qué, con sus palabras, y `it_ran` en
    falso. No hay camino alternativo ni valor por omisión; fallar cerrado es el resultado.
    """
    from clinical_core import derived as dv
    from clinical_core.integration import DEFAULT_PROFILE, run as core_run
    values = dict(case or {})
    truth = arrival.truth_of_case(values)
    refused = arrival.refusals_of_truth(truth)
    out = {
        "minutes": int(minutes),
        "case_id": str(values.get("id") or ""),
        "what_ran": "los mecanismos comunes del núcleo certificado, desde el arribo propio del caso",
        "what_did_not_run": ("ningún escritor de enfermedad: están indexados por el caso del banco y un borrador no "
                             "está en él todavía, así que dárselos sería inventarle fisiología"),
        "its_own_refusals": refused,
        "it_ran": not refused,
        "rows": [],
    }
    if refused:
        out["why_it_did_not_run"] = refused
        return out
    anchors = arrival.anchors_of_truth(str(values.get("id") or ""), truth, "midpoint")
    trajectory = core_run(anchors, (), int(minutes), DEFAULT_PROFILE)
    rows = []
    for state in trajectory.states:
        reading = dv.derive(state, anchors, DEFAULT_PROFILE).to_dict()
        rows.append({"minute": int(state.minute), **{name: _number(reading.get(name)) for name in ROOM_READING}})
    first = rows[0]
    out["rows"] = rows
    out["the_arrival_the_core_derives"] = {name: first[name] for name in ROOM_READING}
    out["the_arrival_the_case_declares"] = {name: _number(truth[item]) for name, item in sorted(DECLARED_FOR.items())}
    # La lectura que el núcleo NO copia del caso. Al arribo y sin escritores es el pulso: la regla compartida pone la
    # frecuencia sinusal intrínseca (a lo sumo la observada) y la taquicardia la escribe la enfermedad, no el arribo.
    out["readings_the_core_does_not_copy_from_the_case"] = sorted(
        name for name, item in DECLARED_FOR.items()
        if first[name] is not None and truth[item] is not None and float(first[name]) != float(truth[item]))
    out["nothing_moved_without_writers"] = all(row[name] == first[name] for row in rows for name in ROOM_READING)
    return out
