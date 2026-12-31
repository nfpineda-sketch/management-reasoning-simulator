"""P14-01: los DOS campos ausentes del panel del laboratorio, medidos — el soporte aplicado y la respuesta.

QUÉ PIDE EL MANDATO. «Desarrolla también los dos campos todavía ausentes: `respiratory_support` y
`work_of_breathing`, **distinguiendo el soporte aplicado de la respuesta fisiológica**.» Esa distinción es el
encargo entero: el **soporte aplicado** es lo que el paciente recibe (una orden ejecutada), la **respuesta
fisiológica** es lo que su fisiología hace con ello. No son el mismo dato y no salen de la misma fuente.

QUÉ MIDE ESTE ARNÉS, Y NADA MÁS. Es **sólo lectura**: no elige ninguna magnitud, no declara ningún parámetro, no
toca `clinical_core/`, el lector, las concesiones ni ningún registro sellado, y no concede ninguna autoridad.

  * el **soporte aplicado SÍ llega al núcleo**, y llega como lo que es: un **ajuste**, no un canal ni un observable.
    Lo dice el propio núcleo en el docstring de `CoreState` y lo construye el adaptador registrado de la familia
    por la vía del oxígeno. El laboratorio enseña la **fracción** y **no inventa el dispositivo**, porque el
    dispositivo no se recupera de la fracción: se mide sobre la regla del motor heredado;
  * la **respuesta fisiológica NO es alcanzable hoy**, y las cuatro cosas que faltan se miden una por una sobre
    las corridas de esta familia, no se suponen.
"""

from __future__ import annotations

import ast
import os
import tempfile
from pathlib import Path

import pytest

import runtime_shadow_families as fam
from candidate_lab import bedside, session as lab

ROOT = Path(__file__).resolve().parent
CASOS = ("gi_bleed_57m", "gi_bleed_72f")
BASE = {"MRS_CANDIDATE_LAB": "on", "MRS_PHASE3_SHADOW": "shadow_compare", "MRS_OFFLINE_CASES": "1"}
SOPORTE = {"MRS_CANDIDATE_LAB_RESPIRATORY_SUPPORT": "on"}


@pytest.fixture
def sesion(tmp_path, monkeypatch):
    """Una sesión REAL. Las variables van al entorno del PROCESO: la sombra las lee de ahí, no del diccionario."""
    def abrir(case_id=CASOS[0], **extra):
        entorno = {**BASE, "MRS_CANDIDATE_LAB_STORE": str(tmp_path), **extra}
        for clave, valor in entorno.items():
            monkeypatch.setenv(clave, valor)
        for clave in (set(SOPORTE) - set(extra)):
            monkeypatch.delenv(clave, raising=False)
        return lab.LabSession(case_id, entorno)
    return abrir


# == a · el SOPORTE APLICADO: llega al núcleo, y llega como un ajuste ==============================================

def test_a1_el_nucleo_llama_al_soporte_un_ajuste_y_no_un_canal():
    """La distinción del mandato no se inventa aquí: está escrita en el núcleo, y se fija contra su fuente."""
    texto = " ".join((ROOT / "clinical_core" / "state.py").read_text(encoding="utf-8").split())
    assert "``fio2`` is a support setting, not a channel" in texto
    # Y el prefijo del laboratorio existe precisamente para no confundirlo con un canal de estado.
    assert bedside.SETTING_PREFIX == "setting:" and bedside.STATE_PREFIX == "state:"
    assert bedside.BY_KEY["respiratory_support"].core == "setting:fio2"


def test_a2_el_adaptador_registrado_lleva_la_orden_de_oxigeno_al_ajuste_del_nucleo():
    """La vía completa, leída del código y no supuesta: orden -> contribuidor del núcleo -> cambio de ajuste."""
    import runtime_shadow as rs
    from clinical_core.interventions.oxygen import Oxygen
    evento = rs.MirroredAction("o1", 5, "oxygen", {"type": "oxygen", "device": "Nasal cannula", "flow_lpm": 4}, {}, 0.37)
    construidos, huecos = fam.gi_interventions([evento], None)
    oxigenos = [item for item in construidos if isinstance(item, Oxygen)]
    assert len(oxigenos) == 1 and oxigenos[0].fio2 == pytest.approx(0.37)
    assert not [hueco for hueco in huecos if hueco.get("kind") == "oxygen"]
    # El contribuidor escribe un AJUSTE (`SettingChange`) y no un canal: se lee de su propio código.
    fuente = (ROOT / "clinical_core" / "interventions" / "oxygen.py").read_text(encoding="utf-8")
    assert 'SettingChange("fio2"' in fuente


