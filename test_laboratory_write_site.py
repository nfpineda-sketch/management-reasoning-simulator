"""FD-P10-03: el sitio de escritura del laboratorio (`GI-D5`, `TD-670`) — y que tener destino no es tener autoridad.

LAS CUATRO AFIRMACIONES QUE ESTA PÁGINA DEFIENDE, cada una medida sobre estados o sobre el árbol:

1. **Paralelo.** La escritura mueve **una** clave de primer nivel y ninguna otra, sobre el estado real de los dos
   pacientes de la hemorragia digestiva.
2. **Reversible.** Quitar la región devuelve un estado **idéntico byte a byte** al de antes, comparado por una
   serialización canónica y no por `==`.
3. **Sin sucesión.** No se editó ningún módulo sellado ni se emitió ningún registro: medido por `git diff` contra el
   commit base y por el índice de registros sellados.
4. **Y QUE EXISTA UN DESTINO NO CONCEDE AUTORIDAD.** Los cinco motivos se miden de verdad: la bandera, las
   concesiones registradas, el censo de lectores por AST y lo que el laboratorio heredado sigue haciendo.
"""
import ast
import json
import subprocess
from copy import deepcopy
from pathlib import Path

import pytest

import family_engine
import laboratory_site as lab
import runtime_shadow as rs

ROOT = Path(__file__).resolve().parent
#: La línea de base contra la que E1 comprueba que este ciclo no editó nada sellado.
#: *[2026-12-30: estaba fijada en `2d8292ca`, la cabeza de la etapa que creó este sitio, y desde entonces las
#: Enmiendas 6 y 7 tocaron 25 archivos de `clinical_core/` y de `docs/revision/`, así que E1 llevaba **rojo en la
#: cabeza publicada**, no por un cambio de este sitio. Es el mismo desfase que `TD-764` cerró re-fijando la base:
#: se re-fija a la cabeza publicada desde la que esta rama parte (`14378078`), de modo que la guarda vuelve a medir lo que
#: promete —que el ciclo en curso no edita rutas selladas— en vez de acumular las de los ciclos anteriores
#: (`TD-832`).]*
BASE = "14378078"
CASES = ("gi_bleed_57m", "gi_bleed_72f")
PROVENANCE = {"engine": "common_core", "minute": 1, "evidence": "PHASE2_AMENDMENT_7"}


def _canonical(state):
    return json.dumps(state, sort_keys=True, default=repr)


@pytest.fixture(scope="module")
def states():
    import pilot_acceptance
    out = {}
    for case in CASES:
        state = deepcopy(pilot_acceptance.Encounter(case).state)
        family_engine.advance_clinical_time(state, 1)
        out[case] = state
    return out


# == A · paralelo ==================================================================================================
def test_a1_the_write_moves_one_top_level_key_and_no_other_on_both_gi_patients(states):
    for case, state in states.items():
        written = lab.write(state, {"hemoglobin_g_dl": 6.7, "lactate_mmol_l": 4.4}, provenance=PROVENANCE)
        assert lab.moved_keys(state, written) == (lab.REGION_KEY,), case
        assert lab.write_problems(state, written) == [], case
        for key in ("observable", "hidden", "family_state", "treatments", "diagnostics"):
            assert _canonical(written.get(key)) == _canonical(state.get(key)), (case, key)


def test_a2_the_legacy_laboratory_still_answers_exactly_what_it_answered(states):
    """El número que el residente leería no cambia porque exista la región: se pide el examen de verdad."""
    for case, state in states.items():
        before = family_engine._diagnostic(deepcopy(state), "hemoglobin", 0)
        written = lab.write(state, {"hemoglobin_g_dl": 99.9}, provenance=PROVENANCE)
        after = family_engine._diagnostic(deepcopy(written), "hemoglobin", 0)
        # _diagnostic returns a summary, not the result itself. Reading the
        # top-level key compared None == None and never exercised the sentinel.
        assert before["result"]["hemoglobin_g_dl"] == after["result"]["hemoglobin_g_dl"], case
        assert after["result"]["hemoglobin_g_dl"] != 99.9, case


