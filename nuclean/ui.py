from __future__ import annotations

import html
from urllib.parse import urlparse

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from nuclean.auth import (
    add_user,
    current_role,
    current_user,
    is_admin,
    is_pro_or_above,
    list_users,
    login_user,
    logout,
    set_password,
    authenticate,
)
from nuclean.brand import asset, logo_lockup
from nuclean.chat import answer
from nuclean.config import ROLE_META, simulator_origin
from nuclean.data import ACADEMIC, CATALOGUE, COMPANIES, COUNTRIES, SOURCES
from nuclean.i18n import lang, loc, t
from nuclean.media import clean_image_url, fill_page_images, page_image
from nuclean.news import clear_news, dashboard_stats, load_news, plain_text, refresh_news
from nuclean.pdf_report import build_brief_pdf
from nuclean.styles import inject_css


def _safe_url(url: str) -> str:
    try:
        parsed = urlparse(url)
        if parsed.scheme in {"http", "https"} and parsed.netloc:
            return url
    except Exception:
        return ""
    return ""


def _photo(url: str) -> str:
    return html.escape(url, quote=True) if url else ""


def _thumb(url: str, css: str) -> str:
    src = _photo(url)
    if not src:
        return ""
    return f'<img class="{css}" src="{src}" alt="" referrerpolicy="no-referrer" loading="lazy">'


def _news_photo(row) -> str:
    return _safe_url(clean_image_url(str(row.get("image_url") or "")))


def _first_news_photo(news: pd.DataFrame, region: str = "") -> str:
    if news.empty or "image_url" not in news.columns:
        return ""
    frame = news
    if region:
        frame = news[news["region"] == region]
    for _, row in frame.sort_values("published_at", ascending=False, na_position="last").iterrows():
        photo = _news_photo(row)
        if photo:
            return photo
    return ""


def _entity_photo(url: str, news: pd.DataFrame | None = None, hint: str = "") -> str:
    photo = page_image(url) if url else ""
    if photo:
        return photo
    if news is None or news.empty or not hint:
        return ""
    needle = hint.lower()
    for _, row in news.sort_values("published_at", ascending=False, na_position="last").iterrows():
        blob = f"{row.get('title','')} {row.get('source','')}".lower()
        if needle in blob:
            found = _news_photo(row)
            if found:
                return found
    return ""


def render_login() -> None:
    inject_css()
    _, lang_tr, lang_en = st.columns([6.4, 0.8, 0.8])
    with lang_tr:
        if st.button("TR", width="stretch"):
            st.session_state["lang"] = "tr"
            st.rerun()
    with lang_en:
        if st.button("EN", width="stretch"):
            st.session_state["lang"] = "en"
            st.rerun()
    left, right = st.columns([1.08, 0.92], gap="large")
    with left:
        st.markdown(
            f"""
<section class="login-hero">
  {logo_lockup(size="hero")}
  <div class="edition-label">{html.escape(t("login_kicker"))}</div>
  <h1>{html.escape(t("login_title"))}</h1>
  <p>{html.escape(t("login_lead"))}</p>
</section>
""",
            unsafe_allow_html=True,
        )
    with right:
        with st.form("login_form"):
            username = st.text_input(t("username"))
            password = st.text_input(t("password"), type="password")
            submitted = st.form_submit_button(t("sign_in"), type="primary", width="stretch")
        if submitted:
            user = authenticate(username, password)
            if user:
                login_user(user)
                st.rerun()
            st.error(t("login_fail"))


def _header(stats: dict) -> None:
    user = current_user()
    st.markdown(
        f"""
<div class="nuc-top">
  {logo_lockup()}
  <div class="nuc-meta">{html.escape(t("app_sub"))}<br>{html.escape(user.get("username",""))} · {html.escape(stats.get("updated",""))}<br>{stats.get("active_sources",0)}/{stats.get("total_sources",0)} {html.escape(t("ok_sources"))}</div>
</div>
""",
        unsafe_allow_html=True,
    )
    c1, c2, c3, c4 = st.columns([5, 1, 1, 1])
    with c2:
        if st.button("TR", key="hdr_tr", width="stretch"):
            st.session_state["lang"] = "tr"
            st.rerun()
    with c3:
        if st.button("EN", key="hdr_en", width="stretch"):
            st.session_state["lang"] = "en"
            st.rerun()
    with c4:
        if st.button(t("logout"), key="hdr_out", width="stretch"):
            logout()
            st.rerun()