def test_a3_el_ajuste_viaja_en_una_sesion_real_y_la_celda_lo_muestra(sesion):
    """Lo que el mandato prohíbe dar por integrado sin medirlo: la celda, en la sesión, no en un diccionario."""
    ses = sesion(**SOPORTE)
    ses.order("Reassess in 10 minutes.")
    ses.order("Give 4 L of oxygen by nasal cannula.")
    ses.order("Reassess in 10 minutes.")
    assert ses.applied_support_declared() is True
    ajustes = ses.applied_support()
    assert ajustes, "el ajuste de soporte no viajó"
    celda = {item["key"]: item for item in ses.panel()["cells"]}["respiratory_support"]
    assert celda["from_a_support_setting"] is True
    assert celda["provenance"] == bedside.ANOTHER_QUANTITY
    assert celda["core_key"] == "setting:fio2"
    assert celda["unavailable_because"] is None
    # 0,21 + 0,04 x 4 = 0,37: EXACTAMENTE el soporte que la orden aplicó, sin redondeo inventado.
    assert celda["value"] == pytest.approx(0.37)
    assert ses.panel()["applied_support_carried_by_the_core"] == ["respiratory_support"]
    assert bedside.presentation_problems(ses.panel()["cells"]) == []


def test_a4_sin_la_bandera_el_ajuste_no_viaja_y_la_celda_lo_dice(sesion):
    """El control negativo: apagado por omisión, y la celda nunca se rellena con el dispositivo del motor."""
    ses = sesion()
    ses.order("Reassess in 10 minutes.")
    ses.order("Give 4 L of oxygen by nasal cannula.")
    assert ses.applied_support_declared() is False and ses.applied_support() == {}
    celda = {item["key"]: item for item in ses.panel()["cells"]}["respiratory_support"]
    assert celda["value"] is None and celda["provenance"] == bedside.ANOTHER_QUANTITY
    assert "NEVER filled with the legacy engine's device label" in str(celda["unavailable_because"])
    assert bedside.presentation_problems(ses.panel()["cells"]) == []


def test_a5_el_dispositivo_no_se_recupera_de_la_fraccion(sesion):
    """Por qué el laboratorio enseña la fracción y **no** la palabra. Medido sobre la regla del motor heredado.

    La regla vive en `family_engine`, en el cuerpo de la función de la orden de oxígeno, y se lee de ahí por AST
    para que una copia que se desvíe ponga esto en rojo.
    """
    arbol = ast.parse((ROOT / "family_engine.py").read_text(encoding="utf-8"))
    textos = [ast.unparse(nodo) for nodo in ast.walk(arbol)
              if isinstance(nodo, ast.Assign) and "fio2" in ast.unparse(nodo)]
    regla = [texto for texto in textos if "Room air" in texto and "Nasal cannula" in texto]
    assert regla, "la regla dispositivo -> FiO2 del motor no está donde este arnés la busca"
    # La regla, aplicada: varias entradas dan la MISMA fracción, así que la inversa no es una función.
    def fio2(device, flow=0):
        return (.21 if device == "Room air" else min(.45, .21 + .04 * flow) if device == "Nasal cannula"
                else .50 if device == "Simple mask" else .85)
    assert fio2("Nasal cannula", 7) == fio2("Nasal cannula", 9) == pytest.approx(0.45)
    assert fio2("Nasal cannula", 16) == fio2("Simple mask") * 0.9 == pytest.approx(0.45)
    assert fio2("Non-rebreather") == pytest.approx(0.85)
    # Y el propio panel de la sala muestra tres ramas que la fracción nunca distingue.
    texto = (ROOT / "family_engine.py").read_text(encoding="utf-8")
    assert ('o["respiratory_support"] = "Invasive ventilation" if f["invasive"] else "NIV" if f["niv"] '
            'else "Bag-mask ventilation" if f["bag_mask"] else f["oxygen_device"]') in texto


def test_a6_tres_de_las_cuatro_ramas_no_tienen_destino_en_el_nucleo():
    """Y lo declara un adaptador registrado con sus propias palabras: no es una conjetura de este arnés."""
    declarados = {nombre: dict(adaptador.gaps_declared or {}) for nombre, adaptador in fam.ADAPTERS.items()}
    assert declarados["opioid"]["bag_mask"] == "bag-mask has no core target (P2K-3 recruitment is off)"
    # Ninguno de los seis adaptadores registrados mapea una ventilación, invasiva o no.
    for nombre, adaptador in fam.ADAPTERS.items():
        assert "invasive" not in tuple(adaptador.maps) and "niv" not in tuple(adaptador.maps), nombre