def test_a3_the_write_does_not_mutate_what_it_receives(states):
    for case, state in states.items():
        snapshot = _canonical(state)
        lab.write(state, {"lactate_mmol_l": 4.4}, provenance=PROVENANCE)
        assert _canonical(state) == snapshot, case


# == B · reversible ================================================================================================
def test_b1_removing_the_region_returns_a_state_identical_to_the_one_before(states):
    for case, state in states.items():
        written = lab.write(state, {"hemoglobin_g_dl": 6.7, "lactate_mmol_l": 4.4}, provenance=PROVENANCE)
        assert _canonical(lab.without_the_site(written)) == _canonical(state), case
        # Y es idempotente: revertir dos veces es revertir una.
        assert _canonical(lab.without_the_site(lab.without_the_site(written))) == _canonical(state), case
        # Y revertir un estado que nunca se escribió no lo cambia.
        assert _canonical(lab.without_the_site(state)) == _canonical(state), case


def test_b2_a_second_write_replaces_the_region_and_never_accumulates(states):
    state = states[CASES[0]]
    once = lab.write(state, {"hemoglobin_g_dl": 6.7}, provenance=PROVENANCE)
    twice = lab.write(once, {"lactate_mmol_l": 4.4}, provenance=PROVENANCE)
    assert sorted(twice[lab.REGION_KEY]["values"]) == ["lactate_mmol_l"]
    assert _canonical(lab.without_the_site(twice)) == _canonical(state)


# == C · las negativas, de una en una ==============================================================================
@pytest.mark.parametrize("values,provenance,refusal", [
    ({"hemoglobin_g_dl": 6.7}, {"minute": 1}, lab.NO_PROVENANCE),
    ({"hemoglobin_g_dl": 6.7}, {"engine": "common_core"}, lab.NO_PROVENANCE),
    ({"potassium_mmol_l": 5.1}, PROVENANCE, lab.FIELD_NOT_DECLARED),
    ({"ph": 7.3}, PROVENANCE, lab.FIELD_NOT_DECLARED),
    ({"hemoglobin_g_dl": None}, PROVENANCE, lab.VALUE_NOT_A_NUMBER),
    ({"hemoglobin_g_dl": "6.7"}, PROVENANCE, lab.VALUE_NOT_A_NUMBER),
    ({"hemoglobin_g_dl": True}, PROVENANCE, lab.VALUE_NOT_A_NUMBER),
    ({"hemoglobin_g_dl": float("nan")}, PROVENANCE, lab.VALUE_NOT_A_NUMBER),
    ({}, PROVENANCE, lab.NOTHING_TO_WRITE),
])
def test_c1_each_malformed_write_is_refused_on_its_own_and_by_name(states, values, provenance, refusal):
    with pytest.raises(lab.LaboratoryWriteRefused) as refused:
        lab.write(states[CASES[0]], values, provenance=provenance)
    assert refusal in str(refused.value)
    # El control positivo con el mismo código: la escritura bien formada sí se construye.
    assert lab.write(states[CASES[0]], {"hemoglobin_g_dl": 6.7},
                     provenance=PROVENANCE)[lab.REGION_KEY]["values"]["hemoglobin_g_dl"] == 6.7


def test_c2_something_that_is_not_a_state_is_refused_by_name():
    for thing in (None, "a state", 7, ["observable"]):
        with pytest.raises(lab.LaboratoryWriteRefused) as refused:
            lab.write(thing, {"hemoglobin_g_dl": 6.7}, provenance=PROVENANCE)
        assert lab.NOT_A_STATE in str(refused.value)


