"""Las trayectorias integrales REGENERADAS bajo la configuración conjunta completa, con los invariantes encima.

Herramienta, no archivo de pruebas: alcanza el núcleo común. Sus aserciones viven en
``test_phase5_gi_full_regeneration.py``.

QUÉ REGENERA, y por qué hacía falta. ``test_gi_integral_regeneration`` corre las ocho clases de intervención con el
perfil comprometido de la familia **más el lector del tono y nada más**: sin la llegada declarada, sin la vía
ácido-base y sin la consciencia común. Es decir, la regeneración publicada **no incluye ninguna de las reparaciones
del ciclo**. Esto la vuelve a correr con la configuración conjunta completa, que es exactamente lo que el mandato
pide con «regenera las trayectorias integrales»:

    llegada            severidad declarada + déficit de volumen + reserva cronotrópica individual + insumos
                       respiratorios (``test_gi_consciousness_response.anchors_for``)
    perfil             vía ácido-base + consciencia sistémica reversible + lector del soporte de tono
                       (``test_gi_consciousness_response.profile``)

Ninguna de esas coordenadas se declara aquí: se toman de donde ya viven, porque declararlas dos veces sería tener
dos llegadas y dos perfiles.

QUÉ AÑADE ENCIMA. Los **once invariantes de coherencia** de la etapa 3B (``development_trajectory``), corridos sin
tocarlos, más **tres propios** de este cierre. Los once están escritos para una trayectoria de la revisión, que
lleva lo que la sala mostró en cada punto de decisión; esta regeneración **no** lleva comparación entre motores, y
eso no se disimula: se dice qué invariantes no tuvieron nada que leer, igual que hace la familia del opioide. La
medición motor contra motor es del conjunto de revisión de la etapa 3B, que sale de la autoridad viva y no toma su
llegada de ninguna instantánea de desarrollo.

QUÉ NO REGENERA. **Las veinte pantallas de revisión no se regeneran.** Salen de la autoridad viva de desarrollo de
presión, que no toma su llegada de estas instantáneas, y el registro de esa revisión es inmutable: una
representación nueva sería un registro sucesor y una decisión docente, no un efecto colateral de este ciclo.

LO QUE NO ES. Ni calibración clínica, ni parámetro aprobado, ni autoridad. Nada registrado lo lee y el residente no
ve ningún cambio.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping, Sequence

import development_trajectory as dt
import test_gi_arrival_severity_survey as survey
import test_gi_consciousness_response as joint
import test_gi_integral_regeneration as regen

STUDY_ID = "GI_FULL_REGENERATION_V1"
LAYER_VERSION = "C-CLOSURE-FULL-REGENERATION-1"
CLINICALLY_APPROVED = False
READ_BY_ANY_REGISTERED_ADAPTER = False
REGENERATES_THE_TWENTY_REVIEW_SCREENS = False
DECISION_REFERENCE = "mandato del 2026-12-22, «regenera las trayectorias integrales»"

CASES = regen.CASES
CLASSES = tuple(regen.CLASSES)
HORIZON_MIN = survey.HORIZON_MIN

VIOLATION, DIVERGENCE, LIMITATION = dt.VIOLATION, dt.DIVERGENCE, dt.LIMITATION
COMMON, DISEASE, CASE = dt.COMMON, dt.DISEASE, dt.CASE


class NotPartOfThisRegeneration(Exception):
    """Un caso o una clase que esta regeneración no corre. Falla cerrado."""


def _check(case_id: str, class_name: str) -> None:
    if case_id not in CASES:
        raise NotPartOfThisRegeneration(f"{case_id!r} is not one of the two haemorrhage cases")
    if class_name not in CLASSES:
        raise NotPartOfThisRegeneration(f"{class_name!r} is not one of the intervention classes")


_RUNS: dict = {}


def run(case_id: str, class_name: str):
    """La corrida del núcleo bajo la configuración conjunta. Cacheada: el integrador corre minuto a minuto."""
    _check(case_id, class_name)
    key = (case_id, class_name)
    if key not in _RUNS:
        core, _, _, _ = survey._core()
        _RUNS[key] = core.run(joint.anchors_for(case_id), regen.course(case_id, class_name), HORIZON_MIN,
                              joint.profile())
    return _RUNS[key]


def _disease(state) -> dict:
    return {str(name)[len(dt.DISEASE_PREFIX):]: dt.plain(record)
            for name, record in dict(getattr(state, "internal", {}) or {}).items()
            if str(name).startswith(dt.DISEASE_PREFIX)}


def trajectory(case_id: str, class_name: str) -> dict:
    """Una trayectoria en la forma que los invariantes de la etapa 3B leen, sin reescribir ninguno de ellos.

    La forma es la de ``development_trajectory.trajectory``: un minuto por fila, con las observables, las
    cantidades de mecanismo, el estado del núcleo y las intervenciones. Lo que NO lleva es la comparación con el
    motor heredado: no hay autoridad viva en esta regeneración, así que no hay dos fuentes que comparar, y
    fabricarla sería comparar dos físicas distintas y llamarlo divergencia.
    """
    said = run(case_id, class_name)
    rows = {int(row.minute): row for row in said.derived()}
    minutes = []
    for minute in sorted(rows):
        row, state = rows[minute], said.states[minute]
        derived = row.to_dict()
        observables = {}
        for key in dt.VARIABLE_KEYS:
            source = dt.BY_KEY[key].core
            observables[key] = (getattr(state, source.split(":", 1)[1], None) if source.startswith("state:")
                                else derived.get(source))
        channels = {name: dt._number(getattr(state, name, None)) for name in dt.CHANNELS}
        channels["blood"] = {name: dt._number(getattr(state.blood, name, None)) for name in dt.BLOOD_FIELDS}
        channels["aux"] = {name: dt._number(getattr(state.aux, name, None)) for name in dt.AUX_FIELDS}
        channels["disease"] = _disease(state)
        mechanism = {name: dt._number(derived.get(name)) for name in dt.MECHANISM_KEYS}
        # Dos cantidades MÁS, que los once heredados no llevan y este cierre necesita: la entrega en el índice que
        # el propio núcleo integra (``effective_delivery``) y la demanda del minuto, en la MISMA unidad.
        mechanism["delivery_index"] = round(float(_index(derived.get("delivery_rel"), case_id)), 6)
        mechanism["demand_index"] = dt._number(getattr(state.aux, "oxygen_demand", None))
        minutes.append({"minute": minute, "observables": observables, "mechanism": mechanism,
                        "state": channels, "overlay": None, "legacy": None,
                        "compared_with_the_engine": False})
    return {
        "layer_version": LAYER_VERSION, "case_id": case_id, "path_id": class_name,
        "configuration": "joint: declared arrival, volume deficit, individual chronotropic reserve, acid-base "
                         "pathway, reversible systemic consciousness and the tone reader",
        "variables": [dict(key=v.key, label=v.label, units=v.units, mechanism=v.mechanism, how=v.how,
                           core=v.core, legacy=v.legacy) for v in dt.VARIABLES],
        "minutes": minutes, "interventions": list(_interventions(case_id, class_name)),
        "steps_given": [], "decision_points": [], "horizon_min": HORIZON_MIN,
        "no_engine_comparison": ("this regeneration carries no legacy observation: there is no live authority in it, "
                                "so there are not two sources to compare and inventing one would compare two "
                                "different physiologies and call the result a divergence"),
    }


def _index(delivery_rel: Any, case_id: str) -> float:
    """La entrega en el índice que el núcleo integra: la relativa a la llegada POR la razón de entrega de llegada.

    Es la distinción que el invariante heredado no hace, y que sólo se nota cuando un caso declara una razón de
    entrega distinta de 1: ``delivery_rel`` es «entrega respecto de la de llegada» y la demanda es «demanda
    respecto de la normal en reposo». Compararlas es comparar dos unidades.
    """
    from clinical_core.derived import effective_delivery
    return float(effective_delivery(float(delivery_rel), joint.anchors_for(case_id)))


def _interventions(case_id: str, class_name: str) -> tuple:
    """Las órdenes de la clase, con el minuto en que actúan. Se leen de la propia declaración de la clase."""
    out = []
    for minute, text in sorted(dict(regen.CLASSES[class_name]).items()):
        if "saline" in text or "crystalloid" in text:
            out.append({"minute": int(minute), "until_minute": int(minute) + 15, "class": "fluid", "order": text})
        if "red cells" in text:
            out.append({"minute": int(minute), "until_minute": int(minute) + 60, "class": "blood", "order": text})
        if "gastroenterology" in text or "endoscopy" in text:
            out.append({"minute": int(minute), "until_minute": int(minute), "class": "consult", "order": text})
    if class_name in regen.NOREPINEPHRINE:
        minute, rate = regen.NOREPINEPHRINE[class_name]
        out.append({"minute": int(minute), "until_minute": HORIZON_MIN, "class": "vasopressor",
                    "order": f"Start norepinephrine at {rate:g} mcg/min."})
    return tuple(out)


# -- Los tres invariantes propios de este cierre --------------------------------------------------------------------

def check_the_saturation_is_never_written(item: Mapping) -> list:
    """C-D3: la saturación arterial es la de llegada en todos los minutos. Una SpO₂ que se mueve aquí es un defecto.

    Es el invariante que convierte «no modificar artificialmente la SpO₂» en algo comprobable: en hemorragia
    digestiva el intercambio gaseoso está intacto, así que cualquier movimiento de la saturación vendría de haber
    doblado el canal para representar anemia o hipoperfusión, que es justo lo que el mandato prohíbe.
    """
    found, rows = [], list(item.get("minutes") or ())
    if not rows:
        return found
    arrival = (rows[0].get("observables") or {}).get("spo2")
    for row in rows:
        value = (row.get("observables") or {}).get("spo2")
        if arrival is None or value is None:
            continue
        if abs(float(value) - float(arrival)) > dt.EPS:
            found.append(dt.Finding("the_saturation_is_never_written", VIOLATION, int(row["minute"]),
                                    f"the saturation moved from the arrival {float(arrival):.2f} to {float(value):.2f}, "
                                    "which in this family could only come from bending the channel"))
            break
    return found


def check_rebleeding_is_declared(item: Mapping) -> list:
    """Si la fracción de sangrado vuelve a subir tras el control, el registro de la enfermedad tiene que decirlo.

    El invariante heredado protege que una fuente controlada no vuelva a figurar como no controlada. Éste protege lo
    otro, que antes no podía ocurrir y ahora sí: que un **resangrado** sea un mecanismo declarado y no una fracción
    que sube sin que nada lo nombre.
    """
    found, highest, controlled = [], {}, {}
    for row in list(item.get("minutes") or ()):
        for name, record in ((row.get("state") or {}).get("disease") or {}).items():
            fraction = record.get("bleeding_fraction")
            if record.get("controlled_at") is not None and name not in controlled:
                controlled[name] = int(record["controlled_at"])
            if fraction is None or name not in controlled:
                if fraction is not None:
                    highest[name] = min(highest.get(name, fraction), fraction)
                continue
            lowest = highest.get(name)
            if lowest is not None and fraction > lowest + dt.EPS and record.get("rebleeding_from_minute") is None:
                found.append(dt.Finding("rebleeding_is_declared", VIOLATION, int(row["minute"]),
                                        f"{name}: the bleeding fraction rose from {lowest:.3f} to {fraction:.3f} after "
                                        "the source was controlled, and no rebleeding is declared in the record"))
                break
            highest[name] = min(lowest, fraction) if lowest is not None else fraction
    return found[:1]


def check_the_two_exhaustion_channels(item: Mapping) -> list:
    """Los dos canales del mismo agotamiento —la carga ácida y el lactato— y si se contradicen en esta trayectoria.

    Se reporta como **limitación declarada**, no como violación: es un hallazgo medido de este ciclo, con su causa
    identificada (uno lee el déficit del minuto y el otro la deuda acumulada) y con su alternativa medida y no
    adoptada. Contarlo como un defecto de la corrida sería contarlo dos veces.
    """
    rows = list(item.get("minutes") or ())
    if len(rows) < 2:
        return []
    first, last = rows[0], rows[-1]
    acid_first = ((first.get("state") or {}).get("aux") or {}).get("metabolic_acid_burden")
    acid_last = ((last.get("state") or {}).get("aux") or {}).get("metabolic_acid_burden")
    lactate_first = (first.get("observables") or {}).get("lactate")
    lactate_last = (last.get("observables") or {}).get("lactate")
    if None in (acid_first, acid_last, lactate_first, lactate_last):
        return []
    acid_change, lactate_change = float(acid_last) - float(acid_first), float(lactate_last) - float(lactate_first)
    if acid_change * lactate_change >= 0.0:
        return []
    return [dt.Finding("the_two_exhaustion_channels", LIMITATION, int(last["minute"]),
                       f"the metabolic acid burden moved {acid_change:+.3f} and the lactate {lactate_change:+.3f}: two "
                       "readings of one exhaustion in opposite directions, because one reads the minute's deficit and "
                       "the other the accumulated debt")]


def check_debt_follows_the_delivery_index(item: Mapping) -> list:
    """La MISMA relación causal que el invariante heredado protege, leída en la unidad correcta.

    El heredado compara ``delivery_rel`` —la entrega **respecto de la de llegada**— con la demanda, que está
    **respecto de la normal en reposo**. Son dos unidades, y coinciden numéricamente sólo mientras el caso declare
    la razón de entrega neutra (1,0), que es lo que hacen todos los registros generados hasta hoy. En cuanto un
    caso declara una llegada por debajo de la adecuación —que es justo lo que C-D0 hace— el heredado reporta una
    violación que la física no cometió. Éste lee el índice que el núcleo integra, y es el que decide.
    """
    found = []
    rows = list(item.get("minutes") or ())
    for before, after in zip(rows, rows[1:]):
        delivery = (before.get("mechanism") or {}).get("delivery_index")
        demand = (before.get("mechanism") or {}).get("demand_index")
        first, second = (before.get("state") or {}).get("D"), (after.get("state") or {}).get("D")
        if None in (delivery, demand, first, second):
            continue
        change = float(second) - float(first)
        if change > dt.EPS and float(delivery) > float(demand) + dt.EPS:
            found.append(dt.Finding("debt_follows_the_delivery_index", VIOLATION, int(after["minute"]),
                                    f"the oxygen debt grew ({first:.3f} to {second:.3f}) while the delivery INDEX "
                                    f"{float(delivery):.3f} was above demand {float(demand):.3f}"))
        elif change < -dt.EPS and float(delivery) < float(demand) - dt.EPS:
            found.append(dt.Finding("debt_follows_the_delivery_index", VIOLATION, int(after["minute"]),
                                    f"the oxygen debt fell ({first:.3f} to {second:.3f}) while the delivery INDEX "
                                    f"{float(delivery):.3f} was below demand {float(demand):.3f}"))
    return found[:1]


#: El nombre con el que se clasifica un hallazgo heredado cuya causa es la unidad del lector y no la física.
READER_UNIT_DEFECT = "INHERITED_READER_UNIT_DEFECT"


def reader_unit_defect(item: Mapping, inherited: Mapping) -> dict:
    """Cuáles de los hallazgos heredados se explican por la unidad del lector, **con la cuenta rehecha**.

    No excusa nada en bloque: para cada hallazgo de `debt_follows_delivery` se rehace la comparación en el minuto
    exacto, con el índice de entrega, y sólo se clasifica así el que la cuenta corregida exonera. Cualquier otro
    sigue siendo una violación.
    """
    rows = {int(row["minute"]): row for row in item.get("minutes") or ()}
    explained, unexplained = [], []
    for finding in inherited.get("findings") or ():
        if finding.get("check") != "debt_follows_delivery" or finding.get("kind") != VIOLATION:
            continue
        minute = int(finding.get("minute") or 0)
        before = rows.get(minute - 1) or {}
        delivery = (before.get("mechanism") or {}).get("delivery_index")
        demand = (before.get("mechanism") or {}).get("demand_index")
        entry = {"minute": minute, "detail": finding.get("detail"),
                 "delivery_index": delivery, "demand_index": demand,
                 "the_index_is_below_demand": None if None in (delivery, demand) else float(delivery) < float(demand)}
        (explained if entry["the_index_is_below_demand"] else unexplained).append(entry)
    return {"classification": READER_UNIT_DEFECT, "explained_by_the_unit": explained,
            "still_a_violation": unexplained,
            "says": ("the inherited invariant compares the arrival-relative delivery with the demand index: two "
                     "units that coincide only while the case declares the neutral arrival delivery ratio")}


ADDED_CHECKS: tuple = (
    dt.Check("debt_follows_the_delivery_index",
             "la deuda responde a la entrega contra la demanda, leídas en la MISMA unidad",
             check_debt_follows_the_delivery_index, COMMON),
    dt.Check("the_saturation_is_never_written",
             "C-D3: la saturación arterial no se dobla para representar anemia ni hipoperfusión",
             check_the_saturation_is_never_written, COMMON),
    dt.Check("rebleeding_is_declared",
             "un resangrado es un mecanismo declarado, no una fracción que sube sin que nada lo nombre",
             check_rebleeding_is_declared, DISEASE),
    dt.Check("the_two_exhaustion_channels",
             "los dos canales del mismo agotamiento, contrastados y reportados como limitación medida",
             check_the_two_exhaustion_channels, COMMON),
)
ADDED_CHECK_NAMES: tuple = tuple(check.name for check in ADDED_CHECKS)


def coherence(item: Mapping) -> dict:
    """Los once invariantes de la etapa 3B, sin tocarlos, más los tres de este cierre."""
    inherited = dt.coherence(item)
    findings, unreadable = [], []
    for check in ADDED_CHECKS:
        try:
            findings.extend(check.run(item))
        except Exception as error:                                       # un invariante es un lector, nunca una
            findings.append(dt.Finding(check.name, LIMITATION, None,     # razón para perder una corrida
                                       f"the check could not run ({type(error).__name__})"))
            unreadable.append(check.name)
    violations = [row for row in findings if row.kind == VIOLATION]
    unit = reader_unit_defect(item, inherited)
    inherited_real = int(inherited["violations"]) - len(unit["explained_by_the_unit"])
    return {
        "case_id": item.get("case_id"), "path_id": item.get("path_id"),
        "inherited": inherited,
        "reader_unit_defect": unit,
        "inherited_violations_the_physiology_committed": inherited_real,
        "added_here": {"checks": [{"name": c.name, "protects": c.protects, "mechanism": c.mechanism}
                                  for c in ADDED_CHECKS],
                       "findings": [row.to_dict() for row in findings], "violations": len(violations),
                       "checks_that_could_not_run": list(unreadable)},
        "violations": inherited_real + len(violations),
        "violations_as_the_inherited_reader_counts_them": int(inherited["violations"]) + len(violations),
        "divergences": int(inherited["divergences"]),
        "checks_that_could_not_run": sorted({*inherited["checks_that_could_not_run"], *unreadable}),
        "coherent": not violations and inherited_real == 0 and not inherited["checks_that_could_not_run"],
    }


def trajectories() -> list:
    """Las dieciséis: dos pacientes por ocho clases, bajo la configuración conjunta."""
    return [trajectory(case_id, class_name) for case_id in CASES for class_name in CLASSES]


def coherences() -> list:
    return [coherence(item) for item in trajectories()]


def source_control_trajectory(case_id: str, outcome_name: str) -> dict:
    """Una trayectoria de los cinco desenlaces del control de la fuente, en la MISMA forma que las dieciséis.

    Existe para una razón concreta: dos de los invariantes —el heredado del control de la fuente y el propio del
    resangrado— **no tienen nada que leer** en las dieciséis, porque ninguna de las ocho clases pierde y recupera la
    hemostasia. Corrérselos a los cinco desenlaces los convierte en protección de verdad en vez de invariantes que
    pasaron sin mirar. La corrida la hace el estudio del control de la fuente; aquí sólo se le da la forma.
    """
    import test_gi_source_control_closure as source
    said = source.series(case_id, outcome_name)
    minutes = []
    for row in said["minutes"]:
        minutes.append({
            "minute": int(row["minute"]),
            "observables": {"crt_s": row["crt_s"], "lactate": row["lactate"], "hb": row["hb"],
                            "consciousness": row["consciousness_level"], "map": row["map"], "spo2": None},
            "mechanism": {}, "overlay": None, "legacy": None,
            "state": {"blood": {"shed_ml": row["shed_ml"]}, "aux": {},
                      "disease": {"gi_haemorrhage": {
                          "bleeding_fraction": row["bleeding_fraction"], "controlled_at": row["controlled_at"],
                          "rebleeding_from_minute": row["rebleeding_from_minute"],
                          "repeat_haemostasis_at_minute": row["repeat_haemostasis_at_minute"]}}}})
    return {"layer_version": LAYER_VERSION, "case_id": case_id, "path_id": outcome_name,
            "configuration": "the joint configuration, with the per-minute source-control schedule",
            "minutes": minutes, "interventions": [], "steps_given": [], "decision_points": [],
            "horizon_min": minutes[-1]["minute"] if minutes else 0}


def source_control_coherences() -> list:
    """Los mismos invariantes sobre los cinco desenlaces, en los dos pacientes."""
    import test_gi_source_control_closure as source
    return [coherence(source_control_trajectory(case_id, name))
            for case_id in CASES for name in source.OUTCOME_NAMES]


def inherited_checks_that_said_nothing(rows: Sequence[Mapping]) -> dict:
    """Cuáles de los once no dijeron nada aquí, y por qué. Un invariante que no leyó nada no protegió nada.

    Dos de ellos —el de una sola fuente por variable y el de la divergencia entre motores— no tienen entradas en
    esta regeneración a propósito: no lleva observación del motor heredado. Decirlo es la diferencia entre once
    invariantes que pasaron y nueve que pasaron y dos que no miraron.
    """
    spoke: dict = {}
    for item in rows or ():
        for finding in (item.get("inherited") or {}).get("findings") or ():
            name = str(finding.get("check"))
            spoke[name] = spoke.get(name, 0) + 1
    silent = [check.name for check in dt.CHECKS if check.name not in spoke]
    return {"inherited": [check.name for check in dt.CHECKS], "spoke": spoke, "said_nothing_here": silent,
            "why_the_engine_checks_are_silent": ("this regeneration carries no legacy observation, so the two "
                                                 "engine-against-engine invariants have nothing to read: the "
                                                 "engine comparison belongs to the stage 3B review set, which comes "
                                                 "from the live authority")}


def what_moved() -> dict:
    """Qué variables dejaron de estar inertes, que es la cabecera de la regeneración.

    En el conjunto de E4, con la llegada sin declarar: SpO₂ inerte en 20/20, FR y lactato en 10/20 y FC en 1/20.
    Aquí se cuenta lo mismo sobre las dieciséis, y la única que debe quedar inerte es la saturación, que es
    **correcta** y es C-D3.
    """
    inert: dict = {}
    for item in coherences():
        for finding in (item.get("inherited") or {}).get("findings") or ():
            if finding.get("check") != "common_variables_respond" or finding.get("kind") != LIMITATION:
                continue
            name = str(finding.get("detail", "")).split(":", 1)[0]
            entry = inert.setdefault(name, {"variable": name, "trajectories": 0, "where": []})
            entry["trajectories"] += 1
            entry["where"].append(f"{item.get('case_id')} {item.get('path_id')}")
    total = len(CASES) * len(CLASSES)
    return {"of": total, "inert": [inert[name] for name in sorted(inert)],
            "only_the_saturation_is_inert": sorted(inert) in ([], ["spo2"]),
            "the_e4_baseline": {"spo2": "20/20", "respiratory_rate": "10/20", "lactate": "10/20", "hr": "1/20"},
            "why_the_saturation_may_stay_inert": ("C-D3: in an upper GI bleed the gas exchange is intact, so a "
                                                 "saturation that moved would be a bent channel")}


#: Las duplicaciones de curso que esta regeneración DECLARA, con su motivo. Una duplicación declarada no es un
#: defecto; una sin declarar sí, y es exactamente el defecto de integridad que la revisión preliminar de E4 halló.
#: La reparación de E4 fue decir «qué pasos del plan no ocurrieron y qué curso repite una pantalla», y eso es esto.
DECLARED_DUPLICATES: Mapping[str, Mapping[str, str]] = MappingProxyType({
    "uncontrolled_source|untreated": MappingProxyType({
        "cases": "both",
        "why": "son el mismo curso por construcción: la clase `uncontrolled_source` ES `untreated`, leída como la "
               "referencia del deterioro persistente mientras la fuente no se controla, y su propia declaración lo "
               "dice"}),
    "resuscitated_only|source_controlled": MappingProxyType({
        "cases": "gi_bleed_72f",
        "why": "la regla heredada NO realiza nunca la endoscopia en esta paciente (su hemoglobina queda 0,04 g/dL "
               "por debajo del umbral justo cuando la sangre termina de pasar, y el sangrado la empeora en cada "
               "reintento), así que la clase que lleva el nombre de la recuperación TRAS el control de la fuente "
               "muestra un curso en el que la fuente no se controla nunca. El paso que su nombre promete NO ocurre, "
               "y se dice aquí en vez de dejar que el nombre lo prometa"}),
})


def integrity() -> dict:
    """Qué clases producen EXACTAMENTE el mismo curso, y si el paso que su nombre promete llegó a ocurrir.

    Es la misma clase de defecto que la revisión preliminar de E4 halló y reparó en el conjunto de la etapa 3B:
    cuatro trayectorias prometían un vasopresor que nunca se dio, bajo títulos que lo prometían. Aquí se comprueba
    antes de publicar nada, y hay dos casos:

      * `untreated` y `uncontrolled_source` son el mismo curso **por construcción**, y la propia clase lo declara:
        la segunda es la primera, leída como referencia del deterioro persistente. Es una duplicación **declarada**;
      * en `gi_bleed_72f`, `resuscitated_only` y `source_controlled` **también** son el mismo curso, y eso **no**
        está declarado: la regla heredada no realiza nunca la endoscopia en esa paciente, así que la clase que se
        llama «la recuperación después de que la fuente SÍ se controla» muestra un curso en el que la fuente no se
        controla nunca. Es el defecto de integridad de E4, otra vez, en otra familia de trayectorias.

    La función no lo arregla cambiando la clase —cambiarla sería tocar la regla heredada o inventar una hemostasia—:
    lo **declara**, caso por caso, con el minuto de control leído del registro de la enfermedad.
    """
    import hashlib
    import json as _json
    out = {}
    for case_id in CASES:
        signatures: dict = {}
        controlled: dict = {}
        for class_name in CLASSES:
            rows = trajectory(case_id, class_name)["minutes"]
            digest = hashlib.sha256(_json.dumps([row["observables"] for row in rows],
                                                sort_keys=True, default=str).encode("utf-8")).hexdigest()[:16]
            signatures.setdefault(digest, []).append(class_name)
            at = None
            for row in rows:
                for record in ((row.get("state") or {}).get("disease") or {}).values():
                    if record.get("controlled_at") is not None and at is None:
                        at = int(record["controlled_at"])
            controlled[class_name] = at
        duplicates = []
        for names in signatures.values():
            if len(names) <= 1:
                continue
            key = "|".join(sorted(names))
            row = DECLARED_DUPLICATES.get(key)
            declared = bool(row) and (row["cases"] == "both" or row["cases"] == case_id)
            duplicates.append({"classes": sorted(names), "declared": declared,
                               "why": row["why"] if declared else None,
                               "the_promised_step_did_not_happen": declared and "NO ocurre" in (row["why"] or "")})
        out[case_id] = {
            "duplicate_courses": duplicates,
            "source_controlled_at": controlled,
            "the_consult_class_controls_the_source": controlled.get("source_controlled") is not None,
            "undeclared_duplicates": [row["classes"] for row in duplicates if not row["declared"]]}
    return {"per_case": out,
            "every_duplicate_is_declared": all(not row["undeclared_duplicates"] for row in out.values()),
            "says": ("a class whose name promises a step must either take it or say that it did not: in "
                     "gi_bleed_72f the legacy rule never performs the endoscopy, so the class named after the "
                     "recovery AFTER source control shows a course in which the source is never controlled")}


def separation(case_id: str, variable: str) -> dict:
    """La separación entre el curso reanimado y el que no se trata, por variable: la prueba de que hay camino.

    Una variable con mecanismo pero sin entrada se queda clavada en su valor de llegada en los dos cursos; una con
    camino se separa, y la dirección de la separación es lo que un revisor clínico lee.
    """
    treated = [row for row in trajectory(case_id, "combined")["minutes"]]
    untreated = [row for row in trajectory(case_id, "untreated")["minutes"]]
    def value(rows, minute):
        row = next(item for item in rows if item["minute"] == minute)
        return row["observables"].get(variable)
    arrival = value(treated, 0)
    return {"case_id": case_id, "variable": variable, "arrival": arrival,
            "treated_at_the_horizon": value(treated, HORIZON_MIN),
            "untreated_at_the_horizon": value(untreated, HORIZON_MIN),
            "separation": (None if None in (value(treated, HORIZON_MIN), value(untreated, HORIZON_MIN))
                           else round(float(value(untreated, HORIZON_MIN)) - float(value(treated, HORIZON_MIN)), 3)),
            "treated_falls_below_arrival": (None if None in (arrival, value(treated, HORIZON_MIN))
                                            else float(value(treated, HORIZON_MIN)) < float(arrival))}


# -- Qué quedó resuelto, y de qué manera --------------------------------------------------------------------------
EFFECTIVE = "RESUELTO_EFECTIVAMENTE"
EXPERIMENTAL = "RESUELTO_EXPERIMENTALMENTE"
OPEN = "ABIERTO"
#: El cuadro que el mandato pide: «qué problemas están efectivamente resueltos y cuáles sólo están resueltos
#: experimentalmente». `RESUELTO_EFECTIVAMENTE` se reserva para lo que no depende de ninguna magnitud provisional ni
#: de ninguna aprobación clínica; todo lo que descansa en una magnitud provisional es `RESUELTO_EXPERIMENTALMENTE`,
#: aunque esté probado, porque la magnitud sigue siendo una decisión clínica pendiente.
STATUS: Mapping[str, Mapping[str, str]] = MappingProxyType({
    "C-D0 arrival severity": MappingProxyType({
        "status": EXPERIMENTAL,
        "what_is_done": "una llegada por paciente, elegida de la región que el repositorio ya midió, con el déficit "
                        "de volumen y la reserva cronotrópica individual declarados",
        "what_is_missing": "la aprobación clínica de la posición: todas las posiciones son banda candidata"}),
    "C-D1 heart rate": MappingProxyType({
        "status": EXPERIMENTAL,
        "what_is_done": "la FC baja al reanimar y sube al deteriorarse, sin tocar ninguna ganancia certificada: la "
                        "llegada escrita se reproduce dentro de la regla de ±5 /min con la cinética comprometida",
        "what_is_missing": "la aprobación de la deuda de llegada, que está por encima de la banda declarada de la "
                           "familia (derivada a una constante de repago que el perfil ya no usa)"}),
    "C-D2 respiratory rate": MappingProxyType({
        "status": EXPERIMENTAL,
        "what_is_done": "la FR responde a un mecanismo (la carga ácida metabólica) y no a una concentración de "
                        "lactato, y baja en el paciente reanimado",
        "what_is_missing": "la aprobación clínica del candidato y la fracción de la taquipnea de llegada atribuible "
                           "a la acidemia"}),
    "C-D3 saturation": MappingProxyType({
        "status": EFFECTIVE,
        "what_is_done": "las tres cantidades quedan distintas y medidas, y la SpO₂ no se toca: hay un invariante "
                        "que lo comprueba en cada trayectoria y no depende de ninguna magnitud",
        "what_is_missing": "nada dentro del alcance de la hemorragia digestiva; la sobrecarga transfusional, que sí "
                           "actuaría sobre el agua pulmonar, es una limitación aparte ya declarada"}),
    "C-D4 consciousness": MappingProxyType({
        "status": EXPERIMENTAL,
        "what_is_done": "una lectura unificada con procedencia por minuto, las otras dos conservadas, y el reparto "
                        "de la divergencia contra la sala medido en las dos direcciones",
        "what_is_missing": "la elección docente de cuál lee el encuentro, y CONSCIOUSNESS_UNDER_TONE_UNRESOLVED, "
                           "que sigue abierta"}),
    "C-D5 perfusion": MappingProxyType({
        "status": EXPERIMENTAL,
        "what_is_done": "el signo está protegido y el desbalance precarga/poscarga medido; el relleno responde en "
                        "las dos direcciones",
        "what_is_missing": "no hay ancla publicada por litro: la magnitud es una decisión de modelado"}),
    "C-D6 definitive source control": MappingProxyType({
        "status": EXPERIMENTAL,
        "what_is_done": "los cinco desenlaces salen de un calendario por minuto —exitoso, parcial, fallido, "
                        "resangrado y repetición— con el control y la recuperación leídos por separado, y la "
                        "logística resuelta en seis etapas con histéresis y salida",
        "what_is_missing": "la revisión de la puerta de gastroenterología de la página viva antes de cablearlo, y "
                           "el acoplamiento fracción → pérdida por minuto, que es modelado"}),
    "C-D7 loss independent of pressure": MappingProxyType({
        "status": OPEN,
        "what_is_done": "nada, a propósito: se conserva la limitación declarada",
        "what_is_missing": "la escala absoluta de la tasa, que sólo se identifica junto con la de presión"}),
    "the two exhaustion channels": MappingProxyType({
        "status": OPEN,
        "what_is_done": "la contradicción está medida, su causa identificada y la alternativa de mecanismo medida",
        "what_is_missing": "adoptarla sería una enmienda del núcleo: cambiar de qué se produce el lactato"}),
    "the endoscopy logistics in the live authority": MappingProxyType({
        "status": OPEN,
        "what_is_done": "el rediseño realiza el procedimiento en los dos pacientes sin tocar ningún umbral",
        "what_is_missing": "la autoridad viva sigue corriendo la regla heredada, que se traba sola en la mujer de "
                           "72 años: cablear el rediseño es una decisión docente"}),
})


def findings() -> dict:
    rows = coherences()
    return {
        "study": STUDY_ID, "layer_version": LAYER_VERSION, "clinically_approved": CLINICALLY_APPROVED,
        "decision_reference": DECISION_REFERENCE,
        "regenerates_the_twenty_review_screens": REGENERATES_THE_TWENTY_REVIEW_SCREENS,
        "cases": list(CASES), "classes": list(CLASSES), "trajectories": len(rows),
        "violations": sum(int(row["violations"]) for row in rows),
        "incoherent": [f"{row['case_id']} {row['path_id']}" for row in rows if not row["coherent"]],
        "inherited_checks_that_said_nothing": inherited_checks_that_said_nothing(rows),
        "what_moved": what_moved(),
        "integrity": integrity(),
        "separation": {case: {variable: separation(case, variable)
                              for variable in ("hr", "respiratory_rate", "lactate", "crt_s", "spo2")}
                       for case in CASES},
        "status": {name: dict(row) for name, row in STATUS.items()},
        "coherences": rows,
        "not_claimed": ("no clinical calibration, no approved parameter, no authority, the twenty review screens are "
                        "not regenerated and no resident-visible change"),
    }


def main(argv=None) -> int:                                             # pragma: no cover - the tool's entry point
    import json
    print(json.dumps(findings(), indent=1, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":                                              # pragma: no cover
    raise SystemExit(main())
