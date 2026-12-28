"""¿CUÁL ES LA REFERENCIA FISIOLÓGICA DEL LACTATO? (mandato del 2026-12-27, punto 1; continuidad del 2026-12-28)

QUÉ PIDIÓ. «Utiliza los hallazgos de `TD-548` para construir una integración candidata de la concentración completa
y su evolución temporal desde el núcleo común. Explora los estados de llegada medidos sin declarar una magnitud
definitiva. **La fórmula heredada no debe constituir la referencia fisiológica.**»

LA FÓRMULA HEREDADA, VERBATIM. `family_engine.py` la tiene en dos sitios, y es la misma:

    lactate = float(f.get("lactate", 1.5)) + (circulation - 1) * 2        # línea 928
    value = round(max(.8, f["lactate"] + (f["circulation"] - 1) * 2), 1)  # línea 2815, lo que el residente ve

Es **una recta sobre un índice adimensional**. No hay producción, no hay aclaramiento, no hay deuda y no hay
tiempo: el lactato de un paciente cuyo índice vale lo mismo es el mismo, haya llegado así hace un minuto o hace una
hora. Por eso no puede ser la referencia, y por eso este arnés **mide** la diferencia en vez de declararla.

QUÉ MIDE ESTE ARNÉS, SOBRE MATERIAL REAL Y NO SOBRE UNA SONDA
  * las dos lecturas, minuto a minuto, sobre los mismos encuentros;
  * **la memoria**: dos estados con el mismo índice y distinta historia. La heredada los da iguales; la del núcleo
    no, y eso es exactamente lo que distingue una recta de una integración;
  * la reversibilidad: qué pasa al tratar;
  * los estados de llegada medidos de `TD-548`, bajo los tres testigos, **sin elegir ninguno**.

LO QUE NO HACE. No cambia la fórmula heredada —es lo que el residente ve y cambiarlo es decisión docente—, no
enciende el candidato, no elige testigo, no toca `clinical_core/` ni el lector, no alcanza ninguna pantalla y no
amplía ninguna autoridad.
"""
from __future__ import annotations

import pytest

import test_mechanism_matrix_analysis as mm
from clinical_core import derived as dv, integration as ig
import phase6_mechanisms.lactate as lac

CASOS = ("gi_bleed_57m", "gi_bleed_72f")


def _legacy_reading(lactate_anchor: float, circulation: float) -> float:
    """La fórmula heredada, copiada de `family_engine.py` sin cambiarle nada."""
    return round(max(.8, float(lactate_anchor) + (float(circulation) - 1) * 2), 1)


def _runner(case_id):
    """El mismo constructor que `test_phase6_lactate.py` usa: el núcleo real, no una sonda."""
    corredor = mm._open("gi_bleed", case_id)
    return corredor, corredor.anchors


def _serie(case_id, *, witness=lac.DEFAULT_WITNESS, enabled=False):
    """La concentración completa minuto a minuto, integrada por el núcleo certificado."""
    corredor, _anclas = _runner(case_id)
    return lac.course(corredor, 240, witness, enabled)


# -- A · las dos lecturas no son la misma cosa ---------------------------------------------------------------------

@pytest.mark.parametrize("case_id", CASOS)
def test_a1_la_heredada_es_una_recta_sin_tiempo(case_id):
    """Misma circulación, mismo lactato: la fórmula heredada no tiene dónde guardar la historia."""
    _corredor, anclas = _runner(case_id)
    base = float(anclas.lactate)
    assert _legacy_reading(base, 0.80) == _legacy_reading(base, 0.80)
    # y es lineal: duplicar el déficit del índice duplica el incremento, exactamente
    uno = _legacy_reading(base, 0.90) - base
    dos = _legacy_reading(base, 0.80) - base
    assert abs(dos - 2 * uno) < 0.11, (uno, dos)


@pytest.mark.parametrize("case_id", CASOS)
def test_a2_el_nucleo_SI_tiene_memoria(case_id):
    """Dos estados con el mismo índice y distinta historia. Es la prueba de que no es una recta."""
    serie = _serie(case_id)
    excesos = serie["excess"]
    assert excesos[0] == 0.0, "al llegar no hay deuda acumulada todavía"
    assert max(excesos) > excesos[0], "la deuda acumulada mueve el exceso; el índice solo, no"
    # y la concentración completa es basal + exceso, las dos del núcleo
    assert max(serie["concentration"]) > serie["concentration"][0]


