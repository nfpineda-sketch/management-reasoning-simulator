"""El revisor de salida: qué es un hallazgo y qué no, en las dos direcciones (TD-192).

Este revisor decide si una salida de verificación puede publicarse como artefacto. Si marca de más, una
certificación en verde queda informada como incompleta —pasó el 2026-12-21, con tres identificadores de prueba
que tienen forma de secreto—; si marca de menos, una credencial real se publica. Las dos mitades se prueban
aquí, y la exención por forma tiene su control negativo: alcanza SÓLO a los dos patrones heurísticos y SÓLO a
la palabra, nunca a la línea entera.
"""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "revisar_salida", ROOT / ".claude" / "skills" / "verificar-y-entregar" / "scripts" / "revisar_salida.py")
rs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rs)


def _revisar(tmp_path, nombre, texto):
    (tmp_path / nombre).write_text(texto, encoding="utf-8")
    return rs.revisar(tmp_path)


# -- lo que NO es un hallazgo ---------------------------------------------------------------------------------
@pytest.mark.parametrize("identificador", [
    "test_tools_pilot_preflight.py::test_with_secrets_cannot_hide_the_setting[token=private]",
    "test_account_store.py::test_a_password_is_not_a_person[password@example.org]",
    "test_faculty_portal.py::test_a_reserved_domain[secret@faculty.example]",
], ids=["token_en_corchetes", "correo_de_ejemplo", "dominio_reservado"])
def test_un_identificador_de_prueba_con_forma_de_secreto_no_es_un_hallazgo(tmp_path, identificador):
    """Los tres que hicieron fallar el paso el 2026-12-21, con su forma real: nombres de prueba, no valores."""
    assert _revisar(tmp_path, "manifiesto_completo.json", f'["{identificador}"]\n') == []


@pytest.mark.parametrize("correo", ["alguien@example.com", "a@example.net", "b@example.org",
                                    "c@cualquiera.example", "d@host.test", "e@algo.invalid", "f@x.localhost"])
def test_un_correo_de_un_dominio_reservado_no_es_un_dato_personal(tmp_path, correo):
    assert _revisar(tmp_path, "informe.json", f'{{"contacto": "{correo}"}}\n') == []


def test_el_nombre_de_una_variable_sin_valor_no_es_un_hallazgo(tmp_path):
    assert _revisar(tmp_path, "cabecera.json", '{"variables": ["MRS_CORE_CERTIFICATION_PREVIEW"]}\n') == []


def test_un_archivo_binario_no_se_mira(tmp_path):
    (tmp_path / "x.bin").write_bytes(b"password=supersecreto123")
    assert rs.revisar(tmp_path) == []


# -- lo que SÍ es un hallazgo ---------------------------------------------------------------------------------
# Los `ids` son EXPLÍCITOS a propósito: pytest pone el valor del parámetro en el identificador de la prueba, y el
# manifiesto de la certificación recoge identificadores. Sin ids, estas siete cargas con forma de credencial entrarían
# en el manifiesto y el propio revisor las marcaría -- que es lo correcto, y por eso el nombre no las reproduce. Medido
# el 2026-12-21: sin ids, la certificación informó 34 hallazgos que eran los nombres de estas pruebas.
@pytest.mark.parametrize("texto,esperado", [
    ('{"password": "supersecreto123"}', "asignación de secreto con valor"),
    ("MRS_OPENAI_KEY=abcdef123456", "variable del proyecto que puede llevar un secreto, con valor"),
    ("-----BEGIN RSA PRIVATE KEY-----", "clave privada PEM"),
    ("ghp_" + "a" * 20, "token de GitHub"),
    ("AKIA" + "A" * 16, "clave de AWS"),
    ("sk-" + "a" * 24, "clave de OpenAI"),
    ('{"correo": "medico.real@hospital.cl"}', "dirección de correo"),
], ids=["asignacion", "variable_del_proyecto", "pem", "github", "aws", "openai", "correo_real"])
def test_una_credencial_o_un_correo_real_si_es_un_hallazgo(tmp_path, texto, esperado):
    hallazgos = _revisar(tmp_path, "informe.json", texto + "\n")
    assert [h[1] for h in hallazgos] == [esperado], hallazgos


# -- el control de la exención: alcance acotado ----------------------------------------------------------------
@pytest.mark.parametrize("credencial", ["-----BEGIN RSA PRIVATE KEY-----", "ghp_" + "b" * 20,
                                        "AKIA" + "B" * 16, "sk-" + "b" * 24, "MRS_X_TOKEN=valor123"],
                         ids=["pem", "github", "aws", "openai", "variable_del_proyecto"])
