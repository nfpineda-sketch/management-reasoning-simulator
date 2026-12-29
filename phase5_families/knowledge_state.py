"""Fisiología real contra información disponible: las cinco clases, generalizables a todas las familias.

**Autoriza esta capa** el punto 1 del mandato del 2026-12-29: «Resuelve TD-590 y TD-591 mediante un principio
arquitectónico generalizable a todas las familias clínicas», distinguiendo el estado fisiológico real del paciente
simulado, la información conocida por el residente, la disponible mediante exámenes solicitados, las variables que
el modelo realmente desconoce por falta de declaración, y las que no pueden determinarse de manera defendible.

LA FRASE QUE LO ORDENA TODO, del mismo mandato: «Que el residente desconozca el potasio no significa que el paciente
carezca de una concentración de potasio. Si el valor está declarado en el caso, el núcleo puede utilizarlo sin
necesariamente revelarlo al residente. Si el caso no lo declara, no inventes un valor normal ni un valor patológico.»

EL HALLAZGO: **el banco ya codificaba la distinción y nadie la había nombrado.** Las rutas que el núcleo publica en
`TRUTH_PATHS` caen en dos grupos que no son intercambiables:

- ``('observable', …)`` — lo que el residente ve **sin pedir nada**: presión, frecuencias, saturación, relleno,
  estado mental, glucemia capilar. Es a la vez fisiología real y conocimiento del residente.
- ``('investigations', …, 'result', …)`` — lo que existe en el paciente y el residente obtiene **si lo pide**:
  hemoglobina, potasio, lactato, gases. Es fisiología real y **no** es conocimiento del residente hasta que lo pida.

De ahí sale la resolución de `TD-590`. El potasio de los cuatro casos de bradicardia vive en
``investigations.basic_labs.result.potassium_mmol_l``: **el paciente tiene una concentración de potasio**, es un dato
del caso y el núcleo puede usarlo. La capa de la familia lo llamaba «desconocido» porque miraba sólo ``engine``, que
es la ruta de los **parámetros del motor**, no la de los datos del paciente. No eran dos verdades en conflicto: era
una fuente mirando en el sitio equivocado.

LA QUINTA CLASE NO ES LA CUARTA. Que un caso no declare una variable (`UNDECLARED`) se arregla declarándola. Que una
variable no se pueda determinar de forma defendible (`NOT_DEFENSIBLY_DETERMINABLE`) **no**: ahí el problema no es el
caso sino que no existe una manera fundada de fijarla, y declararla sería inventar. Separarlas importa porque la
cuarta es una tarea y la quinta es un límite.

LO QUE ESTA CAPA NO HACE. No inventa valores, no completa lo que el caso calla, no revela al residente nada que no
haya pedido, no escribe en ningún canal, no edita `clinical_core/` y no decide qué ve la pantalla. Sólo dice, de
cada variable de cada caso, **en qué clase está y con qué procedencia**.
"""

from __future__ import annotations

from typing import Mapping

from clinical_core import opioid_reference as orf
from clinical_core.state import CoreInvariantError

#: Las cinco clases del punto 1, en el orden en que el mandato las enuncia.
PHYSIOLOGICAL_AND_KNOWN = "PHYSIOLOGICAL_AND_KNOWN_TO_THE_RESIDENT"
PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED = "PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED"
UNDECLARED = "UNDECLARED_BY_THE_CASE_SO_THE_MODEL_DOES_NOT_KNOW_IT"
NOT_DEFENSIBLY_DETERMINABLE = "NOT_DEFENSIBLY_DETERMINABLE"

CLASSES = (PHYSIOLOGICAL_AND_KNOWN, PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED, UNDECLARED, NOT_DEFENSIBLY_DETERMINABLE)

#: Las CINCO distinciones que el mandato enumera, y dónde vive cada una. Son cinco distinciones y cuatro clases
#: ejecutables, porque **el estado fisiológico real es transversal y no una categoría paralela**: es precisamente lo
#: que comparten las dos primeras clases y lo que a las otras dos les falta. Decirlo así, en vez de inventar una
#: quinta constante, es lo que impide que «el paciente tiene un potasio» y «el residente ve un potasio» se mezclen.
MANDATE_DISTINCTIONS = {
    "estado fisiológico real del paciente simulado": (
        f"transversal: lo afirman {PHYSIOLOGICAL_AND_KNOWN} y {PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED}, y es "
        f"justamente lo que {UNDECLARED} y {NOT_DEFENSIBLY_DETERMINABLE} NO pueden afirmar"),
    "información conocida por el residente": PHYSIOLOGICAL_AND_KNOWN,
    "información disponible mediante exámenes solicitados": PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED,
    "variables que el modelo realmente desconoce por falta de declaración": UNDECLARED,
    "variables que no pueden determinarse de manera defendible": NOT_DEFENSIBLY_DETERMINABLE,
}

