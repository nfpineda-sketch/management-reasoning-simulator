"""La ACTIVACION EXPERIMENTAL de la via acido-base y del lactato del nucleo comun en la hemorragia digestiva.

POR QUE EXISTE ESTA CAPA
========================
El punto 13 del mandato del 2027-01-01 autoriza «activar experimentalmente la via acido-base del nucleo», y el punto
12 pide «consolidar la Enmienda 8». Medido antes de escribir una linea, el estado era este:

* el nucleo **calcula el gas entero** (`clinical_core.derived.respiration` devuelve diez cantidades) y **lo rehusa**
  para el perfil comprometido de esta familia: `acid_base_active` es `False` y lanza `CoreInvariantError` en vez de
  devolver un numero sin fisica detras. La negativa es correcta;
* el candidato que haria falta declarar **ya esta validado por el propio nucleo**
  (`clinical_core.acid_base.VALIDATION_CANDIDATE`, reconstruido contra corridas completas) y coincide digito a
  digito con la terna que corren las otras trece familias;
* `runtime_shadow_families.with_acid_base` construye una copia de desarrollo que declara la via, y esa copia
  **nunca se registra**: su propia ficha dice que «ningun adaptador registrado lo lee»;
* el **destino** de los valores existe desde la Fase 10 (`laboratory_site`, campos `lactate_mmol_l` y
  `paco2_mm_hg`), y para `gi_bleed` el tercero esta **vacio** por la razon medida de `TD-671`: ninguno de los dos
  motores produce el valor.

Es decir: habia mecanismo, habia candidato y habia destino, y no habia **nada que los uniera**. Esta capa los une,
detras de su propia bandera y **apagada por omision**.

LO QUE ESTA CAPA HACE
=====================
1. Construye la **configuracion activada** leyendo la copia de desarrollo: el perfil declara las cuatro cantidades
   que el nucleo exige juntas y las anclas recuperan el gas de llegada y la frecuencia intrinseca que el propio caso
   tiene escritos. **No elige ninguna magnitud**: las cuatro se leen de `clinical_core.acid_base` y las dos anclas
   del banco de casos.
2. Pasa la **compuerta de fidelidad del arribo** (`runtime_respiratory_view.acid_base_publication`), que **falla
   cerrado** cuando la PaCO2 publicada al minuto 0 no es la que el caso declara. Medido: en los dos casos de esta
   familia coincide **exactamente** (31,0 y 33,0 mmHg), que es lo que no ocurre en el asma (+17,69 y +44,63).
3. Escribe el minuto en el **destino que ya existe**, por `laboratory_site.write`, con su procedencia y con
   `is_the_patients_value = False` dentro del propio dato.
4. Declara, con cifras medidas y no con una etiqueta, **cual de las seis pruebas de sustitucion del punto 31** esta
   capa satisface y cual no (`substitution_proofs`).

LO QUE ESTA CAPA **NO** HACE, Y ES LO QUE MAS IMPORTA
=====================================================
* **NO es una sustitucion, y no se cuenta como una.** El punto 31 exige seis pruebas causales y esta capa satisface
  tres. Las tres que faltan tienen un nombre y una cifra: `family_engine::_diagnostic` sigue recalculando el
  laboratorio a pedido desde el estado oculto, ninguna pantalla lee la region, y el centinela ya publicado muestra
  que el numero que el residente lee sigue el del motor heredado (`family_state["lactate"]` 4,4 -> **99,9**;
  `docs/PHASE16_ENGINE_ATTRIBUTION.md` §4.1, filas 21 a 24). Una etiqueta de procedencia no es una sustitucion.
* **NO decide `GI-D3` ni `GI-D4`.** El adaptador registrado **no se toca**: `acid_base_active` sigue siendo `False`
  en el perfil comprometido y `acid_base_declared` sigue siendo `False` en el adaptador registrado, de modo que las
  seis afirmaciones del arbol que codifican que la decision docente sigue abierta siguen siendo ciertas. Declararla
  en el adaptador registrado seria registrar una aprobacion docente que no existe.
* **NO cambia lo que ve el residente.** Nada que no sea codigo de prueba importa este paquete, y la guarda de
  aislamiento lo mide (`test_shadow_core_isolation.py`): es un paquete de **solo desarrollo**, como
  `phase5_families`, `phase6_mechanisms` y `perfusion_authority`.
* **NO elige ninguna magnitud, no calibra nada y no valida nada clinicamente ni educativamente.**
* **NO toca** `clinical_core/`, el lector, `family_engine.py`, `clinical_cases.py`, `validation/`, los baselines,
  las concesiones, las instantaneas ni ningun registro sellado. No importa `app.py` ni ningun modulo raiz del
  tiempo de ejecucion. `COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False` y esta capa no lo lee para decidir nada.
* **NO adopta la regla de aclaramiento de la Enmienda 8.** `CoreProfile.lactate_clearance_adequacy_rule` sigue
  `UNSET`, y medido: declararla hoy **no cambiaria ni una cifra**, porque ningun lector del nucleo la lee
  (`derived.lactate_after_minute` no la consulta e `integration` no importa `oxygen_cascade`). Lo que cambiaria si
  un lector existiera esta medido en `test_gi_acid_lactate_analysis.compuerta_de_adecuacion`, con su coste.
"""
from __future__ import annotations

