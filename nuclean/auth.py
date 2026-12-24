from __future__ import annotations

import hashlib
import hmac
import os
import sqlite3
from datetime import datetime, timezone

import streamlit as st

from nuclean.config import DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_USER, USERS_DB


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(USERS_DB)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, digest = stored.split("$", 1)
    except ValueError:
        return False
    check = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000).hex()
    return hmac.compare_digest(check, digest)


def init_users() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            )
            """
        )
        row = conn.execute("SELECT COUNT(*) AS n FROM users").fetchone()
        if int(row["n"]) == 0:
            conn.execute(
                "INSERT INTO users (username, password_hash, role, is_active, created_at) VALUES (?, ?, ?, 1, ?)",
                (
                    DEFAULT_ADMIN_USER,
                    hash_password(DEFAULT_ADMIN_PASSWORD),
                    "admin",
                    datetime.now(timezone.utc).isoformat(),
                ),
            )


def authenticate(username: str, password: str) -> dict | None:
    init_users()
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ? AND is_active = 1",
            ((username or "").strip(),),
        ).fetchone()
    if not row or not verify_password(password or "", row["password_hash"]):
        return None
    return {"id": row["id"], "username": row["username"], "role": row["role"]}


def list_users() -> list[dict]:
    init_users()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, username, role, is_active, created_at FROM users ORDER BY username"
        ).fetchall()
    return [dict(r) for r in rows]


def add_user(username: str, password: str, role: str) -> tuple[bool, str]:
    init_users()
    username = (username or "").strip()
    if not username or not password:
        return False, "Kullanıcı adı ve şifre zorunlu."
    if role not in {"admin", "pro", "viewer", "demo"}:
        return False, "Geçersiz rol."
    try:
        with _connect() as conn:
            conn.execute(
                "INSERT INTO users (username, password_hash, role, is_active, created_at) VALUES (?, ?, ?, 1, ?)",
                (username, hash_password(password), role, datetime.now(timezone.utc).isoformat()),
            )
        return True, "ok"
    except sqlite3.IntegrityError:
        return False, "Bu kullanıcı adı kayıtlı."


def set_password(username: str, password: str) -> None:
    with _connect() as conn:
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE username = ?",
            (hash_password(password), username),
        )


def current_user() -> dict:
    return st.session_state.get("user") or {}


def current_role() -> str:
    return str(current_user().get("role") or "demo")


def is_admin() -> bool:
    return current_role() == "admin"


def is_pro_or_above() -> bool:
    return current_role() in {"admin", "pro"}


def login_user(user: dict) -> None:
    st.session_state["authenticated"] = True
    st.session_state["user"] = user


def logout() -> None:
    st.session_state["authenticated"] = False
    st.session_state.pop("user", None)
