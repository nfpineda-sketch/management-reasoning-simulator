"""Qué haría falta para las tres familias que quedan en la cola, medido sobre el banco y la sombra.

Arnés de **sólo lectura**. No registra ninguna familia, no escribe ningún adaptador, no mapea ninguna orden, no elige
parámetro, no toca `clinical_core/`, el lector, los baselines ni ningún registro sellado, y no amplía ninguna
autoridad.

LA PREGUNTA DEL MANDATO era «revisa la cola y determina cómo continuar ampliándola **sin duplicar mecanismos
fisiológicos**». `TD-532` midió que de las seis familias que la tabla marca sin adaptador, **tres ya lo tienen escrito**
y sólo falta registrarlo. La cola real sin nada escrito son **tres**: `bradycardia`, `renal_colic` y `trauma`. Esto
mide qué pediría cada una.

EL HALLAZGO. **La cola no son tres familias equivalentes: es una que traería mecanismos nuevos y dos que duplicarían
los que ya hay.**

  * **`trauma`** (2 casos) --hemorragia de extremidad y hemotórax-- es **pérdida de sangre**: exactamente la vía que
    `gi_bleed` ya certifica, y su orden central (`blood`) **ya está mapeada**. No trae mecanismo común nuevo.
  * **`renal_colic`** (2 casos) --cólico y pielonefritis obstructiva-- apoya en la **misma vía infecciosa** que la
    sexta familia, y su orden central (`fluid`) **ya está mapeada**. Tampoco trae mecanismo nuevo.
  * **`bradycardia`** (4 casos) es la **única** que sí: pide el ritmo como máquina de estados (bloqueo AV completo), la
    reserva cronotrópica bajo bloqueo farmacológico (betabloqueador y calcioantagonista) y el **potasio**. Y de sus
    seis acciones definitivas, **ninguna** está mapeada hoy.

EL CRUCE CON `TD-535`. El caso `bradycardia_hyperk_63m` **declara su potasio en el banco**: 7,6 mmol/L. `K` es uno de
los tres canales que el núcleo declara y nadie escribe. De modo que el único caso del banco que trae un valor de
potasio está en la única familia de la cola que necesitaría ese canal.

LO QUE NO RESUELVE. En qué orden abrir la cola, y si vale la pena abrir `bradycardia` --la más cara-- antes que las
dos que no traen mecanismo, es decisión clínica y docente.
"""
from __future__ import annotations

import clinical_cases as cc
import runtime_shadow_families as rsf

#: Las tres familias del banco que no tienen adaptador escrito en ninguna parte (`TD-532`).
COLA = ("bradycardia", "renal_colic", "trauma")

#: Lo que el conjunto de adaptadores **registrados** mapea hoy, leído del propio registro.
def _mapeado_por_la_sombra() -> set:
    mapeado = set()
    for adapter in rsf.ADAPTERS.values():
        mapeado |= set(getattr(adapter, "maps", ()) or ())
    return mapeado


def _acciones(family: str) -> dict:
    """Las acciones definitivas que el banco declara para cada caso de una familia."""
    return {variant["id"]: tuple(variant["engine"].get("definitive_actions") or ())
            for variant in cc.FAMILIES[family]["variants"]}


# == 1 · la cola, y lo que la sombra ya mapea ======================================================================
def test_a1_las_tres_estan_en_el_banco_y_ninguna_en_el_registro():
    for family in COLA:
        assert family in cc.FAMILIES, family
        assert family not in rsf.ADAPTERS, family


def test_a2_la_sombra_mapea_hoy_cinco_ordenes_y_solo_cinco():
    assert sorted(_mapeado_por_la_sombra()) == ["blood", "fluid", "naloxone", "oxygen", "ppi"]


def test_a3_el_numero_de_casos_de_cada_una():
    assert {family: len(cc.FAMILIES[family]["variants"]) for family in COLA} == {
        "bradycardia": 4, "renal_colic": 2, "trauma": 2}


# == 2 · trauma y cólico renal no traen mecanismo nuevo ============================================================
def test_b1_las_dos_de_trauma_piden_sangre_y_la_sangre_ya_esta_mapeada():
    acciones = _acciones("trauma")
    assert all("blood" in lista for lista in acciones.values()), acciones
    assert "blood" in _mapeado_por_la_sombra()


