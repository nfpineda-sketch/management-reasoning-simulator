"""FD-PACK-01: que el paquete de revisión docente es DERIVADO de lo medido, y que no puede leerse como una pauta.

Qué protegen estas pruebas.

* El documento publicado es, byte por byte, lo que genera el código. Si una medición cambia, el documento cambia
  con ella o esta prueba falla en voz alta.
* La huella de lo medido está fijada, y cambia cuando cambia una medición —no cuando cambia el commit—.
* El cuerpo está en el lenguaje de la clínica: ni un campo del registro, ni un digesto, ni un código de
  procedencia, ni una constante en inglés. Los diccionarios de idioma se comprueban por **cobertura**: un valor sin
  palabra en español hace fallar la prueba en vez de salir en el documento.
* **La sección de las decisiones no contiene ninguna de las órdenes que se jugaron.** Es la guarda central: la
  lista de lo ordenado vive donde es una medición y no donde podría leerse como lo que había que hacer.
* Lo único que el paquete dice de un comportamiento sale de una tabla cerrada de cuatro frases, y cada mención de
  una palabra de juicio en todo el módulo está fijada una por una: todas son negaciones.
* Las trayectorias están **jugadas**, no descritas: cada una tiene sus órdenes ejecutadas, su reloj y su limitación
  vacía, y el control es el turno que el lector no reconoce, que sí la trae.

Cada aserción lleva su control negativo.
"""
import ast
import json
import pathlib
import re

import pytest

import test_competency_e2e_chain as e2e
import test_faculty_case_package as pk

ROOT = pathlib.Path(__file__).resolve().parent
PACKAGES = pk.packages()
BY_SET = {item["set_id"]: item for item in PACKAGES}
DOCUMENT = (ROOT / pk.DOCUMENT).read_text(encoding="utf-8")
SOURCE = (ROOT / "test_faculty_case_package.py").read_text(encoding="utf-8")

#: La huella de lo que cada paquete ENSEÑA, fijada. Cambia cuando cambia una medición, no cuando cambia el commit.
#: Repinchadas el 2026-12-23 por la PROMOCIÓN de la Enmienda 5: la medición del paquete lleva la compuerta del
#: núcleo común, cuya condición del linaje pasó a cumplirse, y la huella la sigue, que es para lo que está. La
#: del edema no se movió, porque a esa familia no se le hace la pregunta. Valor anterior de GI:
#: b08c353b0ae5ee2794178073a72c0836e1c82310924e265f42279a8b295984f3.
# ADAPTADAS el 2026-12-31 (`TD-900`). Antes: `E2E-R1-04-PULMONARY-EDEMA` →
# `8b8180d2ac250ab6e6d3abddb2161d0c2dabb4e1b5458b2b33b72844d04b6383`, `E2E-R2-01-GI-BLEED` →
# `e6431f4bf405196844a2ca8e7dc7b1b54ce596f4769710c7d6b41731e760e606`. Cambiaron DOS mediciones y están dichas, que es
# lo que la huella existe para obligar: (1) la lectura del curso con el residente EN SILENCIO pasó de 1 observado y 2
# «el encuentro ofreció la ocasión y el registro no guarda nada ahí» a **0 y 3** --el comportamiento que se conservaba
# por `action.orders` dejó de conservarse--, y el inciso de la prosa, que estaba escrito a mano y nombraba a ese uno,
# pasa a depender del número; (2) el ejemplo citado en la sección 7 es otro, porque el curso de origen lleva otro
# razonamiento expresado. Ninguna de las dos es fisiología: `test_d1` sigue comprobando que la presentación lleva el
# arribo que el motor produjo, y `test_d3_control` que la huella sigue a la medición. El documento se regeneró con su
# propio escritor (`python3.11 test_faculty_case_package.py`) y nunca a mano. Por qué el silencio perdió esa evidencia
# está medido y NO rastreado a su origen: queda abierto en `TD-900`.
# REPINCHADA el 2027-01-01 (`TD-2550`) por la **certificación técnica de la octava enmienda** (apartado 4 del mandato,
# corrida 53053992665). Antes: `E2E-R2-01-GI-BLEED` →
# `ca980ea28f044ee892b32d88e85a24a0b13052bad166793f0cd82c197a9376b5`. La del edema **no se movió**, porque a esa
# familia no se le hace la pregunta. Qué medición cambió, medida campo por campo y no supuesta: **una sola**, y es
# `physiology.common_core`, la compuerta del núcleo común. Con la configuración de DESARROLLO que el arnés suministra
# pasa de cerrada por la condición del linaje a **abierta**, 10 de 10 condiciones y ninguna que falle. Lo que **no**
# cambió: con la configuración ORDINARIA --la de la aplicación-- sigue cerrada, 6 de 10, retenida por las cuatro
# banderas del entorno de desarrollo (`authority_flag`, `approved_snapshot`, `environment`,
# `explicit_development_grant`); las seis cosas que al paquete le faltan siguen siendo las mismas seis, firma docente
# y decisión del piloto incluidas; ninguna trayectoria ganó ni perdió limitaciones; y ninguna cifra de fisiología se
# movió. No es fisiología y no es integración efectiva: `test_d1` sigue comprobando que la presentación lleva el
# arribo que el motor produjo, y `test_d3_control` que la huella sigue a la medición. El documento se regeneró con su
# propio escritor (`python3.11 test_faculty_case_package.py`) y nunca a mano.
PINNED_FINGERPRINTS = {
    "E2E-R1-04-PULMONARY-EDEMA": "968408ea9b3af33b552cfb23435baef9b9d304d5446059628cf18141a2a88328",
    "E2E-R2-01-GI-BLEED": "0ff0fdd63132166244db17f205218a734b74a56665edfde3e670a3b59d29ec85",
}

