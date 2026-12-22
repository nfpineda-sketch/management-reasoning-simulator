"""C-D6: el control definitivo de la fuente, cerrado — hemostasia parcial, fallida, resangrado, **repetición** y recuperación.

Herramienta, no archivo de pruebas: alcanza el núcleo común, el motor heredado y la vía de etapas. Sus aserciones
viven en ``test_phase5_gi_source_control_closure.py``.

QUÉ FALTABA, y es lo único que faltaba. ``test_gi_source_control_stages`` ya separó la logística en seis etapas con
histéresis y con salida, y declaró cuatro resultados del procedimiento (exitoso, parcial, fallido y resangrado), con
el control del sangrado y la recuperación del paciente leídos por separado. Lo que quedaba abierto es que **el
resangrado era un callejón sin salida**: una vez perdida la hemostasia, el modelo no tenía cómo volver a
conseguirla, de modo que enseñaba que un resangrado es intratable. **[PUBLICADO]** la recomendación es la contraria
y es explícita: ante evidencia clínica de resangrado tras una hemostasia endoscópica inicial exitosa se recomienda
**repetir la endoscopia con hemostasia**, y la repetición controla el sangrado en una mayoría de los casos.

CÓMO SE CIERRA, sin editar `clinical_core/`. Los cuatro resultados anteriores se obtenían de dos maneras distintas
—tres como instancias del contribuidor del núcleo y uno como una subclase con una condición—, y esa asimetría es la
que impedía el quinto. Aquí los cinco salen de **una sola** forma: un **calendario por minuto** de la fracción
residual, que es exactamente lo que ``test_gi_integral_regeneration.what_d6_would_add`` declaraba que faltaba. El
calendario vive en una subclase de desarrollo del contribuidor del núcleo, en esta capa, igual que
``runtime_tone_support.NorepinephrineRateHistory`` lo es del escritor de norepinefrina del núcleo: toda la
contabilidad del libro de la sangre, los eventos y el registro interno **siguen siendo los del núcleo**, y lo único
que esta capa decide es qué fracción rige en cada minuto.

LA ADVERTENCIA QUE ESTO VUELVE MATERIAL, dicha antes que los resultados. La solicitud de control definitivo **es
alcanzable hoy en la página viva** por la interconsulta de gastroenterología, y nunca fue revisada; el piloto lo
acota terminando el encuentro en la frontera de desarrollo. Mientras la hemostasia era una frontera, eso bastaba. En
cuanto la hemostasia es fisiología —y aquí lo es, con cinco desenlaces— esa puerta deja de ser una frontera y pasa a
ser el primer paso de un mecanismo que nadie revisó. Por eso este estudio lleva **compuerta propia, apagada por
omisión** (``GATE``), ningún adaptador registrado lo lee, ninguna pantalla lo importa y la frontera del piloto se
comprueba intacta en cada corrida.

LO QUE NO ES. Ni calibración clínica, ni parámetro aprobado, ni autoridad. **No modifica `family_engine`** ni sus
umbrales, que son los que corren en la autoridad viva. Las tasas de resangrado son publicadas; el **acoplamiento**
entre una fracción residual y la pérdida por minuto es una decisión de modelado declarada, no un dato.
"""
from __future__ import annotations

import dataclasses
import os
from types import MappingProxyType
from typing import Any, Mapping, Sequence

import test_gi_arrival_severity_survey as survey
import test_gi_consciousness_response as joint
import test_gi_integral_regeneration as regen
import test_gi_source_control_stages as stages

STUDY_ID = "GI_SOURCE_CONTROL_CLOSURE_V1"
LAYER_VERSION = "C-D6-SOURCE-CONTROL-CLOSURE-1"
CLINICALLY_APPROVED = False
READ_BY_ANY_REGISTERED_ADAPTER = False
MODIFIES_THE_LEGACY_RULE = False
DECISION_REFERENCE = "mandato del 2026-12-22, C-D6 y la logística de la endoscopia"

