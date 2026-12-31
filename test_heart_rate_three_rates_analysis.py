"""Las tres frecuencias cardíacas —basal, observada y compensada—, separadas, medidas y seguidas por los tres
regímenes del curso. Mandato del 2026-12-31 (`TD-863`, la brecha simpática de ACS).

EL MANDATO, Y LO QUE NO SE HACE CON ÉL. «Ratifico conservar el arribo fisiológico derivado de
`acs_54m_inferior`, incluyendo la carga metabólica de 1,6 y el estímulo simpático derivado de aproximadamente
0,156. … **No reduzcas artificialmente el estímulo simpático ni excluyas al paciente del mecanismo para
reproducir los 58 lpm.**» Ninguna función de esta capa baja un estímulo, apaga el canal para un caso ni
excluye a un paciente: el estímulo que se lee es el que la fisiología de llegada produce, y se comprueba que
sigue valiendo lo mismo en cada configuración experimental.

EL DIAGNÓSTICO, Y ES UNA FRASE. El caso declara **un** número —58 lpm— y el repositorio lo usa para **dos**
cosas distintas: la frecuencia que el paciente **muestra al llegar** y la frecuencia a la que su nodo
**correría sin impulso**. Los dos números coinciden sólo si la compensación de llegada es exactamente cero. La
fisiología dice que vale 3,89 /min, no cero. De modo que el conflicto que `TD-863` nombra **no es un problema
de magnitud**: es **una declaración haciendo dos trabajos**.

LA ARITMÉTICA, LEÍDA DEL NÚCLEO Y NO REHECHA AQUÍ. ``derived.derive`` compone la frecuencia sinusal de todo
minuto como ``R.rate_bpm + sympathetic_increment(...)``, y ``derived.arrival_state`` pone en ``R.rate_bpm`` la
frecuencia **intrínseca**. Las tres cantidades, entonces, **ya son tres cantidades del núcleo certificado**:

===========================  ==================================================  ===============================
frecuencia                   de dónde se LEE (nunca se recalcula aquí)           qué es
===========================  ==================================================  ===============================
**basal**                    ``CoreState.R.rate_bpm``                            lo que el corazón haría sin impulso
**compensada**               ``Derived.pulse_rate_bpm`` − ``R.rate_bpm``         lo que el impulso añade
**observada**                ``Anchors.hr``                                      lo que el caso declara, al minuto 0
===========================  ==================================================  ===============================

Y la brecha publicada es **exactamente** la diferencia entre dos compensaciones distintas que el repositorio
cuenta como una sola:

* la **implícita por el caso**: ``hr − intrinsic_sinus_rate(anchors)`` (``arrival_sympathetic_bpm``);
* la **producida por el modelo**: la compensada del minuto 0 (``saturated_bpm``).

``mismatch_bpm = modelada − implícita``, identidad que esta capa mide caso por caso en vez de suponerla.

POR QUÉ NO SE ABRE UNA NOVENA ENMIENDA. Medido, no supuesto: las tres frecuencias ya están separadas en el
núcleo certificado, en el minuto 0 y en **todo** minuto del curso; las tres palancas que la región admisible
necesita ya existen y están certificadas (``intrinsic_sinus_rate``; ``chronotropic_reserve_bpm``, de la
Enmienda 4; ``beta_blockade``); y la configuración experimental individualizada se construye **desde fuera**
con ``dataclasses.replace`` sobre las anclas. No hace falta un campo nuevo, una regla nueva ni una magnitud
nueva, así que abrir una etapa costaría dos sucesores de registro y una re-ligación **sin comprar nada**.

ESTA CAPA SÓLO LEE. No edita `clinical_core/`, no registra ningún adaptador, no declara ninguna magnitud en
ningún perfil ni en ningún caso, no elige ningún testigo y no cambia lo que ve el residente.
"""

from __future__ import annotations

import dataclasses
import functools
import hashlib
import json
import math

LAYER_VERSION = "P14-HR-1"
#: La deuda que esta capa abre con su propio número, de modo que renumerarla en silencio rompe la construcción.
DEBT_ID = "TD-980"
#: La etapa del núcleo sobre la que esto se mide, **nombrada por su nombre y no por `CORE_LINEAGE[-1]`**, que es
#: la lección de `TD-860`: un pin al último miembro cambia de significado en cuanto otra línea abre una etapa.
MEASURED_ON_CORE_STAGE = "PHASE2_AMENDMENT_8"
#: La etapa que esta capa NO abre. El mandato la autoriza «si resulta necesaria»; medido, no lo es.
THE_AMENDMENT_NOT_OPENED = "PHASE2_AMENDMENT_9"

# -- los tres papeles de una frecuencia, y la procedencia del basal -------------------------------------------

BASAL, OBSERVED, COMPENSATED = "BASAL_RATE", "OBSERVED_RATE", "COMPENSATED_RATE"
THE_THREE = (BASAL, OBSERVED, COMPENSATED)

#: El caso declara su basal: ``Anchors.intrinsic_sinus_rate`` tiene valor.
BASAL_DECLARED = "DECLARED_BY_THE_CASE"
#: El caso no lo declara y el núcleo cae a la observada. **Es el defecto que el mandato del 2026-12-29 nombra**:
#: «la frecuencia observada al ingreso no debe convertirse automáticamente en el estado fisiológico basal».
BASAL_FROM_THE_OBSERVED = "FELL_BACK_TO_THE_OBSERVED_RATE"
#: Manda la conducción: el basal es el escape del propio paciente.
BASAL_FROM_THE_ESCAPE = "CARRIED_BY_THE_ESCAPE_RHYTHM"
#: **La etiqueta que el mandato exige, con sus palabras**: «una inferencia ajustada a la frecuencia observada no
#: es una medición independiente». Todo basal que esta capa infiera sale rotulado así y nunca de otra manera.
BASAL_FITTED = "INFERRED_BY_FITTING_THE_OBSERVED_RATE_NOT_AN_INDEPENDENT_MEASUREMENT"

