"""FD-P9-03: el CABLEADO COMPLETO de la transferencia del relleno capilar, construido y verificado sin activarlo.

El mandato del 2026-12-29 (punto 3) dice literalmente «**no esperes a esa activación para construir y verificar el
cableado completo**». Esto es el cableado. Son tres piezas y cada una resuelve una frase del mandato:

1. **La fuente coherente** (`displayed`, `coherent_labels`, `coherent_write`): «garantizar que número, etiquetas,
   tendencias y registros provengan de una fuente coherente». Un solo valor alimenta el número y sus dos palabras, las
   palabras se derivan del número **que la pantalla muestra** —de modo que la re-derivación no hereda el defecto de
   redondeo de `TD-648`— y la derivación heredada se reproduce **entera**, incluida la banda de histéresis de 0,75 s
   que la etapa anterior no había copiado.

2. **El aislamiento de la compuerta del estado mental** (`gate_restoration`, `isolated_write`): «aislar la dependencia
   indirecta entre relleno capilar y consciencia antes de transferir autoridad. Una transferencia no debe conceder
   autoridad sobre otro dominio de manera implícita». El aislamiento **no corta** el acoplamiento: lo restaura. La
   escritura deja el estado de la compuerta exactamente en el que la trayectoria heredada le habría dejado, y el único
   valor que la restauración puede poner es ése: no elige, restaura. La relación fisiológica perfusión↔consciencia
   sigue existiendo y es explícita, pero donde la fisiología la pone —aguas arriba, en el gasto del núcleo común— y no
   como un disparo desde un campo de pantalla escrito por otro dominio.

3. **La compuerta de escritura completa** (`write_problems`, `may_write`): los seis motivos que la etapa anterior ya
   publica (`perfusion_view.write_problems`), **más** los cuatro que este dominio necesita y que la presión no tuvo.
   La etapa anterior no se modifica: se compone. Cada motivo basta por sí solo y `may_write()` es hoy **siempre**
   `False`.

QUÉ NO HACE. No activa la concesión, no escribe en ningún estado vivo de ningún encuentro —`coherent_write` y
`isolated_write` construyen y devuelven estados, nunca mutan el que reciben—, no toca `clinical_core/`, el lector,
`family_engine.py` ni ningún registro sellado, no elige ningún parámetro y no cambia lo que ve el residente. Ningún
módulo de la aplicación lo importa.
"""
from __future__ import annotations

from copy import deepcopy
from types import MappingProxyType
from typing import Any, Mapping, Sequence

from . import grant as _grant

MODULE_VERSION = "P9-03"

#: Cuántos decimales muestra la pantalla del relleno. Se lee del propio motor heredado, que escribe `round(crt, 1)`.
DISPLAYED_DECIMALS = 1
#: La banda de histéresis del motor heredado: mientras el relleno no se separe 0,75 s del que el caso declaró en el
#: arribo, la palabra de perfusión es la que el CASO escribió y la de extremidades no se recalcula.
#: PROCEDENCIA DECLARADA: viene de `family_engine._surface`, igual que los cortes de las dos escaleras y el recorte
#: [2, 8] que `perfusion_view` ya copió. No es una magnitud del núcleo común, no se eligió aquí y no está validada
#: clínicamente: se reproduce para poder volver a derivar las etiquetas del MISMO número.
HYSTERESIS_S = 0.75
HYSTERESIS_PROVENANCE = (
    "La banda de 0,75 s viene de `family_engine._surface` (`if abs(crt - baseline_crt) < .75`), el motor heredado. No "
    "es una magnitud del núcleo común, no se eligió en esta etapa y no está validada clínicamente. Se reproduce "
    "porque sin ella la re-derivación no da la palabra que el motor escribe cerca del arribo, y entonces el número "
    "del núcleo acabaría al lado de una palabra del heredado.")

