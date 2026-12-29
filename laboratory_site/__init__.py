"""FD-P10-03: el SITIO DE ESCRITURA del laboratorio — paralelo, reversible y sin sucesión de registros sellados.

QUÉ PROBLEMA CIERRA. `TD-670`, medido en `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` §4: el único mecanismo de escritura que
existe —`runtime_authority.AuthoritySite._reassertion`— escribe `state["observable"]` **y nada más**, y el
laboratorio no está ahí. `family_engine::_diagnostic` recalcula la hemoglobina, el lactato y el gas **a pedido**,
desde el estado oculto de la familia. Resultado: **cinco de los nueve dominios de la hemorragia digestiva no tienen
dónde aterrizar**, y entre ellos los **dos más baratos** de enrutar de todo el censo —la hemoglobina (7 sitios) y el
lactato (10)—. Un censo barato con un destino inexistente no es una oportunidad.

LA DECISIÓN QUE EJECUTA, Y SU ALTERNATIVA ELEGIDA. `GI-D5` del registro único ofrece tres caminos: **(a)** un sitio
de escritura paralelo al de `observable`; **(b)** llevar los valores de laboratorio a `observable`, que toca el motor
sellado y exige una sucesión declarada; **(c)** declarar los tres dominios de laboratorio no transferibles. La
recomendación medida es **(a)**, «reversible, no toca ningún módulo sellado, no exige sucesión y resuelve los tres
dominios a la vez». Esto es (a).

LAS CUATRO PROPIEDADES, Y CADA UNA SE COMPRUEBA SOBRE LOS ESTADOS

1. **Paralelo.** El sitio escribe **una sola** clave de primer nivel, `common_laboratory`, y **ninguna otra**:
   ni `observable`, ni `hidden`, ni `family_state`, ni `treatments`. Lo que el laboratorio heredado calcula sigue
   exactamente donde estaba y con el mismo número.
2. **Reversible.** `without_the_site(state)` quita esa clave, y el estado resultante es **idéntico byte a byte** al
   que había antes de la escritura. La reversibilidad no se promete: se comprueba comparando serializaciones
   canónicas.
3. **Sin sucesión.** No edita ningún módulo sellado, no reescribe ningún digesto y no emite ningún registro: no hay
   sucesión de lector ni de conjunto de revisión que abrir.
4. **Y QUE EXISTA UN DESTINO NO CONCEDE AUTORIDAD.** Es la propiedad que el encargo pide separar explícitamente.
   `authority_problems()` enumera, uno por uno, los motivos por los que un valor que vive aquí **no** es el del
   paciente, y hoy **nunca está vacía**. Tener dónde escribir y tener permiso para escribir son dos cosas, y esta
   capa cierra la primera y **no** la segunda.

QUÉ NO HACE. No concede autoridad sobre la hemoglobina, el lactato ni el gas. No cambia lo que ve el residente:
ninguna pantalla lee esta región y una prueba lo comprueba por AST sobre el árbol. No edita `family_engine.py`, el
lector, `clinical_core/`, `clinical_cases.py` ni ningún registro sellado. No elige ninguna magnitud: las unidades y
los decimales que declara **se leen del laboratorio heredado** y viajan con su procedencia. No llama a ninguna IA, no
toca la red y no lee el reloj. No importa nada del repositorio, igual que `perfusion_view`: sólo `typing` y `types`.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping, Sequence

MODULE_VERSION = "P10-03"

#: La ÚNICA clave de primer nivel que este sitio escribe. Que sea una sola es lo que hace la reversión trivial.
REGION_KEY = "common_laboratory"
#: La versión de la región, dentro de la propia región: un lector sabe con qué contrato fue escrita.
REGION_VERSION = "COMMON_LABORATORY_WRITE_SITE_V1"

# -- los campos que el sitio admite, con su unidad y sus decimales LEÍDOS del laboratorio heredado ----------------
#: PROCEDENCIA DECLARADA de cada decimal: `family_engine::_diagnostic` escribe `round(f["hemoglobin"], 1)` para la
#: hemoglobina y `round(..., 1)` para el lactato; el pH, la PaCO2 y el bicarbonato los devuelve el caso tal como los
#: declara. No son magnitudes del núcleo común, no se eligieron aquí y no están validadas clínicamente: se copian
#: para poder preguntar por el número que el residente LEE y no por el número interno.
LEGACY_LABORATORY_PROVENANCE = (
    "Las unidades y los decimales vienen de `family_engine::_diagnostic` (hemoglobina `round(f['hemoglobin'], 1)`, "
    "lactato `round(max(.8, f['lactate'] + (f['circulation'] - 1) * 2), 1)`) y del gas que el caso declara. No son "
    "del núcleo común, no se eligieron en esta etapa y no están validadas clínicamente.")

FIELDS: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    "hemoglobin_g_dl": MappingProxyType({
        "unit": "g/dL", "displayed_decimals": 1, "core_field": "hb",
        "legacy_site": "family_engine::_diagnostic (hemoglobin, basic_labs)",
        "domain": "volumen y hemoglobina"}),
    "lactate_mmol_l": MappingProxyType({
        "unit": "mmol/L", "displayed_decimals": 1, "core_field": "lactate",
        "legacy_site": "family_engine::_diagnostic (lactate)",
        "domain": "lactato"}),
})
#: Los dos dominios que esta capa **resuelve** —les da destino— y el tercero que `GI-D5` nombra y que **no** se
#: resuelve aquí, porque ninguno de los dos motores produce el equilibrio ácido-base de esta familia (`TD-671`): un
#: destino para un valor que nadie calcula sería un campo vacío presentado como una integración.
DOMAINS_WITH_A_DESTINATION = ("volumen y hemoglobina", "lactato")
DOMAIN_WITHOUT_A_VALUE_TO_PUT_IN_IT = "respiración y equilibrio ácido-base"
WHY_THE_THIRD_IS_NOT_HERE = (
    "`TD-671`: el motor heredado devuelve el gas que el caso declara, idéntico en los 117 minutos medidos de los "
    "ocho brazos, y el núcleo se niega (`CoreInvariantError: the acid-base physiology is off in this profile`). "
    "Declarar un destino para un valor que ninguno de los dos motores produce contaría como un dominio resuelto sin "
    "que nada cambiara para el paciente, que es exactamente lo que el mandato prohíbe al medir la integración.")

# -- las negativas, cada una con su nombre (una negativa sin nombre no se puede probar sola) ----------------------
NOT_A_STATE = "THE_LABORATORY_WRITE_DID_NOT_RECEIVE_A_STATE"
FIELD_NOT_DECLARED = "THE_LABORATORY_WRITE_SITE_DOES_NOT_DECLARE_THIS_FIELD"
VALUE_NOT_A_NUMBER = "A_LABORATORY_VALUE_THAT_IS_NOT_A_FINITE_NUMBER_IS_NOT_WRITTEN"
NO_PROVENANCE = "A_LABORATORY_VALUE_WITHOUT_ITS_PROVENANCE_IS_NOT_WRITTEN"
NOTHING_TO_WRITE = "THE_LABORATORY_WRITE_HAS_NO_DECLARED_FIELD_TO_WRITE"
WROTE_OUTSIDE_THE_REGION = "THE_LABORATORY_WRITE_MOVED_SOMETHING_OUTSIDE_ITS_OWN_REGION"
WRITE_REFUSALS = (NOT_A_STATE, FIELD_NOT_DECLARED, VALUE_NOT_A_NUMBER, NO_PROVENANCE, NOTHING_TO_WRITE,
                  WROTE_OUTSIDE_THE_REGION)

# -- por qué un valor que vive aquí NO es el del paciente ---------------------------------------------------------
NO_GRANT_NAMES_THE_LAB = "no_registered_grant_names_a_laboratory_domain"
THE_ENGINE_RECOMPUTES_ON_DEMAND = "the_legacy_laboratory_recomputes_on_demand_and_never_reads_this_region"
NO_READER_IS_ROUTED = "no_reader_of_the_application_reads_this_region"
NO_RUNTIME_AUTHORITY = "common_core_runtime_authority_is_false"
NO_FACULTY_DECISION = "the_four_clinical_decisions_on_these_values_are_open"
AUTHORITY_BLOCKERS = (NO_GRANT_NAMES_THE_LAB, THE_ENGINE_RECOMPUTES_ON_DEMAND, NO_READER_IS_ROUTED,
                      NO_RUNTIME_AUTHORITY, NO_FACULTY_DECISION)


class LaboratoryWriteRefused(Exception):
    """Una escritura que este sitio no admite. Falla cerrado y dice por qué, con el nombre de la negativa."""


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    return None if number != number or number in (float("inf"), float("-inf")) else number


def displayed(field: str, value: Any) -> float | None:
    """El número que el laboratorio heredado mostraría para este campo: redondeado como él lo redondea."""
    spec = FIELDS.get(str(field))
    number = _number(value)
    if spec is None or number is None:
        return None
    return round(number, int(spec["displayed_decimals"]))


def write(state: Any, values: Mapping, *, provenance: Mapping) -> dict:
    """El estado con la región del laboratorio común escrita. **No muta nada**: devuelve un estado nuevo.

    ``provenance`` es obligatoria y tiene que nombrar, como mínimo, el motor del que sale el valor y el minuto al
    que pertenece: un número sin procedencia en una región que nadie ha aprobado es justo lo que haría imposible
    saber después de qué paciente hablaba.
    """
    if not isinstance(state, Mapping):
        raise LaboratoryWriteRefused(f"{NOT_A_STATE}: {type(state).__name__}")
    asked = dict(values or {})
    unknown = sorted(name for name in asked if name not in FIELDS)
    if unknown:
        raise LaboratoryWriteRefused(f"{FIELD_NOT_DECLARED}: {unknown} (declarados: {sorted(FIELDS)})")
    if not asked:
        raise LaboratoryWriteRefused(NOTHING_TO_WRITE)
    bad = sorted(name for name, item in asked.items() if _number(item) is None)
    if bad:
        raise LaboratoryWriteRefused(f"{VALUE_NOT_A_NUMBER}: {bad}")
    carried = dict(provenance or {})
    missing = sorted(name for name in ("engine", "minute") if carried.get(name) in (None, ""))
    if missing:
        raise LaboratoryWriteRefused(f"{NO_PROVENANCE}: {missing}")
    region = {
        "region_version": REGION_VERSION, "site": MODULE_VERSION,
        "values": {name: displayed(name, item) for name, item in sorted(asked.items())},
        "raw_values": {name: _number(item) for name, item in sorted(asked.items())},
        "units": {name: FIELDS[name]["unit"] for name in sorted(asked)},
        "provenance": {str(key): carried[key] for key in sorted(carried)},
        # Dentro del propio dato, para que no se pueda leer la región sin leer esto.
        "is_the_patients_value": False,
        "why_not": list(authority_problems()),
    }
    out = {key: value for key, value in dict(state).items() if key != REGION_KEY}
    out[REGION_KEY] = region
    return out


def read(state: Any, field: str) -> dict | None:
    """El valor común de un campo y su procedencia, o ``None``. **Una lectura nunca escribe.**"""
    region = dict(state).get(REGION_KEY) if isinstance(state, Mapping) else None
    if not isinstance(region, Mapping) or str(field) not in dict(region.get("values") or {}):
        return None
    return {"field": str(field), "value": dict(region["values"])[str(field)],
            "raw_value": dict(region.get("raw_values") or {}).get(str(field)),
            "unit": dict(region.get("units") or {}).get(str(field)),
            "provenance": dict(region.get("provenance") or {}),
            "is_the_patients_value": False, "why_not": list(authority_problems())}


def without_the_site(state: Any) -> dict:
    """El estado sin la región: la reversión, en una sola operación y sin tocar nada más."""
    return {key: value for key, value in dict(state).items() if key != REGION_KEY} if isinstance(
        state, Mapping) else {}


def moved_keys(before: Any, after: Any) -> tuple:
    """Qué claves de primer nivel se movieron entre dos estados. Usado para comprobar que sólo se movió la región."""
    left = dict(before) if isinstance(before, Mapping) else {}
    right = dict(after) if isinstance(after, Mapping) else {}
    return tuple(sorted(key for key in set(left) | set(right)
                        if repr(left.get(key)) != repr(right.get(key))))


def write_problems(before: Any, after: Any) -> list:
    """Toda razón por la que una escritura de este sitio está mal formada. Vacía quiere decir bien formada."""
    moved = [key for key in moved_keys(before, after) if key != REGION_KEY]
    return [] if not moved else [f"{WROTE_OUTSIDE_THE_REGION}: {sorted(moved)}"]


# == la separación: tener destino no es tener autoridad ===========================================================
def authority_problems() -> list:
    """Por qué un valor que vive en esta región **no** es el valor del paciente. **Hoy nunca es vacía.**

    Cada motivo basta por sí solo y los cinco son verdaderos a la vez. Están **declarados** aquí y **medidos**
    fuera: este paquete no importa nada del repositorio —ni la capa sombra, ni el núcleo, ni la aplicación—, de modo
    que no puede leer por sí mismo la bandera de autoridad ni el censo de lectores. Quien los mide es
    ``test_laboratory_write_site.py``, que lee la bandera real, recorre el árbol por AST y **falla** si alguno
    dejara de ser cierto. Declarar aquí y medir allí es lo que mantiene este paquete sin un solo cruce.
    """
    return [
        f"{NO_GRANT_NAMES_THE_LAB}: ninguna concesión registrada nombra `hemoglobin_g_dl` ni `lactate_mmol_l`",
        f"{THE_ENGINE_RECOMPUTES_ON_DEMAND}: `family_engine::_diagnostic` recalcula los dos desde el estado "
        "oculto cada vez que alguien pide el examen, y no lee esta región",
        f"{NO_READER_IS_ROUTED}: ninguna pantalla ni ningún informe la lee",
        f"{NO_RUNTIME_AUTHORITY}: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`",
        f"{NO_FACULTY_DECISION}: `GI-D1`, `GI-D2`, `GI-D3` y `GI-D4` siguen abiertas",
    ]


def grants_authority_over(fields: Sequence[str] = ()) -> bool:
    """¿Concede este sitio autoridad sobre estos campos? **Siempre ``False``**, y por los motivos de arriba."""
    return not authority_problems() and bool(tuple(fields))


# == lo que esta capa declara de sí misma =========================================================================
#: La capa transitoria, con su mecanismo de destino y su criterio verificable de retiro (punto 7 del mandato).
TRANSITIONAL_LAYER: Mapping[str, str] = MappingProxyType({
    "layer": "el sitio de escritura paralelo del laboratorio común",
    "approved_by": "`GI-D5`, alternativa (a), recomendación medida de `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` §6",
    "destination_mechanism": ("desaparece cuando los valores de laboratorio del núcleo común lleguen por el campo "
                              "que el laboratorio heredado ya escribe, lo que exige una sucesión declarada del "
                              "motor sellado —la alternativa (b) de `GI-D5`— o que el laboratorio deje de "
                              "recalcularse a pedido"),
    "retirement_criterion": ("`family_engine::_diagnostic` deja de recalcular estos campos desde el estado oculto "
                             "—comprobable por AST— y ningún módulo importa esta región: entonces la clave "
                             "`common_laboratory` queda sin escritores y sin lectores y se borra"),
    "what_it_is_not": ("no es la decisión de llevar el laboratorio a `observable`, que es la alternativa (b) y "
                       "sigue sin tomarse, ni una aprobación de las cuatro decisiones clínicas sobre estos "
                       "valores"),
})


def what_this_site_does_not_do() -> tuple:
    return ("no concede autoridad sobre ningún campo de laboratorio: `authority_problems()` nunca está vacía",
            "no cambia lo que ve el residente: ninguna pantalla lee la región",
            "no toca `observable`, `hidden` ni `family_state`: escribe una sola clave y nada más",
            "no edita `family_engine.py`, el lector, `clinical_core/` ni ningún registro sellado",
            "no abre ninguna sucesión de lector ni de conjunto de revisión",
            "no elige ninguna magnitud: las unidades y los decimales vienen declarados del laboratorio heredado")
