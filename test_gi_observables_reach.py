"""Los observables de GI que faltan: **cuáles son alcanzables hoy y cuáles no**, medido por familia.

QUÉ PIDE EL MANDATO. Llegar a 17/17 «cuando sus mecanismos lo permitan, **sin forzar artificialmente estas cifras**»,
y distinguir siempre cuatro clases: lo que el núcleo gobierna **entero**, el número del núcleo con **etiqueta
heredada**, lo que **sigue dependiendo** del motor heredado y lo que **no está representado**.

QUÉ AÑADE ESTE ARNÉS, Y QUÉ NO. Es **sólo lectura**. No elige ninguna magnitud, no declara ningún parámetro, no
toca `clinical_core/`, el lector, las concesiones ni ningún registro sellado, y no mueve una sola cifra del
laboratorio. Lo que añade es la medición que faltaba para que las dos decisiones abiertas dejen de ser «tres
ganancias sin declarar» y «cuatro cosas que faltan» y pasen a tener **tamaño**:

  * **el gas (pH, PaCO2, bicarbonato)**: el núcleo lo calcula entero y lo **rechaza** para este perfil. Medido sobre
    los once adaptadores registrados: diez declaran la terna de P2K-2 con **exactamente los mismos tres números**, y
    `gi_bleed` es el **único** que los deja en `None`. Y el candidato que el propio núcleo validó para los dos casos
    de GI es **bit a bit** esa misma terna. De modo que la región de `GI-D3` **no es una región**: es un punto, y es
    un punto que ya corre en diez familias. Declararlo sigue siendo una **decisión docente**, porque el mismo número
    en otra familia sigue siendo una elección para ésta, pero ya no hay ninguna magnitud que inventar;
  * **el trabajo respiratorio**: el canal común existe (`aux.respiratory_distress`) y está medido que, en 60 minutos
    sin tratar, vale **idénticamente 0,0 en 23 de los 25 casos** que corren, y sólo se mueve en **neumonía** (0,5),
    que es además la **única** familia que declara un lector (`distress_to_respiratory_drive_gain` 1,5). El segundo
    lector (`distress_to_sympathetic_gain`) no lo declara **ninguna**. Así que el hueco no es de esta familia: es de
    todas, y el sitio donde el mecanismo primero existe tiene nombre.

Ninguna de las dos mediciones cierra nada por sí sola, y por eso aquí no se cierra nada. Dicen **qué falta y dónde**.
"""
from __future__ import annotations

import collections
import pathlib

import pytest

import runtime_shadow_families as fam
from candidate_lab import bedside
from clinical_core import derived as dv, integration

ROOT = pathlib.Path(__file__).resolve().parent
#: La terna de P2K-2 que el núcleo exige junta o no exige nada.
ACID_TRIPLET = ("deficit_to_acid_gain", "acid_clearance_tau_min", "acid_to_drive_gain")
#: Los dos lectores del canal de distrés. El segundo no lo declara ninguna familia.
DISTRESS_READERS = ("distress_to_respiratory_drive_gain", "distress_to_sympathetic_gain")
#: Los dos casos de la familia cuyo laboratorio se mide.
GI_CASES = ("gi_bleed_57m", "gi_bleed_72f")
#: Cuántos minutos corre el sondeo sin tratar. Sesenta es el horizonte que las familias ya usan.
MINUTES = 60


def _profiles() -> dict:
    return {family: adapter.profile(fam.COMMITTED) for family, adapter in fam.REGISTERED_ADAPTERS.items()}


def acid_triplet_by_family() -> dict:
    """Qué terna declara el perfil comprometido de cada familia. Agrupada por valor, para que se vea el reparto."""
    grouped = collections.defaultdict(list)
    for family, profile in _profiles().items():
        grouped[tuple(getattr(profile, key, "MISSING") for key in ACID_TRIPLET)].append(family)
    return {values: tuple(sorted(families)) for values, families in grouped.items()}


def gas_readability() -> dict:
    """Para cada caso de cada adaptador registrado: si el gas se **lee** en el arribo, o qué lo rechaza."""
    out = {}
    for family, adapter in sorted(fam.REGISTERED_ADAPTERS.items()):
        for case in adapter.cases:
            try:
                anchors, profile = adapter.anchors(case, fam.COMMITTED), adapter.profile(fam.COMMITTED)
            except Exception as error:
                out[case] = f"ARRIVAL:{type(error).__name__}"
                continue
            try:
                dv.respiration(dv.arrival_state(anchors, profile), anchors, profile)
                out[case] = "READ"
            except Exception as error:
                out[case] = type(error).__name__
    return out