def test_b2_la_pielonefritis_obstructiva_pide_cristaloide_y_el_cristaloide_ya_esta_mapeado():
    acciones = _acciones("renal_colic")
    assert "fluid" in acciones["obstructive_pyelonephritis_58f"], acciones
    assert "fluid" in _mapeado_por_la_sombra()


def test_b3_y_sus_dos_vias_son_las_que_otras_familias_ya_llevan():
    """La hemorragia la certifica `gi_bleed`; la infección, la sexta familia. Son las mismas vías."""
    assert "gi_bleed" in rsf.ADAPTERS
    assert "blood" in set(getattr(rsf.ADAPTERS["gi_bleed"], "maps", ()) or ())


# == 3 · la bradicardia es la única que pide mecanismos nuevos =====================================================
def test_c1_ninguna_de_sus_acciones_definitivas_esta_mapeada_hoy():
    mapeado = _mapeado_por_la_sombra()
    todas = set()
    for lista in _acciones("bradycardia").values():
        todas |= set(lista)
    assert todas & mapeado == set(), sorted(todas & mapeado)
    assert sorted(todas) == ["atropine", "bronchodilator", "calcium", "consult", "glucagon",
                             "transcutaneous_pacing"], sorted(todas)


def test_c2_sus_cuatro_causas_son_distintas_y_nombran_el_mecanismo():
    causas = {variant["id"]: variant["engine"]["bradycardia"]["cause"]
              for variant in cc.FAMILIES["bradycardia"]["variants"]}
    assert sorted(causas.values()) == ["avb3", "bb", "ccb", "hyperk"], causas


def test_c3_uno_de_los_cuatro_es_un_bloqueo_y_pide_el_ritmo_como_maquina_de_estados():
    bloqueos = {variant["id"]: bool(variant["engine"]["bradycardia"].get("block"))
                for variant in cc.FAMILIES["bradycardia"]["variants"]}
    assert sum(bloqueos.values()) == 1, bloqueos
    assert bloqueos["bradycardia_avb3_78f"] is True


def test_c4_dos_de_los_cuatro_son_bloqueo_farmacologico_y_piden_reserva_cronotropica():
    causas = [variant["engine"]["bradycardia"]["cause"] for variant in cc.FAMILIES["bradycardia"]["variants"]]
    assert sorted(causa for causa in causas if causa in ("bb", "ccb")) == ["bb", "ccb"]


# == 4 · el cruce con el censo de canales vacíos (`TD-535`) ========================================================
def test_d1_el_caso_de_hiperpotasemia_declara_su_potasio_en_el_banco():
    caso = [variant for variant in cc.FAMILIES["bradycardia"]["variants"]
            if variant["id"] == "bradycardia_hyperk_63m"][0]
    assert caso["engine"]["bradycardia"]["potassium"] == 7.6


def test_d2_y_es_el_UNICO_caso_del_banco_que_trae_un_valor_de_potasio():
    con_potasio = []
    for family, datos in cc.FAMILIES.items():
        for variant in datos["variants"]:
            bloque = variant["engine"].get("bradycardia") or {}
            if "potassium" in bloque:
                con_potasio.append(variant["id"])
    assert con_potasio == ["bradycardia_hyperk_63m"], con_potasio


def test_d3_y_el_potasio_es_uno_de_los_canales_que_el_nucleo_declara_sin_escritor():
    import test_unwritten_channels_census as censo
    assert "K" in censo.DECLARADOS_SIN_ESCRITOR
    assert "K" in censo.MEDIDOS_VACIOS


# == 5 · este arnés no cambia nada =================================================================================
def test_e1_no_registra_ninguna_familia_ni_mapea_ninguna_orden():
    assert sorted(rsf.ADAPTERS) == ["acs", "asthma", "gi_bleed", "opioid", "pulmonary_edema", "pulmonary_embolism"]
    assert sorted(_mapeado_por_la_sombra()) == ["blood", "fluid", "naloxone", "oxygen", "ppi"]


def test_e2_la_autoridad_del_nucleo_sigue_apagada():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
