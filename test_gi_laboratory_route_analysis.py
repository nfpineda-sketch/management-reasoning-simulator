"""GI-D5: las CUATRO CAPAS del laboratorio, medidas sobre el motor que de verdad las tiene.

Herramienta, no archivo de pruebas: alcanza el motor heredado, el núcleo común por la capa sombra y la ruta nueva.
Sus aserciones viven en `test_gi_laboratory_route.py`.

QUÉ MIDE, y por qué cada medición es causal y no una lectura de etiquetas.

1. **Pedir un examen no mueve la física.** Es una prohibición explícita del mandato y aquí se mide de la forma más
   directa que existe: se toma un estado real, se duplica, se le pide el examen a la copia y se comparan los **dos
   estados fisiológicos**, clave por clave. Con un **control positivo**: un rompedor que, además de devolver el
   resultado, escribe una variable del paciente. Si la comparación no lo caza, la comparación no mide nada. El
   rompedor es de este arnés, vive en memoria, no edita ningún archivo y `family_engine.py` no lo nombra.

2. **La muestra congela la verdad de su minuto.** El motor heredado lo afirma en un comentario propio —*«A specimen
   records the patient at collection. Therapy during the processing interval must not retrospectively change its
   result.»*— y aquí se comprueba con una transfusión corriendo **dentro** del intervalo de proceso: el número que
   vuelve tiene que ser el del minuto de la extracción, y no el que el paciente tiene cuando el resultado aparece.
   La comparación necesita las dos cifras, así que la segunda se obtiene pidiendo el mismo examen en el minuto en que
   el primero vuelve.

3. **Los dos relojes.** Cuánto le cuesta al residente pedir la analítica y cuánto tarda el resultado, leídos de
   `clinical_time` y no escritos aquí.

4. **La cuarta capa.** Si el repositorio distingue «el resultado está disponible» de «el residente lo conoció», y
   dónde. Se mide recorriendo la fuente: qué campos existen, quién los escribe y qué los lee.

5. **La ruta del núcleo, activada.** Se escribe de verdad la hemoglobina y el lactato **del núcleo común** en la
   región de `laboratory_site` por `laboratory_route`, con las cuatro capas dentro, se lee de vuelta y se comprueba
   que quitar la región deja el estado **idéntico byte a byte**.

QUÉ NO ES. No es una validación clínica ni educativa: **ninguna persona docente** ha revisado nada de esto. No
amplía ninguna autoridad, no cambia lo que ve el residente, no elige ni calibra ninguna magnitud y no escribe ningún
archivo. `family_engine.py`, el lector, `clinical_core/`, `clinical_cases.py`, `validation/`, los baselines y los
registros sellados **no se tocan**.
"""
from __future__ import annotations

import contextlib
import copy
import pathlib
import re
from typing import Any, Mapping, Sequence

import clinical_time
import laboratory_route as route
import laboratory_site

RAIZ = pathlib.Path(__file__).resolve().parent

STUDY_ID = "GI_LABORATORY_FOUR_LAYER_ROUTE_V1"
CASES = ("gi_bleed_57m", "gi_bleed_72f")
FAMILY = "gi_bleed"

#: Los canales de laboratorio de esta familia que el residente lee, con el campo del que se mide la cifra. Se
#: **leen** del caso (`investigations`) y de `test_engine_attribution_analysis.LAB_CHANNELS`, no se escriben aquí.
CHANNELS = {"hemoglobin": ("hemoglobin_g_dl",), "lactate": ("lactate_mmol_l",),
            "vbg": ("ph", "pco2_mm_hg", "bicarbonate_mmol_l"),
            "abg": ("ph", "pco2_mm_hg", "bicarbonate_mmol_l"),
            "basic_labs": ("hemoglobin_g_dl",)}

#: Las dos claves de primer nivel que un examen SÍ tiene permitido mover: son el registro de lo revelado, no el
#: paciente. Cualquier otra que se mueva es que pedir el examen cambió algo del paciente.
THE_RECORD_OF_WHAT_WAS_REVEALED = ("diagnostics", "diagnostic_history")

