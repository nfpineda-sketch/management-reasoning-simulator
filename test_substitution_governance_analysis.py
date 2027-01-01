"""QUE MOTOR GOBIERNA CADA OBSERVABLE HOY, medido en encuentros reales y no leido del codigo.

QUE PREGUNTA CONTESTA ESTA CAPA
===============================
Tres, y son distintas entre si:

1. **La cifra de la sala.** Los documentos derivados pasaron de «observables que el nucleo gobierna efectivamente ·
   sala: 0 / 17» a «3 / 17» el dia que la Enmienda 8 se certifico tecnicamente, porque la ultima condicion que
   cerraba la compuerta de autoridad era el estado `CANDIDATE` del nucleo. Esa cifra es un **computo hipotetico**:
   dice cuantos campos gobernaria la autoridad **si alguien pusiera las diez banderas**. Este modulo mide lo que un
   encuentro real entrega en cada configuracion, que no es lo mismo, y la mide **sin mover ninguna bandera ni
   ninguna concesion**.
2. **Si el motor heredado DEJO DE GOBERNAR** el dominio transferido, o solo fue sobrescrito. Es la octava
   comprobacion del mandato. Que los numeros coincidan no lo demuestra: el apartado 33 prohibe expresamente
   contabilizar «sobrescribir resultados del heredado» como integracion fisiologica.
3. **Que falta para el observable siguiente.** Medido contra el registro de dominios y los ocho requisitos de la
   concesion del relleno capilar, no supuesto.

LO QUE ESTE MODULO NO HACE
==========================
No calcula fisiologia, no elige ninguna magnitud, no amplia ninguna autoridad, no escribe fuera del directorio
temporal que la propia prueba crea y no cambia lo que ve un residente. Ninguna de sus configuraciones es validacion
clinica ni educativa, y ninguna persona docente ha revisado nada de esto. Es solo lectura sobre el simulador.

EL CENTINELA, Y POR QUE HACIA FALTA
===================================
La medicion anterior (`test_effective_substitution_analysis`) declara un limite propio: comparar los NUMEROS del
brazo con capa y del brazo sin ella **no distingue nada**, porque coinciden. Lo unico que distinguia era la
AUSENCIA del campo en el brazo del control.

El centinela cierra esa brecha por el otro lado: un rompedor declarado hace que el motor heredado escriba en el
dominio un numero **que no es el del nucleo** (7/3 mmHg, fisiologicamente absurdo a proposito). Entonces:

* si el nucleo SUSTITUYE, el numero heredado no tiene ninguna consecuencia y el encuentro entero es identico al
  encuentro limpio --los mismos minutos comprometidos, el mismo recorrido del reloj, las mismas presiones--;
* si el nucleo solo SOBRESCRIBE, el numero heredado sigue gobernando todo lo que depende de el aunque la presion
  final se reponga: el reloj avanza distinto y el encuentro se vuelve otro.

Es la prueba que **falla** si lo que hay es sobrescritura, y falla por el camino del paciente, no por una bandera.
"""
from __future__ import annotations

import contextlib
import os
import pathlib
from typing import Any, Mapping, Sequence

import test_effective_substitution_analysis as esub

RAIZ = pathlib.Path(__file__).resolve().parent

#: Los dos casos que la concesion nombra. Se REUSAN, no se vuelven a escribir.
CASES = esub.CASES
#: Los tres campos del dominio transferido vivo.
DOMAIN = esub.DOMAIN
#: El recorrido. El mismo de la medicion anterior, que cubre las dos rutas por las que el reloj se mueve y un
#: turno que no lo mueve (la via venosa), que es donde la reposicion heredada se disparaba.
SCRIPT = esub.SCRIPT

#: El rompedor del centinela: lo que el motor heredado escribiria si nadie se lo impidiera. No es una magnitud
#: elegida ni una fisiologia: es un valor imposible, puesto a proposito para que no pueda coincidir con el del
#: nucleo por azar.
SENTINEL = {"sbp": 7, "dbp": 3}