def _hero(stats: dict) -> None:
    total = int(stats.get("total_sources", 0))
    active = int(stats.get("active_sources", 0))
    coverage = max(0, min(100, round(active / total * 100))) if total else 0
    st.markdown(
        f"""
<section class="site-hero">
  <div class="site-hero-copy">
    {logo_lockup(size="hero")}
    <div class="edition-label">{html.escape(t("hero_brand"))}</div>
    <h1>{html.escape(t("hero_title"))}</h1>
    <p>{html.escape(t("hero_lead"))}</p>
    <a class="intel-action" href="#main-tabs">{html.escape(t("hero_cta"))}</a>
  </div>
</section>
<div class="visual-grid">
  <article class="visual-card"><img src="{asset("misyon.jpg")}" alt=""><div><strong>{html.escape(t("visual_smr"))}</strong><p>{html.escape(t("visual_smr_lead"))}</p></div></article>
  <article class="visual-card"><img src="{asset("vizyon.jpg")}" alt=""><div><strong>{html.escape(t("visual_data"))}</strong><p>{html.escape(t("visual_data_lead"))}</p></div></article>
  <article class="visual-card"><img src="{asset("nuclear-bg-hero.jpg")}" alt=""><div><strong>{html.escape(t("visual_future"))}</strong><p>{html.escape(t("visual_future_lead"))}</p></div></article>
</div>
<section class="intel-hero">
  <div class="intel-copy">
    <div class="edition-label">{html.escape(t("hero_kicker"))}</div>
    <p>{html.escape(t("hero_lead"))}</p>
  </div>
  <aside class="coverage-panel">
    <div class="edition-label">{html.escape(t("sources"))}</div>
    <div class="coverage-number">{total}<span>{html.escape(t("sources"))}</span></div>
    <div>{html.escape(t("ok_sources"))} <b>{active}/{total}</b> · {coverage}%</div>
    <div class="coverage-bar"><span style="width:{coverage}%"></span></div>
  </aside>
</section>
<div class="intel-stats">
  <div><span>{html.escape(t("library"))}</span><strong>{int(stats.get("total_records",0)):,}</strong></div>
  <div><span>{html.escape(t("last_24h"))}</span><strong>{int(stats.get("last_24h",0)):,}</strong></div>
  <div><span>{html.escape(t("regions"))}</span><strong>{int(stats.get("region_count",0))}</strong></div>
  <div><span>{html.escape(t("last_7d"))}</span><strong>{int(stats.get("last_7d",0)):,}</strong></div>
</div>
""",
        unsafe_allow_html=True,
    )


def _highlights(news: pd.DataFrame) -> None:
    if news.empty:
        return
    rows = news.sort_values("published_at", ascending=False, na_position="last").drop_duplicates("title").head(3)
    cards = []
    for _, row in rows.iterrows():
        url = _safe_url(str(row.get("link") or ""))
        title = html.escape(plain_text(str(row.get("title") or "")))
        source = html.escape(str(row.get("source") or ""))
        group = html.escape(str(row.get("group") or ""))
        tag = "a" if url else "article"
        attrs = f' href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer"' if url else ""
        photo = _thumb(_news_photo(row), "brief-thumb")
        cards.append(
            f'<{tag} class="brief-card"{attrs}>{photo}'
            f'<div class="brief-body"><div class="brief-meta"><span>{group}</span><span>{source}</span></div>'
            f'<div class="brief-title">{title}</div><div class="brief-source">{html.escape(t("open"))}</div></div></{tag}>'
        )
    st.markdown(
        f'<div class="workspace-heading"><h2>{html.escape(t("digest"))}</h2></div><div class="brief-grid">{"".join(cards)}</div>',
        unsafe_allow_html=True,
    )


def _heading(title: str, desc: str, number: str, art: str = "") -> None:
    safe_art = _photo(art).replace("'", "%27")
    style = f" style=\"background-image:url('{safe_art}')\"" if art else ""
    st.markdown(
        f'<section class="section-banner"{style}><div>'
        f'<div class="workspace-eyebrow">NUCLEAN / {number}</div>'
        f"<h2>{html.escape(title)}</h2><p>{html.escape(desc)}</p></div></section>",
        unsafe_allow_html=True,
    )


