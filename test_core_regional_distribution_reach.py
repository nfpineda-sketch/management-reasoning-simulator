"""W4, tercer paso: hasta dónde ALCANZA el costo de distribución en las familias ya migradas.

QUÉ PREGUNTA CIERRA ESTE PASO Y POR QUÉ NO LA CERRÓ EL ANTERIOR. W4 construyó la fracción nutritiva y midió que
escala la privación sin reordenarla. Y1 contestó la pregunta que W4 dejó —«¿la respuesta vasoconstrictora debe
depender del llenado?»— con tres reglas de cortocircuito medidas, y la respuesta fue: el tono no, el costo de
distribución de ese tono sí, y sólo la **interacción** `base + k x déficit x (T - 1)` reordena. Las dos mediciones se
hicieron sobre **un** caso (`gi_bleed_57m`), **un** gradiente de volumen y **un** curso con vasopresor, que es el
curso del experimento de autoridad de desarrollo de presión de GI.

Lo que ninguna de las dos midió es lo que el encargo pregunta ahora: **qué cambia y qué no si el costo de
distribución lee el llenado, sobre las familias ya migradas**. Y eso no se deduce de lo anterior, porque el término
sólo puede tocar un curso que cumpla DOS condiciones a la vez, y las familias migradas no las cumplen por igual:

    VASOCONSTRICCIÓN   el tono tiene que subir por encima del de llegada (T > 1). Si no, la interacción vale
                       exactamente la base y el término no existe.
    DÉFICIT DE LLENADO  el lecho tiene que estar por debajo de la referencia euvolémica. Si no, el déficit es 0 y la
                       interacción vale exactamente la base, otra vez.

Este estudio recorre los NUEVE cursos de referencia que el núcleo ya corre para las familias migradas, clasifica cada
uno por cuál de las dos condiciones le falta —**medido, no declarado**— y reporta el número de los que sí alcanza.

EL HALLAZGO QUE OBLIGA A UNA DECISIÓN, Y NO ES EL TAMAÑO DEL EFECTO. «Dónde está lleno» es una **referencia
euvolémica** que ningún caso declara. Y1 la fijó en 0,5 con una razón honesta («sin referencia euvolémica declarada en
el caso, la del perfil del núcleo»), y 0,5 es exactamente la posición de precarga de llegada de siete de los nueve
cursos. Ese número no es neutral: decide **qué familia alcanza el término**. Leída como un punto absoluto —el llegar
sano del núcleo— la embolia pulmonar entra; leída como la llegada del propio caso, no entra ninguna. Las dos lecturas
están aquí, las dos medidas, **ninguna elegida**: cuál es la correcta es juicio clínico.

QUÉ ES Y QUÉ NO ES. Un candidato de desarrollo que **sólo lee** lo que el núcleo ya calcula. No edita
`clinical_core/`. No reimplementa la fracción nutritiva: importa la de W4. No inventa un curso, un vasopresor ni una
familia: recorre los cursos de referencia tal como el núcleo los publica. No elige ninguna magnitud —ni la ganancia,
ni la pendiente por déficit, ni la base, ni la referencia euvolémica— y lo que reporta es **a qué alcanza** y **por
qué no alcanza al resto**, no cuánto debería valer nada.
"""
from __future__ import annotations

import functools
import math
from types import MappingProxyType

import test_core_filling_dependent_shunt as y1
import test_core_regional_perfusion as w4

CANDIDATE_ID = "REGIONAL_DISTRIBUTION_REACH_SURVEY_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
ACTIVE_IN_ANY_RUNTIME = False
CHOSEN = None
DECISION_REFERENCE = ("encargo W4 (maldistribución regional y la pregunta del llenado); W4 de "
                      "docs/PHASE3_COMMON_CORE_DEVELOPMENT_2026_12_20.md y su Y1")

