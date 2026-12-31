"""La SEXTA familia: que la elección sale de la medición y que la familia estrena lo que dice estrenar.

CADA ASERCIÓN CON SU CONTROL. Una prueba que pasa con el código roto no protege nada, así que aquí cada afirmación va
con la medición contraria al lado: el estreno se comprueba contra una corrida que **no** lo hace, la separación de las
dos consecuencias contra las ablaciones que quitan cada una, la frontera de la demanda contra la reserva bajo la que
no alcanza nada, y las negativas del núcleo se **provocan** en vez de afirmarse.

LO QUE ESTAS PRUEBAS NO AFIRMAN. Que la fisiología sea correcta, que alguna magnitud esté bien elegida o que algo de
esto esté aprobado. Ninguna persona docente ha revisado ninguna trayectoria de esta familia.
"""
from __future__ import annotations

import json
import pathlib

import pytest

from clinical_core.state import CoreInvariantError
from phase5_families import arrival
from phase5_families import febrile_infection as fe
from phase5_families import sixth_census as sx
from test_lineage_gate import lineage_gate  # noqa: F401

#: Las cifras de la compuerta de la secuencia única que el repositorio ya publica, para comprobarlas y no repetirlas.
#: Fuente: docs/PHASE3_NEXT_FAMILY_OPPORTUNITY.md §3.
PUBLISHED_GATE = {"acs": 0, "anaphylaxis": 3, "asthma": 3, "bradycardia": 2, "gi_bleed": 2, "hypoglycemia": 1,
                  "opioid": 2, "pneumonia": 2, "pulmonary_edema": 2, "pulmonary_embolism": 1, "renal_colic": 1,
                  "trauma": 3}
#: La huella de los cursos de la sala en las doce familias, medida sobre el árbol base ANTES de añadir nada de esta
#: etapa. Es la medición —no la afirmación— de que esta etapa no cambia el comportamiento vigente.
BASE_ROOM_COURSES_DIGEST = "e3fe5c9e1f12398030744a877c84744dff900486dffb31c2eb3e9fcdf369c7fb"


# -- A · la elección sale de la medición ----------------------------------------------------------------------------

def test_a1_la_familia_declarada_es_la_que_la_medicion_elige():
    found = sx.the_sixth()
    assert found["chosen"] == found["declared"] == "pneumonia", found
    assert found["the_declaration_matches_the_measurement"] is True


def test_a2_el_orden_lo_decide_el_numero_de_acoplamientos_estrenados_y_no_el_banco():
    """El control: la ganadora estrena **más** que las otras candidatas, y la diferencia es la que decide."""
    found = sx.the_sixth()
    counts = {name: len(found["premieres_per_candidate"][name]) for name in found["candidates_in_order"]}
    assert counts["pneumonia"] == 3, counts
    assert all(value == 1 for name, value in counts.items() if name != "pneumonia"), counts
    assert found["candidates_in_order"][0] == "pneumonia"
    assert set(found["premieres_per_candidate"]["pneumonia"]) == {"systemic_stress", "oxygen_demand",
                                                                  "respiratory_distress"}


def test_a3_cada_descarte_lleva_su_cifra_y_la_compuerta_reproduce_lo_publicado():
    found = sx.the_sixth()
    rejected = found["rejected"]
    assert rejected["renal_colic"]["why"] == "LA_COMPUERTA_DE_LA_SECUENCIA_UNICA_LA_RECHAZA"
    assert rejected["acs"]["why"] == "LA_COMPUERTA_DE_LA_SECUENCIA_UNICA_LA_RECHAZA"
    assert rejected["pulmonary_embolism"]["why"] == "LA_COMPUERTA_DE_LA_SECUENCIA_UNICA_LA_RECHAZA"
    assert rejected["bradycardia"]["why"] == "NO_ESTRENA_NINGUN_MECANISMO_COMUN"
    assert sorted(name for name, row in rejected.items() if row["why"] == "YA_MIGRADA") == sorted(sx.MIGRATED)