#: Qué significa cada clase para quien lee, dicho una sola vez.
MEANING = {
    PHYSIOLOGICAL_AND_KNOWN: ("el paciente tiene este valor y el residente lo ve al llegar, sin pedir nada: es "
                              "fisiología real y es conocimiento del residente"),
    PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED: ("el paciente tiene este valor y el residente lo obtiene SI LO PIDE: es "
                                           "fisiología real y el núcleo puede usarlo sin revelárselo"),
    UNDECLARED: ("el caso no lo declara, así que el modelo no lo sabe: no se sustituye por un valor normal ni por "
                 "uno patológico, y la vía que lo necesite queda sin leer"),
    NOT_DEFENSIBLY_DETERMINABLE: ("aunque el caso lo declarara, no existe hoy una manera fundada de fijarlo: "
                                  "declararlo sería inventar, y por eso esta clase NO se arregla declarándolo"),
}

#: Las variables que no se pueden determinar de forma defendible, cada una con la razón y la deuda que la sigue.
#: Una entrada aquí es una afirmación fuerte: dice que el problema no es el caso. Por eso cada una cita su medición.
NOT_DETERMINABLE = {
    "arrival_consciousness_recovery_constant": {
        "why": ("la constante de tiempo del retorno de la consciencia no está publicada para ninguna de las cinco "
                "causas, mientras que la de la pérdida sí lo está: los tres candidatos comparables difieren por "
                "casi dos órdenes de magnitud"),
        "debt": "TD-592",
    },
    "arrival_oxygen_debt": {
        "why": ("el banco no declara severidad de llegada en ninguna familia, y derivarla de los valores de ingreso "
                "sería equiparar lo observado al ingreso con el estado basal, que es justo lo que el mandato "
                "prohíbe"),
        "debt": "TD-586",
    },
}

#: Las rutas de `TRUTH_PATHS` que son parámetros del motor, no datos del paciente. Mirar aquí un dato del paciente
#: fue la causa de `TD-590`, así que la capa lo dice en vez de dejarlo implícito.
ENGINE_PARAMETER_PREFIX = "engine"


def _path_of(variable: str) -> tuple | None:
    return orf.TRUTH_PATHS.get(str(variable))


def _value_at(case: Mapping, path: tuple):
    value = case
    for key in path:
        try:
            value = value[key]
        except (KeyError, TypeError, IndexError):
            return None
    return value


def class_of_path(path: tuple | None) -> str | None:
    """En qué clase cae una ruta del caso, por su forma. `None` si la ruta no es de un dato del paciente.

    Es deliberadamente estructural: la clase sale de DÓNDE vive el dato en el caso, no de una lista de variables que
    habría que mantener al día cada vez que se añade una. Por eso el principio es generalizable: una familia nueva
    hereda la clasificación sin declarar nada.
    """
    if not path:
        return None
    head = str(path[0])
    if head == "observable":
        return PHYSIOLOGICAL_AND_KNOWN
    if head == "investigations":
        return PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED
    return None


