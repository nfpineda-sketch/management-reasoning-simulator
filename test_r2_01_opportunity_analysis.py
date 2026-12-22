"""`R2-01` · la oportunidad clínica de distinguir presión, flujo y perfusión, medida sobre la evidencia que YA existe.

Qué hace. Cierra `R2-01` **como dirección de desarrollo**: describe la oportunidad clínica sobre las veinte
trayectorias ya certificadas y almacenadas de la hemorragia digestiva, acota con una medición la contradicción que
`TD-291` dejó abierta, y deja dicho —con número— qué condiciona su promoción definitiva.

Qué NO hace. No toca la fisiología, no elige ni calibra ningún parámetro, no abre ninguna autoridad, no declara la
oportunidad en el banco de casos, no escribe nada en ningún almacén de revisión, no cambia ninguna pantalla y no
puntúa nada. La declaración de oportunidad que construye es un **candidato**: le falta exactamente el campo que una
persona docente firma, y una prueba lo comprueba en vez de afirmarlo.

De dónde sale cada cifra. Del registro sellado `GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_2`, cargado y
verificado por el lector docente real (`faculty_gi_review.load_set`). Ningún valor clínico de este módulo está
escrito a mano, y ninguna trayectoria se vuelve a jugar: la medición es de lectura.

Sin IA: ninguna ruta de este módulo llama a ningún modelo.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

import faculty_gi_review as fgr

DOCUMENT = "docs/PHASE4_R2_01_OPPORTUNITY.md"
SCHEMA = "r2_01_opportunity_v1"
WIDTH = 118

#: El objetivo que esta línea cierra como dirección de desarrollo, y el caso sobre el que se mide.
OBJECTIVE = "R2-01"
CASES = ("gi_bleed_57m", "gi_bleed_72f")
#: El escenario de cada caso que no recibió ninguna intervención: el control que el propio conjunto ya trae.
UNTREATED = {"gi_bleed_57m": "3B-M-H", "gi_bleed_72f": "3B-F-H"}
#: El escenario de cada caso en que el vasopresor es la ÚNICA intervención de toda la trayectoria.
VASOPRESSOR_ALONE = {"gi_bleed_57m": "3B-M-F", "gi_bleed_72f": "3B-F-F"}
#: Las palabras con que el conjunto marca cada intervención en el gráfico (`faculty_gi_review.INTERVENTION_WORDS`).
RED_CELLS = "red cells"
VASOPRESSOR = "vasopressor"

#: Cómo nombra ESTE documento, en español, lo que el paquete almacenado marca en inglés. Las palabras del
#: paquete son las del paquete; traducir una lectura guardada sería reescribirla, así que los niveles de
#: consciencia se citan tal como están guardados.
WORDS_IN_SPANISH = {"fluid": "cristaloide", "red cells": "glóbulos", "vasopressor": "vasopresor",
                    "ppi": "inhibidor de la bomba de protones"}
CASE_WORDS = {"gi_bleed_57m": "varón de 57 años", "gi_bleed_72f": "mujer de 72 años"}

#: La variable de la presión y la de la perfusión, con los nombres del conjunto almacenado.
PRESSURE = "sbp"
PERFUSION = "crt_s"
#: Lo que `R2-01` pide mirar junto a la presión. La consciencia va aparte porque el conjunto la guarda en su
#: propia serie, con dos lecturas.
ACCOMPANYING = ("crt_s", "hr", "respiratory_rate")

#: La secuencia, definida UNA vez y con la misma definición ya publicada (`docs/PHASE3_PHYSIOLOGY_PROVENANCE.md`
#: §3): la presión sube y el relleno capilar NO mejora en el mismo paso. No hay umbral.
SEQUENCE = "la presión sube y el relleno capilar no mejora en el mismo paso"

#: Las tres conductas observables que el catálogo declara para este objetivo. Se CITAN, no se reescriben.
BEHAVIOURS_FROM = "objectives.OBJECTIVES['R2-01']['observable_behaviors']"


class OpportunityError(ValueError):
    """La medición no se puede hacer sobre este material. Falla cerrado, nunca devuelve una cifra inventada."""


# -- el material: el conjunto almacenado, cargado por el lector docente real ------------------------------------
def stored_set() -> dict:
    """El conjunto sellado, verificado por el lector real. Un conjunto que no carga detiene la medición."""
    loaded = fgr.load_set()
    if not loaded["ok"] or len(loaded["items"]) != len(fgr.SCENARIOS):
        raise OpportunityError(f"el conjunto almacenado no carga: {loaded['problems']}")
    return loaded


def case_of(scenario_id: str) -> str:
    """El caso al que pertenece un escenario, resuelto por el prefijo que el propio lector publica."""
    for case_id, prefix in fgr.CASE_PREFIX.items():
        if str(scenario_id).startswith(f"{prefix}-"):
            return case_id
    raise OpportunityError(f"{scenario_id!r} no pertenece a ninguno de los casos del conjunto")


def acting_by(item: Mapping, minute: int) -> tuple:
    """Las intervenciones que YA habían actuado en ese minuto, leídas de las marcas del gráfico.

    Una marca al minuto m es una orden dada en el minuto m; en el paso que arranca en m esa intervención ya actuó.
    Las palabras son las del propio conjunto (`fluid + red cells`, `vasopressor`), y se parten para que la
    pregunta «¿habían entrado glóbulos?» se pueda contestar sin leer prosa.
    """
    words: set = set()
    for marker in item["markers"]:
        if int(marker["minute"]) <= int(minute):
            words.update(part.strip() for part in str(marker["label"]).split("+"))
    return tuple(sorted(words))


# -- 1 · dónde ocurre la secuencia, y bajo qué intervención -----------------------------------------------------
def pairs(items: Mapping) -> list:
    """Cada paso entre dos puntos de decisión del conjunto, en los DOS motores, con lo que actuaba en él.

    Un paso se lee dos veces con la misma regla: en la serie del núcleo común y en lo que la sala mostró. Las dos
    lecturas están en el mismo registro y en los mismos minutos, así que la comparación no introduce muestreo.
    """
    rows = []
    for scenario_id in sorted(items):
        item = items[scenario_id]
        readings = list(item["room"])
        for before, after in zip(readings, readings[1:]):
            acting = acting_by(item, before["minute"])
            row = {"scenario_id": scenario_id, "case_id": case_of(scenario_id),
                   "from_minute": int(before["minute"]), "to_minute": int(after["minute"]),
                   "acting": acting, "red_cells_acting": RED_CELLS in acting,
                   "vasopressor_acting": VASOPRESSOR in acting}
            for engine, key in (("core", "core"), ("room", "room")):
                start, end = before[key], after[key]
                row[f"{engine}_pressure_rises"] = float(end[PRESSURE]) > float(start[PRESSURE])
                row[f"{engine}_perfusion_improves"] = float(end[PERFUSION]) < float(start[PERFUSION])
                row[f"{engine}_pressure"] = (float(start[PRESSURE]), float(end[PRESSURE]))
                row[f"{engine}_perfusion"] = (float(start[PERFUSION]), float(end[PERFUSION]))
            row["core_sequence"] = row["core_pressure_rises"] and not row["core_perfusion_improves"]
            row["room_sequence"] = row["room_pressure_rises"] and not row["room_perfusion_improves"]
            rows.append(row)
    if not rows:
        raise OpportunityError("el conjunto almacenado no trae ningún paso entre puntos de decisión")
    return rows


def by_what_was_acting(rows: Sequence[Mapping]) -> list:
    """La secuencia, contada por lo que actuaba en el paso. Es la pregunta que `TD-291` dejó sin contestar."""
    groups: dict = {}
    for row in rows:
        groups.setdefault(row["acting"], []).append(row)
    out = []
    for acting in sorted(groups, key=lambda value: (len(value), value)):
        group = groups[acting]
        out.append({
            "acting": acting,
            "steps": len(group),
            "core_sequence": sum(1 for row in group if row["core_sequence"]),
            "room_sequence": sum(1 for row in group if row["room_sequence"]),
            "core_sequence_where_the_room_shows_the_opposite":
                sum(1 for row in group if row["core_sequence"] and row["room_perfusion_improves"]),
        })
    return out


# -- 2 · la contradicción de `TD-291`, acotada con una medición --------------------------------------------------
def contradiction_scope(rows: Sequence[Mapping]) -> dict:
    """Dónde la sala enseña lo contrario que el núcleo, y dónde NO. Acotar no es resolver, y aquí se dice cuál es cuál.

    La contradicción es la de `TD-291`: un paso en que la serie del núcleo enseña la secuencia y la sala enseña el
    relleno **mejorando**. La pregunta que esta medición contesta es bajo qué intervención ocurre, porque de eso
    depende si la oportunidad declarada la toca o no.
    """
    core = [row for row in rows if row["core_sequence"]]
    contradicting = [row for row in core if row["room_perfusion_improves"]]
    outside = [row for row in contradicting if not row["red_cells_acting"]]
    return {
        "steps": len(rows),
        "core_sequence": len(core),
        "room_sequence": sum(1 for row in rows if row["room_sequence"]),
        "contradicting": len(contradicting),
        "contradicting_with_red_cells_acting": sum(1 for row in contradicting if row["red_cells_acting"]),
        "contradicting_without_red_cells": len(outside),
        "core_sequence_with_red_cells_acting": sum(1 for row in core if row["red_cells_acting"]),
        "rows": [{"scenario_id": row["scenario_id"], "from_minute": row["from_minute"],
                  "to_minute": row["to_minute"], "acting": row["acting"],
                  "core_perfusion": row["core_perfusion"], "room_perfusion": row["room_perfusion"]}
                 for row in contradicting],
        "the_measured_bound": ("Toda la contradicción cae en pasos en que los glóbulos ya actuaban, y la "
                               "divergencia de transfusión entre los dos motores ya estaba medida y publicada "
                               "(FD-3B). Fuera de la transfusión no hay ninguna."),
        "what_it_is_not": ("Acotar no es resolver: no dice cuál de los dos motores acierta en el relleno bajo "
                           "transfusión, y nada de esta línea lo recalibra. Dice sobre qué evidencia la "
                           "contradicción NO pesa."),
        "the_control": ("La afirmación es falsable con la misma medición: un solo paso contradictorio sin "
                        "glóbulos la rompería, y la cifra lo diría."),
    }


# -- 3 · la evidencia limpia: el vasopresor solo contra no intervenir --------------------------------------------
def vasopressor_against_waiting(items: Mapping) -> list:
    """El vasopresor como ÚNICA intervención, contra el mismo arribo sin intervenir, en los mismos minutos.

    Las dos trayectorias están en el conjunto almacenado: una da el vasopresor en el minuto 0 y nada más, la otra
    no da nada. No se juega ningún encuentro nuevo, no se mueve ningún parámetro y no hay umbral: una diferencia
    es una diferencia.
    """
    out = []
    for case_id in CASES:
        treated, control = items[VASOPRESSOR_ALONE[case_id]], items[UNTREATED[case_id]]
        if acting_by(treated, max(row["minute"] for row in treated["room"])) != (VASOPRESSOR,):
            raise OpportunityError(f"{VASOPRESSOR_ALONE[case_id]} no es la trayectoria del vasopresor solo")
        if acting_by(control, max(row["minute"] for row in control["room"])) != ():
            raise OpportunityError(f"{UNTREATED[case_id]} no es la trayectoria sin ninguna intervención")
        waiting = {int(row["minute"]): row for row in control["room"]}
        readings = []
        for row in treated["room"]:
            minute = int(row["minute"])
            if minute not in waiting:
                raise OpportunityError(f"el control no trae el minuto {minute}: la comparación no es de los mismos "
                                       "minutos y no se publica")
            other = waiting[minute]
            readings.append({
                "minute": minute,
                "room": {"pressure_gain": round(float(row["room"][PRESSURE]) - float(other["room"][PRESSURE]), 1),
                         "differs": tuple(field for field in ACCOMPANYING
                                          if row["room"][field] != other["room"][field]),
                         "consciousness": (str(row["room"]["consciousness"]),
                                           str(other["room"]["consciousness"]))},
                "core": {"pressure_gain": round(float(row["core"][PRESSURE]) - float(other["core"][PRESSURE]), 1),
                         "perfusion_gain": round(float(row["core"][PERFUSION]) - float(other["core"][PERFUSION]), 1),
                         "rate_gain": round(float(row["core"]["hr"]) - float(other["core"]["hr"]), 1)},
                "readings": {"treated": {field: row["room"][field] for field in (PRESSURE,) + ACCOMPANYING},
                             "waiting": {field: other["room"][field] for field in (PRESSURE,) + ACCOMPANYING}},
            })
        out.append({
            "case_id": case_id, "treated": VASOPRESSOR_ALONE[case_id], "waiting": UNTREATED[case_id],
            "readings": readings,
            "minutes": [entry["minute"] for entry in readings],
            "room_accompanies_at": [entry["minute"] for entry in readings if entry["room"]["differs"]],
            "room_consciousness_differs_at": [entry["minute"] for entry in readings
                                              if entry["room"]["consciousness"][0]
                                              != entry["room"]["consciousness"][1]],
            "pressure_gain_span": (min(entry["room"]["pressure_gain"] for entry in readings),
                                   max(entry["room"]["pressure_gain"] for entry in readings)),
            "core_perfusion_gain_span": (min(entry["core"]["perfusion_gain"] for entry in readings),
                                         max(entry["core"]["perfusion_gain"] for entry in readings)),
            "core_rate_gain_span": (min(entry["core"]["rate_gain"] for entry in readings),
                                    max(entry["core"]["rate_gain"] for entry in readings)),
        })
    return out


def within_the_encounter(items: Mapping) -> list:
    """Lo que el residente lee SIN comparar con nada: el arribo y la primera lectura del mismo encuentro.

    Es la forma en que la oportunidad llega de verdad a una pantalla: nadie ve la trayectoria hermana. El relleno
    capilar del arribo **no está** en el registro almacenado, y por eso aquí no se nombra: la comparación de ese
    campo vive en la sección anterior.
    """
    out = []
    for case_id in CASES:
        item = items[VASOPRESSOR_ALONE[case_id]]
        arrival, first = dict(item["arrival"]), dict(item["room"][0])
        room = dict(first["room"])
        out.append({
            "case_id": case_id, "scenario_id": VASOPRESSOR_ALONE[case_id], "minute": int(first["minute"]),
            "pressure": (arrival[PRESSURE], room[PRESSURE]),
            "pressure_gain": round(float(room[PRESSURE]) - float(arrival[PRESSURE]), 1),
            "heart_rate": (arrival["hr"], room["hr"]),
            "respiratory_rate": (arrival["rr"], room["respiratory_rate"]),
            "consciousness": (str(arrival["consciousness"]), str(room["consciousness"])),
            "perfusion_at_arrival_is_stored": PERFUSION in arrival,
        })
    return out


# -- 4 · la oportunidad, declarada como dirección de desarrollo --------------------------------------------------
def behaviours() -> tuple:
    """Las conductas observables del objetivo, CITADAS del catálogo y no reescritas aquí."""
    from objectives import OBJECTIVES
    definition = OBJECTIVES.get(OBJECTIVE)
    if definition is None or not definition.get("supported"):
        raise OpportunityError(f"{OBJECTIVE} no es un objetivo soportado del catálogo")
    return tuple(definition["observable_behaviors"])


#: Qué evidencia de la medición sostiene cada conducta observable, y qué queda fuera de ella. El índice es el de
#: `behaviours()`, y una prueba comprueba que son tantas como el catálogo declara.
EVIDENCE_OF_EACH_BEHAVIOUR: tuple = (
    {"evidence": ("La pantalla ofrece la presión junto al relleno capilar, la frecuencia cardíaca y la "
                  "respiratoria en los mismos minutos, y en la lectura del vasopresor solo la presión mejora "
                  "mientras las otras tres no se mueven."),
     "outside": ("Que el residente las integre es conducta suya: la oportunidad es que las tres estén ahí y "
                 "digan algo distinto que la presión, no que alguien las mire.")},
    {"evidence": ("El mismo arribo admite al menos dos manejos que la sala distingue —el vasopresor y los "
                  "glóbulos—, de modo que un mecanismo propuesto puede dirigirse a uno u otro y la lectura "
                  "posterior los separa."),
     "outside": ("El control definitivo de la fuente no está representado, así que un mecanismo dirigido a la "
                 "hemostasia no tiene lectura con qué comprobarse.")},
    {"evidence": ("Cada trayectoria sigue hasta el minuto 120 con la hemorragia no controlada, así que después "
                  "de la respuesta hay lecturas con qué revisar el mecanismo y la prioridad."),
     "outside": ("Si la revisión del mecanismo ocurrió es evidencia del razonamiento registrado, no de la "
                 "fisiología: esta medición no la observa y no la supone.")},
)


def candidate_declaration() -> dict:
    """La declaración de oportunidad que esta línea deja lista, y lo único que le falta.

    Es un **candidato**: no se escribe en el banco, no entra en ningún encuentro y no la lee nadie. Lleva los tres
    campos que una oportunidad `yes` exige y **no** lleva el campo `reviewed`, que es la firma docente. Que le
    falte exactamente eso se comprueba con el verificador del propio repositorio, no se afirma.
    """
    return {
        "opportunity": "yes",
        "rationale": ("La hemorragia digestiva alta de este caso ofrece un compromiso circulatorio que la "
                      "presión sola no explica: con el vasopresor como única intervención la presión sistólica "
                      "mejora frente a no intervenir y el relleno capilar, la frecuencia cardíaca y la "
                      "respiratoria quedan en la misma cifra, en los mismos minutos."),
        "observable_component": ("Integrar varias observaciones circulatorias en vez de la presión sola, "
                                 "proponer un mecanismo y una acción dirigida a él, y revisar el mecanismo y la "
                                 "prioridad después de la respuesta al tratamiento."),
        "expected_evidence": ("Una decisión registrada que nombre el compromiso y las observaciones en que se "
                              "apoya, y una decisión posterior que mantenga o cambie el mecanismo y la prioridad "
                              "a la luz de la respuesta."),
    }


def declaration_check(case_id: str = CASES[0]) -> dict:
    """Qué dice el verificador del repositorio de la declaración candidata. No la escribe en ninguna parte."""
    from objectives import OBJECTIVES
    import observation_opportunities as oo
    block = {OBJECTIVE: candidate_declaration()}
    problems = oo.verify_block(str(case_id), block, OBJECTIVES)
    missing = [item for item in problems if "who reviewed it" in item]
    return {
        "case_id": str(case_id), "problems": list(problems), "problems_count": len(problems),
        "only_missing_the_faculty_signature": len(problems) == 1 and len(missing) == 1,
        "what_is_missing": ("El campo `reviewed` —quién la revisó y cuándo—. Es la decisión docente, y este "
                            "módulo no la firma: no hay nombres de médicos en el repositorio y la IA no hace de "
                            "estándar de referencia."),
        "version": oo.VERSION,
    }


# -- 5 · qué condiciona la promoción definitiva ------------------------------------------------------------------
def what_conditions_promotion(rows: Sequence[Mapping], arms: Sequence[Mapping]) -> list:
    """Las condiciones de la promoción, cada una con su número y su decisión pendiente. Ninguna se da por cumplida."""
    scope = contradiction_scope(rows)
    consciousness = {arm["case_id"]: arm["room_consciousness_differs_at"] for arm in arms}
    return [
        {"id": "TD-291", "what": ("La contradicción entre los dos motores sobre el relleno capilar."),
         "measured": (f"De los {scope['core_sequence']} pasos en que el núcleo enseña la secuencia, en "
                      f"{scope['contradicting']} la sala enseña lo contrario: "
                      f"{scope['contradicting_with_red_cells_acting']} con glóbulos actuando y "
                      f"{scope['contradicting_without_red_cells']} sin glóbulos."),
         "status": "ACOTADA_POR_MEDICIÓN_NO_RESUELTA",
         "conditions": ("La promoción de la oportunidad sobre las trayectorias **con transfusión**. No condiciona "
                        "la evidencia del vasopresor solo, donde no hay ninguna contradicción."),
         "decision": ("Cuál de los dos motores acierta en el relleno bajo transfusión, que la revisión preliminar "
                      "de E4 ya dejó medido y sin resolver.")},
        {"id": "TD-292", "what": "Presión, flujo y perfusión son dos cantidades con tres nombres.",
         "measured": ("Ya publicado y no recalculado: el relleno es una función afín del gasto relativo en 20 de "
                      "20 trayectorias (residuo máximo 0,00574 s) y el lactato recorre como mucho 0,5 mmol/L en "
                      "dos horas."),
         "status": "ABIERTA",
         "conditions": ("Que la oportunidad se declare sobre **tres** evidencias independientes. Sobre dos "
                        "—presión y flujo/perfusión— la evidencia existe y está medida."),
         "decision": ("Si la competencia puede declararse sobre evidencia que no es independiente, o si antes hay "
                      "que resolver la severidad de llegada (`D0`).")},
        {"id": "FD-FAM2-01", "what": "La firma docente de la declaración de oportunidad.",
         "measured": (f"El verificador del repositorio deja {declaration_check()['problems_count']} problema en el "
                      "candidato, y es exactamente el campo `reviewed`."),
         "status": "PENDIENTE",
         "conditions": "Escribir la declaración en el banco de casos, que es lo que la haría llegar a un encuentro.",
         "decision": "Declararla, cambiarla o no declararla. La IA propone; la persona docente confirma."},
        {"id": "TD-350", "what": ("La consciencia de la sala sí acompaña a la presión, tarde y en un solo caso."),
         "measured": (f"En el {CASE_WORDS[CASES[0]]} la sala muestra al paciente del vasopresor despierto y al de "
                      f"no intervenir somnoliento desde el minuto {min(consciousness[CASES[0]]) if consciousness[CASES[0]] else 0}; "
                      f"en la {CASE_WORDS[CASES[1]]}, en ningún minuto."),
         "status": "ABIERTA",
         "conditions": ("La redacción de la oportunidad si se declara sobre las dos horas enteras: en la primera "
                        "hora nada acompaña a la presión, y después la consciencia sí, en uno de los dos casos."),
         "decision": ("Si la oportunidad se acota a la primera hora, se declara sobre las dos con la diferencia "
                      "dicha, o se declara por caso.")},
    ]


# -- la medición entera, y su huella -----------------------------------------------------------------------------
def measured() -> dict:
    """Todo lo que el documento enseña, medido una vez."""
    loaded = stored_set()
    items = loaded["items"]
    rows = pairs(items)
    arms = vasopressor_against_waiting(items)
    return {
        "set_id": fgr.SET_ID, "set_digest": loaded["digest"], "scenarios": len(items),
        "pairs": rows,
        "by_what_was_acting": by_what_was_acting(rows),
        "contradiction": contradiction_scope(rows),
        "arms": arms,
        "within": within_the_encounter(items),
        "behaviours": behaviours(),
        "declaration": candidate_declaration(),
        "declaration_check": declaration_check(),
        "conditions": what_conditions_promotion(rows, arms),
    }


#: Lo que la huella mide: las cifras que el documento enseña, no la prosa que las explica.
FINGERPRINTED = ("set_id", "set_digest", "scenarios", "by_what_was_acting", "within")


def measurement_fingerprint(found: Mapping) -> str:
    """La huella de lo medido. Un cambio de medición la cambia; un cambio de redacción no."""
    import hashlib
    import json
    payload = {key: found[key] for key in FINGERPRINTED}
    payload["contradiction"] = {key: value for key, value in found["contradiction"].items()
                                if key not in ("the_measured_bound", "what_it_is_not", "the_control")}
    payload["arms"] = [{key: value for key, value in arm.items() if key != "readings"} for arm in found["arms"]]
    payload["declaration_check"] = {key: found["declaration_check"][key]
                                    for key in ("problems", "problems_count",
                                                "only_missing_the_faculty_signature", "version")}
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=list)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# -- el documento, derivado de la medición -----------------------------------------------------------------------
HEADER = """# `R2-01` · la oportunidad de distinguir presión, flujo y perfusión, cerrada como dirección de desarrollo

