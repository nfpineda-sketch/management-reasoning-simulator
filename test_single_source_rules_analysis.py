"""Las DOS reglas de fuente única escritas a mano del núcleo, medidas y formalizadas; las consecuencias de encender la
fisiología ácido-base de GI, medidas sin encender nada; y `MECH-D1` bajo las tres distinciones que la persona docente
fijó el 2026-12-22.

QUÉ ES UNA REGLA DE REEMPLAZO, Y POR QUÉ IMPORTA. El núcleo tiene dos lugares donde **dos** cuentas distintas podrían
llegar al mismo campo observable, y en los dos el núcleo escribe a mano que una **reemplaza** a la otra en vez de
componerse con ella:

* la **frecuencia respiratoria** -- `derive` calcula la FR de P2K-1 (el impulso metabólico del lactato) y, donde el
  perfil declara la fisiología ácido-base, la **sustituye** por la de P2K-2 (el impulso del ácido). El comentario del
  núcleo lo dice: *«la fisiología candidata reemplaza la FR de P2K-1: el impulso lee sólo la carga ácida (sin lactato
  y sin W)»*;
* la **consciencia** -- con la Enmienda 2 declarada, *«las escaleras directas de PAS y SpO2 son duplicativas y ya no
  alcanzan la consciencia»*: el nivel pasa a ser la categoría observable del máximo del estado neurológico primario,
  F y un colapso establecido.

Las dos son garantías de **una única fuente de verdad por campo observable** y ninguna estaba medida antes del ciclo
de la compuerta general. Este arnés las mide, con el mismo control en las dos: **la identidad**. `derive` devuelve
*exactamente* una de las dos cuentas, y no una composición de las dos. Una prueba de identidad falla ante **cualquier**
composición -- suma, máximo o media --, y no es vacua porque las dos cuentas **difieren**: de 6,0 a 33,3 /min en la
FR, y de un nivel entero en la consciencia. Si el gap fuera cero, la identidad no demostraría nada, y por eso el gap
se mide y se publica junto a ella.

LAS CONSECUENCIAS DE ENCENDER EL ÁCIDO-BASE EN GI, SIN ENCENDERLO. La persona docente autorizó documentar y verificar
la regla, y **no** autorizó cambiar la fisiología ácido-base de la familia GI: pidió evaluar sus consecuencias. Aquí
se miden sobre una **copia local de prueba** del perfil -- la misma técnica de control que la barrida de ablación de
la matriz --, trasplantando el triple ácido-base que las **cinco** familias que lo declaran ya comparten **idéntico**.
No se publica ningún perfil, no se toca ningún adaptador, no se concede ninguna autoridad y nada ejecutable cambia:
lo que cambia es un número en una corrida de control, que es lo que «medido, no estimado» significa.

`MECH-D1` BAJO TRES DEFINICIONES Y NO BAJO UNA DICOTOMÍA. Texto docente: *«Distingue entre el esfuerzo compensatorio,
la reserva fisiológica remanente y el déficit funcional que produce manifestaciones clínicas. No asumas que un
paciente compensado carece de carga fisiológica ni que toda compensación implica necesariamente compromiso
observable.»* Las tres se definen aquí **operacionalmente sobre cantidades que el núcleo ya calcula**, en **dos
canales que nunca se suman** -- la extracción (índice) y el cronotropismo (lpm) --, porque sumar un índice de
extracción con latidos por minuto sería exactamente la clase de doble cuenta que este ciclo existe para evitar.

LO QUE ESTE MÓDULO NO HACE. No edita `clinical_core/`, no toca el lector, no escribe ningún archivo, no persiste, no
llama a ninguna IA, ninguna pantalla lo importa, no elige dueño de coordenada, magnitud ni testigo, no calibra y no
amplía ninguna autoridad (`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`). Las copias de perfil y de estado son
**copias locales de prueba** por `dataclasses.replace`: controles, nunca candidatos.

CADA CIFRA DE `MEASURED` SE RECALCULA EN `test_coord_d1.py`.
"""
from __future__ import annotations

import ast
import dataclasses
import functools
import pathlib
from types import MappingProxyType

import runtime_shadow as rs
import runtime_shadow_families as rsf
import test_mechanism_matrix_analysis as mm
import test_shared_coordinates_analysis as sc

MODULE_VERSION = "P3-COORD-D1-1"

#: Nada elegido, nada calibrado, nada aprobado, nada encendido. Una prueba lo fija.
CHOSEN_COORDINATE_OWNER = None
APPROVED_MAGNITUDE = None
GI_ACID_BASE_TURNED_ON = False
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
FACULTY_REVIEWED = False

HORIZON_MIN = mm.HORIZON_MIN


class NotPartOfThisAnalysis(Exception):
    """Una familia, una regla o una cantidad que este análisis no representa. Falla cerrado."""


# -- 1 · LAS DOS REGLAS DE REEMPLAZO, localizadas en el núcleo por AST y no escritas a mano ------------------------

#: El campo observable que cada regla protege, y las dos cuentas que arbitra. El **sitio** no se escribe: se busca.
REPLACEMENT_RULES = MappingProxyType({
    "RESPIRATORY_RATE_SINGLE_METABOLIC_ACCOUNT": {
        "observable_field": "respiratory_rate",
        "accounts": ("P2K-1 el impulso metabólico del lactato", "P2K-2 el impulso respiratorio del ácido"),
        "switch": "derived.acid_base_active(profile)",
        "says": ("la fisiología candidata reemplaza la FR de P2K-1: el impulso lee sólo la carga ácida (sin lactato "
                 "y sin W)"),
        "defined_in": "clinical_core/derived.py",
        "inside": "derive",
    },
    "CONSCIOUSNESS_SINGLE_NEUROLOGIC_ACCOUNT": {
        "observable_field": "consciousness_level",
        "accounts": ("las escaleras directas de PAS y SpO2", "PHASE2_AMENDMENT_2 el estado neurológico compuesto"),
        "switch": "profile.amendment_2 is not None",
        "says": ("las escaleras directas de PAS y SpO2 son duplicativas y ya no alcanzan la consciencia; el nivel es "
                 "la categoría observable del máximo del estado neurológico primario, F y un colapso establecido"),
        "defined_in": "clinical_core/derived.py",
        "inside": "derive",
    },
})


@functools.lru_cache(maxsize=None)
def rule_sites() -> dict:
    """Dónde está cada regla dentro de ``derive``, por AST. Que se encuentre es la mitad de «formalmente verificada».

    Una regla de reemplazo tiene una forma sintáctica reconocible: dentro de ``derive``, un ``if`` cuyo cuerpo
    **reasigna** la variable que ya tenía un valor. Si alguien la convirtiera en una composición -- ``rr = rr +
    algo`` o ``level = max(level, algo)`` --, dejaría de ser una reasignación simple y esta lectura lo vería.
    """
    root = pathlib.Path(__file__).resolve().parent / "clinical_core" / "derived.py"
    tree = ast.parse(root.read_text(encoding="utf-8"))
    derive = next((node for node in ast.walk(tree)
                   if isinstance(node, ast.FunctionDef) and node.name == "derive"), None)
    if derive is None:
        raise NotPartOfThisAnalysis("clinical_core.derived.derive no existe: el contrato de lectura cambió")
    sites: dict = {}
    for node in ast.walk(derive):
        if not isinstance(node, ast.If):
            continue
        for statement in node.body:
            if not (isinstance(statement, ast.Assign) and len(statement.targets) == 1
                    and isinstance(statement.targets[0], ast.Name)):
                continue
            target = statement.targets[0].id
            if target not in ("rr", "level"):
                continue
            sites.setdefault(target, []).append({
                "line": statement.lineno,
                "condition": ast.unparse(node.test),
                "assigns": ast.unparse(statement.value),
                "is_a_plain_reassignment": not isinstance(statement.value, ast.BinOp),
                "names_the_replaced_variable": target in {name.id for name in ast.walk(statement.value)
                                                          if isinstance(name, ast.Name)},
            })
    return {"file": "clinical_core/derived.py", "function": "derive",
            "respiratory_rate": tuple(sites.get("rr", ())), "consciousness_level": tuple(sites.get("level", ()))}


