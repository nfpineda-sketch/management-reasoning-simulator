"""EL ALCANCE DE LA LECTURA: las pruebas de que la atribución se LEE y no se declara.

Cinco bloques, y cada uno contesta una cosa distinta:

  A · la tabla — los diecisiete observables, sus tres clases y la decisión docente de cada uno de los que no son
      de la clase (a). La clase se DERIVA de la clase de procedencia publicada, no se escribe aquí.
  B · el techo — con la evidencia que el escritor real del ancla produce, cuántos puede expresar la vía de lectura,
      y por qué no los demás. Antes eran tres **por construcción**; esta es la medición de qué cambió.
  C · el control negativo, uno por observable que ganó vía — se falsea el productor de cuatro maneras y la
      atribución tiene que CAMBIAR. Una vista que dijera «núcleo» pase lo que pase no mediría nada.
  D · que el dominio de presión no cambió — la `engine_of_state` del commit base se compila de su propia fuente y
      se EJECUTA contra la de hoy sobre los mismos estados.
  E · lo que no se tocó — ninguna autoridad, ninguna concesión, ninguna bandera, ninguna magnitud, y las dos
      vistas siguen sin importar nada del repositorio.

LO QUE ESTAS PRUEBAS NO AFIRMAN. Que ningún observable se transfirió. Levantar el techo de la lectura **no**
gobierna nada: la cifra de la sala se mide sobre encuentros reales y estas pruebas no la tocan.
"""
from __future__ import annotations

import ast
import pathlib

import pytest

import perfusion_view as qv
import physiology_view as pv
import test_observable_reach_analysis as reach

ROOT = pathlib.Path(__file__).resolve().parent


# == A · la tabla: las tres clases, derivadas y no escritas ======================================================
def test_a1_los_diecisiete_estan_y_cada_uno_en_una_sola_clase():
    from candidate_lab import bedside
    grupos = reach.by_class()
    todos = [key for keys in grupos.values() for key in keys]
    assert sorted(todos) == sorted(bedside.FIELD_KEYS)
    assert len(todos) == len(set(todos)) == 17, todos
    assert set(grupos) == set(reach.CLASSES)


def test_a2_la_clase_se_deriva_de_la_procedencia_publicada_y_no_de_una_lista():
    """Si la clase se escribiera a mano, cambiar la clase de procedencia de un campo no la movería. Se comprueba."""
    from candidate_lab import bedside
    for key, row in reach.per_observable().items():
        publicada = bedside.BY_KEY[key].provenance
        assert row["the_core_publishes"] == publicada
        esperada = (reach.CLASS_A if publicada == bedside.FROM_THE_CORE else
                    reach.CLASS_B if publicada == bedside.FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE else
                    reach.CLASS_C)
        assert row["class"] == esperada, (key, publicada, row["class"])
    assert "candidate_lab.bedside" in reach.HOW_THE_CLASS_IS_DERIVED


def test_a3_todo_campo_que_no_es_de_la_clase_a_nombra_su_decision_docente():
    """Las clases (b) y (c) **no se tocan**: se declaran, y una declaración sin la decisión nombrada no sirve."""
    for key, row in reach.per_observable().items():
        if row["class"] == reach.CLASS_A:
            continue
        decision = row["the_open_faculty_decision"]
        assert decision and isinstance(decision, str), key
        assert any(nombre in decision for nombre in ("C-D4", "GI-D3", "S-3", "ninguna decisión")), (key, decision)


def test_a4_la_clase_b_es_el_numero_del_nucleo_con_la_regla_de_etiqueta_del_heredado():
    """Las cuatro de la clase (b) son las cuatro etiquetas, y tres de ellas esperan la MISMA decisión, `C-D4`."""
    cuatro = reach.by_class()[reach.CLASS_B]
    assert cuatro == ("extremities", "mental_status", "peripheral_perfusion", "work_of_breathing")
    con_cd4 = [key for key in cuatro if "C-D4" in (reach.per_observable()[key]["the_open_faculty_decision"] or "")]
    assert sorted(con_cd4) == ["extremities", "mental_status", "peripheral_perfusion"]


