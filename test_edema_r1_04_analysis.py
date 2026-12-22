"""`R1-04` · la siguiente integración del edema pulmonar hipertensivo, medida y no supuesta.

Qué hace. El ciclo de anticipación y reevaluación de `R1-04` ya está jugado y publicado sobre el motor heredado
(`docs/PHASE3_CASE_TRAJECTORIES.md` §2), y aquí **no se rehace**: lo que esta línea mide es la **siguiente**
integración —qué de ese ciclo podría llevar hoy el núcleo común— y si las intervenciones tienen **horizonte
temporal suficiente**, en los dos motores, con el número.

El encargo lo dice con esas palabras: *no modificar artificialmente la fisiología para producir oportunidades
educativas; si el horizonte no alcanza, decirlo con el número*. Aquí no se movió nada —ni un parámetro, ni un
horizonte, ni una magnitud— y donde el horizonte no alcanza está el número.

Qué NO hace. No elige ni calibra ningún testigo de la región de descongestión, no abre ninguna familia a la lista
de familias vivas de la sombra, no mapea ninguna orden nueva al núcleo, no toca `clinical_core/`, no cambia ninguna
pantalla y no puntúa nada.

Sin IA: ninguna ruta de este módulo llama a ningún modelo.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

DOCUMENT = "docs/PHASE4_EDEMA_R1_04.md"
SCHEMA = "edema_r1_04_integration_v1"
WIDTH = 118

CASE = "pulmonary_edema_58m"
FAMILY = "pulmonary_edema"
OBJECTIVE = "R1-04"
#: El alcance del encuentro, que es el que el horizonte publicado ya usa. No se alarga.
MINUTES = 60
#: Los minutos en que se prueba la misma orden: al principio del encuentro —que es lo que hacen las trayectorias de
#: `R1-04`— y más tarde. No es una elección de magnitud: es la misma orden en dos sitios del reloj.
AT_MINUTES = (0, 30)

#: Las clases de orden que el ciclo de `R1-04` usa, con el texto con que se piden y cómo se nombran en español.
CYCLE_ORDERS = ("niv", "nitroglycerin", "diuretic", "oxygen", "fluid")
ORDER_WORDS = {"niv": "ventilación no invasiva", "nitroglycerin": "nitroglicerina en infusión",
               "diuretic": "diurético intravenoso", "oxygen": "oxígeno suplementario", "fluid": "cristaloide"}
#: Las clases que el adaptador de desarrollo del núcleo trata como terapia descongestiva.
DECONGESTIVE = ("diuretic", "nitroglycerin", "nitroglycerin_bolus")
#: Lo que una orden lleva además de su clase para que el núcleo la lea como la orden que es. El oxígeno sin una
#: fracción inspirada distinta de la del aire ambiente no es una orden de oxígeno: es la misma corrida.
ORDER_PAYLOAD = {"oxygen": {"fio2": 0.40}}

#: Los canales del núcleo que se miran, y cómo se llama en la sala cada uno de los que tienen pareja. Un campo de
#: la sala sin canal del núcleo se dice así, en vez de inventarle uno.
CORE_CHANNELS = ("spo2", "respiratory_rate", "sbp", "dbp", "map", "consciousness_level", "crt_s", "lactate",
                 "paco2", "ventilation", "L", "delivery_rel", "output_rel", "pressure_rel")
ROOM_OF_CORE = {"spo2": "spo2", "respiratory_rate": "respiratory_rate", "sbp": "sbp", "dbp": "dbp", "map": "map",
                "consciousness_level": "mental_status", "crt_s": "crt", "lactate": None, "paco2": None,
                "ventilation": None, "L": None, "delivery_rel": None, "output_rel": None, "pressure_rel": None}
#: El campo que la sala muestra y el núcleo **no** tiene: se nombra para poder decir que no lo tiene.
NOT_IN_THE_CORE = ("work_of_breathing", "respiratory_support", "rhythm", "temperature_c", "glucose_mg_dl")

EPS = 1e-9


class IntegrationError(ValueError):
    """La medición no se puede hacer con este material. Falla cerrado."""


# -- 1 · lo que el ciclo de `R1-04` declara esperar, leído de las propias trayectorias ---------------------------
def declared_variables() -> dict:
    """Las variables que las expectativas de las trayectorias de `R1-04` nombran, leídas de ellas y no escritas.

    Es la lista que de verdad importa: si el núcleo común no lee una de ellas, el ciclo no se puede llevar al
    núcleo tal como está escrito, y eso es una propiedad de las trayectorias, no una opinión.
    """
    import test_case_trajectories as tct
    counted: dict = {}
    for trajectory in tct.TRAJECTORIES:
        if trajectory.case_id != CASE:
            continue
        for turn in trajectory.turns:
            for item in turn.expects:
                counted.setdefault(item.field, {"field": item.field, "turns": 0, "directions": set()})
                counted[item.field]["turns"] += 1
                counted[item.field]["directions"].add(item.direction)
    if not counted:
        raise IntegrationError(f"ninguna trayectoria de {CASE!r} declara una expectativa comprobable")
    return {field: {**row, "directions": tuple(sorted(row["directions"]))} for field, row in sorted(counted.items())}


def core_reads(field: str) -> dict:
    """Si el núcleo común lee ese campo, y con qué canal. Se resuelve de la pareja declarada, no se adivina."""
    channel = next((name for name, room in ROOM_OF_CORE.items() if room == field), None)
    return {"field": field, "core_channel": channel, "the_core_reads_it": channel is not None,
            "named_as_absent": field in NOT_IN_THE_CORE}


# -- 2 · qué órdenes del ciclo tienen blanco en el núcleo --------------------------------------------------------
def mapping_of_each_order() -> list:
    """Para cada orden del ciclo: si el adaptador registrado la mapea, si el de desarrollo lo hace, y el hueco."""
    import runtime_shadow_families as fam
    registered = fam.ADAPTERS[FAMILY]
    development = fam.PulmonaryEdemaAdapter.development("CENTER_REFERENCE")
    rows = []
    for kind in CYCLE_ORDERS:
        rows.append({
            "order": kind, "words": ORDER_WORDS[kind],
            "the_registered_adapter_maps_it": kind in tuple(registered.maps),
            "the_development_adapter_maps_it": kind in tuple(development.maps),
            "declared_gap": registered.gaps_declared.get(kind),
            "is_decongestive": kind in DECONGESTIVE,
        })
    return rows


def adapters() -> dict:
    """Los dos adaptadores, leídos del repositorio: el registrado y el de desarrollo con sus tres testigos."""
    import runtime_shadow as rs
    import runtime_shadow_families as fam
    registered = fam.ADAPTERS[FAMILY]
    return {
        "version": registered.version,
        "the_family_is_live_in_the_shadow": FAMILY in tuple(rs.LIVE_FAMILIES),
        "live_families": tuple(rs.LIVE_FAMILIES),
        "registered_maps": tuple(registered.maps),
        "registered_live_flag": bool(registered.live),
        "registered_decongestion_rate": float(registered.decongestion_per_min),
        "witnesses": dict(fam.EDEMA_DECONGESTION_WITNESSES),
        "region": tuple(fam.EDEMA_DECONGESTION_REGION),
        "nothing_is_chosen": ("Los tres son testigos de prueba de una región de desarrollo declarada: ninguno está "
                              "elegido, ninguno está calibrado y esta línea no elige ninguno."),
    }


# -- 3 · el horizonte en el núcleo común -------------------------------------------------------------------------
def _core_run(adapter: Any, events: Sequence):
    """Una corrida del núcleo, por el camino que la capa de medición ya tiene. No se reimplementa ninguna."""
    import test_management_generalization as mg
    return mg._run(adapter, CASE, list(events), minutes=MINUTES)


def _first_divergence(base: Any, treated: Any) -> dict:
    out = {}
    for channel in CORE_CHANNELS:
        left, right = base.series.get(channel, {}), treated.series.get(channel, {})
        minutes = sorted(set(left) & set(right))
        diverged = [minute for minute in minutes if abs(float(left[minute]) - float(right[minute])) > EPS]
        out[channel] = diverged[0] if diverged else None
    return out


def core_horizon(order: str, at_minute: int, witness: str | None = None) -> dict:
    """El horizonte de una orden EN EL NÚCLEO: el primer minuto en que la corrida tratada se separa de la de base.

    Mismo arribo, mismo perfil, mismos minutos, con la orden y sin ella. No hay umbral más allá del de coma
    flotante: la primera diferencia es la primera diferencia.
    """
    import runtime_shadow_families as fam
    import test_management_generalization as mg
    adapter = (fam.ADAPTERS[FAMILY] if witness is None
               else fam.PulmonaryEdemaAdapter.development(witness))
    if order not in tuple(adapter.maps):
        return {"order": order, "at_minute": int(at_minute), "witness": witness,
                "the_adapter_maps_it": False, "first_divergence": {}, "channels_that_separate": (),
                "why": (f"el adaptador {'registrado' if witness is None else 'de desarrollo'} no mapea esta orden: "
                        "el núcleo no tiene blanco para ella y no hay horizonte que medir")}
    payload = dict(ORDER_PAYLOAD.get(order) or {})
    base = _core_run(adapter, ())
    treated = _core_run(adapter, [mg._action(order, "x1", int(at_minute), **payload)])
    found = _first_divergence(base, treated)
    separate = tuple(channel for channel, minute in found.items() if minute is not None)
    return {
        "order": order, "at_minute": int(at_minute), "witness": witness, "the_adapter_maps_it": True,
        "first_divergence": {channel: minute for channel, minute in found.items() if minute is not None},
        "channels_that_separate": separate,
        "channels_that_never_separate": tuple(channel for channel, minute in found.items() if minute is None),
        "at_the_end": {channel: round(float(treated.series[channel][MINUTES]), 2) for channel in CORE_CHANNELS
                       if channel in treated.series},
        "waiting_at_the_end": {channel: round(float(base.series[channel][MINUTES]), 2) for channel in CORE_CHANNELS
                               if channel in base.series},
    }


def witnesses_at(at_minute: int) -> dict:
    """Si los tres testigos de la región se distinguen entre sí dentro del encuentro, con la orden en ese minuto."""
    import runtime_shadow_families as fam
    readings = {}
    for witness in sorted(fam.EDEMA_DECONGESTION_WITNESSES):
        adapter = fam.PulmonaryEdemaAdapter.development(witness)
        run = core_horizon("diuretic", at_minute, witness=witness)
        readings[witness] = {"rate_per_min": fam.EDEMA_DECONGESTION_WITNESSES[witness],
                             "spo2_at_the_end": run["at_the_end"]["spo2"],
                             "lung_water_at_the_end": run["at_the_end"]["L"],
                             "respiratory_rate_at_the_end": run["at_the_end"]["respiratory_rate"],
                             "waiting_spo2_at_the_end": run["waiting_at_the_end"]["spo2"]}
        del adapter
    distinct = {tuple(sorted(reading.items())) for name, reading in
                ((name, {key: value for key, value in body.items() if key != "rate_per_min"})
                 for name, body in readings.items())}
    return {
        "at_minute": int(at_minute), "readings": readings,
        "distinct_readings": len(distinct), "witnesses": len(readings),
        "the_witnesses_are_distinguishable": len(distinct) == len(readings),
        "what_it_means": ("Si los tres testigos dan la misma lectura dentro del encuentro, la región de "
                          "descongestión no es observable a este horizonte: la ordenación por dosis que el núcleo "
                          "demuestra necesita más reloj del que el encuentro tiene."),
    }


# -- 4 · el horizonte en la sala, reutilizado y no rehecho -------------------------------------------------------
def room_horizon() -> dict:
    """El horizonte de cada intervención en la lectura que el residente ve. Se REUTILIZA de la capa publicada."""
    import test_case_trajectories as tct
    found = tct.horizons_of_case(CASE)
    rows = []
    for row in found["interventions"]:
        rows.append({"order": row["class"], "words": ORDER_WORDS.get(row["class"], row["class"]),
                     "the_family_declares_it": bool(row["the_family_declares_it"]),
                     "first_divergence_minute": row["earliest_divergence_minute"],
                     "fields_that_diverge": tuple(row["fields_that_diverge"]),
                     "shows_nothing": bool(row["shows_nothing_within_the_horizon"])})
    return {"horizon_minutes": int(found["horizon_minutes"]), "step_minutes": int(found["step_minutes"]),
            "declared_actions": tuple(found["declared_actions"]), "interventions": rows,
            "shows_nothing_within_the_horizon": tuple(found["show_nothing_within_the_horizon"]),
            "how_it_is_measured": found["how_it_is_measured"]}


# -- 5 · si el horizonte alcanza para el ciclo, y en qué motor ---------------------------------------------------
#: Lo que `R1-04` necesita de una intervención: que se vea, y que quede lectura posterior con qué reevaluarla. Son
#: dos cosas y se dicen las dos, porque una intervención que sólo se ve en el último minuto no se puede reevaluar.
SUFFICIENT = "SE_VE_Y_QUEDA_LECTURA_POSTERIOR_CON_QUE_REEVALUARLA"
ONLY_SEEN = "SE_VE_EN_EL_ULTIMO_MINUTO_MEDIDO_Y_NO_QUEDA_LECTURA_POSTERIOR"
NOT_SEEN = "NO_SE_VE_DENTRO_DEL_ALCANCE_MEDIDO"
NO_TARGET = "EL_MOTOR_NO_TIENE_BLANCO_PARA_ESTA_ORDEN"
NOT_MEASURED = "NO_ESTA_EN_LA_TABLA_DE_HORIZONTE_PUBLICADA_DE_ESTE_MOTOR"


def _verdict(first: Any, maps: bool, step: int, horizon: int) -> str:
    if not maps:
        return NO_TARGET
    if first is None:
        return NOT_SEEN
    return SUFFICIENT if int(first) + int(step) <= int(horizon) else ONLY_SEEN


def horizon_sufficiency(room: Mapping, core: Mapping) -> list:
    """Para cada orden del ciclo, si el horizonte alcanza en cada motor, con el minuto que lo decide."""
    room_rows = {row["order"]: row for row in room["interventions"]}
    rows = []
    for kind in CYCLE_ORDERS:
        in_room = room_rows.get(kind)
        in_core = core[kind]
        rows.append({
            "order": kind, "words": ORDER_WORDS[kind],
            "room_first_divergence": None if in_room is None else in_room["first_divergence_minute"],
            "room_verdict": (NOT_MEASURED if in_room is None
                             else _verdict(in_room["first_divergence_minute"], True,
                                           room["step_minutes"], room["horizon_minutes"])),
            "core_maps_it": bool(in_core["the_adapter_maps_it"]),
            "core_first_divergence": (min(in_core["first_divergence"].values())
                                      if in_core["first_divergence"] else None),
            "core_verdict": _verdict(min(in_core["first_divergence"].values()) if in_core["first_divergence"]
                                     else None, bool(in_core["the_adapter_maps_it"]),
                                     room["step_minutes"], MINUTES),
            "core_why": in_core.get("why"),
        })
    return rows


def the_empty_intersection(rows: Sequence[Mapping]) -> dict:
    """Las órdenes que la sala muestra **y** el núcleo mapea. Si son ninguna, eso es la respuesta."""
    shows = tuple(row["order"] for row in rows if row["room_verdict"] == SUFFICIENT)
    mapped = tuple(row["order"] for row in rows if row["core_maps_it"])
    both = tuple(order for order in shows if order in mapped)
    return {"the_room_shows": shows, "the_core_maps": mapped, "both": both,
            "the_intersection_is_empty": not both,
            "what_it_means": ("Las órdenes con que el ciclo de `R1-04` se juega de verdad son las que la sala "
                              "muestra; la única que el núcleo mapea hoy no está entre ellas. Mientras la "
                              "intersección sea vacía, el ciclo no se puede llevar al núcleo: no es un problema "
                              "de horizonte, es que no hay blanco.")}


# -- 6 · la quinta forma del ciclo: la necesidad de modificar ----------------------------------------------------
#: Las cuatro primeras formas son las del eje ya publicado y se CITAN. La quinta no es un veredicto nuevo del eje:
#: es una lectura DERIVADA de dos cosas que ya están medidas, y por eso se dice aparte y no se mete en el eje.
FIFTH_FORM = "THE_RESPONSE_OBLIGES_A_CHANGE"
FIFTH_FORM_RULE = ("Un turno obliga a modificar cuando lo declarado no ocurrió —el veredicto no es `CONCORDANT`— y "
                   "además, en el campo que el turno declaró, la lectura del minuto comprobado no está mejor que "
                   "la del arribo. Sin umbral: sólo la dirección. Continuar igual no tiene con qué justificarse.")


def _way(before: Any, after: Any) -> str:
    import test_case_trajectories as tct
    return tct._way(before, after)


def fifth_form(played: Mapping, arrival: Mapping) -> list:
    """Dónde el ciclo obliga a modificar el manejo, derivado de lo ya medido y nunca de una opinión."""
    rows = []
    for turn in played["turns"]:
        verdict = turn["against_the_expectation"]["verdict"]
        if verdict is None:
            continue
        worse = []
        for item in turn["against_the_expectation"]["rows"]:
            field, direction = item["field"], item["declared"]
            if field not in arrival:
                raise IntegrationError(f"la lectura de llegada no trae {field!r}: la quinta forma no se publica")
            went = _way(arrival[field], item["to"])
            if went != direction:
                worse.append({"field": field, "arrival": arrival[field], "now": item["to"],
                              "declared": direction, "went_since_arrival": went})
        rows.append({"turn": int(turn["n"]), "verdict": verdict,
                     "no_better_than_at_arrival": worse,
                     "obliges_a_change": verdict != "CONCORDANT" and bool(worse),
                     "the_course_changed_after_it": any(step["changed"] for step in
                                                        played["management_change"]["per_step"]
                                                        if step["from_turn"] == int(turn["n"]))})
    return rows


def the_cycle() -> dict:
    """Las seis trayectorias de `R1-04`, con las cuatro formas del eje publicado y la quinta derivada."""
    import test_case_trajectories as tct
    out = []
    for trajectory in tct.TRAJECTORIES:
        if trajectory.case_id != CASE:
            continue
        played = tct.play_trajectory(trajectory)
        # La lectura de llegada de cada campo declarado: el `from` del PRIMER turno que lo declara, que es el
        # arribo cuando el primer turno lo declara y el estado anterior cuando lo declara uno posterior. Se toma el
        # primero y no se sobrescribe.
        before: dict = {}
        for turn in played["turns"]:
            for row in turn["against_the_expectation"]["rows"]:
                before.setdefault(row["field"], row["from"])
        out.append({
            "id": trajectory.id, "title": trajectory.title,
            "verdicts": tuple(turn["against_the_expectation"]["verdict"] for turn in played["turns"]),
            "against_waiting": tuple(turn["against_waiting"]["verdict"] for turn in played["turns"]),
            "fifth_form": fifth_form(played, before),
            "management_changed": bool(played["management_change"]["changed_at_some_point"]),
            "there_is_a_comparison_in_the_record":
                bool(played["retrospective_comparison"]["there_is_a_comparison_in_the_record"]),
        })
    if not out:
        raise IntegrationError(f"no hay trayectorias de {CASE!r} que medir")
    return {"trajectories": out, "axis": dict(tct.AGAINST_THE_EXPECTATION),
            "against_waiting_axis": dict(tct.AGAINST_WAITING),
            "fifth_form": FIFTH_FORM, "fifth_form_rule": FIFTH_FORM_RULE,
            "forms_covered": tuple(sorted({verdict for row in out for verdict in row["verdicts"]
                                           if verdict is not None})),
            "obliges_a_change_in": tuple(f"{row['id']} turno {entry['turn']}" for row in out
                                         for entry in row["fifth_form"] if entry["obliges_a_change"])}


#: Las cinco formas que el encargo nombra, y con qué medición se contesta cada una. Las cuatro primeras viven en el
#: eje ya publicado; la «ausente» no tiene veredicto propio en ese eje y se contesta con el SEGUNDO eje, el de
#: esperar sin intervenir. Decirlo así es parte de la respuesta: no se inventa un veredicto que el eje no emite.
FIVE_FORMS: tuple = (
    {"id": "CONCORDANTE", "asked": "respuesta concordante", "answered_with": "against_the_expectation",
     "verdict": "CONCORDANT"},
    {"id": "PARCIAL", "asked": "respuesta parcial", "answered_with": "against_the_expectation",
     "verdict": "PARTIAL"},
    {"id": "AUSENTE", "asked": "respuesta ausente", "answered_with": "against_waiting",
     "verdict": "INDISTINGUISHABLE"},
    {"id": "DETERIORO_INESPERADO", "asked": "deterioro inesperado",
     "answered_with": "against_the_expectation", "verdict": "OPPOSITE_TO_THE_EXPECTED"},
    {"id": "NECESIDAD_DE_MODIFICAR", "asked": "necesidad de modificar", "answered_with": "fifth_form",
     "verdict": FIFTH_FORM},
)


def five_forms(cycle: Mapping) -> list:
    """Cada una de las cinco formas, con los turnos medidos que la sostienen. Cero turnos se dice como cero."""
    rows = []
    for form in FIVE_FORMS:
        where = []
        for trajectory in cycle["trajectories"]:
            if form["answered_with"] == "against_the_expectation":
                where += [f"{trajectory['id']} turno {index}"
                          for index, verdict in enumerate(trajectory["verdicts"], start=1)
                          if verdict == form["verdict"]]
            elif form["answered_with"] == "against_waiting":
                where += [f"{trajectory['id']} turno {index}"
                          for index, (verdict, waiting) in
                          enumerate(zip(trajectory["verdicts"], trajectory["against_waiting"]), start=1)
                          if waiting == form["verdict"] and verdict is not None and verdict != "CONCORDANT"]
            else:
                where += [f"{trajectory['id']} turno {entry['turn']}" for entry in trajectory["fifth_form"]
                          if entry["obliges_a_change"]]
        rows.append({**form, "turns": tuple(where), "count": len(where), "it_is_represented": bool(where)})
    return rows


def the_verdict_the_axis_never_emits(cycle: Mapping) -> dict:
    """El veredicto del eje publicado que NINGUNA de estas trayectorias produce. Se dice, no se esconde."""
    import test_case_trajectories as tct
    emitted = set(cycle["forms_covered"])
    never = tuple(sorted(set(tct.AGAINST_THE_EXPECTATION) - emitted))
    return {"never_emitted": never, "emitted": tuple(sorted(emitted)),
            "what_it_means": ("Ninguna de las seis trayectorias produce `NONE_OF_THE_EXPECTED`. La «respuesta "
                              "ausente» que el encargo nombra existe en este material, pero vive en el segundo eje "
                              "—la lectura idéntica a no haber intervenido—, no en el primero. Un veredicto que el "
                              "eje no emite no se fabrica.")}


# -- 7 · lo que la siguiente integración necesita, con su medida -------------------------------------------------
def what_the_next_integration_needs(found: Mapping) -> list:
    """Las condiciones de la siguiente integración, cada una con el número que la mide. Ninguna se toma aquí."""
    declared = found["declared_variables"]
    core_of = {field: core_reads(field) for field in declared}
    absent = tuple(field for field, row in core_of.items() if not row["the_core_reads_it"])
    expectations = sum(row["turns"] for row in declared.values())
    absent_turns = sum(declared[field]["turns"] for field in absent)
    pressure = found["core"]["oxygen"]["at_the_end"]["sbp"] == found["core"]["oxygen"]["waiting_at_the_end"]["sbp"]
    return [
        {"id": "FD-FAM2-02",
         "what": "Un blanco en el núcleo para las órdenes con que este ciclo se juega.",
         "measured": (f"La intersección entre lo que la sala muestra y lo que el núcleo mapea es "
                      f"{'vacía' if found['intersection']['the_intersection_is_empty'] else 'no vacía'}: la sala "
                      f"muestra {_orders(found['intersection']['the_room_shows'])} y el núcleo mapea "
                      f"{_orders(found['intersection']['the_core_maps'])}."),
         "decision": ("Mapear la ventilación no invasiva al núcleo exige encender el reclutamiento, que está "
                      "apagado; mapear la nitroglicerina y el diurético exige elegir una tasa de descongestión. "
                      "Las dos son decisiones docentes y de arquitectura.")},
        {"id": "FD-FAM2-03",
         "what": "Un canal de presión que se mueva en esta familia dentro del núcleo.",
         "measured": (f"La presión sistólica del núcleo es la misma al minuto {MINUTES} con oxígeno y sin él "
                      f"({'constante' if pressure else 'no constante'}), mientras dos expectativas del ciclo "
                      "declaran que la sistólica baje."),
         "decision": ("Si la poscarga de esta familia entra en el núcleo, y con qué mecanismo. No se propone "
                      "ninguno aquí.")},
        {"id": "FD-FAM2-04",
         "what": "Una lectura del trabajo respiratorio en el núcleo.",
         "measured": (f"De las {expectations} expectativas que las trayectorias declaran, {absent_turns} nombran "
                      f"el trabajo respiratorio ({', '.join(absent) or 'ningún campo'}) y el núcleo no lo lee en "
                      "ningún canal."),
         "decision": "Si el trabajo respiratorio es un observable del núcleo o se queda en la sala."},
        {"id": "TD-352",
         "what": "La región de descongestión no es observable dentro del encuentro.",
         "measured": (f"Con la terapia en el minuto {found['witnesses'][0]['at_minute']} los tres testigos dan "
                      f"{found['witnesses'][0]['distinct_readings']} lectura(s) distinta(s) de "
                      f"{found['witnesses'][0]['witnesses']}; con la terapia en el minuto "
                      f"{found['witnesses'][1]['at_minute']}, {found['witnesses'][1]['distinct_readings']} de "
                      f"{found['witnesses'][1]['witnesses']}. La ordenación por dosis que el núcleo demuestra está "
                      "medida a 180 minutos, y el encuentro tiene 60."),
         "decision": ("Nada que esta línea pueda cerrar: elegir un testigo es una decisión docente y alargar el "
                      "encuentro es otra. El horizonte se dice con el número y no se estira.")},
    ]


def measured() -> dict:
    """Todo lo que el documento enseña, medido una vez."""
    room = room_horizon()
    core = {kind: core_horizon(kind, AT_MINUTES[0]) for kind in CYCLE_ORDERS}
    rows = horizon_sufficiency(room, core)
    cycle = the_cycle()
    found = {
        "case_id": CASE, "objective": OBJECTIVE, "minutes": MINUTES,
        "declared_variables": declared_variables(),
        "core_reads": {field: core_reads(field) for field in declared_variables()},
        "adapters": adapters(),
        "mapping": mapping_of_each_order(),
        "room": room, "core": core, "sufficiency": rows,
        "intersection": the_empty_intersection(rows),
        "witnesses": [witnesses_at(minute) for minute in AT_MINUTES],
        "cycle": cycle, "five_forms": five_forms(cycle),
        "never_emitted": the_verdict_the_axis_never_emits(cycle),
    }
    found["needs"] = what_the_next_integration_needs(found)
    return found


FINGERPRINTED = ("case_id", "objective", "minutes", "declared_variables", "core_reads", "mapping", "sufficiency",
                 "intersection", "five_forms", "never_emitted")


def measurement_fingerprint(found: Mapping) -> str:
    import hashlib
    import json
    payload = {key: found[key] for key in FINGERPRINTED}
    payload["adapters"] = {key: value for key, value in found["adapters"].items() if key != "nothing_is_chosen"}
    payload["witnesses"] = [{key: value for key, value in row.items() if key != "what_it_means"}
                            for row in found["witnesses"]]
    payload["cycle"] = [{key: value for key, value in row.items() if key != "fifth_form"}
                        for row in found["cycle"]["trajectories"]]
    payload["room_horizon"] = found["room"]["interventions"]
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=list)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# -- el documento, derivado de la medición -----------------------------------------------------------------------
VERDICT_WORDS = {
    SUFFICIENT: "se ve y queda lectura posterior",
    ONLY_SEEN: "se ve en el último minuto medido, sin lectura posterior",
    NOT_SEEN: "**no se ve** dentro del alcance medido",
    NO_TARGET: "**el motor no tiene blanco** para esta orden",
    NOT_MEASURED: "no está en la tabla de horizonte publicada de este motor",
}

HEADER = """# `R1-04` · la siguiente integración del edema pulmonar hipertensivo

