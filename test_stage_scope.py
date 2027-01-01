"""`TD-1050`: qué significa «esta etapa no tocó nada sellado», medido una vez y por regla, no por línea de base.

Varias etapas dejaron una guarda de la forma `git diff --name-only <base-de-la-etapa> -- clinical_core validation
docs/revision ... == []`. La intención es buena y la forma envejece sola, porque la línea de base queda atrás: desde
ella el árbol crece **con todo derecho** de tres maneras declaradas, ninguna de las cuales es «esta etapa editó algo
sellado»:

  * `clinical_core/` cambia cuando se abre una enmienda del núcleo común --la enmienda **ES** ese cambio--, y cada
    miembro del linaje declara sus propias fuentes (`OWN`), su tabla de reversión (`REVERSAL`) y su registro;
  * `docs/revision/` **sólo crece**: un registro sellado no se borra ni se reescribe, y una representación nueva es un
    registro **sucesor**. Añadir no es editar;
  * el índice de registros (`HISTORICAL_RECORD_INDEX.json`) recomputa su digesto cada vez que se sella uno, que es su
    trabajo, y junto a los registros viven documentos que no son registros sellados (un runbook, un paquete de
    regreso): el índice dice exactamente cuáles son registros, y es él quien lo decide, no una lista escrita a mano.

Así que la regla que esta capa aplica, y que no envejece con la etapa que **otra** línea abra, es:

  1. lo congelado de verdad --`validation/`, el lector, el motor, el banco, los baselines-- no cambia: `== []`;
  2. toda ruta de `clinical_core/` que cambió está **declarada por el linaje**;
  3. de `docs/revision/`, ningún registro **indexado** cambió de bytes y ninguno se borró.

`TD-764` (`ebab3313`, 2026-12-30) ya había resuelto (1) y (2) para `test_perfusion_grant`; lo que faltaba era (3), y
por eso volvió a ponerse roja un ciclo después. Aquí está la regla entera, en un sitio, con sus controles positivos.

El módulo lleva prefijo `test_`, así que no entra en el censo de módulos raíz de la aplicación, y no importa nada del
núcleo ni de la aplicación: sólo `git`, el linaje y el índice de registros.
"""
from __future__ import annotations

import pathlib
import subprocess
from typing import Sequence

ROOT = pathlib.Path(__file__).resolve().parent

#: Lo que ninguna etapa puede mover, pase lo que pase: si aparece aquí, es una falla.
FROZEN = ("validation", "family_parser.py", "active_order_context.py", "family_engine.py", "clinical_cases.py",
          "cognitive_generator.py", "development_trajectory.py")


def _changed(base: str, *paths: str, root: pathlib.Path | None = None) -> list:
    done = subprocess.run(["git", "diff", "--name-only", base, "--", *paths],
                          cwd=str(root or ROOT), capture_output=True, text=True, check=False)
    if done.returncode != 0:
        return []
    return [name for name in done.stdout.split() if name]


def _filtered(base: str, kind: str, *paths: str, root: pathlib.Path | None = None) -> list:
    """Lo cambiado de UNA clase: `A` añadido, `M` modificado, `D` borrado. Añadir no es editar, y la diferencia es
    justamente lo que un directorio que sólo crece necesita que se mida."""
    done = subprocess.run(["git", "diff", "--name-only", f"--diff-filter={kind}", base, "--", *paths],
                          cwd=str(root or ROOT), capture_output=True, text=True, check=False)
    if done.returncode != 0:
        return []
    return [name for name in done.stdout.split() if name]


# == 1b · el RANGO PROPIO de la etapa, que es la otra mitad y vivía copiada ========================================
#: `TD-2502` (cuarta vez: `TD-764`, `TD-891`, `TD-1050`). La regla de arriba responde por el árbol de HOY; la
#: afirmación «**esta** etapa no tocó X» responde por otra cosa, y sólo el rango `base..cabeza-de-la-etapa` la sostiene,
#: porque es inmutable: una vez integrada la línea, `base..árbol-de-hoy` contiene el trabajo de todas las demás. Las dos
#: piezas son necesarias y ninguna sustituye a la otra. La pieza del rango propio estaba **copiada** en tres arneses con
#: tres bases distintas, cada copia con su propio manejo de «ese commit no está en este clon»; aquí vive una vez.
def stage_range(base: str, head: str, *paths: str, root: pathlib.Path | None = None) -> dict:
    """Qué movió la etapa en su rango PROPIO. Nunca decide: dice qué se tocó y si el rango se pudo leer.

    `available` es `False` cuando este clon no tiene alguno de los dos commits --un clon superficial, un worktree de
    otra rama--, con el motivo en `why`. Quien llama decide qué hacer con eso; esta capa no introduce ningún `skip`.
    """
    done = subprocess.run(["git", "diff", "--name-only", base, head, "--", *paths],
                          cwd=str(root or ROOT), capture_output=True, text=True, check=False)
    if done.returncode != 0:
        return {"available": False, "why": f"{base}..{head} no se pudo leer en este clon: {done.stderr.strip()[:160]}",
                "base": base, "head": head, "touched": [], "forbidden_touched": []}
    return {"available": True, "why": "", "base": base, "head": head,
            "touched": sorted(name for name in done.stdout.split() if name), "forbidden_touched": []}


