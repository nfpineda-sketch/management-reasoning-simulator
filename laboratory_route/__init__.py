"""GI-D5: la RUTA de escritura y lectura del laboratorio del núcleo, con sus CUATRO CAPAS separadas.

QUÉ PROBLEMA CIERRA. `laboratory_site` (FD-P10-03) resolvió **dónde** aterriza un valor de laboratorio del núcleo
común: una región paralela, reversible y sin sucesión de registros sellados. Lo que esa región **no** tiene es
tiempo. Escribe «el valor», con una procedencia que lleva un solo minuto, y un valor de laboratorio no es un valor:
es una muestra de un paciente que cambia, procesada por un laboratorio que tarda, leída por alguien que decide con lo
que tiene. Sin esas cuatro cosas separadas, un número en la región no dice **de qué minuto del paciente habla**, y la
pregunta que el mandato pone primero —distinguir la verdad fisiológica del resultado que el residente conoce— no se
puede ni formular.

LAS CUATRO CAPAS, Y DE DÓNDE SALE CADA CONTRATO. Ninguna se inventa aquí: las cuatro **ya existen en el motor
heredado y en la traza**, repartidas en tres sitios, y esta capa las nombra y las junta para el núcleo con los
nombres que el repositorio ya usa (medido en `test_gi_laboratory_route_analysis.py`, que lo lee de la fuente):

1. **Verdad fisiológica** — el valor del paciente en un minuto, lo mire alguien o no. En el heredado es el estado
   oculto de la familia, que `family_engine::_diagnostic` recalcula **a pedido**; en el núcleo es el valor que la
   trayectoria produce en ese minuto. Existe sin que nadie pida nada.
2. **Momento de toma de muestra** — el minuto en que se extrajo. El heredado lo sella en
   `result["collected_at_min"]` y lo calcula sobre una **copia del estado al extraer**
   (`family_engine::_plan` → `collection_state = deepcopy(candidate)`), con su propio comentario: *«A specimen
   records the patient at collection. Therapy during the processing interval must not retrospectively change its
   result.»* La muestra es la verdad fisiológica **de ese** minuto, congelada.
3. **Disponibilidad del resultado** — el minuto en que vuelve. El heredado lo lleva en
   `family_state["pending_diagnostics"][*]["due_min"]` y lo sella en `result["time_min"]` al publicarlo
   (`_release_diagnostic`). Son **dos relojes distintos** y el propio motor lo dice: pedir una analítica le cuesta al
   residente 1 minuto de tiempo activo y el resultado llega 10 minutos después (medido en `clinical_time`).
4. **Resultado efectivamente conocido por el residente** — lo que tenía delante al decidir. Existe en el Management
   Trace como `available_information.visible_at_the_decision`, con `results_pending` al lado justamente para que el
   registro pueda decir que se decidió **sin** el resultado. No es la disponibilidad: un resultado disponible al
   minuto 40 no lo conoce quien decidió al 38.

LO QUE LA SEPARACIÓN VUELVE DECIBLE, y es el punto. El valor que el residente conoce en un minuto puede ser **viejo**,
y cuánto se mide: `staleness()` devuelve los minutos entre la muestra y el momento en que se lee, y
`truth_minus_known()` la diferencia entre lo que el paciente tiene y lo que el residente cree. Ninguna de las dos es
un juicio ni un puntaje: son restas.

PEDIR UN EXAMEN REVELA INFORMACIÓN; NO MUEVE LA FÍSICA. Es una prohibición del mandato y aquí es una **propiedad
comprobada**, no una promesa: `ASKING_REVEALS_IT_DOES_NOT_CHANGE` la nombra, y el arnés la mide de dos maneras
independientes —sobre el motor heredado, comparando el estado fisiológico antes y después de una extracción, con un
rompedor como control positivo; y sobre un encuentro real por las pantallas, comparando dos brazos con el mismo
reloj—. Esta capa, por su parte, **no puede** moverla: no recibe un estado para cambiarlo, no escribe más que la
región que `laboratory_site` ya declara, y una lectura nunca escribe.

QUÉ NO HACE. No concede autoridad: `authority_problems()` reenvía las de `laboratory_site` y añade la suya. No elige
ni calibra ninguna magnitud: no hay un solo número clínico en esta fuente, y el tiempo de proceso del laboratorio
**no se declara aquí** —se recibe, medido del motor que ya lo tiene—. No cambia lo que ve el residente: ninguna
pantalla la importa. No edita `family_engine.py`, el lector, `clinical_core/`, `clinical_cases.py` ni ningún registro
sellado. No corre fisiología y no importa el núcleo: importa **sólo** `laboratory_site`, que a su vez no importa nada
del repositorio, de modo que la ruta entera no tiene un solo cruce.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping

import laboratory_site

MODULE_VERSION = "GI-D5-ROUTE-1"
ROUTE_VERSION = "COMMON_LABORATORY_FOUR_LAYER_ROUTE_V1"

# == las cuatro capas, cada una con su nombre, su contrato y de dónde se lee =====================================
PHYSIOLOGICAL_TRUTH = "PHYSIOLOGICAL_TRUTH"
SPECIMEN = "SPECIMEN_DRAWN"
AVAILABILITY = "RESULT_AVAILABLE"
KNOWN = "KNOWN_BY_THE_RESIDENT"
LAYERS = (PHYSIOLOGICAL_TRUTH, SPECIMEN, AVAILABILITY, KNOWN)

#: Qué es cada capa y **dónde ya está** en el repositorio. El arnés comprueba que cada sitio nombrado existe de
#: verdad en la fuente que se le atribuye: una procedencia que nadie verifica es una etiqueta.
LAYER_CONTRACT: Mapping[str, Mapping[str, str]] = MappingProxyType({
    PHYSIOLOGICAL_TRUTH: MappingProxyType({
        "is": "el valor del paciente en un minuto, lo mire alguien o no",
        "legacy_site": "family_engine::_diagnostic, que lo recalcula a pedido desde `state['family_state']`",
        "core_site": "el valor que la trayectoria del núcleo produce en ese minuto",
        "is_not": "no es lo que nadie leyó: existe sin que se pida ningún examen"}),
    SPECIMEN: MappingProxyType({
        "is": "el minuto en que se extrajo la muestra, y la verdad fisiológica de ESE minuto, congelada",
        "legacy_site": "result['collected_at_min'], calculado sobre `collection_state = deepcopy(candidate)`",
        "core_site": "el minuto de la trayectoria que la muestra congela",
        "is_not": "no es el minuto en que el resultado vuelve, y el tratamiento posterior no lo cambia"}),
    AVAILABILITY: MappingProxyType({
        "is": "el minuto en que el resultado está disponible",
        "legacy_site": "family_state['pending_diagnostics'][*]['due_min'], sellado en result['time_min'] al publicar",
        "core_site": "el mismo minuto, recibido: esta capa no declara ningún tiempo de proceso",
        "is_not": "no es el momento de la muestra ni el del conocimiento; el laboratorio tarda y no cambia la sangre"}),
    KNOWN: MappingProxyType({
        "is": "el minuto en que el residente tuvo el resultado delante al decidir",
        "legacy_site": "clinical_trace: available_information.visible_at_the_decision, con results_pending al lado",
        "core_site": "el mismo, recibido de quien registre la decisión: esta capa no lo infiere",
        "is_not": "no es la disponibilidad: un resultado disponible al minuto 40 no lo conoce quien decidió al 38"}),
})

#: La propiedad del mandato, con su nombre, para que se pueda probar sola.
ASKING_REVEALS_IT_DOES_NOT_CHANGE = "ASKING_FOR_A_TEST_REVEALS_INFORMATION_AND_DOES_NOT_MOVE_THE_PHYSIOLOGY"
#: Y lo que esta capa puede y no puede aportar a esa propiedad, dicho donde se declara.
WHO_PROVES_IT = ("esta capa no recibe un estado para cambiarlo y no escribe nada fuera de la región que "
                 "`laboratory_site` declara, así que no puede mover la física; QUIÉN lo demuestra sobre el motor "
                 "que sí la mueve es `test_gi_laboratory_route_analysis.py`, con un rompedor como control positivo")

# == las negativas, cada una con su nombre =======================================================================
NOT_A_FINITE_NUMBER = "A_LABORATORY_VALUE_THAT_IS_NOT_A_FINITE_NUMBER_IS_NOT_ROUTED"
FIELD_NOT_DECLARED = "THE_LABORATORY_WRITE_SITE_DOES_NOT_DECLARE_THIS_FIELD"
MINUTE_NOT_AN_INTEGER = "A_LAYER_MINUTE_THAT_IS_NOT_A_WHOLE_NUMBER_OF_MINUTES_IS_NOT_ROUTED"
AVAILABLE_BEFORE_DRAWN = "A_RESULT_CANNOT_BE_AVAILABLE_BEFORE_ITS_SPECIMEN_WAS_DRAWN"
KNOWN_BEFORE_AVAILABLE = "A_RESULT_CANNOT_BE_KNOWN_BEFORE_IT_IS_AVAILABLE"
NO_ENGINE_NAMED = "A_ROUTED_VALUE_WITHOUT_THE_ENGINE_THAT_PRODUCED_IT_IS_NOT_ROUTED"
NOTHING_TO_ROUTE = "THE_ROUTE_WAS_GIVEN_NO_READING"
REFUSALS = (NOT_A_FINITE_NUMBER, FIELD_NOT_DECLARED, MINUTE_NOT_AN_INTEGER, AVAILABLE_BEFORE_DRAWN,
            KNOWN_BEFORE_AVAILABLE, NO_ENGINE_NAMED, NOTHING_TO_ROUTE)

#: Por qué un valor que viaja por esta ruta **no** es el del paciente. La primera es propia de la ruta; las demás
#: las reenvía el sitio de escritura, para que no haya dos listas de lo mismo.
THE_ROUTE_IS_NOT_A_READER = "no_resident_encounter_reader_or_runtime_grant_reads_this_route"


class LaboratoryRouteRefused(Exception):
    """Una lectura que esta ruta no admite. Falla cerrado y dice por qué, con el nombre de la negativa."""


def _whole(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return int(value)


def reading(field: str, *, value: Any, drawn_at_min: Any, available_at_min: Any, known_at_min: Any = None,
            engine: str, truth_at_the_draw: Any = None) -> dict:
    """UNA lectura de laboratorio con sus cuatro capas separadas. Falla cerrado; nunca completa una capa que falta.

    ``value`` es la verdad fisiológica **del minuto de la muestra**, que es lo que la muestra congela. ``known_at_min``
    puede ser ``None``: un resultado disponible que nadie ha leído todavía es un estado legítimo y frecuente, y
    rellenarlo con la disponibilidad sería justo la confusión que esta capa existe para impedir.
    """
    name = str(field)
    if name not in laboratory_site.FIELDS:
        raise LaboratoryRouteRefused(f"{FIELD_NOT_DECLARED}: {name!r} (declarados: {sorted(laboratory_site.FIELDS)})")
    return _reading(name, value=value, displayed=laboratory_site.displayed(name, value),
                    unit=laboratory_site.FIELDS[name]["unit"], drawn_at_min=drawn_at_min,
                    available_at_min=available_at_min, known_at_min=known_at_min, engine=engine,
                    truth_at_the_draw=truth_at_the_draw, version=ROUTE_VERSION)


def development_venous_reading(*, value, drawn_at_min, available_at_min):
    """New specimen-only field; never writes to the sealed arterial region."""
    displayed = (round(value) if not isinstance(value, bool) and isinstance(value, (int, float))
                 and 0 < value < float("inf") else None)
    return _reading("pco2_mm_hg", value=value, displayed=displayed, unit="mmHg",
                    drawn_at_min=drawn_at_min, available_at_min=available_at_min, known_at_min=None,
                    engine="common_core_derived_venous_witness", truth_at_the_draw=False,
                    version="GI_VENOUS_SPECIMEN_ROUTE_V1")


def _reading(name, *, value, displayed, unit, drawn_at_min, available_at_min, known_at_min,
             engine, truth_at_the_draw, version):
    if displayed is None:
        raise LaboratoryRouteRefused(f"{NOT_A_FINITE_NUMBER}: {name}={value!r}")
    if not str(engine or "").strip():
        raise LaboratoryRouteRefused(f"{NO_ENGINE_NAMED}: {name}")
    drawn, available = _whole(drawn_at_min), _whole(available_at_min)
    known = None if known_at_min is None else _whole(known_at_min)
    bad = [label for label, item in (("drawn_at_min", drawn), ("available_at_min", available),
                                    ("known_at_min", known if known_at_min is not None else 0)) if item is None]
    if bad:
        raise LaboratoryRouteRefused(f"{MINUTE_NOT_AN_INTEGER}: {bad}")
    if available < drawn:
        raise LaboratoryRouteRefused(f"{AVAILABLE_BEFORE_DRAWN}: drawn={drawn}, available={available}")
    if known is not None and known < available:
        raise LaboratoryRouteRefused(f"{KNOWN_BEFORE_AVAILABLE}: available={available}, known={known}")
    return {
        "field": name,
        "unit": unit,
        # LA CAPA 1 y LA CAPA 2 juntas en un solo número, y dicho: el valor ES la verdad del minuto de la muestra.
        PHYSIOLOGICAL_TRUTH: {"minute": drawn, "value": displayed,
                              "raw_value": float(value),
                              "is": LAYER_CONTRACT[PHYSIOLOGICAL_TRUTH]["is"],
                              "measured_by_this_route": truth_at_the_draw is None or bool(truth_at_the_draw)},
        SPECIMEN: {"minute": drawn, "is": LAYER_CONTRACT[SPECIMEN]["is"],
                   "the_value_belongs_to_this_minute": True},
        AVAILABILITY: {"minute": available, "turnaround_min": available - drawn,
                       "is": LAYER_CONTRACT[AVAILABILITY]["is"],
                       "the_laboratory_did_not_change_the_blood": True},
        KNOWN: {"minute": known, "is": LAYER_CONTRACT[KNOWN]["is"],
                "nobody_has_read_it_yet": known is None},
        "engine": str(engine),
        "route_version": version,
        "is_the_patients_value": False,
        "why_not": list(authority_problems()),
    }


def staleness(item: Mapping, *, at_minute: Any) -> dict:
    """Cuántos minutos tiene el valor que alguien lee en un minuto dado, y desde qué capa se cuenta.

    Dos restas, no un juicio: desde la muestra (cuántos minutos de paciente lleva dentro el número) y desde la
    disponibilidad (cuánto lleva el resultado esperando a que alguien lo mire).
    """
    now = _whole(at_minute)
    if now is None:
        raise LaboratoryRouteRefused(f"{MINUTE_NOT_AN_INTEGER}: at_minute={at_minute!r}")
    drawn = int(dict(item)[SPECIMEN]["minute"])
    available = int(dict(item)[AVAILABILITY]["minute"])
    return {"at_minute": now, "since_the_specimen_min": now - drawn,
            "since_it_was_available_min": now - available,
            "it_is_not_available_yet": now < available,
            "what_the_number_is": "la verdad fisiológica del minuto de la muestra, no la de ahora"}


def truth_minus_known(*, truth_now: Any, item: Mapping) -> dict:
    """La diferencia entre lo que el paciente tiene ahora y lo que el número leído dice. Una resta, nunca un juicio."""
    value = dict(item)[PHYSIOLOGICAL_TRUTH]["raw_value"]
    if laboratory_site.displayed(dict(item)["field"], truth_now) is None:
        raise LaboratoryRouteRefused(f"{NOT_A_FINITE_NUMBER}: truth_now={truth_now!r}")
    return {"field": dict(item)["field"], "truth_now": float(truth_now), "the_number_read": float(value),
            "difference": float(truth_now) - float(value), "unit": dict(item)["unit"],
            "what_this_is_not": "no es un error del laboratorio ni del residente: es el tiempo que pasó"}


def write(state: Any, readings: Any) -> dict:
    """El estado con las lecturas en la región que `laboratory_site` declara. **No muta nada.**

    Cada lectura viaja con sus cuatro capas dentro de la procedencia, de modo que no se pueda leer el número sin
    leer de qué minuto del paciente habla. El `minute` que el sitio de escritura exige es **el de la muestra**: es el
    minuto del que el valor habla, y esa elección se declara aquí en vez de quedar implícita.
    """
    items = [dict(item) for item in (readings or ())]
    if not items:
        raise LaboratoryRouteRefused(NOTHING_TO_ROUTE)
    values = {item["field"]: item[PHYSIOLOGICAL_TRUTH]["raw_value"] for item in items}
    provenance = {
        "engine": ", ".join(sorted({str(item["engine"]) for item in items})),
        "minute": min(int(item[SPECIMEN]["minute"]) for item in items),
        "route_version": ROUTE_VERSION,
        "which_minute_the_provenance_names": "el de la muestra, porque es el minuto del que el valor habla",
        "layers": {item["field"]: {layer: dict(item[layer]) for layer in LAYERS} for item in items},
    }
    return laboratory_site.write(state, values, provenance=provenance)


def read(state: Any, field: str) -> dict | None:
    """Las cuatro capas de un campo escrito en la región, o ``None``. **Una lectura nunca escribe.**"""
    found = laboratory_site.read(state, field)
    if found is None:
        return None
    layers = dict(dict(found.get("provenance") or {}).get("layers") or {}).get(str(field))
    if not layers:
        return None
    return {"field": str(field), "unit": found.get("unit"), "value": found.get("value"),
            "raw_value": found.get("raw_value"),
            **{layer: dict(layers[layer]) for layer in LAYERS if layer in layers},
            "engine": dict(found.get("provenance") or {}).get("engine"),
            "is_the_patients_value": False, "why_not": list(authority_problems())}


def authority_problems() -> list:
    """Por qué un valor que viaja por esta ruta **no** es el del paciente. **Hoy nunca es vacía.**

    La primera es de la ruta; las demás se **reenvían** del sitio de escritura en vez de copiarse, para que una sola
    lista pueda quedarse desactualizada.
    """
    return [f"{THE_ROUTE_IS_NOT_A_READER}: la pantalla docente experimental sí la lee, la sala del residente no",
            *laboratory_site.authority_problems()]


def what_this_route_does_not_do() -> tuple:
    return ("no mueve la física: no recibe un estado para cambiarlo y una lectura nunca escribe",
            "no declara ningún tiempo de proceso del laboratorio: lo recibe, medido del motor que ya lo tiene",
            "no infiere el minuto en que el residente conoció un resultado: si nadie lo registró, dice que nadie lo leyó",
            "no concede autoridad: `authority_problems()` nunca está vacía",
            "no cambia lo que ve el residente: sólo la pantalla experimental docente la alcanza",
            "no corre fisiología y no importa el núcleo: importa sólo `laboratory_site`")
