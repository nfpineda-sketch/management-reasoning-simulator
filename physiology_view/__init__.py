"""FD-ROUTE-01: la INTERFAZ FISIOLÓGICA EXPLÍCITA del dominio de presión (`sbp`, `dbp`, `map`).

QUÉ ES. La vista por la que un lector **pide** un valor de presión para sí mismo en vez de sacarlo del estado, con
la procedencia **dentro del propio valor**. Es, para el dominio de presión, lo que `observable_view.py` es para la
palabra del estado de consciencia (`observable_view.FIELD`): el mismo patrón, el mismo reparto de responsabilidades
y la misma compuerta que falla cerrado. El nombre de aquel campo no se escribe aquí a propósito: la auditoría de sus
lectores empareja por texto, y una mención en prosa aparecería en su inventario como un sitio sin clasificar.
`docs/PHASE3_INTEGRATION_COST.md` midió 121 sitios de lectura del dominio y **0** enrutados; ésta es la vista que
el apartado 6 de ese documento nombraba como la pieza de código que faltaba («una función por la que cada lector
pide el valor PARA SÍ y recibe el heredado mientras nadie decida otra cosa»).

LAS CUATRO REGLAS, ESTRUCTURALES Y NO PROMETIDAS:

  1. **Por omisión no hay vista.** Con el interruptor del operador apagado —que es el estado de omisión—
     `pressure_for` devuelve **el mismo objeto** que el estado guarda (identidad `is`, no sólo igualdad), y
     `required_pressure_for` levanta el **mismo** `KeyError` que levantaba `observable[campo]`. El árbol se
     comporta exactamente como antes porque la vista no construye nada.
  2. **Con el interruptor encendido, el valor es el heredado y lleva su procedencia dentro.** El portador es una
     subclase de `int` o de `float`: vale lo mismo, se imprime igual, entra en la misma aritmética y en el mismo
     JSON, y además sabe de qué motor viene. La procedencia no viaja al lado del valor, en un campo paralelo que
     alguien pueda olvidar de copiar: viaja **en** el valor.
  3. **Ningún lector puede ver el valor del núcleo común.** `COMMON_VIEW_READERS` está **vacío** y
     `common_view_problems()` nombra, además, que el resto del dominio sigue sin enrutar. Mientras eso valga, no
     hay configuración, bandera ni superposición que le dé a un lector un valor que no sea el heredado.
  4. **La comparación no es una lectura.** `compare()` pone lado a lado el valor heredado y el del núcleo común en
     sombra, declara los dos motores y **nunca** devuelve el del núcleo como el valor del lector. Una comparación
     mal formada —campo que no es del dominio, lector no enrutado, valor que no es un número, motor no
     declarado— falla cerrado y **nombra el campo**, igual que `test_physiology_provenance.present()`.

EL EJE DE PROCEDENCIA NO ES NUEVO. Las etiquetas de motor son, literalmente, las de
`test_physiology_provenance.ENGINES`, y `test_phase4_pressure_view.py` falla si dejan de ser idénticas. Esta vista
no deriva la procedencia **heredada** —que depende del caso, de la orden y de lo que la familia declara modelar, y
la deriva `test_physiology_provenance.reading()` a partir de `TD-227`—: declara el **motor de registro**, que es el
eje que un lector necesita para no presentar como del núcleo algo que escribió el motor heredado.

QUÉ NO HACE, Y NO PUEDE HACER. No amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y esta
vista no lo lee, no lo escribe y no lo toca. No abre ninguna compuerta, no concede nada, no escribe en ningún
almacén, no cambia lo que ve el residente y no entra en ninguna puntuación. No importa **nada** del repositorio
—ni `clinical_core`, ni la capa de la Fase 3, ni la aplicación—: lo único que importa es `os`, para leer el
interruptor, y `typing`/`types`. Por eso no es un cruce nuevo hacia el núcleo y no pertenece a la capa declarada
(`runtime_shadow.LAYER_SOURCES`), cuyo digesto cubren los artefactos ya publicados.

POR QUÉ ES UN PAQUETE Y NO UN MÓDULO DE LA RAÍZ. Un registro sellado fija en **351** el número de módulos de la
raíz sin prefijo `test_`, y la regla vigente es que un módulo nuevo de la raíz lleva ese prefijo. Un módulo con
prefijo `test_` es, por la convención de este repositorio, uno que **ningún módulo del tiempo de ejecución
importa** —y a esta vista la importan `app.py` y `clinical_physiology.py`—. Un paquete no es un módulo de la raíz:
no añade ninguno, el conteo sigue en 351 y la vista queda donde le corresponde, en el tiempo de ejecución.
"""
from __future__ import annotations

