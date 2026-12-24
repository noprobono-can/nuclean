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
  --bg: #0f172a;
  --card: rgba(15, 23, 42, 0.78);
  --card-2: #1e293b;
  --line: rgba(148, 163, 184, 0.18);
  --cyan: #22d3ee;
  --emerald: #34d399;
  --violet: #a78bfa;
  --text: #f8fafc;
  --muted: #94a3b8;
}}

html, body, .stApp {{
  color: var(--text) !important;
  font-family: Inter, "Segoe UI", sans-serif !important;
}}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
  background: transparent !important;
}}

.stApp {{
  background:
    linear-gradient(180deg, rgba(15,23,42,0.92) 0%, rgba(30,41,59,0.86) 46%, rgba(15,23,42,0.94) 100%),
    url("{BG}") center/cover fixed !important;
}}

.block-container {{
  max-width: 1280px !important;
  padding-top: 1.1rem !important;
  padding-left: 1.4rem !important;
  padding-right: 1.4rem !important;
}}

h1, h2, h3, h4, p, label, span, div {{ font-family: Inter, "Segoe UI", sans-serif; }}

.logo-lockup {{
  display: flex; align-items: center; gap: 12px;
}}
.logo-circle {{
  height: 42px; width: auto; display: block;
  filter: drop-shadow(0 8px 18px rgba(34,211,238,0.28));
}}
.logo-word {{
  height: 40px; width: auto; display: block;
  filter: drop-shadow(0 8px 18px rgba(0,0,0,0.35));
}}
.logo-hero {{
  flex-direction: column; align-items: flex-start; gap: 16px; margin-bottom: 18px;
}}
.logo-hero .logo-circle {{ height: 92px; }}
.logo-hero .logo-word {{ height: 52px; }}

.nuc-top {{
  display: flex; justify-content: space-between; align-items: center; gap: 16px;
  padding: 10px 16px; margin: 0 0 18px;
  background: rgba(15,23,42,0.80);
  border: 1px solid var(--line);
  border-radius: 16px;
  backdrop-filter: blur(14px);
}}
.nuc-meta {{ color: var(--muted); font-size: 0.78rem; text-align: right; }}

.login-hero, .intel-copy, .coverage-panel, .kpi, .brief-card, .entity-card,
.login-intro, .photo-card, .section-banner, .visual-card {{
  background: rgba(15,23,42,0.78);
  border: 1px solid var(--line);
  border-radius: 18px;
  backdrop-filter: blur(12px);
}}

