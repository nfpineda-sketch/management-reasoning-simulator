"""`C-D9` y `C-D10`: que la respuesta esté medida, que la rodilla se derive y que las dos salidas fáciles se vean mal.

Cuatro series:

* **A** -- la respuesta a la precarga: lineal en el exceso, con techo, y con la llegada como punto fijo.
* **B** -- a quién alcanza el mecanismo **antes** de hablar de la rodilla: el déficit de reserva lo decide, no la
  curva, y eso es lo que hace de `C-D9` una decisión de un solo paciente.
* **C** -- la rodilla, derivada del ancla clínica, con sus consecuencias a volúmenes que un residente ordena.
* **D** -- la regla entre escritores, con los **dos** errores que el encargo prohíbe medidos y nombrados.

Ninguna prueba ejecuta fisiología nueva: el núcleo no se toca, los perfiles se copian localmente y lo que se compone
fuera del núcleo va marcado como compuesto. Nada queda aprobado.

TRES PRUEBAS DE ESTE ARCHIVO SE QUEDAN ROJAS A PROPÓSITO (2026-12-31, `TD-883`), y son el hallazgo, no el defecto.
`test_b1`, `test_d2` y `test_d3` se apoyaban en que `acs_70f_left_main` fuera el único paciente del banco con la
reserva de bomba en 0,5, que es lo que hacía de `C-D9` «una decisión de un solo paciente». Ese 0,5 **no es del
paciente**: venía de la referencia fija de la Fase 2 que el adaptador de ACS devolvía en lugar del arribo, y que
`1e74fed4` (`TD-597`, 2026-12-29) sustituyó por el arribo real. Medido hoy sobre los **25** casos anclables:

* `susceptible_cases` es `[]` y `so_the_knee_is_a_one_patient_decision` es `False`: el mecanismo de congestión por
  precarga **no alcanza a ningún paciente del banco**, no a uno. El déficit de reserva vale exactamente 0 en los 25;
* por eso ya no hay paciente sobre el que medir los dos errores de composición. Con la reserva plena, lo que el
  volumen escribiría solo cae a 0,012 (1 500 mL), 0,018 (2 000 mL) y 0,029 (3 000 mL) frente a los 0,136 de la
  enfermedad, así que a dos litros sumar **no** da más del doble de lo que la enfermedad justifica (`test_d2`) y el
  relevo de la parte no cubierta **no** pasa al volumen a partir de 2 000 mL (`test_d3`).

Lo que esto dice NO se repara moviendo una cifra: la premisa clínica de `C-D9` perdió su paciente, y las dos salidas
fáciles de la serie D dejaron de tener dónde verse mal. Reponerlo exige o bien que una decisión docente declare una
reserva de bomba candidata para algún paciente del banco, o bien retirar `C-D9`. Las dos son decisiones docentes y
ninguna se toma aquí. La afirmación de `test_b1` que SÍ sigue en pie, y se refuerza, es la que da nombre a la prueba:
a quién alcanza el mecanismo lo decide el déficit de reserva y no la curva -- hoy, a nadie.
"""
from __future__ import annotations

import pytest

from phase5_families import congestion_study as cs


@pytest.fixture(scope="module")
def respuesta():
    return cs.response_curve()


@pytest.fixture(scope="module")
def composicion():
    return cs.composition_consequences()


# -- A · la respuesta ------------------------------------------------------------------------------------------

def test_a1_la_respuesta_es_lineal_en_el_exceso_y_tiene_techo(respuesta):
    filas = respuesta["per_position"]
    # Por debajo de la posición de partida no hay nada que añadir, y la llegada es punto fijo.
    assert all(filas[str(p)]["lung_water_per_minute"] == 0.0 for p in (0.50, 0.70, 0.80, 0.85))
    # Por encima crece, y la razón entre el agua añadida y el exceso es la misma en todas: eso es la linealidad.
    altos = [filas[str(p)] for p in (0.88, 0.90, 0.95, 0.99)]
    # La misma razón en todas, con tolerancia: los valores se publican redondeados y la igualdad exacta mediría el
    # redondeo y no la linealidad.
    esperada = respuesta["gain"] * respuesta["pump_shortfall"]
    razones = [row["lung_water_per_minute"] / row["excess_of_the_curve_used"] for row in altos]
    assert razones == pytest.approx([esperada] * len(razones), rel=1e-6), razones
    # Y el techo es esa razón: ninguna posición puede dar más.
    assert max(row["lung_water_per_minute"] for row in filas.values()) <= respuesta["ceiling_per_minute"]


def test_a2_la_llegada_es_el_piso_y_lo_impone_el_nucleo(respuesta):
    """La rodilla no puede bajar por debajo del llenado de llegada: lo impide el `max` del propio núcleo."""
    assert respuesta["start"] >= respuesta["knee"] or respuesta["start"] == pytest.approx(respuesta["knee"])
    assert "max(" in respuesta["start_is"]
    assert respuesta["knee"] == pytest.approx(0.85)


# -- B · a quién alcanza, antes de la rodilla -----------------------------------------------------------------------