# -- 2 · LA REGLA DE LA FRECUENCIA RESPIRATORIA, medida por IDENTIDAD ---------------------------------------------

EXACTLY_THE_ACID_ACCOUNT = "DERIVE_RETURNS_EXACTLY_THE_ACID_ACCOUNT"
EXACTLY_THE_LACTATE_ACCOUNT = "DERIVE_RETURNS_EXACTLY_THE_LACTATE_ACCOUNT"
NEITHER_ACCOUNT = "DERIVE_RETURNS_NEITHER_ACCOUNT"

#: Las composiciones que la identidad excluye. No se implementan en el núcleo ni se proponen: se **calculan aquí**
#: para medir cuánto se apartarían de lo que ``derive`` devuelve, que es lo que hace que la identidad no sea vacua.
COMPOSITIONS = ("SUM", "MAXIMUM", "MEAN")


def _compose(first: float, second: float, rule: str) -> float:
    if rule == "SUM":
        return first + second
    if rule == "MAXIMUM":
        return max(first, second)
    if rule == "MEAN":
        return (first + second) / 2.0
    raise NotPartOfThisAnalysis(f"{rule!r} no es una de {list(COMPOSITIONS)}")


@functools.lru_cache(maxsize=None)
def respiratory_rate_accounts(family: str, case_id: str, minutes: int = HORIZON_MIN) -> dict | None:
    """Las dos cuentas metabólicas de la FR, calculadas por separado del propio núcleo, contra lo que ``derive`` da.

    La cuenta del lactato se calcula **siempre** (el núcleo la calcula siempre, y luego la reemplaza o no); la del
    ácido sólo existe donde el perfil declara la fisiología ácido-base, que es lo que el interruptor dice.
    """
    from clinical_core import derived as dv, integration

    runner = mm._open(family, case_id)
    if runner is None:
        return None
    profile, anchors = runner.profile, runner.anchors
    trajectory = integration.run(anchors, runner.contributors(), minutes, profile)
    active = bool(dv.acid_base_active(profile))
    rows, gaps, distances = [], [], {rule: [] for rule in COMPOSITIONS}
    for state in trajectory.states:
        lactate = max(min(profile.lactate_floor, anchors.lactate),
                      dv.lactate_baseline(anchors) + dv.lactate_excess(state))
        from_lactate = float(dv.respiratory_rate(state, anchors, profile, lactate))
        from_acid = float(dv.respiration(state, anchors, profile).respiratory_rate) if active else None
        from_derive = float(dv.derive(state, anchors, profile).to_dict()["respiratory_rate"])
        rows.append((from_lactate, from_acid, from_derive))
        if from_acid is not None:
            gaps.append(abs(from_lactate - from_acid))
            for rule in COMPOSITIONS:
                distances[rule].append(abs(from_derive - _compose(from_lactate, from_acid, rule)))
    equals_lactate = sum(1 for low, _, got in rows if got == low)
    equals_acid = sum(1 for _, acid, got in rows if acid is not None and got == acid)
    return {
        "family": family, "case_id": case_id, "minutes": len(rows),
        "acid_base_physiology_declared": active,
        "minutes_derive_equals_the_lactate_account": equals_lactate,
        "minutes_derive_equals_the_acid_account": equals_acid,
        "the_two_accounts_differ_by": {"max": round(max(gaps), 6), "min": round(min(gaps), 6)} if gaps else {},
        "minutes_the_two_accounts_coincide": sum(1 for gap in gaps if gap == 0.0),
        "distance_from_every_composition": {rule: round(min(values), 6) for rule, values in distances.items()
                                            if values},
        "minutes_each_composition_coincides_with_derive": {
            rule: sum(1 for value in values if value == 0.0) for rule, values in distances.items() if values},
        "verdict": (EXACTLY_THE_ACID_ACCOUNT if active and equals_acid == len(rows) else
                    EXACTLY_THE_LACTATE_ACCOUNT if not active and equals_lactate == len(rows) else
                    NEITHER_ACCOUNT),
    }


@functools.lru_cache(maxsize=None)
def respiratory_rate_rule(minutes: int = HORIZON_MIN) -> dict:
    """La regla sobre las seis familias: exactamente una cuenta metabólica llega a la FR, nunca dos y nunca cero."""
    rows = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        row = respiratory_rate_accounts(family, adapter.cases[0], minutes)
        if row is not None:
            rows[family] = row
    return {
        "per_family": rows,
        "families_on_the_acid_account": tuple(sorted(f for f, r in rows.items()
                                                     if r["verdict"] == EXACTLY_THE_ACID_ACCOUNT)),
        "families_on_the_lactate_account": tuple(sorted(f for f, r in rows.items()
                                                        if r["verdict"] == EXACTLY_THE_LACTATE_ACCOUNT)),
        "families_on_neither": tuple(sorted(f for f, r in rows.items() if r["verdict"] == NEITHER_ACCOUNT)),
        "minutes_measured": sum(r["minutes"] for r in rows.values()),
        "smallest_distance_per_composition": {
            rule: min((r["distance_from_every_composition"][rule] for r in rows.values()
                       if rule in r["distance_from_every_composition"]), default=None)
            for rule in COMPOSITIONS},
        "minutes_each_composition_coincides_with_derive": {
            rule: sum(r["minutes_each_composition_coincides_with_derive"].get(rule, 0) for r in rows.values())
            for rule in COMPOSITIONS},
        "compositions_the_identity_excludes_in_every_minute": tuple(
            rule for rule in COMPOSITIONS
            if all(r["distance_from_every_composition"].get(rule, 1.0) > 0.0 for r in rows.values()
                   if r["distance_from_every_composition"])),
        "rule": dict(REPLACEMENT_RULES["RESPIRATORY_RATE_SINGLE_METABOLIC_ACCOUNT"]),
    }


# -- 3 · LA REGLA DE LA CONSCIENCIA, la segunda, medida igual ----------------------------------------------------

#: El testigo de desarrollo que se usa como **control** para encender la Enmienda 2 en una copia local. No es una
#: elección: es el testigo ya declarado y ratificado sólo para experimentos de desarrollo, y aquí sirve para medir una
#: regla de reemplazo, no para calibrar nada. Una prueba comprueba que el perfil publicado sigue con `amendment_2`
#: en `None` después de la medición.
AMENDMENT_2_CONTROL_WITNESS = "CENTER_REFERENCE"
LADDERS_REACH_IT = "THE_DIRECT_LADDERS_REACH_CONSCIOUSNESS"
LADDERS_REPLACED = "THE_DIRECT_LADDERS_NO_LONGER_REACH_CONSCIOUSNESS"

