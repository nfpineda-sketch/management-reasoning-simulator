"""Por que la consciencia no progresa: el techo es una escalera declarada, no un mecanismo.

`TD-516` dejo una medicion sin explicar: con el enlace de hipoventilacion declarado como sonda, el opioide llega a
SpO2 21 % con pulso y ritmo sinusal, y su **consciencia se queda en 2**. Este arnes mide por que, y la respuesta no es
que falte gravedad:

* con la **Enmienda 2 apagada** --que es como estan las diez corridas certificadas-- el nivel es
  `max(nivel de llegada, escalera de presion, escalera de oxigeno)`;
* las dos escaleras son **identicas en las diez** y las dos **topan en 2**: presion `<80 -> 1, <65 -> 2`; oxigeno
  `<87 -> 1, <80 -> 2`;
* asi que **ninguna corrida puede alcanzar el nivel 3** (`UNRESPONSIVE`) por mucho que empeore. El techo es 2
  (`OBTUNDED`), y es un techo **declarado**;
* y `opioid_35m` **llega** ya en 2, de modo que su nivel esta clavado desde el minuto 0 pase lo que pase: en 91
  minutos se ve **un solo** valor.

El mecanismo comun **si** tiene un nivel 3, con su corte en 0,80, y esta **apagado por omision**. De modo que el techo
no es una decision sobre la consciencia: es una consecuencia de que el mecanismo no corre.

Y el candidato comparable lo confirma **sin elegir ninguna magnitud**: declarado el mecanismo con los testigos que ya
existen, el opioide **si** progresa al nivel 3, y los **tres** testigos dan el mismo veredicto --difieren solo en
cuando, por seis minutos--. Declararlo **no infla** a las demas: de las diez corridas solo se mueven las dos del
opioide.

**Nada se arregla aqui.** Ni se toca `clinical_core/`, ni se elige un corte, ni se enciende la Enmienda 2, ni se
amplia ninguna autoridad. Solo lectura.
"""
from __future__ import annotations

import dataclasses

import test_mechanism_matrix_analysis as mm
import test_physiology_decisions_analysis as pd
from clinical_core import derived as dv, integration, systemic_consciousness as sc

SONDA_R = 0.8
HORIZONTE_LARGO = 90

#: Lo medido el 2026-12-28, identico en las diez corridas. Si una corrida nueva trae otra escalera, estas pruebas lo
#: dicen en vez de callarlo: el techo es una DECLARACION por caso, no una constante del nucleo.
ESCALERA_DE_PRESION = ((80.0, 1), (65.0, 2))
ESCALERA_DE_OXIGENO = ((87.0, 1), (80.0, 2))


def escaleras_de(runner) -> dict:
    p = runner.profile
    return {"pressure_levels": tuple((float(t), int(l)) for t, l in p.pressure_levels),
            "oxygen_levels": tuple((float(t), int(l)) for t, l in p.oxygen_levels),
            "arrival_level": int(runner.anchors.consciousness_level),
            "amendment_2_off": p.amendment_2 is None}


def techo_de(runner) -> int:
    """El nivel mas alto que esta corrida puede mostrar hoy, sin encender nada."""
    medido = escaleras_de(runner)
    return max([medido["arrival_level"]]
               + [l for _, l in medido["pressure_levels"]]
               + [l for _, l in medido["oxygen_levels"]])


def _curso(family: str, case_id: str, minutes: int = HORIZONTE_LARGO):
    runner = mm._open(family, case_id)
    p = (dataclasses.replace(runner.profile, respiratory_quotient=SONDA_R)
         if runner.profile.respiratory_mechanics else runner.profile)
    t = integration.run(runner.anchors, runner.contributors(), minutes, p)
    return runner, p, [dv.derive(s, runner.anchors, p) for s in t.states]


# == 1 · de donde sale el nivel cuando la enmienda esta apagada ========================================================

def test_las_diez_corren_con_la_enmienda_2_apagada():
    for family, case_id in pd._runs():
        runner = mm._open(family, case_id)
        if runner is None:
            continue
        assert escaleras_de(runner)["amendment_2_off"] is True, f"{family}/{case_id}"


def test_con_la_enmienda_apagada_el_nivel_es_el_maximo_de_tres_declaraciones():
    import inspect
    fuente = inspect.getsource(dv.derive)
    assert "if profile.amendment_2 is None:" in fuente
    assert "max(anchors.consciousness_level, _level(sbp, profile.pressure_levels)" in fuente
    assert "_level(spo2, profile.oxygen_levels)" in fuente


# == 2 · las dos escaleras, identicas en las diez y las dos topadas en 2 ===============================================

def test_las_dos_escaleras_son_las_mismas_en_las_diez_corridas():
    vistas = set()
    for family, case_id in pd._runs():
        runner = mm._open(family, case_id)
        if runner is None:
            continue
        medido = escaleras_de(runner)
        vistas.add((medido["pressure_levels"], medido["oxygen_levels"]))
    assert vistas == {(ESCALERA_DE_PRESION, ESCALERA_DE_OXIGENO)}, vistas


def test_ninguna_corrida_puede_alcanzar_el_nivel_3_por_mucho_que_empeore():
    techos = {}
    for family, case_id in pd._runs():
        runner = mm._open(family, case_id)
        if runner is None:
            continue
        techos[f"{family}/{case_id}"] = techo_de(runner)
    # `TD-1050` (2026-12-31): antes **10**. Censo repuntado por una reparación declarada y ajena, `TD-597`
    # (`1e74fed4`, 2026-12-29): el adaptador de ACS declaraba **un** caso y le devolvía una referencia fija de la
    # Fase 2, y desde la reparación declara los **seis** pacientes de ACS, cada uno anclando con su propio arribo.
    # Lo que esta prueba protege NO cambió y se verificó en las dos direcciones: las **15** corridas siguen
    # topando en 2, ninguna alcanza el 3, y el conjunto de techos sigue siendo exactamente `{2}`.
    assert len(techos) == 15
    assert set(techos.values()) == {2}, techos
    assert sc.CATEGORIES[2] == "OBTUNDED", "el techo de hoy"
    assert sc.CATEGORIES[3] == "UNRESPONSIVE", "el nivel que nadie puede alcanzar"


