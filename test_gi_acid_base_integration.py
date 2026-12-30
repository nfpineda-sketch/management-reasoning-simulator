"""P13-01: la vía ácido-base de la hemorragia digestiva, CONECTADA — y por qué no elige ninguna magnitud.

QUÉ CIERRA. `TD-671` dejó medido que las tres celdas del gas del laboratorio no son huecos del modelo: el núcleo
**tiene** la física entera y se **niega** a producirla para el perfil comprometido de esta familia, porque ese perfil
no declara las tres ganancias que la física exige juntas. El testigo de `runtime_shadow_families` decía lo que el gas
**haría**, con su propia ficha admitiendo que «ningún adaptador registrado lo lee». Esto lo conecta.

QUÉ MIDE, Y POR QUÉ ESO ES LO QUE IMPORTA. Que conectar **no elige ninguna magnitud**, por tres caminos
independientes que se comprueban aquí uno a uno:

  a) las tres ganancias valen **lo mismo** en las 13 familias que las declaran, así que no hay región que recorrer ni
     punto que escoger: son la física común y la hemorragia digestiva es la ÚNICA excepción;
  b) las tres coinciden **dígito a dígito** con `clinical_core.acid_base.VALIDATION_CANDIDATE`, que el núcleo
     reconstruyó por su cuenta contra corridas completas: dos caminos y un solo valor;
  c) el bicarbonato y la PaCO2 de llegada **los escribe el banco de casos**, y la regla que los traslada al ancla ya
     se aplica en 13 de los 15 casos. Los dos de esta familia eran los únicos con las dos anclas en `None` mientras
     el banco sí declara su gas, de modo que el núcleo les imponía su referencia universal.

QUÉ NO DECIDE. Que el valor sea común en el repositorio no demuestra que una hemorragia digestiva produzca ácido por
el MISMO acoplamiento déficit -> ácido que un infarto o una crisis asmática. Eso es `GI-D3`, es clínico y sigue
**abierto**: por eso el panel marca esas tres celdas con una clase de procedencia propia que nombra la decisión, en
vez de presentarlas como el núcleo a secas, y por eso la vía está **apagada por omisión**.

SÓLO LECTURA. Este arnés no escribe ningún registro, no toca `clinical_core/`, no registra ningún adaptador, no
cambia ninguna concesión ni instantánea y no concede ninguna autoridad.
"""

from __future__ import annotations

import dataclasses
import re
from pathlib import Path

import pytest

import runtime_shadow_families as fam
from candidate_lab import bedside
from clinical_core import acid_base, derived as dv, integration

#: Las tres que el núcleo exige **juntas o ninguna**, por su nombre del propio núcleo.
TRES_GANANCIAS = ("deficit_to_acid_gain", "acid_clearance_tau_min", "acid_to_drive_gain")
#: Los dos casos de la familia, que son exactamente los que la referencia ácido-base del núcleo cubre.
CASOS = ("gi_bleed_57m", "gi_bleed_72f")


def _casos_con_adaptador():
    return [(familia, caso) for familia, ad in sorted(fam.ADAPTERS.items()) for caso in ad.cases]


def _abg_del_banco():
    """El gas que el banco escribe para cada caso, leído de su fuente y no copiado aquí."""
    texto = Path("clinical_cases.py").read_text(encoding="utf-8")
    salida = {}
    for _familia, caso in _casos_con_adaptador():
        i = texto.find(f'"{caso}"')
        if i < 0:
            continue
        hallado = re.search(r"abg=\(([\d.]+),\s*([\d.]+)", texto[i:i + 4000])
        if hallado:
            salida[caso] = (float(hallado.group(1)), float(hallado.group(2)))
    return salida


def test_a1_las_tres_ganancias_valen_lo_mismo_en_todas_las_que_las_declaran():
    """(a) No hay región que recorrer: un solo valor por ganancia, y la hemorragia digestiva es la única excepción."""
    valores = {nombre: set() for nombre in TRES_GANANCIAS}
    sin_declarar = []
    for familia, caso in _casos_con_adaptador():
        perfil = fam.ADAPTERS[familia].profile("committed_default")
        leidos = [getattr(perfil, nombre, None) for nombre in TRES_GANANCIAS]
        if all(valor is None for valor in leidos):
            sin_declarar.append(caso)
            continue
        for nombre, valor in zip(TRES_GANANCIAS, leidos):
            valores[nombre].add(float(valor))
    # Un solo valor por ganancia: no es una banda, es una constante común ya en uso.
    for nombre in TRES_GANANCIAS:
        assert len(valores[nombre]) == 1, (nombre, sorted(valores[nombre]))
    # Y los únicos que no la declaran son los dos de la hemorragia digestiva.
    assert sorted(sin_declarar) == sorted(CASOS), sin_declarar