@pytest.mark.parametrize("family,distinct", sorted(PUBLISHED_GATE.items()))
def test_a4_la_compuerta_medida_aqui_es_la_misma_que_el_repositorio_publica(family, distinct):
    """Si una cifra se moviera, la elección se habría hecho sobre una medición vieja."""
    assert sx.gate_row(family)["distinct_courses"] == distinct


def test_a5_la_lista_de_acoplamientos_sin_estreno_no_esta_obsoleta():
    """El control que convierte la cita en evidencia: un nombre citado que el núcleo ya no declare se dice.

    Y el control **positivo**, sin el cual la aserción de arriba pasaría igual con la comprobación muerta: con un
    nombre inventado, la misma función lo denuncia.
    """
    invented = sx.never_fired(cited=("collapse", "a_coupling_the_core_does_not_declare"))
    assert invented["cited_names_the_core_no_longer_declares"] == ("a_coupling_the_core_does_not_declare",)
    found = sx.never_fired()
    assert found["cited_names_the_core_no_longer_declares"] == ()
    assert found["premiered_by_the_fifth_family"] == "vasodilatory_burden"
    assert set(found["without_a_premiere_today"]) == {"collapse", "oxygen_demand", "preload_congestion",
                                                      "respiratory_distress", "systemic_stress"}


def test_a6_el_nucleo_dice_de_si_mismo_que_la_fiebre_es_el_factor_de_demanda_que_dejo_abierto():
    """La premisa de esta familia, leída del núcleo y no afirmada por el documento."""
    found = sx.demand_candidate_input()
    assert found["the_core_names_the_factor_tbd"] is True
    assert found["the_core_names_fever_among_them"] is True


def test_a7_el_nucleo_declara_sus_entradas_de_estres_como_UNSET_y_el_banco_sólo_numera_dos():
    found = sx.stress_candidate_inputs()
    assert all("UNSET" in row["the_core_says"] for row in found["inputs"].values())
    numbered = sorted(name for name, row in found["inputs"].items() if row["the_bank_authors_a_number"])
    assert numbered == ["glucose_to_stress", "temperature_to_stress"]
    assert found["inputs"]["pain_to_stress"]["the_bank_authors_a_number"] is False
    assert "no family writer exists" in found["no_family_writer"]


def test_a8_solo_dos_familias_del_banco_escriben_una_fiebre_y_las_dos_estaban_sin_migrar():
    import clinical_cases
    febrile = sorted(name for name in clinical_cases.FAMILIES if sx.bank_row(name)["febrile"])
    assert febrile == ["pneumonia", "renal_colic"]
    assert not set(febrile) & set(sx.MIGRATED)


def test_a9_dos_acoplamientos_sin_estreno_no_tienen_entrada_que_una_familia_pueda_alimentar():
    """Proponer una familia por ellos sería proponerla por algo que ninguna familia escribe."""
    found = sx.candidate_inputs()
    assert sorted(found["without_a_candidate_input"]) == ["collapse", "preload_congestion"]
    assert sorted(found["with_a_candidate_input"]) == ["oxygen_demand", "respiratory_distress", "systemic_stress"]


# -- B · la familia estrena lo que dice estrenar ---------------------------------------------------------------------

@pytest.mark.parametrize("case_id", fe.CASES)
def test_b1_el_nucleo_nombra_los_dos_acoplamientos_nuevos_en_su_propia_procedencia(case_id):
    """No basta con que un valor se mueva: el acoplamiento está estrenado cuando el núcleo firma el minuto."""
    found = fe.the_premiere(case_id)
    assert "oxygen_demand" in found["couplings_the_core_names_in_the_provenance"], found
    assert "systemic_stress" in found["couplings_the_core_names_in_the_provenance"], found
    assert found["runs"]["untreated"]["pathway_writes"]["aux.oxygen_demand <- oxygen_demand"] > 0.0
    assert found["runs"]["with_an_antipyretic"]["pathway_writes"]["aux.systemic_stress <- systemic_stress"] > 0.0