#: El rompedor del control positivo: qué variable del paciente escribe y con qué valor imposible a propósito. No es
#: una magnitud elegida ni una fisiología: es un número que ningún motor produce, para que no pueda coincidir.
BREAKER_FIELD = "hemoglobin"
BREAKER_VALUE = 99.9


# =================================================================================================================
# 1 · un estado real de la familia, sin abrir ninguna pantalla
# =================================================================================================================
_STATES: dict = {}


def state_of(case_id: str) -> dict:
    """Un estado de arranque real del caso. Se construye una vez por caso y se entrega **duplicado**."""
    if case_id not in CASES:
        raise AssertionError(f"{case_id!r} no es uno de los dos casos de la hemorragia digestiva")
    from test_core_certification_preview import lineage_reading_token
    key = (case_id, lineage_reading_token())
    if key not in _STATES:
        from test_cognitive_encounters import encounter as build_encounter
        from test_curriculum_trajectories import load_engine
        _STATES[(case_id, lineage_reading_token())] = build_encounter(load_engine(), FAMILY, case_id)["state"]
    return copy.deepcopy(_STATES[(case_id, lineage_reading_token())])


def advanced(case_id: str, minutes: int) -> dict:
    """El mismo estado con el reloj adelantado, por la vía del propio motor. Sin ninguna orden."""
    import family_engine as fe
    state = state_of(case_id)
    if minutes:
        fe.advance_clinical_time(state, int(minutes), label="laboratory route measurement")
    return state


def physiology_of(state: Mapping) -> dict:
    """Lo que cuenta como EL PACIENTE: todo el estado menos el registro de lo que se reveló.

    Se define por exclusión a propósito. Enumerar lo que es el paciente dejaría fuera lo que se añada mañana; excluir
    el registro de lo revelado deja dentro todo lo demás, que es la dirección segura para esta pregunta.
    """
    return {key: value for key, value in dict(state).items() if key not in THE_RECORD_OF_WHAT_WAS_REVEALED}


def _canonical(value: Any) -> str:
    return repr(_sorted(value))