import os
from types import MappingProxyType
from typing import Any, Mapping

#: El dominio: los tres canales que la concesión viva de desarrollo nombra (`runtime_authority.AUTHORITY_DOMAIN`).
FIELDS = ("sbp", "dbp", "map")

# == 1 · el eje de procedencia, que es el que ya existe =========================================================
#: El motor de familias heredado: hoy, la única autoridad en tiempo de ejecución del simulador.
LEGACY_ENGINE = "LEGACY_FAMILY_ENGINE"
#: El núcleo común corriendo en sombra: calcula, no gobierna y no llega al residente.
COMMON_CORE_SHADOW = "COMMON_CORE_SHADOW_WITHOUT_AUTHORITY"
#: La autoridad viva de desarrollo de presión de GI, en un minuto que comprometió y bajo su concesión publicada.
CERTIFIED_AUTHORITY = "CERTIFIED_DEVELOPMENT_PRESSURE_AUTHORITY"
#: Los tres motores que pueden producir un valor de presión. Las etiquetas son las de
#: `test_physiology_provenance.ENGINES`; una prueba falla si dejan de serlo.
ENGINES = (LEGACY_ENGINE, COMMON_CORE_SHADOW, CERTIFIED_AUTHORITY)
#: La procedencia por motor cuando NO es la heredada. La heredada la deriva `TD-227` del caso y de la orden, y esta
#: vista no la reescribe: por eso el motor heredado no está aquí.
PROVENANCE_OF_ENGINE = MappingProxyType({
    COMMON_CORE_SHADOW: "COMMON_CORE_SHADOW_NO_AUTHORITY",
    CERTIFIED_AUTHORITY: "CERTIFIED_DEVELOPMENT_AUTHORITY_COMMITTED_MINUTE",
})
SAYS = MappingProxyType({
    LEGACY_ENGINE: ("la escribió el motor de familias heredado, que es y ha sido la única autoridad en tiempo de "
                    "ejecución (`COMMON_CORE_RUNTIME_AUTHORITY = False`)"),
    COMMON_CORE_SHADOW: ("la calculó el núcleo común en sombra: no tiene autoridad en tiempo de ejecución, no la "
                         "ve el residente y no entra en ninguna puntuación"),
    CERTIFIED_AUTHORITY: ("la escribió la autoridad viva de desarrollo de presión en un minuto que comprometió, "
                          "bajo la concesión que su ancla nombra"),
})

# == 2 · el interruptor del operador, apagado por omisión =======================================================
#: El interruptor. Apagado por omisión: sin él, esta vista no construye nada y el árbol se comporta como antes.
SWITCH = "MRS_PHASE4_PRESSURE_VIEW"
MODE_OFF = "off"
MODE_ROUTED = "routed"
MODES = (MODE_OFF, MODE_ROUTED)


def _named_in_secrets(name: str) -> bool:
    """Si el archivo de Secrets de un despliegue trae esta clave. Cualquier fallo se lee como «no está».

    Es, a propósito, la misma comprobación que `runtime_shadow._named_in_secrets`: Streamlit copia cada clave
    escalar de `secrets.toml` a `os.environ`, así que leer sólo el entorno dejaría que un Secret con este nombre
    encendiera la vista en silencio.
    """
    try:
        import streamlit
        return name in streamlit.secrets
    except Exception:
        return False