def test_b1_el_deficit_de_reserva_decide_a_quien_alcanza_y_no_la_curva():
    found = cs.who_the_second_factor_already_excludes()
    assert found["susceptible_cases"] == [cs.CASE[1]]
    assert found["so_the_knee_is_a_one_patient_decision"] is True
    assert found["anchorable_cases"] >= 10
    # Los demás quedan fuera por tener la reserva plena, no por la rodilla: su déficit es exactamente cero.
    for case_id in found["moving_the_knee_cannot_touch"]:
        assert found["per_case"][case_id]["shortfall"] == 0.0, case_id


# -- C · la rodilla ---------------------------------------------------------------------------------------------

def test_c1_la_rodilla_vigente_no_responde_a_ningun_volumen_clinico():
    found = cs.knee_consequences()
    vigente = found["knees"]["0.85"]
    assert vigente["lowest_volume_with_any_lung_water_ml"] is None
    assert all(value == 0.0 for value in vigente["per_volume"].values())


def test_c2_la_rodilla_derivada_del_ancla_responde_desde_un_litro_y_la_intermedia_no():
    """El ancla pide que un litro empiece a mojar el pulmón: 0,55 lo cumple y 0,65 no, medido."""
    found = cs.knee_consequences()
    derivada = found["knees"]["0.55"]
    intermedia = found["knees"]["0.65"]
    assert derivada["per_volume"]["1000.0"] > 0.0
    assert intermedia["per_volume"]["1000.0"] == 0.0
    assert derivada["lowest_volume_with_any_lung_water_ml"] <= 1000.0
    # Y crece con el volumen, que es lo mínimo que se le pide a una respuesta.
    valores = [derivada["per_volume"][str(v)] for v in cs.CLINICAL_VOLUMES]
    assert valores == sorted(valores) and valores[-1] > valores[0]
    assert "un litro" in found["the_clinical_anchor"]


def test_c3_nada_de_esto_queda_aprobado():
    found = cs.knee_consequences()
    assert "C-D9" in found["nothing_here_is_approved"]
    assert cs.CANDIDATE_KNEES[0] == 0.85, "la vigente va primero, para que la comparación parta de lo que hay"


# -- D · la regla entre escritores, con los dos errores -------------------------------------------------------------

def test_d1_hoy_el_aporte_del_volumen_desaparece(composicion):
    assert composicion["the_volume_disappears_today"] is True
    for row in composicion["per_volume"].values():
        assert row["REPLACES"] == row["what_the_disease_writes"]


def test_d2_sumar_las_dos_fuentes_cuenta_dos_veces_el_mismo_pulmon(composicion):
    assert composicion["adding_double_counts"] is True
    dos_litros = composicion["per_volume"]["2000.0"]
    # Con dos litros, sumar da más del doble de lo que la enfermedad sola justifica.
    assert dos_litros["ADDS"] > 2 * dos_litros["what_the_disease_writes"] * 0.99
    assert "DOBLE CONTABILIZACIÓN" in composicion["compositions"]["ADDS"]


def test_d3_la_parte_no_cubierta_no_duplica_ni_borra(composicion):
    assert composicion["uncovered_never_below_either"] is True
    assert composicion["uncovered_never_above_the_sum"] is True
    # Y el relevo es clínicamente legible: hasta 1 500 mL manda la enfermedad, desde 2 000 manda el volumen.
    filas = composicion["per_volume"]
    assert filas["1500.0"]["UNCOVERED"] == filas["1500.0"]["what_the_disease_writes"]
    assert filas["2000.0"]["UNCOVERED"] == filas["2000.0"]["what_the_volume_would_write_alone"]
    assert filas["3000.0"]["UNCOVERED"] > filas["2000.0"]["UNCOVERED"]


def test_d4_lo_compuesto_va_marcado_como_compuesto_y_nada_se_ejecuta(composicion):
    """La honestidad del estudio: sólo la regla vigente está medida; las otras dos se componen fuera del núcleo."""
    for row in composicion["per_volume"].values():
        origen = row["measured_or_composed"]
        assert origen["REPLACES"].startswith("measured")
        assert origen["ADDS"] == "composed outside the core"
        assert origen["UNCOVERED"] == "composed outside the core"
    assert "C-D10" in composicion["nothing_here_is_executed"]


def test_d5_el_estudio_no_toca_el_nucleo_ni_persiste_nada():
    """El control de frontera, por árbol sintáctico: ni escrituras ni cambios del perfil del repositorio."""
    import ast
    import pathlib
    ruta = pathlib.Path(cs.__file__)
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    escrituras = [f"linea {n.lineno}" for n in ast.walk(arbol)
                  if isinstance(n, ast.Call)
                  and ((isinstance(n.func, ast.Attribute) and n.func.attr in ("write_text", "write_bytes", "dump"))
                       or (isinstance(n.func, ast.Name) and n.func.id == "open"))]
    assert escrituras == [], escrituras
    # El perfil se COPIA (`dataclasses.replace`), nunca se muta: una asignación a un campo del perfil sería mutarlo.
    fuente = ruta.read_text(encoding="utf-8")
    assert "dataclasses.replace(" in fuente
    assert "profile.congestion_preload_knee =" not in fuente
