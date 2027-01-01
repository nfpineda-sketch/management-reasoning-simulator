"""La SUSTITUCION efectiva de la fisiologia heredada por el nucleo comun, dominio a dominio.

POR QUE EXISTE ESTA CAPA
========================
La cifra «dependencias heredadas retiradas: 0 de 26» de `docs/PHASE12_GI_EFFECTIVE_MATRIX.md` **no esperaba a la
certificacion**. Lo que la sostenia esta medido y escrito en la propia matriz, fila por fila:

    «ningun mecanismo heredado de esta familia se ha retirado: donde hay autoridad, esta ESCRIBE ENCIMA del
    refresco del motor (`runtime_authority.AuthoritySite._reassertion`) y no lo sustituye»

Medido en la pagina real, con la autoridad viva de desarrollo de presion de GI y la vista previa de certificacion,
sobre `gi_bleed_57m` (ver `test_effective_substitution_analysis.traza_de_un_turno`):

* el motor heredado calcula y escribe `sbp`, `dbp` y `map` **una vez por minuto simulado** -- 38 escrituras en un
  recorrido de cinco turnos;
* la autoridad comprometio **tres** minutos (12, 17, 37) y repuso **uno** mas sobre un turno sin avance;
* es decir: **38 escrituras heredadas contra 4 de la autoridad**, y las 34 restantes son valores que el motor
  heredado calculo, escribio y otros mecanismos heredados leyeron del estado dentro del mismo turno.

El mandato del 2026-12-31 resuelve esa arquitectura **en contra** de si misma, con estas palabras: «la autoridad de
cada dominio se determine **antes** de calcular su evolucion; el motor heredado **deje de calcular y escribir** los
dominios transferidos; cada intervencion alcance **una sola vez** el mecanismo correspondiente». Y autoriza
«modificar los contratos e interfaces necesarios mediante **sucesiones declaradas**».

LO QUE ESTA CAPA HACE
=====================
Invierte el orden. La propiedad del dominio se resuelve **al abrir el turno**, antes de que el motor heredado
evolucione nada, y mientras el turno corre una escritura heredada de un campo transferido **no aterriza**: se
descarta y se **registra** con su sitio de llamada. El valor que el campo puede tener al cerrar el turno es, y solo
es, uno de estos tres:

* el que tenia al abrir el turno (que ya venia del nucleo, o de la llegada), o
* el que la autoridad comprometio en este turno y que coincide **exactamente** con su candidato escrito, o
* **ninguno**, en el control negativo.

Cualquier otra cosa es `LEGACY_LEAKED`, que es el detector honesto de que la sustitucion esta incompleta: no se
promete, se mide en cada cierre de turno.

LO QUE ESTA CAPA **NO** HACE
============================
* **No edita `family_engine.py`**, que es un modulo sellado. El motor heredado sigue CALCULANDO su presion en sus
  variables locales; lo que esta capa consigue desde fuera es que esa presion **no gobierne** -- no aterriza en el
  estado, no la lee nadie aguas abajo y no vuelve a sobrescribir al nucleo. Lo que el motor hace con su `sbp` local
  **dentro** de `_surface` (la escalera del estado mental y el ancla del nivel de presion) sigue siendo influencia
  heredada indirecta: esta **declarada y medida**, no reparada, y es la deuda `TD-2052`.
* No calcula fisiologia, no elige ninguna magnitud y no valida nada clinicamente.
* No amplia ninguna autoridad: exige la MISMA configuracion de desarrollo autorizada que la autoridad viva (bandera,
  instantanea aprobada, entorno de desarrollo, los dos casos de GI y un dominio registrado y vivo), mas su propia
  bandera, **apagada por omision**. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y esta capa no lo lee para
  decidir nada: con la bandera apagada no se instala nada y el turno corre exactamente como corria.
* No toca `clinical_core/`, el lector, las concesiones ni las instantaneas, y no importa ningun modulo del nucleo.

LA SUCESION DECLARADA DEL CONTRATO
==================================
El contrato que cambia es quien puede escribir `state["observable"]`. Se declara como sucesion, no se muta en
silencio (`OBSERVABLE_WRITE_CONTRACT`):

* **V1**, el del cierre: `state["observable"]` es un diccionario llano; cualquier capa escribe cualquier campo y
  **gana el ultimo que escribe**. La autoridad escribia DESPUES del motor heredado, y por eso ganaba.
* **V2**, esta etapa: dentro de una **ventana de evolucion declarada** y solo para los campos de un dominio
  transferido, la unica escritura que aterriza es la que pasa por la **puerta** (`through_the_door`). Fuera de la
  ventana V2 se comporta **exactamente** como V1, campo por campo y metodo por metodo.

V1 se reconstruye desde V2 sin ambiguedad: `OwnedObservable` con `owned=()` o con la ventana cerrada es un `dict`.
Eso se prueba, no se afirma (`test_effective_substitution.py::test_a*`).
"""
from __future__ import annotations

import dataclasses
import os
import traceback
from copy import deepcopy
from typing import Any, Mapping, MutableMapping, Sequence

# =================================================================================================================
# 1 · la sucesion declarada del contrato de escritura del observable
# =================================================================================================================
CONTRACT_V1 = "OBSERVABLE_WRITE_CONTRACT_V1_LAST_WRITER_WINS"
CONTRACT_V2 = "OBSERVABLE_WRITE_CONTRACT_V2_OWNED_FIELDS_ONLY_THROUGH_THE_DOOR"

OBSERVABLE_WRITE_CONTRACT = {
    "succession": (CONTRACT_V1, CONTRACT_V2),
    "live": CONTRACT_V2,
    CONTRACT_V1: ("state['observable'] es un dict llano: cualquier capa escribe cualquier campo y gana el ultimo "
                  "que escribe. La autoridad escribia DESPUES del motor heredado."),
    CONTRACT_V2: ("dentro de una ventana de evolucion declarada, un campo de un dominio transferido solo acepta la "
                  "escritura que pasa por la puerta; toda otra se descarta y se registra con su sitio de llamada. "
                  "Fuera de la ventana, identico a V1."),
    "reconstructs_v1": "OwnedObservable con owned=() o con la ventana cerrada ES V1, metodo por metodo",
    "decided_by": "mandato del 2026-12-31, apartado 3: «Autorizo modificar los contratos e interfaces necesarios "
                  "mediante sucesiones declaradas»",
    "does_not_change": ("family_engine.py (sellado, no editado)", "el lector congelado",
                        "clinical_core/ (no importado por esta capa)", "las concesiones", "las instantaneas",
                        "COMMON_CORE_RUNTIME_AUTHORITY"),
}

# =================================================================================================================
# 2 · la bandera, apagada por omision, y los modos
# =================================================================================================================
#: La bandera de PROCESO de esta capa. Ausente o cualquier otro valor = apagada.
FLAG = "MRS_PHASE14_SUBSTITUTION"
MODE_OFF = "off"
#: El dominio transferido lo escribe solo el nucleo; la escritura heredada no aterriza.
MODE_SUBSTITUTE = "substitute"
#: El control negativo del mandato: ademas, la escritura del nucleo se RETIENE. Si el nucleo no escribe, el valor
#: no aparece. Es un experimento, no una configuracion de uso: deja al encuentro sin presion a proposito.
MODE_WITHHELD = "withheld"
MODES = (MODE_OFF, MODE_SUBSTITUTE, MODE_WITHHELD)