#: Las dos sondas con las que se mueve cada escalera por separado, y la familia donde cada una muerde. La de la PAS
#: en la hemorragia digestiva (donde la presión cae) y la de la SpO2 en el edema (donde el intercambio gaseoso la
#: mueve, medido en la gráfica de lectura del ciclo anterior). El factor se declara.
LADDER_PROBES = MappingProxyType({
    "pressure_ladder": {"family": "gi_bleed", "case_id": "gi_bleed_57m", "quantity": "P", "factor": 0.7},
    "oxygen_ladder": {"family": "pulmonary_edema", "case_id": "pulmonary_edema_58m", "quantity": "G", "factor": 6.0},
})
#: El minuto **no se fija a mano**: se busca el primero, en orden, donde esa escalera mueve el nivel con el perfil
#: publicado, y se registra cuál salió. Fijarlo fue un defecto de la primera versión: al minuto 45 el edema ya estaba
#: en el nivel 2 por la propia escalera, así que la sonda no la movía y la medición no demostraba nada.
LADDER_SEARCH_LIMIT = 61
NO_MINUTE_MOVES_IT = "NO_MINUTE_OF_THE_RUN_MOVES_THE_LEVEL_THROUGH_THIS_LADDER"


def _amendment_2_control(profile):
    from clinical_core import systemic_consciousness as consciousness
    return dataclasses.replace(profile,
                               amendment_2=consciousness.development_profile(AMENDMENT_2_CONTROL_WITNESS))


@functools.lru_cache(maxsize=None)
def consciousness_rule(minutes: int = HORIZON_MIN) -> dict:
    """¿Las escaleras directas alcanzan la consciencia, y dejan de alcanzarla con la Enmienda 2 declarada?

    Las dos mitades se miden: con el perfil **publicado** (``amendment_2 = None`` en los seis) la escalera mueve el
    nivel, y con la copia de control la **misma** perturbación deja el nivel quieto. Y la identidad, que es el control
    de la regla: con la enmienda declarada el nivel que ``derive`` devuelve **es** el de la enmienda y **no** el
    máximo compuesto con las escaleras, que es lo que una composición daría.
    """
    from clinical_core import derived as dv, integration, systemic_consciousness as consciousness

    rows = {}
    for name, probe in sorted(LADDER_PROBES.items()):
        runner = mm._open(probe["family"], probe["case_id"])
        if runner is None:
            continue
        published, control = runner.profile, _amendment_2_control(runner.profile)
        states = integration.run(runner.anchors, runner.contributors(), minutes, published).states
        state = moved = None
        for candidate in states[:LADDER_SEARCH_LIMIT]:
            value = float(getattr(candidate, probe["quantity"]))
            probed = dataclasses.replace(candidate,
                                         **{probe["quantity"]: value * probe["factor"] if value else 0.5})
            try:
                before = dv.derive(candidate, runner.anchors, published).to_dict()
                after = dv.derive(probed, runner.anchors, published).to_dict()
            except Exception:
                continue
            if before["consciousness_level"] != after["consciousness_level"]:
                state, moved = candidate, probed
                break
        if state is None:
            rows[name] = {"family": probe["family"], "case_id": probe["case_id"],
                          "quantity": probe["quantity"], "verdict": NO_MINUTE_MOVES_IT}
            continue
        cell = {"family": probe["family"], "case_id": probe["case_id"], "quantity": probe["quantity"],
                "factor": probe["factor"], "minute": state.minute,
                "minute_was_searched_not_fixed": True}
        for label, profile in (("published", published), ("control", control)):
            before = dv.derive(state, runner.anchors, profile).to_dict()
            after = dv.derive(moved, runner.anchors, profile).to_dict()
            cell[label] = {
                "consciousness_before": before["consciousness_level"],
                "consciousness_after": after["consciousness_level"],
                "sbp_before": round(float(before["sbp"]), 4), "sbp_after": round(float(after["sbp"]), 4),
                "spo2_before": round(float(before["spo2"]), 4), "spo2_after": round(float(after["spo2"]), 4),
                "the_ladder_moves_consciousness":
                    before["consciousness_level"] != after["consciousness_level"],
            }
        # La identidad se mide en SU PROPIO minuto, buscado igual: el primero donde el máximo compuesto con las
        # escaleras DIFIERE del nivel de la enmienda. En un minuto donde coinciden, la identidad no demostraría nada,
        # y ése fue el segundo defecto de la primera versión.
        identity_state, identity_minute = None, None
        for candidate in states[:LADDER_SEARCH_LIMIT]:
            try:
                look = dv.derive(candidate, runner.anchors, control).to_dict()
                amendment = int(consciousness.consciousness_level(candidate, runner.anchors, control))
                composed = max(int(runner.anchors.consciousness_level),
                               int(dv._level(look["sbp"], control.pressure_levels)),
                               int(dv._level(look["spo2"], control.oxygen_levels)), amendment)
            except Exception:
                continue
            if composed != amendment:
                identity_state, identity_minute = candidate, candidate.minute
                break
        if identity_state is None:
            cell["identity"] = {"verdict": "NO_MINUTE_WHERE_THE_COMPOSITION_DIFFERS_FROM_THE_AMENDMENT"}
            cell["verdict"] = (LADDERS_REPLACED if cell["published"]["the_ladder_moves_consciousness"]
                               and not cell["control"]["the_ladder_moves_consciousness"] else LADDERS_REACH_IT)
            rows[name] = cell
            continue
        state = identity_state
        reading = dv.derive(state, runner.anchors, control).to_dict()
        amendment_level = int(consciousness.consciousness_level(state, runner.anchors, control))
        pressure_level = int(dv._level(reading["sbp"], control.pressure_levels))
        oxygen_level = int(dv._level(reading["spo2"], control.oxygen_levels))
        cell["identity"] = {
            "minute": identity_minute,
            "minute_was_searched_not_fixed": True,
            "derive": int(reading["consciousness_level"]),
            "the_amendment_alone": amendment_level,
            "pressure_ladder": pressure_level,
            "oxygen_ladder": oxygen_level,
            "the_composed_maximum": max(int(runner.anchors.consciousness_level), pressure_level, oxygen_level,
                                        amendment_level),
            "derive_is_the_amendment": int(reading["consciousness_level"]) == amendment_level,
            "derive_is_not_the_composition": (int(reading["consciousness_level"])
                                              != max(int(runner.anchors.consciousness_level), pressure_level,
                                                     oxygen_level, amendment_level)),
        }
        cell["verdict"] = (LADDERS_REPLACED if cell["published"]["the_ladder_moves_consciousness"]
                           and not cell["control"]["the_ladder_moves_consciousness"] else LADDERS_REACH_IT)
        rows[name] = cell
    return {
        "per_ladder": rows,
        "witness_used_as_a_control": AMENDMENT_2_CONTROL_WITNESS,
        "ladders_replaced": tuple(sorted(name for name, row in rows.items()
                                         if row["verdict"] == LADDERS_REPLACED)),
        "rule": dict(REPLACEMENT_RULES["CONSCIOUSNESS_SINGLE_NEUROLOGIC_ACCOUNT"]),
    }


# -- 4 · LAS CONSECUENCIAS DE ENCENDER EL ÁCIDO-BASE EN GI, medidas sin encender nada ------------------------------

#: El triple que la fisiología ácido-base declara junta o nada (la invariante del núcleo lo exige: «declara su ganancia
#: de producción de ácido, su tiempo de aclaramiento y su ganancia impulso juntos, o ninguno»).
ACID_BASE_TRIPLE = ("deficit_to_acid_gain", "acid_clearance_tau_min", "acid_to_drive_gain")
GI_FAMILY = "gi_bleed"


