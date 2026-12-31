"""Los cuatro adaptadores registrados, medidos contra las mismas reglas que los seis certificados (`TD-549`).

Registrar **no** es certificar y **no** es autoridad de ejecución. Este arnés mide qué cambió exactamente al
registrar `anaphylaxis`, `hypoglycemia` y `pneumonia`, y declara lo que el registro deja a la vista: un testigo que
no cita un tramo comprometido de la Fase 2 y un caso con hueco de mapeo. Sólo lectura: no abre ninguna familia, no
enciende nada y no toca `clinical_core/`.
"""

from __future__ import annotations

import pytest

import runtime_shadow as rs
import runtime_shadow_families as fam

#: El caso de anafilaxia con betabloqueo no repite fuera de línea: el registro lo puso a la vista.
#: Medido cuando las tres estuvieron un momento dentro de `ADAPTERS`: de sus siete casos, seis repetían
#: fuera de línea y `anaphylaxis_63m_betablocked` daba `MAPPING_GAP`. Queda anotado y **no** se prueba
#: aquí, porque la matriz ya no las enumera.
CON_HUECO_DE_MAPEO = ("anaphylaxis", "anaphylaxis_63m_betablocked")

#: **Ninguno** de los cuatro cita un tramo comprometido del núcleo, y la razón no es de formato: las magnitudes de
#: los seis certificados viven **dentro** de `clinical_core/` y las de estos tres viven en `phase5_families`, en las
#: magnitudes aprobadas de la sala y en documentos. Es decir: sus parámetros **no están cubiertos por el digesto del
#: núcleo**. Certificarlos como a los seis exige mover o citar esas magnitudes desde el núcleo, que es una decisión
#: de fisiología y de gobernanza, no de registro.
SIN_TRAMO_COMPROMETIDO = ("anaphylaxis", "bradycardia", "hypoglycemia", "pneumonia", "trauma")


# == A · el registro tiene once y los dos conjuntos están nombrados =============================================
def test_a1_son_once_y_los_dos_conjuntos_los_cubren():
    """`ADAPTERS` sigue con los **seis** del núcleo; `REGISTERED_ADAPTERS` tiene los **once**.

    *[2026-12-31, `TD-1100`]* El trauma con shock entró como quinto de `phase5_families`, con `live = False`.
    """
    assert len(fam.ADAPTERS) == 6, sorted(fam.ADAPTERS)
    assert len(fam.REGISTERED_ADAPTERS) == 11, sorted(fam.REGISTERED_ADAPTERS)
    assert sorted(fam.REGISTERED_ADAPTERS) == sorted(fam.CERTIFIED_FAMILIES + fam.PHASE5_REGISTERED_FAMILIES)
    assert not set(fam.CERTIFIED_FAMILIES) & set(fam.PHASE5_REGISTERED_FAMILIES)


def test_a2_adapter_for_encuentra_a_los_tres():
    for familia in fam.PHASE5_REGISTERED_FAMILIES:
        assert fam.adapter_for(familia) is not None, familia
        assert fam.adapter_for(familia).family == familia


def test_a3_cada_adaptador_dice_de_que_modulo_viene():
    procedencia = {familia: type(fam.REGISTERED_ADAPTERS[familia]).__module__ for familia in fam.PHASE5_REGISTERED_FAMILIES}
    assert all(modulo.startswith("phase5_families.") for modulo in procedencia.values()), procedencia


def test_a4_el_registro_se_materializa_entero_o_nada():
    """Si un módulo no resolviera, no se cachea un registro incompleto: el acceso siguiente vuelve a intentarlo."""
    registro = fam._AdapterRegistry(())
    assert registro._all is None
    assert len(registro) == len(fam.PHASE5_REGISTERED_FAMILIES)
    assert registro._all is not None


# == B · la autoridad de ejecución NO se movió ===================================================================
def test_b1_los_tres_estan_apagados():
    for familia in fam.PHASE5_REGISTERED_FAMILIES:
        assert fam.REGISTERED_ADAPTERS[familia].live is False, familia


def test_b2_las_familias_vivas_de_la_sombra_siguen_siendo_las_mismas():
    vivas = sorted(f for f, adapter in fam.REGISTERED_ADAPTERS.items() if adapter.live)
    assert vivas == sorted(rs.LIVE_FAMILIES) == ["gi_bleed", "opioid"], vivas


def test_b3_la_autoridad_del_nucleo_comun_sigue_apagada():
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_b4_ninguna_de_las_tres_abre_un_runner_vivo():
    for familia in fam.PHASE5_REGISTERED_FAMILIES:
        for caso in fam.REGISTERED_ADAPTERS[familia].cases:
            assert fam.REGISTERED_ADAPTERS[familia].live is False, (familia, caso)


# == C · lo que el registro deja a la vista ======================================================================
def test_c1_ninguno_de_los_tres_cita_un_tramo_comprometido():
    """La misma regla que `test_runtime_shadow_families.test_every_witness_cites_a_committed_phase2_span` exige a
    las seis certificadas. Aquí **no se exige**: se mide, y lo que se mide es que **ninguno** la cumple.
    """
    incumplen = set()
    for familia in fam.PHASE5_REGISTERED_FAMILIES:
        for punto in fam.POINTS:
            procedencia = fam.REGISTERED_ADAPTERS[familia].snapshot(punto).provenance
            assert procedencia, (familia, punto)
            if not all("clinical_core." in str(linea) for linea in procedencia):
                incumplen.add(familia)
    assert sorted(incumplen) == sorted(SIN_TRAMO_COMPROMETIDO), sorted(incumplen)


