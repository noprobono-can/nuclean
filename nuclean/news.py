from __future__ import annotations

import sqlite3
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse

import feedparser
import pandas as pd
import requests
from bs4 import BeautifulSoup

from nuclean.config import DISPLAY_TZ, NEWS_DB, REQUEST_HEADERS
from nuclean.data import RSS_SOURCES


def _connect() -> sqlite3.Connection:
    NEWS_DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(NEWS_DB, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=30000")
    return conn


def init_news() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS news (
                id TEXT PRIMARY KEY,
                title TEXT,
                summary TEXT,
                link TEXT,
                source TEXT,
                host TEXT,
                region TEXT,
                group_name TEXT,
                published_at TEXT,
                fetched_at TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS source_status (
                name TEXT PRIMARY KEY,
                ok INTEGER,
                count INTEGER,
                error TEXT,
                fetched_at TEXT
            )
            """
        )


def plain_text(value: str) -> str:
    text = BeautifulSoup(value or "", "html.parser").get_text(" ", strip=True)
    return " ".join(text.split())


def _parse_date(entry) -> datetime | None:
    for key in ("published", "updated"):
        raw = entry.get(key)
        if not raw:
            continue
        try:
            dt = parsedate_to_datetime(raw)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
        except Exception:
            continue
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if parsed:
        try:
            return datetime(*parsed[:6], tzinfo=timezone.utc)
        except Exception:
            return None
    return None


def _fetch_one(src: dict) -> tuple[dict, list[dict], str]:
    items = []
    try:
        resp = requests.get(src["url"], headers=REQUEST_HEADERS, timeout=18)
        resp.raise_for_status()
        parsed = feedparser.parse(resp.content)
        host = urlparse(src["url"]).netloc
        now = datetime.now(timezone.utc).isoformat()
        for entry in parsed.entries[:40]:
            title = plain_text(entry.get("title") or "")
            link = (entry.get("link") or "").strip()
            if not title or not link:
                continue
            summary = plain_text(entry.get("summary") or entry.get("description") or "")
            if summary.lower().startswith(title.lower()):
                summary = summary[len(title):].strip(" -–|")
            published = _parse_date(entry)
            uid = f"{src['name']}|{link}"
            items.append(
                {
                    "id": uid,
                    "title": title,
                    "summary": summary[:800],
                    "link": link,
                    "source": src["name"],
                    "host": host,
                    "region": src["region"],
                    "group_name": src["group"],
                    "published_at": published.isoformat() if published else None,
                    "fetched_at": now,
                }
            )
        return src, items, ""
    except Exception as exc:
        return src, items, str(exc)[:240]


def refresh_news() -> None:
    init_news()
    results = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(_fetch_one, src) for src in RSS_SOURCES]
        for fut in as_completed(futs):
            results.append(fut.result())
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        for src, items, error in results:
            conn.execute(
                "INSERT OR REPLACE INTO source_status (name, ok, count, error, fetched_at) VALUES (?, ?, ?, ?, ?)",
                (src["name"], 0 if error else 1, len(items), error, now),
            )
            for item in items:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO news
                    (id, title, summary, link, source, host, region, group_name, published_at, fetched_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["id"], item["title"], item["summary"], item["link"], item["source"],
                        item["host"], item["region"], item["group_name"], item["published_at"], item["fetched_at"],
                    ),
                )


def news_count() -> int:
    init_news()
    with _connect() as conn:
        row = conn.execute("SELECT COUNT(*) AS n FROM news").fetchone()
    return int(row["n"])


def load_news(force: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    init_news()
    if force or news_count() == 0:
        refresh_news()
    with _connect() as conn:
        news = pd.read_sql_query("SELECT * FROM news", conn)
        status = pd.read_sql_query("SELECT * FROM source_status", conn)
    if not news.empty:
        news["published_at"] = pd.to_datetime(news["published_at"], utc=True, errors="coerce")
        news = news.rename(columns={"group_name": "group"})
        news["title"] = news["title"].fillna("").map(plain_text)
        news["summary"] = news["summary"].fillna("").map(plain_text)
    return news, status


def clear_news() -> None:
    init_news()
    with _connect() as conn:
        conn.execute("DELETE FROM news")
        conn.execute("DELETE FROM source_status")


def dashboard_stats(news: pd.DataFrame, status: pd.DataFrame) -> dict:
    now = datetime.now(timezone.utc)
    total_sources = len(RSS_SOURCES)
    active = int(status["ok"].sum()) if not status.empty and "ok" in status.columns else 0
    last_24h = last_7d = 0
    regions = 0
    if not news.empty and "published_at" in news.columns:
        published = news["published_at"]
        last_24h = int((published >= now - timedelta(hours=24)).sum())
        last_7d = int((published >= now - timedelta(days=7)).sum())
        regions = int(news["region"].nunique()) if "region" in news.columns else 0
    return {
        "total_sources": total_sources,
        "active_sources": active,
        "total_records": 0 if news.empty else int(len(news)),
        "last_24h": last_24h,
        "last_7d": last_7d,
        "region_count": regions,
        "updated": datetime.now(DISPLAY_TZ).strftime("%d.%m.%Y %H:%M"),
    }