@pytest.mark.parametrize("case_id", fe.CASES)
def test_b2_el_estres_es_de_llegada_hasta_que_algo_mueve_la_fiebre(case_id):
    """Y se dice así, no como si fuera causal siempre: es la diferencia entre medir y afirmar."""
    found = fe.the_premiere(case_id)
    assert found["stress_is_causal_only_when_the_fever_moves"] is True
    assert found["runs"]["untreated"]["span"]["systemic_stress"] == 0.0
    assert found["runs"]["untreated"]["arrival"]["systemic_stress"] > 0.0
    assert found["runs"]["with_an_antipyretic"]["span"]["systemic_stress"] > 0.0


@pytest.mark.parametrize("case_id", fe.CASES)
def test_b3_el_distres_es_solo_de_llegada_y_eso_es_un_hueco_declarado(case_id):
    found = fe.the_premiere(case_id)
    for label in ("untreated", "with_an_antipyretic"):
        assert found["runs"][label]["span"]["respiratory_distress"] == 0.0
        assert found["runs"][label]["arrival"]["respiratory_distress"] > 0.0


@pytest.mark.parametrize("case_id", fe.CASES)
def test_b4_las_dos_consecuencias_de_la_fiebre_son_separables_por_ablacion(case_id):
    """Si quitar una moviera la otra, serían una sola escritura con dos nombres."""
    found = fe.each_consequence_alone(case_id)
    assert found["the_two_are_separable"] is True, found
    assert found["removing_the_demand_leaves_the_stress_alone"] is True
    assert found["removing_the_stress_leaves_the_demand_alone"] is True
    assert found["both_reach_the_heart_rate_by_different_paths"] is True


@pytest.mark.parametrize("case_id", fe.CASES)
def test_b5_la_demanda_alcanza_lo_observable_bajo_una_reserva_comprometida_y_no_bajo_la_otra(case_id):
    """La frontera la pone el núcleo, no esta capa, y esta capa **no elige** entre las dos."""
    found = fe.demand_reach(case_id)
    assert found["the_committed_profiles_disagree"] is True
    assert found["chosen"] is None
    assert found["per_committed_reserve"]["1.0"]["the_demand_reaches_the_observable"] is True
    assert found["per_committed_reserve"]["2.5"]["the_demand_reaches_the_observable"] is False
    assert found["per_committed_reserve"]["1.0"]["committed_profiles_that_declare_it"] == ["gi_bleed"]
    assert found["per_committed_reserve"]["1.0"]["largest_observable_difference"]["pulse_rate_bpm"] > 1.0


@pytest.mark.parametrize("case_id", fe.CASES)
def test_b6_bajar_la_fiebre_no_cura_la_infeccion(case_id):
    found = fe.comfort_is_not_cure(case_id)
    assert found["untreated_stress_is_flat"] is True
    assert found["lowest_stress"] < found["stress_at_arrival"]
    assert found["it_never_returns_above_the_arrival"] is True
    assert found["heart_rate_against_waiting"]["largest_fall"] < 0.0
    moved = found["what_the_antipyretic_moves"]
    assert moved["systemic_stress"] > 0.0 and moved["oxygen_demand"] > 0.0 and moved["pulse_rate_bpm"] > 0.0
    assert moved["respiratory_distress"] == 0.0 and moved["spo2"] == 0.0 and moved["sbp"] == 0.0
    # la fiebre vuelve SIEMPRE, porque nada aquí trata la infección; cuándo depende de cuánta fiebre había
    assert found["the_fever_returns_at_minute"] is not None


def test_b6b_cuando_vuelve_la_fiebre_depende_del_caso_y_se_mide_en_vez_de_afirmarse():
    """En el caso de 39,1 °C vuelve DENTRO del encuentro publicado; en el de 37,8 °C la dosis lo cubre entero."""
    hot = fe.comfort_is_not_cure("pneumonia_46f")
    mild = fe.comfort_is_not_cure("pneumonia_83m")
    assert hot["authored_temperature_c"] == 39.1 and mild["authored_temperature_c"] == 37.8
    assert hot["the_fever_comes_back"] is True
    assert hot["the_fever_returns_at_minute"] < fe.COURSE_MINUTES
    assert hot["the_dose_covers_the_whole_published_encounter"] is False
    assert mild["the_fever_comes_back"] is False
    assert mild["the_fever_returns_at_minute"] > fe.COURSE_MINUTES
    assert mild["the_dose_covers_the_whole_published_encounter"] is True


