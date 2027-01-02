"""PHASE2_AMENDMENT_4: a patient with no declared chronotropic reserve behaves EXACTLY as before the amendment.

WHAT THIS PROTECTS. The amendment's whole claim to be safe is that it is off by default: ``chronotropic_reserve_bpm``
is None for every case the repository has, and undeclared the family's ceiling stands. That claim is not asserted
here, it is MEASURED two ways:

1. against the tree BEFORE the amendment. The per-case digests below were computed on ``cc3dede`` -- the commit this
   amendment branched from -- over everything the core derives for every family and every case: the whole derived
   reading (rate, pressures, saturation, respiratory rate, refill, lactate, consciousness, relative output, pressure
   and delivery) and the whole shared state (V, T, P, D, N, L, W, haemoglobin, lactate excess and sympathetic drive),
   minute by minute. Nothing about them may move.
2. by the fallback identity: declaring a reserve EQUAL to what the family's ceiling gives is indistinguishable from
   declaring none, value for value. That is what makes the default a true fallback and not a second code path.

Neither check uses the legacy engine, and neither needs the amendment's lineage plumbing: if these pass, no patient
of any family moved.
"""
import dataclasses
import hashlib
import json
import pathlib

import pytest

import clinical_core as cc
import runtime_shadow_families as rsf
from clinical_core import chronotropic_reserve as x4
from clinical_core import derived as dv

MINUTES = 60
KEYS = ("minute", "pulse_present", "monitor_rate_bpm", "pulse_rate_bpm", "output_rel", "pressure_rel", "delivery_rel",
        "sbp", "dbp", "map", "spo2", "respiratory_rate", "crt_s", "lactate", "consciousness_level")
#: Measured on cc3dede, BEFORE this amendment existed. A change here is a patient whose behaviour moved.
BEFORE = {
    "acs/acs_70f_left_main": "59be7ffcbe2c9e2c",
    "asthma/asthma_24f": "d91ac416d98d2405",
    "asthma/asthma_49m": "a678f2df5c6d6d38",
    "gi_bleed/gi_bleed_57m": "c4e96b6c4bce35e2",
    "gi_bleed/gi_bleed_72f": "e03f29f1d3c78c3f",
    "opioid/opioid_35m": "21627c47018113f0",
    "opioid/opioid_67f": "4d397271c258b0a0",
    "pulmonary_edema/pulmonary_edema_58m": "950cf64fe06fbf59",
    "pulmonary_embolism/pulmonary_embolism_33f": "6f5b2df978f8d65a",
    "pulmonary_embolism/pulmonary_embolism_61m": "3f827addb51bad89",
}
BEFORE_DIGEST = "da37e103384f9a1c906929c05be06d498f871acae4da95068774c0e30d5d136a"

# ====================================================================================================================
# LA SUCESIÓN DE ESTA MEDICIÓN (`TD-803`, mandato docente del 2026-12-30)
#
# `BEFORE` y `BEFORE_DIGEST` de arriba **no se tocan**: son los valores originales, medidos en `cc3dede`, y el mandato
# prohíbe reescribirlos o eliminarlos. Lo que sigue es la **versión sucesora**, y el motivo exacto de cada diferencia.
#
# QUÉ PASÓ. `1e74fed4` («El punto de extensión del arribo») reparó un defecto real y declarado (`TD-597`): el adaptador
# de ACS ignoraba el `case_id` y devolvía una **referencia fija de la Fase 2**, cuya `sbp` 104 coincide exactamente con
# la de `acs_70f_left_main`; esa coincidencia tapaba el defecto. Tras la reparación el adaptador lee **el caso que se
# está atendiendo** y declara los seis pacientes de ACS en vez de uno.
#
# LAS DOS DIFERENCIAS, CLASIFICADAS. Ninguna es un cambio de fisiología, y las dos están medidas:
#
#  1. **CENSO** — 10 → 15 casos. Los cinco de ACS que el banco ya tenía entran al censo del adaptador. `TD-623` ya lo
#     declaraba: «No es un cambio de fisiología: es una línea base que no acompañó al banco».
#  2. **REPRESENTACIÓN DEL ARRIBO** — el digesto de `acs_70f_left_main` pasa de `59be7ffcbe2c9e2c` a
#     `77c7cae87b6f2c55` porque el núcleo recibe **otras entradas**, no porque calcule otra cosa. Medido de dos
#     maneras independientes, las dos en pruebas de este archivo:
#       · con el arribo histórico, el núcleo de HOY —el candidato de la Enmienda 7, cuatro enmiendas después— devuelve
#         `59be7ffcbe2c9e2c` y el `BEFORE_DIGEST` entero, **byte a byte**
#         (`test_every_family_derives_exactly_what_it_derived_before_the_amendment`);
#       · los otros nueve casos **no se mueven**: sus quince digestos de `AFTER` repiten los diez de `BEFORE` salvo el
#         de ACS.
#     Así que las Enmiendas 4, 5, 6 y 7 **no movieron a ningún paciente**, y la diferencia entra entera en la clase de
#     representación.
#
# INFRAESTRUCTURA: 0 diferencias. La vista previa de certificación no cambia ninguna de estas cifras (las dos fallas de
# este archivo salen igual con ella y sin ella).  FISIOLOGÍA: 0 diferencias.
#
# LO QUE LA REPARACIÓN DEJÓ ABIERTO, y que no es de este archivo resolver: el arribo certificado de ACS **no lee** la
# severidad de llegada que la referencia fija sí llevaba (`TD-804`). Es un hallazgo clínico, no un reajuste de cifras.

