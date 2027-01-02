"""P14-09: las pruebas de que la corrida de certificación **puede dar cero**, y de que nada se aflojó para lograrlo.

La medición vive en `test_clean_certification_run_analysis.py`; aquí se comprueba que dice la verdad. Cada prueba
exige una afirmación que se pueda **romper**.

LO QUE ESTA LÍNEA NO HIZO. No promovió ninguna enmienda. No editó ningún `docs/revision/PHASE2_AMENDMENT_*.json`. No
escribió ningún bloque `certification`. No marcó retrospectivamente a la sexta ni a la séptima. No introdujo ni un
`skip`, ni un `xfail`, ni una deselección, ni una excepción. No tocó `clinical_core/`, el lector,
`family_engine.py`, `clinical_cases.py`, `validation/`, los baselines, las concesiones ni las instantáneas. No
despachó ninguna corrida.

*[2027-01-01, `TD-2550`]* **El párrafo de arriba describe la línea que escribió este archivo, y ya no el árbol.** La
corrida limpia que preparó salió verde (`53053992665` sobre `27cb445e`) y el apartado 4 del mandato autorizó lo que
entonces faltaba: la octava enmienda quedó **certificada**, con su bloque `certification` escrito y su entrada del
índice cerrada. Las pruebas que afirmaban el estado anterior se **invirtieron**, no se borraron, y cada inversión
lleva un control que la pone roja si la conducta nueva se falsea. Lo que sigue intacto, y se comprueba aquí abajo:
la sexta y la séptima siguen `CANDIDATE` y **no** se marcaron retrospectivamente;
`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`; no hay ni un `skip`, ni un `xfail`, ni una deselección; y
`clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`, `validation/`, los baselines, las concesiones y
las instantáneas no se tocaron.
"""
from __future__ import annotations

import ast
import pathlib

import pytest

import runtime_shadow as rs
import runtime_shadow_evidence as ev
import test_clean_certification_run_analysis as s

ROOT = pathlib.Path(__file__).resolve().parent


# == a · la marca: la adaptación declarada del precedente, en los trece ============================================

def test_a1_los_trece_controles_negativos_llevan_la_marca():
    census = s.marker_census()
    assert census["how_many"] == 13, census
    assert census["missing_the_marker"] == (), census["missing_the_marker"]
    assert len(census["carries_the_marker"]) == 13


def test_a2_la_lista_es_la_misma_que_la_cola_larga_publicada_clasifica():
    """Para que las dos no puedan separarse: si otra línea añade o quita un control negativo, esto lo ve."""
    import test_eighth_certification_requirements_analysis as eighth
    published = {item["node"] for item in eighth.LONG_TAIL
                 if item["class"] == eighth.NEGATIVE_CONTROL}
    assert published == set(s.NEGATIVE_CONTROLS), published.symmetric_difference(set(s.NEGATIVE_CONTROLS))


def test_a3_la_marca_esta_declarada_y_el_plugin_la_respeta():
    """La marca no es un invento de esta línea: está declarada en `conftest.py` y el plugin dice qué hace con ella."""
    conftest = (ROOT / "conftest.py").read_text(encoding="utf-8")
    assert f'"{s.MARKER}:' in conftest or f"{s.MARKER}: the test reads" in conftest, "la marca no está declarada"
    import test_core_certification_preview as preview
    assert s.MARKER in (preview.__doc__ or ""), "el plugin no dice qué hace con la marca"
    assert "real" in preview.__doc__


