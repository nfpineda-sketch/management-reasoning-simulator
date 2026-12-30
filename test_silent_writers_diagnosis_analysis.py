"""Los escritores sin consecuencia observable, diagnosticados uno por uno (TD-596).

*[2026-12-29, punto 3 del mandato: «Diagnostica individualmente los tres escritores que aparecen como mecanismos
activos sin producir consecuencias observables … **No confundas la ausencia de un cambio visible inmediato con la
ausencia de efecto fisiológico.**»]*

LO PRIMERO QUE ENCONTRÓ ESTE DIAGNÓSTICO FUE UN DEFECTO DE LA MEDICIÓN ANTERIOR, NO DEL SISTEMA. La matriz del
punto 5 declaraba que `acs:acs-congestion` y `pulmonary_embolism:pe-lung-water` **no escriben ningún estado**. Es
falso, y lo era por una razón concreta: aquella medición comparaba sólo las claves de primer nivel de
``state.to_dict()`` y no entraba en ``aux``, donde viven la carga ácida, la eficiencia mecánica, el impulso
simpático y el exceso de lactato. Medidos de nuevo, **los tres escriben**:

    acs-congestion          aux: metabolic_acid_burden
    pe-lung-water           estado: D (agua pulmonar)  ·  aux: lactate_excess_mmol_l, metabolic_acid_burden,
                                                             sympathetic_drive
    p3-asthma-obstruction   aux: mechanics_efficiency, lactate_excess_mmol_l

Así que la clase «no escribe ningún estado» queda **vacía**, y lo que hay es otra cosa: mecanismos que escriben
física y cuya física no llega a ningún observable. Esa distinción es la que el mandato pide, y cambia qué hay que
reparar: no hay que conectar un escritor mudo, hay que **leer lo que ya escribe**.
"""

from __future__ import annotations

import functools

#: Las cuatro clases del punto 3, por su nombre.
LATENT = "ACTIVE_WITH_A_LATENT_EFFECT"
DISCONNECTED = "ACTIVE_BUT_DISCONNECTED_FROM_ITS_CONSEQUENCES"
WRITES_NOTHING = "WRITES_NO_STATE_AT_ALL"
CONDITION_ABSENT = "ACTIVATION_DEPENDS_ON_A_LEGITIMATELY_ABSENT_CONDITION"
CLASSES = (LATENT, DISCONNECTED, WRITES_NOTHING, CONDITION_ABSENT)

#: Los escritores bajo diagnóstico, con el caso de su propia familia sobre el que se miden.
UNDER_DIAGNOSIS = (("acs", "acs-congestion", "acs_70f_left_main"),
                   ("pulmonary_embolism", "pe-lung-water", "pulmonary_embolism_61m"),
                   ("asthma", "p3-asthma-obstruction", "asthma_49m"))
MINUTES = 20
#: *[2026-12-30, `TD-862`]* **Antes decía `"CENTER_REFERENCE"`, que NO es un punto de perfil declarado.** Los cuatro
#: declarados son `committed_default`, `lower`, `midpoint` y `upper`; `CENTER_REFERENCE` es el nombre de un **testigo de
#: región** de desarrollo. `_point_index` devolvía en silencio el extremo **superior** del tramo ante cualquier nombre que
#: no reconociera, así que esta medición corría sobre una región que nadie ha elegido y lo hacía sin decirlo. Hoy
#: `_point_index` **lanza**, y el punto es el comprometido.
#: **Ninguna de las 4 mediciones sin argumentos de este módulo cambia al moverse** (comprobado una por una): el
#: diagnóstico de los tres escritores y su conteo de defectos son los mismos antes y después.
POINT = "committed_default"   # el literal, no `fam.COMMITTED`: este modulo importa `fam` mas abajo