# -- los campos que la compuerta del estado mental lee y escribe ---------------------------------------------------
#: Los tres campos del observable que `family_engine._perfusion_is_recovered` lee.
GATE_INPUTS = ("sbp", "spo2", "crt")
#: Los dos campos del estado de familia que la compuerta escribe, y que el aislamiento restaura.
GATE_STATE_FIELDS = ("perfusion_recovered_min", "mental_recovered")

# -- los motivos nuevos, los que la presión no tuvo ----------------------------------------------------------------
#: La escritura deja el número del núcleo al lado de una palabra que no sale de ese número **mostrado**.
LABELS_NOT_COHERENT = "derived_labels_not_rederived_from_the_displayed_value"
#: La escritura mueve el estado de la compuerta del estado mental, que es de otro dominio.
GATE_NOT_ISOLATED = "the_write_moved_the_mental_status_gate_of_another_domain"
#: La escritura deja las dos derivaciones ocultas del relleno (`tissue_perfusion`, `oxygen_delivery`) hablando del
#: número anterior. `family_engine._surface` las deriva del MISMO relleno, así que son el mismo tejido.
HIDDEN_NOT_REDERIVED = "hidden_perfusion_derivations_not_rederived_from_the_written_value"
#: Ninguna concesión registrada autoriza este dominio: la de la Fase 9 está preparada y no activa.
GRANT_NOT_ACTIVE = "no_registered_grant_is_active_for_the_perfusion_domain"
#: Los motivos de ESTA capa, por encima de los seis que la etapa anterior ya publica.
ADDED_BLOCKERS = (GRANT_NOT_ACTIVE, LABELS_NOT_COHERENT, GATE_NOT_ISOLATED, HIDDEN_NOT_REDERIVED)

#: Las dos derivaciones ocultas que `_surface` saca del mismo relleno, con su fórmula copiada verbatim de él.
HIDDEN_DERIVATIONS = ("tissue_perfusion", "oxygen_delivery")


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    return None if number != number or number in (float("inf"), float("-inf")) else number


def _mapping(value: Any, key: str | None = None) -> dict:
    """Un mapa plano de lo que se reciba, nunca una excepción. Lo que no es un mapa es un mapa vacío."""
    try:
        data = dict(value) if isinstance(value, Mapping) else {}
    except Exception:
        return {}
    if key is None:
        return data
    inner = data.get(key)
    return dict(inner) if isinstance(inner, Mapping) else {}


def displayed(value: Any) -> float | None:
    """El número que la pantalla muestra: el valor redondeado a un decimal, como `family_engine._surface` lo escribe.

    Es la pieza que impide heredar el defecto de `TD-648`: el motor heredado deriva la palabra del número **sin
    redondear** y muestra el redondeado, de modo que con 5,49 s escribe «5.5 s» junto a una palabra que corresponde a
    5,49. Aquí la palabra se deriva de este número, el mismo que se ve.
    """
    number = _number(value)
    return None if number is None else round(number, DISPLAYED_DECIMALS)


def ladder_labels(value: Any) -> dict | None:
    """Las dos etiquetas por las escaleras solas, sin la banda. Es lo que `perfusion_view.labels_for` ya hace."""
    from . import labels_for
    return labels_for(value)


def coherent_labels(value: Any, arrival: Mapping | None = None) -> dict | None:
    """Las dos etiquetas que el motor heredado escribiría para este número **mostrado**, con su banda de histéresis.

    `arrival` es lo que el caso declaró (`family_state["baseline"]`): el relleno, la palabra de perfusión y la de
    extremidades. Sin él no se puede reproducir la banda, y entonces esta función devuelve las escaleras solas y lo
    dice con el nombre de la clave `band_applied`.
    """
    number = displayed(value)
    if number is None:
        return None
    ladder = dict(ladder_labels(number) or {})
    data = dict(arrival or {})
    anchor = _number(data.get("crt"))
    if anchor is None:
        return {**ladder, "band_applied": False}
    if abs(number - anchor) < HYSTERESIS_S:
        return {"peripheral_perfusion": str(data.get("peripheral_perfusion") or ladder["peripheral_perfusion"]),
                "extremities": str(data.get("extremities") or "Warm"), "band_applied": True}
    return {**ladder, "band_applied": True}


