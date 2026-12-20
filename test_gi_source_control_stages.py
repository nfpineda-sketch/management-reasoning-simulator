"""L1.1 y L1.2: el control definitivo de la fuente, separado en seis etapas, y los cinco resultados.

EL DEFECTO que esto resuelve. La regla heredada decide la endoscopia con **una** condición instantánea —PAS ≥ 90 y
Hb ≥ 7,0, o sangre corriendo— reevaluada cada 15 minutos. La mujer de 72 años queda 0,04 g/dL por debajo justo
cuando la sangre termina de pasar y, como el sangrado sigue, **nunca vuelve a cumplir**: la regla se traba a sí
misma. Bajar el umbral para que el caso funcione no resuelve nada: dejaría la misma regla de una sola condición,
sin histéresis y sin salida.

QUÉ HACE ESTO. Separa en SEIS ETAPAS lo que la regla heredada mezclaba, cada una con su propia pregunta, su propia
respuesta y su propia evidencia:

    1 · INDICACIÓN CLÍNICA          ¿está indicada la endoscopia en este paciente?
    2 · SOLICITUD Y COORDINACIÓN    ¿se pidió, y cuánto tarda el equipo en estar?
    3 · DISPONIBILIDAD DE RECURSOS  ¿hay sala y equipo cuando el paciente los necesita?
    4 · CONDICIÓN FISIOLÓGICA       ¿es razonablemente seguro sedarlo ahora?
    5 · PREPARACIÓN Y MOMENTO       ¿qué hace falta antes, y en qué minuto se realiza?
    6 · RESULTADO                   ¿qué consiguió el procedimiento?

Lo que estaban mezclados y ahora no: **indicación** con **condición** (un paciente puede estar indicado y no ser
seguro de sedar todavía, y eso no es lo mismo que no estar indicado); **condición** con **disponibilidad** (esperar
por el equipo no es esperar por el paciente); y **control del sangrado** con **recuperación del paciente**, que es
la distinción de L1.2 y la que el encargo pidió explícitamente.

LA SALIDA QUE LA REGLA HEREDADA NO TIENE. La etapa 4 no es un umbral: es un compuesto con **histéresis** y con
**escalada**. Un paciente que no se reanima no espera indefinidamente: a partir de un número declarado de reintentos
la vía pasa a `PROCEED_WITH_AIRWAY_PROTECTION`, que es lo que la evidencia describe para la hemorragia exanguinante.
Así la regla ya no puede trabarse: o el paciente mejora, o el procedimiento se hace con protección de vía aérea.

LO QUE NO ES. Ni calibración clínica, ni parámetro aprobado, ni autoridad. **No modifica `family_engine`**: la regla
heredada se lee para compararla y sigue siendo la que corre en la autoridad viva. Las constantes de tiempo son
DECISIONES DE MODELADO declaradas; la evidencia publicada sostiene la ESTRUCTURA de las reglas, no sus números.
"""
from __future__ import annotations

import dataclasses
from types import MappingProxyType
from typing import Any, Mapping

STUDY_ID = "GI_SOURCE_CONTROL_STAGES_V1"
CLINICALLY_APPROVED = False
READ_BY_ANY_REGISTERED_ADAPTER = False
MODIFIES_THE_LEGACY_RULE = False
DECISION_REFERENCE = "encargo del 2026-12-20 (mandato de desarrollo continuo), línea 1"

