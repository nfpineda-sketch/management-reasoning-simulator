"""El espacio de llegada, recorrido y contado: qué tendría que ser cierto para que el núcleo derive los 124 /min.

*[2026-12-29, encargo de la Enmienda 8: «El paciente no comienza su enfermedad al comenzar el encuentro.» y «No
conviertas automáticamente un valor observable de llegada en un parámetro fisiológico basal. Cuando falten datos,
conserva explícitamente la incertidumbre y construye variantes experimentales justificadas.» Punto 1: «¿qué tendría
que ser cierto para que el núcleo produjese 124 /min en la llegada de `gi_bleed_57m` **sin inventar ninguna
magnitud**? Recorre el espacio: frecuencia intrínseca × compensación simpática × reserva cronotrópica × déficit
acumulado. Di cuántas combinaciones lo logran y a qué costo en las demás variables.»]*

QUÉ AÑADE ESTE ARNÉS A LO QUE YA ESTABA MEDIDO, y por qué no lo repite.

`test_phase8_chronotropic_architecture_analysis.py` ya separó las ocho cantidades, midió la discrepancia de las tres
que se llamaban igual y recorrió tres testigos × tres rutas. **Nada de eso se vuelve a medir.** Lo que falta, y es lo
que el punto 1 pide, es:

1. **el recorrido del espacio con su conteo** — no tres testigos, sino la banda candidata entera de la intrínseca
   cruzada con la banda entera de la deuda, y la dimensión de la reserva cerrada por su **supremo** en vez de
   muestreada;
2. **el costo en las demás variables** — presión, relleno capilar, frecuencia respiratoria, SpO₂, lactato y
   consciencia, sobre el paciente completo y los 61 minutos. Una frecuencia correcta con un relleno capilar absurdo
   no sirve, y hasta aquí nadie lo había medido;
3. **la enfermedad puesta** — y esto corrige una medición anterior, no la contradice por opinión. Las corridas de
   `variants.py` usan `run(anchors, (), MINUTES, profile)`: **sin escritores**, es decir, sin hemorragia. Sobre un
   paciente que no sangra, un impulso inyectado en el minuto 0 no tiene nada que lo sostenga, y de ahí salió la
   conclusión de que «la taquicardia se resuelve sola». Con los escritores del adaptador registrado el curso
   comprometido **sube** de 124,0 a 129,4 /min en 60 minutos, porque el déficit de presión respecto de la llegada
   —ganancia 1,0, **ya viva**— se enciende cuando la presión cae. La conclusión de aquella etapa **se sostiene**,
   pero por la medición correcta y a lo largo de toda la banda de la constante de decaimiento, no por una corrida
   sobre un paciente detenido.

LAS TRES CORRECCIONES DE MAGNITUD que este arnés hace sobre el registro anterior, cada una con su evidencia:

* `sympathetic_decay_tau_min` del perfil comprometido es **5,0 min**, no 15: 15 es el **extremo superior** de la
  banda PROVISIONAL de `calibration` (2 / 5 / 15). Se recorren los tres;
* la deuda de llegada tiene **banda declarada por la familia** (0–60 index-minutos, `CANDIDATE`), y el propio núcleo
  escribe que una deuda por encima de `debt_per_delivery_deficit × demanda × debt_clearance_tau_min` **no puede
  acumularse desde ningún déficit**: con el tau comprometido eso da 60, el mismo número;
* de los **ocho** lectores declarados del impulso común, en la llegada del perfil comprometido **siete valen cero**
  —tres por construcción (son desviaciones respecto de la llegada), dos por ganancia 0,0 y dos por estar UNSET— y
  **uno solo** puede ser distinto de cero.

NINGUNA MAGNITUD SE ELIGE AQUÍ. Todo extremo que se recorre se lee de una banda que la familia ya declara.
"""
from __future__ import annotations

import pytest

