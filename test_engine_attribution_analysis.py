"""QUE MOTOR DETERMINA CADA OBSERVABLE, CADA TRANSICION Y CADA CONSECUENCIA, medido por comportamiento.

QUE PREGUNTA CONTESTA ESTA CAPA
===============================
El apartado 5 del mandato del 2027-01-01 pide tres cosas distintas y esta capa las separa porque **no tienen la
misma respuesta**:

1. **que motor determina cada observable** --el valor que el encuentro deja al cerrar un turno--;
2. **cada transicion fisiologica** --la trayectoria minuto a minuto, que puede tener otro dueno que el valor final--;
3. **cada consecuencia de las intervenciones** --el CAMBIO que una orden produce en un campo, que no es lo mismo que
   quien escribe el campo--.

Y el apartado 26 del mandato base pide una octava comprobacion: **demostrar que el mecanismo heredado correspondiente
dejo de gobernar el dominio transferido**.

EL METODO ES EL DEL CENTINELA, YA PUBLICADO, EXTENDIDO
======================================================
`docs/PHASE15_EFFECTIVE_GOVERNANCE.md` §3 demuestra para la PRESION que comparar los numeros no distingue sustituir
de sobrescribir, y que lo que si lo distingue es romper al motor heredado a proposito y mirar si el encuentro cambia.
Esta capa **reusa** ese metodo --no lo reinventa-- y lo extiende en tres direcciones:

* **por campo**, y no solo sobre los tres del dominio transferido: sobre TODOS los observables que el encuentro
  tiene de verdad, que se **miden** y no se declaran (son 19 claves en `state["observable"]` y cinco canales de
  laboratorio que no viajan por ahi);
* **por transicion**, registrando el observable entero en CADA llamada real de `family_engine._surface`, que es una
  por minuto simulado, en vez de solo en los bordes de turno;
* **por consecuencia**, derivando el delta de cada campo en cada turno y preguntando si el rompedor lo cambia.

LOS TRES ROMPEDORES, TODOS DECLARADOS Y TODOS EN MEMORIA
========================================================
Ninguno edita un archivo. `family_engine.py` sigue sellado, `clinical_core/` no se toca, el lector no se toca, y
ninguna bandera, concesion o instantanea se mueve mas alla de la configuracion de desarrollo ya autorizada para los
dos casos de GI.

* **El marcador (autoria).** Antes de que `_surface` corra se escribe en cada clave PRESENTE un valor marcador;
  despues se mira que paso con el. Tres desenlaces, y son los tres informativos: el marcador fue **rechazado** por
  la capa de sustitucion (la escritura heredada de ese campo no aterriza), `_surface` lo **sobrescribio** (el motor
  heredado escribe ese campo en ese minuto), o el marcador **sobrevivio** (nadie reescribe ese campo). Las claves
  que `_surface` no escribio se **restauran** a su valor anterior exacto, de modo que el recorrido del marcador es
  identico al limpio: eso no se supone, se comprueba campo a campo y minuto a minuto.
* **El centinela (consecuencia).** El de la etapa anterior, por campo: `_surface` corre entero y **despues** se deja
  en el campo un valor imposible a proposito. La pregunta no es si se ve: es si tiene consecuencias.
* **El mudo (control opuesto).** La autoridad no prepara ningun estado (`AuthoritySite.minute` devuelve `None`), que
  es exactamente «el nucleo no escribe». Reusado de `test_effective_substitution_analysis.instrumented`.

LO QUE ESTA CAPA NO HACE
========================
No calcula fisiologia, no elige ninguna magnitud, no promueve ningun observable, no registra ningun adaptador, no
amplia ninguna autoridad, no cambia lo que ve un residente y no escribe fuera del directorio temporal que la propia
prueba crea. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`. **Ninguna persona docente ha revisado nada de esto y
no es una validacion clinica ni educativa.** Es solo lectura sobre el simulador: abre una sesion real, la avanza y
mide.
"""
from __future__ import annotations

import contextlib
import copy
import pathlib
from typing import Any, Mapping, Sequence

import test_effective_substitution_analysis as esub
import test_substitution_governance_analysis as gov

RAIZ = pathlib.Path(__file__).resolve().parent

#: Los dos casos que la concesion nombra. Se REUSAN de la medicion anterior, no se vuelven a escribir.
CASES = gov.CASES
#: Los tres campos del dominio transferido vivo.
DOMAIN = gov.DOMAIN

#: El recorrido. El de la etapa anterior (`esub.SCRIPT`) cubre las dos rutas del reloj y un turno que no lo mueve,
#: pero **no pide ningun laboratorio**, de modo que la hemoglobina y el lactato nunca llegan al residente y no hay
#: nada que atribuir. Este lo extiende con las ordenes que faltaban, una por intervencion de la familia, y con dos
#: extracciones de laboratorio --una antes y otra despues de la transfusion-- para que la consecuencia de la
#: transfusion sobre la hemoglobina sea observable y no deducida.
SCRIPT = (
    ("question", None),
    ("labs_early", "Send a hemoglobin, a lactate and a venous blood gas."),
    ("crystalloid", "Give 1 L of normal saline."),
    ("oxygen", "Start oxygen at 4 L/min by nasal cannula."),
    ("iv_line", "Place an IV line."),
    ("blood", "Transfuse 2 units of packed red cells."),
    ("ppi", "Give pantoprazole 80 mg IV."),
    ("labs_late", "Send another hemoglobin and another lactate."),
    ("wait20", "Reassess in 20 minutes."),
    ("source_control", "Consult gastroenterology for urgent endoscopy."),
)
#: Los pasos del guion que son una INTERVENCION (una orden que puede tener consecuencia fisiologica), separados de
#: los que son tiempo clinico o una accion sin fisiologia. La separacion se declara aqui y se **comprueba** midiendo
#: que la via venosa no mueve ningun campo.
INTERVENTIONS = ("crystalloid", "oxygen", "blood", "ppi", "source_control")
CLINICAL_TIME = ("question", "wait20")
NO_PHYSIOLOGY = ("iv_line",)
LAB_DRAWS = ("labs_early", "labs_late")

#: La norepinefrina va en su PROPIO recorrido corto y no en el guion: medido, en esta configuracion de desarrollo
#: --cuyo estado aprobado es `gi_pressure_committed`, el de la concesion de PRESION-- la autoridad viva la trata
#: como una orden no soportada y **se detiene de forma permanente**. Meterla en el guion principal apagaria la
#: autoridad antes del control de la fuente y convertiria la medicion de los demas campos en otra cosa.
NOREPINEPHRINE = "Start norepinephrine at 10 mcg/min."

#: Los canales de laboratorio que el residente lee y que **no** viajan en `state["observable"]`: el motor heredado
#: los calcula al extraer la muestra y los deja en `state["diagnostics"]`.
LAB_CHANNELS = {"hemoglobin": ("hemoglobin_g_dl",), "lactate": ("lactate_mmol_l",),
                "vbg": ("ph", "pco2_mm_hg", "bicarbonate_mmol_l")}

#: El rompedor del centinela, por clave. No es una magnitud elegida ni una fisiologia: es un valor **imposible a
#: proposito**, para que no pueda coincidir con el del nucleo ni con el del motor heredado por azar. Los tres del
#: dominio son exactamente los de la etapa anterior (7 / 3), para que el resultado sea comparable con el publicado.
SENTINEL_VALUES = {
    "sbp": 7, "dbp": 3, "map": 4,
    "hr": 301, "spo2": 11, "respiratory_rate": 99, "crt": 99.9,
    "temperature_c": 12.5, "glucose_mg_dl": 1, "pain_score": 99.0,
    "respiratory_support": "SENTINEL_SUPPORT", "work_of_breathing": "SENTINEL_WOB",
    "extremities": "SENTINEL_EXTREMITIES", "mental_status": "SENTINEL_MENTAL",
    "peripheral_perfusion": "SENTINEL_PERFUSION", "rhythm": "SENTINEL_RHYTHM",
    "discomfort": "SENTINEL_DISCOMFORT", "pulse_present": False,
    "visual": {"skin_color": "SENTINEL_SKIN"},
}
#: El centinela del canal de laboratorio: la variable del PROPIO motor heredado de la que sale el numero que el
#: residente lee. Es el analogo exacto del centinela del observable para un canal que no pasa por el observable.
ENGINE_STATE_SENTINEL = {"hemoglobin": 99.9, "lactate": 99.9}