#: La evidencia que sostiene cada regla, con su clase. `PUBLISHED` es un hallazgo publicado; `MODELLED` es una
#: decisión de modelado de este repositorio. Ningún número de abajo está calibrado contra un dato clínico.
PUBLISHED = "PUBLISHED_EVIDENCE"
MODELLED = "MODELLING_DECISION"
EVIDENCE: Mapping[str, Mapping[str, str]] = MappingProxyType({
    "indication_is_universal": MappingProxyType({
        "class": PUBLISHED,
        "says": "every patient admitted with acute upper gastrointestinal bleeding has an indication for upper "
                "endoscopy; the question is never whether, only when and under what conditions",
        "source": "ESGE guideline on non-variceal upper gastrointestinal haemorrhage (Gralnek et al., Endoscopy "
                  "2021), and the comparable society guidance"}),
    "within_24_hours": MappingProxyType({
        "class": PUBLISHED,
        "says": "endoscopy within 24 hours of presentation, after haemodynamic resuscitation, is the recommended "
                "timing for patients admitted with upper gastrointestinal bleeding",
        "source": "ESGE 2021"}),
    "not_routinely_under_12_hours": MappingProxyType({
        "class": PUBLISHED,
        "says": "very early endoscopy does not improve outcome in high-risk patients and is not recommended "
                "routinely: a randomised trial of endoscopy within 6 hours against 6 to 24 hours found no mortality "
                "benefit and no reduction in further bleeding",
        "source": "Lau et al., New England Journal of Medicine 2020; ESGE 2021 recommendation against routine "
                  "endoscopy under 12 hours"}),
    "resuscitate_before_sedating": MappingProxyType({
        "class": PUBLISHED,
        "says": "haemodynamic resuscitation precedes endoscopy, because sedation in an unresuscitated patient is "
                "what carries the risk, not the endoscopy itself",
        "source": "ESGE 2021; the same reasoning the legacy rule encodes with one threshold"}),
    "exsanguinating_bleeding_does_not_wait": MappingProxyType({
        "class": PUBLISHED,
        "says": "in ongoing massive haematemesis or altered consciousness, airway protection before endoscopy is the "
                "described route: the procedure is not deferred indefinitely while the patient fails to resuscitate",
        "source": "ESGE 2021 (airway protection considered in ongoing haematemesis or altered mental status)"}),
    "restrictive_transfusion": MappingProxyType({
        "class": PUBLISHED,
        "says": "a restrictive transfusion strategy with a haemoglobin threshold near 7 g/dL improves survival in "
                "acute upper gastrointestinal bleeding compared with a liberal strategy",
        "source": "Villanueva et al., New England Journal of Medicine 2013"}),
    "prokinetic_before_endoscopy": MappingProxyType({
        "class": PUBLISHED,
        "says": "pre-endoscopy erythromycin improves visualisation and reduces the need for a second look",
        "source": "ESGE 2021"}),
    "rebleeding_happens_after_successful_haemostasis": MappingProxyType({
        "class": PUBLISHED,
        "says": "rebleeding after endoscopic haemostasis is a recognised and expected event in a minority of "
                "patients, which is why the course does not end at the procedure",
        "source": "ESGE 2021 (recurrent bleeding and the role of a second endoscopy)"}),
    "the_time_constants": MappingProxyType({
        "class": MODELLED,
        "says": "every minute, fraction and count below is a MODELLING DECISION of this repository, chosen so the "
                "stages are separable and testable in a 120 to 240 minute encounter. The published evidence above "
                "supports the STRUCTURE of the rules, not these numbers",
        "source": "this module"}),
})

# -- Etapa 1: indicación clínica -------------------------------------------------------------------------------
INDICATED = "INDICATED"
NOT_INDICATED = "NOT_INDICATED"

# -- Etapa 4: condición fisiológica ----------------------------------------------------------------------------
SAFE_TO_SEDATE = "SAFE_TO_SEDATE"
NOT_SAFE_YET = "NOT_SAFE_YET"
PROCEED_WITH_AIRWAY_PROTECTION = "PROCEED_WITH_AIRWAY_PROTECTION"
#: El compuesto de la etapa 4. NO es un umbral de hemoglobina: son tres condiciones que se leen juntas, con
#: histéresis en la que se recupera y con una salida cuando no se recupera.
CONDITION = MappingProxyType({
    "map_floor_mmhg": 65.0,              # perfusión, no presión sistólica: lo que importa para sedar
    "map_release_mmhg": 60.0,            # histéresis: una vez seguro, no se vuelve atrás por 5 mmHg
    "consciousness_ceiling": 1,          # obnubilado o peor es riesgo de vía aérea, no de sedación
    "haemoglobin_floor_g_dl": 7.0,       # el umbral restrictivo publicado, como UNA de las tres condiciones
    "blood_running_counts_for_min": 30,  # la sangre ordenada cuenta como reanimación mientras pasa y 30 min más
    "retries_before_escalating": 4,      # cuatro reintentos (una hora) y la vía escala en vez de trabarse
})

# -- Etapa 2, 3 y 5: coordinación, recursos y preparación -------------------------------------------------------
COORDINATION = MappingProxyType({
    "team_arrives_after_min": 30,        # el equipo llega 30 min después de la solicitud
    "recheck_every_min": 15,             # y revisa cada 15, como la regla heredada
    "earliest_minute": 12 * 60,          # «no antes de 12 h» es la recomendación publicada...
    "earliest_minute_in_development": 0,  # ...y en un encuentro de desarrollo de 2 a 4 horas no se puede expresar:
                                          # se declara y se deja en 0, nunca se finge que se cumple
    "latest_minute": 24 * 60,            # «dentro de 24 h», que un encuentro de desarrollo sí respeta por defecto
})
RESOURCES = MappingProxyType({
    "suite_available": True,             # por omisión hay sala; un escenario puede declarar que no
    "suite_available_from_min": 0,
})
PREPARATION = MappingProxyType({
    "prokinetic_improves_visualisation": True,
    "preparation_min": 5,                # del «listo» al procedimiento
})