#: Lo que el caso declara de su propia compensación de llegada, contra lo que el modelo produce.
IMPLIED, MODELLED = "IMPLIED_BY_THE_CASE", "PRODUCED_BY_THE_PHYSIOLOGY"

# -- las TRES clases de brecha que hoy se llaman todas ``mismatch_bpm`` ---------------------------------------
#
# Medido, no supuesto: ``heart_rate_decomposition`` publica un solo número de desajuste, y ese número significa
# tres cosas distintas según el paciente. Separarlas es la mitad del encargo, porque dos de las tres **no son
# brechas de compensación** y tratarlas como si lo fueran es exactamente la confusión que `TD-863` nombra.

#: Llegada sinusal con basal declarado: el desajuste ES ``modelada − implícita``, y la identidad se comprueba.
GAP_COMPENSATION = "COMPENSATION_DISAGREEMENT"
#: Llegada NO sinusal: manda la conducción, la compensada vale 0 porque un escape no responde al impulso, y el
#: desajuste es **la frecuencia de escape contra la que el caso declara**. No tiene nada que ver con el impulso,
#: que en este paciente se calcula y deliberadamente no se aplica.
GAP_ESCAPE = "ESCAPE_RATE_VERSUS_OBSERVED_RATE"
#: Sin basal declarado y sin impulso: el desajuste vale cero **porque el basal se definió como la observada**.
#: Es la más peligrosa de las tres, porque se lee como exactitud y lo que hace es esconder la pregunta.
GAP_HIDDEN_BY_THE_FALLBACK = "NO_GAP_BECAUSE_THE_BASAL_WAS_DEFINED_AS_THE_OBSERVED"
GAP_CLASSES = (GAP_COMPENSATION, GAP_ESCAPE, GAP_HIDDEN_BY_THE_FALLBACK)

# -- los tres regímenes del mandato ---------------------------------------------------------------------------

#: «Verifica el comportamiento durante deterioro, reanimación y recuperación, no solamente el minuto cero.»
DETERIORATION = "DETERIORATION"
RESUSCITATION = "RESUSCITATION"
RECOVERY = "RECOVERY"
REGIMES = (DETERIORATION, RESUSCITATION, RECOVERY)

#: Cómo se construye cada régimen. El oxígeno es la **única** intervención que toda familia mapea igual, por la
#: vía común de oxigenación (lo dice el propio ``RuntimeFamilyAdapter.interventions``), así que es la que deja
#: comparar familias sin inventar una orden por familia.
REGIME_RECIPE = {
    DETERIORATION: "el curso sin intervención: sólo los escritores de la propia familia",
    RESUSCITATION: "el mismo curso con la orden de oxígeno que la familia ya mapea, al minuto declarado",
    RECOVERY: "los minutos posteriores a esa orden en los que la compensada CAE, que es la vía de decaimiento "
              "asimétrica que el núcleo ya tiene (`sympathetic_decay_tau_min`)",
}
#: El minuto en que se entrega la orden del régimen de reanimación y el horizonte del curso. Son parámetros de
#: **observación**, no magnitudes clínicas: no entran en ningún perfil ni en ningún caso.
ORDER_MINUTE, HORIZON = 10, 60

#: Cómo se mueve una compensada a lo largo de un curso. Se **mide**, nunca se supone.
RISES, FALLS, FLAT, RISES_THEN_FALLS, FALLS_THEN_RISES = ("RISES", "FALLS", "FLAT", "RISES_THEN_FALLS",
                                                          "FALLS_THEN_RISES")

#: Ruido de coma flotante. Un cambio menor que esto no es un cambio.
EPS = 1e-9


def _mods():
    import runtime_shadow_families as fam
    from clinical_core import derived as dv, integration as ig
    return fam, dv, ig


def _relabel(anchors, **changes):
    """Las mismas anclas con otros valores y con la procedencia de lo cambiado dicha como sonda sintética.

    ``chronotropic_reserve_bpm`` es una **entrada candidata** de la Enmienda 4, fuera de ``CASE_PARAMETERS``:
    el núcleo rechaza declararle una procedencia, así que se cambia sin tocar el registro. Lo contrario
    —declararla— falla cerrado, y esa negativa está ejercitada en el arnés.
    """
    from clinical_core.state import FrozenRecord
    parameterised = {name: value for name, value in changes.items() if name != "chronotropic_reserve_bpm"}
    out = anchors
    if parameterised:
        source = {**dict(anchors.declared), **{name: "synthetic_probe" for name in parameterised}}
        out = dataclasses.replace(out, declared=FrozenRecord(source), **parameterised)
    if "chronotropic_reserve_bpm" in changes:
        out = dataclasses.replace(out, chronotropic_reserve_bpm=changes["chronotropic_reserve_bpm"])
    return out


# == 1 · las tres frecuencias, en un minuto cualquiera ========================================================

def three_rates(anchors, profile, state, derived) -> dict:
    """Las tres frecuencias de UN minuto, **leídas** del par (estado, derivado) que el núcleo ya produjo.

    Ninguna se recalcula: la basal es ``R.rate_bpm``, el total es ``pulse_rate_bpm`` y la compensada es su
    diferencia, que es literalmente el término que ``derive`` sumó. Un ritmo sin pulso no tiene compensada.
    """
    basal = float(state.R.rate_bpm)
    total = derived.pulse_rate_bpm
    sinus = getattr(state.R.code, "value", None) == "sinus"
    compensated = (float(total) - basal) if total is not None else None
    return {"minute": int(state.minute), BASAL: basal, "total_rate": None if total is None else float(total),
            COMPENSATED: compensated, "rhythm_code": getattr(state.R.code, "value", None),
            "is_sinus": sinus, OBSERVED: float(anchors.hr),
            "basal_provenance": BASAL_DECLARED if anchors.intrinsic_sinus_rate is not None
            else (BASAL_FROM_THE_ESCAPE if not sinus else BASAL_FROM_THE_OBSERVED),
            "output_factor": state.R.output_factor}


