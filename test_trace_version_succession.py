"""Las versiones `CT-2` y `CT-3` del registro, y la inmutabilidad de lo que ya estaba escrito.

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


#: La version del lector con la que NACIO cada representacion sellada. No se deduce: se declara, porque una
#: representacion nunca se regenera y por tanto su version es un dato historico. Las que no estan aqui son `CT-1`.
VERSION_CON_LA_QUE_NACIO = {
    "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_6.json": "CT-2",
    "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_7.json": "CT-3",
    "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_8.json": "CT-4",
    # El noveno nacio con `CT-4`: no lo trajo un lector nuevo, sino la reparacion del `NameError` de `STATED`.
    "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_9.json": "CT-4",
    "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_10.json": "CT-5",
    # El undecimo tambien nacio con `CT-5`: lo trajo el recorte de rutas de `curricular_view.py`.
    "CLINICAL_MANAGEMENT_TRACE_EXAMPLE_SUCCESSOR_11.json": "CT-5",
}


def _bytes(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# == 1 · lo que la version nueva incorpora =============================================================================

def test_la_version_del_lector_es_la_vigente_y_las_anteriores_siguen_nombradas_en_la_cadena():
    # 2026-12-28: `CT-3`. El contrato de versionado no permite corregir una representacion almacenada, asi que
    # cada lector nuevo es una VERSION nueva y un sucesor. Lo que esta prueba protege no es el numero: es que la
    # version del codigo y la de la ultima fila de la cadena sean la MISMA, y que ninguna anterior se toque.
    # 2026-12-29 (`FD-GREEN-36`), conteo actualizado: `CT-4`. Lo movio el trabajo del encuadre (AJ6/AI3,
    # `9147db22`), que le dio al registro una ranura propia por paso para el USO que el residente hizo del
    # material. Lo que la prueba protege --la version del codigo y la de la ultima fila son la MISMA-- no cambia y
    # se exige igual en las dos lineas siguientes, que no se tocaron.
    # 2026-12-30 (`TD-837`), conteo actualizado: `CT-5`. Lo movió llevar al registro las tres capturas del
    # encuentro --la retrospectiva, el encuadre y la de un turno sin órdenes--, que ninguna pantalla leía.
    assert ct.VERSION == "CT-5"
    # 2026-12-28: `CT-3` anadio `SUCCESSOR_7`. La cadena crece de a una fila por version del lector, y lo que esta
    # prueba protege es que la ULTIMA sea la del codigo, no cual es su numero.
    assert example.RECORD_ID == example.CHAIN[-1][1]
    assert example.PREVIOUS_RECORD_ID == example.CHAIN[-2][1], "la anterior es la penultima fila, no otra"
    # La cadena crece por el final y nunca se reordena: el primero sigue siendo el primero.
    assert example.FIRST_RECORD_ID.endswith("_V1")
    # Una fila por version del lector; hoy ocho, con `CT-3`. Lo que la prueba fija es la FORMA de la cadena, no su
    # largo: cuatro campos por fila, fechas que no retroceden, y ningun identificador repetido.
    assert len(example.CHAIN) == len(example.RECORDS) >= 8
    assert all(len(fila) == 4 for fila in example.CHAIN)
    assert [fila[2] for fila in example.CHAIN] == sorted(fila[2] for fila in example.CHAIN)
    assert len({fila[1] for fila in example.CHAIN}) == len(example.CHAIN)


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

def test_la_mitad_de_conducta_la_cerro_una_casilla_nueva_y_no_el_material():
    """`FD-GREEN-37`. Reemplaza a `test_la_mitad_de_conducta_sigue_abierta_y_el_hueco_lo_dice`.

    Aquella decia que faltaba «una casilla, no otra version», y `CT-4` (`9147db22`) hizo exactamente eso: abrio
    `framing_use`, una ranura APARTE para la respuesta del residente, y el lexico nombra esa y no la del material.
    Asi que el hueco se cerro, y se cerro por donde esta prueba decia que habia que cerrarlo.

    Lo que protegia --«material del encuentro nunca vuelve observado un comportamiento»-- sigue intacto y se exige
    mas estrecho que antes: no basta con que `reads` este vacio, se comprueba que lo que liga es la ruta del USO,
    que el material sigue en `context`, que las dos no comparten ningun campo y que el nucleo de contexto las
    distingue por si mismo.
    """
    binding = next(item for item in cb.bindings_of("R1-07") if item["behavior_id"] == "R1-07·b1")
    assert binding["bound"] is True
    assert binding["reads"] == ["framing_use.handover_impression.words"], "liga el uso, no el material"
    assert binding["context"] == ["context.handover.interpretation"]
    assert not set(binding["reads"]) & set(binding["context"])
    assert cb._is_context("context.handover.interpretation") is True
    assert cb._is_context("framing_use.handover_impression.words") is False
    # y el hueco retirado conserva su texto y dice que esta cerrado y que lo cerro la casilla nueva
    hueco = cb.DECLARED_GAPS["R1-07·b1"]
    assert "HALF of this gap closed" in hueco["why"]
    assert "NEW FIELD" in hueco["what_would_close_it"], "lo que faltaba era una casilla, no otra version"
    assert "R1-07·b1" in cb.CLOSED_GAPS
    assert "CT-4" in cb.WHAT_CLOSED_THEM and "framing_use" in cb.WHAT_CLOSED_THEM


def test_el_contexto_de_caso_reciente_sigue_sin_entrar_y_por_otra_razon():
    for case_id in CON_TRASPASO:
        contexto = view.clinical_context_of(_intento(case_id)) or {}
        assert "recent_cases" not in contexto, case_id
    hueco = cb.declared_gap("R2-03·b2")
    assert hueco is not None and "RETAIN" in hueco["why"]
    assert cb.declared_gap("R1-07·b1")["what_would_close_it"] != hueco["what_would_close_it"]


# == 3 · la inmutabilidad de lo que ya estaba escrito ==================================================================

def test_las_representaciones_anteriores_siguen_byte_por_byte():
    """Cada una contra el sha256 que el indice fija para ella. Ninguna se regenero bajo el codigo nuevo."""
    indice = hr.load_index(RAIZ)["records"]
    anteriores = [fila[0] for fila in example.CHAIN[:-1]]
    # 2026-12-28: siete, con `CT-3`. Lo que importa es que TODAS las anteriores sigan byte por byte, no cuantas son.
    # 2026-12-29 (`FD-GREEN-38`), conteo actualizado: **nueve**. Entraron dos, y por motivos distintos: `CT-4`
    # (`9147db22`) y, ya sin cambio de version, la reparacion del `NameError` de `STATED` en
    # `clinical_trace._framing_use` (`FD-GREEN-12`), que cambia el DIGESTO del codigo generador y por eso obliga a
    # un sucesor igual. Lo que importa --que TODAS sigan byte por byte-- se exige en el bucle, intacto.
    # 2026-12-30 (`TD-837`), conteo actualizado: **diez**. Entró `SUCCESSOR_10`, el sucesor de `CT-5`.
    assert len(anteriores) == len(example.CHAIN) - 1 == 11
    for name in anteriores:
        ruta = RAIZ / "docs" / "revision" / name
        assert _bytes(ruta) == indice[name]["file_sha256"], f"{name} cambio de bytes"
        # y cada una sigue diciendo la version con la que NACIO, nunca la de hoy: las seis primeras `CT-1` y la
        # septima `CT-2`. La PRIMERA no tiene el bloque `representation` --nacio antes de que existiera, y por eso
        # mismo no se le anade: eso seria reescribirla--, asi que se lee por donde ella si lo dice.
        contenido = json.loads(ruta.read_text(encoding="utf-8"))
        dicho = (contenido.get("representation") or {}).get("version") or contenido["layer_versions"]["clinical_trace"]
        esperada = VERSION_CON_LA_QUE_NACIO.get(name, "CT-1")
        assert dicho == esperada, name
        # 2026-12-29 (`FD-GREEN-38`): aqui decia `dicho != ct.VERSION`, «no puede decir la version de hoy: seria
        # una reescritura», y esa inferencia se apoyaba en que cada sucesor naciera de una VERSION nueva del
        # lector. El noveno sucesor es el primero que no: lo obliga el digesto del codigo generador, con la version
        # quieta en `CT-4`, que es el mismo caso que el quinto sucesor ya dejo escrito en la cadena. Asi que
        # `SUCCESSOR_8` dice legitimamente `CT-4`, y lo que separa una representacion vieja de una regenerada bajo
        # el codigo de hoy no es la version: es la HUELLA DEL CODIGO GENERADOR, que es lo que se exige ahora, y es
        # mas estrecho porque tambien delata una regeneracion dentro de la misma version.
        assert not hr.same_generating_code(contenido, example.generating_code()), \
            f"{name} tiene la huella del codigo de hoy: seria una regeneracion"


def test_la_representacion_nueva_es_un_sucesor_indexado_y_no_una_correccion():
    nombre, record_id = example.CHAIN[-1][0], example.RECORD_ID
    indice = hr.load_index(RAIZ)["records"]
    assert nombre in indice and indice[nombre]["class"] == "VERSIONED"
    assert indice[nombre]["record_id"] == record_id
    assert _bytes(RAIZ / "docs" / "revision" / nombre) == indice[nombre]["file_sha256"]
    assert hr.index_problems(RAIZ) == []
    nuevo = json.loads((RAIZ / "docs" / "revision" / nombre).read_text(encoding="utf-8"))
    # 2026-12-28: `CT-3`. Lo que esta prueba protege no es el numero, es que la version de la representacion nueva
    # sea la del codigo y que la anterior quede nombrada y sin tocar.
    # 2026-12-29 (`FD-GREEN-39`), conteo actualizado: `CT-4`. Lo que la prueba protege, como ya decia su propio
    # comentario, no es el numero: es que la version de la representacion nueva sea la del codigo y que la anterior
    # quede nombrada y sin tocar.
    # 2026-12-30 (`TD-837`), conteo actualizado: `CT-5`.
    assert nuevo["representation"]["version"] == ct.VERSION == "CT-5"
    # Mismos eventos, otra version: el digesto de los eventos NO cambia y el del registro SI.
    # 2026-12-29 (`FD-GREEN-39`): el digesto del TRACE tampoco cambia en este sucesor, y es correcto que no cambie.
    # El noveno no nace de un lector distinto --la version sigue en `CT-4`-- sino de la reparacion del `NameError`
    # de `STATED`, que no altera lo que el registro dice mientras nadie conteste la casilla del encuadre: el
    # registro es identico y lo que cambio es el CODIGO que lo produce. Por eso la comparacion correcta aqui no es
    # el digesto del trace sino el del REGISTRO, que cubre la procedencia, y la huella del codigo generador. Es el
    # mismo caso que el quinto sucesor ya dejo escrito en la cadena.
    previo = json.loads((RAIZ / "docs" / "revision" / example.CHAIN[-2][0]).read_text(encoding="utf-8"))
    assert nuevo["representation"]["events_digest"] == previo["representation"]["events_digest"]
    assert nuevo["record_digest"] != previo["record_digest"], "una representacion nueva no repite el sello"
    assert (nuevo["provenance"]["generating_code_fingerprint"]
            != previo["provenance"]["generating_code_fingerprint"]), "lo que cambio es el codigo que la produce"
    assert nuevo["provenance"]["supersedes"]["record"] == example.CHAIN[-2][0]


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
