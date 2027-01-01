"""Punto 6 del mandato del 2026-12-29 · el arnés de LAS DEMÁS FAMILIAS.

Lo que protege: que el criterio de alcanzabilidad **mida** y no se limite a elegir; que las dos precedencias del
mandato estén medidas y no citadas; que ninguna magnitud quede elegida, calibrada ni propuesta; que la capa no
escriba estado ni alcance ninguna pantalla; y que cada control negativo muerda **de uno en uno**, cada uno con su
control positivo.

Lo que NO protege: ningún modelo elegido, ninguna validación clínica, ninguna autoridad, ninguna promoción.

CÓMO SE CORRE DE VERDAD. El linaje activo (`PHASE2_AMENDMENT_7`) está en `CANDIDATE`, así que la compuerta rechaza
el núcleo y las series que lo leen quedan **saltadas** sin la vista previa de certificación:

    MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_7 python3.11 -m pytest -q -p no:cacheprovider \\
        -p test_core_certification_preview test_phase10_other_families.py
"""
from __future__ import annotations

import ast
import os
import pathlib

import pytest

import runtime_shadow_evidence as _rs

import test_phase10_other_families_analysis as of
from test_tree_sources import python_files

AQUI = pathlib.Path(__file__).resolve().parent
CAPAS = ("test_phase10_other_families_analysis.py", "test_phase10_other_families.py")

#: Las series que leen el núcleo quedan saltadas cuando el núcleo activo NO es utilizable: nunca verdes por
#: omisión. `TD-2950` (2027-01-01): esto **predecía** en vez de leer. La razón decía «el linaje activo está en
#: CANDIDATE» y nadie lo comprobaba: se deducía de que faltara la vista previa. Mientras la octava fue candidata la
#: frase era cierta por coincidencia; al certificarse, el linaje activo pasó a `CERTIFIED` **sin** vista previa y
#: estas series siguieron saltándose, de modo que la certificación integral contaba **51 omisiones por
#: configuración** --pruebas obligatorias que no corren-- con el motivo ya falso. Es el mismo defecto que `TD-2410`.
#: Ahora se LEE el veredicto del linaje, y la vista previa sigue sirviendo para el caso que es suyo: aceptar un
#: núcleo candidato. Si mañana se abre una enmienda nueva, el salto vuelve solo y con su razón medida.
_PREVIEW = os.environ.get("MRS_CORE_CERTIFICATION_PREVIEW", "").strip()
_VEREDICTO = _rs.core_lineage_verdict()
_NUCLEO_UTILIZABLE = bool(_PREVIEW) or bool(_VEREDICTO.get("ok"))
necesita_nucleo = pytest.mark.skipif(
    not _NUCLEO_UTILIZABLE,
    reason=(f"el núcleo activo no es utilizable: el linaje dice {_VEREDICTO.get('status')!r}"
            f" y falla {sorted(_VEREDICTO.get('failed') or ())}; esta serie exige MRS_CORE_CERTIFICATION_PREVIEW"))


# == A · la capa misma: qué es y qué no hace =======================================================================

def test_a1_la_capa_no_escribe_estado_y_no_edita_el_nucleo():
    """Una capa de medición calcula; un motor escribe. Medido por árbol sintáctico, no por texto."""
    ofensores = {}
    for nombre in CAPAS:
        arbol = ast.parse((AQUI / nombre).read_text(encoding="utf-8"))
        escrituras = [nodo for nodo in ast.walk(arbol)
                      if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name)
                      and nodo.func.id in {"ChannelDelta", "CoreState"}]
        if escrituras:
            ofensores[nombre] = len(escrituras)
    assert ofensores == {}, ofensores


def test_a2_control_positivo_del_detector_de_escrituras():
    """Sin esto, A1 no distinguiría «no escribe» de «el detector no detecta»."""
    arbol = ast.parse("ChannelDelta(Channel.K, 1.0)\n")
    escrituras = [nodo for nodo in ast.walk(arbol)
                  if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name)
                  and nodo.func.id in {"ChannelDelta", "CoreState"}]
    assert len(escrituras) == 1


