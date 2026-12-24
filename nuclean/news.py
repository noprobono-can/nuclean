from __future__ import annotations

import re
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
from nuclean.media import init_media, news_image, rss_image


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
                fetched_at TEXT,
                image_url TEXT,
                article_url TEXT,
                image_checked INTEGER DEFAULT 0
            )
            """
        )
        cols = {row[1] for row in conn.execute("PRAGMA table_info(news)").fetchall()}
        if "image_url" not in cols:
            conn.execute("ALTER TABLE news ADD COLUMN image_url TEXT")
        if "article_url" not in cols:
            conn.execute("ALTER TABLE news ADD COLUMN article_url TEXT")
        if "image_checked" not in cols:
            conn.execute("ALTER TABLE news ADD COLUMN image_checked INTEGER DEFAULT 0")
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
                    "image_url": rss_image(entry),
                    "article_url": "" if "news.google.com" in link else link,
                    "image_checked": 1 if rss_image(entry) else 0,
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
                previous = conn.execute(
                    "SELECT image_url, article_url FROM news WHERE id = ?",
                    (item["id"],),
                ).fetchone()
                image_url = item["image_url"] or ((previous["image_url"] if previous else "") or "")
                article_url = item["article_url"] or ((previous["article_url"] if previous else "") or "")
                conn.execute(
                    """
                    INSERT OR REPLACE INTO news
                    (id, title, summary, link, source, host, region, group_name, published_at, fetched_at, image_url, article_url, image_checked)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["id"], item["title"], item["summary"], item["link"], item["source"],
                        item["host"], item["region"], item["group_name"], item["published_at"], item["fetched_at"],
                        image_url, article_url, 1 if image_url else 0,
                    ),
                )
            conn.execute(
                "UPDATE news SET image_checked = 0 WHERE IFNULL(image_url, '') = ''"
            )
    fill_news_images()


def news_count() -> int:
    init_news()
    with _connect() as conn:
        row = conn.execute("SELECT COUNT(*) AS n FROM news").fetchone()
    return int(row["n"])


def fill_news_images(limit: int = 90) -> None:
    init_news()
    init_media()
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT id, link, image_url, article_url
            FROM news
            WHERE IFNULL(image_url, '') = '' AND IFNULL(image_checked, 0) = 0
              AND id IN (SELECT id FROM news ORDER BY published_at DESC LIMIT ?)
            ORDER BY published_at DESC
            """,
            (limit,),
        ).fetchall()
    if not rows:
        return

    def _one(row: sqlite3.Row) -> tuple[str, str, str]:
        image, article = news_image(row["link"], row["image_url"] or "")
        return row["id"], image, article or (row["article_url"] or "")

    updates = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = [pool.submit(_one, row) for row in rows]
        for fut in as_completed(futs):
            try:
                updates.append(fut.result())
            except Exception:
                continue
    with _connect() as conn:
        for news_id, image_url, article_url in updates:
            conn.execute(
                "UPDATE news SET image_url = ?, article_url = ?, image_checked = 1 WHERE id = ?",
                (image_url, article_url, news_id),
            )


def story_key(title: str) -> str:
    text = plain_text(title).strip()
    text = re.sub(r"\s+-\s+.+\s+--\s+.+$", "", text)
    text = re.sub(r"\s+-\s+[^-]{2,70}$", "", text)
    return "".join(ch for ch in text.lower() if ch.isalnum())


def unique_news(news: pd.DataFrame) -> pd.DataFrame:
    if news is None or news.empty:
        return news
    frame = news.copy()
    frame["_story"] = frame["title"].fillna("").map(story_key)
    frame["_link"] = frame["link"].fillna("").astype(str).str.strip()
    if "article_url" in frame.columns:
        frame["_article"] = frame["article_url"].fillna("").astype(str).str.strip()
    else:
        frame["_article"] = ""
    image_col = frame["image_url"] if "image_url" in frame.columns else ""
    frame["_image"] = pd.Series(image_col, index=frame.index).fillna("").astype(str).str.strip().ne("").astype(int)
    frame["_direct"] = (~frame["_link"].str.contains("news.google.com", case=False, na=False)).astype(int)
    frame["_resolved"] = (
        frame["_article"].ne("") & ~frame["_article"].str.contains("news.google.com", case=False, na=False)
    ).astype(int)
    frame = frame.sort_values(
        ["_image", "_direct", "_resolved", "published_at"],
        ascending=[False, False, False, False],
        na_position="last",
    )
    seen_story: set[str] = set()
    seen_link: set[str] = set()
    seen_article: set[str] = set()
    keep_idx = []
    for idx, row in frame.iterrows():
        story = str(row["_story"] or "")
        link = str(row["_link"] or "")
        article = str(row["_article"] or "")
        article_ok = bool(article) and "news.google.com" not in article.lower()
        if story and len(story) >= 16 and story in seen_story:
            continue
        if link and link in seen_link:
            continue
        if article_ok and article in seen_article:
            continue
        keep_idx.append(idx)
        if story and len(story) >= 16:
            seen_story.add(story)
        if link:
            seen_link.add(link)
        if article_ok:
            seen_article.add(article)
    out = news.loc[keep_idx].copy()
    if "published_at" in out.columns:
        out = out.sort_values("published_at", ascending=False, na_position="last")
    return out.reset_index(drop=True)


def load_news(force: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    init_news()
    if force or news_count() == 0:
        refresh_news()
    else:
        fill_news_images(limit=80)
    with _connect() as conn:
        news = pd.read_sql_query("SELECT * FROM news", conn)
        status = pd.read_sql_query("SELECT * FROM source_status", conn)
    if not news.empty:
        news["published_at"] = pd.to_datetime(news["published_at"], utc=True, errors="coerce")
        news = news.rename(columns={"group_name": "group"})
        news["title"] = news["title"].fillna("").map(plain_text)
        news["summary"] = news["summary"].fillna("").map(plain_text)
        if "image_url" not in news.columns:
            news["image_url"] = ""
        news["image_url"] = news["image_url"].fillna("")
        known = {
            str(title): str(image)
            for title, image in zip(news["title"], news["image_url"])
            if str(image).strip()
        }
        news["image_url"] = [
            image if str(image).strip() else known.get(str(title), "")
            for title, image in zip(news["title"], news["image_url"])
        ]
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
    unique = unique_news(news) if not news.empty else news
    if unique is not None and not unique.empty and "published_at" in unique.columns:
        published = unique["published_at"]
        last_24h = int((published >= now - timedelta(hours=24)).sum())
        last_7d = int((published >= now - timedelta(days=7)).sum())
        regions = int(unique["region"].nunique()) if "region" in unique.columns else 0
    return {
        "total_sources": total_sources,
        "active_sources": active,
        "total_records": 0 if unique is None or unique.empty else int(len(unique)),
        "last_24h": last_24h,
        "last_7d": last_7d,
        "region_count": regions,
        "updated": datetime.now(DISPLAY_TZ).strftime("%d.%m.%Y %H:%M"),
    }
