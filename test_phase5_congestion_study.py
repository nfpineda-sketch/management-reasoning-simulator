"""`C-D9` y `C-D10`: que la respuesta esté medida, que la rodilla se derive y que las dos salidas fáciles se vean mal.

Cuatro series:

* **A** -- la respuesta a la precarga: lineal en el exceso, con techo, y con la llegada como punto fijo.
* **B** -- a quién alcanza el mecanismo **antes** de hablar de la rodilla: el déficit de reserva lo decide, no la
  curva, y eso es lo que hace de `C-D9` una decisión de un solo paciente.
* **C** -- la rodilla, derivada del ancla clínica, con sus consecuencias a volúmenes que un residente ordena.
* **D** -- la regla entre escritores, con los **dos** errores que el encargo prohíbe medidos y nombrados.

Ninguna prueba ejecuta fisiología nueva: el núcleo no se toca, los perfiles se copian localmente y lo que se compone
fuera del núcleo va marcado como compuesto. Nada queda aprobado.

`TD-883` MIDIÓ QUE TRES PINES DE ESTE ARCHIVO HABÍAN ENVEJECIDO, y `TD-1500` (2026-12-31) los **estrecha a la
conducta de hoy** en vez de dejarlos rojos. `test_b1`, `test_d2` y `test_d3` se apoyaban en que `acs_70f_left_main`
fuera el único paciente del banco con la reserva de bomba en 0,5, que es lo que hacía de `C-D9` «una decisión de un
solo paciente». Ese 0,5 **no es del paciente**: venía de la referencia fija de la Fase 2 que el adaptador de ACS
devolvía en lugar del arribo, y que `1e74fed4` (`TD-597`, 2026-12-29) sustituyó por el arribo real. Esa procedencia
**no se vuelve a derivar aquí**: la mide `phase5_families.seventh_census.pump_reserve_census()`, y las tres pruebas
la leen de ahí para que los dos módulos no puedan volver a divergir.

QUÉ PROTEGE CADA UNA HOY, que es lo mismo que protegía antes dicho sobre lo que se puede medir:

* `test_b1` -- a quién alcanza el mecanismo lo decide el **déficit de reserva** y no la curva. Hoy, a **nadie**: los
  **25** casos anclables tienen el déficit exactamente en 0, así que mover la rodilla no puede tocar a ninguno. El
  pin pasa de «exactamente este paciente» a «exactamente ninguno, y por el déficit», que es más estrecho y no menos;
* `test_d2` -- sumar las dos fuentes **moja el mismo pulmón dos veces**. Se mide como **identidad** y no como
  magnitud: `ADDS` menos la regla vigente es exactamente lo que el volumen escribiría solo, a todos los volúmenes.
  La ilustración anterior («a dos litros sumar da más del doble») era una afirmación de magnitud que sólo valía con
  la reserva reducida, y se sustituye por la medición de hoy: el volumen escribe **menos** que la enfermedad;
* `test_d3` -- la parte no cubierta **ni duplica ni borra**. Se mide como igualdad exacta con el mayor de los dos,
  más estrecho que el «ni por debajo ni por encima» anterior. El relevo (hasta 1 500 mL manda la enfermedad, desde
  2 000 mL el volumen) era la consecuencia observable de la reserva reducida y **hoy no ocurre en ningún volumen**,
  lo cual queda fijado: si alguna vez ocurre, estas líneas se ponen rojas y `C-D9` vuelve a la mesa.

LO QUE SIGUE SIENDO DECISIÓN DOCENTE, y aquí no se toma: declarar una reserva de bomba candidata para algún paciente
del banco, o retirar `C-D9`. La premisa clínica de `C-D9` perdió su paciente y estas pruebas lo dicen midiéndolo; no
eligen ninguna reserva, no tocan `clinical_cases.py` y no aprueban ninguna magnitud.
"""
from __future__ import annotations

import pytest

from phase5_families import congestion_study as cs