def resolve(case: Mapping, variable: str) -> dict:
    """La resolución ÚNICA de una variable en un caso, con su procedencia explícita.

    Devuelve siempre las mismas claves, de modo que quien la lee no tenga que saber en qué clase cayó para leerla:

    - ``class``: una de las cinco;
    - ``value``: el valor, o ``None`` cuando el modelo no lo sabe. **Nunca un valor por omisión**;
    - ``known_to_the_resident``: si el residente lo tiene sin pedir nada;
    - ``available_if_requested``: si lo obtiene pidiéndolo;
    - ``usable_by_the_core``: si el núcleo puede usarlo. Es independiente de lo que el residente sepa, que es
      exactamente la separación que el mandato pide;
    - ``source``: la ruta del caso, o por qué no hay ninguna;
    - ``why``: el significado de la clase, para que un informe no tenga que reconstruirlo.
    """
    name = str(variable)
    if name in NOT_DETERMINABLE:
        row = NOT_DETERMINABLE[name]
        return {"class": NOT_DEFENSIBLY_DETERMINABLE, "value": None, "known_to_the_resident": False,
                "available_if_requested": False, "usable_by_the_core": False,
                "source": f"no determinable: {row['why']}", "why": MEANING[NOT_DEFENSIBLY_DETERMINABLE],
                "debt": row["debt"]}
    path = _path_of(name)
    kind = class_of_path(path)
    if kind is None:
        reason = (f"`{name}` no es un dato del paciente en las rutas que el núcleo publica"
                  if path is None else
                  f"`{name}` vive bajo `{path[0]}`, que son parámetros del motor y no datos del paciente")
        return {"class": UNDECLARED, "value": None, "known_to_the_resident": False,
                "available_if_requested": False, "usable_by_the_core": False,
                "source": reason, "why": MEANING[UNDECLARED]}
    value = _value_at(case, path)
    if value is None:
        return {"class": UNDECLARED, "value": None, "known_to_the_resident": False,
                "available_if_requested": False, "usable_by_the_core": False,
                "source": f"el caso no declara `{'.'.join(str(key) for key in path)}`",
                "why": MEANING[UNDECLARED]}
    return {"class": kind, "value": value,
            "known_to_the_resident": kind == PHYSIOLOGICAL_AND_KNOWN,
            "available_if_requested": kind == PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED,
            "usable_by_the_core": True,
            "source": ".".join(str(key) for key in path), "why": MEANING[kind]}


def resolve_in_bank(family: str, case_id: str, variable: str) -> dict:
    """La resolución de una variable en un caso del banco."""
    import phase5_families.arrival as arrival

    return resolve(arrival.bank_case(family, case_id), variable)


def knowledge_map(case: Mapping) -> dict:
    """Todas las variables autorizadas de un caso, cada una con su clase. El mapa completo de qué se sabe de quién."""
    import phase5_families.arrival as arrival

    return {name: resolve(case, name) for name in arrival.AUTHORED_ITEMS}


def by_class(case: Mapping) -> dict:
    """El mapa agrupado por clase, para contar sin recorrer."""
    grouped = {kind: [] for kind in CLASSES}
    for name, row in knowledge_map(case).items():
        grouped[row["class"]].append(name)
    return {kind: tuple(sorted(names)) for kind, names in grouped.items()}


def what_the_resident_knows(case: Mapping) -> tuple:
    """Sólo lo que el residente tiene al llegar. Lo que el núcleo use de más **no** entra aquí."""
    return by_class(case)[PHYSIOLOGICAL_AND_KNOWN]


def what_the_core_may_use(case: Mapping) -> tuple:
    """Lo que el núcleo puede usar: lo conocido más lo disponible si se pide. Es un superconjunto del anterior."""
    grouped = by_class(case)
    return tuple(sorted(grouped[PHYSIOLOGICAL_AND_KNOWN] + grouped[PHYSIOLOGICAL_AVAILABLE_IF_REQUESTED]))


def knowledge_problems(case: Mapping) -> list:
    """Lo que haría inválida una resolución. Vacío significa que las cinco clases se sostienen sobre este caso."""
    problems = []
    mapped = knowledge_map(case)
    for name, row in mapped.items():
        if row["class"] not in CLASSES:
            problems.append(f"{name}: clase desconocida {row['class']!r}")
        if row["value"] is None and row["usable_by_the_core"]:
            problems.append(f"{name}: el núcleo podría usar un valor que no existe")
        if row["value"] is not None and not row["usable_by_the_core"]:
            problems.append(f"{name}: hay valor y se declara inusable")
        if row["known_to_the_resident"] and row["available_if_requested"]:
            problems.append(f"{name}: no puede estar a la vez visto y por pedir")
        if not str(row.get("source") or "").strip():
            problems.append(f"{name}: sin procedencia")
    known = set(what_the_resident_knows(case))
    usable = set(what_the_core_may_use(case))
    if not known <= usable:
        problems.append("el núcleo no puede usar algo que el residente ya ve")
    return problems