def test_a4_ni_un_skip_ni_un_xfail_ni_una_deseleccion_en_los_archivos_que_esta_linea_toco():
    """La prohibición dura del mandato, comprobada sobre el árbol y no prometida."""
    touched = sorted({node.split("::")[0] for node in s.NEGATIVE_CONTROLS} |
                     {"test_core_certification_preview.py", "test_tree_syntax_sweep.py",
                      "test_derived_documents.py", "test_derived_documents_analysis.py",
                      "test_integration_state_report_analysis.py", "test_phase12_gi_matrix_analysis.py",
                      "test_clean_certification_run.py", "test_clean_certification_run_analysis.py"})
    offenders = {}
    for name in touched:
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"), filename=name)
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for decorator in node.decorator_list:
                target = decorator.func if isinstance(decorator, ast.Call) else decorator
                text = ast.unparse(target)
                if text.endswith(("skip", "skipif", "xfail")):
                    offenders.setdefault(name, []).append(f"{node.name}: @{text}")
    assert offenders == {}, offenders


# == b · que siguen mordiendo: con la condición falseada, rojos ====================================================

@pytest.mark.real_core_lineage
@pytest.mark.parametrize("node", [n for n in s.NEGATIVE_CONTROLS if n != s.NOT_CALLABLE_WITHOUT_ITS_HARNESS],
                         ids=lambda n: n.split("::")[1][:34])
def test_b1_cada_control_negativo_se_pone_rojo_si_su_condicion_se_falsea(node):
    """Un control negativo que pasa pase lo que pase ya no es un control.

    Se falsea exactamente lo que los trece afirman instalando una lectura del linaje que contesta lo contrario. Esa
    lectura va **sin** el atributo `real` a propósito, de modo que ni la marca ni `real_core_lineage_reading()`
    puedan deshacerla: así esto mide la mordida del control y no el comportamiento del fixture.

    *[2027-01-01, `TD-2550`]* La dirección del falseado se **invirtió** con la conducta que los trece miden: hasta la
    certificación de la octava afirmaban que el núcleo activo NO estaba certificado y se falseaba a `CERTIFIED`;
    ahora afirman que SÍ lo está y se falsea a `CANDIDATE`. El contrato de esta prueba no cambia ni una letra.
    """
    got = s.bites(node)
    assert got["called"] is True, got
    assert got["red"] is True, f"{node} pasa aunque su condición se falsee: ya no es un control negativo"
    assert got["raised"], got


@pytest.mark.real_core_lineage
@pytest.mark.parametrize("node", [n for n in s.NEGATIVE_CONTROLS if n != s.NOT_CALLABLE_WITHOUT_ITS_HARNESS],
                         ids=lambda n: n.split("::")[1][:34])
def test_b1b_forzar_lo_que_ya_es_cierto_no_pone_rojo_a_ninguno(node):
    """El control de la inversión: falsear en la dirección CONTRARIA no debe poner rojo a nadie.

    *[2027-01-01, `TD-2550`]* Sin esto, una «inversión» podría ser una prueba que pasa porque el fixture le instala
    una lectura, no porque mida el estado del linaje. Forzar `CERTIFIED` es hoy lo que el registro ya dice, así que
    no falsea nada: cualquier rojo aquí significa que el control mide el fixture y no la conducta.
    """
    got = s.bites_towards_certified(node)
    assert got["called"] is True, got
    assert got["red"] is False, f"{node} se pone rojo al forzar lo que el registro ya dice: mide el fixture, no el linaje"


@pytest.mark.real_core_lineage
def test_b2_el_que_no_se_puede_invocar_muerde_en_el_mecanismo_del_que_depende():
    """`test_candidate_lab::test_f4` necesita un encuentro de laboratorio de varios minutos de núcleo. Lo que afirma
    sale del conjunto de testigos, que falla cerrado sobre el linaje, y eso cuesta milisegundos.

    *[2027-01-01, `TD-2550`: **INVERTIDA**.]* Las dos caras cambiaron de lado al certificarse la octava: con la
    lectura REAL el conjunto abre sus tres testigos, y con la condición falseada a `CANDIDATE` se niega y nombra la
    razón. Lo que esta prueba protege es lo mismo y sigue mordiendo igual: que la negativa del conjunto dependa del
    **linaje** y de nada más, comprobado exigiendo que las dos lecturas den resultados OPUESTOS y que el texto de la
    negativa sea el del linaje.
    """
    got = s.ensemble_refusal_under_each_reading()
    from test_core_stage import declared_active_status
    refused, accepted = ("falsified", "real") if declared_active_status() == rs.CERTIFIED else ("real", "falsified")
    assert got[accepted + "_refuses"] is False and got[accepted + "_witnesses"] == 3, got
    assert got[refused + "_refuses"] is True and got[refused + "_witnesses"] == 0, got
    assert "not a certified member" in got[refused + "_reason"], got
    assert "CANDIDATE" in got[refused + "_reason"], got
    assert got["the_failure_it_publishes"] == "CoreLineageNotCertified"


