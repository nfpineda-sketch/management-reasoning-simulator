"""W2: el oxígeno suplementario, su efecto sobre el intercambio gaseoso, y el límite de la saturación.

PRIMERO, UNA CORRECCIÓN. El informe anterior dijo que «el oxígeno suplementario no tiene representación» y **eso
era falso**: la sonda estaba mal, no el núcleo. Lo que hice fue cambiar la FiO₂ **de las anclas**, y el núcleo
calcula el beneficio del oxígeno como

    oxígeno = max(0, state.fio2 − aire ambiente) − max(0, anchors.fio2 − aire ambiente)

es decir, **el beneficio sobre la FiO₂ de llegada**. Cambiar las dos a la vez da exactamente cero por construcción.
El núcleo ya tiene las tres piezas: el canal de ajustes (`provenance.SETTINGS = {"fio2"}`), la ganancia
`spo2_per_fio2` adoptada del motor heredado, y la relación de disociación estándar sin parámetro ajustado. Lo que
faltaba era **un contribuidor que suba la FiO₂ durante el encuentro**, que es lo que esto añade.

OXIGENACIÓN Y VENTILACIÓN SON DOS COSAS, y el encargo pidió distinguirlas:

    OXIGENACIÓN   cuánto oxígeno llega al alvéolo y pasa a la sangre. La mueve la FiO₂, y el oxígeno suplementario
                  la mejora **sin tocar la ventilación**.
    VENTILACIÓN   cuánto aire se mueve, que es lo que elimina el CO₂. La mueve la frecuencia por la eficiencia, y
                  **el oxígeno no la cambia en absoluto**.

Por eso el oxígeno suplementario en una intoxicación por opioides sube la saturación y **deja la PaCO₂ subiendo**:
es la trampa clásica, y ahora se puede mostrar en vez de declararla como hueco.

EL LÍMITE DE LA SATURACIÓN. No se impone ningún piso. La saturación sale de la relación de disociación estándar
(Severinghaus), que es 0 sólo con PaO₂ ≤ 0 y crece de forma estrictamente monótona: la hipoxemia extrema llega a
valores muy bajos **porque la fisiología los produce**, no porque un recorte los deje ahí. Lo que esto comprueba es
que el recorrido es continuo y monótono hasta el extremo, no que los valores parezcan normales.

LO QUE ES Y LO QUE NO. Un contribuidor de desarrollo que emite el cambio de ajuste que el núcleo ya acepta. No edita
`clinical_core/`, no aprueba ninguna fracción inspirada y no cambia ninguna constante.
"""
from __future__ import annotations

import dataclasses
from types import MappingProxyType

CANDIDATE_ID = "SUPPLEMENTAL_OXYGEN_CANDIDATE_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
DECISION_REFERENCE = "encargo del 2026-12-20 (desarrollo del núcleo común), punto 2"
#: Las fracciones inspiradas que los dispositivos habituales entregan, como REFERENCIA de desarrollo. Ninguna está
#: aprobada: son los puntos que el motor heredado y la práctica habitual usan para hablar de un dispositivo.
DEVICES = MappingProxyType({
    "room_air": 0.21,
    "nasal_cannula_2l": 0.28,
    "nasal_cannula_4l": 0.36,
    "face_mask_6l": 0.44,
    "non_rebreather_15l": 0.85,
})


class NotPartOfThisCandidate(Exception):
    """Un dispositivo o un minuto que este candidato no representa. Falla cerrado."""


