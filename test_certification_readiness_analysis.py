"""¿Está el candidato en condiciones de que se lance una certificación integral? Las condiciones, comprobadas.

POR QUÉ EXISTE. La persona docente fijó el 2026-12-22 qué debe mantenerse —reproducción histórica exacta, registros
sellados, trazabilidad del linaje, concesiones versionadas, pruebas obligatorias de PostgreSQL, conciliación
completa de manifiestos, controles negativos, y detección de trabajadores caídos e interrupciones— y pidió
completar las verificaciones focalizadas y de nivel 2 **antes** de iniciar otra certificación integral. Hasta hoy
eso era un juicio: alguien miraba varios informes y decía «parece que sí». Esto lo vuelve una **comprobación**.

QUÉ HACE. Lee el informe de una corrida del ejecutor y el estado del repositorio, y da cada condición por separado
con su evidencia. No lanza nada, no aprueba nada y no escribe: decir que las condiciones se cumplen no es decir que
el candidato esté certificado, que eso lo dice la certificación.

QUÉ NO HACE. No afloja ninguna condición ni introduce ninguna tolerancia: una condición que no se puede evaluar
queda `NO_EVALUABLE` y **cuenta como no cumplida**, nunca como cumplida por omisión.
"""
from __future__ import annotations

import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent

#: Las ocho condiciones del encargo, más las dos que el propio ciclo añadió (el candidato inmutable y el entorno de
#: referencia, sin el cual «reproducción exacta» no significa nada). El nombre es el del encargo, no uno inventado.
CONDICIONES: tuple = (
    "conciliacion_completa_de_manifiestos",
    "sin_trabajadores_caidos",
    "sin_interrupciones_ni_tiempos_de_espera",
    "sin_archivos_cuyas_pruebas_faltan",
    "sin_omisiones_por_configuracion",
    "pruebas_obligatorias_de_postgresql",
    "candidato_inmutable_durante_la_corrida",
    "registros_sellados_sin_problemas_de_indice",
    "trazabilidad_del_linaje",
    "concesiones_versionadas",
    "entorno_de_referencia_para_la_reproduccion_exacta",
)
#: Los códigos de salida que NO son ni verde ni «hubo fallas»: cada uno es una corrida que no se puede leer como
#: completa. `hubo_fallas` sí se puede: dice que terminó y que algo falló, que es otra cosa.
CLASES_QUE_IMPIDEN_LEER_LA_CORRIDA: tuple = (
    "expiro_el_tiempo_de_espera", "interrumpido", "error_interno_de_pytest", "mal_uso_de_pytest",
)

#: `ninguna_prueba_recogida` (código 5) va aparte, y no en la tupla de arriba, por `TD-314`. Medido el 2026-12-22 en
#: el fragmento 1 de la corrida `50971605232`: la condición se llamaba «sin interrupciones ni tiempos de espera» y la
#: incumplía `test_gi_reader_guards.py`, que **no se interrumpió ni expiró**: pytest corrió entero y dijo, con razón,
#: que ese archivo no declara ninguna prueba. Es la misma distinción que `TD-202` tuvo que hacer dentro del ejecutor
#: —una regresión real, un tiempo de espera y un defecto son TRES cosas—, que esta compuerta no había heredado.
#:
#: Y no basta con sacarla de la tupla: un archivo sin pruebas puede ser legítimo (un generador, un módulo de ayudas
#: con prefijo `test_`) o puede ser un agujero (un archivo cuyas pruebas desaparecieron). La diferencia **se deriva**
#: del manifiesto y no de una lista escrita a mano: si el manifiesto esperaba cero pruebas de ese archivo, lo que
#: pytest dice coincide con lo que el candidato declara; si esperaba alguna, falta.
CLASE_SIN_PRUEBAS = "ninguna_prueba_recogida"


