"""P16-DEG (`TD-2851`): el MODO DEGRADADO de la capa de sustitucion, medido con los rompedores que ya existen.

QUE PREGUNTA CONTESTA
=====================
`docs/PHASE16_ENGINE_ATTRIBUTION.md` §4.2 midio que la capa de sustitucion efectiva de la presion de GI **no tiene
modo degradado** y que sus dos modos de fallo son **silenciosos**:

* **(a) la autoridad se detiene**: la capa deja de conceder el dominio y el motor heredado vuelve a gobernarlo, sin
  que nada lo diga;
* **(b) el nucleo calla**: la capa sigue rechazando la escritura heredada y el campo se **congela** en el valor de la
  llegada, que se lee como un paciente estable.

Esta capa mide si los tres estados --gobierna, se detuvo, no produjo valor-- estan ahora **declarados** en la
procedencia del turno, y lo mide con los **mismos rompedores** de `test_engine_attribution_analysis`: el centinela de
`pulse_present` (que detiene la autoridad), el nucleo mudo (`AuthoritySite.minute` devuelve `None`) y el recorrido
limpio como control. No se escribe ningun rompedor nuevo.

QUE **NO** HACE, Y ES TAN IMPORTANTE
====================================
No decide que debe PASAR cuando la autoridad se detiene o el nucleo calla: si el encuentro se detiene, si el
residente ve un aviso o si hay retroceso declarado al motor heredado es **decision docente** y sigue abierta. No
cambia lo que ve el residente --ni una etiqueta nueva en pantalla--, no amplia ninguna autoridad, no elige ninguna
magnitud, constante ni regla clinica, y no toca `clinical_core/`, el lector, `family_engine.py` ni ningun registro
sellado. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. **Ninguna persona docente ha revisado nada de esto y no
es una validacion clinica ni educativa.** Es solo lectura: abre encuentros reales, los avanza y mide.
"""
from __future__ import annotations

import pathlib
from typing import Any, Mapping

import physiology_view as pv
import substitution_site as sub
import test_engine_attribution_analysis as att

RAIZ = pathlib.Path(__file__).resolve().parent

#: Los dos casos y los tres campos del dominio transferido vivo. Se REUSAN, no se vuelven a escribir.
CASES = att.CASES
DOMAIN = att.DOMAIN

#: El recorrido de diez turnos de la etapa anterior, reusado tal cual: es el que ya midio los dos modos de fallo.
SCRIPT = att.SCRIPT

#: El recorrido corto en el que la autoridad **goberna primero y se detiene despues**. No es un rompedor nuevo: es la
#: configuracion que `TD-2852` ya midio --el estado aprobado de esta pagina es el de la concesion de PRESION, de modo
#: que una orden de norepinefrina es una accion no soportada y detiene la autoridad--. Hace falta porque el centinela
#: de `pulse_present` detiene la autoridad en el PRIMER turno, y entonces el encuentro nunca tuvo un minuto gobernado:
#: sin este recorrido no se puede medir la frase «el nucleo dejo de gobernar en el minuto N».
STOP_SCRIPT = (("question", None), ("norepinephrine", att.NOREPINEPHRINE), ("wait10", "Reassess in 10 minutes."))

# -- los brazos, nombrados por su CONFIGURACION y nunca por su resultado ------------------------------------------
HEALTHY = "THE_AUTHORITY_IS_HEALTHY"
AUTHORITY_STOPS_AT_THE_FIRST_TURN = "THE_AUTHORITY_STOPS_AT_THE_FIRST_TURN_PULSE_SENTINEL"
AUTHORITY_STOPS_AFTER_GOVERNING = "THE_AUTHORITY_STOPS_AFTER_GOVERNING_UNSUPPORTED_ORDER"
THE_CORE_IS_MUTE = "THE_CORE_IS_MUTE_AUTHORITY_SITE_MINUTE_RETURNS_NONE"
THE_LAYER_IS_OFF = "THE_SUBSTITUTION_FLAG_IS_NOT_SET"
ARMS = (HEALTHY, AUTHORITY_STOPS_AT_THE_FIRST_TURN, AUTHORITY_STOPS_AFTER_GOVERNING, THE_CORE_IS_MUTE,
        THE_LAYER_IS_OFF)

