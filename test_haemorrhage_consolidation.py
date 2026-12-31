"""La cuenta del volumen intravascular cierra, y lo que cada pieza aporta está separado.

Punto 3 del mandato del 2026-12-29. Este archivo prueba el candidato independiente
`phase6_mechanisms/intravascular_balance.py` sobre los DOS pacientes reales de la familia con autoridad viva de
desarrollo, con la fisiología publicada y sin tocar el núcleo.
"""

from __future__ import annotations

import pytest

import phase6_mechanisms.intravascular_balance as ib
import runtime_shadow_families as fam
import test_haemorrhage_consolidation_analysis as mapa
from clinical_core import integration, logistics
from clinical_core.interventions import fluids

CASE = "gi_bleed_57m"
MINUTES = 60
#: Una unidad de glóbulos como la fisiología ya publicada la define: 300 mL a 19 g/dL en 30 minutos. Ninguno de esos
#: números se elige aquí; son los del propio contribuyente certificado.
UNIT_ML, UNIT_HB, UNIT_MIN = 300.0, 19.0, 30.0


def _gi():
    """El adaptador de la hemorragia digestiva y el PUNTO de perfil con que se le pregunta.

    *[2026-12-31, `TD-865`]* **Aquí se pasaba el adaptador donde va el nombre del punto.** `witness(nombre)` NO
    devuelve un punto: devuelve **otro adaptador**, el de desarrollo que lleva ese testigo de la región de la
    Enmienda 2. Este archivo lo recibía en la segunda posición y se lo entregaba a `anchors`, `writers` y `profile`
    como si fuera el punto, de modo que las **12** pruebas del archivo morían en el `ValueError` del propio perfil
    (`_bundle_profile`), la única de las tres llamadas que mira el punto. Se arregla **en la llamada**: el adaptador
    del testigo va donde van los adaptadores y el punto es el comprometido, que es el que esta capa quiere
    («la fisiología publicada» de su propio encabezado). Medido antes de elegir: con el testigo y sin él, el curso
    del balance da los MISMOS números en los dos casos, así que conservar el testigo declarado no afloja nada.
    """
    adapter = fam.ADAPTERS["gi_bleed"].witness("CENTER_REFERENCE")
    return adapter, fam.COMMITTED


def _course(extras=(), case=CASE, minutes=MINUTES):
    adapter, point = _gi()
    trajectory = integration.run(adapter.anchors(case, point),
                                 tuple(adapter.writers(case, point)) + tuple(extras),
                                 minutes, adapter.profile(point))
    return ib.course(trajectory.states), trajectory


def _case_dict(case):
    """El caso tal como el banco lo declara, para preguntarle por su déficit de llegada."""
    import clinical_cases

    for family in clinical_cases.FAMILIES.values():
        for variant in family.get("variants") or ():
            if variant.get("id") == case:
                return variant
    raise AssertionError(f"no se encontró {case} en el banco de casos")


def _hemostasis(minute=20):
    return logistics.EndoscopicHemostasis(id="endoscopic-hemostasis", completes_at_minute=minute)


def _one_unit(start=10):
    return fluids.PackedRedCells(id="packed-red-cells", start_minute=start, units=1.0, duration_min=UNIT_MIN,
                                 untimed_units_per_min=1.0 / UNIT_MIN, volume_ml_per_unit=UNIT_ML,
                                 unit_hb_g_dl=UNIT_HB)


# == A · la cuenta cierra ==========================================================================================
@pytest.mark.parametrize("case", ("gi_bleed_57m", "gi_bleed_72f"))
def test_a1_la_identidad_cierra_en_cada_minuto_de_los_dos_pacientes(case):
    rows, _ = _course(case=case)
    assert len(rows) == MINUTES + 1
    for row in rows:
        recomputed = (row["arrival_deficit_ml"] + row["lost_ml"] - row["retained_ml"] - row["refill_ml"])
        assert abs(recomputed - row["missing_ml"]) <= ib.ROUNDING_TOLERANCE_ML, (case, row)


@pytest.mark.parametrize("extras,nombre", (
    ((), "sin intervención"),
    ((_hemostasis(),), "con control de la fuente"),
    ((_one_unit(),), "con una unidad de glóbulos"),
))
def test_a2_la_identidad_cierra_tambien_con_cada_intervencion(extras, nombre):
    """Cerrar sin intervención es barato: los términos valen cero. Lo que importa es que cierre cuando se mueven."""
    rows, trajectory = _course(extras)
    # `identity_holds` sobre el estado real, que es la función pública del candidato
    assert all(ib.identity_holds(state.blood) for state in trajectory.states), nombre
    # y la misma cuenta rehecha aquí, para que la prueba no dependa de que esa función esté bien
    for row in rows:
        recomputed = (row["arrival_deficit_ml"] + row["lost_ml"] - row["retained_ml"] - row["refill_ml"])
        assert abs(recomputed - row["missing_ml"]) <= ib.ROUNDING_TOLERANCE_ML, (nombre, row)


def test_a3_lo_perdido_nunca_disminuye():
    """Control negativo de la física: la sangre que salió no vuelve a entrar, pase lo que pase en el curso."""
    for extras in ((), (_hemostasis(),), (_one_unit(),), (_hemostasis(), _one_unit())):
        rows, _ = _course(extras)
        assert ib.monotonic_problems(rows) == [], extras


