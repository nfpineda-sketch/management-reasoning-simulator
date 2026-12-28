"""Hemorragia: el déficit de volumen de llegada que el caso DECLARA, leído por el núcleo común.

**Por qué esta capa existe.** El núcleo tiene desde `P2F-1` la casilla del déficit de volumen de llegada
—`Anchors.reference_preload_fraction`, «dónde se sentaría el paciente euvolémico en la curva de precarga»— y su
propia documentación dice que **ningún mecanismo la lee todavía**. Al mismo tiempo, `TD-176` midió que los dos casos
de hemorragia digestiva **no declaran severidad de llegada**, de modo que la deuda compartida vale cero y los
mecanismos, que existen, se quedan sin entrada. La familia de trauma es la excepción medida: sus dos casos declaran
su déficit como una **fracción del volumen circulante**, con número, en el propio caso.

Así que esto no inventa fisiología: toma el número del caso y lo pone en la casilla que el núcleo ya tiene, para que
la curva de precarga del núcleo —la suya, no otra— produzca la trayectoria. Apagado por omisión.

**La única suposición, declarada y no escondida.** El déficit del caso está en mL de sangre perdida y la curva del
núcleo está en mL-equivalentes de precarga efectiva. `ML_EQ_PER_ML_LOST` es el cambio entre las dos unidades, vale 1
provisionalmente y **no está elegido**: `sensitivity()` mide qué cambia con 0,7 y con 1,3.

**Lo que esto NO hace.** No edita `clinical_core/`. No da autoridad a nadie. No calibra el núcleo para reproducir la
fórmula heredada —el mandato lo prohíbe expresamente—: la fórmula heredada es el **contraste**, no la referencia. No
elige ninguna magnitud. No toca el motor heredado, que sigue siendo la única autoridad en tiempo de ejecución.
"""
from __future__ import annotations

import dataclasses
import math

SWITCH = "haemorrhage_declared_deficit"

#: El cambio de unidades entre la sangre perdida y la precarga efectiva del núcleo. PROVISIONAL y no elegido.
ML_EQ_PER_ML_LOST = 1.0
SENSITIVITY_WITNESSES = (0.7, 1.0, 1.3)

#: De dónde sale cada número. Ninguno lo escribe esta capa.
PROVENANCE = {
    "arrival_deficit": "del propio caso: engine.trauma.arrival_deficit",
    "blood_volume_ml": "de trauma_hemorrhage.BLOOD_VOLUME_ML, el motor heredado",
    "bleed_ml_per_min": "de trauma_hemorrhage.BLEED_ML_PER_MIN, por fuente",
    "residual_after_control": "de trauma_hemorrhage.RESIDUAL_AFTER_CONTROL",
    "replacement": "de trauma_hemorrhage.BLOOD_REPLACEMENT_ML_PER_UNIT y CRYSTALLOID_REPLACEMENT_FRACTION",
    "preload_curve": "del núcleo: derived.preload_position / arrival_filling, sin tocarla",
    "ml_eq_per_ml_lost": "DE ESTA CAPA, provisional, no elegido",
}

DECLARED_SOURCE = "explicit_case"

def bleed_ml_per_min_max() -> float:
    """La pérdida por minuto más alta que el motor heredado declara, LEÍDA de él y no copiada.

    El minuto que cruza la frontera de arresto se registra entero, así que el pico puede pasarse del umbral por esta
    cantidad y por ninguna más. Se deriva del diccionario del motor para que no pueda desviarse de él.
    """
    return max(_legacy().BLEED_ML_PER_MIN.values())


def _legacy():
    import trauma_hemorrhage
    return trauma_hemorrhage


def declared_deficit_fraction(case) -> float | None:
    """La fracción que el caso declara, o `None`. Nunca un valor por omisión que el caso no haya escrito."""
    engine = (dict(case).get("engine") or {}) if case is not None else {}
    trauma = engine.get("trauma") or {}
    value = trauma.get("arrival_deficit")
    return None if value is None else float(value)


def declared_sources(case) -> dict:
    """Las fuentes que el caso declara, con su peso. Vacío si no declara ninguna."""
    engine = (dict(case).get("engine") or {}) if case is not None else {}
    return dict((engine.get("trauma") or {}).get("sources") or {})


def deficit_ml(fraction, ml_eq_per_ml_lost=ML_EQ_PER_ML_LOST) -> float:
    """El déficit en mL-equivalentes de precarga, desde la fracción del caso."""
    return float(fraction) * _legacy().BLOOD_VOLUME_ML * float(ml_eq_per_ml_lost)


def reference_preload_fraction(arrival_preload, fraction, profile, ml_eq_per_ml_lost=ML_EQ_PER_ML_LOST) -> float:
    """Dónde se sentaría el euvolémico, resolviendo la curva DEL NÚCLEO para el déficit que el caso declara.

    Es la inversa exacta de `derived.arrival_volume_deficit_ml`: si el núcleo calcula el déficit como
    `escala · (log1p(−llegada) − log1p(−referencia))`, aquí se despeja la referencia. Aritmética, no un modelo nuevo.
    """
    escala = profile.preload_curve_scale_ml
    faltante = deficit_ml(fraction, ml_eq_per_ml_lost)
    referencia = 1.0 - (1.0 - float(arrival_preload)) * math.exp(-faltante / escala)
    return min(referencia, 1.0 - 1e-9)                      # la curva nunca alcanza su meseta