def mode(environ: Mapping[str, str] | None = None) -> str:
    """El modo de esta vista en este proceso. Sin valor, vacío o desconocido es OFF, y un Secret no la enciende."""
    value = str((environ if environ is not None else os.environ).get(SWITCH, "") or "").strip().lower()
    if value != MODE_ROUTED:
        return MODE_OFF
    return MODE_OFF if _named_in_secrets(SWITCH) else MODE_ROUTED


# == 3 · los lectores enrutados: el primer lote =================================================================
#: Lo que hoy le pasa a todo lector enrutado: lee el valor heredado, cualquiera que sea el estado de la vista.
FREEZE = "FREEZE_TO_LEGACY_WHILE_THE_DOMAIN_IS_UNROUTED"
#: El criterio del grupo A, derivado y no elegido a gusto. Se comprueba volviendo a medir sobre el commit base.
BATCH_CRITERIA = (
    "Del orden de menor coste que `docs/PHASE3_INTEGRATION_COST.md` publica, los sitios de `N1_PANTALLA` que "
    "cumplen las dos condiciones de menor riesgo: `dependientes == 0`, de modo que ninguna función llama a ésta "
    "ni transitivamente y el enrutado no se propaga por el grafo de llamadas; y módulo FUERA de la capa declarada "
    "de la Fase 3 (`runtime_shadow.LAYER_SOURCES`), porque enrutar un módulo de esa capa obliga a que esta vista "
    "entre en ella y mueve el digesto de capa que llevan los artefactos ya publicados."
)
#: El criterio del grupo B, que sale de la medición que ESTE ciclo hizo y que `TD-311` decía que faltaba: correr la
#: aplicación. De los 67 sitios de `N1_PANTALLA` que hay hoy, un encuentro completo ejecuta **dos**
#: —`resuscitation_room.py::monitor_html`, 25 a 29 veces, y `encounter_generator.py::generate_encounter`, una—; el
#: grupo A no ejecuta ninguno. Sin un lector ejecutado, comprobar que la pantalla no cambió no comprueba nada: por
#: eso el lote lleva el más barato de los dos ejecutados (4 dependientes frente a 27).
EXECUTED_CRITERIA = (
    "El sitio de `N1_PANTALLA` con menos dependientes que un encuentro real EJECUTA, medido corriendo la "
    "aplicación con un perfilador sobre dos perfiles completos (hemorragia digestiva y síndrome coronario agudo): "
    "`resuscitation_room.py::monitor_html`, el monitor que el residente mira."
)
#: El grupo A, en el orden publicado. Son los sitios 4 a 7 de los 69 de `N1_PANTALLA` en el commit base: los tres
#: primeros (`runtime_authority.py`, `runtime_authority_pair.py`) y los sitios 8 y 9 quedan fuera por la segunda
#: condición. Ninguno de los cuatro se ejecuta en un encuentro de familia: uno es código muerto que `app.py` no
#: llama y los otros tres son del motor de casos generados, al que un encuentro del banco no entra.
BATCH_A = (
    "app.py::_perfusion_response_direction",
    "clinical_physiology.py::amiodarone_transition",
    "clinical_physiology.py::apply_natural_disease",
    "clinical_physiology.py::cardioversion_transition",
)
#: El grupo B: el lector EJECUTADO.
BATCH_B = ("resuscitation_room.py::monitor_html",)
#: El primer lote entero.
FIRST_BATCH = tuple(sorted(BATCH_A + BATCH_B))
#: Los lectores que piden el valor por esta vista, cada uno por su propio nombre (`módulo.py::función`).
ROUTED_READERS = MappingProxyType({
    "app.py::_perfusion_response_direction": FREEZE,      # la dirección de la respuesta de perfusión en la revisión
    "clinical_physiology.py::amiodarone_transition": FREEZE,     # la caída transitoria de la carga de amiodarona IV
    "clinical_physiology.py::apply_natural_disease": FREEZE,     # el reloj clínico del motor de casos generados
    "clinical_physiology.py::cardioversion_transition": FREEZE,  # la fracción atribuible a la FA tras convertir
    "resuscitation_room.py::monitor_html": FREEZE,        # la NIBP del monitor de cabecera: lo que el residente ve
})
#: Los lectores que reciben el OBSERVABLE y no el estado, y a los que esta vista, por eso, no les puede decir qué
#: motor escribió el valor: siempre responden el heredado. Cambiar la firma de un lector del encuentro para que
#: reciba el estado es una decisión arquitectónica, y no se toma enrutando.
READERS_WITHOUT_THE_STATE = frozenset({"resuscitation_room.py::monitor_html"})
#: Los lectores que una decisión docente POSTERIOR podría dejar ver el valor del núcleo común. **Vacío**: hoy
#: ningún lector ve otra cosa que el valor heredado.
COMMON_VIEW_READERS: frozenset = frozenset()
#: Que el resto del dominio sigue sin enrutar. Mientras sea verdad, ninguna superposición puede llegar a un lector:
#: lo midió la capa de coste —121 sitios, de los que este lote enruta 4— y sólo una decisión docente lo cambia.
UNROUTED_DOMAIN_READERS_REMAIN = True