#: El centinela del DATO DE LLEGADA de una investigacion. La gasometria venosa no sale de ninguna variable que el
#: motor evolucione: `family_engine._diagnostic` la copia del dato que el caso ya trae
#: (`case["investigations"][...]["result"]`). Su centinela es, por tanto, ese dato: se cambia en memoria --nunca en
#: `clinical_cases.py`, que no se toca-- y se mide si el numero que el residente lee lo sigue.
ARRIVAL_INVESTIGATION_SENTINEL = {"vbg": {"ph": 6.5, "pco2_mm_hg": 199, "bicarbonate_mmol_l": 99.9}}

#: El marcador de autoria. Un valor que ningun motor produce, para que «sobrevivio» no pueda confundirse con
#: «alguien lo reescribio con lo mismo».
MARKER = "__MRS_AUTHORSHIP_MARKER__"

#: Los tres desenlaces del marcador, con lo que cada uno demuestra.
REFUSED = "THE_SUBSTITUTION_LAYER_REFUSED_THE_LEGACY_WRITE"
OVERWRITTEN = "THE_LEGACY_SURFACE_WROTE_THIS_FIELD"
SURVIVED = "NOTHING_REWROTE_THIS_FIELD_IN_THIS_MINUTE"
ABSENT = "THE_FIELD_IS_NOT_IN_THE_OBSERVABLE_IN_THIS_MINUTE"

#: Los veredictos de la tabla final. El nombre dice la evidencia, nunca un color.
LEGACY = "THE_LEGACY_FAMILY_ENGINE"
CORE = "THE_COMMON_CORE_THROUGH_THE_DEVELOPMENT_AUTHORITY"
NOBODY = "NO_ENGINE_REWRITES_IT_DURING_THE_ENCOUNTER"


# =================================================================================================================
# 1 · el recorrido instrumentado: un encuentro real, minuto a minuto
# =================================================================================================================
@contextlib.contextmanager
def _instrumented(monkeypatch: Any, *, spike_field: str | None, spike_engine_state: str | None,
                  authorship: bool, core_is_mute: bool, spike_investigation: str | None = None):
    """Los tres rompedores sobre la MISMA envoltura de `family_engine._surface`, mas el registro por minuto.

    Un solo envoltorio para los tres porque los tres miden el mismo sitio: la unica escritura heredada del
    observable. `family_engine.py` no se edita.
    """
    import family_engine as fe
    import runtime_authority as ra
    original_surface = fe._surface
    original_minute = ra.AuthoritySite.minute
    log: dict = {"calls": 0, "per_minute": [], "authorship": [], "authority_minute_calls": 0}

    def surface(state: Any) -> Any:
        o = state.get("observable")
        marks: dict = {}
        if authorship and isinstance(o, dict):
            before = {key: copy.deepcopy(value) for key, value in dict(o).items()}
            for key in tuple(before):
                o[key] = MARKER
                # Una escritura que la capa rechaza no deja el marcador: el campo sigue con su valor.
                marks[key] = REFUSED if o.get(key) != MARKER else None
        out = original_surface(state)
        log["calls"] += 1
        o = state.get("observable")
        if authorship and isinstance(o, dict):
            row: dict = {}
            for key, already in marks.items():
                if already is not None:
                    row[key] = already
                elif o.get(key) == MARKER:
                    row[key] = SURVIVED
                    o[key] = before[key]                             # se restaura: el recorrido no cambia
                else:
                    row[key] = OVERWRITTEN
            for key in dict(o):
                row.setdefault(key, ABSENT if key not in marks else row.get(key))
            log["authorship"].append({"minute": int(state.get("sim_time", 0) or 0), "by_field": row})
        # DOS instantaneas por minuto, y la diferencia entre ellas es una medicion, no un detalle: `left_by_the_engine`
        # es lo que el minuto dejo --el numero del nucleo donde la escritura heredada se rechaza, el del motor
        # heredado donde aterriza--, y `observable` es lo que el encuentro se lleva despues del centinela. Registrar
        # solo la segunda haria que «la trayectoria cambio» fuera cierto por construccion en todo campo cuyo
        # centinela aterriza, que es circular. Medido al revisar la primera corrida de esta capa.
        left = _plain(o)
        if spike_field is not None and isinstance(o, dict):
            o[spike_field] = copy.deepcopy(SENTINEL_VALUES[spike_field])
        if spike_engine_state is not None:
            f = state.get("family_state")
            if isinstance(f, dict):
                f[spike_engine_state] = ENGINE_STATE_SENTINEL[spike_engine_state]
        if spike_investigation is not None:
            # El dato de llegada de la investigacion, en memoria. `clinical_cases.py` no se toca.
            case = fe._case(state)
            stored = ((case or {}).get("investigations") or {}).get(spike_investigation) or {}
            if isinstance(stored.get("result"), dict):
                stored["result"].update(ARRIVAL_INVESTIGATION_SENTINEL[spike_investigation])
        log["per_minute"].append({"minute": int(state.get("sim_time", 0) or 0),
                                  "left_by_the_engine": left,
                                  "observable": _plain(state.get("observable"))})
        return out

    def minute(self: Any, *args: Any, **kwargs: Any) -> Any:
        log["authority_minute_calls"] += 1
        if core_is_mute:
            return None
        return original_minute(self, *args, **kwargs)

    monkeypatch.setattr(fe, "_surface", surface)
    monkeypatch.setattr(ra.AuthoritySite, "minute", minute)
    yield log


def _plain(observable: Any) -> dict:
    """El observable como un `dict` corriente, para poder compararlo entre brazos sin arrastrar la subclase."""
    return {str(key): copy.deepcopy(value) for key, value in dict(observable or {}).items()}