# -- Etapa 6: resultados ----------------------------------------------------------------------------------------
SUCCESSFUL = "SUCCESSFUL_HAEMOSTASIS"
PARTIAL = "PARTIAL_HAEMOSTASIS"
FAILED = "FAILED_HAEMOSTASIS"
REBLEEDING = "REBLEEDING_AFTER_HAEMOSTASIS"
#: Qué le hace cada resultado a la pérdida: un multiplicador de la tasa, y nada más. La RECUPERACIÓN del paciente
#: no está aquí a propósito: no es un resultado del procedimiento, es lo que la fisiología hace después.
OUTCOMES: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    SUCCESSFUL: MappingProxyType({"bleeding_after": 0.10, "rebleeds_after_min": None,
                                  "means": "el sangrado baja a la fracción residual que la familia ya declara"}),
    PARTIAL: MappingProxyType({"bleeding_after": 0.40, "rebleeds_after_min": None,
                               "means": "se consiguió menos: sigue sangrando a una fracción mayor"}),
    FAILED: MappingProxyType({"bleeding_after": 1.00, "rebleeds_after_min": None,
                              "means": "no se consiguió nada: la tasa no cambia"}),
    REBLEEDING: MappingProxyType({"bleeding_after": 0.10, "rebleeds_after_min": 45,
                                  "means": "hemostasia conseguida y perdida: vuelve a la tasa completa a los 45 min"}),
})
OUTCOME_NAMES = tuple(OUTCOMES)


class NotPartOfThisDesign(Exception):
    """Algo que este diseño no representa. Falla cerrado; nunca inventa una etapa ni un resultado."""


# -- W5: QUIÉN hace cada cosa ----------------------------------------------------------------------------------
#: La distinción que el encargo del 2026-12-20 pidió en su punto 5: *«distingue las decisiones tomadas por el
#: residente de las acciones de otros profesionales o procesos automáticos del simulador. No conviertas una
#: protección de vía aérea automática en evidencia de que el residente reconoció o manejó ese problema»*.
#:
#: La vía del control de la fuente tiene las tres clases de actor a la vez, y hasta ahora la bitácora no las
#: distinguía: todas las etapas se leían igual. Una bitácora así deja que una lectura curricular cuente la
#: **protección de vía aérea que el simulador decidió** como si el residente la hubiera reconocido.
THE_RESIDENT = "THE_RESIDENT"
ANOTHER_CLINICIAN = "ANOTHER_CLINICIAN"
THE_SIMULATOR = "THE_SIMULATOR"
ACTORS = (THE_RESIDENT, ANOTHER_CLINICIAN, THE_SIMULATOR)
#: Quién decide cada etapa, con el porqué de la atribución. La etapa 2 se parte: **pedir** la interconsulta es del
#: residente, que el equipo esté listo no lo es.
STAGE_ACTOR = MappingProxyType({
    1: (THE_SIMULATOR, "la indicación es una propiedad del caso que el modelo lee; lo del residente es PEDIRLA"),
    2: (THE_RESIDENT, "la solicitud y su momento son del residente; la disponibilidad del equipo no"),
    3: (THE_SIMULATOR, "que haya sala es configuración del escenario"),
    4: (THE_SIMULATOR, "la condición fisiológica la calcula el modelo, y la protección de vía aérea a la que escala "
                       "la hace el simulador: el residente no la pidió"),
    5: (ANOTHER_CLINICIAN, "la preparación y el momento los ejecuta el equipo de endoscopia"),
    6: (ANOTHER_CLINICIAN, "el resultado del procedimiento es de quien lo hace"),
})
#: Los nombres que el campo `limitations` del Management Trace debe llevar cuando la vía hizo algo que no es del
#: residente. Es el vocabulario que `curricular_view` lee para marcar `THE_SIMULATOR_DECIDED_THIS_STEP`.
LIMITATION_NAMES = MappingProxyType({
    PROCEED_WITH_AIRWAY_PROTECTION: "AIRWAY_PROTECTED_BY_THE_SIMULATOR_NOT_BY_THE_RESIDENT",
    "SUITE_AVAILABLE": "ENDOSCOPY_SUITE_AVAILABILITY_IS_SCENARIO_CONFIGURATION",
    "TEAM_READY": "TEAM_READINESS_IS_NOT_THE_RESIDENTS_DOING",
})