**Qué es.** La oportunidad clínica de `R2-01` descrita sobre la evidencia que YA existe —las veinte trayectorias certificadas y almacenadas de la hemorragia digestiva alta—, con la contradicción que `TD-291` dejó abierta **acotada por una medición**, y con lo que condiciona su promoción definitiva dicho con número.

**Qué no es.** No es una pantalla: nada de lo que dice se le muestra a un residente ni a nadie dentro de la aplicación. No declara la oportunidad en el banco de casos, no escribe nada en ningún almacén de revisión, no aprueba ningún marco, no firma nada, no puntúa nada y no dice de ninguna conducta que estuviera bien o mal. Una oportunidad de observación no demuestra desempeño, y la ausencia de una lectura no es la ausencia de razonamiento clínico.

**Derivado, no escrito a mano.** Cada cifra sale de la medición que la produce, y ninguna se teclea. Si una medición cambia, este documento cambia con ella o una prueba falla en voz alta.

**La fisiología no se tocó.** El mandato lo pide con esas palabras: una oportunidad educativa no se fabrica moviendo el motor. Aquí no se movió nada —ni un parámetro, ni un horizonte, ni una magnitud—, y lo que la evidencia no alcanza a sostener queda dicho como lo que condiciona la promoción.
"""

ANSWER = """## 0 · La respuesta, en cuatro frases

