"""El encuentro del laboratorio: **el mismo** candidato, **el mismo** lector, **el mismo** camino de órdenes.

DE DÓNDE SALE CADA COSA, Y NINGUNA SALE DE AQUÍ:

  * el **encuentro** es `pilot_acceptance.Encounter`, la rama de familia del camino de órdenes de la página sin
    Streamlit: el lector congelado (`family_parser.parse_family_actions`), las dos barreras de `order_pipeline`
    —la de la orden incompleta y la del paso por el turno—, el libro de órdenes, los recibos y el reloj;
  * la **fisiología** es la sesión de sombra que ese encuentro ya abre (`enc.shadow`), que abre el adaptador
    registrado de la familia y corre `clinical_core.integration.run` por la **primitiva única de ejecución**;
  * la **presentación** es `candidate_lab.bedside`, sobre los observables derivados que el núcleo publicó;
  * la **trayectoria y sus invariantes** son `development_trajectory`, la capa ya publicada de la etapa 3B, que
    **sólo lee** y que no importa nada del núcleo.

ESTA CAPA NO CALCULA NADA FISIOLÓGICO. Lo único que decide es: cuándo pedirle un minuto al encuentro, qué se le
enseña a quien revisa y qué se guarda. Si se borra, no desaparece ni una ecuación.

LO QUE SE DICE EN VOZ ALTA CUANDO PASA. Una orden que el mapeo del núcleo **no representa** (hoy, en esta familia:
la norepinefrina y el procedimiento endoscópico) se publica como **hueco**, con el motivo que el propio adaptador
declara. Sin eso, la trayectoria del núcleo ignoraría la orden en silencio y quien revisa creería estar viendo al
mismo paciente tratado con lo mismo. No lo está, y la página lo dice donde se ve.
"""
from __future__ import annotations

from typing import Any, Mapping

from . import (CASES, FAMILY, PROCESS_CONDITIONS, LabRefused, decide)

#: Las clases de falla de la sombra que detienen el laboratorio: el reloj y la historia. Una laguna de mapeo no lo
#: detiene (es información que hay que poder ver), y la compuerta de linaje tampoco: el candidato ES `CANDIDATE`,
#: que es la razón de existir de este entorno, y su estado se publica en la cabecera.
HARD_FAILURES = ("TimeOrder", "HistoryRewritten")

#: `TD-710`: los invariantes de la capa publicada que en el laboratorio **no protegen nada**, y la razón exacta.
#: No se deduce de una lectura del código: se **mide** con un control positivo por invariante
#: (`test_candidate_lab.py::test_i1`), que inyecta la rotura que cada uno busca y comprueba que sabe hablar. Un
#: invariante que calla sobre la trayectoria del laboratorio y habla sobre la rotura inyectada no estaba
#: protegiendo: estaba sin datos. Contarlos como «0 violaciones» sería el error que este campo impide.
VACUOUS_INVARIANTS = {
    "no_effect_before_its_cause": "reads the blood ledger (state.blood), which does not travel",
    "loss_is_not_undone": "reads the blood ledger (state.blood), which does not travel",
    "debt_follows_delivery": "reads the oxygen debt channel (state.D) and the demand (state.aux)",
    "haemoglobin_follows_red_cells_and_volume": "reads the haemoglobin and volume channels (state.hb, state.V)",
    "consciousness_follows_a_mechanism": "reads the Amendment-2 overlay, which only an authority record carries",
    "source_control_is_recorded": "reads each disease module's own record (state.disease)",
}
WHY_THE_CHANNELS_DO_NOT_TRAVEL = (
    "the core keeps only each minute's digest and its DERIVED observables; its state channels are read by replaying "
    "the run's captured input, and the primitive that replays it lives behind the declared crossing this package "
    "does not import. Five of the eleven invariants still protect; the other six are named here instead of being "
    "counted as zero violations. Measured by test_candidate_lab.py::test_i1, with one positive control each."
)

#: El único invariante de la capa publicada cuya PREMISA no se cumple en el laboratorio, y por qué.
PREMISE_CHECK = "one_source_for_each_variable"
PREMISE_NOT_MET = "PREMISE_DOES_NOT_HOLD_IN_THE_LAB"
PREMISE_REASON = ("this invariant asks the core's pressure and the room's to be the same number AT A MINUTE THE "
                  "AUTHORITY OWNS. The lab refuses to run in a process that names any authority flag, so no minute "
                  "is owned and the two pressures may differ: the difference is the measurement, not a defect. The "
                  "published reading is kept whole beside this one.")


