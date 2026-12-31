"""Enmienda 5 · los mecanismos cerebrales corriendo sobre la SOMBRA PUBLICADA de las seis familias migradas.

QUÉ PROTEGE. Que la omisión sea exactamente neutra sobre las diez corridas publicadas y no sólo por declaración; que
el lector de sustrato de la Enmienda 5 se alcance de verdad, minuto a minuto, y que su entrada esté medida y no
supuesta; que leer la sombra no la cambie; que todo lo que el módulo no representa falle cerrado; y que lo que de
verdad se mueve en esas corridas se diga con cifras, incluida la parte que no se mueve.

QUÉ NO PROTEGE. Ninguna magnitud elegida, ninguna regla adoptada, ninguna calibración, ninguna validación clínica,
ninguna autoridad. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`.

CÓMO SE CORRE DE VERDAD (la Enmienda 5 está ABIERTA y la compuerta rechaza el núcleo activo, que es su estado
declarado y no un defecto):

    MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5 python3 -m pytest -q -p no:cacheprovider \\
        -p test_core_certification_preview test_phase3_cerebral_shadow.py

Sin la vista previa el portón del linaje las salta, y eso es correcto.
"""
from __future__ import annotations

import ast
import dataclasses
from pathlib import Path

import pytest

import development_cerebral as dc
from clinical_core import cerebral_substrate as _substrate, derived as _derived
from clinical_core import encephalopathy as _enceph, systemic_consciousness as _sysc

# El módulo de lectura NO importa `clinical_core`: el aislamiento de la Fase 3 reserva ese derecho a la capa sombra
# declarada, y declararlo en la capa movería su digesto, que llevan los artefactos ya publicados (TD-194). Las cuatro
# piezas se las entrega este archivo de prueba, que sí puede importarlas, y sin ellas la lectura falla cerrado.
dc.use_core((_sysc, _enceph, _derived, _substrate))
import runtime_shadow_families as fam
import test_core_cerebral_oxygen as cerebral

from test_lineage_gate import lineage_gate  # noqa: F401  (PHASE2_AMENDMENT_5: el portón del linaje, evaluado en la corrida)

ROOT = Path(__file__).resolve().parent

#: El horizonte de aceptación de la capa publicada, que es el que su propia batería recorre. No es un umbral: es el
#: número de minutos que la corrida publicada avanza, y el resultado DEPENDE de él, así que se nombra y se mide aparte.
ACCEPTANCE_MINUTES = 30
#: El curso no tratado, extendido. Mismo adaptador, mismas anclas, mismo perfil y ninguna acción espejada: es la misma
#: corrida publicada avanzada más lejos, no un escenario nuevo.
EXTENDED_MINUTES = 120
#: El mismo curso no tratado, aún más lejos. Está aquí sólo para que «no se mueve» quede medido como propiedad del
#: horizonte y no se lea como propiedad del mecanismo: tres familias no lo mueven en NINGUNO de los tres.
DEEP_MINUTES = 240

#: Las llegadas comprometidas de los seis adaptadores registrados, resueltas del registro y no escritas a mano.
#:
#: *[2026-12-31, `TD-875`: eran **diez** y hoy son **quince**, y el censo no es lo único que se movió. Las dos causas,
#: medidas revirtiendo en memoria las dos mitades de `1e74fed4` (`TD-597`) y declaradas una por una donde cada cifra se
#: mueve: **(1)** el adaptador de ACS declara los **seis** pacientes del banco en vez de uno; **(2)** el arribo de esa
#: corrida era una **referencia fija de la Fase 2** --`arrival_delivery_ratio` 0,34 · `arrival_oxygen_debt` 20,0 ·
#: `oxygen_extraction_reserve` 2,5-- y hoy es el del paciente, que declara 1,0 · 0,0 · 2,5. La segunda **no** se
#: arregla restringiendo el censo, y es la que mueve las cifras que BAJAN aunque el censo crezca.]*
COMMITTED_CASES = tuple((adapter.family, case) for _, adapter in sorted(fam.ADAPTERS.items())
                        for case in adapter.cases)


def _run(family: str, case: str, minutes: int):
    """Una corrida publicada: se abre con el adaptador REGISTRADO, se avanza y se replica por la única primitiva.

    No se le pasa adaptador de desarrollo, ni testigo, ni estado: es exactamente lo que la capa publicada produce
    para esa familia y esa llegada en el punto comprometido.
    """
    runner = fam.ShadowPhysiologyRunner.open(family, case)
    assert runner is not None, (family, case)
    assert runner.advance(minutes), [vars(item) for item in runner.failures]
    trajectory, anchors, profile = fam._replay_trajectory(runner.replay_input().to_dict()["scenario"])
    return runner, trajectory, anchors, profile


_CACHE: dict = {}


def _runs(minutes: int) -> dict:
    if minutes not in _CACHE:
        _CACHE[minutes] = {case: _run(family, case, minutes) for family, case in COMMITTED_CASES}
    return _CACHE[minutes]


@pytest.fixture(scope="module")
def runs():
    return _runs(ACCEPTANCE_MINUTES)


@pytest.fixture(scope="module")
def extended():
    return _runs(EXTENDED_MINUTES)


@pytest.fixture(scope="module")
def deep():
    return _runs(DEEP_MINUTES)


def _availability(state, anchors, profile) -> float:
    return float(cerebral.cerebral_availability(state, anchors, profile)["cerebral_availability"])