#: Que estados son ADMISIBLES en cada brazo, y cual tiene que aparecer al menos una vez. Se declara aqui para que la
#: comprobacion sea una sola funcion --la misma que el lector falso tiene que reventar-- y no una lista de asertos
#: repartidos: un brazo cuyo estado no sea el suyo sale con su nombre, no con un `False` mudo.
EXPECTED: dict = {
    HEALTHY: {"allowed": (sub.GOVERNING,), "required": (sub.GOVERNING,), "degraded_turns": 0},
    # Medido, no supuesto: el centinela de `pulse_present` detiene la autoridad DENTRO del primer turno, con la capa
    # todavia instalada --la validacion del minuto se refusa, de modo que nadie produce valor para ese minuto-- y a
    # partir del segundo la capa ya no concede el dominio. Los dos estados degradados aparecen en este mismo brazo, y
    # en ese orden. La primera version de esta tabla esperaba solo `STOPPED` y la medicion no lo sostuvo.
    # *[2027-01-01, punto 7: el segundo estado de este brazo ya no es `STOPPED` sino `NEVER_GOVERNED`. No es un
    # nombre nuevo para lo mismo: medido, el centinela detiene la autoridad DENTRO del primer turno, así que ningún
    # minuto quedó gobernado, y ahí el punto 7 manda **no** pausar --pausar congelaría la llegada 45 minutos, que es
    # lo que el mismo punto prohíbe-- sino declarar que el motor heredado calcula el dominio desde el primer minuto.]*
    AUTHORITY_STOPS_AT_THE_FIRST_TURN: {"allowed": (sub.NO_CORE_VALUE, sub.NEVER_GOVERNED),
                                        "required": (sub.NO_CORE_VALUE, sub.NEVER_GOVERNED),
                                        "degraded_turns": None},
    # Y medido tambien: cuando la autoridad se detiene DESPUES de gobernar --la orden que esta configuracion no
    # soporta-- el encuentro **no continua** (`TD-2852`), de modo que no hay ningun turno posterior que pueda declarar
    # `STOPPED`. El brazo se conserva porque eso es el resultado: el estado «se detuvo despues de gobernar» no es
    # alcanzable por la pagina en esta configuracion, y se dice en vez de fabricarse.
    AUTHORITY_STOPS_AFTER_GOVERNING: {"allowed": (sub.GOVERNING,), "required": (sub.GOVERNING,),
                                      "degraded_turns": 0},
    THE_CORE_IS_MUTE: {"allowed": (sub.NO_CORE_VALUE, sub.NO_MINUTE_DUE), "required": (sub.NO_CORE_VALUE,),
                       "degraded_turns": None},
    THE_LAYER_IS_OFF: {"allowed": (None,), "required": (None,), "degraded_turns": 0},
}

#: Lo que un residente no puede leer nunca en la pantalla por culpa de esta etapa. El estado va en el registro, y que
#: la pantalla no lo nombre no se promete: se mide sobre todo lo que el arnes de la pagina puede leer.
SCREEN_MUST_NOT_NAME = ("governance_state", "DEGRADED", "degraded", "NO_CORE_VALUE", "GOVERNS_THE_TRANSFERRED",
                        "AUTHORITY_STOPPED", "substitution", "PRODUCED_THIS_VALUE", "NO_ENGINE_PRODUCED")

#: Lo que la vista de procedencia tiene que contestar de un campo del dominio en cada estado. `None` = «la vista no
#: cambia su respuesta en este estado», que es el caso de los estados no degradados.
VIEW_VERDICT_BY_STATE: dict = {
    # *[2027-01-01, punto 7: la vista ya no describe el número que el campo traía; lo **declara no disponible** y
    # dice que es un fallo técnico del modelo. Se lee de la propia vista en vez de escribirse aquí, para que no haya
    # dos copias del literal que se puedan separar.]*
    sub.NO_CORE_VALUE: pv.PRODUCED_BY_NO_ENGINE,
}