#: Los cinco campos del arribo de `acs_70f_left_main` que `1e74fed4` cambió, con su valor en los dos árboles. Es el
#: motivo exacto de la única diferencia que no es de censo, y la prueba del no-tautologismo lo vuelve a medir.
TD597_ARRIVAL_FIELDS = {
    "pump_reserve": (0.5, 1.0),
    "arrival_lactate_excess": (2.1, 0.0),
    "arrival_oxygen_debt": (20.0, 0.0),
    "arrival_delivery_ratio": (0.33999999999999997, 1.0),
    "intrinsic_respiratory_rate": (16.0, None),
}

#: El sucesor de `BEFORE`: los mismos quince casos que el censo de hoy declara, medidos sobre el candidato inmutable de
#: la Enmienda 7 con el arribo certificado. Nueve de los diez valores de `BEFORE` reaparecen aquí sin moverse.
AFTER_TD597 = {
    "acs/acs_48m_wellens": "75a4b9cee120bbb1",
    "acs/acs_52m_de_winter": "5ef6a5b96fe58c42",
    "acs/acs_54m_inferior": "3077ecb3fb83b25d",
    "acs/acs_61m_posterior": "7c1b2346010c55a5",
    "acs/acs_66f_nonst": "cd1c5a4a94e98c06",
    "acs/acs_70f_left_main": "77c7cae87b6f2c55",
    "asthma/asthma_24f": "d91ac416d98d2405",
    "asthma/asthma_49m": "a678f2df5c6d6d38",
    "gi_bleed/gi_bleed_57m": "c4e96b6c4bce35e2",
    "gi_bleed/gi_bleed_72f": "e03f29f1d3c78c3f",
    "opioid/opioid_35m": "21627c47018113f0",
    "opioid/opioid_67f": "4d397271c258b0a0",
    "pulmonary_edema/pulmonary_edema_58m": "950cf64fe06fbf59",
    "pulmonary_embolism/pulmonary_embolism_33f": "6f5b2df978f8d65a",
    "pulmonary_embolism/pulmonary_embolism_61m": "3f827addb51bad89",
}
AFTER_TD597_DIGEST = "288fb9df301b79e60aaabe2d026cf4f5b7afc81d499680729a47fb1b198de1d5"

#: El registro sellado de esta sucesión. Lo escribe `successor_record()`; vive en `docs/revision/` y está indexado.
#: *[2026-12-31, `TD-902`, PHASE2_AMENDMENT_8]* La V2 midió sobre el candidato de la SÉPTIMA enmienda y escribió su
#: digesto del núcleo en el cuerpo (`measured_on.core_digest`) y en la huella del código generador. Al abrir la
#: OCTAVA ese digesto se movió —el árbol vivo es otro—, de modo que el contenido del registro dejó de ser lo que el
#: árbol mide. El contrato lo resuelve de una sola manera: un registro SUCESOR, nunca una reescritura. La V2 sigue
#: indexada con sus bytes y no se tocó; esta V3 la NOMBRA en `supersedes`, que ahora sí puede, porque su antecesor ya
#: es un registro indexado y no un pin en código. **Las quince cifras medidas son IDÉNTICAS**: eso es la invariancia
#: de la octava etapa sobre los quince casos, no un efecto colateral del cambio de registro.
SUCCESSOR_RECORD_V2 = "PHASE12_AMENDMENT_4_INVARIANCE_SUCCESSOR.json"
SUCCESSOR_RECORD = "PHASE12_AMENDMENT_4_INVARIANCE_SUCCESSOR_2.json"
SUCCESSOR_RECORD_ID = "PHASE2_AMENDMENT_4_INVARIANCE_V3"


def _run(anchors, profile):
    trajectory = cc.run(anchors, (), MINUTES, profile)
    return {"derived": [{k: getattr(row, k) for k in KEYS} for row in trajectory.derived()],
            "states": [{"D": s.D, "V": s.V, "T": s.T, "P": s.P, "N": s.N, "L": s.L, "W": s.W, "hb": s.hb,
                        "lactate_excess": s.aux.lactate_excess_mmol_l, "drive": s.aux.sympathetic_drive}
                       for s in trajectory.states]}


def _digest(body) -> str:
    return hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()


