"""P11-06: **los efectos del control definitivo de la fuente**, campo por campo y con su procedencia.

QUÉ FALTABA. P11-03 trajo al laboratorio el **registro** del control de la fuente —cuándo ocurrió, qué parte de la
fuente queda, cuánto se perdía por minuto antes y después—, porque **ningún observable derivado lo publica**. Lo que
ese registro no dice es lo que el mandato del 2026-12-29 pone como prioridad: **qué cambió en el paciente** cuando el
control ocurrió.

POR QUÉ NO BASTA CON MIRAR LA PENDIENTE. Dentro de una sola corrida la pendiente de la presión alrededor del minuto
del control lleva dentro la reanimación que corría a la vez —en estos dos casos la hemostasia sólo es alcanzable
**con** sangre corriendo, porque es la regla heredada la que decide el procedimiento—, de modo que atribuirle al
control lo que la pendiente hace sería inventar. Las pendientes se publican igual, y se dicen **como pendientes**.

CÓMO SE MIDE EL EFECTO, SIN INVENTAR NADA. La capa declarada repite **el mismo insumo capturado**, por la **misma**
primitiva única, con el contribuidor de la hemostasia **quitado** de la lista, y compara las dos corridas
(`ShadowSession.source_control_effect`, pedida **por atributo**: este paquete no importa la capa). Es la referencia
que el cierre de la etapa 5 ya había declarado para medir el control —«el desenlace fallido en el mismo minuto, que
comparte exactamente la misma reanimación»—, con la misma llegada, el mismo perfil, las mismas órdenes y los mismos
minutos. **Está medido** que el curso contrafactual no es un modelo del curso sin control: reproduce hasta el último
dígito el que produce el mismo encuentro jugado sin la interconsulta de gastroenterología.

LA PROCEDENCIA ES LA MISMA DEL PANEL, NO UNA SEGUNDA. Las filas de los diecisiete campos **reusan**
`bedside.FIELDS`: la clase de procedencia, la cantidad que el núcleo publica, el porqué y el redondeo salen de allí,
no se vuelven a declarar aquí, y un campo que el núcleo no produce —o que **se niega** a producir para este perfil—
dice exactamente lo mismo que dice en el panel. Lo único que esta capa añade son las filas de **la fuente**, que
ninguna celda del panel publica.

LA FRONTERA DE DESARROLLO, LITERAL Y DENTRO DEL DATO. Controlar la fuente **nunca** significa paciente curado,
sangrado detenido, manejo completo ni alta segura. El texto es el ya publicado (`session.SOURCE_CONTROL_IS_NOT`), se
lee de allí y viaja **dentro** de la lectura, no en un comentario.

LOS CINCO DESENLACES, Y CUÁL DE ELLOS SE PUEDE VER AQUÍ. El procedimiento tiene cinco desenlaces declarados y este
laboratorio puede mostrar **uno**. Los otros cuatro **no tienen observable que el laboratorio pueda mostrar**, y la
razón está medida, no supuesta: el módulo de enfermedad del núcleo certificado lleva **una** fracción residual
constante por caso, de modo que un desenlace con otra fracción, o con dos cambios de fracción, no cabe en él; el
calendario por minuto que sí los produce vive en una capa de **sólo desarrollo** detrás de **su propia compuerta**,
que este laboratorio **no nombra, no lee y no importa**, y cablearla exige antes una revisión docente que no está
hecha. Aquí se dice; no se inventa.

QUÉ NO HACE. No calcula ninguna cantidad fisiológica, no elige ni calibra ninguna magnitud, no toca el perfil ni las
anclas del adaptador registrado, no escribe en ningún estado, no amplía ninguna autoridad y no cambia lo que ve el
residente. **Ninguna persona docente ha revisado ninguna trayectoria de este laboratorio.**
"""
from __future__ import annotations

from typing import Any, Mapping

import source_control_outcomes as outcomes

from . import bedside

#: El grupo propio de las filas de la fuente. Los otros tres son los del panel y se reusan de `bedside`.
SOURCE = "the_source"

