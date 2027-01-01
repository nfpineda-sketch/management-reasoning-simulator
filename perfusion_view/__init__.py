"""FD-P8-01: la INTERFAZ FISIOLÓGICA EXPLÍCITA del dominio de perfusión periférica (el relleno capilar).

QUÉ ES. La vista por la que un lector **pide** el relleno capilar para sí mismo en vez de sacarlo del estado, con
la procedencia **dentro del propio valor**. Es, para este dominio, lo que `physiology_view` es para la presión y
`observable_view.py` para la palabra del estado de consciencia: el mismo patrón, el mismo reparto de
responsabilidades y la misma compuerta que falla cerrado.

POR QUÉ ESTE DOMINIO Y NO OTRO. Medido, no elegido (`test_observable_transfer_analysis.py`): de los nueve
observables del dominio, el relleno es el único **todavía no transferido** que reúne las dos condiciones que la
única transferencia que existe —la presión de GI— cumple: su valor de llegada sale **exacto** en los quince casos
del banco (salto 0,00 en 15/15, como `sbp` y `dbp`) y el núcleo lo **mueve por el mecanismo de la propia
enfermedad** en tres familias. La frecuencia cardíaca, que el itinerario anterior priorizaba por número de
familias, da salto de llegada en 13 de 15 casos (hasta −52 /min) y está cerrada por declaración clínica
(`TD-594`/`TD-603`).

EL PRIMER OBSTÁCULO, Y NO ES LA MAGNITUD. **El núcleo y la aplicación no llaman igual a este observable.** El
núcleo lo publica como `crt_s` (`clinical_core.derived.Derived`); el motor heredado escribe `observable["crt"]` y
es ese nombre el que leen los 44 sitios de la aplicación. La presión no tuvo este problema porque allí los dos
nombres coinciden. Por eso el dominio de ESTA vista se declara **con el nombre de la aplicación** —que es el que
un lector escribe— y el puente de nombres viaja declarado (`CORE_FIELD`, `LEGACY_FIELD`, `NAME_BRIDGE`).

EL SEGUNDO OBSTÁCULO, QUE ES EL QUE DECIDE. El relleno **no es una hoja**: el motor heredado deriva de él dos
etiquetas que la pantalla muestra al lado del número (`peripheral_perfusion`, `extremities`) y además lo lee para
decidir cosas suyas. Medido con un perfilador sobre un encuentro real de hemorragia digestiva, **todos** los
sitios de lectura del relleno que un encuentro ejecuta están en módulos congelados por el cierre de la Fase 2
(`family_engine.py`, `cognitive_generator.py`): nivel `N4_SELLADO`. Esta vista **no** los enruta y no puede
hacerlo en esta etapa.

LAS CINCO REGLAS, ESTRUCTURALES Y NO PROMETIDAS:

  1. **Por omisión no hay vista.** Con el interruptor del operador apagado —que es el estado de omisión—
     `refill_for` devuelve **el mismo objeto** que el estado guarda (identidad `is`, no sólo igualdad), y
     `required_refill_for` levanta el **mismo** `KeyError` que levantaba `observable["crt"]`.
  2. **Con el interruptor encendido, el valor es el heredado y lleva su procedencia dentro.** El portador es una
     subclase de `int` o de `float`: vale lo mismo, se imprime igual, entra en la misma aritmética y en el mismo
     JSON, y además sabe de qué motor viene.
  3. **Ningún lector puede ver el valor del núcleo común.** `COMMON_VIEW_READERS` está **vacío** y
     `common_view_problems()` nombra, además, que el resto del dominio sigue sin enrutar.
  4. **La comparación no es una lectura.** `compare()` pone lado a lado el valor heredado y el del núcleo en
     sombra, declara los dos motores y **nunca** devuelve el del núcleo como el valor del lector.
  5. **La doble autoridad se impide por estructura, no por promesa.** `write_problems()` es la compuerta del lado
     de la ESCRITURA: enumera, uno por uno, los motivos por los que el valor del núcleo no puede escribirse en el
     campo vivo. Hoy nunca está vacía, y **cada motivo basta por sí solo**. Dos de ellos son propios de este
     dominio y no existían en la presión: que las dos etiquetas derivadas no se vuelvan a derivar del mismo
     número, y que los lectores sellados del motor heredado sigan leyendo su propio `crt`.

QUÉ NO HACE, Y NO PUEDE HACER. No amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y
esta vista no lo lee, no lo escribe y no lo toca. No abre ninguna compuerta, no concede nada, no escribe en ningún
almacén, no cambia lo que ve el residente y no entra en ninguna puntuación. No importa **nada** del repositorio
—ni `clinical_core`, ni la capa de la Fase 3, ni la aplicación—: lo único que importa es `os`, para leer el
interruptor, y `typing`/`types`. Por eso no es un cruce nuevo hacia el núcleo y no pertenece a la capa declarada
(`runtime_shadow.LAYER_SOURCES`).

POR QUÉ ES UN PAQUETE Y NO UN MÓDULO DE LA RAÍZ. Por lo mismo que `physiology_view`: un registro sellado fija el
número de módulos de la raíz sin prefijo `test_`, y a esta vista la importa `app.py`, de modo que no puede llevar
ese prefijo. Un paquete no es un módulo de la raíz.
"""
from __future__ import annotations