def _every_case():
    for family, adapter in sorted(rsf.ADAPTERS.items()):
        for case in getattr(adapter, "cases", ()):
            yield f"{family}/{case}", adapter, case


def _arrival_as_it_was_when_before_was_measured(family: str, adapter, case: str):
    """El arribo que cada familia **entregaba** el día en que se midió `BEFORE`, reconstruido sobre el árbol de hoy.

    Sólo ACS difiere, y su arribo de entonces sigue vivo en el núcleo sin un byte de cambio desde `cc3dede`
    (`clinical_core/acs_reference.py` tiene 0 líneas de diff contra ese árbol), así que no hay que copiar nada ni
    fijar una tabla a mano: la reconstrucción **llama a la misma función** que llamaba el adaptador de entonces.
    """
    if family == "acs":
        from clinical_core import acs_reference
        return acs_reference.anchors("midpoint")
    return adapter.anchors(case, rsf.COMMITTED)


def _measure(historical: bool = False) -> tuple[dict, dict]:
    """Las trayectorias y sus digestos, con el arribo de hoy o con el de cuando se midió `BEFORE`."""
    whole, now = {}, {}
    for name, adapter, case in _every_case():
        family = name.split("/")[0]
        if historical and name not in BEFORE:
            continue                                    # un caso que el censo de entonces no tenía no se reconstruye
        anchors = _arrival_as_it_was_when_before_was_measured(family, adapter, case) if historical \
            else adapter.anchors(case, rsf.COMMITTED)
        body = _run(anchors, adapter.profile(rsf.COMMITTED))
        whole[name], now[name] = body, _digest(body)[:16]
    return whole, now


def test_no_case_of_any_family_declares_a_reserve():
    """The amendment adds the lever and attaches it to nobody: that is why nothing can have moved."""
    seen = 0
    for name, adapter, case in _every_case():
        anchors = adapter.anchors(case, rsf.COMMITTED)
        assert anchors.chronotropic_reserve_bpm is None, name
        seen += 1
    # El censo es el sucesor (`TD-803`): los cinco casos de ACS que el banco ya tenía entraron con `1e74fed4`. El censo
    # histórico queda donde estaba, sin reescribir, y se sigue comprobando por lo que es: diez casos.
    assert seen == len(AFTER_TD597) == 15
    assert len(BEFORE) == 10, "el censo histórico de cc3dede no se reescribe"


def test_every_family_derives_exactly_what_it_derived_before_the_amendment():
    """`BEFORE` se reconstruye **byte a byte** sobre el núcleo de hoy, con el arribo que cada familia daba entonces.

    Es la afirmación que el encabezado de este archivo hace («si esto pasa, no se movió ningún paciente de ninguna
    familia»), y es **más fuerte** que la comparación que había aquí antes: aquélla contrastaba una medición tomada con
    unas entradas contra una corrida con otras, y por eso `TD-803` la encontró confundida. Ésta mantiene las entradas
    fijas y deja que se mueva sólo el núcleo — cuatro enmiendas después, no se mueve ni un bit.
    """
    whole, now = _measure(historical=True)
    assert now == BEFORE, {k: (BEFORE.get(k), v) for k, v in now.items() if BEFORE.get(k) != v}
    assert _digest(whole) == BEFORE_DIGEST


def test_the_reconstruction_restores_an_arrival_the_live_adapter_no_longer_gives():
    """Control de no-tautologismo: la reconstrucción reconstruye algo, y se mide **qué**.

    Si el arribo histórico fuera el mismo que el de hoy, la prueba de arriba no estaría comprobando nada. Los cinco
    campos que `1e74fed4` cambió se vuelven a medir aquí, uno por uno, y se comprueba que el resto del arribo —los
    quince valores que el caso sí declara, `sbp` 104 incluida— es idéntico en los dos árboles.
    """
    adapter = rsf.ADAPTERS["acs"]
    historical = _arrival_as_it_was_when_before_was_measured("acs", adapter, "acs_70f_left_main")
    live = adapter.anchors("acs_70f_left_main", rsf.COMMITTED)
    moved = {f.name for f in dataclasses.fields(live) if getattr(historical, f.name) != getattr(live, f.name)}
    assert moved == set(TD597_ARRIVAL_FIELDS) | {"declared"}, moved
    for field, (was, is_now) in TD597_ARRIVAL_FIELDS.items():
        assert getattr(historical, field) == was, field
        assert getattr(live, field) == is_now, field
    profile = adapter.profile(rsf.COMMITTED)
    assert _digest(_run(historical, profile))[:16] == BEFORE["acs/acs_70f_left_main"] == "59be7ffcbe2c9e2c"
    assert _digest(_run(live, profile))[:16] == AFTER_TD597["acs/acs_70f_left_main"] == "77c7cae87b6f2c55"


