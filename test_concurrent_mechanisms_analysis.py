"""Pacientes experimentales con mecanismos concurrentes. Punto 5 del mandato nocturno del 2026-12-29:
«Construye también pacientes experimentales con mecanismos concurrentes.»

**Ninguna magnitud se inventa.** Cada mecanismo que se añade al paciente base se **copia** de un caso del banco
que ya lo declara, y la copia se registra con su procedencia. Un paciente experimental de esta capa:

- **no** está en el banco (`clinical_cases.py` no se tocó);
- **no** es un caso candidato ni de revisión;
- **ninguna pantalla puede abrirlo**;
- existe para **medir si los mecanismos comunes componen**, que es la pregunta del núcleo común.

**La pregunta.** Si de verdad hay un solo núcleo fisiológico, dos mecanismos que llegan por vías distintas deben
poder convivir en el mismo paciente sin pisarse. Convivir no significa sumarse: puede haber interacción, y la hay
o no la hay según la fisiología, no según nos convenga. Lo que **no** puede pasar es que uno anule al otro sin
decirlo, o que el efecto conjunto sea el de uno solo.

**El control.** Cada combinación se mide junto a sus ablaciones: el base solo, cada mecanismo solo, y los dos
juntos. Sin la ablación, «el conjunto se mueve» no dice nada.
"""

from __future__ import annotations

import dataclasses

import clinical_core as cc
import runtime_respiratory_view as view
import runtime_shadow_families as fam

MINUTES = 61
BASE = ("gi_bleed", "gi_bleed_57m")

#: Cada mecanismo: los campos que lo declaran, y **de qué caso del banco se copian**. Nada se elige aquí.
MECHANISMS = {
    "obstruction": {"fields": {"preload_fraction": 0.35},
                    "copied_from": ("pulmonary_embolism", "pulmonary_embolism_61m"),
                    "what_it_is": "obstrucción al llenado: la fracción de precarga de la embolia"},
    "acid_base_declared": {"fields": {"arrival_bicarbonate": 18.0, "arrival_paco2": 33.0},
                           "copied_from": ("opioid", "opioid_35m"),
                           "what_it_is": ("los dos anclajes ácido-base que GI deja en None; medido, NO bastan: lo "
                                          "que falta son las tres ganancias del perfil (ver `what_gi_actually_lacks`)")},
    "reduced_pump": {"fields": {"pump_reserve": 0.5},
                     "copied_from": ("acs", "acs_70f_left_main"),
                     "what_it_is": "reserva de bomba reducida: la del único caso del banco que la declara"},
}

#: **Hallazgo del propio experimento.** El núcleo sólo admite declarar procedencia para **nueve** parámetros, y
#: `arrival_bicarbonate` y `arrival_paco2` **no están entre ellos**: los casos que los traen (embolia, opioide) los
#: fijan por otra vía, sin registrar de dónde salen. Es decir: los dos anclajes que a GI le faltan para poder medir
#: su respiración son precisamente dos que **el núcleo no considera parámetros declarables del caso**.
DECLARABLE_BY_THE_CORE = frozenset({
    "arrival_delivery_ratio", "arrival_lactate_excess", "arrival_oxygen_debt", "beta_blockade",
    "intrinsic_sinus_rate", "metabolic_demand_baseline", "preload_fraction", "pump_reserve",
    "reference_preload_fraction"})

#: Las tres ganancias que `acid_base_active(profile)` exige y que el perfil de GI deja en `None`. **Son magnitudes
#: de la familia**: elegirlas es decisión clínica, y esta capa no elige ninguna.
P2K2_GAINS = ("deficit_to_acid_gain", "acid_clearance_tau_min", "acid_to_drive_gain")

#: Lo que esta capa **no** hace, y que no es una formalidad: es la diferencia entre un experimento y un caso.
NOT_A_CASE = ("EXPERIMENTAL_PATIENT_NOT_IN_THE_BANK_AND_NOT_OPENABLE_BY_ANY_SCREEN")


def _base_anchors():
    family, case_id = BASE
    adapter = fam.ADAPTERS[family]
    return adapter.anchors(case_id, "committed_default"), adapter.profile("committed_default")


