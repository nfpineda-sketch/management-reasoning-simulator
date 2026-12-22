"""Las trayectorias comparativas de la consolidación: **un paciente completo por familia**, con las siete cantidades y
las cuatro lecturas candidatas al lado. Es lo que la persona docente pidió revisar, y no se le pide ninguna magnitud
aislada.

QUÉ ES ESTA CAPA. Sólo lectura, fuera del núcleo, apagada por omisión y sin llegar a ninguna pantalla. Las constantes
vitales son las de la trayectoria certificada tal como está publicada: **esta capa no calcula fisiología**, lee la que
ya existe. Las palabras del castellano salen del castellano **ya aprobado** del simulador (`language`), por los
ayudantes que el paquete de revisión anterior ya tiene: no se hace una copia nueva de ninguna escalera.

CÓMO SE LEEN LAS TABLAS, Y CÓMO **NO**. Las vitales de un paciente son **las mismas** cualquiera que sea la lectura
candidata que se elija, dígito a dígito, porque ninguna capa ejecutable lee la rampa difusiva. Por eso van **una sola
vez** y las lecturas al lado. Lo que cambia entre columnas es **lo que se afirma del cerebro de ese paciente**, y eso
es exactamente la decisión que se somete a revisión.

LO QUE ESTE PAQUETE NO ES. **Ninguna persona docente ha leído ninguna de estas trayectorias** y el paquete lo dice de
sí mismo (`REVIEWED_BY_FACULTY = False`). No está registrado en el almacén de ninguna revisión, no cuenta para ninguna
retención y no sustituye ninguna lectura humana.
"""
from __future__ import annotations

import functools
from types import MappingProxyType

import test_physiology_candidate_trajectories_analysis as tr
import test_physiology_common_mechanisms_analysis as cm
import test_physiology_decisions_analysis as pd

LAYER_VERSION = "P5-TRAJ-COMMON-1"
STATUS = cm.PROVISIONAL
REVIEWED_BY_FACULTY = False
REACHES_ANY_SCREEN = False
#: Los minutos que se enseñan, declarados **de antemano**: cada 10. Enseñar sólo donde la diferencia se ve sería la
#: calibración al resultado deseado que el mandato prohíbe.
STEP_MIN = tr.STEP_MIN


class NotPartOfThisPackage(Exception):
    """Una familia o un caso que este paquete no representa. Falla cerrado."""


#: UNA POR FAMILIA, y por qué está cada una. La quinta **no tiene** corrida certificada y por eso no tiene tabla: su
#: lugar en el paquete es ser el control de que la consciencia no cuelga sólo del oxígeno.
PACKAGE = MappingProxyType({
    "hemorragia digestiva": {
        "case": "gi_bleed/gi_bleed_57m",
        "why": ("la familia con autoridad viva de desarrollo. Está aquí porque es donde la consolidación duele: su "
                "perfil deja **inertes** dos de los cuatro canales de compensación, y las dos salidas de `F-2` son "
                "excluyentes"),
        "what_to_review": ("si una persona con una hemorragia digestiva y una PAM de 54 debe tener cero reserva de "
                           "extracción -- y por tanto deuda y lactato -- o la reserva de las otras cinco familias "
                           "-- y por tanto ninguna de las dos cosas --. No hay un punto intermedio"),
    },
    "síndrome coronario agudo": {
        "case": "acs/acs_70f_left_main",
        "why": ("llega con un déficit declarado -- entrega 0,34 y deuda 20 -- y con la reserva de extracción **ya "
                "agotada** en el minuto 0. Está aquí porque es el paciente en el que la lectura publicada satura"),
        "what_to_review": ("si un paciente que llega extrayendo 2,5 veces lo normal y con el consumo NO cubierto "
                           "debe leerse en la categoría cerebral más profunda desde el primer minuto, mientras la "
                           "pantalla lo muestra Alerta"),
    },
    "embolia pulmonar": {
        "case": "pulmonary_embolism/pulmonary_embolism_33f",
        "why": ("es **la** paciente de la pregunta: cubre su demanda, le queda el 89 % de su reserva, y la lectura "
                "publicada le pone carga cerebral en 60 de sus 61 minutos. Es la frase del encargo, en una persona"),
        "what_to_review": ("si esta mujer de 33 años, con la presión casi intacta, la saturación en 86 y la demanda "
                           "CUBIERTA, tiene una consecuencia cerebral añadida por estar extrayendo más oxígeno del "
                           "normal. La lectura publicada dice que sí; la elegida dice que no"),
    },
    "intoxicación por opioides": {
        "case": "opioid/opioid_67f",
        "why": ("ejercita **cero** de las siete cantidades: entrega 1,0, extracción normal, déficit 0, deuda 0 en los "
                "61 minutos. Está aquí precisamente por eso"),
        "what_to_review": ("que una paciente que la pantalla lleva a Obnubilado sin mover una sola de las siete "
                           "cantidades del oxígeno es coherente: su consciencia la fija el estado neurológico "
                           "primario, y ninguna lectura candidata tiene nada que decir de ella"),
    },
    "hipoglucemia": {
        "case": None,
        "why": ("no tiene corrida certificada: es una familia de **desarrollo** sin adaptador registrado. Está en el "
                "paquete sin tabla, como control"),
        "what_to_review": ("que un paciente arreactivo con la entrega de oxígeno intacta existe, y que por tanto la "
                           "consciencia no puede colgar sólo de las siete cantidades del oxígeno"),
    },
})