#: Las dos lecturas de «dónde está lleno». Ninguna elegida: la diferencia entre ellas es el resultado de este paso.
CORE_ARRIVAL, CASE_ARRIVAL = "CORE_ARRIVAL", "CASE_ARRIVAL"
EUVOLEMIC_REFERENCES = MappingProxyType({
    CORE_ARRIVAL: ("la posición de precarga de llegada del perfil del núcleo (0,5), leída como un punto ABSOLUTO: un "
                   "caso que llega por debajo de ella llega ya con déficit de llenado. Es la que Y1 usó."),
    CASE_ARRIVAL: ("la posición de precarga de llegada del PROPIO caso, leída como su cero: el déficit es 0 en el "
                   "minuto de llegada de cualquier familia y sólo crece si el lecho se vacía durante el encuentro. Es "
                   "la convención de normalización que el resto del núcleo usa."),
})

#: Por qué un curso queda fuera del alcance del término. Las dos son estructurales y las dos se MIDEN.
NO_VASOCONSTRICTION = "NO_VASOCONSTRICTION"
NO_FILLING_DEFICIT = "NO_FILLING_DEFICIT"
REACHED = "REACHED"

#: Las reglas de cortocircuito de Y1, por su nombre, reusadas y no redefinidas.
RULES = y1.SHUNT_RULES

#: Lo que este estudio NO cambia, dicho para que no se lea como una promoción.
WHAT_IT_DOES_NOT_CHANGE = (
    "la fracción nutritiva de W4, que se importa y no se redefine",
    "el tono que el núcleo o un vasopresor escriben: este estudio no escribe ningún estado",
    "la deuda D del núcleo, que sigue integrando la entrega GLOBAL",
    "el relleno capilar, que es un valor ADOPTADO y el acierto del núcleo",
    "los cursos de referencia, que se leen tal como el núcleo los publica",
)


class NotPartOfThisStudy(Exception):
    """Un curso, una regla, una referencia o un parámetro que este estudio no representa. Falla cerrado."""


@functools.lru_cache(maxsize=1)
def _courses() -> dict:
    """Los cursos de referencia de las familias migradas, tal como el núcleo los publica: nombre -> (estados, anclas,
    perfil). No se construye ninguno aquí, y se construyen una sola vez: los estados del núcleo son inmutables y este
    estudio sólo los lee, así que recorrer la encuesta no vuelve a correr el núcleo."""
    from clinical_core import systemic_stress as ss
    return ss.reference_courses()


def course_names() -> tuple:
    return tuple(sorted(_courses()))


def _check(rule: str, reference: str, gain: float, witness: str, base: float) -> None:
    if rule not in RULES:
        raise NotPartOfThisStudy(f"{rule!r} is not one of Y1's shunt rules: {list(RULES)}")
    if reference not in EUVOLEMIC_REFERENCES:
        raise NotPartOfThisStudy(f"{reference!r} is not one of this study's euvolemic readings: "
                                 f"{list(EUVOLEMIC_REFERENCES)}")
    if witness not in y1.DEFICIT_WITNESSES:
        raise NotPartOfThisStudy(f"{witness!r} is not one of Y1's witnesses: {list(y1.DEFICIT_WITNESSES)}")
    for name, value, upper in (("gain", gain, None), ("base", base, 1.0)):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)) \
                or float(value) < 0.0 or (upper is not None and float(value) >= upper):
            raise NotPartOfThisStudy(f"the {name} is a finite non-negative number"
                                     f"{' below 1' if upper is not None else ''}, not {value!r}")