# =================================================================================================================
# 1 · los cinco brazos, con los rompedores que ya existen
# =================================================================================================================
def the_declared_states(monkeypatch: Any, store: Any, *, case: str = CASES[0]) -> dict:
    """Los cinco brazos del modo degradado, turno a turno, con el estado que la capa DECLARA en cada uno.

    El brazo sano se toma de `att.clean_run`, que se memoiza por (caso, modo, guion) con la lectura del linaje dentro
    del subindice: en una misma sesion de pruebas no se vuelve a abrir. Los otros cuatro son un encuentro cada uno.
    """
    base = pathlib.Path(store)
    runs = {
        HEALTHY: att.clean_run(monkeypatch, base / "limpio", case=case, script=SCRIPT),
        AUTHORITY_STOPS_AT_THE_FIRST_TURN: att.walk(monkeypatch, base / "pulso", case=case, mode="substitute",
                                                    spike_field="pulse_present", script=SCRIPT),
        AUTHORITY_STOPS_AFTER_GOVERNING: att.walk(monkeypatch, base / "detenida", case=case, mode="substitute",
                                                  script=STOP_SCRIPT),
        THE_CORE_IS_MUTE: att.walk(monkeypatch, base / "mudo", case=case, mode="substitute", core_is_mute=True,
                                   script=SCRIPT),
        THE_LAYER_IS_OFF: att.walk(monkeypatch, base / "sin-capa", case=case, mode=None, script=SCRIPT),
    }
    return {"case": case, "arms": {name: _arm(name, run) for name, run in runs.items()},
            "what_each_arm_breaks": {
                HEALTHY: "nada: es el control",
                AUTHORITY_STOPS_AT_THE_FIRST_TURN: ("el centinela de `pulse_present`, que la autoridad LEE: la "
                                                    "validacion del minuto la detiene"),
                AUTHORITY_STOPS_AFTER_GOVERNING: ("ningun rompedor: una orden que esta configuracion no soporta "
                                                  "(`TD-2852`), despues de que la autoridad ya goberno un minuto"),
                THE_CORE_IS_MUTE: "`AuthoritySite.minute` devuelve `None`: el nucleo no produce valor",
                THE_LAYER_IS_OFF: "nada: la bandera de la capa no nombra ningun modo"}}


def _arm(name: str, run: Mapping) -> dict:
    """Un brazo: su forma, sus turnos con el estado declarado, y lo que la procedencia contesta de cada campo."""
    rows = [dict(turn) for turn in run["turns"]]
    arrival, turns = rows[0], rows[1:]                               # el arribo no es un turno de la capa
    return {
        "arm": name,
        "domain_at_the_arrival": {field: arrival["observable"].get(field) for field in DOMAIN},
        "configuration": run["arm"],
        "halted": run["halted"],
        "halt_reason": run["halt_reason"],
        "committed": list(run["committed"]),
        "broke_at": (run["broke"] or {}).get("step"),
        "legacy_writes_refused_total": att.refusals(run),
        "turns": [{"step": turn["step"], "minute": turn["minute"],
                   "state": turn.get("governance_state"), "degraded": turn.get("degraded"),
                   "owned": turn.get("owned"), "governed_until": turn.get("governed_until"),
                   "legacy_writes_refused": turn.get("legacy_writes_refused"),
                   "fields_no_engine_produced": tuple(turn.get("fields_no_engine_produced") or ()),
                   "view_verdict": dict(turn.get("view_verdict") or {}),
                   "domain": {field: turn["observable"].get(field) for field in DOMAIN},
                   "why": str(turn.get("governance_why") or "")} for turn in turns],
        "states": tuple(turn.get("governance_state") for turn in turns),
        "degraded_turns": sum(1 for turn in turns if turn.get("degraded") is True),
        "how_many_turns": len(turns),
        # El estado viaja en el REGISTRO y no en la pantalla: se mide sobre todo lo que un residente puede leer.
        "the_screen_names_no_state": not any(
            str(state) in run["screen"] for state in sub.GOVERNANCE_STATES if state),
        "the_screen_names_no_word_of_this_layer": not any(
            word in run["screen"] for word in SCREEN_MUST_NOT_NAME),
    }


# =================================================================================================================
# 2 · la comprobacion, UNA sola funcion: la misma que el lector falso tiene que reventar
# =================================================================================================================
def problems_of(measured: Mapping) -> list:
    """Toda razon por la que los estados declarados NO son los que cada brazo tiene que declarar. Vacia: lo son.

    Es una sola funcion a proposito. El control negativo del encargo --«un lector falso que siempre diga gobierna
    tiene que reventar tu prueba»-- se hace pasando por aqui una lectura falsificada: si la comprobacion viviera
    repartida en asertos, el control negativo probaria otra cosa que la prueba.
    """
    problems: list = []
    arms = dict(measured.get("arms") or {})
    for name in ARMS:
        arm = arms.get(name)
        if not isinstance(arm, Mapping):
            problems.append(f"{name}: el brazo no se midio")
            continue
        rule = EXPECTED[name]
        states = tuple(arm.get("states") or ())
        if not states:
            problems.append(f"{name}: ningun turno")
            continue
        for state in states:
            if state not in rule["allowed"]:
                problems.append(f"{name}: un turno declara {state!r}, que no es de este brazo "
                                f"(admisibles: {rule['allowed']})")
        for needed in rule["required"]:
            if needed not in states:
                problems.append(f"{name}: ningun turno declara {needed!r}, que este brazo tiene que declarar")
        if rule["degraded_turns"] is not None and arm.get("degraded_turns") != rule["degraded_turns"]:
            problems.append(f"{name}: {arm.get('degraded_turns')} turnos degradados y se esperaban "
                            f"{rule['degraded_turns']}")
        if rule["degraded_turns"] is None and not arm.get("degraded_turns"):
            problems.append(f"{name}: ningun turno degradado, y este brazo es uno de los dos modos de fallo")
        problems.extend(_view_problems(name, arm))
        problems.extend(_reason_problems(name, arm))
    return problems


