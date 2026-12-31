"""Las nueve dimensiones del punto 5, familia por familia, y los seis casos que no ejecutan.

*[2026-12-29, punto 5 del mandato nocturno: «Continúa integrando los seis casos restantes del banco que todavía no
ejecutan sobre el núcleo fisiológico (…). **No te limites a sumar adaptadores.** Comprueba: estado de llegada;
mecanismos específicos; deterioro sin tratamiento; respuesta parcial y completa; interacciones entre tratamientos;
complicaciones; recuperación; recaída; observables que llegan efectivamente a la aplicación. (…) **El objetivo no
es alcanzar artificialmente 31/31, sino conseguir familias fisiológicamente defendibles que utilicen una
arquitectura común.**»]*

LOS SEIS, NOMBRADOS Y CLASIFICADOS. No son seis casos del mismo tipo: son **tres causas distintas**, y sólo una de
ellas se arregla con un adaptador.

1. `renal_colic_34m`, `obstructive_pyelonephritis_58f`, `trauma_limb_hemorrhage_27m`, `trauma_hemothorax_41m`
   — **sin adaptador**: sus familias no tienen ninguno. Cuatro casos, dos familias.
2. `pulmonary_edema_75f` — **fuera del adaptador**: su familia tiene adaptador y éste lista sólo uno de sus dos
   casos.
3. `anaphylaxis_63m_betablocked` — **ancla y no corre**: la regla de llegada certificada **se niega**, con el
   motivo «only a sinus arrival is anchored: the case declares rhythm 'AF'». Es el caso clínicamente más complejo
   de su familia (betabloqueado y en fibrilación auricular) y **su bloqueo es correcto**: anclarlo exigiría la
   arquitectura de ritmo de la Enmienda 8, no un adaptador.

*[2026-12-31, `TD-1702`: **el 1 ya no son cuatro casos, son dos**.] La integración de la duodécima familia
(`92cce6c8`) registró el adaptador del trauma, así que `trauma_limb_hemorrhage_27m` y `trauma_hemothorax_41m`
**dejaron de estar sin adaptador y ejecutan**. Los seis de arriba se conservan tal como se midieron —son la lista
histórica, y ahora el **techo**: `NOT_EXECUTING_CEILING`— y los que quedan sin ejecutar son **cuatro**. Dos avisos
que esta capa no deja confundir:

· **registrado no es certificado.** Lo que esta capa pregunta es si un caso ejecuta sobre el núcleo **en sombra**, y
  para eso basta un adaptador REGISTRADO. Los certificados —los que están dentro del digesto del núcleo— siguen
  siendo seis, y el trauma no es uno de ellos: su adaptador va con `live = False` y sus magnitudes viven fuera del
  digesto. Que un caso ejecute aquí no dice nada de autoridad, de certificación ni de validación clínica.
· **ejecuta** aquí quiere decir que el núcleo acepta su arribo y corre **tres** minutos, que es lo que esta medición
  llama. No quiere decir que complete sesenta: la propia integración midió que sin tratar el núcleo **detiene** las
  corridas del trauma (minuto 5/13/22 y 9/26/47), y eso es la enfermedad y no un defecto.

Esta capa **sólo lee**: no añade ningún adaptador, no ancla ningún caso y no declara ninguna magnitud.
"""

from __future__ import annotations

import functools
import types

MINUTES = 60

NO_ADAPTER = "THE_FAMILY_HAS_NO_ADAPTER"
OUTSIDE_THE_ADAPTER = "THE_FAMILY_HAS_ONE_BUT_THIS_CASE_IS_NOT_IN_IT"
REFUSED_BY_THE_ARRIVAL_RULE = "THE_CERTIFIED_ARRIVAL_RULE_REFUSES_IT"