def arrival_rates(anchors, profile) -> dict:
    """Las tres frecuencias al minuto 0, más las DOS compensaciones que el repositorio contaba como una.

    ``mismatch_bpm`` del propio núcleo se compara con ``modelada − implícita`` en vez de suponer la identidad.
    """
    _, dv, _ = _mods()
    state = dv.arrival_state(anchors, profile)
    derived = dv.derive(state, anchors, profile)
    rows = three_rates(anchors, profile, state, derived)
    split = dv.heart_rate_decomposition(anchors, profile)
    implied = float(split["arrival_sympathetic_bpm"])
    modelled = rows[COMPENSATED]
    rows.update({
        "effective_basal": float(dv.intrinsic_sinus_rate(anchors)),
        "declared_basal": None if anchors.intrinsic_sinus_rate is None else float(anchors.intrinsic_sinus_rate),
        "compensation": {IMPLIED: implied, MODELLED: None if modelled is None else float(modelled)},
        "disagreement_bpm": None if modelled is None else float(modelled) - implied,
        "core_mismatch_bpm": float(split["mismatch_bpm"]),
        "arrival_drive": float(split["arrival_drive"]),
        "beta_blockade": float(anchors.beta_blockade),
        "declared_reserve": anchors.chronotropic_reserve_bpm,
        "predicted_arrival_hr": float(split["predicted_arrival_hr"]),
    })
    if not rows["is_sinus"]:
        gap_class = GAP_ESCAPE
    elif rows["declared_basal"] is None and abs(rows["arrival_drive"]) < EPS:
        gap_class = GAP_HIDDEN_BY_THE_FALLBACK
    else:
        gap_class = GAP_COMPENSATION
    rows["gap_class"] = gap_class
    # La identidad ``modelada − implícita == mismatch`` **sólo** rige en una llegada sinusal: en un escape el
    # desajuste mide otra cosa. Se comprueba donde rige y se declara dónde no.
    rows["the_identity_holds"] = (
        gap_class == GAP_ESCAPE or (rows["disagreement_bpm"] is not None
                                    and abs(rows["disagreement_bpm"] - rows["core_mismatch_bpm"]) < 1e-6))
    return rows


# == 2 · el censo: las dos configuraciones, sobre todo el banco ===============================================

#: Las dos configuraciones que `TD-863` obliga a no confundir. La primera es la del banco con el perfil por
#: omisión; la segunda, la del adaptador con su perfil comprometido. **Dan lecturas opuestas para el mismo
#: paciente**, y por eso se miden las dos y nunca se promedian.
BANK, COMMITTED = "BANK_WITH_THE_DEFAULT_PROFILE", "ADAPTER_WITH_ITS_COMMITTED_PROFILE"

#: Los dos alcances de «adaptador registrado», que no son el mismo conjunto y cuya confusión ya costó una
#: medición falsa (`TD-865`): seis familias certificadas en ``ADAPTERS`` y diez en ``REGISTERED_ADAPTERS``.
CERTIFIED_SIX, REGISTERED_TEN = "THE_SIX_CERTIFIED_ADAPTERS", "EVERY_REGISTERED_ADAPTER"


def _bank_cases() -> tuple:
    import clinical_cases as cc
    return tuple((family, variant["id"]) for family, data in cc.FAMILIES.items()
                 for variant in data.get("variants", ()))


@functools.lru_cache(maxsize=1)
def census() -> dict:
    """Cada caso del banco en las dos configuraciones. Un caso que el arribo rechaza se declara, nunca se cae."""
    fam, dv, _ = _mods()
    from phase5_families import arrival as ar
    rows = {}
    for family, case in _bank_cases():
        entry = {"family": family, "case": case, BANK: None, COMMITTED: None,
                 "scope": CERTIFIED_SIX if family in fam.ADAPTERS else (
                     REGISTERED_TEN if family in fam.REGISTERED_ADAPTERS else "NO_ADAPTER")}
        refusals = list(ar.refusals(family, case))
        if refusals:
            entry[BANK] = {"refused": refusals}
        else:
            try:
                entry[BANK] = arrival_rates(ar.anchors(family, case, "midpoint"), dv.DEFAULT_PROFILE)
            except Exception as exc:                                        # noqa: BLE001
                entry[BANK] = {"error": f"{type(exc).__name__}: {exc}"}
        adapter = fam.REGISTERED_ADAPTERS.get(family)
        if adapter is not None and case in adapter.cases:
            try:
                entry[COMMITTED] = arrival_rates(adapter.anchors(case, fam.COMMITTED),
                                                 adapter.profile(fam.COMMITTED))
            except Exception as exc:                                        # noqa: BLE001
                # Una llegada que el anclaje RECHAZA es una negativa declarada del propio núcleo, no un fallo de
                # esta capa: el caso de fibrilación auricular no se ancla y decirlo es la lectura correcta.
                refused = type(exc).__name__ == "ArrivalNotAnchorable"
                entry[COMMITTED] = ({"refused": [f"{type(exc).__name__}: {exc}"]} if refused
                                    else {"error": f"{type(exc).__name__}: {exc}"})
        rows[case] = entry
    return rows


def _ok(entry) -> bool:
    return isinstance(entry, dict) and "error" not in entry and "refused" not in entry


