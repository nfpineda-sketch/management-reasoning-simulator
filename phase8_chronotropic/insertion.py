"""La inserción candidata en el núcleo: **declarada, probada ida y vuelta, y NO aplicada**.

QUÉ ES ESTO. Si la arquitectura de esta capa pasara al núcleo común, eso sería la **Enmienda 8** del linaje. Este
módulo declara exactamente qué texto se insertaría en qué archivo, comprueba que cada ancla aparece **una sola vez**,
aplica la inserción **en memoria**, la revierte y exige que el resultado sea el archivo vivo **byte a byte**. Es la
misma prueba que `clinical_core/amendment_6.py` y `amendment_7.py` hacen de su propia reversión, con una diferencia
declarada: aquí la inserción **no está aplicada**, y una comprobación verifica que el archivo en disco sigue siendo
el que se midió.

POR QUÉ NO SE APLICA, medido y no supuesto. Abrir la Enmienda 8 cambia el digesto del árbol vivo, y las dos
concesiones de la autoridad viva de desarrollo llevan la versión del núcleo **como literales**
(`runtime_pressure_grant.CORE_VERSION_V11` y `runtime_ne_grant.CORE_VERSION_V9`, las dos nombrando hoy
`PHASE2_AMENDMENT_7`). Abrirla obligaría a una **sexta re-ligación**: concesión de presión V12, de norepinefrina V10
y el par. Este encargo tiene prohibido tocar las concesiones, así que la etapa deja la inserción medida y la
apertura como decisión docente, igual que `docs/PHASE7_ARRIVAL_HEART_RATE.md` dejó la suya.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
#: La etapa que esta inserción abriría, y su predecesora. Ninguna de las dos se registra aquí.
WOULD_OPEN = "PHASE2_AMENDMENT_8"
PREDECESSOR = "PHASE2_AMENDMENT_7"
STATUS = "DECLARED_NOT_APPLIED"

#: El archivo nuevo que la etapa traería: la física, fuera de los archivos comunes, como hicieron la 6 y la 7.
NEW_FILES = ("clinical_core/chronotropic_architecture.py",)

#: Lo que se insertaría, como (texto vivo, texto con la inserción). El texto vivo es el ancla: tiene que aparecer
#: **una sola vez**, y revertir la inserción tiene que devolver el archivo vivo exacto.
INSERTIONS = {
    "clinical_core/derived.py": (
        # 1 · el campo del perfil, junto a los de la sexta y la séptima, APAGADO por omisión
        ("    arrival_impairment_provenance_rule: str | None = None\n"
         "    pressure_levels:",
         "    arrival_impairment_provenance_rule: str | None = None\n"
         "    # PHASE2_AMENDMENT_8: how the ARRIVAL heart rate is separated into its quantities, UNSET (None) by\n"
         "    # default. Unset there is no baseline reader at all and `intrinsic_sinus_rate` is exactly what it was:\n"
         "    # the observed arrival HR when the case declares no baseline. The physics lives in\n"
         "    # `chronotropic_architecture.py` and introduces NO magnitude: it separates the VALUE the course runs on\n"
         "    # from the DECLARATION STATE of that value, so an undeclared baseline yields an UNKNOWN sympathetic\n"
         "    # compensation instead of 0.0, which is an assertion the case does not support.\n"
         "    chronotropic_baseline_rule: str | None = None\n"
         "    pressure_levels:"),
        # 2 · su entrada en el registro de parámetros, PROVISIONAL como las dos anteriores
        ('    "arrival_impairment_provenance_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_7): how an ARRIVAL "',
         '    "chronotropic_baseline_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_8): how the ARRIVAL heart rate is "\n'
         '                                   "separated into a baseline, a sympathetic compensation and a conduction "\n'
         '                                   "state (DECLARED_BASELINE_ONLY, DECLARED_BASELINE_OR_CONDUCTION), or "\n'
         '                                   "None, which is no reader at all and the committed fallback exactly as "\n'
         '                                   "before. It carries NO magnitude: the observed rate, the escape rate and "\n'
         '                                   "the chronotropic reserve are READ from the case, from "\n'
         '                                   "collapse_architecture.AVB and from PHASE2_AMENDMENT_4, and the three "\n'
         '                                   "sensitivity witnesses are read from gi_reference.RESTING_HR with none "\n'
         '                                   "chosen. What it changes is what the model ASSERTS about an undeclared "\n'
         '                                   "baseline: unknown, never zero compensation"),\n'
         '    "arrival_impairment_provenance_rule": (PROVISIONAL, "UNSET (PHASE2_AMENDMENT_7): how an ARRIVAL "'),
    ),
}

#: El SHA de cada archivo tal como esta etapa lo midió. Si no coincide, la inserción se declaró contra otro árbol y
#: la medición no vale: falla cerrado en vez de aplicarse a ciegas.
MEASURED_AGAINST = {
    "clinical_core/derived.py": "1b9290b5afc0cf27f28ab1820e3a5ff8ab5a4fcc1d1e6758e8b2eb1327a3fb29",
}


def _live(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def occurrences(relative: str) -> tuple:
    """Cuántas veces aparece cada ancla en el archivo vivo. Tiene que ser exactamente una."""
    text = _live(relative)
    return tuple(text.count(live) for live, _ in INSERTIONS[relative])


def applied(relative: str) -> str:
    """El texto **con** la inserción, en memoria. No escribe nada."""
    text = _live(relative)
    for live, after in INSERTIONS[relative]:
        if text.count(live) != 1:
            raise AssertionError(f"{relative}: un ancla declarada aparece {text.count(live)} veces")
        text = text.replace(live, after)
    return text


def reverted(relative: str, text: str | None = None) -> str:
    """El texto con la inserción **revertida**, en el orden inverso al de la aplicación."""
    text = applied(relative) if text is None else text
    for live, after in reversed(INSERTIONS[relative]):
        if text.count(after) != 1:
            raise AssertionError(f"{relative}: una inserción aparece {text.count(after)} veces al revertir")
        text = text.replace(after, live)
    return text


def proofs() -> dict:
    """La prueba, archivo por archivo: el ancla única, la ida y vuelta byte a byte, y que **no está aplicada**."""
    out = {}
    for relative in INSERTIONS:
        live = _live(relative)
        live_sha = _sha(live)
        try:
            with_it = applied(relative)
            back = reverted(relative, with_it)
            round_trip = back == live and _sha(back) == live_sha
            grew = len(with_it) > len(live)
        except AssertionError as exc:                                  # noqa: PERF203
            out[relative] = {"anchors_unique": False, "why": str(exc)}
            continue
        out[relative] = {
            "anchors_unique": all(count == 1 for count in occurrences(relative)),
            "round_trips_byte_for_byte": round_trip,
            "the_insertion_grows_the_file": grew,
            "measured_against_matches": live_sha == MEASURED_AGAINST[relative],
            "live_sha": live_sha,
            "applied_sha": _sha(with_it),
            "is_applied_on_disk": live_sha == _sha(with_it),
        }
    return out


def new_files_exist() -> dict:
    """Los archivos nuevos de la etapa **no** están: la etapa no se abrió."""
    return {name: (ROOT / name).exists() for name in NEW_FILES}


def what_opening_it_would_require() -> dict:
    """Lo que abrir la Enmienda 8 exigiría, **leído** de las concesiones vivas y no recordado de un documento."""
    import runtime_ne_grant as ne
    import runtime_pressure_grant as pressure
    import runtime_shadow as shadow

    def _highest(module, prefix):
        versions = sorted(int(name.rsplit("_V", 1)[-1]) for name in vars(module)
                          if name.startswith(prefix) and name.rsplit("_V", 1)[-1].isdigit())
        return versions[-1] if versions else None

    pressure_v = _highest(pressure, "GRANT_ID_V")
    ne_v = _highest(ne, "GRANT_ID_V")
    return {
        "a_new_lineage_member": f"{WOULD_OPEN} tras {shadow.CORE_LINEAGE[-1].version_id}",
        "the_live_lineage_last_member": shadow.CORE_LINEAGE[-1].version_id,
        "a_stage_module_with_proven_reversal": "clinical_core/amendment_8.py",
        "a_record_as_candidate": "docs/revision/PHASE2_AMENDMENT_8.json",
        "the_sixth_relinking": {
            "pressure_grant": {"today": getattr(pressure, f"GRANT_ID_V{pressure_v}", None),
                               "names_core": getattr(pressure, f"CORE_VERSION_V{pressure_v}", None),
                               "would_need": f"GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V{(pressure_v or 0) + 1}"},
            "norepinephrine_grant": {"today": getattr(ne, f"GRANT_ID_V{ne_v}", None),
                                     "names_core": getattr(ne, f"CORE_VERSION_V{ne_v}", None),
                                     "would_need": f"GI_NOREPINEPHRINE_DEVELOPMENT_AUTHORITY_GRANT_V{(ne_v or 0) + 1}"},
            "the_pair": "una sexta re-ligación en runtime_authority_pair.py",
        },
        "why_this_stage_did_not_do_it": ("el encargo prohíbe tocar las concesiones y las instantáneas, y una "
                                         "re-ligación es exactamente eso; abrirla es una decisión docente"),
    }