#: El módulo publica cada cifra redondeada a 9 decimales, así que una identidad entre TRES campos publicados sólo
#: puede comprobarse hasta el redondeo de los tres: 3 · 0,5e-9. No es una tolerancia elegida, es la del redondeo que
#: el propio módulo declara, y medirla más fina mediría el redondeo en vez de la identidad.
REDONDEO_DE_TRES_CAMPOS = 3 * 0.5e-9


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
    """Lo que el nombre afirma sigue en pie y se refuerza: el déficit decide, la curva no. Hoy no alcanza a nadie.

    2026-12-31 (`TD-1500`, sobre lo que midió `TD-883`): el pin era `susceptible_cases == [cs.CASE[1]]`, y valía
    mientras el adaptador de ACS devolviera la referencia fija de la Fase 2 (`pump_reserve = 0,5`) en lugar del
    arribo del caso. Desde `1e74fed4` (`TD-597`) ancla el arribo real y **ningún** caso del banco declara una
    reserva reducida. El pin se estrecha a lo medido --exactamente ninguno, y por el déficit-- en vez de aflojarse:
    declarar una reserva candidata para algún paciente volvería a poner esta línea roja, que es lo que se quiere.
    """
    found = cs.who_the_second_factor_already_excludes()
    assert found["anchorable_cases"] >= 10
    assert found["susceptible_cases"] == []
    assert found["so_the_knee_is_a_one_patient_decision"] is False
    # Lo que la prueba protege: a quién alcanza lo decide el déficit. Hoy la rodilla no puede tocar a NINGUNO, y de
    # cada uno se dice por qué: su déficit es exactamente cero, no un número pequeño.
    assert set(found["moving_the_knee_cannot_touch"]) == set(found["per_case"])
    for case_id in found["moving_the_knee_cannot_touch"]:
        assert found["per_case"][case_id]["shortfall"] == 0.0, case_id
    # La procedencia NO se vuelve a derivar aquí: la mide el censo que el propio repositorio ya publica, y leerla de
    # ahí es lo que impide que los dos módulos vuelvan a divergir como divergieron.
    from phase5_families import seventh_census as sc
    censo = sc.pump_reserve_census()
    assert censo["with_a_reduced_pump"] == []
    assert censo["preload_congestion_reaches_this_many_patients"] == 0
    assert censo["the_reduced_reserve_came_from_the_reference_and_not_from_the_case"] is True
    assert censo["the_published_cycle_measured_with"] == cs.CASE[1]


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
    """El error se mide como IDENTIDAD y no como magnitud, que es lo que lo hace independiente de la reserva.

    2026-12-31 (`TD-1500`): la ilustración anterior --«a dos litros, sumar da más del doble de lo que la enfermedad
    justifica»-- era una afirmación de magnitud que sólo valía cuando el volumen escribía tanto como la enfermedad, y
    eso dependía de la reserva reducida que el caso nunca declaró (`TD-883`, `TD-597`). Lo que el encargo prohíbe no
    es una magnitud: es que el mismo pulmón se moje dos veces. Eso se mide exacto.
    """
    assert composicion["adding_double_counts"] is True
    assert "DOBLE CONTABILIZACIÓN" in composicion["compositions"]["ADDS"]
    for volumen, fila in composicion["per_volume"].items():
        # La doble contabilización, dicha como lo que es: `ADDS` escribe el agua del volumen ENCIMA de un pulmón que
        # la enfermedad ya mojó, así que su diferencia con la regla vigente es exactamente lo que el volumen
        # escribiría solo. A todos los volúmenes, cualquiera que sea la reserva.
        assert fila["ADDS"] == pytest.approx(fila["REPLACES"] + fila["what_the_volume_would_write_alone"],
                                             abs=REDONDEO_DE_TRES_CAMPOS), volumen
        assert fila["ADDS"] > max(fila["what_the_disease_writes"],
                                  fila["what_the_volume_would_write_alone"]), volumen
    # Y la magnitud de hoy queda fijada en lugar de la ilustración que envejeció: con la reserva plena el volumen
    # escribe MENOS que la enfermedad a dos litros. Si un día escribe más, esta línea lo dice.
    dos_litros = composicion["per_volume"]["2000.0"]
    assert dos_litros["what_the_volume_would_write_alone"] < dos_litros["what_the_disease_writes"]


def test_d3_la_parte_no_cubierta_no_duplica_ni_borra(composicion):
    """Ni duplica ni borra, medido como igualdad exacta con el mayor de los dos: más estrecho que antes.

    2026-12-31 (`TD-1500`): lo que envejeció no es la regla sino su ilustración. El relevo --hasta 1 500 mL manda la
    enfermedad, desde 2 000 mL manda el volumen-- era la consecuencia OBSERVABLE de la reserva reducida que el caso
    nunca declaró (`TD-883`, `TD-597`). Hoy no ocurre en ningún volumen clínico, y eso queda fijado como medición: si
    alguna vez ocurre, estas líneas se ponen rojas y `C-D9` vuelve a la mesa.
    """
    assert composicion["uncovered_never_below_either"] is True
    assert composicion["uncovered_never_above_the_sum"] is True
    filas = composicion["per_volume"]
    for volumen, fila in filas.items():
        # Igualdad EXACTA y no aproximada: redondear es monótono, así que el mayor de los dos redondeados es el
        # redondeo del mayor. Si un día no lo fuera, sería que la regla cambió y no que el redondeo molesta.
        assert fila["UNCOVERED"] == max(fila["what_the_disease_writes"],
                                        fila["what_the_volume_would_write_alone"]), volumen
    # El relevo, medido: hoy la enfermedad manda a TODOS los volúmenes y no hay ninguno donde el volumen la alcance.
    assert all(fila["UNCOVERED"] == fila["what_the_disease_writes"] for fila in filas.values())
    assert [volumen for volumen, fila in filas.items()
            if fila["what_the_volume_would_write_alone"] >= fila["what_the_disease_writes"]] == []
    # Lo que el relevo medía y sigue medido: la parte no cubierta CRECE con el volumen en cuanto el volumen manda, y
    # hoy no manda en ninguno, así que lo que crece es lo único que se puede medir, el aporte del volumen solo.
    por_volumen = [filas[str(v)]["what_the_volume_would_write_alone"] for v in cs.CLINICAL_VOLUMES]
    assert por_volumen == sorted(por_volumen) and por_volumen[-1] > por_volumen[0]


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
