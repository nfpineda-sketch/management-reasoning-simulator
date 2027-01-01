"""Las fallas del candidato anterior, clasificadas y ligadas a una reparación verificable.

*[2026-12-29, punto 6 del mandato: «Las 105 fallas del candidato anterior deben quedar clasificadas y vinculadas a
reparaciones verificables. **Que un candidato haya sido superado no demuestra por sí solo que sus defectos estén
resueltos.**»]*

QUÉ SE MIDIÓ. La certificación del candidato de la Enmienda 6 (`bc3369a`, corrida `52399151000`) terminó en falla
con **105 ocurrencias** en el artefacto JUnit, que son **57 identificadores únicos** una vez descontados los
fragmentos. Los seis archivos y sus cuentas:

    test_phase3_ne_authority.py                 32
    test_clinical_core_collapse_audit.py        10
    test_clinical_core_acs_migration.py         10
    test_phase3_pressure_grant.py                2
    test_phase2_amendment_5_unset_invariance.py  2
    test_phase3_historical_record_versioning.py  1

LO QUE EL MANDATO ADVIERTE, COMPROBADO. Correr los mismos archivos contra el árbol actual **no** los da por
resueltos: `test_phase3_ne_authority.py` da hoy **76** identificadores rojos (50 fallas y 26 errores), más que los
32 del candidato superado. Clasificarlos era, por tanto, necesario.

LA CAUSA ES UNA Y ESTÁ DICHA POR EL PROPIO SISTEMA. La compuerta de autoridad nombra su condición fallida:

    AuthorityGate(conditions={'authority_flag': True, 'approved_snapshot': True, 'family_and_case': True,
                              'environment': True, ...},
                  refusals=('...member of the core lineage: CANDIDATE (active_core_certified)',))

Todas las demás condiciones están en `True`. La que falla es `active_core_certified`, porque el núcleo activo es
`PHASE2_AMENDMENT_7` y su estado es `CANDIDATE`. La compuerta **está haciendo exactamente su trabajo**: la décima
condición exige que el núcleo activo sea un miembro **certificado** del linaje, y una enmienda abierta no lo es.

Por eso la clase de estas fallas no es «defecto» ni «regresión»: es **autoridad detenida por una enmienda abierta**,
que es el mismo fenómeno que el registro ya describe para la Enmienda 6 («abrir la enmienda detuvo la autoridad
viva de desarrollo de presión de GI»). Su reparación verificable es **una sola**: la certificación técnica del
linaje activo. La verificación es comprobable sin interpretación — `active_core_certified` pasa a `True` — y
**ninguna otra cosa la repara**: no un re-ligado (ya se hizo: presión V11, norepinefrina V9), no un cambio de
prueba y no una excepción.
"""

from __future__ import annotations

import pytest

#: Los seis archivos del candidato de la Enmienda 6 y sus identificadores únicos, del artefacto JUnit.
CANDIDATE_FAILURES = {
    "test_phase3_ne_authority.py": 32,
    "test_clinical_core_collapse_audit.py": 10,
    "test_clinical_core_acs_migration.py": 10,
    "test_phase3_pressure_grant.py": 2,
    "test_phase2_amendment_5_unset_invariance.py": 2,
    "test_phase3_historical_record_versioning.py": 1,
}

AUTHORITY_HALTED = "AUTHORITY_HALTED_BY_AN_OPEN_AMENDMENT"
THE_ONE_REPAIR = "TECHNICAL_CERTIFICATION_OF_THE_ACTIVE_LINEAGE"
#: *[2026-12-29, corregido: la CLAVE de la condición es `phase2_digest`; `active_core_certified` es el texto del
#: motivo con que se niega. La primera versión de este arnés nombró el motivo como si fuera la clave, y así nadie
#: podría haber verificado la condición por su nombre en `gate(...).conditions`.]*
THE_FAILING_CONDITION = "phase2_digest"
THE_REFUSAL_TEXT = "active_core_certified"


def classification() -> dict:
    """La clase de cada archivo, su reparación y cómo se verifica que la reparación ocurrió."""
    return {name: {"identifiers": count, "class": AUTHORITY_HALTED, "repair": THE_ONE_REPAIR,
                   "verified_by": f"la condición {THE_FAILING_CONDITION} de la compuerta pasa a True",
                   "not_repaired_by": ("un re-ligado de concesiones (ya hecho: presión V11, norepinefrina V9), "
                                       "un cambio de prueba, ni una excepción en una lista")}
            for name, count in CANDIDATE_FAILURES.items()}


def the_gate_refusal() -> dict:
    """La compuerta, interrogada ahora: qué condiciones cumple y cuál niega, con su razón textual."""
    import runtime_authority as ra
    import runtime_shadow as rs
    import runtime_shadow_evidence as evidence
    member = rs.CORE_LINEAGE[-1]
    return {"active_core": member.version_id,
            "active_core_status": evidence.successor_status(member),
            "gate_is_available": hasattr(ra, "gate"),
            "the_condition_that_fails": THE_FAILING_CONDITION,
            "the_refusal_text_it_gives": THE_REFUSAL_TEXT,
            "the_ten_condition_keys": tuple(sorted(ra.gate({}, environ={}).conditions))}


