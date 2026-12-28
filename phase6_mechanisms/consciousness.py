"""Candidatos ejecutables: la depresión farmacológica y el déficit de sustrato, reversibles y sin contar dos veces.

Punto 2 del mandato del 2026-12-28. Implementa dos canales que hoy no alteran la consciencia y los distingue de la
lesión estructural, **reutilizando las primitivas del núcleo** en vez de inventar física nueva.

QUÉ ENCONTRÓ LA LECTURA DEL NÚCLEO, Y POR QUÉ CAMBIA EL DISEÑO
--------------------------------------------------------------
El núcleo **ya declara** las dos piezas, cada una en un estado distinto:

* **sustrato**: `hypoglycaemia` es una de sus **seis señales agudas** (`glucose`, lado bajo), con su tubería
  completa. Lo único que le falta es el **mapeo**, `UNSET` en el perfil comprometido. No hay que crear un canal: hay
  que **declararlo**, que es un valor de perfil y no una edición del núcleo;
* **fármaco**: `pharmacologic_cns_depression` está en `FUTURE_MODIFIERS`, es decir **declarado y no implementado**.
  Ése sí necesita escritor, y se escribe **aquí**, igual que `runtime_tone_support` escribió el de la norepinefrina
  sin tocar `clinical_core/`.

LA DOBLE CONTABILIZACIÓN, Y DÓNDE EL NÚCLEO YA LA RESUELVE
----------------------------------------------------------
El núcleo compone sus señales con el **máximo**, y lo justifica: «never a sum: correlated insults of one shock
(hypotension, delivery deficit, acidemia) are not independent additive injuries». Esa justificación es correcta **para
los insultos de un mismo shock** y se conserva intacta.

Pero el fármaco y el sustrato **no son insultos del shock**: un opioide deprime a un paciente con la presión perfecta,
y una hipoglucemia ocurre con la entrega intacta. Bajo un máximo puro, un paciente opioide **y** en shock mostraría
sólo el mayor de los dos, nunca la combinación — que es el defecto espejo de contar dos veces.

El candidato, por tanto:

1. conserva el **máximo** dentro del grupo correlacionado del shock, exactamente como está;
2. compone los insultos **independientes** entre sí y con ese grupo por `1 − (1−a)(1−b)`, que es la composición de
   causas independientes: **nunca pasa de 1**, se reduce al otro cuando uno vale 0 y **nunca suma dos veces el mismo
   déficit**, porque cada sumando lee una cantidad distinta — presión y entrega el grupo del shock, concentración del
   fármaco el farmacológico, glucosa el de sustrato. Que son disjuntos no se declara: se comprueba;
3. deja la **lesión estructural** donde está, en `N`, estática y **fuera** de toda composición reversible: es la única
   de las cinco cuyo estatismo es correcto.

LA REVERSIBILIDAD VIENE DE LA PRIMITIVA, NO DE UNA REGLA NUEVA
---------------------------------------------------------------
Los dos canales relajan con `encephalopathy.burden_after`, la **misma** primitiva de primer orden que ya usan la carga
sistémica y la del colapso. Por eso revertir no es un caso especial: al retirar la causa la señal baja y la carga la
sigue con su constante de aclaramiento. La naloxona no «cura» nada; **deja de haber opioide**, y el resto lo hace la
primitiva ya certificada.
"""
from __future__ import annotations

import dataclasses

#: Los interruptores. Apagados, los dos canales valen 0 y la lectura es la de hoy.
SWITCH_PHARMACOLOGICAL = "consciousness_pharmacological"
SWITCH_SUBSTRATE = "consciousness_substrate"

#: Qué es cada fuente para la composición: el grupo correlacionado del shock, o una causa independiente.
CORRELATED_WITH_THE_SHOCK = ("cerebral_hypoperfusion", "oxygen_deficit", "hypoxaemia", "acidemia", "hypercapnia")
INDEPENDENT_OF_THE_SHOCK = ("hypoglycaemia", "pharmacologic_cns_depression")

#: Lo que cada canal lee. Disjunto por construcción, y comprobado por prueba: ahí está el no contar dos veces.
READS = {
    "shock_group": ("map", "deficit_fraction", "spo2", "ph", "paco2"),
    "hypoglycaemia": ("glucose",),
    "pharmacologic_cns_depression": ("opioid_effect",),
}

#: El mapeo de sustrato, **provisional**, con tres testigos. El par es (normal, severo) en mg/dL: por encima del
#: primero no hay señal, en el segundo es completa. Ninguno elegido.
SUBSTRATE_WITNESSES = {"LOW": (70.0, 40.0), "CENTER_REFERENCE": (60.0, 30.0), "HIGH": (50.0, 20.0)}

#: El mapeo farmacológico, **provisional**, con tres testigos. El par es (sin efecto, efecto pleno) en la escala
#: relativa de efecto del opioide que la propia familia ya lleva. Ninguno elegido.
PHARMACOLOGICAL_WITNESSES = {"LOW": (0.40, 1.00), "CENTER_REFERENCE": (0.25, 0.85), "HIGH": (0.10, 0.70)}

DEFAULT_WITNESS = "CENTER_REFERENCE"