def test_a2_el_valor_comun_coincide_digito_a_digito_con_el_que_el_nucleo_valido():
    """(b) Dos caminos independientes, un solo valor: las 13 familias y la reconstrucción del propio núcleo."""
    candidato = fam.acid_base_candidate()
    perfil = fam.ADAPTERS["acs"].profile("committed_default")
    for nombre in TRES_GANANCIAS:
        assert float(candidato[nombre]) == float(getattr(perfil, nombre)), nombre
    ganancia, _i57, _i72, carga, tau = acid_base.VALIDATION_CANDIDATE
    assert float(candidato["acid_to_drive_gain"]) == float(ganancia)
    assert float(candidato["acid_clearance_tau_min"]) == float(tau)
    assert float(candidato["deficit_to_acid_gain"]) == float(carga) / float(tau)


def test_a3_el_gas_de_llegada_lo_escribe_el_banco_y_solo_esta_familia_no_lo_recibia():
    """(c) La regla de traslado ya se aplicaba en 13 de 15, y los dos de esta familia eran los únicos con `None`."""
    banco, coinciden, sin_trasladar = _abg_del_banco(), [], []
    for familia, caso in _casos_con_adaptador():
        if caso not in banco:
            continue
        ph, paco2 = banco[caso]
        hco3 = round(.03 * paco2 * 10 ** (ph - 6.1), 1)
        anclas = fam.ADAPTERS[familia].anchors(caso, "committed_default")
        if anclas.arrival_bicarbonate is None and anclas.arrival_paco2 is None:
            sin_trasladar.append(caso)
        elif anclas.arrival_bicarbonate == hco3 and anclas.arrival_paco2 == paco2:
            coinciden.append(caso)
    assert sorted(sin_trasladar) == sorted(CASOS), sin_trasladar
    assert len(coinciden) == 13, sorted(coinciden)


def test_a4_la_ida_y_vuelta_del_gas_es_la_misma_ecuacion_por_los_dos_lados():
    """El pH que el núcleo recalcula del HCO3 y la PaCO2 del banco reproduce el pH que el banco declara.

    La única diferencia admitida es la que el **redondeo del propio banco** obliga, y no una tolerancia elegida: el
    banco publica el bicarbonato con UN decimal (`clinical_cases._gas`: `round(.03 * co2 * 10 ** (ph - 6.1), 1)`),
    de modo que el HCO3 escrito puede estar hasta 0,05 mmol/L del que la ecuación da, y esos 0,05 se propagan al pH
    como `log10((HCO3 + 0,05) / HCO3)` --unas once diezmilésimas con estos valores--. La cota se CALCULA aquí de ese
    redondeo, caso por caso: si el modelo se separara de la ecuación aunque fuera un poco más, esto lo vería.
    """
    import math
    for caso in CASOS:
        gas = acid_base.authored_gas(caso)
        hco3, paco2, ph = float(gas["hco3"]), float(gas["paco2"]), float(gas["ph"])
        recalculado = dv.carbonic_ph(hco3, paco2)
        cota = math.log10((hco3 + 0.05) / hco3)          # el medio paso del redondeo del banco, en unidades de pH
        assert abs(recalculado - ph) <= cota, (caso, recalculado, ph, cota)
        # Y la cota es pequeña de verdad: esto no es una tolerancia que admita cualquier cosa.
        assert cota < 0.002, (caso, cota)


def test_b1_la_copia_declara_la_via_y_el_adaptador_registrado_no_cambia():
    """La copia nunca se registra: el registrado, su perfil y su negativa quedan exactamente como estaban."""
    registrado = fam.ADAPTERS["gi_bleed"]
    copia = fam.with_acid_base(registrado)
    assert copia is not registrado
    assert dv.acid_base_active(copia.profile("committed_default")) is True
    assert dv.acid_base_active(registrado.profile("committed_default")) is False
    assert getattr(registrado, "acid_base_declared", False) is False
    assert fam.ADAPTERS["gi_bleed"] is registrado
    assert copia.family == registrado.family and copia.cases == registrado.cases
    assert fam.ACID_BASE_WITNESS_ID in copia.version


