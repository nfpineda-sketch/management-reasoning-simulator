"""Accounts and encounter persistence for the optional curriculum deployment.

PostgreSQL is required for hosted use. SQLite is an explicit local development
option; never place a Cloud database on Streamlit's ephemeral filesystem.
All authorization is checked against the database on every operation. The
store represents one teaching cohort; faculty may read that cohort's attempts.
"""
from __future__ import annotations

from contextlib import contextmanager
from functools import lru_cache
import hashlib
import hmac
import json
import logging
from pathlib import Path
import re
import secrets
import sqlite3
import time
import traceback
from typing import Any
import uuid


class AccountError(Exception):
    """An intentionally non-sensitive message safe to display to the user."""


class AccountLocked(AccountError):
    """The sign-in throttle refused the attempt, whatever the credentials were.

    A subclass, so every existing ``except AccountError`` keeps working. It is
    separate only so the sign-in screen can say "wait" instead of "check your
    credentials", which is the difference between a solvable wait and a user
    retyping a password that was never the problem. Saying so reveals nothing:
    the throttle counts attempts against the submitted name whether or not an
    account bears it.
    """


PASSWORD_ROUNDS = 600_000
_LOG = logging.getLogger(__name__)
ROLES = frozenset({"resident", "faculty", "admin"})
ATTEMPT_STATUSES = frozenset({"active", "completed", "abandoned"})
_SCHEMA_LOCK = 731093218


@lru_cache(maxsize=8)
def _postgres_pool(url: str):
    """One small process-wide pool per PostgreSQL URL.

    Streamlit reruns perform several short account/encounter transactions. Reusing
    client connections avoids paying TCP/TLS/authentication setup for every
    transaction while preserving one transaction per store operation. Prepared
    statements stay disabled because hosted deployments use transaction pooling.
    """
    try:
        from psycopg.rows import dict_row
        from psycopg_pool import ConnectionPool
    except ImportError:
        raise AccountError("The PostgreSQL connection pool is not installed.") from None
    return ConnectionPool(
        conninfo=url,
        min_size=0,
        max_size=8,
        timeout=10,
        open=True,
        # By default psycopg_pool does not validate an idle connection before
        # checkout. Hosted connections can be closed underneath a warm Streamlit
        # process; validate the connection before account/session work receives it.
        check=ConnectionPool.check_connection,
        kwargs={"row_factory": dict_row, "connect_timeout": 10, "prepare_threshold": None},
    )


def _password_valid(password: str) -> bool:
    return isinstance(password, str) and 12 <= len(password) <= 1024


def hash_password(password: str) -> str:
    """Produce a salted hash for local setup or an administrator secret."""
    if not _password_valid(password):
        raise AccountError("Use a password between 12 and 1,024 characters.")
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), PASSWORD_ROUNDS
    ).hex()
    return f"pbkdf2_sha256${PASSWORD_ROUNDS}${salt}${digest}"


def describe_password_hash(value: str) -> str | None:
    """Why this encoded hash is unusable, in words an administrator can act on.

    A deployment sets the bootstrap hash by hand, and "invalid" tells whoever
    pasted it nothing. This says which part is wrong without ever repeating the
    hash, so it is safe to log and to print.
    """
    if not isinstance(value, str) or not value.strip():
        return "it is empty or unset."
    if value != value.strip():
        return "it has whitespace around it."
    if value != value.strip('"').strip("'"):
        return "it is wrapped in quotes. TOML supplies those; the value itself must not."
    if any(character.isspace() for character in value):
        return "it contains a space or a line break, so it was wrapped when copied. It has to be one unbroken line."
    parts = value.split("$")
    if len(parts) != 4:
        return (f"it has {len(parts)} part(s) separated by $, and a hash has four. "
                "This looks like a placeholder rather than a generated hash.")
    algorithm, rounds, salt, digest = parts
    if algorithm != "pbkdf2_sha256":
        return f"its algorithm reads {algorithm!r}; it has to be pbkdf2_sha256."
    try:
        rounds = int(rounds)
    except ValueError:
        return "its rounds field is not a number."
    if not PASSWORD_ROUNDS <= rounds <= 2_000_000:
        return (f"it was made with {rounds} rounds and this build requires between "
                f"{PASSWORD_ROUNDS} and 2000000. Generate it again with this checkout.")
    for name, part, length in (("salt", salt, 16), ("digest", digest, 32)):
        try:
            if len(bytes.fromhex(part)) != length:
                return f"its {name} is {len(part)} characters long; it has to be {length * 2} hexadecimal characters."
        except ValueError:
            return f"its {name} is not hexadecimal, so the value was altered on the way here."
    return None


