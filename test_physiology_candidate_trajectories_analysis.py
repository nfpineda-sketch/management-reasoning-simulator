"""Las trayectorias clínicas comparativas de los candidatos de este ciclo, legibles **como pacientes** y no como
parámetros: presión, frecuencia cardíaca, frecuencia respiratoria, saturación, relleno capilar y consciencia, con lo
que cada candidato **diría del cerebro** al lado y rotulado como candidato.

QUÉ ES ESTA CAPA, Y QUÉ NO ES. Es lo que la persona docente pidió revisar: pacientes, no tablas de magnitudes. Sólo
**lee** lo que la trayectoria certificada ya calculó y lo que los candidatos de
`test_physiology_mechanism_choices_analysis.py` leen de ella; no corre ninguna fisiología nueva, no escribe nada, no
persiste, no llama a ninguna IA y ninguna pantalla la importa.

LA HONESTIDAD QUE ESTA CAPA TIENE QUE SOSTENER, Y QUE ESTÁ EN SU PROPIA FORMA. Las constantes vitales de las dos
columnas de una comparación son **las mismas**, dígito a dígito, porque la rampa difusiva no vive en el núcleo y
**ninguna capa ejecutable la lee**: elegir `K1` o `K3` no mueve una presión, una frecuencia ni un nivel de consciencia
de ninguna pantalla. Lo que cambia es **lo que se afirma del cerebro de ese paciente**. Por eso la trayectoria se
presenta con las vitales una sola vez y las dos lecturas al lado, en vez de dos tablas que parecerían dos pacientes.

CÓMO SE LEEN LAS DOS COLUMNAS CEREBRALES.

* **lo que dice la lectura elegida** (`K1`): la rampa lee la extracción que el paciente **realiza**, topada por su
  reserva. Si sube, este candidato afirma que el gradiente difusivo hacia el tejido se está cerrando;
* **lo que dice la lectura descartada** (`K3`): la rampa sólo se mueve con la saturación arterial. Si se queda en 0
  mientras la elegida sube, la diferencia entre las dos **es** la afirmación clínica que `MECH-D1` decide.

Las dos se expresan en la escala de deterioro [0, 1] del propio núcleo y, cuando cruzan uno de sus cortes publicados,
se nombra la categoría **con las palabras del castellano aprobado del simulador** (`language.py`), para que se lea como
un paciente. **Ninguna de esas categorías llega a ninguna pantalla**: son el candidato, y van rotuladas.

LO QUE ESTA CAPA NO HACE. No edita `clinical_core/`, el lector, los baselines, `validation/` ni ningún registro
sellado; no toca ninguna concesión ni instantánea; no amplía ninguna autoridad
(`COMMON_CORE_RUNTIME_AUTHORITY` sigue en `False`); no elige ningún testigo, no calibra nada y no valida nada
clínicamente.
"""
from __future__ import annotations

import functools
from types import MappingProxyType

import test_physiology_decisions_analysis as pd
import test_physiology_mechanism_choices_analysis as mc

LAYER_VERSION = "P4-TRAJ-1"
STATUS = mc.PROVISIONAL
REVIEWED_BY_FACULTY = False
REACHES_ANY_SCREEN = False

#: Las seis columnas que el mandato nombra, en el orden en que una persona clínica las lee. Salen **todas** de la fila
#: derivada del núcleo y ninguna se calcula aquí.
VITALS = ("presion", "fc", "fr", "spo2", "relleno", "consciencia")
#: Las dos que se añaden porque el cuadro de estos pacientes no se entiende sin ellas, y que la etapa 3B ya leía.
EXTRA = ("lactato",)

#: La escalera de consciencia del núcleo, con las palabras del castellano ya aprobado. No se inventa ninguna: se leen
#: de `language.py`, que es donde el simulador las tiene, y una prueba lo comprueba.
LADDER = ("Alert", "Drowsy", "Obtunded", "Unresponsive")

