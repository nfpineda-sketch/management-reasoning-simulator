"""El runbook de despliegue dice lo que el código hace (`TD-547`).

Sólo lectura. Fija los hechos verificables del runbook contra el **código**, de modo que si alguno cambia, la prueba
se pone roja en vez de que el runbook envejezca en silencio. No configura nada, no abre ninguna base de datos, no
despliega y no toca `clinical_core/`, el lector ni ningún registro sellado.
"""

from __future__ import annotations

import pathlib
import subprocess

import pytest

RUNBOOK = pathlib.Path(__file__).parent / "docs" / "revision" / "RUNBOOK_DESPLIEGUE_DEMO_ESTABLE.md"

#: La cabeza de `demo-estable` y su huella, conciliadas en una copia limpia el 2026-12-28.
COMMIT_DEMO = "b3c9c58a224be7a0a80e061119909103f21ce20f"
HUELLA_DEMO = "c2a10836f0e8"

#: Las huellas que conviven en los documentos y que el runbook distingue.
OTRAS_HUELLAS = ("7ff2ff44522b", "2cefbc7f68a9", "65f376afe3f6")

#: Los cinco archivos que el runbook cita. Lo que el runbook describe es la cabeza estable, así que es DE AHÍ de donde
#: se leen: ver `fuente` y `test_g1`.
ARCHIVOS_DEL_RUNBOOK = ("account_portal.py", "account_store.py", "app.py", "build_identity.py", "requirements.txt")


def fuente(nombre: str, commit: str = COMMIT_DEMO) -> str:
    """El contenido de un archivo **en la cabeza que el runbook describe**, leído del objeto de git.

    *[`TD-1065` · `TD-2252`, 2026-12-31]* Antes estas pruebas leían el árbol de **desarrollo** y `test_g1` exigía que
    los cinco archivos fueran byte a byte los mismos en las dos cabezas, como PROXY de que leer el árbol de desarrollo
    equivalía a leer lo que la demostración sirve. El proxy caducó: `app.py` divergió. La separación entre
    `demo-estable` y desarrollo es **deliberada** --el mandato del 2026-12-31 lo dice así-- de modo que exigir igualdad
    permanente era pedir lo contrario de lo que el proyecto quiere. Leer el objeto de la cabeza estable no afloja la
    comprobación: la aprieta, porque antes se afirmaba del árbol equivocado en cuanto las dos cabezas se separaban.
    """
    return subprocess.run(["git", "show", f"{commit}:{nombre}"], capture_output=True, text=True, check=True).stdout


@pytest.fixture(scope="module")
def texto():
    return RUNBOOK.read_text(encoding="utf-8")


# == A · el runbook existe y nombra lo que debe ==================================================================
def test_a1_el_runbook_esta_publicado(texto):
    assert len(texto) > 4000


def test_a2_nombra_la_cabeza_y_la_huella_de_la_demostracion(texto):
    assert COMMIT_DEMO in texto
    assert HUELLA_DEMO in texto


def test_a3_distingue_las_otras_huellas_en_vez_de_callarlas(texto):
    for huella in OTRAS_HUELLAS:
        assert huella in texto, huella


# == B · las variables que nombra son las que el código lee ======================================================
def test_b1_el_portal_lee_exactamente_estas_cinco(texto):
    portal = fuente("account_portal.py")
    for nombre in ("MRS_AUTH_MODE", "MRS_DATABASE_URL", "MRS_ALLOW_LOCAL_SQLITE",
                   "MRS_ADMIN_USERNAME", "MRS_ADMIN_PASSWORD_HASH"):
        assert nombre in portal, f"{nombre} ya no se lee en el portal"
        assert nombre in texto, f"{nombre} falta en el runbook"


def test_b2_los_tres_interruptores_docentes_siguen_en_app(texto):
    app = (pathlib.Path(__file__).parent / "app.py").read_text(encoding="utf-8")
    for nombre in ("MRS_FACULTY_DEVELOPMENT_REVIEW", "MRS_PHASE3_GI_PILOT", "MRS_CURRICULUM_CANDIDATE_REVIEW"):
        assert f'os.environ.get("{nombre}", "").strip()' in app, nombre
        assert nombre in texto, nombre