def _view_problems(name: str, arm: Mapping) -> list:
    """Que la PROCEDENCIA conteste lo que el estado dice, campo por campo. Un estado sin su veredicto es un silencio."""
    problems: list = []
    for turn in arm.get("turns") or ():
        expected = VIEW_VERDICT_BY_STATE.get(turn.get("state"))
        if expected is None:
            continue
        for field in DOMAIN:
            if field not in turn["fields_no_engine_produced"]:
                continue
            if turn["view_verdict"].get(field) != expected:
                problems.append(f"{name}/{turn['step']}: la procedencia de {field!r} dice "
                                f"{turn['view_verdict'].get(field)!r} y el turno declara {turn['state']!r}")
    return problems


def _reason_problems(name: str, arm: Mapping) -> list:
    """Que cada estado degradado NOMBRE su razon. Un estado degradado sin razon vuelve a ser un silencio."""
    return [f"{name}/{turn['step']}: estado {turn['state']!r} sin razon"
            for turn in (arm.get("turns") or ())
            if turn.get("degraded") is True and not str(turn.get("why") or "").strip()]


# =================================================================================================================
# 3 · el control negativo del propio instrumento: un lector que siempre dice «gobierna»
# =================================================================================================================
def a_reader_that_always_says_it_governs(measured: Mapping) -> dict:
    """La MISMA medicion con un lector falsificado: cada turno declara `GOVERNING` y ninguno esta degradado.

    No es un brazo ni una configuracion: es una falsificacion de la LECTURA sobre la medicion real, para comprobar
    que `problems_of` no se contenta con la respuesta buena. Si `problems_of` la aceptara, la prueba no probaria
    nada: cualquier etiqueta puesta a mano pasaria igual.
    """
    return _falsified(measured, state=sub.GOVERNING, degraded=False)


def a_reader_that_never_says_anything(measured: Mapping) -> dict:
    """La misma medicion con un lector mudo: ningun turno declara estado. Es el silencio de antes de `TD-2851`."""
    return _falsified(measured, state=None, degraded=None)


def _falsified(measured: Mapping, *, state: Any, degraded: Any) -> dict:
    arms = {}
    for name, arm in dict(measured.get("arms") or {}).items():
        turns = [dict(turn, state=state, degraded=degraded, why="") for turn in (arm.get("turns") or ())]
        arms[name] = dict(arm, turns=turns, states=tuple(state for _ in turns),
                          degraded_turns=sum(1 for turn in turns if turn["degraded"] is True))
    return dict(measured, arms=arms)


