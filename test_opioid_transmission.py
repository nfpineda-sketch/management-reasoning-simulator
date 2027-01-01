"""Pruebas de `TD-983`: el interruptor, la tabla reproducida, la recuperación medida y los dos objetivos.

Cada prueba ejercita `test_opioid_transmission_analysis`, que **sólo lee**. Ninguna declara una fracción en un
perfil comprometido, ninguna toca `clinical_core/` y ninguna afirma revisión docente de nada.
"""
from __future__ import annotations

import dataclasses

import pytest

import test_opioid_transmission_analysis as an


# == A · el interruptor no es la fracción =======================================================================

def test_a1_el_campo_existe_y_nadie_comprometido_lo_declara():
    censo = an.field_census()
    assert censo["field_present"] and censo["default"] is None
    assert censo["registry_status"] == "provisional"
    assert censo["no_committed_profile_declares_it"], censo["committed_profiles_that_declare_the_fraction"]
    # La compuerta real: ningun perfil comprometido declara el cociente respiratorio tampoco, asi que el enlace
    # esta apagado en los once y la fraccion ni siquiera es alcanzable.
    assert censo["committed_profiles_that_declare_the_gate"] == []
    assert len(censo["committed_profiles"]) >= 11


def test_a2_el_nucleo_rechaza_la_fraccion_sin_la_compuerta():
    """Declarar la fraccion cuesta **dos** campos, y lo dice el propio invariante del nucleo."""
    refusal = an.gate_refusal()
    assert refusal["refused"] and refusal["error"] == "CoreInvariantError"
    assert "declared only with it" in refusal["message"]


def test_a3_la_precondicion_estructural_del_enlace_acota_a_tres_familias():
    """El enlace exige la candidata de mecanica respiratoria (P2T-5). Son tres de once, medido."""
    censo = an.field_census()
    con_mecanica = censo["committed_profiles_with_the_mechanics_candidate"]
    assert "opioid" in con_mecanica
    assert set(con_mecanica) <= set(censo["committed_profiles"])
    assert len(con_mecanica) < len(censo["committed_profiles"])


def test_a4_las_dos_identidades_bit_a_bit_de_la_enmienda():
    """`None` es la transmision completa, y la fraccion 0 reproduce el perfil comprometido.

    Las dos frases de la cabecera de `amendment_1.py` son ciertas y hablan de **bases distintas**. Confundirlas
    es lo que hace leer el estado comprometido como «fraccion 1 apagada» cuando en conducta es «fraccion 0».
    """
    for caso, por_orden in an.identity().items():
        for orden, entrada in por_orden.items():
            assert entrada["none_is_one_bit_for_bit"], (caso, orden)
            assert entrada["zero_is_the_committed_profile_bit_for_bit"], (caso, orden)
            assert entrada["committed_is_not_full_transmission"] or orden == "oxygen", (caso, orden)


def test_a5_el_perfil_comprometido_nunca_se_muta():
    """`_profile` devuelve otro objeto: el comprometido sale igual despues de pedir cada fraccion."""
    adapter, point = an._adapter()
    antes = dataclasses.asdict(adapter.profile(point))
    for share in an.measured_shares():
        an._profile(share)
    assert dataclasses.asdict(adapter.profile(point)) == antes


# == B · la tabla de la deuda, antes de cambiar nada ============================================================

def test_b1_la_tabla_de_td983_se_reproduce_en_el_caso_que_la_midio():
    fila = an.td983_table()["opioid_35m"]
    assert fila["naloxone"]["rr_at_the_order"] == pytest.approx(5.7067, abs=5e-4)
    assert fila["naloxone"]["rr_at_40"] == pytest.approx(14.8962, abs=5e-4)
    assert fila["naloxone"]["spo2_at_40"] == pytest.approx(80.0, abs=1e-9)
    assert fila["naloxone"]["compensated_at_40"] == pytest.approx(3.3323, abs=5e-4)
    assert fila["oxygen"]["spo2_at_40"] == pytest.approx(100.0, abs=1e-9)
    assert fila["oxygen"]["compensated_at_40"] == pytest.approx(0.0083, abs=5e-5)


def test_b2_el_segundo_caso_se_comporta_igual_en_especie():
    """La deuda lo afirmaba de los dos y lo habia medido en uno. Aqui se mide el otro."""
    tabla = an.td983_table()
    assert tabla["both_cases_behave_alike"]
    fila = tabla["opioid_67f"]
    assert not fila["naloxone"]["the_saturation_moved"]
    assert fila["naloxone"]["spo2_at_40"] == pytest.approx(84.0, abs=1e-9)
    assert fila["oxygen"]["spo2_at_40"] == pytest.approx(100.0, abs=1e-9)
    assert not fila["naloxone"]["the_compensated_moved"]