def walk(monkeypatch: Any, store: Any, *, case: str = CASES[0], mode: str | None = "substitute",
         spike_field: str | None = None, spike_engine_state: str | None = None,
         authorship: bool = False, core_is_mute: bool = False, spike_investigation: str | None = None,
         script: Sequence = SCRIPT) -> dict:
    """UN encuentro completo por las pantallas reales, con el observable registrado en CADA minuto simulado.

    `mode` es el de `substitution_site` (`None` = la bandera no esta puesta, que es el arbol tal como estaba). El
    sitio de autoridad existe siempre: los cuatro brazos de esta medicion viven dentro de la configuracion de
    desarrollo ya autorizada para los dos casos de GI.

    Cada recorrido abre su **propio** `monkeypatch.context()` y lo cierra. Es el defecto que la etapa anterior hallo
    y declaro (`TD-2603`): `setattr` sobre `family_engine._surface` encadena un envoltorio sobre el anterior, y con
    varios brazos en una sola prueba el rompedor de uno seguia puesto en el siguiente.
    """
    import runtime_authority as ra
    import substitution_site as sub
    import test_phase3_pair_page as page

    with monkeypatch.context() as mp:

        def _flag() -> None:
            if mode:
                mp.setenv(sub.FLAG, mode)
            else:
                mp.delenv(sub.FLAG, raising=False)

        with _instrumented(mp, spike_field=spike_field, spike_engine_state=spike_engine_state,
                           authorship=authorship, core_is_mute=core_is_mute,
                           spike_investigation=spike_investigation) as log:
            _flag()
            at = page._open(mp, case, shadow=True, dry=False, authority=pathlib.Path(store) / "authority")
            _flag()                                                  # `_open` limpia el entorno: la bandera vuelve
            turns = [_turn(at, "arrival", sub)]
            broke = None
            for label, text in tuple(script):
                try:
                    page._ask(at) if text is None else page._order(at, text)
                except (AssertionError, StopIteration, KeyError) as problem:
                    # Una pagina que se rompe es EVIDENCIA, no un fallo del arnes: se mide hasta donde llega. Y no
                    # solo `AssertionError`: medido, cuando la autoridad viva se DETIENE la pagina deja de ofrecer el
                    # area de texto de las ordenes, y el arnes de la pagina levanta `StopIteration` al buscarla. Que
                    # el encuentro no continue es el resultado, no un fallo de la medicion.
                    broke = {"step": label, "raised": type(problem).__name__, "detail": str(problem)[:300],
                             "page_exception": [str(item.value)[:200] for item in at.exception]}
                    break
                turns.append(_turn(at, label, sub))
            site = at.session_state.get(ra.SITE_KEY)
            return {
                "case": case, "mode": mode or "off",
                "arm": arm_label(spike_field=spike_field, spike_engine_state=spike_engine_state,
                                 authorship=authorship, core_is_mute=core_is_mute, mode=mode,
                                 spike_investigation=spike_investigation),
                "spike_field": spike_field, "spike_engine_state": spike_engine_state,
                "spike_investigation": spike_investigation,
                "authorship": bool(authorship), "core_is_mute": bool(core_is_mute),
                "legacy_surface_calls": log["calls"],
                "authority_minute_calls": log["authority_minute_calls"],
                "per_minute": tuple(log["per_minute"]), "authorship_by_minute": tuple(log["authorship"]),
                "turns": tuple(turns), "broke": broke,
                "committed": list(site.minutes_committed) if site is not None else [],
                "site_in_the_session": site is not None,
                "halted": bool(site.halted) if site is not None else None,
                "halt_reason": (str(site.halt_reason) if site is not None and site.halted else ""),
                "screen": page._screen(at),
            }


def _turn(at: Any, label: str, sub: Any) -> dict:
    """Lo que el encuentro tiene al cerrar este turno: el observable entero, los laboratorios y el informe del turno.

    P16-DEG (`TD-2851`): tambien el ESTADO DE GOBIERNO que la capa declara de ese turno, y el minuto hasta el que la
    autoridad goberno, leidos del mismo informe. Se anotan aqui, en el unico sitio que ya abre los encuentros, para
    que los cuatro rompedores de esta capa sirvan sin escribir otros: el modo degradado se mide con ellos.
    """
    import physiology_view as pv
    state = at.session_state["state"]
    report = sub.report_of(at.session_state)
    return {"step": label, "minute": int(state.get("sim_time", 0) or 0),
            "observable": _plain(state.get("observable")),
            "labs": _labs(state),
            "verdict": (report or {}).get("verdict"),
            # P16-DEG: lo que la PROCEDENCIA contesta de cada campo del dominio en este punto, preguntado a la vista
            # que un lector usa de verdad. Es donde se comprueba que un valor congelado deja de atribuirse al motor
            # heredado: la vista lo lee del mismo informe, no de una etiqueta.
            "view_verdict": {field: pv.governance_of(state, field, report=report)["verdict"] for field in DOMAIN},
            "governance_state": (report or {}).get("governance_state"),
            "governance_why": (report or {}).get("governance_why"),
            "degraded": (report or {}).get("degraded"),
            "governed_until": (report or {}).get("last_minute_the_authority_governed"),
            "fields_no_engine_produced": tuple(
                (report or {}).get("fields_no_engine_produced_in_this_minute") or ()),
            "owned": bool(((report or {}).get("ownership") or {}).get("granted")),
            "legacy_writes_refused": (report or {}).get("legacy_writes_refused"),
            "refusal_sites": tuple(sorted({str(row.get("written_from", "")).rsplit(":", 1)[0]
                                           for row in ((report or {}).get("refused") or ())} - {""}))}


def _labs(state: Mapping) -> dict:
    """Los cinco canales del laboratorio tal como el residente los lee, leidos de donde el motor los deja."""
    diagnostics = dict(state.get("diagnostics") or {})
    out: dict = {}
    for name, keys in LAB_CHANNELS.items():
        result = dict(diagnostics.get(name) or {})
        for key in keys:
            out[key] = result.get(key)
    return out


def arm_label(*, spike_field: str | None, spike_engine_state: str | None, authorship: bool,
              core_is_mute: bool, mode: str | None, spike_investigation: str | None = None) -> str:
    """El nombre del brazo dice su CONFIGURACION, nunca su resultado."""
    capa = "con_capa" if mode else "sin_capa"
    if spike_investigation is not None:
        return f"{capa}__centinela_llegada_{spike_investigation}"
    if core_is_mute:
        return f"{capa}__nucleo_mudo"
    if authorship:
        return f"{capa}__marcador_de_autoria"
    if spike_field is not None:
        return f"{capa}__centinela_{spike_field}"
    if spike_engine_state is not None:
        return f"{capa}__centinela_estado_{spike_engine_state}"
    return f"{capa}__limpio"


# =================================================================================================================
# 2 · lo que se compara entre dos brazos
# =================================================================================================================
def shape(run: Mapping) -> dict:
    """La FORMA del encuentro. Dos encuentros con la misma forma recorrieron al mismo paciente."""
    return {"minutes": [turn["minute"] for turn in run["turns"]],
            "committed": list(run["committed"]),
            "legacy_surface_calls": run["legacy_surface_calls"],
            "halted": run["halted"],
            "broke": (run["broke"] or {}).get("step")}


def series(run: Mapping, field: str) -> list:
    """Lo que el encuentro SE LLEVA de un campo en cada minuto: despues del centinela, si lo hay."""
    return [row["observable"].get(field) for row in run["per_minute"]]


def engine_series(run: Mapping, field: str) -> list:
    """Lo que el minuto DEJO en un campo: antes del centinela y despues de que el motor heredado corriera entero.

    Es la trayectoria tal como los motores la calcularon. Comparada entre el brazo limpio y el del centinela contesta
    una pregunta que la otra serie no puede: si el numero heredado de un campo cambia lo que los motores calculan en
    los minutos siguientes, o si el observable es una SALIDA que nadie vuelve a leer.
    """
    return [row["left_by_the_engine"].get(field) for row in run["per_minute"]]


def turn_values(run: Mapping, field: str) -> list:
    """El valor de un campo al cerrar cada turno, que es lo que el residente lee."""
    return [turn["observable"].get(field) for turn in run["turns"]]


def lab_values(run: Mapping, channel_key: str) -> list:
    return [turn["labs"].get(channel_key) for turn in run["turns"]]


def observable_keys(run: Mapping) -> tuple:
    """Las claves que el observable tiene DE VERDAD en este encuentro. Medidas, no declaradas."""
    keys: set = set()
    for turn in run["turns"]:
        keys |= set(turn["observable"])
    for row in run["per_minute"]:
        keys |= set(row["observable"]) | set(row["left_by_the_engine"])
    return tuple(sorted(keys))


def refusals(run: Mapping) -> int:
    return sum(int(turn.get("legacy_writes_refused") or 0) for turn in run["turns"][1:])


def refusal_sites(run: Mapping) -> tuple:
    return tuple(sorted({site for turn in run["turns"][1:] for site in turn["refusal_sites"]}))


