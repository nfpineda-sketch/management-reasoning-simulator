"""Fija lo medido sobre el agotamiento respiratorio. Punto 4 del mandato nocturno del 2026-12-29.

Ninguna de estas pruebas aprueba un parámetro, elige un testigo ni amplía ninguna autoridad.
"""

from __future__ import annotations

import runtime_respiratory_view as view
import test_respiratory_exhaustion_analysis as x


# -- A: el defecto que esta línea cerró ---------------------------------------------------------------------

def test_a1_exhaustion_ya_no_revienta_con_el_curso_que_la_vista_publica():
    """`exhaustion()` pedía `compensation_margin`, que `respiratory_view()` no publica: reventaba con `KeyError`
    la primera vez que se la corría sobre un curso real. Se publicó sin ejercitarse."""
    course = [view.respiratory_view(_R(efficiency=0.5, paco2=40.0, ventilation=0.6)),
              view.respiratory_view(_R(efficiency=0.4, paco2=45.0, ventilation=0.45))]
    reading = view.exhaustion(course)
    assert reading["measured"] is True
    assert reading["efficiency_falls_monotonically"] is True
    assert reading["paco2_rises_monotonically"] is True
    assert reading["compensation_is_consumed"] is True


def test_a2_una_fila_que_ya_trae_el_margen_se_respeta_tal_cual():
    course = [dict(view.respiratory_view(_R(efficiency=0.5, paco2=40.0, ventilation=0.6)),
                   compensation_margin=9.0),
              dict(view.respiratory_view(_R(efficiency=0.4, paco2=45.0, ventilation=0.45)),
                   compensation_margin=1.0)]
    assert view.exhaustion(course)["compensation_span"] == (9.0, 1.0)


class _R:
    """Una `Respiration` mínima: sólo para ejercitar la vista, nunca para sustituir al núcleo."""

    def __init__(self, **kwargs):
        for name in view.PUBLISHED:
            setattr(self, name, kwargs.get(name, 0.0))


# -- B: lo medido sobre el banco ----------------------------------------------------------------------------

def test_b1_gi_no_puede_medir_esto_y_no_se_sustituye_por_ceros():
    """El núcleo **rehúsa** derivar la respiración sin las ganancias ácido-base, y eso es correcto: una familia
    que no se puede medir no es una familia que mida cero."""
    rows = x.exhaustion_per_family()
    assert rows["gi_bleed"]["measurable"] is False
    assert "P2K-2" in rows["gi_bleed"]["why"]
    assert "margin_at_arrival" not in rows["gi_bleed"]


def test_b2_el_fracaso_ventilatorio_empieza_con_el_margen_todavia_abierto():
    """Hallazgo central: en las tres familias que progresan, la PaCO2 empieza a subir **en el minuto 1**, con
    margen de compensación todavía disponible. El margen **nunca** se agota en sesenta minutos."""
    order = x.the_order_between_the_three()
    for family in ("acs", "pulmonary_edema", "pulmonary_embolism"):
        assert order[family]["verdict"] == "VENTILATORY_FAILURE_WITH_MARGIN_STILL_OPEN", family
        assert order[family]["ventilatory_failure_from_minute"] == 1, family
        assert order[family]["margin_exhausted_at_minute"] is None, family
        assert order[family]["margin_at_arrival"] > 0.0, family
    # Lo que sí cambió al correr con los escritores: el margen se consume. Ver `test_b3b`.


def test_b3_los_dos_pacientes_respiratorios_mas_graves_si_progresan_y_mucho():
    """**Corrección de una medición anterior.** La primera versión de esta prueba afirmaba que el asma y el
    opioide «no progresan», porque la medición corría sin los escritores del adaptador, es decir **sin el
    mecanismo de la propia enfermedad**. Con ellos, los dos son los que más suben de todo el banco."""
    rows = x.exhaustion_per_family()
    subidas = {f: rows[f]["paco2_at_the_end"] - rows[f]["paco2_at_arrival"] for f in ("asthma", "opioid")}
    assert subidas["asthma"] > 10.0, subidas
    assert subidas["opioid"] > 24.0, subidas
    # Y los dos llegan sin margen: eso no cambió.
    for family in ("asthma", "opioid"):
        assert rows[family]["arrived_already_exhausted"] is True, family
    assert rows["asthma"]["paco2_at_arrival"] > 90.0
    # Ninguna familia medible se queda quieta cuando corre con su propio mecanismo.
    assert x.what_progresses_and_what_does_not()["flat"] == ()
    assert len(x.what_progresses_and_what_does_not()["progresses"]) == 5