#: *[2026-12-31, `TD-1702`]* El **techo** de los casos que no ejecutan: los seis que la medición del 2026-12-29
#: encontró, con sus nombres, congelados. No es un censo y no envejece hacia arriba: un adaptador nuevo sólo puede
#: **quitar** nombres de aquí, nunca añadirlos. Un nombre que aparezca fuera de este techo es un caso que **ejecutaba
#: y dejó de ejecutar**, que es la única dirección en la que este número sería una mala noticia, y por eso la guarda
#: se escribe así en vez de con un `== 6` que ya envejeció una vez.
NOT_EXECUTING_CEILING = ("anaphylaxis_63m_betablocked", "obstructive_pyelonephritis_58f", "pulmonary_edema_75f",
                         "renal_colic_34m", "trauma_hemothorax_41m", "trauma_limb_hemorrhage_27m")

#: Las nueve dimensiones que el punto 5 pide comprobar, en su orden.
DIMENSIONS = ("arrival_state", "specific_mechanisms", "deterioration_without_treatment", "partial_and_full_response",
              "interactions_between_treatments", "complications", "recovery", "relapse",
              "observables_reaching_the_app")

#: Un caso representativo por familia con adaptador, para medir las nueve sin repetir trabajo.
REPRESENTATIVES = (("gi_bleed", "gi_bleed_57m"), ("acs", "acs_54m_inferior"), ("asthma", "asthma_49m"),
                   ("opioid", "opioid_35m"), ("pulmonary_edema", "pulmonary_edema_58m"),
                   ("pulmonary_embolism", "pulmonary_embolism_61m"), ("anaphylaxis", "anaphylaxis_28f"),
                   ("bradycardia", "bradycardia_ccb_68m"), ("hypoglycemia", "hypoglycemia_54m"),
                   ("pneumonia", "pneumonia_71m"))

#: Qué observable mira cada familia para decir si se movió algo.
WATCHED = ("sbp", "map", "pulse_rate_bpm", "respiratory_rate", "spo2", "crt_s", "lactate", "consciousness_level")


def _bank_case_ids() -> tuple:
    """Todos los casos del banco, por identificador. La referencia contra la que cierra el complemento."""
    import clinical_cases as cc
    return tuple(sorted(item["id"] for data in cc.FAMILIES.values() for item in data["variants"]))


@functools.lru_cache(maxsize=1)
def _classified() -> dict:
    """Caso por caso: los que ejecutan y los que no, **con la causa de cada uno de los que no**.

    `adapter` se busca en el registro de adaptadores REGISTRADOS a propósito: la pregunta de esta capa es si el caso
    ejecuta sobre el núcleo **en sombra**, y un adaptador registrado basta para eso. No es la pregunta de si su
    familia está certificada —seis lo están— ni de si corre con autoridad —ninguna—.
    """
    import clinical_cases as cc
    import clinical_core.integration as integration
    import runtime_shadow_families as fam
    rows, executing = {}, []
    for family, data in sorted(cc.FAMILIES.items()):
        adapter = fam.ADAPTERS.get(family) or fam.REGISTERED_ADAPTERS.get(family)
        for item in data["variants"]:
            case = item["id"]
            if adapter is None:
                rows[case] = {"family": family, "cause": NO_ADAPTER, "detail": "su familia no tiene adaptador"}
                continue
            if case not in adapter.cases:
                rows[case] = {"family": family, "cause": OUTSIDE_THE_ADAPTER,
                              "detail": f"el adaptador lista {len(adapter.cases)} de {len(data['variants'])}"}
                continue
            try:
                anchors = adapter.anchors(case, "midpoint")
                integration.run(anchors, list(adapter.writers(case, "midpoint")), 3, adapter.profile("midpoint"))
            except Exception as error:
                rows[case] = {"family": family, "cause": REFUSED_BY_THE_ARRIVAL_RULE,
                              "detail": f"{type(error).__name__}: {str(error)[:90]}"}
            else:
                executing.append(case)
    return {"not_executing": rows, "executing": tuple(sorted(executing))}


