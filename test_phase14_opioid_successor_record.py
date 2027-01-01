"""`TD-2254` · Las guardas del registro SUCESOR del paquete de revisión del opioide.

**Sin portón del linaje, a propósito.** La condición que el antecesor declara de sí mismo es la compuerta de linaje
**negándose** a abrir la sombra común (`generated_under.the_lineage_gate_refused_the_active_core: True`), de modo que la
corrida en la que este registro se reproduce es la que **no** lleva la vista previa de certificación. Por eso este
archivo no importa `lineage_gate`: ponérselo lo saltaría entero justo en la corrida que lo ejercita. Con la vista previa
activa la compuerta no se niega, y entonces lo que se exige no es la reproducción sino que la diferencia esté
**acotada** a lo que la condición decide. Las dos ramas se escriben; ninguna se salta.

QUÉ PRUEBAN, y en los dos sentidos:

* el sucesor está **sellado, indexado y bien formado**, y nombra a su antecesor por su digesto de archivo;
* el antecesor sigue donde estaba, **byte a byte**, con el digesto que el índice le fijaba antes de esta línea;
* la diferencia es **un solo campo** y las **dieciocho trayectorias son idénticas**;
* **no hubo revisión humana que transferir**, porque el antecesor declara que nadie lo revisó, y el sucesor copia esa
  declaración en vez de reescribirla; no se fabrica ningún juicio ni ninguna firma;
* la pantalla de revisión **rechaza** el sucesor por su identificador y **sigue aceptando** el conjunto fijado;
* el acceso a la representación vigente **falla cerrado** si el sucesor no está sellado.
"""
import json
from pathlib import Path

import pytest

import historical_records as hr
import test_opioid_review_set as ors
import test_opioid_successor_analysis as osr
import test_tone_successor_analysis as sr
from test_phase14_tone_successor_records import _content, _judgment_shapes

ROOT = Path(__file__).resolve().parent


# -- F · el sucesor del opioide: el caso en que NO hubo revisión que transferir -----------------------------------
def test_f1_el_sucesor_del_opioide_esta_sellado_indexado_y_nombra_a_su_antecesor():
    record = osr.stored_successor()
    assert hr.record_problems(record) == []
    entry = hr.load_index(ROOT)["records"][osr.SUCCESSOR_PATH.name]
    assert entry["class"] == hr.VERSIONED and entry["record_id"] == osr.SUCCESSOR_ID
    assert entry["record_digest"] == record["record_digest"]
    assert entry["file_sha256"] == hr.file_sha256(osr.SUCCESSOR_PATH)
    assert record["provenance"]["supersedes"] == {"record": ors.SET_PATH.name,
                                                  "file_sha256": hr.file_sha256(ors.SET_PATH)}
    # y el antecesor sigue byte a byte, con el digesto que el índice le fijaba antes de esta línea
    assert hr.load_index(ROOT)["records"][ors.SET_PATH.name]["record_digest"] == (
        "95925054b1ad930bc48b28e6845a26cc98ee15341bb77e70f0e457479fd6e3b0")
    assert hr.record_problems(json.loads(ors.SET_PATH.read_text(encoding="utf-8"))) == []