def _is_under(name: str, forbidden: str) -> bool:
    """Si `name` ES esa ruta o está DENTRO de ella. Un prefijo de texto haría que `app.py` tape a `app_two.py`."""
    clean = forbidden.rstrip("/")
    return name == clean or name.startswith(clean + "/")


def stage_range_touches(base: str, head: str, forbidden: Sequence[str], *, paths: Sequence[str] = (),
                        root: pathlib.Path | None = None) -> dict:
    """Las rutas PROHIBIDAS que el rango propio de la etapa tocó. `forbidden_touched == []` es la afirmación entera.

    La comparación es por ruta o por directorio contenedor, no por prefijo de texto: `app.py` no tapa a `app_two.py`.
    """
    found = stage_range(base, head, *paths, root=root)
    found["forbidden_touched"] = sorted(name for name in found["touched"]
                                        for part in forbidden if _is_under(name, part))
    return found


#: Los nombres con que el árbol declara «la cabeza propia de esta etapa». Es la firma de la forma del rango propio.
STAGE_HEAD_NAMES = ("STAGE_HEAD", "CABEZA_ETAPA")


def harnesses_that_measure_their_own_range(root: pathlib.Path | None = None) -> dict:
    """El censo de `TD-2502`: qué arneses afirman «esta etapa no tocó X» y si lo miden por la pieza compartida.

    Se mide por AST sobre los `test_*.py`, con dos señales y ninguna lista de archivos escrita a mano: que el módulo
    declare una **cabeza de etapa** (`STAGE_HEAD`, `CABEZA_ETAPA`), que es la firma de esta forma, o que llame a
    `git diff` con **dos revisiones literales** (y no con `"HEAD"`, que mide ediciones sin commitear y no envejece).
    Una quinta copia se vería aquí en vez de descubrirse al integrar, que es como se descubrieron las cuatro.
    """
    import ast
    here = root or ROOT
    shared, copied = [], []
    for path in sorted(here.glob("test_*.py")):
        if path.name == "test_stage_scope.py":
            continue
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=path.name)
        declares_head = any(
            isinstance(node, (ast.Assign, ast.AnnAssign))
            and any(target.id in STAGE_HEAD_NAMES
                    for target in ([node.target] if isinstance(node, ast.AnnAssign) else node.targets)
                    if isinstance(target, ast.Name))
            for node in tree.body)
        two_revisions = False
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.List)):
                continue
            if not ast.unparse(node.func).endswith("run"):
                continue
            parts = [ast.unparse(item) for item in node.args[0].elts]
            if parts[:2] != ["'git'", "'diff'"]:
                continue
            tail = parts[2:]                               # lo que viene tras `git diff`, hasta el separador `--`
            tail = tail[:tail.index("'--'")] if "'--'" in tail else tail
            literals = [part for part in tail if part.startswith("'") and not part.startswith("'-")]
            if len(literals) >= 2 and "'HEAD'" not in literals:
                two_revisions = True
        if not (declares_head or two_revisions):
            continue
        (shared if ("stage_range_touches" in source or "scope.stage_range" in source) else copied).append(path.name)
    return {"through_the_shared_piece": tuple(shared), "with_their_own_copy": tuple(copied)}


