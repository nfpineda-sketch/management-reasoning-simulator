"""Condición 4 del punto 5: **mostrar la procedencia de los observables**, campo por campo.

EL DENOMINADOR ES LO QUE EL RESIDENTE VE. Los mismos **17 campos** que `docs/PHASE9_GI_DOMAIN_SEQUENCE.md` §3
contó —once del panel de constantes, uno del examen y cinco del laboratorio—, no las cantidades que el núcleo
calcula: contar sobre el núcleo daría un porcentaje más alto y mediría otra cosa.

CUATRO CLASES DE PROCEDENCIA, Y LAS DOS ÚLTIMAS SON LAS HONESTAS:

  * `COMMON_CORE_SHADOW` -- el núcleo produce **esta misma cantidad**; el puente de nombres viaja declarado. El
    número sale de los observables derivados del minuto o, desde P11-01, de un **canal de estado** que la capa
    declarada publica (`state:<canal>`; hoy, la hemoglobina).
  * `CORE_PRODUCES_ANOTHER_QUANTITY` -- el núcleo produce algo **emparentado pero distinto** de lo que el
    residente lee. Hoy hay exactamente uno: el estado de consciencia, que el núcleo publica como un **nivel entero**
    (`consciousness_level`, 0 a 3) y que la sala muestra como una **palabra** (`mental_status`). El laboratorio
    enseña el nivel y **no inventa la palabra**: qué palabra corresponde a qué nivel es la decisión docente `C-D4`,
    que sigue abierta, y el repositorio no la declara.
  * `CORE_REFUSES_FOR_THIS_PROFILE` (P11-02) -- el núcleo **tiene la física entera** de esta cantidad y se **niega**
    a producirla para ESTE perfil, porque el perfil comprometido de la familia no declara las ganancias que esa
    física exige. Hoy son las tres del gas: pH, PaCO₂ y bicarbonato. No es un hueco del modelo, es una **decisión
    docente abierta con nombre** (`GI-D3`), y distinguir las dos cosas es la información que le falta a quien revisa.
  * `NOT_PRODUCED_BY_THE_CORE` -- el núcleo no produce nada para este campo. **No se rellena en silencio con el
    valor heredado**: la celda dice que el núcleo no lo produce. Hoy son cuatro etiquetas que ningún motor común
    deriva.

POR QUÉ NO ES EL MISMO CONJUNTO DEL TECHO PUBLICADO. El techo de la **transferencia** es 8 de 17 (presión,
frecuencia cardíaca, relleno con sus dos etiquetas, perfusión del examen y consciencia) porque una autoridad sólo
sabe escribir en `state["observable"]` y el laboratorio no está ahí. El laboratorio **no escribe nada**: lee el
valor del núcleo y lo muestra. Por eso entran el **lactato**, la **frecuencia respiratoria** y, desde P11-01, la
**hemoglobina**, que la transferencia no puede llevar, y salen las **dos etiquetas** del relleno, la **perfusión del
examen** y la **palabra** de la consciencia, que el núcleo no deriva. Las dos cuentas **no son el mismo conjunto**.

EL REDONDEO ES COPIADO Y SE DICE. Entero para presión, frecuencia cardíaca y frecuencia respiratoria; un decimal
para el relleno, el lactato y la hemoglobina; dos para el pH. Viene del motor heredado y de su laboratorio
(`family_engine::_surface`, `family_engine::_diagnostic`), igual que lo copió `docs/PHASE9_GI_DOMAIN_SEQUENCE.md`.
No es una magnitud del núcleo, no se eligió aquí y no está validada clínicamente. Se copia para una sola cosa:
poder preguntar por el número que el residente vería, en lugar del número interno, que es la pregunta equivocada.
"""
from __future__ import annotations

from typing import Any, Mapping

#: El nombre del motor que las vistas publicadas ya usan para el núcleo común en sombra. **No se escribe aquí**: se
#: lee de las dos vistas, para que un cambio de nombre en ellas no deje a este paquete afirmando otra cosa. Las dos
#: declaran el mismo nombre, y una prueba lo exige.
def _engine_name() -> str:
    import perfusion_view
    import physiology_view
    if physiology_view.COMMON_CORE_SHADOW != perfusion_view.COMMON_CORE_SHADOW:
        raise RuntimeError("the two published views disagree about the common core's engine name")
    return str(physiology_view.COMMON_CORE_SHADOW)