.login-hero {{
  min-height: 460px;
  padding: 32px;
  background:
    linear-gradient(180deg, rgba(15,23,42,0.42), rgba(15,23,42,0.86)),
    url("{BG}") center/cover;
}}
.login-hero h1 {{
  font-size: 2.15rem; line-height: 1.15; margin: 10px 0 12px;
  background: linear-gradient(90deg, #22d3ee, #34d399);
  -webkit-background-clip: text; background-clip: text; color: transparent;
}}
.login-hero p {{ color: #cbd5e1; line-height: 1.55; }}

.site-hero {{
  position: relative; overflow: hidden; border-radius: 22px; min-height: 280px;
  margin: 0 0 18px; border: 1px solid var(--line);
  background: url("{BG}") center/cover;
}}
.site-hero:after {{
  content: ""; position: absolute; inset: 0;
  background: linear-gradient(90deg, rgba(15,23,42,0.88), rgba(15,23,42,0.42));
}}
.site-hero-copy {{
  position: relative; z-index: 1; padding: 34px 32px; max-width: 720px;
}}
.site-hero h1 {{
  font-size: 2.3rem; line-height: 1.12; margin: 10px 0 12px;
}}
.site-hero h1 span {{
  background: linear-gradient(90deg, #22d3ee, #34d399);
  -webkit-background-clip: text; background-clip: text; color: transparent;
}}
.site-hero p {{ color: #cbd5e1; line-height: 1.55; }}

.edition-label {{
  color: var(--cyan); font-size: 0.72rem; letter-spacing: 0.16em; font-weight: 600;
}}
.intel-action {{
  display: inline-flex; margin-top: 16px; padding: 10px 16px; border-radius: 10px;
  background: linear-gradient(90deg, #06b6d4, #8b5cf6); color: white !important;
  text-decoration: none; font-weight: 600;
}}

.visual-grid {{
  display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 14px; margin: 0 0 18px;
}}
.visual-card {{ overflow: hidden; }}
.visual-card img {{ width: 100%; height: 148px; object-fit: cover; display: block; }}
.visual-card div {{ padding: 14px 16px 16px; }}
.visual-card strong {{ display: block; margin-bottom: 6px; }}
.visual-card p {{ margin: 0; color: var(--muted); font-size: 0.86rem; line-height: 1.45; }}

.intel-hero {{
  display: grid; grid-template-columns: 1.4fr 0.8fr; gap: 18px; margin: 8px 0 18px;
}}
.intel-copy {{ padding: 28px; }}
.intel-copy h1 {{ font-size: 2.1rem; line-height: 1.15; margin: 10px 0 12px; }}
.intel-copy p {{ color: var(--muted); line-height: 1.55; }}
.coverage-panel {{ padding: 22px; }}
.coverage-number {{ font-size: 2.4rem; font-weight: 700; margin: 18px 0 4px; }}
.coverage-number span {{ display: block; color: var(--muted); font-size: 0.85rem; font-weight: 500; }}
.coverage-bar {{ height: 6px; background: #1e293b; border-radius: 99px; overflow: hidden; margin-top: 12px; }}
.coverage-bar span {{ display: block; height: 100%; background: linear-gradient(90deg, #22d3ee, #34d399); }}

.intel-stats {{
  display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 10px; margin-bottom: 18px;
}}
.intel-stats div, .kpi {{
  background: rgba(15,23,42,0.78); border: 1px solid var(--line); border-radius: 14px; padding: 14px;
}}
.intel-stats span, .kpi span {{ color: var(--muted); font-size: 0.7rem; letter-spacing: 0.08em; }}
.intel-stats strong, .kpi strong {{ display: block; font-size: 1.5rem; margin-top: 6px; }}

.brief-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 12px; margin: 8px 0 18px; }}
.brief-card {{ display: block; padding: 16px; text-decoration: none; color: inherit !important; min-height: 150px; }}
.brief-card:hover {{ border-color: rgba(34,211,238,0.45); }}
.brief-meta {{ display: flex; justify-content: space-between; color: var(--cyan); font-size: 0.72rem; }}
.brief-title {{ margin: 10px 0; font-weight: 600; line-height: 1.4; }}
.brief-source {{ color: var(--muted); font-size: 0.78rem; }}

.section-banner {{
  overflow: hidden; margin: 0 0 16px; min-height: 132px;
  background-size: cover; background-position: center;
}}
.section-banner div {{
  min-height: 132px; padding: 22px 24px;
  background: linear-gradient(90deg, rgba(15,23,42,0.88), rgba(15,23,42,0.42));
}}
.workspace-heading {{ margin: 8px 0 14px; }}
.workspace-heading h2 {{ margin: 4px 0; }}
.workspace-heading p {{ color: var(--muted); margin: 0; }}
.workspace-eyebrow {{ color: var(--cyan); font-size: 0.72rem; letter-spacing: 0.14em; }}

.news-item, .entity-card {{
  padding: 14px 16px; margin-bottom: 10px;
  background: rgba(15,23,42,0.78); border: 1px solid var(--line); border-radius: 14px;
}}
.news-item {{
  display: grid; grid-template-columns: 54px 1fr; gap: 12px; align-items: start;
}}
.news-thumb {{
  width: 54px; height: 54px; border-radius: 12px; object-fit: cover;
  border: 1px solid var(--line);
}}
.news-item a {{ color: var(--text) !important; text-decoration: none; font-weight: 600; }}
.news-meta {{ color: var(--muted); font-size: 0.78rem; margin-top: 6px; }}
.news-summary {{ color: #cbd5e1; font-size: 0.86rem; line-height: 1.45; margin-top: 8px; }}
.chip {{
  display: inline-block; border: 1px solid var(--line); border-radius: 999px;
  padding: 2px 8px; font-size: 0.72rem; color: var(--cyan); margin-right: 6px;
}}

div[data-testid="stForm"] {{
  background: rgba(15,23,42,0.82);
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 22px 22px 10px;
  min-height: 460px;
  backdrop-filter: blur(12px);
}}
div[data-testid="stHorizontalBlock"] {{ align-items: stretch; }}

div[data-testid="stTabs"] button {{ color: var(--muted) !important; }}
div[data-testid="stTabs"] button[aria-selected="true"] {{ color: var(--cyan) !important; }}

.stButton button, .stDownloadButton button, .stFormSubmitButton button {{
  border-radius: 10px !important;
  border: 1px solid rgba(34,211,238,0.35) !important;
}}
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"] {{
  background: linear-gradient(90deg, #0891b2, #7c3aed) !important;
  border: 0 !important;
}}

iframe.nuc-sim {{ width: 100%; height: 1180px; border: 1px solid var(--line); border-radius: 16px; background: #020617; }}

@media (max-width: 900px) {{
  .intel-hero, .brief-grid, .intel-stats, .visual-grid {{ grid-template-columns: 1fr; }}
  .nuc-top {{ flex-direction: column; align-items: flex-start; }}
  .nuc-meta {{ text-align: left; }}
  .logo-hero .logo-word, .logo-word {{ height: 34px; }}
  .news-item {{ grid-template-columns: 1fr; }}
}}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
