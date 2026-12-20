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


def respiratory_attribution(case_id: str = "opioid_35m", trajectory: str = "presentation_and_deterioration",
                           device: str = "non_rebreather_15l", from_minute: int = 10,
                           minutes: tuple = (0, 60, 120)) -> dict:
    """D9: DE DONDE sale, término a término, el descenso de la FR que el oxígeno produce en el opioide.

    El encargo del 2026-12-20 pidió comprobar que el efecto respiratorio atribuido al oxígeno suplementario en la
    intoxicación por opioides tenga fundamento fisiológico y no sea un artefacto del modelo. Esto lo mide en vez de
    declararlo: corre la MISMA trayectoria con aire y con el dispositivo, y descompone cada minuto en los términos
    del propio núcleo (FR intrínseca, impulso ácido, impulso hipoxémico, distrés, disponibilidad central).

    Lo que hay que poder leer en el resultado, y que las pruebas comprueban:

    1. ``availability_is_identical``  el oxígeno NO toca la disponibilidad central: la depresión del opioide es la
       misma en los dos brazos, minuto a minuto y bit a bit. Si esto fuese falso, el oxígeno estaría «despertando»
       al paciente, que es el artefacto más grave posible aquí.
    2. ``the_fall_is_the_acid_drive``  todo el descenso de la FR es el impulso ÁCIDO METABÓLICO que desaparece: con
       oxígeno la FR es exactamente disponibilidad x FR intrínseca, porque no queda ningún término excitatorio.
    3. ``paco2_follows_ventilation``  la PaCO₂ no es un término aparte: la del brazo con oxígeno es exactamente la
       del brazo con aire por el cociente de las ventilaciones. El CO₂ sigue a la ventilación y a nada más.
    4. ``hypoxaemic_drive_is_zero_in_both``  el impulso hipoxémico vale 0 en los dos brazos, así que la etiología
       clásica (el oxígeno retira el estímulo hipóxico) NO es la que el modelo usa.
    """
    import test_opioid_family_candidate as family
    from clinical_core import derived as dv, opioid_migration as migration
    anchors, profile = family.anchors_for(case_id), family.profile()
    plain = family.contributors(trajectory)
    on_oxygen = tuple(plain) + (contributor(device, from_minute=from_minute),)

    def course(contributors_):
        states, _records = migration.course(contributors_, anchors, profile, family.HORIZON)
        rows = {}
        for minute in minutes:
            state = states[minute]
            c = dv.respiratory_drive_composition(state, anchors, profile)
            breath, row = dv.respiration(state, anchors, profile), dv.derive(state, anchors, profile)
            rows[minute] = {"fio2": float(state.fio2), "spo2": float(row.spo2),
                            "respiratory_rate": float(breath.respiratory_rate), "paco2": float(breath.paco2),
                            "ventilation": float(breath.ventilation), "intrinsic_rr": float(c.baseline_rr),
                            "acid_drive": float(c.acid_drive), "hypoxaemic_drive": float(c.hypoxaemic_drive),
                            "distress_drive": float(c.distress_drive), "availability": float(c.availability)}
        return rows

    air, oxygen = course(plain), course(on_oxygen)
    after = tuple(m for m in minutes if m > from_minute)
    return {
        "case_id": case_id, "trajectory": trajectory, "device": device, "fio2": DEVICES[device],
        "air": air, "oxygen": oxygen,
        "availability_is_identical": all(air[m]["availability"] == oxygen[m]["availability"] for m in minutes),
        "hypoxaemic_drive_is_zero_in_both":
            all(air[m]["hypoxaemic_drive"] == 0.0 and oxygen[m]["hypoxaemic_drive"] == 0.0 for m in minutes),
        "the_fall_is_the_acid_drive":
            all(air[m]["acid_drive"] > 0.0 and oxygen[m]["acid_drive"] == 0.0
                and abs(oxygen[m]["respiratory_rate"] - oxygen[m]["availability"] * oxygen[m]["intrinsic_rr"]) < 1e-9
                for m in after),
        "paco2_follows_ventilation":
            all(abs(air[m]["paco2"] * air[m]["ventilation"] / oxygen[m]["ventilation"] - oxygen[m]["paco2"]) < 1e-6
                for m in after),
    }


def the_hypoxic_drive_is_structurally_unavailable(case_id: str = "opioid_35m") -> dict:
    """Por qué la etiología correcta NO está disponible en esta familia: el núcleo la rechaza, y lo dice.

    En la literatura el descenso de la FR con oxígeno a alto flujo en una intoxicación por opioides se atribuye al
    retiro del IMPULSO HIPÓXICO. El núcleo tiene el término (`hypoxaemic_drive_mapping`, P2P-2) y lo deja UNSET, y
    además **rechaza** declararlo junto al enlace hipoventilación → oxigenación que esta familia necesita: el lazo
    SpO₂ → impulso → FR → PaCO₂ → SpO₂ no lo ha examinado ninguna auditoría (`HYPOXEMIC_FEEDBACK_LOOP_DEFERRED`).

    Esto no es una omisión silenciosa: es una postergación declarada, con nombre, que esto comprueba ejecutándola.
    """
    import dataclasses
    import test_opioid_family_candidate as family
    from clinical_core import state as core_state
    profile = family.profile()
    refusal = None
    try:
        dataclasses.replace(profile, hypoxaemic_drive_mapping=((94.0, 0.0), (60.0, 1.0)),
                            hypoxaemic_to_drive_gain=8.0)
    except core_state.CoreInvariantError as error:
        refusal = str(error)
    return {"declared_in_the_family": profile.hypoxaemic_drive_mapping is not None,
            "the_core_refuses_it_here": refusal is not None,
            "refusal": refusal,
            "gate": "HYPOXEMIC_FEEDBACK_LOOP_DEFERRED",
            "says": ("the aetiology the literature gives for this effect -- the withdrawal of the hypoxic drive -- is "
                     "not available in this family: the core defers the loop it would close, by name, and refuses the "
                     "mapping while the hypoventilation -> oxygenation link is on")}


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