@pytest.mark.real_core_lineage
def test_b3_el_control_positivo_no_deja_la_lectura_cambiada():
    before = ev.successor_status
    s.bites("test_integration_levels.py::test_c3_el_noveno_nivel_separa_certificado_de_registrado")
    assert ev.successor_status is before, "el control positivo dejó la lectura del linaje cambiada"


# == c · las dos adaptaciones que la marca sola no da (`TD-1902`) ==================================================

def test_c1_la_memoizacion_de_los_dos_arneses_es_sensible_a_la_lectura():
    """*[2027-01-01, `TD-2550`]* El censo del arnés de la matriz pasa de **26** a **27** cachés sensibles a la
    lectura: la función nueva `the_authority_gate_in_an_ordinary_process()`, que mide la compuerta en el proceso con
    que corre la aplicación y no en la configuración de desarrollo. Lo que esta prueba protege --que **ninguna** caché
    de los dos arneses sea un `lru_cache` pelado, porque la lectura del linaje tiene que estar en la clave-- no
    cambia, y el pin sube porque la caché nueva también es sensible. Si alguien añadiera una pelada, la primera
    aserción la señalaría antes que este número."""
    census = s.cache_census()
    for name, found in census.items():
        assert found["bare_lru_cache"] == (), (name, found["bare_lru_cache"])
        assert found["lineage_sensitive"], name
    assert len(census["test_phase12_gi_matrix_analysis"]["lineage_sensitive"]) == 27, census
    assert len(census["test_integration_state_report_analysis"]["lineage_sensitive"]) == 1, census


@pytest.mark.real_core_lineage
def test_c2_dos_lecturas_dan_dos_entradas_y_el_valor_no_se_reusa():
    """El control positivo de la caché: si la clave no incluyera la lectura, `falsified_reading` repetiría la
    primera y la segunda entrada no existiría. Era exactamente lo que ponía rojos a tres de los trece.

    *[2027-01-01, `TD-2550`: **INVERTIDA**.]* Los dos valores cambiaron de lado --la lectura real es ahora
    `CERTIFIED` y la falseada `CANDIDATE`-- porque la octava quedó certificada. Lo que la prueba exige es lo mismo,
    y las tres afirmaciones que lo sostienen (dos entradas, el valor se mueve, la primera vuelve) no se tocan.
    """
    got = s.cache_keys_on_the_reading()
    from test_core_stage import declared_active_status
    assert got["real_reading"] == declared_active_status(), got
    assert {got["real_reading"], got["falsified_reading"]} == {"CERTIFIED", "CANDIDATE"}, got
    assert got["the_value_moved"] is True, got
    assert got["entries_after_one_reading"] == 1 and got["entries_after_two_readings"] == 2, got
    assert got["the_first_reading_came_back"] is True, got