import os
from types import MappingProxyType
from typing import Any, Mapping

# == 0 · el puente de nombres, declarado y no supuesto ==========================================================
#: Cómo lo llama el núcleo común (`clinical_core.derived.Derived.crt_s`), en segundos.
CORE_FIELD = "crt_s"
#: Cómo lo llama el motor heredado y, por lo tanto, cómo lo leen los 44 sitios de la aplicación.
LEGACY_FIELD = "crt"
#: El dominio de esta vista, **en el nombre de la aplicación**: es el nombre que un lector escribe.
FIELDS = (LEGACY_FIELD,)
NAME_BRIDGE = (
    "El núcleo publica `crt_s` y el motor heredado escribe `crt`. Son el mismo observable y la misma unidad "
    "—segundos de relleno capilar—, y el heredado lo redondea a un decimal al mostrarlo. La presión no necesitó "
    "este puente porque allí los dos motores usan el mismo nombre; aquí el puente es parte del dominio y por eso "
    "viaja declarado y no en una nota.")

#: Las dos etiquetas que el motor heredado DERIVA del mismo número y muestra a su lado. Un valor del núcleo escrito
#: en el campo vivo sin volver a derivarlas dejaría dos motores hablando del mismo tejido en la misma pantalla.
DERIVED_LABELS = ("peripheral_perfusion", "extremities")

# == 1 · el eje de procedencia, que es el que ya existe =========================================================
#: El motor de familias heredado: hoy, la única autoridad en tiempo de ejecución del simulador.
LEGACY_ENGINE = "LEGACY_FAMILY_ENGINE"
#: El núcleo común corriendo en sombra: calcula, no gobierna y no llega al residente.
COMMON_CORE_SHADOW = "COMMON_CORE_SHADOW_WITHOUT_AUTHORITY"
#: Una autoridad viva de desarrollo que hubiera comprometido un minuto de ESTE dominio. **Ninguna existe**: la
#: etiqueta se declara para que la vista no tenga que inventarse un motor el día que exista, y `engine_of_state()`
#: no puede devolverla hoy.
CERTIFIED_AUTHORITY = "CERTIFIED_DEVELOPMENT_PERFUSION_AUTHORITY"
#: Los tres motores que podrían producir un valor de relleno. Las dos primeras etiquetas son, literalmente, las de
#: `physiology_view.ENGINES`; una prueba falla si dejan de serlo.
ENGINES = (LEGACY_ENGINE, COMMON_CORE_SHADOW, CERTIFIED_AUTHORITY)
PROVENANCE_OF_ENGINE = MappingProxyType({
    COMMON_CORE_SHADOW: "COMMON_CORE_SHADOW_NO_AUTHORITY",
    CERTIFIED_AUTHORITY: "CERTIFIED_DEVELOPMENT_AUTHORITY_COMMITTED_MINUTE",
})
SAYS = MappingProxyType({
    LEGACY_ENGINE: ("lo escribió el motor de familias heredado, que es y ha sido la única autoridad en tiempo de "
                    "ejecución (`COMMON_CORE_RUNTIME_AUTHORITY = False`)"),
    COMMON_CORE_SHADOW: ("lo calculó el núcleo común en sombra: no tiene autoridad en tiempo de ejecución, no lo "
                         "ve el residente y no entra en ninguna puntuación"),
    CERTIFIED_AUTHORITY: ("lo escribiría una autoridad viva de desarrollo de perfusión en un minuto comprometido; "
                          "hoy no existe ninguna concesión que nombre este dominio"),
})