#: Las corridas que ejercitan las elecciones, y **por qué** cada una está aquí. No se eligen por su resultado: son las
#: tres que `MECH-D1` nombra más las dos de la familia con autoridad viva de desarrollo, donde la elección es libre y
#: la lectura de hoy cuenta dos veces.
TRAJECTORIES = MappingProxyType({
    "pulmonary_edema/pulmonary_edema_58m": (
        "el edema que se creyó discriminante y no lo es: las dos lecturas dan el MISMO número en sus 61 minutos, "
        "porque aquí el descenso es de saturación y no de extracción"),
    "pulmonary_embolism/pulmonary_embolism_33f": (
        "la paciente que SÍ separa las dos lecturas sin que ninguna cruce un corte: sin déficit convectivo, con la "
        "saturación cayendo y la extracción subida. Es el paciente de la pregunta clínica"),
    "pulmonary_embolism/pulmonary_embolism_61m": (
        "el paciente que llega con un déficit DECLARADO (entrega 0,34, deuda 20) y en quien la lectura elegida está en "
        "su techo desde el primer minuto: el caso donde la magnitud de la rampa, y no su dirección, queda abierta"),
    "gi_bleed/gi_bleed_57m": (
        "la familia con autoridad viva de desarrollo: con la reserva neutra de 1,0 la elegida y la descartada "
        "coinciden en 0, y la lectura de HOY afirma un déficit difusivo que el déficit efectivo ya lleva"),
    "gi_bleed/gi_bleed_72f": "la segunda del mismo par, con el mismo resultado y otro arribo",
})

#: Los minutos que se muestran. Se declara el paso y no se eligen minutos a dedo: enseñar sólo los minutos donde la
#: diferencia se ve sería exactamente la calibración al resultado deseado que el mandato prohíbe.
STEP_MIN = 10


class NotPartOfThisReview(Exception):
    """Una corrida que este paquete de revisión no representa. Falla cerrado."""


def _spanish(word: str) -> str:
    """La palabra castellana de un nivel de la escalera, leída del castellano **ya aprobado** del simulador.

    `language.OBSERVED_VALUES_ES` es donde el repositorio tiene las cuatro palabras de esta escalera. No se hace una
    sexta copia: una palabra que no esté allí falla cerrado, para que nadie invente un término clínico aquí.
    """
    import language

    if word not in language.OBSERVED_VALUES_ES:
        raise NotPartOfThisReview(f"{word!r} no está en el castellano aprobado del simulador")
    return language.OBSERVED_VALUES_ES[word]


def ladder_word(level: int) -> str:
    """El nivel de consciencia, en la palabra que el simulador ya usa. Fuera de la escalera, falla cerrado."""
    if not isinstance(level, int) or not 0 <= level < len(LADDER):
        raise NotPartOfThisReview(f"{level!r} no es un nivel de la escalera {list(LADDER)}")
    return _spanish(LADDER[level])


def category_word(burden: float) -> str:
    """La categoría que una carga en [0, 1] cruza, con los cortes **publicados** del núcleo y ninguno movido."""
    from clinical_core import systemic_consciousness as scs

    return ladder_word(int(scs.category_index(float(burden))))


@functools.lru_cache(maxsize=None)
def patient_trajectory(family: str, case_id: str, minutes: int = mc.HORIZON_MIN) -> dict:
    """Un paciente, minuto a minuto: sus vitales una vez y las tres lecturas cerebrales al lado.

    Las vitales son las de la fila derivada del núcleo, sin redondeo propio salvo el de presentación clínica (la
    presión y las frecuencias en enteros, el relleno y el lactato con un decimal, que es como una pantalla las
    muestra). Las tres lecturas van sin redondear, porque son el candidato y no la pantalla.
    """
    opened = pd._trajectory(family, case_id, minutes)
    if opened is None:
        raise NotPartOfThisReview(f"{family}/{case_id} no abre con el linaje activo")
    from clinical_core import derived as dv

    runner, trajectory = opened
    anchors, profile = runner.anchors, runner.profile
    rows = []
    for state in trajectory.states:
        row = dv.derive(state, anchors, profile).to_dict()
        reading = pd.ramp_readings(state, anchors, profile)
        rows.append({
            "minuto": int(row["minute"]),
            "presion": (None if row["sbp"] is None else f"{round(float(row['sbp']))}/{round(float(row['dbp']))}"),
            "map": None if row["map"] is None else round(float(row["map"])),
            "fc": None if row["pulse_rate_bpm"] is None else round(float(row["pulse_rate_bpm"])),
            "fr": None if row["respiratory_rate"] is None else round(float(row["respiratory_rate"])),
            "spo2": None if row["spo2"] is None else round(float(row["spo2"])),
            "relleno": None if row["crt_s"] is None else round(float(row["crt_s"]), 1),
            "lactato": None if row["lactate"] is None else round(float(row["lactate"]), 1),
            "consciencia": ladder_word(int(row["consciousness_level"])),
            "elegida": reading[mc.K1_READING],
            "descartada": reading[mc.K3_READING],
            "la_de_hoy": reading[mc.AS_PUBLISHED],
            "extraccion_requerida": reading["required_extraction"],
            "reserva": reading["extraction_reserve"],
        })
    shown = [row for row in rows if row["minuto"] % STEP_MIN == 0 or row["minuto"] in (rows[0]["minuto"],
                                                                                        rows[-1]["minuto"])]
    return {
        "case": f"{family}/{case_id}",
        "why_it_is_here": TRAJECTORIES.get(f"{family}/{case_id}", "no declarada"),
        "minutes": len(rows), "step_min": STEP_MIN,
        "rows": tuple(rows), "shown": tuple(shown),
        "the_vitals_are_the_same_under_either_reading": True,
        "largest_chosen_reading": max(row["elegida"] for row in rows),
        "largest_discarded_reading": max(row["descartada"] for row in rows),
        "largest_reading_of_today": max(row["la_de_hoy"] for row in rows),
        "minutes_the_two_readings_differ": sum(1 for row in rows if row["elegida"] != row["descartada"]),
        "category_the_chosen_reading_reaches": category_word(max(row["elegida"] for row in rows)),
        "category_the_discarded_reading_reaches": category_word(max(row["descartada"] for row in rows)),
        "the_core_consciousness_the_screen_shows": rows[-1]["consciencia"],
        "status": STATUS, "reaches_any_screen": REACHES_ANY_SCREEN,
    }


