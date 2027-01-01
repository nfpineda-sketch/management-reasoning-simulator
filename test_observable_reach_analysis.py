"""EL ALCANCE DE LA LECTURA: qué observables se PUEDEN atribuir, medido antes de cambiar nada.

QUÉ PREGUNTA CONTESTA ESTA CAPA
===============================
Una sola, y no es la que parece. El apartado 6 del mandato del 2027-01-01 pide «avanzar desde los tres observables
inicialmente habilitados hasta los restantes». `TD-2602` midió que eso era imposible por una razón **estructural**:
`physiology_view` devolvía el motor heredado para los catorce campos restantes **por construcción**, de modo que el
`0 / 17` de la sala era honesto pero su techo era `3 / 17` aunque la fisiología estuviera transferida.

Este módulo mide, campo por campo, **qué impide exactamente** atribuir cada observable, y clasifica los diecisiete
en las tres clases que el encargo fija:

  (a) el núcleo ya produce **la misma** cantidad y sólo falta la vía de lectura;
  (b) el núcleo produce algo **relacionado** y la correspondencia exige una decisión docente, **nombrada**;
  (c) el núcleo **no produce nada equivalente** para este perfil.

LO QUE ESTE MÓDULO NO HACE
==========================
No elige ninguna magnitud, instantánea, constante ni regla clínica. No amplía ninguna autoridad, no mueve ninguna
bandera, ninguna concesión ni ninguna instantánea, no escribe en ningún almacén, no llama a ninguna IA, no toca la
red, no cambia lo que ve un residente y no puntúa nada. No edita `clinical_core/`, el lector, `family_engine.py`,
`validation/`, los baselines ni ningún registro sellado. **Levantar el techo de la lectura no transfiere ningún
observable**: si al terminar la cifra de la sala sigue en `0 / 17`, sigue en `0 / 17`.

POR QUÉ EL ARCHIVO SE LLAMA `test_*`
====================================
Por lo mismo que `test_physiology_provenance.py` y `test_observable_transfer_analysis.py`: las guardas que cuentan
los módulos raíz de la aplicación excluyen ese prefijo y un registro sellado fija ese número. Un módulo de
desarrollo que ninguna pantalla importa pertenece a ese lado de la línea.
"""
from __future__ import annotations

import functools
from typing import Any, Mapping

#: Lo que este análisis es, hasta que una decisión docente diga otra cosa. Viaja con cada estructura que construye.
PROPOSED = "OBSERVABLE_READING_REACH_MEASUREMENT_NO_AUTHORITY_GRANTED_NO_OBSERVABLE_TRANSFERRED"

# == las tres clases del encargo, con su definición operativa ====================================================
CLASS_A = "THE_CORE_PUBLISHES_THE_SAME_QUANTITY_AND_ONLY_THE_READING_PATH_WAS_MISSING"
CLASS_B = "THE_CORE_PUBLISHES_A_RELATED_QUANTITY_AND_THE_CORRESPONDENCE_NEEDS_A_FACULTY_DECISION"
CLASS_C = "THE_CORE_PUBLISHES_NOTHING_EQUIVALENT_FOR_THIS_PROFILE"
CLASSES = (CLASS_A, CLASS_B, CLASS_C)
#: Cómo se deriva la clase. **No se elige a ojo**: sale de la clase de procedencia que el laboratorio de cabecera
#: ya publica por campo (`candidate_lab.bedside.Field.provenance`), que a su vez está medida contra el núcleo.
HOW_THE_CLASS_IS_DERIVED = (
    "de `candidate_lab.bedside.FIELDS[*].provenance`, que es la clase de procedencia medida contra el núcleo y "
    "publicada por campo: `COMMON_CORE_SHADOW` (la MISMA cantidad) es la clase (a); "
    "`CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE` (el número es del núcleo y la regla que lo vuelve palabra es del "
    "motor heredado) es la clase (b); `CORE_PRODUCES_ANOTHER_QUANTITY` y `CORE_REFUSES_FOR_THIS_PROFILE` son la "
    "clase (c). Ninguna se escribe aquí y ninguna se reinterpreta.")