# == 2 · el interruptor del operador, apagado por omisión =======================================================
SWITCH = "MRS_PHASE8_PERFUSION_VIEW"
MODE_OFF = "off"
MODE_ROUTED = "routed"
MODES = (MODE_OFF, MODE_ROUTED)


def _named_in_secrets(name: str) -> bool:
    """Si el archivo de Secrets de un despliegue trae esta clave. Cualquier fallo se lee como «no está».

    Es, a propósito, la misma comprobación que `physiology_view._named_in_secrets`: Streamlit copia cada clave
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


# == 3 · los lectores enrutados: el primer lote, derivado y no elegido a gusto ===================================
FREEZE = "FREEZE_TO_LEGACY_WHILE_THE_DOMAIN_IS_UNROUTED"
#: El criterio del grupo A, copiado del que `physiology_view.BATCH_CRITERIA` ya fijó para la presión: del orden de
#: menor coste que `test_integration_cost_analysis.classification()` devuelve para ESTE dominio, los sitios de
#: `N1_PANTALLA` con `dependientes == 0` y módulo fuera de la capa declarada de la Fase 3.
BATCH_CRITERIA = (
    "El mismo criterio publicado para la presión, aplicado al censo de ESTE dominio: `N1_PANTALLA`, "
    "`dependientes == 0` —de modo que ninguna función llama a ésta ni transitivamente— y módulo fuera de "
    "`runtime_shadow.LAYER_SOURCES`. Medido: 44 sitios de lectura de `crt`, 24 módulos, 103 lecturas.")
#: El criterio del grupo B: el sitio que el residente REALMENTE mira. `app.py::_vitals_cells` arma la celda
#: «CRT · EXTREMITIES» del panel de constantes, es el sitio de pantalla con más lecturas del dominio (4) y es el
#: mismo lector que el primer lote de la presión eligió por estar ejecutado.
EXECUTED_CRITERIA = (
    "La celda de constantes que muestra el relleno al residente, `app.py::_vitals_cells`: el mismo lector que el "
    "lote de la presión eligió por estar ejecutado, aquí por armar la celda «CRT · EXTREMITIES».")
#: Lo que el perfilador midió y es el hallazgo de esta etapa: los sitios de lectura del relleno que un encuentro
#: REAL ejecuta en la ruta del motor son **todos** de módulos sellados por el cierre de la Fase 2.
EXECUTED_AND_SEALED = MappingProxyType({
    "family_engine.py::_surface": "escribe el propio `crt` y deriva de él las dos etiquetas (60 veces en 60 min)",
    "family_engine.py::_perfusion_is_recovered": "la compuerta de recuperación del estado mental (60 veces)",
    "family_engine.py::clinical_update": "la frase de actualización clínica",
    "family_engine.py::current_findings": "el hallazgo de perfusión periférica del examen",
    "cognitive_generator.py::generate_cognitive_encounter": "la perfusión tisular del encuentro cognitivo",
})
#: El grupo A, en el orden publicado por el censo.
BATCH_A = ("app.py::_perfusion_response_direction",)
#: El grupo B: el lector que el residente mira.
BATCH_B = ("app.py::_vitals_cells",)
FIRST_BATCH = tuple(sorted(BATCH_A + BATCH_B))
#: Los lectores que piden el valor por esta vista, cada uno por su propio nombre (`módulo.py::función`).
ROUTED_READERS = MappingProxyType({
    "app.py::_perfusion_response_direction": FREEZE,   # la dirección de la respuesta de perfusión en la revisión
    "app.py::_vitals_cells": FREEZE,                   # la celda «CRT · EXTREMITIES» del panel de constantes
})
#: Los lectores que una decisión docente POSTERIOR podría dejar ver el valor del núcleo común. **Vacío**.
COMMON_VIEW_READERS: frozenset = frozenset()
#: Que el resto del dominio sigue sin enrutar: 44 sitios medidos, de los que este lote enruta 2.
UNROUTED_DOMAIN_READERS_REMAIN = True
#: Los lectores CONSECUENTES del campo vivo —cambian algo que no es una frase— que NO se pueden enrutar en esta
#: fase porque `family_engine.py` y `cognitive_generator.py` son fuentes del congelamiento de calibración de la
#: Fase 2 (`clinical_core.calibration.INPUT_PATH_SOURCES`): editarlos movería los digestos del cierre. Mientras
#: esta tupla no esté vacía, `write_problems()` se niega.
UNROUTED_CONSEQUENTIAL = (
    "cognitive_generator.py::generate_cognitive_encounter",
    "family_engine.py::_pe_attributable", "family_engine.py::_perfusion_is_recovered",
    "family_engine.py::_surface", "family_engine.py::clinical_update",
    "family_engine.py::current_findings", "family_engine.py::examination_finding",
    "trauma_hemorrhage.py::unstable",
)
FROZEN_BY_THE_PHASE2_CLOSURE = frozenset(UNROUTED_CONSEQUENTIAL)


class PerfusionViewError(ValueError):
    """Una lectura, una comparación o una escritura que no puede salir."""


# == 4 · el portador: la procedencia DENTRO del valor ===========================================================
class PerfusionInt(int):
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


class PerfusionFloat(float):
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
    """El valor con su motor dentro. Un valor que no es un número se devuelve TAL CUAL: `None` no lleva nada."""
    if str(engine) not in ENGINES:
        raise PerfusionViewError(f"{field}: {engine!r} no es un motor de registro de este repositorio")
    if isinstance(value, bool) or isinstance(value, (PerfusionInt, PerfusionFloat)) or not isinstance(value, (int, float)):
        return value
    carried = PerfusionInt(value) if isinstance(value, int) else PerfusionFloat(value)
    carried.engine, carried.field, carried.reader = str(engine), str(field), str(reader)
    return carried


def engine_of(value: Any) -> str | None:
    """El motor que escribió este valor, leído DEL VALOR. `None` cuando el valor no lo lleva dentro."""
    engine = getattr(value, "engine", None)
    return str(engine) if isinstance(engine, str) and engine in ENGINES else None


def provenance_of(value: Any) -> str | None:
    engine = engine_of(value)
    return None if engine is None else PROVENANCE_OF_ENGINE.get(engine)


def says(value: Any) -> str | None:
    engine = engine_of(value)
    return None if engine is None else SAYS[engine]


# == 5 · de qué motor viene el valor que el estado guarda =======================================================
def _observable(state: Any) -> Mapping | None:
    observable = state.get("observable") if isinstance(state, Mapping) else None
    return observable if isinstance(observable, Mapping) else None


#: FD-REACH-01: la clave y el tipo del ancla de procedencia durable que un compromiso REAL de una autoridad escribe
#: en el propio estado (`runtime_authority.PROVENANCE_ANCHOR_KEY`, `runtime_authority_session.ANCHOR_TYPE`). Se leen
#: POR CLAVE y no importando la capa: leer una clave de un diccionario no es un cruce. Son, literalmente, las de
#: `physiology_view`, y una prueba falla si dejan de serlo.
PROVENANCE_ANCHOR_KEY = "phase3_authority_anchor"
ANCHOR_TYPE = "phase3_authority_provenance_anchor"
STATE_AUTHORITY_OCCURRED = "AUTHORITY_OCCURRED"
#: La clave con la que el ancla guarda el punto comprometido. El nombre es histórico —lo puso el dominio de
#: presión, que fue el primero— y por eso esta vista lee su **CONTENIDO**: el escritor del ancla recibe el punto
#: como parámetro y no impone un dominio, así que un ancla del relleno capilar traería `crt` aquí dentro.
COMMITTED_POINT_KEY = "last_pressure"


def anchor_of(state: Any) -> dict | None:
    """El ancla del estado cuando tiene la forma de un ancla de este repositorio; si no, `None`. Nunca lanza.

    LÍMITE DECLARADO, el mismo que el de `physiology_view.anchor_of`: esta vista **no** verifica el digesto del
    ancla —eso lo hace la capa que la escribe, que esta vista no importa—. Comprueba la forma, el tipo y el estado.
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
        if not isinstance(anchor.get(COMMITTED_POINT_KEY), Mapping) or not str(anchor.get("grant_id") or ""):
            return None
        return dict(anchor)
    except Exception:                        # un ancla que ni siquiera se puede leer no es un ancla
        return None


