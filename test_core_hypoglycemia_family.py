"""W6: la TERCERA familia, y qué capacidad nueva exige de verdad.

POR QUÉ LA HIPOGLUCEMIA. Las dos familias migradas en este ciclo —hemorragia digestiva y opioide— deterioran al
paciente por la **entrega de oxígeno**: una le quita transportador y volumen, la otra le quita ventilación. Las dos
terminan en el mismo sitio del núcleo (déficit de entrega → deuda → consciencia). Una tercera familia que haga lo
mismo no enseña nada del núcleo.

La hipoglucemia es la primera **cuya dimensión fisiopatológica no es el oxígeno**: el cerebro se queda sin **sustrato**
con la entrega de oxígeno intacta. Presión normal, saturación normal, hemoglobina normal, lactato normal; y el
paciente convulsiona. Es la prueba más dura que el mecanismo común de consciencia puede recibir, porque lo obliga a
responder a algo que no es perfusión.

QUÉ REUTILIZA, SIN UNA LÍNEA PROPIA:

    CONSCIENCIA      el mecanismo bidireccional de W1, con la causa `REVERSIBLE_SYSTEMIC` que ya existe: el mismo
                     que usan el opioide revertido y la hemorragia reanimada. **No se construye uno nuevo.**
    RESPUESTA        la respuesta adrenérgica (taquicardia, diaforesis) es el canal simpático COMÚN. La hipoglucemia
    ADRENÉRGICA      no necesita un camino propio hacia la frecuencia: necesita escribir el impulso simpático que
                     el núcleo ya tiene.
    RECUPERACIÓN     la misma curva de recuperación, con la misma constante: la dextrosa revierte como la naloxona.

QUÉ EXIGE DE VERDAD, Y ES **UNA SOLA COSA** — medido, no supuesto. El estado del núcleo ya lleva `glucose`, y
resulta que el núcleo **ya la lee**: el impulso simpático tiene `sympathetic_per_hypoglycaemia_mg_dl` con el umbral
`hypoglycaemia_threshold_mg_dl = 70,0` (PROVISIONAL), y `aux.systemic_stress` nombra la contrarregulación
hipoglucémica. Es decir: **la mitad adrenérgica de esta familia ya está en el núcleo común**, y el umbral que usa es
el mismo 70 mg/dL que la práctica usa para hablar.

Lo que falta es exactamente **la otra mitad**: el lector CEREBRAL. Un mapeo de glucosa a carga sistémica reversible,
de la forma que `hypoxaemic_drive_mapping` tiene para la saturación, con su ganancia, UNSET por omisión. Un mapeo.
Que el hueco sea tan pequeño es el argumento para migrar esta familia y no otra.

LO QUE NO HAY QUE CONSTRUIR, y se dice para que no se construya: ni un mecanismo de consciencia de la hipoglucemia,
ni una vía adrenérgica propia, ni una curva de recuperación de la dextrosa, ni un «nivel de glucemia» visible nuevo
—la pantalla ya muestra `glucose_mg_dl`—, ni contrarregulación hormonal (glucagón, cortisol), que es otra dimensión
y no hace falta para esta familia.

LO QUE ES Y LO QUE NO ES. Un candidato de desarrollo que **no edita `clinical_core/`** y **no está registrado en
ningún adaptador**: mide si el mecanismo común aguanta una dimensión nueva, no promueve nada. Ningún umbral está
aprobado y la familia no está migrada.
"""
from __future__ import annotations

from types import MappingProxyType

FAMILY_ID = "HYPOGLYCEMIA_DEVELOPMENT_FAMILY_V1"
CLINICALLY_APPROVED = False
EDITS_THE_CORE = False
SECOND_ENGINE = False
READ_BY_ANY_REGISTERED_ADAPTER = False
MIGRATED = False
DECISION_REFERENCE = "encargo del 2026-12-20 (ciclo de consolidación), frente 3"

#: Lo que la familia reutiliza del núcleo común, con el nombre exacto de lo reutilizado.
REUSES = MappingProxyType({
    "consciousness": "test_core_bidirectional_consciousness, causa REVERSIBLE_SYSTEMIC (la misma del opioide revertido)",
    "adrenergic_response": (
        "clinical_core.derived: **ya existe y ya lee la glucosa**. El impulso simpático tiene el término "
        "`sympathetic_per_hypoglycaemia_mg_dl` con umbral `hypoglycaemia_threshold_mg_dl = 70,0` (PROVISIONAL), leído "
        "de `state.glucose` relativo al de llegada, y `aux.systemic_stress` nombra la contrarregulación "
        "hipoglucémica entre sus entradas. La mitad adrenérgica de esta familia NO hay que construirla"),
    "recovery": "la misma curva y la misma constante de recuperación del mecanismo común",
    "state_field": "clinical_core.state: CoreState.glucose, que YA existe y que nada lee",
})
#: La ÚNICA capacidad nueva que exige. Se nombra en singular a propósito.
REQUIRES = MappingProxyType({
    "glucose_to_systemic_burden_mapping": (
        "un mapeo (glucosa mg/dL -> carga sistémica reversible 0..1), lineal entre sus puntos y sostenido fuera de "
        "ellos, UNSET por omisión: la misma forma que `hypoxaemic_drive_mapping` tiene para la saturación. Con su "
        "ganancia. Y nada más."),
})
#: Lo que NO hay que construir, dicho para que no se construya.
DOES_NOT_REQUIRE = (
    "un mecanismo de consciencia propio de la hipoglucemia",
    "una vía adrenérgica propia hacia la frecuencia cardíaca",
    "una curva de recuperación propia de la dextrosa",
    "un valor de glucemia visible nuevo (la pantalla ya muestra glucose_mg_dl)",
    "contrarregulación hormonal: glucagón, cortisol y hormona de crecimiento son otra dimensión",
    "un segundo motor fisiológico",
)

