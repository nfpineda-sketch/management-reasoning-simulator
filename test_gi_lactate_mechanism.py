"""P13-06: qué mueve el lactato de la hemorragia digestiva, medido. No es la entrega de oxígeno.

QUÉ MIDE. El mandato pide producción y aclaramiento simultáneos dependientes del estado, y prohíbe aceptar el
lactato congelado. Medido sobre el adaptador registrado y el perfil comprometido, el lactato **no está congelado**
--se mueve-- pero se mueve **0,045 mmol/L en una hora** de hemorragia activa con la hemoglobina en 6,7 g/dL y la PAM
cayendo 11 mmHg. Y lo que lo mueve **no es la entrega de oxígeno**: es el déficit de gasto.

LO QUE ESTO NO HACE. No elige ninguna magnitud, no declara ninguna severidad de llegada --el núcleo lo **impide**, y
esa guarda se comprueba aquí-- y no toca el núcleo. Las sondas son `synthetic_probe` declaradas, que es la fuente que
el propio núcleo admite para un experimento.

SÓLO LECTURA.
"""

from __future__ import annotations

import ast
import dataclasses
from pathlib import Path

import pytest

import runtime_shadow_families as fam
from clinical_core import integration

CASOS = ("gi_bleed_57m", "gi_bleed_72f")


def _corrida(caso, minutos=60, **sondas):
    ad = fam.ADAPTERS["gi_bleed"]
    anclas, perfil = ad.anchors(caso, "committed_default"), ad.profile("committed_default")
    if sondas:
        declarado = {**dict(getattr(anclas, "declared", {}) or {}),
                     **{nombre: "synthetic_probe" for nombre in sondas}}
        anclas = dataclasses.replace(anclas, declared=declarado, **sondas)
    return integration.run(anclas, tuple(ad.writers(caso, "committed_default")), minutos, perfil)


def test_a1_el_lactato_se_mueve_pero_apenas():
    """La cifra que el mandato pedía medir, en los dos casos."""
    medido = {}
    for caso in CASOS:
        d = _corrida(caso).derived()
        medido[caso] = (float(d[0].lactate), float(d[60].lactate))
    for caso, (inicio, fin) in medido.items():
        assert fin > inicio, (caso, inicio, fin)              # NO está congelado
        assert (fin - inicio) < 0.1, (caso, inicio, fin)       # y aun así se mueve menos de 0,1 en una hora
    # Y el paciente sí se está deteriorando por otros canales, así que no es que no pase nada.
    tr = _corrida("gi_bleed_57m")
    assert float(tr.derived()[60].map) < float(tr.derived()[0].map) - 10.0
    assert float(getattr(tr.states[60].blood, "shed_ml", 0.0)) > 100.0


def test_a2_las_doce_cantidades_auxiliares_y_las_dos_que_se_mueven():
    """El censo que explica la cifra: de doce, **dos** se mueven en una hora de hemorragia activa."""
    tr = _corrida("gi_bleed_57m")
    aux0, aux60 = tr.states[0].aux, tr.states[60].aux
    campos = [f.name for f in dataclasses.fields(aux0)]
    assert len(campos) == 12, campos
    se_mueven = sorted(
        f for f in campos
        if isinstance(getattr(aux0, f), (int, float)) and isinstance(getattr(aux60, f), (int, float))
        and abs(float(getattr(aux60, f)) - float(getattr(aux0, f))) > 1e-9)
    assert se_mueven == ["lactate_excess_mmol_l", "sympathetic_drive"], se_mueven
    # Y las que NO se mueven incluyen la demanda de oxígeno, que se queda en su valor basal.
    assert float(aux0.oxygen_demand) == float(aux60.oxygen_demand) == 1.0


def test_a3_la_entrega_de_oxigeno_y_la_deuda_no_son_estado_auxiliar_de_esta_familia():
    """La medición que cambia el diagnóstico: la cadena entrega -> deuda -> lactato no está en `aux`.

    De las siete cantidades que la jornada del 2026-12-22 separó --demanda, entrega, extracción usada, reserva
    disponible, agotamiento, déficit efectivo y carga reversible-- **sólo la demanda** es un campo del estado
    auxiliar. Las otras seis no lo son, así que el lactato de esta familia no puede estar siguiéndolas.
    """
    tr = _corrida("gi_bleed_57m")
    campos = {f.name for f in dataclasses.fields(tr.states[0].aux)}
    assert "oxygen_demand" in campos
    for ausente in ("oxygen_delivery", "oxygen_debt", "extraction_used", "extraction_reserve",
                    "effective_deficit", "reversible_burden"):
        assert ausente not in campos, ausente