def committed_point(state: Any) -> dict:
    """El punto que una autoridad comprometió en este encuentro, leído del ancla. Sólo las entradas numéricas."""
    anchor = anchor_of(state)
    point = None if anchor is None else anchor.get(COMMITTED_POINT_KEY)
    if not isinstance(point, Mapping):
        return {}
    return {str(name): float(value) for name, value in point.items()
            if not isinstance(value, bool) and isinstance(value, (int, float))}


def reach_problems(state: Any, field: str = LEGACY_FIELD) -> list:
    """Toda razón por la que este campo NO se puede atribuir a una autoridad en este estado (vacía: se puede).

    Es, a propósito, la **misma** regla conservadora de `physiology_view.reach_problems`, con las mismas razones y
    los mismos nombres; una prueba las compara sobre los mismos estados y falla si dejan de coincidir. No se importa
    aquélla porque esta vista no importa nada del repositorio, y eso lo comprueba una guarda por AST.
    """
    name = str(field)
    problems: list = []
    anchor = anchor_of(state)
    if anchor is None:
        problems.append("THE_ENCOUNTER_CARRIES_NO_PROVENANCE_ANCHOR")
    observable = _observable(state)
    if observable is None:
        problems.append("THE_STATE_CARRIES_NO_OBSERVABLE")
    if problems:
        return problems
    if anchor["last_authority_minute"] != (state.get("sim_time") if isinstance(state, Mapping) else None):
        problems.append("THE_ANCHOR_IS_OF_ANOTHER_MINUTE_THAN_THE_STATE")
    point, raw = committed_point(state), anchor.get(COMMITTED_POINT_KEY)
    if name not in point:
        problems.append("THE_COMMITTED_VALUE_IS_NOT_A_NUMBER" if isinstance(raw, Mapping) and name in raw
                        else "THE_COMMITTED_POINT_DOES_NOT_COVER_THIS_FIELD")
        return problems
    live = observable.get(name)
    if isinstance(live, bool) or not isinstance(live, (int, float)):
        problems.append("THE_LIVE_VALUE_IS_NOT_A_NUMBER")
    elif float(live) != float(point[name]):
        problems.append("THE_LIVE_VALUE_IS_NOT_THE_ONE_THE_AUTHORITY_COMMITTED")
    return problems