@pytest.mark.parametrize("case_id", fe.CASES)
def test_b7_el_antibiotico_no_hace_nada_dentro_del_encuentro_en_NINGUNO_de_los_dos_motores(case_id):
    found = fe.the_antibiotic_inside_the_encounter(case_id)
    assert found["the_core_run_is_identical"] is True
    assert found["the_order_is_a_declared_gap"] is True
    assert all(found["the_room_does_not_distinguish_it_either"].values())


@pytest.mark.parametrize("case_id", fe.CASES)
def test_b8_los_tres_testigos_se_distinguen_y_ninguno_esta_elegido(case_id):
    found = fe.witness_separation(case_id)
    assert found["the_three_are_distinguishable"] is True, found
    assert found["arrival_span"] > 1.0
    assert found["chosen"] is None
    assert found["the_low_witness_premieres_no_distress"] is True
    assert found["status"] == fe.PROVISIONAL


@pytest.mark.parametrize("case_id", fe.CASES)
def test_b9_ningun_testigo_cierra_el_residuo_de_frecuencia_cardiaca(case_id):
    """La prohibición literal del núcleo: una señal causal común, nunca un ajuste del residuo observable."""
    found = fe.the_heart_rate_is_not_fitted(case_id)
    assert found["the_residual_is_closed_by_no_witness"] is True, found
    assert found["the_stress_closes_at_most"] > 0.0
    assert all(row["residual_bpm"] > 0.0 for row in found["per_witness"].values()), found


def test_b10_la_temperatura_la_calcula_la_sala_y_no_esta_capa():
    """El control: el mismo estado sintético por la función de la sala y por este módulo dan lo mismo."""
    import antipyretics as ap
    for minute in (0, 5, 20, 25, 30, 60, 240, 300):
        state = {"elapsed": minute,
                 "antipyretic_doses": [{"agent": fe.REFERENCE_AGENT, "mg": fe.reference_dose_mg(),
                                        "route": fe.REFERENCE_ROUTE,
                                        "onset": ap.AGENTS[fe.REFERENCE_AGENT]["onset_min"], "at": 5, "share": 1.0}]}
        assert fe.room_temperature(39.1, [5], minute) == ap.temperature(state, 39.1)
    # y un paciente sin fiebre no se enfría: la regla es de la sala
    assert fe.room_temperature(36.5, [5], 60) == 36.5


# -- C · lo que esta etapa NO toca -----------------------------------------------------------------------------------

def test_c1_la_familia_no_esta_registrada_ni_viva_y_la_autoridad_sigue_apagada():
    found = fe.the_core_is_untouched()
    assert found["family_is_registered"] is False
    assert found["family_is_live"] is False
    assert found["live_families"] == ("gi_bleed", "opioid")
    assert found["runtime_authority"] is False


def test_c2_los_perfiles_comprometidos_siguen_con_los_dos_lectores_UNSET():
    """El adaptador devuelve una COPIA: el perfil comprometido no se muta."""
    found = fe.the_core_is_untouched()
    assert found["the_committed_profiles_still_leave_the_stress_reader_unset"] is True
    assert found["the_committed_profiles_still_leave_the_distress_reader_unset"] is True
    adapter = fe.FebrileInfectionAdapter.development()
    assert adapter.profile("committed_default").systemic_stress_to_sympathetic_gain is not None
    from clinical_core import acs_reference as ar
    assert ar.common_profile().systemic_stress_to_sympathetic_gain is None
    # Y lo que de verdad lo garantiza, medido y declarado: el punto común es una instancia NUEVA en cada llamada,
    # así que ni siquiera mutarla en su sitio podría filtrarse. La protección es del núcleo, no de esta capa.
    assert ar.common_profile() is not ar.common_profile()
    assert ar.common_profile() == ar.common_profile()