def series(name: str, *, rule: str = y1.INTERACTION, reference: str = CORE_ARRIVAL, gain: float = 0.35,
           witness: str = "CENTER_REFERENCE", base: float = y1.BASE_SHUNT) -> dict:
    """La entrega REGIONAL minuto a minuto de un curso de referencia, con la regla y la referencia que se pidan.

    Cada minuto: el núcleo da la entrega global y el tono; la referencia da el déficit de llenado; la regla da el
    cortocircuito; y la fracción nutritiva de W4 convierte las dos entradas en la parte del gasto que llega al lecho
    que intercambia. No se escribe ningún estado y no se toca ninguna fila derivada.
    """
    _check(rule, reference, gain, witness, base)
    from clinical_core import derived as dv
    try:
        states, anchors, profile = _courses()[name]
    except KeyError:
        raise NotPartOfThisStudy(f"{name!r} is not a reference course of a migrated family: {list(course_names())}")
    full = y1.FULL_ENOUGH if reference == CORE_ARRIVAL else dv.preload_position(states[0], anchors, profile)
    if not 0.0 < float(full) <= 1.0:
        raise NotPartOfThisStudy(f"the euvolemic reference of {name!r} is not a share in (0, 1]: {full!r}")
    minutes, regional_delivery, global_delivery = [], [], []
    tones, preloads, deficits, shunts = [], [], [], []
    for state in states:
        row = dv.derive(state, anchors, profile)
        tone = float(state.T)
        preload = float(dv.preload_position(state, anchors, profile))
        deficit = max(0.0, (float(full) - preload) / float(full))
        if rule == y1.CONSTANT:
            shunt = float(base)
        elif rule == y1.SUM:
            shunt = min(0.95, float(base) + y1.DEFICIT_WITNESSES[witness] * deficit)
        else:
            shunt = min(0.95, float(base) + y1.DEFICIT_WITNESSES[witness] * deficit * max(0.0, tone - 1.0))
        minutes.append(int(row.minute))
        tones.append(tone)
        preloads.append(preload)
        deficits.append(deficit)
        shunts.append(shunt)
        global_delivery.append(float(row.delivery_rel))
        regional_delivery.append(float(row.delivery_rel) * w4.fraction(tone, gain=gain, shunt=shunt))
    return {"course": name, "rule": rule, "reference": reference, "gain": gain, "witness": witness, "base": base,
            "euvolemic_point": round(float(full), 4), "minutes": tuple(minutes),
            "tone": tuple(tones), "preload": tuple(preloads), "filling_deficit": tuple(deficits),
            "shunt": tuple(shunts), "global_delivery": tuple(global_delivery),
            "regional_delivery": tuple(regional_delivery)}


def integrated_regional_deprivation(name: str, **kwargs) -> float:
    """La privación regional acumulada del curso, con la misma forma que W4 e Y1 usan: suma minuto a minuto de lo que
    al lecho nutritivo le falta. No es la deuda D del núcleo, que integra la entrega global."""
    return sum(max(0.0, 1.0 - value) for value in series(name, **kwargs)["regional_delivery"])


def reach(name: str, *, rule: str = y1.INTERACTION, reference: str = CORE_ARRIVAL, gain: float = 0.35,
          witness: str = "CENTER_REFERENCE", base: float = y1.BASE_SHUNT) -> dict:
    """Si la regla alcanza este curso, y si no, CUÁL de las dos condiciones le falta — medido sobre el curso.

    La comparación se hace contra la regla CONSTANTE sobre el mismo curso y con la misma base, de modo que la única
    cosa que cambia entre las dos series sea la lectura del llenado: la diferencia es atribuible a eso y a nada más.
    Y se compara **exacta**, no aproximada: un curso fuera de alcance da la MISMA serie, bit a bit.
    """
    ours = series(name, rule=rule, reference=reference, gain=gain, witness=witness, base=base)
    flat = series(name, rule=y1.CONSTANT, reference=reference, gain=gain, witness=witness, base=base)
    identical = tuple(ours["regional_delivery"]) == tuple(flat["regional_delivery"])
    vasoconstriction = max(ours["tone"]) > 1.0
    deficit = max(ours["filling_deficit"]) > 0.0
    if identical:
        verdict = NO_VASOCONSTRICTION if not vasoconstriction else NO_FILLING_DEFICIT
    else:
        verdict = REACHED
    with_rule = sum(max(0.0, 1.0 - value) for value in ours["regional_delivery"])
    without = sum(max(0.0, 1.0 - value) for value in flat["regional_delivery"])
    return {"course": name, "rule": rule, "reference": reference, "witness": witness, "base": base, "gain": gain,
            "verdict": verdict, "identical_to_the_constant_rule": identical,
            "there_is_vasoconstriction": vasoconstriction, "there_is_a_filling_deficit": deficit,
            "max_tone": round(max(ours["tone"]), 4), "max_filling_deficit": round(max(ours["filling_deficit"]), 4),
            "max_shunt": round(max(ours["shunt"]), 4), "euvolemic_point": ours["euvolemic_point"],
            "regional_deprivation_with_the_rule": round(with_rule, 2),
            "regional_deprivation_with_a_constant_shunt": round(without, 2),
            "difference": round(with_rule - without, 3),
            "relative_difference_pct": round(100.0 * (with_rule - without) / without, 2) if without else 0.0}