def actor_of(reading) -> str:
    """Quién decidió esta lectura de etapa. Falla cerrado ante una etapa que esta vía no declara."""
    stage = int(getattr(reading, "stage", reading.get("stage") if isinstance(reading, Mapping) else -1))
    if stage not in STAGE_ACTOR:
        raise NotPartOfThisDesign(f"stage {stage} is not one of the six this pathway declares")
    return STAGE_ACTOR[stage][0]


def what_the_resident_did(log) -> dict:
    """Lo que de esta vía es **conducta del residente**, y lo que explícitamente no lo es.

    Lo segundo importa tanto como lo primero: una lectura curricular que viera sólo la lista de etapas podría contar
    la protección de vía aérea del simulador, o la disponibilidad de la sala, como si fueran decisiones suyas.
    """
    rows = [dict(item) if isinstance(item, Mapping) else dataclasses.asdict(item) for item in log]
    mine = [row for row in rows if STAGE_ACTOR[int(row["stage"])][0] == THE_RESIDENT]
    others = [{"stage": int(row["stage"]), "name": row["name"], "verdict": row["verdict"],
               "actor": STAGE_ACTOR[int(row["stage"])][0], "why_not_the_resident": STAGE_ACTOR[int(row["stage"])][1]}
              for row in rows if STAGE_ACTOR[int(row["stage"])][0] != THE_RESIDENT]
    return {"the_residents": [{"stage": int(row["stage"]), "name": row["name"], "verdict": row["verdict"]}
                              for row in mine],
            "never_read_as_the_residents": others,
            "airway_was_protected_by_the_simulator":
                any(row["verdict"] == PROCEED_WITH_AIRWAY_PROTECTION for row in rows),
            "and_that_is_not_evidence_the_resident_recognised_it": True,
            "limitations": limitations_of(log)}


def limitations_of(log) -> list:
    """Los nombres de limitación que esta vía aporta al registro, ordenados y sin repetir."""
    rows = [dict(item) if isinstance(item, Mapping) else dataclasses.asdict(item) for item in log]
    found = {LIMITATION_NAMES[row["verdict"]] for row in rows if row["verdict"] in LIMITATION_NAMES}
    return sorted(found)


@dataclasses.dataclass(frozen=True)
class StageReading:
    """Lo que una etapa decidió en un minuto, con el porqué. Sellado: una etapa no se reescribe."""

    stage: int
    name: str
    verdict: str
    why: str
    measured: Mapping[str, Any] = dataclasses.field(default_factory=dict)


def indication(case_id: str, *, upper_gi_bleed: bool = True) -> StageReading:
    """Etapa 1. La indicación NO depende de la condición del paciente: eso es la etapa 4."""
    if upper_gi_bleed:
        return StageReading(1, "clinical indication", INDICATED,
                            EVIDENCE["indication_is_universal"]["says"], {"case_id": case_id})
    return StageReading(1, "clinical indication", NOT_INDICATED,
                        "no acute upper gastrointestinal bleeding is declared for this encounter",
                        {"case_id": case_id})


def coordination(requested_at: int | None, minute: int) -> StageReading:
    """Etapa 2. Pedirlo y que el equipo esté son dos cosas, y ninguna es la condición del paciente."""
    if requested_at is None:
        return StageReading(2, "request and coordination", "NOT_REQUESTED",
                            "nobody asked for definitive control of the source", {})
    ready_at = int(requested_at) + COORDINATION["team_arrives_after_min"]
    verdict = "TEAM_READY" if minute >= ready_at else "TEAM_ON_THE_WAY"
    return StageReading(2, "request and coordination", verdict,
                        f"the team is ready {COORDINATION['team_arrives_after_min']} minutes after the request",
                        {"requested_at": int(requested_at), "team_ready_at": ready_at, "minute": minute})


def resources(minute: int, *, suite_available: bool = True, from_minute: int = 0) -> StageReading:
    """Etapa 3. Esperar por la sala no es esperar por el paciente, y confundirlas escondía el defecto."""
    if not suite_available:
        return StageReading(3, "resource availability", "NO_SUITE",
                            "no endoscopy suite or team is available in this scenario", {"minute": minute})
    verdict = "SUITE_AVAILABLE" if minute >= int(from_minute) else "SUITE_NOT_YET"
    return StageReading(3, "resource availability", verdict, "the suite's availability, declared by the scenario",
                        {"minute": minute, "available_from": int(from_minute)})