def contributor(device: str = "non_rebreather_15l", *, from_minute: int = 0, identifier: str = "oxygen"):
    """El contribuidor del oxígeno suplementario: emite el cambio de ajuste `fio2` que el núcleo ya acepta.

    No escribe ninguna otra cosa: ni la ventilación, ni la mecánica, ni la disponibilidad central. Esa es la
    distinción entre oxigenación y ventilación, hecha por construcción y no por una declaración.
    """
    if device not in DEVICES:
        raise NotPartOfThisCandidate(f"{device!r} is not one of the declared devices: {list(DEVICES)}")
    if isinstance(from_minute, bool) or not isinstance(from_minute, int) or from_minute < 0:
        raise NotPartOfThisCandidate("supplemental oxygen starts at a whole minute, at or after arrival")
    from clinical_core.integration import Contribution, Contributor
    from clinical_core.provenance import SettingChange, SourceKind

    fraction = float(DEVICES[device])

    @dataclasses.dataclass(frozen=True)
    class SupplementalOxygen(Contributor):
        """SYNTHETIC_ONLY, de desarrollo: sube la fracción inspirada desde un minuto. Nada más."""

        kind = SourceKind.SCRIPTED_EVENT
        type_name = "development_supplemental_oxygen"

        id: str
        def contribute(self, state, minute, signals, anchors, profile):
            if minute <= from_minute:
                return Contribution()
            return Contribution(settings=(SettingChange("fio2", fraction, self.source, minute,
                                                        f"development supplemental oxygen: {device}"),))

    return SupplementalOxygen(id=identifier)


def oxygenation_against_ventilation(states, anchors, core_profile, minutes=(0, 30, 60, 90, 120)) -> list:
    """Las dos columnas que hay que mirar juntas: la saturación y la PaCO₂, con la FiO₂ al lado."""
    from clinical_core import derived as dv
    out = []
    for minute in minutes:
        state = states[minute]
        row, breath = dv.derive(state, anchors, core_profile), dv.respiration(state, anchors, core_profile)
        out.append({"minute": minute, "fio2": round(float(state.fio2), 3),
                    "spo2": round(float(row.spo2), 2),
                    "paco2": None if breath.paco2 is None else round(float(breath.paco2), 1),
                    "respiratory_rate": round(float(breath.respiratory_rate), 2),
                    "ventilation": round(float(breath.ventilation), 4),
                    "delivery_rel": round(float(row.delivery_rel), 4)})
    return out


def the_saturation_has_no_imposed_floor() -> dict:
    """El límite, comprobado sobre la relación de disociación del propio núcleo y no sobre una trayectoria.

    Se recorre la PaO₂ hasta lo extremo: la saturación tiene que ser continua, estrictamente creciente, 0 sólo en
    PaO₂ ≤ 0 y nunca 100 para una PaO₂ finita. Un piso impuesto rompería la monotonía o dejaría un valor plano.
    """
    from clinical_core.derived import oxygen_saturation_from_pao2 as odc
    points = (0.0, 1.0, 5.0, 10.0, 20.0, 27.0, 40.0, 60.0, 100.0, 300.0, 1000.0)
    values = [(pao2, round(float(odc(pao2)), 4)) for pao2 in points]
    saturations = [value for _pao2, value in values]
    return {"curve": values,
            "zero_only_at_zero": saturations[0] == 0.0 and all(value > 0.0 for value in saturations[1:]),
            "strictly_increasing": all(later > earlier for earlier, later in zip(saturations, saturations[1:])),
            "never_exactly_100_for_a_finite_pao2": all(value < 100.0 for value in saturations),
            "says": ("the saturation comes from the standard dissociation relation with no fitted parameter: an "
                     "extreme hypoxaemia reaches very low values because the physiology produces them, not because "
                     "a clamp leaves them there")}


def statement() -> dict:
    return {"candidate": CANDIDATE_ID, "clinically_approved": CLINICALLY_APPROVED,
            "edits_the_core": EDITS_THE_CORE, "decision_reference": DECISION_REFERENCE,
            "devices": dict(DEVICES),
            "the_correction": ("the earlier report said supplemental oxygen had no representation. That was the "
                               "probe's error, not the core's: it changed the ARRIVAL FiO2, and the core reads the "
                               "benefit OVER the arrival FiO2, which nets to zero by construction"),
            "oxygen_writes_only_the_setting": ("the contributor emits a fio2 SettingChange and nothing else: no "
                                               "ventilation, no mechanics, no central availability"),
            "not_claimed": ("no clinical calibration, no approved inspired fraction and no change to any core "
                            "constant")}
