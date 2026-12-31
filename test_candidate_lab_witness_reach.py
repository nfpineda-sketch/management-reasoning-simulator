"""P13-07: las tres piezas de P13 LLEGAN a una sesión real del laboratorio. Medido, no declarado.

POR QUÉ EXISTE ESTE ARNÉS. Las etiquetas de perfusión (P13-03) y la palabra del estado mental (P13-05) estaban
probadas sobre diccionarios construidos en sus arneses, y el panel las mostraba. En una **sesión real** devolvían
cero lecturas, por dos defectos que sólo aparecen al abrirla: la sesión de sombra no publicaba los dos lectores que
`candidate_lab.session` le pide por atributo, y la primera versión de esos lectores buscaba `crt_s` entre los
CANALES DE ESTADO, donde no está —es un observable DERIVADO—. El mandato prohíbe contabilizar como integrado lo que
existe sólo como prueba: esto es la medición que lo comprueba.

SÓLO LECTURA sobre el laboratorio: abre una sesión, lee y no avanza ningún minuto.
"""

from __future__ import annotations

import os

import pytest

import runtime_shadow_families as fam
from candidate_lab import bedside, session as lab

CASO = "gi_bleed_57m"
BASE = {"MRS_CANDIDATE_LAB": "on", "MRS_PHASE3_SHADOW": "shadow_compare", "MRS_OFFLINE_CASES": "1"}
TRES = {"MRS_CANDIDATE_LAB_ACID_BASE": "on", "MRS_CANDIDATE_LAB_PERFUSION_LABELS": "on",
        "MRS_CANDIDATE_LAB_CONSCIOUSNESS_WORD": "on"}


@pytest.fixture
def sesion(tmp_path, monkeypatch):
    """Abre una sesión real. Las variables van al entorno del PROCESO porque la sombra las lee de ahí.

    Medido: pasarlas sólo en el diccionario de `LabSession` no abre la sombra —`pilot_acceptance.Encounter` lee
    `os.environ`—, así que una fixture que sólo construyera el diccionario estaría probando otra cosa.
    """
    def abrir(**extra):
        entorno = {**BASE, "MRS_CANDIDATE_LAB_STORE": str(tmp_path), **extra}
        for clave, valor in entorno.items():
            monkeypatch.setenv(clave, valor)
        for clave in (set(TRES) - set(extra)):
            monkeypatch.delenv(clave, raising=False)
        ses = lab.LabSession(CASO, entorno)
        ses.require_configuration()
        return ses
    return abrir


def test_a1_la_sesion_de_sombra_publica_los_tres_lectores(sesion):
    """El defecto que esto cerró: dos de los tres atributos **no existían** y la sesión caía a `{}` en silencio."""
    sombra = sesion().enc.shadow
    for nombre in ("acid_base_witness", "perfusion_labels_witness", "consciousness_word_witness"):
        assert hasattr(sombra, nombre), nombre
        assert callable(getattr(sombra, nombre)), nombre


def test_a2_el_relleno_capilar_es_un_derivado_y_no_un_canal_de_estado(sesion):
    """La causa raíz del segundo defecto, fijada para que no vuelva: `crt_s` no está entre los canales."""
    ses = sesion()
    canales = ses.state_channels()
    assert canales, "los canales de estado deberían viajar"
    for fila in canales.values():
        assert "crt_s" not in dict(fila or {})
        assert "consciousness_level" not in dict(fila or {})
    derivados = fam._derived_minutes_of(ses.enc.shadow.runner)
    assert derivados, "los derivados deberían reconstruirse"
    primero = dict(derivados[sorted(derivados)[0]])
    assert primero.get("crt_s") is not None
    assert primero.get("consciousness_level") is not None


def test_b1_las_tres_piezas_viajan_en_una_sesion_real(sesion):
    """Lo que el mandato pide demostrar: no en un diccionario del arnés, en la sesión."""
    ses = sesion(**TRES)
    assert ses.acid_base_declared() and ses.perfusion_labels_declared() and ses.consciousness_word_declared()
    gas, etiquetas, palabras = ses.blood_gas(), ses.perfusion_labels(), ses.consciousness_words()
    assert gas, "el gas no viajó"
    assert etiquetas, "las etiquetas de perfusión no viajaron"
    assert palabras, "la palabra del estado mental no viajó"
    fila = dict(etiquetas[sorted(etiquetas)[0]])
    assert fila["peripheral_perfusion"] in {"preserved", "mildly impaired", "impaired", "severely impaired",
                                           "critical"}
    assert fila["extremities"] in {"Warm", "Cool", "Cold"}
    palabra = dict(palabras[sorted(palabras)[0]])
    assert palabra["mental_status"] in set(fam.CONSCIOUSNESS_WORD_OF.values())
    assert palabra["open_decision"] == fam.CONSCIOUSNESS_OPEN_DECISION