def _valid_password_hash(value: str) -> bool:
    return describe_password_hash(value) is None


def _verify_password(password: str, encoded: str | None) -> bool:
    # Unknown accounts take the same KDF path; no password/token is logged.
    if not isinstance(password, str) or len(password) > 1024:
        password = ""
    valid = _valid_password_hash(encoded)
    if valid:
        _, rounds, salt, expected = encoded.split("$")
    else:
        rounds, salt, expected = PASSWORD_ROUNDS, "00" * 16, "00" * 32
    actual = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), int(rounds)
    ).hex()
    return valid and hmac.compare_digest(actual, expected)


def _username(value: str) -> str:
    if not isinstance(value, str):
        raise AccountError("Use 3–80 letters, numbers, or . _ @ + - for the username.")
    result = value.strip().lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9._@+\-]{2,79}", result):
        raise AccountError("Use 3–80 letters, numbers, or . _ @ + - for the username.")
    return result


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _json(value: Any, max_bytes: int = 5_000_000) -> str:
    if not isinstance(value, dict):
        raise AccountError("An encounter record must be an object.")
    try:
        encoded = json.dumps(value, ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError, OverflowError):
        raise AccountError("The encounter record contains unsupported values.") from None
    if len(encoded.encode("utf-8")) > max_bytes:
        raise AccountError("The encounter record is too large to save.")
    return encoded


def _enrollment(role: str, training_year: int | None) -> tuple[str, int | None]:
    if role not in ROLES:
        raise AccountError("Choose a valid account role.")
    if training_year is not None and (
        isinstance(training_year, bool)
        or not isinstance(training_year, int)
        or training_year not in (1, 2, 3)
    ):
        raise AccountError("The training year must be 1, 2, or 3.")
    if role == "resident" and training_year is None:
        raise AccountError("A resident needs a training year.")
    return role, training_year if role == "resident" else None