def _restricted() -> None:
    st.warning(f"{t('restricted')} {t('restricted_hint')} ({t('current_plan')}: {current_role()})")


def render_news(news: pd.DataFrame) -> None:
    _heading(t("tab_news"), t("news_desc"), "01", _first_news_photo(news))
    if st.button(t("refresh"), key="news_refresh"):
        with st.spinner(t("refresh")):
            refresh_news()
        st.rerun()
    if news.empty:
        st.warning(t("empty_news"))
        return
    c1, c2, c3 = st.columns([2, 2, 3])
    regions = [t("all")] + sorted({str(x) for x in news["region"].dropna().unique()})
    groups = [t("all")] + sorted({str(x) for x in news["group"].dropna().unique()})
    with c1:
        region = st.selectbox(t("region"), regions, key="news_region")
    with c2:
        group = st.selectbox(t("topic"), groups, key="news_group")
    with c3:
        keyword = st.text_input(t("search"), key="news_kw")
    frame = news.copy()
    if region != t("all"):
        frame = frame[frame["region"] == region]
    if group != t("all"):
        frame = frame[frame["group"] == group]
    if keyword.strip():
        q = keyword.strip().lower()
        mask = (
            frame["title"].fillna("").str.lower().str.contains(q, regex=False)
            | frame["summary"].fillna("").str.lower().str.contains(q, regex=False)
            | frame["source"].fillna("").str.lower().str.contains(q, regex=False)
        )
        frame = frame[mask]
    frame = frame.sort_values("published_at", ascending=False, na_position="last").head(80)
    if frame.empty:
        st.info(t("no_results"))
        return
    for _, row in frame.iterrows():
        url = _safe_url(str(row.get("link") or ""))
        title_plain = plain_text(str(row.get("title") or ""))
        summary_plain = plain_text(str(row.get("summary") or ""))
        if summary_plain.lower().startswith(title_plain.lower()):
            summary_plain = summary_plain[len(title_plain):].strip(" -–|")
        title_key = "".join(ch for ch in title_plain.lower() if ch.isalnum())
        summary_key = "".join(ch for ch in summary_plain.lower() if ch.isalnum())
        if not summary_plain or summary_key.startswith(title_key[:48]) or title_key.startswith(summary_key[:48]):
            summary_plain = ""
        title = html.escape(title_plain)
        summary = html.escape(summary_plain[:280])
        published = row.get("published_at")
        stamp = ""
        if pd.notna(published):
            stamp = pd.Timestamp(published).tz_convert("Europe/Istanbul").strftime("%d.%m.%Y %H:%M")
        link = f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{title}</a>' if url else title
        thumb = _thumb(_news_photo(row), "news-thumb")
        card = "news-item" if thumb else "news-item no-thumb"
        st.markdown(
            f'<article class="{card}">{thumb}'
            f'<div class="news-body">{link}<div class="news-meta">'
            f'<span class="chip">{html.escape(str(row.get("region") or ""))}</span>'
            f'<span class="chip">{html.escape(str(row.get("group") or ""))}</span>'
            f'{html.escape(str(row.get("source") or ""))} · {html.escape(stamp)}</div>'
            f'{f"<div class=\"news-summary\">{summary}</div>" if summary else ""}</div></article>',
            unsafe_allow_html=True,
        )
    pdf = build_brief_pdf(frame.to_dict("records"))
    st.download_button("PDF", data=pdf, file_name="nuclean-smr-brief.pdf", mime="application/pdf")


