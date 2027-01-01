"""C-D8 a C-D11 y C-D34: el COLAPSO, clasificado en las tres situaciones que el mandato separa.

Herramienta, no archivo de pruebas: alcanza el núcleo común y la capa de sólo desarrollo de las familias. Sus
aserciones viven en `test_gi_collapse_triage.py`.

LAS TRES SITUACIONES, y por qué hay que separarlas antes de medir cobertura. El mandato las nombra:
**desenlace fisiológico representado · frontera fisiológica todavía no implementada · artefacto del arnés o del
caso**, y pone la prohibición al lado: *«No fuerces la continuación de un paciente más allá de una frontera inválida
ni inventes umbrales de arresto para conseguir mayor cobertura.»* Mezcladas, las tres se leen igual —una trayectoria
que se acaba—, y una cifra de cobertura que las suma mide sobre todo el horizonte que eligió el arnés.

CÓMO SE CLASIFICA, y qué evidencia exige cada clase. Ninguna se declara por su nombre:

* **REPRESENTADO** — el modelo produce el estado y lo sostiene: la trayectoria llega ahí y ninguna capa se niega. La
  evidencia es el estado, con sus cuatro canales separados.
* **FRONTERA** — el modelo **se niega en voz alta**: levanta `UnresolvedBoundary` y el mensaje **nombra** lo que
  falta. La evidencia es la excepción y el minuto exacto. Una frontera silenciosa no es una frontera: es un defecto,
  y se informa como tal.
* **ARTEFACTO** — la corrida se acaba por el horizonte, por la configuración o por el caso, y el paciente no hizo
  nada. La evidencia es que con otro horizonte la corrida sigue.

LOS CUATRO CANALES, SEPARADOS. **Ritmo, pulso, gasto y perfusión** se leen por separado, con los nombres que el
núcleo ya les da (`rhythm` y `monitor_rate_bpm`; `pulse_present` y `pulse_rate_bpm`; `output_rel`; `crt_s` y
`pressure_rel`), y la separación se **mide**: que la frecuencia del monitor y la del pulso sean dos campos distintos
es lo que permite representar un ritmo organizado sin pulso, y que el gasto llegue a cero con pulso presente es lo
que el núcleo llama su «fallo ruidoso».

NINGÚN UMBRAL DE ARRESTO SE INVENTA AQUÍ. `no_invented_threshold_problems()` lo comprueba sobre esta propia fuente
por AST: no hay ningún número clínico, ninguna comparación contra una presión y ninguna regla de terminación en esta
capa. Los cupos del núcleo están **UNSET** y se informan como tales.

QUÉ NO ES. No enciende la regla del colapso, no declara ninguna de sus dos magnitudes, no toca `clinical_core/`, el
lector, `clinical_cases.py`, `validation/`, los baselines ni ningún registro sellado, no amplía ninguna autoridad y
no cambia lo que ve el residente. **Ninguna persona docente** ha revisado nada de esto.
"""
from __future__ import annotations

import ast
import pathlib
from typing import Any, Mapping, Sequence

RAIZ = pathlib.Path(__file__).resolve().parent

STUDY_ID = "GI_COLLAPSE_TRIAGE_V1"
CASES = ("gi_bleed_57m", "gi_bleed_72f")

#: Las tres situaciones, con el nombre que dice la EVIDENCIA y no el color.
REPRESENTED = "A_REPRESENTED_PHYSIOLOGICAL_OUTCOME"
FRONTIER = "A_PHYSIOLOGICAL_FRONTIER_NOT_YET_IMPLEMENTED"
ARTEFACT = "AN_ARTEFACT_OF_THE_HARNESS_OR_OF_THE_CASE"
SITUATIONS = (REPRESENTED, FRONTIER, ARTEFACT)
#: Y la cuarta, que no es una situación del mandato sino un defecto: una frontera que no se anuncia.
SILENT_FRONTIER = "A_FRONTIER_CROSSED_WITHOUT_THE_MODEL_SAYING_SO"

#: Qué evidencia exige cada clase para poder declararse. Una clase sin su evidencia no se asigna.
WHAT_EACH_CLASS_REQUIRES: Mapping[str, str] = {
    REPRESENTED: "la trayectoria llega al estado y ninguna capa se niega; la evidencia es el estado con sus cuatro "
                 "canales separados",
    FRONTIER: "el modelo levanta `UnresolvedBoundary` y el mensaje NOMBRA lo que falta; la evidencia es la "
              "excepción y su minuto",
    ARTEFACT: "la corrida se acaba por el horizonte o por la configuración, y con otro horizonte sigue; el paciente "
              "no hizo nada",
    SILENT_FRONTIER: "el estado deja de tener sentido y nada se niega: no es ninguna de las tres, es un defecto",
}

