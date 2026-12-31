"""La MEDICIÓN que abrió la Enmienda 8: qué hay ya de la cadena entrega → metabolismo → lactato, qué falta, y cuáles
de las cantidades de llegada están identificadas.

Arnés de **sólo lectura**: no escribe ningún registro, no elige ningún parámetro, no toca `clinical_core/` y ninguna
pantalla lo importa. Existe para que lo que el informe afirma sea reproducible por quien lea el repositorio.

La contradicción que se le pidió resolver midiendo. `docs/JORNADA_2026-12-22_INFORME.md` dice que `F-1` y `F-2` se
resolvieron «con siete cantidades separadas —demanda, entrega, extracción usada, reserva disponible, agotamiento,
déficit efectivo y carga reversible—». Un censo de los 12 campos reales de `AuxiliaryState` no encuentra ninguna de
ellas. **Las dos cosas son ciertas**, y `A1` lo mide: las siete viven como cantidades DERIVADAS canónicas, más el
canal conservado `D`, no como campos auxiliares. Por eso un censo de `aux` las pierde.
"""
from __future__ import annotations

import dataclasses

import pytest

from clinical_core import derived as dv
from clinical_core import gi_reference as gr
from clinical_core import integration, oxygen_cascade as x8, shadow, state as st
from clinical_core.derived import CoreProfile


# -- A. la contradicción: dónde vive cada una de las siete cantidades --------------------------------------------
def test_a1_las_siete_cantidades_existen_como_derivadas_canonicas_y_no_como_campos_de_aux():
    """La respuesta a la contradicción, medida: ninguna de las siete es un campo de `aux`, y las siete son legibles.

    Esto es lo que el mandato pide comprobar ANTES de añadir campos: `oxygen_demand` sí es un campo auxiliar, porque
    es la demanda MODIFICADA del minuto y la integran los contribuyentes; todo lo demás es función del estado.
    """
    campos_aux = set(st.AuxiliaryState.__dataclass_fields__)
    assert len(campos_aux) == 12, sorted(campos_aux)
    assert "oxygen_demand" in campos_aux  # la única de las siete que SÍ es un campo auxiliar
    for nombre in ("oxygen_delivery", "extraction_used", "extraction_reserve", "oxygen_debt", "effective_deficit",
                   "reversible_burden"):
        assert nombre not in campos_aux, f"{nombre} NO es un campo de aux, y por eso el censo lo perdió"
    # y aquí está cada una, legible hoy en el núcleo certificado:
    for nombre in ("relative_delivery", "effective_delivery", "oxygen_demand", "delivery_deficit",
                   "effective_oxygen_deficit", "oxygen_balance", "lactate_excess", "lactate_baseline",
                   "lactate_after_minute"):
        assert callable(getattr(dv, nombre)), f"{nombre} no es legible en clinical_core.derived"
    assert "delivery_rel" in dv.Derived.__dataclass_fields__ and "output_rel" in dv.Derived.__dataclass_fields__
    assert "D" in st.CoreState.__dataclass_fields__, "la deuda acumulada ES un canal conservado del estado"


def test_a2_solo_la_deuda_acumulada_es_fundamental_y_el_resto_se_deriva():
    """Por qué `D` no se puede derivar, medido en vez de argumentado: dos cursos distintos llegan a la MISMA entrega
    con deudas distintas, así que ninguna función del estado final la recupera."""
    tabla = {nombre: fila["kind"] for nombre, fila in x8.CASCADE_QUANTITIES.items()}
    assert [nombre for nombre, clase in tabla.items() if clase == x8.CONSERVED] == ["accumulated_debt"]
    lento = shadow.run_shadow("gi_bleed_57m", "untreated_60").core
    rapido = shadow.run_shadow("gi_bleed_57m", "aggressive_volume").core
    assert lento.states[-1].D != rapido.states[-1].D, "las dos deudas difieren"