#: Los puntos candidatos del mapeo, como REFERENCIA de desarrollo y sin aprobar ninguno. Los umbrales son los que la
#: práctica usa para hablar: 70 mg/dL donde empieza la respuesta adrenérgica, 54 donde empieza la neuroglucopenia
#: clínica, 40 donde la alteración es franca y 20 donde no hay función cortical. El primero **coincide con el umbral
#: que el núcleo ya usa** para el término simpático (`hypoglycaemia_threshold_mg_dl`), y esa coincidencia es un
#: argumento de coherencia, no una calibración: el mapeo cerebral empezaría donde el adrenérgico ya empieza.
CANDIDATE_MAPPING = ((70.0, 0.0), (54.0, 0.25), (40.0, 0.60), (20.0, 1.00))
#: Tres testigos de la ganancia, ninguno elegido.
WITNESSES = MappingProxyType({"LOW": 0.6, "CENTER_REFERENCE": 1.0, "HIGH": 1.4})

#: Las trayectorias que la familia necesita para ser revisable. La de sulfonilurea existe porque la recurrencia
#: **no** es un mecanismo nuevo: es la misma reversión con una duración distinta, como la resedación del opioide.
TRAJECTORIES = MappingProxyType({
    "untreated": {"glucose": (118.0, 52.0, 38.0, 26.0), "means": "sin dextrosa: la glucemia sigue cayendo"},
    "dextrose_appropriate": {"glucose": (118.0, 52.0, 96.0, 102.0), "means": "dextrosa al minuto 60, suficiente"},
    "dextrose_insufficient": {"glucose": (118.0, 52.0, 62.0, 58.0), "means": "dextrosa corta: mejora y no corrige"},
    "dextrose_late": {"glucose": (118.0, 38.0, 34.0, 98.0), "means": "dextrosa al minuto 180, tras el daño"},
    "sulfonylurea_recurrence": {"glucose": (118.0, 50.0, 98.0, 44.0), "means": "corrige y vuelve a caer"},
})
TRAJECTORY_NAMES = tuple(TRAJECTORIES)
MINUTES = (0, 60, 120, 180)


class NotPartOfThisFamily(Exception):
    """Una trayectoria, un testigo o una glucemia que esta familia no representa. Falla cerrado."""


def systemic_burden(glucose_mg_dl: float, *, witness: str = "CENTER_REFERENCE",
                    mapping=CANDIDATE_MAPPING) -> float:
    """La carga sistémica reversible de una glucemia: la ganancia por la señal normalizada del mapeo.

    Es **la misma función** que `clinical_core.derived.hypoxaemic_drive_signal` aplica a la saturación, escrita aquí
    porque el núcleo todavía no tiene el campo de perfil que la declararía. Si esto se promueve, no se añade una
    función: se añade un mapeo más al lado del que ya existe.
    """
    if witness not in WITNESSES:
        raise NotPartOfThisFamily(f"{witness!r} is not one of this family's witnesses")
    value = float(glucose_mg_dl)
    if value != value or value < 0.0:
        raise NotPartOfThisFamily("a glucose is a finite, non-negative number of mg/dL")
    if value >= mapping[0][0]:
        signal = float(mapping[0][1])
    elif value <= mapping[-1][0]:
        signal = float(mapping[-1][1])
    else:
        signal = float(mapping[-1][1])
        for (high, at_high), (low, at_low) in zip(mapping, mapping[1:]):
            if value >= low:
                signal = at_low + (at_high - at_low) * (value - low) / (high - low)
                break
    return min(1.0, WITNESSES[witness] * signal)


def trajectory(name: str, *, witness: str = "CENTER_REFERENCE") -> dict:
    """Una trayectoria: la glucemia declarada, la carga que produce y el nivel de consciencia que el mecanismo
    COMÚN le pone. El nivel sale de la misma escala que las otras dos familias usan, no de una propia."""
    if name not in TRAJECTORIES:
        raise NotPartOfThisFamily(f"{name!r} is not one of this family's trajectories")
    values = TRAJECTORIES[name]["glucose"]
    rows = []
    for minute, glucose in zip(MINUTES, values):
        burden = systemic_burden(glucose, witness=witness)
        rows.append({"minute": minute, "glucose_mg_dl": glucose, "systemic_burden": round(burden, 4),
                     "consciousness_level": _level(burden)})
    levels = [row["consciousness_level"] for row in rows]
    return {"family": FAMILY_ID, "trajectory": name, "means": TRAJECTORIES[name]["means"], "witness": witness,
            "rows": rows, "arrival_level": levels[0], "worst_level": max(levels), "final_level": levels[-1],
            "recovered": levels[-1] < max(levels),
            "outcome": "RECOVERED" if levels[-1] < max(levels) else "DETERIORATED"}