#: Los tres regimenes que se comparan. El nombre dice la configuracion, nunca el resultado.
BY_DEFAULT = "por_omision"
AUTHORITY_WITHOUT_THE_LAYER = "desarrollo_autorizado_sin_la_capa"
AUTHORITY_WITH_THE_LAYER = "desarrollo_autorizado_con_la_capa"
REGIMES = (BY_DEFAULT, AUTHORITY_WITHOUT_THE_LAYER, AUTHORITY_WITH_THE_LAYER)

#: Lo que cada regimen DEMUESTRA. No es lo mismo en los tres, y el del medio es el que el apartado 33 prohibe
#: contabilizar.
WHAT_EACH_REGIME_PROVES = {
    BY_DEFAULT: ("lo que cualquiera ve hoy sin poner nada: el nucleo comun no corre, la autoridad no existe en la "
                 "sesion y los 17 campos los calcula y los escribe el motor heredado"),
    AUTHORITY_WITHOUT_THE_LAYER: ("con las diez banderas de la configuracion de desarrollo autorizada, la autoridad "
                                  "comprometida reescribe la presion al cerrar cada turno. El motor heredado la "
                                  "CALCULO y la ESCRIBIO igual, una vez por minuto: es sobrescritura, y el apartado "
                                  "33 del mandato prohibe contabilizarla como integracion fisiologica"),
    AUTHORITY_WITH_THE_LAYER: ("con la bandera de sustitucion ademas, ninguna escritura heredada del dominio "
                               "aterriza: la propiedad del dominio se resuelve ANTES de que el turno evolucione y "
                               "el numero del nucleo es el unico que existe"),
}


# =================================================================================================================
# 1 · la configuracion de ESTE proceso, que es lo que la cifra de la sala tiene que decir
# =================================================================================================================
def the_flags_the_authorized_development_configuration_names() -> tuple:
    """Las variables de entorno que la configuracion de desarrollo autorizada pone. Leidas, no escritas a mano."""
    import runtime_authority as ra
    import runtime_authority_store as store
    import runtime_shadow as rs
    return (ra.AUTHORITY_FLAG, ra.SNAPSHOT_FLAG, ra.ENVIRONMENT_FLAG, store.STORE_FLAG, rs.FLAG)


def this_process_names() -> dict:
    """Cuantas de esas banderas nombra **este** proceso, y la de sustitucion. Una lectura: no toca nada."""
    import substitution_site as sub
    flags = {name: os.environ.get(name) for name in the_flags_the_authorized_development_configuration_names()}
    flags[sub.FLAG] = os.environ.get(sub.FLAG)
    named = sorted(name for name, value in flags.items() if value)
    return {"flags": flags, "named": tuple(named), "how_many_named": len(named),
            "how_many_there_are": len(flags),
            "provenance": "os.environ, leido y no modificado"}


def the_authority_gate_in_this_process() -> dict:
    """La compuerta preguntada con el entorno **real** de este proceso, no con uno construido.

    Es la diferencia que la cifra de la sala necesita: `the_authority_gate_today()` de la matriz construye un
    diccionario con las diez banderas puestas y pregunta «¿se abriria?». Esto pregunta «¿esta abierta?».
    """
    import runtime_authority as ra
    result = ra.gate(None, environ=dict(os.environ), case_id=CASES[0], family="gi_bleed", unsupported=())
    body = result.to_dict() if hasattr(result, "to_dict") else dict(vars(result))
    conditions = dict(body.get("conditions") or {})
    return {"granted": bool(body.get("granted")),
            "failing_conditions": tuple(sorted(name for name, value in conditions.items() if not value)),
            "reasons": tuple(str(item) for item in (body.get("reasons") or ())),
            "this_process_names": this_process_names()["named"],
            "provenance": "runtime_authority.gate(None, environ=dict(os.environ), case_id, family)"}