# -- B. la cadena YA se ejecuta sobre el perfil de GI -------------------------------------------------------------
@pytest.mark.parametrize("minuto,entrega,deficit,deuda,lactato", [
    (0, 1.0, 0.0, 0.0, 4.4),
    (60, 0.8218585939671916, 0.17814140603280837, 5.2786828758856155, 4.445490136176611),
])
def test_b1_el_paciente_no_tratado_mueve_las_siete_cantidades_en_cada_minuto(minuto, entrega, deficit, deuda, lactato):
    """La premisa «ninguna sonda crea el canal del oxígeno» es FALSA y así se mide: el canal es `D`, un campo del
    estado, y `delivery_rel`, una derivada. Ninguno de los dos es un campo de `aux`."""
    trayectoria = shadow.run_shadow("gi_bleed_57m", "untreated_60").core
    estado = trayectoria.states[minuto]
    lectura = x8.read(estado, trayectoria.anchors, trayectoria.profile)
    assert lectura.delivery_index == entrega
    assert lectura.effective_deficit == deficit
    assert lectura.accumulated_debt == deuda == estado.D
    assert dv.derive(estado, trayectoria.anchors, trayectoria.profile).lactate == lactato


def test_b2_la_cadena_esta_conectada_al_perfil_de_GI_y_no_es_un_solo_deficit_de_gasto():
    """El mandato lo pide expresamente: que la fisiología del lactato NO se reduzca a un déficit de gasto cardíaco.
    Medido: el flujo y el contenido se mueven por separado, y hay escenarios donde el contenido manda."""
    flujo_y_contenido = {}
    for escenario in ("untreated_60", "prbc_2u_over_60", "saline_2l_over_20", "oxygen_non_rebreather"):
        trayectoria = shadow.run_shadow("gi_bleed_57m", escenario).core
        fin = trayectoria.states[-1]
        lectura = x8.read(fin, trayectoria.anchors, trayectoria.profile)
        flujo_y_contenido[escenario] = (round(lectura.flow_rel, 4), round(lectura.arterial_content_rel, 4))
    # la transfusión sube las DOS cosas; el cristaloide sube el flujo y BAJA el contenido (anemia dilucional)
    assert flujo_y_contenido["prbc_2u_over_60"][0] > 1.0 and flujo_y_contenido["prbc_2u_over_60"][1] > 1.0
    assert flujo_y_contenido["saline_2l_over_20"][1] < 1.0, \
        "el cristaloide tiene que bajar el contenido arterial, y el núcleo ya lo modela"
    assert flujo_y_contenido["untreated_60"][0] < 1.0 and flujo_y_contenido["untreated_60"][1] < 1.0


def _llegada_candidata():
    """La severidad de llegada CANDIDATA, declarada como sonda sintética, que es la única forma en que el núcleo la
    acepta: una cantidad de llegada no neutra sin procedencia la rechaza (ver `D3`). Ninguno de estos valores está
    elegido ni aprobado: son el punto que la región de la propia familia ofrece como representativo."""
    valores = {"arrival_delivery_ratio": 0.34, "arrival_oxygen_debt": 20.0, "arrival_lactate_excess": 3.4}
    anclas = gr.candidate_anchors("gi_bleed_57m", valores)
    perfil = dataclasses.replace(shadow.run_shadow("gi_bleed_57m", "untreated_60").core.profile,
                                 oxygen_extraction_reserve=2.5, lactate_clearance_tau_min=120.0)
    # El escritor de la hemorragia es el MISMO que la sombra publicada corre: sin él el paciente no sangra y la
    # medición no mediría nada.
    sangrado = shadow.run_shadow("gi_bleed_57m", "untreated_60").core.contributors
    return anclas, perfil, sangrado