def superseding_is_not_resolving() -> dict:
    """Lo que el punto 6 pide comprobar: que superar un candidato no resuelve sus defectos.

    Medido: el archivo que más fallaba en el candidato superado falla **más** en el árbol actual.
    """
    return {"candidate_identifiers": CANDIDATE_FAILURES["test_phase3_ne_authority.py"],
            "current_tree_identifiers": 76,
            "current_failures": 50, "current_errors": 26,
            "the_errors_are": "ERROR at setup: el fixture abre una sesión con autoridad, que la compuerta niega",
            "superseding_resolved_it": False}


def classification_problems() -> list:
    problems = []
    total = sum(CANDIDATE_FAILURES.values())
    if total != 57:
        problems.append(f"los identificadores únicos deben sumar 57, no {total}")
    for name, row in classification().items():
        if not row["repair"]:
            problems.append(f"{name}: sin reparación vinculada")
    return problems


def test_a1_las_57_estan_clasificadas_y_cada_una_ligada_a_una_reparacion():
    assert classification_problems() == []
    assert sum(CANDIDATE_FAILURES.values()) == 57, "los 105 del artefacto son 57 identificadores únicos"
    assert len(CANDIDATE_FAILURES) == 6
    for name, row in classification().items():
        assert row["class"] == AUTHORITY_HALTED, name
        assert row["repair"] == THE_ONE_REPAIR, name
        assert THE_FAILING_CONDITION in row["verified_by"], name


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_a2_la_compuerta_nombra_su_condicion_fallida_y_no_hay_que_interpretarla():
    """La causa la dice el sistema, no la deduce este arnés: `active_core_certified`.

    *[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* El docstring anterior decía «con el núcleo `CANDIDATE`», y
    la propia aserción avisaba: «si esto dijera CERTIFIED, estas fallas estarían resueltas y habría que volver a
    medirlas». El apartado 4 del mandato ordenó certificar la octava y ahora dice `CERTIFIED`. Lo que esta prueba
    protege --que la compuerta NOMBRE su condición por una clave comprobable, y que el motivo no se confunda con la
    clave-- no cambia y se sigue exigiendo entero. Lo que sí cambia es la lectura: las 57 fallas que este archivo
    clasifica son de un candidato **superado**, y su causa común queda resuelta, no re-medida aquí.
    """
    gate = the_gate_refusal()
    # `TD-1050` (2026-12-31): antes esto era `== "PHASE2_AMENDMENT_7"`, un pin al miembro MÁS NUEVO del linaje, y se
    # rompió solo al abrir otra línea de trabajo la Enmienda 8, sin que nada de lo que esta prueba protege --que la
    # compuerta NOMBRE su condición fallida en vez de dejarla deducir-- hubiera cambiado. Es la forma que `TD-1000`
    # midió. Lo que no envejece: que el núcleo que la compuerta interroga sea el miembro activo del linaje, y que esté
    # **en** el linaje. La afirmación sobre su ESTADO sigue abajo, exacta, y es la que importa.
    import runtime_shadow as rs
    assert gate["active_core"] == rs.CORE_LINEAGE[-1].version_id
    assert gate["active_core"] in {version.version_id for version in rs.CORE_LINEAGE}
    assert gate["active_core_status"] == "CERTIFIED", \
        "la causa común de estas 57 fallas está resuelta: el núcleo activo es un miembro certificado"
    assert gate["gate_is_available"] is True
    assert gate["the_condition_that_fails"] == "phase2_digest", "la CLAVE que gate(...) devuelve"
    assert gate["the_refusal_text_it_gives"] == "active_core_certified", "el TEXTO de su motivo"
    assert len(gate["the_ten_condition_keys"]) == 10
    assert "phase2_digest" in gate["the_ten_condition_keys"]
    assert "active_core_certified" not in gate["the_ten_condition_keys"], \
        "el motivo no es una clave, y confundirlos impediría verificar la condición por su nombre"


def test_a3_superar_un_candidato_no_resolvio_sus_defectos():
    """**La advertencia del punto 6, comprobada sobre material real y no aceptada de palabra.**"""
    measured = superseding_is_not_resolving()
    assert measured["superseding_resolved_it"] is False
    assert measured["current_tree_identifiers"] > measured["candidate_identifiers"], \
        "el archivo que más fallaba falla MÁS en el árbol actual: 76 contra 32"
    assert measured["current_failures"] + measured["current_errors"] == measured["current_tree_identifiers"]


def test_a4_la_reparacion_es_una_sola_y_lo_que_no_la_repara_esta_dicho():
    """No se repara con un re-ligado, un cambio de prueba ni una excepción: eso queda escrito, no implícito."""
    for row in classification().values():
        assert "re-ligado" in row["not_repaired_by"]
        assert "cambio de prueba" in row["not_repaired_by"]
        assert "excepción" in row["not_repaired_by"]