# =================================================================================================================
# 2 · un encuentro real, con la atribucion de motor de los 17 campos paso a paso
# =================================================================================================================
@contextlib.contextmanager
def _the_legacy_engine_writes_a_sentinel(monkeypatch: Any, on: bool):
    """ROMPEDOR DECLARADO: el motor heredado escribe en el dominio un numero que no es el del nucleo.

    Envuelve `family_engine._surface` **despues** de que corra: el motor calcula exactamente lo que calculaba y lo
    unico que cambia es el valor que deja en el dominio transferido. No edita `family_engine.py`, que esta sellado,
    y no toca el nucleo, la concesion ni la instantanea.
    """
    import family_engine as fe
    original = fe._surface
    counted = {"calls": 0}

    def surface(state: Any) -> Any:
        out = original(state)
        counted["calls"] += 1
        if on:
            observable = state.get("observable")
            if isinstance(observable, dict):
                observable.update(SENTINEL)
        return out

    monkeypatch.setattr(fe, "_surface", surface)
    yield counted


def walk(monkeypatch: Any, store: Any, *, mode: str | None, case: str = CASES[0],
         sentinel: bool = False, script: Sequence = SCRIPT) -> dict:
    """UN encuentro completo por las pantallas reales, con la atribucion de motor de los 17 campos en cada paso.

    `mode` es el de `substitution_site` (`None` = la bandera no esta puesta). `authority=None` abre la pagina en la
    configuracion **por omision**, que es el tercer regimen y el que la cifra honesta de la sala mide.
    """
    import physiology_view as pv
    import runtime_authority as ra
    import substitution_site as sub
    import test_phase3_pair_page as page
    from candidate_lab import bedside

    authority = None if store is None else pathlib.Path(store)

    # DEFECTO PROPIO, hallado al medir y reparado aqui: `monkeypatch` es de la PRUEBA, no del recorrido, y
    # `setattr` sobre `family_engine._surface` encadena un envoltorio sobre el anterior. Con cuatro brazos en una
    # sola prueba, el centinela del segundo brazo seguia en la cadena durante el tercero y el cuarto, de modo que
    # los brazos «limpios» corrian con centinela. Se midio: el brazo limpio con capa daba 190 escrituras
    # rechazadas donde el recorrido aislado da 114, que son exactamente las 76 del centinela (38 minutos x 2
    # campos). Cada recorrido abre su propio contexto y lo cierra: un brazo no puede contaminar al siguiente.
    with monkeypatch.context() as mp:

        def _flag() -> None:
            if mode:
                mp.setenv(sub.FLAG, mode)
            else:
                mp.delenv(sub.FLAG, raising=False)

        with _the_legacy_engine_writes_a_sentinel(mp, sentinel) as counted:
            _flag()
            at = page._open(mp, case, shadow=authority is not None, dry=False, authority=authority)
            _flag()                                              # `_open` limpia el entorno: la bandera vuelve
            trail = [_snapshot(at, "arrival", pv, ra, sub, bedside)]
            broke = None
            for label, text in tuple(script):
                try:
                    page._ask(at) if text is None else page._order(at, text)
                except AssertionError as problem:
                    broke = {"step": label, "detail": str(problem)[:300],
                             "page_exception": [str(item.value)[:200] for item in at.exception]}
                    break
                trail.append(_snapshot(at, label, pv, ra, sub, bedside))
            site = at.session_state.get(ra.SITE_KEY)
            return {"case": case, "mode": mode or "off", "sentinel": bool(sentinel),
                    "configuration": BY_DEFAULT if authority is None else (
                        AUTHORITY_WITH_THE_LAYER if mode else AUTHORITY_WITHOUT_THE_LAYER),
                    "legacy_surface_calls": counted["calls"],
                    "trail": trail, "broke": broke,
                    "committed": list(site.minutes_committed) if site is not None else [],
                    "site_in_the_session": site is not None,
                    "halted": bool(site.halted) if site is not None else None,
                    "screen": page._screen(at)}