#: Lo que el laboratorio añade al panel: las cantidades del propio sangrado, que **ninguna** celda del panel
#: publica. Cada una dice de dónde sale su número, igual que un campo del panel; la cantidad es la que la capa
#: declarada publica para ese minuto, con **su** nombre, y aquí no se renombra ni se calcula.
#:
#: NO LLEVAN REDONDEO COPIADO, y se dice: el redondeo del panel se copia del motor heredado porque es el número que
#: un residente leería, y **ningún residente lee** ninguna de estas cuatro. Se muestran como el núcleo las produjo.
SOURCE_FIELDS = (
    bedside.Field("source_shed_ml", "Blood shed from the source", "mL", SOURCE, "state:blood.shed_ml",
                  bedside.FROM_THE_CORE,
                  "the shared blood ledger's own total: it only grows, so it is the one channel where the control "
                  "of the bleeding can be read without the resuscitation mixed into it"),
    bedside.Field("source_bleeding_fraction", "Share of the source still bleeding", "share", SOURCE,
                  "state:disease.gi_haemorrhage.bleeding_fraction", bedside.FROM_THE_CORE,
                  "the disease module's own record of itself: the share of its untreated rate that is still "
                  "running. 1.0 untreated, and after a haemostasis the residual share the case declares"),
    bedside.Field("source_controlled_at", "Minute the source was controlled", "min", SOURCE,
                  "state:disease.gi_haemorrhage.controlled_at", bedside.FROM_THE_CORE,
                  "the same record: the minute the core first heard the haemostasis. Empty means the source was "
                  "never controlled in this run, which is not the same as a record that did not travel"),
    bedside.Field("circulating_volume_ml", "Circulating volume", "mL", SOURCE, "state:V", bedside.FROM_THE_CORE,
                  "the volume state channel. It is where the blood that was not shed stays, and the core's own "
                  "accounting makes the two numbers equal: the identity is checked, not assumed"),
)

#: Los diecisiete del panel, en su orden, más las cuatro de la fuente.
FIELDS = tuple(bedside.FIELDS) + SOURCE_FIELDS
FIELD_KEYS = tuple(field.key for field in FIELDS)

#: LOS CINCO DESENLACES DEL PROCEDIMIENTO, **leídos** y no copiados.
#: *[2027-01-01, `TD-3201`: hasta hoy esta tupla era una **copia** de los nombres de dos arneses, con una prueba que
#: exigía que la copia no se desviara, porque los arneses `test_*` no son importables desde un paquete de la
#: aplicación. `source_control_outcomes` es la capa importable que `docs/PHASE13_GI_SOURCE_CONTROL_REACH.md` §6
#: declaró como el siguiente entregable de esta línea, y no importa nada del repositorio, así que esto pasa a ser una
#: lectura: los nombres, los calendarios y las clases de procedencia salen de un solo sitio. Leer el **calendario** no
#: es correr el estudio: la compuerta sigue sin nombrarse aquí y ninguna celda del panel cambia.]*
THE_FIVE_OUTCOMES = outcomes.OUTCOME_NAMES
#: El calendario de cada desenlace, leído de la misma capa: `((minuto desde la hemostasia, fracción), ...)`. Es lo
#: que vuelve decible la diferencia entre control completo, parcial, fallido y resangrado **sin** que este
#: laboratorio elija ninguna magnitud: las fracciones vienen declaradas con su clase de procedencia.
THE_SCHEDULE_OF_EACH = {name: outcomes.schedule_of(name) for name in THE_FIVE_OUTCOMES}
#: Y la forma de cada uno, en una línea, de la misma capa.
THE_SHAPE_OF_EACH = dict(outcomes.OUTCOME_SHAPE)
#: El único que este laboratorio puede mostrar, y por qué: el módulo de enfermedad del núcleo certificado aplica la
#: fracción residual que el caso declara, y en los dos casos de esta familia es **0,1**, que es exactamente la
#: fracción del desenlace exitoso. **Medido**, no supuesto (`test_candidate_lab_source_effect.py`).
THE_ONE_THE_LAB_CAN_SHOW = "SUCCESSFUL_HAEMOSTASIS"
#: Por qué los otros cuatro no tienen observable aquí. Cada motivo es estructural y ninguno se arregla con una
#: orden del residente: son los que **no caben** en el módulo del núcleo certificado.
WHY_THE_OTHER_FOUR_HAVE_NO_OBSERVABLE = {
    "PARTIAL_HAEMOSTASIS": "it needs a residual share other than the one the case declares, and the certified "
                           "core's disease module carries ONE constant share per case. Choosing another share is "
                           "choosing a magnitude, which this lab does not do",
    "FAILED_HAEMOSTASIS": "the same: it needs the share to stay at 1.0 after a haemostasis the core heard. A run "
                          "where the haemostasis never happened looks identical in the blood ledger, and a "
                          "procedure that never happened is not a procedure that failed",
    "REBLEEDING_AFTER_HAEMOSTASIS": "it needs the share to go back UP at a declared minute, and nothing in the "
                                    "certified module can raise it again: once controlled, controlled",
    # *[2027-01-01, `TD-3201`: este motivo decía que el calendario «existe sólo en una capa de sólo desarrollo
    # detrás de su propia compuerta, que este laboratorio no lee». La mitad de esa frase dejó de ser cierta: el
    # calendario vive ahora en una capa **importable** y este laboratorio **sí** lo lee (`THE_SCHEDULE_OF_EACH`). Lo
    # que sigue entero es el motivo estructural, y es el que se dice.]*
    "REBLEEDING_THEN_REPEAT_HAEMOSTASIS": "it needs TWO changes of the share, which is why it did not fit the "
                                          "earlier shape at all. The per-minute schedule is now readable here, and "
                                          "reading it is not running it: the certified module still carries one "
                                          "constant share, and wiring the schedule to a run is a faculty decision",
}
OUTCOMES_READ_FROM = ("source_control_outcomes.OUTCOME_NAMES, OUTCOME_SHAPE and schedule_of: the importable layer "
                      "that declares the five once. This lab reads the declaration; it does not run the study and "
                      "does not name its gate")
