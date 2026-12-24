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
USERS_DB = APP_ROOT / "nuclean_users.db"
NEWS_DB = APP_ROOT / "nuclean_news_cache.db"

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
SIMULATOR_ORIGIN = f"http://127.0.0.1:{SIMULATOR_PORT}"

ROLE_META = {
    "admin": {"label": "Admin", "color": "#22d3ee"},
    "pro": {"label": "Pro", "color": "#34d399"},
    "viewer": {"label": "İzleyici", "color": "#a78bfa"},
    "demo": {"label": "Demo", "color": "#94a3b8"},
}