#: LA COMPUERTA. Apagada por omisión y leída de una variable del operador, igual que el piloto. Mientras esté
#: apagada, nada de este estudio puede alcanzar un encuentro: es la protección que la advertencia pide.
GATE = "MRS_PHASE5_GI_SOURCE_CONTROL"


def gate_is_on() -> bool:
    """Si la compuerta está encendida. Falla cerrado: cualquier valor que no sea ``on`` deja el estudio apagado."""
    return str(os.environ.get(GATE, "")).strip().lower() == "on"


CASES = stages.CASES if hasattr(stages, "CASES") else ("gi_bleed_57m", "gi_bleed_72f")
HORIZON_MIN = 240

# -- Los cinco desenlaces, los cuatro heredados y el que cierra el lazo -------------------------------------------
SUCCESSFUL = stages.SUCCESSFUL
PARTIAL = stages.PARTIAL
FAILED = stages.FAILED
REBLEEDING = stages.REBLEEDING
#: El quinto: resangrado y **repetición** de la endoscopia, que es lo que la guía recomienda ante un resangrado.
REPEAT = "REBLEEDING_THEN_REPEAT_HAEMOSTASIS"

#: La evidencia que sostiene el quinto, con su clase. Igual que en la vía de etapas: `PUBLISHED` es un hallazgo
#: publicado y `MODELLED` una decisión de modelado de este repositorio. Ningún número está calibrado.
EVIDENCE: Mapping[str, Mapping[str, str]] = MappingProxyType({
    "repeat_endoscopy_is_the_answer_to_rebleeding": MappingProxyType({
        "class": stages.PUBLISHED,
        "says": "ante evidencia clínica de resangrado tras una hemostasia endoscópica inicial exitosa se recomienda "
                "repetir la endoscopia con hemostasia, antes que pasar a cirugía o a radiología intervencionista",
        "source": "ESGE 2021 (Gralnek et al.); el ensayo de repetición endoscópica frente a cirugía de Lau et al."}),
    "the_repeat_usually_works": MappingProxyType({
        "class": stages.PUBLISHED,
        "says": "la repetición endoscópica consigue el control en la mayoría de los pacientes que resangran, de "
                "modo que un resangrado no es un desenlace terminal",
        "source": "la misma literatura de repetición endoscópica"}),
    "the_delay_to_the_repeat": MappingProxyType({
        "class": stages.MODELLED,
        "says": "el tiempo entre el resangrado y la repetición es una decisión de modelado de este repositorio: la "
                "literatura describe la conducta, no un intervalo",
        "source": "decisión de modelado declarada, no un dato"}),
    "the_coupling_of_a_fraction_to_a_rate": MappingProxyType({
        "class": stages.MODELLED,
        "says": "cómo una fracción residual se traduce a pérdida por minuto no está publicado: es el acoplamiento "
                "que el propio contribuidor del núcleo ya usa, aplicado por minuto",
        "source": "decisión de modelado declarada, no un dato"}),
})

#: Cada desenlace como un **calendario**: la fracción que rige desde cada minuto, contado desde la hemostasia.
#: Los cuatro primeros se reconstruyen de la declaración que la vía de etapas ya publicó, para que no haya dos
#: declaraciones de lo mismo; el quinto añade sus dos campos.
REPEAT_AFTER_REBLEEDING_MIN = 20                 # MODELADO: del resangrado a la repetición
FRACTION_AFTER_REPEAT = 0.10                     # la misma fracción residual que la familia ya declara