def physiological_condition(*, minute: int, map_mmhg: float, consciousness_level: int, haemoglobin: float,
                            blood_running_until: int | None, retries: int,
                            already_safe: bool = False) -> StageReading:
    """Etapa 4. El compuesto, con histéresis y con salida. NO es un umbral de hemoglobina.

    Tres condiciones leídas juntas —perfusión, vía aérea y capacidad de transporte—, la sangre ordenada contando
    como reanimación mientras pasa y un rato más, y una **escalada** cuando el paciente no se reanima: a partir de
    `retries_before_escalating` la vía pasa a protección de vía aérea en vez de volver a esperar. Eso es lo que
    impide que la regla se trabe, y es lo que la evidencia describe para la hemorragia que no cede.
    """
    floor = CONDITION["map_release_mmhg"] if already_safe else CONDITION["map_floor_mmhg"]
    transfusing = blood_running_until is not None and minute <= int(blood_running_until)
    measured = {"minute": minute, "map": round(float(map_mmhg), 1), "map_floor_applied": floor,
                "consciousness_level": int(consciousness_level), "haemoglobin": round(float(haemoglobin), 3),
                "blood_counts_as_resuscitation": transfusing, "retries": int(retries)}
    perfusion_ok = float(map_mmhg) >= floor
    airway_ok = int(consciousness_level) <= CONDITION["consciousness_ceiling"]
    carrying_ok = float(haemoglobin) >= CONDITION["haemoglobin_floor_g_dl"] or transfusing
    if perfusion_ok and airway_ok and carrying_ok:
        return StageReading(4, "physiological condition", SAFE_TO_SEDATE,
                            "perfusion, airway and carrying capacity are all acceptable for sedation", measured)
    if int(retries) >= CONDITION["retries_before_escalating"]:
        return StageReading(4, "physiological condition", PROCEED_WITH_AIRWAY_PROTECTION,
                            EVIDENCE["exsanguinating_bleeding_does_not_wait"]["says"],
                            {**measured, "escalated_after_retries": CONDITION["retries_before_escalating"]})
    failing = [name for name, ok in (("perfusion", perfusion_ok), ("airway", airway_ok),
                                     ("carrying capacity", carrying_ok)) if not ok]
    return StageReading(4, "physiological condition", NOT_SAFE_YET,
                        f"not safe to sedate yet: {', '.join(failing)}", {**measured, "failing": failing})


def preparation(minute: int, *, prokinetic_given: bool = False) -> StageReading:
    """Etapa 5. Lo que hace falta antes y cuánto tarda, separado de si el paciente está listo."""
    return StageReading(5, "preparation and timing", "READY_IN",
                        "the minutes between 'go' and the procedure, and whether visualisation was improved",
                        {"minute": minute, "preparation_min": PREPARATION["preparation_min"],
                         "prokinetic_given": bool(prokinetic_given),
                         "performed_at": minute + PREPARATION["preparation_min"]})


def outcome(name: str, performed_at: int) -> StageReading:
    """Etapa 6. Qué consiguió el procedimiento, y SÓLO eso: la recuperación del paciente no es un resultado."""
    if name not in OUTCOMES:
        raise NotPartOfThisDesign(f"{name!r} is not one of the declared outcomes: {list(OUTCOMES)}")
    row = OUTCOMES[name]
    return StageReading(6, "outcome", name, row["means"],
                        {"performed_at": int(performed_at), "bleeding_after": row["bleeding_after"],
                         "rebleeds_after_min": row["rebleeds_after_min"],
                         "this_is_not_recovery": "the outcome changes the bleeding; whether the patient recovers is "
                                                 "what the physiology does afterwards, and it is read separately"})