def survey(*, rule: str = y1.INTERACTION, reference: str = CORE_ARRIVAL, gain: float = 0.35,
           witness: str = "CENTER_REFERENCE", base: float = y1.BASE_SHUNT) -> dict:
    """El recorrido completo: las nueve familias migradas, con su veredicto y su número."""
    rows = {name: reach(name, rule=rule, reference=reference, gain=gain, witness=witness, base=base)
            for name in course_names()}
    reached = tuple(name for name, row in rows.items() if row["verdict"] == REACHED)
    return {"rule": rule, "reference": reference, "gain": gain, "witness": witness, "base": base,
            "courses": len(rows), "reached": reached, "out_of_reach": len(rows) - len(reached),
            "verdicts": {name: row["verdict"] for name, row in rows.items()},
            "by_course": rows, "chosen": CHOSEN, "clinically_approved": CLINICALLY_APPROVED}


def the_reference_decides_which_family_is_reached(*, rule: str = y1.INTERACTION, gain: float = 0.35,
                                                  witness: str = "CENTER_REFERENCE",
                                                  base: float = y1.BASE_SHUNT) -> dict:
    """LA MEDICIÓN QUE OBLIGA A LA DECISIÓN: la misma regla, los mismos cursos, dos lecturas de «lleno».

    No se reporta cuál es la correcta, porque eso es juicio clínico. Se reporta que la respuesta a «¿el costo de
    distribución debe leer el llenado?» **depende de ella**: con la lectura absoluta hay una familia migrada que el
    término toca, y con la lectura relativa a la llegada del caso no hay ninguna.
    """
    both = {reference: survey(rule=rule, reference=reference, gain=gain, witness=witness, base=base)
            for reference in EUVOLEMIC_REFERENCES}
    reached = {reference: item["reached"] for reference, item in both.items()}
    flips = tuple(sorted(set(reached[CORE_ARRIVAL]) ^ set(reached[CASE_ARRIVAL])))
    return {"rule": rule, "gain": gain, "witness": witness, "base": base,
            "reached_by_reference": reached, "courses_whose_verdict_the_reference_flips": flips,
            "the_reference_changes_the_answer": bool(flips),
            "the_relative_reading_reaches_nothing": reached[CASE_ARRIVAL] == (),
            "readings": dict(EUVOLEMIC_REFERENCES),
            "says": ("'where full is' is an undeclared euvolemic reference, and it decides which migrated family the "
                     "distribution cost can touch at all: neither reading is chosen here"),
            "chosen": CHOSEN, "clinically_approved": CLINICALLY_APPROVED}


def the_shunt_input_is_unexercised() -> dict:
    """La segunda entrada de la fracción de W4, medida sobre lo comprometido: ninguna familia migrada la ejercita.

    W4 lo declaró («0 en las dos familias migradas: ninguna la declara») y aquí se comprueba sobre los perfiles
    comprometidos y sobre los estados de los nueve cursos: el lector de la carga vasodilatadora del núcleo está UNSET
    en todos los perfiles y la carga vale 0 en todos los minutos. El cortocircuito que este estudio mueve es, por
    tanto, enteramente una construcción de desarrollo, y su **base** no sale de ninguna familia: la de Y1 (0,25) es el
    testigo central de W4 para una familia distributiva que todavía no existe.
    """
    from clinical_core import distributive_tone as dt
    profiles = dt.committed_profiles()
    burdens = {name: sorted({float(state.aux.vasodilatory_burden) for state in states})
               for name, (states, _, _) in _courses().items()}
    return {"committed_profiles": len(profiles),
            "every_committed_reader_is_unset": all(p.vasodilatory_burden_to_tone_gain is None
                                                   for p in profiles.values()),
            "vasodilatory_burden_by_course": burdens,
            "every_course_has_zero_burden": all(values == [0.0] for values in burdens.values()),
            "y1_base_shunt": y1.BASE_SHUNT,
            "w4_shunt_witnesses": dict(w4.SHUNT_WITNESSES),
            "the_base_is_a_development_construction": y1.BASE_SHUNT == w4.SHUNT_WITNESSES["CENTER_REFERENCE"],
            "says": ("no migrated family declares a distributive burden, so the shunt input of the nutritive fraction "
                     "is measured and not exercised: a distributive family (anaphylaxis, sepsis) is what would "
                     "exercise it")}


