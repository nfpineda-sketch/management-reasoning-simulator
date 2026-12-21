"""La herramienta de comparación controlada, comprobada en las dos direcciones.

Un diagnóstico que no distingue verde de rojo es peor que ninguno: diría «todas verdes» y mandaría a atribuir la
diferencia al entorno, que es justo lo que el encargo del 2026-12-21 prohíbe hacer sin demostrarlo. Por eso cada
aserción de aquí tiene su control negativo.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

RUTA = Path(__file__).resolve().parent / ".claude" / "skills" / "verificar-y-entregar" / "scripts" / "comparar_falla.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("comparar_bajo_prueba", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


C = _cargar()

# Un archivo con las cuatro suertes que una prueba puede correr, para que el lector las tenga que distinguir.
CUATRO = (
    "import pytest\n"
    "\n"
    "\n"
    "def test_verde():\n"
    "    assert True\n"
    "\n"
    "\n"
    "def test_roja():\n"
    "    assert False, 'a proposito'\n"
    "\n"
    "\n"
    "@pytest.fixture()\n"
    "def rota():\n"
    "    raise RuntimeError('a proposito')\n"
    "\n"
    "\n"
    "def test_con_error(rota):\n"
    "    assert True\n"
    "\n"
    "\n"
    "@pytest.mark.skip(reason='a proposito')\n"
    "def test_omitida():\n"
    "    assert True\n"
)


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    arbol = tmp_path / "repo"
    arbol.mkdir()
    (arbol / "test_cuatro.py").write_text(CUATRO, encoding="utf-8")
    (arbol / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=arbol, check=True)
    subprocess.run(["git", "add", "-A"], cwd=arbol, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base"], cwd=arbol,
                   check=True)
    return arbol


def _estados(repo: Path, salida: Path, ids: list, condiciones: list) -> dict:
    informe = C.comparar(repo, salida, ids, None, 120, 2, condiciones)
    return {f["condicion"]: f["estado"] for f in informe["condiciones"]}


# -- A. el lector distingue las cuatro suertes, que es lo único que hace útil al resto ------------------------------
# Medido el 2026-12-21: una excepción en el CUERPO de la prueba la escribe pytest como `failure`, no como `error`.
# El `error` es de recogida o de preparación, y por eso `test_con_error` usa una fixture rota y no un `raise`. La
# primera versión de esta prueba esperaba `ERROR` de un `raise` en el cuerpo y el equivocado era yo, no el lector.
@pytest.mark.parametrize("prueba,esperado", [("test_verde", "verde"), ("test_roja", "FALLA"),
                                             ("test_con_error", "ERROR"), ("test_omitida", "omitida")])
def test_a1_cada_suerte_se_lee_como_lo_que_es(repo, tmp_path, prueba, esperado):
    identificador = f"test_cuatro.py::{prueba}"
    estados = _estados(repo, tmp_path / "s", [identificador], ["archivo"])
    assert estados["archivo:test_cuatro.py"][identificador] == esperado, estados


def test_a2_una_prueba_que_no_existe_es_no_recogida_y_no_verde(repo, tmp_path):
    """El control que importa: lo que no corrió no puede leerse como aprobado."""
    identificador = "test_cuatro.py::test_que_no_existe"
    estados = _estados(repo, tmp_path / "s", [identificador], ["archivo"])
    assert estados["archivo:test_cuatro.py"][identificador] == "no_recogida", estados


# -- B. las condiciones se diferencian en una sola cosa, y el ejecutor ve lo mismo que pytest ----------------------
def test_b1_solo_y_archivo_coinciden_cuando_no_hay_interaccion(repo, tmp_path):
    ids = ["test_cuatro.py::test_verde", "test_cuatro.py::test_roja"]
    estados = _estados(repo, tmp_path / "s", ids, ["solo", "archivo"])
    assert estados["solo"] == estados["archivo:test_cuatro.py"], estados
    assert estados["solo"]["test_cuatro.py::test_roja"] == "FALLA"


def test_b2_el_ejecutor_ve_la_misma_falla_que_pytest(repo, tmp_path):
    ids = ["test_cuatro.py::test_roja"]
    estados = _estados(repo, tmp_path / "s", ids, ["solo", "ejecutor_1"])
    assert estados["solo"] == estados["ejecutor_1"] == {"test_cuatro.py::test_roja": "FALLA"}, estados


def test_b3_una_falla_que_solo_aparece_agrupada_se_ve_en_la_tabla(repo, tmp_path):
    """Aislamiento entre pruebas del mismo archivo, fabricado a propósito: sola pasa, con su vecina falla."""
    (repo / "test_sucia.py").write_text(
        "import os\n"
        "\n"
        "\n"
        "def test_ensucia():\n"
        "    os.environ['MRS_UNA_MARCA_DE_PRUEBA'] = '1'\n"
        "\n"
        "\n"
        "def test_victima():\n"
        "    assert 'MRS_UNA_MARCA_DE_PRUEBA' not in os.environ\n", encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "sucia"], cwd=repo,
                   check=True)
    victima = "test_sucia.py::test_victima"
    estados = _estados(repo, tmp_path / "s", [victima], ["solo", "archivo"])
    assert estados["solo"][victima] == "verde", estados
    assert estados["archivo:test_sucia.py"][victima] == "FALLA", estados


# -- C. la huella, que es lo que permite comparar dos corridas en vez de suponer --------------------------------
def test_c1_la_huella_fija_commit_vista_previa_dependencias_y_plataforma(repo):
    huella = C.huella_del_entorno(repo, "PHASE2_AMENDMENT_5")
    assert huella["commit"] == subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True,
                                              text=True).stdout.strip()
    assert huella["vista_previa"] == "PHASE2_AMENDMENT_5"
    assert huella["arbol_limpio"] is True
    assert len(huella["dependencias_digesto"]) == 64 and huella["dependencias_cuantas"] > 0
    assert huella["python"] == ".".join(str(n) for n in sys.version_info[:3])


def test_c2_la_huella_no_lleva_el_valor_de_ninguna_variable_de_entorno(repo, monkeypatch):
    monkeypatch.setenv("MRS_UN_SECRETO_DE_PRUEBA", "no-debe-aparecer")
    assert "no-debe-aparecer" not in json.dumps(C.huella_del_entorno(repo, None), ensure_ascii=False)


def test_c3_un_arbol_sucio_se_declara_sucio(repo):
    (repo / "test_cuatro.py").write_text(CUATRO + "\n\ndef test_de_mas():\n    assert True\n", encoding="utf-8")
    assert C.huella_del_entorno(repo, None)["arbol_limpio"] is False