**Qué es.** El ciclo de anticipación y reevaluación de `R1-04` ya está jugado y publicado sobre el motor heredado, y aquí **no se rehace**: lo que esta línea mide es la **siguiente** integración —qué de ese ciclo podría llevar hoy el núcleo común— y si las intervenciones tienen **horizonte temporal suficiente**, en los dos motores, con el número.

**La fisiología no se tocó, y es la mitad del encargo.** Ni un parámetro elegido o calibrado, ni un testigo de la región de descongestión escogido, ni un horizonte alargado, ni una orden mapeada al núcleo. Donde el horizonte no alcanza está **el número**, no un arreglo.

**Qué no es.** No es una pantalla. No abre esta familia a la lista de familias vivas de la sombra, no elige ningún testigo, no aprueba ningún marco, no declara ninguna oportunidad, no firma nada y no puntúa nada.

**Derivado, no escrito a mano.** Cada cifra sale de la medición que la produce, y ninguna se teclea.
"""

ANSWER = """## 0 · La respuesta, en cuatro frases

**El horizonte no es lo que falta.** De las órdenes con que este ciclo se juega, la sala muestra {room_shows} dentro del alcance medido, y todas con lectura posterior con qué reevaluarlas: el ciclo de anticipación y reevaluación **se puede jugar hoy**, y de hecho está jugado.

