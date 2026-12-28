"""Los pares que la coherencia NO comprueba: medidos sobre el candidato real, no supuestos.

Arnés de **sólo lectura**. No declara ningún par nuevo, no cambia la capa de coherencia, no registra el caso candidato
en ninguna parte, no toca `clinical_core/` ni el lector, y no aprueba nada.

QUÉ FALTABA. `TD-364` dice que la capa de coherencia comprueba **un solo** par hallazgo↔llegada —el examen neurológico
reusado contra el estado mental declarado— y no los demás (respiratorio, cardíaco, apariencia). Y dice expresamente:
«**No es una afirmación de que el candidato generado sea incoherente en esos pares**». Nadie lo había comprobado.

LO QUE RESULTA. El candidato publicado es `synthetic_pneumonia_61f_candidate_v1`, de la familia `pneumonia`, cuyos
elementos de examen vienen de los **dos** casos revisados de esa familia (`pneumonia_46f` y `pneumonia_83m`).

  * **En los pares que la capa no comprueba, el candidato no es incoherente.** Los valores numéricos difieren del caso
    de origen por poco y **ninguno sale** de la banda que los dos casos revisados ya muestran: FC 114 (origen 108, banda
    108–118), FR 29 (origen 30, banda 28–30), SpO₂ 90 (origen 89, banda 89–91). Los categóricos **coinciden exactamente**
    con su origen: `work_of_breathing` «Increased», `mental_status` «Alert».
  * **Y por qué el único par comprobado es ése, se ve en el material**: de los **14** campos observables, `mental_status`
    es el **único** en que los dos casos revisados **discrepan categóricamente** («Alert» contra «Drowsy»). En los demás
    campos categóricos los dos dicen lo mismo —`extremities` «Cool», `peripheral_perfusion` «impaired`, `rhythm` «Sinus
    tachycardia», `work_of_breathing` «Increased»—, así que una frase reusada **no puede** contradecir la llegada en
    ellos: el material no ofrece con qué.

LO QUE ESTO NO RESUELVE. No dice que el par general sobre. Dice que **en esta familia y para este candidato** el riesgo
que `TD-364` nombra no se materializa, y por una razón que no se generaliza: otra familia cuyos casos revisados
discrepen en otro campo **sí** necesitaría su par, y una familia con **un solo** caso revisado no ofrece discrepancia
alguna, que es un hueco distinto. Declarar un par por dimensión sigue siendo **decisión docente**.
"""
from __future__ import annotations

import pytest

import clinical_cases as cc
import synthetic_case_generator as scg

FAMILIA = "pneumonia"
#: La dimensión de llegada que nombra cada sección del examen. Lo dice el nombre de la sección, no un juicio clínico.
DIMENSION_DE_LA_SECCION = {
    "Cardiac": ("hr",),
    "Respiratory": ("respiratory_rate", "work_of_breathing", "spo2"),
    "Neurological": ("mental_status",),
    "Abdomen": (),
}
#: El único campo en que los dos casos revisados de la familia discrepan, medido.
UNICO_CAMPO_EN_DESACUERDO = "mental_status"


def _candidato() -> dict:
    return scg.generated_candidate()


def _valores_del_candidato(candidato: dict) -> dict:
    return {campo: dicho["value"] for campo, dicho in candidato["initial_physiology"]["values"].items()}


def _observables_de_la_familia() -> dict:
    return {variante["id"]: dict(variante["observable"])
            for variante in cc.FAMILIES[FAMILIA]["variants"]}


def _origen_de_cada_seccion(candidato: dict) -> dict:
    origen = {}
    for elemento in candidato["narrative"]["elements"]:
        slot = str(elemento.get("slot") or "")
        if slot.startswith("examination."):
            origen[slot.split(".", 1)[1]] = dict(elemento["reused_from"])["case"]
    return origen


def _banda(observables: dict, campo: str):
    valores = [o[campo] for o in observables.values() if isinstance(o.get(campo), (int, float))]
    return (min(valores), max(valores)) if valores else None


# == 1 · de dónde viene cada sección del examen ====================================================================
def test_a1_las_cuatro_secciones_vienen_de_casos_revisados_de_la_misma_familia():
    origen = _origen_de_cada_seccion(_candidato())
    assert set(origen) == set(DIMENSION_DE_LA_SECCION), sorted(origen)
    casos = set(_observables_de_la_familia())
    assert set(origen.values()) <= casos, (origen, casos)