def test_a3_el_censo_de_modulos_raiz_no_se_mueve():
    """Las dos capas llevan prefijo `test_`, así que el censo sellado sigue donde estaba."""
    import test_physiology_provenance as provenance
    assert provenance.reader_census()["application_root_modules"] == 370


def test_a4_ningun_modulo_de_la_aplicacion_importa_esta_capa():
    """La frontera medida: si alguien la cablea, esto cae el mismo día."""
    lectores = sorted(ruta.relative_to(AQUI).as_posix() for ruta in python_files(AQUI)
                      if ruta.relative_to(AQUI).parts[0] not in {".venv", ".claude"}
                      and not ruta.name.startswith("test_")
                      and "test_phase10_other_families" in ruta.read_text(encoding="utf-8"))
    assert lectores == [], lectores


def test_a5_la_capa_declara_los_seis_campos_del_punto_7():
    capa = of.TRANSITIONAL_LAYER
    esperados = ("1_destination_mechanism", "2_dependencies", "3_acceptance_criteria",
                 "4_certification_state", "5_integration_itinerary", "6_verifiable_retirement_plan")
    assert tuple(nombre for nombre in capa if nombre != "layer") == esperados
    for nombre in esperados:
        assert len(capa[nombre]) > 60, nombre
    # El plan de retiro tiene que ser COMPROBABLE: nombra las funciones cuya respuesta lo dispara.
    retiro = capa["6_verifiable_retirement_plan"]
    for funcion in ("the_two_readings_are_one_family", "supply_product_degeneracy", "vasodilatory_reserve_study"):
        assert funcion in retiro, funcion
        assert callable(getattr(of, funcion)), funcion


def test_a6_nada_elegido_y_declarado_como_tal():
    dicho = of.summary()
    assert dicho["chosen"] in of.DIRECTIONS
    assert all(dicho["nothing_chosen"].values()), dicho["nothing_chosen"]
    assert "ampliación de autoridad" in dicho["this_is_not"]
    assert len(dicho["this_layer_does_not"]) == 7


# == B · el censo y su criterio ====================================================================================

@necesita_nucleo
def test_b1_las_diez_direcciones_del_punto_6_estan_medidas():
    """*[2026-12-31, `TD-1701`]* Aqui iba `registered_adapters == 10` y `families_without_an_adapter ==
    ("renal_colic", "trauma")`. Las dos cifras **envejecieron** al integrarse la duodecima familia (`92cce6c8`): el
    adaptador del trauma quedo REGISTRADO, asi que los registrados pasaron de 10 a 11 y el trauma salio de la lista de
    familias sin adaptador. Ninguna de las dos era un defecto, y subir el 10 a 11 lo dejaria envejecer otra vez con la
    decimotercera.

    Lo que se pone en su lugar no es mas flojo, es mas estrecho, y protege **tres** cosas que el `== 10` mezclaba:

    1. el complemento **cierra** —registrados + sin adaptador == familias del banco—, que es una identidad y no un
       censo: si manana desapareciera un adaptador o una familia del banco, esta igualdad se rompe por si sola;
    2. los registrados **nunca bajan de 10**, que es la unica direccion en la que un movimiento seria una regresion;
    3. **registrado no es certificado**: los certificados son los que estan dentro del digesto del nucleo y siguen en
       6, y registrar la duodecima familia no movio esa cifra. El `== 10` de antes no distinguia las dos, y es
       exactamente la confusion que el mandato prohibe.
    """
    censo = of.direction_census()
    assert len(censo["directions"]) == 10
    assert censo["names_the_core_no_longer_declares"] == {}
    assert censo["couplings_the_core_no_longer_declares"] == {}
    import clinical_cases as cc
    import runtime_shadow_families as rsf
    assert censo["registered_adapters"] == len(rsf.REGISTERED_ADAPTERS) >= 10, "un adaptador registrado desaparecio"
    assert censo["bank_families"] == len(cc.FAMILIES)
    assert censo["registered_adapters"] + len(censo["families_without_an_adapter"]) == censo["bank_families"]
    assert set(censo["families_without_an_adapter"]) == set(cc.FAMILIES) - set(rsf.REGISTERED_ADAPTERS)
    # Y la distincion, medida y no supuesta: registrar no certifica.
    assert censo["certified_adapters"] == len(rsf.CERTIFIED_FAMILIES) == 6
    assert censo["certified_adapters"] < censo["registered_adapters"]
    assert set(rsf.CERTIFIED_FAMILIES) < set(rsf.REGISTERED_ADAPTERS)