def declared_by_the_core_lineage() -> set:
    """Toda ruta que algún miembro del linaje declara: sus fuentes propias, su tabla de reversión y su registro.

    Misma forma que `test_perfusion_grant._declared_by_the_core_lineage` (`TD-764`); vive aquí para que las demás
    etapas no la copien. Falla cerrado: un linaje que no declara nada no es una línea de base.
    """
    import importlib

    import runtime_shadow as rs
    declared: set = set()
    for member in rs.CORE_LINEAGE:
        if member.record:
            declared.add(member.record)
        if member.reversal:
            stage = importlib.import_module(member.reversal)
            declared |= set(getattr(stage, "OWN", ())) | set(getattr(stage, "REVERSAL", {}))
    assert declared, "un linaje que no declara nada no es una línea de base: falla cerrado"
    return declared


def sealed_records() -> set:
    """Los registros que el índice declara sellados Y CERRADOS. Quien decide qué es un registro es el índice.

    Un registro de linaje vive abierto mientras su enmienda está candidata --`LINEAGE_RECORD_OPEN_UNTIL_CERTIFIED`,
    la clase que el propio índice le pone-- y por eso sus bytes pueden moverse con todo derecho: es lo que le pasa a
    `PHASE2_AMENDMENT_7.json`, cuyas `changed_sources` crecieron al abrirse la octava. Esos quedan fuera de la regla
    de «no reescribir», y los nombra `open_lineage_records()`. Todo lo demás, no.
    """
    import historical_records as hr
    entries = hr.load_index()["records"]
    found = {name for name, entry in entries.items()
             if dict(entry).get("class") != hr.LINEAGE_RECORD_OPEN}
    assert found, "un índice vacío no decide nada: falla cerrado"
    return found


def open_lineage_records() -> set:
    """Los registros que el índice declara abiertos hasta su certificación: sus bytes pueden moverse."""
    import historical_records as hr
    entries = hr.load_index()["records"]
    return {name for name, entry in entries.items()
            if dict(entry).get("class") == hr.LINEAGE_RECORD_OPEN}


def open_lineage_records_at(base: str, *, root: pathlib.Path | None = None) -> set:
    """Los mismos, pero leídos del índice **tal como estaba en `base`**.

    *[2027-01-01, `TD-2553`]* Sin esto la regla comparaba un diff que empieza en `base` con el índice de HOY, y ésa es
    una mezcla que falla en cuanto una etapa se certifica: al certificarse, su registro pasa de
    `LINEAGE_RECORD_OPEN_UNTIL_CERTIFIED` a `LINEAGE_RECORD` en el mismo cambio que escribe su bloque de
    certificación, así que al mirar el índice de hoy el registro ya no está abierto y sus bytes movidos se leen como
    una **reescritura**. Lo eran según el índice de hoy y no lo son según el de `base`, que es el que regía cuando se
    escribieron. Falla **abierto** a propósito en un solo sentido: si el índice de `base` no se puede leer, devuelve
    el conjunto vacío, con lo que nada queda exento y la regla se comporta como antes de esta reparación.
    """
    import json
    import subprocess

    import historical_records as hr
    done = subprocess.run(["git", "show", f"{base}:docs/revision/HISTORICAL_RECORD_INDEX.json"],
                          capture_output=True, text=True, cwd=str(root or ROOT))
    if done.returncode != 0:
        return set()
    try:
        entries = json.loads(done.stdout)["records"]
    except (ValueError, KeyError):
        return set()
    return {name for name, entry in entries.items()
            if dict(entry).get("class") == hr.LINEAGE_RECORD_OPEN}
def lineage_records() -> set:
    """Los registros que el índice declara miembros del linaje, abiertos o ya certificados."""
    import historical_records as hr
    entries = hr.load_index()["records"]
    return {name for name, entry in entries.items()
            if dict(entry).get("class") in (hr.LINEAGE_RECORD, hr.LINEAGE_RECORD_OPEN)}


def _json_at(revision: str, path: str, root: pathlib.Path | None = None):
    """El contenido JSON de un archivo en una revisión, o `None` si no se puede leer. No escribe nada."""
    import json
    done = subprocess.run(["git", "show", f"{revision}:{path}"],
                          cwd=str(root or ROOT), capture_output=True, text=True, check=False)
    if done.returncode != 0:
        return None
    try:
        return json.loads(done.stdout)
    except Exception:
        return None