# -- El contribuidor del resangrado: lo ÚNICO que el núcleo no expresa con una instancia distinta ---------------
#
# Los otros tres resultados no necesitan código nuevo: `GIHaemorrhage` ya lleva `fraction_after_hemostasis` como
# campo, así que una hemostasia exitosa, una parcial y una fallida son TRES INSTANCIAS del mismo contribuidor del
# núcleo con 0,10, 0,40 y 1,00. Sólo el resangrado necesita que la fracción vuelva a subir en un minuto posterior,
# y eso es una subclase de desarrollo en esta capa, como `runtime_tone_support.NorepinephrineRateHistory` lo es del
# escritor de norepinefrina del núcleo. `clinical_core/` no se edita.
def rebleeding_contributor(base, *, rebleeds_after_min: int):
    """El mismo contribuidor de la hemorragia, con la fracción volviendo a 1 tras la hemostasia.

    Se construye por composición y no por herencia declarada en el módulo, para que la clase viva sólo mientras el
    estudio corre y nada registrada la vea.
    """
    from clinical_core import signals as names

    class StagedRebleeding(type(base)):
        """SYNTHETIC_ONLY, de desarrollo: hemostasia conseguida y perdida. No es un escritor de familia."""

        type_name = "gi_haemorrhage_with_rebleeding"

        def contribute(self, state, minute, signals, anchors, profile):
            heard = tuple(s for s in self.heard(signals, names.ENDOSCOPIC_HEMOSTASIS) if s.since_minute <= minute)
            if heard and minute >= min(s.since_minute for s in heard) + int(rebleeds_after_min):
                # Vuelto a sangrar: se contribuye como si no hubiera habido hemostasia, con la tasa completa.
                plain = dataclasses.replace(self, fraction_after_hemostasis=1.0)
                return super(StagedRebleeding, plain).contribute(state, minute, signals, anchors, profile)
            return super().contribute(state, minute, signals, anchors, profile)

    return StagedRebleeding(**{field.name: getattr(base, field.name) for field in dataclasses.fields(base)})


def haemorrhage_for(base, outcome_name: str):
    """El contribuidor de la hemorragia que este resultado necesita. Tres son instancias; uno es la subclase."""
    if outcome_name not in OUTCOMES:
        raise NotPartOfThisDesign(f"{outcome_name!r} is not one of the declared outcomes")
    row = OUTCOMES[outcome_name]
    made = dataclasses.replace(base, fraction_after_hemostasis=float(row["bleeding_after"]))
    if row["rebleeds_after_min"] is None:
        return made
    return rebleeding_contributor(made, rebleeds_after_min=int(row["rebleeds_after_min"]))


# -- La máquina de las seis etapas, corrida contra una trayectoria real -----------------------------------------
def pathway(case_id: str, *, requested_at: int | None = 0, outcome_name: str = SUCCESSFUL,
            suite_available: bool = True, suite_from: int = 0, prokinetic_given: bool = False,
            horizon: int = 240) -> dict:
    """Las seis etapas, minuto a minuto, sobre la fisiología ya reparada (D0, D2, D4).

    El procedimiento se realiza cuando las SEIS etapas lo permiten, no cuando una condición se cumple. La condición
    fisiológica se lee de la trayectoria **que el paciente realmente tiene**, no del motor heredado: así la
    coordinación, los recursos y el paciente se pueden separar.
    """
    import test_gi_arrival_severity_survey as survey
    import test_gi_consciousness_response as d4
    import test_gi_integral_regeneration as regen
    core, _, _, _ = survey._core()
    anchors = d4.anchors_for(case_id)
    profile = d4.profile()
    base_course = tuple(regen.course(case_id, "transfusion"))
    base_bleed = next(item for item in base_course if type(item).__name__ == "GIHaemorrhage")
    rest = tuple(item for item in base_course if item is not base_bleed)
    # Primera pasada: el curso SIN procedimiento, que es de donde se lee la condición del paciente minuto a minuto.
    first = core.run(anchors, base_course, horizon, profile)
    rows = {int(row.minute): row for row in first.derived()}
    blood_until = 60          # las dos unidades pasan en 60 minutos (0,0333 u/min), declarado por el curso base
    said = indication(case_id)
    log = [said]
    if said.verdict != INDICATED:
        return {"case_id": case_id, "performed": False, "stages": [dataclasses.asdict(s) for s in log],
                "why_not": "no indication"}
    retries, go_at, condition_reading = 0, None, None
    already_safe = False
    minute = 0
    while minute <= horizon:
        team = coordination(requested_at, minute)
        suite = resources(minute, suite_available=suite_available, from_minute=suite_from)
        if team.verdict != "TEAM_READY" or suite.verdict != "SUITE_AVAILABLE":
            # La bitácora guarda POR QUÉ no se procedió, y lo guarda la primera vez que cada etapa lo dice: un
            # registro que sólo tiene la indicación no explica nada.
            for said_stage in (team, suite):
                if not any(row.stage == said_stage.stage and row.verdict == said_stage.verdict for row in log):
                    log.append(said_stage)
            minute += COORDINATION["recheck_every_min"]
            continue
        row = rows[minute]
        condition_reading = physiological_condition(
            minute=minute, map_mmhg=float(row.map), consciousness_level=int(row.consciousness_level),
            haemoglobin=float(first.states[minute].hb), blood_running_until=blood_until, retries=retries,
            already_safe=already_safe)
        log += [team, suite, condition_reading]
        if condition_reading.verdict in (SAFE_TO_SEDATE, PROCEED_WITH_AIRWAY_PROTECTION):
            already_safe = True
            go_at = minute
            break
        retries += 1
        minute += COORDINATION["recheck_every_min"]
    if go_at is None:
        return {"case_id": case_id, "performed": False, "stages": [dataclasses.asdict(s) for s in log],
                "why_not": "the six stages never all allowed it inside the horizon"}
    ready = preparation(go_at, prokinetic_given=prokinetic_given)
    performed_at = int(ready.measured["performed_at"])
    result = outcome(outcome_name, performed_at)
    log += [ready, result]
    # Segunda pasada: el MISMO curso con el contribuidor que el resultado pide y la hemostasia en su minuto.
    from clinical_core.logistics import EndoscopicHemostasis
    staged = (haemorrhage_for(base_bleed, outcome_name),) + rest + (
        EndoscopicHemostasis(id="staged_endoscopy", completes_at_minute=performed_at),)
    second = core.run(anchors, staged, horizon, profile)
    return {"case_id": case_id, "performed": True, "performed_at": performed_at, "go_at": go_at,
            "retries": retries, "outcome": outcome_name,
            "condition_verdict": condition_reading.verdict,
            "stages": [dataclasses.asdict(s) for s in log],
            "trajectory": second, "without_the_procedure": first}


