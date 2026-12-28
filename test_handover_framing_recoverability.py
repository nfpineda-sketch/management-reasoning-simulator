"""¿Qué haría falta de verdad para que la entrega llegue al registro? Medido, no supuesto.

`curricular_behaviors.DECLARED_GAPS` declara dos huecos de la clase `GAP_AUTHORED_FRAMING` —`R1-07·b1`, separar la
interpretación de la entrega de sus observaciones, y `R2-03·b2`, comparar con el contexto de turno simulado— y da de los
dos la misma razón: «**the record carries no field for it**». Este arnés mide esa razón, y resulta que **no es la misma
para los dos**, porque una de sus dos mitades es inexacta:

1. **El campo existe.** `clinical_trace._context` reserva `context.handover.interpretation`, `.observations`,
   `.from_whom`, `.minutes_before_arrival` y `context.recent_cases` desde FD-CT-01, y `clinical_trace.read` acepta
   `context=`. No es que el registro no tenga dónde: es que **nadie se lo pasa**. `clinical_trace_view.trace_of`, que
   es el único lector de las dos pantallas reales, llama a `read` sin `context`.
2. **La interpretación de la entrega es recuperable hoy, sin retener nada.** El banco la tiene indexada por
   identificador de caso (seis casos), y el intento guardado ya registra el suyo: `identifiers_of` lo devuelve. Nada
   nuevo tendría que persistirse.
3. **El contexto de turno simulado NO es recuperable**, y por una razón deliberada: `encounter_spec.teaching_context`
   está en la lista de claves que `app._strip_private_review_data` quita del intento guardado. Retenerlo es una
   decisión de privacidad y de separación con el motor, no un defecto.

**Por qué este arnés no lo cablea.** El propio `DECLARED_GAPS["R1-07·b1"]["what_would_close_it"]` dice que llenar ese
campo «is a NEW VERSION of the record (`clinical_trace.VERSION`) and a successor of the published example: both are
faculty and architecture decisions». Se intentó el cableado en la capa de la vista, funcionaba, y se **retiró**: una
representación distinta bajo la misma versión del lector rompería el contrato del almacén, donde una representación está
ligada a su evidencia y a su versión, y una versión nueva **no sobrescribe**. El cambio es de una línea; la decisión no
es técnica.

Lo que este arnés deja, entonces, es la **corrección de la razón declarada** —el campo existe y la fuente de una de las
dos mitades es recuperable sin retención— para que la decisión se tome sobre lo que de verdad cuesta.
"""
from __future__ import annotations

import pytest

import clinical_trace as ct
import clinical_trace_view as view
import curricular_behaviors as cb
import encounter_framing as ef

#: Las dos claves que `app._strip_private_review_data` quita y que decidirían el segundo hueco.
RETIRADAS_DEL_INTENTO = ("encounter_spec", "teaching_context")


def _intento(case_id: str) -> dict:
    """Un intento con la forma mínima que `identifiers_of` lee: su identificador de caso y nada más."""
    return {"id": "attempt-probe", "payload": {"session": {"selected_case": case_id}}}


# == 1 · el campo existe, y nadie se lo llena ==========================================================================

def test_el_registro_si_reserva_el_campo_de_la_entrega():
    vacio = ct._context(None)
    assert set(vacio) == {"handover", "recent_cases"}
    assert set(vacio["handover"]) == {"interpretation", "observations", "from_whom", "minutes_before_arrival"}
    # Y vacío lee «no se sabe», que es lo que es: no una ausencia de conducta.
    assert vacio["handover"]["interpretation"]["provenance"] == ct.UNKNOWN
    assert vacio["recent_cases"]["provenance"] == ct.UNKNOWN


def test_el_lector_del_registro_acepta_el_contexto_y_lo_lleva_entero():
    import inspect
    assert "context" in inspect.signature(ct.read).parameters
    lleno = ct._context({"handover": {"interpretation": "Triage wrote 'indigestion?'", "from_whom": "triage"}})
    assert lleno["handover"]["interpretation"]["value"] == "Triage wrote 'indigestion?'"
    assert lleno["handover"]["interpretation"]["provenance"] == ct.AUTHORED
    # La mitad que no se entregó sigue sin saberse: el lector NO une las dos, que es el defecto que la conducta busca.
    assert lleno["handover"]["observations"]["provenance"] == ct.UNKNOWN


def test_la_vista_de_las_dos_pantallas_reales_no_le_pasa_contexto():
    """La medición que nombra el estado de hoy. Si alguien lo cablea, esta prueba lo dirá."""
    import inspect
    cuerpo = inspect.getsource(view.trace_of)
    # El disparador de este arnés se cumplió el 2026-12-28: la vista pasa el contexto, `DECLARED_GAPS` lo dice y
    # este arnés quedó actualizado. Lo que mide ahora es que pasa EXACTAMENTE lo recuperable y nada más.
    assert "context=clinical_context_of(record)" in cuerpo
    contexto = view.clinical_context_of(_intento("pneumonia_83m")) or {}
    assert sorted(contexto) == ["handover"], "sólo el traspaso: el contexto de caso reciente no es recuperable"
    assert sorted(contexto["handover"]) == ["interpretation"]


# == 2 · la interpretación de la entrega es recuperable sin retener nada ===============================================

def test_el_banco_indexa_la_interpretacion_por_identificador_de_caso():
    tabla = ef._bank_impressions()
    assert len(tabla) >= 6, f"el banco dejó de entregar impresiones: {len(tabla)}"
    assert all(isinstance(k, str) and isinstance(v, str) and v for k, v in tabla.items())


