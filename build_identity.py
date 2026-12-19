"""FD-CT-20: which build is deployed, readable without signing in and without saying anything else.

THE PROBLEM. A deployment can be checked by hand only by someone who can sign in, so "is the fix deployed?" could
not be answered from outside. The answer has to be visible before the password, which means it must say nothing a
stranger should not read.

WHAT IT SAYS. Two things, and nothing else:

* the declared version of the simulator, which is already in the page title;
* a **build fingerprint**: twelve hex characters, the digest of the source files this deployment is running.

WHAT IT CANNOT SAY. A digest is one-way: it carries no file name, no content, no author, no branch and no commit
message, and it cannot be turned back into any of them. Whoever holds the repository can compute the same twelve
characters from a checkout and see whether it matches; whoever does not holds twelve characters that mean nothing.

WHY NOT THE COMMIT. A commit identifier names a point in a private history and invites someone to look for it. The
fingerprint answers the only question that matters from outside -- "is this build the one I think it is?" -- and
answers nothing else.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent

#: What is hashed: the application's own Python sources. Deterministic and ordered, so the same code always gives
#: the same fingerprint, on any machine.
SOURCE_GLOBS = ("*.py", "clinical_core/*.py", "clinical_core/**/*.py", "contracts_v2/*.py")

#: How much of the digest is shown. Twelve hex characters: enough to tell builds apart, nothing to read into.
LENGTH = 12

_CACHED: dict = {}


def _sources() -> list:
    found = set()
    for pattern in SOURCE_GLOBS:
        found |= {path for path in ROOT.glob(pattern) if path.is_file()}
    return sorted(found, key=lambda path: str(path.relative_to(ROOT)))


def fingerprint() -> str:
    """The digest of this build's sources, computed once per process."""
    if "fingerprint" not in _CACHED:
        digest = hashlib.sha256()
        for path in _sources():
            digest.update(str(path.relative_to(ROOT)).encode("utf-8"))
            digest.update(b"\0")
            digest.update(hashlib.sha256(path.read_bytes()).digest())
        _CACHED["fingerprint"] = digest.hexdigest()[:LENGTH]
    return _CACHED["fingerprint"]


def version() -> str:
    """The declared version of the simulator, read from the application itself and never restated here."""
    if "version" not in _CACHED:
        import re
        text = (ROOT / "app.py").read_text(encoding="utf-8")
        found = re.search(r'^SIMULATOR_VERSION\s*=\s*"([^"]+)"', text, re.M)
        _CACHED["version"] = found.group(1) if found else "unknown"
    return _CACHED["version"]


def label() -> str:
    """One line for a screen that anyone can see: the version and the build, and nothing else."""
    return f"v{version()} · build {fingerprint()}"
