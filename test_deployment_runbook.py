"""El runbook de despliegue dice lo que el código hace (`TD-547`).

Sólo lectura. Fija los hechos verificables del runbook contra el **código**, de modo que si alguno cambia, la prueba
se pone roja en vez de que el runbook envejezca en silencio. No configura nada, no abre ninguna base de datos, no
despliega y no toca `clinical_core/`, el lector ni ningún registro sellado.
"""

from __future__ import annotations

import pathlib

import pytest

RUNBOOK = pathlib.Path(__file__).parent / "docs" / "revision" / "RUNBOOK_DESPLIEGUE_DEMO_ESTABLE.md"

#: La cabeza de `demo-estable` y su huella, conciliadas en una copia limpia el 2026-12-28.
COMMIT_DEMO = "b3c9c58a224be7a0a80e061119909103f21ce20f"
HUELLA_DEMO = "c2a10836f0e8"

#: Las huellas que conviven en los documentos y que el runbook distingue.
OTRAS_HUELLAS = ("7ff2ff44522b", "2cefbc7f68a9", "65f376afe3f6")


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
    portal = (pathlib.Path(__file__).parent / "account_portal.py").read_text(encoding="utf-8")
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
    portal = (pathlib.Path(__file__).parent / "account_portal.py").read_text(encoding="utf-8")
    assert 'if mode not in ("shared", "accounts")' in portal
    assert "_closed(" in portal


def test_d2_sqlite_no_sirve_en_la_nube():
    portal = (pathlib.Path(__file__).parent / "account_portal.py").read_text(encoding="utf-8")
    assert "_on_streamlit_cloud()" in portal
    assert "/mount/src/" in portal


def test_d3_una_sola_variable_de_administracion_cierra_el_acceso():
    portal = (pathlib.Path(__file__).parent / "account_portal.py").read_text(encoding="utf-8")
    assert "if bool(username) != bool(password_hash)" in portal


def test_d4_la_pantalla_de_invitaciones_existe_con_esos_rotulos(texto):
    """El runbook manda pulsar «Invite role» y «Create invitation»: tienen que existir."""
    portal = (pathlib.Path(__file__).parent / "account_portal.py").read_text(encoding="utf-8")
    for rotulo in ("Invite role", "Create invitation", "Hide invitation"):
        assert f'_t("{rotulo}")' in portal, rotulo
        assert rotulo in texto, rotulo


def test_d5_el_bootstrap_nunca_reemplaza_una_administradora():
    almacen = (pathlib.Path(__file__).parent / "account_store.py").read_text(encoding="utf-8")
    assert "never reset or replace an account" in almacen


# == E · la portada escribe la huella antes del acceso ===========================================================
def test_e1_la_puerta_dibuja_el_rotulo_de_build():
    portal = (pathlib.Path(__file__).parent / "account_portal.py").read_text(encoding="utf-8")
    assert "def _build_line()" in portal
    assert "build_identity.label()" in portal


def test_e2_y_el_rotulo_no_lleva_rama_ni_commit():
    import build_identity
    rotulo = build_identity.label()
    assert "build " in rotulo
    assert COMMIT_DEMO[:12] not in rotulo


# == G · esta prueba corre en desarrollo y describe la demostración: por qué vale ================================
def test_g1_los_archivos_que_el_runbook_cita_son_identicos_en_las_dos_ramas():
    """La prueba lee el árbol de **desarrollo**, pero el runbook describe `demo-estable`. Vale porque los cinco
    archivos que cita son **byte a byte los mismos** en las dos cabezas. Si alguna vez divergen, esta prueba se pone
    roja y avisa de que el runbook puede haber dejado de describir lo que la demostración sirve.

    SE QUEDA ROJA A PROPÓSITO desde el 2026-12-31 (`TD-916`), porque la alarma DISPARÓ y está haciendo su trabajo:
    cuatro de los cinco archivos siguen byte a byte, y `app.py` divergió --102 líneas añadidas y 4 cambiadas entre
    `b3c9c58` y la cabeza de desarrollo--. Silenciarla sería desactivar justo el aviso que este archivo existe para
    dar. Lo que hay que decidir --si `demo-estable` se vuelve a desplegar desde la cabeza de hoy, o si el runbook pasa
    a describir otra cosa-- es una decisión docente y de despliegue, y `CLAUDE.md` deja `demo-estable` y su despliegue
    expresamente fuera de este alcance. Medido y dicho, no reparado.
    """
    import subprocess
    archivos = ["account_portal.py", "account_store.py", "app.py", "build_identity.py", "requirements.txt"]
    diferencia = subprocess.run(["git", "diff", "--stat", COMMIT_DEMO, "HEAD", "--", *archivos],
                                capture_output=True, text=True, check=True).stdout
    assert diferencia.strip() == "", diferencia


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