@necesita_nucleo
def test_b2_el_criterio_elige_y_dice_con_que_cifra():
    """*[2026-12-30: el criterio no cambió; cambió su ENTRADA. Al declarar `paco2_mm_hg` en
    `laboratory_site.FIELDS` —el criterio de retiro que `TD-670` escribió para el tercer dominio de laboratorio—,
    la dirección de la insuficiencia respiratoria deja de estar `SIN_DONDE_ATERRIZAR` y pasa a `ALCANZABLE`, y con
    ella el criterio elige otra: declara 3 de 3 rutas de su entrada en un mismo paciente. El trabajo de la cadena de
    la conducción (Enmienda 6) **no se deshace**; lo que queda desfasado es la elección publicada en
    `docs/PHASE10_OTHER_FAMILIES.md` §4, y **re-elegir es una decisión docente** (`TD-833`). Medido en
    `test_phase12_families_analysis.publication_before_and_after`.]*"""
    eleccion = of.the_choice()
    assert eleccion["chosen"] == "insuficiencia_respiratoria_cuatro"
    assert "3 de 3" in eleccion["chosen_because"]
    # Y las cinco alcanzables son las que son, con su motivo de descarte para las cinco restantes.
    assert len(eleccion["reachable"]) == 5
    assert len(eleccion["rejected"]) == 5
    assert set(eleccion["rejected"].values()) == {of.NOT_SHARED, of.NO_ENTRY}
    assert of.NO_LANDING not in set(eleccion["rejected"].values()), "ya no queda ninguna sin dónde aterrizar"


@necesita_nucleo
def test_b3_control_negativo_g2_relajada_sola():
    """Relajar SÓLO «es una vía común» admite las tres direcciones de una familia, y ninguna otra cosa cambia."""
    base = of.direction_census()
    relajada = of.direction_census(("G2",))
    nuevas = set(relajada["reachable"]) - set(base["reachable"])
    assert nuevas == {"potasio_calcio_membrana", "trauma_balance_drenaje_control",
                      "colico_renal_infectado_control_fuente"}, nuevas
    # Las que fallaban por OTRA compuerta siguen fallando: la relajación muerde donde debe y no más.
    # *[2026-12-30: la insuficiencia respiratoria sale de esta lista porque desde hoy **ya no falla ninguna
    #   compuerta**: tiene dónde aterrizar. Quitarla de aquí no debilita el control —las dos que quedan siguen
    #   fallando por G3— y se comprueba aparte que está en la base.]*
    assert "insuficiencia_respiratoria_cuatro" in base["reachable"]
    for nombre in ("congestion_una_autoridad_por_canal", "colapso_especifico_y_concurrente"):
        assert nombre not in relajada["reachable"], nombre


@necesita_nucleo
def test_b4_control_negativo_g3_relajada_sola():
    """Relajar SÓLO «hay entrada en el banco» admite la congestión y el colapso, y nada más."""
    base = of.direction_census()
    relajada = of.direction_census(("G3",))
    nuevas = set(relajada["reachable"]) - set(base["reachable"])
    assert nuevas == {"congestion_una_autoridad_por_canal", "colapso_especifico_y_concurrente"}, nuevas


@necesita_nucleo
def test_b5_control_negativo_g4_relajada_sola():
    """Relajar SÓLO «hay dónde aterrizar» ya no admite a nadie, porque nadie falla por eso.

    *[2026-12-30: era la insuficiencia respiratoria la única que fallaba G4, y desde hoy tiene destino
    (`laboratory_site.paco2_mm_hg`). El control se conserva en los dos sentidos: con el campo quitado de una copia
    de `FIELDS`, G4 vuelve a morder y la dirección vuelve a `SIN_DONDE_ATERRIZAR`; eso se mide en
    `test_phase12_families_analysis.publication_before_and_after` y en `test_phase12_families.test_f4`.]*
    """
    base = of.direction_census()
    relajada = of.direction_census(("G4",))
    assert set(relajada["reachable"]) - set(base["reachable"]) == set()
    assert all(fila["gates"]["G4_aterrizaje"] for fila in base["directions"].values())
    # Y sigue siendo la que mejor declara su entrada en un mismo paciente, que es la lección del plan de retiro.
    fila = base["directions"]["insuficiencia_respiratoria_cuatro"]["entry_together"]
    assert fila["best_case_declares"] == fila["routes"] == 3