# =================================================================================================================
# 4 · lo que cada modo de fallo hace de verdad, para que quien decida tenga la evidencia al lado
# =================================================================================================================
def the_two_failure_modes(measured: Mapping) -> dict:
    """Las cifras de los dos modos de fallo, derivadas de la medicion y no copiadas: es lo que la decision docente
    pendiente necesita tener al lado.

    Ninguna de estas cifras decide nada: dicen que pasa hoy con el encuentro en cada modo --quien gobierna el
    dominio, que presion lee el residente al final y si el encuentro sigue-- para que la decision sobre que DEBE
    pasar se tome sobre evidencia y no sobre una descripcion.
    """
    arms = dict(measured["arms"])
    healthy, stops, after, mute = (arms[HEALTHY], arms[AUTHORITY_STOPS_AT_THE_FIRST_TURN],
                                   arms[AUTHORITY_STOPS_AFTER_GOVERNING], arms[THE_CORE_IS_MUTE])
    return {
        "a_the_authority_stops": {
            "halt_reason": stops["halt_reason"],
            "minutes_the_authority_committed": stops["committed"],
            "the_encounter_stopped": stops["broke_at"] is not None,
            "turns_declared_stopped": sum(1 for state in stops["states"] if state == sub.STOPPED),
            "turns_declared_never_governed": sum(1 for state in stops["states"] if state == sub.NEVER_GOVERNED),
            "of_how_many_turns": stops["how_many_turns"],
            "the_domain_the_resident_reads_at_the_end": stops["turns"][-1]["domain"] if stops["turns"] else {},
            "the_same_domain_with_a_healthy_authority": healthy["turns"][-1]["domain"] if healthy["turns"] else {},
            "legacy_writes_refused_total": stops["legacy_writes_refused_total"],
            "with_a_healthy_authority": healthy["legacy_writes_refused_total"],
        },
        "a_stopped_after_governing": {
            "halt_reason": after["halt_reason"],
            "minutes_the_authority_committed": after["committed"],
            "the_encounter_stopped": after["broke_at"] is not None,
            "broke_at": after["broke_at"],
            "states": list(after["states"]),
            "the_minute_it_governed_until": [turn["governed_until"] for turn in after["turns"]],
        },
        "b_the_core_is_mute": {
            "minutes_the_authority_committed": mute["committed"],
            "the_encounter_stopped": mute["broke_at"] is not None,
            "turns_declared_without_a_core_value": sum(1 for state in mute["states"] if state == sub.NO_CORE_VALUE),
            "turns_in_which_no_minute_was_due": sum(1 for state in mute["states"] if state == sub.NO_MINUTE_DUE),
            "of_how_many_turns": mute["how_many_turns"],
            "the_domain_the_resident_reads_at_the_end": mute["turns"][-1]["domain"] if mute["turns"] else {},
            "the_domain_at_the_arrival": mute["domain_at_the_arrival"],
            "the_field_is_frozen": (bool(mute["turns"]) and len(
                {tuple(sorted(turn["domain"].items(), key=lambda item: str(item[0])))
                 for turn in mute["turns"]}) == 1),
            "legacy_writes_refused_total": mute["legacy_writes_refused_total"],
            "with_a_healthy_authority": healthy["legacy_writes_refused_total"],
            "the_fields_no_engine_produced": sorted({field for turn in mute["turns"]
                                                     for field in turn["fields_no_engine_produced"]}),
        },
        "what_is_still_a_faculty_decision": (
            "que DEBE pasar en cada uno de los dos modos: si el encuentro se detiene, si el residente ve un aviso, "
            "si hay un retroceso declarado al motor heredado, y que significa una detencion para un encuentro. "
            "Esta capa declara el estado y lo pone en la procedencia; no elige ninguna de esas tres cosas"),
    }


def the_refusals_are_no_longer_the_same_report_ten_times(measured: Mapping) -> dict:
    """POR QUE el modo (a) era silencioso: el informe del turno se quedaba ATRAS, y ahora no.

    Medido sobre el arbol base, antes de esta etapa: cuando la autoridad se detiene, `resolve` deja de conceder el
    dominio, `authority_turn` devolvia el turno de siempre y `substitution_site.publish` **no corria**, de modo que
    la pagina conservaba el informe del ultimo turno en el que la capa SI estaba instalada. Los diez turnos del brazo
    del centinela leian entonces el mismo informe --el del primero-- y los diez decian que el dominio estaba en
    propiedad: la cifra publicada «las escrituras rechazadas caen de 138 a **60**» es, medida, ese mismo informe de
    un solo turno contado diez veces (10 x 6), no sesenta rechazos repartidos.

    Lo que esta funcion mide es el arbol de HOY: cada turno publica el suyo, de modo que la serie por turno es el
    primer turno con sus rechazos y los demas con cero, el total es el del primer turno, y la propiedad ya no se
    afirma en los turnos en los que la capa no esta.
    """
    arm = dict(measured["arms"])[AUTHORITY_STOPS_AT_THE_FIRST_TURN]
    per_turn = [turn["legacy_writes_refused"] for turn in arm["turns"]]
    owned = [turn["owned"] for turn in arm["turns"]]
    return {
        "legacy_writes_refused_per_turn": per_turn,
        "only_the_first_turn_refused_anything": bool(per_turn) and per_turn[0] and not any(per_turn[1:]),
        "the_total_is_the_first_turns_own_count": arm["legacy_writes_refused_total"] == (per_turn or [None])[0],
        "the_published_figure_was_that_count_times_the_turns": (
            (per_turn or [0])[0] * len(per_turn) if per_turn else None),
        "the_domain_is_owned_only_while_the_layer_is_installed": owned == [True] + [False] * (len(owned) - 1),
        "what_changed_here": ("un turno en el que la capa no se instala porque la autoridad se DETUVO se publica "
                             "ahora, de modo que la procedencia de ese turno es la suya y no la del ultimo turno "
                             "con capa. Con la bandera apagada no se publica nada y la ruta de produccion devuelve "
                             "el objeto de siempre"),
    }


