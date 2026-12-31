"""El ejecutor de verificación escalonada, probado sobre un repositorio sintético.

Lo que se prueba aquí no es que el ejecutor pase, sino que **no deja pasar**: que una prueba que falta
o que se repite vuelve roja la corrida, que un candidato que cambió durante la corrida la invalida, y que
una salida de otro candidato, otro manifiesto, otro entorno u otra configuración **no se reanuda**.

No toca el repositorio real: cada caso construye su propio árbol con dos archivos de prueba triviales.
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

RUTA = Path(__file__).resolve().parent / ".claude" / "skills" / "verificar-y-entregar" / "scripts" / "verificacion.py"


def _cargar():
    spec = importlib.util.spec_from_file_location("verificacion_bajo_prueba", RUTA)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


V = _cargar()

DOS = {
    "test_uno.py": "def test_a():\n    assert True\n\n\ndef test_b():\n    assert True\n",
    "test_dos.py": "import pytest\n\n\n@pytest.mark.parametrize('n', [1, 2, 3])\ndef test_c(n):\n    assert n\n",
}


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    arbol = tmp_path / "repo"
    arbol.mkdir()
    for nombre, texto in DOS.items():
        (arbol / nombre).write_text(texto, encoding="utf-8")
    (arbol / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")  # como el repositorio real
    subprocess.run(["git", "init", "-q"], cwd=arbol, check=True)
    subprocess.run(["git", "add", "-A"], cwd=arbol, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base"], cwd=arbol, check=True)
    return arbol


@pytest.fixture(autouse=True)
def _sin_vista_previa_heredada(monkeypatch):
    """Estas pruebas corren el ejecutor DENTRO de una corrida del ejecutor, y heredan su entorno.

    `MRS_CORE_CERTIFICATION_PREVIEW` heredada dispara la compuerta de `TD-271` en cada corrida sintética, que no pide
    ninguna vista previa: 33 de 55 fallaban por eso. Es el mismo aislamiento que `TD-272` tuvo que hacer con
    `MRS_TEST_POSTGRES_URL`. Las pruebas de la serie K la ponen ellas mismas en su cuerpo, que se ejecuta después de
    las fixtures, así que esta no les quita nada.
    """
    monkeypatch.delenv("MRS_CORE_CERTIFICATION_PREVIEW", raising=False)


def _correr(repo: Path, salida: Path, **kw):
    opciones = {"patron": "test_*.py", "particiones": 2, "timeout": 120, "nivel": "nivel3"}
    opciones.update(kw)
    return V.correr(repo, salida, **opciones)


# -- A. el manifiesto manda ----------------------------------------------------------------------------------------
def test_a1_una_corrida_completa_concilia_contra_el_manifiesto(repo, tmp_path):
    informe = _correr(repo, tmp_path / "s")
    assert informe["manifiesto"] == {"esperadas": 5, "vistas": 5, "faltan": 0, "duplicadas": 0, "inesperadas": 0,
                                     "faltan_ejemplo": [], "duplicadas_ejemplo": [], "inesperadas_ejemplo": []}
    assert informe["cifras"]["pruebas"] == 5 and informe["ok"] is True


def test_a2_el_manifiesto_ve_las_pruebas_parametrizadas_una_por_una(repo, tmp_path):
    manifest = V.manifiesto(repo, "test_*.py")
    assert sorted(manifest["ids"]) == ["test_dos.py::test_c[1]", "test_dos.py::test_c[2]", "test_dos.py::test_c[3]",
                                       "test_uno.py::test_a", "test_uno.py::test_b"]


def test_a3_una_prueba_que_no_se_ejecuto_vuelve_roja_la_corrida(repo, tmp_path):
    """El fallo que la suite anterior no veía: particiones que expiran y un total menor, pero `valida: true`."""
    informe = _correr(repo, tmp_path / "s", archivos=["test_uno.py"], patron="test_*.py")
    # el manifiesto de un nivel acotado es el de SUS archivos: conciliado y verde
    assert informe["manifiesto"]["faltan"] == 0 and informe["ok"] is True
    # pero contra el manifiesto completo del repositorio, faltan las tres de test_dos.py
    completo = V.manifiesto(repo, "test_*.py")
    vistas = set()
    for fila in informe["por_archivo"]:
        vistas |= set(V._contar(tmp_path / "s" / "xml" / f"{Path(fila['archivo']).stem}.xml", fila["archivo"])["ids"])
    assert sorted(set(completo["ids"]) - vistas) == ["test_dos.py::test_c[1]", "test_dos.py::test_c[2]",
                                                     "test_dos.py::test_c[3]"]


def test_a4_una_prueba_fallida_vuelve_roja_la_corrida(repo, tmp_path):
    (repo / "test_uno.py").write_text("def test_a():\n    assert False\n", encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "rojo"], cwd=repo, check=True)
    informe = _correr(repo, tmp_path / "s")
    assert informe["cifras"]["fallas"] == 1 and informe["ok"] is False


# -- B. el candidato no se mueve -----------------------------------------------------------------------------------
def test_b1_un_candidato_que_cambia_durante_la_corrida_invalida_el_resultado(repo, tmp_path, monkeypatch):
    original = V.ejecutar_archivo

    def editando(repo_, salida, archivo, timeout, extra=(), **resto):
        fila = original(repo_, salida, archivo, timeout, extra, **resto)
        (repo_ / "nuevo_archivo.py").write_text("# editado mientras corría\n", encoding="utf-8")
        return fila

    # El doble tiene que ACEPTAR lo que el ejecutor pasa. Medido el 2026-12-21: sin `**resto` el obrero moría con
    # TypeError al llegar `url_postgres`, no se ejecutaba ningún archivo, el archivo nuevo no se escribía y la prueba
    # informaba el candidato como inmutable: la garantía quedaba anulada sin que nada lo dijera. Se comprueba que el
    # doble cubre la firma real, para que un cambio de firma falle AQUÍ y no en silencio.
    import inspect
    reales = inspect.signature(original).parameters
    doble = inspect.signature(editando).parameters
    assert any(p.kind is inspect.Parameter.VAR_KEYWORD for p in doble.values()) or set(reales) <= set(doble), \
        (sorted(reales), sorted(doble))
    monkeypatch.setattr(V, "ejecutar_archivo", editando)
    informe = _correr(repo, tmp_path / "s")
    assert informe["candidato_inmutable"] is False and informe["ok"] is False


def test_b2_la_huella_cubre_el_diff_y_los_archivos_nuevos(repo):
    antes = V.huella(repo)
    (repo / "test_tres.py").write_text("def test_d():\n    assert True\n", encoding="utf-8")
    assert V.huella(repo) != antes
    (repo / "test_tres.py").unlink()
    assert V.huella(repo) == antes


# -- C. la reanudación está atada ----------------------------------------------------------------------------------
def test_c1_una_corrida_interrumpida_se_reanuda_sin_repetir_lo_hecho(repo, tmp_path):
    salida = tmp_path / "s"
    primera = _correr(repo, salida, archivos=["test_uno.py"])
    assert primera["reanudados"] == 0
    segunda = _correr(repo, salida, archivos=["test_uno.py"])
    assert segunda["reanudados"] == 1 and segunda["manifiesto"]["faltan"] == 0


@pytest.mark.parametrize("que", ["candidato", "manifiesto", "entorno", "configuracion"])
def test_c2_no_se_reanuda_una_salida_de_otro_candidato_manifiesto_entorno_o_configuracion(repo, tmp_path, monkeypatch, que):
    salida = tmp_path / "s"
    _correr(repo, salida, archivos=["test_uno.py"])
    if que == "candidato":
        (repo / "test_uno.py").write_text(DOS["test_uno.py"] + "\n\ndef test_e():\n    assert True\n", encoding="utf-8")
        segunda = _correr(repo, salida, archivos=["test_uno.py"])
    elif que == "manifiesto":
        segunda = _correr(repo, salida, archivos=["test_dos.py"])
    elif que == "entorno":
        monkeypatch.setenv("MRS_UNA_VARIABLE_NUEVA", "1")
        segunda = _correr(repo, salida, archivos=["test_uno.py"])
    else:
        segunda = _correr(repo, salida, archivos=["test_uno.py"], timeout=999)
    assert segunda["ok"] is False
    assert segunda["problema"] == "LA_SALIDA_PERTENECE_A_OTRO_CANDIDATO_MANIFIESTO_ENTORNO_O_CONFIGURACION"


def test_c3_reiniciar_descarta_el_progreso_en_vez_de_mentir(repo, tmp_path):
    salida = tmp_path / "s"
    _correr(repo, salida, archivos=["test_uno.py"])
    (repo / "test_uno.py").write_text(DOS["test_uno.py"] + "\n\ndef test_e():\n    assert True\n", encoding="utf-8")
    tercera = _correr(repo, salida, archivos=["test_uno.py"], reiniciar=True)
    assert tercera["reanudados"] == 0 and tercera["cifras"]["pruebas"] == 3 and tercera["ok"] is True


# -- D. los procesos y los secretos ----------------------------------------------------------------------------------
def test_d1_un_archivo_que_expira_no_deja_huerfanos_ni_cuenta_como_verde(repo, tmp_path):
    (repo / "test_lento.py").write_text("import time\n\n\ndef test_eterno():\n    time.sleep(90)\n", encoding="utf-8")
    fila = V.ejecutar_archivo(repo, tmp_path / "s", repo / "test_lento.py", timeout=3)
    assert fila["salida"] not in (0, 5) and fila["pruebas"] == 0
    vivos = subprocess.run(["pgrep", "-f", "test_lento.py"], capture_output=True, text=True).stdout.split()
    assert vivos == [], f"quedaron procesos: {vivos}"


def test_d2_el_entorno_registra_los_nombres_de_las_variables_y_nunca_sus_valores(monkeypatch):
    monkeypatch.setenv("MRS_UN_SECRETO_DE_PRUEBA", "no-debe-aparecer")
    texto = json.dumps(V.entorno(), ensure_ascii=False)
    assert "MRS_UN_SECRETO_DE_PRUEBA" in texto and "no-debe-aparecer" not in texto


def test_d3_el_reparto_usa_el_tiempo_medido_y_no_el_tamano(tmp_path):
    archivos = [tmp_path / f"test_{i}.py" for i in range(4)]
    for i, ruta in enumerate(archivos):
        ruta.write_text("x" * (1000 * (i + 1)), encoding="utf-8")
    segundos = {"test_0.py": 160.0, "test_1.py": 1.0, "test_2.py": 1.0, "test_3.py": 1.0}
    plan = V.repartir(archivos, 2, segundos)
    grupos = [sorted(f.name for f in g) for g, _s in plan]
    assert ["test_0.py"] in grupos, grupos
    assert round(max(s for _g, s in plan) - min(s for _g, s in plan), 1) == 157.0


# -- E. fragmentos y conciliación final ----------------------------------------------------------------------------
def test_e1_los_fragmentos_cubren_el_conjunto_exactamente_una_vez(repo, tmp_path):
    informes = [_correr(repo, tmp_path / f"s{i}", fragmento=(i, 2)) for i in range(2)]
    archivos = [sorted(f["archivo"] for f in informe["por_archivo"]) for informe in informes]
    assert sorted(sum(archivos, [])) == ["test_dos.py", "test_uno.py"], archivos
    consolidado = V.consolidar([tmp_path / "s0", tmp_path / "s1"])
    assert consolidado["manifiesto"]["faltan"] == 0 and consolidado["manifiesto"]["duplicadas"] == 0
    assert consolidado["cifras"]["pruebas"] == 5 and consolidado["ok"] is True


def test_e2_un_fragmento_que_no_llego_deja_la_certificacion_roja(repo, tmp_path):
    """Lo que el ejecutor anterior disimulaba: faltan pruebas y el total, más chico, se declaraba válido."""
    _correr(repo, tmp_path / "s0", fragmento=(0, 2))
    consolidado = V.consolidar([tmp_path / "s0"])
    assert consolidado["ok"] is False and consolidado["manifiesto"]["faltan"] > 0


def test_e3_no_se_consolidan_fragmentos_de_candidatos_distintos(repo, tmp_path):
    _correr(repo, tmp_path / "s0", fragmento=(0, 2))
    (repo / "test_uno.py").write_text(DOS["test_uno.py"] + "\n\ndef test_e():\n    assert True\n", encoding="utf-8")
    _correr(repo, tmp_path / "s1", fragmento=(1, 2))
    consolidado = V.consolidar([tmp_path / "s0", tmp_path / "s1"])
    assert consolidado["ok"] is False
    assert consolidado["problema"] in ("LOS_FRAGMENTOS_NO_SON_DEL_MISMO_CANDIDATO_O_ENTORNO",
                                       "LOS_FRAGMENTOS_VIERON_MANIFIESTOS_DISTINTOS")


def test_e4_un_fragmento_sin_resultado_se_dice_en_vez_de_contarse_como_cero(repo, tmp_path):
    _correr(repo, tmp_path / "s0", fragmento=(0, 2))
    (tmp_path / "vacio").mkdir()
    consolidado = V.consolidar([tmp_path / "s0", tmp_path / "vacio"])
    assert consolidado["ok"] is False
    assert "UN_FRAGMENTO_NO_DEJO_RESUMEN" in consolidado["problemas"]
    assert consolidado["manifiesto"]["faltan"] > 0


# -- F. consolidar aunque un fragmento falle o expire --------------------------------------------------------------
def test_f1_un_fragmento_que_murio_a_medias_aporta_lo_que_alcanzo_a_dejar(repo, tmp_path):
    """Lo que pidió el encargo: consolidar aunque una partición falle, sin declararla exitosa."""
    _correr(repo, tmp_path / "s0", fragmento=(0, 2))
    roto = tmp_path / "s1"
    _correr(repo, roto, fragmento=(1, 2))
    (roto / "informe.json").unlink()       # como si el trabajo hubiera muerto antes de resumir
    (roto / "vistas.json").unlink()
    consolidado = V.consolidar([tmp_path / "s0", roto], esperados=2)
    assert consolidado["ok"] is False
    assert "UN_FRAGMENTO_NO_DEJO_RESUMEN" in consolidado["problemas"]
    # pero sus pruebas SÍ se cuentan, reconstruidas de los XML que dejó
    assert consolidado["manifiesto"]["faltan"] == 0 and consolidado["cifras"]["pruebas"] == 5


def test_f2_falta_un_fragmento_entero_y_se_dice(repo, tmp_path):
    _correr(repo, tmp_path / "s0", fragmento=(0, 2))
    consolidado = V.consolidar([tmp_path / "s0"], esperados=2)
    assert consolidado["ok"] is False and "FALTAN_FRAGMENTOS" in consolidado["problemas"]


def test_f3_un_fragmento_repartido_contra_otro_total_no_pasa(repo, tmp_path):
    _correr(repo, tmp_path / "s0", fragmento=(0, 2))
    _correr(repo, tmp_path / "s1", fragmento=(1, 3))
    consolidado = V.consolidar([tmp_path / "s0", tmp_path / "s1"], esperados=2)
    assert consolidado["ok"] is False and "UN_FRAGMENTO_SE_REPARTIO_CONTRA_OTRO_TOTAL" in consolidado["problemas"]


def test_f4_una_prueba_fallida_en_un_fragmento_no_se_consolida_como_verde(repo, tmp_path):
    (repo / "test_uno.py").write_text("def test_a():\n    assert False\n", encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "rojo"], cwd=repo, check=True)
    informes = [_correr(repo, tmp_path / f"s{i}", fragmento=(i, 2)) for i in range(2)]
    consolidado = V.consolidar([tmp_path / "s0", tmp_path / "s1"], esperados=2)
    assert consolidado["cifras"]["fallas"] == 1 and consolidado["ok"] is False
    assert consolidado["manifiesto"]["faltan"] == 0, "una prueba que falla se ejecutó: no falta"


def test_e5_una_corrida_no_ensucia_el_arbol_que_verifica(repo, tmp_path):
    """La base de tiempos va a la salida. En el repositorio sólo se escribe si se pide explícitamente."""
    antes = subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True).stdout
    informe = _correr(repo, tmp_path / "s")
    despues = subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True).stdout
    assert despues == antes, despues
    assert informe["candidato_inmutable"] is True
    assert json.loads((tmp_path / "s" / "tiempos_medidos.json").read_text())["segundos"].keys() >= {"test_uno.py"}


# -- G. la revisión de privacidad de los artefactos ----------------------------------------------------------------
R = _cargar.__globals__["importlib"].util  # noqa: F401  (se carga igual que el ejecutor, por ruta)


def _cargar_revisor():
    ruta = Path(__file__).resolve().parent / ".claude" / "skills" / "verificar-y-entregar" / "scripts" / "revisar_salida.py"
    spec = importlib.util.spec_from_file_location("revisar_salida_bajo_prueba", ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


RV = _cargar_revisor()

SIEMBRAS = {
    "clave privada PEM": "-----BEGIN RSA PRIVATE KEY-----\nMIIE...\n",
    "token de GitHub": "fallo al clonar con ghp_abcdefghijklmnopqrstuvwxyz0123456789\n",
    "clave de AWS": "env AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE\n",
    "clave de OpenAI": "openai key sk-abcdefghijklmnopqrstuvwxyz012345\n",
    "asignación de secreto con valor": 'config: {"password": "r3sidente-prueba"}\n',
    "variable del proyecto que puede llevar un secreto, con valor":
        "MRS_BATCH_STAFF_PASSWORD=algo-que-no-debe-estar\n",
    "dirección de correo": "autor: alguien@ejemplo.cl\n",
}


def test_g0_las_siembras_nombran_exactamente_las_reglas_del_revisor():
    """`TD-464` renombró una regla del revisor y esta tabla se quedó con el nombre viejo: la prueba pasó a medir una
    etiqueta que ya no existía y, al fallar, no decía que la regla siguiera funcionando. Esto lo ata: las claves de
    la tabla son **las reglas del revisor**, leídas de él, así que renombrar una vuelve a fallar aquí, donde se ve
    por qué, y no en siete pruebas parametrizadas a la vez.
    """
    reglas = {que for que, _patron in RV.PATRONES}
    assert reglas <= set(SIEMBRAS), {"regla del revisor sin sembrar": reglas - set(SIEMBRAS)}
    # Lo sembrado que NO viene de `PATRONES` va nombrado, para que la tabla no crezca con etiquetas inventadas: el
    # correo no es un patrón de secreto sino una comprobación aparte del propio revisor.
    assert set(SIEMBRAS) - reglas == {"dirección de correo"}, set(SIEMBRAS) - reglas


@pytest.mark.parametrize("etiqueta", sorted(SIEMBRAS))
def test_g1_el_revisor_encuentra_cada_cosa_que_dice_buscar(tmp_path, etiqueta):
    (tmp_path / "particion-0.log").write_text(SIEMBRAS[etiqueta], encoding="utf-8")
    hallazgos = RV.revisar(tmp_path)
    assert etiqueta in {que for _donde, que, _muestra in hallazgos}, hallazgos
    assert RV.main([str(tmp_path)]) == 1


def test_g2_lo_que_el_ejecutor_deja_a_proposito_no_es_un_hallazgo(tmp_path):
    """La cabecera guarda NOMBRES de variables, y el repositorio publica un correo de atribución."""
    (tmp_path / "cabecera.json").write_text(json.dumps(
        {"entorno": {"variables": ["MRS_BATCH_STAFF_PASSWORD", "MRS_BATCH_STAFF_USER"]},
         "candidato": {"rama": "clinical-encounter-v0.13"}}, ensure_ascii=False), encoding="utf-8")
    (tmp_path / "particion-0.log").write_text(
        "Co-Authored-By: Claude <noreply@anthropic.com>\ntest_password_is_never_logged PASSED\n", encoding="utf-8")
    assert RV.revisar(tmp_path) == []
    assert RV.main([str(tmp_path)]) == 0


def test_g3_una_corrida_real_pasa_la_revision(repo, tmp_path):
    _correr(repo, tmp_path / "s")
    assert RV.revisar(tmp_path / "s") == []


def test_f5_los_argumentos_extra_de_pytest_son_parte_de_la_configuracion(repo, tmp_path):
    """La vista previa de certificación se enciende con un plugin: una salida con otros extras no se reanuda."""
    primera = _correr(repo, tmp_path / "s", extra=("-p", "no:randomly"))
    assert primera["cabecera"]["configuracion"]["pytest_extra"] == ["-p", "no:randomly"]
    assert primera["ok"] is True
    segunda = _correr(repo, tmp_path / "s", extra=())
    assert segunda["ok"] is False
    assert segunda["problema"] == "LA_SALIDA_PERTENECE_A_OTRO_CANDIDATO_MANIFIESTO_ENTORNO_O_CONFIGURACION"

# -- E. los binarios de PostgreSQL se BUSCAN, no se fijan a una versión (TD-197) -------------------------------------
def test_e1_los_binarios_de_postgres_se_resuelven_y_no_se_fijan_a_una_version(tmp_path, monkeypatch):
    """El defecto del ejecutor que omitía por configuración en CI: la ruta estaba escrita con la versión 16.

    Este contenedor tiene la 16 y el ejecutor de GitHub trae otra, así que allí `initdb` no existía y las pruebas
    que piden PostgreSQL se omitían POR CONFIGURACIÓN — por una ruta, no por el código.
    """
    # 1. lo que diga el entorno manda, aunque no exista: así una máquina rara se puede apuntar a mano
    monkeypatch.setenv("MRS_PG_BIN", str(tmp_path / "inventada"))
    assert V._pg_bin() == tmp_path / "inventada"
    monkeypatch.delenv("MRS_PG_BIN")
    # 2. sin entorno, se elige la versión MÁS ALTA que tenga `initdb`, no una escrita
    raiz = tmp_path / "usr-lib-postgresql"
    for version in ("9", "14", "17"):
        (raiz / version / "bin").mkdir(parents=True)
        (raiz / version / "bin" / "initdb").write_text("#!/bin/sh\n", encoding="utf-8")
    monkeypatch.setattr(V, "Path", V.Path)
    import pathlib
    real_glob = pathlib.Path.glob

    def glob_falso(self, patron):
        if str(self) == "/usr/lib/postgresql":
            return iter(sorted(raiz.glob(patron)))
        return real_glob(self, patron)

    monkeypatch.setattr(pathlib.Path, "glob", glob_falso)
    assert V._pg_bin() == raiz / "17" / "bin", "la versión más alta con initdb"
    # 3. y una versión sin `initdb` no se elige aunque sea la más alta
    (raiz / "18" / "bin").mkdir(parents=True)
    assert V._pg_bin() == raiz / "17" / "bin", "una versión sin initdb no cuenta"


def test_e2_sin_binarios_el_motivo_sigue_siendo_una_ruta_que_mirar(tmp_path, monkeypatch):
    """Si de verdad no hay PostgreSQL, el ejecutor lo dice con `SIN_BINARIOS` y una ruta, no con un fallo opaco:
    la omisión por configuración sigue haciendo que la corrida no sea satisfactoria, que es lo correcto."""
    monkeypatch.setenv("MRS_PG_BIN", str(tmp_path / "no-hay"))
    archivo = tmp_path / "test_pide_postgres.py"
    archivo.write_text("import os\nMRS_TEST_POSTGRES_URL = os.environ.get('MRS_TEST_POSTGRES_URL')\n", encoding="utf-8")
    monkeypatch.setattr(V, "PG_BIN", V.Path(str(tmp_path / "no-hay")))
    parar, urls, estado = V.postgres_desechable([archivo], tmp_path / 'pg')
    parar()
    assert estado["estado"] == "SIN_BINARIOS" and estado["pedido_por"] == ["test_pide_postgres.py"]
    assert "no-hay" in estado["ruta"] and urls == {}


def test_e3_un_archivo_que_no_lo_pide_no_levanta_nada(tmp_path):
    archivo = tmp_path / "test_no_pide.py"
    archivo.write_text("def test_x():\n    assert True\n", encoding="utf-8")
    parar, urls, estado = V.postgres_desechable([archivo], tmp_path / 'pg')
    parar()
    assert estado == {"pedido_por": [], "estado": "NO_HACE_FALTA"} and urls == {}


# -- H. PostgreSQL lo deciden los archivos, no el nivel (TD-201) ---------------------------------------------------
# Antes decía `if nivel == "nivel3"`: en cualquier otro nivel el estado salía `NO_APLICA` aunque los archivos
# pedidos fueran justamente los de PostgreSQL, y sus pruebas se omitían POR CONFIGURACIÓN con los binarios
# instalados. Medido el 2026-12-21 sobre los dos archivos reales: 15 omisiones antes, 15 pruebas ejecutadas después.
@pytest.fixture()
def repo_con_postgres(repo: Path, monkeypatch) -> Path:
    # Se SALTA con el mismo motivo que usan las pruebas reales del repositorio, en vez de fallar: lo que se mide
    # con ella es la OMISIÓN POR CONFIGURACIÓN, y una prueba que falla no es una omisión. La primera versión de
    # esta fixture afirmaba sobre la variable y por eso `test_j1` medía cero omisiones y una falla.
    # Y sin heredar la URL de la corrida de FUERA: cuando el ejecutor de arriba levanta su propio cluster, exporta
    # `MRS_TEST_POSTGRES_URL` al proceso, el pytest de dentro la hereda y la prueba sintetica deja de saltarse. Asi
    # `test_j1` medía cero omisiones en una corrida con cluster y una omisión en una sin él: lo que se mide aquí es
    # lo que hace el EJECUTOR, no cómo se invocó la corrida de fuera.
    monkeypatch.delenv("MRS_TEST_POSTGRES_URL", raising=False)
    (repo / "test_pide_postgres.py").write_text(
        "import os\n\nimport pytest\n\n\ndef test_necesita():\n"
        "    if not os.environ.get('MRS_TEST_POSTGRES_URL'):\n"
        "        pytest.skip('MRS_TEST_POSTGRES_URL is not set')\n"
        "    assert os.environ['MRS_TEST_POSTGRES_URL'].startswith('postgresql://')\n", encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "pg"], cwd=repo, check=True)
    return repo


@pytest.mark.parametrize("nivel", ["nivel1", "nivel2", "nivel3"])
def test_h1_cualquier_nivel_consulta_a_postgres_cuando_un_archivo_lo_pide(repo_con_postgres, tmp_path, monkeypatch,
                                                                         nivel):
    """En los TRES niveles el ejecutor consulta al ayudante en vez de resolver `NO_APLICA` por el nivel.

    El espía devuelve un estado centinela, así que la aserción no puede pasar por un atajo: si el ejecutor
    cortocircuitara por nivel, el informe traería `NO_APLICA` y no el centinela.
    """
    visto = {}

    def espia(archivos, salida):
        visto["archivos"] = sorted(a.name for a in archivos)
        visto["salida"] = str(salida)      # desde `TD-278` el cluster es de la corrida, no global
        return (lambda: None), {}, {"estado": "ESPIADO", "pedido_por": visto["archivos"]}

    monkeypatch.setattr(V, "postgres_desechable", espia)
    informe = _correr(repo_con_postgres, tmp_path / "s", nivel=nivel)
    assert informe["postgres"]["estado"] == "ESPIADO", informe["postgres"]
    assert "test_pide_postgres.py" in visto["archivos"]


@pytest.mark.parametrize("nivel", ["nivel1", "nivel2", "nivel3"])
def test_h2_sin_archivos_que_lo_pidan_no_se_levanta_nada_en_ningun_nivel(repo, tmp_path, nivel):
    """Control negativo con el ayudante REAL: decidir por archivo no significa levantar un servidor de más."""
    informe = _correr(repo, tmp_path / "s", nivel=nivel)
    assert informe["postgres"] == {"pedido_por": [], "estado": "NO_HACE_FALTA"}, informe["postgres"]
    assert informe["cifras"]["omitidas_por_configuracion"] == 0


def test_h3_el_ayudante_real_nombra_a_quien_lo_pide_y_solo_a_quien_lo_pide(repo_con_postgres, tmp_path):
    """Y la pertenencia la decide el texto del archivo, no una lista escrita a mano."""
    todos = sorted(repo_con_postgres.glob("test_*.py"))
    parar, urls, estado = V.postgres_desechable([a for a in todos if a.name != "test_pide_postgres.py"], tmp_path / 'pg')
    parar()
    assert estado == {"pedido_por": [], "estado": "NO_HACE_FALTA"} and urls == {}


# -- I. una regresión real, un tiempo de espera y un defecto del ejecutor son TRES cosas (TD-202) -------------------
# El 2026-12-21 los tres caían en la misma lista, `archivos_sin_terminar`, cuyo nombre dice «no terminó» y cuya
# definición es «salida != 0 y != 5». Eso llevó a clasificar fallas reales como artefactos del tiempo de espera.
# `clasificacion_de_salida` las separa por el código con que salió pytest, que ya lo decía.
def _commit(repo: Path, mensaje: str) -> None:
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", mensaje], cwd=repo, check=True)


def test_i1_una_prueba_que_falla_se_clasifica_como_fallas_y_no_como_no_termino(repo, tmp_path):
    (repo / "test_uno.py").write_text("def test_a():\n    assert False\n", encoding="utf-8")
    _commit(repo, "rojo")
    informe = _correr(repo, tmp_path / "s")
    clase = informe["clasificacion_de_salida"]
    assert clase["hubo_fallas"] == ["test_uno.py"], clase
    assert "expiro_el_tiempo_de_espera" not in clase, "una falla real no es un tiempo de espera"
    # Y el campo viejo sigue mezclándolas, que es justo por lo que hacía falta el nuevo.
    assert informe["archivos_sin_terminar"] == ["test_uno.py"]


def test_i2_un_archivo_que_expira_se_clasifica_como_tiempo_de_espera_y_no_como_fallas(repo, tmp_path):
    (repo / "test_lento.py").write_text("import time\n\n\ndef test_eterno():\n    time.sleep(90)\n", encoding="utf-8")
    _commit(repo, "lento")
    informe = _correr(repo, tmp_path / "s", timeout=3)
    clase = informe["clasificacion_de_salida"]
    assert clase.get("expiro_el_tiempo_de_espera") == ["test_lento.py"], clase
    assert "test_lento.py" not in clase.get("hubo_fallas", []), "un tiempo de espera no es una falla real"


def test_i3_un_archivo_sin_pruebas_no_es_ni_lo_uno_ni_lo_otro(repo, tmp_path):
    (repo / "test_uno.py").write_text("# sin ninguna prueba\n", encoding="utf-8")
    _commit(repo, "vacio")
    informe = _correr(repo, tmp_path / "s")
    clase = informe["clasificacion_de_salida"]
    assert clase.get("ninguna_prueba_recogida") == ["test_uno.py"], clase
    for otra in ("hubo_fallas", "expiro_el_tiempo_de_espera"):
        assert "test_uno.py" not in clase.get(otra, [])


def test_i4_las_tres_clases_conviven_en_una_sola_corrida_sin_mezclarse(repo, tmp_path):
    """La prueba que importa: las tres a la vez. Es el caso que el informe de certificación no sabía contar."""
    (repo / "test_uno.py").write_text("def test_a():\n    assert False\n", encoding="utf-8")
    (repo / "test_dos.py").write_text("def test_b():\n    assert True\n", encoding="utf-8")
    (repo / "test_lento.py").write_text("import time\n\n\ndef test_eterno():\n    time.sleep(90)\n", encoding="utf-8")
    (repo / "test_vacio.py").write_text("# sin ninguna prueba\n", encoding="utf-8")
    _commit(repo, "las cuatro")
    informe = _correr(repo, tmp_path / "s", timeout=5, particiones=4)
    clase = informe["clasificacion_de_salida"]
    assert clase.get("hubo_fallas") == ["test_uno.py"], clase
    assert clase.get("expiro_el_tiempo_de_espera") == ["test_lento.py"], clase
    assert clase.get("ninguna_prueba_recogida") == ["test_vacio.py"], clase
    assert clase.get("verde") == ["test_dos.py"], clase
    # Y el campo viejo mete a tres de los cuatro en el mismo saco, sin decir cuál es cuál.
    assert sorted(informe["archivos_sin_terminar"]) == ["test_lento.py", "test_uno.py"]


# -- J. preparar PostgreSQL puede fallar, y entonces falla CERRADO (TD-270) ------------------------------------
# La reparación de TD-201 hizo que el cluster se levantara en cualquier nivel. En GitHub Actions el usuario no es
# root, `shutil.chown` lanza `PermissionError` y TRES fragmentos de diez murieron sin escribir ni una cifra. El
# ejecutor no puede morir por esto: la omisión por configuración ya impide el verde por sí sola.
def test_j1_un_fallo_al_preparar_el_cluster_no_mata_al_ejecutor(repo_con_postgres, tmp_path, monkeypatch):
    def negar(*_a, **_k):
        raise PermissionError(1, "Operation not permitted")

    # Desde `TD-274` el `chown` sólo se llama si la corrida es root, así que en una máquina que no lo es la
    # inyección no tocaba nada y el cluster se levantaba: medido en GitHub Actions el 2026-12-22. Se fuerza la rama
    # de root para que lo que se mide —que un fallo de preparación no mata al ejecutor— sea igual en cualquier
    # entorno.
    monkeypatch.setattr(V, "_como_root", lambda: True)
    monkeypatch.setattr(V.shutil, "chown", negar)
    informe = _correr(repo_con_postgres, tmp_path / "s", nivel="nivel3")
    assert informe["postgres"]["estado"] == "NO_SE_PUDO_PREPARAR", informe["postgres"]
    assert "PermissionError" in informe["postgres"]["detalle"]
    # Y la garantía sigue entera: la prueba que lo pide se omite por configuración y la corrida no es satisfactoria.
    assert informe["cifras"]["omitidas_por_configuracion"] >= 1
    assert informe["omisiones_por_configuracion"]["cuantas"] >= 1
    assert informe["ok"] is False


def test_j2_el_informe_se_escribe_igual_cuando_el_cluster_no_se_pudo_preparar(repo_con_postgres, tmp_path,
                                                                              monkeypatch):
    """Lo que de verdad se perdió en CI: el informe. Sin él no hay cifras, ni manifiesto, ni clasificación."""
    monkeypatch.setattr(V, "_como_root", lambda: True)   # para que la inyección llegue al `chown`, como en `test_j1`
    monkeypatch.setattr(V.shutil, "chown", lambda *_a, **_k: (_ for _ in ()).throw(PermissionError(1, "nope")))
    salida = tmp_path / "s"
    informe = _correr(repo_con_postgres, salida, nivel="nivel3")
    assert (salida / "informe.json").exists()
    assert json.loads((salida / "informe.json").read_text(encoding="utf-8"))["manifiesto"]["faltan"] == 0
    assert informe["clasificacion_de_salida"], "la clasificación por código de salida tiene que estar"


def test_j3_el_control_negativo_sin_mutacion_sigue_levantando_el_cluster(repo_con_postgres, tmp_path):
    """Para que la de arriba no pase por estar rota: sin la mutación, el cluster se levanta de verdad."""
    informe = _correr(repo_con_postgres, tmp_path / "s", nivel="nivel3")
    assert informe["postgres"]["estado"] == "LEVANTADO", informe["postgres"]
    assert informe["cifras"]["omitidas_por_configuracion"] == 0


# -- K. la vista previa de certificación se pide DOS veces, o no se pide -------------------------------------------
# Medido el 2026-12-22 sobre la integración de las cuatro líneas del mandato: con `MRS_CORE_CERTIFICATION_PREVIEW`
# puesta y sin `-p test_core_certification_preview`, el portón de linaje rechaza el candidato y
# `test_runtime_authority_surface.py` da 33 fallas de 40 que con el plugin cargado aprueba enteras. El ejecutor
# conocía el nombre de la variable (está en `OMISION_POR_CONFIGURACION`) y entregaba esas cifras sin avisar.
def _plugin_de_mentira(repo: Path) -> None:
    """Un plugin con el nombre real y sin conducta: lo que se mide aquí es la compuerta, no la vista previa."""
    (repo / "test_core_certification_preview.py").write_text(
        "# plugin de pruebas: existe para que `-p` lo encuentre. No cambia ningún estado de linaje.\n",
        encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "plugin"], cwd=repo,
                   check=True)


def test_k1_la_variable_sola_no_corre_nada_y_dice_que_falta_el_plugin(repo, tmp_path, monkeypatch):
    monkeypatch.setenv("MRS_CORE_CERTIFICATION_PREVIEW", "PHASE2_AMENDMENT_5")
    informe = _correr(repo, tmp_path / "s")
    assert informe["ok"] is False
    assert informe["problema"] == "LA_VISTA_PREVIA_ESTA_PEDIDA_POR_VARIABLE_Y_EL_PLUGIN_NO_SE_CARGA"
    assert informe["detalle"]["MRS_CORE_CERTIFICATION_PREVIEW"] == "PHASE2_AMENDMENT_5"
    assert "cifras" not in informe, "no entrega cifras: no corrió nada"
    assert not (tmp_path / "s" / "xml").exists(), "ni un solo XML: falla antes de ejecutar"


def test_k2_control_con_el_plugin_cargado_la_corrida_sigue_su_curso(repo, tmp_path, monkeypatch):
    """Control positivo: sin él, `test_k1` pasaría con una compuerta que bloquea siempre."""
    _plugin_de_mentira(repo)
    monkeypatch.setenv("MRS_CORE_CERTIFICATION_PREVIEW", "PHASE2_AMENDMENT_5")
    informe = _correr(repo, tmp_path / "s", extra=("-p", "test_core_certification_preview"))
    assert informe.get("problema") != "LA_VISTA_PREVIA_ESTA_PEDIDA_POR_VARIABLE_Y_EL_PLUGIN_NO_SE_CARGA"
    assert "cifras" in informe and informe["cifras"]["pruebas"] >= 5


def test_k3_control_sin_la_variable_no_se_exige_el_plugin(repo, tmp_path, monkeypatch):
    """Control negativo: la compuerta no se dispara cuando nadie pidió la vista previa."""
    monkeypatch.delenv("MRS_CORE_CERTIFICATION_PREVIEW", raising=False)
    informe = _correr(repo, tmp_path / "s")
    assert informe.get("problema") != "LA_VISTA_PREVIA_ESTA_PEDIDA_POR_VARIABLE_Y_EL_PLUGIN_NO_SE_CARGA"
    assert informe["cifras"]["pruebas"] == 5


def test_k4_una_variable_en_blanco_no_es_una_vista_previa_pedida(repo, tmp_path, monkeypatch):
    """La compuerta mira el valor con los espacios quitados, igual que el propio plugin."""
    monkeypatch.setenv("MRS_CORE_CERTIFICATION_PREVIEW", "   ")
    informe = _correr(repo, tmp_path / "s")
    assert informe.get("problema") != "LA_VISTA_PREVIA_ESTA_PEDIDA_POR_VARIABLE_Y_EL_PLUGIN_NO_SE_CARGA"
    assert informe["cifras"]["pruebas"] == 5


# -- L. el cluster desechable no exige ser root --------------------------------------------------------------------
# Medido el 2026-12-22 en GitHub Actions (`TD-274`): allí la corrida no es root, `shutil.chown(..., "postgres")`
# lanzaba `PermissionError` y los cinco archivos de PostgreSQL se omitían POR CONFIGURACIÓN en todos los fragmentos.
# La condición «pruebas obligatorias de PostgreSQL» de la compuerta de la integral no podía cumplirse NUNCA fuera de
# este contenedor, que es exactamente lo contrario de lo que el encargo exige de esas pruebas.
def test_l1_sin_root_no_se_baja_a_postgres_ni_se_cambia_el_dueno(repo_con_postgres, tmp_path, monkeypatch):
    """La rama de no-root: ni `su`, ni `chown`. Se mide la forma de la orden, que es lo que cambia."""
    monkeypatch.setattr(V, "_como_root", lambda: False)
    ordenes = []
    real = V.subprocess.run

    def espiar(cmd, *a, **k):
        if isinstance(cmd, list):
            ordenes.append(list(cmd))
        return real(cmd, *a, **k)

    monkeypatch.setattr(V.subprocess, "run", espiar)

    def no_deberia(*_a, **_k):
        raise AssertionError("sin root no se puede cambiar el dueño, y no se debe intentar")

    monkeypatch.setattr(V.shutil, "chown", no_deberia)
    informe = _correr(repo_con_postgres, tmp_path / "s", nivel="nivel3")
    del informe
    del_cluster = [c for c in ordenes if c and c[0] in ("su", "/bin/bash")]
    assert del_cluster, "ninguna orden del cluster: la sonda no midió nada"
    assert not [c for c in del_cluster if c[0] == "su"], \
        f"sin root no se baja a `postgres`: {[c[:3] for c in del_cluster if c[0] == 'su']}"


def test_l2_control_como_root_si_se_baja_a_postgres(repo_con_postgres, tmp_path, monkeypatch):
    """Control positivo: con root, la conducta de este contenedor no cambia —PostgreSQL se niega a correr como root—."""
    de_verdad_root = V._como_root()
    monkeypatch.setattr(V, "_como_root", lambda: True)
    ordenes = []
    real = V.subprocess.run

    def espiar(cmd, *a, **k):
        if isinstance(cmd, list):
            ordenes.append(list(cmd))
        return real(cmd, *a, **k)

    monkeypatch.setattr(V.subprocess, "run", espiar)
    informe = _correr(repo_con_postgres, tmp_path / "s", nivel="nivel3")
    # Lo que este control mide es la FORMA de la orden, que es lo que cambia con la rama: con root se baja a
    # `postgres`. Que el cluster además se levante sólo se puede exigir donde la corrida es root de verdad; forzar
    # la rama en una máquina que no lo es hace que `su` falle, y eso no es un defecto del ejecutor.
    assert [c for c in ordenes if c and c[0] == "su"], "con root hay que bajar a `postgres`"
    if de_verdad_root:
        assert informe["postgres"]["estado"] == "LEVANTADO", informe["postgres"]


def test_l3_como_root_lo_decide_el_euid_y_no_una_constante():
    """Que sea una función es lo que permite medir las dos ramas; y lo que decide es el euid, no una variable."""
    import inspect
    fuente = inspect.getsource(V._como_root)
    assert "geteuid" in fuente
    assert "environ" not in fuente, "no lo decide ninguna variable de entorno"


def test_l4_el_informe_dice_con_que_version_de_postgresql_se_levanto(repo_con_postgres, tmp_path):
    """Decía `LEVANTADO`, el puerto y cuántas bases, pero no con QUÉ. El 2026-12-22 una prueba de PostgreSQL pasó
    aquí y falló en GitHub Actions, y el informe de allá no permitía ni preguntar si la versión era el eje."""
    informe = _correr(repo_con_postgres, tmp_path / "s", nivel="nivel3")
    pg = informe["postgres"]
    assert pg["estado"] == "LEVANTADO", pg
    assert "PostgreSQL" in pg["version"], pg["version"]
    assert pg["binarios"].endswith("bin"), pg["binarios"]


# -- M. dos ejecutores a la vez no se destruyen el cluster (TD-278) ------------------------------------------------
# El defecto que esta serie cierra, reproducido el 2026-12-22: el directorio y el puerto del cluster eran constantes
# del módulo, y este mismo archivo corre el ejecutor DENTRO del ejecutor. La preparación del de dentro empieza por
# `parar()`, que hace `pg_ctl stop` y `rmtree` sobre esa ruta fija, así que **destruía el cluster del de fuera**
# mientras los demás archivos de la misma corrida lo usaban: `FATAL: database "mrs_test_phase0_submission_guard_
# on_postgres" does not exist` a mitad de corrida. Era la causa de `TD-277`, que parecía de la aplicación.
def _conecta(url: str) -> bool:
    import psycopg
    try:
        with psycopg.connect(url, connect_timeout=5) as conexion:
            conexion.execute("SELECT 1")
        return True
    except Exception:
        return False


def _pide_postgres(directorio: Path, nombre: str) -> Path:
    archivo = directorio / nombre
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text("import os\nMRS_TEST_POSTGRES_URL = os.environ.get('MRS_TEST_POSTGRES_URL')\n",
                       encoding="utf-8")
    return archivo


def test_m1_dos_corridas_tienen_cada_una_su_cluster_y_la_de_dentro_no_mata_a_la_de_fuera(tmp_path):
    """La de fuera levanta el suyo, la de dentro levanta el suyo y lo para: la base de la de fuera SIGUE ahí."""
    fuera = V.postgres_desechable([_pide_postgres(tmp_path / "a", "test_pide_postgres.py")], tmp_path / "salida-a")
    parar_fuera, urls_fuera, estado_fuera = fuera
    try:
        assert estado_fuera["estado"] == "LEVANTADO", estado_fuera
        url = urls_fuera["test_pide_postgres.py"]
        assert _conecta(url), "la base de la corrida de fuera tiene que existir antes de nada"

        dentro = V.postgres_desechable([_pide_postgres(tmp_path / "b", "test_pide_postgres.py")], tmp_path / "salida-b")
        parar_dentro, urls_dentro, estado_dentro = dentro
        assert estado_dentro["estado"] == "LEVANTADO", estado_dentro
        assert estado_dentro["cluster"] != estado_fuera["cluster"], (estado_fuera["cluster"], estado_dentro["cluster"])
        assert estado_dentro["puerto"] != estado_fuera["puerto"], (estado_fuera["puerto"], estado_dentro["puerto"])
        parar_dentro()
        assert not _conecta(urls_dentro["test_pide_postgres.py"]), "la de dentro tiene que haberse parado de verdad"

        assert _conecta(url), (
            "la corrida de dentro destruyó el cluster de la de fuera: es el defecto de `TD-278` y la causa de "
            f"`TD-277`. fuera={estado_fuera} dentro={estado_dentro}")
    finally:
        parar_fuera()


def test_m2_control_con_el_mismo_directorio_forzado_la_colision_reaparece(tmp_path, monkeypatch):
    """Control: si las dos corridas comparten directorio y puerto —como antes—, la de dentro se lleva a la de fuera
    por delante. Sin este control, `test_m1` podría pasar por no medir nada."""
    monkeypatch.setenv("MRS_PG_HOME", str(Path("/var/tmp") / f"mrs-pg-control-{os.getpid()}"))
    monkeypatch.setenv("MRS_PG_PORT", "55999")
    fuera = V.postgres_desechable([_pide_postgres(tmp_path / "a", "test_pide_postgres.py")], tmp_path / "salida-a")
    parar_fuera, urls_fuera, estado_fuera = fuera
    try:
        assert estado_fuera["estado"] == "LEVANTADO", estado_fuera
        url = urls_fuera["test_pide_postgres.py"]
        assert _conecta(url)
        dentro = V.postgres_desechable([_pide_postgres(tmp_path / "b", "test_pide_postgres.py")], tmp_path / "salida-b")
        parar_dentro, _urls, estado_dentro = dentro
        assert estado_dentro["cluster"] == estado_fuera["cluster"], "el control exige que compartan directorio"
        parar_dentro()
        assert not _conecta(url), "con el directorio compartido, la base de la de fuera TIENE que haber desaparecido"
    finally:
        parar_fuera()


def test_m3_el_directorio_y_el_puerto_se_derivan_de_la_salida_y_son_estables(tmp_path):
    """Dos corridas distintas, dos clusters; la misma corrida, el mismo cluster. Y el socket cabe en 107 caracteres,
    que es el límite de un socket de dominio unix: por eso el cluster NO vive dentro del directorio de salida."""
    a, b = tmp_path / "salida-a", tmp_path / "salida-b"
    assert V.pg_home(a) != V.pg_home(b) and V.pg_port(a) != V.pg_port(b)
    assert V.pg_home(a) == V.pg_home(a) and V.pg_port(a) == V.pg_port(a)
    assert len(str(V.pg_home(a) / "sock")) < 100, str(V.pg_home(a) / "sock")
    assert not str(V.pg_home(a)).startswith(str(a)), "el cluster no vive dentro de la salida, a propósito"


# -- N. el fichero de dependencias fijadas, que la certificación de referencia instala ------------------------------
#
# `requirements-lock.txt` se congeló en el entorno de referencia para que dos corridas de la misma certificación
# instalen lo mismo. Congelarlo no es gratis: el entorno tenía DOS directorios `dist-info` de pillow —12.3.0 y
# 13.0.0, resto de una actualización— y el congelado listó los dos, así que pip se negó a resolver y la corrida
# 51040053782 murió con «Cannot install pillow==12.3.0 and pillow==13.0.0». La compuerta de huella ya había dicho
# `es_la_referencia: true`: el entorno estaba bien y el fichero no.
RUTA_LOCK = Path(__file__).resolve().parent / "requirements-lock.txt"


def _fijadas() -> dict:
    """Nombre normalizado -> lista de versiones pedidas. La lista, no la versión, para poder ver un duplicado."""
    pedidas: dict = {}
    for linea in RUTA_LOCK.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "==" not in linea:
            continue
        nombre, version = linea.split("==", 1)
        pedidas.setdefault(nombre.strip().lower().replace("_", "-"), []).append(version.strip())
    return pedidas


def test_n1_ningun_paquete_aparece_dos_veces():
    """Lo que rompió la corrida: dos versiones del mismo paquete son irresolubles, y pip no elige."""
    repetidos = {nombre: versiones for nombre, versiones in _fijadas().items() if len(versiones) > 1}
    assert repetidos == {}, repetidos


def test_n2_toda_linea_esta_fijada_con_una_version_exacta():
    """Un rango en este fichero lo convertiría en `requirements-dev.txt` con otro nombre."""
    sueltas = []
    for linea in RUTA_LOCK.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        if "==" not in linea or any(op in linea for op in (">=", "<=", "~=", ">", "<", "!=", ",")):
            sueltas.append(linea)
    assert sueltas == [], sueltas


def test_n3_el_fichero_no_esta_vacio_ni_es_un_resto():
    """Control: `test_n1` y `test_n2` pasarían con un fichero vacío."""
    fijadas = _fijadas()
    assert len(fijadas) > 40, len(fijadas)
    for imprescindible in ("streamlit", "pytest", "pillow", "pandas"):
        assert imprescindible in fijadas, imprescindible


@pytest.mark.skipif(os.environ.get("MRS_NUMERIC_REFERENCE_ENVIRONMENT") == "no",
                    reason="sólo tiene sentido donde el fichero se congeló")
def test_n4_cada_version_fijada_es_la_que_este_interprete_declara():
    """Sólo donde el fichero se congeló: si una versión fijada no es la que el intérprete resuelve, el congelado
    leyó un `dist-info` que no es el que se importa, que es exactamente el defecto de pillow.

    SE QUEDA ROJA FUERA DEL ENTORNO DE REFERENCIA, y eso NO se arregla aquí (2026-12-31, `TD-915`). Medido en este
    contenedor: 19 paquetes declaran una versión más nueva que la fijada --altair 6.4.0 por 6.3.0, markdown-it-py
    4.4.0 por 4.3.0, cryptography, y así--. `requirements-lock.txt` dice de sí mismo que se generó DESDE el entorno de
    referencia (Ubuntu 24.04.5, glibc 2.39, CPython 3.11.18) y que existe para que dos corridas de la misma
    certificación instalen lo mismo; este contenedor no es ese entorno. Volver a congelarlo con los números de
    cualquier máquina cambiaría lo que instala toda certificación exacta, así que es una decisión sobre el entorno de
    referencia y sus dependencias, no una reparación de una prueba: se mide, se dice y se deja.
    """
    import importlib.metadata as md
    desajustes = []
    for nombre, versiones in sorted(_fijadas().items()):
        try:
            instalada = md.version(nombre)
        except md.PackageNotFoundError:
            continue   # en otra máquina puede no estar, y eso no es un desajuste del fichero
        if instalada not in versiones:
            desajustes.append({"paquete": nombre, "fijada": versiones, "declara": instalada})
    assert desajustes == [], desajustes


# -- O. el barrido de censos: QUÉ corre, derivado del propio código -------------------------------------------------
# TD-461: cinco rondas de certificación integral de la Enmienda 5 se gastaron una por una en inventarios del árbol
# -- cuántos módulos hay, cuáles nombran qué, quién construye qué -- que cada capa de código nuevo mueve. El nivel 3
# los encuentra tarde y caro (una hora y media de CI por ronda). Este nivel los corre antes, y la lista de QUÉ correr
# se deriva del texto de las propias pruebas para que un censo nuevo entre solo.
def _repo_con_censo(raiz: Path) -> Path:
    (raiz / "test_censa.py").write_text(
        "from pathlib import Path\n\n\ndef test_cuantos():\n"
        "    assert len(list(Path('.').rglob(\"*.py\"))) >= 1\n", encoding="utf-8")
    (raiz / "test_no_censa.py").write_text("def test_nada():\n    assert True\n", encoding="utf-8")
    return raiz


def test_o1_la_lista_se_deriva_del_codigo_y_no_de_una_lista_a_mano(repo):
    """Un archivo que recorre el árbol entra; uno que no, no. Nadie lo declara: se lee del propio texto."""
    _repo_con_censo(repo)
    derivada = V.archivos_de_censo(repo)
    assert "test_censa.py" in derivada
    assert "test_no_censa.py" not in derivada
    assert "test_uno.py" not in derivada and "test_dos.py" not in derivada


def test_o2_el_nivel_censos_corre_solo_esos_archivos_y_concilia(repo, tmp_path, capsys):
    """El nivel elige QUÉ, no cómo: corre como un nivel 1 y sobre esos archivos, no sobre el repositorio."""
    _repo_con_censo(repo)
    salida = tmp_path / "censos"
    codigo = V.main(["censos", "--repo", str(repo), "--salida", str(salida)])
    impreso = capsys.readouterr().out.split("\n\nsalida:")[0]
    informe = json.loads(impreso[impreso.index("{"):])  # el nivel imprime antes su línea de tiempo de espera
    plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
    corridos = sorted(a for parte in plan["particiones"] for a in parte["archivos"])
    assert codigo == 0
    assert informe["nivel"] == "nivel1"
    assert corridos == ["test_censa.py"], corridos
    assert informe["manifiesto"]["faltan"] == 0 and informe["manifiesto"]["inesperadas"] == 0


def test_o3_sin_ningun_censo_lo_dice_en_vez_de_correr_el_repositorio_entero(repo, tmp_path):
    """La falla que importa: una lista derivada vacía NO puede degradar a «corre todo»."""
    assert V.archivos_de_censo(repo) == []
    codigo = V.main(["censos", "--repo", str(repo), "--salida", str(tmp_path / "vacio")])
    assert codigo == 1, "una lista derivada vacía no puede salir con éxito ni degradar a «corre todo»"
    assert not (tmp_path / "vacio").exists()


def test_o5_un_nivel1_sin_archivos_tampoco_sale_con_exito(repo, tmp_path):
    """`TD-461`, defecto PREVIO que este nivel destapó: los tres avisos del ejecutor estaban escritos como
    `int(bool(print(...)))`, que vale 0 siempre. Un nivel 1 sin archivos decía qué faltaba y salía con éxito."""
    assert V.main(["nivel1", "--repo", str(repo), "--salida", str(tmp_path / "n1")]) == 1
    assert V.main(["nivel3", "--repo", str(repo), "--salida", str(tmp_path / "n3"), "--fragmento", "9/4"]) == 1


def test_o4_los_censos_del_repositorio_real_son_los_que_el_dia_midio():
    """Sobre el repositorio de verdad, no sobre un árbol sintético: la lista no está vacía ni es el repositorio
    entero, y contiene los dos censos que las rondas 3 y 4 de la Enmienda 5 encontraron rojos."""
    real = Path(__file__).resolve().parent
    derivada = V.archivos_de_censo(real)
    todas = [p.name for p in real.glob("test_*.py")]
    assert 10 < len(derivada) < len(todas) / 3, (len(derivada), len(todas))
    for encontrado_rojo in ("test_clinical_core_systemic_stress.py", "test_clinical_core_distributive_tone.py"):
        assert encontrado_rojo in derivada, encontrado_rojo
    # `TD-914`: y el ayudante compartido cuenta. `test_clinical_core_systemic_stress.py` no escribe el glob a mano:
    # recorre el árbol con `test_tree_sources.python_files(...)`, y por eso la derivación no lo veía. La prueba de
    # abajo es el control de que el patrón nuevo es el que lo trae, y no otra cosa.
    con_ayudante = [path.name for path in sorted(real.glob("test_*.py"))
                    if "python_files(" in path.read_text(encoding="utf-8", errors="ignore")]
    assert "test_clinical_core_systemic_stress.py" in con_ayudante
    assert set(con_ayudante) <= set(derivada), sorted(set(con_ayudante) - set(derivada))


def test_o6_el_nivel_censos_sube_el_tiempo_de_espera_por_omision_y_respeta_el_pedido(repo, tmp_path, capsys):
    """`TD-463`: tres de los 36 censos reales mueren en los 1 800 s por omisión y dejan la corrida sin 127 pruebas,
    con aspecto de verde. El nivel los sube; y si quien llama pide un valor, manda el suyo."""
    _repo_con_censo(repo)
    V.main(["censos", "--repo", str(repo), "--salida", str(tmp_path / "subido")])
    informe = json.loads((tmp_path / "subido" / "cabecera.json").read_text(encoding="utf-8"))
    assert informe["configuracion"]["timeout"] == V.TIMEOUT_DE_CENSO
    assert V.TIMEOUT_DE_CENSO > 2941, "el censo más caro medido tardó 2 941 s"
    capsys.readouterr()
    V.main(["censos", "--repo", str(repo), "--salida", str(tmp_path / "pedido"), "--timeout", "77"])
    pedido = json.loads((tmp_path / "pedido" / "cabecera.json").read_text(encoding="utf-8"))
    assert pedido["configuracion"]["timeout"] == 77, "un valor pedido no se pisa"


# -- P. los cuatro defectos que el 2026-12-23 midió, cada uno con su medición --------------------------------------
#
# Ninguno se encontró leyendo el ejecutor: los cuatro aparecieron al leer corridas reales. Por eso cada prueba de
# esta serie mide la conducta, y las que pueden hacerlo la miden sobre el repositorio de verdad.
ROJA = "def test_pasa():\n    assert True\n\n\ndef test_falla():\n    assert 1 == 2\n"
ROTA = "import pytest\n\n\n@pytest.fixture()\ndef f():\n    raise RuntimeError('en la fixture')\n\n\ndef test_con_error(f):\n    assert True\n"
OMITE = ("import pytest\n\n\ndef test_por_el_caso():\n    pytest.skip('this case inherits the family arrival pain')\n"
         "\n\ndef test_por_el_entorno():\n    pytest.skip('No pack in this checkout.')\n")


def _repo_con(repo: Path, nombre: str, texto: str) -> Path:
    (repo / nombre).write_text(texto, encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", nombre], cwd=repo, check=True)
    return repo / nombre


def test_p1_una_prueba_que_falla_se_nombra_por_su_identificador_y_no_solo_por_su_archivo(repo, tmp_path):
    """`TD-485`: el log de pytest de cada archivo queda DENTRO del artefacto, así que el log de una corrida remota
    decía cuántas fallas hubo y en qué archivos, pero nunca cuáles pruebas. El 2026-12-23 eso dejó 24 fallas del
    nivel 2 clasificables sólo por archivo, y el artefacto vive en un host que la red de la sesión no permite."""
    _repo_con(repo, "test_roja.py", ROJA)
    informe = _correr(repo, tmp_path / "s")
    assert informe["cifras"]["fallas"] == 1
    assert informe["pruebas_fallidas"]["cuantas"] == 1
    assert informe["pruebas_fallidas"]["identificadores"] == ["test_roja.py::test_falla"]
    assert "test_roja.py" in informe["clasificacion_de_salida"]["hubo_fallas"], "y el archivo se sigue diciendo"


def test_p2_el_identificador_nombrado_es_el_mismo_que_el_del_manifiesto(repo, tmp_path):
    """No vale nombrar la prueba de otra forma: el identificador tiene que ser el que `--collect-only` da, que es
    con el que se concilia. Si no, no se puede buscar ni comparar entre corridas."""
    _repo_con(repo, "test_roja.py", ROJA)
    informe = _correr(repo, tmp_path / "s")
    esperados = set(V.manifiesto(repo, "test_*.py", ["test_roja.py"])["ids"])
    for identificador in informe["pruebas_fallidas"]["identificadores"]:
        assert identificador in esperados, (identificador, sorted(esperados))


def test_p3_una_corrida_verde_no_nombra_ninguna_prueba_fallida(repo, tmp_path):
    informe = _correr(repo, tmp_path / "s")
    assert informe["ok"] is True
    assert informe["pruebas_fallidas"] == {"cuantas": 0, "identificadores": [],
                                           "significa": informe["pruebas_fallidas"]["significa"]}


def test_p4_un_error_tambien_se_nombra_y_no_solo_las_fallas(repo, tmp_path):
    """Una excepción en una fixture no es una falla para JUnit: es un error, y queda en otro atributo. Los dos
    cuentan, así que los dos se nombran."""
    _repo_con(repo, "test_rota.py", ROTA)
    informe = _correr(repo, tmp_path / "s")
    assert informe["cifras"]["errores"] == 1
    assert informe["pruebas_fallidas"]["identificadores"] == ["test_rota.py::test_con_error"]


def test_p5_las_pruebas_fallidas_viajan_en_lo_que_el_ejecutor_imprime(repo, tmp_path, capsys):
    """El main imprime el informe SIN `por_archivo`, que es donde vivían los detalles. Si el campo no está en la
    raíz, el log remoto vuelve a quedarse sin los nombres: que es el defecto entero."""
    _repo_con(repo, "test_roja.py", ROJA)
    V.main(["nivel3", "--repo", str(repo), "--salida", str(tmp_path / "s"), "--timeout", "120", "--particiones", "2"])
    impreso = json.loads(capsys.readouterr().out.split("\nsalida:")[0])
    assert "por_archivo" not in impreso, "el arnés sigue siendo el que era"
    assert impreso["pruebas_fallidas"]["identificadores"] == ["test_roja.py::test_falla"]


def test_p6_toda_omision_aparece_con_su_motivo_y_su_conteo_este_clasificada_o_no(repo, tmp_path):
    """`TD-484`: el criterio de «omisión por configuración» es una lista de texto escrita a mano y se quedó corta.
    Puede volver a quedarse corta; lo que no puede volver a pasar es que un motivo nuevo no esté en el informe."""
    _repo_con(repo, "test_omite.py", OMITE)
    informe = _correr(repo, tmp_path / "s")
    assert informe["cifras"]["omitidas"] == 2
    por_motivo = informe["omisiones"]["por_motivo"]
    assert sum(por_motivo.values()) == 2, por_motivo
    assert any("arrival pain" in m for m in por_motivo), por_motivo
    assert any("No pack in this checkout" in m for m in por_motivo), por_motivo


def test_p7_una_omision_por_el_entorno_vuelve_roja_la_corrida_y_una_del_caso_no(repo, tmp_path):
    """La diferencia que importa: la prueba del caso NO aplica y es correcta; la del entorno es obligatoria y no
    corrió. Las tres marcas nuevas son de la segunda clase, así que impiden el verde."""
    solo_del_caso = "import pytest\n\n\ndef test_x():\n    pytest.skip('this case inherits the family arrival pain')\n"
    _repo_con(repo, "test_caso.py", solo_del_caso)
    verde = _correr(repo, tmp_path / "verde")
    assert verde["cifras"]["omitidas"] == 1 and verde["cifras"]["omitidas_por_configuracion"] == 0
    assert verde["ok"] is True, "una omisión por condición del caso es correcta"
    _repo_con(repo, "test_entorno.py", "import pytest\n\n\ndef test_y():\n    pytest.skip('No pack in this checkout.')\n")
    rojo = _correr(repo, tmp_path / "rojo")
    assert rojo["cifras"]["omitidas_por_configuracion"] == 1
    assert rojo["ok"] is False, "una prueba obligatoria que no corrió impide el verde"


def test_p8_las_tres_marcas_nuevas_son_motivos_que_el_arbol_real_escribe():
    """Medido sobre el repositorio de verdad: las tres frases no son inventadas, son los motivos que esos archivos
    escriben hoy. Un barrido del árbol encontró 66 motivos de omisión y éstos eran los tres que dependen del
    entorno y no de la condición del caso."""
    real = Path(__file__).resolve().parent
    textos = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in real.glob("test_*.py"))
    for marca in ("No pack in this checkout", "the commit where Phase 0 started is not in this clone",
                  "the failed encounter's store is not on disk in this environment"):
        assert marca in textos, marca
        assert marca in V.OMISION_POR_CONFIGURACION, marca


def test_p9_el_techo_de_espera_sale_de_los_tiempos_medidos_y_cubre_al_archivo_que_lo_motivo():
    """`TD-486`: `test_spanish_sentinel.py` murió en los 1 800 s exactos de un nivel 1 y dejó la corrida con 125 de
    sus 173 pruebas, con aspecto de incompleta por otra causa. Solo y sin competencia tarda 1 987 s."""
    techo = V.techo_de_espera()
    assert techo >= V.TIMEOUT_POR_OMISION, "es un piso, no un techo"
    assert techo > 1987, (techo, "el archivo que lo motivó tarda 1 987 s solo")
    medidos = V.tiempos_conocidos()
    assert medidos, "el techo se deriva de mediciones, no de una constante"
    assert techo >= V.MARGEN_DE_ESPERA * max(float(v) for v in medidos.values())


def test_p10_un_nivel_sin_tiempo_pedido_sube_el_techo_y_con_uno_pedido_manda_el_pedido(repo, tmp_path, monkeypatch):
    monkeypatch.setattr(V, "tiempos_conocidos", lambda: {"test_uno.py": 1000.0})
    V.main(["nivel1", "test_uno.py", "--repo", str(repo), "--salida", str(tmp_path / "subido")])
    subido = json.loads((tmp_path / "subido" / "cabecera.json").read_text(encoding="utf-8"))
    assert subido["configuracion"]["timeout"] == 3000, subido["configuracion"]
    V.main(["nivel1", "test_uno.py", "--repo", str(repo), "--salida", str(tmp_path / "pedido"), "--timeout", "77"])
    pedido = json.loads((tmp_path / "pedido" / "cabecera.json").read_text(encoding="utf-8"))
    assert pedido["configuracion"]["timeout"] == 77, "un valor pedido no se pisa"


def test_p11_el_nivel_2_alcanza_la_compuerta_ejecutable_del_lector_y_no_solo_su_analisis():
    """2026-12-23: la lista declaraba `test_gi_reader_guards.py` como compuerta del lector y ese archivo recoge
    CERO pruebas --es un módulo de análisis--, mientras la compuerta ejecutable, `test_phase3_dormant_guards.py`,
    no la alcanzaba ningún patrón. El nivel 3 sí la corre: el nivel 2 decía llevar una garantía que no llevaba."""
    real = Path(__file__).resolve().parent
    lista = sorted({p.name for patron in V.NIVEL2_FIJO for p in real.glob(patron)})
    assert "test_phase3_dormant_guards.py" in lista, lista
    cuantas = V.manifiesto(real, "test_*.py", ["test_phase3_dormant_guards.py"])["pruebas"]
    assert cuantas > 30, (cuantas, "la compuerta tiene 41 pruebas y ninguna se corría en este nivel")


def test_p12_lo_que_el_nivel_2_dice_cubrir_se_mide_por_pruebas_y_no_por_archivos():
    """El archivo de análisis se conserva a propósito --cuesta cero-- pero no puede volver a contarse como si
    fuera una compuerta. Lo que vale es cuántas pruebas recoge cada archivo de la lista."""
    real = Path(__file__).resolve().parent
    lista = sorted({p.name for patron in V.NIVEL2_FIJO for p in real.glob(patron)})
    inventario = V.manifiesto(real, "test_*.py", lista)["por_archivo"]
    assert inventario.get("test_gi_reader_guards.py", 0) == 0, "sigue sin recoger nada, y eso ya no engaña a nadie"
    assert inventario.get("test_phase3_dormant_guards.py", 0) > 30, inventario.get("test_phase3_dormant_guards.py")


# -- Q · el flujo de CI, bajo prueba: qué trabajo certifica y en qué máquina ------------------------------------
#
# POR QUÉ ESTA SERIE EXISTE (`TD-490`). NADA en el repositorio leía `.github/workflows/verificacion.yml`, y por eso
# el nivel 2 pudo quedarse pidiendo `ubuntu-latest` mientras los otros dos trabajos pasaban a pedir la imagen por su
# nombre. Cuando `ubuntu-latest` dejó de ser esa imagen, el nivel 2 siguió midiendo --en silencio-- sobre una
# plataforma donde los registros sellados del núcleo NO se reproducen, y entregó 24 fallas que ninguna lectura del
# código explicaba. Aquí se fija la distinción, que es de política y no de gusto: un trabajo que EJECUTA pruebas del
# núcleo certifica, y certificar exige el entorno de referencia; el proceso de equivalencia mide justo lo contrario
# y necesita una máquina distinta.
#
# SIN PyYAML, a propósito. No está en `requirements-dev.txt` ni en `requirements-lock.txt`, de modo que pedirlo
# convertiría esta serie en cuatro omisiones silenciosas en el mismo CI que pretende proteger --y una prueba
# obligatoria que no corre es exactamente lo que la política del nivel 2 no admite--. Añadirlo al lock sería tocar el
# entorno de referencia fijado por un asunto de herramienta. El flujo lo escribimos nosotros, con indentación fija,
# así que se lee con un lector mínimo y explícito, que falla ruidosamente si la forma del archivo cambia.

FLUJO = Path(__file__).resolve().parent / ".github" / "workflows" / "verificacion.yml"

#: Los que ejecutan pruebas del repositorio. `plan` sólo deriva una matriz y `consolidar` sólo lee XML ya escritos:
#: ninguno de los dos corre una prueba, así que ninguno necesita ser la referencia.
QUE_CERTIFICAN = ("nivel2", "nivel3", "focalizada")


def _trabajos() -> dict:
    """Lee del flujo lo justo: por trabajo, su `runs-on`, sus nombres de paso y el texto de cada paso.

    No es un analizador de YAML y no pretende serlo. Reconoce tres niveles de indentación --el trabajo con dos
    espacios, sus claves con cuatro, sus pasos con seis-- y, si no encuentra esa forma, se queda sin trabajos y las
    pruebas de abajo fallan nombrando lo que falta.
    """
    trabajos: dict = {}
    actual = None
    paso = None
    dentro_de_jobs = False
    for linea in FLUJO.read_text(encoding="utf-8").split("\n"):
        if linea.startswith("jobs:"):
            dentro_de_jobs = True
            continue
        if not dentro_de_jobs or not linea.strip() or linea.lstrip().startswith("#"):
            continue
        if linea.startswith("  ") and not linea.startswith("   ") and linea.rstrip().endswith(":"):
            actual = linea.strip().rstrip(":")
            trabajos[actual] = {"runs-on": None, "pasos": []}
            paso = None
        elif actual and linea.startswith("    runs-on:"):
            trabajos[actual]["runs-on"] = linea.split(":", 1)[1].strip()
        elif actual and linea.startswith("      - "):
            cuerpo = linea.split("- ", 1)[1]
            paso = {"nombre": "", "usa": "", "texto": cuerpo}
            if cuerpo.startswith("name:"):
                paso["nombre"] = cuerpo.split(":", 1)[1].strip()
            elif cuerpo.startswith("uses:"):
                paso["usa"] = cuerpo.split(":", 1)[1].strip()
            trabajos[actual]["pasos"].append(paso)
        elif actual and paso is not None and linea.startswith("        "):
            paso["texto"] += "\n" + linea.strip()
            if linea.strip().startswith("uses:"):
                paso["usa"] = linea.split(":", 1)[1].strip()
    return trabajos


def test_q1_todo_trabajo_que_certifica_pide_la_imagen_de_referencia_por_su_nombre():
    """`ubuntu-latest` cambia de imagen bajo los pies; el entorno de referencia se pide por su nombre."""
    trabajos = _trabajos()
    assert len(trabajos) >= 5, f"el lector no reconoció la forma del flujo: {sorted(trabajos)}"
    for nombre in QUE_CERTIFICAN:
        assert nombre in trabajos, f"{nombre} ya no existe: revisa esta serie antes de borrarla"
        assert trabajos[nombre]["runs-on"] == "ubuntu-24.04", (nombre, trabajos[nombre]["runs-on"])


def test_q2_todo_trabajo_que_certifica_comprueba_la_huella_numerica_y_falla_cerrado():
    """La compuerta, no sólo el nombre de la imagen: si GitHub retira `ubuntu-24.04`, la corrida se DETIENE.

    Y antes de correr una sola prueba: una guarda que avisa en la tercera hora no habría evitado nada de `TD-490`.
    """
    for nombre in QUE_CERTIFICAN:
        pasos = _trabajos()[nombre]["pasos"]
        guardas = [i for i, p in enumerate(pasos) if "huella numérica" in p["nombre"]]
        assert guardas, f"{nombre} no comprueba que la máquina sea la referencia"
        cuerpo = pasos[guardas[0]]["texto"]
        assert "es_la_referencia" in cuerpo, nombre
        assert "sys.exit(1)" in cuerpo, f"{nombre}: la guarda no falla cerrado"
        corre = [i for i, p in enumerate(pasos)
                 if "verificacion.py" in p["texto"] and "revisar_salida" not in p["texto"]]
        assert not corre or guardas[0] < min(corre), f"{nombre}: la guarda va después de las pruebas"


def test_q3_la_equivalencia_multiplataforma_no_corre_en_la_referencia_y_no_es_una_compuerta():
    """Su razón de ser es medir OTRA plataforma: pedirle la referencia la dejaría comparando 2.39 contra 2.39."""
    trabajos = _trabajos()
    assert "equivalencia" in trabajos, "el proceso independiente desapareció del flujo"
    assert trabajos["equivalencia"]["runs-on"] == "ubuntu-latest", trabajos["equivalencia"]["runs-on"]
    pasos = [p for p in trabajos["equivalencia"]["pasos"] if "Equivalencia" in p["nombre"]]
    assert pasos, "el trabajo existe pero no trae el paso que mide"
    assert "continue-on-error: true" in pasos[0]["texto"], "un veredicto suyo no puede volver roja una verificación"
    # Y no vive ya dentro del nivel 2, que es de donde salió y lo que ataba el nivel 2 a `ubuntu-latest`.
    for paso in trabajos["nivel2"]["pasos"]:
        assert "Equivalencia" not in paso["nombre"], "volvió al nivel 2 y arrastra consigo la plataforma equivocada"


def test_q4_la_version_de_cpython_es_exacta_donde_se_certifica():
    """3.11.18, no «3.11»: la huella numérica se midió con esa, y otra de la serie no es la referencia."""
    trabajos = _trabajos()
    for nombre in QUE_CERTIFICAN:
        pedidos = [p["texto"].split("python-version:", 1)[1].split("\n")[0].strip().strip('"')
                   for p in trabajos[nombre]["pasos"]
                   if "setup-python" in p["usa"] and "python-version:" in p["texto"]]
        assert pedidos, f"{nombre}: no se encontró la versión de CPython que pide"
        for version in pedidos:
            assert version.count(".") == 2, (nombre, version)