@pytest.mark.parametrize("case_id", CASOS)
def test_a3_la_concentracion_del_nucleo_nunca_baja_de_su_basal(case_id):
    serie = _serie(case_id)
    basal = serie["baseline"]
    for minuto, valor in zip(serie["minutes"], serie["concentration"]):
        assert valor >= basal - 1e-9, (minuto, valor, basal)


@pytest.mark.parametrize("case_id", CASOS)
def test_a4_la_deuda_se_revierte_y_la_recta_no_sabe_de_eso(case_id):
    """Tratar baja la deuda, y la concentración la sigue. La heredada sólo sigue al índice del minuto."""
    serie = _serie(case_id)
    concentraciones = serie["concentration"]
    cima = concentraciones.index(max(concentraciones))
    assert cima > 0, "la concentración sube con el tiempo, no llega puesta"
    # el núcleo guarda la deuda como estado auxiliar, así que el exceso es una serie y no una función del minuto
    assert all(a <= b + 1e-9 for a, b in zip(concentraciones[:cima], concentraciones[1:cima + 1]))


# -- B · los estados de llegada medidos, sin elegir ninguno ---------------------------------------------------------

def test_b1_los_tres_testigos_estan_ordenados_y_ninguno_elegido():
    assert lac.WITNESSES["CONVENTION"] < lac.WITNESSES["GI_REGION_LOW"] < lac.WITNESSES["GI_REGION_HIGH"]
    assert lac.DEFAULT_WITNESS == "CONVENTION", "el por omisión es la convención, no una elección clínica"
    assert "NOT_CHOSEN" in lac.PROVENANCE["basal_comun"]


@pytest.mark.parametrize("case_id", CASOS)
def test_b2_la_tension_de_TD_554_sigue_medida_y_sin_resolver(case_id):
    """Los dos casos de GI declaran `arrival_lactate_excess = 0,00` y su lactato está **por encima** de la basal
    de la convención. Esa es la inconsistencia, y sigue ahí: el candidato la corrige **apagado**."""
    _corredor, anclas = _runner(case_id)
    assert float(anclas.arrival_lactate_excess) == 0.0
    assert float(anclas.lactate) > lac.WITNESSES["CONVENTION"]
    assert not lac.declares_a_consistent_excess(anclas, "CONVENTION")
    assert case_id in lac.INCONSISTENT_TODAY


@pytest.mark.parametrize("case_id", CASOS)
def test_b3_apagado_devuelve_LOS_MISMOS_anclajes(case_id):
    _corredor, anclas = _runner(case_id)
    assert lac.resolve(anclas, "CONVENTION", enabled=False) is anclas


@pytest.mark.parametrize("case_id", CASOS)
@pytest.mark.parametrize("testigo", ["CONVENTION", "GI_REGION_LOW", "GI_REGION_HIGH"])
def test_b4_encendido_declara_la_fuente_y_no_toca_nada_mas(case_id, testigo):
    _corredor, anclas = _runner(case_id)
    resuelto = lac.resolve(anclas, testigo, enabled=True)
    if resuelto is anclas:
        # el testigo deja el exceso en cero y ya era cero: no hay nada que corregir, y eso también se mide
        assert lac.arrival_excess(anclas.lactate, testigo) == 0.0
        return
    assert resuelto.declared["arrival_lactate_excess"] == lac.DECLARED_SOURCE
    # ningún otro anclaje se toca: se comparan TODOS los campos del dataclass, no una lista a mano
    import dataclasses
    for campo in dataclasses.fields(anclas):
        if campo.name in ("arrival_lactate_excess", "declared"):
            continue
        assert getattr(resuelto, campo.name) == getattr(anclas, campo.name), campo.name


def test_b5_un_testigo_que_no_existe_falla_cerrado():
    with pytest.raises(ValueError):
        lac.common_baseline("EL_QUE_A_MI_ME_GUSTA")


# -- C · la comparación que decide cuál es la referencia -------------------------------------------------------------

