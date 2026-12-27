"""English account UI for the simulator's optional persistent account mode.

The legacy shared-password gate remains the default in ``app.py``. Selecting
``MRS_AUTH_MODE = "accounts"`` replaces it with this gate; configuration errors
never fall through to shared or anonymous access. Roles are read from the store
for every rerun and administrative mutations also require authorization there.
"""

from __future__ import annotations

from datetime import datetime, timezone
from functools import lru_cache
import logging
import os
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import streamlit as st

from account_store import AccountError, AccountLocked, AccountStore
from screen_language import rows as _rows, t as _t


_TOKEN_KEY = "_account_token"
_IDENTITY_KEY = "_account_user_id"
_ROLES = ("resident", "faculty", "admin")


def _setting(name: str, default: str = "") -> str:
    """Read only named configuration; missing Streamlit secrets are normal locally."""
    try:
        value = st.secrets.get(name, None)
    except Exception:
        value = None
    if value is None:
        value = os.environ.get(name, default)
    # Only auth settings are read here today, but this resolves any name, so it
    # obeys the same offline rule as every other reader of a provider key.
    from offline_cases import withhold
    return withhold(name, str(value).strip())


def _build_line() -> None:
    """Which build is deployed, readable before anyone signs in (FD-CT-20). The version and twelve hex characters:
    a digest carries no file, no content and no commit, and cannot be turned back into any of them."""
    try:
        import build_identity
        st.caption(build_identity.label())
    except Exception:                                   # noqa: BLE001 -- a gate never fails over its own caption
        return


def _closed(message: str) -> None:
    st.title(_t("Management Reasoning Simulator"))
    st.error(message)
    _build_line()
    st.stop()


def accounts_enabled() -> bool:
    """Return the selected gate, failing closed for a misspelled or unknown mode."""
    mode = _setting("MRS_AUTH_MODE", "shared").lower()
    if mode not in ("shared", "accounts"):
        _closed("Access is temporarily closed. The account mode is not configured correctly.")
    return mode == "accounts"


def _on_streamlit_cloud() -> bool:
    # Community Cloud runs repository checkouts beneath /mount/src. Local SQLite
    # is only a development option because that cloud filesystem is ephemeral.
    cloud_values = ("1", "true", "yes")
    return (
        str(Path.cwd()).startswith("/mount/src/")
        or str(Path(__file__).resolve()).startswith("/mount/src/")
        or os.environ.get("STREAMLIT_CLOUD", "").lower() in cloud_values
        or os.environ.get("STREAMLIT_SHARING", "").lower() in cloud_values
    )


def _clear_identity() -> None:
    """Remove the whole clinical session as well as credentials and role caches."""
    st.session_state.clear()


def _start_session(token: str, user: dict[str, Any]) -> None:
    _clear_identity()
    st.session_state[_TOKEN_KEY] = token
    st.session_state[_IDENTITY_KEY] = user["id"]
    st.rerun()


def _redacted(error: Exception, url: str) -> str:
    """The provider's own words, with anything that identifies the connection removed."""
    text = " ".join(str(error).split())[:300]
    password = urlsplit(url).password if url else None
    for secret in (password, url):
        if secret and len(secret) >= 4:
            text = text.replace(secret, "***")
    return text or "(no message)"


@lru_cache(maxsize=8)
def _configured_store(url: str, allow_sqlite: bool, username: str, password_hash: str, schema_version: int = 2) -> AccountStore:
    """Cache connection configuration only; identities and permissions are never cached.

    AccountStore opens a separate transaction/connection for each operation and
    holds no session-specific state. This avoids running schema initialization
    on every Streamlit rerun without sharing a learner's authentication result.

    A failure here reaches the browser as one closed-access sentence, because a
    database error can carry the connection string. It is written to the
    application log as well, redacted and with the step that failed named, or
    the administrator has nothing to act on (2026-09-23).
    """
    try:
        store = AccountStore(url, allow_sqlite=allow_sqlite)
    except Exception as error:
        logging.getLogger("mrs.accounts").error(
            "opening the account store failed at connection: %s: %s",
            type(error).__name__, _redacted(error, url))
        raise
    if username and password_hash:
        try:
            store.bootstrap_admin(username, password_hash)
        except Exception as error:
            logging.getLogger("mrs.accounts").error(
                "opening the account store failed at administrator bootstrap: %s: %s",
                type(error).__name__, _redacted(error, url))
            raise
    return store