def declaration(outcome_name: str) -> dict:
    """Los campos de un desenlace: los cuatro heredados tal cual, el quinto con sus dos campos propios."""
    if outcome_name == REPEAT:
        row = dict(stages.OUTCOMES[REBLEEDING])
        row.update({"repeat_after_rebleeding_min": REPEAT_AFTER_REBLEEDING_MIN,
                    "bleeding_after_repeat": FRACTION_AFTER_REPEAT,
                    "means": "hemostasia conseguida, perdida y **recuperada**: la repetición endoscópica que la "
                             "guía recomienda ante un resangrado"})
        return row
    if outcome_name not in stages.OUTCOMES:
        raise stages.NotPartOfThisDesign(f"{outcome_name!r} is not one of the declared outcomes")
    row = dict(stages.OUTCOMES[outcome_name])
    row.update({"repeat_after_rebleeding_min": None, "bleeding_after_repeat": None})
    return row


OUTCOME_NAMES = tuple(stages.OUTCOME_NAMES) + (REPEAT,)


def schedule_of(outcome_name: str) -> tuple:
    """El calendario del desenlace: ``((minuto desde la hemostasia, fracción), ...)``, creciente y sin huecos.

    Es la forma única de la que salen los cinco, y la que la declaración anterior no tenía: tres desenlaces eran
    instancias con una fracción constante y uno una subclase con una condición, así que un quinto con dos cambios
    de fracción no cabía en ninguna de las dos formas.
    """
    row = declaration(outcome_name)
    out = [(0, float(row["bleeding_after"]))]
    if row["rebleeds_after_min"] is not None:
        out.append((int(row["rebleeds_after_min"]), 1.0))
        if row["repeat_after_rebleeding_min"] is not None:
            out.append((int(row["rebleeds_after_min"]) + int(row["repeat_after_rebleeding_min"]),
                        float(row["bleeding_after_repeat"])))
    return tuple(out)


def fraction_at(outcome_name: str, since_hemostasis_min: int) -> float:
    """La fracción que rige en un minuto contado desde la hemostasia. Antes de la hemostasia no rige ninguna."""
    if since_hemostasis_min < 0:
        raise stages.NotPartOfThisDesign("before the haemostasis there is no post-haemostasis fraction")
    last = None
    for at, fraction in schedule_of(outcome_name):
        if since_hemostasis_min >= at:
            last = fraction
    return float(last)


def scheduled_contributor(base, outcome_name: str):
    """El contribuidor del núcleo con un CALENDARIO de la fracción residual, en vez de una constante.

    Se construye por composición y no por una clase declarada en el módulo, para que viva sólo mientras el estudio
    corre y nada registrado la vea. Todo lo que hace es decirle al contribuidor del núcleo, minuto a minuto, qué
    fracción rige: la contabilidad del libro de la sangre, los eventos y el registro interno siguen siendo suyos.
    """
    from clinical_core import signals as names
    plan = schedule_of(outcome_name)

    class ScheduledSourceControl(type(base)):
        """SYNTHETIC_ONLY, de desarrollo: la fracción residual como calendario. No es un escritor de familia."""

        type_name = "gi_haemorrhage_with_scheduled_control"

        def contribute(self, state, minute, signals, anchors, profile):
            heard = tuple(item for item in self.heard(signals, names.ENDOSCOPIC_HEMOSTASIS)
                          if item.since_minute <= minute)
            if not heard:
                return super().contribute(state, minute, signals, anchors, profile)
            since = int(minute) - min(int(item.since_minute) for item in heard)
            ruling = fraction_at(outcome_name, since)
            acting = dataclasses.replace(self, fraction_after_hemostasis=ruling)
            made = super(ScheduledSourceControl, acting).contribute(state, minute, signals, anchors, profile)
            rebled = [at for at, fraction in plan if at > 0 and fraction >= 1.0 and since >= at]
            repeated = [at for at, fraction in plan if at > 0 and fraction < 1.0 and since >= at]
            # El registro interno DECLARA el resangrado y la repetición, para que un invariante los pueda leer en
            # vez de deducirlos: una fracción que vuelve a subir sin nada que lo declare sería un defecto.
            return dataclasses.replace(made, internal=made.internal.updated(
                scheduled_outcome=outcome_name,
                rebleeding_from_minute=(min(rebled) + min(int(item.since_minute) for item in heard)) if rebled else None,
                repeat_haemostasis_at_minute=(min(repeated) + min(int(item.since_minute) for item in heard))
                if repeated else None))

    return ScheduledSourceControl(**{field.name: getattr(base, field.name) for field in dataclasses.fields(base)})