def hidden_derivations(value: Any, *, spo2: Any = None, hemoglobin: Any = None) -> dict:
    """Las dos derivaciones ocultas del relleno, con las fórmulas copiadas verbatim de `family_engine._surface`.

    PROCEDENCIA DECLARADA: `tissue_perfusion = clamp(1 - (crt - 2) / 8, .05, 1)` y
    `oxygen_delivery = clamp((1 - (crt - 2) / 8) * spo2 / 100 * hb / 12, .02, 1.2)` son del motor heredado. Se copian
    por la misma razón que las escaleras: para poder volver a derivarlas del MISMO número.
    """
    number = _number(value)
    out: dict = {}
    if number is None:
        return out
    share = min(1.0, max(0.05, 1.0 - (number - 2.0) / 8.0))
    out["tissue_perfusion"] = share
    saturation, haemoglobin = _number(spo2), _number(hemoglobin)
    if saturation is not None and haemoglobin is not None:
        raw = (1.0 - (number - 2.0) / 8.0) * saturation / 100.0 * haemoglobin / 12.0
        out["oxygen_delivery"] = min(1.2, max(0.02, raw))
    return out


# == el aislamiento: restaurar la compuerta, no cortarla =======================================================
def gate_verdict(observable: Mapping | None, *, refill: Any = None) -> bool:
    """El veredicto de la compuerta del motor heredado, llamando a la función sellada y sin reescribir su regla."""
    import family_engine
    data = dict(observable or {})
    if refill is not None:
        data = {**data, "crt": refill}
    return bool(family_engine._perfusion_is_recovered({"observable": data}))


def gate_restoration(before: Mapping | None, *, legacy_refill: Any = None) -> dict:
    """El estado de la compuerta que la trayectoria HEREDADA habría dejado: lo único que el aislamiento puede poner.

    No es una elección: es el valor que el estado ya tenía, o el que la aritmética del propio motor —leída de
    `family_engine.MENTAL_RECOVERY`— daría para el relleno heredado de ese minuto. Que sólo pueda restaurar es la
    propiedad estructural que hace que escribir el relleno **no** conceda autoridad sobre la consciencia:
    ``restoration_can_only_restore`` lo comprueba sobre cualquier par de estados.
    """
    import family_engine
    family_state = _mapping(before, "family_state")
    return {name: deepcopy(family_state.get(name)) for name in GATE_STATE_FIELDS} | {
        "legacy_refill": legacy_refill if legacy_refill is not None else _mapping(before, "observable").get("crt"),
        "delay_min": int(dict(family_engine.MENTAL_RECOVERY).get("delay_min")),
        "kind": _grant.ISOLATION_KIND,
    }


def restoration_can_only_restore(before: Mapping | None, after: Mapping | None) -> bool:
    """Que el estado de la compuerta tras la escritura es **exactamente** el que tenía antes de ella.

    Es la definición operativa del aislamiento, y se comprueba sobre los estados, no sobre una promesa: si un solo
    campo de la compuerta difiere, la escritura eligió algo sobre otro dominio y el aislamiento no se cumplió.
    """
    first, second = _mapping(before, "family_state"), _mapping(after, "family_state")
    return all(first.get(name) == second.get(name) for name in GATE_STATE_FIELDS)


def gate_consequence(before: Mapping | None, *, written: Any) -> dict:
    """Qué le pasaría a la compuerta si la escritura NO se aislara. Es la medición, no la defensa."""
    observable = _mapping(before, "observable")
    legacy = gate_verdict(observable)
    common = gate_verdict(observable, refill=written)
    return {"legacy_says_recovered": legacy, "common_says_recovered": common,
            "the_verdict_changes": legacy != common,
            "the_field_that_moves_it": "observable['crt']",
            "the_domain_it_belongs_to": "mental_status, which this grant excludes expressly"}


