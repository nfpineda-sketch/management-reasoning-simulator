"""El agotamiento respiratorio: su progresión en el tiempo y su relación con el fracaso ventilatorio.

Punto 4 del mandato nocturno del 2026-12-29: «Investiga también el agotamiento respiratorio, su progresión
temporal y la relación entre compensación y fracaso ventilatorio.»

Esta capa **sólo lee**. No edita `clinical_core/`, no abre ninguna enmienda, no elige ninguna magnitud y no
declara ningún parámetro. Reutiliza `runtime_respiratory_view`, que ya publica las diez cantidades, y el curso
que el núcleo ya calcula.

**La pregunta que contesta.** «Agotamiento» en un paciente respiratorio no es «la frecuencia sube»: es que el
trabajo que sostiene la ventilación deja de poder sostenerla. Eso tiene tres piezas medibles separadas, y
medirlas por separado es lo que impide confundirlas:

1. **la eficiencia mecánica cae** — el mismo esfuerzo mueve menos aire;
2. **el margen de compensación se consume** — lo que quedaba por reclutar se gasta;
3. **la PaCO2 sube** — la ventilación ya no basta: eso es el fracaso ventilatorio.

El orden entre las tres **no se supone**: se mide. Si la PaCO2 subiera con el margen todavía abierto, el
«fracaso» no sería fracaso de la compensación sino otra cosa, y habría que decirlo.
"""

from __future__ import annotations

import clinical_core as cc
import runtime_respiratory_view as view
import runtime_shadow_families as fam

MINUTES = 61

#: El fracaso ventilatorio no es un umbral que elijamos: es que la PaCO2 **suba respecto de su propio arranque**.
#: Medir un corte absoluto (45, 50, 60 mmHg) exigiría elegir una magnitud, y esta capa no elige ninguna.
FAILURE_IS = "la PaCO2 sube respecto de su propio minuto 0 del mismo paciente"

#: Lo mismo para el agotamiento del margen: «agotado» es **cero**, que es el suelo del propio núcleo, no un corte.
EXHAUSTED_IS = "el margen de compensación vale 0, que es el suelo que el núcleo ya define"


#: Hallazgo del propio barrido: **no todas las familias pueden medir esto**. El núcleo rehúsa derivar la
#: respiración cuando el perfil no declara las ganancias ácido-base (`P2K-2`), y lo rehúsa **explícitamente** en vez
#: de devolver un número inventado. Eso es correcto, y convierte «¿en qué familias progresa el agotamiento?» en dos
#: preguntas: en cuáles se puede medir, y de ésas, en cuáles progresa.
ACID_BASE_IS_OFF = "el perfil no declara las ganancias ácido-base (P2K-2): el núcleo rehúsa derivar la respiración"


def _course(family: str, case_id: str, point: str = "committed_default"):
    """Los 61 minutos de un paciente **con los escritores de su familia** y sin ninguna orden del residente: el
    deterioro que la enfermedad produce sola.

    Devuelve `None` cuando el núcleo **rehúsa** derivar la respiración de ese perfil. No se sustituye por ceros
    ni por valores por defecto: una familia que no puede medirse no es una familia que mida cero.
    """
    adapter = fam.ADAPTERS[family]
    anchors = adapter.anchors(case_id, point)
    profile = adapter.profile(point)
    # *[2026-12-29] CORRECCIÓN.* La primera versión de esta medición corría `run(anchors, (), ...)`, **sin los
    # escritores del adaptador**, es decir sin el mecanismo de la propia enfermedad. Medido después: sin ellos el
    # paciente de la hemorragia digestiva no mueve un solo observable en sesenta y un minutos, y el asma y el
    # opioide daban una PaCO2 clavada que me llevó a publicar que «no progresan». **Es falso**: con los escritores
    # de su adaptador el asma sube 10,25 mmHg y el opioide 24,68. El curso correcto es éste.
    states = cc.integration.run(anchors, adapter.writers(case_id, point), MINUTES, profile).states
    rows = []
    for minute, state in enumerate(states):
        try:
            respiration = cc.derived.respiration(state, anchors, profile)
        except cc.state.CoreInvariantError:
            return None
        published = view.respiratory_view(respiration)
        published["minute"] = minute
        # El margen de compensación vive en `ventilatory_compensation`, no en la vista: se compone aquí una vez,
        # para que todas las lecturas de abajo midan el mismo número.
        published["compensation_margin"] = view.ventilatory_compensation(published)["compensation_margin"]
        rows.append(published)
    return rows