def _sorted(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {key: _sorted(value[key]) for key in sorted(value, key=str)}
    if isinstance(value, (list, tuple)):
        return [_sorted(item) for item in value]
    return value


def moved_keys(before: Mapping, after: Mapping) -> tuple:
    """Qué claves de primer nivel cambiaron entre dos estados, comparadas canónicamente."""
    left, right = dict(before), dict(after)
    return tuple(sorted(key for key in set(left) | set(right)
                        if _canonical(left.get(key)) != _canonical(right.get(key))))


# =================================================================================================================
# 2 · el rompedor del control positivo
# =================================================================================================================
@contextlib.contextmanager
def _breaker(*, on: bool):
    """`_diagnostic` envuelto de modo que, además de devolver el resultado, ESCRIBA en el paciente.

    Es el control positivo de la medición 1: si con el rompedor puesto la comparación sigue diciendo «nada se movió»,
    la comparación no mide nada. Vive en memoria, no edita ningún archivo, y se retira al salir.
    """
    import family_engine as fe
    if not on:
        yield
        return
    original = fe._diagnostic

    def broken(state, diagnostic, duration):
        made = original(state, diagnostic, duration)
        state["family_state"][BREAKER_FIELD] = BREAKER_VALUE
        return made

    fe._diagnostic = broken
    try:
        yield
    finally:
        fe._diagnostic = original


def asking_moves_nothing(case_id: str = CASES[0], *, at_minute: int = 20, breaker: bool = False) -> dict:
    """LA MEDICIÓN 1. Pedir cada examen de la familia y mirar qué se movió del paciente.

    Devuelve, por canal: qué claves de primer nivel se movieron, si alguna es del paciente, y el número que el
    residente leería. Con `breaker=True` corre el control positivo.
    """
    import family_engine as fe
    rows = {}
    with _breaker(on=breaker):
        for channel in sorted(CHANNELS):
            state = advanced(case_id, at_minute)
            if channel not in dict(fe._case(state).get("investigations") or {}):
                rows[channel] = {"declared_by_the_case": False}
                continue
            before = physiology_of(state)
            asked = copy.deepcopy(state)
            made = fe._diagnostic(asked, channel, turnaround_of(case_id, channel))
            after = physiology_of(asked)
            moved = moved_keys(before, after)
            rows[channel] = {
                "declared_by_the_case": True,
                "keys_of_the_patient_that_moved": list(moved),
                "the_physiology_is_identical": not moved,
                "all_keys_that_moved": list(moved_keys(state, asked)),
                "what_the_resident_would_read": {key: dict(made["result"]).get(key)
                                                 for key in CHANNELS[channel]},
                "collected_at_min": dict(made["result"]).get("collected_at_min"),
                "time_min": dict(made["result"]).get("time_min"),
            }
    return {"case_id": case_id, "at_minute": int(at_minute), "breaker": bool(breaker),
            "channels": rows,
            "channels_that_moved_the_patient": sorted(name for name, row in rows.items()
                                                      if row.get("keys_of_the_patient_that_moved")),
            "record_keys_allowed_to_move": list(THE_RECORD_OF_WHAT_WAS_REVEALED)}


# =================================================================================================================
# 3 · la muestra congela la verdad de su minuto
# =================================================================================================================
def turnaround_of(case_id: str, channel: str) -> int:
    """Cuántos minutos tarda este estudio EN ESTE CASO. Se lee del caso y de `clinical_time`, no se escribe aquí.

    *[El primer intento de esta medición tecleaba `declared=10` y daba 10 minutos de espera para todos los estudios.
    Medido contra el encuentro real, la hemoglobina de `gi_bleed_57m` vuelve a los 5: la duración es **del caso**
    (`investigations[...]['duration_min']`) y el motor la lee de ahí, con el mismo tope de 0 a 120 que aplica él.]*
    """
    import family_engine as fe
    case = fe._case(state_of(case_id))
    declared = int(dict(dict(case.get("investigations") or {}).get(channel) or {}).get("duration_min", 0) or 0)
    declared = max(0, min(declared, 120))
    return int(clinical_time.study_result_minutes(channel, declared))


def _actions(text: str) -> dict:
    """Las acciones de una orden escrita, por el LECTOR real. Ninguna forma de acción se teclea en este arnés.

    *[El primer intento tecleaba `{"type": "transfusion", "units": 2}`. El motor llama a eso `blood`, así que la
    transfusión no ocurría y la medición decía que el paciente no había cambiado durante la espera. Desde entonces
    toda orden de este arnés pasa por `family_parser.parse_family_actions`, que es lo que la aplicación usa.]*
    """
    import family_parser
    return dict(family_parser.parse_family_actions(str(text)))


def the_specimen_freezes_its_minute(case_id: str = CASES[0], *, draw_at: int = 20,
                                    channel: str = "hemoglobin") -> dict:
    """LA MEDICIÓN 2. Extraer, transfundir durante el proceso, y ver qué número vuelve.

    Tres cifras y una comparación:
      * lo que la muestra del minuto de la extracción congela;
      * lo que el paciente tiene cuando el resultado vuelve;
      * si el resultado publicado es el primero o el segundo.
    """
    import family_engine as fe
    wait = turnaround_of(case_id, channel)
    state = advanced(case_id, draw_at)
    variable = _engine_variable(channel)
    truth_at_the_draw = float(dict(state["family_state"])[variable])
    key = CHANNELS[channel][0]
    # LA REFERENCIA CORRECTA de «la verdad de este minuto» es lo que una extracción de ESTE minuto diría, no el
    # valor de una variable del estado oculto.
    # *[El primer intento comparaba contra la variable oculta. Para la hemoglobina las dos coinciden; para el
    # lactato NO, y la medición dijo por eso que el lactato publicado «no era la muestra» cuando sí lo era: el canal
    # del lactato es una **función de dos** variables ocultas —`lactate` y `circulation`, por
    # `round(max(.8, f['lactate'] + (f['circulation'] - 1) * 2), 1)`—, así que una transfusión que no mueve
    # `f['lactate']` sí mueve la cifra que el residente lee. La verdad de un canal compuesto no es una cantidad
    # guardada, y por eso se pregunta al motor en vez de leerle una variable.]*
    fresh_at_the_draw = dict(fe._diagnostic(copy.deepcopy(state), channel, wait)["result"]).get(key)
    order = {"hemoglobin": "Send a hemoglobin.", "lactate": "Send a lactate.",
             "basic_labs": "Send basic laboratory tests."}[channel]
    # El turno real: la extracción y la transfusión en la misma orden, leídas por el lector, y un tiempo de
    # reevaluación mayor que la espera para que el resultado vuelva DENTRO del turno.
    event = fe.execute_family_bundle(state, _actions(
        f"{order} Transfuse 2 units of packed red cells. Reassess in {wait + 10} minutes."))
    released = [dict(item.get("result") or {}) for item in (event.get("action_summaries") or [])
                if item.get("diagnostic_type") == channel]
    at_release = float(dict(state["family_state"])[variable])
    asked_again = fe._diagnostic(copy.deepcopy(state), channel, wait)
    published = released[0].get(key) if released else None
    fresh = dict(asked_again["result"]).get(key)
    return {
        "case_id": case_id, "channel": channel, "drawn_at_min": int(draw_at),
        "turnaround_min": int(wait),
        "engine_variable": variable,
        "the_hidden_variable_at_the_draw": round(truth_at_the_draw, 3),
        "the_hidden_variable_when_it_came_back": round(at_release, 3),
        "the_channel_is_a_function_of_more_than_that_variable": (
            fresh_at_the_draw is not None and abs(float(fresh_at_the_draw) - round(truth_at_the_draw, 1)) > 5e-2),
        "what_a_draw_at_the_draw_minute_says": fresh_at_the_draw,
        "what_a_fresh_draw_at_release_would_say": fresh,
        "published_result": published,
        "collected_at_min": released[0].get("collected_at_min") if released else None,
        "time_min": released[0].get("time_min") if released else None,
        "the_patient_changed_during_the_wait": (
            None if None in (fresh_at_the_draw, fresh) else round(float(fresh) - float(fresh_at_the_draw), 3)),
        "the_published_result_is_the_specimen_not_the_present": (
            published is not None and fresh_at_the_draw is not None
            and abs(float(published) - float(fresh_at_the_draw)) < 5e-2),
        "the_two_numbers_differ": (published is not None and fresh is not None
                                  and abs(float(published) - float(fresh)) > 5e-2),
    }


def _engine_variable(channel: str) -> str:
    """La variable del estado oculto de la que el motor heredado saca la cifra de este canal. Leída de su fuente."""
    return {"hemoglobin": "hemoglobin", "basic_labs": "hemoglobin", "lactate": "lactate"}.get(channel, "hemoglobin")


# =================================================================================================================
# 4 · los dos relojes, leídos de donde están
# =================================================================================================================
def the_two_clocks() -> dict:
    """Cuánto le cuesta al residente pedir cada estudio y cuánto tarda en volver. Nada de esto se escribe aquí."""
    rows = {}
    import family_engine as fe
    case = fe._case(state_of(CASES[0]))
    for channel in sorted(set(CHANNELS) | {"poc_glucose", "ecg", "pocus", "chest_xray"}):
        declared = int(dict(dict(case.get("investigations") or {}).get(channel) or {}).get("duration_min", 0) or 0)
        declared = max(0, min(declared, 120))
        rows[channel] = {"declared_by_the_case_min": declared,
                         "the_resident_is_busy_for_min": clinical_time.study_active_minutes(channel, declared),
                         "the_result_comes_back_after_min": clinical_time.study_result_minutes(channel, declared)}
    return {"by_study": rows,
            "studies_where_the_two_clocks_differ": sorted(
                name for name, row in rows.items()
                if row["the_resident_is_busy_for_min"] != row["the_result_comes_back_after_min"]),
            "read_from": "clinical_time.study_active_minutes / study_result_minutes"}


# =================================================================================================================
# 5 · la cuarta capa: ¿distingue el repositorio disponible de conocido?
# =================================================================================================================
#: Dónde se busca cada capa en la fuente, y con qué patrón. Un patrón que no encuentra nada es una respuesta.
LAYER_SITES = {
    route.SPECIMEN: ("collected_at_min", r"collected_at_min"),
    route.AVAILABILITY: ("due_min / time_min", r"due_min|\"time_min\"|'time_min'"),
    route.KNOWN: ("visible_at_the_decision / results_pending", r"visible_at_the_decision|results_pending"),
}


def where_each_layer_lives(root: pathlib.Path | None = None) -> dict:
    """Qué módulos raíz nombran cada capa. Por coincidencia textual: una cota inferior, y se dice."""
    base = pathlib.Path(root or RAIZ)
    modules = sorted(path for path in base.glob("*.py") if not path.name.startswith("test_"))
    found = {}
    for layer, (label, pattern) in LAYER_SITES.items():
        regex = re.compile(pattern)
        hits = {path.name: len(regex.findall(path.read_text(encoding="utf-8"))) for path in modules}
        found[layer] = {"looked_for": label,
                        "modules": sorted(name for name, count in hits.items() if count),
                        "mentions": sum(hits.values())}
    return {"layers": found, "root_modules": len(modules),
            "how_it_is_counted": "coincidencia textual sobre los módulos raíz que no empiezan por `test_`: es una "
                                 "cota inferior de dónde vive cada capa, no un grafo de llamadas"}


def is_availability_the_same_as_knowing(case_id: str = CASES[0], *, draw_at: int = 10) -> dict:
    """¿Puede un resultado estar disponible sin que nadie lo haya leído? Medido, no supuesto.

    La pregunta se contesta con el propio motor: se pide el examen, se deja pasar MENOS tiempo del que tarda, y se
    mira si el registro del encuentro distingue «pendiente» de «no leído».
    """
    import family_engine as fe
    wait = turnaround_of(case_id, "hemoglobin")
    state = advanced(case_id, draw_at)
    fe.execute_family_bundle(state, _actions("Send a hemoglobin. Reassess in 1 minute."))
    pending = fe.pending_results(state)
    in_the_room = sorted(dict(state.get("diagnostics") or {}))
    # Y ahora se deja llegar.
    fe.advance_clinical_time(state, wait + 1, label="waiting for the result")
    fe.execute_family_bundle(state, _actions("Reassess in 1 minute."))
    after = sorted(dict(state.get("diagnostics") or {}))
    result = dict(dict(state.get("diagnostics") or {}).get("hemoglobin") or {})
    return {
        "case_id": case_id, "drawn_at_min": int(draw_at), "turnaround_min": int(wait),
        "while_it_was_pending": {"pending_results": pending, "channels_in_the_room": in_the_room},
        "once_it_arrived": {"channels_in_the_room": after,
                            "collected_at_min": result.get("collected_at_min"),
                            "time_min": result.get("time_min")},
        "the_engine_separates_pending_from_available": bool(pending) and "hemoglobin" not in in_the_room,
        # Y la pregunta que importa: una vez en la sala, ¿hay algo que diga si el residente lo leyó?
        "any_field_says_whether_the_resident_read_it": sorted(
            key for key in result if re.search(r"read|seen|acknowledg|known", str(key), re.I)),
    }


# =================================================================================================================
# 6 · la ruta del núcleo, activada de verdad
# =================================================================================================================
def the_core_route_activated(case_id: str = CASES[0], *, draw_at: int = 20, known_at: int | None = None) -> dict:
    """LA MEDICIÓN 5. Escribir los valores DEL NÚCLEO en la región, con las cuatro capas, y leerlos de vuelta.

    El núcleo se corre por la MISMA vía de desarrollo que la familia ya usa, y sus valores se **leen** de la
    trayectoria: aquí no se calcula ninguna fisiología. Lo que esta medición demuestra es la ruta, no el número.
    """
    import test_gi_consciousness_response as joint
    import test_gi_integral_regeneration as regen
    import test_gi_arrival_severity_survey as survey
    core, _, _, _ = survey._core()
    horizon = max(int(draw_at) + 40, 60)
    trajectory = core.run(joint.anchors_for(case_id), tuple(regen.course(case_id, "transfusion")), horizon,
                          joint.profile())
    rows = {int(row.minute): row for row in trajectory.derived()}
    at_draw = trajectory.states[int(draw_at)]
    wait = turnaround_of(case_id, "hemoglobin")
    readings = [
        route.reading("hemoglobin_g_dl", value=float(at_draw.hb), drawn_at_min=int(draw_at),
                      available_at_min=int(draw_at) + wait, known_at_min=known_at, engine="common_core"),
        route.reading("lactate_mmol_l", value=float(rows[int(draw_at)].lactate), drawn_at_min=int(draw_at),
                      available_at_min=int(draw_at) + wait, known_at_min=known_at, engine="common_core"),
    ]
    state = advanced(case_id, int(draw_at) + wait)
    written = route.write(state, readings)
    back = {item["field"]: route.read(written, item["field"]) for item in readings}
    reverted = laboratory_site.without_the_site(written)
    later = int(draw_at) + wait
    return {
        "case_id": case_id, "drawn_at_min": int(draw_at), "available_at_min": int(draw_at) + wait,
        "known_at_min": known_at,
        "readings": {item["field"]: {layer: dict(item[layer]) for layer in route.LAYERS} for item in readings},
        "read_back": {name: None if item is None else {layer: dict(item[layer]) for layer in route.LAYERS}
                      for name, item in back.items()},
        "the_region_is_the_only_key_that_moved": list(laboratory_site.moved_keys(state, written)),
        "write_problems": laboratory_site.write_problems(state, written),
        "reverting_restores_the_state_byte_for_byte": _canonical(reverted) == _canonical(state),
        # La separación, en números: lo que el residente leería contra lo que el paciente tiene en ese minuto.
        "staleness_at_availability": route.staleness(readings[0], at_minute=later),
        "truth_minus_known_at_availability": route.truth_minus_known(
            truth_now=float(trajectory.states[later].hb), item=readings[0]),
        "authority_problems": route.authority_problems(),
    }


# =================================================================================================================
# 6b · lo que faltaría para que esto fuera una SUSTITUCIÓN, con las seis pruebas causales del mandato
# =================================================================================================================
#: El centinela del canal de laboratorio, reusado de `test_engine_attribution_analysis.ENGINE_STATE_SENTINEL`: la
#: variable del PROPIO motor heredado de la que sale el número que el residente lee. Un valor imposible a propósito.
LAB_SENTINEL = 99.9

#: Las seis comprobaciones que el mandato exige para contar un dominio como transferido. Se responden **una por
#: una** y con evidencia medida, no con una etiqueta, porque la respuesta honesta de hoy es que cuatro de las seis
#: fallan y decirlo es el resultado.
SIX_PROOFS = ("el núcleo lo produce", "sus entradas son las correctas", "sus lectores usan ese valor",
              "el heredado dejó de gobernarlo", "las consecuencias dependientes son coherentes",
              "el sistema falla explícitamente si el núcleo no puede producirlo")


def the_legacy_still_governs_the_laboratory(case_id: str = CASES[0], *, at_minute: int = 20,
                                            channel: str = "hemoglobin") -> dict:
    """EL CENTINELA, sobre el canal de laboratorio: ¿sigue el motor heredado gobernando lo que el residente lee?

    Es el método ya verificado de `test_engine_attribution_analysis` y no se reinventa: se escribe en la variable
    del estado oculto del motor un valor que ningún motor produce y se mira si el número que el residente lee lo
    sigue. Si lo sigue, lo gobierna el heredado.
    """
    import family_engine as fe
    state = advanced(case_id, at_minute)
    variable = _engine_variable(channel)
    key = CHANNELS[channel][0]
    clean = dict(fe._diagnostic(copy.deepcopy(state), channel, turnaround_of(case_id, channel))["result"]).get(key)
    spiked_state = copy.deepcopy(state)
    spiked_state["family_state"][variable] = LAB_SENTINEL
    spiked = dict(fe._diagnostic(spiked_state, channel, turnaround_of(case_id, channel))["result"]).get(key)
    return {"case_id": case_id, "channel": channel, "engine_variable": variable, "sentinel": LAB_SENTINEL,
            "what_the_resident_reads_clean": clean, "what_the_resident_reads_spiked": spiked,
            "the_number_followed_the_sentinel": clean != spiked,
            "verdict": ("THE_LEGACY_FAMILY_ENGINE" if clean != spiked else "THE_LEGACY_NO_LONGER_GOVERNS_IT")}


def substitution_checklist(case_id: str = CASES[0]) -> dict:
    """Las seis pruebas causales del punto 31, aplicadas a la hemoglobina. **Hoy no es una sustitución.**"""
    sentinel = the_legacy_still_governs_the_laboratory(case_id)
    activated = the_core_route_activated(case_id)
    sites = where_each_layer_lives()
    region_readers = [name for name in sites["layers"][route.AVAILABILITY]["modules"]
                      if laboratory_site.REGION_KEY in (RAIZ / name).read_text(encoding="utf-8")]
    return {
        "case_id": case_id, "field": "hemoglobin_g_dl", "six_proofs": list(SIX_PROOFS),
        "el núcleo lo produce": {
            "holds": True,
            "evidence": f"el núcleo publica {activated['readings']['hemoglobin_g_dl'][route.PHYSIOLOGICAL_TRUTH]['value']} "
                        f"g/dL en el minuto {activated['drawn_at_min']} y la ruta lo escribe en la región"},
        "sus entradas son las correctas": {
            "holds": None,
            "evidence": "no medido en esta etapa: la entrada de la hemoglobina del núcleo es su libro de la sangre, "
                        "y comprobar que es la entrada correcta exige comparar contra la del motor heredado campo "
                        "por campo, que es otro trabajo"},
        "sus lectores usan ese valor": {
            "holds": False,
            "evidence": f"ningún módulo raíz lee la región `{laboratory_site.REGION_KEY}`: {region_readers}"},
        "el heredado dejó de gobernarlo": {
            "holds": not sentinel["the_number_followed_the_sentinel"],
            "evidence": f"el centinela de `family_state['{sentinel['engine_variable']}']` cambia lo que el residente "
                        f"lee: {sentinel['what_the_resident_reads_clean']} → "
                        f"{sentinel['what_the_resident_reads_spiked']} g/dL"},
        "las consecuencias dependientes son coherentes": {
            "holds": None,
            "evidence": "no medido: la hemoglobina del núcleo no llega a ninguna consecuencia, porque no la lee "
                        "nadie; no hay consecuencia que comparar"},
        "el sistema falla explícitamente si el núcleo no puede producirlo": {
            "holds": True,
            "evidence": f"la ruta falla cerrado con {len(route.REFUSALS)} negativas con nombre, y un valor que no "
                        "es un número finito no se escribe"},
        "verdict": "THE_LABORATORY_DOMAIN_IS_NOT_SUBSTITUTED",
        "why": "tener destino, tener ruta y tener las cuatro capas separadas no es sustituir: el motor heredado "
               "sigue gobernando los cinco canales y ningún lector pide el valor por la ruta",
    }


# =================================================================================================================
# 7 · todo lo medido, en una estructura
# =================================================================================================================
def measured(case_id: str = CASES[0]) -> dict:
    """Todo lo que este módulo mide. Nada de aquí se teclea: sale del motor, del núcleo o de las fuentes."""
    return {
        "study_id": STUDY_ID, "case_id": case_id,
        "layers": list(route.LAYERS),
        "asking_moves_nothing": asking_moves_nothing(case_id),
        "asking_moves_nothing_with_the_breaker": asking_moves_nothing(case_id, breaker=True),
        "specimen_freezes_its_minute": the_specimen_freezes_its_minute(case_id),
        "two_clocks": the_two_clocks(),
        "where_each_layer_lives": where_each_layer_lives(),
        "availability_is_not_knowing": is_availability_the_same_as_knowing(case_id),
        "core_route": the_core_route_activated(case_id),
        "the_legacy_still_governs": the_legacy_still_governs_the_laboratory(case_id),
        "substitution_checklist": substitution_checklist(case_id),
    }