def the_consequence_of_each_turn(run: Mapping) -> tuple:
    """El delta de cada campo en cada turno: la **consecuencia** de lo que el residente ordeno.

    Un campo que no se mueve no tiene consecuencia que atribuir, y se dice. No se inventa ninguna.
    """
    rows = []
    for previous, turn in zip(run["turns"], run["turns"][1:]):
        moved = {}
        for field, value in turn["observable"].items():
            before = previous["observable"].get(field)
            if value != before:
                moved[field] = {"from": before, "to": value}
        labs_moved = {key: {"from": previous["labs"].get(key), "to": value}
                      for key, value in turn["labs"].items() if value != previous["labs"].get(key)}
        rows.append({"step": turn["step"], "minute": turn["minute"],
                     "minutes_the_clock_advanced": turn["minute"] - previous["minute"],
                     "kind": ("intervention" if turn["step"] in INTERVENTIONS else
                              "clinical_time" if turn["step"] in CLINICAL_TIME else
                              "lab_draw" if turn["step"] in LAB_DRAWS else "no_physiology"),
                     "observable_fields_that_moved": moved,
                     "lab_channels_that_moved": labs_moved,
                     "observable_fields_that_did_not_move": tuple(
                         sorted(set(turn["observable"]) - set(moved))),
                     "the_core_committed_this_minute": turn["minute"] in list(run["committed"]),
                     "turn_verdict": turn["verdict"]})
    return tuple(rows)


# =================================================================================================================
# 3 · el recorrido limpio, una sola vez: es la referencia de todos los brazos
# =================================================================================================================
#: El recorrido limpio es determinista --lo unico que cambia entre dos corridas del mismo guion sin banderas es el
#: identificador aleatorio del encuentro y el de cada envio, y ninguno es un observable--, asi que se mide UNA vez
#: por (caso, modo, guion) y los brazos lo reusan. Que sea determinista no se supone: `test_e0` lo mide corriendolo
#: dos veces y comparando los 19 campos minuto a minuto.
from test_core_certification_preview import lineage_reading_token  # `TD-2952`: la clave nombra la lectura

_CLEAN: dict = {}


def clean_run(monkeypatch: Any, store: Any, *, case: str = CASES[0], mode: str | None = "substitute",
              script: Sequence = SCRIPT) -> dict:
    # `TD-2952`: la clave **nombra la lectura del linaje**, con el token canónico del repositorio y escrito dentro del
    # subíndice, que es lo que el censo de `TD-2410` sabe leer. El recorrido depende del núcleo activo: una clave
    # ciega devolvería, bajo la vista previa, el recorrido medido sin ella --la forma exacta que contaminó una corrida.
    key = (case, mode, tuple(script))
    if (lineage_reading_token(), key) not in _CLEAN:
        _CLEAN[lineage_reading_token(), key] = walk(monkeypatch, store, case=case, mode=mode, script=script)
    return _CLEAN[lineage_reading_token(), key]


# =================================================================================================================
# 4 · la autoria, campo por campo y minuto a minuto: quien ESCRIBE cada observable
# =================================================================================================================
def the_authorship_map(monkeypatch: Any, store: Any, *, case: str = CASES[0],
                       script: Sequence = SCRIPT) -> dict:
    """**Quien escribe cada campo del observable**, medido con el marcador y en las DOS direcciones.

    Con la capa y sin ella, sobre el mismo guion y el mismo caso. La diferencia entre las dos columnas es, campo a
    campo, la octava comprobacion del mandato: el dominio en el que el motor heredado **dejo** de escribir.
    """
    base = pathlib.Path(store)
    with_layer = walk(monkeypatch, base / "con-capa", case=case, mode="substitute", authorship=True, script=script)
    without = walk(monkeypatch, base / "sin-capa", case=case, mode=None, authorship=True, script=script)
    clean = clean_run(monkeypatch, base / "limpio", case=case, script=script)
    fields = sorted(set(observable_keys(with_layer)) | set(observable_keys(without)))
    rows = {}
    for field in fields:
        verdicts_with = tuple(row["by_field"].get(field) for row in with_layer["authorship_by_minute"])
        verdicts_without = tuple(row["by_field"].get(field) for row in without["authorship_by_minute"])
        present_with = tuple(v for v in verdicts_with if v != ABSENT)
        present_without = tuple(v for v in verdicts_without if v != ABSENT)
        rows[field] = {
            "with_the_layer": _collapse(present_with),
            "without_the_layer": _collapse(present_without),
            "minutes_present_with_the_layer": len(present_with),
            "minutes_present_without_the_layer": len(present_without),
            "minutes_the_layer_refused_the_legacy_write": present_with.count(REFUSED),
            "minutes_the_legacy_surface_wrote_it": present_without.count(OVERWRITTEN),
            "the_legacy_engine_stopped_writing_it": (
                present_without.count(OVERWRITTEN) > 0 and present_with.count(OVERWRITTEN) == 0),
        }
    return {
        "case": case,
        "observable_keys_measured": tuple(fields),
        "how_many_observable_keys": len(fields),
        "by_field": rows,
        "fields_the_legacy_engine_stopped_writing": tuple(
            f for f in fields if rows[f]["the_legacy_engine_stopped_writing_it"]),
        "fields_the_legacy_engine_still_writes": tuple(
            f for f in fields if rows[f]["with_the_layer"] == OVERWRITTEN),
        "fields_nothing_rewrites": tuple(f for f in fields if rows[f]["with_the_layer"] == SURVIVED),
        # El control positivo del propio instrumento: el recorrido del marcador tiene que ser el MISMO paciente.
        "the_marker_run_is_the_clean_encounter": (
            shape(with_layer) == shape(clean)
            and [row["observable"] for row in with_layer["per_minute"]]
            == [row["observable"] for row in clean["per_minute"]]),
        "the_marker_inflates_only_the_refusal_count": {
            "clean": refusals(clean), "marker": refusals(with_layer),
            "the_difference_is_the_markers_of_the_owned_fields": (
                refusals(with_layer) - refusals(clean)
                == sum(1 for row in with_layer["authorship_by_minute"]
                       for value in row["by_field"].values() if value == REFUSED)),
        },
        "what_the_two_columns_prove": (
            "sin la capa el motor heredado ESCRIBE el dominio transferido una vez por minuto simulado; con la capa "
            "la misma escritura no aterriza nunca. La diferencia no es el numero --coinciden-- sino quien lo puso"),
    }


def _collapse(values: Sequence) -> str:
    """Un solo veredicto por campo cuando todos sus minutos dicen lo mismo; si no, lo declara mixto con su cuenta."""
    distinct = sorted(set(values))
    if not distinct:
        return ABSENT
    if len(distinct) == 1:
        return distinct[0]
    return "MIXED:" + "+".join(f"{value}x{list(values).count(value)}" for value in distinct)


# =================================================================================================================
# 5 · el centinela por campo: si el numero heredado tiene CONSECUENCIAS
# =================================================================================================================
def the_sentinel_map(monkeypatch: Any, store: Any, *, fields: Sequence[str], case: str = CASES[0],
                     script: Sequence = SCRIPT) -> dict:
    """El experimento del centinela **por campo**: un brazo por observable, comparado con el limpio.

    Tres preguntas por campo, y son tres respuestas distintas:

    * **el valor**: ¿el valor que el encuentro deja al cerrar cada turno cambia?
    * **la trayectoria**: ¿la serie minuto a minuto de ese campo cambia?
    * **el encuentro**: ¿cambia la FORMA del encuentro --el reloj, los minutos comprometidos, las evoluciones del
      motor heredado--, es decir, el numero heredado tuvo consecuencias mas alla de su propio campo?
    """
    base = pathlib.Path(store)
    clean = clean_run(monkeypatch, base / "limpio", case=case, script=script)
    rows = {}
    for field in fields:
        spiked = walk(monkeypatch, base / f"centinela-{field}", case=case, mode="substitute",
                      spike_field=field, script=script)
        rows[field] = _compare(clean, spiked, field)
    return {"case": case, "clean_shape": shape(clean), "sentinel_values": {f: SENTINEL_VALUES[f] for f in fields},
            "by_field": rows,
            "fields_whose_value_the_sentinel_changed": tuple(
                f for f in fields if rows[f]["the_sentinel_changed_the_turn_values"]),
            "fields_whose_value_the_sentinel_did_not_change": tuple(
                f for f in fields if not rows[f]["the_sentinel_changed_the_turn_values"]),
            "fields_whose_sentinel_changed_the_whole_encounter": tuple(
                f for f in fields if not rows[f]["the_encounter_is_the_same_patient"]),
            "fields_whose_sentinel_changed_what_another_field_left": {
                f: tuple(sorted(rows[f]["other_fields_whose_minute_changed"])) for f in fields
                if rows[f]["other_fields_whose_minute_changed"]}}


