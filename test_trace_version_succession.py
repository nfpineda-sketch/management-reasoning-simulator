"""La version `CT-2` del registro, y la inmutabilidad de lo que ya estaba escrito.

El encargo del 2026-12-28 pidio «una propuesta versionada para incorporar los campos de encuadre, respetando la
inmutabilidad de los registros historicos». Esto mide las dos mitades de esa frase sobre lo que de verdad quedo:

* **lo que entro**: el encuadre autorizado que el encuentro entrega --la impresion de la entrega que seis casos del
  banco anexan a la presentacion-- llega al registro con procedencia `AUTHORED`, recuperado del banco por el caso que
  el intento ya guarda, sin que el encuentro tenga que retener nada;
* **lo que no se toco**: las seis representaciones ya publicadas siguen byte por byte bajo `CT-1`, la nueva es un
  **sucesor** que nombra a la anterior, y el almacen, puesto a escribir, abre una fila nueva en vez de corregir la
  que habia --y rehusa con `CONFLICT` si alguien intentara cambiar el contenido SIN subir la version.

La mitad de conducta del hueco **no** se cerro y no se simula cerrada: `R1-07.b1` sigue sin ligar porque el traspaso
es material del encuentro, no las palabras de la persona. Sin fisiologia, sin autoridad, sin pantalla nueva y sin
tocar `clinical_core/` ni el lector de ordenes.
"""
from __future__ import annotations

import hashlib
import json
import pathlib

import clinical_trace as ct
import clinical_trace_example as example
import clinical_trace_store as store
import clinical_trace_view as view
import curricular_behaviors as cb
import encounter_framing as ef
import historical_records as hr

RAIZ = pathlib.Path(__file__).resolve().parent
EVENTO = {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
          "learner_input": "Give 250 mL of crystalloid and reassess in five minutes.",
          "execution_status": "executed",
          "state_before": {"observable": {"sbp": 88, "hr": 124}},
          "state_after": {"observable": {"sbp": 96, "hr": 112}}}

#: Los seis casos del banco que anexan una impresion de la entrega. Medido, no declarado a mano.
CON_TRASPASO = tuple(sorted(ef._bank_impressions()))


def _intento(case_id: str) -> dict:
    return {"id": "attempt-probe", "payload": {"session": {"selected_case": case_id}}}