def render_companies(news: pd.DataFrame) -> None:
    heading = ""
    for row in COMPANIES:
        heading = _entity_photo(row.get("url", ""), news, row["name"])
        if heading:
            break
    _heading(t("tab_companies"), t("companies_desc"), "02", heading)
    q = st.text_input(t("search"), key="co_q")
    kind = st.selectbox(t("topic"), [t("all")] + sorted({loc(c, "type") for c in COMPANIES}), key="co_type")
    for row in COMPANIES:
        if kind != t("all") and loc(row, "type") != kind:
            continue
        blob = f"{row['name']} {loc(row, 'summary')} {row['country']}".lower()
        if q.strip() and q.strip().lower() not in blob:
            continue
        url = _safe_url(row.get("url", ""))
        link = f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(t("open"))}</a>' if url else ""
        thumb = _thumb(_entity_photo(url, news, row["name"]), "entity-thumb")
        card = "entity-card" if thumb else "entity-card no-thumb"
        st.markdown(
            f'<article class="{card}">{thumb}'
            f'<div class="entity-body"><strong>{html.escape(row["name"])}</strong>'
            f'<div class="news-meta"><span class="chip">{html.escape(loc(row, "type"))}</span>'
            f'<span class="chip">{html.escape(row["country"])}</span></div>'
            f'<p>{html.escape(loc(row, "summary"))}</p>{link}</div></article>',
            unsafe_allow_html=True,
        )


def render_academic(news: pd.DataFrame) -> None:
    heading = _entity_photo("https://www.iaea.org/", news, "IAEA") or _first_news_photo(news)
    _heading(t("tab_academic"), t("academic_desc"), "03", heading)
    if not is_pro_or_above():
        _restricted()
        return
    for row in ACADEMIC:
        url = _safe_url(row.get("url", ""))
        link = f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(t("open"))}</a>' if url else ""
        thumb = _thumb(_entity_photo(url, news, row["org"]), "entity-thumb")
        card = "entity-card" if thumb else "entity-card no-thumb"
        st.markdown(
            f'<article class="{card}">{thumb}'
            f'<div class="entity-body"><strong>{html.escape(loc(row, "title"))}</strong>'
            f'<div class="news-meta"><span class="chip">{html.escape(row["org"])}</span>'
            f'<span class="chip">{html.escape(loc(row, "kind"))}</span></div>'
            f'<p>{html.escape(loc(row, "summary"))}</p>{link}</div></article>',
            unsafe_allow_html=True,
        )
    st.dataframe(
        pd.DataFrame(
            [
                {
                    ("Aile" if lang() == "tr" else "Family"): loc(r, "family"),
                    ("Tasarım" if lang() == "tr" else "Design"): r["design"],
                    "MWe": r["mwe"],
                    "MWt": r["mwt"],
                    ("Ömür" if lang() == "tr" else "Life"): r["life"],
                    ("Ayak izi" if lang() == "tr" else "Footprint"): loc(r, "foot"),
                }
                for r in CATALOGUE
            ]
        ),
        width="stretch",
        hide_index=True,
    )


def render_market(news: pd.DataFrame) -> None:
    _heading(t("tab_market"), t("market_desc"), "04", _first_news_photo(news, "Türkiye") or _first_news_photo(news))
    if not is_pro_or_above():
        _restricted()
        return
    for row in COUNTRIES:
        price = f"{row['price']} $/MWh" if row.get("price") else "—"
        art = _first_news_photo(news, row["region"]) or _entity_photo(row.get("url", ""), news, loc(row, "name"))
        thumb = _thumb(art, "entity-thumb")
        card = "entity-card" if thumb else "entity-card no-thumb"
        st.markdown(
            f'<article class="{card}">{thumb}'
            f'<div class="entity-body"><strong>{html.escape(loc(row, "name"))}</strong>'
            f'<div class="news-meta"><span class="chip">{html.escape(row["region"])}</span>'
            f'<span class="chip">{html.escape(price)}</span></div>'
            f'<p>{html.escape(loc(row, "auth"))}</p>'
            f'<p>{html.escape(loc(row, "note"))}</p>'
            f'<div class="news-meta">{html.escape(loc(row, "price"))}</div></div></article>',
            unsafe_allow_html=True,
        )


def render_sources(news: pd.DataFrame) -> None:
    heading = _entity_photo("https://world-nuclear-news.org/", news, "World Nuclear News") or _first_news_photo(news)
    _heading(t("tab_sources"), t("sources_desc"), "05", heading)
    if not is_pro_or_above():
        _restricted()
        return
    for row in SOURCES:
        url = _safe_url(row.get("url", ""))
        link = f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(t("open"))}</a>' if url else ""
        thumb = _thumb(_entity_photo(url, news, row["org"]), "entity-thumb")
        card = "entity-card" if thumb else "entity-card no-thumb"
        st.markdown(
            f'<article class="{card}">{thumb}'
            f'<div class="entity-body"><strong>{html.escape(loc(row, "title"))}</strong>'
            f'<div class="news-meta"><span class="chip">{html.escape(row["org"])}</span>'
            f'<span class="chip">{html.escape(loc(row, "kind"))}</span></div>'
            f'<p>{html.escape(loc(row, "summary"))}</p>{link}</div></article>',
            unsafe_allow_html=True,
        )


