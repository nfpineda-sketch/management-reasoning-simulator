"""PHASE2_AMENDMENT_7: que la etapa esté bien abierta, que no cambie nada y que el linaje siga reconstruyendo.

Lo que protege: que la Enmienda 6 se preserve ENTERA y se recompute desde el árbol vivo; que el cierre histórico y
las enmiendas 1, 2, 3, 4 y 5 sigan reconstruyendo a través de esta etapa; que el campo nuevo esté `None` por omisión
y que, por tanto, **ningún comportamiento comprometido cambie**; que el mecanismo no introduzca **ninguna magnitud**;
y que el estado de la enmienda se lea de su registro y no de una constante.

Lo que NO protege: nada está certificado todavía. El estado es `CANDIDATE` y la compuerta lo rechaza, que es el
estado declarado de una enmienda recién abierta y no un defecto. Ninguna magnitud está aprobada, la regla
`arrival_impairment_provenance_rule` está **definida y no elegida**, y la recuperación y la recaída **no** están
implementadas: son el tramo siguiente del itinerario.

Por qué existe este archivo: la guarda `por_forma == esperados` de `test_phase2_amendment_3_lineage.py` deriva del
linaje un archivo por miembro. Al abrir la séptima enmienda el miembro entró en `CORE_LINEAGE` y su archivo no se
escribió, así que la guarda cayó, correctamente, sobre su propia ausencia.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import runtime_shadow as rs
import runtime_shadow_evidence as ev
from clinical_core import amendment_7 as a7

ROOT = Path(__file__).resolve().parent
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_7.json"


def _live_tree() -> dict:
    """Every source of the live package by SHA-256, read from disk. Used to PROVE that verifying the lineage, and
    the negative control inside it, leave the tree byte for byte as they found it."""
    return {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted((ROOT / "clinical_core").rglob("*.py"))
            if "__pycache__" not in path.parts and path.is_file() and not path.name.startswith(".")}


def record() -> dict:
    return json.loads(RECORD.read_text(encoding="utf-8"))


def entry():
    """La entrada de linaje de ESTA etapa, resuelta POR SU NOMBRE y no por su posición.

    `CORE_LINEAGE[-1]` nombraría a otra etapa en cuanto se abra la octava: la prueba seguiría verde en lo que afirma,
    pero lo afirmaría de la etapa equivocada. Buscarla por nombre falla si la entrada desaparece, que es lo que estas
    pruebas deben proteger.
    """
    found = [member for member in rs.CORE_LINEAGE if member.version_id == "PHASE2_AMENDMENT_7"]
    assert len(found) == 1, [member.version_id for member in rs.CORE_LINEAGE]
    return found[0]


def test_la_etapa_esta_en_el_linaje_y_su_predecesora_es_la_sexta():
    """Está declarada, ocupa la posición que el linaje le da y su predecesora es la sexta.

    *[2026-12-31, PHASE2_AMENDMENT_8]* Ya no es la última: la octava se abrió encima. Lo que esta prueba afirma es
    lo que no depende de eso —que la entrada existe, que su padre es la sexta y que el módulo de etapa declara lo
    mismo—, y la posición se lee del propio linaje en vez de escribirse como `[-1]`.
    """
    assert entry().version_id == "PHASE2_AMENDMENT_7" and entry().parent == "PHASE2_AMENDMENT_6"
    names = [member.version_id for member in rs.CORE_LINEAGE]
    assert names[names.index("PHASE2_AMENDMENT_7") - 1] == "PHASE2_AMENDMENT_6"
    assert a7.REVISION == "PHASE2_AMENDMENT_7" and a7.PREDECESSOR == "PHASE2_AMENDMENT_6"


def test_el_estado_se_lee_del_registro_y_dice_candidate():
    """CANDIDATE no es un defecto: es el estado declarado de una etapa recién abierta, y la compuerta LO LEE."""
    assert record()["amendment"] == "PHASE2_AMENDMENT_7"
    assert record()["certification"]["status"] == "CANDIDATE"
    assert ev.successor_status(entry()) in (rs.CANDIDATE, rs.CERTIFIED)


def test_el_digesto_de_esta_etapa_se_recomputa_y_coincide_con_su_entrada():
    """El digesto de ESTA etapa se recomputa desde el árbol vivo y coincide con el que su entrada declara.

    *[2026-12-31, PHASE2_AMENDMENT_8]* Mientras ésta fue la etapa activa, `amended_core_digest_now()` —el digesto del
    árbol vivo con los archivos de la etapa dentro— ERA el suyo. Con la octava abierta el árbol vivo es el de la
    octava, así que el digesto de ésta es el que la octava RECONSTRUYE reviertiendo sus propias inserciones, que es
    exactamente lo que el linaje promete. Bajo la fixture de árbol de arriba las dos lecturas coinciden, y se
    comprueban las dos.
    """
    from test_core_stage import NEWEST as newest
    if newest.REVISION == "PHASE2_AMENDMENT_7":
        assert a7.amended_core_digest_now() == entry().digest
    else:
        assert newest.amendment_7_digest_now() == entry().digest
        assert a7.amended_core_digest_now() == entry().digest


def test_las_seis_anteriores_se_reconstruyen_desde_la_septima():
    """Lo que protege el linaje: cada etapa anterior se RECONSTRUYE desde la viva, no se guarda aparte."""
    for verifies in (a7.amendment_1_verifies, a7.amendment_2_verifies, a7.amendment_3_verifies,
                     a7.amendment_4_verifies, a7.amendment_5_verifies, a7.amendment_6_verifies,
                     a7.historical_closure_verifies):
        result = verifies()
        # Una lista VACIA es el resultado bueno (`touched: []` = no se toco nada), asi que `all(values())` la leeria
        # al reves: cada clave se comprueba por lo que significa.
        for key, value in result.items():
            if isinstance(value, (list, tuple, set)):
                assert len(value) == 0, (verifies.__name__, key, value)
            else:
                assert value, (verifies.__name__, key, value)


def test_la_etapa_no_introduce_ninguna_magnitud():
    """El mecanismo LEE sus cantidades; no declara ninguna nueva. Lo afirma el registro y lo comprueba el módulo."""
    assert record()["magnitudes_introduced"] in ((), [], None, 0) or len(record()["magnitudes_introduced"]) == 0
    assert a7.EXECUTABLE_ADDITIONS == ()


def test_el_campo_nuevo_esta_apagado_por_omision():
    """Por eso ningún comportamiento comprometido cambia: la regla está definida y NO elegida."""
    from clinical_core import derived as dv
    for field in a7.NEW_PROFILE_FIELDS:
        assert getattr(dv.CoreProfile(), field, None) is None, field


def test_la_reversion_de_sus_inserciones_esta_probada():
    """Las inserciones declaradas se revierten byte a byte: es lo que hace reconstruible al predecesor."""
    proofs = a7.proofs()
    assert proofs and all(proofs.values()), proofs



@pytest.fixture(autouse=True)
def _seventh_amendment_tree(request):
    """PHASE2_AMENDMENT_8: este archivo prueba lo que la SÉPTIMA enmienda dejó, así que lee el árbol tal como ella lo
    dejó —las inserciones de la octava etapa revertidas y su campo de perfil y sus archivos ocultos—. El árbol vivo
    tiene sus propias pruebas, en el archivo de la octava. Es la misma adaptación que la apertura de la séptima
    obligó a hacerle al archivo de la sexta, y por la misma razón: una etapa sólo sabe deshacer SUS inserciones, así
    que preguntarle directamente al árbol vivo la deja leyendo bytes que ella no escribió.

    El árbol se le pide a la etapa MÁS NUEVA, resuelta desde el linaje (TD-185), y no a una etapa nombrada. No se
    instala para las pruebas marcadas `live_core_tree`, cuyo asunto es el núcleo VIVO y no el árbol de esta enmienda:
    una vista histórica compone sobre la etapa activa y distorsiona lo que la cadena responde (`TD-690`, FD-A7-17).
    """
    if request.node.get_closest_marker("live_core_tree"):
        yield
        return
    from test_core_stage import NEWEST as newest
    with pytest.MonkeyPatch.context() as patch:
        if newest.REVISION != "PHASE2_AMENDMENT_7":
            newest.amendment_7_tree(patch)
        ev.core_lineage_cache_clear()
        yield
        ev.core_lineage_cache_clear()


# -- TD-615: la reparación del mecanismo, declarada como inserción ---------------------------------------------------
#
# Por qué estas pruebas existen. La reparación de raíz de `TD-615` --leer `_live` UNA vez y pasarle el texto a los dos
# consumidores, en vez de leerlo dos veces por eslabón y encadenar, que cuesta 2**n lecturas-- toca 22 fuentes de
# `clinical_core/`, y el digesto del núcleo cubre todas sus fuentes. Sin declararla, esas ediciones SOBREVIVEN a la
# reversión y cambian el digesto del árbol reconstruido de cada miembro anterior: eso es exactamente lo que
# `test_las_seis_anteriores_se_reconstruyen_desde_la_septima` informaba con
# `('amendment_1_verifies', 'digest_recomputes', False)`. Recalcular un digesto histórico sellado está PROHIBIDO y no
# se intentó: la vía es declarar lo insertado, por lo que es --un cambio del MECANISMO DE RECONSTRUCCIÓN, no de la
# física-- y revertirlo al reconstruir cualquier miembro anterior.
#
# Lo que estas pruebas NO dicen: nada de esto certifica la séptima enmienda, que sigue `CANDIDATE`, ni aprueba ninguna
# magnitud, ni amplía ninguna autoridad.


def test_la_reparacion_del_mecanismo_esta_declarada_por_lo_que_es():
    """Las dos partes de la declaración están separadas, son disjuntas y suman la tabla entera."""
    assert set(a7.PHYSICS_REVERSAL) | set(a7.MECHANISM_REVERSAL) == set(a7.REVERSAL)
    assert not set(a7.PHYSICS_REVERSAL) & set(a7.MECHANISM_REVERSAL), "física y mecanismo no se mezclan"
    assert sorted(a7.PHYSICS_REVERSAL) == ["clinical_core/decision_pack.py", "clinical_core/derived.py"]
    assert len(a7.MECHANISM_REVERSAL) == 21
    # La edición se declara UNA vez y cada archivo la referencia: así una copia no puede derivar de las otras sin que
    # nadie lo note. Es un hecho medido de la reparación, no una conveniencia: su diff entero se reduce a cinco líneas.
    assert all(pairs is a7.MECHANISM_EDIT for pairs in a7.MECHANISM_REVERSAL.values())
    # El módulo de ESTA etapa recibió la misma reparación y NO se declara: está en `OWN`, así que ningún árbol anterior
    # lo contiene y no hay un "antes" suyo que reconstruir. Su física tampoco fue tocada por la reparación.
    assert "clinical_core/amendment_7.py" in a7.OWN and "clinical_core/amendment_7.py" not in a7.REVERSAL
    assert "clinical_core/arrival_consciousness.py" in a7.OWN
    # Y la reparación no es una magnitud: la etapa sigue sin introducir ninguna.
    assert a7.EXECUTABLE_ADDITIONS == () and record()["magnitudes_introduced"] == []


def test_el_registro_dice_lo_que_la_etapa_declara_y_no_otra_cosa():
    """El registro no es prosa libre: lo verificable se recalcula desde el módulo vivo."""
    amended = record()["amended"]
    assert amended["changed_sources"] == sorted(a7.REVERSAL)
    assert amended["changed_sources_physics"] == sorted(a7.PHYSICS_REVERSAL)
    assert amended["changed_sources_mechanism"] == sorted(a7.MECHANISM_REVERSAL)
    assert record()["reversal_proved"] == a7.proofs() and all(a7.proofs().values())
    assert amended["core_digest"] == a7.amended_core_digest_now() == entry().digest


def test_cada_archivo_declarado_se_revierte_byte_a_byte_y_vuelve_a_su_texto_vivo():
    """Byte a byte en los DOS sentidos: revertir da el archivo del predecesor por su SHA fijado, y volver a aplicar lo
    declarado reproduce el archivo vivo EXACTAMENTE. Lo segundo es lo que impide que una declaración 'funcione' por
    quitar de más: un hash que cuadra no demuestra que lo quitado sea sólo lo insertado.

    *[2026-12-31, PHASE2_AMENDMENT_8]* "El archivo vivo" se le pide a la propia etapa (`a7._live`) y ya no al disco.
    Con la octava abierta, el archivo en disco lleva TAMBIÉN sus inserciones, así que reaplicar las de ésta sobre el
    archivo de la sexta da el archivo de ÉSTA y no el del disco, y la comparación contra el disco fallaría diciendo
    que la declaración quita de menos cuando quita exactamente lo suyo. `a7._live` es la indirección que la propia
    etapa usa para leerse, y bajo la vista de la octava devuelve el archivo de la séptima: la garantía —reaplicar lo
    declarado reproduce el archivo de esta etapa EXACTAMENTE— queda igual de apretada."""
    for relative, pairs in a7.REVERSAL.items():
        vivo = a7._live(relative)
        atras = a7.a6_text(relative)
        assert hashlib.sha256(atras.encode("utf-8")).hexdigest() == a7.CORE_AT_AMENDMENT_6[relative], relative
        adelante = atras
        for live, before in reversed(pairs):
            assert adelante.count(before) == 1, (relative, "el ancla de la reinserción no es única")
            adelante = adelante.replace(before, live)
        assert adelante == vivo, relative


def test_los_dos_caminos_de_lectura_dan_el_mismo_archivo_en_cada_peldano():
    """La puerta de BYTES y la de TEXTO responden lo mismo, en cada peldaño y para cada archivo declarado.

    Es la guarda del defecto que esta etapa encontró al declarar 21 archivos que su predecesora no tenía: cada
    `aN_bytes` lee de DISCO el archivo que su propia tabla no declara, y el envoltorio de ruta de una etapa no se
    arrastra dos peldaños hacia abajo, así que `a4_bytes` devolvía los bytes VIVOS de `tone_domain.py` mientras
    `a4_text` devolvía los de la sexta enmienda: el mismo archivo, dos respuestas, según por qué puerta se entrara.
    """
    for relative in a7.REVERSAL:
        assert hashlib.sha256(a7.a6_bytes(relative)).hexdigest() == a7.CORE_AT_AMENDMENT_6[relative], relative
        for texto, bytes_ in ((a7.a6_text, a7.a6_bytes), (a7.a5_text, a7.a5_bytes),
                              (a7.a4_text, a7.a4_bytes), (a7.a2_text, a7.a2_bytes)):
            assert texto(relative).encode("utf-8") == bytes_(relative), (relative, texto.__name__)


def test_el_cierre_y_la_primera_enmienda_recomputan_sus_digestos_sellados():
    """Los valores sellados se VERIFICAN, nunca se reemplazan: se recomputan desde el árbol vivo."""
    from clinical_core import amendment_1 as a1
    assert a7.historical_closure_digest_now() == a1.HISTORICAL_CLOSURE_DIGEST == \
        "22b90a6f7f38929cc5c18aa2000579155b4d9109198e35e29ad3991e81d6ce6a"
    assert a7.amendment_2_digest_now() == a7.AMENDMENT_2_DIGEST
    assert a7.amendment_6_digest_now() == a7.AMENDMENT_6_DIGEST
    cierre = a7.historical_closure_verifies()
    assert cierre["closure_digest_recomputes"] and cierre["reversal_proven"] and cierre["common_untouched"]
    assert cierre["touched"] == [] and cierre["closure_record_states_it"]


def test_control_negativo_alterar_una_fuente_del_nucleo_sigue_siendo_detectable():
    """Sin esto la declaración valdría cero: declarar 21 archivos no puede volver invisible una alteración de ellos.

    La sonda reemplaza `_live`, que es el punto de indirección que el módulo declara para esto («a probe replaces this
    to mutate a protected source»), así que NO escribe en `clinical_core/`: el árbol se comprueba byte a byte antes y
    después, y una alteración real en disco quedaría igualmente atrapada por el mismo SHA.
    """
    antes = _live_tree()
    original = a7._live
    alterado = "clinical_core/tone_domain.py"          # uno de los 21 del mecanismo, no de los dos de la física
    assert alterado in a7.MECHANISM_REVERSAL
    try:
        a7._live = lambda relative: original(relative) + ("\nX_SONDA = 1\n" if relative == alterado else "")
        assert a7.proved(alterado) is False, "la reversión de un archivo alterado no puede probarse"
        cierre = a7.historical_closure_verifies()
        assert cierre["reversal_proven"] is False and cierre["closure_digest_recomputes"] is False, cierre
        assert a7.amendment_1_verifies() == {"digest_recomputes": False, "reversal_proven": False}
        assert a7.amendment_6_verifies()["verifies"] is False
    finally:
        a7._live = original
    assert _live_tree() == antes, "el árbol quedó restaurado byte a byte"
    assert all(a7.proofs().values()) and a7.historical_closure_verifies()["reversal_proven"] is True


def test_verificar_el_linaje_no_escribe_nada_en_el_nucleo():
    """Toda la reconstrucción es de SÓLO LECTURA: no guarda nada, así que no hay nada que pueda quedar obsoleto."""
    antes = _live_tree()
    a7.historical_closure_verifies()
    for verifies in (a7.amendment_1_verifies, a7.amendment_6_verifies):
        verifies()
    assert _live_tree() == antes


def test_el_mapa_de_fuentes_que_llega_de_fuera_pasa_por_la_sustitucion_de_esta_etapa():
    """El accesor uniforme del cierre, al que le ENTREGAN el mapa, no puede confiar en la vista instalada.

    La vista redirige a los lectores que BUSCAN ellos mismos los hashes vivos; un mapa entregado se leyó antes de
    todo eso. Si esta etapa no sustituye sus archivos declarados en él, a3, a2 y a1 sustituyen sólo los de SUS
    tablas, los 21 de la reparación no están en ninguna, y sus hashes reparados pasan de largo: medido,
    `c890c0fbb943…` donde el cierre es `22b90a6f7f38…`.
    """
    from clinical_core import amendment_1 as a1
    vivo = {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (ROOT / "clinical_core").rglob("*.py")
            if "__pycache__" not in path.parts and path.is_file() and not path.name.startswith(".")}
    cierre = a7.closure_sources_of(vivo)
    assert len(cierre) == 141
    digesto = hashlib.sha256(json.dumps(cierre, sort_keys=True).encode("utf-8")).hexdigest()
    assert digesto == a1.HISTORICAL_CLOSURE_DIGEST == rs.PHASE2_DIGEST
    # Idempotente: componerlo dos veces no puede dar otra respuesta.
    assert a7.closure_sources_of(cierre) == cierre
