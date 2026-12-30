"""`TD-502` · La lectura del marco curricular, en una pantalla real del portal docente.

Lo que estas pruebas protegen, en orden:

- el **interruptor**: apagado por omisión, y apagado ante cualquier valor que no sea un sí declarado;
- **dónde ocurre**: encendido, la sección está en el portal docente de la aplicación real, no en una prueba;
- el **aislamiento**: la pantalla no alcanza el núcleo común ni el paquete de sólo desarrollo, medido en un
  intérprete limpio y no declarado;
- lo que **no hace**: no lee la evidencia de ningún encuentro, no juzga, no puntúa, no aprueba y no escribe nada;
- lo que **dice**: las cifras salen de la declaración del programa y se mueven con ella, y un marco provisional
  dice en la pantalla que no puede leer la evidencia de un encuentro real.

POR QUÉ ESTE MÓDULO NOMBRA `MRS_TEST_POSTGRES_URL`. *[2026-12-30, `TD-853`]* El arnés importado de
`test_e2e_encounter_through_the_screens.py` parametriza cada prueba suya sobre los DOS motores de la tienda, SQLite y
PostgreSQL, y el ejecutor escalonado decide a qué archivo le levanta un cluster desechable **leyendo el texto de cada
archivo** en busca de ese nombre. Un archivo que necesita PostgreSQL a través de un arnés importado es, para esa
heurística, invisible: en el nivel 3 del candidato `93d0a100` este módulo omitió sus variantes de PostgreSQL **«por
configuración»**, que es la clase de omisión que impide el verde aunque el cluster esté levantado. Nombrarlo aquí es
la declaración que el ejecutor lee, igual que en `test_phase5_case_workshop_screen.py`; el límite de la heurística
queda en `TD-482`.
"""
from __future__ import annotations

import importlib
import subprocess
import sys
from pathlib import Path

import pytest


def _cargar_arnes():
    return importlib.import_module("test_e2e_encounter_through_the_screens")


E = _cargar_arnes()
program = E.program
no_language_model = E.no_language_model

import curricular_framework_screen as screen                               # noqa: E402

ROOT = Path(__file__).resolve().parent


# -- a · el interruptor -----------------------------------------------------------------------------------------
def test_a1_apagado_por_omision():
    assert screen.switch_is_on({}) is False
    assert screen.switch_is_on({screen.FLAG: ""}) is False
    assert screen.switch_is_on({screen.FLAG: "0"}) is False
    assert screen.switch_is_on({screen.FLAG: "quizá"}) is False
    assert screen.switch_is_on({screen.FLAG: "on"}) is True
    assert screen.switch_is_on({screen.FLAG: "sí"}) is True


def test_a2_la_pantalla_no_se_dibuja_con_el_interruptor_apagado(program):
    """Control del control: apagada, la pantalla docente no lleva el título de la sección."""
    store, people, _engine = program
    at = E.open_app(people["faculty"]["token"])
    assert screen.HEADING not in E.text_of(at)


# -- b · dónde ocurre -------------------------------------------------------------------------------------------
def test_b1_encendida_la_seccion_esta_en_el_portal_docente(program, monkeypatch):
    store, people, _engine = program
    monkeypatch.setenv(screen.FLAG, "on")
    at = E.open_app(people["faculty"]["token"])
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    assert screen.HEADING in E.text_of(at)


def test_b2_el_residente_no_la_ve(program, monkeypatch):
    """La sección es del portal docente. Un residente no la ve, encendida o no."""
    store, people, _engine = program
    monkeypatch.setenv(screen.FLAG, "on")
    at = E.open_app(people["resident"]["token"])
    assert not at.exception, [str(item.value)[:400] for item in at.exception]
    assert screen.HEADING not in E.text_of(at)


# -- c · el aislamiento, medido ---------------------------------------------------------------------------------
def test_c1_la_pantalla_no_alcanza_el_nucleo_ni_el_paquete_de_desarrollo():
    """Medido en un intérprete limpio: se importa, se usa, y se mira qué quedó cargado."""
    salida = subprocess.run(
        [sys.executable, "-c",
         "import sys, curricular_framework_screen as s;"
         "found = s.programs();"
         "[s.summary_of(p) for p in found.values()];"
         "print([n for n in sys.modules if n.split('.')[0] in ('clinical_core','phase5_families')])"],
        cwd=str(ROOT), capture_output=True, text=True, timeout=300)
    assert salida.returncode == 0, salida.stderr[-900:]
    assert salida.stdout.strip().endswith("[]"), salida.stdout


def test_c2_la_pantalla_no_nombra_el_nucleo_ni_el_paquete_de_desarrollo():
    fuente = (ROOT / "curricular_framework_screen.py").read_text(encoding="utf-8")
    assert "clinical_core" not in fuente
    assert "phase5_families" not in fuente


# -- d · lo que no hace -----------------------------------------------------------------------------------------
def test_d1_no_lee_la_evidencia_de_ningun_encuentro():
    """La pantalla lee la DECLARACIÓN de un programa. Ninguna de sus funciones toma un intento ni un registro."""
    fuente = (ROOT / "curricular_framework_screen.py").read_text(encoding="utf-8")
    for prohibido in ("clinical_trace_store", "attempt_evidence", "curricular_view.readings", "read_attempt"):
        assert prohibido not in fuente, prohibido


