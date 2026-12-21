"""Keep the test suite offline. A test must never buy a provider request.

The suite reads deployment secrets the same way the app does, so an
``OPENAI_API_KEY`` present in the environment or in ``.streamlit/secrets.toml``
silently turns AI language normalization on and every simulated learner
submission becomes a real, billed request. That happened during this repository's
own audit. Tests that need a provider pass an explicit stub client or an
``httpx.MockTransport``; neither opens a socket.

Set ``MRS_ALLOW_NETWORK_TESTS=1`` to opt out, for a deliberate paid run.
"""
import os
from pathlib import Path
import socket

import pytest


_ALLOWED_HOSTS = {"localhost", "127.0.0.1", "::1", ""}
_real_connect = socket.socket.connect
_real_connect_ex = socket.socket.connect_ex


class BlockedNetworkCall(RuntimeError):
    """A test tried to open a socket, which for this suite means a paid call."""


def _address_host(address):
    if isinstance(address, tuple) and address:
        return str(address[0])
    return ""


def _blocked(original):
    def guard(self, address, *args, **kwargs):
        if _address_host(address) in _ALLOWED_HOSTS:
            return original(self, address, *args, **kwargs)
        raise BlockedNetworkCall(
            f"The test suite must stay offline; a socket to {_address_host(address)} "
            "was refused. Pass a stub client or an httpx.MockTransport, or set "
            "MRS_ALLOW_NETWORK_TESTS=1 for a deliberate paid run."
        )
    return guard


@pytest.fixture(autouse=True, scope="session")
def _offline_suite():
    if os.environ.get("MRS_ALLOW_NETWORK_TESTS") == "1":
        yield
        return
    socket.socket.connect = _blocked(_real_connect)
    socket.socket.connect_ex = _blocked(_real_connect_ex)
    try:
        yield
    finally:
        socket.socket.connect = _real_connect
        socket.socket.connect_ex = _real_connect_ex


@pytest.fixture(autouse=True, scope="session")
def _no_machine_wide_streamlit_files(tmp_path_factory):
    """``~/.streamlit`` never configures the app under test; a test's own settings do.

    Streamlit reads ``~/.streamlit/secrets.toml`` before the project's file,
    ``account_portal._setting`` prefers ``st.secrets`` to the environment, and
    Streamlit also copies each value into ``os.environ``. A ``MRS_DATABASE_URL``
    in that file therefore outranks the ``monkeypatch.setenv`` of a test that
    sets no ``at.secrets``. In the B-1 rehearsal (2026-10-07) the Phase 0 test
    on PostgreSQL created its account tables in the database that file named,
    not in ``MRS_TEST_POSTGRES_URL``. For the whole session Streamlit's per-user
    folder is an empty temporary one, so neither its config.toml nor its
    secrets.toml is read. The project's own ``.streamlit`` still is, and
    ``at.secrets`` still wins.
    """
    from streamlit import config, file_util
    import streamlit as st

    folder = tmp_path_factory.mktemp("streamlit-user-folder")

    def forget_what_was_read():
        st.secrets._reset()
        config.get_config_options(force_reparse=True)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(file_util, "get_streamlit_file_path", lambda *path: str(folder.joinpath(*path)))
        forget_what_was_read()
        yield folder
    forget_what_was_read()


_PROVIDER_SECRETS = ("OPENAI_API_KEY",)


def _configured_provider_key():
    """The provider key configured on this machine, read once and never logged."""
    path = Path(__file__).resolve().parent / ".streamlit" / "secrets.toml"
    if not path.exists():
        return ""
    import tomllib
    try:
        loaded = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    return str(loaded.get("OPENAI_API_KEY") or "")