def promotions_to_certified(base: str, names: Sequence[str], root: pathlib.Path | None = None,
                            members: set | None = None) -> list:
    """De los registros de linaje que se movieron desde `base`, los que SÓLO ganaron su certificación.

    *[`TD-2502`, 2027-01-01]* `sealed_records()` ya sabía que un registro de linaje **candidato** puede mover sus bytes
    con todo derecho, porque el índice lo declara `LINEAGE_RECORD_OPEN_UNTIL_CERTIFIED`. Le faltaba el momento en que
    deja de serlo: **la promoción misma**. Certificar una enmienda reescribe su registro --es donde vive el bloque
    `certification`-- y en cuanto el índice le quita la clase abierta, esa reescritura legítima empieza a leerse como
    «un registro sellado se reescribió». Le pasó a `PHASE2_AMENDMENT_8.json` el 2026-12-31 y puso roja una guarda de
    otra línea sin que nadie hubiera tocado nada sellado.

    No se declara: se **mide**. Un cambio cuenta como promoción sólo si el registro tiene las mismas claves de primer
    nivel antes y después, la única que difiere es `certification`, y su `status` va de `CANDIDATE` a `CERTIFIED`.
    Cualquier otra diferencia sigue siendo una reescritura y sigue siendo una falla.
    """
    members = lineage_records() if members is None else members
    out = []
    for name in names:
        if name.rsplit("/", 1)[-1] not in members:
            continue
        before, after = _json_at(base, name, root=root), _json_at("HEAD", name, root=root)
        if not (isinstance(before, dict) and isinstance(after, dict)) or set(before) != set(after):
            continue
        differ = [key for key in before if before[key] != after[key]]
        if differ != ["certification"]:
            continue
        if (str((before["certification"] or {}).get("status")) == "CANDIDATE"
                and str((after["certification"] or {}).get("status")) == "CERTIFIED"):
            out.append(name)
    return sorted(out)


def drift(base: str, *, extra_frozen: tuple = (), declared: set | None = None,
          records: set | None = None, root: pathlib.Path | None = None) -> dict:
    """Lo que se movió desde `base`, separado por la razón por la que se movió. Sólo lee; no escribe nada."""
    frozen_paths = tuple(FROZEN) + tuple(extra_frozen)
    declared = declared_by_the_core_lineage() if declared is None else declared
    records = sealed_records() if records is None else records
    assert declared and records, "ni el linaje ni el índice pueden estar vacíos: falla cerrado"
    core = _changed(base, "clinical_core", root=root)
    changed_revision = _filtered(base, "M", "docs/revision", root=root)
    gone = _filtered(base, "D", "docs/revision", root=root)
    added = _filtered(base, "A", "docs/revision", root=root)

    open_now = open_lineage_records()
    # *[2027-01-01, `TD-2553`]* Un registro que en `base` estaba ABIERTO hasta su certificación y hoy está cerrado no
    # fue reescrito: fue **cerrado al certificarse**, que es para lo que esa clase existe. Se separa en su propia
    # categoría, que no es una falla, y sólo cuenta como tal si hoy está efectivamente cerrado; si siguiera abierto
    # cae donde siempre, en `open_lineage_records_that_moved`.
    open_at_base = open_lineage_records_at(base, root=root)
    closed_by_certification = {name for name in changed_revision
                               if name.rsplit("/", 1)[-1] in open_at_base
                               and name.rsplit("/", 1)[-1] not in open_now}

    def is_record(name):
        return name.rsplit("/", 1)[-1] in records and name not in closed_by_certification

    promoted = promotions_to_certified(base, changed_revision, root=root)
    return {"frozen_that_moved": sorted(_changed(base, *frozen_paths, root=root)),
            "core_paths_the_lineage_does_not_declare": sorted(set(core) - set(declared)),
            "core_paths_the_lineage_declares": sorted(set(core) & set(declared)),
            "sealed_records_rewritten": sorted(name for name in changed_revision
                                               if is_record(name) and name not in promoted),
            "lineage_records_promoted_to_certified": promoted,
            "sealed_records_deleted": sorted(gone),
            "sealed_records_added": sorted(name for name in added if is_record(name)),
            "lineage_records_closed_by_certification": sorted(closed_by_certification),
            "open_lineage_records_that_moved": sorted(name for name in changed_revision
                                                      if name.rsplit("/", 1)[-1] in open_now),
            "revision_paths_that_are_not_sealed_records": sorted(
                name for name in changed_revision
                if not is_record(name) and name.rsplit("/", 1)[-1] not in open_now
                and name not in closed_by_certification)}


def problems(base: str, **kwargs) -> list:
    """Las tres clases que SÍ son una falla, juntas y nombradas. Vacío es «esta etapa no tocó nada sellado»."""
    found = drift(base, **kwargs)
    return sorted(found["frozen_that_moved"] + found["core_paths_the_lineage_does_not_declare"]
                  + found["sealed_records_rewritten"] + found["sealed_records_deleted"])


