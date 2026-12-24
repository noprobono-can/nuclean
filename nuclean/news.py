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
    text = value or ""
    if "<" in text or "&" in text:
        text = BeautifulSoup(text, "html.parser").get_text(" ", strip=True)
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


_STOP = {
    "a", "an", "the", "and", "or", "of", "for", "to", "in", "on", "at", "by", "from", "with", "as",
    "is", "are", "was", "were", "be", "been", "being", "this", "that", "these", "those", "it", "its",
    "into", "over", "after", "before", "about", "than", "then", "also", "new", "says", "said", "say",
    "will", "would", "could", "should", "may", "might", "can", "just", "more", "most", "other",
    "such", "only", "same", "both", "each", "few", "own", "so", "too", "very", "via", "versus",
    "news", "report", "reports", "according", "amid", "among", "against", "between", "during",
    "without", "within", "per", "using", "use", "used", "first",
    "ve", "veya", "ile", "icin", "için", "bir", "bu", "su", "şu", "da", "de", "ki", "mi", "mu",
    "gibi", "kadar", "daha", "cok", "çok", "olan", "olarak", "ise",
}
_COMMON = {
    "smr", "smrs", "nuclear", "reactor", "reactors", "small", "modular", "power", "plant", "plants",
    "energy", "project", "projects", "company", "companies", "stock", "stocks", "share", "shares",
    "market", "google", "global", "turkey", "turkiye", "abd", "america", "american",
    "akkuyu", "nukleer", "nükleer", "santral", "santrali", "guc", "güç", "kurumu", "ndk", "doe",
    "inl", "iaea",
}
_NAMES = (
    "marvel", "radiant", "kaleidos", "kronos", "nuscale", "bwrx", "natrium", "aurora", "oklo",
    "holtec", "hermes", "doicesti", "darlington", "clinch", "patnow", "atucha", "xenergy",
)
_ORGS = (
    "amazon", "vistra", "xenergy", "microsoft", "google", "meta", "oracle", "nuscale", "oklo",
    "holtec", "rolls", "hitachi", "gevernova", "westinghouse", "rosatom", "euas", "eüaş",
)
_PLACES = (
    "beaver", "valley", "pennsylvania", "texas", "darlington", "clinch", "doicesti", "patnow",
    "atucha", "akkuyu", "borssele", "anglesey", "idaho",
)
_SYNONYM = {
    "criticality": "critical",
    "licence": "permit",
    "license": "permit",
}


def clean_headline(title: str) -> str:
    text = plain_text(title).strip()
    text = re.sub(r"\s+[-–—]\s*$", "", text)
    text = re.sub(r"\s+[-–—]\s+.+\s+--\s+.+$", "", text)
    text = re.sub(r"\s+[-–—]\s+[^–—]{2,80}$", "", text)
    return text.strip()


def publisher_name(title: str, source: str = "") -> str:
    text = plain_text(title).strip()
    text = re.sub(r"\s+[-–—]\s*$", "", text)
    match = re.search(r"\s+[-–—]\s+([^–—]{2,80})$", text)
    if match:
        label = match.group(1).strip()
        if label and "news.google" not in label.lower():
            return label
    return str(source or "").strip()


def story_key(title: str) -> str:
    return "".join(ch for ch in clean_headline(title).lower() if ch.isalnum())


def _norm_title(title: str) -> str:
    text = clean_headline(title).lower()
    return (
        text.replace("x-energy", "xenergy")
        .replace("x energy", "xenergy")
        .replace("pątnów", "patnow")
        .replace("patnów", "patnow")
        .replace(" pa.", " pennsylvania")
        .replace(" pa ", " pennsylvania ")
    )


def _tokens(title: str) -> set[str]:
    words = re.findall(r"[a-z0-9çğıöşüâîû]+", _norm_title(title))
    out = set()
    for word in words:
        if len(word) <= 2 or word in _STOP or word.isdigit():
            continue
        out.add(_SYNONYM.get(word, word))
    return out


def _distinct(title: str) -> set[str]:
    return {word for word in _tokens(title) if word not in _COMMON}


def _names(title: str) -> set[str]:
    blob = _norm_title(title)
    return {name for name in _NAMES if name in blob}


def _orgs(title: str) -> set[str]:
    blob = _norm_title(title)
    return {name for name in _ORGS if name in blob}


def _places(title: str) -> set[str]:
    blob = _norm_title(title)
    return {name for name in _PLACES if name in blob}


def _caps(title: str) -> set[str]:
    text = _norm_title(title)
    found = set(re.findall(r"\b(\d{2,4})\s*(?:mw|mwe|gw)\b", text))
    found.update(re.findall(r"\b(\d{2,4})(?:mw|mwe|gw)\b", text))
    return found