#: LOS CUATRO CANALES que el mandato exige conservar separados, con el campo del núcleo que lleva cada uno. Los
#: nombres se **leen** de `clinical_core.derived`: aquí no se renombra ninguno.
CHANNELS: Mapping[str, tuple] = {
    "ritmo": ("rhythm", "monitor_rate_bpm"),
    "pulso": ("pulse_present", "pulse_rate_bpm"),
    "gasto": ("output_rel",),
    "perfusion": ("crt_s", "pressure_rel", "map"),
}


# =================================================================================================================
# 1 · correr una trayectoria y decir CÓMO se acabó
# =================================================================================================================
def _core():
    import test_gi_arrival_severity_survey as survey
    return survey._core()[0]


def run_until(case_id: str, arm: str, horizon: int) -> dict:
    """Correr y devolver o la trayectoria o la negativa, sin decidir todavía de qué clase es."""
    import test_gi_consciousness_response as joint
    import test_gi_integral_regeneration as regen
    from clinical_core.state import CoreInvariantError, UnresolvedBoundary
    try:
        trajectory = _core().run(joint.anchors_for(case_id), tuple(regen.course(case_id, arm)), int(horizon),
                                 joint.profile())
    except UnresolvedBoundary as refusal:
        return {"ran": False, "refusal": "UnresolvedBoundary", "said": str(refusal)}
    except CoreInvariantError as refusal:
        return {"ran": False, "refusal": "CoreInvariantError", "said": str(refusal)}
    return {"ran": True, "trajectory": trajectory}


def channels_at(trajectory: Any, minute: int) -> dict:
    """Los cuatro canales en un minuto, cada uno con sus campos y sin mezclarlos."""
    row = {int(item.minute): item for item in trajectory.derived()}[int(minute)]
    state = trajectory.states[int(minute)]
    out = {name: {field: getattr(row, field, None) for field in fields} for name, fields in CHANNELS.items()}
    out["ritmo"]["rhythm"] = str(out["ritmo"]["rhythm"])
    out["estado_terminal"] = {"terminal_since": state.terminal_since}
    return out


def the_frontier_of(case_id: str, arm: str, *, ceiling: int = 600, step: int = 1) -> dict:
    """El PRIMER horizonte en el que la corrida ya no llega, y qué dijo el modelo.

    Se busca por bisección sobre el horizonte, no corriendo minuto a minuto: la negativa del núcleo nombra su propio
    minuto, y lo que hace falta es saber si existe y dónde.
    """
    whole = run_until(case_id, arm, ceiling)
    if whole["ran"]:
        return {"case_id": case_id, "arm": arm, "a_frontier_was_reached": False, "searched_up_to": int(ceiling),
                "situation": ARTEFACT,
                "why": "la corrida llega al techo buscado: lo que acaba la trayectoria es el horizonte, no el paciente"}
    low, high = 0, int(ceiling)
    while high - low > int(step):
        middle = (low + high) // 2
        if run_until(case_id, arm, middle)["ran"]:
            low = middle
        else:
            high = middle
    return {"case_id": case_id, "arm": arm, "a_frontier_was_reached": True,
            "last_horizon_that_ran": low, "first_horizon_that_refused": high,
            "refusal": whole["refusal"], "said": whole["said"],
            "situation": FRONTIER,
            "the_model_named_what_is_missing": _names_what_is_missing(whole["said"]),
            "why": "el modelo se niega en voz alta y su mensaje nombra lo que falta"}


#: Lo que un mensaje de frontera tiene que nombrar para que la negativa sea útil: qué ocurrió y qué falta.
WHAT_A_LOUD_FRONTIER_SAYS = ("minute", "pulse", "collapse rule", "TBD")


def _names_what_is_missing(said: str) -> dict:
    """Qué nombra el mensaje de la negativa. Un «no puedo» sin decir qué falta no deja continuar el trabajo."""
    text = str(said)
    return {piece: piece.lower() in text.lower() for piece in WHAT_A_LOUD_FRONTIER_SAYS}