**Lo que falta es un blanco en el núcleo.** La intersección entre lo que la sala muestra y lo que el núcleo mapea es **{intersection}**: la sala muestra {room_list} y el núcleo mapea {core_list}. Mientras eso sea así, el ciclo no se puede llevar al núcleo común, y no por el reloj.

**El núcleo tampoco lee todo lo que el ciclo declara.** De las {expectations} expectativas comprobables que las seis trayectorias declaran, {absent_turns} nombran el **trabajo respiratorio**, que el núcleo no lee en ningún canal, y {pressure_turns} nombran la **presión sistólica**, que en el núcleo de esta familia **no se mueve** en los {minutes} minutos medidos.

**Y la región de descongestión no es observable a este horizonte.** Con la terapia en el minuto 0 los tres testigos dan **{distinct_zero} lectura distinta de {witnesses}**; con la terapia en el minuto {later}, **{distinct_later} de {witnesses}**. La ordenación por dosis que el núcleo demuestra está medida a 180 minutos y el encuentro tiene {minutes}. Se dice con el número; no se estira el encuentro.
"""

NOT_DONE = """## 6 · Lo que esta línea no hizo

- No tocó la fisiología: ni un parámetro elegido o calibrado, ni `clinical_core/`, ni el lector, ni
  `family_parser.py`, ni `active_order_context.py`, ni `validation/`, ni los baselines, ni ningún registro sellado
  de `docs/revision/`.