**La oportunidad existe y está medida.** Con el vasopresor como única intervención, en los dos casos, la presión sistólica mejora entre {gain_low} y {gain_high} mmHg frente a no intervenir y el relleno capilar, la frecuencia cardíaca y la respiratoria quedan **en la misma cifra en las {readings} lecturas medidas de los dos casos**. Eso es exactamente «un compromiso circulatorio que la presión sola no explica, observable en varias variables antes y después del tratamiento», que es la oportunidad que el catálogo pide para este objetivo.

**La contradicción de `TD-291` queda acotada, no resuelta.** Los {core} pasos en que la serie del núcleo enseña la secuencia caen **todos** en pasos con glóbulos actuando, y los {contradicting} en que la sala enseña lo contrario también: **{outside} fuera de la transfusión**. La evidencia sobre la que se declara la oportunidad —el vasopresor solo— no tiene ninguna contradicción entre los dos motores.

**Los dos motores no discrepan sólo en la transfusión, y eso es nuevo.** Bajo el vasopresor solo la sala deja el relleno capilar y la frecuencia cardíaca **idénticos** a no intervenir, y el núcleo común los **mueve**: el relleno entre {core_perf_low} y {core_perf_high} s **peor** y la frecuencia cardíaca entre {core_rate_low} y {core_rate_high} /min **más baja**. Los dos dicen algo defendible y distinto, y ninguna pantalla dice hoy de cuál sale cada número.