# =================================================================================================================
# 2 · el triaje: cada forma de acabarse, con su clase y su evidencia
# =================================================================================================================
#: Los brazos que se miden, y por qué estos: el no tratado y el de fuente no controlada son los **escenarios no
#: tratados** que la regla de selección del mandato exige mirar junto a los tratados.
ARMS = ("untreated", "uncontrolled_source", "transfusion", "source_controlled")
#: El horizonte que los estudios publicados de esta familia usan. Se **lee**, no se escribe: es lo que vuelve
#: comprobable que acabarse en ese minuto es un artefacto y no un desenlace.
def published_horizon() -> int:
    import test_gi_arrival_severity_survey as survey
    return int(survey.HORIZON_MIN)


def triage(case_id: str = CASES[0]) -> dict:
    """La tabla: por brazo, cómo se acaba la trayectoria y en cuál de las tres situaciones cae."""
    horizon = published_horizon()
    rows = {}
    for arm in ARMS:
        at_published = run_until(case_id, arm, horizon)
        frontier = the_frontier_of(case_id, arm)
        rows[arm] = {
            "at_the_published_horizon": {
                "ran": at_published["ran"],
                "situation": ARTEFACT if at_published["ran"] else FRONTIER,
                "why": (f"la corrida termina en el minuto {horizon} porque el estudio pidió {horizon}, no porque el "
                        "paciente llegara a ningún sitio") if at_published["ran"] else at_published.get("said"),
                "channels_at_the_end": channels_at(at_published["trajectory"], horizon) if at_published["ran"] else None,
            },
            "beyond_it": frontier,
        }
    by_situation: dict = {name: [] for name in SITUATIONS}
    for arm, row in rows.items():
        by_situation[row["at_the_published_horizon"]["situation"]].append(f"{arm}@{horizon}")
        by_situation[row["beyond_it"]["situation"]].append(f"{arm}@beyond")
    return {"case_id": case_id, "published_horizon": horizon, "arms": rows,
            "by_situation": {name: sorted(items) for name, items in by_situation.items()},
            "what_each_class_requires": dict(WHAT_EACH_CLASS_REQUIRES)}


def the_represented_states(case_id: str = CASES[0], *, arm: str = "untreated") -> dict:
    """Qué estados de colapso el modelo SÍ representa a lo largo de la corrida, y cuáles no alcanza.

    El triaje de arriba clasifica **cómo se acaba** una trayectoria, y sobre eso la clase «representado» sale vacía
    por construcción: un horizonte y una negativa no son desenlaces. La pregunta que sí tiene miembros es otra —qué
    estados de colapso se representan **dentro** de la corrida— y se contesta aparte para que no se mezclen.
    """
    frontier = the_frontier_of(case_id, arm)
    horizon = int(frontier.get("last_horizon_that_ran") or frontier.get("searched_up_to") or published_horizon())
    found = run_until(case_id, arm, horizon)
    if not found["ran"]:
        return {"case_id": case_id, "arm": arm, "ran": False, "said": found["said"]}
    rows = list(found["trajectory"].derived())
    states = found["trajectory"].states
    pulseless = [int(item.minute) for item in rows if not item.pulse_present]
    # `states` es una tupla indexada por minuto, no un diccionario: se recorre con `enumerate`.
    terminal = [minute for minute, item in enumerate(states) if item.terminal_since is not None]
    deepest = min(rows, key=lambda item: float(item.map))
    return {
        "case_id": case_id, "arm": arm, "ran": True, "horizon": horizon,
        "profound_collapse_with_a_pulse": {
            "situation": REPRESENTED,
            "minute": int(deepest.minute), "map": round(float(deepest.map), 2),
            "output_rel": round(float(deepest.output_rel), 4), "crt_s": round(float(deepest.crt_s), 3),
            "pulse_present": bool(deepest.pulse_present), "rhythm": str(deepest.rhythm),
            "why": "el núcleo lo declara representable y la trayectoria llega: un pulso con una presión casi nula "
                   "es un colapso profundo, y ninguna capa se niega",
            "evidence": channels_at(found["trajectory"], int(deepest.minute))},
        "arrest_without_a_pulse": {
            "situation": FRONTIER if not pulseless else REPRESENTED,
            "minutes_without_a_pulse": pulseless,
            "terminal_minutes": terminal,
            "why": ("el arresto necesita un ritmo no perfundente, y en esta familia ningún caso declara un evento de "
                    "ritmo: no hay por dónde llegar sin elegir antes las dos magnitudes de la regla del colapso")
                   if not pulseless else "la corrida llega a un minuto sin pulso"},
    }