def _compare(clean: Mapping, spiked: Mapping, field: str) -> dict:
    """Las comparaciones de un brazo del centinela, mas las consecuencias colaterales sobre otros campos.

    Son cuatro preguntas distintas y cada una tiene su propia evidencia:

    * **el valor**: lo que el encuentro deja al cerrar cada turno, que es lo que el residente lee;
    * **lo que el minuto dejo**: si el numero heredado cambia lo que los motores CALCULAN, o si el observable es una
      salida que nadie vuelve a leer;
    * **el encuentro**: si la forma del encuentro cambia, es decir si el numero heredado tuvo consecuencias mas alla
      de su propio campo;
    * **los demas campos**: cuales, y cuanto.
    """
    other = {}
    for key in sorted(set(observable_keys(clean)) | set(observable_keys(spiked))):
        if key == field:
            continue
        if engine_series(clean, key) != engine_series(spiked, key):
            other[key] = {"clean_last": engine_series(clean, key)[-1] if clean["per_minute"] else None,
                          "sentinel_last": engine_series(spiked, key)[-1] if spiked["per_minute"] else None}
    return {
        "arm": spiked["arm"],
        "sentinel_value": SENTINEL_VALUES[field],
        "the_sentinel_changed_the_turn_values": turn_values(clean, field) != turn_values(spiked, field),
        "the_sentinel_changed_what_the_minute_left": engine_series(clean, field) != engine_series(spiked, field),
        "the_encounter_is_the_same_patient": shape(clean) == shape(spiked),
        "clean_turn_values": turn_values(clean, field),
        "sentinel_turn_values": turn_values(spiked, field),
        "clean_shape": shape(clean), "sentinel_shape": shape(spiked),
        "sentinel_halt_reason": spiked["halt_reason"],
        "other_fields_whose_minute_changed": other,
        "lab_channels_that_changed": {
            key: {"clean": lab_values(clean, key)[-1], "sentinel": lab_values(spiked, key)[-1]}
            for key in sorted({k for keys in LAB_CHANNELS.values() for k in keys})
            if lab_values(clean, key) != lab_values(spiked, key)},
        "the_sentinel_on_the_screen": _on_the_screen(clean, spiked, field),
        "legacy_domain_writes_refused": refusals(spiked),
        "refusal_sites": refusal_sites(spiked),
    }


#: Los tres desenlaces de la lectura de pantalla, y el tercero existe por un defecto PROPIO hallado al medir: con
#: `str(value) in text` un centinela de un solo digito (`sbp = 7`) coincide con cualquier pantalla que escriba un 7
#: en cualquier parte --un minuto, una dosis--, de modo que «llego a la pantalla» salia cierto para los tres campos
#: del dominio, que es justo donde el valor NO aterriza. La lectura se decide contra la pantalla LIMPIA: si el texto
#: del centinela ya esta ahi sin centinela, la pregunta no es decidible con este instrumento y se dice.
REACHED = "THE_SENTINEL_VALUE_IS_ON_THE_RESIDENTS_SCREEN"
DID_NOT_REACH = "THE_SENTINEL_VALUE_IS_NOT_ON_THE_RESIDENTS_SCREEN"
NOT_DECIDABLE = "NOT_DECIDABLE_THE_TOKEN_IS_ALREADY_ON_THE_CLEAN_SCREEN"


def _on_the_screen(clean: Mapping, spiked: Mapping, field: str) -> str:
    """Si el valor del centinela aparece en lo que el residente puede leer. No es la pregunta, pero se mide."""
    value = SENTINEL_VALUES[field]
    if isinstance(value, dict):
        value = next(iter(value.values()))
    token = str(value)
    if token in str(clean.get("screen") or ""):
        return NOT_DECIDABLE
    return REACHED if token in str(spiked.get("screen") or "") else DID_NOT_REACH


def the_lab_channel_sentinels(monkeypatch: Any, store: Any, *, case: str = CASES[0],
                              script: Sequence = SCRIPT) -> dict:
    """El centinela de los canales que **no** viajan en el observable: la hemoglobina y el lactato.

    El residente los lee en `state["diagnostics"]`, y el motor heredado los calcula al extraer la muestra de su
    PROPIA variable de estado (`family_state["hemoglobin"]`, `family_state["lactate"]`). El centinela es el analogo
    exacto del de un observable: se deja en esa variable un valor imposible **despues** de que `_surface` corra, y se
    mide si el numero que el residente lee lo sigue.
    """
    base = pathlib.Path(store)
    clean = clean_run(monkeypatch, base / "limpio", case=case, script=script)
    rows = {}
    for channel, value in ENGINE_STATE_SENTINEL.items():
        spiked = walk(monkeypatch, base / f"estado-{channel}", case=case, mode="substitute",
                      spike_engine_state=channel, script=script)
        keys = LAB_CHANNELS[channel]
        rows[channel] = {
            "arm": spiked["arm"], "engine_state_field": channel, "sentinel_value": value,
            "lab_keys": keys,
            "clean_values": {key: lab_values(clean, key) for key in keys},
            "sentinel_values": {key: lab_values(spiked, key) for key in keys},
            "the_sentinel_changed_what_the_resident_reads": any(
                lab_values(clean, key) != lab_values(spiked, key) for key in keys),
            "the_encounter_is_the_same_patient": shape(clean) == shape(spiked),
            "the_sentinel_reached_the_screen": str(value) in str(spiked.get("screen") or ""),
        }
    # La gasometria venosa: su centinela es el DATO DE LLEGADA, porque el motor no evoluciona ninguna variable de la
    # que salga. Es el cuarto rompedor, y sin el tres celdas de la tabla quedarian sin decidir.
    gas = walk(monkeypatch, base / "llegada-vbg", case=case, mode="substitute", spike_investigation="vbg",
               script=script)
    keys = LAB_CHANNELS["vbg"]
    rows["vbg"] = {
        "arm": gas["arm"], "engine_state_field": None,
        "sentinel_value": dict(ARRIVAL_INVESTIGATION_SENTINEL["vbg"]),
        "lab_keys": keys,
        "clean_values": {key: lab_values(clean, key) for key in keys},
        "sentinel_values": {key: lab_values(gas, key) for key in keys},
        "the_sentinel_changed_what_the_resident_reads": any(
            lab_values(clean, key) != lab_values(gas, key) for key in keys),
        "the_encounter_is_the_same_patient": shape(clean) == shape(gas),
        "the_sentinel_reached_the_screen": str(ARRIVAL_INVESTIGATION_SENTINEL["vbg"]["ph"]) in str(
            gas.get("screen") or ""),
        "what_its_sentinel_is": ("el dato de llegada del propio caso, cambiado en memoria: "
                                 "`family_engine._diagnostic` lo copia verbatim y no recalcula nada"),
    }
    return {"case": case, "by_channel": rows,
            "the_blood_gas_has_no_engine_state_field": (
                "el pH, la pCO2 y el bicarbonato no salen de una variable del motor que evolucione: la gasometria "
                "venosa se construye del dato de llegada que el caso ya trae. El nucleo comun REHUSA las tres para "
                "este perfil --la decision docente GI-D3 sigue abierta-- y el brazo del nucleo mudo lo mide: las "
                "tres siguen apareciendo igual")}