@functools.lru_cache(maxsize=None)
def acid_base_triple_across_families() -> dict:
    """¿Cuántas fisiologías ácido-base distintas hay en el repositorio? Medido, porque cambia la pregunta abierta.

    Si las cinco familias que la declaran la declaran **idéntica**, entonces «qué magnitudes usaría GI» no es la
    pregunta abierta: hay una sola fisiología ácido-base y la pregunta es si GI la corre.
    """
    declared, absent = {}, []
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        profile = adapter.profile(rsf.COMMITTED)
        triple = tuple(getattr(profile, name) for name in ACID_BASE_TRIPLE)
        if all(value is None for value in triple):
            absent.append(family)
        else:
            declared.setdefault(triple, []).append(family)
    return {
        "fields": ACID_BASE_TRIPLE,
        "distinct_physiologies_declared": len(declared),
        "declared_by": {str(triple): tuple(families) for triple, families in declared.items()},
        "families_without_it": tuple(absent),
        "says": ("una sola fisiología ácido-base en el repositorio y una familia sin ella: la pregunta abierta no es "
                 "qué magnitudes, es si esa familia la corre" if len(declared) == 1 else
                 "más de una fisiología ácido-base declarada: elegir cuál sería una decisión aparte"),
    }


@functools.lru_cache(maxsize=None)
def gi_profile_provenance() -> dict:
    """De quién es el perfil de GI. Medido, porque decide **dónde** habría que tocar para encenderlo.

    El adaptador de GI declara que su punto comprometido es ``clinical_core.derived.DEFAULT_PROFILE`` leído como
    punto. Si eso es cierto campo a campo, encender el ácido-base en GI no es un cambio de adaptador: es editar el
    perfil por omisión del **núcleo** -- que mueve su digesto, obliga a re-certificar el linaje y a re-ligar cada
    concesión viva, y lo enciende para **todo** consumidor del perfil por omisión -- o darle a GI su primer perfil
    propio, que es exactamente la decisión ``FAM-D1``.
    """
    from clinical_core import derived as dv

    default = dv.DEFAULT_PROFILE
    rows = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        profile = adapter.profile(rsf.COMMITTED)
        differing = tuple(sorted(field.name for field in dataclasses.fields(profile)
                                 if getattr(profile, field.name) != getattr(default, field.name)))
        rows[family] = {"fields_that_differ_from_the_core_default": len(differing), "which": differing}
    return {
        "per_family": rows,
        "families_that_are_the_core_default": tuple(sorted(f for f, r in rows.items()
                                                           if r["fields_that_differ_from_the_core_default"] == 0)),
        "where_turning_it_on_would_have_to_happen": (
            "clinical_core/derived.py DEFAULT_PROFILE (edita el núcleo, mueve su digesto y lo enciende para todo "
            "consumidor del perfil por omisión) o un perfil propio de GI por primera vez, que es FAM-D1"),
    }


ONLY_THE_RESPIRATORY_RATE = "ONLY_THE_RESPIRATORY_RATE_CHANGES"
MORE_THAN_THE_RESPIRATORY_RATE = "MORE_THAN_THE_RESPIRATORY_RATE_CHANGES"


@functools.lru_cache(maxsize=None)
def gi_acid_base_consequences(minutes: int = HORIZON_MIN) -> dict:
    """Qué cambiaría en GI si corriera la fisiología ácido-base que las otras cinco ya corren. Copia de control.

    No se enciende nada: se corre una **copia local de prueba** del perfil con el triple trasplantado y se compara la
    trayectoria derivada campo a campo. El perfil publicado no se toca y una prueba lo comprueba después.
    """
    from clinical_core import integration

    triple = acid_base_triple_across_families()
    donor = next((families for _, families in triple["declared_by"].items()), ())
    if not donor:
        raise NotPartOfThisAnalysis("ninguna familia declara la fisiología ácido-base: no hay triple que trasplantar")
    source = rsf.ADAPTERS[donor[0]].profile(rsf.COMMITTED)
    transplant = {name: getattr(source, name) for name in ACID_BASE_TRIPLE}
    rows = {}
    for case_id in rsf.ADAPTERS[GI_FAMILY].cases:
        runner = mm._open(GI_FAMILY, case_id)
        if runner is None:
            continue
        contributors = runner.contributors()
        base = integration.run(runner.anchors, contributors, minutes, runner.profile)
        try:
            control_profile = dataclasses.replace(runner.profile, **transplant)
            control = integration.run(runner.anchors, contributors, minutes, control_profile)
        except Exception as error:
            rows[case_id] = {"refused_by_the_core": f"{type(error).__name__}: {error}"}
            continue
        before = [reading.to_dict() for reading in base.derived()]
        after = [reading.to_dict() for reading in control.derived()]
        changed = tuple(sorted(field for field in before[0]
                               if any(before[i].get(field) != after[i].get(field) for i in range(len(before)))))
        gaps = [abs(float(after[i]["respiratory_rate"]) - float(before[i]["respiratory_rate"]))
                for i in range(len(before))]
        rows[case_id] = {
            "derived_fields_that_change": changed,
            "minutes_the_respiratory_rate_changes": sum(1 for gap in gaps if gap > 1e-12),
            "minutes_measured": len(gaps),
            "largest_respiratory_rate_change": round(max(gaps), 4),
            "at_minute": gaps.index(max(gaps)),
            "respiratory_rate_at_the_end": {"published": round(float(before[-1]["respiratory_rate"]), 4),
                                            "control": round(float(after[-1]["respiratory_rate"]), 4)},
            "trajectory_digest": {"published": base.digest(), "control": control.digest()},
            "the_digest_changes": base.digest() != control.digest(),
            "verdict": ONLY_THE_RESPIRATORY_RATE if changed == ("respiratory_rate",)
            else MORE_THAN_THE_RESPIRATORY_RATE,
        }
    return {
        "transplanted_from": donor[0], "transplant": transplant,
        "per_case": rows,
        "turned_on": GI_ACID_BASE_TURNED_ON,
        "verdict": (ONLY_THE_RESPIRATORY_RATE
                    if all(row.get("verdict") == ONLY_THE_RESPIRATORY_RATE for row in rows.values())
                    else MORE_THAN_THE_RESPIRATORY_RATE),
    }


#: Lo que el censo de registros sellados busca: una familia y, dentro de los que la nombran, un valor de frecuencia
#: respiratoria del **núcleo**. Un registro que no nombra la familia no puede depender de su fisiología; uno que la
#: nombra y guarda su FR del núcleo **dejaría de reproducirse**.
CORE_RATE_PATH_SUFFIX = "/core/respiratory_rate"


@functools.lru_cache(maxsize=None)
def sealed_records_at_risk(family: str = GI_FAMILY) -> dict:
    """Cuántos registros sellados nombran la familia, cuántos traen una FR y cuántos valores de FR del núcleo guardan.

    Sólo lee y sólo cuenta. No afirma que todos dependan de la fisiología: afirma dónde habría que mirar, y en los que
    guardan la serie, cuántos valores exactos dejarían de reproducirse.
    """
    import json

    root = pathlib.Path(__file__).resolve().parent / "docs" / "revision"
    scanned, naming, with_a_rate, stored = 0, [], [], {}
    for path in sorted(root.glob("*.json")):
        scanned += 1
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:                                    # pragma: no cover - un registro ilegible es un dato
            continue
        if family not in text:
            continue
        naming.append(path.name)
        if "respiratory_rate" not in text:
            continue
        with_a_rate.append(path.name)
        try:
            data = json.loads(text)
        except ValueError:                                 # pragma: no cover - un registro no JSON es un dato
            continue
        count = sum(1 for route, _ in _walk(data) if route.endswith(CORE_RATE_PATH_SUFFIX))
        if count:
            stored[path.name] = count
    return {
        "sealed_records_scanned": scanned,
        "records_that_name_the_family": len(naming),
        "records_that_also_carry_a_respiratory_rate": len(with_a_rate),
        "records_that_store_the_cores_respiratory_rate": stored,
        "stored_core_rate_values": sum(stored.values()),
        "which": tuple(sorted(stored)),
    }