def test_c3_esta_etapa_no_edita_el_nucleo_ni_mueve_su_digesto():
    import runtime_shadow_evidence as ev
    verdict = ev.core_lineage_verdict()
    assert verdict["active_core_recomputes"] is True
    assert verdict["historical_closure_verifies"] is True
    # *[2026-12-31, `TD-893`: la cifra se DERIVA en vez de escribirse. 150 era el censo del día de esta etapa, y
    # desde entonces se abrieron las Enmiendas 6 y 7, cada una con DOS fuentes propias: `150 + 4 = 154`. Lo que la
    # prueba afirma --que esta etapa no edita el núcleo-- se comprueba mejor así: toda fuente que hay de más la tiene
    # que declarar un miembro del linaje como SUYA, y si aparece una que nadie declara la prueba se pone roja
    # nombrándola. Una fuente de menos también, porque la resta se compara igual.]*
    import importlib
    import runtime_shadow as rs
    sources = sorted(path.as_posix() for path in pathlib.Path("clinical_core").rglob("*.py"))
    propias = set()
    for member in rs.CORE_LINEAGE:
        if member.reversal:
            propias |= set(getattr(importlib.import_module(member.reversal), "OWN", ()))
    posteriores = {"clinical_core/amendment_6.py", "clinical_core/conduction.py",
                   "clinical_core/amendment_7.py", "clinical_core/arrival_consciousness.py"}
    assert posteriores <= propias, "las fuentes de más tienen que estar declaradas por el linaje"
    assert len(sources) == 150 + len(posteriores) == 154, len(sources)
    assert sorted(posteriores - set(sources)) == [], "y tienen que estar en el árbol"


#: Los registros sellados bajo `docs/revision/` que ya existían en el árbol base de este ciclo. Esta etapa no añade
#: ninguno, y la prueba de abajo lo comprueba comparando el conjunto, no afirmándolo.
RECORDS_ALREADY_IN_THE_BASE_TREE = ("PHASE5_GI_CLOSURE.json", "PHASE5_ROUTED_READER_REACH.json",
                                    "PHASE5_ROUTING_EXECUTION_FREQUENCY.json")
#: Y los que la reparación de la promoción añadió el 2026-12-23 (TD-481), que tampoco son de esta etapa: los dos
#: sucesores de los registros de enrutado. Van en su propia tupla para que «esta etapa no añade ninguno» siga
#: diciendo algo: si esta etapa sellara uno, no estaría en ninguna de las dos y la prueba caería.
RECORDS_ADDED_BY_THE_PROMOTION_REPAIR = ("PHASE5_ROUTED_READER_REACH_SUCCESSOR.json",
                                         "PHASE5_ROUTING_EXECUTION_FREQUENCY_SUCCESSOR.json")


def test_c4_no_anade_ningun_registro_sellado_y_el_indice_no_tiene_problemas():
    """Y los tres `PHASE5*` que hay son del árbol base, no de esta etapa: se nombran para que no se confundan.

    `test_phase5_measured.py::test_p5_m03` afirma que NINGÚN registro `PHASE5*` existe, y eso ya era falso en el
    árbol base de este ciclo (`4655774`), porque otras líneas de la misma jornada sellaron esos tres. La
    contradicción se declara y NO se arregla aquí: es entre dos fuentes y la decide docencia.
    """
    import historical_records as hr
    assert hr.index_problems() == []
    assert sorted(path.name for path in pathlib.Path("docs/revision").glob("PHASE5*")) == \
        sorted(RECORDS_ALREADY_IN_THE_BASE_TREE + RECORDS_ADDED_BY_THE_PROMOTION_REPAIR)
    from phase5_families import measured as me
    assert me.ADDS_A_SEALED_RECORD is False and me.MOVES_THE_HISTORICAL_INDEX is False


