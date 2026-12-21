"""FD-CT-17: the three layers of the Management Trace, persisted so that none of them can rewrite another.

THE CONTRACT, in one line: the encounter's events are the evidence, a representation is one reading of them under
one version of the code, and an interpretation is one curriculum's reading of one representation. Each layer is
written ONCE and never edited; a newer reading is a SUCCESSOR of the older one, never a correction of it.

    A · evidence         the attempt's own ``management_trace`` events. Not stored here: they belong to the
                         attempt, and this module only reads them.
    B · representation   ``clinical_management_trace_v1`` as this code produced it, with the digest of the events
                         it read and the version that read them. One row per (attempt, version).
    C · interpretation   ``curricular_view_v1`` for one framework, bound to the representation it read by that
                         representation's own digest. One row per (attempt, framework, framework version, trace).

WHAT THIS GUARANTEES.

* **Reproducible.** A representation is a pure function of the events and of the code version, so storing it adds
  no new truth: it only remembers which reading was in front of whoever read it.
* **Idempotent.** Writing the same reading again returns the stored one. It is never written twice, and a second
  write that would produce OTHER bytes under the same version is refused as the defect it would be, not applied.
* **Compatible with historical encounters.** An attempt stored before this contract existed has no representation;
  it gets its first one when someone asks for it, bound to its own events, and nothing about the attempt changes.
* **A code update never overwrites.** A new version writes a NEW row that names the previous one. The old row
  stays readable for ever, which is the whole point: the reading a faculty member assessed against is still there.

WHAT IT IS NOT. No assessment, no score, no credit. Reading or writing here changes no attempt, no objective and
no rubric. Retention is deliberately NOT implemented: how long these rows are kept is an institutional policy
(FD-CT-19), and this module keeps them all until that policy exists.
"""
from __future__ import annotations

import json
import time
import uuid
from typing import Any, Mapping

import clinical_trace as ct
from account_store import AccountError

#: The biggest a stored reading may be, in bytes of JSON. A record of an encounter is small; a runaway one is a
#: defect, and a store is not the place to discover it.
MAX_BYTES = 2_000_000

#: Who may read. A resident reads their own; faculty and admin read the ones they may already open.
READERS = {"resident", "faculty", "admin"}

#: Why an attempt has no representation yet. Said in these words so a caller never has to guess.
NOT_FINALIZED = ("This encounter is not finalized: its evidence is not final yet, so no representation of it is "
                 "stored.")
NO_EVENTS = "This encounter recorded no decision, so there is nothing to represent."
UNREADABLE = "The stored events of this encounter cannot be read as a Management Trace."
CONFLICT = ("A representation of this encounter under this version is already stored with other content. The same "
            "events and the same version must give the same record: this is a defect, not an update.")


class TraceStoreError(AccountError):
    """Why a representation or an interpretation cannot be stored or read."""


def _finalized(record: Mapping) -> bool:
    """Only a finalized encounter has final evidence: an incomplete or abandoned one is left alone."""
    session = dict((dict(record or {}).get("payload") or {}).get("session") or {})
    return dict(record or {}).get("status") == "completed" and session.get("review_completed") is True