@necesita_nucleo
def test_b6_control_positivo_del_detector_de_nombres_obsoletos():
    """Un nombre del núcleo que no exista se DICE en vez de arrastrarse. Sin esto, B1 no mediría nada."""
    assert of._resolves("clinical_core.derived.oxygen_balance")
    assert not of._resolves("clinical_core.derived.un_nombre_que_no_existe")
    assert not of._resolves("clinical_core.un_modulo_que_no_existe.algo")


@necesita_nucleo
def test_b7_la_entrada_junta_es_lo_que_rompe_el_empate():
    """La cifra que elige: piezas de la entrada declaradas EN UN MISMO paciente, no rutas con algún caso."""
    censo = of.direction_census()["directions"]
    # Los vasopresores pasan las cuatro compuertas y pierden por esto: sus dos dependencias las declaran dos
    # pacientes DISTINTOS, de modo que la separación que la dirección pide no tiene en quién observarse.
    vaso = censo["vasopresores_llenado_tono_gasto_distribucion"]
    assert vaso["verdict"] == of.REACHABLE
    assert vaso["entry_together"]["best_case_declares"] == 1
    assert vaso["entry_together"]["routes"] == 2
    assert all(item["count"] == 1 for item in vaso["entry"].values())
    assert len(vaso["entry_together"]["cases_that_declare_the_most"]) == 2


# == C · precedencia 1 · la entrega de llegada antes que la reserva de extracción de GI =============================

@necesita_nucleo
def test_c1_con_el_producto_fijo_la_reserva_no_mueve_ningun_numero():
    fila = of.supply_product_degeneracy()
    assert fila["product"] == 1.0
    for reserva, celda in fila["with_the_product_held"].items():
        assert celda["deficit_identical"], reserva
        assert celda["debt_identical"], reserva
        assert celda["map_identical"], reserva


@necesita_nucleo
def test_c2_y_lo_unico_que_mueve_es_la_etiqueta_de_un_minuto():
    fila = of.supply_product_degeneracy()["with_the_product_held"]
    assert fila[1.0]["labels"] == ("ADEQUATE", "CRITICAL")
    for reserva in (2.0, 2.5, 3.0):
        assert fila[reserva]["labels"] == ("COMPENSATED", "CRITICAL"), reserva
        assert fila[reserva]["minutes_relabelled"] == 1, reserva


@necesita_nucleo
def test_c3_control_positivo_movido_el_producto_los_numeros_si_se_mueven():
    """Sin esto, C1 no distinguiría una degeneración estructural de una sonda que no hace nada."""
    movido = of.supply_product_degeneracy()["with_the_product_moved"]
    for reserva, celda in movido.items():
        assert celda["deficit_identical"] is False, reserva
        assert celda["last_deficit"] != celda["reference_last_deficit"], reserva


@necesita_nucleo
def test_c4_las_dos_parametrizaciones_son_el_mismo_producto():
    fila = of.the_two_parameterisations()
    assert fila["reserve_the_montage_declares"] == 2.5
    assert fila["they_are_the_same_product"] is True
    assert fila["the_band_is_written_as_ratio_over_reserve"] is True
    assert fila["band_midpoint_times_the_reserve"] == 0.85


@necesita_nucleo
def test_c5_la_mitad_que_va_primero_no_esta_declarada_donde_se_ejecuta():
    fila = of.what_the_registered_adapter_declares()["cases"]
    assert len(fila) == 2
    for caso, celda in fila.items():
        assert celda["arrival_delivery_ratio"] == 1.0, caso
        assert celda["declared"] == (), caso
        assert celda["extraction_reserve"] == 1.0, caso