def anchors_with_the_declared_deficit(anchors, case, profile, *, enabled=False,
                                      ml_eq_per_ml_lost=ML_EQ_PER_ML_LOST):
    """Las anclas con la casilla del déficit rellena desde el caso. Apagado devuelve EL MISMO objeto."""
    if not enabled:
        return anchors
    fraction = declared_deficit_fraction(case)
    if fraction is None:                                    # el caso no lo declara: no se inventa
        return anchors
    import clinical_core.derived as dv
    referencia = reference_preload_fraction(dv.arrival_preload(anchors, profile), fraction, profile,
                                            ml_eq_per_ml_lost)
    declared = dict(anchors.declared)
    declared["reference_preload_fraction"] = DECLARED_SOURCE
    return dataclasses.replace(anchors, reference_preload_fraction=referencia, declared=declared)


# -- la pérdida por minuto y lo que la repone, del motor heredado, nunca de aquí --------------------------------
def loss_ml_per_min(sources, controlled=(), txa_at=None, minute=0) -> float:
    """mL por minuto que las fuentes declaradas pierden, con el residual de cada control aplicado."""
    legacy = _legacy()
    total = 0.0
    for nombre, peso in dict(sources).items():
        tasa = legacy.BLEED_ML_PER_MIN.get(nombre)
        if tasa is None:                                    # fuente que el motor heredado no conoce: falla cerrado
            raise ValueError(f"fuente no representada: {nombre!r}")
        residual = legacy.RESIDUAL_AFTER_CONTROL.get(nombre, 1.0) if nombre in set(controlled) else 1.0
        total += float(peso) * tasa * residual
    if txa_at is not None and 0 <= minute - txa_at <= legacy.TXA_WINDOW_MIN:
        total *= (1.0 - legacy.TXA_REDUCTION)
    return total


def replacement_ml(blood_units=0.0, crystalloid_ml=0.0) -> float:
    """Lo que la reposición repone del déficit: la sangre repone lo perdido, el cristaloide una fracción."""
    legacy = _legacy()
    return (float(blood_units) * legacy.BLOOD_REPLACEMENT_ML_PER_UNIT
            + float(crystalloid_ml) * legacy.CRYSTALLOID_REPLACEMENT_FRACTION)


@dataclasses.dataclass(frozen=True)
class DeficitCourse:
    """La fracción del déficit minuto a minuto, y los mL que la componen. Sin observables: eso lo hace el núcleo.

    `arrest_at` es el primer minuto en que el déficit alcanza la fracción de arresto que el motor heredado declara
    (`ARREST_DEFICIT_FRACTION`), y la serie **se detiene ahí**: seguir acumulando daba fracciones mayores que 1 —más
    sangre perdida que la que el paciente tiene—, que es un estado fisiológicamente contradictorio y no una
    trayectoria. Es la misma regla que la transición terminal del colapso: donde el estado dejaría de tener sentido,
    hay una frontera explícita, no un número que sigue creciendo.
    """
    minutes: tuple
    fraction: tuple
    lost_ml: float
    replaced_ml: float
    arrest_at: int | None = None

    @property
    def arrests(self) -> bool:
        return self.arrest_at is not None

    @property
    def peak(self) -> float:
        return max(self.fraction) if self.fraction else 0.0

    @property
    def recovers(self) -> bool:
        """Si la reposición llega a devolver el déficit por debajo del de llegada."""
        return bool(self.fraction) and self.fraction[-1] < self.fraction[0]


def deficit_course(case, minutes=60, controlled_at=None, control_source=None, blood_units_at=(),
                   crystalloid_at=(), txa_at=None) -> DeficitCourse:
    """La trayectoria del déficit declarado bajo un manejo, en la moneda del propio caso."""
    legacy = _legacy()
    fraction = declared_deficit_fraction(case)
    if fraction is None:
        raise ValueError("el caso no declara un déficit de llegada: no se inventa uno")
    sources = declared_sources(case)
    perdido = 0.0
    repuesto = 0.0
    serie = []
    sangre = dict(blood_units_at)
    cristaloide = dict(crystalloid_at)
    for minuto in range(int(minutes) + 1):
        controlados = (control_source,) if (controlled_at is not None and minuto >= controlled_at
                                           and control_source) else ()
        if minuto:
            perdido += loss_ml_per_min(sources, controlados, txa_at, minuto)
        repuesto += replacement_ml(sangre.get(minuto, 0.0), cristaloide.get(minuto, 0.0))
        neto = fraction + (perdido - repuesto) / legacy.BLOOD_VOLUME_ML
        serie.append(max(0.0, neto))
        if neto >= legacy.ARREST_DEFICIT_FRACTION:          # frontera explícita: la serie no sigue más allá
            return DeficitCourse(tuple(range(minuto + 1)), tuple(serie), perdido, repuesto, minuto)
    return DeficitCourse(tuple(range(int(minutes) + 1)), tuple(serie), perdido, repuesto)


def sensitivity(case, profile, arrival_preload) -> dict:
    """Qué cambia con el único parámetro de esta capa. Si la respuesta clínica cambia de signo, no sirve."""
    fraction = declared_deficit_fraction(case)
    if fraction is None:
        return {"declared": False}
    filas = {}
    for testigo in SENSITIVITY_WITNESSES:
        filas[testigo] = {"reference_preload_fraction": reference_preload_fraction(
            arrival_preload, fraction, profile, testigo), "deficit_ml": deficit_ml(fraction, testigo)}
    referencias = [fila["reference_preload_fraction"] for fila in filas.values()]
    return {"declared": True, "witnesses": filas,
            "monotonic": referencias == sorted(referencias),
            "all_above_arrival": all(r > arrival_preload for r in referencias)}