class _HaltedSite:
    """El sitio de autoridad DETENIDO, con lo minimo que la capa le pregunta. No concede nada y no abre nada."""

    halted = True

    def __init__(self, halt_reason: str) -> None:
        self.halt_reason = str(halt_reason)


def the_stop_that_names_the_minute_it_governed_until(measured: Mapping) -> dict:
    """El estado `STOPPED` cuando la autoridad **si** goberno antes: que nombre el minuto, leido del ancla real.

    POR QUE ESTA APARTE, Y QUE ES. El brazo de la pagina no puede llegar aqui --la unica detencion posterior a un
    compromiso termina el encuentro-- asi que la rama se ejercita sobre un estado cuyo ancla de procedencia la
    escribio el **escritor real** (`runtime_authority_session.advance_anchor`, por
    `test_observable_reach_analysis.an_encounter_whose_authority_committed`) con el punto y el minuto que la medicion
    de la pagina dejo. **No es un encuentro** y no pretende serlo: es la evidencia que un compromiso real deja en el
    estado, construida por el mismo codigo que la deja, para comprobar que la capa la lee y nombra el minuto.
    """
    import test_observable_reach_analysis as reach
    healthy = dict(measured["arms"])[HEALTHY]["turns"]
    last = healthy[-1]
    point = {field: value for field, value in last["domain"].items() if isinstance(value, (int, float))}
    state = reach.an_encounter_whose_authority_committed(point, minute=int(last["minute"]))
    store = {"state": state, "site": _HaltedSite("VALIDATION_REFUSED: ['probe']")}
    port = sub.AuthorityPort(site_key="site", site_for=None, derived_map=None, registered_domain=None)
    halted = sub._NoSubstitution(
        sub.Ownership(sub.MODE_OFF, "", (), (), "", "", sub.SITE_HALTED), "probe", store=store, port=port)
    never = sub._NoSubstitution(
        sub.Ownership(sub.MODE_OFF, "", (), (), "", "", sub.SITE_HALTED), "probe",
        store={"state": {"observable": dict(point), "sim_time": int(last["minute"])}}, port=port)
    return {
        "the_point_and_the_minute_come_from_the_measurement": {"point": point, "minute": int(last["minute"])},
        "the_anchor_verifies": reach.the_evidence_verifies(state),
        "with_an_anchor": {"state": halted.governance_state, "governed_until": halted.governed_until,
                           "why": halted.governance_why, "degraded": halted.report()["degraded"]},
        "without_an_anchor": {"state": never.governance_state, "governed_until": never.governed_until,
                              "why": never.governance_why, "degraded": never.report()["degraded"]},
        # *[2027-01-01, punto 7: antes las dos detenciones se distinguian por el MINUTO con el mismo estado. Ahora
        # se distinguen tambien por el estado, que es mas fuerte y es lo que decide si hay pausa: la que goberno
        # conserva su estado (`STOPPED`), la que no goberno no tiene nada que conservar (`NEVER_GOVERNED`).]*
        "the_two_stops_are_told_apart": (halted.governed_until is not None and never.governed_until is None
                                         and halted.governance_state == sub.STOPPED
                                         and never.governance_state == sub.NEVER_GOVERNED
                                         and halted.governance_state != never.governance_state),
        "this_is_not_an_encounter": ("el estado lo construye el escritor real del ancla, no la pagina: mide que la "
                                     "capa LEE la evidencia y nombra el minuto, no que un encuentro llegue ahi"),
    }


class _Spec:
    """El `spec` del dominio que el sitio nombra, con lo unico que la pausa le pregunta: sus campos."""

    def __init__(self, fields: tuple) -> None:
        self.fields, self.live, self.domain_id = tuple(fields), True, "probe_domain"
        self.derived_in_display = ()