def engine_of_state(state: Any, field: str = LEGACY_FIELD) -> str:
    """De qué motor viene el valor que el estado guarda HOY en el relleno.

    FD-REACH-01, lo que cambió y lo que no. Esta función **era una constante**: devolvía el motor heredado pase lo
    que pase, con la razón de que ninguna concesión nombra este dominio y de que, por lo tanto, no existe ancla que
    pudiera decir otra cosa. La primera mitad sigue siendo verdad y no se toca —`no_authority_names_this_domain()`
    lo dice y `write_problems()` lo sigue impidiendo—; la segunda estaba **medida al revés**: el escritor del ancla
    (`runtime_authority_session.advance_anchor`) recibe el punto comprometido como parámetro y acepta el de
    cualquier dominio, así que un ancla válida del relleno capilar **se puede construir hoy** y esta función
    respondía heredado igualmente. Eso no era conservadurismo: era no poder expresarlo.
    Ahora se **deriva** de la evidencia, con la misma regla conservadora de la otra vista. Mientras ninguna
    autoridad comprometa este dominio la respuesta es la misma de antes —el motor heredado— en todo encuentro real,
    y eso se mide; lo que cambia es que ya no lo es por construcción.
    """
    return LEGACY_ENGINE if reach_problems(state, field) else CERTIFIED_AUTHORITY


def no_authority_names_this_domain() -> bool:
    """Que hoy ninguna concesión versionada nombra el relleno, de modo que ningún encuentro real trae un ancla suya.

    Es la razón por la que `engine_of_state` responde el motor heredado en todo encuentro real; ya **no** es la
    razón por la que sea una constante, porque no lo es: lo que hoy la hace responder el heredado es que no hay
    evidencia, y `reach_problems()` dice exactamente cuál falta.
    """
    return True


# == 6 · la vista: un lector pide el valor PARA SÍ ==============================================================
def common_view_problems(reader: Any) -> list:
    """Toda razón por la que este lector no puede ver el valor del núcleo común (lista vacía: podría)."""
    problems = []
    if not COMMON_VIEW_READERS:
        problems.append("no_reader_is_allowed_the_common_view")
    elif str(reader) not in COMMON_VIEW_READERS:
        problems.append(f"common_view_for_a_reader_not_allowed:{reader}")
    if UNROUTED_DOMAIN_READERS_REMAIN:
        problems.append("unrouted_domain_readers_remain")
    return problems


def refill_for(state: Any, reader: str, default: Any = None, environ: Mapping | None = None,
               field: str = LEGACY_FIELD) -> Any:
    """El valor que ESTE lector ve, con la semántica exacta de `state["observable"].get("crt", default)`."""
    observable = _observable(state)
    value = default if observable is None else observable.get(str(field), default)
    if mode(environ) != MODE_ROUTED or str(reader) not in ROUTED_READERS:
        return value
    return carry(value, engine=engine_of_state(state, field), field=str(field), reader=str(reader))