def cases_that_do_not_execute() -> dict:
    """Los casos que no ejecutan, con **la causa de cada uno**. Hoy son cuatro; el techo son seis."""
    return _classified()["not_executing"]


def cases_that_execute() -> tuple:
    """Los casos que sí ejecutan: tres minutos sobre el núcleo, en sombra. No dice nada de certificación."""
    return _classified()["executing"]


def cases_that_began_to_execute() -> tuple:
    """Los nombres que salieron del techo porque ahora ejecutan. **Derivado**, no escrito a mano."""
    return tuple(sorted(set(NOT_EXECUTING_CEILING) - set(cases_that_do_not_execute())))


def registration_is_not_certification() -> dict:
    """Las dos cifras que el `== 6` mezclaba, separadas y medidas cada una de su propia fuente."""
    import runtime_shadow_families as fam
    return {"registered_adapters": len(fam.REGISTERED_ADAPTERS),
            "certified_adapters": len(fam.CERTIFIED_FAMILIES),
            "registered_but_not_certified": tuple(sorted(set(fam.REGISTERED_ADAPTERS) - set(fam.CERTIFIED_FAMILIES))),
            "none_of_the_registered_is_live": all(fam.REGISTERED_ADAPTERS[f].live is False
                                                  for f in fam.PHASE5_REGISTERED_FAMILIES),
            "what_executing_does_not_mean": ("ejecutar tres minutos sobre el núcleo en sombra no es estar "
                                             "certificado, no es correr con autoridad y no es estar validado "
                                             "clínicamente")}


#: Nombre histórico, conservado porque sus consumidores lo nombran. Hoy devuelve cuatro casos, no seis.
the_six = cases_that_do_not_execute


def causes() -> dict:
    rows = the_six()
    grouped = {}
    for case, row in rows.items():
        grouped.setdefault(row["cause"], []).append(case)
    return {cause: tuple(sorted(cases)) for cause, cases in grouped.items()}


@functools.lru_cache(maxsize=1)
def dimensions_measured() -> dict:
    """Las nueve dimensiones, familia por familia, con lo que de verdad se mueve."""
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    import runtime_shadow_families as fam
    rows = {}
    for family, case in REPRESENTATIVES:
        adapter = fam.ADAPTERS.get(family) or fam.REGISTERED_ADAPTERS.get(family)
        if adapter is None or case not in adapter.cases:
            rows[family] = {"error": "el representante no está en el adaptador"}
            continue
        anchors = adapter.anchors(case, "midpoint")
        writers = list(adapter.writers(case, "midpoint"))
        profile = adapter.profile("midpoint")
        try:
            states = integration.run(anchors, writers, MINUTES, profile).states
        except Exception as error:
            rows[family] = {"error": f"{type(error).__name__}: {str(error)[:70]}"}
            continue
        first = dv.derive(states[0], anchors, profile).to_dict()
        last = dv.derive(states[-1], anchors, profile).to_dict()
        moved = {}
        for key in WATCHED:
            a, b = first.get(key), last.get(key)
            if a is None or b is None:
                continue
            if abs(float(b) - float(a)) > 1e-6:
                moved[key] = (round(float(a), 2), round(float(b), 2))
        # respuesta parcial y completa, con la intervención que la familia sí mapea
        partial_full = _oxygen_dose_response(adapter, anchors, writers, profile)
        rows[family] = {
            "case": case,
            "arrival_state": {"declares_rhythm": getattr(anchors, "rhythm", None) is not None,
                              "declares_intrinsic": getattr(anchors, "intrinsic_sinus_rate", None) is not None},
            "specific_mechanisms": tuple(sorted({type(w).__name__ for w in writers})),
            "deterioration_without_treatment": {"observables_that_moved": tuple(sorted(moved)), "detail": moved},
            "partial_and_full_response": partial_full,
            "mapped_interventions": tuple(sorted(getattr(adapter, "maps", ()) or ())),
        }
    return rows