def _open_store() -> AccountStore:
    url = _setting("MRS_DATABASE_URL")
    if not url:
        _closed("Account access is temporarily unavailable. Ask the administrator to configure persistent account storage.")
    allow_sqlite = _setting("MRS_ALLOW_LOCAL_SQLITE", "false").lower() in ("1", "true", "yes")
    if url.lower().startswith("sqlite:") and (not allow_sqlite or _on_streamlit_cloud()):
        _closed("Account access requires persistent database storage. Local test storage is not enabled for this deployment.")
    username = _setting("MRS_ADMIN_USERNAME")
    password_hash = _setting("MRS_ADMIN_PASSWORD_HASH")
    if bool(username) != bool(password_hash):
        _closed("Account access is temporarily unavailable. The administrator account configuration is incomplete.")
    try:
        return _configured_store(url, allow_sqlite and not _on_streamlit_cloud(), username, password_hash, schema_version=2)
    except Exception:
        # Database exceptions may contain connection strings or credentials.
        # Never show exception text, repr, traceback, or secrets to the browser.
        _closed("Account access is temporarily unavailable. Please contact the application administrator.")


def require_account_access() -> dict[str, Any]:
    """Render a login gate or return an authenticated store, token, and user.

    Call this before rendering any clinical data or privileged controls. An
    expired, revoked, deactivated, or identity-mismatched session loses all local
    clinical state before another account can enter.
    """
    if not accounts_enabled():
        _closed("Individual accounts are not enabled for this deployment.")
    store = _open_store()
    token = st.session_state.get(_TOKEN_KEY)
    if token:
        try:
            user = store.get_user(token)
        except Exception:
            _closed("Account access is temporarily unavailable. Please try again later.")
        if user and user.get("active") and user.get("role") in _ROLES:
            known_id = st.session_state.get(_IDENTITY_KEY)
            if known_id is not None and known_id != user["id"]:
                _clear_identity()
            else:
                st.session_state[_IDENTITY_KEY] = user["id"]
                return {"store": store, "token": token, "user": user}
        else:
            _clear_identity()
        st.warning(_t("Your session has ended. Please sign in again."))

    st.title(_t("Management Reasoning Simulator"))
    st.caption(_t("Sign in to continue your training. New accounts require an invitation."))
    # Una persona que entra por primera vez no sabe qué es esto, y la página no se lo decía. Tres frases: para qué
    # es, en qué se diferencia de un simulador de diagnóstico, y qué NO es. No cambia nada de lo que la aplicación
    # ejecuta; es lo que se lee antes de entrar.
    st.markdown(_t(
        "**What this is.** A simulated patient whose physiology responds to what you decide. You manage the "
        "encounter in your own words: you say what you think is going on, what you are going to do and why, what "
        "you expect to happen, and what you will check. The patient then evolves, and you reassess."))
    st.markdown(_t(
        "**How it differs from a diagnostic simulator.** The point is not to name the diagnosis or reach a good "
        "outcome. It is to make your *management reasoning* visible: the priorities you set, the consequences you "
        "anticipate, the difference between what you expected and what you observed, and whether you keep, change "
        "or abandon your plan. Your encounter is recorded as a traceable Management Trace, decision by decision."))
    st.caption(_t(
        "The Management Trace is a record of your reasoning, not an automatic competency score. The simulator "
        "never assigns a grade; a faculty member reviews the evidence. All patients are synthetic."))
    _build_line()
    sign_in, register = st.tabs([_t("Sign in"), _t("Create account")])
    with sign_in:
        with st.form("account_login", clear_on_submit=True):
            username = st.text_input(_t("Username"), max_chars=80)
            password = st.text_input(_t("Password"), type="password", max_chars=256)
            submit = st.form_submit_button(_t("Sign in"), type="primary")
        if submit:
            try:
                new_token = store.authenticate(username, password)
                user = store.get_user(new_token)
                if not user:
                    raise AccountError("Sign in failed.")
            except AccountLocked as locked:
                # The throttle is a wait, not a wrong password. Saying which
                # spares the administrator retyping credentials that are right.
                st.error(str(locked))
            except AccountError:
                st.error(_t("Unable to sign in. Check your credentials or try again later."))
            except Exception:
                st.error(_t("Account access is temporarily unavailable. Please try again later."))
            else:
                _start_session(new_token, user)
    with register:
        with st.form("account_register", clear_on_submit=True):
            invite = st.text_input(_t("Invitation code"), type="password", max_chars=256)
            new_username = st.text_input(_t("Choose a username"), max_chars=80)
            new_password = st.text_input(_t("Choose a password"), type="password", max_chars=256)
            confirmed_password = st.text_input(_t("Confirm password"), type="password", max_chars=256)
            st.caption(_t("Use a unique password with at least 12 characters. Your invitation determines your role and training year."))
            create = st.form_submit_button(_t("Create account"), type="primary")
        if create:
            if new_password != confirmed_password:
                st.error(_t("The passwords do not match."))
            elif len(new_password) < 12:
                st.error(_t("Choose a password with at least 12 characters."))
            else:
                try:
                    new_token = store.register(new_username, new_password, invite)
                    user = store.get_user(new_token)
                    if not user:
                        raise AccountError("Registration failed.")
                except AccountError:
                    st.error(_t("Unable to create this account. Check that your username is available and your invitation is valid."))
                except Exception:
                    st.error(_t("Account access is temporarily unavailable. Please try again later."))
                else:
                    _start_session(new_token, user)
    st.stop()