def test_b3b_el_margen_si_se_consume_aunque_no_llegue_a_cero():
    """Segunda corrección: con los escritores, el margen **sí** se consume en las tres familias que compensan
    —aunque no llegue a cero en sesenta minutos—. Sin ellos parecía inmóvil."""
    rows = x.exhaustion_per_family()
    for family in ("acs", "pulmonary_edema", "pulmonary_embolism"):
        assert rows[family]["exhaustion"]["compensation_is_consumed"] is True, family
        inicio, fin = rows[family]["exhaustion"]["compensation_span"]
        assert fin < inicio, (family, inicio, fin)
        assert fin > 0.0, (family, fin)


def test_b4_el_patron_clasico_no_aparece_en_ninguna_familia():
    """Compensar, agotarse y entonces fallar: **cero** familias. Se declara, no se fuerza."""
    c = x.the_classic_pattern_does_not_appear()
    assert c["how_many"] == 0 and c["families_with_the_classic_pattern"] == ()
    assert set(c["what_happens_instead"]) == set(x.exhaustion_per_family())


# -- C: agotado no es deprimido -----------------------------------------------------------------------------

def test_c1_tres_estados_distintos_y_la_funcion_publicada_solo_nombra_dos():
    """El opioide llega con margen **negativo**: la ventilación está por debajo de su propia mecánica, que no es
    «la frecuencia está en la intrínseca». La función publicada junta los dos casos en un solo texto."""
    states = x.exhausted_is_not_depressed()
    assert states["opioid"]["state"] == "DEPRESSED_BELOW_ITS_OWN_MECHANICS"
    assert states["opioid"]["margin_at_arrival"] < -0.9
    assert states["asthma"]["state"] == "EXHAUSTED_AT_ITS_OWN_FLOOR"
    assert states["asthma"]["margin_at_arrival"] == 0.0
    # Y el defecto: la función publicada diría lo mismo de los dos.
    assert (states["opioid"]["the_published_function_would_say"]
            == states["asthma"]["the_published_function_would_say"])
    assert len({r["state"] for r in states.values()}) == 3


def test_c2_la_distincion_se_mide_y_no_cambia_el_modulo_publicado():
    """Cambiar el texto de `ventilatory_compensation` es una decisión pendiente, no un arreglo silencioso."""
    assert "la frecuencia está en la intrínseca" in view.ventilatory_compensation(
        {"ventilation": 0.4, "efficiency": 0.4})["meaning"]


# -- D: lo que esta capa no hace ----------------------------------------------------------------------------

def test_d1_no_elige_ningun_corte_ni_constante():
    assert "su propio minuto 0" in x.FAILURE_IS
    assert "el suelo que el núcleo ya define" in x.EXHAUSTED_IS
    # Con un curso real: la lectura declara que no introduce ninguna constante de tiempo. (Con filas vacías
    # `exhaustion` levanta `KeyError`, que es correcto: no inventa valores para lo que no recibió.)
    course = [view.respiratory_view(_R(efficiency=0.5, paco2=40.0, ventilation=0.6)),
              view.respiratory_view(_R(efficiency=0.4, paco2=45.0, ventilation=0.45))]
    assert view.exhaustion(course)["no_new_time_constant"] is True
    assert view.exhaustion([])["measured"] is False
    assert any("no elige" in t for t in x.what_this_does_not_do())


def test_d2_no_alcanza_el_nucleo_desde_un_modulo_raiz():
    """`runtime_respiratory_view` es módulo raíz y **no** importa `clinical_core`: la guarda de aislamiento lo
    exige, y la respuesta a aquel fallo fue invertir la dependencia, no una lista de excepciones."""
    import pathlib
    source = pathlib.Path("runtime_respiratory_view.py").read_text()
    assert "import clinical_core" not in source and "from clinical_core" not in source