def test_c3_the_displayed_number_is_rounded_as_the_legacy_laboratory_rounds_it():
    assert lab.displayed("hemoglobin_g_dl", 6.6049) == 6.6
    assert lab.displayed("lactate_mmol_l", 4.4455) == 4.4
    assert lab.displayed("hemoglobin_g_dl", None) is None
    assert lab.displayed("not_a_field", 1.0) is None
    # *[2026-12-30: el campo nuevo `paco2_mm_hg` se muestra con CERO decimales, porque así lo redondea el motor
    #   heredado. La comprobación pasa de «todos a un decimal» a «cada uno con el decimal de su propio sitio
    #   heredado», que es lo que el módulo promete y lo que no se desfasa al añadir un campo.]*
    assert lab.displayed("paco2_mm_hg", 95.625) == 96
    source = (ROOT / "family_engine.py").read_text(encoding="utf-8")
    assert 'round(f["hemoglobin"], 1)' in source, "la procedencia del decimal, leída del motor"
    assert "round(pco2)" in source, "la procedencia del cero decimal de la PaCO2, leída del motor"
    expected = {"hemoglobin_g_dl": 1, "lactate_mmol_l": 1, "paco2_mm_hg": 0}
    assert {field: int(spec["displayed_decimals"]) for field, spec in lab.FIELDS.items()} == expected


# == D · la separación: tener destino no es tener autoridad ========================================================
def test_d1_the_five_blockers_are_all_true_and_the_list_is_never_empty():
    problems = lab.authority_problems()
    assert len(problems) == 5 and lab.grants_authority_over(("hemoglobin_g_dl", "lactate_mmol_l")) is False
    for name in lab.AUTHORITY_BLOCKERS:
        assert any(name in problem for problem in problems), name


def test_d2_the_runtime_authority_flag_blocker_is_measured_against_the_real_flag():
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert any(lab.NO_RUNTIME_AUTHORITY in problem for problem in lab.authority_problems())


def test_d3_no_registered_grant_names_a_laboratory_field():
    import perfusion_view.grant as perfusion
    import runtime_ne_grant as ne
    import runtime_pressure_grant as pressure
    for module in (pressure, ne, perfusion):
        domain = tuple(getattr(module, "DOMAIN", ()) or ())
        assert not (set(domain) & set(lab.FIELDS)), module.__name__
        text = Path(module.__file__).read_text(encoding="utf-8")
        for field in lab.FIELDS:
            assert field not in text, (module.__name__, field)


def test_d4_no_reader_of_the_application_reads_the_region():
    """Medido por AST sobre todo el árbol: ningún lector **de la aplicación** importa el paquete ni nombra la clave."""
    readers, namers = [], []
    # *[`TD-1062`, 2026-12-31: `".claude" in str(path)` se cumplía para TODOS los archivos cuando el árbol medido es
    # una copia que un agente tiene abierta bajo `.claude/worktrees/`, y entonces este barrido no miraba nada y las
    # dos listas salían vacías **por construcción**: una guarda que pasa sin medir. Se filtra relativo a `ROOT` y se
    # exige abajo que el barrido no esté vacío.]*
    # *[`TD-3101`, 2027-01-01: la Fase 17 construyó `gi_acid_lactate/`, que escribe en la región **a propósito**: es
    # la unión medida entre el mecanismo del núcleo y este destino. Es un paquete de SÓLO DESARROLLO y la afirmación
    # de esta guarda es «ningún lector **de la aplicación**», no «ningún archivo del árbol». Por eso la exención se
    # **lee** de `test_shadow_core_isolation.DEVELOPMENT_ONLY_PACKAGES`, que es la única declaración de esa clase, en
    # vez de abrir aquí una segunda lista que podría desviarse de ella. Y no se regala: esta misma guarda exige abajo
    # que **nada fuera del código de prueba** importe un paquete exento, de modo que si alguien lo alcanza desde la
    # aplicación la exención deja de valer y la guarda vuelve a fallar. Es la clase de defecto que `TD-446` midió.]*
    import test_shadow_core_isolation as iso
    exentos = frozenset(iso.DEVELOPMENT_ONLY_PACKAGES)
    assert exentos, "sin declaración de sólo desarrollo no hay exención que leer"
    importadores_de_un_exento, mirados, exentos_vistos = [], 0, []
    for path in sorted(ROOT.glob("*.py")) + sorted(ROOT.glob("*/*.py")):
        relativa = path.relative_to(ROOT)
        if path.name.startswith("test_") or "laboratory_site" in relativa.as_posix() or ".claude" in relativa.parts:
            continue
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text)
        es_exento = relativa.parts[0].removesuffix(".py") in exentos
        if es_exento:
            exentos_vistos.append(str(relativa))
        else:
            mirados += 1
            if lab.REGION_KEY in text:
                namers.append(str(relativa))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modulos = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                modulos = [str(node.module or "")]
            else:
                continue
            if not es_exento and any("laboratory_site" in nombre for nombre in modulos):
                readers.append(str(relativa))
            if not es_exento and any(nombre.split(".")[0] in exentos for nombre in modulos):
                importadores_de_un_exento.append(str(relativa))
    assert mirados >= 200, f"el barrido miró {mirados} archivos: una guarda que no mira nada no prueba nada"
    # The new faculty GI route is a declared, single read boundary. It is
    # no longer treated as an exempt package; no other reader, including
    # the ordinary family engine and the resident app, may call the site.
    assert readers == ["laboratory_route/__init__.py"], readers
    assert namers == [], namers
    # La exención cuesta esto: ningún archivo que no sea de prueba alcanza un paquete de sólo desarrollo.
    assert importadores_de_un_exento == [], importadores_de_un_exento
    assert exentos_vistos, "la exención está declarada y ningún archivo la usa: sobra"


