"""La compuerta de condiciones para lanzar la integral, comprobada en las dos direcciones.

Una compuerta que diga «listo» cuando no lo está es peor que no tenerla: haría lanzar una certificación de cinco
horas sobre un candidato que no la soporta. Por eso cada condición tiene aquí su informe limpio y su informe roto.
"""
from __future__ import annotations

import ast
import importlib.util
import json
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent
RUTA = RAIZ / "test_certification_readiness_analysis.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("listo_bajo_prueba", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


C = _cargar()

LIMPIO = {
    "candidato_inmutable": True,
    "huella_fin": "a" * 64,
    "cifras": {"pruebas": 10, "fallas": 0, "errores": 0, "omitidas": 0, "omitidas_por_configuracion": 0},
    "clasificacion_de_salida": {"verde": ["test_uno.py"], "significa": "..."},
    "obreros_caidos": {"cuantos": 0, "casos": []},
    "omisiones_por_configuracion": {"cuantas": 0, "motivos": []},
    "postgres": {"estado": "LEVANTADO", "bases": 2},
    "manifiesto": {"esperadas": 10, "vistas": 10, "faltan": 0, "duplicadas": 0, "inesperadas": 0},
}


def _con(cambios: dict, tmp_path: Path) -> Path:
    informe = {**LIMPIO, **cambios}
    ruta = tmp_path / "informe.json"
    ruta.write_text(json.dumps(informe), encoding="utf-8")
    return ruta


def _condiciones(ruta) -> dict:
    return {nombre: dato["cumple"] for nombre, dato in C.listo_para_la_integral(ruta)["condiciones"].items()}


# -- A. con un informe limpio, las seis de la corrida se cumplen ---------------------------------------------------
def test_a1_el_informe_limpio_cumple_las_seis_condiciones_de_la_corrida(tmp_path):
    cumplen = _condiciones(_con({}, tmp_path))
    for nombre in C.CONDICIONES[:6]:
        assert cumplen[nombre] is True, nombre


# -- B. cada defecto rompe su condición y SÓLO la suya ---------------------------------------------------------
@pytest.mark.parametrize("cambios, condicion", [
    ({"manifiesto": {"esperadas": 10, "vistas": 9, "faltan": 1, "duplicadas": 0, "inesperadas": 0}},
     "conciliacion_completa_de_manifiestos"),
    ({"manifiesto": {"esperadas": 10, "vistas": 10, "faltan": 0, "duplicadas": 2, "inesperadas": 0}},
     "conciliacion_completa_de_manifiestos"),
    ({"manifiesto": {"esperadas": 10, "vistas": 11, "faltan": 0, "duplicadas": 0, "inesperadas": 1}},
     "conciliacion_completa_de_manifiestos"),
    ({"obreros_caidos": {"cuantos": 1, "casos": ["test_x.py: TypeError"]}}, "sin_trabajadores_caidos"),
    ({"clasificacion_de_salida": {"expiro_el_tiempo_de_espera": ["test_lento.py"]}},
     "sin_interrupciones_ni_tiempos_de_espera"),
    ({"clasificacion_de_salida": {"interrumpido": ["test_x.py"]}}, "sin_interrupciones_ni_tiempos_de_espera"),
    ({"clasificacion_de_salida": {"salida_-9_el_proceso_murio": ["test_x.py"]}},
     "sin_interrupciones_ni_tiempos_de_espera"),
    ({"clasificacion_de_salida": {"ninguna_prueba_recogida": ["test_vacio.py"]}},
     "sin_interrupciones_ni_tiempos_de_espera"),
    ({"omisiones_por_configuracion": {"cuantas": 15, "motivos": ["MRS_TEST_POSTGRES_URL is not set"]},
      "cifras": {**LIMPIO["cifras"], "omitidas_por_configuracion": 15}}, "sin_omisiones_por_configuracion"),
    ({"postgres": {"estado": "NO_APLICA"}}, "pruebas_obligatorias_de_postgresql"),
    ({"postgres": {"estado": "SIN_BINARIOS", "ruta": "/usr/lib/postgresql/16/bin"}},
     "pruebas_obligatorias_de_postgresql"),
    ({"candidato_inmutable": False}, "candidato_inmutable_durante_la_corrida"),
])
def test_b1_cada_defecto_rompe_su_condicion(tmp_path, cambios, condicion):
    cumplen = _condiciones(_con(cambios, tmp_path))
    assert cumplen[condicion] is False, f"{condicion} debería no cumplirse con {cambios}"
    otras = [n for n in C.CONDICIONES[:6] if n != condicion]
    assert all(cumplen[n] for n in otras), {n: cumplen[n] for n in otras}


def test_b2_el_estado_no_aplica_de_postgresql_es_el_agujero_de_td_201_y_no_se_acepta(tmp_path):
    """La condición que el encargo nombra: las pruebas de PostgreSQL son obligatorias. `NO_APLICA` era el estado que
    el ejecutor ponía cuando el NIVEL decidía en vez de los archivos, y con él quince pruebas se omitían en
    silencio. Aquí no cuenta como cumplida, y `NO_HACE_FALTA` sí, que es otra cosa: ningún archivo la pide."""
    assert _condiciones(_con({"postgres": {"estado": "NO_APLICA"}}, tmp_path))["pruebas_obligatorias_de_postgresql"] is False
    assert _condiciones(_con({"postgres": {"pedido_por": [], "estado": "NO_HACE_FALTA"}}, tmp_path))["pruebas_obligatorias_de_postgresql"] is True