def _oxygen_dose_response(adapter, anchors, writers, profile) -> dict:
    """Respuesta parcial frente a completa, por la única intervención que todas mapean igual."""
    import clinical_core.derived as dv
    import clinical_core.integration as integration
    if "oxygen" not in (getattr(adapter, "maps", ()) or ()):
        return {"measurable": False, "why": "la familia no mapea el oxígeno"}
    out = {}
    for label, fio2 in (("partial_28", 0.28), ("full_60", 0.60)):
        event = types.SimpleNamespace(kind="oxygen", minute=5, order_id=f"o-{label}", action={}, receipt=None,
                                      fio2_after=fio2)
        try:
            built, _ = adapter.interventions([event], state=None)
            state = integration.run(anchors, list(built) + writers, MINUTES, profile).states[-1]
            out[label] = round(float(dv.derive(state, anchors, profile).to_dict()["spo2"]), 2)
        except Exception as error:
            return {"measurable": False, "why": f"{type(error).__name__}: {str(error)[:60]}"}
    base = integration.run(anchors, writers, MINUTES, profile).states[-1]
    out["none"] = round(float(dv.derive(base, anchors, profile).to_dict()["spo2"]), 2)
    graded = out["none"] < out["partial_28"] < out["full_60"] if len(out) == 3 else None
    return {"measurable": True, "spo2": out, "is_graded": graded,
            "meaning": ("la respuesta es graduada: una dosis parcial da menos que una completa" if graded
                        else "la respuesta no es graduada en este observable")}


def what_is_missing_per_dimension() -> dict:
    """De las nueve, cuáles están medidas y cuáles no, sin suavizarlo."""
    measured = dimensions_measured()
    usable = {f: r for f, r in measured.items() if "error" not in r}
    graded = {f: r["partial_and_full_response"] for f, r in usable.items()
              if r["partial_and_full_response"].get("is_graded")}
    deteriorating = {f: r["deterioration_without_treatment"]["observables_that_moved"] for f, r in usable.items()
                     if r["deterioration_without_treatment"]["observables_that_moved"]}
    silent = tuple(sorted(f for f, r in usable.items()
                          if not r["deterioration_without_treatment"]["observables_that_moved"]))
    return {
        "arrival_state": {"measured": True, "families": len(usable)},
        "specific_mechanisms": {"measured": True,
                                "families_with_writers": sum(1 for r in usable.values() if r["specific_mechanisms"])},
        "deterioration_without_treatment": {"measured": True, "families_that_deteriorate": len(deteriorating),
                                            "families_that_do_not_move_at_all": silent},
        "partial_and_full_response": {"measured": True, "families_with_a_graded_response": tuple(sorted(graded))},
        "interactions_between_treatments": {"measured": False,
                                            "why": ("sólo el oxígeno está mapeado en casi todas las familias, así "
                                                    "que no hay dos intervenciones que interactuar: medirlo "
                                                    "exigiría mapear una segunda, y eso es una magnitud")},
        "complications": {"measured": False, "why": "ninguna familia declara una complicación como estado aparte"},
        "recovery": {"measured": False, "why": ("exigiría una intervención curativa mapeada; hoy sólo GI tiene el "
                                                "control de la fuente, y las demás no tienen ninguna")},
        "relapse": {"measured": False, "why": "sin recuperación no hay recaída que medir"},
        "observables_reaching_the_app": {"measured": True,
                                         "detail": "tres: `sbp`, `dbp` y `map`, y sólo en los dos casos de GI"},
    }