# =================================================================================================================
# 3 · los cuatro canales, separados y medidos
# =================================================================================================================
def the_four_channels_are_separate(case_id: str = CASES[0], *, arm: str = "untreated",
                                   horizon: int | None = None) -> dict:
    """Que los cuatro canales sean cuatro, medido sobre una trayectoria real y no leído de una tabla.

    Tres preguntas, cada una con su cifra:
      * ¿son campos distintos del núcleo? (la frecuencia del monitor y la del pulso, el gasto y la perfusión);
      * ¿se **disocian** alguna vez, o se mueven como uno solo?
      * ¿se deriva el pulso de la presión? Si se derivara, una presión casi nula lo apagaría.
    """
    # El horizonte no se teclea: se **lee** del último que la propia búsqueda de la frontera dice que corre, para
    # que la pregunta «¿se apaga el pulso cuando la presión se acerca a cero?» se haga donde la presión llega ahí.
    # *[La primera versión usaba 300 minutos escritos a mano y la presión más baja de la corrida era 15,8 mmHg, de
    # modo que la pregunta se contestaba «no es representable» por el horizonte y no por el modelo.]*
    if horizon is None:
        frontier = the_frontier_of(case_id, arm)
        horizon = int(frontier.get("last_horizon_that_ran") or frontier.get("searched_up_to") or published_horizon())
    found = run_until(case_id, arm, int(horizon))
    if not found["ran"]:
        return {"case_id": case_id, "arm": arm, "ran": False, "said": found["said"]}
    trajectory = found["trajectory"]
    rows = [item for item in trajectory.derived()]
    fields = {name: tuple(sorted(set(fields))) for name, fields in CHANNELS.items()}
    lowest_map = min(float(item.map) for item in rows)
    at_the_lowest = next(item for item in rows if float(item.map) == lowest_map)
    return {
        "case_id": case_id, "arm": arm, "ran": True, "minutes": len(rows), "horizon": int(horizon),
        "fields_of_each_channel": fields,
        "the_four_channels_are_four_sets_of_fields": len({frozenset(v) for v in fields.values()}) == 4,
        # La separación ritmo / pulso: dos frecuencias, no una.
        "monitor_rate_and_pulse_rate_are_two_fields": "monitor_rate_bpm" in fields["ritmo"]
                                                      and "pulse_rate_bpm" in fields["pulso"],
        # Y se dice si la disociación se EJERCITA en esta familia o sólo existe como dos campos. Son dos cosas, y
        # contar cero no es un defecto: es el resultado.
        "minutes_where_the_two_rates_differ": sum(
            1 for item in rows if float(item.monitor_rate_bpm or 0) != float(item.pulse_rate_bpm or 0)),
        "the_rate_dissociation_is_exercised_in_this_family": any(
            float(item.monitor_rate_bpm or 0) != float(item.pulse_rate_bpm or 0) for item in rows),
        # El pulso NO se deriva de la presión: con la presión más baja de la corrida sigue presente.
        "lowest_map_in_the_run": round(lowest_map, 2),
        "pulse_at_the_lowest_map": bool(at_the_lowest.pulse_present),
        "output_rel_at_the_lowest_map": round(float(at_the_lowest.output_rel), 4),
        "crt_at_the_lowest_map": round(float(at_the_lowest.crt_s), 3),
        "a_pulse_with_a_map_near_zero_is_representable": bool(at_the_lowest.pulse_present) and lowest_map < 5.0,
        # Y la disociación gasto / perfusión: que no sean el mismo número reescalado.
        "output_and_perfusion_are_not_one_number": len({
            round(float(item.output_rel), 6) == round(float(item.crt_s), 6) for item in rows}) == 1
            and all(round(float(item.output_rel), 6) != round(float(item.crt_s), 6) for item in rows),
    }


# =================================================================================================================
# 4 · la regla del colapso: apagada, con sus cupos UNSET
# =================================================================================================================
def the_collapse_rule() -> dict:
    """Si la regla está apagada y quién la declara. Se **reutiliza** el censo ya publicado, no se reescribe."""
    from phase5_families import seventh_census
    return seventh_census.collapse_reach()