def test_a7_un_ajuste_no_se_cuenta_entre_los_observables_gobernados(sesion):
    """La regla que impide inflar la cifra: lo que el paciente recibe no es lo que su fisiología hace con ello."""
    ses = sesion(**SOPORTE)
    ses.order("Reassess in 10 minutes.")
    ses.order("Give 4 L of oxygen by nasal cannula.")
    panel = ses.panel()
    assert "respiratory_support" not in panel["sustained_by_the_core"]
    assert "respiratory_support" not in panel["by_a_pinned_label_rule"]
    assert "respiratory_support" not in panel["under_an_open_decision"]
    # CONTROL POSITIVO de la compuerta: una celda de ajuste presentada como gobernada se rechaza.
    celdas = [dict(item) for item in panel["cells"]]
    for celda in celdas:
        if celda["key"] == "respiratory_support":
            celda["provenance"] = bedside.FROM_THE_CORE
    problemas = bedside.presentation_problems(celdas)
    assert any("what the patient receives is not what the patient does with it" in item for item in problemas)


# == b · la RESPUESTA FISIOLÓGICA: no alcanzable hoy, y las cuatro cosas que faltan ===============================

@pytest.mark.parametrize("case_id", CASOS)
def test_b1_el_canal_del_distres_vale_cero_en_todos_los_minutos(sesion, case_id):
    """(1) NO HAY ESCRITOR. La cantidad que llevaría la carga respiratoria no tiene entrada en esta familia."""
    ses = sesion(case_id)
    for texto in ("Reassess in 20 minutes.", "Transfuse 2 units of packed red cells.", "Reassess in 20 minutes."):
        ses.order(texto)
    corredor = ses.enc.shadow.runner
    assert corredor.anchors.arrival_respiratory_distress == 0.0
    # Los ESTADOS, no los resultados: `ShadowMinuteResult` sólo lleva el digesto y los observables derivados, y el
    # canal de distrés no está entre ellos. Se leen repitiendo el insumo capturado por la primitiva única.
    trayectoria, _anclas, _perfil = fam.replay_trajectory(corredor.replay_input().to_dict()["scenario"])
    assert len(trayectoria.states) > 30, "la medición necesita una corrida de verdad, no dos minutos"
    valores = {round(float(estado.aux.respiratory_distress), 9) for estado in trayectoria.states}
    assert valores == {0.0}, valores
    # Y ningún contribuidor de la familia escribe el cambio que lo movería.
    from clinical_core.provenance import DistressChange
    assert DistressChange.__name__ == "DistressChange"
    fuente = (ROOT / "runtime_shadow_families.py").read_text(encoding="utf-8")
    assert "DistressChange" not in fuente, "si un adaptador empieza a escribir distrés, esta medición caduca"


def test_b2_los_dos_lectores_del_canal_estan_sin_declarar(sesion):
    """(2) NO HAY LECTOR. Aunque el distrés fuera distinto de cero, no llegaría a nada."""
    perfil = sesion().enc.shadow.runner.profile
    assert getattr(perfil, "distress_to_respiratory_drive_gain") is None
    assert getattr(perfil, "distress_to_sympathetic_gain") is None


def test_b3_el_nucleo_declara_que_no_existe_ningun_mapeo_al_esfuerzo():
    """(3) NO HAY REGLA, y lo dice el núcleo con sus propias palabras. Fijado contra su fuente."""
    texto = (ROOT / "clinical_core" / "respiratory_distress.py").read_text(encoding="utf-8")
    assert "no WOB mapping exists" in texto
    assert "no family writes distress yet" in texto


def test_b4_la_unica_cantidad_que_se_mueve_es_la_eficacia_y_no_el_esfuerzo(sesion):
    """(4) LA QUE SÍ SE MUEVE ES OTRA COSA, y la decisión docente que creó el campo las separa expresamente."""
    ses = sesion(**{"MRS_CANDIDATE_LAB_ACID_BASE": "on"})
    for texto in ("Reassess in 20 minutes.", "Reassess in 20 minutes."):
        ses.order(texto)
    lecturas = ses.blood_gas()
    assert lecturas, "con la vía ácido-base declarada el gas debería viajar"
    minutos = sorted(lecturas)
    ventilacion = [lecturas[minuto]["ventilation"] for minuto in minutos]
    eficiencia = {round(lecturas[minuto]["efficiency"], 9) for minuto in minutos}
    assert len({round(valor, 6) for valor in ventilacion}) > 1, "la ventilación efectiva sí se mueve"
    assert eficiencia == {1.0}, eficiencia
    # Y la decisión docente del 2026-09-21 mantiene las tres cosas APARTE: carga, esfuerzo visible y eficacia.
    texto = (ROOT / "work_of_breathing.py").read_text(encoding="utf-8")
    for frase in ("**the respiratory load**", "**the visible effort**", "**ventilatory efficacy**"):
        assert frase in texto
    # La mecánica, que sería el otro candidato, vale 1,0 y el núcleo REHÚSA cualquier otro valor sin P2S-2.
    corredor = ses.enc.shadow.runner
    trayectoria, _anclas, _perfil = fam.replay_trajectory(corredor.replay_input().to_dict()["scenario"])
    assert {round(float(estado.aux.mechanics_efficiency), 9) for estado in trayectoria.states} == {1.0}
    # La negativa se lee del AST y no de una coincidencia de texto: el mensaje viaja partido en dos literales.
    arbol = ast.parse((ROOT / "clinical_core" / "derived.py").read_text(encoding="utf-8"))
    mensajes = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Raise) and "mechanics efficiency other than 1" in ast.unparse(nodo):
            mensajes.append(" ".join(ast.unparse(nodo).replace("'", " ").split()))
    assert mensajes, "el núcleo ya no rehúsa una eficiencia mecánica distinta de 1 sin P2S-2"
    assert any("mechanics candidate (P2S-2)" in item and "nothing else reads it" in item for item in mensajes)