def the_term_is_off_when_both_inputs_are_zero(name: str, *, reference: str = CORE_ARRIVAL) -> dict:
    """El control negativo del propio término — y por qué hacen falta las DOS entradas en cero, no una.

    La fracción nutritiva tiene dos entradas y apagar una no la apaga: con la ganancia de redistribución en 0 el
    cortocircuito sigue multiplicando, y con la base en 0 la interacción sigue sumando donde hay déficit y
    vasoconstricción a la vez. El término está apagado cuando la ganancia es 0 **y** el cortocircuito es 0 en cada
    minuto, y entonces la entrega regional es la global **bit a bit**. Se reportan los tres casos, medidos, para que
    no se lea «ganancia 0» como «término apagado».
    """
    off = series(name, rule=y1.CONSTANT, reference=reference, gain=0.0, base=0.0)
    gain_only = series(name, rule=y1.CONSTANT, reference=reference, gain=0.0, base=y1.BASE_SHUNT)
    base_only = series(name, rule=y1.INTERACTION, reference=reference, gain=0.0, base=0.0)
    glob = tuple(off["global_delivery"])
    return {"course": name, "reference": reference, "minutes": len(off["minutes"]),
            "both_inputs_zero_is_exactly_global": tuple(off["regional_delivery"]) == glob,
            "a_zero_gain_alone_is_exactly_global": tuple(gain_only["regional_delivery"]) == glob,
            "a_zero_base_alone_is_exactly_global": tuple(base_only["regional_delivery"]) == glob,
            "says": ("the nutritive fraction has two inputs: zeroing the redistribution gain does not switch the term "
                     "off while a shunt remains, and zeroing the base does not switch it off while the interaction "
                     "still adds on a deficit")}


#: Los nombres con los que la maldistribución regional existiría si estuviera en el núcleo. Si ninguno aparece en sus
#: fuentes, el término no está ahí: es la comprobación más directa que hay y no depende de ningún documento.
#:
#: `peripheral_perfusion` queda DELIBERADAMENTE fuera de esta lista, y conviene decir por qué: el nombre **sí** está
#: en ocho fuentes del núcleo, y medirlo sin mirar daría un falso positivo. Está como el **observable de llegada que el
#: caso escribe** («impaired»), mapeado a `arrival_delivery_ratio`: una entrada del escenario, no una cantidad que el
#: núcleo derive minuto a minuto. Lo que se comprueba de él es eso, y por el otro lado: que la fila derivada no tiene
#: ningún campo de perfusión periférica.
#: `maldistribution` tampoco está: el núcleo la NOMBRA, en dos sitios, y lo que dice de ella es que es deuda. Eso se
#: mide aparte, porque «declarada como deuda» y «no implementada» son dos hechos distintos y los dos importan.
REGIONAL_DERIVED_NAMES = ("nutritive_fraction", "nutritive", "regional_delivery", "shunt_fraction",
                          "distribution_cost")
#: Los campos que la fila derivada del núcleo publica hoy. Ninguno es regional: las cuatro cantidades de W4 son dos.
PERIPHERAL_FIELD_NAMES = ("peripheral_perfusion", "regional_delivery", "nutritive_fraction")