def families_with_an_adapter() -> tuple:
    """Las familias que corren sobre el núcleo, con un caso representativo cada una."""
    out = []
    for family, adapter in sorted(fam.ADAPTERS.items()):
        cases = list(adapter.cases)
        if cases:
            out.append((family, cases[0]))
    return tuple(out)


def exhaustion_per_family() -> dict:
    """`exhaustion()` sobre cada familia, más las tres piezas separadas y el minuto en que cada una cambia."""
    out = {}
    for family, case_id in families_with_an_adapter():
        course = _course(family, case_id)
        if course is None:
            out[family] = {"case": case_id, "measurable": False, "why": ACID_BASE_IS_OFF}
            continue
        reading = view.exhaustion(course)
        margins = [row["compensation_margin"] for row in course]
        paco2s = [row["paco2"] for row in course]

        # El minuto en que el margen llega a cero, si llega.
        exhausted_at = next((i for i, m in enumerate(margins) if m <= 0.0), None)
        # El minuto en que la PaCO2 supera su propio arranque, si lo supera.
        failing_at = next((i for i, p in enumerate(paco2s) if p > paco2s[0] + 1e-9), None)

        out[family] = {
            "case": case_id,
            "measurable": True,
            "exhaustion": reading,
            "margin_exhausted_at_minute": exhausted_at,
            "ventilatory_failure_from_minute": failing_at,
            "arrived_already_exhausted": margins[0] <= 0.0,
            "margin_at_arrival": margins[0],
            "paco2_at_arrival": paco2s[0],
            "paco2_at_the_end": paco2s[-1],
        }
    return out


def the_order_between_the_three() -> dict:
    """¿El margen se agota antes, a la vez o después de que la PaCO2 empiece a subir?

    Es la relación que el mandato pide y la que **no** se puede suponer. Cuatro respuestas posibles, y la
    cuarta —que el paciente llegue ya agotado— es una quinta cosa: no hay orden que medir porque no hubo
    transición dentro del encuentro.
    """
    verdicts = {}
    for family, row in exhaustion_per_family().items():
        if not row.get("measurable"):
            verdicts[family] = {"verdict": "NOT_MEASURABLE_IN_THIS_FAMILY", "why": row["why"]}
            continue
        exhausted, failing = row["margin_exhausted_at_minute"], row["ventilatory_failure_from_minute"]
        if row["arrived_already_exhausted"]:
            verdict = "ARRIVED_WITH_NO_MARGIN_LEFT"
        elif exhausted is None and failing is None:
            verdict = "NEITHER_HAPPENS_IN_SIXTY_MINUTES"
        elif failing is None:
            verdict = "MARGIN_CONSUMED_WITHOUT_VENTILATORY_FAILURE"
        elif exhausted is None:
            verdict = "VENTILATORY_FAILURE_WITH_MARGIN_STILL_OPEN"
        elif exhausted < failing:
            verdict = "MARGIN_RUNS_OUT_FIRST"
        elif exhausted > failing:
            verdict = "FAILURE_STARTS_BEFORE_THE_MARGIN_IS_GONE"
        else:
            verdict = "BOTH_IN_THE_SAME_MINUTE"
        verdicts[family] = {"verdict": verdict,
                            "margin_exhausted_at_minute": exhausted,
                            "ventilatory_failure_from_minute": failing,
                            "margin_at_arrival": row["margin_at_arrival"]}
    return verdicts


def exhausted_is_not_depressed() -> dict:
    """**Hallazgo.** El margen puede ser **negativo**, y eso no es «agotado»: es otra cosa.

    `ventilatory_compensation` sólo distingue dos estados —compensa (margen > 0) o «no queda compensación
    ventilatoria: la frecuencia está en la intrínseca»—. Pero medido sobre el banco, el opioide llega con
    **−0,9662**: la ventilación está **por debajo** de la mecánica, que no es «en la intrínseca» sino
    **deprimida por debajo de ella**. Clínicamente son cosas distintas y el texto de la función las junta:

    - **agotado** = ya no queda taquipnea que reclutar; el paciente está haciendo todo lo que puede;
    - **deprimido** = el impulso respiratorio está frenado; el paciente **no** está haciendo lo que podría.

    La diferencia importa para el manejo: a un paciente agotado se le asiste la ventilación, a uno deprimido se
    le retira la causa de la depresión. Esta función **mide** la distinción; **no** cambia el texto de la
    función del módulo publicado, que es una decisión pendiente.
    """
    out = {}
    for family, row in exhaustion_per_family().items():
        if not row.get("measurable"):
            continue
        margin = row["margin_at_arrival"]
        out[family] = {"margin_at_arrival": margin,
                       "state": ("COMPENSATING" if margin > 1e-9 else
                                 "DEPRESSED_BELOW_ITS_OWN_MECHANICS" if margin < -1e-9 else
                                 "EXHAUSTED_AT_ITS_OWN_FLOOR"),
                       "the_published_function_would_say": ("la taquipnea compensa la mecánica" if margin > 1e-9
                                                            else "no queda compensación ventilatoria: la "
                                                                 "frecuencia está en la intrínseca")}
    return out