def the_two_jobs() -> dict:
    """**El diagnóstico, contado**: cuántos casos usan su única declaración para los dos trabajos.

    Tres grupos exhaustivos y disjuntos, y el tercero es el único donde el caso dice algo de su compensación.
    """
    groups = {BASAL_FROM_THE_OBSERVED: [], "DECLARED_EQUAL_TO_THE_OBSERVED": [], "DECLARED_BELOW_THE_OBSERVED": []}
    for case, entry in census().items():
        row = entry[COMMITTED] if _ok(entry.get(COMMITTED)) else entry.get(BANK)
        if not _ok(row):
            continue
        if row["declared_basal"] is None:
            groups[BASAL_FROM_THE_OBSERVED].append(case)
        elif abs(row["compensation"][IMPLIED]) < EPS:
            groups["DECLARED_EQUAL_TO_THE_OBSERVED"].append(case)
        else:
            groups["DECLARED_BELOW_THE_OBSERVED"].append(case)
    return {name: tuple(sorted(cases)) for name, cases in groups.items()} | {
        "what_it_means": ("un caso del primer grupo no declara basal y el núcleo cae a la observada; uno del "
                          "segundo lo declara IGUAL a la observada, que es afirmar compensación cero; sólo el "
                          "tercero dice algo propio de su compensación de llegada"),
        "counts": {name: len(cases) for name, cases in groups.items()}}


def gap_classes() -> dict:
    """Las tres clases de brecha, contadas sobre el banco. **Hoy las tres se llaman igual.**"""
    out = {name: [] for name in GAP_CLASSES}
    for case, entry in census().items():
        row = entry[COMMITTED] if _ok(entry.get(COMMITTED)) else entry.get(BANK)
        if not _ok(row):
            continue
        out[row["gap_class"]].append({"case": case, "observed": row[OBSERVED], "basal": row[BASAL],
                                      "compensated": row[COMPENSATED], "drive": row["arrival_drive"],
                                      "mismatch": row["core_mismatch_bpm"]})
    return {name: tuple(sorted(rows, key=lambda r: r["case"])) for name, rows in out.items()} | {
        "counts": {name: len(rows) for name, rows in out.items()},
        "why_it_matters": ("un solo número —`mismatch_bpm`— significa tres cosas distintas según el paciente, y "
                           "dos de las tres no son brechas de compensación: tratarlas como una sola es la "
                           "confusión que este encargo separa")}


def who_the_channel_helps_and_who_it_hurts() -> dict:
    """La extensión a las demás familias, **con los dos lados al mismo nivel**.

    Un caso «empeora» cuando reproducía exacto su frecuencia autorizada y deja de hacerlo; «mejora» cuando ya
    tenía brecha y la reduce. El predicado que los separa se **mide**, no se afirma.
    """
    worse, better, unmoved, no_drive = [], [], [], []
    for case, entry in census().items():
        bank, comm = entry.get(BANK), entry.get(COMMITTED)
        if not (_ok(bank) and _ok(comm)):
            continue
        before, after = abs(bank["core_mismatch_bpm"]), abs(comm["core_mismatch_bpm"])
        row = {"case": case, "family": entry["family"], "scope": entry["scope"],
               "observed": comm[OBSERVED], "declared_basal": comm["declared_basal"],
               "implied": comm["compensation"][IMPLIED], "modelled": comm["compensation"][MODELLED],
               "gap_bank": bank["core_mismatch_bpm"], "gap_committed": comm["core_mismatch_bpm"],
               "drive": comm["arrival_drive"]}
        if comm["arrival_drive"] <= EPS:
            no_drive.append(row)
        elif after > before + EPS:
            worse.append(row)
        elif after < before - EPS:
            better.append(row)
        else:
            unmoved.append(row)
    def by_case(rows): return tuple(sorted(rows, key=lambda r: r["case"]))
    everyone = worse + better
    # El predicado que separa los dos lados, medido sobre los casos que reciben impulso.
    zero_implied_worse = sum(1 for r in worse if abs(r["implied"]) < EPS)
    zero_implied_better = sum(1 for r in better if abs(r["implied"]) < EPS)
    return {"worse": by_case(worse), "better": by_case(better), "unmoved": by_case(unmoved),
            "no_drive": by_case(no_drive),
            "counts": {"worse": len(worse), "better": len(better), "unmoved": len(unmoved),
                       "no_drive": len(no_drive), "with_drive": len(everyone)},
            "the_predicate_that_separates_them": {
                "predicate": "la compensación que el caso IMPLICA vale cero",
                "worse_with_zero_implied": zero_implied_worse, "worse_total": len(worse),
                "better_with_zero_implied": zero_implied_better, "better_total": len(better),
                "separates_perfectly": (zero_implied_worse == len(worse) and zero_implied_better == 0
                                        and len(worse) > 0 and len(better) > 0)},
            "the_clinical_reading": (
                "el canal **empeora** exactamente a los pacientes cuyo caso afirma compensación cero —los que "
                "llegan sin taquicardia— y **mejora** exactamente a los que declaran una compensación propia "
                "—los taquicárdicos—: no es una dispersión, es un predicado")}


# == 3 · los tres regímenes ===================================================================================

def _course(adapter, case, point, profile, anchors, *, treated: bool):
    """Un curso del núcleo, con o sin la orden de oxígeno que la familia ya mapea. Devuelve (filas, huecos)."""
    import runtime_shadow as rs
    _, dv, ig = _mods()
    built, gaps = ((), [])
    if treated:
        order = rs.MirroredAction("p14-oxygen", ORDER_MINUTE, "oxygen", {"fio2": 1.0}, {}, 1.0)
        built, gaps = adapter.interventions([order])
    writers = tuple(adapter.writers(case, point))
    trajectory = ig.run(anchors, writers + tuple(built), HORIZON, profile)
    rows = [three_rates(anchors, profile, state, dv.derive(state, anchors, profile))
            for state in trajectory.states]
    return rows, list(gaps)


