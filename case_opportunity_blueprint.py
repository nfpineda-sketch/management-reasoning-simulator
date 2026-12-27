"""El plano de observación de una competencia, en un módulo de producción (`TD-505`).

POR QUÉ EXISTE. `TD-446` midió que la aplicación alcanzaba `clinical_core` por un camino no declarado, porque la
cadena curricular construía sus candidatos llamando a **módulos de análisis de prueba**, y esos módulos leen el
núcleo. La página se descableó, y el propio registro escribió lo que haría falta para devolverla: **sacar lo que
la cadena necesita a un módulo de producción e invertir la dependencia**. Esto es esa inversión, en su primera
mitad.

QUÉ ES. `observation_plan` --qué tendría que ofrecer el encuentro para que una competencia se pueda observar--
vive aquí, y `test_case_opportunity_blueprint_analysis` lo **importa de aquí** en vez de definirlo. Todo lo que ya
lo llamaba sigue funcionando sin cambiar una línea, porque el nombre sigue estando donde estaba.

QUÉ NO HACE. No lee el núcleo común, no lee la evidencia de ningún encuentro, no juzga, no puntúa y no declara
ninguna oportunidad: declarar una es una decisión docente, caso por caso.
"""
from __future__ import annotations

from typing import Mapping

import curricular_behaviors as cb


class BlueprintError(ValueError):
    """Un plano que no se puede construir como está pedido."""


NEEDS_A_SECOND_TURN = ("observed.", "reassessment.", "state_after")


def observation_plan(program: Mapping, competency_code: str, *, family: str) -> dict:
    """Qué tendría que ofrecer el encuentro para que esta competencia se pueda observar de verdad.

    Comportamiento por comportamiento: el campo donde iría su evidencia, si ese campo exige que el encuentro siga
    después de una acción, y los comportamientos que hoy ningún campo alcanza con su motivo declarado. De ahí sale
    el mínimo de turnos que el encuentro tiene que permitir -- que es una exigencia sobre el ENCUENTRO, nunca sobre
    el residente.
    """
    entry = next((item for item in dict(program or {}).get("competencies") or ()
                  if item["code"] == str(competency_code)), None)
    if entry is None:
        raise BlueprintError(f"{competency_code!r} no es una competencia de este programa")
    rows, needs_second = [], False
    for item in entry["bindings"]:
        second = any(str(path).startswith(prefix) for path in (*item["reads"], *item["context"])
                     for prefix in NEEDS_A_SECOND_TURN)
        needs_second = needs_second or (second and item["bound"])
        rows.append({"behavior_id": item["behavior_id"], "behavior": item["behavior"],
                     "records_in": item["reads"], "context_beside_it": item["context"],
                     "needs_the_encounter_to_continue_after_an_action": second,
                     "bound": item["bound"],
                     "declared_gap": None if item["bound"] else cb.declared_gap(item["behavior_id"])})
    return {
        "competency": {"code": entry["code"], "label": entry["label"],
                       "training_year": entry.get("training_year")},
        "behaviors": rows,
        "behaviors_bound": len([item for item in rows if item["bound"]]),
        "behaviors_no_field_can_carry_yet": [item["behavior_id"] for item in rows if not item["bound"]],
        "minimum_turns_the_encounter_must_allow": 2 if needs_second else 1,
        "why_the_minimum": ("Un comportamiento cuya evidencia está en lo que el encuentro produjo, o en la "
                             "reevaluación que el residente nombró, no puede observarse en un encuentro de un solo "
                             "turno. Es una exigencia sobre el encuentro, no sobre la persona."),
        "what_this_is_not": ("Una orientación de diseño, no una lista de conductas obligatorias. Un encuentro que "
                             "no ofrezca alguno de estos campos no es deficiente, y un comportamiento que no "
                             "aparezca no es una conducta ausente."),
    }