class PressureViewError(ValueError):
    """Una lectura o una comparación que no puede salir: o no dice de qué motor viene, o dice uno que no le toca."""


# == 4 · el portador: la procedencia DENTRO del valor ===========================================================
class PressureInt(int):
    """Un entero que vale exactamente lo que valía y que además sabe de qué motor viene."""

    engine: str
    field: str
    reader: str

    @property
    def provenance(self) -> str | None:
        return PROVENANCE_OF_ENGINE.get(self.engine)

    @property
    def says(self) -> str:
        return SAYS[self.engine]


class PressureFloat(float):
    """Lo mismo, para un valor que el estado guarda como `float`."""

    engine: str
    field: str
    reader: str

    @property
    def provenance(self) -> str | None:
        return PROVENANCE_OF_ENGINE.get(self.engine)

    @property
    def says(self) -> str:
        return SAYS[self.engine]


def carry(value: Any, *, engine: str, field: str, reader: str) -> Any:
    """El valor con su motor dentro. Un valor que no es un número se devuelve TAL CUAL: `None` no puede llevar nada.

    No miente por omisión: lo que no puede llevar su procedencia dentro se devuelve sin inventarle una, y
    `engine_of()` dice entonces que no la lleva.
    """
    if str(engine) not in ENGINES:
        raise PressureViewError(f"{field}: {engine!r} no es un motor de registro de este repositorio")
    if isinstance(value, bool) or isinstance(value, (PressureInt, PressureFloat)) or not isinstance(value, (int, float)):
        return value
    carried = PressureInt(value) if isinstance(value, int) else PressureFloat(value)
    carried.engine, carried.field, carried.reader = str(engine), str(field), str(reader)
    return carried


def engine_of(value: Any) -> str | None:
    """El motor que escribió este valor, leído DEL VALOR. `None` cuando el valor no lo lleva dentro."""
    engine = getattr(value, "engine", None)
    return str(engine) if isinstance(engine, str) and engine in ENGINES else None


def provenance_of(value: Any) -> str | None:
    """La procedencia del valor, cuando no es la heredada. La heredada la deriva `test_physiology_provenance`."""
    engine = engine_of(value)
    return None if engine is None else PROVENANCE_OF_ENGINE.get(engine)


def says(value: Any) -> str | None:
    """Lo que hay que poder decir de este valor, en una frase."""
    engine = engine_of(value)
    return None if engine is None else SAYS[engine]


# == 5 · de qué motor viene el valor que el estado guarda =======================================================
#: La clave del ANCLA de procedencia durable que un compromiso REAL de la autoridad escribe en el propio estado
#: (`runtime_authority.PROVENANCE_ANCHOR_KEY`). Se lee POR CLAVE y no importando la capa: leer una clave de un
#: diccionario no es un cruce.
PROVENANCE_ANCHOR_KEY = "phase3_authority_anchor"
ANCHOR_TYPE = "phase3_authority_provenance_anchor"
STATE_AUTHORITY_OCCURRED = "AUTHORITY_OCCURRED"


