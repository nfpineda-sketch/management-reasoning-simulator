"""Las aserciones de la regeneración integral (encargo del 2026-12-20, punto 4).

Qué protegen: que las seis clases de intervención corran sobre los dos pacientes en UNA misma línea temporal con
las mismas variables; que la comparación diga la MAGNITUD del cambio y no sólo su dirección; que declarar el
lector del tono no mueva a quien no lo escribe; y que todo lo que la herramienta no representa falle cerrado.

Qué NO protegen: ningún valor de estas series está aprobado, calibrado ni validado clínicamente. La herramienta
lee la fisiología publicada; no elige parámetros, no escribe registros y no toca ``clinical_core/``.
"""
from __future__ import annotations

# Esta familia de pruebas sólo tiene sentido con el núcleo activo aceptado por la compuerta de linaje: mientras
# un sucesor está en certificación el núcleo activo es un CANDIDATE, la compuerta lo rechaza —y hace bien— y
# nada de esto puede correr. Se SALTAN en vez de fallar, para no ensuciar una certificación de nivel 3 con un
# fallo que no es un defecto sino el estado declarado de la enmienda.
#
# La condición es el ESTADO REAL del linaje, no una variable de entorno. Mientras lo fue, estas pruebas se
# saltaban en toda corrida que no declarara la vista previa, también con la enmienda ya certificada: 219
# pruebas que no corrían sin que nada lo dijera. Certificada la Enmienda 4 (2026-12-20) corren en cualquier
# corrida, con o sin el complemento de vista previa, y vuelven a saltarse solas en la certificación siguiente.
import pytest


# PHASE2_AMENDMENT_5: el porton va por MARCA y no por `skipif`, porque un `skipif` se evalua al importar el modulo y
# la vista previa de certificacion instala su parche despues: asi estas mediciones se saltaban tambien con la vista
# previa puesta. La garantia no cambia; la comprobacion vive en `conftest._lineage_gated_marker`.
pytestmark = pytest.mark.lineage_gated

import pytest

import test_gi_integral_regeneration as regen


def test_the_classes_are_the_ones_the_decision_asked_for():
    assert tuple(regen.CLASSES) == ("untreated", "crystalloid", "transfusion", "vasopressor", "combined",
                                    "uncontrolled_source", "resuscitated_only", "source_controlled")
    # Cada una dice qué significa, al lado de sus números y no en otro documento.
    assert set(regen.MEANS) == set(regen.CLASSES)
    assert all(regen.MEANS[name].strip() for name in regen.CLASSES)


def test_the_norepinephrine_is_named_apart_because_the_certified_mapping_has_no_intervention_for_it():
    # El texto de la orden de las clases con vasopresor no la nombra: el mapeo heredado la rechazaría.
    for name in regen.NOREPINEPHRINE:
        assert "norepinephrine" not in " ".join(regen.CLASSES[name].values()).lower()
    # Pero la comparación sí la reporta, junto a las de volumen: lo que la clase ordena se dice entero.
    for name in regen.NOREPINEPHRINE:
        assert "norepinephrine" in " ".join(regen._orders_of(name).values()).lower()


def test_the_writer_is_one_infusion_at_one_absolute_rate_with_the_ratified_constants():
    import runtime_tone_snapshot as snap
    writer = regen._writer("vasopressor")
    minute, rate = regen.NOREPINEPHRINE["vasopressor"]
    assert (writer.start_minute, writer.rate_mcg_min) == (minute, rate)
    assert writer.changes == ()                      # ni titulación ni suspensión: esta regeneración no las compara
    assert len(writer.orders) == 1 and writer.orders[0][0] == writer.id
    binding = dict(snap.BINDING)
    assert writer.half_effect_rate_mcg_min == binding["half_effect_rate_mcg_min"]
    assert (writer.onset_tau_min, writer.offset_tau_min) == (binding["onset_tau_min"], binding["offset_tau_min"])


def test_every_row_carries_the_same_variables_in_the_same_timeline():
    rows = regen.timeline("gi_bleed_57m", "crystalloid")
    assert [row["minute"] for row in rows] == list(regen.MINUTES)
    for row in rows:
        assert set(row) == {"minute", *regen.VARIABLES}


def test_the_comparison_reports_magnitude_and_not_only_direction():
    comparison = regen.comparison("gi_bleed_57m")
    for name, block in comparison["classes"].items():
        for variable in regen.VARIABLES:
            effect = block["effect"][variable]
            assert {"arrival", "at_120", "change_from_arrival"} <= set(effect)
            # Contra el curso sin tratar en todas menos en el propio curso sin tratar.
            assert ("change_against_untreated" in effect) == (name != "untreated")