def test_una_credencial_inequivoca_no_la_exime_un_identificador_de_prueba(tmp_path, credencial):
    """La exención es de los dos heurísticos. Una forma inequívoca de credencial real sigue siendo un hallazgo
    aunque esté dentro de un identificador, porque ahí ya no hay ambigüedad sobre qué es.

    Medido el 2026-12-21: los patrones piden un límite de palabra, así que se escribe la credencial donde lo
    hay (un corchete de parámetro) y no pegada con guion bajo, que es donde NINGÚN patrón la vería -- y eso es
    una propiedad previa de los patrones, no de esta exención.
    """
    identificador = f"test_x.py::test_algo[{credencial}]"
    assert _revisar(tmp_path, "manifiesto_completo.json", f'["{identificador}"]\n') != [], identificador


def test_la_exencion_es_de_la_palabra_y_no_de_la_linea(tmp_path):
    """Un secreto suelto en la MISMA línea que un identificador de prueba sigue siendo un hallazgo."""
    linea = '["test_x.py::test_token=private", "password=secretazo123"]\n'
    hallazgos = _revisar(tmp_path, "manifiesto_completo.json", linea)
    assert [h[1] for h in hallazgos] == ["asignación de secreto con valor"], hallazgos
    assert "secretazo123" in hallazgos[0][2]


def test_una_palabra_con_dos_puntos_que_no_es_una_prueba_no_exime(tmp_path):
    """`::` solo no basta: hace falta un segmento que empiece por `test_`."""
    assert _revisar(tmp_path, "informe.json", '["modulo.py::password=secretazo123"]\n') != []


def test_un_identificador_sin_dos_puntos_tampoco_exime(tmp_path):
    """Sin `::` no es un identificador y no hay exención (con el separador que los patrones sí ven)."""
    assert _revisar(tmp_path, "informe.json", '["test_algo-password=secretazo123"]\n') != []


# -- serie P: el nombre de una prueba dentro de un JUnit XML (TD-192 continúa, 2026-12-22) ------------------
#: El XML real que dejó en rojo el fragmento 8 de la certificación 51084603984, con 2367 pruebas y 0 fallas.
JUNIT_DEL_FRAGMENTO_8 = (
    '<?xml version="1.0" encoding="utf-8"?><testsuites><testsuite name="pytest" errors="0" failures="0" '
    'tests="1"><testcase classname="test_faculty_portal" '
    'name="test_public_pdf_url_rejects_credentials_and_private_query_parameters[https://example.org/?token=private]" '
    'time="0.01" /></testsuite></testsuites>\n')


def test_p1_el_nombre_de_un_caso_de_junit_con_forma_de_secreto_no_es_un_hallazgo(tmp_path):
    """La prueba verifica que ese URL se RECHACE; su nombre no es un valor de ejecución."""
    assert _revisar(tmp_path, "test_faculty_portal.xml", JUNIT_DEL_FRAGMENTO_8) == []


@pytest.mark.parametrize("xml, porque", [
    ('<testcase classname="test_x" name="test_y" message="password=secretazo123" />',
     "otro atributo del mismo caso"),
    ('<testcase classname="test_x" name="password=secretazo123" />',
     "un nombre que no empieza por test_"),
    ('<testcase classname="test_x" name="test_y">token=secretazo123</testcase>',
     "el contenido del elemento, no un atributo"),
    ('<testcase classname="test_x" name="test_y" file="test_x.py?token=secretazo123" />',
     "el atributo del archivo no es el del nombre"),
], ids=["otro_atributo", "nombre_que_no_es_prueba", "contenido_del_elemento", "atributo_del_archivo"])
def test_p2_la_exencion_del_junit_no_alcanza_a_nada_mas(tmp_path, xml, porque):
    """La exención es del valor de `name`/`classname` de un caso, y de ningún otro sitio."""
    assert _revisar(tmp_path, "a.xml", xml + "\n") != [], porque


def test_p4_el_correo_dentro_del_nombre_de_un_caso_se_exime_igual_que_en_el_manifiesto(tmp_path):
    """Queda FIJADO, no descubierto: la exención del correo vale dentro de un nombre de prueba, en el manifiesto y
    ahora en el XML, por la misma razón declarada -el nombre viene de código revisado-. Lo que NO se exime es un
    correo suelto en el XML, que sí sería un valor de ejecución. Si alguna vez se decide que un nombre de prueba
    tampoco puede llevar un correo real, se cambia aquí y en el manifiesto a la vez, no en uno solo."""
    dentro = '<testcase classname="test_x" name="test_y[real@hospital.cl]" />\n'
    suelto = '<testcase classname="test_x" name="test_y">real@hospital.cl</testcase>\n'
    assert _revisar(tmp_path, "a.xml", dentro) == []
    assert [h[1] for h in _revisar(tmp_path, "b.xml", suelto)] == ["dirección de correo"]