# == la escritura: construir el estado que dejaría, sin tocar el que recibe =====================================
def coherent_write(before: Any, *, value: Any, arrival: Mapping | None = None,
                   spo2: Any = None, hemoglobin: Any = None) -> dict:
    """El estado que una escritura coherente dejaría: el número mostrado y **todo** lo que sale de ese mismo número.

    ``before`` puede ser un estado de encuentro o un mapa plano del observable (una fila de una trayectoria): las dos
    formas se aceptan porque las mediciones trabajan con filas y la autoridad trabajaría con estados. No muta nada:
    devuelve un estado nuevo.
    """
    source = _mapping(before)
    observable = _mapping(source, "observable") or source
    number = displayed(value)
    labels = coherent_labels(value, arrival) or {}
    written = {name: labels[name] for name in _grant.DERIVED_LABELS if name in labels}
    out = {**{key: deepcopy(item) for key, item in source.items() if key != "observable"},
           "observable": {**observable, "crt": number, **written}}
    hidden = _mapping(source, "hidden")
    saturation = spo2 if spo2 is not None else observable.get("spo2")
    if hidden or hemoglobin is not None:
        derived = hidden_derivations(number, spo2=saturation, hemoglobin=hemoglobin)
        if derived:
            out["hidden"] = {**hidden, **derived}
    return out


def isolated_write(before: Any, *, value: Any, arrival: Mapping | None = None,
                   spo2: Any = None, hemoglobin: Any = None) -> dict:
    """La escritura coherente **más** la restauración de la compuerta del estado mental.

    Es el cableado completo de una transferencia de este observable: el número, sus dos palabras, sus dos derivaciones
    ocultas, y el estado de la compuerta de otro dominio devuelto a donde estaba. Lo que la transferencia mueve es el
    relleno; lo que no mueve es la consciencia.
    """
    out = coherent_write(before, value=value, arrival=arrival, spo2=spo2, hemoglobin=hemoglobin)
    family_state = _mapping(before, "family_state")
    if family_state:
        out["family_state"] = {**(_mapping(out, "family_state") or family_state),
                               **{name: deepcopy(family_state.get(name)) for name in GATE_STATE_FIELDS}}
    return out


def moved_fields(before: Any, after: Any) -> tuple:
    """Qué claves del observable movió una escritura. Reutiliza la de la etapa anterior, que ya nunca lanza."""
    from . import moved_fields as moved
    return moved(before, after)


def write_problems(before: Any, after: Any, *, value: Any = None, arrival: Mapping | None = None,
                   environ: Mapping | None = None, assume_satisfied: Sequence[str] = ()) -> list:
    """Toda razón por la que esta escritura del valor común en el campo vivo NO puede ocurrir. **Hoy nunca vacía.**

    Son los seis motivos de `perfusion_view.write_problems` —que no se modifica— y los cuatro de esta capa. Cada uno
    basta por sí solo: quitar uno no abre la puerta, y eso se demuestra con un control positivo que quita los
    permanentes y comprueba que cada uno de los demás sigue negándose por su propio nombre.
    """
    from . import write_problems as earlier
    problems = list(earlier(before, after, value=value, environ=environ))
    ok, _why = _grant.permits(case_id=_grant.CASES[0], environment=_grant.ENVIRONMENTS[0], family=_grant.FAMILY,
                              domain=_grant.DOMAIN, snapshot_id=_grant.PERFUSION_SNAPSHOT_UNSET,
                              lineage={"version_id": _grant.LIVE_CORE_VERSION, "digest": _grant.LIVE_CORE_DIGEST},
                              assume_satisfied=assume_satisfied)
    if not ok:
        problems.append(f"{GRANT_NOT_ACTIVE}: {_grant.LIVE_GRANT_ID} lleva {_grant.LIVE_GRANT['status']}")
    observable = _mapping(after, "observable")
    written = value if value is not None else observable.get("crt")
    number = displayed(written)
    if number is not None:
        expected = coherent_labels(number, arrival) or {}
        shown = {name: observable.get(name) for name in _grant.DERIVED_LABELS}
        if observable.get("crt") is not None and _number(observable.get("crt")) != number:
            problems.append(f"{LABELS_NOT_COHERENT}: el campo lleva {observable.get('crt')!r} y el número mostrado "
                            f"sería {number}")
        elif any(shown[name] is not None and shown[name] != expected.get(name) for name in _grant.DERIVED_LABELS):
            problems.append(f"{LABELS_NOT_COHERENT}: {shown} frente a "
                            f"{ {name: expected.get(name) for name in _grant.DERIVED_LABELS} }")
    if not restoration_can_only_restore(before, after):
        first, second = _mapping(before, "family_state"), _mapping(after, "family_state")
        moved = sorted(name for name in GATE_STATE_FIELDS if first.get(name) != second.get(name))
        problems.append(f"{GATE_NOT_ISOLATED}: {moved}")
    hidden_before, hidden_after = _mapping(before, "hidden"), _mapping(after, "hidden")
    if number is not None and (hidden_before or hidden_after):
        expected_hidden = hidden_derivations(number, spo2=observable.get("spo2"),
                                             hemoglobin=None)
        stale = sorted(name for name, item in expected_hidden.items()
                       if hidden_after.get(name) is not None and abs(float(hidden_after[name]) - float(item)) > 1e-9)
        if stale:
            problems.append(f"{HIDDEN_NOT_REDERIVED}: {stale}")
    return problems


