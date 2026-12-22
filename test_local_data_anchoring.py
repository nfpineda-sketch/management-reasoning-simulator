"""TD-430 · Que ninguna prueba vuelva a anclarse a `local-data/` en silencio.

El defecto medido: cinco regresiones del informe sólo pasaban en una máquina que tuviera
`local-data/demo_2026-09-22/management_trace_payload.json`, que es un encuentro real y por metodología no se
commitea. En un checkout limpio degradaban al payload sintético y fallaban con listas vacías; en la máquina con los
datos, pasaban. Una prueba así **se ve verde en todas partes y no protege nada en ninguna**, y la primera
certificación integral en el entorno de referencia fue la primera corrida que las ejercitó sin los datos.

Lo que esta guarda añade es lo que faltaba: que un módulo de pruebas **nuevo** no pueda nombrar esa carpeta sin
declararlo. No prohíbe leerla —hay tres módulos que usan la ruta como cadena y eso es legítimo—: prohíbe hacerlo
**en silencio**.

Dos barreras, y cada una protege sola:

  1. el censo de módulos de prueba que nombran la carpeta es exactamente el declarado, con su motivo;
  2. el único que depende de su CONTENIDO tiene que traer su reemplazo sintético, nombrado aquí, y la carpeta no
     puede existir en un checkout limpio.

No lee ningún dato real: mira el texto de los módulos y el estado del `.gitignore`.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
CARPETA = "local-data"

#: Los módulos de prueba que pueden nombrar la carpeta, y por qué. La clave es el nombre del archivo; el valor dice
#: si depende de su CONTENIDO. Añadir uno aquí es declararlo; no añadirlo es lo que esta guarda impide.
DECLARADOS = {
    # Lee el encuentro guardado cuando existe y, cuando no, cae a un payload sintético que construye aquí mismo.
    # Es el único que depende del contenido, y por eso es el único que necesita el reemplazo.
    "test_report_contract.py": "CONTENIDO, con reemplazo sintético",
    # Los tres siguientes usan la ruta como CADENA, en aserciones sobre lo que se ignora o se rechaza: sus pruebas
    # pasan igual con la carpeta ausente (medido: 38 pruebas).
    "test_batch_credentials.py": "sólo la cadena",
    "test_validation_readiness.py": "sólo la cadena",
    "test_validation_corpus.py": "sólo la cadena",
}

#: El reemplazo que el módulo del contenido tiene que traer, por nombre. Si alguien quita la caída al sintético, la
#: segunda barrera lo dice aunque el censo siga cuadrando.
REEMPLAZO_SINTETICO = ("synthetic_payload", "is_synthetic")


def _modulos_de_prueba():
    return sorted(p for p in RAIZ.glob("test_*.py") if p.name != Path(__file__).name)


def _nombran_la_carpeta():
    return sorted(p.name for p in _modulos_de_prueba() if CARPETA in p.read_text(encoding="utf-8"))


# -- barrera 1: el censo ------------------------------------------------------------------------------------------
def test_a1_el_censo_de_modulos_que_nombran_la_carpeta_es_el_declarado():
    """Un módulo de prueba nuevo que nombre `local-data/` pone esta prueba en rojo hasta que se declare aquí."""
    censo = _nombran_la_carpeta()
    sin_declarar = sorted(set(censo) - set(DECLARADOS))
    declarados_que_ya_no_la_nombran = sorted(set(DECLARADOS) - set(censo))
    assert not sin_declarar, (
        "estos módulos de prueba nombran local-data/ y no están declarados: " + ", ".join(sin_declarar)
        + ". Declararlos aquí con su motivo, y comprobar que pasan con la carpeta AUSENTE antes de hacerlo.")
    assert not declarados_que_ya_no_la_nombran, (
        "estos están declarados y ya no la nombran; quitarlos de DECLARADOS: "
        + ", ".join(declarados_que_ya_no_la_nombran))


def test_a2_solo_uno_depende_del_contenido():
    """La forma cara es depender del contenido. Que siga siendo UNO es parte de lo que se protege."""
    del_contenido = sorted(n for n, motivo in DECLARADOS.items() if motivo.startswith("CONTENIDO"))
    assert del_contenido == ["test_report_contract.py"], del_contenido


# -- barrera 2: el reemplazo sintético ------------------------------------------------------------------------
def test_b1_el_modulo_del_contenido_trae_su_reemplazo_sintetico():
    """Quitar la caída al sintético deja la prueba verde en una máquina y roja en la otra: eso es lo que se impide."""
    texto = (RAIZ / "test_report_contract.py").read_text(encoding="utf-8")
    faltan = [nombre for nombre in REEMPLAZO_SINTETICO if f"def {nombre}" not in texto]
    assert not faltan, ("el módulo que depende del contenido de local-data/ ya no define su reemplazo sintético: "
                        + ", ".join(faltan))
    # Y la lectura del encuentro real tiene que estar guardada tras una comprobación de existencia, no suelta.
    lectura = re.search(r"def saved_payload\(\):(.{0,400})", texto, re.S)
    assert lectura, "saved_payload() dejó de existir: el contrato de la caída al sintético cambió de forma"
    cuerpo = lectura.group(1)
    assert ".exists()" in cuerpo or ".is_file()" in cuerpo, cuerpo[:200]
    assert "synthetic_payload()" in cuerpo, cuerpo[:200]


def test_b2_la_carpeta_esta_ignorada_y_no_esta_en_el_arbol():
    """Si la carpeta llegara a commitearse, la guarda no serviría de nada y además sería una fuga de datos reales."""
    ignorado = subprocess.run(["git", "check-ignore", "-q", f"{CARPETA}/cualquier_cosa.json"],
                              cwd=RAIZ, capture_output=True)
    assert ignorado.returncode == 0, "local-data/ ya no está en .gitignore"
    seguidos = subprocess.run(["git", "ls-files", CARPETA], cwd=RAIZ, capture_output=True, text=True)
    assert seguidos.stdout.strip() == "", ("hay archivos de local-data/ en el árbol de git: "
                                           + seguidos.stdout.strip()[:300])