def consolidation_problems() -> list:
    problems = []
    rows = cases_that_do_not_execute()
    # *[2026-12-31, `TD-1702`]* Aquí iba `len(rows) != 6`. Ese conteo envejeció al registrarse el adaptador del
    # trauma, y subirlo a 4 lo dejaría envejecer otra vez. El techo protege lo mismo por el lado que importa, y por
    # **nombre** en vez de por cifra.
    escaped = sorted(set(rows) - set(NOT_EXECUTING_CEILING))
    if escaped:
        problems.append(f"un caso que ejecutaba dejó de ejecutar: {escaped}")
    # Y el complemento cierra sin recontar nada: cada caso del banco o ejecuta o está aquí con su causa.
    if sorted(set(rows) | set(cases_that_execute())) != sorted(_bank_case_ids()):
        problems.append("hay casos del banco que no están ni entre los que ejecutan ni entre los que no")
    for case, row in rows.items():
        if row["cause"] not in (NO_ADAPTER, OUTSIDE_THE_ADAPTER, REFUSED_BY_THE_ARRIVAL_RULE):
            problems.append(f"{case} tiene una causa que no es ninguna de las tres: {row['cause']}")
    grouped = causes()
    if set(grouped) != {NO_ADAPTER, OUTSIDE_THE_ADAPTER, REFUSED_BY_THE_ARRIVAL_RULE}:
        problems.append("las tres causas distintas deben estar las tres")
    checked = what_is_missing_per_dimension()
    for name in DIMENSIONS:
        if name not in checked:
            problems.append(f"falta la dimensión {name}")
    return problems


def what_this_does_not_do() -> tuple:
    return ("no añade ningún adaptador: sumarlos era justo lo que el punto 5 dice que no basta",
            "no ancla `anaphylaxis_63m_betablocked`: su arribo en fibrilación auricular exige la Enmienda 8",
            "no declara ninguna complicación, recuperación ni recaída, que no existen todavía",
            "no mapea ninguna intervención nueva: cada una es una magnitud",
            "no edita `clinical_core/` ni concede autoridad")


# == La matriz de acoplamientos, restaurada ========================================================================
# 2026-12-29, DEFECTO REPARADO (`FD-GREEN-14`). La reescritura del 2026-12-29 (`7fe0b0a6`) sustituyó este módulo
# entero por la lectura de las nueve dimensiones y, al hacerlo, **retiró sin declararlo** la API pública que otros
# módulos ya consumían: `HORIZON_MIN`, las tres clases `CAUSAL`/`ARRIVAL`/`UNTOUCHED`, `coupling_matrix` y
# `MEASURED`. La consecuencia no fue un número movido: `test_mechanism_matrix_analysis` dejó de **importarse**
# («module 'test_family_consolidation_analysis' has no attribute 'HORIZON_MIN'»), y con él se cayeron
# `test_mechanism_matrix.py` entero por error de recolección y, por la cadena
# `phase5_families.sixth_census` -> `seventh_census`, cuatro pruebas de `test_phase5_seventh_census.py` como ERROR y
# otras cuatro como fallo. No es un conteo que repuntar: es una referencia rota.
#
# Lo que se restaura es **exactamente** lo que esos consumidores leen, con el mismo texto y el mismo significado que
# tenía antes de la reescritura; no se restaura el resto de la medición retirada, porque nadie la consume y
# duplicarla sería el análisis extenso repetido que `CLAUDE.md` prohíbe. `MINUTES` y `HORIZON_MIN` valen los dos 60 y
# son el mismo horizonte: el nombre nuevo se conserva y el viejo vuelve como el alias que sus consumidores nombran.
HORIZON_MIN = MINUTES

#: Las tres clases con las que la matriz responde por familia. Son las de antes de la reescritura, sin cambiar.
CAUSAL = "EXERCISED_BY_THE_FAMILY"
ARRIVAL = "MOVES_FROM_THE_ARRIVAL_ALONE"
UNTOUCHED = "NOT_TOUCHED"