#: Los veredictos de cierre de turno. `LEGACY_LEAKED` es el unico que acusa; los tres primeros son los admisibles.
CORE_GOVERNED = "CORE_GOVERNED"
CARRIED = "CARRIED_FROM_THE_START_OF_THE_TURN"
WITHHELD_ABSENT = "WITHHELD_AND_ABSENT"
LEGACY_LEAKED = "LEGACY_VALUE_LEAKED_INTO_A_TRANSFERRED_DOMAIN"
NOT_INSTALLED = "NOT_INSTALLED"
VERDICTS = (CORE_GOVERNED, CARRIED, WITHHELD_ABSENT, LEGACY_LEAKED, NOT_INSTALLED)

# =================================================================================================================
# 2.1 · P16-DEG (`TD-2851`): el MODO DEGRADADO declarado, que antes era un silencio
# =================================================================================================================
# POR QUE EXISTE. `docs/PHASE16_ENGINE_ATTRIBUTION.md` §4.2 midio, con dos rompedores opuestos, que esta capa tenia
# dos modos de fallo y que ninguno se decia en ninguna parte:
#
# * la autoridad se DETIENE a mitad de encuentro y el motor heredado vuelve a gobernar el dominio, sin que nada lo
#   diga --el encuentro sigue mostrando una presion, y lo que cambio es QUIEN la calcula--;
# * el nucleo CALLA (no produce valor para el minuto) y la capa sigue rechazando la escritura heredada, de modo que
#   el campo no desaparece ni vuelve al heredado: se queda QUIETO en el valor de la llegada, que se lee como un
#   paciente estable.
#
# QUE HACE ESTA SECCION, Y QUE NO. Declara cual de los estados esta en curso en CADA turno y lo pone en la
# procedencia del turno. **No decide que debe pasar** en ninguno de los dos: si el encuentro se detiene, si el
# residente ve un aviso o si hay retroceso declarado al motor heredado es una decision docente que toca que
# significa una detencion para un encuentro, y sigue abierta. Aqui no se elige ninguna magnitud, no se amplia
# ninguna autoridad y no cambia nada de lo que el residente ve: el estado viaja en el REGISTRO.
#
#: La autoridad comprometio el dominio en este turno: el valor es el que ella escribio.
GOVERNING = "THE_DEVELOPMENT_AUTHORITY_GOVERNS_THE_TRANSFERRED_DOMAIN"
#: La autoridad se detuvo. *[2027-01-01, punto 7 del mandato de continuidad nocturna: el usuario **resuelve**
#: `TD-3004` y fija la semantica. Antes esta constante decia `..._AND_THE_LEGACY_ENGINE_GOVERNS_THE_DOMAIN_AGAIN`,
#: que era la descripcion FIEL de lo que la medicion hallo y es exactamente lo que el mandato ahora **prohibe**:
#: «Prohibo regresar silenciosamente al motor heredado». Lo que debe pasar es «conserva el estado y pausa la
#: evolucion experimental afectada, indicando explicitamente el motivo». El valor no es un nombre nuevo para la
#: misma conducta: la capa **sigue reteniendo** la escritura heredada sobre los campos del dominio, de modo que el
#: dominio **se conserva** en vez de seguir evolucionando por el motor heredado. Eso se mide, no se declara.]*
STOPPED = "THE_AUTHORITY_STOPPED_THE_STATE_IS_PRESERVED_AND_THE_EXPERIMENTAL_EVOLUTION_OF_THE_DOMAIN_IS_PAUSED"
#: El nucleo no produjo valor para este minuto. *[2027-01-01, punto 7: el mandato fija que en este estado se
#: «declara el valor no disponible», y prohibe «congelar un valor y presentarlo como estabilidad clinica». Antes esta
#: constante terminaba en `..._AND_THE_FIELD_IS_NOT_A_MEASUREMENT`, que lo decia a medias: decia que no era una
#: medicion y seguia entregando el numero. Ahora el campo se declara **no disponible**, que es lo que el mandato
#: manda decir.]*
NO_CORE_VALUE = "THE_CORE_PRODUCED_NO_VALUE_FOR_THIS_MINUTE_AND_THE_VALUE_IS_DECLARED_UNAVAILABLE"
#: *[2027-01-01, punto 7: «Distingue muerte, paro o deterioro fisiologico genuino de un fallo tecnico del modelo».
#: Los dos estados degradados son **fallos tecnicos del modelo**, nunca hallazgos clinicos: un dominio que no
#: evoluciona porque la autoridad se detuvo no es un paciente que se estabilizo, y un valor que nadie produjo no es
#: una medicion normal. Un deterioro genuino viene del motor, con su procedencia, y NO pasa por estos estados.]*
A_TECHNICAL_FAILURE_OF_THE_MODEL = "THIS_IS_A_TECHNICAL_FAILURE_OF_THE_MODEL_NOT_A_CLINICAL_FINDING"
#: *[2027-01-01, punto 7, **hallazgo de la medicion y no del encargo**. La primera version de esta etapa pausaba el
#: dominio en todo `STOPPED`, y al medirlo el brazo del centinela del pulso quedo conservando la LLEGADA del caso
#: (88/54/65) durante los 45 minutos del encuentro, donde sin la pausa el motor heredado lo llevaba a 104/63/77. Eso
#: es precisamente lo que la OTRA clausula del mismo punto 7 prohibe: «congelar un valor y presentarlo como
#: estabilidad clinica». La causa es que en ese brazo la autoridad **no goberno ningun minuto**: el centinela la
#: detiene dentro del primer turno. Donde la autoridad nunca goberno no hay estado experimental que conservar, y
#: tampoco hay un «regreso» al motor heredado que prohibir, porque el dominio nunca se transfirio. Las dos clausulas
#: del punto 7 se cumplen **separando los dos casos**, que es lo que el mismo punto pide al mandar distinguir:
#:   - la autoridad goberno y se detuvo  -> `STOPPED`: se conserva su ultimo estado y la evolucion queda en pausa;
#:   - la autoridad se detuvo sin gobernar -> `NEVER_GOVERNED`: no se pausa nada, y se DECLARA que el dominio lo
#:     calcula el motor heredado desde el primer minuto. Declarado no es silencioso, y no transferido no es devuelto.
#: Ninguna magnitud se elige aqui: lo unico que se decide es sobre que estado se aplica la pausa que el usuario
#: resolvio.]*
NEVER_GOVERNED = ("THE_AUTHORITY_STOPPED_WITHOUT_EVER_GOVERNING_A_MINUTE_SO_THERE_IS_NO_EXPERIMENTAL_STATE_TO_"
                  "PRESERVE_AND_THE_LEGACY_ENGINE_COMPUTES_THE_DOMAIN_FROM_THE_FIRST_MINUTE_AS_DECLARED_HERE")