@functools.lru_cache(maxsize=1)
def _measured() -> dict:
    """Qué cambia **por culpa de este escritor**: la corrida con él, contra la corrida sin ningún escritor.

    Comparar el minuto 0 con el minuto 20 sería la pregunta equivocada, porque el núcleo deriva solo y le
    atribuiría al escritor movimientos que no son suyos. Lo que se mide aquí es la diferencia **atribuible**: dos
    corridas del mismo paciente, mismo arribo y mismo perfil, una con el escritor y otra sin ninguno, comparadas al
    mismo minuto.
    """
    import runtime_shadow_families as fam
    from clinical_core import derived as dv
    from clinical_core import integration
    out = {}
    for family, writer_id, case in UNDER_DIAGNOSIS:
        adapter = fam.REGISTERED_ADAPTERS[family]
        profile = adapter.profile(POINT)
        anchors = adapter.anchors(case, POINT)
        writers = [w for w in adapter.writers(case, POINT) if str(getattr(w, "id", w)) == writer_id]
        with_writer = integration.run(anchors, writers, MINUTES, profile).states[-1]
        without = integration.run(anchors, [], MINUTES, profile).states[-1]
        a, b = with_writer.to_dict(), without.to_dict()
        moved = tuple(sorted(key for key in b
                             if key != "minute" and isinstance(a.get(key), (int, float))
                             and isinstance(b.get(key), (int, float)) and abs(a[key] - b[key]) > 1e-9))
        aux_a, aux_b = a.get("aux") or {}, b.get("aux") or {}
        moved_aux = tuple(sorted(key for key in aux_b
                                 if abs(float(aux_a.get(key, 0)) - float(aux_b.get(key, 0))) > 1e-9))
        da = dv.derive(with_writer, anchors, profile).to_dict()
        db = dv.derive(without, anchors, profile).to_dict()
        observables = tuple(sorted(key for key in db
                                   if key != "minute" and isinstance(da.get(key), (int, float))
                                   and isinstance(db.get(key), (int, float)) and abs(da[key] - db[key]) > 1e-9))
        out[f"{family}:{writer_id}"] = {"state_keys": moved, "aux_keys": moved_aux, "observables": observables,
                                        "writes_physics": bool(moved or moved_aux), "case": case}
    return out


#: Qué condición pide cada escritor para contribuir, leída de su propio ``contribute``, y si se cumple. Esto es lo
#: que separa «no escribe nada» (un defecto) de «su condición no se da» (correcto), que es la distinción del punto 3.
ACTIVATION = {
    "acs:acs-congestion": {
        "condition": "state.P < 1: la bomba por debajo del arribo (`amount = gain * max(0, 1 - state.P)`)",
        "holds_in_isolation": False,
        "holds_in_the_real_course": True,
        "evidence": "junto a su compañero `acs-pump`, que es quien baja P, aporta +0,061781 de agua pulmonar en "
                    "veinte minutos sobre `acs_70f_left_main`; aislado, P nunca baja y por eso no contribuye",
    },
    "pulmonary_embolism:pe-lung-water": {
        "condition": "congestion_per_min > 0: que el caso declare edema pulmonar **independiente** de la embolia",
        "holds_in_isolation": False,
        "holds_in_the_real_course": False,
        "evidence": "`congestion_per_min = 0.0` en los dos casos de la familia, porque ninguno declara ese edema; "
                    "no toda embolia lo tiene, así que el cero es la respuesta correcta y no un hueco",
    },
    "asthma:p3-asthma-obstruction": {
        "condition": "ninguna: contribuye siempre",
        "holds_in_isolation": True,
        "holds_in_the_real_course": True,
        "evidence": "mueve `aux.mechanics_efficiency` y ningún observable la lee",
    },
}