def patient_lines(family: str, case_id: str, minutes: int = mc.HORIZON_MIN) -> list:
    """El mismo paciente, en líneas de texto que una persona clínica puede leer de corrido."""
    data = patient_trajectory(family, case_id, minutes)
    out = [f"{data['case']} — {data['why_it_is_here']}",
           "  min   PA      PAM  FC   FR  SpO2  relleno  lactato  consciencia   elegida    descartada  la de hoy"]
    for row in data["shown"]:
        out.append(
            f"  {row['minuto']:>3}   {str(row['presion']):>7} {str(row['map']):>4} {str(row['fc']):>3} "
            f"{str(row['fr']):>4} {str(row['spo2']):>5} {str(row['relleno']):>8} {str(row['lactato']):>8}  "
            f"{row['consciencia']:<13} {row['elegida']:<10.6f} {row['descartada']:<11.6f} {row['la_de_hoy']:.6f}")
    out.append(f"  → la pantalla muestra «{data['the_core_consciousness_the_screen_shows']}»; la lectura elegida "
               f"llegaría a «{data['category_the_chosen_reading_reaches']}» y la descartada a "
               f"«{data['category_the_discarded_reading_reaches']}». Ninguna de las dos llega a ninguna pantalla.")
    return out


#: Las tres posiciones del gradiente de volumen con las que `W4` e `Y1` se midieron, y los dos cursos.
REGIONAL_POSITIONS = mc.REGIONAL_POSITIONS


@functools.lru_cache(maxsize=None)
def regional_trajectory(case_id: str = "gi_bleed_57m", position: str = "midpoint") -> dict:
    """El mismo paciente con vasopresor, y lo que **al lecho nutritivo le llega** bajo las dos lecturas del costo.

    Las vitales son las del curso con vasopresor tal como el núcleo lo corre. Las dos columnas de la derecha son el
    candidato: lo que el lecho recibe con el cortocircuito **constante** de `W4` y con el **elegido** -- interacción
    tono x llenado, base 0 y la referencia del propio arribo --. Ninguna de las dos cambia una vital: el costo de
    distribución no está en el núcleo y nada ejecutable lo lee.

    CÓMO **NO** SE LEEN ESTAS DOS COLUMNAS. La elegida sale más alta en todos los minutos y eso **no** significa que el
    paciente esté mejor: significa que la base de `W4` recortaba un 25 % plano desde el minuto 0 y la elegida no
    recorta nada antes de que pase algo. Los dos niveles no son comparables entre sí; lo comparable es la **forma**, y
    el número que decide es la pérdida frente al curso **sin tratar**, que está en `regional_choice` y no aquí.
    """
    from clinical_core import derived as dv
    import test_core_filling_dependent_shunt as y1
    import test_core_regional_perfusion as w4

    if position not in REGIONAL_POSITIONS:
        raise NotPartOfThisReview(f"{position!r} no es una de {list(REGIONAL_POSITIONS)}")
    trajectory, anchors, profile = y1._course_rows(case_id, position, "vasopressor")
    arrival = float(dv.preload_position(trajectory.states[0], anchors, profile))
    rows = []
    for row in trajectory.derived():
        state = trajectory.states[int(row.minute)]
        filling = float(dv.preload_position(state, anchors, profile))
        constant = w4.fraction(float(state.T), gain=0.35, shunt=y1.BASE_SHUNT)
        chosen_shunt = y1.shunt_from_tone_and_filling(float(state.T), filling, witness="CENTER_REFERENCE",
                                                      base=0.0, full_enough=arrival)
        chosen = w4.fraction(float(state.T), gain=0.35, shunt=chosen_shunt)
        plain = row.to_dict()
        rows.append({
            "minuto": int(row.minute),
            "presion": (None if plain["sbp"] is None else f"{round(float(plain['sbp']))}/{round(float(plain['dbp']))}"),
            "fc": None if plain["pulse_rate_bpm"] is None else round(float(plain["pulse_rate_bpm"])),
            "fr": None if plain["respiratory_rate"] is None else round(float(plain["respiratory_rate"])),
            "spo2": None if plain["spo2"] is None else round(float(plain["spo2"])),
            "relleno": None if plain["crt_s"] is None else round(float(plain["crt_s"]), 1),
            "consciencia": ladder_word(int(plain["consciousness_level"])),
            "llenado": round(filling, 4),
            "al_lecho_constante": round(float(row.delivery_rel) * constant, 6),
            "al_lecho_elegido": round(float(row.delivery_rel) * chosen, 6),
        })
    shown = tuple(row for row in rows if row["minuto"] % 20 == 0 or row["minuto"] == rows[-1]["minuto"])
    return {
        "case_id": case_id, "position": position, "arrival_filling": round(arrival, 4),
        "minutes": len(rows), "rows": tuple(rows), "shown": shown,
        "the_vitals_are_the_same_under_either_reading": True,
        "status": STATUS, "reaches_any_screen": REACHES_ANY_SCREEN,
    }