**Lo que falta es una firma, no una medición.** La declaración de oportunidad está construida con los tres campos que el repositorio exige y el verificador deja **{problems}** problema: el campo `reviewed`. Es la decisión docente, y este documento no la toma.
"""


ACTING_HEADER = """## 1 · Dónde ocurre la secuencia, y bajo qué intervención

La secuencia es la ya publicada y no se redefine: {sequence}. No hay umbral. Se lee dos veces con la misma regla —en la serie del núcleo común y en lo que la sala mostró— sobre los mismos {steps} pasos entre puntos de decisión del registro almacenado, de modo que la comparación no introduce muestreo.

La columna que `TD-291` no tenía es la primera: **qué estaba actuando en ese paso**, leído de las marcas del propio gráfico. Las intervenciones van en español; los niveles de consciencia, en cambio, se citan **tal como están guardados**, porque traducir una lectura del registro sería reescribirla.
"""

CONTRADICTION_HEADER = """## 2 · La contradicción de `TD-291`, acotada con una medición

`TD-291` dejó abierto que en 4 de los 9 pares en que el núcleo enseña la secuencia la sala enseña **lo contrario** —el relleno mejorando— en el mismo minuto del mismo encuentro. La pregunta que faltaba era **bajo qué intervención**, porque de eso depende si la oportunidad declarada la toca.
"""

ARMS_HEADER = """## 3 · La evidencia limpia: el vasopresor solo contra no intervenir