def test_every_family_derives_exactly_what_the_successor_measured():
    """La medición sucesora: los quince casos del censo de hoy, con el arribo certificado."""
    whole, now = _measure()
    assert now == AFTER_TD597, {k: (AFTER_TD597.get(k), v) for k, v in now.items() if AFTER_TD597.get(k) != v}
    assert _digest(whole) == AFTER_TD597_DIGEST
    # Y la mitad que no se movió: nueve de los diez valores históricos reaparecen sin un bit de diferencia.
    kept = {k: v for k, v in BEFORE.items() if AFTER_TD597.get(k) == v}
    assert len(kept) == 9 and set(BEFORE) - set(kept) == {"acs/acs_70f_left_main"}


def test_the_successor_pin_still_bites_when_a_patient_really_moves():
    """Mordida de la medición nueva: un paciente distinto la hace caer, **los quince**, uno por uno.

    La perturbación es mínima y va en el arribo —una décima de mmHg de presión sistólica—, en memoria: no toca
    `clinical_core/` ni ningún archivo del árbol. Es la mitad del pin que mira a las entradas; la otra mitad, un
    cambio del **código** del núcleo, la cubre
    `test_the_reconstruction_bites_a_change_in_the_core_itself_measured_on_a_copy`.

    POR QUÉ NO SE PERTURBA UNA GANANCIA DEL PERFIL, medido y no supuesto: `_run` llama al núcleo **sin ningún
    escritor de enfermedad** (`cc.run(anchors, (), …)`), que es exactamente como se midió `BEFORE`. Sin escritores no
    hay déficit que las ganancias escalen, así que la mayoría de ellas es inerte en esta medición — `gi_bleed_57m`
    cierra los 60 minutos con pulsión simpática 0,0 — y usarlas como control daría una mordida falsa. Esa inercia es
    también la razón de que `acs_70f_left_main` fuera el único paciente que se movió: era el único cuyo **arribo**
    declaraba deuda, exceso de lactato y reserva de bomba, y por tanto el único con algo que el núcleo hiciera
    evolucionar.
    """
    moved = 0
    for name, adapter, case in _every_case():
        anchors = adapter.anchors(case, rsf.COMMITTED)
        perturbed = dataclasses.replace(anchors, sbp=anchors.sbp + 0.1)
        digest = _digest(_run(perturbed, adapter.profile(rsf.COMMITTED)))[:16]
        assert digest != AFTER_TD597[name], f"{name}: el pin no distinguiría a otro paciente"
        moved += 1
    assert moved == 15
    # y la inercia que el docstring declara, medida: sin escritores la pulsión no se mueve en la hemorragia digestiva
    adapter = rsf.ADAPTERS["gi_bleed"]
    trajectory = cc.run(adapter.anchors("gi_bleed_57m", rsf.COMMITTED), (), MINUTES,
                        adapter.profile(rsf.COMMITTED))
    assert trajectory.states[MINUTES].aux.sympathetic_drive == 0.0


@pytest.mark.parametrize("name, case_id", [(name, case) for name, _adapter, case in _every_case()])
def test_declaring_the_reserve_the_ceiling_already_gives_is_indistinguishable_from_declaring_none(name, case_id):
    """The fallback identity: the default is the same code path, not a second one."""
    from dataclasses import replace
    adapter = rsf.ADAPTERS[name.split("/")[0]]
    anchors, profile = adapter.anchors(case_id, rsf.COMMITTED), adapter.profile(rsf.COMMITTED)
    base = anchors.hr if anchors.intrinsic_sinus_rate is None else anchors.intrinsic_sinus_rate
    equivalent = replace(anchors, chronotropic_reserve_bpm=profile.sinus_rate_ceiling_bpm - base)
    assert _run(anchors, profile) == _run(equivalent, profile)


def test_the_reserve_is_a_patient_characteristic_and_not_age_or_a_drug():
    """What the stage declares it is not, checked where it can be: in the code it ships."""
    source = __import__("pathlib").Path(x4.__file__).read_text(encoding="utf-8")
    for forbidden in ("age", "year", "birth", "decade"):
        assert f"{forbidden} =" not in source and f"def {forbidden}" not in source
    assert x4.LAYER == "physiological_reference"
    from clinical_core.state import CASE_PARAMETERS
    assert x4.NEW_ANCHOR not in CASE_PARAMETERS, "a candidate input, not a case parameter"
    # beta blockade and the reserve are different levers: one scales what a drive asks for, the other bounds it
    profile = rsf.ADAPTERS["gi_bleed"].profile(rsf.COMMITTED)
    asked = dv.unconstrained_increment(2.0, 0.0, profile)
    blunted = dv.unconstrained_increment(2.0, 0.5, profile)
    assert blunted == pytest.approx(asked / 2.0), "beta blockade scales the ask"
    wide = dv.sympathetic_increment(2.0, 100.0, 0.0, profile, 100.0)
    narrow = dv.sympathetic_increment(2.0, 100.0, 0.0, profile, 20.0)
    assert narrow < wide, "the reserve bounds how far the ask can go"
    assert dv.sympathetic_increment(2.0, 100.0, 0.0, profile, None) == dv.sympathetic_increment(
        2.0, 100.0, 0.0, profile, profile.sinus_rate_ceiling_bpm - 100.0)


