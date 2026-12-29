"""El encuadre que un encuentro entrega, leído de donde ya vive (2026-12-21, línea curricular).

Qué protegen estas pruebas.

* Los tres elementos del encuadre se distinguen: la entrega de la puerta, la **impresión** que llega con el
  paciente y el contexto de un turno simulado. Cada uno lleva su procedencia (`AUTHORED`: lo escribió alguien
  antes del encuentro) y la **comprobación** de que la frase estaba en lo que el residente leyó.
* Este módulo **no copia** ninguna frase del banco de casos ni del catálogo cognitivo: las consulta.
* El vínculo desafío → elemento sale de las palabras del **propio currículo**, no de una tabla escrita a mano.
* El inventario del banco es medido, y reproduce lo que la auditoría DF-25 ya había encontrado para R1-07.
* No declara ninguna oportunidad de observación, no juzga al residente y no puntúa nada.
* Leerlo no modifica el banco ni el registro, y dos lecturas de lo mismo son idénticas.
"""
import json
import re
from pathlib import Path

import clinical_cases
import clinical_trace as ct
import cognitive_catalog
import curricular_behaviors as cb
import encounter_framing as ef

ROOT = Path(__file__).resolve().parent

#: Un caso del banco con impresión de entrega, y otro de la misma familia sin ella.
WITH_IMPRESSION = "acs_54m_inferior"
WITHOUT_IMPRESSION = "acs_48m_wellens"

EVENT = {"trace_schema": "management_trace_v1", "decision_time_min": 0, "response_time_min": 5,
         "learner_input": "Aspirin 300 mg and a 12-lead ECG now.",
         "reasoning": {"problem_representation": "Inferior ischaemia, not indigestion.",
                       "management_priority": "Confirm the pattern before anything else.",
                       "slot_provenance": {"problem_representation": "stated", "management_priority": "stated"}},
         "state_before": {"observable": {"sbp": 110, "hr": 70}},
         "state_after": {"observable": {"sbp": 112, "hr": 72}}}


def _state(case_id, *, teaching_context=None):
    case = clinical_cases.variant_by_id(case_id)
    spec = {"clinical_case": case}
    if teaching_context is not None:
        spec["teaching_context"] = dict(teaching_context)
        spec["presentation"] = teaching_context["prime_text"] + "\n\n" + case["presentation"]
    return {"encounter_spec": spec}


def test_f1_the_three_elements_are_distinguished_and_each_one_is_checked_against_what_was_read():
    reading = ef.framing_of(_state(WITH_IMPRESSION))
    found = {item["element"]: item for item in reading["elements"]}
    assert set(found) == set(ef.ELEMENTS)
    assert all(item["provenance"] == ef.AUTHORED for item in found.values()), "nada de esto es del residente"
    assert all(item["meaning"] for item in found.values()), "el significado viaja con el elemento"
    # la entrega de la puerta: la queja y el comienzo, quién la cuenta, y lo que el caso RETIENE hasta que pregunten
    door = found[ef.HANDOVER]
    assert door["supplied"] and door["in_what_the_resident_read"]
    assert door["told_by"] and door["withheld_until_asked"], door
    assert set(door["handed_over_fields"]) == set(__import__("arrival_brief").HANDED_OVER)
    # la impresión: de otra persona, no confirmada, y comprobada dentro de la presentación que el residente leyó
    impression = found[ef.HANDOVER_IMPRESSION]
    assert impression["supplied"] and impression["in_what_the_resident_read"]
    assert impression["text"] in clinical_cases.variant_by_id(WITH_IMPRESSION)["presentation"]
    # el contexto de turno: este encuentro no lo entrega, y eso se dice como lo que es
    assert found[ef.RECENT_CASE_CONTEXT]["supplied"] is False
    assert [item["element"] for item in reading["not_supplied"]] == [ef.RECENT_CASE_CONTEXT]
    # y un caso de la MISMA familia sin impresión lo declara no entregado, sin llamarlo omisión de nadie
    other = {item["element"]: item for item in ef.framing_of(_state(WITHOUT_IMPRESSION))["elements"]}
    assert other[ef.HANDOVER_IMPRESSION]["supplied"] is False
    assert other[ef.HANDOVER]["supplied"] is True, "la puerta entrega historia en los dos"
    # un encuentro generado con el contexto de turno antepuesto sí lo entrega, y se comprueba en la presentación
    primed = ef.framing_of(_state(WITHOUT_IMPRESSION,
                                  teaching_context=cognitive_catalog.BIAS_CONTEXTS["availability"]))
    supplied = {item["element"]: item for item in primed["elements"]}[ef.RECENT_CASE_CONTEXT]
    assert supplied["supplied"] and supplied["in_what_the_resident_read"]