def test_c5_no_mueve_el_censo_sellado_de_modulos_raiz():
    """Los dos módulos nuevos viven en el paquete y la prueba empieza por `test_`."""
    import test_physiology_provenance as pp
    # `TD-498`, 2026-12-27: la consolidación de las dos líneas lo mueve de 353 a **364** --trajo los módulos
    # raíz de la otra línea al mismo árbol--. El número es compartido a propósito y lo mueve cualquier línea
    # que añada uno: lo que esta guarda protege, que SU paquete no añada ninguno, se comprueba igual.
    # `TD-501`, 2026-12-27: y de 364 a **365** con `case_workshop_anchoring.py`, el lector del registro
    # sellado que le devuelve al taller el veredicto de anclaje sin que la aplicacion alcance el nucleo.
    # `TD-502`, 2026-12-27: y de 365 a **366** con `curricular_framework_screen.py`, la lectura del marco
    # curricular en el portal docente. Lee la declaracion de un programa, nunca un encuentro, y no alcanza
    # el nucleo: medido en un interprete limpio por `test_curricular_framework_screen.py::test_c1`.
    # `TD-505`, 2026-12-27: y de 366 a **369** con la inversión de dependencia que devolvió la página de
    # candidatos curriculares: `case_opportunity_blueprint.py`, `synthetic_case_generator.py` y
    # `curricular_source_verification.py`, los tres módulos de PRODUCCIÓN a los que se mudó lo que la cadena
    # curricular le pedía a módulos de análisis de prueba. Tras la mudanza la aplicación no alcanza NINGÚN
    # módulo `test_*` ni ninguno del núcleo, medido con los dos cruces declarados cortados.
    # *[2026-12-29, `TD-763`, FD-A7-19]* De **369** a **370**: lo movió `runtime_respiratory_view.py`, el módulo
    # raíz de producción que entró el 2026-12-29 con el lote de observables respiratorios, y este pin no se
    # actualizó con él. Medido, no supuesto: el censo cuenta los `*.py` de la raíz que NO empiezan por `test_`, y
    # ese archivo es el más nuevo de los 370 (`git log --diff-filter=A`). Lo que la prueba protege no cambia: que
    # ESTE paquete no añada ninguno. Era roja antes de este trabajo, en el árbol base y también en `01e61a07`.
    assert pp.reader_census()["application_root_modules"] == 370


def test_c6_el_comportamiento_vigente_de_la_sala_es_IDENTICO_al_del_arbol_base():
    """Medido, no afirmado: la huella de los cursos de las doce familias es la del árbol base.

    Esta etapa no declara ninguna compuerta porque no necesita ninguna -- nada de lo que añade está registrado ni
    cableado--, de modo que lo que hay que medir es exactamente esto: que con sus archivos presentes la sala hace lo
    mismo que sin ellos.
    """
    import hashlib
    import clinical_cases
    import test_next_family_analysis as nfa
    rows = {}
    for family in sorted(clinical_cases.FAMILIES):
        found = nfa.arrivals_of(family)
        rows[family] = {row["case_id"]: {"waiting": row["waiting_fingerprint"], "courses": row["courses"],
                                         "fields": len(row["fields_compared"])} for row in found["arrivals"]}
    body = json.dumps(rows, sort_keys=True, separators=(",", ":"), default=str)
    assert hashlib.sha256(body.encode("utf-8")).hexdigest() == BASE_ROOM_COURSES_DIGEST