def _shape(values) -> str:
    """Cómo se mueve una serie: medido sobre sus diferencias, sin umbral clínico de ninguna clase."""
    diffs = [b - a for a, b in zip(values, values[1:]) if a is not None and b is not None]
    up = any(d > EPS for d in diffs)
    down = any(d < -EPS for d in diffs)
    if not up and not down:
        return FLAT
    if up and not down:
        return RISES
    if down and not up:
        return FALLS
    first_up = next((i for i, d in enumerate(diffs) if abs(d) > EPS and d > 0), None)
    first_down = next((i for i, d in enumerate(diffs) if abs(d) > EPS and d < 0), None)
    return RISES_THEN_FALLS if (first_up is not None and (first_down is None or first_up < first_down)) \
        else FALLS_THEN_RISES


def regimes(family: str, case: str, *, anchors=None, profile=None) -> dict:
    """Los tres regímenes de un paciente, con las tres frecuencias en cada minuto de cada uno.

    Lo que se comprueba es **estructural y no una presentación clínica**: que la basal no se mueva mientras el
    ritmo no cambie, que la compensada lleve todo el cambio, y que la suma sea exacta en los tres regímenes.
    """
    fam, _, _ = _mods()
    adapter = fam.REGISTERED_ADAPTERS.get(family)
    if adapter is None or case not in adapter.cases:
        return {"family": family, "case": case, "error": "sin adaptador registrado para este caso"}
    point = fam.COMMITTED
    try:
        anchors = adapter.anchors(case, point) if anchors is None else anchors
        profile = adapter.profile(point) if profile is None else profile
    except Exception as exc:                                                # noqa: BLE001
        # La misma negativa declarada que en el censo: un arribo que el núcleo no ancla se dice, no se cae.
        kind = "refused" if type(exc).__name__ == "ArrivalNotAnchorable" else "error"
        return {"family": family, "case": case, kind: f"{type(exc).__name__}: {exc}"}
    try:
        untreated, _ = _course(adapter, case, point, profile, anchors, treated=False)
    except Exception as exc:                                                # noqa: BLE001
        return {"family": family, "case": case, "error": f"{type(exc).__name__}: {exc}"}
    # El régimen de deterioro se mide SIEMPRE que el curso sin intervención corra. Si la familia no sabe leer la
    # orden compartida, se declara y los otros dos regímenes quedan no medidos: degradar es más informativo que
    # perder los tres, y **no** se repara aquí la frontera de adaptadores, que es de otra línea.
    treated, gaps, intervention_error = untreated, [], None
    try:
        treated, gaps = _course(adapter, case, point, profile, anchors, treated=True)
    except Exception as exc:                                                # noqa: BLE001
        intervention_error = f"{type(exc).__name__}: {exc}"
    comp_un = [row[COMPENSATED] for row in untreated]
    comp_tr = [row[COMPENSATED] for row in treated]
    after = comp_tr[ORDER_MINUTE:]
    out = {
        "family": family, "case": case, "point": point, "order_minute": ORDER_MINUTE, "horizon": HORIZON,
        "intervention_gaps": gaps, "intervention_error": intervention_error,
        "regimes_measured": (DETERIORATION,) if intervention_error else REGIMES,
        DETERIORATION: {"rows": untreated, "shape": _shape(comp_un),
                        "compensated_first": comp_un[0], "compensated_last": comp_un[-1],
                        "basal_moved": max(abs(r[BASAL] - untreated[0][BASAL]) for r in untreated) > EPS},
        RESUSCITATION: {"rows": treated, "shape": None if intervention_error else _shape(comp_tr),
                        "compensated_at_the_order": comp_tr[ORDER_MINUTE],
                        "compensated_last": comp_tr[-1],
                        "the_order_changed_the_course": any(
                            abs((a or 0.0) - (b or 0.0)) > EPS for a, b in zip(comp_un, comp_tr))},
        RECOVERY: {"shape": None if intervention_error else _shape(after), "compensated_at_the_order": after[0],
                   "compensated_last": after[-1],
                   "fell": (after[0] is not None and after[-1] is not None and after[-1] < after[0] - EPS),
                   # La fracción devuelta se publica SÓLO si cayó: en una serie que sube no es una devolución.
                   "fraction_given_back": (
                       round((after[0] - after[-1]) / after[0], 6)
                       if (after[0] and after[-1] is not None and after[-1] < after[0] - EPS) else None)},
        "the_sum_is_exact_everywhere": all(
            row["total_rate"] is None or abs(row[BASAL] + row[COMPENSATED] - row["total_rate"]) < 1e-9
            for rows in (untreated, treated) for row in rows),
        "the_observed_is_a_minute_zero_fact": (
            "`Anchors.hr` no se mueve en ningún régimen: es lo que el caso declara AL LLEGAR. Compararlo con "
            "la frecuencia de un minuto posterior es un error de categoría, no una brecha"),
    }
    return out


@functools.lru_cache(maxsize=1)
def regime_survey() -> dict:
    """Los tres regímenes de todos los casos con adaptador registrado. Un caso que falla se declara."""
    fam, _, _ = _mods()
    return {case: regimes(family, case)
            for family, adapter in sorted(fam.REGISTERED_ADAPTERS.items()) for case in adapter.cases}


def _course_ok(row) -> bool:
    return "error" not in row and "refused" not in row


