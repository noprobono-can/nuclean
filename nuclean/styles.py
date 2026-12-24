from __future__ import annotations

import streamlit as st

from nuclean.brand import asset

BG = asset("nuclear-bg-hero.jpg")

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

[data-testid="stStatusWidget"],
[data-testid="stDecoration"],
[data-testid="stToolbar"],
[data-testid="stHeader"],
section[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"] {{
  display: none !important;
}}

:root {{
  --bg: #0b1220;
  --card: #121a2b;
  --line: rgba(148, 163, 184, 0.16);
  --cyan: #67e8f9;
  --text: #f8fafc;
  --muted: #94a3b8;
}}

html, body, .stApp {{
  color: var(--text) !important;
  font-family: Inter, "Segoe UI", sans-serif !important;
}}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
  background: #0b1220 !important;
}}

.block-container {{
  max-width: 1240px !important;
  padding-top: 1rem !important;
  padding-left: 1.5rem !important;
  padding-right: 1.5rem !important;
}}

h1, h2, h3, h4, p, label, span, div {{ font-family: Inter, "Segoe UI", sans-serif; }}

.logo-lockup {{
  display: flex; align-items: center; gap: 10px;
}}
.logo-circle {{
  height: 30px; width: auto; display: block;
}}
.logo-word {{
  height: 24px; width: auto; display: block;
}}
.logo-hero {{
  flex-direction: column; align-items: flex-start; gap: 14px; margin-bottom: 18px;
}}
.logo-hero .logo-circle {{ height: 78px; }}
.logo-hero .logo-word {{ height: 46px; }}

div[data-testid="stHorizontalBlock"]:has(.nuc-brand) {{
  align-items: stretch;
  background: #10192b;
  border: 1px solid var(--line);
  border-radius: 6px;
  padding: 0 12px 0 14px;
  margin: 0 0 14px;
  min-height: 52px;
  overflow: hidden;
}}
div[data-testid="stHorizontalBlock"]:has(.nuc-brand) [data-testid="stColumn"] {{
  display: flex;
  align-items: center;
  justify-content: flex-start;
  min-height: 52px;
}}
div[data-testid="stHorizontalBlock"]:has(.nuc-brand) [data-testid="stVerticalBlock"],
div[data-testid="stHorizontalBlock"]:has(.nuc-brand) [data-testid="stElementContainer"],
div[data-testid="stHorizontalBlock"]:has(.nuc-brand) [data-testid="stMarkdown"],
div[data-testid="stHorizontalBlock"]:has(.nuc-brand) [data-testid="stMarkdown"] > div {{
  display: flex;
  align-items: center;
  width: 100%;
  min-height: 30px;
}}
div[data-testid="stHorizontalBlock"]:has(.nuc-brand) [data-testid="stMarkdownContainer"] {{
  margin: 0 !important;
  display: flex;
  align-items: center;
}}
.nuc-brand {{ display: flex; align-items: center; min-height: 30px; height: 30px; }}
.login-brand {{ min-height: 30px; height: 30px; }}
.nuc-brand .logo-lockup {{ height: 30px; align-items: center; }}
.nuc-meta {{
  display: flex; flex-wrap: nowrap; justify-content: flex-end; align-items: center; gap: 0 12px;
  color: var(--muted); font-size: 0.72rem; letter-spacing: 0.02em; white-space: nowrap;
}}
.nuc-meta span + span::before {{
  content: "";
  display: inline-block; width: 1px; height: 10px;
  background: rgba(148,163,184,0.35); margin-right: 12px; vertical-align: middle;
}}
.nuc-lang, .nuc-logout {{ display: none; }}