def test_c7_ninguna_pantalla_alcanza_la_familia_nueva():
    """Qué protege esta guarda, y por qué cambió de forma el 2026-12-28 sin perder nada.

    Hasta el `fc406a1` de hoy medía que **ningún** módulo raíz que no fuera de pruebas nombrara la familia. El
    mandato del 2026-12-28 registró los tres adaptadores de la Fase 5 con la autoridad apagada, así que el **registro
    de familias** —`runtime_shadow_families.py`, que es el sitio que esa decisión eligió— la nombra a propósito.
    Contar ese nombre como una infracción haría roja una decisión expresa.

    Lo que de verdad hay que proteger no es el nombre: es que **ninguna pantalla la alcance**, y eso se mide, no se
    declara. Y resulta más fuerte que la guarda anterior: la aplicación no importa el registro **en absoluto**, y
    los adaptadores se materializan de forma perezosa, así que importar el registro tampoco la construye.
    """
    import ast
    import runtime_shadow_families as registro

    # 1 · fuera del registro de familias, ningún módulo raíz que no sea de pruebas la nombra.
    offenders = []
    for path in sorted(pathlib.Path(".").glob("*.py")):
        if path.name.startswith("test_") or path.name == "runtime_shadow_families.py":
            continue
        text = path.read_text(encoding="utf-8")
        if "febrile_infection" in text or "sixth_census" in text:
            offenders.append(path.name)
    assert offenders == [], offenders

    # 2 · y la aplicación no importa siquiera el registro, así que no hay camino desde ninguna pantalla.
    arbol = ast.parse(pathlib.Path("app.py").read_text(encoding="utf-8"))
    importados = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            importados.update(alias.name.split(".")[0] for alias in nodo.names)
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            importados.add(nodo.module.split(".")[0])
    assert "runtime_shadow_families" not in importados
    assert "phase5_families" not in importados

    # 3 · la materialización es perezosa: el adaptador existe sólo cuando alguien lo pide por su nombre.
    familia = fe.FAMILY
    assert familia in registro.PHASE5_REGISTERED_FAMILIES
    assert familia not in registro.ADAPTERS
    assert registro.adapter_for(familia).live is False


# -- D · las negativas, provocadas y no afirmadas ---------------------------------------------------------------------

def test_d1_un_testigo_que_no_existe_se_rechaza_por_nombre():
    with pytest.raises(CoreInvariantError) as error:
        fe.witness("MEDIO")
    assert "MEDIO" in str(error.value)


def test_d2_un_punto_fuera_de_la_region_se_rechaza_y_uno_dentro_no():
    point = fe.witness("CENTER_REFERENCE")
    assert fe.region_problems(point) == []
    assert fe.region_problems({**point, "stress_per_degree_c": 9.0}) != []
    assert fe.region_problems({**point, "wob_region_position": -0.1}) != []
    assert fe.region_problems({name: value for name, value in point.items()
                               if name != "stress_per_degree_c"}) != []


def test_d3_una_region_abierta_por_arriba_se_rechaza_en_vez_de_ponerle_techo():
    """Ningún caso de esta familia la usa; el día que una familia la use es una decisión, no un redondeo."""
    from clinical_core import respiratory_distress as rd
    assert rd.CANDIDATE_REGIONS["Severe"][1] is None
    with pytest.raises(CoreInvariantError) as error:
        fe.distress_in_region("Severe", 1.0)
    assert "Severe" in str(error.value)
    # y el camino que la familia usa de verdad da el punto medio de la región del rótulo que sus casos escriben
    assert fe.distress_in_region("Increased", 0.5) == 0.5
    assert fe.distress_in_region("Marked", 0.5) == 1.5
    with pytest.raises(CoreInvariantError):
        fe.distress_in_region("Enormous", 0.5)
    for bad in (-0.1, 1.1, float("nan"), True):
        with pytest.raises(CoreInvariantError):
            fe.distress_in_region("Increased", bad)


def test_d4_el_nucleo_refusa_un_estres_de_llegada_sin_su_lector():
    """El control de la premisa: sin el lector declarado, la entrada candidata no entra."""
    from clinical_core import acs_reference as ar
    from clinical_core.integration import run as core_run
    anchors = arrival.anchors("pneumonia", fe.CASES[0], arrival_systemic_stress=1.6)
    with pytest.raises(CoreInvariantError) as error:
        core_run(anchors, (), 3, ar.common_profile())
    assert "systemic-stress reader" in str(error.value)