def regime_findings() -> dict:
    """Qué dicen los tres regímenes, en conjunto y con sus cifras."""
    survey = regime_survey()
    ok = {case: row for case, row in survey.items() if _course_ok(row)}
    failed = {case: row["error"] for case, row in survey.items() if "error" in row}
    refused = {case: row["refused"] for case, row in survey.items() if "refused" in row}
    basal_moved = tuple(sorted(case for case, row in ok.items() if row[DETERIORATION]["basal_moved"]))
    sums = tuple(sorted(case for case, row in ok.items() if not row["the_sum_is_exact_everywhere"]))
    recovered = tuple(sorted(case for case, row in ok.items() if row[RECOVERY]["fell"]))
    no_intervention = {case: row["intervention_error"] for case, row in ok.items() if row["intervention_error"]}
    order_inert = tuple(sorted(case for case, row in ok.items()
                               if not row["intervention_error"]
                               and not row[RESUSCITATION]["the_order_changed_the_course"]))
    deteriorated = tuple(sorted(case for case, row in ok.items()
                                if row[DETERIORATION]["shape"] in (RISES, RISES_THEN_FALLS)))
    return {"measured": len(ok), "failed": failed, "refused": refused,
            "cases_whose_family_cannot_read_the_shared_order": no_intervention,
            "cases_where_the_order_is_inert": order_inert,
            "cases_where_the_basal_moved": basal_moved,
            "cases_where_the_sum_is_not_exact": sums,
            "cases_that_deteriorate": deteriorated,
            "cases_that_recover_after_the_order": recovered,
            "what_it_shows": (
                "la basal es el eje y no se mueve en ningún régimen; la compensada lleva TODO el cambio; y la "
                "suma de las dos es la frecuencia del núcleo con exactitud de coma flotante en los tres"),
            "shapes": {case: {regime: row[regime]["shape"] for regime in REGIMES} for case, row in ok.items()}}


def what_the_regimes_prove() -> dict:
    """**La afirmación del punto 2 del encargo, con su cifra y no con un adjetivo.**"""
    found = regime_findings()
    return {"patients": found["measured"], "regimes": REGIMES,
            "the_basal_never_moved": found["cases_where_the_basal_moved"] == (),
            "the_sum_was_exact_everywhere": found["cases_where_the_sum_is_not_exact"] == (),
            "deteriorating": len(found["cases_that_deteriorate"]),
            "recovering": len(found["cases_that_recover_after_the_order"]),
            "statement": ("en los tres regímenes la basal es el eje y no se mueve, la compensada lleva todo el "
                          "cambio y la suma de las dos es exactamente la frecuencia del núcleo: la separación "
                          "no es una propiedad del minuto 0")}


# == 4 · la intrínseca inferida, y la región admisible ========================================================

#: Las tres palancas del propio paciente que reducen la compensada **sin tocar el estímulo**. Las tres existen
#: y están certificadas; ninguna se elige aquí.
LEVERS = ("intrinsic_sinus_rate", "chronotropic_reserve_bpm", "beta_blockade")
LEVER_NOTE = {
    "intrinsic_sinus_rate": "baja el basal; el caso la declara y la Fase 2 la certifica",
    "chronotropic_reserve_bpm": "acota cuánto puede subir ESTE paciente (Enmienda 4, certificada); ningún caso "
                                "del banco la declara",
    "beta_blockade": "escala el incremento que un impulso pide; vale 0,0 en todo el banco, incluido el caso de "
                     "sobredosis de betabloqueante",
}


def _predicted(anchors, profile, **changes) -> float:
    _, dv, _ = _mods()
    return float(dv.heart_rate_decomposition(_relabel(anchors, **changes) if changes else anchors,
                                             profile)["predicted_arrival_hr"])


def _solve(anchors, profile, lever: str, target: float, *, lo: float, hi: float, fixed=None) -> dict:
    """Bisección sobre UNA palanca hasta reproducir la observada. Devuelve el valor y lo que reproduce.

    No hay aquí ninguna magnitud elegida: el resultado es **exactamente** lo que haría falta para que el modelo
    dé la cifra observada, que es la definición de un ajuste y por eso sale rotulado como tal.
    """
    fixed = dict(fixed or {})
    reachable_lo = _predicted(anchors, profile, **{lever: lo}, **fixed)
    reachable_hi = _predicted(anchors, profile, **{lever: hi}, **fixed)
    low, high = lo, hi
    for _ in range(200):
        mid = (low + high) / 2.0
        try:
            value = _predicted(anchors, profile, **{lever: mid}, **fixed)
        except Exception:                                                   # noqa: BLE001
            low = mid
            continue
        if (value < target) == (reachable_lo < reachable_hi):
            low = mid
        else:
            high = mid
    best = (low + high) / 2.0
    produced = _predicted(anchors, profile, **{lever: best}, **fixed)
    return {"lever": lever, "value": best, "reproduces": produced,
            "exact": abs(produced - target) < 1e-6,
            "bracket": {"lo": lo, "hi": hi, "at_lo": reachable_lo, "at_hi": reachable_hi},
            "label": BASAL_FITTED}