def test_b2_la_copia_se_niega_a_quien_ya_declara_la_via_y_a_quien_el_nucleo_no_cubre():
    """Falla cerrado, con el motivo por su nombre y sin completarlo con un valor."""
    for familia in ("acs", "asthma", "opioid", "pulmonary_edema", "pulmonary_embolism"):
        with pytest.raises(ValueError) as fallo:
            fam.with_acid_base(fam.ADAPTERS[familia])
        assert fam.ACID_BASE_COPY_ALREADY in str(fallo.value)
    with pytest.raises(ValueError) as fallo:
        fam.with_acid_base(fam.with_acid_base(fam.ADAPTERS["gi_bleed"]))
    assert fam.ACID_BASE_COPY_ALREADY in str(fallo.value)
    with pytest.raises(TypeError):
        fam.with_acid_base(object())


def test_b3_la_copia_reproduce_el_gas_de_llegada_que_el_caso_tiene_escrito():
    """El minuto 0 no es un ajuste: es el gas del banco, por los dos casos."""
    copia = fam.with_acid_base(fam.ADAPTERS["gi_bleed"])
    for caso in CASOS:
        gas = acid_base.authored_gas(caso)
        anclas, perfil = copia.anchors(caso, "committed_default"), copia.profile("committed_default")
        assert anclas.arrival_bicarbonate == float(gas["hco3"])
        assert anclas.arrival_paco2 == float(gas["paco2"])
        trayectoria = integration.run(anclas, (), 5, perfil)
        leido = fam.acid_base_minute(trayectoria.states[0], anclas, perfil)
        assert abs(leido["ph"] - float(gas["ph"])) < 0.005, (caso, leido["ph"])
        assert abs(leido["paco2"] - float(gas["paco2"])) < 0.05
        assert abs(leido["bicarbonate"] - float(gas["hco3"])) < 0.05


def test_b4_el_gas_responde_al_sangrado_en_la_direccion_correcta_sin_llegar_a_empeorar():
    """Hallazgo clínico, medido y no corregido: a la tasa de desarrollo la acidosis **mejora sola**.

    La producción por déficit frena el aclaramiento --la pendiente de la carga se aplana minuto a minuto-- pero no
    llega a superarlo, de modo que en una hora de sangrado activo el bicarbonato SUBE. No se toca ninguna constante
    para cambiarlo: la tasa de desarrollo de esta familia ya está declarada como referencia histórica y no como una
    tasa identificada clínicamente (`TD-148`), y qué tasa haría progresar la acidosis es parte de esa decisión.
    """
    copia = fam.with_acid_base(fam.ADAPTERS["gi_bleed"])
    for caso in CASOS:
        anclas, perfil = copia.anchors(caso, "committed_default"), copia.profile("committed_default")
        escritores = tuple(copia.writers(caso, "committed_default"))
        assert escritores, caso
        trayectoria = integration.run(anclas, escritores, 60, perfil)
        cargas = [trayectoria.states[minuto].aux.metabolic_acid_burden for minuto in (0, 15, 30, 45, 60)]
        # Baja en todo el tramo...
        assert cargas == sorted(cargas, reverse=True), (caso, cargas)
        # ...y cada vez más despacio: eso es la producción por déficit frenando al aclaramiento.
        caidas = [cargas[i] - cargas[i + 1] for i in range(len(cargas) - 1)]
        assert caidas == sorted(caidas, reverse=True), (caso, caidas)
        # Y la sangre que se perdió es real, no cero: la frenada se mide contra un sangrado que ocurrió.
        assert float(getattr(trayectoria.states[60].blood, "shed_ml", 0.0)) > 0.0