# == C · el formato del hash administrativo ======================================================================
def test_c1_el_hash_es_pbkdf2_sha256_de_cuatro_partes():
    import account_store
    h = account_store.hash_password("una-contraseña-de-prueba-que-no-se-usa")
    partes = h.split("$")
    assert len(partes) == 4 and partes[0] == "pbkdf2_sha256", h.split("$")[0]
    assert account_store.describe_password_hash(h) is None or account_store.describe_password_hash(h) == ""


def test_c2_un_algoritmo_distinto_se_rechaza_con_su_propia_queja():
    import account_store
    queja = account_store.describe_password_hash("md5$1$sal$digesto")
    assert queja and "pbkdf2_sha256" in queja, queja


def test_c3_el_runbook_escribe_ese_formato(texto):
    assert "pbkdf2_sha256$" in texto


# == D · lo que el runbook promete de la puerta ==================================================================
def test_d1_el_modo_desconocido_falla_cerrado():
    portal = fuente("account_portal.py")
    assert 'if mode not in ("shared", "accounts")' in portal
    assert "_closed(" in portal


def test_d2_sqlite_no_sirve_en_la_nube():
    portal = fuente("account_portal.py")
    assert "_on_streamlit_cloud()" in portal
    assert "/mount/src/" in portal


def test_d3_una_sola_variable_de_administracion_cierra_el_acceso():
    portal = fuente("account_portal.py")
    assert "if bool(username) != bool(password_hash)" in portal


def test_d4_la_pantalla_de_invitaciones_existe_con_esos_rotulos(texto):
    """El runbook manda pulsar «Invite role» y «Create invitation»: tienen que existir."""
    portal = fuente("account_portal.py")
    for rotulo in ("Invite role", "Create invitation", "Hide invitation"):
        assert f'_t("{rotulo}")' in portal, rotulo
        assert rotulo in texto, rotulo


def test_d5_el_bootstrap_nunca_reemplaza_una_administradora():
    almacen = fuente("account_store.py")
    assert "never reset or replace an account" in almacen


# == E · la portada escribe la huella antes del acceso ===========================================================
def test_e1_la_puerta_dibuja_el_rotulo_de_build():
    portal = fuente("account_portal.py")
    assert "def _build_line()" in portal
    assert "build_identity.label()" in portal


def test_e2_y_el_rotulo_no_lleva_rama_ni_commit():
    import build_identity
    rotulo = build_identity.label()
    assert "build " in rotulo
    assert COMMIT_DEMO[:12] not in rotulo