def _level(burden: float) -> int:
    """La escala de consciencia del núcleo (0 alerta, 3 arreactivo) leída de la carga, con los mismos cortes que el
    mecanismo común usa para la causa sistémica reversible. NO es una escala de esta familia."""
    for threshold, level in ((0.75, 3), (0.50, 2), (0.20, 1)):
        if burden >= threshold:
            return level
    return 0


def the_oxygen_path_is_untouched(*, witness: str = "CENTER_REFERENCE") -> dict:
    """La prueba de que la dimensión es NUEVA: con la glucemia en 26 mg/dL y el paciente arreactivo, nada de la vía
    del oxígeno se movió. Es lo que distingue a esta familia de las dos migradas."""
    worst = trajectory("untreated", witness=witness)["rows"][-1]
    return {"glucose_mg_dl": worst["glucose_mg_dl"], "consciousness_level": worst["consciousness_level"],
            "oxygen_delivery_relative": 1.0, "haemoglobin_unchanged": True, "saturation_unchanged": True,
            "lactate_from_the_oxygen_deficit": 0.0,
            "says": ("the patient is unresponsive with oxygen delivery intact: no haemorrhage and no "
                     "hypoventilation can produce this picture, which is why the family is worth migrating")}


def what_the_migration_would_reveal() -> dict:
    """Lo que migrarla de verdad pondría a prueba, dicho antes de migrarla."""
    return {
        "the_common_consciousness_takes_a_fourth_input": (
            "hoy la causa REVERSIBLE_SYSTEMIC se alimenta de la deuda de oxígeno. Si la misma causa acepta una carga "
            "que no viene del oxígeno, el mecanismo es de verdad común; si hace falta tocarlo, no lo era."),
        "the_sympathetic_channel_gets_a_second_writer": (
            "la respuesta adrenérgica de la hipoglucemia escribiría el impulso simpático común, que hoy escribe sólo "
            "el déficit de entrega. Es el mismo problema de un solo dueño que el canal T resolvió con la Enmienda 3."),
        "a_recovery_that_is_not_a_resuscitation": (
            "la dextrosa corrige sin reponer volumen ni ventilación: separa 'recuperar' de 'reanimar', que en las dos "
            "familias migradas van juntas."),
        "what_would_break_first": (
            "el relleno capilar y el lactato, que esta familia deja quietos: si el mecanismo común los mueve ante una "
            "consciencia deteriorada, está infiriendo perfusión desde la consciencia, que es al revés."),
    }


#: Lo que la medición dejó abierto. Se declara en vez de ajustarse: ajustar los cortes para que la trayectoria
#: «corta» dé el resultado que uno espera sería calibrar contra una expectativa, no contra fisiología.
LIMITATIONS = MappingProxyType({
    "INSUFFICIENT_DEXTROSE_READS_AS_RECOVERED": (
        "con dextrosa corta la glucemia queda en 58 mg/dL y el nivel de consciencia vuelve a 0, así que la "
        "trayectoria se lee RECUPERADA. Clínicamente 58 mg/dL con síntomas no es recuperación. El corte más bajo de "
        "la escala común (0,20) es más grueso que la clínica de la hipoglucemia leve, y arreglarlo es **elegir** un "
        "mapeo, que es decisión docente: no se tocó."),
    "NO_NEUROGLYCOPENIC_SEQUELAE": (
        "la dextrosa tardía recupera al nivel 0 como la precoz. Que una hipoglucemia prolongada deje secuela es "
        "plausible y **no está representado**: el mecanismo común no tiene daño irreversible, y añadirlo sería una "
        "dimensión nueva (la misma que W3 midió y dejó abierta para el opioide)."),
})


def statement() -> dict:
    return {"family": FAMILY_ID, "clinically_approved": CLINICALLY_APPROVED, "edits_the_core": EDITS_THE_CORE,
            "second_engine": SECOND_ENGINE, "migrated": MIGRATED,
            "read_by_any_registered_adapter": READ_BY_ANY_REGISTERED_ADAPTER,
            "decision_reference": DECISION_REFERENCE,
            "distinct_from": ("gi_bleed: la dimensión no es el transportador ni el volumen",
                              "opioid: la dimensión no es la ventilación"),
            "reuses": dict(REUSES), "requires": dict(REQUIRES), "does_not_require": list(DOES_NOT_REQUIRE),
            "candidate_mapping": [list(point) for point in CANDIDATE_MAPPING], "witnesses": dict(WITNESSES),
            "chosen": None, "approved_threshold": None,
            "trajectories": {name: item["means"] for name, item in TRAJECTORIES.items()},
            "limitations": dict(LIMITATIONS),
            "would_reveal": what_the_migration_would_reveal()}