def test_d2_no_escribe_nada():
    fuente = (ROOT / "curricular_framework_screen.py").read_text(encoding="utf-8")
    for prohibido in ("write_text(", "INSERT ", "store.", "commit("):
        assert prohibido not in fuente, prohibido
    assert screen.WRITES_NOTHING.endswith("READS_NO_ENCOUNTER")


def test_d3_ningun_marco_esta_aprobado_como_instrumento_de_evaluacion():
    import curricular_registry as cr
    for program_id, found in screen.programs().items():
        assert cr.approval_of(found) != "APPROVED_FOR_ASSESSMENT", program_id
        assert screen.summary_of(found)["approval"].startswith("NOT_APPROVED"), program_id


# -- e · lo que dice, contado de la declaración -----------------------------------------------------------------
def test_e1_las_cifras_salen_de_la_declaracion_y_se_mueven_con_ella():
    import curricular_registry as cr
    program_ = cr.emergency_medicine()
    resumen = screen.summary_of(program_)
    bindings = [item for entry in program_["competencies"] for item in entry["bindings"]]
    assert resumen["competencies"] == len(program_["competencies"])
    assert resumen["behaviors"] == len(bindings)
    assert resumen["behaviors_bound"] == sum(1 for item in bindings if item["bound"])
    assert resumen["declared_gaps"] == resumen["behaviors"] - resumen["behaviors_bound"]
    # Y no es un número escrito a mano: se mueve con la declaración.
    recortado = dict(program_)
    recortado["competencies"] = list(program_["competencies"])[:2]
    assert screen.summary_of(recortado)["competencies"] == 2


def test_e2_urgencia_esta_verificada_y_las_otras_dos_no():
    import curricular_registry as cr
    assert screen.summary_of(cr.emergency_medicine())["may_read_real_encounter_evidence"] is True
    for provisional in (cr.internal_medicine(), cr.hospital_medicine()):
        assert screen.summary_of(provisional)["may_read_real_encounter_evidence"] is False


def test_e3_un_comportamiento_sin_campo_trae_su_hueco_declarado():
    import curricular_registry as cr
    program_ = cr.emergency_medicine()
    sin_campo = [(entry["code"], item) for entry in program_["competencies"]
                 for item in entry["bindings"] if not item["bound"]]
    assert sin_campo, "el marco declara al menos un hueco, y la pantalla lo muestra"
    code, _item = sin_campo[0]
    filas = screen.behavior_rows(program_, code)
    huecos = [fila for fila in filas if fila["Declared gap"]]
    assert huecos and all(fila["Where its evidence would be recorded"] for fila in huecos)


def test_e5_los_documentos_se_leen_de_sus_dos_formas_y_nunca_como_diccionario_crudo():
    """`TD-503`, y **lo encontró una captura, no una prueba**.

    Un programa guarda sus documentos de dos maneras --`documents`, un diccionario de entradas con nombre, y
    `document`, una entrada suelta-- y la pantalla escribía el diccionario crudo: la línea salía como
    `{'organization': 'ACGME', 'document': ...}` y la especialidad como `?`. Ahora se leen las dos formas y cada
    documento sale por sus campos.
    """
    import curricular_registry as cr
    por_diccionario = screen.documents_of(cr.emergency_medicine())
    assert len(por_diccionario) == 3
    assert {"ACGME"} <= {item["organization"] for item in por_diccionario}
    por_entrada_suelta = screen.documents_of(cr.internal_medicine())
    assert len(por_entrada_suelta) == 1 and por_entrada_suelta[0]["document"] != "?"
    for found in screen.programs().values():
        resumen = screen.summary_of(found)
        assert resumen["specialty"] != "?" and "{" not in resumen["specialty"]
        assert resumen["organization"] != "?" and "{" not in resumen["organization"]
        for item in resumen["documents"]:
            assert "{" not in item["document"] and "{" not in item["organization"]


def test_e6_un_programa_sin_ningun_documento_no_rompe_la_pantalla():
    """Control: la lectura de documentos devuelve una lista vacía, y el resumen sigue dando sus cifras."""
    vacio = {"program_id": "SIN_DOCUMENTO", "document_state": "PROVISIONAL", "competencies": []}
    assert screen.documents_of(vacio) == []
    resumen = screen.summary_of(vacio)
    assert resumen["organization"] == "?" and resumen["competencies"] == 0
    assert resumen["specialty"] == "Sin Documento"


def test_e4_la_advertencia_del_marco_provisional_se_puede_decir_en_espanol():
    import report_language as rl
    for texto in (screen.HEADING,
                  "This framework is provisional: its official document has not been obtained and verified, so "
                  "it cannot read the evidence of any real encounter. The registry and the reading layer both "
                  "refuse it.",
                  "Competencies declared", "Observable behaviors", "no field carries it yet",
                  "Document state: {state}.", "Official document", "Organization", "Verified on"):
        assert rl.ES.get(texto) and rl.ES[texto] != texto, texto
