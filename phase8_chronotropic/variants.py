"""Las variantes experimentales, corridas sobre el núcleo real y **sin editarlo**.

CÓMO SE CORREN. Con el mismo integrador de siempre (``clinical_core.integration.run``) sobre las anclas y el perfil
del adaptador registrado de la familia, exactamente como la prueba de invariancia de la Enmienda 6. Lo que una
variante cambia lo instala con el parcheador del propio núcleo (``tone_domain._Patcher``), **siempre lo restaura** y
lo deja comprobado: ninguna ruta de la aplicación ejecuta nada de aquí, y el paquete entero es de sólo desarrollo.

POR QUÉ UN PARCHE Y NO UNA EDICIÓN. Porque la edición sería la Enmienda 8 del linaje, y abrirla exige re-ligar la
concesión de presión (hoy V11), la de norepinefrina (hoy V9) y el par, que este encargo tiene prohibido tocar. El
parche mide **lo mismo** que mediría la edición, y lo que la edición requeriría está declarado, medido y **no
aplicado** en ``insertion.py``.

LAS TRES VARIANTES, y ninguna elegida:

* ``REPORTED_NOT_CONDUCTED`` — el basal se separa y la compensación **no se conduce**, que es lo que el núcleo hace
  hoy con los pacientes cuyas anclas ya traen una intrínseca. La frecuencia cae al basal;
* ``CONDUCTED_AS_AN_ARRIVAL_DRIVE_AND_DECAYING_WITH_THE_CORE_OWN_TAU`` — la compensación se conduce como el impulso
  de llegada que el núcleo ya sabe calcular, y decae con ``sympathetic_decay_tau_min``, que el núcleo **ya declara**.
  Ninguna constante nueva;
* ``CONDUCTED_AND_HELD_PERMANENTLY_WITHOUT_A_SUSTAINING_CAUSE`` — la misma, sostenida. No necesita constante, pero
  **afirma permanencia sin mecanismo**, que es el defecto que la Enmienda 7 midió en el piso de consciencia.
"""
from __future__ import annotations

from clinical_core import derived as _dv
from clinical_core import integration as _integration
from clinical_core import tone_domain as _x1

from . import architecture as _arq
from . import witnesses as _w

#: La longitud de la corrida, en minutos: la misma con la que la Enmienda 6 midió su invariancia (61 filas). No es
#: una magnitud fisiológica; es cuánto dura la medición.
MINUTES = 60


def _rows(trajectory) -> dict:
    derived = trajectory.derived()
    return {"digest": trajectory.digest(),
            "derived": [str(row) for row in derived],
            "states": [str(state) for state in trajectory.states],
            "hr": [row.pulse_rate_bpm for row in derived],
            "sbp": [row.sbp for row in derived],
            "map": [row.map for row in derived],
            "crt": [row.crt_s for row in derived],
            "lactate": [row.lactate for row in derived]}


def committed(adapter, case_id: str, point: str) -> dict:
    """El curso tal como está comprometido hoy: nada parcheado, nada sustituido."""
    anchors, profile = adapter.anchors(case_id, point), adapter.profile(point)
    return {"case_id": case_id, "variant": "COMMITTED", **_rows(_integration.run(anchors, (), MINUTES, profile))}


def with_the_named_fallback(adapter, case_id: str, point: str, *, rule=None) -> dict:
    """El curso con el lector del núcleo **sustituido** por el de esta capa, con el respaldo nombrado.

    Es la prueba de invariancia del punto 3: un caso que sólo declara la observada tiene que seguir corriendo, con
    las mismas 61 derivadas y los mismos 61 estados, y lo único que cambia es qué afirma el modelo del número.
    """
    anchors, profile = adapter.anchors(case_id, point), adapter.profile(point)
    patcher, original = _x1._Patcher(), _dv.intrinsic_sinus_rate
    try:
        patcher.setattr(_dv, "intrinsic_sinus_rate", _arq.core_reader_substitute(profile, rule=rule))
        rows = _rows(_integration.run(anchors, (), MINUTES, profile))
    finally:
        patcher.restore()
    assert _dv.intrinsic_sinus_rate is original, "el parche de medición no se restauró"
    return {"case_id": case_id, "variant": "NAMED_FALLBACK", "rule": rule, **rows}


def variant(adapter, case_id: str, point: str, *, witness: str, route: str) -> dict:
    """Una variante experimental: el testigo puesto como sonda del basal y la ruta de compensación que se nombre."""
    if route not in _arq.COMPENSATION_ROUTES:
        raise _arq.CoreInvariantError(f"{route!r} no es una ruta de compensación de esta capa: "
                                      f"{_arq.COMPENSATION_ROUTES}")
    base, profile = adapter.anchors(case_id, point), adapter.profile(point)
    anchors = _w.probe_anchors(base, witness)
    drive = _dv.arrival_sympathetic_drive(anchors, profile)
    patcher, original = _x1._Patcher(), _dv.sympathetic_target
    try:
        if route == _arq.CONDUCTED_AND_DECAYING:
            patcher.setattr(_dv, "sympathetic_target",
                            lambda state, anc, prof: (max(original(state, anc, prof), drive)
                                                      if state.minute == 0 else original(state, anc, prof)))
        elif route == _arq.CONDUCTED_AND_PERSISTENT:
            patcher.setattr(_dv, "sympathetic_target",
                            lambda state, anc, prof: max(original(state, anc, prof), drive))
        rows = _rows(_integration.run(anchors, (), MINUTES, profile))
    finally:
        patcher.restore()
    assert _dv.sympathetic_target is original, "el parche de medición no se restauró"
    reserve = _arq.chronotropic_reserve(anchors, profile, anchors.intrinsic_sinus_rate)
    return {"case_id": case_id, "variant": route, "witness": witness,
            "probe": _w.probe_baseline_bpm(base, witness),
            "observed_arrival_hr": float(base.hr), "arrival_drive": drive,
            "reserve_bpm": reserve["reserve_bpm"],
            "unconstrained_bpm": _dv.unconstrained_increment(drive, anchors.beta_blockade, profile),
            "saturated_bpm": (_dv.sympathetic_increment(drive, anchors.intrinsic_sinus_rate, anchors.beta_blockade,
                                                       profile, anchors.chronotropic_reserve_bpm)
                              if drive > 0.0 else 0.0),
            "decay_tau_min": profile.sympathetic_decay_tau_min, **rows}