#: Vocabulario del repositorio que el CUERPO del documento no puede llevar. El apéndice sí: para eso está.
REPOSITORY_WORDS = (
    "reassessment.timing", "reassessment.resident", "action.orders", "expected_by_resident",
    "reasoning.problem_representation", "available_information", "trace_digest", "events_digest",
    "OBSERVED", "MODEL_DERIVED", "RESIDENT_EXPRESSED", "NOT_EXPRESSED", "AUTHORED", "UNKNOWN",
    "NOT_OBSERVED_DESPITE_AN_OPPORTUNITY", "NOT_ASSESSABLE_IN_THIS_ENCOUNTER", "INSUFFICIENT_INFORMATION",
    "THE_FACULTY_SIGNATURE", "THE_CLINICAL_AUTHORSHIP", "CURRICULAR_REVIEW_PASSED", "CLINICALLY_VALIDATED",
    "THE_TWO_FRAMEWORK_APPROVALS", "THE_PILOT_DECISION", "transition_fallback", "not_reviewed", "phase2_digest",
)


def _body() -> str:
    """El cuerpo del documento: las dos páginas, sin la cabecera ni el apéndice técnico."""
    head, _, rest = DOCUMENT.partition("\n---\n")
    body, _, _appendix = rest.partition("\n---\n\n## Apéndice técnico")
    assert body.strip(), "el documento no tiene cuerpo entre la cabecera y el apéndice"
    for title in pk.CASE_TITLE.values():
        assert f"## {title}" in body, f"el corte del cuerpo se comió la página de «{title}»"
    assert "## Apéndice técnico" not in body and "**Qué es.**" not in body
    return body


def judgment_mentions(text: str) -> list:
    """Cada cadena del módulo donde aparece una palabra de juicio, con la palabra. Se fijan una por una."""
    found = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            lowered = node.value.lower()
            for word in e2e.JUDGMENT_WORDS:
                if word in lowered:
                    found.append((word, " ".join(node.value.split())[:60]))
    return sorted(set(found))


# == el paquete es derivado ========================================================================================
@pytest.mark.real_core_lineage
def test_d1_the_published_document_is_exactly_what_the_code_generates():
    assert DOCUMENT == pk.render_all(), (
        "el documento publicado no es el que genera el código: regenéralo con "
        "`python3 test_faculty_case_package.py`, y mira qué medición cambió")