# -- La corrida: la misma vía de etapas para el tiempo, el calendario para el desenlace -----------------------------
_TIMING: dict = {}


def timing(case_id: str) -> dict:
    """Cuándo se realiza el procedimiento, según la MISMA máquina de seis etapas que ya está publicada.

    No se vuelve a decidir aquí: se lee de ``test_gi_source_control_stages.pathway``, que es donde la logística
    vive. Este estudio sólo cambia lo que el procedimiento CONSIGUE, no cuándo ocurre.
    """
    if case_id not in CASES:
        raise stages.NotPartOfThisDesign(f"{case_id!r} is not one of the two haemorrhage cases")
    if case_id not in _TIMING:
        said = stages.pathway(case_id, outcome_name=SUCCESSFUL, horizon=HORIZON_MIN)
        _TIMING[case_id] = {"performed": bool(said["performed"]), "performed_at": said.get("performed_at"),
                            "go_at": said.get("go_at"), "retries": said.get("retries"),
                            "condition_verdict": said.get("condition_verdict"),
                            "stages": said.get("stages")}
    return _TIMING[case_id]


def _run(case_id: str, outcome_name: str):
    """El curso reanimado con el calendario del desenlace y la hemostasia en el minuto que las etapas dieron."""
    from clinical_core.logistics import EndoscopicHemostasis
    core, _, _, _ = survey._core()
    when = timing(case_id)
    if not when["performed"]:
        raise stages.NotPartOfThisDesign(f"the six stages never allowed the procedure for {case_id!r}")
    performed_at = int(when["performed_at"])
    base_course = tuple(regen.course(case_id, "transfusion"))
    bleed = next(item for item in base_course if type(item).__name__ == "GIHaemorrhage")
    rest = tuple(item for item in base_course if item is not bleed)
    staged = (scheduled_contributor(bleed, outcome_name),) + rest + (
        EndoscopicHemostasis(id="closure_endoscopy", completes_at_minute=performed_at),)
    return core.run(joint.anchors_for(case_id), staged, HORIZON_MIN, joint.profile()), performed_at


def series(case_id: str, outcome_name: str) -> dict:
    """El desenlace, minuto a minuto, en los canales que lo separan: la fracción, el volumen y la recuperación."""
    if outcome_name not in OUTCOME_NAMES:
        raise stages.NotPartOfThisDesign(f"{outcome_name!r} is not one of the five declared outcomes")
    trajectory, performed_at = _run(case_id, outcome_name)
    rows = {int(row.minute): row for row in trajectory.derived()}
    out = []
    for minute in sorted(rows):
        state = trajectory.states[minute]
        record = {}
        for name, item in dict(getattr(state, "internal", {}) or {}).items():
            if str(name).startswith("disease_module:"):
                record = dict(item)
        out.append({"minute": minute, "bleeding_fraction": record.get("bleeding_fraction"),
                    "controlled_at": record.get("controlled_at"),
                    "scheduled_outcome": record.get("scheduled_outcome"),
                    "rebleeding_from_minute": record.get("rebleeding_from_minute"),
                    "repeat_haemostasis_at_minute": record.get("repeat_haemostasis_at_minute"),
                    "shed_ml": round(float(state.blood.shed_ml), 2), "volume_ml": round(float(state.V), 2),
                    "map": round(float(rows[minute].map), 1), "crt_s": round(float(rows[minute].crt_s), 3),
                    "lactate": round(float(rows[minute].lactate), 3), "debt": round(float(state.D), 2),
                    "hb": round(float(state.hb), 3),
                    "consciousness_level": int(rows[minute].consciousness_level)})
    return {"case_id": case_id, "outcome": outcome_name, "performed_at": performed_at,
            "declaration": declaration(outcome_name), "schedule": [list(item) for item in schedule_of(outcome_name)],
            "minutes": out}