A_GENUINE_PHYSIOLOGICAL_COURSE = "THIS_IS_THE_PATIENTS_OWN_PHYSIOLOGICAL_COURSE_PRODUCED_BY_AN_ENGINE"
#: Ningun minuto simulado paso en este turno, asi que no habia valor que producir. No es una degradacion.
NO_MINUTE_DUE = "NO_SIMULATED_MINUTE_PASSED_IN_THIS_TURN_SO_NO_VALUE_WAS_DUE"
#: La capa no esta instalada en este encuentro (la bandera no nombra un modo, o la autoridad nunca abrio). Es el
#: comportamiento del cierre y de produccion, no una degradacion.
NOT_INSTALLED_STATE = "THE_SUBSTITUTION_LAYER_IS_NOT_INSTALLED_IN_THIS_ENCOUNTER"
#: El dominio cambio dentro del turno sin venir de la autoridad. El veredicto ya lo acusa; el estado no lo suaviza.
LEAKED_STATE = LEGACY_LEAKED
GOVERNANCE_STATES = (GOVERNING, STOPPED, NEVER_GOVERNED, NO_CORE_VALUE, NO_MINUTE_DUE, NOT_INSTALLED_STATE,
                    LEAKED_STATE)
#: Los estados que `TD-2851` midio como silenciosos, mas el que el punto 7 separa de `STOPPED`. `NEVER_GOVERNED` es
#: una degradacion de la SUSTITUCION --el experimento no llego a correr-- aunque no lo sea del dominio, que ningun
#: minuto dejo de tener su motor: por eso cuenta como degradado y no pausa nada.
DEGRADED_STATES = (STOPPED, NEVER_GOVERNED, NO_CORE_VALUE)

#: Por que una resolucion no concedio la propiedad de ningun dominio. Nunca un silencio.
NO_FLAG = "THE_SUBSTITUTION_FLAG_IS_NOT_SET_TO_A_MODE"
NO_SITE = "NO_AUTHORITY_SITE_IN_THE_STORE"
SITE_HALTED = "THE_AUTHORITY_SITE_IS_HALTED"
NO_GRANT = "THE_SITE_STANDS_UNDER_NO_GRANT"
DOMAIN_NOT_LIVE = "THE_DOMAIN_IS_REGISTERED_BUT_NOT_LIVE"
DOMAIN_NOT_REGISTERED = "THE_DOMAIN_IS_NOT_A_REGISTERED_SPEC"
NO_STATE = "THE_STORE_HOLDS_NO_ENCOUNTER_STATE"


def mode(environ: Mapping[str, str] | None = None) -> str:
    """El modo que la bandera de proceso declara. Cualquier cosa que no sea un modo conocido es `off`."""
    live = os.environ if environ is None else environ
    asked = str(live.get(FLAG, "") or "").strip().lower()
    return asked if asked in (MODE_SUBSTITUTE, MODE_WITHHELD) else MODE_OFF


#: La clave del ANCLA de procedencia durable que un compromiso REAL de la autoridad escribe en el propio estado
#: (`runtime_authority.PROVENANCE_ANCHOR_KEY`). Se lee POR CLAVE y no importando la capa: leer una clave de un
#: diccionario no es un cruce, y es exactamente como la lee `physiology_view`. Es lo que permite distinguir «la
#: autoridad DEJO de gobernar en el minuto N» de «la autoridad nunca goberno este encuentro», sin guardar ningun
#: estado nuevo: el ancla ya es la evidencia durable que el propio encuentro dejo.
PROVENANCE_ANCHOR_KEY = "phase3_authority_anchor"
ANCHOR_TYPE = "phase3_authority_provenance_anchor"
STATE_AUTHORITY_OCCURRED = "AUTHORITY_OCCURRED"


def last_minute_the_authority_governed(state: Any) -> int | None:
    """El ultimo minuto que un compromiso REAL de la autoridad dejo anclado en este estado, o `None`. Nunca lanza.

    No verifica el digesto del ancla --eso lo hace la capa que la escribe, que esta no importa--: comprueba la
    forma, el tipo y el estado. Cualquier otra cosa se lee como «no hay ancla», que es «no gobernó todavia».
    """
    try:
        anchor = state.get(PROVENANCE_ANCHOR_KEY) if isinstance(state, Mapping) else None
        if not isinstance(anchor, Mapping):
            return None
        if anchor.get("record_type") != ANCHOR_TYPE or anchor.get("authority_state") != STATE_AUTHORITY_OCCURRED:
            return None
        minute = anchor.get("last_authority_minute")
        return None if isinstance(minute, bool) or not isinstance(minute, int) else int(minute)
    except Exception:                                                # un ancla que ni siquiera se puede leer no lo es
        return None


def degraded_turn(turn: Any) -> bool:
    """Si ESTE turno declara uno de los dos estados degradados de `TD-2851`. Nunca lanza.

    Es la pregunta que `runtime_authority.authority_turn` hace para decidir si tiene que publicar la procedencia de
    un turno en el que la capa no se instalo. Con la bandera apagada corta antes de tocar el almacen, de modo que la
    ruta de produccion sigue costando lo que costaba: una consulta del entorno y el objeto de siempre.
    """
    try:
        return bool(getattr(turn, "governance_state", "") in DEGRADED_STATES)
    except Exception:                                                # pragma: no cover - una duda no publica nada
        return False