def test_d2_control_the_comparison_is_not_vacuous_the_document_carries_the_measured_values():
    """Control: que los bytes coincidan no serviría si el documento no llevara las cifras medidas."""
    for built in PACKAGES:
        arrival = {item["field"]: item["value"] for item in
                   built["sections"]["1_presentacion_inicial"]["room_on_arrival"]}
        engine = dict(e2e.play(built["case_id"], e2e.by_id(built["set_id"]).turns[:1])["arrival"])
        assert arrival["sbp"] == engine["sbp"] and arrival["hr"] == engine["hr"], \
            "la presentación no lleva el arribo que el motor produjo"
        assert f"presión sistólica {arrival['sbp']} mmHg" in DOCUMENT
        assert f"frecuencia cardíaca {arrival['hr']} /min" in DOCUMENT
    # y un valor que nadie midió no está en el documento
    assert "presión sistólica 999 mmHg" not in DOCUMENT


def test_d3_the_fingerprint_is_pinned_and_measures_only_what_the_package_shows():
    for built in PACKAGES:
        assert pk.measurement_fingerprint(built) == PINNED_FINGERPRINTS[built["set_id"]], (
            f"cambió una medición de {built['set_id']}: mira qué sección la lleva antes de volver a fijar la huella")
        assert f"`{PINNED_FINGERPRINTS[built['set_id']]}`" in DOCUMENT


def test_d3_control_a_changed_measurement_changes_the_fingerprint(monkeypatch):
    """Control: si la huella no siguiera a la medición, fijarla no protegería nada."""
    before = pk.measurement_fingerprint(BY_SET[e2e.EDEMA.id])
    courses = tuple(pk.COURSES[e2e.EDEMA.id])
    changed = courses[:-1] + (pk.Course(courses[-1].id, courses[-1].why,
                                        "Apply CPAP 10 cm H2O. Reassess in 20 minutes."),)
    monkeypatch.setitem(pk.COURSES, e2e.EDEMA.id, changed)
    after = pk.measurement_fingerprint(pk.package(e2e.EDEMA))
    assert after != before, "la huella no siguió a la medición"
    # Y lo que NO cambia la huella es lo que no cambia la medición: doblar la dosis del diurético deja la misma
    # lectura de la sala a los diez minutos. Medido, no supuesto, y por eso no sirve como control.
    same = courses[:-1] + (pk.Course(courses[-1].id, courses[-1].why,
                                     "Give furosemide 80 mg intravenously. Reassess in 10 minutes."),)
    monkeypatch.setitem(pk.COURSES, e2e.EDEMA.id, same)
    assert pk.measurement_fingerprint(pk.package(e2e.EDEMA)) == before


def test_d4_two_renders_give_the_same_bytes():
    assert pk.render_all() == pk.render_all()


# == el lenguaje es el de la clínica ===============================================================================
def test_l1_the_body_carries_no_repository_vocabulary():
    body = _body()
    found = sorted({word for word in REPOSITORY_WORDS if word in body})
    assert found == [], f"el cuerpo del documento lleva vocabulario del repositorio: {found}"
    assert re.search(r"\b[0-9a-f]{64}\b", body) is None, "el cuerpo lleva un digesto"
    # y el apéndice SÍ lleva el detalle técnico: para eso está
    assert re.search(r"\b[0-9a-f]{64}\b", DOCUMENT) is not None


def test_l1_control_the_scan_would_catch_it():
    """Control: la búsqueda encuentra el vocabulario cuando está."""
    assert [word for word in REPOSITORY_WORDS if word in "la evidencia está en action.orders"] == ["action.orders"]