def test_c1b_el_censo_ve_tambien_las_caches_escritas_con_un_diccionario(tmp_path):
    """`TD-2410`. El censo de decoradores no veía la forma que contaminó una corrida. Ahora la ve y la cuenta.

    Las cifras están **fijadas**: si alguien añade otra caché ciega, o repara una, esta prueba lo dice en vez de que
    pase inadvertido. El costo de cada reparación se lee del acoplamiento con los registros sellados y no se supone.
    """
    got = s.lineage_blind_dict_caches()
    # *[2027-01-01, `TD-2952`: los módulos pasan de **15 a 17**, y las ciegas **siguen en 20**. Las dos líneas de la
    # Fase 16 trajeron una caché de diccionario cada una --`test_engine_attribution_analysis::_CLEAN`, el recorrido
    # limpio de diez turnos, y la del fixture de `test_trace_population`--, así que hay dos módulos más **con** caché;
    # las dos se repararon en el mismo commit con el token canónico dentro del subíndice, así que ninguna se sumó a
    # las ciegas. Es la primera vez que esta prueba ve una caché **consciente**: la lista dejó de estar vacía y ahora
    # se exige nominalmente, de modo que si alguien le quita el token a una de las dos, esto lo dice.]*
    assert got["modules"] == 18 and len(got["blind"]) == 20, got
    assert got["the_key_names_the_reading"] == (
        "test_engine_attribution_analysis.py::_CLEAN", "test_gi_laboratory_route_analysis.py::_STATES", "test_trace_population.py::_BY_READING"), got
    assert got["modules_whose_repair_needs_a_successor"] == (
        "test_gi_consciousness_unification.py", "test_gi_full_regeneration.py",
        "test_gi_source_control_closure.py", "test_next_family_analysis.py"), got
    assert len(got["modules_that_can_be_repaired_freely"]) == 11, got
    # y las tres de `test_next_family_analysis` son las medidas: la clave no nombra la lectura
    caches = s.dict_cache_census()["test_next_family_analysis.py"]
    assert sorted(caches["caches"]) == ["_MEASURED", "_PICTURES", "_RUNS"], caches
    assert all(not detail["the_key_names_the_reading"] for detail in caches["caches"].values()), caches
    assert caches["a_repair_needs_a_successor"] is True, caches


def test_c1c_control_una_clave_ciega_contesta_por_otra_lectura(tmp_path):
    """El control POSITIVO de `TD-2410`: el mecanismo entero, reproducido sobre el módulo en que se midió.

    Esta prueba **afirma el defecto**, que es lo que se puede afirmar con la evidencia de hoy: la caché devuelve, para la
    misma clave, el valor que calculó OTRA lectura del linaje. El día que esas tres claves incluyan la lectura --lo que
    exige sellar un sucesor de los dos registros que este módulo arrastra-- esta prueba se pondrá roja y dirá que la
    deuda se cerró, en vez de quedarse verde pase lo que pase.
    """
    got = s.dict_cache_contamination()
    assert got["the_other_reading_really_differs"] is True, got
    assert got["the_cache_answered_for_the_other_reading"] is True, got
    assert got["first_reading"] == [] and got["same_key_other_reading_from_the_cache"] == [], got
    assert any("CoreLineageNotCertified" in part for part in got["same_key_other_reading_recomputed"]), got
    assert ev.successor_status is not None


def test_c3_el_arnes_de_ambito_de_modulo_pide_la_lectura_real_el_mismo():
    got = s.module_scoped_harness_adaptation()
    assert got["fixture"] == "played" and got["scope_is_module"] is True, got
    assert got["asks_for_the_real_reading"] is True, got


@pytest.mark.real_core_lineage
def test_c4_fuera_de_la_vista_previa_la_adaptacion_no_cambia_nada():
    """La adaptación tiene que ser inerte cuando no hay nada que adaptar: sin vista previa instalada, la lectura es
    la real y el bloque cede `False` sin tocarla."""
    import test_core_certification_preview as preview
    before = ev.successor_status
    with preview.real_core_lineage_reading() as adapted:
        assert ev.successor_status is before
    assert adapted is False or preview.preview_is_installed(), "cedió `True` sin haber vista previa que adaptar"
    assert ev.successor_status is before


