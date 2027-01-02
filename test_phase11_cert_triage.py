"""Las 124 fallas de la certificación técnica de la Enmienda 7, con su control positivo y su control negativo.

Esta capa **no repara nada**: clasifica. No relaja ninguna guarda, no excluye ningún nombre, no añade ninguna
excepción y no toca ninguna tolerancia. La Enmienda 7 sigue `CANDIDATE` y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en
`False`; la última prueba de este archivo lo comprueba.
"""

from __future__ import annotations

from collections import Counter

import pytest

import test_phase11_cert_triage_analysis as triaje


# -- 1 · la partición ----------------------------------------------------------------------------------------------

def test_a1_las_124_estan_clasificadas_una_sola_vez_cada_una():
    assert len(triaje.CLASIFICACION) == triaje.CORRIDA["fallas_unicas"] == 124
    assert len(set(triaje.CLASIFICACION)) == 124


def test_a2_cada_causa_declara_el_numero_de_pruebas_que_le_corresponde():
    contado = Counter(triaje.CLASIFICACION.values())
    assert dict(contado) == {clave: causa["pruebas"] for clave, causa in triaje.CAUSAS.items()}
    assert sum(causa["pruebas"] for causa in triaje.CAUSAS.values()) == 124


def test_a3_cada_causa_lleva_clase_del_encargo_y_evidencia():
    clases = {"TD-762 (ampliada)", "regresión del candidato", "regresión del candidato, declarada",
              "previa al candidato", "previa al candidato, declarada"}
    for clave, causa in triaje.CAUSAS.items():
        assert causa["clase"] in clases, (clave, causa["clase"])
        assert causa["evidencia"] and all(isinstance(linea, str) and linea for linea in causa["evidencia"]), clave
        assert isinstance(causa["bloquea"], bool)


def test_a4_las_clases_vacias_del_encargo_quedan_dichas_con_su_razon():
    assert set(triaje.CLASES_VACIAS) == {"ambiental", "de reproducibilidad u orden",
                                         "parada de autoridad declarada"}
    for razon in triaje.CLASES_VACIAS.values():
        assert len(razon) > 40
    #: ninguna de las 124 cae en una clase vacía
    assert not set(triaje.CLASIFICACION.values()) & set(triaje.CLASES_VACIAS)


def test_a5_cuantas_cierra_esta_ruta_y_cuantas_no():
    """121 por la ruta técnica del linaje activo; 3 son rojas ya decididas, dos con prohibición expresa de tocarlas."""
    bloquean = sum(c["pruebas"] for c in triaje.CAUSAS.values() if c["bloquea"])
    no = sum(c["pruebas"] for c in triaje.CAUSAS.values() if not c["bloquea"])
    assert (bloquean, no) == (121, 3)
    assert bloquean + no == 124


# -- 2 · la puerta del recorrido -------------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def recorrido():
    return triaje.puerta_del_recorrido()


def test_b1_el_recorrido_esconde_los_archivos_propios_de_la_ultima_etapa(recorrido):
    """La puerta hace una parte de su trabajo: por eso el defecto no salta a la vista."""
    assert recorrido["propios_de_la_ultima_etapa_en_el_recorrido"] == []


def test_b2_y_ahora_devuelve_los_bytes_de_la_sexta_de_todos_los_declarados(recorrido):
    """La otra parte del trabajo, REPARADA (``TD-762``, 2026-12-30).

    Lo que esta misma medición daba ANTES de la reparación, y por lo que la causa A existía: **14** archivos
    declarados leídos con sus bytes VIVOS y **0** leídos como los dejó la sexta. Ahora da exactamente lo contrario.
    No se aflojó nada: la primera aserción nombraría cualquier archivo declarado que volviera a leerse vivo, que es
    la misma mordida en el otro sentido.
    """
    assert recorrido["declarados_con_bytes_vivos"] == []
    assert len(recorrido["declarados_con_bytes_historicos"]) >= 14


# -- 3 · el control, en las dos direcciones --------------------------------------------------------------------------

@pytest.fixture(scope="module")
def control():
    return triaje.control_del_mapa_de_fuentes()


def test_c1_la_vista_sola_devuelve_ya_el_digesto_sellado(control):
    """ANTES de la reparación de ``TD-762`` la vista sola daba ``21605c1b…`` y hacía falta el control positivo para
    llegar al sellado ``3afa71b2…``. Ahora la vista lo devuelve por sí misma. El control positivo sustituye los
    mismos digestos y da el mismo valor, así que ``c2`` sigue probando lo que probaba, y ``c3`` sigue mordiendo."""
    assert control["antes"] == control["sellado"]