def y1_under_both_references(case_id: str = "gi_bleed_57m", *, gain: float = 0.35,
                              witness: str = "CENTER_REFERENCE", base: float = y1.BASE_SHUNT) -> dict:
    """El resultado de Y1 —el experimento de GI con vasopresor— leído con las DOS referencias euvolémicas.

    Hace falta para no confundir dos cosas distintas: que el **alcance** sobre las familias migradas dependa de la
    referencia (depende: la embolia entra o no entra) no implica que el resultado de Y1 dependa de ella. Aquí se mide,
    sobre el mismo caso, el mismo gradiente y los mismos dos cursos que Y1 usó, variando **sólo** dónde está lleno.

    A diferencia del resto de este estudio, esto corre los cursos de GI, que pasan por la capa de soporte de tono de
    la Fase 3: exige el linaje activo certificado, y por eso su prueba lleva la compuerta del linaje.
    """
    from clinical_core import derived as dv
    positions = ("lower", "midpoint", "upper")
    out = {}
    for reference in EUVOLEMIC_REFERENCES:
        relative, absolute, arrival = {}, {}, {}
        for position in positions:
            courses = {}
            for course in ("untreated", "vasopressor"):
                trajectory, anchors, profile = y1._course_rows(case_id, position, course)
                full = (y1.FULL_ENOUGH if reference == CORE_ARRIVAL
                        else dv.preload_position(trajectory.states[0], anchors, profile))
                arrival[position] = round(float(dv.preload_position(trajectory.states[0], anchors, profile)), 4)
                values = []
                for row in trajectory.derived():
                    state = trajectory.states[int(row.minute)]
                    deficit = max(0.0, (float(full) - float(dv.preload_position(state, anchors, profile))) / float(full))
                    shunt = min(0.95, float(base) + y1.DEFICIT_WITNESSES[witness] * deficit
                                * max(0.0, float(state.T) - 1.0))
                    values.append(float(row.delivery_rel) * w4.fraction(float(state.T), gain=gain, shunt=shunt))
                courses[course] = values
            before, after = courses["untreated"], courses["vasopressor"]
            relative[position] = round(sum(max(0.0, (b - a) / b) for b, a in zip(before, after) if b > 0.0), 2)
            absolute[position] = round(sum(max(0.0, b - a) for b, a in zip(before, after)), 2)
        out[reference] = {"arrival_preload": arrival, "relative_loss": relative, "absolute_loss": absolute,
                          "the_relative_reading_reorders":
                              relative["lower"] > relative["midpoint"] > relative["upper"]}
    return {"case_id": case_id, "gain": gain, "witness": witness, "base": base, "by_reference": out,
            "the_order_holds_under_both": all(item["the_relative_reading_reorders"] for item in out.values()),
            "says": ("Y1's result is robust to the euvolemic reference -- the order holds under both, compressed under "
                     "the relative one -- while the REACH over the migrated families is not"),
            "chosen": CHOSEN, "clinically_approved": CLINICALLY_APPROVED}


def the_floor_is_never_reached(*, rule: str = y1.INTERACTION, reference: str = CORE_ARRIVAL, gain: float = 0.35,
                               witness: str = "CENTER_REFERENCE", base: float = y1.BASE_SHUNT) -> dict:
    """El suelo de la fracción (0,20), medido: en las familias migradas no se alcanza nunca, ni se acerca.

    Y1 explicó el desorden de la lectura absoluta por el suelo —«el suelo limita lo que a un lecho casi vacío se le
    puede quitar»—, y eso es cierto de la privación acumulada, que está acotada por abajo por la entrega. El SUELO DE
    LA FRACCIÓN es otra cosa y conviene no confundirlos: mide la fracción mínima en los nueve cursos y dice a qué
    distancia quedó. Si nunca se acerca, es una guarda declarada que ninguna medición de este ciclo ejercita, y
    elegirla sigue sin apoyo empírico.
    """
    minima = {}
    for name in course_names():
        rows = series(name, rule=rule, reference=reference, gain=gain, witness=witness, base=base)
        minima[name] = round(min(w4.fraction(tone, gain=gain, shunt=shunt)
                                 for tone, shunt in zip(rows["tone"], rows["shunt"])), 4)
    lowest = min(minima.values())
    return {"floor": w4.NUTRITIVE_FLOOR, "minimum_fraction_by_course": minima, "lowest": lowest,
            "the_floor_is_reached": lowest <= w4.NUTRITIVE_FLOOR,
            "distance_to_the_floor": round(lowest - w4.NUTRITIVE_FLOOR, 4),
            "says": ("the fraction's floor is a declared guard that no migrated course exercises: it is not the "
                     "reason the absolute reading fails to order, which is the deprivation's own bound")}