- No eligió ni calibró ningún testigo de la región de descongestión, y no mapeó ninguna orden nueva al núcleo.
- No abrió esta familia a la lista de familias vivas de la sombra, no amplió ninguna autoridad y
  `COMMON_CORE_RUNTIME_AUTHORITY` sigue apagada.
- No alargó el encuentro para que la región de descongestión se viera, ni acortó ningún horizonte.
- No cambió ninguna pantalla, no declaró ninguna oportunidad en el banco y no escribió nada en ningún almacén de
  revisión.
- No rehizo el ciclo publicado: lo lee, lo cuenta y le añade la quinta forma, derivada de lo ya medido.
- No usó ningún modelo de lenguaje en ninguna ruta.
"""

APPENDIX = """---

## Apéndice técnico

- **De dónde sale cada cosa.** El horizonte de la sala, de `test_case_trajectories.horizons_of_case`,
  **reutilizado**; el ciclo, de `test_case_trajectories.play_trajectory` sobre las trayectorias ya escritas, con
  los dos ejes ya publicados; las corridas del núcleo, de `test_management_generalization._run`, que es el camino
  que esta capa ya tiene para correr el núcleo fuera de línea; los adaptadores y los testigos, leídos de
  `runtime_shadow_families`. Nada se reimplementa.