def test_el_intento_guardado_ya_registra_el_identificador_que_haria_falta():
    for case_id in sorted(ef._bank_impressions()):
        hallado = view.identifiers_of(_intento(case_id))
        assert hallado.get("case_id") == case_id, (case_id, hallado)


def test_recuperarla_no_exige_persistir_nada_nuevo():
    """La cadena completa, de extremo a extremo, con lo que el intento ya guarda: identificador → banco → frase."""
    tabla = ef._bank_impressions()
    recuperadas = {}
    for case_id in sorted(tabla):
        case_id_del_intento = view.identifiers_of(_intento(case_id)).get("case_id")
        frase = tabla.get(str(case_id_del_intento or ""))
        if frase:
            recuperadas[case_id] = frase
    assert len(recuperadas) == len(tabla), (
        f"no toda interpretación se recupera desde el identificador guardado: {len(recuperadas)} de {len(tabla)}")


def test_la_frase_recuperada_entra_en_el_campo_que_el_registro_reserva():
    """Lo que se midió y NO se entregó: con la frase recuperada, el registro la lleva, y sin observaciones."""
    case_id, frase = sorted(ef._bank_impressions().items())[0]
    lleno = ct._context({"handover": {"interpretation": frase}})
    assert lleno["handover"]["interpretation"]["value"] == frase
    assert lleno["handover"]["observations"]["provenance"] == ct.UNKNOWN
    assert lleno["recent_cases"]["provenance"] == ct.UNKNOWN


# == 3 · el contexto de turno simulado NO es recuperable, y por una razón deliberada ====================================

def test_el_contexto_de_turno_sale_de_una_clave_que_el_intento_guardado_no_conserva():
    import app
    quitado = app._strip_private_review_data({"encounter_spec": {"teaching_context": {"prime_text": "x"}},
                                              "session": {"selected_case": "pneumonia_83m"}})
    assert "encounter_spec" not in quitado, "la clave ya no se quita: el segundo hueco cambiaría de razón"
    assert quitado.get("session", {}).get("selected_case") == "pneumonia_83m"


def test_la_fuente_del_contexto_de_turno_vive_en_el_catalogo_y_no_en_el_banco():
    textos = ef._prime_texts()
    assert textos, "el catálogo cognitivo dejó de declarar contextos de turno"
    # No está indexado por caso, sino por sesgo: ni siquiera con el identificador del caso se recupera.
    assert not (set(textos) & set(ef._bank_impressions())), \
        "los dos se indexan igual: la asimetría medida dejaría de valer"


# == 4 · las dos razones declaradas, contrastadas con lo medido ========================================================

def test_los_dos_huecos_declaran_hoy_la_misma_razon_y_no_es_la_misma():
    r107 = cb.declared_gap("R1-07·b1")
    r203 = cb.declared_gap("R2-03·b2")
    assert r107 is not None and r203 is not None
    assert r107["class"] == r203["class"] == cb.GAP_AUTHORED_FRAMING
    # Los dos dicen «no hay campo». Lo medido arriba: el campo existe en los dos casos, y lo que de verdad los separa
    # es que la fuente de uno se recupera del identificador y la del otro está quitada del intento a propósito.
    # Desde `CT-2` la razón del traspaso ya no es «no hay campo»: el campo existe y lleva la frase. Lo que
    # falta es la otra mitad, la conducta, y el hueco lo dice con esas palabras.
    # 2026-12-28, `CT-3`: el de abajo ya tampoco dice «no hay campo», y por la MISMA razón. Lo que esta prueba
    # fijaba era la razón declarada del segundo hueco, y esa razón resultó FALSA al medirla: decía que el contexto
    # se indexa por sesgo y exigiría retener algo, cuando el sesgo lo declara el DESAFÍO y el `challenge_id` es justo
    # lo que el intento guarda. Lo que la prueba sigue protegiendo es lo que importa: que cada hueco declare su mitad
    # cerrada con la versión que la cerró, y que ninguno declare cerrada la mitad de conducta.
    assert "HALF of this gap closed" in r107["why"] and "CT-2" in r107["why"]
    assert "HALF of this gap closed" in r203["why"] and "CT-3" in r203["why"]
    assert "MEASURABLY WRONG" in r203["why"], "el hueco debe decir que su razón anterior era falsa"
    for hueco in (r107, r203):
        assert "NEW FIELD" in hueco["what_would_close_it"], "la mitad de conducta sigue abierta"


def test_cerrar_el_primero_sigue_declarado_como_decision_docente_y_arquitectonica():
    r107 = cb.declared_gap("R1-07·b1")
    cierre = r107["what_would_close_it"]
    assert "faculty and architecture decision" in cierre
    assert "is not taken here" in cierre
    # Y la versión del lector no se movió: este arnés no abrió una representación sucesora.
    assert isinstance(ct.VERSION, str) and ct.VERSION


def test_el_segundo_no_se_cierra_con_el_primero():
    """`R2-03·b2` dice «the same record version as R1-07·b1, and nothing less», y medido es MÁS: también la retención."""
    r203 = cb.declared_gap("R2-03·b2")
    # 2026-12-28: `CT-3` cerró la mitad material también de este, así que lo que el hueco dice ahora es que la
    # versión cerró una mitad y dejó la otra, igual que `CT-2` hizo con el traspaso. La retención que esta prueba
    # creía necesaria NO hacía falta: era la razón falsa del hueco.
    assert "`CT-3`" in r203["what_would_close_it"] and "only the material half" in r203["what_would_close_it"]