@functools.lru_cache(maxsize=None)
def patient(label: str, minutes: int = cm.HORIZON_MIN) -> dict:
    """Un paciente completo: sus vitales una vez, las siete cantidades y las cuatro lecturas candidatas al lado."""
    if label not in PACKAGE:
        raise NotPartOfThisPackage(f"{label!r} no es una de las cinco familias del encargo")
    entry = PACKAGE[label]
    if entry["case"] is None:
        raise NotPartOfThisPackage(f"{label!r} no tiene corrida certificada: va en el paquete sin tabla")
    family, case_id = entry["case"].split("/")
    opened = pd._trajectory(family, case_id, minutes)
    if opened is None:
        raise NotPartOfThisPackage(f"{entry['case']!r} no se abre por los adaptadores certificados")
    runner, trajectory = opened
    anchors, profile = runner.anchors, runner.profile
    derived = {int(row.minute): row for row in trajectory.derived()}
    rows = []
    for state in trajectory.states:
        row = derived[int(state.minute)]
        quantities = cm.seven_quantities(state, anchors, profile)
        readings = cm.f1_readings(state, anchors, profile)
        rows.append({
            "minuto": int(state.minute),
            # Las vitales, con el redondeo de presentación clínica que una pantalla ya usa.
            "presion": f"{int(round(float(row.sbp)))}/{int(round(float(row.dbp)))}",
            "pam": int(round(float(row.map))),
            "fc": int(round(float(row.pulse_rate_bpm))),
            "fr": int(round(float(row.respiratory_rate))),
            "spo2": int(round(float(row.spo2))),
            "relleno": round(float(row.crt_s), 1),
            "lactato": round(float(row.lactate), 1),
            "consciencia": tr.ladder_word(int(row.consciousness_level)),
            # Las siete cantidades, en su unidad y sin mezclarlas.
            "demanda": quantities[cm.DEMAND],
            "entrega": quantities[cm.DELIVERY],
            "extraccion_utilizada": quantities[cm.USED],
            "reserva_disponible": quantities[cm.AVAILABLE],
            "agotamiento": quantities[cm.EXHAUSTION],
            "deficit_efectivo": quantities[cm.DEFICIT],
            "carga_reversible": quantities[cm.REVERSIBLE_LOAD],
            "compensando_con_margen": quantities["compensating_with_margin"],
            # Las cuatro lecturas candidatas.
            "H0_la_publicada": readings[cm.H0_AS_CHOSEN],
            "H1_suelo_compensado": readings[cm.H1_COMPENSATED_FLOOR],
            "H2_la_elegida": readings[cm.H2_AGGRAVATES_NEVER_INITIATES],
            "H3_control_negativo": readings[cm.H3_EXHAUSTION_IS_THE_BURDEN],
            "margen_difusivo_gastado": readings["spent_diffusive_margin"],
        })
    shown = [row for row in rows
             if row["minuto"] % STEP_MIN == 0 or row["minuto"] in (rows[0]["minuto"], rows[-1]["minuto"])]
    compensating = sum(1 for row in rows if row["compensando_con_margen"])
    burdened = sum(1 for row in rows
                   if row["compensando_con_margen"] and (row["H0_la_publicada"] or 0.0) > 0.0)
    return {
        "label": label,
        "case": entry["case"],
        "why_it_is_here": entry["why"],
        "what_to_review": entry["what_to_review"],
        "minutes": len(rows),
        "step_min": STEP_MIN,
        "rows": tuple(rows),
        "shown": tuple(shown),
        "extraction_reserve": float(profile.oxygen_extraction_reserve),
        "deficit_to_tone_gain": float(profile.deficit_to_tone_gain),
        "compensating_with_margin": compensating,
        "burdened_while_compensating_by_the_published_reading": burdened,
        # Cuántas de las siete ejercita este paciente: se **lee** del censo, no se vuelve a contar aquí.
        "quantities_exercised": cm.the_seven_are_seven(minutes)["per_run"][entry["case"]]["quantities_exercised"],
        "quantities_with_nothing_to_read": tuple(
            name for name in cm.SEVEN
            if cm.the_seven_are_seven(minutes)["per_run"][entry["case"]]["moved"][name] == 0),
        "the_vitals_are_the_same_under_every_reading": True,
        "status": STATUS,
        "reviewed_by_faculty": REVIEWED_BY_FACULTY,
        "reaches_any_screen": REACHES_ANY_SCREEN,
    }