def test_f2_this_module_copies_no_sentence_of_the_bank_and_derives_the_link_from_the_curriculum():
    """Una segunda copia de esas frases sería una segunda fuente que se desincroniza."""
    source = (ROOT / "encounter_framing.py").read_text(encoding="utf-8")
    for sentence in ef._bank_impressions().values():
        assert sentence not in source, sentence
    for sentence in ef._prime_texts().values():
        assert sentence not in source, sentence
    assert ef._bank_impressions() and ef._prime_texts(), "las dos tablas existen y se consultan"
    # el vínculo desafío → elemento son las palabras del propio currículo, con la frase que lo produjo
    named = {item["challenge_id"]: item for item in ef.challenges_naming(ef.HANDOVER_IMPRESSION)}
    assert "R1-07" in named and named["R1-07"]["matched_words"]
    assert named["R1-07"]["matched_words"][0] in named["R1-07"]["opportunity"].lower()
    recent = {item["challenge_id"] for item in ef.challenges_naming(ef.RECENT_CASE_CONTEXT)}
    assert recent == {"R2-03"}, recent
    # y el comportamiento del currículo nombra el mismo material con su otra palabra
    import competency_mapping
    behavior = competency_mapping.CHALLENGE_MAPPINGS["R1-07"]["observable_behaviors"][0]
    assert ef.element_named_in(behavior) == ef.HANDOVER_IMPRESSION
    assert ef.element_named_in(
        competency_mapping.CHALLENGE_MAPPINGS["R2-03"]["observable_behaviors"][1]) == ef.RECENT_CASE_CONTEXT
    assert ef.element_named_in("Names the management priority.") is None


def test_f3_the_inventory_is_measured_and_reproduces_what_the_audit_already_found():
    survey = ef.survey()
    bank = [variant["id"] for family in clinical_cases.FAMILIES.values() for variant in family["variants"]]
    assert survey["totals"]["cases"] == len(bank) == 31
    assert survey["totals"]["with_handover_impression"] == len(ef._bank_impressions()) == 6
    # ningún caso del banco trae el contexto de turno: llega sólo a un encuentro generado para el desafío
    assert survey["totals"]["with_recent_case_context"] == 0
    assert "generado" in survey["recent_case_context_reaches"].lower()
    # DF-25 ya lo había auditado: «R1-07 trae su elemento explícito en 1 de sus 9 casos». Medido, no citado.
    coverage = {item["challenge_id"]: item for item in ef.coverage()["by_challenge"]}
    r107 = coverage["R1-07"]
    assert len(r107["cases_in_those_families"]) == 9 and len(r107["cases_that_supply_it"]) == 1
    assert r107["cases_that_supply_it"] == [WITH_IMPRESSION]
    assert len(r107["cases_that_do_not"]) == 8
    # y para R2-03 ningún caso de sus familias lo entrega: el material llega por otra vía
    assert coverage["R2-03"]["cases_that_supply_it"] == []
    assert coverage["R2-03"]["cases_in_those_families"]