# -- C. lo que la medición encontró que falta --------------------------------------------------------------------
def test_c1_el_lactato_del_paciente_TRATADO_esta_clavado_en_su_valor_de_llegada():
    """El hallazgo material. Con `arrival_lactate_excess = 0` la línea base del lactato ES el lactato de llegada, así
    que el lactato **no puede bajar de 4,4 en ningún escenario**, por bien tratado que esté el paciente."""
    clavados = {}
    for escenario in ("prbc_2u_over_60", "definitive_management", "aggressive_volume"):
        trayectoria = shadow.run_shadow("gi_bleed_57m", escenario).core
        fin = dv.derive(trayectoria.states[-1], trayectoria.anchors, trayectoria.profile)
        clavados[escenario] = fin.lactate
        lectura = x8.read(trayectoria.states[-1], trayectoria.anchors, trayectoria.profile)
        assert lectura.delivery_index > 1.0, f"{escenario}: la entrega sí mejora"
    assert set(clavados.values()) == {4.4}, clavados
    assert dv.lactate_baseline(shadow.run_shadow("gi_bleed_57m", "untreated_60").core.anchors) == 4.4


def test_c2_la_envolvente_docente_de_120_minutos_es_inalcanzable_por_construccion():
    """Y lo que eso significa contra lo que las personas docentes ya aprobaron: `FD-LAC-05` pide [1,5; 4,0] a los 120
    minutos tras el manejo definitivo, y el núcleo entrega 4,4. No se toca la envolvente: se mide la distancia."""
    from clinical_core import faculty_constraints as fc
    envolvente = fc.ENVELOPES_120["gi_bleed_57m"]
    baja, alta = envolvente["low"], envolvente["high"]
    assert (baja, alta, envolvente["minute"]) == (1.5, 4.0, 120)
    trayectoria = shadow.run_shadow("gi_bleed_57m", "definitive_management").core
    final = dv.derive(trayectoria.states[-1], trayectoria.anchors, trayectoria.profile).lactate
    assert final > alta, f"el lactato final {final} está FUERA de la envolvente aprobada [{baja}; {alta}]"


def test_c3_con_la_severidad_de_llegada_candidata_el_lactato_BAJA_mientras_el_paciente_empeora():
    """El defecto ESTRUCTURAL, medido: el aclaramiento no sabe si el paciente puede aclarar. Es exactamente la
    conducta que `FD-LAC-06` prohíbe desde fuera del núcleo, y hoy nada dentro del núcleo la impide."""
    anclas, perfil, sangrado = _llegada_candidata()
    trayectoria = integration.run(anclas, sangrado, 60, perfil)
    primera = x8.read(trayectoria.states[0], anclas, perfil)
    ultima = x8.read(trayectoria.states[-1], anclas, perfil)
    assert ultima.delivery_index < primera.delivery_index, "la entrega empeora"
    assert ultima.effective_deficit > primera.effective_deficit, "el déficit empeora"
    assert ultima.accumulated_debt > primera.accumulated_debt, "la deuda crece"
    assert ultima.lactate < primera.lactate, "y el lactato MEJORA: eso es el defecto"
    assert ultima.lactate_clearance > ultima.lactate_production, \
        "porque el término de aclaramiento supera al de producción, que es la cuenta que lo explica"


def test_c4_la_regla_candidata_corrige_el_signo_sin_inventar_ninguna_magnitud():
    """Qué haría la regla, si una persona docente la declarara. No se declara aquí: se MIDE que el signo se corrige."""
    anclas, perfil, sangrado = _llegada_candidata()
    trayectoria = integration.run(anclas, sangrado, 60, perfil)
    lactato, con_regla = anclas.lactate, anclas.lactate
    for estado in trayectoria.states[1:]:
        terminos = x8.lactate_terms(estado, perfil)
        lectura = x8.read(estado, anclas, perfil)
        factor = x8.clearance_factor(lectura.effective_deficit, x8.ADEQUACY_GATES_CLEARANCE)
        con_regla = con_regla + terminos.production - terminos.clearance * factor
        lactato = terminos.after
    assert lactato < anclas.lactate, "sin la regla el lactato baja"
    assert con_regla > anclas.lactate, "con la regla el lactato sube, que es lo que FD-LAC-06 exige"
    assert factor == 0.0, "y el factor es binario: 0 ó 1, ninguna magnitud nueva"


