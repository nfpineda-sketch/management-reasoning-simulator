"""W1 y W3: la consciencia bidireccional, un solo mecanismo, y el costo del retraso desde la fisiología.

Lo que protege: que el nivel de llegada entre según su CAUSA y no siempre como piso; que un paciente cuya causa es
reversible pueda recuperarse por debajo de su nivel de llegada; que el mismo mecanismo sirva a las dos familias sin
una pieza propia para ninguna; y que el costo de retrasar el antídoto salga de la carga acumulada y **no** de una
penalización asociada al tiempo.

Lo que no protege: es una **lectura candidata**. No escribe el nivel del núcleo, no edita `clinical_core/` y ningún
testigo está calibrado ni aprobado.
"""
from __future__ import annotations

# La condición es el ESTADO REAL del linaje, no una variable de entorno. Mientras lo fue, estas pruebas se
# saltaban en toda corrida que no declarara la vista previa, también con la enmienda ya certificada, sin que
# nada lo dijera. Certificada la Enmienda 4 (2026-12-20) corren en cualquier corrida, con o sin el complemento
# de vista previa, y vuelven a saltarse solas en la certificación del sucesor siguiente.
import pytest


# PHASE2_AMENDMENT_5: el porton va por MARCA y no por `skipif`, porque un `skipif` se evalua al importar el modulo y
# la vista previa de certificacion instala su parche despues: asi estas mediciones se saltaban tambien con la vista
# previa puesta. La garantia no cambia; la comprobacion vive en `conftest._lineage_gated_marker`.
pytestmark = pytest.mark.lineage_gated

import test_core_bidirectional_consciousness as bc
import test_opioid_family_candidate as op


def _opioid(trajectory: str, horizon: int = 120):
    from clinical_core import opioid_migration as om
    anchors, profile = op.anchors_for("opioid_35m"), op.profile()
    states, _ = om.course(op.contributors(trajectory), anchors, profile, horizon)
    return states, anchors, profile


# -- A. el defecto estaba en la ATRIBUCIÓN, no en la dinámica ---------------------------------------------------
def test_a1_la_dinamica_del_nucleo_ya_era_bidireccional():
    """`encephalopathy.burden_after` relaja hacia arriba con tau_rise y hacia abajo con tau_clear desde siempre: la
    carga reversible siempre pudo bajar. Lo que no podía bajar era el compuesto, por el piso de llegada."""
    from clinical_core import encephalopathy as en
    profile = en.EncephalopathyProfile(burden_rise_tau=5.0, burden_clear_tau=20.0)
    assert en.burden_after(0.8, 0.0, 10.0, profile) < 0.8        # baja cuando la señal cae
    assert en.burden_after(0.0, 0.8, 10.0, profile) > 0.0        # y sube cuando la señal aparece


def test_a2_el_piso_de_llegada_del_nucleo_sigue_en_pie_y_es_el_defecto():
    """Se comprueba contra el núcleo, no se supone: el compuesto de hoy nunca baja de la categoría de llegada."""
    from clinical_core import systemic_consciousness as sc
    states, anchors, profile = _opioid("naloxone_appropriate")
    assert int(anchors.consciousness_level) == 2
    niveles = [sc.consciousness_level(state, anchors, profile) for state in states]
    assert min(niveles) == 2, "el núcleo no baja del nivel con el que llegó, pase lo que pase"


def test_a3_cada_causa_entra_por_donde_le_corresponde():
    states, anchors, profile = _opioid("naloxone_appropriate")
    primaria = bc.arrival_contribution(anchors, bc.PRIMARY_NEUROLOGIC)
    sistemica = bc.arrival_contribution(anchors, bc.REVERSIBLE_SYSTEMIC)
    farmaco = bc.arrival_contribution(anchors, bc.PHARMACOLOGIC)
    assert primaria["floor"] > 0 and primaria["initial_burden"] == 0
    assert sistemica["floor"] == 0 and sistemica["initial_burden"] > 0
    assert farmaco["floor"] == 0 and farmaco["initial_pharmacologic"] > 0
    assert primaria["floor"] == sistemica["initial_burden"] == farmaco["initial_pharmacologic"]
    with pytest.raises(bc.NotPartOfThisCandidate):
        bc.arrival_contribution(anchors, "METABOLIC")