def test_declaring_the_tone_reader_does_not_move_whoever_does_not_write_it():
    for case in regen.CASES:
        with_reader = regen.timeline(case, "untreated", tone_reader=True)
        without = regen.timeline(case, "untreated", tone_reader=False)
        assert with_reader == without


def test_a_class_that_carries_norepinephrine_has_no_reading_without_the_tone_reader():
    with pytest.raises(regen.NotPartOfTheRegeneration):
        regen.timeline("gi_bleed_57m", "vasopressor", tone_reader=False)


def test_the_uncontrolled_source_is_the_untreated_course_and_the_module_says_so():
    assert regen.CLASSES["uncontrolled_source"] == regen.CLASSES["untreated"] == {}
    assert regen.timeline("gi_bleed_57m", "uncontrolled_source") == regen.timeline("gi_bleed_57m", "untreated")
    # Y dice por qué: D6 es el candidato que lo cambiaría y no está cableado.
    assert "D6" in regen.MEANS["uncontrolled_source"]


def test_what_the_regeneration_does_not_run_fails_closed():
    for case, name in (("gi_bleed_57m", "source_control"), ("acs_61m", "untreated")):
        with pytest.raises(regen.NotPartOfTheRegeneration):
            regen.timeline(case, name)


def test_the_tool_writes_no_record_and_edits_no_core_source():
    import pathlib
    source = pathlib.Path(regen.__file__).read_text()
    assert "open(" not in source and "write_text" not in source
    # Alcanza el núcleo SÓLO por las capas de la Fase 3: ninguna línea de código lo importa.
    lineas = [line for line in source.splitlines() if line.startswith(("import ", "from ")) or "import " in line]
    assert not [line for line in lineas if "clinical_core" in line], lineas


def test_the_findings_name_what_was_not_regenerated():
    findings = regen.findings()
    assert findings["snapshot"] == "GI_ARRIVAL_DEVELOPMENT_SNAPSHOT_V1"
    assert "twenty review screens" in findings["not_regenerated"]
    assert set(findings["comparison"]) == set(regen.CASES)


# -- Lo que la regeneración MIDE, y es lo que la decisión pidió evaluar: magnitud, no sólo dirección -------------
def _at_120(case_id: str) -> dict:
    classes = regen.comparison(case_id)["classes"]
    return {name: block["effect"] for name, block in classes.items()}


def test_the_vasopressor_alone_buys_pressure_and_loses_perfusion_in_every_other_variable():
    """El hallazgo más fuerte de la regeneración, y es el correcto: en los DOS pacientes el vasopresor sin volumen
    y sin capacidad de transporte sube la presión y empeora TODO lo demás respecto de no hacer nada."""
    for case in regen.CASES:
        effect = _at_120(case)["vasopressor"]
        assert effect["map"]["change_against_untreated"] > 5          # compra presión
        for variable in ("output_rel", "delivery_rel"):               # a costa del gasto y de la entrega
            assert effect[variable]["change_against_untreated"] < -0.08
        assert effect["debt"]["change_against_untreated"] > 17         # y la deuda acumulada EMPEORA
        assert effect["lactate"]["change_against_untreated"] > 0.4
        assert effect["crt_s"]["change_against_untreated"] > 0.4       # el relleno capilar lo dice en la cama


def test_the_transfusion_is_the_only_class_that_reverses_the_debt_and_by_how_much():
    for case, floor in (("gi_bleed_57m", 100.0), ("gi_bleed_72f", 70.0)):
        effect = _at_120(case)["transfusion"]
        assert effect["debt"]["change_against_untreated"] < -floor
        assert effect["debt"]["change_from_arrival"] < 0               # por debajo de la deuda de LLEGADA
        assert 1.7 < effect["hb"]["change_from_arrival"] < 2.0         # dos unidades, ~0,9 g/dL cada una


def test_one_litre_of_crystalloid_changes_almost_nothing_at_two_hours():
    """Dirección correcta y magnitud casi nula: a las dos horas el litro de salino deja la deuda a menos de un
    punto de la del curso sin tratar. Queda declarado como hallazgo, no como acierto."""
    for case in regen.CASES:
        effect = _at_120(case)["crystalloid"]
        assert 0 < effect["map"]["change_against_untreated"] < 2
        assert abs(effect["debt"]["change_against_untreated"]) < 1
        assert effect["hb"]["change_from_arrival"] < 0                 # y diluye