def test_l2_every_table_of_language_covers_what_the_package_uses():
    for built in PACKAGES:
        sections = built["sections"]
        for item in sections["1_presentacion_inicial"]["room_on_arrival"]:
            assert item["field"] in pk.FIELD_LABEL
        for course in sections["4_trayectorias_alternativas"]["courses"]:
            for name in course["ordered"] + course["not_carried_out"]:
                assert name in pk.CLASS_LABEL, f"la clase {name} saldría con su nombre técnico"
            for moved in course["moved"]:
                assert moved["field"] in pk.FIELD_LABEL
                for side in ("from", "to"):
                    if isinstance(moved[side], str):
                        assert moved[side] in pk.VALUE_LABEL, f"el valor {moved[side]!r} saldría en inglés"
        for item in sections["7_evidencia_capturada"]["behaviors"]:
            assert item["state"] in pk.STATE_SENTENCE
        for code in built["missing"]["six"]:
            assert code in pk.MISSING_LABEL, f"la falta {code} saldría con su código"
        assert built["case_id"] in pk.CASE_TITLE


@pytest.mark.parametrize("table, key, what", [
    (pk.CLASS_LABEL, "niv", "la clase de orden"),
    (pk.FIELD_LABEL, "spo2", "el campo"),
    (pk.VALUE_LABEL, "Alert", "el valor"),
    (pk.MISSING_LABEL, "CLINICALLY_VALIDATED", "la falta"),
])
def test_l2_control_a_missing_word_fails_loudly(monkeypatch, table, key, what):
    """Control: si faltara una palabra, el paquete falla en vez de sacar el nombre técnico."""
    reduced = {name: value for name, value in table.items() if name != key}
    monkeypatch.setattr(pk, [name for name in dir(pk) if getattr(pk, name, None) is table][0], reduced)
    with pytest.raises(pk.PackageError) as problem:
        pk.render_all()
    assert key in str(problem.value) and "nombre técnico" in str(problem.value)


# == la sección de las decisiones nunca es una pauta ===============================================================
def test_g1_the_decisions_section_contains_none_of_the_orders_that_were_played():
    """La guarda central del paquete."""
    for built in PACKAGES:
        fifth = json.dumps(built["sections"]["5_decisiones_que_ofrece_observar"], ensure_ascii=False).lower()
        for course in built["sections"]["4_trayectorias_alternativas"]["courses"]:
            for name in course["ordered"]:
                assert pk.CLASS_LABEL[name].lower() not in fifth, \
                    f"la sección de las decisiones nombra {name}: se leería como lo que había que hacer"
        words = set(re.findall(r"[a-z]{4,}", fifth))
        for course in pk.COURSES[built["set_id"]]:
            # La cláusula de reevaluación se quita: no es una intervención, y la competencia habla de reevaluar
            # con sus propias palabras («the variables and the time they choose to reassess»). Lo que esta guarda
            # busca es que no se repita la INTERVENCIÓN ordenada.
            intervention = re.sub(r"Reassess in \d+ minutes\.", "", course.text)
            for word in re.findall(r"[A-Za-z]{5,}", intervention):
                assert word.lower() not in words, f"la sección de las decisiones repite la orden: {word}"


def test_g1_control_the_guard_bites_when_an_order_is_put_there():
    """Control: la guarda encuentra una orden cuando está, por la clase y por la palabra de la intervención.

    Y lo comprueba DESPUÉS de quitar la cláusula de reevaluación, que es lo único que la guarda perdona: si una
    intervención se colara, se vería.
    """
    tampered = json.dumps({"what": "dar cristaloide y concentrado de hematíes, y furosemide 40 mg"},
                          ensure_ascii=False).lower()
    assert pk.CLASS_LABEL["blood"].lower() in tampered and pk.CLASS_LABEL["fluid"].lower() in tampered
    words = set(re.findall(r"[a-z]{4,}", tampered))
    intervention = re.sub(r"Reassess in \d+ minutes\.", "",
                          "Give furosemide 40 mg intravenously. Reassess in 10 minutes.")
    caught = [word for word in re.findall(r"[A-Za-z]{5,}", intervention) if word.lower() in words]
    assert caught == ["furosemide"], f"la guarda no encontró la intervención: {caught}"