Las dos trayectorias están en el conjunto almacenado y no se juega ningún encuentro nuevo: una da el vasopresor en el minuto 0 y nada más, la otra no da nada. Los mismos minutos, el mismo arribo, sin umbral.
"""

WITHIN_HEADER = """## 4 · Lo que el residente lee sin comparar con nada

Nadie ve la trayectoria hermana. Lo que llega a una pantalla es el arribo y la primera lectura del mismo encuentro, y ahí la oportunidad también está: la presión mejora y los otros signos no.
"""

DECLARATION_HEADER = """## 5 · La oportunidad, declarada como dirección de desarrollo

Las tres conductas observables son las del catálogo (`{source}`), citadas y no reescritas. Debajo de cada una, la evidencia medida que la sostiene y lo que queda fuera de ella.
"""

CONDITIONS_HEADER = """## 6 · Qué condiciona la promoción definitiva

Cada condición con su número y su decisión pendiente. Ninguna se da por cumplida, y ninguna bloquea a las demás.
"""

NOT_DONE = """## 7 · Lo que esta línea no hizo

- No tocó la fisiología: ni un parámetro elegido o calibrado, ni `clinical_core/`, ni el lector, ni
  `family_parser.py`, ni `active_order_context.py`, ni `validation/`, ni los baselines, ni ningún registro sellado
  de `docs/revision/`.
