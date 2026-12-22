"""Las pruebas de la comprobación de identificadores. Cada aserción con su control: un patrón que no ve lo que dice
ver no protege nada, y es exactamente el defecto que esta capa viene a cerrar."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "test_decision_file_ids_analysis.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("ids_bajo_prueba", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


I = _cargar()


# -- A. lo que hay hoy ----------------------------------------------------------------------------------------------
def test_a1_ningun_identificador_repetido_en_el_decision_file():
    d = I.informe()["decision_file"]
    assert d["repetidas"] == [], f"dos ciclos tomaron el mismo identificador: {d['repetidas']}"
    assert d["filas"] == d["distintas"]


def test_a2_ningun_identificador_repetido_en_el_registro_de_deuda():
    d = I.informe()["registro_de_deuda"]
    assert d["repetidas"] == [], f"dos ciclos tomaron el mismo número de deuda: {d['repetidas']}"
    assert d["entradas"] == d["distintas"]


def test_a3_las_cifras_no_son_vacias():
    """Si el patrón dejara de encontrar filas, las dos de arriba pasarían sin medir nada."""
    informe = I.informe()
    assert informe["decision_file"]["filas"] > 700
    assert informe["registro_de_deuda"]["entradas"] > 100
    assert informe["decision_file"]["prefijos"] > 30


# -- B. el patrón ve LO QUE DICE VER --------------------------------------------------------------------------------
@pytest.mark.parametrize("fila", [
    "| FD-PRUEBA-01 | texto |",
    "| `FD-PRUEBA-01` | texto |",
    "| **FD-PRUEBA-01** | texto |",          # el adorno que la comprobación anterior NO veía
    "| **`FD-PRUEBA-01`** | texto |",
    "| `**FD-PRUEBA-01**` | texto |",
    "|  **FD-PRUEBA-01**  | texto |",
])
def test_b1_el_patron_encuentra_el_identificador_lleve_el_adorno_que_lleve(fila):
    """El 2026-12-22 la comprobación a mano era ciega a 127 filas en negrita de 819. El veredicto era correcto y la
    cifra que lo acompañaba, no: una comprobación tiene que ver todo el archivo para que su número signifique algo."""
    assert I.FILA.findall(fila) == ["FD-PRUEBA-01"], fila


def test_b2_control_la_negrita_esta_de_verdad_en_el_archivo():
    """Para que `test_b1` no sea una prueba sobre un caso que no existe: el archivo real lleva filas en negrita."""
    texto = I.COLA.read_text(encoding="utf-8")
    assert "| **FD-" in texto, "si ninguna fila llevara negrita, el caso de `test_b1` sería hipotético"
    en_negrita = [l for l in texto.splitlines() if l.startswith("| **FD-")]
    assert len(en_negrita) > 50, len(en_negrita)


def test_b3_el_patron_no_confunde_una_mencion_en_el_texto_con_una_fila():
    """Una fila es la PRIMERA columna. Citar `FD-ADAPT-01` en la prosa de otra fila no la duplica."""
    assert I.FILA.findall("| FD-OTRA-02 | continúa FD-ADAPT-01 y FD-ADAPT-02 |") == ["FD-OTRA-02"]
    assert I.FILA.findall("Texto suelto que nombra FD-ADAPT-01 sin ser una fila.") == []


# -- C. el control negativo: un duplicado de verdad se detecta --------------------------------------------------------
def test_c1_un_identificador_repetido_se_detecta(tmp_path, monkeypatch):
    falso = tmp_path / "cola.md"
    falso.write_text("| FD-X-01 | a |\n| **FD-X-01** | b |\n| FD-X-02 | c |\n", encoding="utf-8")
    monkeypatch.setattr(I, "COLA", falso)
    d = I.informe()["decision_file"]
    assert d["repetidas"] == ["FD-X-01"], d
    assert d["filas"] == 3 and d["distintas"] == 2


def test_c2_una_deuda_repetida_se_detecta(tmp_path, monkeypatch):
    falso = tmp_path / "deuda.md"
    falso.write_text("## TD-900 · una\n\n### TD-900 · otra\n\n## TD-901 · tercera\n", encoding="utf-8")
    monkeypatch.setattr(I, "DEUDA", falso)
    d = I.informe()["registro_de_deuda"]
    assert d["repetidas"] == ["TD-900"], d
    assert d["niveles_de_encabezado"] == {"##": 2, "###": 1}


# -- D. lo que esta capa NO hace ---------------------------------------------------------------------------------------
def test_d1_los_dos_niveles_de_encabezado_se_informan_y_no_se_corrigen():
    """El registro usa `##` y `###`, y eso es forma, no identidad: se cuenta y se deja como está."""
    d = I.informe()["registro_de_deuda"]
    assert set(d["niveles_de_encabezado"]) <= {"##", "###"}
    assert sum(d["niveles_de_encabezado"].values()) == d["entradas"]
    assert "se INFORMA y no se corrige" in I.informe()["significa"]


def test_d2_solo_lee():
    """Ni escribe, ni importa `clinical_core`, ni llama a ninguna IA."""
    fuente = RUTA.read_text(encoding="utf-8")
    for prohibido in ("write_text", "open(", "clinical_core", "anthropic", "openai", "requests", "subprocess"):
        assert prohibido not in fuente, prohibido
    assert "read_text" in fuente
