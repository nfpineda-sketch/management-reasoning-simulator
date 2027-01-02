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
la norepinefrina y el ácido tranexámico) se publica como **hueco**, con el motivo que el propio adaptador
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

#: Los invariantes de la capa publicada que en el laboratorio **no protegen nada**, y la razón exacta. No se deduce
#: de una lectura del código: se **mide** con un control positivo por invariante (`test_candidate_lab.py::test_i1`),
#: que inyecta la rotura que cada uno busca y comprueba que sabe hablar. Un invariante que calla sobre la
#: trayectoria del laboratorio y habla sobre la rotura inyectada no estaba protegiendo: estaba sin datos.
#:
#: P11-01 (`TD-710` cerrada): los **canales de estado** ya viajan, así que cinco de los seis que estaban sin datos
#: —el libro de sangre, la deuda, la hemoglobina y el registro de cada módulo de enfermedad— ya corren. El que
#: queda es el único que no depende de un canal sino de un **registro de autoridad** que el laboratorio, por su
#: propia compuerta, no puede tener.
VACUOUS_INVARIANTS = {
    "consciousness_follows_a_mechanism": "reads the Amendment-2 overlay, which only an authority record carries, "
                                         "and the lab refuses to run in a process that names an authority flag",
}
#: Los que P11-01 **rescató**, con el canal que les faltaba. Se nombran para que la diferencia con la Fase 10 se
#: pueda leer sin diff, y una prueba comprueba que los cinco hablan ahora sobre la trayectoria del laboratorio.
RESCUED_BY_THE_CHANNELS = {
    "no_effect_before_its_cause": "the blood ledger (state.blood) travels since P11-01",
    "loss_is_not_undone": "the blood ledger (state.blood) travels since P11-01",
    "debt_follows_delivery": "the oxygen debt (state.D) and the demand (state.aux) travel since P11-01",
    "haemoglobin_follows_red_cells_and_volume": "the haemoglobin and the volume (state.hb, state.V) travel",
    "source_control_is_recorded": "each disease module's own record (state.disease) travels since P11-01",
}
WHY_THE_CHANNELS_DO_NOT_TRAVEL = (
    "Until P11-01 the lab handed development_trajectory replay=None, so it read the DERIVED observables of each "
    "minute and not the core's state channels, and six of the eleven invariants had no data. The declared layer now "
    "publishes the channels per minute (ShadowSession.state_channels / replay_primitive) and the lab asks for them "
    "BY ATTRIBUTE, without importing the layer: five of the six run. The sixth needs an authority record, not a "
    "channel, and the lab's own gate forbids an authority flag in its process."
)

#: El único invariante de la capa publicada cuya PREMISA no se cumple en el laboratorio, y por qué.
PREMISE_CHECK = "one_source_for_each_variable"
PREMISE_NOT_MET = "PREMISE_DOES_NOT_HOLD_IN_THE_LAB"
PREMISE_REASON = ("this invariant asks the core's pressure and the room's to be the same number AT A MINUTE THE "
                  "AUTHORITY OWNS. The lab refuses to run in a process that names any authority flag, so no minute "
                  "is owned and the two pressures may differ: the difference is the measurement, not a defect. The "
                  "published reading is kept whole beside this one.")


#: Lo que controlar la fuente **nunca** significa, copiado de la frontera de desarrollo ya publicada
#: (`docs/PHASE3_GI_MANAGEMENT_TRACE.md`). Viaja DENTRO de la lectura para que no se pueda leer sin ello.
SOURCE_CONTROL_IS_NOT = ("controlling the source never means the patient is cured, the bleeding is over, the "
                         "management is complete or the discharge is safe: it is the development boundary, and "
                         "what the record says is that this disease module stopped contributing its share")
#: Por qué el control de la fuente no se ve en ninguna celda del panel. Es el hallazgo, no una disculpa.
NO_OBSERVABLE_SHOWS_CONTROL = ("none of the core's derived observables publishes the source's state: a reader sees "
                               "the haemoglobin stop falling and the refill come back, and never sees that the "
                               "bleeding stopped. Only the disease module's own record says it, and until P11-01 "
                               "that record did not travel to this lab at all (TD-710)")