def _update_no(title: str) -> str:
    match = re.search(r"\bupdate\s+(\d+)\b", clean_headline(title), flags=re.I)
    return match.group(1) if match else ""


def _epoch(value) -> float | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    try:
        if pd.isna(value):
            return None
    except Exception:
        pass
    try:
        return float(pd.Timestamp(value).timestamp())
    except Exception:
        return None


def _within_window(left, right, days: int = 8) -> bool:
    left_ts, right_ts = _epoch(left), _epoch(right)
    if left_ts is None or right_ts is None:
        return True
    return abs(left_ts - right_ts) <= days * 86400


def _feature(title: str, published=None, link: str = "") -> dict:
    text = str(title or "")
    return {
        "title": text,
        "key": story_key(text),
        "names": _names(text),
        "orgs": _orgs(text),
        "places": _places(text),
        "caps": _caps(text),
        "dist": _distinct(text),
        "update": _update_no(text),
        "ts": _epoch(published),
        "link": str(link or "").strip(),
    }


def _features_match(left: dict, right: dict) -> bool:
    if left["ts"] is not None and right["ts"] is not None and abs(left["ts"] - right["ts"]) > 8 * 86400:
        return False
    if left["update"] and right["update"] and left["update"] != right["update"]:
        return False
    if left["key"] and left["key"] == right["key"] and len(left["key"]) >= 16:
        return True
    if left["link"] and left["link"] == right["link"]:
        return True
    if left["names"] and right["names"] and left["names"].isdisjoint(right["names"]):
        return False
    shared = left["dist"] & right["dist"]
    if left["dist"] and right["dist"] and shared:
        jacc = len(shared) / len(left["dist"] | right["dist"])
        overlap = len(shared) / min(len(left["dist"]), len(right["dist"]))
        if left["names"] & right["names"] and len(shared) >= 2 and overlap >= 0.6:
            return True
        if len(shared) >= 3 and (jacc >= 0.40 or overlap >= 0.70):
            return True
    shared_orgs = left["orgs"] & right["orgs"]
    shared_places = bool(left["places"] & right["places"])
    left_bv = {"beaver", "valley"} <= left["places"]
    right_bv = {"beaver", "valley"} <= right["places"]
    if (left_bv and "pennsylvania" in right["places"]) or (right_bv and "pennsylvania" in left["places"]):
        shared_places = True
    shared_caps = left["caps"] & right["caps"]
    if shared_caps and shared_orgs:
        return True
    if left_bv and right_bv and shared_orgs:
        return True
    if "pennsylvania" in left["places"] and "pennsylvania" in right["places"] and shared_orgs:
        return True
    if len(shared_orgs) >= 2:
        return True
    return False


def stories_match(left_title: str, right_title: str, left_time=None, right_time=None) -> bool:
    return _features_match(_feature(left_title, left_time), _feature(right_title, right_time))


def _rank_frame(news: pd.DataFrame) -> pd.DataFrame:
    frame = news.copy()
    frame["_link"] = frame["link"].fillna("").astype(str).str.strip() if "link" in frame.columns else ""
    if "article_url" in frame.columns:
        frame["_article"] = frame["article_url"].fillna("").astype(str).str.strip()
    else:
        frame["_article"] = ""
    image_col = frame["image_url"] if "image_url" in frame.columns else ""
    frame["_image"] = pd.Series(image_col, index=frame.index).fillna("").astype(str).str.strip().ne("").astype(int)
    frame["_direct"] = (~frame["_link"].astype(str).str.contains("news.google.com", case=False, na=False)).astype(int)
    frame["_resolved"] = (
        frame["_article"].ne("") & ~frame["_article"].astype(str).str.contains("news.google.com", case=False, na=False)
    ).astype(int)
    sort_cols = ["_image", "_direct", "_resolved"]
    ascending = [False, False, False]
    if "published_at" in frame.columns:
        sort_cols.append("published_at")
        ascending.append(False)
    return frame.sort_values(sort_cols, ascending=ascending, na_position="last")


_GROUP_CACHE: dict[str, pd.DataFrame] = {}


def _news_signature(news: pd.DataFrame) -> str:
    if "id" in news.columns:
        ids = news["id"].astype(str).tolist()
    else:
        ids = [str(i) for i in news.index.tolist()]
    titles = news["title"].astype(str).tolist() if "title" in news.columns else [""] * len(news)
    return f"{len(news)}:{hash(tuple(zip(ids, titles)))}"