def required_refill_for(state: Any, reader: str, environ: Mapping | None = None,
                        field: str = LEGACY_FIELD) -> Any:
    """Lo mismo con la semántica exacta de `state["observable"]["crt"]`: el mismo `KeyError` cuando no está."""
    name = str(field)
    value = state["observable"][name]
    if mode(environ) != MODE_ROUTED or str(reader) not in ROUTED_READERS:
        return value
    return carry(value, engine=engine_of_state(state, name), field=name, reader=str(reader))


def refill_from(mapping: Any, reader: str, *, state: Any = None, default: Any = None,
                environ: Mapping | None = None, field: str = LEGACY_FIELD) -> Any:
    """El valor que este lector ve de un MAPA PLANO —un observable o una instantánea de constantes—, con su motor.

    Dos cosas distintas, y no se mezclan: **el valor** sale del mapa plano, sin tocarlo; **el motor** se lee del
    estado y sólo cuando se puede COMPROBAR que el mapa es el estado de ahora. Sin poder comprobarlo no se afirma
    nada y el valor sale tal cual.
    """
    flat = mapping if isinstance(mapping, Mapping) else None
    value = default if flat is None else flat.get(str(field), default)
    if mode(environ) != MODE_ROUTED or str(reader) not in ROUTED_READERS:
        return value
    if state is None:
        return value
    live = _observable(state)
    if live is None:
        return value
    here = live.get(str(field))
    if isinstance(here, bool) or isinstance(value, bool) or not isinstance(here, (int, float)) \
            or not isinstance(value, (int, float)) or float(here) != float(value):
        return value                         # el mapa no es el estado de ahora: no se afirma ninguna procedencia
    return carry(value, engine=engine_of_state(state, field), field=str(field), reader=str(reader))


# == 7 · las dos etiquetas derivadas, con su procedencia heredada dicha =========================================
#: La escalera de la etiqueta de perfusión, **copiada verbatim del motor heredado** (`family_engine._surface`:
#: «preserved» < 2,6; «mildly impaired» < 3,5; «impaired» < 5,5; «severely impaired» < 7; si no, «critical»).
#: PROCEDENCIA DECLARADA: estos cinco cortes vienen del motor heredado. No son una magnitud del núcleo, no se
#: eligieron aquí y no están validados clínicamente. Se copian para poder volver a derivar la etiqueta del MISMO
#: número, que es lo único que impide que dos motores hablen del mismo tejido a la vez.
PERFUSION_LADDER = ((2.6, "preserved"), (3.5, "mildly impaired"), (5.5, "impaired"), (7.0, "severely impaired"))
PERFUSION_CRITICAL = "critical"
#: La escalera de la temperatura de extremidades, también copiada verbatim del motor heredado («Warm» < 3; «Cool»
#: < 5,5; si no, «Cold»), y con la misma procedencia heredada.
EXTREMITY_LADDER = ((3.0, "Warm"), (5.5, "Cool"))
EXTREMITY_COLD = "Cold"
LADDER_PROVENANCE = (
    "Los cortes de las dos escaleras se copian de `family_engine._surface`, el motor heredado. No son magnitudes "
    "del núcleo común, no se eligieron en esta etapa y no están validadas clínicamente: se copian para poder "
    "volver a derivar las etiquetas del mismo número y que no queden hablando dos motores a la vez.")
#: El recorte que el motor heredado aplica al relleno antes de mostrarlo (`_clamp(..., 2, 8)`). El núcleo **no lo
#: aplica**: medido, con cuatro unidades de glóbulos el núcleo llega a 1,44 s donde el heredado se queda en 2,0.
LEGACY_DISPLAY_CLAMP = (2.0, 8.0)


def labels_for(seconds: Any) -> dict | None:
    """Las dos etiquetas derivadas de ESTE número, por las escaleras del motor heredado. `None` si no es un número."""
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        return None
    value = float(seconds)
    perfusion = next((label for cut, label in PERFUSION_LADDER if value < cut), PERFUSION_CRITICAL)
    extremities = next((label for cut, label in EXTREMITY_LADDER if value < cut), EXTREMITY_COLD)
    return {"peripheral_perfusion": perfusion, "extremities": extremities}