def test_f2_el_contenido_es_el_que_el_codigo_de_hoy_produce_y_la_diferencia_es_un_solo_campo():
    """La reproducción se exige **bajo la misma condición de la compuerta**, que es la que el antecesor declara: la
    sombra común negándose. Con la vista previa de certificación activa la compuerta **no** se niega, de modo que ese
    registro no es el que el código produce, y eso es otra condición y no un fallo: se declara y se acota, nunca se
    salta. Las dieciocho trayectorias se comparan en las dos condiciones, porque son del motor heredado."""
    almacenado = osr.stored_successor()
    misma = ors.current_condition() == almacenado["generated_under"]["the_lineage_gate_refused_the_active_core"]
    if misma:
        assert osr.reproduce_successor() == sr._content(almacenado)
        assert osr.build_successor() == almacenado
    else:
        # Lo que se exige en la otra condición es que la diferencia esté ACOTADA a lo que la condición decide: la
        # declaración de la condición, la negativa de la sombra, el bloque de sucesión que mide esa misma diferencia,
        # y los dos digestos que son su consecuencia. Si tocara un escenario, una serie o un título, esto lo diría.
        permitido = (".generated_under", ".summary.shadow_failures", ".succession",
                     ".provenance.source_data_digest", ".record_digest")
        # `TD-2605` (2027-01-01): hay una SEGUNDA causa, distinta de la condición de la compuerta, y se separa en vez
        # de ensancharle la lista. `TD-2550` reparó la prosa de `test_next_family_analysis.py` --afirmaba que el
        # núcleo vivo es un candidato del linaje, que el generador **no mide**-- y esa reparación cambia el archivo,
        # así que mueve su huella y el `generating_code_fingerprint` que la resume. Lo que NO mueve es el contenido:
        # con la octava certificada esa rama del generador ni siquiera se emite. Por eso estas dos rutas se admiten
        # **sólo** acompañadas de la prueba de que nada publicado se movió por ellas, que es el `fuera` de abajo más
        # el `.items` de después: si la reparación hubiera tocado un escenario, una serie o un título, seguiría roja.
        por_el_generador = (".provenance.generating_code", ".provenance.generating_code_fingerprint")
        diferencia = sorted(ors.regeneration_difference(almacenado, osr.build_successor()))
        fuera = [ruta for ruta in diferencia if not ruta.startswith(permitido + por_el_generador)]
        assert fuera == [], fuera
        del_generador = [ruta for ruta in diferencia if ruta.startswith(por_el_generador)]
        if del_generador:
            # la huella del generador se movió: entonces el fingerprint TIENE que haberse movido con ella, y al revés
            assert any(ruta.startswith(".provenance.generating_code.") for ruta in del_generador), del_generador
            assert ".provenance.generating_code_fingerprint" in del_generador, del_generador
        assert ".generated_under.the_lineage_gate_refused_the_active_core" in diferencia
        assert not any(ruta.startswith(".items") for ruta in diferencia)
    assert sr.differences(osr.predecessor()["items"], osr.build_successor()["items"]) == []
    assert sr.differences(osr.predecessor()["items"], almacenado["items"]) == []
    # lo que el registro ALMACENADO declara de la diferencia es un solo campo, se mida cuando se mida
    medido = almacenado["succession"]["measured_differences"]
    assert medido["fields_that_differ"] == 1 and medido["by_section"] == {"summary": 1}
    filas = medido["every_field_that_differs"]
    assert [fila["path"] for fila in filas] == ["/summary/shadow_failures[0]"]
    assert "PHASE2_AMENDMENT_5" in filas[0]["predecessor"] and "PHASE2_AMENDMENT_8" in filas[0]["successor"]
    if misma:                                     # y en su propia condición, vuelto a medir hoy
        assert osr.measured()["every_field_that_differs"] == filas


def test_f3_no_hubo_revision_humana_que_transferir_y_tampoco_se_fabrica():
    scope = osr.stored_successor()["succession"]["certification_scope"]
    assert scope["the_predecessor_had_no_human_review_either"] is True
    assert scope["ratification_transferred"] is False
    assert scope["the_human_review_does_not_travel"] is True
    assert scope["no_human_review_is_fabricated_here"] is True
    # lo que el ANTECESOR dice de sí mismo, copiado y no reescrito
    declarado = scope["what_the_predecessor_declares_about_that"]
    assert declarado == dict(osr.predecessor()["what_this_set_is_not"])
    assert _judgment_shapes(_content(osr.stored_successor())) == []
    assert _judgment_shapes(osr.stored_successor()["succession"]) == []


def test_f4_la_pantalla_de_revision_no_puede_abrir_el_sucesor_y_si_el_antecesor():
    """El control en las dos direcciones: el lector verifica por identificador y por el pin del índice, así que un
    `set_id` de sucesor tiene que ser RECHAZADO, y el conjunto fijado tiene que seguir cargando sin un problema."""
    rechazado = ors.load_set(osr.SUCCESSOR_PATH)
    assert rechazado["ok"] is False and rechazado["problems"], rechazado
    assert ors.load_set()["ok"] is True


def test_f5_el_sucesor_declara_el_candidato_y_que_no_se_sello_bajo_la_vista_previa():
    bloque = osr.stored_successor()["succession"]["generating_code_and_candidate"]
    assert bloque["core_member"] == "PHASE2_AMENDMENT_8"
    assert bloque["core_member_status_in_the_real_lineage"] == "CANDIDATE"
    # y aquí la vista previa es FALSE, porque la condición que el antecesor declara es la compuerta negándose
    assert bloque["generated_under_the_certification_preview"] is False
    assert osr.stored_successor()["generated_under"]["the_lineage_gate_refused_the_active_core"] is True


def test_f6_el_sucesor_del_opioide_falla_cerrado_si_no_esta_sellado(tmp_path, monkeypatch):
    assert osr.current_record() == osr.stored_successor()
    monkeypatch.setattr(osr, "SUCCESSOR_PATH", tmp_path / "no-existe.json")
    with pytest.raises(FileNotFoundError):
        osr.current_record()