#: Y por qué el registro, aunque viaje, no es todavía el EFECTO. P11-06.
THE_RECORD_IS_NOT_THE_EFFECT = ("the record says the control happened; it does not say what changed in the patient. "
                               "Within one run that cannot be known: around the control minute the slope of the "
                               "pressure carries the resuscitation that was running at the same time, and in these "
                               "two cases the haemostasis is only reachable WITH blood running, because it is the "
                               "legacy rule that decides the procedure. The effect is read by replaying the same "
                               "captured input without the haemostasis (source_control_effect, P11-06)")


#: Qué mueve hoy el nivel de consciencia del núcleo en esta familia, y qué **no**. Medido, no declarado.
CONSCIOUSNESS_LADDER = (
    "today the level is a ladder read from the pressure and the saturation, with the cuts the profile declares "
    "(pressure_levels, oxygen_levels). The SHARED NEUROLOGIC CHANNEL (N) -- the Amendment 2 and Amendment 7 route -- "
    "travels beside it so that a reader can see whether it takes part. Measured in this lab over 120 minutes of both "
    "cases and both arms: it does not. The level therefore moves with the pressure, not with a neurologic mechanism.")
#: Y la palabra, que el laboratorio no inventa.
CONSCIOUSNESS_WORD_IS_C_D4 = (
    "the core publishes an integer level 0-3 and the room shows a WORD. Which word belongs to which level is the open "
    "faculty decision C-D4, and this lab does not invent it: the cell shows the level and says so (TD-712).")


#: P14-03: las clases de orden con las que la sala pone SOPORTE RESPIRATORIO. Las cuatro ramas que
#: `family_engine` muestra en esa fila son la ventilación invasiva, la VNI, el balón-mascarilla y el dispositivo de
#: oxígeno; de las cuatro, **sólo** la del oxígeno tiene destino en el núcleo, y por eso una orden de cualquiera de
#: las otras tres deja la celda del soporte enseñando un ajuste que no incluye lo que el paciente está recibiendo.
#: Los nombres son los `kind` de las órdenes que **escriben** esos cuatro campos, leídos de `family_engine` por
#: árbol sintáctico y no supuestos: el arnés repite ese barrido y pone esto en rojo si aparece un quinto.
RESPIRATORY_SUPPORT_KINDS = ("bag_mask", "intubation", "niv", "oxygen")


def bedside_channels_missing() -> str:
    from . import bedside
    return bedside.CHANNELS_MISSING