def test_g2_the_decisions_section_always_carries_its_three_warnings():
    for built in PACKAGES:
        fifth = built["sections"]["5_decisiones_que_ofrece_observar"]
        assert list(fifth["warnings"]) == list(pk.DECISION_WARNINGS) and len(pk.DECISION_WARNINGS) == 3
        for warning in pk.DECISION_WARNINGS:
            assert f"> {warning}" in DOCUMENT, "los avisos van en el documento, no sólo en la estructura"
        assert "decisión docente" in fifth["faculty_decision"]
    text = " ".join(pk.DECISION_WARNINGS).lower()
    assert "oportunidad de observar" in text and "no son respuestas que se esperen" in text
    assert "no son criterios de aprobación" in text and "no es desempeño insuficiente" in text


def test_g3_what_the_package_says_about_a_behavior_comes_from_a_closed_table_of_four():
    """Estructural, no léxico: ninguna frase libre puede colarse como veredicto de un comportamiento."""
    assert set(pk.STATE_SENTENCE) == set(e2e.cb.STATES) if hasattr(e2e, "cb") else True
    import curricular_behaviors as cb
    assert set(pk.STATE_SENTENCE) == set(cb.STATES)
    for built in PACKAGES:
        for item in built["sections"]["7_evidencia_capturada"]["behaviors"]:
            assert item["says"] == pk.STATE_SENTENCE[item["state"]]
            assert item["says"] in DOCUMENT
    # y ninguna de las cuatro frases lleva una palabra de juicio
    for sentence in pk.STATE_SENTENCE.values():
        assert judgment_mentions(f"x = {sentence!r}") == [], sentence


def test_g4_every_judgment_word_in_the_module_is_a_pinned_negation():
    """Las seis menciones son negaciones, fijadas una por una: una afirmativa nueva no pasa inadvertida."""
    # Las siete, una por una, y todas son NEGACIONES: el docstring que dice que el paquete nunca puede ser
    # una pauta de respuesta correcta; la cabecera, que dice que no puntúa nada y que la lectura no lleva
    # puntaje ni nivel; y el apéndice, que dice que esta línea va sin puntaje, ranking ni tabla de
    # posiciones. Una mención afirmativa nueva no estaría aquí y la prueba fallaría.
    pinned = {
        ('correct', 'FD-PACK-01: el PAQUETE DE REVISIÓN DOCENTE de los dos casos '),
        ('puntaje', '# Paquete de revisión docente · dos casos orientados a compe'),
        ('puntaje', '--- ## Apéndice técnico Para quien quiera comprobar una cifr'),
        ('puntaje', 'Una lectura de lo que el registro puede sostener. No es una '),
        ('puntúa', '# Paquete de revisión docente · dos casos orientados a compe'),
        ('ranking', '--- ## Apéndice técnico Para quien quiera comprobar una cifr'),
        ('tabla de posiciones', '--- ## Apéndice técnico Para quien quiera comprobar una cifr'),
    }
    assert set(judgment_mentions(SOURCE)) == pinned, (
        "cambió dónde el módulo menciona una palabra de juicio: comprueba que la mención nueva es una NEGACIÓN "
        "antes de fijarla")


def test_g4_control_an_affirmative_judgment_is_not_pinned():
    """Control: una frase afirmativa nueva aparece en la medición y no está entre las fijadas."""
    found = judgment_mentions('x = "el desempeño del residente fue satisfactorio"')
    assert found and found[0][0] == "satisfactori"


def test_g5_the_package_carries_no_total_and_no_score():
    for built in PACKAGES:
        assert e2e.total_problems(built) == []
    assert "puntaje global" not in DOCUMENT.lower() and "nivel alcanzado" not in DOCUMENT.lower()