def distress_over_a_course() -> dict:
    """El máximo del canal de distrés en `MINUTES` minutos **sin tratar**, por caso, y el rechazo si lo hay."""
    out = {}
    for family, adapter in sorted(fam.REGISTERED_ADAPTERS.items()):
        for case in adapter.cases:
            try:
                anchors, profile = adapter.anchors(case, fam.COMMITTED), adapter.profile(fam.COMMITTED)
                run = integration.run(anchors, adapter.writers(case, fam.COMMITTED), MINUTES, profile)
            except Exception as error:
                out[case] = {"refused": type(error).__name__}
                continue
            values = [float(getattr(getattr(state, "aux", None), "respiratory_distress", 0.0) or 0.0)
                      for state in run.states]
            out[case] = {"max": max(values), "minutes": len(values)}
    return out


def measured() -> dict:
    """Todo junto, para un informe. Cada cifra sale de una llamada."""
    triplet, gas, distress = acid_triplet_by_family(), gas_readability(), distress_over_a_course()
    declared = {values: families for values, families in triplet.items() if values[0] is not None}
    readers = {family: tuple(getattr(profile, key, "MISSING") for key in DISTRESS_READERS)
               for family, profile in _profiles().items()}
    return {
        "lab_fields": len(bedside.FIELDS),
        "governed_entirely_by_the_core": len(bedside.SUSTAINED),
        "core_number_with_a_legacy_label": sum(
            1 for field in bedside.FIELDS
            if field.provenance == bedside.FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE),
        "refused_for_this_profile": sum(1 for field in bedside.FIELDS
                                        if field.provenance == bedside.REFUSED_FOR_THIS_PROFILE),
        "another_quantity": sum(1 for field in bedside.FIELDS if field.provenance == bedside.ANOTHER_QUANTITY),
        "not_produced": sum(1 for field in bedside.FIELDS if field.provenance == bedside.NOT_PRODUCED),
        "families_that_declare_the_acid_triplet": sum(len(f) for f in declared.values()),
        "distinct_values_of_the_declared_triplet": len(declared),
        "families_that_leave_it_unset": triplet.get((None, None, None), ()),
        "gas_read": tuple(sorted(case for case, verdict in gas.items() if verdict == "READ")),
        "gas_refused": {case: verdict for case, verdict in sorted(gas.items()) if verdict != "READ"},
        "distress_moves_in": tuple(sorted(case for case, row in distress.items() if row.get("max", 0.0) > 0.0)),
        "distress_identically_zero_in": tuple(sorted(case for case, row in distress.items()
                                                     if row.get("max", None) == 0.0)),
        "families_that_declare_a_distress_reader": tuple(sorted(
            family for family, values in readers.items() if any(v not in (None, "MISSING") for v in values))),
        "families_that_declare_the_second_reader": tuple(sorted(
            family for family, values in readers.items() if values[1] not in (None, "MISSING"))),
    }


# == A · el reparto de la terna del gas: diez familias contra una ===================================================

def test_a1_diez_familias_declaran_la_misma_terna_y_gi_es_la_unica_que_no():
    grouped = acid_triplet_by_family()
    declared = {values: families for values, families in grouped.items() if values[0] is not None}
    assert len(declared) == 1, declared                     # un solo valor, no un abanico
    (values, families), = declared.items()
    assert len(families) == 10, families
    assert grouped[(None, None, None)] == ("gi_bleed",), grouped[(None, None, None)]
    assert values == (0.16166666666666665, 120.0, 2.0), values


def test_a2_el_candidato_que_el_nucleo_validó_para_gi_es_bit_a_bit_esa_misma_terna():
    """Lo que vuelve a `GI-D3` un punto y no una región. El candidato **no se escribe aquí**: se lee del núcleo."""
    candidate = fam.acid_base_candidate()
    (values, _), = ((v, f) for v, f in acid_triplet_by_family().items() if v[0] is not None)
    assert tuple(candidate[key] for key in ACID_TRIPLET) == values, candidate
    # y el testigo sigue diciendo, dentro del propio dato, que no es el gas del paciente
    assert "NOT the patient's gas" in candidate["is_not"]


def test_a3_el_gas_se_lee_en_todas_menos_en_los_dos_casos_de_gi():
    """La prueba de que el rechazo es **del perfil de esta familia** y no del núcleo."""
    gas = gas_readability()
    refused = {case: verdict for case, verdict in gas.items() if verdict != "READ"}
    invariant = tuple(sorted(case for case, verdict in refused.items() if verdict == "CoreInvariantError"))
    assert invariant == tuple(sorted(GI_CASES)), refused
    assert len(tuple(case for case, verdict in gas.items() if verdict == "READ")) == 25, gas
    # el tercer rechazo es de otra causa y no se promedia con éstos
    assert refused["anaphylaxis_63m_betablocked"].startswith("ARRIVAL:"), refused