def test_c2_el_control_positivo_devuelve_el_digesto_sellado_exacto(control):
    """Exacto, no «parecido»: el mismo digesto que el paquete fijó al congelarse."""
    assert control["control_positivo"] == control["sellado"]
    assert control["archivos_sustituidos"] >= 14


def test_c3_el_control_negativo_muerde(control):
    """Un byte distinto en un solo archivo, o ceros, y el digesto ya no es el sellado."""
    assert control["control_negativo_un_archivo"] != control["sellado"]
    assert control["control_negativo_ceros"] != control["sellado"]
    assert control["control_negativo_un_archivo"] != control["control_negativo_ceros"]


# -- 4 · la segunda puerta --------------------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def segunda():
    return triaje.segunda_puerta()


def test_d1_la_guarda_de_bytes_ya_no_declara_tocado_ningun_archivo_del_cierre(segunda):
    """ANTES de la reparación de ``TD-762`` esta guarda declaraba TOCADOS exactamente los **15** archivos de cierre
    de la reparación en cascada, los 15 declarados por la séptima. Ahora no declara ninguno, y las otras tres
    condiciones del cierre —que ya estaban en pie— siguen en pie (``d2``)."""
    assert segunda["common_untouched"] is True
    assert segunda["tocados"] == []


def test_d2_y_las_otras_tres_condiciones_del_cierre_siguen_en_pie(segunda):
    """La causa es una lectura de bytes, no una reversión rota: lo demás del cierre verifica."""
    assert segunda["reversal_proven"] is True
    assert segunda["closure_digest_recomputes"] is True
    assert segunda["closure_record_states_it"] is True


# -- 5 · lo que el triaje NO cambia -----------------------------------------------------------------------------------

@pytest.mark.real_core_lineage
def test_e1_la_compuerta_real_sigue_negando_solo_la_certificacion():
    """Sin vista previa y sin vistas instaladas: la única condición negada es que la etapa activa no está certificada.

    *[`TD-1301`, 2026-12-31: antes esta prueba fijaba `active_core == "PHASE2_AMENDMENT_7"`, un pin al miembro **más
    nuevo** del linaje, que la OCTAVA enmienda rompió sin que la compuerta real cambiara ni una condición. Lo que la
    prueba protege --que de las condiciones de la compuerta la **única** negada sea la certificación, y que lo esté
    porque la etapa activa es un candidato-- es idéntico; lo que deja de haber es un literal que cada etapa nueva
    vuelve falso. El miembro activo se lee del linaje, y que el veredicto hable de ESE miembro se exige igual.]*
    """
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    veredicto = ev.core_lineage_verdict()
    # *[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* La única condición negada era la certificación, y el
    # apartado 4 del mandato la cerró. Lo que esta prueba protege --que el triaje no cambia ni una condición de la
    # compuerta real, y que el veredicto hable del miembro activo-- es idéntico, y queda más estricto: antes se
    # exigía UNA condición negada y ahora se exige el valor de las cuatro, con el estado leído del registro.
    import json
    from pathlib import Path
    active = rs.CORE_LINEAGE[-1]
    declared = json.loads((Path(__file__).resolve().parent / active.record).read_text())["certification"]["status"]
    assert declared in (rs.CANDIDATE, rs.CERTIFIED)
    certified = declared == rs.CERTIFIED
    assert veredicto["failed"] == ([] if certified else ["active_core_certified"]), veredicto
    assert veredicto["active_core"] == active.version_id
    assert veredicto["status"] == ev.successor_status(active) == declared
    assert veredicto["ok"] is certified and veredicto["active_core_certified"] is certified
    assert [v.version_id for v in rs.CORE_LINEAGE
            if not ev._is_the_historical_root(v) and ev.successor_status(v) == rs.CANDIDATE] == [
        "PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7"] + ([active.version_id] if not certified else [])


def test_e2_clasificar_no_promueve_nada():
    import runtime_shadow as shadow
    assert shadow.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_e3_el_censo_de_modulos_raiz_no_se_mueve():
    """Las dos capas llevan prefijo `test_`, así que el censo sellado sigue donde estaba."""
    import test_physiology_provenance as provenance
    assert provenance.reader_census()["application_root_modules"] == 370