#: Las variantes de prueba que el punto 1 autoriza: «Autoriza variantes de prueba que permitan verificar estos
#: estados sin modificar silenciosamente el banco histórico.» Cada una **deriva** de un caso del banco y vive sólo
#: en memoria: el banco no se toca, y por eso no hay nada que revertir.
PROBE_WITHHELD = "WITHHOLD_THE_VARIABLE"
PROBE_WRITTEN_SOMEWHERE_ELSE = "WRITE_THE_VARIABLE_OUTSIDE_ITS_PUBLISHED_PATH"
PROBES = (PROBE_WITHHELD, PROBE_WRITTEN_SOMEWHERE_ELSE)


def probe_variant(case: Mapping, variable: str, probe: str) -> dict:
    """Una variante de prueba de un caso, derivada y en memoria, para ejercitar una clase que el banco no ejercita.

    No modifica el caso recibido ni el banco: copia lo que necesita y devuelve la copia, marcada con su procedencia
    en ``_probe`` para que nadie la confunda con un caso real. `TD-591` existía porque ninguno de los cuatro casos de
    la bradicardia deja el potasio sin declarar, así que el estado `UNDECLARED` no se podía comprobar sobre material
    real sin inventar un caso. Con `PROBE_WITHHELD` se comprueba quitándoselo a uno que sí lo tiene, que es la
    manipulación mínima y reversible por construcción.

    - `PROBE_WITHHELD`: quita la variable de su ruta, de modo que el caso pasa a no declararla;
    - `PROBE_WRITTEN_SOMEWHERE_ELSE`: la quita de su ruta y la escribe en ``observable``, para comprobar que eso
      **no** la vuelve conocida por el residente. Es el control negativo de la capa: la clase de una variable es una
      propiedad de **la ruta que el núcleo publica para ella**, no algo que un caso pueda cambiar escribiéndola en
      otro sitio. Y es clínicamente correcto: un potasio no se ve mirando al paciente, hay que pedir el laboratorio;
      una glucemia capilar sí, y por eso su ruta publicada es ``observable``.
    """
    if str(probe) not in PROBES:
        raise CoreInvariantError(f"{probe!r} no es una variante de prueba de esta capa")
    path = _path_of(str(variable))
    if not path:
        raise CoreInvariantError(f"`{variable}` no es un dato del paciente en las rutas que el núcleo publica")
    import copy

    derived = copy.deepcopy(dict(case))
    holder = derived
    for key in path[:-1]:
        holder = holder.setdefault(key, {}) if isinstance(holder, dict) else holder
    value = holder.pop(path[-1], None) if isinstance(holder, dict) else None
    if str(probe) == PROBE_WRITTEN_SOMEWHERE_ELSE:
        if value is None:
            raise CoreInvariantError(f"no se puede mover `{variable}`: el caso no lo declara")
        derived.setdefault("observable", {})[str(variable)] = value
    derived["_probe"] = {"of_case": case.get("id"), "variable": str(variable), "probe": str(probe),
                         "note": "variante de prueba derivada en memoria; el banco histórico no se modificó"}
    return derived


def probe_covers_every_class(case: Mapping, variable: str) -> dict:
    """Las clases que una variable recorre en este caso y en sus variantes de prueba. Cierra `TD-591`.

    Devuelve qué clase da cada versión, de modo que una prueba pueda comprobar que los estados **se ejercitan sobre
    material derivado de un caso real** en vez de quedar sólo descritos. `PROBE_WRITTEN_SOMEWHERE_ELSE` es el control
    negativo: su resultado **debe** coincidir con el de `PROBE_WITHHELD`, porque escribir un valor fuera de su ruta
    publicada no se lo enseña al residente ni se lo da al núcleo.
    """
    out = {"as_in_the_bank": resolve(case, variable)["class"]}
    for probe in PROBES:
        try:
            out[probe] = resolve(probe_variant(case, variable, probe), variable)["class"]
        except CoreInvariantError as error:
            out[probe] = f"NOT_APPLICABLE: {error}"
    return out


def what_this_layer_does_not_do() -> tuple:
    return (
        "no inventa ningún valor, ni normal ni patológico, para lo que el caso calla",
        "no completa, hereda ni infiere lo que una ruta no dice",
        "no revela al residente nada que no haya pedido: decir que un valor es usable por el núcleo NO lo muestra",
        "no escribe en ningún canal, no edita `clinical_core/` y no decide qué ve la pantalla",
        "no convierte una variable no determinable en una declarable: son dos clases distintas a propósito",
        "no modifica el banco histórico: una variante de prueba se deriva en memoria y se marca con `_probe`",
    )
