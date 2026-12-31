"""P14-02: la SEXTA intervención de la hemorragia digestiva, conectada al laboratorio con sus TRES capas separadas.

QUÉ PIDE EL MANDATO, Y QUÉ PROHÍBE. Pide conectar la intervención que falta; prohíbe contabilizar como integrado lo
que existe sólo como cálculo, prueba o documento, y exige «mantener explícita la diferencia entre **efecto
fisiológico**, **ejecución logística** y **orden solicitada**». Exige además que cada lector nuevo del laboratorio
se compruebe **dentro de una sesión real**: no basta con que pase su arnés aislado.

LAS SIETE COMPROBACIONES, generalizadas de `TD-850` / `TD-864` y cada una con su prueba aquí:

  1. **existencia del lector** -- `ShadowSession.tone_support_witness` existe y es invocable (`test_a1`);
  2. **disponibilidad del dato** -- en una sesión real devuelve las tres capas y no un `refused` (`test_c1`);
  3. **procedencia** -- nombra el testigo, sus cuatro cantidades, el contrafactual y el veredicto de la compuerta
     de linaje, palabra por palabra (`test_a2`, `test_d1`);
  4. **paso por la sesión** -- `LabSession.norepinephrine()` lo entrega en una sesión real (`test_c1`, `test_c2`);
  5. **escritura** -- el escritor es un contribuidor del NÚCLEO, reconstruible desde su especificación (`test_b2`);
  6. **lectura en pantalla** -- la página del laboratorio lo dibuja, con las tres capas separadas (`test_e1`);
  7. **persistencia durante la evolución** -- el efecto no es un pico: dura hasta el último minuto y sigue el
     cambio de tasa (`test_c3`).

LO QUE ESTO NO HACE. No amplía ninguna autoridad: `runtime_authority.SUPPORTED_ACTIONS` no se toca, ningún adaptador
registrado declara el lector y la concesión viva no cambia. No elige ninguna magnitud. No toca `clinical_core/`, el
lector de órdenes, las concesiones, las instantáneas ni ningún registro sellado. Ningún residente ve nada de esto.
"""

from __future__ import annotations

import pytest

import runtime_authority as ra
import runtime_shadow_families as fam
import runtime_tone_support as ts
from candidate_lab import session as lab

CASO = "gi_bleed_57m"
BASE = {"MRS_CANDIDATE_LAB": "on", "MRS_PHASE3_SHADOW": "shadow_compare", "MRS_OFFLINE_CASES": "1"}
ON = {"MRS_CANDIDATE_LAB_NOREPINEPHRINE": "on"}
#: El guion del encuentro: un inicio, un aumento y las reevaluaciones que mueven el reloj entre medias.
GUION = ("Reassess in 10 minutes.", "Start norepinephrine at 8 mcg/min.", "Reassess in 15 minutes.",
         "Increase norepinephrine to 16 mcg/min.", "Reassess in 20 minutes.")


@pytest.fixture
def sesion(tmp_path, monkeypatch):
    """Una sesión REAL, con las variables en el entorno del PROCESO: la sombra las lee de ahí."""
    def abrir(*, jugar=True, **extra):
        entorno = {**BASE, "MRS_CANDIDATE_LAB_STORE": str(tmp_path), **extra}
        for clave, valor in entorno.items():
            monkeypatch.setenv(clave, valor)
        for clave in (set(ON) - set(extra)):
            monkeypatch.delenv(clave, raising=False)
        ses = lab.LabSession(CASO, entorno)
        if jugar:
            for texto in GUION:
                ses.order(texto)
        return ses
    return abrir


# == a · 1 y 3 · el lector existe y dice de dónde viene ===========================================================

def test_a1_la_sesion_de_sombra_publica_el_lector(sesion):
    """El defecto que costó dos reparaciones en P13-07: el atributo no existía y la sesión caía a `{}` en silencio."""
    sombra = sesion(jugar=False).enc.shadow
    assert hasattr(sombra, "tone_support_witness") and callable(sombra.tone_support_witness)