def test_b3_hubo_fallas_no_impide_leer_la_corrida_pero_un_tiempo_de_espera_si(tmp_path):
    """La distinción de TD-202, aplicada: un archivo con fallas TERMINÓ y su corrida se puede leer; uno que expiró,
    no. Son clases distintas y la compuerta las trata distinto a propósito."""
    con_fallas = _condiciones(_con({"clasificacion_de_salida": {"hubo_fallas": ["test_rojo.py"]}}, tmp_path))
    assert con_fallas["sin_interrupciones_ni_tiempos_de_espera"] is True
    expirado = _condiciones(_con({"clasificacion_de_salida": {"expiro_el_tiempo_de_espera": ["test_rojo.py"]}}, tmp_path))
    assert expirado["sin_interrupciones_ni_tiempos_de_espera"] is False


# -- C. sin informe, nada se da por bueno --------------------------------------------------------------------------
def test_c1_sin_informe_las_seis_de_la_corrida_son_no_evaluables_y_cuentan_como_no_cumplidas():
    veredicto = C.listo_para_la_integral()
    assert veredicto["listo"] is False
    for nombre in C.CONDICIONES[:6]:
        dato = veredicto["condiciones"][nombre]
        assert dato["cumple"] is False
        assert "NO_EVALUABLE" in str(dato["evidencia"])


def test_c2_un_informe_al_que_le_falta_una_seccion_no_cumple_esa_condicion(tmp_path):
    ruta = tmp_path / "informe.json"
    ruta.write_text(json.dumps({"cifras": {}}), encoding="utf-8")
    cumplen = _condiciones(ruta)
    assert not any(cumplen[n] for n in C.CONDICIONES[:6]), cumplen


# -- D. las condiciones del repositorio ----------------------------------------------------------------------------
def test_d1_el_linaje_tolera_que_falte_la_certificacion_y_nada_mas(monkeypatch):
    """Un candidato CANDIDATE hace fallar `active_core_certified`, y eso es lo correcto mientras la enmienda no esté
    certificada: la condición exige que el linaje se pueda LEER y que no falte nada más."""
    import runtime_shadow_evidence as ev
    monkeypatch.setattr(ev, "core_lineage_verdict", lambda: {"ok": False, "failed": ["active_core_certified"]})
    assert C._del_repositorio()["trazabilidad_del_linaje"]["cumple"] is True
    monkeypatch.setattr(ev, "core_lineage_verdict",
                        lambda: {"ok": False, "failed": ["active_core_certified", "phase2_digest"]})
    assert C._del_repositorio()["trazabilidad_del_linaje"]["cumple"] is False


def test_d2_una_concesion_viva_superada_no_cumple(monkeypatch):
    import runtime_pressure_grant as pg
    monkeypatch.setattr(pg, "SUPERSEDED", {**dict(pg.SUPERSEDED), pg.LIVE_GRANT_ID: {"by": "x", "since": "y"}})
    assert C._del_repositorio()["concesiones_versionadas"]["cumple"] is False


#: La condición del entorno de referencia habla de ESTA máquina, no del árbol: fuera de la referencia no se cumple
#: y eso es correcto. Separarla de las otras tres es lo que distingue «el repositorio está mal» de «esta máquina no
#: es la referencia». Mismo problema y mismo remedio que `TD-275`, aquí por otra puerta.
DEL_ENTORNO = "entorno_de_referencia_para_la_reproduccion_exacta"
MOTIVO_FUERA_DE_LA_REFERENCIA = (
    "MRS_NUMERIC_REFERENCE_ENVIRONMENT: esta máquina no es el entorno de referencia para la verificación exacta")


def test_d3_las_del_repositorio_se_cumplen_hoy_en_este_arbol():
    """Las que dependen del ÁRBOL —sellados, linaje y concesiones— se cumplen en cualquier máquina, y se quiere que
    fallen en voz alta si dejan de cumplirse."""
    estado = {k: v for k, v in C._del_repositorio().items() if k != DEL_ENTORNO}
    assert len(estado) == 3, sorted(estado)
    assert all(dato["cumple"] for dato in estado.values()), json.dumps(estado, ensure_ascii=False, default=str)[:1500]


def test_d3b_la_del_entorno_se_cumple_solo_en_el_entorno_de_referencia():
    """La cuarta. Fuera de la referencia se OMITE por configuración, que sigue impidiendo el verde, en vez de leerse
    como un defecto del árbol."""
    dato = C._del_repositorio()[DEL_ENTORNO]
    if not dato["cumple"]:
        pytest.skip(f"{MOTIVO_FUERA_DE_LA_REFERENCIA} — {json.dumps(dato['evidencia'], ensure_ascii=False, default=str)[:300]}")
    assert dato["cumple"]


# -- E. lo que la compuerta NO hace ----------------------------------------------------------------------------
def test_e1_no_lanza_nada_ni_escribe_nada():
    arbol = ast.parse(RUTA.read_text(encoding="utf-8"))
    atributos = {n.func.attr for n in ast.walk(arbol) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
    for prohibida in ("run", "Popen", "write_text", "write_bytes", "post", "dispatch"):
        assert prohibida not in atributos, prohibida


def test_e2_no_declara_ninguna_tolerancia():
    texto = RUTA.read_text(encoding="utf-8")
    for prohibido in ("isclose", "rel_tol", "abs_tol", "approx", "TOLERANCIA"):
        assert prohibido not in texto, prohibido
    assert "cuenta como NO cumplida" in texto or "cuenta como no cumplida" in texto.lower()


def test_e3_listo_no_quiere_decir_certificado():
    assert "no que el" in C.listo_para_la_integral()["significa"]


def test_e4_el_modulo_no_cuenta_como_modulo_de_aplicacion():
    spec = importlib.util.spec_from_file_location("tp", RAIZ / "test_tone_pathway_analysis.py")
    tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
    assert RUTA.name not in tp.application_modules() and Path(__file__).name not in tp.application_modules()