#: Las CUATRO clases de procedencia de una celda.
FROM_THE_CORE = "COMMON_CORE_SHADOW"
ANOTHER_QUANTITY = "CORE_PRODUCES_ANOTHER_QUANTITY"
NOT_PRODUCED = "NOT_PRODUCED_BY_THE_CORE"
#: P11-02: el núcleo **tiene** la física entera de esta cantidad y se **niega** a producirla para ESTE perfil,
#: porque el perfil comprometido de la familia no declara las ganancias que esa física exige. No es lo mismo que
#: `NOT_PRODUCED_BY_THE_CORE` —que dice que no existe nada— y la diferencia es la información que le falta a quien
#: revisa: una es un hueco del modelo, la otra es una **decisión docente abierta** con nombre.
REFUSED_FOR_THIS_PROFILE = "CORE_REFUSES_FOR_THIS_PROFILE"
#: P13-01: el núcleo produce la cantidad entera **con el candidato de la decisión abierta declarado**. No es
#: `COMMON_CORE_SHADOW`, porque el perfil comprometido de la familia sigue sin declarar la vía y la negativa de
#: arriba sigue en pie; y no es `CORE_REFUSES_FOR_THIS_PROFILE`, porque la celda **sí** trae el número que el núcleo
#: calcula cuando la vía se le declara. La diferencia es exactamente la que le falta a quien revisa: este número
#: depende de una decisión docente **abierta**, y la clase lo dice en la propia celda. Las magnitudes del candidato
#: se leen del núcleo (`clinical_core.acid_base.VALIDATION_CANDIDATE`) y el bicarbonato y la PaCO2 de llegada los
#: escribe el banco de casos: **ninguna se elige aquí**. Apagado por omisión: sin el gas, la celda vuelve a
#: `CORE_REFUSES_FOR_THIS_PROFILE`, idéntica a como estaba.
FROM_THE_CORE_UNDER_AN_OPEN_DECISION = "COMMON_CORE_SHADOW_UNDER_AN_OPEN_FACULTY_DECISION"
#: El prefijo con el que un campo declara que su número viene del GAS del núcleo, que no viaja en `derived` para
#: ninguna de las seis familias --ni siquiera para las cinco que declaran la vía-- porque `derived.respiration` es
#: una lectura aparte de la trayectoria. Medido: `trajectory.derived()` publica 16 claves y ninguna es del gas.
GAS_PREFIX = "gas:"
#: P14-01: el prefijo con el que un campo declara que su número es un **AJUSTE DE SOPORTE** del núcleo y no un
#: observable ni un canal. La distinción no se inventa aquí: la declara el propio núcleo, en el docstring de
#: `clinical_core.state.CoreState` --«``fio2`` is a support setting, not a channel»--, y es exactamente la que el
#: mandato pide mantener: el **soporte aplicado** es lo que el paciente recibe, no lo que su fisiología hace con
#: ello. Un ajuste **no** cuenta entre los observables gobernados por el núcleo, y por eso tiene su propio prefijo
#: en vez de entrar con los canales de estado, que sí cuentan.
SETTING_PREFIX = "setting:"
SETTING_MISSING = ("the declared layer did not publish this minute's support settings, so the cell stays empty and "
                   "says so: it is NEVER filled with the legacy engine's device label")
#: P14-03: por qué un ajuste que SÍ viajó puede no ser todo el soporte que el paciente está recibiendo. Medido en
#: una sesión real: con una orden de VNI la sala pasa a «NIV», el propio motor heredado lleva su FiO₂ a 0,60 y el
#: núcleo se queda en 0,21, porque ningún adaptador registrado mapea la VNI; la tabla de comparación certificada
#: registra ahí una divergencia de `fio2`, que declara `exact`. Decir el número sin decir esto sería enseñar aire
#: ambiente para un paciente con mascarilla puesta.
SETTING_INCOMPLETE = ("this encounter applied respiratory support the core did NOT receive, so this setting is not "
                      "the whole support in place: the orders named here have no core target, and the core's "
                      "setting carries only what reached it")
#: Por qué una celda del gas puede salir rehusada aun con la vía declarada: la capa no pudo repetir el insumo.
GAS_MISSING = ("the declared layer could not replay this run's captured input, so the core's blood gas did not "
               "travel for this minute: the cell is refused because the reading is missing, not because the "
               "quantity is zero")
#: Qué decisión docente es la que sigue abierta, nombrada en la propia celda.
GAS_OPEN_DECISION = "GI-D3"
#: P13-03: la **sexta** clase. El NÚMERO es del núcleo --el relleno capilar, uno de los observables que ya gobierna--
#: y la REGLA que lo convierte en etiqueta es la del motor heredado, copiada a la capa y **fijada contra su fuente
#: por el AST**. Las dos mitades se nombran porque son distintas: decir sólo «del núcleo» ocultaría que los cortes no
#: son suyos, y decir «no producida» --que es lo que decía antes-- ocultaba que el número sí lo es y que la etiqueta
#: no hay que inventarla. No es una decisión docente abierta, a diferencia del gas: no se elige nada.
FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE = "CORE_NUMBER_WITH_THE_LEGACY_LABEL_RULE"
LABEL_PREFIX = "label:"
#: P13-05: el nombre de la decisión que sigue abierta sobre la palabra del estado mental. Se **copia** del sitio
#: donde la capa la declara, y el arnés exige que las dos coincidan, para que no haya dos nombres de lo mismo.
CONSCIOUSNESS_OPEN_DECISION = "C-D4"
LABELS_MISSING = ("the declared layer did not publish this minute's perfusion labels, so the cell stays empty and "
                  "says so: it is NEVER filled with the legacy engine's own label")