# == las trayectorias están jugadas ================================================================================
def test_t1_every_course_is_played_with_real_orders_a_real_clock_and_no_limitation():
    for built in PACKAGES:
        courses = built["sections"]["4_trayectorias_alternativas"]["courses"]
        assert len(courses) == len(pk.COURSES[built["set_id"]]) >= 5
        assert [item["id"] for item in courses] == [item.id for item in pk.COURSES[built["set_id"]]]
        assert sum(1 for item in courses if item["is_the_measured_chain"]) == 1
        for item in courses:
            assert item["ordered"], f"{item['id']} no ejecutó ninguna orden"
            assert item["not_carried_out"] == [], f"{item['id']} dejó una orden sin ejecutar"
            assert item["minutes"] > 0, f"{item['id']} no movió el reloj"
            assert item["limitations"] == [], f"{item['id']} trae una limitación del simulador"
        # y cada curso da un resultado distinto del de esperar: la tabla no es una fila repetida cinco veces
        waiting = next(item for item in courses if item["ordered"] == ["reassessment"])
        distinct = {json.dumps(item["moved"], sort_keys=True) for item in courses}
        assert len(distinct) >= 3, "los cursos no se distinguen entre sí"
        assert waiting["moved"], "el curso de esperar tampoco está escrito: el motor lo movió"


def test_t1_control_a_course_the_reader_does_not_recognise_does_carry_a_limitation():
    """Control: que las limitaciones estén vacías significa algo porque pueden no estarlo."""
    said = e2e.unreadable_decision(e2e.EDEMA)
    assert said["limitations_of_the_turn"] == ["unrecognized_order"]


def test_t2_the_package_declares_what_is_not_built():
    for built in PACKAGES:
        not_built = built["sections"]["4_trayectorias_alternativas"]["not_built"]
        assert "no está construido" in not_built and "control definitivo de la causa" in not_built
        assert not_built in DOCUMENT
    assert "trayectoria descrita y no jugada" in DOCUMENT


def test_t3_a_class_outside_the_declared_actions_is_named_as_what_it_is():
    """La noradrenalina no es una acción definitiva declarada de la hemorragia, y el paquete lo dice."""
    gi = BY_SET[e2e.GI.id]["sections"]["4_trayectorias_alternativas"]
    assert "norepinephrine" in gi["ordered_outside_the_declared_actions"]
    assert "norepinephrine" not in gi["modelled_actions"]
    assert "aunque no estén entre las acciones definitivas que declara" in DOCUMENT
    edema = BY_SET[e2e.EDEMA.id]["sections"]["4_trayectorias_alternativas"]
    assert edema["ordered_outside_the_declared_actions"] == [], \
        "el edema no usa ninguna clase fuera de las que declara, y la frase no debe aparecer para él"


def test_t4_where_the_described_situation_appears_is_measured_and_not_asserted():
    """La presión sube y ni la frecuencia ni el relleno la siguen: se mide sobre lo jugado."""
    gi = BY_SET[e2e.GI.id]
    found = gi["sections"]["5_decisiones_que_ofrece_observar"]["pressure_without_flow_in_courses"]
    assert found == ["F"], f"cambió dónde aparece ese patrón: {found}"
    course = next(item for item in gi["sections"]["4_trayectorias_alternativas"]["courses"] if item["id"] == "F")
    moved = {item["field"]: item["direction"] for item in course["moved"]}
    assert moved["sbp"] == "rose" and moved["hr"] != "fell" and moved["crt"] != "fell"
    assert "aparece en el curso F" in DOCUMENT
    # control: el curso A sube la presión Y el relleno la sigue, así que no entra en la lista
    other = next(item for item in gi["sections"]["4_trayectorias_alternativas"]["courses"] if item["id"] == "A")
    following = {item["field"]: item["direction"] for item in other["moved"]}
    assert following["sbp"] == "rose" and following["crt"] == "fell" and "A" not in found