#: Y lo que mostrar el desenlace exitoso **no** autoriza.
SHOWING_ONE_OUTCOME_IS_NOT = (
    "that this lab runs the five outcomes, that the per-minute schedule is wired anywhere, or that the "
    "gastroenterology door of the live page has been reviewed. It has not: wiring the redesign or the five "
    "outcomes anywhere is a faculty decision that is not taken here")


def _what_control_does_not_mean() -> str:
    """La frontera de desarrollo, leída de donde ya está declarada. No se reescribe aquí."""
    from .session import SOURCE_CONTROL_IS_NOT
    return SOURCE_CONTROL_IS_NOT


def _quantity_of(field: bedside.Field) -> str | None:
    """El nombre con el que la capa declarada publica la cantidad de este campo, o `None` si no publica ninguna.

    Se deriva del propio campo (`Field.core`), no de una segunda tabla: el puente de nombres ya está declarado una
    vez, en `bedside`, y duplicarlo aquí sería la segunda versión que se desvía.
    """
    if field.core is None:
        return None
    name = str(field.core)
    # *[`TD-1050`, 2026-12-31: aquí había UNA línea que quitaba sólo `state:`, escrito a mano. El laboratorio creció
    # después tres prefijos más --`gas:` (P11-02), `label:` (P13-03, P13-05) y `setting:` (P14-01)--, y esta capa
    # siguió sin conocerlos: una clave prefijada nunca coincide con el nombre con que la capa declarada publica la
    # cantidad, así que la celda decía «no publicó serie para esta cantidad» AUNQUE la publicara. Medido sobre el par
    # de la hemorragia digestiva: le pasaba a `respiratory_support` (`setting:fio2`), cuya serie `fio2` sí viaja --un
    # enunciado falso en un panel que alguien revisa--. Es el mismo defecto que `TD-1004` cerró en la matriz, y aquí
    # se cierra igual: los prefijos se LEEN de `bedside`, no se escriben aquí. Si el laboratorio añade uno, esta capa
    # lo quita sin tocarse.
    # El `label:` es el caso aparte, y no se resuelve aquí: esa clave NO nombra una cantidad que la capa publique
    # --nombra la **palabra**, y el número que esa palabra traduce se llama de otro modo (`consciousness_level`,
    # `crt_s`)--. Hacer que el panel compare ese número exige el puente palabra -> número, que esta capa no tiene y
    # que no se inventa: **decisión de diseño del laboratorio, nombrada y no tomada aquí** (el precedente de cómo se
    # mide está en `TD-1004`, con una sonda al constructor de etiquetas).]*
    for prefix in (bedside.STATE_PREFIX, bedside.GAS_PREFIX, bedside.SETTING_PREFIX):
        if name.startswith(prefix):
            return name[len(prefix):]
    return None if name.startswith(bedside.LABEL_PREFIX) else name