import runtime_shadow_families as rsf
import test_gi_arrival_severity_survey as survey
from phase8_chronotropic import arrival_space as sp

#: La familia migrada y sus dos pacientes: los únicos con autoridad viva de desarrollo de presión, y los únicos que
#: esta medición toca. El punto es el comprometido, que es el que la autoridad ejecuta.
ADAPTER = rsf.ADAPTERS["gi_bleed"]
POINT = "committed_default"
CASES = ("gi_bleed_57m", "gi_bleed_72f")
#: El paciente del punto 1. El otro va siempre al lado, porque una asimetría entre los dos es un resultado.
THE_CASE = "gi_bleed_57m"
#: La tolerancia de conteo, **importada** de la encuesta de severidad de llegada y no copiada: es la misma regla de
#: ±5 /min con la que aquélla contó sus 42 combinaciones, de modo que las dos cifras son comparables por
#: construcción. Ningún módulo de `phase8_chronotropic/` declara este número.
TOLERANCE = survey.ARRIVAL_HR_TOLERANCE_BPM


@pytest.fixture(scope="module")
def sweeps() -> dict:
    return {case: sp.sweep(ADAPTER, case, POINT, tolerance_bpm=TOLERANCE) for case in CASES}


@pytest.fixture(scope="module")
def ceilings() -> dict:
    return {case: sp.channel_ceilings(ADAPTER, case, POINT) for case in CASES}


@pytest.fixture(scope="module")
def committed() -> dict:
    return {case: sp.disease_course(ADAPTER, case, POINT) for case in CASES}


# -- A. la dimensión 2: cuántos canales pueden mover la llegada ------------------------------------------------
def test_a1_de_los_ocho_lectores_del_impulso_solo_uno_puede_mover_la_llegada(ceilings):
    """El hallazgo de la dimensión 2, medido canal por canal y no enumerado."""
    assert len(sp.ARRIVAL_DRIVE_READERS) == 8, "los ocho lectores declarados del impulso común"
    for case in CASES:
        vivos = [name for name, row in ceilings[case]["by_channel"].items()
                 if row["declared_in_the_committed_profile"]]
        assert vivos == [sp.THE_ONLY_LIVE_ARRIVAL_CHANNEL], vivos
    profile = ADAPTER.profile(POINT)
    assert profile.acute_deficit_to_sympathetic_gain == 0.0
    assert profile.baroreflex_to_sympathetic_gain == 0.0
    assert profile.distress_to_sympathetic_gain is None
    assert profile.systemic_stress_to_sympathetic_gain is None


def test_a2_el_impulso_de_llegada_de_los_dos_pacientes_es_cero_y_su_deuda_tambien():
    """La causa aguas arriba, reconfirmada sobre el núcleo: ninguna entrada de llegada está declarada."""
    profile = ADAPTER.profile(POINT)
    for case in CASES:
        anchors = ADAPTER.anchors(case, POINT)
        assert anchors.arrival_oxygen_debt == 0.0
        assert anchors.intrinsic_sinus_rate is None, "ningún caso declara su basal"
        assert anchors.chronotropic_reserve_bpm is None, "ningún caso declara su reserva (Enmienda 4)"
        from clinical_core import derived as dv
        assert dv.arrival_state(anchors, profile).aux.sympathetic_drive == 0.0


def test_a3_ningun_canal_por_si_solo_alcanza_la_observada_del_varon(ceilings):
    """El techo de cada canal, y la cota de forma de los dos fraccionarios."""
    row = ceilings[THE_CASE]
    assert row["any_single_channel_reaches_it"] is False
    debt = row["by_channel"]["arrival_oxygen_debt"]
    assert debt["largest_unconstrained_bpm"] == pytest.approx(12.5)
    assert debt["largest_arrival_hr_from_the_band_upper"] == pytest.approx(112.5)
    needed = row["needed_from_the_band_midpoint_bpm"]
    assert needed["increment_bpm"] == pytest.approx(44.0)
    assert needed["drive"] == pytest.approx(1.90503, abs=1e-5)
    assert needed["drive_floor_over_every_reserve"] == pytest.approx(1.76)