def test_b1_el_nucleo_impide_declarar_una_severidad_de_llegada_sin_fuente():
    """La guarda que ya existe, y que es la razón por la que esto **no** se arregla eligiendo un número."""
    ad = fam.ADAPTERS["gi_bleed"]
    anclas, perfil = ad.anchors("gi_bleed_57m", "committed_default"), ad.profile("committed_default")
    for nombre, valor in (("arrival_oxygen_debt", 0.5), ("arrival_lactate_excess", 1.0)):
        with pytest.raises(Exception) as fallo:
            integration.run(dataclasses.replace(anclas, **{nombre: valor}), (), 1, perfil)
        mensaje = str(fallo.value)
        assert "names no source" in mensaje, mensaje
        assert "explicit_case" in mensaje and "synthetic_probe" in mensaje, mensaje


def test_b2_con_la_fuente_declarada_la_sonda_si_entra():
    """Y entra por la puerta que el núcleo admite: `synthetic_probe`, que es un experimento y no una calibración."""
    base = float(_corrida("gi_bleed_57m").derived()[60].lactate)
    subida = float(_corrida("gi_bleed_57m", arrival_oxygen_debt=2.0).derived()[60].lactate)
    assert subida > base, (base, subida)


@pytest.mark.parametrize("sonda,nombre", [
    ({"arrival_oxygen_debt": 4.0}, "deuda de llegada 4,0"),
    ({"metabolic_demand_baseline": 1.6}, "demanda basal 1,6"),
])
def test_c1_que_parametro_mueve_mas_el_lactato(sonda, nombre):
    """Las dos puertas medidas, **sin elegir ninguna**: para que la decisión clínica sepa cuál pesa."""
    base = float(_corrida("gi_bleed_57m").derived()[60].lactate)
    con = float(_corrida("gi_bleed_57m", **sonda).derived()[60].lactate)
    assert con > base, (nombre, base, con)


def test_c2_la_demanda_basal_pesa_mucho_mas_que_la_deuda_de_llegada():
    """Medido y comparado: la demanda mueve el lactato varias veces más que la deuda, a sondas comparables.

    Es la información que una persona docente necesita para `D0`: la pregunta útil no es «cuánta deuda trae», sino
    **cuál es la demanda metabólica de llegada de alguien que está sangrando**.
    """
    base = float(_corrida("gi_bleed_57m").derived()[60].lactate)
    por_deuda = float(_corrida("gi_bleed_57m", arrival_oxygen_debt=4.0).derived()[60].lactate) - base
    por_demanda = float(_corrida("gi_bleed_57m", metabolic_demand_baseline=1.6).derived()[60].lactate) - base
    assert por_deuda > 0.0 and por_demanda > 0.0, (por_deuda, por_demanda)
    assert por_demanda > 3.0 * por_deuda, (por_deuda, por_demanda)


def test_c3_ninguna_sonda_de_llegada_crea_el_canal_del_oxigeno():
    """Lo que ninguna sonda arregla: las seis cantidades siguen sin ser estado auxiliar, se ponga lo que se ponga."""
    for sonda in ({"arrival_oxygen_debt": 4.0}, {"metabolic_demand_baseline": 1.6},
                  {"arrival_lactate_excess": 2.0}):
        tr = _corrida("gi_bleed_57m", **sonda)
        campos = {f.name for f in dataclasses.fields(tr.states[0].aux)}
        assert "oxygen_delivery" not in campos and "oxygen_debt" not in campos, sonda


def test_d1_el_aclaramiento_esta_declarado_y_no_es_cero():
    """Producción y aclaramiento **simultáneos**: las dos constantes existen y el aclaramiento no está apagado."""
    perfil = fam.ADAPTERS["gi_bleed"].profile("committed_default")
    assert float(perfil.lactate_clearance_tau_min) == 60.0
    assert float(perfil.lactate_per_output_deficit) == 2.0
    assert float(perfil.lactate_floor) == 0.8
    assert float(perfil.debt_clearance_tau_min) == 60.0
    # Y el lactato de llegada está por encima del suelo, así que el aclaramiento tiene margen para actuar.
    assert float(_corrida("gi_bleed_57m").derived()[0].lactate) > float(perfil.lactate_floor)


def test_d2_este_arnes_no_escribe_nada():
    arbol = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute):
            assert nodo.func.attr not in {"write_text", "write_bytes", "mkdir", "unlink", "dump"}, nodo.func.attr