def the_five_outcomes() -> dict:
    """Los cinco desenlaces, cuál se puede ver aquí y por qué los otros cuatro no. Nunca lanza."""
    return {
        "the_five": list(THE_FIVE_OUTCOMES),
        "the_one_this_lab_can_show": THE_ONE_THE_LAB_CAN_SHOW,
        "the_four_with_no_observable_here": {name: reason for name, reason
                                            in sorted(WHY_THE_OTHER_FOUR_HAVE_NO_OBSERVABLE.items())},
        "read_from": OUTCOMES_READ_FROM,
        "showing_one_is_not": SHOWING_ONE_OUTCOME_IS_NOT,
        # Lo que la capa importable añade: la forma de cada desenlace y su calendario, que es lo que vuelve decible
        # la diferencia entre control completo, parcial, fallido y resangrado sin elegir ninguna magnitud aquí.
        "the_shape_of_each": dict(THE_SHAPE_OF_EACH),
        "the_schedule_of_each": {name: [list(item) for item in plan]
                                 for name, plan in sorted(THE_SCHEDULE_OF_EACH.items())},
        "why_none_of_them_is_the_patients": list(outcomes.authority_problems()),
        "an_outcome_is_not": list(outcomes.WHAT_AN_OUTCOME_IS_NOT),
    }


def panel(reading: Mapping | None) -> dict:
    """Los efectos del control de la fuente, campo por campo y con su procedencia. Nunca lanza.

    `reading` es lo que la capa declarada devolvió (`ShadowSession.source_control_effect`). Cada fila dice qué
    cantidad del núcleo compara, con qué clase de procedencia, el valor con el control y sin él, y —lo que importa
    para quien revisa— **si la diferencia se ve en el número que un residente leería**, que no es lo mismo que si
    el núcleo separa: el redondeo del panel es el del motor heredado y una separación por debajo de él no se ve.
    Un campo que el núcleo no produce, o que **se niega** a producir para este perfil, dice eso y **no** se rellena.
    """
    said = dict(reading or {})
    quantities = dict(said.get("quantities") or {})
    controlled = said.get("controlled_at")
    rows = []
    for field in FIELDS:
        name = _quantity_of(field)
        row = {
            "key": field.key, "label": field.label, "units": field.units, "group": field.group,
            "provenance": field.provenance, "core_key": field.core, "quantity": name,
            "why": field.why, "rounding": bedside.ROUNDING.get(field.key),
            "with_the_control": None, "without_the_control": None, "difference": None,
            "the_reader_sees_with_the_control": None, "the_reader_sees_without_the_control": None,
            "the_reader_sees_a_difference": False, "separates_in_the_core": False,
            "first_minute_this_quantity_separates": None, "largest_absolute_difference": None,
            "minute_of_the_largest_difference": None,
            "per_minute_before_the_control": None, "per_minute_after_the_control": None,
            "nothing_to_compare_because": None,
        }
        if field.provenance in (bedside.NOT_PRODUCED, bedside.REFUSED_FOR_THIS_PROFILE):
            row["nothing_to_compare_because"] = field.why
            rows.append(row)
            continue
        if name is None or name not in quantities:
            # `TD-1050`: para un campo de etiqueta la razón es OTRA y decirla mal sería el mismo enunciado falso que
            # se acaba de reparar arriba: la capa sí publica el número, lo que no publica es una serie de la palabra.
            row["nothing_to_compare_because"] = (
                "this field is a WORD and the declared layer publishes the core NUMBER it translates under another "
                "name, so there is no series of the label itself to compare: whether this panel should compare that "
                "number is a lab design decision, named and not taken"
                if field.core and str(field.core).startswith(bedside.LABEL_PREFIX) else
                "the declared layer published no series for this quantity in this run: the cell is empty because "
                "the reading is missing, not because the control changed nothing")
            rows.append(row)
            continue
        measured = dict(quantities[name])
        with_control = measured.get("with_the_control_at_the_last_minute")
        without_control = measured.get("without_the_control_at_the_last_minute")
        shown_with = bedside._round(field.key, with_control)
        shown_without = bedside._round(field.key, without_control)
        row.update({
            "with_the_control": with_control, "without_the_control": without_control,
            "difference": measured.get("difference_at_the_last_minute"),
            "the_reader_sees_with_the_control": shown_with,
            "the_reader_sees_without_the_control": shown_without,
            "the_reader_sees_a_difference": shown_with != shown_without,
            "separates_in_the_core": bool(measured.get("separates")),
            "first_minute_this_quantity_separates": measured.get("first_minute_this_quantity_separates"),
            "largest_absolute_difference": measured.get("largest_absolute_difference"),
            "minute_of_the_largest_difference": measured.get("minute_of_the_largest_difference"),
            "per_minute_before_the_control": measured.get("per_minute_before_the_control"),
            "per_minute_after_the_control": measured.get("per_minute_after_the_control"),
        })
        rows.append(row)
    seen = [row for row in rows if row["the_reader_sees_a_difference"]]
    quiet = [row for row in rows if row["separates_in_the_core"] and not row["the_reader_sees_a_difference"]]
    return {
        "record_type": "CANDIDATE_PHYSIOLOGY_LAB_SOURCE_EFFECT",
        "controlled_at": controlled,
        "refused": said.get("refused"),
        "why": said.get("why"),
        "rows": rows,
        "fields": len(FIELDS),
        "the_reader_sees_a_difference_in": [row["key"] for row in seen],
        "the_core_separates_but_the_reader_does_not_see_it_in": [row["key"] for row in quiet],
        "nothing_separates_in": [row["key"] for row in rows
                                 if row["quantity"] is not None and not row["separates_in_the_core"]
                                 and row["nothing_to_compare_because"] is None],
        "blood_not_shed_ml": said.get("blood_not_shed_ml"),
        "the_volume_identity": said.get("the_volume_identity"),
        "identical_before_the_control": said.get("identical_before_the_control"),
        "first_minute_they_differ": said.get("first_minute_they_differ"),
        "counterfactual": said.get("counterfactual"),
        "is_not": said.get("is_not"),
        "is_not_the_failed_outcome": said.get("is_not_the_failed_outcome"),
        "the_five_outcomes": the_five_outcomes(),
        "what_control_does_not_mean": _what_control_does_not_mean(),
        "rounding_provenance": bedside.ROUNDING_PROVENANCE,
    }