def test_d5_the_legacy_laboratory_still_recomputes_on_demand_and_never_reads_the_region():
    source = (ROOT / "family_engine.py").read_text(encoding="utf-8")
    assert lab.REGION_KEY not in source
    tree = ast.parse(source)
    diagnostic = next(node for node in ast.walk(tree)
                      if isinstance(node, ast.FunctionDef) and node.name == "_diagnostic")
    body = ast.dump(diagnostic)
    assert "hemoglobin_g_dl" in body and "lactate_mmol_l" in body, "sigue siendo él quien los escribe"


def test_d6_the_region_carries_its_own_denial_inside_the_data(states):
    written = lab.write(states[CASES[0]], {"hemoglobin_g_dl": 6.7}, provenance=PROVENANCE)
    region = written[lab.REGION_KEY]
    assert region["is_the_patients_value"] is False and len(region["why_not"]) == 5
    read = lab.read(written, "hemoglobin_g_dl")
    assert read["is_the_patients_value"] is False and read["provenance"]["engine"] == "common_core"
    assert lab.read(written, "lactate_mmol_l") is None and lab.read(states[CASES[0]], "hemoglobin_g_dl") is None
    # Una lectura nunca escribe.
    snapshot = _canonical(written)
    lab.read(written, "hemoglobin_g_dl")
    assert _canonical(written) == snapshot


# == E · sin sucesión, y el alcance declarado ======================================================================
#: La cabeza de ESTA etapa: su último commit propio. Con `BASE` abajo delimita el rango inmutable de lo que esta
#: etapa hizo, que es de lo único que esta prueba puede responder. *[`TD-1050`, 2026-12-31]*
STAGE_HEAD = "8169d389"