import os
from types import MappingProxyType
from typing import Any, Mapping

MODULE_VERSION = "P17-01"

# =================================================================================================================
# 1 · la bandera, apagada por omision
# =================================================================================================================
#: La bandera de PROCESO de esta capa. Ausente o cualquier otro valor = apagada.
FLAG = "MRS_GI_ACID_LACTATE"
MODE_OFF = "off"
#: Produce el gas y el lactato separados y los deja leer, sin escribir nada en ningun estado.
MODE_READ = "read"
#: Ademas, escribe el minuto en la region del laboratorio comun (`laboratory_site`), que nadie lee.
MODE_PUBLISH = "publish"
MODES = (MODE_OFF, MODE_READ, MODE_PUBLISH)

#: Los dos casos que esta capa admite, por su nombre. Son los de la autoridad viva de desarrollo y los unicos que el
#: candidato acido-base del nucleo cubre. Un caso fuera de esta tupla se rehusa por su nombre.
CASES = ("gi_bleed_57m", "gi_bleed_72f")
FAMILY = "gi_bleed"

#: Las negativas, cada una con su nombre. Ninguna se completa con un valor y cada una basta por si sola.
NOT_ENABLED = "THE_GI_ACID_LACTATE_ACTIVATION_IS_NOT_ENABLED_IN_THIS_PROCESS"
CASE_NOT_ADMITTED = "THIS_CASE_IS_NOT_ONE_OF_THE_TWO_THE_ACTIVATION_ADMITS"
ARRIVAL_IS_NOT_THE_PATIENTS = "THE_PUBLISHED_ARRIVAL_GAS_IS_NOT_THE_ONE_THE_CASE_DECLARES"
CORE_REFUSED = "THE_CORE_REFUSED_TO_PRODUCE_THE_QUANTITY_FOR_THIS_MINUTE"
REFUSALS = (NOT_ENABLED, CASE_NOT_ADMITTED, ARRIVAL_IS_NOT_THE_PATIENTS, CORE_REFUSED)


class ActivationRefused(Exception):
    """Una activacion que esta capa no admite. Falla cerrado y dice por que, con el nombre de la negativa."""


def mode(environ: Mapping[str, str] | None = None) -> str:
    """El modo que este proceso declara. Cualquier cosa que no sea un modo conocido es `off`."""
    asked = str((environ if environ is not None else os.environ).get(FLAG, "") or "").strip().lower()
    return asked if asked in MODES else MODE_OFF


def enabled(environ: Mapping[str, str] | None = None) -> bool:
    return mode(environ) != MODE_OFF