@functools.lru_cache(maxsize=None)
def hypoglycaemia_control() -> dict:
    """La quinta familia, **sin tabla**, con su razón y su número: el control del paquete."""
    row = cm.the_five_families()["families"]["hipoglucemia"]
    entry = PACKAGE["hipoglucemia"]
    return {
        "label": "hipoglucemia",
        "case": None,
        "why_it_is_here": entry["why"],
        "what_to_review": entry["what_to_review"],
        "why_no_table": row["why_not"],
        "oxygen_path_untouched": row["oxygen_path_untouched"],
        "quantities_with_nothing_to_read": row["quantities_with_nothing_to_read"],
        "status": STATUS,
        "reviewed_by_faculty": REVIEWED_BY_FACULTY,
    }


@functools.lru_cache(maxsize=None)
def review_package(minutes: int = cm.HORIZON_MIN) -> dict:
    """El paquete entero: las cuatro familias con tabla, la quinta sin ella, y lo que cada una somete a revisión."""
    patients = {label: patient(label, minutes) for label, entry in PACKAGE.items() if entry["case"] is not None}
    return {
        "layer_version": LAYER_VERSION,
        "status": STATUS,
        "families": len(PACKAGE),
        "with_a_table": tuple(sorted(patients)),
        "without_a_table": tuple(sorted(label for label, entry in PACKAGE.items() if entry["case"] is None)),
        "patients": patients,
        "control": hypoglycaemia_control(),
        "total_compensating_with_margin": sum(row["compensating_with_margin"] for row in patients.values()),
        "total_burdened_while_compensating": sum(
            row["burdened_while_compensating_by_the_published_reading"] for row in patients.values()),
        "reviewed_by_faculty": REVIEWED_BY_FACULTY,
        "reaches_any_screen": REACHES_ANY_SCREEN,
        "no_isolated_magnitude_is_asked_for": True,
    }