# -- B. el recorrido del espacio, contado --------------------------------------------------------------------
def test_b1_el_varon_no_se_reproduce_en_ninguna_combinacion(sweeps):
    """**0 de 2501.** Y el supremo del espacio entero queda 11,5 /min por debajo de la observada."""
    row = sweeps[THE_CASE]
    assert row["combinations"] == 2501
    assert row["within_tolerance"] == 0
    assert row["reaching_the_observed_rate"] == 0
    assert row["largest_supremum_bpm"] == pytest.approx(112.5)
    assert row["shortfall_of_the_largest_bpm"] == pytest.approx(11.5)
    assert row["closest"]["base_rate_bpm"] == 100.0 and row["closest"]["debt"] == 60.0


def test_b2_la_mujer_solo_se_reproduce_en_la_esquina_de_dos_bandas(sweeps):
    """La asimetría entre los dos pacientes **es** un resultado: 12 /min de observada deciden el veredicto."""
    row = sweeps["gi_bleed_72f"]
    assert row["within_tolerance"] == 90 and row["reaching_the_observed_rate"] == 3
    reach = [entry for entry in row["rows"] if entry["reaches_the_observed_rate"]]
    assert {entry["base_rate_bpm"] for entry in reach} == {100.0}, "sólo desde el extremo superior de la intrínseca"
    assert min(entry["debt"] for entry in reach) == 58.0, "y sólo con la deuda casi en su extremo"


def test_b3_el_basal_mas_bajo_que_alcanza_queda_fuera_de_la_banda_de_la_familia():
    """La lectura inversa, y de cuánto es la brecha: 111,5 /min contra una banda que topa en 100."""
    row = sp.smallest_baseline_that_reaches(ADAPTER, THE_CASE, POINT)
    upper = row["limits"]["band_upper"]
    assert upper["smallest_baseline_bpm"] == pytest.approx(111.5)
    assert upper["inside_the_family_baseline_band"] is False
    assert upper["gap_above_the_band_upper_bpm"] == pytest.approx(11.5)
    mid = row["limits"]["band_midpoint"]
    assert mid["smallest_baseline_bpm"] == pytest.approx(119.8333, abs=1e-4)


def test_b4_el_nucleo_confirma_el_recorrido_llamandolo_y_no_solo_con_la_formula():
    """El supremo es una cota: el pulso que el núcleo **deriva** queda por debajo de él, por la saturación."""
    anchors, profile = ADAPTER.anchors(THE_CASE, POINT), ADAPTER.profile(POINT)
    for base, debt in ((100.0, 60.0), (80.0, 20.0), (80.0, 60.0), (100.0, 20.0)):
        row = sp.arrival_pulse(anchors, profile, base_rate_bpm=base, debt=debt)
        supremum = sp.unsaturated_supremum_bpm(base, debt, anchors, profile)
        assert row["pulse_rate_bpm"] <= supremum, (base, debt)
        assert row["pulse_rate_bpm"] < 124.0, (base, debt)
    corner = sp.arrival_pulse(anchors, profile, base_rate_bpm=100.0, debt=60.0)
    assert corner["pulse_rate_bpm"] == pytest.approx(112.3855, abs=1e-4)
    assert corner["miss_bpm"] == pytest.approx(-11.6145, abs=1e-4)