# -- D. la segunda decisión delegada: qué cantidad de llegada está identificada -----------------------------------
def test_d1_la_demanda_metabolica_de_llegada_esta_IDENTIFICADA_en_el_valor_neutro():
    """Y 1,6 queda REFUTADA. La banda de la propia familia es degenerada en los dos casos, fundada en hechos citados
    del repositorio: afebril, despierto y orientado, dolor 2/10 por omisión de la familia, leucocitos sin sepsis
    declarada. Que una sonda de 1,6 diera más respuesta del lactato no es una razón para adoptarla: el mandato lo
    prohíbe expresamente y la medición dice por qué —1,6 exigiría un modificador que ningún caso declara—.
    """
    for case_id in ("gi_bleed_57m", "gi_bleed_72f"):
        banda = gr.demand_band(case_id)
        assert banda.lower == banda.midpoint == banda.upper == 1.0, (case_id, banda)
    assert x8.IDENTIFIED_AT_ARRIVAL == ("metabolic_demand_baseline",)
    from clinical_core.state import CASE_PARAMETERS
    assert CASE_PARAMETERS["metabolic_demand_baseline"] == 1.0, "y el valor identificado ES el neutro del núcleo"
    assert gr.canonical_anchors("gi_bleed_57m").metabolic_demand_baseline == 1.0


def test_d2_las_otras_tres_siguen_sin_identificar_con_su_region_y_sus_testigos():
    """Lo que el mandato pide conservar: la incertidumbre de lo no identificado, con región y testigos transparentes
    y NINGUNO elegido."""
    sin_identificar = x8.arrival_inputs_not_identified()
    assert set(sin_identificar) == {"arrival_delivery_ratio", "arrival_oxygen_debt", "arrival_lactate_excess"}
    for nombre in sin_identificar:
        fila = x8.ARRIVAL_INPUTS[nombre]
        assert fila["identified"] is False and fila["chosen"] is None
        assert fila["testigos"] and len(fila["testigos"]) == 3, f"{nombre}: tres testigos, ninguno elegido"
        banda = gr.case_bands("gi_bleed_57m")[nombre] if nombre in gr.case_bands("gi_bleed_57m") else None
        if banda is not None:
            assert banda.lower != banda.upper, f"{nombre}: una región, no un punto"


def test_d3_el_nucleo_rechaza_una_severidad_de_llegada_que_no_nombra_su_fuente():
    """La barrera que ya existe, comprobada: el núcleo no acepta una cantidad de llegada no neutra sin procedencia."""
    from clinical_core.state import CoreInvariantError
    anclas = gr.canonical_anchors("gi_bleed_57m")
    assert dict(anclas.declared) == {}
    # El rechazo ocurre al CONSTRUIR las anclas, que es antes y mejor que al correr: por eso el `raises` las envuelve.
    with pytest.raises(CoreInvariantError, match="names no source"):
        dataclasses.replace(anclas, arrival_oxygen_debt=0.5)
    # Y declarándola como sonda sintética, que es lo que el mandato autoriza, SÍ se acepta.
    declarada = dataclasses.replace(anclas, arrival_oxygen_debt=0.5,
                                    declared={**dict(anclas.declared), "arrival_oxygen_debt": "synthetic_probe"})
    assert integration.run(declarada, (), 1, CoreProfile()).states[0].D == 0.5


def test_d4_la_reserva_de_extraccion_no_es_identificable_y_se_declara_asi():
    """La quinta cantidad, y por qué no está en la región: se CANCELA con la razón de entrega de llegada re-anclada,
    así que la medición no puede distinguirlas. Declararlo es más honesto que darle una banda que aparente precisión.
    """
    fila = x8.ARRIVAL_INPUTS["oxygen_extraction_reserve"]
    assert fila["identified"] is False and fila["chosen"] is None and fila["identifiable"] is False
    assert "cancela" in fila["why"].lower()
    assert x8.NOT_IDENTIFIABLE_AT_ARRIVAL == ("oxygen_extraction_reserve",)
    assert "oxygen_extraction_reserve" not in x8.REGION_AT_ARRIVAL, \
        "no identificable NO es lo mismo que no identificada: no se le ofrece una región"