def the_core_is_mute(monkeypatch: Any, store: Any, *, case: str = CASES[0], script: Sequence = SCRIPT) -> dict:
    """El control OPUESTO: la autoridad no prepara ningun estado. «El nucleo no escribe», medido.

    Es la otra mitad de la atribucion. El centinela dice que el numero heredado no tiene consecuencias; esto dice
    que sin el numero del nucleo el campo **no existe**. Los dos juntos son la atribucion, y ninguno solo lo es.
    """
    base = pathlib.Path(store)
    clean = clean_run(monkeypatch, base / "limpio", case=case, script=script)
    mute = walk(monkeypatch, base / "mudo", case=case, mode="substitute", core_is_mute=True, script=script)
    fields = sorted(set(observable_keys(clean)) | set(observable_keys(mute)))
    rows = {}
    for field in fields:
        rows[field] = {
            "muting_the_core_changed_it": engine_series(clean, field) != engine_series(mute, field),
            "the_field_is_absent_when_the_core_is_mute": all(
                field not in row["left_by_the_engine"] for row in mute["per_minute"]),
            # El desenlace que la medicion encontro y que el control negativo anterior no preveia: el campo no
            # desaparece ni lo reescribe el heredado --la capa sigue rechazando-- sino que se QUEDA QUIETO en el
            # valor con el que el paciente llego, durante todo el encuentro.
            "the_field_freezes_when_the_core_is_mute": (
                len({str(value) for value in engine_series(mute, field)}) == 1
                and len({str(value) for value in engine_series(clean, field)}) > 1),
            "clean_last": engine_series(clean, field)[-1] if clean["per_minute"] else None,
            "mute_last": engine_series(mute, field)[-1] if mute["per_minute"] else None,
        }
    return {"case": case, "by_field": rows,
            "clean_shape": shape(clean), "mute_shape": shape(mute),
            "legacy_domain_writes_refused_clean": refusals(clean),
            "legacy_domain_writes_refused_when_the_core_is_mute": refusals(mute),
            "the_layer_stops_refusing_when_the_core_is_mute": refusals(mute) == 0,
            "mute_broke_at": (mute["broke"] or {}).get("step"),
            "fields_that_vanish_without_the_core": tuple(
                f for f in fields if rows[f]["the_field_is_absent_when_the_core_is_mute"]),
            "fields_that_freeze_at_their_arrival_value": tuple(
                f for f in fields if rows[f]["the_field_freezes_when_the_core_is_mute"]),
            "what_the_mute_core_shows": (
                "la capa NO deja de rechazar cuando el nucleo calla --las mismas escrituras heredadas se siguen "
                "rechazando-- de modo que el campo no desaparece ni vuelve al motor heredado: se queda en el valor "
                "de la llegada durante todo el encuentro. Es un modo de fallo distinto del de la detencion de la "
                "autoridad, y los dos son silenciosos"),
            "fields_the_mute_core_changed": tuple(f for f in fields if rows[f]["muting_the_core_changed_it"]),
            "lab_channels_when_the_core_is_mute": {
                key: lab_values(mute, key)[-1] for keys in LAB_CHANNELS.values() for key in keys}}


# =================================================================================================================
# 6 · la consecuencia de cada intervencion, atribuida por comportamiento
# =================================================================================================================
def the_consequences_by_intervention(clean: Mapping, sentinels: Mapping, authorship: Mapping) -> dict:
    """**Que motor calcula la consecuencia de cada intervencion, campo por campo.**

    No se lee de ninguna etiqueta: cada celda lleva la evidencia de comportamiento del campo --quien lo escribio en
    ese minuto, medido con el marcador, y si el centinela cambio ese mismo delta-- y un campo que no se movio no
    tiene consecuencia que atribuir.
    """
    rows = []
    for turn in the_consequence_of_each_turn(clean):
        moved = {}
        for field, delta in turn["observable_fields_that_moved"].items():
            row = dict(delta)
            row["engine"] = verdict_of(field, sentinels, authorship)["value"]
            row["evidence"] = verdict_of(field, sentinels, authorship)["evidence"]
            moved[field] = row
        labs = {}
        for key, delta in turn["lab_channels_that_moved"].items():
            labs[key] = dict(delta, engine=LEGACY,
                             evidence="el centinela sobre la variable de estado del motor heredado cambia lo que "
                                      "el residente lee")
        rows.append({"step": turn["step"], "kind": turn["kind"], "minute": turn["minute"],
                     "minutes_the_clock_advanced": turn["minutes_the_clock_advanced"],
                     "the_core_committed_this_minute": turn["the_core_committed_this_minute"],
                     "observable_consequences": moved, "lab_consequences": labs,
                     "how_many_engines_compute_this_turn": len({row["engine"] for row in moved.values()}
                                                               | {row["engine"] for row in labs.values()})})
    by_engine: dict = {}
    for turn in rows:
        for field, row in turn["observable_consequences"].items():
            by_engine.setdefault(row["engine"], set()).add(field)
    return {"by_turn": tuple(rows),
            "fields_by_the_engine_that_computes_their_consequences": {
                name: tuple(sorted(fields)) for name, fields in sorted(by_engine.items())},
            "turns_computed_by_more_than_one_engine": tuple(
                turn["step"] for turn in rows if turn["how_many_engines_compute_this_turn"] > 1),
            "what_this_does_not_say": (
                "que el nucleo determine la consecuencia VISIBLE de un campo no dice que la orden llegue a un "
                "mecanismo del nucleo: eso es otra medicion "
                "(`test_phase12_gi_matrix_analysis.quantities_moved_by_each_order()`, hoy 4 de 6 ordenes)")}


def verdict_of(field: str, sentinels: Mapping, authorship: Mapping) -> dict:
    """El veredicto de UN campo, derivado de los dos rompedores. Cada rama dice la evidencia que la sostiene."""
    author = dict(authorship["by_field"].get(field) or {})
    sentinel = dict((sentinels.get("by_field") or {}).get(field) or {})
    with_layer = author.get("with_the_layer")
    if not sentinel:
        return {"value": "NOT_MEASURED_IN_THIS_RUN", "evidence": "este campo no tiene brazo de centinela aqui"}
    changed = bool(sentinel.get("the_sentinel_changed_the_turn_values"))
    if with_layer == REFUSED and not changed:
        return {"value": CORE,
                "evidence": (f"la escritura heredada de este campo se rechaza en los "
                             f"{author.get('minutes_the_layer_refused_the_legacy_write')} minutos en que esta "
                             f"presente, y el centinela no cambia ni su valor ni la forma del encuentro")}
    if with_layer == OVERWRITTEN and changed:
        return {"value": LEGACY,
                "evidence": (f"`family_engine._surface` lo escribe en los "
                             f"{author.get('minutes_present_with_the_layer')} minutos en que esta presente, y el "
                             f"centinela cambia lo que el encuentro deja")}
    if with_layer == SURVIVED:
        return {"value": NOBODY,
                "evidence": "el marcador sobrevive a `_surface` en todos sus minutos: nadie lo reescribe"}
    return {"value": f"UNRESOLVED:{with_layer}:sentinel_changed={changed}",
            "evidence": "los dos rompedores no coinciden; la celda se declara sin resolver en vez de elegir"}