# -- C. el costo en las demás variables ------------------------------------------------------------------------
def test_c1_la_deuda_compra_la_frecuencia_con_lactato_y_frecuencia_respiratoria(committed):
    """El costo del rincón, medido sobre el paciente completo y los 61 minutos **con la hemorragia**.

    La presión, el relleno capilar, la SpO₂ y la consciencia **no se mueven ni una milésima**: el canal de la deuda
    no los lee. El lactato sí (+1,270 mmol/L al minuto 60) y la frecuencia respiratoria también (+3,804 /min),
    porque la deuda produce lactato y la respiración lo lee. **La frecuencia de llegada se compra con un lactato que
    el caso no declara.**
    """
    import dataclasses
    anchors = ADAPTER.anchors(THE_CASE, POINT)
    probe = dataclasses.replace(anchors, intrinsic_sinus_rate=100.0, arrival_oxygen_debt=60.0,
                                declared={**dict(anchors.declared), "intrinsic_sinus_rate": "synthetic_probe",
                                          "arrival_oxygen_debt": "synthetic_probe"})
    course = sp.disease_course(ADAPTER, THE_CASE, POINT, anchors=probe)
    row = sp.cost(committed[THE_CASE], course)["by_observable"]
    for name in ("sbp", "dbp", "map", "crt_s", "spo2", "consciousness_level"):
        assert row[name]["identical"] is True, name
    assert row["lactate"]["delta_at_the_end"] == pytest.approx(1.2704, abs=1e-4)
    assert row["respiratory_rate"]["delta_at_the_end"] == pytest.approx(3.8041, abs=1e-4)
    assert row["pulse_rate_bpm"]["delta_at_arrival"] == pytest.approx(-11.6145, abs=1e-4)


def test_c2_el_deficit_de_volumen_no_puede_mover_la_llegada_y_si_mueve_el_curso_entero():
    """La dimensión 4b, y es la otra mitad de la respuesta al «¿a qué costo?».

    En el **minuto 0** la precarga declarada en cualquier punto de la banda de la familia no mueve **nada**: la
    presión de llegada está anclada por el caso y el pulso sinusal del núcleo no lee la precarga. A 60 minutos de
    hemorragia sí mueve el curso entero, y mucho. De modo que «explicar» la taquicardia de llegada con un déficit
    acumulado es imposible en la llegada y caro después.
    """
    row = sp.volume_deficit_probe(ADAPTER, THE_CASE, POINT)
    for witness in row["witnesses"]:
        assert witness["arrival"] == row["reference_arrival"], witness["witness"]
    lower = next(w for w in row["witnesses"] if w["witness"] == "band_lower")["cost"]["by_observable"]
    assert lower["pulse_rate_bpm"]["delta_at_arrival"] == 0.0
    assert lower["sbp"]["largest_absolute_delta"] < -10.0, "a 60 minutos la presión sí se separa"
    assert lower["crt_s"]["largest_absolute_delta"] > 0.5
    assert lower["consciousness_level"]["identical"] is False


def test_c3_el_silencio_de_la_precarga_no_es_neutral_y_cae_en_el_extremo_de_la_banda():
    """Hallazgo: el valor por omisión del perfil (0,5, PROVISIONAL) **es** el extremo superior de la banda del varón
    (0,2–0,5), el más compensado. No declarar no deja la cantidad en el medio: la deja en la esquina optimista.

    Y un segundo hallazgo, que apareció al medirlo y que es **exactamente** el principio del encargo: declarar 0,5
    explícitamente produce las 61 derivadas y los 61 estados **idénticos** y un **digesto distinto**, porque el
    digesto cubre `anchors.to_dict()`, es decir la **declaración**, y no sólo el resultado. El registro ya distingue
    «no declarado, resuelto por el valor por omisión del perfil» de «declarado por el caso con el mismo número». Eso
    es lo que se quiere: el valor se ejecuta, el estado se declara.
    """
    profile, band = ADAPTER.profile(POINT), _band(THE_CASE)
    assert profile.arrival_preload_fraction == pytest.approx(band.upper)
    row = sp.volume_deficit_probe(ADAPTER, THE_CASE, POINT)
    upper = next(w for w in row["witnesses"] if w["witness"] == "band_upper")["cost"]
    assert upper["identical_everywhere"] is True, "el extremo superior reproduce el curso comprometido entero"
    assert upper["digests_match"] is False, "y aun así el digesto se mueve, porque cubre la declaración"