def test_a5_el_registro_de_dominios_rechaza_por_nombre_a_los_que_no_tienen_dominio():
    """Lo que impide que esto sea una ampliación: se le PREGUNTA al registro, campo por campo."""
    import runtime_authority as ra
    con_dominio = {name for spec in ra.AUTHORITY_DOMAINS.values()
                   for name in tuple(spec.fields) + tuple(spec.derived_in_display)}
    #: Un campo SUELTO sólo es un dominio admisible cuando él solo ES el dominio de una especificación registrada.
    #: Hoy eso pasa con exactamente uno —el relleno capilar, cuyo dominio es `('crt',)`—, y se deriva, no se escribe.
    solos = {tuple(spec.fields)[0] for spec in ra.AUTHORITY_DOMAINS.values() if len(tuple(spec.fields)) == 1}
    assert solos == {"crt"}, sorted(solos)
    for key, row in reach.per_observable().items():
        rechazado, porque = row["the_registry_refuses_it_alone"], row["why_the_registry_refuses_it"]
        if key in solos:
            assert not rechazado and porque == "", key
            continue
        assert rechazado, key                      # ningún otro campo suelto es un dominio admisible
        assert porque, key
        if key not in con_dominio:
            assert ra.DOMAIN_NOT_REGISTERED in porque, (key, porque)
        elif key in {name for spec in ra.AUTHORITY_DOMAINS.values() for name in spec.derived_in_display}:
            assert ra.DERIVED_LABELS_ARE_NOT_OWNED in porque, (key, porque)


def test_a6_solo_dos_dominios_estan_registrados_y_solo_uno_esta_vivo():
    import runtime_authority as ra
    assert len(ra.AUTHORITY_DOMAINS) == 2
    vivos = [spec.domain_id for spec in ra.AUTHORITY_DOMAINS.values() if spec.live]
    assert vivos == [ra.PRESSURE_DOMAIN_ID]
    assert not ra.AUTHORITY_DOMAINS[ra.PERFUSION_DOMAIN_ID].live


# == B · el techo, medido con la evidencia que el escritor REAL produce ==========================================
def test_b1_la_evidencia_la_escribe_el_escritor_real_y_verifica_contra_su_verificador():
    """Si la evidencia fuera un diccionario escrito a mano, la medición no diría nada del repositorio."""
    import runtime_authority_session as session
    estado = reach.the_same_encounter_with_this_field_committed("hr")
    assert reach.the_evidence_verifies(estado) == []
    assert session.ANCHOR_TYPE == pv.ANCHOR_TYPE
    assert "advance_anchor" in reach.HOW_THE_EVIDENCE_IS_BUILT


def test_b2_el_escritor_del_ancla_no_impone_ningun_dominio():
    """El hallazgo que acota `TD-2602`: el ESCRITOR ya era genérico; lo que no lo era es su único sitio de llamada."""
    import runtime_authority_session as session
    for punto in ({"hr": 124.0}, {"crt": 4.2}, {"spo2": 93.0}, {"sbp": 88.0, "dbp": 54.0}):
        anchor = session.advance_anchor(None, reach._Site(), 12, dict(punto))
        assert session.anchor_problems(anchor) == [], punto
        assert sorted(anchor[pv.COMMITTED_POINT_KEY]) == sorted(punto), punto
        assert pv.covers({pv.PROVENANCE_ANCHOR_KEY: anchor}) == frozenset(punto), punto


def test_b3_la_cobertura_se_lee_del_ancla_y_no_de_una_lista_de_campos():
    estado = reach.the_same_encounter_with_this_field_committed("hr")
    assert pv.covers(estado) == frozenset({"hr"})
    assert pv.reach_problems(estado, "hr") == []
    assert pv.reach_problems(estado, "sbp") == [pv.REACH_NOT_COVERED]
    assert "advance_anchor" in pv.COMMITTED_POINT_IS_READ_NOT_ASSUMED
    assert pv.reach_of(estado, ("hr", "sbp"))["ceiling_is_structural"] is False


def test_b4_el_techo_subio_y_se_dice_de_cuanto_a_cuanto():
    """Antes del cambio la vía podía expresar exactamente los tres campos de `FIELDS`; ahora, los que la evidencia
    cubre. La cifra se deriva de la medición y no se escribe: lo que se fija aquí es que los tres siguen dentro y
    que hay al menos uno más."""
    techo = reach.the_ceiling()
    expresables = set(techo["fields_the_reading_path_can_express"])
    assert set(pv.FIELDS) <= expresables
    assert len(expresables) > len(pv.FIELDS), sorted(expresables)
    assert techo["ceiling"].endswith(f"/ {len(reach.per_observable())}")
    for key, row in techo["per_field"].items():
        assert row["the_evidence_verifies"], key
        if not row["the_reading_path_can_express_it"]:
            assert row["why_it_cannot"], key
            assert row["reach_problems_with_the_evidence_in_place"], key