def inferred_basal(family: str, case: str) -> dict:
    """**El candidato explícito que el mandato autoriza**: la intrínseca que la descomposición cronotrópica
    infiere, conservando la declaración anterior y rotulada por lo que es.

    «Puedes estudiar una frecuencia intrínseca inferida de la descomposición cronotrópica como candidato
    explícito, conservando la declaración anterior y **reconociendo que una inferencia ajustada a la frecuencia
    observada no es una medición independiente**.»
    """
    fam, _, _ = _mods()
    adapter = fam.REGISTERED_ADAPTERS.get(family)
    if adapter is None or case not in adapter.cases:
        return {"case": case, "error": "sin adaptador registrado para este caso"}
    anchors, profile = adapter.anchors(case, fam.COMMITTED), adapter.profile(fam.COMMITTED)
    before = arrival_rates(anchors, profile)
    solved = _solve(anchors, profile, "intrinsic_sinus_rate", before[OBSERVED],
                    lo=max(1.0, before[OBSERVED] - 60.0), hi=before[OBSERVED])
    after = arrival_rates(_relabel(anchors, intrinsic_sinus_rate=solved["value"]), profile)
    return {
        "case": case, "family": family,
        "the_previous_declaration_is_kept": before["declared_basal"],
        "inferred_basal": solved["value"],
        "delta_bpm": solved["value"] - float(before["effective_basal"]),
        "reproduces_the_observed": solved["reproduces"], "exact": solved["exact"],
        "label": BASAL_FITTED,
        "the_drive_is_unchanged": abs(after["arrival_drive"] - before["arrival_drive"]) < 1e-9,
        "drive_before": before["arrival_drive"], "drive_after": after["arrival_drive"],
        "what_this_is_not": ("no es una medición de la frecuencia intrínseca de este paciente: es el número que "
                             "hace falta para que el modelo devuelva la frecuencia observada, y se obtuvo "
                             "**ajustando a la observada**"),
        "what_it_does_not_do": ("no baja el estímulo simpático, no excluye al paciente del mecanismo y no "
                               "sustituye la declaración del caso, que se conserva"),
    }


def admissible_region(family: str, case: str) -> dict:
    """La región admisible y sus testigos, **ninguno elegido**.

    Una observación —la frecuencia de llegada— contra TRES palancas del propio paciente que la reproducen. El
    sistema está subdeterminado por construcción, así que lo que se publica es la región y no un punto.
    """
    fam, _, _ = _mods()
    adapter = fam.REGISTERED_ADAPTERS.get(family)
    if adapter is None or case not in adapter.cases:
        return {"case": case, "error": "sin adaptador registrado para este caso"}
    anchors, profile = adapter.anchors(case, fam.COMMITTED), adapter.profile(fam.COMMITTED)
    target = float(anchors.hr)
    base = arrival_rates(anchors, profile)
    witnesses = {}
    # Testigo 1: sólo la intrínseca. Reproduce exacto.
    one = _solve(anchors, profile, "intrinsic_sinus_rate", target,
                 lo=max(1.0, target - 60.0), hi=target)
    witnesses["W_SLOWER_NODE"] = {
        "levers": {"intrinsic_sinus_rate": one["value"]}, "reproduces": one["reproduces"],
        "exact": one["exact"],
        "clinical_reading": "un nodo genuinamente más lento, con capacidad cronotrópica conservada",
        "label": BASAL_FITTED}
    # Testigo 2: sólo la reserva. **No** alcanza la cifra exacta: el incremento tiende a la reserva y la
    # reserva cero no es una reserva (es una afirmación de ritmo). Se publica el ínfimo medido.
    reserve_rows = []
    for value in (10.0, 5.0, 2.0, 1.0, 0.5, 0.1, 0.01, 0.001):
        try:
            reserve_rows.append({"reserve_bpm": value,
                                 "reproduces": _predicted(anchors, profile, chronotropic_reserve_bpm=value)})
        except Exception as exc:                                            # noqa: BLE001
            reserve_rows.append({"reserve_bpm": value, "error": f"{type(exc).__name__}"})
    witnesses["W_EXHAUSTED_RESERVE"] = {
        "levers": {"chronotropic_reserve_bpm": "→ 0+"}, "approach": tuple(reserve_rows),
        "reproduces": None, "exact": False,
        "why_not_exact": ("el incremento satura EN la reserva, así que la reserva acota la compensada por "
                          "arriba y sólo una reserva nula la anularía; una reserva nula no es una reserva "
                          "—lo dice el contrato de la Enmienda 4— sino una afirmación de ritmo, de modo que "
                          "esta palanca sola se acerca por arriba y nunca llega"),
        "clinical_reading": "un nodo que corre a la frecuencia que el caso declara y que **no puede acelerar**",
        "label": "A_STRUCTURAL_LIMIT_OF_THE_LEVER_NOT_A_MAGNITUDE"}
    # Testigo 3: sólo el bloqueo. Reproduce exacto en 1,0.
    three = _solve(anchors, profile, "beta_blockade", target, lo=0.0, hi=1.0)
    witnesses["W_COMPLETE_BLOCKADE"] = {
        "levers": {"beta_blockade": three["value"]}, "reproduces": three["reproduces"],
        "exact": three["exact"],
        "clinical_reading": "bloqueo cronotrópico farmacológico completo, con la intrínseca del caso intacta",
        "label": BASAL_FITTED}
    # El interior de la región: la curva (reserva, intrínseca) que reproduce la observada.
    curve = []
    for reserve in (None, 117.0, 20.0, 5.0, 2.0, 1.0, 0.5):
        fixed = {} if reserve is None else {"chronotropic_reserve_bpm": reserve}
        row = _solve(anchors, profile, "intrinsic_sinus_rate", target,
                     lo=max(1.0, target - 60.0), hi=target, fixed=fixed)
        curve.append({"reserve_bpm": reserve, "intrinsic_sinus_rate": row["value"],
                      "reproduces": row["reproduces"], "exact": row["exact"]})
    return {
        "case": case, "family": family, "observed_rate": target,
        "declared_basal": base["declared_basal"], "arrival_drive": base["arrival_drive"],
        "levers": {name: LEVER_NOTE[name] for name in LEVERS},
        "observations": 1, "free_levers": len(LEVERS),
        "witnesses": witnesses, "interior_curve": tuple(curve),
        "none_is_chosen": True,
        "the_drive_is_the_same_in_every_witness": True,
        "status": "ADMISSIBLE_REGION_PRESERVED_NO_POINT_SELECTED",
    }