#: El redondeo, copiado. `None` = no se redondea (una palabra, una etiqueta).
ROUNDING = {"sbp": 0, "dbp": 0, "map": 0, "hr": 0, "respiratory_rate": 0, "spo2": 0,
            "crt": 1, "lactate_mmol_l": 1, "hemoglobin_g_dl": 1, "ph": 2, "respiratory_support": 2,
            "pco2_mm_hg": 0, "bicarbonate_mmol_l": 1}
ROUNDING_PROVENANCE = ("family_engine::_surface and family_engine::_diagnostic: the legacy engine's own rounding, "
                       "copied so the question is about the number a resident would read. Not a core magnitude, "
                       "not chosen here, not clinically validated.")


class Field:
    """Un campo que el residente ve: dónde vive en la sala, qué publica el núcleo para él, y de qué grupo es."""

    __slots__ = ("key", "label", "units", "group", "core", "provenance", "why", "missing")

    def __init__(self, key: str, label: str, units: str, group: str, core: str | None, provenance: str, why: str,
                 missing: str | None = None):
        self.key, self.label, self.units, self.group = key, label, units, group
        self.core, self.provenance, self.why = core, provenance, why
        #: P14-01: para un campo que el núcleo **no produce**, QUÉ MECANISMO falta, medido y no supuesto. Un campo
        #: así sin esto es un problema de presentación, y hay un control que lo comprueba: «no producido» a secas
        #: no le dice a quien revisa si falta un escritor, una regla, una decisión o la física entera.
        self.missing = missing

    def to_dict(self) -> dict:
        return {"key": self.key, "label": self.label, "units": self.units, "group": self.group,
                "core_key": self.core, "provenance": self.provenance, "why": self.why,
                "missing_mechanism": self.missing}


PANEL, EXAM, LAB = "vitals_panel", "examination", "laboratory"