def _snapshot(at: Any, label: str, pv: Any, ra: Any, sub: Any, bedside: Any) -> dict:
    """Lo que el encuentro tiene en este punto: el dominio, la atribucion de los 17 y las derivaciones ocultas."""
    state = at.session_state["state"]
    observable = dict(state.get("observable") or {})
    hidden = dict(state.get("hidden") or {})
    report = sub.report_of(at.session_state)
    return {"step": label,
            "minute": int(state.get("sim_time", 0) or 0),
            "point": {name: observable.get(name) for name in DOMAIN},
            "present": [name for name in DOMAIN if name in observable],
            # Los 17 campos de la sala, con su VALOR: es lo que hace medible «qué motor determina cada
            # consecuencia de las intervenciones», que el apartado 5 de la autorización pide aparte.
            "values": {field.key: observable.get(field.key) for field in bedside.FIELDS},
            "engine_by_field": {field.key: pv.engine_of_state(state, field.key) for field in bedside.FIELDS},
            "effective_map": hidden.get("effective_map"),
            "mental_status": observable.get("mental_status"),
            "anchor_grant": pv.grant_of_state(state),
            "report": dict(report) if report else None}


def engines_seen(run: Mapping) -> dict:
    """Por campo, el conjunto de motores que la atribucion dio en todo el recorrido."""
    out: dict = {}
    for step in run["trail"]:
        for field, engine in step["engine_by_field"].items():
            out.setdefault(field, set()).add(engine)
    return {field: tuple(sorted(values)) for field, values in out.items()}


def governed_by_the_core(run: Mapping) -> tuple:
    """Los campos que la atribucion dio al nucleo **en algun paso** de este recorrido."""
    import physiology_view as pv
    return tuple(sorted(field for field, engines in engines_seen(run).items()
                        if pv.CERTIFIED_AUTHORITY in engines))


def trajectory(run: Mapping) -> dict:
    """La forma del encuentro, que es lo que el centinela cambia cuando el heredado gobierna.

    No es la presion: son los minutos que el reloj recorrio, los que la autoridad comprometio y cuantas veces el
    motor heredado evoluciono. Dos encuentros con la misma trayectoria recorrieron al mismo paciente.
    """
    return {"minutes": [step["minute"] for step in run["trail"]],
            "committed": list(run["committed"]),
            "legacy_surface_calls": run["legacy_surface_calls"],
            "points": [dict(step["point"]) for step in run["trail"]],
            "broke": (run["broke"] or {}).get("step")}


def refusals(run: Mapping) -> int:
    """Escrituras heredadas del dominio que NO aterrizaron en todo el recorrido."""
    return sum(int(((step.get("report") or {}).get("legacy_writes_refused") or 0)) for step in run["trail"][1:])


def refusal_sites(run: Mapping) -> tuple:
    """De que FUNCION del interprete vino cada escritura rechazada. Leido de la traza, no del texto.

    El campo es `written_from`, que la capa escribe con el marco de pila real (`archivo::funcion:linea`). Se
    recorta la linea porque un numero de linea convierte la evidencia en algo que un commit de otra linea mueve.
    """
    sites = {str(row.get("written_from", "")).rsplit(":", 1)[0]
             for step in run["trail"][1:]
             for row in ((step.get("report") or {}).get("refused") or ())}
    return tuple(sorted(site for site in sites if site))


def verdicts(run: Mapping) -> list:
    return [((step.get("report") or {}).get("verdict") if step.get("report") else None)
            for step in run["trail"][1:]]