def patient(*mechanisms: str):
    """Un paciente experimental: el base más los campos de los mecanismos pedidos.

    La procedencia de cada campo copiado se **anota en `declared`**, igual que el banco anota sus propias sondas
    sintéticas: así el paciente dice de sí mismo que sus valores no son suyos.
    """
    anchors, profile = _base_anchors()
    changes, provenance = {}, dict(anchors.declared.to_dict() if hasattr(anchors.declared, "to_dict") else {})
    for name in mechanisms:
        spec = MECHANISMS[name]
        for field, value in spec["fields"].items():
            changes[field] = value
            # El núcleo **valida la procedencia** y sólo admite tres fuentes para nueve campos (ver
            # `DECLARABLE_BY_THE_CORE`). `synthetic_probe` es la que corresponde a una sonda, y es la que el propio
            # banco usa. Los campos que el núcleo no admite declarar se dejan **sin anotar**, y eso se declara en
            # `provenance_travels()` en vez de inventarle una fuente: falsear la fuente para que pase la guarda
            # sería justo lo que la guarda existe para impedir.
            if field in DECLARABLE_BY_THE_CORE:
                provenance[field] = "synthetic_probe"
    if changes:
        changes["declared"] = type(anchors.declared)(provenance)
    return (dataclasses.replace(anchors, **changes) if changes else anchors), profile


def _writers():
    """Los escritores del adaptador del paciente base: **el mecanismo de su propia enfermedad**.

    *[2026-12-29]* Sin ellos no hay experimento. Medido: el paciente de la hemorragia digestiva corrido con
    `run(anchors, (), ...)` **no mueve un solo observable** en sesenta y un minutos; con el escritor de su
    adaptador mueve trece y la sistólica baja de 88 a 72,4. Añadirle mecanismos concurrentes a un paciente
    congelado habría medido exactamente nada, y la primera versión de esta capa lo hacía.
    """
    family, case_id = BASE
    return fam.ADAPTERS[family].writers(case_id, "committed_default")


def _course(anchors, profile, writers=None) -> list | None:
    """Los 61 minutos **con el mecanismo de la enfermedad** y sin ninguna orden del residente."""
    states = cc.integration.run(anchors, _writers() if writers is None else writers, MINUTES, profile).states
    rows = []
    for minute, state in enumerate(states):
        derived = cc.derived.derive(state, anchors, profile).to_dict()
        derived["minute"] = minute
        try:
            derived["_respiration"] = view.respiratory_view(
                cc.derived.respiration(state, anchors, profile))
        except cc.state.CoreInvariantError:
            derived["_respiration"] = None
        rows.append(derived)
    return rows


OBSERVED = ("sbp", "map", "pulse_rate_bpm", "respiratory_rate", "spo2", "crt_s", "lactate",
            "consciousness_level")


def _read(course: list, minute: int = -1) -> dict:
    row = course[minute]
    out = {name: row.get(name) for name in OBSERVED}
    out["paco2"] = row["_respiration"]["paco2"] if row["_respiration"] else None
    return out


def the_ablation_table() -> dict:
    """Base solo, cada mecanismo solo, y las combinaciones: los observables al minuto 60."""
    arms = {"base": (), **{name: (name,) for name in MECHANISMS},
            "obstruction+reduced_pump": ("obstruction", "reduced_pump"),
            "obstruction+acid_base": ("obstruction", "acid_base_declared"),
            "all_three": tuple(MECHANISMS)}
    out = {}
    for label, mechanisms in arms.items():
        anchors, profile = patient(*mechanisms)
        course = _course(anchors, profile)
        out[label] = {"mechanisms": mechanisms, "at_minute_60": _read(course),
                      "at_arrival": _read(course, 0)}
    return out