def test_b5_el_relleno_capilar_lo_expresa_su_propia_vista_con_su_propia_etiqueta():
    """El cuarto observable del itinerario gana vía de lectura, **no** autoridad: su concesión sigue sin activar."""
    estado = reach.the_same_encounter_with_this_field_committed("crt")
    assert qv.engine_of_state(estado, "crt") == qv.CERTIFIED_AUTHORITY == "CERTIFIED_DEVELOPMENT_PERFUSION_AUTHORITY"
    assert pv.engine_of_state(estado, "crt") == pv.CERTIFIED_DOMAIN_AUTHORITY
    assert pv.CERTIFIED_AUTHORITY not in (qv.engine_of_state(estado, "crt"), pv.engine_of_state(estado, "crt"))
    from perfusion_authority import requirements as pr
    estado_de_la_concesion = pr.status()
    assert estado_de_la_concesion["permits_is_still_false"]
    assert estado_de_la_concesion["faculty_pending"], "las decisiones docentes siguen abiertas"


def test_b6_los_que_no_se_pueden_expresar_lo_son_por_el_valor_y_no_por_una_lista():
    """Las dos razones medidas, y ninguna es una lista blanca: una palabra no puede llevar su procedencia dentro, y
    el laboratorio **no está** en el observable."""
    techo = reach.the_ceiling()
    for key, row in techo["per_field"].items():
        if row["the_reading_path_can_express_it"]:
            continue
        assert not row["the_live_value_is_a_number"], key
        esperada = (reach.WHY_THE_LABORATORY_IS_OUT_OF_REACH if not row["present_in_the_observable"]
                    else reach.WHY_A_WORD_IS_OUT_OF_REACH)
        assert row["why_it_cannot"] == esperada, key
        assert pv.REACH_LIVE_NOT_A_NUMBER in row["reach_problems_with_the_evidence_in_place"], key


def test_b7_un_valor_que_no_es_un_numero_no_recibe_procedencia_inventada():
    """La razón de B6, en el portador: `carry()` devuelve tal cual lo que no puede llevar su motor dentro."""
    for valor in ("Warm", "Alert", None, True, False, "Room air"):
        llevado = pv.carry(valor, engine=pv.CERTIFIED_DOMAIN_AUTHORITY, field="extremities", reader="x")
        assert llevado is valor or llevado == valor
        assert pv.engine_of(llevado) is None, valor


def test_b8_la_medicion_no_se_sostiene_sola_y_lo_dice():
    assert reach.problems() == []


# == C · el control negativo, uno por observable que ganó vía ====================================================
def test_c1_hay_un_control_negativo_por_cada_observable_expresable():
    controles, techo = reach.negative_controls(), reach.the_ceiling()
    assert sorted(controles["per_field"]) == sorted(techo["fields_the_reading_path_can_express"])
    assert controles["how_many"] == len(techo["fields_the_reading_path_can_express"])


def test_c2_falsear_el_productor_cambia_la_atribucion_en_las_cuatro_direcciones():
    """Las cuatro falsificaciones rompen eslabones distintos de la cadena de evidencia y las cuatro tienen que
    devolver el motor heredado. Si alguna no lo hiciera, la vista estaría declarando en vez de leyendo."""
    controles = reach.negative_controls()
    assert controles["all_of_them_change"]
    for key, row in controles["per_field"].items():
        assert row["with_the_evidence"] != pv.LEGACY_ENGINE, key
        assert sorted(row["with_the_producer_falsified"]) == sorted(reach.FALSIFICATIONS), key
        for how, answer in row["with_the_producer_falsified"].items():
            assert answer == pv.LEGACY_ENGINE, (key, how, answer)


