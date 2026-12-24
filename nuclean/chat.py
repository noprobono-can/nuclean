from __future__ import annotations

from nuclean.data import ACADEMIC, CATALOGUE, COMPANIES, COUNTRIES, RESEARCH, SOURCES
from nuclean.i18n import lang, loc


def _blob() -> list[tuple[str, str, str]]:
    rows = []
    for c in COMPANIES:
        rows.append((c["name"], loc(c, "summary"), c.get("url", "")))
    for c in COUNTRIES:
        rows.append((loc(c, "name"), f"{loc(c, 'auth')} {loc(c, 'note')} {loc(c, 'price')}", ""))
    for c in CATALOGUE:
        title = f"{loc(c, 'family')} · {c['design']}"
        rows.append((title, f"{c['mwe']} MWe, {c['mwt']} MWt. {loc(c, 'foot')}", ""))
    for c in ACADEMIC + RESEARCH + SOURCES:
        rows.append((loc(c, "title"), loc(c, "summary"), c.get("url", "")))
    return rows


def answer(question: str) -> str:
    q = (question or "").strip().lower()
    if not q:
        return "Soru boş." if lang() == "tr" else "The question is empty."
    scored = []
    for title, text, url in _blob():
        hay = f"{title} {text}".lower()
        score = sum(1 for token in q.replace("?", " ").split() if len(token) > 2 and token in hay)
        if score:
            scored.append((score, title, text, url))
    scored.sort(key=lambda x: x[0], reverse=True)
    if not scored:
        if lang() == "tr":
            return (
                "Kayıtlarda doğrudan eşleşme yok. Katalog aileleri, ülke profilleri veya şirket adıyla sorun. "
                "Bu asistan lisans veya işletme talimatı vermez."
            )
        return (
            "No direct match in the records. Ask with a catalogue family, country profile or company name. "
            "This assistant does not issue licence or operating instructions."
        )
    lines = []
    for _, title, text, url in scored[:5]:
        extra = f" {url}" if url else ""
        lines.append(f"**{title}** — {text}{extra}")
    note = (
        "Kaynaklar kamuya açık katalog ve kurum kayıtlarıdır. Planlama notudur."
        if lang() == "tr"
        else "Sources are public catalogues and institutional records. Planning notes only."
    )
    return "\n\n".join(lines) + "\n\n" + note