# == 3 · el opioide, clavado en 2 desde el minuto 0 ====================================================================

def test_el_opioide_llega_en_dos_y_no_se_mueve_en_noventa_minutos():
    runner, _, curso = _curso("opioid", "opioid_35m")
    assert escaleras_de(runner)["arrival_level"] == 2, "llega ya en el techo"
    niveles = sorted({int(r.consciousness_level) for r in curso})
    assert niveles == [2], f"se vio mas de un valor: {niveles}"
    # mientras la saturacion recorre casi sesenta puntos
    assert float(curso[0].spo2) - float(curso[-1].spo2) > 55.0


def test_el_otro_opioide_tambien_y_no_es_una_casualidad_de_un_caso():
    runner, _, curso = _curso("opioid", "opioid_67f")
    assert escaleras_de(runner)["arrival_level"] == 2
    assert sorted({int(r.consciousness_level) for r in curso}) == [2]


# == 4 · el mecanismo comun si tiene el nivel que falta, y esta apagado ================================================

def test_el_mecanismo_comun_tiene_un_nivel_3_con_su_corte():
    assert sc.CATEGORY_CUTS == (0.25, 0.5, 0.8)
    assert len(sc.CATEGORIES) == 4
    assert sc.category_index(0.81) == 3 and sc.category_index(0.79) == 2


def test_el_mecanismo_comun_no_puede_leerse_sin_declarar_la_enmienda():
    """La prueba de que el techo viene de que el mecanismo NO corre: pedirselo sin declararla falla."""
    import pytest
    runner, p, _ = _curso("opioid", "opioid_35m", minutes=1)
    t = integration.run(runner.anchors, runner.contributors(), 1, p)
    with pytest.raises(AttributeError):
        sc.readout(t.states[0], runner.anchors, p)


# == 5 · el candidato comparable: que pasaria con el mecanismo declarado ===============================================
# Los tres testigos YA existen y estan ratificados solo para desarrollo. Declararlos sobre una copia del perfil no
# elige ninguna magnitud: es la unica forma de contestar «¿deberia poder empeorar?» con fisiologia en vez de opinion.

TESTIGOS = ("LOW", "CENTER_REFERENCE", "HIGH")


def _con_mecanismo(family: str, case_id: str, witness: str, minutes: int = HORIZONTE_LARGO):
    runner = mm._open(family, case_id)
    p = dataclasses.replace(runner.profile, amendment_2=sc.WITNESSES[witness])
    if runner.profile.respiratory_mechanics:
        p = dataclasses.replace(p, respiratory_quotient=SONDA_R)
    t = integration.run(runner.anchors, runner.contributors(), minutes, p)
    return runner, p, t


def test_con_el_mecanismo_declarado_el_opioide_SI_progresa_al_nivel_3():
    for witness in TESTIGOS:
        runner, p, t = _con_mecanismo("opioid", "opioid_35m", witness)
        niveles = sorted({sc.readout(s, runner.anchors, p)["category_index"] for s in t.states})
        assert max(niveles) == 3, f"{witness}: {niveles}"
        assert 2 in niveles, f"{witness}: debe partir del 2 y subir, no nacer en 3"


def test_los_tres_testigos_coinciden_en_el_veredicto_y_difieren_solo_en_el_cuando():
    cruces = {}
    for witness in TESTIGOS:
        runner, p, t = _con_mecanismo("opioid", "opioid_35m", witness)
        cruces[witness] = next(i for i, s in enumerate(t.states)
                               if sc.readout(s, runner.anchors, p)["category_index"] >= 3)
    # HIGH cruza antes y LOW despues: monotono en el testigo, como debe ser
    assert cruces["HIGH"] < cruces["CENTER_REFERENCE"] < cruces["LOW"], cruces
    # y todo el rango del testigo cabe en pocos minutos: el veredicto no depende de elegir uno
    assert cruces["LOW"] - cruces["HIGH"] <= 10, cruces


def test_quien_sube_es_la_carga_sistemica_y_no_el_estado_neurologico_declarado():
    runner, p, t = _con_mecanismo("opioid", "opioid_35m", "CENTER_REFERENCE")
    primarios, sistemicos = [], []
    for s in t.states:
        c = sc.readout(s, runner.anchors, p)["contributors"]
        primarios.append(round(c[sc.PRIMARY], 6))
        sistemicos.append(c[sc.SYSTEMIC])
    assert len(set(primarios)) == 1, "el estado neurologico declarado es plano"
    assert sistemicos[0] == 0.0 and sistemicos[-1] > 0.9, (sistemicos[0], sistemicos[-1])


def test_declararlo_no_infla_a_las_demas_familias():
    """La medicion de seguridad: encenderlo mueve dos de diez, y solo donde la sonda lo empuja."""
    movidas = []
    for family, case_id in pd._runs():
        runner = mm._open(family, case_id)
        if runner is None:
            continue
        _, p, t = _con_mecanismo(family, case_id, "CENTER_REFERENCE", minutes=60)
        if max(sc.readout(s, runner.anchors, p)["category_index"] for s in t.states) >= 2:
            movidas.append(f"{family}/{case_id}")
    assert sorted(movidas) == ["opioid/opioid_35m", "opioid/opioid_67f"], movidas