.login-hero {{
  min-height: 460px;
  padding: 36px;
  background:
    linear-gradient(180deg, rgba(11,18,32,0.38), rgba(11,18,32,0.88)),
    url("{BG}") center/cover;
  border: 1px solid var(--line);
  border-radius: 8px;
}}
.login-hero h1 {{
  font-size: 2rem; line-height: 1.2; margin: 10px 0 12px; color: #f8fafc; font-weight: 600;
}}
.login-hero p {{ color: #cbd5e1; line-height: 1.55; }}

.site-hero {{
  position: relative; overflow: hidden; border-radius: 8px; min-height: 248px;
  margin: 0 0 16px; border: 1px solid var(--line);
  background: url("{BG}") center/cover;
}}
.site-hero:after {{
  content: ""; position: absolute; inset: 0;
  background: linear-gradient(90deg, rgba(11,18,32,0.90), rgba(11,18,32,0.38));
}}
.site-hero-copy {{
  position: relative; z-index: 1; padding: 36px 34px; max-width: 640px;
}}
.site-hero h1 {{
  font-size: 2rem; line-height: 1.18; margin: 8px 0 12px; color: #f8fafc; font-weight: 600;
}}
.site-hero p {{ color: #d6deea; line-height: 1.55; max-width: 520px; }}

.edition-label {{
  color: #7dd3fc; font-size: 0.7rem; letter-spacing: 0.14em; font-weight: 600;
}}
.intel-action {{
  display: inline-flex; margin-top: 18px; padding: 0;
  color: #99f6e4 !important; text-decoration: none;
  font-weight: 600; font-size: 0.88rem; letter-spacing: 0.01em;
  border-bottom: 1px solid rgba(153,246,228,0.45);
}}

.intel-stats {{
  display: grid; grid-template-columns: repeat(4, minmax(0,1fr));
  gap: 0; margin-bottom: 18px;
  background: #121a2b; border: 1px solid var(--line); border-radius: 8px; overflow: hidden;
}}
.intel-stats div {{
  padding: 14px 16px; border-right: 1px solid var(--line);
}}
.intel-stats div:last-child {{ border-right: 0; }}
.intel-stats span {{ color: var(--muted); font-size: 0.68rem; letter-spacing: 0.08em; }}
.intel-stats strong {{ display: block; font-size: 1.35rem; margin-top: 6px; font-weight: 600; }}

.brief-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 12px; margin: 8px 0 18px; }}
.brief-card, .entity-card, .news-item {{
  background: #121a2b; border: 1px solid var(--line); border-radius: 8px;
}}
.brief-card {{ display: block; overflow: hidden; padding: 0; text-decoration: none; color: inherit !important; min-height: 0; }}
.brief-card img, .brief-thumb {{ width: 100%; height: 132px; object-fit: cover; display: block; }}
.brief-thumb.thumb-logo, .news-thumb.thumb-logo, .entity-thumb.thumb-logo {{
  object-fit: contain; background: #0b1220; padding: 22px; box-sizing: border-box;
}}
.brief-thumb.thumb-logo {{ padding: 28px 36px; }}
.brief-card .brief-body {{ padding: 14px 16px 16px; }}
.brief-card:hover {{ border-color: rgba(125,211,252,0.4); }}
.brief-meta {{ display: flex; justify-content: space-between; color: #7dd3fc; font-size: 0.72rem; }}
.brief-title {{ margin: 10px 0; font-weight: 600; line-height: 1.4; }}
.brief-source {{ color: var(--muted); font-size: 0.78rem; }}

iframe[data-testid="stIFrame"] {{
  width: 100% !important; min-height: 1400px;
  border: 1px solid var(--line); border-radius: 8px; background: #020617;
}}
.workspace-heading {{ margin: 8px 0 14px; }}
.workspace-heading h2 {{ margin: 4px 0; font-size: 1.15rem; font-weight: 600; }}
.workspace-heading p {{ color: var(--muted); margin: 0; }}

.news-item, .entity-card {{
  padding: 0; margin-bottom: 10px; overflow: hidden;
}}
.news-item, .entity-card {{
  display: grid; grid-template-columns: 196px 1fr; gap: 0; align-items: stretch;
}}
.news-thumb, .entity-thumb {{
  width: 100%; height: 100%; min-height: 124px; object-fit: cover; display: block;
  border: 0; border-radius: 0;
}}
.news-body, .entity-body {{ padding: 14px 16px; }}
.news-item a, .entity-card a {{ color: var(--text) !important; text-decoration: none; font-weight: 600; }}
.news-meta {{ color: var(--muted); font-size: 0.78rem; margin-top: 6px; }}
.news-summary {{ color: #cbd5e1; font-size: 0.86rem; line-height: 1.45; margin-top: 8px; }}
.news-alts {{ display: flex; flex-wrap: wrap; gap: 6px 10px; margin-top: 8px; }}
.news-alts span {{ color: var(--muted); font-size: 0.72rem; }}
.news-alts a {{ color: #7dd3fc !important; font-size: 0.74rem; font-weight: 500 !important; }}
.entity-card p {{ color: #cbd5e1; font-size: 0.9rem; line-height: 1.5; margin: 8px 0; }}
.chip {{
  display: inline-block; border: 1px solid var(--line); border-radius: 4px;
  padding: 2px 7px; font-size: 0.72rem; color: #bae6fd; margin-right: 6px;
}}

div[data-testid="stForm"] {{
  background: #121a2b;
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 22px 22px 10px;
  min-height: 0;
}}
div[data-testid="stHorizontalBlock"] {{ align-items: stretch; }}

div[data-testid="stTabs"] [data-baseweb="tab-list"] {{
  gap: 4px; border-bottom: 1px solid var(--line); margin-bottom: 14px;
}}
div[data-testid="stTabs"] button {{
  color: var(--muted) !important; font-weight: 500 !important;
  border-radius: 0 !important; background: transparent !important;
  padding: 8px 12px !important;
}}
div[data-testid="stTabs"] button[aria-selected="true"] {{
  color: #f8fafc !important; border-bottom: 2px solid #67e8f9 !important;
}}

.stButton button, .stDownloadButton button, .stFormSubmitButton button {{
  border-radius: 4px !important;
  border: 1px solid rgba(148,163,184,0.28) !important;
  background: transparent !important;
  color: #e2e8f0 !important;
  font-weight: 500 !important;
  min-height: 34px !important;
}}
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"],
[data-testid="stBaseButton-primary"] {{
  background: #134e4a !important;
  border: 1px solid #0f766e !important;
  color: #f8fafc !important;
}}
div[data-testid="stElementContainer"]:has(.nuc-lang),
div[data-testid="stElementContainer"]:has(.nuc-logout) {{
  display: none !important;
}}
div[data-testid="stHorizontalBlock"]:has(.nuc-lang) {{
  align-items: center;
}}
div[data-testid="stColumn"]:has(.nuc-lang-tr) .stButton button,
div[data-testid="stColumn"]:has(.nuc-lang-en) .stButton button,
div[data-testid="stColumn"]:has(.nuc-lang-tr) [data-testid="stBaseButton-primary"],
div[data-testid="stColumn"]:has(.nuc-lang-en) [data-testid="stBaseButton-primary"],
div[data-testid="stColumn"]:has(.nuc-lang-tr) [data-testid="stBaseButton-secondary"],
div[data-testid="stColumn"]:has(.nuc-lang-en) [data-testid="stBaseButton-secondary"] {{
  min-height: 28px !important;
  min-width: 36px !important;
  padding: 0 6px !important;
  font-size: 0.72rem !important;
  font-weight: 600 !important;
  letter-spacing: 0.1em !important;
  border-radius: 0 !important;
  background: transparent !important;
  border: 0 !important;
  border-bottom: 2px solid transparent !important;
  color: #94a3b8 !important;
  box-shadow: none !important;
}}
div[data-testid="stColumn"]:has(.nuc-lang-tr) .stButton button[kind="primary"],
div[data-testid="stColumn"]:has(.nuc-lang-en) .stButton button[kind="primary"],
div[data-testid="stColumn"]:has(.nuc-lang-tr) [data-testid="stBaseButton-primary"],
div[data-testid="stColumn"]:has(.nuc-lang-en) [data-testid="stBaseButton-primary"] {{
  background: transparent !important;
  border: 0 !important;
  border-bottom: 2px solid #67e8f9 !important;
  color: #f8fafc !important;
}}
div[data-testid="stColumn"]:has(.nuc-logout) .stButton button,
div[data-testid="stColumn"]:has(.nuc-logout) [data-testid="stBaseButton-secondary"] {{
  min-height: 28px !important;
  padding: 0 2px 0 14px !important;
  font-size: 0.78rem !important;
  font-weight: 500 !important;
  letter-spacing: 0.01em !important;
  background: transparent !important;
  border: 0 !important;
  border-left: 1px solid rgba(148,163,184,0.28) !important;
  border-radius: 0 !important;
  color: #cbd5e1 !important;
  box-shadow: none !important;
  justify-content: flex-start !important;
}}
div[data-testid="stColumn"]:has(.nuc-logout) .stButton button:hover,
div[data-testid="stColumn"]:has(.nuc-logout) [data-testid="stBaseButton-secondary"]:hover {{
  color: #f8fafc !important;
  background: transparent !important;
}}

@media (max-width: 900px) {{
  .brief-grid, .intel-stats {{ grid-template-columns: 1fr; }}
  .intel-stats div {{ border-right: 0; border-bottom: 1px solid var(--line); }}
  .nuc-meta {{ justify-content: flex-start; flex-wrap: wrap; white-space: normal; }}
  .logo-hero .logo-word {{ height: 34px; }}
  .nuc-brand .logo-word {{ height: 22px; }}
  .news-item, .entity-card {{ grid-template-columns: 1fr; }}
  .news-thumb, .entity-thumb {{ height: 148px; min-height: 148px; }}
}}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
