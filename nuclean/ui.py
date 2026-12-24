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
from nuclean.config import ROLE_META, simulator_origin
from nuclean.data import ACADEMIC, CATALOGUE, COMPANIES, RESEARCH, SOURCES
from nuclean.i18n import lang, loc, t
from nuclean.media import clean_image_url, fill_page_images, page_image
from nuclean.news import clear_news, dashboard_stats, load_news, plain_text, refresh_news, unique_news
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
    fallback = ""
    alt = ""
    if not src:
        src = _photo(asset("nuclean_circle_fine.png"))
        fallback = " thumb-logo"
        alt = "NUCLEAN"
    return (
        f'<img class="{css}{fallback}" src="{src}" alt="{alt}" '
        f'referrerpolicy="no-referrer" loading="lazy">'
    )


def _news_photo(row) -> str:
    return _safe_url(clean_image_url(str(row.get("image_url") or "")))


def _source_label(row) -> str:
    sources = row.get("sources")
    if isinstance(sources, list) and sources:
        primary = str(sources[0])
    else:
        primary = str(row.get("source") or "")
    count = int(row.get("source_count") or 1)
    if count > 1:
        return f"{primary} · {t('source_many').format(n=count)}"
    return primary


def _alt_sources(row) -> str:
    items = row.get("alt_items")
    if not isinstance(items, list) or not items:
        return ""
    links = []
    for item in items:
        url = _safe_url(str(item.get("link") or ""))
        label = html.escape(str(item.get("source") or item.get("title") or ""))
        if not label:
            continue
        if url:
            links.append(f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{label}</a>')
        else:
            links.append(f"<span>{label}</span>")
    if not links:
        return ""
    return f'<div class="news-alts"><span>{html.escape(t("also_sources"))}</span>{"".join(links)}</div>'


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


def _set_lang(code: str) -> None:
    st.session_state["lang"] = code
    for key in list(st.session_state):
        if str(key).startswith(("news_region", "news_group", "co_type")):
            st.session_state.pop(key, None)
    st.rerun()


def render_login() -> None:
    inject_css()
    brand, _, lang_tr, lang_en = st.columns([4.4, 4.0, 0.52, 0.52], vertical_alignment="center")
    with brand:
        st.markdown(f'<div class="nuc-brand login-brand">{logo_lockup()}</div>', unsafe_allow_html=True)
    with lang_tr:
        st.markdown('<span class="nuc-lang nuc-lang-tr"></span>', unsafe_allow_html=True)
        if st.button("TR", key="login_tr", type="primary" if lang() == "tr" else "secondary"):
            _set_lang("tr")
    with lang_en:
        st.markdown('<span class="nuc-lang nuc-lang-en"></span>', unsafe_allow_html=True)
        if st.button("EN", key="login_en", type="primary" if lang() == "en" else "secondary"):
            _set_lang("en")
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
    brand, meta, lang_tr, lang_en, sign_out = st.columns([2.6, 3.3, 0.42, 0.42, 1.2], vertical_alignment="center")
    with brand:
        st.markdown(f'<div class="nuc-brand">{logo_lockup()}</div>', unsafe_allow_html=True)
    with meta:
        st.markdown(
            f'<div class="nuc-meta"><span>{html.escape(t("app_sub"))}</span>'
            f'<span>{html.escape(user.get("username", ""))}</span>'
            f'<span>{html.escape(stats.get("updated", ""))}</span>'
            f'<span>{stats.get("active_sources", 0)}/{stats.get("total_sources", 0)} {html.escape(t("ok_sources"))}</span></div>',
            unsafe_allow_html=True,
        )
    with lang_tr:
        st.markdown('<span class="nuc-lang nuc-lang-tr"></span>', unsafe_allow_html=True)
        if st.button("TR", key="hdr_tr", type="primary" if lang() == "tr" else "secondary"):
            _set_lang("tr")
    with lang_en:
        st.markdown('<span class="nuc-lang nuc-lang-en"></span>', unsafe_allow_html=True)
        if st.button("EN", key="hdr_en", type="primary" if lang() == "en" else "secondary"):
            _set_lang("en")
    with sign_out:
        st.markdown('<span class="nuc-logout"></span>', unsafe_allow_html=True)
        if st.button(t("logout"), key="hdr_out"):
            logout()
            st.rerun()


def _hero(stats: dict) -> None:
    st.markdown(
        f"""
<section class="site-hero">
  <div class="site-hero-copy">
    <div class="edition-label">{html.escape(t("hero_kicker"))}</div>
    <h1>{html.escape(t("hero_title"))}</h1>
    <p>{html.escape(t("hero_lead"))}</p>
    <a class="intel-action" href="#main-tabs">{html.escape(t("hero_cta"))}</a>
  </div>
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
    rows = unique_news(news).head(3)
    cards = []
    for _, row in rows.iterrows():
        url = _safe_url(str(row.get("link") or ""))
        title = html.escape(plain_text(str(row.get("title") or "")))
        source = html.escape(_source_label(row))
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


def _restricted() -> None:
    st.warning(f"{t('restricted')} {t('restricted_hint')} ({t('current_plan')}: {current_role()})")


def render_news(news: pd.DataFrame) -> None:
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
        region = st.selectbox(t("region"), regions, key=f"news_region_{lang()}")
    with c2:
        group = st.selectbox(t("topic"), groups, key=f"news_group_{lang()}")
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
    frame = unique_news(frame).head(80)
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
        st.markdown(
            f'<article class="news-item">{thumb}'
            f'<div class="news-body">{link}<div class="news-meta">'
            f'<span class="chip">{html.escape(str(row.get("region") or ""))}</span>'
            f'<span class="chip">{html.escape(str(row.get("group") or ""))}</span>'
            f'{html.escape(_source_label(row))} · {html.escape(stamp)}</div>'
            f'{_alt_sources(row)}'
            f'{f"<div class=\"news-summary\">{summary}</div>" if summary else ""}</div></article>',
            unsafe_allow_html=True,
        )
    pdf = build_brief_pdf(frame.to_dict("records"))
    st.download_button("PDF", data=pdf, file_name="nuclean-smr-brief.pdf", mime="application/pdf")


def render_companies(news: pd.DataFrame) -> None:
    q = st.text_input(t("search"), key="co_q")
    kind = st.selectbox(t("topic"), [t("all")] + sorted({loc(c, "type") for c in COMPANIES}), key=f"co_type_{lang()}")
    for row in COMPANIES:
        if kind != t("all") and loc(row, "type") != kind:
            continue
        blob = f"{row['name']} {loc(row, 'summary')} {row['country']}".lower()
        if q.strip() and q.strip().lower() not in blob:
            continue
        url = _safe_url(row.get("url", ""))
        link = f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(t("open"))}</a>' if url else ""
        thumb = _thumb(_entity_photo(url, news, row["name"]), "entity-thumb")
        st.markdown(
            f'<article class="entity-card">{thumb}'
            f'<div class="entity-body"><strong>{html.escape(row["name"])}</strong>'
            f'<div class="news-meta"><span class="chip">{html.escape(loc(row, "type"))}</span>'
            f'<span class="chip">{html.escape(row["country"])}</span></div>'
            f'<p>{html.escape(loc(row, "summary"))}</p>{link}</div></article>',
            unsafe_allow_html=True,
        )


def _ref_cards(rows: list[dict], news: pd.DataFrame, *, news_fallback: bool = True) -> None:
    for row in rows:
        url = _safe_url(row.get("url", ""))
        link = f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(t("open"))}</a>' if url else ""
        photo = _entity_photo(url, news, row["org"]) if news_fallback else (page_image(url) if url else "")
        thumb = _thumb(photo, "entity-thumb")
        st.markdown(
            f'<article class="entity-card">{thumb}'
            f'<div class="entity-body"><strong>{html.escape(loc(row, "title"))}</strong>'
            f'<div class="news-meta"><span class="chip">{html.escape(row["org"])}</span>'
            f'<span class="chip">{html.escape(loc(row, "kind"))}</span></div>'
            f'<p>{html.escape(loc(row, "summary"))}</p>{link}</div></article>',
            unsafe_allow_html=True,
        )


def render_academic(news: pd.DataFrame) -> None:
    if not is_pro_or_above():
        _restricted()
        return
    _ref_cards(ACADEMIC, news)
    st.markdown(
        f'<div class="workspace-heading"><h2>{html.escape(t("research_heading"))}</h2>'
        f'<p>{html.escape(t("research_lead"))}</p></div>',
        unsafe_allow_html=True,
    )
    _ref_cards(RESEARCH, news, news_fallback=False)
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


def render_sources(news: pd.DataFrame) -> None:
    if not is_pro_or_above():
        _restricted()
        return
    for row in SOURCES:
        url = _safe_url(row.get("url", ""))
        link = f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(t("open"))}</a>' if url else ""
        thumb = _thumb(_entity_photo(url, news, row["org"]), "entity-thumb")
        st.markdown(
            f'<article class="entity-card">{thumb}'
            f'<div class="entity-body"><strong>{html.escape(loc(row, "title"))}</strong>'
            f'<div class="news-meta"><span class="chip">{html.escape(row["org"])}</span>'
            f'<span class="chip">{html.escape(loc(row, "kind"))}</span></div>'
            f'<p>{html.escape(loc(row, "summary"))}</p>{link}</div></article>',
            unsafe_allow_html=True,
        )


def render_simulator() -> None:
    st.caption(t("disclaimer"))
    origin = simulator_origin()
    b1, b2, b3 = st.columns(3)
    with b1:
        st.link_button(t("sim_open"), f"{origin}/index.html")
    with b2:
        st.link_button(t("sim_blend"), f"{origin}/smr-blend.html")
    with b3:
        st.link_button(t("sim_mobile"), f"{origin}/smr-mobil.html")
    components.iframe(f"{origin}/index.html?embed=1", height=1400, scrolling=True)


def render_settings(news: pd.DataFrame) -> None:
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
            st.caption(f"{len(unique_news(news))} {t('articles')}")


def render_main() -> None:
    inject_css()
    with st.spinner("NUCLEAN"):
        news, status = load_news()
        fill_page_images(
            [row.get("url", "") for row in COMPANIES]
            + [row.get("url", "") for row in ACADEMIC]
            + [row.get("url", "") for row in RESEARCH]
            + [row.get("url", "") for row in SOURCES]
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
        t("tab_sources"),
        t("tab_sim"),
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
        render_sources(news)
    with rendered[4]:
        render_simulator()
    with rendered[5]:
        render_settings(news)