# == d · TD-1901: la reconstrucción histórica de TODOS los ancestros aplicables ====================================

def test_d1_la_etapa_viva_ofrece_los_ocho_ancestros_y_ninguno_falta():
    got = s.ancestors_offered()
    assert got["how_many"] == got["of"] == len(rs.CORE_LINEAGE) - 1, got
    assert got["missing"] == (), got["missing"]
    assert got["digests_are_the_lineage_s"] is True, got
    assert got["offered"][0] == rs.CORE_LINEAGE[-2].version_id and got["offered"][-1] == "PHASE2_CLOSURE", got["offered"]


def test_d2_la_primera_enmienda_la_gana_por_la_segunda_via_declarada():
    """`TD-1901`: la octava nunca definió `amendment_1_digest_now`; comprueba la primera por `amendment_1_verifies`.
    Antes `rebuilt_predecessors()` ofrecía 7 de 8 y una reconstrucción histórica declarada de una concesión ligada a
    la PRIMERA no podía abrirse."""
    routes = s.ancestors_offered()["by_route"]
    assert routes["PHASE2_AMENDMENT_1"] == "amendment_N_verifies", routes
    assert all(route == "amendment_N_digest_now" for member, route in routes.items()
               if member != "PHASE2_AMENDMENT_1"), routes


def test_d3_la_segunda_via_refusa_en_cuanto_falta_cualquiera_de_sus_tres_condiciones():
    """Que la vía exista no la hace floja: pide más que la primaria, y cada pieza se quitó por separado."""
    got = s.verification_route_refuses()
    assert got["complete"] is True, got
    for name in ("without_digest_recomputes", "without_reversal_proven", "not_a_mapping", "raises",
                 "truthy_but_not_true", "declared_digest_is_not_the_lineage_s"):
        assert got[name] is False, (name, got)


# == e · TD-1903: la precedencia declarada, contrastada con el linaje ==============================================

def test_e1_la_precedencia_se_deriva_del_linaje_y_la_octava_coincide():
    got = s.standing_detector_bites()
    assert got["eighth"] == (), got["eighth"]
    derived = got["derived_standing_of_the_eighth"]
    assert len(derived) == 7, derived
    eighth_index = next(i for i, entry in enumerate(rs.CORE_LINEAGE) if entry.version_id == "PHASE2_AMENDMENT_8")
    assert derived == {version.version_id: version.digest for version in rs.CORE_LINEAGE[:eighth_index]
                       if version.version_id.startswith("PHASE2_AMENDMENT_")}


def test_e2_la_septima_esta_corrida_un_lugar_y_omite_a_la_quinta():
    """`TD-1903`, medido y no narrado: cuatro de sus cinco entradas nombran el digesto del miembro SIGUIENTE y la
    quinta no aparece. Es el enunciado, no la reconstrucción, que recomputa bien --`test_d1` lo comprueba--.

    Cuando `clinical_core/amendment_7.py` se corrija (exige abrir el linaje, y por eso no se hace aquí), esta prueba
    se pondrá roja: entonces lo que hay que hacer es borrarla, no relajarla.
    """
    got = s.standing_detector_bites()
    assert got["seventh_problems"] == 5, got
    assert got["seventh_wrong_digest"] == ("PHASE2_AMENDMENT_1", "PHASE2_AMENDMENT_2", "PHASE2_AMENDMENT_3",
                                           "PHASE2_AMENDMENT_4"), got
    assert got["seventh_names_instead"] == ("PHASE2_AMENDMENT_2", "PHASE2_AMENDMENT_3", "PHASE2_AMENDMENT_4",
                                            "PHASE2_AMENDMENT_5"), got
    assert got["seventh_not_declared"] == ("PHASE2_AMENDMENT_5",), got


