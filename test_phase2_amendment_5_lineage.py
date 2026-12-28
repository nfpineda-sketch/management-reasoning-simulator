"""PHASE2_AMENDMENT_5: que la etapa esté bien abierta, que no cambie nada y que el linaje siga reconstruyendo.

Lo que protege: que la Enmienda 4 certificada se preserve ENTERA y se recompute desde el árbol vivo; que el cierre
histórico y las enmiendas 1, 2 y 3 sigan reconstruyendo a través de esta etapa; que los tres campos nuevos estén
`UNSET` por omisión y que, por tanto, **ningún comportamiento comprometido cambie**; y que el estado de la enmienda
se lea de su registro y no de una constante.

Lo que NO protege: nada está certificado todavía. El estado es `CANDIDATE` y la compuerta lo rechaza, que es el
estado declarado de una enmienda recién abierta y no un defecto. Ninguna magnitud está aprobada.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

import runtime_shadow as rs
import runtime_shadow_evidence as ev
from clinical_core import amendment_5 as a5
from clinical_core import cerebral_substrate as x5

ROOT = Path(__file__).resolve().parent
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_5.json"


@pytest.fixture(autouse=True, scope="module")
def _fifth_amendment_tree():
    """PHASE2_AMENDMENT_6: este archivo prueba lo que la QUINTA enmienda dejó, así que lee el árbol tal como ella lo
    dejó —las inserciones de la sexta etapa revertidas y su campo de perfil y sus archivos ocultos—. El árbol vivo
    tiene sus propias pruebas, en el archivo de la sexta. Es la misma adaptación que la apertura de la quinta obligó
    a hacerle al archivo de la cuarta, y por la misma razón: una etapa sólo sabe deshacer SUS inserciones, así que
    preguntarle directamente al árbol vivo la deja leyendo bytes que ella no escribió.

    El árbol se le pide a la etapa MÁS NUEVA, resuelta desde el linaje (TD-185), y no a una etapa nombrada.
    """
    from test_core_stage import NEWEST as newest
    with pytest.MonkeyPatch.context() as patch:
        newest.amendment_5_tree(patch)
        ev.core_lineage_cache_clear()
        yield
        ev.core_lineage_cache_clear()


def record() -> dict:
    return json.loads(RECORD.read_text(encoding="utf-8"))


# -- A. la etapa, y qué declara ----------------------------------------------------------------------------------
def test_a1_la_etapa_declara_su_predecesor_sus_archivos_y_su_registro():
    assert a5.REVISION == "PHASE2_AMENDMENT_5" and a5.PREDECESSOR == "PHASE2_AMENDMENT_4"
    # PHASE2_AMENDMENT_6: bajo la fixture de árbol de arriba, la sexta ENSANCHA `a5.OWN` con sus dos archivos, para
    # que la quinta los oculte de los listados anteriores. Lo que esta prueba protege —que la etapa declara SUS dos
    # archivos— no se afloja: se exige que los suyos estén y que lo añadido sea EXACTAMENTE lo de la sexta y nada más.
    from clinical_core import amendment_6 as _a6
    assert a5.OWN[:2] == ("clinical_core/amendment_5.py", "clinical_core/cerebral_substrate.py")
    assert tuple(a5.OWN[2:]) == _a6.OWN, "lo añadido por la vista es exactamente lo de la sexta"
    assert a5.RECORD == RECORD and RECORD.exists()
    assert set(a5.REVERSAL) == {"clinical_core/derived.py", "clinical_core/decision_pack.py"}
    assert a5.NEW_COMMON == (), "los dos archivos ya eran de la cuarta: su reversión no necesita ampliarse"


def test_a2_no_anade_nada_al_nucleo_ejecutable_y_eso_es_una_afirmacion():
    """`integration` no importa el lector del sustrato: lo lee la capa de desarrollo de la Fase 3, en la sombra."""
    assert a5.EXECUTABLE_ADDITIONS == ()
    for name in ("integration.py", "derived.py", "state.py", "systemic_consciousness.py", "encephalopathy.py"):
        texto = (ROOT / "clinical_core" / name).read_text(encoding="utf-8")
        assert "import cerebral_substrate" not in texto and "from .cerebral_substrate" not in texto, name
    # y el módulo de etapa sí lo importa, porque es su archivo
    assert "from . import cerebral_substrate as x5" in (ROOT / "clinical_core" / "amendment_5.py").read_text(
        encoding="utf-8")


# -- B. invariancia: con los tres campos UNSET no cambia nada -------------------------------------------------------
def test_b1_los_tres_campos_estan_unset_por_omision_y_el_lector_no_existe():
    from clinical_core.derived import DEFAULT_PROFILE, PARAMETERS, PROVISIONAL
    for name in x5.NEW_PROFILE_FIELDS:
        assert getattr(DEFAULT_PROFILE, name) is None, name
        assert name in PARAMETERS and PARAMETERS[name][0] == PROVISIONAL, name
    assert x5.reader_active(DEFAULT_PROFILE) is False
    assert x5.substrate_burden(26.0, None, None) == 0.0
    # y sin regla, dos cargas sobre la coordenada son la de la entrega sola: exactamente lo de antes de esta etapa
    assert x5.combine_reversible(0.3, 0.9, None) == 0.3


def test_b2_una_declaracion_a_medias_no_es_un_lector():
    """Un mapeo sin ganancia, o una ganancia sin mapeo, es media declaración y lee como si no hubiera lector."""
    import dataclasses
    from clinical_core.derived import DEFAULT_PROFILE
    mapping = ((70.0, 0.0), (54.0, 0.25), (40.0, 0.60), (20.0, 1.0))
    solo_mapeo = dataclasses.replace(DEFAULT_PROFILE, cerebral_glucose_mapping=mapping)
    solo_ganancia = dataclasses.replace(DEFAULT_PROFILE, cerebral_glucose_gain=1.0)
    assert x5.reader_active(solo_mapeo) is False and x5.reader_active(solo_ganancia) is False
    completo = dataclasses.replace(DEFAULT_PROFILE, cerebral_glucose_mapping=mapping, cerebral_glucose_gain=1.0)
    assert x5.reader_active(completo) is True
    assert x5.substrate_burden(26.0, mapping, 1.0) == pytest.approx(0.88)


def test_b3_la_fisica_falla_cerrado_ante_lo_que_no_representa():
    for malo in (((54.0, 0.25), (70.0, 0.0)), ((70.0, 0.5), (54.0, 0.2)), ((-5.0, 0.1),), ((70.0, 2.0),), ()):
        with pytest.raises(x5.SubstrateError):
            x5.check_mapping(malo)
    for malo in (-1.0, float("nan"), True, "0.5"):
        with pytest.raises(x5.SubstrateError):
            x5.check_gain(malo)
    for malo in ("AVERAGE", "", 1):
        with pytest.raises(x5.SubstrateError):
            x5.check_rule(malo)


# -- C. el linaje sigue reconstruyendo, y la Enmienda 4 se preserva entera -------------------------------------------
def test_c1_la_enmienda_4_se_reconstruye_byte_a_byte_y_su_digesto_recomputa():
    assert all(a5.proofs().values()), a5.proofs()
    assert a5.amendment_4_digest_now() == a5.AMENDMENT_4_DIGEST
    dicho = a5.amendment_4_verifies()
    assert dicho["verifies"] is True and dicho["member"] == "PHASE2_AMENDMENT_4"


def test_c2_el_cierre_y_las_tres_enmiendas_anteriores_recomputan_a_traves_de_esta_etapa():
    cierre = a5.historical_closure_verifies()
    assert cierre["reversal_proven"] and cierre["closure_digest_recomputes"] and cierre["common_untouched"]
    assert a5.amendment_3_digest_now() == a5.AMENDMENT_3_DIGEST
    assert a5.amendment_2_digest_now() == a5.AMENDMENT_2_DIGEST
    assert a5.amendment_1_verifies()["digest_recomputes"] is True


def test_c3_el_linaje_la_lleva_como_quinto_miembro_con_su_registro():
    """PHASE2_AMENDMENT_6: la quinta ya no es el último miembro, es el QUINTO de seis. Lo que esta prueba protege no
    se afloja: su posición, su padre, su módulo de etapa, su registro y que su digesto sea el de SU árbol —que bajo
    la fixture de arriba es exactamente lo que ella dejó—. Lo único que cambia es por dónde se la pide."""
    entrada = rs.CORE_LINEAGE[5]
    assert entrada.version_id == "PHASE2_AMENDMENT_5" and entrada.parent == "PHASE2_AMENDMENT_4"
    assert entrada.reversal == "clinical_core.amendment_5"
    assert entrada.record == "docs/revision/PHASE2_AMENDMENT_5.json"
    assert entrada.digest == a5.amended_core_digest_now(), "el digesto del linaje es el de SU árbol"
    # y la cuarta sigue ahí, intacta
    cuarta = rs.CORE_LINEAGE[4]
    assert cuarta.version_id == "PHASE2_AMENDMENT_4" and cuarta.digest == a5.AMENDMENT_4_DIGEST
    # y la sexta la nombra como su predecesora, que es lo que la deja en su sitio y no la reemplaza
    from clinical_core import amendment_6 as a6
    assert a6.PREDECESSOR == "PHASE2_AMENDMENT_5" and a6.AMENDMENT_5_DIGEST == entrada.digest


# -- D. certificada, y la compuerta lo dice ---------------------------------------------------------------------
#: 2026-12-22, promoción técnica (`TD-462`). Las tres pruebas de esta serie afirmaban el estado **abierto**: que el
#: registro decía `CANDIDATE`, que el índice la llevaba sin pin de bytes y que el registro enumeraba lo que
#: certificar **exigiría**. Las tres se adaptan al estado nuevo y **lo que protegen no se afloja, se endurece**:
#: donde antes bastaba leer la palabra `CANDIDATE`, ahora `successor_status` sólo devuelve `CERTIFIED` si el bloque
#: trae su evidencia —el digesto de la entrada, una cabeza de 40 hex, la suite sin fallas ni errores y las
#: regresiones sin fallidas—, de modo que la aserción pasó de comprobar una palabra a comprobar una corrida. El
#: estado anterior no se borra del registro: vive en `the_candidate_window` y `what_certifying_required`, y `d3` lo
#: comprueba. Es la misma forma en que la Enmienda 4 adaptó sus dos pruebas al certificarse.
@pytest.mark.real_core_lineage
def test_d1_el_estado_sale_del_registro_y_hoy_es_certificado_con_su_evidencia():
    """Esta prueba lee el estado REAL, nunca la vista previa: el registro manda y la compuerta lo obedece."""
    assert record()["certification"]["status"] == "CERTIFIED"
    # CERTIFIED aquí no es la palabra: `successor_status` devuelve CERTIFIED_WITHOUT_EVIDENCE si el bloque no trae
    # la corrida que dice tener, así que esta sola aserción cubre el digesto, la cabeza, la suite y las regresiones.
    assert ev.successor_status(rs.CORE_LINEAGE[5]) == "CERTIFIED"
    # PHASE2_AMENDMENT_6: la compuerta habla del núcleo ACTIVO, y desde la apertura de la sexta ése ya no es la
    # quinta. Lo que esta prueba protege —que el estado sale del registro y la compuerta lo obedece— se endurece en
    # vez de aflojarse: se comprueba que la compuerta OBEDECE a la sexta, cuyo registro dice CANDIDATE, y que por
    # eso rechaza nombrando la condición y el estado, en lugar de dar por buena a la quinta porque antes lo era.
    veredicto = ev.core_lineage_verdict()
    assert veredicto["ok"] is False and veredicto["failed"] == ["active_core_certified"]
    assert veredicto["historical_closure_verifies"], "el cierre sigue recomputando a través de las dos etapas"
    assert veredicto["active_core_in_lineage"] and veredicto["active_core_recomputes"]
    assert "CANDIDATE" in ev.core_lineage_reason() and "PHASE2_AMENDMENT_6" in ev.core_lineage_reason()


def test_d2_el_indice_la_lleva_como_registro_de_linaje_con_su_pin_de_bytes():
    import hashlib

    import historical_records as hr
    indice = json.loads((ROOT / "docs" / "revision" / "HISTORICAL_RECORD_INDEX.json").read_text(encoding="utf-8"))
    entrada = indice["records"]["PHASE2_AMENDMENT_5.json"]
    assert entrada["class"] == hr.LINEAGE_RECORD, "certificada, deja de ser la clase abierta"
    # PHASE2_AMENDMENT_6: y la sexta, recién abierta, entra con la clase ABIERTA y SIN pin de bytes, que es
    # exactamente lo que la quinta tenía antes de certificarse. El contraste es el punto: certificarse es lo que
    # añade el pin, y abrir una etapa no se lo quita a la anterior.
    sexta = indice["records"]["PHASE2_AMENDMENT_6.json"]
    assert sexta["class"] == hr.LINEAGE_RECORD_OPEN and set(sexta) == {"class"}
    assert set(entrada) == {"class", "file_sha256"}, "y por eso ya lleva el pin de bytes que la abierta no llevaba"
    bytes_del_registro = (ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_5.json").read_bytes()
    assert entrada["file_sha256"] == hashlib.sha256(bytes_del_registro).hexdigest(), "el pin es de ESTOS bytes"
    assert hr.index_problems() == [], "y el índice vuelve a no tener ningún problema"


def test_d3_el_registro_dice_lo_que_certificar_exigio_y_lo_que_sigue_sin_afirmar():
    dicho = record()
    certificacion = dicho["certification"]
    # PHASE2_AMENDMENT_6: el digesto certificado es el de SU entrada del linaje, no el del último miembro, que
    # desde la apertura de la sexta es otro. Lo que la prueba protege no cambia: el registro certifica exactamente
    # el digesto que el linaje le atribuye a la quinta, y no uno cualquiera.
    assert certificacion["certified_core_digest"] == rs.CORE_LINEAGE[5].digest
    # Lo que el registro exigía sigue escrito, con su texto, y ahora se puede contrastar con lo que la corrida dio.
    exige = certificacion["what_certifying_required"]
    assert any("0 failures and 0 errors" in text for text in exige)
    assert any("omission by configuration" in text for text in exige)
    assert certificacion["full_suite"]["failures"] == 0 and certificacion["full_suite"]["errors"] == 0
    assert certificacion["full_suite"]["manifest"]["missing"] == 0
    assert certificacion["regressions"]["failed"] == 0 and certificacion["regressions"]["passed"] > 0
    assert "CANDIDATE" in certificacion["the_candidate_window"], "la ventana abierta no se borra del registro"
    # Y lo que la certificación TÉCNICA sigue sin afirmar es exactamente lo de antes: no cambió al certificarse.
    assert any("COMMON_CORE_RUNTIME_AUTHORITY stays False" in text for text in dicho["not_claimed"])
    assert any("no clinical validation" in text for text in dicho["not_claimed"])
    assert dicho["invariance"]["read_by_the_integration_step"] is False
    assert dicho["what_it_adds"]["initial_candidate_rule"] == "MAXIMUM"