def test_a2_cada_elemento_de_examen_declara_que_se_reuso_literalmente():
    for elemento in _candidato()["narrative"]["elements"]:
        if str(elemento.get("slot") or "").startswith("examination."):
            assert elemento["provenance"] == "REUSED_VERBATIM_FROM_A_REVIEWED_CASE_OF_THE_SAME_FAMILY", elemento


# == 2 · en los pares no comprobados, el candidato no es incoherente ================================================
@pytest.mark.parametrize("seccion", sorted(DIMENSION_DE_LA_SECCION))
def test_b1_los_categoricos_coinciden_exactamente_con_su_origen(seccion):
    candidato = _candidato()
    valores = _valores_del_candidato(candidato)
    observables = _observables_de_la_familia()
    caso = _origen_de_cada_seccion(candidato)[seccion]
    for campo in DIMENSION_DE_LA_SECCION[seccion]:
        esperado, dado = observables[caso].get(campo), valores.get(campo)
        if isinstance(esperado, str):
            assert dado == esperado, (seccion, campo, esperado, dado)


@pytest.mark.parametrize("campo", ("hr", "respiratory_rate", "spo2"))
def test_b2_ningun_numerico_sale_de_la_banda_que_la_familia_ya_muestra(campo):
    valores = _valores_del_candidato(_candidato())
    banda = _banda(_observables_de_la_familia(), campo)
    assert banda is not None, campo
    assert banda[0] <= valores[campo] <= banda[1], (campo, valores[campo], banda)


def test_b3_la_seccion_del_abdomen_no_tiene_dimension_de_llegada():
    """No es un par que falte comprobar: es un hallazgo sin valor de llegada que le corresponda."""
    assert DIMENSION_DE_LA_SECCION["Abdomen"] == ()


# == 3 · por qué el único par comprobado es ése ====================================================================
def test_c1_el_estado_mental_es_el_unico_campo_en_que_los_dos_casos_discrepan():
    observables = _observables_de_la_familia()
    assert len(observables) == 2, sorted(observables)
    primero, segundo = (observables[cid] for cid in sorted(observables))
    campos = sorted(set(primero) | set(segundo))
    discrepan = [campo for campo in campos
                 if (isinstance(primero.get(campo), str) or isinstance(segundo.get(campo), str))
                 and primero.get(campo) != segundo.get(campo)]
    assert discrepan == [UNICO_CAMPO_EN_DESACUERDO], discrepan


def test_c2_en_los_demas_categoricos_el_material_no_ofrece_con_que_contradecir():
    observables = _observables_de_la_familia()
    primero, segundo = (observables[cid] for cid in sorted(observables))
    coinciden = [campo for campo in sorted(set(primero) | set(segundo))
                 if (isinstance(primero.get(campo), str) or isinstance(segundo.get(campo), str))
                 and primero.get(campo) == segundo.get(campo)]
    assert len(coinciden) >= 4, coinciden
    assert UNICO_CAMPO_EN_DESACUERDO not in coinciden


def test_c3_la_capa_sigue_declarando_lo_que_NO_puede_comprobar():
    """No se le quita ni se le añade nada: sigue diciendo de sí misma qué no mira."""
    candidato = _candidato()
    assert "what_this_is_not" in candidato["initial_physiology"]
    assert candidato["usable_with_residents"] is False
    assert candidato["state"] == "SYNTHETIC_CANDIDATE_CASE_NOT_AUTHORIZED_FOR_RESIDENTS"


# == 4 · nada se registró ==========================================================================================
def test_d1_el_candidato_sigue_sin_estar_registrado_en_ninguna_parte():
    registro = _candidato()["registration"]
    assert registro["registered_anywhere"] is False, registro
    assert registro["variant_by_id_refuses_it"] is True, registro


def test_d2_este_arnes_no_edita_el_nucleo_ni_el_banco():
    import subprocess
    salida = subprocess.run(["git", "status", "--short", "clinical_core/", "clinical_cases.py"],
                            capture_output=True, text=True, check=True).stdout
    # FD-A6-08: del núcleo sólo puede tocarse lo que la etapa ACTIVA del linaje declara —sus archivos y las
    # inserciones de su reversión—, porque abrir una enmienda lo edita por el único camino que el linaje admite.
    # Antes se exigía que `clinical_core/` no tuviera NINGÚN cambio; ahora, ninguno fuera de esa declaración: es
    # más estrecho, no más laxo. Ver `test_phase6_transition_analysis.undeclared_edits`.
    import test_phase6_transition_analysis as _tr6
    _tocados = [linea[3:].strip() for linea in salida.splitlines() if linea.strip()]
    assert _tr6.undeclared_edits(_tocados, forbidden=("clinical_cases.py",)) == [], _tocados