def test_b5_la_etiqueta_heredada_necesita_ademas_dos_cosas_sin_representacion_en_el_nucleo():
    """Lo que quedaría fuera incluso con el canal escrito: la palabra de autoría y el reloj de agotamiento."""
    import work_of_breathing as wob
    assert wob.EXHAUSTION_LOAD == 1.25 and wob.EXHAUSTION_MIN == 25
    assert wob.LEVELS_PER_UNIT["gi_bleed"] == 3.0
    # La palabra de autoría manda mientras el paciente está donde el caso lo dejó: no es una función de la carga.
    assert wob.describe("gi_bleed", "Mildly increased", 1.0) == "Mildly increased"
    assert wob.describe("gi_bleed", "Mildly increased", 1.4) != "Mildly increased"
    # Y ninguna de las dos tiene canal, ancla ni campo de perfil en el núcleo.
    from clinical_core.state import AUXILIARY_FIELDS
    assert not [name for name in AUXILIARY_FIELDS if "exhaust" in name or "effort" in name]


def test_b6_el_campo_dice_que_mecanismo_le_falta_y_la_compuerta_lo_exige(sesion):
    """Un «no producido» a secas no le sirve a quien revisa. La compuerta lo rechaza, con control positivo.

    *[P14-03, 2026-12-31: el campo **cambió de clase declarada** --la carga respiratoria de esta familia resultó ser
    su circulación, que el núcleo sí calcula, y no su canal de distrés, que sigue vacío-- así que lo que esta prueba
    protege se mide donde ahora vive: el texto de los CUATRO mecanismos que le faltan al canal de distrés sigue en el
    campo, la celda vuelve a `NOT_PRODUCED_BY_THE_CORE` cuando la palabra no viaja, y la compuerta exige que **no
    pierda el texto ahí**, que es justo cuando quien revisa lo necesita. Los cuatro mecanismos siguen medidos en
    `test_b1` a `test_b4` de este mismo archivo.]*
    """
    campo = bedside.BY_KEY["work_of_breathing"]
    assert campo.missing and "NO WRITER" in campo.missing and "NO READER" in campo.missing
    assert "NO RULE" in campo.missing and "EFFICACY" in campo.missing
    ses = sesion()
    ses.order("Reassess in 10 minutes.")
    panel = ses.panel()
    celda = {item["key"]: item for item in panel["cells"]}["work_of_breathing"]
    assert celda["value"] is None and celda["provenance"] == bedside.NOT_PRODUCED
    assert celda["missing_mechanism"] == campo.missing
    assert panel["with_no_core_quantity_at_all"] == []
    # CONTROL POSITIVO: si la celda dejara de decirlo al caer a «no producido», la presentación se rechaza.
    celdas = [dict(item) for item in panel["cells"]]
    for item in celdas:
        if item["key"] == "work_of_breathing":
            item["missing_mechanism"] = None
    assert any("dropped the missing mechanism its field declares" in problema
               for problema in bedside.presentation_problems(celdas))


def test_b7_el_denominador_no_se_movio_y_la_cifra_gobernada_tampoco(sesion):
    """La regla del mandato: no forzar las cifras. Un ajuste de soporte **no** sube `governed_now`."""
    cobertura = bedside.coverage()
    assert cobertura["fields"] == 17 and cobertura["sustained"] == 9
    ses = sesion(**SOPORTE)
    ses.order("Reassess in 10 minutes.")
    ses.order("Give 4 L of oxygen by nasal cannula.")
    panel = ses.panel()
    assert panel["fields"] == 17
    assert panel["governed_now"] == 9 and panel["governed_now_including_pinned_labels"] == 9
    assert panel["applied_support_carried_by_the_core"] == ["respiratory_support"]