def _observable(state: Any) -> Mapping | None:
    observable = state.get("observable") if isinstance(state, Mapping) else None
    return observable if isinstance(observable, Mapping) else None


def anchor_of(state: Any) -> dict | None:
    """El ancla del estado cuando tiene la forma de un ancla de este repositorio; si no, `None`. Nunca lanza.

    LÍMITE DECLARADO: esta vista **no** verifica el digesto del ancla —eso lo hace la capa que la escribe, que esta
    vista no importa—. Comprueba la forma, el tipo y el estado; cualquier otra cosa se lee como «no hay ancla».
    """
    try:
        anchor = state.get(PROVENANCE_ANCHOR_KEY) if isinstance(state, Mapping) else None
        if not isinstance(anchor, Mapping):
            return None
        if anchor.get("record_type") != ANCHOR_TYPE or anchor.get("authority_state") != STATE_AUTHORITY_OCCURRED:
            return None
        minute = anchor.get("last_authority_minute")
        if isinstance(minute, bool) or not isinstance(minute, int):
            return None
        if not isinstance(anchor.get("last_pressure"), Mapping) or not str(anchor.get("grant_id") or ""):
            return None
        return dict(anchor)
    except Exception:                       # un ancla que ni siquiera se puede leer no es un ancla
        return None


def engine_of_state(state: Any, field: str) -> str:
    """De qué motor viene el valor que el estado guarda HOY en ese campo.

    Es conservadora y falla hacia el motor heredado, que es el único con autoridad en tiempo de ejecución: dice
    `CERTIFIED_AUTHORITY` **sólo** si el ancla de este encuentro nombra el minuto del estado, cubre este campo y su
    valor comprometido es el que el estado tiene. Cualquier duda —ancla ausente, mal formada, de otro minuto, o un
    valor que no coincide— se lee como heredado.
    """
    name = str(field)
    anchor = anchor_of(state)
    observable = _observable(state)
    if anchor is None or observable is None or name not in FIELDS:
        return LEGACY_ENGINE
    if anchor["last_authority_minute"] != state.get("sim_time"):
        return LEGACY_ENGINE
    committed = anchor["last_pressure"].get(name)
    live = observable.get(name)
    if committed is None or isinstance(committed, bool) or not isinstance(committed, (int, float)):
        return LEGACY_ENGINE
    if isinstance(live, bool) or not isinstance(live, (int, float)) or float(live) != float(committed):
        return LEGACY_ENGINE
    return CERTIFIED_AUTHORITY


def grant_of_state(state: Any) -> str | None:
    """La concesión que el ancla de este encuentro nombra, o `None`. No la valida: la nombra."""
    anchor = anchor_of(state)
    return None if anchor is None else str(anchor["grant_id"])


# == 6 · la vista: un lector pide el valor PARA SÍ ==============================================================
def common_view_problems(reader: Any) -> list:
    """Toda razón por la que este lector no puede ver el valor del núcleo común (lista vacía: podría).

    Hoy nunca es vacía, y no por una bandera: `COMMON_VIEW_READERS` está vacío y el resto del dominio sigue sin
    enrutar. Las dos cosas sólo cambian por una decisión docente.
    """
    problems = []
    if not COMMON_VIEW_READERS:
        problems.append("no_reader_is_allowed_the_common_view")
    elif str(reader) not in COMMON_VIEW_READERS:
        problems.append(f"common_view_for_a_reader_not_allowed:{reader}")
    if UNROUTED_DOMAIN_READERS_REMAIN:
        problems.append("unrouted_domain_readers_remain")
    return problems


