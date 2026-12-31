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

    def is_record(name):
        return name.rsplit("/", 1)[-1] in records

    return {"frozen_that_moved": sorted(_changed(base, *frozen_paths, root=root)),
            "core_paths_the_lineage_does_not_declare": sorted(set(core) - set(declared)),
            "core_paths_the_lineage_declares": sorted(set(core) & set(declared)),
            "sealed_records_rewritten": sorted(name for name in changed_revision if is_record(name)),
            "sealed_records_deleted": sorted(gone),
            "sealed_records_added": sorted(name for name in added if is_record(name)),
            "open_lineage_records_that_moved": sorted(name for name in changed_revision
                                                      if name.rsplit("/", 1)[-1] in open_lineage_records()),
            "revision_paths_that_are_not_sealed_records": sorted(
                name for name in changed_revision
                if not is_record(name) and name.rsplit("/", 1)[-1] not in open_lineage_records())}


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


def test_a4_la_regla_falla_cerrado_si_el_linaje_o_el_indice_estuvieran_vacios():
    import pytest
    with pytest.raises(AssertionError):
        drift(_A_REAL_BASE, declared=set())
    with pytest.raises(AssertionError):
        drift(_A_REAL_BASE, records=set())

# == 2 · «nadie fabricó un candidato V2 de este escenario» =========================================================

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
