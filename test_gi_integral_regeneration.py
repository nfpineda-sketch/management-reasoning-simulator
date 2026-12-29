"""Regeneración integral: seis clases de intervención, diez variables, una sola línea temporal.

Herramienta, no archivo de pruebas: alcanza el núcleo y el adaptador heredado. Sus aserciones viven en
``test_phase3_integral_regeneration.py``.

LAS SEIS CLASES que la decisión docente pidió comparar, cada una como un conjunto de órdenes y nada más:

    untreated            nada
    crystalloid          1 litro de salino en 15 minutos
    transfusion          2 unidades de glóbulos rojos
    vasopressor          norepinefrina a 5 mcg/min
    combined             las tres
    uncontrolled_source  nada, leído como la referencia del DETERIORO PERSISTENTE sin control de la fuente
    resuscitated_only    reanimación sin interconsulta: el control de la clase de abajo
    source_controlled    reanimación + interconsulta, que lleva a la endoscopia: la RECUPERACIÓN POSTERIOR

Las diez variables, en la MISMA línea temporal: presión (sistólica, diastólica y media), gasto cardíaco relativo,
entrega de oxígeno relativa, deuda acumulada, hemoglobina, frecuencia cardíaca, frecuencia respiratoria, lactato,
relleno capilar y consciencia.

QUÉ SE COMPARA, y es lo que la decisión pidió: no sólo la DIRECCIÓN del cambio sino su MAGNITUD y si esa magnitud
es plausible. Por eso cada clase trae, además de la serie, el cambio a los 120 minutos respecto del valor de
llegada y respecto del curso sin tratar.

QUÉ NO ES. No regenera las veinte PANTALLAS de revisión: ésas salen de la autoridad viva, que no toma su llegada de
la instantánea. Regenera la fisiología de los dos pacientes bajo las seis clases, que es lo que cualquiera de las
veinte muestra por debajo.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

import runtime_arrival_snapshot as snapshot
import test_gi_arrival_severity_survey as survey
import test_gi_arrival_snapshot_compare as compare

CASES = compare.CASES
MINUTES = (0, 15, 30, 45, 60, 90, 120)
#: Las seis clases, cada una como las órdenes que la definen. Ninguna otra cosa cambia entre ellas.
#:
#: Las órdenes de VOLUMEN las mapea el adaptador heredado certificado, como en toda la etapa 3B. La norepinefrina
#: NO: el mapeo certificado no tiene intervención de sombra para ella (``order type 'norepinephrine' has no
#: shadow-core intervention yet``) y su escritor lo construye la capa de tono de la Fase 3, que es donde vive
#: desde FD-TITRATE-01. Por eso va nombrada aparte y no en el texto de la orden.
CLASSES: Mapping[str, Mapping[int, str]] = {
    "untreated": {},
    "crystalloid": {0: "Give 1 litre of normal saline over 15 minutes."},
    "transfusion": {0: "Transfuse 2 units of packed red cells."},
    "vasopressor": {},
    "combined": {0: "Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells."},
    "uncontrolled_source": {},
    "resuscitated_only": {0: "Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells."},
    "source_controlled": {0: "Give 1 litre of normal saline over 15 minutes. Transfuse 2 units of packed red cells. "
                             "Consult gastroenterology for urgent endoscopy."},
}
#: La norepinefrina de cada clase: ``(minuto, tasa en mcg/min)``, una tasa absoluta explícita y nada más, que es
#: lo único que la semántica ratificada (FD-NR-01) representa. Ninguna clase la titula ni la suspende: esta
#: regeneración compara clases de intervención, no la titulación, que ya tiene su propia revisión.
NOREPINEPHRINE: Mapping[str, tuple] = {
    "vasopressor": (0, 5.0),
    "combined": (0, 5.0),
}
#: Lo que cada clase significa, dicho al lado de sus números.
MEANS = {
    "untreated": "nothing is done",
    "crystalloid": "volume without oxygen-carrying capacity",
    "transfusion": "oxygen-carrying capacity without much volume",
    "vasopressor": "tone without volume and without carrying capacity",
    "combined": "all three at once",
    "uncontrolled_source": "the same as untreated, read as the reference of persistent deterioration while the "
                           "source is not controlled: D6 is the candidate that would change it, and it is not wired",
    "resuscitated_only": "volume and carrying capacity, WITHOUT the consult: the control of the class with source "
                         "control, so that what the endoscopy changes is the difference between the two and nothing "
                         "else",
    "source_controlled": "the recovery after the source IS controlled, as the PUBLISHED physiology gives it: the "
                         "consult leads to the endoscopy the engine performs, which maps to EndoscopicHemostasis "
                         "and drops the bleeding to its post-hemostasis fraction. It is NOT D6: this contributor "
                         "carries one constant rate and one post-hemostasis fraction, with no per-minute schedule, "
                         "so partial control, failed control and rebleeding have no expression here",
}
#: Las diez variables, con de dónde sale cada una. Ninguna se calcula aquí.
VARIABLES = ("sbp", "dbp", "map", "output_rel", "delivery_rel", "debt", "hb", "hr", "respiratory_rate",
             "lactate", "crt_s", "consciousness_level")


class NotPartOfTheRegeneration(Exception):
    """Un caso o una clase que esta regeneración no corre. Falla cerrado; nunca sustituye una."""


_CACHE: dict = {}


def _check(case_id: str, name: str) -> None:
    """Lo que esta regeneración no corre falla cerrado y nunca se sustituye por otra cosa."""
    if name not in CLASSES:
        raise NotPartOfTheRegeneration(f"{name!r} is not one of the six intervention classes")
    if case_id not in CASES:
        raise NotPartOfTheRegeneration(f"{case_id!r} is not one of the two haemorrhage cases")


def _orders_of(name: str) -> dict:
    """Todo lo que la clase ordena, dicho junto: las órdenes de volumen y, si la lleva, la norepinefrina."""
    out = dict(CLASSES[name])
    if name in NOREPINEPHRINE:
        minute, rate = NOREPINEPHRINE[name]
        out[minute] = (out.get(minute, "") + f" Start norepinephrine at {rate:g} mcg/min.").strip()
    return out


def _tone():
    """La capa de tono de la Fase 3 y su enlace ratificado, cargadas sólo cuando una clase lleva norepinefrina."""
    import runtime_tone_snapshot as snap
    import runtime_tone_support as tone
    return tone, dict(snap.BINDING)


def _writer(name: str):
    """El escritor de norepinefrina de esta clase: UNA infusión, UNA tasa absoluta, el enlace ya ratificado.

    No es fisiología nueva: son exactamente las constantes de ``COMMON_TONE_DEVELOPMENT_SNAPSHOT_V1`` y la clase
    del propio núcleo (``clinical_core.vascular_support.Norepinephrine``) que la Enmienda 3 dejó en la sombra.
    """
    tone, binding = _tone()
    minute, rate = NOREPINEPHRINE[name]
    order_id = f"ne-{name}"
    return tone.NorepinephrineRateHistory(
        id=order_id, start_minute=minute, rate_mcg_min=rate, changes=(),
        orders=((order_id, minute, rate, tone.STARTED),),
        half_effect_rate_mcg_min=binding["half_effect_rate_mcg_min"],
        onset_tau_min=binding["onset_tau_min"], offset_tau_min=binding["offset_tau_min"])


def profile():
    """EL MISMO perfil para las seis clases: el comprometido de la familia con el lector del tono declarado.

    Que sea el mismo importa: si las clases con vasopresor corrieran bajo un perfil y las demás bajo otro, la
    comparación mediría también la diferencia de perfil. Declarar el lector no mueve a quien no lo escribe —el
    soporte parte de cero y sin escritor se queda ahí—, y eso se comprueba, no se supone, en
    ``test_phase3_integral_regeneration.py``.
    """
    import runtime_shadow_families as rsf
    import runtime_tone_support as tone
    return tone.with_tone_support(rsf.ADAPTERS["gi_bleed"], "CENTER_REFERENCE").profile("upper")  # 2026-12-29: decia "committed" y recibia el rincon superior; ver TD-680


def course(case_id: str, name: str):
    """Las contribuciones de esta clase: las del motor heredado para el volumen, más el escritor si lleva tono."""
    _check(case_id, name)
    key = (case_id, name)
    if key not in _CACHE:
        _, _, _, legacy_adapter = survey._core()
        run = legacy_adapter.run_legacy(case_id, dict(CLASSES[name]), survey.HORIZON_MIN)
        contributors = tuple(legacy_adapter.contributors_from_legacy(run))
        if name in NOREPINEPHRINE:
            contributors += (_writer(name),)
        _CACHE[key] = contributors
    return _CACHE[key]


def timeline(case_id: str, name: str, *, declared: bool = True, tone_reader: bool = True) -> list:
    """Las diez variables, minuto a minuto, en una sola línea temporal.

    ``tone_reader`` False corre el perfil comprometido SIN el lector del tono, que es con lo que se mide que
    declararlo no mueve a quien no lo escribe. Una clase con norepinefrina no corre sin él: falla cerrado.
    """
    _check(case_id, name)
    if not tone_reader and name in NOREPINEPHRINE:
        raise NotPartOfTheRegeneration(f"{name!r} carries norepinephrine and has no reading without the tone reader")
    cc, _, _, _ = survey._core()
    anchors = compare.anchors_for(case_id, declared=declared)
    trajectory = cc.run(anchors, course(case_id, name), survey.HORIZON_MIN,
                        profile() if tone_reader else survey.profile())
    rows = {int(row.minute): row for row in trajectory.derived()}
    out = []
    for minute in MINUTES:
        row = rows.get(minute)
        if row is None:
            continue
        state = trajectory.states[minute]
        out.append({"minute": minute,
                    "sbp": round(float(row.sbp), 1), "dbp": round(float(row.dbp), 1), "map": round(float(row.map), 1),
                    "output_rel": round(float(row.output_rel), 4), "delivery_rel": round(float(row.delivery_rel), 4),
                    "debt": round(float(state.D), 2), "hb": round(float(state.hb), 2),
                    "hr": round(float(row.monitor_rate_bpm), 2),
                    "respiratory_rate": round(float(row.respiratory_rate), 2),
                    "lactate": round(float(row.lactate), 3), "crt_s": round(float(row.crt_s), 3),
                    "consciousness_level": int(row.consciousness_level)})
    return out


def _delta(rows: Sequence[Mapping], reference: Sequence[Mapping] | None, name: str) -> dict:
    final = rows[-1][name]
    out = {"arrival": rows[0][name], "at_120": final,
           "change_from_arrival": round(final - rows[0][name], 3)}
    if reference is not None:
        out["change_against_untreated"] = round(final - reference[-1][name], 3)
    return out


def comparison(case_id: str, *, declared: bool = True) -> dict:
    """Las seis clases sobre el mismo paciente, con la magnitud del cambio y no sólo su dirección."""
    untreated = timeline(case_id, "untreated", declared=declared)
    out: dict = {"case_id": case_id, "arrival": "declared" if declared else "certified", "classes": {}}
    for name in CLASSES:
        rows = timeline(case_id, name, declared=declared)
        out["classes"][name] = {
            "means": MEANS[name], "orders": _orders_of(name), "timeline": rows,
            "effect": {variable: _delta(rows, None if name == "untreated" else untreated, variable)
                       for variable in VARIABLES}}
    return out


def what_d6_would_add() -> dict:
    """Qué de D6 NO cabe en la clase con control de la fuente, dicho con el contribuidor delante.

    La clase `source_controlled` da la recuperación que la fisiología **publicada** produce, y es real. Lo que no
    da son los otros cuatro desenlaces de D6 (`clinical_source_control.py`, rama `phase-3-gi-source-control`):
    `GIHaemorrhage` lleva UNA tasa constante y UNA fracción post-hemostasia, sin calendario por minuto, de modo que
    un control parcial, uno fallido y un resangrado **no tienen dónde expresarse**. Es exactamente el hueco que D6
    llenaría, y por eso D6 **no está cableado**: cablearlo no es ajustar un número, es darle al contribuidor una
    serie por minuto.
    """
    return {"the_class_that_exists": "source_controlled: the published hemostasis, reachable from the live page",
            "the_contributor": "GIHaemorrhage(blood_loss_ml_per_min, fraction_with_ppi, fraction_after_hemostasis)",
            "what_has_no_expression": ("partial control, failed control and rebleeding: the contributor carries one "
                                       "constant rate and one post-hemostasis fraction, with no per-minute series"),
            "what_wiring_d6_would_take": ("a per-minute multiplier on the haemorrhage contributor, which is a change "
                                         "to clinical_core/ and therefore a core amendment, not a parameter"),
            "d6_candidate": "clinical_source_control.py, branch phase-3-gi-source-control, five declared outcomes"}


def findings() -> dict:
    return {"experiment": "GI_INTEGRAL_REGENERATION_V1", "snapshot": snapshot.SNAPSHOT_ID,
            "classes": {name: MEANS[name] for name in CLASSES}, "variables": list(VARIABLES),
            "comparison": {case: comparison(case) for case in CASES},
            "what_d6_would_add": what_d6_would_add(),
            "not_regenerated": ("the twenty review screens: they come from the live development authority, which "
                                "takes no arrival from this snapshot")}