def test_a2_la_procedencia_viaja_dentro_del_dato(sesion):
    """Ninguna de las tres capas se puede leer sin leer de dónde sale y qué no es."""
    salida = sesion(**ON).norepinephrine()
    assert salida["record_type"] == "CANDIDATE_LAB_TONE_SUPPORT_WITNESS"
    assert salida["witness"] == "CENTER_REFERENCE"
    assert salida["witness_values"] == {name: pytest.approx(value) for name, value
                                        in ts.witness_values("CENTER_REFERENCE").items()}
    assert "not authority" in salida["is_not"] and "not a calibration" in salida["is_not"]
    assert "A request is never an execution and an execution is never an effect." in salida["three_layers"]
    assert "one writer is added" in salida["counterfactual"]
    assert salida["debt"] == "TD-910"


# == b · 5 · la escritura es del NÚCLEO, y es una sola ============================================================

def test_b1_ningun_adaptador_registrado_declara_el_lector_y_el_mapeo_sigue_dando_un_hueco():
    """El control negativo que protege a todo lo demás: la corrida registrada no cambió."""
    for familia, adaptador in fam.ADAPTERS.items():
        assert adaptador.tone_support_witness is None, familia
        assert ts.ORDER_KIND not in tuple(adaptador.maps), familia
    assert ts.summary()["registered_adapters_declaring_it"] == []
    assert ts.ORDER_KIND not in ra.SUPPORTED_ACTIONS


def test_b2_el_escritor_es_un_contribuidor_del_nucleo_reconstruible_desde_su_especificacion(sesion):
    """La quinta comprobación: no es un cálculo de esta capa, es un escritor del núcleo con su propia identidad."""
    from clinical_core import integration, vascular_support as vs
    salida = sesion(**ON).norepinephrine()
    escritores = salida["writers"]
    assert len(escritores) == 1, escritores
    assert escritores[0]["type"] == "NorepinephrineRateHistory"
    assert escritores[0]["first_rate_mcg_min"] == pytest.approx(8.0)
    assert escritores[0]["later_rates"] == [[26, 16.0]]
    # Y UNO solo: nunca dos escritores de la misma infusión.
    assert escritores[0]["core_type_name"] == ts.NorepinephrineRateHistory.type_name
    assert issubclass(ts.NorepinephrineRateHistory, vs.Norepinephrine)
    # La especificación se reconstruye en el registro vivo, que es lo que hace repetible la corrida.
    specs = salida["writer_specifications"]
    assert len(specs) == 1 and specs[0]["type"] == ts.NorepinephrineRateHistory.type_name
    ts.ensure_registered()
    rebuilt = integration.from_spec(specs[0])
    assert isinstance(rebuilt, ts.NorepinephrineRateHistory)
    assert rebuilt.rate_mcg_min == pytest.approx(8.0) and tuple(rebuilt.changes) == ((26, 16.0),)


# == c · 2, 4 y 7 · las TRES capas en una sesión real ============================================================

