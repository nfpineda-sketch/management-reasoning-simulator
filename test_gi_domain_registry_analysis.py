"""Los dominios que el mandato nombra para GI, con su clase, su estado y lo que le falta a cada uno.

El mandato del 2027-01-02 autoriza «construir, emitir y activar en desarrollo las concesiones experimentales
necesarias para que el núcleo fisiológico común gobierne efectivamente los dominios pendientes de GI», y enumera
once cosas. No son once dominios: dos son **requisitos transversales** —lectores reales y retiro de escritores
heredados— que toda sustitución necesita, y las otras nueve son dominios de tres **clases distintas**, con tres
rutas distintas de escritura. Confundirlas haría creer que falta lo mismo en todas.

Esta capa **sólo lee**. No registra ningún dominio, no activa ninguna concesión y no cambia nada ejecutable: dice,
con evidencia, qué le falta a cada uno. Es el mapa que permite trabajar los nueve sin volver a medir el árbol.
"""
from __future__ import annotations

from typing import Any, Mapping

#: Las tres clases, que se distinguen por DÓNDE vive el valor y por tanto por qué ruta tendría que escribirse.
ROOM_OBSERVABLE = "ROOM_OBSERVABLE"
LABORATORY_RESULT = "LABORATORY_RESULT"
INTERNAL_STATE = "INTERNAL_STATE"

#: Los dos requisitos transversales de la lista del mandato. No son dominios: son condiciones de cada uno.
CROSS_CUTTING: tuple[tuple[str, str], ...] = (
    ("REAL_CORE_READERS", "lectores reales del núcleo"),
    ("LEGACY_WRITERS_SUBSTITUTED", "sustitución de escritores heredados"),
)

#: Los nueve dominios, con el campo que cada uno gobernaría y su clase.
#: Los campos son los que el observable vivo tiene de verdad, medidos, no nombres inventados.
THE_NINE_DOMAINS: tuple[dict, ...] = (
    {"id": "gi_perfusion", "mandate_words": "perfusión y relleno capilar", "class": ROOM_OBSERVABLE,
     "fields": ("crt",), "derived": ("extremities", "peripheral_perfusion")},
    {"id": "gi_heart_rate", "mandate_words": "frecuencia cardíaca", "class": ROOM_OBSERVABLE,
     "fields": ("hr",), "derived": ()},
    {"id": "gi_respiratory_rate", "mandate_words": "frecuencia respiratoria", "class": ROOM_OBSERVABLE,
     "fields": ("respiratory_rate",), "derived": ("work_of_breathing",)},
    {"id": "gi_consciousness", "mandate_words": "consciencia", "class": ROOM_OBSERVABLE,
     "fields": ("mental_status",), "derived": ()},
    {"id": "gi_haemoglobin", "mandate_words": "hemoglobina", "class": LABORATORY_RESULT,
     "fields": ("hemoglobin_g_dl",), "derived": ()},
    {"id": "gi_lactate", "mandate_words": "lactato", "class": LABORATORY_RESULT,
     "fields": ("lactate_mmol_l",), "derived": ()},
    {"id": "gi_acid_base", "mandate_words": "fisiología ácido-base", "class": LABORATORY_RESULT,
     "fields": ("ph", "pco2_mm_hg", "bicarbonate_mmol_l"), "derived": ()},
    {"id": "gi_intravascular_balance", "mandate_words": "balance intravascular", "class": INTERNAL_STATE,
     "fields": (), "derived": ()},
    {"id": "gi_source_control", "mandate_words": "control de la fuente", "class": INTERNAL_STATE,
     "fields": (), "derived": ()},
)

#: Qué le falta a cada CLASE, que es lo que no se ve mirando dominio a dominio.
WHAT_EACH_CLASS_NEEDS: dict[str, str] = {
    ROOM_OBSERVABLE: (
        "nada nuevo en la arquitectura: el contrato de `AuthorityDomainSpec` escribe exactamente estos campos, "
        "así que le falta su registro, su concesión y su instantánea"
    ),
    LABORATORY_RESULT: (
        "una ruta de escritura que hoy NO existe: estos cinco campos la sala los nombra y **nunca viajan en el "
        "estado** (medido en `test_integration_metrics_analysis`), de modo que no hay campo de `observable` que "
        "un dominio pueda poseer. Es la razón medida de que `gi_laboratory` saque 2 de 6 en las pruebas causales"
    ),
    INTERNAL_STATE: (
        "no tiene observable que gobernar: gobierna **consecuencias**. Una sustitución aquí no se demuestra "
        "escribiendo un campo, sino midiendo que los campos que dependen de él cambian por el núcleo y no por el "
        "motor heredado"
    ),
}