def test_adding_the_vasopressor_to_the_transfusion_gives_more_pressure_and_a_worse_debt():
    """Lo que la comparación conjunta deja ver y una sola clase no: la combinación es la mejor en presión y la
    SEGUNDA en deuda y en relleno capilar, detrás de la transfusión sola. Hallazgo abierto."""
    for case in regen.CASES:
        effect = _at_120(case)
        assert effect["combined"]["map"]["at_120"] > effect["transfusion"]["map"]["at_120"]
        assert effect["combined"]["debt"]["at_120"] > effect["transfusion"]["debt"]["at_120"]
        assert effect["combined"]["crt_s"]["at_120"] > effect["transfusion"]["crt_s"]["at_120"]


def test_consciousness_separates_none_of_the_six_classes_in_either_patient():
    """El hallazgo negativo: en las 112 filas de la regeneración la consciencia vale 0. Ninguna intervención, ni la
    combinación, ni el deterioro sin control de la fuente la mueven. Es el canal neurológico de E4, ahora medido
    también BAJO intervención."""
    filas = [row for case in regen.CASES for name in regen.CLASSES
             for row in regen.timeline(case, name)]
    assert len(filas) == len(regen.CASES) * len(regen.CLASSES) * len(regen.MINUTES) == 112
    assert {row["consciousness_level"] for row in filas} == {0}


def test_the_respiratory_rate_separates_the_classes_far_less_than_the_debt_does():
    """La saturación del techo que D2 midió, vista ahora entre clases: a los 120 minutos la FR separa a las seis
    clases por menos de 8 /min mientras la deuda las separa por más de 90."""
    for case in regen.CASES:
        effect = _at_120(case)
        rango = lambda v: (max(effect[n][v]["at_120"] for n in effect) - min(effect[n][v]["at_120"] for n in effect))
        assert rango("respiratory_rate") < 8
        assert rango("debt") > 90


# -- La recuperación posterior al control de la fuente, y lo que D6 llenaría -------------------------------------
def _what_the_endoscopy_changes(case_id: str) -> dict:
    """La diferencia entre reanimar con y sin la interconsulta: todo lo demás es idéntico, así que lo que cambia es
    la endoscopia y nada más."""
    sin = {row["minute"]: row for row in regen.timeline(case_id, "resuscitated_only")}
    con = {row["minute"]: row for row in regen.timeline(case_id, "source_controlled")}
    final = regen.MINUTES[-1]
    return {variable: round(con[final][variable] - sin[final][variable], 4) for variable in regen.VARIABLES}


def test_the_endoscopy_happens_for_the_man_and_moves_almost_nothing():
    """Hallazgo material. El control DEFINITIVO de la fuente ocurre al minuto 60 y a los 120 deja la deuda, la
    hemoglobina, la frecuencia respiratoria y el lactato EXACTAMENTE iguales."""
    assert any(type(c).__name__ == "EndoscopicHemostasis"
               for c in regen.course("gi_bleed_57m", "source_controlled"))
    cambio = _what_the_endoscopy_changes("gi_bleed_57m")
    assert cambio["map"] == pytest.approx(1.9, abs=0.2)             # lo poco que sí mueve
    assert cambio["hr"] == pytest.approx(-1.11, abs=0.2)
    assert cambio["crt_s"] == pytest.approx(-0.148, abs=0.02)
    for variable in ("debt", "hb", "respiratory_rate", "lactate", "consciousness_level"):
        assert cambio[variable] == 0.0, variable                     # y lo que no mueve en absoluto


def test_the_endoscopy_never_happens_for_the_woman_with_the_same_orders():
    """Hallazgo material, y es del motor heredado, no del núcleo: con las MISMAS órdenes la mujer de 72 años no
    recibe contribuidor de hemostasia ninguno, porque la condición del motor no se cumple en el horizonte. Por eso
    sus diferencias son cero exactas en las doce variables."""
    assert not any(type(c).__name__ == "EndoscopicHemostasis"
                   for c in regen.course("gi_bleed_72f", "source_controlled"))
    assert set(_what_the_endoscopy_changes("gi_bleed_72f").values()) == {0.0}


def test_the_module_says_what_d6_would_add_and_why_it_is_not_wired():
    said = regen.what_d6_would_add()
    assert "partial control" in said["what_has_no_expression"]
    assert "rebleeding" in said["what_has_no_expression"]
    assert "clinical_core" in said["what_wiring_d6_would_take"]      # es una enmienda del núcleo, no un parámetro
    assert "clinical_source_control.py" in said["d6_candidate"]
