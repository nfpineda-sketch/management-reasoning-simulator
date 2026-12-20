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

    def editando(repo_, salida, archivo, timeout, extra=()):
        fila = original(repo_, salida, archivo, timeout, extra)
        (repo_ / "nuevo_archivo.py").write_text("# editado mientras corría\n", encoding="utf-8")
        return fila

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
    "variable del proyecto con valor": "MRS_BATCH_STAFF_PASSWORD=algo-que-no-debe-estar\n",
    "dirección de correo": "autor: alguien@ejemplo.cl\n",
}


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


def test_g4_los_nombres_de_las_pruebas_del_repositorio_no_son_un_hallazgo(tmp_path):
    """Medido en la primera certificación externa: siete hallazgos, cero credenciales. Eran nombres de pruebas
    parametrizadas del propio repositorio (`token=private`, `password@example.org`), que es código fuente público."""
    (tmp_path / "vistas.json").write_text(json.dumps(
        ["test_faculty_portal.py::test_a[token=private]", "test_faculty_portal.py::test_b[password@example.org]"]),
        encoding="utf-8")
    (tmp_path / "manifiesto_completo.json").write_text(json.dumps(
        {"ids": ["test_faculty_portal.py::test_c[secret@faculty.example]"]}), encoding="utf-8")
    assert RV.revisar(tmp_path) == []


def test_g5_un_correo_de_dominio_reservado_no_es_el_dato_de_nadie_y_uno_real_si(tmp_path):
    (tmp_path / "particion-0.log").write_text(
        "reservados: a@example.org b@example.com c@algo.example d@x.invalid\n", encoding="utf-8")
    assert RV.revisar(tmp_path) == []
    (tmp_path / "particion-1.log").write_text("real: alguien@gmail.com\n", encoding="utf-8")
    hallazgos = RV.revisar(tmp_path)
    assert [que for _donde, que, _m in hallazgos] == ["dirección de correo"]
    assert hallazgos[0][2] == "alguien@gmail.com"


def test_g6_un_log_de_ejecucion_sigue_mirandose_entero(tmp_path):
    """Lo que se deja de mirar son DOS archivos que sólo llevan identificadores. Un log, la cabecera y el texto de
    un fallo dentro del XML se siguen mirando: ahí es donde una credencial se escaparía de verdad."""
    for nombre in ("particion-0.log", "cabecera.json", "xml/test_algo.xml"):
        destino = tmp_path / nombre
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text("ghp_abcdefghijklmnopqrstuvwxyz0123456789\n", encoding="utf-8")
    assert {que for _d, que, _m in RV.revisar(tmp_path)} == {"token de GitHub"}
    assert len(RV.revisar(tmp_path)) == 3


def test_f6_el_informe_nombra_cada_falla_y_cada_error(repo, tmp_path):
    """Sin esto, una certificación externa dice «24 fallas» y no dice cuáles: los logs quedan en el artefacto y el
    artefacto puede no ser alcanzable. El identificador de cada falla viaja en el informe y se imprime."""
    (repo / "test_uno.py").write_text(
        "def test_a():\n    assert False\n\n\ndef test_b():\n    raise RuntimeError('x')\n\n\ndef test_c():\n    assert True\n",
        encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "rojo"], cwd=repo, check=True)
    informe = _correr(repo, tmp_path / "s")
    assert informe["ok"] is False
    assert informe["rotas"] == ["test_uno.py::test_a", "test_uno.py::test_b"]
    fila = next(f for f in informe["por_archivo"] if f["archivo"] == "test_uno.py")
    assert fila["rotas"] == ["test_uno.py::test_a", "test_uno.py::test_b"]
    assert next(f for f in informe["por_archivo"] if f["archivo"] == "test_dos.py")["rotas"] == []


def test_f7_terminar_y_pasar_son_cosas_distintas(repo, tmp_path):
    """pytest sale 1 cuando TERMINÓ y hubo fallas. Informarlo además como «sin terminar» confunde un archivo roto
    con uno que no llegó al final, que es justo la diferencia que importa al diagnosticar una certificación."""
    (repo / "test_uno.py").write_text("def test_a():\n    assert False\n", encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "rojo"], cwd=repo, check=True)
    informe = _correr(repo, tmp_path / "s")
    assert informe["cifras"]["fallas"] == 1 and informe["ok"] is False
    assert informe["archivos_sin_terminar"] == [], "un archivo con fallas TERMINÓ"
    assert informe["rotas"] == ["test_uno.py::test_a"]


def test_g7_el_nombre_de_una_prueba_parametrizada_en_el_junit_xml_no_es_un_hallazgo(tmp_path):
    """Lo que hizo fallar un fragmento de la certificación externa: `test_faculty_portal.py` tiene una prueba
    parametrizada cuyo nombre lleva `token=private` dentro, y el JUnit XML lo escribe en `name`. Es código fuente
    ya público del repositorio, no una credencial que se escape a un artefacto."""
    (tmp_path / "x.xml").write_text(
        '<testsuite>\n<testcase classname="test_faculty_portal" name="test_x[token=private]"/>\n'
        '<testcase classname="test_batch" name="test_y[password@example.org]"/>\n</testsuite>', encoding="utf-8")
    assert RV.revisar(tmp_path) == []


def test_g8_un_valor_real_dentro_del_mismo_xml_si_es_un_hallazgo_y_con_su_linea(tmp_path):
    """Y la contrapartida, que es lo que protege: vaciar los nombres de prueba no ciega el resto del XML. El texto
    de un fallo puede traer valores de verdad, se sigue mirando entero, y la línea sigue siendo la del archivo."""
    (tmp_path / "x.xml").write_text(
        '<testsuite>\n<testcase classname="c" name="test_x[token=private]"/>\n'
        '<testcase classname="c" name="test_y"><failure>password=supersecreto123</failure></testcase>\n'
        '</testsuite>', encoding="utf-8")
    hallazgos = RV.revisar(tmp_path)
    assert len(hallazgos) == 1
    donde, que, _ = hallazgos[0]
    assert donde.endswith("x.xml:3") and que == "asignación de secreto con valor"


def test_a9_el_nivel_2_mira_el_conteo_de_modulos_del_registro_sellado(repo, tmp_path):
    """TD-180: cada módulo raíz nuevo rompe `test_phase3_tone_review_records.py` hasta que se declara, y nada avisa
    salvo esa prueba. Entra al nivel 2 fijo para que un empuje lo cace en vez de una certificación de una hora."""
    assert "test_phase3_tone_review_records.py" in V.NIVEL2_FIJO