def the_pause_preserves_the_domain_it_governed(measured: Mapping) -> dict:
    """*[2027-01-01, punto 7]* Que en `STOPPED` el dominio se CONSERVA y la escritura del heredado se retira.

    POR QUE ESTA APARTE, Y QUE ES. Lo mismo que la funcion de arriba: la pagina no alcanza una detencion posterior a
    un compromiso, porque esa detencion **termina el encuentro** (`TD-3002`). Asi que la pausa se ejercita sobre el
    estado que el escritor real del ancla deja, con un motor heredado de prueba que escribe el dominio DENTRO del
    turno --que es exactamente lo que el motor heredado hace cuando la capa desaparece-- y se mide si al cerrar el
    dominio quedo con el valor conservado o con el que escribio ese motor. **No es un encuentro** y no lo pretende:
    es la unica forma de medir la rama sin fabricar una detencion que la pagina no produce.

    El brazo `never` es el control: la autoridad no goberno ningun minuto, de modo que NO hay que pausar nada y el
    valor que escribio el motor heredado tiene que quedarse. Sin ese brazo la prueba no distinguiria «pausa» de
    «revierte siempre», que es lo que el punto 7 separa.
    """
    import test_observable_reach_analysis as reach
    healthy = dict(measured["arms"])[HEALTHY]["turns"]
    last = healthy[-1]
    point = {field: value for field, value in last["domain"].items() if isinstance(value, (int, float))}
    fields = tuple(sorted(point))
    port = sub.AuthorityPort(site_key="site", site_for=None, derived_map=None,
                             registered_domain=lambda domain: _Spec(fields))
    out: dict = {"the_point_comes_from_the_measurement": dict(point), "fields": list(fields)}
    for name, state in (("governed_then_stopped",
                         reach.an_encounter_whose_authority_committed(point, minute=int(last["minute"]))),
                        ("never_governed",
                         {"observable": dict(point), "sim_time": int(last["minute"])})):
        store = {"state": state, "site": _HaltedSite("VALIDATION_REFUSED: ['probe']")}
        turn = sub._NoSubstitution(
            sub.Ownership(sub.MODE_OFF, "", (), (), "", "", sub.SITE_HALTED), "probe", store=store, port=port)
        with turn:
            # el motor heredado, escribiendo el dominio dentro del turno: +16 sobre cada campo, como hace de verdad
            for field in fields:
                store["state"]["observable"][field] = point[field] + 16
        report = turn.report()
        out[name] = {
            "state": turn.governance_state,
            "domain_at_close": {field: store["state"]["observable"][field] for field in fields},
            "it_is_what_the_authority_governed": all(
                store["state"]["observable"][field] == point[field] for field in fields),
            "it_is_what_the_legacy_engine_wrote": all(
                store["state"]["observable"][field] == point[field] + 16 for field in fields),
            "paused_fields": report["paused_fields"],
            "legacy_writes_undone": report["legacy_writes_undone"],
            "this_is": report["this_is"],
            "why": turn.governance_why,
        }
    out["the_pause_applies_only_where_the_authority_governed"] = bool(
        out["governed_then_stopped"]["it_is_what_the_authority_governed"]
        and out["never_governed"]["it_is_what_the_legacy_engine_wrote"])
    out["and_it_is_never_called_a_clinical_finding"] = all(
        out[name]["this_is"] == sub.A_TECHNICAL_FAILURE_OF_THE_MODEL
        for name in ("governed_then_stopped", "never_governed"))
    return out


# =================================================================================================================
# 5 · las dos direcciones de la ruta de produccion, que esta etapa no puede cambiar
# =================================================================================================================
def the_production_path_is_untouched() -> dict:
    """Que con la bandera apagada `authority_turn` sigue devolviendo el objeto de siempre y no publica nada.

    Es la otra direccion del control: esta etapa publica la procedencia de un turno degradado, y eso no puede
    convertirse en una escritura por turno en produccion. Se mide sobre un almacen de juguete, sin abrir ninguna
    pagina: `resolve` corta en la bandera antes de tocar nada.
    """
    import runtime_authority as ra
    state: dict = {"observable": {"sbp": 100}, "sim_time": 0}
    off: dict = {"state": state}
    turn = ra.authority_turn(off, route="probe")
    no_substitution = sub.begin(off, route="probe")
    return {
        "authority_turn_is_not_wrapped": not isinstance(turn, ra._SubstitutedTurn),
        "nothing_was_published": sub.REPORT_KEY not in off,
        "the_state_it_declares": no_substitution.governance_state,
        "it_is_not_degraded": sub.degraded_turn(no_substitution) is False,
        "the_reason": no_substitution.report()["governance_why"],
    }