#: Los 17 campos. El orden es el de la cuenta publicada: panel, examen, laboratorio.
FIELDS = (
    Field("sbp", "Systolic pressure", "mmHg", PANEL, "sbp", FROM_THE_CORE,
          "arterial pressure from the pump's output and the vascular tone"),
    Field("dbp", "Diastolic pressure", "mmHg", PANEL, "dbp", FROM_THE_CORE,
          "arterial pressure from the pump's output and the vascular tone"),
    Field("map", "Mean arterial pressure", "mmHg", PANEL, "map", FROM_THE_CORE,
          "derived from the systolic and the diastolic"),
    Field("hr", "Heart rate", "/min", PANEL, "monitor_rate_bpm", FROM_THE_CORE,
          "the rhythm's rate with the sympathetic composition"),
    Field("spo2", "Oxygen saturation", "%", PANEL, "spo2", FROM_THE_CORE,
          "gas exchange from the lung water, with the inspired fraction"),
    Field("respiratory_support", "Respiratory support", "label", PANEL, "setting:fio2", ANOTHER_QUANTITY,
          "P14-01: the previous declaration (\"the core publishes no support label\") was measurably wrong in one "
          "half and right in the other, and the two halves are the distinction the mandate asks for. The APPLIED "
          "SUPPORT does reach the core: the family's registered adapter maps an oxygen order to "
          "clinical_core.interventions.oxygen.Oxygen, which writes a SettingChange on fio2, and the core itself "
          "calls it what it is -- \"fio2 is a support setting, not a channel\" (clinical_core.state.CoreState). So "
          "the lab shows the FRACTION the core received and does NOT invent the device. The device is not "
          "recoverable from the fraction, measured on the legacy rule: 0.85 is reached by the non-rebreather, by a "
          "bag-mask and by an 85% ventilator setting, and 0.45 by a nasal cannula at EVERY flow at or above 6 "
          "L/min (the cap), so fraction -> device is not a function. And three of the four branches the room shows "
          "-- invasive ventilation, NIV and bag-mask -- have no core target at all (the registered opioid adapter "
          "declares it verbatim: \"bag-mask has no core target (P2K-3 recruitment is off)\"). A setting is NOT "
          "counted among the observables the core governs: what the patient receives is not what the patient does "
          "with it"),
    Field("respiratory_rate", "Respiratory rate", "/min", PANEL, "respiratory_rate", FROM_THE_CORE,
          "the composed respiratory drive times the central availability"),
    Field("work_of_breathing", "Work of breathing", "label", PANEL, "label:work_of_breathing",
          FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE,
          "P14-03: the PHYSIOLOGICAL RESPONSE half of the mandate's distinction. The four mechanisms P14-01 "
          "measured as missing are all still missing -- and they were all measured on the core's DISTRESS channel "
          "(aux.respiratory_distress, P2T-1): it is 0.0 in every minute of both cases, both of its readers are "
          "None in the committed profile, the core declares \"no WOB mapping exists\", and it is 0.0 in 23 of the "
          "25 anchorable cases, moving only in pneumonia. What was NOT measured is that the respiratory load of "
          "THIS family is not the distress channel at all: faculty decision 9 of 2026-09-21 put each family's "
          "determinant in its own pathophysiology, and for the gastrointestinal bleed the determinant is the "
          "CIRCULATION -- `effort = 1 + (circulation - 1)`, one line of family_engine, pinned here by the AST. And "
          "the legacy circulation IS a core quantity: the core's own certified comparison table declares it "
          "`exact` against state.V, converted by the factor the core itself publishes "
          "(clinical_core.derived.LEGACY_ML_PER_CIRCULATION_UNIT). So the NUMBER is the core's and the rule that "
          "turns it into a word is the legacy engine's -- called, not reimplemented, with its per-family "
          "coefficient (3.0) and its five-word ladder -- and the baseline word is the case's. Nothing is chosen "
          "here. What stays OPEN, and is not answered: whether this family's respiratory load may be read as its "
          "circulatory burden at all; the core puts respiratory load in its own channel, which in this family has "
          "neither writer nor reader (S-3 / TD-453). And the cell is REFUSED for any minute in which the exhaustion "
          "clock's window is full, because the word would then depend on whether ventilatory support is applied and "
          "the core receives none of the three ventilatory branches: measured, no registered adapter maps invasive "
          "ventilation, NIV or bag-mask",
          "(1) NO WRITER for the core's own distress channel: the two GI cases declare "
          "arrival_respiratory_distress = 0.0 and no contributor of the family writes a DistressChange, so that "
          "channel is identically 0.0 in every minute of both cases. (2) NO READER: the committed profile leaves "
          "both of its readers UNSET (distress_to_respiratory_drive_gain and distress_to_sympathetic_gain are "
          "None). (3) NO RULE from distress to visible effort: the core declares none, and inventing the cuts "
          "would be choosing magnitudes. (4) The core's one respiratory quantity that moves here is the effective "
          "alveolar ventilation, which is ventilatory EFFICACY and which the faculty decision that created this "
          "field keeps explicitly apart from the load and the visible effort. None of that changed; what changed "
          "is that this family's load is not that channel. This text is what the cell says when the declared "
          "layer's word does not travel"),
    Field("crt", "Capillary refill", "s", PANEL, "crt_s", FROM_THE_CORE,
          "the arrival refill plus the output deficit: a perfusion mechanism, never a pressure threshold"),
    Field("extremities", "Extremities", "label", PANEL, "label:extremities",
          FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE,
          "P13-03: the refill is the CORE's --one of the observables it already governs-- and the rule that turns "
          "it into a label is the legacy engine's, copied into the declared layer and PINNED against its source by "
          "the AST. Inside the declared band (0.75 s of the arrival refill) the case's own label wins, which is the "
          "engine's rule too and is kept whole: a small change of the refill does not reclassify a patient"),
    Field("mental_status", "Mental status", "word", PANEL, "label:mental_status",
          FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE,
          "P13-05: the level is the CORE's (an integer 0-3) and the WORD is the legacy engine's own one-to-one "
          "mapping (`family_engine._NAME_OF`), copied and PINNED against its source by the AST -- so the word was "
          "never the thing to invent. What stays open as C-D4 is narrower and far more answerable: whether the "
          "index the core derives from the consciousness burden (cuts 0.25 / 0.50 / 0.80) and the level the engine "
          "derives from its pressure, saturation and glucose ladders are the SAME clinical level. Two of the four "
          "steps match literally (OBTUNDED, UNRESPONSIVE); this lab does not declare the other two equivalent"),
    Field("peripheral_perfusion", "Peripheral perfusion", "label", EXAM, "label:peripheral_perfusion",
          FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE,
          "the same number and the same pinned rule as the extremities, with its own cascade of cuts"),
    Field("hemoglobin_g_dl", "Haemoglobin", "g/dL", LAB, "state:hb", FROM_THE_CORE,
          "the red cells left in the circulating volume, with dilution and transfusion: a STATE channel "
          "(state.hb), read per minute through the declared layer's own publication (P11-01, TD-710 closed)"),
    Field("lactate_mmol_l", "Lactate", "mmol/L", LAB, "lactate", FROM_THE_CORE,
          "the oxygen debt and its clearance"),
    Field("ph", "pH", "", LAB, "gas:ph", REFUSED_FOR_THIS_PROFILE,
          "the core computes this quantity whole (clinical_core.derived.respiration publishes ten of them) and REFUSES it for this profile: the committed GI profile declares none of the three P2K-2 gains (deficit_to_acid_gain, acid_clearance_tau_min, acid_to_drive_gain), which the core demands together or not at all, so respiration() raises CoreInvariantError instead of returning a gas with no physics behind it. Declaring them for this family is the open faculty decision GI-D3; this lab does not. Measured: readable in 13 of the bank's 15 cases, refused in exactly these two (TD-671)"),
    Field("pco2_mm_hg", "PaCO2", "mmHg", LAB, "gas:paco2", REFUSED_FOR_THIS_PROFILE,
          "the same refusal, from the same three undeclared gains: the PaCO2 is algebraic in the effective "
          "ventilation and anchored to the arrival PaCO2 the case already has written; GI-D3, open"),
    Field("bicarbonate_mmol_l", "Bicarbonate", "mmol/L", LAB, "gas:bicarbonate", REFUSED_FOR_THIS_PROFILE,
          "the same refusal: the bicarbonate is the arrival HCO3 the case declares less the metabolic acid "
          "burden, and the burden has no kinetics without the three gains; GI-D3, open"),
)
FIELD_KEYS = tuple(field.key for field in FIELDS)
BY_KEY = {field.key: field for field in FIELDS}
#: Lo que el laboratorio sostiene con el núcleo, como la MISMA cantidad.
SUSTAINED = tuple(field.key for field in FIELDS if field.provenance == FROM_THE_CORE)