#: La decisión docente **abierta** que cada campo de la clase (b) o (c) necesitaría, con su nombre. Se copia del
#: sitio donde el repositorio ya la declara y el arnés exige que los nombres coincidan con los de esa fuente: no se
#: inventa ninguna y no se resuelve ninguna.
OPEN_DECISION_OF = {
    "work_of_breathing": ("S-3 / TD-453: si la carga respiratoria de esta familia puede leerse como su carga "
                          "circulatoria; el canal propio del núcleo no tiene escritor ni lector en esta familia"),
    "extremities": "C-D4: la correspondencia palabra↔número del relleno capilar",
    "peripheral_perfusion": "C-D4: la correspondencia palabra↔número del relleno capilar",
    "mental_status": "C-D4: si el índice del núcleo y el nivel del motor heredado son el mismo nivel clínico",
    "respiratory_support": ("ninguna decisión bastaría: está MEDIDO que fracción→dispositivo no es una función, y "
                            "el propio núcleo llama a la FiO2 un ajuste de soporte y no un canal"),
    "ph": "GI-D3: las tres ganancias de ácido-base que el perfil comprometido de la familia no declara",
    "pco2_mm_hg": "GI-D3: las tres ganancias de ácido-base que el perfil comprometido de la familia no declara",
    "bicarbonate_mmol_l": "GI-D3: las tres ganancias de ácido-base que el perfil comprometido no declara",
}

# == las razones por las que un campo no se puede atribuir, cada una con su nombre ===============================
BLOCK_NONE = "NOTHING_BLOCKS_IT_THE_READING_PATH_DERIVES_THE_ENGINE_FROM_THE_EVIDENCE"
BLOCK_WHITELIST = "THE_VIEW_SHORT_CIRCUITS_ON_A_FIELD_WHITELIST_BEFORE_IT_LOOKS_AT_THE_EVIDENCE"
BLOCK_CONSTANT = "THE_VIEWS_ENGINE_READER_IS_A_CONSTANT_AND_NEVER_LOOKS_AT_THE_EVIDENCE"
BLOCK_NO_VIEW = "NO_PUBLISHED_VIEW_SPEAKS_FOR_THIS_FIELD"
BLOCK_NO_DOMAIN = "NO_REGISTERED_AUTHORITY_DOMAIN_OWNS_THIS_FIELD_AND_THE_REGISTRY_REFUSES_IT_BY_NAME"
BLOCK_DERIVED_LABEL = "THE_FIELD_IS_A_DISPLAY_DERIVATION_OF_A_DOMAIN_AND_THE_CONTRACT_REFUSES_TO_OWN_IT"


def _bedside() -> Any:
    from candidate_lab import bedside
    return bedside


def _registry() -> dict:
    """El registro de dominios de autoridad, leído. Dos hoy; `admissible_domain` rechaza por nombre los demás."""
    import runtime_authority as ra
    return dict(ra.AUTHORITY_DOMAINS)


def _views() -> tuple:
    import perfusion_view
    import physiology_view
    return (physiology_view, perfusion_view)


def domain_of_field() -> dict:
    """Por campo, el dominio registrado que lo posee y en qué calidad. **Derivado del registro**, no de una lista."""
    out: dict = {}
    for domain_id, spec in _registry().items():
        for name in tuple(spec.fields):
            out[str(name)] = {"domain_id": domain_id, "as": "own", "live": bool(spec.live),
                              "grant_id": str(spec.grant_id),
                              "a_grant_module_is_routed": bool(spec.grant_module_is_routed)}
        for name in tuple(spec.derived_in_display):
            out[str(name)] = {"domain_id": domain_id, "as": "display_derivation", "live": bool(spec.live),
                              "grant_id": str(spec.grant_id),
                              "a_grant_module_is_routed": bool(spec.grant_module_is_routed)}
    return out


def the_registry_refuses(field: str) -> tuple:
    """`(rechazado, por_qué)` cuando se le pide al registro el dominio de UN campo suelto. Se le pregunta, no se supone."""
    import runtime_authority as ra
    ok, why = ra.admissible_domain((str(field),))
    return (not ok, str(why))