# =================================================================================================================
# 3 · el observable con dueno: V2 del contrato
# =================================================================================================================
class OwnedObservable(dict):
    """`state["observable"]` bajo el contrato V2. Un `dict` en todo lo demas.

    Con `owned=()` o con la ventana cerrada es V1 exacto. Con la ventana abierta, un campo de `owned` solo acepta la
    escritura que entra por `through_the_door`; toda otra se descarta y queda en `refused`, con su sitio de llamada.
    """

    #: Los metodos de `dict` que ESCRIBEN. Declarados aqui para que una guarda pueda comprobar que estan todos.
    #: `__ior__` esta aqui por una razon medida: `dict.__ior__` esta implementado en C y NO llama al `update` de
    #: Python de la subclase, asi que `o |= {...}` se saltaba la guarda entera. Lo encontro `test_a4`.
    WRITING_METHODS = ("__setitem__", "__delitem__", "update", "setdefault", "pop", "popitem", "clear", "__ior__")

    def __init__(self, data: Mapping | None = None, owned: Sequence[str] = (),
                 derive: Any = None) -> None:
        super().__init__(dict(data or {}))
        self._owned = frozenset(str(name) for name in (owned or ()))
        #: La derivacion declarada de un campo que la PANTALLA deriva de los numeros con dueno. No es una magnitud
        #: nueva y no es el valor heredado: ver `display_derivation`.
        self._derive = derive
        self._window = 0
        self._door = 0
        self._refused: list = []
        #: Los campos que LA CAPA escribio por la derivacion declarada, no el motor heredado. El veredicto de
        #: cierre lo necesita para no acusar de fuga lo que puso ella misma, y el VALOR se recomputa al cerrar.
        self._derived_fields: set = set()

    # -- la ventana y la puerta ---------------------------------------------------------------------------
    @property
    def owned(self) -> frozenset:
        return self._owned

    @property
    def window_open(self) -> bool:
        return self._window > 0 and self._door == 0

    @property
    def refused(self) -> tuple:
        return tuple(dict(item) for item in self._refused)

    def open_window(self) -> None:
        self._window += 1

    def close_window(self) -> None:
        self._window = max(0, self._window - 1)

    def through_the_door(self) -> "_Door":
        """El contexto en el que una escritura de un campo con dueno SI aterriza. Es la unica."""
        return _Door(self)

    def _blocked(self, how: str, field: str, value: Any) -> bool:
        if not self.window_open or str(field) not in self._owned:
            return False
        stack = [frame for frame in traceback.extract_stack()[:-2]
                 if "substitution_site" not in str(frame.filename)]
        # Un campo que la pantalla DERIVA de los numeros con dueno y que todavia no existe en el estado: la
        # escritura heredada no aterriza, y en su lugar se escribe la derivacion declarada sobre los numeros con
        # dueno que ya estan aqui. Medido: `state["observable"]` llega SIN `map` --quien lo crea es el primer
        # `_surface`-- y `family_engine._surface` deriva `state["hidden"]["effective_map"]` de `o["map"]` en su
        # linea siguiente, asi que sin la clave levanta `KeyError`. Se deriva en el momento del intento, y no al
        # abrir el turno, porque sembrarlo al abrir deja de ser una llegada intacta y la sombra se niega a mapearla
        # (`observable.map live 65 / arrival None`): medido en la pagina real, no supuesto.
        derived = None
        if how in ("__setitem__", "update", "setdefault") and str(field) not in self and self._derive is not None:
            try:
                derived = self._derive(str(field), dict(self))
            except Exception:                                        # pragma: no cover
                derived = None
            if derived is not None:
                dict.__setitem__(self, str(field), derived)
                # Se anota: el veredicto de cierre tiene que saber que este valor lo puso LA CAPA, por la
                # derivacion declarada, y no el motor heredado. Si no lo supiera, lo acusaria de fuga --y lo
                # acuso al medirlo--. Lo que se anota es el nombre; el VALOR se recomputa al cerrar.
                self._derived_fields.add(str(field))
        self._refused.append({
            "how": how, "field": str(field), "value": value,
            "present_before": str(field) in self,
            "value_before": dict.get(self, str(field)),
            "display_derivation_written_instead": derived,
            # El sitio de llamada que intento escribir, tal como el interprete lo ve. Es la TRAZA DE EJECUCION
            # que el mandato pide: no una lectura de la fuente, sino quien escribio de verdad.
            "written_from": f"{os.path.basename(stack[-1].filename)}::{stack[-1].name}:{stack[-1].lineno}"
                            if stack else "unknown",
            "stack": [f"{os.path.basename(frame.filename)}::{frame.name}:{frame.lineno}" for frame in stack[-6:]],
        })
        return True

    # -- los siete metodos que escriben -------------------------------------------------------------------
    def __setitem__(self, key: Any, value: Any) -> None:
        if self._blocked("__setitem__", key, value):
            return
        super().__setitem__(key, value)

    def __delitem__(self, key: Any) -> None:
        if self._blocked("__delitem__", key, None):
            return
        super().__delitem__(key)

    def update(self, *args: Any, **kwargs: Any) -> None:            # type: ignore[override]
        incoming: dict = {}
        for item in args:
            incoming.update(dict(item) if not hasattr(item, "keys") else {k: item[k] for k in item.keys()})
        incoming.update(kwargs)
        for key, value in incoming.items():
            self[key] = value                                       # cada uno por la misma puerta

    def __ior__(self, other: Any) -> "OwnedObservable":              # type: ignore[override]
        self.update(other)
        return self

    def setdefault(self, key: Any, default: Any = None) -> Any:     # type: ignore[override]
        if key in self:
            return super().__getitem__(key)
        if self._blocked("setdefault", key, default):
            return default
        super().__setitem__(key, default)
        return default

    def pop(self, key: Any, *default: Any) -> Any:                  # type: ignore[override]
        if self._blocked("pop", key, None):
            return super().get(key) if not default else default[0]
        return super().pop(key, *default)

    def popitem(self) -> tuple:                                     # type: ignore[override]
        if self and str(next(reversed(self))) in self._owned and self._blocked("popitem", next(reversed(self)), None):
            return (next(reversed(self)), super().__getitem__(next(reversed(self))))
        return super().popitem()

    def clear(self) -> None:                                        # type: ignore[override]
        kept = {name: super(OwnedObservable, self).__getitem__(name) for name in list(self)
                if str(name) in self._owned and self._blocked("clear", name, None)}
        super().clear()
        super().update(kept)

    # -- copiar sin pasar por la guarda, y SIN perder la ventana --------------------------------------------
    # Dos razones medidas, las dos del motor heredado y ninguna supuesta:
    #
    # 1. `copy.deepcopy` de una subclase de `dict` pone el `__dict__` PRIMERO y luego los items uno a uno, con
    #    `y[key] = value`. Sin `__deepcopy__`, una copia profunda hecha dentro de la ventana perderia los campos con
    #    dueno. Copiar no es escribir, asi que la copia entra por `dict.update` y no por la guarda.
    # 2. El turno heredado **no evoluciona el estado real**: `execute_family_bundle` hace `candidate = deepcopy(state)`,
    #    evoluciona el candidato llamando `_surface(candidate)` una vez por minuto y termina con
    #    `state.clear(); state.update(candidate)` (`family_engine.py`, los tres sitios de `_surface`). Por eso la
    #    ventana y el registro de rechazos **viajan con la copia**: el objeto que el motor escribe es un descendiente
    #    del que esta capa instalo, y es el mismo turno. Con la ventana puesta a cero en la copia, la primera medicion
    #    en la pagina real dio **0 escrituras rechazadas** y la sustitucion no sustituia nada.
    def _clone_into(self, clone: "OwnedObservable") -> "OwnedObservable":
        clone._owned, clone._window, clone._door = self._owned, self._window, self._door
        clone._derive = self._derive
        clone._refused = self._refused                               # la MISMA lista: una copia es el mismo turno
        clone._derived_fields = self._derived_fields                 # y el mismo conjunto, por lo mismo
        return clone

    def __deepcopy__(self, memo: dict) -> "OwnedObservable":
        clone = self._clone_into(OwnedObservable.__new__(OwnedObservable))
        memo[id(self)] = clone
        dict.update(clone, {deepcopy(key, memo): deepcopy(value, memo) for key, value in self.items()})
        return clone

    def __copy__(self) -> "OwnedObservable":
        clone = self._clone_into(OwnedObservable.__new__(OwnedObservable))
        dict.update(clone, dict(self))
        return clone

    def __reduce__(self):
        return (_rebuild, (dict(self), sorted(self._owned)))


def _rebuild(data: Mapping, owned: Sequence[str]) -> OwnedObservable:
    return OwnedObservable(data, owned)


@dataclasses.dataclass(frozen=True)
class AuthorityPort:
    """Lo unico que esta capa necesita del sitio de autoridad, **inyectado** y no importado.

    POR QUE ASI, y no con un `import runtime_authority`: la guarda de aislamiento
    `test_shadow_core_isolation::test_cutting_the_shadow_bridge_restores_the_phase2_isolation_exactly` declara que
    **de la aplicacion solo `app.py` cruza** hacia la autoridad, y con el segundo cruce midio exactamente eso:
    `['app.py', 'substitution_site/__init__.py']`. La guarda tiene razon y no se afloja. Se invierte la dependencia:
    el modulo que YA es el cruce declarado pasa las cuatro cosas, y esta capa no nombra la autoridad en ningun
    `import`.

    Y de paso queda mejor: la capa no alcanza la fisiologia por ningun camino --no importa `clinical_core`, ni nada
    que llegue a el-- y eso se puede medir por AST sobre su propia fuente.
    """
    #: La clave con la que el sitio vive en el almacen de la sesion.
    site_key: str
    #: Abrir el sitio si todavia no existe (idempotente). Ruta de tiempo clinico.
    site_for: Any
    #: La derivacion de la media arterial: la MISMA funcion que el commit de la autoridad escribe.
    derived_map: Any
    #: La especificacion de un dominio registrado, por sus campos, o `None`.
    registered_domain: Any