# =================================================================================================================
# 2 · la configuracion activada: leida, nunca elegida
# =================================================================================================================
def configuration(case_id: str) -> dict:
    """El adaptador de desarrollo que declara la via, su perfil y sus anclas, con la procedencia de cada valor.

    Rehusa un caso que no es uno de los dos. No lee la bandera: construir la configuracion es legitimo siempre, y lo
    que la bandera decide es si se produce y si se escribe.
    """
    if str(case_id) not in CASES:
        raise ActivationRefused(f"{CASE_NOT_ADMITTED}: {case_id!r} (admitidos: {list(CASES)})")
    import runtime_shadow_families as fam
    adapter = fam.with_acid_base(fam.REGISTERED_ADAPTERS[FAMILY])
    profile = adapter.profile(fam.COMMITTED)
    anchors = adapter.anchors(str(case_id), fam.COMMITTED)
    return {"adapter": adapter, "profile": profile, "anchors": anchors,
            "witness": fam.acid_base_candidate()["witness"],
            "declared": dict(zip(fam.ACID_BASE_DECLARED,
                                 (getattr(profile, name) for name in fam.ACID_BASE_DECLARED))),
            "read_from": ("clinical_core.acid_base.VALIDATION_CANDIDATE y .EFFICIENCY para las cuatro cantidades "
                          "del perfil; clinical_core.acid_base.authored_gas y la frecuencia intrinseca del "
                          "candidato para las anclas. Ninguna se escribe aqui."),
            "registered_adapter_untouched": not getattr(fam.REGISTERED_ADAPTERS[FAMILY], "acid_base_declared", False)}


# =================================================================================================================
# 3 · el minuto: las diez del gas, las siete de la cascada y las dos del laboratorio
# =================================================================================================================
#: Los dos campos del destino que esta capa puede llenar para esta familia, y de donde sale cada uno. El tercero que
#: `laboratory_site` declara --`hemoglobin_g_dl`-- no es de esta linea: lo decide `GI-D1` y `GI-D2`.
LABORATORY_FIELDS: Mapping[str, str] = MappingProxyType({
    "lactate_mmol_l": "clinical_core.derived.derive(...).lactate",
    "paco2_mm_hg": "clinical_core.derived.respiration(...).paco2",
})


def minute(state: Any, anchors: Any, profile: Any, *, environ: Mapping[str, str] | None = None) -> dict:
    """Un minuto entero: el gas del nucleo, la cascada de la Enmienda 8 y los dos valores del laboratorio.

    Falla cerrado con la bandera apagada: esta capa no produce nada en un proceso que no la declara.
    """
    if not enabled(environ):
        raise ActivationRefused(f"{NOT_ENABLED}: {FLAG}={mode(environ)!r}")
    from clinical_core import derived as dv
    from clinical_core import oxygen_cascade as x8
    import runtime_respiratory_view as view
    try:
        respiration = dv.respiration(state, anchors, profile)
    except Exception as error:                                             # noqa: BLE001 - el tipo es el dato
        raise ActivationRefused(f"{CORE_REFUSED}: {type(error).__name__}: {error}") from error
    published = view.respiratory_view(respiration)
    derived = dv.derive(state, anchors, profile)
    cascade = x8.read(state, anchors, profile, derived=derived)
    return {"minute": int(state.minute), "respiration": published, "cascade": cascade.to_dict(),
            "laboratory": {"lactate_mmol_l": derived.lactate, "paco2_mm_hg": respiration.paco2},
            "lactate_terms": {"baseline": dv.lactate_baseline(anchors),
                              "arrival_excess": float(anchors.arrival_lactate_excess),
                              "excess_now": cascade.lactate_excess,
                              "production": cascade.lactate_production,
                              "clearance": cascade.lactate_clearance,
                              "clearance_rule": profile.lactate_clearance_adequacy_rule}}