# =================================================================================================================
# 3 · los tres regimenes, sobre el mismo caso y el mismo guion
# =================================================================================================================
def regimes(monkeypatch: Any, store: Any, *, case: str = CASES[0]) -> dict:
    """El MISMO recorrido en las tres configuraciones. Es la medicion de la cifra de la sala."""
    base = pathlib.Path(store)
    runs = {
        BY_DEFAULT: walk(monkeypatch, None, mode=None, case=case),
        AUTHORITY_WITHOUT_THE_LAYER: walk(monkeypatch, base / "sin-capa", mode=None, case=case),
        AUTHORITY_WITH_THE_LAYER: walk(monkeypatch, base / "con-capa", mode="substitute", case=case),
    }
    from candidate_lab import bedside
    out = {"case": case, "of": len(bedside.FIELDS), "what_each_regime_proves": dict(WHAT_EACH_REGIME_PROVES)}
    for name, run in runs.items():
        governed = governed_by_the_core(run)
        out[name] = {
            "governed": governed,
            "count": len(governed),
            "fraction": f"{len(governed)} / {len(bedside.FIELDS)}",
            "site_in_the_session": run["site_in_the_session"],
            "committed": list(run["committed"]),
            "legacy_surface_calls": run["legacy_surface_calls"],
            "legacy_domain_writes_refused": refusals(run),
            "verdicts": verdicts(run),
            "final_point": dict(run["trail"][-1]["point"]),
        }
    out["the_attribution_alone_does_not_distinguish"] = (
        out[AUTHORITY_WITHOUT_THE_LAYER]["governed"] == out[AUTHORITY_WITH_THE_LAYER]["governed"])
    out["what_distinguishes_them"] = (
        "las escrituras heredadas del dominio que aterrizan: "
        f"{out[AUTHORITY_WITHOUT_THE_LAYER]['legacy_surface_calls']} sin la capa y "
        f"{out[AUTHORITY_WITH_THE_LAYER]['legacy_domain_writes_refused']} rechazadas con ella; y, por el camino "
        "del paciente, el experimento del centinela")
    return out


# =================================================================================================================
# 4 · el centinela: la prueba que FALLA si lo que hay es sobrescritura
# =================================================================================================================
def the_sentinel_experiment(monkeypatch: Any, store: Any, *, case: str = CASES[0]) -> dict:
    """Cuatro brazos: con capa y sin ella, con centinela y sin el. Lo que se compara es la TRAYECTORIA.

    El centinela hace que el motor heredado escriba en el dominio un numero que no es el del nucleo. La pregunta no
    es si ese numero se ve --la autoridad lo repone al cerrar el turno en los dos regimenes-- sino si **tiene
    consecuencias**: si el reloj avanza distinto y el encuentro se vuelve otro, el motor heredado sigue gobernando.
    """
    base = pathlib.Path(store)
    arms = {}
    for mode in (None, "substitute"):
        for sentinel in (False, True):
            label = f"{'con_capa' if mode else 'sin_capa'}__{'centinela' if sentinel else 'limpio'}"
            run = walk(monkeypatch, base / label, mode=mode, case=case, sentinel=sentinel)
            arms[label] = {"trajectory": trajectory(run), "verdicts": verdicts(run),
                           "legacy_domain_writes_refused": refusals(run),
                           "refusal_sites": refusal_sites(run),
                           "the_sentinel_is_on_the_screen": f"{SENTINEL['sbp']}/{SENTINEL['dbp']}" in (run["screen"] or ""),
                           "effective_map": [step["effective_map"] for step in run["trail"]],
                           "governed": governed_by_the_core(run)}
    same = {}
    for mode in ("sin_capa", "con_capa"):
        clean, spiked = arms[f"{mode}__limpio"]["trajectory"], arms[f"{mode}__centinela"]["trajectory"]
        same[mode] = {"same_trajectory": clean == spiked,
                      "same_committed_minutes": clean["committed"] == spiked["committed"],
                      "same_legacy_surface_calls": clean["legacy_surface_calls"] == spiked["legacy_surface_calls"],
                      "same_points": clean["points"] == spiked["points"]}
    return {"case": case, "sentinel": dict(SENTINEL), "arms": arms, "the_sentinel_changed_nothing": same,
            "breaker": "family_engine._surface deja SENTINEL en state['observable'] despues de correr entero",
            "what_it_proves": (
                "con la capa, el numero que el motor heredado calculo para el dominio no tiene NINGUNA "
                "consecuencia: el encuentro con centinela y el encuentro limpio son el mismo paciente. Sin la "
                "capa, el mismo centinela cambia el recorrido del reloj y los minutos que la autoridad "
                "compromete, aunque la presion final se reponga: eso es sobrescribir, no sustituir"),
            "it_fails_if_it_is_an_overwrite": (
                same["con_capa"]["same_trajectory"] and not same["sin_capa"]["same_trajectory"]),
            "the_legacy_engine_no_longer_governs_the_domain": (
                same["con_capa"]["same_trajectory"]
                and arms["con_capa__centinela"]["legacy_domain_writes_refused"] > 0
                and not arms["con_capa__centinela"]["the_sentinel_is_on_the_screen"])}