def test_a4_una_causa_primaria_no_baja_del_nivel_escrito_del_caso():
    """La mitad que tiene que seguir igual: reanimar a un paciente no revierte un infarto cerebral. El piso es el
    nivel ESCRITO, y el compuesto puede bajar hasta él pero no por debajo.

    Y se ve algo correcto al pasar: con una causa primaria **y además** un depresor central declarado, la llegada
    lee más hondo que el piso (3 contra 2), porque un paciente con una lesión y además un opioide está peor que con
    cualquiera de los dos. Al revertirse el fármaco vuelve al piso y se queda ahí.
    """
    states, anchors, profile = _opioid("naloxone_appropriate")
    said = bc.reading(states, anchors, profile, cause=bc.PRIMARY_NEUROLOGIC)
    escrito = int(anchors.consciousness_level)
    assert min(row["level"] for row in said["rows"]) == escrito == 2
    assert said["final_level"] == escrito
    assert said["rows"][0]["level"] > escrito and said["rows"][0]["set_by"] == bc.PHARMACOLOGIC


# -- B. la recuperación, en las dos familias y con el mismo mecanismo ---------------------------------------------
def test_b1_el_opioide_revertido_recupera_por_debajo_de_su_llegada():
    said = bc.reading(*_opioid("naloxone_appropriate"), cause=bc.PHARMACOLOGIC)
    assert said["recovered_below_arrival"] is True
    assert said["final_level"] == 0
    assert said["core_final_level"] == 2, "y el núcleo sigue sin recuperarse, que es el defecto"


def test_b2_la_hemorragia_digestiva_tambien_recupera_con_el_mismo_mecanismo():
    """Y aquí el candidato y el núcleo COINCIDEN: los pacientes de GI llegan alerta, así que el piso nunca les
    mordía. El defecto nunca fue «la consciencia es unidireccional»: fue «un nivel de llegada es un piso permanente
    sea cual sea su causa», y sólo se ve en una familia que llega obnubilada."""
    states, anchors, profile = bc.late_rescue_states()
    said = bc.reading(states, anchors, profile, cause=bc.REVERSIBLE_SYSTEMIC,
                      minutes=(0, 60, 120, 150, 240, 300))
    assert said["worst_level"] >= 1 and said["final_level"] == 0 and said["recovered"] is True
    assert said["core_recovered"] is True
    assert [row["level"] for row in said["rows"]] == [row["core_level"] for row in said["rows"]]


def test_b3_no_hay_un_mecanismo_por_familia():
    """Lo que el encargo prohibió: la familia sólo declara la CAUSA del nivel de llegada, que es un hecho del caso.
    El compuesto, las constantes y las categorías son los mismos."""
    import pathlib
    source = pathlib.Path(bc.__file__).read_text()
    assert "gi_bleed" not in source.split("late_rescue_states")[0]        # ninguna familia en la física
    assert sorted(bc.CAUSES) == sorted([bc.PHARMACOLOGIC, bc.PRIMARY_NEUROLOGIC, bc.REVERSIBLE_SYSTEMIC])
    # Y las categorías y cortes son los del núcleo, no unos nuevos.
    from clinical_core import systemic_consciousness as sc
    rows = bc.series(*_opioid("naloxone_appropriate"), cause=bc.PHARMACOLOGIC, minutes=(0,))
    assert rows[0]["category"] in sc.CATEGORIES