class LabSession:
    """Un encuentro del laboratorio. Lo abre, lo avanza, lo lee y lo guarda. No es un motor."""

    def __init__(self, case_id: str, environ: Mapping[str, str] | None = None, *, encounter_factory=None):
        if str(case_id) not in CASES:
            raise LabRefused(f"{case_id!r} is not one of the lab's cases: {list(CASES)}")
        self._environ = None if environ is None else dict(environ)
        self.mode = self.require_configuration()["mode"]
        import pilot_acceptance
        self.case_id = str(case_id)
        factory = pilot_acceptance.Encounter if encounter_factory is None else encounter_factory
        self.enc = factory(self.case_id)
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
        if getattr(self, "mode", decision["mode"]) != decision["mode"]:
            raise LabRefused("CANDIDATE_LAB_MODE_CHANGED: begin a new encounter")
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
    def replay_primitive(self):
        """La primitiva de repetición que la capa declarada entrega, o `None` si no la entrega.

        Este paquete no importa la capa; la pide **por atributo**, igual que los canales. `None` deja la
        trayectoria con los observables derivados y sin los canales, que es el estado de la Fase 10.
        """
        hand = getattr(self.enc.shadow, "replay_primitive", None)
        if hand is None:
            return None
        try:
            return hand()
        except Exception:
            return None

    def state_channels(self) -> dict:
        """Minuto -> los canales de estado del núcleo, **publicados por la capa declarada** (P11-01).

        Se piden **por atributo** a la sesión de sombra, igual que `minutes`: este paquete no importa la capa, que
        es lo que la guarda de aislamiento fija por nombre. Vacío = no viajaron, y el panel lo dice en la celda en
        vez de dejar un hueco que se leería como «el canal vale cero». Cierra `TD-710`.
        """
        reader = getattr(self.enc.shadow, "state_channels", None)
        if reader is None:
            return {}
        try:
            return dict(reader() or {})
        except Exception:
            return {}

    #: P13-01: la bandera que declara la vía ácido-base del núcleo en ESTE laboratorio. **Apagada por omisión**: sin
    #: ella las tres celdas del gas siguen rehusadas, exactamente como estaban. No está entre las trece condiciones
    #: de `decide()` a propósito --no abre ni cierra el entorno-- y no concede ninguna autoridad: el adaptador
    #: registrado, su perfil, la autoridad viva de desarrollo de presión y sus concesiones no la ven.
    ACID_BASE_FLAG = "MRS_CANDIDATE_LAB_ACID_BASE"
    ACID_BASE_ON = "on"

    def acid_base_declared(self) -> bool:
        """Si esta sesión declara la vía ácido-base. Falso por omisión y ante cualquier otro valor de la bandera."""
        import os
        return str(os.environ.get(self.ACID_BASE_FLAG, "") or "").strip() == self.ACID_BASE_ON

    def blood_gas(self) -> dict:
        """Minuto -> las diez cantidades del gas del núcleo, o `{}` si la vía no está declarada. Nunca lanza.

        Se pide **por atributo** a la sesión de sombra, igual que `state_channels`: este paquete no importa la capa,
        que es lo que la guarda de aislamiento fija por nombre. `{}` = el gas no viajó, y el panel lo dice en la
        celda --rehusada, como siempre-- en vez de dejar un hueco que se leería como «el gas vale cero».

        Qué entrega, exactamente: el gas que el núcleo calcula **con el candidato que el núcleo mismo validó**
        (`clinical_core.acid_base.VALIDATION_CANDIDATE`) y con el bicarbonato y la PaCO2 de llegada que **el banco
        de casos escribe** para este paciente. Ninguna magnitud se elige aquí. La decisión docente `GI-D3` sigue
        **abierta** y por eso el panel marca esas celdas con su propia clase de procedencia y nombra la decisión,
        en vez de presentarlas como el núcleo a secas.
        """
        if not self.acid_base_declared():
            return {}
        reader = getattr(self.enc.shadow, "acid_base_witness", None)
        if reader is None:
            return {}
        try:
            record = dict(reader() or {})
        except Exception:
            return {}
        if record.get("refused"):
            return {}
        return {int(minute): dict(values) for minute, values in dict(record.get("readings") or {}).items()}

    #: P13-03: las etiquetas de perfusión viajan como un canal más, por atributo, sin importar la capa.
    LABELS_FLAG = "MRS_CANDIDATE_LAB_PERFUSION_LABELS"
    LABELS_ON = "on"

    def perfusion_labels_declared(self) -> bool:
        """Apagado por omisión, y sólo «on» lo enciende."""
        import os
        return str(os.environ.get(self.LABELS_FLAG, "")).strip().lower() == self.LABELS_ON

    def perfusion_labels(self) -> dict:
        """Las etiquetas por minuto que la capa declarada publicó, o `{}`.

        Se pide **por atributo** a la sombra, igual que los canales de estado y el gas: este paquete no importa la
        capa de sombra y por eso la guarda de aislamiento no se mueve. Si no está la bandera, si la sombra no
        publica el lector, si lanza o si rehúsa, devuelve `{}` y las celdas quedan vacías diciéndolo.
        """
        if not self.perfusion_labels_declared():
            return {}
        lector = getattr(getattr(self, "enc", None), "shadow", None)
        lector = getattr(lector, "perfusion_labels_witness", None)
        if lector is None:
            return {}
        try:
            salida = lector()
        except Exception:
            return {}
        if not isinstance(salida, dict) or salida.get("refused"):
            return {}
        return salida.get("by_minute") or {}

    #: P13-05: la PALABRA del estado mental viaja por el mismo canal, bajo su propia bandera, porque lo que queda
    #: abierto de `C-D4` es distinto de lo que queda abierto de las etiquetas del relleno --allí nada-- y una
    #: persona docente tiene que poder encender una cosa sin la otra.
    CONSCIOUSNESS_FLAG = "MRS_CANDIDATE_LAB_CONSCIOUSNESS_WORD"

    def consciousness_word_declared(self) -> bool:
        import os
        return str(os.environ.get(self.CONSCIOUSNESS_FLAG, "")).strip().lower() == self.LABELS_ON

    def consciousness_words(self) -> dict:
        """La palabra por minuto, pedida por atributo a la sombra igual que los otros canales, o `{}`."""
        if not self.consciousness_word_declared():
            return {}
        lector = getattr(getattr(self, "enc", None), "shadow", None)
        lector = getattr(lector, "consciousness_word_witness", None)
        if lector is None:
            return {}
        try:
            salida = lector()
        except Exception:
            return {}
        if not isinstance(salida, dict) or salida.get("refused"):
            return {}
        return salida.get("by_minute") or {}

    #: P14-01: el SOPORTE APLICADO. El núcleo lo lleva como un **ajuste** y no como un canal --lo dice el propio
    #: núcleo: «``fio2`` is a support setting, not a channel»-- y la sala muestra un **dispositivo**. La bandera
    #: existe para que esa celda se pueda encender aparte, y está **apagada por omisión** como las otras tres.
    SUPPORT_FLAG = "MRS_CANDIDATE_LAB_RESPIRATORY_SUPPORT"

    def applied_support_declared(self) -> bool:
        import os
        return str(os.environ.get(self.SUPPORT_FLAG, "")).strip().lower() == self.LABELS_ON

    def applied_support(self) -> dict:
        """Minuto -> el ajuste de soporte que el núcleo recibió, o `{}`. Nunca lanza y nunca inventa un dispositivo.

        Viene de los CANALES DE ESTADO que la capa ya publica (`fio2`): no hay plomería nueva, porque el ajuste ya
        viajaba y lo que faltaba era declararlo en la tabla de procedencia del panel. Es la **ejecución logística**
        del oxígeno, no una respuesta fisiológica, y la celda lo dice.
        """
        if not self.applied_support_declared():
            return {}
        try:
            return {int(minuto): {"fio2": dict(fila or {}).get("fio2")}
                    for minuto, fila in self.state_channels().items()}
        except Exception:
            return {}

    #: P14-03: la RESPUESTA FISIOLÓGICA del par del mandato. Va en su propia bandera, apagada por omisión, porque
    #: lo que queda abierto de ella —si la carga respiratoria de esta familia puede leerse como su carga
    #: circulatoria— es distinto de lo que queda abierto de las otras tres, y una persona docente tiene que poder
    #: encender una cosa sin la otra.
    WORK_OF_BREATHING_FLAG = "MRS_CANDIDATE_LAB_WORK_OF_BREATHING"

    def work_of_breathing_declared(self) -> bool:
        import os
        return str(os.environ.get(self.WORK_OF_BREATHING_FLAG, "")).strip().lower() == self.LABELS_ON

    def work_of_breathing_words(self) -> dict:
        """Minuto -> la palabra del esfuerzo, pedida por atributo a la sombra igual que las otras tres, o `{}`.

        Un minuto que la sombra **rehúsa** porque ahí la palabra dependería del soporte ventilatorio no aparece: la
        celda queda vacía y dice por qué, en vez de rellenarse suponiendo que no hay soporte puesto.
        """
        if not self.work_of_breathing_declared():
            return {}
        lector = getattr(getattr(self, "enc", None), "shadow", None)
        lector = getattr(lector, "work_of_breathing_witness", None)
        if lector is None:
            return {}
        try:
            salida = lector()
        except Exception:
            return {}
        if not isinstance(salida, dict) or salida.get("refused"):
            return {}
        return salida.get("by_minute") or {}

    #: P14-02: la SEXTA intervención. Apagada por omisión, y sólo «on» la enciende.
    NOREPINEPHRINE_FLAG = "MRS_CANDIDATE_LAB_NOREPINEPHRINE"

    def norepinephrine_declared(self) -> bool:
        import os
        return str(os.environ.get(self.NOREPINEPHRINE_FLAG, "")).strip().lower() == self.LABELS_ON

    def norepinephrine(self) -> dict:
        """Las TRES capas de la norepinefrina, separadas. Pedida **por atributo**, igual que los otros testigos.

        `TD-910`: la **orden solicitada**, su **ejecución logística** y su **efecto fisiológico** son tres hechos de
        tres fuentes distintas, y el mandato exige no confundirlos. Las dos primeras son hechos del motor heredado y
        existen aunque el núcleo no represente el fármaco; la tercera es la diferencia entre dos corridas del mismo
        insumo capturado, una con el escritor del soporte vasoconstrictor común y otra sin él.

        Sin la bandera devuelve el motivo y **nada más**: ni orden, ni ejecución, ni efecto.
        """
        if not self.norepinephrine_declared():
            return {"record_type": "CANDIDATE_LAB_TONE_SUPPORT_WITNESS", "ordered": [], "executed": [], "effect": {},
                    "refused": f"{self.NOREPINEPHRINE_FLAG} is not set in this process"}
        lector = getattr(getattr(self, "enc", None), "shadow", None)
        lector = getattr(lector, "tone_support_witness", None)
        if lector is None:
            return {"record_type": "CANDIDATE_LAB_TONE_SUPPORT_WITNESS", "ordered": [], "executed": [], "effect": {},
                    "refused": "the declared layer does not publish a tone-support witness"}
        try:
            return dict(lector() or {})
        except Exception as error:
            return {"record_type": "CANDIDATE_LAB_TONE_SUPPORT_WITNESS", "ordered": [], "executed": [], "effect": {},
                    "refused": f"{type(error).__name__}: {error}"}

    @staticmethod
    def _merged_labels(etiquetas, palabras, minuto, esfuerzo=None):
        """Las etiquetas de un minuto más sus palabras, si sus banderas están puestas. Nunca lanza.

        Cada palabra entra sólo si su propia lectura la trajo para **este** minuto: un minuto que un testigo rehúsa
        no deja la clave puesta, y por eso la celda sale vacía diciéndolo en vez de con la del minuto anterior.
        """
        fila = dict(etiquetas.get(int(minuto)) or {})
        palabra = (palabras.get(int(minuto)) or {}) if palabras else {}
        if palabra.get("mental_status"):
            fila["mental_status"] = palabra["mental_status"]
        trabajo = (esfuerzo.get(int(minuto)) or {}) if esfuerzo else {}
        if trabajo.get("work_of_breathing"):
            fila["work_of_breathing"] = trabajo["work_of_breathing"]
        return fila or None

    def panel(self, minute: int | None = None) -> dict:
        """El panel del paciente para un minuto del núcleo, o para el último. Nunca el estado heredado."""
        from . import bedside
        minutes = self.core_minutes
        if not minutes:
            return bedside.panel(None, channels=None)
        chosen = minutes[-1] if minute is None else next(
            (item for item in minutes if int(item.minute) == int(minute)), minutes[-1])
        channels, gas = self.state_channels(), self.blood_gas()
        etiquetas, palabras, ajustes = self.perfusion_labels(), self.consciousness_words(), self.applied_support()
        esfuerzo = self.work_of_breathing_words()
        return bedside.panel(dict(chosen.derived), channels=channels.get(int(chosen.minute)),
                             gas=gas.get(int(chosen.minute)),
                             settings=ajustes.get(int(chosen.minute)),
                             support_gaps=self.support_not_received_by_the_core(),
                             label_refusals=self._label_refusals(int(chosen.minute)),
                             labels=self._merged_labels(etiquetas, palabras, chosen.minute, esfuerzo))

    def _label_refusals(self, minuto: int) -> dict:
        """Por qué la capa declarada **rehusó** la etiqueta de un campo en ESTE minuto, cuando lo sabe. Nunca lanza.

        Hoy sólo uno: el minuto en que la palabra del esfuerzo dependería de si hay soporte ventilatorio puesto, que
        el núcleo no recibe. Distinguirlo de «no viajó» es exactamente lo que el mandato pide no confundir.
        """
        if not self.work_of_breathing_declared():
            return {}
        lector = getattr(getattr(self, "enc", None), "shadow", None)
        lector = getattr(lector, "work_of_breathing_witness", None)
        if lector is None:
            return {}
        try:
            salida = lector() or {}
            if int(minuto) in {int(item) for item in (salida.get("support_dependent_minutes") or ())}:
                return {"work_of_breathing": str(salida.get("support_dependent_because") or "")}
        except Exception:
            return {}
        return {}

    def support_not_received_by_the_core(self) -> tuple:
        """Las clases de orden de SOPORTE RESPIRATORIO que este encuentro aplicó y el núcleo **no** recibió.

        P14-03, medido sobre una sesión real: una orden de VNI en un caso de GI se ejecuta, la sala pasa a mostrar
        «NIV», el propio motor lleva su FiO₂ a 0,60 y el núcleo se queda en 0,21 —hueco de mapeo declarado, `kind =
        "niv"`—, de modo que la tabla de comparación certificada registra una divergencia de `fio2`, que declara
        `exact`. Sin esto la celda del soporte enseñaría 0,21 mientras el paciente respira al 60 %. Nunca lanza.
        """
        try:
            huecos = list(self.unrepresented_orders() or ())
        except Exception:
            return ()
        return tuple(sorted({str(hueco.get("kind")) for hueco in huecos
                             if str(hueco.get("kind")) in RESPIRATORY_SUPPORT_KINDS}))

    # -- P11-02: el testigo ácido-base, que NO es el gas de este paciente ----------------------------------
    def acid_base_witness(self) -> dict:
        """Lo que el gas **haría** si `GI-D3` declarara el candidato que el núcleo ya validó. Pedido por atributo.

        Las tres celdas del gas del panel siguen **vacías** y siguen diciendo que el núcleo se niega: esta lectura va
        **aparte** y nunca las rellena. Es la alternativa transparente que el mandato pide cuando falta una decisión,
        no la decisión.
        """
        reader = getattr(self.enc.shadow, "acid_base_witness", None)
        if reader is None:
            return {"record_type": "CANDIDATE_LAB_ACID_BASE_WITNESS", "readings": {},
                    "refused": "the declared layer does not publish an acid-base witness"}
        try:
            return dict(reader() or {})
        except Exception as error:
            return {"record_type": "CANDIDATE_LAB_ACID_BASE_WITNESS", "readings": {},
                    "refused": f"{type(error).__name__}: {error}"}

    # -- P11-05: la consciencia, su mecanismo y el canal que no la mueve -----------------------------------
    def consciousness(self) -> dict:
        """El nivel de consciencia por minuto, **con qué lo movió** y con el canal neurológico al lado.

        El panel muestra el nivel entero que el núcleo publica y **no inventa la palabra** (`C-D4`, abierta). Lo que
        esta lectura añade es el mecanismo, que es lo que hace falta para juzgarlo: hoy el nivel es una **escalera
        leída de la presión y de la saturación** —los cortes que el perfil declara—, y el **canal neurológico
        compartido** (`N`, la vía de la Enmienda 2 y de la 7) viaja al lado para que se vea si participa o no.

        No calcula ningún nivel ni elige ningún corte: lee el nivel que el núcleo publicó, los cortes que el perfil
        declara y el canal que la capa publica.
        """
        channels = self.state_channels()
        profile = getattr(getattr(self.enc.shadow, "runner", None), "profile", None)
        cuts = {"pressure_levels": [list(item) for item in (getattr(profile, "pressure_levels", ()) or ())],
                "oxygen_levels": [list(item) for item in (getattr(profile, "oxygen_levels", ()) or ())]}
        rows = []
        for item in self.core_minutes:
            derived = dict(item.derived)
            minute = int(item.minute)
            rows.append({"minute": minute, "level": derived.get("consciousness_level"),
                         "map": derived.get("map"), "sbp": derived.get("sbp"), "spo2": derived.get("spo2"),
                         "neurologic_channel_N": (channels.get(minute) or {}).get("N")})
        levels = sorted({row["level"] for row in rows if row["level"] is not None})
        neurologic = [row["neurologic_channel_N"] for row in rows if row["neurologic_channel_N"] is not None]
        return {
            "record_type": "CANDIDATE_PHYSIOLOGY_LAB_CONSCIOUSNESS",
            "minutes": rows, "levels_seen": levels, "it_moves": len(levels) > 1,
            "declared_cuts": cuts,
            "the_neurologic_channel_moved": bool(neurologic) and len({round(value, 9)
                                                                      for value in neurologic}) > 1,
            "neurologic_channel_range": ([min(neurologic), max(neurologic)] if neurologic else None),
            "what_moves_it_today": CONSCIOUSNESS_LADDER,
            "the_word_is_not_invented": CONSCIOUSNESS_WORD_IS_C_D4,
        }

    # -- P11-04: el lactato y la constante que decide su signo ---------------------------------------------
    def lactate_sensitivity(self) -> dict:
        """Qué haría el lactato de esta corrida en cada posición declarada de la banda de `τ_L`. Por atributo.

        El lactato **ya** es un campo del núcleo en el panel y **no se mueve**: lo que esta lectura añade es por
        qué, y que su dirección la decide una constante que nadie ha elegido. No elige ninguna.
        """
        reader = getattr(self.enc.shadow, "lactate_sensitivity", None)
        if reader is None:
            return {"record_type": "CANDIDATE_LAB_LACTATE_SENSITIVITY", "positions": {},
                    "refused": "the declared layer does not publish a lactate sensitivity"}
        try:
            return dict(reader() or {})
        except Exception as error:
            return {"record_type": "CANDIDATE_LAB_LACTATE_SENSITIVITY", "positions": {},
                    "refused": f"{type(error).__name__}: {error}"}

    # -- P11-03: el CONTROL DE LA FUENTE y sus efectos -----------------------------------------------------
    def source_control(self) -> dict:
        """Lo que cada módulo de enfermedad registra de sí mismo, minuto a minuto, y el EFECTO medido del control.

        No añade ninguna cantidad ni ningún parámetro: lee `state.disease`, que la capa declarada ya publica desde
        P11-01, y mide sobre el libro de sangre del propio núcleo lo que el control de la fuente hizo. Es el único
        sitio del laboratorio donde el control de la fuente es visible, porque **ningún observable derivado lo
        publica**: un residente ve caer la hemoglobina, no ve que el sangrado se detuvo.

        `rate_ml_per_min_before` / `_after` son la pendiente real de `shed_ml` a cada lado del minuto del control,
        calculada de los dos extremos del tramo; no son un parámetro, son una **lectura** de la trayectoria. Con
        menos de dos minutos a un lado, ese lado sale `None` en vez de una cifra inventada de un solo punto.
        """
        channels = self.state_channels()
        if not channels:
            return {"record_type": "CANDIDATE_PHYSIOLOGY_LAB_SOURCE_CONTROL", "modules": {},
                    "why": bedside_channels_missing()}
        minutes = sorted(int(key) for key in channels)
        names: list = []
        for minute in minutes:
            for name in (channels[minute].get("disease") or {}):
                if name not in names:
                    names.append(str(name))
        modules: dict = {}
        for name in names:
            series = [(minute, dict((channels[minute].get("disease") or {}).get(name) or {}))
                      for minute in minutes if (channels[minute].get("disease") or {}).get(name) is not None]
            controlled = next((minute for minute, row in series if row.get("controlled_at") is not None), None)
            fractions = [(minute, row.get("bleeding_fraction")) for minute, row in series
                         if row.get("bleeding_fraction") is not None]
            changes = [(minute, value) for index, (minute, value) in enumerate(fractions)
                       if index == 0 or value != fractions[index - 1][1]]
            modules[name] = {
                "controlled_at": (None if controlled is None
                                  else series[[m for m, _ in series].index(controlled)][1].get("controlled_at")),
                "first_minute_the_record_shows_control": controlled,
                "remaining_share_of_the_source": dict(series[-1][1]).get("bleeding_fraction") if series else None,
                "every_change_of_the_remaining_share": [{"minute": minute, "share": value}
                                                        for minute, value in changes],
                "shed_ml_at_the_last_minute": (channels[minutes[-1]].get("blood") or {}).get("shed_ml"),
                **self._shed_rates(channels, minutes, controlled),
                "what_control_does_not_mean": SOURCE_CONTROL_IS_NOT,
            }
        return {"record_type": "CANDIDATE_PHYSIOLOGY_LAB_SOURCE_CONTROL", "modules": modules,
                "read_from": "clinical_core state.internal['disease_module:<name>'], published per minute by the "
                             "declared layer (P11-01); no quantity is computed here",
                "no_derived_observable_publishes_it": NO_OBSERVABLE_SHOWS_CONTROL,
                "the_record_is_not_the_effect": THE_RECORD_IS_NOT_THE_EFFECT}

    # -- P11-06: los EFECTOS del control de la fuente, campo por campo ------------------------------------
    def source_control_effect(self) -> dict:
        """Qué separó al paciente de su propio curso **sin** el control, campo por campo y con su procedencia.

        `source_control()` dice **que** el control ocurrió; esto dice **qué cambió**. La comparación no se hace aquí:
        la capa declarada repite el mismo insumo capturado con el contribuidor de la hemostasia quitado y devuelve
        las dos series (`ShadowSession.source_control_effect`), pedida **por atributo** como los canales. Esta capa
        sólo la presenta: pone la procedencia de cada campo —la misma del panel, no una segunda— y el redondeo con
        el que un residente leería el número, que es lo que decide si la diferencia **se ve** o no.

        No calcula ninguna cantidad, no elige ninguna magnitud y no muestra ninguno de los cinco desenlaces del
        procedimiento salvo el único que el núcleo certificado produce: los otros cuatro se **nombran** con la razón
        por la que no tienen observable aquí.
        """
        from . import source_effect
        reader = getattr(self.enc.shadow, "source_control_effect", None)
        if reader is None:
            return source_effect.panel({"record_type": "CANDIDATE_LAB_SOURCE_CONTROL_EFFECT", "quantities": {},
                                        "refused": "the declared layer does not publish a source-control effect"})
        try:
            return source_effect.panel(reader())
        except Exception as error:
            return source_effect.panel({"record_type": "CANDIDATE_LAB_SOURCE_CONTROL_EFFECT", "quantities": {},
                                        "refused": f"{type(error).__name__}: {error}"})

    @staticmethod
    def _shed_rates(channels: Mapping, minutes: list, controlled: int | None) -> dict:
        """La pendiente de `shed_ml` antes y después del minuto del control. Dos puntos por lado o `None`."""
        def shed(minute):
            value = (channels[minute].get("blood") or {}).get("shed_ml")
            return None if value is None else float(value)

        def slope(first, last):
            if last - first < 1:
                return None
            start, end = shed(first), shed(last)
            return None if start is None or end is None else round((end - start) / (last - first), 4)

        if controlled is None:
            return {"rate_ml_per_min_before": slope(minutes[0], minutes[-1]), "rate_ml_per_min_after": None,
                    "the_source_was_never_controlled_in_this_run": True}
        return {"rate_ml_per_min_before": slope(minutes[0], controlled),
                "rate_ml_per_min_after": slope(controlled, minutes[-1]),
                "the_source_was_never_controlled_in_this_run": False}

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

        `replay` es la ÚNICA primitiva de repetición, que la capa declarada **entrega** (P11-01,
        `ShadowSession.replay_primitive()`). Hasta la Fase 10 iba `None`, y por eso la trayectoria del laboratorio
        llevaba los observables derivados y **no** los canales de estado, de modo que seis de los once invariantes
        se quedaban sin datos (`TD-710`). Ahora los canales viajan y esos seis sí corren; cuáles protegen de verdad
        se **mide**, no se declara (`test_candidate_lab.py`).
        """
        import development_trajectory as dt
        return dt.trajectory(case_id=self.case_id, path_id=str(path_id), shadow=self.enc.shadow,
                             overlay_rows=None, entries=list(self.enc.entries),
                             replay=self.replay_primitive())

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
            "invariants_rescued_by_the_state_channels": dict(RESCUED_BY_THE_CHANNELS),
            "state_channels_travelled": bool(self.state_channels()),
        }

    def dossier(self, path_id: str = "interactive") -> dict:
        """El expediente de una trayectoria: todo lo que hace falta para reproducirla y para juzgarla después."""
        import development_trajectory as dt
        from . import bedside
        from . import identity as identity_module
        record = dict(self.enc.shadow.record())
        channels, gas = self.state_channels(), self.blood_gas()
        etiquetas, palabras, ajustes = self.perfusion_labels(), self.consciousness_words(), self.applied_support()
        esfuerzo, huecos = self.work_of_breathing_words(), self.support_not_received_by_the_core()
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
                         "panel": bedside.panel(dict(item.derived), channels=channels.get(int(item.minute)),
                                                gas=gas.get(int(item.minute)),
                                                settings=ajustes.get(int(item.minute)),
                                                support_gaps=huecos,
                                                label_refusals=self._label_refusals(int(item.minute)),
                                                labels=self._merged_labels(etiquetas, palabras,
                                                                           item.minute, esfuerzo))}
                        for item in self.core_minutes],
            "source_control": self.source_control(),
            "source_control_effect": self.source_control_effect(),
            "acid_base_witness": self.acid_base_witness(),
            "norepinephrine": self.norepinephrine(),
            "lactate_sensitivity": self.lactate_sensitivity(),
            "consciousness": self.consciousness(),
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
    if (dossier.get("development_gi_route") or {}).get("halted"):
        problems.append("GI development encounter halted for a technical refusal; not judgeable as a completed course")
    return problems