def display_derivation(field: str, observable: Mapping, *, derived_map: Any = None) -> Any:
    """La derivacion que la PANTALLA hace de un campo a partir de los numeros con dueno, o `None` si no hay ninguna.

    Hoy es una sola: la media arterial. La funcion que la construye llega **inyectada** en `derived_map` --es
    `runtime_authority.derived_map`, la MISMA que el commit de la autoridad escribe y que una prueba fija contra
    `app.learner_vitals_snapshot`-- y sin ella esta funcion devuelve `None`: la capa no nombra la autoridad en
    ningun `import` y no inventa ninguna formula de repuesto. No se elige ninguna magnitud aqui y no se lee ningun
    numero del motor heredado.
    """
    if str(field) != "map" or derived_map is None:
        return None
    try:
        return derived_map(dict(observable).get("sbp"), dict(observable).get("dbp"))
    except Exception:                                                # pragma: no cover
        return None


class _Door:
    """Mientras este contexto esta abierto, los campos con dueno aceptan escritura. Reentrante."""

    def __init__(self, observable: OwnedObservable) -> None:
        self._observable = observable

    def __enter__(self) -> OwnedObservable:
        self._observable._door += 1
        return self._observable

    def __exit__(self, *exc: Any) -> bool:
        self._observable._door = max(0, self._observable._door - 1)
        return False


# =================================================================================================================
# 4 · la propiedad del dominio, resuelta ANTES de la evolucion del turno
# =================================================================================================================
@dataclasses.dataclass(frozen=True)
class Ownership:
    """Quien es el dueno de cada dominio transferido en ESTE turno, decidido antes de calcular nada."""

    mode: str
    domain_id: str
    fields: tuple
    derived: tuple
    case_id: str
    grant_id: str
    reason: str = ""

    @property
    def granted(self) -> bool:
        return bool(self.fields) and self.mode in (MODE_SUBSTITUTE, MODE_WITHHELD)

    @property
    def all_fields(self) -> tuple:
        return tuple(self.fields) + tuple(self.derived)

    def to_dict(self) -> dict:
        return {"mode": self.mode, "domain_id": self.domain_id, "fields": list(self.fields),
                "derived": list(self.derived), "case_id": self.case_id, "grant_id": self.grant_id,
                "granted": self.granted, "reason": self.reason}


def resolve(store: Any, *, port: AuthorityPort | None = None,
            environ: Mapping[str, str] | None = None) -> Ownership:
    """La propiedad de los dominios transferidos, resuelta ANTES de que el turno evolucione.

    Nunca lanza: cualquier duda es «ningun dominio transferido», que es el comportamiento del cierre. Exige la MISMA
    configuracion de desarrollo autorizada que la autoridad viva -- el sitio abierto, no detenido, bajo una concesion,
    sobre un dominio REGISTRADO y VIVO -- mas su propia bandera. No amplia nada: si el sitio no abrio, aqui no hay
    dueno.
    """
    asked = mode(environ)
    if asked == MODE_OFF:
        return Ownership(MODE_OFF, "", (), (), "", "", NO_FLAG)
    if port is None:
        return Ownership(MODE_OFF, "", (), (), "", "", NO_SITE)
    try:
        site = store.get(port.site_key)
        if site is None and isinstance(store.get("state"), Mapping):
            # P14-SUB: en la ruta de TIEMPO CLINICO (una pregunta, una exploracion) el sitio todavia no existe
            # cuando la pagina abre el turno: lo abre `app._runtime_authority_site()` unos pasos mas adelante y
            # antes de `advance_clinical_time`. Medido: por eso la primera pregunta dejaba sus dos minutos de
            # presion heredada sin cubrir y su primer compromiso seguia siendo una sobrescritura. Pedir el sitio
            # AQUI es exactamente lo que el mandato pide --«la autoridad de cada dominio se determine antes de
            # calcular su evolucion»--, es idempotente (`site_for` abre uno solo, y solo en la llegada) y solo
            # ocurre cuando esta bandera nombra un modo: con la bandera apagada esta rama no se alcanza.
            site = port.site_for(store["state"], store, environ=environ)
        if site is None:
            return Ownership(MODE_OFF, "", (), (), "", "", NO_SITE)
        if getattr(site, "halted", False):
            return Ownership(MODE_OFF, "", (), (), "", "", SITE_HALTED)
        if not getattr(site, "grant", None):
            return Ownership(MODE_OFF, "", (), (), "", "", NO_GRANT)
        if not isinstance(store.get("state"), Mapping):
            return Ownership(MODE_OFF, "", (), (), "", "", NO_STATE)
        spec = port.registered_domain(getattr(site, "domain", ()) or ())
        if spec is None:
            return Ownership(MODE_OFF, "", (), (), "", "", DOMAIN_NOT_REGISTERED)
        if not spec.live:
            return Ownership(MODE_OFF, "", (), (), "", "", f"{DOMAIN_NOT_LIVE}: {spec.domain_id}")
        return Ownership(asked, spec.domain_id, tuple(spec.fields), tuple(spec.derived_in_display),
                         str(dict(store["state"]).get("case_id") or ""), str(spec.grant_id),
                         "resolved before the turn evolved anything")
    except Exception as problem:                                     # pragma: no cover - una duda es el cierre
        return Ownership(MODE_OFF, "", (), (), "", "", f"{NO_SITE}: {type(problem).__name__}")