# -- los controles, sobre el árbol real y sin tocarlo -----------------------------------------------------------
#: La base de la etapa de la autoridad de perfusión (P10-01/02), que es la más antigua de las que usan esta regla.
_A_REAL_BASE = "2d8292ca7e4887fbf602703f6639f6f53baf7353"


def test_a1_sobre_el_arbol_de_hoy_la_regla_no_senala_nada_y_si_ve_crecer_el_arbol():
    found = drift(_A_REAL_BASE)
    assert problems(_A_REAL_BASE) == [], found
    assert found["core_paths_the_lineage_declares"], "si el núcleo no hubiera crecido, el control no mide nada"
    assert found["sealed_records_added"], "si no se hubiera sellado ningún registro, el control no mide nada"


def test_a2_control_positivo_una_fuente_del_nucleo_que_el_linaje_no_declare_se_senala():
    """Sin tocar el árbol: se le quita al conjunto declarado una ruta que SÍ cambió y la regla tiene que nombrarla."""
    declared = declared_by_the_core_lineage()
    moved = drift(_A_REAL_BASE)["core_paths_the_lineage_declares"]
    assert moved, "sin rutas del núcleo movidas el control no mide nada"
    intruder = moved[0]
    assert problems(_A_REAL_BASE, declared=declared - {intruder}) == [intruder]


def test_a3_control_positivo_un_registro_sellado_reescrito_se_senala():
    """Igual, por el otro lado: si el índice declarara registro a un archivo de `docs/revision/` que SÍ cambió de
    bytes, la regla lo nombraría. Es la diferencia entre «añadir», que es lo que el directorio hace, y «reescribir»."""
    not_records = drift(_A_REAL_BASE)["revision_paths_that_are_not_sealed_records"]
    assert not_records, "sin archivos no-registro movidos el control no mide nada"
    name = not_records[0].rsplit("/", 1)[-1]
    assert problems(_A_REAL_BASE, records=sealed_records() | {name}) == [not_records[0]]


def test_a3b_cerrar_un_registro_de_linaje_al_certificarlo_no_es_reescribirlo_y_el_control_muerde():
    """*[2027-01-01, `TD-2553`]* El control de la exención nueva, en sus tres direcciones y sobre el árbol real.

    Qué exime: un registro que en `base` el índice declaraba ABIERTO hasta su certificación y que hoy está cerrado.
    Eso es lo que pasa al certificarse una enmienda, y el índice tiene esa clase justamente para permitirlo.

    Qué NO exime, que es lo que el control demuestra: (1) un registro que en `base` ya estaba cerrado sigue contando
    como reescrito --se mide quitando el archivo del conjunto abierto en `base`, que es exactamente el caso de
    «estaba cerrado»--; (2) un registro que sigue abierto hoy no entra en esta categoría, sino en la de siempre; y
    (3) si el índice de `base` no se puede leer, la exención no exime nada.
    """
    import pytest
    base = _A_REAL_BASE
    found = drift(base)
    cerrados = found["lineage_records_closed_by_certification"]
    if not cerrados:
        pytest.skip("en este rango no se certificó ninguna enmienda: no hay nada que eximir")
    assert problems(base) == [], found
    # (1) si ese archivo NO hubiera estado abierto en `base`, sería una reescritura y la regla lo nombraría.
    nombre = cerrados[0].rsplit("/", 1)[-1]
    sin_la_apertura = open_lineage_records_at(base) - {nombre}
    import unittest.mock as mock
    with mock.patch(f"{__name__}.open_lineage_records_at", lambda *a, **k: sin_la_apertura):
        vuelto = drift(base)
        assert cerrados[0] in vuelto["sealed_records_rewritten"], vuelto
        assert cerrados[0] in problems(base)
        assert vuelto["lineage_records_closed_by_certification"] == []
    # (2) un registro que sigue ABIERTO hoy no cae aquí: cae donde siempre, y eso no es una falla.
    for name in found["open_lineage_records_that_moved"]:
        assert name not in cerrados
    # (3) con el índice de `base` ilegible la exención no exime: la regla vuelve a lo de antes de la reparación.
    with mock.patch(f"{__name__}.open_lineage_records_at", lambda *a, **k: set()):
        crudo = drift(base)
        assert crudo["lineage_records_closed_by_certification"] == []
        assert cerrados[0] in crudo["sealed_records_rewritten"]


