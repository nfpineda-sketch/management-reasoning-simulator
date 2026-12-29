"""El agotamiento respiratorio: el mecanismo que convierte una taquipnea compensatoria en una PaCO2 que sube.

Punto 3 del encargo. Es lo que de verdad falta para «pacientes respiratorios completos», y el propio núcleo lo
pide por su nombre: `clinical_core.asthma_reference.SELECTION_RULE` describe el caso primario como
«life-threatening asthma **with fatigue** and hypercapnia», y **no existe ningún escritor de fatiga**
(`clinical_core.modules.asthma`: «fatigue memory is not authorized»).

LAS TRES PIEZAS, SEPARADAS A PROPÓSITO
--------------------------------------
1. **el ÍNDICE de carga** — cuánta carga respiratoria sostiene el paciente. No necesita ninguna magnitud nueva;
2. **el UMBRAL** — por encima de qué carga se acumula agotamiento. Se LEE del propio caso;
3. **la VELOCIDAD** — cuánto se pierde por minuto. Es **la única magnitud nueva**, y no se elige: queda como una
   banda de tres testigos.

DÓNDE ESCRIBE, Y POR QUÉ AHÍ
----------------------------
La fatiga del fuelle respiratorio es, en la primera fase, respiración rápida y superficial: el volumen corriente
cae, la fracción de espacio muerto sube y **la ventilación alveolar efectiva baja aunque la frecuencia no**. En el
núcleo eso es exactamente `aux.mechanics_efficiency`, que `alveolar_ventilation` define como la ventilación
efectiva por unidad de múltiplo de frecuencia. Por eso el escritor usa `MechanicsChange` y **no hace falta un
canal nuevo ni editar `clinical_core/`**.

No es una confusión con la obstrucción: `MechanicsChange` exige que cada cambio **nombre su `Source`**, de modo
que la procedencia de la fatiga y la de la obstrucción quedan separadas aunque compartan coordenada, que es el
contrato que el propio núcleo declara («a family declares what its own mechanism does to it, and the core only
composes the factors»).

LO QUE NO SE IMPLEMENTA, Y SE DICE
----------------------------------
La **segunda** fase del agotamiento —la bradipnea terminal, cuando el fuelle ya no sostiene la frecuencia— pide
bajar la frecuencia expresada, y el único canal que lo haría es `aux.central_availability`, que es el canal de la
**depresión central** (el del opioide). Usarlo para una falla periférica confundiría dos cosas distintas, así que
**no se implementa** y queda declarado.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from clinical_core.integration import Contribution, Contributor
from clinical_core.provenance import MechanicsChange, SourceKind
from clinical_core.state import CoreInvariantError

EVIDENCE, INFERENCE, MODELLING = "EVIDENCIA_PUBLICADA", "INFERENCIA", "DECISION_DE_MODELADO"


def load_index(rate: float, intrinsic: float, efficiency: float) -> float:
    """El índice de carga respiratoria, adimensional y anclado en la referencia: (RR / intrínseca) / eficiencia.

    ANÁLISIS DIMENSIONAL. `RR / intrínseca` es adimensional (respiraciones/min sobre respiraciones/min) y la
    eficiencia mecánica también lo es, de modo que el índice lo es. Su referencia es **1 exacto**: el estado donde
    el paciente respira a su frecuencia intrínseca con eficiencia 1, que es el `STRUCTURAL_REFERENCE` que el núcleo
    ya declara para la mecánica. **No introduce ninguna magnitud.**

    Es el análogo estructural del índice tensión-tiempo del diafragma (TTdi = (Pdi/Pdimax) x (Ti/Ttot)): la
    eficiencia baja hace las veces de la presión alta por respiración, y el múltiplo de frecuencia, del ciclo de
    trabajo. **El análogo no transporta el umbral publicado**: el núcleo no tiene Pdimax, así que el 0,15 crítico de
    Bellemare y Grassino **no es trasladable numéricamente**, y no se traslada.
    """
    if not efficiency > 0.0:
        raise CoreInvariantError(f"una eficiencia de {efficiency!r} no define carga respiratoria")
    return (rate / intrinsic) / efficiency


#: Las dos formas del exceso de carga que se midieron. La primera **se descartó por medición**, y se conserva
#: porque el descarte es un dato: el exceso absoluto `L - L*` **diverge**, porque `L` crece sin cota cuando la
#: eficiencia baja, de modo que la perdida por minuto se vuelve superexponencial y el nucleo acaba refusando el
#: factor (medido: el testigo alto pedia un factor de -20 en el minuto 39). Eso no es la espiral de fatiga: es una
#: divergencia matematica de la forma elegida. La segunda forma la corrige sin magnitud nueva.
ABSOLUTE_EXCESS = "absolute_excess"
BOUNDED_FRACTION = "bounded_fraction"
FORMS = (BOUNDED_FRACTION, ABSOLUTE_EXCESS)
FORM_VERDICTS = {
    ABSOLUTE_EXCESS: ("X = L - L*. DESCARTADA POR MEDICION: no esta acotada, de modo que la perdida por minuto "
                      "crece sin limite segun su propio efecto y el nucleo refusa el factor antes de los 61 "
                      "minutos en el testigo alto. Ademas no tiene analogo con el TTdi, que es un cociente a un "
                      "maximo y por tanto vive en [0, 1]"),
    BOUNDED_FRACTION: ("X = 1 - L*/L, la FRACCION de la carga actual que el paciente no ha demostrado sostener. "
                       "Vive en [0, 1), de modo que la perdida por minuto nunca pasa de la propia velocidad, y "
                       "comparte forma con el TTdi, que tambien es un cociente a un maximo. No anade magnitud: es "
                       "la misma L y el mismo umbral, escritos como cociente en vez de como resta"),
}


@dataclass(frozen=True)
class RespiratoryExhaustion(Contributor):
    """El escritor candidato del agotamiento: baja la eficiencia mecánica mientras la carga supere el umbral.

    **NO está registrado** (`@register` ausente) a propósito: un contribuyente sin registrar **no se puede
    reconstruir desde una especificación**, de modo que este candidato no puede entrar en una repetición ni en una
    trayectoria almacenada por descuido. Es una barrera, no un olvido.
    """

    kind = SourceKind.DISEASE_MODULE
    type_name = "phase8_respiratory_exhaustion"

    id: str
    #: La ÚNICA magnitud nueva: fracción de eficiencia perdida por minuto y por unidad de carga en exceso.
    #: Unidades: min^-1 x (unidad de carga en exceso)^-1. NINGÚN VALOR ESTÁ ELEGIDO.
    per_excess_load_min: float
    #: El umbral de carga de ESTE paciente, leído de su llegada. No es una constante del modelo.
    threshold_load: float
    #: La forma del exceso. Por omisión la acotada; la absoluta existe para poder medir su divergencia.
    form: str = BOUNDED_FRACTION

    def __post_init__(self):
        if self.form not in FORMS:
            raise CoreInvariantError(f"forma de carga no representada: {self.form!r}; las declaradas son {FORMS}")
        for name in ("per_excess_load_min", "threshold_load"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) \
                    or value < 0.0:
                raise CoreInvariantError(f"{name} es un número finito no negativo, no {value!r}")

    def excess(self, state, anchors, profile) -> float:
        """La carga en exceso de este minuto: lo que supera el umbral del propio paciente, nunca negativa."""
        from clinical_core import derived as dv
        breath = dv.respiration(state, anchors, profile)
        load = load_index(breath.respiratory_rate, breath.intrinsic_rr, breath.efficiency)
        if self.form == ABSOLUTE_EXCESS:
            return max(0.0, load - self.threshold_load)
        return max(0.0, 1.0 - self.threshold_load / load)

    def contribute(self, state, minute, signals, anchors, profile):
        if not state.R.pulse_present or self.per_excess_load_min <= 0.0:
            return Contribution()
        excess = self.excess(state, anchors, profile)
        if excess <= 0.0:
            return Contribution()
        loss = self.per_excess_load_min * excess
        factor = 1.0 - loss
        if factor <= 0.0:
            # FALLA CERRADO. Un minuto que llevaría la eficiencia a cero o por debajo es una frontera que ninguna
            # regla decide: el núcleo refusaría el factor igualmente, y aquí se dice por qué antes de que lo haga.
            raise CoreInvariantError(
                f"minuto {minute}: el agotamiento pediría un factor {factor!r} (carga en exceso {excess:.4f} por "
                f"{self.per_excess_load_min!r}/min): la eficiencia llegaría a cero y no hay regla para esa frontera")
        return Contribution(mechanics=(MechanicsChange(
            factor, self.source, minute,
            f"agotamiento respiratorio: carga en exceso {excess:.4f} sobre el umbral de llegada "
            f"{self.threshold_load:.4f}"),))


#: Los tres testigos de la ÚNICA magnitud nueva. **Ninguno está elegido.** Y no están escritos a mano: se
#: **re-derivan** de la regla de abajo con `derive_witnesses()`, y `witness_problems()` comprueba que lo guardado
#: coincide con lo derivado, de modo que un número tecleado se cae solo.
#:
#: LA REGLA, declarada entera, porque es lo único que impide que los tres números sean arbitrarios:
#:
#: - el ORDEN TEMPORAL lo ancla la literatura: por debajo del TTdi crítico el patrón se sostiene **más de 45
#:   minutos** (Bellemare y Grassino, 1982), y por encima el tiempo hasta la falla cae de forma hiperbólica. Un
#:   paciente materialmente por encima de su umbral se deteriora en **decenas de minutos**. Eso fija la década de
#:   la constante, **nunca su valor**;
#: - la ESCALA dentro de esa década se ancla en una magnitud que la propia familia YA declara: `CENTER_REFERENCE`
#:   es la velocidad a la que, **a los 45 minutos y en el caso primario bajo la consistencia de llegada**, el
#:   agotamiento quita tanta eficiencia como la obstrucción del asma en el mismo tiempo
#:   (`clinical_core.asthma_migration.WORSENING_PER_MIN`, punto comprometido). Es un ANCLA DE ORDEN DE MAGNITUD
#:   sobre un número que el proyecto ya tiene, y se declara como tal: **no identifica la velocidad del paciente**;
#: - la BANDA es un escalón de factor 3 a cada lado, la anchura mínima que separa «no se nota» de «catastrófico»
#:   sin fingir una resolución que no existe.
#:
#: MEDIDO, y es lo que hay que leer antes que los números: `HIGH` lleva la PaCO2 del caso primario a **332 mmHg** y
#: el pH a **6,49** en 61 minutos. No es un paciente: el tercio superior de la banda queda **excluido por
#: implausibilidad clínica** sin que haga falta una revisión docente. El tercio inferior (`LOW`) apenas se
#: distingue de la obstrucción sola. La banda, por tanto, **no es simétrica en significado**, y decirlo importa
#: más que los tres decimales.
WITNESS_RULE = {
    "anchor_case": "asthma_49m",
    "anchor_minutes": 45,
    "anchor_quantity": "la pérdida de eficiencia que la obstrucción comprometida de la familia produce a 45 min",
    "anchor_source": "clinical_core.asthma_migration.WORSENING_PER_MIN (punto comprometido del adaptador)",
    "center_condition": "el agotamiento quita exactamente la misma pérdida que la obstrucción (pérdida total = 2x)",
    "ladder": 3.0,
    "form": BOUNDED_FRACTION,
    "status": "CONVENCIÓN DECLARADA PARA COLOCAR UNA BANDA DE TESTIGOS, NO UNA IDENTIFICACIÓN",
}

#: Los valores que la regla produce, redondeados a cuatro cifras. `witness_problems()` los vuelve a derivar.
WITNESSES = {"LOW": 0.0105, "CENTER_REFERENCE": 0.0315, "HIGH": 0.0946}
WITNESS_STATUS = "SYNTHETIC_ONLY · NINGUNO ELEGIDO · NINGUNO APROBADO · NINGUNO VALIDADO CLÍNICAMENTE"
NEGATIVE_CONTROL = 0.0

BASIS = (
    (EVIDENCE, "Bellemare y Grassino (1982, J Appl Physiol): el patrón respiratorio sostenible más de 45 minutos "
               "tiene un TTdi de aproximadamente 0,15, llamado TTdi crítico; por encima, el tiempo hasta la falla "
               "cae siguiendo una hipérbola del producto presión x ciclo de trabajo. CITA NO VERIFICADA EN SU "
               "FUENTE PRIMARIA: la red de esta sesión rechaza journals.physiology.org con HTTP 403"),
    (EVIDENCE, "una crítica de 1986 sostiene que aplicar el índice a humanos en respiración espontánea es "
               "cuestionable, de modo que el propio ancla viene con su objeción publicada"),
    (INFERENCE, "si el tiempo hasta la falla es finito por encima de un umbral y la escala clínica es de decenas de "
                "minutos, el mecanismo tiene que ser acumulativo y no instantáneo: por eso se integra por minuto y "
                "no se aplica un corte"),
    (MODELLING, "el UMBRAL es la carga de llegada del propio paciente. Fundamento: el caso está escrito como un "
                "paciente que llega compensando, de modo que por construcción sostiene su carga de llegada; sólo la "
                "carga que todavía no ha demostrado sostener produce agotamiento. Es la misma convención con la que "
                "el proyecto fijó W4 («lleno» = el arribo del propio caso)"),
    (MODELLING, "el ÍNDICE es (RR / intrínseca) / eficiencia, análogo estructural del TTdi. La forma funcional es "
                "una decisión de modelado: el TTdi es un producto de dos fracciones normalizadas y éste es un "
                "cociente anclado en la referencia estructural del núcleo. **No son la misma cantidad**"),
    (MODELLING, "la pérdida es MULTIPLICATIVA sobre la eficiencia, porque `MechanicsChange` es un factor y así se "
                "compone con la obstrucción sin que ninguna de las dos borre a la otra"),
)

UNCERTAINTY = (
    "el umbral publicado (TTdi crítico 0,15) **no se traslada**: el núcleo no tiene Pdimax, así que el índice de "
    "aquí no es el TTdi y su umbral no es 0,15. Lo que se traslada es la ESTRUCTURA (hay un umbral, por encima el "
    "tiempo hasta la falla es finito) y el ORDEN TEMPORAL (decenas de minutos), no ninguna cifra",
    "la velocidad es la única magnitud nueva y **no está identificada**: los tres testigos cubren una década y "
    "nada dice cuál es el del paciente",
    "el mecanismo tiene REALIMENTACIÓN POSITIVA por construcción: bajar la eficiencia sube el índice de carga, que "
    "sube la pérdida. Con la forma ACOTADA la pérdida por minuto no pasa nunca de la propia velocidad, así que la "
    "realimentación se amortigua; con la forma ABSOLUTA diverge, y por eso se descartó. Medido, no supuesto",
    "la banda NO es simétrica en significado: medido, `HIGH` lleva la PaCO2 del caso primario a 332 mmHg y el pH a "
    "6,49 en 61 minutos, que no es un paciente, mientras que `LOW` apenas se distingue de la obstrucción sola. El "
    "tercio superior queda excluido por implausibilidad clínica sin necesidad de revisión docente",
    "el ancla de la escala es la obstrucción comprometida de la propia familia, que **tampoco está aprobada**: es "
    "un `SYNTHETIC_ONLY` del adaptador. Anclar en ella da reproducibilidad y procedencia, **no respaldo clínico**",
    "el agotamiento NO PUEDE SIQUIERA ENGANCHAR sin un impulso respiratorio presente: medido, en el caso "
    "compensado y sin el candidato de distress la frecuencia cae (por el lavado del ácido) más deprisa de lo que "
    "cae la eficiencia, el índice de carga nunca supera su umbral y los tres testigos dan exactamente el mismo "
    "paciente que no poner ninguno. Los dos mecanismos son CONCURRENTES y dependientes, no aditivos",
    "el umbral «carga de llegada» hace que un paciente que mejora **nunca** se agote, aunque su carga siga siendo "
    "altísima en términos absolutos. Es una consecuencia de la convención, no una propiedad fisiológica",
    "no hay memoria de recuperación: la eficiencia que el agotamiento quita no vuelve, porque devolverla exigiría "
    "una constante de tiempo de recuperación que no se inventa. Un paciente tratado no se des-agota",
)

NOT_IMPLEMENTED = (
    "la bradipnea terminal (fase 2 del agotamiento): pediría `aux.central_availability`, que es el canal de la "
    "depresión CENTRAL, y usarlo para una falla periférica confundiría dos mecanismos distintos",
    "la recuperación del agotamiento tras el tratamiento: exige una constante de tiempo nueva",
    "el acoplamiento entre agotamiento y consciencia: `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` sigue abierta",
    "cualquier escritor de broncodilatador o esteroide: siguen declarados diferidos aguas arriba",
)


def writer(witness: str, arrival_load: float, name: str = "p8-exhaustion", form: str = BOUNDED_FRACTION):
    """El escritor del agotamiento para un testigo nombrado, con el umbral leído de la llegada del paciente."""
    if witness not in WITNESSES:
        raise ValueError(f"testigo no declarado: {witness!r}; los declarados son {sorted(WITNESSES)}")
    return RespiratoryExhaustion(name, WITNESSES[witness], arrival_load, form)


def derive_witnesses(efficiency_at) -> dict:
    """Re-deriva la banda desde `WITNESS_RULE`, sin leer `WITNESSES`.

    ``efficiency_at(k)`` devuelve la eficiencia del caso ancla a los 45 minutos con la velocidad ``k``; quien llama
    la construye, porque este módulo no decide qué candidato de distress está debajo. Se resuelve por bisección
    sobre la condición de la regla, de modo que el número sale de la regla y no de una tecla.
    """
    baseline = efficiency_at(0.0)
    arrival = efficiency_at(None)          # la eficiencia de llegada, sin minutos corridos
    obstruction_loss = arrival - baseline
    if not obstruction_loss > 0.0:
        raise ValueError("la obstrucción comprometida no pierde eficiencia: la regla no tiene ancla")
    low, high = 0.0, 2.0
    for _ in range(80):
        middle = (low + high) / 2.0
        try:
            total = arrival - efficiency_at(middle)
        except Exception:
            high = middle
            continue
        if total - obstruction_loss < obstruction_loss:
            low = middle
        else:
            high = middle
    centre = (low + high) / 2.0
    ladder = WITNESS_RULE["ladder"]
    return {"LOW": centre / ladder, "CENTER_REFERENCE": centre, "HIGH": centre * ladder}


def witness_problems(efficiency_at, tolerance: float = 5e-4) -> list:
    """Comprueba que los testigos guardados son los que la regla produce. Vacío si coinciden."""
    problems = []
    derived = derive_witnesses(efficiency_at)
    if sorted(derived) != sorted(WITNESSES):
        problems.append(f"la regla produce {sorted(derived)} y la banda guarda {sorted(WITNESSES)}")
        return problems
    for name, value in sorted(WITNESSES.items()):
        if abs(value - derived[name]) > tolerance:
            problems.append(f"{name}: guardado {value}, derivado de la regla {derived[name]:.6f}")
    ladder = WITNESS_RULE["ladder"]
    if abs(WITNESSES["CENTER_REFERENCE"] / WITNESSES["LOW"] - ladder) > 0.02 \
            or abs(WITNESSES["HIGH"] / WITNESSES["CENTER_REFERENCE"] - ladder) > 0.02:
        problems.append("la banda guardada no es el escalón de factor 3 que la regla declara")
    return problems