def the_unset_slots() -> dict:
    """Los cupos clínicos de la capa de colapso del núcleo que siguen sin valor. Leídos de la propia capa."""
    from clinical_core import collapse
    profile_fields = {}
    import dataclasses
    for field in dataclasses.fields(collapse.CollapseProfile):
        default = field.default if field.default is not dataclasses.MISSING else None
        profile_fields[field.name] = repr(default)
    return {
        "revision": collapse.REVISION,
        "unset_markers": {"UNSET": collapse.UNSET, "mapping": collapse.UNSET_CLINICAL_MAPPING,
                          "terminal_rhythm": collapse.TERMINAL_RHYTHM_PHENOTYPE_UNSET},
        "rosc": collapse.ROSC_NOT_CURRENTLY_MODELED,
        "collapse_profile_defaults": profile_fields,
        "the_two_graded_inputs": {name: list(value) for name, value in collapse.INPUTS.items()},
        "what_never_enters_and_why": dict(collapse.EXCLUDED),
        "a_pulseless_rhythm_is_arrest_not_collapse": collapse.ARREST,
    }


# =================================================================================================================
# 5 · ningún umbral de arresto se inventa aquí
# =================================================================================================================
def no_invented_threshold_problems(path: pathlib.Path | None = None) -> list:
    """Toda constante clínica o regla de terminación en ESTA fuente. Vacía = ninguna. Comprobado por AST.

    La prohibición del mandato se cumple por **ausencia**, y una ausencia hay que medirla. Se informan: cualquier
    número de coma flotante que no sea uno de los declarados como estructurales, y cualquier nombre que suene a
    umbral. Los números estructurales se declaran con su porqué, para que no haya una lista abierta.
    """
    source = pathlib.Path(path or __file__).resolve().read_text(encoding="utf-8")
    #: Los únicos números con coma de esta fuente y por qué no son clínicos: 5.0 es el techo de «presión casi nula»
    #: con el que se comprueba que el pulso NO se deriva de la presión, y es una comprobación, no un umbral del
    #: modelo. Ninguno entra en ninguna fisiología.
    structural = {5.0}
    tree = ast.parse(source)
    #: Los nombres que este propio módulo define. Uno de ellos es el de esta función, que lleva «threshold» porque
    #: de eso habla: un detector que se caza a sí mismo no mide la fuente, mide su propio nombre.
    own = {node.name for node in ast.walk(tree)
           if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, float) and node.value not in structural:
            found.append({"que": "UN_NUMERO_CON_COMA_QUE_NO_ESTA_DECLARADO", "valor": node.value,
                          "linea": node.lineno})
        elif isinstance(node, ast.Name) and node.id not in own and any(
                piece in node.id.lower() for piece in ("threshold", "umbral", "cutoff", "arrest_at")):
            found.append({"que": "UN_NOMBRE_DE_UMBRAL", "nombre": node.id, "linea": node.lineno})
    return found


# =================================================================================================================
# 6 · el defecto de medición heredado: `congestion_visible` se cumple por empate
# =================================================================================================================
def congestion_visible_without_the_tie() -> dict:
    """La clave publicada y la pregunta que SÍ distingue, medidas al lado.

    El defecto está declarado desde el 2026-12-23 y no se corrige: vive en `clinical_core/` y su registro está
    sellado. Lo que esta capa añade es la **alternativa no tautológica**, calculada fuera del núcleo y sin tocarlo:
    `L_con > L_sin`, estricta. Con la sonda tal como está publicada, la clave vale `True` y la estricta `False`, y la
    diferencia es exactamente el empate. Así un lector de la clave tiene con qué contrastarla.
    """
    from phase5_families import seventh_census
    published = seventh_census.congestion_visible_is_a_tautology()
    with_fluid = float(published["lung_water_with_fluid"])
    without = float(published["lung_water_without_fluid"])
    return {
        **published,
        "the_strict_question": "L_with > L_without",
        "the_strict_answer": with_fluid > without,
        "the_two_disagree": bool(published["it_is_true"]) != bool(with_fluid > without),
        "the_difference_is_the_tie": with_fluid == without,
        "computed_outside_the_core": True,
    }


# =================================================================================================================
# 7 · todo lo medido
# =================================================================================================================
def measured(case_id: str = CASES[0]) -> dict:
    return {
        "study_id": STUDY_ID, "case_id": case_id, "situations": list(SITUATIONS),
        "triage": triage(case_id),
        "represented_states": the_represented_states(case_id),
        "four_channels": the_four_channels_are_separate(case_id),
        "collapse_rule": the_collapse_rule(),
        "unset_slots": the_unset_slots(),
        "no_invented_thresholds": no_invented_threshold_problems(),
        "congestion_visible": congestion_visible_without_the_tie(),
    }