@necesita_nucleo
def test_c6_las_tres_alternativas_van_con_su_clase_de_fundamento_y_ninguna_elegida():
    fila = of.reserve_alternatives()
    assert set(fila["alternatives"]) == {1.0, 2.5, 3.0}
    for reserva, celda in fila["alternatives"].items():
        assert celda["basis"] in of.EVIDENCE_CLASSES, reserva
        assert celda["numbers_it_moves"] == "ninguno", reserva
    assert "TBD" in fila["which_half_has_case_evidence"]


# == D · precedencia 2 · la reserva vasodilatadora =================================================================

@necesita_nucleo
def test_d1_cuantos_pacientes_distinguen_siquiera_las_tres_reglas():
    estudio = of.vasodilatory_reserve_study()
    a_60 = estudio["counts"][of.RESUSCITATION_MIN]["cases_where_the_three_rules_differ"]
    a_120 = estudio["counts"][of.ENCOUNTER_MIN]["cases_where_the_three_rules_differ"]
    assert estudio["counts"][of.RESUSCITATION_MIN]["cases_measured"] == 15
    assert (a_60["LOW"], a_60["CENTER_REFERENCE"], a_60["HIGH"]) == (0, 1, 4)
    assert (a_120["LOW"], a_120["CENTER_REFERENCE"], a_120["HIGH"]) == (2, 3, 6)
    assert estudio["chosen_reserve_rule"] is None


@necesita_nucleo
def test_d2_sin_desaturar_a_nadie_la_regla_cambia_una_sola_lectura():
    fila = of.reserve_rule_at_the_patients_own_saturation()
    assert fila["readings"] == 45
    assert fila["readings_where_the_rules_differ"] == 1
    (unica,) = fila["where"].values()
    assert unica["spread"] == 0.289563
    assert unica["any_above_the_patients_own_baseline"] is True


@necesita_nucleo
def test_d3_la_cadena_tiene_tres_eslabones_y_ninguno_elegido():
    fila = of.composition_rule_dependency()
    assert [eslabon["link"] for eslabon in fila["chain"]] == [1, 2, 3]
    assert fila["nothing_chosen"] is True
    assert "WEAKLY_IDENTIFIED" in fila["chain"][0]["state"]
    assert len(fila["rules_available"]["reserve"]) == 3
    assert len(fila["rules_available"]["composition"]) == 3


def test_d4_la_prohibicion_x1_dicha_donde_se_mide():
    assert "no deteriora por sí sola" in of.USED_RESERVE_IS_NOT_DETERIORATION
    assert "44 de 45" in of.USED_RESERVE_IS_NOT_DETERIORATION


# == E · la dirección elegida: la cadena de la conducción ==========================================================

@necesita_nucleo
def test_e1_el_banco_declara_tres_de_las_cuatro_cosas_en_los_cuatro_pacientes():
    fila = of.what_the_bank_declares_of_the_bradycardia()
    assert len(fila["cases"]) == 4
    assert fila["cases_declaring_the_cause"] == 4
    assert fila["cases_declaring_their_own_escape_rate"] == 4
    assert fila["cases_declaring_a_structural_block"] == 1
    assert fila["cases_declaring_a_potassium"] == 1


@necesita_nucleo
def test_e2_una_localizacion_de_bloqueo_declarada_donde_no_hay_bloqueo():
    fila = of.what_the_bank_declares_of_the_bradycardia()
    assert fila["distinct_block_locations"] == ("infranodal",)
    assert len(fila["declaring_a_location_without_a_block"]) == 3


@necesita_nucleo
def test_e3_dos_causas_farmacologicas_por_un_solo_canal():
    fila = of.the_two_pharmacological_causes_share_one_channel()
    assert fila["core_field_they_both_write"] == "anchors.beta_blockade"
    assert fila["pharmacological_causes"] == ("bb", "ccb")
    assert len(fila["calcium_is_the_definitive_action_of"]) == 3
    assert "glucagon" in fila["definitive_actions_by_name"]