def _couplings_fired(anchors, contributors, profile, minutes: int) -> set:
    """Las vías del PROPIO núcleo que escribieron algo distinto de cero en una corrida.

    Sólo fuentes ``core_coupling``: un acoplamiento común es del núcleo, no del módulo de enfermedad. Un delta de
    cero y un cambio auxiliar que no cambia nada no cuentan como disparo.
    """
    from clinical_core import integration
    trajectory = integration.run(anchors, contributors, minutes, profile)
    fired = set()
    for record in trajectory.records:
        for delta in record.deltas:
            if delta.amount != 0.0 and delta.source.kind.value == "core_coupling":
                fired.add(f"{delta.channel.value} <- {delta.source.id}")
        for change in record.auxiliary:
            if change.before != change.after:
                fired.add(f"aux.{change.quantity} <- {change.source.id}")
    return fired


@functools.lru_cache(maxsize=None)
def coupling_matrix(minutes: int = HORIZON_MIN) -> dict:
    """Vía común -> familia -> si la EJERCE la familia, si se mueve sola desde la llegada, o si no se toca.

    Es la lectura que contesta de verdad «¿comparten los mecanismos comunes?». Que las familias corran el mismo
    código es cierto por construcción y no demuestra nada; lo que se mide aquí es cuáles de las vías comunes
    **disparan**, y de ésas cuáles disparan **por el mecanismo de la familia** y no porque la llegada del caso
    traiga una deuda, un exceso de lactato o una carga ácida que luego decae.
    """
    import runtime_shadow_families as rsf
    with_writers, without_writers = {}, {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        fired, baseline = set(), set()
        for case_id in adapter.cases:
            runner = rsf.ShadowPhysiologyRunner.open(family, case_id)
            if runner is None or runner.anchors is None:
                continue
            fired |= _couplings_fired(runner.anchors, runner.contributors(), runner.profile, minutes)
            baseline |= _couplings_fired(runner.anchors, (), runner.profile, minutes)
        with_writers[family], without_writers[family] = fired, baseline
    names = sorted(set().union(*with_writers.values(), *without_writers.values()))
    matrix = {}
    for name in names:
        row = {}
        for family in with_writers:
            if name in with_writers[family] and name not in without_writers[family]:
                row[family] = CAUSAL
            elif name in without_writers[family]:
                row[family] = ARRIVAL
            else:
                row[family] = UNTOUCHED
        matrix[name] = {"per_family": row,
                        "exercised_by": tuple(sorted(f for f, v in row.items() if v == CAUSAL)),
                        "arrival_only_in": tuple(sorted(f for f, v in row.items() if v == ARRIVAL))}
    return matrix


#: Las dos cifras publicadas de la matriz que `test_mechanism_matrix.py` recalcula contra ella. Se restauran con el
#: valor que tenían antes de la reescritura; la prueba que las lee las vuelve a medir y dirá si se movieron.
MEASURED = {
    "pathways": 11,
    "exercise_ceiling": 2,
}

#: **Versión sucesora (`TD-803`, mandato docente del 2026-12-30).** `MEASURED` de arriba no se toca: es el valor
#: original, medido cuando el adaptador de ACS devolvía la referencia fija de la Fase 2. La reparación de `TD-597`
#: (`1e74fed4`) hizo que ACS lea el caso que se está atendiendo, y con eso **ACS pasó de traer la pulsión simpática en
#: la llegada a ejercerla causalmente**: `aux.sympathetic_drive <- sympathetic_drive` sube de 2 a 3 familias y el techo
#: con él. `pathways` no se mueve. Es una diferencia de **representación del arribo**, no de fisiología: el núcleo no
#: cambió (se mide en `test_phase2_amendment_4_invariance.py`). Motivo y clase por cifra, en
#: `docs/revision/PHASE12_MECHANISM_MATRIX_SUCCESSOR.json`.
MEASURED_SUCCESSOR_1 = {
    "pathways": 11,
    "exercise_ceiling": 3,
    "pathway_at_the_ceiling": "aux.sympathetic_drive <- sympathetic_drive",
    "supersedes": "MEASURED",
}