def arrival_gate(case_id: str, *, environ: Mapping[str, str] | None = None) -> dict:
    """La compuerta de fidelidad del arribo, corrida sobre el minuto 0. **Falla cerrado**, no avisa y sigue.

    Es la barrera que impide «sustituir en silencio un valor del nucleo por el del motor heredado»: si la PaCO2 que
    el nucleo publica al minuto 0 no es la que el caso declara, esta capa no publica nada para ese caso.
    """
    import runtime_respiratory_view as view
    from clinical_core import acid_base, derived as dv
    configured = configuration(case_id)
    anchors, profile = configured["anchors"], configured["profile"]
    published = view.respiratory_view(dv.respiration(dv.arrival_state(anchors, profile), anchors, profile))
    declared = float(acid_base.authored_gas(str(case_id))["paco2"])
    try:
        verdict = view.acid_base_publication(published, declared_paco2=declared, minute=0,
                                             engine="clinical_core.derived.respiration")
    except view.AcidBasePublicationRefused as error:
        raise ActivationRefused(f"{ARRIVAL_IS_NOT_THE_PATIENTS}: {error}") from error
    return {"case": str(case_id), "declared_paco2": declared, "published_paco2": published["paco2"],
            "fidelity": verdict, "enabled": enabled(environ)}


def publish(state: Any, anchors: Any, profile: Any, legacy_state: Any, *,
            case_id: str, environ: Mapping[str, str] | None = None) -> dict:
    """Escribe el minuto en la region del laboratorio comun. Solo en el modo `publish`; devuelve un estado nuevo.

    No muta el estado heredado: `laboratory_site.write` devuelve una copia, y `laboratory_site.without_the_site`
    la revierte en una sola operacion. Escribir aqui **no concede autoridad**: la propia region lleva dentro
    `is_the_patients_value = False` y la lista de por que.
    """
    if mode(environ) != MODE_PUBLISH:
        raise ActivationRefused(f"{NOT_ENABLED}: {FLAG}={mode(environ)!r} (se necesita {MODE_PUBLISH!r})")
    import laboratory_site
    arrival_gate(case_id, environ=environ)
    read = minute(state, anchors, profile, environ=environ)
    values = {name: value for name, value in read["laboratory"].items() if value is not None}
    return laboratory_site.write(legacy_state, values, provenance={
        "engine": "clinical_core (PHASE2_AMENDMENT_8) a traves de la activacion experimental de GI",
        "minute": int(state.minute), "case": str(case_id), "family": FAMILY,
        "activation": MODULE_VERSION, "witness": configuration(case_id)["witness"],
        "faculty_decision": "GI-D3 y GI-D4 siguen ABIERTAS: este valor no es una decision docente",
    })


# =================================================================================================================
# 4 · las seis pruebas de sustitucion del punto 31, con su estado medido
# =================================================================================================================
SATISFIED = "SATISFIED"
NOT_SATISFIED = "NOT_SATISFIED"
#: La cifra publicada del centinela que sostiene la cuarta prueba. No se mide aqui: se CITA, con su sitio, porque
#: volver a correr el centinela cuesta diecinueve minutos y su resultado ya esta publicado y fechado.
SENTINEL_EVIDENCE = ("docs/PHASE16_ENGINE_ATTRIBUTION.md §4.1, filas 21 a 24: el centinela de "
                     "`family_state['lactate']` lleva el numero que el residente lee de 4,4 a 99,9 mmol/L, y el del "
                     "dato de llegada de la investigacion lleva el pH de 7,33 a 6,5 y la PaCO2 de 38 a 199. Los "
                     "tres campos del gas y los dos del laboratorio los gobierna el motor heredado: 3 de 24 "
                     "observables los gobierna el nucleo")