def test_a_declared_reserve_must_be_a_finite_positive_number_of_bpm():
    from dataclasses import replace
    from clinical_core.state import CoreInvariantError
    anchors = rsf.ADAPTERS["gi_bleed"].anchors("gi_bleed_57m", rsf.COMMITTED)
    for bad in (0.0, -5.0, float("inf"), float("nan"), True):
        with pytest.raises(CoreInvariantError):
            replace(anchors, chronotropic_reserve_bpm=bad)
    assert replace(anchors, chronotropic_reserve_bpm=40.0).chronotropic_reserve_bpm == 40.0
    assert x4.valid(None) and x4.valid(40.0) and not x4.valid(0.0) and not x4.valid(True)


# -- El control adversarial de la reconstrucción, y el registro sellado de la sucesión (`TD-803`) ---------------------

#: La inyección de fuente del control de abajo: una línea de `clinical_core/derived.py`, el retorno de las presiones
#: arteriales, que corre en cada minuto de cada paciente. El cambio es de una parte por millón: si la reconstrucción
#: dejara pasar eso, no estaría protegiendo nada.
SOURCE_INJECTION = ("    return anchors.sbp * scale, anchors.dbp * scale",
                    "    return anchors.sbp * scale * 1.000001, anchors.dbp * scale")


def _digest_under_a_copied_core(injection: tuple[str, str] | None) -> str:
    """El digesto de `gi_bleed_57m` bajo una **copia** de `clinical_core/`, con o sin la inyección.

    La copia vive en un directorio temporal y la corrida va en un subproceso con esa copia primero en `PYTHONPATH`:
    el árbol de trabajo **no se toca**, y la prueba lo comprueba con `git diff --numstat -- clinical_core/`.
    """
    import shutil
    import subprocess
    import sys
    import tempfile
    root = pathlib.Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="core-copy-") as tmp:
        copy = pathlib.Path(tmp)
        shutil.copytree(root / "clinical_core", copy / "clinical_core")
        if injection is not None:
            source = copy / "clinical_core" / "derived.py"
            text = source.read_text(encoding="utf-8")
            assert text.count(injection[0]) == 1, "la línea de la inyección ya no es única: hay que volver a elegirla"
            source.write_text(text.replace(*injection), encoding="utf-8")
        script = (
            "import hashlib, json, sys\n"
            "import clinical_core as cc, runtime_shadow_families as rsf\n"
            "assert cc.__file__.startswith(sys.argv[1]), (cc.__file__, sys.argv[1])\n"
            f"KEYS = {KEYS!r}\n"
            "ad = rsf.ADAPTERS['gi_bleed']\n"
            f"t = cc.run(ad.anchors('gi_bleed_57m', {rsf.COMMITTED!r}), (), {MINUTES}, ad.profile({rsf.COMMITTED!r}))\n"
            "body = {'derived': [{k: getattr(r, k) for k in KEYS} for r in t.derived()],\n"
            "        'states': [{'D': s.D, 'V': s.V, 'T': s.T, 'P': s.P, 'N': s.N, 'L': s.L, 'W': s.W, 'hb': s.hb,\n"
            "                    'lactate_excess': s.aux.lactate_excess_mmol_l, 'drive': s.aux.sympathetic_drive}\n"
            "                   for s in t.states]}\n"
            "print(hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()[:16])\n")
        done = subprocess.run([sys.executable, "-c", script, str(copy)], capture_output=True, text=True, cwd=tmp,
                              env={"PYTHONPATH": f"{copy}:{root}", "PATH": "/usr/bin:/bin",
                                   "PYTHONDONTWRITEBYTECODE": "1"})
        assert done.returncode == 0, done.stderr[-2000:]
        return done.stdout.strip().splitlines()[-1]


def test_the_reconstruction_bites_a_change_in_the_core_itself_measured_on_a_copy():
    """Mordida sobre la fuente: un cambio del núcleo mueve el digesto, y el árbol queda con 0 líneas de diff.

    El control de la mordida del pin de arriba perturba un parámetro; éste perturba el **código**, que es la otra mitad
    de lo que `BEFORE` protege. Las dos corridas van sobre copias, así que la primera también comprueba que copiar el
    núcleo y correrlo fuera del árbol reproduce exactamente lo que el árbol produce.
    """
    import subprocess
    untouched = _digest_under_a_copied_core(None)
    assert untouched == BEFORE["gi_bleed/gi_bleed_57m"] == AFTER_TD597["gi_bleed/gi_bleed_57m"]
    injected = _digest_under_a_copied_core(SOURCE_INJECTION)
    assert injected != untouched, "una parte por millón en la presión arterial no movió el digesto"
    root = pathlib.Path(__file__).resolve().parent
    numstat = subprocess.run(["git", "diff", "--numstat", "--", "clinical_core/"], capture_output=True, text=True,
                             cwd=root)
    assert numstat.returncode == 0 and numstat.stdout.strip() == "", numstat.stdout