def _round(key: str, value: Any) -> Any:
    digits = ROUNDING.get(key)
    if digits is None or value is None or isinstance(value, bool) or not isinstance(value, (int, float)):
        return value
    return int(round(value)) if digits == 0 else round(float(value), digits)


def _carry(key: str, value: Any, reader: str) -> Any:
    """El valor con su motor DENTRO, por los portadores que ya existen. Lo que no es un número se devuelve tal cual.

    Se usa `perfusion_view.carry` para el relleno capilar y `physiology_view.carry` para todo lo demás: son los dos
    portadores publicados de este repositorio y ninguno de los dos importa nada del núcleo ni de la capa.
    """
    if value is None or isinstance(value, bool) or not isinstance(value, (int, float)):
        return value
    if key == "crt":
        import perfusion_view
        return perfusion_view.carry(value, engine=perfusion_view.COMMON_CORE_SHADOW, field=key, reader=reader)
    import physiology_view
    return physiology_view.carry(value, engine=physiology_view.COMMON_CORE_SHADOW, field=key, reader=reader)


#: El prefijo con el que un campo declara que su número es un CANAL DE ESTADO del núcleo y no un observable
#: derivado. Los canales no viajan en `ShadowMinute.derived`: los publica la capa declarada por minuto
#: (`ShadowSession.state_channels()`, P11-01), y el laboratorio los pide por atributo.
STATE_PREFIX = "state:"
#: Por qué una celda de canal puede salir vacía: la capa no pudo repetir el insumo capturado. Se dice, en vez de
#: dejar un hueco que se leería como «el canal vale cero».
CHANNELS_MISSING = ("the declared layer could not replay this run's captured input, so the core's state channels "
                    "did not travel for this minute: the cell is empty because the reading is missing, not "
                    "because the channel is zero")


def _from_channels(core_key: str, channels: Mapping | None) -> Any:
    """El valor de un canal de estado para este minuto, o `None` cuando los canales no viajaron."""
    name = str(core_key)[len(STATE_PREFIX):]
    row = dict(channels or {})
    return row.get(name)


def _from_labels(core_key: str, labels: Mapping | None):
    """La etiqueta que la capa declarada publicó para este minuto, o `None`. Nunca lanza y nunca inventa una."""
    if not labels:
        return None
    try:
        return labels.get(core_key[len(LABEL_PREFIX):])
    except Exception:
        return None


def _from_settings(core_key: str, settings: Mapping | None) -> Any:
    """El AJUSTE DE SOPORTE de este minuto, o `None` cuando los ajustes no viajaron. Nunca lanza."""
    return dict(settings or {}).get(str(core_key)[len(SETTING_PREFIX):])


def _from_gas(core_key: str, gas: Mapping | None) -> Any:
    """El valor del gas del núcleo para este minuto, o `None` cuando el gas no viajó."""
    return dict(gas or {}).get(str(core_key)[len(GAS_PREFIX):])