def the_states_are_exhaustive_and_named() -> dict:
    """Que los estados son constantes explicitas, que los degradados son exactamente dos y que no hay un estado mudo."""
    return {
        "states": tuple(sub.GOVERNANCE_STATES),
        "how_many": len(sub.GOVERNANCE_STATES),
        "degraded": tuple(sub.DEGRADED_STATES),
        "how_many_degraded": len(sub.DEGRADED_STATES),
        "all_distinct": len(set(sub.GOVERNANCE_STATES)) == len(sub.GOVERNANCE_STATES),
        "none_is_empty": all(isinstance(state, str) and state.strip() for state in sub.GOVERNANCE_STATES),
        "degraded_are_states": all(state in sub.GOVERNANCE_STATES for state in sub.DEGRADED_STATES),
    }


def headline_numbers(measured: Mapping) -> dict:
    """Las cifras de cabecera del documento de esta etapa, DERIVADAS de la medicion y no copiadas a mano."""
    modes = the_two_failure_modes(measured)
    arms = dict(measured["arms"])
    return {
        "healthy_turns": arms[HEALTHY]["how_many_turns"],
        "healthy_governing_turns": sum(1 for state in arms[HEALTHY]["states"] if state == sub.GOVERNING),
        "healthy_degraded_turns": arms[HEALTHY]["degraded_turns"],
        # *[2027-01-01, punto 7: `stopped_turns` cuenta el estado `STOPPED`, que en este brazo ya no aparece: la
        # autoridad no goberno ningun minuto, asi que los nueve turnos declaran `NEVER_GOVERNED`. Las dos cifras van
        # separadas a proposito --un 0 y un 9-- porque son dos conductas distintas y juntarlas las volveria a
        # confundir, que es lo que el punto 7 manda separar.]*
        "stopped_turns": modes["a_the_authority_stops"]["turns_declared_stopped"],
        "never_governed_turns": modes["a_the_authority_stops"]["turns_declared_never_governed"],
        "stopped_of": modes["a_the_authority_stops"]["of_how_many_turns"],
        "mute_no_core_value_turns": modes["b_the_core_is_mute"]["turns_declared_without_a_core_value"],
        "mute_no_minute_due_turns": modes["b_the_core_is_mute"]["turns_in_which_no_minute_was_due"],
        "mute_of": modes["b_the_core_is_mute"]["of_how_many_turns"],
        "fields_no_engine_produced": tuple(modes["b_the_core_is_mute"]["the_fields_no_engine_produced"]),
        "layer_off_turns": arms[THE_LAYER_IS_OFF]["how_many_turns"],
        "layer_off_degraded_turns": arms[THE_LAYER_IS_OFF]["degraded_turns"],
        "governed_until_in_the_stop_arm": tuple(
            turn["governed_until"] for turn in arms[AUTHORITY_STOPS_AFTER_GOVERNING]["turns"]),
    }


def which_arms_a_liar_breaks(measured: Mapping, falsified: Mapping) -> tuple:
    """Los brazos cuyo estado la lectura falsificada cambia. Se dice cual, no cuantos: un control sin nombre no lo es."""
    real, fake = dict(measured["arms"]), dict(falsified["arms"])
    return tuple(sorted(name for name in ARMS
                        if tuple(real[name]["states"]) != tuple(fake[name]["states"])))


def every_turn_declares_a_state(measured: Mapping) -> dict:
    """Que NINGUN turno de ningun brazo con la capa puesta se queda sin estado. Un silencio seria el defecto otra vez."""
    arms = dict(measured["arms"])
    with_the_layer = [name for name in ARMS if name != THE_LAYER_IS_OFF]
    silent = {name: [turn["step"] for turn in arms[name]["turns"] if not turn["state"]]
              for name in with_the_layer}
    return {"arms_with_the_layer": tuple(with_the_layer),
            "turns_without_a_state": {name: steps for name, steps in silent.items() if steps},
            "every_turn_declares_one": not any(silent.values()),
            "turns_measured": sum(arms[name]["how_many_turns"] for name in with_the_layer)}


def scripts_used() -> dict:
    """Los dos recorridos, declarados: el de diez turnos reusado y el corto de la detencion despues de gobernar."""
    return {"ten_turns": tuple(step for step, _ in SCRIPT), "stop_after_governing": tuple(step for step, _ in
                                                                                         STOP_SCRIPT),
            "the_ten_turn_script_is_the_one_of_the_previous_stage": tuple(SCRIPT) == tuple(att.SCRIPT)}


#: Cuantos encuentros reales cuesta esta medicion por caso: cuatro brazos propios mas el limpio, que se memoiza y
#: por eso no se vuelve a abrir si otra capa de la misma sesion ya lo corrio.
ENCOUNTERS_PER_CASE = 5