def do_they_compose() -> dict:
    """¿El efecto conjunto es el de uno solo, la suma de los dos, o algo distinto?

    Se mide sobre cada observable por separado. **Ninguna tolerancia global**: la comparación es exacta salvo el
    épsilon de coma flotante, y donde hay diferencia se informa su tamaño, sin declararla equivalente por ser
    pequeña.
    """
    table = the_ablation_table()
    verdicts = {}
    for pair, (a, b) in {"obstruction+reduced_pump": ("obstruction", "reduced_pump"),
                         "obstruction+acid_base": ("obstruction", "acid_base_declared")}.items():
        per_observable = {}
        for name in OBSERVED:
            base = table["base"]["at_minute_60"][name]
            only_a = table[a]["at_minute_60"][name]
            only_b = table[b]["at_minute_60"][name]
            both = table[pair]["at_minute_60"][name]
            if base is None or both is None:
                per_observable[name] = {"verdict": "NOT_DERIVED"}
                continue
            da, db, dboth = only_a - base, only_b - base, both - base
            expected = da + db
            if abs(dboth) < 1e-9 and abs(da) < 1e-9 and abs(db) < 1e-9:
                verdict = "NOTHING_MOVES"
            # *[2026-12-29] Defecto reparado.* La primera versión devolvía `ADDS_UP` cuando uno de los dos deltas
            # era cero, porque `0 + x == x`. Eso **declaraba composición donde sólo actúa un mecanismo**, que es
            # justo lo que esta medición existe para distinguir. Un mecanismo inerte se nombra inerte.
            elif abs(da) < 1e-9 or abs(db) < 1e-9:
                inert = a if abs(da) < 1e-9 else b
                verdict = f"ONLY_ONE_ACTS_THE_OTHER_IS_INERT:{inert}"
            elif abs(dboth - expected) < 1e-9:
                verdict = "ADDS_UP"
            elif abs(dboth - da) < 1e-9 and abs(db) > 1e-9:
                verdict = "ONLY_THE_FIRST_MECHANISM_SHOWS"
            elif abs(dboth - db) < 1e-9 and abs(da) > 1e-9:
                verdict = "ONLY_THE_SECOND_MECHANISM_SHOWS"
            else:
                verdict = "INTERACTS"
            per_observable[name] = {"verdict": verdict, "delta_a": round(da, 4), "delta_b": round(db, 4),
                                    "delta_both": round(dboth, 4), "sum_would_be": round(expected, 4)}
        verdicts[pair] = per_observable
    return verdicts


def what_gi_actually_lacks() -> dict:
    """**La pregunta que el punto 4 dejó abierta, y la hipótesis que la medición refutó.**

    Hipótesis de partida: a GI le faltan los dos anclajes de llegada (`arrival_bicarbonate`, `arrival_paco2`) que
    la embolia y el opioide sí traen. **Falso, medido:** con los dos copiados el núcleo **sigue rehusando**.

    Lo que de verdad falta está en el **perfil de la familia**, no en el paciente: `acid_base_active(profile)` exige
    las tres ganancias P2K-2, y en GI las tres son `None` —`deficit_to_acid_gain`, `acid_clearance_tau_min` y
    `acid_to_drive_gain`—. Eso cambia la naturaleza de la decisión: **no es un dato del caso que alguien olvidó
    poner, son tres magnitudes de la familia que nadie ha elegido**, y elegirlas es decisión clínica.

    Esta función las copia del opioide **como sonda reversible**, para enseñar qué saldría. Copiarlas **no las
    elige** y no sería defendible como elección: son ganancias de una familia distinta, con otra fisiología de
    llegada.
    """
    anchors, profile = _base_anchors()
    with_anchors, _ = patient("acid_base_declared")
    before = _course(anchors, profile)[0]["_respiration"]
    only_anchors = _course(with_anchors, profile)[0]["_respiration"]

    donor = fam.ADAPTERS["opioid"].profile("committed_default")
    probe = dataclasses.replace(profile, **{name: getattr(donor, name) for name in P2K2_GAINS})
    with_gains = _course(with_anchors, probe)
    arrival = with_gains[0]["_respiration"]
    end = with_gains[-1]["_respiration"]

    return {"hypothesis_was": "a GI le faltan los dos anclajes de llegada del caso",
            "hypothesis_is": "REFUTED_BY_MEASUREMENT",
            "with_only_the_two_anchors": "the core still refuses" if only_anchors is None else "derives",
            "what_is_actually_missing": tuple(P2K2_GAINS),
            "where_it_lives": "el perfil de la familia, no los anclajes del paciente",
            "gi_values_today": {name: getattr(profile, name) for name in P2K2_GAINS},
            "probe_values_copied_from": "opioid (profile committed_default)",
            "with_the_gains_copied_as_a_probe": {
                "derives": arrival is not None,
                "paco2_at_arrival": None if arrival is None else round(arrival["paco2"], 2),
                "paco2_at_minute_60": None if end is None else round(end["paco2"], 2)},
            "the_gains_are_not_chosen": True,
            "why_copying_is_not_a_choice": ("son ganancias de otra familia, con otra fisiología de llegada: la "
                                            "sonda enseña qué saldría, no qué debe salir"),
            "decision": "CLINICAL_AND_PENDING"}