def _maldistribution_debt() -> dict:
    """Lo que el núcleo DICE de la maldistribución, leído de su propia compuerta de cierre y no de un informe.

    No está implementada, y además está **clasificada**: la decisión docente 6 del cierre de la Fase 2 la deja como
    `FUTURE_RESEARCH_DEBT`, fuera del alcance de ese cierre, junto con el relleno capilar distributivo, la
    heterogeneidad de extracción, el lactato distributivo y la fuga de plasma. Promover W4 no es sólo añadir un
    término: es reabrir esa clasificación, que es una decisión docente y no un paso técnico.
    """
    from clinical_core import closure_guard as cg
    key = "6_maldistribution"
    return {"decision": key, "classification": cg.DECISION_FILE_MARKS[key],
            "is_future_research_debt": cg.DECISION_FILE_MARKS[key] == "FUTURE_RESEARCH_DEBT",
            "what_it_covers": cg.DECISIONS[key],
            "says": ("the core names regional maldistribution only as scope it decided to leave out: promoting W4 "
                     "reopens a faculty classification, not just a parameter")}


def the_state_of_w4_in_the_code() -> dict:
    """EL ESTADO REAL DE W4, LEÍDO DEL CÓDIGO y no de los informes: qué hay, qué está sólo declarado y qué falta.

    Las seis comprobaciones son de fuente o de valor, nunca de prosa:

    1. la fracción nutritiva NO está en `clinical_core/`: ninguno de sus nombres aparece en sus fuentes, y la fila
       derivada no publica ningún campo de perfusión periférica ni de entrega regional;
    2. la deuda D sigue integrando la entrega GLOBAL: la línea que la integra lee `delivery_rel`, sin factor;
    3. el relleno capilar sigue leyendo el déficit de GASTO (`1 - output_rel`), que es su valor ADOPTADO;
    4. ningún módulo de aplicación importa los candidatos: existen sólo como código de pruebas;
    5. los tres candidatos se declaran no promovidos, no elegidos y sin editar el núcleo;
    6. la única entrada «distributiva» que el núcleo tiene (la carga vasodilatadora de P2W-1) escribe el TONO, no la
       distribución, y su lector está UNSET en todos los perfiles comprometidos.
    """
    from dataclasses import fields
    from pathlib import Path

    from clinical_core.derived import Derived
    root = Path(__file__).resolve().parent
    core_text = {path.name: path.read_text(encoding="utf-8") for path in sorted((root / "clinical_core").glob("*.py"))}
    hits = {name: sorted(f for f, text in core_text.items() if name in text) for name in REGIONAL_DERIVED_NAMES}
    derived_fields = tuple(f.name for f in fields(Derived))
    integration = (root / "clinical_core" / "integration.py").read_text(encoding="utf-8")
    derived_text = (root / "clinical_core" / "derived.py").read_text(encoding="utf-8")
    candidates = (f"{w4.__name__}", f"{y1.__name__}", f"{__name__}")
    importers = sorted(path.name for path in root.glob("*.py")
                       if not path.name.startswith("test_") and path.name != "conftest.py"
                       and any(name in path.read_text(encoding="utf-8") for name in candidates))
    unexercised = the_shunt_input_is_unexercised()
    return {
        "implemented_in_the_core": {name: files for name, files in hits.items() if files},
        "the_nutritive_fraction_is_not_in_the_core": all(not files for files in hits.values()),
        "derived_fields": derived_fields,
        "the_derived_row_has_no_peripheral_or_regional_field":
            not any(name in derived_fields for name in PERIPHERAL_FIELD_NAMES),
        "peripheral_perfusion_in_the_core_is_an_authored_arrival_observable": {
            "files": sorted(f for f, text in core_text.items() if "peripheral_perfusion" in text),
            "what_it_is": ("the observable the case authors ('impaired'), mapped to arrival_delivery_ratio: a "
                           "scenario input, never a quantity the core derives minute by minute"),
            "it_is_not_a_derived_field": "peripheral_perfusion" not in derived_fields},
        "the_debt_still_integrates_global_delivery":
            "delivery = effective_delivery(before.delivery_rel, anchors)" in integration,
        "the_capillary_refill_still_reads_the_output_deficit":
            "crt = max(0.0, anchors.crt_s + profile.crt_per_output_deficit_s * (1.0 - output_rel))" in derived_text,
        "application_modules_importing_the_candidates": importers,
        "the_candidates_are_test_code_only": importers == [],
        "candidate_declarations": {
            w4.CANDIDATE_ID: {"edits_the_core": w4.EDITS_THE_CORE, "chosen": w4.CHOSEN,
                              "clinically_approved": w4.CLINICALLY_APPROVED},
            y1.CANDIDATE_ID: {"edits_the_core": y1.EDITS_THE_CORE, "chosen": y1.CHOSEN,
                              "clinically_approved": y1.CLINICALLY_APPROVED},
            CANDIDATE_ID: {"edits_the_core": EDITS_THE_CORE, "chosen": CHOSEN,
                           "clinically_approved": CLINICALLY_APPROVED}},
        "the_only_distributive_input_writes_the_tone": {
            "auxiliary_state_field": "vasodilatory_burden",
            "what_it_writes": "the common tone target T (P2W-1), not the distribution of the flow",
            "every_committed_reader_is_unset": unexercised["every_committed_reader_is_unset"],
            "every_reference_course_has_zero_burden": unexercised["every_course_has_zero_burden"]},
        "the_core_declares_maldistribution_as_debt": _maldistribution_debt(),
        "what_is_only_declared": ("la maldistribución regional, el cortocircuito y la perfusión periférica como "
                                  "cantidad propia: existen como candidato medido fuera del núcleo y como texto en "
                                  "los informes, no como fisiología del núcleo"),
        "what_is_missing": ("que algo del núcleo lea la entrega REGIONAL (hoy D lee la global), una familia "
                            "distributiva que ejercite la segunda entrada, y la referencia euvolémica que decide el "
                            "alcance del término"),
    }