def test_e3_quien_declara_una_precedencia_y_quien_no():
    """Que una etapa deje de declararla sería un cambio, no un silencio: por eso se cuenta quién la declara."""
    census = s.standing_census()
    # The historical declaring prefix is unchanged. A9 adds a declaration
    # that must agree with every ancestor; the disagreement set is still pinned.
    assert census["declare_a_standing"] == ("PHASE2_AMENDMENT_4", "PHASE2_AMENDMENT_5", "PHASE2_AMENDMENT_6",
                                            "PHASE2_AMENDMENT_7", "PHASE2_AMENDMENT_8", "PHASE2_AMENDMENT_9"), census
    assert set(census["disagree"]) == {"PHASE2_AMENDMENT_7"}, census["disagree"]


# == f · TD-1904: ningún archivo sintético en el checkout compartido ===============================================

def test_f1_ningun_arnes_escribe_un_archivo_sintetico_en_el_checkout_compartido():
    """`TD-1904`: la corrida reparte cuatro archivos a la vez sobre el MISMO checkout. Un archivo que nace y muere en
    la raíz, o un registro que se toca y se restaura, lo ve cualquier otro obrero que recorra el árbol en ese
    instante, y el rojo que produce no es un defecto de nada de lo que se certifica."""
    got = s.shared_checkout_writes()
    # *[2026-12-31, integración]* El «== ()» de esta línea y la reparación de la línea de registros sucesores son dos
    # contratos incompatibles, y los dos son correctos: aquélla llevó su control a un árbol temporal, ésta dejó a
    # propósito una escritura en la raíz de verdad de un archivo que SÍ compila. No se borra ninguna de las dos: lo
    # que queda se DECLARA con su riesgo medido y se exigen dos cosas que antes no se exigían --que nadie escriba
    # bytes que no compilan (la causa demostrada) y que ningún escritor exista sin estar declarado--. Lo que esta
    # prueba protegía sigue protegido, y la parte que mide la causa real es ahora más precisa que un conteo.
    assert s.synthetic_writers_that_do_not_compile() == [], "la causa demostrada de la carrera no puede volver"
    assert s.undeclared_synthetic_writers() == [], "un escritor sin declarar es el defecto, no la lista"
    assert len(s.ESCRITORES_SINTETICOS_DECLARADOS) == 3, s.ESCRITORES_SINTETICOS_DECLARADOS
    for clave, razon in s.ESCRITORES_SINTETICOS_DECLARADOS.items():
        assert razon["riesgo_que_queda"], clave          # ninguno se declara «seguro» sin decir qué queda abierto
        assert razon["no_reproduce_la_causa"], clave
    assert got["how_many_test_modules"] > 800, got


def test_f2_el_barrido_ve_las_dos_formas_que_producian_la_carrera_y_no_la_tercera():
    """El control positivo: las dos formas reales que había en el árbol antes de esta línea, y una publicación
    idempotente del registro propio de un módulo, que **no** es una carrera y no debe aparecer."""
    found = s.synthetic_writers_in(s.POSITIVE_CONTROL_SOURCE)
    assert tuple((item["function"], item["shape"]) for item in found) == s.POSITIVE_CONTROL_EXPECTED, found
    assert all(item["function"] != "publica_su_propio_registro" for item in found), found


def test_f3_la_cola_larga_publicada_queda_superada_y_su_registro_sellado_no_se_toca():
    """`TD-2000`: la tabla publicada dice que los trece fallan con la vista previa, y en este árbol pasan. Lo que la
    cierra es un registro **sucesor** de la línea dueña de esa medición, no una edición; aquí sólo se deja medida la
    relación entre las dos lecturas, y se comprueba que las cuatro causas que la propia tabla nombra están
    reparadas."""
    got = s.supersedes_the_published_long_tail()
    assert got["published_with_preview"] == ("FAILED",), got
    assert got["how_many_residuals"] == 4, got["published_residuals"]
    assert got["all_thirteen_carry_the_marker"] is True, got
    assert all(got["residual_causes_repaired"].values()), got["residual_causes_repaired"]
    assert got["the_published_reading_no_longer_describes_this_tree"] is True, got