def panel(derived: Mapping | None, *, channels: Mapping | None = None, gas: Mapping | None = None,
          labels: Mapping | None = None, settings: Mapping | None = None,
          support_gaps: Any = None, label_refusals: Mapping | None = None,
          reader: str = "candidate_lab::bedside") -> dict:
    """Los 17 campos para un minuto del núcleo, cada uno con su procedencia. Nunca lanza.

    `derived` es el diccionario que el núcleo publicó para ese minuto (`ShadowMinute.derived`). `channels` son los
    CANALES DE ESTADO de ese mismo minuto, tal como la capa declarada los publica (`ShadowSession.state_channels()`):
    hacen falta para los campos cuyo número el núcleo no deriva sino que mantiene como estado —hoy, la hemoglobina—.
    Sin ellos esas celdas salen vacías **y lo dicen**. Un campo que el núcleo no produce sale con `value = None` y su
    clase de procedencia: **nunca** con el valor heredado.
    """
    values = dict(derived or {})
    engine = _engine_name()
    huecos_de_soporte = tuple(sorted(str(item) for item in (support_gaps or ())))
    # P14-03: por qué la capa declarada NO publicó la etiqueta de un campo en ESTE minuto, cuando lo sabe. Un hueco
    # que la capa puede explicar se explica: «no viajó» y «se rehusó porque la respuesta dependería de un dato que
    # el núcleo no tiene» son cosas distintas, y la segunda es la que el mandato pide no confundir.
    rechazos = {str(name): str(reason) for name, reason in dict(label_refusals or {}).items() if reason}
    cells = []
    for field in FIELDS:
        if field.core is None:
            raw = None
        elif field.core.startswith(STATE_PREFIX):
            raw = _from_channels(field.core, channels)
        elif field.core.startswith(GAS_PREFIX):
            raw = _from_gas(field.core, gas)
        elif field.core.startswith(SETTING_PREFIX):
            raw = _from_settings(field.core, settings)
        elif field.core.startswith(LABEL_PREFIX):
            raw = _from_labels(field.core, labels)
        else:
            raw = values.get(field.core)
        del_gas = bool(field.core and field.core.startswith(GAS_PREFIX))
        de_etiqueta = bool(field.core and field.core.startswith(LABEL_PREFIX))
        # La procedencia EFECTIVA de la celda. Sólo el gas la mueve, y sólo cuando viajó: sin gas, la celda queda
        # exactamente como estaba, rehusada por el perfil, y con gas lo dice con su propia clase --nunca con la del
        # núcleo a secas, porque la decisión docente sigue abierta.
        procedencia = field.provenance
        if del_gas and raw is not None:
            procedencia = FROM_THE_CORE_UNDER_AN_OPEN_DECISION
        # Una etiqueta que no viajó vuelve a su clase de antes: la celda NUNCA se rellena con la etiqueta del motor
        # heredado, que es lo que esta clase existe para impedir. Y la clase de antes **no es la misma para las
        # tres**: de las etiquetas del relleno el núcleo no produce nada, pero del estado mental sí produce el
        # entero, así que decir «no producido» ahí perdería la información que la clase anterior daba. Cada campo
        # vuelve a lo que era, no a un valor común.
        if de_etiqueta and raw is None:
            procedencia = ANOTHER_QUANTITY if field.key == "mental_status" else NOT_PRODUCED
        shown = _round(field.key, raw)
        con_motor = procedencia in (FROM_THE_CORE, FROM_THE_CORE_UNDER_AN_OPEN_DECISION,
                                    FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE)
        cells.append({
            "key": field.key, "label": field.label, "units": field.units, "group": field.group,
            "provenance": procedencia, "declared_provenance": field.provenance,
            "core_key": field.core, "why": field.why,
            "value": _carry(field.key, shown, reader) if con_motor else shown,
            "raw": raw,
            "engine": engine if con_motor else None,
            "from_a_state_channel": bool(field.core and field.core.startswith(STATE_PREFIX)),
            # P14-01: el soporte APLICADO, que no es una respuesta fisiológica y no se cuenta como gobernado.
            "from_a_support_setting": bool(field.core and field.core.startswith(SETTING_PREFIX)),
            # P14-03: el soporte que el encuentro aplicó y el núcleo **no** recibió. Sin esto la celda enseñaría
            # 0,21 mientras el paciente respira al 60 % por una VNI, que es lo que se midió en una sesión real.
            "support_not_received_by_the_core": (huecos_de_soporte
                                                 if field.core and field.core.startswith(SETTING_PREFIX) else ()),
            "support_incomplete_because": (SETTING_INCOMPLETE
                                           if huecos_de_soporte and field.core
                                           and field.core.startswith(SETTING_PREFIX) else None),
            "missing_mechanism": field.missing,
            "from_the_blood_gas": del_gas,
            "from_a_pinned_label_rule": de_etiqueta and raw is not None,
            # P13-05: la decisión abierta es del CAMPO, no de una clase. El gas la tiene por su perfil (GI-D3) y la
            # palabra del estado mental por la correspondencia de los dos niveles (C-D4); las dos etiquetas del
            # relleno NO tienen ninguna, porque ahí no se decide nada. Una celda que use una clase con decisión y no
            # la nombre es un problema de presentación, y hay un control que lo comprueba.
            "open_decision": (GAS_OPEN_DECISION if procedencia == FROM_THE_CORE_UNDER_AN_OPEN_DECISION
                              else (CONSCIOUSNESS_OPEN_DECISION if field.key == "mental_status" and raw is not None
                                    else None)),
            "unavailable_because": (CHANNELS_MISSING if field.core and field.core.startswith(STATE_PREFIX)
                                    and raw is None else
                                    (SETTING_MISSING if field.core and field.core.startswith(SETTING_PREFIX)
                                     and raw is None else
                                     (GAS_MISSING if del_gas and raw is None and gas
                                      else (rechazos.get(field.key)
                                            or (LABELS_MISSING if de_etiqueta and raw is None
                                                and labels else None)) if de_etiqueta and raw is None else None))),
        })
    return {"record_type": "CANDIDATE_PHYSIOLOGY_LAB_BEDSIDE", "reader": reader,
            "minute": values.get("minute"), "cells": cells,
            "rounding": dict(ROUNDING), "rounding_provenance": ROUNDING_PROVENANCE,
            "sustained_by_the_core": list(SUSTAINED), "fields": len(FIELDS),
            "state_channels_travelled": bool(channels),
            "support_settings_travelled": bool(settings),
            "support_not_received_by_the_core": list(huecos_de_soporte),
            "blood_gas_travelled": bool(gas),
            "perfusion_labels_travelled": bool(labels),
            "by_a_pinned_label_rule": sorted(cell["key"] for cell in cells
                                             if cell["provenance"] == FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE),
            "under_an_open_decision": sorted(cell["key"] for cell in cells
                                             if cell["provenance"] == FROM_THE_CORE_UNDER_AN_OPEN_DECISION),
            # P14-01: el SOPORTE APLICADO que el núcleo lleva, aparte y **sin sumar** a lo gobernado: lo que el
            # paciente recibe no es lo que su fisiología hace con ello, y confundirlos inflaría el indicador.
            "applied_support_carried_by_the_core": sorted(cell["key"] for cell in cells
                                                          if cell["from_a_support_setting"]
                                                          and cell["value"] is not None),
            # La cifra honesta del otro lado: los campos para los que el núcleo **no publica ninguna cantidad**.
            # No es lo mismo que «no gobernado»: un ajuste de soporte y una etiqueta con regla fijada sí tienen una
            # cantidad del núcleo detrás, y sólo lo que no tiene ninguna entra aquí.
            "with_no_core_quantity_at_all": sorted(cell["key"] for cell in cells if cell["core_key"] is None),
            "not_produced_with_the_missing_mechanism_named": sorted(
                cell["key"] for cell in cells
                if cell["declared_provenance"] == NOT_PRODUCED and cell["missing_mechanism"]),
            # Las dos cifras, separadas a propósito. `governed_now` cuenta sólo lo que el núcleo produce entero,
            # con o sin decisión abierta; las etiquetas de perfusión **no** se suman ahí, porque su número es del
            # núcleo y su regla es del motor heredado, y contarlas como gobernadas inflaría el indicador. Quien
            # revise ve las dos y decide cuál le sirve.
            "governed_now": len([cell for cell in cells if cell["provenance"] in
                                 (FROM_THE_CORE, FROM_THE_CORE_UNDER_AN_OPEN_DECISION)]),
            "governed_now_including_pinned_labels": len(
                [cell for cell in cells if cell["provenance"] in
                 (FROM_THE_CORE, FROM_THE_CORE_UNDER_AN_OPEN_DECISION,
                  FROM_THE_CORE_NUMBER_BY_A_LEGACY_LABEL_RULE)]),
            "fraction": f"{len(SUSTAINED)} / {len(FIELDS)}"}