def what_promoting_it_would_require() -> dict:
    """Qué haría falta para que esto dejara de ser una medición, dicho sin adornos — y qué es NUEVO frente a W4."""
    inherited = w4.what_promoting_it_would_require()
    return {**inherited,
            "an_euvolemic_reference_the_cases_do_not_carry": (
                "NUEVO. 'Dónde está lleno' no está declarado en ningún caso y decide qué familia alcanza el término. "
                "Hoy el núcleo sólo tiene la posición de precarga de llegada; que esa posición sea euvolemia, o que "
                "la euvolemia sea un punto propio del caso, es una declaración clínica que no existe."),
            "a_family_whose_tone_rises_on_an_empty_bed": (
                "NUEVO. De los nueve cursos migrados, siete no suben el tono por encima del de llegada y los que lo "
                "suben casi no vacían el lecho. El término se promovería sin que ninguna familia migrada lo "
                "ejercitara de forma material: quien lo ejercita es el curso con VASOPRESOR del experimento de "
                "desarrollo de GI, que no es una familia."),
            "what_is_not_required": inherited["what_is_not_required"]}


def statement() -> dict:
    return {"candidate": CANDIDATE_ID, "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "active_in_any_runtime": ACTIVE_IN_ANY_RUNTIME, "chosen": CHOSEN,
            "decision_reference": DECISION_REFERENCE,
            "builds_on": (w4.CANDIDATE_ID, y1.CANDIDATE_ID),
            "euvolemic_references": dict(EUVOLEMIC_REFERENCES),
            "verdicts": (REACHED, NO_VASOCONSTRICTION, NO_FILLING_DEFICIT),
            "what_it_does_not_change": list(WHAT_IT_DOES_NOT_CHANGE),
            "the_question_it_answers": ("W4 and Y1 measured the distribution cost on ONE case, ONE volume gradient "
                                        "and ONE vasopressor course. This measures what reading the shunt from the "
                                        "filling changes, and what it does not, across the reference courses of every "
                                        "migrated family -- and finds that the answer is decided by an euvolemic "
                                        "reference nobody declared"),
            "promotion": what_promoting_it_would_require()}