def successor_record() -> dict:
    """El registro sellado de esta sucesión, bajo el contrato `P3-388`. Determinista: no lee el reloj."""
    import historical_records as hr
    from test_core_stage import NEWEST as newest
    root = pathlib.Path(__file__).resolve().parent
    generating_code = {"clinical_core": newest.amended_core_digest_now(),
                       "runtime_shadow_families.py": hr.file_sha256(root / "runtime_shadow_families.py"),
                       "test_phase2_amendment_4_invariance.py::pins": hr.digest_of(
                           {"KEYS": KEYS, "MINUTES": MINUTES, "AFTER_TD597": AFTER_TD597,
                            "AFTER_TD597_DIGEST": AFTER_TD597_DIGEST, "TD597": TD597_ARRIVAL_FIELDS})}
    body = {
        "record_type": "MEASUREMENT_SUCCESSION",
        "statement": "La invariancia de la Enmienda 4, medida de nuevo tras la reparación de TD-597. No certifica "
                     "nada, no aprueba ninguna magnitud y no amplía ninguna autoridad.",
        "decision_reference": "mandato docente del 2026-12-30, punto 2 (TD-803 y TD-623)",
        "date": "2026-12-30",
        "succeeds_a_code_pin": {
            "why_supersedes_is_null": "El antecesor no es un archivo de docs/revision/ sino un pin en código, y el "
                                      "contrato exige que `supersedes` nombre un registro ya indexado. El antecesor "
                                      "va aquí, con sus valores literales, y no se toca.",
            "module": "test_phase2_amendment_4_invariance.py",
            "pin": "BEFORE / BEFORE_DIGEST",
            "measured_on_candidate": "cc3dede",
            "values": dict(BEFORE),
            "digest": BEFORE_DIGEST,
            "still_in_the_module_byte_for_byte": True,
            "reconstructible": "test_every_family_derives_exactly_what_it_derived_before_the_amendment",
        },
        "measured_on": {"candidate": f"the {newest.REVISION} candidate core",
                        "core_digest": newest.amended_core_digest_now(),
                        "environment": "python3.11, pytest, sin red; la vista previa de certificación no cambia "
                                       "ninguna de estas cifras",
                        "lineage_status": f"{newest.REVISION} sigue CANDIDATE: este registro no la certifica"},
        "values": dict(AFTER_TD597),
        "digest": AFTER_TD597_DIGEST,
        "differences": {
            "census": {"class": "CENSUS", "was": len(BEFORE), "is_now": len(AFTER_TD597),
                       "reason": "1e74fed4 declaró los seis pacientes de ACS del banco en vez de uno",
                       "cases_added": sorted(set(AFTER_TD597) - set(BEFORE)),
                       "not_physiology": "declarado ya por TD-623"},
            "acs_70f_left_main": {
                "class": "ARRIVAL_REPRESENTATION", "was": BEFORE["acs/acs_70f_left_main"],
                "is_now": AFTER_TD597["acs/acs_70f_left_main"],
                "reason": "el adaptador dejó de devolver la referencia fija de la Fase 2 y pasó a leer el caso; "
                          "cambian cinco campos del arribo y ninguna línea del núcleo",
                "fields": {name: {"was": was, "is_now": now} for name, (was, now) in TD597_ARRIVAL_FIELDS.items()},
                "core_is_unchanged": "el núcleo de hoy, con el arribo histórico, devuelve 59be7ffcbe2c9e2c y el "
                                     "BEFORE_DIGEST entero",
                "open_finding": "TD-804: el arribo certificado de ACS no lee la severidad de llegada"},
            "unchanged": {"class": "NONE", "cases": sorted(k for k, v in BEFORE.items() if AFTER_TD597.get(k) == v)},
        },
        "classes_found": {"INFRASTRUCTURE": 0, "CENSUS": 1, "REPRESENTATION": 1, "PHYSIOLOGY": 0},
        "provenance": None,
    }
    body["provenance"] = hr.provenance(
        record_id=SUCCESSOR_RECORD_ID, generating_code=generating_code,
        source_data={k: v for k, v in body.items() if k != "provenance"}, generated_on="2026-12-31",
        # La V2 SÍ se puede nombrar: es un registro indexado, y el contrato lo exige así. Su antecesor seguía siendo
        # un pin en código, que es por lo que la V2 llevaba `supersedes: null`.
        supersedes={"record": SUCCESSOR_RECORD_V2,
                    "file_sha256": hr.file_sha256(root / "docs" / "revision" / SUCCESSOR_RECORD_V2)})
    return hr.seal(body)