def _band(case: str):
    from clinical_core import gi_reference as gi
    return gi.preload_band(case)


# -- D. la ruta conducida, con la enfermedad puesta ------------------------------------------------------------
def test_d1_el_curso_comprometido_sube_porque_el_canal_del_deficit_de_presion_ya_esta_vivo(committed):
    """La corrección material: **el núcleo ya sostiene y escala la compensación**, con la enfermedad puesta.

    No es que la compensación falte: está **referida a la llegada**. 124,0 → 129,4 /min en 60 minutos sin ninguna
    intervención, y el impulso pasa de 0 a 0,219 por el déficit de presión respecto de la llegada (ganancia 1,0).
    """
    row = committed[THE_CASE]
    hr = row["series"]["pulse_rate_bpm"]
    assert hr[0] == pytest.approx(124.0)
    assert hr[60] == pytest.approx(129.449, abs=1e-3)
    assert hr == sorted(hr), "la frecuencia no retrocede en ningún minuto"
    assert row["drive"][0] == 0.0 and row["drive"][60] == pytest.approx(0.2188, abs=1e-4)
    assert row["sympathetic_decay_tau_min"] == 5.0, "el comprometido es 5 min, no 15"


@pytest.mark.parametrize("tau", (2.0, 5.0, 15.0))
def test_d2_la_ruta_conducida_es_falsa_en_toda_la_banda_del_decaimiento(tau):
    """Sobre un paciente que **sí** sangra, y recorriendo la banda PROVISIONAL entera (2 / 5 / 15 min).

    Con el testigo del medio la frecuencia parte de 121,1, cae y termina en 85,5 /min a los 60 minutos de hemorragia
    no tratada. El extremo superior de la banda sólo lo retrasa: termina en el mismo sitio. De modo que inyectar la
    compensación en la llegada es clínicamente falso **sea cual sea** la constante, y no por la constante que se
    elija.
    """
    row = sp.conducted_arrival_course(ADAPTER, THE_CASE, POINT, witness="CENTER_REFERENCE", decay_tau_min=tau)
    hr = row["series"]["pulse_rate_bpm"]
    assert row["sympathetic_decay_tau_min"] == tau
    assert hr[0] == pytest.approx(121.102, abs=1e-3)
    assert hr[60] == pytest.approx(85.464, abs=1e-3)
    assert min(hr) < 90.0, "la taquicardia de llegada se pierde con la hemorragia corriendo"


def test_d3_la_ruta_sostenida_no_afirma_permanencia_nada_mas_tambien_tapa_la_senal_de_la_enfermedad(committed):
    """Y éste es el argumento nuevo contra la ruta sostenida, que el análisis anterior no tenía.

    Sostener el impulso de llegada no sólo afirma permanencia sin mecanismo: **enmascara la escalada que el propio
    núcleo produce**. El curso comprometido sube 5,4 /min en 60 minutos; el sostenido queda plano en 121,102 los 61
    minutos, de modo que el residente deja de ver que el paciente se está deteriorando.
    """
    row = sp.conducted_arrival_course(ADAPTER, THE_CASE, POINT, witness="CENTER_REFERENCE", hold=True)
    hr = row["series"]["pulse_rate_bpm"]
    assert len(set(round(value, 9) for value in hr)) == 1, "plana los 61 minutos"
    comprometido = committed[THE_CASE]["series"]["pulse_rate_bpm"]
    assert comprometido[60] - comprometido[0] == pytest.approx(5.449, abs=1e-3)
    assert hr[60] - hr[0] == 0.0
    coste = sp.cost(committed[THE_CASE], row)["by_observable"]
    for name in ("sbp", "map", "crt_s", "respiratory_rate", "lactate", "consciousness_level"):
        assert coste[name]["identical"] is True, name