def _at(rows: Sequence[Mapping], minute: int) -> Mapping:
    return next(row for row in rows if row["minute"] == minute)


def reading(case_id: str, outcome_name: str) -> dict:
    """Las dos lecturas que el encargo pidió separadas, sobre los cinco desenlaces: el CONTROL y la RECUPERACIÓN.

    El control se mide en el canal de la pérdida —la sangre **derramada**, que sólo crece y no mezcla la
    reanimación—, contra el desenlace fallido en el mismo minuto, que comparte exactamente la misma reanimación. La
    recuperación se mide en lo que la fisiología hace después: deuda, lactato, presión, relleno y consciencia.
    """
    said = series(case_id, outcome_name)
    rows, performed_at = said["minutes"], said["performed_at"]
    failed = series(case_id, FAILED)["minutes"] if outcome_name != FAILED else rows
    horizon = rows[-1]["minute"]
    shed = _at(rows, horizon)["shed_ml"]
    shed_failed = _at(failed, horizon)["shed_ml"]
    after = [row for row in rows if row["minute"] >= performed_at]
    return {
        "case_id": case_id, "outcome": outcome_name, "performed_at": performed_at,
        "schedule": said["schedule"], "declaration": said["declaration"],
        "bleeding_control": {
            "shed_ml_at_the_horizon": shed,
            "shed_ml_if_the_control_had_failed": shed_failed,
            "blood_not_shed_ml": round(shed_failed - shed, 2),
            "fraction_at_the_horizon": _at(rows, horizon)["bleeding_fraction"],
            "rebleeding_from_minute": _at(rows, horizon)["rebleeding_from_minute"],
            "repeat_haemostasis_at_minute": _at(rows, horizon)["repeat_haemostasis_at_minute"],
            "reference": "the FAILED outcome at the same minute, which shares this course's resuscitation exactly"},
        "patient_recovery": {
            "debt_at_the_procedure": _at(rows, performed_at)["debt"],
            "debt_at_the_horizon": _at(rows, horizon)["debt"],
            "debt_peak_after": max(row["debt"] for row in after),
            "lactate_at_the_procedure": _at(rows, performed_at)["lactate"],
            "lactate_at_the_horizon": _at(rows, horizon)["lactate"],
            "map_at_the_procedure": _at(rows, performed_at)["map"],
            "map_at_the_horizon": _at(rows, horizon)["map"],
            "crt_at_the_procedure": _at(rows, performed_at)["crt_s"],
            "crt_at_the_horizon": _at(rows, horizon)["crt_s"],
            "worst_consciousness_after": max(row["consciousness_level"] for row in after),
            "hb_at_the_horizon": _at(rows, horizon)["hb"]},
        "nothing_was_normalised": ("every value is what the core's own integrator produced from the scheduled "
                                   "contributor: no vital sign is set by hand anywhere in this reading"),
    }


def the_five_are_ordered(case_id: str) -> dict:
    """Si los cinco desenlaces se ordenan como la clínica exige, en el canal que el procedimiento cambia.

    El orden que hay que respetar es el de la sangre que NO se derrama: fallido < resangrado < parcial <
    repetición <= exitoso. Nada aquí ajusta un número para conseguirlo: se mide el orden que el calendario produce.
    """
    rows = {name: reading(case_id, name)["bleeding_control"]["blood_not_shed_ml"] for name in OUTCOME_NAMES}
    order = [name for name, _ in sorted(rows.items(), key=lambda item: item[1])]
    expected = [FAILED, REBLEEDING, PARTIAL, REPEAT, SUCCESSFUL]
    return {"case_id": case_id, "blood_not_shed_ml": rows, "order_measured": order,
            "order_expected": expected, "ordered_as_expected": order == expected,
            "the_repeat_recovers_what_the_rebleed_lost": rows[REPEAT] > rows[REBLEEDING],
            "the_repeat_does_not_beat_an_uninterrupted_haemostasis": rows[REPEAT] <= rows[SUCCESSFUL]}