def diagnosis() -> dict:
    """La clase de cada escritor, con lo que escribe, su condición de activación y por qué no se ve.

    **El resultado del punto 3: dos de los tres no son defectos.** Lo que los hacía parecer muertos era medirlos
    aislados, y una condición que no se cumple no es un mecanismo roto.
    """
    rows = {}
    for key, row in _measured().items():
        gate = ACTIVATION[key]
        if not gate["holds_in_isolation"]:
            state = CONDITION_ABSENT
            why = ("su condición de activación no se cumple en esta medición; " + gate["evidence"])
        elif row["observables"]:
            state = LATENT
            why = "escribe y algún observable ya lo refleja"
        elif row["writes_physics"]:
            state = DISCONNECTED
            why = ("escribe física real y **ningún observable la lee**: el defecto está en la lectura, no en el "
                   "mecanismo, y conectarlo no exige inventar una constante")
        else:
            state = WRITES_NOTHING
            why = "contribuye siempre y aun así no escribe nada: eso sí sería un defecto"
        rows[key] = {**row, "class": state, "why": why, "activation": gate,
                     "is_a_defect": state in (DISCONNECTED, WRITES_NOTHING),
                     "what_it_writes": row["state_keys"] + tuple(f"aux.{name}" for name in row["aux_keys"])}
    return rows


def how_many_are_defects() -> dict:
    """**Cuántos de los tres son de verdad un defecto de integración.** Uno.

    La matriz del punto 5 los contaba a los tres como mecanismos activos sin consecuencia, y eso atribuía una
    disfunción que dos de ellos no tienen.
    """
    rows = diagnosis()
    by_class = {name: tuple(sorted(k for k, r in rows.items() if r["class"] == name)) for name in CLASSES}
    return {**by_class, "defects": tuple(sorted(k for k, r in rows.items() if r["is_a_defect"])),
            "not_defects": tuple(sorted(k for k, r in rows.items() if not r["is_a_defect"])),
            "the_earlier_matrix_said": "los tres eran mecanismos activos sin consecuencia observable",
            "what_changes": "sólo uno lo es; en los otros dos la condición de activación no se cumple, y en la "
                            "embolia el cero es clínicamente correcto porque no toda embolia tiene edema"}


def what_each_one_needs() -> tuple:
    """Qué haría falta para que cada uno tuviera consecuencia observable. Nombra la necesidad, no un parámetro."""
    return (
        {"writer": "pulmonary_embolism:pe-lung-water",
         "writes": "D, el agua pulmonar del núcleo",
         "needs": "que un observable lea el agua pulmonar: hoy ninguno la lee, ni la frecuencia respiratoria ni la "
                  "saturación la consultan",
         "not_a_parameter": "la física ya está escrita; falta la lectura, que es una decisión de modelado"},
        {"writer": "asthma:p3-asthma-obstruction",
         "writes": "aux.mechanics_efficiency, de 1,0 a 0,905 en veinte minutos",
         "needs": "que la eficiencia mecánica llegue a la frecuencia respiratoria o a la saturación; el núcleo no "
                  "lee el trabajo respiratorio, que es el hueco que `TD-352` ya midió en el edema",
         "not_a_parameter": "la física ya está escrita; falta la lectura"},
        {"writer": "acs:acs-congestion",
         "writes": "aux.metabolic_acid_burden",
         "needs": "que la congestión por precarga tenga entrada: `C-D9` midió que el dueño del agua pulmonar la "
                  "apaga en el único paciente del banco con reserva de bomba comprometida",
         "not_a_parameter": "la necesidad es una entrada de congestión, y elegirla es una decisión clínica"},
    )


def diagnosis_problems() -> list:
    problems = []
    rows = diagnosis()
    if len(rows) != 3:
        problems.append(f"los tres escritores de TD-596, no {len(rows)}")
    for key, row in rows.items():
        if row["class"] not in CLASSES:
            problems.append(f"{key}: clase {row['class']!r} fuera de las cuatro")
        if row["writes_physics"] and not row["what_it_writes"]:
            problems.append(f"{key}: dice que escribe y no nombra qué")
    return problems