def test_f4_it_declares_no_opportunity_and_never_scores():
    payloads = (ef.framing_of(_state(WITH_IMPRESSION)), ef.survey(), ef.coverage())
    for payload in payloads:
        assert payload["approval"] == ef.PROPOSED
        said = json.dumps({key: value for key, value in payload.items()
                           if key not in ("what_this_is_not", "recent_case_context_reaches")}, ensure_ascii=False)
        for word in ("score", "grade", "percentile", "rank", "satisfactory", "competent", "puntaje", "nivel"):
            assert not re.search(rf"\b{word}\w*\b", said, re.I), (word, payload["schema"])
        assert "no declara" in payload["what_this_is_not"].lower() or \
               "no es una declaración" in payload["what_this_is_not"].lower()
    # el estado de un comportamiento no cambia porque el encuentro entregue el material: sigue sin poder leerse
    #
    # 2026-12-29 (`FD-GREEN-28`), conteo --mejor dicho, estado-- actualizado: `NOT_ASSESSABLE` ->
    # `INSUFFICIENT_INFORMATION`. Lo movió el trabajo del encuadre (AJ6/AI3, versión `CT-4`, `9147db22`), que cerró la
    # mitad de CONDUCTA del hueco: `R1-07·b1` ya no es un comportamiento sin vínculo --lo liga
    # `framing_use.handover_impression.words`, que es la respuesta del residente, no el material--, así que su estado
    # ya no es «no evaluable en este encuentro» sino «el registro no lleva nada donde estaría». Las DOS son estados
    # sin juicio y **ninguna es un puntaje**, que es lo que esta prueba existe para sostener, y se exige abajo.
    # Con el cierre, `declared_gap` y la lectura lateral `encounter_framing` dejan de adjuntarse: cuelgan de la rama
    # del hueco NO ligado de clase `GAP_AUTHORED_FRAMING` (`curricular_behaviors.classify`) y ya no hay ninguno vivo
    # de esa clase. Esa consecuencia queda declarada en `FD-GREEN-25`, no tapada: lo que esta prueba sigue exigiendo
    # --lo mismo que exigía-- es que entregar el material NO cambie el estado, y se comprueba comparando los dos
    # casos entre sí en vez de contra una constante, que es más estrecho.
    trace = ct.read([EVENT])
    estados = {}
    for case_id in (WITH_IMPRESSION, WITHOUT_IMPRESSION):
        reading = cb.read(trace, "R1-07", framing=ef.framing_of(_state(case_id)))
        said = reading["behaviors"][0]
        estados[case_id] = said["state"]
        assert said["state"] == cb.INSUFFICIENT
        assert said["state"] in cb.STATES and cb.STATE_MEANING[said["state"]]
        assert said["evidence"] == [], said["evidence"]
        # y el material del encuadre sigue AL LADO, con su propia ruta, nunca contado como la conducta
        assert said["context"] == ["context.handover.interpretation"]
        assert said["reads"] == ["framing_use.handover_impression.words"]
        assert not set(said["reads"]) & set(said["context"])
        assert [item["path"] for item in said["absences"]] == ["framing_use.handover_impression.words"]
    assert estados[WITH_IMPRESSION] == estados[WITHOUT_IMPRESSION], estados
    # el lado del encuadre que esta prueba mide sigue diciendo que no declara ninguna oportunidad
    dicho = ef.framing_of(_state(WITH_IMPRESSION))
    assert "no declara ninguna oportunidad" in ct.canonical(dicho)
    def _impresion(payload: dict) -> dict:
        return next(item for item in payload["elements"] if item["element"] == ef.HANDOVER_IMPRESSION)
    assert _impresion(dicho)["supplied"] is True
    assert _impresion(ef.framing_of(_state(WITHOUT_IMPRESSION)))["supplied"] is False


def test_f5_reading_the_framing_changes_nothing_and_is_deterministic():
    before = ct.digest([{key: value for key, value in variant.items() if key != "faculty"}
                        for family in clinical_cases.FAMILIES.values() for variant in family["variants"]])
    first = ef.framing_of(_state(WITH_IMPRESSION))
    assert first == ef.framing_of(_state(WITH_IMPRESSION)), "dos lecturas de lo mismo son la misma lectura"
    assert ct.canonical(ef.survey()) == ct.canonical(ef.survey())
    after = ct.digest([{key: value for key, value in variant.items() if key != "faculty"}
                       for family in clinical_cases.FAMILIES.values() for variant in family["variants"]])
    assert after == before, "el banco de casos no se toca al leerlo"
    # y el registro del encuentro tampoco: LEER el encuadre no escribe nada en él
    #
    # 2026-12-29 (`FD-GREEN-29`): la última línea decía «el encuadre no es un campo suyo, y leerlo no lo convierte en
    # uno», y la primera mitad dejó de ser cierta con `CT-4` (`9147db22`): el registro SÍ tiene desde entonces una
    # ranura propia por paso, `framing_use`, para el USO que el residente hizo del material. La garantía era, y
    # sigue siendo, la segunda mitad --**leerlo** no lo escribe--, y es la que se exige, ahora de forma más estrecha
    # que con una palabra prohibida: el registro entero, byte por byte, es el mismo antes y después de la lectura
    # lateral, y la ranura del uso no trae ningún valor, porque este registro se leyó sin `framing_responses`: rinde
    # `UNKNOWN`, que es «no hubo oportunidad» y no una omisión del residente. Nada de lo que `ef.framing_of` devuelve
    # entra en el registro: la lectura del encuadre vive en la capa de lectura curricular, al lado.
    trace = ct.read([EVENT])
    fingerprint = trace["trace_digest"]
    antes = ct.canonical(trace)
    cb.read(trace, "R1-07", framing=first)
    assert trace["trace_digest"] == fingerprint and ct.problems(trace) == []
    assert ct.canonical(trace) == antes, "una lectura lateral no reescribe el registro"
    uso = trace["steps"][0]["framing_use"]
    for elemento in ("handover_impression", "recent_case_context"):
        for campo in uso[elemento].values():
            assert campo["provenance"] == ct.UNKNOWN, (elemento, campo)
            assert campo["value"] is None, (elemento, campo)
    # y ningún texto del encuadre leído aparece dentro del registro
    for elemento in (first.get("elements") or ()):
        texto = elemento.get("text") or elemento.get("value")
        if isinstance(texto, str) and texto:
            assert texto not in antes, texto