def test_a4_declararla_moveria_tres_campos_y_ninguno_mas():
    """El tamaño exacto de `GI-D3` sobre el panel, sin declarar nada: tres campos, los tres del gas."""
    gas_fields = tuple(field.key for field in bedside.FIELDS
                       if field.provenance == bedside.REFUSED_FOR_THIS_PROFILE)
    assert gas_fields == ("ph", "pco2_mm_hg", "bicarbonate_mmol_l"), gas_fields
    now = measured()
    assert (now["governed_entirely_by_the_core"], now["lab_fields"]) == (9, 17)
    # 9 + 3 del gas = 12 gobernados enteros; los otros cinco campos NO se mueven con esta decisión
    # *[P14-03, 2026-12-31: cuatro, no tres, y ninguno en «no producido». El trabajo respiratorio pasó a la clase de
    # la regla fijada al medirse que la carga de ESTA familia es su circulación --una cantidad del núcleo-- y no el
    # canal de distrés, que sigue vacío. El tamaño de `GI-D3` **no cambia**: sigue siendo tres campos y los tres del
    # gas, que es lo que esta prueba mide.]*
    assert now["core_number_with_a_legacy_label"] == 4
    assert now["another_quantity"] == 1 and now["not_produced"] == 0


# == B · el trabajo respiratorio: el hueco no es de esta familia ====================================================

def test_b1_el_canal_de_distres_es_identicamente_cero_salvo_en_neumonia():
    rows = distress_over_a_course()
    moves = tuple(sorted(case for case, row in rows.items() if row.get("max", 0.0) > 0.0))
    zero = tuple(sorted(case for case, row in rows.items() if row.get("max", None) == 0.0))
    assert moves == ("pneumonia_46f", "pneumonia_83m"), moves
    assert len(zero) == 23, zero
    assert all(case in zero for case in GI_CASES), zero
    assert {row["max"] for case, row in rows.items() if case in moves} == {0.5}


def test_b2_una_sola_familia_declara_un_lector_y_el_segundo_no_lo_declara_ninguna():
    now = measured()
    assert now["families_that_declare_a_distress_reader"] == ("pneumonia",)
    assert now["families_that_declare_the_second_reader"] == ()
    assert getattr(fam.REGISTERED_ADAPTERS["pneumonia"].profile(fam.COMMITTED),
                   "distress_to_respiratory_drive_gain") == 1.5


def test_b3_escritor_y_lector_coinciden_en_la_misma_familia_y_en_una_sola():
    """La medición que dice **dónde** empezaría el mecanismo, que no es donde está el campo que falta."""
    rows = distress_over_a_course()
    writes = {case.split("_")[0] for case, row in rows.items() if row.get("max", 0.0) > 0.0}
    assert writes == {"pneumonia"}
    now = measured()
    assert set(now["families_that_declare_a_distress_reader"]) == writes
    # y aun coincidiendo, el núcleo no declara ninguna regla distrés -> esfuerzo visible: por ESTA vía el campo
    # sigue sin ser alcanzable ni siquiera ahí, y esta prueba no la inventa.
    # *[P14-03, 2026-12-31: el campo SÍ se alcanzó, y **no por esta vía**: la carga respiratoria de la hemorragia
    # digestiva es su circulación, que el núcleo calcula, y no su distrés, que sigue en 0,0 en estos 23 casos. Lo que
    # esta prueba mide --dónde empezaría el mecanismo del canal de distrés-- no cambia, y el campo conserva el texto
    # de los cuatro mecanismos que a ese canal le faltan.]*
    field = bedside.BY_KEY["work_of_breathing"]
    assert field.provenance == bedside.FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE
    assert "no WOB mapping exists" in str(field.missing) or "NO RULE" in str(field.missing)
    assert "no WOB mapping exists" in (ROOT / "clinical_core" / "respiratory_distress.py").read_text(
        encoding="utf-8")


# == C · lo que este arnés NO hace ==================================================================================

def test_c1_no_mueve_ninguna_cifra_del_laboratorio():
    """Las cinco clases del panel son exactamente las que ya estaban: medir no es declarar."""
    counts = collections.Counter(field.provenance for field in bedside.FIELDS)
    assert counts[bedside.FROM_THE_CORE] == 9
    # *[P14-03, 2026-12-31: cuatro por la regla fijada y cero sin producir, por lo que mide
    # `test_gi_work_of_breathing.py`. Lo que esta prueba protege --que ESTE arnés no mueva ninguna cifra-- se conserva
    # entero: la partición se comprueba igual, sólo que contra la que el laboratorio declara hoy.]*
    assert counts[bedside.FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE] == 4
    assert counts[bedside.REFUSED_FOR_THIS_PROFILE] == 3
    assert counts[bedside.ANOTHER_QUANTITY] == 1
    assert counts[bedside.NOT_PRODUCED] == 0
    assert sum(counts.values()) == 17


def test_c2_no_declara_la_terna_en_ningun_perfil_de_gi():
    """Después de todo lo que este módulo mide, el perfil de la familia sigue sin declararla."""
    profile = fam.REGISTERED_ADAPTERS["gi_bleed"].profile(fam.COMMITTED)
    assert all(getattr(profile, key, "MISSING") is None for key in ACID_TRIPLET)
    assert dv.acid_base_active(profile) is False


def test_c3_no_amplia_ninguna_autoridad():
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