def coverage() -> dict:
    """La cuenta, sin optimizarla: cuántos de los 17 campos sostiene el núcleo y cuáles **no**, uno por uno."""
    by_class: dict = {}
    for field in FIELDS:
        by_class.setdefault(field.provenance, []).append(field.key)
    return {
        "record_type": "CANDIDATE_PHYSIOLOGY_LAB_COVERAGE",
        "fields": len(FIELDS),
        "sustained": len(SUSTAINED),
        "fraction": f"{len(SUSTAINED)} / {len(FIELDS)}",
        "by_class": {name: sorted(keys) for name, keys in by_class.items()},
        "from_a_state_channel": sorted(field.key for field in FIELDS
                                       if field.core and field.core.startswith(STATE_PREFIX)),
        "not_the_same_count": ("the transfer order's published ceiling is 8 of 17 and it is NOT this count: it "
                               "carries the two refill labels, the examination's perfusion and the consciousness "
                               "word, which need a write site; the lab carries the lactate, the respiratory rate "
                               "and the haemoglobin, which have none. See docs/PHASE9_GI_DOMAIN_SEQUENCE.md "
                               "section 3 and docs/PHASE11_LAB_FIELDS.md."),
        "refused_for_this_profile": ("the three blood-gas cells are not holes in the model: the core computes the "
                                     "whole quantity and refuses it for this profile because GI-D3 is open. The "
                                     "class says which of the two it is."),
    }


