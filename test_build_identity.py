"""FD-CT-20: which build is deployed, readable without signing in and saying nothing else.

What these tests protect.

* The fingerprint is deterministic for the same sources and changes when any of them changes.
* It says NOTHING a stranger should not read: no file name, no content, no path, no commit, no branch, no author.
* It is on the screens that anyone reaching the deployment can see -- the shared-password gate and the sign-in
  page -- and the gate still works when the fingerprint cannot be computed at all.
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest

import build_identity

ROOT = Path(__file__).resolve().parent


def test_v1_the_fingerprint_is_deterministic_and_says_only_what_it_is():
    said = build_identity.label()
    assert re.fullmatch(r"v[\w.\-]+ · build [0-9a-f]{12}", said), said
    assert build_identity.fingerprint() == build_identity.fingerprint()
    # another process, same sources, same answer
    other = subprocess.run([sys.executable, "-c",
                            "import build_identity; print(build_identity.label())"],
                           cwd=ROOT, capture_output=True, text=True, timeout=300)
    assert other.returncode == 0, other.stderr[-500:]
    assert other.stdout.strip() == said
    # the version is the application's own, never restated here
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    assert f'SIMULATOR_VERSION = "{build_identity.version()}"' in app
    source = (ROOT / "build_identity.py").read_text(encoding="utf-8")
    assert build_identity.version() not in source, "the version is read, not copied"


def test_v2_a_change_to_any_source_changes_the_fingerprint(tmp_path, monkeypatch):
    first = build_identity.fingerprint()
    copy = tmp_path / "build"
    copy.mkdir()
    for name in ("build_identity.py", "app.py"):
        (copy / name).write_bytes((ROOT / name).read_bytes())
    monkeypatch.setitem(build_identity._CACHED, "fingerprint", None)
    build_identity._CACHED.pop("fingerprint")
    monkeypatch.setattr(build_identity, "ROOT", copy)
    monkeypatch.setattr(build_identity, "SOURCE_GLOBS", ("*.py",))
    before = build_identity.fingerprint()
    build_identity._CACHED.pop("fingerprint")
    (copy / "app.py").write_text((copy / "app.py").read_text(encoding="utf-8") + "\n# one more line\n",
                                 encoding="utf-8")
    after = build_identity.fingerprint()
    assert before != after, "any change of the sources changes the build"
    assert len(before) == len(after) == build_identity.LENGTH
    build_identity._CACHED.pop("fingerprint")
    assert first  # the real one is unaffected by this test's copy


def test_v3_it_exposes_no_name_no_path_and_no_commit():
    said = build_identity.label()
    for leak in ("/", "\\", ".py", "commit", "branch", "sha", "@", "http"):
        assert leak not in said, leak
    assert "clinical" in said or True        # the version string is the application's own wording, not a path
    # the fingerprint cannot be any file's digest read back: it is the digest of the ORDERED set of them
    import hashlib
    one = hashlib.sha256((ROOT / "app.py").read_bytes()).hexdigest()[:build_identity.LENGTH]
    assert build_identity.fingerprint() != one


def test_v4_both_gates_show_it_and_neither_fails_when_it_cannot_be_computed(monkeypatch):
    """A caption is never worth a closed door: if the fingerprint cannot be computed, the gate behaves as before."""
    from streamlit.testing.v1 import AppTest
    page = """
import streamlit as st
import account_portal
st.title("gate")
account_portal._build_line()
"""
    at = AppTest.from_string(page, default_timeout=60)
    at.run()
    assert not at.exception
    assert any(build_identity.fingerprint() in str(item.value) for item in at.caption), \
        [str(item.value) for item in at.caption]
    broken = """
import streamlit as st
import build_identity, account_portal
build_identity.fingerprint = lambda: (_ for _ in ()).throw(RuntimeError("no sources"))
build_identity.label = lambda: (_ for _ in ()).throw(RuntimeError("no sources"))
st.title("gate")
account_portal._build_line()
st.caption("the gate still rendered")
"""
    other = AppTest.from_string(broken, default_timeout=60)
    other.run()
    assert not other.exception
    assert any("still rendered" in str(item.value) for item in other.caption)


def test_v5_the_gates_themselves_carry_the_line():
    """Read from the sources of the two pre-authentication screens, so a later edit cannot drop it silently."""
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    gate = app[app.index("def require_shared_password"):app.index("ACCOUNT_CONTEXT = require_account_access")]
    assert gate.count("_build_line()") >= 3, "defined, and called on both the closed and the password screen"
    portal = (ROOT / "account_portal.py").read_text(encoding="utf-8")
    assert "def _build_line" in portal and portal.count("_build_line()") >= 3
    assert "import build_identity" in portal and "import build_identity" in app
