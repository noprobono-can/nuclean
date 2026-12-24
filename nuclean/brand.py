from __future__ import annotations

from pathlib import Path

from nuclean.config import APP_ROOT

BRAND_DIR = APP_ROOT / "static" / "brand"
STATIC_PREFIX = "./app/static/brand"


def asset(name: str) -> str:
    return f"{STATIC_PREFIX}/{name}"


def page_icon() -> str:
    return str(BRAND_DIR / "nuclean_circle_fine.png")


def logo_lockup(*, size: str = "nav") -> str:
    circle = asset("nuclean_circle_fine.png")
    word = asset("nuclean_text_logo.png")
    cls = "logo-lockup logo-hero" if size == "hero" else "logo-lockup"
    return (
        f'<div class="{cls}">'
        f'<img class="logo-circle" src="{circle}" alt="NUCLEAN">'
        f'<img class="logo-word" src="{word}" alt="NUCLEAN Data And Clean Energy Solutions">'
        f"</div>"
    )