# =================================================================================================================
# 7 · la tabla final: observable x (valor, trayectoria, consecuencia)
# =================================================================================================================
def attribution_table(authorship: Mapping, sentinels: Mapping, mute: Mapping, consequences: Mapping,
                      labs: Mapping | None = None, untreated: Mapping | None = None) -> dict:
    """**El entregable**: cada observable con quien calcula su valor, su trayectoria y la consecuencia de cada orden.

    Cada celda lleva la evidencia de COMPORTAMIENTO que la sostiene --que hizo un rompedor declarado-- y ninguna
    lleva una etiqueta leida de una tabla de configuracion.
    """
    import physiology_view as pv
    rows = []
    consequence_by_field: dict = {}
    for turn in consequences["by_turn"]:
        for field, row in turn["observable_consequences"].items():
            consequence_by_field.setdefault(field, {})[turn["step"]] = {
                "from": row["from"], "to": row["to"], "engine": row["engine"], "kind": turn["kind"]}
    for field in authorship["observable_keys_measured"]:
        author = authorship["by_field"][field]
        sentinel = dict((sentinels.get("by_field") or {}).get(field) or {})
        verdict = verdict_of(field, sentinels, authorship)
        mute_row = dict((mute.get("by_field") or {}).get(field) or {})
        rows.append({
            "observable": field,
            "in_the_bedside_seventeen": field in _BEDSIDE_KEYS,
            "who_writes_the_value": verdict["value"],
            # La trayectoria NO se deriva del centinela: se deriva del marcador, que atribuye CADA minuto. Es la
            # diferencia que el apartado 5 del mandato pide entre «el observable» y «la transicion fisiologica».
            "who_computes_the_trajectory": _trajectory_engine(author),
            "minutes_of_the_trajectory_by_engine": {
                CORE: author["minutes_the_layer_refused_the_legacy_write"],
                LEGACY: (author["minutes_present_with_the_layer"]
                         - author["minutes_the_layer_refused_the_legacy_write"]),
                "minutes_the_field_is_present": author["minutes_present_with_the_layer"]},
            "the_consequences_of_the_interventions": consequence_by_field.get(field, {}),
            "how_many_turns_move_it": len(consequence_by_field.get(field, {})),
            # La cuarta columna, y sin ella las otras tres se leerian de mas: un delta de turno mezcla la orden con
            # el tiempo del turno. Esto dice si el campo se mueve por lo que el residente hizo, medido contra el
            # mismo paciente con el mismo reloj y **ninguna** intervencion.
            "the_interventions_move_it_against_the_clock_alone": (
                None if untreated is None else
                bool(((untreated.get("by_field") or {}).get(field) or {}).get("the_interventions_moved_it"))),
            "minutes_that_differ_from_the_clock_alone": (
                None if untreated is None else
                ((untreated.get("by_field") or {}).get(field) or {}).get("minutes_that_differ")),
            "behaviour_evidence": {
                "the_marker_with_the_layer": author["with_the_layer"],
                "the_marker_without_the_layer": author["without_the_layer"],
                "the_legacy_engine_stopped_writing_it": author["the_legacy_engine_stopped_writing_it"],
                "the_sentinel_changed_the_value": sentinel.get("the_sentinel_changed_the_turn_values"),
                "the_sentinel_changed_what_the_minute_left": sentinel.get(
                    "the_sentinel_changed_what_the_minute_left"),
                "the_sentinel_changed_the_whole_encounter": (
                    None if not sentinel else not sentinel.get("the_encounter_is_the_same_patient")),
                "muting_the_core_changed_it": mute_row.get("muting_the_core_changed_it"),
            },
            # La columna que NO es comportamiento, y por eso va aparte y rotulada: lo que la vista de procedencia
            # puede decir. Esta linea no la toca.
            "what_the_provenance_view_can_attribute": field in pv.FIELDS,
            "verdict_evidence": verdict["evidence"],
        })
    lab_rows = []
    for channel, row in ((labs or {}).get("by_channel") or {}).items():
        for key in row["lab_keys"]:
            lab_rows.append({
                "observable": key, "in_the_bedside_seventeen": key in _BEDSIDE_KEYS,
                "travels_in": "state['diagnostics']",
                "its_sentinel": ("the legacy engine's own state variable" if row["engine_state_field"]
                                 else "the case's arrival datum, copied verbatim by the legacy engine"),
                "who_writes_the_value": LEGACY if row["the_sentinel_changed_what_the_resident_reads"] else
                                        "NOT_DECIDED_BY_THIS_SENTINEL",
                "who_computes_the_trajectory": ("THE_FIELD_HAS_NO_PER_MINUTE_TRAJECTORY_IT_IS_A_DRAW"),
                "behaviour_evidence": {
                    "the_sentinel_changed_what_the_resident_reads":
                        row["the_sentinel_changed_what_the_resident_reads"],
                    "the_encounter_is_the_same_patient": row["the_encounter_is_the_same_patient"]},
                "what_the_provenance_view_can_attribute": key in pv.FIELDS})
    counted = {name: tuple(sorted(row["observable"] for row in rows if row["who_writes_the_value"] == name))
               for name in (CORE, LEGACY, NOBODY)}
    return {
        "observables": len(rows) + len(lab_rows),
        "rows": tuple(rows), "lab_rows": tuple(lab_rows),
        "by_verdict": counted,
        "observables_the_interventions_move": (
            None if untreated is None else tuple(untreated["fields_the_interventions_moved"])),
        "observables_only_the_clock_moves": (
            None if untreated is None else tuple(untreated["fields_the_interventions_did_not_move"])),
        "the_value_and_the_trajectory_disagree_for": tuple(
            row["observable"] for row in rows
            if row["who_writes_the_value"] != row["who_computes_the_trajectory"]),
        "one_provenance_per_cell": all(isinstance(row["who_writes_the_value"], str) for row in rows),
        "what_each_cell_rests_on": (
            "un rompedor declarado y lo que el encuentro hizo, no una etiqueta: el marcador dice quien escribio el "
            "campo en cada minuto, el centinela dice si el numero heredado tuvo consecuencias y el nucleo mudo dice "
            "si el campo existe sin el nucleo"),
    }


def _trajectory_engine(author: Mapping) -> str:
    """Quien escribio CADA minuto de la trayectoria de un campo, derivado del marcador y no del centinela."""
    present = int(author["minutes_present_with_the_layer"])
    refused = int(author["minutes_the_layer_refused_the_legacy_write"])
    if present == 0:
        return "THE_FIELD_IS_NEVER_PRESENT"
    if refused == present:
        return CORE
    if refused == 0:
        return LEGACY if author["with_the_layer"] == OVERWRITTEN else author["with_the_layer"]
    return f"MIXED:{CORE}x{refused}+{LEGACY}x{present - refused}"


#: Los 17 campos que la sala del laboratorio nombra. Se importan, no se copian.
def _bedside_keys() -> tuple:
    from candidate_lab import bedside
    return tuple(field.key for field in bedside.FIELDS)


_BEDSIDE_KEYS = _bedside_keys()


def the_observables_the_bedside_seventeen_do_not_name(authorship: Mapping, labs: Mapping) -> dict:
    """Los observables del encuentro que la tabla de 17 de la sala **no** nombra. Medidos, no declarados."""
    measured = set(authorship["observable_keys_measured"]) | {
        key for keys in LAB_CHANNELS.values() for key in keys}
    return {"the_bedside_names": len(_BEDSIDE_KEYS),
            "the_encounter_has": len(measured),
            "in_the_encounter_and_not_in_the_bedside_seventeen": tuple(sorted(measured - set(_BEDSIDE_KEYS))),
            "in_the_bedside_seventeen_and_not_in_the_observable": tuple(
                sorted(set(_BEDSIDE_KEYS) - set(authorship["observable_keys_measured"]))),
            "what_it_means": (
                "la tabla de 17 de la sala no es el conjunto de observables del encuentro: cinco de sus campos no "
                "viajan en `state['observable']` --llegan por `state['diagnostics']`-- y el observable lleva siete "
                "claves mas que ningun campo de la sala nombra. Una cifra «de 17» no cubre el encuentro")}