def _archivos_sin_pruebas_que_faltan(informe: dict) -> dict:
    """Los archivos que no recogieron ninguna prueba Y de los que el manifiesto esperaba alguna."""
    clases = informe.get("clasificacion_de_salida") or {}
    sin_pruebas = list(clases.get(CLASE_SIN_PRUEBAS) or [])
    esperadas = ((informe.get("manifiesto") or {}).get("por_archivo") or {})
    faltan = {nombre: esperadas.get(nombre) for nombre in sin_pruebas if (esperadas.get(nombre) or 0) > 0}
    return {"sin_pruebas": sin_pruebas, "el_manifiesto_esperaba_alguna": faltan,
            "coinciden_con_el_manifiesto": [n for n in sin_pruebas if n not in faltan],
            "significa": ("un archivo sin pruebas del que el manifiesto tampoco esperaba ninguna es coherente "
                          "—un generador, un módulo de ayudas—; uno del que esperaba alguna es un agujero")}


def _de_la_corrida(informe: dict) -> dict:
    """Las condiciones que se leen del informe del ejecutor, cada una con lo que la sostiene."""
    manifiesto = informe.get("manifiesto") or {}
    cifras = informe.get("cifras") or {}
    caidos = informe.get("obreros_caidos") or {}
    omisiones = informe.get("omisiones_por_configuracion") or {}
    postgres = informe.get("postgres") or {}
    clases = {k: v for k, v in (informe.get("clasificacion_de_salida") or {}).items() if k != "significa"}
    impiden = {k: v for k, v in clases.items()
               if k in CLASES_QUE_IMPIDEN_LEER_LA_CORRIDA or k.startswith("salida_")}
    return {
        "conciliacion_completa_de_manifiestos": {
            "cumple": bool(manifiesto) and manifiesto.get("faltan") == 0 and manifiesto.get("duplicadas") == 0
                      and manifiesto.get("inesperadas") == 0 and manifiesto.get("vistas") == manifiesto.get("esperadas"),
            "evidencia": manifiesto or "el informe no trae manifiesto"},
        "sin_trabajadores_caidos": {
            "cumple": caidos.get("cuantos") == 0,
            "evidencia": {"cuantos": caidos.get("cuantos"), "casos": caidos.get("casos")}},
        "sin_interrupciones_ni_tiempos_de_espera": {
            "cumple": bool(clases) and not impiden,
            "evidencia": {"clases": clases, "las_que_impiden_leer_la_corrida": impiden}},
        "sin_archivos_cuyas_pruebas_faltan": {
            "cumple": bool(clases) and not _archivos_sin_pruebas_que_faltan(informe)["el_manifiesto_esperaba_alguna"],
            "evidencia": _archivos_sin_pruebas_que_faltan(informe)},
        "sin_omisiones_por_configuracion": {
            "cumple": omisiones.get("cuantas") == 0 and cifras.get("omitidas_por_configuracion") == 0,
            "evidencia": {"cuantas": omisiones.get("cuantas"), "motivos": omisiones.get("motivos")}},
        "pruebas_obligatorias_de_postgresql": {
            # `NO_APLICA` era el agujero de TD-201: el nivel decidía en vez de los archivos. Ya no se acepta.
            "cumple": postgres.get("estado") in ("LEVANTADO", "NO_HACE_FALTA"),
            "evidencia": postgres or "el informe no trae estado de PostgreSQL"},
        "candidato_inmutable_durante_la_corrida": {
            "cumple": informe.get("candidato_inmutable") is True,
            "evidencia": {"candidato_inmutable": informe.get("candidato_inmutable"),
                          "huella_fin": informe.get("huella_fin")}},
    }