def group_news(news: pd.DataFrame) -> pd.DataFrame:
    if news is None or news.empty:
        return news
    signature = _news_signature(news)
    cached = _GROUP_CACHE.get(signature)
    if cached is not None:
        return cached.copy()
    ranked = _rank_frame(news)
    order = list(ranked.index)
    feats = [
        _feature(str(ranked.loc[idx].get("title") or ""), ranked.loc[idx].get("published_at"), str(ranked.loc[idx].get("link") or ""))
        for idx in order
    ]
    parent = list(range(len(order)))
    component_names = [set(feat["names"]) for feat in feats]
    component_updates = [{feat["update"]} if feat["update"] else set() for feat in feats]

    def _find(pos: int) -> int:
        while parent[pos] != pos:
            parent[pos] = parent[parent[pos]]
            pos = parent[pos]
        return pos

    def _union(left_pos: int, right_pos: int) -> None:
        left_root, right_root = _find(left_pos), _find(right_pos)
        if left_root == right_root:
            return
        if left_root > right_root:
            left_root, right_root = right_root, left_root
        left_names, right_names = component_names[left_root], component_names[right_root]
        if left_names and right_names and left_names.isdisjoint(right_names):
            return
        left_updates, right_updates = component_updates[left_root], component_updates[right_root]
        if left_updates and right_updates and left_updates.isdisjoint(right_updates):
            return
        parent[right_root] = left_root
        left_names.update(right_names)
        left_updates.update(right_updates)

    token_index: dict[str, list[int]] = {}
    key_index: dict[str, int] = {}
    link_index: dict[str, int] = {}
    for pos, feat in enumerate(feats):
        candidates: list[int] = []
        seen: set[int] = set()
        if feat["key"] and len(feat["key"]) >= 16 and feat["key"] in key_index:
            candidates.append(key_index[feat["key"]])
            seen.add(key_index[feat["key"]])
        if feat["link"] and feat["link"] in link_index:
            other = link_index[feat["link"]]
            if other not in seen:
                candidates.append(other)
                seen.add(other)
        for token in set(feat["dist"]) | set(feat["orgs"]) | set(feat["places"]) | set(feat["caps"]):
            for other in token_index.get(token, ()):
                if other not in seen:
                    candidates.append(other)
                    seen.add(other)
        for other in candidates:
            if _features_match(feat, feats[other]):
                _union(pos, other)
        if feat["key"] and len(feat["key"]) >= 16:
            key_index.setdefault(feat["key"], pos)
        if feat["link"]:
            link_index.setdefault(feat["link"], pos)
        for token in set(feat["dist"]) | set(feat["orgs"]) | set(feat["places"]) | set(feat["caps"]):
            token_index.setdefault(token, []).append(pos)

    grouped_pos: dict[int, list] = {}
    for pos, idx in enumerate(order):
        grouped_pos.setdefault(_find(pos), []).append(idx)
    clusters = [grouped_pos[root] for root in sorted(grouped_pos)]
    rows = []
    for cluster in clusters:
        members = ranked.loc[cluster]
        lead = members.iloc[0]
        record = news.loc[lead.name].to_dict()
        publishers = []
        alt_items = []
        seen_pub: set[str] = set()
        seen_link: set[str] = set()
        seen_story: set[str] = set()
        lead_key = story_key(str(news.loc[lead.name].get("title") or ""))
        for _, member in members.iterrows():
            source_row = news.loc[member.name]
            title = str(source_row.get("title") or "")
            label = publisher_name(title, str(source_row.get("source") or ""))
            link = str(source_row.get("link") or "").strip()
            key = story_key(title)
            already_pub = bool(label and label.lower() in seen_pub)
            if label and not already_pub:
                publishers.append(label)
                seen_pub.add(label.lower())
            if member.name == lead.name:
                if link:
                    seen_link.add(link)
                if key:
                    seen_story.add(key)
                continue
            if link and link in seen_link:
                continue
            if key and key in seen_story and (already_pub or not label):
                continue
            if link:
                seen_link.add(link)
            if key:
                seen_story.add(key)
            alt_items.append(
                {
                    "title": title,
                    "source": label or str(source_row.get("source") or ""),
                    "link": link,
                }
            )
        record["source_count"] = max(len(publishers), 1 + len(alt_items), 1)
        record["sources"] = publishers
        record["alt_items"] = alt_items
        if publishers:
            record["source"] = publishers[0]
        rows.append(record)
    out = pd.DataFrame(rows)
    if "published_at" in out.columns:
        out = out.sort_values("published_at", ascending=False, na_position="last")
    out = out.reset_index(drop=True)
    if len(_GROUP_CACHE) > 24:
        _GROUP_CACHE.clear()
    _GROUP_CACHE[signature] = out
    return out.copy()


def unique_news(news: pd.DataFrame) -> pd.DataFrame:
    return group_news(news)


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