def the_classic_pattern_does_not_appear() -> dict:
    """¿Alguna familia muestra el patrón clásico —compensar, agotarse y entonces fallar—?

    Es la pregunta del mandato, y la respuesta medida es **ninguna**. Se declara así, con su conteo, porque un
    patrón que nadie exhibe es un hallazgo sobre la fisiología que hay, no un defecto de la medición.
    """
    verdicts = the_order_between_the_three()
    classic = [f for f, v in verdicts.items() if v["verdict"] == "MARGIN_RUNS_OUT_FIRST"]
    return {"families_with_the_classic_pattern": tuple(sorted(classic)),
            "how_many": len(classic),
            "what_happens_instead": {f: v["verdict"] for f, v in sorted(verdicts.items())}}


def what_progresses_and_what_does_not() -> dict:
    """Separa las familias en las que el agotamiento **progresa** de aquellas en que el curso está quieto.

    Es el control de la propia medición: si todas progresaran, o ninguna, la lectura no estaría distinguiendo
    nada y habría que sospechar de ella.
    """
    progresses, flat, not_measurable = [], [], []
    for family, row in exhaustion_per_family().items():
        if not row.get("measurable"):
            not_measurable.append(family)
            continue
        reading = row["exhaustion"]
        moved = (reading["compensation_is_consumed"]
                 or abs(row["paco2_at_the_end"] - row["paco2_at_arrival"]) > 1e-9)
        (progresses if moved else flat).append(family)
    return {"progresses": tuple(sorted(progresses)), "flat": tuple(sorted(flat)),
            "not_measurable": tuple(sorted(not_measurable))}


def what_this_does_not_do() -> tuple:
    return ("no edita `clinical_core/`: lee el curso que el núcleo ya calcula",
            "no elige ningún corte de PaCO2 ni de margen: el fracaso es relativo al propio arranque del paciente",
            "no introduce ninguna constante de tiempo: la progresión es la que el núcleo ya produce",
            "no declara ninguna regla, ningún testigo y ningún parámetro",
            "no cambia lo que ve el residente: ninguna pantalla importa este módulo")


def render() -> str:
    lines = ["# El agotamiento respiratorio: progresión temporal y fracaso ventilatorio", "",
             f"- **Fracaso ventilatorio** = {FAILURE_IS}.",
             f"- **Margen agotado** = {EXHAUSTED_IS}.", "",
             "| familia | caso | margen al llegar | agotado en | fracaso desde | PaCO2 inicio → fin | veredicto |",
             "|---|---|---:|---:|---:|---|---|"]
    order = the_order_between_the_three()
    for family, row in sorted(exhaustion_per_family().items()):
        v = order[family]["verdict"]
        if not row.get("measurable"):
            lines.append(f"| `{family}` | `{row['case']}` | — | — | — | — | **{v}** |")
            continue
        lines.append(f"| `{family}` | `{row['case']}` | {row['margin_at_arrival']:.4f} | "
                     f"{row['margin_exhausted_at_minute']} | {row['ventilatory_failure_from_minute']} | "
                     f"{row['paco2_at_arrival']:.2f} → {row['paco2_at_the_end']:.2f} | **{v}** |")
    moved = what_progresses_and_what_does_not()
    lines += ["", f"**Progresa en:** {', '.join('`%s`' % f for f in moved['progresses']) or '—'}.",
              f"**Quieto en:** {', '.join('`%s`' % f for f in moved['flat']) or '—'}.",
              f"**No medible en:** {', '.join('`%s`' % f for f in moved['not_measurable']) or '—'} "
              f"— {ACID_BASE_IS_OFF}.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    print(render())