def presentation_problems(record: Any) -> list:
    """Por qué estos efectos no se pueden enseñar. Vacío = se pueden. Cada motivo basta por sí solo.

    Es la compuerta del lado de la PRESENTACIÓN, igual que la del panel: impide que una fila enseñe una diferencia
    de un campo que el núcleo no produce, que la frontera de desarrollo se pierda por el camino, y que una lectura
    que no se pudo hacer se enseñe como si el control no hubiera cambiado nada.
    """
    problems: list = []
    if not isinstance(record, dict):
        return ["the source-effect reading is not a record"]
    if record.get("record_type") != "CANDIDATE_PHYSIOLOGY_LAB_SOURCE_EFFECT":
        problems.append("the reading does not say what it is")
    if not str(record.get("what_control_does_not_mean") or "").strip():
        problems.append("the development boundary does not travel inside the reading")
    if str(record.get("what_control_does_not_mean") or "") != _what_control_does_not_mean():
        problems.append("the development boundary is not the published one, word for word")
    rows = record.get("rows")
    if not isinstance(rows, (list, tuple)):
        return problems + ["the reading has no rows"]
    if [str((row or {}).get("key")) for row in rows] != list(FIELD_KEYS):
        problems.append("the reading does not cover the declared fields in order")
    for row in rows:
        if not isinstance(row, dict):
            problems.append("a row is not a record")
            continue
        key, provenance = str(row.get("key")), str(row.get("provenance"))
        if provenance in (bedside.NOT_PRODUCED, bedside.REFUSED_FOR_THIS_PROFILE):
            if row.get("with_the_control") is not None or row.get("without_the_control") is not None:
                problems.append(f"{key}: the core does not produce this quantity and the row carries a value")
            if not str(row.get("nothing_to_compare_because") or "").strip():
                problems.append(f"{key}: the core does not produce this quantity and the row does not say so")
        if row.get("the_reader_sees_a_difference") and not row.get("separates_in_the_core"):
            problems.append(f"{key}: the reader is shown a difference the core does not produce")
        if row.get("quantity") is None and provenance == bedside.FROM_THE_CORE:
            problems.append(f"{key}: the quantity the core publishes for this field is not named")
    five = dict(record.get("the_five_outcomes") or {})
    if sorted(five.get("the_five") or ()) != sorted(THE_FIVE_OUTCOMES):
        problems.append("the five declared outcomes are not named")
    if sorted(five.get("the_four_with_no_observable_here") or ()) != sorted(
            name for name in THE_FIVE_OUTCOMES if name != THE_ONE_THE_LAB_CAN_SHOW):
        problems.append("the outcomes with no observable here are not the four that have none")
    return problems