# =================================================================================================================
# 5 · la tabla: que motor gobierna cada uno de los 17 observables de la sala
# =================================================================================================================
def governance_table(regimenes: Mapping) -> dict:
    """Los 17 campos, con UNA sola procedencia por valor y la evidencia de cada celda.

    Tres columnas de motor, una por regimen, y dos que dicen **por que** un campo no puede atribuirse al nucleo
    aunque el nucleo lo calcule: la vista de procedencia solo conoce tres campos, y el registro de dominios solo
    admite dos dominios.
    """
    import physiology_view as pv
    import runtime_authority as ra
    from candidate_lab import bedside
    rows = []
    for field in bedside.FIELDS:
        key = field.key
        spec = next((item for item in ra.AUTHORITY_DOMAINS.values()
                     if key in tuple(item.fields) + tuple(item.derived_in_display)), None)
        engines = {name: ("CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY"
                          if key in regimenes[name]["governed"] else pv.LEGACY_ENGINE)
                   for name in REGIMES}
        rows.append({
            "key": key,
            "units": field.units,
            "what_the_core_publishes_for_it": field.provenance,
            "the_provenance_view_can_attribute_it": key in pv.FIELDS,
            "registered_domain": None if spec is None else spec.domain_id,
            "owned_or_derived": (None if spec is None else
                                 ("owned" if key in tuple(spec.fields) else "derived_in_display")),
            "a_live_development_authority_exists": bool(spec is not None and spec.live),
            "engine_by_regime": engines,
            "governs_it_today": engines[AUTHORITY_WITH_THE_LAYER],
        })
    by_core = [row["key"] for row in rows if row["governs_it_today"] != pv.LEGACY_ENGINE]
    cannot_be_attributed = [row["key"] for row in rows if not row["the_provenance_view_can_attribute_it"]]
    return {
        "of": len(rows), "rows": tuple(rows),
        "governed_by_the_core_with_the_layer": tuple(by_core),
        "governed_by_the_legacy_engine": tuple(row["key"] for row in rows
                                               if row["governs_it_today"] == pv.LEGACY_ENGINE),
        "the_provenance_view_cannot_attribute": tuple(cannot_be_attributed),
        "one_provenance_per_value": all(len({row["engine_by_regime"][AUTHORITY_WITH_THE_LAYER]}) == 1
                                        for row in rows),
        "why_fourteen_can_never_read_as_the_core_today": (
            f"`physiology_view.FIELDS` son {list(pv.FIELDS)} y `engine_of_state` devuelve el motor heredado para "
            f"cualquier otro campo por construccion: no hay ancla de procedencia que cubra los otros "
            f"{len(cannot_be_attributed)}. Que el nucleo publique una cantidad para ellos no los atribuye"),
    }


