"""Los candidatos del aferente de distress y de sus dos ganancias: reversibles, medidos, ninguno elegido.

`TD-606` exige las tres cosas a la vez (valor de llegada del caso, escritor y lectores), y declarar una ganancia
«es elegir una constante». Este módulo separa el problema en dos preguntas que el documento publicado mezclaba:

1. **la ESCALA del aferente** — qué significa «distress = 1». Sin ella, la ganancia no significa nada por separado
   (`dimensions.IDENTIFIABILITY`);
2. **la GANANCIA** — cuántas respiraciones/min pide una unidad de esa escala.

Ningún candidato se aplica al perfil comprometido. Cada uno se **aplica a una copia** con `dataclasses.replace` y
se puede quitar quitando la copia: ésa es toda su reversibilidad. `clinical_core/` no se edita.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

#: Las tres clases de fundamento que el proyecto exige separar, y no se mezclan en ninguna ficha.
EVIDENCE, INFERENCE, MODELLING = "EVIDENCIA_PUBLICADA", "INFERENCIA", "DECISION_DE_MODELADO"


@dataclass(frozen=True)
class DistressCandidate:
    """Un candidato completo: escala del aferente + las dos ganancias, con su fundamento y su incertidumbre."""

    name: str
    #: Cómo se obtiene el distress de llegada del caso. Una de: "zero", "one_minus_efficiency",
    #: "arrival_consistency" (derivado de la condición de consistencia de llegada), "declared".
    afferent_rule: str
    #: Cómo se obtiene la ganancia respiratoria: "saturation" (= rr_drive_saturation), "unit", "acid_gain", "zero".
    respiratory_gain_rule: str
    #: Cómo se obtiene la ganancia simpática: "identity" (1 unidad por unidad), "zero".
    sympathetic_gain_rule: str
    basis: tuple            # (clase, frase) por cada pieza del fundamento
    uncertainty: tuple      # lo que no se sabe, dicho entero
    new_magnitudes: tuple   # las magnitudes NUEVAS que introduce, por nombre. () = ninguna
    declared_not: tuple = ()

    def gains(self, profile) -> tuple:
        """Las dos ganancias que este candidato pide, leídas del perfil cuando la regla dice «leer»."""
        if self.respiratory_gain_rule == "saturation":
            g = profile.rr_drive_saturation
        elif self.respiratory_gain_rule == "unit":
            g = 1.0
        elif self.respiratory_gain_rule == "acid_gain":
            g = profile.acid_to_drive_gain
        elif self.respiratory_gain_rule == "zero":
            g = None
        else:
            raise ValueError(f"regla de ganancia respiratoria no representada: {self.respiratory_gain_rule!r}")
        if self.sympathetic_gain_rule == "identity":
            h = 1.0
        elif self.sympathetic_gain_rule == "zero":
            h = None
        else:
            raise ValueError(f"regla de ganancia simpática no representada: {self.sympathetic_gain_rule!r}")
        return g, h


def implied_arrival_drive(anchors, profile) -> float:
    """El impulso respiratorio TOTAL que la frecuencia de llegada declarada por el caso implica.

    Es la inversa exacta de `rate_from_drive`: RR = intrinseca + S (1 - exp(-drive / S)). **Es una MEDICIÓN del
    hueco, no una calibración**: ningún candidato toma su valor de aquí salvo el que lo declara en su propia regla
    (`arrival_consistency`), y cuando lo hace lo dice en `new_magnitudes` y en su fundamento.
    """
    saturation = profile.rr_drive_saturation
    reach = (anchors.respiratory_rate - anchors.intrinsic_respiratory_rate) / saturation
    if not 0.0 <= reach < 1.0:
        raise ValueError(f"{anchors.case_id}: la frecuencia declarada {anchors.respiratory_rate} está fuera del "
                         f"alcance del impulso (intrínseca {anchors.intrinsic_respiratory_rate}, saturación "
                         f"{saturation}): el núcleo no puede expresarla con ningún impulso finito")
    return -saturation * math.log(1.0 - reach)


def implied_arrival_sympathetic_drive(anchors, profile) -> float:
    """El impulso simpático que la FC de llegada declarada implicaría: la inversa de `sympathetic_increment`.

    Misma advertencia: es el patrón de medida del hueco. El propio núcleo declara que «Nothing is solved to match
    the authored HR» (`clinical_core.derived.arrival_drive`), y ningún candidato de aquí lo resuelve.
    """
    reserve = profile.sinus_rate_ceiling_bpm - anchors.intrinsic_sinus_rate
    increment = anchors.hr - anchors.intrinsic_sinus_rate
    if not 0.0 <= increment < reserve:
        raise ValueError(f"{anchors.case_id}: la FC declarada {anchors.hr} no cae dentro de la reserva {reserve}")
    return reserve * math.atanh(increment / reserve) / profile.hr_per_sympathetic_drive


def arrival_distress(candidate: DistressCandidate, anchors, profile, acid_drive: float) -> float:
    """El distress de llegada que la regla del candidato produce para ESTE caso."""
    rule = candidate.afferent_rule
    if rule == "zero":
        return 0.0
    if rule == "one_minus_efficiency":
        return 1.0 - anchors.arrival_mechanics_efficiency
    if rule == "arrival_consistency":
        gain, _ = candidate.gains(profile)
        if gain is None:
            raise ValueError(f"{candidate.name}: la consistencia de llegada necesita una ganancia respiratoria")
        return (implied_arrival_drive(anchors, profile) - acid_drive) / gain
    if rule == "declared":
        raise ValueError(f"{candidate.name}: la regla «declared» espera un valor docente por caso, y NO HAY NINGUNO "
                         "declarado. Es exactamente la decisión pendiente, no un hueco que el código deba rellenar")
    raise ValueError(f"regla de aferente no representada: {rule!r}")


def apply(candidate: DistressCandidate, anchors, profile, acid_drive: float) -> tuple:
    """Devuelve COPIAS (anchors, profile) con el candidato puesto. No muta nada; quitarlo es tirar las copias."""
    gain, sympathetic = candidate.gains(profile)
    distress = arrival_distress(candidate, anchors, profile, acid_drive)
    new_profile = replace(profile, distress_to_respiratory_drive_gain=gain,
                          distress_to_sympathetic_gain=sympathetic)
    return replace(anchors, arrival_respiratory_distress=distress), new_profile


#: El control negativo: el estado de hoy. Está en la lista para que la medición tenga contra qué morder.
C0 = DistressCandidate(
    name="C0_SIN_DISTRESS",
    afferent_rule="zero", respiratory_gain_rule="zero", sympathetic_gain_rule="zero",
    basis=((MODELLING, "el estado publicado: las tres ausencias de `TD-606`, sin tocar nada"),),
    uncertainty=("ninguna: es lo que corre hoy",),
    new_magnitudes=(),
    declared_not=("no es un candidato a aprobar: es el control contra el que se miden los demás",))

#: El candidato de consistencia de llegada: CERO magnitudes nuevas.
C1 = DistressCandidate(
    name="C1_CONSISTENCIA_DE_LLEGADA",
    afferent_rule="arrival_consistency", respiratory_gain_rule="saturation", sympathetic_gain_rule="zero",
    basis=(
        (EVIDENCE, "Campbell y Howell (1963) plantean la disnea como un desajuste eferente-aferente, y el aferente "
                   "no químico es su via; Banzett, Lansing y Gracely separan «air hunger» de «work/effort» y "
                   "muestran que subir el impulso respiratorio produce air hunger aun sin trabajo. CITA NO "
                   "VERIFICADA EN SU FUENTE PRIMARIA: ver `distress.LITERATURE_ACCESS`"),
        (INFERENCE, "si el aferente no químico existe y es el unico canal no químico que el núcleo declara, es el "
                    "unico sitio donde puede entrar el impulso de un asmático cuya carga ácida vale 0"),
        (MODELLING, "la ESCALA del aferente se fija por la misma convención con la que el núcleo ya fija la "
                    "eficiencia mecánica de llegada: se DERIVA de lo que el caso autorizó, como estado latente de "
                    "llegada (`LATENT_ARRIVAL_STATE`, `FAMILY_CANDIDATE`). La ganancia se LEE de "
                    "`rr_drive_saturation`, que el núcleo ya declara, de modo que no se elige ningún número"),
        (MODELLING, "la ganancia simpática se deja en cero: este candidato resuelve el eje respiratorio y NO "
                    "pretende resolver la taquicardia, que necesita su propia decisión"),
    ),
    uncertainty=(
        "sólo el PRODUCTO ganancia x distress es identificable: leer la ganancia de `rr_drive_saturation` es una "
        "CONVENCIÓN, no un hallazgo. Con otra ganancia sale el mismo paciente y otro número de distress",
        "el distress de llegada que resulta NO es una medida de disnea: es el aferente que la frecuencia "
        "autorizada implica bajo esta convención, y ninguna persona ha dicho que el paciente sienta eso",
        "en la escala normalizada [0, 1] el caso leve exige 1,0170, es decir MÁS que distress máximo: la lectura "
        "tipo Borg de la escala se rompe ahí, y el núcleo sólo lo admite porque el aferente no tiene cota",
        "«ninguna magnitud nueva» NO quiere decir «sobre magnitudes aprobadas»: `rr_drive_saturation` está marcada "
        "`provisional` en `clinical_core.derived.PARAMETERS`, no aprobada. El candidato no AÑADE ningún número, y "
        "eso es todo lo que afirma; hereda entera la provisionalidad de aquél",
        "deriva el aferente de un observable autorizado, que es justo lo que `clinical_core.derived.arrival_drive` "
        "declara no hacer para la FC («Nothing is solved to match the authored HR»). La tensión con esa convención "
        "es REAL y queda como decisión docente, no resuelta aquí",
    ),
    new_magnitudes=(),
    declared_not=("no valida ninguna fisiología, no elige ninguna constante y no concede autoridad",))

#: El mismo eje respiratorio con la taquicardia encendida por la identidad entre dos activaciones.
C2 = DistressCandidate(
    name="C2_CONSISTENCIA_MAS_SIMPATICO_IDENTIDAD",
    afferent_rule="arrival_consistency", respiratory_gain_rule="saturation", sympathetic_gain_rule="identity",
    basis=(
        (EVIDENCE, "el distress respiratorio es un estímulo declarado del impulso simpático en el propio núcleo "
                   "(`sympathetic_target`), y la taquicardia del asma aguda grave se atribuye a impulso simpático "
                   "por distress, hipoxia y trabajo respiratorio. FUENTES DÉBILES, declaradas en "
                   "`docs/PHASE7_DISTRESS_GAIN.md` §3 y no mejoradas aquí"),
        (INFERENCE, "si un solo aferente alimenta los dos lectores, un candidato que sólo encienda uno deja la "
                    "mitad del paciente sin explicar: la taquipnea y la taquicardia del asma son el mismo problema"),
        (MODELLING, "la ganancia simpática se pone en la IDENTIDAD entre dos activaciones sin escala (una unidad de "
                    "distress pide una unidad de impulso). La única magnitud que interviene, 25 bpm por unidad, ya "
                    "está ADOPTED en el núcleo, y el incremento queda topado por la reserva cronotrópica"),
    ),
    uncertainty=(
        "la identidad es una CONVENCIÓN sin respaldo: nada dice que una unidad de distress valga una de impulso. "
        "Es defendible sólo porque las dos son activaciones sin escala y porque el tope ya existe",
        "la única magnitud ADOPTED que interviene, los 25 bpm por unidad de impulso, tiene en el propio registro "
        "del núcleo una procedencia que conviene decir: «family_engine._surface: hr + (circulation - 1) * 25», es "
        "decir que **se leyó del motor heredado**. Este candidato no calibra nada contra el heredado, pero la "
        "constante en la que se apoya sí salió de ahí, y eso se declara en vez de presentarla como independiente",
        "que `rr_drive_saturation` y `hr_per_sympathetic_drive` valgan los dos 25 es NUMEROLOGÍA, no fisiología: "
        "sus unidades son distintas (respiraciones/min contra bpm por unidad) y la coincidencia no justifica nada",
        "hereda entera la incertidumbre de C1",
    ),
    new_magnitudes=(),
    declared_not=("no resuelve `CONSCIOUSNESS_UNDER_TONE_UNRESOLVED` ni toca ninguna concesión",))

#: El candidato que lee la severidad de la mecánica. Mide el costo de NO derivar de la frecuencia.
C3 = DistressCandidate(
    name="C3_AFERENTE_DE_LA_CARGA_MECANICA",
    afferent_rule="one_minus_efficiency", respiratory_gain_rule="saturation", sympathetic_gain_rule="identity",
    basis=(
        (EVIDENCE, "la teoría de la inapropiación longitud-tensión de Campbell y Howell liga la disnea a la "
                   "desproporción entre la orden motora y el resultado mecánico, que es precisamente «1 menos la "
                   "eficiencia mecánica». CITA NO VERIFICADA EN SU FUENTE PRIMARIA"),
        (INFERENCE, "si el distress nace de la carga, debería leerse de la carga y no de la frecuencia: así el "
                    "aferente queda atado a un mecanismo y no a un observable"),
        (MODELLING, "d = 1 - E, con E la eficiencia mecánica de llegada que el caso ya implica. No hay magnitud "
                    "nueva, pero la ORTOGONALIDAD entre mecánica y distress que P2T-1 exige queda rota a propósito"),
    ),
    uncertainty=(
        "ROMPE una propiedad que el núcleo congeló como prueba («mechanics / distress orthogonality»): con esta "
        "regla el distress deja de ser un aferente independiente y pasa a ser una función de la mecánica",
        "Campbell liga la disnea a la desproporción orden/resultado, no a «1 - E»: la forma funcional es una "
        "decisión de modelado y no está en la literatura",
        "hereda la no identificabilidad escala/ganancia de C1",
    ),
    new_magnitudes=(),
    declared_not=("no se propone como preferido: existe para medir qué se pierde al no derivar de la frecuencia",))

#: Los dos candidatos de ganancia pequeña, que la medición descarta. Se conservan porque el descarte es un dato.
C4 = DistressCandidate(
    name="C4_GANANCIA_UNITARIA",
    afferent_rule="one_minus_efficiency", respiratory_gain_rule="unit", sympathetic_gain_rule="identity",
    basis=((MODELLING, "la ganancia «simple»: una respiración/min por unidad de distress. Está aquí para medir si "
                       "la simplicidad basta, no porque algo la respalde"),),
    uncertainty=("1,0 es un número elegido por parecer inocente, que es exactamente lo que el mandato prohíbe "
                 "aprobar. Se mide y se descarta, no se propone",),
    new_magnitudes=("distress_to_respiratory_drive_gain = 1.0",),
    declared_not=("candidato de contraste",))

C5 = DistressCandidate(
    name="C5_GANANCIA_DEL_ACIDO_POR_ANALOGIA",
    afferent_rule="one_minus_efficiency", respiratory_gain_rule="acid_gain", sympathetic_gain_rule="identity",
    basis=((INFERENCE, "reutilizar `acid_to_drive_gain` supondría que una unidad de distress pesa como un mEq/L de "
                       "carga ácida"),
           (MODELLING, "la analogía no tiene fundamento: las dos cantidades no comparten unidad ni escala")),
    uncertainty=("la analogía es falsa dimensionalmente: mEq/L contra una activación sin escala. Se mide para "
                 "mostrar que reutilizar una constante adoptada no la hace apropiada",),
    new_magnitudes=(),
    declared_not=("candidato de contraste",))

CANDIDATES = (C0, C1, C2, C3, C4, C5)

#: Lo que la red de esta sesión dejó comprobar, dicho con el host exacto.
LITERATURE_ACCESS = (
    "la política de red de esta sesión rechaza con HTTP 403 todos los repositorios primarios que harían falta: "
    "pmc.ncbi.nlm.nih.gov, pubmed.ncbi.nlm.nih.gov, www.ncbi.nlm.nih.gov, journals.physiology.org, "
    "www.atsjournals.org, publications.ersnet.org, erj.ersjournals.com, link.springer.com y www.nejm.org",
    "lo que sí se pudo leer son RESÚMENES DE BUSCADOR, que identifican los trabajos (título, autores, año, "
    "PubMed ID) pero NO permiten verificar una cita textual contra su fuente",
    "por eso toda cita de este paquete va marcada «CITA NO VERIFICADA EN SU FUENTE PRIMARIA», y ninguna magnitud "
    "se apoya en una cifra que no se haya podido comprobar",
)

#: El hallazgo bibliográfico que más pesa, y pesa en CONTRA de fijar la ganancia por literatura.
WHY_THE_LITERATURE_CANNOT_FIX_THE_GAIN = (
    "las escalas de disnea se correlacionan con la ventilación de forma aproximadamente lineal, pero la pendiente "
    "Borg/VE tiene un coeficiente de variación INTRASUJETO de 20,2 % entre ensayos y una variación intersujeto "
    "grande (r2 medio 0,75 contra VE en sujetos sanos)",
    "ninguna de las fuentes recuperadas da una pendiente en unidades Borg por L/min, que es lo que haría falta",
    "consecuencia: la ganancia varía más entre personas que la cantidad que debería predecir, de modo que la "
    "literatura puede fijar su ORDEN DE MAGNITUD y su SIGNO, nunca su valor. Un valor único presentado como "
    "«el de la literatura» sería una magnitud arbitraria con una cita encima",
)