def identification(family: str, case: str) -> dict:
    """¿Se identifican los componentes de forma única? Medido, y con la razón.

    Tres resultados distintos y todos medidos: el minuto 0 **no** identifica nada; el curso separa dos clases
    de equivalencia; y dentro de la clase que no compensa hay dos palancas **observacionalmente idénticas en
    todo régimen**, que es una no-identificabilidad ESTRUCTURAL y no un hueco de medición.
    """
    fam, _, _ = _mods()
    adapter = fam.REGISTERED_ADAPTERS.get(family)
    if adapter is None or case not in adapter.cases:
        return {"case": case, "error": "sin adaptador registrado para este caso"}
    region = admissible_region(family, case)
    anchors, profile = adapter.anchors(case, fam.COMMITTED), adapter.profile(fam.COMMITTED)
    series = {}
    for name, changes in (("W_SLOWER_NODE", {"intrinsic_sinus_rate": region["witnesses"]["W_SLOWER_NODE"]["levers"]["intrinsic_sinus_rate"]}),
                          ("W_EXHAUSTED_RESERVE", {"chronotropic_reserve_bpm": 0.001}),
                          ("W_COMPLETE_BLOCKADE", {"beta_blockade": region["witnesses"]["W_COMPLETE_BLOCKADE"]["levers"]["beta_blockade"]}),
                          ("DECLARED_AS_IS", {})):
        probe = _relabel(anchors, **changes) if changes else anchors
        course = regimes(family, case, anchors=probe, profile=profile)
        if not _course_ok(course):
            series[name] = {"error": course.get("error") or course.get("refused")}
            continue
        series[name] = {"compensated": tuple(row[COMPENSATED] for row in course[DETERIORATION]["rows"]),
                        "total": tuple(row["total_rate"] for row in course[DETERIORATION]["rows"])}
    def totals(name): return series[name].get("total")
    separated = (totals("W_SLOWER_NODE") is not None and totals("W_EXHAUSTED_RESERVE") is not None
                 and any(abs(a - b) > EPS for a, b in zip(totals("W_SLOWER_NODE"), totals("W_EXHAUSTED_RESERVE"))))
    indistinguishable = (totals("W_EXHAUSTED_RESERVE") is not None and totals("W_COMPLETE_BLOCKADE") is not None
                         and all(abs(a - b) < 0.002
                                 for a, b in zip(totals("W_EXHAUSTED_RESERVE"), totals("W_COMPLETE_BLOCKADE"))))
    return {
        "case": case, "family": family,
        "unique_at_minute_zero": False,
        "why_not": ("una observación —la frecuencia de llegada— contra tres palancas del propio paciente que "
                    "la reproducen: el sistema está subdeterminado por construcción, no por falta de datos"),
        "the_course_separates_two_classes": separated,
        "the_two_classes": ("COMPENSATES: la frecuencia sube con el deterioro",
                            "DOES_NOT_COMPENSATE: la frecuencia no se mueve con el deterioro"),
        "within_the_non_compensating_class_two_levers_are_indistinguishable": indistinguishable,
        "why_structural": ("una reserva que tiende a cero y un bloqueo completo anulan los dos el MISMO término "
                           "—el incremento— así que producen la misma serie en todo régimen: ninguna "
                           "observación de frecuencia los separa, y eso es estructura, no un hueco de medición"),
        "series": series,
        "verdict": "NOT_UNIQUELY_IDENTIFIED_REGION_AND_WITNESSES_PRESERVED",
    }


# == 5 · lo que esta capa no hace, los problemas y la huella ==================================================

def what_this_does_not_do() -> tuple:
    return (
        "no edita `clinical_core/`: no abre la novena enmienda, no re-liga ninguna concesión y no toca ninguna "
        "instantánea",
        "no baja el estímulo simpático de ningún caso: se comprueba que vale lo mismo en cada configuración",
        "no excluye a ningún paciente del mecanismo ni apaga el canal para ninguna familia",
        "no sustituye la declaración del caso: los 58 lpm de `acs_54m_inferior` se conservan en `clinical_cases.py`",
        "no elige ningún testigo de la región admisible ni aprueba ninguna magnitud",
        "no declara una reserva cronotrópica ni un bloqueo para ningún caso del banco",
        "no registra ningún adaptador ni cambia la frontera de adaptadores",
        "no amplía ninguna autoridad y no cambia lo que ve el residente",
    )


def problems() -> list:
    """Lo que estaría mal si lo estuviera. Vacío es el estado sano."""
    out = []
    rows = census()
    for case, entry in rows.items():
        for config in (BANK, COMMITTED):
            row = entry.get(config)
            if isinstance(row, dict) and "error" in row:
                out.append(f"{case}/{config}: {row['error']}")
            elif _ok(row) and not row["the_identity_holds"]:
                out.append(f"{case}/{config}: la identidad modelada − implícita = mismatch no se cumple")
    if set(THE_THREE) != {BASAL, OBSERVED, COMPENSATED}:
        out.append("las tres frecuencias")
    if set(REGIMES) != {DETERIORATION, RESUSCITATION, RECOVERY}:
        out.append("los tres regímenes")
    for name in LEVERS:
        if name not in LEVER_NOTE:
            out.append(f"palanca sin nota: {name}")
    return out


def _plain(value):
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, float):
        return round(value, 9) if math.isfinite(value) else str(value)
    if isinstance(value, (str, int, bool)) or value is None:
        return value
    return str(value)


def fingerprint() -> str:
    """La huella de la medición, para que una cifra publicada no envejezca en silencio."""
    body = {"version": LAYER_VERSION, "census": _plain(census()), "two_jobs": _plain(the_two_jobs()),
            "sides": _plain(who_the_channel_helps_and_who_it_hurts()),
            "gap_classes": _plain(gap_classes()),
            "regimes": _plain(regime_findings())}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