def test_c3_el_control_del_control_una_vista_que_no_leyera_lo_fallaria():
    """El control positivo del control negativo: una `engine_of_state` que devolviera siempre la autoridad pasaría
    la primera mitad de C2 y reventaría la segunda. Se construye y se comprueba que revienta."""
    def siempre_el_nucleo(state, field):
        return pv.CERTIFIED_DOMAIN_AUTHORITY

    clean = reach.the_same_encounter_with_this_field_committed("hr")
    assert siempre_el_nucleo(clean, "hr") != pv.LEGACY_ENGINE
    falseado = reach.falsify(clean, "hr", "the_encounter_carries_no_anchor")
    assert siempre_el_nucleo(falseado, "hr") != pv.LEGACY_ENGINE          # no cambia: no mide nada
    assert pv.engine_of_state(falseado, "hr") == pv.LEGACY_ENGINE         # la de verdad, sí


def test_c4_cada_falsificacion_deja_su_razon_con_nombre():
    """Un campo que vuelve al heredado dice POR QUÉ. Un silencio no se puede auditar."""
    clean = reach.the_same_encounter_with_this_field_committed("hr")
    esperado = {
        "the_value_in_the_state_is_not_the_one_committed": pv.REACH_VALUE_DIFFERS,
        "the_anchor_is_of_another_minute": pv.REACH_ANOTHER_MINUTE,
        "the_committed_point_does_not_cover_the_field": pv.REACH_NOT_COVERED,
        "the_encounter_carries_no_anchor": pv.REACH_NO_ANCHOR,
    }
    for how, razon in esperado.items():
        problemas = pv.reach_problems(reach.falsify(clean, "hr", how), "hr")
        assert razon in problemas, (how, problemas)
    with pytest.raises(ValueError):
        reach.falsify(clean, "hr", "una manera que nadie declaró")


def test_c5_la_atribucion_no_es_una_tabla_y_governance_of_lo_dice_con_su_razon():
    clean = reach.the_same_encounter_with_this_field_committed("hr")
    respuesta = pv.governance_of(clean, "hr")
    assert respuesta["engine"] == pv.CERTIFIED_DOMAIN_AUTHORITY
    assert respuesta["attributable"] and respuesta["why_not"] == ()
    assert respuesta["verdict"] == pv.GOVERNED_BY_A_CERTIFIED_AUTHORITY
    assert respuesta["in_this_views_own_domain"] is False
    assert respuesta["grant_id"] and respuesta["committed_minute"] == clean["sim_time"]
    assert respuesta["the_field_was_owned_this_turn"] is None      # sin informe no se afirma nada
    assert respuesta["the_legacy_write_was_refused"] is None
    sin = pv.governance_of(reach.falsify(clean, "hr", "the_encounter_carries_no_anchor"), "hr")
    assert sin["engine"] == pv.LEGACY_ENGINE and sin["why_not"] == (pv.REACH_NO_ANCHOR,)
    assert sin["verdict"] == pv.GOVERNED_BY_THE_LEGACY_ENGINE and sin["says"] == pv.SAYS[pv.LEGACY_ENGINE]


def test_c6_governance_of_lee_el_informe_del_turno_cuando_se_lo_dan():
    """La segunda evidencia: las escrituras heredadas que la capa RECHAZÓ, con su marco de pila real."""
    clean = reach.the_same_encounter_with_this_field_committed("sbp")
    informe = {"ownership": {"granted": True, "domain_id": "pressure", "fields": ["sbp", "dbp"],
                             "derived": ["map"]},
               "refused": [{"field": "sbp", "how": "__setitem__", "value": 7,
                            "written_from": "family_engine.py::_surface:1234"}]}
    respuesta = pv.governance_of(clean, "sbp", report=informe)
    assert respuesta["the_field_was_owned_this_turn"] is True
    assert respuesta["the_legacy_write_was_refused"] is True
    assert respuesta["legacy_write_sites"] == ("family_engine.py::_surface:1234",)
    assert pv.owned_in_the_turn(informe) == frozenset({"sbp", "dbp", "map"})
    assert pv.owned_in_the_turn({"ownership": {"granted": False, "fields": ["sbp"]}}) == frozenset()
    assert pv.owned_in_the_turn(None) == frozenset()
    otro = pv.governance_of(clean, "dbp", report=informe)
    assert otro["the_field_was_owned_this_turn"] is True and otro["the_legacy_write_was_refused"] is False