def test_b3_con_el_enlace_apagado_la_naloxona_devuelve_la_ventilacion_y_nada_mas():
    """El hecho de `TD-983`, dicho como mecanismo: la FR sube, el PaCO2 baja y la SpO2 no se entera."""
    for caso in an._cases():
        serie = an.course(caso, an.COMMITTED_PROFILE, "naloxone", 60)
        assert serie[40]["rr"] > serie[10]["rr"] + 1.0
        assert serie[40]["paco2"] < serie[10]["paco2"] - 1.0
        assert serie[40]["spo2"] == pytest.approx(serie[10]["spo2"], abs=1e-9)
        assert serie[40]["compensated"] == pytest.approx(serie[10]["compensated"], abs=1e-9)


# == C · que recupera la naloxona cuando el enlace esta declarado ===============================================

def test_c1_declarado_el_enlace_la_naloxona_si_recupera_la_saturacion():
    recuperacion = an.naloxone_recovery()
    for caso in an._cases():
        completa = recuperacion[caso]["1.0"]
        assert completa["the_saturation_recovers"]
        assert completa["spo2_gained_by_40"] > 10.0
        # La fraccion 0 es el control negativo: ni una decima, y la compensada queda ENTERA.
        assert not recuperacion[caso]["0.0"]["the_saturation_recovers"]
        assert recuperacion[caso]["0.0"]["spo2_gained_by_40"] == pytest.approx(0.0, abs=1e-9)
        assert recuperacion[caso]["0.0"]["compensated_fraction_remaining_at_120"] == pytest.approx(1.0, abs=1e-9)


def test_c1b_el_impulso_simpatico_decae_con_la_fraccion_sin_ningun_umbral():
    """Lo que `TD-983` dice que la naloxona no hace hoy, medido como **fraccion que queda**, no como «resuelto».

    La compensada decae asintoticamente: declararla «resuelta» exigiria un umbral, y aqui no se declara ninguno.
    Se comprueba el **orden** —mas transmision deja menos impulso— y se fijan las cifras publicadas.
    """
    recuperacion = an.naloxone_recovery()
    for caso in an._cases():
        restos = [recuperacion[caso][str(f)]["compensated_fraction_remaining_at_120"]
                  for f in (0.0, 0.015, 0.03, 0.06, 1.0)]
        assert all(b < a for a, b in zip(restos, restos[1:])), (caso, restos)
    varon = recuperacion["opioid_35m"]
    assert varon["0.06"]["compensated_fraction_remaining_at_120"] == pytest.approx(0.5347, abs=5e-4)
    assert varon["1.0"]["compensated_fraction_remaining_at_120"] == pytest.approx(2.79e-10, rel=0.05)


def test_c2_la_magnitud_de_la_recuperacion_es_la_de_la_fraccion():
    """Cuanta saturacion devuelve la reversion es **funcion de la fraccion**, no una propiedad del antidoto."""
    recuperacion = an.naloxone_recovery()["opioid_35m"]
    ganancias = [recuperacion[str(f)]["spo2_gained_by_40"] for f in (0.0, 0.015, 0.03, 0.06, 1.0)]
    assert all(b > a for a, b in zip(ganancias, ganancias[1:])), ganancias
    # Los numeros que el informe publica, fijados para que un cambio silencioso rompa la prueba.
    assert recuperacion["0.015"]["spo2_gained_by_40"] == pytest.approx(0.849, abs=5e-3)
    assert recuperacion["0.03"]["spo2_gained_by_40"] == pytest.approx(1.662, abs=5e-3)
    assert recuperacion["0.06"]["spo2_gained_by_40"] == pytest.approx(3.192, abs=5e-3)
    assert recuperacion["1.0"]["spo2_gained_by_40"] == pytest.approx(22.677, abs=5e-3)


def test_c3_a_120_minutos_la_lectura_no_cambia_de_signo():
    """El horizonte largo del encargo: lo de 60 minutos no era un transitorio."""
    recuperacion = an.naloxone_recovery()
    for caso in an._cases():
        for nombre in ("0.015", "0.03", "0.06", "1.0"):
            entrada = recuperacion[caso][nombre]
            assert entrada["spo2_at_120"] >= entrada["spo2_at_60"] - 1e-6
            assert entrada["spo2_at_120"] > entrada["spo2_at_the_order"]


def test_c4_la_saturacion_es_monotona_en_la_fraccion_en_los_dos_regimenes():
    """Mas transmision **baja** la del curso sin tratar y **sube** la de la reversion. Es el mismo coeficiente."""
    for caso, por_orden in an.monotone_in_the_fraction().items():
        assert por_orden["none"]["never_rises"], caso
        assert por_orden["naloxone"]["never_falls"], caso
        assert por_orden["none"]["last"] < por_orden["none"]["first"], caso
        assert por_orden["naloxone"]["last"] > por_orden["naloxone"]["first"], caso