# == B · cada pieza aporta SU término, y sólo el suyo ==============================================================
def test_b1_el_control_de_la_fuente_corta_la_perdida_y_no_anade_volumen():
    """Es la afirmación central del candidato sobre la quinta pieza, y se mide término por término."""
    sin, _ = _course()
    con, _ = _course((_hemostasis(),))
    verdict = ib.source_control_only_cuts_the_loss(sin, con)
    assert verdict["lost_fell"] is True, verdict
    assert verdict["retained_unchanged"] is True, verdict
    # y la caída es material, no de redondeo: la mitad larga de lo perdido
    assert verdict["lost_after_ml"] < verdict["lost_before_ml"] * 0.6, verdict


def test_b2_la_reposicion_suma_exactamente_lo_que_la_unidad_da():
    """Una unidad de 300 mL retiene 300 mL de volumen: lo retenido es lo dado, no una fracción inventada aquí."""
    rows, _ = _course((_one_unit(),))
    assert rows[-1]["retained_ml"] == pytest.approx(UNIT_ML, abs=1e-6), rows[-1]
    # y antes de que empiece, no hay nada retenido
    assert rows[5]["retained_ml"] == pytest.approx(0.0, abs=1e-6), rows[5]


def test_b3_el_deficit_de_llegada_de_los_dos_casos_de_GI_es_CERO_porque_no_lo_declaran():
    """No es que lleguen bien: es que el caso NO LO DICE. `TD-176` lo midió y aquí se conserva la diferencia.

    Si algún día un caso lo declarara, este valor dejaría de ser cero sin tocar una línea de esta capa: por eso la
    prueba mide el caso real y no una constante.
    """
    import phase6_mechanisms.haemorrhage as hm

    adapter, _ = _gi()
    assert mapa.WHERE["arrival_deficit"]["the_bank_declares_it"] is False, \
        "el mapa dice que el banco no lo declara; si eso cambió, esta prueba debe cambiar con él"
    for case in adapter.cases:
        # el caso del banco, leído: `None` significa NO DECLARADO, que es distinto de declarar cero
        assert hm.declared_deficit_fraction(_case_dict(case)) is None, case
        rows, _ = _course(case=case, minutes=1)
        assert rows[0]["arrival_deficit_ml"] == 0.0, case


def test_b4_una_unidad_de_globulos_deja_el_volumen_POSITIVO_y_eso_no_es_un_error():
    """Hallazgo material: 300 mL dados contra 150 perdidos dejan +150 de volumen.

    La cuenta lo hace visible por primera vez. No es un defecto: se transfunde por CONTENIDO de oxígeno y no sólo
    por volumen, y separar las dos cosas es para lo que la cuenta sirve. La prueba fija el hecho, no un juicio.
    """
    sin, _ = _course()
    con, _ = _course((_one_unit(),))
    assert sin[-1]["missing_ml"] > 0.0, sin[-1]
    assert con[-1]["missing_ml"] < 0.0, con[-1]
    assert con[-1]["retained_ml"] > sin[-1]["lost_ml"], (con[-1], sin[-1])


def test_b5_el_relleno_transcapilar_DEPENDE_de_la_reposicion():
    """Segundo hallazgo material: los términos no son independientes.

    Sin reposición el paciente rellena desde el intersticio; con una unidad de glóbulos rellena mucho menos, porque
    hay menos déficit que rellenar. Es coherente, y es un ACOPLAMIENTO que la cuenta expone: quien lea los términos
    como cinco sumandos independientes se equivocará.
    """
    sin, _ = _course()
    con, _ = _course((_one_unit(),))
    assert sin[-1]["refill_ml"] > con[-1]["refill_ml"], (sin[-1]["refill_ml"], con[-1]["refill_ml"])
    assert con[-1]["refill_ml"] >= 0.0


# == C · lo que esta capa no hace, y el mapa de las cinco piezas ===================================================
def test_c1_el_mapa_de_las_cinco_piezas_cuadra_con_el_arbol():
    assert mapa.map_problems() == []
    assert set(mapa.WHERE) == set(mapa.PIECES)
    # tres de las cinco siguen fuera del núcleo común, y las tres están bloqueadas por una magnitud provisional
    assert set(mapa.what_consolidation_would_have_to_move()) == {"arrival_deficit", "persistent_loss",
                                                                 "source_control"}
    assert set(mapa.magnitudes_that_block_a_move()) == set(mapa.what_consolidation_would_have_to_move())


def test_c2_el_candidato_declara_lo_que_no_hace_y_sigue_apagado():
    dicho = ib.what_this_candidate_does_not_do()
    assert len(dicho) >= 6
    assert ib.ITINERARY_STAGE == "EXPERIMENTAL_CANDIDATE"
    assert "OFF_BY_DEFAULT" in ib.STATUS and "NOT_CLINICALLY_VALIDATED" in ib.STATUS


def test_c3_ningun_adaptador_registrado_declara_esta_capa():
    """La capa existe y NADIE la lee: es lo que «apagado por omisión» significa, medido y no declarado."""
    import inspect

    for name, adapter in fam.REGISTERED_ADAPTERS.items():
        source = inspect.getsource(type(adapter)) if not isinstance(adapter, type) else inspect.getsource(adapter)
        assert "intravascular_balance" not in source, name


def test_c4_no_es_la_identidad_que_el_nucleo_ya_tiene():
    """Las dos valen a la vez y ninguna implica la otra: se comprueba que el núcleo acepta cada estado del curso."""
    rows, trajectory = _course((_one_unit(),))
    adapter, point = _gi()
    anchors, profile = adapter.anchors(CASE, point), adapter.profile(point)
    for state in trajectory.states:
        integration.check_blood_identity(state, anchors, profile)   # no lanza: el estado es coherente consigo mismo
    assert rows[-1]["missing_ml"] < 0.0, "y aun así la cuenta del CURSO dice otra cosa, que es la pregunta de esta capa"