def test_c7_la_clave_del_informe_es_la_que_la_capa_usa_de_verdad():
    import substitution_site as sub
    assert pv.SUBSTITUTION_REPORT_KEY == sub.REPORT_KEY
    assert pv.turn_report_of(None) is None
    assert pv.turn_report_of({}) is None
    assert pv.turn_report_of({sub.REPORT_KEY: {"ownership": {}}}) == {"ownership": {}}


# == D · que el dominio de presión no cambió, ejecutando la vía anterior =========================================
def test_d1_la_via_anterior_y_la_de_hoy_coinciden_en_el_dominio_de_presion():
    """No es una promesa: la `engine_of_state` del commit base se compila de su fuente y se EJECUTA."""
    medido = reach.the_pressure_domain_is_unchanged()
    if not medido["compared"]:
        pytest.skip(f"el commit base no está disponible en este árbol: {medido['why']}")
    assert medido["disagreements_in_the_pressure_domain"] == (), medido["disagreements_in_the_pressure_domain"]
    assert medido["answers_compared"] > 1000


def test_d2_toda_discrepancia_es_un_campo_que_ANTES_no_se_podia_expresar():
    """Y son exactamente ésas: la vía anterior decía el heredado y la de hoy nombra una autoridad. Ninguna va al
    revés, porque eso sería haber perdido una atribución que ya existía."""
    medido = reach.the_pressure_domain_is_unchanged()
    if not medido["compared"]:
        pytest.skip(f"el commit base no está disponible en este árbol: {medido['why']}")
    for fila in medido["disagreements"]:
        assert fila["before"] == pv.LEGACY_ENGINE, fila
        assert fila["after"] == pv.CERTIFIED_DOMAIN_AUTHORITY, fila
        assert fila["field"] not in pv.FIELDS, fila


def test_d3_el_eje_publicado_de_motores_no_se_movio():
    """La etiqueta genérica vive APARTE: `ENGINES`, `SAYS` y `PROVENANCE_OF_ENGINE` son byte por byte los de antes."""
    import test_physiology_provenance as provenance
    assert pv.ENGINES == (pv.LEGACY_ENGINE, pv.COMMON_CORE_SHADOW, pv.CERTIFIED_AUTHORITY)
    assert pv.CERTIFIED_DOMAIN_AUTHORITY not in pv.ENGINES
    assert pv.CERTIFIED_DOMAIN_AUTHORITY not in dict(pv.PROVENANCE_OF_ENGINE)
    assert pv.CERTIFIED_DOMAIN_AUTHORITY not in dict(pv.SAYS)
    for engine in pv.ENGINES:
        assert engine in provenance.ENGINES, engine
    assert provenance.CERTIFIED_ENGINES == (provenance.CERTIFIED_AUTHORITY,)
    assert pv.CERTIFIED_DOMAIN_AUTHORITY not in provenance.ENGINES
    # y la procedencia de la etiqueta genérica es **la que ya existía**: no se añadió ninguna al eje
    assert pv.REACH_PROVENANCE_OF_ENGINE[pv.CERTIFIED_DOMAIN_AUTHORITY] in provenance.PROVENANCE
    assert pv.REACH_PROVENANCE_OF_ENGINE[pv.CERTIFIED_DOMAIN_AUTHORITY] == \
        pv.PROVENANCE_OF_ENGINE[pv.CERTIFIED_AUTHORITY]


def test_d4_las_dos_vistas_dan_la_misma_razon_de_alcance_sobre_los_mismos_estados():
    """La regla está escrita dos veces porque ninguna vista puede importar a la otra (una guarda por AST se lo
    prohíbe). Que las dos copias digan lo mismo no se promete: se comprueba sobre los mismos estados."""
    for key in reach.per_observable():
        clean = reach.the_same_encounter_with_this_field_committed(key)
        estados = [clean] + [reach.falsify(clean, key, how) for how in reach.FALSIFICATIONS]
        estados += [{"observable": {key: 1}, "sim_time": 1}, {"sim_time": 1}, object()]
        for estado in estados:
            assert pv.reach_problems(estado, key) == qv.reach_problems(estado, key), (key, estado)


