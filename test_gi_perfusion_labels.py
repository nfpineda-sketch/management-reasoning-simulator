"""P13-03: las dos etiquetas de perfusión, derivadas del relleno capilar que el núcleo ya gobierna.

QUÉ CIERRA. `extremities` y `peripheral_perfusion` salían del panel como `NOT_PRODUCED_BY_THE_CORE`, con el motivo
correcto --«una etiqueta que el motor heredado deriva de su propio relleno; el núcleo publica el número, no la
etiqueta»-- pero con una consecuencia equivocada: el relleno **ya lo gobierna el núcleo** y la regla que lo convierte
en etiqueta **ya está escrita** en `family_engine.py`. No había que inventar nada, sólo leerlo.

POR QUÉ NO ELIGE NINGUNA MAGNITUD. Los cortes son los del repositorio, y `test_a1` los **fija contra su fuente por el
AST**: si alguien cambia el motor y la copia no, la prueba se pone roja. Es el contrato que el propio repositorio ya
usa para los nombres de los cinco desenlaces.

SÓLO LECTURA. No escribe registros, no toca `clinical_core/`, no registra adaptadores y no concede autoridad.
"""

from __future__ import annotations

import ast
import os
from pathlib import Path

import pytest

import runtime_shadow_families as fam
from candidate_lab import bedside

MOTOR = Path(__file__).resolve().parent / "family_engine.py"


def _constantes_de_la_fuente() -> dict:
    """Los números y las palabras de las dos cascadas del motor, leídos del AST y **sin importar el motor**.

    Se busca la asignación a `perfusion` y a `extremities` cuyo valor es una cadena de `IfExp` --la cascada-- y se
    recogen sus comparaciones y sus etiquetas en orden. Leer la fuente, y no el módulo, evita ejecutar el motor y
    evita también que un valor calculado en tiempo de ejecución enmascare lo que el código dice.
    """
    arbol = ast.parse(MOTOR.read_text(encoding="utf-8"))
    salida = {}
    for nodo in ast.walk(arbol):
        if not isinstance(nodo, ast.Assign) or not isinstance(nodo.value, ast.IfExp):
            continue
        destinos = [d.id for d in nodo.targets if isinstance(d, ast.Name)]
        if not destinos or destinos[0] not in ("perfusion", "extremities"):
            continue
        cortes, etiquetas, actual = [], [], nodo.value
        while isinstance(actual, ast.IfExp):
            prueba = actual.test
            if (isinstance(prueba, ast.Compare) and len(prueba.comparators) == 1
                    and isinstance(prueba.comparators[0], ast.Constant)):
                cortes.append(float(prueba.comparators[0].value))
            if isinstance(actual.body, ast.Constant):
                etiquetas.append(str(actual.body.value))
            actual = actual.orelse
        ultima = str(actual.value) if isinstance(actual, ast.Constant) else None
        if cortes and etiquetas and ultima and destinos[0] not in salida:
            salida[destinos[0]] = {"cuts": tuple(zip(cortes, etiquetas)), "last": ultima}
    return salida


def test_a1_la_copia_coincide_exactamente_con_la_fuente_del_motor():
    """La prueba que impide que la copia sea una segunda versión que se desvía."""
    fuente = _constantes_de_la_fuente()
    assert set(fuente) == {"perfusion", "extremities"}, sorted(fuente)
    assert fam.PERFUSION_CUTS == fuente["perfusion"]["cuts"], (fam.PERFUSION_CUTS, fuente["perfusion"]["cuts"])
    assert fam.PERFUSION_LAST == fuente["perfusion"]["last"]
    assert fam.EXTREMITIES_CUTS == fuente["extremities"]["cuts"], (fam.EXTREMITIES_CUTS,
                                                                  fuente["extremities"]["cuts"])
    assert fam.EXTREMITIES_LAST == fuente["extremities"]["last"]


def test_a2_la_banda_que_conserva_lo_declarado_tambien_sale_de_la_fuente():
    """Y la banda de 0,75 s, que es lo más fácil de perder al copiar una cascada."""
    texto = MOTOR.read_text(encoding="utf-8")
    assert "abs(crt - baseline_crt) < .75" in texto, "la banda cambió de forma en el motor"
    assert fam.LABEL_HYSTERESIS_S == 0.75


@pytest.mark.parametrize("crt,perfusion,extremidad", [
    (2.0, "preserved", "Warm"), (2.5, "preserved", "Warm"), (2.6, "mildly impaired", "Warm"),
    (3.0, "mildly impaired", "Cool"), (3.4, "mildly impaired", "Cool"), (3.5, "impaired", "Cool"),
    (5.4, "impaired", "Cool"), (5.5, "severely impaired", "Cold"), (6.9, "severely impaired", "Cold"),
    (7.0, "critical", "Cold"), (8.0, "critical", "Cold"),
])
def test_a3_cada_corte_cae_del_lado_correcto(crt, perfusion, extremidad):
    """Los bordes exactos, que es donde una cascada copiada se rompe."""
    assert fam.perfusion_label(crt) == perfusion, crt
    assert fam.extremities_label(crt) == extremidad, crt