def test_b4_el_canal_farmacologico_es_el_comun_y_no_uno_del_opioide():
    """`aux.central_availability` es el canal que la Enmienda 2 dejó declarado y sin conectar a la consciencia.
    Cualquier familia que deprima la disponibilidad lo usa igual."""
    assert bc.pharmacologic_impairment(1.0) == 0.0
    assert bc.pharmacologic_impairment(0.1) == 1.0
    assert 0.0 < bc.pharmacologic_impairment(0.6) < 1.0
    assert bc.pharmacologic_impairment(None) == 0.0          # una familia que no lo escribe no recibe nada
    with pytest.raises(bc.NotPartOfThisCandidate):
        bc.pharmacologic_impairment(0.5, witness="MEDIUM")


def test_b5_el_testigo_que_reproduce_el_nivel_escrito_es_LOW_y_queda_declarado():
    """Una decisión que la sensibilidad deja servida: de los tres testigos, sólo LOW lee la llegada en el nivel 2
    que el caso tiene escrito; los otros dos la leen en 3. Elegirlo es decisión docente."""
    states, anchors, profile = _opioid("naloxone_appropriate")
    niveles = {witness: bc.reading(states, anchors, profile, cause=bc.PHARMACOLOGIC,
                                   witness=witness)["arrival_level"] for witness in bc.PHARMACOLOGIC_WITNESSES}
    assert niveles["LOW"] == int(anchors.consciousness_level) == 2
    assert niveles["CENTER_REFERENCE"] == niveles["HIGH"] == 3


# -- C. W3: el costo del retraso sale de la fisiología acumulada ----------------------------------------------------
def test_c1_los_cinco_escenarios_se_distinguen_y_el_retraso_cuesta():
    """Precoz, tardía, insuficiente, recuperación y resedación, cada una con su número y ninguna con penalización:
    lo que separa a la tardía de la precoz es la carga que se acumuló mientras no se trataba."""
    tiempos = {}
    for name in ("naloxone_appropriate", "naloxone_late", "naloxone_insufficient", "naloxone_then_recurrence"):
        states, anchors, profile = _opioid(name)
        tiempos[name] = bc.minutes_to_recover(states, anchors, profile, cause=bc.PHARMACOLOGIC)
    assert tiempos["naloxone_appropriate"] == 21
    assert tiempos["naloxone_late"] == 62
    assert tiempos["naloxone_late"] > tiempos["naloxone_appropriate"] + 30, "el retraso cuesta, y se mide"
    assert tiempos["naloxone_insufficient"] is None, "la insuficiente no llega a recuperarse"
    # Y la resedación recupera y vuelve a caer.
    said = bc.reading(*_opioid("naloxone_then_recurrence"), cause=bc.PHARMACOLOGIC)
    assert said["final_level"] == 3 and tiempos["naloxone_then_recurrence"] == 21


def test_c2_el_costo_del_retraso_viene_de_la_carga_y_no_del_reloj():
    """La prueba de que no es una penalización: en el minuto en que la tardía sigue impedida, quien pone el nivel
    es la CARGA SISTÉMICA acumulada, no el fármaco —que ya se está revirtiendo— ni el tiempo."""
    states, anchors, profile = _opioid("naloxone_late")
    rows = bc.series(states, anchors, profile, cause=bc.PHARMACOLOGIC)
    fila = next(row for row in rows if row["minute"] == 60)
    assert fila["set_by"] == "SYSTEMIC_ENCEPHALOPATHY"
    assert fila["parts"]["PHARMACOLOGIC"] < fila["parts"]["SYSTEMIC_ENCEPHALOPATHY"]
    import pathlib
    source = pathlib.Path(bc.__file__).read_text()
    assert "penalty" not in source.lower() and "minutes_elapsed" not in source


# -- D. lo que la lectura candidata no hace -------------------------------------------------------------------------
def test_d1_no_escribe_el_nivel_del_nucleo_ni_edita_el_paquete():
    assert bc.WRITES_THE_CORE_LEVEL is False and bc.EDITS_THE_CORE is False
    said = bc.reading(*_opioid("naloxone_appropriate"), cause=bc.PHARMACOLOGIC)
    assert said["writes_the_core_level"] is False
    # El núcleo sigue diciendo lo suyo al lado, sin cambiar.
    assert said["core_arrival_level"] == 2 and said["core_final_level"] == 2
