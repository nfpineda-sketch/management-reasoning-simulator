"""P10-TP · El PAQUETE ÚNICO DE TRAYECTORIAS PARA REVISIÓN HUMANA: su constructor, su censo y sus guardas.

**Cuarto entregable del hito** (punto 11 del mandato del 2026-12-29). Cierra la limitación con la que terminan todas las
líneas de esta jornada: hay trayectorias repartidas en muchas etapas y **ninguna ruta por la que una persona las revise de
una sentada**.

POR QUÉ EL CONSTRUCTOR VIVE EN UN ARNÉS Y NO EN EL PAQUETE. Es la inversión que `TD-505` ya hizo y que `TD-446` enseñó: la
clasificación de las decisiones la produce un módulo de análisis (`test_decision_reconciliation_analysis`), y un paquete que
la aplicación importa **no importa un módulo de prueba**. Así que el arnés CONSTRUYE el registro sellado y el paquete sólo
LO LEE.

LO QUE ESTE ARCHIVO MIDE, Y NO DECLARA: el censo de las trayectorias almacenadas, cuáles tienen ruta de revisión, cuáles
tienen veredicto humano, de qué candidato salió cada una, y **cuáles de sus valores vienen del núcleo común y cuáles del
motor heredado**.

LOS DOS CONTROLES NEGATIVOS OBLIGATORIOS, cada uno con su control positivo: que el paquete **rechace una trayectoria sin
procedencia declarada** y que **rechace mezclar dos candidatos distintos**. Si los aceptara no protegería nada.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import historical_records as hr
import test_decision_reconciliation_analysis as dr
from trajectory_package import census, groups, index
from test_tree_sources import python_files

ROOT = Path(__file__).resolve().parent
REGISTRO = ROOT / "docs" / "REGISTRO_UNICO_DECISIONES_PENDIENTES.md"
VERSION = "P10-TP-2"
GENERATED_ON = "2026-12-31"

#: Las palabras con las que una fila del registro único pide **una revisión docente de trayectorias**. Se miden sobre el
#: bloque de cada entrada, no se declaran a mano: una fila nueva que lo pida entra sola en la cuenta.
_ASKS = re.compile(r"revisi[oó]n docente|revisar por lotes|cero trayectorias|revisi[oó]n de trayectoria|faculty review", re.I)
_TRAJECTORY = re.compile(r"trayectoria", re.I)

LIMITATIONS = (
    {"id": "NO_FACULTY_PERSON_HAS_REVIEWED_ANY_OF_THESE",
     "text": "Ninguna persona docente ha revisado ninguna de estas trayectorias. El paquete abre la ruta; no es la revisión."},
    {"id": "PACKAGING_IS_NOT_VALIDATION",
     "text": ("Empaquetar no certifica, no valida clínica ni educativamente y no concede autoridad: "
              "`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.")},
    {"id": "ONE_PACKAGE_IS_ONE_CANDIDATE",
     "text": ("El conjunto pertenece a un solo candidato del núcleo. Las trayectorias de otro candidato están en el índice y "
              "**no** en el conjunto: un veredicto no debe hablar de dos candidatos a la vez.")},
    {"id": "THE_INDEX_IS_NOT_A_REVIEW_OF_WHAT_IT_NAMES",
     "text": ("El índice nombra cada trayectoria sellada del árbol, incluidas las que ya tienen ruta o veredicto. Nombrarlas no "
              "las revisa, no las re-revisa y no transfiere ningún juicio anterior.")},
    {"id": "NOTHING_WAS_GENERATED_OR_REGENERATED",
     "text": ("Ninguna trayectoria se generó ni se volvió a generar aquí, y ningún digesto histórico se recalculó como propio: "
              "el paquete referencia los registros sellados por archivo, digesto y escenario.")},
    {"id": "THE_ROUTE_IS_OFF_BY_DEFAULT",
     "text": ("La ruta está detrás de una bandera que, ausente, no importa ni una línea de este paquete: con la bandera apagada "
              "el texto visible del encuentro es el del árbol base.")},
)


def decisions_that_ask_for_a_trajectory_review(text: str | None = None) -> list:
    """Las entradas del registro único que piden **explícitamente** una revisión docente de trayectorias. Medido sobre el documento."""
    lines = (text if text is not None else REGISTRO.read_text(encoding="utf-8")).splitlines()
    inventory = dr.inventario(text) if text is not None else dr.inventario()
    entries = sorted([(entry["linea"], entry["clave"], entry.get("seccion") or "") for entry in inventory["identificadas"]]
                     + [(entry["linea"], entry["titulo"], "") for entry in inventory["tituladas"]])
    classification = dr.clasificacion()
    out = []
    for position, (line, key, section) in enumerate(entries):
        end = entries[position + 1][0] - 1 if position + 1 < len(entries) else len(lines)
        block = "\n".join(lines[line - 1:end])
        if _ASKS.search(block) and _TRAJECTORY.search(block):
            out.append({"entry": key, "section": section,
                        "class": dict(classification.get(key) or {}).get("clase"),
                        "in_the_bridge": key in groups.BRIDGE})
    return out


def _compact(entry: dict) -> dict:
    """Una entrada del censo sin el detalle por ítem: el detalle va, por trayectoria, donde se usa."""
    return {key: value for key, value in entry.items() if key not in ("observables", "provenance")}


def candidate_derivation(descriptors: list) -> dict:
    """De qué candidato es el paquete, DERIVADO y no elegido: el único con trayectorias que pasan todas las reglas."""
    found = sorted({str(entry["candidate"]) for entry in descriptors if entry["candidate"] not in (None, "None", "")})
    by_candidate = {name: sorted(entry["trajectory_id"] for entry in descriptors
                                 if not index.refusals(entry, candidate=name)) for name in found}
    eligible = sorted(name for name, members in by_candidate.items() if members)
    return {"candidates_in_the_tree": found, "admitted_by_candidate": {name: len(members) for name, members in by_candidate.items()},
            "eligible_candidates": eligible,
            "candidate": eligible[0] if len(eligible) == 1 else None,
            "why": ("un solo candidato tiene trayectorias que pasan todas las reglas" if len(eligible) == 1 else
                    "más de un candidato las tiene, o ninguno: el paquete no puede ser uno solo sin una decisión docente")}


def generating_code() -> dict:
    """El código que genera este registro, con su huella por pieza. Es lo que `build` escribe en la procedencia.

    `TD-2404`. Vive en una función propia porque `test_a1` tiene que poder preguntar «¿sigue siendo el mismo código?»
    antes de comparar: la rama estricta de esa guarda era **inalcanzable** -- preguntaba por un `index.GENERATING_CODE`
    que nunca existió -- y por eso la guarda sólo corría su rama de diferencia acotada, cualquiera que fuese el estado
    del código. `pin.py` no entra aquí a propósito (`test_a3`).
    """
    return {
        "trajectory_package/census.py": hr.file_sha256(ROOT / "trajectory_package" / "census.py"),
        "trajectory_package/groups.py": hr.file_sha256(ROOT / "trajectory_package" / "groups.py"),
        "trajectory_package/index.py": hr.file_sha256(ROOT / "trajectory_package" / "index.py"),
        "test_trajectory_package.py::declarations": hr.digest_of(
            {"version": VERSION, "limitations": LIMITATIONS, "bridge": groups.BRIDGE,
             "group_order": groups.GROUP_ORDER, "features": groups.FEATURES}),
    }


def build() -> dict:
    """El registro sellado del paquete. Todo lo que trae está medido o declarado en `groups`; nada se inventa aquí."""
    entries = census.sets()
    descriptors = index.trajectories(entries)
    derivation = candidate_derivation(descriptors)
    candidate = derivation["candidate"]
    selected = [entry for entry in descriptors if not index.refusals(entry, candidate=candidate)]
    refused = [{"trajectory_id": entry["trajectory_id"], "set_file": entry["set_file"], "scenario_id": entry["scenario_id"],
                "candidate": entry["candidate"], "reasons": index.refusals(entry, candidate=candidate)}
               for entry in descriptors if index.refusals(entry, candidate=candidate)]
    classification = dr.clasificacion()
    sources = {}
    for file_name in sorted({entry["set_file"] for entry in selected}):
        stored = json.loads((census.REVISION / file_name).read_text(encoding="utf-8"))
        sources[file_name] = {"record_digest": stored.get("record_digest"), "set_id": stored.get("set_id"),
                              "file_sha256": hr.file_sha256(census.REVISION / file_name),
                              "state": stored.get("state"),
                              "limitations": [part.get("id") for part in (stored.get("limitations") or ())
                                              if isinstance(part, dict)]}
    body = {
        "record_type": index.RECORD_TYPE, "version": VERSION, "package_id": index.PACKAGE_ID,
        "statement": index.STATEMENT, "what_it_is": index.WHAT_IT_IS, "what_it_is_not": dict(index.WHAT_IT_IS_NOT),
        "census": {"summary": census.summary(entries), "sets": [_compact(entry) for entry in entries]},
        "decisions_that_ask_for_a_trajectory_review": decisions_that_ask_for_a_trajectory_review(),
        "admission": {
            "rules": list(index.REASONS),
            "candidate_derivation": derivation,
            "admitted": sorted(entry["trajectory_id"] for entry in selected),
            "refused": sorted(refused, key=lambda entry: entry["trajectory_id"]),
            "problems_of_the_admitted_set": index.admission_problems(selected),
        },
        "package": {
            "candidate": candidate,
            "candidate_certification_at_lineage": next((entry["candidate_certification_at_lineage"] for entry in selected), None),
            "sources": sources,
            "order": index.order(selected, classification=classification),
            "groups": index.grouping(selected, classification=classification),
        },
        "trajectories": [{
            "trajectory_id": entry["trajectory_id"], "set_file": entry["set_file"], "scenario_id": entry["scenario_id"],
            "case_id": entry["case_id"], "title": entry["title"], "short": entry["short"],
            "candidate": entry["candidate"], "candidate_how": entry["candidate_how"],
            "candidate_certification_at_lineage": entry["candidate_certification_at_lineage"],
            "ran_against_a_noncertified_core": entry["ran_against_a_noncertified_core"],
            "shown_from_the_common_core": entry["observables"]["shown_from_the_common_core"],
            "shown_from_the_legacy_engine": entry["observables"]["shown_from_the_legacy_engine"],
            "observables_that_move": entry["observables"]["moved"],
            "observables_that_never_move": entry["observables"]["never_moves"],
            "consciousness_readings": entry["observables"]["consciousness_readings"],
            "features": entry["features"]["present"],
            "features_absent": entry["features"]["absent"],
            "cannot_conclude": index.cannot_conclude(entry),
        } for entry in sorted(selected, key=lambda entry: entry["trajectory_id"])],
        "limitations": [dict(part) for part in LIMITATIONS],
        "bridge_problems": groups.bridge_problems(classification),
        "supersedes": {"record": index.ANTECESOR, "record_id": index.ANTECESOR_ID,
                       "file_sha256": index.ANTECESOR_SHA256, "why": index.ANTECESOR_WHY,
                       "the_antecedent_is_not_rewritten": "un registro generado es inmutable; esta representación es un sucesor",
                       "no_trajectory_is_regenerated_here": True,
                       "no_human_review_travels": "ninguna de las representaciones que esta V2 nombra lleva veredicto humano, "
                                                  "así que no hay nada que transferir y nada se fabrica"},
    }
    body["provenance"] = hr.provenance(
        record_id=index.PACKAGE_ID, generated_on=GENERATED_ON,
        generating_code=generating_code(),
        supersedes={"record": index.ANTECESOR, "file_sha256": index.ANTECESOR_SHA256},
        source_data={"census": census.summary(entries), "sources": sources,
                     "admitted": sorted(entry["trajectory_id"] for entry in selected)})
    return hr.seal(body)


def write_package() -> str:
    """Escribe el registro. Herramienta: ninguna prueba la llama, y un registro ya escrito con otros bytes NO se sobrescribe."""
    return hr.write(index.RECORD_PATH, build())


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(f"{index.RECORD_PATH}: {write_package()}")


# ================================================================================================================
# LAS GUARDAS. Cada control negativo va con su control positivo, y **de uno en uno**: una guarda que sólo se
# comprueba junto a otra no dice cuál de las dos muerde.
# ================================================================================================================
import ast                                                            # noqa: E402  (las guardas van después del constructor)
import re                                                             # noqa: E402
import os                                                             # noqa: E402
from contextlib import contextmanager                                 # noqa: E402

import pytest                                                         # noqa: E402

import faculty_trajectory_review as ftr                               # noqa: E402
import faculty_trajectory_rereview as rr                              # noqa: E402
import trajectory_package                                             # noqa: E402
from trajectory_package import review                                 # noqa: E402

PACKAGE = ROOT / "trajectory_package"
RUNTIME_ROOTS = ("app", "family_engine", "family_parser", "submission_guard", "order_pipeline")


def _imports(path: Path) -> set:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            out.add(node.module.split(".")[0])
    return out


def _module_imports() -> dict:
    """Qué importa cada módulo y cada paquete del árbol, por nombre de módulo raíz o de paquete."""
    graph: dict = {}
    for path in python_files(ROOT):
        relative = path.relative_to(ROOT)
        if relative.parts[0] in {".venv", ".claude"}:
            continue
        name = relative.parts[0][:-3] if len(relative.parts) == 1 else relative.parts[0]
        graph.setdefault(name, set())
        try:
            graph[name] |= _imports(path)
        except SyntaxError:                                           # pragma: no cover - no ocurre hoy
            continue
    return graph


def _reachable(roots, *, without: set | None = None) -> set:
    graph, seen, stack = _module_imports(), set(), list(roots)
    cut = set(without or ())
    while stack:
        name = stack.pop()
        if name in seen or name in cut:
            continue
        seen.add(name)
        stack.extend(graph.get(name, ()))
    return seen


@contextmanager
def _process(values: dict):
    before = {name: os.environ.get(name) for name in values}
    os.environ.update({name: value for name, value in values.items() if value is not None})
    for name, value in values.items():
        if value is None:
            os.environ.pop(name, None)
    try:
        yield
    finally:
        for name, value in before.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


@pytest.fixture()
def store(tmp_path):
    return str(tmp_path / "answers")


def _complete(path: str) -> dict:
    (Path(path)).mkdir(parents=True, exist_ok=True)
    return {trajectory_package.FLAG: "on", trajectory_package.STORE_FLAG: path}


@pytest.fixture(scope="module")
def loaded():
    return review.load()


@pytest.fixture(scope="module")
def stored():
    return index.load()


@pytest.fixture(scope="module")
def descriptors():
    return index.trajectories(census.sets())


# == a · el registro sellado, reconstruible y fijado ==============================================================

def test_a1_the_stored_package_is_exactly_what_its_builder_produces(stored):
    """ADAPTADA el 2026-12-31 (`TD-898`), aplicando el contrato que la propia API escribe.

    `historical_records.same_generating_code` dice que una regeneración SÓLO puede compararse con el registro cuando
    la generó el mismo código, porque «under other code the stored record is evidence of what the OTHER code produced,
    and a difference is not a defect of either». El registro almacenado sigue íntegro y correctamente fijado --eso lo
    comprueba `test_a2`, que pasa--; lo que cambió es el MATERIAL DE ORIGEN: `docs/PHASE11_CLINICAL_DIRECTIONS.md`
    ganó dos decisiones clínicas (`C-D25` y `C-D27`) el 2026-12-30, así que el constructor de hoy produce 15 filas
    donde el registro guarda 13.

    No se afloja nada: cuando el código es el mismo se exige igualdad total; cuando ha cambiado se exige que el
    registro almacenado siga siendo un SUBCONJUNTO EXACTO del de hoy --ninguna fila modificada, ninguna perdida-- y
    que lo añadido esté clasificado por el registro único. Un cambio de clase de una decisión ya registrada, o una que
    desapareciera, ponen la prueba roja.

    ADAPTADA otra vez el 2026-12-31 (`TD-2404`), con DOS cosas que la dejan más estricta y no menos:

    * la rama estricta era **inalcanzable**: preguntaba por `index.GENERATING_CODE`, un atributo que el paquete nunca
      declaró, así que `code` era siempre `{}` y la guarda corría SIEMPRE la rama de diferencia acotada, aunque el
      código no se hubiera movido. Ahora pregunta por el mismo mapa que escribe el constructor
      (`generating_code()`), de modo que con el código quieto se exige **igualdad total**, que es lo que hoy ocurre
      sobre el registro sucesor.
    * el literal `["C-D25", "C-D27", "C-D34"]` de la rama acotada describía lo añadido **sobre la V1**, y la V1 ya es
      el antecesor: sobre el sucesor no describe nada. Lo sustituye lo que de verdad protegía esa línea -- que una fila
      no aparezca de la nada --: toda fila añadida tiene que ser una entrada que la reconciliación del registro único
      clasifica.
    """
    assert stored["ok"], stored["problems"]
    rebuilt = build()
    code = generating_code()
    if hr.same_generating_code(stored["record"], code):
        assert rebuilt == stored["record"], "the stored package is not what this builder produces today"
        return
    clave = lambda row: (row["entry"], row["section"])
    antes = {clave(row): row for row in stored["record"]["decisions_that_ask_for_a_trajectory_review"]}
    hoy = {clave(row): row for row in rebuilt["decisions_that_ask_for_a_trajectory_review"]}
    assert set(antes) <= set(hoy), sorted(set(antes) - set(hoy))          # ninguna fila se perdió
    for key, row in antes.items():
        assert hoy[key] == row, (key, row, hoy[key])                      # ninguna fila cambió
    # *[2026-12-31, `TD-1100`: el selector corta por ENTRADA y no por sección, así que una frase con las palabras que
    #  busca, puesta en el preámbulo de una sección, cae dentro del bloque de la entrada anterior y la admite por un
    #  texto que no es suyo (pasó con `C-D31`). Queda declarado en el propio registro y el preámbulo se reescribió;
    #  corregir el selector para que corte por sección es decisión pendiente.]*
    clasificadas = set(dr.clasificacion())
    anadidas = sorted({entry for entry, _ in set(hoy) - set(antes)})
    assert [entry for entry in anadidas if entry not in clasificadas] == [], anadidas
    # y todo lo demás del registro -- el censo, los grupos, lo que el paquete afirma -- se reproduce exacto
    aparte = ("decisions_that_ask_for_a_trajectory_review", "provenance", "record_digest")
    assert ({k: v for k, v in rebuilt.items() if k not in aparte}
            == {k: v for k, v in stored["record"].items() if k not in aparte})


def test_a2_the_package_is_sealed_indexed_and_its_digest_recomputes(stored):
    assert hr.record_problems(stored["record"]) == []
    assert hr.index_problems() == []
    entry = hr.load_index()["records"][index.RECORD_PATH.name]
    assert entry["class"] == hr.VERSIONED
    assert entry["file_sha256"] == hr.file_sha256(index.RECORD_PATH)
    assert entry["record_digest"] == stored["digest"] == index.PINNED_RECORD_DIGEST


def test_a3_the_pin_lives_outside_the_fingerprint_of_the_code_that_generates_the_record(stored):
    """Si el digesto se fijara dentro del código generador, fijarlo cambiaría la huella y la huella el digesto."""
    generating = set(dict(stored["record"]["provenance"]["generating_code"]))
    assert "trajectory_package/pin.py" not in generating
    assert "PINNED_RECORD_DIGEST = pin.RECORD_DIGEST" in (PACKAGE / "index.py").read_text(encoding="utf-8")


def test_a4_a_record_whose_digest_is_not_the_pinned_one_is_refused(tmp_path, stored):
    other = tmp_path / "other.json"
    other.write_text(json.dumps({**stored["record"], "statement": "another statement"}), encoding="utf-8")
    assert index.load(other)["problems"] == ["the package record is not the stored one (its digest does not recompute)"]
    assert index.load(index.RECORD_PATH, expected_digest="0" * 64)["problems"][0].startswith("the package record is not the pinned one")


# == b · LOS DOS CONTROLES NEGATIVOS OBLIGATORIOS, cada uno con su control positivo ===============================

def _admitted(descriptors) -> list:
    """Las trayectorias que entran hoy, con el candidato **derivado** y no escrito por su nombre (`TD-2402`).

    ADAPTADA el 2026-12-31. Antes nombraba el literal ``PHASE2_AMENDMENT_5``, que era el candidato de las dieciocho del
    opioide cuando se escribió. Al sellarse ``PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json`` esa representación quedó
    **superada** y el propio paquete la rechaza por su regla `A_SUPERSEDED_REPRESENTATION`, así que el literal seleccionaba
    cero trayectorias y los seis controles negativos dejaban de medir nada: reventaban en ``selected[0]``.

    Lo que protege es **lo mismo y más**: el candidato sale ahora de `candidate_derivation`, que es exactamente el que usa
    el constructor del registro, de modo que los controles negativos atacan el conjunto que el paquete realmente formaría.
    Si la derivación dejara de dar un solo candidato, `test_b1` lo ve.
    """
    return [entry for entry in descriptors
            if not index.refusals(entry, candidate=candidate_derivation(descriptors)["candidate"])]


def test_b1_positive_control_the_admitted_trajectories_do_form_one_review_set(descriptors):
    derivation = candidate_derivation(descriptors)
    selected = _admitted(descriptors)
    # El candidato es uno solo y DERIVADO, y las admitidas son las 18 del opioide en su representación VIVA -- la
    # sucesora, que declara su candidato en el bloque de sucesión --. Siguen siendo 18, como cuando el paquete se
    # escribió, pero de la representación que hoy no está superada. Medido, no declarado.
    assert derivation["candidate"] == "PHASE2_AMENDMENT_8" and derivation["eligible_candidates"] == ["PHASE2_AMENDMENT_8"]
    assert sorted({entry["set_file"] for entry in selected}) == ["PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json"]
    assert len(selected) == 18
    assert index.admission_problems(selected) == [], "the positive control must pass, or the negative ones say nothing"


def test_b2_negative_control_a_trajectory_with_no_declared_provenance_is_refused(descriptors):
    selected = _admitted(descriptors)
    intruder = dict(selected[0], trajectory_id="MADE_UP::X", provenance_declared=False)
    problems = index.admission_problems(selected + [intruder])
    assert problems == [f"{index.NO_PROVENANCE}: MADE_UP::X"], problems


def test_b3_negative_control_two_different_candidates_are_never_one_review_set(descriptors):
    selected = _admitted(descriptors)
    intruso = "PHASE2_AMENDMENT_3"
    other = dict(selected[0], trajectory_id="MADE_UP::Y", candidate=intruso)
    problems = index.admission_problems(selected + [other])
    # Los dos nombres que el rechazo enumera son el del intruso y el candidato DERIVADO del conjunto, en el orden
    # ordenado en que la guarda los escribe; antes el segundo era el literal `PHASE2_AMENDMENT_5` (`TD-2402`).
    esperados = ", ".join(sorted({intruso, candidate_derivation(descriptors)["candidate"]}))
    assert problems == [f"{index.ANOTHER_CANDIDATE}: one review set is one candidate, and these are "
                        f"{esperados}"], problems


def test_b4_negative_control_a_trajectory_with_no_named_candidate_is_refused(descriptors):
    selected = _admitted(descriptors)
    nameless = dict(selected[0], trajectory_id="MADE_UP::Z", candidate=None)
    problems = index.admission_problems(selected + [nameless])
    assert problems == [f"{index.NO_CANDIDATE}: MADE_UP::Z"], problems


def test_b5_negative_control_a_superseded_representation_is_refused(descriptors):
    selected = _admitted(descriptors)
    old = dict(selected[0], trajectory_id="MADE_UP::OLD", superseded_representation=True)
    problems = index.admission_problems(selected + [old])
    assert problems == [f"{index.SUPERSEDED}: MADE_UP::OLD"], problems


def test_b6_negative_control_the_same_trajectory_twice_is_refused(descriptors):
    selected = _admitted(descriptors)
    problems = index.admission_problems(selected + [dict(selected[0])])
    assert problems == ["THE_SAME_TRAJECTORY_TWICE: " + selected[0]["trajectory_id"]], problems


def test_b7_negative_control_an_empty_review_set_is_refused():
    assert index.admission_problems([]) == ["a review set with no trajectory is not a review set"]


@pytest.mark.parametrize("reason", index.REASONS)
def test_b8_every_refusal_reason_bites_on_real_material(reason, descriptors):
    """Cada razón declarada rechaza al menos una trayectoria REAL del árbol: una razón que nunca muerde no protege nada."""
    found = [entry["trajectory_id"] for entry in descriptors
             if reason in index.refusals(entry, candidate="PHASE2_AMENDMENT_5")]
    assert found, f"{reason} refuses nothing in this tree"


# == c · el censo, medido y no declarado =========================================================================

def test_c1_the_census_counts_what_the_tree_holds(stored):
    """Las cifras del registro SUCESOR (`TD-2403`). Las de la V1 --10 archivos, 121 trayectorias, 51/30, 31/50-- siguen
    en la V1, byte por byte: lo que se mueve aquí es a qué representación apunta el paquete, no una tolerancia. Entraron
    dos archivos sucesores (el del opioide y el del conjunto multiescenario del tono), así que los archivos pasan de 10 a
    12, los superados de 2 a 4 y las representaciones de 121 a 144; las VIVAS siguen siendo 81."""
    summary = stored["record"]["census"]["summary"]
    assert summary == {
        "files": 12,
        "superseded_files": ["PHASE3_COMMON_TONE_V1_MULTIFAMILY_REVIEW_SET.json",
                             "PHASE3_GI_STAGE_3B_REVIEW_SET.json", "PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR.json",
                             "PHASE4_OPIOID_REVIEW_SET.json"],
        "live_files": 8,
        "trajectories_in_every_representation": 144,
        "trajectories_live": 81,
        "with_a_route": 46, "without_a_route": 35,
        "with_provenance": 58, "without_provenance": 23,
        "with_a_human_verdict": 26, "without_a_human_verdict": 55,
        "candidates": ["None", "PHASE2_AMENDMENT_3", "PHASE2_AMENDMENT_8"],
        "digests_that_do_not_recompute": [],
    }, summary


def test_c2_the_route_is_measured_on_the_modules_and_not_declared(stored):
    """Qué conjunto tiene ruta se lee del texto de los módulos: quién lo fija como SU conjunto y si la aplicación importa su página."""
    by_file = {entry["file"]: entry for entry in stored["record"]["census"]["sets"]}
    assert by_file["PHASE4_OPIOID_REVIEW_SET.json"]["route"] == {
        "loaded_by": [], "owned_by": [], "page_in_app": [], "has_a_route": False}
    assert by_file["PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json"]["route"]["owned_by"] == ["faculty_gi_review.py"]
    assert by_file["PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json"]["route"]["has_a_route"] is True
    # Control positivo de la medición: si ninguna ruta se detectara, el número de «sin ruta» no diría nada.
    assert any(entry["route"]["has_a_route"] for entry in stored["record"]["census"]["sets"])


def test_c3_the_candidate_is_derived_and_not_chosen(stored):
    derivation = stored["record"]["admission"]["candidate_derivation"]
    # `TD-2403`: las 18 del opioide son las de su representación VIVA, que declara `PHASE2_AMENDMENT_8` en su bloque de
    # sucesión; la quinta sigue nombrada y con 0, porque su representación quedó superada.
    assert derivation["admitted_by_candidate"] == {"PHASE2_AMENDMENT_3": 0, "PHASE2_AMENDMENT_5": 0,
                                                   "PHASE2_AMENDMENT_8": 18}
    assert derivation["eligible_candidates"] == ["PHASE2_AMENDMENT_8"]
    assert derivation["candidate"] == "PHASE2_AMENDMENT_8"


def test_c4_which_values_come_from_the_core_and_which_from_the_legacy_engine_is_measured(stored):
    for entry in stored["record"]["trajectories"]:
        assert entry["shown_from_the_common_core"], entry["trajectory_id"]
        assert entry["shown_from_the_legacy_engine"], entry["trajectory_id"]
        assert entry["consciousness_readings"] == ["room", "shared_mechanism"], entry["trajectory_id"]


def test_c5_the_candidate_of_each_trajectory_says_how_it_was_known(stored):
    hows = {entry["candidate_how"] for entry in stored["record"]["trajectories"]}
    # `TD-2401`: la representación viva del opioide no trae `clinical_core` en su procedencia y lo DECLARA en el bloque
    # de sucesión, que es la vía que el censo lee ahora. La V1 lo sabía por el nombre citado (`NAMED_IN_THE_RECORD`).
    assert hows == {"DECLARED_BY_THE_SUCCESSION_BLOCK"}, hows
    assert {entry["candidate"] for entry in stored["record"]["trajectories"]} == {"PHASE2_AMENDMENT_8"}


def test_c6_a_record_that_does_not_declare_its_candidate_is_said_and_never_assumed():
    assert census.candidate_of({})["how"] == "NOT_DECLARED"
    assert census.candidate_of({})["candidate"] is None
    both = census.candidate_of({"a": "PHASE2_AMENDMENT_3", "b": "PHASE2_AMENDMENT_5"})
    assert both["how"] == "SEVERAL_NAMED" and both["candidate"] is None


# == d · LO QUE UNA REVISIÓN DE ESTE PAQUETE NO PODRÍA CONCLUIR, por trayectoria ==================================

def test_d1_every_trajectory_declares_what_a_review_of_it_could_not_conclude(stored):
    for entry in stored["record"]["trajectories"]:
        ids = [reason["id"] for reason in entry["cannot_conclude"]]
        assert ids, entry["trajectory_id"]
        assert "THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST" in ids, entry["trajectory_id"]
        assert "NO_AUTHORITY_OWNS_THESE_VALUES" in ids, entry["trajectory_id"]
        assert "NEITHER_ENGINE_IS_A_REFERENCE_STANDARD" in ids, entry["trajectory_id"]


def test_d2_an_observable_that_never_moves_is_named_as_a_non_conclusion(stored):
    named = {entry["trajectory_id"]: entry for entry in stored["record"]["trajectories"]}
    with_still = {identifier: entry["observables_that_never_move"] for identifier, entry in named.items()
                  if entry["observables_that_never_move"]}
    assert with_still, "if nothing ever held still, this guard would say nothing"
    for identifier, still in with_still.items():
        reasons = {reason["id"]: reason["text"] for reason in named[identifier]["cannot_conclude"]}
        assert "SOME_OBSERVABLES_NEVER_MOVE" in reasons, identifier
        for key in still:
            assert key in reasons["SOME_OBSERVABLES_NEVER_MOVE"], (identifier, key)


def test_d3_positive_control_a_trajectory_with_nothing_wrong_declares_none_of_those_reasons():
    clean = {"candidate": "SOME_CERTIFIED_CORE", "candidate_certification_at_lineage": "CERTIFIED",
             "ran_against_a_noncertified_core": False, "route": ["some_page.py"],
             "observables": {"never_moves": [], "empty": [], "not_reached": [], "same_course_as": None,
                             "shown_from_the_legacy_engine": []}}
    assert index.cannot_conclude(clean) == []


def test_d4_the_certification_status_is_read_from_the_lineage_and_not_assumed(stored):
    lineage = census.lineage()["by_name"]
    assert lineage["PHASE2_AMENDMENT_5"]["certification"] == "CERTIFIED"
    # Y aun así, el registro declara que la sesión de sombra se abrió con la compuerta del linaje rechazando el núcleo
    # ACTIVO de este árbol: las dos cosas son ciertas y la segunda es la que limita lo que se puede concluir.
    assert all(entry["ran_against_a_noncertified_core"] for entry in stored["record"]["trajectories"])


# == e · ni puntaje, ni ranking, ni tabla de posiciones ==========================================================

def test_e1_the_order_is_a_pure_function_of_names_and_not_of_any_number(descriptors):
    selected = _admitted(descriptors)
    first = index.order(selected)
    assert index.order(list(reversed(selected))) == first, "the order moved when the input was permuted"
    assert first == sorted(set(first), key=first.index) and len(first) == len(selected)


#: Las palabras de un puntaje. Se buscan en las CLAVES de todo lo que el paquete produce, y en los VALORES salvo en los
#: textos que el paquete declara de sí mismo, que las nombran para negarlas («no es un puntaje»). Es la misma disciplina de
#: los textos fijos del entorno docente: un texto aprobado se comprueba por igualdad, nunca se escanea.
_SCORE_WORDS = ("score", "ranking", "rank", "position", "leaderboard", "puntaje", "league", "ponder")
_DECLARED_TEXTS = ("statement", "what_it_is", "what_it_is_not", "limitations", "not_in_this_summary",
                   "what_a_review_decides", "what_the_registry_asks", "ordered_by", "text", "why",
                   "cannot_conclude", "quoted")


def _keys_and_values(value, key=None):
    """Cada clave y cada valor de texto, **sin bajar** por los textos declarados: ahí la palabra aparece para negarla."""
    if key in _DECLARED_TEXTS:
        return
    if isinstance(value, dict):
        for name, part in value.items():
            yield ("key", str(name))
            yield from _keys_and_values(part, name)
    elif isinstance(value, list):
        for part in value:
            yield from _keys_and_values(part, key)
    elif isinstance(value, str):
        yield ("value", value)


def test_e2_no_output_of_this_package_carries_a_score_a_rank_or_a_position(stored, loaded):
    summary = review.summarize(ROOT / "nowhere", "ref", loaded)
    for payload in (stored["record"], loaded["groups"], loaded["cannot_conclude"], summary):
        for kind, text in _keys_and_values(payload):
            for word in _SCORE_WORDS:
                assert word not in text.lower(), (kind, text[:120], word)
    assert summary["not_in_this_summary"] == "NO_SCORE_NO_RANKING_NO_LEAGUE_TABLE_AND_NO_CLINICAL_VALIDATION"
    assert "no es un puntaje" in stored["record"]["statement"], "the package says of itself that it is not a score"


# == f · agrupado por la decisión clínica que informa ============================================================

def test_f1_every_decision_the_bridge_names_exists_in_the_single_registry(stored):
    assert stored["record"]["bridge_problems"] == []
    classification = dr.clasificacion()
    for group in stored["record"]["package"]["groups"]:
        assert group["decision"] in classification, group["decision"]
        assert group["class"] == classification[group["decision"]]["clase"], group["decision"]


def test_f2_a_decision_no_trajectory_informs_is_declared_and_not_hidden(stored):
    empty = {group["decision"]: group for group in stored["record"]["package"]["groups"]
             if not group["trajectories"]}
    assert sorted(empty) == ["C-D17", "C-D19", "C-D23"], sorted(empty)
    for decision, group in empty.items():
        assert group["asks_for"], decision
        assert len(group["trajectories_that_do_not_carry_it"]) == 18, decision


def test_f3_the_registry_entries_that_ask_for_a_faculty_trajectory_review_are_measured(stored):
    asked = stored["record"]["decisions_that_ask_for_a_trajectory_review"]
    # 13 en la V1; 16 en el sucesor, por las tres filas que el registro único ganó después (`C-D25`, `C-D27`, `C-D34`).
    assert len(asked) == 16, [entry["entry"] for entry in asked]
    assert sum(1 for entry in asked if entry["in_the_bridge"]) == 5, asked
    assert "M-4" in [entry["entry"] for entry in asked]


def test_f4_the_groups_hold_only_trajectories_that_carry_what_the_decision_asks(stored):
    by_id = {entry["trajectory_id"]: entry for entry in stored["record"]["trajectories"]}
    for group in stored["record"]["package"]["groups"]:
        for identifier in group["trajectories"]:
            for feature in group["asks_for"]:
                assert feature in by_id[identifier]["features"], (group["decision"], identifier, feature)
        for identifier in group["trajectories_that_do_not_carry_it"]:
            assert any(feature not in by_id[identifier]["features"] for feature in group["asks_for"]) or not group["asks_for"]


# == g · la revisión reutiliza el entorno docente y es durable ====================================================

def test_g1_the_review_offers_exactly_the_admitted_trajectories(loaded):
    assert loaded["ok"], loaded["problems"]
    assert len(loaded["items"]) == len(loaded["order"]) == 18
    assert sorted(loaded["items"]) == sorted(loaded["order"])
    assert loaded["candidate"] == "PHASE2_AMENDMENT_8"


def test_g2_negative_control_a_source_set_whose_bytes_moved_offers_nothing(tmp_path, monkeypatch, loaded):
    """El paquete nombra sus conjuntos por bytes: si uno cambia, el paquete no se ofrece. Control negativo del vínculo."""
    copy = tmp_path / "revision"
    copy.mkdir()
    for path in census.REVISION.glob("*.json"):
        copy.joinpath(path.name).write_bytes(path.read_bytes())
    monkeypatch.setattr(census, "REVISION", copy)
    assert review.load()["ok"], "the positive control must pass with an untouched copy"
    # El conjunto que se estropea se DERIVA de los que el paquete nombra, en vez de escribirse por su nombre: antes se
    # tocaba `PHASE4_OPIOID_REVIEW_SET.json`, que desde el sucesor ya no es fuente del paquete, así que el control
    # negativo habría dejado de morder sin decirlo (`TD-2403`).
    fuentes = sorted(index.load()["record"]["package"]["sources"])
    assert fuentes, "el paquete tiene que nombrar al menos un conjunto de origen"
    target = copy / fuentes[0]
    body = json.loads(target.read_text(encoding="utf-8"))
    body["statement"] = str(body.get("statement", "")) + " "
    target.write_text(json.dumps(body, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    spoiled = review.load()
    assert not spoiled["ok"]
    assert any("bytes" in problem or "digest" in problem for problem in spoiled["problems"]), spoiled["problems"]


def test_g3_the_lock_is_irreversible_and_one_submission_writes_one_record(tmp_path, loaded):
    identifier = loaded["order"][0]
    log = review.PackageReviewLog(tmp_path, "ref-1", loaded["items"][identifier], set_digest=loaded["digest"],
                                  account={"role": "faculty"})
    for question in ftr.required_questions(loaded["items"][identifier]["shown"])[0]:
        assert log.answer(question["id"], question["choices"][0])["ok"]
    assert log.lock()["ok"]
    assert log.answer("Q1", ftr.FIRST_PASS[0]["choices"][1])["ok"] is False, "a locked first impression is editable"
    assert log.set_overall("ACCEPT_WITH_LIMITATION")["ok"]
    assert log.submit()["ok"]
    assert log.submit()["ok"] is False, "a second submission must be refused"
    records = list((tmp_path / review.RECORDS_SUBDIR).glob("*.json"))
    assert len(records) == 1
    body = json.loads(records[0].read_text(encoding="utf-8"))
    assert body["record_type"] == review.RECORD_TYPE
    assert body["linkage"]["stored_item_digest"] == loaded["items"][identifier]["stored_item_digest"]
    assert body["linkage"]["package_digest"] == loaded["digest"]
    assert body["overall"]["judgment"] == "ACCEPT_WITH_LIMITATION"
    assert body["comparator_shown"] is False, "this review shows no engine comparator at all"


def test_g4_the_sixth_question_is_asked_and_the_sealed_item_is_not_modified(loaded):
    for identifier, entry in loaded["items"].items():
        required = ftr.required_questions(entry["shown"])[1]
        assert required[-1] == "Q6" and len(required) == 6, (identifier, required)
        assert entry["stored_item_digest"] == ftr.item_digest(entry["stored"]), identifier
        assert entry["shown"]["extra_questions"] == ["Q6"]
        assert "extra_questions" not in entry["stored"], "the sealed item was modified"


def test_g5_the_review_reuses_the_published_environment_and_does_not_fork_it():
    """Lo que el mandato pide reutilizar: el registro, el bloqueo y el juicio vienen de los módulos ya publicados."""
    assert issubclass(review.PackageReviewLog, rr.ReReviewLog)
    assert issubclass(rr.ReReviewLog, ftr.ReviewLog)
    own = {name for name in vars(review.PackageReviewLog) if not name.startswith("__")}
    assert own == {"_stem", "_record", "SUBDIR_NAME", "RECORDS_NAME"}, own
    text = (PACKAGE / "review.py").read_text(encoding="utf-8")
    assert "faculty_trajectory_review" in text and "faculty_trajectory_rereview" in text


def test_g6_an_item_that_is_missing_a_field_is_reported_and_never_drawn(tmp_path, monkeypatch, loaded):
    copy = tmp_path / "revision"
    copy.mkdir()
    for path in census.REVISION.glob("*.json"):
        copy.joinpath(path.name).write_bytes(path.read_bytes())
    monkeypatch.setattr(census, "REVISION", copy)
    monkeypatch.setattr(review, "REQUIRED_FIELDS", review.REQUIRED_FIELDS + ("a_field_no_item_has",))
    spoiled = review.load()
    assert not spoiled["ok"]
    assert all("a_field_no_item_has" in problem for problem in spoiled["problems"]), spoiled["problems"]


# == h · la compuerta falla cerrado, condición por condición =====================================================

def test_h1_with_the_flag_absent_nothing_is_requested_and_nothing_is_loaded():
    decision = trajectory_package.decide({})
    assert decision == {"record_type": "TRAJECTORY_REVIEW_PACKAGE_MODE", "flag": trajectory_package.FLAG,
                        "requested": False, "enabled": False, "conditions": {}, "problems": [], "role": None,
                        "access": "NOT_REQUESTED", "configuration_complete": False}


def test_h2_the_complete_configuration_is_the_positive_control(store, loaded):
    decision = trajectory_package.decide(_complete(store), accounts=True, role="faculty", package=loaded)
    assert decision["enabled"] is True and decision["problems"] == []
    assert decision["access"] == "GRANTED" and decision["store_path"] == store


@pytest.mark.parametrize("condition,change", [
    ("process_flag", {trajectory_package.FLAG: "yes"}),
    ("no_authority_flag", {"MRS_PHASE3_AUTHORITY": "on"}),
    ("no_authority_flag", {"MRS_PHASE3_AUTHORITY_STORE": "/tmp"}),
    ("no_other_environment", {"MRS_FACULTY_DEVELOPMENT_REVIEW": "on"}),
    ("no_other_environment", {"MRS_CANDIDATE_LAB": "on"}),
    ("no_other_environment", {"MRS_PHASE3_GI_PILOT": "on"}),
    ("no_other_environment", {"MRS_CURRICULUM_CANDIDATE_REVIEW": "on"}),
    ("no_pilot", {"MRS_PILOT_RESIDENTS": "on"}),
    ("not_certification_preview", {"MRS_CORE_CERTIFICATION_PREVIEW": "on"}),
    ("store", {trajectory_package.STORE_FLAG: ""}),
])
def test_h3_each_condition_of_the_process_fails_closed_one_at_a_time(condition, change, store, loaded):
    decision = trajectory_package.decide({**_complete(store), **change}, accounts=True, role="faculty", package=loaded)
    assert decision["enabled"] is False and decision["access"] == "REFUSED"
    assert decision["conditions"][condition] is False
    assert [name for name, value in decision["conditions"].items() if not value] == [condition]


@pytest.mark.parametrize("kwargs,condition", [
    ({"accounts": False, "role": "faculty"}, "accounts"),
    ({"accounts": True, "role": "resident"}, "faculty_role"),
    ({"accounts": True, "role": None}, "faculty_role"),
    ({"accounts": True, "role": "faculty", "on_cloud": True}, "not_streamlit_cloud"),
    ({"accounts": True, "role": "faculty", "in_secrets": True}, "not_in_secrets"),
])
def test_h4_the_account_and_page_conditions_fail_closed_one_at_a_time(kwargs, condition, store, loaded):
    decision = trajectory_package.decide(_complete(store), package=loaded, **kwargs)
    assert decision["enabled"] is False
    assert [name for name, value in decision["conditions"].items() if not value] == [condition]


def test_h5_a_package_that_does_not_verify_closes_the_gate(store):
    decision = trajectory_package.decide(_complete(store), accounts=True, role="faculty",
                                         package={"ok": False, "problems": ["made up"]})
    assert decision["conditions"]["package"] is False and decision["enabled"] is False


@pytest.mark.parametrize("value,why", [
    ("relative/path", "absolute"), (str(ROOT / "inside"), "inside the repository"),
    ("/does/not/exist", "existing directory"),
])
def test_h6_the_store_must_be_absolute_existing_and_outside_the_repository(value, why):
    problem = trajectory_package._store_problem(value)
    assert problem and why in problem, problem


def test_h7_the_entry_point_in_the_app_is_one_guarded_block_and_nothing_else():
    """Con la bandera apagada no se importa nada y el texto visible no puede cambiar, **por estructura**."""
    tree = ast.parse((ROOT / "app.py").read_text(encoding="utf-8"))
    guarded = [node for node in ast.walk(tree) if isinstance(node, ast.If)
               and trajectory_package.FLAG in ast.dump(node.test)]
    assert len(guarded) == 1, "the package must be reached from exactly one guarded block"
    assert guarded[0].orelse == []
    mentions = [node for node in ast.walk(tree)
                if isinstance(node, (ast.Import, ast.ImportFrom)) and "trajectory_package" in ast.dump(node)]
    assert len(mentions) == 1 and mentions[0] in list(ast.walk(guarded[0]))


# == i · aislamiento: el paquete no alcanza el núcleo por ningún camino ===========================================

def test_i1_the_package_imports_neither_the_core_nor_any_declared_crossing():
    for path in sorted(PACKAGE.rglob("*.py")):
        imported = _imports(path)
        assert "clinical_core" not in imported, path.name
        assert "runtime_shadow" not in imported, path.name
        assert "runtime_authority" not in imported, path.name
        assert "clinical_physiology" not in imported, path.name
        assert not [name for name in imported if name.startswith("test_")], path.name


def test_i2_cutting_the_two_declared_crossings_still_leaves_the_core_out_of_reach():
    assert "trajectory_package" in _reachable(RUNTIME_ROOTS), "the package is not wired: this would be vacuous"
    assert "clinical_core" not in _reachable(RUNTIME_ROOTS, without={"runtime_shadow", "runtime_authority"})
    assert "clinical_core" in _reachable(RUNTIME_ROOTS, without={"runtime_shadow"}), "the control itself is broken"


def test_i3_positive_control_an_injected_import_is_caught_by_this_same_measurement(tmp_path):
    """Si la medición no mordiera, los dos controles de arriba no dirían nada. Se inyecta el import prohibido y muerde."""
    probe = tmp_path / "probe.py"
    probe.write_text("import clinical_core\n", encoding="utf-8")
    assert "clinical_core" in _imports(probe)


def test_i4_the_root_module_census_did_not_move():
    assert len([path for path in ROOT.glob("*.py") if not path.name.startswith("test_")]) == 370


def test_i5_the_production_gates_are_untouched():
    import perfusion_view
    import physiology_view
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert physiology_view.COMMON_VIEW_READERS == frozenset()
    assert perfusion_view.COMMON_VIEW_READERS == frozenset()
    assert physiology_view.UNROUTED_DOMAIN_READERS_REMAIN is True


def test_i6_nothing_of_this_work_generated_or_regenerated_a_trajectory(stored):
    """La promesa central: el paquete NOMBRA material almacenado y no lo vuelve a producir."""
    assert stored["record"]["what_it_is_not"]["physiology"] == "NO_TRAJECTORY_IS_GENERATED_OR_REGENERATED_HERE"
    text = "\n".join(path.read_text(encoding="utf-8") for path in sorted(PACKAGE.rglob("*.py")))
    for forbidden in ("family_engine", "order_pipeline", "advance", "simulate"):
        assert forbidden not in text, forbidden


# == j · el expediente: el documento y las deudas dicen lo que se midió ===========================================

DOC = (ROOT / "docs" / "PHASE10_TRAJECTORY_PACKAGE.md").read_text(encoding="utf-8")
DEBT = (ROOT / "docs" / "REGISTRO_DEUDA_TECNICA.md").read_text(encoding="utf-8")


def test_j1_the_document_carries_the_numbers_that_were_measured(stored):
    summary = stored["record"]["census"]["summary"]
    for number in (summary["files"], summary["trajectories_in_every_representation"], summary["trajectories_live"],
                   summary["with_a_route"], summary["without_a_route"], summary["with_provenance"],
                   summary["without_provenance"], summary["with_a_human_verdict"], summary["without_a_human_verdict"],
                   len(stored["record"]["admission"]["admitted"]), len(stored["record"]["admission"]["refused"])):
        assert re.search(rf"(?<![\d]){number}(?![\d])", DOC), number
    assert "370" in DOC and "56/56" in DOC
    for decision in (group["decision"] for group in stored["record"]["package"]["groups"]):
        assert decision in DOC, decision


def test_j2_the_document_says_what_a_review_could_not_conclude_and_what_the_package_is_not():
    for identifier in ("THE_LINEAGE_DOES_NOT_CERTIFY_THE_CORE_IT_RAN_AGAINST", "NO_AUTHORITY_OWNS_THESE_VALUES",
                       "NEITHER_ENGINE_IS_A_REFERENCE_STANDARD", "SOME_OBSERVABLES_NEVER_MOVE"):
        assert identifier in DOC, identifier
    assert "`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`" in DOC
    assert "ninguna persona docente ha abierto ninguna de las 18" in DOC
    assert "Un paquete honesto" in DOC


def test_j3_the_three_debts_are_registered_with_their_measurement():
    for debt in ("TD-770", "TD-771", "TD-772"):
        assert f"## {debt} · " in DEBT, debt
        section = DEBT[DEBT.index(f"## {debt} · "):]
        section = section[:section.index("\n## ")] if "\n## " in section else section
        assert "**Medido:**" in section and "**Decisión pendiente:**" in section, debt
        assert "2026-12-30" in section, debt
    header = DEBT[:DEBT.index("\n## ")]
    assert "`TD-770`" in header and "`TD-772`" in header and "P10-TP" in header


def test_h8_the_gate_carries_an_opaque_account_reference_and_never_the_account_itself():
    """La misma función del entorno docente publicado: ni el nombre ni el identificador llegan a un registro."""
    import trajectory_package.ui as package_ui
    source = (PACKAGE / "ui.py").read_text(encoding="utf-8")
    assert "ftr.reviewer_ref(user.get(\"id\"))" in source
    assert package_ui.DECISION_KEY and "account_context" not in source.split("def page")[1]
    reference = ftr.reviewer_ref("some-account-id")
    assert len(reference) == 12 and "some-account-id" not in reference