def test_d5_la_etiqueta_del_motor_es_lo_unico_que_FIELDS_decide():
    """`FIELDS` ya no decide si un campo se puede atribuir; decide qué etiqueta sale. Las dos cosas, comprobadas."""
    for key in reach.per_observable():
        clean = reach.the_same_encounter_with_this_field_committed(key)
        if pv.reach_problems(clean, key):
            continue
        esperada = pv.CERTIFIED_AUTHORITY if key in pv.FIELDS else pv.CERTIFIED_DOMAIN_AUTHORITY
        assert pv.engine_of_state(clean, key) == esperada, key
        assert pv.reach_of(clean, (key,))["the_engine_label_this_view_gives"][key] == esperada, key


# == E · lo que no se tocó =======================================================================================
def test_e1_ninguna_autoridad_se_amplio_y_ninguna_bandera_se_movio():
    import runtime_shadow as rs
    import substitution_site as sub
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert sub.mode({}) == sub.MODE_OFF
    assert pv.mode({}) == pv.MODE_OFF and pv.mark_mode({}) == pv.MARK_OFF
    assert qv.mode({}) == qv.MODE_OFF
    assert pv.COMMON_VIEW_READERS == frozenset() and qv.COMMON_VIEW_READERS == frozenset()
    assert pv.UNROUTED_DOMAIN_READERS_REMAIN and qv.UNROUTED_DOMAIN_READERS_REMAIN
    assert pv.common_view_problems("app.py::_vitals_cells")
    dicho = reach.what_this_does_not_do()
    assert any("COMMON_CORE_RUNTIME_AUTHORITY" in linea for linea in dicho)
    assert any("ningún observable se transfirió" in linea for linea in dicho)


def test_e2_las_dos_vistas_siguen_sin_importar_nada_del_repositorio():
    """Si una importara el núcleo, el registro de dominios o la capa de la Fase 3 sería un cruce nuevo."""
    for modulo in (pv, qv):
        fuente = pathlib.Path(modulo.__file__).read_text(encoding="utf-8")
        importados = set()
        for node in ast.walk(ast.parse(fuente)):
            if isinstance(node, ast.Import):
                importados.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                importados.add(node.module.split(".")[0])
        assert importados <= {"__future__", "os", "types", "typing", "streamlit"}, (modulo.__name__,
                                                                                   sorted(importados))


def test_e3_la_vista_nunca_devuelve_el_valor_del_nucleo_comun_a_un_lector():
    """La regla 3 de las dos vistas sigue entera: el valor del lector es el heredado, con el alcance o sin él."""
    clean = reach.the_same_encounter_with_this_field_committed("sbp")
    lector = sorted(pv.ROUTED_READERS)[0]
    for environ in ({}, {pv.SWITCH: "routed"}):
        valor = pv.pressure_for(clean, "sbp", lector, None, environ)
        assert valor == clean["observable"]["sbp"]
    assert pv.compare("sbp", 88, 91, reader=lector)["shown_to_the_reader"] == pv.LEGACY_ENGINE
    assert pv.compare("sbp", 88, 91, reader=lector)["certified"] is False


def test_e4_no_se_registro_ningun_dominio_ni_se_eligio_ninguna_magnitud():
    """El diff de esta línea no toca el registro de dominios, el núcleo, el lector ni `family_engine.py`."""
    import subprocess
    done = subprocess.run(["git", "diff", "--name-only", "3510e29baffb92c19617161b4cc8a31d4706636a..d64ad64b9ace047cf1d7fc5d0d0f3173f6b73837"],
                          cwd=str(ROOT), capture_output=True, text=True)
    if done.returncode != 0:
        pytest.skip(f"el commit base no está disponible en este árbol: {done.stderr.strip()[:200]}")
    tocados = [name for name in done.stdout.split() if name]
    prohibidos = ("clinical_core/", "family_parser.py", "active_order_context.py", "family_engine.py",
                  "clinical_cases.py", "cognitive_generator.py", "validation/", "runtime_authority.py",
                  "runtime_authority_session.py", "substitution_site/")
    for name in tocados:
        for prefijo in prohibidos:
            assert not name.startswith(prefijo), (name, prefijo)


def test_e5_el_estado_de_la_medicion_viaja_con_cada_estructura():
    assert reach.PROPOSED.startswith("OBSERVABLE_READING_REACH_MEASUREMENT")
    assert reach.the_ceiling()["status"] == reach.PROPOSED
    assert reach.negative_controls()["status"] == reach.PROPOSED
    assert "no es la cifra de observables que el núcleo gobierna" in reach.the_ceiling()["what_the_ceiling_is_not"]