# =================================================================================================================
# 5 · el turno: instalar antes de la evolucion, verificar al cerrar
# =================================================================================================================
class SubstitutionTurn:
    """Un turno bajo sustitucion. Se instala al entrar, antes de la evolucion, y se verifica al salir."""

    def __init__(self, store: Any, ownership: Ownership, route: str = "",
                 port: AuthorityPort | None = None) -> None:
        self.store = store
        self.port = port
        #: La derivacion de pantalla, atada al puerto de ESTE turno. Sin puerto no deriva nada: ni una formula de
        #: repuesto ni un numero inventado. Se pasa al observable y la usa tambien el veredicto de cierre.
        self.derive = (lambda field, observable: display_derivation(
            field, observable, derived_map=port.derived_map)) if port is not None else None
        self.ownership = ownership
        self.route = str(route or "")
        self.baseline: dict = {}
        #: Que campos del dominio ESTABAN al abrir el turno. `baseline` no lo dice: un campo ausente y uno con
        #: valor `None` se leen igual, y la derivacion declarada solo puede CREAR un campo, nunca sustituir uno.
        self.baseline_present: dict = {}
        self.arrived_with: dict = {}
        self.verdict: str = NOT_INSTALLED
        self.detail: str = ""
        self.refused: tuple = ()
        self.guard_present_at_close: bool | None = None
        self.withheld_at_close: tuple = ()
        self.committed_before: tuple = ()
        self._observable: OwnedObservable | None = None
        #: P16-DEG: el reloj del encuentro al abrir y al cerrar. Es lo que distingue «el nucleo no produjo valor
        #: mientras el tiempo pasaba» de «no habia valor que producir porque ningun minuto paso»: sin el, los dos
        #: cierran con el mismo veredicto (`CARRIED`) y la degradacion queda indistinguible de un turno legitimo.
        self.minute_at_open: int | None = None
        self.minute_at_close: int | None = None
        self.governance_state: str = NOT_INSTALLED_STATE
        self.governance_why: str = ""

    # -- el estado vivo, releido cada vez (la pagina lo reemplaza a mitad de turno) -------------------------
    def _state(self) -> dict | None:
        try:
            state = self.store.get("state")
        except Exception:
            return None
        return state if isinstance(state, dict) else None

    def _point(self) -> dict:
        state = self._state() or {}
        observable = dict(state.get("observable") or {})
        return {name: observable.get(name) for name in self.ownership.all_fields}

    def _present(self) -> dict:
        state = self._state() or {}
        observable = dict(state.get("observable") or {})
        return {name: (name in observable) for name in self.ownership.all_fields}

    def _minute(self) -> int | None:
        """El reloj simulado del encuentro, o `None`. Nunca lanza y nunca lo mueve."""
        value = (self._state() or {}).get("sim_time")
        return None if isinstance(value, bool) or not isinstance(value, (int, float)) else int(value)

    # -- entrar: la propiedad ya esta resuelta; aqui solo se instala ----------------------------------------
    def __enter__(self) -> "SubstitutionTurn":
        state = self._state()
        if state is None or not self.ownership.granted:
            return self
        site = None
        try:
            site = self.store.get(self.port.site_key) if self.port is not None else None
            self.committed_before = tuple(site.minutes_committed)
        except Exception:
            self.committed_before = ()
        self.arrived_with = self._point()
        self.minute_at_open = self._minute()
        observable = OwnedObservable(state.get("observable") or {}, self.ownership.all_fields,
                                     derive=self.derive)
        state["observable"] = observable
        self._observable = observable
        self.baseline = dict(self.arrived_with)
        self.baseline_present = {name: bool(presente) for name, presente in self._present().items()}
        observable.open_window()
        return self

    # -- salir: cerrar la ventana, VERIFICAR y desinstalar --------------------------------------------------
    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        if self._observable is None:
            return False
        self._observable.close_window()
        self.refused = self._observable.refused
        state = self._state()
        live = state.get("observable") if isinstance(state, dict) else None
        self.guard_present_at_close = isinstance(live, OwnedObservable)
        if isinstance(live, OwnedObservable):
            self.refused = tuple(list(self.refused) + [item for item in live.refused
                                                       if item not in self.refused])
        self.withheld_at_close = self._withhold(state)
        self.verdict, self.detail = self._judge()
        self.minute_at_close = self._minute()
        self.governance_state, self.governance_why = self._governance_state()
        # Desinstalar SIEMPRE: la capa es reversible turno a turno y no deja nada instalado fuera de su ventana.
        if isinstance(state, dict) and isinstance(state.get("observable"), OwnedObservable):
            state["observable"] = dict(state["observable"])
        return False

    def _withhold(self, state: Any) -> tuple:
        """El control negativo, aplicado AL CERRAR: los campos que el nucleo no escribio este turno se retiran.

        Se retiran al cerrar y no al abrir, por una razon **medida y no supuesta**: dentro del turno el propio motor
        heredado LEE el dominio transferido del estado --`family_engine._surface` deriva `state["hidden"]`
        `effective_map` de `o["map"]` justo despues de escribirlo-- y sin la clave levanta `KeyError`. Esa lectura
        es una dependencia heredada real del dominio transferido, esta medida aparte
        (`test_effective_substitution_analysis.legacy_reads_of_the_domain`) y queda declarada en `TD-2053`; no se
        repara aqui. Retirar al cerrar deja sin numero **lo que la pantalla lee**, que es la pregunta del control.
        """
        if self.ownership.mode != MODE_WITHHELD or not isinstance(state, dict):
            return ()
        written = self._written_this_turn()
        if written is not None:
            return ()                                                # el nucleo SI escribio: no hay nada que retener
        observable = state.get("observable")
        removed = []
        if isinstance(observable, OwnedObservable):
            with observable.through_the_door():
                for name in self.ownership.all_fields:
                    if name in observable:
                        observable.pop(name, None)
                        removed.append(name)
        elif isinstance(observable, dict):
            for name in self.ownership.all_fields:
                if name in observable:
                    observable.pop(name, None)
                    removed.append(name)
        return tuple(removed)

    def _judge(self) -> tuple:
        """El veredicto del turno, derivado del estado real y del registro de la autoridad. Nunca de una promesa."""
        point, present = self._point(), self._present()
        written = self._written_this_turn()
        if written is not None and all(point.get(name) == written.get(name)
                                       for name in self.ownership.fields):
            return CORE_GOVERNED, f"el dominio vale exactamente el candidato escrito de la autoridad: {written}"
        if self.ownership.mode == MODE_WITHHELD:
            # El control negativo: el nucleo no escribio este turno. Si la sustitucion es efectiva, el campo NO
            # aparece; si solo fuera una correccion, aqui habria el numero que el motor heredado calculo.
            if not any(present.values()):
                return WITHHELD_ABSENT, "el nucleo no escribio y ningun campo del dominio esta presente al cerrar"
            return (LEGACY_LEAKED,
                    f"el nucleo no escribio y sin embargo el dominio tiene valor: {point}")
        if point == self.baseline:
            return CARRIED, "nada se comprometio y el dominio vale lo que valia al abrir el turno"
        derivado = self._carried_with_its_own_derivation(point)
        if derivado is not None:
            return CARRIED, derivado
        return (LEGACY_LEAKED,
                f"el dominio cambio dentro del turno sin venir de la autoridad: {self.baseline} -> {point}"
                + (f"; candidato escrito {written}" if written is not None else "; la autoridad no escribio"))

    # -- P16-DEG (`TD-2851`): cual de los estados esta en curso, derivado de la evidencia del turno ----------
    def _governance_state(self) -> tuple:
        """El estado de gobierno del dominio en ESTE turno. Derivado del reloj y del registro de la autoridad.

        No es una etiqueta: las tres entradas son evidencia que el turno dejo --el veredicto de cierre, que ya se
        deriva del estado real; el reloj al abrir y al cerrar; y si la autoridad escribio un candidato en este
        turno, leido de su propio registro--. Y no dice que hacer con el estado: sólo cual es.

        POR QUE EL RELOJ ES NECESARIO Y NO UN ADORNO. `CARRIED` es un veredicto **admisible**: un turno que no mueve
        el reloj (una via venosa) cierra con el dominio valiendo lo que valia, y eso es correcto. El nucleo mudo
        cierra con el MISMO veredicto, y ahi no es correcto: el tiempo paso y nadie produjo un numero. Sin el reloj
        los dos son indistinguibles, que es exactamente el silencio que `TD-2851` midio.
        """
        advanced = (self.minute_at_open is not None and self.minute_at_close is not None
                    and self.minute_at_close > self.minute_at_open)
        window = f"minutos {self.minute_at_open} -> {self.minute_at_close}"
        if self.verdict == LEGACY_LEAKED:
            return LEAKED_STATE, f"el veredicto del turno ya acusa la fuga ({window}): {self.detail}"
        if self.verdict == CORE_GOVERNED:
            return GOVERNING, f"la autoridad comprometio el dominio en este turno ({window})"
        if not advanced:
            return NO_MINUTE_DUE, (f"ningun minuto simulado paso en este turno ({window}): no habia valor que "
                                   "producir y el dominio vale lo que valia al abrir")
        frozen = sorted(name for name, presente in self._present().items() if presente)
        return NO_CORE_VALUE, (
            f"el reloj avanzo ({window}) y la autoridad no escribio ningun candidato, mientras la capa seguia "
            f"rechazando la escritura heredada ({len(self.refused)} rechazos): lo que estos campos llevan no lo "
            f"produjo ningun motor en este minuto, es lo que traian: {frozen or 'ningun campo presente'}")

    def _fields_no_engine_produced(self) -> tuple:
        """Los campos con dueno que, en este turno, no produjo ningun motor. Vacio fuera del estado `NO_CORE_VALUE`.

        Es el punto 3 del encargo: que el valor congelado venga marcado como **no producido por nadie en ese
        minuto**, en el registro. Un campo RETENIDO por el control negativo no esta aqui porque no esta: el informe
        ya lo nombra en `withheld_at_close`.
        """
        if self.governance_state != NO_CORE_VALUE:
            return ()
        return tuple(sorted(name for name, presente in self._present().items() if presente))

    def _carried_with_its_own_derivation(self, point: Mapping) -> str | None:
        """Si lo unico que separa al punto de la base es la derivacion que ESTA CAPA escribio. Si no, `None`.

        Por que hace falta: el campo que la pantalla deriva (`map`) llega **ausente** y el motor heredado lo crea en
        su primera escritura. Cuando esa escritura no aterriza, la capa escribe en su lugar la derivacion declarada
        --`runtime_authority.derived_map`, la misma que el commit de la autoridad escribe-- para que el encuentro no
        levante `KeyError` (`TD-2053`). Sin esto, el veredicto acusa de fuga un valor que puso la propia capa, y lo
        acuso al medirlo en el brazo `substitute` del control negativo.

        Que NO afloja: el valor se **recomputa** aqui sobre el punto de cierre y tiene que coincidir exactamente; el
        campo tiene que estar en el conjunto que la capa anoto; tiene que haber estado **ausente** en la base --una
        derivacion nunca sustituye un valor que ya estaba--; y **todos** los demas campos con dueno tienen que valer
        lo que valian. Un `sbp` movido sigue siendo una fuga.
        """
        if not self._observable_derived_fields():
            return None
        derivados = self._observable_derived_fields()
        for name in self.ownership.fields:
            if name in derivados:
                continue
            if point.get(name) != self.baseline.get(name):
                return None
        detalle = {}
        for name in sorted(derivados):
            if self.baseline.get(name) is not None or self.baseline_present.get(name):
                return None                                          # ya estaba: una derivacion no lo sustituye
            esperado = self.derive(name, point) if self.derive is not None else None
            if esperado is None or point.get(name) != esperado:
                return None
            detalle[name] = esperado
        return ("nada se comprometio; el dominio vale lo que valia al abrir y los campos que la pantalla DERIVA los "
                f"escribio esta capa con la derivacion declarada, recomputada al cerrar: {detalle}")

    def _observable_derived_fields(self) -> set:
        """Los campos que la capa escribio por derivacion, leidos del observable instalado. Vacio si no hay."""
        campos = getattr(self._observable, "_derived_fields", None)
        return set(campos) if campos else set()

    def _written_this_turn(self) -> dict | None:
        """El candidato que la autoridad escribio en ESTE turno, leido de su propio registro. `None` si no escribio."""
        try:
            site = self.store.get(self.port.site_key) if self.port is not None else None
            if site is None:
                return None
            nuevos = [minute for minute in site.minutes_committed if minute not in self.committed_before]
            for record in reversed(list(site.records)):
                if record.get("committed") and int(record.get("minute", -1)) in (nuevos or list(site.minutes_committed)):
                    written = dict(record.get("written_candidate") or {})
                    return written or None
            return None
        except Exception:
            return None

    # -- lo que la traza de ejecucion entrega ----------------------------------------------------------------
    def report(self) -> dict:
        return {"route": self.route, "ownership": self.ownership.to_dict(), "verdict": self.verdict,
                "detail": self.detail, "baseline": dict(self.baseline), "closed_with": self._point(),
                "arrived_with": dict(self.arrived_with),
                # -- P16-DEG (`TD-2851`): el estado declarado del turno, en la procedencia y no en la pantalla ----
                "governance_state": self.governance_state,
                "governance_why": self.governance_why,
                "degraded": self.governance_state in DEGRADED_STATES,
                "minute_at_open": self.minute_at_open, "minute_at_close": self.minute_at_close,
                "the_authority_committed_in_this_turn": self._written_this_turn() is not None,
                "last_minute_the_authority_governed": last_minute_the_authority_governed(self._state()),
                "fields_no_engine_produced_in_this_minute": list(self._fields_no_engine_produced()),
                "display_derivations_written": [item["field"] for item in self.refused
                                                if item.get("display_derivation_written_instead") is not None],
                "guard_present_at_close": self.guard_present_at_close,
                "withheld_at_close": list(self.withheld_at_close),
                "legacy_writes_refused": len(self.refused),
                "refused": [dict(item) for item in self.refused],
                "contract": CONTRACT_V2}