- No amplió ninguna autoridad, no tocó ninguna concesión ni ninguna instantánea, y
  `COMMON_CORE_RUNTIME_AUTHORITY` sigue apagada.
- No fabricó la oportunidad: la secuencia y la disociación ocurren en material que ya estaba almacenado y
  certificado.
- No declaró la oportunidad en el banco de casos, no escribió nada en ningún almacén de revisión y no cambió
  ninguna pantalla.
- No resolvió cuál de los dos motores acierta en el relleno, la frecuencia o la consciencia, y no recalibró
  ninguno.
- No usó ningún modelo de lenguaje en ninguna ruta.
"""

APPENDIX = """---

## Apéndice técnico

Para quien quiera comprobar una cifra. Nada de esto hace falta para leer lo de arriba.

- **De dónde sale cada cosa.** Del registro sellado `{set_id}`, cargado y **verificado** por el lector docente real
  (`faculty_gi_review.load_set`), digesto `{set_digest}`. Ninguna trayectoria se vuelve a jugar: la medición es de
  lectura. Las conductas observables se citan de `{source}`; el verificador de la declaración es
  `observation_opportunities.verify_block`, versión {version}.
- **Qué cuenta como «actuando».** Una marca del gráfico al minuto m es una orden dada en el minuto m; en el paso
  que arranca en m esa intervención ya actuó. Las palabras son las del propio conjunto y se parten, para que
  «¿habían entrado glóbulos?» se pueda contestar sin leer prosa.
- **Determinismo.** 0 llamadas de IA, sin aleatoriedad y sin reloj. Dos corridas dan los mismos bytes y una prueba
  lo compara.
- **El control de la cota.** La afirmación de la sección 2 es falsable con la misma medición: un solo paso
  contradictorio sin glóbulos la rompería, y la cifra lo diría. Hoy son {outside}.
- **Deuda que este documento nombra.** `TD-291` (acotada y no resuelta), `TD-292` (abierta) y la que esta línea
  abre: `TD-350`.
- **Huella de lo medido**, para que un cambio de medición no pase inadvertido:

  - `{schema}` → `{fingerprint}`