def test_c1_las_tres_capas_viajan_separadas_en_una_sesion_real(sesion):
    """Lo que el mandato exige demostrar: en la sesión, no en un diccionario del arnés."""
    ses = sesion(**ON)
    assert ses.norepinephrine_declared() is True
    salida = ses.norepinephrine()
    assert salida["refused"] is None, salida["refused"]

    # 1 · LA ORDEN SOLICITADA: lo que el lector congelado entendió, antes de que ningún motor la completara.
    pedidas = salida["ordered"]
    assert [row["minute"] for row in pedidas] == [10, 26]
    assert [row["operation"] for row in pedidas] == ["start", "adjust"]
    assert [row["rate"] for row in pedidas] == [8.0, 16.0]
    assert {row["units"] for row in pedidas} == {"mcg/min"}
    assert pedidas[0]["as_written"] == "Start norepinephrine at 8 mcg/min"

    # 2 · LA EJECUCIÓN LOGÍSTICA: qué hizo cada orden con la ÚNICA infusión. No es un efecto.
    ejecutadas = salida["executed"]
    assert [row["outcome"] for row in ejecutadas] == [ts.STARTED, ts.INCREASED]
    assert all(row["carried"] for row in ejecutadas)
    assert [row["ordered_rate_mcg_min"] for row in ejecutadas] == [8.0, 16.0]
    assert ejecutadas[0]["first_acts_over"] == [10, 11]
    assert salida["declared_gaps"] == []

    # 3 · EL EFECTO FISIOLÓGICO: lo que la presión del núcleo hizo con ello.
    efecto = salida["effect"]
    assert efecto["refused"] is None
    assert "map" in efecto["quantities_that_separate"]
    presion = efecto["rows"]["map"]
    assert presion["with_the_writer"] > presion["without_it"]
    assert presion["largest_difference"] > 5.0, presion

    # Y las tres son DISTINTAS: una orden pedida no es una orden llevada, y una llevada no es un efecto.
    assert len(pedidas) == len(ejecutadas) == 2
    assert set(efecto["rows"]) - {"map"}, "el efecto no es una lista de órdenes"


def test_c2_sin_la_bandera_no_viaja_nada_y_lo_dice(sesion):
    """Apagado por omisión, que es como el laboratorio está hoy para quien no la pone."""
    ses = sesion()
    assert ses.norepinephrine_declared() is False
    salida = ses.norepinephrine()
    assert salida["ordered"] == [] and salida["executed"] == [] and salida["effect"] == {}
    assert salida["refused"] == "MRS_CANDIDATE_LAB_NOREPINEPHRINE is not set in this process"


def test_c3_el_efecto_es_causal_y_PERSISTE_durante_la_evolucion(sesion):
    """La séptima comprobación. Dos controles: nada antes de la causa, y el lector solo no mueve al paciente."""
    efecto = sesion(**ON).norepinephrine()["effect"]
    # Antes de la primera orden llevada las dos corridas son la MISMA corrida: no hay efecto antes de su causa.
    assert efecto["first_carried_order_at_minute"] == 10
    assert efecto["identical_before_the_first_carried_order"] is True
    # MEDIDO, y la cifra se fija en vez de redondearse: la orden del minuto 10 actúa por primera vez sobre el
    # intervalo [10, 11] --el escritor contribuye en `start_minute + 1`-- y la presión que un lector vería se separa
    # en el minuto **12**. El retraso de un minuto entre el estado del soporte y el observable derivado es la
    # estructura ordinaria del integrador, no un defecto, y se declara aquí para que un cambio se vea.
    assert efecto["first_minute_they_differ"] == 12
    # Y DECLARAR el lector sin escribir en él no mueve nada: si esto fuera falso, la ganancia sola sería el efecto.
    assert efecto["declaring_the_reader_alone_changes_nothing"] is True
    # Persiste: la diferencia sigue en el último minuto, no es un pico que se apaga.
    presion = efecto["rows"]["map"]
    assert abs(float(presion["with_the_writer"]) - float(presion["without_it"])) > 5.0
    assert efecto["minutes"][1] > efecto["first_carried_order_at_minute"] + 20


def test_c4_una_orden_que_el_mapeo_no_lee_falla_cerrado_y_se_declara(sesion):
    """Lo no soportado sigue sin soportarse: se declara como hueco, nunca se convierte y nunca se adivina."""
    ses = sesion(jugar=False, **ON)
    for texto in ("Reassess in 10 minutes.", "Start norepinephrine at 0.1 mcg/kg/min.", "Reassess in 10 minutes."):
        ses.order(texto)
    salida = ses.norepinephrine()
    assert salida["ordered"], "la orden sí se leyó: la capa 1 existe aunque el núcleo no la represente"
    llevadas = [row for row in salida["executed"] if row.get("carried")]
    assert llevadas == [], llevadas
    assert salida["refused"] == fam.TONE_SUPPORT_NOT_CARRIED
    assert salida["effect"] == {}