def recovery_reading(case_id: str, outcome_name: str, *, horizon: int = 240, **changes) -> dict:
    """L1.2: el control del sangrado y la recuperación del paciente, LEÍDOS POR SEPARADO.

    Son dos cosas distintas y el encargo pidió distinguirlas. El control se mide en el canal del volumen perdido;
    la recuperación, en la deuda, el lactato, la presión y la consciencia, que son lo que la fisiología hace
    después y no lo que el procedimiento consiguió. Nada se normaliza: no hay un solo valor fijado a mano.
    """
    said = pathway(case_id, outcome_name=outcome_name, horizon=horizon, **changes)
    if not said["performed"]:
        return {**{k: v for k, v in said.items() if k not in ("trajectory", "without_the_procedure")},
                "bleeding_control": None, "patient_recovery": None}
    after = said["trajectory"]
    performed_at = said["performed_at"]
    rows_after = {int(row.minute): row for row in after.derived()}
    # La referencia del canal del sangrado es la hemostasia FALLIDA y no «sin procedimiento»: las cuatro comparten
    # exactamente la misma reanimación, así que la diferencia de volumen entre ellas es la hemorragia y nada más.
    # Medir contra «sin procedimiento» mezclaba el sangrado con el volumen que la reanimación añade, y por eso daba
    # una pérdida negativa: el paciente gana volumen mientras sangra.
    if outcome_name == FAILED:
        reference = after
    else:
        reference = pathway(case_id, outcome_name=FAILED, horizon=horizon, **changes)["trajectory"]
    # El volumen que la hemostasia CONSERVÓ, contra la hemostasia fallida y en el mismo minuto. No se mide «cuánto
    # perdió», porque V es el volumen NETO y la reanimación lo sube mientras el paciente sangra: restar dos minutos
    # de la misma curva mezcla las dos cosas y da una pérdida negativa.
    volume_after = round(float(after.states[horizon].V - reference.states[horizon].V), 2)
    volume_before = round(float(reference.states[horizon].V - reference.states[horizon].V), 2)
    # Y la ventana corta: a las cuatro horas la deuda ya se aclaró en los cuatro desenlaces (la constante de
    # aclaramiento es de 60 minutos), así que la diferencia entre ellos sólo se ve antes. Se mide a +60 minutos.
    short = min(performed_at + 60, horizon)
    debt_peak = max(float(after.states[m].D) for m in range(performed_at, horizon + 1))
    debt_end = float(after.states[horizon].D)
    lactate = [round(float(rows_after[m].lactate), 3) for m in (performed_at, horizon)]
    return {
        "case_id": case_id, "outcome": outcome_name, "performed_at": performed_at,
        "condition_verdict": said["condition_verdict"], "retries": said["retries"],
        # (a) CONTROL DEL SANGRADO: sólo el canal de la pérdida
        "bleeding_control": {
            "volume_preserved_against_failed_control_ml": volume_after,
            "delivery_rel_60_min_after": round(float(rows_after[short].delivery_rel), 4),
            "reference": "the FAILED outcome at the same minute, which shares this course's resuscitation exactly: "
                         "the difference in circulating volume is the haemorrhage and nothing else"},
        # (b) RECUPERACIÓN DEL PACIENTE: lo que la fisiología hace después, en sus propias variables
        "patient_recovery": {
            "debt_at_the_procedure": round(float(after.states[performed_at].D), 2),
            "debt_60_min_after": round(float(after.states[short].D), 2),
            "debt_peak_after": round(debt_peak, 2), "debt_at_the_horizon": round(debt_end, 2),
            "debt_fell_below_the_peak": debt_end < debt_peak,
            "lactate_at_the_procedure_and_horizon": lactate,
            "lactate_60_min_after": round(float(rows_after[short].lactate), 3),
            "lactate_fell": lactate[1] < lactate[0],
            "map_60_min_after": round(float(rows_after[short].map), 1),
            "crt_60_min_after": round(float(rows_after[short].crt_s), 3),
            "map_at_the_procedure_and_horizon": [round(float(rows_after[performed_at].map), 1),
                                                 round(float(rows_after[horizon].map), 1)],
            "worst_consciousness_after": max(int(rows_after[m].consciousness_level)
                                             for m in range(performed_at, horizon + 1)),
            "crt_at_the_procedure_and_horizon": [round(float(rows_after[performed_at].crt_s), 3),
                                                 round(float(rows_after[horizon].crt_s), 3)]},
        "nothing_was_normalised": ("no vital sign is set by hand anywhere in this reading: every value is what the "
                                   "core's own integrator produced from the staged contributors"),
    }