def test_c5_la_consciencia_no_se_mueve_en_ninguna_fraccion():
    """Hallazgo declarado: la escalera de consciencia no acompana a la saturacion en esta familia.

    Es una medida, no un objetivo: se fija para que, si algun dia la consciencia **si** se mueve, la prueba lo
    diga en vez de que pase inadvertido.
    """
    for caso in an._cases():
        for share in an.measured_shares():
            niveles = {fila["consciousness_level"] for fila in an.course(caso, share, "none", 120)}
            assert len(niveles) == 1, (caso, share, sorted(niveles))


# == D · los dos objetivos sobre el mismo coeficiente ===========================================================

def test_d1_la_region_de_fd_p3_129_se_reproduce_por_biseccion():
    """El techo 0,060621 no se copia del documento: se vuelve a derivar de la simulacion."""
    objetivos = an.targets()
    comun = objetivos["the_common_region"]
    assert comun["reproduces_the_faculty_region"], comun["ceiling"]
    assert comun["binding_case"] == "opioid_35m"
    assert objetivos["opioid_35m"]["untreated_ceiling"] == pytest.approx(0.060621, abs=1e-6)
    assert objetivos["opioid_67f"]["untreated_ceiling"] == pytest.approx(0.233153, abs=1e-6)


def test_d2_en_el_techo_de_la_region_la_reversion_no_restituye():
    """Lo que un docente veria si se declarara el valor mas alto que la region aprobada admite."""
    entrada = an.targets()["opioid_35m"]
    assert entrada["naloxone_spo2_at_40_at_the_ceiling"] == pytest.approx(82.942, abs=5e-3)
    assert entrada["naloxone_spo2_at_40_at_the_ceiling"] < 85.0
    assert entrada["untreated_spo2_at_60_at_the_ceiling"] == pytest.approx(78.0, abs=1e-6)


def test_d3_los_dos_objetivos_no_se_cortan():
    """El resultado central: ninguna fraccion respeta la banda sin tratar **y** restituye la saturacion."""
    objetivos = an.targets()
    disjuntos = objetivos["the_two_targets_are_disjoint"]
    # Desde el 90 %% en adelante, en los dos casos a la vez.
    assert all(disjuntos[umbral] for umbral in (90.0, 92.0, 94.0)), disjuntos
    # Y en el caso que **ata** la region comun, ya desde el 85 %%.
    assert not objetivos["opioid_35m"]["recovery_floors"][85.0]["inside_the_untreated_target"]
    assert objetivos["opioid_35m"]["recovery_floors"][90.0]["fraction_required"] > \
        4.0 * objetivos["opioid_35m"]["untreated_ceiling"]


def test_d3b_la_brecha_residual_no_es_ventilatoria_y_la_hipoxemia_de_llegada_no_tiene_mecanismo():
    """*[`TD-2450`, 2027-01-01]* El mecanismo, que es mas fuerte que el borde de la region.

    `test_d3` dice que los dos objetivos no se cortan: un hecho sobre una region, y la region es CONDICIONAL
    (`TD-2453`). Esto dice por que ningun valor del coeficiente cierra la brecha, sin depender de ningun borde: en el
    techo de cada caso, con naloxona, el PaCO2 del minuto 40 esta por debajo del de llegada **y** por debajo de lo
    normal --la hipoventilacion esta revertida y de mas-- y la saturacion sigue por debajo del 90 %%. Una brecha que
    persiste cuando su supuesto motor ya desaparecio no es ventilatoria.

    Y la otra mitad: con el enlace apagado la saturacion no se aparta **ni una milesima** de la de llegada, en los dos
    regimenes y en cada minuto. La hipoxemia de llegada no tiene mecanismo en el modelo, y un enlace anclado al PaCO2
    de llegada puede apartarse de ella y volver, nunca explicarla.
    """
    medido = an.the_residual_gap_is_not_ventilatory()
    assert medido["cases"], "sin casos no mide nada"
    for caso, fila in medido["cases"].items():
        assert fila["ventilation_is_more_than_restored"] is True, (caso, fila)
        assert fila["and_the_saturation_is_still_hypoxaemic"] is True, (caso, fila)
        assert fila["with_the_link_off_the_saturation_never_leaves_the_arrival_value"] is True, (caso, fila)
        assert fila["paco2_after_naloxone_at_40"] < fila["arrival_paco2"], (caso, fila)
        assert "SYMMETRIC_RELATIVE_ALVEOLAR_LINK" in fila["the_link_is_relative_and_symmetric_by_declaration"]
        assert "arrival PaCO2" in fila["the_arrival_paco2_is_the_reference"]


