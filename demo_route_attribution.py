"""Qué motor produce cada valor que la cabecera pinta, **medido sobre la aplicación** y no leído del código.

POR QUÉ EXISTE. `demo_route.engine_attribution` responde *a cuántos* observables llega la atribución de motor —hoy
tres de doce— leyendo el dominio que la vista de procedencia declara. Eso dice el alcance y no dice la ruta: un
observable «sin atribución» podría estar saliendo de cualquier sitio. El encargo pide **distinguir claramente qué
motor genera cada observable**, y para eso hay que mirar de dónde sale cada valor, no cuántos están cubiertos.

QUÉ SE MIDE Y CÓMO. Se envuelven las dos funciones por las que el valor pasa —`resuscitation_room.monitor_html`, que
pinta la cabecera, y `physiology_view.pressure_from`, la vista que dice el motor— y se recoge, de un encuentro real:

  - el observable que el pintor recibió (`o`), que es lo que el motor heredado dejó escrito;
  - cada `(campo, lector)` que la vista atendió, que es la única ruta que sabe decir un motor;
  - el HTML que salió.

Con eso, el estado de cada valor **se deriva de la medición**: un valor cuyo texto es exactamente el del observable
recibido y que no pasó por la vista lo produjo el motor heredado; uno que pasó por la vista lleva el motor que la
vista dice. Nada se declara: si el texto del HTML no coincide con ninguna de las dos fuentes, el estado es
`UNEXPLAINED` y la demostración lo dice en vez de atribuirlo.

LO QUE NO HACE. No pinta nada nuevo para el residente, no amplía el dominio de la autoridad —sigue siendo el de la
concesión publicada—, no enciende ninguna bandera, no toca `clinical_core/` ni el motor heredado, y no inventa
procedencia: de los doce observables de cabecera, los que la cabecera no pinta se declaran
`NOT_ON_THE_MONITOR` con el sitio donde sí aparecen, cuando se sabe, y no se les atribuye motor ninguno.
"""
from __future__ import annotations

import contextlib
import re
from types import MappingProxyType
from typing import Any, Mapping

#: Los cuatro valores que la cabecera pinta hoy, con la clave del observable de la que sale cada uno. La presión va
#: como par porque la tarjeta NIBP pinta `sbp/dbp` en un solo campo. Es el mapa que `monitor_html` arma, y la
#: medición comprueba que sigue siendo éste: una tarjeta nueva que no esté aquí sale como `UNEXPLAINED`.
MONITOR_CARDS = MappingProxyType({
    "HR": ("hr",),
    "SpO₂": ("spo2",),
    "NIBP": ("sbp", "dbp"),
    "RR": ("respiratory_rate",),
})

#: El lector por cuyo nombre la vista responde, escrito en `monitor_html`.
MONITOR_READER = "resuscitation_room.py::monitor_html"

#: Los estados, todos derivados de la medición.
ROUTED = "ROUTED_THROUGH_THE_PROVENANCE_VIEW"
LEGACY_OBSERVABLE = "FROM_THE_LEGACY_OBSERVABLE"
NOT_ON_THE_MONITOR = "NOT_ON_THE_MONITOR"
UNEXPLAINED = "UNEXPLAINED"
SUPPRESSED_WITHOUT_A_PULSE = "SUPPRESSED_WITHOUT_A_PULSE"

#: Dónde aparece, si no es en la cabecera. Sólo sitios que el repositorio ya tiene; un observable sin sitio conocido
#: se queda sin él y la lectura lo dice, que es distinto de afirmar que no existe.
ELSEWHERE = MappingProxyType({
    "map": "no se pinta: la cabecera da sbp/dbp y la media se deriva",
    "pulse_rate_bpm": "el pulso palpado, en el examen y no en el monitor",
    "monitor_rate_bpm": "el nombre que el núcleo común da a la frecuencia; la cabecera pinta `hr`, del heredado",
    "crt_s": "el relleno capilar, en el examen",
    "lactate": "el laboratorio, cuando se pide",
    "consciousness_level": "el nombre del núcleo; la sala dice el estado mental del heredado",
    "rhythm": "la tira del ECG, que el monitor dibuja sin escribir su nombre",
    "pulse_present": "no se pinta: gobierna si SpO₂ y NIBP se muestran",
})

_VALUE = re.compile(r'<div class="monitor-value">([^<]*)</div>')
_LABEL = re.compile(r'<small>([^ ]+) <span class="monitor-unit">')