def presentation_problems(cells: Any) -> list:
    """Por qué este panel no se puede enseñar. Vacío = se puede. Cada motivo basta por sí solo.

    Es la compuerta del lado de la PRESENTACIÓN: impide que una celda enseñe un número sin decir de qué motor
    viene, y que una celda que el núcleo no produce se rellene con el valor heredado.
    """
    problems: list = []
    if not isinstance(cells, (list, tuple)):
        return ["the panel is not a list of cells"]
    keys = [str((cell or {}).get("key")) for cell in cells]
    if keys != list(FIELD_KEYS):
        problems.append(f"the panel does not draw the 17 declared fields in order: {keys}")
    for cell in cells:
        if not isinstance(cell, dict):
            problems.append("a cell is not a record")
            continue
        key, provenance, value = str(cell.get("key")), str(cell.get("provenance")), cell.get("value")
        if (provenance in (FROM_THE_CORE, FROM_THE_CORE_UNDER_AN_OPEN_DECISION)
                and isinstance(value, (int, float)) and not isinstance(value, bool)):
            engine = getattr(value, "engine", None)
            if engine != _engine_name():
                problems.append(f"{key}: a value the core produced is shown without the core inside it")
        if provenance == NOT_PRODUCED and value is not None:
            problems.append(f"{key}: the core produces nothing for this field and the cell carries a value")
        if provenance == REFUSED_FOR_THIS_PROFILE and value is not None:
            problems.append(f"{key}: the core REFUSES this quantity for this profile and the cell carries a value")
        if provenance == FROM_THE_CORE_UNDER_AN_OPEN_DECISION and not cell.get("open_decision"):
            problems.append(f"{key}: the cell depends on an open faculty decision and does not name it")
        if provenance == FROM_THE_CORE_UNDER_AN_OPEN_DECISION and not cell.get("from_the_blood_gas"):
            problems.append(f"{key}: only the blood gas may carry this class today, and this cell is not the gas")
        if provenance == ANOTHER_QUANTITY and cell.get("core_key") is None:
            problems.append(f"{key}: the related quantity the core produces is not named")
        if cell.get("from_a_state_channel") and value is None and not cell.get("unavailable_because"):
            problems.append(f"{key}: a state channel did not travel and the cell does not say so")
        # P14-01, las dos reglas nuevas. Un AJUSTE DE SOPORTE no puede presentarse como un observable gobernado --el
        # soporte aplicado no es la respuesta fisiológica-- y un campo que el núcleo declara NO PRODUCIR tiene que
        # decir QUÉ MECANISMO le falta: «no producido» a secas no le dice nada a quien revisa.
        if cell.get("from_a_support_setting") and provenance != ANOTHER_QUANTITY:
            problems.append(f"{key}: a support setting is shown as something other than another quantity: "
                            "what the patient receives is not what the patient does with it")
        if str(cell.get("declared_provenance")) == NOT_PRODUCED and not cell.get("missing_mechanism"):
            problems.append(f"{key}: the core produces nothing for this field and the cell does not say which "
                            "mechanism is missing")
        # P14-03, las dos reglas nuevas, cada una estrechada a una conducta MEDIDA.
        #
        # (a) Un campo que DECLARA qué mecanismo le falta tiene que seguir diciéndolo cuando su celda cae a «no
        #     producido», que es justo cuando quien revisa lo necesita. La regla de arriba mira la clase DECLARADA
        #     del campo y dejó de cubrir `work_of_breathing` al reclasificarse a la regla de etiqueta fijada: ésta
        #     mira la clase EFECTIVA de la celda, así que cubre las dos situaciones y no afloja la anterior.
        if (provenance == NOT_PRODUCED and not cell.get("missing_mechanism")
                and getattr(BY_KEY.get(key), "missing", None)):
            problems.append(f"{key}: the cell fell back to 'not produced' and dropped the missing mechanism its "
                            "field declares")
        # (b) Una celda de AJUSTE DE SOPORTE que enseña un número mientras el encuentro aplicó un soporte que el
        #     núcleo no recibió tiene que decirlo. Medido en una sesión real: con una orden de VNI la sala muestra
        #     «NIV», el propio motor heredado lleva su FiO2 a 0,60 y el núcleo se queda en 0,21, de modo que la
        #     celda enseñaría aire ambiente para un paciente que respira al 60 %.
        if (cell.get("from_a_support_setting") and cell.get("support_not_received_by_the_core")
                and not cell.get("support_incomplete_because")):
            problems.append(f"{key}: the encounter applied respiratory support the core did not receive and the "
                            "cell names the orders without saying what that means for its number")
    return problems
