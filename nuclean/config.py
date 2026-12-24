from __future__ import annotations

import os
from datetime import timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ModuleNotFoundError:
    ZoneInfo = None

APP_ROOT = Path(__file__).resolve().parent.parent
PKG_ROOT = Path(__file__).resolve().parent
DATA_DIR = PKG_ROOT / "data"
SIMULATOR_DIR = APP_ROOT / "static" / "simulator"


def is_cloud() -> bool:
    return bool(
        os.environ.get("STREAMLIT_RUNTIME_ENV") == "cloud"
        or os.environ.get("STREAMLIT_SHARING_MODE")
        or Path("/mount/src").exists()
    )


_DATA_HOME = Path("/tmp") if is_cloud() else APP_ROOT
USERS_DB = _DATA_HOME / "nuclean_users.db"
NEWS_DB = _DATA_HOME / "nuclean_news_cache.db"

DISPLAY_TZ = ZoneInfo("Europe/Istanbul") if ZoneInfo else timezone(timedelta(hours=3))

REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    )
}

DEFAULT_ADMIN_USER = os.environ.get("NUCLEAN_ADMIN_USER", "admin")
DEFAULT_ADMIN_PASSWORD = os.environ.get("NUCLEAN_ADMIN_PASSWORD", "nuclean")
SIMULATOR_PORT = int(os.environ.get("NUCLEAN_SIM_PORT", "8502"))
PAGES_SIMULATOR_ORIGIN = os.environ.get(
    "NUCLEAN_SIM_ORIGIN",
    "https://noprobono-can.github.io/nuclean",
).rstrip("/")


def simulator_origin() -> str:
    if is_cloud():
        return PAGES_SIMULATOR_ORIGIN
    return f"http://127.0.0.1:{SIMULATOR_PORT}"


ROLE_META = {
    "admin": {"label": "Admin", "color": "#22d3ee"},
    "pro": {"label": "Pro", "color": "#34d399"},
    "viewer": {"label": "İzleyici", "color": "#a78bfa"},
    "demo": {"label": "Demo", "color": "#94a3b8"},
}