class AccountStore:
    """A transactional store with opaque sessions and one-use invitations.

    Args:
        url: PostgreSQL DSN, or ``sqlite:////absolute/path/accounts.sqlite3``.
        allow_sqlite: Must be explicitly true for local SQLite development.
        session_hours: Absolute login lifetime (1–168 hours), not sliding.
    """

    def __init__(self, url: str, allow_sqlite: bool = False, session_hours: int = 12):
        if not isinstance(url, str) or not url:
            raise AccountError("The account database has not been configured.")
        if not isinstance(session_hours, int) or not 1 <= session_hours <= 168:
            raise AccountError("The account session lifetime is invalid.")
        self._url = url
        self._session_seconds = session_hours * 3600
        self._sqlite = url.startswith("sqlite:///")
        if self._sqlite:
            if not allow_sqlite:
                raise AccountError("SQLite is available only in explicit local development mode.")
            self._path = Path(url[len("sqlite:///"):])
            if not self._path.is_absolute():
                raise AccountError("The local database needs an absolute filesystem path.")
            try:
                self._path.parent.mkdir(parents=True, exist_ok=True)
                # A new or emptied file at a path this process used before (a
                # local check that starts from a clean database) has none of the
                # tables the stores remember creating there.
                if not self._path.exists() or self._path.stat().st_size == 0:
                    AccountStore._SCHEMA_READY = {key for key in AccountStore._SCHEMA_READY if key[0] != url}
                # Create privately before SQLite opens it. Existing files are
                # not truncated, and credentials never appear in this file name.
                self._path.touch(mode=0o600, exist_ok=True)
                self._path.chmod(0o600)
            except OSError:
                raise AccountError("The local account database could not be opened.") from None
        elif not url.startswith(("postgres://", "postgresql://")):
            raise AccountError("Hosted accounts require a PostgreSQL database URL.")
        self._initialize()

    def _connect(self):
        if self._sqlite:
            connection = sqlite3.connect(str(self._path), timeout=15)
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("PRAGMA busy_timeout = 15000")
            return connection
        try:
            import psycopg
            from psycopg.rows import dict_row
        except ImportError:
            raise AccountError("The PostgreSQL account driver is not installed.") from None
        return psycopg.connect(self._url, row_factory=dict_row, connect_timeout=10)

    def _execute(self, connection, sql: str, parameters: tuple = ()):
        return connection.execute(sql if self._sqlite else sql.replace("?", "%s"), parameters)

    # The stores whose tables this process has already created or migrated, per
    # database. A Streamlit rerun builds each store again, and a "CREATE TABLE IF
    # NOT EXISTS" is still a round trip to a remote database: six of the twenty-one
    # transactions of one change in the faculty page were these (2026-09-26).
    _SCHEMA_READY = set()

    def schema_ready(self, name: str) -> bool:
        """Whether ``name``'s tables were created or migrated by this process for this database."""
        return (self._url, name) in AccountStore._SCHEMA_READY

    def mark_schema_ready(self, name: str) -> None:
        AccountStore._SCHEMA_READY.add((self._url, name))

    @classmethod
    def forget_schemas(cls) -> None:
        """What a new process does: every store checks and migrates its tables again.

        For a test that rewrites a schema under a running process, as an older
        version of the application would have left it.
        """
        cls._SCHEMA_READY.clear()

    @contextmanager
    def _borrow_connection(self):
        """Borrow one connection for one store operation."""
        if self._sqlite:
            connection = self._connect()
            try:
                yield connection
            finally:
                connection.close()
            return
        with _postgres_pool(self._url).connection(timeout=10) as connection:
            yield connection

    @staticmethod
    def _rollback_quietly(connection) -> None:
        """Best-effort rollback that never replaces the error shown to the caller."""
        if connection is None:
            return
        try:
            connection.rollback()
        except Exception as rollback_error:
            # A dropped PostgreSQL connection can fail again while rolling back.
            # Log only the exception class and location; never the driver message,
            # which can contain connection or SQL details.
            _LOG.error("Account store rollback failed: %s at %s",
                       type(rollback_error).__name__, _raised_at(rollback_error))

    @contextmanager
    def _transaction(self, write: bool = False):
        connection = None
        try:
            with self._borrow_connection() as connection:
                try:
                    if self._sqlite:
                        connection.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                    elif write:
                        # Serializes bootstrap, invite consumption and attempt creation
                        # across workers. The lock is released at transaction end.
                        self._execute(connection, "SELECT pg_advisory_xact_lock(?)", (_SCHEMA_LOCK,))
                    yield connection
                    connection.commit()
                except AccountError:
                    self._rollback_quietly(connection)
                    raise
                except Exception as error:
                    self._rollback_quietly(connection)
                    # Driver exceptions can contain hostnames, usernames or SQL data, so the page
                    # gets a generic message. The server log gets the error's class and where it
                    # was raised -- never its message -- so that a programming error is not
                    # mistaken for an outage and leaves a trace (I-F10, cycle 10).
                    _LOG.error("Account store transaction failed: %s at %s",
                               type(error).__name__, _raised_at(error))
                    raise AccountError(
                        "The account database is temporarily unavailable. Please try again."
                    ) from None
        except AccountError:
            raise
        except Exception as error:
            # Connection acquisition/release sits outside the inner transaction body.
            # Sanitize failures here too, so pool/driver details never reach the page.
            _LOG.error("Account store connection failed: %s at %s",
                       type(error).__name__, _raised_at(error))
            raise AccountError(
                "The account database is temporarily unavailable. Please try again."
            ) from None

    def _initialize(self):
        statements = [
            """CREATE TABLE IF NOT EXISTS mrs_users (
                id TEXT PRIMARY KEY, username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL, role TEXT NOT NULL
                    CHECK (role IN ('resident','faculty','admin')),
                training_year INTEGER, active INTEGER NOT NULL DEFAULT 1,
                created_at BIGINT NOT NULL,
                CHECK (active IN (0,1)),
                CHECK ((role = 'resident' AND training_year IN (1,2,3))
                    OR (role != 'resident' AND training_year IS NULL))
            )""",
            """CREATE TABLE IF NOT EXISTS mrs_sessions (
                token_hash TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES mrs_users(id) ON DELETE CASCADE,
                created_at BIGINT NOT NULL, expires_at BIGINT NOT NULL
            )""",
            """CREATE TABLE IF NOT EXISTS mrs_login_attempts (
                bucket TEXT PRIMARY KEY, failures INTEGER NOT NULL,
                started_at BIGINT NOT NULL
            )""",
            """CREATE TABLE IF NOT EXISTS mrs_invites (
                code_hash TEXT PRIMARY KEY, role TEXT NOT NULL,
                training_year INTEGER,
                created_by TEXT NOT NULL REFERENCES mrs_users(id),
                created_at BIGINT NOT NULL, expires_at BIGINT NOT NULL,
                used_by TEXT REFERENCES mrs_users(id)
            )""",
            """CREATE TABLE IF NOT EXISTS mrs_attempts (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES mrs_users(id),
                challenge_id TEXT NOT NULL, encounter_json TEXT NOT NULL,
                payload_json TEXT NOT NULL, status TEXT NOT NULL,
                is_sandbox INTEGER NOT NULL,
                created_at BIGINT NOT NULL, updated_at BIGINT NOT NULL,
                revision INTEGER NOT NULL DEFAULT 0,
                CHECK (status IN ('active','completed','abandoned')),
                CHECK (is_sandbox IN (0,1))
            )""",
            """CREATE TABLE IF NOT EXISTS mrs_generation_failures (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES mrs_users(id),
                diagnostic_json TEXT NOT NULL, created_at BIGINT NOT NULL
            )""",
            # Who changed an account's status, role or year, and when (TD-44, §154EI;
            # cycle 10). Append-only: a row is never updated or deleted, and only an
            # administrator reads it.
            """CREATE TABLE IF NOT EXISTS mrs_account_changes (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL REFERENCES mrs_users(id),
                actor_id TEXT NOT NULL REFERENCES mrs_users(id),
                changes_json TEXT NOT NULL,
                created_at BIGINT NOT NULL
            )""",
            "CREATE INDEX IF NOT EXISTS mrs_sessions_user ON mrs_sessions(user_id)",
            "CREATE INDEX IF NOT EXISTS mrs_attempts_user ON mrs_attempts(user_id, updated_at)",
            "CREATE INDEX IF NOT EXISTS mrs_account_changes_user ON mrs_account_changes(user_id, created_at)",
            # mrs_active_resident_attempt: created by store_integrity.enforce below, so that an
            # older database holding two active encounters of one resident still opens (cycle 10).
        ]
        with self._transaction(write=True) as connection:
            for statement in statements:
                self._execute(connection, statement)
            import store_integrity
            store_integrity.enforce(self._execute, connection, "mrs_active_resident_attempt")
            if self._sqlite:
                columns = {row["name"] for row in self._execute(connection, "PRAGMA table_info(mrs_attempts)").fetchall()}
            else:
                columns = {row["column_name"] for row in self._execute(connection,
                    "SELECT column_name FROM information_schema.columns WHERE table_schema = current_schema() AND table_name = 'mrs_attempts'").fetchall()}
            if "revision" not in columns:
                self._execute(connection, "ALTER TABLE mrs_attempts ADD COLUMN revision INTEGER NOT NULL DEFAULT 0")

    @staticmethod
    def _public_user(row) -> dict:
        return {
            "id": row["id"], "username": row["username"], "role": row["role"],
            "training_year": row["training_year"], "active": bool(row["active"]),
            "created_at": row["created_at"],
        }

    def _actor(self, connection, token: str, roles=None) -> dict:
        if not isinstance(token, str) or len(token) > 200:
            raise AccountError("Please sign in again.")
        row = self._execute(connection, """SELECT u.* FROM mrs_sessions s
            JOIN mrs_users u ON u.id = s.user_id
            WHERE s.token_hash = ? AND s.expires_at > ? AND u.active = 1""",
            (_digest(token), int(time.time()))).fetchone()
        if row is None:
            raise AccountError("Please sign in again.")
        actor = self._public_user(row)
        if roles is not None and actor["role"] not in roles:
            raise AccountError("Your account does not have permission for this action.")
        return actor

    def _new_session(self, connection, user_id: str) -> str:
        now = int(time.time())
        token = secrets.token_urlsafe(32)
        self._execute(connection, "DELETE FROM mrs_sessions WHERE expires_at <= ?", (now,))
        self._execute(connection, "INSERT INTO mrs_sessions VALUES (?, ?, ?, ?)",
            (_digest(token), user_id, now, now + self._session_seconds))
        return token

    def bootstrap_admin(self, username: str, password_hash: str) -> bool:
        """Create the first administrator; never reset or replace an account.

        Return false when any administrator already exists (even disabled).
        This method belongs to trusted deployment setup, never the signup UI.
        """
        username = _username(username)
        with self._transaction(write=True) as connection:
            if self._execute(connection, "SELECT id FROM mrs_users WHERE role = 'admin' LIMIT 1").fetchone():
                return False
            # Judged only once it is needed. A deployment whose administrator
            # already exists must not be closed by a bootstrap secret nobody
            # is going to use.
            complaint = describe_password_hash(password_hash)
            if complaint:
                raise AccountError(f"The administrator password hash is unusable: {complaint}")
            if self._execute(connection, "SELECT id FROM mrs_users WHERE username = ?", (username,)).fetchone():
                raise AccountError("That username is already registered.")
            self._execute(connection, "INSERT INTO mrs_users VALUES (?, ?, ?, 'admin', NULL, 1, ?)",
                (uuid.uuid4().hex, username, password_hash, int(time.time())))
            return True

    def authenticate(self, username: str, password: str) -> str:
        try:
            username = _username(username)
        except AccountError:
            username = "__invalid_username__"
        now = int(time.time())
        bucket = _digest(username)
        error = None
        token = None
        with self._transaction(write=True) as connection:
            row = self._execute(connection, "SELECT * FROM mrs_login_attempts WHERE bucket = ?", (bucket,)).fetchone()
            if row and now - row["started_at"] < 900 and row["failures"] >= 5:
                minutes = max(1, (900 - (now - row["started_at"]) + 59) // 60)
                raise AccountLocked(
                    f"Too many sign-in attempts. Try again in {minutes} minute(s)."
                )
            started_at = row["started_at"] if row and now - row["started_at"] < 900 else now
            failures = row["failures"] if row and now - row["started_at"] < 900 else 0
            user = self._execute(connection, "SELECT * FROM mrs_users WHERE username = ?", (username,)).fetchone()
            valid = _verify_password(password, user["password_hash"] if user else None)
            if user is None or not valid or not user["active"]:
                self._execute(connection, """INSERT INTO mrs_login_attempts VALUES (?, ?, ?)
                    ON CONFLICT(bucket) DO UPDATE SET failures = excluded.failures,
                    started_at = excluded.started_at""", (bucket, failures + 1, started_at))
                # Commit the throttle before raising. Raising inside this block
                # would roll back the failed-login evidence.
                error = "The username or password is incorrect, or the account is unavailable."
            else:
                self._execute(connection, "DELETE FROM mrs_login_attempts WHERE bucket = ?", (bucket,))
                token = self._new_session(connection, user["id"])
        if error:
            raise AccountError(error)
        return token

    def get_user(self, token: str) -> dict | None:
        with self._transaction() as connection:
            try:
                return self._actor(connection, token)
            except AccountError:
                return None

    def logout(self, token: str):
        if not isinstance(token, str):
            return
        with self._transaction(write=True) as connection:
            self._execute(connection, "DELETE FROM mrs_sessions WHERE token_hash = ?", (_digest(token),))

    def revoke_session(self, token: str):
        """Alias used by the Streamlit sign-out portal."""
        self.logout(token)

    def create_invite(self, token: str, role: str, training_year: int | None = None) -> str:
        role, training_year = _enrollment(role, training_year)
        code = secrets.token_urlsafe(24)
        now = int(time.time())
        with self._transaction(write=True) as connection:
            actor = self._actor(connection, token, {"admin"})
            self._execute(connection, "INSERT INTO mrs_invites VALUES (?, ?, ?, ?, ?, ?, NULL)",
                (_digest(code), role, training_year, actor["id"], now, now + 7 * 86400))
        return code

    def register(self, username: str, password: str, invite_code: str) -> str:
        username = _username(username)
        if not isinstance(invite_code, str) or len(invite_code) > 200:
            raise AccountError("The invitation is invalid, expired, or already used.")
        if not _password_valid(password):
            raise AccountError("Use a password between 12 and 1,024 characters.")
        with self._transaction(write=True) as connection:
            invite = self._execute(connection, """SELECT * FROM mrs_invites
                WHERE code_hash = ? AND used_by IS NULL AND expires_at > ?""",
                (_digest(invite_code.strip()), int(time.time()))).fetchone()
            if invite is None:
                raise AccountError("The invitation is invalid, expired, or already used.")
            if self._execute(connection, "SELECT id FROM mrs_users WHERE username = ?", (username,)).fetchone():
                raise AccountError("That username is already registered.")
            user_id = uuid.uuid4().hex
            self._execute(connection, "INSERT INTO mrs_users VALUES (?, ?, ?, ?, ?, 1, ?)",
                (user_id, username, hash_password(password), invite["role"], invite["training_year"], int(time.time())))
            self._execute(connection, "UPDATE mrs_invites SET used_by = ? WHERE code_hash = ? AND used_by IS NULL",
                (user_id, _digest(invite_code.strip())))
            return self._new_session(connection, user_id)

    def list_users(self, token: str) -> list[dict]:
        with self._transaction() as connection:
            self._actor(connection, token, {"admin"})
            return [self._public_user(row) for row in self._execute(connection,
                "SELECT * FROM mrs_users ORDER BY username").fetchall()]

    def update_user(self, token: str, user_id: str, role: str | None = None,
                    training_year: int | None = None, active: bool | None = None):
        with self._transaction(write=True) as connection:
            actor = self._actor(connection, token, {"admin"})
            row = self._execute(connection, "SELECT * FROM mrs_users WHERE id = ?", (user_id,)).fetchone()
            if row is None:
                raise AccountError("The account was not found.")
            new_role = row["role"] if role is None else role
            new_year = row["training_year"] if training_year is None else training_year
            new_role, new_year = _enrollment(new_role, new_year)
            if active is not None and not isinstance(active, bool):
                raise AccountError("The account status is invalid.")
            new_active = bool(row["active"]) if active is None else active
            if row["role"] == "admin" and row["active"] and (new_role != "admin" or not new_active):
                remaining = self._execute(connection,
                    "SELECT COUNT(*) AS n FROM mrs_users WHERE role = 'admin' AND active = 1 AND id != ?",
                    (user_id,)).fetchone()["n"]
                if not remaining:
                    raise AccountError("Keep at least one active administrator.")
            self._execute(connection, "UPDATE mrs_users SET role = ?, training_year = ?, active = ? WHERE id = ?",
                (new_role, new_year, int(new_active), user_id))
            before = {"active": bool(row["active"]), "role": row["role"], "training_year": row["training_year"]}
            after = {"active": new_active, "role": new_role, "training_year": new_year}
            changes = {field: [before[field], after[field]] for field in before if before[field] != after[field]}
            if changes:
                self._execute(connection, "DELETE FROM mrs_sessions WHERE user_id = ?", (user_id,))
                # Written in the same transaction as the change itself (TD-44). The id begins with the
                # nanosecond, zero-padded: two changes within one second still list newest first
                # (ORDER BY created_at, id), where a random id put them in either order.
                self._execute(connection, """INSERT INTO mrs_account_changes
                    (id, user_id, actor_id, changes_json, created_at) VALUES (?, ?, ?, ?, ?)""",
                    (f"{time.time_ns():020d}{uuid.uuid4().hex[:12]}", user_id, actor["id"],
                     json.dumps(changes, sort_keys=True), int(time.time())))

    def account_changes(self, token: str, limit: int = 200) -> list[dict]:
        """Who changed which account's status, role or year, and when; newest first. Administrators only."""
        limit = max(1, min(int(limit), 1000))
        with self._transaction() as connection:
            self._actor(connection, token, {"admin"})
            rows = self._execute(connection, f"""SELECT c.id, c.changes_json, c.created_at,
                u.username AS account, a.username AS changed_by
                FROM mrs_account_changes c JOIN mrs_users u ON u.id = c.user_id
                JOIN mrs_users a ON a.id = c.actor_id
                ORDER BY c.created_at DESC, c.id DESC LIMIT {limit}""").fetchall()
            return [{"id": row["id"], "account": row["account"], "changed_by": row["changed_by"],
                     "at": row["created_at"], "changes": json.loads(row["changes_json"])} for row in rows or []]

    def change_password(self, token: str, current_password: str, new_password: str) -> str:
        """Change one's own password, revoke every session, and issue a fresh one."""
        if not _password_valid(new_password):
            raise AccountError("Use a password between 12 and 1,024 characters.")
        with self._transaction(write=True) as connection:
            actor = self._actor(connection, token)
            row = self._execute(connection, "SELECT password_hash FROM mrs_users WHERE id = ?", (actor["id"],)).fetchone()
            if not _verify_password(current_password, row["password_hash"]):
                raise AccountError("The current password is incorrect.")
            self._execute(connection, "UPDATE mrs_users SET password_hash = ? WHERE id = ?",
                (hash_password(new_password), actor["id"]))
            self._execute(connection, "DELETE FROM mrs_sessions WHERE user_id = ?", (actor["id"],))
            return self._new_session(connection, actor["id"])

    def save_generation_failure(self, token: str, diagnostic: dict) -> str:
        encoded = _json(diagnostic, max_bytes=1_000_000)
        with self._transaction(write=True) as connection:
            actor = self._actor(connection, token)
            identifier = uuid.uuid4().hex
            self._execute(connection, "INSERT INTO mrs_generation_failures (id, user_id, diagnostic_json, created_at) VALUES (?, ?, ?, ?)",
                          (identifier, actor["id"], encoded, int(time.time())))
            return identifier

    def list_generation_failures(self, token: str) -> list[dict]:
        with self._transaction() as connection:
            actor = self._actor(connection, token)
            if actor["role"] != "admin":
                raise AccountError("Generation diagnostics require an administrator account.")
            rows = self._execute(connection, "SELECT id, user_id, diagnostic_json, created_at FROM mrs_generation_failures ORDER BY created_at DESC, id LIMIT 50").fetchall()
            return [{"id": row["id"], "user_id": row["user_id"], "created_at": row["created_at"],
                     "diagnostic": json.loads(row["diagnostic_json"])} for row in rows]

    def create_attempt(self, token: str, challenge_id: str, encounter: dict, is_sandbox: bool = False,
                       then=None) -> str:
        """Create the encounter record; ``then(connection, actor, attempt_id)`` runs in the same transaction.

        A faculty directive is consumed there (I-F09, cycle 10): an encounter never exists
        without its directive used, nor a directive used without its encounter. ``then``
        runs only when a new record is written, not when a resident's active one is returned.
        """
        if not isinstance(challenge_id, str) or not re.fullmatch(r"R[123]-\d{2}", challenge_id):
            raise AccountError("The assigned challenge is invalid.")
        encoded = _json(encounter, max_bytes=1_000_000)
        with self._transaction(write=True) as connection:
            actor = self._actor(connection, token)
            if actor["role"] == "resident":
                if is_sandbox:
                    raise AccountError("Faculty sandbox access requires a faculty account.")
                if int(challenge_id[1]) > actor["training_year"]:
                    raise AccountError("This challenge has not been assigned to your training stage.")
                # El intento activo se elige de forma DETERMINISTA y la unicidad no se tapa eligiendo uno.
                #
                # Hasta el 2026-12-22 esta consulta no declaraba orden ni límite y tomaba la primera fila que el
                # motor devolviera: con una sola fila daba igual, pero con dos el resultado quedaba sin especificar y
                # dos versiones del motor podían devolver intentos distintos. Lo halló la investigación de `TD-277`
                # —no era su causa— y el mandato del 2026-12-22 autorizó repararlo con tres exigencias: selección
                # determinista, semántica preservada y criterios de desempate explícitos, sin **ocultar** una
                # violación del invariante de unicidad mediante una selección arbitraria.
                #
                # Por eso se leen TODAS las filas y no una: el orden es `created_at` y, a igualdad de segundo, `id`
                # —el reloj de esta tabla son segundos enteros, así que el empate es posible y el desempate tiene que
                # estar escrito—. Con exactamente una, la conducta es la de siempre. Con más de una, el invariante
                # está roto y se dice: devolver la más antigua en silencio sería esconder que hay dos.
                activos = self._execute(connection, """SELECT id FROM mrs_attempts
                    WHERE user_id = ? AND status = 'active' AND is_sandbox = 0
                    ORDER BY created_at, id""", (actor["id"],)).fetchall()
                if len(activos) > 1:
                    raise AccountError(
                        "Your account has more than one open encounter, which should not be possible. "
                        "Ask a faculty member to close the extra one before continuing.")
                if activos:
                    return activos[0]["id"]
            else:
                is_sandbox = True
            attempt_id, now = uuid.uuid4().hex, int(time.time())
            self._execute(connection, """INSERT INTO mrs_attempts
                (id, user_id, challenge_id, encounter_json, payload_json, status, is_sandbox, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, 'active', ?, ?, ?)""",
                (attempt_id, actor["id"], challenge_id, encoded, "{}", int(is_sandbox), now, now))
            if then is not None:
                then(connection, actor, attempt_id)
            return attempt_id

    @staticmethod
    def _attempt(row) -> dict:
        return {
            "id": row["id"], "user_id": row["user_id"], "username": row["username"],
            "challenge_id": row["challenge_id"], "encounter": json.loads(row["encounter_json"]),
            "payload": json.loads(row["payload_json"]), "status": row["status"],
            "is_sandbox": bool(row["is_sandbox"]), "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "revision": row["revision"],
        }

    def save_attempt(self, token: str, attempt_id: str, payload: dict, status: str = "active",
                     expected_revision: int | None = None) -> int:
        if status not in ATTEMPT_STATUSES:
            raise AccountError("The encounter status is invalid.")
        if expected_revision is not None and (
            isinstance(expected_revision, bool) or not isinstance(expected_revision, int) or expected_revision < 0
        ):
            raise AccountError("The encounter revision is invalid.")
        encoded = _json(payload)
        with self._transaction(write=True) as connection:
            actor = self._actor(connection, token)
            row = self._execute(connection, "SELECT * FROM mrs_attempts WHERE id = ? AND user_id = ?",
                (attempt_id, actor["id"])).fetchone()
            if row is None:
                raise AccountError("The encounter was not found or is not available to your account.")
            if row["status"] != "active":
                raise AccountError("A closed encounter is read-only and cannot be reopened or changed.")
            revision = row["revision"] if expected_revision is None else expected_revision
            result = self._execute(connection, """UPDATE mrs_attempts
                SET payload_json = ?, status = ?, updated_at = ?, revision = revision + 1
                WHERE id = ? AND user_id = ? AND revision = ?""",
                (encoded, status, int(time.time()), attempt_id, actor["id"], revision))
            if result.rowcount != 1:
                raise AccountError("This encounter changed in another session. Reload it before continuing.")
            return revision + 1

    def list_attempts(self, token: str) -> list[dict]:
        with self._transaction() as connection:
            actor = self._actor(connection, token)
            query = "SELECT a.*, u.username FROM mrs_attempts a JOIN mrs_users u ON u.id = a.user_id"
            parameters = ()
            if actor["role"] == "resident":
                query += " WHERE a.user_id = ?"
                parameters = (actor["id"],)
            rows = self._execute(connection, query + " ORDER BY a.updated_at DESC, a.id", parameters).fetchall()
            return [self._attempt(row) for row in rows]

    def get_attempt(self, token: str, attempt_id: str) -> dict | None:
        with self._transaction() as connection:
            actor = self._actor(connection, token)
            query = "SELECT a.*, u.username FROM mrs_attempts a JOIN mrs_users u ON u.id = a.user_id WHERE a.id = ?"
            parameters = (attempt_id,)
            if actor["role"] == "resident":
                query += " AND a.user_id = ?"
                parameters += (actor["id"],)
            row = self._execute(connection, query, parameters).fetchone()
            return self._attempt(row) if row is not None else None


def _raised_at(error):
    """Where an error was raised, as file and line: enough to find it, nothing it carried."""
    frames = traceback.extract_tb(error.__traceback__)
    return f"{Path(frames[-1].filename).name}:{frames[-1].lineno}" if frames else "unknown"