def _sign_out(context: dict[str, Any]) -> None:
    try:
        context["store"].revoke_session(context["token"])
    except Exception:
        # Local credential removal must succeed even during a database outage.
        pass
    _clear_identity()
    st.rerun()


def _render_admin_controls(context: dict[str, Any], area: Any = None) -> None:
    store, token = context["store"], context["token"]
    with (area or st.sidebar).expander(_t("Account administration")):
        st.caption(_t("Invitations define access privileges. Send each invitation privately to its intended user."))
        # The role is chosen outside the form, so that the training year is
        # asked for only when it means something: a resident's (2026-09-25).
        role = st.selectbox(_t("Invite role"), _ROLES, key="_invite_role")
        with st.form("account_invite", clear_on_submit=True):
            year = (st.selectbox(_t("Training year"), (1, 2, 3), key="_invite_year")
                    if role == "resident" else None)
            create_invite = st.form_submit_button(_t("Create invitation"))
        if create_invite:
            try:
                invitation = store.create_invite(token, role, int(year) if year is not None else None)
            except AccountError:
                st.error(_t("Unable to create an invitation. Check your administrator access."))
            except Exception:
                st.error(_t("Account storage is temporarily unavailable."))
            else:
                st.session_state["_created_account_invite"] = invitation
        if st.session_state.get("_created_account_invite"):
            st.caption(_t("Copy this invitation and share it privately:"))
            st.code(st.session_state["_created_account_invite"], language=None)
            if st.button(_t("Hide invitation"), key="_hide_account_invite"):
                del st.session_state["_created_account_invite"]
                st.rerun()

        try:
            users = store.list_users(token)
        except AccountError:
            st.error(_t("Administrator access is required to manage accounts."))
            return
        except Exception:
            st.error(_t("Account storage is temporarily unavailable."))
            return
        if not users:
            return
        users_by_id = {user["id"]: user for user in users}
        # Active and inactive told apart at a glance (cycle 9, §154AQ).
        # Status second: the sidebar is narrow, and it is the column this table is for.
        st.dataframe(_rows([{"Account": user["username"],
                             "Status": _t("Active") if user.get("active") else _t("Inactive"),
                             "Role": _t(user["role"]), "Year": str(user.get("training_year") or "—")}
                            for user in users]), hide_index=True)
        st.caption(_t("Deactivating is not deleting: the account can no longer sign in, and its encounters, "
                      "Traces, rubrics, evidence and portfolio are kept."))
        _render_account_changes(store, token)
        selected_id = st.selectbox(
            _t("Manage an account"), list(users_by_id),
            format_func=lambda user_id: str(users_by_id[user_id]["username"])
            + ("" if users_by_id[user_id].get("active") else _t(" (inactive)")),
            key="_managed_account_id",
        )
        selected = users_by_id[selected_id]
        # The user-specific form key prevents another account's values from
        # lingering in role/year widgets when the selection changes.
        selected_role = st.selectbox(_t("Role"), _ROLES, index=_ROLES.index(selected["role"]),
                                     key=f"_account_role_{selected_id}")
        with st.form(f"account_edit_{selected_id}"):
            selected_year = (st.selectbox(_t("Resident year"), (1, 2, 3),
                                          index=max(0, min(2, int(selected.get("training_year") or 1) - 1)))
                             if selected_role == "resident" else None)
            selected_active = st.checkbox(_t("Account active"), value=bool(selected.get("active")))
            st.caption(_t("Changing access invalidates this user's existing sessions."))
            save = st.form_submit_button(_t("Save account"))
        if save:
            try:
                store.update_user(token, selected_id, role=selected_role,
                                  training_year=int(selected_year) if selected_year is not None else None,
                                  active=selected_active)
            except AccountError:
                st.error(_t("Unable to update this account. At least one active administrator must remain."))
            except Exception:
                st.error(_t("Account storage is temporarily unavailable."))
            else:
                if selected_id == context["user"]["id"]:
                    _clear_identity()
                else:
                    st.session_state["_account_admin_notice"] = "Account updated. The user must sign in again."
                st.rerun()