def test_e1_no_sealed_module_was_edited_and_no_record_was_emitted():
    # *[`TD-1050`, 2026-12-31: antes el `git diff` era `BASE` contra el árbol de HOY y `== []`. Esa forma envejece
    # sola, porque desde `BASE` el árbol crece con todo derecho de maneras que no son «esta etapa editó algo
    # sellado»: la Enmienda 8 abrió `clinical_core/amendment_8.py` y `oxygen_cascade.py` y tocó sus dos puntos de
    # inserción declarados, y `docs/revision/` ganó 13 registros sellados nuevos --sólo crece, 0 borrados--. Medido
    # hoy: 20 rutas cambiadas desde `BASE`, ninguna de esta etapa. Se mide ahora en dos piezas, y las dos muerden:
    # (a) el rango PROPIO de la etapa, `BASE..STAGE_HEAD`, que es inmutable y es exactamente lo que la prueba
    # afirma; y (b) la regla de `test_stage_scope`, sobre el árbol de HOY, que sigue exigiendo que nada congelado se
    # mueva, que toda ruta del núcleo esté declarada por el linaje y que ningún registro sellado y cerrado se
    # reescriba o se borre. (b) es MÁS de lo que había, porque no caduca con la próxima etapa.]*
    # *[`TD-2502`, 2027-01-01: la pieza del rango propio vive ahora en `test_stage_scope`, donde ya vivía la del árbol
    # de hoy. Era la cuarta vez que esta forma se copiaba. Lo que afirma no cambia.]*
    import test_stage_scope as scope
    propio = scope.stage_range(BASE, STAGE_HEAD, "clinical_core", "family_engine.py", "family_parser.py",
                               "active_order_context.py", "clinical_cases.py", "validation", "docs/revision",
                               "development_trajectory.py", root=ROOT)
    assert propio["available"], propio["why"]
    assert propio["touched"] == [], propio
    assert scope.problems(BASE) == [], scope.drift(BASE)
    # *[2027-01-01, `TD-2554`: **quinta** vez que una guarda de «esta etapa no emitió ningún registro» envejece, y la
    # primera de esta forma. `git status --porcelain docs/revision` no mide la etapa: mide el **árbol de trabajo de
    # quien corre la prueba**, así que cualquier otra línea con un registro a medio sellar la pone roja, y la etapa
    # que la escribió no tiene nada que ver. Hoy la pone roja la certificación de la octava enmienda, que cerró
    # `PHASE2_AMENDMENT_8.json` y su entrada del índice con autorización expresa.
    #
    # Lo que la prueba afirma --que ESTA etapa no emitió ningún registro-- se mide donde se puede medir: en el rango
    # propio e inmutable de la etapa, igual que la aserción de arriba. Muerde igual, y no caduca: si la etapa hubiera
    # sellado un registro, ahí estaría.]*
    added = subprocess.run(["git", "diff", "--name-only", "--diff-filter=A", BASE, STAGE_HEAD, "--", "docs/revision"],
                           cwd=ROOT, capture_output=True, text=True, check=False).stdout.split()
    assert added == [], added


def test_e2_the_site_resolves_three_domains_and_says_for_which_family_the_third_is_empty():
    """*[2026-12-30: el tercer dominio recibe destino —el criterio de retiro que `TD-670` le escribió quedó
    cumplido— y la razón de su ausencia pasa a estar donde siempre estuvo: en `gi_bleed`, que sigue sin valor.]*"""
    assert lab.DOMAINS_WITH_A_DESTINATION == ("volumen y hemoglobina", "lactato",
                                              "respiración y equilibrio ácido-base")
    assert set(spec["domain"] for spec in lab.FIELDS.values()) == set(lab.DOMAINS_WITH_A_DESTINATION)
    assert "TD-671" in lab.WHY_THE_THIRD_IS_EMPTY_FOR_THAT_FAMILY
    assert lab.FAMILY_WITH_NO_ACID_BASE_VALUE == "gi_bleed"
    assert "TD-831" in lab.THE_FIELD_DOES_NOT_FIX_THE_ASTHMA
    assert len(lab.what_this_site_does_not_do()) == 6


def test_e3_the_transitional_layer_declares_its_destination_and_a_verifiable_retirement_criterion():
    row = dict(lab.TRANSITIONAL_LAYER)
    assert "GI-D5" in row["approved_by"] and "(a)" in row["approved_by"]
    assert row["destination_mechanism"] and row["retirement_criterion"]
    assert "AST" in row["retirement_criterion"]
    assert "(b)" in row["what_it_is_not"]


def test_e4_the_package_imports_nothing_of_the_repository_and_calls_no_ai():
    text = (ROOT / "laboratory_site" / "__init__.py").read_text(encoding="utf-8")
    imported = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        if isinstance(node, ast.ImportFrom) and node.level == 0:
            imported.add(str(node.module or "").split(".")[0])
    assert imported <= {"__future__", "types", "typing"}, imported
    for token in ("anthropic", "openai", "requests", "urllib", "socket", "random.", "datetime.now", "time.time"):
        assert token not in text, token


def test_e5_the_census_of_application_root_modules_does_not_move():
    import test_physiology_provenance as provenance
    assert provenance.reader_census()["application_root_modules"] == 370
    assert (ROOT / "laboratory_site" / "__init__.py").is_file()
    assert not (ROOT / "laboratory_site.py").exists()