def may_write(before: Any, after: Any, *, value: Any = None, arrival: Mapping | None = None,
              environ: Mapping | None = None) -> bool:
    """Si esta escritura puede ocurrir. Hoy **siempre** `False`; `write_problems()` dice por qué."""
    return not write_problems(before, after, value=value, arrival=arrival, environ=environ)


# == lo que el cableado declara de sí mismo ====================================================================
#: Las piezas del cableado, cada una con la frase del mandato que resuelve y cómo se comprueba.
WIRING: Mapping[str, Mapping[str, str]] = MappingProxyType({
    "coherent_source": MappingProxyType({
        "mandate": "garantizar que número, etiquetas, tendencias y registros provengan de una fuente coherente",
        "how": "un solo valor alimenta el número, las dos palabras y las dos derivaciones ocultas, y las palabras se "
               "derivan del número MOSTRADO",
        "verified_by": "test_perfusion_grant.py::test_c1 a test_c6"}),
    "mental_gate_isolation": MappingProxyType({
        "mandate": "aislar la dependencia indirecta entre relleno capilar y consciencia antes de transferir autoridad",
        "how": "la escritura restaura el estado de la compuerta al que la trayectoria heredada le habría dejado, y la "
               "restauración sólo puede restaurar",
        "verified_by": "test_perfusion_grant.py::test_i1 a test_i4"}),
    "the_relation_is_kept": MappingProxyType({
        "mandate": "mantener una relación fisiológica explícita entre perfusión y consciencia",
        "how": "la relación vive aguas arriba, en el gasto relativo del núcleo común, del que descienden el relleno y "
               "la presión que la consciencia lee; no se borra, se le quita el disparo desde un campo de pantalla",
        "verified_by": "test_perfusion_grant.py::test_i5 y test_i6"}),
    "write_gate": MappingProxyType({
        "mandate": "que falle cerrado sin cada una de sus condiciones",
        "how": "los seis motivos de la etapa anterior más los cuatro de ésta, cada uno con su nombre",
        "verified_by": "test_perfusion_grant.py::test_w1 a test_w6, con el control positivo en test_w1"}),
})


def what_this_wiring_does_not_do() -> tuple:
    return ("no activa la concesión ni escribe en ningún estado vivo: construye estados y los devuelve",
            "no concede autoridad sobre la consciencia: restaura la compuerta y no la elige",
            "no borra la relación fisiológica perfusión↔consciencia: la deja donde la fisiología la pone",
            "no modifica `perfusion_view.write_problems`: la compone",
            "no edita `family_engine.py`, el lector, `clinical_core/` ni ningún registro sellado",
            "no elige ningún parámetro, y dice de dónde viene cada corte, cada banda y cada fórmula que copia")