def _diffusive(state, anchors, profile) -> float:
    return float(cerebral.diffusive_shortfall_end_capillary(state, anchors, profile)["diffusive_shortfall"])


# -- A. qué es, y qué no se eligió --------------------------------------------------------------------------------

def test_a1_nada_elegido_y_nada_aprobado():
    said = dc.statement()
    assert set(said["chosen"].values()) == {None}, said["chosen"]
    assert said["clinically_approved"] is False and said["edits_the_core"] is False
    assert said["writes_any_consciousness"] is False and said["read_by_any_screen"] is False
    assert said["moves_any_core_threshold"] is False
    # y el módulo del núcleo sigue diciendo de sí mismo que no está calibrado ni aprobado
    assert said["substrate_module"]["calibrated"] is False and said["substrate_module"]["approved"] is False
    assert said["substrate_module"]["default"] is None


def test_a2_la_capa_no_importa_la_ejecucion_ni_codigo_de_prueba():
    """Las dos coordenadas cerebrales y la primitiva de repetición son COSTURAS: las entrega el llamador.

    Se lee el árbol de sintaxis, no el texto. Si la capa importara la capa de ejecución o un módulo de prueba, la
    garantía de aislamiento que el repositorio ya comprueba por nombre de archivo dejaría de valer, y la lectura
    dejaría de ser una lectura.
    """
    tree = ast.parse((ROOT / "development_cerebral.py").read_text(encoding="utf-8"))
    names = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    names |= {str(node.module) for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
    assert not any(name.startswith("test_") for name in names), sorted(names)
    assert not any(name.split(".")[0].startswith(bad) for name in names
                   for bad in ("runtime_", "family_engine", "family_parser", "app", "pilot_acceptance")), sorted(names)
    # lo único que la capa importa del repositorio es el propio núcleo común
    assert {name.split(".")[0] for name in names} <= {"clinical_core", "dataclasses", "types", "typing", "__future__"}


def test_a3_los_tres_campos_estan_unset_en_los_diez_arribos_comprometidos(runs):
    """No se generaliza desde una familia: se mide adaptador por adaptador y llegada por llegada."""
    measured = {}
    for case, (_runner, _trajectory, _anchors, profile) in runs.items():
        said = dc.declared_fields(profile)
        measured[case] = (said["cerebral_glucose_mapping"], said["cerebral_glucose_gain"],
                          said["reversible_load_rule"], said["reader_active"])
    # ADAPTADO el 2026-12-31 (`TD-875`): 10 -> 15 llegadas, sólo por el censo de ACS. El total deja de ser un literal y
    # se **deriva** del registro de adaptadores, que es de donde ya salía la lista. Lo que esta prueba protege -- que
    # los tres campos estén `UNSET` y el lector apagado en TODAS las llegadas, adaptador por adaptador -- es idéntico y
    # ahora se comprueba en cinco más.
    assert len(measured) == len(COMMITTED_CASES) == 15, sorted(measured)      # antes 10
    assert set(measured.values()) == {(None, None, None, False)}, measured


# -- B. el contrato de omisión, medido sobre las diez corridas ------------------------------------------------------

def test_b1_con_los_tres_campos_unset_la_lectura_ES_la_del_nucleo_de_hoy(runs):
    """El control negativo central, por dos caminos construidos aparte.

    `series` pasa por el lector de sustrato y por `combine_reversible`; `core_delivery_series` llama a las piezas del
    núcleo directamente y no pasa por ninguno de los dos. Con los tres campos `UNSET` tienen que dar el MISMO número
    en cada minuto de cada una de las diez corridas: si no, el contrato de omisión está roto.
    """
    for case, (_runner, trajectory, anchors, profile) in runs.items():
        read = dc.series(trajectory.states, anchors, profile)
        core = dc.core_delivery_series(trajectory.states, anchors, profile)
        assert len(read) == len(core) == ACCEPTANCE_MINUTES + 1, case
        for mine, theirs in zip(read, core):
            assert mine["minute"] == theirs["minute"], case
            assert abs(mine["composed_signal"] - theirs["signal"]) < 1e-12, (case, mine["minute"])
            assert abs(mine["burden_after"] - theirs["burden_after"]) < 1e-12, (case, mine["minute"])
            assert mine["level"] == theirs["level"], (case, mine["minute"])


def test_b2_el_sustrato_aporta_exactamente_cero_en_cada_minuto_de_las_diez(runs):
    for case, (_runner, trajectory, anchors, profile) in runs.items():
        rows = dc.series(trajectory.states, anchors, profile)
        assert {row["parts"][dc.SUBSTRATE] for row in rows} == {0.0}, case
        assert {row["substrate"]["reader_active"] for row in rows} == {False}, case
        assert {row["reversible_load_rule"] for row in rows} == {None}, case


def test_b3_leer_la_sombra_no_la_cambia(runs):
    """Los digestos de la corrida son los mismos antes y después de leerla: la lectura es una lectura."""
    for case, (runner, trajectory, anchors, profile) in runs.items():
        before = [(item.minute, item.state_digest) for item in runner.results]
        dc.series(trajectory.states, anchors, profile, availability=_availability, diffusive=_diffusive)
        dc.shared_coordinate_sites(trajectory.states, anchors, profile, diffusive=_diffusive)
        assert [(item.minute, item.state_digest) for item in runner.results] == before, case
        assert runner.failures == [], case
        # y el perfil de la corrida sigue UNSET después de que la lectura lo haya recorrido entero
        assert dc.declared_fields(profile)["reader_active"] is False, case


def test_b4_lo_que_la_etapa_no_representa_falla_cerrado(runs):
    from clinical_core import cerebral_substrate as substrate
    _runner, trajectory, _anchors, profile = runs["gi_bleed_57m"]
    good = ((70.0, 0.0), (50.0, 0.5), (30.0, 1.0))
    for mapping, gain, rule in (
            (((30.0, 0.0), (50.0, 1.0)), 1.0, None),        # el mapeo sube en glucosa: no lee hacia abajo
            (((70.0, 0.5), (50.0, 0.2)), 1.0, None),        # una glucemia menor con menos carga: no es monótono
            (((70.0, 0.0), (50.0, 1.4)), 1.0, None),        # una carga fuera de [0, 1]
            (good, -1.0, None),                             # una ganancia negativa
            (good, 1.0, "WORST_OF_BOTH"),                   # una regla de OTRA decisión, que ésta no representa
            (good, 1.0, "AVERAGE"),                         # una regla que no existe
    ):
        with pytest.raises(substrate.SubstrateError):
            dc.with_candidate_reader(profile, mapping, gain, rule)
    # y un lector declarado sobre un portador SIN el canal no inventa una glucemia normal. El estado del núcleo no
    # puede quedarse sin ella —su propio invariante lo refuta, y eso se mide aquí—, así que la barrera de la capa se
    # ejercita sobre un portador cualquiera: dos barreras, cada una protege sola.
    from clinical_core.state import CoreInvariantError
    with pytest.raises(CoreInvariantError):
        dataclasses.replace(trajectory.states[5], glucose=None)

    class _SinCanal:
        R = trajectory.states[5].R

    declared = dc.with_candidate_reader(profile, good, 1.0, substrate.MAXIMUM)
    with pytest.raises(substrate.SubstrateError):
        dc.substrate_signal(_SinCanal(), declared)
    # ...mientras que sin lector el mismo portador se lee sin incidente: la omisión no exige el canal
    assert dc.substrate_signal(_SinCanal(), profile)["substrate_burden"] == 0.0
    # y un testigo de la Enmienda 2 que no existe también falla cerrado
    with pytest.raises(dc.NotPartOfThisReading):
        dc.minute_reading(trajectory.states[0], _anchors, profile, witness="MIDPOINT")


# -- C. lo que de verdad se mueve en las diez corridas publicadas ---------------------------------------------------

def test_c1_la_carga_de_entrega_no_se_mueve_en_ninguna_de_las_diez_en_el_horizonte_de_aceptacion(runs):
    """La medición, con su cifra: en el horizonte que la capa publicada recorre, la coordenada reversible vale CERO.

    No es «el mecanismo no existe»: la rampa corre los 31 minutos de las diez corridas y la coordenada relativa al
    arribo no baja lo suficiente para que pese. Lo que el nivel observable muestra en tres de las diez viene entero
    del PISO neurológico —el nivel de llegada que el caso escribió—, y eso se mide aparte para no confundirlo con un
    mecanismo que se movió.
    """
    moved, floors = {}, {}
    for case, (_runner, trajectory, anchors, profile) in runs.items():
        rows = dc.series(trajectory.states, anchors, profile)
        moved[case] = max(row["burden_after"] for row in rows)
        floors[case] = max(row["neurologic_floor"] for row in rows)
    assert set(moved.values()) == {0.0}, moved
    assert sorted(case for case, value in floors.items() if value > 0.0) == [
        "asthma_49m", "opioid_35m", "opioid_67f"], floors
    # y el nivel que esas tres muestran es el del piso y no el de la carga
    for case in ("asthma_49m", "opioid_35m", "opioid_67f"):
        _runner, trajectory, anchors, profile = runs[case]
        rows = dc.series(trajectory.states, anchors, profile)
        assert {row["level"] for row in rows} == {rows[0]["level"]}, case
        assert rows[0]["level"] > 0 and rows[0]["burden_after"] == 0.0, case


def test_c2_la_coordenada_convectiva_tampoco_lee_un_deficit_y_en_siete_de_diez_esta_POR_ENCIMA_del_arribo(runs):
    """L3a corre sobre las diez y su carga es cero en los 31 minutos de cada una: la disponibilidad no baja del 0,99.

    Y el signo importa: en siete de las diez la disponibilidad cerebral queda POR ENCIMA de 1, porque la
    vasodilatación hipóxica compensa más de lo que el contenido pierde. Es la no monotonía que esta línea ya había
    medido, apareciendo ahora en la corrida publicada. No se mueve ningún corte para que el número salga distinto.
    """
    worst, above = {}, []
    for case, (_runner, trajectory, anchors, profile) in runs.items():
        rows = dc.series(trajectory.states, anchors, profile, availability=_availability)
        worst[case] = max(row["parts"][dc.CONVECTIVE] for row in rows)
        values = [_availability(state, anchors, profile) for state in trajectory.states]
        assert min(values) > 0.99, (case, min(values))
        if max(values) > 1.0:
            above.append(case)
    assert set(worst.values()) == {0.0}, worst
    assert len(above) == 7, sorted(above)


def test_c3_la_difusiva_es_la_UNICA_coordenada_que_lee_algo_en_la_sombra_publicada(runs):
    """El resultado que ordena todo lo demás, y la razón de que la decisión 6 no sea académica.

    De las cuatro coordenadas que esta lectura puede leer —entrega, convectiva, sustrato y difusiva— en la sombra
    publicada sólo la difusiva es distinta de cero, y es exactamente la que comparte su coordenada con la reserva de
    extracción del núcleo (ver `SHARED_COORDINATE`, citada y no vuelta a medir). O sea: hoy, lo único que separaría a
    la sombra publicada de una lectura cerebral idénticamente nula es precisamente la coordenada cuyo dueño está sin
    decidir.
    """
    reads = {}
    for case, (_runner, trajectory, anchors, profile) in runs.items():
        rows = dc.series(trajectory.states, anchors, profile, availability=_availability, diffusive=_diffusive)
        reads[case] = {name: max(row["parts"][name] for row in rows)
                       for name in (dc.DELIVERY, dc.CONVECTIVE, dc.SUBSTRATE, dc.DIFFUSIVE)}
    for case, row in reads.items():
        assert row[dc.DELIVERY] == row[dc.CONVECTIVE] == row[dc.SUBSTRATE] == 0.0, (case, row)
    # ADAPTADO el 2026-12-31 (`TD-875`): de 6 de 10 a 11 de 15, y **sólo** por el censo -- las cinco que entran son las
    # otras cinco de ACS, y leen lo mismo que `acs_70f_left_main`, que ya estaba. La afirmación que esta prueba existe
    # para hacer -- que de las cuatro coordenadas sólo la difusiva es distinta de cero, y es justo la que comparte su
    # coordenada con la reserva de extracción del núcleo -- no se movió: los tres ceros de arriba siguen en las quince.
    nonzero = sorted(case for case, row in reads.items() if row[dc.DIFFUSIVE] > 0.0)
    assert nonzero == ["acs_48m_wellens", "acs_52m_de_winter", "acs_54m_inferior", "acs_61m_posterior",
                       "acs_66f_nonst", "acs_70f_left_main", "gi_bleed_57m", "gi_bleed_72f",
                       "pulmonary_edema_58m", "pulmonary_embolism_33f", "pulmonary_embolism_61m"], nonzero
    assert len(nonzero) == 11 and len(reads) == 15                            # antes 6 y 10


def test_c4_el_horizonte_es_un_parametro_de_la_medicion_y_no_un_umbral(extended):
    """La misma corrida publicada, no tratada y avanzada a 120 minutos: cuatro de diez mueven la carga, seis no.

    Se informa porque el resultado de C1 depende del horizonte y callarlo sería presentar «no se mueve» como una
    propiedad del mecanismo. Tres familias enteras —asma, opioide y edema pulmonar— no mueven la coordenada en
    ninguno de los dos horizontes, y su coordenada relativa al arribo se queda en 1 exacto en cuatro de esas cinco
    llegadas: la saturación con la que llegan no se mueve durante el curso.
    """
    moved, flat = {}, []
    for case, (_runner, trajectory, anchors, profile) in extended.items():
        rows = dc.series(trajectory.states, anchors, profile)
        moved[case] = round(max(row["burden_after"] for row in rows), 6)
        if min(row["relative_delivery"] for row in rows) == 1.0:
            flat.append(case)
    assert sorted(case for case, value in moved.items() if value > 0.0) == [
        "gi_bleed_57m", "gi_bleed_72f", "pulmonary_embolism_33f", "pulmonary_embolism_61m"], moved
    assert sorted(flat) == ["asthma_24f", "asthma_49m", "opioid_35m", "opioid_67f"], sorted(flat)
    assert moved["gi_bleed_57m"] > 0.3 and moved["pulmonary_embolism_33f"] < 0.1, moved


def test_c4b_tres_familias_no_mueven_la_coordenada_en_NINGUNO_de_los_tres_horizontes(deep):
    """A 240 minutos del mismo curso no tratado, seis de diez llegadas mueven la carga y cuatro la saturan en 1,0.

    Las que no la mueven son las mismas que a 30 y a 120: asma, opioide y edema pulmonar. No es que tarden más: su
    coordenada relativa al arribo no cae, porque la hipoxemia con la que llegan es la del arribo y el enlace
    hipoventilación -> oxigenación está apagado por omisión. Decirlo con el número evita presentar «no se mueve» como
    una propiedad del mecanismo cuando es una propiedad del horizonte y de la familia.
    """
    moved = {}
    for case, (_runner, trajectory, anchors, profile) in deep.items():
        rows = dc.series(trajectory.states, anchors, profile)
        assert len(rows) == DEEP_MINUTES + 1, case
        moved[case] = round(max(row["burden_after"] for row in rows), 6)
    quiet = sorted(case for case, value in moved.items() if value == 0.0)
    assert quiet == ["asthma_24f", "asthma_49m", "opioid_35m", "opioid_67f", "pulmonary_edema_58m"], moved
    assert sorted(case for case, value in moved.items() if value >= 0.99) == [
        "gi_bleed_57m", "gi_bleed_72f", "pulmonary_embolism_33f", "pulmonary_embolism_61m"], moved
    assert moved["gi_bleed_57m"] == moved["gi_bleed_72f"] == 1.0, moved
    # ADAPTADO el 2026-12-31 (`TD-875`). `acs_70f_left_main` estaba entre 0,7 y 0,99 cuando el adaptador devolvía la
    # referencia fija de la Fase 2 (`arrival_delivery_ratio` 0,34 · `arrival_oxygen_debt` 20,0); con el arribo del
    # paciente (1,0 y 0,0) su carga máxima a 240 minutos es 0,591999, y las SEIS de la familia dan exactamente ese
    # mismo número. No lo mueve el censo: lo mueve el arribo. Las tres familias que no mueven la coordenada en ninguno
    # de los tres horizontes -- asma, opioide y edema -- siguen siendo esas tres, y las cuatro que la saturan siguen
    # siendo esas cuatro: las dos afirmaciones del título están intactas.
    acs = sorted(case for case in moved if case.startswith("acs_"))
    assert len(acs) == 6, acs
    assert {moved[case] for case in acs} == {0.591999}, {case: moved[case] for case in acs}  # antes 0,7 < x < 0,99


def test_c5_los_dos_casos_de_GI_dan_la_MISMA_serie_aunque_lleguen_con_distinta_hemoglobina(runs):
    """La normalización al arribo cancela la anemia de llegada: dos pacientes distintos, una sola coordenada.

    Medido sobre la sombra publicada: 6,7 g/dL contra 6,4 g/dL al llegar, y la coordenada que la consciencia lee es
    idéntica minuto a minuto. No es un defecto de esta lectura —la coordenada es la que el núcleo certificó— y es
    exactamente lo que una referencia al arribo no puede expresar.
    """
    first, second = runs["gi_bleed_57m"], runs["gi_bleed_72f"]
    assert float(first[2].hb) != float(second[2].hb), (first[2].hb, second[2].hb)
    one = dc.series(first[1].states, first[2], first[3])
    two = dc.series(second[1].states, second[2], second[3])
    assert all(abs(a["relative_delivery"] - b["relative_delivery"]) < 1e-12 for a, b in zip(one, two))
    # y la coordenada cerebral convectiva, que lee la hemoglobina, SÍ los separa
    gap = [abs(_availability(a, first[2], first[3]) - _availability(b, second[2], second[3]))
           for a, b in zip(first[1].states, second[1].states)]
    assert max(gap) > 0.0, max(gap)


def test_c6_la_sombra_publicada_no_declara_deficit_de_llegada_en_ocho_de_las_diez(runs):
    """Y su parametrización no es ninguna de las dos que esta línea midió antes: es una tercera.

    Las mediciones previas de la línea cerebral corrieron sobre dos parametrizaciones del mismo paciente —índice de
    entrega 0,34 con reserva 2,5, y 0,85 con reserva 1,0—, y el núcleo identifica sólo su producto. La sombra
    publicada de la hemorragia declara índice 1,0 con reserva 1,0 y deuda de llegada 0, que es un producto distinto
    (1,0 contra 0,85). Se mide y se informa: una medición hecha sobre otra parametrización no se transfiere a ésta.
    """
    measured = {case: (round(float(anchors.arrival_delivery_ratio), 6), float(profile.oxygen_extraction_reserve),
                       float(anchors.arrival_oxygen_debt), anchors.reference_preload_fraction)
                for case, (_runner, _trajectory, anchors, profile) in runs.items()}
    # ADAPTADO el 2026-12-31 (`TD-875`): 8 de 10 -> 14 de 15, y son las DOS causas a la vez: +5 por el censo (las
    # cinco corridas nuevas de ACS, todas neutras) y +1 porque `acs_70f_left_main` pasó a serlo cuando dejó de anclar
    # en la referencia fija de la Fase 2. La única que NO es neutra es ahora `pulmonary_embolism_61m`. Lo que esta
    # prueba afirma de verdad -- que la sombra publicada corre sobre una TERCERA parametrización, y que las tres que
    # hay son exactamente estas tres con estos tres productos -- no se movió ni un dígito, y se comprueba abajo.
    neutral = [case for case, row in measured.items() if row[0] == 1.0 and row[2] == 0.0]
    assert len(neutral) == 14, sorted(measured.items())                       # antes 8
    assert sorted(set(measured) - set(neutral)) == ["pulmonary_embolism_61m"], sorted(set(measured) - set(neutral))
    assert sorted(set(measured.values())) == [(0.34, 2.5, 20.0, None), (1.0, 1.0, 0.0, None),
                                              (1.0, 2.5, 0.0, None)], sorted(set(measured.values()))
    # ninguna de las diez declara una posición de precarga de referencia, y la demanda basal es 1 en todas
    assert {row[3] for row in measured.values()} == {None}
    assert {float(anchors.metabolic_demand_baseline)
            for _runner, _trajectory, anchors, _profile in runs.values()} == {1.0}
    # el producto que el núcleo identifica, por caso
    products = {case: round(row[0] * row[1], 6) for case, row in measured.items()}
    assert sorted(set(products.values())) == [0.85, 1.0, 2.5], products


def test_c7_lo_que_costaria_componer_la_difusiva_en_la_sombra_publicada(runs):
    """La decisión 2 de FD-A5-04 —si la lectura difusiva entra, y con qué regla— medida sobre la sombra PUBLICADA.

    Es población nueva: la medición anterior de esta línea corrió sobre el minuto 60 de las parametrizaciones del
    banco de auditoría, no sobre estas corridas. El resultado se informa sin suavizarlo: con `WORST_OF_BOTH` y la
    variante de extremo capilar, DOS de las diez llegadas —las dos de índice de entrega 0,34— saturan en 1,0 y
    llegarían a la categoría 3 dentro del horizonte de aceptación, en pacientes que llegan alerta; las dos
    hemorragias apenas pasan de 0,08. `BOTH_REQUIRED` y `CONVECTIVE_ONLY` dejan a las diez en su piso.

    No se elige ninguna regla ni ninguna variante. Lo que el número dice es que adoptar `WORST_OF_BOTH` sobre lo que
    hay hoy no es una decisión de composición: depende de que el índice de entrega signifique **una** cosa, que es la
    decisión aguas arriba y sigue abierta.
    """
    measured = {}
    for case, (_runner, trajectory, anchors, profile) in runs.items():
        row = {}
        for rule in cerebral.CEREBRAL_COMPOSITION_RULES:
            def composed(state, a, p, _rule=rule):
                return float(cerebral.cerebral_burden(state, a, p, rule=_rule,
                                                      variant=cerebral.END_CAPILLARY_PO2)["cerebral_burden"])
            said = dc.integrate(trajectory.states, anchors, profile, composed)
            row[rule] = (round(said["peak_burden"], 4), said["worst_level"])
        measured[case] = row
    # ADAPTADO el 2026-12-31 (`TD-875`): de **dos** llegadas que saturan a **una**, y no la quita el censo. Las dos
    # eran «las dos de índice de entrega 0,34», y una de ellas lo era porque el adaptador de ACS devolvía la referencia
    # fija de la Fase 2; `acs_70f_left_main` declara índice 1,0 y con `WORST_OF_BOTH` se queda en 0,0465, igual que las
    # otras cinco de su familia. LA AFIRMACIÓN QUE IMPORTA NO CAMBIA, y es la del bucle de abajo: la que satura es
    # exactamente la de índice 0,34, llega alerta y alcanzaría la categoría 3 dentro del horizonte de aceptación. Lo
    # que cambia es cuántos pacientes están hoy en esa situación: uno, no dos.
    saturated = sorted(case for case, row in measured.items()
                       if row[cerebral.WORST_OF_BOTH][0] >= 1.0)
    assert saturated == ["pulmonary_embolism_61m"], measured                  # antes también acs_70f_left_main
    for case in saturated:
        assert measured[case][cerebral.WORST_OF_BOTH][1] == 3, (case, measured[case])
        assert float(runs[case][2].arrival_delivery_ratio) == pytest.approx(0.34), case
        assert int(runs[case][2].consciousness_level) == 0, case          # llegan alerta
    # las dos hemorragias, con el mismo testigo y la misma variante, apenas se mueven
    for case in ("gi_bleed_57m", "gi_bleed_72f"):
        assert 0.08 < measured[case][cerebral.WORST_OF_BOTH][0] < 0.09, measured[case]
        assert measured[case][cerebral.WORST_OF_BOTH][1] == 0, measured[case]
    # y las otras dos reglas no mueven la carga en ninguna de las diez: lo que cambia el resultado es qué se lee
    for case, row in measured.items():
        assert row[cerebral.BOTH_REQUIRED][0] == row[cerebral.CONVECTIVE_ONLY][0] == 0.0, (case, row)
    assert cerebral.CHOSEN_COMPOSITION_RULE is None and cerebral.CHOSEN_DIFFUSIVE_VARIANT is None


def test_c8_la_integracion_usa_la_memoria_del_nucleo_y_rechaza_lo_que_no_es_una_cuota(runs):
    """El control negativo de la primitiva con la que se contesta C7: integra con el núcleo y falla cerrado.

    Una señal constante tiene que converger hacia ella misma con la constante de subida del propio testigo, y una
    señal fuera de [0, 1] no se integra: si la primitiva aceptara cualquier número, las respuestas de C7 no
    significarían nada.
    """
    _runner, trajectory, anchors, profile = runs["gi_bleed_57m"]
    flat = dc.integrate(trajectory.states, anchors, profile, lambda *_a: 0.5)
    rows = flat["minutes"]
    assert rows[0]["burden_after"] > 0.0 and rows[-1]["burden_after"] < 0.5, rows[-1]
    assert all(b["burden_after"] >= a["burden_after"] for a, b in zip(rows, rows[1:]))
    assert flat["peak_burden"] == rows[-1]["burden_after"]
    assert dc.integrate(trajectory.states, anchors, profile, lambda *_a: 0.0)["peak_burden"] == 0.0
    for bad in (-0.1, 1.5):
        with pytest.raises(dc.NotPartOfThisReading):
            dc.integrate(trajectory.states, anchors, profile, lambda *_a, _v=bad: _v)


# -- D. la decisión que la Enmienda 5 obliga, y qué pueden separar estas corridas ------------------------------------

def test_d1_con_la_carga_de_entrega_en_cero_las_TRES_reglas_dan_el_mismo_compuesto(runs):
    """La decisión clínica que la inserción obliga —cómo se juntan dos cargas en la misma coordenada— no es separable
    por ninguna de las diez corridas publicadas, y la razón es aritmética y está medida: uno de los dos argumentos es
    idénticamente 0 en todos sus minutos, y con el primero en cero el máximo, la suma acotada y la prioridad del
    oxígeno devuelven los tres el segundo.

    No se elige ninguna. Lo que esto dice es dónde NO pedir la decisión: sobre estas corridas, la pregunta no tiene
    evidencia que la separe.
    """
    from clinical_core import cerebral_substrate as substrate
    for case, (_runner, trajectory, anchors, profile) in runs.items():
        rows = dc.series(trajectory.states, anchors, profile)
        assert {row["parts"][dc.DELIVERY] for row in rows} == {0.0}, case
    for probe in (0.0, 0.25, 0.5, 0.75, 1.0):
        values = {rule: substrate.combine_reversible(0.0, probe, rule) for rule in substrate.REVERSIBLE_RULES}
        assert set(values.values()) == {probe}, (probe, values)
    # y el control negativo de la propia afirmación: con la carga de entrega distinta de cero SÍ se separan
    separated = {rule: substrate.combine_reversible(0.4, 0.3, rule) for rule in substrate.REVERSIBLE_RULES}
    assert len(set(separated.values())) == 2, separated
    assert separated[substrate.BOUNDED_SUM] > separated[substrate.MAXIMUM] == separated[substrate.OXYGEN_PRIORITY]


def test_d2_cuantos_minutos_podrian_separar_la_regla_en_cada_horizonte(runs, extended):
    """La cifra, por caso y por horizonte: 0 de 31 en las diez al horizonte de aceptación; a 120 minutos, sólo cuatro
    de las diez llegadas tienen algún minuto en el que la regla podría importar, y ninguna pasa de la tercera parte.
    """
    def separable(table, minutes):
        out = {}
        for case, (_runner, trajectory, anchors, profile) in table.items():
            rows = dc.series(trajectory.states, anchors, profile)
            out[case] = sum(1 for row in rows if row["parts"][dc.DELIVERY] > 0.0)
            assert len(rows) == minutes + 1, case
        return out

    short = separable(runs, ACCEPTANCE_MINUTES)
    assert set(short.values()) == {0}, short
    long = separable(extended, EXTENDED_MINUTES)
    assert sorted(case for case, count in long.items() if count) == [
        "gi_bleed_57m", "gi_bleed_72f", "pulmonary_embolism_33f", "pulmonary_embolism_61m"], long
    assert max(long.values()) < (EXTENDED_MINUTES + 1) / 3, long
    assert long["gi_bleed_57m"] == long["gi_bleed_72f"] == 36, long
    assert (long["pulmonary_embolism_61m"], long["pulmonary_embolism_33f"]) == (20, 8), long


def test_d3_control_positivo_el_lector_esta_VIVO_y_no_es_codigo_muerto(runs):
    """Declarado el lector sobre una glucemia de sonda, la carga se mueve y las tres reglas se separan.

    Las sondas NO son valores candidatos: son los puntos de un mapeo cualquiera, declarado aquí para comprobar que la
    lectura responde. Ninguna magnitud se elige, y el perfil de la corrida publicada sigue `UNSET` después.
    """
    from clinical_core import cerebral_substrate as substrate
    _runner, trajectory, anchors, profile = runs["gi_bleed_57m"]
    declared = dc.with_candidate_reader(profile, ((70.0, 0.0), (50.0, 0.5), (30.0, 1.0)), 1.0, substrate.MAXIMUM)
    curve = {glucose: dc.substrate_signal(dataclasses.replace(trajectory.states[10], glucose=glucose),
                                          declared)["substrate_burden"]
             for glucose in (118.0, 70.0, 60.0, 50.0, 40.0, 30.0, 20.0)}
    assert curve[118.0] == curve[70.0] == 0.0, curve                 # por encima del primer punto no hay señal
    assert curve[60.0] == 0.25 and curve[50.0] == 0.5, curve         # lineal entre los puntos
    assert curve[30.0] == curve[20.0] == 1.0, curve                  # por debajo del último SOSTIENE, no extrapola
    ordered = [curve[glucose] for glucose in sorted(curve, reverse=True)]
    assert ordered == sorted(ordered), curve                        # una glucemia menor nunca pesa menos
    # con un lector vivo y una carga de entrega distinta de cero, la regla deja de ser indiferente
    values = {rule: substrate.combine_reversible(0.3, curve[50.0], rule) for rule in substrate.REVERSIBLE_RULES}
    assert len(set(values.values())) == 3, values
    # y la copia de desarrollo no tocó el perfil de la corrida
    assert dc.declared_fields(profile)["reader_active"] is False
    assert dc.declared_fields(declared)["reader_active"] is True


def test_d4_el_canal_del_sustrato_no_se_mueve_en_ninguna_de_las_diez(runs):
    """La entrada del lector está ESTRUCTURALMENTE no disponible en las seis familias migradas, y eso es una medición.

    Se mide el canal, no el resultado: un lector declarado sobre un canal que nadie escribe corre todos los minutos y
    aporta siempre lo mismo, lo que no es lo mismo que «el lector no corre». Ningún módulo de enfermedad del núcleo
    escribe hoy `Channel.GLUCOSE`, y las diez corridas lo confirman una por una.
    """
    reach = {}
    for case, (_runner, trajectory, anchors, profile) in runs.items():
        said = dc.substrate_reach(trajectory.states, anchors, profile)
        reach[case] = (said["moved"], said["span"], said["declared_every_minute"])
    assert {row[0] for row in reach.values()} == {False}, reach
    assert {row[1] for row in reach.values()} == {0.0}, reach
    assert {row[2] for row in reach.values()} == {True}, reach
    # y con el lector declarado la lectura sigue sin cambiar, porque no hay señal que leer: medido, no supuesto
    from clinical_core import cerebral_substrate as substrate
    for case, (_runner, trajectory, anchors, profile) in runs.items():
        declared = dc.with_candidate_reader(profile, ((70.0, 0.0), (50.0, 0.5), (30.0, 1.0)), 1.0, substrate.MAXIMUM)
        before = dc.series(trajectory.states, anchors, profile)
        after = dc.series(trajectory.states, anchors, declared)
        assert [row["burden_after"] for row in before] == [row["burden_after"] for row in after], case
        assert {row["substrate"]["reader_active"] for row in after} == {True}, case


# -- E. la coordenada compartida: dónde mordería, sin volver a medirla ------------------------------------------------

def test_e1_la_identidad_se_cita_y_no_se_vuelve_a_medir():
    said = dc.SHARED_COORDINATE
    assert said["re_measured_here"] is False
    assert said["minutes_agreeing"] == 729 and said["minutes_measured"] == 848
    assert said["max_error"] == pytest.approx(4.93e-05)
    assert "CRITICAL" in said["ceiling_is"] and "decisión 6" in said["consequence"]


def test_e2_en_que_minutos_de_la_sombra_publicada_morderia_el_doble_conteo(runs):
    """Población distinta de la que midió la identidad, y por eso vale la pena medirla: las corridas publicadas.

    Cuatro de las diez llegadas tienen las dos coordenadas vivas en **todos** sus minutos útiles y las otras seis en
    **ninguno**. No se compone ninguna de las dos: el módulo lo declara (`composed_here` falso) y quién es el dueño de
    la coordenada sigue siendo la decisión 6.
    """
    sites = {}
    for case, (_runner, trajectory, anchors, profile) in runs.items():
        said = dc.shared_coordinate_sites(trajectory.states, anchors, profile, diffusive=_diffusive)
        assert said["composed_here"] is False and said["diffusive_was_read"] is True, case
        sites[case] = (len(said["minutes_both_live"]), len(said["minutes"]))
    # ADAPTADO el 2026-12-31 (`TD-875`): de **cuatro** llegadas con las dos coordenadas vivas a **tres**, y las once
    # restantes siguen en cero. No lo mueve el censo: `acs_70f_left_main` tenía las dos vivas porque la referencia fija
    # de la Fase 2 declaraba índice de entrega 0,34 y deuda 20,0, y con el arribo del paciente (1,0 y 0,0) no tiene
    # ninguna, igual que las otras cinco de su familia. La forma del resultado -- unas pocas llegadas con las dos vivas
    # en TODOS sus minutos útiles y el resto en NINGUNO, sin componerlas -- es la misma.
    bite = sorted(case for case, (count, _total) in sites.items() if count)
    assert bite == ["gi_bleed_57m", "gi_bleed_72f", "pulmonary_embolism_61m"], sites   # antes con acs_70f_left_main
    for case in bite:
        count, total = sites[case]
        assert count >= total - 1, (case, sites[case])          # todos sus minutos, salvo a lo sumo el arribo
    for case, (count, _total) in sites.items():
        if case not in bite:
            assert count == 0, (case, sites[case])


def test_e3_donde_muerde_lo_decide_el_producto_que_el_nucleo_identifica_y_no_el_cuadro_clinico(runs):
    """Las cuatro llegadas en las que muerde son exactamente aquellas cuyo producto reserva x índice de entrega no
    deja margen: 0,85 con reserva 2,5 e índice 0,34, y 1,0 con reserva 1,0 e índice 1,0. Las seis en las que no muerde
    son las de producto 2,5. Es decir: lo decide la única cantidad que el núcleo identifica —el producto—, no la
    familia ni su presentación. Ninguna magnitud se elige al decirlo.
    """
    rows = {}
    for case, (_runner, trajectory, anchors, profile) in runs.items():
        said = dc.shared_coordinate_sites(trajectory.states, anchors, profile, diffusive=_diffusive)
        product = round(float(anchors.arrival_delivery_ratio) * float(profile.oxygen_extraction_reserve), 6)
        rows[case] = (product, bool(said["minutes_both_live"]))
    assert {product for product, bites in rows.values() if bites} == {0.85, 1.0}, rows
    assert {product for product, bites in rows.values() if not bites} == {2.5}, rows
    # Y el déficit que la capa L4 lee es el del núcleo, calculado con su propia función y no con una copia.
    #
    # ADAPTADO el 2026-12-31 (`TD-875`): esta comprobación corría sobre `acs_70f_left_main`, y su déficit al minuto 10
    # es hoy **0,0** -- con el arribo del paciente (índice de entrega 1,0, reserva 2,5) no hay déficit que leer, y la
    # comprobación habría quedado vacía en vez de rota, que es peor. Ya no se nombra una corrida a mano: se recorren
    # TODAS las llegadas donde la coordenada muerde, que son justo aquellas donde el déficit tiene que ser positivo, y
    # se comprueba que ninguna dé cero. Lo que protege es lo mismo y además no puede volverse vacua.
    from clinical_core import derived as dv
    assert bool(rows) and any(bites for _product, bites in rows.values()), "nada muerde: la comprobación sería vacua"
    for case, (_product, bites) in sorted(rows.items()):
        if not bites:
            continue
        _runner, trajectory, anchors, profile = runs[case]
        state = trajectory.states[10]
        index = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
        assert dv.effective_oxygen_deficit(float(state.aux.oxygen_demand), index,
                                           float(profile.oxygen_extraction_reserve)) > 0.0, case