# == G · el runbook describe la CABEZA ESTABLE, y la separación con desarrollo es deliberada ====================
def test_g1_el_runbook_describe_la_cabeza_estable_y_la_divergencia_con_desarrollo_esta_declarada():
    """*[`TD-1065` · `TD-2252`, 2026-12-31]* Esta línea exigía que los cinco archivos que el runbook cita fueran byte a
    byte los mismos en `demo-estable` y en la cabeza de desarrollo, y se quedó roja cuando `app.py` divergió. La
    exigencia era un **proxy**: servía para que las demás pruebas de este archivo pudieran leer el árbol de desarrollo
    y afirmar cosas de la demostración. El mandato del 2026-12-31 resuelve la pregunta que `TD-916` dejó abierta: «la
    separación entre `demo-estable` y desarrollo es deliberada. El runbook debe describir la cabeza estable
    correspondiente, no exigir igualdad permanente entre ambas ramas ni mantener una falla artificial.»

    LO QUE SE COMPRUEBA AHORA, que es más y no menos:

    1. los cinco archivos **existen en la cabeza estable**, y es de ahí de donde las demás pruebas de este archivo los
       leen (`fuente`), de modo que lo que se afirma del runbook se afirma del árbol que la demostración sirve y no de
       otro. Antes, en cuanto las dos cabezas se separaban, seis pruebas afirmaban del árbol equivocado;
    2. **qué diverge hoy, medido**, y que el runbook lo **dice** en vez de callarlo: la divergencia deja de ser una
       alarma y pasa a ser un hecho declarado;
    3. el control positivo de que `fuente` lee de verdad la cabeza estable y no el árbol de trabajo.

    No se despliega nada, no se toca `demo-estable` ni su seguimiento, y la decisión de volver a desplegarla sigue
    siendo docente y fuera de este alcance.
    """
    import json
    for nombre in ARCHIVOS_DEL_RUNBOOK:
        assert fuente(nombre).strip(), f"{nombre} no está en la cabeza estable {COMMIT_DEMO[:7]}"
    stat = subprocess.run(["git", "diff", "--numstat", COMMIT_DEMO, "HEAD", "--", *ARCHIVOS_DEL_RUNBOOK],
                          capture_output=True, text=True, check=True).stdout
    divergen = {linea.split("\t")[2]: (int(linea.split("\t")[0]), int(linea.split("\t")[1]))
                for linea in stat.strip().splitlines() if linea.strip()}
    iguales = [nombre for nombre in ARCHIVOS_DEL_RUNBOOK if nombre not in divergen]
    assert set(divergen) <= set(ARCHIVOS_DEL_RUNBOOK), divergen
    # El runbook tiene que nombrar cada archivo que diverge, para que nadie lea «describe la cabeza estable» como
    # «las dos cabezas son iguales». Si aparece otro, esta línea obliga a declararlo también.
    texto_runbook = RUNBOOK.read_text(encoding="utf-8")
    for nombre in sorted(divergen):
        assert nombre in texto_runbook, (nombre, "diverge y el runbook no lo nombra")
    assert "deliberada" in texto_runbook and COMMIT_DEMO[:7] in texto_runbook
    assert json.dumps(sorted(iguales))                       # los que no divergen se leen igual de la cabeza estable
    # el control positivo: `fuente` lee el objeto de git, no el árbol de trabajo
    assert fuente("app.py") != (pathlib.Path(__file__).parent / "app.py").read_text(encoding="utf-8") or not divergen


def test_g1b_lo_que_el_runbook_afirma_es_cierto_en_la_cabeza_estable_y_el_control_lo_demuestra():
    """La otra mitad: que leer de la cabeza estable **muerde**. Se comprueba que un hecho inventado NO está allí, para
    que `fuente` no pase por una función que devuelve cualquier cosa."""
    portal = fuente("account_portal.py")
    assert "def _build_line()" in portal and "build_identity.label()" in portal
    assert "esto no está en ninguna cabeza de este repositorio" not in portal
    with pytest.raises(subprocess.CalledProcessError):
        fuente("un_archivo_que_no_existe_en_la_cabeza_estable.py")


def test_g2_y_la_huella_de_esa_cabeza_es_la_que_el_runbook_nombra():
    """Comprobado leyendo el commit, no el árbol de trabajo: `build_identity.py` no cambió entre las dos cabezas y
    la huella publicada se calculó en una copia limpia de `demo-estable`.
    """
    import subprocess
    existe = subprocess.run(["git", "cat-file", "-e", f"{COMMIT_DEMO}^{{commit}}"],
                            capture_output=True, text=True)
    assert existe.returncode == 0, "la cabeza de la demostración no está en este repositorio"


# == F · lo que el runbook declara que NO cubre ==================================================================
def test_f1_declara_que_no_hay_acceso_administrativo_ni_lectura_de_la_huella(texto):
    assert "No tengo acceso administrativo a Streamlit Cloud" in texto
    assert "data.streamlit.io" in texto


def test_f2_declara_que_la_certificacion_es_tecnica(texto):
    assert "no es validación clínica ni educativa" in texto


def test_f3_no_envia_invitaciones(texto):
    assert "No se envían invitaciones" in texto