class LabSession:
    """Un encuentro del laboratorio. Lo abre, lo avanza, lo lee y lo guarda. No es un motor."""

    def __init__(self, case_id: str, environ: Mapping[str, str] | None = None):
        if str(case_id) not in CASES:
            raise LabRefused(f"{case_id!r} is not one of the lab's cases: {list(CASES)}")
        self._environ = None if environ is None else dict(environ)
        self.require_configuration()
        import pilot_acceptance
        self.case_id = str(case_id)
        self.enc = pilot_acceptance.Encounter(self.case_id)
        if getattr(self.enc, "shadow", None) is None:
            raise LabRefused("the shadow session did not open: without it there is no candidate physiology to run")
        if self.enc.shadow.runner is None or self.enc.shadow.runner.anchors is None:
            raise LabRefused("the registered adapter could not map this arrival: " +
                             "; ".join(item.message for item in self.enc.shadow.failures))
        self.opened_minute = int(self.enc.state.get("sim_time", 0) or 0)

    # -- la configuración se relee cada vez ---------------------------------------------------------------
    def require_configuration(self) -> dict:
        """Las condiciones que sólo decide el entorno del PROCESO, releídas. Una que falle detiene el laboratorio.

        Es la misma disciplina del entorno docente de revisión: una bandera que cambia después de que la página
        decidió no deja el laboratorio a medias. Las condiciones de la CUENTA, la de los Secrets y la de la nube
        **no** se evalúan aquí: las decide la página, que es quien tiene a `st` y al contexto de la cuenta delante.
        """
        decision = decide(self._environ)
        if not decision["requested"]:
            raise LabRefused("the candidate physiology lab is not named in this process")
        missing = [name for name in PROCESS_CONDITIONS if not decision["conditions"].get(name)]
        if missing:
            raise LabRefused("CANDIDATE_LAB_CONFIGURATION_INCOMPLETE: " + "; ".join(
                problem for problem in decision["problems"]
                if str(problem).split(":", 1)[0] in set(missing)))
        return decision

    # -- el reloj -----------------------------------------------------------------------------------------
    @property
    def minute(self) -> int:
        return int(self.enc.state.get("sim_time", 0) or 0)

    @property
    def core_minutes(self) -> list:
        return list(self.enc.shadow.minutes)

    @property
    def core_minute(self) -> int | None:
        minutes = self.core_minutes
        return None if not minutes else int(minutes[-1].minute)

    def clock_problems(self) -> list:
        """Condición 5: por qué el reloj fisiológico **no** sería coherente. Vacío = lo es. Nunca lanza."""
        problems: list = []
        minutes = [int(item.minute) for item in self.core_minutes]
        if self.minute > self.opened_minute and not minutes:
            problems.append(f"the encounter's clock is at minute {self.minute} and the core ran no minute")
        if minutes:
            if minutes != list(range(minutes[0], minutes[0] + len(minutes))):
                problems.append(f"the core's minutes are not contiguous: {minutes[:3]}...{minutes[-3:]}")
            if minutes[-1] != self.minute:
                problems.append(f"the core is at minute {minutes[-1]} and the encounter at minute {self.minute}")
        for failure in self.enc.shadow.failures:
            if str(getattr(failure, "exception", "")) in HARD_FAILURES:
                problems.append(f"minute {failure.minute}: {failure.exception}: {failure.message}")
        return problems

    # -- las intervenciones -------------------------------------------------------------------------------
    def order(self, text: str) -> dict:
        """Un turno: el texto pasa por el lector congelado y por las dos barreras, y el núcleo avanza con él.

        Devuelve lo que el encuentro devolvió más lo que el laboratorio añade: el minuto del núcleo, el panel tras
        el turno, los problemas del reloj y los huecos de mapeo que este turno abrió.
        """
        self.require_configuration()
        before_gaps = list(self.enc.shadow.gaps)
        entry = self.enc.order(str(text))
        new_gaps = [gap for gap in self.enc.shadow.gaps if gap not in before_gaps]
        return {
            "text": str(text),
            "decision_time_min": entry["decision_time_min"],
            "response_time_min": entry["response_time_min"],
            "executed": bool(entry.get("executed")),
            "clarification": entry.get("clarification"),
            "orders": [{"span": order.get("span"), "class": order.get("class"), "fate": order.get("fate"),
                        "reason": order.get("reason"), "receipt": order.get("receipt"),
                        "order_id": order.get("order_id")} for order in entry.get("orders") or ()],
            "core_minute": self.core_minute,
            "unrepresented_by_the_core": new_gaps,
            "clock_problems": self.clock_problems(),
            "panel": self.panel(),
        }

    # -- lo que se lee ------------------------------------------------------------------------------------
    def panel(self, minute: int | None = None) -> dict:
        """El panel del paciente para un minuto del núcleo, o para el último. Nunca el estado heredado."""
        from . import bedside
        minutes = self.core_minutes
        if not minutes:
            return bedside.panel(None)
        chosen = minutes[-1] if minute is None else next(
            (item for item in minutes if int(item.minute) == int(minute)), minutes[-1])
        return bedside.panel(dict(chosen.derived))

    def identity(self) -> dict:
        from . import identity as identity_module
        return identity_module.candidate(self.enc.shadow)

    def unrepresented_orders(self) -> list:
        """Todas las órdenes que el mapeo del núcleo no representa en esta corrida, con el motivo del adaptador."""
        return list(self.enc.shadow.gaps)

    def mapping_failures(self) -> list:
        """Las fallas que la sombra registró, clasificadas. La del linaje es la que hace falta ver, no esconder."""
        return [dict(vars(item)) for item in self.enc.shadow.failures]

    # -- la revisión posterior ------------------------------------------------------------------------------
    def trajectory(self, path_id: str = "interactive") -> dict:
        """La trayectoria completa, por la capa ya publicada de la etapa 3B.

        `replay=None` a propósito: los **canales de estado** del núcleo (el volumen, el tono, la hemoglobina) se
        leen repitiendo el insumo capturado, y la primitiva que lo hace vive detrás del cruce declarado, que este
        paquete no importa. De modo que la trayectoria del laboratorio lleva los **observables derivados** de cada
        minuto y **no** los canales, y `coherence()` dice cuáles de sus once invariantes no pudieron correr por
        eso: un invariante que no corrió no protegió nada, y se nombra.
        """
        import development_trajectory as dt
        return dt.trajectory(case_id=self.case_id, path_id=str(path_id), shadow=self.enc.shadow,
                             overlay_rows=None, entries=list(self.enc.entries), replay=None)

    def coherence(self, path_id: str = "interactive") -> dict:
        """Los once invariantes **tal como la capa publicada los devuelve**, sin tocar ni una cifra."""
        import development_trajectory as dt
        return dt.coherence(self.trajectory(path_id))

    def coherence_in_the_lab(self, path_id: str = "interactive", *, published: Mapping | None = None) -> dict:
        """Lo mismo, con **una** premisa declarada que en el laboratorio no se cumple, y su recuento rehecho.

        `one_source_for_each_variable` exige que, «en un minuto que la autoridad posee», la presión del núcleo y la
        que la sala muestra sean el mismo número. Esa premisa es verdadera donde se escribió —las veinte
        trayectorias de la etapa 3B corrieron **con** la autoridad viva de desarrollo de presión— y es **falsa
        aquí por construcción**: una de las trece condiciones del laboratorio es que ninguna bandera de autoridad
        esté nombrada en el proceso, de modo que ningún minuto es de nadie y las dos presiones pueden diferir.

        Se **declara**, no se corrige: la lectura publicada viaja entera en `as_published`, cada hallazgo de ese
        invariante se recoloca bajo `PREMISE_DOES_NOT_HOLD_IN_THE_LAB` con su motivo, y el recuento de violaciones
        se rehace con lo que queda. Ningún otro invariante se toca.
        """
        import development_trajectory as dt
        published = dict(published) if published is not None else self.coherence(path_id)
        moved, kept = [], []
        for finding in published.get("findings") or ():
            if (str(finding.get("check")) == PREMISE_CHECK
                    and str(finding.get("kind")) == dt.VIOLATION):
                moved.append({**dict(finding), "kind": PREMISE_NOT_MET, "why_reclassified": PREMISE_REASON})
            else:
                kept.append(dict(finding))
        violations = [item for item in kept if str(item.get("kind")) == dt.VIOLATION]
        return {
            "record_type": "CANDIDATE_PHYSIOLOGY_LAB_COHERENCE",
            "as_published": published,
            "findings": kept + moved,
            "violations": len(violations),
            "divergences": len([item for item in kept if str(item.get("kind")) == dt.DIVERGENCE]),
            "premise_does_not_hold": moved,
            "premise_reason": PREMISE_REASON,
            "checks_that_could_not_run": list(published.get("checks_that_could_not_run") or ()),
            "invariants_whose_premise_holds": [name for name in dt.CHECK_NAMES if name != PREMISE_CHECK],
            "invariants_that_protect_nothing_here": dict(VACUOUS_INVARIANTS),
            "why_the_channels_do_not_travel": WHY_THE_CHANNELS_DO_NOT_TRAVEL,
            "invariants_that_do_protect": [name for name in dt.CHECK_NAMES if name not in VACUOUS_INVARIANTS],
        }

    def dossier(self, path_id: str = "interactive") -> dict:
        """El expediente de una trayectoria: todo lo que hace falta para reproducirla y para juzgarla después."""
        import development_trajectory as dt
        from . import bedside
        from . import identity as identity_module
        record = dict(self.enc.shadow.record())
        identity = self.identity()
        trajectory = self.trajectory(path_id)
        published = dt.coherence(trajectory)
        return {
            "record_type": "CANDIDATE_PHYSIOLOGY_LAB_TRAJECTORY",
            "layer": "candidate_lab",
            "case_id": self.case_id,
            "family": FAMILY,
            "path_id": str(path_id),
            "candidate": identity,
            "identity_problems": identity_module.identity_problems(identity),
            "coverage": bedside.coverage(),
            "turns": [{"text": entry.get("text"), "decision_time_min": entry.get("decision_time_min"),
                       "response_time_min": entry.get("response_time_min"),
                       "executed": bool(entry.get("executed")), "clarification": entry.get("clarification"),
                       "orders": [{"span": order.get("span"), "class": order.get("class"),
                                   "fate": order.get("fate"), "reason": order.get("reason"),
                                   "order_id": order.get("order_id")} for order in entry.get("orders") or ()]}
                      for entry in self.enc.entries],
            "minutes": [{"minute": int(item.minute), "state_digest": item.state_digest,
                         "panel": bedside.panel(dict(item.derived))} for item in self.core_minutes],
            "trajectory": trajectory,
            "coherence": published,
            "coherence_in_the_lab": self.coherence_in_the_lab(path_id, published=published),
            "unrepresented_by_the_core": self.unrepresented_orders(),
            "mapping_failures": self.mapping_failures(),
            "clock_problems": self.clock_problems(),
            "replay_digest": record.get("replay_digest"),
            "replay_input": record.get("replay_input"),
            "encounter_id": record.get("encounter_id"),
            "shadow_minutes": record.get("minutes"),
            "what_this_is_not": [
                "not a clinical validation", "not an educational validation", "not a certification",
                "not a runtime authority", "not reviewed by any faculty member",
                "not approved for residents and not part of any score",
            ],
        }


def panel_problems(dossier: Any) -> list:
    """Por qué un expediente no se puede guardar. Vacío = se puede. Cada motivo basta por sí solo."""
    from . import bedside
    from . import identity as identity_module
    problems: list = []
    if not isinstance(dossier, dict):
        return ["the dossier is not a record"]
    if dossier.get("record_type") != "CANDIDATE_PHYSIOLOGY_LAB_TRAJECTORY":
        problems.append("the dossier does not say what it is")
    if not dossier.get("replay_digest"):
        problems.append("the dossier carries no replay digest: the trajectory could not be reproduced from it")
    problems.extend(identity_module.identity_problems(dossier.get("candidate")))
    for minute in dossier.get("minutes") or ():
        problems.extend(bedside.presentation_problems((minute.get("panel") or {}).get("cells")))
        if problems:
            break
    problems.extend(str(item) for item in dossier.get("clock_problems") or ())
    return problems