@pytest.fixture(autouse=True)
def _no_deployment_key(monkeypatch):
    """A real key on this machine must not reach the app under test.

    ``_runtime_secret`` falls back to the environment, and Streamlit reads
    ``.streamlit/secrets.toml`` from disk. Individual tests that want the AI path
    set their own fictional key on the AppTest instance.
    """
    if os.environ.get("MRS_ALLOW_NETWORK_TESTS") == "1":
        return
    for name in ("OPENAI_API_KEY", "MRS_FACULTY_MODEL", "MRS_IMAGE_MODEL",
                 "MRS_IMAGE_REVIEW_MODEL", "MRS_GENERATOR_MODEL", "OPENAI_MODEL"):
        monkeypatch.delenv(name, raising=False)
    # Clearing the environment was only half of it: the docstring above already
    # said Streamlit reads the file, and it was still being read. The day a real
    # key was configured on this machine (2026-09-22) the suite started seeing
    # it, and a test that asserts what the app does without a provider failed.
    # Only the value that is actually on disk is blanked, so a test that sets a
    # fictional key on its own AppTest instance still exercises the AI path.
    on_disk = _configured_provider_key()
    if not on_disk:
        return
    import streamlit as st
    secrets_type = type(st.secrets)
    original = secrets_type.get

    def without_the_real_key(self, key, default=None):
        value = original(self, key, default)
        return "" if key in _PROVIDER_SECRETS and value == on_disk else value

    monkeypatch.setattr(secrets_type, "get", without_the_real_key, raising=False)


@pytest.fixture(autouse=True)
def _diagnostics_stay_out_of_the_project(tmp_path, monkeypatch):
    """A test that exercises a failed generation must not write into the repo.

    ``save_failure`` is wired into both launch paths, so the AppTest suite began
    dropping stub-client diagnostics into ``local-data/generation_failures``
    beside the real ones kept for replay.
    """
    import generation_diagnostics

    monkeypatch.setattr(generation_diagnostics, "DIAGNOSTIC_DIR",
                        tmp_path / "generation_failures")


@pytest.fixture(autouse=True)
def _streamlit_layout_context_is_not_inherited():
    """One AppTest must not leave a form open for the next one.

    Streamlit keeps the open layout containers in a ContextVar and the current
    form on the singleton main DeltaGenerator, which every AppTest in the
    process shares. A test whose app run ends inside ``st.form`` leaves
    ``FormData(form_id='learner_form')`` on that singleton, and the next
    AppTest raises "st.button() can't be used in an st.form()" while rendering
    an ordinary page. The suite then passes or fails by file order. Clearing
    both around every test keeps each one independent.
    """
    from streamlit.delta_generator_singletons import (
        context_dg_stack, get_default_dg_stack_value, get_dg_singleton_instance,
    )

    def reset():
        try:
            get_dg_singleton_instance().main_dg._form_data = None
            context_dg_stack.set(get_default_dg_stack_value())
        except RuntimeError:
            pass  # The singleton is created on the first AppTest; nothing to reset yet.

    reset()
    yield
    reset()


_GRANT_SEAM = {"strict": False}


@pytest.fixture(autouse=True, scope="session")
def _pressure_grant_test_seam():
    """P3-240 (TEST-SIDE ONLY): the certified authority tests exercise the gate with a TEST-ONLY approved point under an id that is NOT the real registered one (an
    in-process injection that approves nothing real), some of them from module- or session-scoped fixtures. The development grant binds the REAL registered point
    ``gi_pressure_committed``, so for any other snapshot id this seam answers the grant question ``True`` and leaves every other answer to the real function. The real
    point -- the only one a production process can ever hold -- always gets the real answer, and a test that needs the real function for ANY id carries
    ``@pytest.mark.strict_grant``. ``runtime_pressure_grant`` imports nothing of the repository, so this drags no module in."""
    import runtime_pressure_grant as grants

    real = grants.permits

    def permits(**kwargs):
        identity = kwargs.get("snapshot_id")
        if not _GRANT_SEAM["strict"] and identity and identity not in grants.REAL_SNAPSHOT_IDS:
            return True, []
        return real(**kwargs)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(grants, "permits", permits)
        yield


@pytest.fixture(autouse=True, scope="session")
def _the_older_pressure_point_is_a_declared_historical_reconstruction():
    """P3-387 (TEST-SIDE ONLY; faculty decision FD-TONE-09). ``GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V1`` and its pressure point ``gi_pressure_committed`` are superseded: they
    replay and verify what they authorized and no longer open a session by ordinary configuration. The certified authority tests that RUN that older point are therefore, since that
    decision, explicit HISTORICAL RECONSTRUCTIONS of that experiment, and the suite declares it the only way a process can: the declaration variable names version 1 for the session.

    It is the real path, not a seam: the gate and the site read the variable, ask the registry, and check that the live certified core rebuilds the lineage version 1 names. It reaches
    only code that reads the process environment (a test that hands the gate its own ``environ`` mapping declares it there), it changes nothing for the live grant, and a test that needs
    ORDINARY configuration -- the point of the decision: no declaration, no session -- carries ``@pytest.mark.ordinary_configuration``."""
    import runtime_pressure_grant as grants

    with pytest.MonkeyPatch.context() as patch:
        patch.setenv(grants.HISTORICAL_RECONSTRUCTION_FLAG, grants.GRANT_ID)
        yield