def test_b2_sin_las_banderas_nada_de_esto_viaja(sesion):
    """El control negativo: apagadas por omisión, que es como el laboratorio está hoy para quien no las pone."""
    ses = sesion()
    assert ses.blood_gas() == {}
    assert ses.perfusion_labels() == {}
    assert ses.consciousness_words() == {}


@pytest.mark.parametrize("bandera,lectura", [
    ("MRS_CANDIDATE_LAB_PERFUSION_LABELS", "perfusion_labels"),
    ("MRS_CANDIDATE_LAB_CONSCIOUSNESS_WORD", "consciousness_words"),
    ("MRS_CANDIDATE_LAB_ACID_BASE", "blood_gas"),
])
def test_b3_cada_bandera_enciende_sola_lo_suyo(sesion, bandera, lectura):
    """Una persona docente puede encender una cosa sin las otras, que es por lo que son tres banderas."""
    ses = sesion(**{bandera: "on"})
    assert getattr(ses, lectura)(), (bandera, lectura)
    otras = [nombre for clave, nombre in (("MRS_CANDIDATE_LAB_PERFUSION_LABELS", "perfusion_labels"),
                                          ("MRS_CANDIDATE_LAB_CONSCIOUSNESS_WORD", "consciousness_words"),
                                          ("MRS_CANDIDATE_LAB_ACID_BASE", "blood_gas")) if clave != bandera]
    for nombre in otras:
        assert getattr(ses, nombre)() == {}, nombre


def test_c1_el_panel_de_la_sesion_real_cuenta_9_sin_banderas_y_12_con_ellas(sesion):
    """El ANTES y el DESPUÉS del indicador del mandato, medido sobre la sesión y con las dos cifras separadas."""
    ses = sesion(**TRES)
    canales = ses.state_channels()
    derivados = fam._derived_minutes_of(ses.enc.shadow.runner)
    minuto = sorted(derivados)[0]
    fusion = ses._merged_labels(ses.perfusion_labels(), ses.consciousness_words(), minuto)

    sin = bedside.panel(derivados[minuto], channels=canales.get(minuto) or {})
    con = bedside.panel(derivados[minuto], channels=canales.get(minuto) or {},
                        gas=ses.blood_gas().get(minuto), labels=fusion)

    assert sin["governed_now"] == 9, sin["governed_now"]
    assert sin["governed_now_including_pinned_labels"] == 9
    assert con["governed_now"] == 12, con["governed_now"]
    assert con["governed_now_including_pinned_labels"] == 15, con["governed_now_including_pinned_labels"]
    # Y el denominador no se movió: siguen siendo 17 campos.
    assert len(con["cells"]) == len(sin["cells"]) == 17


def test_c2_los_campos_sin_ruta_bajan_de_cuatro_a_uno(sesion):
    """Lo que el mandato llama reducir dependencias: UN campo sigue sin que el núcleo produzca nada.

    P14-01 bajó la cuenta de dos a uno sin tocar ninguna física: el **soporte respiratorio** salió de esta clase
    porque el soporte APLICADO sí llega al núcleo, como un ajuste (`setting:fio2`), y el campo que queda es el
    **trabajo respiratorio**, que dice cuál de los cuatro mecanismos le falta.
    """
    ses = sesion(**TRES)
    canales, derivados = ses.state_channels(), fam._derived_minutes_of(ses.enc.shadow.runner)
    minuto = sorted(derivados)[0]
    fusion = ses._merged_labels(ses.perfusion_labels(), ses.consciousness_words(), minuto)
    for panel, esperado in ((bedside.panel(derivados[minuto], channels=canales.get(minuto) or {}), 3),
                            (bedside.panel(derivados[minuto], channels=canales.get(minuto) or {},
                                           gas=ses.blood_gas().get(minuto), labels=fusion), 1)):
        sin_ruta = [c["key"] for c in panel["cells"] if c.get("provenance") == bedside.NOT_PRODUCED]
        assert len(sin_ruta) == esperado, (esperado, sin_ruta)


def test_d1_los_dos_lectores_fallan_cerrado_sin_corrida(sesion):
    """Falla cerrado y **dice por qué**, que es la disciplina de toda esta capa."""
    for lector in (fam.perfusion_labels_witness_from_runner, fam.consciousness_word_witness_from_runner):
        salida = lector(None)
        assert salida["by_minute"] == {}
        assert salida["refused"], lector.__name__
        assert "could not be rebuilt" in salida["refused"], salida["refused"]


def test_d2_lo_que_los_lectores_declaran_no_ser_viaja_dentro_del_dato(sesion):
    """Ningún consumidor puede leer estos valores como el observable vivo de un paciente sin leer esto primero."""
    ses = sesion(**TRES)
    for nombre in ("perfusion_labels_witness", "consciousness_word_witness"):
        salida = getattr(ses.enc.shadow, nombre)()
        assert salida["is_not"] == fam.PINNED_LABEL_WITNESS_IS_NOT
        assert "no resident sees them" in salida["is_not"]
        assert "neither is clinically validated" in salida["is_not"]