def label_divergence(legacy_seconds: Any, common_seconds: Any) -> dict | None:
    """Cuánto se separan las dos etiquetas cuando los dos motores dan números casi iguales.

    Es la medición que hace falta para no confundir «la diferencia es pequeña» con «no cambia nada»: la escalera
    tiene cortes duros, así que una diferencia de centésimas junto a un corte cambia la PALABRA de la pantalla.
    """
    legacy, common = labels_for(legacy_seconds), labels_for(common_seconds)
    if legacy is None or common is None:
        return None
    return {"gap_seconds": round(float(common_seconds) - float(legacy_seconds), 4),
            "legacy_labels": legacy, "common_labels": common,
            "perfusion_word_changes": legacy["peripheral_perfusion"] != common["peripheral_perfusion"],
            "extremities_word_changes": legacy["extremities"] != common["extremities"],
            "a_small_number_can_change_a_word": (
                legacy != common and abs(float(common_seconds) - float(legacy_seconds)) < 0.1)}


# == 8 · la comparación: el núcleo al lado del heredado, sin autoridad ==========================================
MIXED = ("Una comparación junta valores de dos motores de registro y lo dice: el heredado es el que el lector ve y "
         "el del núcleo común no sale de aquí.")


def comparison_problems(legacy: Any, common: Any, reader: Any, declares: Any = (), field: Any = LEGACY_FIELD) -> list:
    """Toda razón por la que esa comparación no puede salir. Nunca lanza: la compuerta es `compare()`."""
    name = str(field)
    problems = []
    if name not in FIELDS and name != CORE_FIELD:
        problems.append(f"{name}: no es un canal del dominio de perfusión {list(FIELDS)} (núcleo: {CORE_FIELD!r})")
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


def compare(legacy: Any, common: Any, *, reader: str, field: str = LEGACY_FIELD,
            declares=(LEGACY_ENGINE, COMMON_CORE_SHADOW)) -> dict:
    """La comparación, o `PerfusionViewError`. Lo único por donde el valor del núcleo sale al lado del otro."""
    problems = comparison_problems(legacy, common, reader, declares, field)
    if problems:
        raise PerfusionViewError("; ".join(problems))
    difference = float(common) - float(legacy)
    return {
        "field": str(field), "core_field": CORE_FIELD, "reader": str(reader),
        "legacy": legacy, "common": common,
        "engines": [LEGACY_ENGINE, COMMON_CORE_SHADOW],
        "declares": sorted({str(item) for item in declares}),
        "agrees": difference == 0.0, "difference": difference,
        "labels": label_divergence(legacy, common),
        "shown_to_the_reader": LEGACY_ENGINE,
        "says": MIXED, "certified": False,
    }


# == 9 · la compuerta de ESCRITURA: la doble autoridad, impedida por estructura ==================================
#: Los motivos por los que un valor del núcleo no puede escribirse hoy en el campo vivo. Cada uno basta por sí solo.
NO_GRANT = "no_grant_names_the_perfusion_domain"
OUTSIDE_THE_DOMAIN = "the_write_moved_a_field_outside_the_domain"
LABELS_NOT_REDERIVED = "derived_labels_not_rederived_from_the_written_value"
SEALED_READERS = "sealed_legacy_readers_still_read_their_own_crt"
OUTSIDE_THE_CLAMP = "the_written_value_is_outside_the_legacy_display_clamp"
NOT_A_NUMBER = "the_written_value_is_not_a_number"
WRITE_BLOCKERS = (NO_GRANT, OUTSIDE_THE_DOMAIN, LABELS_NOT_REDERIVED, SEALED_READERS, OUTSIDE_THE_CLAMP,
                  NOT_A_NUMBER)

DOUBLE_AUTHORITY = (
    "Dos motores que escriben el mismo observable no se evitan prometiendo que sólo escribe uno: se evitan "
    "midiendo qué pasaría si los dos escribieran, y negando la escritura mientras ese resultado siga siendo "
    "posible. En este dominio el resultado medido es doble: el número se contradice **y** las dos etiquetas que "
    "el motor heredado deriva de él siguen hablando del número anterior.")


def moved_fields(before: Any, after: Any) -> tuple:
    """Qué claves del observable cambió una escritura. Nunca lanza."""
    try:
        first = dict(_observable(before) or {})
        second = dict(_observable(after) or {})
    except Exception:
        return ("unreadable",)
    keys = set(first) | set(second)
    return tuple(sorted(key for key in keys if first.get(key) != second.get(key)))