def pressure_for(state: Any, field: str, reader: str, default: Any = None, environ: Mapping | None = None) -> Any:
    """El valor que ESTE lector ve, con la semántica exacta de `state["observable"].get(field, default)`.

    Con la vista apagada —el estado de omisión— devuelve **el mismo objeto** que el estado guarda. Encendida,
    devuelve ese valor con su motor dentro. En los dos casos el valor es el heredado: ningún lector ve el del
    núcleo común mientras `common_view_problems()` no esté vacía, que es siempre hoy.
    """
    observable = _observable(state)
    value = default if observable is None else observable.get(str(field), default)
    if mode(environ) != MODE_ROUTED or str(reader) not in ROUTED_READERS:
        return value
    return carry(value, engine=engine_of_state(state, field), field=str(field), reader=str(reader))


def required_pressure_for(state: Any, field: str, reader: str, environ: Mapping | None = None) -> Any:
    """Lo mismo con la semántica exacta de `state["observable"][field]`: el mismo `KeyError` cuando no está.

    No es azúcar: un lector que hoy levanta `KeyError` tiene que seguir levantándolo, con la misma clave, o el
    enrutado habría cambiado el comportamiento en el único punto donde nadie lo mira.
    """
    name = str(field)
    value = state["observable"][name]
    if mode(environ) != MODE_ROUTED or str(reader) not in ROUTED_READERS:
        return value
    return carry(value, engine=engine_of_state(state, name), field=name, reader=str(reader))


# == 7 · la comparación: el núcleo común al lado del motor heredado, sin autoridad ==============================
MIXED = ("Una comparación junta valores de dos motores de registro y lo dice: el heredado es el que el lector ve y "
         "el del núcleo común no sale de aquí.")


def comparison_problems(field: Any, legacy: Any, common: Any, reader: Any, declares: Any = ()) -> list:
    """Toda razón por la que esa comparación no puede salir. Nunca lanza: la compuerta es `compare()`.

    Cada problema **nombra el campo**, que es lo que hay que poder ver cuando un valor no dice de dónde viene.
    """
    name = str(field)
    problems = []
    if name not in FIELDS:
        problems.append(f"{name}: no es un canal del dominio de presión {list(FIELDS)}")
    if str(reader) not in ROUTED_READERS:
        problems.append(f"{name}: {reader!r} no es un lector enrutado, y una comparación se hace POR un lector")
    for label, value in (("heredado", legacy), ("del núcleo común", common)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            problems.append(f"{name}: el valor {label} no es un número ({value!r})")
    declared = sorted({str(item) for item in declares})
    unknown = [item for item in declared if item not in ENGINES]
    if unknown:
        problems.append(f"{name}: la comparación declara {unknown!r}, que no son motores de este repositorio")
    for engine in (LEGACY_ENGINE, COMMON_CORE_SHADOW):
        if engine not in declared:
            problems.append(f"{name}: la comparación trae un valor de {engine} y no lo declara")
    extra = [item for item in declared if item not in (LEGACY_ENGINE, COMMON_CORE_SHADOW)]
    if extra:
        problems.append(f"{name}: la comparación declara {extra!r} y no trae ningún valor de ese motor")
    return problems


def compare(field: str, legacy: Any, common: Any, *, reader: str, declares=(LEGACY_ENGINE, COMMON_CORE_SHADOW)) -> dict:
    """La comparación, o `PressureViewError`. Es lo único por donde el valor del núcleo común sale al lado del otro.

    El valor del lector sigue siendo el heredado: `shown_to_the_reader` lo dice y no hay ninguna rama que lo cambie.
    """
    problems = comparison_problems(field, legacy, common, reader, declares)
    if problems:
        raise PressureViewError("; ".join(problems))
    difference = float(common) - float(legacy)
    return {
        "field": str(field), "reader": str(reader),
        "legacy": legacy, "common": common,
        "engines": [LEGACY_ENGINE, COMMON_CORE_SHADOW],
        "declares": sorted({str(item) for item in declares}),
        "agrees": difference == 0.0,
        "difference": difference,
        "shown_to_the_reader": LEGACY_ENGINE,
        "says": MIXED,
        "certified": False,
    }
