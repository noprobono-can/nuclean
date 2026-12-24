from __future__ import annotations

import json
import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from urllib.parse import quote, urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from nuclean.config import NEWS_DB, REQUEST_HEADERS

_BAD_HINTS = (
    "logo",
    "icon",
    "favicon",
    "sprite",
    "avatar",
    "placeholder",
    "googleusercontent.com",
    "gstatic.com",
    "news.google.com",
    "activestorage",
    "downcarat",
    "nuclean_circle",
    "nuclean_text_logo",
    "/plugins/",
    "sprite",
    "px.ads.linkedin.com",
    "google-analytics.com",
    "facebook.com/tr",
    "doubleclick.net",
    "situation_in_ukraine",
    "white-fallback",
    "advert-banner",
    "ad-banner",
    "us_flag",
)
_GOOGLE_HEADERS = {
    **REQUEST_HEADERS,
    "Cookie": "CONSENT=YES+cb; SOCS=CAI",
    "Accept-Language": "en-US,en;q=0.9",
}


def _connect() -> sqlite3.Connection:
    NEWS_DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(NEWS_DB, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=30000")
    return conn


def init_media() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS page_images (
                url TEXT PRIMARY KEY,
                image_url TEXT,
                fetched_at TEXT
            )
            """
        )


def clean_image_url(url: str, base: str = "") -> str:
    raw = (url or "").strip()
    if not raw or raw.startswith("#") or "ActiveStorage" in raw:
        return ""
    if base:
        raw = urljoin(base, raw)
    parsed = urlparse(raw)
    if parsed.scheme == "http":
        raw = "https://" + raw[len("http://") :]
        parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return ""
    lowered = raw.lower()
    if any(hint in lowered for hint in _BAD_HINTS):
        return ""
    if lowered.endswith(".svg") or ".svg?" in lowered:
        return ""
    if " " in raw:
        parsed = urlparse(raw)
        raw = parsed._replace(path=quote(parsed.path, safe="/:%")).geturl()
    return raw


def rss_image(entry) -> str:
    candidates = [
        entry.get("wnn_articleimage"),
        entry.get("media_content", [{}])[0].get("url") if entry.get("media_content") else "",
        entry.get("media_thumbnail", [{}])[0].get("url") if entry.get("media_thumbnail") else "",
    ]
    for enc in entry.get("enclosures") or []:
        candidates.append(enc.get("href") or enc.get("url"))
    for link in entry.get("links") or []:
        if link.get("rel") == "enclosure" or str(link.get("type") or "").startswith("image/"):
            candidates.append(link.get("href"))
    summary = entry.get("summary") or entry.get("description") or ""
    soup = BeautifulSoup(summary, "html.parser")
    for img in soup.find_all("img"):
        candidates.append(img.get("src"))
    for candidate in candidates:
        cleaned = clean_image_url(str(candidate or ""))
        if cleaned:
            return cleaned
    return ""


def _article_id(link: str) -> str:
    return urlparse(link).path.rstrip("/").split("/")[-1]


def resolve_google_news(link: str) -> str:
    if "news.google.com" not in (link or ""):
        return link
    gid = _article_id(link)
    if not gid:
        return ""
    try:
        html = requests.get(
            f"https://news.google.com/rss/articles/{gid}",
            headers=_GOOGLE_HEADERS,
            timeout=16,
        ).text
        signature = re.search(r'data-n-a-sg="([^"]+)"', html)
        stamp = re.search(r'data-n-a-ts="([^"]+)"', html)
        if not signature or not stamp:
            return ""
        inner = (
            '["garturlreq",[["X","X",["X","X"],null,null,1,1,"US:en",null,1,'
            'null,null,null,null,null,0,1],"X","X",1,[1,1,1],1,1,null,0,0,null,0],'
            f'"{gid}",{stamp.group(1)},"{signature.group(1)}"]'
        )
        raw = requests.post(
            "https://news.google.com/_/DotsSplashUi/data/batchexecute?rpcids=Fbv4je",
            data={"f.req": json.dumps([[["Fbv4je", inner, None, "generic"]]])},
            headers={
                **_GOOGLE_HEADERS,
                "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
            },
            timeout=16,
        ).text
        row = json.loads(raw.split("\n\n", 1)[1])[0][2]
        if not row:
            return ""
        resolved = json.loads(row)[1]
        return resolved if isinstance(resolved, str) else ""
    except Exception:
        return ""


def _pick_page_image(html: str, base: str) -> str:
    soup = BeautifulSoup(html or "", "html.parser")
    for attrs in (
        {"property": "og:image"},
        {"name": "og:image"},
        {"property": "twitter:image"},
        {"name": "twitter:image"},
    ):
        tag = soup.find("meta", attrs=attrs)
        if tag:
            cleaned = clean_image_url(tag.get("content") or "", base)
            if cleaned:
                return cleaned
    preferred = []
    fallback = []
    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src") or img.get("data-lazy-src") or ""
        cleaned = clean_image_url(src, base)
        if not cleaned:
            continue
        if "imgix.net" in cleaned or "/images/articles/" in cleaned:
            preferred.append(cleaned)
        else:
            fallback.append(cleaned)
    if preferred:
        return preferred[0]
    if fallback:
        return fallback[0]
    return ""


def page_image(url: str) -> str:
    target = (url or "").strip()
    if not target:
        return ""
    parsed = urlparse(target)
    path = (parsed.path or "").lower()
    if "news.google.com" in (parsed.netloc or "") or path.endswith("/rss") or "/feeds/" in path:
        return ""
    init_media()
    with _connect() as conn:
        row = conn.execute("SELECT image_url FROM page_images WHERE url = ?", (target,)).fetchone()
        if row is not None:
            cached = clean_image_url(row["image_url"] or "")
            if cached or not (row["image_url"] or ""):
                return cached
    image = ""
    fetch_url = target
    if path.endswith(".pdf"):
        fetch_url = f"{parsed.scheme}://{parsed.netloc}/"
    try:
        resp = requests.get(fetch_url, headers=REQUEST_HEADERS, timeout=14, allow_redirects=True)
        content_type = str(resp.headers.get("content-type") or "")
        if resp.ok and ("html" in content_type or not content_type):
            image = _pick_page_image(resp.text, resp.url)
        elif resp.ok and str(resp.headers.get("content-type") or "").startswith("image/"):
            image = clean_image_url(resp.url)
    except Exception:
        image = ""
    with _connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO page_images (url, image_url, fetched_at) VALUES (?, ?, ?)",
            (target, image, datetime.now(timezone.utc).isoformat()),
        )
    return image


def news_image(link: str, existing: str = "") -> tuple[str, str]:
    if existing:
        return existing, ""
    article = link
    if "news.google.com" in (link or ""):
        article = resolve_google_news(link) or ""
    image = page_image(article) if article else ""
    return image, article


def fill_page_images(urls: list[str]) -> dict[str, str]:
    unique = []
    for url in urls:
        if url and url not in unique:
            unique.append(url)
    found: dict[str, str] = {}
    if not unique:
        return found
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {pool.submit(page_image, url): url for url in unique}
        for fut in as_completed(futs):
            url = futs[fut]
            try:
                found[url] = fut.result()
            except Exception:
                found[url] = ""
    return found