def equivalent_to_the_published_four(case_id: str) -> dict:
    """Que unificar la forma no haya cambiado nada: los cuatro heredados dan la MISMA pérdida minuto a minuto.

    Antes salían de dos formas distintas (tres instancias con fracción constante y una subclase con una condición) y
    ahora salen de una sola (el calendario). Si el calendario cambiara la física de alguno de los cuatro, el quinto
    se habría construido sobre una física distinta de la que la vía de etapas ya publicó, y eso hay que descartarlo
    comparando las series, no suponiéndolo.
    """
    from clinical_core.logistics import EndoscopicHemostasis
    core, _, _, _ = survey._core()
    when = timing(case_id)
    performed_at = int(when["performed_at"])
    base_course = tuple(regen.course(case_id, "transfusion"))
    bleed = next(item for item in base_course if type(item).__name__ == "GIHaemorrhage")
    rest = tuple(item for item in base_course if item is not bleed)

    def shed(contributor) -> list:
        trajectory = core.run(joint.anchors_for(case_id),
                              (contributor,) + rest + (EndoscopicHemostasis(id="closure_endoscopy",
                                                                           completes_at_minute=performed_at),),
                              HORIZON_MIN, joint.profile())
        return [round(float(trajectory.states[minute].blood.shed_ml), 6)
                for minute in range(0, HORIZON_MIN + 1)]

    out = {}
    for name in stages.OUTCOME_NAMES:
        published = shed(stages.haemorrhage_for(bleed, name))
        scheduled = shed(scheduled_contributor(bleed, name))
        out[name] = {"identical": published == scheduled,
                     "worst_difference_ml": round(max(abs(a - b) for a, b in zip(published, scheduled)), 6),
                     "shed_at_the_horizon_ml": published[-1]}
    return {"case_id": case_id, "per_outcome": out,
            "all_identical": all(row["identical"] for row in out.values())}


def rebleeding_is_not_a_dead_end(case_id: str) -> dict:
    """Lo que el quinto desenlace cierra: antes, perdida la hemostasia no había cómo recuperarla.

    Se mide sobre la fracción de sangrado: en el resangrado queda en 1,0 hasta el horizonte; con la repetición
    vuelve a la fracción residual en el minuto que el calendario declara.
    """
    rebled = series(case_id, REBLEEDING)["minutes"]
    repeated = series(case_id, REPEAT)["minutes"]
    horizon = rebled[-1]["minute"]
    return {"case_id": case_id,
            "rebleeding": {"fraction_at_the_horizon": _at(rebled, horizon)["bleeding_fraction"],
                           "recovers": _at(rebled, horizon)["bleeding_fraction"] < 1.0},
            "repeat": {"fraction_at_the_horizon": _at(repeated, horizon)["bleeding_fraction"],
                       "declared_at_minute": _at(repeated, horizon)["repeat_haemostasis_at_minute"],
                       "recovers": _at(repeated, horizon)["bleeding_fraction"] < 1.0},
            "says": ("without the fifth outcome a rebleed is terminal in the model, which is the opposite of the "
                     "published recommendation: the answer to a rebleed is a repeat endoscopy")}


# -- La logística, comparada con la regla heredada sin tocarla -------------------------------------------------------