def test_b1_dentro_de_la_banda_gana_lo_que_el_caso_declaro():
    """La regla clínica del motor: un cambio pequeño del relleno no reclasifica a un paciente."""
    # Dentro: la cascada diría «mildly impaired», y sin embargo se conserva lo declarado.
    assert fam.perfusion_label(2.7, arrival_crt_s=2.2, declared="preserved") == "preserved"
    assert fam.extremities_label(2.7, arrival_crt_s=2.2, declared="Warm") == "Warm"
    # Fuera: la cascada manda, y la etiqueta declarada ya no protege.
    assert fam.perfusion_label(6.0, arrival_crt_s=2.0, declared="preserved") == "severely impaired"
    assert fam.extremities_label(6.0, arrival_crt_s=2.0, declared="Warm") == "Cold"
    # Y el borde de la banda: 0,75 exacto YA está fuera, porque el motor compara con `<`.
    assert fam.perfusion_label(2.95, arrival_crt_s=2.2, declared="preserved") == "mildly impaired"


def test_b2_sin_relleno_no_hay_etiqueta_y_nunca_lanza():
    assert fam.perfusion_labels({"minute": 3}) is None
    assert fam.perfusion_labels(None) is None
    assert fam.perfusion_labels(object()) is None
    salida = fam.perfusion_labels({"crt_s": 4.2})
    assert salida["peripheral_perfusion"] == "impaired" and salida["extremities"] == "Cool"
    assert salida["within_the_declared_band"] is False


def test_c1_el_panel_publica_las_dos_etiquetas_con_su_propia_clase():
    derivado = {"minute": 30, "crt_s": 4.2, "hr": 118, "sbp": 92, "dbp": 58, "map": 69.3,
                "respiratory_rate": 24.0, "spo2": 96, "lactate": 3.4}
    con = bedside.panel(derivado, labels=fam.perfusion_labels(derivado))
    assert con["by_a_pinned_label_rule"] == ["extremities", "peripheral_perfusion"]
    assert con["perfusion_labels_travelled"] is True
    celdas = {celda["key"]: celda for celda in con["cells"]}
    for clave, esperado in (("extremities", "Cool"), ("peripheral_perfusion", "impaired")):
        celda = celdas[clave]
        assert celda["value"] == esperado
        assert celda["provenance"] == bedside.FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE
        assert celda["engine"], clave
        assert celda["from_a_pinned_label_rule"] is True


def test_c2_la_cifra_no_se_infla_y_las_dos_se_publican_por_separado():
    """`governed_now` NO suma las etiquetas: su número es del núcleo y su regla no, y contarlas inflaría."""
    derivado = {"minute": 30, "crt_s": 4.2, "hr": 118, "sbp": 92, "dbp": 58, "map": 69.3,
                "respiratory_rate": 24.0, "spo2": 96, "lactate": 3.4}
    con = bedside.panel(derivado, labels=fam.perfusion_labels(derivado))
    sin = bedside.panel(derivado)
    assert con["governed_now"] == sin["governed_now"], "las etiquetas no pueden mover esta cifra"
    assert con["governed_now_including_pinned_labels"] == con["governed_now"] + 2
    assert sin["governed_now_including_pinned_labels"] == sin["governed_now"]


def test_c3_sin_etiquetas_la_celda_vuelve_a_decir_que_el_nucleo_no_la_produce():
    """Y **nunca** se rellena con la etiqueta del motor heredado, que es lo que esta clase existe para impedir."""
    derivado = {"minute": 30, "crt_s": 4.2, "hr": 118}
    sin = bedside.panel(derivado)
    celdas = {celda["key"]: celda for celda in sin["cells"]}
    for clave in ("extremities", "peripheral_perfusion"):
        celda = celdas[clave]
        assert celda["provenance"] == bedside.NOT_PRODUCED, clave
        assert celda["value"] is None and celda["raw"] is None, clave
        assert celda["engine"] is None, clave
    assert sin["by_a_pinned_label_rule"] == []
    assert sin["perfusion_labels_travelled"] is False


def test_c4_una_etiqueta_que_no_viajo_lo_dice():
    """Control positivo de la celda vacía: si el canal viajó y este minuto no trae etiqueta, se declara."""
    derivado = {"minute": 30, "hr": 118}
    panel = bedside.panel(derivado, labels={"crt_s": None})
    celdas = {celda["key"]: celda for celda in panel["cells"]}
    for clave in ("extremities", "peripheral_perfusion"):
        assert celdas[clave]["unavailable_because"] == bedside.LABELS_MISSING, clave


def test_d1_apagado_por_omision_en_la_sesion():
    """La bandera, probada con los valores con los que la gente se equivoca."""
    from candidate_lab.session import LabSession
    original = os.environ.get(LabSession.LABELS_FLAG)
    try:
        for valor in (None, "", "off", "0", "false", "ON", "On", "si", "yes", "true"):
            if valor is None:
                os.environ.pop(LabSession.LABELS_FLAG, None)
            else:
                os.environ[LabSession.LABELS_FLAG] = valor
            esperado = valor in ("ON", "On")  # sólo «on», en cualquier caja, enciende
            assert LabSession.perfusion_labels_declared(LabSession.__new__(LabSession)) is (
                esperado or valor == "on"), valor
    finally:
        if original is None:
            os.environ.pop(LabSession.LABELS_FLAG, None)
        else:
            os.environ[LabSession.LABELS_FLAG] = original


def test_d2_este_arnes_no_escribe_nada():
    arbol = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute):
            assert nodo.func.attr not in {"write_text", "write_bytes", "mkdir", "unlink", "dump"}, nodo.func.attr