def provenance_travels() -> dict:
    """Cada campo copiado queda anotado en el paciente: dice de sí mismo que sus valores no son suyos."""
    anchors, _ = patient(*MECHANISMS)
    declared = anchors.declared.to_dict() if hasattr(anchors.declared, "to_dict") else dict(anchors.declared)
    all_fields = {f for spec in MECHANISMS.values() for f in spec["fields"]}
    return {"fields_with_provenance": tuple(sorted(declared)),
            "all_are_synthetic_probes": all(v == "synthetic_probe" for v in declared.values()),
            "fields_the_core_will_not_let_us_declare": tuple(sorted(all_fields - DECLARABLE_BY_THE_CORE)),
            "and_that_is_not_falsified": True,
            "status": NOT_A_CASE}


def the_inert_mechanism() -> dict:
    """**Hallazgo.** `pump_reserve = 0.5` —la reserva de bomba del único caso del banco que la declara— **no mueve
    un solo observable** de este paciente, ni sola ni junto a la obstrucción. La obstrucción sí: siete
    observables, incluido el **nivel de consciencia**.

    Que un mecanismo sea inerte en un paciente no es por fuerza un defecto: puede que esta familia no tenga por
    dónde leerlo. Pero **sí** es un defecto declararlo compuesto. Lo que esta función no hace es decidir cuál de
    las dos cosas es: eso exige mirar el adaptador, y es decisión de quien lo mantiene.
    """
    table = the_ablation_table()
    out = {}
    for name in MECHANISMS:
        deltas = {obs: (table[name]["at_minute_60"][obs] - table["base"]["at_minute_60"][obs])
                  for obs in OBSERVED
                  if table[name]["at_minute_60"][obs] is not None
                  and table["base"]["at_minute_60"][obs] is not None}
        moved = {obs: round(d, 4) for obs, d in deltas.items() if abs(d) > 1e-9}
        out[name] = {"observables_it_moves": len(moved), "deltas": moved,
                     "inert": not moved,
                     "what_it_is": MECHANISMS[name]["what_it_is"]}
    return out


# -- la medicion por ESCRITOR CERTIFICADO, restaurada --------------------------------------------------------------
#: *[2026-12-30, `TD-847`]* El reescrito del 2026-12-29 (`5bd5fd24`) reorientó este módulo de «arribos prestados de
#: familias reales» a «pacientes experimentales con mecanismos declarados», y al hacerlo **eliminó**
#: `writers_that_are_silent_in_the_observables()` sin actualizar a sus tres consumidores, que la siguen importando de
#: aquí: `test_curricular_physiology_matrix_analysis.py`, `test_authority_transfer_itinerary_analysis.py` y
#: `test_educational_opportunity_layers_analysis.py`. Eso dejó 6 fallas del nivel 3 con `AttributeError`.
#:
#: La medición **no vive en ningún otro sitio**, y por eso se restaura en vez de reapuntarse: `the_inert_mechanism()`
#: de este mismo módulo mide mecanismos **sintéticos** del paciente experimental y devuelve un **conteo**, mientras que
#: los consumidores necesitan los **nombres** de los observables que mueve cada escritor **por familia registrada**
#: (`family:writer_id`); y `test_integration_levels_analysis.py` mide observables **por caso**, no por escritor. La
#: distinción que sólo esta función da —nivel 4 «mecanismo activo» frente a nivel 6 «observable visible»— es la que
#: usan las entradas del roadmap fisiológico por familia.
#:
#: Se restaura con **sus propias constantes**: el reescrito cambió `MINUTES` de 30 a 61, así que reutilizarlas habría
#: cambiado la medición publicada en vez de devolverla.
#: *[2026-12-30, `TD-848`]* **El punto se corrige, y esto es un hallazgo, no una formalidad.** La medición publicada
#: corría en `POINT = "CENTER_REFERENCE"`, que **no es un punto declarado**. Hoy `gi_bleed` lo rechaza de plano («un
#: nombre de testigo de una region NO es un punto de perfil: usa 'committed_default', 'midpoint', 'lower' o 'upper'»),
#: pero los otros cinco adaptadores **no lo validan**: cualquier nombre desconocido —`CENTER_REFERENCE` o
#: `TOTALMENTE_INVENTADO`— cae en silencio al extremo **`upper`** de la región de desarrollo. Medido: el escritor del
#: edema corre a `progression_per_min` 0,01 en `upper` y 0,005 en el punto comprometido, que es la mitad.
#:
#: Consecuencia medida: la tabla publicada decía que el edema y `pe-obstruction` **mueven la consciencia**, y eso era
#: la lectura del testigo superior de una región que **nadie ha elegido**, no la de la fisiología comprometida.
#:
#: Por eso se corre en el punto **comprometido**, que no elige ningún testigo. No es una preferencia: las **tres**
#: configuraciones de puntos declarados —arribo/corrida en `committed_default`, en `midpoint`, o arribo `midpoint` con
#: corrida `committed_default`— dan una tabla **idéntica**, escritor por escritor y observable por observable. La
#: única que difiere es la del nombre no declarado.
SILENCE_MINUTES = 30
SILENCE_POINT = "committed_default"