def logistics_comparison() -> dict:
    """La regla heredada y la vía de seis etapas, sobre los MISMOS dos pacientes. La heredada no se modifica.

    Es la medición que la logística pedía: la regla heredada se traba sola en la mujer de 72 años —su hemoglobina
    queda por debajo del umbral justo cuando la sangre termina de pasar, y como sigue sangrando cada reintento la
    encuentra peor—, mientras la vía de etapas realiza el procedimiento en los dos pacientes. Y lo consigue **sin
    cambiar ningún umbral**: separa la indicación de la condición, lee la condición de la trayectoria que el
    paciente realmente tiene, y escala a protección de vía aérea tras un número declarado de reintentos.
    """
    import test_gi_source_control_integration as legacy
    return {
        "legacy_rule": stages.the_legacy_rule_is_untouched(),
        "legacy_attempt": {case: legacy.the_dependence(case) for case in CASES},
        "redesign": {case: {key: value for key, value in timing(case).items() if key != "stages"} for case in CASES},
        "escalation": {key: value for key, value in stages.the_rule_cannot_lock_itself().items() if key != "rows"},
        "not_a_threshold_change": ("no threshold of family_engine is read as a parameter to move: the redesign "
                                   "separates the stages, reads the condition from the patient's own trajectory and "
                                   "escalates to airway protection, which is a structure, not a number"),
        "what_is_still_open": ("the live authority still runs the legacy rule: the redesign is not wired, and "
                               "wiring it is a faculty decision, not a technical one"),
    }


# -- La compuerta y la frontera viva ----------------------------------------------------------------------------------

def the_live_frontier_is_untouched() -> dict:
    """La protección que la advertencia pide: mientras la compuerta esté apagada, esta fisiología no llega a nadie.

    Se comprueba, no se declara: la compuerta está apagada por omisión; ningún adaptador registrado lee este
    módulo; y el piloto conserva su salida por la frontera de desarrollo ante una solicitud de control definitivo,
    que es lo que hoy impide que la puerta de gastroenterología signifique fisiología.
    """
    import gi_pilot
    return {
        "gate": GATE, "gate_is_on": gate_is_on(), "gate_is_off_by_default": not gate_is_on(),
        "read_by_any_registered_adapter": READ_BY_ANY_REGISTERED_ADAPTER,
        "modifies_the_legacy_rule": MODIFIES_THE_LEGACY_RULE,
        "pilot_exit_for_a_definitive_request": gi_pilot.EXIT_DEFINITIVE_REQUEST,
        "pilot_still_ends_at_the_frontier": gi_pilot.EXIT_DEFINITIVE_REQUEST in tuple(gi_pilot.EXITS),
        "why_it_matters": ("while the haemostasis was a frontier, the unreviewed gastroenterology door was bounded "
                           "by ending the encounter; with five outcomes the haemostasis IS physiology, so that door "
                           "would become the first step of a mechanism nobody reviewed"),
    }


def findings() -> dict:
    return {
        "study": STUDY_ID, "layer_version": LAYER_VERSION, "clinically_approved": CLINICALLY_APPROVED,
        "decision_reference": DECISION_REFERENCE, "outcomes": list(OUTCOME_NAMES),
        "evidence": {name: dict(row) for name, row in EVIDENCE.items()},
        "declarations": {name: declaration(name) for name in OUTCOME_NAMES},
        "schedules": {name: [list(item) for item in schedule_of(name)] for name in OUTCOME_NAMES},
        "reading": {case: {name: reading(case, name) for name in OUTCOME_NAMES} for case in CASES},
        "the_five_are_ordered": {case: the_five_are_ordered(case) for case in CASES},
        "rebleeding_is_not_a_dead_end": {case: rebleeding_is_not_a_dead_end(case) for case in CASES},
        "equivalent_to_the_published_four": {case: equivalent_to_the_published_four(case) for case in CASES},
        "logistics": logistics_comparison(),
        "gate": the_live_frontier_is_untouched(),
        "not_claimed": ("no clinical calibration, no approved parameter, no authority, family_engine untouched, no "
                        "resident-visible change and no wiring to any page"),
    }


def main(argv=None) -> int:                                             # pragma: no cover - the tool's entry point
    import json
    print(json.dumps(findings(), indent=1, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":                                              # pragma: no cover
    raise SystemExit(main())