def test_the_successor_record_is_sealed_and_says_what_it_succeeds():
    """El registro de la sucesión existe, está sellado, dice lo que el árbol mide y nombra el pin sin tocarlo.

    **La igualdad byte a byte sólo se exige bajo el MISMO código generador**, porque es lo que el contrato `P3-388`
    manda (`docs/PHASE3_HISTORICAL_RECORD_VERSIONING.md` §2, regla 3: «Una regeneración se compara con el registro
    guardado sólo bajo el mismo código generador; bajo otro código, el registro guardado se verifica por lo que es»).
    Lo que se exige **siempre** es lo que de verdad importa: que **el contenido** del registro siga siendo lo que el
    árbol mide hoy, cifra por cifra. Si el contenido se moviera, esta prueba cae y lo que hace falta entonces es un
    registro **sucesor**, no una reescritura.

    *[2026-12-30, corrección de un defecto mío: esta prueba comparaba byte a byte sin condición, que es justo la
    salida que la regla 3 sustituye. Al integrar la cabeza publicada se vio: `runtime_shadow_families.py` ganó 227
    líneas del control de la fuente del laboratorio, **sin tocar ni una** del adaptador de ACS ni del mapeo del
    arribo, y eso movió su SHA de archivo y con él la huella del código generador — mientras **los doce campos de
    contenido quedaban idénticos**. Emitir un sucesor por cada integración habría encadenado registros sin que
    cambiara una sola cifra.]*
    """
    import historical_records as hr
    stored = json.loads((pathlib.Path(__file__).resolve().parent / "docs" / "revision"
                         / SUCCESSOR_RECORD).read_text(encoding="utf-8"))
    fresh = successor_record()
    assert hr.record_problems(stored) == []
    _assert_historical_and_live_measurement(stored, fresh, SUCCESSOR_RECORD,
                                           "test_phase2_amendment_4_invariance.py::test_the_successor_record_is_sealed_and_says_what_it_succeeds")
    pin = stored["succeeds_a_code_pin"]
    assert pin["values"] == BEFORE and pin["digest"] == BEFORE_DIGEST and pin["measured_on_candidate"] == "cc3dede"
    assert stored["classes_found"] == {"INFRASTRUCTURE": 0, "CENSUS": 1, "REPRESENTATION": 1, "PHYSIOLOGY": 0}
    # *[2026-12-31, `TD-902`]* Esta representación NOMBRA a la anterior, y la anterior sigue donde estaba con sus
    # bytes: se comprueban las dos cosas, que es lo que el contrato pide de una sucesión.
    assert stored["provenance"]["supersedes"] == {
        "record": SUCCESSOR_RECORD_V2,
        "file_sha256": hr.file_sha256(pathlib.Path(__file__).resolve().parent / "docs" / "revision"
                                      / SUCCESSOR_RECORD_V2)}
    previous = json.loads((pathlib.Path(__file__).resolve().parent / "docs" / "revision"
                           / SUCCESSOR_RECORD_V2).read_text(encoding="utf-8"))
    assert hr.record_problems(previous) == [] and previous["values"] == stored["values"] == dict(AFTER_TD597), \
        "las quince cifras no se movieron: eso es la invariancia, y por eso la sucesión es sólo de procedencia"
    assert hr.index_problems() == []


def _assert_historical_and_live_measurement(stored, fresh, record_name, node):
    """Keep the sealed A8 provenance exact and separately check live content.

    A9 is a distinct declared amendment. The historical test still runs on
    the immutable A8 source. All measured content must remain identical;
    only the name/digest of the separately verified source may differ.
    """
    from test_core_stage import NEWEST, replay_record_tests
    import runtime_shadow as rs
    import historical_records as hr
    measured = stored["measured_on"]
    if measured["core_digest"] == fresh["measured_on"]["core_digest"]:
        _assert_the_record_still_says_what_the_tree_measures(stored, fresh)
        return
    assert measured["core_digest"] == next(v.digest for v in rs.CORE_LINEAGE
                                            if v.version_id == "PHASE2_AMENDMENT_8")
    assert NEWEST.amendment_8_digest_now() == measured["core_digest"]
    assert fresh["measured_on"]["core_digest"] == NEWEST.amended_core_digest_now() == rs.CORE_LINEAGE[-1].digest
    assert hr.record_problems(stored) == [] and hr.record_problems(fresh) == []
    assert set(stored) == set(fresh)
    for key in stored:
        if key not in ("provenance", "record_digest", "measured_on"):
            assert stored[key] == fresh[key], key
    was, now = stored["provenance"]["generating_code"], fresh["provenance"]["generating_code"]
    assert set(was) == set(now)
    for key in was:
        if key.endswith("::pins"):
            assert was[key] == now[key], key
    assert fresh["measured_on"]["environment"] == measured["environment"]
    replay_record_tests("docs/revision/" + record_name,
                        "d2c270947b7d70949e92ac71581a78a58bb4f5d0", (node,), preview="PHASE2_AMENDMENT_8")