def _bytes(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# == 1 · lo que la version nueva incorpora =============================================================================

def test_la_version_es_CT2_y_la_anterior_sigue_nombrada_en_la_cadena():
    assert ct.VERSION == "CT-2"
    assert example.RECORD_ID.endswith("SUCCESSOR_6")
    assert example.PREVIOUS_RECORD_ID.endswith("SUCCESSOR_5")
    # La cadena crece por el final y nunca se reordena: el primero sigue siendo el primero.
    assert example.FIRST_RECORD_ID.endswith("_V1")
    assert len(example.CHAIN) == 7


def test_el_traspaso_llega_al_registro_en_los_seis_casos_del_banco():
    assert len(CON_TRASPASO) == 6
    for case_id in CON_TRASPASO:
        contexto = view.clinical_context_of(_intento(case_id))
        assert contexto is not None, case_id
        said = contexto["handover"]["interpretation"]
        assert said and said == ef.handover_impression_of(case_id), case_id
        leido = ct.read([EVENTO], encounter={"case_id": case_id}, context=contexto)
        campo = ((leido["steps"][0].get("context") or {}).get("handover") or {}).get("interpretation")
        assert campo["value"] == said, case_id
        assert campo["provenance"] == ct.AUTHORED, case_id


def test_un_caso_sin_traspaso_queda_en_UNKNOWN_y_eso_no_es_una_ausencia_de_desempeno():
    assert view.clinical_context_of(_intento("gi_bleed_57m")) is None
    leido = ct.read([EVENTO], encounter={"case_id": "gi_bleed_57m"})
    campo = ((leido["steps"][0].get("context") or {}).get("handover") or {}).get("interpretation")
    assert campo["value"] is None and campo["provenance"] == ct.UNKNOWN


def test_no_hace_falta_retener_nada_durante_el_encuentro():
    """El intento que llega a la capa de lectura ya viene sin su contexto docente, y aun asi se recupera."""
    import app
    desnudo = app._strip_private_review_data({"session": {"selected_case": "pneumonia_83m"},
                                              "teaching_context": {"recent_cases": "no debe sobrevivir"}})
    assert "teaching_context" not in desnudo
    recuperado = view.clinical_context_of({"id": "a", "payload": desnudo})
    assert recuperado["handover"]["interpretation"], "el traspaso debe recuperarse del banco, no del intento"


# == 2 · lo que la version nueva NO cierra =============================================================================

def test_la_mitad_de_conducta_sigue_abierta_y_el_hueco_lo_dice():
    binding = next(item for item in cb.bindings_of("R1-07") if item["behavior_id"] == "R1-07·b1")
    assert binding["bound"] is False, "material del encuentro nunca vuelve observado un comportamiento"
    assert binding["reads"] == [] and binding["context"] == ["context.handover.interpretation"]
    hueco = cb.declared_gap("R1-07·b1")
    assert hueco is not None and "HALF of this gap closed" in hueco["why"]
    assert "NEW FIELD" in hueco["what_would_close_it"], "lo que falta es una casilla, no otra version"


def test_el_contexto_de_caso_reciente_sigue_sin_entrar_y_por_otra_razon():
    for case_id in CON_TRASPASO:
        contexto = view.clinical_context_of(_intento(case_id)) or {}
        assert "recent_cases" not in contexto, case_id
    hueco = cb.declared_gap("R2-03·b2")
    assert hueco is not None and "RETAIN" in hueco["why"]
    assert cb.declared_gap("R1-07·b1")["what_would_close_it"] != hueco["what_would_close_it"]


# == 3 · la inmutabilidad de lo que ya estaba escrito ==================================================================

def test_las_seis_representaciones_anteriores_siguen_byte_por_byte():
    """Cada una contra el sha256 que el indice fija para ella. Ninguna se regenero bajo el codigo nuevo."""
    indice = hr.load_index(RAIZ)["records"]
    anteriores = [fila[0] for fila in example.CHAIN[:-1]]
    assert len(anteriores) == 6
    for name in anteriores:
        ruta = RAIZ / "docs" / "revision" / name
        assert _bytes(ruta) == indice[name]["file_sha256"], f"{name} cambio de bytes"
        # y siguen diciendo CT-1, que es la version con la que nacieron. La PRIMERA no tiene el bloque
        # `representation` --nacio antes de que existiera, y por eso mismo no se le anade: eso seria reescribirla--,
        # asi que se lee por donde ella si lo dice.
        contenido = json.loads(ruta.read_text(encoding="utf-8"))
        dicho = (contenido.get("representation") or {}).get("version") or contenido["layer_versions"]["clinical_trace"]
        assert dicho == "CT-1", name


def test_la_representacion_nueva_es_un_sucesor_indexado_y_no_una_correccion():
    nombre, record_id = example.CHAIN[-1][0], example.RECORD_ID
    indice = hr.load_index(RAIZ)["records"]
    assert nombre in indice and indice[nombre]["class"] == "VERSIONED"
    assert indice[nombre]["record_id"] == record_id
    assert _bytes(RAIZ / "docs" / "revision" / nombre) == indice[nombre]["file_sha256"]
    assert hr.index_problems(RAIZ) == []
    nuevo = json.loads((RAIZ / "docs" / "revision" / nombre).read_text(encoding="utf-8"))
    assert nuevo["representation"]["version"] == "CT-2"
    # Mismos eventos, otra version: el digesto de los eventos NO cambia y el del registro SI.
    previo = json.loads((RAIZ / "docs" / "revision" / example.CHAIN[-2][0]).read_text(encoding="utf-8"))
    assert nuevo["representation"]["events_digest"] == previo["representation"]["events_digest"]
    assert nuevo["representation"]["trace_digest"] != previo["representation"]["trace_digest"]


def test_el_almacen_abre_fila_nueva_y_rehusa_cambiar_contenido_bajo_la_misma_version():
    assert "under this version is already stored with other content" in store.CONFLICT
    fuente = __import__("inspect").getsource(store.ClinicalTraceStore.record)
    assert "supersedes_version" in fuente and "supersedes_trace_digest" in fuente
    assert "raise TraceStoreError(CONFLICT)" in fuente
    assert "UPDATE mrs_trace_representations" not in fuente, "una representacion no se edita"


def test_el_ejemplo_publicado_se_reproduce_byte_por_byte_desde_su_codigo():
    reproducido = example.reproduce()
    en_disco = json.loads(example.RECORD_PATH.read_text(encoding="utf-8"))
    assert reproducido == en_disco