def _silence_adapters():
    return fam.ADAPTERS


def _silence_arrival(family: str, case_id: str):
    import phase5_families.arrival as arrival
    return arrival.anchors(family, case_id, SILENCE_POINT)


def _silence_profile(family: str):
    return _silence_adapters()[family].profile(SILENCE_POINT)


def writers_that_are_silent_in_the_observables() -> dict:
    """Un mecanismo puede escribir en el estado del núcleo y **no llegar a ningún observable**.

    Es la distinción que la matriz de diez niveles necesita entre el nivel 4 («mecanismos específicos activos») y
    el nivel 6 («observables producidos»): activo no es visible. Esta función mide las dos cosas por separado, en
    la **propia familia** de cada escritor, para que la respuesta no dependa de un arribo prestado.
    """
    from clinical_core import integration, derived as dv
    out = {}
    for family in sorted(_silence_adapters().keys()):
        adapter = _silence_adapters()[family]
        case_id = adapter.cases[0]
        try:
            anchors, profile = _silence_arrival(family, case_id), _silence_profile(family)
        except Exception as error:                                    # pragma: no cover - lo dice en la fila
            out[family] = {"error": f"{type(error).__name__}: {error}"}
            continue
        for writer in adapter.writers(case_id, SILENCE_POINT):
            writer_id = str(getattr(writer, "id", type(writer).__name__))
            with_it = integration.run(anchors, (writer,), SILENCE_MINUTES, profile).states
            without = integration.run(anchors, (), SILENCE_MINUTES, profile).states
            state_moved = with_it[-1].to_dict() != without[-1].to_dict()
            seen = dv.derive(with_it[-1], anchors, profile).to_dict()
            base = dv.derive(without[-1], anchors, profile).to_dict()
            observables_moved = tuple(sorted(key for key in seen if seen[key] != base.get(key)))
            out[f"{family}:{writer_id}"] = {
                "writes_into_the_core_state": state_moved,
                "observables_it_moves": observables_moved,
                "silent_in_the_observables": state_moved and not observables_moved,
                "case": case_id,
            }
    return out


def what_this_does_not_do() -> tuple:
    return ("no inventa ninguna magnitud: cada valor se copia de un caso que ya lo declara, con su procedencia",
            "no declara ningún caso en el banco: `clinical_cases.py` no se tocó",
            "no es abrible por ninguna pantalla ni está en los candidatos de revisión",
            "no edita `clinical_core/`, el lector, los baselines ni ningún registro sellado",
            "no amplía ninguna autoridad y no cambia lo que ve el residente",
            "no declara equivalencia por el tamaño de una diferencia: informa el tamaño y no concluye de él")