class _NoSubstitution:
    """Ningun dominio transferido en este turno: el encuentro corre exactamente como corria. Cuesta nada.

    P16-DEG (`TD-2851`). Este objeto es tambien el **modo (a)** que la medicion hallo: cuando la autoridad se
    detiene a mitad de encuentro, `resolve` deja de conceder la propiedad y la capa desaparece, de modo que el motor
    heredado vuelve a gobernar el dominio. Por eso declara su propio estado --`STOPPED` cuando la autoridad se
    detuvo, `NOT_INSTALLED_STATE` cuando nunca hubo capa-- en vez de quedarse con un `NOT_INSTALLED` mudo que se lee
    igual en los dos casos. Lo que el estado NO hace es decidir que pasa: el encuentro sigue exactamente como
    seguia.
    """

    verdict = NOT_INSTALLED
    refused: tuple = ()
    guard_present_at_close = None
    #: Punto 7: el dominio en pausa, lo que se conservo y las escrituras heredadas que se retiraron.
    paused_fields: tuple = ()
    preserved: dict = {}
    paused_writes: tuple = ()

    def __init__(self, ownership: Ownership | None = None, route: str = "", *,
                 store: Any = None, port: AuthorityPort | None = None) -> None:
        self.ownership = ownership or Ownership(MODE_OFF, "", (), (), "", "", NO_FLAG)
        self.route = str(route or "")
        self._store, self._port = store, port
        self.governance_state, self.governance_why, self.governed_until = self._declare()

    def _declare(self) -> tuple:
        """El estado de un turno SIN capa, con su razon. Corta antes de tocar el almacen cuando no hay bandera."""
        if self.ownership.reason in (NO_FLAG, ""):
            # La ruta de produccion: la bandera no nombra un modo. Ni una consulta al almacen.
            return NOT_INSTALLED_STATE, NO_FLAG, None
        state, halted, halt_reason = None, False, ""
        try:
            state = self._store.get("state") if self._store is not None else None
            site = self._store.get(self._port.site_key) if (
                self._store is not None and self._port is not None) else None
            halted = bool(getattr(site, "halted", False))
            halt_reason = str(getattr(site, "halt_reason", "") or "") if halted else ""
        except Exception:                                            # una duda no inventa un estado
            state, halted, halt_reason = None, False, ""
        governed_until = last_minute_the_authority_governed(state)
        if halted or str(self.ownership.reason or "").startswith(SITE_HALTED) or governed_until is not None:
            motivo = (f"{self.ownership.reason or SITE_HALTED}"
                      + (f"; la autoridad lo declara: {halt_reason}" if halt_reason else ""))
            if governed_until is not None:
                # *[2027-01-01, punto 7: goberno y se detuvo. Se CONSERVA su ultimo estado y la evolucion
                # experimental del dominio queda EN PAUSA, con el motivo dicho. No vuelve al motor heredado.]*
                return STOPPED, (
                    f"{motivo}; el ancla de procedencia dice que la autoridad goberno hasta el minuto "
                    f"{governed_until}: su estado se conserva y la evolucion experimental del dominio queda en "
                    "pausa por este fallo tecnico del modelo, que no es un hallazgo clinico"), governed_until
            # *[2027-01-01, punto 7: se detuvo SIN gobernar. No hay estado experimental que conservar, y pausar aqui
            # congelaria la llegada del caso durante todo el encuentro, que es lo que el mandato prohibe.]*
            return NEVER_GOVERNED, (
                f"{motivo}; el encuentro no llego a tener ningun minuto gobernado por la autoridad, de modo que no "
                "hay estado experimental que conservar: el dominio lo calcula el motor heredado desde el primer "
                "minuto, y esto lo declara en vez de callarlo"), governed_until
        return NOT_INSTALLED_STATE, str(self.ownership.reason or NO_FLAG), governed_until

    # -- punto 7 del mandato: en `STOPPED` el dominio se CONSERVA y su evolucion queda en PAUSA -----------------
    def _the_paused_fields(self) -> tuple:
        """Los campos cuya evolucion experimental queda en pausa: el dominio que la autoridad gobernaba. Nunca lanza.

        No salen de `self.ownership.fields`, que en este estado viene **vacio** a proposito --`resolve` devuelve
        `Ownership(MODE_OFF, "", (), (), ...)` en cuanto el sitio esta detenido--, sino del `spec` del dominio que el
        sitio sigue nombrando. Que ese `spec` siga ahi es lo que permite pausar exactamente el dominio transferido y
        **nada mas**: un campo que la autoridad nunca gobernó no se toca.
        """
        try:
            site = self._store.get(self._port.site_key) if (
                self._store is not None and self._port is not None) else None
            spec = self._port.registered_domain(getattr(site, "domain", ()) or ()) if (
                site is not None and self._port is not None) else None
            return tuple(getattr(spec, "fields", ()) or ())
        except Exception:                                            # una duda no pausa nada
            return ()

    def __enter__(self) -> "_NoSubstitution":
        # *[2027-01-01, punto 7: «conserva el estado y pausa la evolucion experimental afectada». Antes este objeto
        # era inerte en los dos estados, y la medicion hallo lo que el mandato ahora prohibe: con la autoridad
        # detenida el motor heredado **volvia a gobernar la presion a mitad de encuentro** (112/69 -> 104/63). La
        # pausa no es un rotulo: el valor del dominio se captura al abrir y se restituye al cerrar, de modo que lo que
        # el heredado escriba dentro del turno **no queda**. Fuera de `STOPPED` no cuesta nada: ni una lectura.]*
        if self.governance_state != STOPPED:
            return self
        self.paused_fields = self._the_paused_fields()
        self.preserved = self._read_the_domain()
        return self

    def _read_the_domain(self) -> dict:
        """El valor que los campos pausados traen. Solo los PRESENTES: crear una clave seria inventar un valor."""
        try:
            state = self._store.get("state") if self._store is not None else None
            observable = state.get("observable") if isinstance(state, Mapping) else None
            if not isinstance(observable, Mapping):
                return {}
            return {name: observable[name] for name in self.paused_fields if name in observable}
        except Exception:                                            # pragma: no cover - una duda no conserva nada
            return {}

    def __exit__(self, *exc: Any) -> bool:
        if self.governance_state != STOPPED or not self.preserved:
            return False
        # Restituir el valor conservado: la evolucion experimental del dominio queda EN PAUSA y el motor heredado no
        # lo gobierna. Solo los campos que se leyeron presentes al abrir, y solo con el valor que traian: esto no
        # escribe fisiologia, **retira** la escritura de un motor que el mandato ya no deja gobernar este dominio.
        try:
            state = self._store.get("state") if self._store is not None else None
            observable = state.get("observable") if isinstance(state, Mapping) else None
            if not isinstance(observable, MutableMapping):
                return False
            for name, value in self.preserved.items():
                if observable.get(name) != value:
                    observable[name] = value
                    self.paused_writes = self.paused_writes + ({"field": name, "restored_to": value},)
        except Exception:                                            # pragma: no cover
            pass
        return False

    def report(self) -> dict:
        return {"route": self.route, "ownership": self.ownership.to_dict(), "verdict": NOT_INSTALLED,
                "detail": self.ownership.reason, "legacy_writes_refused": 0, "refused": [],
                "governance_state": self.governance_state, "governance_why": self.governance_why,
                "degraded": self.governance_state in DEGRADED_STATES,
                "minute_at_open": None, "minute_at_close": None,
                "the_authority_committed_in_this_turn": False,
                "last_minute_the_authority_governed": self.governed_until,
                "fields_no_engine_produced_in_this_minute": [],
                # *[2027-01-01, punto 7: lo que la pausa hizo, en el registro. `paused_fields` es el dominio cuya
                # evolucion se detuvo; `legacy_writes_undone` son las escrituras del motor heredado que se
                # retiraron, una por una y con el valor al que se restituyo el campo. Vacio no significa «no se
                # pauso»: significa que el heredado no movio el dominio en este turno.]*
                "paused_fields": list(self.paused_fields),
                "legacy_writes_undone": [dict(item) for item in self.paused_writes],
                "this_is": A_TECHNICAL_FAILURE_OF_THE_MODEL if self.governance_state in DEGRADED_STATES
                else A_GENUINE_PHYSIOLOGICAL_COURSE,
                "contract": CONTRACT_V1}


#: Donde la capa deja la traza del ultimo turno, para que una pantalla docente o un arnes la lea sin reejecutar.
REPORT_KEY = "phase14_substitution_report"


def begin(store: Any, *, port: AuthorityPort | None = None, route: str = "",
          environ: Mapping[str, str] | None = None) -> Any:
    """El contexto de sustitucion de UN turno. Con la bandera apagada es un objeto compartido que no hace nada.

    Nunca lanza al abrir: una duda es el comportamiento del cierre.
    """
    try:
        ownership = resolve(store, port=port, environ=environ)
        if not ownership.granted:
            return _NoSubstitution(ownership, route, store=store, port=port)
        return SubstitutionTurn(store, ownership, route, port=port)
    except Exception:                                                # pragma: no cover
        return _NoSubstitution(None, route)


def publish(store: Any, turn: Any) -> None:
    """Deja la traza del turno en el almacen de la pagina. Nunca lanza y nunca escribe nada clinico."""
    try:
        store[REPORT_KEY] = turn.report()
    except Exception:                                                # pragma: no cover
        pass


def report_of(store: Any) -> dict | None:
    try:
        found = store.get(REPORT_KEY)
    except Exception:
        return None
    return dict(found) if isinstance(found, Mapping) else None
