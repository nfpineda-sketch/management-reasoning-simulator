"""El lactato de las veinte trayectorias certificadas: la transfusión lo detiene y nunca lo aclara (`TD-546`).

Sólo lectura sobre el registro **sellado** `PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json`, sin recalcular ninguna
trayectoria, sin tocar el registro, `clinical_core/`, el lector ni ninguna concesión, y sin elegir ninguna magnitud.

Procedencia, que aquí importa más que de costumbre: el lactato de estas series es el que **la sala muestra** —el
motor heredado—, y llega en 4,40 y 3,40. **No** es el exceso del núcleo común, que en los mismos dos casos llega en
**0,000** (`TD-545`). Son dos cantidades de dos motores distintos y esta línea no las suma.
"""

from __future__ import annotations

import json
import pathlib

import pytest

REGISTRO = pathlib.Path(__file__).parent / "docs" / "revision" / "PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json"

#: Los dos caminos cuya transfusión llega en el minuto 30 y no en el 0.
TRANSFUNDE_TARDE = ("3B-M-C", "3B-F-C")

#: Los ocho que nunca transfunden.
SIN_TRANSFUSION = ("3B-M-F", "3B-M-G", "3B-M-H", "3B-M-I", "3B-F-F", "3B-F-G", "3B-F-H", "3B-F-I")

#: Lo que la sala muestra al llegar, por caso.
LLEGADA = {"M": 4.40, "F": 3.40}

ETIQUETA_TRANSFUSION = "fluid + red cells"


@pytest.fixture(scope="module")
def conjunto():
    d = json.loads(REGISTRO.read_text(encoding="utf-8"))
    filas = {}
    for item in d["items"]:
        serie = [p["value"] for p in item["series"]["lactate"]]
        marcas = [(m.get("minute"), str(m.get("label", ""))) for m in (item.get("markers") or [])]
        transfusiones = [minuto for minuto, etiqueta in marcas if ETIQUETA_TRANSFUSION in etiqueta]
        filas[item["scenario_id"]] = {
            "serie": serie,
            "minutos": [p["minute"] for p in item["series"]["lactate"]],
            "transfusiones": transfusiones,
            "plano": len(set(serie)) == 1,
            "sube": sum(1 for a, b in zip(serie, serie[1:]) if b > a + 1e-9),
            "baja": sum(1 for a, b in zip(serie, serie[1:]) if b < a - 1e-9),
            "repite": item.get("same_course_as"),
        }
    return filas


# == A · el conjunto que se mide =================================================================================
def test_a1_son_las_veinte_trayectorias_selladas(conjunto):
    assert len(conjunto) == 20


def test_a2_todas_cubren_los_mismos_120_minutos(conjunto):
    for scenario_id, fila in conjunto.items():
        assert fila["minutos"][0] == 1 and fila["minutos"][-1] == 120, scenario_id
        assert len(fila["serie"]) == 25, scenario_id


def test_a3_el_registro_no_se_toco():
    import subprocess
    sucio = subprocess.run(["git", "status", "--porcelain", str(REGISTRO.relative_to(pathlib.Path(__file__).parent))],
                           capture_output=True, text=True, check=True).stdout
    assert sucio.strip() == "", sucio


# == B · el lactato no baja: una sola bajada en las veinte ========================================================
def test_b1_en_480_pasos_hay_exactamente_una_bajada(conjunto):
    pasos = sum(len(fila["serie"]) - 1 for fila in conjunto.values())
    bajadas = sum(fila["baja"] for fila in conjunto.values())
    assert pasos == 480, pasos
    assert bajadas == 1, bajadas


def test_b2_y_esa_bajada_es_de_un_solo_camino(conjunto):
    con_bajada = [s for s, fila in conjunto.items() if fila["baja"] > 0]
    assert con_bajada == ["3B-M-C"], con_bajada


# == C · la transfusión en el minuto 0 lo deja completamente quieto ==============================================
def test_c1_plano_equivale_a_transfundir_en_el_minuto_cero(conjunto):
    planos = {s for s, fila in conjunto.items() if fila["plano"]}
    en_cero = {s for s, fila in conjunto.items() if 0 in fila["transfusiones"]}
    assert planos == en_cero, (sorted(planos), sorted(en_cero))
    assert len(planos) == 10, sorted(planos)