def write_problems(before: Any, after: Any, *, value: Any = None, environ: Mapping | None = None) -> list:
    """Toda razón por la que esta escritura del valor común en el campo vivo NO puede ocurrir.

    Lista vacía: podría. **Hoy nunca lo es**, y no por una bandera: no hay concesión que nombre el dominio y los
    lectores sellados del motor heredado siguen leyendo su propio `crt`. Cada motivo basta por sí solo, de modo que
    quitar uno no abre la puerta.
    """
    problems = []
    if no_authority_names_this_domain():
        problems.append(NO_GRANT)
    if UNROUTED_CONSEQUENTIAL:
        problems.append(f"{SEALED_READERS}:{sorted(UNROUTED_CONSEQUENTIAL)}")
    written = value if value is not None else (_observable(after) or {}).get(LEGACY_FIELD)
    if isinstance(written, bool) or not isinstance(written, (int, float)):
        problems.append(f"{NOT_A_NUMBER}:{written!r}")
    else:
        low, high = LEGACY_DISPLAY_CLAMP
        if not (low <= float(written) <= high):
            problems.append(f"{OUTSIDE_THE_CLAMP}:{float(written)} fuera de {list(LEGACY_DISPLAY_CLAMP)}")
    moved = set(moved_fields(before, after))
    outside = sorted(moved - set(FIELDS) - set(DERIVED_LABELS))
    if outside:
        problems.append(f"{OUTSIDE_THE_DOMAIN}:{outside}")
    if LEGACY_FIELD in moved:
        expected = labels_for(written)
        shown = {name: (_observable(after) or {}).get(name) for name in DERIVED_LABELS}
        if expected is None or any(shown[name] is not None and shown[name] != expected[name]
                                   for name in DERIVED_LABELS):
            problems.append(f"{LABELS_NOT_REDERIVED}:{shown} frente a {expected}")
    return problems


def may_write(before: Any, after: Any, *, value: Any = None, environ: Mapping | None = None) -> bool:
    """Si esta escritura puede ocurrir. Hoy **siempre** `False`, y `write_problems()` dice por qué."""
    return not write_problems(before, after, value=value, environ=environ)


# == 10 · el retiro del heredado: su condición de aceptación, medida de antemano =================================
#: La condición que habría que DEMOSTRAR para retirar la implementación heredada de este observable. Se escribe
#: antes de cualquier transferencia, a propósito: una condición redactada después de ver el resultado no es una
#: condición.
RETIREMENT_CONDITION = MappingProxyType({
    "unit": "el observable, no la familia: `crt`/`crt_s`",
    "equality_to_prove": ("para cada paciente del banco con adaptador registrado, el relleno que la pantalla "
                          "muestra a través de esta vista y el que el motor heredado mostraba son el MISMO número "
                          "redondeado a un decimal, en TODOS los minutos del encuentro y en cada brazo de manejo "
                          "declarado"),
    "and_the_two_labels": ("y las dos etiquetas derivadas coinciden palabra por palabra, que es una condición "
                           "aparte: medido, una diferencia de 0,06 s junto a un corte de la escalera cambia la "
                           "palabra sin cambiar casi el número"),
    "over_which_patients": ("los 15 casos de los 6 adaptadores registrados; los 3 en los que el núcleo mueve el "
                            "relleno por el mecanismo de su enfermedad (acs, gi_bleed, pulmonary_embolism) y los "
                            "3 en los que no lo mueve, que también tienen que seguir iguales"),
    "and_only_then": ("ninguna pantalla conserva la ruta heredada y los lectores sellados del motor heredado leen "
                      "el mismo número que la pantalla"),
    "what_does_not_count": ("que la diferencia sea pequeña, que las pruebas pasen, o que un lector no se ejecute: "
                            "la igualdad se demuestra sobre pacientes, no sobre promedios"),
})


def what_this_view_does_not_do() -> tuple:
    return ("no transfiere el relleno capilar en ninguna familia: no abre concesión ni toca `COMMON_VIEW_READERS`",
            "no sustituye el motor de ninguna familia: el relleno es un observable de nueve",
            "no cambia lo que ve el residente: con el interruptor apagado devuelve el mismo objeto del estado",
            "no elige ni calibra ningún parámetro, y dice de dónde vienen los cortes que copia",
            "no edita `clinical_core/`, el lector, los baselines ni ningún registro sellado",
            "no amplía ninguna autoridad: `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`")