#: Lo que esta capa NO establece, dicho una vez.
WHAT_THIS_DOES_NOT_ESTABLISH: tuple[str, ...] = (
    "que activar un dominio sea clínicamente correcto: la magnitud es otra pregunta, y en perfusión está abierta",
    "que exista una revisión docente de ninguno: no existe",
    "que registrar un dominio lo active: el registro es una condición, no la activación",
    "que las tres clases cuesten lo mismo: la de laboratorio necesita arquitectura nueva",
)


def _registry() -> Mapping[str, Any]:
    import runtime_authority as ra
    return ra.AUTHORITY_DOMAINS


def registered_today() -> dict[str, Any]:
    """Qué admite hoy la compuerta de autoridad, leído del registro y no supuesto."""
    out: dict[str, Any] = {}
    for key, spec in _registry().items():
        out[str(key)] = {
            "fields": tuple(spec.fields),
            "derived_in_display": tuple(spec.derived_in_display),
            "grant_id": str(spec.grant_id),
            "grant_module_is_routed": bool(spec.grant_module_is_routed),
            "live": bool(spec.live),
        }
    return out


def domain_status() -> dict[str, Any]:
    """Los nueve, cada uno con su clase, si está registrado, si está vivo y qué le falta."""
    registry = registered_today()
    by_fields = {tuple(row["fields"]): name for name, row in registry.items()}
    rows: dict[str, Any] = {}
    for item in THE_NINE_DOMAINS:
        fields = tuple(item["fields"])
        registered_as = by_fields.get(fields) if fields else None
        row = registry.get(registered_as or "", {})
        missing: list[str] = []
        if not registered_as:
            missing.append("REGISTERED_IN_THE_AUTHORITY_GATE")
        if not row.get("grant_id"):
            missing.append("A_GRANT_ID")
        if not row.get("grant_module_is_routed"):
            missing.append("A_ROUTED_GRANT_MODULE")
        if not row.get("live"):
            missing.append("A_LIVE_DEVELOPMENT_AUTHORITY")
        if item["class"] == LABORATORY_RESULT:
            missing.append("A_WRITE_ROUTE_FOR_A_FIELD_THE_STATE_DOES_NOT_CARRY")
        if item["class"] == INTERNAL_STATE:
            missing.append("A_WAY_TO_DEMONSTRATE_SUBSTITUTION_WITHOUT_AN_OBSERVABLE")
        rows[item["id"]] = {
            "mandate_words": item["mandate_words"],
            "class": item["class"],
            "fields": fields,
            "derived": tuple(item["derived"]),
            "registered_as": registered_as,
            "grant_id": row.get("grant_id", ""),
            "live": bool(row.get("live")),
            "missing": tuple(missing),
            "what_its_class_needs": WHAT_EACH_CLASS_NEEDS[item["class"]],
        }
    return rows


def by_class() -> dict[str, tuple]:
    rows = domain_status()
    return {
        name: tuple(sorted(k for k, v in rows.items() if v["class"] == name))
        for name in (ROOM_OBSERVABLE, LABORATORY_RESULT, INTERNAL_STATE)
    }


def the_closest_one() -> dict[str, Any]:
    """Cuál está a menos distancia de gobernar, medido por lo que le falta y no por impresión."""
    rows = domain_status()
    order = sorted(rows.items(), key=lambda kv: (len(kv[1]["missing"]), kv[0]))
    nearest, detail = order[0]
    return {
        "domain": nearest,
        "missing": detail["missing"],
        "how_many_missing": len(detail["missing"]),
        "the_rest": {k: len(v["missing"]) for k, v in order[1:]},
        "caveat": (
            "estar cerca en arquitectura no es estar listo en clínica: la perfusión tiene su concesión emitida y "
            "sus cuatro condiciones técnicas cerradas, y aun así su relleno EMPEORA tras la reanimación "
            "(4,7 → 4,8 → 5,4 s contra 3,9 → 2,5 → 3,3 s de la sala), que es la decisión D5 abierta"
        ),
    }


def problems() -> list[str]:
    out: list[str] = []
    rows = domain_status()
    if len(rows) != 9:
        out.append(f"NO_SON_NUEVE_DOMINIOS:{len(rows)}")
    if len(CROSS_CUTTING) + len(THE_NINE_DOMAINS) != 11:
        out.append("LA_LISTA_DEL_MANDATO_NO_SUMA_ONCE")
    for name, row in rows.items():
        if row["class"] not in WHAT_EACH_CLASS_NEEDS:
            out.append(f"CLASE_SIN_DECLARAR:{name}")
        if row["live"] and row["missing"]:
            out.append(f"VIVO_Y_CON_FALTANTES:{name}")
        if row["class"] == ROOM_OBSERVABLE and not row["fields"]:
            out.append(f"OBSERVABLE_SIN_CAMPO:{name}")
        if row["class"] == INTERNAL_STATE and row["fields"]:
            out.append(f"ESTADO_INTERNO_CON_CAMPO:{name}")
    return out