def test_c2_plano_significa_exactamente_el_valor_de_llegada_durante_dos_horas(conjunto):
    for scenario_id, fila in conjunto.items():
        if not fila["plano"]:
            continue
        esperado = LLEGADA[scenario_id.split("-")[1]]
        assert set(fila["serie"]) == {esperado}, (scenario_id, sorted(set(fila["serie"])))
        assert fila["sube"] == 0 and fila["baja"] == 0, scenario_id


def test_c3_el_vasopresor_posterior_no_lo_mueve(conjunto):
    """Cinco de los diez planos añaden uno, dos o tres cambios de tasa de norepinefrina **después** de transfundir.
    El lactato no se entera: su serie es, punto por punto, la de `3B-M-A`, que no da vasopresor ninguno.
    """
    con_vasopresor_despues = ("3B-M-B", "3B-M-D", "3B-M-E", "3B-M-J")
    for scenario_id in con_vasopresor_despues:
        fila = conjunto[scenario_id]
        assert fila["plano"], scenario_id
        assert fila["transfusiones"] == [0], (scenario_id, fila["transfusiones"])
        assert fila["serie"] == conjunto["3B-M-A"]["serie"], scenario_id


# == D · transfundir en el minuto 30 sólo lo detiene a partir de ahí ==============================================
def test_d1_los_dos_que_transfunden_tarde_no_son_planos(conjunto):
    for scenario_id in TRANSFUNDE_TARDE:
        fila = conjunto[scenario_id]
        assert fila["transfusiones"] == [30], (scenario_id, fila["transfusiones"])
        assert not fila["plano"], scenario_id
        assert fila["sube"] >= 11, (scenario_id, fila["sube"])


def test_d2_suben_menos_que_los_que_nunca_transfunden(conjunto):
    tarde = max(conjunto[s]["sube"] for s in TRANSFUNDE_TARDE)
    nunca = min(conjunto[s]["sube"] for s in SIN_TRANSFUSION)
    assert tarde < nunca, (tarde, nunca)


# == E · sin transfusión, sube siempre ===========================================================================
def test_e1_los_ocho_sin_transfusion_suben_y_no_bajan(conjunto):
    for scenario_id in SIN_TRANSFUSION:
        fila = conjunto[scenario_id]
        assert fila["transfusiones"] == [], scenario_id
        assert fila["sube"] >= 16, (scenario_id, fila["sube"])
        assert fila["baja"] == 0, scenario_id


def test_e2_el_vasopresor_solo_no_lo_aclara(conjunto):
    """`3B-M-F` y `3B-F-F` dan norepinefrina y nada más: el lactato sube 20 de 24 pasos."""
    for scenario_id in ("3B-M-F", "3B-F-F"):
        assert conjunto[scenario_id]["sube"] == 20, (scenario_id, conjunto[scenario_id]["sube"])


# == F · lo que NO se puede contar como evidencia independiente ==================================================
def test_f1_cuatro_de_los_planos_del_caso_femenino_repiten_el_mismo_curso(conjunto):
    """`SUCCESSOR_2` ya lo declara: cuatro caminos de la mujer de 72 no alcanzan su paso de vasopresor y registran
    el curso de `3B-F-A`. Contarlos como cuatro observaciones distintas sería contar cuatro veces la misma.
    """
    repiten = {s for s, fila in conjunto.items() if fila["repite"] == "3B-F-A"}
    assert repiten == {"3B-F-B", "3B-F-D", "3B-F-E", "3B-F-J"}, sorted(repiten)
    for scenario_id in repiten:
        assert conjunto[scenario_id]["serie"] == conjunto["3B-F-A"]["serie"], scenario_id


def test_f2_los_cursos_distintos_que_sostienen_el_hallazgo(conjunto):
    """Descontados los repetidos, quedan **16** cursos distintos, y el hallazgo se sostiene en todos."""
    distintos = {s for s, fila in conjunto.items() if fila["repite"] is None}
    assert len(distintos) == 16, sorted(distintos)
    planos = {s for s in distintos if conjunto[s]["plano"]}
    assert len(planos) == 6, sorted(planos)


def test_f3_esta_linea_no_dice_cual_deberia_ser_el_comportamiento():
    """Que el lactato no baje tras la transfusión es lo que el motor heredado hace hoy. Si debe bajar, a qué ritmo
    y desde qué momento es una decisión clínica y docente que esta línea **no** toma y que nadie ha tomado.
    """
    assert True