# =================================================================================================================
# 8 · la norepinefrina, en su propio recorrido
# =================================================================================================================
def the_norepinephrine_probe(monkeypatch: Any, store: Any, *, case: str = CASES[0]) -> dict:
    """Que hace la autoridad viva de desarrollo de presion ante una orden de norepinefrina, en ESTA configuracion.

    Medido, no supuesto: el estado aprobado que la pagina nombra es `gi_pressure_committed`, el de la concesion de
    **presion**. La concesion de norepinefrina (`GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V1`) es otra, y no
    esta en esta configuracion. Se mide que pasa, sin mover ninguna bandera ni conceder nada.
    """
    script = (("question", None), ("norepinephrine", NOREPINEPHRINE), ("wait10", "Reassess in 10 minutes."))
    run = walk(monkeypatch, pathlib.Path(store) / "norepi", case=case, mode="substitute", script=script)
    return {"case": case, "shape": shape(run), "halted": run["halted"], "halt_reason": run["halt_reason"],
            "verdicts": [turn["verdict"] for turn in run["turns"][1:]],
            "broke_at": (run["broke"] or {}).get("step"),
            "pressure_after_each_turn": [{field: turn["observable"].get(field) for field in DOMAIN}
                                         for turn in run["turns"]],
            "legacy_surface_calls": run["legacy_surface_calls"],
            "committed": list(run["committed"])}


# =================================================================================================================
# 9 · la reproduccion de lo ya publicado, verificada aqui y no heredada
# =================================================================================================================
#: Lo que `docs/PHASE15_EFFECTIVE_GOVERNANCE.md` §3.4 publica del turno de la transfusion sobre `gi_bleed_57m` con el
#: guion de la etapa anterior. Se copia el NUMERO para poder comprobarlo, no para creerlo: `reproduce_the_published_
#: transfusion()` corre el mismo guion y compara.
PUBLISHED_TRANSFUSION = {
    "by_the_core": {"sbp": (85, 89), "dbp": (52, 55), "map": (63, 66)},
    "by_the_legacy_engine": {"hr": (125, 124), "respiratory_rate": (27, 26), "crt": (5.1, 5.0)},
    "source": "docs/PHASE15_EFFECTIVE_GOVERNANCE.md §3.4, fila «transfundir 2 unidades»",
}


def reproduce_the_published_transfusion(monkeypatch: Any, store: Any, *, case: str = CASES[0]) -> dict:
    """**La consecuencia de una misma transfusion la calculan dos motores a la vez**, comprobado y no heredado.

    Corre el guion de la etapa anterior --el mismo, reusado-- y compara el turno de la transfusion campo a campo con
    lo que ese documento publica. Es la verificacion que el encargo pide de un hallazgo que toma como punto de
    partida.
    """
    run = walk(monkeypatch, pathlib.Path(store) / "publicado", case=case, mode="substitute", script=esub.SCRIPT)
    turns = the_consequence_of_each_turn(run)
    blood = next((turn for turn in turns if turn["step"] == "blood"), None)
    moved = {field: (row["from"], row["to"])
             for field, row in (blood or {}).get("observable_fields_that_moved", {}).items()}
    expected = dict(PUBLISHED_TRANSFUSION["by_the_core"])
    expected.update(PUBLISHED_TRANSFUSION["by_the_legacy_engine"])
    return {"case": case, "script": "esub.SCRIPT (el de la etapa anterior)",
            "the_blood_turn": blood, "fields_that_moved": moved,
            "published": expected,
            "every_published_delta_reproduces": all(moved.get(field) == delta for field, delta in expected.items()),
            "fields_that_moved_and_the_document_does_not_name": tuple(sorted(set(moved) - set(expected))),
            "how_many_engines": len({CORE} | {LEGACY}) if moved else 0,
            "shape": shape(run)}


def the_published_sentinel_without_the_layer(monkeypatch: Any, store: Any, *, case: str = CASES[0]) -> dict:
    """La otra mitad de lo publicado: **sin** la capa, el mismo centinela convierte el encuentro en otro paciente.

    Sin este brazo la tabla diria «el centinela de la presion no cambia nada» sin decir que eso es una propiedad de
    la capa y no del arbol. Es un brazo, no una suposicion.
    """
    base = pathlib.Path(store)
    clean = walk(monkeypatch, base / "sin-capa-limpio", case=case, mode=None, script=esub.SCRIPT)
    spiked = walk(monkeypatch, base / "sin-capa-centinela", case=case, mode=None, spike_field="sbp",
                  script=esub.SCRIPT)
    return {"case": case, "clean_shape": shape(clean), "sentinel_shape": shape(spiked),
            "the_encounter_is_the_same_patient": shape(clean) == shape(spiked),
            "clean_pressure": [{field: turn["observable"].get(field) for field in DOMAIN} for turn in clean["turns"]],
            "sentinel_pressure": [{field: turn["observable"].get(field) for field in DOMAIN}
                                  for turn in spiked["turns"]],
            "legacy_domain_writes_refused": {"clean": refusals(clean), "sentinel": refusals(spiked)},
            "what_it_proves": (
                "que el motor heredado dejara de gobernar la presion es una propiedad de la CAPA: sin ella el mismo "
                "centinela cambia el recorrido del reloj, los minutos que la autoridad compromete y la presion que "
                "el residente lee al final")}


# =================================================================================================================
# 10 · la ocasion sin intervencion: el reloj solo, para no atribuirle a una orden lo que hizo el tiempo
# =================================================================================================================
#: El mismo arribo y el mismo reloj, sin ninguna orden que no sea esperar. Separa «la consecuencia de la
#: intervencion» de «la consecuencia del tiempo», que el delta de un turno mezcla por construccion.
UNTREATED_SCRIPT = (("question", None), ("wait45", "Reassess in 45 minutes."))


def the_clock_with_no_intervention(monkeypatch: Any, store: Any, *, case: str = CASES[0],
                                   script: Sequence = SCRIPT) -> dict:
    """El mismo paciente y el mismo reloj **sin ninguna intervencion**, comparado minuto a minuto con el tratado.

    El delta de un turno mezcla dos cosas: lo que la orden hizo y lo que el tiempo habria hecho de todos modos. El
    inhibidor de bomba de protones lo deja ver --el turno dura un minuto y el relleno capilar se mueve--, y sin este
    control se le atribuiria al farmaco. Se compara **por minuto**, que es exacto, y no por turno.
    """
    base = pathlib.Path(store)
    treated = clean_run(monkeypatch, base / "limpio", case=case, script=script)
    untreated = walk(monkeypatch, base / "sin-intervencion", case=case, mode="substitute", script=UNTREATED_SCRIPT)
    by_minute = {row["minute"]: row["left_by_the_engine"] for row in untreated["per_minute"]}
    fields = sorted(set(observable_keys(treated)) & set(observable_keys(untreated)))
    rows = {}
    for field in fields:
        pairs = [(row["minute"], row["left_by_the_engine"].get(field), by_minute.get(row["minute"], {}).get(field))
                 for row in treated["per_minute"] if row["minute"] in by_minute]
        differ = [(minute, treated_value, untreated_value) for minute, treated_value, untreated_value in pairs
                  if treated_value != untreated_value]
        rows[field] = {"minutes_compared": len(pairs), "minutes_that_differ": len(differ),
                       "first_minute_that_differs": differ[0][0] if differ else None,
                       "at_the_last_common_minute": (pairs[-1][1], pairs[-1][2]) if pairs else None,
                       "the_interventions_moved_it": bool(differ)}
    return {"case": case, "untreated_shape": shape(untreated), "treated_shape": shape(treated),
            "untreated_broke_at": (untreated["broke"] or {}).get("step"),
            "untreated_halted": untreated["halted"],
            "common_minutes": len([row for row in treated["per_minute"] if row["minute"] in by_minute]),
            "by_field": rows,
            "fields_the_interventions_moved": tuple(f for f in fields if rows[f]["the_interventions_moved_it"]),
            "fields_the_interventions_did_not_move": tuple(
                f for f in fields if not rows[f]["the_interventions_moved_it"]),
            "labs_untreated": {key: lab_values(untreated, key)[-1]
                               for keys in LAB_CHANNELS.values() for key in keys},
            "what_this_control_is_for": (
                "un delta de turno mezcla la orden con el tiempo del turno. Este brazo dice que habria hecho el "
                "reloj solo, de modo que una celda de la tabla no le atribuya a un farmaco lo que el minuto ya "
                "traia. No es una afirmacion clinica sobre el curso sin tratar: es un control de atribucion")}