@necesita_nucleo
def test_e4_las_dos_lecturas_del_potasio_son_una_sola_familia_de_dos_parametros():
    fila = of.the_two_readings_are_one_family()
    assert fila["both_match_the_same_form"] is True
    assert fila["the_ramp_moves_only_the_onset"] is True
    assert fila["the_membrane_moves_only_the_rate"] is True
    assert fila["ramp_shared_rate_per_mmol"] == [0.4]
    assert fila["membrane_shared_onset"] == [5.5]
    for fuente in ("ramp", "membrane"):
        for testigo, celda in fila[fuente].items():
            assert celda["worst_difference"] < 1e-12, (fuente, testigo)


def test_e5_control_positivo_de_la_familia_de_dos_parametros():
    """Sin esto, E4 no distinguiría «coinciden» de «la familia coincide con cualquier cosa»."""
    # Un parámetro equivocado NO coincide: la comparación de E4 tiene mordida.
    assert of.impairment_family(7.6, 5.5, 0.4) == pytest.approx(0.84)
    assert of.impairment_family(7.6, 5.5, 0.15, cap=False) == pytest.approx(0.315)
    assert of.impairment_family(7.6, 5.5, 0.4) != pytest.approx(of.impairment_family(7.6, 5.5, 0.15))
    # Y el tope sólo actúa donde debe.
    assert of.impairment_family(9.0, 5.5, 0.4) == 1.0
    assert of.impairment_family(9.0, 5.5, 0.4, cap=False) == pytest.approx(1.4)
    # El potasio normal no deteriora en ninguna pareja de la región.
    assert of.impairment_family(of.NORMAL_K_MMOL_L, 5.5, 0.4) == 0.0


def test_e6_la_pendiente_se_lee_como_el_potasio_al_que_se_detiene_la_conduccion():
    """La correspondencia uno a uno que convierte una magnitud infundable en una frase clínica."""
    assert of.complete_block_at(5.5, 0.4) == pytest.approx(8.0)
    assert of.complete_block_at(5.0, 0.4) == pytest.approx(7.5)
    assert of.complete_block_at(5.5, 0.15) == pytest.approx(12.166667, abs=1e-6)


@necesita_nucleo
def test_e7_la_region_deja_fuera_a_los_tres_testigos_de_la_membrana():
    fila = of.reach_region()
    assert fila["chosen"] is None
    assert fila["how_many_inside"] == 3 and fila["how_many_outside"] == 3
    assert set(fila["published_witnesses_inside"]) == {f"ramp:{w}" for w in ("LOW", "CENTER_REFERENCE", "HIGH")}
    assert set(fila["published_witnesses_outside"]) == {f"membrane:{w}" for w in ("LOW", "CENTER_REFERENCE", "HIGH")}
    # Y quedan fuera por la SEGUNDA condición, no por la primera: su inicio es correcto y su alcance no.
    for celda in fila["published_witnesses_outside"].values():
        assert celda["normal_potassium_stays_at_zero"] is True
        assert celda["reaches_complete_block_inside_the_channel"] is False


@necesita_nucleo
def test_e8_y_eso_dicho_en_potasio_es_una_frase_que_se_puede_discutir():
    """La traducción con la que la discrepancia publicada deja de ser un matiz de modelado."""
    fila = of.the_two_readings_are_one_family()
    assert fila["ramp"]["CENTER_REFERENCE"]["complete_block_at"] == pytest.approx(8.0)
    assert fila["membrane"]["HIGH"]["complete_block_at"] == pytest.approx(9.944444, abs=1e-6)
    assert fila["membrane"]["LOW"]["complete_block_at"] == pytest.approx(15.5)


@necesita_nucleo
def test_c7_la_tabla_de_la_familia_ancla_una_mitad_y_no_la_otra():
    """La razón MEDIDA del orden que el mandato fija: se cuentan filas, no se razona."""
    fila = of.which_half_the_family_evidence_anchors()
    assert fila["rows_in_the_table"] == 58
    assert len(fila["arrival_delivery_rows"]) == 8
    assert fila["extraction_reserve_rows"] == ()
    assert fila["the_reserve_has_no_row"] is True
    # Y no es que la tabla no hable de reservas: habla de diecisiete parámetros y la de extracción no está.
    assert len(fila["parameters_the_table_constrains"]) == 17
    assert "oxygen_extraction_reserve" not in fila["parameters_the_table_constrains"]
    assert "pump_reserve" in fila["parameters_the_table_constrains"]
