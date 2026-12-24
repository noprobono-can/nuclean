from __future__ import annotations

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

[data-testid="stStatusWidget"],
[data-testid="stDecoration"],
[data-testid="stToolbar"],
[data-testid="stHeader"],
section[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"] {
  display: none !important;
}

:root {
  --bg: #020617;
  --card: #0f172a;
  --card-2: #1e293b;
  --line: rgba(34, 211, 238, 0.16);
  --cyan: #06b6d4;
  --cyan-2: #22d3ee;
  --emerald: #10b981;
  --emerald-2: #34d399;
  --violet: #8b5cf6;
  --violet-2: #a78bfa;
  --text: #f8fafc;
  --muted: #94a3b8;
  --danger: #f87171;
}

html, body, .stApp, [data-testid="stAppViewContainer"] {
  background: var(--bg) !important;
  color: var(--text) !important;
  font-family: Inter, "Segoe UI", sans-serif !important;
}

.stApp {
  background:
    radial-gradient(900px 420px at 0% -10%, rgba(6,182,212,0.16), transparent 55%),
    radial-gradient(800px 380px at 100% 0%, rgba(139,92,246,0.14), transparent 50%),
    #020617 !important;
}

.block-container {
  max-width: 1400px !important;
  padding-top: 1.25rem !important;
  padding-left: 1.4rem !important;
  padding-right: 1.4rem !important;
}

h1, h2, h3, h4, p, label, span, div { font-family: Inter, "Segoe UI", sans-serif; }

.nuc-top {
  display: flex; justify-content: space-between; align-items: center; gap: 16px;
  padding: 4px 0 16px; border-bottom: 1px solid var(--line); margin: 0 0 18px;
  overflow: visible;
}
.nuc-brand { display: flex; align-items: center; gap: 12px; min-width: 0; }
.nuc-mark {
  width: 42px; height: 42px; flex: 0 0 42px; border-radius: 50%;
  border: 1.5px solid rgba(34,211,238,0.7);
  box-shadow: 0 0 18px rgba(6,182,212,0.35);
  display: grid; place-items: center; position: relative;
}
.nuc-mark:after {
  content: ""; width: 18px; height: 18px; border-radius: 50%;
  border: 1.5px solid rgba(52,211,153,0.85);
  position: absolute; right: 4px; bottom: 5px;
}
.nuc-word {
  font-size: 1.35rem; font-weight: 700; letter-spacing: 0.08em; line-height: 1.25;
  color: #67e8f9;
}
.nuc-sub { color: var(--muted); font-size: 0.78rem; margin-top: 2px; }
.nuc-meta { color: var(--muted); font-size: 0.78rem; text-align: right; }

.intel-hero {
  display: grid; grid-template-columns: 1.4fr 0.8fr; gap: 18px;
  margin: 8px 0 18px;
}
.intel-copy, .coverage-panel, .kpi, .brief-card, .entity-card, .login-card, .login-intro {
  background: rgba(15,23,42,0.88);
  border: 1px solid var(--line);
  border-radius: 18px;
}
.intel-copy { padding: 28px; }
.edition-label {
  color: var(--cyan-2); font-size: 0.72rem; letter-spacing: 0.16em; font-weight: 600;
}
.intel-copy h1 { font-size: 2.1rem; line-height: 1.15; margin: 10px 0 12px; }
.intel-copy p { color: var(--muted); line-height: 1.55; }
.intel-action {
  display: inline-flex; margin-top: 16px; padding: 10px 16px; border-radius: 10px;
  background: linear-gradient(90deg, #06b6d4, #8b5cf6); color: white !important;
  text-decoration: none; font-weight: 600;
}
.coverage-panel { padding: 22px; }
.coverage-number { font-size: 2.4rem; font-weight: 700; margin: 18px 0 4px; }
.coverage-number span { display: block; color: var(--muted); font-size: 0.85rem; font-weight: 500; }
.coverage-bar { height: 6px; background: #1e293b; border-radius: 99px; overflow: hidden; margin-top: 12px; }
.coverage-bar span { display: block; height: 100%; background: linear-gradient(90deg, #22d3ee, #34d399); }

.intel-stats {
  display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 10px; margin-bottom: 18px;
}
.intel-stats div, .kpi {
  background: rgba(15,23,42,0.88); border: 1px solid var(--line); border-radius: 14px; padding: 14px;
}
.intel-stats span, .kpi span { color: var(--muted); font-size: 0.7rem; letter-spacing: 0.08em; }
.intel-stats strong, .kpi strong { display: block; font-size: 1.5rem; margin-top: 6px; }

.brief-grid { display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 12px; margin: 8px 0 18px; }
.brief-card { display: block; padding: 16px; text-decoration: none; color: inherit !important; min-height: 150px; }
.brief-card:hover { border-color: rgba(34,211,238,0.45); }
.brief-meta { display: flex; justify-content: space-between; color: var(--cyan-2); font-size: 0.72rem; }
.brief-title { margin: 10px 0; font-weight: 600; line-height: 1.4; }
.brief-source { color: var(--muted); font-size: 0.78rem; }

.workspace-heading { margin: 8px 0 14px; }
.workspace-heading h2 { margin: 4px 0; }
.workspace-heading p { color: var(--muted); margin: 0; }
.workspace-eyebrow { color: var(--cyan-2); font-size: 0.72rem; letter-spacing: 0.14em; }

.news-item, .entity-card {
  padding: 14px 16px; margin-bottom: 10px;
  background: rgba(15,23,42,0.88); border: 1px solid var(--line); border-radius: 14px;
}
.news-item a { color: var(--text) !important; text-decoration: none; font-weight: 600; }
.news-meta { color: var(--muted); font-size: 0.78rem; margin-top: 6px; }
.news-summary { color: #cbd5e1; font-size: 0.86rem; line-height: 1.45; margin-top: 8px; }
.chip {
  display: inline-block; border: 1px solid var(--line); border-radius: 999px;
  padding: 2px 8px; font-size: 0.72rem; color: var(--cyan-2); margin-right: 6px;
}

.login-intro { padding: 28px; min-height: 340px; }
.login-intro h1 { font-size: 2rem; line-height: 1.2; margin: 10px 0 12px; }
.login-intro p { color: var(--muted); }
div[data-testid="stForm"] {
  background: rgba(15,23,42,0.88);
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 22px 22px 10px;
  min-height: 340px;
}
div[data-testid="stHorizontalBlock"] { align-items: stretch; }

div[data-testid="stTabs"] button { color: var(--muted) !important; }
div[data-testid="stTabs"] button[aria-selected="true"] { color: var(--cyan-2) !important; }

.stButton button, .stDownloadButton button, .stFormSubmitButton button {
  border-radius: 10px !important;
  border: 1px solid rgba(34,211,238,0.35) !important;
}
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"] {
  background: linear-gradient(90deg, #0891b2, #7c3aed) !important;
  border: 0 !important;
}

iframe.nuc-sim { width: 100%; height: 1180px; border: 1px solid var(--line); border-radius: 16px; background: #020617; }

@media (max-width: 900px) {
  .intel-hero, .brief-grid, .intel-stats { grid-template-columns: 1fr; }
  .nuc-top { flex-direction: column; align-items: flex-start; }
  .nuc-meta { text-align: left; }
}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