def regional_lines(case_id: str = "gi_bleed_57m") -> list:
    """Las tres posiciones del gradiente, una debajo de otra, para que se lean como tres pacientes del mismo caso."""
    out = [f"{case_id} con norepinefrina, en los tres llenados del gradiente de volumen",
           "  (las dos columnas de la derecha NO son comparables en nivel: la base de W4 recorta un 25 % plano desde "
           "el minuto 0 y la elegida no recorta nada antes de que pase algo. Lo comparable es la forma, y la pérdida "
           "frente al curso sin tratar va aparte)"]
    for position in REGIONAL_POSITIONS:
        data = regional_trajectory(case_id, position)
        out.append(f"  {position} (llegada {data['arrival_filling']}):")
        out.append("    min   PA      FC   FR  SpO2  relleno  consciencia   llenado  al lecho (W4)  al lecho (elegido)")
        for row in data["shown"]:
            out.append(
                f"    {row['minuto']:>3}   {str(row['presion']):>7} {str(row['fc']):>3} {str(row['fr']):>4} "
                f"{str(row['spo2']):>5} {str(row['relleno']):>8}  {row['consciencia']:<13} "
                f"{row['llenado']:>7.4f}  {row['al_lecho_constante']:>13.6f}  {row['al_lecho_elegido']:>17.6f}")
    return out


@functools.lru_cache(maxsize=None)
def review_package(minutes: int = mc.HORIZON_MIN) -> dict:
    """El paquete entero de trayectorias comparativas, para que una prueba lo recalcule y un documento lo cite."""
    patients = {}
    for key in TRAJECTORIES:
        family, case_id = key.split("/")
        patients[key] = patient_trajectory(family, case_id, minutes)
    regional = {position: regional_trajectory("gi_bleed_57m", position) for position in REGIONAL_POSITIONS}
    return {
        "layer_version": LAYER_VERSION, "status": STATUS,
        "patients": patients, "regional": regional,
        "patients_where_the_two_readings_differ": tuple(sorted(
            key for key, row in patients.items() if row["minutes_the_two_readings_differ"] > 0)),
        "patients_where_the_reading_of_today_is_the_largest": tuple(sorted(
            key for key, row in patients.items()
            if row["largest_reading_of_today"] > row["largest_chosen_reading"])),
        "reviewed_by_faculty": REVIEWED_BY_FACULTY,
        "reaches_any_screen": REACHES_ANY_SCREEN,
    }


def report(minutes: int = mc.HORIZON_MIN) -> str:
    """Las cinco trayectorias y el gradiente regional, en texto."""
    lines = ["TRAYECTORIAS CLÍNICAS COMPARATIVAS — candidatos experimentales, sin autoridad y sin revisión docente", ""]
    for key in TRAJECTORIES:
        family, case_id = key.split("/")
        lines.extend(patient_lines(family, case_id, minutes))
        lines.append("")
    lines.extend(regional_lines())
    return "\n".join(lines)


if __name__ == "__main__":                                              # pragma: no cover - lectura a mano
    print(report())