def test_a4_la_regla_falla_cerrado_si_el_linaje_o_el_indice_estuvieran_vacios():
    import pytest
    with pytest.raises(AssertionError):
        drift(_A_REAL_BASE, declared=set())
    with pytest.raises(AssertionError):
        drift(_A_REAL_BASE, records=set())

# == 2 · «nadie fabricó un candidato V2 de este escenario» =========================================================

# -- los controles del rango propio (`TD-2502`) -----------------------------------------------------------------
def _a_repo_with_a_stage(folder: pathlib.Path, forbidden_in_the_stage: bool) -> tuple:
    """Un repositorio de prueba con una base, una cabeza de etapa y, después, el trabajo de OTRA línea.

    Es el escenario entero de esta deuda en miniatura: la otra línea toca la ruta prohibida **con todo derecho**, así
    que un diff contra el árbol de hoy la señalaría como si fuera de esta etapa, y el rango propio no.
    """
    def git(*args):
        return subprocess.run(["git", *args], cwd=str(folder), capture_output=True, text=True, check=True)

    git("init", "-q")
    git("config", "user.email", "x@example.invalid")
    git("config", "user.name", "x")
    (folder / "libre.py").write_text("base\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "base")
    base = git("rev-parse", "HEAD").stdout.strip()
    (folder / ("prohibida.py" if forbidden_in_the_stage else "otra.py")).write_text("etapa\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "la etapa")
    head = git("rev-parse", "HEAD").stdout.strip()
    (folder / "prohibida.py").write_text("otra linea\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "otra linea, con todo derecho")
    return base, head


def _a_repo_with_a_record(folder: pathlib.Path, after: dict) -> str:
    """Un repositorio de prueba con un registro de linaje candidato y, en la cabeza, el contenido `after`."""
    import json

    def git(*args):
        return subprocess.run(["git", *args], cwd=str(folder), capture_output=True, text=True, check=True)

    git("init", "-q")
    git("config", "user.email", "x@example.invalid")
    git("config", "user.name", "x")
    target = folder / "docs" / "revision"
    target.mkdir(parents=True)
    before = {"amendment": "X", "certification": {"status": "CANDIDATE", "certified_on": None}}
    (target / "UN_MIEMBRO.json").write_text(json.dumps(before, indent=2) + "\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "candidata")
    base = git("rev-parse", "HEAD").stdout.strip()
    (target / "UN_MIEMBRO.json").write_text(json.dumps(after, indent=2) + "\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "despues")
    return base


#: Una base POSTERIOR a la apertura de la octava enmienda y ANTERIOR a su certificación: desde `_A_REAL_BASE` el
#: registro de la octava figura como **añadido**, no como modificado, así que desde ahí la promoción no se ve.
_A_BASE_BEFORE_THE_PROMOTION = "d20bc296"


def test_a5b_la_promocion_de_una_enmienda_no_es_reescribir_un_registro_sellado():
    """*[`TD-2502`]* Medido sobre el árbol real: hoy hay **una** promoción y ninguna reescritura."""
    found = drift(_A_BASE_BEFORE_THE_PROMOTION)
    assert problems(_A_BASE_BEFORE_THE_PROMOTION) == [], found
    assert found["lineage_records_promoted_to_certified"] == ["docs/revision/PHASE2_AMENDMENT_8.json"], found
    assert found["sealed_records_rewritten"] == [], found
    assert "PHASE2_AMENDMENT_8.json" in lineage_records() and "PHASE2_AMENDMENT_8.json" in sealed_records()


def test_a5c_control_cualquier_otra_diferencia_del_registro_sigue_siendo_una_reescritura():
    """La excepción se mide y muerde en las dos direcciones: sólo el bloque de certificación, y sólo ese salto."""
    import tempfile
    caso = "docs/revision/UN_MIEMBRO.json"
    miembros = {"UN_MIEMBRO.json"}
    # (1) la promoción pura: se reconoce
    with tempfile.TemporaryDirectory() as carpeta:
        folder = pathlib.Path(carpeta)
        base = _a_repo_with_a_record(folder, {"amendment": "X", "certification": {"status": "CERTIFIED",
                                                                                  "certified_on": "2027-01-01"}})
        assert promotions_to_certified(base, [caso], root=folder, members=miembros) == [caso]
    # (2) la promoción MÁS otra cosa: no se reconoce, y sigue siendo una reescritura
    with tempfile.TemporaryDirectory() as carpeta:
        folder = pathlib.Path(carpeta)
        base = _a_repo_with_a_record(folder, {"amendment": "OTRA COSA",
                                              "certification": {"status": "CERTIFIED", "certified_on": "2027-01-01"}})
        assert promotions_to_certified(base, [caso], root=folder, members=miembros) == []
    # (3) un salto de estado que no es la promoción: tampoco
    with tempfile.TemporaryDirectory() as carpeta:
        folder = pathlib.Path(carpeta)
        base = _a_repo_with_a_record(folder, {"amendment": "X", "certification": {"status": "WITHDRAWN",
                                                                                  "certified_on": None}})
        assert promotions_to_certified(base, [caso], root=folder, members=miembros) == []
    # (4) y un registro que el índice no declara miembro del linaje nunca entra por esta puerta
    with tempfile.TemporaryDirectory() as carpeta:
        folder = pathlib.Path(carpeta)
        base = _a_repo_with_a_record(folder, {"amendment": "X", "certification": {"status": "CERTIFIED",
                                                                                  "certified_on": "2027-01-01"}})
        assert promotions_to_certified(base, [caso], root=folder, members=set()) == []


def test_a6_el_rango_propio_muerde_en_las_dos_direcciones_y_no_confunde_lo_ajeno_con_lo_propio():
    """*[`TD-2502`]* El control que la forma copiada nunca tuvo: que la pieza señale y que no señale."""
    import tempfile
    with tempfile.TemporaryDirectory() as carpeta:
        folder = pathlib.Path(carpeta)
        base, head = _a_repo_with_a_stage(folder, forbidden_in_the_stage=True)
        culpable = stage_range_touches(base, head, ("prohibida.py",), root=folder)
        assert culpable["available"] is True and culpable["forbidden_touched"] == ["prohibida.py"], culpable
    with tempfile.TemporaryDirectory() as carpeta:
        folder = pathlib.Path(carpeta)
        base, head = _a_repo_with_a_stage(folder, forbidden_in_the_stage=False)
        limpio = stage_range_touches(base, head, ("prohibida.py",), root=folder)
        assert limpio["touched"] == ["otra.py"] and limpio["forbidden_touched"] == [], limpio
        # y la mitad que envejece: contra el árbol de HOY la misma afirmación señalaría el trabajo ajeno
        hoy = stage_range_touches(base, "HEAD", ("prohibida.py",), root=folder)
        assert hoy["forbidden_touched"] == ["prohibida.py"], hoy


def test_a7_la_comparacion_es_por_ruta_o_directorio_y_no_por_prefijo_de_texto():
    """`app.py` no puede tapar a `app_two.py`, que es lo que hacía `str.startswith` sobre la tupla entera."""
    assert _is_under("app.py", "app.py") and _is_under("clinical_core/state.py", "clinical_core/")
    assert _is_under("clinical_core/state.py", "clinical_core")
    assert not _is_under("app_two.py", "app.py")
    assert not _is_under("clinical_core_notes.md", "clinical_core/")


def test_a8_un_rango_que_este_clon_no_tiene_se_declara_y_no_revienta():
    """Falla abierto **diciendo por qué**, que es lo que cada copia resolvía a su manera."""
    found = stage_range("0" * 40, "1" * 40)
    assert found["available"] is False and found["touched"] == []
    assert "no se pudo leer" in found["why"]


def test_a9_el_censo_ve_quien_mide_su_rango_propio_y_por_donde_lo_mide():
    """*[`TD-2502`, cuarta vez: `TD-764`, `TD-891`, `TD-1050`]* La pieza vive una vez y el censo lo comprueba."""
    found = harnesses_that_measure_their_own_range()
    assert found["with_their_own_copy"] == (), found
    assert set(found["through_the_shared_piece"]) == {
        "test_laboratory_write_site.py", "test_phase10_bleeding_kinetics.py",
        "test_transitional_retirement.py"}, found


def v2_records_that_are_a_candidate_of(scenario: str, revision=None) -> list:
    """Los registros sellados con `V2` en el nombre que SÍ serían un candidato de ese escenario.

    *[`TD-1050`, 2026-12-31: dos arneses escribían esto como `not list(REVISION.glob("*V2*"))`, es decir «que no
    exista ningún registro sellado con V2 en el nombre». Lo que querían decir es más estrecho y es lo que importa:
    que **nadie fabricó un candidato V2 de FR-G**, el escenario que su revisión dejó abierto. La forma de antes
    envejece con el primer registro de otra línea que lleve «V2» por otra razón --hoy
    `PHASE13_HUMAN_REVIEW_PACKAGE_V2.json`, que es la **segunda versión de un paquete de revisión humana** y nombra
    FR-G sólo como una de las trayectorias que ese paquete lista--. Se mide por lo que el registro **dice ser**: su
    nombre no junta el escenario con la versión, y su propio `record_type` no se declara candidato de nada. Si
    alguien sella de verdad un candidato V2 del escenario, con cualquiera de las dos formas, esto lo nombra.]*
    """
    import json
    from pathlib import Path
    revision = Path(revision) if revision is not None else Path(__file__).resolve().parent / "docs" / "revision"
    corto = scenario.replace("-", "").replace("_", "").upper()
    culpables = []
    for path in sorted(revision.glob("*V2*")):
        nombre = path.name.replace("-", "").replace("_", "").upper()
        try:
            tipo = str(json.loads(path.read_text(encoding="utf-8")).get("record_type") or "")
        except Exception:
            tipo = ""
        declarado = tipo.replace("-", "").replace("_", "").upper()
        if corto in nombre or (corto in declarado and "CANDIDATE" in declarado):
            culpables.append(path.name)
    return culpables


def test_a5_la_regla_del_candidato_v2_no_senala_nada_hoy_y_senala_las_dos_formas():
    """*[`TD-2500`, 2026-12-31]* El control que faltaba: esta regla se escribió el 2026-12-31 y **nadie la usaba**,
    así que nada medía si muerde. Sobre el árbol real no señala ninguno de los registros que hoy llevan «V2» en el
    nombre por otra razón, y sobre un directorio de prueba señala las dos formas de fabricar un candidato: el nombre
    y el `record_type` declarado."""
    import json
    import tempfile
    assert sorted(path.name for path in (ROOT / "docs" / "revision").glob("*V2*")), (
        "sin ningún registro con «V2» en el nombre el control no mide nada")
    assert v2_records_that_are_a_candidate_of("FR-G") == []
    with tempfile.TemporaryDirectory() as carpeta:
        prueba = pathlib.Path(carpeta)
        (prueba / "UN_PAQUETE_AJENO_V2.json").write_text(json.dumps({"record_type": "UN_PAQUETE_AJENO"}),
                                                         encoding="utf-8")
        assert v2_records_that_are_a_candidate_of("FR-G", prueba) == []
        (prueba / "FR_G_V2_CANDIDATE.json").write_text(json.dumps({"record_type": "X"}), encoding="utf-8")
        (prueba / "OTRO_V2.json").write_text(json.dumps({"record_type": "FR_G_V2_CANDIDATE"}), encoding="utf-8")
        assert v2_records_that_are_a_candidate_of("FR-G", prueba) == ["FR_G_V2_CANDIDATE.json", "OTRO_V2.json"]

# == 3 · «las fuentes del núcleo son las de mi etapa más lo que el linaje declara» =================================

def sources_added_since(version_id: str) -> tuple:
    """Las fuentes que el linaje declara añadidas por los miembros **posteriores** a ése, en orden.

    *[`TD-1050`, 2026-12-31: varios arneses fijan «el núcleo tiene N fuentes» para decir que su etapa no lo editó.
    Ese número sube con cada enmienda que otra línea abre, y entonces el arnés queda rojo por un crecimiento que su
    propia etapa no causó. La forma que no envejece: la cifra de la etapa **más** lo que el linaje declara haber
    añadido desde entonces (`amended.added_sources` de cada miembro posterior). Así una fuente nueva que nadie
    declara sigue poniendo la prueba roja, que es lo que esas secciones protegen de verdad.]*
    """
    import json
    from pathlib import Path
    import runtime_shadow as rs
    raiz = Path(__file__).resolve().parent
    ids = [member.version_id for member in rs.CORE_LINEAGE]
    assert version_id in ids, f"{version_id} no es un miembro del linaje: {ids}"
    salida = []
    for member in rs.CORE_LINEAGE[ids.index(version_id) + 1:]:
        datos = json.loads((raiz / member.record).read_text(encoding="utf-8"))
        salida.extend((datos.get("amended") or {}).get("added_sources") or ())
    return tuple(salida)