def the_consequences_of_each_intervention(run: Mapping) -> dict:
    """**Qué motor determina la consecuencia de cada intervención**, campo por campo y paso a paso.

    El apartado 5 de la autorización lo pide aparte de los observables: no basta decir quién escribe un campo, hay
    que decir quién determina el CAMBIO que una orden produce en él. Se deriva del recorrido ya hecho: el delta de
    cada uno de los 17 campos entre el paso anterior y éste, con el motor que gobierna ese campo en ese paso.

    Un campo que no cambia no tiene consecuencia que atribuir, y se dice: `moved: False`. No se inventa ninguna.
    """
    import physiology_view as pv
    pasos = []
    for previo, paso in zip(run["trail"], run["trail"][1:]):
        movidos, quietos = {}, []
        for field, value in paso["values"].items():
            antes = previo["values"].get(field)
            if value == antes:
                quietos.append(field)
                continue
            movidos[field] = {"from": antes, "to": value,
                              "engine_that_governs_the_field": paso["engine_by_field"][field],
                              "the_provenance_view_can_attribute_it": field in pv.FIELDS}
        report = paso.get("report") or {}
        pasos.append({
            "step": paso["step"], "minute": paso["minute"],
            "minutes_the_clock_advanced": paso["minute"] - previo["minute"],
            "fields_that_moved": movidos,
            "fields_that_did_not_move": tuple(sorted(quietos)),
            "the_core_committed_this_minute": paso["minute"] in list(run["committed"]),
            "turn_verdict": report.get("verdict"),
            "legacy_domain_writes_refused_in_this_turn": report.get("legacy_writes_refused"),
        })
    gobernados = {field for paso in pasos for field, row in paso["fields_that_moved"].items()
                  if row["engine_that_governs_the_field"] != pv.LEGACY_ENGINE}
    heredados = {field for paso in pasos for field, row in paso["fields_that_moved"].items()
                 if row["engine_that_governs_the_field"] == pv.LEGACY_ENGINE}
    return {"case": run["case"], "mode": run["mode"], "configuration": run["configuration"],
            "steps": tuple(pasos),
            "fields_whose_consequences_the_core_determines": tuple(sorted(gobernados)),
            "fields_whose_consequences_the_legacy_engine_determines": tuple(sorted(heredados)),
            "what_this_does_not_say": (
                "que el núcleo determine la consecuencia de un campo no dice que la orden llegue a un mecanismo "
                "del núcleo: eso lo mide `test_phase12_gi_matrix_analysis.quantities_moved_by_each_order()`, y "
                "hoy son 4 de 6 órdenes. Son dos preguntas distintas y aquí se contesta la de la consecuencia "
                "VISIBLE")}


# =================================================================================================================
# 6 · el observable siguiente: que falta, medido
# =================================================================================================================
def the_next_observable() -> dict:
    """El cuarto campo del itinerario y sus ocho requisitos, leidos de la capa que los mide.

    No se promueve nada aqui y no se cierra ninguna condicion: se dice cuales quedan y **de quien son**.
    """
    import runtime_authority as ra
    from perfusion_authority import requirements as pr
    state = pr.status()
    spec = ra.AUTHORITY_DOMAINS[ra.PERFUSION_DOMAIN_ID]
    return {
        "field": tuple(spec.fields), "domain_id": spec.domain_id,
        "derived_in_display": tuple(spec.derived_in_display),
        "grant_id": spec.grant_id, "grant_status": state["grant_status"],
        "a_grant_module_is_routed": bool(spec.grant_module_is_routed),
        "a_live_development_authority_exists": bool(spec.live),
        "technical_conditions_closed_in_the_tree": tuple(state["technical_closed"]),
        "technical_conditions_still_open": tuple(state["technical_open"]),
        "conditions_that_are_a_faculty_decision": tuple(state["faculty_pending"]),
        "activation_problems_still_names": int(state["activation_problems_still_names_all_eight"]),
        "permits_is_still_false": bool(state["permits_is_still_false"]),
        "what_this_line_may_not_do": (
            "las cuatro que quedan son decisiones humanas --una instantanea de parametros aprobada, trayectorias "
            "revisadas por una persona docente, la decision sobre la compuerta del estado mental y la renuncia a "
            "las sucesiones--. El mandato lo prohibe expresamente: «No inventes aprobaciones ni magnitudes para "
            "eliminar bloqueos». Un observable cuya magnitud no esta elegida no se promueve por declaracion"),
    }