PROVENANCE = {
    "substrate_mapping": "PROVISIONAL_COMMON_MAPPING_NOT_CHOSEN",
    "pharmacological_mapping": "PROVISIONAL_COMMON_MAPPING_NOT_CHOSEN",
    "relaxation": "THE_CERTIFIED_CORE_PRIMITIVE_burden_after_UNCHANGED",
    "structural_injury": "STAYS_IN_N_STATIC_AND_OUTSIDE_EVERY_REVERSIBLE_COMPOSITION",
}


def independent_composition(*burdens: float) -> float:
    """`1 − Π(1−b)`: causas independientes, acotada en [0, 1].

    Nunca pasa de 1, se reduce a la otra cuando una vale 0 y **no suma** dos veces: si las dos cargas vinieran de la
    misma cantidad, esto las contaría dos veces, y por eso `READS` es disjunto y hay una prueba que lo comprueba.
    """
    resto = 1.0
    for b in burdens:
        resto *= (1.0 - max(0.0, min(1.0, float(b))))
    return 1.0 - resto


def substrate_signal(glucose_mg_dl: float, witness: str = DEFAULT_WITNESS) -> float:
    """La señal de sustrato, con la **misma** rampa del núcleo y el mapeo del testigo."""
    from clinical_core.encephalopathy import LOW, SignalMapping, ramp
    if witness not in SUBSTRATE_WITNESSES:
        raise ValueError(f"testigo desconocido: {witness!r}")
    normal, severe = SUBSTRATE_WITNESSES[witness]
    return ramp(float(glucose_mg_dl), SignalMapping(normal, severe), LOW)


def pharmacological_signal(opioid_effect: float, witness: str = DEFAULT_WITNESS) -> float:
    """La señal farmacológica, con la misma rampa y el mapeo del testigo. `0` sin fármaco, y por eso revierte."""
    from clinical_core.encephalopathy import HIGH, SignalMapping, ramp
    if witness not in PHARMACOLOGICAL_WITNESSES:
        raise ValueError(f"testigo desconocido: {witness!r}")
    normal, severe = PHARMACOLOGICAL_WITNESSES[witness]
    return ramp(float(opioid_effect), SignalMapping(normal, severe), HIGH)


@dataclasses.dataclass(frozen=True)
class ChannelCourse:
    """La serie de una carga reversible: su señal minuto a minuto y la carga que la sigue."""

    name: str
    witness: str
    signal: tuple
    burden: tuple

    @property
    def peak(self) -> float:
        return max(self.burden) if self.burden else 0.0

    @property
    def reverts(self) -> bool:
        """Revierte si, tras su pico, la carga vuelve por debajo de la décima parte de ese pico."""
        if not self.burden or self.peak <= 0.0:
            return False
        i = self.burden.index(self.peak)
        return any(b <= self.peak * 0.1 for b in self.burden[i:])


def channel_course(name: str, signals, rise_tau: float, clear_tau: float, witness: str = DEFAULT_WITNESS,
                   dt: float = 1.0) -> ChannelCourse:
    """Relaja una carga tras una serie de señales con la primitiva del núcleo. Sin física nueva."""
    from clinical_core.encephalopathy import EncephalopathyProfile, burden_after
    perfil = EncephalopathyProfile(burden_rise_tau=rise_tau, burden_clear_tau=clear_tau)
    carga, serie = 0.0, []
    for s in signals:
        carga = burden_after(carga, float(s), dt, perfil)
        serie.append(carga)
    return ChannelCourse(name, witness, tuple(float(s) for s in signals), tuple(serie))


def with_substrate_mapping(enceph_profile, witness: str = DEFAULT_WITNESS, enabled: bool = False):
    """El perfil de encefalopatía con el mapeo de sustrato **declarado**. Apagado devuelve el mismo objeto.

    No crea un canal: declara el mapeo de una señal que el núcleo ya tiene y deja `UNSET`.
    """
    if not enabled:
        return enceph_profile
    from clinical_core.encephalopathy import SignalMapping
    normal, severe = SUBSTRATE_WITNESSES[witness]
    mapeos = dict(enceph_profile.mappings)
    mapeos["hypoglycaemia"] = SignalMapping(normal, severe)
    return dataclasses.replace(enceph_profile, mappings=tuple(sorted(mapeos.items())))


def composite(shock_group_burden: float, substrate_burden: float = 0.0, pharmacological_burden: float = 0.0,
              structural: float = 0.0) -> dict:
    """La lectura compuesta candidata: el grupo del shock tal cual, las dos causas independientes compuestas, y la
    lesión estructural **aparte**, nunca dentro de lo reversible.

    Devuelve las piezas por separado además del total, para que una lectura pueda decir **de qué** está hecha una
    alteración de consciencia: es la diferencia entre «obnubilado» y «obnubilado por el opioide».
    """
    reversible = independent_composition(shock_group_burden, substrate_burden, pharmacological_burden)
    return {
        "shock_group": float(shock_group_burden),
        "substrate": float(substrate_burden),
        "pharmacological": float(pharmacological_burden),
        "reversible_total": reversible,
        "structural": float(structural),
        "impairment": max(reversible, float(structural)),
        "dominant": max((("shock_group", shock_group_burden), ("substrate", substrate_burden),
                         ("pharmacological", pharmacological_burden), ("structural", structural)),
                        key=lambda kv: kv[1])[0],
    }