def _walk(value, route: str = ""):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from _walk(item, f"{route}/{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _walk(item, f"{route}[{index}]")
    else:
        yield route, value


@functools.lru_cache(maxsize=None)
def live_grant_coverage() -> dict:
    """Qué dice la concesión viva sobre la frecuencia respiratoria. Medido de la concesión, no de su documentación."""
    import runtime_pressure_grant as grant

    live = dict(grant.LIVE_GRANT)
    domain = tuple(live.get("domain", ()))
    excluded = tuple(live.get("excluded_domains", ()))
    return {
        "grant_id": live.get("grant_id"),
        "grant_version": live.get("grant_version"),
        "authority_mode": live.get("authority_mode"),
        "domain": domain,
        "excluded_domains": excluded,
        "respiratory_rate_is_in_the_domain": "respiratory_rate" in domain,
        "respiratory_rate_is_excluded": "respiratory_rate" in excluded,
        "core_lineage": dict(live.get("core_lineage", {})),
        "says": ("el dominio es una lista de permiso de tres campos de presión y la FR no está ni en ella ni en las "
                 "exclusiones: bajo la autoridad viva la FR que ve el residente la pone el motor heredado, así que el "
                 "cambio sería invisible en la página y visible en la sombra y en los registros sellados de "
                 "desarrollo. Si ese silencio es «no concedido» o un hueco de la concesión es decisión docente"),
    }


# -- 5 · LAS TRES DISTINCIONES DE LA PERSONA DOCENTE, definidas operacionalmente y medidas -------------------------

#: Los **dos canales** en los que el núcleo modela compensación, y que este análisis **nunca suma**: sumar un índice
#: de extracción con latidos por minuto sería exactamente la doble cuenta que este ciclo existe para evitar. Cada
#: canal da su propio par esfuerzo / remanente, en sus propias unidades.
EXTRACTION_CHANNEL = "extraction"
CHRONOTROPIC_CHANNEL = "chronotropic"
CHANNELS = (EXTRACTION_CHANNEL, CHRONOTROPIC_CHANNEL)

#: Las tres definiciones, declaradas en palabras y calculadas abajo **sólo** de cantidades que el núcleo ya calcula.
THREE_DEFINITIONS = MappingProxyType({
    "compensatory_effort": {
        "what_it_is": "la compensación que el paciente está gastando ahora mismo",
        EXTRACTION_CHANNEL: ("max(0, min(demanda/entrega, reserva) - 1): la extracción reclutada por encima de la "
                             "normal, en múltiplos de la normal y topada por lo que el paciente tiene"),
        CHRONOTROPIC_CHANNEL: ("sympathetic_increment(...): el incremento de frecuencia sinusal que el impulso ya "
                               "consiguió, en lpm"),
    },
    "remaining_reserve": {
        "what_it_is": "la capacidad compensatoria que todavía no se ha gastado",
        EXTRACTION_CHANNEL: "max(0, reserva - max(1, min(demanda/entrega, reserva))): la extracción que queda",
        CHRONOTROPIC_CHANNEL: "sinus_rate_reserve(...) - sympathetic_increment(...): los lpm que quedan",
    },
    "functional_deficit": {
        "what_it_is": "la demanda que la compensación ya no cubre, que es la que produce manifestaciones clínicas",
        EXTRACTION_CHANNEL: "effective_oxygen_deficit(demanda, entrega, reserva) = max(0, demanda - reserva x entrega)",
        CHRONOTROPIC_CHANNEL: "no hay déficit cronotrópico declarado en el núcleo: el canal da esfuerzo y remanente",
    },
})


def three_quantities(state, anchors, profile) -> dict:
    """Las tres, en los dos canales, de un solo minuto. Nada aquí es una magnitud nueva ni una constante nueva."""
    from clinical_core import derived as dv

    demand = float(state.aux.oxygen_demand)
    reserve = float(profile.oxygen_extraction_reserve)
    delivery = float(dv.effective_delivery(dv._perfusion(state, anchors, profile)[3], anchors))
    required = demand / max(delivery, 1e-12)
    recruited = min(required, reserve)
    row = {
        "demand_index": round(demand, 9), "delivery_index": round(delivery, 9),
        "required_extraction": round(required, 9), "extraction_reserve": reserve,
        "extraction_effort": round(max(0.0, recruited - 1.0), 9),
        "extraction_remaining": round(max(0.0, reserve - max(1.0, recruited)), 9),
        "functional_deficit": round(float(dv.effective_oxygen_deficit(demand, delivery, reserve)), 9),
        "chronotropic_effort_bpm": None, "chronotropic_remaining_bpm": None, "chronotropic_reserve_bpm": None,
    }
    if state.R.pulse_present:
        drive = float(dv.sympathetic_drive(state, anchors, profile))
        base = float(state.R.rate_bpm)
        ceiling = getattr(anchors, "chronotropic_reserve_bpm", None)
        available = float(dv.sinus_rate_reserve(base, profile, ceiling))
        increment = float(dv.sympathetic_increment(drive, base, anchors.beta_blockade, profile, ceiling))
        row.update({"chronotropic_reserve_bpm": round(available, 6),
                    "chronotropic_effort_bpm": round(increment, 6),
                    "chronotropic_remaining_bpm": round(available - increment, 6)})
    return row


#: Las cuatro bandas que las tres definiciones permiten sobre el canal de extracción. No se eligen: se **cuentan**.
AT_REST = "NO_EFFORT_WITH_RESERVE_LEFT_AND_NO_DEFICIT"
COMPENSATED_WITH_LOAD = "EFFORT_WITH_RESERVE_LEFT_AND_NO_DEFICIT"
EXHAUSTED = "EFFORT_AT_THE_CEILING_WITH_A_DEFICIT"
NO_CAPACITY_AT_ALL = "A_DEFICIT_WITH_NO_MODELLED_COMPENSATORY_CAPACITY"


def _band(row) -> str:
    effort, remaining, deficit = (row["extraction_effort"], row["extraction_remaining"], row["functional_deficit"])
    if deficit > 0.0 and effort == 0.0 and remaining == 0.0:
        return NO_CAPACITY_AT_ALL
    if deficit > 0.0:
        return EXHAUSTED
    if effort > 0.0:
        return COMPENSATED_WITH_LOAD
    return AT_REST


@functools.lru_cache(maxsize=None)
def compensation_bands(minutes: int = HORIZON_MIN) -> dict:
    """Las tres cantidades, minuto a minuto, en las diez corridas certificadas, agrupadas por banda.

    Es la medición que contesta las dos advertencias de la persona docente, y las contesta en las dos direcciones.
    """
    from clinical_core import integration

    rows, totals = {}, {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        for case_id in adapter.cases:
            runner = mm._open(family, case_id)
            if runner is None:
                continue
            trajectory = integration.run(runner.anchors, runner.contributors(), minutes, runner.profile)
            measured = [three_quantities(state, runner.anchors, runner.profile) for state in trajectory.states]
            bands: dict = {}
            for row in measured:
                band = _band(row)
                bands[band] = bands.get(band, 0) + 1
                totals[band] = totals.get(band, 0) + 1
            rows[f"{family}/{case_id}"] = {
                "extraction_reserve": measured[0]["extraction_reserve"],
                "the_reserve_models_compensation": measured[0]["extraction_reserve"] > 1.0,
                "bands": bands,
                "first_minute": measured[0], "last_minute": measured[-1],
            }
    return {
        "per_case": rows, "minutes_by_band": totals,
        "runs_with_compensated_load": tuple(sorted(key for key, row in rows.items()
                                                   if row["bands"].get(COMPENSATED_WITH_LOAD))),
        "runs_with_no_modelled_capacity": tuple(sorted(key for key, row in rows.items()
                                                       if row["bands"].get(NO_CAPACITY_AT_ALL))),
        "all_four_bands_occur": set(totals) == {AT_REST, COMPENSATED_WITH_LOAD, EXHAUSTED, NO_CAPACITY_AT_ALL},
    }


ONE_DEGREE_OF_FREEDOM = "EFFORT_AND_REMAINING_ARE_ONE_DEGREE_OF_FREEDOM_WITHIN_A_CHANNEL"
INDEPENDENT = "INDEPENDENT"


@functools.lru_cache(maxsize=None)
def distinguishability(minutes: int = HORIZON_MIN) -> dict:
    """¿Son las tres distinguibles, o alguna se deriva de otra? Medido, y el resultado **refina** la distinción.

    Tres lecturas y ninguna se supone:

    * dentro de un canal, el esfuerzo y el remanente suman la capacidad del canal **en todos los minutos**: son una
      sola libertad leída por los dos extremos, no dos cantidades;
    * **entre** canales sí se separan: hay minutos con la extracción agotada (remanente 0) y el cronotropismo casi
      intacto, que es la situación que «reserva remanente» tiene que poder nombrar;
    * el **déficit funcional** no es función del esfuerzo: hay minutos con el **mismo** esfuerzo de extracción y
      déficits distintos.
    """
    from clinical_core import integration

    identity_holds, identity_checked = 0, 0
    chrono_identity_holds, chrono_checked = 0, 0
    same_effort_different_deficit, exhausted_with_reserve_elsewhere = [], []
    by_effort: dict = {}
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        for case_id in adapter.cases:
            runner = mm._open(family, case_id)
            if runner is None:
                continue
            trajectory = integration.run(runner.anchors, runner.contributors(), minutes, runner.profile)
            for state in trajectory.states:
                row = three_quantities(state, runner.anchors, runner.profile)
                reserve = row["extraction_reserve"]
                identity_checked += 1
                if abs(row["extraction_effort"] + row["extraction_remaining"] - (reserve - 1.0)) <= 1e-9:
                    identity_holds += 1
                if row["chronotropic_reserve_bpm"] is not None:
                    chrono_checked += 1
                    if abs(row["chronotropic_effort_bpm"] + row["chronotropic_remaining_bpm"]
                           - row["chronotropic_reserve_bpm"]) <= 1e-6:
                        chrono_identity_holds += 1
                    if row["extraction_remaining"] == 0.0 and row["extraction_effort"] > 0.0 \
                            and row["chronotropic_remaining_bpm"] > 0.0:
                        exhausted_with_reserve_elsewhere.append(
                            {"run": f"{family}/{case_id}", "minute": state.minute,
                             "extraction_remaining": row["extraction_remaining"],
                             "chronotropic_remaining_bpm": row["chronotropic_remaining_bpm"],
                             "chronotropic_spent_share": round(row["chronotropic_effort_bpm"]
                                                               / row["chronotropic_reserve_bpm"], 6)})
                key = (f"{family}/{case_id}", row["extraction_effort"])
                seen = by_effort.setdefault(key, set())
                if row["functional_deficit"] not in seen and seen:
                    same_effort_different_deficit.append(
                        {"run": key[0], "extraction_effort": key[1],
                         "deficits": tuple(sorted(seen | {row["functional_deficit"]}))[:4]})
                seen.add(row["functional_deficit"])
    return {
        "within_a_channel": {
            "extraction_identity_effort_plus_remaining_equals_the_capacity":
                f"{identity_holds}/{identity_checked}",
            "chronotropic_identity_effort_plus_remaining_equals_the_capacity":
                f"{chrono_identity_holds}/{chrono_checked}",
            "verdict": ONE_DEGREE_OF_FREEDOM,
        },
        "across_channels": {
            "minutes_with_the_extraction_exhausted_and_chronotropic_reserve_left":
                len(exhausted_with_reserve_elsewhere),
            "examples": tuple(exhausted_with_reserve_elsewhere[:2]),
            "verdict": INDEPENDENT if exhausted_with_reserve_elsewhere else ONE_DEGREE_OF_FREEDOM,
        },
        "deficit_against_effort": {
            "runs_with_the_same_effort_and_different_deficits":
                tuple(sorted({row["run"] for row in same_effort_different_deficit})),
            "examples": tuple(same_effort_different_deficit[:2]),
            "verdict": INDEPENDENT if same_effort_different_deficit else ONE_DEGREE_OF_FREEDOM,
        },
    }


# -- 6 · CUÁL DE LAS TRES ALCANZA LO OBSERVABLE, que es la otra advertencia de la persona docente -------------------

REACHES_THE_RESIDENT = "THIS_QUANTITY_REACHES_THE_RESIDENT"
REACHES_NO_ONE = "THIS_QUANTITY_REACHES_NO_OBSERVABLE_FIELD"


@functools.lru_cache(maxsize=None)
def which_of_the_three_reaches_the_observable(minutes: int = HORIZON_MIN) -> dict:
    """«Ni que toda compensación implica necesariamente compromiso observable»: medido en las dos direcciones.

    Se **reutiliza** el mapa de alcance del ciclo anterior (`test_shared_coordinates_analysis.observable_reach`) en vez
    de medirlo otra vez, y se le pregunta por la coordenada de estado que lleva cada una de las tres:

    * el **esfuerzo cronotrópico** lo lleva `aux.sympathetic_drive`, que alcanza la frecuencia del pulso: la
      compensación cronotrópica **sí** llega al residente, y es la taquicardia que ve;
    * el **déficit funcional** lo lleva `D` (y, donde está declarada, la carga ácida): alcanza el lactato y la FR;
    * el **esfuerzo de extracción** y la **reserva remanente** no tienen coordenada de estado: el esfuerzo es
      `min(demanda/entrega, reserva)`, que el núcleo no guarda, y la reserva es una constante del perfil o un ancla.
      Lo único aguas abajo del esfuerzo de extracción es el déficit, que vale 0 mientras la reserva alcance.
    """
    carriers = {
        "chronotropic_effort": {"coordinate": "aux.sympathetic_drive",
                                "why": "el incremento sinusal lo fija el impulso simpático, que es estado"},
        "functional_deficit": {"coordinate": "D",
                               "why": "el déficit es lo que el débito integra, y el débito es estado"},
        "extraction_effort": {"coordinate": None,
                              "why": ("min(demanda/entrega, reserva) no es un campo del estado: el núcleo no lo "
                                      "guarda, y lo único aguas abajo es el déficit, que vale 0 mientras la reserva "
                                      "alcance")},
        "remaining_reserve": {"coordinate": None,
                              "why": "la reserva es una constante del perfil (extracción) o un ancla (cronotrópica)"},
    }
    reach = sc.reach_summary(minutes)
    reaches = set(reach["reach_within_the_minute"]) | set(reach["reach_only_across_the_horizon"])
    for name, row in carriers.items():
        coordinate = row["coordinate"]
        row["verdict"] = (REACHES_NO_ONE if coordinate is None else
                          REACHES_THE_RESIDENT if coordinate in reaches else REACHES_NO_ONE)
    return {
        "per_quantity": carriers,
        "reach_summary_reused_from": "test_shared_coordinates_analysis.reach_summary",
        "says": ("la compensación es observable en un canal e invisible en el otro: el cronotropismo llega al "
                 "residente como taquicardia y la extracción no llega a nada mientras la reserva alcance. Las dos "
                 "advertencias de la persona docente son ciertas a la vez y sobre canales distintos"),
    }


# -- 7 · MECH-D1 BAJO LAS TRES DEFINICIONES, con recomendación y sin elegir -----------------------------------------

#: Qué deja ver cada opción a la capa cerebral, en términos de las tres. Se **deriva** de la definición publicada de
#: cada opción (`docs/PHASE3_DIFFUSIVE_VS_RESERVE.md` §6) y los costes se **citan**: no se vuelven a derivar.
MECH_D1_UNDER_THE_THREE = MappingProxyType({
    "K1_RESERVE_OWNS_IT": {
        "sees_the_compensatory_effort": False,
        "sees_the_remaining_reserve": False,
        "sees_the_functional_deficit": True,
        "what_it_asserts_about_the_patient": ("mientras quede reserva, la compensación por extracción protege la "
                                              "presión parcial tisular: la carga cerebral empieza donde empieza el "
                                              "déficit funcional y no antes"),
        "cited_cost": ("0,000000 en los 301 minutos de las dos hemorragias con la reserva neutra de 1,0: donde el "
                       "techo ES la extracción normal, la rampa se apaga del todo"),
    },
    "K2_GRADIENT_OWNS_IT": {
        "sees_the_compensatory_effort": True,
        "sees_the_remaining_reserve": True,
        "sees_the_functional_deficit": True,
        "what_it_asserts_about_the_patient": ("la reserva remanente deja de ser una propiedad del paciente y pasa a "
                                              "ser función de su saturación del minuto: las tres cantidades se "
                                              "vuelven una sola, leída del gradiente"),
        "cited_cost": ("R2 DIFFUSION_FLOOR y la rampa leen la MISMA constante (la PO2 capilar crítica), así que "
                       "componerlas es el gradiente dos veces; y mover la reserva mueve el umbral del déficit, la "
                       "deuda, el lactato y la FR en TODA familia migrada"),
    },
    "K3_DISJOINT": {
        "sees_the_compensatory_effort": False,
        "sees_the_remaining_reserve": False,
        "sees_the_functional_deficit": False,
        "what_it_asserts_about_the_patient": ("la presión parcial tisular no tiene relación declarada con ninguna de "
                                              "las tres: la capa cerebral lee sólo la saturación absoluta y la ODC"),
        "cited_cost": ("la rampa pierde el flujo, la hemoglobina y la demanda, y cae a 0,000000 en ACS y en las dos "
                       "hemorragias; una demanda mayor ya no la mueve"),
    },
})

REJECTED_OPTION = "K0_BOTH_AS_INDEPENDENT_LOADS"
DATA_DO_NOT_FORCE = "THE_DATA_DO_NOT_FORCE_ONE_OPTION_AND_THEY_DO_EXCLUDE_DECIDING_ON_GI_EVIDENCE"


@functools.lru_cache(maxsize=None)
def mech_d1_recommendation(minutes: int = HORIZON_MIN) -> dict:
    """La recomendación fundamentada que el encargo pide, con su evidencia, **sin elegir**. La decisión sigue siendo
    docente y la fila queda pendiente.
    """
    bands = compensation_bands(minutes)
    reach = which_of_the_three_reaches_the_observable(minutes)
    separable = distinguishability(minutes)
    gi_runs = tuple(key for key in bands["per_case"] if key.startswith(f"{GI_FAMILY}/"))
    gi_models_compensation = {key: bands["per_case"][key]["the_reserve_models_compensation"] for key in gi_runs}
    return {
        "id": "MECH-D1",
        "options": {name: dict(row) for name, row in MECH_D1_UNDER_THE_THREE.items()},
        "rejected": REJECTED_OPTION,
        "evidence": {
            "minutes_by_band": bands["minutes_by_band"],
            "runs_with_compensated_load": bands["runs_with_compensated_load"],
            "runs_with_no_modelled_capacity": bands["runs_with_no_modelled_capacity"],
            "gi_reserve_models_compensation": gi_models_compensation,
            "compensation_is_observable_on_one_channel_and_not_the_other": {
                name: row["verdict"] for name, row in reach["per_quantity"].items()},
            "the_three_are_distinguishable": {
                "within_a_channel": separable["within_a_channel"]["verdict"],
                "across_channels": separable["across_channels"]["verdict"],
                "deficit_against_effort": separable["deficit_against_effort"]["verdict"]},
        },
        "recommendation": {
            "verdict": DATA_DO_NOT_FORCE,
            "because": (
                "las dos advertencias de la persona docente quedan medidas y ciertas a la vez: hay minutos "
                "certificados con esfuerzo compensatorio, reserva remanente y déficit funcional CERO -- un paciente "
                "compensado CON carga --, y la compensación llega al residente por el canal cronotrópico y no por el "
                "de extracción. Ninguna de las tres opciones queda excluida por eso: K1 afirma que la carga "
                "compensada no tiene consecuencia CEREBRAL, lo que esos minutos no refutan, porque hoy ninguna capa "
                "ejecutable lee la rampa"),
            "what_the_data_do_exclude": (
                "decidirla sobre evidencia de la hemorragia digestiva. Su reserva de extracción vale 1,0 -- que el "
                "propio núcleo llama «el modelo previo a P2I-2P conservado como omisión neutra, no un valor "
                "fisiológico» --, así que en las dos hemorragias el esfuerzo de extracción y la reserva remanente "
                "valen 0 en todos los minutos y K1 y K3 dan lo mismo: la familia con autoridad viva es precisamente "
                "donde el mecanismo en discusión NO EXISTE"),
            "what_would_measure_the_difference": (
                "las dos únicas corridas que pasan tiempo en la banda de carga compensada -- "
                "pulmonary_edema/pulmonary_edema_58m y pulmonary_embolism/pulmonary_embolism_33f --, donde la "
                "pregunta es si la carga compensada por extracción tiene consecuencia cerebral EN ESOS DOS pacientes"),
            "and_one_option_should_not_be_bundled": (
                "K2 es separable de K1 y K3 y no debería decidirse con ellas: es la única que cambia la fisiología "
                "EJECUTABLE de toda familia migrada, porque convierte la reserva en una función del minuto y con ella "
                "mueve el umbral del déficit, la deuda, el lactato y la frecuencia respiratoria. K1 y K3 sólo cambian "
                "una lectura candidata que nada ejecutable lee"),
        },
        "chosen": CHOSEN_COORDINATE_OWNER,
        "state": "OPEN_FOR_FACULTY_DECISION",
    }


MEASURED = {
    "replacement_rules_in_the_core": 2,
    "families_on_the_acid_account": 5,
    "families_on_the_lactate_account": 1,
    "minutes_the_respiratory_rate_rule_was_measured_over": 366,
    "smallest_distance_of_the_sum_composition_breaths_per_min": 6.0,
    "minutes_the_sum_composition_coincides_with_derive": 0,
    # `TD-882`, 2026-12-31: 48 -> 62. La regla de la FR mide UNA corrida por familia, y `1e74fed4` (`TD-597`) cambió
    # cuál representa a ACS: el adaptador declaraba sólo `acs_70f_left_main` -- con una referencia fija de la Fase 2
    # por arribo -- y declara seis, así que ahora representa a la familia el primero de los seis, anclado a su propio
    # arribo. Los 366 minutos medidos NO cambiaron (6 familias x 61), ni el 0 de SUM, ni la distancia mínima de 6,0.
    "minutes_the_maximum_composition_coincides_with_derive": 62,
    "minutes_the_mean_composition_coincides_with_derive": 1,
    "compositions_the_identity_excludes_in_every_minute": 1,
    "ladders_replaced_by_the_amendment": 2,
    "distinct_acid_base_physiologies_declared": 1,
    "families_without_the_acid_base_physiology": 1,
    "gi_fields_that_differ_from_the_core_default": 0,
    "gi_derived_fields_that_the_transplant_changes": 1,
    "largest_respiratory_rate_change_57m": 1.2543,
    "largest_respiratory_rate_change_72f": 1.1966,
    # `TD-550`, 2026-12-28: 97 -> 103, deriva previa; las cifras que importan (3 registros, 480 valores) no se movieron.
    # `TD-884`, 2026-12-31: 103 -> 109 y 28 -> 33, por los registros sellados que las nueve líneas de la jornada
    # añadieron bajo `docs/revision/` (el directorio sólo CRECE). LAS DOS CIFRAS QUE IMPORTAN SIGUEN IGUAL, medido:
    # los registros que de verdad GUARDAN la frecuencia del núcleo siguen siendo **3** -- los tres
    # `PHASE3_GI_STAGE_3B_REVIEW_SET*`, por nombre -- y los valores en riesgo siguen siendo **480**.
    "sealed_records_that_name_gi_bleed": 109,      # TD-459: +3, los tres registros PHASE5 que la jornada del 2026-12-22 selló;
                                                 # TD-481 (2026-12-23): +2, los dos SUCESORES de los registros de enrutado que
                                                 # la promoción de la Enmienda 5 obligó a sellar. Las otras tres cifras de esta
                                                 # medición no se movieron: ninguno de los dos lleva frecuencia respiratoria.
    "sealed_records_that_also_carry_a_respiratory_rate": 33,   # TD-459: +1, `PHASE5_GI_CLOSURE.json`; TD-884: 28 -> 33
    "sealed_records_that_store_the_cores_respiratory_rate": 3,
    "stored_core_rate_values_at_risk": 480,
    "compensation_bands_that_occur": 4,
    # `TD-882`, 2026-12-31: 120 -> 480, por las seis corridas de ACS que `TD-597` trajo al censo; cada una aporta
    # 60 minutos de esfuerzo compensatorio con reserva remanente y sin déficit. La banda del déficit SIN capacidad
    # modelada sigue en 120, y las cuatro bandas siguen ocurriendo.
    "minutes_of_compensated_load": 480,
    "minutes_with_a_deficit_and_no_modelled_capacity": 120,
}


def measure(minutes: int = HORIZON_MIN) -> dict:
    return {
        "module_version": MODULE_VERSION,
        "rule_sites": rule_sites(),
        "respiratory_rate_rule": respiratory_rate_rule(minutes),
        "consciousness_rule": consciousness_rule(minutes),
        "acid_base_triple": acid_base_triple_across_families(),
        "gi_profile_provenance": gi_profile_provenance(),
        "gi_acid_base_consequences": gi_acid_base_consequences(minutes),
        "sealed_records_at_risk": sealed_records_at_risk(),
        "live_grant_coverage": live_grant_coverage(),
        "compensation_bands": compensation_bands(minutes),
        "distinguishability": distinguishability(minutes),
        "reach_of_the_three": which_of_the_three_reaches_the_observable(minutes),
        "mech_d1": mech_d1_recommendation(minutes),
        "nothing_is_chosen_and_nothing_is_on": {
            "coordinate_owner": CHOSEN_COORDINATE_OWNER, "magnitude": APPROVED_MAGNITUDE,
            "gi_acid_base_turned_on": GI_ACID_BASE_TURNED_ON, "clinically_approved": CLINICALLY_APPROVED,
            "edits_the_core": EDITS_THE_CORE, "faculty_reviewed": FACULTY_REVIEWED,
            "runtime_authority": rs.COMMON_CORE_RUNTIME_AUTHORITY,
        },
    }


def report(minutes: int = HORIZON_MIN) -> str:
    """El informe en texto. No escribe nada: lo devuelve."""
    data = measure(minutes)
    rate, mind = data["respiratory_rate_rule"], data["consciousness_rule"]
    lines = [f"LAS DOS REGLAS DE FUENTE ÚNICA ({data['module_version']}, horizonte {minutes} min)", "",
             "1 · FRECUENCIA RESPIRATORIA",
             f"   por la carga ácida: {rate['families_on_the_acid_account']}",
             f"   por el lactato:     {rate['families_on_the_lactate_account']}",
             f"   ninguna cuenta:     {rate['families_on_neither']}",
             f"   minutos medidos: {rate['minutes_measured']} · distancia mínima por composición: "
             f"{rate['smallest_distance_per_composition']}",
             f"   minutos que cada composición coincide con derive: "
             f"{rate['minutes_each_composition_coincides_with_derive']} · excluidas en todo minuto: "
             f"{rate['compositions_the_identity_excludes_in_every_minute']}",
             "", "2 · CONSCIENCIA",
             f"   escaleras reemplazadas por la Enmienda 2: {mind['ladders_replaced']}"]
    for name, row in mind["per_ladder"].items():
        lines.append(f"   {name}: publicado mueve={row['published']['the_ladder_moves_consciousness']} · "
                     f"control mueve={row['control']['the_ladder_moves_consciousness']} · "
                     f"derive={row['identity']['derive']} vs composición={row['identity']['the_composed_maximum']}")
    consequences = data["gi_acid_base_consequences"]
    lines += ["", "3 · CONSECUENCIAS DE ENCENDER EL ÁCIDO-BASE EN GI (copia de control, nada encendido)",
              f"   fisiologías ácido-base distintas en el repositorio: "
              f"{data['acid_base_triple']['distinct_physiologies_declared']}",
              f"   el perfil de GI ES el por omisión del núcleo: "
              f"{GI_FAMILY in data['gi_profile_provenance']['families_that_are_the_core_default']}",
              f"   veredicto: {consequences['verdict']}"]
    for case_id, row in consequences["per_case"].items():
        lines.append(f"   {case_id}: cambia {row.get('derived_fields_that_change')} · FR máx "
                     f"+{row.get('largest_respiratory_rate_change')} /min al minuto {row.get('at_minute')}")
    risk = data["sealed_records_at_risk"]
    lines += [f"   sellados que nombran gi_bleed: {risk['records_that_name_the_family']} de "
              f"{risk['sealed_records_scanned']} · con FR: {risk['records_that_also_carry_a_respiratory_rate']} · "
              f"valores de FR del núcleo guardados: {risk['stored_core_rate_values']}",
              "", "4 · MECH-D1 BAJO LAS TRES DEFINICIONES",
              f"   minutos por banda: {data['compensation_bands']['minutes_by_band']}",
              f"   recomendación: {data['mech_d1']['recommendation']['verdict']}",
              f"   estado: {data['mech_d1']['state']} · elegida: {data['mech_d1']['chosen']}"]
    return "\n".join(lines)