def _del_repositorio() -> dict:
    """Las condiciones que no dependen de ninguna corrida: el estado del linaje, los sellados y la plataforma."""
    salida = {}
    try:
        import historical_records as hr
        problemas = hr.index_problems()
        salida["registros_sellados_sin_problemas_de_indice"] = {
            "cumple": not problemas, "evidencia": {"problemas": list(problemas)[:10], "cuantos": len(problemas)}}
    except Exception as error:
        salida["registros_sellados_sin_problemas_de_indice"] = {
            "cumple": False, "evidencia": f"NO_EVALUABLE: {type(error).__name__}: {error}"}
    try:
        import runtime_shadow_evidence as ev
        veredicto = ev.core_lineage_verdict()
        salida["trazabilidad_del_linaje"] = {
            # Un candidato CANDIDATE hace fallar `active_core_certified`, y eso es correcto: lo que esta condición
            # exige es que el linaje se pueda LEER y que lo único que falte sea la certificación, no que ya esté.
            "cumple": isinstance(veredicto, dict) and set(veredicto.get("failed") or []) <= {"active_core_certified"},
            "evidencia": {k: veredicto.get(k) for k in ("ok", "failed")} if isinstance(veredicto, dict) else veredicto}
    except Exception as error:
        salida["trazabilidad_del_linaje"] = {"cumple": False,
                                             "evidencia": f"NO_EVALUABLE: {type(error).__name__}: {error}"}
    try:
        import runtime_pressure_grant as pg, runtime_ne_grant as ng
        viva_presion = pg.registered_grant(pg.LIVE_GRANT_ID, pg.LIVE_GRANT_FINGERPRINT) is not None
        viva_ne = ng.registered_grant(ng.LIVE_GRANT_ID) is not None
        salida["concesiones_versionadas"] = {
            "cumple": bool(viva_presion and viva_ne and pg.LIVE_GRANT_ID not in pg.SUPERSEDED
                           and ng.LIVE_GRANT_ID not in ng.SUPERSEDED),
            "evidencia": {"presion": pg.LIVE_GRANT_ID, "norepinefrina": ng.LIVE_GRANT_ID,
                          "registradas_presion": len(pg.REGISTERED_GRANTS),
                          "registradas_norepinefrina": len(ng.REGISTERED_NE_GRANTS)}}
    except Exception as error:
        salida["concesiones_versionadas"] = {"cumple": False,
                                             "evidencia": f"NO_EVALUABLE: {type(error).__name__}: {error}"}
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("nr", AQUI / "test_numeric_reference_analysis.py")
        nr = importlib.util.module_from_spec(spec); spec.loader.exec_module(nr)
        veredicto = nr.es_la_referencia()
        salida["entorno_de_referencia_para_la_reproduccion_exacta"] = {
            "cumple": bool(veredicto.get("es_la_referencia")),
            "evidencia": {k: veredicto.get(k) for k in ("es_la_referencia", "digesto_aqui", "cuantas_difieren",
                                                        "plataforma_que_difiere")}}
    except Exception as error:
        salida["entorno_de_referencia_para_la_reproduccion_exacta"] = {
            "cumple": False, "evidencia": f"NO_EVALUABLE: {type(error).__name__}: {error}"}
    return salida


def listo_para_la_integral(ruta_informe=None) -> dict:
    """Las diez condiciones, con su evidencia, y el veredicto. Sin informe, las seis de la corrida son NO_EVALUABLE."""
    if ruta_informe is None:
        condiciones = {nombre: {"cumple": False, "evidencia": "NO_EVALUABLE: no se dio ningún informe de corrida"}
                       for nombre in CONDICIONES[:6]}
    else:
        condiciones = _de_la_corrida(json.loads(Path(ruta_informe).read_text(encoding="utf-8")))
    condiciones.update(_del_repositorio())
    faltan = sorted(nombre for nombre in CONDICIONES if not condiciones.get(nombre, {}).get("cumple"))
    return {
        "informe": str(ruta_informe) if ruta_informe else None,
        "condiciones": {nombre: condiciones.get(nombre, {"cumple": False, "evidencia": "NO_EVALUABLE: sin evaluar"})
                        for nombre in CONDICIONES},
        "cuantas_cumplen": sum(1 for nombre in CONDICIONES if condiciones.get(nombre, {}).get("cumple")),
        "cuantas_son": len(CONDICIONES),
        "no_cumplen": faltan,
        "listo": not faltan,
        "significa": ("`listo` dice que las condiciones para LANZAR una certificación integral se cumplen, no que el "
                      "candidato esté certificado. Una condición que no se puede evaluar cuenta como NO cumplida: "
                      "ninguna se da por buena por omisión, y ninguna admite tolerancia"),
    }