# == las fronteras =================================================================================================
def test_f1_the_package_reaches_no_screen_no_common_core_and_no_model():
    names = ("test_faculty_case_package", "test_phase3_faculty_case_package")
    importers = []
    for path in sorted(ROOT.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        text = path.read_text(encoding="utf-8")
        if any(re.search(rf"\b(?:import|from)\s+{name}\b", text) for name in names):
            importers.append(path.name)
    assert importers == [], f"un módulo de la aplicación importa este paquete: {importers}"
    for name in names:
        tree = ast.parse((ROOT / f"{name}.py").read_text(encoding="utf-8"))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module)
        assert not [item for item in imported if item.split(".")[0] == "clinical_core"]
        for forbidden in ("anthropic", "openai", "ai_client", "ai_analysis", "llm"):
            assert not [item for item in imported if forbidden in item.lower()]


def test_f2_the_package_says_it_is_a_document_and_not_a_screen():
    for built in PACKAGES:
        assert built["what_it_is"] == pk.WHAT_IT_IS
        assert built["state"] == pk.PROPOSED
        assert built["missing"]["usable_with_residents"] is False
        assert built["deterministic"] == {"model_calls": 0, "random": False, "clock": False, "seed": e2e.SEED}
    assert "No es una pantalla" in DOCUMENT
    import curricular_registry as cr
    assert cr.approval_of(e2e.program()) == cr.NOT_APPROVED, "el marco sigue sin aprobar después de todo esto"


def test_f3_the_package_does_not_read_the_cases_authored_faculty_fields():
    """`faculty.management_focus` al lado de «las decisiones» sería la confusión que este paquete evita."""
    for built in PACKAGES:
        assert list(built["sections"]["1_presentacion_inicial"]["not_read_from_the_case"]) == \
            list(pk.NOT_READ_FROM_THE_CASE)
        case = pk._case(built["case_id"])
        focus = str(dict(case.get("faculty") or {}).get("management_focus") or "")
        diagnosis = str(dict(case.get("faculty") or {}).get("diagnosis") or "")
        assert focus and diagnosis, "este caso sí lleva esos campos: por eso la prueba significa algo"
        assert focus not in DOCUMENT and diagnosis not in DOCUMENT


# == que quepa de una lectura ======================================================================================
#: El presupuesto de una página. No es una tolerancia de una medición: es lo que el encargo pide de la forma.
MAX_LINES_PER_PAGE, MAX_WORDS_PER_PAGE = 60, 1600


def test_s1_each_page_fits_a_reading():
    for built in PACKAGES:
        page = pk.render(built)
        lines, words = len(page.splitlines()), len(page.split())
        assert lines <= MAX_LINES_PER_PAGE, f"{built['set_id']}: {lines} líneas"
        assert words <= MAX_WORDS_PER_PAGE, f"{built['set_id']}: {words} palabras"
        assert page.count("\n|") <= 12, "una tabla de muchas filas no cabe de una lectura"
    # y la sección compartida es corta de verdad
    shared = pk.render_missing(PACKAGES)
    assert len(shared.splitlines()) <= 20


def test_s1_control_the_budget_is_not_vacuous():
    """Control: el presupuesto aprieta. El documento entero no cabría en él, y por eso se parte en páginas."""
    assert len(DOCUMENT.split()) > MAX_WORDS_PER_PAGE
    assert len(pk.render_all().splitlines()) > MAX_LINES_PER_PAGE


def test_s2_the_six_missing_are_said_once_because_none_of_them_is_about_one_case():
    shared = pk.render_missing(PACKAGES)
    assert shared in DOCUMENT
    for built in PACKAGES:
        page = pk.render(built)
        for code in built["missing"]["six"]:
            assert pk.MISSING_LABEL[code] not in page, "las faltas no se repiten en cada página"
    # cada una aparece exactamente una vez en todo el documento
    for code in PACKAGES[0]["missing"]["six"]:
        assert DOCUMENT.count(pk.MISSING_LABEL[code]) == 1


def test_s2_control_a_case_specific_missing_would_force_it_back_per_case(monkeypatch):
    """Control: si los dos casos dejaran de compartir las faltas, la sección compartida se niega a mentir."""
    other = json.loads(json.dumps(PACKAGES[1]))
    other["missing"]["six"] = list(other["missing"]["six"])[:-1]
    with pytest.raises(pk.PackageError):
        pk.render_missing([PACKAGES[0], other])