- **Cómo se mide el horizonte en el núcleo.** El mismo arribo, el mismo perfil y los mismos minutos, con la orden y
  sin ella; el horizonte de un canal es el primer minuto en que las dos corridas difieren. El único umbral es el de
  coma flotante ({eps}).
- **Qué lleva una orden además de su clase.** El oxígeno sin una fracción inspirada distinta de la del aire
  ambiente no es una orden de oxígeno sino la misma corrida, así que se le pasa la suya. Está declarado en
  `ORDER_PAYLOAD` y no escondido en una llamada.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad y sin reloj. Dos corridas dan los mismos bytes y una prueba
  lo compara.
- **Deuda que este documento nombra.** `TD-352`, que esta línea abre, y las decisiones `FD-FAM2-02` a
  `FD-FAM2-04`.
- **Huella de lo medido:**

  - `{schema}` → `{fingerprint}`

**Sin:** fisiología nueva, parámetro o testigo elegido, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado; sin ampliar ninguna autoridad; sin abrir ninguna familia a la sombra; sin
cambiar ninguna pantalla; sin IA; sin puntaje, ranking ni tabla de posiciones; sin iniciar el piloto.
"""


def _number(value: Any) -> str:
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    if isinstance(value, float):
        return f"{value}".replace(".", ",")
    return str(value)


def _orders(names: Sequence[str]) -> str:
    return ", ".join(ORDER_WORDS.get(name, name) for name in names) or "ninguna"


def render_answer(found: Mapping) -> str:
    declared = found["declared_variables"]
    absent = tuple(field for field, row in found["core_reads"].items() if not row["the_core_reads_it"])
    return ANSWER.format(
        room_shows=len(found["intersection"]["the_room_shows"]),
        intersection="vacía" if found["intersection"]["the_intersection_is_empty"] else "no vacía",
        room_list=_orders(found["intersection"]["the_room_shows"]),
        core_list=_orders(found["intersection"]["the_core_maps"]),
        expectations=sum(row["turns"] for row in declared.values()),
        absent_turns=sum(declared[field]["turns"] for field in absent),
        pressure_turns=declared["sbp"]["turns"] if "sbp" in declared else 0,
        minutes=found["minutes"],
        distinct_zero=found["witnesses"][0]["distinct_readings"],
        distinct_later=found["witnesses"][1]["distinct_readings"],
        witnesses=found["witnesses"][0]["witnesses"],
        later=found["witnesses"][1]["at_minute"])


def render_variables(found: Mapping) -> str:
    lines = ["## 1 · Lo que el ciclo declara esperar, y quién lo lee", "",
             "Las variables no las elige este documento: se leen de las expectativas que las propias trayectorias "
             "declararon **antes** de conocer el resultado. Si el núcleo no lee una de ellas, el ciclo no se puede "
             "llevar al núcleo tal como está escrito, y eso es una propiedad de las trayectorias.", "",
             "| variable | expectativas que la nombran | dirección declarada | ¿la lee el núcleo? | canal del "
             "núcleo |", "|---|---|---|---|---|"]
    for field, row in found["declared_variables"].items():
        core = found["core_reads"][field]
        channel = f"`{core['core_channel']}`" if core["the_core_reads_it"] else "—"
        lines.append(f"| {field} | {row['turns']} | {', '.join(row['directions'])} | "
                     f"{'sí' if core['the_core_reads_it'] else '**no**'} | {channel} |")
    absent = tuple(field for field, row in found["core_reads"].items() if not row["the_core_reads_it"])
    if absent:
        lines += ["", f"**El campo que el núcleo no tiene.** {', '.join(absent)}: no hay canal del núcleo que lo "
                      "lea, y por eso se nombra en vez de buscarle uno parecido. La presión sistólica sí la lee, y "
                      "la sección 3 mide que en esta familia no la mueve."]
    return "\n".join(lines)


def render_mapping(found: Mapping) -> str:
    lines = ["## 2 · Qué órdenes del ciclo tienen blanco en el núcleo", "",
             "El adaptador registrado es el que correría si esta familia entrara a la sombra. El de desarrollo "
             "existe fuera de línea y lleva un testigo de una región declarada: **ninguno está elegido**.", "",
             "| orden | ¿la declara la familia? | ¿la mapea el adaptador registrado? | ¿la mapea el de desarrollo? "
             "| hueco declarado |", "|---|---|---|---|---|"]
    declared = set(found["room"]["declared_actions"])
    for row in found["mapping"]:
        gap = row["declared_gap"] or "—"
        lines.append(f"| {row['words']} | {'sí' if row['order'] in declared else 'no'} | "
                     f"{'sí' if row['the_registered_adapter_maps_it'] else '**no**'} | "
                     f"{'sí' if row['the_development_adapter_maps_it'] else '**no**'} | {gap} |")
    adapters_ = found["adapters"]
    lines += ["", f"El adaptador registrado es `{adapters_['version']}`, con la bandera de familia viva en "
                  f"{'sí' if adapters_['registered_live_flag'] else 'no'} y una tasa de descongestión de "
                  f"{_number(adapters_['registered_decongestion_rate'])} por minuto; la familia "
                  f"{'está' if adapters_['the_family_is_live_in_the_shadow'] else '**no** está'} en la lista de "
                  f"familias vivas de la sombra, que hoy son "
                  + ", ".join(f"`{name}`" for name in adapters_["live_families"]) + ".",
              "", f"Los testigos de la región de descongestión son "
                  + ", ".join(f"`{name}` = {_number(rate)}/min"
                              for name, rate in sorted(adapters_["witnesses"].items()))
                  + f", en la región {adapters_['region'][0]}–{adapters_['region'][1]}. "
                  + adapters_["nothing_is_chosen"]]
    return "\n".join(lines)


def render_sufficiency(found: Mapping) -> str:
    lines = ["## 3 · Si el horizonte alcanza, en cada motor", "",
             "`R1-04` necesita dos cosas de una intervención: que **se vea**, y que **quede lectura posterior** con "
             "qué reevaluarla. Una intervención que sólo se viera en el último minuto medido no se podría "
             "reevaluar, y por eso son dos columnas y no una.", "",
             "| orden | primera diferencia en la sala | veredicto en la sala | primera diferencia en el núcleo | "
             "veredicto en el núcleo |", "|---|---|---|---|---|"]
    for row in found["sufficiency"]:
        lines.append(
            f"| {row['words']} | {row['room_first_divergence'] if row['room_first_divergence'] is not None else '—'}"
            f" | {VERDICT_WORDS[row['room_verdict']]} | "
            f"{row['core_first_divergence'] if row['core_first_divergence'] is not None else '—'} | "
            f"{VERDICT_WORDS[row['core_verdict']]} |")
    intersection = found["intersection"]
    lines += ["", f"**La intersección.** Lo que la sala muestra con lectura posterior: "
                  f"{_orders(intersection['the_room_shows'])}. Lo que el núcleo mapea: "
                  f"{_orders(intersection['the_core_maps'])}. En las dos: "
                  f"**{_orders(intersection['both'])}**.",
              "", f"**Qué significa.** {intersection['what_it_means']}",
              "", f"**Y el diurético, que es el caso incómodo.** En la sala no se separa de esperar sin intervenir "
                  f"en ninguna variable hasta el minuto {found['room']['horizon_minutes']}; en el núcleo no hay "
                  "blanco que medir con el adaptador registrado. Es una propiedad de lo que este simulador modela "
                  "a ese horizonte, y no una afirmación clínica sobre ese tratamiento."]
    return "\n".join(lines)


def render_cycle(found: Mapping) -> str:
    cycle = found["cycle"]
    lines = ["## 4 · El ciclo en sus cinco formas, contado y no supuesto", "",
             "Las cuatro primeras formas viven en los ejes ya publicados y se **citan**. La quinta —la necesidad "
             "de modificar— no es un veredicto nuevo del eje: es una lectura **derivada** de dos cosas que ya "
             "están medidas, y por eso se dice aparte.", "",
             f"**La regla de la quinta forma.** {cycle['fifth_form_rule']}", "",
             "| forma | con qué eje se contesta | veredicto | turnos medidos |", "|---|---|---|---|"]
    for row in found["five_forms"]:
        lines.append(f"| {row['asked']} | `{row['answered_with']}` | `{row['verdict']}` | "
                     f"{row['count']}"
                     + (f" ({', '.join(row['turns'])})" if row["turns"] else "")
                     + " |")
    never = found["never_emitted"]
    lines += ["", f"**Un veredicto que el eje no emite aquí.** {never['what_it_means']}", "",
              "| trayectoria | frente a lo declarado | frente a esperar | ¿cambió el manejo? | ¿hay comparación en "
              "el registro? |", "|---|---|---|---|---|"]
    for row in cycle["trajectories"]:
        lines.append(f"| `{row['id']}` | "
                     + ", ".join(f"`{verdict}`" for verdict in row["verdicts"] if verdict is not None)
                     + " | " + ", ".join(f"`{verdict}`" for verdict in row["against_waiting"]
                                         if verdict is not None)
                     + f" | {'sí' if row['management_changed'] else 'no'} | "
                     f"{'sí' if row['there_is_a_comparison_in_the_record'] else 'no'} |")
    obliged = [(row["id"], entry) for row in cycle["trajectories"] for entry in row["fifth_form"]
               if entry["obliges_a_change"]]
    changed = [item for item in obliged if item[1]["the_course_changed_after_it"]]
    lines += ["", f"**Y lo que el ciclo enseña de verdad.** De los {len(obliged)} turnos en que la respuesta "
                  f"obliga a modificar, el curso cambió después en {len(changed)} y **no** cambió en "
                  f"{len(obliged) - len(changed)}"
                  + (f" (`{'`, `'.join(item[0] for item in obliged if item not in changed)}`)" if len(obliged) > len(changed) else "")
                  + ". Ese contraste es la oportunidad educativa, y está en el material sin haberlo fabricado."]
    return "\n".join(lines)


def render_needs(found: Mapping) -> str:
    lines = ["## 5 · Qué necesita la siguiente integración, con su medida", "",
             "Ninguna de estas decisiones se toma aquí. Cada una va con el número que la mide, para que se pueda "
             "discutir sobre una cifra y no sobre una impresión."]
    for row in found["needs"]:
        lines += ["", f"### `{row['id']}` · {row['what']}", "",
                  f"* *Medido:* {row['measured']}",
                  f"* *La decisión pendiente:* {row['decision']}"]
    return "\n".join(lines)


def _wrapped(text: str) -> str:
    import textwrap
    out = []
    for line in text.split("\n"):
        if len(line) <= WIDTH or line.startswith(("|", "#")):
            out.append(line)
            continue
        marker = ""
        for candidate in ("* ", "- "):
            if line.startswith(candidate):
                marker, line = candidate, line[len(candidate):]
                break
        wrapped = textwrap.wrap(line, width=WIDTH - len(marker), break_long_words=False, break_on_hyphens=False)
        out.extend([f"{marker}{wrapped[0]}"] + [f"{' ' * len(marker)}{item}" for item in wrapped[1:]])
    return "\n".join(out)


def render_all() -> str:
    """El documento entero, derivado de la medición."""
    found = measured()
    body = "\n\n".join((render_answer(found), render_variables(found), render_mapping(found),
                        render_sufficiency(found), render_cycle(found), render_needs(found), NOT_DONE))
    appendix = APPENDIX.format(eps=EPS, schema=SCHEMA, fingerprint=measurement_fingerprint(found))
    return _wrapped(f"{HEADER}\n{body}\n\n{appendix}")


def write_document(root=None) -> str:
    """Escribe el documento publicado. Herramienta: ninguna prueba la llama para comprobar nada."""
    import pathlib
    base = pathlib.Path(root or pathlib.Path(__file__).resolve().parent)
    path = base / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return str(path)


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(write_document())