def render_simulator() -> None:
    _heading(t("tab_sim"), t("sim_desc"), "06", asset("nuclear-bg-hero.jpg"))
    st.caption(t("disclaimer"))
    origin = simulator_origin()
    b1, b2, b3 = st.columns(3)
    with b1:
        st.link_button(t("sim_open"), f"{origin}/index.html")
    with b2:
        st.link_button(t("sim_blend"), f"{origin}/smr-blend.html")
    with b3:
        st.link_button(t("sim_mobile"), f"{origin}/smr-mobil.html")
    components.html(
        f"""
        <iframe
          src="{origin}/index.html"
          title="NUCLEAN SMR simulator"
          style="width:100%;height:1160px;border:1px solid rgba(34,211,238,.22);border-radius:16px;background:#020617;"
        ></iframe>
        """,
        height=1180,
        scrolling=True,
    )


def render_chat() -> None:
    _heading(t("tab_chat"), t("chat_desc"), "07", asset("vizyon.jpg"))
    if not is_pro_or_above():
        _restricted()
        return
    question = st.text_area(t("ask"), key="chat_q", height=90)
    if st.button(t("send"), type="primary"):
        st.markdown(answer(question))


def render_settings(news: pd.DataFrame) -> None:
    title = t("tab_settings") if is_admin() else t("tab_account")
    _heading(title, t("settings_desc"), "08", asset("misyon.jpg"))
    user = current_user()
    meta = ROLE_META.get(current_role(), {"label": current_role(), "color": "#94a3b8"})
    st.markdown(f"**{user.get('username','')}** · {meta['label']}")
    st.caption(t("theme_note"))
    new_pw = st.text_input(t("password"), type="password", key="new_pw")
    if st.button(t("save"), key="save_pw") and new_pw:
        set_password(user["username"], new_pw)
        st.success(t("password_changed"))
    if st.button(t("refresh"), key="cfg_refresh"):
        refresh_news()
        st.rerun()
    if st.button("Cache", key="cfg_clear"):
        clear_news()
        st.success(t("cache_cleared"))
    if is_admin():
        st.subheader(t("users"))
        st.dataframe(pd.DataFrame(list_users()), width="stretch", hide_index=True)
        with st.form("new_user"):
            nu = st.text_input(t("username"))
            npw = st.text_input(t("password"), type="password")
            role = st.selectbox(t("role"), ["viewer", "pro", "demo", "admin"])
            if st.form_submit_button(t("new_user")):
                ok, msg = add_user(nu, npw, role)
                if ok:
                    st.success(t("created"))
                else:
                    st.error(msg)
        if not news.empty:
            st.caption(f"{len(news)} kayıt")


def render_main() -> None:
    inject_css()
    with st.spinner("NUCLEAN"):
        news, status = load_news()
        fill_page_images(
            [row.get("url", "") for row in COMPANIES]
            + [row.get("url", "") for row in ACADEMIC]
            + [row.get("url", "") for row in SOURCES]
            + [row.get("url", "") for row in COUNTRIES]
        )
    stats = dashboard_stats(news, status)
    _header(stats)
    _hero(stats)
    _highlights(news)
    st.markdown("<div id='main-tabs'></div>", unsafe_allow_html=True)
    tabs = [
        t("tab_news"),
        t("tab_companies"),
        t("tab_academic"),
        t("tab_market"),
        t("tab_sources"),
        t("tab_sim"),
        t("tab_chat"),
        t("tab_settings") if is_admin() else t("tab_account"),
    ]
    rendered = st.tabs(tabs)
    with rendered[0]:
        render_news(news)
    with rendered[1]:
        render_companies(news)
    with rendered[2]:
        render_academic(news)
    with rendered[3]:
        render_market(news)
    with rendered[4]:
        render_sources(news)
    with rendered[5]:
        render_simulator()
    with rendered[6]:
        render_chat()
    with rendered[7]:
        render_settings(news)