def the_rule_cannot_lock_itself(*, map_mmhg: float = 55.0, haemoglobin: float = 6.5,
                                consciousness_level: int = 0) -> dict:
    """La prueba del defecto: un paciente que NO se reanima, reintento tras reintento.

    Con la regla heredada eso es un bucle sin salida —y con 0,04 g/dL de diferencia, un bucle para siempre—. Aquí la
    etapa 4 escala: a partir de `retries_before_escalating` el veredicto pasa a protección de vía aérea, que es lo
    que la evidencia describe, y el procedimiento ocurre.
    """
    rows = []
    for retries in range(CONDITION["retries_before_escalating"] + 2):
        said = physiological_condition(minute=60 + 15 * retries, map_mmhg=map_mmhg,
                                       consciousness_level=consciousness_level, haemoglobin=haemoglobin,
                                       blood_running_until=None, retries=retries)
        rows.append({"retries": retries, "verdict": said.verdict, "why": said.why})
    return {"rows": rows, "escalated": any(row["verdict"] == PROCEED_WITH_AIRWAY_PROTECTION for row in rows),
            "escalated_at_retry": next((row["retries"] for row in rows
                                        if row["verdict"] == PROCEED_WITH_AIRWAY_PROTECTION), None),
            "says": ("the pathway never loops for ever: either the patient becomes safe to sedate, or the procedure "
                     "goes ahead with airway protection")}


def the_legacy_rule_is_untouched() -> dict:
    """La regla heredada se lee para compararla, y sigue siendo la que corre en la autoridad viva."""
    import family_engine
    return {"endoscopy_min_hemoglobin": family_engine.GI_BLEED["endoscopy_min_hemoglobin"],
            "endoscopy_min_sbp": family_engine.GI_BLEED["endoscopy_min_sbp"],
            "modified": MODIFIES_THE_LEGACY_RULE,
            "says": ("the redesign runs beside the legacy rule, not instead of it: family_engine is the live "
                     "authority and its thresholds are clinical parameters this mandate does not change")}


def findings() -> dict:
    return {"study": STUDY_ID, "clinically_approved": CLINICALLY_APPROVED,
            "modifies_the_legacy_rule": MODIFIES_THE_LEGACY_RULE,
            "decision_reference": DECISION_REFERENCE,
            "evidence": {name: dict(row) for name, row in EVIDENCE.items()},
            "condition": dict(CONDITION), "coordination": dict(COORDINATION),
            "outcomes": {name: dict(row) for name, row in OUTCOMES.items()},
            "cannot_lock_itself": the_rule_cannot_lock_itself(),
            "legacy_rule": the_legacy_rule_is_untouched(),
            "recovery": {case: {name: recovery_reading(case, name)
                                for name in OUTCOME_NAMES}
                         for case in ("gi_bleed_57m", "gi_bleed_72f")},
            "not_claimed": ("no clinical calibration, no approved parameter, no authority, family_engine is not "
                            "modified and no resident-visible change")}