def test_c1_el_panel_pasa_de_nueve_a_doce_campos_cuando_el_gas_viaja():
    """El antes y el después, sobre el mismo panel: 9 / 17 sin el gas, 12 / 17 con él."""
    sin_gas = bedside.panel({"minute": 0, "sbp": 88.0})
    assert sin_gas["blood_gas_travelled"] is False
    assert sin_gas["governed_now"] == 9
    assert sin_gas["under_an_open_decision"] == []
    con_gas = bedside.panel({"minute": 0, "sbp": 88.0},
                            gas={"ph": 7.37, "paco2": 31.0, "bicarbonate": 17.3})
    assert con_gas["blood_gas_travelled"] is True
    assert con_gas["governed_now"] == 12
    assert con_gas["under_an_open_decision"] == ["bicarbonate_mmol_l", "pco2_mm_hg", "ph"]
    # Y los tres traen el número, con el motor dentro y la decisión abierta nombrada en la propia celda.
    for celda in con_gas["cells"]:
        if celda["key"] in ("ph", "pco2_mm_hg", "bicarbonate_mmol_l"):
            assert celda["provenance"] == bedside.FROM_THE_CORE_UNDER_AN_OPEN_DECISION
            assert celda["declared_provenance"] == bedside.REFUSED_FOR_THIS_PROFILE
            assert celda["open_decision"] == bedside.GAS_OPEN_DECISION
            assert celda["from_the_blood_gas"] is True
            assert celda["value"] is not None and celda["engine"]


def test_c2_sin_el_gas_las_tres_celdas_quedan_exactamente_como_estaban():
    """Apagado por omisión quiere decir idéntico, no parecido: celda por celda contra la declaración."""
    panel = bedside.panel({"minute": 0, "sbp": 88.0})
    for celda in panel["cells"]:
        if celda["key"] in ("ph", "pco2_mm_hg", "bicarbonate_mmol_l"):
            assert celda["provenance"] == bedside.REFUSED_FOR_THIS_PROFILE
            assert celda["value"] is None and celda["raw"] is None
            assert celda["engine"] is None and celda["open_decision"] is None
    assert bedside.presentation_problems(panel["cells"]) == []


def test_c3_la_compuerta_de_presentacion_rechaza_una_celda_que_no_nombra_su_decision():
    """El control positivo: la clase nueva no se puede usar sin decir de qué decisión depende."""
    panel = bedside.panel({"minute": 0}, gas={"ph": 7.37, "paco2": 31.0, "bicarbonate": 17.3})
    celdas = [dict(celda) for celda in panel["cells"]]
    assert bedside.presentation_problems(celdas) == []
    for celda in celdas:
        if celda["key"] == "ph":
            celda["open_decision"] = None
    assert any("does not name it" in problema for problema in bedside.presentation_problems(celdas))
    otras = [dict(celda) for celda in panel["cells"]]
    for celda in otras:
        if celda["key"] == "sbp":
            celda.update({"provenance": bedside.FROM_THE_CORE_UNDER_AN_OPEN_DECISION,
                          "open_decision": bedside.GAS_OPEN_DECISION, "from_the_blood_gas": False})
    assert any("not the gas" in problema for problema in bedside.presentation_problems(otras))


def test_d1_la_bandera_del_laboratorio_esta_apagada_por_omision(monkeypatch):
    """Sin la bandera no hay gas, y cualquier otro valor tampoco la enciende."""
    from candidate_lab import session as modulo

    class _Falsa:
        acid_base_declared = modulo.LabSession.acid_base_declared
        blood_gas = modulo.LabSession.blood_gas
        ACID_BASE_FLAG = modulo.LabSession.ACID_BASE_FLAG
        ACID_BASE_ON = modulo.LabSession.ACID_BASE_ON
        enc = None

    sesion = _Falsa()
    monkeypatch.delenv(modulo.LabSession.ACID_BASE_FLAG, raising=False)
    assert sesion.acid_base_declared() is False and sesion.blood_gas() == {}
    for valor in ("", "off", "ON", "1", "true", "si"):
        monkeypatch.setenv(modulo.LabSession.ACID_BASE_FLAG, valor)
        assert sesion.acid_base_declared() is False, valor
    monkeypatch.setenv(modulo.LabSession.ACID_BASE_FLAG, "on")
    assert sesion.acid_base_declared() is True


def test_d2_este_arnes_no_escribe_nada():
    """Guarda de alcance, medida sobre el AST y no sobre el texto: ninguna llamada de escritura."""
    import ast
    arbol = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    prohibidas = {"write_text", "write_bytes", "mkdir", "unlink", "dump", "setenv_global"}
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute):
            assert nodo.func.attr not in prohibidas, nodo.func.attr