def test_d5_el_nucleo_exige_su_candidato_de_mecanica_para_un_distres_que_lea_el_impulso():
    import dataclasses
    from clinical_core import acs_reference as ar
    from clinical_core.integration import run as core_run
    anchors = arrival.anchors("pneumonia", fe.CASES[0], arrival_respiratory_distress=0.5)
    profile = dataclasses.replace(ar.common_profile(), distress_to_respiratory_drive_gain=1.0)
    with pytest.raises(CoreInvariantError) as error:
        core_run(anchors, (), 3, profile)
    assert "respiratory mechanics candidate" in str(error.value)


def test_d6_declarar_el_candidato_de_mecanica_no_cambia_nada_por_si_solo():
    """Porque si lo cambiara, el estreno del distrés vendría en parte de encender la mecánica y no del distrés."""
    import dataclasses
    from clinical_core import acs_reference as ar, derived as dv
    from clinical_core.integration import run as core_run
    anchors = arrival.anchors("pneumonia", fe.CASES[0])
    rows = []
    for mechanics in (False, True):
        profile = dataclasses.replace(ar.common_profile(), respiratory_mechanics=mechanics)
        trajectory = core_run(anchors, (), 30, profile)
        rows.append(tuple((round(reading.respiratory_rate, 9), round(reading.pulse_rate_bpm, 9),
                           round(reading.spo2, 9), round(reading.lactate, 9))
                          for reading in trajectory.derived()))
    assert rows[0] == rows[1]


def test_d7_una_magnitud_no_finita_o_no_positiva_se_rechaza_en_la_construccion():
    for bad in (0.0, -1.0, float("nan"), float("inf"), True):
        with pytest.raises(CoreInvariantError):
            fe.FebrileInfection("p5-x", 39.1, 37.5, bad, 0.25)
        with pytest.raises(CoreInvariantError):
            fe.FebrileInfection("p5-x", 39.1, 37.5, 1.0, bad)
    with pytest.raises(CoreInvariantError):
        fe.Antipyretic("p5-x", 0)


def test_d8_un_caso_de_otra_familia_se_rechaza_por_nombre_en_la_capa_de_arribo():
    adapter = fe.FebrileInfectionAdapter.development()
    assert adapter.authored_temperature(fe.CASES[0]) == 39.1
    assert adapter.authored_work_of_breathing(fe.CASES[0]) == "Increased"
    with pytest.raises(arrival.ArrivalNotAnchorable) as error:
        adapter.authored_temperature("gi_bleed_57m")
    assert "gi_bleed_57m" in str(error.value)
    assert adapter.arrival_refusals(fe.CASES[0]) == [] and adapter.arrival_refusals(fe.CASES[1]) == []


def test_d9_la_region_del_factor_de_demanda_sale_de_los_sondeos_del_nucleo_y_no_de_un_numero_a_mano():
    from clinical_core import distributive_tone as dt
    from clinical_core import lactate_adequacy as la
    probes = fe._core_demand_probes()
    assert probes == tuple(sorted({v for v in tuple(dt.DEMANDS) + tuple(la.DEMAND_FACTORS) if v > 1.0}))
    low, high = fe.region()["demand_factor_per_degree_c"]["bounds"]
    excess = fe.highest_authored_fever_excess_c()
    assert low == pytest.approx((probes[0] - 1.0) / excess)
    assert high == pytest.approx((probes[-1] - 1.0) / excess)
    assert excess == pytest.approx(39.1 - 37.5)


def test_d10_los_extremos_de_los_dos_lectores_son_los_sondeos_declarados_del_propio_nucleo():
    from clinical_core import respiratory_distress as rd
    from clinical_core import systemic_stress as ss
    found = fe.region()
    assert found["stress_to_sympathetic_gain"]["bounds"] == (ss.SYMPATHETIC_GAIN, ss.OTHER_GAIN)
    assert found["distress_to_respiratory_drive_gain"]["bounds"] == (rd.RESPIRATORY_GAIN, rd.OTHER_GAINS[0])
    assert found["wob_region_position"]["bounds"] == (0.0, 1.0)
    assert found["stress_per_degree_c"]["centre"] == 1.0                      # la identidad, no una elección