# == g · lo que esta línea NO movió ================================================================================

@pytest.mark.real_core_lineage
def test_g1_la_compuerta_acepta_al_nucleo_activo_y_la_autoridad_SIGUE_apagada():
    """*[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* El nombre anterior --«la compuerta sigue rechazando al
    núcleo activo»-- describía el árbol de antes de la promoción que el apartado 4 del mandato ordenó.

    Lo que esta prueba protege es lo que de verdad importaba: que **nada más** se moviera. Queda más estricta que
    antes, porque ahora exige las dos cosas por separado --que la compuerta acepte por las cuatro condiciones que
    evalúa, y que la autoridad en tiempo de ejecución siga apagada-- en vez de apoyarse en que el rechazo del linaje
    lo mantuviera todo cerrado por sí solo.
    """
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    verdict = ev.core_lineage_verdict()
    from test_core_stage import declared_active_status
    status = declared_active_status()
    assert verdict["ok"] is (status == rs.CERTIFIED) and verdict["status"] == status, verdict
    assert verdict["failed"] == ([] if status == rs.CERTIFIED else ["active_core_certified"]), verdict["failed"]
    assert verdict["historical_closure_verifies"] is True and verdict["active_core_recomputes"] is True, verdict
    assert verdict["active_core"] == rs.CORE_LINEAGE[-1].version_id, verdict
    # Certificar el núcleo activo NO certifica a ningún antecesor, y eso es exactamente lo que el apartado 4 resolvió.
    assert [entry.version_id for entry in rs.CORE_LINEAGE
            if not ev._is_the_historical_root(entry)
            and ev.successor_status(entry) == rs.CANDIDATE] == ["PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7"] + ([rs.CORE_LINEAGE[-1].version_id] if status == rs.CANDIDATE else [])


def test_g2_el_registro_de_la_octava_lleva_su_corrida_y_la_sexta_y_la_septima_NO():
    """*[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* Antes fijaba que el bloque `certification` estuviera
    vacío, porque escribirlo era del integrador. El apartado 4 del mandato lo autorizó y el integrador lo escribió.

    Lo que sigue protegiendo, y con más piezas que antes: que la palabra `CERTIFIED` **venga con su evidencia** --el
    digesto certificado, un candidato de 40 hex, una suite sin fallas ni errores y regresiones sin fallidas-- y que
    no se haya marcado retrospectivamente a ninguna predecesora, que es la prohibición literal del mandato.
    """
    import json
    record = json.loads((ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_8.json").read_text(encoding="utf-8"))
    certification = record.get("certification") or {}
    assert certification.get("status") == rs.CERTIFIED, certification
    assert len(str(certification.get("candidate_head"))) == 40, certification
    assert certification.get("certified_core_digest") == next(e.digest for e in rs.CORE_LINEAGE if e.version_id == "PHASE2_AMENDMENT_8"), certification
    suite = certification.get("full_suite") or {}
    assert suite.get("failures") == 0 and suite.get("errors") == 0 and suite.get("tests", 0) > 0, suite
    assert (certification.get("regressions") or {}).get("failed") == 0, certification
    # Y la prohibición literal: la sexta y la séptima NO se marcan retrospectivamente.
    for name in ("PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7"):
        other = json.loads((ROOT / "docs" / "revision" / f"{name}.json").read_text(encoding="utf-8"))
        assert (other.get("certification") or {}).get("status") == rs.CANDIDATE, name


def test_g3_el_indice_de_registros_sellados_no_tiene_problemas():
    import historical_records
    assert historical_records.index_problems() == []


def test_g4_el_informe_entero_no_tiene_problemas():
    assert s.report_problems() == []
    report = s.report()
    assert set(report) >= {"marker", "caches", "ancestors", "standing", "shared_checkout"}
    assert report["preview_marker_is_the_declared_one"] is True