def would_the_layer_serve_the_next_domain() -> dict:
    """**¿La capa de sustitucion sirve ya para el dominio siguiente, o habria que reescribirla?** Medido.

    Se ejercita el contrato directamente --sin pagina, sin autoridad, sin conceder nada-- sobre los campos de cada
    dominio registrado, con la llegada tal como el paciente la trae: el numero presente y los campos que la pantalla
    DERIVA ausentes, que es lo que el motor heredado crea en su primera evolucion.

    La pregunta concreta: cuando la escritura heredada de un campo derivado se rechaza, ¿escribe la capa la
    derivacion declarada en su lugar, o deja el campo ausente? Porque un campo que la pantalla dibuja y que queda
    ausente es una pantalla rota, no una sustitucion.
    """
    import runtime_authority as ra
    import substitution_site as sub

    def derive(field: str, observable: Mapping) -> Any:
        return sub.display_derivation(field, observable, derived_map=ra.derived_map)

    #: La llegada de cada dominio: los campos PROPIOS con un valor y los DERIVADOS ausentes.
    arrivals = {ra.PRESSURE_DOMAIN_ID: {"sbp": 88, "dbp": 54},
                ra.PERFUSION_DOMAIN_ID: {"crt": 5.0}}
    #: Lo que el motor heredado intentaria escribir. Valores imposibles a proposito: lo que se mide es si aterrizan.
    spikes = {ra.PRESSURE_DOMAIN_ID: {"sbp": 7, "dbp": 3, "map": 3},
              ra.PERFUSION_DOMAIN_ID: {"crt": 9.9, "peripheral_perfusion": "Cool", "extremities": "Mottled"}}
    out: dict = {}
    for domain_id, spec in ra.AUTHORITY_DOMAINS.items():
        owned = tuple(spec.fields) + tuple(spec.derived_in_display)
        observable = sub.OwnedObservable(dict(arrivals[domain_id]), owned=owned, derive=derive)
        observable.open_window()
        for field, value in spikes[domain_id].items():
            observable[field] = value
        refused = {str(row["field"]): row["display_derivation_written_instead"] for row in observable.refused}
        absent = tuple(sorted(field for field in spec.derived_in_display if field not in observable))
        out[domain_id] = {
            "owned_and_derived": owned,
            "every_legacy_write_was_refused": len(refused) == len(spikes[domain_id]),
            "fields_refused": tuple(sorted(refused)),
            "derived_fields_the_layer_wrote_instead": tuple(
                sorted(field for field, written in refused.items() if written is not None)),
            "derived_fields_left_absent": absent,
            "the_layer_serves_this_domain": not absent,
        }
    return {
        "by_domain": out,
        "what_is_domain_general": ("la propiedad y el rechazo: `Ownership` lleva `domain_id`, `fields` y `derived` "
                                  "y no nombra la presion. Sobre el dominio del relleno capilar las tres "
                                  "escrituras heredadas se rechazan igual, sin tocar nada"),
        "what_is_not": ("`display_derivation` conoce **una** derivacion, la media arterial. Para el dominio del "
                        "relleno capilar devuelve `None`, de modo que sus dos etiquetas "
                        "(`peripheral_perfusion`, `extremities`) quedarian AUSENTES de la pantalla en vez de "
                        "derivadas"),
        "so_what_it_would_take": ("una derivacion inyectada mas, la de las dos palabras a partir de `crt`. Y no es "
                                  "una eleccion libre: esa correspondencia palabra/numero es `C-D4`, una decision "
                                  "docente **abierta**. No se elige aqui"),
        "nothing_was_granted": ("se ejercita el contrato en memoria: ni pagina, ni sitio de autoridad, ni "
                               "concesion, ni instantanea, ni `os.environ`"),
    }


def the_observables_with_no_domain_at_all() -> dict:
    """Los campos de la sala que ni siquiera tienen un dominio registrado, agrupados por que les falta."""
    import runtime_authority as ra
    from candidate_lab import bedside
    registered = {name for spec in ra.AUTHORITY_DOMAINS.values()
                  for name in tuple(spec.fields) + tuple(spec.derived_in_display)}
    groups: dict = {}
    for field in bedside.FIELDS:
        if field.key in registered:
            continue
        groups.setdefault(str(field.provenance), []).append(field.key)
    return {"how_many": sum(len(keys) for keys in groups.values()),
            "by_what_the_core_publishes": {name: tuple(sorted(keys)) for name, keys in sorted(groups.items())},
            "what_it_would_take": (
                "un dominio registrado en `runtime_authority.AUTHORITY_DOMAINS` --hoy son dos-- y, antes de eso, "
                "que el mecanismo del nucleo tenga entrada y una magnitud elegida. `admissible_domain` rechaza "
                "por nombre cualquier otro dominio, que es lo que impide que esto sea una ampliacion")}