def substitution_proofs() -> dict:
    """Las seis pruebas que el punto 31 exige para contar un dominio como transferido, con su estado y su razon.

    Tres estan satisfechas y tres no. Decirlo asi es el punto: «no cuentes como sustitucion una mera etiqueta de
    procedencia, una coincidencia numerica o una sobrescritura».
    """
    return {
        "el nucleo lo produce": {
            "state": SATISFIED,
            "why": ("`clinical_core.derived.respiration` devuelve las diez cantidades y `oxygen_cascade.read` los "
                    "siete eslabones; con la via declarada se leen en los dos casos (`cobertura_del_gas`: LEIDO), y "
                    "sin ella el nucleo las rehusa con `CoreInvariantError`")},
        "sus entradas son las correctas": {
            "state": SATISFIED,
            "why": ("el gas de llegada y la frecuencia intrinseca salen del propio caso y no de una referencia "
                    "universal; la compuerta de fidelidad del arribo lo comprueba al milimetro y falla cerrado")},
        "sus lectores usan ese valor": {
            "state": NOT_SATISFIED,
            "why": ("ningun lector de la aplicacion lee `laboratory_site`, y esta capa no cablea ninguno porque "
                    "hacerlo cambiaria lo que ve el residente, que no esta autorizado fuera de la excepcion de "
                    "presion")},
        "el heredado dejo de gobernarlo": {
            "state": NOT_SATISFIED,
            "why": (f"`family_engine::_diagnostic` recalcula el lactato y copia el gas a pedido. {SENTINEL_EVIDENCE}")},
        "las consecuencias dependientes son coherentes": {
            "state": SATISFIED,
            "why": ("las once identidades de la Enmienda 8 dan 0 problemas sobre todos los estados de las doce "
                    "corridas medidas, y la reproduccion fuera del nucleo de las dos cineticas tiene error maximo "
                    "0,0 exacto contra el nucleo")},
        "el sistema falla explicitamente si el nucleo no puede producirlo": {
            "state": NOT_SATISFIED,
            "why": ("esta capa falla cerrado (`CORE_REFUSED`, `ARRIVAL_IS_NOT_THE_PATIENTS`), pero el ENCUENTRO no: "
                    "con la capa apagada el laboratorio heredado sigue devolviendo su numero y nadie nota que el "
                    "nucleo no produjo nada. El fallo explicito del sistema exige un lector, que es la tercera "
                    "prueba")},
    }


def is_a_substitution() -> bool:
    """Siempre `False`, y por los motivos de arriba. Se pregunta asi para que nadie tenga que inferirlo."""
    return all(item["state"] == SATISFIED for item in substitution_proofs().values())


def what_is_integrated() -> dict:
    """Lo que esta capa consigue, con las palabras que el mandato usa para distinguir los grados."""
    return {
        "implementado": "la via acido-base y la cascada de la Enmienda 8 corren sobre los dos casos de la familia",
        "verificado": ("las identidades de la Enmienda 8 (0 problemas), la fidelidad del arribo (exacta en los dos "
                       "casos) y la reproduccion fuera del nucleo (error 0,0) se miden, no se afirman"),
        "certificado": "el nucleo activo es PHASE2_AMENDMENT_8, CERTIFIED; esta capa no cambia el linaje",
        "integrado": ("NO. El mecanismo esta construido y conectado al destino, y el destino no tiene lector: tres "
                      "de las seis pruebas del punto 31 no se satisfacen"),
        "validado_clinicamente": "NO, y esta medicion encontro dos conductas que una revision humana tendria que ver",
        "validado_educativamente": "NO: ninguna persona docente ha revisado ninguna trayectoria de esta etapa",
    }


def what_this_layer_does_not_do() -> tuple:
    return ("no decide `GI-D3` ni `GI-D4`: el adaptador registrado no se toca y sigue rehusando el gas",
            "no elige ninguna magnitud: las cuatro del perfil y las dos del arribo se leen de sus sitios",
            "no concede autoridad: `laboratory_site.authority_problems()` sigue sin estar vacia",
            "no cambia lo que ve el residente: nada que no sea codigo de prueba importa este paquete",
            "no adopta la regla de aclaramiento de la Enmienda 8, que sigue UNSET y sin lector en el nucleo",
            "no toca `clinical_core/`, el lector, `family_engine.py`, las concesiones ni ningun registro sellado")