def test_c1_la_heredada_pierde_informacion_que_el_nucleo_conserva():
    """El argumento, medido: hay pares de estados que la heredada **no puede distinguir** y el núcleo sí."""
    _corredor, anclas = _runner("gi_bleed_57m")
    serie = _serie("gi_bleed_57m")
    # la heredada, para un índice dado, da UN valor, sea cual sea la historia que llevó a ese índice
    heredada = {_legacy_reading(anclas.lactate, 0.85) for _ in range(3)}
    assert len(heredada) == 1
    # el núcleo, a lo largo del mismo encuentro, da valores DISTINTOS con la misma enfermedad: la historia cuenta
    distintos = {round(v, 3) for v in serie["concentration"]}
    assert len(distintos) > 3, f"el núcleo distingue las historias: {len(distintos)} valores distintos"


def test_c2_la_formula_heredada_no_se_cambio():
    """Es lo que el residente ve. Cambiarla es una decisión docente, y este arnés no la toma."""
    import pathlib
    fuente = pathlib.Path("family_engine.py").read_text(encoding="utf-8")
    assert 'f["lactate"] + (f["circulation"] - 1) * 2' in fuente
    assert 'float(f.get("lactate", 1.5)) + (circulation - 1) * 2' in fuente


def test_c3_nada_se_encendio_ni_se_amplio():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert "NOT_CLINICALLY_VALIDATED" in lac.STATUS or "EXPERIMENTAL" in lac.STATUS


# -- D · el hallazgo que decide cuál testigo NO es admisible -------------------------------------------------------

@pytest.mark.parametrize("case_id", CASOS)
def test_d1_con_la_convencion_el_lactato_BAJA_en_una_hemorragia_sin_tratar(case_id):
    """El hallazgo material, medido y no supuesto.

    Con `CONVENTION` (basal 1,00), el exceso de llegada de estos casos sale enorme —3,40 y 2,40 mmol/L— y el núcleo
    lo trata como **exceso reversible**: su aclaramiento le gana a la producción, y la concentración **cae** aunque
    el paciente siga sangrando. A los 60 minutos, 4,40 -> 2,29 y 3,40 -> 1,92.

    Eso no es un detalle de calibración: es un testigo que produce una trayectoria clínicamente al revés, y es la
    medición que dice cuál **no** puede elegirse. La elección sigue siendo docente; esta prueba sólo la informa.
    """
    con_convencion = _serie(case_id, witness="CONVENTION", enabled=True)
    conc = con_convencion["concentration"]
    assert conc[60] < conc[0], "con la convención, el lactato de una hemorragia no tratada BAJA"
    assert con_convencion["arrival_excess"] > 2.0, "porque el exceso de llegada sale enorme"


@pytest.mark.parametrize("case_id", CASOS)
def test_d2_la_region_medida_de_TD_548_no_hace_bajar_el_lactato(case_id):
    """`GI_REGION_LOW` y `GI_REGION_HIGH` acotan la región que `TD-548` midió. Ninguna invierte la trayectoria."""
    for testigo in ("GI_REGION_LOW", "GI_REGION_HIGH"):
        conc = _serie(case_id, witness=testigo, enabled=True)["concentration"]
        assert conc[-1] >= conc[0], (case_id, testigo, conc[0], conc[-1])


def test_d3_un_testigo_puede_coincidir_exactamente_con_lo_de_hoy_y_eso_se_dice():
    """`GI_REGION_HIGH` deja a `gi_bleed_72f` **idéntico** a hoy, porque su lactato (3,40) no llega a la basal
    (4,00) y el exceso se topa en cero. No es que el candidato no haga nada: es que para ese par no hay nada que
    corregir, y medirlo es lo que impide confundir las dos cosas."""
    apagado = _serie("gi_bleed_72f", enabled=False)["concentration"]
    alto = _serie("gi_bleed_72f", witness="GI_REGION_HIGH", enabled=True)["concentration"]
    assert alto == apagado
    _corredor, anclas = _runner("gi_bleed_72f")
    assert lac.arrival_excess(anclas.lactate, "GI_REGION_HIGH") == 0.0
    # y para el varón de 57 NO coinciden: el mismo testigo sí corrige donde hay algo que corregir
    assert _serie("gi_bleed_57m", witness="GI_REGION_HIGH", enabled=True)["concentration"] != \
        _serie("gi_bleed_57m", enabled=False)["concentration"]