class ClinicalTraceStore:
    """The store of layers B and C. Layer A stays where it is."""

    def __init__(self, accounts):
        self.accounts = accounts
        self._execute = accounts._execute
        if not accounts.schema_ready("clinical_trace_store"):
            with accounts._transaction(write=True) as connection:
                self._execute(connection, """CREATE TABLE IF NOT EXISTS mrs_trace_representations (
                    id TEXT PRIMARY KEY,
                    attempt_id TEXT NOT NULL REFERENCES mrs_attempts(id),
                    schema_name TEXT NOT NULL,
                    version TEXT NOT NULL,
                    events_digest TEXT NOT NULL,
                    trace_digest TEXT NOT NULL,
                    supersedes_version TEXT,
                    supersedes_trace_digest TEXT,
                    created_at BIGINT NOT NULL,
                    creator_user_id TEXT NOT NULL REFERENCES mrs_users(id),
                    record_json TEXT NOT NULL,
                    UNIQUE (attempt_id, version)
                )""")
                self._execute(connection, """CREATE INDEX IF NOT EXISTS mrs_trace_representation_order
                    ON mrs_trace_representations(attempt_id, created_at, id)""")
                self._execute(connection, """CREATE TABLE IF NOT EXISTS mrs_trace_interpretations (
                    id TEXT PRIMARY KEY,
                    attempt_id TEXT NOT NULL REFERENCES mrs_attempts(id),
                    framework_id TEXT NOT NULL,
                    framework_version TEXT NOT NULL,
                    trace_digest TEXT NOT NULL,
                    view_digest TEXT NOT NULL,
                    created_at BIGINT NOT NULL,
                    creator_user_id TEXT NOT NULL REFERENCES mrs_users(id),
                    view_json TEXT NOT NULL,
                    UNIQUE (attempt_id, framework_id, framework_version, trace_digest)
                )""")
                self._execute(connection, """CREATE INDEX IF NOT EXISTS mrs_trace_interpretation_order
                    ON mrs_trace_interpretations(attempt_id, created_at, id)""")
            accounts.mark_schema_ready("clinical_trace_store")

    # -- reading the attempt ---------------------------------------------------------------------------------
    def _attempt(self, connection, actor, attempt_id):
        if not isinstance(attempt_id, str) or not attempt_id or len(attempt_id) > 200:
            raise TraceStoreError("Choose a finalized encounter.")
        row = self._execute(connection, """SELECT a.*, u.username FROM mrs_attempts a
            JOIN mrs_users u ON u.id = a.user_id WHERE a.id = ?""", (attempt_id,)).fetchone()
        if row is None or (actor["role"] == "resident" and row["user_id"] != actor["id"]):
            raise TraceStoreError("This encounter is not available to your account.")
        return self.accounts._attempt(row)

    def _trace_of(self, record):
        import clinical_trace_view as view
        events = view.events_of(record)
        if not _finalized(record):
            raise TraceStoreError(NOT_FINALIZED)
        if not events:
            raise TraceStoreError(NO_EVENTS)
        trace = view.trace_of(record)
        if trace is None:
            raise TraceStoreError(UNREADABLE)
        return trace

    # -- layer B ---------------------------------------------------------------------------------------------
    def representations(self, token, attempt_id) -> list:
        """Every stored representation of this encounter, oldest first. Nothing is hidden and nothing is merged."""
        with self.accounts._transaction() as connection:
            actor = self.accounts._actor(connection, token, READERS)
            self._attempt(connection, actor, attempt_id)
            rows = self._execute(connection, """SELECT * FROM mrs_trace_representations
                WHERE attempt_id = ? ORDER BY created_at, id""", (attempt_id,)).fetchall()
        return [self._representation(row) for row in rows]

    def _representation(self, row) -> dict:
        return {"attempt_id": row["attempt_id"], "schema": row["schema_name"], "version": row["version"],
                "events_digest": row["events_digest"], "trace_digest": row["trace_digest"],
                "supersedes": ({"version": row["supersedes_version"],
                                "trace_digest": row["supersedes_trace_digest"]}
                               if row["supersedes_version"] else None),
                "created_at": row["created_at"], "record": json.loads(row["record_json"])}

    def record(self, token, attempt_id) -> dict:
        """Store the representation of this encounter under the CURRENT version, or return the stored one.

        Idempotent: the same events under the same version give the same bytes, so a second call returns what is
        there. A newer version writes a new row naming the previous one. Nothing is ever edited.
        """
        with self.accounts._transaction(write=True) as connection:
            actor = self.accounts._actor(connection, token, READERS)
            record = self._attempt(connection, actor, attempt_id)
            trace = self._trace_of(record)
            identity = ct.representation(trace)
            stored = self._execute(connection, """SELECT * FROM mrs_trace_representations
                WHERE attempt_id = ? AND version = ?""", (attempt_id, identity["version"])).fetchone()
            if stored is not None:
                if stored["trace_digest"] != identity["trace_digest"]:
                    raise TraceStoreError(CONFLICT)
                return self._representation(stored)
            previous = self._execute(connection, """SELECT version, trace_digest FROM mrs_trace_representations
                WHERE attempt_id = ? ORDER BY created_at DESC, id DESC LIMIT 1""", (attempt_id,)).fetchone()
            encoded = json.dumps(trace, ensure_ascii=False, allow_nan=False, sort_keys=True)
            if len(encoded.encode("utf-8")) > MAX_BYTES:
                raise TraceStoreError("This record is too large to store.")
            identifier = f"{time.time_ns():020d}_{uuid.uuid4().hex}"
            self._execute(connection, """INSERT INTO mrs_trace_representations
                (id, attempt_id, schema_name, version, events_digest, trace_digest, supersedes_version,
                 supersedes_trace_digest, created_at, creator_user_id, record_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (identifier, attempt_id, identity["schema"], identity["version"], identity["events_digest"],
                 identity["trace_digest"], previous["version"] if previous else None,
                 previous["trace_digest"] if previous else None, int(time.time()), actor["id"], encoded))
            row = self._execute(connection, "SELECT * FROM mrs_trace_representations WHERE id = ?",
                                (identifier,)).fetchone()
            return self._representation(row)

    def for_this_encounter(self, token, attempt_id) -> dict | None:
        """The stored representation that was computed from THIS encounter's events, or None.

        A representation whose ``events_digest`` is not the attempt's own is not shown: it is a reading of other
        evidence, whatever else it says. The caller then decides whether to read the encounter live.
        """
        import clinical_trace_view as view
        with self.accounts._transaction() as connection:
            actor = self.accounts._actor(connection, token, READERS)
            record = self._attempt(connection, actor, attempt_id)
            rows = self._execute(connection, """SELECT * FROM mrs_trace_representations
                WHERE attempt_id = ? ORDER BY created_at DESC, id DESC""", (attempt_id,)).fetchall()
        digest = ct.digest([dict(event) for event in view.events_of(record)])
        for row in rows:
            if row["events_digest"] == digest:
                return self._representation(row)
        return None

    # -- layer C ---------------------------------------------------------------------------------------------
    def interpretations(self, token, attempt_id) -> list:
        with self.accounts._transaction() as connection:
            actor = self.accounts._actor(connection, token, READERS)
            self._attempt(connection, actor, attempt_id)
            rows = self._execute(connection, """SELECT * FROM mrs_trace_interpretations
                WHERE attempt_id = ? ORDER BY created_at, id""", (attempt_id,)).fetchall()
        return [self._interpretation(row) for row in rows]

    def _interpretation(self, row) -> dict:
        return {"attempt_id": row["attempt_id"], "framework_id": row["framework_id"],
                "framework_version": row["framework_version"], "trace_digest": row["trace_digest"],
                "view_digest": row["view_digest"], "created_at": row["created_at"],
                "view": json.loads(row["view_json"])}

    def interpret(self, token, attempt_id, framework, *, framework_version: str = "") -> dict:
        """Store one curriculum's reading of the STORED representation of this encounter.

        Bound to that representation by its own digest: an interpretation of a reading that is not stored is not
        stored either, because it could not be shown beside anything afterwards. Idempotent in the same way.
        """
        import curricular_sources as cs
        # Fail closed BEFORE anything is written: a framework whose curricular document nobody verified -- or that
        # claims a document and does not say -- may not read a real encounter's evidence, and this is where a real
        # encounter's reading becomes persisted evidence beside the attempt (FD-CT-21, hardened 2026-12-21).
        if not cs.may_read_evidence(framework):
            raise TraceStoreError(cs.why_it_may_not_read(framework))
        version = str(framework_version or (dict(getattr(framework, "source", {}) or {}).get("version") or "0"))
        with self.accounts._transaction(write=True) as connection:
            actor = self.accounts._actor(connection, token, READERS)
            record = self._attempt(connection, actor, attempt_id)
            trace = self._trace_of(record)
            stored = self._execute(connection, """SELECT * FROM mrs_trace_representations
                WHERE attempt_id = ? AND trace_digest = ?""",
                (attempt_id, trace["trace_digest"])).fetchone()
            if stored is None:
                raise TraceStoreError("Store the representation of this encounter before interpreting it.")
            view = cs.read(trace, framework)
            found = self._execute(connection, """SELECT * FROM mrs_trace_interpretations
                WHERE attempt_id = ? AND framework_id = ? AND framework_version = ? AND trace_digest = ?""",
                (attempt_id, framework.id, version, trace["trace_digest"])).fetchone()
            if found is not None:
                if found["view_digest"] != view["view_digest"]:
                    raise TraceStoreError("A reading of this record by this framework version is already stored "
                                          "with other content. This is a defect, not an update.")
                return self._interpretation(found)
            encoded = json.dumps(view, ensure_ascii=False, allow_nan=False, sort_keys=True)
            if len(encoded.encode("utf-8")) > MAX_BYTES:
                raise TraceStoreError("This reading is too large to store.")
            identifier = f"{time.time_ns():020d}_{uuid.uuid4().hex}"
            self._execute(connection, """INSERT INTO mrs_trace_interpretations
                (id, attempt_id, framework_id, framework_version, trace_digest, view_digest, created_at,
                 creator_user_id, view_json) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (identifier, attempt_id, framework.id, version, trace["trace_digest"], view["view_digest"],
                 int(time.time()), actor["id"], encoded))
            row = self._execute(connection, "SELECT * FROM mrs_trace_interpretations WHERE id = ?",
                                (identifier,)).fetchone()
            return self._interpretation(row)


def stored_or_live(store, token, record) -> dict:
    """What a screen shows for one encounter: the stored reading of its own events, the live one, or both.

    * ``stored`` -- the representation computed from these events, when one was kept;
    * ``live`` -- the reading of the code of the day, always computable;
    * ``successor`` -- true when the live reading is a NEWER representation of the same evidence, in which case the
      stored one is what someone read before and the live one is offered BESIDE it, never in its place.
    """
    import clinical_trace_view as view
    live = view.trace_of(record)
    kept = None
    try:
        kept = store.for_this_encounter(token, dict(record).get("id"))
    except AccountError:
        kept = None
    if kept is None:
        return {"stored": None, "live": live, "successor": False}
    successor = bool(live and live["trace_digest"] != kept["trace_digest"])
    return {"stored": kept, "live": live, "successor": successor}