def the_view_that_speaks_for(field: str):
    """La vista publicada cuyo dominio PROPIO contiene este campo, o `None`. Derivado de `FIELDS`, no de un mapa."""
    for view in _views():
        if str(field) in tuple(view.FIELDS):
            return view
    return None


# =================================================================================================================
# 1 · la tabla: una fila por observable, con su clase y su bloqueo
# =================================================================================================================
@functools.lru_cache(maxsize=1)
def per_observable() -> dict:
    """Los diecisiete campos de la sala: quién los calcula, qué publica el núcleo, su clase y qué los bloquea.

    El denominador es **lo que el residente ve**, no lo que el núcleo calcula: los mismos 17 que la cuenta publicada
    usa (`candidate_lab.bedside.FIELDS`). Contar sobre el núcleo daría otro número y mediría otra cosa.
    """
    bedside = _bedside()
    owners, rows = domain_of_field(), {}
    for field in bedside.FIELDS:
        key = field.key
        owner = owners.get(key)
        view = the_view_that_speaks_for(key)
        refused, why_refused = the_registry_refuses(key)
        if field.provenance == bedside.FROM_THE_CORE:
            klass = CLASS_A
        elif field.provenance == bedside.FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE:
            klass = CLASS_B
        else:
            klass = CLASS_C
        rows[key] = {
            "group": field.group,
            "who_computes_it_today": "LEGACY_FAMILY_ENGINE",
            "the_core_publishes": str(field.provenance),
            "the_core_calls_it": field.core,
            "class": klass,
            "the_open_faculty_decision": OPEN_DECISION_OF.get(key),
            "registered_domain": owner,
            "the_registry_refuses_it_alone": refused,
            "why_the_registry_refuses_it": why_refused,
            "a_published_view_speaks_for_it": None if view is None else view.__name__,
        }
    return rows


def by_class() -> dict:
    """Los diecisiete agrupados por clase. Es la cuenta que el informe tiene que dar, y sale de la tabla."""
    groups: dict = {name: [] for name in CLASSES}
    for key, row in per_observable().items():
        groups[row["class"]].append(key)
    return {name: tuple(sorted(keys)) for name, keys in groups.items()}


# =================================================================================================================
# 2 · el techo, medido construyendo la evidencia con el ESCRITOR REAL del repositorio
# =================================================================================================================
#: El escritor del ancla de procedencia es `runtime_authority_session.advance_anchor`, y recibe el punto
#: comprometido **como parámetro**. Este sitio no lo reimplementa: lo llama, de modo que la evidencia de la medición
#: es un ancla de verdad —con su digesto— y no un diccionario escrito a mano.
HOW_THE_EVIDENCE_IS_BUILT = (
    "`runtime_authority_session.advance_anchor(None, sitio, minuto, punto)`, el escritor real del ancla, sin "
    "editarlo: recibe el punto comprometido como parámetro y no impone ningún dominio, así que un ancla que "
    "comprometa la frecuencia cardíaca o el relleno capilar se construye HOY y verifica (`anchor_problems() == []`).")