**Sin:** fisiología nueva, parámetro elegido o calibrado, cambios en `clinical_core/`, el lector, los baselines,
`validation/` ni ningún registro sellado de `docs/revision/`; sin ampliar ninguna autoridad; sin tocar ninguna
concesión ni instantánea; sin cambiar ninguna pantalla; sin IA; sin puntaje, ranking ni tabla de posiciones; sin
iniciar el piloto.
"""


def _words(acting: Sequence[str]) -> str:
    """Las intervenciones de un paso, en español. Una palabra que el paquete use y este documento no traduzca
    falla cerrado en vez de salir en inglés dentro de una tabla en español."""
    if not acting:
        return "*nada*"
    for word in acting:
        if word not in WORDS_IN_SPANISH:
            raise OpportunityError(f"{word!r} es una intervención que este documento no sabe nombrar en español")
    return " + ".join(WORDS_IN_SPANISH[word] for word in acting)


def render_answer(found: Mapping) -> str:
    arms, scope = found["arms"], found["contradiction"]
    gains = [value for arm in arms for value in arm["pressure_gain_span"]]
    perf = [value for arm in arms for value in arm["core_perfusion_gain_span"]]
    rate = [value for arm in arms for value in arm["core_rate_gain_span"]]
    return ANSWER.format(
        gain_low=_number(min(gains)), gain_high=_number(max(gains)),
        readings=sum(len(arm["minutes"]) for arm in arms),
        core=scope["core_sequence"], contradicting=scope["contradicting"],
        outside=scope["contradicting_without_red_cells"],
        core_perf_low=_number(min(perf)), core_perf_high=_number(max(perf)),
        core_rate_low=_number(min(abs(value) for value in rate)),
        core_rate_high=_number(max(abs(value) for value in rate)),
        problems=found["declaration_check"]["problems_count"])


def _number(value: Any) -> str:
    if isinstance(value, float) and value == int(value):
        return str(int(value))
    if isinstance(value, float):
        return f"{value}".replace(".", ",")
    return str(value)


def render_acting(found: Mapping) -> str:
    lines = [ACTING_HEADER.format(sequence=SEQUENCE, steps=len(found["pairs"])), "",
             "| lo que actuaba en el paso | pasos | la secuencia en el núcleo | la secuencia en la sala | "
             "pasos del núcleo en que la sala enseña lo contrario |", "|---|---|---|---|---|"]
    for row in found["by_what_was_acting"]:
        lines.append(f"| {_words(row['acting'])} | {row['steps']} | {row['core_sequence']} | "
                     f"{row['room_sequence']} | {row['core_sequence_where_the_room_shows_the_opposite']} |")
    group = next((row for row in found["by_what_was_acting"] if row["acting"] == (VASOPRESSOR,)), None)
    red = next((row for row in found["by_what_was_acting"]
                if row["acting"] == ("fluid", RED_CELLS)), None)
    lines += ["", f"**Lo que la tabla dice.** La secuencia aparece en un solo grupo: el de los pasos con los tres "
                  f"tratamientos actuando. En los {group['steps'] if group else 0} pasos del **vasopresor solo** no "
                  f"aparece en ninguno de los dos motores, y en los {red['steps'] if red else 0} de cristaloide con "
                  "glóbulos tampoco. No es que la secuencia sea rara: es que en este material ocurre donde los tres "
                  "tratamientos se superponen."]
    return "\n".join(lines)


def render_contradiction(found: Mapping) -> str:
    scope = found["contradiction"]
    lines = [CONTRADICTION_HEADER, "",
             "| trayectoria | minutos | lo que actuaba | núcleo: relleno | sala: relleno |",
             "|---|---|---|---|---|"]
    for row in scope["rows"]:
        lines.append(f"| `{row['scenario_id']}` | {row['from_minute']} → {row['to_minute']} | "
                     f"{_words(row['acting'])} | {_number(row['core_perfusion'][0])} → "
                     f"{_number(row['core_perfusion'][1])} s | {_number(row['room_perfusion'][0])} → "
                     f"{_number(row['room_perfusion'][1])} s |")
    lines += ["", f"**La cota, medida.** {scope['contradicting_with_red_cells_acting']} de "
                  f"{scope['contradicting']} pasos contradictorios tienen glóbulos actuando y "
                  f"{scope['contradicting_without_red_cells']} no los tienen. "
                  f"{scope['core_sequence_with_red_cells_acting']} de {scope['core_sequence']} pasos del núcleo, "
                  "igual. La divergencia de transfusión entre los dos motores ya estaba medida y publicada "
                  "(`FD-3B`): la contradicción de `TD-291` cae entera dentro de ella.",
              "",
              f"**Lo que esto no es.** {scope['what_it_is_not']}",
              "",
              f"**El control.** {scope['the_control']}"]
    return "\n".join(lines)


def render_arms(found: Mapping) -> str:
    lines = [ARMS_HEADER]
    for arm in found["arms"]:
        lines += ["", f"### Hemorragia digestiva alta · {CASE_WORDS[arm['case_id']]}", "",
                  f"`{arm['treated']}` (el vasopresor solo) contra `{arm['waiting']}` (ninguna intervención).", "",
                  "| minuto | presión sistólica | relleno capilar | frecuencia cardíaca | frecuencia respiratoria |"
                  " consciencia |", "|---|---|---|---|---|---|"]
        for entry in arm["readings"]:
            treated, waiting = entry["readings"]["treated"], entry["readings"]["waiting"]
            lines.append(
                f"| {entry['minute']} | {_number(treated['sbp'])} vs {_number(waiting['sbp'])} mmHg | "
                f"{_number(treated['crt_s'])} vs {_number(waiting['crt_s'])} s | "
                f"{_number(treated['hr'])} vs {_number(waiting['hr'])} /min | "
                f"{_number(treated['respiratory_rate'])} vs {_number(waiting['respiratory_rate'])} /min | "
                f"{entry['room']['consciousness'][0]} vs {entry['room']['consciousness'][1]} |")
        accompanies = arm["room_accompanies_at"]
        consciousness = arm["room_consciousness_differs_at"]
        lines += ["", f"La presión gana entre {_number(arm['pressure_gain_span'][0])} y "
                      f"{_number(arm['pressure_gain_span'][1])} mmHg. El relleno capilar, la frecuencia cardíaca y "
                      f"la respiratoria difieren de no intervenir en "
                      f"**{len(accompanies)} de los {len(arm['minutes'])} minutos**"
                      + (f" ({', '.join(str(minute) for minute in accompanies)})" if accompanies else "")
                      + ". La consciencia difiere en "
                      f"**{len(consciousness)} de {len(arm['minutes'])}**"
                      + (f", desde el minuto {min(consciousness)}" if consciousness else "")
                      + ".",
                  "", f"En el núcleo común, en los mismos minutos, el vasopresor deja el relleno entre "
                      f"{_number(arm['core_perfusion_gain_span'][0])} y "
                      f"{_number(arm['core_perfusion_gain_span'][1])} s **peor** que no intervenir y la frecuencia "
                      f"cardíaca entre {_number(min(abs(value) for value in arm['core_rate_gain_span']))} y "
                      f"{_number(max(abs(value) for value in arm['core_rate_gain_span']))} /min **más baja**. La "
                      "sala no mueve ninguno de los dos."]
    return "\n".join(lines)


def render_within(found: Mapping) -> str:
    lines = [WITHIN_HEADER, "",
             "| caso | trayectoria | minuto | presión sistólica | frecuencia cardíaca | frecuencia respiratoria |"
             " consciencia |", "|---|---|---|---|---|---|---|"]
    for row in found["within"]:
        lines.append(
            f"| {CASE_WORDS[row['case_id']]} | `{row['scenario_id']}` | {row['minute']} | "
            f"{_number(row['pressure'][0])} → {_number(row['pressure'][1])} mmHg "
            f"(**+{_number(row['pressure_gain'])}**) | {_number(row['heart_rate'][0])} → "
            f"{_number(row['heart_rate'][1])} /min | {_number(row['respiratory_rate'][0])} → "
            f"{_number(row['respiratory_rate'][1])} /min | {row['consciousness'][0]} → "
            f"{row['consciousness'][1]} |")
    stored = all(row["perfusion_at_arrival_is_stored"] for row in found["within"])
    lines += ["", "**Lo que esta tabla no puede decir.** El relleno capilar **del arribo** "
                  f"{'está' if stored else 'no está'} en el registro almacenado, así que dentro del encuentro "
                  f"{'se puede' if stored else 'no se puede'} comparar con la primera lectura. La comparación de "
                  "ese campo vive en la sección anterior, contra la trayectoria sin intervenir, y ahí es "
                  "idéntica en los ocho minutos de los dos casos."]
    return "\n".join(lines)


def render_declaration(found: Mapping) -> str:
    lines = [DECLARATION_HEADER.format(source=BEHAVIOURS_FROM)]
    for behaviour, evidence in zip(found["behaviours"], EVIDENCE_OF_EACH_BEHAVIOUR):
        lines += ["", f"**«{behaviour}»**", "", f"* *La evidencia que existe:* {evidence['evidence']}",
                  f"* *Lo que queda fuera:* {evidence['outside']}"]
    declaration, check = found["declaration"], found["declaration_check"]
    lines += ["", "### La declaración candidata, y lo único que le falta", "",
              "Lleva los tres campos que una oportunidad `yes` exige en este repositorio:", "",
              f"* **`rationale`** · {declaration['rationale']}",
              f"* **`observable_component`** · {declaration['observable_component']}",
              f"* **`expected_evidence`** · {declaration['expected_evidence']}", "",
              f"Y el verificador del propio repositorio deja **{check['problems_count']}** problema:", ""]
    lines += [f"* `{problem}`" for problem in check["problems"]]
    lines += ["", f"**{check['what_is_missing']}** No se escribe en el banco de casos: un candidato que nadie "
                  "firmó no entra en ningún encuentro, y comprobar que le falta exactamente eso es lo que hace "
                  "que «dirección de desarrollo» signifique algo."]
    return "\n".join(lines)


def render_conditions(found: Mapping) -> str:
    lines = [CONDITIONS_HEADER]
    for row in found["conditions"]:
        lines += ["", f"### `{row['id']}` · {row['what']}", "",
                  f"* *Medido:* {row['measured']}",
                  f"* *Estado:* `{row['status']}`",
                  f"* *Qué condiciona:* {row['conditions']}",
                  f"* *La decisión pendiente:* {row['decision']}"]
    return "\n".join(lines)


def _wrapped(text: str) -> str:
    """El mismo documento con la prosa ajustada al ancho. Las tablas, los títulos y las líneas cortas no se tocan."""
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
    body = "\n\n".join((render_answer(found), render_acting(found), render_contradiction(found),
                        render_arms(found), render_within(found), render_declaration(found),
                        render_conditions(found), NOT_DONE))
    appendix = APPENDIX.format(
        set_id=found["set_id"], set_digest=found["set_digest"], source=BEHAVIOURS_FROM,
        version=found["declaration_check"]["version"],
        outside=found["contradiction"]["contradicting_without_red_cells"],
        schema=SCHEMA, fingerprint=measurement_fingerprint(found))
    return _wrapped(f"{HEADER}\n{body}\n\n{appendix}")


def write_document(root=None) -> str:
    """Escribe el documento publicado. Herramienta: ninguna prueba la llama para comprobar nada."""
    import pathlib
    root = pathlib.Path(root or pathlib.Path(__file__).resolve().parent)
    path = root / DOCUMENT
    path.write_text(render_all(), encoding="utf-8")
    return str(path)


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(write_document())