def _describe_account_change(changes: dict) -> str:
    """One change of status, role or year, in the reader's language."""
    parts = []
    for field, (before, after) in sorted(changes.items()):
        if field == "active":
            parts.append(_t("Status") + ": " + _t("Active" if before else "Inactive") + " → "
                         + _t("Active" if after else "Inactive"))
        elif field == "role":
            parts.append(_t("Role") + ": " + _t(str(before)) + " → " + _t(str(after)))
        elif field == "training_year":
            parts.append(_t("Year") + ": " + str(before or "—") + " → " + str(after or "—"))
    return "; ".join(parts)


def _render_account_changes(store: AccountStore, token: str) -> None:
    """Who changed which account, and when (TD-44, §154EI; cycle 10). Administrators only."""
    with st.expander(_t("Account change history")):
        try:
            changes = store.account_changes(token)
        except AccountError:
            changes = []
        if not changes:
            st.caption(_t("No account has been changed yet."))
            return
        st.dataframe(_rows([{"When": datetime.fromtimestamp(float(item["at"]), tz=timezone.utc)
                             .strftime("%Y-%m-%d %H:%M UTC"),
                             "Account": item["account"], "Change": _describe_account_change(item["changes"]),
                             "Changed by": item["changed_by"]} for item in changes]), hide_index=True)


def _render_password_change(context: dict[str, Any], area: Any = None) -> None:
    """Change one's own password. Every role, including the resident.

    ``change_password`` existed in the store from the beginning and reached no
    screen, so nobody could rotate the password they were given (2026-09-23).
    Changing it revokes every other session and issues a fresh one here, which
    is what makes it useful after a password has been shared or seen.
    """
    with (area or st.sidebar).expander(_t("Change your password")):
        with st.form("account_password", clear_on_submit=True):
            current = st.text_input(_t("Current password"), type="password", max_chars=1024)
            fresh = st.text_input(_t("New password"), type="password", max_chars=1024)
            again = st.text_input(_t("Repeat the new password"), type="password", max_chars=1024)
            st.caption(_t("At least 12 characters. Signing in again will be required "
                       "everywhere else you are signed in."))
            submitted = st.form_submit_button(_t("Change password"))
        if not submitted:
            return
        if fresh != again:
            st.error(_t("The two new passwords do not match."))
            return
        try:
            token = context["store"].change_password(context["token"], current, fresh)
        except AccountError as error:
            st.error(_t(str(error)))
            return
        except Exception:
            st.error(_t("Account storage is temporarily unavailable."))
            return
        # Every session was revoked, including this one. Keeping the fresh
        # token leaves the person signed in where they are standing, and signs
        # out anywhere else -- which is the point of changing it.
        st.session_state[_TOKEN_KEY] = token
        st.session_state["_account_notice"] = "Password changed. Other sessions were signed out."
        st.rerun()


def render_account_sidebar(context: dict[str, Any], area: Any = None) -> None:
    """Show identity and role-appropriate account controls after the access gate.

    In the sidebar, or in ``area``: during a clinical encounter the same controls are
    in the room's menu, which opens over the room instead of taking a column from it
    (UX of the clinical encounter, 2026-10-02). They are the same controls, with the
    same keys and the same permissions, wherever they are drawn.
    """
    area = area or st.sidebar
    user = context["user"]
    area.caption(_t("Signed in"))
    area.write(str(user["username"]))
    # L-20 (faculty, 2026-10-07): the role in the reader's language.
    area.caption(_t(str(user["role"]).capitalize()))
    if area.button(_t("Sign out"), key="_account_sign_out"):
        _sign_out(context)
    if st.session_state.get("_account_notice"):
        area.success(st.session_state.pop("_account_notice"))
    _render_password_change(context, area)
    if user["role"] == "admin":
        if st.session_state.get("_account_admin_notice"):
            area.success(st.session_state.pop("_account_admin_notice"))
        _render_admin_controls(context, area)