def test_c5_un_encuentro_sin_la_orden_no_inventa_ninguna(sesion):
    """Falla cerrado y dice por qué, que es la disciplina de toda esta capa."""
    ses = sesion(jugar=False, **ON)
    ses.order("Reassess in 10 minutes.")
    ses.order("Transfuse 2 units of packed red cells.")
    salida = ses.norepinephrine()
    assert salida["refused"] == fam.TONE_SUPPORT_NO_ORDER
    assert salida["ordered"] == [] and salida["effect"] == {}
    assert fam.tone_support_witness_from_runner(None)["refused"] == fam.TONE_SUPPORT_NO_RUN


# == d · la compuerta de linaje: publicada, no desactivada ========================================================

@pytest.mark.real_core_lineage
def test_d1_el_veredicto_real_de_la_compuerta_viaja_palabra_por_palabra(sesion):
    """No se evade: se dice. El laboratorio corre un núcleo `CANDIDATE` POR DISEÑO y su cabecera ya lo declara."""
    salida = sesion(**ON).norepinephrine()
    assert salida["core_lineage"] == ts.availability()
    assert "with_tone_support and ToneSupport.profile are untouched" in salida["the_lineage_gate_is_not_disabled"]
    assert "CANDIDATE core BY DESIGN" in salida["the_lineage_gate_is_not_disabled"]


@pytest.mark.real_core_lineage
def test_d2_la_compuerta_sigue_deteniendo_al_adaptador_de_desarrollo():
    """El control que protege a todos los demás: lo que esta lectura hace, `with_tone_support` NO puede hacerlo."""
    motivo = ts.availability()
    adaptador = ts.with_tone_support(fam.ADAPTERS["gi_bleed"], "CENTER_REFERENCE")
    if motivo is None:
        pytest.skip("el linaje acepta el núcleo vivo: no hay negativa que comprobar")
    with pytest.raises(ts.ToneSupportUnavailable):
        adaptador.profile(fam.COMMITTED)


# == e · 6 · la lectura en pantalla ==============================================================================

def test_e1_la_pagina_dibuja_las_tres_capas_por_separado():
    """La sexta comprobación: existe en la página, y las tres capas se nombran como tres cosas distintas."""
    import ast
    from pathlib import Path
    fuente = (Path(__file__).resolve().parent / "candidate_lab" / "ui.py").read_text(encoding="utf-8")
    assert "session.norepinephrine()" in fuente
    for titulo in ("**1 · The order as requested**", "**2 · Its logistic execution**",
                   "**3 · Its physiological effect**"):
        assert titulo in fuente, titulo
    assert "THE CORE LINEAGE GATE SAYS" in fuente
    # Y la página no importa el mapeo: lo pide por atributo, como todo lo demás de este paquete.
    arbol = ast.parse(fuente)
    importados = {alias.name for nodo in ast.walk(arbol) if isinstance(nodo, (ast.Import, ast.ImportFrom))
                  for alias in (nodo.names or ())}
    assert not [name for name in importados if "tone_support" in str(name)]


def test_e2_el_expediente_guarda_las_tres_capas(sesion):
    """Lo que queda registrado de una trayectoria del laboratorio, para poder juzgarla después."""
    from candidate_lab import session as session_module
    ses = sesion(**ON)
    expediente = ses.dossier()
    assert session_module.panel_problems(expediente) == []
    guardado = expediente["norepinephrine"]
    assert guardado["refused"] is None
    assert len(guardado["ordered"]) == 2 and len(guardado["executed"]) == 2
    assert guardado["effect"]["rows"]["map"]["ever_separates"] is True