def test_d3c_control_a_transmision_completa_la_misma_ventilacion_si_cierra_la_brecha():
    """El control NEGATIVO del anterior: la ventilacion del minuto 40 es **la misma** en las dos fracciones.

    Si la brecha del techo fuese ventilatoria, no podria cerrarse sin cambiar la ventilacion. A transmision completa el
    PaCO2 y la FR del minuto 40 son identicos a los del techo --la naloxona es la misma orden-- y la saturacion pasa de
    82,9 %% a 97,4 %%. Lo que separa los dos desenlaces es el COEFICIENTE, no la ventilacion; y por eso el mismo
    coeficiente arrastra el regimen sin tratar al 25 %%, fuera de la banda docente.
    """
    techo = an.targets()["opioid_35m"]["untreated_ceiling"]
    en_el_techo = an.course("opioid_35m", techo, "naloxone", 60)
    completa = an.course("opioid_35m", 1.0, "naloxone", 60)
    assert en_el_techo[40]["paco2"] == pytest.approx(completa[40]["paco2"], abs=1e-9)
    assert en_el_techo[40]["rr"] == pytest.approx(completa[40]["rr"], abs=1e-9)
    assert en_el_techo[40]["spo2"] < 90.0 < completa[40]["spo2"]
    # y el precio de esa misma fraccion en el regimen sin tratar, que es lo que los hace incompatibles
    assert an.course("opioid_35m", 1.0, "none", 60)[60]["spo2"] < an.UNTREATED_TARGET["band"][0]


def test_d4_uno_es_fuera_de_la_region_aprobada_y_viola_el_objetivo_docente():
    """La transmision completa mueve la saturacion; tambien saca al paciente sin tratar de [78, 88] %%."""
    fam = an._mods()[0]
    assert 1.0 > fam.TRANSMISSION_MATHEMATICAL_REGION[1]
    sin_tratar = an.course("opioid_35m", 1.0, "none", 60)[60]["spo2"]
    assert sin_tratar == pytest.approx(25.249, abs=5e-3)
    assert sin_tratar < an.UNTREATED_TARGET["band"][0]


# == E · el radio y la fila del oxigeno =========================================================================

def test_e1_el_radio_es_exactamente_la_pareja_del_opioide():
    radio = an.radius()
    assert radio["only_the_opioid_pair_changes"], radio["changed_cases"]
    assert radio["every_refusal_is_unchanged"], radio["refused"]
    assert radio["counts"]["unchanged"] >= 20


def test_e2_el_oxigeno_no_empeora_en_ninguna_fraccion():
    oxigeno = an.oxygen_is_not_worse()
    for caso in an._cases():
        assert oxigeno[caso]["every_share_keeps_the_oxygen_row"]
        for nombre in ("0.015", "0.03", "0.06", "1.0"):
            assert oxigeno[caso][nombre]["spo2_at_40"] == pytest.approx(100.0, abs=1e-9)
            assert oxigeno[caso][nombre]["compensated_at_120"] == pytest.approx(0.0, abs=1e-6)


def test_e3_la_compensada_residual_del_oxigeno_sube_y_se_declara():
    """No se tapa: con el enlace declarado el paciente llega al minuto 40 con algo mas de deuda."""
    entrada = an.oxygen_is_not_worse()["opioid_35m"]["1.0"]
    assert entrada["compensated_at_40"] > entrada["compensated_at_40_baseline"]
    assert entrada["compensated_at_40"] == pytest.approx(0.0147, abs=5e-5)
    assert entrada["compensated_at_40_baseline"] == pytest.approx(0.0083, abs=5e-5)


# == F · lo que esta capa exige de si misma =====================================================================

def test_f1_sin_problemas():
    assert an.problems() == []


def test_f2_la_decision_es_provisional_reversible_y_no_transfiere_aprobaciones():
    decision = an.DECISION
    assert decision["status"] == "PROVISIONAL_DEVELOPMENT_FINDING"
    assert "nada ejecutable cambió" in decision["reversible"]
    assert "FD-P3-129" in decision["why_the_mandate_does_not_delegate_it"]
    textos = " ".join(an.what_this_does_not_do())
    for exigido in ("COMMON_CORE_RUNTIME_AUTHORITY", "ratificación clínica", "nadie ha revisado",
                    "integración fisiológica"):
        assert exigido in textos, exigido


def test_f3_nada_de_esta_capa_escribe_en_el_arbol():
    """Sólo lectura, comprobado por el reloj de modificación de los módulos que toca."""
    import pathlib
    raiz = pathlib.Path(__file__).resolve().parent
    vigilados = [raiz / "clinical_core" / "derived.py", raiz / "clinical_core" / "amendment_1.py",
                 raiz / "runtime_shadow_families.py"]
    antes = {p: p.stat().st_mtime_ns for p in vigilados}
    an.problems()
    an.grid()
    assert {p: p.stat().st_mtime_ns for p in vigilados} == antes