def test_p3_una_credencial_inequivoca_no_la_exime_el_nombre_de_un_caso(tmp_path):
    """PEM, GitHub, AWS y OpenAI siguen siendo un hallazgo esté donde estén, también en un nombre de prueba."""
    xml = '<testcase classname="test_x" name="test_y[ghp_abcdefghijklmnopqrstuvwxyz0123]" />\n'
    assert [h[1] for h in _revisar(tmp_path, "a.xml", xml)] == ["token de GitHub"]


def test_el_revisor_es_determinista_y_no_llama_a_nadie(tmp_path):
    """Sin red, sin IA, sin reloj: dos pasadas sobre lo mismo dan lo mismo."""
    texto = '["test_x.py::test_token=private", "otro@example.org", "real@hospital.cl"]\n'
    assert _revisar(tmp_path, "a.json", texto) == _revisar(tmp_path, "a.json", texto)
    # Por IMPORT real y no por subcadena: la palabra «localhost» aparece a propósito en los dominios reservados,
    # y una subcadena no distingue una mención de una dependencia (la misma lección que TD-193).
    import ast
    fuente = (ROOT / ".claude" / "skills" / "verificar-y-entregar" / "scripts" / "revisar_salida.py").read_text(encoding="utf-8")
    importados = set()
    for node in ast.walk(ast.parse(fuente)):
        if isinstance(node, ast.Import):
            importados.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            importados.add(node.module.split(".")[0])
    assert importados <= {"__future__", "re", "sys", "pathlib"}, importados


# -- Q. la configuración del proyecto no es un secreto (TD-464) ----------------------------------------------------
#: El nivel 2 del 2026-12-22 (`51146712521`) quedó rojo en el paso del revisor sin que hubiera un solo secreto: una
#: traza de pytest imprimió el entorno sintético de una prueba y el patrón marcaba cualquier `MRS_*` con valor. El
#: tercer falso positivo del revisor en la misma jornada, y el tercero de la misma forma: la regla cogía el prefijo
#: en vez de lo que el nombre significa.
CONFIGURACION_REAL = (
    "E                 'MRS_PHASE3_AUTHORITY': 'limited_common_authority',\n"
    "E                 'MRS_PHASE3_AUTHORITY_ENVIRONMENT': 'development',\n"
    "E                 'MRS_PHASE3_SHADOW': 'shadow_compare',\n"
    "E                 'MRS_PHASE3_AUTHORITY_STORE': '/tmp/phase3-authority-7f3a',\n"
    "E                 'MRS_OFFLINE_CASES': '1',\n"
)


def test_q1_la_configuracion_del_proyecto_no_es_un_hallazgo(tmp_path):
    """Las cinco líneas son las del log real, copiadas: rutas temporales y valores declarados del propio proyecto."""
    (tmp_path / "test_phase3_ne_authority.log").write_text(CONFIGURACION_REAL, encoding="utf-8")
    assert rs.revisar(tmp_path) == []


def test_q2_una_variable_del_proyecto_que_puede_llevar_un_secreto_si_lo_es(tmp_path):
    """Contraprueba: lo que el patrón sigue cogiendo, por lo que su nombre significa."""
    for nombre, linea in (("pw", "MRS_BATCH_STAFF_PASSWORD=hunter2hunter3"),
                          ("url", "MRS_TEST_POSTGRES_URL=postgres://u:p@host/db"),
                          ("key", "MRS_SOME_API_KEY: abc123def456ghi")):
        destino = tmp_path / nombre
        destino.mkdir()
        (destino / "x.log").write_text(linea + "\n", encoding="utf-8")
        assert rs.revisar(destino) != [], (nombre, linea)


def test_q3_una_contrasena_generica_sigue_cubierta_por_la_otra_regla(tmp_path):
    """La regla por prefijo se estrechó; la que mira la PALABRA no se tocó, y es la que cubre el caso general."""
    (tmp_path / "x.log").write_text("password = correcthorsebattery\n", encoding="utf-8")
    hallazgos = rs.revisar(tmp_path)
    assert hallazgos and any("secreto" in h[1] for h in hallazgos), hallazgos