@pytest.fixture(autouse=True)
def _ordinary_configuration_marker(request, monkeypatch):
    if request.node.get_closest_marker("ordinary_configuration") is not None:
        import runtime_pressure_grant as grants

        monkeypatch.delenv(grants.HISTORICAL_RECONSTRUCTION_FLAG, raising=False)
    yield


@pytest.fixture(autouse=True)
def _lineage_gated_marker(request):
    """PHASE2_AMENDMENT_5: el porton del linaje, evaluado EN LA CORRIDA y no al recolectar.

    Veintidos archivos de la Fase 3 lo declaraban como `pytestmark = pytest.mark.skipif(not core_lineage_ok(), ...)`.
    Una marca de salto se evalua al IMPORTAR el modulo de prueba, y la vista previa de certificacion es una fixture
    de sesion que instala su parche DESPUES: con el resultado de que esas pruebas se saltaban **tambien con la vista
    previa puesta**, justo en la corrida que existe para ejercitarlas. Medido el 2026-12-21: 118 mediciones de ocho
    archivos no se comprobaban en ninguna corrida.

    Como marca evaluada aqui, la garantia que el `skipif` queria dar queda intacta -sin un nucleo aceptado no corren-
    y ademas corren donde deben: en la corrida de certificacion.

    Nada de la capa de Fase 3 se importa hasta que la marca aparece: este archivo lo carga toda prueba del
    repositorio.
    """
    if request.node.get_closest_marker("lineage_gated") is not None:
        import runtime_shadow_evidence as _lineage

        if not _lineage.core_lineage_ok():
            verdict = _lineage.core_lineage_verdict()
            pytest.skip("the lineage gate refuses the active core "
                        f"({verdict['active_core']}: {verdict['status']}, failed {verdict['failed']}), which is the "
                        "declared state of an amendment under certification and not a defect: run with "
                        "MRS_CORE_CERTIFICATION_PREVIEW and the preview plugin")
    yield


@pytest.fixture(autouse=True)
def _pressure_grant_strict_marker(request):
    _GRANT_SEAM["strict"] = bool(request.node.get_closest_marker("strict_grant"))
    yield
    _GRANT_SEAM["strict"] = False


def onboarded(store, token):
    """A resident who has already been through the one-time account setup.

    Since 2026-09-23 the first thing a resident sees is the photograph
    agreement, before any encounter. That is deliberate and it is what a real
    first sign-in looks like, so a test that drives a resident *past* that
    point has to go through it the way a person would. Declining is the
    cheapest honest answer: it records the decision, stores nothing, and costs
    nothing.

    A test about the setup screen itself does not call this.
    """
    from resident_profile import ProfileStore
    ProfileStore(store).decline(token)
    return token


# PHASE2_AMENDMENT_1 -----------------------------------------------------------------------------------------------
#
# The certification preview is NOT here: this file is loaded by every test of the repository and reads nothing of
# the Phase-3 layer. The preview is an explicit pytest plugin (test_core_certification_preview.py) that a
# certification run names on its own command line. Only the marker those tests use is declared here.

def pytest_configure(config):
    config.addinivalue_line("markers", "strict_grant: P3-240, use the real runtime_pressure_grant.permits for every snapshot id (the test-only seam is off)")
    config.addinivalue_line("markers", "ordinary_configuration: P3-387 (FD-TONE-09), the process declares NO historical reconstruction: a superseded grant opens nothing")
    config.addinivalue_line("markers", "real_core_lineage: the test reads the real certified-core lineage, never "
                                       "the certification preview")
    config.addinivalue_line("markers", "lineage_gated: PHASE2_AMENDMENT_5, the test needs the lineage gate to accept "
                                       "the active core; the check runs at RUN time so a certification preview is "
                                       "honoured (a `skipif` mark is evaluated before the preview is installed)")