class _Site:
    """El sitio de autoridad mínimo que el escritor del ancla necesita. No concede nada y no toca ningún almacén."""

    def __init__(self, grant_id: str = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V14") -> None:
        self.grant = {"grant_id": grant_id, "fingerprint": "0" * 64}
        self.minutes_committed: tuple = ()
        self.case_id, self.family = "gi_bleed_57m", "gi_bleed"
        self.encounter_id, self.experiment_id = "reach-measurement", "reach-measurement"
        self.snapshot_id = "GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1"


def an_encounter_whose_authority_committed(point: Mapping, minute: int = 12,
                                           grant_id: str = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V14") -> dict:
    """Un estado cuya autoridad comprometió ESE punto en ESE minuto, con el ancla que el escritor real produce.

    No es un encuentro de la página y no pretende serlo: es la evidencia que un compromiso real deja en el estado,
    construida por el mismo código que la deja. Lo que se mide con ella es si la vía de lectura puede **expresar**
    la atribución, que es lo único que este encargo levanta.
    """
    import runtime_authority as ra
    import runtime_authority_session as session
    anchor = session.advance_anchor(None, _Site(grant_id), int(minute), dict(point))
    observable = {str(name): value for name, value in dict(point).items()}
    return {"observable": observable, "sim_time": int(minute), ra.PROVENANCE_ANCHOR_KEY: anchor}


def the_same_encounter_with_this_field_committed(field: str) -> dict:
    """El observable de un encuentro REAL, con el ancla de que una autoridad comprometió ESE campo en ESE minuto.

    Una sola forma de estado para los diecisiete, que difiere **sólo** en qué campo comprometió el ancla: así, si
    un campo no se puede atribuir, la razón no puede ser la forma del estado. El valor comprometido es el que el
    encuentro real tiene cuando es un número, y `1.0` cuando no lo es —porque un punto comprometido que no fuera un
    número no diría qué se comprometió, y lo que se quiere medir es justamente que el valor VIVO no es un número—.
    """
    import runtime_authority as ra
    import runtime_authority_session as session
    live = the_live_observable()
    shape = live["by_field"][str(field)]
    committed = shape["value"] if shape["is_a_number"] else 1.0
    anchor = session.advance_anchor(None, _Site(), int(live["minute"]), {str(field): committed})
    return {"observable": dict(live["observable"]), "sim_time": int(live["minute"]),
            ra.PROVENANCE_ANCHOR_KEY: anchor}


def the_evidence_verifies(state: Mapping) -> list:
    """Que el ancla de ese estado es una que el repositorio escribió y nadie cambió. Se le pregunta a su verificador."""
    import runtime_authority as ra
    import runtime_authority_session as session
    return list(session.anchor_problems(dict(state).get(ra.PROVENANCE_ANCHOR_KEY)))


def the_reading_path_of(field: str, state: Mapping) -> dict:
    """Qué contesta hoy cada vía de lectura sobre ESE campo en ESE estado, preguntándoselo a las dos vistas."""
    import perfusion_view as qv
    import physiology_view as pv
    own = the_view_that_speaks_for(field)
    return {
        "physiology_view": pv.engine_of_state(state, field),
        "perfusion_view": qv.engine_of_state(state, field),
        "the_view_of_its_own_domain": None if own is None else own.__name__,
        "from_its_own_view": None if own is None else own.engine_of_state(state, field),
        "reach_problems": tuple(pv.reach_problems(state, field)),
    }


#: Los dos casos del dominio vivo, reutilizados de la medición que ya los corre. No se vuelven a escribir.
def _cases() -> tuple:
    import test_phase12_gi_matrix_analysis as matrix
    return tuple(matrix.CASES)


@functools.lru_cache(maxsize=1)
def the_live_observable() -> dict:
    """El observable que un encuentro REAL deja, **reutilizado** de la medición que ya lo corre.

    No se abre otro encuentro: `test_phase12_gi_matrix_analysis.live_run()` ya recorre el camino de órdenes de la
    página con los dos motores y pide los laboratorios de verdad, y de ahí sale lo que el estado heredado guarda.
    Importa el VALOR y su tipo, no el número: el tipo decide si la vía de lectura puede llevar la procedencia
    dentro del valor, porque los portadores son subclases de `int` y de `float`.
    """
    import test_phase12_gi_matrix_analysis as matrix
    run = matrix.live_run()["per_case"][_cases()[0]]
    observable = dict(run["legacy_observable"])
    return {"case": _cases()[0], "minute": int(run["minute"]),
            "observable": observable,
            "by_field": {field.key: {"value": observable.get(field.key),
                                     "type": type(observable.get(field.key)).__name__,
                                     "is_a_number": not isinstance(observable.get(field.key), bool)
                                     and isinstance(observable.get(field.key), (int, float)),
                                     "present_in_the_observable": field.key in observable}
                         for field in _bedside().FIELDS},
            "provenance": ("`test_phase12_gi_matrix_analysis.live_run()[per_case][*]['legacy_observable']`: el "
                           "estado heredado de un encuentro real, no un estado construido")}


#: Por qué un campo cuyo valor no es un número queda fuera del alcance, y por qué **no** es una lista blanca. Los
#: portadores de las dos vistas son subclases de `int` y de `float` (`PressureInt`, `PressureFloat`): un valor que
#: no es un número no puede llevar su procedencia DENTRO, y `carry()` lo devuelve tal cual desde el primer día.
#: Es la misma razón por la que el relleno capilar sí entra y sus dos etiquetas no.
WHY_A_WORD_IS_OUT_OF_REACH = (
    "la procedencia viaja DENTRO del valor y los portadores son subclases de `int` y de `float`. Una palabra no "
    "puede llevarla, y `carry()` la devuelve tal cual sin inventarle ninguna. No es una lista de campos: es el "
    "tipo del valor que el encuentro tiene, medido sobre un encuentro real.")
#: Y por qué los cinco del laboratorio quedan fuera aunque dos de ellos sean de la clase (a): **no están en el
#: observable**. Es exactamente lo que el techo de la transferencia ya publicaba —«una autoridad sólo sabe escribir
#: en `state["observable"]` y el laboratorio no está ahí»—, medido aquí desde el otro lado, el de la lectura.
WHY_THE_LABORATORY_IS_OUT_OF_REACH = (
    "el valor no está en `state['observable']`: el laboratorio vive en el historial de diagnósticos del encuentro y "
    "sólo aparece cuando alguien lo pide. El ancla de procedencia y las dos vistas leen el observable, así que no "
    "hay dónde leer ni qué comparar. Llevarlo ahí sería tocar lo que el residente ve y lo que se persiste, que es "
    "otro encargo y otra decisión.")


@functools.lru_cache(maxsize=1)
def the_ceiling() -> dict:
    """**El techo de la lectura**, medido: cuántos de los 17 puede expresar hoy la vía de lectura, y por qué no los demás.

    Para cada campo se construye la evidencia de que una autoridad comprometió **el valor que el encuentro real
    tiene en ese campo** y se le pregunta a la vía de lectura qué motor ve. Usar el valor real importa: un campo
    cuyo valor es una palabra, o que no está en el observable, no se puede atribuir por una razón que no es la
    lista de campos, y construirle un número lo escondería.
    """
    import physiology_view as pv
    live = the_live_observable()
    rows: dict = {}
    for key, row in per_observable().items():
        shape = live["by_field"][key]
        state = the_same_encounter_with_this_field_committed(key)
        reading = the_reading_path_of(key, state)
        engine = reading["from_its_own_view"] or reading["physiology_view"]
        blocked = None
        if engine == pv.LEGACY_ENGINE:
            blocked = (WHY_THE_LABORATORY_IS_OUT_OF_REACH if not shape["present_in_the_observable"]
                       else WHY_A_WORD_IS_OUT_OF_REACH)
        rows[key] = {
            "class": row["class"],
            "the_live_value_is_a_number": shape["is_a_number"],
            "present_in_the_observable": shape["present_in_the_observable"],
            "the_evidence_verifies": not the_evidence_verifies(state),
            "the_reading_path_says": engine,
            "the_reading_path_can_express_it": engine != pv.LEGACY_ENGINE,
            "why_it_cannot": blocked,
            "reach_problems_with_the_evidence_in_place": reading["reach_problems"],
            "which_view": reading["the_view_of_its_own_domain"] or "physiology_view (etiqueta genérica)",
        }
    expressible = tuple(sorted(key for key, row in rows.items() if row["the_reading_path_can_express_it"]))
    of_class_a = tuple(sorted(set(expressible) & set(by_class()[CLASS_A])))
    return {
        "per_field": rows,
        "how_the_evidence_is_built": HOW_THE_EVIDENCE_IS_BUILT,
        "fields_the_reading_path_can_express": expressible,
        "of_them_of_class_a": of_class_a,
        "ceiling": f"{len(expressible)} / {len(rows)}",
        "why_not_the_rest": {key: row["why_it_cannot"] for key, row in rows.items() if row["why_it_cannot"]},
        "what_the_ceiling_is_not": (
            "no es la cifra de observables que el núcleo gobierna. Es cuántos se PODRÍAN atribuir si una autoridad "
            "los comprometiera. La cifra de la sala se mide sobre encuentros reales y esta medición no la mueve"),
        "status": PROPOSED,
    }


# =================================================================================================================
# 3 · el control negativo: la atribución CAMBIA cuando se falsea el productor
# =================================================================================================================
#: Las cuatro maneras de falsear el productor, cada una con su nombre. No son variantes de la misma: cada una rompe
#: un eslabón distinto de la cadena de evidencia, y las cuatro tienen que devolver el motor heredado.
FALSIFICATIONS = ("the_value_in_the_state_is_not_the_one_committed",
                  "the_anchor_is_of_another_minute",
                  "the_committed_point_does_not_cover_the_field",
                  "the_encounter_carries_no_anchor")


def falsify(state: Mapping, field: str, how: str) -> dict:
    """El mismo estado con el productor falseado de UNA manera. No toca el original."""
    import runtime_authority as ra
    body = {key: (dict(value) if isinstance(value, dict) else value) for key, value in dict(state).items()}
    name = str(field)
    if how == "the_value_in_the_state_is_not_the_one_committed":
        body["observable"] = {**body["observable"], name: 7}          # un valor imposible a propósito
    elif how == "the_anchor_is_of_another_minute":
        body["sim_time"] = int(body["sim_time"]) + 1
    elif how == "the_committed_point_does_not_cover_the_field":
        anchor = dict(body[ra.PROVENANCE_ANCHOR_KEY])
        anchor["last_pressure"] = {key: value for key, value in dict(anchor["last_pressure"]).items()
                                   if str(key) != name}
        body[ra.PROVENANCE_ANCHOR_KEY] = anchor
    elif how == "the_encounter_carries_no_anchor":
        body.pop(ra.PROVENANCE_ANCHOR_KEY, None)
    else:                                                            # pragma: no cover - lo dice la llamada
        raise ValueError(f"{how!r} no es una de las falsificaciones declaradas {list(FALSIFICATIONS)}")
    return body


@functools.lru_cache(maxsize=1)
def negative_controls() -> dict:
    """**Un control negativo por observable**: con la vía puesta, falsear el productor CAMBIA la atribución.

    Una vista que dijera «núcleo» tanto si el núcleo calculó como si no no mediría nada. Por cada campo que la vía
    de lectura puede expresar se comprueba que, con la evidencia, responde una autoridad, y que cada una de las
    cuatro falsificaciones la devuelve al motor heredado.
    """
    import physiology_view as pv
    rows: dict = {}
    for key in the_ceiling()["fields_the_reading_path_can_express"]:
        view = the_view_that_speaks_for(key) or pv
        clean = the_same_encounter_with_this_field_committed(key)
        answers = {how: view.engine_of_state(falsify(clean, key, how), key) for how in FALSIFICATIONS}
        rows[key] = {
            "with_the_evidence": view.engine_of_state(clean, key),
            "with_the_producer_falsified": answers,
            "every_falsification_changes_the_attribution": all(
                value == pv.LEGACY_ENGINE for value in answers.values()),
            "which_view": view.__name__,
        }
    return {"per_field": rows,
            "how_many": len(rows),
            "all_of_them_change": all(row["every_falsification_changes_the_attribution"]
                                      for row in rows.values()),
            "why_this_is_the_control": (
                "el mismo patrón del centinela ya probado para la presión: se falsea el PRODUCTOR y se comprueba "
                "que la atribución cambia. Aquí el productor se falsea en la propia evidencia —el valor, el "
                "minuto, la cobertura y el ancla entera—, porque la atribución se lee de ahí"),
            "status": PROPOSED}


# =================================================================================================================
# 4 · que para el dominio de presión la respuesta es LA MISMA de antes, campo por campo
# =================================================================================================================
def _free_names(bodies) -> set:
    """Los nombres globales que estas funciones usan y no definen ellas mismas. Por árbol sintáctico, no por texto."""
    import ast

    usados, ligados = set(), set()
    for body in bodies:
        ligados.add(body.name)
        for nodo in ast.walk(body):
            if isinstance(nodo, ast.Name):
                (ligados if isinstance(nodo.ctx, ast.Store) else usados).add(nodo.id)
            elif isinstance(nodo, ast.arg):
                ligados.add(nodo.arg)
    return usados - ligados


def the_pressure_domain_is_unchanged(base: str = "origin/phase-13-integration") -> dict:
    """La vía de lectura ANTERIOR, compilada de su propia fuente en el commit base, contra la de hoy.

    No es una promesa: la función de antes se ejecuta. Si las dos no coinciden en todos los estados que se les
    presentan, esta medición lo dice. Cubre los tres campos del dominio propio y los catorce restantes, con y sin
    evidencia, porque lo que hay que comprobar es que levantar el techo no cambió ninguna respuesta que ya existía.
    """
    import ast
    import pathlib
    import subprocess

    import physiology_view as pv
    root = pathlib.Path(__file__).resolve().parent
    # La rama base se mueve: otras lineas empujan a `phase-13-integration` mientras esta trabaja. Lo que hay que
    # comparar es la via de lectura del **punto del que salio esta rama**, no la del extremo de hoy, porque si no la
    # afirmacion «no cambio ninguna respuesta que ya existia» cambiaria de significado sin avisar. Se resuelve el
    # antecesor comun; si no se puede, se usa la referencia tal cual y el resultado dice cual se uso.
    fork = subprocess.run(["git", "merge-base", "HEAD", base], cwd=str(root), capture_output=True, text=True)
    punto = fork.stdout.strip() if fork.returncode == 0 and fork.stdout.strip() else base
    done = subprocess.run(["git", "show", f"{punto}:physiology_view/__init__.py"],
                          cwd=str(root), capture_output=True, text=True)
    if done.returncode != 0:
        return {"compared": False, "why": done.stderr.strip()[:200]}
    tree = ast.parse(done.stdout)
    wanted = {"engine_of_state", "anchor_of", "_observable"}
    bodies = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in wanted]
    namespace: dict = {"Mapping": Mapping, "Any": Any, "FIELDS": pv.FIELDS, "LEGACY_ENGINE": pv.LEGACY_ENGINE,
                       "CERTIFIED_AUTHORITY": pv.CERTIFIED_AUTHORITY,
                       "PROVENANCE_ANCHOR_KEY": pv.PROVENANCE_ANCHOR_KEY, "ANCHOR_TYPE": pv.ANCHOR_TYPE,
                       "STATE_AUTHORITY_OCCURRED": pv.STATE_AUTHORITY_OCCURRED}
    # `TD-2951` (2027-01-01): el espacio se rellena con lo que la fuente base **de verdad** nombre, resuelto contra el
    # módulo de hoy, en vez de una lista fija de seis. Con la lista fija, esta comparación se rompía con un
    # `NameError` en cuanto la rama se integraba: el antecesor común dejaba de ser el punto del que salió la rama y
    # pasaba a ser el extremo ya integrado, cuya fuente llama a auxiliares que la lista no traía. Lo que se compara
    # es la **lógica de decisión** de `engine_of_state`, no sus auxiliares.
    for nombre in sorted(_free_names(bodies)):
        if nombre not in namespace and hasattr(pv, nombre):
            namespace[nombre] = getattr(pv, nombre)
    exec(compile(ast.Module(body=bodies, type_ignores=[]), "<base physiology_view>", "exec"), namespace)
    before = namespace["engine_of_state"]
    # Y se DICE cuándo la comparación perdió su mordida: una vez integrada la rama, el antecesor común ya contiene el
    # cambio y comparar «antes» con «hoy» es una tautología. Una tautología verde que se presenta como una
    # comparación es peor que una comparación que declara que ya no compara nada.
    sin_mordida = done.stdout == (root / "physiology_view" / "__init__.py").read_text(encoding="utf-8")

    states = []
    for key in per_observable():
        clean = the_same_encounter_with_this_field_committed(key)
        states.append((f"committed:{key}", clean))
        for how in FALSIFICATIONS:
            states.append((f"committed:{key}/{how}", falsify(clean, key, how)))
    states.append(("pressure:committed", an_encounter_whose_authority_committed({"sbp": 96.0, "dbp": 61.0,
                                                                                "map": 72.0})))
    states.append(("no anchor at all", {"observable": {"sbp": 88, "hr": 124}, "sim_time": 2}))
    states.append(("no observable", {"sim_time": 2}))

    disagreements, same = [], 0
    for label, state in states:
        for field in per_observable():
            old = before(state, field)
            new = pv.engine_of_state(state, field)
            if old == new:
                same += 1
            else:
                disagreements.append({"state": label, "field": field, "before": old, "after": new,
                                      "in_the_pressure_domain": field in pv.FIELDS})
    return {
        "compared": True, "base": punto, "base_ref": base,
        # True = el antecesor común ya trae el cambio, así que la comparación no puede hallar ninguna diferencia.
        "the_base_already_contains_todays_code": sin_mordida,
        "answers_compared": same + len(disagreements),
        "answers_that_agree": same,
        "disagreements": tuple(disagreements),
        "disagreements_in_the_pressure_domain": tuple(row for row in disagreements
                                                      if row["in_the_pressure_domain"]),
        "how": ("la `engine_of_state` del commit base se compila de su propia fuente con `ast` y se EJECUTA; no se "
                "lee, no se describe y no se da por supuesta"),
    }


# =================================================================================================================
# 5 · lo que NO cambió, dicho donde se ve
# =================================================================================================================
def what_this_does_not_do() -> tuple:
    """Lo que esta línea no hizo y no puede hacer. Cada punto es comprobable, no una promesa."""
    import runtime_authority as ra
    import runtime_shadow as rs
    import substitution_site as sub
    return (
        f"`COMMON_CORE_RUNTIME_AUTHORITY` sigue en {rs.COMMON_CORE_RUNTIME_AUTHORITY!r}",
        "ninguna concesión, instantánea ni bandera se movió: esta capa no escribe en `os.environ` y no abre "
        "ninguna compuerta",
        f"la bandera de la capa de sustitución sigue apagada por omisión (`{sub.FLAG}`, modo `{sub.mode({})}`)",
        "ningún dominio nuevo se registró: `runtime_authority.AUTHORITY_DOMAINS` sigue con los dos de siempre",
        "ninguna magnitud, instantánea, constante ni regla clínica se eligió",
        "ningún observable se transfirió: la cifra de la sala no la mueve esta medición",
        "`clinical_core/`, el lector, `family_engine.py`, `validation/` y los baselines no se tocaron",
        f"estado: {PROPOSED}",
    )


def problems() -> list:
    """Toda razón por la que esta medición no se sostiene. Vacía: se sostiene. Es lo que la prueba exige."""
    out: list = []
    groups = by_class()
    total = sum(len(keys) for keys in groups.values())
    if total != len(per_observable()):
        out.append(f"las clases cubren {total} campos y la sala tiene {len(per_observable())}")
    for key, row in per_observable().items():
        if row["class"] in (CLASS_B, CLASS_C) and not row["the_open_faculty_decision"]:
            out.append(f"{key}: de la clase {row['class']} y sin decisión docente nombrada")
    ceiling = the_ceiling()
    for key, row in ceiling["per_field"].items():
        if not row["the_evidence_verifies"]:
            out.append(f"{key}: la evidencia construida no verifica contra su propio verificador")
    controls = negative_controls()
    if not controls["all_of_them_change"]:
        out.append("algún control negativo no cambia la atribución al falsear el productor")
    if controls["how_many"] != len(ceiling["fields_the_reading_path_can_express"]):
        out.append("hay campos expresables sin control negativo")
    return out