def _assert_the_record_still_says_what_the_tree_measures(stored: dict, fresh: dict) -> None:
    """La regla 3 del contrato `P3-388`, aplicada: el contenido siempre; los bytes, sólo bajo el mismo código.

    Vive aquí y la usan los dos registros de esta sucesión, para que la regla esté escrita una sola vez.
    """
    import historical_records as hr
    body = {k: v for k, v in stored.items() if k not in ("provenance", "record_digest")}
    assert body == {k: v for k, v in fresh.items() if k not in ("provenance", "record_digest")}, (
        "el CONTENIDO del registro ya no es lo que el árbol mide: hace falta un registro SUCESOR, no reescribir éste")
    if hr.same_generating_code(stored, fresh["provenance"]["generating_code"]):
        assert stored == fresh, "mismo código generador y bytes distintos: el registro guardado no es el que genera"
    else:
        # Bajo otro código generador el registro guardado se verifica por lo que es, y se mide QUÉ se movió: nunca el
        # digesto del núcleo ni los pines, que se derivan del contenido y no de los bytes de un archivo.
        was, now = stored["provenance"]["generating_code"], fresh["provenance"]["generating_code"]
        assert set(was) == set(now), "el código generador cambió de piezas, no sólo de contenido"
        content_derived = [k for k in was if k == "clinical_core" or k.endswith("::pins")]
        assert content_derived, "ninguna pieza del código generador se deriva del contenido"
        for key in content_derived:
            assert was[key] == now[key], f"{key} se movió: eso no es una integración inocua"


def test_the_sealing_gate_bites_in_both_of_its_branches():
    """Control de la regla 3: condicionar la igualdad de bytes **no** dejó la prueba sin dientes.

    Se ejercitan las tres cosas que la compuerta tiene que detectar, sobre copias en memoria de los dos registros —no
    se toca ningún archivo—:

    1. **el contenido se movió** → cae, y el mensaje pide un registro SUCESOR (es el disparador correcto, y el único);
    2. **mismo código generador, bytes distintos** → cae;
    3. **una pieza derivada del contenido se movió** (el digesto del núcleo) → cae, aunque el contenido coincida: una
       integración que mueve el núcleo **no** es inocua y no se cuela por la rama permisiva.

    Y lo que **no** debe caer: que un archivo del código generador cambie de SHA sin que ninguna cifra se mueva. Eso
    es lo que pasó al integrar la cabeza publicada, y es lo que la regla 3 permite.
    """
    import copy
    stored = json.loads((pathlib.Path(__file__).resolve().parent / "docs" / "revision"
                         / SUCCESSOR_RECORD).read_text(encoding="utf-8"))
    fresh = successor_record()

    if stored["measured_on"]["core_digest"] != fresh["measured_on"]["core_digest"]:
        _assert_historical_and_live_measurement(stored, fresh, SUCCESSOR_RECORD,
                                               "test_phase2_amendment_4_invariance.py::test_the_sealing_gate_bites_in_both_of_its_branches")
        return

    # 0 · el caso real de hoy: otra SHA de archivo, mismo contenido -> pasa
    _assert_the_record_still_says_what_the_tree_measures(stored, fresh)

    # 1 · el contenido se movió -> cae, pidiendo un sucesor
    moved = copy.deepcopy(fresh)
    moved["values"] = {**moved["values"], "gi_bleed/gi_bleed_57m": "0" * 16}
    with pytest.raises(AssertionError, match="SUCESOR"):
        _assert_the_record_still_says_what_the_tree_measures(stored, moved)

    # 2 · mismo código generador y bytes distintos -> cae
    same_code = copy.deepcopy(fresh)
    same_code["provenance"] = copy.deepcopy(stored["provenance"])
    same_code["record_digest"] = "1" * 64
    with pytest.raises(AssertionError, match="no es el que genera"):
        _assert_the_record_still_says_what_the_tree_measures(stored, same_code)

    # 3 · el digesto del núcleo se movió -> cae, aunque el contenido coincida
    core_moved = copy.deepcopy(fresh)
    core_moved["provenance"]["generating_code"] = {**fresh["provenance"]["generating_code"],
                                                   "clinical_core": "2" * 64}
    with pytest.raises(AssertionError, match="no es una integración inocua"):
        _assert_the_record_still_says_what_the_tree_measures(stored, core_moved)

    # 4 · y el otro registro de esta sucesión pasa por la misma compuerta, con su propia pieza derivada del contenido
    import test_mechanism_matrix as tm
    other = json.loads((pathlib.Path(__file__).resolve().parent / "docs" / "revision"
                        / tm.SUCCESSOR_RECORD).read_text(encoding="utf-8"))
    _assert_the_record_still_says_what_the_tree_measures(other, tm.successor_record())