class Record:
    """Lo que una medición recogió. Sin lógica: los juicios los hace `attribution`, sobre estos datos."""

    def __init__(self) -> None:
        self.monitor_calls: list = []
        self.view_calls: list = []

    @property
    def painted(self) -> bool:
        return bool(self.monitor_calls)


@contextlib.contextmanager
def watch():
    """Envuelve al pintor y a la vista mientras dure el bloque, y devuelve lo que recogió.

    Las dos envolturas llaman a la función original y devuelven su resultado sin tocarlo: la medición no cambia lo
    que la pantalla pinta. Al salir se restauran, pase lo que pase.
    """
    import physiology_view as pv
    import resuscitation_room as room

    record = Record()
    pintor, vista = room.monitor_html, pv.pressure_from

    def monitor_html(o, time_label, *a, **kw):
        html = pintor(o, time_label, *a, **kw)
        record.monitor_calls.append({"observable": dict(o or {}), "state": kw.get("state"),
                                     "language": kw.get("language", a[2] if len(a) > 2 else "en"), "html": html})
        return html

    def pressure_from(mapping, field, reader, **kw):
        value = vista(mapping, field, reader, **kw)
        record.view_calls.append({"field": field, "reader": reader, "value": value,
                                  "engine": pv.engine_of(value), "state_given": kw.get("state") is not None})
        return value

    room.monitor_html, pv.pressure_from = monitor_html, pressure_from
    try:
        yield record
    finally:
        room.monitor_html, pv.pressure_from = pintor, vista


def _cards(html: str) -> dict:
    """Las tarjetas que el HTML trae, por su rótulo. `escape` no toca los dígitos ni la barra de una presión."""
    return dict(zip(_LABEL.findall(html), _VALUE.findall(html)))


def attribution(record: Record, *, observables: tuple = ()) -> dict:
    """El motor de cada valor, DERIVADO de lo medido. Un valor que no se explica sale `UNEXPLAINED`, no atribuido."""
    if not record.painted:
        return {"measured": False,
                "why": "la cabecera no se pintó durante la medición: sin render no hay nada que atribuir"}

    ultimo = record.monitor_calls[-1]
    o, cards = ultimo["observable"], _cards(ultimo["html"])
    enrutados = {c["field"] for c in record.view_calls if c["reader"] == MONITOR_READER}
    con_pulso = o.get("pulse_present", True)

    filas = {}
    for rotulo, campos in MONITOR_CARDS.items():
        pintado = cards.get(rotulo)
        esperado = "/".join(str(o.get(c, "—")) for c in campos)
        por_la_vista = [c for c in campos if c in enrutados]
        if pintado is None:
            estado, por_que = UNEXPLAINED, "la tarjeta no está en el HTML que salió"
        elif not con_pulso and pintado == "—" and rotulo in ("SpO₂", "NIBP"):
            estado, por_que = SUPPRESSED_WITHOUT_A_PULSE, "sin pulso la cabecera no pinta este valor"
        elif por_la_vista:
            estado = ROUTED
            motores = {c["engine"] for c in record.view_calls
                       if c["reader"] == MONITOR_READER and c["field"] in por_la_vista}
            por_que = f"la vista lo atendió por el nombre de este lector; motor que dice: {sorted(m for m in motores if m) or ['el heredado, que la vista no reescribe']}"
        elif pintado == esperado:
            estado, por_que = LEGACY_OBSERVABLE, "el texto pintado es exactamente el del observable que el motor heredado dejó"
        else:
            estado, por_que = UNEXPLAINED, f"pintado {pintado!r} y el observable trae {esperado!r}"
        filas[rotulo] = {"fields": list(campos), "painted": pintado, "state": estado, "why": por_que,
                         "through_the_view": por_la_vista}

    pintados = {c for campos in MONITOR_CARDS.values() for c in campos}
    fuera = {name: ELSEWHERE.get(name, "sitio no medido por esta lectura")
             for name in (observables or ()) if name not in pintados}
    return {
        "measured": True,
        "cards": filas,
        "reader": MONITOR_READER,
        "fields_the_view_attended": sorted(enrutados),
        "not_on_the_monitor": fuera,
        "counts": {state: sum(1 for f in filas.values() if f["state"] == state)
                   for state in (ROUTED, LEGACY_OBSERVABLE, NOT_ON_THE_MONITOR, UNEXPLAINED,
                                 SUPPRESSED_WITHOUT_A_PULSE)},
        "what_this_does_not_say": ("que el núcleo común no calcule estos valores: los calcula en sombra. Dice de "
                                   "dónde sale el valor QUE LA CABECERA PINTA, que es lo que la persona ve"),
    }