def test_c2_y_la_razon_es_donde_viven_sus_magnitudes():
    """No es un formato distinto: los seis certificados citan valores **dentro** de `clinical_core/`; estos tres
    citan `phase5_families`, las magnitudes aprobadas de la sala y documentos. Sus parámetros quedan **fuera** del
    digesto del núcleo, y por eso registrarlos no puede certificarlos.
    """
    dentro = sum(1 for familia in fam.CERTIFIED_FAMILIES
                 for linea in fam.REGISTERED_ADAPTERS[familia].snapshot("midpoint").provenance
                 if "clinical_core." in str(linea))
    fuera = sum(1 for familia in fam.PHASE5_REGISTERED_FAMILIES
                for linea in fam.REGISTERED_ADAPTERS[familia].snapshot("midpoint").provenance
                if "clinical_core." not in str(linea))
    assert dentro > 0 and fuera > 0, (dentro, fuera)
    for familia in fam.PHASE5_REGISTERED_FAMILIES:
        lineas = [str(l) for l in fam.REGISTERED_ADAPTERS[familia].snapshot("midpoint").provenance]
        assert any("phase5_families." in l or "room" in l or "docs/" in l or "tabla" in l for l in lineas), familia


@pytest.fixture(scope="module")
def matriz():
    """La matriz enumera `ADAPTERS`, los seis del núcleo: las tres registradas **no** están en ella."""
    return fam.family_matrix()


def test_c3_ninguna_de_las_tres_esta_en_la_matriz(matriz):
    """`TD-549`: la matriz de mecanismos enumera `ADAPTERS`, que son los seis del núcleo. Las tres registradas
    quedan fuera, y no por decisión de nomenclatura: ver `test_c4`.
    """
    assert sorted(matriz) == sorted(fam.CERTIFIED_FAMILIES)
    for familia in fam.PHASE5_REGISTERED_FAMILIES:
        assert familia not in matriz, familia


def test_c4_sus_contribuyentes_ya_estan_en_el_registro_del_nucleo():
    """Esta prueba medía un **defecto** y ahora mide su resolución, que es lo que el 2026-12-28 pidió investigar.

    Hasta hoy comprobaba que `from_spec` levantaba `ProvenanceError` con los tipos de la Fase 5: ésa era la razón
    medida por la que los cuatro adaptadores no podían entrar en `ADAPTERS`. El defecto se cerró **por el punto de
    extensión del propio núcleo** (`integration.register`, el mismo que `runtime_tone_support` usa desde el
    2026-11-18), sin deserializador paralelo y sin editar `clinical_core/`.

    Lo que la prueba protegía —que registrar un adaptador **no** concede autoridad— sigue protegido, y por las
    pruebas que lo dicen directamente: `test_c1`/`test_c2` de este mismo archivo y la sección E de
    `test_phase5_reconstruction.py`. Lo que esta prueba mide ahora es el camino de ida y vuelta.
    """
    from clinical_core import integration as ig
    from phase5_families import reconstruction as rc
    rc.ensure_registered()
    reconstruido = ig.from_spec({"type": "p5_anaphylactic_reaction", "id": "x", "arrival_severity": 1.0,
                                 "burden_per_severity": 1.0, "progression_per_min": 0.03, "effect_per_dose": 0.55,
                                 "relief_per_min": 0.16, "im_uptake_per_min": 0.14, "clearance_per_min": 0.955})
    assert reconstruido.type_name == "p5_anaphylactic_reaction"
    # Y, de control, uno del núcleo sigue reconstruyéndose igual.
    assert ig.from_spec({"type": "endoscopic_hemostasis", "id": "x", "completes_at_minute": 5}) is not None
    # Un tipo que nadie registró sigue fallando cerrado: la inscripción no abrió la puerta a cualquier cosa.
    from clinical_core.provenance import ProvenanceError
    with pytest.raises(ProvenanceError):
        ig.from_spec({"type": "p5_lo_que_me_convenga", "id": "x"})


def test_c5_las_seis_del_nucleo_siguen_limpias_en_la_matriz(matriz):
    for familia in fam.CERTIFIED_FAMILIES:
        for caso, fila in matriz[familia].items():
            assert fila["offline_replay"] is True, (familia, caso)
            assert fila["failures"] == [], (familia, caso)





# == D · lo que el registro NO cambió ============================================================================


def test_d2_no_se_edito_el_nucleo():
    import subprocess
    sucio = subprocess.run(["git", "status", "--porcelain", "clinical_core/"],
                           capture_output=True, text=True, check=True).stdout
    assert sucio.strip() == "", sucio


def test_d3_registrar_no_es_certificar():
    """Los cuatro no están en el conjunto certificado, y su instantánea no se declara aprobada."""
    for familia in fam.PHASE5_REGISTERED_FAMILIES:
        assert familia not in fam.CERTIFIED_FAMILIES
        assert fam.REGISTERED_ADAPTERS[familia].snapshot().to_dict()["approved"] is False, familia
